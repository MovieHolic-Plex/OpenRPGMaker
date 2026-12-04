// Assistant adapters for the same planners used by the terrain icon dock.
// 1:1 평지 격자 언덕(flatGridTerrain)을 기본 경로로 사용하여 구 map.relief 렌더링 들어올리기 버그를 방지한다.
import { applyFlatHillGridToDraft, applyFlatRoadToDraft, applyFlatWaterToDraft, detectFlatTerrainMode, flatHillStats, MAX_FLAT_HILL_TIER, planFlatStairOnDraft, type FlatCliffStyle } from "@/editor/flatGridTerrain";
import { auditMapTerrain, clampTerrainRect, structureCellSet } from "@/editor/terrainAudit";
import { ALL_TERRAIN_REPAIR_FIXES, repairMapTerrain, type TerrainRepairFix } from "@/editor/terrainRepair";
import { describeTerrainPolish, polishMapTerrain, type TerrainPolishRect } from "@/editor/tools/v3/terrainPolish";
import { lineCells, polygonCells, symmetryVariants, transformPoint, type TerrainPoint } from "@/editor/terrainDesignGeometry";
import { copiedTerrainMap, planTerrainDesign, terrainEditable, type TerrainDesignOptions } from "@/editor/terrainDesignPlans";
import { planTerrainFeature, terrainFeatureCell } from "@/editor/terrainFeatures";
import { planReliefRamp } from "@/editor/reliefRampPlan";
import { planQuickHouse, planQuickHouseDrag, quickHouseCatalog, quickHouseStyles, quickHouseStyleName, quickHouseKit, type QuickHouseOptions } from "@/editor/quickHouse";
import { compactMapLayers, setLayerTileAt, setShadowAt } from "@/project/mapLayers";
import { reliefIsFlat } from "@/project/relief/edit";
import { inspectTerrainRoute, type TerrainRoutePoint } from "@/project/terrainRoute";
import { terrainHeight } from "@/project/terrainGameplay";
import { hasRelief, reliefSlopes } from "@/project/relief/walk";
import { normalizeSunlight, sunlightField } from "@/project/sunlight";
import { DEFAULT_TERRAIN_GAMEPLAY, normalizeTerrainDesign, terrainLocked, type TerrainFeature, type TerrainStampCell } from "@/project/terrainDesign";
import { structurePlacementsOf } from "@/project/structurePlacements";
import type { GameMap, Project, TilesetDef } from "@/project/types";
import { genId } from "@/util/id";
import { requireMap } from "./mapHelpers";
import { commitWorkedMap, validateBakedStructures } from "./reliefTools";
import { stampBeodeulObjectShadow } from "./sharedObjectTools";
import { activeToolLockRegion, ToolError, type JsonSchema, type ToolDefinition } from "./types";

const point: JsonSchema = { type: "object", properties: { x: { type: "integer", minimum: 0 }, y: { type: "integer", minimum: 0 } }, required: ["x", "y"], additionalProperties: false };
const mapId: JsonSchema = { type: "string" };
function checkedPoint(map: GameMap, value: unknown): TerrainRoutePoint {
  const p = value as TerrainRoutePoint;
  if (!p || !Number.isInteger(p.x) || !Number.isInteger(p.y) || p.x < 0 || p.y < 0 || p.x >= map.width || p.y >= map.height)
    throw new ToolError("좌표는 맵 안의 정수 칸이어야 합니다", { code: "invalid-args", mapId: map.id });
  return p;
}
function tilesetFor(project: Project, map: GameMap) {
  const ts = project.tilesets[map.tilesetId];
  if (!ts) throw new ToolError(`타일셋을 찾을 수 없습니다: ${map.tilesetId}`);
  return ts;
}
/** Report the length of a flight, not its area. Width is a placement allowance; height is the rule. */
function reliefRampLength(map: GameMap, tileset?: TilesetDef): number {
  const legacy = map.relief ? Math.max(0, ...reliefSlopes(map.relief).map(s => s.dir === "n" || s.dir === "s" ? s.h : s.w)) : 0;
  if (legacy > 0) return legacy;
  const flat = flatHillStats(map, tileset);
  return flat && flat.stairCells > 0 ? 2 : 0;
}
function effectiveCellLevel(map: GameMap, _tileset: TilesetDef, x: number, y: number, flatLevels?: Uint8Array | null): number {
  if (hasRelief(map.relief)) return terrainHeight(map, x, y);
  return flatLevels ? (flatLevels[y * map.width + x] ?? 0) : 0;
}
function sameFeatureCell(a: TerrainStampCell, b: TerrainStampCell): boolean {
  return a.layers.every((t, n) => t === b.layers[n]) && a.shadow === b.shadow && a.level === b.level && a.ramp === b.ramp && a.depth === b.depth;
}
function restoreFeatureCell(map: GameMap, i: number, c: TerrainStampCell): void {
  c.layers.forEach((t, n) => setLayerTileAt(map, (n + 1) as 1 | 2 | 3 | 4, i, t));
  setShadowAt(map, i, c.shadow);
  if (c.level > 0 || c.ramp > 0 || map.relief) {
    const total = map.width * map.height;
    const relief = map.relief ?? { width: map.width, height: map.height, levels: new Array<number>(total).fill(0) };
    map.relief = relief;
    relief.levels[i] = c.level;
    if (c.ramp > 0 || relief.ramps) {
      relief.ramps ??= new Array<number>(total).fill(0);
      relief.ramps[i] = c.ramp;
    }
    if (reliefIsFlat(relief)) delete map.relief;
  }
  if (c.depth > 0 || map.terrainDesign?.waterDepth) {
    map.terrainDesign ??= {};
    map.terrainDesign.waterDepth ??= new Array<number>(map.width * map.height).fill(0);
    map.terrainDesign.waterDepth[i] = c.depth;
  }
}
function circularFootprint(map: GameMap, points: readonly TerrainPoint[], width: number, distances: Map<number, number>): TerrainPoint[] {
  const seen = new Map<number, TerrainPoint>();
  const r = Math.max(0, (width - 1) / 2);
  for (const p of points) {
    for (let dy = -Math.ceil(r); dy <= Math.ceil(r); dy += 1) {
      for (let dx = -Math.ceil(r); dx <= Math.ceil(r); dx += 1) {
        const x = p.x + dx, y = p.y + dy;
        if (dx * dx + dy * dy <= (r + 0.4) ** 2 && x >= 0 && y >= 0 && x < map.width && y < map.height) {
          const i = y * map.width + x;
          seen.set(i, { x, y });
          distances.set(i, Math.min(distances.get(i) ?? Infinity, Math.hypot(dx, dy)));
        }
      }
    }
  }
  return [...seen.values()];
}
function houseApproachCells(map: GameMap, tileset: TilesetDef): Set<number> {
  const cells = new Set<number>();
  for (const p of map.structurePlacements ?? []) {
    const door = tileset.structureKits?.find(k => k.id === p.kitId)?.parts?.find(part => part.kind === "entrance");
    if (!door) continue;
    const y = p.y + door.dy + door.h;
    for (let x = p.x + door.dx; x < p.x + door.dx + door.w; x += 1) {
      if (x >= 0 && x < map.width && y >= 0 && y < map.height) cells.add(y * map.width + x);
    }
  }
  return cells;
}
function validateFeatureOptions(options: TerrainDesignOptions, mapId: string): void {
  if (!Number.isFinite(options.width) || options.width < 1 || options.width > 15) {
    throw new ToolError("width 는 1~15 사이 정수여야 합니다", { code: "invalid-args", mapId });
  }
  if (!Number.isFinite(options.shallowWidth) || options.shallowWidth < 0 || options.shallowWidth > 8) {
    throw new ToolError("shallowWidth 는 0~8 사이 정수여야 합니다", { code: "invalid-args", mapId });
  }
  if (!Number.isFinite(options.density) || options.density < 1 || options.density > 100) {
    throw new ToolError("density 는 1~100 사이 정수여야 합니다", { code: "invalid-args", mapId });
  }
  if (!Number.isFinite(options.maxDepth) || options.maxDepth < 1 || options.maxDepth > 14) {
    throw new ToolError("maxDepth 는 1~14 사이 정수여야 합니다", { code: "invalid-args", mapId });
  }
  if (!Number.isFinite(options.waterLevel) || options.waterLevel < 0 || options.waterLevel > 14) {
    throw new ToolError("waterLevel 은 0~14 사이 정수여야 합니다", { code: "invalid-args", mapId });
  }
  if (!Number.isFinite(options.delta) || Math.abs(options.delta) > 14) {
    throw new ToolError("delta 는 -14~14 사이 정수여야 합니다", { code: "invalid-args", mapId });
  }
}
function commitFlatFeature(
  map: GameMap,
  base: GameMap,
  tool: TerrainFeature["tool"],
  points: TerrainPoint[],
  options: TerrainDesignOptions,
  old: TerrainFeature | undefined,
): string {
  const patches: TerrainFeature["patches"] = [];
  for (let index = 0; index < map.width * map.height; index += 1) {
    const before = terrainFeatureCell(base, index);
    const after = terrainFeatureCell(map, index);
    if (!sameFeatureCell(before, after)) patches.push({ index, before, after });
  }
  const feature: TerrainFeature = { id: old?.id ?? genId("terrain"), tool, points: structuredClone(points), options: structuredClone(options), patches };
  map.terrainDesign = {
    ...map.terrainDesign,
    features: [...(map.terrainDesign?.features ?? []).filter(f => f.id !== old?.id), feature],
  };
  const norm = normalizeTerrainDesign(map.terrainDesign, map.width * map.height);
  if (!norm?.features?.some(f => f.id === feature.id)) {
    throw new ToolError("지형 설정이 저장 규격(width 1~15, shallowWidth 0~8, density 1~100, 점 2~256개)을 벗어나 저장할 수 없습니다", { code: "invalid-args", mapId: map.id });
  }
  map.terrainDesign = norm;
  compactMapLayers(map);
  return feature.id;
}
const designDefaults: TerrainDesignOptions = { symmetry: "none", areaShape: "polygon", width: 3, delta: 1, seed: 1,
  weights: [60, 30, 10], waterLevel: 0, maxDepth: 3, shallowWidth: 1, flattenRoad: false, unlock: false, density: 25 };
const designTool: ToolDefinition = {
  name: "design_terrain", mode: "write", domains: ["map", "tile"],
  description: "1:1 평지 격자 언덕(0~3단, map.relief 들어올림 없음) 윤곽·능선·계곡·호수·재질 혼합·군집·잠금을 저작한다. 높이는 delta로 현재 단(0~3)에 더한다(음수는 내림). contour/lake/lock은 polygon 점 3개 이상 또는 areaShape:rect의 대각점 2개. ridge/valley는 선 점 2개 이상. mix/mixedCluster는 점 1개 이상. 집터 평탄화는 sculpt_relief rect를 쓴다. 기존 집은 보호한다. inspect_terrain.features의 editId로 윤곽·능선·계곡·호수를 재편집하며 생략한 tool,points,설정은 기존 값을 유지한다. 도로는 lay_terrain_road의 editId를 쓴다.",
  parameters: { type: "object", properties: { mapId, tool: { type: "string", enum: ["contour", "ridge", "valley", "lake", "mix", "mixedCluster", "lock"] }, points: { type: "array", items: point },
    delta: { type: "integer", minimum: -14, maximum: 14 }, width: { type: "integer", minimum: 1, maximum: 15 },
    areaShape: { type: "string", enum: ["polygon", "rect", "line"] }, seed: { type: "integer" },
    symmetry: { type: "string", enum: ["none", "mirrorX", "mirrorY", "both", "rotate2", "rotate4"] },
    waterLevel: { type: "integer", minimum: 0, maximum: 14 }, maxDepth: { type: "integer", minimum: 1, maximum: 14 }, shallowWidth: { type: "integer", minimum: 0, maximum: 8 },
    density: { type: "integer", minimum: 1, maximum: 100 }, weights: { type: "array", items: { type: "integer", minimum: 0, maximum: 100 } }, unlock: { type: "boolean" }, editId: { type: "string" },
    cliffStyle: { type: "string", enum: ["earth", "snowfield", "desert-oasis", "mining-valley"] },
    groundStyle: { type: "string" },
  }, required: ["mapId"], additionalProperties: false },
  run(project, args) {
    const map = requireMap(project, args.mapId as string), ts = tilesetFor(project, map);
    const old = typeof args.editId === "string" ? map.terrainDesign?.features?.find(f => f.id === args.editId) : undefined;
    if (args.editId && !old) throw new ToolError("편집할 지형을 찾을 수 없습니다. inspect_terrain으로 다시 조회하세요");
    const selectedTool = args.tool ?? old?.tool;
    if (!selectedTool || selectedTool === "road") throw new ToolError("새 지형은 tool과 points가 필요합니다. 도로 재편집은 lay_terrain_road를 쓰세요");
    const rawPoints = args.points ?? old?.points;
    if (!Array.isArray(rawPoints)) throw new ToolError("새 지형은 points가 필요합니다");
    const points = rawPoints.map(p => checkedPoint(map, p));
    const { mapId: _id, tool, points: _points, editId, weights, ...settings } = args;
    if (weights !== undefined && (!Array.isArray(weights) || weights.length !== 3)) throw new ToolError("weights는 풀·흙·돌(군집은 나무·바위·덤불) 비중 세 개입니다");
    const options: TerrainDesignOptions = { ...designDefaults, ...old?.options, ...settings, ...(weights ? { weights: weights as [number, number, number] } : {}) };
    const feature = ["contour", "ridge", "valley", "lake"].includes(String(selectedTool));
    const shape = options.areaShape === "rect" && points.length === 2 ? [points[0]!, { x: points[1]!.x, y: points[0]!.y }, points[1]!, { x: points[0]!.x, y: points[1]!.y }] : points;
    if (editId && !feature) throw new ToolError("editId는 윤곽·능선·계곡·호수만 지원합니다");

    if (feature) {
      if (map.terrainDesign?.frameLock === true) {
        throw new ToolError(`${map.name}(${map.id}): 땅 모양 잠금이 켜져 있어 언덕·호수 지형을 바꿀 수 없습니다`, { code: "terrain-frame-locked", mapId: map.id });
      }
      validateFeatureOptions(options, map.id);
      const polygon = (selectedTool === "contour" && options.areaShape !== "line") || selectedTool === "lake";
      if (shape.length < (polygon ? 3 : 2)) {
        throw new ToolError(polygon ? "외곽 점을 세 개 이상 찍으세요" : "시작·끝 점을 찍으세요", { code: "terrain-placement", mapId: map.id });
      }
      if (options.symmetry === "rotate4" && map.width !== map.height) {
        throw new ToolError("4방향 회전 대칭은 정사각형 맵에서 사용합니다", { code: "terrain-placement", mapId: map.id });
      }
      const work = copiedTerrainMap(map);
      if (old) {
        if (old.patches.some(p => terrainLocked(map.terrainDesign, p.index) || !sameFeatureCell(terrainFeatureCell(map, p.index), p.after))) {
          throw new ToolError("이 지형 위에 다른 편집이나 잠금이 있습니다. 해당 편집을 되돌리거나 잠금을 해제한 뒤 재편집하세요", { code: "terrain-placement", mapId: map.id });
        }
        for (const patch of old.patches) restoreFeatureCell(work, patch.index, patch.before);
      }
      const base = copiedTerrainMap(work);
      const variants = symmetryVariants(options.symmetry, work.width, work.height);
      const all = new Map<number, TerrainPoint>();
      const distances = new Map<number, number>();
      for (const v of variants) {
        const transformed = shape.map(p => transformPoint(p, work.width, work.height, v));
        const line = lineCells(transformed);
        const area = polygon ? polygonCells(transformed, work.width, work.height) : circularFootprint(work, line, options.width, distances);
        for (const c of area) all.set(c.y * work.width + c.x, c);
      }
      const rawLock = activeToolLockRegion(project);
      const clipRegion = rawLock && rawLock.mapId === map.id ? rawLock : undefined;
      const inClipIndex = (idx: number): boolean => {
        if (!clipRegion) return true;
        const cx = idx % work.width, cy = Math.floor(idx / work.width);
        return cx >= clipRegion.x && cx < clipRegion.x + clipRegion.width && cy >= clipRegion.y && cy < clipRegion.y + clipRegion.height;
      };
      const approaches = houseApproachCells(work, ts);
      const cells = [...all.keys()].filter(i => inClipIndex(i) && terrainEditable(work, i) && !approaches.has(i));
      if (!cells.length) throw new ToolError("잠금·물체·통로를 피해 빈 영역을 고르세요", { code: "terrain-placement", mapId: map.id });

      const contextMode = detectFlatTerrainMode(work, ts);

      if (selectedTool === "lake") {
        if (options.waterLevel > 0) {
          throw new ToolError("1:1 평지 격자 호수에서는 waterLevel > 0(들어올린 수면)을 지원하지 않습니다. waterLevel:0 으로 두고 maxDepth·shallowWidth 로 깊이를 조절하세요", { code: "invalid-args", mapId: map.id });
        }
        const res = applyFlatWaterToDraft(work, ts, cells, { contextMode, maxDepth: options.maxDepth, shallowWidth: options.shallowWidth, ...(clipRegion ? { clipRegion } : {}) });
        if (!res.ok) throw new ToolError(res.reason, { code: "terrain-placement", mapId: map.id });
        const afterLevels = flatHillStats(work, ts, contextMode)?.levels ?? new Uint8Array(work.width * work.height);
        const structureIssue = validateBakedStructures(base, work, ts, afterLevels, contextMode);
        if (structureIssue) {
          throw new ToolError(structureIssue, { code: "terrain-house-foundation", mapId: map.id });
        }
        const featureId = commitFlatFeature(work, base, "lake", points, options, old);
        commitWorkedMap(map, work);
        return { summary: res.reason, data: { mapId: map.id, terrainMode: "flat-grid", affectedCells: res.changed, featureId } };
      }

      const curFlat = flatHillStats(work, ts, contextMode);
      const grid: number[][] = Array.from({ length: work.height }, (_, y) =>
        Array.from({ length: work.width }, (_, x) => curFlat?.levels[y * work.width + x] ?? 0));
      let modified = 0;
      for (const i of cells) {
        const x = i % work.width, y = Math.floor(i / work.width);
        const cur = grid[y]![x]!;
        const dist = distances.get(i) ?? 0;
        const stepDelta = selectedTool === "contour"
          ? options.delta
          : (selectedTool === "valley" ? -1 : 1) * Math.max(1, Math.round(Math.abs(options.delta) * (1 - dist / Math.max(1, options.width / 2))));
        const next = Math.max(0, Math.min(MAX_FLAT_HILL_TIER, Math.round(cur + stepDelta)));
        if (next !== cur) {
          grid[y]![x] = next;
          modified += 1;
        }
      }
      if (!modified) throw new ToolError("변경되는 높이 칸이 없습니다. 영역이나 delta 값을 확인하세요", { code: "terrain-placement", mapId: map.id });
      const cliffStyle = args.cliffStyle === "earth" || args.cliffStyle === "snowfield" || args.cliffStyle === "desert-oasis" || args.cliffStyle === "mining-valley"
        ? (args.cliffStyle as FlatCliffStyle)
        : undefined;
      const groundStyle = typeof args.groundStyle === "string" && args.groundStyle.trim() ? args.groundStyle.trim() : undefined;
      const res = applyFlatHillGridToDraft(work, ts, grid, {
        contextMode,
        clearLegacyCells: cells,
        ...(clipRegion ? { clipRegion } : {}),
        ...(cliffStyle ? { cliffStyle } : {}),
        ...(groundStyle ? { groundStyle } : {}),
      });
      if (!res.ok) throw new ToolError(res.reason, { code: "terrain-placement", mapId: map.id });
      if (res.changed === 0) {
        const changedVsLive = old
          ? old.patches.some(p => !sameFeatureCell(terrainFeatureCell(work, p.index), terrainFeatureCell(map, p.index)))
          : false;
        if (!changedVsLive) {
          throw new ToolError("영역이 너무 좁아 1:1 언덕(최소 폭 3×높이 4칸)이 형성되지 않았습니다. 영역을 넓히거나 delta 값을 확인하세요", { code: "terrain-placement", mapId: map.id });
        }
      }
      const structureIssue = validateBakedStructures(base, work, ts, res.levels, contextMode);
      if (structureIssue) {
        throw new ToolError(structureIssue, { code: "terrain-house-foundation", mapId: map.id });
      }
      const featureId = commitFlatFeature(work, base, selectedTool as "contour" | "ridge" | "valley", points, options, old);
      commitWorkedMap(map, work);
      const label = selectedTool === "contour" ? "절벽 윤곽" : selectedTool === "ridge" ? "능선" : "계곡";
      return {
        summary: `${label} ${res.changed}칸 · 최대 ${res.maxTier}단 (1:1 평지 격자)`,
        data: { mapId: map.id, terrainMode: "flat-grid", maxTier: res.maxTier, affectedCells: res.changed, featureId },
      };
    }

    const plan = planTerrainDesign(map, ts, selectedTool as "mix" | "mixedCluster" | "lock", shape, options);
    if (!plan.ok || !plan.apply) throw new ToolError(plan.reason, { code: "terrain-placement", mapId: map.id });
    plan.apply(map);
    return { summary: plan.reason, data: { mapId: map.id, affectedCells: plan.indices.length } };
  },
};

const houseTool: ToolDefinition = {
  name: "place_terrain_house", mode: "write", domains: ["map", "tile"],
  description: "에디터 집 도구. 다양한 원본 외관은 inspect_terrain.houseKits에서 kitId를 골라 원본 크기·형태 그대로 놓는다(너비·층수 불필요). 크기나 지붕 폭 조절이 필요한 경우에만 houseStyles의 style과 width/stories/roofWidth로 조립한다. anchor는 문 맨 아랫칸, 문 앞은 (anchor.x,anchor.y+1). 집 전체+문 앞은 같은 단의 평평한 빈 땅(1:1 고원 안쪽)이어야 한다. 고지에는 sculpt_relief rect로 넉넉한 집터를 만들고 lay_terrain_road나 place_terrain_ramp로 돌계단을 놓아 문 앞까지 연결한 뒤 check_terrain_access로 검사한다. 물·잠금·절벽 테두리·다른 집 위는 거부한다. 외관만 만들며 실내와 문 이벤트는 별도로 저작한다.",
  parameters: { type: "object", properties: { mapId, anchor: point,
    style: { type: "string", description: "inspect_terrain의 houseStyles에서 고른 ID" }, width: { type: "integer", minimum: 5, maximum: 24 },
    stories: { type: "integer", enum: [1, 2] }, roofWidth: { type: "integer", minimum: 5, maximum: 24 }, roofForm: { type: "string", enum: ["gable", "hip"], description: "반목조 조립식 집은 기본 gable(원본 박공). hip은 모임 지붕" }, kitId: { type: "string" },
  }, required: ["mapId", "anchor"], additionalProperties: false },
  run(project, args) {
    const map = requireMap(project, args.mapId as string), ts = tilesetFor(project, map), anchor = checkedPoint(map, args.anchor);
    const kitId = typeof args.kitId === "string" && args.kitId ? args.kitId : undefined;
    const styles = quickHouseStyles(ts);
    if (kitId ? !quickHouseCatalog(ts).some(k => k.id === kitId) : !styles.includes(args.style as QuickHouseOptions["style"]))
      throw new ToolError("inspect_terrain의 houseKits에서 kitId 또는 houseStyles에서 style을 고르세요");
    const options: QuickHouseOptions = { style: (args.style ?? styles[0]) as QuickHouseOptions["style"], width: typeof args.width === "number" ? args.width : 7,
      stories: args.stories === 2 ? 2 : 1, ...(typeof args.roofWidth === "number" ? { roofWidth: args.roofWidth } : {}),
      ...(args.roofForm === "gable" || args.roofForm === "hip" ? { roofForm: args.roofForm } : {}),
      ...(typeof args.kitId === "string" && args.kitId ? { kitId: args.kitId } : {}) };
    if (options.kitId && !ts.structureKits?.some(k => k.id === options.kitId)) throw new ToolError("kitId를 찾을 수 없습니다");
    const plan = planQuickHouse(map, ts, anchor, options);
    if (!plan.ok || !plan.apply || !plan.kit) throw new ToolError(plan.reason, { code: "terrain-house-placement", mapId: map.id });
    // The editor also registers generated kits. Keep the definition after SQLite reload for roof resizing.
    if (!ts.structureKits?.some(k => k.id === plan.kit!.id)) ts.structureKits = [...(ts.structureKits ?? []), plan.kit];
    const flatBefore = !hasRelief(map.relief) ? flatHillStats(map, ts)?.levels : null;
    plan.apply(map);
    stampBeodeulObjectShadow(project, map, plan.kit, plan.x, plan.y, { width: plan.kit.width, height: plan.kit.height }, activeToolLockRegion(project));
    return { summary: plan.reason, data: { kitId: plan.kit.id, x: plan.x, y: plan.y, width: plan.kit.width, height: plan.kit.height,
      level: effectiveCellLevel(map, ts, anchor.x, anchor.y, flatBefore), doorFront: { x: anchor.x, y: anchor.y + 1 }, placementId: map.structurePlacements?.at(-1)?.id } };
  },
};

const roadTool: ToolDefinition = {
  name: "lay_terrain_road", mode: "write", domains: ["map", "tile"],
  description: "꺾은 점들을 잇는 길을 깔고, 1:1 평지 격자 언덕의 남쪽 절벽을 넘으면 자동으로 돌계단을 시공하고 물을 건너면 나무다리를 놓는다(map.relief 들어올림 없음). 집 안이 아니라 반환받은 doorFront까지만 잇는다. 결과 reachable:false나 warnings면 완료가 아니다. 경로를 고쳐 재시도하고 check_terrain_access로 실제 canMove 통행을 검사한다. 기존 물체와 잠금은 보존한다.",
  parameters: { type: "object", properties: { mapId, points: { type: "array", items: point }, width: { type: "integer", minimum: 1, maximum: 12 }, flattenRoad: { type: "boolean" }, editId: { type: "string", description: "기존 road의 ID. 생략한 points/width/flattenRoad는 원래 값을 유지한다" } }, required: ["mapId"], additionalProperties: false },
  run(project, args) {
    const map = requireMap(project, args.mapId as string), ts = tilesetFor(project, map);
    const old = typeof args.editId === "string" ? map.terrainDesign?.features?.find(f => f.id === args.editId) : undefined;
    if (args.editId && (!old || old.tool !== "road")) throw new ToolError("도로 editId가 필요합니다. inspect_terrain으로 다시 조회하세요");
    const rawPoints = args.points ?? old?.points;
    if (!Array.isArray(rawPoints)) throw new ToolError("새 도로는 points가 필요합니다");
    const points = rawPoints.map(p => checkedPoint(map, p));
    if (points.length < 2) throw new ToolError("도로 점은 두 개 이상 필요합니다");
    const width = typeof args.width === "number" ? args.width : old?.options.width ?? 3;
    const roadOptions: TerrainDesignOptions = { ...designDefaults, ...old?.options, width, flattenRoad: args.flattenRoad === undefined ? old?.options.flattenRoad ?? false : args.flattenRoad === true };

    if (!hasRelief(map.relief)) {
      if (roadOptions.flattenRoad) {
        throw new ToolError("1:1 평지 격자 도로에서는 flattenRoad:true 를 지원하지 않습니다. flattenRoad:false 로 두면 절벽에 돌계단이 자동 시공되며, 평탄화가 필요하면 sculpt_relief 로 먼저 높이를 맞추세요", { code: "invalid-args", mapId: map.id });
      }
      validateFeatureOptions(roadOptions, map.id);
      const work = copiedTerrainMap(map);
      if (old) {
        if (old.patches.some(p => terrainLocked(map.terrainDesign, p.index) || !sameFeatureCell(terrainFeatureCell(map, p.index), p.after))) {
          throw new ToolError("이 도로 위에 다른 편집이나 잠금이 있습니다. 해당 편집을 되돌리거나 잠금을 해제한 뒤 재편집하세요", { code: "terrain-road-placement", mapId: map.id });
        }
        for (const patch of old.patches) restoreFeatureCell(work, patch.index, patch.before);
      }
      const rawLock = activeToolLockRegion(project);
      const clipRegion = rawLock && rawLock.mapId === map.id ? rawLock : undefined;
      const base = copiedTerrainMap(work);
      const res = applyFlatRoadToDraft(work, ts, points, width, roadOptions.symmetry, undefined, clipRegion);
      if (!res.ok) throw new ToolError(res.reason, { code: "terrain-road-placement", mapId: map.id });
      const featureId = commitFlatFeature(work, base, "road", points, roadOptions, old);
      commitWorkedMap(map, work);
      const route = inspectTerrainRoute(project, map, points[0]!, points.at(-1)!, width);
      return {
        summary: `${res.reason} · ${route.reason}`,
        ...(route.reachable ? {} : { warnings: ["실제 통행이 끊겼습니다. 경로를 수정하고 다시 검사하세요."] }),
        data: {
          terrainMode: "flat-grid",
          reachable: route.reachable,
          blocked: route.blocked,
          stairs: res.stairs,
          bridges: res.bridges,
          featureId,
          rampLength: reliefRampLength(map, ts),
        },
      };
    }

    const plan = planTerrainFeature(map, ts, "road", points, roadOptions, typeof args.editId === "string" && args.editId ? args.editId : null);
    if (!plan.ok || !plan.apply) throw new ToolError(plan.reason, { code: "terrain-road-placement", mapId: map.id });
    plan.apply(map);
    const route = inspectTerrainRoute(project, map, points[0]!, points.at(-1)!, width);
    return { summary: `${plan.reason} · ${route.reason}`, ...(route.reachable ? {} : { warnings: ["실제 통행이 끊겼습니다. 경로를 수정하고 다시 검사하세요."] }),
      data: { reachable: route.reachable, blocked: route.blocked, featureId: map.terrainDesign?.features?.at(-1)?.id,
        rampLength: reliefRampLength(map, ts) } };
  },
};

const roofTool: ToolDefinition = {
  name: "resize_terrain_house_roof", mode: "write", domains: ["map", "tile"],
  preservesAuthoredRaster: true,
  description: "기존 버들항 조립식 집의 지붕 폭을 바꾼다. 반목조 집은 roofForm으로 원본 뾰족한 박공(gable)/모임 지붕(hip)을 고른다. 생략하면 기존 형태 유지. inspect_terrain.houses의 placementId와 roofResizable을 먼저 확인한다. 벽·창·문 좌표, 층수와 배치 ID는 유지하며 잠금·기물·직접 덧칠·다른 집과의 겹침·기울어진 집터는 거부한다. 원본 고정 형태 집의 지붕 변형은 지원하지 않는다.",
  parameters: { type: "object", properties: { mapId, placementId: { type: "string" }, roofWidth: { type: "integer", minimum: 5, maximum: 24 }, roofForm: { type: "string", enum: ["gable", "hip"] } }, required: ["mapId", "placementId", "roofWidth"], additionalProperties: false },
  run(project, args) {
    const map = requireMap(project, args.mapId as string), ts = tilesetFor(project, map);
    const placement = structurePlacementsOf(map).find(p => p.id === args.placementId);
    if (!placement) throw new ToolError("편집할 집 배치를 찾을 수 없습니다");
    const at = { x: placement.x, y: placement.y };
    const plan = planQuickHouseDrag(map, ts, { mapId: map.id, start: at, end: at },
      { style: quickHouseStyles(ts)[0]!, width: placement.w, stories: 1, resize: "roof", roofWidth: args.roofWidth as number,
        ...(args.roofForm === "gable" || args.roofForm === "hip" ? { roofForm: args.roofForm } : {}) });
    if (!plan.ok || !plan.apply || !plan.kit || plan.resizedPlacementId !== placement.id) throw new ToolError(plan.reason, { code: "terrain-roof-resize", mapId: map.id });
    if (!ts.structureKits?.some(k => k.id === plan.kit!.id)) ts.structureKits = [...(ts.structureKits ?? []), plan.kit];
    plan.apply(map);
    return { summary: plan.reason, data: { placementId: placement.id, kitId: plan.kit.id, roofWidth: plan.kit.parts?.find(p => p.id === "roof")?.w } };
  },
};

const rampTool: ToolDefinition = {
  name: "place_terrain_ramp", mode: "write", domains: ["map", "tile"],
  description: "1:1 평지 격자 언덕의 남쪽 절벽(우선) 또는 가장자리에 원본 돌계단(폭 2·4·6칸)을 놓아 위·아래 단을 통행 가능하게 잇는다(map.relief 들어올림 없음). at은 절벽 위/벽면/발치 근처 좌표. 보통 lay_terrain_road로 길과 돌계단을 함께 잇고, 단독 돌계단이 필요할 때 이 도구를 쓴다.",
  parameters: { type: "object", properties: { mapId, at: point, width: { type: "integer", enum: [2, 4, 6] } }, required: ["mapId", "at"], additionalProperties: false },
  run(project, args) {
    const map = requireMap(project, args.mapId as string), ts = tilesetFor(project, map), at = checkedPoint(map, args.at);
    if (map.terrainDesign?.frameLock === true) {
      throw new ToolError(`${map.name}(${map.id}): 땅 모양 잠금이 켜져 있어 돌계단·경사로를 바꿀 수 없습니다`, { code: "terrain-frame-locked", mapId: map.id });
    }
    const rawLock = activeToolLockRegion(project);
    const clipRegion = rawLock && rawLock.mapId === map.id ? rawLock : undefined;
    const width = typeof args.width === "number" ? args.width : 2;
    if (!hasRelief(map.relief)) {
      const plan = planFlatStairOnDraft(map, ts, at, width, undefined, clipRegion);
      if (!plan.ok || !plan.apply) throw new ToolError(plan.reason, { code: "terrain-ramp-placement", mapId: map.id });
      plan.apply(map);
      return { summary: plan.reason, data: { terrainMode: "flat-grid", cells: plan.cells, rampLength: reliefRampLength(map, ts) } };
    }
    const plan = planReliefRamp(map, { ...at, face: "top" }, typeof args.width === "number" ? args.width : 4, false);
    if (!plan.ok || !plan.apply) throw new ToolError(plan.reason, { code: "terrain-ramp-placement", mapId: map.id });
    plan.apply(map);
    return { summary: plan.reason, data: { rampLength: reliefRampLength(map, ts) } };
  },
};

const inspectTool: ToolDefinition = {
  name: "inspect_terrain", mode: "read", domains: ["map", "tile"],
  description: "지형 도구의 실제 단차(1:1 평지 격자 0~3단 또는 구 relief)·돌계단/경사로 수·시야 차단 설정·배치 집의 평탄성·문 앞 좌표·사용 가능한 기본 집 스타일을 읽는다. 집터가 전부 평평한지 확인하고 check_terrain_access로 아래 출발점부터 모든 문 앞까지 실제 통행을 검사한다. 기존 지형 수정·검수는 includeCatalog:false로 읽는다. 새 집 선택 시 houseKits는 쪽별 목록이며 catalog.nextOffset으로 다음 쪽을 조회한다. read_relief는 단차 행렬, show_map_region은 실제 화면 검수에 쓴다.",
  parameters: { type: "object", properties: { mapId,
    includeCatalog: { type: "boolean", description: "기존 지형 수정·검수는 false로 집 카탈로그를 제외한다. 기본 true" },
    query: { type: "string", description: "원본 집 이름/id/태그 검색어(예: 'cabin', '작은', '오두막')" },
    maxWidth: { type: "integer", minimum: 1, description: "집 너비 상한(칸). 좁은 언덕 위 집을 찾을 때 사용" },
    maxHeight: { type: "integer", minimum: 1, description: "집 높이 상한(칸). 좁은 언덕 위 집을 찾을 때 사용" },
    catalogOffset: { type: "integer", minimum: 0, description: "원본 집 목록의 시작 위치. 다음 쪽은 catalog.nextOffset 사용" },
    catalogLimit: { type: "integer", minimum: 1, maximum: 24, description: "원본 집 목록의 쪽 크기. 기본 16" },
  }, required: ["mapId"] },
  run(project, args) {
    const map = requireMap(project, args.mapId as string), ts = tilesetFor(project, map);
    const legacy = hasRelief(map.relief);
    const flat = !legacy ? flatHillStats(map, ts) : null;
    const houses = structurePlacementsOf(map).flatMap(p => {
      const kit = ts.structureKits?.find(k => k.id === p.kitId);
      const door = kit?.parts?.find(part => part.kind === "entrance");
      if (!door) return [];
      const doorFront = { x: p.x + door.dx, y: p.y + door.dy + door.h };
      const heights = new Set<number>();
      for (let y = p.y; y < p.y + p.h; y++) for (let x = p.x; x < p.x + p.w; x++) heights.add(effectiveCellLevel(map, ts, x, y, flat?.levels));
      const level = effectiveCellLevel(map, ts, doorFront.x, doorFront.y, flat?.levels);
      return [{ placementId: p.id, kitId: p.kitId, x: p.x, y: p.y, width: p.w, height: p.h, doorFront,
        level, flat: heights.size === 1 && heights.has(level), heights: [...heights],
        roofResizable: ts.id === "beodeul_city" && /^quick_house_beodeul-/.test(p.kitId),
        parts: kit?.parts?.map(part => ({ id: part.id, kind: part.kind, x: p.x + part.dx, y: p.y + part.dy, width: part.w, height: part.h })) }];
    });
    const rawKits = quickHouseCatalog(ts);
    const queryStr = typeof args.query === "string" ? args.query.trim().toLowerCase() : "";
    const maxW = typeof args.maxWidth === "number" && Number.isFinite(args.maxWidth) ? args.maxWidth : undefined;
    const maxH = typeof args.maxHeight === "number" && Number.isFinite(args.maxHeight) ? args.maxHeight : undefined;
    let kits = rawKits.filter((k) => {
      if (maxW !== undefined && k.width > maxW) return false;
      if (maxH !== undefined && k.height > maxH) return false;
      if (queryStr) {
        const hay = `${k.id} ${k.name} ${(k.ai?.tags ?? []).join(" ")}`.toLowerCase();
        if (!hay.includes(queryStr)) return false;
      }
      return true;
    });
    if (maxW !== undefined || maxH !== undefined) kits = [...kits].sort((a, b) => (a.width * a.height) - (b.width * b.height));
    const offset = Number(args.catalogOffset ?? 0), limit = Number(args.catalogLimit ?? 16);
    const sun = sunlightField(map, ts);
    const maxHeight = legacy ? Math.max(0, ...(map.relief?.levels ?? [])) : (flat?.maxTier ?? 0);
    const stairCells = legacy ? (map.relief?.ramps?.filter(v => v >= 5 && v <= 8).length ?? 0) : (flat?.stairCells ?? 0);
    const terrainMode = legacy ? "legacy-relief" : maxHeight > 0 ? "flat-grid" : "flat";
    const data = { mapId: map.id, tilesetId: map.tilesetId, terrainMode, sunlight: normalizeSunlight(map.sunlight),
      features: map.terrainDesign?.features?.map(f => ({ id: f.id, tool: f.tool, points: f.points, options: f.options, patchCount: f.patches.length })) ?? [],
      lockedCells: map.terrainDesign?.lockedCells ?? [],
      maxHeight,
      rampLength: reliefRampLength(map, ts), stairCells,
      gameplay: { ...DEFAULT_TERRAIN_GAMEPLAY, ...map.terrainDesign?.gameplay }, houses,
      shadowCasterCount: sun?.casters.length ?? 0,
      shadowCasters: sun?.casters.slice(0, 24).map(({ id, kind, height, base }) => ({ id, kind, height, base })) ?? [],
      ...(args.includeCatalog === false ? {} : {
        catalog: { total: kits.length, offset, limit, nextOffset: offset + limit < kits.length ? offset + limit : null },
        houseKits: kits.slice(offset, offset + limit).map(k => { const door = k.parts!.find(p => p.kind === "entrance")!; return {
          id: k.id, name: k.name, width: k.width, height: k.height, tags: k.ai?.tags,
          doorOffset: { x: door.dx, y: door.dy + door.h - 1 }, doorFrontOffset: { x: door.dx, y: door.dy + door.h }, resize: "original",
        }; }),
        houseStyles: quickHouseStyles(ts).map(id => ({ id, name: quickHouseStyleName(id), exampleSize: (() => { const kit = quickHouseKit(ts, { style: id, width: 9, stories: 1 }); return kit ? { width: kit.width, height: kit.height } : undefined; })() })),
      }) };
    return { summary: `고지 ${data.maxHeight}단(${terrainMode}) · 돌계단 ${stairCells}칸 · 집 ${houses.length}채(평탄 ${houses.filter(h => h.flat).length}) · 시야 차단 ${data.gameplay.visionBlocking ? "켬" : "끔"}`, data };
  },
};

const accessTool: ToolDefinition = {
  name: "check_terrain_access", mode: "read", domains: ["map", "tile"],
  description: "에디터 경로 검사와 같은 실제 canMove/canMoveFootprint로 출발점에서 목적지 칸 자체까지 통행을 검사한다. 절벽·돌계단·깊은 물·타일 충돌·선택한 몸 크기·이벤트를 반영한다. 문 칸은 막히므로 inspect_terrain의 doorFront들을 targets로 전달한다. 인접 도달만 검사하는 check_reachability와 목적지가 다르다. reachable:false면 완료를 말하지 말고 도로/돌계단을 수정한다.",
  parameters: { type: "object", properties: { mapId, from: point, targets: { type: "array", items: point },
    width: { type: "integer", minimum: 1, maximum: 12 }, bodyWidth: { type: "integer", minimum: 1, maximum: 8 }, bodyHeight: { type: "integer", minimum: 1, maximum: 8 }, events: { type: "boolean" } }, required: ["mapId", "from", "targets"], additionalProperties: false },
  run(project, args) {
    const map = requireMap(project, args.mapId as string), from = checkedPoint(map, args.from), targets = (args.targets as unknown[]).map(p => checkedPoint(map, p));
    if (!targets.length) throw new ToolError("검사 목적지가 필요합니다");
    const bodyHeight = typeof args.bodyHeight === "number" ? args.bodyHeight : 1;
    const routes = targets.map(to => ({ target: to, ...inspectTerrainRoute(project, map, from, to, typeof args.width === "number" ? args.width : 1,
      { bodyWidth: typeof args.bodyWidth === "number" ? args.bodyWidth : 1, bodyHeight, passRows: bodyHeight, events: args.events !== false, doors: "authored", switches: {} }) }));
    const reachable = routes.every(r => r.reachable);
    return { summary: `실제 지형 통행: ${routes.filter(r => r.reachable).length}/${routes.length}곳 도달`, data: { reachable, routes } };
  },
};
const rectSchema: JsonSchema = {
  type: "object",
  properties: {
    x: { type: "integer", minimum: 0 },
    y: { type: "integer", minimum: 0 },
    w: { type: "integer", minimum: 1 },
    h: { type: "integer", minimum: 1 },
  },
  required: ["x", "y", "w", "h"],
  additionalProperties: false,
};

function parseOptionalRect(value: unknown, mapId: string): TerrainPolishRect | undefined {
  if (value === undefined || value === null) return undefined;
  const r = value as Record<string, unknown>;
  if (
    typeof r !== "object" ||
    !Number.isInteger(r.x) || !Number.isInteger(r.y) ||
    !Number.isInteger(r.w) || !Number.isInteger(r.h) ||
    (r.x as number) < 0 || (r.y as number) < 0 ||
    (r.w as number) < 1 || (r.h as number) < 1
  ) {
    throw new ToolError("rect 는 {x, y, w, h} 양의 정수 사각형이어야 합니다", { code: "invalid-args", mapId });
  }
  return { x: r.x as number, y: r.y as number, w: r.w as number, h: r.h as number };
}

const auditTerrainTool: ToolDefinition = {
  name: "audit_terrain", mode: "read", domains: ["map", "tile"],
  description: "기존 맵(또는 지정 rect)의 망가진 지형 결함을 결정론적으로 진단한다. 평지 잔류 투명벽(557)·깨진 절벽/고아 테두리·직각 오토타일 이음매·물/절벽 위 떠 있는 소품/나무·고아 나무·1칸 톱니 물가·고아 다리·고립 고원(돌계단 위치)·집터 단차 어긋남·구 map.relief 혼재를 좌표·영역·권장 복구 호출과 함께 돌려준다. 기존 지형을 수정하기 전에 가장 먼저 부른다.",
  parameters: {
    type: "object",
    properties: {
      mapId,
      rect: { ...rectSchema, description: "검사할 영역 {x,y,w,h}. 생략하면 맵 전체" },
    },
    required: ["mapId"],
    additionalProperties: false,
  },
  run(project, args) {
    const map = requireMap(project, args.mapId as string);
    const rect = parseOptionalRect(args.rect, map.id);
    const report = auditMapTerrain(project, map, rect);
    return { summary: report.summary, data: report };
  },
};

const repairTerrainTool: ToolDefinition = {
  name: "repair_terrain", mode: "write", domains: ["map", "tile"],
  description: "기존 맵(또는 지정 rect)의 엉망인 지형을 건물·이벤트·잠금칸을 보존하며 한 번에 자동 복구한다. fixes 생략 시 전체 수행: smoothWater(1칸 톱니 물가 정돈) → healCliffs(고아 절벽·잘린 남쪽 절벽·1칸 틈새를 1:1 격자로 재봉합) → cleanStrayOverlays(평지 투명 충돌벽 557 제거 및 빠진 테두리 오버레이 복구) → cleanConflicts(물·절벽 위 기물/나무·고아 나무·고아 다리 정리) → polishAutotiles(물가·모래·흙길 오토타일 마스크 재계산) → connectPlateaus(고립 고원에 돌계단 자동 연결). 구 map.relief 맵을 1:1 격자로 안전 전환하려면 migrateLegacyRelief:true 를 함께 준다. 복구 전/후 감사 결과를 모두 반환한다.",
  parameters: {
    type: "object",
    properties: {
      mapId,
      rect: { ...rectSchema, description: "복구할 영역 {x,y,w,h}. 생략하면 맵 전체" },
      fixes: {
        type: "array",
        items: { type: "string", enum: [...ALL_TERRAIN_REPAIR_FIXES] },
        description: "수행할 복구 항목 목록. 생략하면 전부 수행",
      },
      migrateLegacyRelief: {
        type: "boolean",
        description: "true 면 구 map.relief 언덕을 1:1 평지 격자로 전환(잠긴 칸은 보존)",
      },
    },
    required: ["mapId"],
    additionalProperties: false,
  },
  run(project, args) {
    const map = requireMap(project, args.mapId as string);
    const rect = parseOptionalRect(args.rect, map.id);
    const rawFixes = args.fixes;
    let fixes: TerrainRepairFix[] | undefined;
    if (rawFixes !== undefined) {
      if (!Array.isArray(rawFixes)) throw new ToolError("fixes 는 문자열 배열이어야 합니다", { code: "invalid-args", mapId: map.id });
      const valid = new Set<string>(ALL_TERRAIN_REPAIR_FIXES);
      for (const f of rawFixes) {
        if (typeof f !== "string" || !valid.has(f)) {
          throw new ToolError(`지원하지 않는 repair_terrain fix: ${String(f)}`, { code: "invalid-args", mapId: map.id });
        }
      }
      fixes = rawFixes as TerrainRepairFix[];
    }
    const rawLock = activeToolLockRegion(project);
    const lockRect: TerrainPolishRect | undefined = rawLock && rawLock.mapId === map.id
      ? { x: rawLock.x, y: rawLock.y, w: rawLock.width, h: rawLock.height }
      : undefined;
    let effectiveRect = rect;
    if (lockRect) {
      if (!effectiveRect) {
        effectiveRect = lockRect;
      } else {
        const x0 = Math.max(effectiveRect.x, lockRect.x);
        const y0 = Math.max(effectiveRect.y, lockRect.y);
        const x1 = Math.min(effectiveRect.x + effectiveRect.w, lockRect.x + lockRect.w);
        const y1 = Math.min(effectiveRect.y + effectiveRect.h, lockRect.y + lockRect.h);
        effectiveRect = { x: x0, y: y0, w: Math.max(0, x1 - x0), h: Math.max(0, y1 - y0) };
      }
    }
    const result = repairMapTerrain(project, map, {
      ...(effectiveRect ? { rect: effectiveRect } : {}),
      ...(fixes !== undefined ? { fixes } : {}),
      ...(args.migrateLegacyRelief === true ? { migrateLegacyRelief: true } : {}),
    });
    if (!result.ok) throw new ToolError(result.summary, { code: "terrain-repair-failed", mapId: map.id });
    return {
      summary: result.summary,
      ...(result.warnings.length ? { warnings: [...result.warnings] } : {}),
      data: {
        mapId: map.id,
        changedCells: result.changedCells,
        stats: result.stats,
        beforeDefects: result.before.defectCount,
        beforeDefectCells: result.before.totalDefectCells,
        afterDefects: result.after.defectCount,
        afterDefectCells: result.after.totalDefectCells,
        healthy: result.after.healthy,
        remainingDefects: result.after.defects,
      },
    };
  },
};

const polishTerrainTool: ToolDefinition = {
  name: "polish_terrain", mode: "write", domains: ["map", "tile"],
  description: "이미 깔려 있는 하층 지형(모래·흙길·물가 등 저장 시점 오토타일)의 이웃 마스크를 다시 계산해 직각/계단식 경계를 부드럽게 다듬는다. 멤버가 아닌 바닥·소품·상층·이벤트는 손대지 않는다.",
  parameters: {
    type: "object",
    properties: {
      mapId,
      rect: { ...rectSchema, description: "다듬을 영역 {x,y,w,h}. 생략하면 맵 전체" },
    },
    required: ["mapId"],
    additionalProperties: false,
  },
  run(project, args) {
    const map = requireMap(project, args.mapId as string);
    const ts = tilesetFor(project, map);
    const rect = parseOptionalRect(args.rect, map.id);
    const rawLock = activeToolLockRegion(project);
    const lockRect: TerrainPolishRect | undefined = rawLock && rawLock.mapId === map.id
      ? { x: rawLock.x, y: rawLock.y, w: rawLock.width, h: rawLock.height }
      : undefined;
    let effectiveRect = rect;
    if (lockRect) {
      if (!effectiveRect) {
        effectiveRect = lockRect;
      } else {
        const x0 = Math.max(effectiveRect.x, lockRect.x);
        const y0 = Math.max(effectiveRect.y, lockRect.y);
        const x1 = Math.min(effectiveRect.x + effectiveRect.w, lockRect.x + lockRect.w);
        const y1 = Math.min(effectiveRect.y + effectiveRect.h, lockRect.y + lockRect.h);
        effectiveRect = { x: x0, y: y0, w: Math.max(0, x1 - x0), h: Math.max(0, y1 - y0) };
      }
    }
    const area = clampTerrainRect(map, effectiveRect);
    const structures = structureCellSet(map);
    const canWrite = (x: number, y: number): boolean => {
      const idx = y * map.width + x;
      return x >= area.x && y >= area.y && x < area.x + area.w && y < area.y + area.h
        && !terrainLocked(map.terrainDesign, idx)
        && !structures.has(idx);
    };
    const res = polishMapTerrain(map, ts, area, canWrite);
    return {
      summary: describeTerrainPolish(map.name || map.id, res),
      data: { mapId: map.id, ...res },
    };
  },
};

export const TERRAIN_TOOLS: readonly ToolDefinition[] = [
  designTool, houseTool, roadTool, rampTool, roofTool, inspectTool, accessTool,
  auditTerrainTool, repairTerrainTool, polishTerrainTool,
];
