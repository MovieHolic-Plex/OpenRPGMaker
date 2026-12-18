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
import { preCheck } from "@/ai/v2/loop/argGuard";
import { summarizeMapEntrances } from "@/ai/v2/place/doorHouse";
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

  it("detects passable-threshold doors, widens 2-tile interior exits, snaps off-by-one room exits, allows 4-way doorAt, and promotes solid-door upsert_event", () => {
    const { ctx, mapId, interiorId } = makeOutdoorProjectWithKits();
    const map = ctx.project.maps[mapId]!;
    const ts = ctx.project.tilesets[map.tilesetId]!;
    // Passable threshold door kit (like joseon_baram / bd-v5-bld-*): dy=1 is solid door, dy=2 is passable doorstep marked as entrance
    ts.passability[6] = { up: true, down: true, left: true, right: true };
    ts.tileMeta![6] = { label: "디딤돌", description: "", role: "prop", passage: "passable" };
    const thresholdHouse: SectionStructureKitDef = {
      id: "test-threshold-house",
      kind: "section",
      name: "디딤돌 여관",
      width: 3,
      height: 3,
      rows: [
        { tiles: [-1, -1, -1], upperTiles: [1, 1, 1] },
        { tiles: [-1, -1, -1], upperTiles: [1, 3, 1] },
        { tiles: [-1, -1, -1], upperTiles: [-1, 6, -1] },
      ],
      parts: [{ id: "door", kind: "entrance", dx: 1, dy: 2, w: 1, h: 1 }],
      learnedFrom: "pack-preset",
    };
    ts.structureKits = [...(ts.structureKits ?? []), thresholdHouse];
    // Stamp threshold house at (4,4): door solid at (5,5), doorstep passable at (5,6)
    map.upperTiles[4 * map.width + 4] = 1; map.upperTiles[4 * map.width + 5] = 1; map.upperTiles[4 * map.width + 6] = 1;
    map.upperTiles[5 * map.width + 4] = 1; map.upperTiles[5 * map.width + 5] = 3; map.upperTiles[5 * map.width + 6] = 1;
    map.upperTiles[6 * map.width + 5] = 6;
    const found = buildingEntrances(ctx.project, map);
    expect(found.some((e) => e.x === 5 && e.y === 5 && e.front.x === 5 && e.front.y === 6)).toBe(true);
    expect(isEntranceArt(ctx.project, map, 5, 5)).toBe(true);

    // Interior with solid outer wall and 2-tile south exit gap at (4,7)-(5,7)
    const inn = ctx.project.maps[interiorId]!;
    for (let x = 0; x < inn.width; x++) {
      inn.lowerTiles[0 * inn.width + x] = 1;
      inn.lowerTiles[(inn.height - 1) * inn.width + x] = x === 4 || x === 5 ? 0 : 1;
    }
    for (let y = 0; y < inn.height; y++) {
      inn.lowerTiles[y * inn.width + 0] = 1;
      inn.lowerTiles[y * inn.width + (inn.width - 1)] = 1;
    }

    // 1-tile exterior door ↔ 2-tile interior exit: single-cell call snaps to exit & surfaces spanHint without silently overriding, then explicit width:2 upgrades both cells cleanly
    const linked = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 5, y: 6, doorAt: { x: 5, y: 5 } },
      b: { mapId: interiorId, x: 3, y: 7 },
    }, { dryRun: false });
    expect(linked.ok, linked.summary).toBe(true);
    const linkedData = linked.data as { spanHints?: string[] };
    expect(linkedData.spanHints?.some((h) => h.includes("width:2"))).toBe(true);

    const upgraded = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 5, y: 5 },
      b: { mapId: interiorId, x: 4, y: 7, width: 2 },
    }, { dryRun: false });
    expect(upgraded.ok, upgraded.summary).toBe(true);
    const innAfterLink = ctx.project.maps[interiorId]!;
    const mapAfterLink = ctx.project.maps[mapId]!;
    const innExits = innAfterLink.events.filter((e) => e.y === 7 && (e.x === 4 || e.x === 5));
    expect(innExits.length).toBe(2);

    // summarizeMapEntrances surfaces buildingDoors, roomExits, and transfers
    const outSummary = summarizeMapEntrances(ctx.project, mapAfterLink);
    expect(outSummary.buildingDoors?.some((d) => d.door[0] === 5 && d.door[1] === 5 && d.front[0] === 5 && d.front[1] === 6 && !!d.linkedTo)).toBe(true);
    expect(outSummary.transfers?.length).toBeGreaterThanOrEqual(1);
    const innSummary = summarizeMapEntrances(ctx.project, innAfterLink);
    expect(innSummary.roomExits?.some((r) => r.kind === "south-exit" && r.x === 4 && r.y === 7 && r.width === 2)).toBe(true);

    // 4-way doorAt (west-facing door at (12,5), front at (11,5)) works without transfer-door-mismatch
    ctx.project.maps[mapId]!.upperTiles[5 * mapAfterLink.width + 12] = 3;
    const westLink = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 11, y: 5, doorAt: { x: 12, y: 5 } },
      b: { mapId: interiorId, x: 8, y: 5 },
    }, { dryRun: false });
    expect(westLink.ok, westLink.summary).toBe(true);
    const westData = westLink.data as { gateA: { x: number; y: number }; landingA: { x: number; y: number } };
    expect(westData.gateA).toEqual({ x: 12, y: 5 });
    expect(westData.landingA).toEqual({ x: 11, y: 5 });

    // Direct upsert_event with playerTouch transfer on a solid door cell auto-promotes to bump (same + overlapForbidden) and stays on door cell
    ctx.project.maps[mapId]!.upperTiles[9 * mapAfterLink.width + 10] = 3;
    const manualDoor = runTool(ctx, "upsert_event", {
      mapId,
      event: {
        id: "ev_manual_door",
        x: 10,
        y: 9,
        pages: [{
          id: "p0",
          conditions: [],
          trigger: { kind: "playerTouch" },
          priority: "below",
          commands: [{ kind: "transfer", mapId: interiorId, x: 4, y: 6, direction: "up" }],
        }],
      },
    }, { dryRun: false });
    expect(manualDoor.ok, manualDoor.summary).toBe(true);
    const saved = ctx.project.maps[mapId]!.events.find((e) => e.id === "ev_manual_door")!;
    expect({ x: saved.x, y: saved.y }).toEqual({ x: 10, y: 9 });
    expect(saved.pages?.[0]?.priority).toBe("same");
    expect(saved.pages?.[0]?.overlapForbidden).toBe(true);
  });

  it("create_transfer_pair supports LLM-judged multi-cell vertical/horizontal spans with 1:1 lane landings and lossless edgePassages", () => {
    const { ctx, mapId } = makeOutdoorProjectWithKits();
    const fieldId = "map_east_field";
    const mA = ctx.project.maps[mapId]!;
    // Block east edge of mA except y=5..7 (3-tile vertical non-road open-gap)
    for (let y = 0; y < mA.height; y++) {
      if (y < 5 || y > 7) mA.upperTiles[y * mA.width + (mA.width - 1)] = 1;
    }
    const mB = {
      ...structuredClone(mA),
      id: fieldId,
      name: "동쪽 들판",
      upperTiles: new Array(mA.width * mA.height).fill(-1),
      events: [],
    };
    for (let y = 0; y < mB.height; y++) {
      if (y < 5 || y > 7) mB.upperTiles[y * mB.width + 0] = 1;
    }
    ctx.project.maps[fieldId] = mB;

    // summarizeMapEntrances surfaces non-road open-gap with exact vertical height:3
    const sumA = summarizeMapEntrances(ctx.project, mA);
    expect(sumA.edgePassages?.some((p) => p.side === "east" && p.kind === "open-gap" && p.x === mA.width - 1 && p.y === 5 && p.height === 3)).toBe(true);

    // LLM calls create_transfer_pair with explicit height:3 on both ends → 1:1 lane landings
    const res = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: mA.width - 1, y: 5, height: 3 },
      b: { mapId: fieldId, x: 0, y: 5, height: 3 },
    }, { dryRun: false });
    expect(res.ok, res.summary).toBe(true);
    const data = res.data as { gatesA: { x: number; y: number }[]; landingsB: { x: number; y: number }[]; gatesB: { x: number; y: number }[]; landingsA: { x: number; y: number }[] };
    expect(data.gatesA).toEqual([{ x: mA.width - 1, y: 5 }, { x: mA.width - 1, y: 6 }, { x: mA.width - 1, y: 7 }]);
    expect(data.landingsB).toEqual([{ x: 1, y: 5 }, { x: 1, y: 6 }, { x: 1, y: 7 }]);
    expect(data.gatesB).toEqual([{ x: 0, y: 5 }, { x: 0, y: 6 }, { x: 0, y: 7 }]);
    expect(data.landingsA).toEqual([{ x: mA.width - 2, y: 5 }, { x: mA.width - 2, y: 6 }, { x: mA.width - 2, y: 7 }]);

    // Verify each lane transfers 1:1 to its matching y coordinate
    for (const y of [5, 6, 7]) {
      const evA = ctx.project.maps[mapId]!.events.find((e) => e.x === mA.width - 1 && e.y === y);
      const trA = evA?.pages?.[0]?.commands.find((c) => c.kind === "transfer") as { x: number; y: number; direction: string } | undefined;
      expect(trA).toMatchObject({ x: 1, y, direction: "right" });
    }

    // lock_door locks ALL 3 vertical lanes consistently and steps back in the same front direction ("left") on every lane
    ctx.project.switches = [...(ctx.project.switches ?? []), { id: "sw_gate_open", name: "관문 개방" }];
    const locked = runTool(ctx, "lock_door", {
      mapId,
      x: mA.width - 2,
      y: 6,
      unlockWhen: { switchId: "sw_gate_open" },
      lockedText: "관문이 잠겨 있다.",
    }, { dryRun: false });
    expect(locked.ok, locked.summary).toBe(true);
    const lockData = locked.data as { eventIds: string[] };
    expect(lockData.eventIds.length).toBe(3);
    for (const y of [5, 6, 7]) {
      const ev = ctx.project.maps[mapId]!.events.find((e) => e.x === mA.width - 1 && e.y === y)!;
      const lockedPage = ev.pages?.find((p) => p.id.endsWith("_locked"));
      const move = lockedPage?.commands.find((c) => c.kind === "moveEvent") as { route?: { moves?: Array<{ dir?: string }> } } | undefined;
      expect(move?.route?.moves?.[0]?.dir).toBe("left");
    }

    // Re-running create_transfer_pair on the already-locked 3-lane opening preserves all lock pages/conditions
    const relinkLocked = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: mA.width - 1, y: 5, height: 3 },
      b: { mapId: fieldId, x: 0, y: 5, height: 3 },
    }, { dryRun: false });
    expect(relinkLocked.ok, relinkLocked.summary).toBe(true);
    for (const y of [5, 6, 7]) {
      const ev = ctx.project.maps[mapId]!.events.find((e) => e.x === mA.width - 1 && e.y === y)!;
      expect(ev.pages?.some((p) => p.id.endsWith("_locked"))).toBe(true);
    }
  });

  it("enforces multi-cell safety guards: rejects blocked non-door walls, honors doorAt, avoids third-map touch landings, avoids same-map gate landings, and keeps lock_door within one opening", () => {
    const { ctx, mapId, interiorId } = makeOutdoorProjectWithKits();
    const curMap = () => ctx.project.maps[mapId]!;

    // 1) Reject blocked non-door wall span (tile 1 = solid wall, not door art)
    curMap().upperTiles[3 * curMap().width + 4] = 1;
    curMap().upperTiles[3 * curMap().width + 5] = 1;
    const wallAttempt = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 4, y: 3, width: 2 },
      b: { mapId: interiorId, x: 4, y: 7, width: 2 },
    }, { dryRun: false });
    expect(wallAttempt.ok).toBe(false);
    expect(wallAttempt.issues?.[0]?.code).toBe("transfer-blocked-non-door");

    // 2) Honor west doorAt on single-cell A when B is widened to width:2
    curMap().upperTiles[6 * curMap().width + 4] = 3; // solid door tile at (4,6)
    const westWithWideB = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 5, y: 6, doorAt: { x: 4, y: 6 } },
      b: { mapId: interiorId, x: 4, y: 7, width: 2 },
    }, { dryRun: false });
    expect(westWithWideB.ok, westWithWideB.summary).toBe(true);
    const wData = westWithWideB.data as { gateA: { x: number; y: number }; landingA: { x: number; y: number } };
    expect(wData.gateA).toEqual({ x: 4, y: 6 });
    expect(wData.landingA).toEqual({ x: 5, y: 6 });

    // 2b) Reject doorAt offset parallel to a multi-cell span (would overlap landing onto sibling gate)
    const parallelDoorAt = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 5, y: 8, width: 2, doorAt: { x: 6, y: 8 } },
      b: { mapId: interiorId, x: 4, y: 6, width: 2 },
    }, { dryRun: false });
    expect(parallelDoorAt.ok).toBe(false);
    expect(parallelDoorAt.issues?.[0]?.code).toBe("transfer-invalid-door-at");

    // 3) Root commands + playerTouch on blocked door promotes cleanly without double-routing error
    curMap().upperTiles[10 * curMap().width + 8] = 3;
    const rootDoor = runTool(ctx, "upsert_event", {
      mapId,
      event: {
        id: "ev_root_door",
        x: 8,
        y: 10,
        trigger: { kind: "playerTouch" },
        commands: [{ kind: "transfer", mapId: interiorId, x: 4, y: 6, direction: "up" }],
      },
    }, { dryRun: false });
    expect(rootDoor.ok, rootDoor.summary).toBe(true);
    const savedRoot = curMap().events.find((e) => e.id === "ev_root_door")!;
    expect(savedRoot.x).toBe(8);
    expect(savedRoot.y).toBe(10);
    expect(savedRoot.pages?.[0]?.priority).toBe("same");
    expect(savedRoot.pages?.[0]?.overlapForbidden).toBe(true);

    // 4) lock_door groups by shared opening identity and does not spill around a corner into a separate gate
    const cornerA = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 10, y: 5, width: 2 },
      b: { mapId: interiorId, x: 2, y: 2, width: 2 },
    }, { dryRun: false });
    expect(cornerA.ok, cornerA.summary).toBe(true);
    const separateB = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 11, y: 4 },
      b: { mapId: interiorId, x: 8, y: 6 },
    }, { dryRun: false });
    expect(separateB.ok, separateB.summary).toBe(true);
    expect((separateB.data as { gateA: { x: number; y: number } }).gateA).toEqual({ x: 11, y: 4 });
    ctx.project.switches = [...(ctx.project.switches ?? []), { id: "sw_corner_key", name: "열쇠" }];
    const lockCorner = runTool(ctx, "lock_door", {
      mapId,
      x: 10,
      y: 5,
      unlockWhen: { switchId: "sw_corner_key" },
      lockedText: "잠겨 있다.",
    }, { dryRun: false });
    expect(lockCorner.ok, lockCorner.summary).toBe(true);
    expect((lockCorner.data as { eventIds: string[] }).eventIds.length).toBe(2);
    // Separate gate at (11,4) around the corner stays unlocked
    const sepEv = curMap().events.find((e) => e.x === 11 && e.y === 4)!;
    expect(sepEv).toBeDefined();
    expect(sepEv.pages?.some((p) => p.id.endsWith("_locked"))).toBe(false);

    // 5) Same-map multi-cell pair never lands on the other side's gate
    const sameMapPair = runTool(ctx, "create_transfer_pair", {
      a: { mapId: interiorId, x: 3, y: 4, width: 2 },
      b: { mapId: interiorId, x: 3, y: 3 },
    }, { dryRun: false });
    expect(sameMapPair.ok, sameMapPair.summary).toBe(true);
    const sd = sameMapPair.data as { gatesA: { x: number; y: number }[]; landingsB: { x: number; y: number }[] };
    const gASet = new Set(sd.gatesA.map((p) => `${p.x},${p.y}`));
    for (const lb of sd.landingsB) expect(gASet.has(`${lb.x},${lb.y}`)).toBe(false);
    expect(ctx.project.maps[interiorId]!.width).toBe(10);

    // 6) scene-test-start-passable: only relocates for action events (not playerTouch doors), stops at walk/face/same-map playerAt, and prepends supported {kind:"face"} step
    const touchDoorInteract = preCheck("run_scene_test", {}, {
      mapId,
      start: { x: 8, y: 10 },
      steps: [{ kind: "interact" }, { kind: "expect", mapId: interiorId }],
    }, ctx.project);
    expect(touchDoorInteract.kind).toBe("ok");
    if (touchDoorInteract.kind === "ok") {
      expect((touchDoorInteract.args as { start: { x: number; y: number } }).start).toEqual({ x: 8, y: 10 });
    }
    curMap().upperTiles[10 * curMap().width + 16] = 1;
    curMap().events.push({
      id: "ev_blocked_action",
      name: "잠긴 조사 대상",
      x: 16,
      y: 10,
      trigger: { kind: "action" },
      commands: [],
      pages: [{ id: "p0", name: "p0", conditions: [], trigger: { kind: "action" }, priority: "same", graphic: {}, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [{ kind: "setSwitch", switchId: "sw_corner_key", value: true }] }],
    });
    for (const keptSteps of [
      [{ kind: "interact" }, { kind: "expect", playerAt: { x: 16, y: 10 } }],
      [{ kind: "walk", to: { x: 16, y: 11 } }, { kind: "interact" }],
      [{ kind: "face", dir: "down" }, { kind: "interact" }],
    ]) {
      const keepRes = preCheck("run_scene_test", {}, { mapId, start: { x: 16, y: 10 }, steps: keptSteps }, ctx.project);
      expect(keepRes.kind).toBe("ok");
      if (keepRes.kind === "ok") {
        expect((keepRes.args as { start: { x: number; y: number } }).start).toEqual({ x: 16, y: 10 });
      }
    }
    const stepOff = preCheck("run_scene_test", {}, {
      mapId,
      start: { x: 16, y: 10 },
      steps: [{ kind: "interact" }, { kind: "expect", switchOn: "sw_corner_key" }],
    }, ctx.project);
    expect(stepOff.kind).toBe("ok");
    if (stepOff.kind === "ok") {
      const a = stepOff.args as { start: Record<string, unknown>; steps: Array<Record<string, unknown>> };
      expect(a.start).toEqual({ x: 16, y: 11 });
      expect(a.steps[0]).toEqual({ kind: "face", dir: "up" });
    }
    // Native fork.then alias normalization in argGuard
    const forkAlias = preCheck("upsert_event", {}, {
      mapId,
      event: {
        id: "ev_fork_alias",
        x: 1,
        y: 1,
        pages: [{
          id: "p0",
          conditions: [],
          trigger: { kind: "action" },
          commands: [{ kind: "fork", condition: { kind: "switch", switchId: "sw_corner_key", value: true }, then: [{ kind: "setSwitch", id: "sw_corner_key", value: false }] }],
        }],
      },
    }, ctx.project);
    expect(forkAlias.kind).toBe("ok");
    if (forkAlias.kind === "ok") {
      const thenCmd = (((forkAlias.args as { event: { pages: Array<{ commands: Array<{ then: Array<Record<string, unknown>> }> }> } }).event.pages[0]!.commands[0]!.then[0])!);
      expect(thenCmd.switchId).toBe("sw_corner_key");
      expect(thenCmd.id).toBeUndefined();
    }

    // 7) Page-less root fork transfer event is treated as custom/locked and rejected on partial widening
    curMap().events.push({
      id: "ev_root_fork_gate",
      name: "조건 분기 문",
      x: 14,
      y: 2,
      trigger: { kind: "playerTouch" },
      pages: [],
      commands: [{
        kind: "fork",
        condition: { kind: "switch", switchId: "sw_corner_key", value: true },
        then: [{ kind: "transfer", mapId: interiorId, x: 4, y: 6, direction: "up", fade: "black" }],
        else: [{ kind: "text", body: "잠겨 있다." }],
      }],
    });
    const widenRootFork = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 14, y: 2, width: 2 },
      b: { mapId: interiorId, x: 6, y: 1, width: 2 },
    }, { dryRun: false });
    expect(widenRootFork.ok).toBe(false);
    expect(widenRootFork.issues?.[0]?.code).toBe("transfer-locked-conflict");
    expect(curMap().events.some((e) => e.id === "ev_root_fork_gate")).toBe(true);

    // 8) Blocked-door touch promotion only promotes touch pages that actually contain a transfer command
    curMap().upperTiles[13 * curMap().width + 16] = 3;
    const mixedDoor = runTool(ctx, "upsert_event", {
      mapId,
      event: {
        id: "ev_mixed_door",
        x: 16,
        y: 13,
        pages: [
          { id: "p_msg", conditions: [], trigger: { kind: "playerTouch" }, priority: "below", commands: [{ kind: "text", body: "안내" }] },
          { id: "p_tr", conditions: [{ kind: "switch", switchId: "sw_corner_key", value: true }], trigger: { kind: "playerTouch" }, priority: "below", commands: [{ kind: "transfer", mapId: interiorId, x: 4, y: 6, direction: "up" }] },
        ],
      },
    }, { dryRun: false });
    expect(mixedDoor.ok, mixedDoor.summary).toBe(true);
    const savedMixed = curMap().events.find((e) => e.id === "ev_mixed_door")!;
    expect(savedMixed.pages?.[0]?.priority).toBe("below");
    expect(savedMixed.pages?.[1]?.priority).toBe("same");
    expect(savedMixed.pages?.[1]?.overlapForbidden).toBe(true);

    // 9) Multi-cell doorAt rejects shifted sibling landing on a solid non-door wall
    curMap().upperTiles[13 * curMap().width + 1] = 3; // door art at anchor (1,13)
    curMap().upperTiles[13 * curMap().width + 2] = 1; // solid wall at sibling (2,13)
    const wallSibling = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 1, y: 14, width: 2, doorAt: { x: 1, y: 13 } },
      b: { mapId: interiorId, x: 6, y: 1, width: 2 },
    }, { dryRun: false });
    expect(wallSibling.ok).toBe(false);
    expect(wallSibling.issues?.[0]?.code).toBe("transfer-blocked-non-door");

    // 10) Authored action-triggered transfer event is treated as custom and protected on partial widening
    curMap().events.push({
      id: "ev_action_transfer",
      name: "조사 이동 문",
      x: 14,
      y: 13,
      trigger: { kind: "action" },
      commands: [],
      pages: [{ id: "p0", name: "p0", conditions: [], trigger: { kind: "action" }, priority: "same", graphic: {}, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [{ kind: "transfer", mapId: interiorId, x: 4, y: 6, direction: "up", fade: "black" }] }],
    });
    const widenAction = runTool(ctx, "create_transfer_pair", {
      a: { mapId, x: 14, y: 13, width: 2 },
      b: { mapId: interiorId, x: 6, y: 1, width: 2 },
    }, { dryRun: false });
    expect(widenAction.ok).toBe(false);
    expect(widenAction.issues?.[0]?.code).toBe("transfer-locked-conflict");

    // 11) lock_door does not group distant unrelated doors that happen to share an openingStem
    curMap().events.push(
      {
        id: "ev_stem_near",
        name: "북쪽 문",
        x: 18,
        y: 2,
        trigger: { kind: "playerTouch" },
        commands: [],
        pages: [{ id: "p0", name: "p0", conditions: [], trigger: { kind: "playerTouch" }, priority: "below", graphic: {}, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [{ kind: "transfer", mapId: interiorId, x: 4, y: 6, direction: "up", fade: "black" }] }],
      },
      {
        id: "ev_stem_near_r1",
        name: "남쪽 별개 문",
        x: 18,
        y: 14,
        trigger: { kind: "playerTouch" },
        commands: [],
        pages: [{ id: "p0", name: "p0", conditions: [], trigger: { kind: "playerTouch" }, priority: "below", graphic: {}, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [{ kind: "transfer", mapId: interiorId, x: 4, y: 6, direction: "up", fade: "black" }] }],
      },
    );
    const lockStemNear = runTool(ctx, "lock_door", {
      mapId,
      x: 18,
      y: 2,
      unlockWhen: { switchId: "sw_corner_key" },
      lockedText: "잠겨 있다.",
    }, { dryRun: false });
    expect(lockStemNear.ok, lockStemNear.summary).toBe(true);
    expect((lockStemNear.data as { eventIds: string[] }).eventIds).toEqual(["ev_stem_near"]);
    const distantStemEv = curMap().events.find((e) => e.id === "ev_stem_near_r1")!;
    expect(distantStemEv.pages?.some((p) => p.id.endsWith("_locked"))).toBe(false);
  });
});
