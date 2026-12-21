import groundDecalCatalogJson from "@/assets/groundDecalCatalog.json";
import type { GroundDecalCategory, GroundDecalDef } from "./groundDecals";

export const GROUND_DECAL_ATLAS_TEXTURE_KEY = "__oprn_ground_decal_atlas__";
export const GROUND_DECAL_ATLAS_IMAGE_PATH: string = groundDecalCatalogJson.imagePath;
export const GROUND_DECAL_ATLAS_WIDTH: number = groundDecalCatalogJson.atlasWidth;
export const GROUND_DECAL_ATLAS_HEIGHT: number = groundDecalCatalogJson.atlasHeight;

export const GROUND_DECAL_CATALOG: readonly GroundDecalDef[] =
  groundDecalCatalogJson.decals as readonly GroundDecalDef[];

const DECALS_BY_ID = new Map<string, GroundDecalDef>(
  GROUND_DECAL_CATALOG.map((d) => [d.id, d]),
);

export function getGroundDecalDef(decalId: string): GroundDecalDef | undefined {
  return DECALS_BY_ID.get(decalId);
}

export function groundDecalsByCategory(category: GroundDecalCategory): readonly GroundDecalDef[] {
  return GROUND_DECAL_CATALOG.filter((d) => d.category === category);
}

function normalizeQuery(text: string): string {
  return text.trim().toLowerCase().replace(/[\s_-]+/g, "");
}

/** Resolve a decal by exact id, Korean/English name, or alias. */
export function resolveGroundDecal(query: string): GroundDecalDef | undefined {
  const direct = DECALS_BY_ID.get(query.trim());
  if (direct) return direct;
  const q = normalizeQuery(query);
  if (!q) return undefined;
  for (const d of GROUND_DECAL_CATALOG) {
    if (normalizeQuery(d.id) === q || normalizeQuery(d.ko) === q || normalizeQuery(d.en) === q) {
      return d;
    }
    if (d.aliases.some((a) => normalizeQuery(a) === q)) return d;
  }
  for (const d of GROUND_DECAL_CATALOG) {
    if (
      normalizeQuery(d.ko).includes(q)
      || normalizeQuery(d.en).includes(q)
      || d.aliases.some((a) => normalizeQuery(a).includes(q))
    ) {
      return d;
    }
  }
  return undefined;
}
