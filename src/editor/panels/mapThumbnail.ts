// 맵 트리 행 썸네일 — 실제 맵 타일을 작게 렌더한다.
//
// projectPickerCover.ts 와 같은 계약: 재료(타일셋 이미지)를 못 구하면 맵 그림인 척하지
// 않고 맵 id 해시로 만든 대체 무늬를 남긴다. 캐시 키는 맵 내용 시그니처라서 타일을
// 고치면 자동으로 다시 렌더된다. 캐시는 렌더된 캔버스를 그대로 들고 있는다 — data URL
// 로 두면 재렌더마다 이미지 디코드를 기다려야 해서 행이 한 번 비어 보인다.
import { drawMapTileLayers, loadTilesetImage } from "@/editor/mapTileDraw";
import { drawMapTileLayer } from "@/editor/mapTileDrawCore";
import { isMapGestureActive, waitForMapGestureIdle } from "@/editor/mapGestureState";
import { isAiBackgroundActivityActive, onAiBackgroundActivityIdle } from "@/project/projectCommitLog";
import { store } from "@/project/store";
import type { GameMap, MapId, Project, TilesetDef } from "@/project/types";
import { el } from "@/util/dom";
import { yieldToIdleSlice, yieldToTask } from "@/util/yieldToTask";

export const MAP_THUMB_WIDTH = 40;
export const MAP_THUMB_HEIGHT = 30;

/** 캔버스 백킹 배율 — 40×30 CSS 픽셀을 고밀도 화면에서도 또렷하게 유지한다. */
const BACKING_SCALE = 2;

/**
 * 썸네일 한 장의 주문. 행 썸네일(40×30)이 유일한 크기였는데 맵 상세 칸이 큰 미리보기를
 * 필요로 한다 — 같은 캔버스를 CSS 로 늘리면 80×60 백킹을 확대해 뭉개진다.
 *
 * `testId` 를 따로 받는 이유: 재렌더 완료 시 `liveCanvasesFor` 가 testid 로 살아 있는
 * 캔버스를 찾아 blit 한다. 큰 미리보기가 행과 같은 testid 를 쓰면 서로의 스테이지를
 * 자기 크기에 맞춰 덮어써 한쪽이 늘 흐려진다.
 */
export type MapThumbnailOptions = {
  readonly width?: number;
  readonly height?: number;
  readonly className?: string;
  readonly testId?: string;
  /**
   * 렌더가 끝날 때까지 대체 무늬 대신 보여 줄 이전 그림. 같은 맵을 고친 뒤 다시 그릴 때
   * 편집마다 해시 무늬가 번쩍이지 않게 한다(플로팅 미니맵).
   */
  readonly seedFrom?: HTMLCanvasElement | null;
};
/** 한 번에 그리는 썸네일 수 상한 — 맵 30개짜리 프로젝트가 한꺼번에 큰 캔버스를 잡지 않게 한다. */
const MAX_PARALLEL = 3;
/** 중간 렌더 긴 변 상한 — 100×100 맵을 원본 배율로 그리면 1600px 캔버스가 된다. */
const STAGE_MAX_EDGE = 512;
/**
 * 캐시 예산(백킹 화소 수). 예전엔 항목 120개를 넣은 순서대로 버렸다 — 맵이 120개를 넘는 프로젝트는 맵을 옮길
 * 때마다 방금 버린 썸네일을 타일 단위로 다시 그렸다(2026-11-08 실측, 180맵: 전환마다 60장 재렌더, 전환 p50 2.1s).
 * 행 썸네일 한 장은 80×60 = 4,800화소라 이 예산은 행 썸네일 약 830장(약 16MB)이다.
 */
const CACHE_PIXEL_BUDGET = 4_000_000;
/** Shared intermediate stage cache (content-only, independent of target thumbnail size). */
const STAGE_CACHE_MAX = 16;
/** Max rows per slice check so large-map thumbnail rasterization never produces Long Tasks. */
const STAGE_ROW_CHUNK = 8;
/** Max main-thread budget per slice (ms) before yielding to user input / browser frames. */
const STAGE_SLICE_BUDGET_MS = 4;

const renderedCache = new Map<string, HTMLCanvasElement>();
const stageCache = new Map<string, HTMLCanvasElement>();
const renderedMapIds = new Set<MapId>();
const inFlightStages = new Map<string, Promise<HTMLCanvasElement | null>>();
const stickyInFlightStages = new Set<string>();
const mapContentHashes = new WeakMap<GameMap, number>();
const pendingTestIdsByKey = new Map<string, Set<string>>();
const pendingTimersByKey = new Map<string, number>();
const pendingStartsByKey = new Map<string, () => void>();
const pendingKeyByTestId = new Map<string, string>();
const UPDATE_COALESCE_MS = 220;
/** Longer trailing coalesce while AI background runs are actively emitting checkpoints. */
const AI_UPDATE_COALESCE_MS = 900;
let aiIdleFlushArmed = false;
let active = 0;
const waiting: (() => void)[] = [];

function armAiIdleThumbnailFlush(): void {
  if (aiIdleFlushArmed) return;
  aiIdleFlushArmed = true;
  onAiBackgroundActivityIdle(() => {
    aiIdleFlushArmed = false;
    if (pendingStartsByKey.size === 0) return;
    for (const [key, start] of [...pendingStartsByKey]) {
      const timer = pendingTimersByKey.get(key);
      if (timer !== undefined && typeof window !== "undefined") {
        window.clearTimeout(timer);
        pendingTimersByKey.delete(key);
      }
      pendingStartsByKey.delete(key);
      start();
    }
  });
}

export function createMapThumbnail(mapId: MapId, options: MapThumbnailOptions = {}): HTMLElement {
  const width = Math.max(1, Math.round(options.width ?? MAP_THUMB_WIDTH));
  const height = Math.max(1, Math.round(options.height ?? MAP_THUMB_HEIGHT));
  const testId = options.testId ?? `map-thumb-${mapId}`;
  const canvas = el("canvas", {
    class: options.className ?? "map-tree-thumb",
    attrs: {
      "aria-hidden": "true",
      height: String(height * BACKING_SCALE),
      width: String(width * BACKING_SCALE),
    },
    dataset: { testid: testId, thumbState: "pending" },
  }) as HTMLCanvasElement;

  const project = store.getCurrent();
  const map = project.maps[mapId];
  if (!map) {
    paintFallback(canvas, mapId);
    return canvas;
  }

  const key = thumbnailKey(mapId, map, width, height, project.tilesets[map.tilesetId]);
  // 렌더 완료 시 이 키의 캔버스에만 그린다 — 같은 testid 를 쓰는 다른 맵·옛 내용 캔버스를 덮지 않게.
  canvas.dataset.thumbKey = key;
  const cached = renderedCache.get(key);
  if (cached) {
    releasePendingTestId(testId, key);
    // 최근 쓴 것을 뒤로 보낸다(LRU) — 화면에 보이는 썸네일이 먼저 버려지지 않게.
    renderedCache.delete(key);
    renderedCache.set(key, cached);
    blit(canvas, cached, "map");
    return canvas;
  }

  if (options.seedFrom && options.seedFrom.width > 0 && options.seedFrom.height > 0) blit(canvas, options.seedFrom, "pending");
  else paintFallback(canvas, mapId);
  releasePendingTestId(testId, key);
  pendingKeyByTestId.set(testId, key);
  const waitingTestIds = pendingTestIdsByKey.get(key);
  if (waitingTestIds) {
    // Another thumbnail with a different testId (e.g. a second agent viewing the same map) is already rendering this key; register so we also receive the completed blit.
    waitingTestIds.add(testId);
  } else {
    pendingTestIdsByKey.set(key, new Set([testId]));
    // Let the editor canvas paint once before thumbnail rasterization starts.
    // When this map already has a rendered preview on screen, coalesce rapid edits/AI checkpoints
    // (paint drags, back-to-back checkpoints) instead of rasterizing thousands of tiles per event.
    const start = (): void => {
      pendingTimersByKey.delete(key);
      pendingStartsByKey.delete(key);
      void paintFromMap(project, map, key, width, height);
    };
    if (typeof window !== "undefined" && typeof window.setTimeout === "function") {
      const largeRendered = renderedMapIds.has(mapId) && map.width * map.height > 1024;
      const aiActive = largeRendered && isAiBackgroundActivityActive();
      const delay = aiActive ? AI_UPDATE_COALESCE_MS : largeRendered ? UPDATE_COALESCE_MS : 0;
      const timer = window.setTimeout(start, delay);
      pendingTimersByKey.set(key, timer);
      if (aiActive) {
        pendingStartsByKey.set(key, start);
        armAiIdleThumbnailFlush();
      }
    } else {
      start();
    }
  }
  return canvas;
}

const tilesetIdentityIds = new WeakMap<TilesetDef, number>();
let nextTilesetIdentityId = 1;

function tilesetRenderRevision(tileset: TilesetDef | undefined): string {
  if (!tileset) return "";
  let id = tilesetIdentityIds.get(tileset);
  if (id === undefined) {
    id = nextTilesetIdentityId++;
    tilesetIdentityIds.set(tileset, id);
  }
  const imageKey = JSON.stringify(tileset.image);
  const grafts = tileset.tileGrafts?.length ?? 0;
  return `${id}:${imageKey}:${tileset.transparentColor ?? ""}:${tileset.tileSize}:${tileset.tilesPerRow}:${grafts}`;
}

/** 썸네일 캐시 키 — 같은 값이면 createMapThumbnail 이 같은 그림을 낸다. 호출자가 다시 만들지 판단할 때 쓴다. */
export function mapThumbnailKey(mapId: MapId, map: GameMap, width: number, height: number): string {
  const tileset = store.getCurrent().tilesets[map.tilesetId];
  return thumbnailKey(mapId, map, Math.max(1, Math.round(width)), Math.max(1, Math.round(height)), tileset);
}

function mapContentHash(map: GameMap): number {
  let hash = mapContentHashes.get(map);
  if (hash === undefined) {
    hash = hashMapContent(map);
    mapContentHashes.set(map, hash);
  }
  return hash;
}

/** 캐시 키에 목표 크기와 타일셋 렌더 입력이 들어가야 한다 — 안 넣으면 크기/타일셋 변경 시 옛 스테이지를 재사용한다. */
function thumbnailKey(mapId: MapId, map: GameMap, width: number, height: number, tileset?: TilesetDef): string {
  return `${mapId}:${map.tilesetId}:${tilesetRenderRevision(tileset)}:${width}x${height}:${(mapContentHash(map) >>> 0).toString(36)}`;
}

function stageCacheKey(map: GameMap, tileset: TilesetDef, stageMaxEdge: number): string {
  return `${map.id}:${tileset.id}:${tilesetRenderRevision(tileset)}:${stageMaxEdge}:${(mapContentHash(map) >>> 0).toString(36)}`;
}

function hashMapContent(map: GameMap): number {
  let hash = 2166136261;
  const mix = (value: number): void => {
    hash ^= value + 0x9e3779b9;
    hash = Math.imul(hash, 16777619);
  };
  mix(map.width);
  mix(map.height);
  mix(map.tileSize);
  for (const tile of map.lowerTiles) mix(tile);
  for (const tile of map.upperTiles) mix(tile);
  // 선택 층은 있을 때만 태그·길이를 앞에 섞는다 — 옛 맵(선택 층 없음)의 해시는 그대로이고,
  // 같은 길이의 두 층이 내용을 맞바꿔도 다른 값이 된다.
  const mixOptional = (tag: number, values: readonly number[] | undefined): void => {
    if (!values) return;
    mix(tag);
    mix(values.length);
    for (const value of values) mix(value);
  };
  mixOptional(0x4c32, map.lowerOverlayTiles);
  mixOptional(0x4c34, map.upperOverlayTiles);
  mixOptional(0x5348, map.shadowBits);
  return hash;
}

function releasePendingTestId(testId: string, nextKey?: string): void {
  const priorKey = pendingKeyByTestId.get(testId);
  if (!priorKey || priorKey === nextKey) return;
  pendingKeyByTestId.delete(testId);
  const priorSet = pendingTestIdsByKey.get(priorKey);
  priorSet?.delete(testId);
  if (priorSet && priorSet.size === 0) {
    pendingTestIdsByKey.delete(priorKey);
    const priorTimer = pendingTimersByKey.get(priorKey);
    if (priorTimer !== undefined && typeof window !== "undefined") {
      window.clearTimeout(priorTimer);
      pendingTimersByKey.delete(priorKey);
    }
    pendingStartsByKey.delete(priorKey);
  }
}

function clearPendingKey(key: string): void {
  const doneIds = pendingTestIdsByKey.get(key);
  if (doneIds) {
    for (const id of doneIds) {
      if (pendingKeyByTestId.get(id) === key) pendingKeyByTestId.delete(id);
    }
  }
  pendingTestIdsByKey.delete(key);
  pendingStartsByKey.delete(key);
  const timer = pendingTimersByKey.get(key);
  if (timer !== undefined && typeof window !== "undefined") {
    window.clearTimeout(timer);
    pendingTimersByKey.delete(key);
  }
}

async function paintFromMap(
  project: Project,
  map: GameMap,
  key: string,
  width: number,
  height: number,
): Promise<void> {
  const liveTargets = (): HTMLCanvasElement[] => {
    const testIds = pendingTestIdsByKey.get(key);
    if (!testIds) return [];
    const targets: HTMLCanvasElement[] = [];
    for (const id of testIds) targets.push(...liveCanvasesFor(id, key));
    return targets;
  };
  const isSuperseded = (): boolean => {
    const testIds = pendingTestIdsByKey.get(key);
    if (!testIds || testIds.size === 0) return true;
    const currentProject = store.getCurrent();
    const currentMap = currentProject.maps[map.id];
    if (!currentMap) return true;
    if (currentMap === map) return false;
    // Allow key-preserving clones (e.g. non-tile metadata/event edits via updateMap) to complete.
    return thumbnailKey(map.id, currentMap, width, height, currentProject.tilesets[currentMap.tilesetId]) !== key;
  };
  const tileset = project.tilesets[map.tilesetId];
  if (!tileset || isSuperseded()) {
    clearPendingKey(key);
    return;
  }
  await acquire();
  try {
    if (isSuperseded()) return;
    const stage = await renderStage(map, tileset, width, height);
    if (!stage) return;
    renderedCache.set(key, stage);
    evictOverflow();
    for (const live of liveTargets()) blit(live, stage, "map");
  } catch {
    // 대체 무늬가 이미 그려져 있다 — 목록 렌더가 썸네일 하나 때문에 멈추면 안 된다.
  } finally {
    clearPendingKey(key);
    release();
  }
}

/**
 * Shared 512px intermediate map stage canvas keyed by map content only.
 * mapList (40x30), floatingMinimapHud (180x150), aiTeamWing, and aiActivityTelemetry
 * all blit from the same stage instead of rasterizing thousands of tiles separately.
 */
export function renderSharedMapStage(
  map: GameMap,
  tileset: TilesetDef,
  maxEdge = STAGE_MAX_EDGE,
  options?: { readonly abortIfSuperseded?: boolean },
): Promise<HTMLCanvasElement | null> {
  const stageMaxEdge = Math.max(STAGE_MAX_EDGE, maxEdge);
  const sKey = stageCacheKey(map, tileset, stageMaxEdge);
  const cached = stageCache.get(sKey);
  if (cached) {
    stageCache.delete(sKey);
    stageCache.set(sKey, cached);
    return Promise.resolve(cached);
  }
  const abortIfSuperseded = options?.abortIfSuperseded === true;
  if (!abortIfSuperseded) stickyInFlightStages.add(sKey);
  const existing = inFlightStages.get(sKey);
  if (existing) return existing;

  const isStageSuperseded = (): boolean => {
    if (!abortIfSuperseded || stickyInFlightStages.has(sKey)) return false;
    const currentProject = store.getCurrent();
    const currentMap = currentProject.maps[map.id];
    if (!currentMap) return true;
    if (currentMap === map) return false;
    const currentTileset = currentProject.tilesets[currentMap.tilesetId];
    if (!currentTileset) return true;
    return stageCacheKey(currentMap, currentTileset, stageMaxEdge) !== sKey;
  };

  let task!: Promise<HTMLCanvasElement | null>;
  task = (async (): Promise<HTMLCanvasElement | null> => {
    const tile = map.tileSize || tileset.tileSize || 16;
    const pixelWidth = map.width * tile;
    const pixelHeight = map.height * tile;
    if (pixelWidth <= 0 || pixelHeight <= 0) return null;

    const image = await loadTilesetImage(tileset);
    if (typeof document === "undefined") return null;
    if ("complete" in image && (!image.complete || image.naturalWidth === 0)) return null;

    const stageScale = Math.min(1, stageMaxEdge / Math.max(pixelWidth, pixelHeight));
    const stageWidth = Math.max(1, Math.floor(pixelWidth * stageScale));
    const stageHeight = Math.max(1, Math.floor(pixelHeight * stageScale));
    const full = document.createElement("canvas");
    full.width = stageWidth;
    full.height = stageHeight;
    const fullContext = full.getContext("2d", { alpha: false });
    if (!fullContext) return null;
    fullContext.imageSmoothingEnabled = false;
    fullContext.fillStyle = "#1b2430";
    fullContext.fillRect(0, 0, stageWidth, stageHeight);

    const isLargeAtlas = tileset.count > 4096;
    const shouldSlice = typeof window !== "undefined" && (map.width * map.height > 1024 || isLargeAtlas);
    const rowChunk = isLargeAtlas ? 4 : STAGE_ROW_CHUNK;
    if (!shouldSlice) {
      drawMapTileLayers(fullContext, image, map, tileset, stageScale);
    } else {
      const now = (): number => (typeof performance !== "undefined" ? performance.now() : Date.now());
      let sliceStart = now();
      for (const layer of ["lower", "upper"] as const) {
        for (let start = 0; start < map.height; start += rowChunk) {
          if (isMapGestureActive()) {
            await waitForMapGestureIdle(undefined, 900);
            sliceStart = now();
          }
          // Abort superseded thumbnail snapshots mid-render unless a snapshot caller (e.g. inline minimap) still needs this stage.
          if (isStageSuperseded()) {
            if (inFlightStages.get(sKey) === task) inFlightStages.delete(sKey);
            return null;
          }
          const end = Math.min(map.height, start + rowChunk);
          drawMapTileLayer(fullContext, image, map, tileset, layer, stageScale, { start, end });
          if ((end < map.height || layer === "lower") && now() - sliceStart >= STAGE_SLICE_BUDGET_MS) {
            if (isAiBackgroundActivityActive()) await yieldToIdleSlice();
            else await yieldToTask();
            sliceStart = now();
          }
        }
      }
    }

    stageCache.set(sKey, full);
    renderedMapIds.add(map.id);
    while (stageCache.size > STAGE_CACHE_MAX) {
      const oldest = stageCache.keys().next();
      if (oldest.done) break;
      stageCache.delete(oldest.value);
    }
    return full;
  })();

  inFlightStages.set(sKey, task);
  const cleanup = (): void => {
    if (inFlightStages.get(sKey) === task) {
      inFlightStages.delete(sKey);
      stickyInFlightStages.delete(sKey);
    }
  };
  // Attach resolving handlers so a rejected `task` does not create a second unhandled rejection.
  void task.then(cleanup, cleanup);
  return task;
}

async function renderStage(
  map: GameMap,
  tileset: TilesetDef,
  targetWidth: number,
  targetHeight: number,
): Promise<HTMLCanvasElement | null> {
  const stageMaxEdge = Math.max(STAGE_MAX_EDGE, targetWidth * BACKING_SCALE, targetHeight * BACKING_SCALE);
  const full = await renderSharedMapStage(map, tileset, stageMaxEdge, { abortIfSuperseded: true });
  if (!full || typeof document === "undefined") return null;
  const stageWidth = full.width;
  const stageHeight = full.height;

  const target = document.createElement("canvas");
  target.width = targetWidth * BACKING_SCALE;
  target.height = targetHeight * BACKING_SCALE;
  const context = target.getContext("2d", { alpha: false });
  if (!context) return null;
  const fit = Math.min(target.width / stageWidth, target.height / stageHeight);
  const drawWidth = Math.max(1, Math.round(stageWidth * fit));
  const drawHeight = Math.max(1, Math.round(stageHeight * fit));
  context.fillStyle = "#111827";
  context.fillRect(0, 0, target.width, target.height);
  context.imageSmoothingEnabled = true;
  context.imageSmoothingQuality = "high";
  context.drawImage(
    full,
    Math.floor((target.width - drawWidth) / 2),
    Math.floor((target.height - drawHeight) / 2),
    drawWidth,
    drawHeight,
  );
  return target;
}

/**
 * 이 렌더의 키를 단 살아 있는 캔버스만. testid 만으로 찾으면 맵 A 렌더가 늦게 끝났을 때
 * 그 사이 맵 B 로 바뀐 같은 testid 캔버스(플로팅 미니맵)에 A 그림을 덮어썼다.
 */
function liveCanvasesFor(testId: string, key: string): HTMLCanvasElement[] {
  if (typeof document === "undefined") return [];
  return Array.from(document.querySelectorAll<HTMLCanvasElement>(`canvas[data-testid="${testId}"]`))
    .filter((canvas) => canvas.dataset.thumbKey === key);
}

function blit(canvas: HTMLCanvasElement, source: HTMLCanvasElement, state: "map" | "fallback" | "pending"): void {
  const context = canvas.getContext("2d", { alpha: false });
  if (!context) return;
  context.imageSmoothingEnabled = false;
  context.drawImage(source, 0, 0, canvas.width, canvas.height);
  canvas.dataset.thumbState = state;
}

function paintFallback(canvas: HTMLCanvasElement, mapId: MapId): void {
  const context = canvas.getContext("2d", { alpha: false });
  if (!context) return;
  let seed = hash(mapId);
  const random = (): number => {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return seed / 4294967296;
  };
  const hue = hash(mapId) % 360;
  context.fillStyle = `hsl(${hue}, 16%, 18%)`;
  context.fillRect(0, 0, canvas.width, canvas.height);
  const cols = 5;
  const cellWidth = canvas.width / cols;
  const rows = Math.max(1, Math.round(canvas.height / cellWidth));
  const cellHeight = canvas.height / rows;
  for (let y = 0; y < rows; y += 1) {
    for (let x = 0; x < cols; x += 1) {
      const value = random();
      if (value < 0.5) continue;
      context.fillStyle = `hsla(${hue}, 40%, 60%, ${(0.1 + value * 0.3).toFixed(3)})`;
      context.fillRect(x * cellWidth + 1, y * cellHeight + 1, cellWidth - 2, cellHeight - 2);
    }
  }
  canvas.dataset.thumbState = "fallback";
}

function hash(text: string): number {
  let value = 2166136261;
  for (let index = 0; index < text.length; index += 1) {
    value ^= text.charCodeAt(index);
    value = Math.imul(value, 16777619);
  }
  return value >>> 0;
}

function evictOverflow(): void {
  let pixels = 0;
  for (const stage of renderedCache.values()) pixels += stage.width * stage.height;
  while (pixels > CACHE_PIXEL_BUDGET && renderedCache.size > 1) {
    const oldest = renderedCache.entries().next();
    if (oldest.done) return;
    const [key, stage] = oldest.value;
    pixels -= stage.width * stage.height;
    renderedCache.delete(key);
  }
}

function acquire(): Promise<void> {
  if (active < MAX_PARALLEL) {
    active += 1;
    return Promise.resolve();
  }
  return new Promise<void>((resolve) => {
    waiting.push(() => {
      active += 1;
      resolve();
    });
  });
}

function release(): void {
  active -= 1;
  const next = waiting.shift();
  if (next) next();
}
