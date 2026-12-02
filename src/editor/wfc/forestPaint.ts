import { planForestFringeDetailed, planForestRoles, type ForestRole } from "@/editor/wfc/forestPlan";
import { beodeulGroundModel } from "@/editor/wfc/model";
import type { WfcDensity } from "@/editor/wfc/props";
import { setLayerTileAt } from "@/project/mapLayers";
import { BEODEUL_NATURE, createBeodeulNatureTileset } from "@/project/defaults/beodeulNature";
import { createBeodeulOrganicTileset } from "@/project/defaults/beodeulOrganic";
import { shapeAutotileGroupAround } from "@/project/defaults/autotileEngine";
import { composeTreesInMask, isTreeComposerGroup } from "@/project/defaults/treeComposer";
import { translateTiles } from "@/project/objectStamp";
import { stampBeodeulGenericShadow } from "@/editor/tools/sharedObjectTools";
import { layBeodeulGrassGrain } from "@/editor/tools/beodeulGrassGrain";
import { tilesetLookGround } from "@/assets/tilesetLooks";
import { activeTilesetLook } from "@/project/kitLook";
import { activeToolLockRegion, type ToolLockRegion } from "@/editor/tools/types";
import type { AutotileGroup, GameMap, Project, TilesetDef, TreeComposerDef } from "@/project/types";


/**
 * Grass, a leafy canopy autotile (no shadow-floor skirt), then a few whole trees
 * and fringe props. The shade row under the canopy is not drawn.
 */
export function paintForestRegion(project: Project, map: GameMap, tileset: TilesetDef, input: {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
  readonly seed: number;
  readonly density: WfcDensity;
  readonly pond?: boolean;
  readonly canReshape?: (x: number, y: number) => boolean;
}): { readonly props: number; readonly canopy: number } {
  const composer = (tileset.autotileGroups ?? []).find(isTreeComposerGroup);
  if (composer?.composer) return paintComposerForest(map, composer, input);
  const roles = planForestRoles(input.width, input.height, input.seed, input.density, input.pond === true);
  const grass = symbolTile("grass");
  const sand = symbolTile("auto:beodeul_sand_autotile");
  // 숲 연못은 벽돌 운하(beodeul_canal_lake_47)나 석조 연못이 아니라 47타일 자연 잔디/모래 호숫가(beodeul_lakeshore_grass / sand)를 사용한다.
  const preferredLakeId = tileset.look?.surface === "coast" ? "beodeul_lakeshore_sand" : "beodeul_lakeshore_grass";
  const naturalPondGroup = (tileset.autotileGroups ?? []).find((g) => g.id === preferredLakeId)
    ?? (tileset.autotileGroups ?? []).find((g) => g.id === "beodeul_lakeshore_grass" || g.id === "beodeul_water_jade_pond");
  const pondBody = naturalPondGroup
    ? (naturalPondGroup.variantMap["255"] ?? naturalPondGroup.variantMap["15"] ?? naturalPondGroup.memberTileIds[0] ?? symbolTile("auto:beodeul_canal_lake_47"))
    : symbolTile("auto:beodeul_canal_lake_47");
  if (!map.upperTiles || map.upperTiles.length !== map.width * map.height) {
    map.upperTiles = new Array<number>(map.width * map.height).fill(-1);
  }
  for (let y = 0; y < input.height; y += 1) {
    for (let x = 0; x < input.width; x += 1) {
      const index = (input.y + y) * map.width + (input.x + x);
      const role = roles[y * input.width + x] ?? "canopy";
      map.lowerTiles[index] = role === "path" ? sand : (role === "water" || role === "shore") ? pondBody : grass;
      setLayerTileAt(map, 2, index, -1);
      setLayerTileAt(map, 3, index, -1);
      setLayerTileAt(map, 4, index, -1);
    }
  }
  const sandGroup = (tileset.autotileGroups ?? []).find((group) => group.memberTileIds.includes(sand));
  if (sandGroup) {
    shapeAutotileGroupAround(map, sandGroup, halo(input, map.width, map.height), (x, y) => {
      if (input.canReshape && !input.canReshape(x, y)) return false;
      const lx = x - input.x;
      const ly = y - input.y;
      return lx >= 0 && ly >= 0 && lx < input.width && ly < input.height && roles[ly * input.width + lx] === "path";
    });
  }
  const waterGroups = naturalPondGroup
    ? [naturalPondGroup]
    : (tileset.autotileGroups ?? []).filter((group) => group.memberTileIds.includes(pondBody));
  for (const wg of waterGroups) {
    shapeAutotileGroupAround(map, wg, halo(input, map.width, map.height), (x, y) => {
      if (input.canReshape && !input.canReshape(x, y)) return false;
      const lx = x - input.x;
      const ly = y - input.y;
      if (lx < 0 || ly < 0 || lx >= input.width || ly >= input.height) return false;
      const role = roles[ly * input.width + lx];
      return role === "water" || role === "shore";
    });
  }
  const canopy = writeCanopy(project, map, tileset, input, roles);
  const fringePlan = planForestFringeDetailed(roles, input.width, input.height, input.seed, input.density);
  const fringe = fringePlan.cells;
  const keeps = scatterKeepsakes(roles, input.width, input.height, input.seed, organicTiles(project, tileset), fringe);
  const reserved = new Uint8Array(map.width * map.height);
  for (const cell of [...fringe, ...keeps]) {
    const index = (input.y + cell.y) * map.width + (input.x + cell.x);
    if (reserved[index]) continue;
    reserved[index] = 1;
    setLayerTileAt(map, 4, index, cell.tile);
  }
  const activeLock = activeToolLockRegion(project);
  const shadowLock: ToolLockRegion = activeLock && activeLock.mapId === map.id
    ? activeLock
    : { mapId: map.id, x: input.x, y: input.y, width: input.width, height: input.height };
  // 숲 가장자리 개별 나무·덤불(정확한 개별 발자국)에 2층 솔리드 접지 그림자를 얹는다.
  // 수관 2층 타일과 겹치거나 빈 풀에 둥둥 뜨지 않게, 밑동이 열린 땅(비-수관)에 서 있는 개별 나무·덤불만 찍는다.
  for (const item of fringePlan.items) {
    if (item.kind === "flower" || item.kind === "fence") continue;
    const fx = Math.max(0, Math.min(input.width - 1, item.x + Math.floor(item.w / 2)));
    const fy = Math.max(0, Math.min(input.height - 1, item.y + item.h - 1));
    if (roles[fy * input.width + fx] === "canopy") continue;
    const kind = item.kind === "tree" ? "tree" : item.kind === "bush" ? "bush" : "prop";
    stampBeodeulGenericShadow(project, map, input.x + item.x, input.y + item.y, item.w, item.h, kind, shadowLock);
  }
  if (tileset.look?.grain) {
    const ground = tilesetLookGround(tileset.id, activeTilesetLook(tileset));
    layBeodeulGrassGrain(project, map, tileset.look.grain, {
      seed: input.seed,
      ...(ground ? { ground } : {}),
      area: { x: input.x, y: input.y, w: input.width, h: input.height },
    });
  }
  return { props: fringe.length + keeps.length, canopy };
}

function paintComposerForest(map: GameMap, group: AutotileGroup, input: {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
  readonly seed: number;
  readonly density: WfcDensity;
  readonly pond?: boolean;
  readonly canReshape?: (x: number, y: number) => boolean;
}): { readonly props: number; readonly canopy: number } {
  const roles = planForestRoles(input.width, input.height, input.seed, input.density, false);
  const grass = group.composer?.ground?.apronBases?.[0] ?? 0;
  const floor = group.variantMap["255"] ?? group.variantMap["15"] ?? group.memberTileIds[0] ?? grass;
  if (!map.upperTiles || map.upperTiles.length !== map.width * map.height) {
    map.upperTiles = new Array<number>(map.width * map.height).fill(-1);
  }
  const roleAt = (x: number, y: number): ForestRole | undefined => {
    const lx = x - input.x;
    const ly = y - input.y;
    if (lx < 0 || ly < 0 || lx >= input.width || ly >= input.height) return undefined;
    return roles[ly * input.width + lx];
  };
  for (let y = 0; y < input.height; y += 1) {
    for (let x = 0; x < input.width; x += 1) {
      const index = (input.y + y) * map.width + (input.x + x);
      map.lowerTiles[index] = roles[y * input.width + x] === "canopy" ? floor : grass;
      setLayerTileAt(map, 2, index, -1);
      setLayerTileAt(map, 3, index, -1);
      setLayerTileAt(map, 4, index, -1);
    }
  }
  shapeAutotileGroupAround(map, group, halo(input, map.width, map.height), input.canReshape);
  const composer = group.composer;
  if (composer) {
    composeTreesInMask(
      map,
      closedCanopyComposer(composer),
      (x, y) => roleAt(x, y) === "canopy",
      (x, y) => {
        const role = roleAt(x, y);
        return role === "canopy" || role === "grass";
      },
      input.seed,
    );
  }
  return { props: composer?.sprites.length ?? 0, canopy: roles.filter((role) => role === "canopy").length };
}

const natureCache = new WeakMap<TilesetDef, Map<number, number>>();
const organicCache = new WeakMap<TilesetDef, Map<number, number>>();
const KEEPSAKES = [11, 12, 47, 48];

/** True when the forest canopy and keepsake grafts are already resolved for this exact tileset object. */
export function forestTilesReady(tileset: TilesetDef): boolean {
  return natureCache.has(tileset) && organicCache.has(tileset);
}

/**
 * Grafts the canopy and keepsake pictures into a tileset. Call it on a project-update draft:
 * the grafts must land in a new tileset object, or the scene never learns that it has to load
 * their source sheet and the canopy draws as empty cells.
 */
export function prepareForestTiles(project: Project, tileset: TilesetDef): void {
  natureTiles(project, tileset);
  organicTiles(project, tileset);
}

function writeCanopy(project: Project, map: GameMap, tileset: TilesetDef, input: { x: number; y: number; width: number; height: number; seed: number }, roles: readonly ForestRole[]): number {
  const translated = natureTiles(project, tileset);
  const phases = BEODEUL_NATURE.forestCanopy.leaf;
  const period = BEODEUL_NATURE.forestPeriod.leaf;
  const shiftX = input.seed % period;
  const shiftY = (input.seed >>> 4) % period;
  let written = 0;
  const forestAt = (x: number, y: number) => x >= 0 && y >= 0 && x < input.width && y < input.height && roles[y * input.width + x] === "canopy";
  for (let y = 0; y < input.height; y += 1) {
    for (let x = 0; x < input.width; x += 1) {
      if (!forestAt(x, y)) continue;
      const phase = phases[((x + shiftX) % period) + period * ((y + shiftY) % period)];
      const tile = phase?.[canopyMask(x, y, forestAt)] ?? -1;
      const grafted = tile >= 0 ? translated.get(tile) : undefined;
      if (grafted === undefined || grafted < 0) continue;
      const index = (input.y + y) * map.width + (input.x + x);
      setLayerTileAt(map, forestAt(x, y + 1) ? 3 : 2, index, grafted);
      written += 1;
    }
  }
  return written;
}

function canopyMask(x: number, y: number, forestAt: (x: number, y: number) => boolean): number {
  let mask = 0;
  let bit = 0;
  for (let dy = -1; dy <= 1; dy += 1) {
    for (let dx = -1; dx <= 1; dx += 1) {
      if (dx === 0 && dy === 0) continue;
      if (forestAt(x + dx, y + dy)) mask |= 1 << bit;
      bit += 1;
    }
  }
  return mask;
}

function natureTiles(project: Project, tileset: TilesetDef): Map<number, number> {
  const cached = natureCache.get(tileset);
  if (cached) return cached;
  const ids: number[] = [];
  const seen = new Set<number>();
  for (const phase of BEODEUL_NATURE.forestCanopy.leaf) {
    for (const tile of phase) {
      if (tile >= 0 && !seen.has(tile)) {
        seen.add(tile);
        ids.push(tile);
      }
    }
  }
  const translated = translateTiles(createBeodeulNatureTileset(), tileset, ids).map;
  for (const slot of translated.values()) {
    if (slot < 0) continue;
    tileset.priority[slot] = "upper";
    tileset.passability[slot] = { up: false, down: false, left: false, right: false };
  }
  natureCache.set(tileset, translated);
  void project;
  return translated;
}

function organicTiles(project: Project, tileset: TilesetDef): number[] {
  const cached = organicCache.get(tileset);
  if (cached) return KEEPSAKES.map((tile) => cached.get(tile) ?? -1);
  const translated = translateTiles(createBeodeulOrganicTileset(), tileset, KEEPSAKES).map;
  organicCache.set(tileset, translated);
  void project;
  return KEEPSAKES.map((tile) => translated.get(tile) ?? -1);
}

/**
 * The baked jp composer plants on a fixed row/col lattice (row 2, col 3), which
 * reads as an orchard. A closed-canopy attempt uses a tighter column step, the
 * composer's own row offset, a higher random skip, and a bias toward the wide crowns.
 */
function closedCanopyComposer(composer: TreeComposerDef): TreeComposerDef {
  return {
    ...composer,
    rowStep: 2,
    colStep: 2,
    skip: 0.16,
    shapeOrder: ["T4", "T3", "T2"],
    shapeOdds: [0.58, 0.92],
  };
}

function scatterKeepsakes(
  roles: readonly ForestRole[],
  width: number,
  height: number,
  seed: number,
  tiles: readonly number[],
  avoid: readonly { x: number; y: number }[] = [],
): { x: number; y: number; tile: number }[] {
  const usable = tiles.filter((tile) => tile >= 0);
  if (usable.length === 0) return [];
  const spots: { x: number; y: number; glade: boolean }[] = [];
  for (let y = 2; y < height - 2; y += 1) {
    for (let x = 2; x < width - 2; x += 1) {
      const role = roles[y * width + x];
      if (role === "clearing") spots.push({ x, y, glade: true });
      else if (role === "grass") {
        let beside = false;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
          if (roles[(y + dy) * width + (x + dx)] === "canopy") beside = true;
        }
        if (beside) spots.push({ x, y, glade: false });
      }
    }
  }
  let n = (seed ^ 0x27d4eb2d) >>> 0;
  const rnd = () => {
    n = (Math.imul(n, 1664525) + 1013904223) >>> 0;
    return n / 4294967296;
  };
  for (let index = spots.length - 1; index > 0; index -= 1) {
    const swap = Math.floor(rnd() * (index + 1));
    const next = spots[swap];
    spots[swap] = spots[index] as { x: number; y: number; glade: boolean };
    spots[index] = next as { x: number; y: number; glade: boolean };
  }
  const placed: { x: number; y: number }[] = avoid.filter((cell) => {
    const role = roles[cell.y * width + cell.x];
    return role === "clearing" || role === "grass";
  });
  const writes: { x: number; y: number; tile: number }[] = [];
  for (const spot of spots) {
    if (rnd() > (spot.glade ? 0.55 : 0.08)) continue;
    if (crowdedProps(placed, spot.x, spot.y)) continue;
    const tile = usable[Math.floor(rnd() * usable.length)];
    if (tile === undefined) continue;
    placed.push(spot);
    writes.push({ x: spot.x, y: spot.y, tile });
  }
  return writes;
}

function crowdedProps(existing: readonly { x: number; y: number }[], x: number, y: number): boolean {
  for (const cell of existing) {
    const dx = Math.abs(cell.x - x);
    const dy = Math.abs(cell.y - y);
    if (Math.max(dx, dy) <= 2) return true;
    if (dy === 0 && dx <= 4) return true;
    if (dx === 0 && dy <= 3) return true;
  }
  return false;
}

function symbolTile(symbol: string): number {
  const model = beodeulGroundModel();
  const index = model.symbols.indexOf(symbol);
  return index >= 0 ? model.tiles[index] ?? 737 : 737;
}

function halo(input: { x: number; y: number; width: number; height: number }, mapWidth: number, mapHeight: number): { x: number; y: number }[] {
  const points: { x: number; y: number }[] = [];
  for (let y = input.y - 1; y <= input.y + input.height; y += 1) {
    for (let x = input.x - 1; x <= input.x + input.width; x += 1) {
      if (x < 0 || y < 0 || x >= mapWidth || y >= mapHeight) continue;
      points.push({ x, y });
    }
  }
  return points;
}
