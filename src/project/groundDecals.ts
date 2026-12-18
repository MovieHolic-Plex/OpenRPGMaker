/**
 * B-Option Hybrid Free-Pixel Ground Decals (`map.groundDecals`).
 *
 * Gameplay movement, collision, events, and autotiles remain 100% on the 16×16 tile grid,
 * while non-blocking visual ground details (weathered slabs, wildflowers, grass tufts,
 * floor vents, floor medallions, cracks, puddles, petals, etc.) render at free pixel
 * coordinates `(x, y)` directly between floor layers (1-2) and characters/upper layers (3-4).
 */
export interface GroundDecal {
  id: string;
  /** Sprite id inside `GROUND_DECAL_CATALOG` (e.g. "decal-ancient-slabs"). */
  decalId: string;
  /** Free-pixel world X of top-left corner (native map pixels, not snapped to 16px). */
  x: number;
  /** Free-pixel world Y of top-left corner (native map pixels, not snapped to 16px). */
  y: number;
  flipX?: boolean;
  flipY?: boolean;
  /** Opacity in [0.1, 1.0]. Defaults to 1.0. */
  alpha?: number;
  /** Optional sort tie-breaker within the ground decal layer. */
  zOrder?: number;
}

export type GroundDecalCategory =
  | "meadow"
  | "road"
  | "dungeon"
  | "interior"
  | "eastern"
  | "wilderness"
  | "modern"
  | "scifi";

export interface GroundDecalDef {
  readonly id: string;
  readonly category: GroundDecalCategory;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
  /** Frame rectangle inside `/assets/generated/decals/ground_decals.png`. */
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  /** Suggested default opacity (e.g. 0.9 for subtle puddle/stain). */
  readonly defaultAlpha?: number;
}

const DEFAULT_TILE_PX = 16;

export function normalizeGroundDecals(
  value: unknown,
  mapWidthCells: number,
  mapHeightCells: number,
  tileSize = DEFAULT_TILE_PX,
): GroundDecal[] | undefined {
  if (!Array.isArray(value) || value.length === 0) return undefined;
  const maxW = Math.max(tileSize, mapWidthCells * tileSize);
  const maxH = Math.max(tileSize, mapHeightCells * tileSize);
  const seen = new Set<string>();
  const out: GroundDecal[] = [];
  for (const raw of value) {
    if (!raw || typeof raw !== "object") continue;
    const r = raw as Record<string, unknown>;
    const id = typeof r.id === "string" ? r.id.trim() : "";
    const decalId = typeof r.decalId === "string" ? r.decalId.trim() : "";
    if (!id || !decalId || seen.has(id)) continue;
    if (typeof r.x !== "number" || !Number.isFinite(r.x) || typeof r.y !== "number" || !Number.isFinite(r.y)) continue;
    const x = Math.round(r.x);
    const y = Math.round(r.y);
    // Allow slight overhang (-64..maxW+32) for edge-bleeding decals, reject wildly out-of-bounds.
    if (x < -64 || y < -64 || x > maxW + 32 || y > maxH + 32) continue;
    seen.add(id);
    const decal: GroundDecal = { id, decalId, x, y };
    if (r.flipX === true) decal.flipX = true;
    if (r.flipY === true) decal.flipY = true;
    if (typeof r.alpha === "number" && Number.isFinite(r.alpha) && r.alpha < 1) {
      decal.alpha = Math.max(0.1, Math.min(1, Math.round(r.alpha * 100) / 100));
    }
    if (typeof r.zOrder === "number" && Number.isFinite(r.zOrder) && r.zOrder !== 0) {
      decal.zOrder = Math.round(r.zOrder);
    }
    out.push(decal);
  }
  return out.length > 0 ? out : undefined;
}

export function cloneGroundDecals(decals: readonly GroundDecal[]): GroundDecal[] {
  return decals.map((d) => ({ ...d }));
}

/**
 * Remaps free-pixel decals across map resize/shift/crop by mapping each decal's
 * anchor tile cell `(floor(x/tileSize), floor(y/tileSize))` and preserving its
 * exact sub-tile pixel offset `(x mod tileSize, y mod tileSize)`.
 */
export function remapGroundDecals(
  decals: readonly GroundDecal[],
  sourceWidthCells: number,
  targetWidthCells: number,
  targetHeightCells: number,
  sourceIndex: (targetIndex: number) => number,
  tileSize = DEFAULT_TILE_PX,
): GroundDecal[] {
  if (decals.length === 0 || sourceWidthCells <= 0) return [];
  const totalTarget = targetWidthCells * targetHeightCells;
  const fromToTarget = new Map<number, number>();
  for (let t = 0; t < totalTarget; t += 1) {
    const from = sourceIndex(t);
    if (from >= 0) fromToTarget.set(from, t);
  }
  const out: GroundDecal[] = [];
  for (const d of decals) {
    const scx = Math.floor(d.x / tileSize);
    const scy = Math.floor(d.y / tileSize);
    if (scx < 0 || scy < 0 || scx >= sourceWidthCells) continue;
    const tIdx = fromToTarget.get(scy * sourceWidthCells + scx);
    if (tIdx === undefined) continue;
    const tcx = tIdx % targetWidthCells;
    const tcy = Math.floor(tIdx / targetWidthCells);
    const subX = d.x - scx * tileSize;
    const subY = d.y - scy * tileSize;
    out.push({
      ...d,
      x: tcx * tileSize + subX,
      y: tcy * tileSize + subY,
    });
  }
  return out;
}

/** Fast structural signature for PlayScene tile-layer cache invalidation. */
export function groundDecalsSignature(decals: readonly GroundDecal[] | undefined): string {
  if (!decals || decals.length === 0) return "";
  return decals
    .map((d) => `${d.id}:${d.decalId}@${d.x},${d.y}:${d.flipX ? 1 : 0}${d.flipY ? 1 : 0}:${d.alpha ?? 1}:${d.zOrder ?? 0}`)
    .join("|");
}

export interface ScatterGroundDecalsOptions {
  /** Allowed decal definitions to draw from. */
  readonly candidates: readonly GroundDecalDef[];
  /** Target region in tile cells (inclusive start, exclusive end). */
  readonly x0: number;
  readonly y0: number;
  readonly x1: number;
  readonly y1: number;
  /** Optional cell walkability predicate (returns true when a tile cell can receive a decal). */
  readonly isEligibleCell?: (cellX: number, cellY: number) => boolean;
  /** Minimum center-to-center spacing in native pixels (blue-noise breathing room). Default 44. */
  readonly minSpacingPx?: number;
  /** Maximum number of decals to place. Default derived from area & spacing. */
  readonly maxCount?: number;
  /** Deterministic seed. Default 1. */
  readonly seed?: number;
  /** Existing decals to avoid overlapping. */
  readonly existing?: readonly GroundDecal[];
  readonly tileSize?: number;
  readonly idPrefix?: string;
}

function detRand(state: { s: number }): number {
  state.s = (Math.imul(state.s, 1664525) + 1013904223) >>> 0;
  return state.s / 4294967296;
}

/**
 * StarCraft / Chrono Trigger style stratified blue-noise free-pixel scatterer.
 * Guarantees generous breathing room, zero wallpaper grid alignment, no overlapping decals,
 * and strict respect for eligible walkable ground cells.
 */
export function scatterGroundDecals(opts: ScatterGroundDecalsOptions): GroundDecal[] {
  const { candidates, x0, y0, x1, y1, isEligibleCell } = opts;
  if (candidates.length === 0 || x1 <= x0 || y1 <= y0) return [];
  const tileSize = opts.tileSize ?? DEFAULT_TILE_PX;
  const minSpacing = Math.max(16, opts.minSpacingPx ?? 48);
  const minSpacingSq = minSpacing * minSpacing;
  const state = { s: ((opts.seed ?? 1) ^ 0x9e3779b9) >>> 0 };
  const areaPx = (x1 - x0) * tileSize * (y1 - y0) * tileSize;
  const maxCount = opts.maxCount ?? Math.max(1, Math.min(80, Math.floor(areaPx / (minSpacing * minSpacing * 2.1))));
  const prefix = opts.idPrefix ?? "gd";

  const placedCenters: Array<{ cx: number; cy: number; rx: number; ry: number }> = [];
  for (const ex of opts.existing ?? []) {
    const def = candidates.find((c) => c.id === ex.decalId);
    const w = def?.w ?? 32;
    const h = def?.h ?? 24;
    placedCenters.push({ cx: ex.x + w / 2, cy: ex.y + h / 2, rx: w / 2, ry: h / 2 });
  }

  const out: GroundDecal[] = [];
  // Stratified jittered grid cells (blue-noise spacing, NOT 16px-aligned!)
  const stridePx = Math.max(24, Math.round(minSpacing * 0.92));
  const rx0 = x0 * tileSize;
  const ry0 = y0 * tileSize;
  const rx1 = x1 * tileSize;
  const ry1 = y1 * tileSize;

  const slots: Array<{ bx: number; by: number }> = [];
  for (let by = ry0; by < ry1; by += stridePx) {
    for (let bx = rx0; bx < rx1; bx += stridePx) {
      slots.push({ bx, by });
    }
  }
  // Fisher-Yates shuffle deterministically
  for (let i = slots.length - 1; i > 0; i -= 1) {
    const j = Math.floor(detRand(state) * (i + 1));
    const tmp = slots[i]!;
    slots[i] = slots[j]!;
    slots[j] = tmp;
  }

  for (const slot of slots) {
    if (out.length >= maxCount) break;
    const def = candidates[Math.floor(detRand(state) * candidates.length)]!;
    const px = Math.round(slot.bx + detRand(state) * Math.max(1, stridePx - 8));
    const py = Math.round(slot.by + detRand(state) * Math.max(1, stridePx - 8));
    if (px < rx0 + 2 || py < ry0 + 2 || px + def.w > rx1 - 2 || py + def.h > ry1 - 2) continue;

    // Verify every tile cell touched by the decal footprint is eligible
    if (isEligibleCell) {
      const c0 = Math.floor(px / tileSize);
      const r0 = Math.floor(py / tileSize);
      const c1 = Math.floor((px + def.w - 1) / tileSize);
      const r1 = Math.floor((py + def.h - 1) / tileSize);
      let ok = true;
      for (let cy = r0; cy <= r1 && ok; cy += 1) {
        for (let cx = c0; cx <= c1; cx += 1) {
          if (!isEligibleCell(cx, cy)) { ok = false; break; }
        }
      }
      if (!ok) continue;
    }

    const cx = px + def.w / 2;
    const cy = py + def.h / 2;
    let overlaps = false;
    for (const other of placedCenters) {
      const dx = cx - other.cx;
      const dy = cy - other.cy;
      const minBoxX = def.w / 2 + other.rx + 6;
      const minBoxY = def.h / 2 + other.ry + 6;
      if ((Math.abs(dx) < minBoxX && Math.abs(dy) < minBoxY) || dx * dx + dy * dy < minSpacingSq) {
        overlaps = true;
        break;
      }
    }
    if (overlaps) continue;

    placedCenters.push({ cx, cy, rx: def.w / 2, ry: def.h / 2 });
    const decal: GroundDecal = {
      id: `${prefix}_${out.length + 1}_${px}_${py}`,
      decalId: def.id,
      x: px,
      y: py,
    };
    if (detRand(state) < 0.5) decal.flipX = true;
    if (def.defaultAlpha !== undefined && def.defaultAlpha < 1) decal.alpha = def.defaultAlpha;
    out.push(decal);
  }
  return out;
}
