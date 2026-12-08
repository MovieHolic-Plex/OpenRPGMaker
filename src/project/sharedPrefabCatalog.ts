// 화풍 통합 프리팹·기물 카탈로그 및 온디맨드 이식기.
//
// 원칙:
//  - 팔레트 브라우징·검색 단계에서는 50개 번들 `TilesetDef` 지연 객체를 하나도 깨우지 않고(+633MB RSS 방지),
//    정적 색인(`sharedPrefabCatalog.json`) + `BEODEUL_PLACEABLE_OBJECTS` 메타데이터만으로 카드를 그린다.
//  - 사용자가 다른 칩셋의 프리팹 카드를 실제로 골라 스탬프할 때만 그 원본 번들 정의 1개를 읽어
//    `translateTiles`(`objectStamp.ts`)로 필요한 칸만 현재 맵 타일셋 꼬리(`tileGrafts`)에 붙인다.
//  - 교차 설치된 킷 id 는 `shared:<sourceTilesetId>:<kitId>` 로 이름 공간을 분리해(`bd-object:*` 제외),
//    `modern_city` ↔ `modern_campus`(`mc-` 머리 공유)나 `monster_*` ↔ `emerald_monster_*`(같은 킷 id)에서도
//    번들 `ensure*Tileset` 갱신이 교차 설치 킷을 덮어쓰거나 지우지 않게 지킨다.
import {
  BUNDLED_EASYRPG_CHIPSET_ASSETS,
  BUNDLED_REFERENCE_CHIPSET_ASSETS,
} from "@/assets/bundled";
import {
  BEODEUL_OBJECT_IMAGE_ASSETS,
  BEODEUL_OBJECT_KIT_PREFIX,
  BEODEUL_PLACEABLE_OBJECTS,
} from "@/assets/beodeulPlaceableObjects";
import { withInlineAsset } from "@/assets/inlineAssetStore";
import type { PaletteUseGroupId, PaletteUseId } from "@/editor/panels/tilePaletteCatalog";
import { installBeodeulObjectKit } from "./defaults/beodeulPlaceableObjects";
import { bundledJson, bundledJsonLoaded, preloadBundledJson } from "./defaults/bundledJson";
import { bundledTilesetById, bundledTilesetDefinitionReady, preloadBundledTilesetDefinitions } from "./defaults/defaultAssets";
import { translateTiles } from "./objectStamp";
import { isRetiredObject } from "./retiredObjects";
import {
  tilesetArtStyleGroup,
  type ArtStyleGroupId,
  type SharedThemeGroupId,
} from "./tilesetArtStyleGroup";
import type { SectionStructureKitDef, TilesetDef } from "./types";

export const SHARED_KIT_ID_PREFIX = "shared:";
export const BEODEUL_OBJECTS_SOURCE_ID = "beodeul-placeable-objects";

interface RawSheetMeta {
  readonly id: string;
  readonly name: string;
  readonly textureKey: string;
  readonly tilesPerRow: number;
  readonly groundTile: number;
  readonly artStyle: ArtStyleGroupId;
  readonly theme: SharedThemeGroupId;
}

type RawCompactTuple = readonly [
  sheetIndex: number,
  kitId: string,
  title: string,
  use: PaletteUseGroupId,
  width: number,
  height: number,
  thumbCols: number,
  thumbTiles: readonly number[],
  thumbOverlays: readonly number[] | null,
  searchTags: string,
];

interface RawSharedPrefabCatalog {
  readonly version: number;
  readonly sheets: readonly RawSheetMeta[];
  readonly items: readonly RawCompactTuple[];
}

export interface SharedPrefabEntry {
  readonly uid: string;
  readonly sourceTilesetId: string;
  readonly sourceTilesetName: string;
  readonly kitId: string;
  readonly installedKitId: string;
  readonly title: string;
  readonly use: PaletteUseGroupId;
  readonly artStyle: ArtStyleGroupId;
  readonly theme: SharedThemeGroupId;
  readonly width: number;
  readonly height: number;
  readonly previewImageUrl: string;
  readonly previewTilesPerRow: number;
  readonly previewColumns: number;
  readonly previewTiles: readonly number[];
  readonly previewOverlays: readonly number[];
  readonly searchBlob: string;
}

const bundledTextureUrlMap = new Map<string, string>();
for (const asset of BUNDLED_EASYRPG_CHIPSET_ASSETS) {
  bundledTextureUrlMap.set(asset.textureKey, `/${asset.path}`);
}
for (const asset of BUNDLED_REFERENCE_CHIPSET_ASSETS) {
  bundledTextureUrlMap.set(asset.textureKey, `/${asset.path}`);
}

let cachedEntriesByStyle: Readonly<Record<ArtStyleGroupId, readonly SharedPrefabEntry[]>> | null = null;

export function sharedInstalledKitId(sourceTilesetId: string, kitId: string): string {
  if (sourceTilesetId === BEODEUL_OBJECTS_SOURCE_ID || kitId.startsWith(BEODEUL_OBJECT_KIT_PREFIX)) {
    return kitId;
  }
  return `${SHARED_KIT_ID_PREFIX}${sourceTilesetId}:${kitId}`;
}

export function sharedPrefabCatalogReady(): boolean {
  return bundledJsonLoaded("sharedPrefabCatalog");
}

export function ensureSharedPrefabCatalogReady(onReady?: () => void): boolean {
  if (sharedPrefabCatalogReady()) return true;
  void preloadBundledJson(["sharedPrefabCatalog"]).then(() => {
    onReady?.();
  });
  return false;
}

function beodeulPlaceableEntries(): SharedPrefabEntry[] {
  const out: SharedPrefabEntry[] = [];
  for (let index = 0; index < BEODEUL_PLACEABLE_OBJECTS.length; index += 1) {
    const obj = BEODEUL_PLACEABLE_OBJECTS[index]!;
    const asset = BEODEUL_OBJECT_IMAGE_ASSETS[index]!;
    const kitId = BEODEUL_OBJECT_KIT_PREFIX + obj.id;
    const cols = Math.min(6, Math.max(1, obj.widthTiles));
    const rows = Math.min(6, Math.max(1, obj.heightTiles));
    const tiles: number[] = [];
    for (let r = 0; r < rows; r += 1) {
      const sy = Math.min(obj.heightTiles - 1, Math.floor(((r + 0.5) * obj.heightTiles) / rows));
      const fpRow = obj.footprint[sy] ?? "";
      for (let c = 0; c < cols; c += 1) {
        const sx = Math.min(obj.widthTiles - 1, Math.floor(((c + 0.5) * obj.widthTiles) / cols));
        tiles.push(fpRow[sx] === " " ? -1 : sy * obj.widthTiles + sx);
      }
    }
    const use: PaletteUseGroupId = obj.category === "structure" ? "structure" : "decor";
    const theme: SharedThemeGroupId = obj.category === "indoor" ? "interior" : "beodeul";
    out.push({
      uid: `${BEODEUL_OBJECTS_SOURCE_ID}::${kitId}`,
      sourceTilesetId: BEODEUL_OBJECTS_SOURCE_ID,
      sourceTilesetName: "버들항 기물",
      kitId,
      installedKitId: kitId,
      title: obj.nameKo,
      use,
      artStyle: "beodeul",
      theme,
      width: obj.widthTiles,
      height: obj.heightTiles,
      previewImageUrl: withInlineAsset(`/${asset.path}`),
      previewTilesPerRow: obj.widthTiles,
      previewColumns: cols,
      previewTiles: tiles,
      previewOverlays: Array<number>(tiles.length).fill(-1),
      searchBlob: `${obj.nameKo} ${obj.id} ${obj.group} ${obj.tags.join(" ")} 버들항 기물`.toLowerCase(),
    });
  }
  return out;
}

function allEntriesByStyle(): Readonly<Record<ArtStyleGroupId, readonly SharedPrefabEntry[]>> {
  if (cachedEntriesByStyle) return cachedEntriesByStyle;
  const raw = bundledJson("sharedPrefabCatalog") as unknown as RawSharedPrefabCatalog;
  const beodeul: SharedPrefabEntry[] = beodeulPlaceableEntries();
  const monster: SharedPrefabEntry[] = [];

  for (const tuple of raw.items) {
    const [sheetIdx, kitId, title, use, width, height, thumbCols, thumbTiles, thumbOverlays, searchTags] = tuple;
    const sheet = raw.sheets[sheetIdx];
    if (!sheet) continue;
    if (isRetiredObject(sheet.id, kitId)) continue;
    const baseUrl = bundledTextureUrlMap.get(sheet.textureKey);
    if (!baseUrl) continue;
    const installedKitId = sharedInstalledKitId(sheet.id, kitId);
    const entry: SharedPrefabEntry = {
      uid: `${sheet.id}::${kitId}`,
      sourceTilesetId: sheet.id,
      sourceTilesetName: sheet.name,
      kitId,
      installedKitId,
      title,
      use,
      artStyle: sheet.artStyle,
      theme: sheet.theme,
      width,
      height,
      previewImageUrl: withInlineAsset(baseUrl),
      previewTilesPerRow: sheet.tilesPerRow,
      previewColumns: thumbCols,
      previewTiles: thumbTiles,
      previewOverlays: thumbOverlays ?? Array<number>(thumbTiles.length).fill(-1),
      searchBlob: `${title} ${kitId} ${sheet.name} ${searchTags}`.toLowerCase(),
    };
    if (sheet.artStyle === "monster") monster.push(entry);
    else beodeul.push(entry);
  }

  cachedEntriesByStyle = { beodeul, monster };
  return cachedEntriesByStyle;
}

export interface SharedPrefabFilterOptions {
  readonly theme?: SharedThemeGroupId | "all";
  readonly use?: PaletteUseId;
  readonly query?: string;
  readonly limit?: number;
}

function isEmeraldMonsterTileset(tileset: Pick<TilesetDef, "id" | "family" | "image">): boolean {
  return (
    tileset.family === "oprn-monster-emerald" ||
    tileset.id.startsWith("emerald_monster_") ||
    (tileset.image.type === "bundled" && tileset.image.id.startsWith("tex_emerald_monster_"))
  );
}

function rankEntryForQuery(entry: SharedPrefabEntry, queryLower: string, tokens: readonly string[]): number {
  const titleLower = entry.title.toLowerCase();
  if (titleLower === queryLower) return 0;
  if (titleLower.startsWith(queryLower)) return 1;
  if (tokens.every((tok) => titleLower.includes(tok))) return 2;
  return 3;
}

/**
 * 현재 맵 타일셋과 같은 화풍(`beodeul` 또는 `monster`)에 속하는 타 칩셋 프리팹 목록을 돌려준다.
 * 자기 타일셋이 이미 직접 들고 있는 킷(및 `beodeul_city` 의 `bd-object:*`)은 중복되지 않게 뺀다.
 */
export function querySharedPrefabsForTileset(
  tileset: TilesetDef,
  options: SharedPrefabFilterOptions = {},
): { readonly entries: readonly SharedPrefabEntry[]; readonly total: number } {
  const style = tilesetArtStyleGroup(tileset);
  if (!style) return { entries: [], total: 0 };
  if (!sharedPrefabCatalogReady()) return { entries: [], total: 0 };

  const pool = allEntriesByStyle()[style];
  const theme = options.theme ?? "all";
  const use = options.use ?? "all";
  const rawQuery = (options.query ?? "").trim().toLowerCase();
  const tokens = rawQuery.length > 0 ? rawQuery.split(/\s+/u).filter(Boolean) : [];
  const emeraldMap = style === "monster" && isEmeraldMonsterTileset(tileset);
  const ownKitIds = new Set((tileset.structureKits ?? []).map((k) => k.id));

  const matched: SharedPrefabEntry[] = [];
  for (const entry of pool) {
    if (entry.sourceTilesetId === tileset.id) continue;
    if (tileset.id === "beodeul_city" && entry.sourceTilesetId === BEODEUL_OBJECTS_SOURCE_ID) continue;
    // 몬스터 수집류에서 `전체` 보기일 때는 현재 맵 톤(기본 vs 에메랄드)을 맞춰 같은 킷이 두 번 뜨지 않게 한다.
    // 사용자가 명시적으로 `monster-emerald` 또는 `monster-outdoor`/`monster-indoor` 테마를 골랐을 때는 그대로 보여 준다.
    if (style === "monster" && theme === "all") {
      const entryEmerald = entry.theme === "monster-emerald";
      if (emeraldMap !== entryEmerald) continue;
    }
    if (theme !== "all" && entry.theme !== theme) continue;
    if (use !== "all" && entry.use !== use) continue;
    if (ownKitIds.has(entry.kitId) && entry.sourceTilesetId === BEODEUL_OBJECTS_SOURCE_ID) continue;
    if (tokens.length > 0 && !tokens.every((tok) => entry.searchBlob.includes(tok))) continue;
    matched.push(entry);
  }

  if (tokens.length > 0) {
    matched.sort((a, b) => rankEntryForQuery(a, rawQuery, tokens) - rankEntryForQuery(b, rawQuery, tokens));
  }

  const total = matched.length;
  const entries = options.limit !== undefined ? matched.slice(0, options.limit) : matched;
  return { entries, total };
}

function detachSharedArraysForMutation(target: TilesetDef): void {
  target.passability = [...target.passability];
  target.priority = [...target.priority];
  target.terrain = [...target.terrain];
  if (target.tileMeta) target.tileMeta = [...target.tileMeta];
  if (target.tileGrafts) target.tileGrafts = [...target.tileGrafts];
  if (target.animationStrips) target.animationStrips = [...target.animationStrips];
  if (target.structureKits) target.structureKits = [...target.structureKits];
}

export function sharedPrefabSourceReady(entry: Pick<SharedPrefabEntry, "sourceTilesetId">): boolean {
  if (entry.sourceTilesetId === BEODEUL_OBJECTS_SOURCE_ID) return true;
  return bundledTilesetDefinitionReady(entry.sourceTilesetId) ?? true;
}

export function preloadSharedPrefabSource(entry: Pick<SharedPrefabEntry, "sourceTilesetId">): Promise<void> | null {
  if (entry.sourceTilesetId === BEODEUL_OBJECTS_SOURCE_ID) return null;
  return preloadBundledTilesetDefinitions([entry.sourceTilesetId]);
}

/**
 * 프리팹 id(`shared:...`, `kit:...`, 원본 `kitId`) 또는 정확한 이름으로 후보 원본 타일셋 id 들을 찾는다.
 * 브라우저 지연 로딩(`prepare`)에서 `bundledTilesetById` 동기 XHR 폴백 없이 미리 읽어 둘 때 쓴다.
 */
export function findSharedPrefabSourceTilesetIds(rawQuery: string): string[] {
  const q = rawQuery.trim();
  if (!q || !sharedPrefabCatalogReady()) return [];
  const pools = allEntriesByStyle();
  const matched = new Set<string>();
  for (const list of [pools.beodeul, pools.monster]) {
    for (const entry of list) {
      if (entry.sourceTilesetId === BEODEUL_OBJECTS_SOURCE_ID) continue;
      if (
        entry.installedKitId === q
        || entry.kitId === q
        || `kit:${entry.sourceTilesetId}/${entry.kitId}` === q
        || entry.title === q
      ) {
        matched.add(entry.sourceTilesetId);
      }
    }
  }
  return [...matched];
}

/**
 * 선택한 공유 프리팹 1개를 대상 타일셋에 온디맨드 이식(`tileGrafts` + `structureKits`)하고 설치된 킷을 돌려준다.
 * 이미 설치된 경우 새 슬롯을 늘리지 않고 기존 킷을 즉시 반환한다(멱등).
 */
export function installSharedPrefabOnTileset(
  target: TilesetDef,
  entry: Pick<SharedPrefabEntry, "sourceTilesetId" | "kitId" | "installedKitId">,
  resolveSource: (tilesetId: string) => TilesetDef | undefined = bundledTilesetById,
): SectionStructureKitDef | undefined {
  if (target.tileSize !== 16) return undefined;

  const existing = (target.structureKits ?? []).find(
    (kit) => kit.kind === "section" && kit.id === entry.installedKitId,
  );
  if (existing && existing.kind === "section") return existing;

  if (entry.sourceTilesetId === BEODEUL_OBJECTS_SOURCE_ID) {
    detachSharedArraysForMutation(target);
    return installBeodeulObjectKit(target, entry.kitId);
  }

  const source = resolveSource(entry.sourceTilesetId);
  if (!source || source.tileSize !== target.tileSize) return undefined;
  const sourceKit = (source.structureKits ?? []).find(
    (kit) => kit.kind === "section" && kit.id === entry.kitId,
  );
  if (!sourceKit || sourceKit.kind !== "section" || !sourceKit.rows?.length) return undefined;

  const referencedTiles: number[] = [];
  for (const row of sourceKit.rows) {
    for (const t of row.tiles) if (t >= 0) referencedTiles.push(t);
    for (const t of row.upperTiles ?? []) if (t >= 0) referencedTiles.push(t);
  }
  if (referencedTiles.length === 0) return undefined;

  detachSharedArraysForMutation(target);
  const { map } = translateTiles(source, target, referencedTiles);
  const installed: SectionStructureKitDef = {
    ...structuredClone(sourceKit),
    id: entry.installedKitId,
    rows: sourceKit.rows.map((row) => ({
      tiles: row.tiles.map((t) => (t < 0 ? -1 : (map.get(t) ?? -1))),
      ...(row.upperTiles
        ? { upperTiles: row.upperTiles.map((t) => (t < 0 ? -1 : (map.get(t) ?? -1))) }
        : {}),
    })),
  };
  (target.structureKits ??= []).push(installed);
  return installed;
}
