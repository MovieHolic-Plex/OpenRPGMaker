import type { GameMap } from "@/project/types";
import { groundTintZonesSignature, rasterizeGroundTintZones } from "@/project/groundTintZones";

export interface GroundTintSpriteLike {
  setOrigin(x: number, y: number): unknown;
  setDisplaySize?(w: number, h: number): unknown;
  setScale?(x: number, y?: number): unknown;
}

export interface GroundTintContainerLike {
  removeAll(destroyChild?: boolean): unknown;
  add(child: unknown): unknown;
}

interface GroundTintCanvasTextureLike {
  readonly context?: CanvasRenderingContext2D | null;
  readonly canvas?: HTMLCanvasElement;
  refresh?(): unknown;
}

interface GroundTintTextureManagerLike {
  exists?(key: string): boolean;
  remove?(key: string): unknown;
  createCanvas?(key: string, width: number, height: number): GroundTintCanvasTextureLike | null | undefined;
}

export interface GroundTintSceneLike {
  readonly textures?: GroundTintTextureManagerLike;
  readonly add: {
    image(x: number, y: number, texture: string): GroundTintSpriteLike;
  };
}

interface CachedTintTexture {
  readonly key: string;
  readonly signature: string;
}

const sceneTintCache = new WeakMap<object, CachedTintTexture>();
let nextCacheId = 1;

/**
 * Renders `map.groundTintZones` onto a single cached Phaser CanvasTexture inside `container`.
 *
 * - Strictly zero overhead on maps without `groundTintZones` (clears container & removes stale texture).
 * - Rasterizes at half-native resolution (2×2 pixel blocks) and scales with nearest-neighbor so it
 *   stays super fast (<2ms even on 80×60 maps) and visually crisp with 16-bit pixel art.
 */
export function renderGroundTintZonesIntoContainer(
  scene: GroundTintSceneLike,
  container: GroundTintContainerLike | null | undefined,
  map: Pick<GameMap, "id" | "width" | "height" | "tileSize" | "groundTintZones"> | undefined,
): number {
  if (!container) return 0;
  container.removeAll(true);

  const zones = map?.groundTintZones;
  const tm = scene.textures;
  const prev = sceneTintCache.get(container);

  if (!zones || zones.length === 0 || !map) {
    if (prev && tm?.exists?.(prev.key)) tm.remove?.(prev.key);
    sceneTintCache.delete(container);
    return 0;
  }

  const tileSize = map.tileSize || 16;
  const widthPx = Math.max(tileSize, map.width * tileSize);
  const heightPx = Math.max(tileSize, map.height * tileSize);
  const sig = `${widthPx}x${heightPx}|${groundTintZonesSignature(zones)}`;

  if (!tm || typeof tm.createCanvas !== "function") return 0;

  let texKey: string;
  if (prev && prev.signature === sig && tm.exists?.(prev.key)) {
    texKey = prev.key;
  } else {
    if (prev && tm.exists?.(prev.key)) tm.remove?.(prev.key);
    texKey = `__oprn_ground_tint_${nextCacheId++}__`;
    // Adaptive divisor: 2x blocks for normal maps, 4x for huge maps (>1024px) to stay <2ms
    const divisor = Math.max(widthPx, heightPx) > 1024 ? 4 : 2;
    const { width, height, data } = rasterizeGroundTintZones(zones, widthPx, heightPx, divisor);
    const canvasTex = tm.createCanvas(texKey, width, height);
    if (!canvasTex) return 0;
    const ctx = canvasTex.context ?? canvasTex.canvas?.getContext("2d");
    if (ctx && typeof ImageData !== "undefined") {
      const imgData = new ImageData(new Uint8ClampedArray(data), width, height);
      ctx.putImageData(imgData, 0, 0);
    }
    canvasTex.refresh?.();
    sceneTintCache.set(container, { key: texKey, signature: sig });
  }

  const img = scene.add.image(0, 0, texKey);
  img.setOrigin(0, 0);
  if (typeof img.setDisplaySize === "function") {
    img.setDisplaySize(widthPx, heightPx);
  }
  container.add(img);
  return zones.length;
}
