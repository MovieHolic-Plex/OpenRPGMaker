import { rasterSunlightArt, type SunlightArtSource } from "./sunlightArt";

export interface SunlightTextureFrameLike {
  readonly name?: string;
  readonly source?: { readonly image?: CanvasImageSource | null } | null;
  readonly cutX?: number;
  readonly cutY?: number;
}

export interface SunlightTextureLike {
  readonly key?: string;
  readonly frames?: Record<string, SunlightTextureFrameLike | undefined>;
  readonly source?: ReadonlyArray<{ readonly image?: CanvasImageSource | null }>;
  has?(name: string): boolean;
  get?(name?: string | number): SunlightTextureFrameLike | undefined;
  getSourceImage?(name?: string | number): unknown;
}

const sources = new WeakMap<object, Map<string, SunlightArtSource>>();
const frameSources = new WeakMap<object, Map<number, SunlightArtSource>>();

/** Read a small tile canvas lazily. Large atlases are not duplicated in memory. */
export function canvasSunlightArt(image: CanvasImageSource | null | undefined, tileSize: number, tilesPerRow: number): SunlightArtSource | undefined {
  if (!image || typeof image !== "object" || typeof document === "undefined") return undefined;
  const key = `${tileSize}:${tilesPerRow}`, cached = sources.get(image)?.get(key);
  if (cached) return cached;
  const canvas = document.createElement("canvas"); canvas.width = canvas.height = tileSize;
  const context = canvas.getContext("2d", { willReadFrequently: true }); if (!context) return undefined;
  const masks = new Map<number, Uint8Array>();
  const source: SunlightArtSource = { tileMask(tile) {
    const old = masks.get(tile); if (old) return old;
    context.clearRect(0, 0, tileSize, tileSize);
    context.drawImage(image, tile % tilesPerRow * tileSize, Math.floor(tile / tilesPerRow) * tileSize,
      tileSize, tileSize, 0, 0, tileSize, tileSize);
    const mask = rasterSunlightArt(context.getImageData(0, 0, tileSize, tileSize), tileSize, 1).tileMask(0)!;
    masks.set(tile, mask); return mask;
  } };
  const entries = sources.get(image) ?? new Map<string, SunlightArtSource>(); entries.set(key, source); sources.set(image, entries);
  return source;
}

/**
 * Safely build a SunlightArtSource from a Phaser texture.
 * Multi-band / grafted tileset textures (`scene.textures.create(key, bands)`) omit `"__BASE"`,
 * so calling `texture.getSourceImage()` throws `Cannot read properties of undefined (reading 'source')`.
 * When `"__BASE"` is absent or multiple bands exist, read each tile lazily from its registered frame.
 */
export function textureSunlightArt(
  texture: SunlightTextureLike | null | undefined,
  tileSize: number,
  tilesPerRow: number,
): SunlightArtSource | undefined {
  if (!texture || typeof texture !== "object" || texture.key === "__MISSING") return undefined;
  const bandCount = Array.isArray(texture.source) ? texture.source.length : 0;
  const baseImage = texture.frames?.["__BASE"]?.source?.image;
  if (bandCount <= 1 && baseImage) {
    return canvasSunlightArt(baseImage, tileSize, tilesPerRow);
  }
  if (bandCount <= 1 && !texture.frames && typeof texture.getSourceImage === "function") {
    try {
      return canvasSunlightArt(texture.getSourceImage() as CanvasImageSource | null | undefined, tileSize, tilesPerRow);
    } catch {
      return undefined;
    }
  }
  if ((!texture.frames && typeof texture.get !== "function") || typeof document === "undefined") return undefined;
  const cached = frameSources.get(texture)?.get(tileSize);
  if (cached) return cached;
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = tileSize;
  const context = canvas.getContext("2d", { willReadFrequently: true });
  if (!context) return undefined;
  const masks = new Map<number, Uint8Array | null>();
  const source: SunlightArtSource = {
    tileMask(tile) {
      if (masks.has(tile)) return masks.get(tile) ?? null;
      const tileName = `tile_${tile}`;
      const canGetTile = typeof texture.get === "function" && (typeof texture.has !== "function" || texture.has(tileName));
      const rawFrame = canGetTile ? texture.get!(tileName) : undefined;
      const validGetFrame = rawFrame && rawFrame.source?.image && (!rawFrame.name || rawFrame.name === tileName)
        ? rawFrame
        : undefined;
      const frame =
        validGetFrame
        ?? texture.frames?.[tileName]
        ?? texture.frames?.[String(tile)];
      const image = frame?.source?.image;
      if (!image) {
        masks.set(tile, null);
        return null;
      }
      try {
        context.clearRect(0, 0, tileSize, tileSize);
        context.drawImage(image, frame.cutX ?? 0, frame.cutY ?? 0, tileSize, tileSize, 0, 0, tileSize, tileSize);
        const mask = rasterSunlightArt(context.getImageData(0, 0, tileSize, tileSize), tileSize, 1).tileMask(0);
        masks.set(tile, mask);
        return mask;
      } catch {
        masks.set(tile, null);
        return null;
      }
    },
  };
  const entries = frameSources.get(texture) ?? new Map<number, SunlightArtSource>();
  entries.set(tileSize, source);
  frameSources.set(texture, entries);
  return source;
}
