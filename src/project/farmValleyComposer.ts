// 농장·목장 힐링 라이프 (farm_valley) 독립 결정론 작곡기 —
// Carbon 4×4 심리스 지형((y%4)*4 + (x%4)) + 4종 47-블롭 오토타일(8-bit canonical variantMap + mask==255 interiorVariants) +
// 엄격한 2D 충돌 방지 스탬퍼 기반 스타듀·목장이야기급 3대 레퍼런스 씬 작곡.
import type { AutotileGroup, StructureKitDef, TilesetDef } from "./types";

export type FarmValleyStyle =
  | "homestead_farm"
  | "orchard_winery_market"
  | "cozy_farmhouse_interior";

export const FARM_VALLEY_STYLES: readonly FarmValleyStyle[] = [
  "homestead_farm",
  "orchard_winery_market",
  "cozy_farmhouse_interior",
] as const;

export const FARM_VALLEY_STYLE_KO: Readonly<Record<FarmValleyStyle, string>> = {
  homestead_farm: "목초지 본가 농장·외양간·방목장·관개 밭단지",
  orchard_winery_market: "과수원·포도원·풍차 방앗간·양조장·직판장 장터",
  cozy_farmhouse_interior: "아늑한 농가 주방·벽난로 침실·외양간 공방 실내",
};

export const FARM_VALLEY_MIN_SIZE: Readonly<
  Record<FarmValleyStyle, { readonly w: number; readonly h: number }>
> = {
  homestead_farm: { w: 44, h: 36 },
  orchard_winery_market: { w: 44, h: 34 },
  cozy_farmhouse_interior: { w: 38, h: 28 },
};

export const FARM_VALLEY_DEFAULT_SIZE: Readonly<
  Record<FarmValleyStyle, { readonly w: number; readonly h: number }>
> = {
  homestead_farm: { w: 50, h: 40 },
  orchard_winery_market: { w: 48, h: 38 },
  cozy_farmhouse_interior: { w: 42, h: 32 },
};

export interface FarmValleyCell {
  readonly x: number;
  readonly y: number;
}

export interface FarmValleyRect {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
}

export interface FarmValleyPlacedBuilding {
  readonly kit: string;
  readonly name: string;
  readonly rect: FarmValleyRect;
  readonly doors: readonly FarmValleyCell[];
  readonly access: readonly FarmValleyCell[];
}

export interface FarmValleyAutotilePalette {
  readonly variantMap: Readonly<Record<string, number>>;
  readonly interior16?: readonly number[];
}

export interface FarmValleyPalette {
  readonly base4x4: Readonly<Record<string, readonly number[]>>;
  readonly autotiles: Readonly<Record<string, FarmValleyAutotilePalette>>;
  readonly kit: (id: string) => StructureKitDef | undefined;
  readonly pass: (tileId: number) => boolean;
}

export interface FarmValleySpec {
  readonly style: FarmValleyStyle;
  readonly width?: number;
  readonly height?: number;
  readonly seed?: number;
}

export interface FarmValleyResult {
  readonly width: number;
  readonly height: number;
  readonly lower: number[];
  readonly upper: number[];
  readonly buildings: FarmValleyPlacedBuilding[];
  readonly start: FarmValleyCell;
  readonly exits: FarmValleyCell[];
  readonly props: { readonly kit: string; readonly x: number; readonly y: number }[];
  readonly notes: string[];
}

const BUILDING_LABELS: Readonly<Record<string, string>> = {
  "fm-bgen-homestead-veranda-manor": "목장주 통나무 베란다 본채",
  "fm-bgen-gambrel-barn-silo": "붉은 갬브럴 대외양간·곡물 사일로",
  "fm-bgen-glass-conservatory-cloister": "왕립 유리 화훼 대온실 중정원",
  "fm-bgen-harvest-market-arcade": "추수 직거래 파머스 마켓 회랑",
  "fm-bgen-windmill-winery-terrace": "언덕 풍차 와이너리 양조장",
  "fm-bgen-equestrian-stable-courtyard": "승마 목장 마구간 중정",
  "fm-bld-farmhouse-cottage": "박공 농가 본채",
  "fm-bld-red-gambrel-barn": "클래식 붉은 외양간",
  "fm-bld-stone-grain-silo": "석조 곡물 사일로",
  "fm-bld-dutch-windmill": "네 날개 풍차 방앗간",
  "fm-bld-glass-greenhouse": "백색 철골 유리 온실",
  "fm-bld-farmers-market-hall": "농산물 직판장 상점",
  "fm-bld-winery-brewery": "수제 양조장 공방",
};

const AUTOTILE_IDS = {
  dirt: "fm-at-dirt-on-grass",
  cobble: "fm-at-cobble-on-grass",
  soil: "fm-at-soil-on-grass",
  water: "fm-at-water-on-grass",
} as const;

const TERRAIN_KIT_IDS = {
  grass: "fm-ter-meadow-grass",
  dirt: "fm-ter-dirt-lane",
  soil: "fm-ter-tilled-soil",
  cobble: "fm-ter-cobble-yard",
  water: "fm-ter-stream-water",
  pine: "fm-ter-pine-floor",
} as const;

type GroundMat = "void" | "grass" | "dirt" | "cobble" | "soil" | "water" | "pine";

function mulberry(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function farmValleyPaletteFromTileset(
  ts: Pick<TilesetDef, "tileGroups" | "structureKits"> & {
    readonly autotileGroups?: readonly AutotileGroup[];
    readonly passability?: TilesetDef["passability"];
  },
): FarmValleyPalette {
  const base4x4: Record<string, readonly number[]> = {};
  for (const g of ts.tileGroups ?? []) {
    if (g.id.startsWith("fm:fm-ter-") && g.tileIds.length === 16) {
      base4x4[g.id.slice(3)] = g.tileIds;
    }
  }
  const kits = new Map<string, StructureKitDef>();
  for (const k of ts.structureKits ?? []) {
    kits.set(k.id, k);
    if (k.id.startsWith("fm-ter-") && k.width === 4 && k.height === 4 && !base4x4[k.id]) {
      const flat: number[] = [];
      for (const r of k.rows) {
        for (let c = 0; c < 4; c++) flat.push(r.tiles[c] ?? 0);
      }
      if (flat.length === 16) base4x4[k.id] = flat;
    }
  }

  const autotiles: Record<string, FarmValleyAutotilePalette> = {};
  for (const ag of ts.autotileGroups ?? []) {
    if (ag.id.startsWith("fm-at-")) {
      const int0 = ag.interiorVariants?.[0];
      autotiles[ag.id] = {
        variantMap: ag.variantMap,
        ...(int0 && int0.length === 16 ? { interior16: int0 } : {}),
      };
    }
  }

  const passArr = ts.passability;
  const pass = (tileId: number): boolean => {
    if (tileId < 0) return true;
    if (!passArr || tileId >= passArr.length) return true;
    const p = passArr[tileId];
    return Boolean(p && p.up && p.down && p.left && p.right);
  };

  return {
    base4x4,
    autotiles,
    kit: (id: string) => kits.get(id.startsWith("fm-") ? id : `fm-${id}`),
    pass,
  };
}

class FarmBoard {
  readonly lower: number[];
  readonly upper: number[];
  readonly groundMat: GroundMat[];
  readonly occupied: boolean[];
  readonly reserved: boolean[];
  readonly buildings: FarmValleyPlacedBuilding[] = [];
  readonly props: { readonly kit: string; readonly x: number; readonly y: number }[] = [];
  readonly notes: string[] = [];
  readonly flipX: boolean;

  constructor(
    readonly W: number,
    readonly H: number,
    readonly pal: FarmValleyPalette,
    readonly rng: () => number,
    defaultMat: GroundMat,
    flipX = false,
  ) {
    this.flipX = flipX;
    this.lower = new Array(W * H).fill(-1);
    this.upper = new Array(W * H).fill(-1);
    this.groundMat = new Array(W * H).fill(defaultMat);
    this.occupied = new Array(W * H).fill(false);
    this.reserved = new Array(W * H).fill(false);
  }

  private mx(x: number, w = 1): number {
    return this.flipX ? this.W - x - w : x;
  }

  mapCell(c: FarmValleyCell): FarmValleyCell {
    return { x: this.mx(c.x, 1), y: c.y };
  }

  inBounds(x: number, y: number): boolean {
    return x >= 0 && y >= 0 && x < this.W && y < this.H;
  }

  paintRect(r: FarmValleyRect, mat: GroundMat): void {
    const x0 = this.mx(r.x, r.w);
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = x0; x < x0 + r.w; x++) {
        if (!this.inBounds(x, y)) continue;
        this.groundMat[y * this.W + x] = mat;
      }
    }
  }

  paintRoadH(x0: number, x1: number, y: number, thickness = 3, mat: GroundMat = "dirt"): void {
    const xa = Math.min(x0, x1);
    const xb = Math.max(x0, x1);
    this.paintRect({ x: xa, y, w: xb - xa + 1, h: thickness }, mat);
  }

  paintRoadV(x: number, y0: number, y1: number, thickness = 3, mat: GroundMat = "dirt"): void {
    const ya = Math.min(y0, y1);
    const yb = Math.max(y0, y1);
    this.paintRect({ x, y: ya, w: thickness, h: yb - ya + 1 }, mat);
  }

  private reserveRaw(r: FarmValleyRect): void {
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        if (this.inBounds(x, y)) {
          this.reserved[y * this.W + x] = true;
        }
      }
    }
  }

  reserve(r: FarmValleyRect): void {
    this.reserveRaw({ ...r, x: this.mx(r.x, r.w) });
  }

  private phaseTile(kitId: string, x: number, y: number, fallback = 1): number {
    const arr = this.pal.base4x4[kitId];
    if (!arr || arr.length < 16) return fallback;
    const phase = (((y % 4) + 4) % 4) * 4 + (((x % 4) + 4) % 4);
    return arr[phase] ?? fallback;
  }

  /**
   * Resolve base 4x4 terrain and all 4 47-blob 8-bit autotiles:
   * N=1, NE=2(if N&E), E=4, SE=8(if S&E), S=16, SW=32(if S&W), W=64, NW=128(if N&W),
   * and interiorVariants[0][(y%4)*4 + (x%4)] when mask == 255.
   */
  finalizeGround(): void {
    for (let y = 0; y < this.H; y++) {
      for (let x = 0; x < this.W; x++) {
        const idx = y * this.W + x;
        const mat = this.groundMat[idx]!;
        if (mat === "void") {
          this.lower[idx] = -1;
          continue;
        }
        if (mat === "grass") {
          this.lower[idx] = this.phaseTile(TERRAIN_KIT_IDS.grass, x, y, 1);
          continue;
        }
        if (mat === "pine") {
          this.lower[idx] = this.phaseTile(TERRAIN_KIT_IDS.pine, x, y, 81);
          continue;
        }

        const atId = AUTOTILE_IDS[mat];
        const fallbackKit = TERRAIN_KIT_IDS[mat];
        const fallbackTile = this.phaseTile(fallbackKit, x, y, 1);
        const at = this.pal.autotiles[atId];
        if (!at) {
          this.lower[idx] = fallbackTile;
          continue;
        }

        const same = (nx: number, ny: number): boolean => {
          if (!this.inBounds(nx, ny)) return true;
          return this.groundMat[ny * this.W + nx] === mat;
        };

        const n = same(x, y - 1);
        const e = same(x + 1, y);
        const s = same(x, y + 1);
        const w = same(x - 1, y);

        let mask = 0;
        if (n) mask |= 1;
        if (n && e && same(x + 1, y - 1)) mask |= 2;
        if (e) mask |= 4;
        if (s && e && same(x + 1, y + 1)) mask |= 8;
        if (s) mask |= 16;
        if (s && w && same(x - 1, y + 1)) mask |= 32;
        if (w) mask |= 64;
        if (n && w && same(x - 1, y - 1)) mask |= 128;

        const phase = (y % 4) * 4 + (x % 4);
        if (mask === 255 && at.interior16 && at.interior16.length === 16) {
          this.lower[idx] = at.interior16[phase]!;
        } else {
          this.lower[idx] =
            at.variantMap[String(mask)] ??
            (at.interior16 ? at.interior16[phase] : undefined) ??
            at.variantMap["255"] ??
            fallbackTile;
        }
      }
    }
  }

  canPlaceKit(
    kitId: string,
    x: number,
    y: number,
    opts?: {
      readonly margin?: number;
      readonly allowMats?: readonly GroundMat[];
      readonly ignoreReserved?: boolean;
    },
  ): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    const margin = opts?.margin ?? 0;
    const allowMats = opts?.allowMats;
    const ignoreReserved = opts?.ignoreReserved ?? false;

    if (x < 0 || y < 0 || x + kit.width > this.W || y + kit.height > this.H) {
      return false;
    }

    for (let cy = y - margin; cy < y + kit.height + margin; cy++) {
      for (let cx = x - margin; cx < x + kit.width + margin; cx++) {
        const inside = cx >= x && cy >= y && cx < x + kit.width && cy < y + kit.height;
        if (!this.inBounds(cx, cy)) {
          if (inside) return false;
          continue;
        }
        const idx = cy * this.W + cx;
        if (inside) {
          if (this.occupied[idx] || this.upper[idx]! >= 0) return false;
          if (!ignoreReserved && this.reserved[idx]) return false;
          if (allowMats && !allowMats.includes(this.groundMat[idx]!)) return false;
        } else {
          if (this.occupied[idx]) return false;
        }
      }
    }
    return true;
  }

  private writeKitCells(kit: StructureKitDef, x: number, y: number): void {
    for (let ry = 0; ry < kit.height; ry++) {
      const row = kit.rows[ry];
      if (!row) continue;
      for (let rx = 0; rx < kit.width; rx++) {
        const cx = x + rx;
        const cy = y + ry;
        if (!this.inBounds(cx, cy)) continue;
        const idx = cy * this.W + cx;
        this.occupied[idx] = true;
        const lo = row.tiles[rx] ?? -1;
        const up = row.upperTiles?.[rx] ?? -1;
        if (lo >= 0) this.lower[idx] = lo;
        if (up >= 0) this.upper[idx] = up;
      }
    }
  }

  placeBuilding(kitId: string, x: number, y: number): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    const bx = this.mx(x, kit.width);
    if (
      !this.canPlaceKit(kitId, bx, y, {
        allowMats: ["grass", "dirt", "cobble", "soil"],
        ignoreReserved: true,
      })
    ) {
      return false;
    }
    this.writeKitCells(kit, bx, y);

    const ent = (kit.parts ?? []).find((p) => p.kind === "entrance") as
      | { readonly dx?: number; readonly dy?: number; readonly w?: number }
      | undefined;
    const doorDx = ent?.dx ?? Math.floor((kit.width - 1) / 2);
    const doorDy = ent?.dy ?? kit.height - 1;
    const doorW = ent?.w ?? 1;

    const doors: FarmValleyCell[] = [];
    const access: FarmValleyCell[] = [];
    for (let i = 0; i < doorW; i++) {
      const dx = bx + doorDx + i;
      const dy = y + doorDy;
      doors.push({ x: dx, y: dy });
      if (this.inBounds(dx, dy + 1)) {
        access.push({ x: dx, y: dy + 1 });
        this.reserveRaw({ x: dx, y: dy + 1, w: 1, h: Math.max(2, y + kit.height - dy + 1) });
      }
    }

    this.buildings.push({
      kit: kit.id,
      name: BUILDING_LABELS[kit.id] ?? kit.name ?? kit.id,
      rect: { x: bx, y, w: kit.width, h: kit.height },
      doors,
      access,
    });
    return true;
  }

  placeBuildingChoice(
    kitIds: readonly string[],
    x: number,
    y: number,
    shifts: readonly [number, number][] = [[0, 0], [0, -1], [-1, 0], [1, 0], [-2, -1], [2, -1]],
  ): string | undefined {
    for (const id of kitIds) {
      for (const [sx, sy] of shifts) {
        if (this.placeBuilding(id, x + sx, y + sy)) return id;
      }
    }
    return undefined;
  }

  placeProp(
    kitId: string,
    x: number,
    y: number,
    opts?: {
      readonly margin?: number;
      readonly allowMats?: readonly GroundMat[];
      readonly ignoreReserved?: boolean;
    },
  ): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    const px = this.mx(x, kit.width);
    const defaultAllow: readonly GroundMat[] = ["grass", "dirt", "cobble", "soil", "pine"];
    if (
      !this.canPlaceKit(kitId, px, y, {
        margin: opts?.margin ?? 0,
        allowMats: opts?.allowMats ?? defaultAllow,
        ignoreReserved: opts?.ignoreReserved ?? false,
      })
    ) {
      return false;
    }
    this.writeKitCells(kit, px, y);
    this.props.push({ kit: kit.id, x: px, y });
    return true;
  }

  placeBridge(kitId: string, x: number, y: number): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    const bx = this.mx(x, kit.width);
    if (
      !this.canPlaceKit(kitId, bx, y, {
        allowMats: ["grass", "dirt", "cobble", "water"],
        ignoreReserved: true,
      })
    ) {
      return false;
    }
    this.writeKitCells(kit, bx, y);
    this.props.push({ kit: kit.id, x: bx, y });
    // Reserve west and east walkway approaches at middle row (y + 1)
    this.reserveRaw({ x: bx - 1, y: y + 1, w: 1, h: 1 });
    this.reserveRaw({ x: bx + kit.width, y: y + 1, w: 1, h: 1 });
    return true;
  }

  /**
   * Stamp a continuous, gap-free, impassable vertical ranch fence column from yTop..yBot
   * using solid full-height rail/post cells (dy=1..3 of `fm-fence-wood-v`, skipping passable dy=0).
   */
  placeSolidFenceColumn(x: number, yTop: number, yBot: number): boolean {
    const kit = this.pal.kit("fm-fence-wood-v");
    if (!kit || kit.height < 4) return false;
    const fx = this.mx(x, 1);
    if (fx < 0 || fx >= this.W || yTop < 0 || yBot >= this.H || yTop > yBot) return false;
    for (let cy = yTop; cy <= yBot; cy++) {
      const idx = cy * this.W + fx;
      if (this.occupied[idx] || this.upper[idx]! >= 0) return false;
    }
    for (let cy = yTop; cy <= yBot; cy++) {
      const idx = cy * this.W + fx;
      const ry = cy === yBot ? 3 : (cy - yTop) % 2 === 0 ? 2 : 1;
      const row = kit.rows[ry]!;
      this.occupied[idx] = true;
      const lo = row.tiles[0] ?? -1;
      const up = row.upperTiles?.[0] ?? -1;
      if (lo >= 0) this.lower[idx] = lo;
      if (up >= 0) this.upper[idx] = up;
    }
    this.props.push({ kit: kit.id, x: fx, y: yTop });
    return true;
  }
}

function buildHomesteadFarm(
  W: number,
  H: number,
  pal: FarmValleyPalette,
  rng: () => number,
  seed: number,
): FarmValleyResult {
  const flipX = seed !== 1 && rng() < 0.5;
  const b = new FarmBoard(W, H, pal, rng, "grass", flipX);
  const cropRot = seed === 1 ? 0 : Math.floor(rng() * 4);
  const shortCrops = ["fm-crop-golden-wheat", "fm-crop-strawberry-rows", "fm-crop-tomato-trellis", "fm-crop-pumpkin-patch"] as const;
  const crop = (idx: number) => shortCrops[(idx + cropRot) % shortCrops.length]!;
  const swapTall = seed !== 1 && rng() < 0.5;
  const tallA = swapTall ? "fm-crop-sunflower-bed" : "fm-crop-corn-stalks";
  const tallB = swapTall ? "fm-crop-corn-stalks" : "fm-crop-sunflower-bed";
  const swapTrees = seed !== 1 && rng() < 0.5;
  const treeA = swapTrees ? "fm-tree-peach-blossom" : "fm-tree-apple-orchard";
  const treeB = swapTrees ? "fm-tree-apple-orchard" : "fm-tree-peach-blossom";

  //Scale-adaptive anchor coordinates (authored natively for 50x40, adapts cleanly to >=44x36)
  const creekX = W - 10; // x=40..42 on W=50 (leaves x=43..49 east blossom meadow!)
  const creekSouthY = H - 6; // y=34..36 on H=40
  const creekExitX = Math.max(25, creekX - 13); // x=27..29 on W=50
  const mainRoadX = 19; // x=19..21 north-south spine
  const mainLaneY = 13; // y=13..15 east-west main farm lane
  const bridgeY = 13; // bridge at (creekX - 1, 13), aligned straight with mainLaneY (walkway at y=14)!

  // 1. Cobble farmyards & dirt farm road network
  // Farmhouse cobble courtyard (NW)
  b.paintRect({ x: 3, y: 6, w: 15, h: 7 }, "cobble");
  // Red Barn + Grain Silo cobble workyard (NC)
  b.paintRect({ x: 22, y: 6, w: 15, h: 7 }, "cobble");

  // Main horizontal dirt road straight across to the creek wood bridge
  b.paintRoadH(2, creekX - 1, mainLaneY, 3, "dirt");
  // East bank dirt trail after crossing bridge
  if (creekX + 4 < W - 1) {
    b.paintRect({ x: creekX + 3, y: bridgeY, w: Math.min(4, W - (creekX + 3) - 1), h: 3 }, "dirt");
    b.paintRoadV(creekX + 4, 8, Math.min(H - 9, 28), 3, "dirt");
  }

  // Main north-south central farm avenue exiting south
  b.paintRoadV(mainRoadX, 9, H - 1, 3, "dirt");
  // West field perimeter lane & south farmstand lane
  b.paintRoadV(1, mainLaneY, H - 6, 3, "dirt");
  b.paintRoadH(1, mainRoadX + 2, H - 7, 3, "dirt");

  // South-east pasture gate approach lane (connects central avenue to pasture south gate!)
  // Pasture spans x=24..37 (west post/rail col x=24, 12-tile interior span x=25..36, east post/rail col x=37)
  const pastX = 24;
  const pastY = 17;
  const pastGateX = pastX + 5; // centered gate at x=29..32 (walkable double leaves at x=30..31!)
  b.paintRoadH(mainRoadX + 2, pastGateX + 3, pastY + 13, 3, "dirt");
  b.paintRect({ x: pastGateX + 1, y: pastY + 11, w: 2, h: 3 }, "dirt");

  // 2. Irrigated Tilled Soil Plots (`fm-at-soil-on-grass`) padded by 1 tile around crop beds
  //    so every crop sits squarely on rich furrowed interior soil!
  // Plot NW & NE (y=16..21) + Plot SW & SE (y=24..31)
  b.paintRect({ x: 4, y: 16, w: 7, h: 6 }, "soil");
  b.paintRect({ x: 12, y: 16, w: 7, h: 6 }, "soil");
  b.paintRect({ x: 4, y: 24, w: 7, h: 8 }, "soil");
  b.paintRect({ x: 12, y: 24, w: 7, h: 8 }, "soil");
  // Small east-meadow sunflower soil bed if W >= 50
  if (creekX + 6 + 3 <= W) {
    b.paintRect({ x: creekX + 5, y: 18, w: 5, h: 5 }, "soil");
  }

  // 3. 3-tile-wide Crystal Creek (`fm-at-water-on-grass`) flowing N->S along east & bending across south-east
  b.paintRect({ x: creekX, y: 0, w: 3, h: creekSouthY + 3 }, "water");
  b.paintRect({ x: creekExitX, y: creekSouthY, w: creekX - creekExitX + 3, h: 3 }, "water");
  b.paintRect({ x: creekExitX, y: creekSouthY, w: 3, h: H - creekSouthY }, "water");

  // Resolve base meadow grass + all 4 8-bit 47-blob autotiles!
  b.finalizeGround();

  // Reserve south road entrance & main spine center
  const start: FarmValleyCell = { x: mainRoadX + 1, y: H - 3 };
  b.reserve({ x: mainRoadX, y: H - 4, w: 3, h: 4 });

  // 4. Creek Wood Bridge (`5x3` spanning the 3-tile-wide stream at `creekX..creekX+2` cleanly!)
  b.placeBridge("fm-str-creek-wood-bridge", creekX - 1, bridgeY);

  // 5. Landmark Farmstead Buildings (prioritize building-gen modular farmstead compounds)
  b.placeBuildingChoice(["fm-bgen-homestead-veranda-manor", "fm-bld-farmhouse-cottage"], 4, 1);
  const placedBarn = b.placeBuildingChoice(["fm-bgen-gambrel-barn-silo"], 22, 1);
  if (!placedBarn) {
    b.placeBuilding("fm-bld-stone-grain-silo", 22, 1);
    b.placeBuilding("fm-bld-red-gambrel-barn", 25, 1);
  }

  // Chicken Coop (3x3) & Poultry Yard beside Red Barn
  b.placeProp("fm-ogv2-chicken-coop", placedBarn ? 36 : 34, 3, { ignoreReserved: true });

  // 6. Closed, Leak-Free Fenced Livestock Pasture (`14x12` at x=24..37, y=17..28)
  //    - Interior horizontal span x=25..36 (3 x 4w intact kits)
  //    - Continuous solid vertical post/rail columns along x=24 and x=37 (y=17..28, zero gaps & zero passable leaks!)
  b.placeSolidFenceColumn(pastX, pastY, pastY + 11);
  b.placeSolidFenceColumn(pastX + 13, pastY, pastY + 11);
  // North interior fence: 3 x `fm-fence-wood-h` (4x2 at x=25, 29, 33)
  b.placeProp("fm-fence-wood-h", pastX + 1, pastY, { ignoreReserved: true });
  b.placeProp("fm-fence-wood-h", pastX + 5, pastY, { ignoreReserved: true });
  b.placeProp("fm-fence-wood-h", pastX + 9, pastY, { ignoreReserved: true });
  // South interior fence: `fm-fence-wood-h` + centered `fm-fence-wood-gate` + `fm-fence-wood-h`
  b.placeProp("fm-fence-wood-h", pastX + 1, pastY + 10, { ignoreReserved: true });
  b.placeProp("fm-fence-wood-gate", pastGateX, pastY + 10, { ignoreReserved: true });
  b.placeProp("fm-fence-wood-h", pastX + 9, pastY + 10, { ignoreReserved: true });

  // Inside Livestock Pasture (x=25..36, y=19..26): Windmill Water Trough, Hay Troughs, Hay Bale Stacks
  b.placeProp("fm-prop-water-windmill-trough", pastX + 9, pastY + 2, { ignoreReserved: true });
  b.placeProp("fm-ogv2-hay-trough", pastX + 1, pastY + 3, { ignoreReserved: true });
  b.placeProp("fm-ogv2-hay-trough", pastX + 5, pastY + 3, { ignoreReserved: true });
  b.placeProp("fm-prop-hay-bale-stack", pastX + 1, pastY + 7, { ignoreReserved: true });
  b.placeProp("fm-prop-hay-bale-stack", pastX + 9, pastY + 7, { ignoreReserved: true });

  // 7. Irrigated Tilled Crop Plots (strictly on `soil`!) + Scarecrow & Brass Sprinklers
  // Plot NW (soil x=4..10, y=16..21 -> crops at x=5..10, y=17..20)
  b.placeProp(crop(0), 5, 17, { allowMats: ["soil"] });
  b.placeProp(crop(0), 8, 17, { allowMats: ["soil"] });
  b.placeProp(crop(1), 5, 19, { allowMats: ["soil"] });
  b.placeProp(crop(1), 8, 19, { allowMats: ["soil"] });

  // Plot NE (soil x=12..18, y=16..21 -> crops at x=13..18, y=17..20)
  b.placeProp(crop(2), 13, 17, { allowMats: ["soil"] });
  b.placeProp(crop(2), 16, 17, { allowMats: ["soil"] });
  b.placeProp(crop(3), 13, 19, { allowMats: ["soil"] });
  b.placeProp(crop(3), 16, 19, { allowMats: ["soil"] });

  // Central Irrigation & Scarecrow Spine between upper and lower plots (y=22..23)
  b.placeProp("fm-prop-sprinkler-rig", 6, 22);
  b.placeProp("fm-prop-scarecrow", 10, 21);
  b.placeProp("fm-prop-sprinkler-rig", 15, 22);

  // Plot SW (soil x=4..10, y=24..31 -> tallA 3x3 + short 3x2)
  b.placeProp(tallA, 5, 25, { allowMats: ["soil"] });
  b.placeProp(tallA, 8, 25, { allowMats: ["soil"] });
  b.placeProp(crop(3), 5, 29, { allowMats: ["soil"] });
  b.placeProp(crop(0), 8, 29, { allowMats: ["soil"] });

  // Plot SE (soil x=12..18, y=24..31 -> tallB 3x3 + short 3x2)
  b.placeProp(tallB, 13, 25, { allowMats: ["soil"] });
  b.placeProp(tallB, 16, 25, { allowMats: ["soil"] });
  b.placeProp(crop(1), 13, 29, { allowMats: ["soil"] });
  b.placeProp(crop(2), 16, 29, { allowMats: ["soil"] });

  // 8. Farmhouse Courtyard, Barnyard Vehicles & Props
  b.placeProp("fm-prop-firewood-shed", 3, 5);
  b.placeProp("fm-prop-stone-roof-well", 4, 9);
  b.placeProp("fm-prop-doghouse-bowl", 15, 7);
  b.placeProp("fm-ogv2-shipping-bin", 15, 10);

  // Barnyard Tractor, Milk Churn Cart, Hay Stack, Potting Bench
  b.placeProp("fm-veh-farm-tractor", 33, 10);
  b.placeProp("fm-prop-milk-churn-cart", 22, 10);
  b.placeProp("fm-prop-hay-bale-stack", 34, 7);

  // South Roadside Welcome Vignette & Orchard Shade Trees
  b.placeProp(treeB, 2, 1);
  b.placeProp(treeA, 15, 1);
  b.placeProp(treeA, 37, 1);
  b.placeProp("fm-prop-produce-stand", 14, H - 4);
  b.placeProp("fm-prop-beehive-pair", 9, H - 3);
  b.placeProp(treeA, 3, H - 4);
  b.placeProp(treeB, 23, H - 5);

  // 9. East Creekside Blossom & Honeybee Meadow (across the wood bridge!)
  if (creekX + 7 <= W) {
    const ex = creekX + 4;
    b.placeProp(treeA, ex + 1, 2);
    b.placeProp(treeB, ex + 1, 7);
    b.placeProp("fm-prop-beehive-pair", ex + 2, 12);
    b.placeProp(tallB, creekX + 6, 19, { allowMats: ["soil", "grass"] });
    b.placeProp("fm-prop-beehive-pair", ex + 2, 24);
    b.placeProp(treeA, ex + 1, 28);
    b.placeProp(treeB, ex + 1, 33);
  }

  return {
    width: W,
    height: H,
    lower: b.lower,
    upper: b.upper,
    buildings: b.buildings,
    start: b.mapCell(start),
    exits: [
      b.mapCell({ x: mainRoadX, y: H - 1 }),
      b.mapCell({ x: mainRoadX + 1, y: H - 1 }),
      b.mapCell({ x: mainRoadX + 2, y: H - 1 }),
    ],
    props: b.props,
    notes: ["homestead_farm: 본가 농가·붉은 외양간·사일로·목책 방목장·관개 경작지·개울 목조 다리 완비"],
  };
}

function buildOrchardWineryMarket(
  W: number,
  H: number,
  pal: FarmValleyPalette,
  rng: () => number,
  seed: number,
): FarmValleyResult {
  const b = new FarmBoard(W, H, pal, rng, "grass", seed !== 1 && rng() < 0.5);

  const plazaX = 17;
  const plazaW = 15; // x=17..31 central cobblestone market plaza

  // 1. Cobblestone Market Plaza, Winery Forecourt, Greenhouse Apron & Windmill Yard
  b.paintRect({ x: 3, y: 7, w: 12, h: 4 }, "cobble"); // Greenhouse potting patio
  b.paintRect({ x: 16, y: 7, w: 22, h: 5 }, "cobble"); // Winery & Farmers Market Hall forecourt
  b.paintRect({ x: plazaX, y: 15, w: plazaW, h: 17 }, "cobble"); // Central Market Plaza
  b.paintRect({ x: 3, y: 20, w: 12, h: 6 }, "cobble"); // Grounded Dutch Windmill & Silo cobble courtyard

  // Dirt Orchard & Estate Boulevards (keep Winery/Market cobble forecourt x=16..37, y=7..11 100% unbroken!)
  b.paintRoadH(2, W - 3, 12, 3, "dirt"); // Main E-W boulevard
  b.paintRoadV(23, 32, H - 1, 3, "dirt"); // South exit road below Central Market Plaza
  b.paintRect({ x: 16, y: 7, w: 22, h: 5 }, "cobble");
  b.paintRect({ x: plazaX, y: 15, w: plazaW, h: 17 }, "cobble");
  b.paintRoadH(3, plazaX - 1, 26, 3, "dirt"); // West lane to Dutch Windmill

  // 2. Tilled Soil Plots (`fm-at-soil-on-grass`) padded by 1 tile:
  //    - Terraced Grape Pergola Vineyard (east, x=33..45, y=23..32)
  //    - Golden Wheat & Sunflower Mill Field (south-west, x=2..15, y=29..36)
  b.paintRect({ x: 33, y: 23, w: Math.min(13, W - 34), h: 9 }, "soil");
  b.paintRect({ x: 2, y: 29, w: 14, h: 7 }, "soil");

  // Organic stepped Spring Pond in SE corner (`fm-at-water-on-grass`)
  if (W >= 46 && H >= 36) {
    b.paintRect({ x: W - 10, y: H - 5, w: 8, h: 4 }, "water");
    b.paintRect({ x: W - 7, y: H - 6, w: 5, h: 4 }, "water");
  }

  b.finalizeGround();

  const start: FarmValleyCell = { x: 24, y: H - 3 };
  b.reserve({ x: 23, y: H - 4, w: 3, h: 4 });

  // 3. Signature Estate & Market Buildings (building-gen modular compounds first, legacy fallback on compact maps)
  b.placeBuildingChoice(["fm-bgen-glass-conservatory-cloister", "fm-bld-glass-greenhouse"], 2, 1);
  const marketPlaced = b.placeBuildingChoice(["fm-bgen-harvest-market-arcade"], 25, 1);
  if (!marketPlaced) {
    b.placeBuilding("fm-bld-winery-brewery", 17, 1);
    b.placeBuilding("fm-bld-farmers-market-hall", 29, 1);
  }
  const wineryPlaced = b.placeBuildingChoice(["fm-bgen-windmill-winery-terrace"], 2, 14);
  if (!wineryPlaced) {
    b.placeBuilding("fm-f18-bld-riverside-millhouse", 4, 15);
    b.placeBuilding("fm-bld-stone-grain-silo", 11, 15);
  }

  // 4. Greenhouse Potting & Seedling Zone (NW)
  b.placeProp("fm-ogv2-seed-potting-bench", 11, 2);
  b.placeProp("fm-ogv2-seed-potting-bench", 11, 5);
  b.placeProp("fm-prop-produce-stand", 4, 8);
  b.placeProp("fm-prop-sprinkler-rig", 12, 8);

  // 5. Winery Fermentation Courtyard (NC)
  b.placeProp("fm-ogv2-artisan-kegs", 25, 2);
  b.placeProp("fm-ogv2-artisan-kegs", 25, 5);
  b.placeProp("fm-prop-preserve-jars-rack", 14, 3);
  b.placeProp("fm-ogv2-artisan-kegs", 17, 9);
  b.placeProp("fm-ogv2-shipping-bin", 36, 5);

  // 6. Apple & Peach Orchard Groves + Honeybee Apiary (NE & Mid-East)
  b.placeProp("fm-tree-apple-orchard", 39, 1);
  b.placeProp("fm-tree-peach-blossom", 43, 1);
  b.placeProp("fm-tree-peach-blossom", 39, 6);
  b.placeProp("fm-tree-apple-orchard", 43, 6);

  b.placeProp("fm-tree-apple-orchard", 33, 15);
  b.placeProp("fm-tree-peach-blossom", 37, 15);
  b.placeProp("fm-tree-apple-orchard", 41, 15);
  if (W >= 48) {
    b.placeProp("fm-tree-peach-blossom", 44, 15);
  }
  // Honeybee Apiary nestled along south edge of orchard grove
  b.placeProp("fm-prop-beehive-pair", 34, 19);
  b.placeProp("fm-prop-beehive-pair", 38, 19);
  b.placeProp("fm-prop-beehive-pair", 42, 19);

  // 7. Continuous 12-tile Vineyard Ranch Fence + Arched Gate (`x=33..44, y=21..22`) & Grape Pergola Vineyard!
  b.placeProp("fm-fence-wood-h", 33, 21, { ignoreReserved: true });
  b.placeProp("fm-fence-wood-gate", 37, 21, { ignoreReserved: true });
  b.placeProp("fm-fence-wood-h", 41, 21, { ignoreReserved: true });

  b.placeProp("fm-crop-grape-trellis", 34, 24, { allowMats: ["soil"] });
  b.placeProp("fm-crop-grape-trellis", 39, 24, { allowMats: ["soil"] });
  b.placeProp("fm-crop-grape-trellis", 34, 28, { allowMats: ["soil"] });
  b.placeProp("fm-crop-grape-trellis", 39, 28, { allowMats: ["soil"] });
  if (W >= 48) {
    b.placeProp("fm-prop-sprinkler-rig", 44, 25, { allowMats: ["soil", "grass"] });
    b.placeProp("fm-prop-sprinkler-rig", 44, 29, { allowMats: ["soil", "grass"] });
  }
  b.placeProp("fm-ogv2-artisan-kegs", 33, 33);

  // 8. Bustling Central Cobblestone Farmers Market Plaza
  b.placeProp("fm-prop-produce-stand", 18, 16);
  b.placeProp("fm-prop-produce-stand", 27, 16);
  b.placeProp("fm-prop-stone-roof-well", 23, 20);
  b.placeProp("fm-prop-produce-stand", 18, 21);
  b.placeProp("fm-prop-produce-stand", 27, 21);

  // Artisan Cheese, Butter & Milk Dairy Stalls on South-West Plaza
  b.placeProp("fm-ogv2-cheese-butter-churn", 18, 25);
  b.placeProp("fm-ogv2-cheese-butter-churn", 21, 25);
  b.placeProp("fm-prop-milk-churn-cart", 18, 28);
  b.placeProp("fm-prop-preserve-jars-rack", 29, 32);

  // Parked Harvest Pickup Truck (`5x2`) at Market South-East Loading Bay
  b.placeProp("fm-veh-harvest-pickup", 26, 28);
  b.placeProp("fm-ogv2-shipping-bin", 18, 32);

  // 9. Windmill Golden Wheat & Sunflower Field (SW)
  b.placeProp("fm-crop-golden-wheat", 3, 30, { allowMats: ["soil"] });
  b.placeProp("fm-crop-golden-wheat", 6, 30, { allowMats: ["soil"] });
  b.placeProp("fm-crop-golden-wheat", 3, 33, { allowMats: ["soil"] });
  b.placeProp("fm-crop-golden-wheat", 6, 33, { allowMats: ["soil"] });
  b.placeProp("fm-crop-sunflower-bed", 10, 30, { allowMats: ["soil"] });
  b.placeProp("fm-crop-strawberry-rows", 10, 33, { allowMats: ["soil"] });
  b.placeProp("fm-prop-scarecrow", 13, 30, { allowMats: ["soil"] });
  b.placeProp("fm-prop-hay-bale-stack", 14, 23);
  b.placeProp("fm-tree-peach-blossom", 0, 16);

  return {
    width: W,
    height: H,
    lower: b.lower,
    upper: b.upper,
    buildings: b.buildings,
    start: b.mapCell(start),
    exits: [
      b.mapCell({ x: 23, y: H - 1 }),
      b.mapCell({ x: 24, y: H - 1 }),
      b.mapCell({ x: 25, y: H - 1 }),
    ],
    props: b.props,
    notes: ["orchard_winery_market: 네 날개 풍차·유리 온실·양조장·직판장·사과/복숭아 과수원·포도 퍼걸러·픽업트럭 장터 완비"],
  };
}

function buildCozyFarmhouseInterior(
  W: number,
  H: number,
  pal: FarmValleyPalette,
  rng: () => number,
  seed: number,
): FarmValleyResult {
  const b = new FarmBoard(W, H, pal, rng, "void", seed !== 1 && rng() < 0.5);

  // Multi-room architectural cutaway floorplan (authored for 42x32, adapts cleanly):
  //   - Upper-West Room (x=1..12, y=1..14): Cozy Quilt Bedroom & Ledger Study (12w = 3 x 4w cottage wall)
  //   - Cutaway Wall Gap (x=13..14, y=1..14) with 2-tile doorway at (x=13..14, y=9..10)
  //   - Upper-Center Room (x=15..26, y=1..14): Living Brick-Fireplace Hearth Parlor (12w = 3 x 4w cottage wall)
  //   - Interior Cottage Dividing Wall (x=1..26, y=15..17): 6 x 4w cottage walls + 2-tile doorway at (x=21..22, y=15..17)
  //   - Lower-West/Center Hall (x=1..26, y=18..29): Country Hearth Kitchen & Harvest Dining + South Exit (x=21..22, y=30..31)
  //   - Cutaway Wall Gap (x=27..28, y=1..29) with TWO 2-tile doorways at (y=9..10) and (y=23..24)
  //   - Attached Artisan Barn Wing (x=29..40, y=1..29): 12w = 3 x 4w barn wall, stalls, wool loom, potting bench, artisan kegs!

  const roomBottomY = Math.min(H - 3, 29);

  // Paint warm pine plank floor (`fm-ter-pine-floor`) across all rooms & 2-tile doorways
  // 1. Bedroom (x=1..12, y=1..14)
  b.paintRect({ x: 1, y: 1, w: 12, h: 14 }, "pine");
  // 2. Living Hearth Parlor (x=15..26, y=1..14)
  b.paintRect({ x: 15, y: 1, w: 12, h: 14 }, "pine");
  // 2-tile doorway Bedroom <-> Living Hearth
  b.paintRect({ x: 13, y: 9, w: 2, h: 2 }, "pine");

  // 3. Country Kitchen & Harvest Dining Hall (x=1..26, y=15..roomBottomY)
  b.paintRect({ x: 1, y: 15, w: 26, h: roomBottomY - 15 + 1 }, "pine");
  // 2-tile South Entrance Vestibule (x=21..22, y=roomBottomY+1..H-1)
  b.paintRect({ x: 21, y: roomBottomY + 1, w: 2, h: H - (roomBottomY + 1) }, "pine");

  // 4. Attached Artisan Barn Wing (x=29..40, y=1..roomBottomY)
  const barnW = 12; // 3 x 4w `fm-in-wall-barn`
  b.paintRect({ x: 29, y: 1, w: barnW, h: roomBottomY }, "pine");
  // Two 2-tile doorways Cottage <-> Attached Barn Wing
  b.paintRect({ x: 27, y: 9, w: 2, h: 2 }, "pine");
  b.paintRect({ x: 27, y: 23, w: 2, h: 2 }, "pine");

  b.finalizeGround();

  const start: FarmValleyCell = { x: 21, y: roomBottomY - 1 };
  // Reserve all 2-tile doorways & immediate approaches so no furniture ever blocks a doorway!
  b.reserve({ x: 12, y: 9, w: 4, h: 2 });
  b.reserve({ x: 26, y: 9, w: 4, h: 2 });
  b.reserve({ x: 21, y: 14, w: 2, h: 5 });
  b.reserve({ x: 26, y: 23, w: 4, h: 2 });
  b.reserve({ x: 21, y: roomBottomY - 1, w: 2, h: H - roomBottomY + 1 });

  // ── WALLS (`fm-in-wall-cottage` & `fm-in-wall-barn`, all intact 4x3 kits!) ──
  // Bedroom North Wall (x=1, 5, 9 at y=1)
  for (const wx of [1, 5, 9]) {
    b.placeProp("fm-in-wall-cottage", wx, 1, { allowMats: ["pine"], ignoreReserved: true });
  }
  // Living Hearth North Wall (x=15, 19, 23 at y=1)
  for (const wx of [15, 19, 23]) {
    b.placeProp("fm-in-wall-cottage", wx, 1, { allowMats: ["pine"], ignoreReserved: true });
  }
  // Kitchen & Dining Interior Dividing Wall (y=15..17: x=1, 5, 9, 13, 17, [2-tile doorway at 21..22!], 23)
  for (const wx of [1, 5, 9, 13, 17, 23]) {
    b.placeProp("fm-in-wall-cottage", wx, 15, { allowMats: ["pine"], ignoreReserved: true });
  }
  // Attached Barn Wing North Wall (x=29, 33, 37 at y=1)
  for (const wx of [29, 33, 37]) {
    b.placeProp("fm-in-wall-barn", wx, 1, { allowMats: ["pine"], ignoreReserved: true });
  }
  // Attached Barn Wing Interior Divider (y=15..17: left barn wall x=29..32 + 2-tile doorway at 33..34 + stall/wall x=37..40)
  b.placeProp("fm-in-wall-barn", 29, 15, { allowMats: ["pine"], ignoreReserved: true });
  b.placeProp("fm-in-wall-barn", 37, 15, { allowMats: ["pine"], ignoreReserved: true });

  // ── ROOM 1 (Upper-West): Cozy Quilt Bedroom & Farm Study (`x=1..12, y=4..14`) ──
  b.placeProp("fm-in-quilt-bed", 2, 4, { allowMats: ["pine"] });
  b.placeProp("fm-in-seed-apron-cupboard", 6, 4, { allowMats: ["pine"] });
  b.placeProp("fm-in-farm-ledger-desk", 9, 4, { allowMats: ["pine"] });
  b.placeProp("fm-in-braided-hearth-rug", 2, 8, { allowMats: ["pine"] });
  b.placeProp("fm-in-rocking-chair-yarn", 9, 7, { allowMats: ["pine"] });
  b.placeProp("fm-prop-preserve-jars-rack", 2, 11, { allowMats: ["pine"] });
  b.placeProp("fm-in-farm-ledger-desk", 7, 12, { allowMats: ["pine"] });

  // ── ROOM 2 (Upper-Center): Living Hearth Parlor (`x=15..26, y=4..14`) ──
  b.placeProp("fm-in-brick-fireplace", 19, 4, { allowMats: ["pine"] });
  b.placeProp("fm-in-braided-hearth-rug", 19, 7, { allowMats: ["pine"] });
  b.placeProp("fm-in-rocking-chair-yarn", 16, 5, { allowMats: ["pine"] });
  b.placeProp("fm-in-rocking-chair-yarn", 24, 5, { allowMats: ["pine"] });
  b.placeProp("fm-in-seed-apron-cupboard", 15, 11, { allowMats: ["pine"] });
  b.placeProp("fm-in-farm-ledger-desk", 23, 12, { allowMats: ["pine"] });

  // ── ROOM 3 (Lower-West & Center): Country Kitchen & Harvest Dining (`x=1..26, y=18..29`) ──
  b.placeProp("fm-in-hearth-kitchen", 2, 18, { allowMats: ["pine"] });
  b.placeProp("fm-in-herb-drying-beam", 8, 18, { allowMats: ["pine"] });
  b.placeProp("fm-prop-preserve-jars-rack", 13, 18, { allowMats: ["pine"] });
  b.placeProp("fm-prop-preserve-jars-rack", 17, 18, { allowMats: ["pine"] });
  b.placeProp("fm-in-seed-apron-cupboard", 23, 18, { allowMats: ["pine"] });

  b.placeProp("fm-in-harvest-dining-table", 4, 23, { allowMats: ["pine"] });
  b.placeProp("fm-in-braided-hearth-rug", 9, 24, { allowMats: ["pine"] });
  b.placeProp("fm-in-harvest-dining-table", 14, 23, { allowMats: ["pine"] });
  b.placeProp("fm-ogv2-cheese-butter-churn", 2, 27, { allowMats: ["pine"] });
  b.placeProp("fm-ogv2-artisan-kegs", 23, 26, { allowMats: ["pine"] });

  // ── ROOM 4 (East Wing): Attached Artisan Barn & Livestock Loft (`x=29..40, y=4..29`) ──
  // Upper Barn Stalls & Hay Storage (y=4..14)
  b.placeProp("fm-in-barn-stall-partition", 30, 4, { allowMats: ["pine"] });
  b.placeProp("fm-in-barn-stall-partition", 35, 4, { allowMats: ["pine"] });
  b.placeProp("fm-ogv2-hay-trough", 30, 12, { allowMats: ["pine"] });
  b.placeProp("fm-prop-hay-bale-stack", 36, 12, { allowMats: ["pine"] });

  // Lower Artisan Loom, Seed Potting & Fermentation Workshop (y=18..29)
  b.placeProp("fm-prop-sheep-wool-loom", 30, 19, { allowMats: ["pine"] });
  b.placeProp("fm-prop-sheep-wool-loom", 36, 19, { allowMats: ["pine"] });
  b.placeProp("fm-ogv2-cheese-butter-churn", 31, 22, { allowMats: ["pine"] });
  b.placeProp("fm-ogv2-artisan-kegs", 36, 22, { allowMats: ["pine"] });
  b.placeProp("fm-ogv2-seed-potting-bench", 30, 26, { allowMats: ["pine"] });
  b.placeProp("fm-ogv2-artisan-kegs", 34, 26, { allowMats: ["pine"] });
  b.placeProp("fm-prop-milk-churn-cart", 37, 26, { allowMats: ["pine"] });

  return {
    width: W,
    height: H,
    lower: b.lower,
    upper: b.upper,
    buildings: [],
    start: b.mapCell(start),
    exits: [
      b.mapCell({ x: 21, y: H - 1 }),
      b.mapCell({ x: 22, y: H - 1 }),
    ],
    props: b.props,
    notes: ["cozy_farmhouse_interior: 농가 주방·식당 + 벽난로 거실·퀼트 침실 + 연결 외양간 방직·발효·원예 공방 완비"],
  };
}

export function composeFarmValley(
  pal: FarmValleyPalette,
  spec: FarmValleySpec,
): FarmValleyResult;
export function composeFarmValley(
  spec: FarmValleySpec,
  pal: FarmValleyPalette,
): FarmValleyResult;
export function composeFarmValley(
  a: FarmValleyPalette | FarmValleySpec,
  b: FarmValleySpec | FarmValleyPalette,
): FarmValleyResult {
  const firstIsPal = "kit" in a && typeof a.kit === "function";
  const pal = (firstIsPal ? a : b) as FarmValleyPalette;
  const spec = (firstIsPal ? b : a) as FarmValleySpec;

  const style = spec.style;
  const def = FARM_VALLEY_DEFAULT_SIZE[style];
  const min = FARM_VALLEY_MIN_SIZE[style];
  const W = Math.max(min.w, spec.width ?? def.w);
  const H = Math.max(min.h, spec.height ?? def.h);
  const seed = spec.seed ?? 1;
  const rng = mulberry(seed * 7919 + 313);

  switch (style) {
    case "homestead_farm":
      return buildHomesteadFarm(W, H, pal, rng, seed);
    case "orchard_winery_market":
      return buildOrchardWineryMarket(W, H, pal, rng, seed);
    case "cozy_farmhouse_interior":
      return buildCozyFarmhouseInterior(W, H, pal, rng, seed);
  }
}
