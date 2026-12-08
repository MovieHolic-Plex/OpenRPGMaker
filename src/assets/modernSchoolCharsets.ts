// 현대 학원 학생·교사 걷기 칩 ModernSchool1~4(2026-12-07). RM2K3/EasyRPG CharSet 규격 288×256, 시트당 8명(4열×2행) × 3패턴 × 4방향.
// char-gen-v2(gemini-4-carbon, doll12 EasyRPG 2등신)로 저작하고 1차 기계 관문(strict_ok: true, 결손 0) + 2차 독립 블라인드 시각 QA(chr_sha256 이중 잠금)를 32/32 통과한 32종:
// 남학생 1~10 · 여학생 1~10 · 동아리 4 · 교사·학교 스태프 8. 베이스 칩 출처 크레딧: public/assets/ATTRIBUTION.md 「ModernSchool1~4」.
import type { EasyRpgCharsetAsset } from "@/assets/easyrpgRtp";
import type { CharsetAge, CharsetGender, CharsetSemanticEntry } from "@/assets/charsetSemantics";
import roster from "@/assets/modernSchoolCharsets.json" with { type: "json" };

interface ModernSchoolCharacter {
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
const CHARACTERS = (roster as { characters: ModernSchoolCharacter[] }).characters;
const SHEETS = Array.from({ length: (roster as { sheets: number }).sheets }, (_, i) => i + 1);

export const MODERN_SCHOOL_CHARSET_ASSETS = SHEETS.map((n) => ({
  category: "charset",
  id: `oprn-charset-modern-school${n}`,
  name: `ModernSchool${n} · 현대 학원 학생·교사 · OPRN`,
  sourcePath: "char-gen-v2/catalog/modern-school-32",
  path: `assets/generated/charsets/ModernSchool${n}.png`,
  fileName: `ModernSchool${n}.png`,
  textureKey: `tex_oprn_charset_modern_school${n}`,
  group: "ModernSchool",
})) satisfies readonly EasyRpgCharsetAsset[];

export const MODERN_SCHOOL_CHARSET_RESOURCE_IDS: readonly string[] = MODERN_SCHOOL_CHARSET_ASSETS.flatMap((asset) => [asset.id, asset.textureKey]);

export function resolveModernSchoolCharsetUrl(resourceId: string): string | null {
  const asset = MODERN_SCHOOL_CHARSET_ASSETS.find((entry) => entry.id === resourceId || entry.textureKey === resourceId);
  return asset ? `/${asset.path}` : null;
}

export const MODERN_SCHOOL_CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = CHARACTERS.map((c) => ({
  textureKey: `tex_oprn_charset_modern_school${c.sheet}`,
  characterIndex: c.index,
  label: c.name,
  ...(c.gender ? { gender: c.gender } : {}),
  ...(c.age ? { age: c.age } : {}),
  tags: [...new Set([c.name, c.genre, c.role, c.id, ...c.tags])],
  appearance: c.desc,
}));
