#!/usr/bin/env bun
/**
 * Real-engine Before vs After Beodeul Harbor Terrace Town renderer (EasyRPG 90%+ Affinity Overhaul).
 * Produces:
 *   - verify-shots/beodeul-p3-showcase/p3-beodeul-before-legacy.png (AS-IS non-modular houses + flat 1-cell ledge)
 *   - verify-shots/beodeul-p3-showcase/p3-beodeul-after-overhaul.png (TO-BE EasyRPG-grammar modular cat73 houses + pillowed cobble/seawall/curbs/stairs + 2-tier fountain, timber knee-brace piers, clinker boats & sapphire waves)
 */
import { mkdirSync, writeFileSync } from "node:fs";
import { renderMapPng } from "../../qa-game/render.mts";
import { createBlankProject } from "../../../src/project/defaults/defaultProject.ts";
import { ensureBundledTilesets } from "../../../src/project/defaults/defaultAssets.ts";
import { layVillageCanvasInDraft } from "../../../src/editor/tools/villageCanvas.ts";
import type { GameMap, Project, SectionStructureKitDef } from "../../../src/project/types.ts";

mkdirSync("verify-shots/beodeul-p3-showcase", { recursive: true });

function makeBaseMap(project: Project, id: string, name: string, width: number, height: number): GameMap {
  const map: GameMap = {
    id,
    name,
    width,
    height,
    tilesetId: "beodeul_city",
    tileSize: 16,
    lowerTiles: new Array<number>(width * height).fill(737),
    upperTiles: new Array<number>(width * height).fill(-1),
    lowerOverlayTiles: new Array<number>(width * height).fill(-1),
    upperOverlayTiles: new Array<number>(width * height).fill(-1),
    events: [],
  };
  project.maps[id] = map;
  return map;
}

function stampDirect(
  map: GameMap,
  kit: SectionStructureKitDef | undefined,
  x0: number,
  y0: number,
  clearUpperOnLower = false,
): void {
  if (!kit) throw new Error("Missing required SectionStructureKitDef in stampDirect!");
  const W = map.width, H = map.height;
  for (let dy = 0; dy < kit.rows.length; dy++) {
    const gy = y0 + dy;
    if (gy < 0 || gy >= H) continue;
    const row = kit.rows[dy]!;
    for (let dx = 0; dx < kit.width; dx++) {
      const gx = x0 + dx;
      if (gx < 0 || gx >= W) continue;
      const idx = gy * W + gx;
      const lo = row.tiles?.[dx] ?? -1;
      const up = row.upperTiles?.[dx] ?? -1;
      if (lo >= 0) {
        map.lowerTiles[idx] = lo;
        if (clearUpperOnLower && up < 0) {
          map.upperTiles[idx] = -1;
          if (map.upperOverlayTiles) map.upperOverlayTiles[idx] = -1;
        }
      }
      if (up >= 0) {
        if (clearUpperOnLower) {
          map.upperTiles[idx] = up;
          if (map.upperOverlayTiles) map.upperOverlayTiles[idx] = -1;
        } else if ((map.upperTiles[idx] ?? -1) >= 0 && map.upperOverlayTiles) {
          map.upperOverlayTiles[idx] = up;
        } else {
          map.upperTiles[idx] = up;
        }
      }
    }
  }
}

// ---------------------------------------------------------------------------
// 1) AS-IS Legacy Beodeul Harbor Village (non-modular bd-house-* + flat 1-cell bank)
// ---------------------------------------------------------------------------
{
  const project = createBlankProject() as Project;
  ensureBundledTilesets(project);
  const W = 40, H = 32;
  const map = makeBaseMap(project, "map_legacy", "구형 버들항 포구", W, H);
  layVillageCanvasInDraft(
    project,
    {
      mode: "replace",
      tilesetId: "beodeul_city",
      width: W,
      height: H,
      baseMaterial: "beodeul_grass",
      surfaces: [
        { kind: "rect", material: "beodeul_canal_lake_47", x: 0, y: 24, w: 40, h: 8 },
        { kind: "rect", material: "beodeul_plaza_autotile", x: 4, y: 19, w: 32, h: 5 },
        { kind: "path", material: "beodeul_road_autotile", width: 2, points: [{ x: 20, y: 2 }, { x: 20, y: 19 }] },
        { kind: "path", material: "beodeul_road_autotile", width: 2, points: [{ x: 4, y: 10 }, { x: 35, y: 10 }] },
      ],
      buildings: [],
    },
    { tilesetId: "beodeul_city", prepare: () => ({ map }) },
  );

  const kits = new Map(
    (project.tilesets.beodeul_city?.structureKits ?? [])
      .filter((k): k is SectionStructureKitDef => k.kind === "section")
      .map((k) => [k.id, k]),
  );
  stampDirect(map, kits.get("bd-house-h101_0"), 4, 3, true);
  stampDirect(map, kits.get("bd-house-h107_0"), 12, 3, true);
  stampDirect(map, kits.get("bd-house-inn"), 23, 2, true);
  stampDirect(map, kits.get("bd-house-h131_0"), 32, 3, true);
  stampDirect(map, kits.get("bd-house-h111_1"), 5, 12, true);
  stampDirect(map, kits.get("bd-house-h119_0"), 13, 12, true);
  stampDirect(map, kits.get("bd-house-ware0"), 23, 12, true);
  stampDirect(map, kits.get("bd-house-h102_0"), 31, 12, true);
  stampDirect(map, kits.get("bd-prop-well_roofed"), 17, 20, true);
  stampDirect(map, kits.get("bd-v5-wooden-jetty-pier"), 18, 23);
  stampDirect(map, kits.get("bd-tree-d43edd"), 0, 12);
  stampDirect(map, kits.get("bd-tree-5844f6"), 36, 13);

  const { png, note } = renderMapPng(project, map);
  if (note) throw new Error(note);
  writeFileSync("verify-shots/beodeul-p3-showcase/p3-beodeul-before-legacy.png", png);
  console.log("Wrote verify-shots/beodeul-p3-showcase/p3-beodeul-before-legacy.png");
}

// ---------------------------------------------------------------------------
// 2) TO-BE EasyRPG 90%+ Visual Grammar Beodeul Harbor Terrace Town (640x560)
// ---------------------------------------------------------------------------
{
  const project = createBlankProject() as Project;
  ensureBundledTilesets(project);
  const W = 40, H = 34;
  const map = makeBaseMap(project, "map_p3", "신형 버들항 단구·항구 (EasyRPG 문법)", W, H);

  const kits = new Map(
    (project.tilesets.beodeul_city?.structureKits ?? [])
      .filter((k): k is SectionStructureKitDef => k.kind === "section")
      .map((k) => [k.id, k]),
  );

  // 1) Native beodeul_city grass (`tile 737` initialized by makeBaseMap) preserved across y=0..18!

  // 2) Full-width EasyRPG curbed 2-tile stone boulevard across upper terrace (x=0..39, y=8..9)
  const boulevard = kits.get("bd-fable-boulevard-4x2");
  for (let gx = 0; gx < W; gx += 4) {
    stampDirect(map, boulevard, gx, 8, true);
  }

  // 3) Unified EasyRPG 3D convex cobble plaza across the entire harbor promenade (x=0..39, y=19..24)
  const quayPlaza = kits.get("bd-fable-quay-plaza-4x4");
  if (!quayPlaza) throw new Error("Missing bd-fable-quay-plaza-4x4");
  for (let gy = 19; gy <= 24; gy++) {
    for (let gx = 0; gx < W; gx++) {
      const lo = quayPlaza.rows[(gy - 19) % 4]?.tiles?.[gx % 4] ?? -1;
      if (lo >= 0) map.lowerTiles[gy * W + gx] = lo;
    }
  }

  // Raised EasyRPG 3D dressed-stone north plaza curb with ragged grass edge across y=19 (x=0..18 and x=21..39)
  const plazaCurb = kits.get("bd-fable-plaza-curb-4x1");
  if (!plazaCurb) throw new Error("Missing bd-fable-plaza-curb-4x1");
  for (let gx = 0; gx < W; gx++) {
    if (gx === 19 || gx === 20) continue;
    const lo = plazaCurb.rows[0]?.tiles?.[gx % 4] ?? -1;
    if (lo >= 0) map.lowerTiles[19 * W + gx] = lo;
  }

  // Central north-south EasyRPG curbed stone avenue (x=19..20, y=11..18) + L-corner miter junctions at y=9 and y=19!
  const aveNs = kits.get("bd-fable-avenue-ns-2x2");
  if (!aveNs) throw new Error("Missing bd-fable-avenue-ns-2x2");
  for (const gy of [11, 13, 15, 17]) {
    stampDirect(map, aveNs, 19, gy, true);
  }
  const aveJunc = kits.get("bd-fable-avenue-junction-2x2");
  if (!aveJunc) throw new Error("Missing bd-fable-avenue-junction-2x2");
  // True 4-way "+" crossroad: rows[1] (SW/SE L-curbs) branches south from boulevard at y=9; rows[0] (NW/NE L-curbs) opens into plaza at y=19!
  map.lowerTiles[9 * W + 19] = aveJunc.rows[1]?.tiles?.[0] ?? -1;
  map.lowerTiles[9 * W + 20] = aveJunc.rows[1]?.tiles?.[1] ?? -1;
  map.lowerTiles[19 * W + 19] = aveJunc.rows[0]?.tiles?.[0] ?? -1;
  map.lowerTiles[19 * W + 20] = aveJunc.rows[0]?.tiles?.[1] ?? -1;

  // 4) Full-width EasyRPG pillowed castle seawall (x=0..39, y=25..26) & vivid sapphire scalloped harbor water (y=27..33)
  const quayWall = kits.get("bd-fable-quay-wall-4x2");
  for (let qx = 0; qx < W; qx += 4) {
    stampDirect(map, quayWall, qx, 25, true);
  }

  const harborWater = kits.get("bd-fable-harbor-water-4x4");
  if (!harborWater) throw new Error("Missing bd-fable-harbor-water-4x4");
  for (let gy = 27; gy < H; gy++) {
    for (let gx = 0; gx < W; gx++) {
      const lo = harborWater.rows[(gy - 27) % 4]?.tiles?.[gx % 4] ?? -1;
      if (lo >= 0) map.lowerTiles[gy * W + gx] = lo;
    }
  }

  // 5) Full-width (x=0..39) upper terrace EasyRPG low-luminance coastal cliff (`cliff-rock`, y=0..9 at level 1)
  //    + 8px-periodic cut-stone staircase (`bd-fable-terrace-stairs`) across cliff face (wallDecor y=9,row=1) & landing (y=10)!
  const stairs = kits.get("bd-fable-terrace-stairs");
  if (!stairs) throw new Error("Missing bd-fable-terrace-stairs");
  const stTopL = stairs.rows[0]?.tiles?.[0] ?? -1;
  const stTopR = stairs.rows[0]?.tiles?.[1] ?? -1;
  const stBotL = stairs.rows[1]?.tiles?.[0] ?? -1;
  const stBotR = stairs.rows[1]?.tiles?.[1] ?? -1;
  map.lowerTiles[10 * W + 19] = stBotL;
  map.lowerTiles[10 * W + 20] = stBotR;
  map.upperTiles[10 * W + 19] = stBotL;
  map.upperTiles[10 * W + 20] = stBotR;

  const levels = new Array<number>(W * H).fill(0);
  const ramps = new Array<number>(W * H).fill(0);
  for (let y = 0; y <= 9; y++) {
    for (let x = 0; x < W; x++) levels[y * W + x] = 1;
  }
  map.relief = {
    width: W,
    height: H,
    levels,
    ramps,
    style: "cliff-rock",
    wallDecor: [
      { x: 19, y: 9, row: 1, tile: stTopL },
      { x: 20, y: 9, row: 1, tile: stTopR },
    ],
  };

  // 6) 100% Modular 2-Layer EasyRPG Architecture (`cat73_easyrpg_harbor_houses`, Laws 1-5):
  // Upper cliff terrace lineup (y=1..7 -> 1 full tile grass margin at top, bottom row y=7 opening onto boulevard y=8..9!):
  stampDirect(map, kits.get("bd-bgen-m100-erpg-stone-gable-cottage"), 3, 3, true);        // 6x5 (x=3..8, y=3..7)
  stampDirect(map, kits.get("bd-bgen-m100-erpg-harbor-guild-inn"), 10, 1, true);          // 8x7 (x=10..17, y=1..7)
  stampDirect(map, kits.get("bd-bgen-m100-erpg-port-council-hall"), 22, 1, true);         // 8x7 (x=22..29, y=1..7)
  stampDirect(map, kits.get("bd-bgen-m100-erpg-log-carpenter-home"), 30, 3, true);        // 7x5 (x=30..36, y=3..7)

  // Lower harbor promenade lineup (bottom row y=18 opening directly onto stone harbor plaza y=19 — 8 DISTINCT archetypes, zero Z12/Z22 stacking!):
  stampDirect(map, kits.get("bd-bgen-m100-erpg-fisher-red-cottage"), 4, 14, true);        // 6x5 (x=4..9, y=14..18)
  stampDirect(map, kits.get("bd-bgen-m100-erpg-village-bakery"), 11, 14, true);           // 7x5 (x=11..17, y=14..18 — warm 1F brick bakery w/ bread sign!)
  stampDirect(map, kits.get("bd-bgen-m100-erpg-quay-tavern"), 21, 14, true);              // 6x5 (x=21..26, y=14..18)
  stampDirect(map, kits.get("bd-bgen-m100-erpg-harbor-warehouse-hall"), 28, 12, true);    // 8x7 (x=28..35, y=12..18)

  // 7) EasyRPG-Grammar Varied Trees (Oak on upper-west, Willow on upper-east vs Grand Willow on mid-west, Waterside Willow/Bush on mid-east!)
  stampDirect(map, kits.get("bd-fable-oak-harbor"), 0, 2);
  stampDirect(map, kits.get("bd-fable-willow-waterside"), 37, 3);
  stampDirect(map, kits.get("bd-fable-willow-grand"), 0, 14);
  stampDirect(map, kits.get("bd-fable-oak-harbor"), 37, 14);

  // EasyRPG Panel-B 2-tier pillowed-stone fountain centered in the civic harbor square
  stampDirect(map, kits.get("bd-fable-harbor-fountain"), 18, 20);

  // Non-periodic Asymmetric Wooden Piers (`x=8..10` in Z41/42 vs `x=31..33` in Z44 — 23-tile irregular harbor spacing, NOT 20-tile half-map!)
  stampDirect(map, kits.get("bd-fable-harbor-pier"), 8, 25);
  stampDirect(map, kits.get("bd-fable-harbor-pier"), 31, 25);

  // Genuinely Asymmetric Boats:
  // - West boat moored SNUG against East side of West Pier at (11, 27), tied directly to pier bollard rope!
  // - East boat anchored far offshore in deep waters at (25, 30) (between central bay & east pier)!
  stampDirect(map, kits.get("bd-fable-harbor-boat"), 11, 27);
  stampDirect(map, kits.get("bd-fable-harbor-boat"), 25, 30);

  // Asymmetric waterfront landmarks along the quay promenade
  stampDirect(map, kits.get("bd-fable-harbor-beacon"), 2, 22);
  stampDirect(map, kits.get("bd-fable-fish-stall"), 7, 21);
  stampDirect(map, kits.get("bd-fable-quay-cargo"), 15, 23);
  stampDirect(map, kits.get("bd-fable-harbor-crane"), 35, 22);

  // 8) Rich Asymmetric EasyRPG RTP-Density Village Props (31 transparent-upperTile same-chipset props across all 3 tiers!):
  // Upper cliff terrace & 640px boulevard (`Z11..Z14`)
  stampDirect(map, kits.get("bd-tree-37f48b"), 3, 1);
  stampDirect(map, kits.get("bd-prop-bench_wood"), 1, 7);
  stampDirect(map, kits.get("bd-prop-lamp_crook"), 9, 5);
  stampDirect(map, kits.get("bd-tree-0f7ed1"), 18, 1);
  stampDirect(map, kits.get("bd-prop-sandwich_board"), 17, 8);
  stampDirect(map, kits.get("bd-prop-planter_round"), 18, 7);
  stampDirect(map, kits.get("bd-prop-bench_wood"), 20, 2);
  stampDirect(map, kits.get("bd-prop-lamp_crook"), 21, 5);
  stampDirect(map, kits.get("bd-prop-door_pots"), 29, 8);
  stampDirect(map, kits.get("bd-tree-132848"), 35, 1);
  stampDirect(map, kits.get("bd-prop-lamp_crook"), 37, 6);
  stampDirect(map, kits.get("bd-prop-crate_apple"), 38, 7);
  stampDirect(map, kits.get("bd-prop-crate_cabbage"), 39, 7);

  // Mid-lawn band below retaining cliff (`Z21..Z24`, y=10..13 — streetlamps ON the mid-lawn band, round bushes, park nook vs laundry yard!)
  stampDirect(map, kits.get("bd-tree-f4f319"), 1, 11);
  stampDirect(map, kits.get("bd-prop-bench_wood"), 4, 11);
  stampDirect(map, kits.get("bd-prop-flowerbox_long"), 6, 12);
  stampDirect(map, kits.get("bd-prop-lamp_crook"), 9, 10);
  stampDirect(map, kits.get("bd-tree-0f7ed1"), 13, 11);
  stampDirect(map, kits.get("bd-prop-lamp_crook"), 18, 14);
  stampDirect(map, kits.get("bd-prop-planter_round"), 18, 17);
  stampDirect(map, kits.get("bd-prop-laundry_rack"), 22, 11);
  stampDirect(map, kits.get("bd-prop-lamp_crook"), 25, 10);
  stampDirect(map, kits.get("bd-prop-fish_barrel"), 27, 16);
  stampDirect(map, kits.get("bd-tree-37f48b"), 37, 11);
  stampDirect(map, kits.get("bd-prop-planter_round"), 36, 13);

  // Asymmetric Harbor Promenade (`Z31..Z34` — cohesive dark iron crook lamps clear of all doors & windows, populated lower-center quay apron!)
  stampDirect(map, kits.get("bd-prop-net_rack"), 4, 20);
  stampDirect(map, kits.get("bd-prop-lamp_crook"), 10, 17);
  stampDirect(map, kits.get("bd-prop-fish_crates"), 11, 22);
  stampDirect(map, kits.get("bd-prop-flower_cart"), 14, 20);
  stampDirect(map, kits.get("bd-prop-bench_wood"), 18, 24);
  stampDirect(map, kits.get("bd-prop-crate_fish"), 21, 24);
  stampDirect(map, kits.get("bd-prop-crate_apple"), 22, 24);
  stampDirect(map, kits.get("bd-prop-sandwich_board"), 22, 19);
  stampDirect(map, kits.get("bd-prop-parasol_table"), 23, 20);
  stampDirect(map, kits.get("bd-prop-fish_crates"), 25, 23);
  stampDirect(map, kits.get("bd-prop-lamp_crook"), 27, 17);
  stampDirect(map, kits.get("bd-prop-anchor_display"), 30, 20);
  stampDirect(map, kits.get("bd-prop-veg_cart"), 33, 20);
  stampDirect(map, kits.get("bd-prop-fish_barrel"), 38, 23);

  const { png, note } = renderMapPng(project, map);
  if (note) throw new Error(note);
  writeFileSync("verify-shots/beodeul-p3-showcase/p3-beodeul-after-overhaul.png", png);
  console.log("Wrote verify-shots/beodeul-p3-showcase/p3-beodeul-after-overhaul.png");
}
process.exit(0);
