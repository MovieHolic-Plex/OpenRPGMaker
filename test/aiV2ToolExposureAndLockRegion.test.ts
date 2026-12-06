import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { getTool } from "@/editor/tools/toolRegistry";
import { runTool } from "@/editor/tools";
import { findRegionWriteViolation } from "@/ai/piAgent/regionWriteGuard";
import { clearTurnDeclaration, declareTurn, type TurnDeclaration } from "@/ai/v2/request/declaration";
import { classifyRequest } from "@/ai/v2/request/intent";
import { declaredKitTools, FALLEN_TIERS, MUSIC_TIER, SOUND_TIER, TOOL_KIT_IDS, v2ToolPool } from "@/ai/v2/request/toolGroups";
import { GAME_TOPICS } from "@/ai/v2/request/topics";
import { exposeV2Tools, V2_UP_FRONT } from "@/ai/v2/tools/toolExposure";
import { createV2Tools } from "@/ai/v2/tools/verbs";
import { V2Session } from "@/ai/v2/turn/session";
import { V2_REGION_SELECTION_MARK } from "@/ai/intentDeclaration";
import { preCheck } from "@/ai/v2/loop/argGuard";
import { flatWrapperShape } from "@/ai/v2/tools/flatWrapper";
import { flatHillStats } from "@/editor/flatGridTerrain";
import { layerTileAt } from "@/project/mapLayers";
import { objectCellByName } from "@/ai/v2/place/where";
import type { Project } from "@/project/types";

function makeEnv(project: Project, task: string) {
  return {
    ctx: { project, currentMapId: project.startMapId, assistantRun: true },
    request: { task, provider: "local-cli:claude", mapIds: [], project, projectKey: "v2-exposure-audit" },
    emit() {},
    record() {},
    sideChat: async () => "{}",
    render: async () => "",
    checkpoint: async () => {},
    contextEpoch: () => 0,
  } as never;
}

function exposeWith(project: Project, task: string, turn?: TurnDeclaration) {
  clearTurnDeclaration(task);
  if (turn) declareTurn(task, turn);
  const env = makeEnv(project, task);
  const all = createV2Tools(env, new V2Session());
  return exposeV2Tools(env, all);
}

describe("AI assistant v2 tool exposure, pool & lockRegion invariants", () => {
  it("keeps v2ToolPool free of ghost names and includes critical prompt/region/audio/gate tools", () => {
    const pool = new Set(v2ToolPool());
    for (const name of pool) expect(getTool(name), `${name} must exist in toolRegistry`).toBeTruthy();

    const mustBePooled = [
      ...SOUND_TIER.tools,
      ...MUSIC_TIER.tools,
      "remove_event",
      "show_map_region",
      "place_props",
      "paint_tiles",
      "set_tile_passability",
      "build_house",
      "build_jp_city_building",
      "preview_opening_animatic",
      "generate_walk_chip",
      "generate_battle_backdrop",
      "tune_enemy",
      "fill_region",
      "fill_region_wfc",
      "tile_erase",
      "paint_road",
      "lay_path",
      "lay_beodeul_grass",
      "harmonize_beodeul_daylight",
    ];
    for (const name of mustBePooled) {
      expect(pool.has(name), `${name} must be in v2ToolPool()`).toBe(true);
    }
    expect(pool.has("delete_event")).toBe(false);
    expect(V2_UP_FRONT.has("delete_event")).toBe(false);
  });

  it("exposes declared FALLEN_TIERS kits up front in both edit and place scopes", () => {
    const project = createBlankProject() as Project;
    const checks: Array<{ kit: (typeof TOOL_KIT_IDS)[number]; expectTools: string[] }> = [
      { kit: "battle_guest", expectTools: ["add_battle_guest"] },
      { kit: "dialogue_polish", expectTools: ["list_dialogue", "rewrite_dialogue"] },
      { kit: "store_assets", expectTools: ["store_search", "store_install"] },
      { kit: "jp_city", expectTools: ["link_jp_city_interior", "set_map_door"] },
      { kit: "horror", expectTools: ["make_chase_scene", "set_lighting_volume"] },
      { kit: "hud_menu", expectTools: ["set_field_hud", "configure_field_menu"] },
      { kit: "terrain", expectTools: ["sculpt_relief", "place_terrain_ramp", "design_terrain"] },
    ];
    for (const { kit, expectTools } of checks) {
      const editTask = `kit-edit-check:${kit}`;
      const editExp = exposeWith(project, editTask, { scope: "edit", kits: [kit] });
      const editUp = editExp.tools.map((t) => t.name);
      expect(editUp.length, `edit scope upFront <= 20 for ${kit}`).toBeLessThanOrEqual(20);
      for (const tool of expectTools) {
        expect(editUp, `edit scope + kit:${kit} must expose ${tool}`).toContain(tool);
      }

      const placeTask = `kit-place-check:${kit}`;
      const placeExp = exposeWith(project, placeTask, { scope: "place", kits: [kit] });
      const placeUp = placeExp.tools.map((t) => t.name);
      for (const tool of expectTools) {
        expect(placeUp, `place scope + kit:${kit} must expose ${tool}`).toContain(tool);
      }
      clearTurnDeclaration(editTask);
      clearTurnDeclaration(placeTask);
    }
  });

  it("maps every GAME_TOPICS entry in smallJobTools (zero orphan topics)", () => {
    const project = createBlankProject() as Project;
    const baseTask = "orphan-topic-baseline";
    declareTurn(baseTask, { scope: "edit", topics: [] });
    const baseTools = new Set(classifyRequest(baseTask, project).smallTools);
    clearTurnDeclaration(baseTask);

    for (const topic of GAME_TOPICS) {
      const task = `orphan-topic:${topic}`;
      declareTurn(task, { scope: "edit", topics: [topic] });
      const tools = classifyRequest(task, project).smallTools;
      clearTurnDeclaration(task);
      // farm/fishing are closed when LIFE_SIM_ENABLED=false; vanish/staging/feelings may reuse base verbs/tools
      if (topic === "farm" || topic === "fishing" || topic === "vanish") continue;
      const added = tools.filter((name) => !baseTools.has(name));
      expect(added.length, `topic '${topic}' must add at least one tool to smallTools`).toBeGreaterThan(0);
    }
  });

  it("exposes remove_event (not ghost delete_event), show_map_region, place_props, paint_tiles in fast region mode", () => {
    const project = createBlankProject() as Project;
    const mapId = project.startMapId;
    const task = `${V2_REGION_SELECTION_MARK} map=${mapId}, x=4..12, y=4..12\n여기 풀밭이랑 나무 깔아줘`;
    const exp = exposeWith(project, task);
    const upFront = exp.tools.map((t) => t.name);
    expect(upFront).toContain("remove_event");
    expect(upFront).not.toContain("delete_event");
    expect(upFront).toContain("show_map_region");
    expect(upFront).toContain("place_props");
    expect(upFront).toContain("paint_tiles");
    expect(upFront).toContain("fill_region_wfc");
  });

  it("keeps lockRegion writes strictly inside bounds without halo or (0,0) event leaks", () => {
    const base = createBlankProject() as Project;
    base.startPos = { x: 2, y: 2 };
    const mapId = base.startMapId;
    const lock = { mapId, x: 5, y: 5, width: 8, height: 8 };

    // Shallow-clone project while deep-cloning maps/system (avoids 22x structuredClone of 25k-tile tileset)
    const fastClone = (src: Project): Project => ({
      ...src,
      maps: structuredClone(src.maps),
      tilesets: { ...src.tilesets },
      system: structuredClone(src.system),
    });

    const checkLockedTool = (name: string, args: Record<string, unknown>) => {
      const before = fastClone(base);
      const ctx = { project: fastClone(base), lockRegion: lock };
      const res = runTool(ctx, name, args, { dryRun: false });
      expect(res.ok, `${name} failed: ${res.ok ? "" : res.summary}`).toBe(true);
      const violation = findRegionWriteViolation(before, ctx.project, lock);
      expect(violation, `${name} leaked outside lockRegion: ${violation?.reason ?? ""}`).toBeNull();
    };

    checkLockedTool("fill_region_wfc", { mapId, x: 5, y: 5, width: 8, height: 8, theme: "forest", seed: 1 });
    checkLockedTool("fill_region_wfc", { mapId, x: 5, y: 5, width: 8, height: 8, theme: "village", seed: 2 });
    checkLockedTool("tile_erase", { mapId, rect: { x: 4, y: 4, w: 10, h: 10 }, layer: "both" });
    checkLockedTool("paint_tiles", { mapId, layer: "lower", mode: "fill", tile: 1, from: { x: 6, y: 6 } });
    checkLockedTool("paint_road", { mapId, points: [{ x: 5, y: 6 }, { x: 12, y: 6 }], style: "dirt", naturalness: 0.5, seed: 3 });
    checkLockedTool("lay_beodeul_grass", { mapId, kind: "mix" });
    checkLockedTool("harmonize_beodeul_daylight", { mapId });
    checkLockedTool("furnish_outdoor_area", { mapId, style: "grove", seed: 1 });
    checkLockedTool("set_scene_mood", { mapId, weather: { kind: "rain", intensity: 0.5 } });
    checkLockedTool("set_lighting_volume", { mapId, ambient: 0.7, applyMode: "event", area: { x: 4, y: 4, w: 10, h: 10 } });
    checkLockedTool("place_trap", { mapId, cells: [{ x: 7, y: 7 }], trigger: "touch", message: "바닥이 꺼졌다.", respawnCheckpoint: true });
  });

  it("strips 'none' on flattened FLAT_WRAPPERS registry tools in argGuard.preCheck", () => {
    const project = createBlankProject() as Project;
    const raw = getTool("upsert_actor")?.parameters;
    const flat = flatWrapperShape("upsert_actor", raw)?.parameters;
    expect(flat).toBeTruthy();
    const outcome = preCheck(
      "upsert_actor",
      flat,
      { id: "actor_new_test", name: "Tester", classId: "class_hero", battleMotion: { style: "none" } },
      project,
    );
    expect(outcome.kind).toBe("ok");
    if (outcome.kind === "ok") {
      expect((outcome.args as Record<string, unknown>).battleMotion).toBeUndefined();
    }
  });

  it("declaredKitTools returns non-whole FALLEN_TIERS tools without leaking whole:true tiers", () => {
    const wholeIdx = FALLEN_TIERS.findIndex((t) => t.whole === true);
    expect(wholeIdx).toBeGreaterThanOrEqual(0);
    const list = declaredKitTools(
      { game: true, terrain: false, dress: false, store: false, fallen: [wholeIdx], storeTiers: [], extra: [] },
    );
    expect(list).toEqual([]);
  });

  it("supports paint_road(style:'dirt') on beodeul_city and inspect_terrain size filtering", () => {
    const project = createBlankProject() as Project;
    const roadRes = runTool(
      { project: structuredClone(project) },
      "paint_road",
      { mapId: project.startMapId, points: [{ x: 10, y: 8 }, { x: 16, y: 8 }], style: "dirt", naturalness: 0.4, seed: 1 },
      { dryRun: false },
    );
    expect(roadRes.ok, `paint_road on beodeul_city failed: ${roadRes.summary}`).toBe(true);

    const inspectRes = runTool(
      { project },
      "inspect_terrain",
      { mapId: project.startMapId, maxWidth: 6, maxHeight: 6 },
      { dryRun: false },
    );
    expect(inspectRes.ok).toBe(true);
    const kits = (inspectRes.data as { houseKits?: Array<{ width: number; height: number }> })?.houseKits ?? [];
    expect(kits.length).toBeGreaterThan(0);
    expect(kits.every((k) => k.width <= 6 && k.height <= 6)).toBe(true);
  });

  it("stamps ground shadows across forest WFC, furnish_outdoor_area, and hilltop houses while respecting lockRegion", () => {
    const makeFresh = () => {
      const proj = createBlankProject() as Project;
      proj.startPos = { x: 1, y: 1 };
      return proj;
    };
    const base = makeFresh();
    const mapId = base.startMapId;
    const lock = { mapId, x: 2, y: 1, width: 16, height: 14 };

    const forestCtx = { project: makeFresh(), lockRegion: lock };
    const forestRes = runTool(forestCtx, "fill_region_wfc", { mapId, x: 2, y: 1, width: 16, height: 14, theme: "forest", density: "normal", pond: true, seed: 7 });
    expect(forestRes.ok, forestRes.summary).toBe(true);
    expect(findRegionWriteViolation(base, forestCtx.project, lock)).toBeNull();
    const fm = forestCtx.project.maps[mapId]!;
    let forestL2 = 0;
    for (let i = 0; i < fm.width * fm.height; i += 1) if (layerTileAt(fm, 2, i) >= 0) forestL2 += 1;
    expect(forestL2).toBeGreaterThan(0);
    // Forest ponds must use organic lakeshore autotiles, never masonry brick canal tiles (beodeul_canal_lake_47)
    const canalMembers = new Set(
      (forestCtx.project.tilesets[fm.tilesetId]?.autotileGroups ?? [])
        .find((g) => g.id === "beodeul_canal_lake_47")?.memberTileIds ?? [],
    );
    expect(fm.lowerTiles.some((t) => canalMembers.has(t))).toBe(false);

    const furnCtx = { project: makeFresh(), lockRegion: lock };
    const furnRes = runTool(furnCtx, "furnish_outdoor_area", { mapId, area: { x: 2, y: 1, w: 16, h: 14 }, style: "grove" });
    expect(furnRes.ok, furnRes.summary).toBe(true);
    expect(findRegionWriteViolation(base, furnCtx.project, lock)).toBeNull();
    const um = furnCtx.project.maps[mapId]!;
    let furnL2 = 0;
    for (let i = 0; i < um.width * um.height; i += 1) if (layerTileAt(um, 2, i) >= 0) furnL2 += 1;
    expect(furnL2).toBeGreaterThan(0);
  });

  it("supports tilesetLook overrides and styled 1:1 flat-grid hills (snowfield, moss, grain)", () => {
    const p = createBlankProject() as Project;
    p.startPos = { x: 1, y: 1 };
    const mapId = p.startMapId;
    const ctx = { project: p };
    const lookRes = runTool(ctx, "set_map_properties", {
      mapId,
      tilesetLook: { surface: "mosswood", stand: "maplewood", grain: "flowery", water: "jade", houses: "timber" },
    });
    expect(lookRes.ok, lookRes.summary).toBe(true);
    expect(ctx.project.tilesets[ctx.project.maps[mapId]!.tilesetId]?.look?.stand).toBe("maplewood");

    // Sculpt a 2-tier mossy hill with grass grain and verify place_terrain_house succeeds on grain-covered plateau
    const mossHill = runTool(ctx, "sculpt_relief", {
      mapId,
      grain: "flowery",
      ops: [
        { op: "plateau", rect: [2, 2, 18, 14], h: 1, rough: 0.2 },
        { op: "plateau", rect: [6, 3, 14, 11], h: 2, rough: 0.15 },
      ],
      seed: 19,
    });
    expect(mossHill.ok, mossHill.summary).toBe(true);
    const insp = runTool(ctx, "inspect_terrain", { mapId, maxWidth: 6, maxHeight: 6 });
    const kits = ((insp.data as { houseKits?: { id: string }[] })?.houseKits ?? []);
    const smallHouse = kits.find((k) => !/arch|gate/i.test(k.id)) ?? kits[0];
    expect(smallHouse).toBeDefined();
    const houseRes = runTool(ctx, "place_terrain_house", { mapId, anchor: { x: 10, y: 8 }, kitId: smallHouse!.id });
    expect(houseRes.ok, houseRes.summary).toBe(true);

    const badLook = runTool(ctx, "set_map_properties", { mapId, tilesetLook: { water: "nonexistent" } });
    expect(badLook.ok).toBe(false);

    const pSnow = createBlankProject() as Project;
    const sCtx = { project: pSnow };
    const snowHill = runTool(sCtx, "sculpt_relief", {
      mapId: pSnow.startMapId,
      cliffStyle: "snowfield",
      grain: "none",
      ops: [{ op: "plateau", rect: [4, 3, 16, 12], h: 1, rough: 0.2 }],
      seed: 42,
    });
    expect(snowHill.ok, snowHill.summary).toBe(true);
    const snowRamp = runTool(sCtx, "place_terrain_ramp", { mapId: pSnow.startMapId, at: { x: 10, y: 12 }, width: 2 });
    expect(snowRamp.ok, snowRamp.summary).toBe(true);
    const stats = flatHillStats(sCtx.project.maps[pSnow.startMapId]!, sCtx.project.tilesets[sCtx.project.maps[pSnow.startMapId]!.tilesetId]);
    expect(stats?.highCells ?? 0).toBeGreaterThan(20);
    expect(stats?.stairCells ?? 0).toBeGreaterThan(0);
  });

  it("de-hardcodes skill field stripping, intentional 0 values, lighting perimeter, and 2x2 objectCellByName", () => {
    const p = createBlankProject() as Project;
    const skillCheck = preCheck("upsert_skill", getTool("upsert_skill")!.parameters, {
      skill: { id: "skill_dance", name: "검무", description: "검을 휘두른다", multiHit: { min: 2, max: 3 }, area: { shape: "circle", radius: 2 } },
    }, p);
    expect(skillCheck.kind).toBe("ok");
    if (skillCheck.kind === "ok") {
      const s = (skillCheck.args as { skill: Record<string, unknown> }).skill;
      expect(s.multiHit).toEqual({ min: 2, max: 3 });
      expect(s.area).toEqual({ shape: "circle", radius: 2 });
    }

    const lightCtx = { project: structuredClone(p) };
    const lightRes = runTool(lightCtx, "set_lighting_volume", { mapId: p.startMapId, applyMode: "event", ambient: 0.6, area: { x: 2, y: 2, w: 10, h: 10 } });
    expect(lightRes.ok).toBe(true);
    expect((lightRes.data as { eventIds: string[] }).eventIds.length).toBe(36);

    const m2 = createBlankProject() as Project;
    const map2 = m2.maps[m2.startMapId]!;
    const ts2 = m2.tilesets[map2.tilesetId]!;
    const signIdx = (ts2.tileMeta ?? []).findIndex((meta) => /표지판|sign/iu.test(meta?.label ?? ""));
    if (signIdx >= 0) {
      map2.upperTiles[10 * map2.width + 8] = 10;
      map2.upperTiles[10 * map2.width + 9] = signIdx;
      map2.upperTiles[11 * map2.width + 8] = 10;
      map2.upperTiles[11 * map2.width + 9] = 10;
      expect(objectCellByName(m2, map2, "표지판")?.cell.y).toBe(11);
    }
  });

  it("exposes create_transfer_pair up front in edit turns and normalizes 4-way doorAt & common event schema aliases in preCheck", () => {
    const project = createBlankProject() as Project;
    const editExp = exposeWith(project, "출입구와 이벤트 수정", { scope: "edit" });
    const editNames = editExp.tools.map((t) => t.name);
    expect(editNames).toContain("create_transfer_pair");
    expect(V2_UP_FRONT.has("lock_door")).toBe(true);

    // 4-way adjacent doorAt (east door at (7,5), front at (6,5)) is kept untouched
    const trCheck = preCheck("create_transfer_pair", getTool("create_transfer_pair")!.parameters, {
      a: { mapId: project.startMapId, x: 6, y: 5, doorAt: { x: 7, y: 5 } },
      b: { mapId: project.startMapId, x: 2, y: 2 },
    }, project);
    expect(trCheck.kind).toBe("ok");
    if (trCheck.kind === "ok") {
      expect((trCheck.args as { a: { x: number; y: number; doorAt?: { x: number; y: number } } }).a).toEqual({
        mapId: project.startMapId, x: 6, y: 5, doorAt: { x: 7, y: 5 },
      });
    }

    // Event schema alias normalization for GPT-6.2 Sol high
    const evCheck = preCheck("upsert_event", getTool("upsert_event")!.parameters, {
      mapId: project.startMapId,
      event: {
        id: "ev_norm",
        x: 3,
        y: 3,
        pages: [{
          trigger: "playerTouch",
          animationType: "none",
          conditions: [{ kind: "switch", id: "sw_1" }],
          commands: [{ kind: "text", text: "문이 열렸다." }, { kind: "setSwitch", id: "sw_2", value: true }],
        }],
      },
    }, project);
    expect(evCheck.kind).toBe("ok");
    if (evCheck.kind === "ok") {
      const p0 = (evCheck.args as { event: { pages: Record<string, unknown>[] } }).event.pages[0]!;
      expect(p0.trigger).toEqual({ kind: "playerTouch" });
      expect(p0.animationType).toBe("fixedGraphic");
      expect(p0.conditions).toEqual([{ kind: "switch", switchId: "sw_1", value: true }]);
      expect(p0.commands).toEqual([{ kind: "text", body: "문이 열렸다." }, { kind: "setSwitch", switchId: "sw_2", value: true }]);
    }

    // Round-2 real-model GPT-6.2 Sol fixes: get_database_records alias, run_scene_test impassable start, non-charset enemy sprite reject
    const dbCheck = preCheck("get_database_records", getTool("get_database_records")!.parameters, { kind: "items" }, project);
    expect(dbCheck.kind).toBe("ok");
    if (dbCheck.kind === "ok") expect((dbCheck.args as { collection?: string }).collection).toBe("items");

    const badEnemyEv = preCheck("upsert_event", getTool("upsert_event")!.parameters, {
      mapId: project.startMapId,
      event: { id: "ev_bad_slime", x: 3, y: 3, pages: [{ graphic: { sprite: { type: "bundled", id: "generated-enemy-slime-blue" } } }] },
    }, project);
    expect(badEnemyEv.kind).toBe("reject");
  });
});
