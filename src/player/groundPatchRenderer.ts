import type { GameMap } from "@/project/types";
import {
  GROUND_PATCH_SURFACE_ATLAS_PATH,
  groundPatchesSignature,
  rasterizeGroundPatches,
} from "@/project/groundPatches";

export interface GroundPatchSpriteLike {
  setOrigin(x: number, y: number): unknown;
}

export interface GroundPatchContainerLike {
  removeAll(destroyChild?: boolean): unknown;
  add(child: unknown): unknown;
}

interface GroundPatchCanvasTextureLike {
  readonly context?: CanvasRenderingContext2D | null;
  readonly canvas?: HTMLCanvasElement;
  refresh?(): unknown;
}

interface GroundPatchTextureManagerLike {
  exists?(key: string): boolean;
  remove?(key: string): unknown;
  createCanvas?(key: string, width: number, height: number): GroundPatchCanvasTextureLike | null | undefined;
}

export interface GroundPatchSceneLike {
  readonly textures?: GroundPatchTextureManagerLike;
  readonly add: {
    image(x: number, y: number, texture: string): GroundPatchSpriteLike;
  };
}

interface DecodedSurfaceAtlas {
  readonly width: number;
  readonly height: number;
  readonly data: Uint8ClampedArray;
}

interface CachedPatchTexture {
  readonly key: string;
  readonly signature: string;
}

let decodedAtlas: DecodedSurfaceAtlas | null = null;
let atlasLoading = false;
const pendingAtlasCallbacks = new Set<() => void>();
const containerPatchCache = new WeakMap<object, CachedPatchTexture>();
let nextPatchTexId = 1;

function ensureSurfaceAtlasPixels(onReady?: () => void): DecodedSurfaceAtlas | null {
  if (decodedAtlas) return decodedAtlas;
  if (typeof Image === "undefined" || typeof document === "undefined") return null;
  if (onReady) pendingAtlasCallbacks.add(onReady);
  if (atlasLoading) return null;
  atlasLoading = true;

  const img = new Image();
  img.crossOrigin = "anonymous";
  img.onload = () => {
    try {
      const canvas = document.createElement("canvas");
      canvas.width = img.naturalWidth || img.width;
      canvas.height = img.naturalHeight || img.height;
      const ctx = canvas.getContext("2d");
      if (ctx) {
        ctx.drawImage(img, 0, 0);
        const imgData = ctx.getImageData(0, 0, canvas.width, canvas.height);
        decodedAtlas = {
          width: canvas.width,
          height: canvas.height,
          data: new Uint8ClampedArray(imgData.data),
        };
      }
      const cbs = Array.from(pendingAtlasCallbacks);
      pendingAtlasCallbacks.clear();
      for (const cb of cbs) cb();
    } catch {
      atlasLoading = false;
      pendingAtlasCallbacks.clear();
    }
  };
  img.onerror = () => {
    atlasLoading = false;
    pendingAtlasCallbacks.clear();
  };
  img.src = GROUND_PATCH_SURFACE_ATLAS_PATH;
  return null;
}

/**
 * Renders `map.groundPatches` onto a single signature-cached 1:1 pixel Phaser CanvasTexture.
 * Zero overhead on maps without `groundPatches`.
 */
export function renderGroundPatchesIntoContainer(
  scene: GroundPatchSceneLike,
  container: GroundPatchContainerLike | null | undefined,
  map: Pick<GameMap, "id" | "width" | "height" | "tileSize" | "groundPatches"> | undefined,
  onAtlasReady?: () => void,
): number {
  if (!container) return 0;
  container.removeAll(true);

  const patches = map?.groundPatches;
  const tm = scene.textures;
  const prev = containerPatchCache.get(container);

  if (!patches || patches.length === 0 || !map) {
    if (prev && tm?.exists?.(prev.key)) tm.remove?.(prev.key);
    containerPatchCache.delete(container);
    return 0;
  }

  const atlas = ensureSurfaceAtlasPixels(onAtlasReady);
  if (!atlas || !tm || typeof tm.createCanvas !== "function") return 0;

  const tileSize = map.tileSize || 16;
  const widthPx = Math.max(tileSize, map.width * tileSize);
  const heightPx = Math.max(tileSize, map.height * tileSize);
  const sig = `${widthPx}x${heightPx}|${groundPatchesSignature(patches)}`;

  let texKey: string;
  if (prev && prev.signature === sig && tm.exists?.(prev.key)) {
    texKey = prev.key;
  } else {
    if (prev && tm.exists?.(prev.key)) tm.remove?.(prev.key);
    texKey = `__oprn_ground_patch_${nextPatchTexId++}__`;
    const { width, height, data } = rasterizeGroundPatches(
      patches,
      widthPx,
      heightPx,
      atlas.data,
      atlas.width,
      atlas.height,
    );
    const canvasTex = tm.createCanvas(texKey, width, height);
    if (!canvasTex) return 0;
    const ctx = canvasTex.context ?? canvasTex.canvas?.getContext("2d");
    if (ctx && typeof ImageData !== "undefined") {
      ctx.putImageData(new ImageData(new Uint8ClampedArray(data), width, height), 0, 0);
    }
    canvasTex.refresh?.();
    containerPatchCache.set(container, { key: texKey, signature: sig });
  }

  const img = scene.add.image(0, 0, texKey);
  img.setOrigin(0, 0);
  container.add(img);
  return patches.length;
}
