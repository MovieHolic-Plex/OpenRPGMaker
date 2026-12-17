import { store } from "@/project/store";
import type { MapId } from "@/project/types";
import {
  GROUND_TINT_PRESETS,
  generateGroundTintZones,
  type GroundTintBiome,
  type GroundTintPreset,
  type GroundTintZone,
} from "@/project/groundTintZones";

/** Add a single macro ground light/shade/moisture tint zone (undoable). */
export function addGroundTintZone(
  mapId: MapId,
  zone: Omit<GroundTintZone, "id" | "color" | "alpha"> & {
    id?: string;
    preset?: GroundTintPreset;
    color?: string;
    alpha?: number;
  },
): GroundTintZone | null {
  const spec = zone.preset ? GROUND_TINT_PRESETS[zone.preset] : undefined;
  const placed: GroundTintZone = {
    id: zone.id?.trim() || `gt_${Date.now().toString(36)}_${Math.round(zone.x)}_${Math.round(zone.y)}`,
    x: Math.round(zone.x),
    y: Math.round(zone.y),
    rx: Math.max(24, Math.min(384, Math.round(zone.rx))),
    ry: Math.max(24, Math.min(384, Math.round(zone.ry))),
    color: (zone.color ?? spec?.color ?? "#222638").toLowerCase(),
    alpha: Math.max(0.04, Math.min(0.45, Math.round((zone.alpha ?? spec?.defaultAlpha ?? 0.22) * 100) / 100)),
    ...(zone.preset ? { preset: zone.preset } : {}),
    ...(zone.seed ? { seed: Math.round(zone.seed) } : {}),
  };
  store.update((p) => {
    const m = p.maps[mapId];
    if (!m) return;
    m.groundTintZones = [...(m.groundTintZones ?? []), placed];
  }, { label: "지면 매크로 음영 추가", scope: "map", mapId });
  return placed;
}

/** Remove one macro tint zone by id. */
export function removeGroundTintZone(mapId: MapId, zoneId: string): boolean {
  let removed = false;
  store.update((p) => {
    const m = p.maps[mapId];
    if (!m?.groundTintZones?.length) return;
    const next = m.groundTintZones.filter((z) => z.id !== zoneId);
    if (next.length === m.groundTintZones.length) return;
    removed = true;
    if (next.length > 0) m.groundTintZones = next;
    else delete m.groundTintZones;
  }, { label: "지면 매크로 음영 삭제", scope: "map", mapId });
  return removed;
}

/** Clear all macro tint zones on a map. */
export function clearGroundTintZones(mapId: MapId): void {
  store.update((p) => {
    const m = p.maps[mapId];
    if (!m?.groundTintZones?.length) return;
    delete m.groundTintZones;
  }, { label: "지면 매크로 음영 비우기", scope: "map", mapId });
}

export interface ApplyGroundTintAtmosphereOptions {
  readonly biome: GroundTintBiome;
  readonly seed?: number;
  readonly intensity?: number;
  readonly replaceExisting?: boolean;
}

/**
 * Generates and applies biome-calibrated macro ground light/shade/moisture zones
 * across the entire map to break 16×16 floor tile repetition.
 */
export function applyGroundTintAtmosphere(
  mapId: MapId,
  opts: ApplyGroundTintAtmosphereOptions,
): GroundTintZone[] {
  const map = store.getCurrent().maps[mapId];
  if (!map) return [];
  const generated = generateGroundTintZones({
    biome: opts.biome,
    mapWidthCells: map.width,
    mapHeightCells: map.height,
    tileSize: map.tileSize || 16,
    seed: opts.seed,
    intensity: opts.intensity,
  });
  store.update((p) => {
    const m = p.maps[mapId];
    if (!m) return;
    const merged = opts.replaceExisting === false
      ? [...(m.groundTintZones ?? []), ...generated]
      : generated;
    if (merged.length > 0) m.groundTintZones = merged;
    else delete m.groundTintZones;
  }, { label: "지면 매크로 명암 자동 생성", scope: "map", mapId });
  return generated;
}
