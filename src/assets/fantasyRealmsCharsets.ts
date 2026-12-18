// 판타지 확장 팩 걷기 칩 FantasyRealms1~13(2026-12-08). RM2K3/EasyRPG CharSet 규격 288×256, 시트당 최대 8명(4열×2행) × 3패턴 × 4방향.
// char-gen-v2(gemini-4-carbon, doll12 EasyRPG 2등신)로 저작하고 1차 기계 관문(strict_ok: true, 결손 0) + 2차 독립 블라인드 시각 QA(chr_sha256 이중 잠금)를 100/100 통과한 100종:
// 모험가 파티·직업군 25 · 이종족·아인·정령 25 · 제국·왕국·교단·악역 25 · 길드·상점·지역 문화 NPC 25. 베이스 칩 출처 크레딧: public/assets/ATTRIBUTION.md 「FantasyRealms1~13」.
import type { EasyRpgCharsetAsset } from "@/assets/easyrpgRtp";
import type { CharsetAge, CharsetGender, CharsetSemanticEntry } from "@/assets/charsetSemantics";
import roster from "@/assets/fantasyRealmsCharsets.json" with { type: "json" };

interface FantasyRealmsCharacter {
  id: string;
  name: string;
  desc: string;
  genre: string;
  role: string;
  gender: CharsetGender | null;
  age: string | null;
  tags: string[];
  sheet: number;
  index: number;
}
function normalizeFantasyRealmsAge(age: string | null): CharsetAge | undefined {
  if (age === "child" || age === "youth" || age === "middle" || age === "elder") return age;
  if (age === "adult") return "middle";
  return undefined;
}
const CHARACTERS = (roster as { characters: FantasyRealmsCharacter[] }).characters;
const SHEETS = Array.from({ length: (roster as { sheets: number }).sheets }, (_, i) => i + 1);
const OCCUPIED_BY_TEXTURE_KEY = new Map<string, readonly number[]>(
  SHEETS.map((n) => [
    `tex_oprn_charset_fantasy_realms${n}`,
    CHARACTERS.filter((c) => c.sheet === n).map((c) => c.index).sort((a, b) => a - b),
  ]),
);

export const FANTASY_REALMS_CHARSET_ASSETS = SHEETS.map((n) => ({
  category: "charset",
  id: `oprn-charset-fantasy-realms${n}`,
  name: `FantasyRealms${n} · 판타지 모험가·이종족·세력·NPC · OPRN`,
  sourcePath: "char-gen-v2/catalog/fantasy-realms-100",
  path: `assets/generated/charsets/FantasyRealms${n}.png`,
  fileName: `FantasyRealms${n}.png`,
  textureKey: `tex_oprn_charset_fantasy_realms${n}`,
  group: "FantasyRealms",
})) satisfies readonly EasyRpgCharsetAsset[];

export const FANTASY_REALMS_CHARSET_RESOURCE_IDS: readonly string[] = FANTASY_REALMS_CHARSET_ASSETS.flatMap((asset) => [asset.id, asset.textureKey]);

export function resolveFantasyRealmsCharsetUrl(resourceId: string): string | null {
  const asset = FANTASY_REALMS_CHARSET_ASSETS.find((entry) => entry.id === resourceId || entry.textureKey === resourceId);
  return asset ? `/${asset.path}` : null;
}

/** 시트에 실제 캐릭터가 채워진 슬롯 번호 목록(예: 4명만 들어 있는 FantasyRealms13 은 [0,1,2,3]). */
export function fantasyRealmsOccupiedSlots(textureKey: string): readonly number[] | undefined {
  return OCCUPIED_BY_TEXTURE_KEY.get(textureKey);
}

export const FANTASY_REALMS_CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = CHARACTERS.map((c) => {
  const age = normalizeFantasyRealmsAge(c.age);
  return {
    textureKey: `tex_oprn_charset_fantasy_realms${c.sheet}`,
    characterIndex: c.index,
    label: c.name,
    ...(c.gender ? { gender: c.gender } : {}),
    ...(age ? { age } : {}),
    tags: [...new Set([c.name, c.genre, c.role, c.id, ...c.tags])],
    appearance: c.desc,
  };
});
