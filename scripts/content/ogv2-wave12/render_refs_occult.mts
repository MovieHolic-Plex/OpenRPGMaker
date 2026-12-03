// scripts/content/ogv2-wave12/render_refs_occult.mts
// Render live reference PNGs for `occult_zombie` (`quarantine_district`, `shaman_cursed_village`, `hospital_shrine_interior`)
// and verify walkability, door blocking, and BFS reachability across multiple seeds.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { PNG } from "pngjs";
import {
  OCCULT_ZOMBIE_STYLES,
  composeOccultZombie,
  occultZombiePaletteFromTileset,
  type OccultZombieResult,
  type OccultZombieStyle,
} from "../../../src/project/occultZombieComposer";
import type { TilesetDef } from "../../../src/project/types";

const TILESET_PATH = "src/assets/occultZombieTileset.json";
const SHEET_PATH = "public/assets/occult-zombie/occult-zombie-chipset.png";
const OUT_DIR = "public/assets/occult-zombie-references";

function renderComposedPng(
  res: OccultZombieResult,
  width: number,
  height: number,
  sheet: PNG,
  tilesPerRow: number,
  tileSize: number,
): Buffer {
  const out = new PNG({ width: width * tileSize, height: height * tileSize });
  // Dark architectural slate background for void (-1) cells
  for (let i = 0; i < out.data.length; i += 4) {
    out.data[i] = 18;
    out.data[i + 1] = 20;
    out.data[i + 2] = 28;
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

function verifyConnectivity(
  ts: TilesetDef,
  res: OccultZombieResult,
  W: number,
  H: number,
  label: string,
): void {
  const passTile = (tid: number): boolean => {
    if (tid < 0 || tid >= ts.passability.length) return false;
    const p = ts.passability[tid]!;
    return Boolean(p.up && p.down && p.left && p.right);
  };
  const walkable = (x: number, y: number): boolean => {
    if (x < 0 || y < 0 || x >= W || y >= H) return false;
    const i = y * W + x;
    const lo = res.lower[i] ?? -1;
    if (lo < 0 || !passTile(lo)) return false;
    const up = res.upper[i] ?? -1;
    if (up >= 0 && !passTile(up)) return false;
    return true;
  };

  if (!walkable(res.start.x, res.start.y)) {
    throw new Error(`[${label}] start (${res.start.x},${res.start.y}) is blocked!`);
  }

  const seen = new Set<number>([res.start.y * W + res.start.x]);
  const q = [res.start];
  while (q.length > 0) {
    const c = q.pop()!;
    for (const [dx, dy] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ] as const) {
      const nx = c.x + dx;
      const ny = c.y + dy;
      const k = ny * W + nx;
      if (nx < 0 || ny < 0 || nx >= W || ny >= H || seen.has(k)) continue;
      if (walkable(nx, ny)) {
        seen.add(k);
        q.push({ x: nx, y: ny });
      }
    }
  }

  for (const b of res.buildings) {
    for (const d of b.doors) {
      if (walkable(d.x, d.y)) {
        throw new Error(`[${label}] ${b.name} door (${d.x},${d.y}) should be blocked!`);
      }
    }
    for (const a of b.access) {
      if (!walkable(a.x, a.y)) {
        throw new Error(`[${label}] ${b.name} access (${a.x},${a.y}) is blocked!`);
      }
      if (!seen.has(a.y * W + a.x)) {
        throw new Error(`[${label}] ${b.name} access (${a.x},${a.y}) is unreachable from start!`);
      }
    }
  }
}

const ts = JSON.parse(readFileSync(TILESET_PATH, "utf8")) as TilesetDef;
const sheet = PNG.sync.read(readFileSync(SHEET_PATH));
const pal = occultZombiePaletteFromTileset(ts);

mkdirSync(OUT_DIR, { recursive: true });

const TARGETS: readonly {
  readonly style: OccultZombieStyle;
  readonly width: number;
  readonly height: number;
  readonly file: string;
}[] = [
  { style: "quarantine_district", width: 50, height: 40, file: "w12-quarantine-district.png" },
  { style: "shaman_cursed_village", width: 48, height: 38, file: "w12-shaman-village.png" },
  { style: "hospital_shrine_interior", width: 44, height: 34, file: "w12-hospital-shrine-interior.png" },
];

if (TARGETS.length !== OCCULT_ZOMBIE_STYLES.length) {
  throw new Error("Target list mismatch with OCCULT_ZOMBIE_STYLES");
}

for (const t of TARGETS) {
  for (const seed of [0, 1, 2, 3]) {
    const res = composeOccultZombie(pal, {
      style: t.style,
      width: t.width,
      height: t.height,
      seed,
    });
    if (res.lower.length !== t.width * t.height || res.upper.length !== t.width * t.height) {
      throw new Error(`Invalid tile array dimensions for ${t.style}`);
    }
    verifyConnectivity(ts, res, t.width, t.height, `${t.style}#${seed}`);
    if (seed === 1) {
      const outPath = `${OUT_DIR}/${t.file}`;
      const pngBuf = renderComposedPng(res, t.width, t.height, sheet, ts.tilesPerRow, ts.tileSize);
      writeFileSync(outPath, pngBuf);
      console.log(
        `[OK] ${outPath} (${t.width}x${t.height}, buildings=${res.buildings.length}, props=${res.props.length}, start=(${res.start.x},${res.start.y}))`,
      );
    }
  }
}
