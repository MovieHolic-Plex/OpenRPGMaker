import { store } from "@/project/store";
import type { MapId } from "@/project/types";
import {
  getGroundPatchSurface,
  resolveGroundPatchSurface,
  type GroundPatch,
  type GroundPatchBlob,
  type GroundPatchPath,
} from "@/project/groundPatches";

/** Add an organic curved ground path or clearing blob (undoable via store history). */
export function addGroundPatch(
  mapId: MapId,
  patch: (Omit<GroundPatchPath, "id"> | Omit<GroundPatchBlob, "id">) & { id?: string },
): GroundPatch | null {
  const surf = getGroundPatchSurface(patch.surfaceId) ?? resolveGroundPatchSurface(patch.surfaceId);
  if (!surf) return null;

  const baseId = patch.id?.trim() || `gp_${Date.now().toString(36)}_${surf.id}`;
  const placed: GroundPatch = patch.kind === "path"
    ? {
        kind: "path",
        id: baseId,
        surfaceId: surf.id,
        points: patch.points.map((pt) => ({ x: Math.round(pt.x), y: Math.round(pt.y) })),
        width: Math.max(8, Math.min(64, Math.round(patch.width))),
        ...(patch.edgeRoughness !== undefined ? { edgeRoughness: patch.edgeRoughness } : {}),
        ...(patch.rimColor ? { rimColor: patch.rimColor } : {}),
        ...(patch.rimBlend !== undefined ? { rimBlend: patch.rimBlend } : {}),
        ...(patch.seed ? { seed: Math.round(patch.seed) } : {}),
        ...(patch.zOrder ? { zOrder: Math.round(patch.zOrder) } : {}),
      }
    : {
        kind: "blob",
        id: baseId,
        surfaceId: surf.id,
        x: Math.round(patch.x),
        y: Math.round(patch.y),
        rx: Math.max(14, Math.min(260, Math.round(patch.rx))),
        ry: Math.max(14, Math.min(260, Math.round(patch.ry))),
        ...(patch.edgeRoughness !== undefined ? { edgeRoughness: patch.edgeRoughness } : {}),
        ...(patch.rimColor ? { rimColor: patch.rimColor } : {}),
        ...(patch.rimBlend !== undefined ? { rimBlend: patch.rimBlend } : {}),
        ...(patch.seed ? { seed: Math.round(patch.seed) } : {}),
        ...(patch.zOrder ? { zOrder: Math.round(patch.zOrder) } : {}),
      };

  store.update((p) => {
    const m = p.maps[mapId];
    if (!m) return;
    m.groundPatches = [...(m.groundPatches ?? []), placed];
  }, { label: "유기적 지면 패치 추가", scope: "map", mapId });
  return placed;
}

/** Remove one organic ground patch by id. */
export function removeGroundPatch(mapId: MapId, patchId: string): boolean {
  let removed = false;
  store.update((p) => {
    const m = p.maps[mapId];
    if (!m?.groundPatches?.length) return;
    const next = m.groundPatches.filter((g) => g.id !== patchId);
    if (next.length === m.groundPatches.length) return;
    removed = true;
    if (next.length > 0) m.groundPatches = next;
    else delete m.groundPatches;
  }, { label: "유기적 지면 패치 삭제", scope: "map", mapId });
  return removed;
}

/** Clear all organic ground patches on a map. */
export function clearGroundPatches(mapId: MapId): void {
  store.update((p) => {
    const m = p.maps[mapId];
    if (!m?.groundPatches?.length) return;
    delete m.groundPatches;
  }, { label: "유기적 지면 패치 비우기", scope: "map", mapId });
}
