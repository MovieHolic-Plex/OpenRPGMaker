// 농장·목장 힐링 라이프 (farm_valley) 번들 칩셋 — Fable-City 잠금 팔레트 기반 Carbon Medium 3/4 농가·외양간·사일로·풍차·온실·직판장·양조장·작물·과수·트랙터·실내 가구 시트.
import sheet from "@/assets/farmValleySheet.json" with { type: "json" };
import { bundledJson } from "./bundledJson";
const data = () => bundledJson("farmValleyTileset");
import references from "@/assets/farmValleyReferences.json" with { type: "json" };
import type { AutotileGroup, PassFlag, StructureKitDef, TileAiMetadata, TileGroupMetadata, TilesetDef } from "../types";
import type { TilesetReferenceCategory } from "../tilesetReferences";
import { settleThemeBundleTail, type RelocationProject } from "./localTailRelocation";

export const FARM_VALLEY_ID = "farm_valley";
export const FARM_VALLEY_TEXTURE = "tex_farm_valley";
export const FARM_VALLEY_FAMILY = "oprn-farm";
export const FARM_VALLEY_COUNT: number = sheet.count;
export const FARM_VALLEY_TILES_PER_ROW: number = sheet.tilesPerRow;
export const FARM_VALLEY_PREFIX = "fm-";
const REFERENCES = references as unknown as TilesetReferenceCategory[];

const isOwned = (id: string): boolean => id.startsWith(FARM_VALLEY_PREFIX) || id.startsWith("fm:");

export function farmValleyBundledReferenceDocuments(): TilesetReferenceCategory[] {
  return structuredClone(REFERENCES);
}

export function createFarmValleyTileset(): TilesetDef {
  return {
    id: FARM_VALLEY_ID,
    name: data().name,
    image: { type: "bundled", id: FARM_VALLEY_TEXTURE },
    kind: "custom",
    family: FARM_VALLEY_FAMILY,
    tileSize: data().tileSize,
    tilesPerRow: sheet.tilesPerRow,
    count: sheet.count,
    passability: structuredClone(data().passability) as PassFlag[],
    priority: [...data().priority] as ("lower" | "upper")[],
    terrain: [...data().terrain],
    tileMeta: structuredClone(data().tileMeta) as TileAiMetadata[],
    tileGroups: structuredClone(data().tileGroups) as unknown as TileGroupMetadata[],
    autotileGroups: structuredClone(data().autotileGroups) as unknown as AutotileGroup[],
    animationStrips: structuredClone(data().animationStrips),
    structureKits: structuredClone(data().structureKits) as unknown as StructureKitDef[],
    referenceDocuments: farmValleyBundledReferenceDocuments(),
    roomKit: { builtin: FARM_VALLEY_ID },
  };
}

export function isFarmValleyTileset(tileset: Pick<TilesetDef, "image"> | undefined): boolean {
  return tileset?.image.type === "bundled" && tileset.image.id === FARM_VALLEY_TEXTURE;
}

export function ensureFarmValleyReferences(tileset: TilesetDef): boolean {
  if (tileset.id !== FARM_VALLEY_ID || !isFarmValleyTileset(tileset) || tileset.referenceSourceTilesetId) return false;
  const cats = [...(tileset.referenceDocuments ?? [])];
  let changed = false;
  for (const shipped of REFERENCES) {
    const i = cats.findIndex((existing) => existing.id === shipped.id);
    if (i < 0) { cats.push(structuredClone(shipped)); changed = true; continue; }
    const cur = cats[i]!;
    const next = {
      ...cur,
      name: shipped.name,
      description: shipped.description,
      documents: [...(cur.documents ?? []).filter((doc) => !isOwned(doc.id)), ...shipped.documents],
      images: [...(cur.images ?? []).filter((image) => !isOwned(image.id)), ...shipped.images],
    } as TilesetReferenceCategory;
    if (JSON.stringify(next) !== JSON.stringify(cur)) { cats[i] = structuredClone(next); changed = true; }
  }
  if (changed) tileset.referenceDocuments = cats;
  return changed;
}

function layerSignature(t: Pick<TilesetDef, "priority" | "passability" | "tileMeta">): string {
  let out = "";
  for (let i = 0; i < t.priority.length; i++) {
    const m = t.tileMeta?.[i];
    out += (t.priority[i] === "upper" ? "u" : "l") + (t.passability[i]?.up ? "1" : "0") + (m?.defaultLayer === "upper" ? "U" : m?.defaultLayer === "lower" ? "L" : "-") + (m?.locked ? "k" : "");
  }
  return out;
}

function shapeSignature(t: Pick<TilesetDef, "priority" | "passability" | "tileMeta" | "tileGroups" | "autotileGroups" | "animationStrips" | "structureKits">): string {
  const ownedAutotiles = (t.autotileGroups ?? []).filter((group) => isOwned(group.id)).length;
  const ownedKits = (t.structureKits ?? []).filter((kit) => isOwned(kit.id)).length;
  const groupLayers = (t.tileGroups ?? []).map((group) => {
    const g = group as { defaultLayer?: string; layerHome?: string };
    return `${(g.defaultLayer ?? "-")[0]}${(g.layerHome ?? "-")[0]}`;
  }).join("");
  return `${layerSignature(t)}|${t.tileGroups?.length ?? 0}|${groupLayers}|${ownedAutotiles}|${t.animationStrips?.length ?? 0}|${ownedKits}`;
}

let bundledShape: string | undefined;
function bundleShape(): string {
  return bundledShape ??= shapeSignature({
    priority: data().priority as ("lower" | "upper")[],
    passability: data().passability as PassFlag[],
    tileMeta: data().tileMeta as TileAiMetadata[],
    tileGroups: data().tileGroups as unknown as TileGroupMetadata[],
    autotileGroups: data().autotileGroups as unknown as AutotileGroup[],
    animationStrips: data().animationStrips,
    structureKits: data().structureKits as unknown as StructureKitDef[],
  });
}

export function ensureFarmValleyTileset(tileset: TilesetDef, project?: RelocationProject): boolean {
  if (tileset.id !== FARM_VALLEY_ID || !isFarmValleyTileset(tileset)) return false;
  let changed = false;
  if (tileset.family !== FARM_VALLEY_FAMILY) { tileset.family = FARM_VALLEY_FAMILY; changed = true; }
  if (!tileset.roomKit) { tileset.roomKit = { builtin: FARM_VALLEY_ID }; changed = true; }
  if (tileset.tilesPerRow === sheet.tilesPerRow) {
    const tail = settleThemeBundleTail(tileset, project, { count: sheet.count, fresh: createFarmValleyTileset, owned: isOwned, signature: shapeSignature, bundleSignature: bundleShape });
    if (tail !== undefined) return tail || changed;
    if (tileset.count > sheet.count) return changed;
    if (tileset.count === sheet.count && shapeSignature(tileset) === bundleShape()) return changed;
    const fresh = createFarmValleyTileset();
    const authoredKits = (tileset.structureKits ?? []).filter((kit) => !isOwned(kit.id));
    const authoredAutotiles = (tileset.autotileGroups ?? []).filter((group) => !isOwned(group.id));
    for (const key of ["count", "passability", "priority", "terrain", "tileMeta", "tileGroups", "animationStrips"] as const) {
      (tileset as unknown as Record<string, unknown>)[key] = fresh[key];
    }
    tileset.autotileGroups = [...(fresh.autotileGroups ?? []), ...authoredAutotiles];
    tileset.structureKits = [...(fresh.structureKits ?? []), ...authoredKits];
    return true;
  }
  const fresh = createFarmValleyTileset();
  tileset.count = fresh.count;
  tileset.tilesPerRow = fresh.tilesPerRow;
  tileset.passability = fresh.passability;
  tileset.priority = fresh.priority;
  tileset.terrain = fresh.terrain;
  tileset.tileMeta = fresh.tileMeta;
  tileset.tileGroups = fresh.tileGroups;
  tileset.autotileGroups = fresh.autotileGroups;
  tileset.animationStrips = fresh.animationStrips;
  tileset.structureKits = fresh.structureKits;
  return true;
}
