import { WFC_DIR, type WfcModel } from "@/editor/wfc/types";

export type TileGrid = {
  readonly width: number;
  readonly height: number;
  readonly tiles: readonly number[];
};

const DIRS = [
  { id: WFC_DIR.E, dx: 1, dy: 0, opposite: WFC_DIR.W },
  { id: WFC_DIR.S, dx: 0, dy: 1, opposite: WFC_DIR.N },
] as const;

/**
 * Simple tiled model: each example edge is an allowed adjacency.
 * Cells the classifier rejects (buildings, unknown grafts) are holes — they do not invent an edge.
 */
export function learnAdjacency(input: {
  readonly maps: readonly TileGrid[];
  readonly classify: (tile: number) => string | null;
  readonly tileFor: (symbol: string) => number;
  readonly autotileGroupId?: (symbol: string) => string | null;
}): WfcModel {
  const counts = new Map<string, number>();
  const pairs: [string, string, number][] = [];
  for (const map of input.maps) {
    const { width, height, tiles } = map;
    const symbols = tiles.map((tile) => input.classify(tile));
    for (let y = 0; y < height; y += 1) {
      for (let x = 0; x < width; x += 1) {
        const index = y * width + x;
        const symbol = symbols[index];
        if (!symbol) continue;
        counts.set(symbol, (counts.get(symbol) ?? 0) + 1);
        for (const dir of DIRS) {
          const nx = x + dir.dx;
          const ny = y + dir.dy;
          if (nx >= width || ny >= height) continue;
          const next = symbols[ny * width + nx];
          if (!next) continue;
          pairs.push([symbol, next, dir.id]);
        }
      }
    }
  }
  const symbols = [...counts.keys()].sort((a, b) => (a === "grass" ? -1 : b === "grass" ? 1 : a < b ? -1 : a > b ? 1 : 0));
  const indexOf = new Map(symbols.map((symbol, index) => [symbol, index]));
  const n = symbols.length;
  const allowed = [empty(n), empty(n), empty(n), empty(n)];
  for (const [from, to, dir] of pairs) {
    const a = indexOf.get(from);
    const b = indexOf.get(to);
    if (a === undefined || b === undefined) continue;
    const opposite = dir === WFC_DIR.E ? WFC_DIR.W : WFC_DIR.N;
    allow(allowed, dir, a, b);
    allow(allowed, opposite, b, a);
  }
  return {
    symbols,
    counts: symbols.map((symbol) => counts.get(symbol) ?? 0),
    tiles: symbols.map((symbol) => input.tileFor(symbol)),
    autotileGroupIds: symbols.map((symbol) => input.autotileGroupId?.(symbol) ?? null),
    allowed,
  };
}

function empty(n: number): number[] {
  return Array.from({ length: n }, () => 0);
}

function allow(allowed: number[][], dir: number, from: number, to: number): void {
  const row = allowed[dir];
  if (!row) return;
  row[from] = (row[from] ?? 0) | (1 << to);
}
