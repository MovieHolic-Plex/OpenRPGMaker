// Compose, validate (zero 2D AABB overlap + engine walkability + required Wave 12 landmarks),
// and render the 3 flagship murim_wuxia reference maps via Python Pillow compositor.
// Run: npx tsx scripts/content/ogv2-wave12/render_refs_murim.mts
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

import { canMove, isPassable } from "../../../src/project/collision.ts";
import {
  MURIM_DEFAULT_SIZE,
  MURIM_MIN_SIZE,
  MURIM_STYLES,
  composeMurimWuxia,
  murimPaletteFromTileset,
  type MurimResult,
  type MurimStyle,
} from "../../../src/project/murimWuxiaComposer.ts";
import type { GameMap, MapId, Project, TilesetDef } from "../../../src/project/types.ts";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "../../..");
const PY_HELPER = path.join(HERE, "render_murim_png.py");
const OUT_DIR = path.join(ROOT, "public/assets/murim-wuxia-references");

const REQUIRED_KITS: Readonly<Record<string, readonly string[]>> = {
  jianghu_town: [
    "mu-w12-grand-inn-2f",
    "mu-w12-escort-bureau",
    "mu-w12-courtesan-pavilion",
    "mu-w12-black-market-den",
    "mu-bld-weapon-shop",
    "mu-bld-qianzhuang",
    "mu-bld-silk-shop",
    "mu-w12-river-ferry-dock",
    "mu-w12-tea-stall-canopy",
    "mu-w12-diviner-stall",
    "mu-w12-wine-jar-pyramid",
    "mu-w12-horse-tethering-post",
    "mu-w12-weeping-willow",
    "mu-prop-baozi-stall",
    "mu-prop-escort-cart",
  ],
  sect_mountain: [
    "mu-ogv2-bld-sect-main-hall",
    "mu-bld-shanmen-pailou",
    "mu-w12-sutra-pagoda",
    "mu-w12-alchemy-furnace-hall",
    "mu-bld-martial-dojo",
    "mu-bld-zhangmen-hall",
    "mu-w12-spectator-stand-n",
    "mu-prop-leitai-stage",
    "mu-w12-plum-blossom-poles",
    "mu-w12-wooden-dummy-pair",
    "mu-w12-weapon-rack-outdoor",
    "mu-w12-stone-chess-pavilion",
    "mu-w12-red-maple-tree",
    "mu-w12-cliff-waterfall-pool",
  ],
  demon_sanctum: [
    "mu-bld-demon-hall",
    "mu-w12-demon-blood-altar",
    "mu-w12-poison-valley-cauldron",
    "mu-w12-sword-graveyard",
    "mu-w12-bamboo-bridge-v",
  ],
};

function reachableCells(project: Project, map: GameMap, sx: number, sy: number): Set<number> {
  const W = map.width, H = map.height;
  const seen = new Set<number>();
  if (!isPassable(project, map, sx, sy)) return seen;
  seen.add(sy * W + sx);
  const q: [number, number][] = [[sx, sy]];
  while (q.length > 0) {
    const [x, y] = q.pop()!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
      const k = ny * W + nx;
      if (seen.has(k) || !canMove(project, map, x, y, nx, ny)) continue;
      seen.add(k);
      q.push([nx, ny]);
    }
  }
  return seen;
}

function verifyComposition(project: Project, style: MurimStyle, W: number, H: number, seed: number, r: MurimResult): void {
  const ts = project.tilesets["murim_wuxia"]!;
  const kitSizes = new Map((ts.structureKits ?? []).map((k) => [k.id, { w: k.width, h: k.height }]));

  // 1. Strict 2D bounding-box check across ALL buildings & props
  const boxes: { label: string; x: number; y: number; w: number; h: number }[] = [];
  for (const b of r.buildings) {
    boxes.push({ label: `${b.name}(${b.kit})`, ...b.rect });
  }
  for (const p of r.props) {
    const sz = kitSizes.get(p.kit);
    if (!sz) throw new Error(`[${style}] Unknown prop kit ${p.kit}`);
    boxes.push({ label: p.kit, x: p.x, y: p.y, w: sz.w, h: sz.h });
  }
  for (let i = 0; i < boxes.length; i++) {
    const a = boxes[i]!;
    if (a.x < 0 || a.y < 0 || a.x + a.w > W || a.y + a.h > H) {
      throw new Error(`[${style} ${W}x${H} s=${seed}] Out of bounds: ${a.label} at (${a.x},${a.y} ${a.w}x${a.h})`);
    }
    for (let j = i + 1; j < boxes.length; j++) {
      const b = boxes[j]!;
      if (a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h) {
        throw new Error(`[${style} ${W}x${H} s=${seed}] 2D overlap: ${a.label}@(${a.x},${a.y}) vs ${b.label}@(${b.x},${b.y})`);
      }
    }
  }

  // 2. Engine walkability & reachability check
  const testMap: GameMap = {
    id: "map_test" as MapId,
    name: style,
    tilesetId: "murim_wuxia",
    width: W,
    height: H,
    lowerTiles: [...r.lower],
    upperTiles: [...r.upper],
    events: [],
    scrollType: "none",
  };

  const seen = reachableCells(project, testMap, r.start.x, r.start.y);
  if (seen.size === 0) {
    throw new Error(`[${style} ${W}x${H} s=${seed}] Start cell (${r.start.x},${r.start.y}) is blocked!`);
  }
  for (const b of r.buildings) {
    for (const d of b.doors) {
      if (isPassable(project, testMap, d.x, d.y)) {
        throw new Error(`[${style} ${W}x${H} s=${seed}] Door cell open on ${b.name} (${d.x},${d.y})`);
      }
    }
    for (const a of b.access) {
      if (!isPassable(project, testMap, a.x, a.y)) {
        throw new Error(`[${style} ${W}x${H} s=${seed}] Access cell blocked on ${b.name} (${a.x},${a.y})`);
      }
      if (!seen.has(a.y * W + a.x)) {
        throw new Error(`[${style} ${W}x${H} s=${seed}] Access cell unreachable on ${b.name} (${a.x},${a.y})`);
      }
    }
  }

  // 3. Required Wave 12 & Murim kit coverage check (on default size)
  if (W === MURIM_DEFAULT_SIZE[style].w && H === MURIM_DEFAULT_SIZE[style].h) {
    const present = new Set<string>([
      ...r.buildings.map((b) => b.kit),
      ...r.props.map((p) => p.kit),
    ]);
    for (const req of REQUIRED_KITS[style] ?? []) {
      if (!present.has(req)) {
        throw new Error(`[${style} ${W}x${H} s=${seed}] Missing required landmark/prop kit: ${req}`);
      }
    }
  }
}

function loadMurimTileset(): TilesetDef {
  const raw = JSON.parse(fs.readFileSync(path.join(ROOT, "src/assets/murimWuxiaTileset.json"), "utf-8"));
  return {
    ...raw,
    image: { type: "bundled", id: "tex_murim_wuxia" },
    kind: "custom",
  } as TilesetDef;
}

function main(): void {
  const ts = loadMurimTileset();
  const project = { tilesets: { murim_wuxia: ts }, maps: {} } as unknown as Project;
  const pal = murimPaletteFromTileset(ts);

  // Verify all 6 styles across min + default sizes and seeds 0..3
  for (const style of MURIM_STYLES) {
    for (const sz of [MURIM_MIN_SIZE[style], MURIM_DEFAULT_SIZE[style]]) {
      for (const seed of [0, 1, 2, 3]) {
        const res = composeMurimWuxia({ width: sz.w, height: sz.h, style, seed }, pal);
        verifyComposition(project, style, sz.w, sz.h, seed, res);
      }
    }
  }
  console.log("Verified all 6 murim_wuxia styles across min/default sizes and seeds 0..3 (0 overlaps, 100% reachable).");

  const flagships: readonly { file: string; style: MurimStyle; width: number; height: number; seed: number }[] = [
    { file: "w12-jianghu-town.png", style: "jianghu_town", width: 56, height: 42, seed: 1 },
    { file: "w12-sect-mountain.png", style: "sect_mountain", width: 54, height: 46, seed: 1 },
    { file: "w12-demon-sanctum.png", style: "demon_sanctum", width: 52, height: 42, seed: 1 },
  ];

  const scenes = flagships.map((f) => {
    const r = composeMurimWuxia({ width: f.width, height: f.height, style: f.style, seed: f.seed }, pal);
    verifyComposition(project, f.style, f.width, f.height, f.seed, r);
    console.log(
      `[${f.style}] ${f.width}x${f.height} -> buildings=${r.buildings.length} (${r.buildings.map((b) => b.kit).join(", ")}), props=${r.props.length}`,
    );
    return {
      style: f.style,
      width: f.width,
      height: f.height,
      outPath: path.join(OUT_DIR, f.file),
      lower: r.lower,
      upper: r.upper,
      buildingCount: r.buildings.length,
      propCount: r.props.length,
    };
  });

  const tmpManifest = path.join(os.tmpdir(), `murim-w12-refs-${process.pid}.json`);
  fs.writeFileSync(
    tmpManifest,
    JSON.stringify({
      sheetPath: path.join(ROOT, "public/assets/murim-wuxia/murim-wuxia-chipset.png"),
      tilesPerRow: ts.tilesPerRow,
      count: ts.count,
      scenes,
    }),
  );
  try {
    const out = execFileSync("python3", [PY_HELPER, tmpManifest], { encoding: "utf-8" });
    process.stdout.write(out);
  } finally {
    fs.rmSync(tmpManifest, { force: true });
  }
}

main();
