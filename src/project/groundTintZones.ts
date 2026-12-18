/**
 * Track A: Macro Ground Light / Shade / Moisture / Wear Tint Zones (`map.groundTintZones`).
 *
 * Breaks 16×16 tile wallpaper repetition across wide floors WITHOUT changing gameplay grid,
 * collision, or character contrast. Renders strictly above floor layers (depth 0) and below
 * free-pixel ground decals (50k), characters (100k–200k), and upper layers (250k).
 */

export type GroundTintPreset =
  | "sunlit-glade"
  | "tree-shade"
  | "damp-crypt"
  | "moss-patina"
  | "worn-stone"
  | "warm-hearth"
  | "desert-heat"
  | "frost-chill"
  | "urban-oil"
  | "neon-ambient";

export type GroundTintBiome =
  | "meadow"
  | "road"
  | "dungeon"
  | "interior"
  | "eastern"
  | "wilderness"
  | "modern"
  | "scifi";

export interface GroundTintZone {
  id: string;
  /** Center X in native map pixels (free pixel coordinate, not snapped to 16px). */
  x: number;
  /** Center Y in native map pixels. */
  y: number;
  /** Horizontal radius in native map pixels (24..384). */
  rx: number;
  /** Vertical radius in native map pixels (24..384). */
  ry: number;
  /** Hex RGB color "#rrggbb". */
  color: string;
  /** Peak blend opacity in [0.04, 0.45]. */
  alpha: number;
  /** Optional semantic preset tag. */
  preset?: GroundTintPreset;
  /** Deterministic organic edge wobble seed. */
  seed?: number;
}

export interface GroundTintPresetSpec {
  readonly preset: GroundTintPreset;
  readonly ko: string;
  readonly en: string;
  readonly color: string;
  readonly defaultAlpha: number;
}

export const GROUND_TINT_PRESETS: Readonly<Record<GroundTintPreset, GroundTintPresetSpec>> = {
  "sunlit-glade": { preset: "sunlit-glade", ko: "햇살 초원", en: "Sunlit Glade", color: "#bad660", defaultAlpha: 0.22 },
  "tree-shade": { preset: "tree-shade", ko: "수목 그늘", en: "Tree Shade", color: "#2a4e3a", defaultAlpha: 0.24 },
  "damp-crypt": { preset: "damp-crypt", ko: "축축한 지하 그늘", en: "Damp Crypt", color: "#222638", defaultAlpha: 0.32 },
  "moss-patina": { preset: "moss-patina", ko: "이끼 습기", en: "Moss Patina", color: "#42664a", defaultAlpha: 0.24 },
  "worn-stone": { preset: "worn-stone", ko: "닳은 석판 밝힘", en: "Worn Stone", color: "#949098", defaultAlpha: 0.18 },
  "warm-hearth": { preset: "warm-hearth", ko: "따뜻한 실내광", en: "Warm Hearth", color: "#c89658", defaultAlpha: 0.18 },
  "desert-heat": { preset: "desert-heat", ko: "사막 열기 음영", en: "Desert Heat", color: "#b67c44", defaultAlpha: 0.20 },
  "frost-chill": { preset: "frost-chill", ko: "설원 한기", en: "Frost Chill", color: "#58789e", defaultAlpha: 0.22 },
  "urban-oil": { preset: "urban-oil", ko: "아스팔트 노면 음영", en: "Urban Oil", color: "#242834", defaultAlpha: 0.26 },
  "neon-ambient": { preset: "neon-ambient", ko: "사이버 잔광", en: "Neon Ambient", color: "#3e7888", defaultAlpha: 0.22 },
};

const HEX_COLOR_RE = /^#[0-9a-fA-F]{6}$/;
const DEFAULT_TILE_PX = 16;

export function parseHexRgb(hex: string): [number, number, number] {
  const clean = HEX_COLOR_RE.test(hex) ? hex.slice(1) : "384050";
  return [
    parseInt(clean.slice(0, 2), 16),
    parseInt(clean.slice(2, 4), 16),
    parseInt(clean.slice(4, 6), 16),
  ];
}

export function normalizeGroundTintZones(
  value: unknown,
  mapWidthCells: number,
  mapHeightCells: number,
  tileSize = DEFAULT_TILE_PX,
): GroundTintZone[] | undefined {
  if (!Array.isArray(value) || value.length === 0) return undefined;
  const maxW = Math.max(tileSize, mapWidthCells * tileSize);
  const maxH = Math.max(tileSize, mapHeightCells * tileSize);
  const seen = new Set<string>();
  const out: GroundTintZone[] = [];

  for (const raw of value) {
    if (!raw || typeof raw !== "object") continue;
    const r = raw as Record<string, unknown>;
    const id = typeof r.id === "string" ? r.id.trim() : "";
    if (!id || seen.has(id)) continue;
    if (
      typeof r.x !== "number" || !Number.isFinite(r.x)
      || typeof r.y !== "number" || !Number.isFinite(r.y)
      || typeof r.rx !== "number" || !Number.isFinite(r.rx)
      || typeof r.ry !== "number" || !Number.isFinite(r.ry)
    ) continue;

    const x = Math.round(r.x);
    const y = Math.round(r.y);
    const rx = Math.max(24, Math.min(384, Math.round(r.rx)));
    const ry = Math.max(24, Math.min(384, Math.round(r.ry)));
    // Drop zones completely off-map (zero overlap with [0..maxW] x [0..maxH])
    if (x + rx < -32 || y + ry < -32 || x - rx > maxW + 32 || y - ry > maxH + 32) continue;

    const preset = typeof r.preset === "string" && r.preset in GROUND_TINT_PRESETS
      ? (r.preset as GroundTintPreset)
      : undefined;
    const rawColor = typeof r.color === "string" && HEX_COLOR_RE.test(r.color.trim())
      ? r.color.trim().toLowerCase()
      : (preset ? GROUND_TINT_PRESETS[preset].color : "#222638");
    const rawAlpha = typeof r.alpha === "number" && Number.isFinite(r.alpha)
      ? r.alpha
      : (preset ? GROUND_TINT_PRESETS[preset].defaultAlpha : 0.22);
    const alpha = Math.max(0.04, Math.min(0.45, Math.round(rawAlpha * 100) / 100));

    seen.add(id);
    const zone: GroundTintZone = { id, x, y, rx, ry, color: rawColor, alpha };
    if (preset) zone.preset = preset;
    if (typeof r.seed === "number" && Number.isFinite(r.seed) && r.seed !== 0) {
      zone.seed = Math.round(r.seed);
    }
    out.push(zone);
  }
  return out.length > 0 ? out : undefined;
}

export function cloneGroundTintZones(zones: readonly GroundTintZone[]): GroundTintZone[] {
  return zones.map((z) => ({ ...z }));
}

/**
 * Remaps macro tint zones across map resize/shift/crop by translating each zone's
 * anchor tile cell and keeping its exact sub-tile pixel offset.
 */
export function remapGroundTintZones(
  zones: readonly GroundTintZone[],
  sourceWidthCells: number,
  targetWidthCells: number,
  targetHeightCells: number,
  sourceIndex: (targetIndex: number) => number,
  tileSize = DEFAULT_TILE_PX,
): GroundTintZone[] {
  if (zones.length === 0 || sourceWidthCells <= 0) return [];
  const totalTarget = targetWidthCells * targetHeightCells;
  // Determine uniform grid offset from first valid mapped cell, falling back to exact cell lookup.
  const fromToTarget = new Map<number, number>();
  let dxCells: number | null = null;
  let dyCells: number | null = null;
  for (let t = 0; t < totalTarget; t += 1) {
    const from = sourceIndex(t);
    if (from < 0) continue;
    fromToTarget.set(from, t);
    if (dxCells === null) {
      dxCells = (t % targetWidthCells) - (from % sourceWidthCells);
      dyCells = Math.floor(t / targetWidthCells) - Math.floor(from / sourceWidthCells);
    }
  }
  const maxW = targetWidthCells * tileSize;
  const maxH = targetHeightCells * tileSize;
  const out: GroundTintZone[] = [];
  for (const z of zones) {
    const scx = Math.floor(z.x / tileSize);
    const scy = Math.floor(z.y / tileSize);
    const tIdx = scx >= 0 && scy >= 0 && scx < sourceWidthCells
      ? fromToTarget.get(scy * sourceWidthCells + scx)
      : undefined;
    let nx: number;
    let ny: number;
    if (tIdx !== undefined) {
      const tcx = tIdx % targetWidthCells;
      const tcy = Math.floor(tIdx / targetWidthCells);
      nx = tcx * tileSize + (z.x - scx * tileSize);
      ny = tcy * tileSize + (z.y - scy * tileSize);
    } else if (dxCells !== null && dyCells !== null) {
      // Corner-anchored zone whose center sat slightly outside the crop still translates cleanly
      nx = z.x + dxCells * tileSize;
      ny = z.y + dyCells * tileSize;
    } else {
      continue;
    }
    if (nx + z.rx < -32 || ny + z.ry < -32 || nx - z.rx > maxW + 32 || ny - z.ry > maxH + 32) continue;
    out.push({ ...z, x: nx, y: ny });
  }
  return out;
}

/** Fast deterministic signature for PlayScene/EditScene cache invalidation. */
export function groundTintZonesSignature(zones: readonly GroundTintZone[] | undefined): string {
  if (!zones || zones.length === 0) return "";
  return zones
    .map((z) => `${z.id}:${z.x},${z.y},${z.rx},${z.ry}:${z.color}:${z.alpha}:${z.seed ?? 0}`)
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

/**
 * Pure RGBA pixel-buffer rasterizer for `GroundTintZone[]`.
 * Uses low-frequency organic radius wobble + gently quantized smoothstep falloff
 * so macro zones stay crisp, cohesive, and free of checkerboard artifacts on pixel art.
 *
 * Output buffer is `width * height * 4` premultiplied-ready straight RGBA bytes (`Uint8ClampedArray`).
 */
export function rasterizeGroundTintZones(
  zones: readonly GroundTintZone[],
  widthPx: number,
  heightPx: number,
  scaleDivisor = 2,
): { readonly width: number; readonly height: number; readonly data: Uint8ClampedArray } {
  const div = Math.max(1, Math.min(4, Math.round(scaleDivisor)));
  const w = Math.max(1, Math.ceil(widthPx / div));
  const h = Math.max(1, Math.ceil(heightPx / div));
  const data = new Uint8ClampedArray(w * h * 4);

  for (let zi = 0; zi < zones.length; zi += 1) {
    const z = zones[zi]!;
    const [tr, tg, tb] = parseHexRgb(z.color);
    const seed = z.seed ?? (zi + 1) * 7;
    const cx = z.x / div;
    const cy = z.y / div;
    const rx = Math.max(8, z.rx / div);
    const ry = Math.max(8, z.ry / div);
    const margin = Math.ceil(Math.max(rx, ry) * 0.3);
    const x0 = Math.max(0, Math.floor(cx - rx - margin));
    const x1 = Math.min(w - 1, Math.ceil(cx + rx + margin));
    const y0 = Math.max(0, Math.floor(cy - ry - margin));
    const y1 = Math.min(h - 1, Math.ceil(cy + ry + margin));
    const noiseScale = 22 / div;

    for (let py = y0; py <= y1; py += 1) {
      const dy = (py - cy) / ry;
      for (let px = x0; px <= x1; px += 1) {
        const dx = (px - cx) / rx;
        const wob = (smoothNoise(px, py, noiseScale, seed) - 0.5) * 0.44;
        const dist = Math.hypot(dx, dy) + wob;
        if (dist >= 1) continue;
        let t = 1 - dist;
        t = t * t * (3 - 2 * t);
        // Gentle 6-level quantization keeps 16-bit painterly cohesion without harsh banding
        const q = Math.round(t * 6) / 6;
        const srcA = q * z.alpha;
        if (srcA <= 0.002) continue;

        const idx = (py * w + px) * 4;
        const dstA = data[idx + 3]! / 255;
        const outA = srcA + dstA * (1 - srcA);
        if (outA <= 0) continue;
        const inv = 1 / outA;
        data[idx] = Math.round((tr * srcA + data[idx]! * dstA * (1 - srcA)) * inv);
        data[idx + 1] = Math.round((tg * srcA + data[idx + 1]! * dstA * (1 - srcA)) * inv);
        data[idx + 2] = Math.round((tb * srcA + data[idx + 2]! * dstA * (1 - srcA)) * inv);
        data[idx + 3] = Math.min(255, Math.round(outA * 255));
      }
    }
  }

  return { width: w, height: h, data };
}

export interface GenerateGroundTintOptions {
  readonly biome: GroundTintBiome;
  readonly mapWidthCells: number;
  readonly mapHeightCells: number;
  readonly tileSize?: number;
  readonly seed?: number;
  readonly intensity?: number;
  readonly idPrefix?: string;
}

const BIOME_PALETTE_RECIPES: Readonly<Record<GroundTintBiome, readonly GroundTintPreset[]>> = {
  meadow: ["sunlit-glade", "tree-shade", "sunlit-glade", "tree-shade", "moss-patina"],
  road: ["sunlit-glade", "worn-stone", "tree-shade", "warm-hearth", "tree-shade"],
  dungeon: ["worn-stone", "damp-crypt", "damp-crypt", "moss-patina", "moss-patina"],
  interior: ["warm-hearth", "damp-crypt", "warm-hearth", "worn-stone", "damp-crypt"],
  eastern: ["sunlit-glade", "tree-shade", "moss-patina", "warm-hearth", "tree-shade"],
  wilderness: ["desert-heat", "frost-chill", "damp-crypt", "worn-stone", "desert-heat"],
  modern: ["urban-oil", "worn-stone", "urban-oil", "damp-crypt", "worn-stone"],
  scifi: ["neon-ambient", "damp-crypt", "neon-ambient", "urban-oil", "worn-stone"],
};

function detRand(state: { s: number }): number {
  state.s = (Math.imul(state.s, 1664525) + 1013904223) >>> 0;
  return state.s / 4294967296;
}

/**
 * Deterministically distributes broad, non-repetitive macro light/shade/moisture zones
 * tailored to the biome and map dimensions. Always leaves spacious open breathing room.
 */
export function generateGroundTintZones(opts: GenerateGroundTintOptions): GroundTintZone[] {
  const tileSize = opts.tileSize ?? DEFAULT_TILE_PX;
  const wPx = Math.max(64, opts.mapWidthCells * tileSize);
  const hPx = Math.max(64, opts.mapHeightCells * tileSize);
  const intensity = Math.max(0.4, Math.min(1.4, opts.intensity ?? 1.0));
  const prefix = opts.idPrefix ?? `gt_${opts.biome}`;
  const state = { s: ((opts.seed ?? 1) ^ 0x7f4a7c15) >>> 0 };
  const recipe = BIOME_PALETTE_RECIPES[opts.biome];

  // Scale zone count smoothly with map area: ~5 zones for 20x12, up to 14 for large 60x40 maps
  const areaTiles = Math.max(1, opts.mapWidthCells * opts.mapHeightCells);
  const count = Math.max(4, Math.min(14, Math.round(areaTiles / 55) + 2));

  // Stratified macro cells so zones cover distinct regions rather than clumping
  const cols = Math.max(2, Math.round(Math.sqrt(count * (wPx / hPx))));
  const rows = Math.max(2, Math.ceil(count / cols));
  const cellW = wPx / cols;
  const cellH = hPx / rows;

  const anchors: Array<{ cx: number; cy: number }> = [];
  for (let r = 0; r < rows; r += 1) {
    for (let c = 0; c < cols; c += 1) {
      anchors.push({
        cx: Math.round((c + 0.2 + detRand(state) * 0.6) * cellW),
        cy: Math.round((r + 0.2 + detRand(state) * 0.6) * cellH),
      });
    }
  }
  for (let i = anchors.length - 1; i > 0; i -= 1) {
    const j = Math.floor(detRand(state) * (i + 1));
    const tmp = anchors[i]!;
    anchors[i] = anchors[j]!;
    anchors[j] = tmp;
  }

  const out: GroundTintZone[] = [];
  for (let i = 0; i < Math.min(count, anchors.length); i += 1) {
    const preset = recipe[i % recipe.length]!;
    const spec = GROUND_TINT_PRESETS[preset];
    const a = anchors[i]!;
    const rx = Math.max(48, Math.min(220, Math.round(cellW * (0.58 + detRand(state) * 0.36))));
    const ry = Math.max(40, Math.min(180, Math.round(cellH * (0.55 + detRand(state) * 0.35))));
    const alpha = Math.max(0.06, Math.min(0.42, Math.round(spec.defaultAlpha * intensity * 100) / 100));
    out.push({
      id: `${prefix}_${i + 1}`,
      x: a.cx,
      y: a.cy,
      rx,
      ry,
      color: spec.color,
      alpha,
      preset,
      seed: Math.floor(detRand(state) * 997) + 1,
    });
  }
  return out;
}
