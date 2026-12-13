// 게임마다 한 가지 모습 — 같은 종류의 다른 그림(킷 ai.variantOf, 또는 같은 칩셋의 같은 이름)을 게임 열쇠로 고른다.
//
// 왜(오너 2026-11-12): 조수가 지은 게임이 다 비슷해 보였다 — 종류마다 그림이 한 장이고(우물·벤치·이정표 …) 빌더가 늘 그 id 를 찍었다.
// 변형 킷은 원본과 발밑·통행이 같아(굽기가 맞춘다) 찍는 순간에 갈아 끼워도 배치·통행·도달이 그대로다. 고르는 자리는 킷 id 를 푸는
// 두 곳(stamp_object·stamp_tileset_object)뿐이라 마을 구성기·v2 빌더·이름으로 찾은 기물(«우물»)이 모두 같은 그림을 받는다.
// ai.variantOf 가족은 한 게임은 한 모습이다: 열쇠 + 원본 id 로 고르므로 그 게임의 우물은 어느 맵에서나 같은 우물이다.
// 같은 이름 가족(표시 이름·설명·태그가 같고 발밑이 맞는 킷 — 차량 A/B/C 처럼 글자가 id 에만 있는 경우)은 원본 id 로 찍을 때만
// 열쇠 + 자리(맵·칸)로 고른다. 같은 열쇠·같은 자리는 늘 같은 그림이고, 자리가 다르면 갈릴 수 있다. 변형 id 를 직접 댄 요청은 바꾸지 않는다.
// 이름만 같고 설명·태그가 다른 킷(칸 크기로만 이름 붙인 집 등)은 다른 기물이다. 집 벌·숲 구성이 덮는 킷은 그 표가 그림을 바꾸므로
// 킷 id 를 같은 이름 가족으로 갈아 끼우지 않는다(집은 tileset.look.houses, 나무는 tileset.look.stand).
import { houseSetTableFor } from "@/assets/houseSets";
import { tilesetStandTableFor } from "@/assets/tilesetStands";
import { houseSetKit } from "./houseSetKit";
import { standVariantKit } from "./standKit";
import type { StructureKitDef, TilesetDef, TilesetLook } from "./types";

type LookOf = (tilesetId: string) => TilesetLook | undefined;
let activeKey: string | undefined;
let activeLookOf: LookOf | undefined;

/**
 * 도구 실행 구간 동안 게임 열쇠를 켠다 — run(draft,args) 는 ctx 를 못 받아서 실행기가 이 값으로 넘긴다(withMonsterTurn 과 같은 방식).
 * lookOf: 그 구간이 시작할 때의 프로젝트로 본 «타일셋 겉모습»(아직 적히지 않았으면 이번에 처음 지으면 쓰게 될 것) — 집 벌이 읽는다.
 */
export function withKitLook<T>(key: string | undefined, run: () => T, lookOf?: LookOf): T {
  const previous = activeKey;
  const previousLookOf = activeLookOf;
  activeKey = key?.trim() ? key : undefined;
  activeLookOf = activeKey ? lookOf : undefined;
  try { return run(); } finally { activeKey = previous; activeLookOf = previousLookOf; }
}

let activeSite: string | undefined;

/**
 * 이 구간에서 찍는 건물의 자리(맵·칸) — 집 벌이 «같은 벌 안 변형» 을 집마다 고르는 씨다(lookKit). 같은 자리의 같은 킷은 늘 같은 그림이다.
 * 자리를 모르는 호출(이름 풀기만 하는 곳)은 킷마다 한 장으로 고른다.
 */
export function withKitSite<T>(site: string | undefined, run: () => T): T {
  const previous = activeSite;
  activeSite = site;
  try { return run(); } finally { activeSite = previous; }
}

let activeTreePick: number | undefined;

/**
 * 이 구간에서 찍는 나무의 «몇 번째 그림» — 숲 구성의 같은 수종 변형 가운데 하나(project/standKit.ts). 마을 구성기가 옆 나무와 다른 번호를 골라 넘긴다.
 * 넘기지 않은 호출(도장 도구를 직접 부른 조수 등)은 자리 해시로 고른다.
 */
export function withTreePick<T>(pick: number | undefined, run: () => T): T {
  const previous = activeTreePick;
  activeTreePick = pick;
  try { return run(); } finally { activeTreePick = previous; }
}

let houseSetOff = false;

/** 이 구간에서는 집 벌로 갈아 끼우지 않는다 — 지붕 가족을 직접 말한 마을 요청(roofs)은 말한 그림 그대로 짓는다. */
export function withoutHouseSet<T>(run: () => T): T {
  const previous = houseSetOff;
  houseSetOff = true;
  try { return run(); } finally { houseSetOff = previous; }
}

/** 지금 도구 실행 구간의 게임 열쇠(없으면 사람 편집·스크립트 — 그림을 갈아 끼우지 않는다). */
export function activeKitLook(): string | undefined {
  return activeKey;
}

/** 지금 구간에서 그 타일셋의 겉모습: 타일셋에 적힌 것, 없으면 이번 도구가 그 칩셋의 첫 맵을 지을 때 적힐 것. */
export function activeTilesetLook(tileset: Pick<TilesetDef, "id" | "look">): TilesetLook | undefined {
  return tileset.look ?? activeLookOf?.(tileset.id);
}

/** 지금 구간에 실행기(withToolLook)가 겉모습 조회기를 열었는가 — 열렸으면 activeTilesetLook 이 잠금 규칙까지 반영한 정본이다. */
export function hasActiveTilesetLookResolver(): boolean {
  return activeLookOf !== undefined;
}

/**
 * 글자열 해시(FNV-1a) + 끝 섞기. 끝 섞기가 없으면 낮은 비트가 열쇠의 낮은 비트만 따라간다 — 변형 수가 같은(2·4장) 종류들이
 * 게임마다 늘 같은 짝으로 갈려 «모습» 이 서너 가지뿐이 된다(실측: 우물·벤치가 여섯 게임에서 같은 순번으로 갈렸다).
 */
export function lookHash(text: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i += 1) { h ^= text.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
  h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16;
  return h >>> 0;
}

const filled = (kit: StructureKitDef, x: number, y: number): boolean => (kit.rows[y]?.tiles?.[x] ?? -1) >= 0 || (kit.rows[y]?.upperTiles?.[x] ?? -1) >= 0;

/** 원본이 들어가는 자리면 그 킷도 들어가는가 — 칸 크기가 같고, 원본이 비운 칸에는 그림을 두지 않는다. */
function fitsWhereBaseFits(kit: StructureKitDef, base: StructureKitDef): boolean {
  if (kit.width !== base.width || kit.height !== base.height) return false;
  for (let y = 0; y < kit.height; y += 1) for (let x = 0; x < kit.width; x += 1) if (filled(kit, x, y) && !filled(base, x, y)) return false;
  return true;
}

function kitName(kit: StructureKitDef): string {
  return kit.name || kit.id;
}

function isOpenKit(kit: StructureKitDef): boolean {
  return !kit.ai?.variantOf && !kit.ai?.supersededBy;
}

function tagKey(kit: StructureKitDef): string {
  return [...(kit.ai?.tags ?? [])].sort().join("\0");
}

/** 표시 이름만 같은 게 아니라 설명·태그도 같은가 — 칸 크기만 같은 이름인 집과, 그림만 다른 차량 A/B/C 를 가른다. */
function isCatalogTwin(kit: StructureKitDef, base: StructureKitDef): boolean {
  return kitName(kit) === kitName(base) && (kit.ai?.description ?? "") === (base.ai?.description ?? "") && tagKey(kit) === tagKey(base);
}

type KitsTileset = Pick<TilesetDef, "structureKits"> & { readonly id?: string };

/**
 * 집 벌·숲 구성 표가 이미 이 킷의 그림을 맡고 있는가. 맡고 있으면 킷 id 는 그대로 두고 그 표가 칸만 바꾼다.
 * 목록 접기(collapseVariants)도 같은 판단으로 이 킷을 같은 이름 가족에 넣지 않는다.
 */
export function kitHasDedicatedLookFamily(tilesetId: string | undefined, kitId: string): boolean {
  if (!tilesetId || !kitId) return false;
  const houses = houseSetTableFor(tilesetId);
  if (houses) for (const set of Object.values(houses.sets)) if (set.kits[kitId]) return true;
  const stands = tilesetStandTableFor(tilesetId);
  if (stands) for (const stand of Object.values(stands.stands)) {
    if (stand.variants?.[kitId]?.length) return true;
    if (stand.under?.includes(kitId)) return true;
    if (stand.kits) for (const ids of Object.values(stand.kits)) if (ids?.includes(kitId)) return true;
  }
  return false;
}

/** 원본 킷의 변형들(원본 자리에 그대로 들어가는 것만) — 킷 순서. 원본 자신은 들어 있지 않다.
 *  먼저 ai.variantOf 로 묶인 가족을 쓰고, 없으면 같은 칩셋에서 이름·설명·태그가 같고 발밑이 맞는 킷을 쓴다.
 *  같은 이름 가족은 목록의 첫 킷이 원본이다. 그 밖의 id 로 부르면 빈 배열(직접 고른 변형은 갈아 끼우지 않는다).
 *  집 벌·숲 구성이 덮는 킷은 같은 이름 가족으로 묶지 않는다.
 */
export function kitVariants(tileset: KitsTileset | undefined, baseId: string): StructureKitDef[] {
  const kits = tileset?.structureKits ?? [];
  const base = kits.find((kit) => kit.id === baseId);
  if (!base) return [];
  const tagged = kits.filter((kit) => kit.ai?.variantOf === baseId && fitsWhereBaseFits(kit, base));
  if (tagged.length) return tagged;
  if (!isOpenKit(base) || kitHasDedicatedLookFamily(tileset?.id, baseId)) return [];
  const group = kits.filter((kit) => isOpenKit(kit) && isCatalogTwin(kit, base) && fitsWhereBaseFits(kit, base));
  if (group[0]?.id !== baseId) return [];
  return group.filter((kit) => kit.id !== baseId);
}

/**
 * 이 게임이 그 킷 자리에 쓰는 그림. 열쇠가 없거나 변형이 없으면 그 킷 그대로.
 * 변형 id 를 직접 댄 요청(ai.variantOf 가 있는 킷)은 바꾸지 않는다 — 고른 것은 원본 id 로 온 요청뿐이다.
 */
export function lookKit(tileset: Pick<TilesetDef, "structureKits"> | TilesetDef | undefined, kit: StructureKitDef, key: string | undefined = activeKey, site: string | undefined = activeSite): StructureKitDef {
  if (!key || kit.ai?.variantOf) return kit;
  // 집 벌: 이 게임이 고른 벌이 그 킷을 덮으면 벌 그림으로(킷 id·이름·칸 크기·통행 그대로 — project/houseSetKit.ts).
  if (!houseSetOff && tileset && "passability" in tileset) {
    const set = activeTilesetLook(tileset)?.houses;
    const swapped = set ? houseSetKit(tileset, kit, set, lookHash(`house|${key}|${kit.id}|${site ?? ""}`)) : undefined;
    if (swapped) return swapped;
  }
  // 숲 구성: 이 게임의 숲 구성이 그 나무 킷에 같은 수종의 다른 개체 그림을 두었으면 자리마다 하나를 고른다(0 번은 킷 칸에 덮인 그림 — 킷 그대로).
  if (tileset && "passability" in tileset) {
    const stand = activeTilesetLook(tileset)?.stand;
    const swapped = stand ? standVariantKit(tileset, kit, stand, activeTreePick ?? lookHash(`tree|${key}|${kit.id}|${site ?? ""}`)) : undefined;
    if (swapped) return swapped;
  }
  const variants = kitVariants(tileset, kit.id);
  if (!variants.length) return kit;
  const options = [kit, ...variants];
  const named = !variants[0]!.ai?.variantOf;
  const perSite = named || kit.ai?.variantScope === "site" || variants.some((v) => v.ai?.variantScope === "site");
  const groupKey = variants[0]!.ai?.lookWith ?? kit.id;
  // ai.variantOf 가족은 기본이 게임 전체에서 한 모습(열쇠 + 원본)이나, variantScope === "site"(산재 소품) 또는 같은 이름 가족은 자리(site)마다 갈린다.
  // 함께 바뀌는 가족(변형의 ai.lookWith = 으뜸 원본)은 으뜸의 이름으로 뽑는다 — 벽면과 창 난 벽면이 한 게임에서 같은 순번이 된다.
  const seed = perSite
    ? `look|${key}|${groupKey}|${site ?? ""}`
    : `look|${key}|${groupKey}`;
  return options[lookHash(seed) % options.length]!;
}
