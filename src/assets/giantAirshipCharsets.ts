// 3×3 대형 비행선 걷기/비행 시트 GiantAirships1(2026-12-01).
// 셀 한 칸이 48×48px(= 16px 타일 3×3칸 1:1 도트 밀도)이며, RM2K3/EasyRPG CharSet 과 동일한 4열×2행 슬롯 × 3패턴 × 4방향(행 0 위 · 1 오른쪽 · 2 아래 · 3 왼쪽, 총 576×384px) 구조를 따른다.
// 탈것(system.vehicles airship, size:"giant")과 3×3 맵 이벤트(배율 1 = tileSize/16, footprint 3×3, passRows 2) 양쪽에서 믹셀 없는 1:1 해상도로 동작한다.
import {
  CHARSET_SHEET_COLUMNS,
  charsetFrameIndex,
  type CharsetFrameSelection,
  type CharsetFrameSource,
  type EasyRpgCharsetAsset,
} from "@/assets/easyrpgRtp";
import type { CharsetSemanticEntry } from "@/assets/charsetSemantics";
import catalog from "@/assets/giantAirshipCharsets.json" with { type: "json" };

export const GIANT_AIRSHIP_CELL_WIDTH = 48;
export const GIANT_AIRSHIP_CELL_HEIGHT = 48;
export const GIANT_AIRSHIP_FOOTPRINT = { width: 3, height: 3 } as const;
export const GIANT_AIRSHIP_PASS_ROWS = 2 as const;
export const GIANT_AIRSHIP_CHARSET_RESOURCE_ID = "oprn-giant-airship1";
export const GIANT_AIRSHIP_CHARSET_TEXTURE_KEY = "tex_oprn_giant_airship1";
export const GIANT_AIRSHIP_MAX_CHARACTER_INDEX = 3;

export interface GiantAirshipCharsetAsset extends EasyRpgCharsetAsset {
  readonly cellWidth: number;
  readonly cellHeight: number;
  readonly footprint: { readonly width: number; readonly height: number };
  readonly passRows: number;
  readonly occupiedSlots: readonly number[];
}

interface GiantAirshipSheetRecord {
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

interface GiantAirshipCharacterRecord {
  readonly id: string;
  readonly name: string;
  readonly desc: string;
  readonly genre: string;
  readonly role: string;
  readonly tags: readonly string[];
  readonly sheet: number;
  readonly index: number;
}

const SHEETS = (catalog as { readonly sheets: readonly GiantAirshipSheetRecord[] }).sheets;
const CHARACTERS = (catalog as { readonly characters: readonly GiantAirshipCharacterRecord[] }).characters;

export const GIANT_AIRSHIP_CHARSET_ASSETS: readonly GiantAirshipCharsetAsset[] = SHEETS.map((s) => ({
  category: "charset",
  id: s.id,
  name: `${s.fileName.replace(/\.png$/u, "")} · 대형 비행선(3×3) · OPRN`,
  sourcePath: "oprn/vehicles/giant-airships-3x3",
  path: s.path,
  fileName: s.fileName,
  textureKey: s.textureKey,
  group: "GiantAirship",
  cellWidth: s.cellWidth,
  cellHeight: s.cellHeight,
  footprint: s.footprint,
  passRows: s.passRows,
  occupiedSlots: s.occupiedSlots,
}));

export const GIANT_AIRSHIP_CHARSET_RESOURCE_IDS: readonly string[] = GIANT_AIRSHIP_CHARSET_ASSETS.flatMap((asset) => [
  asset.id,
  asset.textureKey,
]);

export function findGiantAirshipCharsetAsset(idOrTextureKey: string | undefined): GiantAirshipCharsetAsset | undefined {
  if (!idOrTextureKey) return undefined;
  return GIANT_AIRSHIP_CHARSET_ASSETS.find(
    (entry) => entry.id === idOrTextureKey || entry.textureKey === idOrTextureKey,
  );
}

export function isGiantAirshipCharsetTextureKey(idOrTextureKey: string | undefined): boolean {
  return findGiantAirshipCharsetAsset(idOrTextureKey) !== undefined;
}

export function resolveGiantAirshipCharsetUrl(resourceId: string): string | null {
  const asset = findGiantAirshipCharsetAsset(resourceId);
  return asset ? `/${asset.path}` : null;
}

export function giantAirshipOccupiedSlots(idOrTextureKey: string): readonly number[] | undefined {
  return findGiantAirshipCharsetAsset(idOrTextureKey)?.occupiedSlots;
}

export function giantAirshipFrameSource(
  selection: CharsetFrameSelection,
  cellWidth = GIANT_AIRSHIP_CELL_WIDTH,
  cellHeight = GIANT_AIRSHIP_CELL_HEIGHT,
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
 * 3×3 대형 비행선 시맨틱 엔트리.
 * CHARSET_SEMANTICS(288×256 전용 전수 커버리지 게이트 대상)와 분리하여 charsetQuery·피커 라벨에서 합산한다.
 */
export const GIANT_AIRSHIP_CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = CHARACTERS.map((c) => {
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

export function findGiantAirshipCharsetSemantic(
  textureKey: string,
  characterIndex: number,
): CharsetSemanticEntry | undefined {
  return GIANT_AIRSHIP_CHARSET_SEMANTICS.find(
    (entry) => entry.textureKey === textureKey && entry.characterIndex === characterIndex,
  );
}
