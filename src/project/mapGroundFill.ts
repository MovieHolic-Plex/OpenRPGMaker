import { autotileGroupsForTileset } from "@/project/defaults/autotileGroups";
import { shapeAllAutotileGroupsAround } from "@/project/defaults/autotileEngine";
import { TILE } from "@/project/defaults/constants";
import { isLakeAutotileTile } from "@/project/defaults/lakeAutotile";
import { isRoadTile } from "@/project/defaults/roadAutotile";
import { readTileset } from "@/project/lazyTilesetRead";
import type { GameMap, Project, TilesetDef } from "@/project/types";

/**
 * 맵을 넓힐 때 새로 생기는 아래층(lowerTiles) 칸을 채우는 규칙.
 *
 * 잔디·공허처럼 안쪽으로도 같은 바탕이 이어지는 칸은 가장자리를 그대로 잇는다.
 * 빈칸·길·호수는 맵 밖으로 번지지 않게 바탕 타일로 바꾼다.
 *
 * 실내 출입구는 그렇게 하면 안 된다. 맨 아래 줄은 짧은 바닥 틈과, 그 옆에 이미 구워 둔
 * 천장 테두리(가로 몰딩)다. 그 줄을 통째로 복사하면 바닥이 맵 끝 공허까지 복도가 되고,
 * 몰딩이 한 줄마다 되풀이되어 복도 양쪽에 벽 조각이 생긴다. 테두리 칸과 짧은 출입구는
 * 늘리지 않고, 그 변의 바깥 바탕(공허)으로 채운다. 출입 이벤트가 서 있는 칸은 맵 안이라
 * 좌표도 타일도 그대로다.
 *
 * 위층·확장 레이어·그림자·이벤트는 호출자가 옮긴다.
 */
export type GroundFillSource = Pick<GameMap, "lowerTiles" | "width" | "height">;

/** 출입구로 볼 바닥 틈의 최대 칸 수. 이보다 길거나 변 전체가 바닥이면 방 바닥이라 이어 붙인다. */
export const MAX_ENTRANCE_RUN = 4;

export type EdgeTileClass = "empty" | "floor" | "border" | "field";

type TileMeta = { label?: string; role?: string; tags?: readonly string[] } | null | undefined;

export type EdgeFillHints = {
  readonly classify: (tile: number) => EdgeTileClass;
  /** 변에 바탕이 없어도 실내 밖을 이 칸(공허)으로 채운다. */
  readonly voidTile?: number;
};

const CEILING_LABEL = /^천장\((.+)\) 이웃(\d+)$/u;

export function mapBaseGroundTile(map: GroundFillSource, isFeature: (tile: number) => boolean): number {
  const counts = new Map<number, number>();
  for (const tile of map.lowerTiles) {
    if (tile === TILE.EMPTY || isFeature(tile)) continue;
    counts.set(tile, (counts.get(tile) ?? 0) + 1);
  }
  let best: number = TILE.GRASS;
  let bestCount = 0;
  for (const [tile, count] of counts) {
    if (count > bestCount) {
      best = tile;
      bestCount = count;
    }
  }
  return best;
}

export function groundFeaturePredicate(map: Pick<GameMap, "tilesetId">, tilesets: Record<string, unknown> | undefined): (tile: number) => boolean {
  // 읽기만 한다 — 도구 초안의 지연 타일셋을 복제하지 않는다(lazyTilesetRead.ts).
  const tileset = (tilesets ? readTileset(tilesets as Project["tilesets"], map.tilesetId) : undefined) as Parameters<typeof isLakeAutotileTile>[1];
  // 길·호수 id 표는 기본 합본 칩셋의 칸 번호다. 다른 시트(손 도트 실내 등)에서는 같은 번호가 천장·벽일 수 있다 —
  // 그 칸을 «물·길»로 보고 바탕으로 끊으면 실내를 키울 때 늘어난 줄이 공허가 아니라 천장 조각이 된다(#5452 시험).
  // 시트의 메타가 그 칸을 구조물(벽·천장·지붕·가구)이라고 하면 메타를 믿는다.
  const meta = tilesets ? readTileset(tilesets as Project["tilesets"], map.tilesetId)?.tileMeta : undefined;
  return (tile) => (isRoadTile(tile) || isLakeAutotileTile(tile, tileset)) && !isStructureMeta(meta?.[tile]);
}

function isStructureMeta(meta: TileMeta): boolean {
  if (!meta) return false;
  const tags = meta.tags ?? [];
  return meta.role === "wall" || meta.role === "roof" || meta.role === "building" || meta.role === "furniture"
    || tags.includes("천장") || tags.includes("벽");
}

/** 공허(건물 밖)는 역할이 벽이어도 복제해도 되는 바탕이다. 천장 이웃 칸(«이웃NN»)은 여기 넣지 않는다. */
export function isVoidEdgeMeta(meta: TileMeta): boolean {
  if (!meta) return false;
  const label = meta.label ?? "";
  const tags = meta.tags ?? [];
  if (label.includes("공허")) return true;
  return tags.includes("천장") && tags.includes("벽") && !label.includes("이웃");
}

export function classifyEdgeTile(tile: number, meta: TileMeta): EdgeTileClass {
  if (tile === TILE.EMPTY || meta?.role === "empty") return "empty";
  if (!meta) return "field";
  if (isVoidEdgeMeta(meta)) return "field";
  const tags = meta.tags ?? [];
  if (meta.role === "floor" || tags.includes("바닥")) return "floor";
  if (meta.role === "terrain" || meta.role === "water") return "field";
  if (
    meta.role === "wall" || meta.role === "roof" || meta.role === "building"
    || meta.role === "furniture" || meta.role === "decor" || meta.role === "prop" || meta.role === "stairs"
    || tags.includes("천장") || tags.includes("벽")
  ) return "border";
  return "field";
}

export function edgeFillHints(tileset: Pick<TilesetDef, "tileMeta"> | undefined): EdgeFillHints {
  const meta = tileset?.tileMeta;
  let voidTile: number | undefined;
  if (meta) {
    for (let i = 0; i < meta.length; i += 1) {
      if (isVoidEdgeMeta(meta[i])) { voidTile = i; break; }
    }
  }
  return { voidTile, classify: (tile) => classifyEdgeTile(tile, meta?.[tile]) };
}

/** 크기 변경 세 경로(resizeMap·테두리 드래그·조수 resize_map·밀기)가 같이 쓰는 아래층. */
export function extendMapLower(
  map: Pick<GameMap, "lowerTiles" | "width" | "height" | "tilesetId">,
  tilesets: Project["tilesets"] | undefined,
  width: number,
  height: number,
  originX = 0,
  originY = 0,
): number[] {
  const tileset = tilesets ? readTileset(tilesets, map.tilesetId) : undefined;
  return extendedLowerTiles(map, width, height, groundFeaturePredicate(map, tilesets), originX, originY, edgeFillHints(tileset));
}

/**
 * `source` 의 아래층을 (x - originX, y - originY) 로 옮겨 새 크기 격자에 놓고, 밖으로 나가는 칸을 채운다.
 * `hints` 가 없으면 옛 규칙(가장자리 칸을 그대로 복사, 빈칸·길·호수만 바탕)이다.
 */
export function extendedLowerTiles(
  source: GroundFillSource,
  width: number,
  height: number,
  isFeature: (tile: number) => boolean,
  originX = 0,
  originY = 0,
  hints?: EdgeFillHints,
): number[] {
  const out = new Array<number>(width * height).fill(TILE.EMPTY);
  if (source.width <= 0 || source.height <= 0) return out;
  const base = mapBaseGroundTile(source, isFeature);
  const srcW = source.width;
  const srcH = source.height;
  const classify = hints?.classify;
  const rowEntrance = classify ? sourceRows(source, classify) : undefined;
  const colEntrance = classify ? sourceCols(source, classify) : undefined;
  const exterior = classify ? edgeExteriors(source, classify, isFeature, base, hints?.voidTile) : undefined;
  for (let y = 0; y < height; y += 1) {
    const sy = y - originY;
    const cy = Math.max(0, Math.min(srcH - 1, sy));
    for (let x = 0; x < width; x += 1) {
      const sx = x - originX;
      const cx = Math.max(0, Math.min(srcW - 1, sx));
      const inside = sx >= 0 && sy >= 0 && sx < srcW && sy < srcH;
      const tile = source.lowerTiles[cy * srcW + cx] ?? TILE.EMPTY;
      if (inside) out[y * width + x] = tile;
      else if (!classify || !exterior || !rowEntrance || !colEntrance) out[y * width + x] = tile === TILE.EMPTY || isFeature(tile) ? base : tile;
      else out[y * width + x] = fillOutside(source, classify, isFeature, exterior, rowEntrance, colEntrance, tile, sx, sy, cx, cy, base);
    }
  }
  return out;
}

function sourceRows(source: GroundFillSource, classify: (tile: number) => EdgeTileClass): boolean[][] {
  return Array.from({ length: source.height }, (_, y) => entranceMask(source.width, (x) => classify(source.lowerTiles[y * source.width + x] ?? TILE.EMPTY) === "floor"));
}

function sourceCols(source: GroundFillSource, classify: (tile: number) => EdgeTileClass): boolean[][] {
  return Array.from({ length: source.width }, (_, x) => entranceMask(source.height, (y) => classify(source.lowerTiles[y * source.width + x] ?? TILE.EMPTY) === "floor"));
}

/** 변 전체를 차지하지 않는 짧은 바닥 연속은 출입구다. */
function entranceMask(length: number, isFloorAt: (index: number) => boolean): boolean[] {
  const mask = new Array<boolean>(length).fill(false);
  let i = 0;
  while (i < length) {
    if (!isFloorAt(i)) { i += 1; continue; }
    let j = i;
    while (j < length && isFloorAt(j)) j += 1;
    const run = j - i;
    if (run <= MAX_ENTRANCE_RUN && run < length) {
      for (let k = i; k < j; k += 1) mask[k] = true;
    }
    i = j;
  }
  return mask;
}

type SideExterior = { readonly n: number; readonly s: number; readonly w: number; readonly e: number };

function edgeExteriors(
  source: GroundFillSource,
  classify: (tile: number) => EdgeTileClass,
  isFeature: (tile: number) => boolean,
  base: number,
  voidTile: number | undefined,
): SideExterior {
  const field = mapFieldMode(source, classify, isFeature);
  const fallback = field ?? voidTile ?? base;
  const at = (x: number, y: number) => source.lowerTiles[y * source.width + x] ?? TILE.EMPTY;
  const side = (length: number, tileAt: (i: number) => number, inwardAt: (i: number) => number): number => {
    const counts = new Map<number, number>();
    for (let i = 0; i < length; i += 1) {
      const tile = tileAt(i);
      const kind = classify(tile);
      if (kind === "field" || (kind === "border" && tile === inwardAt(i))) counts.set(tile, (counts.get(tile) ?? 0) + 1);
    }
    let best: number | undefined;
    let bestCount = 0;
    for (const [tile, count] of counts) {
      if (count > bestCount) { best = tile; bestCount = count; }
    }
    return best ?? fallback;
  };
  const { width: w, height: h } = source;
  return {
    n: side(w, (x) => at(x, 0), (x) => at(x, Math.min(h - 1, 1))),
    s: side(w, (x) => at(x, h - 1), (x) => at(x, Math.max(0, h - 2))),
    w: side(h, (y) => at(0, y), (y) => at(Math.min(w - 1, 1), y)),
    e: side(h, (y) => at(w - 1, y), (y) => at(Math.max(0, w - 2), y)),
  };
}

function mapFieldMode(source: GroundFillSource, classify: (tile: number) => EdgeTileClass, isFeature: (tile: number) => boolean): number | undefined {
  const counts = new Map<number, number>();
  for (const tile of source.lowerTiles) {
    if (tile === TILE.EMPTY || isFeature(tile) || classify(tile) !== "field") continue;
    counts.set(tile, (counts.get(tile) ?? 0) + 1);
  }
  let best: number | undefined;
  let bestCount = 0;
  for (const [tile, count] of counts) {
    if (count > bestCount) { best = tile; bestCount = count; }
  }
  return best;
}

function fillOutside(
  source: GroundFillSource,
  classify: (tile: number) => EdgeTileClass,
  isFeature: (tile: number) => boolean,
  exterior: SideExterior,
  rowEntrance: readonly boolean[][],
  colEntrance: readonly boolean[][],
  tile: number,
  sx: number,
  sy: number,
  cx: number,
  cy: number,
  base: number,
): number {
  // 길·호수는 맵 밖으로 끝없이 이어지지 않게 바탕으로 끊는다(테두리 복제와 같은 이유).
  if (tile === TILE.EMPTY || classify(tile) === "empty" || isFeature(tile)) return base;
  const kind = classify(tile);
  if (kind === "border") {
    const inward = inwardTile(source, sx, sy, cx, cy);
    if (tile === inward) return tile;
    return pickExterior(classify, exterior, sx, sy, source, base);
  }
  if (kind === "floor") {
    const vertical = sy < 0 || sy >= source.height;
    const horizontal = sx < 0 || sx >= source.width;
    if ((vertical && rowEntrance[cy]?.[cx]) || (horizontal && colEntrance[cx]?.[cy])) return pickExterior(classify, exterior, sx, sy, source, base);
  }
  return tile;
}

function inwardTile(source: GroundFillSource, sx: number, sy: number, cx: number, cy: number): number {
  let ix = cx;
  let iy = cy;
  if (sy < 0 && cy + 1 < source.height) iy = cy + 1;
  else if (sy >= source.height && cy - 1 >= 0) iy = cy - 1;
  if (sx < 0 && cx + 1 < source.width) ix = cx + 1;
  else if (sx >= source.width && cx - 1 >= 0) ix = cx - 1;
  return source.lowerTiles[iy * source.width + ix] ?? TILE.EMPTY;
}

function pickExterior(
  classify: (tile: number) => EdgeTileClass,
  exterior: SideExterior,
  sx: number,
  sy: number,
  source: GroundFillSource,
  base: number,
): number {
  const options: number[] = [];
  if (sy < 0) options.push(exterior.n);
  if (sy >= source.height) options.push(exterior.s);
  if (sx < 0) options.push(exterior.w);
  if (sx >= source.width) options.push(exterior.e);
  const field = options.find((tile) => classify(tile) === "field");
  return field ?? options[0] ?? base;
}

type CeilingIndex = {
  readonly byTile: ReadonlyMap<number, string>;
  readonly family: ReadonlyMap<string, readonly number[]>;
  readonly ids: ReadonlySet<number>;
};

const ceilingCache = new WeakMap<object, CeilingIndex>();

function ceilingIndex(tileset: Pick<TilesetDef, "tileMeta"> | undefined): CeilingIndex {
  const meta = tileset?.tileMeta;
  if (meta && ceilingCache.has(meta)) return ceilingCache.get(meta)!;
  const byTile = new Map<number, string>();
  const family = new Map<string, number[]>();
  const ids = new Set<number>();
  if (meta) {
    for (let i = 0; i < meta.length; i += 1) {
      const match = CEILING_LABEL.exec(meta[i]?.label ?? "");
      if (!match) continue;
      const bit = Number(match[2]);
      if (!Number.isInteger(bit) || bit < 0 || bit > 31) continue;
      const name = match[1]!;
      let row = family.get(name);
      if (!row) { row = []; family.set(name, row); }
      row[bit] = i;
      byTile.set(i, name);
      ids.add(i);
    }
  }
  const index = { byTile, family, ids };
  if (meta) ceilingCache.set(meta, index);
  return index;
}

function metaAt(tileset: Pick<TilesetDef, "tileMeta"> | undefined, tile: number): TileMeta {
  return tileset?.tileMeta?.[tile];
}

function isInteriorTile(tileset: Pick<TilesetDef, "tileMeta"> | undefined, tile: number | undefined): boolean {
  if (tile === undefined) return false;
  const meta = metaAt(tileset, tile);
  if (!meta || isVoidEdgeMeta(meta)) return false;
  const tags = meta.tags ?? [];
  if (tags.includes("천장")) return false;
  return meta.role === "floor" || tags.includes("바닥") || (meta.role === "wall" && tags.includes("벽"));
}

/**
 * 새로 붙은 칸과 맞닿은 손 도트 천장 테두리를 이웃 비트로 다시 고른다.
 * 대각 모서리 조각(d ≠ 0)은 칩셋 메타에 코너 표가 없어 건드리지 않는다.
 * 바깥이 공허면 맵 밖과 같은 «실내 아님»이라 출입구 몰딩은 그대로다.
 */
export function reshapeBakedCeilingEdge(
  map: { readonly width: number; readonly height: number; lowerTiles: number[] },
  tileset: Pick<TilesetDef, "tileMeta"> | undefined,
  isNew: (x: number, y: number) => boolean,
): number {
  const index = ceilingIndex(tileset);
  if (index.ids.size === 0) return 0;
  const w = map.width;
  const h = map.height;
  const at = (x: number, y: number): number | undefined => (
    x >= 0 && y >= 0 && x < w && y < h ? map.lowerTiles[y * w + x] : undefined
  );
  let changed = 0;
  for (let y = 0; y < h; y += 1) {
    for (let x = 0; x < w; x += 1) {
      const neighbors = [[0, -1], [0, 1], [-1, 0], [1, 0]] as const;
      const touchesNew = isNew(x, y) || neighbors.some(([dx, dy]) => isNew(x + dx, y + dy));
      if (!touchesNew) continue;
      const tile = map.lowerTiles[y * w + x] ?? TILE.EMPTY;
      const found = index.byTile.get(tile);
      if (!found) continue;
      // 새 이웃이 공허·빈칸이면 맵 밖과 같이 «실내 아님»이다. 구워 둔 몰딩을 다시 고르지 않는다.
      if (!isNew(x, y) && neighbors.every(([dx, dy]) => {
        if (!isNew(x + dx, y + dy)) return true;
        const neighbor = at(x + dx, y + dy);
        return neighbor === undefined || (!isInteriorTile(tileset, neighbor) && !index.ids.has(neighbor));
      })) continue;
      const inn = (px: number, py: number) => isInteriorTile(tileset, at(px, py));
      const top = (px: number, py: number) => {
        const neighbor = at(px, py);
        return neighbor !== undefined && index.ids.has(neighbor);
      };
      const nv = y === 0 ? 1 : (inn(x, y - 1) || top(x, y - 1) ? 0 : 1);
      const oS = inn(x, y + 1);
      const oN = inn(x, y - 1);
      const oW = inn(x - 1, y);
      const oE = inn(x + 1, y);
      const diagonal = (!oS && !oW && inn(x - 1, y + 1) ? 1 : 0)
        | (!oS && !oE && inn(x + 1, y + 1) ? 2 : 0)
        | (!oN && !oW && inn(x - 1, y - 1) ? 4 : 0)
        | (!oN && !oE && inn(x + 1, y - 1) ? 8 : 0);
      if (diagonal !== 0) continue;
      const bit = (oS ? 1 : 0) | (oN ? 2 : 0) | (oW ? 4 : 0) | (oE ? 8 : 0) | (16 * nv);
      const next = index.family.get(found)?.[bit];
      if (typeof next === "number" && next !== tile) {
        map.lowerTiles[y * w + x] = next;
        changed += 1;
      }
    }
  }
  return changed;
}

/**
 * 넓힌 뒤 가장자리 오토타일을 다시 맞춘다. 손 도트 천장 그룹은 32칸 굽기 표와 다른 16칸 그룹이라
 * 여기서 다시 고르면 몰딩이 바뀌므로 빼고, 위 함수가 그 테두리를 맡는다.
 */
export function refitExtendedMapEdges(
  map: { width: number; height: number; lowerTiles: number[]; upperTiles: number[]; tilesetId: string },
  tilesets: Project["tilesets"] | undefined,
  originX: number,
  originY: number,
  sourceWidth: number,
  sourceHeight: number,
): void {
  const tileset = tilesets ? readTileset(tilesets, map.tilesetId) : undefined;
  const isNew = (x: number, y: number): boolean => {
    const sx = x - originX;
    const sy = y - originY;
    return sx < 0 || sy < 0 || sx >= sourceWidth || sy >= sourceHeight;
  };
  reshapeBakedCeilingEdge(map, tileset, isNew);
  if (!tileset) return;
  const points: { x: number; y: number }[] = [];
  for (let y = 0; y < map.height; y += 1) {
    for (let x = 0; x < map.width; x += 1) if (isNew(x, y)) points.push({ x, y });
  }
  if (points.length === 0) return;
  const ceiling = ceilingIndex(tileset).ids;
  const seam = new Set<number>();
  const stamp = (x: number, y: number) => {
    if (x < 0 || y < 0 || x >= map.width || y >= map.height) return;
    const index = y * map.width + x;
    seam.add(map.lowerTiles[index] ?? TILE.EMPTY);
    seam.add(map.upperTiles[index] ?? TILE.EMPTY);
  };
  for (const point of points) {
    stamp(point.x, point.y);
    stamp(point.x, point.y - 1);
    stamp(point.x, point.y + 1);
    stamp(point.x - 1, point.y);
    stamp(point.x + 1, point.y);
  }
  // 새 칸에 없는 그룹(실내 깔개 등)은 테두리를 다시 고르지 않는다.
  const groups = autotileGroupsForTileset(tileset).filter((group) =>
    !group.memberTileIds.some((id) => ceiling.has(id)) && group.memberTileIds.some((id) => seam.has(id)));
  if (groups.length === 0) return;
  shapeAllAutotileGroupsAround(map, groups, points);
}
