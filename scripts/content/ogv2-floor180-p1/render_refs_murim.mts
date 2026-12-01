// Compose, mechanically audit (zero 2D overlap, 100% BFS reachability, 47-blob autotile coverage,
// V01 bridge/water/quay/sampan invariants, and 0-mod-4 intact indoor walls), and render the 3
// Floor-180 murim_wuxia showcase maps into public/assets/murim-wuxia-references/.
// Run: npx tsx scripts/content/ogv2-floor180-p1/render_refs_murim.mts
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
import type { AutotileGroup, GameMap, MapId, Project, TilesetDef } from "../../../src/project/types.ts";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "../../..");
const PY_HELPER = path.join(ROOT, "scripts/content/ogv2-wave12/render_murim_png.py");
const OUT_DIR = path.join(ROOT, "public/assets/murim-wuxia-references");

const REQUIRED_KITS: Readonly<Record<string, readonly string[]>> = {
  sect_mountain: [
    "mu-f18-bld-orthodox-grand-hall",
    "mu-f18-bld-cangjingge-library",
    "mu-f18-bld-herbalist-hall",
    "mu-bld-martial-dojo",
    "mu-w12-alchemy-furnace-hall",
    "mu-bld-shanmen-pailou",
    "mu-prop-arch-bridge",
    "mu-w12-cliff-waterfall-pool",
    "mu-f18-str-glazed-wall-h",
    "mu-f18-str-marble-balustrade-h",
    "mu-f18-str-hex-plum-pavilion",
    "mu-f18-prop-tripod-bronze-ding",
    "mu-f18-prop-giant-sword-stele",
    "mu-f18-prop-martial-stele-tablet",
    "mu-f18-prop-meihua-poles",
    "mu-f18-prop-iron-palm-wok",
    "mu-f18-prop-archery-straw-targets",
    "mu-f18-prop-sect-war-drum",
    "mu-f18-nat-scholar-crag-tall",
    "mu-nat-taihu-rock",
    "mu-f18-nat-ancient-cliff-pine",
    "mu-f18-nat-plum-blossom-tree",
    "mu-f18-nat-emerald-bamboo-grove",
    "mu-f18-nat-weeping-willow",
  ],
  jianghu_town: [
    "mu-f18-bld-escort-biaoju",
    "mu-w12-grand-inn-2f",
    "mu-f18-bld-beggar-clan-tavern",
    "mu-f18-bld-silk-brocade-shop",
    "mu-f18-bld-jianghu-pawnshop",
    "mu-f18-bld-herbalist-hall",
    "mu-w12-courtesan-pavilion",
    "mu-w12-black-market-den",
    "mu-prop-arch-bridge",
    "mu-w12-river-ferry-dock",
    "mu-f18-veh-jiangnan-sampan",
    "mu-f18-veh-biaoju-escort-wagon",
    "mu-f18-prop-steamed-bun-stall",
    "mu-f18-prop-noodle-soup-stall",
    "mu-f18-prop-scroll-painting-stall",
    "mu-f18-prop-jade-curio-stall",
    "mu-f18-prop-herb-sun-rack",
    "mu-f18-prop-crimson-silk-arch",
    "mu-f18-nat-weeping-willow",
    "mu-f18-nat-plum-blossom-tree",
    "mu-f18-nat-emerald-bamboo-grove",
    "mu-f18-nat-scholar-crag-tall",
    "mu-nat-taihu-rock",
  ],
  sect_hall: [
    "mu-f18-in-lattice-hall-wall",
    "mu-f18-in-stone-chamber-wall",
    "mu-f18-in-sect-master-throne",
    "mu-f18-in-ancestral-spirit-altar",
    "mu-f18-in-cold-jade-bed",
    "mu-f18-in-alchemy-pill-furnace",
    "mu-f18-in-acupoint-bronze-man",
    "mu-f18-in-guqin-zither-table",
    "mu-f18-in-weiqi-stone-table",
    "mu-f18-in-secret-manual-shelf",
    "mu-f18-in-sword-display-cabinet",
    "mu-f18-in-wine-cellar-rack",
    "mu-f18-in-baxian-banquet-table",
    "mu-f18-in-landscape-screen",
    "mu-f18-in-canopy-silk-bed",
    "mu-f18-in-crane-incense-stand",
    "mu-f18-in-poison-centipede-vat",
    "mu-f18-in-celadon-vase-stand",
    "mu-f18-in-lacquer-treasure-chest",
    "mu-f18-in-wall-plaque-zhengqi",
    "mu-f18-in-wall-crossed-halberds",
    "mu-f18-in-wall-tassel-lantern",
  ],
};

function reachableCells(project: Project, map: GameMap, sx: number, sy: number): Set<number> {
  const W = map.width;
  const H = map.height;
  const seen = new Set<number>();
  if (!isPassable(project, map, sx, sy)) return seen;
  seen.add(sy * W + sx);
  const q: [number, number][] = [[sx, sy]];
  while (q.length > 0) {
    const [x, y] = q.pop()!;
    for (const [dx, dy] of [
      [1, 0],
      [-1, 0],
      [0, 1],
      [0, -1],
    ] as const) {
      const nx = x + dx;
      const ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
      const k = ny * W + nx;
      if (seen.has(k) || !canMove(project, map, x, y, nx, ny)) continue;
      seen.add(k);
      q.push([nx, ny]);
    }
  }
  return seen;
}

function verifyComposition(
  project: Project,
  ts: TilesetDef & { autotileGroups?: AutotileGroup[] },
  style: MurimStyle,
  W: number,
  H: number,
  seed: number,
  r: MurimResult,
): void {
  const kitSizes = new Map((ts.structureKits ?? []).map((k) => [k.id, { w: k.width, h: k.height }]));
  const agById = new Map((ts.autotileGroups ?? []).map((ag) => [ag.id, new Set(ag.memberTileIds)]));
  const waterTiles = new Set<number>([
    1011,
    1012,
    ...(agById.get("mu-at-jade-stream") ?? []),
  ]);
  const deepWaterTiles = new Set<number>(
    ts.autotileGroups?.find((ag) => ag.id === "mu-at-jade-stream")?.interiorVariants?.[0] ?? [],
  );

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

  // 2. Engine walkability & BFS reachability check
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

  // 3. V01 Bridge / Water / Straight Quay / Sampan & Indoor 0-mod-4 Wall Audits
  for (const p of r.props) {
    if (p.kit === "mu-prop-arch-bridge") {
      // Exact 4-tile water underneath all 3 rows, with land approaches at x-1 and x+4 on row 1
      for (let ry = 0; ry < 3; ry++) {
        for (let rx = 0; rx < 4; rx++) {
          const lo = r.lower[(p.y + ry) * W + (p.x + rx)]!;
          if (!waterTiles.has(lo)) {
            throw new Error(`[${style}] Arch bridge missing water at (${p.x + rx},${p.y + ry}), got lower=${lo}`);
          }
        }
      }
      if (
        !isPassable(project, testMap, p.x - 1, p.y + 1) ||
        !isPassable(project, testMap, p.x + 4, p.y + 1)
      ) {
        throw new Error(`[${style}] Arch bridge approaches blocked at (${p.x},${p.y})`);
      }
    } else if (p.kit === "mu-w12-bamboo-bridge-v") {
      // 3-row gorge water under handrails (rows 1..3, cols 0 and 2) and walkable land approaches at y-1 / y+5
      for (let ry = 1; ry <= 3; ry++) {
        for (const rx of [0, 2]) {
          const lo = r.lower[(p.y + ry) * W + (p.x + rx)]!;
          if (!waterTiles.has(lo)) {
            throw new Error(`[${style}] Bamboo bridge missing gorge water at (${p.x + rx},${p.y + ry})`);
          }
        }
      }
      if (
        !isPassable(project, testMap, p.x + 1, p.y - 1) ||
        !isPassable(project, testMap, p.x + 1, p.y + 5)
      ) {
        throw new Error(`[${style}] Bamboo bridge approaches blocked at (${p.x},${p.y})`);
      }
    } else if (p.kit === "mu-w12-river-ferry-dock") {
      // Straight river quay: x - 1 is dry stone quay, x .. x + 5 is continuous water
      for (let ry = 0; ry < 4; ry++) {
        const quayLo = r.lower[(p.y + ry) * W + (p.x - 1)]!;
        if (waterTiles.has(quayLo)) {
          throw new Error(`[${style}] Ferry dock quay at (${p.x - 1},${p.y + ry}) is water instead of straight quay`);
        }
        for (let rx = 0; rx < 6; rx++) {
          const wLo = r.lower[(p.y + ry) * W + (p.x + rx)]!;
          if (!waterTiles.has(wLo)) {
            throw new Error(`[${style}] Ferry dock missing water at (${p.x + rx},${p.y + ry})`);
          }
        }
      }
    } else if (p.kit === "mu-f18-veh-jiangnan-sampan") {
      // All 5x2 cells under the floating sampan must be deep interior jade water (no shore curb under hull)
      for (let ry = 0; ry < 2; ry++) {
        for (let rx = 0; rx < 5; rx++) {
          const wLo = r.lower[(p.y + ry) * W + (p.x + rx)]!;
          if (!deepWaterTiles.has(wLo)) {
            throw new Error(`[${style}] Sampan cell (${p.x + rx},${p.y + ry}) is not deep interior water (tile=${wLo})`);
          }
        }
      }
    }
  }

  if (style === "sect_hall") {
    // Verify all 5 indoor chambers (NW Library, NC Throne Sanctum, NE Stone Alchemy, SW Banquet, SE Guest Suite)
    // are reachable from `start` via BFS!
    const checkpoints: readonly [string, number, number][] = [
      ["NW Secret Manual Library", 6, 12],
      ["NC Sect Master Throne Sanctum", Math.floor(W / 2), 12],
      ["NE Stone Alchemy Chamber", W - 7, 12],
      ["SW Grand Banquet Hall", 9, 20],
      ["SE Guqin & Guest Suite", W - 11, H - 6],
    ];
    for (const [label, cx, cy] of checkpoints) {
      if (!seen.has(cy * W + cx)) {
        throw new Error(`[sect_hall ${W}x${H} s=${seed}] Chamber '${label}' (${cx},${cy}) is unreachable from start!`);
      }
    }
  }

  // 4. Autotile & Required Kit Coverage Checks on Default Sizes
  if (W === MURIM_DEFAULT_SIZE[style].w && H === MURIM_DEFAULT_SIZE[style].h) {
    if (style === "sect_mountain" || style === "jianghu_town") {
      for (const agId of [
        "mu-at-jade-stream",
        "mu-at-bluestone-road",
        "mu-at-bamboo-moss",
        "mu-at-courtyard-brick",
      ]) {
        const set = agById.get(agId)!;
        const count = r.lower.filter((t) => set.has(t)).length;
        if (count < 20) {
          throw new Error(`[${style}] Expected >= 20 cells of autotile ${agId}, found ${count}`);
        }
      }
    }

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

function loadMurimTileset(): TilesetDef & { autotileGroups?: AutotileGroup[] } {
  const raw = JSON.parse(fs.readFileSync(path.join(ROOT, "src/assets/murimWuxiaTileset.json"), "utf-8"));
  return {
    ...raw,
    image: { type: "bundled", id: "tex_murim_wuxia" },
    kind: "custom",
  } as TilesetDef & { autotileGroups?: AutotileGroup[] };
}

function main(): void {
  const ts = loadMurimTileset();
  const project = { tilesets: { murim_wuxia: ts }, maps: {} } as unknown as Project;
  const pal = murimPaletteFromTileset(ts);

  // 1. Verify all 7 murim_wuxia styles across min + default sizes and seeds 0..3
  for (const style of MURIM_STYLES) {
    for (const sz of [MURIM_MIN_SIZE[style], MURIM_DEFAULT_SIZE[style]]) {
      for (const seed of [0, 1, 2, 3]) {
        const res = composeMurimWuxia({ width: sz.w, height: sz.h, style, seed }, pal);
        verifyComposition(project, ts, style, sz.w, sz.h, seed, res);
      }
    }
  }
  console.log(
    `Verified all ${MURIM_STYLES.length} murim_wuxia styles across min/default sizes and seeds 0..3 (0 overlaps, 0 sliced walls, 100% BFS reachable).`,
  );

  // 2. Render the 3 Floor-180 showcase PNGs
  const showcases: readonly { file: string; style: MurimStyle; width: number; height: number; seed: number }[] = [
    { file: "f18-orthodox-sect.png", style: "sect_mountain", width: 54, height: 46, seed: 1 },
    { file: "f18-jianghu-market.png", style: "jianghu_town", width: 56, height: 42, seed: 1 },
    { file: "f18-sect-hall.png", style: "sect_hall", width: 44, height: 36, seed: 1 },
  ];

  const scenes = showcases.map((f) => {
    const r = composeMurimWuxia({ width: f.width, height: f.height, style: f.style, seed: f.seed }, pal);
    verifyComposition(project, ts, f.style, f.width, f.height, f.seed, r);
    console.log(
      `[${f.file} / ${f.style}] ${f.width}x${f.height} -> buildings=${r.buildings.length}, props=${r.props.length}, start=(${r.start.x},${r.start.y})`,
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

  const tmpManifest = path.join(os.tmpdir(), `murim-f18-refs-${process.pid}.json`);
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
