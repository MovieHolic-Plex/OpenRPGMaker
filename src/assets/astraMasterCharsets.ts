// Astra 6.3 Medium (char-gen-v3) 통합 마스터 캐릭터·동물·몬스터 4,112종 (514 RM2000 288×256 시트).
// 기존 FantasyPeople1~25 (200종)과 합쳐 총 4,312 고유 도트(539시트)를 에디터·AI 조수에서 즉시 검색·배치한다.
// 시트와 명단(src/assets/astraMasterCharsets.json)은 char-gen-v3/runs/factory_3040/install_astra_4312_to_oprn.py 가
// 블라인드 카나리 QA 통과 및 RGBA 해시 중복 0 검증을 마친 정본 격자에서 그대로 굽는다.
import type { EasyRpgCharsetAsset } from "@/assets/easyrpgRtp";
import type { CharsetGender, CharsetSemanticEntry } from "@/assets/charsetSemantics";
import roster from "@/assets/astraMasterCharsets.json" with { type: "json" };

export type AstraMasterCategory = "people" | "animal" | "monster";

interface AstraSeriesMeta {
  readonly prefix: string;
  readonly slug: string;
  readonly group: string;
  readonly category: AstraMasterCategory;
  readonly sheets: number;
  readonly count: number;
}

type AstraCompactEntry = readonly [
  seriesIndex: number,
  sheetNum: number,
  slotIndex: number,
  label: string,
  genderCode: "m" | "f" | "n",
  catCode: "p" | "a" | "m",
  tagsJoined: string,
  appearance: string,
];

interface AstraRosterPayload {
  readonly version: number;
  readonly model: string;
  readonly totalSheets: number;
  readonly totalCharacters: number;
  readonly series: readonly AstraSeriesMeta[];
  readonly entries: readonly AstraCompactEntry[];
}

const DATA = roster as unknown as AstraRosterPayload;

const GENDER_MAP: Record<"m" | "f" | "n", CharsetGender> = {
  m: "male",
  f: "female",
  n: "none",
};

const CAT_MAP: Record<"p" | "a" | "m", AstraMasterCategory> = {
  p: "people",
  a: "animal",
  m: "monster",
};

export const ASTRA_MASTER_CHARSET_ASSETS: readonly EasyRpgCharsetAsset[] = DATA.series.flatMap((s) =>
  Array.from({ length: s.sheets }, (_, idx) => {
    const n = idx + 1;
    const fileName = `${s.prefix}${n}.png`;
    return {
      category: "charset" as const,
      id: `oprn-charset-${s.slug}${n}`,
      name: `${s.prefix}${n} · ${s.group} · OPRN`,
      sourcePath: "char-gen-v3/dist/astra-4312-master",
      path: `assets/generated/charsets/astra/${fileName}`,
      fileName,
      textureKey: `tex_oprn_charset_${s.slug}${n}`,
      group: s.group,
    };
  }),
);

export const ASTRA_MASTER_CHARSET_RESOURCE_IDS: readonly string[] = ASTRA_MASTER_CHARSET_ASSETS.flatMap((asset) => [
  asset.id,
  asset.textureKey,
]);

const URL_BY_RESOURCE_ID = new Map<string, string>();
for (const asset of ASTRA_MASTER_CHARSET_ASSETS) {
  const url = `/${asset.path}`;
  URL_BY_RESOURCE_ID.set(asset.id, url);
  URL_BY_RESOURCE_ID.set(asset.textureKey, url);
}

export function resolveAstraMasterCharsetUrl(resourceId: string): string | null {
  return URL_BY_RESOURCE_ID.get(resourceId) ?? null;
}

const CATEGORY_BY_SLOT = new Map<string, AstraMasterCategory>();

export const ASTRA_MASTER_CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = DATA.entries.map((row) => {
  const [seriesIndex, sheetNum, slotIndex, label, genderCode, catCode, tagsJoined, appearance] = row;
  const s = DATA.series[seriesIndex]!;
  const textureKey = `tex_oprn_charset_${s.slug}${sheetNum}`;
  CATEGORY_BY_SLOT.set(`${textureKey}#${slotIndex}`, CAT_MAP[catCode]);
  return {
    textureKey,
    characterIndex: slotIndex,
    label,
    gender: GENDER_MAP[genderCode],
    tags: tagsJoined ? tagsJoined.split("|") : [label],
    appearance,
  };
});

export function astraMasterCategoryOf(textureKey: string, characterIndex: number): AstraMasterCategory | null {
  return CATEGORY_BY_SLOT.get(`${textureKey}#${characterIndex}`) ?? null;
}
