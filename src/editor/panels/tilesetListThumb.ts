import { readySharedTilesetBitmap } from "@/editor/decodedTilesetBitmap";
import { tilesetBaseImageUrl, tilesetImageUrl } from "@/editor/tilesetImage";
import type { TilesetDef } from "@/project/types";
import { getThumb, peekThumb } from "@/editor/thumbCache";
import { tilesetAssetHash } from "@/editor/thumbCache/tilesetAssetHash";

const THUMB_WIDTH = 32;
const THUMB_HEIGHT = 40;
const CACHE_SIZE = `${THUMB_WIDTH}x${THUMB_HEIGHT}`;

/**
 * 실제로 public/assets/catalog-thumbs/sheets/ 에 구워져 있는 시트 경로만 허용한다.
 * 임의의 "*chipset*" 경로를 추측 요청하면 404 후 폴백 대기까지 빈 회색 상자·imgBroken 이 생긴다.
 */
const PREBAKED_SHEET_THUMBS = new Set([
  "/assets/joseon-baram/joseon-baram-chipset.png",
  "/assets/scarloxy/scarloxy-chipset-grassland.png",
  "/assets/scarloxy/scarloxy-chipset-wilds.png",
  "/assets/scarloxy/scarloxy-chipset-indoor.png",
]);

function cropCacheKey(tileset: TilesetDef): string {
  return `tileset-crop:${tilesetAssetHash(tileset)}`;
}

const sheets = new Map<string, HTMLImageElement>();
const waiters = new Map<string, Array<(image: HTMLImageElement | null) => void>>();
const loadedUrls = new Set<string>();

function loadSheetFallback(url: string, done: (image: HTMLImageElement | null) => void): void {
  const cached = sheets.get(url);
  if (cached && cached.complete && cached.naturalWidth > 0) {
    done(cached);
    return;
  }
  const pending = waiters.get(url);
  if (pending) {
    pending.push(done);
    return;
  }
  waiters.set(url, [done]);
  const image = new Image();
  sheets.set(url, image);
  const finish = (loaded: HTMLImageElement | null): void => {
    const queued = waiters.get(url) ?? [];
    waiters.delete(url);
    if (!loaded) sheets.delete(url);
    for (const notify of queued) notify(loaded);
  };
  image.addEventListener("load", () => finish(image.naturalWidth > 0 ? image : null), { once: true });
  image.addEventListener("error", () => finish(null), { once: true });
  image.src = url;
}

function sourceSize(source: CanvasImageSource): { readonly width: number; readonly height: number } {
  if (source instanceof HTMLImageElement) {
    return { width: source.naturalWidth, height: source.naturalHeight };
  }
  if ("width" in source && "height" in source && typeof source.width === "number" && typeof source.height === "number") {
    return { width: source.width, height: source.height };
  }
  return { width: 0, height: 0 };
}

function hasVisiblePixels(context: CanvasRenderingContext2D, width: number, height: number): boolean {
  try {
    const data = context.getImageData(0, 0, width, height).data;
    let opaque = 0;
    for (let i = 3; i < data.length; i += 4) {
      if (data[i]! > 24) {
        opaque += 1;
        if (opaque >= 16) return true;
      }
    }
    return false;
  } catch {
    return true;
  }
}

function paintCrop(canvas: HTMLCanvasElement, source: CanvasImageSource): void {
  const context = canvas.getContext("2d");
  const { width, height } = sourceSize(source);
  if (!context || width <= 0 || height <= 0) {
    canvas.dataset.thumb = "error";
    return;
  }
  context.imageSmoothingEnabled = false;
  const cropWidth = Math.min(width, 48);
  const cropHeight = Math.min(height, 64);
  context.clearRect(0, 0, canvas.width, canvas.height);
  context.drawImage(source, 0, 0, cropWidth, cropHeight, 0, 0, canvas.width, canvas.height);
  // 맨 위 왼쪽 48×64 구간이 비어 있는 덧그림/대형 시트는 앞쪽 격자를 훑어 실제 픽셀이 있는 구간을 대표 썸네일로 쓴다.
  if (!hasVisiblePixels(context, canvas.width, canvas.height) && (width > cropWidth || height > cropHeight)) {
    const maxCols = Math.min(6, Math.max(1, Math.floor(width / cropWidth)));
    const maxRows = Math.min(6, Math.max(1, Math.floor(height / cropHeight)));
    outer: for (let row = 0; row < maxRows; row += 1) {
      for (let col = 0; col < maxCols; col += 1) {
        if (row === 0 && col === 0) continue;
        const sx = col * cropWidth;
        const sy = row * cropHeight;
        context.clearRect(0, 0, canvas.width, canvas.height);
        context.drawImage(source, sx, sy, cropWidth, cropHeight, 0, 0, canvas.width, canvas.height);
        if (hasVisiblePixels(context, canvas.width, canvas.height)) break outer;
      }
    }
  }
  canvas.dataset.thumb = "ready";
}

function bakeCanvasFromSource(source: CanvasImageSource | null): HTMLCanvasElement | null {
  if (!source) return null;
  const canvas = document.createElement("canvas");
  canvas.width = THUMB_WIDTH;
  canvas.height = THUMB_HEIGHT;
  paintCrop(canvas, source);
  return canvas.dataset.thumb === "ready" ? canvas : null;
}

function renderCropViaFallback(url: string, baseUrl: string): Promise<HTMLCanvasElement | null> {
  return new Promise((resolve) => {
    loadSheetFallback(url, (image) => {
      const baked = bakeCanvasFromSource(image);
      if (baked || !baseUrl || baseUrl === url) {
        resolve(baked);
        return;
      }
      loadSheetFallback(baseUrl, (baseImage) => resolve(bakeCanvasFromSource(baseImage)));
    });
  });
}

/** 귀퉁이 한 장을 화면 밖 캔버스에 굽는다. 결과는 thumbCache 가 PNG 로 간직한다. */
function renderCrop(tileset: TilesetDef): Promise<HTMLCanvasElement | null> {
  const url = tilesetImageUrl(tileset);
  const baseUrl = tilesetBaseImageUrl(tileset);
  if (typeof createImageBitmap === "function" && typeof requestAnimationFrame === "function") {
    const ready = readySharedTilesetBitmap(url);
    if (ready instanceof Promise) {
      return ready.then(
        (source) => bakeCanvasFromSource(source) ?? renderCropViaFallback(url, baseUrl),
        () => renderCropViaFallback(url, baseUrl),
      );
    }
    const baked = bakeCanvasFromSource(ready);
    return baked ? Promise.resolve(baked) : renderCropViaFallback(url, baseUrl);
  }
  return renderCropViaFallback(url, baseUrl);
}

function buildReadyImg(url: string, tileset: TilesetDef, className: string): HTMLImageElement {
  const img = document.createElement("img");
  img.className = className || "tileset-list-thumb";
  img.alt = "";
  img.draggable = false;
  img.decoding = "async";
  img.width = THUMB_WIDTH;
  img.height = THUMB_HEIGHT;
  img.dataset.tilesetId = tileset.id;
  img.dataset.thumb = "ready";
  img.src = url;
  return img;
}

function createPlaceholder(tileset: TilesetDef): HTMLElement {
  const node = document.createElement("i");
  node.className = "tileset-list-thumb";
  node.setAttribute("aria-hidden", "true");
  node.dataset.tilesetId = tileset.id;
  node.dataset.thumb = "pending";
  return node;
}

/**
 * 실제 이미지 디코딩이 끝난 뒤에만 placeholder 를 <img> 로 교체한다.
 * 빈 src="" 또는 미로드/실패 상태의 <img> 가 DOM 에 남지 않아 imgBroken 이 0 으로 유지된다.
 */
function swapWhenDecoded(
  placeholder: HTMLElement,
  url: string,
  tileset: TilesetDef,
  onError?: () => void,
): void {
  const img = document.createElement("img");
  img.alt = "";
  img.draggable = false;
  img.decoding = "async";
  img.width = THUMB_WIDTH;
  img.height = THUMB_HEIGHT;
  img.dataset.tilesetId = tileset.id;
  img.dataset.thumb = "ready";
  let settled = false;
  const commit = (): void => {
    if (settled) return;
    settled = true;
    if (img.naturalWidth <= 0) {
      if (onError) onError();
      else if (placeholder.isConnected) placeholder.dataset.thumb = "error";
      return;
    }
    loadedUrls.add(url);
    const apply = (): void => {
      if (!placeholder.parentNode) return;
      img.className = placeholder.className || "tileset-list-thumb";
      placeholder.replaceWith(img);
    };
    if (placeholder.parentNode) apply();
    else queueMicrotask(apply);
  };
  const fail = (): void => {
    if (settled) return;
    settled = true;
    if (onError) onError();
    else if (placeholder.isConnected) placeholder.dataset.thumb = "error";
  };
  img.addEventListener("load", commit, { once: true });
  img.addEventListener("error", fail, { once: true });
  img.src = url;
  if (img.complete && img.naturalWidth > 0) commit();
}

const sources = new WeakMap<Element, TilesetDef>();
const started = new WeakSet<Element>();
let observer: IntersectionObserver | null = null;
let observerHost: Document | null = null;

function ensureObserver(doc: Document | null): IntersectionObserver | null {
  if (typeof IntersectionObserver !== "function" || !doc) return null;
  if (observer && observerHost === doc) return observer;
  observer?.disconnect();
  observerHost = doc;
  observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      hydratePlaceholder(entry.target);
    }
  }, { rootMargin: "240px" });
  return observer;
}

function fill(placeholder: HTMLElement, tileset: TilesetDef): void {
  void getThumb(cropCacheKey(tileset), CACHE_SIZE, () => renderCrop(tileset)).then((url) => {
    if (!url) {
      if (placeholder.isConnected) placeholder.dataset.thumb = "error";
      return;
    }
    swapWhenDecoded(placeholder, url, tileset);
  }, () => {
    if (placeholder.isConnected) placeholder.dataset.thumb = "error";
  });
}

function hydratePlaceholder(node: Element): void {
  if (!(node instanceof HTMLElement) || started.has(node)) return;
  const source = sources.get(node);
  if (!source) return;
  started.add(node);
  observer?.unobserve(node);
  fill(node, source);
}

function isNearViewport(node: HTMLElement): boolean {
  if (!node.isConnected) return false;
  const rect = node.getBoundingClientRect();
  if (rect.width <= 0 || rect.height <= 0) return false;
  const view = node.ownerDocument.defaultView;
  const height = view?.innerHeight ?? 0;
  const width = view?.innerWidth ?? 0;
  return rect.bottom >= -240 && rect.top <= height + 240
    && rect.right >= -240 && rect.left <= width + 240;
}

function watch(placeholder: HTMLElement, tileset: TilesetDef): void {
  sources.set(placeholder, tileset);
  const io = ensureObserver(placeholder.ownerDocument);
  if (!io) {
    hydratePlaceholder(placeholder);
    return;
  }
  io.observe(placeholder);
  // 초기 뷰포트에 이미 들어온 항목은 IntersectionObserver 첫 배치를 기다리지 않고 즉시 채운다.
  // 모달이 막 마운트돼 아직 레이아웃 전(rect 0×0)이면 다음 프레임에 한 번 더 확인한다.
  let retries = 2;
  const probeVisible = (): void => {
    if (started.has(placeholder)) return;
    if (!placeholder.isConnected) {
      if (retries > 0 && typeof requestAnimationFrame === "function") {
        retries -= 1;
        requestAnimationFrame(probeVisible);
      }
      return;
    }
    const rect = placeholder.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) {
      if (retries > 0 && typeof requestAnimationFrame === "function") {
        retries -= 1;
        requestAnimationFrame(probeVisible);
      }
      return;
    }
    if (isNearViewport(placeholder)) hydratePlaceholder(placeholder);
  };
  queueMicrotask(probeVisible);
}

/**
 * 레일은 오브젝트 카드를 누를 때마다 다시 그려진다.
 * 캐시에 이미 디코딩된 그림이 있으면 <img> 를 즉시 붙이고, 아직 없으면 중립 placeholder 를 두고
 * 화면에 들어와 그림이 준비된 뒤에만 <img> 로 교체한다(빈 src="" <img> 생성 금지).
 */
function cropThumb(tileset: TilesetDef): HTMLElement {
  const cached = peekThumb(cropCacheKey(tileset), CACHE_SIZE);
  if (cached && loadedUrls.has(cached)) {
    return buildReadyImg(cached, tileset, "tileset-list-thumb");
  }
  const placeholder = createPlaceholder(tileset);
  if (cached) {
    swapWhenDecoded(placeholder, cached, tileset);
    return placeholder;
  }
  watch(placeholder, tileset);
  return placeholder;
}

/**
 * 목록 줄에 붙는 32×40 그림.
 * 미리 구워진 칩셋 축소본이 존재하는 경로는 그것을, 그 외에는 화면에 들어온 뒤 귀퉁이만 굽는다.
 */
export function tilesetListThumb(tileset: TilesetDef): HTMLElement {
  const url = tilesetImageUrl(tileset);
  if (!PREBAKED_SHEET_THUMBS.has(url)) return cropThumb(tileset);
  const prebakedUrl = `/assets/catalog-thumbs/sheets${url.slice("/assets".length)}`;
  if (loadedUrls.has(prebakedUrl)) {
    return buildReadyImg(prebakedUrl, tileset, "tileset-list-thumb");
  }
  const placeholder = createPlaceholder(tileset);
  swapWhenDecoded(placeholder, prebakedUrl, tileset, () => {
    if (placeholder.isConnected) watch(placeholder, tileset);
  });
  return placeholder;
}
