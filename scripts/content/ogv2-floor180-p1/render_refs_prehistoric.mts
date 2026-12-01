// scripts/content/ogv2-floor180-p1/render_refs_prehistoric.mts
// Floor-180 P1 Prehistoric (prehistoric) live composer verification + 3 reference showcase PNGs.
// Run via: npx tsx scripts/content/ogv2-floor180-p1/render_refs_prehistoric.mts

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { PNG } from "pngjs";
import { tilePassability } from "@/project/collision";
import { createPrehistoricTileset } from "@/project/defaults/prehistoric";
import {
  composePrehistoric,
  PREHISTORIC_MIN_SIZE,
  PREHISTORIC_OUTDOOR_STYLES,
  PREHISTORIC_ROOM_STYLES,
  prehistoricPaletteFromTileset,
  type PrehistoricCell,
  type PrehistoricResult,
  type PrehistoricStyle,
} from "@/project/prehistoricComposer";
import type { TilesetDef } from "@/project/types";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "../../..");

function isWalkableCell(ts: TilesetDef, res: PrehistoricResult, width: number, height: number, x: number, y: number): boolean {
  if (x < 0 || y < 0 || x >= width || y >= height) return false;
  const idx = y * width + x;
  const p = tilePassability(ts, res.lower[idx] ?? -1, res.upper[idx] ?? -1);
  return Boolean(p.up && p.down && p.left && p.right);
}

function bfsReachable(ts: TilesetDef, res: PrehistoricResult, width: number, height: number, from: PrehistoricCell): Set<number> {
  const seen = new Set<number>();
  if (!isWalkableCell(ts, res, width, height, from.x, from.y)) return seen;
  seen.add(from.y * width + from.x);
  const q: PrehistoricCell[] = [from];
  while (q.length > 0) {
    const cur = q.pop()!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = cur.x + dx;
      const ny = cur.y + dy;
      const nk = ny * width + nx;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height || seen.has(nk)) continue;
      if (!isWalkableCell(ts, res, width, height, nx, ny)) continue;
      seen.add(nk);
      q.push({ x: nx, y: ny });
    }
  }
  return seen;
}

function assertPrehistoricInvariants(
  label: string,
  style: PrehistoricStyle,
  width: number,
  height: number,
  res: PrehistoricResult,
  ts: TilesetDef,
): void {
  const voidCount = res.lower.filter((t) => t < 0).length;
  if (voidCount > 0) {
    throw new Error(`[${label}] found ${voidCount} unpainted lower tiles`);
  }
  if (!isWalkableCell(ts, res, width, height, res.start.x, res.start.y)) {
    throw new Error(`[${label}] start (${res.start.x},${res.start.y}) is blocked`);
  }

  const seen = bfsReachable(ts, res, width, height, res.start);
  const indoor = (PREHISTORIC_ROOM_STYLES as readonly string[]).includes(style);

  if (!indoor) {
    if (res.buildings.length === 0) {
      throw new Error(`[${label}] outdoor map placed 0 buildings`);
    }
    for (const bld of res.buildings) {
      if (bld.doors.length === 0) {
        throw new Error(`[${label}] building ${bld.kit} has 0 door cells`);
      }
      for (const d of bld.doors) {
        if (isWalkableCell(ts, res, width, height, d.x, d.y)) {
          throw new Error(`[${label}] ${bld.name} (${bld.kit}) door (${d.x},${d.y}) is NOT blocked`);
        }
      }
      for (const a of bld.access) {
        if (!isWalkableCell(ts, res, width, height, a.x, a.y)) {
          throw new Error(`[${label}] ${bld.name} (${bld.kit}) access (${a.x},${a.y}) is blocked`);
        }
        if (!seen.has(a.y * width + a.x)) {
          throw new Error(`[${label}] ${bld.name} (${bld.kit}) access (${a.x},${a.y}) is unreachable from start (${res.start.x},${res.start.y})`);
        }
      }
      const front = bld.access[Math.floor((bld.access.length - 1) / 2)]!;
      const hasLanding = [
        { x: front.x, y: front.y + 1 },
        { x: front.x - 1, y: front.y + 1 },
        { x: front.x + 1, y: front.y + 1 },
        { x: front.x, y: front.y + 2 },
      ].some((c) => isWalkableCell(ts, res, width, height, c.x, c.y));
      if (!hasLanding) {
        throw new Error(`[${label}] ${bld.name} (${bld.kit}) front (${front.x},${front.y}) lacks exterior landing`);
      }
    }
  } else {
    if (res.exits.length === 0 || res.exits.length > 4) {
      throw new Error(`[${label}] indoor exit count ${res.exits.length} out of range 1..4`);
    }
    for (let i = 1; i < res.exits.length; i++) {
      if (res.exits[i]!.x !== res.exits[i - 1]!.x + 1) {
        throw new Error(`[${label}] indoor bottom-row exits are non-contiguous`);
      }
    }
    for (const ex of res.exits) {
      if (!seen.has(ex.y * width + ex.x)) {
        throw new Error(`[${label}] indoor exit (${ex.x},${ex.y}) unreachable from start`);
      }
    }
    let totalWalk = 0;
    for (let y = 0; y < height; y++) {
      for (let x = 0; x < width; x++) {
        if (isWalkableCell(ts, res, width, height, x, y)) totalWalk++;
      }
    }
    const mid = res.exits[Math.floor(res.exits.length / 2)]!;
    const exitSet = new Set(res.exits.map((c) => `${c.x},${c.y}`));
    const landingCandidates = [
      { x: mid.x, y: mid.y - 1 },
      ...res.exits.map((c) => ({ x: c.x, y: c.y - 1 })),
      ...res.exits.map((c) => ({ x: c.x, y: c.y - 2 })),
    ];
    const hasInteriorLanding = landingCandidates.some(
      (c) =>
        !exitSet.has(`${c.x},${c.y}`) &&
        isWalkableCell(ts, res, width, height, c.x, c.y) &&
        bfsReachable(ts, res, width, height, c).size * 2 >= totalWalk,
    );
    if (!hasInteriorLanding) {
      throw new Error(`[${label}] indoor room lacks interior landing reaching >=50% walkable floor`);
    }
    const wallPanels = res.props.filter((p) => p.kit === "ph-f18-in-cave-mural-wall" || p.kit === "ph-f18-in-hide-lashed-wall");
    const zone = res.zones[0];
    if (zone && wallPanels.length > 0) {
      if (zone.rect.w % 4 !== 0) {
        throw new Error(`[${label}] indoor floor width ${zone.rect.w} is not 0 mod 4`);
      }
      for (const wp of wallPanels) {
        if (wp.y !== 0 || wp.x < zone.rect.x || wp.x + 4 > zone.rect.x + zone.rect.w) {
          throw new Error(`[${label}] 4x3 wall panel ${wp.kit} at (${wp.x},${wp.y}) clipped outside [${zone.rect.x}..${zone.rect.x + zone.rect.w - 1}]`);
        }
      }
    }
    for (const wh of res.props.filter((p) => p.kit.startsWith("ph-f18-in-wall-"))) {
      if (wh.y !== 1) {
        throw new Error(`[${label}] wall hanging ${wh.kit} mounted at y=${wh.y} instead of y=1`);
      }
    }
  }
}

function renderPrehistoricPng(res: PrehistoricResult, width: number, height: number, sheet: PNG, tilesPerRow: number, tileSize = 16): Buffer {
  const out = new PNG({ width: width * tileSize, height: height * tileSize });
  for (let i = 0; i < out.data.length; i += 4) {
    out.data[i] = 24;
    out.data[i + 1] = 22;
    out.data[i + 2] = 20;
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

  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const idx = y * width + x;
      blitTile(res.lower[idx], x, y);
      blitTile(res.upper[idx], x, y);
    }
  }
  return PNG.sync.write(out);
}

const tileset = createPrehistoricTileset();
const pal = prehistoricPaletteFromTileset(tileset);
const sheetPng = PNG.sync.read(readFileSync(path.join(ROOT, "public/assets/prehistoric/prehistoric-chipset.png")));
const outDir = path.join(ROOT, "public/assets/prehistoric-references");
mkdirSync(outDir, { recursive: true });

const showcases: readonly {
  readonly style: PrehistoricStyle;
  readonly width: number;
  readonly height: number;
  readonly seed: number;
  readonly filename: string;
}[] = [
  { style: "village", width: 48, height: 36, seed: 1, filename: "f18-village.png" },
  { style: "fossil", width: 46, height: 34, seed: 1, filename: "f18-fossil.png" },
  { style: "chieftain-hut", width: 18, height: 15, seed: 1, filename: "f18-chieftain-hut.png" },
];

for (const sc of showcases) {
  const res = composePrehistoric({ width: sc.width, height: sc.height, style: sc.style, seed: sc.seed }, pal);
  assertPrehistoricInvariants(sc.filename, sc.style, sc.width, sc.height, res, tileset);
  const pngBuf = renderPrehistoricPng(res, sc.width, sc.height, sheetPng, tileset.tilesPerRow, tileset.tileSize || 16);
  const outPath = path.join(outDir, sc.filename);
  writeFileSync(outPath, pngBuf);
  const f18Blds = res.buildings.filter((b) => b.kit.startsWith("ph-f18-")).map((b) => b.kit);
  const f18Props = res.props.filter((p) => p.kit.startsWith("ph-f18-")).map((p) => p.kit);
  console.log(
    `[SHOWCASE] ${sc.filename} (${sc.width}x${sc.height}, seed=${sc.seed}) -> blds=${res.buildings.length} (f18=${f18Blds.length}: ${f18Blds.join(",")}), props=${res.props.length} (f18=${f18Props.length})`,
  );
}

const allStyles: readonly PrehistoricStyle[] = [...PREHISTORIC_OUTDOOR_STYLES, ...PREHISTORIC_ROOM_STYLES];
for (const style of allStyles) {
  const minSz = PREHISTORIC_MIN_SIZE[style];
  for (const seed of [0, 1, 2]) {
    const res = composePrehistoric({ width: minSz.w, height: minSz.h, style, seed }, pal);
    assertPrehistoricInvariants(`min:${style}:s${seed}`, style, minSz.w, minSz.h, res, tileset);
    const f18Count =
      res.buildings.filter((b) => b.kit.startsWith("ph-f18-")).length +
      res.props.filter((p) => p.kit.startsWith("ph-f18-")).length;
    if (f18Count === 0) {
      throw new Error(`[min:${style}:s${seed}] placed 0 ph-f18-* kits!`);
    }
    console.log(
      `[MIN-OK] ${style.padEnd(14)} ${minSz.w}x${minSz.h} seed=${seed} -> blds=${res.buildings.length}, props=${res.props.length}, f18=${f18Count}`,
    );
  }
}

for (const style of PREHISTORIC_OUTDOOR_STYLES) {
  const minSz = PREHISTORIC_MIN_SIZE[style];
  const res = composePrehistoric({ width: minSz.w, height: minSz.h, style, seed: 1, exits: ["north", "east", "south", "west"] }, pal);
  assertPrehistoricInvariants(`exits:${style}:s1`, style, minSz.w, minSz.h, res, tileset);
  console.log(`[EXITS-OK] ${style.padEnd(14)} ${minSz.w}x${minSz.h} -> notes=${res.notes.length}`);
}

