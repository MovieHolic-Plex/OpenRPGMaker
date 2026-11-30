import examplesJson from "@/editor/wfc/data/exampleLower.json";
import groupsJson from "@/editor/wfc/data/autotileGroups.json";
import { learnAdjacency, type TileGrid } from "@/editor/wfc/learn";
import type { WfcModel, WfcThemeId } from "@/editor/wfc/types";

const GRASS_TILE = 737;
const PLAZA_TILE = 1509;

type GroupEntry = { readonly name: string; readonly body: number; readonly members: readonly number[] };
type ExampleEntry = { readonly width: number; readonly height: number; readonly lower: readonly number[] };

const groups = groupsJson as Record<string, GroupEntry>;
const examples = examplesJson as Record<string, ExampleEntry>;

const tileToSymbol = new Map<number, string>();
tileToSymbol.set(GRASS_TILE, "grass");
tileToSymbol.set(PLAZA_TILE, "plaza");
for (const [id, group] of Object.entries(groups)) {
  for (const tile of group.members) tileToSymbol.set(tile, `auto:${id}`);
}

let cached: WfcModel | null = null;

/** Adjacency and counts learned from the bundled village maps plus solid terrain stamps on grass. */
export function beodeulGroundModel(): WfcModel {
  if (cached) return cached;
  cached = learnAdjacency({
    maps: [...exampleMaps(), ...syntheticTerrainMaps(), ...themeExampleMaps()],
    classify: (tile) => tileToSymbol.get(tile) ?? null,
    tileFor: (symbol) => {
      if (symbol === "grass") return GRASS_TILE;
      if (symbol === "plaza") return PLAZA_TILE;
      const group = groups[symbol.slice("auto:".length)];
      return group?.body ?? GRASS_TILE;
    },
    autotileGroupId: (symbol) => (symbol.startsWith("auto:") ? symbol.slice("auto:".length) : null),
  });
  return cached;
}

export function symbolIndex(model: WfcModel, tile: number): number | null {
  const symbol = tileToSymbol.get(tile);
  if (!symbol) return null;
  const index = model.symbols.indexOf(symbol);
  return index >= 0 ? index : null;
}

function exampleMaps(): TileGrid[] {
  return Object.values(examples).map((entry) => ({
    width: entry.width,
    height: entry.height,
    tiles: entry.lower,
  }));
}

/**
 * The village samples are mostly grass, water, and buildings.
 * Each outdoor autotile is stamped as a solid block on grass so its self-adjacency and grass edge are observed.
 */
function syntheticTerrainMaps(): TileGrid[] {
  const width = 24;
  const height = 16;
  const tiles = new Array<number>(width * height).fill(GRASS_TILE);
  const bodies = Object.values(groups).map((group) => group.body);
  let cursor = 0;
  for (let row = 0; row < 4; row += 1) {
    for (let col = 0; col < 4 && cursor < bodies.length; col += 1, cursor += 1) {
      stamp(tiles, width, 1 + col * 6, 1 + row * 4, 4, 3, bodies[cursor] ?? GRASS_TILE);
    }
  }
  stamp(tiles, width, 18, 12, 4, 3, PLAZA_TILE);
  // Road leaving the plaza, and a farm lane between the two farmland bodies, are separate small maps.
  const road = new Array<number>(width * height).fill(GRASS_TILE);
  stamp(road, width, 2, 6, 14, 3, groups.beodeul_road_autotile?.body ?? GRASS_TILE);
  stamp(road, width, 8, 6, 4, 8, groups.beodeul_yard_cobble?.body ?? GRASS_TILE);
  stamp(road, width, 16, 4, 6, 6, PLAZA_TILE);
  const field = new Array<number>(width * height).fill(GRASS_TILE);
  stamp(field, width, 2, 2, 8, 6, groups.farmland?.body ?? GRASS_TILE);
  stamp(field, width, 10, 2, 3, 6, groups.beodeul_farm_lane?.body ?? GRASS_TILE);
  stamp(field, width, 13, 2, 8, 6, groups.farmland_watered?.body ?? GRASS_TILE);
  const pond = new Array<number>(width * height).fill(GRASS_TILE);
  stamp(pond, width, 4, 3, 10, 8, groups.beodeul_lakeshore_grass?.body ?? GRASS_TILE);
  stamp(pond, width, 6, 5, 6, 4, groups.beodeul_canal_lake_47?.body ?? GRASS_TILE);
  stamp(pond, width, 16, 8, 6, 2, groups.beodeul_sand_autotile?.body ?? GRASS_TILE);
  return [
    { width, height, tiles },
    { width, height, tiles: road },
    { width, height, tiles: field },
    { width, height, tiles: pond },
  ];
}

/** Several small authored grounds per theme, so the learned edges match the layouts the brush paints. */
function themeExampleMaps(): TileGrid[] {
  const grass = GRASS_TILE;
  const sand = groups.beodeul_sand_autotile?.body ?? grass;
  const shore = groups.beodeul_lakeshore_grass?.body ?? grass;
  const water = groups.beodeul_canal_lake_47?.body ?? grass;
  const farm = groups.farmland?.body ?? grass;
  const wet = groups.farmland_watered?.body ?? grass;
  const lane = groups.beodeul_farm_lane?.body ?? grass;
  const road = groups.beodeul_road_autotile?.body ?? grass;
  const cobble = groups.beodeul_yard_cobble?.body ?? grass;
  const dirt = groups.beodeul_yard_dirt?.body ?? grass;
  const maps: TileGrid[] = [];
  const forestA = fill(16, 10, grass);
  for (let x = 1; x < 15; x += 1) forestA[4 * 16 + x] = sand;
  for (let y = 2; y < 8; y += 1) forestA[y * 16 + 8] = sand;
  const forestB = fill(12, 8, grass);
  stamp(forestB, 12, 3, 2, 5, 4, sand);
  const forestBank = fill(14, 8, grass);
  for (let y = 0; y < 8; y += 1) {
    forestBank[y * 14 + 1] = shore;
    forestBank[y * 14] = water;
  }
  const fieldA = fill(14, 10, grass);
  for (let y = 1; y < 9; y += 1) {
    for (let x = 1; x < 13; x += 1) fieldA[y * 14 + x] = x % 6 === 0 || y % 5 === 0 ? lane : farm;
  }
  const fieldB = fill(12, 8, grass);
  stamp(fieldB, 12, 1, 1, 4, 5, farm);
  stamp(fieldB, 12, 5, 1, 1, 5, lane);
  stamp(fieldB, 12, 6, 1, 5, 5, wet);
  const villageA = fill(16, 10, grass);
  for (let x = 0; x < 16; x += 1) villageA[4 * 16 + x] = road;
  for (let y = 0; y < 10; y += 1) villageA[y * 16 + 7] = road;
  stamp(villageA, 16, 1, 1, 4, 2, dirt);
  stamp(villageA, 16, 9, 6, 5, 3, cobble);
  const villageB = fill(12, 8, grass);
  for (let y = 0; y < 8; y += 1) villageB[y * 12 + 5] = cobble;
  stamp(villageB, 12, 7, 2, 4, 4, PLAZA_TILE);
  maps.push(
    { width: 16, height: 10, tiles: forestA },
    { width: 12, height: 8, tiles: forestB },
    { width: 14, height: 8, tiles: forestBank },
    { width: 14, height: 10, tiles: fieldA },
    { width: 12, height: 8, tiles: fieldB },
    { width: 16, height: 10, tiles: villageA },
    { width: 12, height: 8, tiles: villageB },
  );
  return maps;
}

function fill(width: number, height: number, tile: number): number[] {
  return new Array<number>(width * height).fill(tile);
}

function stamp(tiles: number[], width: number, x: number, y: number, w: number, h: number, tile: number): void {
  for (let yy = y; yy < y + h; yy += 1) {
    for (let xx = x; xx < x + w; xx += 1) tiles[yy * width + xx] = tile;
  }
}

export const WFC_THEMES: readonly { readonly id: WfcThemeId; readonly label: string; readonly symbols: readonly string[] }[] = [
  { id: "forest", label: "숲", symbols: ["grass", "auto:beodeul_sand_autotile", "auto:beodeul_lakeshore_grass"] },
  {
    id: "village",
    label: "마을",
    symbols: ["grass", "plaza", "auto:beodeul_road_autotile", "auto:beodeul_sand_autotile", "auto:beodeul_yard_cobble", "auto:beodeul_yard_dirt", "auto:beodeul_yard_flag"],
  },
  { id: "field", label: "밭", symbols: ["grass", "auto:farmland", "auto:farmland_watered", "auto:beodeul_farm_lane"] },
];

/** Canal water is not a theme symbol. A shore cell is only the one-cell falloff. */
export const CANAL_SYMBOL = "auto:beodeul_canal_lake_47";
export const SHORE_SYMBOL = "auto:beodeul_lakeshore_grass";

const ROLE_SYMBOLS: Record<WfcThemeId, Record<string, readonly string[]>> = {
  forest: { grass: ["grass"], path: ["auto:beodeul_sand_autotile"], bank: [SHORE_SYMBOL, "grass"] },
  field: {
    grass: ["grass"],
    path: ["auto:beodeul_farm_lane"],
    plot: ["auto:farmland", "auto:farmland_watered"],
    bank: ["grass"],
  },
  village: {
    grass: ["grass"],
    path: ["auto:beodeul_road_autotile"],
    yard: ["grass"],
    bank: ["grass"],
  },
};

const THEME_WEIGHTS: Record<WfcThemeId, Record<string, number>> = {
  forest: { grass: 16, "auto:beodeul_sand_autotile": 3, [SHORE_SYMBOL]: 4 },
  field: { grass: 2, "auto:farmland": 10, "auto:farmland_watered": 2, "auto:beodeul_farm_lane": 6 },
  village: {
    grass: 6,
    plaza: 2,
    "auto:beodeul_road_autotile": 6,
    "auto:beodeul_yard_cobble": 4,
    "auto:beodeul_yard_dirt": 4,
    "auto:beodeul_yard_flag": 2,
    "auto:beodeul_sand_autotile": 1,
  },
};

export function roleSymbols(theme: WfcThemeId, role: string): readonly string[] {
  return ROLE_SYMBOLS[theme][role] ?? ROLE_SYMBOLS[theme].grass ?? ["grass"];
}

export function themeBitmask(model: WfcModel, theme: WfcThemeId): number {
  const ids = WFC_THEMES.find((entry) => entry.id === theme)?.symbols ?? [];
  let mask = 0;
  for (const id of ids) {
    const index = model.symbols.indexOf(id);
    if (index >= 0) mask |= 1 << index;
  }
  return mask;
}

/** Target proportions. Learned counts stay on the model; they no longer boost water into every theme. */
export function weightsForTheme(model: WfcModel, theme: WfcThemeId): number[] {
  const table = THEME_WEIGHTS[theme];
  return model.symbols.map((symbol) => table[symbol] ?? 1);
}
