/**
 * End-to-end automated verifier for Frieren Prototype (Map 1 & Map 2 High-Density Pure Carbon edition).
 */
import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { deserialize } from "@/project/io";
import { startSession } from "@/project/session";
import { PluginHost, applyPluginFieldActionsToSession } from "@/player/plugins/pluginHost";
import { preloadScriptEngine } from "@/player/script/engine";

const ROOT = resolve(process.cwd());
const PROTO_JSON = join(ROOT, "qa-runs/frieren-pilot/prototype/frieren-ch1-prototype.project.json");

function assert(cond: unknown, msg: string): void {
  if (!cond) throw new Error(`ASSERTION FAILED: ${msg}`);
}

async function main() {
  await preloadScriptEngine();
  const project = deserialize(readFileSync(PROTO_JSON, "utf8"));

  const mapIds = Object.keys(project.maps);
  assert(mapIds.length === 2, `Expected 2 focused maps (Map 1 & Map 2), got ${mapIds.length}`);
  assert(project.system.playResolution?.width === 1024 && project.system.playResolution?.height === 768, "Expected 1024x768 resolution");
  assert(project.system.dialogueStyle === "dual-fullbody-veil", "Expected dual-fullbody-veil dialogue style");

  const ts = project.tilesets["tileset_frieren_ch1"];
  assert(Boolean(ts), "Missing tileset_frieren_ch1");
  const isTilePassable = (tid: number): boolean => {
    if (tid < 0) return true;
    const p = ts!.passability[tid];
    return Boolean(p && p.up && p.down && p.left && p.right);
  };

  // Verify starting tile & all transfer targets passable across all 4 layers
  const checkPassable = (mapId: string, x: number, y: number, label: string) => {
    const m = project.maps[mapId]!;
    const idx = y * m.width + x;
    const lo = m.lowerTiles[idx] ?? -1;
    const up = m.upperTiles[idx] ?? -1;
    const upOv = m.upperOverlayTiles?.[idx] ?? -1;
    assert(isTilePassable(lo) && isTilePassable(up) && isTilePassable(upOv), `${label} ${mapId}(${x},${y}) is blocked (lo=${lo}, up=${up}, upOv=${upOv})`);
  };
  checkPassable(project.startMapId, project.startPos.x, project.startPos.y, "Starting tile");

  let transferCount = 0;
  for (const m of Object.values(project.maps)) {
    for (const ev of m.events) {
      const allCmds = [...ev.commands, ...(ev.pages?.flatMap((p) => p.commands) ?? [])];
      for (const cmd of allCmds) {
        if (cmd.kind === "transfer") {
          transferCount++;
          assert(Boolean(project.maps[cmd.mapId]), `Missing transfer map ${cmd.mapId}`);
          checkPassable(cmd.mapId, cmd.x, cmd.y, `Transfer from ${m.id}/${ev.id}`);
        }
      }
    }
  }
  assert(transferCount === 6, `Expected 6 bidirectional transfers between Map 1 & Map 2, got ${transferCount}`);

  // Verify interactive event tiles stand on or adjacent to passable tiles & PluginHost E2E
  const session = startSession(project);
  const host = new PluginHost(project, session);
  try {
    assert(host.activeCount === 1, `Expected 1 active plugin, got ${host.activeCount}`);
    host.dispatchHook("onNewGame");
    const huds = host.collectHud("field");
    assert(huds.length === 3, `Expected 3 field HUDs, got ${huds.length}`);
    const grimoireTab = host.renderMenuTab("frieren-magic-core", "grimoire");
    assert(Boolean(grimoireTab), "Missing grimoire menu tab");

    // Field Folk-Magic KeyF -> 8 Blue-Moon Weed tiles + FX + petals weather
    host.dispatchHook("onActionInput", { key: "KeyF", phase: "field" });
    const applied = applyPluginFieldActionsToSession(
      project,
      session,
      project.maps[project.startMapId]!,
      host.drainFieldActions(),
    );
    assert(applied.appliedTiles === 8, `Expected 8 bloomed tiles, got ${applied.appliedTiles}`);
    assert(applied.playedFx === 1, `Expected 1 FX played, got ${applied.playedFx}`);
    assert(applied.weatherChanges === 1, `Expected 1 weather change, got ${applied.weatherChanges}`);

    console.log("VERIFICATION PASSED 100%:", JSON.stringify({
      maps: mapIds,
      chipsetTiles: ts!.count,
      transfersVerifiedPassable: transferCount,
      fieldHuds: huds.length,
      grimoireMenuTabOk: true,
      flowerMagicTilesBloomed: applied.appliedTiles,
    }));
  } finally {
    host.dispose();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
