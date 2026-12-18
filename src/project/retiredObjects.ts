import retired from "@/assets/retiredObjects.json" with { type: "json" };
import type { TilesetDef } from "./types";

/**
 * 품질 판정에서 물러난 기물(src/assets/retiredObjects.json). 권하는 목록에서만 빠진다:
 * 기물 검색·DB 앨범·조수 물건 사전·kit 목록·공간 갤러리·실내 부품 카탈로그. 정의와 아틀라스 칸은 남으므로
 * 옛 저장본, 견본 맵 칸표, id 로 부른 찍기는 그대로 된다.
 */
const RETIRED: ReadonlyMap<string, ReadonlySet<string>> = new Map(
  Object.entries(retired.objects as Record<string, Record<string, unknown>>).map(([tilesetId, ids]) => [tilesetId, new Set(Object.keys(ids))]),
);

export function isRetiredObject(tilesetId: string | undefined, objectId: string): boolean {
  return tilesetId !== undefined && (RETIRED.get(tilesetId)?.has(objectId) ?? false);
}

export function retiredObjectIds(): ReadonlyMap<string, ReadonlySet<string>> {
  return RETIRED;
}

export interface InteriorSpecObjectLike {
  readonly kind?: string;
  readonly cells?: readonly (readonly number[])[];
}

const TILE_SIG_CACHE = new WeakMap<readonly unknown[], ReadonlyMap<string, readonly string[]>>();

function tileSignature(tiles: Iterable<number>): string {
  const uniq = new Set<number>();
  for (const t of tiles) if (typeof t === "number" && t >= 0) uniq.add(t);
  if (!uniq.size) return "";
  return [...uniq].sort((a, b) => a - b).join(",");
}

function sectionKitTileSignatures(tileset: Pick<TilesetDef, "structureKits"> | undefined): ReadonlyMap<string, readonly string[]> | undefined {
  const kits = tileset?.structureKits;
  if (!kits?.length) return undefined;
  const cached = TILE_SIG_CACHE.get(kits);
  if (cached) return cached;
  const map = new Map<string, string[]>();
  for (const kit of kits) {
    if (kit.kind !== "section" || !kit.rows?.length) continue;
    const nums: number[] = [];
    for (const row of kit.rows) {
      for (const t of row.tiles ?? []) if (t >= 0) nums.push(t);
      for (const t of row.upperTiles ?? []) if (t >= 0) nums.push(t);
    }
    const sig = tileSignature(nums);
    if (!sig) continue;
    const list = map.get(sig);
    if (list) list.push(kit.id);
    else map.set(sig, [kit.id]);
  }
  TILE_SIG_CACHE.set(kits, map);
  return map;
}

function specObjectTileSignature(obj: InteriorSpecObjectLike): string {
  if (!obj.cells?.length) return "";
  const nums: number[] = [];
  for (const cell of obj.cells) {
    const tile = cell[2];
    if (typeof tile === "number" && tile >= 0) nums.push(tile);
  }
  return tileSignature(nums);
}

/**
 * 실내 사양(HandInteriorSpec)의 기물 표에서 은퇴한 기물만 걸러낸다.
 * - 문(door·sidedoor)은 방 구조 조립에 필요하므로 빼지 않는다.
 * - 같은 타일 묶음을 공유하는 활성 킷(예: Carbon/ogv2 제자리 리메이크)이 있으면 활성 기물로 유지한다.
 * - 모든 매칭 킷이 은퇴했거나(예: jp_city fd-beer-crates ↔ jp-in-fd-beer-crates) 은퇴 킷 id 중복이면 목록에서 뺀다.
 */
export function withoutRetiredInteriorObjects<S extends { readonly objects: Readonly<Record<string, InteriorSpecObjectLike>> }>(
  spec: S,
  tileset: Pick<TilesetDef, "id" | "structureKits"> | undefined,
  tilesetId?: string,
): S {
  const tsId = tileset?.id ?? tilesetId;
  if (!tsId || !RETIRED.has(tsId)) return spec;
  const tileToKits = sectionKitTileSignatures(tileset);
  let dropped = false;
  const kept: Record<string, InteriorSpecObjectLike> = {};
  for (const [id, obj] of Object.entries(spec.objects)) {
    let hide = false;
    if (obj.kind !== "door" && obj.kind !== "sidedoor") {
      const sig = tileToKits ? specObjectTileSignature(obj) : "";
      const matching = sig ? tileToKits?.get(sig) : undefined;
      if (matching?.length) {
        if (matching.every((kitId) => isRetiredObject(tsId, kitId))) {
          hide = true;
        } else if (isRetiredObject(tsId, id) && matching.some((kitId) => !isRetiredObject(tsId, kitId) && kitId in spec.objects)) {
          hide = true;
        }
      } else if (isRetiredObject(tsId, id)) {
        hide = true;
      }
    }
    if (hide) dropped = true;
    else kept[id] = obj;
  }
  return dropped ? { ...spec, objects: kept } : spec;
}
