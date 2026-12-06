// Track C 탈빌더 — 공용 야외 villageCanvas 엔진·카탈로그·빌더·v2 make_place 통합 테스트.
import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { auditMapTerrain } from "@/editor/terrainAudit";
import { layVillageCanvasInDraft, villageCanvasCatalog, type VillageCanvasLayout } from "@/editor/tools/villageCanvas";
import { MAP_TOOLS } from "@/editor/tools/mapTools";
import type { ToolContext } from "@/editor/tools/types";
import { createV2Tools } from "@/ai/v2/tools/verbs";
import { exposeV2Tools } from "@/ai/v2/tools/toolExposure";
import { V2Session } from "@/ai/v2/turn/session";
import type { PiAssistantV2Env } from "@/ai/v2/shared/env";
import { builderFor } from "@/ai/v2/place/builders";
import { VILLAGE_CANVAS_BUILDER, canvasTilesetFor, wantsOutdoorCanvas } from "@/ai/v2/place/builders/villageCanvas";
import { doorHouses } from "@/ai/v2/place/doorHouse";
import { structureGrid, structureSimilarity } from "@/ai/v2/place/structureSimilarity";
import type { PlaceSpec } from "@/ai/v2/shared/types";
import { declared, wholeGame } from "./support/declare";

const createMapTool = MAP_TOOLS.find((t) => t.name === "create_map")!;

const ALL_OUTDOOR_TILESETS = [
  "snow_north", "desert_east", "pirate_isles", "sky_island",
  "steampunk_city", "prehistoric", "sengoku_edo", "sf_station",
  "cyberpunk_city", "wasteland_ruins", "wizarding_world", "gothic_manor",
  "joseon_baram", "murim_wuxia", "farm_valley", "hunter_gate",
  "occult_zombie", "jp_city", "modern_city", "modern_campus", "beodeul_city",
] as const;

function firstDoorKit(project: ReturnType<typeof createBlankProject>, tilesetId: string) {
  const ts = project.tilesets[tilesetId]!;
  return (ts.structureKits ?? []).find((k) => {
    const low = `${k.id} ${k.name ?? ""}`.toLowerCase();
    if (low.includes("-in-") || low.includes("_in_") || low.includes("interior")) return false;
    const parts = (k as unknown as { parts?: { kind?: string; dx?: number; dy?: number }[] }).parts ?? [];
    return parts.some((p) => p.kind === "entrance") && k.width <= 12 && k.height <= 12;
  });
}

function makeHarness(task: string, withEpoch = true) {
  const project = createBlankProject();
  const ctx: ToolContext = { project, currentMapId: project.startMapId, assistantRun: true };
  const session = new V2Session();
  const env: PiAssistantV2Env = {
    ctx,
    request: { task, provider: "local-cli:claude", mapIds: [], project, projectKey: "track-c-test" } as never,
    emit: () => {},
    record: () => {},
    sideChat: async () => JSON.stringify({ imagesSeen: 0, axes: {}, score: 7, majors: [] }),
    render: async () => "",
    checkpoint: async () => {},
    ...(withEpoch ? { contextEpoch: () => 1 } : {}),
  };
  const tools = createV2Tools(env, session);
  const call = async (name: string, args: Record<string, unknown>) => {
    const tool = tools.find((t) => t.name === name)!;
    const res = await tool.execute("call-1", args as never);
    const texts = (res.content as { type: string; text?: string }[])
      .filter((c) => c.type === "text" && typeof c.text === "string")
      .map((c) => c.text!);
    const head = JSON.parse(texts[0] ?? "{}") as {
      ok?: boolean;
      notFailure?: boolean;
      summary?: string;
      catalog?: string;
      mapIds?: string[];
      warnings?: string[];
    };
    const extraText = texts.slice(1).join("\n\n");
    return { ...head, cardText: extraText || head.catalog || "" };
  };
  return { ctx, env, session, tools, call };
}

describe("Track C: universal villageCanvas engine & catalog", () => {
  it("generates a non-empty, tailored catalog for all 21 outdoor chipsets", () => {
    const project = createBlankProject();
    for (const tid of ALL_OUTDOOR_TILESETS) {
      const ts = project.tilesets[tid]!;
      expect(ts, tid).toBeDefined();
      const cat = villageCanvasCatalog(ts);
      expect(cat.length, tid).toBeGreaterThan(400);
      expect(cat.length, tid).toBeLessThan(26_000);
      expect(cat, tid).toContain(tid);
      if (tid !== "joseon_baram") {
        expect(cat, tid).not.toContain("jb-giwa_house_6");
        expect(cat, tid).toContain(`"tilesetId":"${tid}"`);
      }
    }
  });

  const SAMPLE_SPECS: readonly {
    tid: string;
    road: string;
    water?: string;
    wallRing?: boolean;
  }[] = [
    { tid: "snow_north", road: "sn-at-pack", water: "sn-at-water", wallRing: true },
    { tid: "desert_east", road: "de:de-road", wallRing: true },
    { tid: "steampunk_city", road: "sp-v2-at-cobble-on-turf", water: "sp-v2-at-canal-on-cobble" },
    { tid: "cyberpunk_city", road: "cp-v1-at-sidewalk-on-tarmac", water: "cp-v1-at-canal-on-tarmac" },
    { tid: "farm_valley", road: "fm-at-dirt-on-grass", water: "fm-at-water-on-grass", wallRing: true },
    { tid: "hunter_gate", road: "hg-at-plaza-on-asphalt", water: "hg-at-void-on-slate" },
    { tid: "occult_zombie", road: "oz-at-pave-on-asphalt", water: "oz-at-canal-on-asphalt" },
    { tid: "murim_wuxia", road: "mu:mu-dirt-a", wallRing: true },
    { tid: "sengoku_edo", road: "se:se-road" },
    { tid: "pirate_isles", road: "pi-at-sandpath" },
    { tid: "gothic_manor", road: "gm-cobble", water: "gm-pond", wallRing: true },
    { tid: "wizarding_world", road: "wz-v3-at-flagstone-road", water: "wz-v3-at-black-lake" },
    { tid: "jp_city", road: "jp-sidewalk-curb", water: "jp-water-pond", wallRing: true },
    { tid: "modern_city", road: "mc:road", water: "mc:water" },
    { tid: "wasteland_ruins", road: "wl-asphalt", wallRing: true },
    { tid: "beodeul_city", road: "beodeul_road_autotile", water: "beodeul_canal_lake_47" },
  ];

  it.each(SAMPLE_SPECS)("lays a valid, void-free canvas with reachable doors and recorded structurePlacements on $tid", ({ tid, road, water, wallRing }) => {
    const project = createBlankProject();
    const bld = firstDoorKit(project, tid);
    expect(bld, `${tid} building`).toBeDefined();
    const layout: VillageCanvasLayout = {
      tilesetId: tid,
      width: 44,
      height: 30,
      surfaces: [
        ...(water ? [{ material: water, ellipses: [{ x: 31, y: 2, w: 10, h: 6 }] }] : []),
        {
          material: road,
          paths: [
            { points: [{ x: 0, y: 19 }, { x: 22, y: 18 }, { x: 43, y: 19 }], width: 3 },
            { points: [{ x: 22, y: 18 }, { x: 22, y: 29 }], width: 3 },
          ],
          ellipses: [{ x: 13, y: 15, w: 12, h: 7 }],
        },
      ],
      ...(wallRing ? { wallRings: [{ x: 2, y: 2, w: 10, h: 8, gate: { x: 6 } }] } : {}),
      buildings: [{ kitId: bld!.id, x: 14, y: Math.max(2, 17 - bld!.height), label: "테스트 건물" }],
      stamps: [],
    };
    const res = layVillageCanvasInDraft(project, layout, {
      tilesetId: tid,
      prepare: (W, H, tsId) => {
        const created = createMapTool.run(project, { name: `canvas_${tsId}`, width: W, height: H, tilesetId: tsId, border: "none" });
        const mapId = (created.data as { mapId: string }).mapId;
        return { map: project.maps[mapId]! };
      },
    });
    const data = res.data as {
      mapId: string;
      errors: string[];
      doors: unknown[];
      stats: { buildingsCount: number; doorsTotal: number; doorsReachable: number; buildingOverlaps: number; buildingsOnWater: number };
    };
    const map = project.maps[data.mapId]!;
    expect(data.errors, `${tid} errors: ${data.errors.join("; ")}`).toEqual([]);
    expect(map.lowerTiles.some((t) => t < 0), `${tid} has -1 void tile`).toBe(false);
    expect(data.stats.buildingsCount).toBe(1);
    expect(data.stats.buildingOverlaps).toBe(0);
    expect(data.stats.buildingsOnWater).toBe(0);
    expect(data.stats.doorsTotal).toBeGreaterThanOrEqual(1);
    expect(data.stats.doorsReachable).toBe(data.stats.doorsTotal);
    expect(map.structurePlacements?.some((p) => p.kitId === bld!.id && p.source === "ai")).toBe(true);
    expect(doorHouses(project, map).length).toBeGreaterThanOrEqual(1);
  });
});

describe("Track C: v2 routing, make_place bounce, and map diversity", () => {
  it("dispatches VILLAGE_CANVAS_BUILDER first for non-Joseon villageCanvas specs and resolves tilesets cleanly", () => {
    const project = createBlankProject();
    const s: PlaceSpec = {
      type: "village",
      name: "빙하 항구",
      style: "snow_north",
      villageCanvas: { width: 32, height: 26, surfaces: [{ material: "sn-at-pack", rects: [{ x: 0, y: 12, w: 32, h: 3 }] }], buildings: [] },
    };
    expect(builderFor(s)?.id).toBe(VILLAGE_CANVAS_BUILDER.id);
    expect(canvasTilesetFor(s, project)).toBe("snow_north");
    expect(wantsOutdoorCanvas({ type: "village", name: "눈마을", style: "snow_north" }, project)).toBe("snow_north");
    expect(wantsOutdoorCanvas({ type: "street", name: "네온가", style: "cyberpunk", preset: "night-market" }, project)).toBeUndefined();
  });

  it("bounces outdoor snow_north make_place with catalog then builds directly with spec.villageCanvas even inside a composed world", async () => {
    const task = wholeGame("북방 설원 어촌 마을 모험 게임 만들어 줘", { world: "snow_north" });
    const { ctx, env, tools, call } = makeHarness(task, true);
    // Composed world exposes make_place up front so LLM can design outdoor canvases directly
    const exposure = exposeV2Tools(env, tools);
    expect(exposure.tools.map((t) => t.name)).toContain("make_place");

    // Set a blueprint so blueprintGate passes and worldOf(project) is snow_north (a composed world!)
    const bp = await call("write_blueprint", {
      title: "서리 항구 모험",
      genre: "모험",
      playerGoal: "서리 항구에서 단서를 찾는다",
      places: [{ name: "서리 항구", kind: "village" }, { name: "빙하 동굴", kind: "ice-cave", from: "서리 항구" }],
      steps: [
        { id: "s1", place: "서리 항구", kind: "talk", who: "어부", event: "어부", action: "대화", gives: "단서", feeling: "호기심" },
        { id: "s2", place: "빙하 동굴", kind: "find", event: "얼음 열쇠", action: "탐색", gives: "엔딩", feeling: "성취" },
      ],
      ending: { name: "귀환", how: "항구로 돌아온다", feeling: "안도" },
    });
    expect(bp.ok, bp.summary).toBe(true);

    // 1st make_place call without villageCanvas returns snow_north catalog (NOT hijacked by fixed composer!)
    const bounce = await call("make_place", { spec: { type: "village", name: "서리 항구", style: "snow_north" } });
    expect(bounce.ok).toBe(false);
    expect(bounce.notFailure).toBe(true);
    expect(bounce.cardText).toContain("sn-at-pack");

    // 2nd call with bespoke villageCanvas builds directly via VILLAGE_CANVAS_BUILDER
    const bld = firstDoorKit(ctx.project, "snow_north")!;
    const built = await call("make_place", {
      spec: {
        type: "village",
        name: "서리 항구",
        style: "snow_north",
        villageCanvas: {
          tilesetId: "snow_north",
          width: 36,
          height: 28,
          surfaces: [
            { material: "sn-at-water", ellipses: [{ x: 24, y: 2, w: 10, h: 8 }] },
            { material: "sn-at-pack", paths: [{ points: [{ x: 0, y: 20 }, { x: 16, y: 18 }, { x: 35, y: 22 }], width: 3 }] },
          ],
          buildings: [{ kitId: bld.id, x: 8, y: Math.max(2, 18 - bld.height), label: "어부 오두막" }],
        },
      },
    });
    expect(built.ok, built.summary).toBe(true);
    expect(built.summary).toContain("snow_north 직접 설계 캔버스");
    expect(built.summary).toContain("어부 오두막");
    expect(ctx.project.maps[built.mapIds![0]!]!.tilesetId).toBe("snow_north");
  });

  it("bounces live cyberpunk make_place without preset to canvas catalog instead of forcing static preset 0", async () => {
    const task = declared("사이버펑크 야시장 거리 하나 만들어 줘", { scope: "place" });
    const { ctx, call } = makeHarness(task, true);
    const bounce = await call("make_place", { spec: { type: "street", name: "네온 야시장", style: "cyberpunk" } });
    expect(bounce.ok).toBe(false);
    expect(bounce.notFailure).toBe(true);
    expect(bounce.cardText).toContain("cp-v1-at-sidewalk-on-tarmac");

    // Follow-up with bespoke cyberpunk villageCanvas builds cleanly without touching static preset 0
    const bld = firstDoorKit(ctx.project, "cyberpunk_city")!;
    const built = await call("make_place", {
      spec: {
        type: "street",
        name: "네온 야시장",
        style: "cyberpunk",
        villageCanvas: {
          tilesetId: "cyberpunk_city",
          width: 40,
          height: 30,
          surfaces: [
            { material: "cp-v1-at-canal-on-tarmac", paths: [{ points: [{ x: 30, y: 0 }, { x: 28, y: 15 }, { x: 33, y: 29 }], width: 3 }] },
            { material: "cp-v1-at-sidewalk-on-tarmac", paths: [{ points: [{ x: 0, y: 18 }, { x: 24, y: 16 }, { x: 24, y: 29 }], width: 3 }] },
          ],
          buildings: [{ kitId: bld.id, x: 8, y: Math.max(2, 16 - bld.height), label: "네온 상점" }],
        },
      },
    });
    expect(built.ok, built.summary).toBe(true);
    expect(built.summary).toContain("cyberpunk_city 직접 설계 캔버스");
    expect(ctx.project.maps[built.mapIds![0]!]!.tilesetId).toBe("cyberpunk_city");
  });

  it("produces genuinely distinct macro layouts on the same chipset via villageCanvas", () => {
    const project = createBlankProject();
    const bld = firstDoorKit(project, "snow_north")!;
    const build = (name: string, layout: VillageCanvasLayout) => {
      const r = layVillageCanvasInDraft(project, layout, {
        tilesetId: "snow_north",
        prepare: (W, H, tsId) => {
          const created = createMapTool.run(project, { name, width: W, height: H, tilesetId: tsId, border: "none" });
          return { map: project.maps[(created.data as { mapId: string }).mapId]! };
        },
      });
      return project.maps[(r.data as { mapId: string }).mapId]!;
    };
    const m1 = build("협곡 눈마을", {
      tilesetId: "snow_north", width: 40, height: 32,
      surfaces: [
        { material: "sn-at-water", paths: [{ points: [{ x: 32, y: 0 }, { x: 28, y: 16 }, { x: 34, y: 31 }], width: 5 }] },
        { material: "sn-at-pack", paths: [{ points: [{ x: 0, y: 8 }, { x: 18, y: 12 }, { x: 22, y: 31 }], width: 4 }] },
      ],
      buildings: [{ kitId: bld.id, x: 4, y: 4, label: "북쪽 집" }, { kitId: bld.id, x: 12, y: 18, label: "남쪽 집" }],
    });
    const m2 = build("호수 원형 마을", {
      tilesetId: "snow_north", width: 40, height: 32,
      surfaces: [
        { material: "sn-at-water", ellipses: [{ x: 11, y: 9, w: 18, h: 14 }] },
        { material: "sn-at-pack", paths: [{ points: [{ x: 5, y: 5 }, { x: 35, y: 5 }, { x: 35, y: 27 }, { x: 5, y: 27 }, { x: 5, y: 5 }], width: 3 }] },
      ],
      buildings: [{ kitId: bld.id, x: 28, y: 1, label: "호숫가 숙소" }, { kitId: bld.id, x: 2, y: 19, label: "나루터 집" }],
    });
    const sim = structureSimilarity(structureGrid(project, m1), structureGrid(project, m2));
    expect(sim).toBeLessThan(0.5);
  });

  it("provides a curated large-fantasy-city catalog for beodeul_city, excludes retired kits, applies houseSet skins via lookKit, and builds a 64x50 walled capital", () => {
    const project = createBlankProject();
    const ts = project.tilesets.beodeul_city!;
    const cat = villageCanvasCatalog(ts);
    expect(cat).toContain("bd-bgen-royal-terrace-palace");
    expect(cat).toContain("bd-bgen-twin-spire-cathedral");
    expect(cat).toContain("bd-bgen-harbour-customs-skybridge");
    expect(cat).toContain("bd-bgen-m100-balcony-grand-tavern");
    expect(cat).toContain("bd-bgen-m100-inner-castle-keep");
    expect(cat).toContain("bd-bgen-m100-storybook-country-inn");
    expect(cat).toContain("bd-bgen-m100-tshape-town-hall");
    expect(cat).toContain("bd-bgen-m100-thatch-cottage-1f");
    expect(cat).toContain("beodeul_grass");
    expect(cat).toContain("beodeul_stone_court");
    expect(cat).toContain("beodeul_plaza_autotile");
    expect(cat).toContain("beodeul_canal_lake_47");
    expect(cat).not.toContain("bd-object:sig_");
    expect(cat).toContain("bd-bgen-m100-village-bakery");
    expect(cat).toContain("bd-bgen-m100-timber-2f-townhouse");
    expect(cat).not.toContain("bd-block-shop-20x13");
    expect(cat).not.toContain("bd-block-port-14x8");
    expect(cat).not.toContain("beodeul_water_deep_sea");
    expect(cat).not.toContain("beodeul_ground_elven_marble");
    expect(cat).not.toContain("beodeul_dungeon_");
    expect(cat).not.toContain("bd-wall-ring-sample");

    // Retired kits across all 21 outdoor tilesets must never leak into villageCanvasCatalog
    for (const tid of ALL_OUTDOOR_TILESETS) {
      const t = project.tilesets[tid]!;
      const c = villageCanvasCatalog(t);
      for (const k of t.structureKits ?? []) {
        if ((k as { ai?: { supersededBy?: string } }).ai?.supersededBy) {
          expect(c, `retired kit ${k.id} leaked into ${tid} catalog`).not.toContain(`${k.id}(`);
        }
      }
    }

    // Activate slate-white houseSet look so lookKit swaps bd-house-* tiles to tex_beodeul_houses grafts
    ts.look = { textureKey: "tex_beodeul_looks", surface: "coast", houses: "white", stand: "pinewood", grain: "flowery", water: "clear" };
    const graftsBefore = (ts.tileGrafts ?? []).filter((g) => g.sourceChipset === "tex_beodeul_houses").length;

    const res = layVillageCanvasInDraft(project, {
      tilesetId: "beodeul_city",
      width: 64,
      height: 50,
      baseMaterial: "beodeul_grass",
      surfaces: [
        { material: "beodeul_stone_court", rects: [{ x: 4, y: 8, w: 56, h: 35 }] },
        {
          material: "beodeul_road_autotile",
          paths: [
            { points: [{ x: 31, y: 49 }, { x: 31, y: 21 }], width: 4 },
            { points: [{ x: 0, y: 25 }, { x: 63, y: 25 }], width: 3 },
          ],
        },
        { material: "beodeul_plaza_autotile", rects: [{ x: 22, y: 21, w: 18, h: 8 }] },
      ],
      wallRings: [{ x: 2, y: 2, w: 60, h: 46, gate: { x: 30 } }],
      buildings: [
        { kitId: "bd-bgen-royal-terrace-palace", x: 22, y: 9, label: "왕궁" },
        { kitId: "bd-house-mk-town-hall", x: 43, y: 11, label: "시청사" },
        { kitId: "bd-house-mk-bakery", x: 6, y: 31, label: "빵집" },
        { kitId: "bd-house-rv-r6-02", x: 12, y: 29, label: "청회색 열쇠점" },
        { kitId: "bd-house-h106_1", x: 46, y: 30, label: "살림집" },
      ],
      stamps: [
        { kitId: "bd-capital-fountain", x: 30, y: 23 },
        { kitId: "bd-capital-banner-pole", x: 28, y: 23 },
      ],
    }, {
      tilesetId: "beodeul_city",
      prepare: (W, H, tsId) => {
        const created = createMapTool.run(project, { name: "왕도 성곽 도시", width: W, height: H, tilesetId: tsId, border: "none" });
        return { map: project.maps[(created.data as { mapId: string }).mapId]! };
      },
    });
    const data = res.data as {
      mapId: string;
      errors: string[];
      doors: { piece: string; front: [number, number] }[];
      stats: { buildingsCount: number; doorsTotal: number; doorsReachable: number; buildingOverlaps: number; buildingsOnWater: number; stampedProps: number };
    };
    const map = project.maps[data.mapId]!;
    expect(data.errors, data.errors.join("; ")).toEqual([]);
    expect(map.lowerTiles.some((t) => t < 0)).toBe(false);
    expect(data.stats.buildingsCount).toBe(5);
    expect(data.stats.buildingOverlaps).toBe(0);
    expect(data.stats.buildingsOnWater).toBe(0);
    expect(data.stats.doorsTotal).toBe(5);
    expect(data.stats.doorsReachable).toBe(5);
    expect(data.doors.some((d) => d.piece === "bd-house-mk-bakery")).toBe(true);
    expect(data.doors.some((d) => d.piece === "bd-house-mk-town-hall")).toBe(true);
    expect(data.doors.some((d) => d.piece === "bd-house-rv-r6-02")).toBe(true);
    expect(data.stats.stampedProps).toBeGreaterThan(200);
    // lookKit must have applied remastered houseSet grafts (tex_beodeul_houses) for bd-house-h106_1!
    const graftsAfter = (ts.tileGrafts ?? []).filter((g) => g.sourceChipset === "tex_beodeul_houses").length;
    expect(graftsAfter).toBeGreaterThan(graftsBefore);
    // Stone town wall tiles stamped on north wall (y=2..7) and south wall (y=42..47)
    expect(map.upperTiles[2 * 64 + 15]!).toBeGreaterThanOrEqual(28_544);
    expect(map.upperTiles[42 * 64 + 15]!).toBeGreaterThanOrEqual(28_544);
  });

  it("clears upperTiles cleanly on re-lay (zero edit_place ghosts) and Y-sorts 3/4 roof-depth overlaps onto Layer 4", () => {
    const project = createBlankProject();
    const created = createMapTool.run(project, { name: "겹침 검증", width: 40, height: 32, tilesetId: "beodeul_city", border: "none" });
    const mapId = (created.data as { mapId: string }).mapId;

    // Pass 1: stamp a building at (26, 6)
    layVillageCanvasInDraft(project, {
      tilesetId: "beodeul_city",
      width: 40,
      height: 32,
      baseMaterial: "beodeul_stone_court",
      surfaces: [{ material: "beodeul_road_autotile", paths: [{ points: [{ x: 0, y: 26 }, { x: 39, y: 26 }], width: 3 }] }],
      buildings: [{ kitId: "bd-house-rv-r6-02", x: 26, y: 6 }],
    }, { tilesetId: "beodeul_city", prepare: () => ({ map: project.maps[mapId]! }) });
    expect(project.maps[mapId]!.upperTiles[10 * 40 + 29]!).toBeGreaterThanOrEqual(0);

    // Pass 2 on SAME mapId: remove (26,6) building & stack two buildings in 3/4 depth (front given FIRST to test Y-sort!)
    // Rear: bd-house-rv-r7-08 (10x10) at (6, 6) -> x=6..15, y=6..15, door at dx=4 (x=10, front=(10,16))
    // Front: bd-house-mk-jetty-house (5x7) at (13, 14) -> x=13..17, y=14..20 (roof rows y=14..15 overlap rear x=13..15 without blocking door x=10!)
    const res = layVillageCanvasInDraft(project, {
      tilesetId: "beodeul_city",
      width: 40,
      height: 32,
      baseMaterial: "beodeul_stone_court",
      surfaces: [
        { material: "beodeul_road_autotile", paths: [{ points: [{ x: 0, y: 22 }, { x: 39, y: 22 }], width: 3 }, { points: [{ x: 10, y: 22 }, { x: 10, y: 16 }], width: 2 }] },
      ],
      buildings: [
        { kitId: "bd-house-mk-jetty-house", x: 13, y: 14, label: "앞 2층집" },
        { kitId: "bd-house-rv-r7-08", x: 6, y: 6, label: "뒤 쌍박공" },
      ],
    }, { tilesetId: "beodeul_city", prepare: () => ({ map: project.maps[mapId]! }) });
    const data = res.data as { errors: string[]; stats: { buildingsCount: number; buildingOverlaps: number; doorsReachable: number; doorsTotal: number } };
    const map = project.maps[mapId]!;
    // Zero ghost pixels at old (26,6) building location!
    expect(map.upperTiles[10 * 40 + 29]).toBe(-1);
    // Clean 3/4 depth stack: 0 overlap errors, both doors reachable, Layer 3 holds rear wall & Layer 4 holds front roof!
    expect(data.errors, data.errors.join("; ")).toEqual([]);
    expect(data.stats.buildingsCount).toBe(2);
    expect(data.stats.buildingOverlaps).toBe(0);
    expect(data.stats.doorsReachable).toBe(data.stats.doorsTotal);
    const overlapCell = 15 * 40 + 14;
    expect(map.upperTiles[overlapCell]!).toBeGreaterThanOrEqual(0);
    expect(map.upperOverlayTiles?.[overlapCell] ?? -1).toBeGreaterThanOrEqual(0);
  });

  it("bounces live fantasy (beodeul_city) make_place directly to beodeulCanvasCatalog on call #1 and preserves legacy hints.layout bypass", async () => {
    const project = createBlankProject();
    expect(wantsOutdoorCanvas({ type: "village", name: "왕도", style: "fantasy", size: "large" }, project)).toBe("beodeul_city");
    expect(wantsOutdoorCanvas({ type: "village", name: "왕도", style: "fantasy", hints: { layout: { gather: { x: 20, y: 15 } } } }, project)).toBeUndefined();
    expect(wantsOutdoorCanvas({ type: "village", name: "왕도", style: "fantasy", hints: { terrainSeed: 42 } }, project)).toBeUndefined();

    const task = declared("중세 판타지 대형 왕도 성곽 도시 하나 만들어 줘", { scope: "place" });
    const { ctx, call } = makeHarness(task, true);
    const bounce = await call("make_place", { spec: { type: "village", name: "왕도 아스텔리아", style: "fantasy", size: "large" } });
    expect(bounce.ok).toBe(false);
    expect(bounce.notFailure).toBe(true);
    expect(bounce.cardText).toContain("beodeul_city");
    expect(bounce.cardText).toContain("bd-bgen-royal-terrace-palace");
    expect(bounce.cardText).toContain("bd-bgen-m100-balcony-grand-tavern");
    expect(bounce.cardText).not.toContain("bd-block-shop-20x13");

    const built = await call("make_place", {
      spec: {
        type: "village",
        name: "왕도 아스텔리아",
        style: "fantasy",
        villageCanvas: {
          tilesetId: "beodeul_city",
          width: 60,
          height: 46,
          surfaces: [
            { material: "beodeul_road_autotile", paths: [{ points: [{ x: 30, y: 45 }, { x: 30, y: 20 }], width: 4 }] },
            { material: "beodeul_plaza_autotile", rects: [{ x: 20, y: 18, w: 20, h: 10 }] },
          ],
          wallRings: [{ x: 3, y: 2, w: 54, h: 40, gate: { x: 29 } }],
          buildings: [
            { kitId: "bd-bgen-royal-terrace-palace", x: 21, y: 9, label: "왕궁" },
            { kitId: "bd-house-inn", x: 10, y: 24, label: "여관" },
          ],
        },
      },
    });
    expect(built.ok, built.summary).toBe(true);
    expect(built.summary).toContain("beodeul_city 직접 설계 캔버스");
    expect(ctx.project.maps[built.mapIds![0]!]!.tilesetId).toBe("beodeul_city");
  });

  it("upgrades beodeul_stone_court to curbed 47-blob plaza autotile, harmonizes terra roads, and adds organic soft road verges", () => {
    const project = createBlankProject();
    const ts = project.tilesets.beodeul_city!;
    ts.look = {
      textureKey: "tex_beodeul_looks",
      surface: "terra",
      houses: "white",
      stand: "oakwood",
      standKey: "tex_beodeul_stands",
      meadow: "clover",
      grain: "flowery",
      water: "clear",
      waterKey: "tex_beodeul_water",
    };
    let mapId = "";
    layVillageCanvasInDraft(project, {
      tilesetId: "beodeul_city",
      width: 44,
      height: 36,
      baseMaterial: "beodeul_grass",
      surfaces: [
        { material: "beodeul_stone_court", rects: [{ x: 10, y: 12, w: 22, h: 14 }] },
        { material: "beodeul_road_autotile", paths: [{ points: [{ x: 2, y: 18 }, { x: 40, y: 18 }], width: 2 }] },
      ],
      buildings: [
        { kitId: "bd-house-mk-inn", x: 12, y: 6, label: "여관" },
      ],
    }, {
      tilesetId: "beodeul_city",
      lookKey: "terra-harmony-test",
      prepare: (W, H, tid) => {
        mapId = (createMapTool.run(project, { name: "terra-test", width: W, height: H, tilesetId: tid, border: "none" }).data as { mapId: string }).mapId;
        return { map: project.maps[mapId]! };
      },
    });
    const map = project.maps[mapId]!;
    const plazaSet = new Set(ts.autotileGroups!.find((g) => g.id === "beodeul_plaza_autotile")!.memberTileIds);
    const roadSet = new Set(ts.autotileGroups!.find((g) => g.id === "beodeul_road_autotile")!.memberTileIds);
    // 1) Zero raw un-edged 1509 tiles — upgraded cleanly to curbed 47-blob beodeul_plaza_autotile!
    expect(map.lowerTiles.includes(1509)).toBe(false);
    expect(map.lowerTiles.some((t) => plazaSet.has(t))).toBe(true);
    // 2) Under terra surface look, chalk-white beodeul_road_autotile harmonizes into warm terracotta plaza autotile!
    expect(map.lowerTiles.some((t) => roadSet.has(t))).toBe(false);
    // 3) Soft road verge overlays applied on Layer 2 even under terra (where ground-dry is avoided)!
    const layer2Count = (map.lowerOverlayTiles ?? []).filter((t) => t >= 0).length;
    expect(layer2Count).toBeGreaterThan(20);
  });

  it("produces 0 terrain-audit defects on rural rivers, bridges, piers, ships, and walled capitals (protects water-borne structures & natural banks)", () => {
    const project = createBlankProject();
    // 1) Rural riverside mill village: natural grass banks + bridge + waterwheel + boat + overlapping roof stamp protection
    let ruralId = "";
    const ruralRes = layVillageCanvasInDraft(project, {
      tilesetId: "beodeul_city",
      width: 48,
      height: 38,
      baseMaterial: "beodeul_grass",
      surfaces: [
        { material: "beodeul_canal_lake_47", paths: [{ points: [{ x: 22, y: 0 }, { x: 24, y: 18 }, { x: 22, y: 37 }], width: 4 }] },
        { material: "farmland", rects: [{ x: 4, y: 25, w: 9, h: 6 }] },
        { material: "beodeul_sand_autotile", paths: [{ points: [{ x: 0, y: 18 }, { x: 22, y: 18 }], width: 2 }, { points: [{ x: 26, y: 18 }, { x: 47, y: 18 }], width: 2 }] },
      ],
      bridges: [{ kitId: "bd-bridge-arch", x: 22, y: 16 }],
      buildings: [
        { kitId: "bd-house-mill1", x: 16, y: 6, label: "풍차 제분소" },
        { kitId: "bd-house-mk-tithe-barn", x: 3, y: 17, label: "곡식 창고" },
        { kitId: "bd-house-mk-inn", x: 29, y: 7, label: "강변 여관" },
      ],
      stamps: [
        { kitId: "bd-pick-riverside-mill-waterwheel", x: 21, y: 10 },
        { kitId: "bd-v4-boat-bobbing", x: 23, y: 28 },
        // Deliberately collides with tithe-barn roof (x=3..12, y=17..21) — must be skipped with warning!
        { kitId: "bd-prop-well_roofed", x: 10, y: 18 },
      ],
    }, {
      tilesetId: "beodeul_city",
      prepare: (W, H, tid) => {
        ruralId = (createMapTool.run(project, { name: "강가 방앗간 마을", width: W, height: H, tilesetId: tid, border: "none" }).data as { mapId: string }).mapId;
        return { map: project.maps[ruralId]! };
      },
    });
    const ruralMap = project.maps[ruralId]!;
    const ruralAudit = auditMapTerrain(project, ruralMap);
    expect(ruralAudit.defects, JSON.stringify(ruralAudit.defects)).toEqual([]);
    expect((ruralRes.warnings ?? []).some((w) => w.includes("overlaps a building body"))).toBe(true);
    // Bridge, waterwheel, and boat registered in structurePlacements so repair_terrain never deletes them
    expect(ruralMap.structurePlacements?.some((p) => p.kitId === "bd-bridge-arch")).toBe(true);
    expect(ruralMap.structurePlacements?.some((p) => p.kitId === "bd-v4-boat-bobbing")).toBe(true);

    // 2) Walled capital with townhouse right against south watchtower & slightly off-center gate: auto-nudges & audits clean
    let capId = "";
    layVillageCanvasInDraft(project, {
      tilesetId: "beodeul_city",
      width: 64,
      height: 50,
      baseMaterial: "beodeul_grass",
      surfaces: [
        { material: "beodeul_plaza_autotile", rects: [{ x: 20, y: 21, w: 18, h: 7 }] },
        { material: "beodeul_road_autotile", paths: [{ points: [{ x: 30, y: 49 }, { x: 30, y: 27 }], width: 2 }] },
      ],
      wallRings: [{ x: 2, y: 2, w: 60, h: 46, gate: { x: 31 } }],
      buildings: [
        { kitId: "bd-bgen-royal-terrace-palace", x: 22, y: 8, label: "왕궁" },
        // Placed right against south watchtower band (y=35, h=6 -> door front y=41 hits tower)
        { kitId: "bd-house-h131_0", x: 17, y: 35, label: "남쪽 연립" },
      ],
    }, {
      tilesetId: "beodeul_city",
      prepare: (W, H, tid) => {
        capId = (createMapTool.run(project, { name: "성곽 왕도", width: W, height: H, tilesetId: tid, border: "none" }).data as { mapId: string }).mapId;
        return { map: project.maps[capId]! };
      },
    });
    const capAudit = auditMapTerrain(project, project.maps[capId]!);
    expect(capAudit.defects, JSON.stringify(capAudit.defects)).toEqual([]);
  });

  it("audits clean (0 false water/cliff/autotile defects) across non-Beodeul outdoor chipsets", () => {
    const project = createBlankProject();
    for (const tid of ["snow_north", "desert_east", "cyberpunk_city", "steampunk_city", "sengoku_edo"] as const) {
      const ts = project.tilesets[tid]!;
      const cat = villageCanvasCatalog(ts);
      const match = cat.match(/JSON shape example for [^:]+: (\{.*\})/);
      expect(match, `${tid} catalog sample missing`).toBeTruthy();
      const layout = JSON.parse(match![1]!) as VillageCanvasLayout;
      let mapId = "";
      layVillageCanvasInDraft(project, layout, {
        tilesetId: tid,
        prepare: (W, H, id) => {
          mapId = (createMapTool.run(project, { name: `audit_${id}`, width: W, height: H, tilesetId: id, border: "none" }).data as { mapId: string }).mapId;
          return { map: project.maps[mapId]! };
        },
      });
      const audit = auditMapTerrain(project, project.maps[mapId]!);
      expect(audit.defects, `${tid} defects: ${JSON.stringify(audit.defects)}`).toEqual([]);
    }
  });

  it("reports exact door & front coordinates (front = door.y + 1) for recessed courtyard, terrace, and passable-threshold buildings", () => {
    const project = createBlankProject();
    let mapId = "";
    const res = layVillageCanvasInDraft(project, {
      tilesetId: "beodeul_city",
      width: 56,
      height: 44,
      baseMaterial: "beodeul_grass",
      surfaces: [
        { material: "beodeul_road_autotile", paths: [{ points: [{ x: 28, y: 43 }, { x: 28, y: 20 }, { x: 10, y: 20 }, { x: 46, y: 20 }], width: 3 }] },
      ],
      buildings: [
        { kitId: "bd-bgen-coaching-inn-courtyard", x: 4, y: 6, label: "중정 여관" },
        { kitId: "bd-bgen-royal-terrace-palace", x: 24, y: 6, label: "테라스 궁전" },
        { kitId: "bd-bgen-m100-brick-awning-inn", x: 44, y: 14, label: "벽돌 여관" },
      ],
    }, {
      tilesetId: "beodeul_city",
      prepare: (W, H, tid) => {
        mapId = (createMapTool.run(project, { name: "문 좌표 검증 마을", width: W, height: H, tilesetId: tid, border: "none" }).data as { mapId: string }).mapId;
        return { map: project.maps[mapId]! };
      },
    });
    const doors = ((res.data as { doors?: { piece: string; door: [number, number]; front: [number, number] }[] } | undefined)?.doors) ?? [];
    expect(doors.length).toBeGreaterThanOrEqual(3);
    for (const d of doors) {
      expect(d.front[0], `${d.piece} front.x == door.x`).toBe(d.door[0]);
      expect(d.front[1], `${d.piece} front.y == door.y + 1`).toBe(d.door[1] + 1);
    }
    const courtyard = doors.find((d) => d.piece === "bd-bgen-coaching-inn-courtyard")!;
    // bd-bgen-coaching-inn-courtyard (16x13) has solid door at dy=9 (not dy=8, and front is dy=10, not y+13)
    expect(courtyard.door[1]).toBeLessThan(6 + 12);
    expect(courtyard.front[1]).toBe(courtyard.door[1] + 1);
  });
});
