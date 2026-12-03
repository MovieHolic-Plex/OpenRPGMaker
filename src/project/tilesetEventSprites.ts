// project/tilesetEventSprites.ts
// 타일셋의 1×1 타일(`tile:<tilesetId>:<tileIndex>`)과 멀티타일 프리팹/구조 킷(`kit:<tilesetId>:<kitId>`)을
// 이벤트 그래픽으로 해석하는 순수 모듈. DOM·Phaser 없이 데이터 조회와 기하 계산만 맡는다.
import { CHARACTER_FOOTPRINT_AXIS_MAX } from "@/project/footprint";
import type { CharacterFootprint, Project, SectionStructureKitDef, TilesetDef } from "@/project/types";

export const TILESET_TILE_SPRITE_PREFIX = "tile:";
export const TILESET_KIT_SPRITE_PREFIX = "kit:";

export interface ParsedTilesetTileSprite {
  readonly tilesetId: string;
  readonly tileIndex: number;
}

export interface ParsedTilesetKitSprite {
  readonly tilesetId: string;
  readonly kitId: string;
}

export interface ResolvedTilesetTileSprite {
  readonly spriteId: string;
  readonly tilesetId: string;
  readonly tileset: TilesetDef;
  readonly tileIndex: number;
  readonly tileSize: number;
  readonly tilesPerRow: number;
  readonly column: number;
  readonly row: number;
  readonly frameName: string;
}

export interface ResolvedTilesetKitSprite {
  readonly spriteId: string;
  readonly tilesetId: string;
  readonly tileset: TilesetDef;
  readonly kitId: string;
  readonly kit: SectionStructureKitDef;
  readonly width: number;
  readonly height: number;
  readonly tileSize: number;
}

export function tilesetTileSpriteId(tilesetId: string, tileIndex: number): string {
  return `${TILESET_TILE_SPRITE_PREFIX}${tilesetId}:${Math.max(0, Math.trunc(tileIndex))}`;
}

export function tilesetKitSpriteId(tilesetId: string, kitId: string): string {
  return `${TILESET_KIT_SPRITE_PREFIX}${tilesetId}:${kitId}`;
}

export function parseTilesetTileSpriteId(spriteId: string | undefined): ParsedTilesetTileSprite | null {
  if (!spriteId || !spriteId.startsWith(TILESET_TILE_SPRITE_PREFIX)) return null;
  const rest = spriteId.slice(TILESET_TILE_SPRITE_PREFIX.length);
  const sep = rest.lastIndexOf(":");
  if (sep <= 0 || sep >= rest.length - 1) return null;
  const tilesetId = rest.slice(0, sep).trim();
  const rawIndex = rest.slice(sep + 1).trim();
  if (!tilesetId || !/^\d+$/u.test(rawIndex)) return null;
  const tileIndex = Number(rawIndex);
  if (!Number.isSafeInteger(tileIndex) || tileIndex < 0) return null;
  return { tilesetId, tileIndex };
}

export function parseTilesetKitSpriteId(spriteId: string | undefined): ParsedTilesetKitSprite | null {
  if (!spriteId || !spriteId.startsWith(TILESET_KIT_SPRITE_PREFIX)) return null;
  const rest = spriteId.slice(TILESET_KIT_SPRITE_PREFIX.length);
  const sep = rest.indexOf(":");
  if (sep <= 0 || sep >= rest.length - 1) return null;
  const tilesetId = rest.slice(0, sep).trim();
  const kitId = rest.slice(sep + 1).trim();
  if (!tilesetId || !kitId) return null;
  return { tilesetId, kitId };
}

export function isTilesetEventSpriteId(spriteId: string | undefined): boolean {
  return parseTilesetTileSpriteId(spriteId) !== null || parseTilesetKitSpriteId(spriteId) !== null;
}

export function resolveTilesetTileSprite(
  project: Project | undefined,
  spriteId: string | undefined,
): ResolvedTilesetTileSprite | undefined {
  if (!project) return undefined;
  const parsed = parseTilesetTileSpriteId(spriteId);
  if (!parsed) return undefined;
  const tileset = project.tilesets[parsed.tilesetId];
  if (!tileset) return undefined;
  const tileCount = Math.max(1, tileset.count || 0);
  if (parsed.tileIndex >= tileCount) return undefined;
  const tileSize = Math.max(1, tileset.tileSize || 16);
  const tilesPerRow = Math.max(1, tileset.tilesPerRow || 1);
  return {
    spriteId: tilesetTileSpriteId(parsed.tilesetId, parsed.tileIndex),
    tilesetId: parsed.tilesetId,
    tileset,
    tileIndex: parsed.tileIndex,
    tileSize,
    tilesPerRow,
    column: parsed.tileIndex % tilesPerRow,
    row: Math.floor(parsed.tileIndex / tilesPerRow),
    frameName: `tile_${parsed.tileIndex}`,
  };
}

export function resolveTilesetKitSprite(
  project: Project | undefined,
  spriteId: string | undefined,
): ResolvedTilesetKitSprite | undefined {
  if (!project) return undefined;
  const parsed = parseTilesetKitSpriteId(spriteId);
  if (!parsed) return undefined;
  const tileset = project.tilesets[parsed.tilesetId];
  if (!tileset) return undefined;
  const kit = (tileset.structureKits ?? []).find(
    (entry): entry is SectionStructureKitDef => entry.kind === "section" && entry.id === parsed.kitId,
  );
  if (!kit) return undefined;
  const width = Math.max(1, kit.width || kit.rows[0]?.tiles.length || 1);
  const height = Math.max(1, kit.height || kit.rows.length || 1);
  const tileSize = Math.max(1, kit.tileSize || tileset.tileSize || 16);
  return {
    spriteId: tilesetKitSpriteId(parsed.tilesetId, parsed.kitId),
    tilesetId: parsed.tilesetId,
    tileset,
    kitId: parsed.kitId,
    kit,
    width,
    height,
    tileSize,
  };
}

export function tilesetKitFootprint(kit: Pick<SectionStructureKitDef, "width" | "height" | "rows">): CharacterFootprint {
  const width = Math.max(1, kit.width || kit.rows[0]?.tiles.length || 1);
  const height = Math.max(1, kit.height || kit.rows.length || 1);
  return {
    width: Math.min(CHARACTER_FOOTPRINT_AXIS_MAX, width),
    height: Math.min(CHARACTER_FOOTPRINT_AXIS_MAX, height),
  };
}

export function tilesetKitPassRows(kit: SectionStructureKitDef): number {
  const fp = tilesetKitFootprint(kit);
  const specRows = kit.spec?.view?.footRows;
  if (typeof specRows === "number" && Number.isFinite(specRows) && specRows >= 1) {
    return Math.min(fp.height, Math.round(specRows));
  }
  return fp.height <= 2 ? fp.height : Math.max(1, fp.height - 1);
}

/** 타일셋 이벤트 그래픽(`tile:` / `kit:`)이 참조하는 타일셋의 번들 텍스처 키를 찾는다. */
export function tilesetEventSourceTileset(
  project: Project | undefined,
  spriteId: string | undefined,
): TilesetDef | undefined {
  return resolveTilesetTileSprite(project, spriteId)?.tileset
    ?? resolveTilesetKitSprite(project, spriteId)?.tileset;
}
