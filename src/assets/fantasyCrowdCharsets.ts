// 판타지 마을 군중·병사·학원 걷기 칩 FantasyCrowd1~6(2026-12-07). RM2K3/EasyRPG CharSet 규격 288×256, 시트당 8명(4열×2행) × 3패턴 × 4방향.
// char-gen-v2(gemini-4-carbon, doll12 EasyRPG 2등신)로 저작하고 1차 기계 관문(strict_ok: true, 결손 0) + 2차 독립 블라인드 시각 QA(chr_sha256 이중 잠금)를 48/48 통과한 48종:
// 평민 남/여 16 · 왕국 경비병 8 · 판타지 학원생 10 · 마을 어린이 6 · 마을 노인 6 · 여행자·행상 2. 베이스 칩 출처 크레딧: public/assets/ATTRIBUTION.md 「FantasyCrowd1~6」.
import type { EasyRpgCharsetAsset } from "@/assets/easyrpgRtp";
import type { CharsetAge, CharsetGender, CharsetSemanticEntry } from "@/assets/charsetSemantics";
import roster from "@/assets/fantasyCrowdCharsets.json" with { type: "json" };

interface FantasyCrowdCharacter {
  id: string;
  name: string;
  desc: string;
  genre: string;
  role: string;
  gender: CharsetGender | null;
  age: CharsetAge | null;
  tags: string[];
  sheet: number;
  index: number;
}
const CHARACTERS = (roster as { characters: FantasyCrowdCharacter[] }).characters;
const SHEETS = Array.from({ length: (roster as { sheets: number }).sheets }, (_, i) => i + 1);

export const FANTASY_CROWD_CHARSET_ASSETS = SHEETS.map((n) => ({
  category: "charset",
  id: `oprn-charset-fantasy-crowd${n}`,
  name: `FantasyCrowd${n} · 판타지 마을 군중·병사·학원 · OPRN`,
  sourcePath: "char-gen-v2/catalog/fantasy-crowd-48",
  path: `assets/generated/charsets/FantasyCrowd${n}.png`,
  fileName: `FantasyCrowd${n}.png`,
  textureKey: `tex_oprn_charset_fantasy_crowd${n}`,
  group: "FantasyCrowd",
})) satisfies readonly EasyRpgCharsetAsset[];

export const FANTASY_CROWD_CHARSET_RESOURCE_IDS: readonly string[] = FANTASY_CROWD_CHARSET_ASSETS.flatMap((asset) => [asset.id, asset.textureKey]);

export function resolveFantasyCrowdCharsetUrl(resourceId: string): string | null {
  const asset = FANTASY_CROWD_CHARSET_ASSETS.find((entry) => entry.id === resourceId || entry.textureKey === resourceId);
  return asset ? `/${asset.path}` : null;
}

export const FANTASY_CROWD_CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = CHARACTERS.map((c) => ({
  textureKey: `tex_oprn_charset_fantasy_crowd${c.sheet}`,
  characterIndex: c.index,
  label: c.name,
  ...(c.gender ? { gender: c.gender } : {}),
  ...(c.age ? { age: c.age } : {}),
  tags: [...new Set([c.name, c.genre, c.role, c.id, ...c.tags])],
  appearance: c.desc,
}));
