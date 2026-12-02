// 조선·바람의 나라 걷기 칩셋 JoseonBaram1~3 (인물 24종) + BaramMonsters1~2 (필드 몬스터 16종).
// RM2000 CharSet 규격 288×256, 8슬롯 × 3프레임 × 4방향.
import type { EasyRpgCharsetAsset } from "@/assets/easyrpgRtp";
import type { CharsetAge, CharsetGender, CharsetSemanticEntry } from "@/assets/charsetSemantics";
import roster from "@/assets/joseonCharsets.json" with { type: "json" };

interface JoseonCharacter {
  readonly id: string;
  readonly name: string;
  readonly role: "class" | "npc" | "monster";
  readonly gender?: CharsetGender;
  readonly age?: CharsetAge;
  readonly desc: string;
  readonly tags: readonly string[];
  readonly sheet: number;
  readonly index: number;
  readonly source: string;
}

const ROSTER = roster as {
  readonly sheets: number;
  readonly monsterSheets?: number;
  readonly characters: readonly JoseonCharacter[];
  readonly monsters?: readonly JoseonCharacter[];
};

const HUMAN_SHEETS = Array.from({ length: ROSTER.sheets }, (_, i) => i + 1);
const MONSTER_SHEETS = Array.from({ length: ROSTER.monsterSheets ?? 0 }, (_, i) => i + 1);

export const JOSEON_CHARSET_ASSETS: readonly EasyRpgCharsetAsset[] = [
  ...HUMAN_SHEETS.map((n): EasyRpgCharsetAsset => ({
    category: "charset",
    id: `oprn-charset-joseon${n}`,
    name: `JoseonBaram${n} · 조선·바람의나라 인물 · OPRN`,
    sourcePath: "char-gen-v2/runs/joseon-baram",
    path: `assets/generated/charsets/JoseonBaram${n}.png`,
    fileName: `JoseonBaram${n}.png`,
    textureKey: `tex_oprn_charset_joseon${n}`,
    group: "JoseonBaram",
  })),
  ...MONSTER_SHEETS.map((n): EasyRpgCharsetAsset => ({
    category: "charset",
    id: `oprn-charset-baram-monsters${n}`,
    name: n === 1
      ? "BaramMonsters1 · 바람의나라·조선 몬스터 (야생 동물 8종) · OPRN"
      : n === 2
        ? "BaramMonsters2 · 바람의나라·조선 몬스터 (요괴·던전 8종) · OPRN"
        : `BaramMonsters${n} · 바람의나라·조선 몬스터 · OPRN`,
    sourcePath: n === 1 ? "monster-gen/runs/baram-sheet-01" : "monster-gen/runs/baram-wave2",
    path: `assets/generated/charsets/BaramMonsters${n}.png`,
    fileName: `BaramMonsters${n}.png`,
    textureKey: `tex_oprn_charset_baram_monsters${n}`,
    group: "BaramMonsters",
  })),
];

export const JOSEON_CHARSET_RESOURCE_IDS: readonly string[] = JOSEON_CHARSET_ASSETS.flatMap((asset) => [asset.id, asset.textureKey]);

export function resolveJoseonCharsetUrl(resourceId: string): string | null {
  const asset = JOSEON_CHARSET_ASSETS.find((entry) => entry.id === resourceId || entry.textureKey === resourceId);
  return asset ? `/${asset.path}` : null;
}

export const JOSEON_CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = [
  ...ROSTER.characters.map((c): CharsetSemanticEntry => ({
    textureKey: `tex_oprn_charset_joseon${c.sheet}`,
    characterIndex: c.index,
    label: c.name,
    ...(c.gender ? { gender: c.gender } : {}),
    ...(c.age ? { age: c.age } : {}),
    tags: [...new Set([c.name, ...c.tags, c.id])],
    appearance: c.desc,
  })),
  ...(ROSTER.monsters ?? []).map((m): CharsetSemanticEntry => ({
    textureKey: `tex_oprn_charset_baram_monsters${m.sheet}`,
    characterIndex: m.index,
    label: m.name,
    ...(m.gender ? { gender: m.gender } : {}),
    tags: [...new Set([m.name, ...m.tags, m.id])],
    appearance: m.desc,
  })),
];
