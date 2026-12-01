import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { runTool } from "@/editor/tools/toolRunner";
import { buildV2SystemPrompt } from "@/ai/v2/prompt/systemPrompt";
import { createV2Tools } from "@/ai/v2/tools/verbs";
import { exposeV2Tools } from "@/ai/v2/tools/toolExposure";
import { clearTurnDeclaration, declareTurn } from "@/ai/v2/request/declaration";
import { V2Session } from "@/ai/v2/turn/session";
import { gameContentProblems } from "@/ai/v2/judge/gameChecks";
import { formatRegionPlaceNote, formatV2RegionNote } from "@/ai/intentDeclaration";
import { buildingEntrances, isEntranceArt } from "@/ai/v2/place/entrances";
import { isPassable } from "@/project/collision";
import { applyPassageGridToTileset, kitPassageGrid, resolveKitParts, validateKitParts } from "@/project/kitSemantics";
import type { Project, SectionStructureKitDef, TilesetDef } from "@/project/types";

function makeOutdoorProjectWithKits(): {
  ctx: { project: Project; currentMapId: string; assistantRun: boolean };
  mapId: string;
  interiorId: string;
} {
  const project = createBlankProject();
  const mapId = project.startMapId;
  const map = project.maps[mapId]!;
  map.width = 20;
  map.height = 16;
  map.lowerTiles = new Array(map.width * map.height).fill(0);
  map.upperTiles = new Array(map.width * map.height).fill(-1);
  map.mapRole = "village";
  project.startPos = { x: 2, y: 12 };

  const ts = project.tilesets[map.tilesetId]!;
  // Ensure passable floor (0), blocked wall (1), blocked door top (2), blocked door bottom (3), blocked wide door L/R (4, 5)
  while (ts.passability.length < 16) {
    ts.passability.push({ up: true, down: true, left: true, right: true });
    ts.priority.push("lower");
    ts.terrain.push(0);
    (ts.tileMeta ??= []).push({ label: "", description: "" });
  }
  ts.count = Math.max(ts.count, 16);
  const blocked = { up: false, down: false, left: false, right: false };
  ts.passability[0] = { up: true, down: true, left: true, right: true };
  for (const id of [1, 2, 3, 4, 5]) ts.passability[id] = { ...blocked };
  ts.tileMeta![1] = { label: "외벽", description: "", role: "wall" };
  ts.tileMeta![2] = { label: "건물 정면 상단", description: "", role: "building" };
  ts.tileMeta![3] = { label: "건물 정면 하단", description: "", role: "building" };
  ts.tileMeta![4] = { label: "상가 전면 좌", description: "", role: "building" };
  ts.tileMeta![5] = { label: "상가 전면 우", description: "", role: "building" };

  // 1) Tall 1x2 door house kit (3x3, entrance at dx=1, dy=1, w=1, h=2)
  const tallDoorHouse: SectionStructureKitDef = {
    id: "test-tall-door-house",
    kind: "section",
    name: "시험 살림집",
    width: 3,
    height: 3,
    rows: [
      { tiles: [-1, -1, -1], upperTiles: [1, 1, 1] },
      { tiles: [-1, -1, -1], upperTiles: [1, 2, 1] },
      { tiles: [-1, -1, -1], upperTiles: [1, 3, 1] },
    ],
    parts: [{ id: "door", kind: "entrance", dx: 1, dy: 1, w: 1, h: 2 }],
    learnedFrom: "pack-preset",
    ai: { tags: ["tall", "집"] },
  };

  // 2) Wide 2x1 door shop kit without "문" in tile labels (4x2, entrance at dx=1, dy=1, w=2, h=1)
  const wideDoorShop: SectionStructureKitDef = {
    id: "test-wide-door-shop",
    kind: "section",
    name: "시험 상점",
    width: 4,
    height: 2,
    rows: [
      { tiles: [-1, -1, -1], upperTiles: [1, 1, 1, 1] },
      { tiles: [-1, -1, -1], upperTiles: [1, 4, 5, 1] },
    ],
    parts: [{ id: "door", kind: "entrance", dx: 1, dy: 1, w: 2, h: 1 }],
    learnedFrom: "pack-preset",
    ai: { tags: ["tall", "상점"] },
  };
  ts.structureKits = [...(ts.structureKits ?? []), tallDoorHouse, wideDoorShop];

  // Add a second tileset to test cross-tileset stamp_object entrance grafting
  const otherTs: TilesetDef = {
    ...structuredClone(ts),
    id: "other_theme_ts",
    name: "다른 테마 칩셋",
    structureKits: [
      {
        id: "other-house",
        kind: "section",
        name: "타 칩셋 주택",
        width: 3,
        height: 2,
        rows: [
          { tiles: [-1, -1, -1], upperTiles: [1, 1, 1] },
          { tiles: [-1, -1, -1], upperTiles: [1, 3, 1] },
        ],
        parts: [{ id: "door", kind: "entrance", dx: 1, dy: 1, w: 1, h: 1 }],
        learnedFrom: "pack-preset",
      },
    ],
  };
  project.tilesets[otherTs.id] = otherTs;

  // Create a simple interior map with south exit at (5, 7)
  const interiorId = "map_interior_test";
  project.maps[interiorId] = {
    ...structuredClone(map),
    id: interiorId,
    name: "시험 집 실내",
    width: 10,
    height: 8,
    mapRole: "interior",
    lowerTiles: new Array(10 * 8).fill(0),
    upperTiles: new Array(10 * 8).fill(-1),
    events: [],
  };

  return { ctx: { project, currentMapId: mapId, assistantRun: true }, mapId, interiorId };
}

describe("house interior & proper door transfer events", () => {
  it("stamp_tileset_object returns building entrance & front coordinates for house kits", () => {
    const { ctx, mapId } = makeOutdoorProjectWithKits();
    const res = runTool(ctx, "stamp_tileset_object", {
      mapId,
      objectId: "test-tall-door-house",
      at: { x: 6, y: 4 },
    });
    expect(res.ok, res.summary).toBe(true);
    const data = res.data as {
      entrances?: { x: number; y: number; width: number; front: { x: number; y: number } }[];
      doorCells?: { x: number; y: number }[];
    };
    // Entrance part has dy=1, h=2 -> bottom door row is 4 + 1 + 2 - 1 = 6, front is (7, 7)
    expect(data.entrances).toEqual([
      expect.objectContaining({ x: 7, y: 6, width: 1, front: { x: 7, y: 7 } }),
    ]);
    expect(data.doorCells).toEqual([{ x: 7, y: 6 }]);
    expect(res.summary).toContain("(7,6)");
    expect(res.summary).toContain("(7,7)");
  });

  it("stamp_object registers grafted cross-tileset building entrances so create_transfer_pair binds onto the real door", () => {
    const { ctx, mapId, interiorId } = makeOutdoorProjectWithKits();
    const stamped = runTool(ctx, "stamp_object", {
      mapId,
      objectId: "kit:other_theme_ts/other-house",
      x: 10,
      y: 5,
    });
    expect(stamped.ok, stamped.summary).toBe(true);
    const sData = stamped.data as {
      entrances?: { x: number; y: number; note: string }[];
      parts?: { kind: string; x: number; y: number; front?: { x: number; y: number } }[];
    };
    expect(sData.entrances).toEqual([
      expect.objectContaining({ x: 11, y: 6 }),
    ]);
    expect(sData.parts).toEqual([
      expect.objectContaining({ kind: "entrance", x: 11, y: 6, front: { x: 11, y: 7 } }),
    ]);
    // Target tileset now recognizes the grafted door cell natively
    expect(isEntranceArt(ctx.project, ctx.project.maps[mapId]!, 11, 6)).toBe(true);
    expect(buildingEntrances(ctx.project, ctx.project.maps[mapId]!).some((e) => e.x === 11 && e.y === 6)).toBe(true);

    // Passing the blocked door cell (11,6) directly binds bump trigger on (11,6) with landing at (11,7)
    const pair = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 11, y: 6 },
      b: { mapId: interiorId, x: 5, y: 7 },
    });
    expect(pair.ok, pair.summary).toBe(true);
    const pData = pair.data as { gateA: { x: number; y: number }; landingA: { x: number; y: number }; bumpDoor?: { a: boolean } };
    expect(pData.gateA).toEqual({ x: 11, y: 6 });
    expect(pData.landingA).toEqual({ x: 11, y: 7 });
    expect(pData.bumpDoor?.a).toBe(true);
  });

  it("create_transfer_pair walks down tall 1x2 doors and snaps near-miss house wall coordinates to the real door", () => {
    const { ctx, mapId, interiorId } = makeOutdoorProjectWithKits();
    runTool(ctx, "stamp_tileset_object", { mapId, objectId: "test-tall-door-house", at: { x: 6, y: 4 } });

    // 1) Passing upper tile of 1x2 door (7,5) binds to bottom door tile (7,6) with front landing (7,7)
    const pairTall = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 7, y: 5 },
      b: { mapId: interiorId, x: 5, y: 7 },
    });
    expect(pairTall.ok, pairTall.summary).toBe(true);
    const tallData = pairTall.data as { gateA: { x: number; y: number }; landingA: { x: number; y: number } };
    expect(tallData.gateA).toEqual({ x: 7, y: 6 });
    expect(tallData.landingA).toEqual({ x: 7, y: 7 });

    // 2) On a fresh map, passing the wall tile (6,6) right beside the door (7,6) snaps onto the real door (7,6)
    const second = makeOutdoorProjectWithKits();
    runTool(second.ctx, "stamp_tileset_object", { mapId: second.mapId, objectId: "test-tall-door-house", at: { x: 6, y: 4 } });
    const pairSnap = runTool(second.ctx, "create_transfer_pair", {
      a: { mapId: second.mapId, x: 6, y: 6 },
      b: { mapId: second.interiorId, x: 5, y: 7 },
    });
    expect(pairSnap.ok, pairSnap.summary).toBe(true);
    const snapData = pairSnap.data as { gateA: { x: number; y: number }; landingA: { x: number; y: number } };
    expect(snapData.gateA).toEqual({ x: 7, y: 6 });
    expect(snapData.landingA).toEqual({ x: 7, y: 7 });
  });

  it("create_transfer_pair widens 2-tile declared building doors even when tile labels do not include '문'", () => {
    const { ctx, mapId, interiorId } = makeOutdoorProjectWithKits();
    runTool(ctx, "stamp_tileset_object", { mapId, objectId: "test-wide-door-shop", at: { x: 5, y: 5 } });
    const pair = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 6, y: 6 },
      b: { mapId: interiorId, x: 5, y: 7 },
    });
    expect(pair.ok, pair.summary).toBe(true);
    const data = pair.data as { gateA: { x: number; y: number }; widenedEventIdsA?: string[] };
    expect(data.gateA).toEqual({ x: 6, y: 6 });
    expect(data.widenedEventIdsA?.length).toBe(1);
    const rightTrigger = ctx.project.maps[mapId]!.events.find((e) => e.x === 7 && e.y === 6);
    expect(rightTrigger).toBeDefined();
    expect(isPassable(ctx.project, ctx.project.maps[mapId]!, 7, 6)).toBe(false);
    expect(rightTrigger!.pages?.[0]?.priority).toBe("same");
  });

  it("v2 tools expose create_transfer_pair on declared place/region house requests while keeping undeclared blank-start lazy", () => {
    const blank = createBlankProject();
    const built = createBlankProject();
    built.maps[built.startMapId]!.upperTiles[0] = 1;
    const shoot = (p: Project, task: string) => {
      const env = {
        ctx: { project: p, currentMapId: p.startMapId, assistantRun: true },
        request: { task, provider: "local-cli:claude", mapIds: [], project: p, projectKey: "golden-key" },
        emit() {}, record() {}, sideChat: async () => "{}", render: async () => "", checkpoint: async () => {},
      } as never;
      const exposure = exposeV2Tools(env, createV2Tools(env, new V2Session()));
      const sys = buildV2SystemPrompt(p, p.startMapId, task, undefined, "golden-key");
      return {
        text: sys.join("\n"),
        chars: sys.reduce((n, b) => n + b.length, 0),
        upFront: exposure.tools.map((t) => t.name),
        lazy: [...exposure.lazy.keys()],
      };
    };

    const houseTask = "마을에 집 하나 지어 줘";
    declareTurn(houseTask, { scope: "place", topics: ["maps"] });
    try {
      const house = shoot(built, houseTask);
      expect(house.upFront).toContain("create_transfer_pair");
      expect([...house.upFront, ...house.lazy]).toContain("build_region_place");
      expect([...house.upFront, ...house.lazy]).toContain("build_hand_interior_room");
    } finally {
      clearTurnDeclaration(houseTask);
    }

    const blankPlace = shoot(blank, "촌장 집 맵을 만들어 줘.");
    expect(blankPlace.upFront).not.toContain("create_transfer_pair");
    expect(blankPlace.lazy).toContain("create_transfer_pair");

    // Fast-apply region turn exposes create_transfer_pair + build_region_place + build_hand_interior_room up front
    const scope = { mapId: built.startMapId, region: { x: 2, y: 3, width: 10, height: 10 } };
    const regionTask = `${formatRegionPlaceNote(scope, "여기 집 만들어 줘", "beodeul_city")}\n여기 집 만들어 줘`;
    const regionShot = shoot(built, regionTask);
    expect(regionShot.upFront).toContain("create_transfer_pair");
    expect(regionShot.upFront).toContain("build_region_place");
    expect(regionShot.upFront).toContain("build_hand_interior_room");

    const village = shoot(blank, "작은 마을 하나 만들어 줘");
    expect(village.text).not.toContain("[Interior catalog —");

    // Region note supports modern_city & murim_wuxia while keeping jp_city on its own building tools
    expect(formatRegionPlaceNote(scope, "여기 집 만들어 줘", "modern_city")).toContain('kind:"house"');
    expect(formatRegionPlaceNote(scope, "여기 집 만들어 줘", "murim_wuxia")).toContain('kind:"house"');
    expect(formatV2RegionNote(scope, "여기 상점 만들어 줘", "jp_city")).not.toContain("build_region_place");
  });

  it("gameContentProblems flags unlinked newly-built house without interior and off-door transfers", () => {
    const { ctx, mapId, interiorId } = makeOutdoorProjectWithKits();
    const before = structuredClone(ctx.project);

    // Stamp a house on the outdoor map without creating an interior or door transfer
    runTool(ctx, "stamp_tileset_object", { mapId, objectId: "test-tall-door-house", at: { x: 6, y: 4 } });
    const missingInterior = gameContentProblems(before, ctx.project, "마을에 집 하나 지어 줘");
    expect(missingInterior.some((f) => f.id === "집 실내" && f.variant === "no-interior")).toBe(true);

    // Exterior-only request does not trigger the missing-interior finding
    const exteriorOnly = gameContentProblems(before, ctx.project, "마을에 집 하나 외관만 지어 줘");
    expect(exteriorOnly.some((f) => f.id === "집 실내")).toBe(false);

    // Placing a manual transfer event off-door beside the real door (8,7 instead of 7,6) triggers 출입구/off-art
    ctx.project.maps[mapId]!.events.push({
      id: "ev_bad_door",
      name: "잘못된 문",
      x: 8,
      y: 7,
      trigger: { kind: "playerTouch" },
      commands: [],
      pages: [{
        id: "ev_bad_door_p0",
        name: "출입구",
        conditions: [],
        graphic: { transparent: true },
        trigger: { kind: "playerTouch" },
        priority: "below",
        overlapForbidden: false,
        movement: { type: "fixed", speed: 3, frequency: 3 },
        commands: [{ kind: "transfer", mapId: interiorId, x: 5, y: 6, direction: "up", fade: "black" }],
      }],
    });
    const offDoor = gameContentProblems(before, ctx.project, "집 문 연결해 줘");
    expect(offDoor.some((f) => f.id === "출입구" && f.variant === "off-art")).toBe(true);
  });

  it("kitSemantics resolves entrance/interact/keeper parts and applies '*' overhead canopy passage cleanly", () => {
    const { ctx, mapId } = makeOutdoorProjectWithKits();
    const ts = ctx.project.tilesets[ctx.project.maps[mapId]!.tilesetId]!;
    // Add a dedicated 2x2 canopy tree kit with unique tiles (10,11 canopy, 12,13 trunk) + an interactable counter kit
    const blocked = { up: false, down: false, left: false, right: false };
    for (const id of [10, 11, 12, 13]) {
      ts.passability[id] = { ...blocked };
      ts.priority[id] = "upper";
    }
    const treeKit: SectionStructureKitDef = {
      id: "test-canopy-tree",
      kind: "section",
      name: "시험 수관 나무",
      width: 2,
      height: 2,
      rows: [
        { tiles: [-1, -1], upperTiles: [10, 11] },
        { tiles: [-1, -1], upperTiles: [12, 13] },
      ],
      learnedFrom: "pack-preset",
    };
    const counterKit: SectionStructureKitDef = {
      id: "test-inn-counter",
      kind: "section",
      name: "시험 객잔 계산대",
      width: 3,
      height: 2,
      rows: [
        { tiles: [-1, -1, -1], upperTiles: [1, 1, 1] },
        { tiles: [-1, -1, -1], upperTiles: [1, 1, 1] },
      ],
      parts: [
        { id: "keeper_1", kind: "keeper", dx: 1, dy: 0, w: 1, h: 1, facing: "down" },
        { id: "front_1", kind: "interact", dx: 0, dy: 1, w: 3, h: 1, approach: { dx: 1, dy: 2 }, note: "손님 주문" },
      ],
      learnedFrom: "pack-preset",
    };
    ts.structureKits = [...(ts.structureKits ?? []), treeKit, counterKit];

    expect(kitPassageGrid(ts, treeKit)).toEqual(["XX", "XX"]);
    const applied = applyPassageGridToTileset(ts, treeKit, ["**", "XX"]);
    expect(applied.updatedTiles).toBe(4);
    expect(kitPassageGrid(ts, treeKit)).toEqual(["**", "XX"]);
    expect(ts.priority[10]).toBe("upper");
    expect(ts.passability[10]!.up).toBe(true);

    expect(validateKitParts(counterKit, counterKit.parts!)).toEqual([]);
    const resolved = resolveKitParts(counterKit, { x: 4, y: 5 });
    expect(resolved).toEqual([
      expect.objectContaining({ id: "keeper_1", kind: "keeper", x: 5, y: 5, facing: "down" }),
      expect.objectContaining({ id: "front_1", kind: "interact", x: 4, y: 6, width: 3, front: { x: 5, y: 7 } }),
    ]);

    const stamped = runTool(ctx, "stamp_tileset_object", { mapId, objectId: "test-inn-counter", at: { x: 4, y: 5 } });
    expect(stamped.ok, stamped.summary).toBe(true);
    expect(stamped.summary).toContain("점원 (5,5)");
    expect(stamped.summary).toContain("조사 (4,6) 3×1 [접근 (5,7)]");
  });
});
