import propsJson from "@/editor/wfc/data/props.json";
import { mulberry32 } from "@/editor/wfc/rng";
import type { WfcDensity, WfcPlacedProp, WfcPropCell, WfcPropDef } from "@/editor/wfc/props";

/** Canopy share of the rectangle. Sparse / normal / dense. */
export function forestCanopyShare(density: WfcDensity): number {
  return density === "sparse" ? 0.55 : density === "normal" ? 0.75 : 0.9;
}

export type ForestRole = "canopy" | "grass" | "clearing" | "path" | "water" | "shore";

const PROPS = propsJson as readonly WfcPropDef[];
const TREES = PROPS.filter((prop) => prop.kind === "tree" && prop.w >= 2 && prop.w <= 4 && prop.h >= 2 && prop.h <= 4);
const PINES = PROPS.filter((prop) => prop.kind === "tree" && prop.w === 1 && prop.h >= 3);
const BUSHES = PROPS.filter((prop) => prop.kind === "bush" && prop.w <= 2 && prop.h <= 2);
/** Small floor props. Flower boxes and planters stay out. */
const LITTER = [27570, 27571, 27573];

/** How a fill thins: the core level, how far it swings between groves and thin patches, and the outer falloff width. */
const DENSITY_STYLE: Record<WfcDensity, { readonly base: number; readonly swing: number; readonly falloff: number; readonly shoulder: number }> = {
  // shoulder: how far below CANOPY_LEVEL the trail still pulls canopy up to its edge (0 = never).
  dense: { base: 1.2, swing: 0.55, falloff: 3.5, shoulder: 0.2 },
  normal: { base: 0.7, swing: 0.95, falloff: 4, shoulder: 0.2 },
  sparse: { base: 0.4, swing: 0.8, falloff: 3, shoulder: 0 },
};
/** Above this the cell is closed canopy; below it the ground is open and carries single trees. */
const CANOPY_LEVEL = 0.6;

/**
 * Tree density for every cell, 0 (open grass) to 1 (closed canopy). A slow
 * noise makes thick groves and thinner patches, and a ragged falloff thins
 * the wood toward the rectangle so its boundary is never a wall.
 */
export function forestDensityField(width: number, height: number, seed: number, density: WfcDensity): number[] {
  const style = DENSITY_STYLE[density];
  const falloff = Math.max(1.5, Math.min(style.falloff, Math.min(width, height) / 5));
  const field = new Array<number>(width * height).fill(0);
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const distance = edgeDistance(x, y, width, height);
      if (distance === 0) continue;
      const ragged = (smooth(x, y, seed ^ 0x2b7e, 5) - 0.5) * falloff * 1.2;
      const fade = clamp((distance - 0.5 + ragged) / falloff, 0, 1);
      const grove = smooth(x, y, seed, 6) * 0.75 + smooth(x, y, seed ^ 0x51ed, 3) * 0.25;
      const level = style.base + style.swing * (grove - 0.5);
      field[y * width + x] = clamp(level * fade, 0, 1);
    }
  }
  return field;
}

/**
 * Closed canopy where the density field is high, open ground with single
 * trees elsewhere, a trail curving from one side to another, and a glade
 * beside the trail. Cells that are not part of a full 2×2 are dropped so the
 * canopy autotile is never a lone square.
 */
export function planForestRoles(width: number, height: number, seed: number, density: WfcDensity, pond = false): ForestRole[] {
  const roles = new Array<ForestRole>(width * height).fill("grass");
  const rng = mulberry32(seed);
  const field = forestDensityField(width, height, seed, density);
  const shoulderDrop = DENSITY_STYLE[density].shoulder;
  const trail = planTrail(width, height, rng);
  const reach = trail ? roles.map((_, index) => distanceToCurve(trail.samples, index % width, Math.floor(index / width))) : null;
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const index = y * width + x;
      const distance = edgeDistance(x, y, width, height);
      if (distance === 0) continue;
      const level = field[index] ?? 0;
      const shoulder = reach !== null && distance >= 2 && shoulderDrop > 0 && level > CANOPY_LEVEL - shoulderDrop && (reach[index] ?? Infinity) <= TRAIL_RADIUS + TRAIL_SHOULDER;
      if (shoulder || level > CANOPY_LEVEL) roles[index] = "canopy";
    }
  }
  keepFullBlocks(roles, width, height);
  if (trail && width * height >= 200) {
    const at = gladeBeside(trail.samples, Math.floor(trail.samples.length * (0.35 + rng() * 0.3)), width, height);
    if (at) carveBlob(roles, width, height, rng, at);
  }
  if (!trail || width * height >= 220) carveBlob(roles, width, height, rng, null, reach);
  if (trail) for (const index of trail.cells) roles[index] = "path";
  if (pond) carvePond(roles, width, height);
  return roles;
}

export function canopyRatio(roles: readonly ForestRole[]): number {
  if (roles.length === 0) return 0;
  let canopy = 0;
  for (const role of roles) if (role === "canopy") canopy += 1;
  return canopy / roles.length;
}

/**
 * A few overlapping trees in clusters, varied trees along the south edge of the
 * mass, and sparse bushes or flowers only in the grass fringe and the clearings.
 * The same sprite is not repeated on the next cell.
 */
let activeFringeItems: WfcPlacedProp[] | null = null;

export function planForestFringe(
  roles: readonly ForestRole[],
  width: number,
  height: number,
  seed: number,
  density: WfcDensity = "dense",
): WfcPropCell[] {
  return planForestFringeDetailed(roles, width, height, seed, density).cells;
}

export function planForestFringeDetailed(
  roles: readonly ForestRole[],
  width: number,
  height: number,
  seed: number,
  density: WfcDensity = "dense",
): { readonly cells: WfcPropCell[]; readonly items: WfcPlacedProp[] } {
  const rng = mulberry32(seed ^ 0x51ed);
  const writes: WfcPropCell[] = [];
  const items: WfcPlacedProp[] = [];
  const writeAt = new Map<number, number>();
  const occupied = new Uint8Array(roles.length);
  const prev = activeFringeItems;
  activeFringeItems = items;
  try {
    placeTrailside(roles, width, height, rng, occupied, writes, writeAt);
    placeClusters(roles, width, height, rng, occupied, writes, writeAt, density);
    placeFront(roles, width, height, rng, occupied, writes, writeAt);
    placeWoodland(roles, width, height, rng, occupied, writes, writeAt, forestDensityField(width, height, seed, density));
    scatterFringe(roles, width, height, rng, occupied, writes, writeAt, density);
  } finally {
    activeFringeItems = prev;
  }
  return { cells: writes, items };
}

/** Sand cells that belong to a walk touching the rectangle edge (or an outside path) and a clearing. */
export function pathCellsToKeep(
  width: number,
  height: number,
  sand: readonly boolean[],
  clearing: readonly boolean[],
  touchesOutsideSand: readonly boolean[],
): boolean[] {
  const keep = sand.map(() => false);
  const seen = new Uint8Array(sand.length);
  for (let start = 0; start < sand.length; start += 1) {
    if (!sand[start] || seen[start]) continue;
    const component: number[] = [];
    const stack = [start];
    seen[start] = 1;
    let edge = false;
    let intoClearing = false;
    while (stack.length > 0) {
      const index = stack.pop() ?? 0;
      component.push(index);
      const x = index % width;
      const y = Math.floor(index / width);
      if (x === 0 || y === 0 || x === width - 1 || y === height - 1 || touchesOutsideSand[index]) edge = true;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = x + dx;
        const ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
        const next = ny * width + nx;
        if (clearing[next]) intoClearing = true;
        if (sand[next] && !seen[next]) {
          seen[next] = 1;
          stack.push(next);
        }
      }
    }
    if (edge && intoClearing) for (const index of component) keep[index] = true;
  }
  return keep;
}

/**
 * The canopy autotile fades out over its edge cell, which reads as a lawn
 * along the trail. Whole bushes and small trees on that edge cell bring the
 * leaves up to the dirt on both sides.
 */
function placeTrailside(
  roles: readonly ForestRole[],
  width: number,
  height: number,
  rng: () => number,
  occupied: Uint8Array,
  writes: WfcPropCell[],
  writeAt: Map<number, number>,
): void {
  const pool = [...BUSHES, ...TREES.filter((prop) => prop.w <= 2 && prop.h <= 2), ...PINES];
  if (pool.length === 0) return;
  const spots: Point[] = [];
  for (let y = 1; y < height - 1; y += 1) {
    for (let x = 1; x < width - 1; x += 1) {
      if (roles[y * width + x] !== "canopy") continue;
      if (!nextToRole(roles, width, height, x, y, "path")) continue;
      spots.push({ x, y });
    }
  }
  shuffle(spots, rng);
  let last = "";
  for (const spot of spots) {
    if (occupied[spot.y * width + spot.x] === 1) continue;
    const at = (dx: number, dy: number) => roles[(spot.y + dy) * width + spot.x + dx] === "path";
    for (let attempt = 0; attempt < 8; attempt += 1) {
      const prop = pool[Math.floor(rng() * pool.length)];
      if (!prop || prop.id === last) continue;
      // Grow away from the dirt so the leaves sit on the faded edge cell itself.
      const x = at(-1, 0) ? spot.x : at(1, 0) ? spot.x - prop.w + 1 : spot.x - Math.floor(rng() * prop.w);
      const y = at(0, -1) ? spot.y : at(0, 1) ? spot.y - prop.h + 1 : spot.y - Math.floor(rng() * prop.h);
      if (commit(roles, width, height, occupied, writes, writeAt, prop, x, y, "mass")) {
        last = prop.id;
        break;
      }
    }
  }
}

function placeClusters(
  roles: readonly ForestRole[],
  width: number,
  height: number,
  rng: () => number,
  occupied: Uint8Array,
  writes: WfcPropCell[],
  writeAt: Map<number, number>,
  density: WfcDensity,
): void {
  if (TREES.length === 0) return;
  const cap = Math.max(1, Math.round(width * height / (density === "dense" ? 70 : 110)));
  const centers: number[] = [];
  for (let index = 0; index < roles.length; index += 1) if (roles[index] === "canopy") centers.push(index);
  shuffle(centers, rng);
  let plantedClusters = 0;
  for (const index of centers) {
    if (plantedClusters >= cap) break;
    const cx = index % width;
    const cy = Math.floor(index / width);
    if (edgeDistance(cx, cy, width, height) < 3) continue;
    if (centersNear(cx, cy, writes, 6)) continue;
    const offsets = [[0, 0], [2, -1], [-2, 1], [1, 2], [-1, -2], [3, 1]];
    shuffle(offsets, rng);
    let planted = 0;
    const goal = 3 + Math.floor(rng() * 3);
    for (const offset of offsets) {
      if (planted >= goal) break;
      const prop = TREES[(planted + Math.floor(rng() * TREES.length)) % TREES.length];
      if (!prop || offset === undefined) continue;
      const x = cx + offset[0] - Math.floor(prop.w / 2);
      const y = cy + offset[1] - Math.floor((prop.h - 1) / 2);
      if (commit(roles, width, height, occupied, writes, writeAt, prop, x, y, "mass")) planted += 1;
    }
    const pine = PINES[Math.floor(rng() * PINES.length)];
    if (pine) commit(roles, width, height, occupied, writes, writeAt, pine, cx + 2, cy - pine.h + 1, "mass");
    if (planted >= 3) plantedClusters += 1;
  }
}

function placeFront(
  roles: readonly ForestRole[],
  width: number,
  height: number,
  rng: () => number,
  occupied: Uint8Array,
  writes: WfcPropCell[],
  writeAt: Map<number, number>,
): void {
  let last = "";
  const pool = [...TREES, ...PINES];
  for (let y = 1; y < height - 1; y += 1) {
    for (let x = 1; x < width - 1; x += 1) {
      if (roles[y * width + x] !== "canopy") continue;
      if (y + 1 < height && roles[(y + 1) * width + x] === "canopy") continue;
      if (rng() > 0.6) continue;
      let placed = false;
      for (let attempt = 0; attempt < pool.length && !placed; attempt += 1) {
        const prop = pool[(Math.floor(rng() * pool.length) + attempt) % pool.length];
        if (!prop || prop.id === last) continue;
        const originX = x - Math.floor(rng() * prop.w);
        const originY = y - prop.h + 1;
        // Some trunks step out onto the grass below the crown line, so the lower edge of the
        // mass breaks up like its other sides instead of reading as one row of trunks.
        const drop = rng() < 0.45 ? 1 + Math.floor(rng() * 2) : 0;
        placed = (drop > 0 && commit(roles, width, height, occupied, writes, writeAt, prop, originX, originY + drop, "woodland"))
          || commit(roles, width, height, occupied, writes, writeAt, prop, originX, originY, "front");
        if (placed) {
          last = prop.id;
          x += Math.max(1, prop.w - 1);
        }
      }
    }
  }
}

/**
 * Single trees and small clumps on open ground. Spacing grows as the density
 * field falls, and every tree draws its own spacing, so the trees never line
 * up on a grid. Bushes, flowers, and stones fill some of the gaps.
 */
function placeWoodland(
  roles: readonly ForestRole[],
  width: number,
  height: number,
  rng: () => number,
  occupied: Uint8Array,
  writes: WfcPropCell[],
  writeAt: Map<number, number>,
  field: readonly number[],
): void {
  // Open ground carries standing trees: broadleaf crowns three or more cells tall, and pines.
  // The 2×2 crowns read as shrubs from a distance, so they stay in the mass and the fringe.
  // Crowns with a visible trunk (four or more cells tall) lead; the round 3×3 crowns read as shrubs.
  const trunked = PROPS.filter((prop) => prop.kind === "tree" && prop.h >= 4 && prop.w <= 4);
  const round = TREES.filter((prop) => prop.h === 3 && prop.w >= 2);
  const pool = [...trunked, ...trunked, ...trunked, ...PINES, ...PINES, ...round];
  if (pool.length === 0) return;
  const spots: Point[] = [];
  for (let y = 1; y < height - 1; y += 1) {
    for (let x = 1; x < width - 1; x += 1) {
      if (roles[y * width + x] === "grass" && (field[y * width + x] ?? 0) > 0.08) spots.push({ x, y });
    }
  }
  shuffle(spots, rng);
  const trees: { x: number; y: number; gap: number }[] = [];
  const small: Point[] = [];
  let last = "";
  const plant = (x: number, y: number): boolean => {
    // A broad trunked crown needs the most room, so it gets the first tries (nudged sideways),
    // then any tree from the weighted pool.
    for (let attempt = 0; attempt < 6; attempt += 1) {
      const lead = attempt < 3 && trunked.length > 0 && rng() < 0.55;
      const prop = lead ? trunked[Math.floor(rng() * trunked.length)] : pool[Math.floor(rng() * pool.length)];
      if (!prop || prop.id === last) continue;
      const nudge = lead ? attempt - 1 : 0;
      if (commit(roles, width, height, occupied, writes, writeAt, prop, x - Math.floor(prop.w / 2) + nudge, y - prop.h + 1, "woodland")) {
        last = prop.id;
        return true;
      }
    }
    return false;
  };
  for (const spot of spots) {
    const level = field[spot.y * width + spot.x] ?? 0;
    if (occupied[spot.y * width + spot.x] === 1) continue;
    // Groups keep their distance from each other; the gap opens as the wood thins.
    const gap = 1.5 + (1 - level) * 2.3 + rng() * 1.5;
    const crowded = trees.some((tree) => Math.hypot(tree.x - spot.x, tree.y - spot.y) < Math.min(gap, tree.gap));
    if (!crowded && rng() < clamp(level * 3, 0, 0.95) && plant(spot.x, spot.y)) {
      trees.push({ x: spot.x, y: spot.y, gap });
      // Mostly singles; richer ground grows groups of two to four whose crowns touch.
      const extra = rng() < clamp(level * 2, 0, 0.85) ? 1 + Math.floor(rng() * 3) : 0;
      for (let member = 0; member < extra; member += 1) {
        const angle = rng() * Math.PI * 2;
        const step = 1.5 + rng() * 1.2;
        const mx = Math.round(spot.x + Math.cos(angle) * step);
        const my = Math.round(spot.y + Math.sin(angle) * step * 0.7);
        if (plant(mx, my)) trees.push({ x: mx, y: my, gap });
      }
      continue;
    }
    if (level > 0.6 || rng() > 0.04) continue;
    if (small.some((cell) => Math.hypot(cell.x - spot.x, cell.y - spot.y) < 3)) continue;
    const bush = BUSHES[Math.floor(rng() * BUSHES.length)];
    const useBush = bush && rng() < 0.45;
    if (useBush && commit(roles, width, height, occupied, writes, writeAt, bush, spot.x, spot.y, "open")) {
      small.push(spot);
      continue;
    }
    const tile = LITTER[Math.floor(rng() * LITTER.length)];
    if (tile === undefined || linedUp(writes, writeAt, width, height, spot.x, spot.y, tile)) continue;
    const index = spot.y * width + spot.x;
    occupied[index] = 1;
    writeAt.set(index, writes.length);
    writes.push({ x: spot.x, y: spot.y, tile });
    small.push(spot);
  }
}

function scatterFringe(
  roles: readonly ForestRole[],
  width: number,
  height: number,
  rng: () => number,
  occupied: Uint8Array,
  writes: WfcPropCell[],
  writeAt: Map<number, number>,
  density: WfcDensity,
): void {
  const chance = density === "dense" ? 0.16 : density === "normal" ? 0.12 : 0.05;
  const spots: { x: number; y: number; glade: boolean }[] = [];
  for (let y = 1; y < height - 1; y += 1) {
    for (let x = 1; x < width - 1; x += 1) {
      const index = y * width + x;
      if (occupied[index] === 1) continue;
      const role = roles[index];
      const fringe = role === "grass" && nextToCanopy(roles, width, height, x, y);
      const glade = role === "clearing";
      if (fringe || glade) spots.push({ x, y, glade });
    }
  }
  shuffle(spots, rng);
  const scattered: { x: number; y: number }[] = [];
  for (const spot of spots) {
    const index = spot.y * width + spot.x;
    if (occupied[index] === 1) continue;
    if (rng() > (spot.glade ? 0.62 : chance)) continue;
    if (spot.glade && crowded(scattered, spot.x, spot.y)) continue;
    if (spot.glade) {
      const tile = LITTER[Math.floor(rng() * LITTER.length)];
      if (tile === undefined) continue;
      occupied[index] = 1;
      writeAt.set(index, writes.length);
      writes.push({ x: spot.x, y: spot.y, tile });
      scattered.push(spot);
      continue;
    }
    const bush = BUSHES[Math.floor(rng() * BUSHES.length)];
    if (!bush) continue;
    const tile = bush.upper[bush.h * bush.w - 1] ?? -1;
    if (tile >= 0 && linedUp(writes, writeAt, width, height, spot.x, spot.y, tile)) continue;
    if (commit(roles, width, height, occupied, writes, writeAt, bush, spot.x, spot.y, "open")) scattered.push(spot);
  }
}

function commit(
  roles: readonly ForestRole[],
  width: number,
  height: number,
  occupied: Uint8Array,
  writes: WfcPropCell[],
  writeAt: Map<number, number>,
  prop: WfcPropDef,
  x: number,
  y: number,
  mode: "mass" | "front" | "open" | "woodland",
): boolean {
  if (x < 0 || y < 0 || x + prop.w > width || y + prop.h > height) return false;
  let canopyCells = 0;
  let grassBottom = 0;
  for (let dy = 0; dy < prop.h; dy += 1) {
    for (let dx = 0; dx < prop.w; dx += 1) {
      const index = (y + dy) * width + (x + dx);
      const role = roles[index];
      if (role === "path" || role === "water" || role === "shore" || role === "clearing") return false;
      if (edgeDistance(x + dx, y + dy, width, height) === 0) return false;
      if (role === "canopy") canopyCells += 1;
      if (dy === prop.h - 1 && role !== "canopy") grassBottom += 1;
      const soft = prop.h >= 2 && dy === 0;
      if (!soft && occupied[index] === 1) return false;
      if (mode === "open" && role === "canopy") return false;
      const tile = prop.upper[dy * prop.w + dx] ?? -1;
      if (mode === "open" && tile >= 0 && linedUp(writes, writeAt, width, height, x + dx, y + dy, tile)) return false;
    }
  }
  if (mode === "mass" && canopyCells < Math.ceil(prop.w * prop.h / 2)) return false;
  if (mode === "front" && (grassBottom !== 0 || canopyCells < prop.w)) return false;
  if (mode === "woodland" && grassBottom !== prop.w) return false;
  for (let dy = 0; dy < prop.h; dy += 1) {
    for (let dx = 0; dx < prop.w; dx += 1) {
      const index = (y + dy) * width + (x + dx);
      const tile = prop.upper[dy * prop.w + dx] ?? -1;
      const soft = prop.h >= 2 && dy === 0;
      if (tile < 0) continue;
      if (soft && occupied[index] !== 0) continue;
      const cell = { x: x + dx, y: y + dy, tile };
      const previous = writeAt.get(index);
      if (previous !== undefined) writes[previous] = cell;
      else {
        writeAt.set(index, writes.length);
        writes.push(cell);
      }
      occupied[index] = soft ? 2 : 1;
    }
  }
  activeFringeItems?.push({ id: prop.id, kind: prop.kind, x, y, w: prop.w, h: prop.h });
  return true;
}

type Point = { x: number; y: number };
type Side = "n" | "s" | "w" | "e";

/** Half width of the trail in cells. A cell is dirt when its center is this close to the curve, so the ribbon is two or three cells wide. */
const TRAIL_RADIUS = 1.1;
/** Cells of trees kept on each side of the trail. */
const TRAIL_SHOULDER = 2.6;

type Trail = { readonly samples: readonly Point[]; readonly cells: readonly number[] };

/**
 * A trail is one smooth curve from one side of the rectangle to another. It
 * leaves each side square to it, and its two handles swing sideways by a
 * random amount, so it reads as one broad bend or a gentle S. A slow wave
 * along the curve keeps it from looking drawn with a ruler.
 */
function planTrail(width: number, height: number, rng: () => number): Trail | null {
  if (width < 8 || height < 8) return null;
  const margin = trailMargin(width, height);
  for (let attempt = 0; attempt < 40; attempt += 1) {
    const bend = 1 - attempt / 48;
    const samples = trailCurve(width, height, rng, margin, bend);
    if (sag(samples) < Math.min(width, height) * 0.15 * bend) continue;
    const cells = rasterTrail(samples, width, height);
    if (acceptTrail(cells, samples, width, height, margin)) return { samples, cells };
  }
  return null;
}

/** How far the middle of the trail keeps from the rectangle, so trees stand on both sides. */
function trailMargin(width: number, height: number): number {
  return Math.min(5, Math.min(width, height) * 0.26);
}

function trailCurve(width: number, height: number, rng: () => number, margin: number, bend: number): Point[] {
  const across = rng() < width / (width + height);
  const sides: [Side, Side] = across ? (rng() < 0.5 ? ["w", "e"] : ["e", "w"]) : (rng() < 0.5 ? ["n", "s"] : ["s", "n"]);
  if (rng() < 0.3) sides[1] = across ? (rng() < 0.5 ? "n" : "s") : (rng() < 0.5 ? "w" : "e");
  const start = sidePoint(sides[0], width, height, rng, margin);
  const end = sidePoint(sides[1], width, height, rng, margin);
  const span = Math.hypot(end.x - start.x, end.y - start.y);
  const n0 = inward(sides[0]);
  const n1 = inward(sides[1]);
  const reach0 = span * (0.3 + rng() * 0.25);
  const reach1 = span * (0.3 + rng() * 0.25);
  const lateral = Math.min(width, height) * 0.65 * bend;
  const swing0 = (rng() < 0.5 ? -1 : 1) * (0.45 + rng() * 0.55) * lateral;
  const swing1 = (rng() < 0.5 ? -1 : 1) * (0.45 + rng() * 0.55) * lateral;
  const c0 = { x: start.x + n0.x * reach0 + n0.y * swing0, y: start.y + n0.y * reach0 + n0.x * swing0 };
  const c1 = { x: end.x + n1.x * reach1 + n1.y * swing1, y: end.y + n1.y * reach1 + n1.x * swing1 };
  const raw: Point[] = [];
  const count = Math.max(40, Math.ceil(span * 6));
  for (let i = 0; i <= count; i += 1) raw.push(bezier(start, c0, c1, end, i / count));
  const wave = 0.35 + rng() * 0.45;
  const length = 9 + rng() * 6;
  const phase = rng() * Math.PI * 2;
  let travelled = 0;
  const samples: Point[] = [];
  for (let i = 0; i < raw.length; i += 1) {
    const point = raw[i] as Point;
    const before = raw[Math.max(0, i - 1)] as Point;
    const after = raw[Math.min(raw.length - 1, i + 1)] as Point;
    if (i > 0) travelled += Math.hypot(point.x - before.x, point.y - before.y);
    const tx = after.x - before.x;
    const ty = after.y - before.y;
    const norm = Math.hypot(tx, ty) || 1;
    const t = i / (raw.length - 1);
    const offset = wave * Math.sin(Math.PI * t) * Math.sin((travelled / length) * Math.PI * 2 + phase);
    samples.push({ x: point.x - (ty / norm) * offset, y: point.y + (tx / norm) * offset });
  }
  return samples;
}

/** A point just outside one side, away from the corners. Coordinates are cell centers. */
function sidePoint(side: Side, width: number, height: number, rng: () => number, margin: number): Point {
  const along = (size: number) => clamp(size * (0.25 + rng() * 0.5) - 0.5, margin, size - 1 - margin);
  if (side === "w") return { x: -0.5, y: along(height) };
  if (side === "e") return { x: width - 0.5, y: along(height) };
  if (side === "n") return { x: along(width), y: -0.5 };
  return { x: along(width), y: height - 0.5 };
}

function inward(side: Side): Point {
  if (side === "w") return { x: 1, y: 0 };
  if (side === "e") return { x: -1, y: 0 };
  if (side === "n") return { x: 0, y: 1 };
  return { x: 0, y: -1 };
}

/** Furthest the curve strays from the straight line between its ends. */
function sag(samples: readonly Point[]): number {
  const a = samples[0] as Point;
  const b = samples[samples.length - 1] as Point;
  const length = Math.hypot(b.x - a.x, b.y - a.y) || 1;
  let most = 0;
  for (const point of samples) {
    most = Math.max(most, Math.abs((b.x - a.x) * (a.y - point.y) - (a.x - point.x) * (b.y - a.y)) / length);
  }
  return most;
}

function bezier(a: Point, b: Point, c: Point, d: Point, t: number): Point {
  const u = 1 - t;
  const w0 = u * u * u;
  const w1 = 3 * u * u * t;
  const w2 = 3 * u * t * t;
  const w3 = t * t * t;
  return { x: a.x * w0 + b.x * w1 + c.x * w2 + d.x * w3, y: a.y * w0 + b.y * w1 + c.y * w2 + d.y * w3 };
}

function distanceToCurve(samples: readonly Point[], x: number, y: number): number {
  let best = Infinity;
  for (let i = 0; i < samples.length - 1; i += 1) {
    const a = samples[i] as Point;
    const b = samples[i + 1] as Point;
    const dx = b.x - a.x;
    const dy = b.y - a.y;
    const len = dx * dx + dy * dy;
    const t = len === 0 ? 0 : clamp(((x - a.x) * dx + (y - a.y) * dy) / len, 0, 1);
    const d = Math.hypot(x - (a.x + dx * t), y - (a.y + dy * t));
    if (d < best) best = d;
  }
  return best;
}

function rasterTrail(samples: readonly Point[], width: number, height: number): number[] {
  const cells: number[] = [];
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      if (distanceToCurve(samples, x, y) <= TRAIL_RADIUS) cells.push(y * width + x);
    }
  }
  return cells;
}

/**
 * The trail stays one connected ribbon, keeps away from the rectangle except
 * where it leaves it, and is never wider than three cells across.
 */
function acceptTrail(cells: readonly number[], samples: readonly Point[], width: number, height: number, margin: number): boolean {
  if (cells.length < Math.max(12, Math.round((width + height) * 0.6))) return false;
  const set = new Set(cells);
  if (reachCount(set, cells[0] ?? 0, width) !== set.size) return false;
  if (hasDirtSlab(set, width)) return false;
  let deepest = 0;
  for (const point of samples) deepest = Math.max(deepest, Math.min(point.x, point.y, width - 1 - point.x, height - 1 - point.y));
  if (deepest < Math.min(width, height) * 0.35) return false;
  const first = samples[0] as Point;
  const last = samples[samples.length - 1] as Point;
  for (const point of samples) {
    if (Math.hypot(point.x - first.x, point.y - first.y) < margin + 2 || Math.hypot(point.x - last.x, point.y - last.y) < margin + 2) continue;
    if (point.x < margin || point.y < margin || point.x > width - 1 - margin || point.y > height - 1 - margin) return false;
  }
  const edges = new Set<string>();
  for (const index of cells) {
    const x = index % width;
    const y = Math.floor(index / width);
    if (y === 0) edges.add("n");
    if (y === height - 1) edges.add("s");
    if (x === 0) edges.add("w");
    if (x === width - 1) edges.add("e");
  }
  return edges.size >= 2;
}

/** A 4×4 block of dirt is a slab, not a trail. */
function hasDirtSlab(cells: ReadonlySet<number>, width: number): boolean {
  for (const index of cells) {
    const x = index % width;
    let solid = true;
    for (let dy = 0; dy < 4 && solid; dy += 1) {
      for (let dx = 0; dx < 4 && solid; dx += 1) {
        if (x + dx >= width || !cells.has(index + dy * width + dx)) solid = false;
      }
    }
    if (solid) return true;
  }
  return false;
}

function reachCount(cells: ReadonlySet<number>, start: number, width: number): number {
  if (!cells.has(start)) return 0;
  const seen = new Set<number>([start]);
  const queue = [start];
  while (queue.length > 0) {
    const current = queue.shift() ?? start;
    const x = current % width;
    const y = Math.floor(current / width);
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const next = (y + dy) * width + (x + dx);
      if (!cells.has(next) || seen.has(next)) continue;
      seen.add(next);
      queue.push(next);
    }
  }
  return seen.size;
}

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

function keepFullBlocks(roles: ForestRole[], width: number, height: number): void {
  const keep = new Uint8Array(roles.length);
  for (let y = 0; y < height - 1; y += 1) {
    for (let x = 0; x < width - 1; x += 1) {
      const cells = [y * width + x, y * width + x + 1, (y + 1) * width + x, (y + 1) * width + x + 1];
      if (cells.every((index) => roles[index] === "canopy")) for (const index of cells) keep[index] = 1;
    }
  }
  for (let index = 0; index < roles.length; index += 1) {
    if (roles[index] === "canopy" && keep[index] !== 1) roles[index] = "grass";
  }
}

/**
 * A glade the trail runs along: its middle sits just off the curve, on the
 * side with more forest, so the thin side of the trail keeps its trees.
 */
function gladeBeside(samples: readonly Point[], at: number, width: number, height: number): Point | null {
  const point = samples[at];
  const before = samples[Math.max(0, at - 1)];
  const after = samples[Math.min(samples.length - 1, at + 1)];
  if (!point || !before || !after) return null;
  const tx = after.x - before.x;
  const ty = after.y - before.y;
  const norm = Math.hypot(tx, ty) || 1;
  const room = (sign: number) => {
    const x = point.x - (ty / norm) * sign * 4;
    const y = point.y + (tx / norm) * sign * 4;
    return Math.min(x, y, width - 1 - x, height - 1 - y);
  };
  const sign = room(1) >= room(-1) ? 1 : -1;
  const shift = TRAIL_RADIUS + 1;
  return { x: Math.round(point.x - (ty / norm) * sign * shift), y: Math.round(point.y + (tx / norm) * sign * shift) };
}

/** A small glade with a noisy outline. With no center given it lands away from the trail. */
function carveBlob(
  roles: ForestRole[],
  width: number,
  height: number,
  rng: () => number,
  center: Point | null,
  reach: readonly number[] | null = null,
): void {
  let cx = center?.x ?? 0;
  let cy = center?.y ?? 0;
  if (!center) {
    let found = false;
    for (let attempt = 0; attempt < 24 && !found; attempt += 1) {
      cx = 4 + Math.floor(rng() * Math.max(1, width - 8));
      cy = 4 + Math.floor(rng() * Math.max(1, height - 8));
      found = (reach === null || (reach[cy * width + cx] ?? 0) > TRAIL_RADIUS + 7) && woodedAround(roles, width, height, cx, cy, 4);
    }
    if (!found) return;
  }
  const lobes = 2 + Math.floor(rng() * 2);
  const size = Math.min(center ? 1.9 : 1.5, Math.min(width, height) * 0.12);
  const salt = Math.floor(rng() * 9973);
  for (let lobe = 0; lobe < lobes; lobe += 1) {
    const angle = rng() * Math.PI * 2;
    const shift = lobe === 0 ? 0 : size * (0.8 + rng() * 0.6);
    const lx = cx + Math.cos(angle) * shift;
    const ly = cy + Math.sin(angle) * shift * 0.8;
    const rx = size + rng() * 0.9;
    const ry = size * 0.85 + rng() * 0.7;
    for (let y = Math.floor(ly - ry - 2); y <= ly + ry + 2; y += 1) {
      for (let x = Math.floor(lx - rx - 2); x <= lx + rx + 2; x += 1) {
        const nx = (x - lx) / rx;
        const ny = (y - ly) / ry;
        if (nx * nx + ny * ny > 0.6 + smooth(x, y, salt, 3) * 0.6) continue;
        markClearing(roles, width, height, x, y);
      }
    }
  }
}

/** True when every cell within the radius is canopy, so a glade there is closed by trees. */
function woodedAround(roles: readonly ForestRole[], width: number, height: number, cx: number, cy: number, radius: number): boolean {
  for (let y = cy - radius; y <= cy + radius; y += 1) {
    for (let x = cx - radius; x <= cx + radius; x += 1) {
      if (x < 0 || y < 0 || x >= width || y >= height || roles[y * width + x] !== "canopy") return false;
    }
  }
  return true;
}

function markClearing(roles: ForestRole[], width: number, height: number, x: number, y: number): void {
  if (x < 2 || y < 2 || x >= width - 2 || y >= height - 2) return;
  if (roles[y * width + x] === "canopy") roles[y * width + x] = "clearing";
}

function carvePond(roles: ForestRole[], width: number, height: number): void {
  const midX = Math.floor(width / 2);
  const midY = Math.floor(height / 2);
  let bestCx = midX;
  let bestCy = midY;
  let bestScore = Infinity;
  for (let cy = Math.max(2, midY - 3); cy <= Math.min(height - 3, midY + 3); cy += 1) {
    for (let cx = Math.max(3, midX - 4); cx <= Math.min(width - 4, midX + 4); cx += 1) {
      let pathHits = 0;
      for (let y = cy - 1; y <= cy + 1; y += 1) {
        for (let x = cx - 2; x <= cx + 2; x += 1) {
          if (roles[y * width + x] === "path") pathHits += 1;
        }
      }
      const dist = Math.hypot(cx - midX, cy - midY);
      const score = pathHits * 100 + dist;
      if (score < bestScore) {
        bestScore = score;
        bestCx = cx;
        bestCy = cy;
      }
    }
  }
  const carved: number[] = [];
  for (let y = bestCy - 1; y <= bestCy + 1; y += 1) {
    for (let x = bestCx - 2; x <= bestCx + 2; x += 1) {
      if (x < 1 || y < 1 || x >= width - 1 || y >= height - 1) continue;
      const index = y * width + x;
      if (roles[index] === "path") continue;
      const dx = Math.abs(x - bestCx);
      const dy = Math.abs(y - bestCy);
      if (dx <= 1 && dy === 0) {
        roles[index] = "water";
        carved.push(index);
      } else if (dx <= 2 && dy <= 1 && roles[index] !== "water") {
        roles[index] = "shore";
        carved.push(index);
      }
    }
  }
  // 길에 잘려 반대편에 고립된 1칸짜리 물웅덩이는 지워서 자연스러운 단일 연못만 남긴다.
  for (const index of carved) {
    const x = index % width;
    const y = Math.floor(index / width);
    let neighbors = 0;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
      const nr = roles[ny * width + nx];
      if (nr === "water" || nr === "shore") neighbors += 1;
    }
    if (neighbors === 0) roles[index] = "grass";
  }
}

function nextToRole(roles: readonly ForestRole[], width: number, height: number, x: number, y: number, role: ForestRole): boolean {
  for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
    const nx = x + dx;
    const ny = y + dy;
    if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
    if (roles[ny * width + nx] === role) return true;
  }
  return false;
}

function nextToCanopy(roles: readonly ForestRole[], width: number, height: number, x: number, y: number): boolean {
  for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
    const nx = x + dx;
    const ny = y + dy;
    if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
    if (roles[ny * width + nx] === "canopy") return true;
  }
  return false;
}

function crowded(existing: readonly { x: number; y: number }[], x: number, y: number): boolean {
  for (const cell of existing) {
    const dx = Math.abs(cell.x - x);
    const dy = Math.abs(cell.y - y);
    if (Math.max(dx, dy) <= 2) return true;
    if (dy === 0 && dx <= 4) return true;
    if (dx === 0 && dy <= 3) return true;
  }
  return false;
}

function linedUp(
  writes: readonly WfcPropCell[],
  writeAt: ReadonlyMap<number, number>,
  width: number,
  height: number,
  x: number,
  y: number,
  tile: number,
): boolean {
  for (const [dx, dy] of [[1, 0], [-1, 0], [2, 0], [-2, 0], [0, 1], [0, -1], [0, 2], [0, -2]] as const) {
    const nx = x + dx;
    const ny = y + dy;
    if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
    const previous = writeAt.get(ny * width + nx);
    if (previous !== undefined && writes[previous]?.tile === tile) return true;
  }
  return false;
}

function centersNear(x: number, y: number, writes: readonly WfcPropCell[], gap: number): boolean {
  for (const cell of writes) {
    if (Math.abs(cell.x - x) + Math.abs(cell.y - y) < gap) return true;
  }
  return false;
}

function edgeDistance(x: number, y: number, width: number, height: number): number {
  return Math.min(x, y, width - 1 - x, height - 1 - y);
}

function hash01(x: number, y: number, seed: number): number {
  let n = (Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(seed, 1442695041)) >>> 0;
  n = (n ^ (n >>> 13)) >>> 0;
  n = Math.imul(n, 1274126177) >>> 0;
  return (n >>> 8) / 16777216;
}

function smooth(x: number, y: number, seed: number, scale: number): number {
  const x0 = Math.floor(x / scale);
  const y0 = Math.floor(y / scale);
  const fx = (x - x0 * scale) / scale;
  const fy = (y - y0 * scale) / scale;
  const sx = fx * fx * (3 - 2 * fx);
  const sy = fy * fy * (3 - 2 * fy);
  const sample = (ix: number, iy: number) => hash01(ix, iy, seed);
  const a = sample(x0, y0) * (1 - sx) + sample(x0 + 1, y0) * sx;
  const b = sample(x0, y0 + 1) * (1 - sx) + sample(x0 + 1, y0 + 1) * sx;
  return a * (1 - sy) + b * sy;
}

function shuffle<T>(values: T[], rng: () => number): void {
  for (let index = values.length - 1; index > 0; index -= 1) {
    const swap = Math.floor(rng() * (index + 1));
    const next = values[swap] as T;
    values[swap] = values[index] as T;
    values[index] = next;
  }
}
