// 사이버펑크 네온 시티 (cyberpunk_city v1) 결정론 야외 작곡기 —
// 4x4(64px) 심리스 베이스 지형(젖은 타르막·사이버 보도블록) + 8방향 256-마스크 47-블롭 오토타일 + 6대 사이버펑크 야외 스타일.
import type { AutotileGroup, StructureKitDef, TilesetDef } from "./types";

export const CYBERPUNK_OUTDOOR_STYLES = [
  "neon_avenue",
  "night_market",
  "kowloon_alley",
  "megacorp_plaza",
  "canal_docks",
  "cyber_mall",
] as const;
export type CyberpunkOutdoorStyle = (typeof CYBERPUNK_OUTDOOR_STYLES)[number];

export const CYBERPUNK_STYLE_KO: Readonly<Record<CyberpunkOutdoorStyle, string>> = {
  neon_avenue: "네온 대로·연립 상가 번화가",
  night_market: "사이버 나이트마켓 보행 광장",
  kowloon_alley: "구룡 슬럼 콘크리트 뒷골목·캣워크",
  megacorp_plaza: "메가코프 센트럴 타워 플라자",
  canal_docks: "네온 냉각 운하·치안 부두 단지",
  cyber_mall: "네온 유리 아트리움 사이버몰 단지",
};

export const CYBERPUNK_MIN_SIZE: Readonly<Record<CyberpunkOutdoorStyle, { readonly w: number; readonly h: number }>> = {
  neon_avenue: { w: 48, h: 38 },
  night_market: { w: 46, h: 38 },
  kowloon_alley: { w: 44, h: 36 },
  megacorp_plaza: { w: 48, h: 38 },
  canal_docks: { w: 46, h: 38 },
  cyber_mall: { w: 44, h: 36 },
};

export const CYBERPUNK_DEFAULT_SIZE: Readonly<Record<CyberpunkOutdoorStyle, { readonly w: number; readonly h: number }>> = {
  neon_avenue: { w: 56, h: 42 },
  night_market: { w: 54, h: 42 },
  kowloon_alley: { w: 52, h: 40 },
  megacorp_plaza: { w: 56, h: 44 },
  canal_docks: { w: 54, h: 42 },
  cyber_mall: { w: 52, h: 40 },
};

export interface CyberpunkCell { readonly x: number; readonly y: number }
export interface CyberpunkRect { readonly x: number; readonly y: number; readonly w: number; readonly h: number }
export interface CyberpunkPlacedBuilding {
  readonly kit: string;
  readonly name: string;
  readonly rect: CyberpunkRect;
  readonly doors: readonly CyberpunkCell[];
  readonly access: readonly CyberpunkCell[];
}
export interface CyberpunkSpec {
  readonly width: number;
  readonly height: number;
  readonly style: CyberpunkOutdoorStyle;
  readonly seed?: number;
}
export interface CyberpunkResult {
  readonly lower: number[];
  readonly upper: number[];
  readonly buildings: CyberpunkPlacedBuilding[];
  readonly start: CyberpunkCell;
  readonly props: { readonly kit: string; readonly x: number; readonly y: number }[];
}

export interface CyberpunkAutotilePalette {
  readonly variantMap: Readonly<Record<string, number>>;
  readonly bodies16?: readonly number[];
}

export interface CyberpunkPalette {
  readonly ground: Readonly<Record<string, number>>;
  readonly base4x4?: Readonly<Record<string, readonly number[]>>;
  readonly autotiles?: Readonly<Record<string, CyberpunkAutotilePalette>>;
  readonly kit: (id: string) => StructureKitDef | undefined;
}

export function cyberpunkPaletteFromTileset(
  ts: Pick<TilesetDef, "tileGroups" | "structureKits"> & { readonly autotileGroups?: readonly AutotileGroup[] },
): CyberpunkPalette {
  const ground: Record<string, number> = {};
  const base4x4: Record<string, readonly number[]> = {};
  for (const g of ts.tileGroups ?? []) {
    if ((g.role === "terrain" || g.role === "water") && g.tileIds.length >= 1) {
      if (g.id.startsWith("cp:cp-v1-ter-")) {
        const shortId = g.id.slice(3);
        ground[`${shortId}-a`] = g.tileIds[0]!;
        if (g.tileIds.length === 16) {
          base4x4[shortId] = g.tileIds;
        }
      }
    }
  }
  const autotiles: Record<string, CyberpunkAutotilePalette> = {};
  for (const ag of ts.autotileGroups ?? []) {
    if (ag.id.startsWith("cp-v1-at-")) {
      const b16 = ag.interiorVariants?.[0];
      autotiles[ag.id] = {
        variantMap: ag.variantMap,
        ...(b16 && b16.length === 16 ? { bodies16: b16 } : {}),
      };
    }
  }
  const kits = new Map<string, StructureKitDef>();
  for (const k of ts.structureKits ?? []) {
    kits.set(k.id, k);
  }
  return { ground, base4x4, autotiles, kit: (id) => kits.get(id) };
}

function mulberry(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

type BaseMat = "tarmac" | "pavement";
type GroundMat = BaseMat | "sidewalk" | "alley" | "catwalk" | "plaza" | "turf" | "canal";
type Use = GroundMat | "building" | "prop" | "wall" | "bridge";

const PASSABLE_LAND_USES: readonly Use[] = [
  "tarmac",
  "pavement",
  "sidewalk",
  "alley",
  "catwalk",
  "plaza",
  "turf",
];

function canonMask8(m: number): number {
  const n = m & 1, e = m & 2, s = m & 4, w = m & 8;
  let out = m & 15;
  if (n && e) out |= m & 16;
  if (s && e) out |= m & 32;
  if (s && w) out |= m & 64;
  if (n && w) out |= m & 128;
  return out;
}

const AT_ID_OF: Readonly<Record<Exclude<GroundMat, BaseMat>, string>> = {
  sidewalk: "cp-v1-at-sidewalk-on-tarmac",
  alley: "cp-v1-at-alley-on-tarmac",
  catwalk: "cp-v1-at-catwalk-on-tarmac",
  plaza: "cp-v1-at-plaza-on-sidewalk",
  turf: "cp-v1-at-turf-on-sidewalk",
  canal: "cp-v1-at-canal-on-tarmac",
};

const TER_ID_OF: Readonly<Record<GroundMat, string>> = {
  tarmac: "cp-v1-ter-wet-tarmac",
  pavement: "cp-v1-ter-cyber-pavement",
  sidewalk: "cp-v1-ter-cyber-pavement",
  alley: "cp-v1-ter-kowloon-concrete",
  catwalk: "cp-v1-ter-steel-catwalk",
  plaza: "cp-v1-ter-cyber-pavement",
  turf: "cp-v1-ter-synth-turf",
  canal: "cp-v1-ter-neon-canal",
};

class Board {
  readonly W: number;
  readonly H: number;
  readonly lower: number[];
  readonly upper: number[];
  readonly groundMat: GroundMat[];
  readonly fixedLower: boolean[];
  readonly use: Use[];
  readonly reserved: boolean[];
  readonly buildings: CyberpunkPlacedBuilding[] = [];
  readonly props: { kit: string; x: number; y: number }[] = [];
  readonly pal: CyberpunkPalette;
  readonly rng: () => number;
  readonly seed: number;
  readonly baseMat: BaseMat;

  constructor(
    w: number,
    h: number,
    pal: CyberpunkPalette,
    rng: () => number,
    seed: number,
    baseMat: BaseMat = "tarmac",
  ) {
    this.W = w;
    this.H = h;
    this.pal = pal;
    this.rng = rng;
    this.seed = seed;
    this.baseMat = baseMat;
    this.lower = new Array<number>(w * h).fill(0);
    this.upper = new Array<number>(w * h).fill(-1);
    this.groundMat = new Array<GroundMat>(w * h).fill(baseMat);
    this.fixedLower = new Array<boolean>(w * h).fill(false);
    this.use = new Array<Use>(w * h).fill(baseMat);
    this.reserved = new Array<boolean>(w * h).fill(false);
  }

  inBounds(x: number, y: number): boolean {
    return x >= 0 && y >= 0 && x < this.W && y < this.H;
  }

  private fallbackTile(mat: GroundMat, x: number, y: number): number {
    const terKey = TER_ID_OF[mat];
    const grid = this.pal.base4x4?.[terKey];
    if (grid && grid.length === 16) {
      return grid[(y % 4) * 4 + (x % 4)]!;
    }
    return (
      this.pal.ground[`${terKey}-a`]
      ?? this.pal.ground["cp-v1-ter-wet-tarmac-a"]
      ?? 1
    );
  }

  private baseGroundTile(mat: BaseMat, x: number, y: number): number {
    const key = mat === "pavement" ? "cp-v1-ter-cyber-pavement" : "cp-v1-ter-wet-tarmac";
    const grid = this.pal.base4x4?.[key];
    if (grid && grid.length === 16) {
      return grid[(y % 4) * 4 + (x % 4)]!;
    }
    return this.fallbackTile(mat, x, y);
  }

  paintCell(x: number, y: number, kind: GroundMat): void {
    if (!this.inBounds(x, y)) return;
    const i = y * this.W + x;
    this.groundMat[i] = kind;
    if (this.use[i] !== "building" && this.use[i] !== "prop" && this.use[i] !== "wall" && this.use[i] !== "bridge") {
      this.use[i] = kind;
    }
  }

  paint(r: CyberpunkRect, kind: GroundMat): void {
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        this.paintCell(x, y, kind);
      }
    }
  }

  paintRounded(r: CyberpunkRect, kind: GroundMat, cornerCut = 2): void {
    for (let dy = 0; dy < r.h; dy++) {
      const distY = Math.min(dy, r.h - 1 - dy);
      for (let dx = 0; dx < r.w; dx++) {
        const distX = Math.min(dx, r.w - 1 - dx);
        if (distX + distY < cornerCut) continue;
        this.paintCell(r.x + dx, r.y + dy, kind);
      }
    }
  }

  reserve(r: CyberpunkRect): void {
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        if (this.inBounds(x, y)) this.reserved[y * this.W + x] = true;
      }
    }
  }

  roadLine(x0: number, y0: number, x1: number, y1: number, width: number, mat: GroundMat = "sidewalk"): void {
    const half = Math.floor(width / 2);
    if (x0 === x1) {
      const ya = Math.min(y0, y1), yb = Math.max(y0, y1);
      this.paint({ x: x0 - half, y: ya, w: width, h: yb - ya + 1 }, mat);
      this.reserve({ x: x0 - half, y: ya, w: width, h: yb - ya + 1 });
    } else if (y0 === y1) {
      const xa = Math.min(x0, x1), xb = Math.max(x0, x1);
      this.paint({ x: xa, y: y0 - half, w: xb - xa + 1, h: width }, mat);
      this.reserve({ x: xa, y: y0 - half, w: xb - xa + 1, h: width });
    }
  }

  canPlace(r: CyberpunkRect, margin: number, allow: readonly Use[]): boolean {
    for (let y = r.y - margin; y < r.y + r.h + margin; y++) {
      for (let x = r.x - margin; x < r.x + r.w + margin; x++) {
        if (x < 1 || y < 1 || x >= this.W - 1 || y >= this.H - 1) return false;
        const i = y * this.W + x;
        const insideFoot = x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h;
        if (insideFoot) {
          if (this.reserved[i] || !allow.includes(this.use[i]!)) return false;
        } else if (this.use[i] === "building" || this.use[i] === "wall" || this.use[i] === "bridge") {
          return false;
        }
      }
    }
    return true;
  }

  stampRaw(kitId: string, x: number, y: number, mark: Use): StructureKitDef | undefined {
    const kit = this.pal.kit(kitId);
    if (!kit) return undefined;
    for (let dy = 0; dy < kit.height; dy++) {
      const row = kit.rows[dy];
      if (!row) continue;
      for (let dx = 0; dx < kit.width; dx++) {
        const X = x + dx, Y = y + dy;
        if (!this.inBounds(X, Y)) continue;
        const idx = Y * this.W + X;
        const lo = row.tiles[dx] ?? -1;
        const up = row.upperTiles?.[dx] ?? -1;
        if (lo >= 0) {
          this.lower[idx] = lo;
          this.fixedLower[idx] = true;
        }
        if (up >= 0) this.upper[idx] = up;
        if (lo >= 0 || up >= 0) this.use[idx] = mark;
      }
    }
    return kit;
  }

  placeBuilding(
    kitId: string,
    x: number,
    y: number,
    roadY?: number,
    roadMat: GroundMat = "sidewalk",
  ): CyberpunkPlacedBuilding | undefined {
    const kit = this.pal.kit(kitId);
    if (!kit) return undefined;
    const r: CyberpunkRect = { x, y, w: kit.width, h: kit.height };
    if (!this.canPlace(r, 1, PASSABLE_LAND_USES)) return undefined;
    const ent = (kit.parts ?? []).find((p) => p.kind === "entrance");
    const doorDy = ent?.dy ?? kit.height - 1;
    const dxs = ent
      ? Array.from({ length: ent.w ?? 1 }, (_, k) => ent.dx + k)
      : [Math.floor(kit.width / 2)];
    const doors = dxs.map((dx) => ({ x: x + dx, y: y + doorDy }));
    const access = dxs.map((dx) => ({ x: x + dx, y: y + doorDy + 1 }));
    for (const a of access) {
      if (!this.inBounds(a.x, Math.max(a.y + 1, y + kit.height))) return undefined;
    }
    this.stampRaw(kitId, x, y, "building");
    for (const a of access) {
      const southExitY = Math.max(a.y + 1, y + kit.height);
      for (let py = a.y; py <= southExitY; py++) {
        this.paintCell(a.x, py, roadMat);
      }
      this.reserve({ x: a.x, y: a.y, w: 1, h: southExitY - a.y + 1 });
      if (roadY !== undefined && roadY >= a.y) {
        const yMax = Math.max(southExitY, roadY);
        this.paint({ x: a.x, y: a.y, w: 1, h: yMax - a.y + 1 }, roadMat);
        this.reserve({ x: a.x, y: a.y, w: 1, h: yMax - a.y + 1 });
      }
    }
    const placed: CyberpunkPlacedBuilding = { kit: kit.id, name: kit.name ?? kit.id, rect: r, doors, access };
    this.buildings.push(placed);
    return placed;
  }

  placeProp(
    kitId: string,
    x: number,
    y: number,
    allow: readonly Use[] = PASSABLE_LAND_USES,
    margin = 1,
  ): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    if (!this.canPlace({ x, y, w: kit.width, h: kit.height }, margin, allow)) return false;
    this.stampRaw(kitId, x, y, "prop");
    this.props.push({ kit: kit.id, x, y });
    return true;
  }

  /**
   * Place an overhead passable arch (`cp-v1-prop-skybridge-gantry` or `cp-v1-prop-alley-pipe-arch`)
   * straddling a road without blocking its inner passable lanes, provided no building/prop/canal occupies the footprint.
   */
  placeOverheadArch(kitId: string, x: number, y: number): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    for (let dy = -1; dy <= kit.height; dy++) {
      for (let dx = -1; dx <= kit.width; dx++) {
        const X = x + dx, Y = y + dy;
        if (!this.inBounds(X, Y)) return false;
        const u = this.use[Y * this.W + X]!;
        if (u === "building" || u === "prop" || u === "wall" || u === "canal") return false;
      }
    }
    this.stampRaw(kitId, x, y, "prop");
    this.reserve({ x, y, w: kit.width, h: kit.height });
    this.props.push({ kit: kit.id, x, y });
    return true;
  }

  scatterFoliage(kitIds: readonly string[], count: number, allow: readonly Use[] = PASSABLE_LAND_USES): void {
    for (let i = 0; i < count * 12 && count > 0; i++) {
      const id = kitIds[Math.floor(this.rng() * kitIds.length)]!;
      const kit = this.pal.kit(id);
      if (!kit) continue;
      const x = 2 + Math.floor(this.rng() * (this.W - kit.width - 4));
      const y = 2 + Math.floor(this.rng() * (this.H - kit.height - 5));
      if (this.placeProp(id, x, y, allow, 1)) count--;
    }
  }

  finalizeGround(): void {
    for (let y = 0; y < this.H; y++) {
      for (let x = 0; x < this.W; x++) {
        const idx = y * this.W + x;
        if (this.fixedLower[idx]) continue;
        const mat = this.groundMat[idx]!;
        if (mat === "tarmac" || mat === "pavement") {
          this.lower[idx] = this.baseGroundTile(mat, x, y);
          continue;
        }
        const atId = AT_ID_OF[mat];
        const at = this.pal.autotiles?.[atId];
        if (!at) {
          this.lower[idx] = this.fallbackTile(mat, x, y);
          continue;
        }
        const sameAt = (nx: number, ny: number): boolean => {
          if (!this.inBounds(nx, ny)) return true; // edgeConnects: true
          return this.groundMat[ny * this.W + nx] === mat;
        };
        let mask = 0;
        if (sameAt(x, y - 1)) mask |= 1;
        if (sameAt(x + 1, y)) mask |= 2;
        if (sameAt(x, y + 1)) mask |= 4;
        if (sameAt(x - 1, y)) mask |= 8;
        if (sameAt(x + 1, y - 1)) mask |= 16;
        if (sameAt(x + 1, y + 1)) mask |= 32;
        if (sameAt(x - 1, y + 1)) mask |= 64;
        if (sameAt(x - 1, y - 1)) mask |= 128;
        const cm = canonMask8(mask);
        if (cm === 255 && at.bodies16 && at.bodies16.length === 16) {
          this.lower[idx] = at.bodies16[(y % 4) * 4 + (x % 4)]!;
        } else {
          this.lower[idx] = at.variantMap[String(cm)] ?? at.variantMap["255"] ?? this.fallbackTile(mat, x, y);
        }
      }
    }
  }
}

export function composeCyberpunkCity(spec: CyberpunkSpec, pal: CyberpunkPalette): CyberpunkResult {
  const { width: W, height: H, style } = spec;
  const seed = spec.seed ?? 1;
  const rng = mulberry(seed * 7919 + 409);

  // Match baseMat to the autotiles' native outer background:
  // - tarmac (`cp-v1-ter-wet-tarmac`) for `sidewalk-on-tarmac`, `alley-on-tarmac`, `catwalk-on-tarmac`, `canal-on-tarmac`
  // - pavement (`cp-v1-ter-cyber-pavement`) for `plaza-on-sidewalk` and `turf-on-sidewalk`
  const baseMat: BaseMat =
    style === "megacorp_plaza" || style === "cyber_mall" ? "pavement" : "tarmac";
  const b = new Board(W, H, pal, rng, seed, baseMat);
  const cx = Math.floor(W / 2);
  const cy = Math.floor(H / 2);

  const pickPool = (ids: readonly string[], idx: number, fallback: string): string => {
    const avail = ids.filter((id) => Boolean(pal.kit(id)));
    if (avail.length === 0) return fallback;
    return avail[(Math.abs(seed * 7 + idx * 5)) % avail.length]!;
  };

  // Reserve start pocket around (cx, H - 2) so no prop or vehicle ever blocks spawn
  b.reserve({ x: cx - 2, y: H - 4, w: 5, h: 4 });

  if (style === "neon_avenue") {
    // Wet tarmac boulevard + raised cyber-pavement sidewalks, rowhouses & shophouses, spinners, taxis, coupes & skybridge!
    const northWalkY = 10;
    const southWalkY = H - 9;
    // Raised sidewalk blocks on west & east sides + north & south cross-sidewalks, leaving central 6-wide wet tarmac avenue
    b.paintRounded({ x: 2, y: 2, w: cx - 5, h: northWalkY + 1 }, "sidewalk", 2);
    b.paintRounded({ x: cx + 3, y: 2, w: W - cx - 5, h: northWalkY + 1 }, "sidewalk", 2);
    b.paintRounded({ x: 2, y: cy - 3, w: cx - 5, h: southWalkY - (cy - 3) + 2 }, "sidewalk", 2);
    b.paintRounded({ x: cx + 3, y: cy - 3, w: W - cx - 5, h: southWalkY - (cy - 3) + 2 }, "sidewalk", 2);

    // Reserve main tarmac boulevard + east-west avenues + south walk
    b.roadLine(cx, H - 1, cx, 2, 4, "tarmac");
    b.roadLine(2, northWalkY + 3, W - 3, northWalkY + 3, 3, "tarmac");
    b.roadLine(2, southWalkY + 3, W - 3, southWalkY + 3, 3, "tarmac");
    b.roadLine(3, northWalkY, cx - 4, northWalkY, 2, "sidewalk");
    b.roadLine(cx + 4, northWalkY, W - 4, northWalkY, 2, "sidewalk");
    b.roadLine(3, southWalkY, cx - 4, southWalkY, 2, "sidewalk");
    b.roadLine(cx + 4, southWalkY, W - 4, southWalkY, 2, "sidewalk");

    const nwRow = pickPool(["cp-v1-bld-12", "cp-v1-bld-13", "cp-v1-bld-16"], 0, "cp-v1-bld-12");
    const nwShop = pickPool(["cp-v1-bld-03", "cp-v1-bld-05", "cp-v1-bld-09"], 1, "cp-v1-bld-03");
    const neRow = pickPool(["cp-v1-bld-16", "cp-v1-bld-17", "cp-v1-bld-12"], 2, "cp-v1-bld-16");
    const neShop = pickPool(["cp-v1-bld-07", "cp-v1-bld-10", "cp-v1-bld-05"], 3, "cp-v1-bld-07");
    const swClub = pickPool(["cp-v1-bld-21", "cp-v1-bld-19", "cp-v1-bld-29"], 4, "cp-v1-bld-21");
    const swShop = pickPool(["cp-v1-bld-09", "cp-v1-bld-02", "cp-v1-bld-03"], 5, "cp-v1-bld-09");
    const seTower = pickPool(["cp-v1-bld-34", "cp-v1-bld-36", "cp-v1-bld-20"], 6, "cp-v1-bld-34");
    const seSubway = "cp-v1-bld-subway-neon-entrance";

    b.placeBuilding(nwRow, 3, 2, northWalkY, "sidewalk");
    const nwRowW = pal.kit(nwRow)?.width ?? 12;
    b.placeBuilding(nwShop, Math.min(cx - 10, 4 + nwRowW + 1), 2, northWalkY, "sidewalk");

    b.placeBuilding(neRow, cx + 4, 2, northWalkY, "sidewalk");
    const neShopW = pal.kit(neShop)?.width ?? 6;
    b.placeBuilding(neShop, W - 3 - neShopW, 2, northWalkY, "sidewalk");

    const southBldY = southWalkY - 9;
    b.placeBuilding(swClub, 3, southBldY, southWalkY, "sidewalk");
    b.placeBuilding(swShop, 15, southBldY + 1, southWalkY, "sidewalk");
    b.placeBuilding(seTower, cx + 4, southBldY - 1, southWalkY, "sidewalk");
    b.placeBuilding(seSubway, W - 8, southBldY + 4, southWalkY, "sidewalk");

    // Overhead skybridge gantry straddling the central 4-wide avenue (`cx - 3 .. cx + 2`, inner 4 cols passable!)
    b.placeOverheadArch("cp-v1-prop-skybridge-gantry", cx - 3, northWalkY + 5);

    // Vehicles parked along wet tarmac curbs & side avenues
    b.placeProp("cp-v1-prop-spinner-police-r", 5, northWalkY + 5, ["tarmac", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-cyber-taxi-r", W - 10, northWalkY + 5, ["tarmac", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-neon-coupe-r", 6, H - 5, ["tarmac", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-cyber-taxi-n", W - 7, H - 6, ["tarmac", "sidewalk"], 0);

    // Streetlamps, crosswalk signals, vending trios, holo totems & neon sakura
    b.placeProp("cp-v1-prop-vending-trio", cx - 7, northWalkY - 1, ["sidewalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-vending-trio", cx + 4, southWalkY + 1, ["sidewalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-crosswalk-signal", cx - 4, northWalkY + 1, ["sidewalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-crosswalk-signal", cx + 3, southWalkY + 1, ["sidewalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-neon-streetlamp-r", cx - 4, 4, ["sidewalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-neon-streetlamp-l", cx + 3, 4, ["sidewalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-neon-streetlamp-r", cx - 4, southWalkY - 5, ["sidewalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-neon-streetlamp-l", cx + 3, southWalkY - 5, ["sidewalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-holo-ad-totem-cyan", cx - 7, southWalkY + 1, ["sidewalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-holo-ad-totem-pink", cx + 5, northWalkY - 1, ["sidewalk", "tarmac"], 0);
    b.scatterFoliage(["cp-v1-nat-neon-sakura-tree", "cp-v1-nat-sidewalk-cybertree"], 10, ["sidewalk", "tarmac"]);
  } else if (style === "night_market") {
    // Bustling pedestrian cyber plaza (`plaza-on-sidewalk` nested cleanly inside `sidewalk-on-tarmac`, plus `alley-on-tarmac` outer lanes!)
    const northPromY = 11;
    const southPromY = H - 8;
    // Outer alley strips on tarmac (left & right service alleys)
    b.paint({ x: 2, y: 3, w: 3, h: H - 6 }, "alley");
    b.paint({ x: W - 5, y: 3, w: 3, h: H - 6 }, "alley");
    // Broad sidewalk collar (`x: 6..W-7, y: 2..H-2`) so inner `plaza` touches ONLY `sidewalk`!
    b.paintRounded({ x: 6, y: 2, w: W - 12, h: H - 3 }, "sidewalk", 2);
    b.paintRounded({ x: 9, y: 9, w: W - 18, h: H - 15 }, "plaza", 2);

    b.roadLine(cx, H - 1, cx, northPromY, 4, "plaza");
    b.roadLine(8, northPromY, W - 9, northPromY, 3, "plaza");
    b.roadLine(8, southPromY, W - 9, southPromY, 3, "plaza");
    b.roadLine(9, cy, W - 10, cy, 3, "plaza");

    const nwArcade = pickPool(["cp-v1-bld-19", "cp-v1-bld-15", "cp-v1-bld-11"], 0, "cp-v1-bld-19");
    const nCourt = pickPool(["cp-v1-bld-26", "cp-v1-bld-28", "cp-v1-bld-25"], 1, "cp-v1-bld-26");
    const neArcade = pickPool(["cp-v1-bld-22", "cp-v1-bld-14", "cp-v1-bld-30"], 2, "cp-v1-bld-22");
    const swBld = pickPool(["cp-v1-bld-21", "cp-v1-bld-11", "cp-v1-bld-09"], 3, "cp-v1-bld-21");
    const seBld = pickPool(["cp-v1-bld-20", "cp-v1-bld-14", "cp-v1-bld-08"], 4, "cp-v1-bld-20");
    const midWestShop = pickPool(["cp-v1-bld-01", "cp-v1-bld-04", "cp-v1-bld-02"], 5, "cp-v1-bld-01");
    const midEastShop = pickPool(["cp-v1-bld-03", "cp-v1-bld-05", "cp-v1-bld-07"], 6, "cp-v1-bld-03");

    b.placeBuilding(nwArcade, 7, 2, northPromY, "plaza");
    const nCourtW = pal.kit(nCourt)?.width ?? 10;
    b.placeBuilding(nCourt, cx - Math.floor(nCourtW / 2), 2, northPromY, "plaza");
    const neW = pal.kit(neArcade)?.width ?? 10;
    b.placeBuilding(neArcade, W - 7 - neW, 2, northPromY, "plaza");

    b.placeBuilding(midWestShop, 7, northPromY + 2, cy, "plaza");
    const meW = pal.kit(midEastShop)?.width ?? 6;
    b.placeBuilding(midEastShop, W - 7 - meW, northPromY + 2, cy, "plaza");

    const southY = southPromY - 9;
    b.placeBuilding(swBld, 7, southY, southPromY, "plaza");
    const seW = pal.kit(seBld)?.width ?? 10;
    b.placeBuilding(seBld, W - 7 - seW, southY, southPromY, "plaza");

    // Central Holo-Koi Fountain + Yatai stalls (ramen, cyberware, skewers) + holo totems + cyber-bikes!
    b.placeProp("cp-v1-prop-holo-koi-fountain", cx + 3, cy - 5, ["plaza", "sidewalk"], 1);
    b.placeProp("cp-v1-prop-yatai-ramen-stall", cx - 7, northPromY + 2, ["plaza", "sidewalk"], 1);
    b.placeProp("cp-v1-prop-yatai-cyberware-stall", cx - 7, cy + 2, ["plaza", "sidewalk"], 1);
    b.placeProp("cp-v1-prop-yatai-skewer-stall", cx + 4, cy + 2, ["plaza", "sidewalk"], 1);
    b.placeProp("cp-v1-prop-holo-ad-totem-pink", cx - 4, northPromY + 2, ["plaza", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-holo-ad-totem-cyan", cx + 3, southPromY + 2, ["plaza", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-vending-trio", 14, southPromY + 2, ["plaza", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-cyber-bike-r", W - 14, southPromY + 2, ["plaza", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-cyber-bike-n", 3, cy + 2, ["alley", "tarmac"], 0);
    b.scatterFoliage(["cp-v1-nat-neon-sakura-tree", "cp-v1-nat-bamboo-led-box"], 8, ["sidewalk", "plaza", "alley"]);
  } else if (style === "kowloon_alley") {
    // Dense Kowloon concrete back-alleys & steel catwalks, narrow shanties & stacked rowhouses, pipe arches & turrets!
    const northLaneY = 10;
    const midLaneY = cy + 1;
    const southLaneY = H - 7;

    b.paintRounded({ x: 3, y: 2, w: W - 6, h: H - 4 }, "alley", 3);
    // Steel catwalk cross-bridges & maintenance decks on tarmac/alley
    b.paint({ x: cx - 6, y: midLaneY - 2, w: 13, h: 5 }, "catwalk");
    b.paint({ x: 5, y: northLaneY - 1, w: W - 10, h: 3 }, "alley");
    b.paint({ x: 5, y: southLaneY - 1, w: W - 10, h: 3 }, "catwalk");

    b.roadLine(cx, H - 1, cx, 2, 3, "alley");
    b.roadLine(4, northLaneY, W - 5, northLaneY, 3, "alley");
    b.roadLine(4, midLaneY, W - 5, midLaneY, 3, "catwalk");
    b.roadLine(4, southLaneY, W - 5, southLaneY, 3, "alley");

    const nwShanty = pickPool(["cp-v1-bld-11", "cp-v1-bld-14", "cp-v1-bld-15"], 0, "cp-v1-bld-11");
    const nMidShanty = pickPool(["cp-v1-bld-01", "cp-v1-bld-02", "cp-v1-bld-04"], 1, "cp-v1-bld-01");
    const neShanty = pickPool(["cp-v1-bld-08", "cp-v1-bld-06", "cp-v1-bld-18"], 2, "cp-v1-bld-08");
    const neCorner = pickPool(["cp-v1-bld-04", "cp-v1-bld-02", "cp-v1-bld-01"], 3, "cp-v1-bld-04");
    const mwShanty = pickPool(["cp-v1-bld-02", "cp-v1-bld-01", "cp-v1-bld-06"], 4, "cp-v1-bld-02");
    const meShanty = pickPool(["cp-v1-bld-04", "cp-v1-bld-08", "cp-v1-bld-05"], 5, "cp-v1-bld-04");
    const swRow = pickPool(["cp-v1-bld-14", "cp-v1-bld-11", "cp-v1-bld-18"], 6, "cp-v1-bld-14");
    const seRow = pickPool(["cp-v1-bld-18", "cp-v1-bld-12", "cp-v1-bld-19"], 7, "cp-v1-bld-18");

    b.placeBuilding(nwShanty, 4, 2, northLaneY, "alley");
    b.placeBuilding(nMidShanty, Math.max(16, cx - 7), 2, northLaneY, "alley");
    b.placeBuilding(neShanty, cx + 3, 1, northLaneY, "alley");
    const neCornerW = pal.kit(neCorner)?.width ?? 5;
    b.placeBuilding(neCorner, W - 4 - neCornerW, 2, northLaneY, "alley");

    b.placeBuilding(mwShanty, 5, northLaneY + 2, midLaneY, "alley");
    const meW = pal.kit(meShanty)?.width ?? 5;
    b.placeBuilding(meShanty, W - 5 - meW, northLaneY + 2, midLaneY, "alley");

    const southRowY = southLaneY - 8;
    b.placeBuilding(swRow, 5, southRowY, southLaneY, "alley");
    const seW = pal.kit(seRow)?.width ?? 11;
    b.placeBuilding(seRow, W - 5 - seW, southRowY, southLaneY, "alley");

    // Overhead alley pipe arches (`3x3`, middle col `cx` is passable!)
    b.placeOverheadArch("cp-v1-prop-alley-pipe-arch", cx - 1, northLaneY + 3);
    b.placeOverheadArch("cp-v1-prop-alley-pipe-arch", cx - 1, southLaneY - 5);

    // Kowloon industrial grime props: transformers, steam manholes, dumpsters, crates, security turrets, weed drums
    b.placeProp("cp-v1-prop-power-transformer-box", 12, midLaneY - 6, ["alley", "catwalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-steam-manhole", cx - 5, midLaneY + 2, ["alley", "catwalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-steam-manhole", cx + 4, northLaneY + 2, ["alley", "catwalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-cyber-dumpster", 6, H - 4, ["alley", "tarmac"], 0);
    b.placeProp("cp-v1-prop-plastic-crate-stack", W - 9, H - 4, ["alley", "tarmac"], 0);
    b.placeProp("cp-v1-prop-security-mech-turret", cx - 5, H - 5, ["alley", "catwalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-security-mech-turret", cx + 3, H - 5, ["alley", "catwalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-vending-single", cx + 4, midLaneY + 2, ["alley", "catwalk"], 0);
    b.scatterFoliage(["cp-v1-nat-alley-weed-drums", "cp-v1-nat-sidewalk-cybertree"], 10, ["alley", "tarmac", "catwalk"]);
  } else if (style === "megacorp_plaza") {
    // Corporate geometric plaza (`plaza-on-sidewalk` & `turf-on-sidewalk` on `cyber-pavement` base), setback towers, obelisk & APC!
    const northPromY = 13;
    const southPromY = H - 8;

    b.paintRounded({ x: 5, y: 4, w: W - 10, h: H - 8 }, "plaza", 3);
    // Symmetric corporate bio-turf garden courts flanking the central plaza
    b.paintRounded({ x: 8, y: 15, w: 9, h: 7 }, "turf", 2);
    b.paintRounded({ x: W - 17, y: 15, w: 9, h: 7 }, "turf", 2);

    b.roadLine(cx, H - 1, cx, 12, 4, "plaza");
    b.roadLine(6, northPromY, W - 7, northPromY, 3, "plaza");
    b.roadLine(6, southPromY, W - 7, southPromY, 3, "plaza");
    b.roadLine(7, cy + 1, W - 8, cy + 1, 3, "plaza");

    const hqCenter = pickPool(["cp-v1-bld-32", "cp-v1-bld-33", "cp-v1-bld-23"], 0, "cp-v1-bld-32");
    const nwTower = pickPool(["cp-v1-bld-31", "cp-v1-bld-35", "cp-v1-bld-24"], 1, "cp-v1-bld-31");
    const neTower = pickPool(["cp-v1-bld-34", "cp-v1-bld-37", "cp-v1-bld-23"], 2, "cp-v1-bld-34");
    const swWing = pickPool(["cp-v1-bld-27", "cp-v1-bld-29", "cp-v1-bld-36"], 3, "cp-v1-bld-27");
    const seWing = pickPool(["cp-v1-bld-37", "cp-v1-bld-30", "cp-v1-bld-42"], 4, "cp-v1-bld-37");

    const hqW = pal.kit(hqCenter)?.width ?? 10;
    b.placeBuilding(hqCenter, cx - Math.floor(hqW / 2), 2, northPromY, "plaza");
    b.placeBuilding(nwTower, 6, 2, northPromY, "plaza");
    const neW = pal.kit(neTower)?.width ?? 10;
    b.placeBuilding(neTower, W - 6 - neW, 2, northPromY, "plaza");

    const southTowerY = southPromY - 9;
    b.placeBuilding(swWing, 7, southTowerY, southPromY, "plaza");
    const seW = pal.kit(seWing)?.width ?? 10;
    b.placeBuilding(seWing, W - 7 - seW, southTowerY, southPromY, "plaza");
    b.placeBuilding("cp-v1-bld-subway-neon-entrance", cx + 4, southPromY - 5, southPromY, "plaza");

    // Holo obelisk monument, koi fountain, side security checkpoint gate, trauma van & corp APC!
    b.placeProp("cp-v1-bld-holo-obelisk-tower", cx - 7, 14, ["plaza", "pavement"], 1);
    b.placeProp("cp-v1-prop-holo-koi-fountain", cx + 3, 16, ["plaza", "pavement"], 1);
    b.placeProp("cp-v1-prop-checkpoint-gate", 7, H - 5, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-corp-apc-r", W - 13, H - 5, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-trauma-van-r", W - 20, H - 5, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-security-mech-turret", cx - 5, H - 5, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-security-mech-turret", cx + 3, H - 5, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-concrete-bench-led", 10, 17, ["turf", "plaza"], 0);
    b.placeProp("cp-v1-prop-concrete-bench-led", W - 12, 17, ["turf", "plaza"], 0);
    b.scatterFoliage(["cp-v1-nat-bio-ginkgo-tree", "cp-v1-nat-bamboo-led-box"], 12, ["turf", "pavement", "plaza"]);
  } else if (style === "canal_docks") {
    // Recessed `canal-on-tarmac` coolant/rain canal spanned by wide walkable tarmac/catwalk causeways, NCPD precinct & maglev!
    const canalY = Math.max(13, cy - 4); // 4-tile-tall east-west canal (`canalY .. canalY + 3`)
    const northQuayY = canalY - 2;
    const southQuayY = H - 7;

    // Paint recessed neon canal across map, leaving wide walkable central & side causeways!
    b.paint({ x: 0, y: canalY, w: W, h: 4 }, "canal");
    // Three generous walkable causeways across the canal (center 6-wide catwalk, west 4-wide catwalk, east 4-wide catwalk)
    b.paint({ x: cx - 3, y: canalY - 1, w: 6, h: 6 }, "catwalk");
    b.reserve({ x: cx - 3, y: canalY, w: 6, h: 4 });
    b.paint({ x: 10, y: canalY - 1, w: 4, h: 6 }, "catwalk");
    b.reserve({ x: 10, y: canalY, w: 4, h: 4 });
    b.paint({ x: W - 14, y: canalY - 1, w: 4, h: 6 }, "catwalk");
    b.reserve({ x: W - 14, y: canalY, w: 4, h: 4 });

    // North & south industrial quay decks (`sidewalk` on `tarmac`)
    b.paint({ x: 3, y: northQuayY - 1, w: W - 6, h: 3 }, "sidewalk");
    b.paint({ x: 3, y: canalY + 4, w: W - 6, h: 3 }, "sidewalk");
    b.roadLine(cx, H - 1, cx, northQuayY, 4, "catwalk");
    b.roadLine(4, northQuayY, W - 5, northQuayY, 3, "sidewalk");
    b.roadLine(4, southQuayY, W - 5, southQuayY, 3, "sidewalk");

    const nPrecinct = "cp-v1-bld-38";
    const nwPenthouse = pickPool(["cp-v1-bld-35", "cp-v1-bld-18", "cp-v1-bld-06"], 0, "cp-v1-bld-35");
    const nePenthouse = pickPool(["cp-v1-bld-42", "cp-v1-bld-37", "cp-v1-bld-20"], 1, "cp-v1-bld-42");
    const swDockBld = pickPool(["cp-v1-bld-36", "cp-v1-bld-30", "cp-v1-bld-18"], 2, "cp-v1-bld-36");
    const seDockBld = pickPool(["cp-v1-bld-24", "cp-v1-bld-22", "cp-v1-bld-06"], 3, "cp-v1-bld-24");

    b.placeBuilding(nwPenthouse, 3, 2, northQuayY, "sidewalk");
    const prW = pal.kit(nPrecinct)?.width ?? 8;
    b.placeBuilding(nPrecinct, cx - Math.floor(prW / 2), 2, northQuayY, "sidewalk");
    const neW = pal.kit(nePenthouse)?.width ?? 9;
    b.placeBuilding(nePenthouse, W - 3 - neW, 2, northQuayY, "sidewalk");

    const southBldY = Math.max(canalY + 5, southQuayY - 9);
    b.placeBuilding(swDockBld, 4, southBldY, southQuayY, "sidewalk");
    const seW = pal.kit(seDockBld)?.width ?? 10;
    b.placeBuilding(seDockBld, W - 4 - seW, southBldY, southQuayY, "sidewalk");

    // Maglev monorail car, delivery drone pads, crates, hazard bollards, chainlink fences & spinner!
    b.placeProp("cp-v1-prop-maglev-car", 4, H - 5, ["tarmac", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-spinner-police-r", W - 11, H - 5, ["tarmac", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-delivery-drone-pad", cx - 7, canalY + 5, ["sidewalk", "tarmac", "catwalk"], 0);
    b.placeProp("cp-v1-prop-delivery-drone-pad", cx + 5, canalY + 5, ["sidewalk", "tarmac", "catwalk"], 0);
    b.placeProp("cp-v1-prop-plastic-crate-stack", 16, canalY + 5, ["sidewalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-plastic-crate-stack", W - 18, canalY + 5, ["sidewalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-hazard-bollard-row", 5, canalY - 1, ["sidewalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-hazard-bollard-row", W - 8, canalY - 1, ["sidewalk", "tarmac"], 0);
    b.placeProp("cp-v1-prop-chainlink-fence-h", 15, H - 5, ["tarmac", "sidewalk"], 0);
    b.scatterFoliage(["cp-v1-nat-sidewalk-cybertree", "cp-v1-nat-alley-weed-drums"], 8, ["tarmac", "sidewalk"]);
  } else {
    // cyber_mall: Neon glass cyber-atrium pavilions (`cp-v1-bld-39..41`), tech shops & synth-clubs, holo totems & sakura!
    const northPromY = 10;
    const southPromY = H - 7;
    const midPromY = Math.min(cy, southPromY - 10);

    b.paintRounded({ x: 4, y: 3, w: W - 8, h: H - 6 }, "plaza", 3);
    b.paintRounded({ x: cx - 10, y: 12, w: 7, h: 5 }, "turf", 2);
    b.paintRounded({ x: cx + 3, y: 12, w: 7, h: 5 }, "turf", 2);

    b.roadLine(cx, H - 1, cx, northPromY, 4, "plaza");
    b.roadLine(5, northPromY, W - 6, northPromY, 3, "plaza");
    b.roadLine(5, southPromY, W - 6, southPromY, 3, "plaza");
    b.roadLine(5, midPromY, W - 6, midPromY, 3, "plaza");

    const mainAtrium = "cp-v1-bld-41";
    const westAtrium = "cp-v1-bld-40";
    const eastAtrium = "cp-v1-bld-39";
    const swShop = pickPool(["cp-v1-bld-10", "cp-v1-bld-05", "cp-v1-bld-21"], 0, "cp-v1-bld-10");
    const seShop = pickPool(["cp-v1-bld-09", "cp-v1-bld-03", "cp-v1-bld-07"], 1, "cp-v1-bld-09");
    const sePavilion = pickPool(["cp-v1-bld-39", "cp-v1-bld-05"], 2, "cp-v1-bld-39");

    const maW = pal.kit(mainAtrium)?.width ?? 10;
    b.placeBuilding(mainAtrium, cx - Math.floor(maW / 2), 2, northPromY, "plaza");
    b.placeBuilding(westAtrium, 4, 3, northPromY, "plaza");
    const eaW = pal.kit(eastAtrium)?.width ?? 6;
    b.placeBuilding(eastAtrium, W - 4 - eaW, 3, northPromY, "plaza");

    const southMallY = southPromY - 8;
    b.placeBuilding(swShop, 4, southMallY, southPromY, "plaza");
    const seW = pal.kit(seShop)?.width ?? 6;
    b.placeBuilding(seShop, W - 4 - seW, southMallY, southPromY, "plaza");
    b.placeBuilding(sePavilion, cx + 3, southPromY - 6, southPromY, "plaza");

    // Holo totems, vending trios, data terminal booth, LED benches, hydroponic planters & neon sakura!
    b.placeProp("cp-v1-prop-holo-koi-fountain", cx - 8, southPromY - 5, ["plaza", "pavement"], 1);
    b.placeProp("cp-v1-prop-holo-ad-totem-cyan", cx - 5, 11, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-holo-ad-totem-pink", cx + 3, 11, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-vending-trio", 7, H - 5, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-data-terminal-booth", W - 10, H - 5, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-concrete-bench-led", cx - 5, H - 5, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-concrete-bench-led", cx + 3, H - 5, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-nat-hydroponic-planter", cx - 9, 15, ["turf", "plaza"], 0);
    b.placeProp("cp-v1-nat-hydroponic-planter", cx + 5, 15, ["turf", "plaza"], 0);
    b.scatterFoliage(["cp-v1-nat-neon-sakura-tree", "cp-v1-nat-bamboo-led-box", "cp-v1-nat-hydroponic-planter"], 10, ["turf", "plaza", "pavement"]);
  }

  b.finalizeGround();

  const start: CyberpunkCell = { x: cx, y: H - 2 };
  return { lower: b.lower, upper: b.upper, buildings: b.buildings, start, props: b.props };
}
