import { writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { bundledChipsetFrameCount } from "../src/assets/bundled";
import { classifyPaletteUse, shortPaletteName, type PaletteUseGroupId } from "../src/editor/panels/tilePaletteCatalog";
import { defaultTilesets } from "../src/project/defaults/defaultAssets";
import { isRetiredObject } from "../src/project/retiredObjects";
import {
  sharedThemeGroupForTilesetId,
  tilesetArtStyleGroup,
  type ArtStyleGroupId,
  type SharedThemeGroupId,
} from "../src/project/tilesetArtStyleGroup";
import type { SectionStructureKitDef, TilesetDef } from "../src/project/types";

export interface SharedPrefabSheetMeta {
  readonly id: string;
  readonly name: string;
  readonly textureKey: string;
  readonly tilesPerRow: number;
  readonly groundTile: number;
  readonly artStyle: ArtStyleGroupId;
  readonly theme: SharedThemeGroupId;
}

export type SharedPrefabCompactTuple = readonly [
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

export interface SharedPrefabCatalogJson {
  readonly version: 1;
  readonly sheets: readonly SharedPrefabSheetMeta[];
  readonly items: readonly SharedPrefabCompactTuple[];
}

function findGroundTile(tileset: TilesetDef, frames: number): number {
  const grass = tileset.tileGroups?.find((group) => /풀밭|잔디|바닥|마루|grass|floor/iu.test(`${group.name ?? ""} ${group.id}`));
  const candidate = (grass?.tileIds ?? []).find((t) => t >= 0 && t < frames);
  if (candidate !== undefined) return candidate;
  for (let i = 0; i < Math.min(frames, tileset.priority.length); i += 1) {
    if (tileset.priority[i] === "lower" && tileset.passability[i]?.down) return i;
  }
  return -1;
}

function buildThumb(
  kit: SectionStructureKitDef,
  ground: number,
): { readonly cols: number; readonly tiles: number[]; readonly overlays: number[] | null } {
  const w = Math.max(1, kit.width || kit.rows[0]?.tiles.length || 1);
  const h = Math.max(1, kit.height || kit.rows.length || 1);
  if (w <= 4 && h <= 4) {
    const cols = 4;
    const rows = 4;
    const tiles = Array<number>(cols * rows).fill(ground);
    const overlays = Array<number>(cols * rows).fill(-1);
    const ox = Math.floor((cols - w) / 2);
    const oy = Math.max(0, Math.floor((rows - h) / 2));
    let hasOverlay = false;
    for (let y = 0; y < h; y += 1) {
      const row = kit.rows[y];
      for (let x = 0; x < w; x += 1) {
        const idx = (oy + y) * cols + (ox + x);
        const upper = row?.upperTiles?.[x] ?? -1;
        const lower = row?.tiles[x] ?? -1;
        if (upper >= 0) {
          tiles[idx] = lower >= 0 ? lower : ground;
          overlays[idx] = upper;
          hasOverlay = true;
        } else if (lower >= 0) {
          tiles[idx] = lower;
        }
      }
    }
    return { cols, tiles, overlays: hasOverlay ? overlays : null };
  }
  const cols = Math.min(6, w);
  const rows = Math.min(6, h);
  const tiles: number[] = [];
  const overlays: number[] = [];
  let hasOverlay = false;
  for (let r = 0; r < rows; r += 1) {
    const sy = Math.min(h - 1, Math.floor(((r + 0.5) * h) / rows));
    const row = kit.rows[sy];
    for (let c = 0; c < cols; c += 1) {
      const sx = Math.min(w - 1, Math.floor(((c + 0.5) * w) / cols));
      const upper = row?.upperTiles?.[sx] ?? -1;
      const lower = row?.tiles[sx] ?? -1;
      if (upper >= 0 && lower >= 0) {
        tiles.push(lower);
        overlays.push(upper);
        hasOverlay = true;
      } else if (upper >= 0) {
        tiles.push(ground);
        overlays.push(upper);
        hasOverlay = true;
      } else {
        tiles.push(lower >= 0 ? lower : ground);
        overlays.push(-1);
      }
    }
  }
  return { cols, tiles, overlays: hasOverlay ? overlays : null };
}

function compactSearchTags(kit: SectionStructureKitDef, title: string): string {
  const raw = [
    ...(kit.ai?.tags ?? []),
    kit.name !== title ? kit.name : "",
  ]
    .join(" ")
    .toLowerCase()
    .split(/[\s,()·/]+/u)
    .filter((tok) => tok.length >= 2 && !title.toLowerCase().includes(tok));
  return [...new Set(raw)].slice(0, 8).join(" ");
}

function main(): void {
  const dict = defaultTilesets();
  const sheets: SharedPrefabSheetMeta[] = [];
  const items: SharedPrefabCompactTuple[] = [];

  for (const id of Object.keys(dict)) {
    const ts = dict[id]!;
    const artStyle = tilesetArtStyleGroup(ts);
    const theme = sharedThemeGroupForTilesetId(id);
    if (!artStyle || !theme || ts.image.type !== "bundled") continue;
    const frames = bundledChipsetFrameCount(ts.image.id);
    const graftTargets = new Set((ts.tileGrafts ?? []).map((g) => g.targetTile));
    const validKits: SectionStructureKitDef[] = [];

    for (const kit of ts.structureKits ?? []) {
      if (kit.kind !== "section" || !kit.rows?.length) continue;
      if (isRetiredObject(id, kit.id)) continue;
      const upperTiles = kit.rows.flatMap((r) => r.upperTiles ?? []).filter((t) => t >= 0);
      const lowerTiles = kit.rows.flatMap((r) => r.tiles ?? []).filter((t) => t >= 0);
      const allTiles = [...upperTiles, ...lowerTiles];
      if (allTiles.length === 0) continue;
      if (allTiles.some((t) => graftTargets.has(t) || t >= frames)) continue;
      const role = String(kit.ai?.role ?? "prop");
      // 1층 불투명 순수 땅/물 조각(오토타일 가장자리 바탕색 문제)은 제외하고 기물·건물·소품·길구간 위주로 색인한다.
      if (upperTiles.length === 0 && (role === "ground" || role === "water")) continue;
      validKits.push(kit);
    }

    if (validKits.length === 0) continue;
    const groundTile = findGroundTile(ts, frames);
    const sheetIndex = sheets.length;
    sheets.push({
      id,
      name: ts.name,
      textureKey: ts.image.id,
      tilesPerRow: ts.tilesPerRow,
      groundTile,
      artStyle,
      theme,
    });

    for (const kit of validKits) {
      const rawName = kit.name?.trim() || kit.id;
      const title = shortPaletteName(rawName);
      const role = String(kit.ai?.role ?? "prop");
      const use = classifyPaletteUse({
        kind: "prefab",
        name: rawName,
        id: kit.id,
        role,
        tags: kit.ai?.tags ?? [],
      });
      const thumb = buildThumb(kit, groundTile);
      items.push([
        sheetIndex,
        kit.id,
        title,
        use,
        Math.max(1, kit.width || 1),
        Math.max(1, kit.height || 1),
        thumb.cols,
        thumb.tiles,
        thumb.overlays,
        compactSearchTags(kit, title),
      ]);
    }
  }

  const out: SharedPrefabCatalogJson = { version: 1, sheets, items };
  const outPath = resolve(import.meta.dirname, "../src/assets/sharedPrefabCatalog.json");
  const text = JSON.stringify(out);
  writeFileSync(outPath, text + "\n", "utf8");
  console.log(`[shared-prefab-catalog] wrote ${items.length} kits across ${sheets.length} sheets (${Math.round(text.length / 1024)} KB) -> ${outPath}`);
}

main();
