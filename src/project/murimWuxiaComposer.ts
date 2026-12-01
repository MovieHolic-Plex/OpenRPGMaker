// project/murimWuxiaComposer.ts
// 무림 강호 · 중원 협객 (murim_wuxia) 결정론 구성기 —
// Carbon Medium 4x4 심리스 지형 6종 + 47-모양 256-마스크 블롭 오토타일 4종 + 183종 전각·상점·자연·기물·실내 키트 기반.
// 모든 야외 건물은 남향이며 문 칸(doors)은 막힘, 바로 아래 접근칸(access)은 길망(start 및 사방 길)과 100% 연결된다.
import type { AutotileGroup, TilesetDef } from "./types";

export type MurimStyle =
  | "sect_mountain"
  | "jianghu_town"
  | "bamboo_hermitage"
  | "martial_dojo"
  | "scholar_quarter"
  | "demon_sanctum"
  | "sect_hall";

export const MURIM_STYLES: readonly MurimStyle[] = [
  "sect_mountain",
  "jianghu_town",
  "bamboo_hermitage",
  "martial_dojo",
  "scholar_quarter",
  "demon_sanctum",
  "sect_hall",
];

export interface MurimKit {
  readonly id: string;
  readonly width: number;
  readonly height: number;
  readonly rows: readonly { readonly tiles: readonly number[]; readonly upperTiles?: readonly number[] }[];
  readonly door?: { readonly dx: number; readonly dy?: number; readonly w: number };
}

export interface MurimAutotile {
  readonly variantMap: Readonly<Record<string, number>>;
  readonly bodies16?: readonly number[];
}

export interface MurimPalette {
  tile(piece: string): number;
  kit(id: string): MurimKit | undefined;
  terrain4x4?(id: string): readonly number[] | undefined;
  autotile?(id: string): MurimAutotile | undefined;
}

export interface MurimCell {
  readonly x: number;
  readonly y: number;
}

export interface MurimBuilding {
  readonly name: string;
  readonly kit: string;
  readonly rect: { x: number; y: number; w: number; h: number };
  readonly doors: MurimCell[];
  readonly access: MurimCell[];
}

export interface MurimSpec {
  readonly width: number;
  readonly height: number;
  readonly style: MurimStyle;
  readonly seed?: number;
}

export interface MurimResult {
  readonly lower: number[];
  readonly upper: number[];
  readonly buildings: MurimBuilding[];
  readonly start: MurimCell;
  readonly props: { kit: string; x: number; y: number }[];
  readonly notes: string[];
}

export const MURIM_MIN_SIZE: Readonly<Record<MurimStyle, { w: number; h: number }>> = {
  sect_mountain: { w: 48, h: 42 },
  jianghu_town: { w: 50, h: 40 },
  bamboo_hermitage: { w: 44, h: 36 },
  martial_dojo: { w: 46, h: 38 },
  scholar_quarter: { w: 48, h: 38 },
  demon_sanctum: { w: 48, h: 40 },
  sect_hall: { w: 40, h: 32 },
};

export const MURIM_DEFAULT_SIZE: Readonly<Record<MurimStyle, { w: number; h: number }>> = {
  sect_mountain: { w: 54, h: 46 },
  jianghu_town: { w: 56, h: 42 },
  bamboo_hermitage: { w: 48, h: 38 },
  martial_dojo: { w: 50, h: 40 },
  scholar_quarter: { w: 52, h: 40 },
  demon_sanctum: { w: 52, h: 42 },
  sect_hall: { w: 44, h: 36 },
};

export const MURIM_STYLE_KO: Readonly<Record<MurimStyle, string>> = {
  sect_mountain: "명문정파 본산(산문 패루 + 청석 광장 + 장문인 대전·장경각·약방·비무대·비취 계류)",
  jianghu_town: "강호 객잔·나루터 장터(용문표국·대주루·개방 주막·비단방·전당포·직선 석축 부두·오봉선)",
  bamboo_hermitage: "죽림·매화 은거지(절벽 폭포·죽림 초당·고대 검총·육각 매화정·비취 계곡)",
  martial_dojo: "무관·비무대(대연무관·용문표국·뇌대 비무대·매화장·철사장·유리 기와담)",
  scholar_quarter: "강남 운하 상점가(백벽 사합원·금수각 비단방·취홍루·오봉선 나루터·수양버들)",
  demon_sanctum: "마교 흑혈전 총단(절벽 협곡·흑혈전·고대 검총·혈단·만독솥·대나무 출렁다리)",
  sect_hall: "문파 장문인 대전·장경각·연단 석실 실내(남목 격자 내벽·백호피 태사의·연단로·한옥상)",
};

const BLD_NAME: Readonly<Record<string, string>> = {
  "mu-bld-sect-main-hall": "정파 대웅전",
  "mu-bld-inn-keshe": "강호 객잔",
  "mu-bld-pavilion-sword": "논검정",
  "mu-bld-scripture-tower": "장경각",
  "mu-bld-biaoju-gate": "표국 대문채",
  "mu-bld-elixir-hall": "단약방",
  "mu-bld-martial-dojo": "연무관",
  "mu-bld-zhangmen-hall": "장문인 정심원",
  "mu-bld-sword-forge": "주검방 대장간",
  "mu-bld-medicine-hall": "약왕곡 의관",
  "mu-bld-demon-hall": "혈마전",
  "mu-bld-teahouse": "죽림 다관",
  "mu-bld-weapon-shop": "신병각 병기점",
  "mu-bld-qianzhuang": "강호 전장",
  "mu-bld-silk-shop": "강남 포목점",
  "mu-bld-scholar-home": "강남 사합원",
  "mu-bld-beggar-hut": "초가 오두막",
  "mu-bld-river-tavern": "취선루 주루",
  "mu-ogv2-bld-sect-main-hall": "정파 대웅보전",
  "mu-ogv2-bld-inn-keshe": "강호 이층 객잔",
  "mu-ogv2-bld-pavilion-sword": "청기와 논검정",
  "mu-ogv2-bld-scripture-tower": "팔각 장경각",
  "mu-ogv2-bld-biaoju-gate": "무장 호송 표국",
  "mu-ogv2-bld-elixir-hall": "청기와 단약방",
  "mu-w12-grand-inn-2f": "용문객잔 대주루",
  "mu-w12-escort-bureau": "용문표국 본채",
  "mu-w12-courtesan-pavilion": "취홍루 화방 기루",
  "mu-w12-black-market-den": "귀시 암시장",
  "mu-w12-herb-drying-pavilion": "약왕곡 약초 공방",
  "mu-w12-sutra-pagoda": "장경각 삼층 목탑",
  "mu-w12-alchemy-furnace-hall": "단약방 팔괘 연단전",
  "mu-f18-bld-orthodox-grand-hall": "정파 본산 장문인 대전",
  "mu-f18-bld-demonic-blood-pavilion": "마교 흑혈전 누각",
  "mu-f18-bld-beggar-clan-tavern": "개방 주막 취선루",
  "mu-f18-bld-escort-biaoju": "용문표국 본관",
  "mu-f18-bld-jianghu-pawnshop": "강호 전당포 당포관",
  "mu-f18-bld-herbalist-hall": "약왕곡 약방 백초당",
  "mu-f18-bld-silk-brocade-shop": "강남 비단방 금수각",
  "mu-f18-bld-cangjingge-library": "장경각 무공 비급루",
  "mu-f18-bld-hermit-bamboo-hut": "은거 기인 죽림 초당",
  "mu-f18-bld-ancient-sword-tomb": "고대 검총 석굴",
};

// Bundled indoor architectural tiles from bake_mu.py (murimWuxiaRoomSpec.json, indices < libraryEnd 1013)
const INDOOR_VOID_TILE = 801;
const INDOOR_BEAM_TILES: readonly [number, number] = [804, 805];
const INDOOR_STONE_FLOOR_2X2: readonly [number, number, number, number] = [848, 852, 856, 860];
const INDOOR_CARPET_2X2: readonly [number, number, number, number] = [864, 868, 868, 864];
const INDOOR_SECT_SILK_WALL_2X2: readonly [number, number, number, number] = [876, 877, 878, 879];

function mulberry(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function hash2(x: number, y: number, s: number): number {
  let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(s, 2246822519);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

function pick<T>(rng: () => number, xs: readonly T[]): T {
  return xs[Math.floor(rng() * xs.length)]!;
}

function phase4x4(x: number, y: number): number {
  const rx = ((x % 4) + 4) % 4;
  const ry = ((y % 4) + 4) % 4;
  return ry * 4 + rx;
}

/**
 * 8-bit 47-blob mask matching `murimWuxiaTileset.json` (`bake_floor180_p1.py`):
 * N=1, NE=2(if N&E), E=4, SE=8(if S&E), S=16, SW=32(if S&W), W=64, NW=128(if N&W).
 */
function blobMask8(
  W: number,
  H: number,
  x: number,
  y: number,
  inside: (cx: number, cy: number) => boolean,
): number {
  const at = (nx: number, ny: number): boolean => {
    const cx = nx < 0 ? 0 : nx >= W ? W - 1 : nx;
    const cy = ny < 0 ? 0 : ny >= H ? H - 1 : ny;
    return inside(cx, cy);
  };
  const n = at(x, y - 1);
  const e = at(x + 1, y);
  const s = at(x, y + 1);
  const w = at(x - 1, y);
  let mask = (n ? 1 : 0) | (e ? 4 : 0) | (s ? 16 : 0) | (w ? 64 : 0);
  if (n && e && at(x + 1, y - 1)) mask |= 2;
  if (s && e && at(x + 1, y + 1)) mask |= 8;
  if (s && w && at(x - 1, y + 1)) mask |= 32;
  if (n && w && at(x - 1, y - 1)) mask |= 128;
  return mask;
}

type GroundMat = "soil" | "moss" | "bluestone" | "brick" | "water" | "cliff";
type Use = "grass" | "dirt" | "stone" | "brick" | "water" | "cliff" | "bridge" | "bld" | "prop" | "wall";
interface Rect {
  x: number;
  y: number;
  w: number;
  h: number;
}

const fullId = (id: string): string => (id.startsWith("mu-") ? id : `mu-${id}`);

export function murimPaletteFromTileset(
  tileset: Pick<TilesetDef, "tileGroups" | "structureKits"> & {
    readonly autotileGroups?: readonly AutotileGroup[];
  },
): MurimPalette {
  const tiles = new Map<string, number>();
  const base4x4 = new Map<string, readonly number[]>();
  const autotiles = new Map<string, MurimAutotile>();

  for (const g of tileset.tileGroups ?? []) {
    if (!g.tileIds?.length) continue;
    const rawId = g.id.startsWith("mu:") ? g.id.slice(3) : g.id;
    if (g.tileIds.length === 1 && rawId.startsWith("mu-")) {
      tiles.set(rawId, g.tileIds[0]!);
      tiles.set(rawId.slice(3), g.tileIds[0]!);
    } else if (g.tileIds.length === 16 && rawId.startsWith("mu-")) {
      base4x4.set(rawId, g.tileIds);
      tiles.set(rawId, g.tileIds[0]!);
    }
  }

  const kits = new Map<string, MurimKit>();
  for (const k of tileset.structureKits ?? []) {
    const ent = (k.parts ?? []).find((p) => p.kind === "entrance") as
      | { dx?: number; dy?: number; w?: number }
      | undefined;
    const rows = Array.from({ length: k.height }, (_, ry) => {
      const src = k.rows[ry];
      return {
        tiles: Array.from({ length: k.width }, (__, rx) => src?.tiles?.[rx] ?? -1),
        upperTiles: Array.from({ length: k.width }, (__, rx) => src?.upperTiles?.[rx] ?? -1),
      };
    });
    kits.set(k.id, {
      id: k.id,
      width: k.width,
      height: k.height,
      rows,
      ...(ent && typeof ent.dx === "number"
        ? { door: { dx: ent.dx, ...(typeof ent.dy === "number" ? { dy: ent.dy } : {}), w: ent.w ?? 1 } }
        : {}),
    });

    if (k.id.startsWith("mu-f18-ter-") && k.width === 4 && k.height === 4 && !base4x4.has(k.id)) {
      const flat: number[] = [];
      for (let ry = 0; ry < 4; ry++) {
        for (let rx = 0; rx < 4; rx++) {
          const t = rows[ry]?.tiles[rx] ?? -1;
          if (t >= 0) flat.push(t);
        }
      }
      if (flat.length === 16) {
        base4x4.set(k.id, flat);
        tiles.set(k.id, flat[0]!);
      }
    }
  }

  for (const ag of tileset.autotileGroups ?? []) {
    if (ag.id.startsWith("mu-at-")) {
      const b16 = ag.interiorVariants?.[0];
      autotiles.set(ag.id, {
        variantMap: ag.variantMap,
        ...(b16 && b16.length === 16 ? { bodies16: b16 } : {}),
      });
    }
  }

  return {
    tile: (piece) => tiles.get(piece) ?? tiles.get(`mu-${piece}`) ?? -1,
    kit: (id) => kits.get(fullId(id)),
    terrain4x4: (id) => base4x4.get(fullId(id)),
    autotile: (id) => autotiles.get(fullId(id)),
  };
}

function rectsOverlap(a: Rect, b: Rect, pad = 0): boolean {
  return a.x - pad < b.x + b.w && b.x < a.x + a.w + pad && a.y - pad < b.y + b.h && b.y < a.y + a.h + pad;
}

class Board {
  readonly lower: number[];
  readonly upper: number[];
  readonly mat: GroundMat[];
  readonly use: Use[];
  readonly occupied: boolean[];
  readonly reserved: boolean[];
  readonly lowerLocked: Uint8Array;
  readonly boxes: Rect[] = [];
  readonly buildings: MurimBuilding[] = [];
  readonly props: { kit: string; x: number; y: number }[] = [];
  readonly notes: string[] = [];
  private readonly grassSet: number[];
  private readonly dirtSet: number[];
  private readonly stoneSet: number[];
  private readonly waterSet: number[];
  private readonly cliffSet: number[];

  constructor(
    readonly W: number,
    readonly H: number,
    readonly pal: MurimPalette,
    readonly rng: () => number,
    readonly seed: number,
    initialMat: GroundMat = "soil",
  ) {
    this.grassSet = ["grass-a", "grass-b", "grass-c", "grass-d"].map((p) => pal.tile(p)).filter((t) => t >= 0);
    this.dirtSet = ["dirt-a", "dirt-b", "dirt-c", "dirt-d"].map((p) => pal.tile(p)).filter((t) => t >= 0);
    this.stoneSet = ["stone-a", "stone-b", "stone-c", "stone-d"].map((p) => pal.tile(p)).filter((t) => t >= 0);
    this.waterSet = ["water-a", "water-b"].map((p) => pal.tile(p)).filter((t) => t >= 0);
    this.cliffSet = ["cliff-a", "cliff-b", "cliff-c", "cliff-d"].map((p) => pal.tile(p)).filter((t) => t >= 0);
    if (!this.grassSet.length || !this.dirtSet.length || !this.stoneSet.length || !this.waterSet.length) {
      throw new Error("murim_wuxia 기본 지형 조각(grass/dirt/stone/water)이 시트에 없다");
    }
    this.lower = new Array<number>(W * H).fill(0);
    this.upper = new Array<number>(W * H).fill(-1);
    this.mat = new Array<GroundMat>(W * H).fill(initialMat);
    this.use = new Array<Use>(W * H).fill(this.matToUse(initialMat));
    this.occupied = new Array<boolean>(W * H).fill(false);
    this.reserved = new Array<boolean>(W * H).fill(false);
    this.lowerLocked = new Uint8Array(W * H);
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        this.lower[y * W + x] = this.fallbackMatTile(initialMat, x, y);
      }
    }
  }

  in(x: number, y: number): boolean {
    return x >= 0 && y >= 0 && x < this.W && y < this.H;
  }

  idx(x: number, y: number): number {
    return y * this.W + x;
  }

  private matToUse(m: GroundMat): Use {
    switch (m) {
      case "moss":
        return "grass";
      case "soil":
        return "dirt";
      case "bluestone":
        return "stone";
      case "brick":
        return "brick";
      case "water":
        return "water";
      case "cliff":
        return "cliff";
    }
  }

  terrain4x4At(terId: string, x: number, y: number, fallback: number): number {
    const b16 = this.pal.terrain4x4?.(terId);
    if (b16 && b16.length === 16) return b16[phase4x4(x, y)]!;
    const t = this.pal.tile(terId);
    return t >= 0 ? t : fallback;
  }

  private cliffAt(x: number, y: number): number {
    return (
      this.cliffSet[Math.floor(hash2(x, y, this.seed + 53) * this.cliffSet.length)] ??
      this.stoneSet[0]!
    );
  }

  private fallbackMatTile(m: GroundMat, x: number, y: number): number {
    if (m === "cliff") return this.cliffAt(x, y);
    if (m === "water") {
      return this.terrain4x4At(
        "mu-f18-ter-jade-stream",
        x,
        y,
        this.waterSet[(x + y) % this.waterSet.length]!,
      );
    }
    if (m === "bluestone") {
      return this.terrain4x4At(
        "mu-f18-ter-bluestone-road",
        x,
        y,
        this.stoneSet[Math.floor(hash2(x, y, this.seed + 37) * this.stoneSet.length)]!,
      );
    }
    if (m === "brick") {
      return this.terrain4x4At(
        "mu-f18-ter-courtyard-brick",
        x,
        y,
        this.stoneSet[Math.floor(hash2(x, y, this.seed + 41) * this.stoneSet.length)]!,
      );
    }
    if (m === "moss") {
      return this.terrain4x4At(
        "mu-f18-ter-bamboo-moss",
        x,
        y,
        this.grassSet[Math.floor(hash2(x, y, this.seed + 11) * this.grassSet.length)]!,
      );
    }
    return this.terrain4x4At(
      "mu-f18-ter-mountain-soil",
      x,
      y,
      this.dirtSet[Math.floor(hash2(x, y, this.seed + 23) * this.dirtSet.length)]!,
    );
  }

  autotileAt(
    atId: string,
    fallbackMat: GroundMat,
    x: number,
    y: number,
    inside: (cx: number, cy: number) => boolean,
  ): number {
    const ag = this.pal.autotile?.(atId);
    if (!ag) return this.fallbackMatTile(fallbackMat, x, y);
    const mask = blobMask8(this.W, this.H, x, y, inside);
    if (mask === 255 && ag.bodies16 && ag.bodies16.length === 16) {
      return ag.bodies16[phase4x4(x, y)]!;
    }
    const v = ag.variantMap[String(mask)];
    return v !== undefined ? v : this.fallbackMatTile(fallbackMat, x, y);
  }

  /**
   * Resolve all unlocked `lower` ground tiles using the 4 halo-free 47-blob autotiles
   * (`mu-at-jade-stream`, `mu-at-bluestone-road`, `mu-at-bamboo-moss`, `mu-at-courtyard-brick`)
   * over seamless `mu-f18-ter-mountain-soil`.
   */
  finalizeAutotiles(): void {
    const { W, H } = this;
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        const i = y * W + x;
        if (this.lowerLocked[i]) continue;
        const m = this.mat[i]!;
        if (m === "cliff") {
          this.lower[i] = this.cliffAt(x, y);
        } else if (m === "soil") {
          this.lower[i] = this.fallbackMatTile("soil", x, y);
        } else if (m === "water") {
          this.lower[i] = this.autotileAt(
            "mu-at-jade-stream",
            "water",
            x,
            y,
            (cx, cy) => this.mat[cy * W + cx] === "water",
          );
        } else if (m === "bluestone") {
          this.lower[i] = this.autotileAt(
            "mu-at-bluestone-road",
            "bluestone",
            x,
            y,
            (cx, cy) => this.mat[cy * W + cx] === "bluestone",
          );
        } else if (m === "brick") {
          this.lower[i] = this.autotileAt(
            "mu-at-courtyard-brick",
            "brick",
            x,
            y,
            (cx, cy) => this.mat[cy * W + cx] === "brick",
          );
        } else {
          this.lower[i] = this.autotileAt(
            "mu-at-bamboo-moss",
            "moss",
            x,
            y,
            (cx, cy) => this.mat[cy * W + cx] === "moss",
          );
        }
      }
    }
  }

  paintMat(r: Rect, m: GroundMat, chamferCorners = false): void {
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        if (!this.in(x, y)) continue;
        if (
          chamferCorners &&
          r.w >= 4 &&
          r.h >= 4 &&
          (x === r.x || x === r.x + r.w - 1) &&
          (y === r.y || y === r.y + r.h - 1)
        ) {
          continue;
        }
        const i = y * this.W + x;
        if (
          this.occupied[i] ||
          this.use[i] === "bld" ||
          this.use[i] === "prop" ||
          this.use[i] === "wall" ||
          this.use[i] === "bridge"
        ) {
          continue;
        }
        this.mat[i] = m;
        this.use[i] = this.matToUse(m);
        if (!this.lowerLocked[i]) {
          this.lower[i] = this.fallbackMatTile(m, x, y);
        }
      }
    }
  }

  roadLine(x0: number, y0: number, x1: number, y1: number, width: number, mat: "soil" | "bluestone" | "brick" = "soil"): void {
    const hw = Math.floor(width / 2);
    let cx = x0;
    let cy = y0;
    while (cx !== x1) {
      this.paintMat({ x: cx - hw, y: cy - hw, w: width, h: width }, mat);
      this.reserve({ x: cx - hw, y: cy - hw, w: width, h: width });
      cx += cx < x1 ? 1 : -1;
    }
    while (cy !== y1) {
      this.paintMat({ x: cx - hw, y: cy - hw, w: width, h: width }, mat);
      this.reserve({ x: cx - hw, y: cy - hw, w: width, h: width });
      cy += cy < y1 ? 1 : -1;
    }
    this.paintMat({ x: x1 - hw, y: y1 - hw, w: width, h: width }, mat);
    this.reserve({ x: x1 - hw, y: y1 - hw, w: width, h: width });
  }

  reserve(r: Rect): void {
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        if (this.in(x, y)) this.reserved[y * this.W + x] = true;
      }
    }
  }

  hasBoxOverlap(r: Rect, pad = 0): boolean {
    for (const b of this.boxes) {
      if (rectsOverlap(r, b, pad)) return true;
    }
    return false;
  }

  canPlace(r: Rect, margin: number, allow: readonly Use[], allowReserved = false, allowTopEdge = false): boolean {
    const minY = allowTopEdge ? 0 : 1;
    if (r.x < 1 || r.y < minY || r.x + r.w > this.W - 1 || r.y + r.h > this.H - 1) return false;
    if (this.hasBoxOverlap(r, margin)) return false;
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        const i = y * this.W + x;
        if (this.occupied[i]) return false;
        if (!allowReserved && this.reserved[i]) return false;
        if (!allow.includes(this.use[i]!)) return false;
      }
    }
    if (margin > 0) {
      for (let y = r.y - margin; y < r.y + r.h + margin; y++) {
        for (let x = r.x - margin; x < r.x + r.w + margin; x++) {
          if (!this.in(x, y)) continue;
          if (x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h) continue;
          const u = this.use[y * this.W + x];
          if (u === "water" || u === "cliff") return false;
        }
      }
    }
    return true;
  }

  private stampBox(kit: MurimKit, x: number, y: number, use: Use, recordProp: boolean): void {
    const r: Rect = { x, y, w: kit.width, h: kit.height };
    for (let ry = 0; ry < kit.height; ry++) {
      const row = kit.rows[ry];
      for (let rx = 0; rx < kit.width; rx++) {
        const X = x + rx;
        const Y = y + ry;
        if (!this.in(X, Y)) continue;
        const i = Y * this.W + X;
        const lo = row?.tiles[rx] ?? -1;
        const up = row?.upperTiles?.[rx] ?? -1;
        if (lo >= 0) {
          this.lower[i] = lo;
          this.lowerLocked[i] = 1;
          if (up < 0) this.upper[i] = -1;
        }
        if (up >= 0) this.upper[i] = up;
        this.occupied[i] = true;
        this.use[i] = use;
      }
    }
    this.boxes.push(r);
    if (recordProp) this.props.push({ kit: kit.id, x, y });
  }

  /** 다리·산문 패루·선착장·오봉선·폭포·내벽 등 특수 지형/구조 결합 키트를 겹침 없이 찍는다. */
  placeLandmarkFixture(kitId: string, x: number, y: number, use: Use, recordProp = true): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    const r: Rect = { x, y, w: kit.width, h: kit.height };
    if (r.x < 0 || r.y < 0 || r.x + r.w > this.W || r.y + r.h > this.H) return false;
    if (this.hasBoxOverlap(r, 0)) return false;
    for (let cy = r.y; cy < r.y + r.h; cy++) {
      for (let cx = r.x; cx < r.x + r.w; cx++) {
        if (this.occupied[cy * this.W + cx]) return false;
      }
    }
    this.stampBox(kit, x, y, use, recordProp);
    return true;
  }

  /**
   * Stamp horizontal 4x3 indoor wall spans (`mu-f18-in-lattice-hall-wall` or `mu-f18-in-stone-chamber-wall`).
   * Enforces exact `0 mod 4` width so every 4-column bay, nanmu pillar, lattice window, and stone niche
   * is stamped completely intact with zero half-bay slicing.
   */
  placeWallSpanMod4(kitId: string, x0: number, y0: number, widthTiles: number): void {
    const kit = this.pal.kit(kitId);
    if (!kit || kit.width !== 4 || widthTiles <= 0 || widthTiles % 4 !== 0) {
      throw new Error(`Wall span for ${kitId} must be a positive multiple of 4 (got ${widthTiles})`);
    }
    for (let cx = x0; cx < x0 + widthTiles; cx += 4) {
      if (!this.placeLandmarkFixture(kitId, cx, y0, "wall", true)) {
        throw new Error(`Failed to place intact 4x3 wall ${kitId} at (${cx},${y0})`);
      }
    }
  }

  placeBuilding(
    kitId: string,
    x: number,
    y: number,
    connectY: number,
    roadMat: "soil" | "bluestone" | "brick" = "bluestone",
  ): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    const r: Rect = { x, y, w: kit.width, h: kit.height };
    if (y < 1 || y + kit.height + 2 > this.H - 1 || x < 2 || x + kit.width > this.W - 2) return false;
    if (this.hasBoxOverlap(r, 0)) return false;
    for (let cy = r.y; cy < r.y + r.h; cy++) {
      for (let cx = r.x; cx < r.x + r.w; cx++) {
        const i = cy * this.W + cx;
        const u = this.use[i];
        if (
          this.occupied[i] ||
          this.reserved[i] ||
          u === "bld" ||
          u === "prop" ||
          u === "wall" ||
          u === "water" ||
          u === "cliff" ||
          u === "bridge"
        ) {
          return false;
        }
      }
    }
    const doorDx = kit.door?.dx ?? Math.floor(kit.width / 2);
    const doorDy = kit.door?.dy ?? kit.height - 1;
    const doorW = kit.door?.w ?? 1;
    const apron: Rect = { x: x + doorDx - 1, y: y + kit.height, w: doorW + 2, h: 2 };
    for (let cy = apron.y; cy < apron.y + apron.h; cy++) {
      for (let cx = apron.x; cx < apron.x + apron.w; cx++) {
        if (!this.in(cx, cy)) return false;
        const i = cy * this.W + cx;
        const u = this.use[i];
        if (this.occupied[i] || u === "water" || u === "cliff") return false;
      }
    }
    this.stampBox(kit, x, y, "bld", false);
    const doors: MurimCell[] = [];
    const access: MurimCell[] = [];
    for (let k = 0; k < doorW; k++) {
      const dx = x + doorDx + k;
      doors.push({ x: dx, y: y + doorDy });
      access.push({ x: dx, y: y + doorDy + 1 });
    }
    this.paintMat(apron, roadMat);
    this.reserve(apron);
    if (connectY >= access[0]!.y) {
      this.roadLine(access[0]!.x, access[0]!.y + 1, access[0]!.x, connectY, 2, roadMat);
    } else {
      const sideX = x - 2 >= 2 ? x - 1 : x + kit.width;
      this.roadLine(access[0]!.x, access[0]!.y + 1, sideX, access[0]!.y + 1, 2, roadMat);
      this.roadLine(sideX, access[0]!.y + 1, sideX, connectY, 2, roadMat);
    }
    const full = fullId(kitId);
    this.buildings.push({ name: BLD_NAME[full] ?? full, kit: full, rect: r, doors, access });
    return true;
  }

  placeProp(
    kitId: string,
    x: number,
    y: number,
    allow: readonly Use[] = ["grass", "stone", "brick", "dirt"],
    margin = 0,
    allowReserved = false,
  ): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    if (!this.canPlace({ x, y, w: kit.width, h: kit.height }, margin, allow, allowReserved)) return false;
    this.stampBox(kit, x, y, "prop", true);
    return true;
  }

  placePropNear(
    kitId: string,
    tx: number,
    ty: number,
    radius: number,
    allow: readonly Use[] = ["grass", "stone", "brick", "dirt"],
    margin = 0,
  ): boolean {
    if (this.placeProp(kitId, tx, ty, allow, margin)) return true;
    for (let r = 1; r <= radius; r++) {
      for (let dy = -r; dy <= r; dy++) {
        for (let dx = -r; dx <= r; dx++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
          if (this.placeProp(kitId, tx + dx, ty + dy, allow, margin)) return true;
        }
      }
    }
    return false;
  }

  scatterTrees(treeIds: readonly string[], count: number, margin = 0): void {
    let placed = 0;
    for (let i = 0; i < count * 28 && placed < count; i++) {
      const id = pick(this.rng, treeIds);
      const kit = this.pal.kit(id);
      if (!kit) continue;
      const x = 1 + Math.floor(this.rng() * Math.max(1, this.W - kit.width - 2));
      const y = 1 + Math.floor(this.rng() * Math.max(1, this.H - kit.height - 2));
      if (this.placeProp(id, x, y, ["grass", "dirt"], margin)) placed++;
    }
  }
}

// ============================================================================
// Indoor Multi-Chamber Composer (`sect_hall` — 44x36 default, 0 mod 4 walls!)
// ============================================================================
function composeSectHallInterior(b: Board, seed: number, rng: () => number): MurimCell {
  const { W, H } = b;
  const innerW = Math.floor((W - 4) / 4) * 4; // 40 on W=44, 36 on W=40 (strict 0 mod 4!)
  const inX0 = Math.floor((W - innerW) / 2); // 2 on W=44
  const inX1 = inX0 + innerW - 1; // 41 on W=44

  // North 3 Chambers:
  // - NW Cangjingge Secret Manual Library: 12 cols on W>=44 (2..13), 8 cols on W=40 (2..9) -> 0 mod 4!
  // - Partition 1: 2 cols (14..15 on W=44, 10..11 on W=40)
  // - NC Ancestral Spirit & Sect Master Throne Sanctum: 12 cols (16..27 on W=44, 12..23 on W=40) -> 0 mod 4!
  // - Partition 2: 2 cols (28..29 on W=44, 24..25 on W=40)
  // - NE Closed-Door Stone Alchemy & Cold-Jade Chamber: 12 cols (30..41 on W=44, 26..37 on W=40) -> 0 mod 4!
  const nwW = innerW >= 40 ? 12 : 8;
  const part1X = inX0 + nwW; // 14 (W=44) or 10 (W=40)
  const ncX0 = part1X + 2; // 16 (W=44) or 12 (W=40)
  const ncW = 12;
  const part2X = ncX0 + ncW; // 28 (W=44) or 24 (W=40)
  const neX0 = part2X + 2; // 30 (W=44) or 26 (W=40)
  const neW = inX1 - neX0 + 1; // 12 (strict 0 mod 4!)

  const midWallY = 14; // 3-row wall at y = 14..16
  const nwDoorX = inX0 + 4; // 6..7 (2-tile doorway; left span = 4!)
  const centerPortalX = ncX0 + 4; // 20..23 on W=44, 16..19 on W=40 (4-tile ceremonial portal!)
  const neDoorX = neX0 + 6; // 36..37 on W=44, 32..33 on W=40 (stone left span = 8, stone right span = 4!)

  // South-East Scholar Zither & Silk Guest Suite (16 cols total including 2-col partition -> 0 mod 4 walls!)
  const sePartX = inX1 - 15; // 26..27 on W=44, 22..23 on W=40
  const seWallY = H - 13; // 23..25 on H=36, 19..21 on H=32
  const seDoorX = sePartX + 4; // 30..33 on W=44 (4-tile open moon salon doorway; left=4, right=8 -> 0 mod 4!)

  const southExitX = centerPortalX + 1; // 2-tile South Grand Entrance (21..22 on W=44), <= 4 cells for link_murim_wuxia_interior!

  // 1. Paint Indoor Floors, Void Structural Shell, Polished Stone Alchemy Floor & Crimson-Gold Carpet Runner
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const i = b.idx(x, y);
      b.lowerLocked[i] = 1;

      const isOuterVoid =
        x < inX0 ||
        x > inX1 ||
        (y === H - 1 && !(x >= southExitX && x < southExitX + 2));
      const isNorthPart1 = x >= part1X && x < part1X + 2 && y >= 0 && y < midWallY;
      const isNorthPart2 = x >= part2X && x < part2X + 2 && y >= 0 && y < midWallY;
      const isSePart = x >= sePartX && x < sePartX + 2 && y >= seWallY + 3 && y < H - 1;

      if (isOuterVoid || isNorthPart1 || isNorthPart2 || isSePart) {
        b.lower[i] = INDOOR_VOID_TILE;
        b.occupied[i] = true;
        b.use[i] = "wall";
        continue;
      }

      // Under horizontal 3-row walls, paint dark indoor void shadow so 1px pillar recesses look crisp
      const inNorthWallBand = y >= 0 && y <= 2;
      const inMidWallBand =
        y >= midWallY &&
        y <= midWallY + 2 &&
        !(x >= nwDoorX && x < nwDoorX + 2) &&
        !(x >= centerPortalX && x < centerPortalX + 4) &&
        !(x >= neDoorX && x < neDoorX + 2);
      const inSeWallBand =
        y >= seWallY &&
        y <= seWallY + 2 &&
        x >= sePartX &&
        !(x >= seDoorX && x < seDoorX + 4);

      if (inNorthWallBand || inMidWallBand || inSeWallBand) {
        b.lower[i] = INDOOR_VOID_TILE;
        b.use[i] = "stone";
        continue;
      }

      // Floor materials by room:
      if (x >= neX0 && y >= 3 && y < midWallY) {
        // NE Stone Alchemy & Cold-Jade Meditation Chamber: polished bluestone floor
        const p2 = ((y & 1) << 1) | (x & 1);
        b.lower[i] = INDOOR_STONE_FLOOR_2X2[p2]!;
        b.use[i] = "stone";
      } else if (
        x >= centerPortalX &&
        x < centerPortalX + 4 &&
        y >= 6 &&
        y <= H - 1
      ) {
        // Grand Ceremonial Crimson-Gold Brocade Carpet Axis from South Entrance to Sect Master Throne
        const p2 = ((y & 1) << 1) | (x & 1);
        b.lower[i] = INDOOR_CARPET_2X2[p2]!;
        b.use[i] = "stone";
      } else {
        // Rich Crimson-Brown Nanmu Plank Floor (`mu-f18-ter-wood-hall-floor`)
        b.lower[i] = b.terrain4x4At("mu-f18-ter-wood-hall-floor", x, y, 832);
        b.use[i] = "stone";
      }
    }
  }

  // 2. Paint a 4-col Crimson Silk Honor Backdrop (`876..879`) in center of North Sanctum (`centerPortalX .. +3, y=0..2`)
  //    flanked by two 4x3 `mu-f18-in-lattice-hall-wall` bays (4 + 4 + 4 = 12 cols, 0 mod 4!) so wall-mounted
  //    gold plaque "浩然正氣", crossed halberds & tassel lanterns sit cleanly over opaque silk lower tiles!
  const latticeTop = b.pal.kit("mu-f18-in-lattice-hall-wall")?.rows[0]?.tiles ?? [2748, 2749, 2750, 2751];
  for (let rx = 0; rx < 4; rx++) {
    const wx = centerPortalX + rx;
    b.lower[b.idx(wx, 0)] = latticeTop[rx] ?? INDOOR_BEAM_TILES[rx & 1]!;
    b.lower[b.idx(wx, 1)] = INDOOR_SECT_SILK_WALL_2X2[rx & 1]!;
    b.lower[b.idx(wx, 2)] = INDOOR_SECT_SILK_WALL_2X2[2 + (rx & 1)]!;
    for (let ry = 0; ry < 3; ry++) {
      b.occupied[b.idx(wx, ry)] = true;
      b.use[b.idx(wx, ry)] = "wall";
    }
  }
  // Stamp wall-mounted gold plaque ("浩然正氣") & silk tassel lantern on the Honor Wall (zero kit overlap!)
  b.occupied[b.idx(centerPortalX, 1)] = false;
  b.occupied[b.idx(centerPortalX + 1, 1)] = false;
  b.occupied[b.idx(centerPortalX + 2, 1)] = false;
  b.placeLandmarkFixture("mu-f18-in-wall-plaque-zhengqi", centerPortalX, 1, "wall", true);
  b.occupied[b.idx(centerPortalX + 3, 1)] = false;
  b.occupied[b.idx(centerPortalX + 3, 2)] = false;
  b.placeLandmarkFixture("mu-f18-in-wall-tassel-lantern", centerPortalX + 3, 1, "wall", true);

  // Also paint a 4-col Crimson Silk Martial Wall Panel on `midWallY..midWallY+2` (`part1X - 2 .. part1X + 1`)
  // so `mu-f18-in-wall-crossed-halberds` & a second tassel lantern hang cleanly over opaque silk wall while keeping
  // all adjacent `mu-f18-in-lattice-hall-wall` spans exact `0 mod 4`!
  const midSilkX0 = part1X - 2; // 12..15 on W=44 (leaving 8..11 = 4 cols left, 16..19 = 4 cols right!), 8..11 on W=40!
  for (let rx = 0; rx < 4; rx++) {
    const wx = midSilkX0 + rx;
    b.lower[b.idx(wx, midWallY)] = latticeTop[rx] ?? INDOOR_BEAM_TILES[rx & 1]!;
    b.lower[b.idx(wx, midWallY + 1)] = INDOOR_SECT_SILK_WALL_2X2[rx & 1]!;
    b.lower[b.idx(wx, midWallY + 2)] = INDOOR_SECT_SILK_WALL_2X2[2 + (rx & 1)]!;
    for (let ry = 0; ry < 3; ry++) {
      b.occupied[b.idx(wx, midWallY + ry)] = true;
      b.use[b.idx(wx, midWallY + ry)] = "wall";
    }
  }
  b.occupied[b.idx(midSilkX0 + 1, midWallY + 1)] = false;
  b.occupied[b.idx(midSilkX0 + 2, midWallY + 1)] = false;
  b.occupied[b.idx(midSilkX0 + 1, midWallY + 2)] = false;
  b.occupied[b.idx(midSilkX0 + 2, midWallY + 2)] = false;
  b.placeLandmarkFixture("mu-f18-in-wall-crossed-halberds", midSilkX0 + 1, midWallY + 1, "wall", true);
  b.occupied[b.idx(midSilkX0, midWallY + 1)] = false;
  b.occupied[b.idx(midSilkX0, midWallY + 2)] = false;
  b.placeLandmarkFixture("mu-f18-in-wall-tassel-lantern", midSilkX0, midWallY + 1, "wall", true);

  // 3. Stamp ALL Architectural 4x3 Walls — EVERY SINGLE ONE is an exact `0 mod 4` span!
  // North Perimeter (y = 0..2):
  b.placeWallSpanMod4("mu-f18-in-lattice-hall-wall", inX0, 0, nwW); // 12 (or 8) cols
  b.placeWallSpanMod4("mu-f18-in-lattice-hall-wall", ncX0, 0, 4); // 4 cols left of Honor Backdrop
  b.placeWallSpanMod4("mu-f18-in-lattice-hall-wall", centerPortalX + 4, 0, 4); // 4 cols right of Honor Backdrop
  b.placeWallSpanMod4("mu-f18-in-stone-chamber-wall", neX0, 0, neW); // 12 cols Stone Chamber

  // Middle Horizontal Wall (y = 14..16):
  b.placeWallSpanMod4("mu-f18-in-lattice-hall-wall", inX0, midWallY, 4); // 4 cols left of NW door
  if (midSilkX0 > nwDoorX + 2) {
    b.placeWallSpanMod4("mu-f18-in-lattice-hall-wall", nwDoorX + 2, midWallY, midSilkX0 - (nwDoorX + 2)); // 4 cols!
  }
  b.placeWallSpanMod4(
    "mu-f18-in-lattice-hall-wall",
    midSilkX0 + 4,
    midWallY,
    centerPortalX - (midSilkX0 + 4),
  ); // 4 cols!
  b.placeWallSpanMod4("mu-f18-in-lattice-hall-wall", centerPortalX + 4, midWallY, 4); // 4 cols right of center portal
  b.placeWallSpanMod4("mu-f18-in-stone-chamber-wall", part2X, midWallY, 8); // 8 cols stone wall, capping part2X!
  b.placeWallSpanMod4("mu-f18-in-stone-chamber-wall", neDoorX + 2, midWallY, 4); // 4 cols east stone wall!

  // South-East Scholar & Guest Suite Wall (y = seWallY .. seWallY + 2):
  b.placeWallSpanMod4("mu-f18-in-lattice-hall-wall", sePartX, seWallY, 4); // 4 cols, capping sePartX!
  b.placeWallSpanMod4("mu-f18-in-lattice-hall-wall", seDoorX + 4, seWallY, 8); // 8 cols east lattice wall!

  // Reserve all doorways, grand carpet axis, and concourses so 100% of rooms remain walkable
  b.reserve({ x: nwDoorX, y: midWallY - 2, w: 2, h: 7 });
  b.reserve({ x: centerPortalX, y: 11, w: 4, h: H - 11 });
  b.reserve({ x: neDoorX, y: midWallY - 2, w: 2, h: 7 });
  b.reserve({ x: seDoorX + 1, y: seWallY - 1, w: 2, h: 5 });
  b.reserve({ x: centerPortalX + 4, y: midWallY + 4, w: neDoorX - (centerPortalX + 4) + 2, h: 2 });

  const jitter = seed === 1 ? 0 : rng() < 0.5 ? 0 : 1;

  // 4. Furnish Chamber 1 (NW): Cangjingge Secret Manual Archive & Sword Treasury
  b.placeProp("mu-f18-in-secret-manual-shelf", inX0 + 1, 3, ["stone"]);
  if (nwW >= 12) {
    b.placeProp("mu-f18-in-secret-manual-shelf", inX0 + 6, 3, ["stone"]);
  }
  b.placeProp("mu-f18-in-sword-display-cabinet", inX0 + 1, 8, ["stone"]);
  if (nwW >= 12) {
    b.placeProp("mu-f18-in-sword-display-cabinet", inX0 + 7, 8, ["stone"]);
    b.placeProp("mu-f18-in-lacquer-treasure-chest", inX0 + 10, 11, ["stone"]);
  } else {
    b.placeProp("mu-f18-in-lacquer-treasure-chest", inX0 + 5, 8, ["stone"]);
  }

  // 5. Furnish Chamber 2 (NC): Ancestral Spirit Altar & Sect Master Tiger-Skin Throne Sanctum
  b.placeProp("mu-f18-in-ancestral-spirit-altar", centerPortalX, 3, ["stone"]);
  b.placeProp("mu-f18-in-celadon-vase-stand", ncX0 + 1, 3, ["stone"]);
  b.placeProp("mu-f18-in-celadon-vase-stand", ncX0 + 9, 3, ["stone"]);
  b.placeProp("mu-f18-in-sect-master-throne", centerPortalX, 7, ["stone"]);
  b.placeProp("mu-f18-in-crane-incense-stand", ncX0 + 2, 8, ["stone"]);
  b.placeProp("mu-f18-in-crane-incense-stand", ncX0 + 9, 8, ["stone"]);

  // 6. Furnish Chamber 3 (NE): Closed-Door Stone Chamber — Bagua Alchemy Furnace, Cold Jade Bed & Bronze Acupoint Man
  b.placeProp("mu-f18-in-cold-jade-bed", neX0 + 1, 3, ["stone"]);
  b.placeProp("mu-f18-in-acupoint-bronze-man", neX0 + 8, 3, ["stone"]);
  b.placeProp("mu-f18-in-alchemy-pill-furnace", neX0 + 3, 8, ["stone"]);
  b.placeProp("mu-f18-in-poison-centipede-vat", neX0 + 9, 9, ["stone"]);

  // 7. Furnish Chamber 4 (SW): Grand Sect Banquet & Assembly Hall
  b.placeProp("mu-f18-in-wine-cellar-rack", inX0, midWallY + 3, ["stone"]);
  if (nwW >= 12) {
    b.placeProp("mu-f18-in-wine-cellar-rack", nwDoorX + 3, midWallY + 3, ["stone"]);
  }
  b.placeProp("mu-f18-in-baxian-banquet-table", inX0 + 2 + jitter, midWallY + 8, ["stone"]);
  b.placeProp("mu-f18-in-baxian-banquet-table", inX0 + 9, midWallY + 8, ["stone"]);
  if (H >= 35) {
    b.placeProp("mu-f18-in-baxian-banquet-table", inX0 + 2, midWallY + 14, ["stone"]);
    b.placeProp("mu-f18-in-baxian-banquet-table", inX0 + 9, midWallY + 14, ["stone"]);
  }
  b.placeProp("mu-in-palace-lantern", centerPortalX - 2, midWallY + 5, ["stone"]);
  b.placeProp("mu-in-palace-lantern", centerPortalX + 5, midWallY + 5, ["stone"]);
  b.placeProp("mu-in-palace-lantern", centerPortalX - 2, H - 5, ["stone"]);
  b.placeProp("mu-in-palace-lantern", centerPortalX + 5, H - 5, ["stone"]);

  // 8. Furnish East Tea-Weiqi Gallery & Chamber 5 (SE): Guqin Zither & Canopy Silk Bed Suite
  b.placeProp("mu-f18-in-weiqi-stone-table", inX1 - 3, midWallY + 3, ["stone"]);
  b.placeProp("mu-f18-in-landscape-screen", sePartX + 2, seWallY + 4, ["stone"]);
  b.placeProp("mu-f18-in-canopy-silk-bed", inX1 - 4, seWallY + 3, ["stone"]);
  b.placeProp("mu-f18-in-guqin-zither-table", sePartX + 3, H - 4, ["stone"]);
  b.placeProp("mu-f18-in-lacquer-treasure-chest", inX1 - 2, H - 4, ["stone"]);

  return { x: southExitX, y: H - 2 };
}

export function composeMurimWuxia(spec: MurimSpec, pal: MurimPalette): MurimResult {
  const { width: W, height: H, style } = spec;
  const seed = spec.seed ?? 1;
  const rng = mulberry(seed * 7919 + 101);
  const b = new Board(W, H, pal, rng, seed, "soil");

  if (style === "sect_hall") {
    const start = composeSectHallInterior(b, seed, rng);
    return { lower: b.lower, upper: b.upper, buildings: b.buildings, start, props: b.props, notes: b.notes };
  }

  const cx = Math.floor(W / 2);
  const cy = Math.floor(H / 2);
  const flip = seed % 2 === 1 ? 0 : 1;

  if (style === "sect_mountain") {
    // ── 명문정파 본산 (Orthodox Sect Mountain Sanctuary — `f18-orthodox-sect.png`) ──
    const streamX = 3; // 4-tile continuous mountain jade stream at x = 3..6
    const terraceLeft = 10;
    const terraceRight = W - 8;
    const upperRoadY = 14;
    const lowerRoadY = H - 11;

    // 1. Lush Bamboo-Moss Slopes on Mountain Flanks (chamfered organic blobs over mountain-soil)
    b.paintMat({ x: 0, y: 4, w: 2, h: cy - 6 }, "moss");
    b.paintMat({ x: 0, y: cy + 3, w: 2, h: H - (cy + 4) }, "moss");
    b.paintMat({ x: W - 7, y: 4, w: 7, h: cy - 6 }, "moss", true);
    b.paintMat({ x: W - 7, y: cy + 3, w: 7, h: H - (cy + 4) }, "moss", true);
    b.paintMat({ x: 9, y: H - 8, w: Math.max(5, cx - 17), h: 7 }, "moss", true);
    b.paintMat({ x: cx + 8, y: H - 8, w: Math.max(5, W - (cx + 16)), h: 7 }, "moss", true);

    // 2. Northern Mountain Cliff Rim + Waterfall feeding Continuous Curved Jade Stream (zero dead-end water!)
    b.paintMat({ x: 0, y: 0, w: cx - 3, h: 3 }, "cliff");
    b.paintMat({ x: cx + 4, y: 0, w: W - (cx + 4), h: 3 }, "cliff");
    for (let y = 3; y < H; y++) {
      // Natural gentle mountain stream meander that straightens cleanly to exact 4-tile x=3..6 at bridge (cy-2..cy+2)
      const shiftEast = (y >= 9 && y <= 14) || (y >= cy + 5 && y <= H - 6);
      const sx = shiftEast ? streamX + 1 : streamX;
      b.paintMat({ x: sx, y, w: 4, h: 1 }, "water");
      if (y === 9 || y === 15 || y === cy + 5 || y === H - 5) {
        b.paintMat({ x: streamX, y, w: 5, h: 1 }, "water");
      }
    }
    b.placeLandmarkFixture("mu-w12-cliff-waterfall-pool", streamX, 0, "prop", true);

    // 3. Grand Bluestone Sanctuary Terrace & Ceremonial Roads (`mu-at-bluestone-road`)
    b.paintMat({ x: terraceLeft, y: 8, w: terraceRight - terraceLeft, h: lowerRoadY - 6 }, "bluestone", true);
    b.roadLine(cx, H - 1, cx, upperRoadY, 3, "bluestone");
    b.roadLine(cx - 6, upperRoadY, cx - 6, 3, 2, "bluestone");
    b.roadLine(cx + 6, upperRoadY, cx + 6, 3, 2, "bluestone");
    b.roadLine(cx - 6, 3, cx + 6, 3, 2, "bluestone");
    b.roadLine(cx, 2, cx, 0, 3, "bluestone");
    b.roadLine(0, cy, streamX - 1, cy, 3, "bluestone");
    b.roadLine(streamX + 4, cy, W - 1, cy, 3, "bluestone");
    b.roadLine(terraceLeft, upperRoadY, terraceRight - 1, upperRoadY, 2, "bluestone");
    b.roadLine(terraceLeft, lowerRoadY, terraceRight - 1, lowerRoadY, 2, "bluestone");

    // Inner Martial & Leitai Tournament Courtyards (`mu-at-courtyard-brick`)
    b.paintMat(
      { x: terraceLeft + 2, y: upperRoadY + 2, w: Math.max(6, cx - terraceLeft - 5), h: Math.max(4, cy - upperRoadY - 4) },
      "brick",
      true,
    );
    b.paintMat(
      { x: cx + 3, y: upperRoadY + 2, w: Math.max(6, terraceRight - cx - 5), h: Math.max(4, cy - upperRoadY - 4) },
      "brick",
      true,
    );

    // 4. Vermilion Arch Bridge over exact 4-tile continuous Jade Stream (`x = streamX .. streamX + 3`)
    b.paintMat({ x: streamX, y: cy - 1, w: 4, h: 3 }, "water");
    b.placeLandmarkFixture("mu-prop-arch-bridge", streamX, cy - 1, "bridge", true);
    b.reserve({ x: streamX - 1, y: cy - 1, w: 6, h: 3 });

    // 5. Upper Sanctuary Halls: Orthodox Grand Hall (9x7) + Herbalist Baicaotang (7x5) + Cangjingge Library (7x7)
    const grandHallKit = pal.kit("mu-f18-bld-orthodox-grand-hall")
      ? "mu-f18-bld-orthodox-grand-hall"
      : "mu-ogv2-bld-sect-main-hall";
    const libraryKit = pal.kit("mu-f18-bld-cangjingge-library")
      ? "mu-f18-bld-cangjingge-library"
      : "mu-w12-sutra-pagoda";
    const westUpperKit = pal.kit("mu-f18-bld-herbalist-hall")
      ? "mu-f18-bld-herbalist-hall"
      : "mu-bld-zhangmen-hall";

    b.placeBuilding(grandHallKit, cx - 4, 4, upperRoadY, "bluestone");
    b.placeBuilding(westUpperKit, terraceLeft + 1, 6, upperRoadY, "bluestone");
    b.placeBuilding(libraryKit, terraceRight - 8, 4, upperRoadY, "bluestone");

    // 6. Lower Sanctuary Wings: Martial Dojo & Bagua Alchemy Hall
    const westWingKit = flip ? "mu-w12-alchemy-furnace-hall" : "mu-bld-martial-dojo";
    const eastWingKit = flip ? "mu-bld-martial-dojo" : "mu-w12-alchemy-furnace-hall";
    b.placeBuilding(westWingKit, terraceLeft + 1, cy + 2, lowerRoadY, "bluestone");
    b.placeBuilding(eastWingKit, terraceRight - 7, cy + 2, lowerRoadY, "bluestone");

    // 7. Shanmen Pailou on Southern Approach flanked by Jade-Glazed Courtyard Walls & Stone Lions
    const pailouY = H - 8;
    b.paintMat({ x: cx - 7, y: pailouY - 1, w: 14, h: 7 }, "bluestone", true);
    b.reserve({ x: cx - 5, y: pailouY, w: 2, h: 5 });
    b.reserve({ x: cx + 3, y: pailouY, w: 2, h: 5 });
    b.placeLandmarkFixture("mu-bld-shanmen-pailou", cx - 3, pailouY, "wall", true);
    if (W >= 52) {
      b.placePropNear("mu-f18-str-glazed-wall-h", cx - 11, pailouY + 1, 1, ["stone", "dirt", "grass"], 0);
      b.placePropNear("mu-f18-str-glazed-wall-h", cx + 7, pailouY + 1, 1, ["stone", "dirt", "grass"], 0);
    }
    b.placePropNear("mu-dojo-stone-lions", cx - 7, pailouY + 3, 2, ["stone", "dirt", "grass"], 0);
    b.placePropNear("mu-dojo-stone-lions", cx + 4, pailouY + 3, 2, ["stone", "dirt", "grass"], 0);

    // 8. Tournament Arena + Ceremonial & Martial Apparatus (`mu-f18-prop-*` + `mu-f18-str-*`)
    b.placePropNear("mu-f18-prop-meihua-poles", terraceLeft + 2, upperRoadY + 2, 2, ["brick", "stone"], 0);
    b.placePropNear("mu-f18-prop-archery-straw-targets", terraceLeft + 7, upperRoadY + 2, 2, ["brick", "stone"], 0);
    b.placePropNear("mu-f18-prop-iron-palm-wok", terraceLeft + 7, upperRoadY + 5, 2, ["brick", "stone"], 0);
    b.placePropNear("mu-f18-prop-tripod-bronze-ding", cx - 5, upperRoadY + 2, 2, ["stone", "brick"], 0);
    b.placePropNear("mu-w12-spectator-stand-n", cx + 4, upperRoadY + 2, 2, ["brick", "stone"], 0);
    b.placePropNear("mu-f18-prop-giant-sword-stele", cx + 10, upperRoadY + 2, 2, ["stone", "brick"], 0);
    b.placePropNear("mu-prop-leitai-stage", cx + 4, cy + 3, 2, ["stone", "brick"], 0);
    b.placePropNear("mu-f18-prop-martial-stele-tablet", cx + 9, cy + 3, 2, ["stone", "brick"], 0);
    b.placePropNear("mu-f18-prop-sect-war-drum", cx - 6, cy + 3, 2, ["stone", "brick"], 0);
    b.placePropNear("mu-w12-weapon-rack-outdoor", cx - 8, cy + 7, 2, ["stone", "brick"], 0);
    b.placePropNear("mu-f18-str-marble-balustrade-h", terraceLeft + 2, lowerRoadY + 1, 2, ["stone", "dirt", "grass"], 0);
    b.placePropNear("mu-f18-str-marble-balustrade-h", terraceRight - 6, lowerRoadY + 1, 2, ["stone", "dirt", "grass"], 0);

    // East Plum-Blossom Garden Pavilion & Scholar Crags (`mu-f18-nat-*`)
    if (W >= 52) {
      b.placePropNear("mu-f18-str-hex-plum-pavilion", W - 7, 9, 2, ["grass", "dirt", "stone"], 0);
    }
    b.placePropNear("mu-f18-nat-scholar-crag-tall", cx + 8, 5, 2, ["dirt", "grass", "stone"], 0);
    b.placePropNear("mu-nat-taihu-rock", terraceLeft + 8, 6, 2, ["dirt", "grass", "stone"], 0);
    b.placePropNear("mu-f18-prop-lotus-water-vat", cx - 5, upperRoadY + 6, 2, ["stone", "brick", "dirt"], 0);
    b.placePropNear("mu-f18-nat-weeping-willow", streamX + 5, 8, 2, ["dirt", "grass", "stone"], 0);
    b.placePropNear("mu-f18-nat-weeping-willow", streamX + 5, H - 8, 2, ["dirt", "grass", "stone"], 0);
    b.placePropNear("mu-f18-nat-plum-blossom-tree", W - 6, cy + 4, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-f18-nat-ancient-cliff-pine", W - 6, H - 8, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-f18-nat-ancient-cliff-pine", 9, H - 7, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-f18-nat-emerald-bamboo-grove", W - 5, 4, 2, ["grass", "dirt"], 0);
    b.scatterTrees(
      [
        "mu-f18-nat-ancient-cliff-pine",
        "mu-f18-nat-plum-blossom-tree",
        "mu-f18-nat-emerald-bamboo-grove",
        "mu-w12-red-maple-tree",
      ],
      18,
      0,
    );

  } else if (style === "jianghu_town") {
    // ── 강호 객잔 거리 · 나루터 장터 (Jianghu Riverside Market Town — `f18-jianghu-market.png`) ──
    const riverX = W >= 54 ? W - 9 : W - 8; // 47 on W=56, 42 on W=50
    const dockX = riverX - 3; // 44 on W=56, 39 on W=50
    const dockY = cy + 4; // 25 on H=42
    const northRoadY = 10;
    const southRoadY = H - 7; // 35 on H=42, 33 on H=40

    // 1. Lush Riverbank Moss Meadows on East Bank & Garden Pockets (`mu-at-bamboo-moss`)
    b.paintMat({ x: riverX + 4, y: 0, w: W - (riverX + 4), h: cy - 2 }, "moss", true);
    b.paintMat({ x: riverX + 4, y: cy + 2, w: W - (riverX + 4), h: H - (cy + 2) }, "moss", true);
    b.paintMat({ x: 1, y: southRoadY + 2, w: Math.max(8, cx - 5), h: H - (southRoadY + 2) }, "moss", true);
    b.paintMat({ x: cx + 3, y: southRoadY + 2, w: Math.max(6, dockX - cx - 6), h: H - (southRoadY + 2) }, "moss", true);

    // 2. Continuous Natural Curved Jade River + Widened Ferry Harbor Basin (`mu-at-jade-stream`, zero dead-end water!)
    for (let y = 0; y <= cy - 3; y++) {
      const rx = y <= 5 ? riverX + 1 : riverX;
      b.paintMat({ x: rx, y, w: 4, h: 1 }, "water");
      if (y === 5 || y === 6) b.paintMat({ x: riverX, y, w: 5, h: 1 }, "water");
    }
    // Bridge reach (cy - 2 .. cy + 2): exact 4-tile river `riverX .. riverX + 3`
    b.paintMat({ x: riverX, y: cy - 2, w: 4, h: 5 }, "water");
    // Ferry Harbor Basin (cy + 3 .. H - 4): 7-tile wide deep basin `dockX .. dockX + 6` with STRAIGHT west bank at `x = dockX`!
    b.paintMat({ x: dockX, y: cy + 3, w: 7, h: H - 4 - (cy + 3) }, "water");
    // Smooth southern outflow to map edge `y = H - 1` (continuous river, zero dead-end box!)
    b.paintMat({ x: dockX + 1, y: H - 4, w: 6, h: 2 }, "water");
    b.paintMat({ x: dockX + 2, y: H - 2, w: 5, h: 2 }, "water");

    // 3. Unified Bluestone Town Street Network & Straight Stone River Quay (`mu-at-bluestone-road`)
    b.roadLine(2, northRoadY, riverX - 2, northRoadY, 2, "bluestone");
    b.roadLine(2, southRoadY, dockX - 2, southRoadY, 2, "bluestone");
    b.roadLine(2, northRoadY, 2, southRoadY, 2, "bluestone");
    b.roadLine(cx, H - 1, cx, 0, 3, "bluestone");
    b.roadLine(0, cy, riverX - 1, cy, 3, "bluestone");
    b.roadLine(riverX + 4, cy, W - 1, cy, 3, "bluestone");

    // Straight Stone Quay (`x = dockX - 3 .. dockX - 1`) meeting the razor-straight `x = dockX` shoreline!
    b.paintMat({ x: dockX - 3, y: cy + 2, w: 3, h: H - 4 - (cy + 2) }, "bluestone");
    b.reserve({ x: dockX - 2, y: cy + 2, w: 2, h: 6 });

    // 4. Unified Courtyard-Brick Merchant Bazaars (`mu-at-courtyard-brick`)
    const westMktX = 17;
    const eastMktX = cx + 3;
    b.paintMat({ x: 4, y: northRoadY + 2, w: cx - 6, h: cy - northRoadY - 3 }, "brick", true);
    b.paintMat({ x: cx + 3, y: northRoadY + 2, w: riverX - 2 - (cx + 3), h: cy - northRoadY - 3 }, "brick", true);

    // 5. Vermilion Arch Bridge over exact 4-tile Jade River + Ferry Dock on Straight Quay + Floating Sampan!
    b.paintMat({ x: riverX, y: cy - 1, w: 4, h: 3 }, "water");
    b.placeLandmarkFixture("mu-prop-arch-bridge", riverX, cy - 1, "bridge", true);
    b.reserve({ x: riverX - 1, y: cy - 1, w: 6, h: 3 });

    b.placeLandmarkFixture("mu-w12-river-ferry-dock", dockX, dockY, "prop", true);
    // Floating Jiangnan Sampan (`5x2`) over 100% interior `mask=255` deep harbor water (`dockX+1 .. dockX+5`)!
    b.placeLandmarkFixture("mu-f18-veh-jiangnan-sampan", dockX + 1, dockY + 5, "prop", true);

    // 6. North Grand Street: Longmen Escort Biaoju (8x6), 2F Grand Inn (8x7), Beggar Clan Tavern (7x5), Silk Brocade Shop (6x5)
    b.placeBuilding("mu-f18-bld-escort-biaoju", 3, 2, northRoadY, "bluestone");
    b.placeBuilding("mu-w12-grand-inn-2f", 12, 1, northRoadY, "bluestone");
    const tavernX = W >= 54 ? cx + 3 : cx + 2;
    const silkX = W >= 54 ? riverX - 8 : riverX - 7;
    b.placeBuilding("mu-f18-bld-beggar-clan-tavern", tavernX, 3, northRoadY, "bluestone");
    b.placeBuilding("mu-f18-bld-silk-brocade-shop", silkX, 3, northRoadY, "bluestone");

    // 7. Central Merchant Row (facing Central Boulevard `cy`): Jianghu Pawnshop (6x5), Weapon Shop (5x5), Herbalist Hall (7x5)
    b.placeBuilding("mu-f18-bld-jianghu-pawnshop", 4, 12, cy, "brick");
    b.placeBuilding("mu-bld-weapon-shop", 11, 12, cy, "brick");
    b.placeBuilding("mu-f18-bld-herbalist-hall", riverX - 9, 12, cy, "brick");

    // 8. South Row (facing `southRoadY`): Courtesan Pavilion, Sword Forge, Qianzhuang, Black Market Den
    b.placeBuilding("mu-w12-courtesan-pavilion", 4, cy + 3, southRoadY, "bluestone");
    b.placeBuilding("mu-bld-sword-forge", 12, cy + 4, southRoadY, "bluestone");
    if (W >= 54) {
      b.placeBuilding("mu-bld-qianzhuang", 19, cy + 4, southRoadY, "bluestone");
    }
    b.placeBuilding("mu-w12-black-market-den", cx + 3, cy + 3, southRoadY, "bluestone");

    // 9. Street Stalls, Escort Wagon, Crimson Silk Arch & Riverside Willows (`mu-f18-*`)
    b.placePropNear("mu-f18-prop-steamed-bun-stall", westMktX, northRoadY + 2, 2, ["brick", "dirt", "stone"], 0);
    b.placePropNear("mu-f18-veh-biaoju-escort-wagon", westMktX, northRoadY + 6, 2, ["brick", "dirt", "stone"], 0);
    b.placePropNear("mu-f18-prop-noodle-soup-stall", eastMktX, northRoadY + 2, 2, ["brick", "dirt", "stone"], 0);
    b.placePropNear("mu-f18-prop-scroll-painting-stall", eastMktX + 4, northRoadY + 2, 2, ["brick", "dirt", "stone"], 0);
    b.placePropNear("mu-f18-prop-jade-curio-stall", eastMktX, northRoadY + 6, 2, ["brick", "dirt", "stone"], 0);
    b.placePropNear("mu-f18-prop-herb-sun-rack", cx + 10, cy + 4, 2, ["dirt", "stone", "grass"], 0);
    b.placePropNear("mu-w12-wine-jar-pyramid", dockX - 3, dockY + 6, 2, ["stone", "dirt"], 0);
    b.placePropNear("mu-w12-horse-tethering-post", 22, northRoadY + 2, 2, ["brick", "dirt", "stone"], 0);
    b.placePropNear("mu-w12-tea-stall-canopy", cx + 3, southRoadY + 2, 2, ["grass", "dirt", "stone"], 0);
    b.placePropNear("mu-f18-prop-lotus-water-vat", cx + 10, cy + 8, 2, ["dirt", "stone", "grass"], 0);
    if (W >= 54) {
      b.placePropNear("mu-f18-prop-crimson-silk-arch", cx + 8, southRoadY + 2, 2, ["grass", "dirt", "stone"], 0);
    }

    // Scholar Rocks & Riverbank Weeping Willows / Plum Blossoms / Emerald Bamboo
    b.placePropNear("mu-f18-nat-scholar-crag-tall", cx - 5, southRoadY + 2, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-nat-taihu-rock", riverX - 3, 8, 2, ["dirt", "grass", "stone"], 0);
    if (W - (riverX + 4) >= 4) {
      b.placePropNear("mu-f18-nat-weeping-willow", riverX + 4, 7, 2, ["grass", "dirt"], 0);
      b.placePropNear("mu-f18-nat-weeping-willow", riverX + 4, cy - 7, 2, ["grass", "dirt"], 0);
      b.placePropNear("mu-f18-nat-weeping-willow", riverX + 4, H - 7, 2, ["grass", "dirt"], 0);
    }
    b.placePropNear("mu-f18-nat-plum-blossom-tree", 4, southRoadY + 2, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-f18-nat-plum-blossom-tree", 13, southRoadY + 2, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-f18-nat-emerald-bamboo-grove", riverX + 5, 2, 2, ["grass", "dirt"], 0);
    b.scatterTrees(
      [
        "mu-f18-nat-weeping-willow",
        "mu-f18-nat-plum-blossom-tree",
        "mu-f18-nat-emerald-bamboo-grove",
        "mu-nat-peach-tree",
      ],
      14,
      0,
    );

  } else if (style === "demon_sanctum") {
    // ── 마교 흑혈전 총단 (Unorthodox Blood Cult Fortress & Poison Gorge) ──
    const chasmY = H - 9; // 5-row bamboo suspension bridge spans chasmY .. chasmY + 4
    const upperRoadY = 13;
    const lowerRoadY = chasmY - 2;

    b.paintMat({ x: 0, y: 4, w: 8, h: cy - 6 }, "moss", true);
    b.paintMat({ x: W - 8, y: 4, w: 8, h: cy - 6 }, "moss", true);

    // Northern Crag Cliff Rim + Cascading Mountain Waterfall
    b.paintMat({ x: 0, y: 0, w: cx - 3, h: 3 }, "cliff");
    b.paintMat({ x: cx + 4, y: 0, w: W - (cx + 4), h: 3 }, "cliff");
    b.placeLandmarkFixture("mu-w12-cliff-waterfall-pool", W - 9, 0, "prop", true);

    // East-West Poison Gorge across southern approach: 3-row gorge water under Bamboo Suspension Bridge!
    b.paintMat({ x: 0, y: chasmY + 1, w: cx - 7, h: 3 }, "cliff");
    b.paintMat({ x: cx + 8, y: chasmY + 1, w: W - (cx + 8), h: 3 }, "cliff");
    b.paintMat({ x: cx - 7, y: chasmY + 1, w: 15, h: 3 }, "water");

    // Fortress Bluestone Citadel Platform & Courtyard Brick Ritual Terrace
    b.paintMat({ x: 9, y: 8, w: W - 18, h: lowerRoadY - 7 }, "bluestone", true);
    b.paintMat({ x: 11, y: upperRoadY + 2, w: W - 22, h: Math.max(4, cy - upperRoadY - 3) }, "brick", true);
    b.roadLine(cx, H - 1, cx, chasmY + 4, 3, "bluestone");
    b.roadLine(cx, chasmY, cx, upperRoadY, 3, "bluestone");
    b.roadLine(cx - 6, upperRoadY, cx - 6, 3, 2, "bluestone");
    b.roadLine(cx + 6, upperRoadY, cx + 6, 3, 2, "bluestone");
    b.roadLine(cx - 6, 3, cx + 6, 3, 2, "bluestone");
    b.roadLine(cx, 2, cx, 0, 3, "bluestone");
    b.roadLine(0, cy, W - 1, cy, 3, "bluestone");
    b.roadLine(9, upperRoadY, W - 10, upperRoadY, 2, "bluestone");
    b.roadLine(9, lowerRoadY, W - 10, lowerRoadY, 2, "bluestone");

    // Restore exact 3-row gorge water under bridge handrails before stamping Bamboo Suspension Bridge
    b.paintMat({ x: cx - 1, y: chasmY + 1, w: 3, h: 3 }, "water");
    b.placeLandmarkFixture("mu-w12-bamboo-bridge-v", cx - 1, chasmY, "bridge", true);
    b.reserve({ x: cx - 1, y: chasmY - 1, w: 3, h: 7 });

    // Upper & Lower Citadel Halls: Demonic Blood Pavilion (8x6) + Alchemy Hall + Ancient Sword Tomb (7x5)
    const demonMain = pal.kit("mu-f18-bld-demonic-blood-pavilion")
      ? "mu-f18-bld-demonic-blood-pavilion"
      : "mu-bld-demon-hall";
    const tombKit = pal.kit("mu-f18-bld-ancient-sword-tomb")
      ? "mu-f18-bld-ancient-sword-tomb"
      : "mu-w12-black-market-den";
    b.placeBuilding(demonMain, cx - 4, 4, upperRoadY, "bluestone");
    b.placeBuilding("mu-w12-alchemy-furnace-hall", 10, 4, upperRoadY, "bluestone");
    b.placeBuilding(tombKit, W - 18, 5, upperRoadY, "bluestone");
    b.placeBuilding("mu-bld-sword-forge", 11, cy + 2, lowerRoadY, "bluestone");
    b.placeBuilding("mu-bld-weapon-shop", W - 16, cy + 2, lowerRoadY, "bluestone");

    b.placePropNear("mu-w12-demon-blood-altar", cx + 3, upperRoadY + 2, 2, ["brick", "stone"], 0);
    b.placePropNear("mu-w12-poison-valley-cauldron", cx - 7, upperRoadY + 2, 2, ["brick", "stone"], 0);
    b.placePropNear("mu-w12-sword-graveyard", cx - 7, cy + 3, 2, ["stone", "brick"], 0);
    b.placePropNear("mu-f18-prop-giant-sword-stele", cx + 4, cy + 2, 2, ["stone", "brick"], 0);
    b.placePropNear("mu-f18-prop-tripod-bronze-ding", cx + 8, cy + 3, 2, ["stone", "brick"], 0);
    b.placePropNear("mu-f18-prop-sect-war-drum", cx - 11, upperRoadY + 3, 2, ["brick", "stone"], 0);
    b.placePropNear("mu-f18-nat-scholar-crag-tall", cx - 9, chasmY - 3, 2, ["dirt", "grass", "stone"], 0);
    b.placePropNear("mu-nat-taihu-rock", cx + 8, chasmY - 2, 2, ["dirt", "grass", "stone"], 0);
    b.placePropNear("mu-nat-bixi-stele", cx - 4, chasmY + 5, 2, ["dirt", "grass", "stone"], 0);
    b.placePropNear("mu-nat-bixi-stele", cx + 3, chasmY + 5, 2, ["dirt", "grass", "stone"], 0);
    b.scatterTrees(["mu-f18-nat-ancient-cliff-pine", "mu-w12-red-maple-tree"], 18, 0);

  } else if (style === "bamboo_hermitage") {
    // ── 죽림·매화 은거지 (Serene Bamboo & Plum-Blossom Hermitage) ──
    const streamX = 14;
    const southPathY = H - 8;

    b.paintMat({ x: 1, y: 4, w: streamX - 2, h: H - 5 }, "moss", true);
    b.paintMat({ x: streamX + 5, y: 2, w: W - (streamX + 6), h: H - 3 }, "moss", true);

    // Northern Waterfall feeding Continuous Curved Jade Stream (`mu-at-jade-stream`)
    b.paintMat({ x: 0, y: 0, w: streamX + 5, h: 3 }, "cliff");
    for (let y = 3; y < H; y++) {
      const sx = y >= cy + 5 && y <= H - 5 ? streamX + 1 : streamX;
      b.paintMat({ x: sx, y, w: 4, h: 1 }, "water");
      if (y === cy + 5 || y === H - 4) b.paintMat({ x: streamX, y, w: 5, h: 1 }, "water");
    }
    b.placeLandmarkFixture("mu-w12-cliff-waterfall-pool", streamX, 0, "prop", true);

    b.roadLine(cx, H - 1, cx, 0, 3, "soil");
    b.roadLine(0, cy, streamX - 1, cy, 3, "soil");
    b.roadLine(streamX + 4, cy, W - 1, cy, 3, "soil");
    b.roadLine(4, southPathY, streamX - 2, southPathY, 2, "soil");
    b.roadLine(streamX + 5, southPathY, W - 5, southPathY, 2, "soil");
    b.roadLine(4, cy, 4, southPathY, 2, "soil");

    // Vermilion Arch Bridge over exact 4-tile Jade Stream
    b.paintMat({ x: streamX, y: cy - 1, w: 4, h: 3 }, "water");
    b.placeLandmarkFixture("mu-prop-arch-bridge", streamX, cy - 1, "bridge", true);
    b.reserve({ x: streamX - 1, y: cy - 1, w: 6, h: 3 });

    const hutKit = pal.kit("mu-f18-bld-hermit-bamboo-hut") ? "mu-f18-bld-hermit-bamboo-hut" : "mu-bld-teahouse";
    const tombKit = pal.kit("mu-f18-bld-ancient-sword-tomb") ? "mu-f18-bld-ancient-sword-tomb" : "mu-w12-herb-drying-pavilion";
    const herbKit = pal.kit("mu-f18-bld-herbalist-hall") ? "mu-f18-bld-herbalist-hall" : "mu-bld-medicine-hall";

    b.placeBuilding(hutKit, 5, 5, cy, "soil");
    b.placeBuilding("mu-ogv2-bld-pavilion-sword", cx + 3, 4, cy, "soil");
    b.placeBuilding(tombKit, W - 10, 4, cy, "soil");
    b.placeBuilding("mu-bld-beggar-hut", 6, cy + 3, southPathY, "soil");
    b.placeBuilding(herbKit, cx + 4, cy + 3, southPathY, "soil");

    b.placePropNear("mu-f18-str-hex-plum-pavilion", cx - 5, 5, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-f18-prop-giant-sword-stele", W - 9, cy + 4, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-f18-nat-scholar-crag-tall", cx - 5, 12, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-nat-taihu-rock", streamX - 4, 11, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-f18-prop-lotus-water-vat", cx + 3, southPathY + 2, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-f18-nat-weeping-willow", streamX + 5, H - 7, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-f18-nat-plum-blossom-tree", W - 7, 12, 2, ["grass", "dirt"], 0);
    b.scatterTrees(
      [
        "mu-f18-nat-emerald-bamboo-grove",
        "mu-f18-nat-plum-blossom-tree",
        "mu-f18-nat-weeping-willow",
        "mu-nat-bamboo-grove",
      ],
      18,
      1,
    );

  } else if (style === "martial_dojo") {
    // ── 무관·비무대 (Walled Martial Dojo & Leitai Tournament Arena) ──
    const upperRoadY = 13;
    const lowerRoadY = H - 9;

    b.paintMat({ x: 1, y: 1, w: 6, h: H - 2 }, "moss", true);
    b.paintMat({ x: W - 7, y: 1, w: 6, h: H - 2 }, "moss", true);
    b.paintMat({ x: 8, y: 6, w: W - 16, h: H - 12 }, "bluestone", true);
    b.paintMat({ x: 10, y: upperRoadY + 2, w: W - 20, h: Math.max(4, cy - upperRoadY - 3) }, "brick", true);

    b.roadLine(cx, H - 1, cx, upperRoadY, 3, "bluestone");
    b.roadLine(cx - 5, upperRoadY, cx - 5, 2, 2, "bluestone");
    b.roadLine(cx + 5, upperRoadY, cx + 5, 2, 2, "bluestone");
    b.roadLine(cx - 5, 2, cx + 5, 2, 2, "bluestone");
    b.roadLine(cx, 2, cx, 0, 3, "bluestone");
    b.roadLine(0, cy, W - 1, cy, 3, "bluestone");
    b.roadLine(9, upperRoadY, W - 10, upperRoadY, 2, "bluestone");
    b.roadLine(9, lowerRoadY, W - 10, lowerRoadY, 2, "bluestone");

    // Southern Jade-Glazed Courtyard Wall with wide open central entrance
    for (let wx = 8; wx + 4 <= W - 8; wx += 4) {
      if (wx + 4 <= cx - 2 || wx >= cx + 3) {
        b.placeLandmarkFixture("mu-f18-str-glazed-wall-h", wx, H - 6, "wall", true);
      }
    }

    const biaojuKit = pal.kit("mu-f18-bld-escort-biaoju") ? "mu-f18-bld-escort-biaoju" : "mu-ogv2-bld-biaoju-gate";
    const herbKit = pal.kit("mu-f18-bld-herbalist-hall") ? "mu-f18-bld-herbalist-hall" : "mu-bld-medicine-hall";
    b.placeBuilding("mu-bld-martial-dojo", cx - 3, 4, upperRoadY, "bluestone");
    b.placeBuilding(biaojuKit, 9, 4, upperRoadY, "bluestone");
    b.placeBuilding("mu-bld-sword-forge", W - 16, 5, upperRoadY, "bluestone");
    b.placeBuilding("mu-bld-weapon-shop", 10, cy + 2, lowerRoadY, "bluestone");
    b.placeBuilding(herbKit, W - 17, cy + 2, lowerRoadY, "bluestone");

    b.placePropNear("mu-w12-spectator-stand-n", cx + 3, upperRoadY + 2, 2, ["brick", "stone"], 0);
    b.placePropNear("mu-prop-leitai-stage", cx + 4, cy + 2, 2, ["stone", "brick"], 0);
    b.placePropNear("mu-f18-prop-meihua-poles", 11, upperRoadY + 2, 2, ["brick", "stone"], 0);
    b.placePropNear("mu-f18-prop-archery-straw-targets", 16, upperRoadY + 2, 2, ["brick", "stone"], 0);
    b.placePropNear("mu-f18-prop-iron-palm-wok", cx - 5, upperRoadY + 3, 2, ["brick", "stone"], 0);
    b.placePropNear("mu-f18-prop-sect-war-drum", cx - 6, cy + 2, 2, ["stone", "brick"], 0);
    b.placePropNear("mu-ogv2-wooden-dummy-trio", 17, cy + 3, 2, ["stone", "brick"], 0);
    b.placePropNear("mu-f18-veh-biaoju-escort-wagon", 10, H - 3, 2, ["dirt", "stone", "grass"], 0);
    b.scatterTrees(["mu-f18-nat-ancient-cliff-pine", "mu-f18-nat-emerald-bamboo-grove", "mu-f18-nat-plum-blossom-tree"], 12, 1);

  } else {
    // ── scholar_quarter: 강남 운하 사합원 상점가 (Jiangnan Canal & Silk/Scholar Quarter) ──
    const canalX = 18;
    const northSt = 11;
    const southSt = H - 8;

    b.paintMat({ x: 1, y: 1, w: canalX - 3, h: H - 2 }, "moss", true);
    b.paintMat({ x: canalX + 6, y: 1, w: W - (canalX + 7), h: H - 2 }, "moss", true);

    // Continuous Jiangnan Jade Canal (`mu-at-jade-stream`) + Widened South Ferry Basin with Straight Quay
    b.paintMat({ x: canalX, y: 0, w: 4, h: cy + 3 }, "water");
    const sDockX = canalX - 2;
    const sDockY = cy + 4;
    b.paintMat({ x: sDockX - 3, y: cy + 3, w: 3, h: 8 }, "bluestone");
    b.paintMat({ x: sDockX, y: cy + 3, w: 7, h: H - 3 - (cy + 3) }, "water");
    b.paintMat({ x: canalX, y: H - 3, w: 4, h: 3 }, "water");

    b.roadLine(cx, H - 1, cx, 0, 3, "bluestone");
    b.roadLine(0, cy, canalX - 1, cy, 3, "bluestone");
    b.roadLine(canalX + 4, cy, W - 1, cy, 3, "bluestone");
    b.roadLine(4, northSt, canalX - 2, northSt, 2, "bluestone");
    b.roadLine(canalX + 5, northSt, W - 5, northSt, 2, "bluestone");
    b.roadLine(4, southSt, sDockX - 3, southSt, 2, "bluestone");
    b.roadLine(sDockX + 8, southSt, W - 5, southSt, 2, "bluestone");
    b.roadLine(4, northSt, 4, southSt, 2, "bluestone");
    b.roadLine(W - 5, northSt, W - 5, southSt, 2, "bluestone");

    b.paintMat({ x: cx + 3, y: northSt + 2, w: Math.max(8, W - 9 - (cx + 3)), h: cy - northSt - 3 }, "brick", true);

    // Vermilion Arch Bridge over exact 4-tile canal + Ferry Dock on Straight Quay + Sampan
    b.paintMat({ x: canalX, y: cy - 1, w: 4, h: 3 }, "water");
    b.placeLandmarkFixture("mu-prop-arch-bridge", canalX, cy - 1, "bridge", true);
    b.reserve({ x: canalX - 1, y: cy - 1, w: 6, h: 3 });

    b.placeLandmarkFixture("mu-w12-river-ferry-dock", sDockX, sDockY, "prop", true);
    if (H - 3 - (sDockY + 5) >= 2) {
      b.placeLandmarkFixture("mu-f18-veh-jiangnan-sampan", sDockX + 1, sDockY + 5, "prop", true);
    }

    const silkKit = pal.kit("mu-f18-bld-silk-brocade-shop") ? "mu-f18-bld-silk-brocade-shop" : "mu-bld-silk-shop";
    const pawnKit = pal.kit("mu-f18-bld-jianghu-pawnshop") ? "mu-f18-bld-jianghu-pawnshop" : "mu-bld-qianzhuang";
    const tavernKit = pal.kit("mu-f18-bld-beggar-clan-tavern") ? "mu-f18-bld-beggar-clan-tavern" : "mu-bld-river-tavern";

    b.placeBuilding("mu-bld-scholar-home", 5, 3, northSt, "bluestone");
    b.placeBuilding(silkKit, 11, 3, northSt, "bluestone");
    b.placeBuilding("mu-w12-courtesan-pavilion", cx + 3, 2, northSt, "bluestone");
    b.placeBuilding(pawnKit, W - 12, 3, northSt, "bluestone");

    b.placeBuilding(tavernKit, 5, cy + 3, southSt, "bluestone");
    b.placeBuilding("mu-bld-teahouse", cx + 3, cy + 3, southSt, "bluestone");
    b.placeBuilding("mu-bld-scholar-home", W - 12, cy + 3, southSt, "bluestone");

    b.placePropNear("mu-f18-str-hex-plum-pavilion", cx + 4, northSt + 2, 2, ["brick", "stone", "grass"], 0);
    b.placePropNear("mu-f18-prop-scroll-painting-stall", cx + 10, northSt + 2, 2, ["brick", "stone"], 0);
    b.placePropNear("mu-f18-prop-jade-curio-stall", cx + 14, northSt + 3, 2, ["brick", "stone"], 0);
    b.placePropNear("mu-f18-nat-scholar-crag-tall", 7, northSt + 2, 2, ["grass", "stone", "dirt"], 0);
    b.placePropNear("mu-nat-taihu-rock", cx + 10, cy + 4, 2, ["grass", "stone", "dirt"], 0);
    b.placePropNear("mu-f18-nat-weeping-willow", canalX - 5, 13, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-f18-nat-weeping-willow", canalX + 5, H - 6, 2, ["grass", "dirt"], 0);
    b.scatterTrees(["mu-f18-nat-weeping-willow", "mu-f18-nat-plum-blossom-tree", "mu-f18-nat-emerald-bamboo-grove"], 14, 1);
  }

  // Finalize all 4 halo-free 47-blob autotiles over unlocked ground cells
  b.finalizeAutotiles();

  const start: MurimCell = { x: cx, y: H - 2 };
  return { lower: b.lower, upper: b.upper, buildings: b.buildings, start, props: b.props, notes: b.notes };
}
