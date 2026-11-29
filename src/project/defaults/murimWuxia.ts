// 무림 강호 · 중원 협객 (murim_wuxia) 정식 번들 칩셋 — 잠긴 fable-city.json 팔레트 Carbon Medium 1-pass 야외(문파 전각·장경각·객잔·표국·무관·마교·사합원·산문·무지개다리·죽림·연무 기물)와
// 실내(널마루·청석·진홍 융단·백회 격자벽·주칠 기둥벽·태사의·비급 서가·제단·약장·칠현금·서안·침상·팔선탁·화덕)를 48열 16px 칸으로 구운 시트.
// 시트 public/assets/murim-wuxia/murim-wuxia-chipset.png, 메타 src/assets/murimWuxiaSheet.json, 정의 src/assets/murimWuxiaTileset.json,
// 방 짓기 사양 src/assets/murimWuxiaRoomSpec.json, 방 견본 src/assets/murimWuxiaRoomTemplates.json 은 scripts/content/murim-wuxia/bake_mu.py 가 굽는다.
import sheet from "@/assets/murimWuxiaSheet.json" with { type: "json" };
import { bundledJson } from "./bundledJson";
const data = () => bundledJson("murimWuxiaTileset");
import references from "@/assets/murimWuxiaReferences.json" with { type: "json" };
import type { AutotileGroup, PassFlag, StructureKitDef, TileAiMetadata, TileGroupMetadata, TilesetDef } from "../types";
import type { TilesetReferenceCategory } from "../tilesetReferences";
import { settleThemeBundleTail, type RelocationProject } from "./localTailRelocation";

export const MURIM_WUXIA_ID = "murim_wuxia";
export const MURIM_WUXIA_TEXTURE = "tex_murim_wuxia";
/** 무림 강호 칩셋 계열. */
export const MURIM_WUXIA_FAMILY = "oprn-murim";
export const MURIM_WUXIA_COUNT: number = sheet.count;
export const MURIM_WUXIA_TILES_PER_ROW: number = sheet.tilesPerRow;
/** 조립 부품·참고문서 id 머리(`mu-` 야외·실내 키트·참고문서). 번들이 소유한다. */
export const MURIM_WUXIA_PREFIX = "mu-";
const REFERENCES = references as unknown as TilesetReferenceCategory[];

const isOwned = (id: string): boolean => id.startsWith(MURIM_WUXIA_PREFIX);
const isOwnedGroup = (id: string): boolean => isOwned(id) || id.startsWith("mu:");

export function murimWuxiaBundledReferenceDocuments(): TilesetReferenceCategory[] {
  return structuredClone(REFERENCES);
}

export function createMurimWuxiaTileset(): TilesetDef {
  return {
    id: MURIM_WUXIA_ID,
    name: data().name,
    image: { type: "bundled", id: MURIM_WUXIA_TEXTURE },
    kind: "custom",
    family: MURIM_WUXIA_FAMILY,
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
    referenceDocuments: murimWuxiaBundledReferenceDocuments(),
    roomKit: { builtin: MURIM_WUXIA_ID },
  };
}

export function isMurimWuxiaTileset(tileset: Pick<TilesetDef, "image"> | undefined): boolean {
  return tileset?.image.type === "bundled" && tileset.image.id === MURIM_WUXIA_TEXTURE;
}

export function ensureMurimWuxiaReferences(tileset: TilesetDef): boolean {
  if (tileset.id !== MURIM_WUXIA_ID || !isMurimWuxiaTileset(tileset) || tileset.referenceSourceTilesetId) return false;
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
  const ownedGroups = (t.tileGroups ?? []).filter((group) => isOwnedGroup(group.id));
  const ownedAutotiles = (t.autotileGroups ?? []).filter((group) => isOwned(group.id)).length;
  const ownedKits = (t.structureKits ?? []).filter((kit) => isOwned(kit.id)).length;
  const groupLayers = ownedGroups.map((group) => {
    const g = group as { defaultLayer?: string; layerHome?: string };
    return `${(g.defaultLayer ?? "-")[0]}${(g.layerHome ?? "-")[0]}`;
  }).join("");
  return `${layerSignature(t)}|${ownedGroups.length}|${groupLayers}|${ownedAutotiles}|${t.animationStrips?.length ?? 0}|${ownedKits}`;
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

export function ensureMurimWuxiaTileset(tileset: TilesetDef, project?: RelocationProject): boolean {
  if (tileset.id !== MURIM_WUXIA_ID || !isMurimWuxiaTileset(tileset)) return false;
  let changed = false;
  if (tileset.family !== MURIM_WUXIA_FAMILY) { tileset.family = MURIM_WUXIA_FAMILY; changed = true; }
  if (!tileset.roomKit) { tileset.roomKit = { builtin: MURIM_WUXIA_ID }; changed = true; }
  if (tileset.tilesPerRow === sheet.tilesPerRow) {
    const tail = settleThemeBundleTail(tileset, project, { count: sheet.count, fresh: createMurimWuxiaTileset, owned: isOwned, signature: shapeSignature, bundleSignature: bundleShape });
    if (tail !== undefined) return tail || changed;
    if (tileset.count > sheet.count) return changed;
    if (tileset.count === sheet.count && shapeSignature(tileset) === bundleShape()) return changed;
    const fresh = createMurimWuxiaTileset();
    const shippedGroupIds = new Set((fresh.tileGroups ?? []).map((group) => group.id));
    const authoredGroups = (tileset.tileGroups ?? []).filter((group) => !shippedGroupIds.has(group.id) && !isOwnedGroup(group.id));
    const authoredKits = (tileset.structureKits ?? []).filter((kit) => !isOwned(kit.id));
    const authoredAutotiles = (tileset.autotileGroups ?? []).filter((group) => !isOwned(group.id));
    for (const key of ["count", "passability", "priority", "terrain", "tileMeta", "animationStrips"] as const) {
      (tileset as unknown as Record<string, unknown>)[key] = fresh[key];
    }
    tileset.tileGroups = [...(fresh.tileGroups ?? []), ...authoredGroups];
    tileset.autotileGroups = [...(fresh.autotileGroups ?? []), ...authoredAutotiles];
    tileset.structureKits = [...(fresh.structureKits ?? []), ...authoredKits];
    return true;
  }
  const fresh = createMurimWuxiaTileset();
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
