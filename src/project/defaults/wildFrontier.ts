// 야생의 대지 · 오픈월드 판타지 (wild_frontier) 번들 칩셋 —
// Fable-City 잠금 팔레트 기반 Carbon Medium 3/4 45° 석회암 고원 절벽·시커 사당/타워/가디언·
// 하이랄 마구간·아칼라 단풍/고목/설원·몬스터 해골 요새·다리/뗏목·대요정의 샘·코록/사당 퍼즐 시트.
import sheet from "@/assets/wildFrontierSheet.json" with { type: "json" };
import { bundledJson } from "./bundledJson";
const data = () => bundledJson("wildFrontierTileset");
import references from "@/assets/wildFrontierReferences.json" with { type: "json" };
import type { AutotileGroup, PassFlag, StructureKitDef, TileAiMetadata, TileGroupMetadata, TilesetDef } from "../types";
import type { TilesetReferenceCategory } from "../tilesetReferences";
import { settleThemeBundleTail, type RelocationProject } from "./localTailRelocation";

export const WILD_FRONTIER_ID = "wild_frontier";
export const WILD_FRONTIER_TEXTURE = "tex_wild_frontier";
export const WILD_FRONTIER_FAMILY = "oprn-wild-frontier";
export const WILD_FRONTIER_COUNT: number = sheet.count;
export const WILD_FRONTIER_TILES_PER_ROW: number = sheet.tilesPerRow;
export const WILD_FRONTIER_PREFIX = "wf-";
const REFERENCES = references as unknown as TilesetReferenceCategory[];

const isOwned = (id: string): boolean => id.startsWith(WILD_FRONTIER_PREFIX) || id.startsWith("wf:");

export function wildFrontierBundledReferenceDocuments(): TilesetReferenceCategory[] {
  return structuredClone(REFERENCES);
}

export function createWildFrontierTileset(): TilesetDef {
  return {
    id: WILD_FRONTIER_ID,
    name: data().name,
    image: { type: "bundled", id: WILD_FRONTIER_TEXTURE },
    kind: "custom",
    family: WILD_FRONTIER_FAMILY,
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
    referenceDocuments: wildFrontierBundledReferenceDocuments(),
  };
}

export function isWildFrontierTileset(tileset: Pick<TilesetDef, "image"> | undefined): boolean {
  return tileset?.image.type === "bundled" && tileset.image.id === WILD_FRONTIER_TEXTURE;
}

export function ensureWildFrontierReferences(tileset: TilesetDef): boolean {
  if (tileset.id !== WILD_FRONTIER_ID || !isWildFrontierTileset(tileset) || tileset.referenceSourceTilesetId) return false;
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

export function ensureWildFrontierTileset(tileset: TilesetDef, project?: RelocationProject): boolean {
  if (tileset.id !== WILD_FRONTIER_ID || !isWildFrontierTileset(tileset)) return false;
  let changed = false;
  if (tileset.family !== WILD_FRONTIER_FAMILY) { tileset.family = WILD_FRONTIER_FAMILY; changed = true; }
  if (tileset.tilesPerRow === sheet.tilesPerRow) {
    const tail = settleThemeBundleTail(tileset, project, { count: sheet.count, fresh: createWildFrontierTileset, owned: isOwned, signature: shapeSignature, bundleSignature: bundleShape });
    if (tail !== undefined) return tail || changed;
    if (tileset.count > sheet.count) return changed;
    if (tileset.count === sheet.count && shapeSignature(tileset) === bundleShape()) return changed;
    const fresh = createWildFrontierTileset();
    const authoredKits = (tileset.structureKits ?? []).filter((kit) => !isOwned(kit.id));
    const authoredAutotiles = (tileset.autotileGroups ?? []).filter((group) => !isOwned(group.id));
    for (const key of ["count", "passability", "priority", "terrain", "tileMeta", "tileGroups", "animationStrips"] as const) {
      (tileset as unknown as Record<string, unknown>)[key] = fresh[key];
    }
    tileset.autotileGroups = [...(fresh.autotileGroups ?? []), ...authoredAutotiles];
    tileset.structureKits = [...(fresh.structureKits ?? []), ...authoredKits];
    return true;
  }
  const fresh = createWildFrontierTileset();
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
