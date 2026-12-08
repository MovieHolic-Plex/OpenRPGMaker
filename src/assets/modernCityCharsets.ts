// 현대 도시 시민·직군 걷기 칩 ModernCity1~5(2026-12-07). RM2K3/EasyRPG CharSet 규격 288×256, 시트당 8명(4열×2행) × 3패턴 × 4방향.
// char-gen-v2(gemini-4-carbon, doll12 EasyRPG 2등신)로 저작하고 1차 기계 관문(strict_ok: true, 결손 0) + 2차 독립 블라인드 시각 QA(chr_sha256 이중 잠금)를 40/40 통과한 40종:
// 사복 청년 10 · 직장인 8 · 공공·안전·의료 6 · 상점·서비스 8 · 어린이·중년·노인 8. 베이스 칩 출처 크레딧: public/assets/ATTRIBUTION.md 「ModernCity1~5」.
import type { EasyRpgCharsetAsset } from "@/assets/easyrpgRtp";
import type { CharsetAge, CharsetGender, CharsetSemanticEntry } from "@/assets/charsetSemantics";
import roster from "@/assets/modernCityCharsets.json" with { type: "json" };

interface ModernCityCharacter {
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
const CHARACTERS = (roster as { characters: ModernCityCharacter[] }).characters;
const SHEETS = Array.from({ length: (roster as { sheets: number }).sheets }, (_, i) => i + 1);

export const MODERN_CITY_CHARSET_ASSETS = SHEETS.map((n) => ({
  category: "charset",
  id: `oprn-charset-modern-city${n}`,
  name: `ModernCity${n} · 현대 도시 시민·직군 · OPRN`,
  sourcePath: "char-gen-v2/catalog/modern-city-40",
  path: `assets/generated/charsets/ModernCity${n}.png`,
  fileName: `ModernCity${n}.png`,
  textureKey: `tex_oprn_charset_modern_city${n}`,
  group: "ModernCity",
})) satisfies readonly EasyRpgCharsetAsset[];

export const MODERN_CITY_CHARSET_RESOURCE_IDS: readonly string[] = MODERN_CITY_CHARSET_ASSETS.flatMap((asset) => [asset.id, asset.textureKey]);

export function resolveModernCityCharsetUrl(resourceId: string): string | null {
  const asset = MODERN_CITY_CHARSET_ASSETS.find((entry) => entry.id === resourceId || entry.textureKey === resourceId);
  return asset ? `/${asset.path}` : null;
}

export const MODERN_CITY_CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = CHARACTERS.map((c) => ({
  textureKey: `tex_oprn_charset_modern_city${c.sheet}`,
  characterIndex: c.index,
  label: c.name,
  ...(c.gender ? { gender: c.gender } : {}),
  ...(c.age ? { age: c.age } : {}),
  tags: [...new Set([c.name, c.genre, c.role, c.id, ...c.tags])],
  appearance: c.desc,
}));
