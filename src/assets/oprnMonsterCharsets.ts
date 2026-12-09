// OPRN 자체 제작 몬스터 걷기 칩 Monster4~6(2026-09-29, retro2003 3차 로스터). RM2K3 CharSet 규격 288×256,
// 8명(4열×2행) × 3패턴 × 4방향(행 0 위 · 1 오른쪽 · 2 아래 · 3 왼쪽 — EasyRPG RTP 와 같다).
// 그림 원본: scripts/asset-gen/oprn-charset/monster<N>.py(python3 + PIL 좌표 도트). 전투 15칸 시트는 party-pixel/monster<N>-<i>.png.
// id 는 EasyRPG RTP 규칙(easyrpg-charset-<시트>)을 따른다 — 로스터·전투 시트 자동 대응(rosterChip)이 같은 규칙을 쓰기 때문이다.
import type { EasyRpgCharsetAsset } from "@/assets/easyrpgRtp";

const SHEETS = [
  { n: 4, name: "Monster4 · 숲·요괴" },
  { n: 5, name: "Monster5 · 저주받은 물건" },
  { n: 6, name: "Monster6 · 전설의 괴수" },
  { n: 7, name: "Monster7 · 절지·독충" },
  { n: 8, name: "Monster8 · 수생·야수·마안" },
  { n: 9, name: "Monster9 · 장르 인간형·기갑 적" },
  { n: 10, name: "Monster10 · 장르 괴수·드론·보스" },
  { n: 11, name: "Monster11 · 사막·폐허·마법 괴수·보스" },
  { n: 12, name: "Monster12 · 사막·폐허·마법 인간형 적" },
] as const;

export const OPRN_MONSTER_CHARSET_ASSETS = [
  ...SHEETS.map(({ n, name }) => ({
    category: "charset" as const,
    id: `easyrpg-charset-monster${n}`,
    name: `${name} · 캐릭터 그림 · OPRN`,
    sourcePath: `scripts/asset-gen/oprn-charset/monster${n}.py`,
    path: `assets/generated/charsets/Monster${n}.png`,
    fileName: `Monster${n}.png`,
    textureKey: `tex_easyrpg_charset_monster${n}`,
    group: "Monster",
  })),
  {
    category: "charset" as const,
    id: "oprn-charset-dawning-skybirds",
    name: "DawningSkybirds · 다우닝 시티 여명의 날개 새 8종 · OPRN",
    sourcePath: "scripts/content/monsters/build_skybird_charset.py",
    path: "assets/charsets/dawning-skybirds.png",
    fileName: "dawning-skybirds.png",
    textureKey: "tex_oprn_charset_dawning_skybirds",
    group: "Monster",
  },
] satisfies readonly EasyRpgCharsetAsset[];

export const OPRN_MONSTER_CHARSET_RESOURCE_IDS: readonly string[] = OPRN_MONSTER_CHARSET_ASSETS.flatMap((asset) => [asset.id, asset.textureKey]);

export function resolveOprnMonsterCharsetUrl(resourceId: string): string | null {
  const asset = OPRN_MONSTER_CHARSET_ASSETS.find((entry) => entry.id === resourceId || entry.textureKey === resourceId);
  return asset ? `/${asset.path}` : null;
}

const PARTIAL_OPRN_MONSTER_OCCUPIED_SLOTS: Readonly<Record<string, readonly number[]>> = {
  tex_easyrpg_charset_monster12: [0, 1, 2, 3],
};

/** 8칸 미만 부분 몬스터 칩셋의 실제 채워진 슬롯 번호 목록(예: 4종만 채워진 Monster12 는 [0,1,2,3]). */
export function oprnMonsterOccupiedSlots(textureKey: string): readonly number[] | undefined {
  return PARTIAL_OPRN_MONSTER_OCCUPIED_SLOTS[textureKey];
}

