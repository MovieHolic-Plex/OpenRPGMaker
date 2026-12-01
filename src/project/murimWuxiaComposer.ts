// project/murimWuxiaComposer.ts
// 무림 강호 · 중원 협객 (murim_wuxia) 야외 구성기 — 용도(style)·씨앗·맵 크기만 주면 매번 다른 강호 무대를 결정론으로 짠다.
// 모든 건물은 남향이며 문 칸(doors)은 막힘, 바로 아래 접근칸(access)은 길망(start 및 맵 남·북·동·서 길 끝)과 연결된다.
import { createComposerPlacementTracker, type ComposerPlacementTracker } from "./composerPlacements";
import type { StructurePlacement, TilesetDef } from "./types";

export type MurimStyle = "sect_mountain" | "jianghu_town" | "bamboo_hermitage" | "martial_dojo" | "scholar_quarter" | "demon_sanctum";
export const MURIM_STYLES: readonly MurimStyle[] = ["sect_mountain", "jianghu_town", "bamboo_hermitage", "martial_dojo", "scholar_quarter", "demon_sanctum"];

export interface MurimKit {
  readonly id: string;
  readonly width: number;
  readonly height: number;
  readonly rows: readonly { readonly tiles: readonly number[]; readonly upperTiles?: readonly number[] }[];
  readonly door?: { readonly dx: number; readonly w: number };
}
export interface MurimPalette {
  tile(piece: string): number;
  kit(id: string): MurimKit | undefined;
}
export interface MurimCell { readonly x: number; readonly y: number }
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
  readonly placements?: StructurePlacement[];
}

export const MURIM_MIN_SIZE: Readonly<Record<MurimStyle, { w: number; h: number }>> = {
  sect_mountain: { w: 48, h: 42 },
  jianghu_town: { w: 50, h: 40 },
  bamboo_hermitage: { w: 44, h: 36 },
  martial_dojo: { w: 46, h: 38 },
  scholar_quarter: { w: 48, h: 38 },
  demon_sanctum: { w: 48, h: 40 },
};

export const MURIM_DEFAULT_SIZE: Readonly<Record<MurimStyle, { w: number; h: number }>> = {
  sect_mountain: { w: 54, h: 46 },
  jianghu_town: { w: 56, h: 42 },
  bamboo_hermitage: { w: 48, h: 38 },
  martial_dojo: { w: 50, h: 40 },
  scholar_quarter: { w: 52, h: 40 },
  demon_sanctum: { w: 52, h: 42 },
};

export const MURIM_STYLE_KO: Readonly<Record<MurimStyle, string>> = {
  sect_mountain: "명문정파 본산(산문 패루 + 청석 연무장 + 대웅전·장경각·정심원)",
  jianghu_town: "강호 객잔 거리(객잔·주루·표국·병기점·노점 가도)",
  bamboo_hermitage: "죽림·도화 은거지(논검정·다관·약방·비취 연못)",
  martial_dojo: "무관·비무대(연무관·뇌대 비무대·목인장·십팔반병기)",
  scholar_quarter: "강남 사합원 상점가(백벽 민가·비단방·전장·무지개다리 수로)",
  demon_sanctum: "마교 혈마전 총단(절벽 협곡·혈마전·단약방·대장기)",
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
};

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
function pick<T>(rng: () => number, xs: readonly T[]): T { return xs[Math.floor(rng() * xs.length)]!; }

type Use = "grass" | "dirt" | "stone" | "water" | "cliff" | "bridge" | "bld" | "prop" | "wall";
interface Rect { x: number; y: number; w: number; h: number }

const fullId = (id: string): string => (id.startsWith("mu-") ? id : `mu-${id}`);

export function murimPaletteFromTileset(tileset: Pick<TilesetDef, "tileGroups" | "structureKits">): MurimPalette {
  const tiles = new Map<string, number>();
  for (const g of tileset.tileGroups ?? []) {
    if (g.tileIds?.length === 1 && g.id.startsWith("mu:mu-")) {
      tiles.set(g.id.slice(3), g.tileIds[0]!);
      tiles.set(g.id.slice(6), g.tileIds[0]!);
    }
  }
  const kits = new Map<string, MurimKit>();
  for (const k of tileset.structureKits ?? []) {
    const ent = (k.parts ?? []).find((p) => p.kind === "entrance") as { dx?: number; w?: number } | undefined;
    kits.set(k.id, {
      id: k.id,
      width: k.width,
      height: k.height,
      rows: k.rows,
      ...(ent && typeof ent.dx === "number" ? { door: { dx: ent.dx, w: ent.w ?? 1 } } : {}),
    });
  }
  return {
    tile: (piece) => tiles.get(piece) ?? tiles.get(`mu-${piece}`) ?? -1,
    kit: (id) => kits.get(fullId(id)),
  };
}

class Board {
  readonly lower: number[];
  readonly upper: number[];
  readonly use: Use[];
  readonly reserved: boolean[];
  readonly tracker: ComposerPlacementTracker;
  readonly buildings: MurimBuilding[] = [];
  readonly props: { kit: string; x: number; y: number }[] = [];
  readonly notes: string[] = [];
  private readonly grassSet: number[];
  private readonly dirtSet: number[];
  private readonly stoneSet: number[];
  private readonly waterSet: number[];
  private readonly cliffSet: number[];

  constructor(readonly W: number, readonly H: number, readonly pal: MurimPalette, readonly rng: () => number, readonly seed: number) {
    this.grassSet = ["grass-a", "grass-b", "grass-c", "grass-d"].map((p) => pal.tile(p)).filter((t) => t >= 0);
    this.dirtSet = ["dirt-a", "dirt-b", "dirt-c", "dirt-d"].map((p) => pal.tile(p)).filter((t) => t >= 0);
    this.stoneSet = ["stone-a", "stone-b", "stone-c", "stone-d"].map((p) => pal.tile(p)).filter((t) => t >= 0);
    this.waterSet = ["water-a", "water-b"].map((p) => pal.tile(p)).filter((t) => t >= 0);
    this.cliffSet = ["cliff-a", "cliff-b", "cliff-c", "cliff-d"].map((p) => pal.tile(p)).filter((t) => t >= 0);
    if (!this.grassSet.length || !this.dirtSet.length || !this.stoneSet.length || !this.waterSet.length) {
      throw new Error("murim_wuxia 기본 지형 조각(grass/dirt/stone/water)이 시트에 없다");
    }
    this.lower = new Array(W * H).fill(0);
    this.upper = new Array(W * H).fill(-1);
    this.use = new Array(W * H).fill("grass");
    this.reserved = new Array(W * H).fill(false);
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        this.lower[y * W + x] = this.grassAt(x, y);
      }
    }
    this.tracker = createComposerPlacementTracker(W, H, { lower: this.lower, upper: this.upper });
  }

  in(x: number, y: number): boolean { return x >= 0 && y >= 0 && x < this.W && y < this.H; }
  private grassAt(x: number, y: number): number { return this.grassSet[Math.floor(hash2(x, y, this.seed + 11) * this.grassSet.length)]!; }
  private dirtAt(x: number, y: number): number { return this.dirtSet[Math.floor(hash2(x, y, this.seed + 23) * this.dirtSet.length)]!; }
  private stoneAt(x: number, y: number): number { return this.stoneSet[Math.floor(hash2(x, y, this.seed + 37) * this.stoneSet.length)]!; }
  private waterAt(x: number, y: number): number { return this.waterSet[(x + y) % this.waterSet.length]!; }
  private cliffAt(x: number, y: number): number { return this.cliffSet[Math.floor(hash2(x, y, this.seed + 53) * this.cliffSet.length)] ?? this.stoneAt(x, y); }

  paint(r: Rect, kind: "grass" | "dirt" | "stone" | "water" | "cliff"): void {
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        if (!this.in(x, y)) continue;
        const i = y * this.W + x;
        if (this.use[i] === "bld" || this.use[i] === "prop" || this.use[i] === "wall" || this.use[i] === "bridge") continue;
        this.use[i] = kind;
        this.lower[i] = kind === "dirt" ? this.dirtAt(x, y) : kind === "stone" ? this.stoneAt(x, y) : kind === "water" ? this.waterAt(x, y) : kind === "cliff" ? this.cliffAt(x, y) : this.grassAt(x, y);
      }
    }
  }

  roadLine(x0: number, y0: number, x1: number, y1: number, width: number, mat: "dirt" | "stone" = "dirt"): void {
    const hw = Math.floor(width / 2);
    let cx = x0, cy = y0;
    while (cx !== x1) {
      this.paint({ x: cx - hw, y: cy - hw, w: width, h: width }, mat);
      this.reserve({ x: cx - hw, y: cy - hw, w: width, h: width });
      cx += cx < x1 ? 1 : -1;
    }
    while (cy !== y1) {
      this.paint({ x: cx - hw, y: cy - hw, w: width, h: width }, mat);
      this.reserve({ x: cx - hw, y: cy - hw, w: width, h: width });
      cy += cy < y1 ? 1 : -1;
    }
    this.paint({ x: x1 - hw, y: y1 - hw, w: width, h: width }, mat);
    this.reserve({ x: x1 - hw, y: y1 - hw, w: width, h: width });
  }

  reserve(r: Rect): void {
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        if (this.in(x, y)) this.reserved[y * this.W + x] = true;
      }
    }
  }

  canPlace(r: Rect, margin: number, allow: readonly Use[]): boolean {
    for (let y = r.y - margin; y < r.y + r.h + margin; y++) {
      for (let x = r.x - margin; x < r.x + r.w + margin; x++) {
        const inside = x >= r.x && y >= r.y && x < r.x + r.w && y < r.y + r.h;
        if (!this.in(x, y)) { if (inside) return false; continue; }
        const i = y * this.W + x;
        if (inside) {
          if (!allow.includes(this.use[i]!) || this.reserved[i]) return false;
        } else if (this.use[i] === "bld" || this.use[i] === "prop" || this.use[i] === "wall" || this.use[i] === "water" || this.use[i] === "cliff") {
          return false;
        }
      }
    }
    return true;
  }

  stampRaw(kitId: string, x: number, y: number, use: Use): MurimKit {
    const kit = this.pal.kit(kitId);
    if (!kit) throw new Error(`murim_wuxia 에 키트 ${fullId(kitId)} 가 없다`);
    return this.tracker.track(kit.id, x, y, kit.width, kit.height, () => {
      kit.rows.forEach((row, ry) => {
        for (let cx = 0; cx < kit.width; cx++) {
          const X = x + cx, Y = y + ry;
          if (!this.in(X, Y)) continue;
          const i = Y * this.W + X;
          const lo = row.tiles[cx] ?? -1;
          const up = row.upperTiles?.[cx] ?? -1;
          if (lo < 0 && up < 0) continue;
          if (lo >= 0) this.lower[i] = lo;
          if (up >= 0) this.upper[i] = up;
          this.use[i] = use;
        }
      });
      return kit;
    });
  }

  placeBuilding(kitId: string, x: number, y: number, connectY: number, roadMat: "dirt" | "stone" = "stone"): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    const r: Rect = { x, y, w: kit.width, h: kit.height };
    if (y + kit.height + 2 >= this.H - 1 || x < 2 || x + kit.width > this.W - 2) return false;
    for (let cy = r.y; cy < r.y + r.h; cy++) {
      for (let cx = r.x; cx < r.x + r.w; cx++) {
        const u = this.use[cy * this.W + cx];
        if (u === "bld" || u === "prop" || u === "wall" || u === "water" || u === "cliff" || u === "bridge") return false;
      }
    }
    this.stampRaw(kitId, x, y, "bld");
    const doorDx = kit.door?.dx ?? Math.floor(kit.width / 2);
    const doorW = kit.door?.w ?? 1;
    const doors: MurimCell[] = [];
    const access: MurimCell[] = [];
    for (let k = 0; k < doorW; k++) {
      const dx = x + doorDx + k;
      doors.push({ x: dx, y: y + kit.height - 1 });
      access.push({ x: dx, y: y + kit.height });
    }
    // Clear and pave 2 rows south of door, then connect down/up to connectY
    this.paint({ x: doors[0]!.x - 1, y: y + kit.height, w: doorW + 2, h: 2 }, roadMat);
    this.reserve({ x: doors[0]!.x - 1, y: y + kit.height, w: doorW + 2, h: 2 });
    this.roadLine(access[0]!.x, access[0]!.y, access[0]!.x, connectY, 2, roadMat);
    const full = fullId(kitId);
    this.buildings.push({ name: BLD_NAME[full] ?? full, kit: full, rect: r, doors, access });
    return true;
  }

  placeProp(kitId: string, x: number, y: number, allow: readonly Use[] = ["grass", "stone", "dirt"], margin = 1): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    if (!this.canPlace({ x, y, w: kit.width, h: kit.height }, margin, allow)) return false;
    this.stampRaw(kitId, x, y, "prop");
    this.props.push({ kit: fullId(kitId), x, y });
    return true;
  }

  scatterTrees(treeIds: readonly string[], count: number): void {
    for (let i = 0; i < count * 8 && count > 0; i++) {
      const id = pick(this.rng, treeIds);
      const kit = this.pal.kit(id);
      if (!kit) continue;
      const x = 1 + Math.floor(this.rng() * (this.W - kit.width - 2));
      const y = 1 + Math.floor(this.rng() * (this.H - kit.height - 2));
      if (this.placeProp(id, x, y, ["grass"], 1)) count--;
    }
  }
}

export function composeMurimWuxia(spec: MurimSpec, pal: MurimPalette): MurimResult {
  const { width: W, height: H, style } = spec;
  const seed = spec.seed ?? 1;
  const rng = mulberry(seed * 7919 + 101);
  const b = new Board(W, H, pal, rng, seed);
  const cx = Math.floor(W / 2);
  const cy = Math.floor(H / 2);

  // Cardinal 4-edge road arteries so build_places links N/S/E/W cleanly on every style
  const mainMat: "dirt" | "stone" = style === "sect_mountain" || style === "martial_dojo" || style === "demon_sanctum" ? "stone" : "dirt";
  b.roadLine(cx, H - 1, cx, 0, 3, mainMat);
  b.roadLine(0, cy, W - 1, cy, 3, mainMat);

  if (style === "sect_mountain") {
    // Northern cliff rim with open north gate gap, grand bluestone martial plaza, Shanmen pailou on south approach
    b.paint({ x: 0, y: 0, w: cx - 3, h: 3 }, "cliff");
    b.paint({ x: cx + 4, y: 0, w: W - (cx + 4), h: 3 }, "cliff");
    b.paint({ x: 10, y: 8, w: W - 20, h: H - 18 }, "stone");
    b.placeBuilding("mu-bld-sect-main-hall", cx - 3, 4, 15, "stone");
    b.placeBuilding("mu-bld-zhangmen-hall", 11, 6, 15, "stone");
    b.placeBuilding("mu-bld-scripture-tower", W - 17, 5, 15, "stone");
    b.placeBuilding("mu-bld-martial-dojo", 11, cy + 2, cy, "stone");
    b.placeBuilding("mu-bld-elixir-hall", W - 17, cy + 2, cy, "stone");
    // Shanmen Pailou centered over south avenue (walkable columns dx=2..3 align with cx-1..cx!)
    const pailouY = H - 9;
    b.stampRaw("mu-bld-shanmen-pailou", cx - 3, pailouY, "wall");
    b.reserve({ x: cx - 1, y: pailouY, w: 2, h: 6 });
    b.placeProp("mu-dojo-stone-lions", cx - 1, pailouY + 5, ["stone", "dirt", "grass"], 0);
    b.placeProp("mu-prop-bronze-ding", cx - 1, 14, ["stone"], 1);
    b.placeProp("mu-prop-sect-banners", 18, 13, ["stone"], 1);
    b.placeProp("mu-prop-sect-banners", W - 21, 13, ["stone"], 1);
    b.placeProp("mu-nat-stone-lantern", cx - 4, 16, ["stone"], 0);
    b.placeProp("mu-nat-stone-lantern", cx + 4, 16, ["stone"], 0);
    b.scatterTrees(["mu-nat-cliff-pine", "mu-nat-bamboo-grove"], 16);
  } else if (style === "jianghu_town") {
    // Bustling Jianghu crossroads inn, wine tower, escort agency, weapon shop, pawnshop, street stalls
    const northRoadY = 12;
    const southRoadY = H - 10;
    b.roadLine(4, northRoadY, W - 5, northRoadY, 3, "dirt");
    b.roadLine(4, southRoadY, W - 5, southRoadY, 3, "dirt");
    b.placeBuilding("mu-bld-inn-keshe", 7, 3, northRoadY, "dirt");
    b.placeBuilding("mu-bld-river-tavern", 16, 4, northRoadY, "dirt");
    b.placeBuilding("mu-bld-biaoju-gate", cx + 3, 4, northRoadY, "dirt");
    b.placeBuilding("mu-bld-weapon-shop", W - 13, 4, northRoadY, "dirt");
    b.placeBuilding("mu-bld-qianzhuang", 7, cy - 7, cy, "dirt");
    b.placeBuilding("mu-bld-medicine-hall", W - 13, cy - 7, cy, "dirt");
    b.placeBuilding("mu-bld-teahouse", 8, cy + 3, southRoadY, "dirt");
    b.placeBuilding("mu-bld-sword-forge", W - 15, cy + 3, southRoadY, "dirt");
    b.placeProp("mu-prop-baozi-stall", cx - 6, northRoadY + 2, ["grass", "dirt"], 1);
    b.placeProp("mu-prop-escort-cart", cx + 4, northRoadY + 2, ["grass", "dirt"], 1);
    b.placeProp("mu-inn-wine-jars-counter", 16, northRoadY + 2, ["grass", "dirt"], 1);
    b.placeProp("mu-prop-courtyard-well", cx - 5, southRoadY - 4, ["grass", "dirt"], 1);
    b.scatterTrees(["mu-nat-peach-tree", "mu-nat-bamboo-grove", "mu-nat-cliff-pine"], 14);
  } else if (style === "bamboo_hermitage") {
    // Serene Bamboo & Peach-Blossom Hermitage with Jade Stream, East-West Arch Bridge, Lotus Pond, Sword Pavilion, Teahouse & Clinic
    const streamX = 16;
    b.paint({ x: streamX, y: 0, w: 4, h: H }, "water");
    b.stampRaw("mu-prop-arch-bridge", streamX, cy - 1, "bridge");
    b.reserve({ x: streamX - 1, y: cy - 1, w: 6, h: 3 });
    b.placeProp("mu-terrain-lotus-water", W - 15, cy + 5, ["grass"], 1);
    b.placeBuilding("mu-bld-pavilion-sword", cx + 2, 4, cy, "dirt");
    b.placeBuilding("mu-bld-teahouse", 6, 5, cy, "dirt");
    b.placeBuilding("mu-bld-medicine-hall", W - 13, 5, cy, "dirt");
    b.placeBuilding("mu-bld-beggar-hut", 7, cy + 4, cy, "dirt");
    b.placeProp("mu-ancient-sword-stele", cx + 8, 8, ["grass"], 1);
    b.placeProp("mu-nat-taihu-rock", cx - 3, 8, ["grass"], 1);
    b.placeProp("mu-dojo-meditation-dais", cx + 4, cy + 4, ["grass"], 1);
    b.scatterTrees(["mu-nat-bamboo-grove", "mu-nat-peach-tree"], 22);
  } else if (style === "martial_dojo") {
    // Walled Martial Dojo & Leitai Tournament Arena
    b.paint({ x: 8, y: 6, w: W - 16, h: H - 12 }, "stone");
    for (let wx = 8; wx <= W - 11; wx += 3) {
      if (Math.abs(wx - cx) > 3) b.stampRaw("mu-wall-courtyard-h", wx, H - 6, "wall");
    }
    b.placeBuilding("mu-bld-martial-dojo", cx - 3, 4, 14, "stone");
    b.placeBuilding("mu-bld-biaoju-gate", 10, 5, 14, "stone");
    b.placeBuilding("mu-bld-sword-forge", W - 16, 5, 14, "stone");
    b.placeBuilding("mu-bld-scholar-home", 10, cy + 2, cy, "stone");
    b.placeBuilding("mu-bld-medicine-hall", W - 15, cy + 2, cy, "stone");
    b.placeProp("mu-prop-leitai-stage", cx + 4, cy - 6, ["stone"], 1);
    b.placeProp("mu-wooden-dummy-trio", 18, 13, ["stone"], 1);
    b.placeProp("mu-plum-blossom-poles", W - 21, 13, ["stone"], 1);
    b.placeProp("mu-dojo-sandbag-frame", 18, cy + 3, ["stone"], 1);
    b.placeProp("mu-dojo-archery-targets", W - 21, cy + 4, ["stone"], 1);
    b.placeProp("mu-eighteen-weapons-rack", cx - 6, 13, ["stone"], 1);
    b.placeProp("mu-dojo-drum-rack", cx - 6, cy - 4, ["stone"], 1);
    b.placeProp("mu-dojo-stone-locks", 23, cy + 4, ["stone"], 1);
    b.scatterTrees(["mu-nat-cliff-pine", "mu-nat-bamboo-grove"], 12);
  } else if (style === "scholar_quarter") {
    // Jiangnan North-South Canal & White-Wall Courtyard Quarter crossed East-West by Vermilion Arch Bridge
    const canalX = 18;
    b.paint({ x: canalX, y: 0, w: 4, h: H }, "water");
    b.stampRaw("mu-prop-arch-bridge", canalX, cy - 1, "bridge");
    b.reserve({ x: canalX - 1, y: cy - 1, w: 6, h: 3 });
    const northSt = 12;
    b.roadLine(5, northSt, canalX - 2, northSt, 2, "stone");
    b.roadLine(canalX + 5, northSt, W - 6, northSt, 2, "stone");
    b.roadLine(9, northSt, 9, cy, 2, "stone");
    b.placeBuilding("mu-bld-scholar-home", 6, 4, northSt, "stone");
    b.placeBuilding("mu-bld-silk-shop", 12, 4, northSt, "stone");
    b.placeBuilding("mu-bld-zhangmen-hall", cx + 2, 4, northSt, "stone");
    b.placeBuilding("mu-bld-qianzhuang", W - 13, 4, northSt, "stone");
    b.placeBuilding("mu-bld-river-tavern", 7, cy + 3, cy, "stone");
    b.placeBuilding("mu-bld-teahouse", cx + 3, cy + 3, cy, "stone");
    b.placeBuilding("mu-bld-scholar-home", W - 14, cy + 3, cy, "stone");
    b.placeProp("mu-nat-taihu-rock", cx - 3, northSt + 2, ["grass", "stone"], 1);
    b.placeProp("mu-prop-courtyard-well", cx + 9, northSt + 2, ["grass", "stone"], 1);
    b.scatterTrees(["mu-nat-peach-tree", "mu-nat-bamboo-grove"], 14);
  } else {
    // demon_sanctum: Unorthodox Blood/Demon Cult Fortress amidst crags
    b.paint({ x: 0, y: 0, w: cx - 3, h: 4 }, "cliff");
    b.paint({ x: cx + 4, y: 0, w: W - (cx + 4), h: 4 }, "cliff");
    b.paint({ x: 9, y: 8, w: W - 18, h: H - 16 }, "stone");
    b.placeBuilding("mu-bld-demon-hall", cx - 3, 4, 14, "stone");
    b.placeBuilding("mu-bld-elixir-hall", 11, 6, 14, "stone");
    b.placeBuilding("mu-bld-sword-forge", W - 17, 6, 14, "stone");
    b.placeBuilding("mu-bld-scripture-tower", 11, cy + 1, cy, "stone");
    b.placeBuilding("mu-bld-weapon-shop", W - 16, cy + 2, cy, "stone");
    b.placeProp("mu-alchemy-pill-furnace", cx - 6, 13, ["stone"], 1);
    b.placeProp("mu-prop-bronze-ding", cx + 4, 13, ["stone"], 1);
    b.placeProp("mu-prop-sect-banners", 18, 14, ["stone"], 1);
    b.placeProp("mu-prop-sect-banners", W - 21, 14, ["stone"], 1);
    b.placeProp("mu-prop-sect-monolith", cx - 5, H - 9, ["grass", "stone"], 1);
    b.placeProp("mu-nat-bixi-stele", cx + 4, H - 9, ["grass", "stone"], 1);
    b.scatterTrees(["mu-nat-cliff-pine"], 14);
  }

  const start: MurimCell = { x: cx, y: H - 2 };
  return { lower: b.lower, upper: b.upper, buildings: b.buildings, start, props: b.props, notes: b.notes, placements: b.tracker.placements };
}
