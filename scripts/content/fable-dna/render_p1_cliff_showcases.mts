#!/usr/bin/env bun
/**
 * Real-engine P1 Beodeul Village Cliff Showcase Renderer.
 * Demonstrates:
 *   - 1-level (16px) and 2-level (32px) natural cliff walls
 *   - North crest smooth graded drop shadow (zero 50% checkerboard!)
 *   - Clean west & east side walls + soft cast shadows
 *   - 100% flush even-row Beodeul chipset stone stairs flanked by natural cliff cheek walls
 *   - Organic aperiodic meadow lawn (mixing `bd-fable-meadow-4x4` grass cells with color-matched `737` so wildflowers never form a 64px grid)
 */
import { mkdirSync, writeFileSync } from "node:fs";
import { PNG } from "pngjs";
import { renderMapPng } from "../../qa-game/render.mts";
import { createBlankProject } from "../../../src/project/defaults/defaultProject.ts";
import { ensureBundledTilesets } from "../../../src/project/defaults/defaultAssets.ts";
import type { GameMap, Project, SectionStructureKitDef } from "../../../src/project/types.ts";

mkdirSync("verify-shots/beodeul-p3-showcase", { recursive: true });

const project = createBlankProject() as Project;
ensureBundledTilesets(project);

const LOOKS = ["grass-steps", "cliff-rock", "cliff-strata", "cliff-ledge"] as const;

for (const style of LOOKS) {
  const W = 28, H = 18;
  const lowerTiles = new Array<number>(W * H).fill(737);
  const kits = new Map(
    (project.tilesets.beodeul_city?.structureKits ?? [])
      .filter((k): k is SectionStructureKitDef => k.kind === "section")
      .map((k) => [k.id, k]),
  );
  const meadow = kits.get("bd-fable-meadow-4x4");
  if (meadow) {
    // Flower cells in bd-fable-meadow-4x4 are at (dx=1, dy=0) and (dx=3, dy=2); only keep flowers in sparse hashed blocks!
    for (let gy = 0; gy < H; gy++) {
      for (let gx = 0; gx < W; gx++) {
        const bx = gx >> 2, by = gy >> 2;
        const dx = gx & 3, dy = gy & 3;
        const isFlowerCell = (dx === 1 && dy === 0) || (dx === 3 && dy === 2);
        const keepFlower = ((bx * 73 + by * 137 + 19) % 7) === 0;
        if (isFlowerCell && !keepFlower) {
          // Use adjacent flower-free meadow cell so grass texture stays 100% calm Fable-DNA meadow with zero 64px flower grid!
          const altLo = meadow.rows[(dy + 1) & 3]?.tiles[dx] ?? 737;
          lowerTiles[gy * W + gx] = altLo >= 0 ? altLo : 737;
        } else {
          const lo = meadow.rows[dy]?.tiles?.[dx] ?? 737;
          lowerTiles[gy * W + gx] = lo >= 0 ? lo : 737;
        }
      }
    }
  }

  const levels = new Array<number>(W * H).fill(0);
  const ramps = new Array<number>(W * H).fill(0);
  const setRect = (x0: number, y0: number, x1: number, y1: number, lv: number) => {
    for (let y = y0; y <= y1; y++) {
      for (let x = x0; x <= x1; x++) {
        if (x >= 0 && y >= 0 && x < W && y < H) levels[y * W + x] = lv;
      }
    }
  };

  // Clean concentric stepped terraces (zero colliding 45-degree "<" chamfer notches!):
  // 1) Broad lower plateau (level 1): x=2..25, y=1..12 -> 1-level south cliff at y=12
  setRect(2, 1, 25, 12, 1);
  // 2) Tall 2-level mid plateau (level 3 = 32px tall cliff face!): x=4..23, y=1..8 -> full 32px 2-level cliff face dropping level 3 -> level 1!
  setRect(4, 1, 23, 8, 3);
  // 3) Upper citadel crown (level 4): x=7..18, y=1..4 -> 1-level south cliff onto level 3
  setRect(7, 1, 18, 4, 4);

  // Flush Beodeul chipset stone stairs (`rampArt("grass-steps")` per owner contract in styles.ts:435 & projectReliefSuite.test.ts:681):
  // Upper 1-level stair at y=4 (inside y=1..4): level 3 -> level 4 at x=12..13
  for (const x of [12, 13]) {
    levels[4 * W + x] = 3;
    ramps[4 * W + x] = 5;
  }
  // Mid 2-level stone stair flight at y=7..8 (inside y=1..8): level 1 -> level 3 at x=12..13
  for (const y of [7, 8]) for (const x of [12, 13]) {
    levels[y * W + x] = 1;
    ramps[y * W + x] = 5;
  }
  // Lower 1-level stone stairs at EVEN row y=12 (inside y=1..12): level 0 -> level 1 at x=6..7 and x=19..20
  for (const x of [6, 7, 19, 20]) {
    levels[12 * W + x] = 0;
    ramps[12 * W + x] = 5;
  }

  const map: GameMap = {
    id: `p1_${style}`,
    name: `P1 ${style}`,
    width: W,
    height: H,
    tilesetId: "beodeul_city",
    tileSize: 16,
    lowerTiles,
    upperTiles: new Array<number>(W * H).fill(-1),
    lowerOverlayTiles: new Array<number>(W * H).fill(-1),
    upperOverlayTiles: new Array<number>(W * H).fill(-1),
    events: [],
    relief: { width: W, height: H, levels, ramps, style },
  };
  project.maps[map.id] = map;

  const { png, note } = renderMapPng(project, map);
  if (note) throw new Error(note);

  const src = PNG.sync.read(png);
  const padTop = Math.max(0, src.height - H * 16 - 16);
  const cropH = src.height - padTop;
  const scale = 2;
  const out = new PNG({ width: src.width * scale, height: cropH * scale });
  for (let y = 0; y < cropH; y++) {
    for (let x = 0; x < src.width; x++) {
      const si = ((y + padTop) * src.width + x) * 4;
      for (let dy = 0; dy < scale; dy++) {
        for (let dx = 0; dx < scale; dx++) {
          const di = ((y * scale + dy) * out.width + (x * scale + dx)) * 4;
          out.data[di] = src.data[si]!;
          out.data[di + 1] = src.data[si + 1]!;
          out.data[di + 2] = src.data[si + 2]!;
          out.data[di + 3] = 255;
        }
      }
    }
  }
  const outPath = `verify-shots/beodeul-p3-showcase/p1-${style}-after.png`;
  writeFileSync(outPath, PNG.sync.write(out));
  console.log(`Rendered ${outPath} (${out.width}x${out.height} @2x)`);
}
