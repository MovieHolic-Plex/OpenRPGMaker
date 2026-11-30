// editor/tools/reliefTools.ts
// 1:1 평지 격자 언덕(flatGridTerrain) 도구 — 읽기(read_relief)·빚기(sculpt_relief)·검사(check_relief).
//
// 구 방식(map.relief 렌더링 Y-오프셋 들어올리기)은 화면 좌표와 타일·이벤트 좌표가 어긋나는 버그가 있어 사용하지 않는다.
// 대신 flatGridTerrain.ts 가 칩셋의 원본 풀 테두리·2단 절벽·돌계단 타일을 1:1 정위치 격자에 직접 굽는다(0~3단 적층).
// ops DSL(@/project/relief/ops)로 산·능선·골짜기·계단식 단을 한 번에 빚고, 통행은 돌계단(place_terrain_ramp·lay_terrain_road)으로 잇는다.

import { applyFlatHillGridToDraft, flatHillStats, MAX_FLAT_HILL_TIER } from "@/editor/flatGridTerrain";
import { checkRelief, reliefMatrixText } from "@/project/relief/check";
import { buildReliefOps, type ReliefOpsSpec } from "@/project/relief/ops";
import { gridFromRelief, type HeightGrid } from "@/project/relief/types";
import type { GameMap, TilesetDef } from "@/project/types";
import { requireMap } from "./mapHelpers";
import { reliefAccess } from "./reliefAccess";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";

const SCULPT_EXAMPLE = {
  mapId: "map_1",
  ops: [
    { op: "plateau", rect: [4, 2, 20, 12], h: 1, rough: 0.2 },
    { op: "plateau", rect: [8, 4, 16, 9], h: 2, rough: 0.2 },
  ],
};

const FLAT_OPS_SPEC = `{"ops":[ ... ]}   좌표 [x,y], y=0 이 북쪽(화면 위). 1:1 평지 격자 언덕 0~${MAX_FLAT_HILL_TIER}단(map.relief 들어올림 없음, 화면·이벤트 좌표 100% 일치).
fill      {"op":"fill","h":1}
rect      {"op":"rect","rect":[x0,y0,x1,y1],"h":1,"mode":"set|max|min|add"}      네모 고원 (x1,y1 포함, 최소 폭 3 × 높이 4칸 이상)
plateau   {"op":"plateau","rect":[x0,y0,x1,y1],"h":1,"rough":0.2}                  사각 안의 자연스러운 고원 (1단=일반 언덕, 2~3단=다중 적층 언덕)
mountain  {"op":"mountain","at":[x,y],"peak":3,"slope":3,"rough":0.3}             다중 언덕 봉우리
ridge     {"op":"ridge","path":[[x,y],...],"h":2,"width":5,"slope":3}              능선
canyon    {"op":"canyon","path":[[x,y],...],"width":3,"h":0}                        선 따라 파낸 골짜기 (폭 칸, 바닥 0단)
terraces  {"op":"terraces","rect":[x0,y0,x1,y1],"from":1,"to":3,"toward":"north|south|east|west"}   계단식 단
rough     {"op":"rough","rect":[x0,y0,x1,y1],"amount":0.3}                          윤곽 거칠게
smooth    {"op":"smooth","rect":[x0,y0,x1,y1],"iter":1}                             다듬기
주의: 각 단은 1:1 타일(북·좌·우 1칸 테두리 + 안쪽 보행 가능 평지 + 남쪽 2칸 흙절벽)로 직접 굽힌다.
      집이나 NPC 를 올리려면 고원 안쪽 평지가 넉넉하도록 rect 를 최소 7×7칸 이상으로 잡고, 남쪽 절벽에 place_terrain_ramp 또는 lay_terrain_road 로 돌계단을 놓아 통행을 잇는다.`;

function levelsToGrid(levels: ArrayLike<number>, width: number, height: number): HeightGrid {
  const grid: HeightGrid = [];
  for (let y = 0; y < height; y += 1) {
    const row = new Array<number>(width);
    for (let x = 0; x < width; x += 1) row[x] = levels[y * width + x] ?? 0;
    grid.push(row);
  }
  return grid;
}

function emptyGrid(width: number, height: number): HeightGrid {
  return Array.from({ length: height }, () => new Array<number>(width).fill(0));
}

function currentFlatOrLegacyGrid(map: GameMap, tileset: TilesetDef | undefined): {
  grid: HeightGrid;
  mode: "flat-grid" | "legacy-relief" | "flat";
  maxTier: number;
  stairCells: number;
} {
  const flat = flatHillStats(map, tileset);
  if (flat && flat.maxTier > 0) {
    return {
      grid: levelsToGrid(flat.levels, map.width, map.height),
      mode: "flat-grid",
      maxTier: flat.maxTier,
      stairCells: flat.stairCells,
    };
  }
  if (map.relief?.levels.some((v) => v > 0)) {
    const grid = gridFromRelief(map.relief);
    const maxTier = Math.max(0, ...map.relief.levels);
    const stairCells = map.relief.ramps?.filter((v) => v >= 1 && v <= 8).length ?? 0;
    return { grid, mode: "legacy-relief", maxTier, stairCells };
  }
  return { grid: emptyGrid(map.width, map.height), mode: "flat", maxTier: 0, stairCells: 0 };
}

function protectHeightEdits(
  map: GameMap,
  tileset: TilesetDef | undefined,
  prevGrid: HeightGrid,
  nextGrid: HeightGrid,
): void {
  for (const i of map.terrainDesign?.lockedCells ?? []) {
    const x = i % map.width, y = Math.floor(i / map.width);
    const prev = Math.min(MAX_FLAT_HILL_TIER, prevGrid[y]?.[x] ?? 0);
    const next = Math.max(0, Math.min(MAX_FLAT_HILL_TIER, Math.round(nextGrid[y]?.[x] ?? 0)));
    if (next !== prev) {
      throw new ToolError(`잠긴 칸 (${x},${y})의 높이를 바꿀 수 없습니다. 영역을 피하거나 design_terrain lock/unlock으로 먼저 해제하세요`, { code: "terrain-locked-height", mapId: map.id });
    }
  }
  for (const p of map.structurePlacements ?? []) {
    const door = tileset?.structureKits?.find(k => k.id === p.kitId)?.parts?.find(part => part.kind === "entrance");
    if (!door) continue;
    const cells: { x: number; y: number }[] = [];
    for (let y = p.y; y < p.y + p.h; y++) for (let x = p.x; x < p.x + p.w; x++) cells.push({ x, y });
    cells.push({ x: p.x + door.dx, y: p.y + door.dy + door.h });
    const levelOf = (g: HeightGrid, x: number, y: number) => Math.max(0, Math.min(MAX_FLAT_HILL_TIER, Math.round(g[y]?.[x] ?? 0)));
    const changed = cells.some(({ x, y }) => levelOf(nextGrid, x, y) !== levelOf(prevGrid, x, y));
    if (changed && new Set(cells.map(({ x, y }) => levelOf(nextGrid, x, y))).size > 1) {
      throw new ToolError(`구조물 ${p.id}의 집터와 문 앞 높이가 어긋납니다. 집터 rect:[${p.x},${p.y},${p.x + p.w - 1},${p.y + p.h - 1}] 전체와 문 앞 (${p.x + door.dx},${p.y + door.dy + door.h})을 같은 높이로 유지하세요`, { code: "terrain-house-foundation", mapId: map.id });
    }
  }
}

const readRelief: ToolDefinition = {
  name: "read_relief",
  description:
    "맵의 언덕 단차(1:1 평지 격자 0~3단, 또는 구 relief)를 읽는다. data.matrix 는 한 줄 = 한 행(위=북), 글자 하나 = 한 칸 단차(0=평지, 1~3=언덕 단). "
    + "data.check 는 통행·돌계단 검사 글. 언덕이 없는 맵은 전부 0.",
  mode: "read",
  domains: ["map", "tile"],
  invalidArgsExample: { mapId: "map_1" },
  parameters: { type: "object", properties: { mapId: { type: "string" } }, required: ["mapId"] },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const tileset = draft.tilesets[map.tilesetId];
    const cur = currentFlatOrLegacyGrid(map, tileset);
    const access = reliefAccess(draft, map);
    const baseCheck = cur.mode === "legacy-relief"
      ? `${checkRelief(cur.grid, map.relief?.style).text}\n주의: 구 렌더링 들어올림(map.relief) 지형입니다. sculpt_relief 로 다시 빚으면 1:1 평지 격자 타일 언덕으로 전환됩니다.`
      : cur.maxTier > 0
        ? `1:1 평지 격자 언덕 최대 ${cur.maxTier}단 · 돌계단 ${cur.stairCells}칸 (렌더링 들어올림 없음)`
        : "평지(전부 0단)";
    const checkText = access ? `${baseCheck}\n${access.text}` : baseCheck;
    return {
      summary: `${map.name} 언덕 ${cur.maxTier > 0 ? `최대 ${cur.maxTier}단(${cur.mode === "legacy-relief" ? "구 relief" : "1:1 격자"})` : "없음(전부 0단)"} — ${map.width}×${map.height}`,
      data: {
        width: map.width,
        height: map.height,
        hasRelief: cur.maxTier > 0,
        terrainMode: cur.mode,
        maxTier: cur.maxTier,
        stairCells: cur.stairCells,
        matrix: reliefMatrixText(cur.grid),
        check: checkText,
      },
    };
  },
};

const sculptRelief: ToolDefinition = {
  name: "sculpt_relief",
  description:
    "맵에 1:1 평지 격자 타일 언덕(0~3단 적층)을 ops 로 빚는다 — 구 방식(map.relief 렌더링 들어올리기)을 쓰지 않고, 원본 풀 테두리·2단 절벽 타일을 1:1 정위치 격자에 직접 굽는다(화면 좌표와 이벤트/NPC 좌표가 100% 일치). "
    + "지금 언덕 위에 차례로 덧칠한다(reset:true 면 0단 평지에서 시작하며 구 map.relief 잔재도 제거). "
    + "잠금 칸의 높이 변경과 기존 집의 집터/문 앞을 기울이는 변경은 거부한다. "
    + "쓰고 나면 통행 검사 글을 돌려준다 — 도달 못 하는 높은 땅이 있으면 남쪽 절벽에 place_terrain_ramp 또는 lay_terrain_road 로 돌계단을 놓아라. "
    + `ops 문법(size 는 맵 크기를 따르므로 무시된다):\n${FLAT_OPS_SPEC}`,
  mode: "write",
  domains: ["map", "tile"],
  invalidArgsExample: SCULPT_EXAMPLE,
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      ops: {
        type: "array",
        description: "{op:fill|rect|plateau|mountain|ridge|canyon|terraces|rough|smooth, ...} 배열 — 1:1 평지 격자 0~3단",
        items: { type: "object", additionalProperties: true },
      },
      seed: { type: "integer", description: "rough·plateau 들쭉날쭉 난수 씨앗(기본 1)" },
      reset: { type: "boolean", description: "true 면 지금 언덕을 비우고 0단 평지에서 시작" },
    },
    required: ["mapId", "ops"],
  },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    if (map.terrainDesign?.frameLock === true) {
      throw new ToolError(`${map.name}(${map.id}): 땅 모양 잠금이 켜져 있어 언덕·높이를 바꿀 수 없습니다`, { code: "terrain-frame-locked", mapId: map.id });
    }
    const tileset = draft.tilesets[map.tilesetId];
    if (!tileset) throw new ToolError(`타일셋을 찾을 수 없습니다: ${map.tilesetId}`, { code: "invalid-args", mapId: map.id });
    const ops = args.ops;
    if (!Array.isArray(ops) || ops.length === 0 || ops.some((o) => typeof o !== "object" || o === null || typeof (o as { op?: unknown }).op !== "string")) {
      throw new ToolError(`ops 는 {op:...} 객체 배열이어야 합니다. 예: ${JSON.stringify(SCULPT_EXAMPLE)}`, { code: "invalid-args", mapId: map.id });
    }
    const seed = typeof args.seed === "number" && Number.isInteger(args.seed) ? args.seed : 1;
    const prev = currentFlatOrLegacyGrid(map, tileset);
    const base = args.reset === true
      ? emptyGrid(map.width, map.height)
      : prev.grid.map((row) => row.map((v) => Math.min(MAX_FLAT_HILL_TIER, Math.max(0, Math.round(v)))));
    const { h, log } = buildReliefOps({ seed, ops: ops as ReliefOpsSpec["ops"] }, base);
    protectHeightEdits(map, tileset, prev.grid, h);

    const applied = applyFlatHillGridToDraft(map, tileset, h, { reset: args.reset === true });
    if (!applied.ok) throw new ToolError(applied.reason, { code: "terrain-flat-spec-missing", mapId: map.id });

    const access = reliefAccess(draft, map);
    const checkSummary = `${applied.reason} · 돌계단 ${applied.stairCells}칸 (map.relief 들어올림 없음)`;
    const warnings = [...log, ...(access && access.unreachableHigh > 0 ? [access.text] : [])];
    return {
      summary: `${map.name} 1:1 격자 언덕 ${ops.length}개 op 적용 — 최대 ${applied.maxTier}단, 변경 ${applied.changed}칸`
        + (access ? `, 도달 못 하는 높은 땅 ${access.unreachableHigh}칸` : ""),
      ...(warnings.length ? { warnings } : {}),
      data: {
        terrainMode: "flat-grid",
        maxTier: applied.maxTier,
        maxLevel: MAX_FLAT_HILL_TIER,
        changedCells: applied.changed,
        stairCells: applied.stairCells,
        check: access ? `${checkSummary}\n${access.text}` : checkSummary,
        ...(access ? { access } : {}),
      },
    };
  },
};

const checkReliefTool: ToolDefinition = {
  name: "check_relief",
  description:
    "맵의 1:1 평지 격자 언덕(또는 구 relief)을 검사한다 — 출발점에서 걸어 닿지 못하는 높은 땅(돌계단 없는 단)과 놓을 수 있는 place_terrain_ramp 자리를 글로 돌려준다.",
  mode: "read",
  domains: ["map", "tile"],
  invalidArgsExample: { mapId: "map_1" },
  parameters: { type: "object", properties: { mapId: { type: "string" } }, required: ["mapId"] },
  run(draft, args): ToolExecResult {
    const map = requireMap(draft, args.mapId as string);
    const tileset = draft.tilesets[map.tilesetId];
    const cur = currentFlatOrLegacyGrid(map, tileset);
    const access = reliefAccess(draft, map);
    if (cur.mode === "legacy-relief") {
      const check = checkRelief(cur.grid, map.relief?.style);
      return {
        summary: `${map.name} 구 relief 검사 — 가려진 칸 ${check.hidden}, 깎인 칸 ${check.cut}`
          + (access ? `, 도달 못 하는 높은 땅 ${access.unreachableHigh}칸` : ""),
        data: {
          terrainMode: "legacy-relief",
          text: access ? `${check.text}\n${access.text}` : check.text,
          hidden: check.hidden,
          cut: check.cut,
          hiddenRegions: check.hiddenRegions,
          ...(access ? { unreachableHigh: access.unreachableHigh, unreachableRegions: access.regions, accessStart: access.start } : {}),
        },
      };
    }
    const baseText = cur.maxTier > 0
      ? `1:1 평지 격자 언덕 최대 ${cur.maxTier}단 · 돌계단 ${cur.stairCells}칸 (렌더링 들어올림 없음)`
      : "평지(전부 0단)";
    return {
      summary: `${map.name} 1:1 격자 언덕 검사 — 최대 ${cur.maxTier}단`
        + (access ? `, 도달 못 하는 높은 땅 ${access.unreachableHigh}칸` : ""),
      data: {
        terrainMode: cur.mode,
        maxTier: cur.maxTier,
        stairCells: cur.stairCells,
        text: access ? `${baseText}\n${access.text}` : baseText,
        hidden: 0,
        cut: 0,
        hiddenRegions: [],
        ...(access ? { unreachableHigh: access.unreachableHigh, unreachableRegions: access.regions, accessStart: access.start } : {}),
      },
    };
  },
};

export const RELIEF_TOOLS: readonly ToolDefinition[] = [readRelief, sculptRelief, checkReliefTool];
