import { applyTransparentColorKey, applyTransparentColorKeys, parseRgbHexColor } from "@/assets/transparentColorKey";
import type { RgbColor } from "@/assets/transparentColorKey";
import type { TilesetDef } from "@/project/types";

const RAW_CHIPSET_TEXTURE_SUFFIX = "__raw_chipset";
const INTERIOR_CHIPSET_OBJECT_BACKGROUND: RgbColor = { r: 255, g: 103, b: 139 };
const COLOR_KEYED_CHIPSET_TEXTURE_KEYS = new Set<string>([
  "tex_easyrpg_chipset_dungeon",
  "tex_easyrpg_chipset_interior",
  "tex_easyrpg_chipset_retro_dungeon",
]);

export function isColorKeyedChipsetTextureKey(textureKey: string): boolean {
  return COLOR_KEYED_CHIPSET_TEXTURE_KEYS.has(textureKey);
}

export function chipsetLoadTextureKey(textureKey: string): string {
  return isColorKeyedChipsetTextureKey(textureKey) ? rawChipsetTextureKey(textureKey) : textureKey;
}

export function rawChipsetTextureKey(textureKey: string): string {
  return `${textureKey}${RAW_CHIPSET_TEXTURE_SUFFIX}`;
}

// 색키 투명 캔버스 캐시: 같은 원본 URL + 색키 조합은 테스트 실행 재부팅마다
// 픽셀 루프(getImageData → 스캔 → putImageData)를 다시 돌리지 않고 GPU drawImage 로 복사한다.
const MAX_COLOR_KEY_CACHE_ENTRIES = 64;
const colorKeyCanvasCache = new Map<string, HTMLCanvasElement>();

function colorKeyCacheId(
  sourceKey: string | Pick<TilesetDef, "image" | "transparentColor">,
  source: HTMLImageElement | HTMLCanvasElement | ImageBitmap,
  keys: readonly RgbColor[] | null,
): string | null {
  if (!(source instanceof HTMLImageElement)) return null;
  const src = source.currentSrc || source.src;
  if (!src || src.startsWith("data:") && src.length > 256) return null;
  const keySig = keys
    ? keys.map((c) => `${c.r},${c.g},${c.b}`).join("|")
    : typeof sourceKey === "string"
      ? `auto:${sourceKey}`
      : `auto:${sourceKey.image.id}:${sourceKey.transparentColor ?? ""}`;
  return `${src}#${source.naturalWidth}x${source.naturalHeight}#${keySig}`;
}

function cloneCachedCanvas(cached: HTMLCanvasElement): HTMLCanvasElement | null {
  const copy = document.createElement("canvas");
  copy.width = cached.width;
  copy.height = cached.height;
  const context = copy.getContext("2d");
  if (!context) return null;
  context.drawImage(cached, 0, 0);
  return copy;
}

/** 이미 그려진 띠 캔버스(≤2048px)에 색상키 투명을 직접 적용한다(대형 시트 중간 전체 캔버스 할당 방지). */
export function applyTransparentColorKeyToCanvas(
  sourceKey: string | Pick<TilesetDef, "image" | "transparentColor">,
  canvas: HTMLCanvasElement,
): boolean {
  const context = canvas.getContext("2d", { willReadFrequently: true });
  if (!context || canvas.width <= 0 || canvas.height <= 0) return false;
  const keys = typeof sourceKey === "string" ? transparentColorKeysForChipset(sourceKey) : resolveTransparentColorKeys(sourceKey);
  const imageData = context.getImageData(0, 0, canvas.width, canvas.height);
  if (keys) {
    applyTransparentColorKeys(imageData.data, keys);
  } else {
    applyTransparentColorKey(imageData.data);
  }
  context.putImageData(imageData, 0, 0);
  return true;
}

export function createTransparentColorKeyCanvas(
  sourceKey: string | Pick<TilesetDef, "image" | "transparentColor">,
  source: HTMLImageElement | HTMLCanvasElement | ImageBitmap
): HTMLCanvasElement | null {
  const keys = typeof sourceKey === "string" ? transparentColorKeysForChipset(sourceKey) : resolveTransparentColorKeys(sourceKey);
  const cacheKey = colorKeyCacheId(sourceKey, source, keys);
  if (cacheKey) {
    const cached = colorKeyCanvasCache.get(cacheKey);
    if (cached) {
      // LRU 갱신
      colorKeyCanvasCache.delete(cacheKey);
      colorKeyCanvasCache.set(cacheKey, cached);
      return cloneCachedCanvas(cached);
    }
  }
  const canvas = document.createElement("canvas");
  canvas.width = sourceImageWidth(source);
  canvas.height = sourceImageHeight(source);
  const context = canvas.getContext("2d", { willReadFrequently: true });
  if (!context) return null;
  context.drawImage(source, 0, 0);
  const imageData = context.getImageData(0, 0, canvas.width, canvas.height);
  if (keys) {
    applyTransparentColorKeys(imageData.data, keys);
  } else {
    applyTransparentColorKey(imageData.data);
  }
  context.putImageData(imageData, 0, 0);
  if (cacheKey) {
    if (colorKeyCanvasCache.size >= MAX_COLOR_KEY_CACHE_ENTRIES) {
      const oldest = colorKeyCanvasCache.keys().next().value;
      if (oldest !== undefined) colorKeyCanvasCache.delete(oldest);
    }
    const stored = cloneCachedCanvas(canvas);
    if (stored) colorKeyCanvasCache.set(cacheKey, stored);
  }
  return canvas;
}

export function isTransparentColorKeySourceImage(source: object): source is HTMLImageElement | HTMLCanvasElement {
  return source instanceof HTMLImageElement || source instanceof HTMLCanvasElement;
}

function sourceImageWidth(source: HTMLImageElement | HTMLCanvasElement | ImageBitmap): number {
  return source instanceof HTMLImageElement ? source.naturalWidth || source.width : source.width;
}

function sourceImageHeight(source: HTMLImageElement | HTMLCanvasElement | ImageBitmap): number {
  return source instanceof HTMLImageElement ? source.naturalHeight || source.height : source.height;
}

export function resolveTransparentColorKeys(
  tileset: Pick<TilesetDef, "image" | "transparentColor">
): readonly RgbColor[] | null {
  const userKey = tileset.transparentColor ? parseRgbHexColor(tileset.transparentColor) : null;
  if (userKey) return [userKey];
  return transparentColorKeysForChipset(tilesetTextureSourceKey(tileset));
}

export function transparentColorKeysForChipset(textureKey: string): readonly RgbColor[] | null {
  if (textureKey === "tex_easyrpg_chipset_interior") return [INTERIOR_CHIPSET_OBJECT_BACKGROUND];
  return null;
}

function tilesetTextureSourceKey(tileset: Pick<TilesetDef, "image">): string {
  return tileset.image.id;
}
