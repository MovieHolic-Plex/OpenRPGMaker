import { z } from "zod";
import { CHARACTER_FOOTPRINT_AXIS_MAX } from "@/project/footprint";
import type { CharacterFootprint } from "@/project/types";
import catalog from "../../public/assets/beodeul-objects/catalog.json";
import manifest from "../../public/assets/beodeul-objects/manifest.json";

export const BEODEUL_OBJECT_TILE_SIZE = 16;
export const BEODEUL_OBJECT_KIT_PREFIX = "bd-object:";
export const BEODEUL_OBJECT_PACK_TAG = "버들항 기본 기물";

const key = z.string().regex(/^[a-z][a-z0-9]*(?:[_-][a-z0-9]+)*$/u);
const koreanLabel = z.string().regex(/[가-힣]/u);
const size = z.number().int().positive();
const groupSchema = z.strictObject({ id: key, labelKo: koreanLabel, order: z.number().int().nonnegative() });
const manifestSchema = z.strictObject({
  groups: z.array(groupSchema).min(1),
  sets: z.array(z.strictObject({
    id: key,
    role: z.enum(["building", "castle", "fence", "roof", "terrain", "water", "wall", "prop"]),
    requiredPieces: z.array(key).min(1),
  })),
});
const objectSchema = z.strictObject({
  id: z.string().regex(/^[a-z][a-z0-9]*(?:_[a-z0-9]+)*$/u),
  nameKo: koreanLabel,
  category: z.enum(["prop", "indoor", "nature", "structure"]),
  group: key,
  sourceFile: z.string().regex(/^[a-z][a-z0-9_]*\.png$/u),
  widthPx: size,
  heightPx: size,
  widthTiles: size,
  heightTiles: size,
  footprint: z.array(z.string().regex(/^[X.* ]+$/u)).min(1),
  // 키트 태그는 기물 명세(objectSpec) 규칙 «16개 이하, 각 1~24자»를 따른다 — 긴 영문 이름 태그 8개가 그 명세를 깨뜨렸다(#5185).
  tags: z.array(z.string().trim().min(1).max(24)).min(1).max(15),
  set: z.strictObject({ id: key, piece: key }).optional(),
  growthAxis: z.enum(["horizontal", "vertical", "both"]).optional(),
  surface: z.enum(["water", "wall"]).optional(),
});
const catalogSchema = z.array(objectSchema).min(1);

export type BeodeulPlaceableObject = Readonly<z.infer<typeof objectSchema>>;
export type BeodeulObjectGroup = Readonly<z.infer<typeof groupSchema>>;

/** Validate metadata and cross-references when loading the bundled catalog. */
export function parseBeodeulObjectCatalog(catalogInput: unknown, manifestInput: unknown) {
  const objects = catalogSchema.parse(catalogInput);
  const { groups, sets } = manifestSchema.parse(manifestInput);
  const groupIds = new Set(groups.map(group => group.id));
  if (groupIds.size !== groups.length) throw new Error("Duplicate Beodeul object group id");
  const setsById = new Map(sets.map(set => [set.id, set]));
  if (setsById.size !== sets.length) throw new Error("Duplicate Beodeul object set id");

  const ids = new Set<string>();
  const piecesBySet = new Map(sets.map(set => [set.id, new Set<string>()]));
  for (const object of objects) {
    const { id, group, sourceFile, widthPx, heightPx, widthTiles, heightTiles, footprint, set } = object;
    if (ids.has(id)) throw new Error(`Duplicate Beodeul object id: ${id}`);
    ids.add(id);
    if (!groupIds.has(group)) throw new Error(`${id}: unknown Beodeul object group ${group}`);
    if (/_(?:[rv]\d+|hq\d*|sz)$/u.test(id) || sourceFile.replace(/(?:_(?:[rv]\d+|hq\d*|sz))?\.png$/u, "") !== id) {
      throw new Error(`${id}: sourceFile must match the base object id`);
    }
    if (widthTiles !== Math.ceil(widthPx / BEODEUL_OBJECT_TILE_SIZE) || heightTiles !== Math.ceil(heightPx / BEODEUL_OBJECT_TILE_SIZE)) {
      throw new Error(`${id}: tile size does not match declared pixel dimensions`);
    }
    if (footprint.length !== heightTiles || footprint.some(row => row.length !== widthTiles) || !footprint.some(row => /[X.*]/u.test(row))) {
      throw new Error(`${id}: footprint must match the grid and contain an occupied cell`);
    }
    if (set) {
      const pieces = piecesBySet.get(set.id);
      if (!pieces) throw new Error(`${id}: unknown Beodeul object set ${set.id}`);
      if (object.category !== "structure") throw new Error(`${id}: set pieces must use category structure`);
      if (pieces.has(set.piece)) throw new Error(`${id}: duplicate piece ${set.id}/${set.piece}`);
      pieces.add(set.piece);
    }
  }
  for (const { id, requiredPieces } of sets) {
    if (new Set(requiredPieces).size !== requiredPieces.length) throw new Error(`${id}: duplicate required set piece`);
    const pieces = piecesBySet.get(id)!;
    const missing = requiredPieces.filter(piece => !pieces.has(piece));
    if (missing.length) throw new Error(`${id}: missing required set pieces: ${missing.join(", ")}`);
  }
  return { objects, groups: groups.sort((a, b) => a.order - b.order), setsById };
}

// 번들 JSON 은 빌드/CI 시험(parseBeodeulObjectCatalog)에서 이미 검증된다.
// 모듈 평가 시점에 1,770+ 객체 전체에 동기 Zod 파싱을 돌리지 않는다(콜드 부팅 스톨 제거).
export const BEODEUL_PLACEABLE_OBJECTS: readonly BeodeulPlaceableObject[] = catalog as unknown as readonly BeodeulPlaceableObject[];
export const BEODEUL_OBJECT_GROUPS: readonly BeodeulObjectGroup[] = [...(manifest.groups as unknown as readonly BeodeulObjectGroup[])].sort((a, b) => a.order - b.order);
type BeodeulObjectSet = Readonly<z.infer<typeof manifestSchema>["sets"][number]>;
const setsById = new Map((manifest.sets as unknown as readonly BeodeulObjectSet[]).map(set => [set.id, set]));
const byGroupId = new Map(BEODEUL_OBJECT_GROUPS.map(group => [group.id, group]));
const textureKey = (id: string) => `tex_beodeul_object_${id}`;
const byTexture = new Map(BEODEUL_PLACEABLE_OBJECTS.map(object => [textureKey(object.id), object]));
const byKitId = new Map(BEODEUL_PLACEABLE_OBJECTS.map(object => [BEODEUL_OBJECT_KIT_PREFIX + object.id, object]));

export const BEODEUL_OBJECT_IMAGE_ASSETS = BEODEUL_PLACEABLE_OBJECTS.map(object => ({
  textureKey: textureKey(object.id),
  path: `assets/beodeul-objects/${object.id}.png`,
  name: object.nameKo,
}));

export function beodeulObjectTextureKey(id: string): string {
  return textureKey(id);
}

export function beodeulObjectImageUrl(object: BeodeulPlaceableObject): string {
  return `/assets/beodeul-objects/${object.id}.png`;
}

export function resolveBeodeulObjectUrl(resourceId: string): string | null {
  const object = byTexture.get(resourceId);
  return object ? beodeulObjectImageUrl(object) : null;
}

export function beodeulObjectFootprint(object: BeodeulPlaceableObject): CharacterFootprint {
  return {
    width: Math.max(1, Math.min(CHARACTER_FOOTPRINT_AXIS_MAX, object.widthTiles)),
    height: Math.max(1, Math.min(CHARACTER_FOOTPRINT_AXIS_MAX, object.heightTiles)),
  };
}

export function beodeulObjectPassRows(object: BeodeulPlaceableObject): number {
  const fp = beodeulObjectFootprint(object);
  let bottomSolid = 0;
  for (let i = object.footprint.length - 1; i >= 0; i -= 1) {
    if (object.footprint[i]!.includes("X")) bottomSolid += 1;
    else break;
  }
  if (bottomSolid > 0) return Math.min(fp.height, bottomSolid);
  return fp.height <= 2 ? fp.height : Math.max(1, fp.height - 1);
}

export function beodeulPlaceableObjectForTexture(key: string): BeodeulPlaceableObject | undefined {
  return byTexture.get(key);
}

export function beodeulPlaceableObjectForKit(id: string): BeodeulPlaceableObject | undefined {
  return byKitId.get(id);
}

export function beodeulObjectGroup(id: string): BeodeulObjectGroup | undefined {
  return byGroupId.get(id);
}

export function beodeulObjectSetRole(setId: string) {
  return setsById.get(setId)?.role;
}
