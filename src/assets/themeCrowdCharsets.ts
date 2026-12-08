// 동양·무협·SF·사이버 테마 군중 걷기 칩 ThemeCrowd1~4(2026-12-07). RM2K3/EasyRPG CharSet 규격 288×256, 시트당 8명(4열×2행) × 3패턴 × 4방향.
// char-gen-v2(gemini-4-carbon, doll12 EasyRPG 2등신)로 저작하고 1차 기계 관문(strict_ok: true, 결손 0) + 2차 독립 블라인드 시각 QA(chr_sha256 이중 잠금)를 32/32 통과한 32종:
// 조선·무협 백성/문하생/관군 16 · SF 연구원/보안/함대 8 · 사이버 시민 8. 베이스 칩 출처 크레딧: public/assets/ATTRIBUTION.md 「ThemeCrowd1~4」.
import type { EasyRpgCharsetAsset } from "@/assets/easyrpgRtp";
import type { CharsetAge, CharsetGender, CharsetSemanticEntry } from "@/assets/charsetSemantics";
import roster from "@/assets/themeCrowdCharsets.json" with { type: "json" };

interface ThemeCrowdCharacter {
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
const CHARACTERS = (roster as { characters: ThemeCrowdCharacter[] }).characters;
const SHEETS = Array.from({ length: (roster as { sheets: number }).sheets }, (_, i) => i + 1);

export const THEME_CROWD_CHARSET_ASSETS = SHEETS.map((n) => ({
  category: "charset",
  id: `oprn-charset-theme-crowd${n}`,
  name: `ThemeCrowd${n} · 동양·무협·SF·사이버 군중 · OPRN`,
  sourcePath: "char-gen-v2/catalog/theme-crowd-32",
  path: `assets/generated/charsets/ThemeCrowd${n}.png`,
  fileName: `ThemeCrowd${n}.png`,
  textureKey: `tex_oprn_charset_theme_crowd${n}`,
  group: "ThemeCrowd",
})) satisfies readonly EasyRpgCharsetAsset[];

export const THEME_CROWD_CHARSET_RESOURCE_IDS: readonly string[] = THEME_CROWD_CHARSET_ASSETS.flatMap((asset) => [asset.id, asset.textureKey]);

export function resolveThemeCrowdCharsetUrl(resourceId: string): string | null {
  const asset = THEME_CROWD_CHARSET_ASSETS.find((entry) => entry.id === resourceId || entry.textureKey === resourceId);
  return asset ? `/${asset.path}` : null;
}

export const THEME_CROWD_CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = CHARACTERS.map((c) => ({
  textureKey: `tex_oprn_charset_theme_crowd${c.sheet}`,
  characterIndex: c.index,
  label: c.name,
  ...(c.gender ? { gender: c.gender } : {}),
  ...(c.age ? { age: c.age } : {}),
  tags: [...new Set([c.name, c.genre, c.role, c.id, ...c.tags])],
  appearance: c.desc,
}));
