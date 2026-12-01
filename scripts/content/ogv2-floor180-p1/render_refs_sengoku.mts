// scripts/content/ogv2-floor180-p1/render_refs_sengoku.mts
// Sengoku Edo (`sengoku_edo`) Floor-180 composer verification & showcase PNG renderer.
// Run via: npx tsx scripts/content/ogv2-floor180-p1/render_refs_sengoku.mts
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { PNG } from "pngjs";

import { drawMapTileLayer } from "@/editor/mapTileDrawCore";
import { canMove, isPassable } from "@/project/collision";
import { createSengokuEdoTileset } from "@/project/defaults/sengokuEdo";
import {
  SENGOKU_DEFAULT_SIZE,
  SENGOKU_MIN_SIZE,
  SENGOKU_STYLES,
  composeSengokuEdo,
  sengokuPaletteFromTileset,
  type SengokuResult,
  type SengokuStyle,
} from "@/project/sengokuEdoComposer";
import type { GameMap, MapId, Project, TilesetDef } from "@/project/types";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "../../..");
const SHEET_PATH = path.join(ROOT, "public/assets/sengoku-edo/sengoku-edo-chipset.png");
const OUT_DIR = path.join(ROOT, "public/assets/sengoku-edo-references");

type Raster = { width: number; height: number; data: Uint8Array };

class PngContext {
  fillStyle = "rgba(0,0,0,1)";
  private saved: string[] = [];
  constructor(readonly target: Raster) {}
  save(): void {
    this.saved.push(this.fillStyle);
  }
  restore(): void {
    this.fillStyle = this.saved.pop() ?? this.fillStyle;
  }
  fillRect(x: number, y: number, w: number, h: number): void {
    const m = /^rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)$/u.exec(this.fillStyle);
    if (!m) return;
    const rgb = [Number(m[1]), Number(m[2]), Number(m[3])];
    const a = m[4] === undefined ? 1 : Number(m[4]);
    const { target } = this;
    const x1 = Math.min(target.width, Math.ceil(x + w));
    const y1 = Math.min(target.height, Math.ceil(y + h));
    for (let py = Math.max(0, Math.floor(y)); py < y1; py++) {
      for (let px = Math.max(0, Math.floor(x)); px < x1; px++) {
        const di = (py * target.width + px) * 4;
        for (let c = 0; c < 3; c++) {
          target.data[di + c] = Math.round(rgb[c]! * a + target.data[di + c]! * (1 - a));
        }
        target.data[di + 3] = Math.max(target.data[di + 3]!, Math.round(a * 255));
      }
    }
  }
  drawImage(
    image: Raster,
    sx: number,
    sy: number,
    sw: number,
    sh: number,
    dx: number,
    dy: number,
    dw: number,
    dh: number,
  ): void {
    const { target } = this;
    const x0 = Math.max(0, Math.floor(dx));
    const y0 = Math.max(0, Math.floor(dy));
    const x1 = Math.min(target.width, Math.ceil(dx + dw));
    const y1 = Math.min(target.height, Math.ceil(dy + dh));
    for (let y = y0; y < y1; y++) {
      const syy = Math.floor(sy + ((y - dy + 0.5) * sh) / dh);
      if (syy < 0 || syy >= image.height) continue;
      for (let x = x0; x < x1; x++) {
        const sxx = Math.floor(sx + ((x - dx + 0.5) * sw) / dw);
        if (sxx < 0 || sxx >= image.width) continue;
        const si = (syy * image.width + sxx) * 4;
        const a = image.data[si + 3]! / 255;
        if (a === 0) continue;
        const di = (y * target.width + x) * 4;
        for (let c = 0; c < 3; c++) {
          target.data[di + c] = Math.round(image.data[si + c]! * a + target.data[di + c]! * (1 - a));
        }
        target.data[di + 3] = Math.max(target.data[di + 3]!, image.data[si + 3]!);
      }
    }
  }
}

function makeMap(style: string, W: number, H: number, r: SengokuResult): GameMap {
  return {
    id: `map_${style}` as MapId,
    name: style,
    tilesetId: "sengoku_edo",
    width: W,
    height: H,
    lowerTiles: [...r.lower],
    upperTiles: [...r.upper],
    events: [],
    scrollType: "none",
  };
}

function bfsReachable(project: Project, map: GameMap, sx: number, sy: number): Set<number> {
  const W = map.width;
  const H = map.height;
  const seen = new Set<number>();
  if (sx < 0 || sy < 0 || sx >= W || sy >= H || !isPassable(project, map, sx, sy)) return seen;
  seen.add(sy * W + sx);
  const q: [number, number][] = [[sx, sy]];
  while (q.length > 0) {
    const [x, y] = q.pop()!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = x + dx;
      const ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
      const idx = ny * W + nx;
      if (seen.has(idx)) continue;
      if (!isPassable(project, map, nx, ny) || !canMove(project, map, x, y, nx, ny)) continue;
      seen.add(idx);
      q.push([nx, ny]);
    }
  }
  return seen;
}

function assertValidComposition(
  project: Project,
  tileset: TilesetDef,
  style: SengokuStyle,
  W: number,
  H: number,
  seed: number,
  r: SengokuResult,
): void {
  const tag = `[${style} ${W}x${H} seed=${seed}]`;

  // 1. Zero -1 unpainted lower cells & valid tile bounds
  if (r.lower.length !== W * H || r.upper.length !== W * H) {
    throw new Error(`${tag} Unexpected layer length (${r.lower.length}/${r.upper.length})`);
  }
  for (let i = 0; i < r.lower.length; i++) {
    const lo = r.lower[i]!;
    if (lo < 0 || lo >= tileset.count) {
      throw new Error(`${tag} Invalid or unpainted lower cell ${lo} at (${i % W},${Math.floor(i / W)})`);
    }
    const up = r.upper[i]!;
    if (up < -1 || up >= tileset.count) {
      throw new Error(`${tag} Out-of-range upper cell ${up} at (${i % W},${Math.floor(i / W)})`);
    }
  }
  if (r.notes.length > 0) {
    throw new Error(`${tag} Composer emitted warning notes: ${r.notes.join(" / ")}`);
  }

  // 2. Bounding-box & zero 2D overlap check across buildings + props, and no prop on water/road/bridge/access
  const kitSizes = new Map((tileset.structureKits ?? []).map((k) => [k.id, { w: k.width, h: k.height }]));
  const accessSet = new Set(r.buildings.flatMap((b) => b.access.map((a) => `${a.x},${a.y}`)));
  const waterTiles = new Set<number>();
  for (const g of tileset.tileGroups ?? []) {
    if (/^se:se-water/.test(g.id)) g.tileIds.forEach((t) => waterTiles.add(t));
  }

  const boxes: { label: string; x: number; y: number; w: number; h: number; isBridge: boolean }[] = [];
  for (const b of r.buildings) {
    boxes.push({ label: `${b.name}(${b.kit})`, ...b.rect, isBridge: false });
  }
  for (const p of r.props) {
    const sz = kitSizes.get(p.kit);
    if (!sz) throw new Error(`${tag} Unknown prop kit ${p.kit}`);
    const isBridge = p.kit.startsWith("se-bridge-") || p.kit.includes("bridge");
    boxes.push({ label: p.kit, x: p.x, y: p.y, w: sz.w, h: sz.h, isBridge });
    if (!isBridge) {
      for (let dy = 0; dy < sz.h; dy++) {
        for (let dx = 0; dx < sz.w; dx++) {
          const cx = p.x + dx;
          const cy = p.y + dy;
          if (accessSet.has(`${cx},${cy}`)) {
            throw new Error(`${tag} Prop ${p.kit} overlaps door access cell (${cx},${cy})`);
          }
          const lo = r.lower[cy * W + cx]!;
          if (waterTiles.has(lo)) {
            throw new Error(`${tag} Prop ${p.kit} placed on water at (${cx},${cy})`);
          }
          if (lo === 4 || lo === 6) {
            throw new Error(`${tag} Prop ${p.kit} placed on road at (${cx},${cy})`);
          }
        }
      }
    }
  }

  for (let i = 0; i < boxes.length; i++) {
    const a = boxes[i]!;
    if (a.x < 0 || a.y < 0 || a.x + a.w > W || a.y + a.h > H) {
      throw new Error(`${tag} Out of bounds: ${a.label} at (${a.x},${a.y} ${a.w}x${a.h})`);
    }
    for (let j = i + 1; j < boxes.length; j++) {
      const b = boxes[j]!;
      if (a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h) {
        throw new Error(`${tag} 2D overlap: ${a.label}@(${a.x},${a.y}) vs ${b.label}@(${b.x},${b.y})`);
      }
    }
  }

  // 3. Engine walkability & BFS reachability from start
  const map = makeMap(style, W, H, r);
  if (!isPassable(project, map, r.start.x, r.start.y)) {
    throw new Error(`${tag} Start cell (${r.start.x},${r.start.y}) is blocked`);
  }
  const seen = bfsReachable(project, map, r.start.x, r.start.y);
  for (const b of r.buildings) {
    for (const d of b.doors) {
      if (isPassable(project, map, d.x, d.y)) {
        throw new Error(`${tag} Building ${b.name}(${b.kit}) door (${d.x},${d.y}) is walkable (must be blocked)`);
      }
    }
    for (const a of b.access) {
      if (!isPassable(project, map, a.x, a.y)) {
        throw new Error(`${tag} Building ${b.name}(${b.kit}) access (${a.x},${a.y}) is blocked`);
      }
      if (!seen.has(a.y * W + a.x)) {
        throw new Error(`${tag} Building ${b.name}(${b.kit}) access (${a.x},${a.y}) is unreachable from start (${r.start.x},${r.start.y})`);
      }
    }
  }
}

function renderPng(tileset: TilesetDef, sheet: Raster, map: GameMap): Buffer {
  const size = tileset.tileSize;
  const target: Raster = {
    width: map.width * size,
    height: map.height * size,
    data: new Uint8Array(map.width * size * map.height * size * 4),
  };
  const ctx = new PngContext(target) as unknown as CanvasRenderingContext2D;
  drawMapTileLayer(ctx, sheet as never, map, tileset, "lower", 1);
  drawMapTileLayer(ctx, sheet as never, map, tileset, "upper", 1);
  for (let i = 3; i < target.data.length; i += 4) {
    if (target.data[i] !== 255) {
      const px = (i >> 2) % target.width;
      const py = Math.floor((i >> 2) / target.width);
      throw new Error(`[${map.name}] Transparent pixel hole at px=(${px},${py}) tile=(${Math.floor(px / size)},${Math.floor(py / size)})`);
    }
  }
  const out = new PNG({ width: target.width, height: target.height });
  out.data = Buffer.from(target.data);
  return PNG.sync.write(out);
}

function main(): void {
  const tileset = createSengokuEdoTileset();
  const pal = sengokuPaletteFromTileset(tileset);
  const project = { tilesets: { sengoku_edo: tileset }, maps: {} } as unknown as Project;

  // Assert across all 6 SENGOKU_STYLES (min & default sizes, seeds 0, 1, 2)
  for (const style of SENGOKU_STYLES) {
    for (const sz of [SENGOKU_MIN_SIZE[style], SENGOKU_DEFAULT_SIZE[style]]) {
      for (const seed of [0, 1, 2]) {
        const res = composeSengokuEdo({ width: sz.w, height: sz.h, style, seed }, pal);
        assertValidComposition(project, tileset, style, sz.w, sz.h, seed, res);
      }
    }
  }
  console.log("Verified all 6 SENGOKU_STYLES across min/default sizes for seeds 0, 1, 2 (0 unpainted lower, 0 overlaps, all doors blocked & access reachable).");

  const decoded = PNG.sync.read(readFileSync(SHEET_PATH));
  const sheet: Raster = { width: decoded.width, height: decoded.height, data: decoded.data };
  mkdirSync(OUT_DIR, { recursive: true });

  const showcases: readonly { file: string; style: SengokuStyle; width: number; height: number; seed: number }[] = [
    { file: "f18-castle-town.png", style: "castle_town", width: 56, height: 48, seed: 1 },
    { file: "f18-temple.png", style: "temple", width: 54, height: 38, seed: 1 },
    { file: "f18-inn-street.png", style: "inn_street", width: 56, height: 40, seed: 1 },
  ];

  for (const sc of showcases) {
    const res = composeSengokuEdo({ width: sc.width, height: sc.height, style: sc.style, seed: sc.seed }, pal);
    assertValidComposition(project, tileset, sc.style, sc.width, sc.height, sc.seed, res);
    const map = makeMap(sc.style, sc.width, sc.height, res);
    const png = renderPng(tileset, sheet, map);
    const outPath = path.join(OUT_DIR, sc.file);
    writeFileSync(outPath, png);
    console.log(
      `Rendered ${sc.file} (${sc.style} ${sc.width}x${sc.height} seed=${sc.seed}): buildings=${res.buildings.length} [${res.buildings.map((b) => b.kit).join(", ")}], props=${res.props.length}`,
    );
  }
}

main();
