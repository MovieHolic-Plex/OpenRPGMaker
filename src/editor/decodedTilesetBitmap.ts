// 오프-메인스레드 디코딩 완료된 타일셋 비트맵 공유 캐시.
// tilePaletteSmart(브러시)와 kitRender(기물·구조물 카드)가 같은 2048×8432 아틀라스를
// 중복 디코딩하지 않고 백그라운드 스레드 풀의 ImageBitmap 한 벌을 함께 쓴다.

const TILESET_BITMAP_CACHE_LIMIT = 32;

const imageCache = new Map<string, HTMLImageElement>();
const decodedBitmapCache = new Map<string, CanvasImageSource>();
const decodedBitmapPending = new Map<string, Promise<CanvasImageSource | null>>();

function getTilesetImage(url: string): HTMLImageElement {
  const cached = imageCache.get(url);
  if (cached) {
    imageCache.delete(url);
    imageCache.set(url, cached);
    return cached;
  }
  const image = new Image();
  image.decoding = "async";
  image.src = url;
  if (imageCache.size >= TILESET_BITMAP_CACHE_LIMIT) {
    const oldest = imageCache.keys().next().value;
    if (oldest !== undefined) imageCache.delete(oldest);
  }
  imageCache.set(url, image);
  return image;
}

function storeDecodedBitmap(url: string, source: CanvasImageSource): void {
  if (decodedBitmapCache.size >= TILESET_BITMAP_CACHE_LIMIT) {
    const oldest = decodedBitmapCache.keys().next().value;
    if (oldest !== undefined) {
      const evicted = decodedBitmapCache.get(oldest);
      decodedBitmapCache.delete(oldest);
      if (typeof ImageBitmap !== "undefined" && evicted instanceof ImageBitmap) evicted.close();
    }
  }
  decodedBitmapCache.set(url, source);
}

async function decodeTilesetSource(url: string, image: HTMLImageElement): Promise<CanvasImageSource | null> {
  // Chromium 에서 createImageBitmap(HTMLImageElement) 는 2048×8432 PNG 를 메인 스레드에서 200ms+ 동기로 디코딩하지만,
  // fetch(url) → blob → createImageBitmap(blob) 은 백그라운드 스레드 풀에서 디코딩해 메인 스레드 LongTask 를 0ms 로 없앤다.
  if (typeof createImageBitmap === "function" && typeof fetch === "function") {
    try {
      const response = await fetch(url);
      if (response.ok) {
        const blob = await response.blob();
        const bitmap = await createImageBitmap(blob);
        storeDecodedBitmap(url, bitmap);
        return bitmap;
      }
    } catch {
      // fetch/Blob 미지원(테스트·인라인 등) 시 HTMLImageElement 경로로 폴백.
    }
  }
  if (!image.complete || image.naturalWidth <= 0) {
    if (image.complete && image.naturalWidth === 0) return null;
    const loaded = await new Promise<boolean>((resolve) => {
      if (image.complete) { resolve(image.naturalWidth > 0); return; }
      image.addEventListener("load", () => resolve(image.naturalWidth > 0), { once: true });
      image.addEventListener("error", () => resolve(false), { once: true });
    });
    if (!loaded) return null;
  }
  if (typeof createImageBitmap === "function") {
    try {
      const bitmap = await createImageBitmap(image);
      storeDecodedBitmap(url, bitmap);
      return bitmap;
    } catch {
      // createImageBitmap 미지원/실패 시 image.decode() 로 폴백.
    }
  }
  if (typeof image.decode === "function") {
    try {
      await image.decode();
    } catch {
      // 일부 테스트 환경·SVG 는 decode 가 거절될 수 있다 — 로드된 image 그대로 쓴다.
    }
  }
  storeDecodedBitmap(url, image);
  return image;
}

export function readySharedTilesetBitmap(url: string): CanvasImageSource | Promise<CanvasImageSource | null> {
  const cached = decodedBitmapCache.get(url);
  if (cached) {
    decodedBitmapCache.delete(url);
    decodedBitmapCache.set(url, cached);
    return cached;
  }
  const pending = decodedBitmapPending.get(url);
  if (pending) return pending;
  const image = getTilesetImage(url);
  if (typeof requestAnimationFrame !== "function" && image.complete && image.naturalWidth > 0) {
    return image;
  }
  const task = decodeTilesetSource(url, image).finally(() => {
    if (decodedBitmapPending.get(url) === task) decodedBitmapPending.delete(url);
  });
  decodedBitmapPending.set(url, task);
  return task;
}

export function clearSharedTilesetBitmapCache(): void {
  imageCache.clear();
  for (const source of decodedBitmapCache.values()) {
    if (typeof ImageBitmap !== "undefined" && source instanceof ImageBitmap) source.close();
  }
  decodedBitmapCache.clear();
  decodedBitmapPending.clear();
}
