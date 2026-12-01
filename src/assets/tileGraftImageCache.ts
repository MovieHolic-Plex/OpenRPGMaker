// DOM 미리보기(팔레트/DB 타일셋 시트)용 graft 베이크 캐시.
// tilesetImageUrl 은 동기 API(CSS background/img src)라서, 베이크는 비동기로 돌리고
// 결과 PNG와 DOM용 공유 Blob URL을 캐시한다 — 미스면 베이스 URL로 베이크를 예약한다.
// 베이크 완료 시 "oprn:tileset-graft-image-baked" 윈도우 이벤트를 쏜다(다음 리렌더에서 반영).
// 어시스턴트 증거 렌더는 동일 키의 완전 베이크를 제한 시간 동안 기다린다.
// 시간 초과·합성 실패 시 unavailable; 원본 시트로 검수를 대체하지 않는다.
import {
  ASSET_TILESET,
  BUNDLED_EASYRPG_CHIPSET_ASSETS,
  BUNDLED_REFERENCE_CHIPSET_ASSETS,
  TEX_TILESET,
} from "@/assets/bundled";
import {
  createTransparentColorKeyCanvas,
  isColorKeyedChipsetTextureKey,
} from "@/assets/chipsetTransparency";
import { activeTileGrafts, activeTileGraftSourceChipsets, createGraftedTilesetCanvasSliced, hasActiveTileGrafts } from "@/assets/tileGrafts";
import { tilesetLookSignature } from "@/assets/tilesetLooks";
import type { TilesetDef } from "@/project/types";
import { decodeDataUrlBytes } from "@/project/persistence/core/dataUrl";
import { blobDataUrl, canvasPngBlob, type CanvasPngBlobResult } from "@/util/canvasPngDataUrl";
import { yieldToTask } from "@/util/yieldToTask";
import { withInlineAsset } from "@/assets/inlineAssetStore";

export const TILE_GRAFT_IMAGE_BAKED_EVENT = "oprn:tileset-graft-image-baked";

type GraftBakeSnapshot = Pick<TilesetDef, "count" | "tileSize" | "tilesPerRow" | "tileGrafts">;

const bakedUrlCache = new Map<string, string>();
const bakedBlobCache = new Map<string, Blob>();
// Keep data URLs lazy for evidence/export, and never allocate multi-MB Base64 strings on DOM boot.
const previewUrlCache = new Map<string, string>();
const inFlightBakes = new Map<string, Promise<CanvasPngBlobResult | null>>();
let cacheGeneration = 0;

/** Release project-local previews; stale async bakes must not repopulate them. */
export function clearTileGraftImageCache(): void {
  cacheGeneration++;
  for (const url of previewUrlCache.values()) {
    if (url.startsWith("blob:")) URL.revokeObjectURL(url);
  }
  previewUrlCache.clear();
  bakedUrlCache.clear();
  bakedBlobCache.clear();
  inFlightBakes.clear();
}

// DOM preview URL, or null while baking. Evidence APIs below retain PNG data URLs lazily.
export function graftedTilesetImageUrl(tileset: TilesetDef, baseUrl: string): string | null {
  if (!hasActiveTileGrafts(tileset)) return null;
  const cacheKey = graftImageCacheKey(tileset, baseUrl, true);
  const cached = previewUrlCache.get(cacheKey);
  if (cached) return cached;
  void ensureGraftImageBake(cacheKey, snapshotGraftBake(tileset), baseUrl);
  return null;
}

/** Cached bake for the exact render inputs, or null when grafts are absent. */
export function peekGraftedTilesetImageUrl(tileset: TilesetDef, baseUrl: string): string | null {
  if (!hasActiveTileGrafts(tileset)) return null;
  const key = graftImageCacheKey(tileset, baseUrl, false);
  return bakedUrlCache.get(key) ?? previewUrlCache.get(key) ?? null;
}

async function resolveCachedDataUrl(cacheKey: string, generation: number): Promise<string | null> {
  const existing = bakedUrlCache.get(cacheKey);
  if (existing) return existing;
  const blob = bakedBlobCache.get(cacheKey);
  if (!blob) return null;
  const dataUrl = await blobDataUrl(blob);
  if (dataUrl && generation === cacheGeneration) bakedUrlCache.set(cacheKey, dataUrl);
  return dataUrl;
}

/**
 * Evidence path: await the complete grafted atlas for these exact inputs.
 * Missing/failed sources and incomplete bakes resolve to null — never a partial atlas.
 * Ordinary editor preview keeps the synchronous base fallback via graftedTilesetImageUrl.
 */
export function awaitGraftedTilesetImageUrl(
  tileset: TilesetDef,
  baseUrl: string,
  signal?: AbortSignal,
): Promise<string | null> {
  if (!hasActiveTileGrafts(tileset)) return Promise.resolve(null);
  if (signal?.aborted) return Promise.resolve(null);
  const cacheKey = graftImageCacheKey(tileset, baseUrl, false);
  const cached = bakedUrlCache.get(cacheKey);
  if (cached) return Promise.resolve(cached);
  const generation = cacheGeneration;
  const bake: Promise<string | null> = bakedBlobCache.has(cacheKey)
    ? resolveCachedDataUrl(cacheKey, generation)
    : ensureGraftImageBake(cacheKey, snapshotGraftBake(tileset), baseUrl).then((res) => {
      if (!res || generation !== cacheGeneration) return null;
      return res.dataUrl ?? resolveCachedDataUrl(cacheKey, generation);
    });
  if (!signal) return bake;
  return new Promise<string | null>((resolve) => {
    let settled = false;
    const onAbort = (): void => {
      if (settled) return;
      settled = true;
      signal.removeEventListener("abort", onAbort);
      resolve(null);
    };
    signal.addEventListener("abort", onAbort, { once: true });
    void bake.then((url) => {
      if (settled) return;
      settled = true;
      signal.removeEventListener("abort", onAbort);
      resolve(url);
    });
  });
}

/** Independent copies of every active graft field — never alias live project objects. */
function canonicalGraftTuples(tileset: Pick<TilesetDef, "tileGrafts">): Array<{
  targetTile: number;
  sourceChipset: string;
  sourceTile: number;
}> {
  return activeTileGrafts(tileset).map((graft) => ({
    targetTile: graft.targetTile,
    sourceChipset: graft.sourceChipset,
    sourceTile: graft.sourceTile,
  }));
}

type GraftCacheKeyMemo = {
  readonly generation: number;
  readonly length: number;
  readonly look: string;
  readonly baseUrl: string;
  readonly count: number;
  readonly tileSize: number;
  readonly tilesPerRow: number;
  readonly uploadedSourcesSig: string;
  readonly key: string;
};
const graftCacheKeyMemo = new WeakMap<NonNullable<TilesetDef["tileGrafts"]>, GraftCacheKeyMemo>();

function uploadedGraftSourcesSignature(
  tileset: GraftBakeSnapshot & Partial<Pick<TilesetDef, "look" | "image">>,
): string {
  const parts: string[] = [];
  for (const sourceChipset of activeTileGraftSourceChipsets(tileset)) {
    const resolved = uploadedGraftSourceUrl(sourceChipset);
    if (resolved) parts.push(`${sourceChipset}=${resolved}`);
  }
  return parts.join("|");
}

function graftImageCacheKey(
  tileset: GraftBakeSnapshot & Partial<Pick<TilesetDef, "look" | "image">>,
  baseUrl: string,
  allowMemo = false,
): string {
  // Exact identity for ready/in-flight evidence bakes: full active graft tuples
  // (every rendering field) plus atlas geometry and base URL. A short texture
  // suffix hash is not equality — distinct compositions must not share a bucket.
  // Memoize only on the hot DOM preview path (allowMemo=true) keyed by generation,
  // array identity+length, geometry, look, and resolved uploaded source URLs.
  const source = tileset.tileGrafts;
  const look = tilesetLookSignature(tileset);
  const uploadedSourcesSig = uploadedGraftSourcesSignature(tileset);
  if (allowMemo && source && source.length > 0) {
    const cached = graftCacheKeyMemo.get(source);
    if (
      cached
      && cached.generation === cacheGeneration
      && cached.length === source.length
      && cached.look === look
      && cached.baseUrl === baseUrl
      && cached.count === tileset.count
      && cached.tileSize === tileset.tileSize
      && cached.tilesPerRow === tileset.tilesPerRow
      && cached.uploadedSourcesSig === uploadedSourcesSig
    ) {
      return cached.key;
    }
  }
  const key = JSON.stringify({
    baseUrl,
    count: tileset.count,
    tileSize: tileset.tileSize,
    tilesPerRow: tileset.tilesPerRow,
    ...(uploadedSourcesSig ? { uploadedSourcesSig } : {}),
    grafts: canonicalGraftTuples(tileset),
  });
  if (allowMemo && source && source.length > 0) {
    graftCacheKeyMemo.set(source, {
      generation: cacheGeneration,
      length: source.length,
      look,
      baseUrl,
      count: tileset.count,
      tileSize: tileset.tileSize,
      tilesPerRow: tileset.tilesPerRow,
      uploadedSourcesSig,
      key,
    });
  }
  return key;
}

function snapshotGraftBake(tileset: TilesetDef): GraftBakeSnapshot {
  // Snapshot copies — async completion must bake the requested composition, not a
  // later in-place edit of the original TileGraft objects still held by the project.
  return {
    count: tileset.count,
    tileSize: tileset.tileSize,
    tilesPerRow: tileset.tilesPerRow,
    tileGrafts: canonicalGraftTuples(tileset),
  };
}

function ensureGraftImageBake(
  cacheKey: string,
  tileset: GraftBakeSnapshot,
  baseUrl: string,
): Promise<CanvasPngBlobResult | null> {
  const existing = inFlightBakes.get(cacheKey);
  if (existing) return existing;
  const generation = cacheGeneration;
  const pending = bakeGraftedTilesetImage(tileset, baseUrl, uploadedGraftSourceUrl, skippedGraftSources())
    .then((png) => {
      if (!png || generation !== cacheGeneration) return null;
      if (png.blob) bakedBlobCache.set(cacheKey, png.blob);
      if (png.dataUrl) bakedUrlCache.set(cacheKey, png.dataUrl);
      const previewUrl = createPreviewUrl(png);
      if (previewUrl) previewUrlCache.set(cacheKey, previewUrl);
      if (typeof window !== "undefined") {
        window.dispatchEvent(new CustomEvent(TILE_GRAFT_IMAGE_BAKED_EVENT, { detail: { cacheKey } }));
      }
      return png;
    })
    .catch((cause) => {
      console.warn("[tileGrafts] graft atlas bake failed", cause);
      return null;
    })
    .finally(() => {
      if (inFlightBakes.get(cacheKey) === pending) inFlightBakes.delete(cacheKey);
    });
  inFlightBakes.set(cacheKey, pending);
  return pending;
}

function createPreviewUrl({ dataUrl, blob }: CanvasPngBlobResult): string | null {
  if (typeof URL === "undefined" || typeof URL.createObjectURL !== "function" || typeof Blob === "undefined") return dataUrl;
  try {
    if (blob) return URL.createObjectURL(blob);
    if (!dataUrl) return null;
    const bytes = new Uint8Array(decodeDataUrlBytes(dataUrl));
    return URL.createObjectURL(new Blob([bytes.buffer], { type: "image/png" }));
  } catch {
    return dataUrl;
  }
}

async function bakeGraftedTilesetImage(
  tileset: GraftBakeSnapshot,
  baseUrl: string,
  resolveUploadedSource: (key: string) => string | null = uploadedGraftSourceUrl,
  skipped: ReadonlySet<string> = NO_SKIPPED_SOURCES,
): Promise<CanvasPngBlobResult | null> {
  const grafts = activeTileGrafts(tileset);
  if (grafts.length === 0) return null;
  const sourceKeys = [...new Set(grafts.map((graft) => graft.sourceChipset))].filter((key) => !skipped.has(key));
  const [base, ...sources] = await Promise.all([
    loadImage(baseUrl),
    ...sourceKeys.map((key) => loadChipsetSourceImage(key, resolveUploadedSource)),
  ]);
  if (!base) return null;
  // Incomplete source sets are not successful evidence or cacheable preview bakes.
  if (sources.some((image) => !image)) return null;
  const sourceByKey = new Map<string, HTMLImageElement | HTMLCanvasElement>();
  sourceKeys.forEach((key, index) => {
    const image = sources[index];
    if (image) sourceByKey.set(key, image);
  });
  const canvas = await createGraftedTilesetCanvasSliced(tileset, base, (key) => sourceByKey.get(key) ?? null, yieldToTask, skipped);
  if (!canvas) return null;
  try {
    return await canvasPngBlob(canvas);
  } catch {
    return null;
  } finally {
    // 2048×7664+ 임시 캔버스(~63MB) 백킹 스토어를 즉시 해제해 V8/Blink Major GC 스파이크를 막는다.
    canvas.width = 0;
    canvas.height = 0;
  }
}

/** Evidence snapshot: never resolve sources from the mutable editor store or publish a preview cache. */
export function bakeSnapshotGraftedTilesetImage(tileset: TilesetDef, baseUrl: string, sourceUrls: ReadonlyMap<string, string>): Promise<string | null> {
  const snapshot = snapshotGraftBake(tileset);
  const urls = new Map(sourceUrls);
  return bakeGraftedTilesetImage(snapshot, baseUrl, key => urls.get(key) ?? null).then((png) => {
    if (!png) return null;
    if (png.dataUrl) return png.dataUrl;
    return png.blob ? blobDataUrl(png.blob) : null;
  });
}

// 내보내기 플레이어는 맵이 안 쓰는 번들 이식 소스를 싣지 않는다(unusedGraftSourceTextureKeysForProject). 미리보기 베이크(맵 화면 오프닝·타이틀 배경)가
// 그 소스를 1,800장 넘게 요청해 모두 404 가 나고, 「소스가 하나라도 없으면 실패」라 맵 화면에 이식 칸이 끝내 빠졌다(VQA #8/#9). 편집기는 빈 집합이다.
const NO_SKIPPED_SOURCES: ReadonlySet<string> = new Set();
let skippedGraftSources: () => ReadonlySet<string> = () => NO_SKIPPED_SOURCES;
export function setSkippedGraftSourceResolver(resolve: () => ReadonlySet<string>): void {
  skippedGraftSources = resolve;
}

// 번들이 아닌 이식 소스(프로젝트 업로드 그림판 — 생성 건물 시트 등) → URL. 프로젝트를 아는 쪽(tilesetImage.ts)이 등록한다.
let uploadedGraftSourceUrl: (textureKey: string) => string | null = () => null;
export function setUploadedGraftSourceUrlResolver(resolve: (textureKey: string) => string | null): void {
  uploadedGraftSourceUrl = resolve;
}

// 소스 타일 그림판 textureKey → 이미지. 색상키 타일 그림판(interior 등)은 투명색 처리를 적용한다.
async function loadChipsetSourceImage(textureKey: string, resolveUploadedSource = uploadedGraftSourceUrl): Promise<HTMLImageElement | HTMLCanvasElement | null> {
  const uploadedUrl = resolveUploadedSource(textureKey);
  if (uploadedUrl) return loadImage(uploadedUrl);
  const path = bundledChipsetPath(textureKey);
  if (!path) {
    console.warn(`[tileGrafts] 알 수 없는 소스 타일 그림판 textureKey: ${textureKey}`);
    return null;
  }
  // 번들 경로는 withInlineAsset 으로 푼다 — 그냥 `/assets/…` 로 부르면 하위 폴더에 올린 플레이어(…/game/player.html)에서 404 가 났다(VQA #8).
  const image = await loadImage(withInlineAsset(`/${path}`));
  if (!image) return null;
  if (!isColorKeyedChipsetTextureKey(textureKey)) return image;
  return createTransparentColorKeyCanvas(textureKey, image) ?? image;
}

const BUNDLED_CHIPSET_PATH_BY_KEY: ReadonlyMap<string, string> = new Map(
  [...BUNDLED_EASYRPG_CHIPSET_ASSETS, ...BUNDLED_REFERENCE_CHIPSET_ASSETS].map((asset) => [asset.textureKey, asset.path]),
);

function bundledChipsetPath(textureKey: string): string | null {
  if (textureKey === TEX_TILESET) return ASSET_TILESET;
  return BUNDLED_CHIPSET_PATH_BY_KEY.get(textureKey) ?? null;
}

const GRAFT_IMAGE_MAX_RETRIES = 2;
const GRAFT_IMAGE_RETRY_BASE_MS = 300;

function loadImageOnce(url: string): Promise<HTMLImageElement | null> {
  return new Promise((resolve) => {
    const image = new Image();
    image.decoding = "async";
    image.onload = () => {
      if (typeof image.decode === "function") {
        void image.decode().catch(() => undefined).finally(() => resolve(image));
      } else {
        resolve(image);
      }
    };
    image.onerror = () => resolve(null);
    image.src = url;
  });
}

async function loadImage(url: string): Promise<HTMLImageElement | null> {
  const retryable = url.length > 0 && !url.startsWith("data:") && !url.startsWith("blob:");
  const attempts = retryable ? GRAFT_IMAGE_MAX_RETRIES + 1 : 1;
  for (let attempt = 0; attempt < attempts; attempt += 1) {
    const loaded = await loadImageOnce(url);
    if (loaded) return loaded;
    if (attempt + 1 < attempts) {
      await new Promise((resolve) => setTimeout(resolve, GRAFT_IMAGE_RETRY_BASE_MS * (attempt + 1)));
    }
  }
  console.warn(`[tileGrafts] 이미지 로드 실패: ${url}`);
  return null;
}
