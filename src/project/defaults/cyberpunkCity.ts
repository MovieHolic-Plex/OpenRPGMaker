// 사이버펑크 네온 시티 (cyberpunk_city v1) 번들 칩셋 — Fable-City 잠금 팔레트 기반 3/4 탑뷰 야외(젖은 타르막 대로·보도·골목·캣워크·광장·네온 운하,
// 34종 모듈형 부품으로 조립한 42채 진성 3/4 옥상 슬래브·파라펫 건물, 스피너 순찰차·사이버 택시·트라우마 밴·자기부상 열차·포장마차·홀로그램 토템·스카이브리지)와
// 실내(리퍼닥 클리닉·네온 나이트클럽·넷러너 벙커·메가코프 로비·구룡 캡슐합·심야 라멘바 바닥·벽·기물)를 48열 16px 칸으로 구운 시트.
// 시트 public/assets/cyberpunk-city/cyberpunk-city-chipset.png, 시트 메타 src/assets/cyberpunkCitySheet.json,
// 정의 src/assets/cyberpunkCityTileset.json 은 scripts/content/ogv2-cyberpunk-v1/bake_cp_v1.py 가 굽는다.
// 참고문서는 src/assets/cyberpunkCityReferences.json — 번들 소유 항목은 id 가 `cp-` 로 시작하며 갱신 때 최신으로 맞추고 저자 추가 항목은 보존한다.
import sheet from "@/assets/cyberpunkCitySheet.json" with { type: "json" };
import { bundledJson } from "./bundledJson";
/** 번들 정의 JSON — 처음 쓸 때 읽는다(bundledJson.ts). 칸 수·한 줄 폭은 작은 시트 메타(`cyberpunkCitySheet.json`)에서 읽는다. */
const data = () => bundledJson("cyberpunkCityTileset");
import references from "@/assets/cyberpunkCityReferences.json" with { type: "json" };
import type { AutotileGroup, PassFlag, StructureKitDef, TileAiMetadata, TileGroupMetadata, TilesetDef } from "../types";
import type { TilesetReferenceCategory } from "../tilesetReferences";
import { settleThemeBundleTail, type RelocationProject } from "./localTailRelocation";

export const CYBERPUNK_CITY_ID = "cyberpunk_city";
export const CYBERPUNK_CITY_TEXTURE = "tex_cyberpunk_city";
/** 사이버펑크 도시 칩셋 계열. 다른 번들과 칸 번호 체계가 달라, 맵이 있는 채로 말없이 바꾸면 깨진다. */
export const CYBERPUNK_CITY_FAMILY = "oprn-cyberpunk";
export const CYBERPUNK_CITY_COUNT: number = sheet.count;
export const CYBERPUNK_CITY_TILES_PER_ROW: number = sheet.tilesPerRow;
/** 조립 부품·참고문서 id 머리(`cp-`). 번들이 소유한다(기존 사본에서 같은 id 는 번들 것으로 바꾼다). */
export const CYBERPUNK_CITY_PREFIX = "cp-";
const REFERENCES = references as unknown as TilesetReferenceCategory[];

const isOwned = (id: string): boolean => id.startsWith(CYBERPUNK_CITY_PREFIX);

/** 새 사본이 들고 태어나는 참고문서 — 정의 JSON 없이 만든다(로드가 저장본에서 뺀 번들 참고문서를 되돌릴 때 쓴다, installReferenceOwners.ts). */
export function cyberpunkCityBundledReferenceDocuments(): TilesetReferenceCategory[] {
  return structuredClone(REFERENCES);
}

/** 번들 정의의 독립 사본 — 참고문서를 들고 태어난다. */
export function createCyberpunkCityTileset(): TilesetDef {
  return {
    id: CYBERPUNK_CITY_ID,
    name: data().name,
    image: { type: "bundled", id: CYBERPUNK_CITY_TEXTURE },
    kind: "custom",
    family: CYBERPUNK_CITY_FAMILY,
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
    referenceDocuments: cyberpunkCityBundledReferenceDocuments(),
    roomKit: { builtin: CYBERPUNK_CITY_ID },
  };
}

export function isCyberpunkCityTileset(tileset: Pick<TilesetDef, "image"> | undefined): boolean {
  return tileset?.image.type === "bundled" && tileset.image.id === CYBERPUNK_CITY_TEXTURE;
}

/**
 * 참고문서를 최신으로 맞춘다. `cp-` 로 시작하는 문서·그림은 번들 소유:
 * 빠진 용도는 덧붙이고, 있는 용도에서는 `cp-` 항목만 번들 것으로 바꾼다. 저자가 쓴 문서(다른 id)·저작 용도·공유 포인터는 건드리지 않는다.
 */
export function ensureCyberpunkCityReferences(tileset: TilesetDef): boolean {
  if (tileset.id !== CYBERPUNK_CITY_ID || !isCyberpunkCityTileset(tileset) || tileset.referenceSourceTilesetId) return false;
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

/** 통행·층·잠금 한 줄 요약 — 번들 메타가 바뀌었는지(같은 시트의 새 굽기인지) 싸게 가른다. */
function layerSignature(t: Pick<TilesetDef, "priority" | "passability" | "tileMeta">): string {
  let out = "";
  for (let i = 0; i < t.priority.length; i++) {
    const m = t.tileMeta?.[i];
    out += (t.priority[i] === "upper" ? "u" : "l") + (t.passability[i]?.up ? "1" : "0") + (m?.defaultLayer === "upper" ? "U" : m?.defaultLayer === "lower" ? "L" : "-") + (m?.locked ? "k" : "");
  }
  return out;
}

/** 표 길이까지 합친 요약. 오토타일 그룹·조립 부품은 번들 소유(`cp-`)만 센다. */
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

/**
 * 기존 프로젝트의 사본을 번들에 맞춘다. 계열이 비었거나 다르면 `oprn-cyberpunk` 로 고친다.
 * - 한 줄 폭이 같고 칸 수가 번들 이하인 사본(같은 시트의 옛 굽기, 덧붙이기 전용): 번들 소유 칸 표를 새 굽기로 바꾼다.
 *   저자가 더한 조립 부품·오토타일 그룹(`cp-` 가 아닌 id)은 남기고, 번들 소유 `cp-` 항목은 최신으로 바꾼다. 맵·저작 참고문서는 건드리지 않는다.
 * - 더 새 번들에서 저장된(칸이 더 많은) 사본은 줄이지 않는다.
 * - 한 줄 폭이 다른 사본은 다른 시트라 칸 번호가 가리키는 그림이 다르다 — 칸 표를 번들 것으로 통째로 바꾼다.
 */
export function ensureCyberpunkCityTileset(tileset: TilesetDef, project?: RelocationProject): boolean {
  if (tileset.id !== CYBERPUNK_CITY_ID || !isCyberpunkCityTileset(tileset)) return false;
  let changed = false;
  if (tileset.family !== CYBERPUNK_CITY_FAMILY) { tileset.family = CYBERPUNK_CITY_FAMILY; changed = true; }
  if (!tileset.roomKit) { tileset.roomKit = { builtin: CYBERPUNK_CITY_ID }; changed = true; }
  if (tileset.tilesPerRow === sheet.tilesPerRow) {
    const tail = settleThemeBundleTail(tileset, project, { count: sheet.count, fresh: createCyberpunkCityTileset, owned: isOwned, signature: shapeSignature, bundleSignature: bundleShape });
    if (tail !== undefined) return tail || changed;
    if (tileset.count > sheet.count) return changed;
    if (tileset.count === sheet.count && shapeSignature(tileset) === bundleShape()) return changed;
    const fresh = createCyberpunkCityTileset();
    const authoredKits = (tileset.structureKits ?? []).filter((kit) => !isOwned(kit.id));
    const authoredAutotiles = (tileset.autotileGroups ?? []).filter((group) => !isOwned(group.id));
    for (const key of ["count", "passability", "priority", "terrain", "tileMeta", "tileGroups", "animationStrips"] as const) {
      (tileset as unknown as Record<string, unknown>)[key] = fresh[key];
    }
    tileset.autotileGroups = [...(fresh.autotileGroups ?? []), ...authoredAutotiles];
    tileset.structureKits = [...(fresh.structureKits ?? []), ...authoredKits];
    return true;
  }
  const fresh = createCyberpunkCityTileset();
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
