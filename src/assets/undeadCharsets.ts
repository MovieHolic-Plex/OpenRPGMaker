// 좀비·언데드 걷기 칩 Undead1~2(2026-11-30). RM2K3/EasyRPG CharSet 규격 288×256, 시트당 8종(4열×2행) × 3패턴 × 4방향(행 0 위 · 1 오른쪽 · 2 아래 · 3 왼쪽).
// char-gen-v2(gemini-4-carbon, full12 모드)로 공식 EasyRPG RTP Actor/People 16개 베이스 뼈대의 12프레임 보행 역학을 보존해 저작하고,
// 1차 기계 관문(strict_ok: true, 결손 0) + 2차 독립 블라인드 시각 QA(qa_verdict.json chr_sha256 이중 잠금)를 통과한 16종:
// 현대 감염 좀비·구울 8종(시민·여학생·직장인·경찰·방호복·간호사·변이 거구·구울) + 판타지·동서양 언데드 8종(역병 농부·드라우그 기사·해골 보병·해골 사수·미라·강시·밴시·누더기 골렘).
// 베이스 칩 출처 크레딧: public/assets/ATTRIBUTION.md 「Undead1~2」.
import type { EasyRpgCharsetAsset } from "@/assets/easyrpgRtp";
import type { CharsetAge, CharsetGender, CharsetSemanticEntry } from "@/assets/charsetSemantics";
import roster from "@/assets/undeadCharsets.json" with { type: "json" };

interface UndeadCharacter {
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
const CHARACTERS = (roster as { characters: UndeadCharacter[] }).characters;
const SHEETS = Array.from({ length: (roster as { sheets: number }).sheets }, (_, i) => i + 1);

export const UNDEAD_CHARSET_ASSETS = SHEETS.map((n) => ({
  category: "charset",
  id: `oprn-charset-undead${n}`,
  name: `Undead${n} · 좀비·언데드 · OPRN`,
  sourcePath: "char-gen-v2/catalog/undead-16",
  path: `assets/generated/charsets/Undead${n}.png`,
  fileName: `Undead${n}.png`,
  textureKey: `tex_oprn_charset_undead${n}`,
  group: "Undead",
})) satisfies readonly EasyRpgCharsetAsset[];

export const UNDEAD_CHARSET_RESOURCE_IDS: readonly string[] = UNDEAD_CHARSET_ASSETS.flatMap((asset) => [asset.id, asset.textureKey]);

export function resolveUndeadCharsetUrl(resourceId: string): string | null {
  const asset = UNDEAD_CHARSET_ASSETS.find((entry) => entry.id === resourceId || entry.textureKey === resourceId);
  return asset ? `/${asset.path}` : null;
}

/** 조수가 이름·종류·외형으로 찾는 라벨(charsetSemantics 에 합쳐진다). 외형 문장은 명단의 desc. */
export const UNDEAD_CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = CHARACTERS.map((c) => ({
  textureKey: `tex_oprn_charset_undead${c.sheet}`,
  characterIndex: c.index,
  label: c.name,
  ...(c.gender ? { gender: c.gender } : {}),
  ...(c.age ? { age: c.age } : {}),
  tags: [...new Set([c.name, c.genre, c.role, c.id, ...c.tags])],
  appearance: c.desc,
}));
