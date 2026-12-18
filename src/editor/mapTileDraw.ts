// 맵 타일 레이어 → 2D 캔버스 렌더(오프스크린). mapScreenshot(전체 맵)과
// regionSnapshot(영역 크롭 썸네일)이 공유한다. scale은 픽셀 배율(연속값 허용).
// 그리는 부분은 mapTileDrawCore.ts(순수, store 무관)이고 여기는 편집기 쪽 타일셋 그림 로드를 더한다.
import { tilesetImageUrl } from "@/editor/tilesetImage";
import { readySharedTilesetBitmap } from "@/editor/decodedTilesetBitmap";
import { createTransparentColorKeyCanvas, isColorKeyedChipsetTextureKey } from "@/assets/chipsetTransparency";
import { normalizeRgbHexColor } from "@/assets/transparentColorKey";
import { MapTileDrawError, type TilesetCanvasImage } from "@/editor/mapTileDrawCore";
import type { TilesetDef } from "@/project/types";

export { drawMapTileLayer, drawMapTileLayers, drawShadowQuarters, MapTileDrawError, type TilesetCanvasImage } from "@/editor/mapTileDrawCore";

const tilesetImagePromises = new Map<string, Promise<TilesetCanvasImage>>();
/**
 * 주소 하나당 디코드된 원본 그림 하나. 색키 유무·색이 다른 변형이 같은 PNG 를 각자 `new Image()` 로
 * 다시 읽고 디코드하던 것을 하나로 합친다(2026-09-30 렉 수정). 변형마다 다른 건 캔버스 후처리뿐이다.
 */
const decodedImagePromises = new Map<string, Promise<HTMLImageElement>>();

function loadDecodedImage(url: string): Promise<HTMLImageElement> {
  const existing = decodedImagePromises.get(url);
  if (existing) return existing;
  const promise = new Promise<HTMLImageElement>((resolve, reject) => {
    const image = new Image();
    // 큰 칩셋 시트(버들항 2048×7664)는 첫 drawImage 가 메인 스레드에서 동기 디코드한다 — 그리기 전에 비동기로 풀어 둔다.
    image.onload = () => {
      if (typeof image.decode !== "function") { resolve(image); return; }
      image.decode().then(() => resolve(image), () => resolve(image));
    };
    image.onerror = () => reject(new MapTileDrawError("타일셋 이미지를 읽지 못했습니다."));
    image.src = url;
  });
  decodedImagePromises.set(url, promise);
  void promise.catch(() => { decodedImagePromises.delete(url); });
  return promise;
}

/** Canvas previews share the same explicit/known color-key contract as Phaser textures. */
export function loadTilesetImage(tileset: TilesetDef): Promise<TilesetCanvasImage> {
  const url = tilesetImageUrl(tileset);
  const color = normalizeRgbHexColor(tileset.transparentColor ?? "");
  // Unknown sheets without an explicit key stay untouched: their top-left pixel may be water.
  const knownKey = tileset.image.type === "bundled" && isColorKeyedChipsetTextureKey(tileset.image.id)
    ? tileset.image.id : null;
  const sourceKey = color ? { image: { ...tileset.image }, transparentColor: color } : knownKey;
  // 색키 후처리가 없는 대형 아틀라스(버들항 2048×8432 등)는 브라우저에서 팔레트·기물 패널과
  // 오프-메인스레드 ImageBitmap 을 공유해 썸네일 첫 drawImage 의 200ms+ 동기 디코드 스파이크를 없앤다.
  // 이미 decodedImagePromises 에 실린 URL 은 중복 요청 없이 기존 디코드를 재사용한다.
  if (!sourceKey && tileset.count > 4096 && typeof createImageBitmap === "function" && !decodedImagePromises.has(url)) {
    const shared = readySharedTilesetBitmap(url);
    if (shared && !(shared instanceof Promise)) {
      if (shared instanceof HTMLImageElement || shared instanceof HTMLCanvasElement || (typeof ImageBitmap !== "undefined" && shared instanceof ImageBitmap)) {
        return Promise.resolve(shared);
      }
    }
    return Promise.resolve(shared).then((bitmap): TilesetCanvasImage => {
      if (bitmap && (bitmap instanceof HTMLImageElement || bitmap instanceof HTMLCanvasElement || (typeof ImageBitmap !== "undefined" && bitmap instanceof ImageBitmap))) {
        return bitmap;
      }
      throw new MapTileDrawError("타일셋 이미지를 읽지 못했습니다.");
    });
  }
  const cacheKey = JSON.stringify([url, color ?? knownKey]);
  const existing = tilesetImagePromises.get(cacheKey);
  if (existing) return existing;
  const promise = loadDecodedImage(url).then((image): TilesetCanvasImage => {
    try {
      return sourceKey ? createTransparentColorKeyCanvas(sourceKey, image) ?? image : image;
    } catch {
      throw new MapTileDrawError("타일셋 투명색을 처리하지 못했습니다.");
    }
  });
  tilesetImagePromises.set(cacheKey, promise);
  void promise.catch(() => { tilesetImagePromises.delete(cacheKey); });
  return promise;
}
