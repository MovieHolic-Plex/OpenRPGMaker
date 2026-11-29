import { describe, expect, it } from "vitest";
import { learnAdjacency } from "@/editor/wfc/learn";
import { beodeulGroundModel, CANAL_SYMBOL, SHORE_SYMBOL, themeBitmask } from "@/editor/wfc/model";
import { planGroundRoles } from "@/editor/wfc/plan";
import { canopyRatio, forestCanopyShare, forestDensityField, pathCellsToKeep, planForestFringe, planForestRoles } from "@/editor/wfc/forestPlan";
import { interpretRegionPrompt } from "@/editor/wfc/interpret";
import { placeThemeProps } from "@/editor/wfc/props";
import { buildSolveRequest } from "@/editor/wfc/problem";
import { solveWfc } from "@/editor/wfc/solver";
import { WFC_DIR, type WfcModel, type WfcSolveRequest } from "@/editor/wfc/types";

function model(symbols: string[], weights: number[], edges: readonly [string, string][]): { model: WfcModel; request: (seed: number, width: number, height: number, fixed?: (x: number, y: number) => number | null) => WfcSolveRequest } {
  const index = new Map(symbols.map((symbol, at) => [symbol, at]));
  const allowed = [0, 0, 0, 0].map(() => symbols.map(() => 0));
  const allow = (dir: number, from: string, to: string): void => {
    const row = allowed[dir];
    if (!row) return;
    const a = index.get(from) ?? 0;
    const b = index.get(to) ?? 0;
    row[a] = (row[a] ?? 0) | (1 << b);
  };
  for (const [left, right] of edges) {
    allow(WFC_DIR.E, left, right);
    allow(WFC_DIR.W, right, left);
    allow(WFC_DIR.S, left, right);
    allow(WFC_DIR.N, right, left);
  }
  const learned: WfcModel = {
    symbols,
    counts: weights,
    tiles: symbols.map((_, at) => at),
    autotileGroupIds: symbols.map(() => null),
    allowed,
  };
  return {
    model: learned,
    request: (seed, width, height, fixed) => {
      const initial: number[] = [];
      for (let y = 0; y < height; y += 1) {
        for (let x = 0; x < width; x += 1) {
          const pinned = fixed?.(x, y);
          initial.push(pinned === undefined || pinned === null ? (1 << symbols.length) - 1 : (1 << pinned));
        }
      }
      return {
        width,
        height,
        weights,
        allowed,
        initial,
        seed,
        neighborBias: 0,
        chunkRows: 16,
        overlap: 2,
        maxRestarts: 4,
      };
    },
  };
}

function violates(grid: readonly number[], width: number, allowedEast: readonly number[]): boolean {
  const height = grid.length / width;
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const symbol = grid[y * width + x] ?? 0;
      if (x + 1 < width) {
        const east = grid[y * width + x + 1] ?? 0;
        if (((allowedEast[symbol] ?? 0) & (1 << east)) === 0) return true;
      }
    }
  }
  return false;
}

describe("wfc solver", () => {
  it("repeats the same grid for the same seed and a different grid for another seed", () => {
    const built = model(["a", "b", "c"], [3, 2, 2], [
      ["a", "a"], ["a", "b"], ["a", "c"], ["b", "b"], ["b", "c"], ["c", "c"], ["b", "a"], ["c", "a"], ["c", "b"],
    ]);
    const first = solveWfc(built.request(11, 8, 6));
    const again = solveWfc(built.request(11, 8, 6));
    const other = solveWfc(built.request(29, 8, 6));
    expect(first.ok && again.ok && other.ok).toBe(true);
    if (!first.ok || !again.ok || !other.ok) return;
    expect(again.grid).toEqual(first.grid);
    expect(other.grid).not.toEqual(first.grid);
    expect(violates(first.grid, 8, built.model.allowed[WFC_DIR.E] ?? [])).toBe(false);
  });

  it("keeps a fixed border symbol and only places symbols allowed beside it", () => {
    const built = model(["grass", "water"], [4, 2], [
      ["grass", "grass"], ["grass", "water"], ["water", "water"],
    ]);
    const solved = solveWfc(built.request(4, 6, 4, (x) => (x === 0 ? 1 : null)));
    expect(solved.ok).toBe(true);
    if (!solved.ok) return;
    for (let y = 0; y < 4; y += 1) expect(solved.grid[y * 6]).toBe(1);
    expect(violates(solved.grid, 6, built.model.allowed[WFC_DIR.E] ?? [])).toBe(false);
  });

  it("reports contradiction when a cell is given an empty domain", () => {
    const built = model(["a"], [1], [["a", "a"]]);
    const solved = solveWfc({ ...built.request(1, 2, 2), initial: [0, 1, 1, 1], maxRestarts: 2 });
    expect(solved.ok).toBe(false);
    if (solved.ok) return;
    expect(solved.reason).toBe("contradiction");
    expect(solved.restarts).toBeGreaterThan(0);
  });

  it("does not place a forbidden neighbor when continuation bias is on", () => {
    const built = model(["a", "b"], [1, 1], [["a", "a"], ["b", "b"]]);
    const solved = solveWfc({ ...built.request(5, 7, 5), neighborBias: 8 });
    expect(solved.ok).toBe(true);
    if (!solved.ok) return;
    expect(violates(solved.grid, 7, built.model.allowed[WFC_DIR.E] ?? [])).toBe(false);
    const height = solved.grid.length / 7;
    for (let y = 0; y < height; y += 1) {
      for (let x = 0; x < 6; x += 1) {
        expect(solved.grid[y * 7 + x]).toBe(solved.grid[y * 7 + x + 1]);
      }
    }
  });

  it("splits a tall region into more than one chunk and still honors the seed", () => {
    const built = model(["a", "b"], [1, 1], [["a", "a"], ["a", "b"], ["b", "b"], ["b", "a"]]);
    const solved = solveWfc({ ...built.request(8, 4, 20), chunkRows: 8, overlap: 2 });
    const again = solveWfc({ ...built.request(8, 4, 20), chunkRows: 8, overlap: 2 });
    expect(solved.ok && again.ok).toBe(true);
    if (!solved.ok || !again.ok) return;
    expect(solved.chunks).toBeGreaterThan(1);
    expect(again.grid).toEqual(solved.grid);
    expect(violates(solved.grid, 4, built.model.allowed[WFC_DIR.E] ?? [])).toBe(false);
  });
});

describe("wfc learn", () => {
  it("records only observed adjacencies and their frequencies", () => {
    const learned = learnAdjacency({
      maps: [{ width: 3, height: 1, tiles: [1, 1, 2] }],
      classify: (tile) => (tile === 1 ? "grass" : "water"),
      tileFor: (symbol) => (symbol === "grass" ? 1 : 2),
    });
    expect(learned.symbols).toEqual(["grass", "water"]);
    expect(learned.counts).toEqual([2, 1]);
    const grass = 0;
    const water = 1;
    const east = learned.allowed[WFC_DIR.E] ?? [];
    expect((east[grass] ?? 0) & (1 << grass)).not.toBe(0);
    expect((east[grass] ?? 0) & (1 << water)).not.toBe(0);
    expect((east[water] ?? 0) & (1 << grass)).toBe(0);
  });

  it("learns grass beside canal water from the bundled village maps", () => {
    const learned = beodeulGroundModel();
    const grass = learned.symbols.indexOf("grass");
    const water = learned.symbols.indexOf("auto:beodeul_canal_lake_47");
    expect(grass).toBeGreaterThanOrEqual(0);
    expect(water).toBeGreaterThanOrEqual(0);
    const east = learned.allowed[WFC_DIR.E] ?? [];
    const touches = ((east[grass] ?? 0) & (1 << water)) !== 0 || ((east[water] ?? 0) & (1 << grass)) !== 0;
    expect(touches).toBe(true);
    expect(learned.counts[grass] ?? 0).toBeGreaterThan(learned.counts[water] ?? 0);
  });
});

describe("wfc region border", () => {
  it("refuses a water edge symbol that the theme has never seen beside water", () => {
    const learned = beodeulGroundModel();
    const water = learned.symbols.indexOf("auto:beodeul_canal_lake_47");
    const waterTile = learned.tiles[water] ?? 0;
    const width = 8;
    const height = 6;
    const tiles = new Array<number>(width * height).fill(737);
    for (let y = 0; y < height; y += 1) tiles[y * width] = waterTile;
    const request = buildSolveRequest({
      model: learned,
      mapWidth: width,
      mapHeight: height,
      tiles,
      region: { x: 1, y: 0, width: 4, height: 4 },
      theme: "field",
      seed: 3,
    });
    expect(request).not.toBeNull();
    if (!request) return;
    const field = themeBitmask(learned, "field");
    const solved = solveWfc({ ...request, neighborBias: 0 });
    expect(solved.ok).toBe(true);
    if (!solved.ok) return;
    const east = learned.allowed[WFC_DIR.E] ?? [];
    for (let y = 0; y < 4; y += 1) {
      const symbol = solved.grid[y * 4] ?? 0;
      expect((east[water] ?? 0) & (1 << symbol)).not.toBe(0);
      expect(field & (1 << symbol)).not.toBe(0);
      expect(symbol).not.toBe(water);
    }
  });

  it("keeps canal water out of a forest and limits shore to the touching column", () => {
    const learned = beodeulGroundModel();
    const water = learned.symbols.indexOf(CANAL_SYMBOL);
    const shore = learned.symbols.indexOf(SHORE_SYMBOL);
    const waterTile = learned.tiles[water] ?? 0;
    const width = 10;
    const height = 8;
    const tiles = new Array<number>(width * height).fill(737);
    for (let y = 0; y < height; y += 1) tiles[y * width] = waterTile;
    const request = buildSolveRequest({
      model: learned,
      mapWidth: width,
      mapHeight: height,
      tiles,
      region: { x: 1, y: 1, width: 8, height: 6 },
      theme: "forest",
      seed: 5,
    });
    expect(request).not.toBeNull();
    if (!request) return;
    for (let y = 0; y < 6; y += 1) {
      for (let x = 0; x < 8; x += 1) {
        const mask = request.initial[y * 8 + x] ?? 0;
        expect(mask & (1 << water)).toBe(0);
        if (x > 0) expect(mask & (1 << shore)).toBe(0);
      }
    }
    const solved = solveWfc(request);
    expect(solved.ok).toBe(true);
    if (!solved.ok) return;
    const sand = learned.symbols.indexOf("auto:beodeul_sand_autotile");
    const grass = learned.symbols.indexOf("grass");
    const counts = new Map<number, number>();
    for (const symbol of solved.grid) counts.set(symbol, (counts.get(symbol) ?? 0) + 1);
    expect(counts.get(grass) ?? 0).toBeGreaterThan((counts.get(sand) ?? 0) * 3);
    expect(solved.grid.includes(water)).toBe(false);
  });
});

describe("wfc theme layout", () => {
  it("lays field lanes as straight separators between plots", () => {
    const roles = planGroundRoles("field", 13, 11, 2);
    const lane = roles.slice(5 * 13 + 1, 6 * 13 - 1);
    expect(lane.every((role) => role === "path")).toBe(true);
    expect(roles.filter((role) => role === "plot").length).toBeGreaterThan(roles.filter((role) => role === "path").length);
  });

  it("places forest trees on grass without overlapping opaque cells", () => {
    const width = 14;
    const height = 10;
    const ground = new Array<string>(width * height).fill("grass");
    for (let x = 2; x < 12; x += 1) ground[5 * width + x] = "auto:beodeul_sand_autotile";
    const props = placeThemeProps({ theme: "forest", width, height, ground, seed: 9 });
    const seen = new Set<string>();
    expect(props.length).toBeGreaterThan(12);
    for (const cell of props) {
      const key = `${cell.x},${cell.y}`;
      expect(seen.has(key)).toBe(false);
      seen.add(key);
      expect(ground[cell.y * width + cell.x]).toBe("grass");
      expect(cell.x).toBeGreaterThanOrEqual(0);
      expect(cell.y).toBeGreaterThanOrEqual(0);
    }
  });

  it("fills a dense forest with continuous canopy, one path, and no village props", () => {
    expect(forestCanopyShare("sparse")).toBe(0.55);
    expect(forestCanopyShare("normal")).toBe(0.75);
    expect(forestCanopyShare("dense")).toBe(0.9);
    const dense = planForestRoles(14, 12, 4, "dense");
    // A dense wood thins over its outer cells, so the closed canopy is measured in the core.
    const inner = dense.filter((_, index) => {
      const x = index % 14;
      const y = Math.floor(index / 14);
      return Math.min(x, y, 13 - x, 11 - y) >= 3;
    });
    expect(inner.filter((role) => role === "canopy").length / inner.length).toBeGreaterThan(0.65);
    expect(dense.every((role, index) => {
      const x = index % 14;
      const y = Math.floor(index / 14);
      return Math.min(x, y, 13 - x, 11 - y) > 0 || role !== "canopy";
    })).toBe(true);
    const pathCells = dense.flatMap((role, index) => role === "path" ? [index] : []);
    expect(pathCells.length).toBeGreaterThan(0);
    expect(pathCells.some((index) => {
      const x = index % 14;
      const y = Math.floor(index / 14);
      return [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
        const nx = x + (dx ?? 0);
        const ny = y + (dy ?? 0);
        return ny >= 0 && nx >= 0 && nx < 14 && ny < 12 && (dense[ny * 14 + nx] === "grass" || dense[ny * 14 + nx] === "clearing");
      });
    })).toBe(true);
    const xs = pathCells.map((index) => index % 14);
    const ys = pathCells.map((index) => Math.floor(index / 14));
    expect(xs.every((x) => x === xs[0]) || ys.every((y) => y === ys[0])).toBe(false);
    const pathSet = new Set(pathCells);
    const steps: readonly (readonly [number, number])[] = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    let blocks = 0;
    let linked = 0;
    for (const index of pathCells) {
      const x = index % 14;
      const y = Math.floor(index / 14);
      if (steps.some(([dx, dy]) => pathSet.has((y + dy) * 14 + x + dx))) linked += 1;
    }
    for (let y = 0; y < 11; y += 1) {
      for (let x = 0; x < 13; x += 1) {
        const cells = [y * 14 + x, y * 14 + x + 1, (y + 1) * 14 + x, (y + 1) * 14 + x + 1];
        if (cells.every((cell) => pathSet.has(cell))) blocks += 1;
      }
    }
    expect(linked / pathCells.length).toBeGreaterThan(0.8);
    expect(blocks).toBeGreaterThan(2);
    const onEdge = (index: number) => {
      const x = index % 14;
      const y = Math.floor(index / 14);
      return x === 0 || y === 0 || x === 13 || y === 11;
    };
    const sides = new Set(pathCells.filter(onEdge).map((index) => {
      const x = index % 14;
      const y = Math.floor(index / 14);
      if (y === 0) return "n";
      if (y === 11) return "s";
      if (x === 0) return "w";
      return "e";
    }));
    const intoClearing = pathCells.some((index) => {
      const x = index % 14;
      const y = Math.floor(index / 14);
      return dense[index] === "clearing" || steps.some(([dx, dy]) => {
        const nx = x + dx;
        const ny = y + dy;
        return nx >= 0 && ny >= 0 && nx < 14 && ny < 12 && dense[ny * 14 + nx] === "clearing";
      });
    });
    expect(pathCells.some(onEdge)).toBe(true);
    expect(intoClearing || sides.size >= 2).toBe(true);
    const fringe = planForestFringe(dense, 14, 12, 4, "dense");
    expect(fringe.length).toBeGreaterThan(0);
    expect(fringe.length).toBeLessThan(dense.length / 2);
    const seen = new Set<string>();
    for (const cell of fringe) {
      const key = `${cell.x},${cell.y}`;
      expect(seen.has(key)).toBe(false);
      seen.add(key);
      expect(cell.x).toBeGreaterThanOrEqual(0);
      expect(cell.y).toBeGreaterThanOrEqual(0);
      expect(cell.x).toBeLessThan(14);
      expect(cell.y).toBeLessThan(12);
      expect(cell.tile).not.toBe(35288);
    }
  });

  it("curves one connected trail between two sides with no dirt slab", () => {
    const width = 30;
    const height = 20;
    for (let seed = 0; seed < 24; seed += 1) {
      const roles = planForestRoles(width, height, seed, "dense");
      const cells = roles.flatMap((role, index) => role === "path" ? [index] : []);
      const set = new Set(cells);
      expect(cells.length).toBeGreaterThan(20);
      const seen = new Set([cells[0]]);
      const queue = [cells[0] ?? 0];
      while (queue.length > 0) {
        const index = queue.pop() ?? 0;
        for (const next of [index - 1, index + 1, index - width, index + width]) {
          if (!set.has(next) || seen.has(next)) continue;
          if (Math.abs((next % width) - (index % width)) > 1) continue;
          seen.add(next);
          queue.push(next);
        }
      }
      expect(seen.size).toBe(cells.length);
      const sides = new Set(cells.flatMap((index) => {
        const x = index % width;
        const y = Math.floor(index / width);
        return [y === 0 ? "n" : "", y === height - 1 ? "s" : "", x === 0 ? "w" : "", x === width - 1 ? "e" : ""].filter(Boolean);
      }));
      expect(sides.size).toBeGreaterThanOrEqual(2);
      for (const index of cells) {
        let solid = true;
        for (let dy = 0; dy < 4 && solid; dy += 1) {
          for (let dx = 0; dx < 4 && solid; dx += 1) {
            if ((index % width) + dx >= width || !set.has(index + dy * width + dx)) solid = false;
          }
        }
        expect(solid).toBe(false);
      }
      const xs = cells.map((index) => index % width);
      const ys = cells.map((index) => Math.floor(index / width));
      expect(Math.max(...xs) - Math.min(...xs) > 3 && Math.max(...ys) - Math.min(...ys) > 3).toBe(true);
    }
  });

  it("thins from dense canopy to open woodland with loose, unaligned trees", () => {
    const width = 30;
    const height = 20;
    const canopy = (density: "dense" | "normal" | "sparse") => {
      let total = 0;
      for (let seed = 0; seed < 12; seed += 1) total += canopyRatio(planForestRoles(width, height, seed, density));
      return total / 12;
    };
    expect(canopy("dense")).toBeGreaterThan(canopy("normal") + 0.1);
    expect(canopy("normal")).toBeGreaterThan(canopy("sparse") + 0.1);
    const field = forestDensityField(width, height, 4, "dense");
    expect(field[0]).toBe(0);
    expect(field[10 * width + 15] ?? 0).toBeGreaterThan(field[1 * width + 15] ?? 0);
    for (const seed of [4, 11, 29]) {
      const roles = planForestRoles(width, height, seed, "sparse");
      expect(roles.includes("path")).toBe(true);
      const props = planForestFringe(roles, width, height, seed, "sparse");
      const open = props.filter((cell) => roles[cell.y * width + cell.x] === "grass");
      expect(open.length).toBeGreaterThan(20);
      // No grid: the open props do not share one spacing along rows or columns.
      const rows = new Map<number, number[]>();
      for (const cell of open) rows.set(cell.y, [...(rows.get(cell.y) ?? []), cell.x]);
      const gaps = new Set<number>();
      for (const xs of rows.values()) {
        xs.sort((a, b) => a - b);
        for (let i = 1; i < xs.length; i += 1) {
          const gap = (xs[i] ?? 0) - (xs[i - 1] ?? 0);
          if (gap > 1) gaps.add(gap);
        }
      }
      expect(gaps.size).toBeGreaterThan(2);
    }
  });

  it("drops a dirt strip that does not reach both the edge and a clearing", () => {
    const sand = new Array(12).fill(false);
    sand[5] = true;
    sand[6] = true;
    const clearing = new Array(12).fill(false);
    clearing[9] = true;
    const outside = sand.map(() => false);
    expect(pathCellsToKeep(4, 3, sand, clearing, outside).some(Boolean)).toBe(false);
    const linked = new Array(12).fill(false);
    linked[4] = true;
    linked[5] = true;
    const meadow = new Array(12).fill(false);
    meadow[6] = true;
    expect(pathCellsToKeep(4, 3, linked, meadow, outside).every((keep, index) => keep === linked[index])).toBe(true);
  });

  it("reads a short region sentence as one fill", () => {
    expect(interpretRegionPrompt("숲")).toEqual({ theme: "forest", pond: false, density: "dense" });
    expect(interpretRegionPrompt("작은 연못 있는 숲")).toEqual({ theme: "forest", pond: true, density: "dense" });
    expect(interpretRegionPrompt("마을")).toEqual({ theme: "village", pond: false, density: "normal" });
    expect(interpretRegionPrompt("밭")).toEqual({ theme: "field", pond: false, density: "normal" });
    expect(interpretRegionPrompt("상자를 하나 놓아 줘")).toBeNull();
  });

  it("keeps a village to grass yards and road, with continuous fence runs", () => {
    const learned = beodeulGroundModel();
    const request = buildSolveRequest({
      model: learned,
      mapWidth: 16,
      mapHeight: 14,
      tiles: new Array<number>(16 * 14).fill(737),
      region: { x: 1, y: 1, width: 14, height: 12 },
      theme: "village",
      seed: 4,
    });
    expect(request).not.toBeNull();
    if (!request) return;
    const cobble = learned.symbols.indexOf("auto:beodeul_yard_cobble");
    const dirt = learned.symbols.indexOf("auto:beodeul_yard_dirt");
    for (const mask of request.initial) {
      if (cobble >= 0) expect(mask & (1 << cobble)).toBe(0);
      if (dirt >= 0) expect(mask & (1 << dirt)).toBe(0);
    }
    const solved = solveWfc(request);
    expect(solved.ok).toBe(true);
    if (!solved.ok) return;
    const names = request.symbols ?? [];
    const ground = solved.grid.map((index) => names[index] ?? "grass");
    expect(ground.includes("auto:beodeul_yard_cobble")).toBe(false);
    expect(ground.includes("auto:beodeul_road_autotile")).toBe(true);
    const props = placeThemeProps({ theme: "village", width: 14, height: 12, ground, seed: 4 });
    const fenceTile = 23590;
    for (let y = 0; y < 12; y += 1) {
      const row = props.filter((cell) => cell.y === y && cell.tile >= fenceTile && cell.tile < fenceTile + 4).map((cell) => cell.x).sort((a, b) => a - b);
      let run = 0;
      let previous = -2;
      for (const x of row) {
        if (x === previous + 1) run += 1;
        else {
          if (run > 0) expect(run).toBeGreaterThanOrEqual(3);
          run = 1;
        }
        previous = x;
      }
      if (run > 0) expect(run).toBeGreaterThanOrEqual(3);
    }
  });

  it("puts canal water only on the pond cells of a forest", () => {
    const learned = beodeulGroundModel();
    const water = learned.symbols.indexOf(CANAL_SYMBOL);
    const request = buildSolveRequest({
      model: learned,
      mapWidth: 18,
      mapHeight: 16,
      tiles: new Array<number>(18 * 16).fill(737),
      region: { x: 1, y: 1, width: 14, height: 12 },
      theme: "forest",
      seed: 6,
      pond: true,
    });
    expect(request).not.toBeNull();
    if (!request) return;
    const waterCells = request.initial.filter((mask) => (mask & (1 << water)) !== 0).length;
    expect(waterCells).toBeGreaterThan(0);
    expect(waterCells).toBeLessThan(14);
    const solved = solveWfc(request);
    expect(solved.ok).toBe(true);
  });
});
