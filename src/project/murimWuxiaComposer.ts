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
  readonly door?: { readonly dx: number; readonly dy?: number; readonly w: number };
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
  sect_mountain: "명문정파 본산(산문 패루 + 청석 연무장 + 대웅전·장경각·연단전·비무대)",
  jianghu_town: "강호 객잔 거리(용문객잔·용문표국·취홍루·암시장·나루터·노점 가도)",
  bamboo_hermitage: "죽림·도화 은거지(절벽 폭포·논검정·약초방·검총·비취 연못)",
  martial_dojo: "무관·비무대(연무관·귀빈 단상·뇌대 비무대·목인장·십팔반병기)",
  scholar_quarter: "강남 사합원 상점가(백벽 민가·취홍루·비단방·전장·운하 나루터)",
  demon_sanctum: "마교 혈마전 총단(절벽 협곡·혈마전·흑요 혈단·만독솥·검총·출렁다리)",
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
  "mu-bgen-orthodox-sect-palace": "정파 총본산 중층 대웅전 단지",
  "mu-bgen-cloud-bridge-inn": "강호 운교 쌍둥이 대객잔",
  "mu-bgen-bell-scripture-pavilion": "사층 황금범종루·장경각",
  "mu-bgen-sword-forge-arcade": "명검 대장간 무기보 아케이드",
  "mu-bgen-biaoju-carriage-compound": "천하표국 마차 대문채",
  "mu-bgen-bamboo-tea-cloister": "강남 죽림 다원 사합원",
  "mu-bgen-demon-cult-terrace-altar": "마교 천마단 화로보루",
  "mu-bgen-martial-arena-portico": "무림맹 비무대회 정전",
  "mu-ogv2-bld-sect-main-hall": "정파 대웅보전",
  "mu-ogv2-bld-inn-keshe": "강호 이층 객잔",
  "mu-ogv2-bld-pavilion-sword": "청기와 논검정",
  "mu-ogv2-bld-scripture-tower": "팔각 장경각",
  "mu-ogv2-bld-biaoju-gate": "무장 호송 표국",
  "mu-ogv2-bld-elixir-hall": "청기와 단약방",
  "mu-w12-grand-inn-2f": "용문객잔 대주루",
  "mu-w12-escort-bureau": "용문표국 본채",
  "mu-w12-courtesan-pavilion": "취홍루 화방 기루",
  "mu-w12-black-market-den": "귀시 암시장 전당포",
  "mu-w12-herb-drying-pavilion": "약왕곡 약초 공방",
  "mu-w12-sutra-pagoda": "장경각 삼층 목탑",
  "mu-w12-alchemy-furnace-hall": "단약방 팔괘 연단전",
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
    const ent = (k.parts ?? []).find((p) => p.kind === "entrance") as { dx?: number; dy?: number; w?: number } | undefined;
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
      ...(ent && typeof ent.dx === "number" ? { door: { dx: ent.dx, dy: ent.dy, w: ent.w ?? 1 } } : {}),
    });
  }
  return {
    tile: (piece) => tiles.get(piece) ?? tiles.get(`mu-${piece}`) ?? -1,
    kit: (id) => kits.get(fullId(id)),
  };
}

function rectsOverlap(a: Rect, b: Rect, pad = 0): boolean {
  return a.x - pad < b.x + b.w && b.x < a.x + a.w + pad && a.y - pad < b.y + b.h && b.y < a.y + a.h + pad;
}

class Board {
  readonly lower: number[];
  readonly upper: number[];
  readonly use: Use[];
  readonly occupied: boolean[];
  readonly reserved: boolean[];
  readonly tracker: ComposerPlacementTracker;
  readonly boxes: Rect[] = [];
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
    this.occupied = new Array(W * H).fill(false);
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
        if (this.occupied[i] || this.use[i] === "bld" || this.use[i] === "prop" || this.use[i] === "wall" || this.use[i] === "bridge") continue;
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
    this.tracker.track(kit.id, x, y, kit.width, kit.height, () => {
      for (let ry = 0; ry < kit.height; ry++) {
        const row = kit.rows[ry];
        for (let rx = 0; rx < kit.width; rx++) {
          const X = x + rx, Y = y + ry;
          if (!this.in(X, Y)) continue;
          const i = Y * this.W + X;
          const lo = row?.tiles[rx] ?? -1;
          const up = row?.upperTiles?.[rx] ?? -1;
          if (lo >= 0) {
            this.lower[i] = lo;
            if (up < 0) this.upper[i] = -1;
          }
          if (up >= 0) this.upper[i] = up;
          this.occupied[i] = true;
          this.use[i] = use;
        }
      }
    });
    this.boxes.push(r);
    if (recordProp) this.props.push({ kit: kit.id, x, y });
  }

  /** 다리·산문 패루·선착장·폭포 등 특수 지형 결합 키트를 겹침 없이 찍는다. */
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

  placeBuilding(kitId: string, x: number, y: number, connectY: number, roadMat: "dirt" | "stone" = "stone"): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    const r: Rect = { x, y, w: kit.width, h: kit.height };
    if (y < 1 || y + kit.height + 2 > this.H - 1 || x < 2 || x + kit.width > this.W - 2) return false;
    if (this.hasBoxOverlap(r, 0)) return false;
    for (let cy = r.y; cy < r.y + r.h; cy++) {
      for (let cx = r.x; cx < r.x + r.w; cx++) {
        const i = cy * this.W + cx;
        const u = this.use[i];
        if (this.occupied[i] || this.reserved[i] || u === "bld" || u === "prop" || u === "wall" || u === "water" || u === "cliff" || u === "bridge") {
          return false;
        }
      }
    }
    const doorDx = kit.door?.dx ?? Math.floor(kit.width / 2);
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
    const doorDy = kit.door?.dy ?? kit.height - 1;
    const doors: MurimCell[] = [];
    const access: MurimCell[] = [];
    for (let k = 0; k < doorW; k++) {
      const dx = x + doorDx + k;
      doors.push({ x: dx, y: y + doorDy });
      access.push({ x: dx, y: y + doorDy + 1 });
      if (doorDy + 1 < kit.height) {
        this.reserve({ x: dx, y: y + doorDy + 1, w: 1, h: kit.height - doorDy });
      }
    }
    this.paint(apron, roadMat);
    this.reserve(apron);
    const outerY = y + kit.height;
    if (connectY >= outerY) {
      this.roadLine(access[0]!.x, outerY + 1, access[0]!.x, connectY, 2, roadMat);
    } else {
      const sideX = x - 2 >= 2 ? x - 1 : x + kit.width;
      this.roadLine(access[0]!.x, outerY + 1, sideX, outerY + 1, 2, roadMat);
      this.roadLine(sideX, outerY + 1, sideX, connectY, 2, roadMat);
    }
    const full = fullId(kitId);
    this.buildings.push({ name: BLD_NAME[full] ?? full, kit: full, rect: r, doors, access });
    return true;
  }

  placeBuildingChoice(
    kitIds: readonly string[],
    x: number,
    y: number,
    connectY: number,
    roadMat: "dirt" | "stone" = "stone",
  ): string | undefined {
    for (const id of kitIds) {
      for (const [sx, sy] of [[0, 0], [0, -1], [-1, 0], [1, 0], [-2, -1], [0, -2]] as const) {
        if (this.placeBuilding(id, x + sx, y + sy, connectY, roadMat)) return id;
      }
    }
    return undefined;
  }

  placeProp(kitId: string, x: number, y: number, allow: readonly Use[] = ["grass", "stone", "dirt"], margin = 0, allowReserved = false): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    if (!this.canPlace({ x, y, w: kit.width, h: kit.height }, margin, allow, allowReserved)) return false;
    this.stampBox(kit, x, y, "prop", true);
    return true;
  }

  placePropNear(kitId: string, tx: number, ty: number, radius: number, allow: readonly Use[] = ["grass", "stone", "dirt"], margin = 0): boolean {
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
    for (let i = 0; i < count * 24 && placed < count; i++) {
      const id = pick(this.rng, treeIds);
      const kit = this.pal.kit(id);
      if (!kit) continue;
      const x = 1 + Math.floor(this.rng() * Math.max(1, this.W - kit.width - 2));
      const y = 1 + Math.floor(this.rng() * Math.max(1, this.H - kit.height - 2));
      if (this.placeProp(id, x, y, ["grass"], margin)) placed++;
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
  const flip = seed % 2 === 1 ? 0 : 1;

  if (style === "sect_mountain") {
    // ── 명문정파 본산 (Orthodox Sect Mountain Sanctuary) ──
    const terraceLeft = 8;
    const terraceRight = W - 8;
    const useSectBgen = H >= 42 && W >= 50 && Boolean(pal.kit("mu-bgen-orthodox-sect-palace"));
    const upperRoadY = useSectBgen ? 17 : 14;
    const lowerRoadY = H - 11;

    // Northern mountain cliff rim with central mountain pass & cascading waterfall pool
    b.paint({ x: 0, y: 0, w: cx - 3, h: 3 }, "cliff");
    b.paint({ x: cx + 4, y: 0, w: W - (cx + 4), h: 3 }, "cliff");
    const wfX = 3;
    b.placeLandmarkFixture("mu-w12-cliff-waterfall-pool", wfX, 0, "prop", true);

    // Grand bluestone terrace + cardinal & ceremonial bypass roads around Main Hall
    b.paint({ x: terraceLeft, y: 8, w: terraceRight - terraceLeft, h: lowerRoadY - 6 }, "stone");
    b.roadLine(cx, H - 1, cx, upperRoadY, 3, "stone");
    const sectBypassW = useSectBgen ? 9 : 5;
    const sectBypassE = useSectBgen ? 8 : 5;
    b.roadLine(cx - sectBypassW, upperRoadY, cx - sectBypassW, 3, 1, "stone");
    b.roadLine(cx + sectBypassE, upperRoadY, cx + sectBypassE, 3, 1, "stone");
    b.roadLine(cx - sectBypassW, 3, cx + sectBypassE, 3, 1, "stone");
    b.roadLine(cx, 2, cx, 0, 3, "stone");
    b.roadLine(0, cy, W - 1, cy, 3, "stone");
    b.roadLine(terraceLeft, upperRoadY, terraceRight, upperRoadY, 2, "stone");
    b.roadLine(terraceLeft, lowerRoadY, terraceRight, lowerRoadY, 2, "stone");
    b.roadLine(terraceLeft, upperRoadY, terraceLeft, lowerRoadY, 2, "stone");
    b.roadLine(terraceRight, upperRoadY, terraceRight, lowerRoadY, 2, "stone");

    // Upper Sanctuary Halls: building-gen Orthodox Palace / Bell-Scripture Pavilion first, legacy wing fallback
    const placedSectCompound = useSectBgen
      ? b.placeBuildingChoice(["mu-bgen-orthodox-sect-palace"], cx - 8, 4, upperRoadY, "stone")
      : undefined;
    if (!placedSectCompound) {
      const mainHallKit = pal.kit("mu-ogv2-bld-sect-main-hall") ? "mu-ogv2-bld-sect-main-hall" : "mu-bld-sect-main-hall";
      b.placeBuilding(mainHallKit, cx - 3, 4, upperRoadY, "stone");
      b.placeBuilding("mu-bld-zhangmen-hall", 11, 6, upperRoadY, "stone");
      b.placeBuilding("mu-w12-sutra-pagoda", W - 17, 3, upperRoadY, "stone");
    } else {
      b.placeBuildingChoice(["mu-bgen-bell-scripture-pavilion", "mu-w12-sutra-pagoda"], W - 16, 4, upperRoadY, "stone");
    }

    // Lower Sanctuary Wings: Martial Dojo & Octagonal Alchemy Furnace Hall
    const westWingKit = flip ? "mu-w12-alchemy-furnace-hall" : "mu-bld-martial-dojo";
    const eastWingKit = flip ? "mu-bld-martial-dojo" : "mu-w12-alchemy-furnace-hall";
    b.placeBuilding(westWingKit, 11, cy + 2, lowerRoadY, "stone");
    b.placeBuilding(eastWingKit, W - 17, cy + 2, lowerRoadY, "stone");

    // Shanmen Pailou on Southern Approach with wide bluestone forecourt around pillars
    const pailouY = H - 8;
    b.paint({ x: cx - 6, y: pailouY - 1, w: 12, h: 7 }, "stone");
    b.reserve({ x: cx - 5, y: pailouY, w: 2, h: 5 });
    b.reserve({ x: cx + 3, y: pailouY, w: 2, h: 5 });
    b.placeLandmarkFixture("mu-bld-shanmen-pailou", cx - 3, pailouY, "wall", true);
    b.placePropNear("mu-dojo-stone-lions", cx - 7, pailouY + 2, 2, ["stone", "grass"], 0);
    b.placePropNear("mu-dojo-stone-lions", cx + 4, pailouY + 2, 2, ["stone", "grass"], 0);

    // Tournament Arena: VIP Spectator Stand facing Leitai Stage across central avenue
    b.placePropNear("mu-w12-spectator-stand-n", cx + 3, cy - 5, 2, ["stone"], 0);
    b.placePropNear("mu-prop-leitai-stage", cx + 4, cy + 2, 2, ["stone"], 0);

    // Martial Training Apparatus & Ceremonial Props
    b.placePropNear("mu-w12-plum-blossom-poles", cx - 8, cy - 5, 2, ["stone"], 0);
    b.placePropNear("mu-w12-wooden-dummy-pair", cx - 12, cy - 4, 2, ["stone"], 0);
    b.placePropNear("mu-w12-weapon-rack-outdoor", cx - 7, cy + 3, 2, ["stone"], 0);
    b.placePropNear("mu-dojo-drum-rack", cx - 7, cy + 6, 2, ["stone"], 0);
    b.placePropNear("mu-prop-bronze-ding", cx - 6, 11, 2, ["stone"], 0);
    b.placePropNear("mu-prop-sect-banners", cx - 10, 15, 2, ["stone"], 0);
    b.placePropNear("mu-prop-sect-banners", cx + 10, 15, 2, ["stone"], 0);
    b.placePropNear("mu-nat-stone-lantern", cx - 3, 16, 2, ["stone"], 0);
    b.placePropNear("mu-nat-stone-lantern", cx + 2, 16, 2, ["stone"], 0);

    // Scenic West Overlook: Hexagonal Stone Chess Pavilion + Crimson Huashan Maple Trees
    b.paint({ x: 2, y: 8, w: 6, h: 6 }, "stone");
    b.roadLine(5, 13, terraceLeft, upperRoadY, 1, "stone");
    b.placePropNear("mu-w12-stone-chess-pavilion", 3, 8, 2, ["stone", "grass"], 0);
    b.placePropNear("mu-dojo-meditation-dais", 8, 5, 2, ["grass", "stone"], 0);
    b.placePropNear("mu-nat-bixi-stele", W - 10, 6, 2, ["grass", "stone"], 0);
    b.placePropNear("mu-nat-taihu-rock", cx + 5, 6, 2, ["grass", "stone"], 0);
    b.placePropNear("mu-w12-red-maple-tree", 2, 15, 2, ["grass"], 0);
    b.placePropNear("mu-w12-red-maple-tree", W - 7, 5, 2, ["grass"], 0);
    b.placePropNear("mu-w12-red-maple-tree", 3, H - 10, 2, ["grass"], 0);
    b.placePropNear("mu-w12-red-maple-tree", W - 7, H - 10, 2, ["grass"], 0);
    b.scatterTrees(["mu-nat-cliff-pine", "mu-nat-bamboo-grove", "mu-w12-red-maple-tree"], 22, 0);

  } else if (style === "jianghu_town") {
    // ── 강호 객잔 거리 · 나루터 저자 (Bustling Jianghu Crossroads & River Ferry Port) ──
    const riverX = W - 8;
    const dockX = riverX - 3;
    const dockY = cy + 5;
    const northRoadY = 11;
    const southRoadY = H - 8;

    // Jade River on Eastern Waterfront
    b.paint({ x: riverX, y: 0, w: 4, h: H }, "water");

    // Main Cardinal & Town Streets
    b.roadLine(cx, H - 1, cx, 0, 3, "dirt");
    b.roadLine(0, cy, riverX - 1, cy, 3, "dirt");
    b.roadLine(riverX + 4, cy, W - 1, cy, 3, "dirt");
    b.roadLine(3, northRoadY, riverX - 2, northRoadY, 3, "dirt");
    b.roadLine(3, southRoadY, riverX - 4, southRoadY, 3, "dirt");
    b.roadLine(3, northRoadY, 3, southRoadY, 2, "dirt");

    // Vermilion Arch Bridge carrying Central Avenue over the full 4-tile Jade River
    b.paint({ x: riverX, y: cy - 1, w: 4, h: 3 }, "water");
    b.placeLandmarkFixture("mu-prop-arch-bridge", riverX, cy - 1, "bridge", true);
    b.reserve({ x: riverX - 1, y: cy - 1, w: 6, h: 3 });

    // Southeast Straight Stone Quay & Widened Ferry Basin with Wooden River Ferry Dock
    b.roadLine(dockX - 1, cy + 3, dockX - 1, cy, 2, "dirt");
    b.paint({ x: dockX - 2, y: cy + 3, w: 3, h: 9 }, "stone");
    b.paint({ x: dockX + 1, y: cy + 3, w: 6, h: H - (cy + 5) }, "water");
    b.paint({ x: dockX, y: dockY + 2, w: 1, h: 2 }, "water");
    b.placeLandmarkFixture("mu-w12-river-ferry-dock", dockX, dockY, "prop", true);

    // North Grand Street: Cloud-Bridge Inn & Biaoju Compound (building-gen first, compact fallback)
    if (!b.placeBuildingChoice(["mu-bgen-cloud-bridge-inn"], 10, 1, northRoadY, "dirt")) {
      b.placeBuilding("mu-w12-escort-bureau", 4, 2, northRoadY, "dirt");
      b.placeBuilding("mu-w12-grand-inn-2f", 14, 1, northRoadY, "dirt");
    }
    if (!b.placeBuildingChoice(["mu-bgen-biaoju-carriage-compound"], cx + 3, 1, northRoadY, "dirt")) {
      b.placeBuilding("mu-w12-courtesan-pavilion", cx + 3, 2, northRoadY, "dirt");
      b.placeBuilding("mu-bld-silk-shop", riverX - 7, 4, northRoadY, "dirt");
    }

    // Central Merchant Row (facing Central Boulevard cy)
    b.placeBuilding("mu-bld-qianzhuang", 5, cy - 7, cy, "dirt");
    b.placeBuilding("mu-bld-weapon-shop", 12, cy - 7, cy, "dirt");
    b.placeBuilding("mu-bld-medicine-hall", riverX - 7, cy - 7, cy, "dirt");

    // South Back-Alley & Craft Row (facing southRoadY)
    b.placeBuilding("mu-w12-black-market-den", 5, cy + 3, southRoadY, "dirt");
    b.placeBuilding("mu-bld-sword-forge", 13, cy + 4, southRoadY, "dirt");
    if (W >= 54) {
      b.placeBuilding("mu-bld-teahouse", 20, cy + 4, southRoadY, "dirt");
    }
    b.placeBuilding("mu-w12-herb-drying-pavilion", cx + 3, cy + 3, southRoadY, "dirt");

    // Bustling Market Squares & Street Life Props
    b.paint({ x: 18, y: northRoadY + 2, w: Math.max(4, cx - 20), h: Math.max(3, cy - northRoadY - 4) }, "stone");
    b.paint({ x: cx + 3, y: northRoadY + 2, w: Math.max(6, riverX - cx - 11), h: Math.max(3, cy - northRoadY - 4) }, "stone");

    b.placePropNear("mu-w12-horse-tethering-post", 18, northRoadY + 2, 3, ["stone", "dirt", "grass"], 0);
    b.placePropNear("mu-w12-wine-jar-pyramid", 23, northRoadY + 2, 3, ["stone", "dirt", "grass"], 0);
    b.placePropNear("mu-prop-baozi-stall", 18, cy - 5, 3, ["stone", "dirt", "grass"], 0);
    b.placePropNear("mu-prop-escort-cart", 22, cy - 5, 4, ["stone", "dirt", "grass"], 0);
    b.placePropNear("mu-prop-escort-cart", 6, southRoadY + 2, 3, ["dirt", "grass", "stone"], 0);
    b.placePropNear("mu-w12-tea-stall-canopy", cx + 3, northRoadY + 2, 3, ["stone", "dirt", "grass"], 0);
    b.placePropNear("mu-w12-diviner-stall", cx + 8, northRoadY + 2, 3, ["stone", "dirt", "grass"], 0);
    b.placePropNear("mu-ogv2-inn-wine-jars-counter", cx + 3, cy - 4, 3, ["stone", "dirt", "grass"], 0);
    b.placePropNear("mu-prop-baozi-stall", cx + 7, cy - 4, 2, ["stone", "dirt", "grass"], 0);
    b.placePropNear("mu-prop-courtyard-well", cx - 6, southRoadY + 2, 3, ["grass", "dirt", "stone"], 0);
    b.placePropNear("mu-w12-wine-jar-pyramid", dockX - 2, dockY + 4, 3, ["stone", "grass", "dirt"], 0);
    b.placePropNear("mu-w12-tea-stall-canopy", cx + 3, southRoadY + 2, 2, ["grass", "dirt", "stone"], 0);
    b.placePropNear("mu-nat-stone-lantern", cx - 3, northRoadY - 3, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-nat-stone-lantern", cx + 2, northRoadY - 3, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-terrain-lotus-water", riverX + 4, cy + 4, 2, ["grass"], 0);

    // Riverbank Weeping Willows, Peach Blossoms & Bamboo Groves
    b.placePropNear("mu-w12-weeping-willow", riverX + 4, 2, 2, ["grass"], 0);
    b.placePropNear("mu-w12-weeping-willow", riverX + 4, cy - 7, 2, ["grass"], 0);
    b.placePropNear("mu-w12-weeping-willow", riverX - 5, 2, 2, ["grass"], 0);
    b.placePropNear("mu-w12-weeping-willow", dockX - 6, cy + 4, 2, ["grass"], 0);
    b.placePropNear("mu-w12-weeping-willow", cx + 9, southRoadY + 2, 2, ["grass"], 0);
    b.placePropNear("mu-nat-peach-tree", 11, southRoadY + 2, 2, ["grass"], 0);
    b.placePropNear("mu-nat-peach-tree", 16, southRoadY + 2, 2, ["grass"], 0);
    b.scatterTrees(["mu-w12-weeping-willow", "mu-nat-peach-tree", "mu-nat-bamboo-grove"], 18, 0);

  } else if (style === "demon_sanctum") {
    // ── 마교 혈마전 총단 (Unorthodox Blood Cult Fortress & Poison Gorge) ──
    const chasmY = H - 9; // 5-row bamboo suspension bridge spans chasmY .. chasmY + 4
    const useDemonBgen = H >= 40 && W >= 48 && Boolean(pal.kit("mu-bgen-demon-cult-terrace-altar"));
    const upperRoadY = useDemonBgen ? 16 : 13;
    const lowerRoadY = chasmY - 2;

    // Northern Crag Cliff Rim + Cascading Mountain Waterfall
    b.paint({ x: 0, y: 0, w: cx - 3, h: 3 }, "cliff");
    b.paint({ x: cx + 4, y: 0, w: W - (cx + 4), h: 3 }, "cliff");
    b.placeLandmarkFixture("mu-w12-cliff-waterfall-pool", W - 9, 0, "prop", true);

    // East-West Poison & Abyss Gorge across southern approach, spanned by Bamboo Suspension Bridge
    b.paint({ x: 0, y: chasmY + 1, w: cx - 6, h: 3 }, "cliff");
    b.paint({ x: cx + 7, y: chasmY + 1, w: W - (cx + 7), h: 3 }, "cliff");
    b.paint({ x: cx - 6, y: chasmY + 1, w: 13, h: 3 }, "water");

    // Fortress Bluestone Citadel Platform & Roads (with bypass around Demon Hall)
    b.paint({ x: 8, y: 8, w: W - 16, h: lowerRoadY - 7 }, "stone");
    b.roadLine(cx, H - 1, cx, chasmY + 4, 3, "stone");
    b.roadLine(cx, chasmY, cx, upperRoadY, 3, "stone");
    const demonBypassW = useDemonBgen ? 9 : 5;
    const demonBypassE = useDemonBgen ? 8 : 5;
    b.roadLine(cx - demonBypassW, upperRoadY, cx - demonBypassW, 3, 1, "stone");
    b.roadLine(cx + demonBypassE, upperRoadY, cx + demonBypassE, 3, 1, "stone");
    b.roadLine(cx - demonBypassW, 3, cx + demonBypassE, 3, 1, "stone");
    b.roadLine(cx, 2, cx, 0, 3, "stone");
    b.roadLine(0, cy, W - 1, cy, 3, "stone");
    b.roadLine(8, upperRoadY, W - 8, upperRoadY, 2, "stone");
    b.roadLine(8, lowerRoadY, W - 8, lowerRoadY, 2, "stone");
    b.roadLine(8, upperRoadY, 8, lowerRoadY, 2, "stone");
    b.roadLine(W - 8, upperRoadY, W - 8, lowerRoadY, 2, "stone");

    // Restore 3-row gorge water under bridge handrails before stamping Bamboo Suspension Bridge
    b.paint({ x: cx - 1, y: chasmY + 1, w: 3, h: 3 }, "water");
    b.placeLandmarkFixture("mu-w12-bamboo-bridge-v", cx - 1, chasmY, "bridge", true);
    b.reserve({ x: cx - 1, y: chasmY - 1, w: 3, h: 7 });

    // Upper Crag Halls: Demon Cult Terrace Altar (building-gen first)
    const placedDemonCompound = useDemonBgen
      ? b.placeBuildingChoice(["mu-bgen-demon-cult-terrace-altar"], cx - 8, 4, upperRoadY, "stone")
      : undefined;
    if (!placedDemonCompound) {
      b.placeBuilding("mu-bld-demon-hall", cx - 3, 4, upperRoadY, "stone");
      b.placeBuilding("mu-w12-alchemy-furnace-hall", 11, 4, upperRoadY, "stone");
      b.placeBuilding("mu-w12-black-market-den", W - 17, 4, upperRoadY, "stone");
    }

    // Lower Citadel Wings: Demon Blade Forge & Dark Armory (facing lowerRoadY)
    b.placeBuilding("mu-bld-sword-forge", 11, cy + 2, lowerRoadY, "stone");
    b.placeBuilding("mu-bld-weapon-shop", W - 16, cy + 2, lowerRoadY, "stone");

    // Central Blood Ritual Terrace (flanked by open walkways around cx)
    // Reserve side bypass corridors around the Blood Altar if placed near center, or flank cx cleanly:
    b.placePropNear("mu-w12-demon-blood-altar", cx + 3, upperRoadY + 2, 2, ["stone"], 0);
    b.placePropNear("mu-w12-poison-valley-cauldron", cx - 7, upperRoadY + 2, 2, ["stone"], 0);
    b.placePropNear("mu-w12-sword-graveyard", cx - 7, cy + 3, 2, ["stone"], 0);
    b.placePropNear("mu-ogv2-ancient-sword-stele", cx + 3, cy + 3, 2, ["stone"], 0);
    b.placePropNear("mu-ogv2-alchemy-pill-furnace", 12, upperRoadY + 2, 2, ["stone"], 0);
    b.placePropNear("mu-prop-bronze-ding", cx + 7, cy + 3, 2, ["stone"], 0);
    b.placePropNear("mu-prop-sect-banners", cx - 6, 8, 2, ["stone"], 0);
    b.placePropNear("mu-prop-sect-banners", cx + 4, 8, 2, ["stone"], 0);
    b.placePropNear("mu-w12-weapon-rack-outdoor", cx + 10, upperRoadY + 3, 2, ["stone"], 0);

    // Gorge Gate Guardian Steles, War Drums & Blood-Red Maple / Cliff Pine Framing
    b.placePropNear("mu-dojo-drum-rack", cx - 10, cy + 4, 2, ["stone"], 0);
    b.placePropNear("mu-nat-stone-lantern", cx - 3, upperRoadY + 3, 2, ["stone"], 0);
    b.placePropNear("mu-nat-stone-lantern", cx + 2, upperRoadY + 3, 2, ["stone"], 0);
    b.placePropNear("mu-nat-bixi-stele", cx - 4, chasmY + 5, 2, ["grass", "stone"], 0);
    b.placePropNear("mu-nat-bixi-stele", cx + 3, chasmY + 5, 2, ["grass", "stone"], 0);
    b.placePropNear("mu-nat-taihu-rock", cx - 8, chasmY - 2, 2, ["grass", "stone"], 0);
    b.placePropNear("mu-nat-taihu-rock", cx + 7, chasmY - 2, 2, ["grass", "stone"], 0);
    b.placePropNear("mu-nat-taihu-rock", 4, chasmY - 3, 2, ["grass"], 0);
    b.placePropNear("mu-nat-taihu-rock", W - 6, chasmY - 3, 2, ["grass"], 0);
    b.placePropNear("mu-w12-red-maple-tree", 3, 5, 2, ["grass"], 0);
    b.placePropNear("mu-w12-red-maple-tree", 3, cy + 3, 2, ["grass"], 0);
    b.placePropNear("mu-w12-red-maple-tree", W - 7, cy + 3, 2, ["grass"], 0);
    b.placePropNear("mu-w12-red-maple-tree", 5, chasmY + 4, 2, ["grass"], 0);
    b.placePropNear("mu-w12-red-maple-tree", W - 9, chasmY + 4, 2, ["grass"], 0);
    b.scatterTrees(["mu-nat-cliff-pine", "mu-w12-red-maple-tree"], 20, 0);

  } else if (style === "bamboo_hermitage") {
    // ── 죽림·도화 은거지 (Serene Bamboo & Peach-Blossom Hermitage) ──
    const streamX = 15;
    const southPathY = H - 8;

    // Northern Waterfall feeding Jade Stream + East-West Vermilion Arch Bridge
    b.paint({ x: 0, y: 0, w: streamX + 5, h: 3 }, "cliff");
    b.paint({ x: streamX, y: 3, w: 4, h: H - 3 }, "water");
    b.placeLandmarkFixture("mu-w12-cliff-waterfall-pool", streamX, 0, "prop", true);

    b.roadLine(cx, H - 1, cx, 0, 3, "dirt");
    b.roadLine(0, cy, streamX - 1, cy, 3, "dirt");
    b.roadLine(streamX + 4, cy, W - 1, cy, 3, "dirt");
    b.roadLine(5, southPathY, streamX - 2, southPathY, 2, "dirt");
    b.roadLine(streamX + 5, southPathY, W - 6, southPathY, 2, "dirt");
    b.roadLine(5, cy, 5, southPathY, 2, "dirt");

    b.paint({ x: streamX, y: cy - 1, w: 4, h: 3 }, "water");
    b.placeLandmarkFixture("mu-prop-arch-bridge", streamX, cy - 1, "bridge", true);
    b.reserve({ x: streamX - 1, y: cy - 1, w: 6, h: 3 });

    // Hermitage Pavilions & Bamboo Tea Cloister
    const swordPavKit = pal.kit("mu-ogv2-bld-pavilion-sword") ? "mu-ogv2-bld-pavilion-sword" : "mu-bld-pavilion-sword";
    b.placeBuildingChoice(["mu-bgen-bamboo-tea-cloister", "mu-bld-teahouse"], cx + 3, 2, cy, "dirt");
    b.placeBuilding(swordPavKit, 5, 5, cy, "dirt");
    b.placeBuilding("mu-w12-herb-drying-pavilion", W - 12, 4, cy, "dirt");
    b.placeBuilding("mu-bld-beggar-hut", 7, cy + 3, southPathY, "dirt");
    b.placeBuilding("mu-bld-medicine-hall", cx + 4, cy + 3, southPathY, "dirt");

    // Secluded Landmarks: Sword Graveyard, Stone Chess Pavilion, Lotus Pond, Meditation Dais
    b.placePropNear("mu-w12-stone-chess-pavilion", cx - 6, 6, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-w12-sword-graveyard", W - 12, cy + 3, 2, ["grass"], 0);
    b.placePropNear("mu-terrain-lotus-water", W - 11, southPathY + 2, 2, ["grass"], 0);
    b.placePropNear("mu-ogv2-ancient-sword-stele", cx + 9, 6, 2, ["grass"], 0);
    b.placePropNear("mu-nat-taihu-rock", cx - 5, 12, 2, ["grass"], 0);
    b.placePropNear("mu-dojo-meditation-dais", cx - 5, cy + 4, 2, ["grass"], 0);
    b.placePropNear("mu-w12-tea-stall-canopy", 7, cy - 5, 2, ["grass", "dirt"], 0);
    b.placePropNear("mu-w12-weeping-willow", streamX - 5, 11, 2, ["grass"], 0);
    b.placePropNear("mu-w12-weeping-willow", streamX + 5, H - 7, 2, ["grass"], 0);
    b.placePropNear("mu-w12-red-maple-tree", W - 6, 12, 2, ["grass"], 0);
    b.scatterTrees(["mu-nat-bamboo-grove", "mu-nat-peach-tree", "mu-w12-weeping-willow"], 20, 1);

  } else if (style === "martial_dojo") {
    // ── 무관·비무대 (Walled Martial Dojo & Leitai Tournament Arena) ──
    const useDojoBgen = W >= 44 && Boolean(pal.kit("mu-bgen-martial-arena-portico"));
    const upperRoadY = useDojoBgen ? 14 : 13;
    const lowerRoadY = H - 9;

    b.paint({ x: 8, y: useDojoBgen ? 2 : 6, w: W - 16, h: useDojoBgen ? H - 8 : H - 12 }, "stone");
    b.roadLine(cx, H - 1, cx, upperRoadY, 3, "stone");
    const dojoBypassW = useDojoBgen ? 7 : 5;
    const dojoBypassE = useDojoBgen ? 6 : 4;
    b.roadLine(cx - dojoBypassW, upperRoadY, cx - dojoBypassW, 2, 1, "stone");
    b.roadLine(cx + dojoBypassE, upperRoadY, cx + dojoBypassE, 2, 1, "stone");
    b.roadLine(cx - dojoBypassW, 2, cx + dojoBypassE, 2, 1, "stone");
    b.roadLine(cx, 1, cx, 0, 3, "stone");
    b.roadLine(0, cy, W - 1, cy, 3, "stone");
    b.roadLine(9, upperRoadY, W - 9, upperRoadY, 2, "stone");
    b.roadLine(9, lowerRoadY, W - 9, lowerRoadY, 2, "stone");

    // Southern Courtyard Wall with open central gate
    for (let wx = 8; wx <= W - 11; wx += 3) {
      if (wx + 3 <= cx - 2 || wx >= cx + 3) {
        b.placeLandmarkFixture("mu-wall-courtyard-h", wx, H - 6, "wall", true);
      }
    }

    // Grand Martial Halls & Escort Compound
    const placedDojoHero = useDojoBgen
      ? b.placeBuildingChoice(["mu-bgen-martial-arena-portico"], cx - 6, 3, upperRoadY, "stone")
      : undefined;
    if (!placedDojoHero) {
      b.placeBuilding("mu-bld-martial-dojo", cx - 3, 4, upperRoadY, "stone");
      b.placeBuilding("mu-ogv2-bld-biaoju-gate", 10, 5, upperRoadY, "stone");
      b.placeBuilding("mu-bld-sword-forge", W - 16, 5, upperRoadY, "stone");
    } else {
      b.placeBuildingChoice(["mu-bgen-sword-forge-arcade", "mu-bld-sword-forge"], W - 16, 4, upperRoadY, "stone");
    }
    b.placeBuilding("mu-bld-weapon-shop", 10, cy + 2, lowerRoadY, "stone");
    b.placeBuilding("mu-bld-medicine-hall", W - 15, cy + 2, lowerRoadY, "stone");

    // Tournament Arena + Comprehensive Martial Training Yard
    b.placePropNear("mu-w12-spectator-stand-n", cx + 3, cy - 5, 2, ["stone"], 0);
    b.placePropNear("mu-prop-leitai-stage", cx + 4, cy + 2, 2, ["stone"], 0);
    b.placePropNear("mu-w12-plum-blossom-poles", 17, cy - 5, 2, ["stone"], 0);
    b.placePropNear("mu-w12-wooden-dummy-pair", 11, cy - 4, 2, ["stone"], 0);
    b.placePropNear("mu-ogv2-wooden-dummy-trio", 17, cy + 3, 2, ["stone"], 0);
    b.placePropNear("mu-w12-weapon-rack-outdoor", W - 16, cy - 4, 2, ["stone"], 0);
    b.placePropNear("mu-dojo-sandbag-frame", cx - 6, cy + 2, 2, ["stone"], 0);
    b.placePropNear("mu-dojo-archery-targets", cx - 10, cy + 5, 2, ["stone"], 0);
    b.placePropNear("mu-dojo-drum-rack", cx - 5, cy - 4, 2, ["stone"], 0);
    b.placePropNear("mu-dojo-stone-locks", cx + 9, cy + 3, 2, ["stone"], 0);
    b.placePropNear("mu-w12-horse-tethering-post", 10, H - 4, 2, ["grass", "stone"], 0);
    b.scatterTrees(["mu-nat-cliff-pine", "mu-nat-bamboo-grove", "mu-w12-red-maple-tree"], 12, 1);

  } else {
    // ── scholar_quarter: 강남 사합원 상점가 (Jiangnan Canal & Courtesan/Scholar Quarter) ──
    const canalX = 18;
    const northSt = 12;
    const southSt = H - 8;

    b.paint({ x: canalX, y: 0, w: 4, h: H }, "water");

    b.roadLine(cx, H - 1, cx, 0, 3, "stone");
    b.roadLine(0, cy, canalX - 1, cy, 3, "stone");
    b.roadLine(canalX + 4, cy, W - 1, cy, 3, "stone");
    b.roadLine(4, northSt, canalX - 2, northSt, 2, "stone");
    b.roadLine(canalX + 5, northSt, W - 5, northSt, 2, "stone");
    b.roadLine(4, southSt, canalX - 3, southSt, 2, "stone");
    b.roadLine(canalX + 6, southSt, W - 5, southSt, 2, "stone");
    b.roadLine(4, northSt, 4, southSt, 2, "stone");
    b.roadLine(W - 5, northSt, W - 5, southSt, 2, "stone");

    b.paint({ x: canalX, y: cy - 1, w: 4, h: 3 }, "water");
    b.placeLandmarkFixture("mu-prop-arch-bridge", canalX, cy - 1, "bridge", true);
    b.reserve({ x: canalX - 1, y: cy - 1, w: 6, h: 3 });

    // Canal Ferry Landing in the South Basin
    const sDockX = canalX - 2;
    const sDockY = southSt - 1;
    b.paint({ x: sDockX - 2, y: southSt - 2, w: 3, h: 6 }, "stone");
    b.paint({ x: sDockX + 1, y: southSt - 2, w: 6, h: 6 }, "water");
    b.paint({ x: sDockX, y: sDockY + 2, w: 1, h: 2 }, "water");
    b.placeLandmarkFixture("mu-w12-river-ferry-dock", sDockX, sDockY, "prop", true);

    // Jiangnan White-Wall Residences, Bamboo Tea Cloister & Silk Shop
    b.placeBuilding("mu-bld-scholar-home", 5, 4, northSt, "stone");
    b.placeBuilding("mu-bld-silk-shop", 12, 4, northSt, "stone");
    if (!b.placeBuildingChoice(["mu-bgen-bamboo-tea-cloister"], cx + 3, 1, northSt, "stone")) {
      b.placeBuilding("mu-w12-courtesan-pavilion", cx + 3, 3, northSt, "stone");
      b.placeBuilding("mu-bld-qianzhuang", W - 11, 4, northSt, "stone");
    }

    b.placeBuilding("mu-bld-river-tavern", 6, cy + 3, southSt, "stone");
    b.placeBuilding("mu-bld-teahouse", cx + 3, cy + 3, southSt, "stone");
    b.placeBuilding("mu-bld-scholar-home", W - 12, cy + 3, southSt, "stone");

    // Canal Willows, Chess Pavilion, Tea Canopy & Taihu Rocks
    b.placePropNear("mu-w12-stone-chess-pavilion", cx - 4, northSt + 2, 2, ["grass", "stone"], 0);
    b.placePropNear("mu-w12-tea-stall-canopy", cx + 3, northSt + 2, 2, ["grass", "stone"], 0);
    b.placePropNear("mu-w12-diviner-stall", cx + 9, northSt + 2, 2, ["grass", "stone"], 0);
    b.placePropNear("mu-nat-taihu-rock", 7, northSt + 2, 2, ["grass", "stone"], 0);
    b.placePropNear("mu-prop-courtyard-well", cx + 10, cy + 4, 2, ["grass", "stone"], 0);
    b.placePropNear("mu-w12-weeping-willow", canalX - 5, 14, 2, ["grass"], 0);
    b.placePropNear("mu-w12-weeping-willow", canalX + 5, H - 6, 2, ["grass"], 0);
    b.scatterTrees(["mu-w12-weeping-willow", "mu-nat-peach-tree", "mu-nat-bamboo-grove"], 14, 1);
  }

  const start: MurimCell = { x: cx, y: H - 2 };
  return { lower: b.lower, upper: b.upper, buildings: b.buildings, start, props: b.props, notes: b.notes, placements: b.tracker.placements };
}
