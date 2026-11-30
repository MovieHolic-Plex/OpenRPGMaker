import { editorState } from "@/editor/editorState";
import type { GameMap, MapId, TileGroupMetadata, TilesetDef } from "@/project/types";
import { describeChipsetTile } from "@/project/defaults/chipsetMapping";

export type UsedTileLocation = {
  readonly layer: "lower" | "upper";
  readonly x: number;
  readonly y: number;
};

type UsedLocationInput = {
  readonly map: GameMap;
  readonly tile: number;
  readonly limit: number;
};

type SimilarTilesInput = {
  readonly tileset: TilesetDef;
  readonly tile: number;
  readonly limit: number;
};

type SelectUsedLocationInput = UsedTileLocation & {
  readonly mapId: MapId;
};

const FAVORITE_LIMIT = 12;
const favoriteTiles: number[] = [];
/** 즐겨찾기·최근 타일이 바뀔 때 왓쪽 활동 막대의 「즐겨찾기」 패널이 다시 그린다. */
export const TILE_SHORTCUTS_CHANGED_EVENT = "oprn:tile-shortcuts-changed";
/** 팔레트 최근·즐겨찾기. 타일셋이 바뀌어도 번호만 남기고, 그리는 쪽에서 범위를 자른다. */
export const TILE_SHORTCUTS_STORAGE_KEY = "oprn:tile-shortcuts:v1";
function notifyTileShortcutsChanged(): void {
  if (typeof window !== "undefined" && typeof window.dispatchEvent === "function") window.dispatchEvent(new Event(TILE_SHORTCUTS_CHANGED_EVENT));
}

function persistTileShortcuts(): void {
  try {
    localStorage.setItem(TILE_SHORTCUTS_STORAGE_KEY, JSON.stringify({ recent: recentTiles, favorites: favoriteTiles }));
  } catch {
    // 저장소를 못 쓰는 환경(일부 테스트·사생활 모드)에서는 이번 세션 메모리만 쓴다.
  }
}

function readStoredNumbers(value: unknown, limit: number): number[] {
  if (!Array.isArray(value)) return [];
  const out: number[] = [];
  for (const item of value) {
    if (typeof item !== "number" || !Number.isInteger(item) || item < 0) continue;
    if (out.includes(item)) continue;
    out.push(item);
    if (out.length >= limit) break;
  }
  return out;
}

/** 저장본으로 최근·즐겨찾기를 다시 채운다. 팔레트가 열릴 때와 테스트에서 부른다. */
export function reloadTileShortcutsFromStorage(): void {
  recentTiles.length = 0;
  favoriteTiles.length = 0;
  try {
    const raw = localStorage.getItem(TILE_SHORTCUTS_STORAGE_KEY);
    if (!raw) return;
    const parsed = JSON.parse(raw) as { recent?: unknown; favorites?: unknown };
    recentTiles.push(...readStoredNumbers(parsed.recent, RECENT_LIMIT));
    favoriteTiles.push(...readStoredNumbers(parsed.favorites, FAVORITE_LIMIT));
  } catch {
    recentTiles.length = 0;
    favoriteTiles.length = 0;
  }
}

export function toggleFavoriteTile(tile: number): void {
  const existingIndex = favoriteTiles.indexOf(tile);
  if (existingIndex >= 0) favoriteTiles.splice(existingIndex, 1);
  else {
    favoriteTiles.unshift(tile);
    if (favoriteTiles.length > FAVORITE_LIMIT) favoriteTiles.length = FAVORITE_LIMIT;
  }
  persistTileShortcuts();
  notifyTileShortcutsChanged();
}

export function favoriteTilesSnapshot(): readonly number[] {
  return [...favoriteTiles];
}

const RECENT_LIMIT = 18;
const recentTiles: number[] = [];

/** 팔레트에서 고른 타일을 맨 앞에 둔다(중복은 앞으로). 팔레트 「최근」 분류와 즐겨찾기 패널이 같은 목록을 본다. */
export function recordRecentTile(tile: number): void {
  const existingIndex = recentTiles.indexOf(tile);
  if (existingIndex === 0) return;
  if (existingIndex > 0) recentTiles.splice(existingIndex, 1);
  recentTiles.unshift(tile);
  if (recentTiles.length > RECENT_LIMIT) recentTiles.length = RECENT_LIMIT;
  persistTileShortcuts();
  notifyTileShortcutsChanged();
}

/** 살아 있는 배열이다 — 팔레트 필터가 매 렌더 복사하지 않고 읽는다. 쓰기는 recordRecentTile 로만. */
export function recentTilesView(): readonly number[] {
  return recentTiles;
}

export function clearFavoriteTilesForTest(): void {
  favoriteTiles.length = 0;
  recentTiles.length = 0;
  try {
    localStorage.removeItem(TILE_SHORTCUTS_STORAGE_KEY);
  } catch {
    // 저장소가 없으면 메모리만 비운다.
  }
}

reloadTileShortcutsFromStorage();

export function isFavoriteTile(tile: number): boolean {
  return favoriteTiles.includes(tile);
}

export function usedLocationsForTile(input: UsedLocationInput): readonly UsedTileLocation[] {
  const locations: UsedTileLocation[] = [];
  for (let index = 0; index < input.map.width * input.map.height; index += 1) {
    appendLayerLocation(locations, input, index, "lower");
    if (locations.length >= input.limit) return locations;
    appendLayerLocation(locations, input, index, "upper");
    if (locations.length >= input.limit) return locations;
  }
  return locations;
}

export function selectUsedLocation(input: SelectUsedLocationInput): void {
  editorState.set({
    layer: input.layer,
    selection: { mapId: input.mapId, x: input.x, y: input.y, width: 1, height: 1 },
  });
}

// 같은 타일셋 객체·같은 칸이면 답이 같다. 팔레트 보조 패널은 스토어가 바뀔 때마다(조수 체크포인트 적용마다) 다시 그려져
// 버들항 27,648칸을 매번 다 훑었다(2026-10-03 프로필: 마을 적용 한 번에 tileVocabulary 점수 계산 ~1.5s). 타일셋이 바뀌면 객체가 바뀐다.
const similarCache = new WeakMap<TilesetDef, Map<string, readonly number[]>>();

type TileSimilarityContext = {
  readonly groupIds: readonly string[];
  readonly repeatRole: string;
  readonly tags: readonly string[];
  readonly usage: string;
  readonly isAuto: boolean;
  readonly isRoadSideEdge: boolean;
};

type SimilarityContextBucket = {
  readonly ctx: TileSimilarityContext;
  readonly tiles: number[];
};

type TilesetSimilarityIndex = {
  readonly contexts: readonly TileSimilarityContext[];
  readonly buckets: readonly SimilarityContextBucket[];
};

const similarityIndexCache = new WeakMap<TilesetDef, TilesetSimilarityIndex>();
const meaningTokenCache = new Map<string, readonly string[]>();
const MEANING_TOKEN_CACHE_LIMIT = 32768;

function parseMeaningTokens(value: string): readonly string[] {
  const cached = meaningTokenCache.get(value);
  if (cached !== undefined) return cached;
  const set = new Set<string>();
  const normalized = value.toLowerCase();
  for (const token of normalized.split(/[^a-z0-9가-힣]+/u)) {
    if (token) set.add(token);
  }
  if (normalized.includes("road")) set.add("road");
  if (normalized.includes("dirt")) set.add("dirt");
  if (normalized.includes("sand")) set.add("sand");
  if (normalized.includes("desert")) set.add("desert");
  if (normalized.includes("auto")) set.add("autotile");
  if (normalized.includes("edge")) set.add("edge");
  if (normalized.includes("corner")) set.add("corner");
  if (normalized.includes("흙길")) {
    set.add("road");
    set.add("dirt");
  }
  if (normalized.includes("모래") || normalized.includes("사막")) set.add("sand");
  const list = [...set];
  if (meaningTokenCache.size >= MEANING_TOKEN_CACHE_LIMIT) meaningTokenCache.clear();
  meaningTokenCache.set(value, list);
  return list;
}

function buildTilesetSimilarityIndex(tileset: TilesetDef): TilesetSimilarityIndex {
  const cached = similarityIndexCache.get(tileset);
  if (cached) return cached;
  const groupsByTile = new Map<number, TileGroupMetadata[]>();
  const groupTokens = new Map<TileGroupMetadata, readonly string[]>();
  for (const group of tileset.tileGroups ?? []) {
    const tokens = new Set<string>();
    addMeaning(tokens, group.id);
    addMeaning(tokens, group.name);
    addMeaning(tokens, group.role);
    addMeaning(tokens, group.defaultLayer);
    addMeaning(tokens, group.description);
    addMeaning(tokens, group.placementRules);
    addMeaning(tokens, group.patternGrammar?.kind);
    groupTokens.set(group, [...tokens]);
    for (const id of group.tileIds) {
      const list = groupsByTile.get(id);
      if (list) list.push(group);
      else groupsByTile.set(id, [group]);
    }
  }
  const count = tileset.count;
  const contexts = new Array<TileSimilarityContext>(count);
  const metaList = tileset.tileMeta;
  const ungroupedMetaContextCache = new Map<string, TileSimilarityContext>();
  const groupedMetaContextCache = new Map<string, TileSimilarityContext>();
  const bucketByContext = new Map<TileSimilarityContext, SimilarityContextBucket>();
  const buckets: SimilarityContextBucket[] = [];
  const registerBucket = (ctx: TileSimilarityContext, tile: number): void => {
    let bucket = bucketByContext.get(ctx);
    if (!bucket) {
      bucket = { ctx, tiles: [] };
      bucketByContext.set(ctx, bucket);
      buckets.push(bucket);
    }
    bucket.tiles.push(tile);
  };
  let sharedDefaultContext: TileSimilarityContext | null = null;
  for (let tile = 0; tile < count; tile += 1) {
    const groups = groupsByTile.get(tile);
    const meta = metaList?.[tile];
    let ctx: TileSimilarityContext;
    if (meta && (!groups || groups.length === 0)) {
      const cacheKey = `${meta.label ?? ""}\u0001${meta.description ?? ""}\u0001${meta.role ?? ""}\u0001${meta.repeatability ?? ""}\u0001${meta.defaultLayer ?? ""}`;
      const hit = ungroupedMetaContextCache.get(cacheKey);
      if (hit) {
        ctx = hit;
      } else {
        const tags = new Set<string>();
        addMeaning(tags, meta.label);
        addMeaning(tags, meta.description);
        addMeaning(tags, meta.role);
        addMeaning(tags, meta.repeatability);
        addMeaning(tags, meta.defaultLayer);
        ctx = {
          groupIds: [],
          repeatRole: meta.repeatability ?? "single",
          tags: [...tags],
          usage: meta.role ?? "unknown",
          isAuto: isAutoFamily(tags),
          isRoadSideEdge: tags.has("edge") && !tags.has("corner"),
        };
        ungroupedMetaContextCache.set(cacheKey, ctx);
      }
    } else if (meta || (groups && groups.length > 0)) {
      const metaKey = meta
        ? `${meta.label ?? ""}\u0001${meta.description ?? ""}\u0001${meta.role ?? ""}\u0001${meta.repeatability ?? ""}\u0001${meta.defaultLayer ?? ""}`
        : "";
      const groupKey = groups ? groups.map((group) => group.id).join("\u0003") : "";
      const cacheKey = `${metaKey}\u0002${groupKey}`;
      const hit = groupedMetaContextCache.get(cacheKey);
      if (hit) {
        ctx = hit;
      } else {
        const tags = new Set<string>();
        if (meta) {
          addMeaning(tags, meta.label);
          addMeaning(tags, meta.description);
          addMeaning(tags, meta.role);
          addMeaning(tags, meta.repeatability);
          addMeaning(tags, meta.defaultLayer);
        }
        if (groups) {
          for (const group of groups) {
            for (const token of groupTokens.get(group) ?? []) tags.add(token);
          }
        }
        ctx = {
          groupIds: groups ? groups.map((group) => group.id) : [],
          repeatRole: meta?.repeatability ?? groups?.[0]?.patternGrammar?.repeat ?? "single",
          tags: [...tags],
          usage: groups?.[0]?.role ?? meta?.role ?? "unknown",
          isAuto: isAutoFamily(tags),
          isRoadSideEdge: tags.has("edge") && !tags.has("corner"),
        };
        groupedMetaContextCache.set(cacheKey, ctx);
      }
    } else if (tile >= 480 && sharedDefaultContext !== null) {
      ctx = sharedDefaultContext;
    } else {
      const descriptor = describeChipsetTile(tile);
      let isAuto = false;
      let hasEdge = false;
      let hasCorner = false;
      for (const tag of descriptor.tags) {
        if (tag === "road" || tag === "dirt" || tag === "autotile") isAuto = true;
        if (tag === "edge") hasEdge = true;
        else if (tag === "corner") hasCorner = true;
      }
      ctx = {
        groupIds: [],
        repeatRole: descriptor.repeatRole,
        tags: descriptor.tags,
        usage: descriptor.usage,
        isAuto,
        isRoadSideEdge: hasEdge && !hasCorner,
      };
      if (tile >= 480) sharedDefaultContext = ctx;
    }
    contexts[tile] = ctx;
    registerBucket(ctx, tile);
  }
  const index: TilesetSimilarityIndex = { contexts, buckets };
  similarityIndexCache.set(tileset, index);
  return index;
}

function lowerBound(sorted: readonly number[], target: number): number {
  let lo = 0;
  let hi = sorted.length;
  while (lo < hi) {
    const mid = (lo + hi) >>> 1;
    if (sorted[mid]! < target) lo = mid + 1;
    else hi = mid;
  }
  return lo;
}

export function similarTilesForTile(input: SimilarTilesInput): readonly number[] {
  let cache = similarCache.get(input.tileset);
  if (!cache) { cache = new Map(); similarCache.set(input.tileset, cache); }
  const key = `${input.tile}:${input.limit}`;
  const hit = cache.get(key);
  if (hit) return hit;
  const result = computeSimilarTiles(input);
  cache.set(key, result);
  return result;
}

function computeSimilarTiles(input: SimilarTilesInput): readonly number[] {
  const limit = Math.max(0, input.limit);
  if (limit === 0 || input.tileset.count <= 1) return [];
  const { contexts, buckets } = buildTilesetSimilarityIndex(input.tileset);
  const current = contexts[input.tile];
  if (!current) return [];
  const currentTags = new Set(current.tags);
  const currentGroupIds = current.groupIds.length > 0 ? new Set(current.groupIds) : null;
  const currentIsAuto = current.isAuto;
  const currentHasRoad = currentTags.has("road");
  const currentTile = input.tile;

  // 고유 컨텍스트 버킷마다 점수를 한 번만 계산하고 정렬된 타일 배열에서 currentTile 주변만 뽑는다.
  const topTiles: number[] = [];
  const topScores: number[] = [];
  const topDists: number[] = [];

  const considerTile = (tile: number, score: number): void => {
    const dist = Math.abs(tile - currentTile);
    const len = topScores.length;
    if (len === limit) {
      const last = len - 1;
      const lastScore = topScores[last]!;
      const lastDist = topDists[last]!;
      if (score < lastScore || (score === lastScore && (dist > lastDist || (dist === lastDist && tile >= topTiles[last]!)))) return;
    }
    let pos = len < limit ? len : len - 1;
    while (pos > 0) {
      const prevScore = topScores[pos - 1]!;
      const prevDist = topDists[pos - 1]!;
      if (score < prevScore || (score === prevScore && (dist > prevDist || (dist === prevDist && tile >= topTiles[pos - 1]!)))) break;
      topScores[pos] = prevScore;
      topDists[pos] = prevDist;
      topTiles[pos] = topTiles[pos - 1]!;
      pos -= 1;
    }
    topScores[pos] = score;
    topDists[pos] = dist;
    topTiles[pos] = tile;
  };

  for (let b = 0; b < buckets.length; b += 1) {
    const bucket = buckets[b]!;
    const candidate = bucket.ctx;
    let score = 0;
    if (candidate.usage === current.usage) score += 2;
    if (candidate.repeatRole === current.repeatRole) score += 1;
    if (currentIsAuto && candidate.isAuto) score += 8;
    if (currentHasRoad && candidate.isRoadSideEdge) score += 2;
    const cTags = candidate.tags;
    for (let i = 0; i < cTags.length; i += 1) {
      if (currentTags.has(cTags[i]!)) score += 3;
    }
    if (currentGroupIds !== null && candidate.groupIds.length > 0) {
      for (let i = 0; i < candidate.groupIds.length; i += 1) {
        if (currentGroupIds.has(candidate.groupIds[i]!)) score += 10;
      }
    }
    if (score <= 0) continue;
    const len = topScores.length;
    if (len === limit && score < topScores[len - 1]!) continue;

    // bucket.tiles 는 오름차순이다 — currentTile 을 기준으로 좌/우 최대 limit 개만 병합해 본다.
    const tiles = bucket.tiles;
    const pivot = lowerBound(tiles, currentTile);
    let left = pivot - 1;
    let right = pivot < tiles.length && tiles[pivot] === currentTile ? pivot + 1 : pivot;
    let picked = 0;
    while (picked < limit && (left >= 0 || right < tiles.length)) {
      const leftTile = left >= 0 ? tiles[left]! : -1;
      const rightTile = right < tiles.length ? tiles[right]! : -1;
      let chosen: number;
      if (leftTile < 0) {
        chosen = rightTile;
        right += 1;
      } else if (rightTile < 0) {
        chosen = leftTile;
        left -= 1;
      } else {
        const leftDist = currentTile - leftTile;
        const rightDist = rightTile - currentTile;
        // 동일 거리에서는 타일 번호가 작은 쪽(leftTile)이 기존 오름차순 스캔과 같은 승자다.
        if (leftDist <= rightDist) {
          chosen = leftTile;
          left -= 1;
        } else {
          chosen = rightTile;
          right += 1;
        }
      }
      if (topScores.length === limit) {
        const last = limit - 1;
        const dist = Math.abs(chosen - currentTile);
        if (score === topScores[last]! && (dist > topDists[last]! || (dist === topDists[last]! && chosen >= topTiles[last]!))) {
          break;
        }
      }
      considerTile(chosen, score);
      picked += 1;
    }
  }
  return topTiles;
}

function addMeaning(target: Set<string>, value: string | undefined): void {
  if (!value) return;
  for (const token of parseMeaningTokens(value)) target.add(token);
}

function isAutoFamily(tags: ReadonlySet<string>): boolean {
  return tags.has("road") || tags.has("dirt") || tags.has("autotile");
}

type AutoConnectIndex = {
  readonly autoIds: ReadonlySet<number>;
  readonly groupsByTile: ReadonlyMap<number, readonly TileGroupMetadata[]>;
  readonly results: Map<number, boolean>;
};

const autoConnectIndexCache = new WeakMap<TilesetDef, AutoConnectIndex>();

function getAutoConnectIndex(tileset: TilesetDef): AutoConnectIndex {
  const cached = autoConnectIndexCache.get(tileset);
  if (cached) return cached;
  const autoIds = new Set<number>();
  for (const group of tileset.autotileGroups ?? []) {
    for (const id of group.memberTileIds) autoIds.add(id);
    if (group.connectTileIds) {
      for (const id of group.connectTileIds) autoIds.add(id);
    }
  }
  const groupsByTile = new Map<number, TileGroupMetadata[]>();
  for (const group of tileset.tileGroups ?? []) {
    for (const id of group.tileIds) {
      const list = groupsByTile.get(id);
      if (list) list.push(group);
      else groupsByTile.set(id, [group]);
    }
  }
  const index: AutoConnectIndex = { autoIds, groupsByTile, results: new Map() };
  autoConnectIndexCache.set(tileset, index);
  return index;
}

/** 이 타일이 자동 연결(오토타일) 대상인가 — 연결 모드 힌트("Auto"/"Manual" 안내)에 쓰인다.
 * 옛 tileStampBrushes.ts(제거됨)에 있던 판정 로직을 그대로 옮겼다 — 스탬프 기능과는
 * 무관하게 "이 타일이 이웃과 성형되는 오토타일인가"만 본다. */
export function isAutoConnectCandidate(tile: number, tileset?: TilesetDef): boolean {
  if (tileset) {
    const index = getAutoConnectIndex(tileset);
    const hit = index.results.get(tile);
    if (hit !== undefined) return hit;
    if (index.autoIds.has(tile)) {
      index.results.set(tile, true);
      return true;
    }
    const meaning = tileAutoConnectMeaning(tile, tileset, index.groupsByTile.get(tile));
    const result = (
      meaning.has("autotile")
      || meaning.has("road")
      || meaning.has("dirt")
      || meaning.has("wall")
      || meaning.has("floor")
      || meaning.has("sand")
    );
    index.results.set(tile, result);
    return result;
  }
  const meaning = tileAutoConnectMeaning(tile, undefined, undefined);
  return (
    meaning.has("autotile")
    || meaning.has("road")
    || meaning.has("dirt")
    || meaning.has("wall")
    || meaning.has("floor")
    || meaning.has("sand")
  );
}

function tileAutoConnectMeaning(
  tile: number,
  tileset: TilesetDef | undefined,
  groups: readonly TileGroupMetadata[] | undefined,
): ReadonlySet<string> {
  const words = new Set<string>();
  const meta = tileset?.tileMeta?.[tile];
  addMeaning(words, meta?.label);
  addMeaning(words, meta?.description);
  addMeaning(words, meta?.role);
  addMeaning(words, meta?.repeatability);
  if (meta?.repeatability === "auto") words.add("autotile");

  for (const group of groups ?? []) {
    addMeaning(words, group.id);
    addMeaning(words, group.name);
    addMeaning(words, group.role);
    addMeaning(words, group.description);
    addMeaning(words, group.placementRules);
    addMeaning(words, group.patternGrammar?.kind);
    if (group.patternGrammar?.kind === "autotile_3x3") words.add("autotile");
  }

  if (words.size === 0) {
    const descriptor = describeChipsetTile(tile);
    descriptor.tags.forEach((tag) => words.add(tag));
    addMeaning(words, descriptor.key);
    addMeaning(words, descriptor.label);
    addMeaning(words, descriptor.description);
    addMeaning(words, descriptor.aiLabel);
  }
  return words;
}

function appendLayerLocation(
  locations: UsedTileLocation[],
  input: UsedLocationInput,
  index: number,
  layer: "lower" | "upper"
): void {
  const tiles = layer === "lower" ? input.map.lowerTiles : input.map.upperTiles;
  if (tiles[index] !== input.tile) return;
  locations.push({
    layer,
    x: index % input.map.width,
    y: Math.floor(index / input.map.width),
  });
}
