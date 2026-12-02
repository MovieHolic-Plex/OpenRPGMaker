import { describe, expect, it } from "vitest";
import {
  buildFieldGrid,
  computeReachableMoveTiles,
  computeSkillDisplacements,
  evaluateFieldSkillTargets,
  evaluateHitColossalParts,
} from "@/battle/fieldCommandPhysics";
import { FIELD_COMMAND_TOOLS } from "@/editor/tools/fieldCommandTools";
import { resolveEditorEnemyFieldChip } from "@/editor/panels/databaseEnemyFieldChipPreview";
import { combatModeFoldedTabs } from "@/editor/panels/databaseWayfinding";
import {
  computeFieldActorStats,
  consumeFieldBattleItem,
  listUsableFieldBattleItems,
  rollFieldEnemyRewards,
} from "@/player/fieldCommand/fieldCommandSettlement";
import { applyBattleMethod, battleMethodOf, battleStageOf, isActionBattleMode, isFieldBattleMode, isFieldCommandMode } from "@/project/battleMethod";
import { createFieldSpawnRuntime } from "@/player/fieldSpawns";
import { createBlankMap } from "@/project/defaults";
import { createSharedTilesetBlankProject as createBlankProject } from "./support/sharedBlankProject";
import type { Project } from "@/project/types";

function slimTilesetsForRoundTrip(project: Project): void {
  const used = new Set(Object.values(project.maps).map((m) => m.tilesetId));
  for (const id of Object.keys(project.tilesets)) {
    if (!used.has(id)) delete project.tilesets[id];
  }
}
import {
  applyFieldCommandPreset,
  isFieldCommandEnabled,
  normalizeEnemyFieldBossProfile,
  resolveFieldCommandConfig,
} from "@/project/fieldCommandCombat";
import { deserialize, serialize } from "@/project/io";

describe("Field Command Combat official engine contracts", () => {
  it("round-trips system.fieldCommand, map.fieldCommandPreset, skill.fieldSkill, and enemy.fieldBoss", () => {
    const project = createBlankProject();
    project.meta.title = "현장전투 검증";
    project.system.fieldCommand = applyFieldCommandPreset("terrainPhysics");
    const map = project.maps[project.startMapId]!;
    map.fieldCommandPreset = "off";

    const setTool = FIELD_COMMAND_TOOLS.find((t) => t.name === "set_field_command_combat")!;
    const skillTool = FIELD_COMMAND_TOOLS.find((t) => t.name === "upsert_field_skill")!;
    const bossTool = FIELD_COMMAND_TOOLS.find((t) => t.name === "configure_field_boss")!;

    setTool.run(project, { enabled: true, preset: "terrainPhysics", mapId: map.id, mapMode: "tacticalMove" });
    skillTool.run(project, {
      skillId: "fc_test_ray",
      name: "테스트 관통광",
      shape: "ray",
      rangeTiles: 8,
      radiusTiles: 1.4,
      element: "lightning",
      breaksCharge: true,
    });
    const firstEnemy = project.database.enemies[0]!;
    bossTool.run(project, {
      enemyId: firstEnemy.id,
      widthTiles: 3,
      heightTiles: 9,
      chargeTitle: "대지 분쇄",
      chargeKind: "slam",
      chargeLocks: ["physical", "ice"],
      magmaCrystals: 3,
    });

    slimTilesetsForRoundTrip(project);
    const reloaded = deserialize(serialize(project));
    expect(reloaded.system.fieldCommand?.enabled).toBe(true);
    expect(reloaded.maps[map.id]?.fieldCommandPreset).toBe("tacticalMove");
    expect(isFieldCommandEnabled(reloaded, reloaded.maps[map.id])).toBe(true);

    reloaded.maps[map.id]!.fieldCommandPreset = "off";
    expect(isFieldCommandEnabled(reloaded, reloaded.maps[map.id])).toBe(false);

    const savedSkill = reloaded.database.skills.find((s) => s.id === "fc_test_ray");
    expect(savedSkill?.fieldSkill?.shape).toBe("ray");
    const savedBoss = reloaded.database.enemies.find((e) => e.id === firstEnemy.id)?.fieldBoss;
    expect(savedBoss?.widthTiles).toBe(3);
    expect(savedBoss?.heightTiles).toBe(9);
    expect(savedBoss?.chargeLocks).toEqual(["physical", "ice"]);
  });

  it("evaluates pillar occlusion, conductive water lightning chain, knockback wall-slam, and boss parts", () => {
    const project = createBlankProject();
    const ts = project.tilesets["beodeul_city"]!;
    const pass = ts.passability ?? [];
    let solidUpperTile = 1;
    for (let i = 0; i < pass.length; i += 1) {
      const f = pass[i] as unknown;
      if (f === 0 || (typeof f === "object" && f !== null && !Object.values(f as Record<string, unknown>).some(Boolean))) {
        solidUpperTile = i;
        break;
      }
    }
    const map = createBlankMap("전장", 16, 16, "beodeul_city", 16, ts);
    map.upperTiles[5 * 16 + 5] = solidUpperTile; // solid obstacle at (5, 5)
    const waterDepth = new Array<number>(16 * 16).fill(0);
    waterDepth[5 * 16 + 8] = 1;
    waterDepth[5 * 16 + 9] = 1;
    map.terrainDesign = { waterDepth };
    project.maps[map.id] = map;

    const grid = buildFieldGrid(project, map);
    const config = resolveFieldCommandConfig({ system: { ...project.system, fieldCommand: applyFieldCommandPreset("terrainPhysics") } }, map);

    const reachable = computeReachableMoveTiles(grid, { x: 4, y: 5 }, 2, []);
    expect(reachable.some((t) => t.x === 5 && t.y === 5)).toBe(false);

    const blockedShot = evaluateFieldSkillTargets({
      grid,
      config,
      profile: { shape: "ray", rangeTiles: 8, radiusTiles: 1.1, lineOfSight: "wallBlocks", element: "physical" },
      caster: { x: 3, y: 5 },
      primaryTarget: { id: "e1", x: 7, y: 5, widthTiles: 1, heightTiles: 1, alive: true },
      enemies: [{ id: "e1", x: 7, y: 5, widthTiles: 1, heightTiles: 1, alive: true }],
    });
    expect(blockedShot.blockedAtTile).toEqual({ x: 5, y: 5 });

    const waterChain = evaluateFieldSkillTargets({
      grid,
      config,
      profile: { shape: "single", rangeTiles: 8, radiusTiles: 0.6, lineOfSight: "ignoreWalls", element: "lightning" },
      caster: { x: 8, y: 8 },
      primaryTarget: { id: "w1", x: 8, y: 5, widthTiles: 1, heightTiles: 1, alive: true },
      enemies: [
        { id: "w1", x: 8, y: 5, widthTiles: 1, heightTiles: 1, alive: true },
        { id: "w2", x: 9, y: 5, widthTiles: 1, heightTiles: 1, alive: true },
      ],
    });
    expect(waterChain.waterChainIds).toContain("w2");

    const slam = computeSkillDisplacements({
      grid,
      config,
      profile: { shape: "single", rangeTiles: 4, radiusTiles: 1, displace: "knockback", displaceTiles: 3 },
      caster: { x: 3, y: 5 },
      center: { x: 4, y: 5 },
      hitUnits: [{ id: "k1", x: 4, y: 5, widthTiles: 1, heightTiles: 1, alive: true }],
      allOccupied: [],
    });
    expect(slam[0]?.wallSlam).toBe(true);

    const bossProfile = normalizeEnemyFieldBossProfile({ widthTiles: 3, heightTiles: 9 })!;
    expect(bossProfile.widthTiles).toBe(3);
    const hitParts = evaluateHitColossalParts({
      profile: { shape: "ray", rangeTiles: 9, radiusTiles: 1.5, lineOfSight: "ignoreWalls" },
      caster: { x: 8, y: 12 },
      primaryTarget: { id: "b1", x: 8, y: 9, widthTiles: 3, heightTiles: 9, alive: true },
      boss: { id: "b1", x: 8, y: 9, widthTiles: 3, heightTiles: 9, alive: true },
      parts: [
        { partId: "core", label: "코어", offsetX: 0, offsetY: -4, broken: false },
        { partId: "leg", label: "다리", offsetX: 0.4, offsetY: -1, broken: false },
      ],
    });
    expect(hitParts.length).toBe(2);
  });

  it("computes equipment bonuses, lists/consumes battle items, and rolls enemy drops", () => {
    const project = createBlankProject();
    const actor = project.database.actors[0]!;
    const stats = computeFieldActorStats(project, project.session, actor);
    expect(stats.atk).toBeGreaterThan(0);

    const firstHealItem = project.database.items.find((it) => it.hpRecovery.flat > 0 || it.hpRecovery.percentMax > 0);
    if (firstHealItem) {
      project.session.inventory = { ...(project.session.inventory ?? {}), [firstHealItem.id]: 2 };
      const list = listUsableFieldBattleItems(project, project.session, actor);
      expect(list.some((e) => e.item.id === firstHealItem.id)).toBe(true);
      consumeFieldBattleItem(project, project.session, firstHealItem);
      expect(project.session.inventory[firstHealItem.id]).toBe(1);
    }

    const enemy = structuredClone(project.database.enemies[0]!);
    enemy.rewards = { exp: 120, gold: 80, dropItemId: firstHealItem?.id, dropRatePercent: 100 };
    const rewards = rollFieldEnemyRewards(project, project.session, [enemy]);
    expect(rewards.exp).toBe(120);
    expect(rewards.gold).toBe(80);
    if (firstHealItem) expect(rewards.items).toContain(firstHealItem.id);
  });

  it("authors a complete Field Command scene and instantiates Field Skill Catalog templates", () => {
    const project = createBlankProject();
    const listTool = FIELD_COMMAND_TOOLS.find((t) => t.name === "list_field_skill_catalog")!;
    const skillTool = FIELD_COMMAND_TOOLS.find((t) => t.name === "upsert_field_skill")!;
    const sceneTool = FIELD_COMMAND_TOOLS.find((t) => t.name === "author_field_command_scene")!;

    const catRes = listTool.run(project, {});
    expect((catRes.data as { count: number }).count).toBe(16);

    const leadActor = project.database.actors[0]!;
    const pairIds = project.database.actors.slice(0, 2).map((a) => a.id);
    skillTool.run(project, {
      templateId: "dual_x_strike",
      comboActorIds: pairIds,
      learnActorId: leadActor.id,
    });
    expect(project.database.skills.some((s) => s.id.startsWith("skill_fc_dual_x_strike"))).toBe(true);

    const sceneRes = sceneTool.run(project, {
      preset: "terrainPhysics",
      boss: {
        name: "리치 대군주",
        giant3x3: true,
        chargeTitle: "심연 냉기 파동",
        chargeLocks: ["fire", "lightning", "arcane"],
        counterBreakerElement: "fire",
      },
      waterTrench: true,
      coverPillars: true,
      equipPartyKit: true,
    });
    const data = sceneRes.data as {
      mapId: string;
      eventId: string;
      stampedWaterCells: number;
      gridVerified: { standableAnchor: boolean; standableParty: boolean };
    };
    expect(data.stampedWaterCells).toBeGreaterThan(0);
    expect(data.gridVerified.standableAnchor).toBe(true);

    slimTilesetsForRoundTrip(project);
    const reloaded = deserialize(serialize(project));
    expect(reloaded.system.fieldCommand?.enabled).toBe(true);
    expect(reloaded.maps[data.mapId]?.events.some((ev) => ev.id === data.eventId)).toBe(true);
  });

  it("unifies 2-axis BattleStageKind (stage vs field) and shares 4-dir field chips with Action RPG fieldSpawns", () => {
    const project = createBlankProject();
    expect(battleStageOf(project)).toBe("stage");
    expect(battleMethodOf(project)).toBe("side");
    expect(isFieldBattleMode(project)).toBe(false);

    applyBattleMethod(project, "fieldCommand");
    expect(battleStageOf(project)).toBe("field");
    expect(battleMethodOf(project)).toBe("fieldCommand");
    expect(isFieldBattleMode(project)).toBe(true);
    expect(isFieldCommandMode(project)).toBe(true);

    applyBattleMethod(project, "action");
    expect(battleStageOf(project)).toBe("field");
    expect(battleMethodOf(project)).toBe("action");
    expect(isFieldBattleMode(project)).toBe(true);
    expect(isActionBattleMode(project)).toBe(true);
    expect(project.system.fieldCommand?.enabled).toBe(false);
    expect(combatModeFoldedTabs("action")).toEqual(["monsterSpecies", "retroChoreographies"]);

    applyBattleMethod(project, "monster");
    expect(battleStageOf(project)).toBe("stage");
    expect(battleMethodOf(project)).toBe("monster");

    const map = project.maps[project.startMapId]!;
    const troop = project.database.troops[0]!;
    map.fieldSpawns = [{ id: "sp_shared_chip", troopId: troop.id, area: { x: 2, y: 2, w: 3, h: 3 }, maxAlive: 1, chase: true }];
    const spawnRuntime = createFieldSpawnRuntime(project, map, { x: 0, y: 0 });
    expect(spawnRuntime.entries[0]?.spawn.graphic.sprite?.type).toBe("bundled");
    expect(Boolean(resolveEditorEnemyFieldChip(project, project.database.enemies[0]!).sheetUrl)).toBe(true);
  });
});
