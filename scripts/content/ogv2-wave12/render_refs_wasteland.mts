// scripts/content/ogv2-wave12/render_refs_wasteland.mts
// Wave 12 Wasteland Ruins (wasteland_ruins) live composer verification + 3 reference showcase PNGs.
// Run via: npx tsx scripts/content/ogv2-wave12/render_refs_wasteland.mts

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { PNG } from "pngjs";
import { createWastelandRuinsTileset, WASTELAND_RUINS_ID } from "@/project/defaults/wastelandRuins";
import { compactMapLayers } from "@/project/mapLayers";
import {
  composeWastelandMap,
  labelWastelandAreas,
  WASTELAND_MIN_SIZE,
  type WastelandKind,
} from "@/project/wastelandComposer";
import type { GameMap, TilesetDef } from "@/project/types";

function makeBlankWastelandMap(id: string, name: string, width: number, height: number): GameMap {
  return {
    id,
    name,
    tilesetId: WASTELAND_RUINS_ID,
    width,
    height,
    lowerTiles: new Array<number>(width * height).fill(0),
    upperTiles: new Array<number>(width * height).fill(-1),
    events: [],
  };
}

function isCellWalkable(map: GameMap, ts: TilesetDef, x: number, y: number): boolean {
  if (x < 0 || y < 0 || x >= map.width || y >= map.height) return false;
  const idx = y * map.width + x;
  const pass = (t: number | undefined) => t === undefined || t < 0 || ts.passability[t]?.up !== false;
  const lo = map.lowerTiles[idx] ?? -1;
  if (lo < 0 || !pass(lo)) return false;
  return pass(map.lowerOverlayTiles?.[idx]) && pass(map.upperTiles[idx]) && pass(map.upperOverlayTiles?.[idx]);
}

function renderWastelandMapPng(map: GameMap, sheet: PNG, tilesPerRow: number, tileSize = 16): Buffer {
  const out = new PNG({ width: map.width * tileSize, height: map.height * tileSize });
  for (let i = 0; i < out.data.length; i += 4) {
    out.data[i] = 28;
    out.data[i + 1] = 24;
    out.data[i + 2] = 22;
    out.data[i + 3] = 255;
  }

  const blitTile = (tileId: number | undefined, gx: number, gy: number): void => {
    if (tileId === undefined || tileId < 0) return;
    const sx0 = (tileId % tilesPerRow) * tileSize;
    const sy0 = Math.floor(tileId / tilesPerRow) * tileSize;
    if (sy0 + tileSize > sheet.height) return;
    const dx0 = gx * tileSize;
    const dy0 = gy * tileSize;
    for (let py = 0; py < tileSize; py++) {
      for (let px = 0; px < tileSize; px++) {
        const si = ((sy0 + py) * sheet.width + (sx0 + px)) * 4;
        const sa = sheet.data[si + 3]!;
        if (sa === 0) continue;
        const di = ((dy0 + py) * out.width + (dx0 + px)) * 4;
        if (sa === 255) {
          out.data[di] = sheet.data[si]!;
          out.data[di + 1] = sheet.data[si + 1]!;
          out.data[di + 2] = sheet.data[si + 2]!;
          out.data[di + 3] = 255;
        } else {
          const inv = 255 - sa;
          out.data[di] = Math.round((sheet.data[si]! * sa + out.data[di]! * inv) / 255);
          out.data[di + 1] = Math.round((sheet.data[si + 1]! * sa + out.data[di + 1]! * inv) / 255);
          out.data[di + 2] = Math.round((sheet.data[si + 2]! * sa + out.data[di + 2]! * inv) / 255);
          out.data[di + 3] = 255;
        }
      }
    }
  };

  for (let y = 0; y < map.height; y++) {
    for (let x = 0; x < map.width; x++) {
      const idx = y * map.width + x;
      blitTile(map.lowerTiles[idx], x, y);
      for (const st of map.lowerTileStacks?.[idx] ?? []) blitTile(st, x, y);
      blitTile(map.lowerOverlayTiles?.[idx], x, y);
      blitTile(map.upperTiles[idx], x, y);
      for (const st of map.upperTileStacks?.[idx] ?? []) blitTile(st, x, y);
      blitTile(map.upperOverlayTiles?.[idx], x, y);
    }
  }
  return PNG.sync.write(out);
}

const tileset = createWastelandRuinsTileset();
const sheetMeta = JSON.parse(readFileSync("src/assets/wastelandRuinsSheet.json", "utf8")) as {
  tilesPerRow: number;
  count: number;
};
const sheetPng = PNG.sync.read(readFileSync("public/assets/wasteland-ruins/wasteland-ruins-chipset.png"));
const outDir = "public/assets/wasteland-ruins-references";
mkdirSync(outDir, { recursive: true });

const showcases: readonly {
  readonly kind: WastelandKind;
  readonly width: number;
  readonly height: number;
  readonly seed: number;
  readonly filename: string;
}[] = [
  { kind: "shanty", width: 48, height: 36, seed: 1, filename: "w12-shanty-fortress.png" },
  { kind: "settlement", width: 50, height: 38, seed: 1, filename: "w12-vault-outpost.png" },
  { kind: "ruined-city", width: 52, height: 38, seed: 1, filename: "w12-highway-salvage.png" },
];

for (const sc of showcases) {
  const map = makeBlankWastelandMap(`wl_${sc.kind}`, `WL ${sc.kind}`, sc.width, sc.height);
  const res = composeWastelandMap(map, tileset, sc.kind, sc.seed);
  compactMapLayers(map);
  const labels = labelWastelandAreas(map, res.areas);
  const voidCells = map.lowerTiles.filter((t) => t < 0).length;
  if (voidCells > 0) {
    throw new Error(`${sc.filename}: found ${voidCells} unpainted lowerTiles cells!`);
  }
  if (!isCellWalkable(map, tileset, res.spawn.x, res.spawn.y)) {
    throw new Error(`${sc.filename}: spawn (${res.spawn.x},${res.spawn.y}) is not walkable!`);
  }
  const pngBuf = renderWastelandMapPng(map, sheetPng, sheetMeta.tilesPerRow, 16);
  const outPath = `${outDir}/${sc.filename}`;
  writeFileSync(outPath, pngBuf);
  console.log(
    `[OK] ${outPath} (${sc.width * 16}x${sc.height * 16}px) — placed=${res.placed.length}, areas=${labels.length}: ${res.summary}`,
  );
}

for (const kind of ["shanty", "settlement", "ruined-city"] as const) {
  const minSz = WASTELAND_MIN_SIZE[kind];
  for (const seed of [0, 2, 3]) {
    const map = makeBlankWastelandMap(`wl_min_${kind}_${seed}`, `WL min ${kind}`, minSz.w, minSz.h);
    const res = composeWastelandMap(map, tileset, kind, seed);
    compactMapLayers(map);
    if (res.placed.length < 15) {
      throw new Error(`Low placement count on min ${kind} seed ${seed}: ${res.placed.length}`);
    }
    if (!isCellWalkable(map, tileset, res.spawn.x, res.spawn.y)) {
      throw new Error(`Min ${kind} seed ${seed}: spawn blocked!`);
    }
    console.log(`[VERIFY] min ${kind} ${minSz.w}x${minSz.h} seed=${seed} -> placed=${res.placed.length}`);
  }
}
