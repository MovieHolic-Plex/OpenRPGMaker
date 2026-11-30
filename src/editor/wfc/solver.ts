import { mulberry32 } from "@/editor/wfc/rng";
import type { WfcSolveRequest, WfcSolveResult } from "@/editor/wfc/types";

const DX = [0, 1, 0, -1];
const DY = [-1, 0, 1, 0];

type Strip = { readonly y: number; readonly height: number };

/**
 * Simple tiled collapse.
 * Lowest entropy, weighted pick, AC-3 propagate, then ban-and-backtrack.
 * A strip that contradicts restarts from a seed derived from the original.
 * Tall regions are solved in overlapping horizontal strips so a contradiction stays local.
 */
export function solveWfc(request: WfcSolveRequest): WfcSolveResult {
  const started = now();
  const width = request.width;
  const height = request.height;
  const n = request.weights.length;
  if (width < 1 || height < 1 || n < 1 || n > 31 || request.initial.length !== width * height) {
    return fail(started, 0, 0, 0);
  }
  const strips = planStrips(height, request.chunkRows, request.overlap);
  const grid = new Int16Array(width * height).fill(-1);
  let restarts = 0;
  let backtracks = 0;
  for (let index = 0; index < strips.length; index += 1) {
    const strip = strips[index];
    if (!strip) return fail(started, restarts, backtracks, strips.length);
    const local = solveStrip(request, grid, strip, index);
    restarts += local.restarts;
    backtracks += local.backtracks;
    if (!local.ok) return { ok: false, reason: "contradiction", restarts, backtracks, chunks: strips.length, ms: now() - started };
    for (let y = 0; y < strip.height; y += 1) {
      for (let x = 0; x < width; x += 1) grid[(strip.y + y) * width + x] = local.grid[y * width + x] ?? -1;
    }
  }
  return { ok: true, grid: Array.from(grid), restarts, backtracks, chunks: strips.length, ms: now() - started };
}

export type WfcStripStep = {
  readonly ok: boolean;
  readonly restarts: number;
  readonly backtracks: number;
  readonly done: boolean;
};

/** One strip at a time so the worker can yield between them. Stats are for that strip only. */
export function solveWfcStrips(request: WfcSolveRequest): { readonly count: number; readonly run: (index: number, grid: Int16Array) => WfcStripStep } {
  const strips = planStrips(request.height, request.chunkRows, request.overlap);
  return {
    count: strips.length,
    run: (index, grid) => {
      const strip = strips[index];
      if (!strip) return { ok: false, restarts: 0, backtracks: 0, done: true };
      const local = solveStrip(request, grid, strip, index);
      if (!local.ok) return { ok: false, restarts: local.restarts, backtracks: local.backtracks, done: true };
      for (let y = 0; y < strip.height; y += 1) {
        for (let x = 0; x < request.width; x += 1) grid[(strip.y + y) * request.width + x] = local.grid[y * request.width + x] ?? -1;
      }
      return { ok: true, restarts: local.restarts, backtracks: local.backtracks, done: index >= strips.length - 1 };
    },
  };
}

function planStrips(height: number, chunkRows: number, overlap: number): Strip[] {
  const rows = Math.max(2, chunkRows);
  const lap = Math.max(0, Math.min(overlap, rows - 1));
  if (height <= rows) return [{ y: 0, height }];
  const strips: Strip[] = [];
  let y = 0;
  while (y < height) {
    const h = Math.min(rows, height - y);
    strips.push({ y, height: h });
    if (y + h >= height) break;
    y += h - lap;
  }
  return strips;
}

function solveStrip(
  request: WfcSolveRequest,
  committed: Int16Array,
  strip: Strip,
  stripIndex: number,
): { ok: true; grid: Int16Array; restarts: number; backtracks: number } | { ok: false; restarts: number; backtracks: number } {
  const width = request.width;
  const masks = new Uint32Array(width * strip.height);
  for (let y = 0; y < strip.height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const global = (strip.y + y) * width + x;
      const fixed = committed[global] ?? -1;
      masks[y * width + x] = fixed >= 0 ? (1 << fixed) : (request.initial[global] ?? 0);
    }
  }
  let backtracks = 0;
  for (let attempt = 0; attempt < request.maxRestarts; attempt += 1) {
    const seed = (request.seed + stripIndex * 10007 + attempt * 9973) >>> 0;
    const rng = attempt === 0 && request.rng ? request.rng : mulberry32(seed);
    const solved = collapse(masks, request, rng);
    backtracks += solved.backtracks;
    if (solved.grid) return { ok: true, grid: solved.grid, restarts: attempt, backtracks };
  }
  return { ok: false, restarts: request.maxRestarts, backtracks };
}

function collapse(
  initial: Uint32Array,
  request: WfcSolveRequest,
  rng: () => number,
): { grid: Int16Array | null; backtracks: number } {
  const domains = initial.slice();
  const noise = new Uint16Array(domains.length);
  for (let i = 0; i < noise.length; i += 1) noise[i] = Math.floor(rng() * 1024);
  const queue: number[] = [];
  for (let i = 0; i < domains.length; i += 1) queue.push(i);
  if (!propagate(domains, queue, request)) return { grid: null, backtracks: 0 };

  const stack: { cell: number; choice: number; domains: Uint32Array }[] = [];
  let backtracks = 0;
  const limit = Math.max(48, request.width * Math.max(1, domains.length / request.width) * 8);

  while (true) {
    const cell = pickCell(domains, request.weights, noise);
    if (cell === -2) {
      if (!undo(stack, domains, request)) return { grid: null, backtracks };
      backtracks += 1;
      if (backtracks > limit) return { grid: null, backtracks };
      continue;
    }
    if (cell < 0) {
      const grid = new Int16Array(domains.length);
      for (let i = 0; i < domains.length; i += 1) grid[i] = bitIndex(domains[i] ?? 0);
      return { grid, backtracks };
    }
    let remaining = domains[cell] ?? 0;
    let placed = false;
    while (remaining !== 0) {
      const choice = weightedPick(remaining, domains, cell, request, rng);
      remaining &= ~(1 << choice);
      const snapshot = domains.slice();
      domains[cell] = 1 << choice;
      if (propagate(domains, [cell], request)) {
        stack.push({ cell, choice, domains: snapshot });
        placed = true;
        break;
      }
      domains.set(snapshot);
      backtracks += 1;
      if (backtracks > limit) return { grid: null, backtracks };
    }
    if (placed) continue;
    if (!undo(stack, domains, request)) return { grid: null, backtracks };
    backtracks += 1;
    if (backtracks > limit) return { grid: null, backtracks };
  }
}

function undo(
  stack: { cell: number; choice: number; domains: Uint32Array }[],
  domains: Uint32Array,
  request: WfcSolveRequest,
): boolean {
  while (stack.length > 0) {
    const frame = stack.pop();
    if (!frame) return false;
    domains.set(frame.domains);
    domains[frame.cell] = (domains[frame.cell] ?? 0) & ~(1 << frame.choice);
    if ((domains[frame.cell] ?? 0) === 0) continue;
    if (!propagate(domains, [frame.cell], request)) continue;
    return true;
  }
  return false;
}

function pickCell(domains: Uint32Array, weights: readonly number[], noise: Uint16Array): number {
  let best = -1;
  let bestScore = Number.POSITIVE_INFINITY;
  for (let i = 0; i < domains.length; i += 1) {
    const mask = domains[i] ?? 0;
    const count = bitCount(mask);
    if (count === 0) return -2;
    if (count <= 1) continue;
    const score = entropy(mask, weights) * 1_000_000 + (noise[i] ?? 0);
    if (score < bestScore) {
      bestScore = score;
      best = i;
    }
  }
  return best;
}

function entropy(mask: number, weights: readonly number[]): number {
  let sum = 0;
  let sumLog = 0;
  for (let i = 0; i < weights.length; i += 1) {
    if ((mask & (1 << i)) === 0) continue;
    const weight = weights[i] ?? 0;
    if (weight <= 0) continue;
    sum += weight;
    sumLog += weight * Math.log(weight);
  }
  if (sum <= 0) return Number.POSITIVE_INFINITY;
  return Math.log(sum) - sumLog / sum;
}

function weightedPick(
  mask: number,
  domains: Uint32Array,
  cell: number,
  request: WfcSolveRequest,
  rng: () => number,
): number {
  const width = request.width;
  const x = cell % width;
  const y = Math.floor(cell / width);
  const height = domains.length / width;
  let total = 0;
  const adjusted: number[] = [];
  for (let symbol = 0; symbol < request.weights.length; symbol += 1) {
    if ((mask & (1 << symbol)) === 0) {
      adjusted.push(0);
      continue;
    }
    let weight = request.weights[symbol] ?? 1;
    if (request.neighborBias > 0) {
      let same = 0;
      for (let dir = 0; dir < 4; dir += 1) {
        const nx = x + (DX[dir] ?? 0);
        const ny = y + (DY[dir] ?? 0);
        if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
        const neighbor = domains[ny * width + nx] ?? 0;
        if (bitCount(neighbor) === 1 && neighbor === (1 << symbol)) same += 1;
      }
      weight *= 1 + same * request.neighborBias;
    }
    const rounded = Math.max(1, Math.round(weight));
    adjusted.push(rounded);
    total += rounded;
  }
  let cursor = rng() * total;
  for (let symbol = 0; symbol < adjusted.length; symbol += 1) {
    const weight = adjusted[symbol] ?? 0;
    if (weight <= 0) continue;
    cursor -= weight;
    if (cursor < 0) return symbol;
  }
  return bitIndex(mask);
}

function propagate(domains: Uint32Array, queue: number[], request: WfcSolveRequest): boolean {
  const width = request.width;
  const height = domains.length / width;
  const pending = queue.slice();
  const seen = new Uint8Array(domains.length);
  for (const index of pending) seen[index] = 1;
  while (pending.length > 0) {
    const index = pending.pop();
    if (index === undefined) break;
    seen[index] = 0;
    const mask = domains[index] ?? 0;
    if (mask === 0) return false;
    const x = index % width;
    const y = Math.floor(index / width);
    for (let dir = 0; dir < 4; dir += 1) {
      const nx = x + (DX[dir] ?? 0);
      const ny = y + (DY[dir] ?? 0);
      if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
      const neighbor = ny * width + nx;
      let support = 0;
      let bits = mask;
      while (bits !== 0) {
        const bit = bits & -bits;
        support |= request.allowed[dir]?.[bitIndex(bit)] ?? 0;
        bits ^= bit;
      }
      const next = (domains[neighbor] ?? 0) & support;
      if (next === 0) return false;
      if (next !== domains[neighbor]) {
        domains[neighbor] = next;
        if (seen[neighbor] === 0) {
          seen[neighbor] = 1;
          pending.push(neighbor);
        }
      }
    }
  }
  return true;
}

function bitCount(mask: number): number {
  let count = 0;
  let bits = mask;
  while (bits !== 0) {
    bits &= bits - 1;
    count += 1;
  }
  return count;
}

function bitIndex(bit: number): number {
  return 31 - Math.clz32(bit);
}

function now(): number {
  return typeof performance !== "undefined" ? performance.now() : Date.now();
}

function fail(started: number, restarts: number, backtracks: number, chunks: number): WfcSolveResult {
  return { ok: false, reason: "contradiction", restarts, backtracks, chunks, ms: now() - started };
}
