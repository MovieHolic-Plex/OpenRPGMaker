import type { GameMap } from "@/project/types";
import {
  GROUND_DECAL_ATLAS_IMAGE_PATH,
  GROUND_DECAL_ATLAS_TEXTURE_KEY,
  GROUND_DECAL_CATALOG,
  getGroundDecalDef,
} from "@/project/groundDecalCatalog";

export interface DecalSpriteObject {
  setOrigin(x: number, y: number): unknown;
  setFlip?(x: boolean, y: boolean): unknown;
  setAlpha?(value: number): unknown;
  setDepth?(depth: number): unknown;
}

export interface DecalContainerLike {
  removeAll(destroyChild?: boolean): unknown;
  add(child: unknown): unknown;
}

interface DecalTextureLike {
  has?(frame: string): boolean;
  add?(name: string, sourceIndex: number, x: number, y: number, width: number, height: number): unknown;
}

interface DecalTextureManagerLike {
  exists?(key: string): boolean;
  get?(key: string): DecalTextureLike | undefined;
  addImage?(key: string, source: HTMLImageElement): DecalTextureLike | null | undefined;
}

export interface GroundDecalSceneLike {
  readonly textures?: DecalTextureManagerLike;
  readonly add: {
    image(x: number, y: number, texture: string, frame?: string | number): DecalSpriteObject;
  };
}

const pendingCallbacks = new WeakMap<object, Set<() => void>>();
const loadingStarted = new WeakSet<object>();

function registerFrames(texture: DecalTextureLike | undefined): void {
  if (!texture || typeof texture.add !== "function") return;
  for (const def of GROUND_DECAL_CATALOG) {
    if (texture.has?.(def.id)) continue;
    texture.add(def.id, 0, def.x, def.y, def.w, def.h);
  }
}

/**
 * Ensures the shared ground-decal atlas texture & all 36 named frames exist in `scene.textures`.
 * Returns `true` when ready for immediate drawing, or `false` while loading asynchronously
 * (invoking `onReady` once the PNG finishes loading).
 */
export function ensureGroundDecalAtlas(
  scene: GroundDecalSceneLike,
  onReady?: () => void,
): boolean {
  const tm = scene.textures;
  if (!tm || typeof tm.exists !== "function") return false;
  if (tm.exists(GROUND_DECAL_ATLAS_TEXTURE_KEY)) {
    registerFrames(tm.get?.(GROUND_DECAL_ATLAS_TEXTURE_KEY));
    return true;
  }
  if (typeof Image === "undefined" || typeof tm.addImage !== "function") return false;
  if (onReady) {
    let set = pendingCallbacks.get(tm);
    if (!set) {
      set = new Set();
      pendingCallbacks.set(tm, set);
    }
    set.add(onReady);
  }
  if (loadingStarted.has(tm)) return false;
  loadingStarted.add(tm);

  const img = new Image();
  img.crossOrigin = "anonymous";
  img.onload = () => {
    try {
      if (!tm.exists?.(GROUND_DECAL_ATLAS_TEXTURE_KEY)) {
        const tex = tm.addImage?.(GROUND_DECAL_ATLAS_TEXTURE_KEY, img);
        registerFrames(tex ?? tm.get?.(GROUND_DECAL_ATLAS_TEXTURE_KEY));
      } else {
        registerFrames(tm.get?.(GROUND_DECAL_ATLAS_TEXTURE_KEY));
      }
      const cbs = pendingCallbacks.get(tm);
      pendingCallbacks.delete(tm);
      if (cbs) {
        for (const cb of cbs) cb();
      }
    } catch {
      // Scene may already be destroyed while image was in flight.
    }
  };
  img.onerror = () => {
    pendingCallbacks.delete(tm);
    loadingStarted.delete(tm);
  };
  img.src = GROUND_DECAL_ATLAS_IMAGE_PATH;
  return false;
}

/**
 * Renders `map.groundDecals` at exact free pixel coordinates `(x, y)` inside `container`.
 * Safe to call repeatedly: clears previous decal sprites first, and cleanly no-ops on maps
 * without decals (zero overhead on existing maps).
 */
export function renderGroundDecalsIntoContainer(
  scene: GroundDecalSceneLike,
  container: DecalContainerLike | null | undefined,
  map: Pick<GameMap, "groundDecals"> | undefined,
  onAtlasReady?: () => void,
): number {
  if (!container) return 0;
  container.removeAll(true);
  const decals = map?.groundDecals;
  if (!decals || decals.length === 0) return 0;
  if (!ensureGroundDecalAtlas(scene, onAtlasReady)) return 0;

  const ordered = decals
    .map((decal, index) => ({ decal, index }))
    .sort((a, b) => ((a.decal.zOrder ?? 0) - (b.decal.zOrder ?? 0)) || (a.index - b.index));

  let drawn = 0;
  for (const { decal } of ordered) {
    const def = getGroundDecalDef(decal.decalId);
    if (!def) continue;
    const sprite = scene.add.image(decal.x, decal.y, GROUND_DECAL_ATLAS_TEXTURE_KEY, def.id);
    sprite.setOrigin(0, 0);
    if (decal.flipX || decal.flipY) sprite.setFlip?.(Boolean(decal.flipX), Boolean(decal.flipY));
    const alpha = decal.alpha ?? def.defaultAlpha;
    if (alpha !== undefined && alpha < 1) sprite.setAlpha?.(alpha);
    container.add(sprite);
    drawn += 1;
  }
  return drawn;
}
