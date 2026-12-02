import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { runTool } from "@/editor/tools/toolRunner";
import { flatHillStats } from "@/editor/flatGridTerrain";
import { findRegionWriteViolation } from "@/ai/piAgent/regionWriteGuard";
import { v2ToolPool } from "@/ai/v2/request/toolGroups";
import { clearTurnDeclaration, declareTurn } from "@/ai/v2/request/declaration";
import { exposeV2Tools } from "@/ai/v2/tools/toolExposure";
import { createV2Tools } from "@/ai/v2/tools/verbs";
import { V2Session } from "@/ai/v2/turn/session";
import { buildV2SystemPrompt } from "@/ai/v2/prompt/systemPrompt";
import { V2_REGION_SELECTION_MARK } from "@/ai/intentDeclaration";
import type { Project } from "@/project/types";
import { isolateTimers } from "./mergedTeardown";

function makeOutdoorProject(width = 30, height = 22) {
  const project = createBlankProject();
  const mapId = project.startMapId;
  const map = project.maps[mapId]!;
  map.width = width;
  map.height = height;
  map.lowerTiles = new Array<number>(width * height).fill(737);
  map.upperTiles = new Array<number>(width * height).fill(-1);
  delete map.lowerOverlayTiles;
  delete map.upperOverlayTiles;
  project.startPos = { x: 2, y: height - 3 };
  return { project, mapId };
}

describe("AI 1:1 평지 격자 언덕 시공 (map.relief 렌더링 들어올림 금지)", () => {
  isolateTimers();

  it("sculpt_relief → place_terrain_ramp → place_terrain_house → lay_terrain_road 가 map.relief 없이 1:1 타일 언덕·돌계단·집·통행을 완성한다", () => {
    const { project, mapId } = makeOutdoorProject();
    const ctx = { project };

    const sculpted = runTool(ctx, "sculpt_relief", {
      mapId,
      ops: [{ op: "rect", rect: [6, 3, 22, 13], h: 1 }],
    }, { dryRun: false });
    expect(sculpted.ok, sculpted.summary).toBe(true);
    expect(ctx.project.maps[mapId]!.relief).toBeUndefined();

    const stats = flatHillStats(ctx.project.maps[mapId]!, ctx.project.tilesets[ctx.project.maps[mapId]!.tilesetId]);
    expect(stats?.maxTier).toBe(1);
    expect((stats?.highCells ?? 0)).toBeGreaterThan(50);

    const accessBefore = (sculpted.data as { access?: { unreachableHigh: number; regions: { ramp: { x: number; y: number } | null }[] } }).access;
    expect(accessBefore?.unreachableHigh ?? 0).toBeGreaterThan(0);
    const stairAt = accessBefore?.regions[0]?.ramp;
    expect(stairAt).toBeTruthy();

    const ramped = runTool(ctx, "place_terrain_ramp", { mapId, at: stairAt, width: 2 }, { dryRun: false });
    expect(ramped.ok, ramped.summary).toBe(true);
    expect(ctx.project.maps[mapId]!.relief).toBeUndefined();

    const checked = runTool(ctx, "check_relief", { mapId }, { dryRun: false });
    expect(checked.ok, checked.summary).toBe(true);
    expect((checked.data as { unreachableHigh?: number }).unreachableHigh).toBe(0);

    const inspected = runTool(ctx, "inspect_terrain", { mapId }, { dryRun: false });
    expect(inspected.ok, inspected.summary).toBe(true);
    const kitId = (inspected.data as { houseKits?: { id: string }[] }).houseKits?.[0]?.id;
    expect(kitId).toBeTruthy();

    const house = runTool(ctx, "place_terrain_house", { mapId, kitId, anchor: { x: 14, y: 9 } }, { dryRun: false });
    expect(house.ok, house.summary).toBe(true);
    expect((house.data as { level: number }).level).toBe(1);
    expect(ctx.project.maps[mapId]!.relief).toBeUndefined();

    const doorFront = (house.data as { doorFront: { x: number; y: number } }).doorFront;
    const access = runTool(ctx, "check_terrain_access", { mapId, from: ctx.project.startPos, targets: [doorFront] }, { dryRun: false });
    expect(access.ok, access.summary).toBe(true);
    expect((access.data as { reachable: boolean }).reachable).toBe(true);

    const road = runTool(ctx, "lay_terrain_road", {
      mapId,
      points: [{ x: 10, y: 15 }, { x: 10, y: 10 }, doorFront],
      width: 2,
    }, { dryRun: false });
    expect(road.ok, road.summary).toBe(true);
    expect((road.data as { reachable: boolean }).reachable).toBe(true);
    expect(ctx.project.maps[mapId]!.relief).toBeUndefined();

    const read = runTool(ctx, "read_relief", { mapId }, { dryRun: false });
    expect(read.ok, read.summary).toBe(true);
    expect((read.data as { terrainMode: string; maxTier: number }).terrainMode).toBe("flat-grid");
    expect((read.data as { terrainMode: string; maxTier: number }).maxTier).toBe(1);
  });

  it("2단 적층 언덕을 sculpt_relief + lay_terrain_road 로 시공하면 연속 돌계단이 놓이고 map.relief 가 생기지 않는다", () => {
    const { project, mapId } = makeOutdoorProject(32, 24);
    const ctx = { project };

    const sculpted = runTool(ctx, "sculpt_relief", {
      mapId,
      ops: [
        { op: "rect", rect: [3, 2, 26, 17], h: 1 },
        { op: "rect", rect: [8, 5, 21, 12], h: 2 },
      ],
    }, { dryRun: false });
    expect(sculpted.ok, sculpted.summary).toBe(true);
    expect((sculpted.data as { maxTier: number }).maxTier).toBe(2);
    expect(ctx.project.maps[mapId]!.relief).toBeUndefined();

    const road = runTool(ctx, "lay_terrain_road", {
      mapId,
      points: [{ x: 14, y: 19 }, { x: 14, y: 8 }],
      width: 2,
    }, { dryRun: false });
    expect(road.ok, road.summary).toBe(true);
    expect((road.data as { reachable: boolean; stairs: number }).reachable).toBe(true);
    expect((road.data as { reachable: boolean; stairs: number }).stairs).toBeGreaterThanOrEqual(2);
    expect(ctx.project.maps[mapId]!.relief).toBeUndefined();
  });

  it("design_terrain(contour·lake·editId) 은 map.relief 없이 1:1 평지 격자로 저작한다", () => {
    const { project, mapId } = makeOutdoorProject();
    const ctx = { project };

    const contour = runTool(ctx, "design_terrain", {
      mapId,
      tool: "contour",
      areaShape: "rect",
      points: [{ x: 5, y: 3 }, { x: 18, y: 11 }],
      delta: 1,
    }, { dryRun: false });
    expect(contour.ok, contour.summary).toBe(true);
    expect(ctx.project.maps[mapId]!.relief).toBeUndefined();
    const featureId = (contour.data as { featureId?: string }).featureId;
    expect(featureId).toBeTruthy();

    const edited = runTool(ctx, "design_terrain", {
      mapId,
      editId: featureId,
      points: [{ x: 6, y: 4 }, { x: 16, y: 10 }],
      delta: 1,
    }, { dryRun: false });
    expect(edited.ok, edited.summary).toBe(true);
    expect(ctx.project.maps[mapId]!.relief).toBeUndefined();

    const lake = runTool(ctx, "design_terrain", {
      mapId,
      tool: "lake",
      areaShape: "rect",
      points: [{ x: 20, y: 10 }, { x: 26, y: 15 }],
    }, { dryRun: false });
    expect(lake.ok, lake.summary).toBe(true);
    expect(ctx.project.maps[mapId]!.relief).toBeUndefined();
  });

  it("기존 구 map.relief 언덕은 sculpt_relief(reset:true)로 1:1 평지 격자로 전환되며 frameLock 은 차단한다", () => {
    const { project, mapId } = makeOutdoorProject();
    const map = project.maps[mapId]!;
    map.relief = { width: map.width, height: map.height, levels: new Array<number>(map.width * map.height).fill(0) };
    for (let y = 3; y <= 10; y += 1) for (let x = 5; x <= 18; x += 1) map.relief.levels[y * map.width + x] = 2;

    const ctx = { project };
    const converted = runTool(ctx, "sculpt_relief", {
      mapId,
      reset: true,
      ops: [{ op: "rect", rect: [5, 3, 18, 11], h: 1 }],
    }, { dryRun: false });
    expect(converted.ok, converted.summary).toBe(true);
    expect(ctx.project.maps[mapId]!.relief).toBeUndefined();

    ctx.project.maps[mapId]!.terrainDesign = { ...ctx.project.maps[mapId]!.terrainDesign, frameLock: true };
    const locked = runTool(ctx, "sculpt_relief", {
      mapId,
      ops: [{ op: "rect", rect: [6, 4, 14, 9], h: 2 }],
    }, { dryRun: false });
    expect(locked.ok).toBe(false);
    expect(locked.issues?.[0]?.code).toBe("terrain-frame-locked");
  });

  it("리뷰 엣지 케이스: 비유한 높이·2×4 빈 윤곽·flattenRoad·shallowWidth 범위·분리 연못 깊이·잠금/이벤트 계단·집터 테두리 침범을 모두 방어한다", () => {
    const { project, mapId } = makeOutdoorProject(32, 24);
    const ctx = { project };
    const curMap = () => ctx.project.maps[mapId]!;

    // 1. h 누락/비유한 rect op 및 소수 rect 좌표 거부 + h:0 정상 허용
    const badOp = runTool(ctx, "sculpt_relief", { mapId, ops: [{ op: "rect", rect: [4, 4, 12, 10] }] }, { dryRun: false });
    expect(badOp.ok).toBe(false);
    expect(badOp.issues?.[0]?.code).toBe("invalid-args");

    const fracRect = runTool(ctx, "sculpt_relief", { mapId, ops: [{ op: "rect", rect: [4, 4.5, 12, 10], h: 1 }] }, { dryRun: false });
    expect(fracRect.ok).toBe(false);
    expect(fracRect.issues?.[0]?.code).toBe("invalid-args");

    const zeroCut = runTool(ctx, "sculpt_relief", { mapId, ops: [{ op: "rect", rect: [4, 4, 12, 10], h: 0 }] }, { dryRun: false });
    expect(zeroCut.ok, zeroCut.summary).toBe(true);

    // 2. 2×4 너무 좁은 윤곽은 3×4 정규화에서 사라지므로 빈 feature 를 저장하지 않고 거부한다
    const tinyContour = runTool(ctx, "design_terrain", {
      mapId,
      tool: "contour",
      areaShape: "rect",
      points: [{ x: 4, y: 4 }, { x: 5, y: 7 }],
      delta: 1,
    }, { dryRun: false });
    expect(tinyContour.ok).toBe(false);
    expect(curMap().terrainDesign?.features?.length ?? 0).toBe(0);

    // 3. shallowWidth > 8 및 waterLevel > 0 호수는 거부한다
    const badLake = runTool(ctx, "design_terrain", {
      mapId,
      tool: "lake",
      areaShape: "rect",
      points: [{ x: 2, y: 2 }, { x: 8, y: 7 }],
      shallowWidth: 9,
    }, { dryRun: false });
    expect(badLake.ok).toBe(false);
    expect(curMap().terrainDesign?.features?.length ?? 0).toBe(0);

    const raisedWater = runTool(ctx, "design_terrain", {
      mapId,
      tool: "lake",
      areaShape: "rect",
      points: [{ x: 2, y: 2 }, { x: 8, y: 7 }],
      waterLevel: 2,
    }, { dryRun: false });
    expect(raisedWater.ok).toBe(false);
    expect(raisedWater.issues?.[0]?.code).toBe("invalid-args");

    // 4. 분리된 두 연못: 첫 연못(깊이 3)의 중심 깊이는 두 번째 연못(maxDepth:1) 추가 후에도 보존된다
    const pond1 = runTool(ctx, "design_terrain", {
      mapId,
      tool: "lake",
      areaShape: "rect",
      points: [{ x: 2, y: 2 }, { x: 8, y: 8 }],
      maxDepth: 3,
      shallowWidth: 1,
    }, { dryRun: false });
    expect(pond1.ok, pond1.summary).toBe(true);
    const pond1Center = 5 * curMap().width + 5;
    expect(curMap().terrainDesign?.waterDepth?.[pond1Center]).toBe(3);

    const pond2 = runTool(ctx, "design_terrain", {
      mapId,
      tool: "lake",
      areaShape: "rect",
      points: [{ x: 20, y: 2 }, { x: 26, y: 8 }],
      maxDepth: 1,
      shallowWidth: 1,
    }, { dryRun: false });
    expect(pond2.ok, pond2.summary).toBe(true);
    expect(curMap().terrainDesign?.waterDepth?.[pond1Center]).toBe(3);

    // 5. 평지 격자 도로에서 flattenRoad:true 는 조용히 무시하지 않고 명확히 거부한다
    const flatRoadReject = runTool(ctx, "lay_terrain_road", {
      mapId,
      points: [{ x: 2, y: 12 }, { x: 10, y: 12 }],
      width: 2,
      flattenRoad: true,
    }, { dryRun: false });
    expect(flatRoadReject.ok).toBe(false);
    expect(flatRoadReject.issues?.[0]?.code).toBe("invalid-args");

    // 6. 언덕 + 집 배치 뒤 집 서쪽 바로 옆을 깎아 집 서쪽 가장자리를 절벽 테두리로 만들려는 편집은 거부되고 원맵을 보존한다
    const hill = runTool(ctx, "sculpt_relief", {
      mapId,
      ops: [{ op: "rect", rect: [10, 10, 26, 20], h: 1 }],
    }, { dryRun: false });
    expect(hill.ok, hill.summary).toBe(true);
    const inspected = runTool(ctx, "inspect_terrain", { mapId }, { dryRun: false });
    const kitId = (inspected.data as { houseKits?: { id: string }[] }).houseKits?.[0]?.id;
    const house = runTool(ctx, "place_terrain_house", { mapId, kitId, anchor: { x: 18, y: 16 } }, { dryRun: false });
    expect(house.ok, house.summary).toBe(true);
    const houseData = house.data as { x: number; y: number; width: number; height: number };
    const beforeWestTile = curMap().lowerTiles[houseData.y * curMap().width + houseData.x];
    const undercut = runTool(ctx, "sculpt_relief", {
      mapId,
      ops: [{ op: "rect", rect: [10, 10, houseData.x - 1, 20], h: 0 }],
    }, { dryRun: false });
    expect(undercut.ok).toBe(false);
    expect(undercut.issues?.[0]?.code).toBe("terrain-house-foundation");
    expect(curMap().lowerTiles[houseData.y * curMap().width + houseData.x]).toBe(beforeWestTile);

    // 7. 2줄 남쪽 절벽의 윗줄이 잠겨 있으면 자동 계단이 그 열을 덮어쓰지 않는다
    const upperCliffIdx = 19 * curMap().width + 13;
    const lowerCliffIdx = 20 * curMap().width + 13;
    const upperTileBefore = curMap().lowerTiles[upperCliffIdx];
    const lowerTileBefore = curMap().lowerTiles[lowerCliffIdx];
    curMap().terrainDesign = { ...curMap().terrainDesign, lockedCells: [upperCliffIdx] };
    const roadAcrossLocked = runTool(ctx, "lay_terrain_road", {
      mapId,
      points: [{ x: 13, y: 22 }, { x: 13, y: 17 }],
      width: 1,
    }, { dryRun: false });
    expect(roadAcrossLocked.ok, roadAcrossLocked.summary).toBe(true);
    expect(curMap().lowerTiles[upperCliffIdx]).toBe(upperTileBefore);
    expect(curMap().lowerTiles[lowerCliffIdx]).toBe(lowerTileBefore);
  });

  it("부분 design_terrain 은 편집 바깥의 기존 구 map.relief 를 보존하고, 마지막 구 relief 가 비워지면 map.relief 필드를 실제로 삭제한다", () => {
    const { project, mapId } = makeOutdoorProject(30, 22);
    const ctx = { project };
    const curMap = () => ctx.project.maps[mapId]!;
    curMap().relief = { width: curMap().width, height: curMap().height, levels: new Array<number>(curMap().width * curMap().height).fill(0) };
    // 남쪽에 구 relief 언덕 배치
    for (let y = 14; y <= 19; y += 1) for (let x = 18; x <= 25; x += 1) curMap().relief!.levels[y * curMap().width + x] = 2;

    // 북쪽에 1:1 윤곽 추가 — 남쪽 구 relief 는 남아 있어야 한다
    const north = runTool(ctx, "design_terrain", {
      mapId,
      tool: "contour",
      areaShape: "rect",
      points: [{ x: 3, y: 2 }, { x: 12, y: 9 }],
      delta: 1,
    }, { dryRun: false });
    expect(north.ok, north.summary).toBe(true);
    expect(curMap().relief?.levels[16 * curMap().width + 20]).toBe(2);

    // read_relief 와 inspect_terrain 이 모두 legacy-relief 로 일치하게 판별한다
    const read = runTool(ctx, "read_relief", { mapId }, { dryRun: false });
    const inspect = runTool(ctx, "inspect_terrain", { mapId, includeCatalog: false }, { dryRun: false });
    expect((read.data as { terrainMode: string }).terrainMode).toBe("legacy-relief");
    expect((inspect.data as { terrainMode: string }).terrainMode).toBe("legacy-relief");

    // 남쪽 구 relief 영역만 1:1 윤곽으로 덮으면 마지막 구 relief 가 비워져 map.relief 자체가 삭제되어야 한다
    const south = runTool(ctx, "design_terrain", {
      mapId,
      tool: "contour",
      areaShape: "rect",
      points: [{ x: 18, y: 14 }, { x: 25, y: 19 }],
      delta: 1,
    }, { dryRun: false });
    expect(south.ok, south.summary).toBe(true);
    expect(curMap().relief).toBeUndefined();
  });

  it("조수 v2 도구 풀·선언(kits:['terrain'])·선택 영역 직행 모드에 1:1 언덕 도구가 노출된다", () => {
    const pool = new Set(v2ToolPool());
    for (const name of [
      "sculpt_relief", "design_terrain", "place_terrain_ramp", "lay_terrain_road",
      "read_relief", "check_relief", "inspect_terrain", "check_terrain_access",
      "place_terrain_house", "resize_terrain_house_roof",
    ]) {
      expect(pool.has(name), `${name} must be in v2ToolPool`).toBe(true);
    }

    const { project, mapId } = makeOutdoorProject();
    const task = "맵 북쪽에 언덕 하나 만들어 줘";
    declareTurn(task, { scope: "edit", kits: ["terrain"] });
    try {
      const env = {
        ctx: { project, currentMapId: mapId, assistantRun: true },
        request: { task, provider: "local-cli:claude", mapIds: [mapId], project, projectKey: "hill-v2" },
        emit() {}, record() {}, sideChat: async () => "{}", render: async () => "", checkpoint: async () => {},
      } as never;
      const exposure = exposeV2Tools(env, createV2Tools(env, new V2Session()));
      const upFront = exposure.tools.map((t) => t.name);
      expect(upFront).toEqual(expect.arrayContaining(["sculpt_relief", "place_terrain_ramp", "lay_terrain_road", "read_relief", "check_relief"]));
      expect(upFront.length).toBeLessThanOrEqual(19);
      const toolChars = exposure.tools.reduce((n, t) => n + JSON.stringify({ n: t.name, d: t.description, p: t.parameters }).length, 0);
      expect(toolChars).toBeLessThanOrEqual(40_000);
      const prompt = buildV2SystemPrompt(project as Project, mapId, task, undefined, "hill-v2").join("\n");
      expect(prompt).toContain("sculpt_relief");
      expect(prompt).toContain("place_terrain_ramp");
    } finally {
      clearTurnDeclaration(task);
    }

    const regionTask = `${V2_REGION_SELECTION_MARK}맵 \`${mapId}\` 의 (6,4) 12×10 사각형을 고르고 이 요청을 보냈다\n언덕 만들어줘`;
    const regionEnv = {
      ctx: { project, currentMapId: mapId, assistantRun: true },
      request: { task: regionTask, provider: "local-cli:claude", mapIds: [mapId], project, projectKey: "hill-region" },
      emit() {}, record() {}, sideChat: async () => "{}", render: async () => "", checkpoint: async () => {},
    } as never;
    const regionExposure = exposeV2Tools(regionEnv, createV2Tools(regionEnv, new V2Session()));
    expect(regionExposure.tools.map((t) => t.name)).toEqual(
      expect.arrayContaining(["sculpt_relief", "place_terrain_ramp", "lay_terrain_road", "design_terrain"]),
    );
    const regionPrompt = buildV2SystemPrompt(project as Project, mapId, regionTask, undefined, "hill-region").join("\n");
    expect(regionPrompt).toContain("sculpt_relief");
  });

  it("드래그 선택 영역(lockRegion) 안의 sculpt_relief·place_terrain_ramp 는 영역 밖 타일을 침범하지 않고 너무 좁은 언덕은 거부한다", () => {
    const { project, mapId } = makeOutdoorProject(30, 22);
    const lockRegion = { mapId, x: 6, y: 4, width: 12, height: 10 };
    const before = structuredClone(project);
    const ctx = { project, lockRegion };

    // 2×3 은 3×4 최소 규격 미달 — 0칸 무음 성공 대신 거부
    const tooTiny = runTool(ctx, "sculpt_relief", {
      mapId,
      ops: [{ op: "rect", rect: [8, 6, 9, 8], h: 1 }],
    }, { dryRun: false });
    expect(tooTiny.ok).toBe(false);
    expect(tooTiny.issues?.[0]?.code).toBe("terrain-placement");

    // 2단 봉우리(mountain)의 비탈이 선택 영역 밖으로 퍼져도 lockRegion 안으로 클리핑된다
    const sculpted = runTool(ctx, "sculpt_relief", {
      mapId,
      ops: [
        { op: "rect", rect: [6, 4, 17, 13], h: 1 },
        { op: "mountain", at: [12, 8], peak: 2, slope: 3 },
      ],
    }, { dryRun: false });
    expect(sculpted.ok, sculpted.summary).toBe(true);
    expect(findRegionWriteViolation(before, ctx.project, lockRegion, "sculpt_relief")).toBeNull();
    expect(ctx.project.maps[mapId]!.relief).toBeUndefined();

    // 남쪽 끝(y=12..13) 절벽에 계단을 놓아도 바깥 착지 칸(y=14)은 읽기만 하고 쓰지 않는다
    const stairAt = (sculpted.data as { access?: { regions?: { ramp?: { x: number; y: number } | null }[] } }).access?.regions?.[0]?.ramp ?? { x: 11, y: 13 };
    const beforeRamp = structuredClone(ctx.project);
    const ramped = runTool(ctx, "place_terrain_ramp", { mapId, at: stairAt, width: 2 }, { dryRun: false });
    expect(ramped.ok, ramped.summary).toBe(true);
    expect(findRegionWriteViolation(beforeRamp, ctx.project, lockRegion, "place_terrain_ramp")).toBeNull();
  });
});
