// 3×3 거대 보스 걷기 시트 UndeadBoss1(2026-11-30).
// 셀 한 칸이 48×48px(= 16px 타일 3×3칸 1:1 도트 밀도)이며, RM2K3/EasyRPG CharSet 과 동일한 4열×2행 슬롯 × 3패턴 × 4방향(행 0 위 · 1 오른쪽 · 2 아래 · 3 왼쪽, 총 576×384px) 구조를 따른다.
// 기존 24×32 칩을 3배 확대한 믹셀(mixel)과 달리 1px 윤곽·세부 묘사를 그대로 유지하며, 몸 사각(footprint 3×3, 통행 차단 하단 2행)과 배율 1(tileSize / 16)로 동작한다.
import {
  CHARSET_SHEET_COLUMNS,
  charsetFrameIndex,
  type CharsetFrameSelection,
  type CharsetFrameSource,
  type EasyRpgCharsetAsset,
} from "@/assets/easyrpgRtp";
import type { CharsetSemanticEntry } from "@/assets/charsetSemantics";
import catalog from "@/assets/giantBossCharsets.json" with { type: "json" };

export const GIANT_BOSS_CELL_WIDTH = 48;
export const GIANT_BOSS_CELL_HEIGHT = 48;
export const GIANT_BOSS_FOOTPRINT = { width: 3, height: 3 } as const;
export const GIANT_BOSS_PASS_ROWS = 2 as const;

export interface GiantBossCharsetAsset extends EasyRpgCharsetAsset {
  readonly cellWidth: number;
  readonly cellHeight: number;
  readonly footprint: { readonly width: number; readonly height: number };
  readonly passRows: number;
  readonly occupiedSlots: readonly number[];
}

interface GiantBossSheetRecord {
  readonly sheet: number;
  readonly id: string;
  readonly textureKey: string;
  readonly fileName: string;
  readonly path: string;
  readonly cellWidth: number;
  readonly cellHeight: number;
  readonly footprint: { readonly width: number; readonly height: number };
  readonly passRows: number;
  readonly occupiedSlots: readonly number[];
}

interface GiantBossCharacterRecord {
  readonly id: string;
  readonly name: string;
  readonly desc: string;
  readonly genre: string;
  readonly role: string;
  readonly tags: readonly string[];
  readonly sheet: number;
  readonly index: number;
}

const SHEETS = (catalog as { readonly sheets: readonly GiantBossSheetRecord[] }).sheets;
const CHARACTERS = (catalog as { readonly characters: readonly GiantBossCharacterRecord[] }).characters;

export const GIANT_BOSS_CHARSET_ASSETS: readonly GiantBossCharsetAsset[] = SHEETS.map((s) => ({
  category: "charset",
  id: s.id,
  name: `${s.fileName.replace(/\.png$/u, "")} · 거대 언데드 보스(3×3) · OPRN`,
  sourcePath: "oprn/boss-charsets/undead-boss-3x3",
  path: s.path,
  fileName: s.fileName,
  textureKey: s.textureKey,
  group: "GiantBoss",
  cellWidth: s.cellWidth,
  cellHeight: s.cellHeight,
  footprint: s.footprint,
  passRows: s.passRows,
  occupiedSlots: s.occupiedSlots,
}));

export const GIANT_BOSS_CHARSET_RESOURCE_IDS: readonly string[] = GIANT_BOSS_CHARSET_ASSETS.flatMap((asset) => [
  asset.id,
  asset.textureKey,
]);

export function findGiantBossCharsetAsset(idOrTextureKey: string | undefined): GiantBossCharsetAsset | undefined {
  if (!idOrTextureKey) return undefined;
  return GIANT_BOSS_CHARSET_ASSETS.find(
    (entry) => entry.id === idOrTextureKey || entry.textureKey === idOrTextureKey,
  );
}

export function isGiantBossCharsetTextureKey(idOrTextureKey: string | undefined): boolean {
  return findGiantBossCharsetAsset(idOrTextureKey) !== undefined;
}

export function resolveGiantBossCharsetUrl(resourceId: string): string | null {
  const asset = findGiantBossCharsetAsset(resourceId);
  return asset ? `/${asset.path}` : null;
}

export function giantBossOccupiedSlots(idOrTextureKey: string): readonly number[] | undefined {
  return findGiantBossCharsetAsset(idOrTextureKey)?.occupiedSlots;
}

export function giantBossFrameSource(
  selection: CharsetFrameSelection,
  cellWidth = GIANT_BOSS_CELL_WIDTH,
  cellHeight = GIANT_BOSS_CELL_HEIGHT,
): CharsetFrameSource {
  const frameIndex = charsetFrameIndex(selection);
  const column = frameIndex % CHARSET_SHEET_COLUMNS;
  const row = Math.floor(frameIndex / CHARSET_SHEET_COLUMNS);
  return {
    x: column * cellWidth,
    y: row * cellHeight,
    width: cellWidth,
    height: cellHeight,
  };
}

/**
 * 3×3 거대 보스 시맨틱 엔트리.
 * CHARSET_SEMANTICS(288×256 전용 전수 커버리지 게이트 대상)와 분리하여 charsetQuery·피커 라벨에서 합산한다.
 */
export const GIANT_BOSS_CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = CHARACTERS.map((c) => {
  const sheet = SHEETS.find((s) => s.sheet === c.sheet) ?? SHEETS[0]!;
  return {
    textureKey: sheet.textureKey,
    characterIndex: c.index,
    label: c.name,
    gender: "none",
    tags: [...new Set([c.name, c.genre, c.role, c.id, ...c.tags])],
    appearance: c.desc,
  };
});

export function findGiantBossCharsetSemantic(
  textureKey: string,
  characterIndex: number,
): CharsetSemanticEntry | undefined {
  return GIANT_BOSS_CHARSET_SEMANTICS.find(
    (entry) => entry.textureKey === textureKey && entry.characterIndex === characterIndex,
  );
}
