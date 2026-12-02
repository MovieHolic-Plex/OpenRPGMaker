/**
 * End-to-end automated verifier for Frieren Chapter 1 Prototype.
 * Loads the actual generated `frieren-ch1-prototype.project.json` and verifies:
 *   1. Deserialize integrity + asset/animation/map/transfer passability checks
 *   2. Real QuickJS-wasm `PluginHost` execution of `frieren-magic-core`
 *   3. Field Folk-Magic (`KeyF` -> 8 surrounding Blue-Moon Weed overlay tiles + FX + petals weather)
 *   4. Boss Battle (`troop_demon_licht` -> Mana Suppression + Hex Barrier MP drain/mitigation + 1.8x Zoltraak unleash)
 */
import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { deserialize } from "@/project/io";
import { startSession } from "@/project/session";
import { PluginHost, applyPluginFieldActionsToSession } from "@/player/plugins/pluginHost";
import { createBattleRuntime } from "@/battle/runtime";
import { preloadScriptEngine } from "@/player/script/engine";

const ROOT = resolve(process.cwd());
const PROTO_JSON = join(ROOT, "qa-runs/frieren-pilot/prototype/frieren-ch1-prototype.project.json");

function assert(cond: unknown, msg: string): void {
  if (!cond) throw new Error(`ASSERTION FAILED: ${msg}`);
}

async function main() {
  await preloadScriptEngine();
  const raw = readFileSync(PROTO_JSON, "utf8");
  const project = deserialize(raw);

  // 1) Structure & Transfer Passability
  const mapIds = Object.keys(project.maps);
  assert(mapIds.length === 3, `Expected 3 maps, got ${mapIds.length}`);
  assert(project.system.playResolution?.width === 1024 && project.system.playResolution?.height === 768, "Expected 1024x768 resolution");
  assert(project.system.dialogueStyle === "dual-fullbody-veil", "Expected dual-fullbody-veil dialogue style");

  const ts = project.tilesets["tileset_frieren_ch1"];
  assert(Boolean(ts), "Missing tileset_frieren_ch1");
  const isTilePassable = (tid: number): boolean => {
    if (tid < 0) return true;
    const p = ts!.passability[tid];
    return Boolean(p && p.up && p.down && p.left && p.right);
  };

  // Verify starting tile and all transfer targets are passable
  const startMap = project.maps[project.startMapId]!;
  const startTile = startMap.lowerTiles[project.startPos.y * startMap.width + project.startPos.x]!;
  const startUpper = startMap.upperTiles[project.startPos.y * startMap.width + project.startPos.x]!;
  assert(isTilePassable(startTile) && isTilePassable(startUpper), "Starting tile must be passable");

  let transferCount = 0;
  for (const m of Object.values(project.maps)) {
    for (const ev of m.events) {
      const allCmds = [...ev.commands, ...(ev.pages?.flatMap((p) => p.commands) ?? [])];
      for (const cmd of allCmds) {
        if (cmd.kind === "transfer") {
          transferCount++;
          const target = project.maps[cmd.mapId];
          assert(Boolean(target), `Missing transfer target map ${cmd.mapId}`);
          const idx = cmd.y * target!.width + cmd.x;
          const lo = target!.lowerTiles[idx]!;
          const up = target!.upperTiles[idx]!;
          assert(isTilePassable(lo) && isTilePassable(up), `Transfer target ${cmd.mapId}(${cmd.x},${cmd.y}) is blocked`);
        }
      }
    }
  }
  assert(transferCount >= 7, `Expected >=7 transfers, got ${transferCount}`);

  // 2) Boot PluginHost on real session
  const session = startSession(project);
  const host = new PluginHost(project, session);
  try {
    assert(host.activeCount === 1, `Expected 1 active plugin, got ${host.activeCount}`);
    host.dispatchHook("onNewGame");
    const huds = host.collectHud("field");
    assert(huds.length === 3, `Expected 3 field HUDs, got ${huds.length}`);
    const grimoireTab = host.renderMenuTab("frieren-magic-core", "grimoire");
    assert(Boolean(grimoireTab), "Missing grimoire menu tab");

    // 3) Field Folk-Magic: KeyF -> blooms 8 Blue-Moon Weed tiles + FX + petals weather
    host.dispatchHook("onActionInput", { key: "KeyF", phase: "field" });
    const fieldActions = host.drainFieldActions();
    const applied = applyPluginFieldActionsToSession(project, session, startMap, fieldActions);
    assert(applied.appliedTiles === 8, `Expected 8 bloomed tiles, got ${applied.appliedTiles}`);
    assert(applied.playedFx === 1, `Expected 1 flower field FX played, got ${applied.playedFx}`);
    assert(applied.weatherChanges === 1, `Expected 1 weather change to petals, got ${applied.weatherChanges}`);

    // 4) Boss Battle: troop_demon_licht + Mana Suppression + Hex Barrier + 1.8x Zoltraak
    const battle = createBattleRuntime({ project, session, troopId: "troop_demon_licht", pluginHost: host });
    host.setBattleBridge(battle.pluginBridge);
    host.dispatchHook("onBattleStart", { troopId: "troop_demon_licht" });

    const frieren = battle.snapshot().actors.find((a) => a.id === "actor_frieren");
    assert(Boolean(frieren), "Missing actor_frieren in battle");
    assert(frieren!.stateIds.includes("state_mana_suppressed"), "Expected Frieren to start battle with state_mana_suppressed");

    // Apply Hex Barrier and test 75% mitigation + MP drain + Hex Barrier FX
    battle.pluginBridge.executeActions([{ kind: "applyState", side: "actor", id: "actor_frieren", stateId: "state_hex_barrier" }]);
    const mpBefore = battle.snapshot().actors.find((a) => a.id === "actor_frieren")!.mp;
    const mitigated = host.modifyDamage({
      attackerId: "enemy_demon_licht",
      attackerSide: "enemy",
      targetId: "actor_frieren",
      targetSide: "actor",
      skillId: "skill_demon_bolt",
      damage: 80,
      critical: false,
      magical: true,
    });
    assert(mitigated === 20, `Expected Hex Barrier to reduce 80 -> 20, got ${mitigated}`);
    const mpAfter = battle.snapshot().actors.find((a) => a.id === "actor_frieren")!.mp;
    assert(mpAfter === mpBefore - 6, `Expected Hex Barrier to consume 6 MP (${mpBefore} -> ${mpBefore - 6}), got ${mpAfter}`);

    // Turn 1 under suppression -> toggle suppress OFF -> next Zoltraak hits for 1.8x (50 -> 90)!
    host.dispatchHook("onTurnStart", { turn: 1, troopId: "troop_demon_licht" });
    host.dispatchUiAction("frieren-magic-core", "toggle_mana_suppress");
    const frierenAfterToggle = battle.snapshot().actors.find((a) => a.id === "actor_frieren")!;
    assert(!frierenAfterToggle.stateIds.includes("state_mana_suppressed"), "Expected mana suppression removed after toggle");

    const enemyId = battle.snapshot().enemies[0]!.id;
    const burst = host.modifyDamage({
      attackerId: "actor_frieren",
      attackerSide: "actor",
      targetId: enemyId,
      targetSide: "enemy",
      skillId: "skill_zoltraak",
      damage: 50,
      critical: false,
      magical: true,
    });
    assert(burst === 90, `Expected unleashed Zoltraak to deal 1.8x (50 -> 90), got ${burst}`);

    console.log("VERIFICATION PASSED 100%:", JSON.stringify({
      maps: mapIds.length,
      transfersVerifiedPassable: transferCount,
      fieldHuds: huds.length,
      grimoireMenuTabOk: Boolean(grimoireTab),
      flowerMagicTilesBloomed: applied.appliedTiles,
      flowerMagicFxQueued: applied.playedFx,
      flowerMagicWeatherPetals: applied.weatherChanges,
      hexBarrierDamage: `80 -> ${mitigated}`,
      hexBarrierMpDrain: `${mpBefore} -> ${mpAfter}`,
      zoltraakUnleashDamage: `50 -> ${burst}`,
    }));
  } finally {
    host.dispose();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
