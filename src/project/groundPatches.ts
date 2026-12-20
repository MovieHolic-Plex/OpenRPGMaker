/**
 * Track B: Organic Free-Pixel Ground Paths & Clearings (`map.groundPatches`).
 *
 * Eliminates 16×16 stair-step autotile seams on curved trails, footpaths, clearings,
 * ruin patches, and plaza inlays while keeping 100% of gameplay movement & collision
 * on the 16×16 tile grid. Renders at depth 15,000 (above base floor 0, below macro
 * groundTintZones 25,000, groundDecals 50,000, and characters 100k+).
 */
import groundPatchSurfaceCatalogJson from "@/assets/groundPatchSurfaceCatalog.json";
import { parseHexRgb } from "@/project/groundTintZones";

export interface GroundPatchSurfaceDef {
  readonly id: string;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly rimColor: string;
  readonly rimBlend: number;
  readonly edgeRoughness: number;
}

export const GROUND_PATCH_SURFACE_ATLAS_PATH: string = groundPatchSurfaceCatalogJson.imagePath;
export const GROUND_PATCH_SURFACE_ATLAS_WIDTH: number = groundPatchSurfaceCatalogJson.atlasWidth;
export const GROUND_PATCH_SURFACE_ATLAS_HEIGHT: number = groundPatchSurfaceCatalogJson.atlasHeight;
export const GROUND_PATCH_SURFACE_CATALOG: readonly GroundPatchSurfaceDef[] =
  groundPatchSurfaceCatalogJson.surfaces as readonly GroundPatchSurfaceDef[];

const SURFACE_BY_ID = new Map<string, GroundPatchSurfaceDef>(
  GROUND_PATCH_SURFACE_CATALOG.map((s) => [s.id, s]),
);

export function getGroundPatchSurface(id: string): GroundPatchSurfaceDef | undefined {
  return SURFACE_BY_ID.get(id);
}

export function resolveGroundPatchSurface(query: string): GroundPatchSurfaceDef | undefined {
  const q = query.trim().toLowerCase();
  if (!q) return undefined;
  const exact = SURFACE_BY_ID.get(q);
  if (exact) return exact;
  for (const s of GROUND_PATCH_SURFACE_CATALOG) {
    if (
      s.ko.toLowerCase() === q
      || s.en.toLowerCase() === q
      || s.aliases.some((a) => a.toLowerCase() === q)
    ) {
      return s;
    }
  }
  for (const s of GROUND_PATCH_SURFACE_CATALOG) {
    if (
      s.id.includes(q)
      || s.ko.toLowerCase().includes(q)
      || s.en.toLowerCase().includes(q)
      || s.aliases.some((a) => a.toLowerCase().includes(q))
    ) {
      return s;
    }
  }
  return undefined;
}

export interface GroundPatchPoint {
  readonly x: number;
  readonly y: number;
}

interface GroundPatchBase {
  id: string;
  /** Surface id from `GROUND_PATCH_SURFACE_CATALOG` (e.g. "dirt-road", "cobble-walk"). */
  surfaceId: string;
  /** Edge organic roughness in [0, 1.5]. Defaults to surface catalog value. */
  edgeRoughness?: number;
  /** Optional override for 1px contact border color ("#rrggbb"). */
  rimColor?: string;
  /** Optional 1px contact border blend factor in [0, 0.6]. */
  rimBlend?: number;
  /** Deterministic organic wobble seed. */
  seed?: number;
  /** Optional sort tie-breaker within the ground patch layer. */
  zOrder?: number;
}

export interface GroundPatchPath extends GroundPatchBase {
  kind: "path";
  /** Free-pixel polyline control points (at least 2). */
  points: GroundPatchPoint[];
  /** Half-width in native map pixels (8..64). */
  width: number;
}

export interface GroundPatchBlob extends GroundPatchBase {
  kind: "blob";
  /** Center X in native map pixels. */
  x: number;
  /** Center Y in native map pixels. */
  y: number;
  /** Horizontal radius in native map pixels (14..260). */
  rx: number;
  /** Vertical radius in native map pixels (14..260). */
  ry: number;
}

export type GroundPatch = GroundPatchPath | GroundPatchBlob;

const HEX_COLOR_RE = /^#[0-9a-fA-F]{6}$/;
const DEFAULT_TILE_PX = 16;

export function normalizeGroundPatches(
  value: unknown,
  mapWidthCells: number,
  mapHeightCells: number,
  tileSize = DEFAULT_TILE_PX,
): GroundPatch[] | undefined {
  if (!Array.isArray(value) || value.length === 0) return undefined;
  const maxW = Math.max(tileSize, mapWidthCells * tileSize);
  const maxH = Math.max(tileSize, mapHeightCells * tileSize);
  const seen = new Set<string>();
  const out: GroundPatch[] = [];

  for (const raw of value) {
    if (!raw || typeof raw !== "object") continue;
    const r = raw as Record<string, unknown>;
    const id = typeof r.id === "string" ? r.id.trim() : "";
    const surfaceId = typeof r.surfaceId === "string" ? r.surfaceId.trim() : "";
    if (!id || !surfaceId || seen.has(id) || !SURFACE_BY_ID.has(surfaceId)) continue;

    const baseExtra: Partial<GroundPatchBase> = {};
    if (typeof r.edgeRoughness === "number" && Number.isFinite(r.edgeRoughness)) {
      baseExtra.edgeRoughness = Math.max(0, Math.min(1.5, Math.round(r.edgeRoughness * 100) / 100));
    }
    if (typeof r.rimColor === "string" && HEX_COLOR_RE.test(r.rimColor.trim())) {
      baseExtra.rimColor = r.rimColor.trim().toLowerCase();
    }
    if (typeof r.rimBlend === "number" && Number.isFinite(r.rimBlend)) {
      baseExtra.rimBlend = Math.max(0, Math.min(0.6, Math.round(r.rimBlend * 100) / 100));
    }
    if (typeof r.seed === "number" && Number.isFinite(r.seed) && r.seed !== 0) {
      baseExtra.seed = Math.round(r.seed);
    }
    if (typeof r.zOrder === "number" && Number.isFinite(r.zOrder) && r.zOrder !== 0) {
      baseExtra.zOrder = Math.round(r.zOrder);
    }

    if (r.kind === "path") {
      if (!Array.isArray(r.points) || r.points.length < 2) continue;
      if (typeof r.width !== "number" || !Number.isFinite(r.width)) continue;
      const pts: GroundPatchPoint[] = [];
      for (const p of r.points) {
        if (!p || typeof p !== "object") continue;
        const pr = p as Record<string, unknown>;
        if (typeof pr.x !== "number" || !Number.isFinite(pr.x) || typeof pr.y !== "number" || !Number.isFinite(pr.y)) continue;
        pts.push({ x: Math.round(pr.x), y: Math.round(pr.y) });
      }
      if (pts.length < 2) continue;
      const width = Math.max(8, Math.min(64, Math.round(r.width)));
      const inBounds = pts.some((p) => p.x >= -width - 32 && p.x <= maxW + width + 32 && p.y >= -width - 32 && p.y <= maxH + width + 32);
      if (!inBounds) continue;
      seen.add(id);
      out.push({ kind: "path", id, surfaceId, points: pts, width, ...baseExtra });
    } else if (r.kind === "blob") {
      if (
        typeof r.x !== "number" || !Number.isFinite(r.x)
        || typeof r.y !== "number" || !Number.isFinite(r.y)
        || typeof r.rx !== "number" || !Number.isFinite(r.rx)
        || typeof r.ry !== "number" || !Number.isFinite(r.ry)
      ) continue;
      const x = Math.round(r.x);
      const y = Math.round(r.y);
      const rx = Math.max(14, Math.min(260, Math.round(r.rx)));
      const ry = Math.max(14, Math.min(260, Math.round(r.ry)));
      if (x + rx < -32 || y + ry < -32 || x - rx > maxW + 32 || y - ry > maxH + 32) continue;
      seen.add(id);
      out.push({ kind: "blob", id, surfaceId, x, y, rx, ry, ...baseExtra });
    }
  }
  return out.length > 0 ? out : undefined;
}

export function cloneGroundPatches(patches: readonly GroundPatch[]): GroundPatch[] {
  return patches.map((p) =>
    p.kind === "path"
      ? { ...p, points: p.points.map((pt) => ({ ...pt })) }
      : { ...p },
  );
}

/**
 * Remaps organic ground paths & blobs across map resize/shift/crop by translating
 * their native pixel coordinates according to the tile grid shift.
 */
export function remapGroundPatches(
  patches: readonly GroundPatch[],
  sourceWidthCells: number,
  targetWidthCells: number,
  targetHeightCells: number,
  sourceIndex: (targetIndex: number) => number,
  tileSize = DEFAULT_TILE_PX,
): GroundPatch[] {
  if (patches.length === 0 || sourceWidthCells <= 0) return [];
  const totalTarget = targetWidthCells * targetHeightCells;
  let dxPx: number | null = null;
  let dyPx: number | null = null;
  for (let t = 0; t < totalTarget; t += 1) {
    const from = sourceIndex(t);
    if (from < 0) continue;
    dxPx = ((t % targetWidthCells) - (from % sourceWidthCells)) * tileSize;
    dyPx = (Math.floor(t / targetWidthCells) - Math.floor(from / sourceWidthCells)) * tileSize;
    break;
  }
  if (dxPx === null || dyPx === null) return [];
  const maxW = targetWidthCells * tileSize;
  const maxH = targetHeightCells * tileSize;
  const out: GroundPatch[] = [];
  for (const p of patches) {
    if (p.kind === "path") {
      const pts = p.points.map((pt) => ({ x: pt.x + dxPx!, y: pt.y + dyPx! }));
      const inBounds = pts.some((pt) => pt.x >= -p.width - 32 && pt.x <= maxW + p.width + 32 && pt.y >= -p.width - 32 && pt.y <= maxH + p.width + 32);
      if (inBounds) out.push({ ...p, points: pts });
    } else {
      const nx = p.x + dxPx;
      const ny = p.y + dyPx;
      if (nx + p.rx >= -32 && ny + p.ry >= -32 && nx - p.rx <= maxW + 32 && ny - p.ry <= maxH + 32) {
        out.push({ ...p, x: nx, y: ny });
      }
    }
  }
  return out;
}

export function groundPatchesSignature(patches: readonly GroundPatch[] | undefined): string {
  if (!patches || patches.length === 0) return "";
  return patches
    .map((p) => {
      const common = `${p.id}:${p.surfaceId}:${p.edgeRoughness ?? ""}:${p.rimColor ?? ""}:${p.rimBlend ?? ""}:${p.seed ?? 0}:${p.zOrder ?? 0}`;
      if (p.kind === "path") {
        return `P:${common}:${p.width}:${p.points.map((pt) => `${pt.x},${pt.y}`).join(";")}`;
      }
      return `B:${common}:${p.x},${p.y},${p.rx},${p.ry}`;
    })
    .join("|");
}

function hash2(x: number, y: number, seed: number): number {
  let h = (Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(seed, 1442695041)) >>> 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177) >>> 0;
  return ((h ^ (h >>> 16)) & 0xffff) / 65535;
}

function smoothNoise(x: number, y: number, scale: number, seed: number): number {
  const fx = x / scale;
  const fy = y / scale;
  const ix = Math.floor(fx);
  const iy = Math.floor(fy);
  let tx = fx - ix;
  let ty = fy - iy;
  tx = tx * tx * (3 - 2 * tx);
  ty = ty * ty * (3 - 2 * ty);
  const a = hash2(ix, iy, seed);
  const b = hash2(ix + 1, iy, seed);
  const c = hash2(ix, iy + 1, seed);
  const d = hash2(ix + 1, iy + 1, seed);
  return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty;
}

function distToPolyline(x: number, y: number, points: readonly GroundPatchPoint[]): number {
  let minD = Number.POSITIVE_INFINITY;
  for (let i = 0; i < points.length - 1; i += 1) {
    const a = points[i]!;
    const b = points[i + 1]!;
    const vx = b.x - a.x;
    const vy = b.y - a.y;
    const l2 = vx * vx + vy * vy;
    const t = l2 > 1e-5 ? Math.max(0, Math.min(1, ((x - a.x) * vx + (y - a.y) * vy) / l2)) : 0;
    const px = a.x + t * vx;
    const py = a.y + t * vy;
    const d = Math.hypot(x - px, y - py);
    if (d < minD) minD = d;
  }
  return minD;
}

/**
 * Pure 1:1 native-pixel RGBA rasterizer for `GroundPatch[]`.
 *
 * Uses crisp organic tufted/pebbled pixel silhouettes (ZERO checkerboard noise,
 * ZERO 16px stair-steps), seamless 64×64 surface sampling from `atlasData`,
 * and subtle 1px natural contact-rim shading along the outer edge.
 */
export function rasterizeGroundPatches(
  patches: readonly GroundPatch[],
  widthPx: number,
  heightPx: number,
  atlasData: Uint8ClampedArray,
  atlasWidth: number,
  atlasHeight: number,
): { readonly width: number; readonly height: number; readonly data: Uint8ClampedArray } {
  const w = Math.max(1, Math.round(widthPx));
  const h = Math.max(1, Math.round(heightPx));
  const data = new Uint8ClampedArray(w * h * 4);
  if (patches.length === 0 || atlasWidth <= 0 || atlasHeight <= 0) {
    return { width: w, height: h, data };
  }

  const ordered = patches
    .map((patch, index) => ({ patch, index }))
    .sort((a, b) => ((a.patch.zOrder ?? 0) - (b.patch.zOrder ?? 0)) || (a.index - b.index));

  for (let oi = 0; oi < ordered.length; oi += 1) {
    const patch = ordered[oi]!.patch;
    const surf = SURFACE_BY_ID.get(patch.surfaceId);
    if (!surf) continue;
    const rough = patch.edgeRoughness ?? surf.edgeRoughness;
    const seed = patch.seed ?? (oi + 1) * 13;
    const [rimR, rimG, rimB] = parseHexRgb(patch.rimColor ?? surf.rimColor);
    const rimBlend = patch.rimBlend ?? surf.rimBlend;
    const invRim = 1 - rimBlend;

    // Tight bounding box to avoid scanning empty areas on large maps
    const pad = Math.ceil(12 * Math.max(0.5, rough)) + 4;
    let x0: number;
    let y0: number;
    let x1: number;
    let y1: number;

    if (patch.kind === "path") {
      let minX = Number.POSITIVE_INFINITY;
      let maxX = Number.NEGATIVE_INFINITY;
      let minY = Number.POSITIVE_INFINITY;
      let maxY = Number.NEGATIVE_INFINITY;
      for (const pt of patch.points) {
        if (pt.x < minX) minX = pt.x;
        if (pt.x > maxX) maxX = pt.x;
        if (pt.y < minY) minY = pt.y;
        if (pt.y > maxY) maxY = pt.y;
      }
      const rPad = patch.width + pad;
      x0 = Math.max(0, Math.floor(minX - rPad));
      x1 = Math.min(w - 1, Math.ceil(maxX + rPad));
      y0 = Math.max(0, Math.floor(minY - rPad));
      y1 = Math.min(h - 1, Math.ceil(maxY + rPad));
    } else {
      x0 = Math.max(0, Math.floor(patch.x - patch.rx - pad));
      x1 = Math.min(w - 1, Math.ceil(patch.x + patch.rx + pad));
      y0 = Math.max(0, Math.floor(patch.y - patch.ry - pad));
      y1 = Math.min(h - 1, Math.ceil(patch.y + patch.ry + pad));
    }

    if (x1 < x0 || y1 < y0) continue;
    const bw = x1 - x0 + 1;
    const bh = y1 - y0 + 1;
    const mask = new Uint8Array(bw * bh);

    // Pass 1: crisp organic silhouette mask (zero checkerboard!)
    for (let y = y0; y <= y1; y += 1) {
      const rowOff = (y - y0) * bw;
      for (let x = x0; x <= x1; x += 1) {
        const n =
          (smoothNoise(x, y, 7.0, seed) - 0.5) * 9.0 * rough
          + (smoothNoise(x, y, 3.0, seed + 5) - 0.5) * 3.5 * rough;
        if (patch.kind === "path") {
          const d = distToPolyline(x, y, patch.points);
          if (d + n < patch.width) mask[rowOff + (x - x0)] = 1;
        } else {
          const dx = (x - patch.x) / patch.rx;
          const dy = (y - patch.y) / patch.ry;
          const avgR = (patch.rx + patch.ry) * 0.5;
          const dPx = Math.hypot(dx, dy) * avgR;
          if (dPx + n < avgR) mask[rowOff + (x - x0)] = 1;
        }
      }
    }

    // Pass 2: sample seamless 64×64 surface + subtle 1px natural contact rim
    for (let y = y0; y <= y1; y += 1) {
      const ly = y - y0;
      const rowOff = ly * bw;
      const sy = surf.y + (y % surf.h);
      for (let x = x0; x <= x1; x += 1) {
        const lx = x - x0;
        if (!mask[rowOff + lx]) continue;

        const isRim =
          rimBlend > 0
          && (
            (ly > 0 && !mask[(ly - 1) * bw + lx])
            || (ly < bh - 1 && !mask[(ly + 1) * bw + lx])
            || (lx > 0 && !mask[rowOff + lx - 1])
            || (lx < bw - 1 && !mask[rowOff + lx + 1])
          );

        const sx = surf.x + (x % surf.w);
        const sIdx = (sy * atlasWidth + sx) * 4;
        let sr = atlasData[sIdx]!;
        let sg = atlasData[sIdx + 1]!;
        let sb = atlasData[sIdx + 2]!;
        if (isRim) {
          sr = Math.round(sr * invRim + rimR * rimBlend);
          sg = Math.round(sg * invRim + rimG * rimBlend);
          sb = Math.round(sb * invRim + rimB * rimBlend);
        }
        const dIdx = (y * w + x) * 4;
        data[dIdx] = sr;
        data[dIdx + 1] = sg;
        data[dIdx + 2] = sb;
        data[dIdx + 3] = 255;
      }
    }
  }

  return { width: w, height: h, data };
}
