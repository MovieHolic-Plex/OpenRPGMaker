import { CANAL_SYMBOL, roleSymbols, SHORE_SYMBOL, symbolIndex, weightsForTheme } from "@/editor/wfc/model";
import { planGroundRoles } from "@/editor/wfc/plan";
import type { WfcModel, WfcSolveRequest, WfcThemeId } from "@/editor/wfc/types";

const DX = [0, 1, 0, -1];
const DY = [-1, 0, 1, 0];

export type WfcRegion = { readonly x: number; readonly y: number; readonly width: number; readonly height: number };

/**
 * Domain of each cell.
 * The theme layout picks the role. A canal outside the rectangle may force only the
 * adjacent cell onto a shore, and never the canal symbol itself.
 */
export function buildSolveRequest(input: {
  readonly model: WfcModel;
  readonly mapWidth: number;
  readonly mapHeight: number;
  readonly tiles: readonly number[];
  readonly region: WfcRegion;
  readonly theme: WfcThemeId;
  readonly seed: number;
  readonly pond?: boolean;
  readonly density?: "sparse" | "normal" | "dense";
}): WfcSolveRequest | null {
  const { model, region } = input;
  if (region.width < 1 || region.height < 1) return null;
  const roles = planGroundRoles(input.theme, region.width, region.height, input.seed);
  const pond = input.pond === true ? pondMarks(region.width, region.height) : null;
  const canal = model.symbols.indexOf(CANAL_SYMBOL);
  const shore = model.symbols.indexOf(SHORE_SYMBOL);
  const initial: number[] = [];
  for (let y = 0; y < region.height; y += 1) {
    for (let x = 0; x < region.width; x += 1) {
      const mark = pond?.[y * region.width + x] ?? null;
      const role = roles[y * region.width + x] ?? "grass";
      const nearWater = touchesOutside(input, region.x + x, region.y + y, canal);
      const symbols = mark === "water"
        ? [CANAL_SYMBOL]
        : mark === "shore"
          ? [SHORE_SYMBOL]
          : nearWater && input.theme === "forest"
            ? [SHORE_SYMBOL, "grass"]
            : roleSymbols(input.theme, nearWater ? "bank" : role);
      let mask = bitsFor(model, symbols);
      if (canal >= 0 && mark !== "water") mask &= ~(1 << canal);
      if (shore >= 0 && mark !== "shore" && !(nearWater && input.theme === "forest")) mask &= ~(1 << shore);
      mask = constrain(model, mask, input, region.x + x, region.y + y);
      if (canal >= 0 && mark !== "water") mask &= ~(1 << canal);
      if (mask === 0) return null;
      initial.push(mask);
    }
  }
  return {
    width: region.width,
    height: region.height,
    weights: weightsForTheme(model, input.theme),
    allowed: model.allowed,
    initial,
    seed: input.seed >>> 0,
    neighborBias: 4,
    chunkRows: 16,
    overlap: 2,
    maxRestarts: 6,
    symbols: model.symbols,
    theme: input.theme,
    density: input.density ?? (input.theme === "forest" ? "dense" : "normal"),
  };
}

function pondMarks(width: number, height: number): ("water" | "shore" | null)[] {
  const marks = new Array<"water" | "shore" | null>(width * height).fill(null);
  const cx = Math.floor(width / 2);
  const cy = Math.floor(height / 2);
  for (let y = cy - 2; y <= cy + 2; y += 1) {
    for (let x = cx - 3; x <= cx + 3; x += 1) {
      if (x < 1 || y < 1 || x >= width - 1 || y >= height - 1) continue;
      const dx = Math.abs(x - cx);
      const dy = Math.abs(y - cy);
      marks[y * width + x] = dx <= 1 && dy <= 0 ? "water" : dx <= 2 && dy <= 1 ? "shore" : null;
    }
  }
  return marks;
}

function bitsFor(model: WfcModel, symbols: readonly string[]): number {
  let mask = 0;
  for (const symbol of symbols) {
    const index = model.symbols.indexOf(symbol);
    if (index >= 0) mask |= 1 << index;
  }
  return mask;
}

function touchesOutside(
  input: { readonly mapWidth: number; readonly mapHeight: number; readonly tiles: readonly number[]; readonly region: WfcRegion; readonly model: WfcModel },
  x: number,
  y: number,
  canal: number,
): boolean {
  if (canal < 0) return false;
  for (let dir = 0; dir < 4; dir += 1) {
    const nx = x + (DX[dir] ?? 0);
    const ny = y + (DY[dir] ?? 0);
    if (inside(input.region, nx, ny)) continue;
    if (nx < 0 || ny < 0 || nx >= input.mapWidth || ny >= input.mapHeight) continue;
    if (symbolIndex(input.model, input.tiles[ny * input.mapWidth + nx] ?? -1) === canal) return true;
  }
  return false;
}

function constrain(
  model: WfcModel,
  mask: number,
  input: { readonly mapWidth: number; readonly mapHeight: number; readonly tiles: readonly number[]; readonly region: WfcRegion },
  x: number,
  y: number,
): number {
  let next = mask;
  for (let dir = 0; dir < 4; dir += 1) {
    const nx = x + (DX[dir] ?? 0);
    const ny = y + (DY[dir] ?? 0);
    if (inside(input.region, nx, ny)) continue;
    if (nx < 0 || ny < 0 || nx >= input.mapWidth || ny >= input.mapHeight) continue;
    const outside = symbolIndex(model, input.tiles[ny * input.mapWidth + nx] ?? -1);
    if (outside === null) continue;
    next &= symbolsBeside(model, dir, outside);
  }
  if (next !== 0) return next;
  const grass = model.symbols.indexOf("grass");
  if (grass < 0) return 0;
  let fallback = 1 << grass;
  for (let dir = 0; dir < 4; dir += 1) {
    const nx = x + (DX[dir] ?? 0);
    const ny = y + (DY[dir] ?? 0);
    if (inside(input.region, nx, ny)) continue;
    if (nx < 0 || ny < 0 || nx >= input.mapWidth || ny >= input.mapHeight) continue;
    const outside = symbolIndex(model, input.tiles[ny * input.mapWidth + nx] ?? -1);
    if (outside === null) continue;
    fallback &= symbolsBeside(model, dir, outside);
  }
  return fallback;
}

function symbolsBeside(model: WfcModel, dir: number, neighbor: number): number {
  let keep = 0;
  const row = model.allowed[dir] ?? [];
  for (let symbol = 0; symbol < model.symbols.length; symbol += 1) {
    if ((row[symbol] ?? 0) & (1 << neighbor)) keep |= 1 << symbol;
  }
  return keep;
}

function inside(region: WfcRegion, x: number, y: number): boolean {
  return x >= region.x && y >= region.y && x < region.x + region.width && y < region.y + region.height;
}
