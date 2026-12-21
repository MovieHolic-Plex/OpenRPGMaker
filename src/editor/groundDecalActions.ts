import { store } from "@/project/store";
import type { MapId, PassFlag } from "@/project/types";
import {
  scatterGroundDecals,
  type GroundDecal,
  type GroundDecalCategory,
} from "@/project/groundDecals";
import {
  GROUND_DECAL_CATALOG,
  getGroundDecalDef,
  groundDecalsByCategory,
  resolveGroundDecal,
} from "@/project/groundDecalCatalog";
import { layerTileAt } from "@/project/mapLayers";

function isPassableFlag(flag: PassFlag | undefined): boolean {
  return Boolean(flag && flag.up && flag.down && flag.left && flag.right);
}

/** Add a single free-pixel ground decal to a map (undoable via store history). */
export function addGroundDecal(
  mapId: MapId,
  decal: Omit<GroundDecal, "id"> & { id?: string },
): GroundDecal | null {
  const def = getGroundDecalDef(decal.decalId) ?? resolveGroundDecal(decal.decalId);
  if (!def) return null;
  const placed: GroundDecal = {
    id: decal.id?.trim() || `gd_${Date.now().toString(36)}_${Math.round(decal.x)}_${Math.round(decal.y)}`,
    decalId: def.id,
    x: Math.round(decal.x),
    y: Math.round(decal.y),
    ...(decal.flipX ? { flipX: true } : {}),
    ...(decal.flipY ? { flipY: true } : {}),
    ...(decal.alpha !== undefined && decal.alpha < 1 ? { alpha: decal.alpha } : {}),
    ...(decal.zOrder ? { zOrder: decal.zOrder } : {}),
  };
  store.update((p) => {
    const m = p.maps[mapId];
    if (!m) return;
    m.groundDecals = [...(m.groundDecals ?? []), placed];
  }, { label: "바닥 데칼 배치", scope: "map", mapId });
  return placed;
}

/** Remove one ground decal by id. */
export function removeGroundDecal(mapId: MapId, decalIdInstance: string): boolean {
  let removed = false;
  store.update((p) => {
    const m = p.maps[mapId];
    if (!m?.groundDecals?.length) return;
    const next = m.groundDecals.filter((d) => d.id !== decalIdInstance);
    if (next.length === m.groundDecals.length) return;
    removed = true;
    if (next.length > 0) m.groundDecals = next;
    else delete m.groundDecals;
  }, { label: "바닥 데칼 삭제", scope: "map", mapId });
  return removed;
}

/** Remove all ground decals on a map. */
export function clearGroundDecals(mapId: MapId): void {
  store.update((p) => {
    const m = p.maps[mapId];
    if (!m?.groundDecals?.length) return;
    delete m.groundDecals;
  }, { label: "바닥 데칼 비우기", scope: "map", mapId });
}

export interface ScatterMapDecalsOptions {
  readonly category?: GroundDecalCategory;
  readonly decalIds?: readonly string[];
  readonly rect?: { readonly x0: number; readonly y0: number; readonly x1: number; readonly y1: number };
  readonly minSpacingPx?: number;
  readonly maxCount?: number;
  readonly seed?: number;
  readonly replaceExisting?: boolean;
}

/**
 * Automatically scatters StarCraft/Chrono-Trigger style free-pixel ground decals
 * across walkable open floor cells of a map (never overlapping water, cliffs, walls,
 * or upper-layer furniture/objects).
 */
export function scatterGroundDecalsOnMap(
  mapId: MapId,
  opts: ScatterMapDecalsOptions = {},
): GroundDecal[] {
  const project = store.getCurrent();
  const map = project.maps[mapId];
  const ts = map ? project.tilesets[map.tilesetId] : undefined;
  if (!map || !ts) return [];

  const candidates = opts.decalIds?.length
    ? opts.decalIds
        .map((q) => getGroundDecalDef(q) ?? resolveGroundDecal(q))
        .filter((d): d is NonNullable<typeof d> => Boolean(d))
    : opts.category
      ? groundDecalsByCategory(opts.category)
      : GROUND_DECAL_CATALOG;

  if (candidates.length === 0) return [];

  const x0 = Math.max(0, opts.rect?.x0 ?? 0);
  const y0 = Math.max(0, opts.rect?.y0 ?? 0);
  const x1 = Math.min(map.width, opts.rect?.x1 ?? map.width);
  const y1 = Math.min(map.height, opts.rect?.y1 ?? map.height);
  const tileSize = map.tileSize || 16;

  const isEligibleCell = (cx: number, cy: number): boolean => {
    const idx = cy * map.width + cx;
    const t1 = layerTileAt(map, 1, idx);
    const t2 = layerTileAt(map, 2, idx);
    const t3 = layerTileAt(map, 3, idx);
    const t4 = layerTileAt(map, 4, idx);
    if (t1 < 0) return false;
    if (!isPassableFlag(ts.passability[t1])) return false;
    if (t2 >= 0 && !isPassableFlag(ts.passability[t2])) return false;
    if (t3 >= 0 || t4 >= 0) return false;
    return true;
  };

  const existing = opts.replaceExisting ? [] : (map.groundDecals ?? []);
  const added = scatterGroundDecals({
    candidates,
    x0,
    y0,
    x1,
    y1,
    isEligibleCell,
    minSpacingPx: opts.minSpacingPx,
    maxCount: opts.maxCount,
    seed: opts.seed,
    existing,
    tileSize,
  });

  if (added.length === 0 && !opts.replaceExisting) return [];
  store.update((p) => {
    const m = p.maps[mapId];
    if (!m) return;
    const merged = opts.replaceExisting ? added : [...(m.groundDecals ?? []), ...added];
    if (merged.length > 0) m.groundDecals = merged;
    else delete m.groundDecals;
  }, { label: "바닥 데칼 자동 산포", scope: "map", mapId });
  return added;
}
