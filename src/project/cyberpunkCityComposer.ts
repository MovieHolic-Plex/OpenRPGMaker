// 사이버펑크 네온 시티 (cyberpunk_city v1) 고밀도 3단 어반 캐니언 & 스트리트 클러터 작곡기 —
// 구역별 모듈 건물과 랜드마크, 야외 기물·차량·오버헤드 전선·노면 하드웨어 데칼 기반.
// 상점 전면 0칸 밀착 비네트 + 포장마차 좌석 클러스터 + 공중 처진 전선·네온 배너 + 교차로 맨홀·배수구·횡단보도 배치.
import {
  createDeferredPlacementRecorder,
  type DeferredPlacementRecorder,
  type RecordedStampCell,
} from "./composerPlacements";
import type { AutotileGroup, StructureKitDef, StructurePlacement, TilesetDef } from "./types";
import { discoverComposerKits, resolveLatestKit, type DiscoverKitsFilter } from "./kitAutoResolve";

export const CYBERPUNK_OUTDOOR_STYLES = [
  "neon_avenue",
  "night_market",
  "kowloon_alley",
  "megacorp_plaza",
  "canal_docks",
  "cyber_mall",
] as const;
export type CyberpunkOutdoorStyle = (typeof CYBERPUNK_OUTDOOR_STYLES)[number];

const CYBERPUNK_BUILDING_DISTRICTS: Readonly<Record<CyberpunkOutdoorStyle, readonly string[]>> = {
  neon_avenue: ["neon_arcade", "neojapan", "megacorp", "transit_hub"],
  night_market: ["neon_arcade", "neojapan", "kowloon"],
  kowloon_alley: ["kowloon", "neojapan", "canal_industrial"],
  megacorp_plaza: ["megacorp", "transit_hub"],
  canal_docks: ["canal_industrial", "kowloon", "transit_hub"],
  cyber_mall: ["transit_hub", "neon_arcade", "megacorp"],
};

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
  readonly placements?: StructurePlacement[];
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
  readonly discover?: (filter: DiscoverKitsFilter) => string[];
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
  return {
    ground,
    base4x4,
    autotiles,
    kit: (id) => resolveLatestKit(ts, id) ?? kits.get(id),
    discover: (filter) => discoverComposerKits(ts, filter).map((k) => k.id),
  };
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

const REFL_DECALS = [
  "cp-v1-decal-refl-pink",
  "cp-v1-decal-refl-cyan",
  "cp-v1-decal-refl-amber",
] as const;

const PUDDLE_DECALS = [
  "cp-v1-decal-puddle-cyan",
  "cp-v1-decal-puddle-pink",
  "cp-v1-decal-oil-slick",
] as const;

const UNIQUE_HERO_BUILDINGS = new Set<string>([
  "cp-bgen-megacorp-arcology-spire",
  "cp-bgen-kowloon-skybridge-hab",
  "cp-bgen-nightmarket-tech-arcade",
  "cp-bgen-trauma-ripperdoc-clinic",
  "cp-bgen-syndicate-club-courtyard",
  "cp-v1-bld-26",
  "cp-v1-bld-27",
  "cp-v1-bld-28",
  "cp-v1-bld-32",
  "cp-v1-bld-33",
  "cp-v1-bld-34",
  "cp-v1-bld-38",
  "cp-v1-bld-41",
]);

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

function rotatePool<T>(arr: readonly T[], shift: number): T[] {
  if (arr.length === 0) return [];
  const k = ((shift % arr.length) + arr.length) % arr.length;
  return [...arr.slice(k), ...arr.slice(0, k)];
}

function districtBuildings(pal: CyberpunkPalette, style: CyberpunkOutdoorStyle, seed: number): string[] {
  const districts = CYBERPUNK_BUILDING_DISTRICTS[style].join("|");
  const ids = [...(pal.discover?.({
    role: "building",
    requireEntrance: true,
    include: new RegExp(`^cp-bgen-1k-\\S+ .*\\bdistrict:(?:${districts})(?: |$)`),
    minWidth: 4,
    maxWidth: 10,
    minHeight: 5,
    maxHeight: 9,
  }) ?? [])];
  const rng = mulberry(seed * 4871 + 167);
  for (let i = ids.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [ids[i], ids[j]] = [ids[j]!, ids[i]!];
  }
  return ids;
}

class Board {
  readonly W: number;
  readonly H: number;
  readonly lower: number[];
  readonly upper: number[];
  readonly groundMat: GroundMat[];
  readonly fixedLower: boolean[];
  readonly use: Use[];
  readonly reserved: boolean[];
  readonly recorder: DeferredPlacementRecorder;
  readonly buildings: CyberpunkPlacedBuilding[] = [];
  readonly usedBuildingCounts = new Map<string, number>();
  readonly props: { kit: string; x: number; y: number }[] = [];
  readonly cracks: CyberpunkCell[] = [];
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
    readonly style: CyberpunkOutdoorStyle,
    readonly districtBuildingIds: readonly string[],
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
    this.recorder = createDeferredPlacementRecorder(w, h);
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

  roadCorridor(
    x0: number,
    y0: number,
    x1: number,
    y1: number,
    paintWidth: number,
    mat: GroundMat = "sidewalk",
    reserveWidth = Math.min(2, paintWidth),
  ): void {
    const pHalf = Math.floor(paintWidth / 2);
    const rHalf = Math.floor(reserveWidth / 2);
    if (x0 === x1) {
      const ya = Math.min(y0, y1), yb = Math.max(y0, y1);
      this.paint({ x: x0 - pHalf, y: ya, w: paintWidth, h: yb - ya + 1 }, mat);
      this.reserve({ x: x0 - rHalf, y: ya, w: reserveWidth, h: yb - ya + 1 });
    } else if (y0 === y1) {
      const xa = Math.min(x0, x1), xb = Math.max(x0, x1);
      this.paint({ x: xa, y: y0 - pHalf, w: xb - xa + 1, h: paintWidth }, mat);
      this.reserve({ x: xa, y: y0 - rHalf, w: xb - xa + 1, h: reserveWidth });
    }
  }

  canPlaceBox(
    r: CyberpunkRect,
    marginX: number,
    marginY: number,
    allow: readonly Use[],
    allowTopZero = false,
  ): boolean {
    const minY = allowTopZero ? 0 : 1;
    if (r.x < 1 || r.y < minY || r.x + r.w > this.W - 1 || r.y + r.h > this.H - 1) return false;
    for (let y = r.y - marginY; y < r.y + r.h + marginY; y++) {
      if (y < 0) continue;
      if (y >= this.H) return false;
      for (let x = r.x - marginX; x < r.x + r.w + marginX; x++) {
        if (x < 0 || x >= this.W) return false;
        const i = y * this.W + x;
        const insideFoot = x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h;
        if (insideFoot) {
          if (this.reserved[i] || this.upper[i] >= 0 || !allow.includes(this.use[i]!)) return false;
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
    const cells: RecordedStampCell[] = [];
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
        if (lo >= 0 || up >= 0) {
          this.use[idx] = mark;
          cells.push({ idx, lo, up });
        }
      }
    }
    this.recorder.record(kit.id, x, y, kit.width, kit.height, cells);
    return kit;
  }

  /**
   * Aligns a building's southern facade flush with `frontApronY - 1`, connecting its door access
   * straight through the 2-tile storefront clutter apron (`frontApronY .. frontApronY + 1`)
   * down to the continuous E-W walk spine at `walkSpineY` (`frontApronY + 2`), so non-door shopfront
   * walls can pack 0-gap vending machines, red stools, standees, trash bags, crates, and cones!
   */
  placeBuildingFlush(
    candidates: readonly string[],
    x: number,
    frontApronY: number,
    walkSpineY: number,
    walkMat: GroundMat = "sidewalk",
    allowPartyWall = true,
  ): CyberpunkPlacedBuilding | undefined {
    for (const kitId of candidates) {
      const kit = this.pal.kit(kitId);
      if (!kit) continue;
      const y = frontApronY - kit.height;
      if (y < 0) continue;
      const r: CyberpunkRect = { x, y, w: kit.width, h: kit.height };
      if (!this.canPlaceBox(r, allowPartyWall ? 0 : 1, 1, PASSABLE_LAND_USES, true)) continue;

      const ent = (kit.parts ?? []).find((p) => p.kind === "entrance");
      const doorDy = ent?.dy ?? kit.height - 1;
      const dxs = ent
        ? Array.from({ length: ent.w ?? 1 }, (_, k) => ent.dx + k)
        : [Math.floor(kit.width / 2)];
      const doors = dxs.map((dx) => ({ x: x + dx, y: y + doorDy }));
      const access = dxs.map((dx) => ({ x: x + dx, y: y + doorDy + 1 }));

      let accessValid = true;
      for (const a of access) {
        const southY = Math.max(walkSpineY, y + kit.height);
        if (!this.inBounds(a.x, southY) || southY >= this.H - 1) {
          accessValid = false;
          break;
        }
        for (let py = a.y; py <= southY; py++) {
          const u = this.use[py * this.W + a.x];
          if (u === "canal" || u === "building" || u === "prop" || u === "wall") {
            accessValid = false;
            break;
          }
        }
      }
      if (!accessValid) continue;

      this.stampRaw(kit.id, x, y, "building");
      for (const a of access) {
        const southY = Math.max(walkSpineY, y + kit.height);
        for (let py = Math.max(a.y, y + kit.height); py <= Math.min(this.H - 2, southY); py++) {
          this.paintCell(a.x, py, walkMat);
        }
        this.reserve({ x: a.x, y: a.y, w: 1, h: Math.min(this.H - 1, southY) - a.y + 1 });
      }
      const placed: CyberpunkPlacedBuilding = {
        kit: kit.id,
        name: kit.name ?? kit.id,
        rect: r,
        doors,
        access,
      };
      this.buildings.push(placed);
      this.usedBuildingCounts.set(kit.id, (this.usedBuildingCounts.get(kit.id) ?? 0) + 1);
      return placed;
    }
    return undefined;
  }

  packBlockRow(
    pools: readonly (readonly string[])[],
    infillShophouses: readonly string[],
    xStart: number,
    xEnd: number,
    frontApronY: number,
    walkSpineY: number,
    walkMat: GroundMat = "sidewalk",
    gapCycle: readonly number[] = [0, 1, 0, 1],
  ): number {
    let curX = xStart;
    let slot = 0;
    let placedCount = 0;
    let prevKitId = "";
    const compact = this.W < CYBERPUNK_DEFAULT_SIZE[this.style].w;
    const lotWidth = this.style === "cyber_mall" || this.style === "megacorp_plaza" ? 6 : 5;
    while (curX + 4 <= xEnd + 1) {
      const maxW = xEnd - curX + 1;
      const basePool = pools.length > 0 ? pools[slot % pools.length]! : infillShophouses;
      const rotated = rotatePool(basePool, this.seed * 3 + slot * 2 + placedCount);
      const fallback = rotatePool(infillShophouses, this.seed * 5 + slot * 3);
      const gap = gapCycle[slot % gapCycle.length] ?? 0;
      // Keep enough frontage for the rest of the row, including its party-wall gaps.
      const targetLots = Math.round(maxW / lotWidth);
      let preferredW = maxW;
      for (let offset = 0; compact || offset + 1 < targetLots; offset++) {
        const nextLot = 4 + (gapCycle[(slot + offset) % gapCycle.length] ?? 0);
        if (preferredW - nextLot < 4) break;
        preferredW -= nextLot;
      }
      const matching: string[] = [];
      const wide: string[] = [];
      for (const id of this.districtBuildingIds) {
        const kit = this.pal.kit(id);
        if (!kit || kit.width > maxW || kit.height > frontApronY) continue;
        (kit.width <= preferredW ? matching : wide).push(id);
      }
      const heroes = rotated.filter((id) => UNIQUE_HERO_BUILDINGS.has(id));
      const localShopW = this.style === "kowloon_alley" ? Math.max(6, preferredW) : preferredW;
      const localShops = this.buildings.length % 6 === 0
        ? rotated.filter((id) => (this.pal.kit(id)?.width ?? Infinity) <= localShopW)
        : [];
      const priority = this.districtBuildingIds.length
        ? [...heroes, ...localShops, ...matching, ...wide, ...rotated, ...fallback]
        : [...rotated, ...fallback];
      const seen = new Set<string>();
      const rawCands: string[] = [];
      for (const id of priority) {
        const k = this.pal.kit(id);
        if (!k || seen.has(k.id) || k.width > maxW || k.height > frontApronY) continue;
        seen.add(k.id);
        if (UNIQUE_HERO_BUILDINGS.has(k.id) && this.usedBuildingCounts.has(k.id)) continue;
        rawCands.push(k.id);
      }
      if (rawCands.length === 0) {
        curX++;
        continue;
      }
      rawCands.sort((a, b) => {
        const adjA = a === prevKitId ? 10 : 0;
        const adjB = b === prevKitId ? 10 : 0;
        const cntA = (this.usedBuildingCounts.get(a) ?? 0) + adjA;
        const cntB = (this.usedBuildingCounts.get(b) ?? 0) + adjB;
        if (this.districtBuildingIds.length === 0 && cntA === 0 && cntB === 0) {
          const bgenA = a.includes("-bgen-") ? 0 : 1;
          const bgenB = b.includes("-bgen-") ? 0 : 1;
          if (bgenA !== bgenB) return bgenA - bgenB;
        }
        return cntA - cntB;
      });
      const placed = this.placeBuildingFlush(rawCands, curX, frontApronY, walkSpineY, walkMat, true);
      if (placed) {
        prevKitId = placed.kit;
        const crackX = placed.rect.x + placed.rect.w;
        if (gap === 1 && crackX <= xEnd) {
          this.cracks.push({ x: crackX, y: frontApronY - 2 });
        }
        curX = placed.rect.x + placed.rect.w + gap;
        slot++;
        placedCount++;
      } else {
        curX++;
      }
    }
    return placedCount;
  }

  placeProp(
    kitId: string,
    x: number,
    y: number,
    allow: readonly Use[] = PASSABLE_LAND_USES,
    margin = 0,
  ): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    if (!this.canPlaceBox({ x, y, w: kit.width, h: kit.height }, margin, margin, allow, false)) return false;
    this.stampRaw(kitId, x, y, "prop");
    this.props.push({ kit: kit.id, x, y });
    return true;
  }

  placeAnyProp(
    kitIds: readonly string[],
    x: number,
    y: number,
    allow: readonly Use[] = PASSABLE_LAND_USES,
  ): boolean {
    for (const id of kitIds) {
      if (this.placeProp(id, x, y, allow, 0)) return true;
    }
    return false;
  }

  placeDecal(
    kitId: string,
    x: number,
    y: number,
    allow: readonly Use[] = PASSABLE_LAND_USES,
  ): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    if (x < 1 || y < 1 || x + kit.width > this.W - 1 || y + kit.height > this.H - 1) return false;
    for (let dy = 0; dy < kit.height; dy++) {
      for (let dx = 0; dx < kit.width; dx++) {
        const idx = (y + dy) * this.W + (x + dx);
        if (this.fixedLower[idx] || this.upper[idx] >= 0 || !allow.includes(this.use[idx]!)) {
          return false;
        }
      }
    }
    const cells: RecordedStampCell[] = [];
    for (let dy = 0; dy < kit.height; dy++) {
      const row = kit.rows[dy];
      if (!row) continue;
      for (let dx = 0; dx < kit.width; dx++) {
        const up = row.upperTiles?.[dx] ?? -1;
        if (up >= 0) {
          const idx = (y + dy) * this.W + (x + dx);
          this.upper[idx] = up;
          cells.push({ idx, lo: -1, up });
        }
      }
    }
    this.recorder.record(kit.id, x, y, kit.width, kit.height, cells);
    this.props.push({ kit: kit.id, x, y });
    return true;
  }

  /**
   * Places a pillarless overhead passable span (`cp-v1-over-*`: sagging cables, lantern strings,
   * `電脳街` banners, pipe bridges, holo ribbons) right across walkable streets & alleys!
   */
  placeOverheadSpan(
    kitId: string,
    x: number,
    y: number,
    allow: readonly Use[] = PASSABLE_LAND_USES,
  ): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    if (x < 1 || y < 1 || x + kit.width > this.W - 1 || y + kit.height > this.H - 1) return false;
    for (let dy = 0; dy < kit.height; dy++) {
      for (let dx = 0; dx < kit.width; dx++) {
        const idx = (y + dy) * this.W + (x + dx);
        if (this.fixedLower[idx] || this.upper[idx] >= 0 || !allow.includes(this.use[idx]!)) {
          return false;
        }
      }
    }
    const cells: RecordedStampCell[] = [];
    for (let dy = 0; dy < kit.height; dy++) {
      const row = kit.rows[dy];
      if (!row) continue;
      for (let dx = 0; dx < kit.width; dx++) {
        const up = row.upperTiles?.[dx] ?? -1;
        if (up >= 0) {
          const idx = (y + dy) * this.W + (x + dx);
          this.upper[idx] = up;
          cells.push({ idx, lo: -1, up });
        }
      }
    }
    this.recorder.record(kit.id, x, y, kit.width, kit.height, cells);
    this.props.push({ kit: kit.id, x, y });
    return true;
  }

  placeOverheadArch(kitId: string, x: number, y: number): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    if (x < 1 || y < 1 || x + kit.width > this.W - 1 || y + kit.height > this.H - 1) return false;
    for (let dy = 0; dy < kit.height; dy++) {
      for (let dx = 0; dx < kit.width; dx++) {
        const idx = (y + dy) * this.W + (x + dx);
        const u = this.use[idx]!;
        if (u === "building" || u === "prop" || u === "wall" || u === "canal" || this.upper[idx] >= 0) {
          return false;
        }
        const isPillarFoot = dy === kit.height - 1 && (dx === 0 || dx === kit.width - 1);
        if (isPillarFoot && this.reserved[idx]) return false;
      }
    }
    const cells: RecordedStampCell[] = [];
    for (let dy = 0; dy < kit.height; dy++) {
      const row = kit.rows[dy];
      if (!row) continue;
      for (let dx = 0; dx < kit.width; dx++) {
        const idx = (y + dy) * this.W + (x + dx);
        const lo = row.tiles[dx] ?? -1;
        const up = row.upperTiles?.[dx] ?? -1;
        if (lo >= 0) {
          this.lower[idx] = lo;
          this.fixedLower[idx] = true;
        }
        if (up >= 0) this.upper[idx] = up;
        if (lo >= 0 || up >= 0) cells.push({ idx, lo, up });
        if (dy === kit.height - 1 && (dx === 0 || dx === kit.width - 1)) {
          this.use[idx] = "prop";
          this.reserved[idx] = true;
        }
      }
    }
    this.recorder.record(kit.id, x, y, kit.width, kit.height, cells);
    this.props.push({ kit: kit.id, x, y });
    return true;
  }

  /**
   * Packs tight, Ref #1 / Ref #2 authentic 0-gap storefront clutter vignettes right against every
   * placed building's non-door front wall (`y = bld.rect.y + bld.rect.h`), leaving doors 100% clear!
   */
  hugStorefrontClutter(style: CyberpunkOutdoorStyle, allow: readonly Use[] = PASSABLE_LAND_USES): void {
    const twoWideByStyle: Record<CyberpunkOutdoorStyle, readonly string[]> = {
      kowloon_alley: [
        "cp-v1-prop-vending-duo-rb",
        "cp-v1-prop-olive-wood-crates",
        "cp-v1-prop-trash-bags-cone",
        "cp-v1-prop-rusty-drum-trio",
        "cp-v1-prop-beer-crate-stack",
        "cp-v1-prop-twin-ac-ground",
        "cp-v1-prop-gas-cylinder-rack",
        "cp-v1-prop-counter-stools-row",
        "cp-v1-prop-trash-bags-pile",
        "cp-v1-prop-traffic-cone-pair",
        "cp-v1-prop-scooter-delivery-box",
        "cp-v1-prop-scrap-cyber-cart",
      ],
      neon_avenue: [
        "cp-v1-prop-vending-duo-rb",
        "cp-v1-prop-gachapon-bank",
        "cp-ogv2-prop-arcade-duo-outdoor",
        "cp-v1-prop-counter-stools-row",
        "cp-v1-prop-scooter-delivery-box",
        "cp-v1-prop-ice-freezer-chest",
        "cp-v1-prop-cardboard-parcel-pile",
        "cp-v1-prop-trash-bags-pile",
        "cp-v1-prop-beer-crate-stack",
        "cp-v1-prop-twin-ac-ground",
        "cp-v1-prop-ramen-table-red",
        "cp-v1-prop-concrete-bench-led",
      ],
      night_market: [
        "cp-v1-prop-counter-stools-row",
        "cp-v1-prop-beer-crate-stack",
        "cp-v1-prop-vending-duo-rb",
        "cp-v1-prop-gachapon-bank",
        "cp-ogv2-prop-arcade-duo-outdoor",
        "cp-v1-prop-ramen-table-red",
        "cp-v1-prop-izakaya-table-cyan",
        "cp-v1-prop-trash-bags-pile",
        "cp-v1-prop-cardboard-parcel-pile",
      ],
      canal_docks: [
        "cp-v1-prop-olive-wood-crates",
        "cp-v1-prop-rusty-drum-trio",
        "cp-v1-prop-gas-cylinder-rack",
        "cp-v1-prop-twin-ac-ground",
        "cp-v1-prop-cable-spool-wooden",
        "cp-v1-prop-plastic-crate-stack",
        "cp-v1-prop-traffic-cone-pair",
        "cp-v1-prop-trash-bags-cone",
        "cp-v1-prop-police-drone-dock",
        "cp-v1-prop-portable-generator",
      ],
      megacorp_plaza: [
        "cp-v1-prop-concrete-bench-led",
        "cp-v1-nat-bamboo-led-box",
        "cp-v1-prop-vending-duo-rb",
        "cp-v1-prop-twin-ac-ground",
        "cp-v1-prop-police-drone-dock",
        "cp-v1-nat-sidewalk-cybertree",
        "cp-v1-prop-data-terminal-booth",
        "cp-v1-prop-security-mech-turret",
      ],
      cyber_mall: [
        "cp-v1-prop-gachapon-bank",
        "cp-ogv2-prop-arcade-duo-outdoor",
        "cp-v1-prop-vending-duo-rb",
        "cp-v1-prop-ice-freezer-chest",
        "cp-v1-prop-concrete-bench-led",
        "cp-v1-prop-counter-stools-row",
        "cp-v1-prop-scooter-delivery-box",
      ],
    };

    const oneWideByStyle: Record<CyberpunkOutdoorStyle, readonly string[]> = {
      kowloon_alley: [
        "cp-v1-prop-neon-standee-ramen",
        "cp-v1-prop-neon-standee-cyber",
        "cp-v1-prop-neon-standee-med",
        "cp-v1-prop-vending-single",
        "cp-v1-prop-fire-hydrant-valve",
        "cp-v1-prop-umbrella-rack-sign",
      ],
      neon_avenue: [
        "cp-v1-prop-neon-standee-cyber",
        "cp-v1-prop-neon-standee-ramen",
        "cp-v1-prop-neon-standee-med",
        "cp-v1-prop-atm-crypto-kiosk",
        "cp-v1-prop-umbrella-rack-sign",
        "cp-v1-prop-vending-single",
        "cp-v1-prop-fire-hydrant-valve",
      ],
      night_market: [
        "cp-v1-prop-neon-standee-ramen",
        "cp-v1-prop-neon-standee-cyber",
        "cp-v1-prop-umbrella-rack-sign",
        "cp-v1-prop-vending-single",
        "cp-v1-prop-atm-crypto-kiosk",
      ],
      canal_docks: [
        "cp-v1-prop-fire-hydrant-valve",
        "cp-v1-prop-neon-standee-med",
        "cp-v1-prop-atm-crypto-kiosk",
        "cp-v1-prop-vending-single",
      ],
      megacorp_plaza: [
        "cp-v1-prop-atm-crypto-kiosk",
        "cp-v1-prop-neon-standee-med",
        "cp-v1-prop-umbrella-rack-sign",
      ],
      cyber_mall: [
        "cp-v1-prop-neon-standee-cyber",
        "cp-v1-prop-atm-crypto-kiosk",
        "cp-v1-prop-umbrella-rack-sign",
        "cp-v1-prop-neon-standee-med",
      ],
    };

    const twoPool = twoWideByStyle[style];
    const onePool = oneWideByStyle[style];
    const propCounts = new Map<string, number>();
    let seq = 0;

    for (const bld of this.buildings) {
      if (bld.kit === "cp-v1-bld-subway-neon-entrance") continue;
      const apronY = bld.rect.y + bld.rect.h;
      const doorXs = bld.doors.map((d) => d.x);
      const minDoorX = Math.min(...doorXs);
      const maxDoorX = Math.max(...doorXs);

      const spans: [number, number][] = [
        [bld.rect.x, minDoorX - 1],
        [maxDoorX + 1, bld.rect.x + bld.rect.w - 1],
      ];

      for (const [sx, ex] of spans) {
        let cx = sx;
        while (cx <= ex) {
          seq++;
          // Leave occasional 1..2-tile storefront window breathing gaps so shops aren't uniformly walled off
          const breatheMod = style === "megacorp_plaza" ? 2 : 4;
          if ((seq + this.seed) % breatheMod === 0) {
            cx += 2;
            continue;
          }
          const rem = ex - cx + 1;
          if (rem >= 3 && (style === "kowloon_alley" || style === "neon_avenue") && (seq + this.seed) % 5 === 1) {
            if ((propCounts.get("cp-v1-prop-vending-trio") ?? 0) < 3 && this.placeProp("cp-v1-prop-vending-trio", cx, apronY, allow, 0)) {
              propCounts.set("cp-v1-prop-vending-trio", (propCounts.get("cp-v1-prop-vending-trio") ?? 0) + 1);
              cx += 3;
              continue;
            }
          }
          if (rem >= 2) {
            const cands2 = rotatePool(twoPool, this.seed * 3 + seq * 5).sort(
              (a, b) => (propCounts.get(a) ?? 0) - (propCounts.get(b) ?? 0),
            );
            let placed2 = false;
            for (const id of cands2) {
              if ((propCounts.get(id) ?? 0) >= 4) continue;
              if (this.placeProp(id, cx, apronY, allow, 0)) {
                propCounts.set(id, (propCounts.get(id) ?? 0) + 1);
                placed2 = true;
                break;
              }
            }
            if (placed2) {
              cx += 2;
              continue;
            }
          }
          const cands1 = rotatePool(onePool, this.seed * 7 + seq * 3).sort(
            (a, b) => (propCounts.get(a) ?? 0) - (propCounts.get(b) ?? 0),
          );
          for (const id of cands1) {
            if ((propCounts.get(id) ?? 0) >= 4) continue;
            if (this.placeProp(id, cx, apronY, allow, 0)) {
              propCounts.set(id, (propCounts.get(id) ?? 0) + 1);
              break;
            }
          }
          cx += 2;
        }
      }
    }
  }

  /**
   * Places a complete street-food hawker vignette: 3x3 Yatai stall + adjacent 2x2 table/stools + 1x3 lantern pole / crates!
   */
  placeHawkerVignette(
    stallId: string,
    x: number,
    y: number,
    allow: readonly Use[] = PASSABLE_LAND_USES,
  ): boolean {
    if (!this.placeProp(stallId, x, y, allow, 0)) return false;
    const tbl = (x + y + this.seed) % 2 === 0 ? "cp-v1-prop-ramen-table-red" : "cp-v1-prop-izakaya-table-cyan";
    if (!this.placeProp(tbl, x + 3, y + 1, allow, 0)) {
      this.placeProp(tbl, x - 2, y + 1, allow, 0);
    }
    if (!this.placeProp("cp-v1-prop-chochin-pole-pair", x - 1, y, allow, 0)) {
      this.placeProp("cp-v1-prop-beer-crate-stack", x + 3, y - 1, allow, 0);
    }
    return true;
  }

  fillPartyCracks(allow: readonly Use[] = PASSABLE_LAND_USES): void {
    const slimIds = [
      "cp-v1-prop-vending-single",
      "cp-v1-prop-chochin-pole-pair",
      "cp-v1-prop-neon-streetlamp-r",
      "cp-v1-prop-neon-streetlamp-l",
      "cp-v1-prop-fire-hydrant-valve",
    ];
    let idx = 0;
    for (const c of this.cracks) {
      const id = slimIds[(this.seed + idx++) % slimIds.length]!;
      if (!this.placeProp(id, c.x, c.y, allow, 0)) {
        this.placeProp(id, c.x, c.y - 1, allow, 0);
      }
    }
  }

  lineHorizontal(
    kitIds: readonly string[],
    xStart: number,
    xEnd: number,
    y: number,
    step: number,
    allow: readonly Use[] = PASSABLE_LAND_USES,
    margin = 0,
  ): void {
    if (kitIds.length === 0) return;
    let k = 0;
    for (let x = xStart; x <= xEnd; x += Math.max(2, step)) {
      const id = kitIds[(this.seed + k++) % kitIds.length]!;
      if (
        !this.placeProp(id, x, y, allow, margin)
        && !this.placeProp(id, x + 1, y, allow, margin)
      ) {
        this.placeProp(id, x - 1, y, allow, margin);
      }
    }
  }

  scatterProps(
    kitIds: readonly string[],
    count: number,
    allow: readonly Use[] = PASSABLE_LAND_USES,
    margin = 0,
  ): void {
    for (let i = 0; i < count * 20 && count > 0; i++) {
      const id = kitIds[Math.floor(this.rng() * kitIds.length)]!;
      const kit = this.pal.kit(id);
      if (!kit) continue;
      const x = 2 + Math.floor(this.rng() * Math.max(1, this.W - kit.width - 4));
      const y = 2 + Math.floor(this.rng() * Math.max(1, this.H - kit.height - 4));
      if (this.placeProp(id, x, y, allow, margin)) count--;
    }
  }

  /**
   * Stamps walkable street hardware (manholes, storm grates, floor cable ramps, subway vents, reflections & puddles).
   */
  decorateStreetHardwareAndReflections(
    puddleCount: number,
    grateCount: number,
    allow: readonly Use[] = PASSABLE_LAND_USES,
  ): void {
    let bIdx = 0;
    for (const bld of this.buildings) {
      bIdx++;
      const frontY = bld.rect.y + bld.rect.h;
      // Place reflections on the open walk spine (`frontY + 1` or `frontY + 2`) in front of doors/signs
      const d1 = REFL_DECALS[(this.seed + bIdx) % REFL_DECALS.length]!;
      const doorX = bld.doors[0]?.x ?? (bld.rect.x + 1);
      if (!this.placeDecal(d1, doorX, frontY + 1, allow)) {
        this.placeDecal(d1, doorX, frontY, allow);
      }
    }
    const hwDecals = [
      "cp-v1-decal-drain-grate",
      "cp-v1-decal-iron-manhole",
      "cp-v1-decal-floor-cables",
      "cp-v1-decal-vent-grate-wide",
      "cp-v1-decal-drain-grate",
    ];
    for (let i = 0; i < grateCount * 20 && grateCount > 0; i++) {
      const id = hwDecals[(this.seed + i) % hwDecals.length]!;
      const x = 2 + Math.floor(this.rng() * Math.max(1, this.W - 5));
      const y = 3 + Math.floor(this.rng() * Math.max(1, this.H - 5));
      if (this.placeDecal(id, x, y, allow)) grateCount--;
    }
    for (let i = 0; i < puddleCount * 20 && puddleCount > 0; i++) {
      const id = PUDDLE_DECALS[Math.floor(this.rng() * PUDDLE_DECALS.length)]!;
      const x = 2 + Math.floor(this.rng() * Math.max(1, this.W - 6));
      const y = 3 + Math.floor(this.rng() * Math.max(1, this.H - 6));
      if (this.placeDecal(id, x, y, allow)) puddleCount--;
    }
  }

  computeGroundLower(): number[] {
    const out = new Array<number>(this.W * this.H);
    for (let y = 0; y < this.H; y++) {
      for (let x = 0; x < this.W; x++) {
        const idx = y * this.W + x;
        const mat = this.groundMat[idx]!;
        if (mat === "tarmac" || mat === "pavement") {
          out[idx] = this.baseGroundTile(mat, x, y);
          continue;
        }
        const atId = AT_ID_OF[mat];
        const at = this.pal.autotiles?.[atId];
        if (!at) {
          out[idx] = this.fallbackTile(mat, x, y);
          continue;
        }
        const sameAt = (nx: number, ny: number): boolean => {
          if (!this.inBounds(nx, ny)) return true;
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
          out[idx] = at.bodies16[(y % 4) * 4 + (x % 4)]!;
        } else {
          out[idx] = at.variantMap[String(cm)] ?? at.variantMap["255"] ?? this.fallbackTile(mat, x, y);
        }
      }
    }
    return out;
  }

  finalizeGround(): number[] {
    const ground = this.computeGroundLower();
    for (let i = 0; i < ground.length; i++) {
      if (!this.fixedLower[i]) this.lower[i] = ground[i]!;
    }
    return ground;
  }
}

export function composeCyberpunkCity(spec: CyberpunkSpec, pal: CyberpunkPalette): CyberpunkResult {
  const { width: W, height: H, style } = spec;
  const seed = spec.seed ?? 1;
  const rng = mulberry(seed * 7919 + 409);

  const baseMat: BaseMat =
    style === "megacorp_plaza" || style === "cyber_mall" ? "pavement" : "tarmac";
  const b = new Board(W, H, pal, rng, seed, style, districtBuildings(pal, style, seed), baseMat);
  const cx = Math.floor(W / 2);

  // Reserve compact player spawn pocket at (cx, H - 2)
  b.reserve({ x: cx - 2, y: H - 3, w: 5, h: 3 });

  const baseInfill = [
    "cp-bgen-neon-konbini-24h",
    "cp-bgen-netrunner-cafe",
    "cp-bgen-cyber-pawnshop",
    "cp-bgen-synth-bd-bar",
    "cp-bgen-corp-medimart",
    "cp-bgen-kowloon-ramen-block",
    "cp-bgen-ripperdoc-parlor",
    "cp-bgen-drone-repair-garage",
  ];
  const extraCyberBlds = pal.discover?.({
    role: "building",
    requireEntrance: true,
    exclude: /실내|indoor|interior|-in-|-iwall-|모듈 부품|modular-part|bgen-part|^cp-bgen-1k-/iu,
    minWidth: 3,
    maxWidth: 8,
    maxHeight: 9,
    excludeIds: new Set([...baseInfill, ...UNIQUE_HERO_BUILDINGS]),
  }) ?? [];
  const SHOP_INFILL = [...rotatePool(extraCyberBlds, seed).slice(0, 3), ...baseInfill];

  const KOWLOON_INFILL = [
    ...rotatePool(extraCyberBlds, seed + 2).slice(0, 2),
    "cp-bgen-kowloon-ramen-block",
    "cp-bgen-ripperdoc-parlor",
    "cp-bgen-cyber-pawnshop",
    "cp-bgen-drone-repair-garage",
    "cp-bgen-neon-konbini-24h",
    "cp-bgen-netrunner-cafe",
    "cp-bgen-synth-bd-bar",
  ];

  if (style === "kowloon_alley") {
    // ── Compressed 3-Tier Kowloon Maze (`4`-tile alleys!) + East Neon Canal + Storefront Clusters + Overhead Cables ──
    const t1Y = H >= 38 ? 8 : 7;
    const s1WalkY = t1Y + 2; // 2-tile storefront clutter apron at `t1Y..t1Y+1`, walk spine at `t1Y+2`!
    const t2Y = Math.min(H - 16, t1Y + 11); // Only 4 tiles of tight Kowloon street (`y = t1Y .. t1Y + 3`)!
    const s2WalkY = t2Y + 2;
    const t3Y = H - 7;
    const s3WalkY = t3Y + 2;

    const canalX = W - 6; // 4-wide vertical neon canal at x = W-6 .. W-3
    const quayX = canalX - 3;
    const alleyW = Math.max(9, Math.floor((quayX - 2) * 0.36));
    const alleyE = Math.max(alleyW + 9, Math.floor((quayX - 2) * 0.7));

    b.paintRounded({ x: 2, y: 1, w: quayX, h: H - 2 }, "sidewalk", 2);
    b.paint({ x: alleyW - 1, y: 2, w: 3, h: H - 4 }, "alley");
    b.paint({ x: alleyE - 1, y: 2, w: 3, h: H - 4 }, "alley");
    b.paint({ x: 2, y: t2Y + 1, w: quayX, h: 3 }, "alley");
    b.paint({ x: canalX, y: 0, w: 4, h: H }, "canal");

    for (const brY of [s1WalkY - 1, s2WalkY - 1, s3WalkY - 1]) {
      b.paint({ x: canalX - 1, y: brY, w: 6, h: 3 }, "catwalk");
      b.reserve({ x: canalX - 1, y: brY + 1, w: 6, h: 1 });
    }
    b.paint({ x: W - 2, y: 1, w: 2, h: H - 2 }, "sidewalk");

    b.roadCorridor(cx, H - 1, cx, s3WalkY, 3, "sidewalk", 2);
    b.roadCorridor(alleyW, H - 2, alleyW, 2, 3, "alley", 1);
    b.roadCorridor(alleyE, H - 2, alleyE, 2, 3, "alley", 1);
    b.roadCorridor(quayX + 1, H - 2, quayX + 1, 2, 2, "sidewalk", 1);
    b.roadCorridor(2, s1WalkY, quayX + 2, s1WalkY, 1, "sidewalk", 1);
    b.roadCorridor(2, s2WalkY, quayX + 2, s2WalkY, 1, "alley", 1);
    b.roadCorridor(2, s3WalkY, quayX + 2, s3WalkY, 1, "sidewalk", 1);

    const kPools = [
      ["cp-bgen-kowloon-skybridge-hab", "cp-bgen-kowloon-ramen-block", "cp-bgen-cyber-pawnshop", "cp-bgen-synth-bd-bar"],
      ["cp-bgen-trauma-ripperdoc-clinic", "cp-bgen-ripperdoc-parlor", "cp-bgen-drone-repair-garage", "cp-bgen-netrunner-cafe"],
      ["cp-bgen-syndicate-club-courtyard", "cp-bgen-neon-konbini-24h", "cp-bgen-corp-medimart", "cp-bgen-kowloon-ramen-block"],
    ];
    for (const [tierIdx, fy, wy] of [[0, t1Y, s1WalkY], [1, t2Y, s2WalkY], [2, t3Y, s3WalkY]] as const) {
      const mat: GroundMat = tierIdx === 1 ? "alley" : "sidewalk";
      b.packBlockRow([kPools[tierIdx]!], KOWLOON_INFILL, 2, alleyW - 2, fy, wy, mat, [0, 1]);
      b.packBlockRow([kPools[(tierIdx + 1) % 3]!], KOWLOON_INFILL, alleyW + 2, alleyE - 2, fy, wy, mat, [0]);
      b.packBlockRow([kPools[(tierIdx + 2) % 3]!], KOWLOON_INFILL, alleyE + 2, quayX - 1, fy, wy, mat, [0]);
    }

    // 1. Overhead Pipe Arches + Crisscrossing Sagging Power Cables & Red Lantern Strings (Ref #1!)
    b.placeOverheadArch("cp-v1-prop-alley-pipe-arch", alleyW - 1, t1Y + 4);
    b.placeOverheadArch("cp-v1-prop-alley-pipe-arch", alleyE - 1, t2Y + 4);
    for (const [ox, oy, oid] of [
      [alleyW - 1, 2, "cp-v1-over-cable-sag-3w"],
      [alleyE - 1, 3, "cp-v1-over-cable-lantern-3w"],
      [alleyE - 1, t1Y + 4, "cp-v1-over-laundry-wires-3w"],
      [alleyW - 1, t2Y + 4, "cp-v1-over-cable-lantern-3w"],
      [alleyW - 1, t3Y - 4, "cp-v1-over-cable-sag-3w"],
      [alleyE - 1, t3Y - 3, "cp-v1-over-cable-sag-3w"],
      [6, s1WalkY - 1, "cp-v1-over-cable-neon-4w"],
      [alleyW + 3, s2WalkY - 1, "cp-v1-over-banner-cyber-4w"],
    ] as const) {
      b.placeOverheadSpan(oid, ox, oy, ["alley", "sidewalk", "catwalk", "tarmac"]);
    }

    // 2. 0-Gap Storefront Wall Clutter across ALL 3 building tiers!
    b.hugStorefrontClutter("kowloon_alley", ["sidewalk", "alley", "tarmac"]);
    b.fillPartyCracks(["sidewalk", "alley", "tarmac"]);

    // 3. South Kowloon Forecourt: L-shaped Chainlink Yard (Ref #1!), Hawker Stalls + Red Ramen Tables, Rickshaw & Utility Poles!
    b.placeProp("cp-v1-prop-chainlink-yard-l", 3, H - 4, ["sidewalk", "alley", "tarmac"], 0);
    b.placeHawkerVignette("cp-v1-prop-yatai-ramen-stall", 9, H - 4, ["sidewalk", "alley", "tarmac"]);
    b.placeHawkerVignette("cp-v1-prop-yatai-takoyaki-stall", alleyE + 2, H - 4, ["sidewalk", "alley", "tarmac"]);
    b.placeProp("cp-v1-prop-cyber-rickshaw", alleyW + 2, H - 3, ["sidewalk", "alley", "tarmac"], 0);
    b.placeProp("cp-v1-prop-utility-pole-trans", quayX - 1, 2, ["sidewalk", "alley"], 0);
    b.placeProp("cp-v1-prop-utility-pole-trans", quayX - 1, t2Y - 5, ["sidewalk", "alley"], 0);

    for (let y = 3; y < H - 4; y += 4) {
      b.placeProp("cp-v1-prop-chochin-pole-pair", quayX + 2, y, ["sidewalk", "alley", "catwalk"], 0);
      b.placeAnyProp(
        ["cp-v1-prop-rusty-drum-trio", "cp-v1-prop-olive-wood-crates", "cp-v1-prop-trash-bags-cone", "cp-v1-nat-alley-weed-drums"],
        quayX - 1,
        y + 1,
        ["sidewalk", "alley"],
      );
    }

    // 4. Cast-Iron Manholes & Storm Drain Grates at Alley Intersections (Ref #1!)
    b.placeDecal("cp-v1-decal-iron-manhole", alleyW, s1WalkY, ["alley", "sidewalk"]);
    b.placeDecal("cp-v1-decal-iron-manhole", alleyE, s2WalkY, ["alley", "sidewalk"]);
    b.placeDecal("cp-v1-decal-iron-manhole", alleyW, s3WalkY, ["alley", "sidewalk"]);
    b.placeDecal("cp-v1-decal-hazard-stripe", canalX - 3, s1WalkY + 2, ["sidewalk", "alley"]);
    b.placeDecal("cp-v1-decal-hazard-stripe", canalX - 3, s2WalkY + 2, ["sidewalk", "alley"]);

    b.scatterProps(
      [
        "cp-v1-prop-trash-bags-pile",
        "cp-v1-prop-traffic-cone-pair",
        "cp-v1-prop-olive-wood-crates",
        "cp-v1-prop-beer-crate-stack",
        "cp-v1-prop-rusty-drum-trio",
        "cp-v1-prop-scrap-cyber-cart",
        "cp-v1-prop-scooter-delivery-box",
        "cp-v1-prop-portable-generator",
      ],
      24,
      ["alley", "sidewalk", "catwalk", "tarmac"],
      0,
    );
    b.decorateStreetHardwareAndReflections(8, 16, ["sidewalk", "alley", "catwalk", "tarmac"]);
  } else if (style === "neon_avenue") {
    // ── 3-Tier Kabukicho / Akihabara Neon Canyon + Storefront Clusters + Crosswalks + Overhead Banners ──
    const t1Y = H >= 40 ? 9 : 7;
    const s1WalkY = t1Y + 2;
    const t2Y = Math.min(H - 16, t1Y + 12);
    const s2WalkY = t2Y + 2;
    const t3Y = H - 7;
    const s3WalkY = t3Y + 2;
    const westAlleyX = Math.max(10, Math.floor((cx - 3) * 0.52));
    const eastAlleyX = Math.min(W - 11, cx + 3 + Math.floor((W - cx - 5) * 0.48));

    b.paintRounded({ x: 2, y: 1, w: cx - 4, h: t1Y + 1 }, "sidewalk", 1);
    b.paintRounded({ x: cx + 2, y: 1, w: W - cx - 4, h: t1Y + 1 }, "sidewalk", 1);
    b.paintRounded({ x: 2, y: t1Y + 4, w: cx - 4, h: t2Y - t1Y - 2 }, "sidewalk", 1);
    b.paintRounded({ x: cx + 2, y: t1Y + 4, w: W - cx - 4, h: t2Y - t1Y - 2 }, "sidewalk", 1);
    b.paintRounded({ x: 2, y: t2Y + 4, w: cx - 4, h: t3Y - t2Y - 2 }, "sidewalk", 1);
    b.paintRounded({ x: cx + 2, y: t2Y + 4, w: W - cx - 4, h: t3Y - t2Y - 2 }, "sidewalk", 1);

    b.roadCorridor(cx, H - 1, cx, 1, 4, "tarmac", 2);
    b.roadCorridor(westAlleyX, H - 2, westAlleyX, t1Y, 3, "alley", 1);
    b.roadCorridor(eastAlleyX, H - 2, eastAlleyX, t1Y, 3, "alley", 1);
    b.paint({ x: 2, y: t1Y + 2, w: W - 4, h: 2 }, "tarmac");
    b.roadCorridor(2, s1WalkY, W - 3, s1WalkY, 1, "tarmac", 1);
    b.paint({ x: 2, y: t2Y + 2, w: W - 4, h: 2 }, "tarmac");
    b.roadCorridor(2, s2WalkY, W - 3, s2WalkY, 1, "tarmac", 1);
    b.paint({ x: 2, y: t3Y + 2, w: W - 4, h: 4 }, "tarmac");
    b.roadCorridor(2, s3WalkY, W - 3, s3WalkY, 1, "tarmac", 1);

    b.packBlockRow([["cp-bgen-nightmarket-tech-arcade", "cp-bgen-neon-konbini-24h", "cp-bgen-synth-bd-bar"]], SHOP_INFILL, 2, cx - 4, t1Y, s1WalkY, "sidewalk", [0, 1]);
    b.packBlockRow(
      [["cp-bgen-trauma-ripperdoc-clinic", "cp-bgen-corp-medimart"], ["cp-bgen-cyber-pawnshop", "cp-bgen-neon-konbini-24h"]],
      SHOP_INFILL,
      cx + 3,
      W - 3,
      t1Y,
      s1WalkY,
      "sidewalk",
      [0, 1],
    );

    b.packBlockRow([["cp-bgen-syndicate-club-courtyard", "cp-bgen-synth-bd-bar", "cp-bgen-kowloon-ramen-block"]], SHOP_INFILL, 2, westAlleyX - 2, t2Y, s2WalkY, "sidewalk", [0]);
    b.packBlockRow([["cp-bgen-trauma-ripperdoc-clinic", "cp-bgen-corp-medimart", "cp-bgen-netrunner-cafe"]], SHOP_INFILL, westAlleyX + 2, cx - 4, t2Y, s2WalkY, "sidewalk", [0]);
    b.packBlockRow([["cp-bgen-nightmarket-tech-arcade", "cp-bgen-drone-repair-garage", "cp-bgen-cyber-pawnshop"]], SHOP_INFILL, cx + 3, eastAlleyX - 2, t2Y, s2WalkY, "sidewalk", [0]);
    b.packBlockRow([["cp-bgen-ripperdoc-parlor", "cp-bgen-synth-bd-bar", "cp-bgen-netrunner-cafe"]], SHOP_INFILL, eastAlleyX + 2, W - 3, t2Y, s2WalkY, "sidewalk", [0]);

    b.packBlockRow([["cp-bgen-kowloon-ramen-block", "cp-bgen-neon-konbini-24h"]], SHOP_INFILL, 2, westAlleyX - 2, t3Y, s3WalkY, "sidewalk", [0]);
    b.packBlockRow([["cp-bgen-synth-bd-bar", "cp-bgen-netrunner-cafe", "cp-bgen-cyber-pawnshop"]], SHOP_INFILL, westAlleyX + 2, cx - 4, t3Y, s3WalkY, "sidewalk", [0]);
    b.packBlockRow(
      [["cp-v1-bld-subway-neon-entrance", "cp-bgen-neon-konbini-24h"], ["cp-bgen-netrunner-cafe", "cp-bgen-corp-medimart"]],
      SHOP_INFILL,
      cx + 3,
      eastAlleyX - 2,
      t3Y,
      s3WalkY,
      "sidewalk",
      [1, 0],
    );
    b.packBlockRow([["cp-bgen-drone-repair-garage", "cp-bgen-cyber-pawnshop", "cp-bgen-ripperdoc-parlor"]], SHOP_INFILL, eastAlleyX + 2, W - 3, t3Y, s3WalkY, "sidewalk", [0]);

    // Skybridge Gantries, Pipe Arches & Overhead `電脳街` / `2077 ネオン` Banners!
    b.placeOverheadArch("cp-v1-prop-skybridge-gantry", cx - 3, t1Y + 2);
    b.placeOverheadArch("cp-v1-prop-skybridge-gantry", cx - 3, t2Y + 2);
    b.placeOverheadArch("cp-v1-prop-alley-pipe-arch", westAlleyX - 1, t1Y + 6);
    b.placeOverheadArch("cp-v1-prop-alley-pipe-arch", eastAlleyX - 1, t2Y + 6);
    for (const [ox, oy, oid] of [
      [cx - 2, 3, "cp-v1-over-banner-cyber-4w"],
      [cx - 2, t2Y - 4, "cp-v1-over-cable-neon-4w"],
      [cx - 2, t3Y - 4, "cp-v1-over-cable-sag-4w"],
      [westAlleyX - 1, t2Y + 5, "cp-v1-over-cable-lantern-3w"],
      [eastAlleyX - 1, t1Y + 5, "cp-v1-over-cable-sag-3w"],
    ] as const) {
      b.placeOverheadSpan(oid, ox, oy, ["tarmac", "sidewalk", "alley"]);
    }

    // 0-Gap Storefront Clutter (vending-duo, gachapon, arcade-duo, freezers, standees, stools!)
    b.hugStorefrontClutter("neon_avenue", ["sidewalk", "tarmac", "alley"]);
    b.fillPartyCracks(["sidewalk", "tarmac", "alley"]);

    // Newsstand Kiosk + Curbside Traffic (Spinners, Taxis, Coupes, Rickshaws, Scooter Rows, Cargo Trikes!)
    b.placeProp("cp-v1-prop-newsstand-kiosk", 3, H - 4, ["tarmac", "sidewalk"], 0);
    b.lineHorizontal(
      ["cp-v1-prop-cyber-taxi-r", "cp-v1-prop-scooter-row-3", "cp-v1-prop-spinner-police-r", "cp-v1-prop-cyber-rickshaw", "cp-v1-prop-neon-coupe-r"],
      7,
      W - 8,
      t1Y + 3,
      8,
      ["tarmac", "sidewalk"],
      0,
    );
    b.lineHorizontal(
      ["cp-v1-prop-spinner-police-r", "cp-v1-prop-cargo-trike-r", "cp-v1-prop-trauma-van-r", "cp-v1-prop-scooter-row-3", "cp-v1-prop-cyber-taxi-r"],
      3,
      W - 8,
      t2Y + 3,
      8,
      ["tarmac", "sidewalk"],
      0,
    );
    b.lineHorizontal(
      ["cp-v1-prop-neon-coupe-r", "cp-v1-prop-scooter-row-3", "cp-v1-prop-cyber-rickshaw", "cp-v1-prop-spinner-police-r", "cp-v1-prop-cyber-taxi-r"],
      7,
      W - 8,
      H - 3,
      8,
      ["tarmac", "sidewalk"],
      0,
    );

    for (let y = 3; y < H - 4; y += 5) {
      b.placeProp("cp-v1-prop-neon-streetlamp-r", cx - 3, y, ["sidewalk", "tarmac"], 0);
      b.placeProp("cp-v1-prop-neon-streetlamp-l", cx + 2, y, ["sidewalk", "tarmac"], 0);
    }

    // LED Crosswalks & Manholes on Wet Tarmac Boulevard!
    b.placeDecal("cp-v1-decal-crosswalk-h", cx - 2, s1WalkY - 1, ["tarmac", "sidewalk"]);
    b.placeDecal("cp-v1-decal-crosswalk-h", cx - 2, s3WalkY - 1, ["tarmac", "sidewalk"]);
    b.placeDecal("cp-v1-decal-iron-manhole", westAlleyX, s2WalkY, ["tarmac", "alley", "sidewalk"]);
    b.placeDecal("cp-v1-decal-iron-manhole", eastAlleyX, s2WalkY, ["tarmac", "alley", "sidewalk"]);

    b.scatterProps(
      [
        "cp-v1-nat-neon-sakura-tree",
        "cp-v1-nat-sidewalk-cybertree",
        "cp-v1-prop-holo-ad-totem-cyan",
        "cp-v1-prop-holo-ad-totem-pink",
        "cp-v1-prop-data-terminal-booth",
        "cp-v1-prop-scooter-delivery-box",
        "cp-v1-prop-traffic-cone-pair",
        "cp-v1-prop-trash-bags-pile",
      ],
      26,
      ["sidewalk", "tarmac", "alley"],
      0,
    );
    b.decorateStreetHardwareAndReflections(8, 14, ["sidewalk", "tarmac", "alley"]);
  } else if (style === "night_market") {
    // ── 3-Tier Packed Night-Market Hawker Bazaar + Pojangmacha Seating Clusters + Lantern Strings ──
    const t1Y = H >= 40 ? 8 : 7;
    const s1WalkY = t1Y + 2;
    const t2Y = Math.min(H - 16, t1Y + 12);
    const s2WalkY = t2Y + 2;
    const t3Y = H - 7;
    const s3WalkY = t3Y + 2;
    const courtHalf = 6;

    b.paint({ x: 2, y: 2, w: 3, h: H - 4 }, "alley");
    b.paint({ x: W - 5, y: 2, w: 3, h: H - 4 }, "alley");
    b.paintRounded({ x: 5, y: 1, w: W - 10, h: H - 2 }, "sidewalk", 2);
    b.paintRounded({ x: 7, y: t1Y, w: W - 14, h: t3Y - t1Y + 5 }, "plaza", 2);

    b.roadCorridor(cx, H - 1, cx, s1WalkY, 3, "plaza", 2);
    b.roadCorridor(6, H - 2, 6, s1WalkY, 2, "sidewalk", 1);
    b.roadCorridor(W - 7, H - 2, W - 7, s1WalkY, 2, "sidewalk", 1);
    b.roadCorridor(5, s1WalkY, W - 6, s1WalkY, 1, "plaza", 1);
    b.roadCorridor(5, s2WalkY, W - 6, s2WalkY, 1, "plaza", 1);
    b.roadCorridor(5, s3WalkY, W - 6, s3WalkY, 1, "plaza", 1);

    b.packBlockRow(
      [["cp-bgen-nightmarket-tech-arcade", "cp-bgen-kowloon-ramen-block"], ["cp-bgen-synth-bd-bar", "cp-bgen-cyber-pawnshop"]],
      SHOP_INFILL,
      5,
      cx - 3,
      t1Y,
      s1WalkY,
      "plaza",
      [0, 1],
    );
    b.packBlockRow(
      [["cp-bgen-megacorp-arcology-spire", "cp-bgen-corp-medimart"], ["cp-bgen-netrunner-cafe", "cp-bgen-neon-konbini-24h"]],
      SHOP_INFILL,
      cx + 3,
      W - 6,
      t1Y,
      s1WalkY,
      "plaza",
      [0, 1],
    );

    b.packBlockRow([["cp-bgen-nightmarket-tech-arcade", "cp-bgen-kowloon-ramen-block", "cp-bgen-cyber-pawnshop"]], SHOP_INFILL, 7, cx - courtHalf - 1, t2Y, s2WalkY, "plaza", [0]);
    b.packBlockRow([["cp-bgen-syndicate-club-courtyard", "cp-bgen-neon-konbini-24h", "cp-bgen-netrunner-cafe"]], SHOP_INFILL, cx + courtHalf + 1, W - 8, t2Y, s2WalkY, "plaza", [0]);

    b.packBlockRow([["cp-bgen-synth-bd-bar", "cp-bgen-drone-repair-garage", "cp-bgen-ripperdoc-parlor"]], SHOP_INFILL, 7, cx - 3, t3Y, s3WalkY, "plaza", [0, 1]);
    b.packBlockRow(
      [["cp-v1-bld-subway-neon-entrance", "cp-bgen-netrunner-cafe"], ["cp-bgen-corp-medimart", "cp-bgen-ripperdoc-parlor"]],
      SHOP_INFILL,
      cx + 3,
      W - 8,
      t3Y,
      s3WalkY,
      "plaza",
      [1, 0],
    );

    // Overhead Lantern Strings & `電脳街` / `2077 ネオン` Market Banners!
    for (const [ox, oy, oid] of [
      [cx - 2, s1WalkY - 1, "cp-v1-over-banner-cyber-4w"],
      [cx - 2, s2WalkY - 1, "cp-v1-over-cable-neon-4w"],
      [cx - 2, s3WalkY - 1, "cp-v1-over-banner-cyber-4w"],
      [2, t1Y + 4, "cp-v1-over-cable-lantern-3w"],
      [W - 5, t1Y + 4, "cp-v1-over-cable-lantern-3w"],
      [2, t2Y + 4, "cp-v1-over-cable-lantern-3w"],
      [W - 5, t2Y + 4, "cp-v1-over-cable-lantern-3w"],
    ] as const) {
      b.placeOverheadSpan(oid, ox, oy, ["plaza", "sidewalk", "alley", "tarmac"]);
    }

    b.hugStorefrontClutter("night_market", ["plaza", "sidewalk", "alley"]);
    b.fillPartyCracks(["plaza", "sidewalk", "alley"]);

    // Central Hawker Bazaar: Holo-Koi Fountain + Full Yatai + Red Ramen Table + Izakaya Table Vignettes!
    b.placeProp("cp-v1-prop-holo-koi-fountain", cx + 2, t1Y + 5, ["plaza", "sidewalk"], 0);
    const stalls = [
      "cp-v1-prop-yatai-ramen-stall",
      "cp-v1-prop-yatai-takoyaki-stall",
      "cp-v1-prop-yatai-drink-bar",
      "cp-v1-prop-yatai-cyberware-stall",
      "cp-v1-prop-yatai-skewer-stall",
    ];
    let stIdx = 0;
    for (const [sx, sy] of [
      [cx - 6, t1Y + 3],
      [cx - 6, t1Y + 7],
      [cx + 2, t2Y + 3],
      [cx - 6, t2Y + 3],
      [9, H - 4],
      [cx + 4, H - 4],
      [W - 15, H - 4],
    ] as const) {
      b.placeHawkerVignette(stalls[(seed + stIdx++) % stalls.length]!, sx, sy, ["plaza", "sidewalk"]);
    }
    b.placeProp("cp-v1-prop-newsstand-kiosk", W - 11, t1Y + 3, ["plaza", "sidewalk"], 0);

    // Outer Delivery Alleys packed with scooters, rickshaws, beer crates, generators & trash bags!
    for (let y = 4; y < H - 4; y += 4) {
      b.placeAnyProp(
        ["cp-v1-prop-scooter-delivery-box", "cp-v1-prop-beer-crate-stack", "cp-v1-prop-portable-generator", "cp-v1-prop-trash-bags-cone"],
        2,
        y,
        ["alley", "tarmac"],
      );
      b.placeAnyProp(
        ["cp-v1-prop-olive-wood-crates", "cp-v1-prop-cardboard-parcel-pile", "cp-v1-prop-rusty-drum-trio", "cp-v1-prop-cyber-bike-n"],
        W - 4,
        y,
        ["alley", "tarmac"],
      );
    }

    b.scatterProps(
      [
        "cp-v1-prop-ramen-table-red",
        "cp-v1-prop-izakaya-table-cyan",
        "cp-v1-prop-chochin-pole-pair",
        "cp-v1-prop-gachapon-bank",
        "cp-ogv2-prop-arcade-duo-outdoor",
        "cp-v1-nat-neon-sakura-tree",
        "cp-v1-nat-bamboo-led-box",
        "cp-v1-prop-cyber-rickshaw",
      ],
      26,
      ["plaza", "sidewalk", "alley"],
      0,
    );
    b.decorateStreetHardwareAndReflections(7, 14, ["plaza", "sidewalk", "alley"]);
  } else if (style === "canal_docks") {
    // ── 3-Tier Industrial Coolant Canal, Fenced Cargo Yards, Chillers, APCs & Overhead Pipe Bridges ──
    const t1Y = 7;
    const s1WalkY = 9;
    const canalY = 11; // 3-tile recessed E-W neon canal (`y = 11..13`)
    const t2Y = Math.min(H - 16, 22);
    const s2WalkY = t2Y + 2;
    const t3Y = H - 7;
    const s3WalkY = t3Y + 2;
    const westBrX = Math.max(10, Math.floor((cx - 3) * 0.5));
    const eastBrX = Math.min(W - 12, cx + 3 + Math.floor((W - cx - 5) * 0.5));

    b.paint({ x: 2, y: t1Y, w: W - 4, h: 4 }, "sidewalk");
    b.paint({ x: 0, y: canalY, w: W, h: 3 }, "canal");
    b.paint({ x: 2, y: canalY + 3, w: W - 4, h: 3 }, "sidewalk");
    b.paintRounded({ x: 2, y: t2Y, w: W - 4, h: 4 }, "sidewalk", 1);
    b.paintRounded({ x: 2, y: t3Y, w: W - 4, h: 4 }, "sidewalk", 1);

    for (const [bx, bw] of [[westBrX - 1, 3], [cx - 2, 4], [eastBrX - 1, 3]] as const) {
      b.paint({ x: bx, y: canalY - 1, w: bw, h: 5 }, "catwalk");
      b.reserve({ x: bx + 1, y: canalY - 1, w: Math.max(1, bw - 2), h: 5 });
    }

    b.roadCorridor(cx, H - 1, cx, s1WalkY, 4, "catwalk", 2);
    b.roadCorridor(westBrX, H - 2, westBrX, s1WalkY, 3, "sidewalk", 1);
    b.roadCorridor(eastBrX, H - 2, eastBrX, s1WalkY, 3, "sidewalk", 1);
    b.roadCorridor(2, s1WalkY, W - 3, s1WalkY, 1, "sidewalk", 1);
    b.roadCorridor(2, canalY + 3, W - 3, canalY + 3, 1, "sidewalk", 1);
    b.roadCorridor(2, s2WalkY, W - 3, s2WalkY, 1, "tarmac", 1);
    b.roadCorridor(2, s3WalkY, W - 3, s3WalkY, 1, "tarmac", 1);

    const DOCK_INFILL = [
      "cp-bgen-drone-repair-garage",
      "cp-bgen-corp-medimart",
      "cp-bgen-cyber-pawnshop",
      "cp-bgen-ripperdoc-parlor",
      "cp-bgen-kowloon-ramen-block",
      "cp-bgen-neon-konbini-24h",
      "cp-bgen-netrunner-cafe",
    ];

    b.packBlockRow([["cp-bgen-drone-repair-garage", "cp-bgen-cyber-pawnshop"]], DOCK_INFILL, 2, westBrX - 2, t1Y, s1WalkY, "sidewalk", [0]);
    b.packBlockRow([["cp-bgen-corp-medimart", "cp-bgen-cyber-pawnshop"]], DOCK_INFILL, westBrX + 2, cx - 4, t1Y, s1WalkY, "sidewalk", [0]);
    b.packBlockRow([["cp-bgen-kowloon-skybridge-hab", "cp-bgen-drone-repair-garage"]], DOCK_INFILL, cx + 3, eastBrX - 2, t1Y, s1WalkY, "sidewalk", [0]);
    b.packBlockRow([["cp-bgen-synth-bd-bar", "cp-bgen-ripperdoc-parlor"]], DOCK_INFILL, eastBrX + 2, W - 3, t1Y, s1WalkY, "sidewalk", [0]);

    b.packBlockRow([["cp-bgen-kowloon-skybridge-hab", "cp-bgen-drone-repair-garage"]], DOCK_INFILL, 2, westBrX - 2, t2Y, s2WalkY, "sidewalk", [0]);
    b.packBlockRow([["cp-bgen-trauma-ripperdoc-clinic", "cp-bgen-kowloon-ramen-block"]], DOCK_INFILL, westBrX + 2, cx - 4, t2Y, s2WalkY, "sidewalk", [0]);
    b.packBlockRow([["cp-bgen-ripperdoc-parlor", "cp-bgen-corp-medimart"]], DOCK_INFILL, cx + 3, eastBrX - 2, t2Y, s2WalkY, "sidewalk", [0]);
    b.packBlockRow([["cp-bgen-netrunner-cafe", "cp-bgen-drone-repair-garage"]], DOCK_INFILL, eastBrX + 2, W - 3, t2Y, s2WalkY, "sidewalk", [0]);

    b.packBlockRow([["cp-bgen-synth-bd-bar", "cp-bgen-drone-repair-garage"]], DOCK_INFILL, 2, westBrX - 2, t3Y, s3WalkY, "sidewalk", [0]);
    b.packBlockRow([["cp-bgen-cyber-pawnshop", "cp-bgen-neon-konbini-24h"]], DOCK_INFILL, westBrX + 2, cx - 4, t3Y, s3WalkY, "sidewalk", [0]);
    b.packBlockRow([["cp-v1-bld-subway-neon-entrance", "cp-bgen-drone-repair-garage"]], DOCK_INFILL, cx + 3, eastBrX - 2, t3Y, s3WalkY, "sidewalk", [1]);
    b.packBlockRow([["cp-bgen-corp-medimart", "cp-bgen-drone-repair-garage"]], DOCK_INFILL, eastBrX + 2, W - 3, t3Y, s3WalkY, "sidewalk", [0]);

    // Overhead Pipe Bridges, Skybridge & Cable Spans!
    b.placeOverheadArch("cp-v1-prop-skybridge-gantry", cx - 3, t2Y + 2);
    b.placeOverheadArch("cp-v1-prop-alley-pipe-arch", westBrX - 1, t2Y + 5);
    b.placeOverheadArch("cp-v1-prop-alley-pipe-arch", eastBrX - 1, t2Y + 5);
    b.placeOverheadSpan("cp-v1-over-pipe-bridge-4w", cx - 2, canalY + 4, ["catwalk", "sidewalk", "tarmac"]);
    b.placeOverheadSpan("cp-v1-over-cable-sag-3w", westBrX - 1, t3Y - 4, ["sidewalk", "tarmac"]);
    b.placeOverheadSpan("cp-v1-over-cable-sag-3w", eastBrX - 1, t3Y - 4, ["sidewalk", "tarmac"]);

    b.hugStorefrontClutter("canal_docks", ["sidewalk", "tarmac", "catwalk"]);
    b.fillPartyCracks(["sidewalk", "tarmac", "catwalk"]);

    // Canal Bollards, Hazard Stripes, Chiller Skids, Fenced Yards, Maglev, APCs & Cargo Trikes!
    b.lineHorizontal(["cp-v1-prop-hazard-bollard-row", "cp-v1-prop-neon-barricade-h"], 3, W - 6, canalY - 1, 5, ["sidewalk", "tarmac"], 0);
    b.lineHorizontal(
      [
        "cp-v1-prop-cooling-chiller-skid",
        "cp-v1-prop-delivery-drone-pad",
        "cp-v1-prop-cable-spool-wooden",
        "cp-v1-prop-olive-wood-crates",
        "cp-v1-prop-rusty-drum-trio",
        "cp-v1-prop-chainlink-fence-h",
      ],
      3,
      W - 6,
      canalY + 4,
      5,
      ["sidewalk", "tarmac"],
      0,
    );
    b.placeProp("cp-v1-prop-maglev-car", 3, H - 4, ["tarmac", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-chainlink-yard-l", W - 6, H - 4, ["tarmac", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-corp-apc-r", W - 12, H - 3, ["tarmac", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-cargo-trike-r", 11, H - 3, ["tarmac", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-spinner-police-r", westBrX + 2, H - 3, ["tarmac", "sidewalk"], 0);
    b.placeProp("cp-v1-prop-trauma-van-r", eastBrX - 6, H - 3, ["tarmac", "sidewalk"], 0);

    for (let x = 4; x < W - 8; x += 9) {
      b.placeDecal("cp-v1-decal-hazard-stripe", x, canalY - 1, ["sidewalk", "tarmac"]);
    }

    b.scatterProps(
      [
        "cp-v1-prop-olive-wood-crates",
        "cp-v1-prop-rusty-drum-trio",
        "cp-v1-prop-gas-cylinder-rack",
        "cp-v1-prop-cable-spool-wooden",
        "cp-v1-prop-police-drone-dock",
        "cp-v1-prop-concrete-jersey-barrier",
        "cp-v1-prop-traffic-cone-pair",
      ],
      24,
      ["sidewalk", "tarmac", "catwalk"],
      0,
    );
    b.decorateStreetHardwareAndReflections(8, 15, ["sidewalk", "tarmac", "catwalk"]);
  } else if (style === "megacorp_plaza") {
    // ── 3-Tier Monumental Corporate Citadel + Drone Docks, Security Checkpoints, Holo Ribbons & Concourse ──
    const t1Y = H >= 42 ? 12 : 9;
    const s1WalkY = t1Y + 2;
    const t2Y = Math.min(H - 15, t1Y + 12);
    const s2WalkY = t2Y + 2;
    const t3Y = H - 7;
    const s3WalkY = t3Y + 2;
    const courtHalf = 6;

    b.paintRounded({ x: 2, y: 2, w: W - 4, h: H - 4 }, "plaza", 2);
    b.paintRounded({ x: cx - 5, y: t1Y + 3, w: 4, h: 6 }, "turf", 1);
    b.paintRounded({ x: cx + 1, y: t1Y + 3, w: 4, h: 6 }, "turf", 1);

    b.roadCorridor(cx, H - 1, cx, s1WalkY, 4, "plaza", 2);
    b.roadCorridor(3, s1WalkY, W - 4, s1WalkY, 1, "plaza", 1);
    b.roadCorridor(3, s2WalkY, W - 4, s2WalkY, 1, "plaza", 1);
    b.roadCorridor(3, s3WalkY, W - 4, s3WalkY, 1, "plaza", 1);

    const CORP_INFILL = [
      "cp-bgen-corp-medimart",
      "cp-bgen-netrunner-cafe",
      "cp-bgen-synth-bd-bar",
      "cp-bgen-cyber-pawnshop",
      "cp-bgen-neon-konbini-24h",
      "cp-bgen-drone-repair-garage",
    ];

    const hqId = H >= 42 && pal.kit("cp-bgen-megacorp-arcology-spire")
      ? "cp-bgen-megacorp-arcology-spire"
      : "cp-bgen-corp-medimart";
    const hqW = pal.kit(hqId)?.width ?? 15;
    const hqX = cx - Math.floor(hqW / 2);
    b.placeBuildingFlush([hqId, "cp-bgen-corp-medimart"], hqX, t1Y, s1WalkY, "plaza", true);
    b.packBlockRow([["cp-bgen-corp-medimart", "cp-bgen-netrunner-cafe"]], CORP_INFILL, 2, hqX - 1, t1Y, s1WalkY, "plaza", [1, 0]);
    b.packBlockRow([["cp-bgen-nightmarket-tech-arcade", "cp-bgen-synth-bd-bar"]], CORP_INFILL, hqX + hqW + 1, W - 3, t1Y, s1WalkY, "plaza", [0, 1]);

    b.packBlockRow([["cp-bgen-megacorp-arcology-spire", "cp-bgen-corp-medimart", "cp-bgen-netrunner-cafe"]], CORP_INFILL, 2, cx - courtHalf - 1, t2Y, s2WalkY, "plaza", [0, 1]);
    b.packBlockRow([["cp-bgen-trauma-ripperdoc-clinic", "cp-bgen-synth-bd-bar", "cp-bgen-cyber-pawnshop"]], CORP_INFILL, cx + courtHalf + 1, W - 3, t2Y, s2WalkY, "plaza", [0, 1]);

    b.packBlockRow(
      [["cp-bgen-corp-medimart", "cp-bgen-netrunner-cafe"], ["cp-v1-bld-subway-neon-entrance", "cp-bgen-neon-konbini-24h"]],
      CORP_INFILL,
      2,
      cx - 4,
      t3Y,
      s3WalkY,
      "plaza",
      [0, 1],
    );
    b.packBlockRow(
      [["cp-v1-bld-subway-neon-entrance", "cp-bgen-synth-bd-bar"], ["cp-bgen-drone-repair-garage", "cp-bgen-ripperdoc-parlor"]],
      CORP_INFILL,
      cx + 3,
      W - 3,
      t3Y,
      s3WalkY,
      "plaza",
      [1, 0],
    );

    b.placeProp("cp-v1-bld-holo-obelisk-tower", cx - 5, t1Y + 2, ["turf", "plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-holo-koi-fountain", cx + 2, t1Y + 4, ["turf", "plaza", "pavement"], 0);
    b.placeOverheadArch("cp-v1-prop-skybridge-gantry", cx - 3, t2Y + 2);
    b.placeOverheadSpan("cp-v1-over-holo-ribbon-4w", cx - 2, s1WalkY - 1, ["plaza", "pavement"]);
    b.placeOverheadSpan("cp-v1-over-holo-ribbon-4w", cx - 2, s3WalkY - 1, ["plaza", "pavement"]);

    b.hugStorefrontClutter("megacorp_plaza", ["plaza", "pavement", "turf"]);
    b.fillPartyCracks(["plaza", "pavement"]);

    b.placeProp("cp-v1-prop-checkpoint-gate", 3, H - 4, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-corp-apc-r", W - 9, H - 3, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-trauma-van-r", W - 15, H - 3, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-spinner-police-r", 10, H - 3, ["plaza", "pavement"], 0);
    b.placeProp("cp-v1-prop-scooter-row-3", 16, H - 3, ["plaza", "pavement"], 0);
    b.lineHorizontal(
      [
        "cp-v1-prop-police-drone-dock",
        "cp-v1-prop-holo-ad-totem-cyan",
        "cp-v1-prop-concrete-bench-led",
        "cp-v1-prop-security-mech-turret",
        "cp-v1-prop-holo-ad-totem-pink",
      ],
      3,
      W - 6,
      t2Y + 3,
      5,
      ["plaza", "pavement", "turf"],
      0,
    );
    b.placeDecal("cp-v1-decal-crosswalk-h", cx - 2, H - 4, ["plaza", "pavement"]);

    b.scatterProps(
      [
        "cp-v1-nat-bio-ginkgo-tree",
        "cp-v1-nat-bamboo-led-box",
        "cp-v1-prop-concrete-bench-led",
        "cp-v1-prop-police-drone-dock",
        "cp-v1-prop-holo-ad-totem-cyan",
        "cp-v1-prop-hazard-bollard-row",
        "cp-v1-prop-data-terminal-booth",
      ],
      28,
      ["turf", "plaza", "pavement"],
      0,
    );
    b.decorateStreetHardwareAndReflections(6, 12, ["plaza", "pavement"]);
  } else {
    // ── cyber_mall: 3-Tier Glass Cyber-Galleria + Gachapon/Arcade Banks, Kiosks, Scooter Rows & Holo Ribbons ──
    const t1Y = H >= 40 ? 8 : 7;
    const s1WalkY = t1Y + 2;
    const t2Y = Math.min(H - 16, t1Y + 11);
    const s2WalkY = t2Y + 2;
    const t3Y = H - 7;
    const s3WalkY = t3Y + 2;
    const westPromX = Math.max(10, Math.floor((cx - 3) * 0.5));
    const eastPromX = Math.min(W - 11, cx + 3 + Math.floor((W - cx - 5) * 0.5));

    b.paintRounded({ x: 2, y: 2, w: W - 4, h: H - 4 }, "plaza", 2);
    b.paintRounded({ x: cx - 7, y: t1Y + 3, w: 4, h: 4 }, "turf", 1);
    b.paintRounded({ x: cx + 3, y: t1Y + 3, w: 4, h: 4 }, "turf", 1);

    b.roadCorridor(cx, H - 1, cx, s1WalkY, 4, "plaza", 2);
    b.roadCorridor(westPromX, H - 2, westPromX, s1WalkY, 3, "plaza", 1);
    b.roadCorridor(eastPromX, H - 2, eastPromX, s1WalkY, 3, "plaza", 1);
    b.roadCorridor(3, s1WalkY, W - 4, s1WalkY, 1, "plaza", 1);
    b.roadCorridor(3, s2WalkY, W - 4, s2WalkY, 1, "plaza", 1);
    b.roadCorridor(3, s3WalkY, W - 4, s3WalkY, 1, "plaza", 1);

    const MALL_INFILL = [
      "cp-bgen-corp-medimart",
      "cp-bgen-netrunner-cafe",
      "cp-bgen-neon-konbini-24h",
      "cp-bgen-synth-bd-bar",
      "cp-bgen-cyber-pawnshop",
      "cp-bgen-ripperdoc-parlor",
      "cp-bgen-kowloon-ramen-block",
    ];

    const compactMall = W < CYBERPUNK_DEFAULT_SIZE.cyber_mall.w;
    const atrium = ["cp-bgen-megacorp-arcology-spire", "cp-bgen-corp-medimart", ...b.districtBuildingIds]
      .map((id) => pal.kit(id))
      .find((kit) => kit && kit.height <= t1Y && (compactMall ? kit.width === 6 : kit.width >= 8));
    const placedAtrium = atrium && b.placeBuildingFlush(
      [atrium.id], cx - Math.floor(atrium.width / 2), t1Y, s1WalkY, "plaza", true,
    );
    b.packBlockRow([["cp-bgen-synth-bd-bar", "cp-bgen-corp-medimart", "cp-bgen-netrunner-cafe"]], MALL_INFILL, 2, placedAtrium ? placedAtrium.rect.x - 1 : W - 3, t1Y, s1WalkY, "plaza", [0, 1]);
    if (placedAtrium) {
      b.packBlockRow([["cp-bgen-neon-konbini-24h", "cp-bgen-drone-repair-garage", "cp-bgen-netrunner-cafe"]], MALL_INFILL, placedAtrium.rect.x + placedAtrium.rect.w + 1, W - 3, t1Y, s1WalkY, "plaza", [1, 0]);
    }

    b.packBlockRow([["cp-bgen-nightmarket-tech-arcade", "cp-bgen-corp-medimart", "cp-bgen-netrunner-cafe"]], MALL_INFILL, 2, westPromX - 2, t2Y, s2WalkY, "plaza", [0]);
    b.packBlockRow([["cp-bgen-syndicate-club-courtyard", "cp-bgen-neon-konbini-24h", "cp-bgen-kowloon-ramen-block"]], MALL_INFILL, westPromX + 2, cx - 4, t2Y, s2WalkY, "plaza", [0]);
    b.packBlockRow([["cp-bgen-netrunner-cafe", "cp-bgen-synth-bd-bar", "cp-bgen-kowloon-ramen-block"]], MALL_INFILL, cx + 3, eastPromX - 2, t2Y, s2WalkY, "plaza", [0]);
    b.packBlockRow([["cp-bgen-corp-medimart", "cp-bgen-cyber-pawnshop", "cp-bgen-netrunner-cafe"]], MALL_INFILL, eastPromX + 2, W - 3, t2Y, s2WalkY, "plaza", [0]);

    b.packBlockRow([["cp-bgen-drone-repair-garage", "cp-bgen-netrunner-cafe", "cp-bgen-ripperdoc-parlor"]], MALL_INFILL, 2, westPromX - 2, t3Y, s3WalkY, "plaza", [0]);
    b.packBlockRow([["cp-bgen-synth-bd-bar", "cp-bgen-cyber-pawnshop", "cp-bgen-kowloon-ramen-block"]], MALL_INFILL, westPromX + 2, cx - 4, t3Y, s3WalkY, "plaza", [0]);
    b.packBlockRow([["cp-v1-bld-subway-neon-entrance", "cp-bgen-netrunner-cafe"]], MALL_INFILL, cx + 3, eastPromX - 2, t3Y, s3WalkY, "plaza", [1]);
    b.packBlockRow([["cp-bgen-corp-medimart", "cp-bgen-neon-konbini-24h", "cp-bgen-ripperdoc-parlor"]], MALL_INFILL, eastPromX + 2, W - 3, t3Y, s3WalkY, "plaza", [0]);

    b.placeOverheadArch("cp-v1-prop-skybridge-gantry", cx - 3, t1Y + 2);
    b.placeOverheadSpan("cp-v1-over-holo-ribbon-4w", cx - 2, t2Y - 3, ["plaza", "pavement"]);
    b.placeOverheadSpan("cp-v1-over-banner-cyber-4w", cx - 2, t3Y - 3, ["plaza", "pavement"]);
    b.placeOverheadSpan("cp-v1-over-cable-neon-4w", westPromX - 1, t2Y + 4, ["plaza", "pavement"]);
    b.placeProp("cp-v1-prop-holo-koi-fountain", cx + 2, t2Y + 3, ["plaza", "pavement"], 0);

    b.hugStorefrontClutter("cyber_mall", ["plaza", "pavement", "turf"]);
    b.fillPartyCracks(["plaza", "pavement"]);

    b.placeProp("cp-v1-prop-newsstand-kiosk", 3, H - 4, ["plaza", "pavement"], 0);
    b.placeHawkerVignette("cp-v1-prop-yatai-drink-bar", W - 10, H - 4, ["plaza", "pavement"]);
    b.lineHorizontal(
      [
        "cp-v1-prop-scooter-row-3",
        "cp-v1-prop-neon-coupe-r",
        "cp-v1-prop-cyber-rickshaw",
        "cp-v1-prop-cyber-taxi-r",
      ],
      8,
      W - 14,
      H - 3,
      7,
      ["plaza", "pavement"],
      0,
    );
    b.scatterProps(
      [
        "cp-v1-nat-neon-sakura-tree",
        "cp-v1-nat-hydroponic-planter",
        "cp-v1-nat-bamboo-led-box",
        "cp-v1-prop-gachapon-bank",
        "cp-ogv2-prop-arcade-duo-outdoor",
        "cp-v1-prop-concrete-bench-led",
        "cp-v1-prop-holo-ad-totem-pink",
        "cp-v1-prop-data-terminal-booth",
      ],
      26,
      ["turf", "plaza", "pavement"],
      0,
    );
    b.decorateStreetHardwareAndReflections(6, 12, ["plaza", "pavement"]);
  }

  // 신규 굽기 야외 사이버펑크 기물 자동 반영: 컴포저 고정 목록에 없는 신규 야외 소품·차량을 시드별로 안전하게 합류시킨다.
  const placedProps = new Set(b.props.map((p) => p.kit));
  const extraOutdoorProps = pal.discover?.({
    role: "prop",
    forbidEntrance: true,
    exclude: /실내|indoor|interior|모듈 부품|modular-part|bgen-part|-in-|-iwall-|-over-|-decal-|-sign-|-bay-|-win-|-door-|-roof-|arch|gantry|fence-v|canal|bridge|manhole/iu,
    minWidth: 1,
    maxWidth: 4,
    minHeight: 1,
    maxHeight: 3,
    excludeIds: placedProps,
  }) ?? [];
  if (extraOutdoorProps.length) {
    const picked = rotatePool(extraOutdoorProps, seed * 3 + style.length).slice(0, 6);
    const allowAuto: readonly Use[] = style === "megacorp_plaza" || style === "cyber_mall"
      ? ["plaza", "pavement", "sidewalk"]
      : ["sidewalk", "alley", "plaza", "pavement", "tarmac"];
    b.scatterProps(picked, Math.min(6, picked.length * 2), allowAuto, 0);
  }

  const baseLower = b.finalizeGround();

  const start: CyberpunkCell = { x: cx, y: H - 2 };
  return { lower: b.lower, upper: b.upper, buildings: b.buildings, start, props: b.props, placements: b.recorder.build(baseLower) };
}
