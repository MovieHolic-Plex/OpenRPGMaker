import { shapeAllAutotileGroupsAround } from "@/project/defaults/autotileEngine";
import type { AutotileGroup, GameMap } from "@/project/types";
import { beodeulGroundModel } from "@/editor/wfc/model";
import { placeThemeProps } from "@/editor/wfc/props";
import { buildSolveRequest } from "@/editor/wfc/problem";
import { solveWfc } from "@/editor/wfc/solver";
import type { WfcThemeId } from "@/editor/wfc/types";
import type { WfcDensity } from "@/editor/wfc/props";

/** Synchronous region fill used by the assistant tool. The editor button path uses the worker. */
export function paintWfcRegion(map: GameMap, groups: readonly AutotileGroup[], input: {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
  readonly theme: WfcThemeId;
  readonly seed: number;
  readonly pond?: boolean;
  readonly density?: WfcDensity;
}): { readonly props: number } | null {
  const model = beodeulGroundModel();
  const request = buildSolveRequest({
    model,
    mapWidth: map.width,
    mapHeight: map.height,
    tiles: map.lowerTiles,
    region: { x: input.x, y: input.y, width: input.width, height: input.height },
    theme: input.theme,
    seed: input.seed,
    pond: input.pond,
    density: input.density,
  });
  if (!request) return null;
  const solved = solveWfc(request);
  if (!solved.ok) return null;
  const upper = map.upperTiles && map.upperTiles.length === map.width * map.height
    ? map.upperTiles
    : new Array<number>(map.width * map.height).fill(-1);
  map.upperTiles = upper;
  for (let y = 0; y < input.height; y += 1) {
    for (let x = 0; x < input.width; x += 1) {
      const symbol = solved.grid[y * input.width + x] ?? 0;
      map.lowerTiles[(input.y + y) * map.width + (input.x + x)] = model.tiles[symbol] ?? model.tiles[0] ?? 0;
    }
  }
  shapeAllAutotileGroupsAround(map, groups, halo(input, map.width, map.height));
  for (let y = 0; y < input.height; y += 1) {
    for (let x = 0; x < input.width; x += 1) upper[(input.y + y) * map.width + (input.x + x)] = -1;
  }
  const names = request.symbols ?? [];
  const ground = solved.grid.map((index) => names[index] ?? "grass");
  const props = placeThemeProps({
    theme: input.theme,
    width: input.width,
    height: input.height,
    ground,
    seed: input.seed,
    density: request.density,
  });
  for (const cell of props) upper[(input.y + cell.y) * map.width + (input.x + cell.x)] = cell.tile;
  return { props: props.length };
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
