import { mulberry32 } from "@/editor/wfc/rng";
import type { WfcThemeId } from "@/editor/wfc/types";

/** What the theme wants in a cell before border and falloff rules. */
export type GroundRole = "grass" | "path" | "plot" | "yard" | "bank";

/**
 * Target proportions are the layout, not a hope the solver discovers.
 * Forest is grass with a short dirt path. Field is rectangular plots and lanes.
 * Village is a path grid around open yards. Seed only shifts the phase and the path.
 */
export function planGroundRoles(theme: WfcThemeId, width: number, height: number, seed: number): GroundRole[] {
  const roles = new Array<GroundRole>(width * height).fill("grass");
  if (theme === "forest") fillForestPath(roles, width, height, seed);
  else if (theme === "field") fillFieldPlots(roles, width, height, seed);
  else fillVillageYards(roles, width, height, seed);
  return roles;
}

function fillForestPath(roles: GroundRole[], width: number, height: number, seed: number): void {
  const rng = mulberry32(seed);
  const budget = Math.max(2, Math.round(width * height * 0.12));
  let x = 1 + Math.floor(rng() * Math.max(1, width - 2));
  let y = 1 + Math.floor(rng() * Math.max(1, height - 2));
  const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  for (let step = 0; step < budget; step += 1) {
    roles[y * width + x] = "path";
    const dir = dirs[Math.floor(rng() * dirs.length)] ?? [1, 0];
    const nx = Math.min(width - 2, Math.max(1, x + (dir[0] ?? 0)));
    const ny = Math.min(height - 2, Math.max(1, y + (dir[1] ?? 0)));
    x = nx;
    y = ny;
  }
}

function fillFieldPlots(roles: GroundRole[], width: number, height: number, seed: number): void {
  const shiftX = seed % 5;
  const shiftY = (seed >>> 3) % 4;
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      if (x === 0 || y === 0 || x === width - 1 || y === height - 1) continue;
      const lane = (x + shiftX) % 6 === 0 || (y + shiftY) % 5 === 0;
      roles[y * width + x] = lane ? "path" : "plot";
    }
  }
}

function fillVillageYards(roles: GroundRole[], width: number, height: number, seed: number): void {
  const shift = seed % 5;
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const path = (x + shift) % 7 === 0 || (y + shift) % 6 === 0;
      roles[y * width + x] = path ? "path" : "yard";
    }
  }
}

/** 1 when an outside tile is water. Interior cells stay far, so water cannot walk inward. */
export const WATER_FALLOFF = 1;

export function waterFalloff(input: {
  readonly width: number;
  readonly height: number;
  readonly touchesOutsideWater: readonly boolean[];
}): number[] {
  return input.touchesOutsideWater.map((touch) => (touch ? WATER_FALLOFF : 99));
}
