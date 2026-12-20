// project/starPropDepth.ts
// 상층 ★(통행 가능 오버레이) 기물 중 캐릭터 머리 위(고정 상층 컨테이너)로 띄우지 않고 제 줄(y-sort)로 그려야 하는 칸과,
// 여러 줄짜리 가구·기물이 반쪽만 지워져 남은 고아 조각 정리 규칙. 순수 데이터 계층(Phaser·DOM 무관).

import { layerTileAt } from "./mapLayers";
import { topTileInStack } from "./mapOverlayTiles";
import { passageMarkForTile } from "./tilesetPassage";
import type { GameMap, TilesetDef } from "./types";

type MapLayersLike = Pick<GameMap, "width" | "lowerTiles" | "upperTiles"> &
  Partial<Pick<GameMap, "height" | "lowerOverlayTiles" | "upperOverlayTiles">>;

const OVERHEAD_ROLES = new Set(["building", "roof", "wall", "tree", "terrain", "nature"]);
const OVERHEAD_TAG_RE = /^(?:building|건물|단독주택|built|band|roof|roofsign|tree|canopy|foliage|forest|bridge|arch|overhang|cloud)$/iu;
const OVERHEAD_LABEL_RE =
  /건물|단독주택|연립|아파트|빌딩|상가|지붕|옥상|처마|차양|천막|캐노피|아케이드|아치|교량|다리|육교|산문|문루|천장|들보|나무|가로수|수관|숲|소나무|은행나무|벚나무|침엽수|활엽수|가지|구름|안개|연기|전선|가로등|신호등|전주|전봇대|building|house|roof|eave|awning|canopy|arch|bridge|overpass|ceiling|beam|tree|foliage|forest|cloud|streetlight|lamppost/iu;

function mapHeightOf(map: MapLayersLike): number {
  if (typeof map.height === "number" && map.height > 0) return map.height;
  return map.width > 0 ? Math.floor(map.lowerTiles.length / map.width) : 0;
}

const kitLookupCache = new WeakMap<object, { structureKits: unknown; sectionNameByTile: ReadonlyMap<number, string> }>();

function getKitSectionNameByTile(tileset: TilesetDef): ReadonlyMap<number, string> | null {
  const kits = tileset.structureKits;
  if (!kits || kits.length === 0) return null;
  const cached = kitLookupCache.get(tileset);
  if (cached && cached.structureKits === kits) return cached.sectionNameByTile;
  const sectionNameByTile = new Map<number, string>();
  for (const kit of kits) {
    if (kit.kind !== "section") continue;
    const name = (kit.name ?? "").trim();
    if (!name) continue;
    for (const row of kit.rows ?? []) {
      for (const t of row.tiles ?? []) if (t >= 0 && !sectionNameByTile.has(t)) sectionNameByTile.set(t, name);
      for (const t of row.upperTiles ?? []) if (t >= 0 && !sectionNameByTile.has(t)) sectionNameByTile.set(t, name);
    }
  }
  kitLookupCache.set(tileset, { structureKits: kits, sectionNameByTile });
  return sectionNameByTile;
}

/** 나무 수관·건물 지붕/처마·아치·다리·가로등처럼 남쪽 칸 인물의 머리를 실제로 덮어야 하는 오버헤드 ★ 타일인가. */
export function isOverheadCanopyOrBuildingStarTile(tileset: TilesetDef, tile: number): boolean {
  const meta = tileset.tileMeta?.[tile];
  const kitName = getKitSectionNameByTile(tileset)?.get(tile);
  const label = (meta?.label || kitName || "").trim();
  // 메타 이름표·기물 소속이 전혀 없는 레거시(EasyRPG 등) ★ 타일은 기존 RM2K3 수관 규칙을 그대로 유지한다.
  if (!label && !meta) return true;
  if (meta?.role && OVERHEAD_ROLES.has(meta.role)) return true;
  if ((meta?.tags ?? []).some((tag) => OVERHEAD_TAG_RE.test(tag.trim()))) return true;
  return label ? OVERHEAD_LABEL_RE.test(label) : false;
}

/**
 * 막힌 가구(×) 위에 얹은 ★ 기물인가 — 계산대 위 단말, 책상 위 스탠드처럼 같은 칸 2~4층 어딘가에 × 타일이 먼저 깔려 있다.
 * 거리 건물처럼 ★ 그림 위 층에 충돌만 막는 × 덮개(jp_city 851)를 얹은 칸은 제외한다(마왕 편의점 r7).
 */
export function starRestsOnSolidFurniture(
  map: Pick<GameMap, "width" | "lowerTiles" | "upperTiles" | "lowerOverlayTiles" | "upperOverlayTiles">,
  tileset: TilesetDef,
  x: number,
  y: number,
): boolean {
  const index = y * map.width + x;
  let solidBelow = false;
  for (const layer of [2, 3, 4] as const) {
    const tile = layerTileAt(map as GameMap, layer, index);
    if (tile < 0) continue;
    const mark = passageMarkForTile(tileset, tile);
    if (mark === "star" && solidBelow) return true;
    if (mark === "x") solidBelow = true;
  }
  return false;
}

/** 칸 (x,y) 의 하층이 막혔고(×) 바로 아래 칸의 하층은 밟을 수 있는가 — 벽면에 박힌 기물의 맨 아래 줄. */
export function isWallFaceStarCell(map: MapLayersLike, tileset: TilesetDef, x: number, y: number): boolean {
  const height = mapHeightOf(map);
  if (y < 0 || y + 1 >= height) return false;
  const lowerAt = (cy: number): number => {
    const index = cy * map.width + x;
    return topTileInStack(map as GameMap, "lower", index) ?? map.lowerTiles[index] ?? -1;
  };
  const here = lowerAt(y);
  const below = lowerAt(y + 1);
  if (here < 0 || below < 0) return false;
  return passageMarkForTile(tileset, here) === "x" && passageMarkForTile(tileset, below) !== "x";
}

/**
 * 바로 남쪽 칸 (x, y+1) 에 이어지는 상층 본체(× 또는 ★)가 없는 실내·가구 ★ 소품 칸인가.
 * 밑동이 y 줄에서 끝나는 소품(벽걸이 모니터, 선반 소품, 반쪽만 남은 2행 가구 윗칸 등)을 고정 상층(250,000)에 두면
 * 바로 앞(남쪽 y+1) 열린 바닥에 선 32px 캐릭터의 머리 위에 소품이 얹혀 그려진다. 제 줄로 캐릭터와 y 정렬해 남쪽 인물이 앞에 서게 한다.
 */
export function unanchoredStarFurnitureProp(map: MapLayersLike, tileset: TilesetDef, x: number, y: number): boolean {
  const height = mapHeightOf(map);
  if (x < 0 || y < 0 || x >= map.width || y >= height) return false;
  const idx = y * map.width + x;
  const u3 = layerTileAt(map as GameMap, 3, idx);
  const u4 = layerTileAt(map as GameMap, 4, idx);
  const starTiles = [u3, u4].filter((t) => t >= 0 && passageMarkForTile(tileset, t) === "star");
  if (starTiles.length === 0) return false;
  if (starTiles.some((t) => isOverheadCanopyOrBuildingStarTile(tileset, t))) return false;
  if (y + 1 >= height) return true;
  const belowIdx = (y + 1) * map.width + x;
  for (const layer of [3, 4] as const) {
    const bt = layerTileAt(map as GameMap, layer, belowIdx);
    if (bt < 0) continue;
    const mark = passageMarkForTile(tileset, bt);
    if (mark === "x" || mark === "star") return false;
  }
  return true;
}

/** 칸 (x,y) 의 ★ 상층 타일을 고정 상층 컨테이너 대신 제 줄(y-sort)로 내려 그려야 하는가. */
export function starSortsWithRowOnMap(map: MapLayersLike, tileset: TilesetDef, x: number, y: number): boolean {
  return (
    isWallFaceStarCell(map, tileset, x, y)
    || starRestsOnSolidFurniture(map as Pick<GameMap, "width" | "lowerTiles" | "upperTiles" | "lowerOverlayTiles" | "upperOverlayTiles">, tileset, x, y)
    || unanchoredStarFurnitureProp(map, tileset, x, y)
  );
}

// ── 여러 줄 가구·기물의 잘린 반쪽(고아 조각) 정리 ──────────────────────────────

interface MultiRowCoordEntry {
  readonly prefix: string;
  readonly col: number;
  readonly row: number;
  readonly hasAbove: boolean;
  readonly hasBelow: boolean;
  readonly exempt?: boolean;
}

interface ParsedMultiRowTable {
  readonly obligations: ReadonlyMap<number, readonly MultiRowCoordEntry[]>;
  readonly prefixesByTile: ReadonlyMap<number, ReadonlySet<string>>;
}

interface MultiRowCacheRecord {
  readonly tileMeta: unknown;
  readonly structureKits: unknown;
  readonly parsed: ParsedMultiRowTable;
}

const ARCHITECTURAL_MULTIROW_RE =
  /엘리베이터|승강기|에스컬레이터|계단|사다리|출입문|자동문|미닫이문|현관문|문틀|창문|창틀|난간|벽|기둥|셔터|화분|식물|나무|가로수|elevator|lift|escalator|stair|ladder|door|window|railing|pillar|column|shutter|plant|tree/iu;
const multiRowMetaCache = new WeakMap<object, MultiRowCacheRecord>();
const COORD_LABEL_RE = /^(.+?)\s*(?:\((\d+)\s*,\s*(\d+)\)|(\d+)\s*,\s*(\d+))(?:\s*#f\d+)?$/u;

function parseMultiRowTable(tileset: TilesetDef): ParsedMultiRowTable {
  const metaList = tileset.tileMeta;
  const kits = tileset.structureKits;
  if ((!metaList || metaList.length === 0) && (!kits || kits.length === 0)) {
    return { obligations: new Map(), prefixesByTile: new Map() };
  }
  const cached = multiRowMetaCache.get(tileset);
  if (cached && cached.tileMeta === metaList && cached.structureKits === kits) return cached.parsed;

  const obligations = new Map<number, MultiRowCoordEntry[]>();
  const prefixesByTile = new Map<number, Set<string>>();
  const addObligation = (tile: number, entry: MultiRowCoordEntry): void => {
    let pset = prefixesByTile.get(tile);
    if (!pset) {
      pset = new Set();
      prefixesByTile.set(tile, pset);
    }
    pset.add(entry.prefix);
    const list = obligations.get(tile);
    if (list) list.push(entry);
    else obligations.set(tile, [entry]);
  };

  if (metaList && metaList.length > 0) {
    const raw = new Map<number, { prefix: string; col: number; row: number; exempt: boolean }>();
    const coordsByPrefix = new Map<string, Set<string>>();

    for (let tile = 0; tile < metaList.length; tile += 1) {
      const m = metaList[tile];
      if (!m?.label) continue;
      if (m.role === "building" || m.role === "roof" || m.role === "wall" || m.role === "terrain") continue;
      if ((m.tags ?? []).some((t) => OVERHEAD_TAG_RE.test(t.trim()))) continue;
      const hit = COORD_LABEL_RE.exec(m.label.trim());
      if (!hit) continue;
      const prefix = hit[1]!.trim();
      if (!prefix || OVERHEAD_LABEL_RE.test(prefix)) continue;
      const exempt = ARCHITECTURAL_MULTIROW_RE.test(prefix);
      const col = Number(hit[2] ?? hit[4]);
      const row = Number(hit[3] ?? hit[5]);
      if (!Number.isInteger(col) || !Number.isInteger(row)) continue;
      raw.set(tile, { prefix, col, row, exempt });
      let set = coordsByPrefix.get(prefix);
      if (!set) {
        set = new Set();
        coordsByPrefix.set(prefix, set);
      }
      set.add(`${col},${row}`);
    }

    for (const [tile, info] of raw) {
      const set = coordsByPrefix.get(info.prefix)!;
      const hasAbove = set.has(`${info.col},${info.row - 1}`);
      const hasBelow = set.has(`${info.col},${info.row + 1}`);
      if (hasAbove || hasBelow) {
        addObligation(tile, { ...info, hasAbove, hasBelow });
      }
    }
  }

  if (kits && kits.length > 0) {
    for (const kit of kits) {
      if (kit.kind !== "section") continue;
      const name = (kit.name ?? "").trim();
      if (!name || OVERHEAD_LABEL_RE.test(name)) continue;
      const rows = kit.rows ?? [];
      const prefix = `kit:${kit.id || name}`;
      if (rows.length <= 1) {
        for (const r of rows) {
          for (const t of r.upperTiles ?? []) {
            if (t >= 0) addObligation(t, { prefix, col: 0, row: 0, hasAbove: false, hasBelow: false, exempt: true });
          }
        }
        continue;
      }
      const exempt = ARCHITECTURAL_MULTIROW_RE.test(name);
      for (let r = 0; r < rows.length; r += 1) {
        const upperRow = rows[r]?.upperTiles ?? [];
        for (let c = 0; c < upperRow.length; c += 1) {
          const tile = upperRow[c] ?? -1;
          if (tile < 0) continue;
          const aboveTile = r > 0 ? (rows[r - 1]?.upperTiles?.[c] ?? -1) : -1;
          const belowTile = r + 1 < rows.length ? (rows[r + 1]?.upperTiles?.[c] ?? -1) : -1;
          const hasAbove = aboveTile >= 0;
          const hasBelow = belowTile >= 0;
          if (hasAbove || hasBelow) {
            addObligation(tile, { prefix, col: c, row: r, hasAbove, hasBelow, exempt });
          } else {
            addObligation(tile, { prefix, col: c, row: r, hasAbove: false, hasBelow: false, exempt: true });
          }
        }
      }
    }
  }

  const parsed: ParsedMultiRowTable = { obligations, prefixesByTile };
  multiRowMetaCache.set(tileset, { tileMeta: metaList, structureKits: kits, parsed });
  return parsed;
}

/**
 * 2행 이상인 가구·기물(`보안 게이트 0,0`+`0,1`, `사무 의자 0,0`+`0,1` 등)에서 한 줄만 덮어쓰거나 지워
 * 위쪽 또는 아래쪽 짝 칸의 상층이 완전히 비어 버린 고아 반쪽 타일을 정리한다.
 * 여러 기물이 같은 타일 ID 를 공유할 때는 어느 한 기물 관계라도 온전하거나 면제(건축/1행) 기물이면 보존한다.
 */
export function pruneSeveredMultiRowUpperTiles(tileset: TilesetDef | undefined, map: GameMap): number {
  if (!tileset) return 0;
  const { obligations, prefixesByTile } = parseMultiRowTable(tileset);
  if (obligations.size === 0) return 0;
  const w = map.width;
  const h = map.height;
  const isBlockedLowerAt = (x: number, y: number): boolean => {
    const i = y * w + x;
    const base = map.lowerTiles[i] ?? -1;
    const over = map.lowerOverlayTiles?.[i] ?? -1;
    return (base >= 0 && passageMarkForTile(tileset, base) === "x")
      || (over >= 0 && passageMarkForTile(tileset, over) === "x");
  };
  const hasSamePrefixNeighbor = (x: number, y: number, prefix: string): boolean => {
    if (x < 0 || y < 0 || x >= w || y >= h) return false;
    const i = y * w + x;
    for (const arr of [map.upperTiles, map.upperOverlayTiles]) {
      const t = arr?.[i] ?? -1;
      if (t >= 0 && prefixesByTile.get(t)?.has(prefix)) return true;
    }
    return false;
  };
  let removed = 0;
  for (let y = 0; y < h; y += 1) {
    for (let x = 0; x < w; x += 1) {
      // 벽면(하층 ×)에 부착된 다행 기물은 바닥 위에 잘려 남은 가구가 아니므로 건드리지 않는다.
      if (isBlockedLowerAt(x, y)) continue;
      const i = y * w + x;
      for (const arr of [map.upperTiles, map.upperOverlayTiles]) {
        if (!arr) continue;
        const tile = arr[i] ?? -1;
        if (tile < 0) continue;
        const entries = obligations.get(tile);
        if (!entries || entries.length === 0) continue;
        const anyValid = entries.some((entry) => {
          if (entry.exempt) return true;
          const okBelow = !entry.hasBelow || hasSamePrefixNeighbor(x, y + 1, entry.prefix);
          const okAbove = !entry.hasAbove || hasSamePrefixNeighbor(x, y - 1, entry.prefix);
          return okBelow && okAbove;
        });
        if (!anyValid) {
          arr[i] = -1;
          removed += 1;
        }
      }
    }
  }
  return removed;
}
