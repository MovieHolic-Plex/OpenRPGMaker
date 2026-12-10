// editor/tools/objectGenTool.ts
// 칩셋 구조 킷·손 도트 실내 가구 중 이름이 맞는 기존 기물을 찾는 순수 매칭 도우미.
// (구 에디터 공방 generate_missing_object 도구는 에셋 스토어·번들 타일셋 체계로 통합되며 제거됨.)
import { ATLAS_BIOME_INTERIOR_ID } from "@/project/defaults/atlasBiomeInterior";
import { isRetiredObject } from "@/project/retiredObjects";
import type { Project, TilesetDef } from "@/project/types";
import { LIST_HAND_INTERIOR_PARTS_TOOL } from "./handInteriorTools";

const words = (text: string): string[] => text.trim().split(/[\s·,/()]+/u).filter(Boolean);
const squash = (text: string): string => text.replace(/[\s·,/()]+/gu, "").toLowerCase();

export type ExistingObjectMatch = {
  readonly id: string;
  readonly name: string;
  readonly how: string;
  readonly exact: boolean;
  /** 킷 id·이름·태그가 요청 이름과 같다. */
  readonly declared?: true;
};

/**
 * 이름이 맞는 이미 있는 기물 — 칩셋 구조 킷(어떤 출처든)과 손 도트 실내 가구.
 * 맞는 정도 순으로 낸다(여덟 개에서 자르므로 순서가 답이다):
 *  0 id나 표시 이름이 정확히 같다(구분 공백·기호와 대소문자 무시)
 *  1 킷이 그 이름을 **태그로 그대로** 달았다 — 한 글자 이름(샘)도 여기서는 맞는다.
 *  2 이름 전체(2글자 이상)가 킷 이름·id 에 들어 있다.
 *  3 끝 낱말(2글자 이상)만 들어 있다.
 */
export function existingMatches(project: Project, tileset: TilesetDef, title: string): ExistingObjectMatch[] {
  const full = squash(title);
  const same = (...names: string[]): boolean => names.some((name) => name !== "" && squash(name) === full);
  const head = words(title).at(-1) ?? "";
  const tail = head.length >= 2 && squash(head) !== full ? squash(head) : "";
  if (!full) return [];
  const needles = [full, tail].filter((needle) => needle.length >= 2);
  const hit = (text: string): boolean => needles.some((needle) => squash(text).includes(needle));
  const rank = (name: string, id: string, tags: readonly string[]): number => {
    if (same(name, id)) return 0;
    if (tags.some((tag) => squash(tag) === full)) return 1;
    if (full.length >= 2 && (squash(name).includes(full) || squash(id).includes(full))) return 2;
    return tail && (squash(name).includes(tail) || squash(id).includes(tail)) ? 3 : -1;
  };
  const ranked: { readonly row: ExistingObjectMatch; readonly rank: number; readonly variantOf?: string }[] = [];
  for (const kit of tileset.structureKits ?? []) {
    if (kit.width > 8 || kit.height > 8) continue; // 건물·구역 킷은 기물이 아니다
    if (kit.ai?.supersededBy || isRetiredObject(tileset.id, kit.id)) continue;
    const r = rank(kit.name ?? "", kit.id, kit.ai?.tags ?? []);
    if (r < 0) continue;
    ranked.push({
      rank: r,
      ...(kit.ai?.variantOf ? { variantOf: kit.ai.variantOf } : {}),
      row: {
        id: kit.id,
        name: kit.name ?? kit.id,
        how: kit.learnedFrom === "workshop" || kit.learnedFrom === "pack-preset" ? "stamp_tileset_object" : "stamp_object(kit:id) 또는 stamp_tileset_object",
        exact: r === 0,
        ...(r <= 1 ? { declared: true as const } : {}),
      },
    });
  }
  const rankOf = new Map(ranked.map((entry) => [entry.row.id, entry.rank] as const));
  const kept = ranked.filter((entry) => entry.variantOf === undefined || !(rankOf.has(entry.variantOf) && rankOf.get(entry.variantOf)! <= entry.rank));
  const out: ExistingObjectMatch[] = kept.sort((a, b) => a.rank - b.rank).map((entry) => entry.row);
  if (tileset.id === ATLAS_BIOME_INTERIOR_ID) {
    for (const needle of new Set([title.trim(), head])) {
      if (!needle) continue;
      try {
        const listed = LIST_HAND_INTERIOR_PARTS_TOOL.run(project, { query: needle, limit: 12 });
        const objects = (listed.data as { objects?: { id: string; ko?: string; hit?: string }[] } | undefined)?.objects ?? [];
        for (const object of objects) {
          if (object.hit && object.hit.split("/")[0] !== object.hit.split("/")[1]) continue;
          const exact = same(object.ko ?? "", object.id);
          if (!exact && !hit(object.ko ?? "") && !hit(object.id)) continue;
          if (!out.some((row) => row.id === object.id || row.id === `hand-interior:${object.id}`)) {
            out.push({ id: object.id, name: object.ko ?? object.id, how: "build_hand_interior_room objects[].id (이미 있는 방이면 같은 방을 다시 지으며 더한다)", exact });
          }
        }
      } catch { /* 부품 사전을 못 읽어도 칩셋 킷 검사는 남는다 */ }
    }
  }
  return out.sort((a, b) => Number(b.exact) - Number(a.exact)).slice(0, 8);
}
