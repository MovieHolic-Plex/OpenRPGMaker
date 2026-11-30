import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { runTool } from "@/editor/tools/toolRunner";
import { flatHillStats } from "@/editor/flatGridTerrain";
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
});
