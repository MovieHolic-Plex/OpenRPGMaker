// scripts/content/ogv2-floor180-p1/render_refs_wasteland.mts
// Floor-180 P1 Wasteland Ruins (wasteland_ruins) live composer verification + 3 reference showcase PNGs.
// Run via: npx tsx scripts/content/ogv2-floor180-p1/render_refs_wasteland.mts

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { PNG } from "pngjs";
import { createWastelandRuinsTileset, WASTELAND_RUINS_ID } from "@/project/defaults/wastelandRuins";
import { compactMapLayers } from "@/project/mapLayers";
import {
  composeWastelandBunkerInterior,
  composeWastelandMap,
  labelWastelandAreas,
  WASTELAND_MIN_SIZE,
  type WastelandKind,
  type WlComposeResult,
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

function bfsReachable(map: GameMap, ts: TilesetDef, sx: number, sy: number): Uint8Array {
  const seen = new Uint8Array(map.width * map.height);
  if (!isCellWalkable(map, ts, sx, sy)) return seen;
  const sIdx = sy * map.width + sx;
  seen[sIdx] = 1;
  const stack = [sIdx];
  while (stack.length > 0) {
    const cur = stack.pop()!;
    const cx = cur % map.width;
    const cy = (cur - cx) / map.width;
    for (const [nx, ny] of [
      [cx + 1, cy],
      [cx - 1, cy],
      [cx, cy + 1],
      [cx, cy - 1],
    ] as const) {
      if (nx < 0 || ny < 0 || nx >= map.width || ny >= map.height) continue;
      const nIdx = ny * map.width + nx;
      if (!seen[nIdx] && isCellWalkable(map, ts, nx, ny)) {
        seen[nIdx] = 1;
        stack.push(nIdx);
      }
    }
  }
  return seen;
}

function verifyComposition(label: string, map: GameMap, ts: TilesetDef, res: WlComposeResult): void {
  const voidCells = map.lowerTiles.filter((t) => t <= 0).length;
  if (voidCells > 0) {
    throw new Error(`${label}: found ${voidCells} unpainted or transparent (tile <= 0) lowerTiles cells!`);
  }
  if (!isCellWalkable(map, ts, res.spawn.x, res.spawn.y)) {
    throw new Error(`${label}: spawn (${res.spawn.x},${res.spawn.y}) is not walkable!`);
  }
  const seen = bfsReachable(map, ts, res.spawn.x, res.spawn.y);
  for (const area of res.areas) {
    if (!area.door) continue;
    const candidates = [
      { x: area.door.x, y: area.door.y },
      { x: area.door.x, y: area.door.y + 1 },
      { x: area.door.x, y: area.door.y + 3 },
    ];
    const ok = candidates.some(
      (pt) =>
        pt.x >= 0 &&
        pt.y >= 0 &&
        pt.x < map.width &&
        pt.y < map.height &&
        seen[pt.y * map.width + pt.x] === 1,
    );
    if (!ok) {
      throw new Error(
        `${label}: area '${area.name}' (${area.tag}) door (${area.door.x},${area.door.y}) unreachable from spawn (${res.spawn.x},${res.spawn.y})!`,
      );
    }
    if (area.tag === "vault-bunker-bay") {
      const innerX = area.door.x;
      const innerY = area.y + 3;
      if (seen[innerY * map.width + innerX] !== 1) {
        throw new Error(
          `${label}: SW open bunker bay interior (${innerX},${innerY}) is NOT BFS-reachable from spawn (${res.spawn.x},${res.spawn.y})!`,
        );
      }
    }
    if (area.tag === "shanty-fortress" || area.tag === "vault-citadel") {
      const corners = [
        { x: area.x, y: area.y + 2 },
        { x: area.x + area.w - 1, y: area.y + 2 },
        { x: area.x, y: area.y + area.h - 2 },
        { x: area.x + area.w - 1, y: area.y + area.h - 2 },
      ];
      for (const c of corners) {
        if (isCellWalkable(map, ts, c.x, c.y)) {
          throw new Error(`${label}: perimeter corner breach at (${c.x},${c.y}) in ${area.tag}!`);
        }
      }
    }
  }
}

function renderWastelandMapPng(
  map: GameMap,
  sheet: PNG,
  tilesPerRow: number,
  tileSize = 16,
  bgRgb: readonly [number, number, number] = [18, 20, 28],
): Buffer {
  const out = new PNG({ width: map.width * tileSize, height: map.height * tileSize });
  for (let i = 0; i < out.data.length; i += 4) {
    out.data[i] = bgRgb[0];
    out.data[i + 1] = bgRgb[1];
    out.data[i + 2] = bgRgb[2];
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

console.log(
  `[TILESET] ${tileset.id}: kits=${tileset.structureKits?.length ?? 0}, autotiles=${tileset.autotileGroups?.length ?? 0}`,
);

const outdoorShowcases: readonly {
  readonly kind: WastelandKind;
  readonly width: number;
  readonly height: number;
  readonly seed: number;
  readonly filename?: string;
}[] = [
  { kind: "shanty", width: 48, height: 36, seed: 1, filename: "f18-shanty.png" },
  { kind: "settlement", width: 50, height: 38, seed: 1, filename: "f18-vault-settlement.png" },
  { kind: "ruined-city", width: 52, height: 38, seed: 1 },
];

for (const sc of outdoorShowcases) {
  const map = makeBlankWastelandMap(`wl_${sc.kind}`, `WL ${sc.kind}`, sc.width, sc.height);
  const res = composeWastelandMap(map, tileset, sc.kind, sc.seed);
  compactMapLayers(map);
  const labels = labelWastelandAreas(map, res.areas);
  verifyComposition(sc.filename ?? sc.kind, map, tileset, res);

  const f18Count = res.placed.filter((p) => p.id.includes("f18")).length;
  if (f18Count < 8) {
    throw new Error(`${sc.kind}: expected rich f18 kit coverage (>=8), got ${f18Count}`);
  }

  const pngBuf = renderWastelandMapPng(map, sheetPng, sheetMeta.tilesPerRow, 16);
  if (sc.filename) {
    const outPath = `${outDir}/${sc.filename}`;
    writeFileSync(outPath, pngBuf);
    console.log(
      `[OK] ${outPath} (${sc.width * 16}x${sc.height * 16}px) — placed=${res.placed.length} (f18=${f18Count}), areas=${labels.length}: ${res.summary}`,
    );
  } else {
    console.log(
      `[VERIFY] ${sc.kind} (${sc.width * 16}x${sc.height * 16}px) — placed=${res.placed.length} (f18=${f18Count}), areas=${labels.length}: ${res.summary}`,
    );
  }
}

// Showcase 3: Rich Multi-Room Vault Bunker Interior (28x22, seed 1 -> f18-bunker-interior.png)
{
  const width = 28;
  const height = 22;
  const seed = 1;
  const filename = "f18-bunker-interior.png";
  const map = makeBlankWastelandMap("wl_bunker_interior", "Vault Bunker Interior", width, height);
  const res = composeWastelandBunkerInterior(map, tileset, seed);
  compactMapLayers(map);
  const labels = labelWastelandAreas(map, res.areas);
  verifyComposition(filename, map, tileset, res);

  const f18InUnique = new Set(res.placed.filter((p) => p.id.startsWith("wl-f18-in-")).map((p) => p.id));
  if (f18InUnique.size < 16) {
    throw new Error(`${filename}: expected >=16 unique wl-f18-in-* kits, got ${f18InUnique.size}`);
  }

  const pngBuf = renderWastelandMapPng(map, sheetPng, sheetMeta.tilesPerRow, 16, [18, 20, 28]);
  const outPath = `${outDir}/${filename}`;
  writeFileSync(outPath, pngBuf);
  console.log(
    `[OK] ${outPath} (${width * 16}x${height * 16}px) — placed=${res.placed.length} (unique f18-in=${f18InUnique.size}/18), areas=${labels.length}: ${res.summary}`,
  );
}

// Verify min-size & multi-seed stability
for (const kind of ["shanty", "settlement", "ruined-city"] as const) {
  const minSz = WASTELAND_MIN_SIZE[kind];
  for (const seed of [0, 2, 3]) {
    const map = makeBlankWastelandMap(`wl_min_${kind}_${seed}`, `WL min ${kind}`, minSz.w, minSz.h);
    const res = composeWastelandMap(map, tileset, kind, seed);
    compactMapLayers(map);
    verifyComposition(`min-${kind}-${seed}`, map, tileset, res);
    if (res.placed.length < 15) {
      throw new Error(`Low placement count on min ${kind} seed ${seed}: ${res.placed.length}`);
    }
    console.log(`[VERIFY] min ${kind} ${minSz.w}x${minSz.h} seed=${seed} -> placed=${res.placed.length}`);
  }
}
