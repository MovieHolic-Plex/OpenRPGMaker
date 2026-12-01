// scripts/content/ogv2-floor180-p1/render_refs_desert.mts
// Floor 180 P1 Desert East (desert_east) live composer verification + 3 reference showcase PNGs.
// Run via: npx tsx scripts/content/ogv2-floor180-p1/render_refs_desert.mts

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { PNG } from "pngjs";
import pieces from "@/assets/desertEastPieces.json" with { type: "json" };
import { createDesertEastTileset, DESERT_EAST_ID } from "@/project/defaults/desertEast";
import { compactMapLayers } from "@/project/mapLayers";
import {
  composeDesertEast,
  composeDesertRoom,
  desertPaletteFromTileset,
  DESERT_MIN_SIZE,
  DESERT_ROOM_MIN,
  type DesertKind,
  type DesertResult,
  type DesertRoomKind,
} from "@/project/desertEastComposer";
import type { GameMap, TilesetDef } from "@/project/types";

type Cell = { readonly x: number; readonly y: number };

function makeDesertMap(
  id: string,
  name: string,
  width: number,
  height: number,
  lower: readonly number[],
  upper: readonly number[],
): GameMap {
  const map: GameMap = {
    id,
    name,
    tilesetId: DESERT_EAST_ID,
    width,
    height,
    lowerTiles: [...lower],
    upperTiles: [...upper],
    events: [],
  };
  compactMapLayers(map);
  return map;
}

function isCellWalkable(map: GameMap, ts: TilesetDef, x: number, y: number): boolean {
  if (x < 0 || y < 0 || x >= map.width || y >= map.height) return false;
  const idx = y * map.width + x;
  const pass = (t: number | undefined) => t === undefined || t < 0 || ts.passability[t]?.up !== false;
  const lo = map.lowerTiles[idx] ?? -1;
  if (lo < 0 || !pass(lo)) return false;
  return pass(map.lowerOverlayTiles?.[idx]) && pass(map.upperTiles[idx]) && pass(map.upperOverlayTiles?.[idx]);
}

function bfsReachable(map: GameMap, ts: TilesetDef, from: Cell): Set<number> {
  const seen = new Set<number>();
  if (!isCellWalkable(map, ts, from.x, from.y)) return seen;
  seen.add(from.y * map.width + from.x);
  const q: Cell[] = [from];
  while (q.length > 0) {
    const c = q.pop()!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = c.x + dx;
      const ny = c.y + dy;
      const k = ny * map.width + nx;
      if (nx < 0 || ny < 0 || nx >= map.width || ny >= map.height || seen.has(k)) continue;
      if (!isCellWalkable(map, ts, nx, ny)) continue;
      seen.add(k);
      q.push({ x: nx, y: ny });
    }
  }
  return seen;
}

function assertDesertInvariants(label: string, map: GameMap, ts: TilesetDef, res: DesertResult): void {
  const voidCells = map.lowerTiles.filter((t) => t < 0).length;
  if (voidCells > 0) {
    throw new Error(`${label}: found ${voidCells} unpainted (-1) lower cells!`);
  }
  if (!isCellWalkable(map, ts, res.start.x, res.start.y)) {
    throw new Error(`${label}: start (${res.start.x},${res.start.y}) is not walkable!`);
  }
  const seen = bfsReachable(map, ts, res.start);
  for (const b of res.buildings) {
    for (const d of b.doors) {
      if (isCellWalkable(map, ts, d.x, d.y)) {
        throw new Error(`${label}: building '${b.name}' (${b.kit}) door (${d.x},${d.y}) is walkable (expected solid)!`);
      }
    }
    for (const a of b.access) {
      if (!isCellWalkable(map, ts, a.x, a.y)) {
        throw new Error(`${label}: building '${b.name}' (${b.kit}) access (${a.x},${a.y}) is blocked!`);
      }
      if (!seen.has(a.y * map.width + a.x)) {
        throw new Error(`${label}: building '${b.name}' (${b.kit}) access (${a.x},${a.y}) is not BFS-reachable from start!`);
      }
    }
  }
}

function renderDesertMapPng(map: GameMap, sheet: PNG, tilesPerRow: number, tileSize = 16): Buffer {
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

const tileset = createDesertEastTileset();
const palVaried = desertPaletteFromTileset(tileset, pieces, true);
const palUnvaried = desertPaletteFromTileset(tileset, pieces, false);
if (!palVaried.varied || palUnvaried.varied) {
  throw new Error(`Unexpected palette varied flags: varied=${String(palVaried.varied)}, unvaried=${String(palUnvaried.varied)}`);
}

const sheetMeta = JSON.parse(readFileSync("src/assets/desertEastSheet.json", "utf8")) as {
  tilesPerRow: number;
  count: number;
};
const sheetPng = PNG.sync.read(readFileSync("public/assets/desert-east/desert-east-chipset.png"));
const outDir = "public/assets/desert-east-references";
mkdirSync(outDir, { recursive: true });

const showcases: readonly {
  readonly kind: DesertKind;
  readonly width: number;
  readonly height: number;
  readonly seed: number;
  readonly filename: string;
}[] = [
  { kind: "oasis", width: 46, height: 34, seed: 1, filename: "f18-oasis.png" },
  { kind: "bazaar", width: 46, height: 32, seed: 1, filename: "f18-bazaar.png" },
  { kind: "caravanserai", width: 40, height: 32, seed: 1, filename: "f18-caravanserai.png" },
];

const showcasedF18 = new Set<string>();

for (const sc of showcases) {
  const res = composeDesertEast({ width: sc.width, height: sc.height, kind: sc.kind, seed: sc.seed }, palVaried);
  const map = makeDesertMap(`de_${sc.kind}`, `DE ${sc.kind}`, sc.width, sc.height, res.lower, res.upper);
  assertDesertInvariants(sc.filename, map, tileset, res);
  const f18Used = [
    ...res.buildings.map((b) => b.kit),
    ...res.props.map((p) => p.kit),
  ].filter((id) => id.startsWith("de-f18-"));
  for (const id of f18Used) showcasedF18.add(id);

  const pngBuf = renderDesertMapPng(map, sheetPng, sheetMeta.tilesPerRow, 16);
  const outPath = `${outDir}/${sc.filename}`;
  writeFileSync(outPath, pngBuf);
  console.log(
    `[OK] ${outPath} (${sc.width * 16}x${sc.height * 16}px) — buildings=${res.buildings.length}, props=${res.props.length}, f18=[${[...new Set(f18Used)].join(", ")}]`,
  );
}

for (const reqKit of [
  "de-f18-bld-caravanserai-gate",
  "de-f18-bld-astrologer-dome",
  "de-f18-bld-spice-emporium",
  "de-f18-str-aqueduct-arch-h",
  "de-f18-prop-camel-caravan-pack",
]) {
  if (!showcasedF18.has(reqKit)) {
    throw new Error(`Expected ${reqKit} to be showcased across f18 reference renders, got: ${[...showcasedF18].join(", ")}`);
  }
}

for (const varied of [false, true] as const) {
  const pal = varied ? palVaried : palUnvaried;
  for (const kind of Object.keys(DESERT_MIN_SIZE) as DesertKind[]) {
    const minSz = DESERT_MIN_SIZE[kind];
    for (const seed of [0, 1, 2]) {
      const label = `min ${kind} ${minSz.w}x${minSz.h} seed=${seed} varied=${String(varied)}`;
      const res = composeDesertEast({ width: minSz.w, height: minSz.h, kind, seed }, pal);
      const map = makeDesertMap(`de_min_${kind}_${seed}_${String(varied)}`, label, minSz.w, minSz.h, res.lower, res.upper);
      assertDesertInvariants(label, map, tileset, res);
      if (!varied) {
        const leak = [...res.buildings.map((b) => b.kit), ...res.props.map((p) => p.kit)].find((id) => id.startsWith("de-f18-"));
        if (leak) throw new Error(`${label}: VARIED_ONLY kit leaked into unvaried output: ${leak}`);
      }
      console.log(`[VERIFY] ${label} -> buildings=${res.buildings.length}, props=${res.props.length}`);
    }
  }
}

let loungeSeen = false;
for (const varied of [false, true] as const) {
  const pal = varied ? palVaried : palUnvaried;
  for (const kind of Object.keys(DESERT_ROOM_MIN) as DesertRoomKind[]) {
    const minSz = DESERT_ROOM_MIN[kind];
    for (const seed of [0, 1, 2]) {
      const w = minSz.w + 2;
      const h = minSz.h + 2;
      const label = `room ${kind} ${w}x${h} seed=${seed} varied=${String(varied)}`;
      const r = composeDesertRoom({ width: w, height: h, kind, seed }, pal);
      const map = makeDesertMap(`de_room_${kind}_${seed}_${String(varied)}`, label, w, h, r.lower, r.upper);
      if (map.lowerTiles.some((t) => t < 0)) throw new Error(`${label}: unpainted lower tile in room!`);
      if (!isCellWalkable(map, tileset, r.start.x, r.start.y)) throw new Error(`${label}: room start blocked!`);
      for (const d of r.doors) {
        if (!isCellWalkable(map, tileset, d.x, d.y)) throw new Error(`${label}: room door (${d.x},${d.y}) blocked!`);
      }
      if (!varied && r.props.some((p) => p.kit.startsWith("de-f18-"))) {
        throw new Error(`${label}: de-f18-* leaked into unvaried room!`);
      }
      if (varied && r.props.some((p) => p.kit === "de-f18-in-hookah-divan-lounge")) loungeSeen = true;
    }
  }
}
if (!loungeSeen) {
  throw new Error("Expected de-f18-in-hookah-divan-lounge to be placed in at least one varied room!");
}
console.log("[OK] Verified all outdoor & indoor seeds 0..2 for varied=false and varied=true (including hookah divan lounge)!");
