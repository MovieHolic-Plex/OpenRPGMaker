import propsJson from "@/editor/wfc/data/props.json";
import { mulberry32 } from "@/editor/wfc/rng";
import type { WfcThemeId } from "@/editor/wfc/types";

export type WfcPropKind = "tree" | "bush" | "flower" | "fence" | "barrel" | "lamp";

export type WfcPropDef = {
  readonly id: string;
  readonly kind: WfcPropKind;
  readonly w: number;
  readonly h: number;
  /** Row-major upper-layer tiles. -1 is empty and does not collide. */
  readonly upper: readonly number[];
};

export type WfcPropCell = { readonly x: number; readonly y: number; readonly tile: number };
export type WfcPlacedProp = { readonly id: string; readonly kind: WfcPropKind; readonly x: number; readonly y: number; readonly w: number; readonly h: number };

const PROPS = propsJson as readonly WfcPropDef[];

const WET = new Set([
  "auto:beodeul_canal_lake_47",
  "auto:beodeul_lakeshore_grass",
  "auto:beodeul_lakeshore_sand",
  "auto:beodeul_water_clear_brook",
  "auto:beodeul_water_deep_sea",
  "auto:beodeul_water_jade_pond",
  "auto:beodeul_water_marsh_bog",
  "auto:beodeul_water_surf_foam",
  "auto:beodeul_water_mountain_rapid",
  "auto:beodeul_water_hot_spring",
  "auto:beodeul_water_starlight_mana",
  "auto:beodeul_liquid_poison_mire",
  "auto:beodeul_liquid_molten_lava",
]);
const VILLAGE_PATH = new Set(["auto:beodeul_road_autotile", "auto:beodeul_yard_cobble", "auto:beodeul_sand_autotile"]);
const FIELD_BARE = new Set(["auto:farmland", "auto:farmland_watered", "auto:beodeul_farm_lane"]);

/**
 * Upper-layer pass. Footprints may touch but opaque cells never share a tile,
 * and a prop is refused on water or on that theme's paths.
 */
export type WfcDensity = "sparse" | "normal" | "dense";

export function placeThemeProps(input: {
  readonly theme: WfcThemeId;
  readonly width: number;
  readonly height: number;
  readonly ground: readonly string[];
  readonly seed: number;
  readonly density?: WfcDensity;
}): WfcPropCell[] {
  return placeThemePropsDetailed(input).cells;
}

export function placeThemePropsDetailed(input: {
  readonly theme: WfcThemeId;
  readonly width: number;
  readonly height: number;
  readonly ground: readonly string[];
  readonly seed: number;
  readonly density?: WfcDensity;
}): { readonly cells: WfcPropCell[]; readonly items: WfcPlacedProp[] } {
  const occupied = new Uint8Array(input.width * input.height);
  const writes: WfcPropCell[] = [];
  const items: WfcPlacedProp[] = [];
  const rng = mulberry32(input.seed ^ 0x9e3779b9);
  if (input.theme === "forest") placeForest(input, occupied, writes, items, rng, input.density ?? "dense");
  else if (input.theme === "village") placeVillage(input, occupied, writes, items, rng);
  else placeFieldFlowers(input, occupied, writes, items, rng);
  return { cells: writes, items };
}

function placeForest(
  input: { readonly width: number; readonly height: number; readonly ground: readonly string[] },
  occupied: Uint8Array,
  writes: WfcPropCell[],
  items: WfcPlacedProp[],
  rng: () => number,
  density: WfcDensity,
): void {
  const trees = PROPS.filter((prop) => prop.kind === "tree" && prop.w <= 3);
  const anchors: { x: number; y: number }[] = [];
  const grass = input.ground.filter((symbol) => symbol === "grass").length;
  const cover = density === "sparse" ? 0.22 : density === "normal" ? 0.42 : 0.62;
  const target = Math.floor(grass * cover);
  let covered = 0;
  for (let attempt = 0; attempt < input.width * input.height * 6 && covered < target; attempt += 1) {
    const prop = trees[Math.floor(rng() * trees.length)];
    if (!prop) break;
    let x = Math.floor(rng() * input.width);
    let y = Math.floor(rng() * input.height);
    if (anchors.length > 0 && rng() < 0.78) {
      const anchor = anchors[Math.floor(rng() * anchors.length)];
      if (anchor) {
        x = anchor.x + Math.floor(rng() * (prop.w + 2)) - 1;
        y = anchor.y + Math.floor(rng() * (prop.h + 2)) - 1;
      }
    }
    const added = tryPlace(input, occupied, writes, items, prop, x, y, (symbol) => symbol === "grass");
    if (added > 0) {
      covered += added;
      anchors.push({ x, y });
    }
  }
  scatter(input, occupied, writes, items, rng, PROPS.filter((prop) => prop.kind === "bush" && prop.w <= 2), 0.08, (symbol) => symbol === "grass");
  scatter(input, occupied, writes, items, rng, PROPS.filter((prop) => prop.kind === "flower" && prop.w === 1 && prop.h === 1), 0.05, (symbol) => symbol === "grass");
}

function placeVillage(
  input: { readonly width: number; readonly height: number; readonly ground: readonly string[] },
  occupied: Uint8Array,
  writes: WfcPropCell[],
  items: WfcPlacedProp[],
  rng: () => number,
): void {
  const yard = (symbol: string) => symbol === "grass";
  const fence = PROPS.find((prop) => prop.kind === "fence");
  if (fence) placeFenceRuns(input, occupied, writes, items, fence, yard);
  for (const block of yardBlocks(input, yard)) {
    if (block.w < 3 || block.h < 3) continue;
    const lamp = PROPS.find((prop) => prop.kind === "lamp" && prop.w === 1);
    const barrel = PROPS.find((prop) => prop.kind === "barrel" && prop.w === 1);
    if (lamp && rng() < 0.85) tryPlace(input, occupied, writes, items, lamp, block.x + 1, block.y + block.h - lamp.h - 1, yard);
    if (barrel && rng() < 0.7) tryPlace(input, occupied, writes, items, barrel, block.x + block.w - 2, block.y + 1, yard);
  }
}

function placeFieldFlowers(
  input: { readonly width: number; readonly height: number; readonly ground: readonly string[] },
  occupied: Uint8Array,
  writes: WfcPropCell[],
  items: WfcPlacedProp[],
  rng: () => number,
): void {
  scatter(input, occupied, writes, items, rng, PROPS.filter((prop) => prop.kind === "flower" && prop.w === 1), 0.2, (symbol) => symbol === "grass" && !FIELD_BARE.has(symbol));
}

function scatter(
  input: { readonly width: number; readonly height: number; readonly ground: readonly string[] },
  occupied: Uint8Array,
  writes: WfcPropCell[],
  items: WfcPlacedProp[],
  rng: () => number,
  props: readonly WfcPropDef[],
  chance: number,
  allow: (symbol: string) => boolean,
): void {
  if (props.length === 0) return;
  for (let y = 0; y < input.height; y += 1) {
    for (let x = 0; x < input.width; x += 1) {
      if (rng() > chance) continue;
      const prop = props[Math.floor(rng() * props.length)];
      if (prop) tryPlace(input, occupied, writes, items, prop, x, y, allow);
    }
  }
}

function placeFenceRuns(
  input: { readonly width: number; readonly height: number; readonly ground: readonly string[] },
  occupied: Uint8Array,
  writes: WfcPropCell[],
  items: WfcPlacedProp[],
  fence: WfcPropDef,
  yard: (symbol: string) => boolean,
): void {
  for (let y = 0; y < input.height; y += 1) {
    let x = 0;
    while (x < input.width) {
      if (!fenceCell(input, x, y, yard)) {
        x += 1;
        continue;
      }
      const start = x;
      while (x < input.width && fenceCell(input, x, y, yard)) x += 1;
      const span = x - start;
      if (span < 3) continue;
      if (fence.w === 1) {
        for (let dx = 0; dx < span; dx += 1) tryPlace(input, occupied, writes, items, fence, start + dx, y, yard);
        continue;
      }
      const runs = Math.floor(span / fence.w);
      if (runs < 1) continue;
      const used = runs * fence.w;
      const origin = start + Math.floor((span - used) / 2);
      for (let run = 0; run < runs; run += 1) {
        tryPlace(input, occupied, writes, items, fence, origin + run * fence.w, y, yard);
      }
    }
  }
}

function fenceCell(
  input: { readonly width: number; readonly height: number; readonly ground: readonly string[] },
  x: number,
  y: number,
  yard: (symbol: string) => boolean,
): boolean {
  if (y + 1 >= input.height) return false;
  const here = input.ground[y * input.width + x] ?? "";
  const south = input.ground[(y + 1) * input.width + x] ?? "";
  return yard(here) && VILLAGE_PATH.has(south);
}

function yardBlocks(
  input: { readonly width: number; readonly height: number; readonly ground: readonly string[] },
  yard: (symbol: string) => boolean,
): { x: number; y: number; w: number; h: number }[] {
  const seen = new Uint8Array(input.width * input.height);
  const blocks: { x: number; y: number; w: number; h: number }[] = [];
  for (let y = 0; y < input.height; y += 1) {
    for (let x = 0; x < input.width; x += 1) {
      const index = y * input.width + x;
      if (seen[index] || !yard(input.ground[index] ?? "")) continue;
      let w = 0;
      while (x + w < input.width && yard(input.ground[y * input.width + x + w] ?? "") && !seen[y * input.width + x + w]) w += 1;
      let h = 1;
      while (y + h < input.height) {
        let row = true;
        for (let dx = 0; dx < w; dx += 1) {
          if (!yard(input.ground[(y + h) * input.width + x + dx] ?? "")) row = false;
        }
        if (!row) break;
        h += 1;
      }
      for (let dy = 0; dy < h; dy += 1) {
        for (let dx = 0; dx < w; dx += 1) seen[(y + dy) * input.width + x + dx] = 1;
      }
      blocks.push({ x, y, w, h });
    }
  }
  return blocks;
}

function tryPlace(
  input: { readonly width: number; readonly height: number; readonly ground: readonly string[] },
  occupied: Uint8Array,
  writes: WfcPropCell[],
  items: WfcPlacedProp[],
  prop: WfcPropDef,
  x: number,
  y: number,
  allow: (symbol: string) => boolean,
): number {
  if (x < 0 || y < 0 || x + prop.w > input.width || y + prop.h > input.height) return 0;
  const cells: WfcPropCell[] = [];
  for (let dy = 0; dy < prop.h; dy += 1) {
    for (let dx = 0; dx < prop.w; dx += 1) {
      const tile = prop.upper[dy * prop.w + dx] ?? -1;
      if (tile < 0) continue;
      const index = (y + dy) * input.width + (x + dx);
      if (occupied[index]) return 0;
      const symbol = input.ground[index] ?? "";
      if (WET.has(symbol) || !allow(symbol)) return 0;
      cells.push({ x: x + dx, y: y + dy, tile });
    }
  }
  if (cells.length === 0) return 0;
  for (const cell of cells) {
    occupied[cell.y * input.width + cell.x] = 1;
    writes.push(cell);
  }
  items.push({ id: prop.id, kind: prop.kind, x, y, w: prop.w, h: prop.h });
  return cells.length;
}
