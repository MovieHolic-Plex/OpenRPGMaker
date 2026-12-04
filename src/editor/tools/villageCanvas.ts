// 칩셋 공용 얇은 평면 야외 캔버스 시공기(2026-12-01 탈빌더 방향 · 2026-12-04 전 칩셋 일반화 + lines + patch 모드).
// 절차적 배치 공식은 0%다 — 모델이 좌표·곡선 길·강·연못·건물·담장·가로수 열·소품을 직접 JSON 으로 쓰고,
// 이 모듈은 단일 draft 위에서 오토타일 재계산·지형 그룹/키트 칠하기·반복 줄 스탬프·겹침/물위/문앞 도달성·밀도 검사만 즉시 수행한다.
// 신규 생성(mode:"replace", 기본)과 기존 맵 배치 꾸미기(mode:"patch")를 모두 지원하며 전 평면 칩셋(44종)에 공통 적용된다.
import { isPassable } from "@/project/collision";
import { autotileEditTriggersGroup, shapeAutotileGroupAround } from "@/project/defaults/autotileEngine";
import type { GameMap, Project, StructureKitDef, TilesetDef } from "@/project/types";
import { CONSTRUCTION_TOOLS_V3 } from "./v3/constructionTools";
import { ToolError, type ToolExecResult } from "./types";

export interface CanvasRect {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
}

export interface CanvasPath {
  readonly points: readonly { readonly x: number; readonly y: number }[];
  readonly width?: number;
}

export interface CanvasSurface {
  readonly material: string;
  readonly rects?: readonly CanvasRect[];
  readonly ellipses?: readonly CanvasRect[];
  readonly paths?: readonly CanvasPath[];
}

export interface CanvasWallRing {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly style?: "mud" | "palace" | "fort";
  readonly gate?: { readonly x: number; readonly kitId?: string };
}

export interface CanvasStamp {
  readonly kitId: string;
  readonly x: number;
  readonly y: number;
  readonly label?: string;
  /** true 면 이미 위층 타일이 있는 칸과 겹칠 때 건너뛴다(patch 모드 기본 true). */
  readonly avoidOverlap?: boolean;
}

export interface CanvasLine {
  readonly kitId: string;
  readonly from: { readonly x: number; readonly y: number };
  readonly to: { readonly x: number; readonly y: number };
  /** 축 방향 간격(칸). 생략 시 가로/세로 방향 키트 크기 + gap. */
  readonly step?: number;
  /** 연속 배치 사이 추가 빈칸 수(기본 0). */
  readonly gap?: number;
  /** true 면 기존 위층 물체와 겹치는 칸은 건너뛴다(patch 모드 기본 true). */
  readonly avoidOverlap?: boolean;
}

export interface VillageCanvasLayout {
  readonly mode?: "replace" | "patch";
  readonly name?: string;
  readonly tilesetId?: string;
  readonly width?: number;
  readonly height?: number;
  readonly baseMaterial?: string;
  /** patch 모드에서 깨진/중복 상층 타일을 먼저 비울 사각형 목록. */
  readonly clearUpperRects?: readonly CanvasRect[];
  readonly surfaces?: readonly CanvasSurface[];
  readonly wallRings?: readonly CanvasWallRing[];
  /** 담장·생울타리·가로수·전봇대·2차선 도로 단면 등을 두 점 사이로 한 번에 반복 배치. */
  readonly lines?: readonly CanvasLine[];
  readonly bridges?: readonly CanvasStamp[];
  readonly buildings?: readonly CanvasStamp[];
  readonly stamps?: readonly CanvasStamp[];
}

export interface CanvasDoorRecord {
  readonly piece: string;
  readonly name: string;
  readonly door: readonly [number, number];
  readonly step: readonly [number, number];
  readonly front: readonly [number, number];
}

export interface CanvasPlacedBuilding {
  readonly kitId: string;
  readonly name: string;
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly door?: readonly [number, number];
  readonly front?: readonly [number, number];
}

export interface VillageCanvasStats {
  readonly width: number;
  readonly height: number;
  readonly bareGrassPct: number;
  readonly upperCoveragePct: number;
  readonly waterCells: number;
  readonly roadCells: number;
  readonly passableCells: number;
  readonly reachableCells: number;
  readonly reachRatioPct: number;
  readonly edgeRoadCount: number;
  readonly buildingsCount: number;
  readonly duplicateBuildingMax: number;
  readonly buildingOverlaps: number;
  readonly buildingsOnWater: number;
  readonly doorsTotal: number;
  readonly doorsReachable: number;
  readonly doorsOnRoad: number;
  readonly stampedProps: number;
  readonly skippedOverlaps: number;
}

export const VILLAGE_CANVAS_FORMAT =
  `{"mode":"replace","width":48,"height":40,"surfaces":[{"material":"<autotile/tileGroup/kit:id/tile:N>","paths":[{"points":[{"x":0,"y":20},{"x":47,"y":20}],"width":3}],"rects":[{"x":10,"y":12,"w":12,"h":8}]}],"lines":[{"kitId":"<fence/tree/road-kit>","from":{"x":2,"y":2},"to":{"x":44,"y":2},"gap":2}],"buildings":[{"kitId":"<building-kit>","x":8,"y":5,"label":"마을회관"}],"stamps":[{"kitId":"<prop-kit>","x":14,"y":12}]}`;

const RECT_ITEM = {
  type: "object",
  properties: { x: { type: "integer" }, y: { type: "integer" }, w: { type: "integer" }, h: { type: "integer" } },
  required: ["x", "y", "w", "h"],
} as const;

const POINT_ITEM = {
  type: "object",
  properties: { x: { type: "integer" }, y: { type: "integer" } },
  required: ["x", "y"],
} as const;

const STAMP_ITEM = {
  type: "object",
  properties: {
    kitId: { type: "string" },
    x: { type: "integer" },
    y: { type: "integer" },
    label: { type: "string" },
    avoidOverlap: { type: "boolean", description: "skip if upper footprint overlaps an existing object (default true in patch mode)" },
  },
  required: ["kitId", "x", "y"],
} as const;

const LINE_ITEM = {
  type: "object",
  properties: {
    kitId: { type: "string", description: "fence, hedge, street tree, utility pole, or repeating road/paving kit id" },
    from: POINT_ITEM,
    to: POINT_ITEM,
    step: { type: "integer", description: "optional center-to-center cell step (defaults to kit width/height + gap)" },
    gap: { type: "integer", description: "optional extra empty cells between stamps (default 0)" },
    avoidOverlap: { type: "boolean", description: "skip individual stamps that collide with existing upperTiles (default true in patch mode)" },
  },
  required: ["kitId", "from", "to"],
} as const;

export const VILLAGE_CANVAS_SCHEMA = {
  type: "object",
  description:
    "(any outdoor flat chipset — joseon_baram, modern_city, jp_city, farm_valley, snow_north, desert_east, etc.) batch outdoor canvas authored directly in one call: paints surfaces (autotiles, tileGroups, kit:<terrain-kit>, or tile:<id>), repeats lines (fences, hedges, tree rows, 2-lane roads, poles), stamps wallRings/bridges/buildings/props, and verifies overlaps, door reachability & ground density. Use mode:'replace' to author a fresh map or mode:'patch' to richly dress an existing map while preserving events & layout.",
  properties: {
    mode: { type: "string", enum: ["replace", "patch"], description: "replace (default): build fresh map; patch: preserve existing map & events and layer surfaces/lines/buildings/stamps on top" },
    name: { type: "string" },
    tilesetId: { type: "string", description: "chipset id (defaults to target map's tileset or joseon_baram)" },
    width: { type: "integer", description: "map width in tiles (20–80; optional in patch mode)" },
    height: { type: "integer", description: "map height in tiles (16–80; optional in patch mode)" },
    baseMaterial: { type: "string", description: "optional base fill material replacing default ground (replace mode only)" },
    clearUpperRects: { type: "array", items: RECT_ITEM, description: "optional upper-layer cleanup rectangles (useful in patch mode to remove stray tiles or copy-pasted buildings before replacing)" },
    surfaces: {
      type: "array",
      description: "ground/water/road/sidewalk/yard/paddy/forest surfaces painted IN ORDER. Accepts autotile names, tileGroup ids/names (e.g. 'mc:lawn', 'mc:road'), 'kit:<terrainKitId>', or 'tile:<id>'.",
      items: {
        type: "object",
        properties: {
          material: { type: "string", description: "exact material name/id from read_village_canvas_catalog" },
          rects: { type: "array", items: RECT_ITEM },
          ellipses: { type: "array", items: RECT_ITEM, description: "organic rounded ponds, groves, hills, plazas" },
          paths: {
            type: "array",
            description: "winding roads, rivers, stone avenues along polyline points",
            items: {
              type: "object",
              properties: {
                points: { type: "array", items: POINT_ITEM },
                width: { type: "integer", description: "path width in cells (1–8)" },
              },
              required: ["points"],
            },
          },
        },
        required: ["material"],
      },
    },
    wallRings: {
      type: "array",
      description: "optional rectangular walled compounds (mud | palace | fort, Joseon wall kits) with optional south gate",
      items: {
        type: "object",
        properties: {
          x: { type: "integer" }, y: { type: "integer" }, w: { type: "integer" }, h: { type: "integer" },
          style: { type: "string", enum: ["mud", "palace", "fort"] },
          gate: { type: "object", properties: { x: { type: "integer" }, kitId: { type: "string" } }, required: ["x"] },
        },
        required: ["x", "y", "w", "h"],
      },
    },
    lines: {
      type: "array",
      items: LINE_ITEM,
      description: "repeating rows/columns of fences, hedges, trees, street lamps, utility poles, pavers, or road lane kits",
    },
    bridges: { type: "array", items: STAMP_ITEM, description: "bridges stamped over water (align road with deck rows)" },
    buildings: { type: "array", items: STAMP_ITEM, description: "distinct buildings & gates stamped on dry land (avoid copy-pasting 3+ identical kits)" },
    stamps: { type: "array", items: STAMP_ITEM, description: "trees, bushes, stalls, vehicles, benches, signs, rocks, docks, boats, props" },
  },
} as const;

const fillRegionTool = CONSTRUCTION_TOOLS_V3.find((t) => t.name === "fill_region")!;

/** 같은 칩셋의 structureKit 을 맵의 lower/upper 타일에 직접 찍는다(-1 칸은 기존 땅을 보존). */
function stampKitDirect(map: GameMap, kit: StructureKitDef, x: number, y: number): void {
  const W = map.width;
  const H = map.height;
  for (let dy = 0; dy < kit.rows.length; dy++) {
    const gy = y + dy;
    if (gy < 0 || gy >= H) continue;
    const row = kit.rows[dy]!;
    const lower = row.tiles;
    const upper = row.upperTiles;
    const cols = Math.max(lower.length, upper?.length ?? 0);
    for (let dx = 0; dx < cols; dx++) {
      const gx = x + dx;
      if (gx < 0 || gx >= W) continue;
      const idx = gy * W + gx;
      const lo = lower[dx] ?? -1;
      const up = upper?.[dx] ?? -1;
      if (lo >= 0) map.lowerTiles[idx] = lo;
      if (up >= 0) map.upperTiles[idx] = up;
    }
  }
}

/** 키트의 upperTiles 가 기존 맵의 비어 있지 않은 upperTiles 와 겹치는지 확인한다. */
function kitOverlapsExistingUpper(map: GameMap, kit: StructureKitDef, x: number, y: number): boolean {
  const W = map.width;
  const H = map.height;
  for (let dy = 0; dy < kit.rows.length; dy++) {
    const gy = y + dy;
    if (gy < 0 || gy >= H) continue;
    const upper = kit.rows[dy]!.upperTiles;
    if (!upper) continue;
    for (let dx = 0; dx < upper.length; dx++) {
      const up = upper[dx] ?? -1;
      if (up < 0) continue;
      const gx = x + dx;
      if (gx < 0 || gx >= W) continue;
      if ((map.upperTiles[gy * W + gx] ?? -1) >= 0) return true;
    }
  }
  return false;
}

function normKitId(tilesetId: string, raw: string): string {
  const s = String(raw ?? "").trim();
  const prefix = `kit:${tilesetId}/`;
  if (s.startsWith(prefix)) return s.slice(prefix.length);
  if (s.startsWith("kit:")) {
    const slash = s.indexOf("/");
    return slash >= 0 ? s.slice(slash + 1) : s.slice(4);
  }
  return s;
}

function isWaterTile(ts: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  for (const ag of ts.autotileGroups ?? []) {
    if (/water|pool|bog|pond|river|lake|sea/i.test(ag.id) && ag.memberTileIds.includes(tile)) return true;
  }
  if (ts.id === "modern_city" && tile === 23) return true;
  const meta = ts.tileMeta?.[tile];
  return meta?.role === "water" || !!meta?.tags?.some((t: string) => /water|river|pond|lake|sea/i.test(t));
}

function isRoadOrYardTile(ts: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  for (const ag of ts.autotileGroups ?? []) {
    if (/road|yard|slab|palace_court|trail|sidewalk|curb|pave|path|street|dirt|lane|cobble/i.test(ag.id) && ag.memberTileIds.includes(tile)) return true;
  }
  for (const tg of ts.tileGroups ?? []) {
    if (/road|sidewalk|curb|crosswalk|brick|pave|yard|path|plaza|street|alley|dirt|lane|cobble/i.test(tg.id) && tg.tileIds.includes(tile)) return true;
  }
  if (ts.id === "joseon_baram" && tile >= 4 && tile <= 7) return true;
  if (ts.id === "modern_city" && ((tile >= 1 && tile <= 16) || (tile >= 20 && tile <= 22) || (tile >= 77 && tile <= 92))) return true;
  const meta = ts.tileMeta?.[tile];
  return meta?.role === "road" || !!meta?.tags?.some((t: string) => /road|sidewalk|pave|plaza|asphalt|path|curb|dirt|cobble/i.test(t));
}

function isBaseGrassTile(ts: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  if (ts.id === "joseon_baram") return tile >= 0 && tile <= 3;
  if (ts.id === "modern_city") {
    if (tile === 17 || tile === 18 || tile === 10743) return true;
    for (const tg of ts.tileGroups ?? []) {
      if (tg.id === "mc:lawn" && tg.tileIds.includes(tile)) return true;
    }
    return false;
  }
  const meta = ts.tileMeta?.[tile];
  return !!meta?.tags?.some((t: string) => t === "grass" || t === "meadow" || t === "lawn");
}

function kitsOfTileset(ts: TilesetDef): Map<string, StructureKitDef> {
  return new Map((ts.structureKits ?? []).map((k) => [k.id, k]));
}

function entrancePartOf(k: StructureKitDef) {
  const parts = (k as unknown as { parts?: { id?: string; kind: string; dx: number; dy: number; w?: number; h?: number }[] }).parts ?? [];
  return parts.find((p) => p.kind === "entrance" && p.id === "door") ?? parts.find((p) => p.kind === "entrance");
}

function cellHash(x: number, y: number): number {
  let h = (x * 374761393 + y * 668265263) >>> 0;
  h = ((h ^ (h >>> 13)) * 1274126177) >>> 0;
  return (h ^ (h >>> 16)) >>> 0;
}

function cellsForRect(W: number, H: number, r: CanvasRect): { x: number; y: number }[] {
  const out: { x: number; y: number }[] = [];
  const x0 = Math.max(0, Math.floor(r.x));
  const y0 = Math.max(0, Math.floor(r.y));
  const x1 = Math.min(W, Math.floor(r.x + r.w));
  const y1 = Math.min(H, Math.floor(r.y + r.h));
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) out.push({ x, y });
  return out;
}

function cellsForEllipse(W: number, H: number, r: CanvasRect): { x: number; y: number }[] {
  const out: { x: number; y: number }[] = [];
  const rx = Math.max(0.5, r.w / 2);
  const ry = Math.max(0.5, r.h / 2);
  const cx = r.x + rx;
  const cy = r.y + ry;
  const x0 = Math.max(0, Math.floor(r.x));
  const y0 = Math.max(0, Math.floor(r.y));
  const x1 = Math.min(W, Math.ceil(r.x + r.w));
  const y1 = Math.min(H, Math.ceil(r.y + r.h));
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      const dx = (x + 0.5 - cx) / rx;
      const dy = (y + 0.5 - cy) / ry;
      if (dx * dx + dy * dy <= 1.0) out.push({ x, y });
    }
  }
  return out;
}

function cellsForPath(W: number, H: number, p: CanvasPath): { x: number; y: number }[] {
  const pts = p.points ?? [];
  if (!pts.length) return [];
  const width = Math.max(1, Math.min(8, Math.floor(p.width ?? 2)));
  const halfLo = Math.floor((width - 1) / 2);
  const halfHi = width - 1 - halfLo;
  const seen = new Set<number>();
  const out: { x: number; y: number }[] = [];
  const mark = (cx: number, cy: number) => {
    for (let dy = -halfLo; dy <= halfHi; dy++) {
      for (let dx = -halfLo; dx <= halfHi; dx++) {
        const gx = cx + dx, gy = cy + dy;
        if (gx < 0 || gy < 0 || gx >= W || gy >= H) continue;
        const idx = gy * W + gx;
        if (seen.has(idx)) continue;
        seen.add(idx);
        out.push({ x: gx, y: gy });
      }
    }
  };
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i]!;
    const b = pts[i + 1] ?? a;
    const steps = Math.max(1, Math.abs(b.x - a.x), Math.abs(b.y - a.y));
    for (let s = 0; s <= steps; s++) {
      const gx = Math.round(a.x + ((b.x - a.x) * s) / steps);
      const gy = Math.round(a.y + ((b.y - a.y) * s) / steps);
      mark(gx, gy);
    }
  }
  return out;
}

type ResolvedDirectSurface =
  | { readonly kind: "tiles"; readonly tileIds: readonly number[] }
  | { readonly kind: "kit"; readonly kit: StructureKitDef };

function resolveDirectSurface(ts: TilesetDef, kits: Map<string, StructureKitDef>, material: string): ResolvedDirectSurface | undefined {
  const raw = material.trim();
  if (!raw) return undefined;
  const tileMatch = /^(?:tile:)?(\d+)$/i.exec(raw);
  if (tileMatch) {
    const tid = Number(tileMatch[1]);
    if (Number.isInteger(tid) && tid >= 0 && tid < ts.count) return { kind: "tiles", tileIds: [tid] };
  }
  const normKit = normKitId(ts.id, raw);
  const kitHit = raw.startsWith("kit:") ? kits.get(normKit) : kits.get(raw);
  if (kitHit) return { kind: "kit", kit: kitHit };
  const lower = raw.toLowerCase();
  const tg = (ts.tileGroups ?? []).find((g) => g.id.toLowerCase() === lower || g.name.toLowerCase() === lower || g.name.toLowerCase().includes(lower));
  if (tg && tg.tileIds.length) return { kind: "tiles", tileIds: tg.tileIds };
  const ag = (ts.autotileGroups ?? []).find((g) => g.id.toLowerCase() === lower || g.name.toLowerCase() === lower);
  if (ag && ag.memberTileIds.length) {
    const body = ag.variantMap[String((ag.neighborhood ?? 4) === 8 ? 255 : 15)] ?? ag.memberTileIds[0]!;
    return { kind: "tiles", tileIds: [body] };
  }
  return undefined;
}

/** fill_region 이 지원하지 않는 tileGroup / tile:<n> / terrain kit:<id> 표면을 직접 칠하고 주변 오토타일을 자동 정합한다. */
function paintDirectSurface(
  map: GameMap,
  ts: TilesetDef,
  resolved: ResolvedDirectSurface,
  cells: readonly { x: number; y: number }[],
): void {
  if (!cells.length) return;
  const W = map.width;
  const minX = Math.min(...cells.map((c) => c.x));
  const minY = Math.min(...cells.map((c) => c.y));
  const previous: number[] = [];
  const nextTiles: number[] = [];

  for (const c of cells) {
    const idx = c.y * W + c.x;
    const prev = map.lowerTiles[idx] ?? -1;
    previous.push(prev);
    let nextLo = prev;
    if (resolved.kind === "tiles") {
      const ids = resolved.tileIds;
      nextLo = ids.length === 1 ? ids[0]! : ids[cellHash(c.x, c.y) % ids.length]!;
      map.lowerTiles[idx] = nextLo;
    } else {
      const k = resolved.kit;
      const rx = ((c.x - minX) % k.width + k.width) % k.width;
      const ry = ((c.y - minY) % k.height + k.height) % k.height;
      const row = k.rows[ry];
      const lo = row?.tiles[rx] ?? -1;
      const up = row?.upperTiles?.[rx] ?? -1;
      if (lo >= 0) {
        map.lowerTiles[idx] = lo;
        nextLo = lo;
      }
      if (up >= 0) map.upperTiles[idx] = up;
    }
    nextTiles.push(nextLo);
  }

  for (const ag of ts.autotileGroups ?? []) {
    if ((ag.layer ?? "lower") !== "lower") continue;
    if (previous.some((prev, i) => autotileEditTriggersGroup(ag, prev, nextTiles[i]!))) {
      shapeAutotileGroupAround(map, ag, cells);
    }
  }
}

function paintSurface(
  draft: Project,
  map: GameMap,
  ts: TilesetDef,
  kits: Map<string, StructureKitDef>,
  s: CanvasSurface,
  errors: string[],
): void {
  const mat = String(s.material ?? "").trim();
  if (!mat) return;
  const directPreferred = /^(?:tile:\d+|\d+|kit:|mc:)/i.test(mat) || kits.has(mat);
  const direct = resolveDirectSurface(ts, kits, mat);

  const runShape = (shape: "rect" | "ellipse" | "path", payload: CanvasRect | CanvasPath) => {
    if (!directPreferred) {
      try {
        if (shape === "path") {
          const p = payload as CanvasPath;
          fillRegionTool.run(draft, { mapId: map.id, path: p.points, width: Math.max(1, Math.min(8, Math.floor(p.width ?? 2))), material: mat });
        } else {
          const r = payload as CanvasRect;
          fillRegionTool.run(draft, { mapId: map.id, rect: { x: r.x, y: r.y, w: r.w, h: r.h }, material: mat, shape });
        }
        return;
      } catch (err) {
        if (!direct) {
          errors.push(`surface ${mat} ${shape}: ${err instanceof Error ? err.message : String(err)}`);
          return;
        }
      }
    }
    if (!direct) {
      errors.push(`unknown surface material "${mat}" for tileset ${ts.id}`);
      return;
    }
    const cells = shape === "rect"
      ? cellsForRect(map.width, map.height, payload as CanvasRect)
      : shape === "ellipse"
        ? cellsForEllipse(map.width, map.height, payload as CanvasRect)
        : cellsForPath(map.width, map.height, payload as CanvasPath);
    paintDirectSurface(map, ts, direct, cells);
  };

  for (const r of s.rects ?? []) runShape("rect", r);
  for (const e of s.ellipses ?? []) runShape("ellipse", e);
  for (const p of s.paths ?? []) if (p.points?.length) runShape("path", p);
}

export interface VillageCanvasCatalogOptions {
  readonly query?: string;
  readonly tag?: string;
  readonly maxPerGroup?: number;
}

const INDOOR_KIT_RE = /(?:^mc-in-|^mc-c-|-in-|실내|interior|bedroom|bathroom|kitchen|classroom|office-desk)/i;
const TREE_KIT_RE = /(?:tree|bush|hedge|azalea|shrub|zelkova|ginkgo|pine|sakura|cherry|willow|flower|plant|나무|가로수|덤불|관목|꽃|수풀)/i;
const FENCE_KIT_RE = /(?:fence|wall|hedge|railing|guardrail|barrier|gate|담장|울타리|생울타리|난간|옹벽|돌담)/i;
const VARIANT_SUFFIX_RE = /(?:-(?:cream|gray|rose|blue|green|red|beige|brown|white|dark|light|warm|cool|roof-[a-z0-9]+)|-[BC])$/i;

function isBuildingKit(k: StructureKitDef): boolean {
  const role = String(k.ai?.role ?? "");
  const tags = k.ai?.tags ?? [];
  return role === "building" || tags.includes("building") || /(?:^|-)bld-|^bd-house-/i.test(k.id);
}

function kitMatchesFilter(k: StructureKitDef, queryWords: readonly string[], tagLower: string): number {
  const tags = (k.ai?.tags ?? []).map((t) => t.toLowerCase());
  const hay = `${k.id} ${k.name ?? ""} ${k.ai?.description ?? ""} ${tags.join(" ")}`.toLowerCase();
  if (tagLower && !tags.some((t) => t === tagLower || t.includes(tagLower)) && !hay.includes(tagLower)) return -1;
  if (queryWords.length && !queryWords.every((w) => hay.includes(w))) return -1;
  let score = 0;
  if (tagLower && tags.includes(tagLower)) score += 10;
  if (tags.includes("country:kr")) score += 3;
  if (tags.includes("OGV2 감사 재작화") || tags.includes("Carbon 그림")) score += 2;
  return score;
}

/** 칩셋의 야외 재료·오토타일·키트 카탈로그(역할별 자동 압축). 조선은 359종 전용 사전을 유지하고, 나머지 43개 칩셋은 메타데이터에서 자동 생성한다. */
export function villageCanvasCatalog(ts: TilesetDef, options?: VillageCanvasCatalogOptions): string {
  const query = (options?.query ?? "").trim();
  const tag = (options?.tag ?? "").trim();
  if (ts.id === "joseon_baram" && !query && !tag) return joseonCanvasCatalog(ts);

  const maxPerGroup = Math.max(10, Math.min(80, options?.maxPerGroup ?? 36));
  const queryWords = query ? query.toLowerCase().split(/\s+/u).filter(Boolean) : [];
  const tagLower = tag.toLowerCase();
  const includeIndoor = queryWords.some((w) => /실내|indoor|interior|room/i.test(w));

  const lines: string[] = [
    `# Outdoor Village Canvas Catalog (chipset: ${ts.id} · ${ts.name ?? ts.id}, 16px flat cells)${tag ? ` [tag: ${tag}]` : ""}${query ? ` [query: "${query}"]` : ""}`,
    "Author a rich, varied, non-barren outdoor map using exact material names and kitIds below. Never leave >60% blank grass or copy-paste 3+ identical buildings.",
    "",
    "## 1. Ground & Surface Materials (for surfaces[].material / baseMaterial)",
  ];

  for (const g of (ts.autotileGroups ?? []).slice(0, 24)) {
    lines.push(`- ${g.name} (autotile: ${g.id})`);
  }
  const OUTDOOR_TG_SKIP = /(?:interior|parking|building:|prop:|shadow|marking|floor-|wall-)/i;
  for (const tg of (ts.tileGroups ?? []).filter((g) => !OUTDOOR_TG_SKIP.test(g.id) && (g.role === "terrain" || g.role === "water" || String(g.role) === "road" || /ground|road|sidewalk|lawn|brick|park|water|grass|dirt|sand|plaza/i.test(g.id))).slice(0, 24)) {
    lines.push(`- ${tg.id} — ${tg.name} (${tg.tileIds.length} tile variants)`);
  }

  const terrainKits: { kit: StructureKitDef; score: number }[] = [];
  const buildings: { kit: StructureKitDef; score: number }[] = [];
  const trees: { kit: StructureKitDef; score: number }[] = [];
  const fences: { kit: StructureKitDef; score: number }[] = [];
  const props: { kit: StructureKitDef; score: number }[] = [];

  for (const k of ts.structureKits ?? []) {
    const idAndTags = `${k.id} ${(k.ai?.tags ?? []).join(" ")} ${k.name ?? ""}`;
    if (!includeIndoor && INDOOR_KIT_RE.test(idAndTags)) continue;
    const score = kitMatchesFilter(k, queryWords, tagLower);
    if (score < 0) continue;
    const role = String(k.ai?.role ?? "");
    if (role === "terrain" || (k.rows.every((r) => !r.upperTiles || r.upperTiles.every((u) => u < 0)) && k.rows.some((r) => r.tiles.some((t) => t >= 0)))) {
      terrainKits.push({ kit: k, score });
    } else if (isBuildingKit(k)) {
      buildings.push({ kit: k, score });
    } else if (FENCE_KIT_RE.test(idAndTags) && k.width <= 6 && k.height <= 4) {
      fences.push({ kit: k, score });
    } else if (TREE_KIT_RE.test(idAndTags)) {
      trees.push({ kit: k, score });
    } else {
      props.push({ kit: k, score });
    }
  }

  const sortScored = (list: { kit: StructureKitDef; score: number }[]) =>
    list.sort((a, b) => b.score - a.score || a.kit.id.localeCompare(b.kit.id));

  if (terrainKits.length) {
    sortScored(terrainKits);
    lines.push("- Repeating Ground/Road Kits (use as `kit:<id>` in surfaces or in `lines`):");
    for (const { kit } of terrainKits.slice(0, 24)) {
      lines.push(`  - kit:${kit.id} (${kit.width}×${kit.height}) — ${kit.name ?? kit.id}`);
    }
  }
  if (ts.id === "modern_city") {
    lines.push("- Handy single tiles: `tile:1` (asphalt) · `tile:7` (sidewalk, auto-curbs ONLY next to road) · `tile:19` (flowerbed) · `tile:20` (light brick plaza) · `tile:22` (sandy rural path)");
  }

  // Collapse building color/letter variants so many distinct silhouettes fit in the catalog
  const seenBldBase = new Set<string>();
  sortScored(buildings);
  const dedupBuildings = buildings.filter(({ kit }) => {
    const base = kit.id.replace(VARIANT_SUFFIX_RE, "");
    if (seenBldBase.has(base)) return false;
    seenBldBase.add(base);
    return true;
  });

  const fmtKit = (k: StructureKitDef) => {
    const ent = entrancePartOf(k);
    const door = ent ? ` door(${ent.dx},${ent.dy}) front(x+${ent.dx},y+${k.height})` : "";
    return `- ${k.id} (${k.width}×${k.height}${door}) — ${k.name ?? k.id}`;
  };

  lines.push("", `## 2. Buildings (${dedupBuildings.length} distinct families${buildings.length > dedupBuildings.length ? `, ${buildings.length} total variants` : ""})`);
  for (const { kit } of dedupBuildings.slice(0, maxPerGroup)) lines.push(fmtKit(kit));

  sortScored(trees);
  lines.push("", `## 3. Trees, Bushes & Foliage (${trees.length})`);
  for (const { kit } of trees.slice(0, maxPerGroup)) lines.push(fmtKit(kit));

  sortScored(fences);
  lines.push("", `## 4. Fences, Walls, Hedges & Borders (great for lines[]) (${fences.length})`);
  for (const { kit } of fences.slice(0, maxPerGroup)) lines.push(fmtKit(kit));

  sortScored(props);
  lines.push("", `## 5. Street, Village & Theme Props (${props.length})`);
  for (const { kit } of props.slice(0, maxPerGroup)) lines.push(fmtKit(kit));

  lines.push(
    "",
    "## 6. Usage Rules",
    "- New outdoor map: `lay_village_canvas({ canvas: { mode:'replace', width, height, surfaces, lines, buildings, stamps }, tilesetId })`.",
    "- Dress/upgrade an existing map in one batch (preserving events & buildings): `lay_village_canvas({ mapId, canvas: { mode:'patch', clearUpperRects?, surfaces, lines, buildings?, stamps } })`.",
    "- Filter this catalog further with `read_village_canvas_catalog({ mapId, tag:'country:kr' })` or `query:'...'`.",
  );
  return lines.join("\n");
}

function joseonCanvasCatalog(ts: TilesetDef): string {
  const byId = kitsOfTileset(ts);
  const fmt = (ids: readonly string[]) =>
    ids
      .map((id) => {
        const k = byId.get(id);
        if (!k) return undefined;
        const ent = entrancePartOf(k);
        const d = ent ? ` door(${ent.dx},${ent.dy})` : "";
        return `${k.id}(${k.width}x${k.height}${d})`;
      })
      .filter(Boolean)
      .join(", ");

  return [
    "# Joseon Village Canvas Catalog (chipset joseon_baram, 16px cells)",
    "Design a genuinely distinct village matching the user's theme — DO NOT default to a generic green-grass + rectangular-grid crossroads! Mix terrains, curved paths, ellipses, L/U/courtyard hanok, multi-story inns, fortress walls, rocky cliffs, dark forests, ponds, docks or markets to fit the story.",
    "",
    "## 1. Ground & Autotile Materials (exact strings for surfaces[].material / baseMaterial)",
    "- Rural/Village: `조선 풀` (bright grass) · `조선 흙길 (4변형)` (dirt road) · `조선 마당 (4변형)` (courtyard dirt, blends w/ road) · `조선 모 논` (green rice paddy) · `조선 빈 논` (fallow paddy) · `조선 밭이랑` (tilled crops)",
    "- Capital/Palace: `국내성 석판 길` (stone avenue autotile) · `조선 판석` (stone paving) · `궁궐 마당` (palace court) · `국내성 해자·못 (푸른 물)` (blue fortress moat water)",
    "- Water: `조선 강·연못` (natural river/pond water, blocked unless bridged)",
    "- Mountain/Forest/Wilds: `사냥터 숲 바닥(낙엽)` (deep forest leaf floor — great for mountain/hermit villages!) · `사냥터 키 큰 풀·억새` (tall reeds/grass) · `사냥터 짐승길` (forest trail) · `사냥터 바위산 윗면` (rocky mountain mesa/cliff) · `사냥터 늪` (marsh/bog)",
    "- Expanded Baram Biomes (47-blob remastered): `숲속 화강암 돌길 (47-Blob)` (stone road on forest, zero green halo) · `숲속 계곡 강물 (47-Blob·애니)` (animated river on forest) · `극지방 설원 눈밭 (47-Blob)` · `극지방 빙판 (47-Blob)` · `용궁 해저 모래바닥 (47-Blob)` · `흉가·유령굴 저주받은 흙 (47-Blob)` · `해골굴·지하묘지 석판 (47-Blob)` · `화산·지옥굴 현무암 (47-Blob)`",
    "",
    "## 2. Buildings & Landmarks — kitId(WxH door(dx,dy)); door front = (x+dx, y+H) must touch road/yard",
    `- 4 Sinsu Shrines & Class Guilds (OGv2): ${fmt(["jb-ogv2-shrine-cheongryong", "jb-ogv2-shrine-baekho", "jb-ogv2-shrine-jujak", "jb-ogv2-shrine-hyeonmu", "jb-ogv2-guild-martial", "jb-ogv2-guild-arcane"])}`,
    `- Port, Mountain, Temple & Capital Landmarks (OGv2): ${fmt(["jb-ogv2-port-sailship", "jb-ogv2-port-pier", "jb-ogv2-port-beacon-tower", "jb-ogv2-port-fish-stall", "jb-ogv2-port-fish-rack", "jb-ogv2-port-net-stand", "jb-ogv2-mtn-shingle-hut", "jb-ogv2-mtn-post-stable", "jb-ogv2-mtn-charcoal-kiln", "jb-ogv2-mtn-herb-rack", "jb-ogv2-mtn-oxcart", "jb-ogv2-mtn-rope-bridge", "jb-ogv2-tpl-buddha-shrine", "jb-ogv2-tpl-iljumun", "jb-ogv2-tpl-bell-pavilion", "jb-ogv2-tpl-pagoda5", "jb-ogv2-tpl-lotus-lantern", "jb-ogv2-tpl-sacred-tree", "jb-ogv2-cap-apothecary", "jb-ogv2-cap-lantern-arch", "jb-ogv2-cap-mask-stage", "jb-ogv2-cap-palanquin", "jb-ogv2-cap-side-giwa", "jb-ogv2-cap-side-thatch"])}`,
    `- Baram Biomes & Hunting Dungeon Landmarks (OGv2): ${fmt(["jb-ogv2-biome-seonang-tree", "jb-ogv2-biome-haunted-house", "jb-ogv2-biome-bone-altar", "jb-ogv2-biome-ice-igloo", "jb-ogv2-biome-dragon-gate", "jb-ogv2-biome-dungeon-stairs"])}`,
    `- Commoner Thatch & Guilds: ${fmt(["jb-thatch_jumak", "jb-thatch_smithy", "jb-thatch_bangatgan", "jb-thatch_house_6", "jb-thatch_house_5", "jb-thatch_house_4", "jb-thatch_house_3", "jb-thatch_hut_2", "jb-thatch_porch_5", "jb-thatch_gotgan", "jb-thatch_maguan", "jb-wondumak"])}`,
    `- Noble Giwa & Offices: ${fmt(["jb-giwa_house_6", "jb-giwa_house_5", "jb-giwa_house_4", "jb-giwa_house_3", "jb-giwa_seodang", "jb-giwa_seowon", "jb-giwa_haengnang_7", "jb-giwa_numa", "jb-giwa_sadang", "jb-gwanah_7", "jb-gwanah_5", "jb-pavilion_5", "jb-pavilion_5g", "jb-nugak"])}`,
    `- L/U/Courtyard Hanok & Multi-Story Inns/Shops (great for varied silhouettes!): ${fmt(["jb-gn_l_giwa_6", "jb-gn_l_brown_5g", "jb-gn_l_teal_7", "jb-gn_l_thatch_5", "jb-gn_u_giwa_7", "jb-gn_u_brown_8g", "jb-gn_u_thatch_6", "jb-gn_g2_nugak_5", "jb-gn_g2_inn_6", "jb-gn_g3_nugak_4t", "jb-gn_g3_inn_7", "jb-gn_shop_smithy", "jb-gn_shop_butcher", "jb-gn_shop_cloth", "jb-gn_shop_armory"])}`,
    `- Fortress, Palace & Towers: ${fmt(["jb-gate_solseul", "jb-gate_4", "jb-gate_pyeong", "jb-fort_gate", "jb-gungnae_gate_great_8", "jb-gungnae_gate_small_6", "jb-palace_gate_4", "jb-palace_hall_5", "jb-palace_jeongak_a", "jb-tower_sulsa_5", "jb-gungnae_tower_corner_4", "jb-hongsalmun", "jb-deungrong_mun"])}`,
    "",
    "## 3. Bridges, Waterside, Market, Mountain & Rural Props",
    `- Bridges: ${fmt(["jb-bridge", "jb-gungnae_bridge_h5", "jb-gungnae_bridge_v5", "jb-gungnae_bridge_narrow_h", "jb-gungnae_bridge_narrow_v"])} (jb-bridge 5x4 spans N-S river width 3–4; rows y+1..y+2 = walkable E-W deck)`,
    `- Market & Town Life: ${fmt(["jb-market_stall", "jb-market_stall_thatch", "jb-market_stall_cloth", "jb-market_stall_pots", "jb-well", "jb-jars", "jb-jangdokdae", "jb-bench", "jb-pyeongsang", "jb-mat_peppers", "jb-firewood", "jb-stove_pot", "jb-lantern", "jb-flower_bed"])}`,
    `- Farms, Water & Rituals: ${fmt(["jb-waterwheel", "jb-yeonja_mill", "jb-dilbang", "jb-millstone", "jb-laundry", "jb-dock", "jb-boat", "jb-stepping_stones", "jb-bank_stairs", "jb-haystack", "jb-scarecrow", "jb-seonangdang", "jb-geumjul_altar", "jb-jangseung_m", "jb-jangseung_f", "jb-sotdae", "jb-stone_pagoda", "jb-stele"])}`,
    `- Mountain/Wilds/Camps: ${fmt(["jb-fld_cave_a", "jb-fld_cave_b", "jb-fld_boulder_mass", "jb-fld_rock_l_a", "jb-fld_rock_m_a", "jb-fld_rock_s_a", "jb-fld_tent_a", "jb-fld_tent_b", "jb-fld_campfire", "jb-fld_rack", "jb-fld_signpost", "jb-fld_ruin_pagoda", "jb-fld_grave_a", "jb-fld_tombstone", "jb-fld_dead_a", "jb-fld_log_a", "jb-fld_stump_a", "jb-fld_flowers_a"])}`,
    `- Trees & Foliage: ${fmt(["jb-zelkova_a", "jb-zelkova_b", "jb-zelkova_c", "jb-pine_a", "jb-pine_b", "jb-pine_c", "jb-palace_pine_a", "jb-persimmon_a", "jb-persimmon_b", "jb-willow", "jb-bamboo_grove", "jb-bamboo", "jb-bush_l_a", "jb-bush_a", "jb-bush_b", "jb-bush_s_a", "jb-small_z_a", "jb-small_p", "jb-reeds", "jb-rocks"])}`,
    `- Walls & Fences (or use wallRings / lines): ${fmt(["jb-wall_h", "jb-wall_v", "jb-palace_wall_h", "jb-palace_wall_v", "jb-fort_wall_h", "jb-fence_h", "jb-toldam", "jb-dolmadam", "jb-sarip"])}`,
    "",
    "## 4. Layout Rules (validated automatically)",
    "- Use `paths` (curved roads/rivers) and `ellipses` (ponds/forest clearings/hills) alongside `rects` so the village feels organic, not boxy.",
    "- Never overlap buildings with each other or with water. Every building's door front `(x+dx, y+H)` must be reachable on foot from a map-edge road.",
    `- JSON shape: ${VILLAGE_CANVAS_FORMAT}`,
  ].join("\n");
}

function stampWallRing(
  map: GameMap,
  tilesetId: string,
  kits: Map<string, StructureKitDef>,
  wr: CanvasWallRing,
  errors: string[],
  placedBuildings: { kitId: string; kit: StructureKitDef; x: number; y: number; label?: string }[],
): number {
  const { x: rx, y: ry, w: rw, h: rh, gate } = wr;
  if (rw < 6 || rh < 6) {
    errors.push(`wallRing too small (${rx},${ry},${rw}x${rh}, min 6x6)`);
    return 0;
  }
  const style = wr.style ?? "mud";
  const prefix = style === "palace" ? "jb-palace_wall" : "jb-wall";
  const cNW = kits.has(`${prefix}_corner_nw`) ? `${prefix}_corner_nw` : kits.has(`${prefix}_nw`) ? `${prefix}_nw` : "jb-wall_corner_nw";
  const cNE = kits.has(`${prefix}_corner_ne`) ? `${prefix}_corner_ne` : kits.has(`${prefix}_ne`) ? `${prefix}_ne` : "jb-wall_corner_ne";
  const cSW = kits.has(`${prefix}_corner_sw`) ? `${prefix}_corner_sw` : kits.has(`${prefix}_sw`) ? `${prefix}_sw` : "jb-wall_corner_sw";
  const cSE = kits.has(`${prefix}_corner_se`) ? `${prefix}_corner_se` : kits.has(`${prefix}_se`) ? `${prefix}_se` : "jb-wall_corner_se";
  const wallH = style === "fort" && kits.has("jb-fort_wall_h") ? "jb-fort_wall_h" : kits.has(`${prefix}_h`) ? `${prefix}_h` : "jb-wall_h";
  const wallV = style === "fort" && kits.has("jb-fort_wall_v") ? "jb-fort_wall_v" : kits.has(`${prefix}_v`) ? `${prefix}_v` : "jb-wall_v";
  const topH = kits.get(wallH)?.height ?? 2;

  const gateKitId = gate ? normKitId(tilesetId, gate.kitId ?? (style === "palace" ? "jb-palace_gate_4" : style === "fort" ? "jb-fort_gate" : "jb-gate_solseul")) : undefined;
  const gateKit = gateKitId ? kits.get(gateKitId) : undefined;
  const gateX0 = gate && gateKit ? gate.x : -999;
  const gateX1 = gate && gateKit ? gate.x + gateKit.width - 1 : -999;

  let count = 0;
  const stamp = (kitId: string, x: number, y: number) => {
    const kit = kits.get(kitId);
    if (!kit) return;
    stampKitDirect(map, kit, x, y);
    count += 1;
  };

  if (style === "fort") {
    for (let wx = rx; wx < rx + rw; wx++) stamp(wallH, wx, ry);
    for (let wy = ry + topH; wy < ry + rh - topH; wy++) {
      stamp(wallV, rx, wy);
      stamp(wallV, rx + rw - 1, wy);
    }
    for (let wx = rx; wx < rx + rw; wx++) {
      if (wx >= gateX0 && wx <= gateX1) continue;
      stamp(wallH, wx, ry + rh - topH);
    }
  } else {
    stamp(cNW, rx, ry);
    stamp(cNE, rx + rw - 1, ry);
    for (let wx = rx + 1; wx < rx + rw - 1; wx++) stamp(wallH, wx, ry);
    for (let wy = ry + 2; wy < ry + rh - 2; wy++) {
      stamp(wallV, rx, wy);
      stamp(wallV, rx + rw - 1, wy);
    }
    stamp(cSW, rx, ry + rh - 2);
    stamp(cSE, rx + rw - 1, ry + rh - 2);
    for (let wx = rx + 1; wx < rx + rw - 1; wx++) {
      if (wx >= gateX0 && wx <= gateX1) continue;
      stamp(wallH, wx, ry + rh - 2);
    }
  }

  if (gate && gateKit && gateKitId) {
    const gy = ry + rh - gateKit.height;
    stampKitDirect(map, gateKit, gate.x, gy);
    placedBuildings.push({ kitId: gateKitId, kit: gateKit, x: gate.x, y: gy, label: gateKit.name });
    count += 1;
  }
  return count;
}

function stampLine(
  map: GameMap,
  ts: TilesetDef,
  tilesetId: string,
  kits: Map<string, StructureKitDef>,
  line: CanvasLine,
  defaultAvoidOverlap: boolean,
  warnings: string[],
): { stamped: number; skipped: number } {
  const kid = normKitId(tilesetId, line.kitId);
  const kit = kits.get(kid);
  if (!kit) {
    warnings.push(`unknown line kitId "${line.kitId}" skipped`);
    return { stamped: 0, skipped: 0 };
  }
  const dxTotal = line.to.x - line.from.x;
  const dyTotal = line.to.y - line.from.y;
  const dist = Math.hypot(dxTotal, dyTotal);
  const horizontal = Math.abs(dxTotal) >= Math.abs(dyTotal);
  const gap = Math.max(0, Math.floor(line.gap ?? 0));
  const step = Math.max(1, Math.floor(line.step ?? ((horizontal ? kit.width : kit.height) + gap)));
  const count = dist === 0 ? 1 : Math.floor(dist / step) + 1;
  const avoidOverlap = line.avoidOverlap ?? defaultAvoidOverlap;
  const isLowerOnly = kit.rows.every((r) => !r.upperTiles || r.upperTiles.every((u) => u < 0));

  let stamped = 0;
  let skipped = 0;
  const paintedLowerPts: { x: number; y: number }[] = [];
  for (let i = 0; i < count; i++) {
    const t = count === 1 ? 0 : (i * step) / dist;
    const gx = Math.round(line.from.x + dxTotal * Math.min(1, t));
    const gy = Math.round(line.from.y + dyTotal * Math.min(1, t));
    if (gx < 0 || gy < 0 || gx + kit.width > map.width || gy + kit.height > map.height) {
      skipped++;
      continue;
    }
    if (avoidOverlap && !isLowerOnly && kitOverlapsExistingUpper(map, kit, gx, gy)) {
      skipped++;
      continue;
    }
    stampKitDirect(map, kit, gx, gy);
    stamped++;
    if (isLowerOnly) {
      for (let ry = 0; ry < kit.height; ry++) {
        for (let rx = 0; rx < kit.width; rx++) paintedLowerPts.push({ x: gx + rx, y: gy + ry });
      }
    }
  }
  if (paintedLowerPts.length) {
    for (const ag of ts.autotileGroups ?? []) {
      if ((ag.layer ?? "lower") === "lower") shapeAutotileGroupAround(map, ag, paintedLowerPts);
    }
  }
  return { stamped, skipped };
}

export function layVillageCanvasInDraft(
  draft: Project,
  layout: VillageCanvasLayout,
  options: {
    readonly tilesetId?: string;
    readonly prepare: (W: number, H: number, tilesetId: string, mode: "replace" | "patch") => { map: GameMap };
  },
): ToolExecResult {
  const mode: "replace" | "patch" = layout.mode === "patch" ? "patch" : "replace";
  const tilesetId = layout.tilesetId?.trim() || options.tilesetId || "joseon_baram";
  const ts = draft.tilesets[tilesetId];
  if (!ts) throw new ToolError(`tileset "${tilesetId}" is not in this project.`, { code: "tileset-missing" });

  const reqW = Math.max(16, Math.min(80, Math.floor(Number(layout.width) || 48)));
  const reqH = Math.max(16, Math.min(80, Math.floor(Number(layout.height) || 40)));
  const { map } = options.prepare(reqW, reqH, tilesetId, mode);
  const W = map.width;
  const H = map.height;
  const mapId = map.id;
  const kits = kitsOfTileset(ts);
  const errors: string[] = [];
  const warnings: string[] = [];

  // 0a. Optional upper cleanup rects (patch mode — remove stray/broken tiles or copy-pasted boxes)
  for (const r of layout.clearUpperRects ?? []) {
    for (const c of cellsForRect(W, H, r)) {
      const idx = c.y * W + c.x;
      map.upperTiles[idx] = -1;
      if (map.upperOverlayTiles) map.upperOverlayTiles[idx] = -1;
    }
  }

  // 0b. Optional base material (replace mode only)
  if (mode === "replace" && layout.baseMaterial?.trim()) {
    paintSurface(draft, map, ts, kits, { material: layout.baseMaterial.trim(), rects: [{ x: 0, y: 0, w: W, h: H }] }, warnings);
  }

  // 1. Surfaces (rects, ellipses, curved paths) — autotile, tileGroup, kit:<id>, or tile:<n>
  for (const s of layout.surfaces ?? []) {
    paintSurface(draft, map, ts, kits, s, errors);
  }

  const placedBuildings: { kitId: string; kit: StructureKitDef; x: number; y: number; label?: string }[] = [];
  let stampedProps = 0;
  let skippedOverlaps = 0;

  // 2. Wall rings
  for (const wr of layout.wallRings ?? []) {
    stampedProps += stampWallRing(map, tilesetId, kits, wr, errors, placedBuildings);
  }

  // 3. Repeating lines (fences, hedges, tree rows, 2-lane roads, utility poles, pavers)
  for (const line of layout.lines ?? []) {
    const res = stampLine(map, ts, tilesetId, kits, line, mode === "patch", warnings);
    stampedProps += res.stamped;
    skippedOverlaps += res.skipped;
  }

  // 4. Bridges
  for (const br of layout.bridges ?? []) {
    const kid = normKitId(tilesetId, br.kitId);
    const kit = kits.get(kid);
    if (!kit) {
      errors.push(`unknown bridge kitId "${br.kitId}"`);
      continue;
    }
    stampKitDirect(map, kit, br.x, br.y);
    stampedProps += 1;
  }

  // 5. Buildings
  for (const b of layout.buildings ?? []) {
    const kid = normKitId(tilesetId, b.kitId);
    const kit = kits.get(kid);
    if (!kit) {
      errors.push(`unknown building kitId "${b.kitId}"`);
      continue;
    }
    if (b.x < 0 || b.y < 0 || b.x + kit.width > W || b.y + kit.height > H) {
      errors.push(`building ${kid}@(${b.x},${b.y}) ${kit.width}x${kit.height} out of bounds ${W}x${H}`);
      continue;
    }
    stampKitDirect(map, kit, b.x, b.y);
    placedBuildings.push({ kitId: kid, kit, x: b.x, y: b.y, label: b.label });
  }

  // 6. Stamps (trees, stalls, props, vehicles, signs, rocks, caves, docks, boats)
  const defaultAvoid = mode === "patch";
  for (const st of layout.stamps ?? []) {
    const kid = normKitId(tilesetId, st.kitId);
    const kit = kits.get(kid);
    if (!kit) {
      warnings.push(`unknown stamp kitId "${st.kitId}" skipped`);
      continue;
    }
    if (st.x < 0 || st.y < 0 || st.x + kit.width > W || st.y + kit.height > H) {
      warnings.push(`out-of-bounds stamp ${kid}@(${st.x},${st.y}) skipped`);
      continue;
    }
    const avoid = st.avoidOverlap ?? defaultAvoid;
    if (avoid && kitOverlapsExistingUpper(map, kit, st.x, st.y)) {
      skippedOverlaps += 1;
      continue;
    }
    stampKitDirect(map, kit, st.x, st.y);
    stampedProps += 1;
  }

  // 7. Machine checks: coverage, edge entrance, BFS reachability, overlaps, building variety & door fronts
  let grassOnly = 0, upperFilled = 0, waterCells = 0, roadCells = 0, passableCells = 0;
  const edgeRoads: { x: number; y: number }[] = [];
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const i = y * W + x;
      const lo = map.lowerTiles[i] ?? -1;
      const up = map.upperTiles[i] ?? -1;
      if (up >= 0) upperFilled++;
      if (isWaterTile(ts, lo)) waterCells++;
      if (isRoadOrYardTile(ts, lo)) roadCells++;
      if (isBaseGrassTile(ts, lo) && up < 0) grassOnly++;
      const walk = isPassable(draft, map, x, y);
      if (walk) {
        passableCells++;
        if ((x === 0 || y === 0 || x === W - 1 || y === H - 1) && isRoadOrYardTile(ts, lo)) edgeRoads.push({ x, y });
      }
    }
  }

  // Pick entrance: prefer south-center edge road, else any edge road, else south-center passable cell
  const cx = Math.floor(W / 2);
  edgeRoads.sort((a, b) => (b.y === H - 1 ? 1 : 0) - (a.y === H - 1 ? 1 : 0) || Math.abs(a.x - cx) - Math.abs(b.x - cx));
  let entrance: { x: number; y: number } | null = edgeRoads[0] ?? null;
  if (!entrance) {
    outer: for (let y = H - 1; y >= 0; y--) {
      for (let d = 0; d < W; d++) {
        for (const x of [cx + d, cx - d]) {
          if (x >= 0 && x < W && isPassable(draft, map, x, y)) { entrance = { x, y }; break outer; }
        }
      }
    }
  }

  const visited = new Uint8Array(W * H);
  let reachableCells = 0;
  if (entrance) {
    const q: number[] = [entrance.y * W + entrance.x];
    visited[entrance.y * W + entrance.x] = 1;
    let head = 0;
    while (head < q.length) {
      const cur = q[head++]!;
      reachableCells++;
      const ux = cur % W, uy = Math.floor(cur / W);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = ux + dx, ny = uy + dy;
        if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
        const ni = ny * W + nx;
        if (visited[ni] || !isPassable(draft, map, nx, ny)) continue;
        visited[ni] = 1;
        q.push(ni);
      }
    }
  }

  let buildingOverlaps = 0;
  let buildingsOnWater = 0;
  let doorsTotal = 0;
  let doorsReachable = 0;
  let doorsOnRoad = 0;
  const doors: CanvasDoorRecord[] = [];
  const placedBuildingRecords: CanvasPlacedBuilding[] = [];
  const unreachableDoors: string[] = [];
  const bldCounts = new Map<string, number>();

  for (let a = 0; a < placedBuildings.length; a++) {
    const ba = placedBuildings[a]!;
    bldCounts.set(ba.kitId, (bldCounts.get(ba.kitId) ?? 0) + 1);
    let hitsWater = false;
    for (let dy = 0; dy < ba.kit.height && !hitsWater; dy++) {
      for (let dx = 0; dx < ba.kit.width; dx++) {
        const gx = ba.x + dx, gy = ba.y + dy;
        if (gx >= 0 && gy >= 0 && gx < W && gy < H && isWaterTile(ts, map.lowerTiles[gy * W + gx] ?? -1)) {
          hitsWater = true;
          break;
        }
      }
    }
    if (hitsWater) {
      buildingsOnWater++;
      errors.push(`building ${ba.kitId}@(${ba.x},${ba.y}) stands on water`);
    }
    for (let b = a + 1; b < placedBuildings.length; b++) {
      const bb = placedBuildings[b]!;
      const ox = Math.min(ba.x + ba.kit.width, bb.x + bb.kit.width) - Math.max(ba.x, bb.x);
      const oy = Math.min(ba.y + ba.kit.height, bb.y + bb.kit.height) - Math.max(ba.y, bb.y);
      if (ox > 0 && oy > 0) {
        buildingOverlaps++;
        errors.push(`buildings overlap: ${ba.kitId}@(${ba.x},${ba.y}) & ${bb.kitId}@(${bb.x},${bb.y})`);
      }
    }
    const ent = entrancePartOf(ba.kit);
    let doorPair: readonly [number, number] | undefined;
    let frontPair: readonly [number, number] | undefined;
    if (ent) {
      const stepX = ba.x + ent.dx;
      const stepY = ba.y + ent.dy;
      const frontX = ba.x + ent.dx;
      const frontY = ba.y + ba.kit.height;
      let doorY = Math.max(0, stepY - 1);
      for (let dy = 1; dy <= 3; dy++) {
        const ty = stepY - dy;
        if (ty >= 0 && !isPassable(draft, map, stepX, ty)) { doorY = ty; break; }
      }
      doorPair = [stepX, doorY];
      frontPair = [frontX, frontY];
      doors.push({
        piece: ba.kitId,
        name: ba.label?.trim() || ba.kit.name || ba.kitId,
        door: doorPair,
        step: [stepX, stepY],
        front: frontPair,
      });
      doorsTotal++;
      const inB = frontX >= 0 && frontY >= 0 && frontX < W && frontY < H;
      const reach = inB && (visited[frontY * W + frontX] === 1 || (stepY < H && visited[stepY * W + stepX] === 1));
      if (reach) doorsReachable++;
      else unreachableDoors.push(`${ba.kitId}@(${ba.x},${ba.y}) front=(${frontX},${frontY})`);
      if (inB && isRoadOrYardTile(ts, map.lowerTiles[frontY * W + frontX] ?? -1)) doorsOnRoad++;
    }
    placedBuildingRecords.push({
      kitId: ba.kitId,
      name: ba.label?.trim() || ba.kit.name || ba.kitId,
      x: ba.x,
      y: ba.y,
      w: ba.kit.width,
      h: ba.kit.height,
      ...(doorPair ? { door: doorPair } : {}),
      ...(frontPair ? { front: frontPair } : {}),
    });
  }

  let duplicateBuildingMax = 0;
  for (const [kid, cnt] of bldCounts) {
    if (cnt > duplicateBuildingMax) duplicateBuildingMax = cnt;
    if (cnt >= 3) warnings.push(`building kit "${kid}" repeated ${cnt} times — vary building silhouettes so facilities look distinct.`);
  }

  if (unreachableDoors.length) warnings.push(`Unreachable building door(s): ${unreachableDoors.join(", ")}`);
  if (mode === "replace" && edgeRoads.length === 0) warnings.push("No road reaches a map edge — consider extending a main road to a map border.");

  const totalCells = Math.max(1, W * H);
  const bareGrassPct = Math.round((grassOnly / totalCells) * 1000) / 10;
  const upperCoveragePct = Math.round((upperFilled / totalCells) * 1000) / 10;
  if (bareGrassPct > 60) {
    warnings.push(`Map is ${bareGrassPct}% bare uniform ground — add ground variety (paths, yards, soil, plazas), border trees/hedges via lines[], and district props.`);
  }
  if (skippedOverlaps > 0) {
    warnings.push(`${skippedOverlaps} prop/line stamp(s) skipped to avoid overlapping existing upper objects.`);
  }

  const stats: VillageCanvasStats = {
    width: W,
    height: H,
    bareGrassPct,
    upperCoveragePct,
    waterCells,
    roadCells,
    passableCells,
    reachableCells,
    reachRatioPct: Math.round((reachableCells / Math.max(1, passableCells)) * 1000) / 10,
    edgeRoadCount: edgeRoads.length,
    buildingsCount: placedBuildings.length,
    duplicateBuildingMax,
    buildingOverlaps,
    buildingsOnWater,
    doorsTotal,
    doorsReachable,
    doorsOnRoad,
    stampedProps,
    skippedOverlaps,
  };

  if (errors.length) {
    warnings.unshift(...errors.map((e) => `[canvas] ${e}`));
  }

  return {
    summary: `${map.name}: ${tilesetId} canvas (${mode}, ${W}×${H}, ${placedBuildings.length} buildings, ${stampedProps} props/lines/walls, doors ${doorsReachable}/${doorsTotal} reachable, bare grass ${bareGrassPct}%, upper ${upperCoveragePct}%)`,
    warnings,
    data: { mapId, tilesetId, mode, entrance, doors, buildings: placedBuildingRecords, stats, errors },
  };
}
