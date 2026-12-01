// scripts/content/ogv2-floor180-p1/render_refs_sky.mts
// Sky Island (`sky_island`): Floor-180 Carbon Medium composer invariant check & showcase PNG renderer.
// Run via: npx tsx scripts/content/ogv2-floor180-p1/render_refs_sky.mts
import assert from "node:assert/strict";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { PNG } from "pngjs";
import { tilePassability } from "@/project/collision";
import { createSkyIslandTileset } from "@/project/defaults/skyIsland";
import {
  SKY_MIN_SIZE,
  composeSkyIsland,
  skyPaletteFromTileset,
  type SkyBridge,
  type SkyCell,
  type SkyComposeStyle,
  type SkyPalette,
  type SkyResult,
} from "@/project/skyIslandComposer";
import type { TilesetDef } from "@/project/types";

const ALL_STYLES: readonly SkyComposeStyle[] = [
  "village",
  "shrine",
  "dock",
  "archipelago",
  "room-cottage",
  "room-shrine",
  "room-cabin",
  "room-observatory",
];

const SEEDS = [0, 1, 2] as const;

const SKY_PROP_PREFIXES = [
  "si-cloud-puff-",
  "si-roots-hang",
  "si-chain-hang",
  "si-airship",
  "si-f18-veh-",
  "si-ogv2-cloud-skiff-vessel",
] as const;

const AIRSHIP_IDS = new Set([
  "si-airship",
  "si-f18-veh-royal-sky-galleon",
  "si-f18-veh-cloud-cutter-skiff",
  "si-f18-veh-balloon-cargo-barge",
  "si-f18-veh-pirate-sky-raider",
  "si-ogv2-cloud-skiff-vessel",
]);

function isCellWalkable(tileset: TilesetDef, res: SkyResult, W: number, H: number, x: number, y: number): boolean {
  if (x < 0 || y < 0 || x >= W || y >= H) return false;
  const idx = y * W + x;
  const p = tilePassability(tileset, res.lower[idx] ?? -1, res.upper[idx] ?? -1);
  return Boolean(p.up && p.down && p.left && p.right);
}

function bfsReachable(tileset: TilesetDef, res: SkyResult, W: number, H: number, start: SkyCell): Set<number> {
  const seen = new Set<number>();
  if (!isCellWalkable(tileset, res, W, H, start.x, start.y)) return seen;
  seen.add(start.y * W + start.x);
  const q: SkyCell[] = [start];
  while (q.length > 0) {
    const c = q.pop()!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = c.x + dx;
      const ny = c.y + dy;
      const k = ny * W + nx;
      if (nx < 0 || ny < 0 || nx >= W || ny >= H || seen.has(k)) continue;
      if (!isCellWalkable(tileset, res, W, H, nx, ny)) continue;
      seen.add(k);
      q.push({ x: nx, y: ny });
    }
  }
  return seen;
}

function buildSkyVoidTileSet(tileset: TilesetDef): { skyOnly: Set<number>; voidOrUnder: Set<number> } {
  const skyOnly = new Set<number>();
  const voidOrUnder = new Set<number>();
  for (const g of tileset.tileGroups ?? []) {
    if (g.id === "si:si-sky" || g.id === "si:si-sky-glint") {
      for (const t of g.tileIds) {
        skyOnly.add(t);
        voidOrUnder.add(t);
      }
    } else if (
      g.id.startsWith("si:si-face-") ||
      g.id.startsWith("si:si-tip-") ||
      g.id.startsWith("si:si-billow")
    ) {
      for (const t of g.tileIds) voidOrUnder.add(t);
    }
  }
  return { skyOnly, voidOrUnder };
}

function assertBridgeAndPierIntact(pal: SkyPalette, label: string, W: number, res: SkyResult, br: SkyBridge): Set<number> {
  const protectedCells = new Set<number>();
  const expectUpper = (x: number, y: number, piece: string): void => {
    const expected = pal.tile(piece);
    const idx = y * W + x;
    protectedCells.add(idx);
    assert.equal(
      res.upper[idx],
      expected,
      `${label} ${br.kind} cell (${x},${y}) upper tile overwritten: expected ${piece}(${expected}), got ${res.upper[idx]}`,
    );
  };

  if (br.kind === "pier") {
    const x0 = br.from.x - 1;
    const y0 = br.from.y + 1;
    const rows = br.to.y - y0 + 1;
    for (let r = 0; r < rows; r++) {
      const last = r === rows - 1;
      (["w", "c", "e"] as const).forEach((p, i) => {
        expectUpper(x0 + i, y0 + r, `pier-${last ? (p === "c" ? "s" : `s${p}`) : p}`);
      });
    }
    (["w", "c", "e"] as const).forEach((p, i) => {
      expectUpper(x0 + i, y0 + rows, `pier-struts-${p}`);
    });
  } else if (br.kind === "rope") {
    const x0 = Math.min(br.from.x, br.to.x);
    const x1 = Math.max(br.from.x, br.to.x);
    const y = br.from.y;
    expectUpper(x0, y, "bridge-h-w");
    expectUpper(x1, y, "bridge-h-e");
    for (let x = x0 + 1; x < x1; x++) expectUpper(x, y, "bridge-h");
  } else if (br.kind === "rope-v") {
    const x = br.from.x;
    const y0 = Math.min(br.from.y, br.to.y);
    const y1 = Math.max(br.from.y, br.to.y);
    expectUpper(x, y0, "bridge-v-n");
    expectUpper(x, y1, "bridge-v-s");
    for (let y = y0 + 1; y < y1; y++) expectUpper(x, y, "bridge-v");
  } else if (br.kind === "stone") {
    const x0 = Math.min(br.from.x, br.to.x);
    const x1 = Math.max(br.from.x, br.to.x);
    const y = br.from.y;
    expectUpper(x0, y, "sbridge-w");
    expectUpper(x1, y, "sbridge-e");
    for (let x = x0 + 1; x < x1; x++) expectUpper(x, y, "sbridge");
    if (x1 - x0 >= 3) {
      expectUpper(x0 + 1, y + 1, "sbridge-arch-w");
      expectUpper(x1 - 1, y + 1, "sbridge-arch-e");
      for (let x = x0 + 2; x < x1 - 1; x++) expectUpper(x, y + 1, "sbridge-arch");
    }
  }
  return protectedCells;
}

function assertInvariants(
  tileset: TilesetDef,
  pal: SkyPalette,
  style: SkyComposeStyle,
  W: number,
  H: number,
  seed: number,
  res: SkyResult,
): void {
  const label = `[${style} ${W}x${H} seed=${seed}]`;
  assert.equal(res.lower.length, W * H, `${label} lower length mismatch`);
  assert.equal(res.upper.length, W * H, `${label} upper length mismatch`);

  assert.ok(
    isCellWalkable(tileset, res, W, H, res.start.x, res.start.y),
    `${label} start (${res.start.x},${res.start.y}) is blocked`,
  );
  const seen = bfsReachable(tileset, res, W, H, res.start);

  for (const b of res.buildings) {
    assert.ok(b.doors.length > 0, `${label} building ${b.name} (${b.kit}) has no doors`);
    assert.equal(b.doors.length, b.access.length, `${label} ${b.name} door/access count mismatch`);
    for (const d of b.doors) {
      assert.ok(
        !isCellWalkable(tileset, res, W, H, d.x, d.y),
        `${label} ${b.name} door (${d.x},${d.y}) must be blocked`,
      );
    }
    for (const a of b.access) {
      assert.ok(
        isCellWalkable(tileset, res, W, H, a.x, a.y),
        `${label} ${b.name} access (${a.x},${a.y}) is blocked`,
      );
      assert.ok(
        seen.has(a.y * W + a.x),
        `${label} ${b.name} access (${a.x},${a.y}) is unreachable from start`,
      );
    }
  }

  const bridgeCells = new Set<number>();
  for (const br of res.bridges) {
    for (const [endName, c] of [["from", br.from], ["to", br.to]] as const) {
      assert.ok(
        isCellWalkable(tileset, res, W, H, c.x, c.y),
        `${label} bridge ${br.kind} ${endName} (${c.x},${c.y}) is blocked`,
      );
      assert.ok(
        seen.has(c.y * W + c.x),
        `${label} bridge ${br.kind} ${endName} (${c.x},${c.y}) is unreachable from start`,
      );
    }
    for (const idx of assertBridgeAndPierIntact(pal, label, W, res, br)) {
      bridgeCells.add(idx);
    }
  }

  // Zero bridge/pier cells may be covered by any prop footprint
  for (const p of res.props) {
    const kit = pal.kit(p.kit)!;
    for (let dy = 0; dy < kit.height; dy++) {
      for (let dx = 0; dx < kit.width; dx++) {
        const idx = (p.y + dy) * W + (p.x + dx);
        assert.ok(
          !bridgeCells.has(idx),
          `${label} prop ${p.kit} at (${p.x},${p.y}) overwrites pier/bridge cell (${p.x + dx},${p.y + dy})`,
        );
      }
    }
  }

  if (style.startsWith("room-")) {
    assert.ok(res.exits.length > 0, `${label} room must have at least 1 exit`);
    for (const ex of res.exits) {
      assert.ok(
        isCellWalkable(tileset, res, W, H, ex.x, ex.y),
        `${label} exit (${ex.x},${ex.y}) is blocked`,
      );
      assert.ok(
        seen.has(ex.y * W + ex.x),
        `${label} exit (${ex.x},${ex.y}) is unreachable from start`,
      );
    }
    // Check 4x3 indoor wall kits are never sliced (any row containing marble-gold-wall or bulkhead-wall must have length % 4 === 0)
    for (const wallKitId of ["si-f18-in-marble-gold-wall", "si-f18-in-skyship-bulkhead-wall"]) {
      const wk = pal.kit(wallKitId);
      if (!wk) continue;
      const wallTileSet = new Set(wk.rows.flatMap((r) => r.tiles.filter((t) => t >= 0)));
      for (let y = 0; y < H; y++) {
        let count = 0;
        for (let x = 0; x < W; x++) if (wallTileSet.has(res.lower[y * W + x]!)) count++;
        assert.equal(count % 4, 0, `${label} ${wallKitId} sliced on row y=${y}: count=${count} (not a multiple of 4)`);
      }
    }
  } else {
    const { skyOnly, voidOrUnder } = buildSkyVoidTileSet(tileset);
    const items = [
      ...res.buildings.map((b) => ({ id: b.kit, x: b.rect.x, y: b.rect.y })),
      ...res.props.map((p) => ({ id: p.kit, x: p.x, y: p.y })),
    ];
    for (const item of items) {
      const kit = pal.kit(item.id);
      assert.ok(kit, `${label} unknown kit ${item.id}`);
      assert.ok(
        item.x >= 0 && item.y >= 0 && item.x + kit.width <= W && item.y + kit.height <= H,
        `${label} ${item.id} at (${item.x},${item.y}) out of bounds`,
      );
      if (AIRSHIP_IDS.has(item.id)) {
        for (let dy = 0; dy < kit.height; dy++) {
          for (let dx = 0; dx < kit.width; dx++) {
            const lo = res.lower[(item.y + dy) * W + (item.x + dx)]!;
            assert.ok(
              skyOnly.has(lo),
              `${label} airship ${item.id} cell (${item.x + dx},${item.y + dy}) is over tile ${lo}, not pure sky!`,
            );
          }
        }
        continue;
      }
      if (SKY_PROP_PREFIXES.some((pfx) => item.id.startsWith(pfx))) continue;
      for (let dy = 0; dy < kit.height; dy++) {
        for (let dx = 0; dx < kit.width; dx++) {
          const lo = res.lower[(item.y + dy) * W + (item.x + dx)]!;
          assert.ok(
            !voidOrUnder.has(lo),
            `${label} grounded object ${item.id} cell (${item.x + dx},${item.y + dy}) hangs into void sky/under (tile ${lo})!`,
          );
        }
      }
    }
  }

  // Kit integrity & non-overlap check
  const allPlaced = [
    ...res.buildings.map((b) => ({ tag: b.name, kit: pal.kit(b.kit)!, x: b.rect.x, y: b.rect.y })),
    ...res.props.map((p) => ({ tag: p.kit, kit: pal.kit(p.kit)!, x: p.x, y: p.y })),
  ];
  for (const p of allPlaced) {
    for (let r = 0; r < p.kit.height; r++) {
      const row = p.kit.rows[r]!;
      for (let c = 0; c < p.kit.width; c++) {
        const idx = (p.y + r) * W + (p.x + c);
        const lo = row.tiles[c] ?? -1;
        const up = row.upperTiles?.[c] ?? -1;
        if (lo >= 0) assert.equal(res.lower[idx], lo, `${label} partial lower overwrite on ${p.tag} at (${p.x + c},${p.y + r})`);
        if (up >= 0) assert.equal(res.upper[idx], up, `${label} partial upper overwrite on ${p.tag} at (${p.x + c},${p.y + r})`);
      }
    }
  }
  for (let i = 0; i < allPlaced.length; i++) {
    const a = allPlaced[i]!;
    for (let j = i + 1; j < allPlaced.length; j++) {
      const b = allPlaced[j]!;
      const overlap =
        a.x < b.x + b.kit.width &&
        b.x < a.x + a.kit.width &&
        a.y < b.y + b.kit.height &&
        b.y < a.y + a.kit.height;
      assert.ok(!overlap, `${label} kit overlap between ${a.tag} (${a.x},${a.y}) and ${b.tag} (${b.x},${b.y})`);
    }
  }
}

function renderComposedPng(
  res: SkyResult,
  width: number,
  height: number,
  sheet: PNG,
  tilesPerRow = 48,
  tileSize = 16,
): Buffer {
  const out = new PNG({
    width: width * tileSize,
    height: height * tileSize,
  });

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

const tileset = createSkyIslandTileset();
const pal = skyPaletteFromTileset(tileset);
const sheet = PNG.sync.read(readFileSync("public/assets/sky-island/sky-island-chipset.png"));

// 1. Verify SKY_MIN_SIZE invariants across all 8 styles & seeds 0, 1, 2
const usedF18 = new Set<string>();
for (const style of ALL_STYLES) {
  const min = SKY_MIN_SIZE[style];
  for (const seed of SEEDS) {
    const res = composeSkyIsland({ width: min.w, height: min.h, style, seed }, pal);
    assertInvariants(tileset, pal, style, min.w, min.h, seed, res);
    for (const b of res.buildings) if (b.kit.startsWith("si-f18-")) usedF18.add(b.kit);
    for (const p of res.props) if (p.kit.startsWith("si-f18-")) usedF18.add(p.kit);
  }
}
console.log(
  `[sky_island] SKY_MIN_SIZE invariant matrix PASSED (${ALL_STYLES.length} styles x ${SEEDS.length} seeds = ${ALL_STYLES.length * SEEDS.length} runs)`,
);

// 2. Render 3 Floor-180 showcase PNGs
const OUT_DIR = "public/assets/sky-island-references";
mkdirSync(OUT_DIR, { recursive: true });

const SHOWCASES: readonly {
  readonly style: SkyComposeStyle;
  readonly width: number;
  readonly height: number;
  readonly seed: number;
  readonly outFile: string;
}[] = [
  { style: "village", width: 50, height: 34, seed: 1, outFile: `${OUT_DIR}/f18-village.png` },
  { style: "dock", width: 54, height: 32, seed: 1, outFile: `${OUT_DIR}/f18-dock.png` },
  { style: "room-shrine", width: 20, height: 18, seed: 1, outFile: `${OUT_DIR}/f18-room-shrine.png` },
];

for (const s of SHOWCASES) {
  const res = composeSkyIsland({ width: s.width, height: s.height, style: s.style, seed: s.seed }, pal);
  assertInvariants(tileset, pal, s.style, s.width, s.height, s.seed, res);
  for (const b of res.buildings) if (b.kit.startsWith("si-f18-")) usedF18.add(b.kit);
  for (const p of res.props) if (p.kit.startsWith("si-f18-")) usedF18.add(p.kit);

  const buf = renderComposedPng(res, s.width, s.height, sheet, tileset.tilesPerRow ?? 48, tileset.tileSize ?? 16);
  writeFileSync(s.outFile, buf);
  console.log(
    `[sky_island] ${s.style} (${s.width}x${s.height}, seed=${s.seed}) -> ${s.outFile} | buildings=${res.buildings.length} bridges=${res.bridges.length} props=${res.props.length} notes=[${res.notes.join("; ")}]`,
  );
}

console.log(`[sky_island] Distinct si-f18-* kits exercised: ${usedF18.size}`);
