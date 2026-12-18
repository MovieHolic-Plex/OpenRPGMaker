// 마법 학교 · 호그스미드 (wizarding_world v3) 결정론 야외 작곡기 —
// Carbon Medium 4x4(64px) 저대비 토로이달 심리스 바닥 + 47-모양 256-마스크 블롭 오토타일 + 6대 야외 스타일.
import {
  createDeferredPlacementRecorder,
  type DeferredPlacementRecorder,
  type RecordedStampCell,
} from "./composerPlacements";
import type { AutotileGroup, StructureKitDef, StructurePlacement, TilesetDef } from "./types";

export const WIZARDING_OUTDOOR_STYLES = [
  "castle_courtyard",
  "hogsmeade_village",
  "quidditch_pitch",
  "black_lake",
  "forbidden_forest",
  "greenhouse_grounds",
] as const;
export type WizardingOutdoorStyle = (typeof WIZARDING_OUTDOOR_STYLES)[number];

export const WIZARDING_STYLE_KO: Readonly<Record<WizardingOutdoorStyle, string>> = {
  castle_courtyard: "호그와트 고딕 성채 중정",
  hogsmeade_village: "호그스미드 눈 덮인 마법 상점가",
  quidditch_pitch: "호그와트 퀴디치 경기장",
  black_lake: "검은 호수 선착장·보트하우스",
  forbidden_forest: "금지된 숲 가장자리·파수꾼 오두막",
  greenhouse_grounds: "약초학 유리온실 단지·정원",
};

export const WIZARDING_MIN_SIZE: Readonly<Record<WizardingOutdoorStyle, { readonly w: number; readonly h: number }>> = {
  castle_courtyard: { w: 46, h: 38 },
  hogsmeade_village: { w: 48, h: 40 },
  quidditch_pitch: { w: 48, h: 36 },
  black_lake: { w: 46, h: 36 },
  forbidden_forest: { w: 44, h: 36 },
  greenhouse_grounds: { w: 44, h: 36 },
};

export const WIZARDING_DEFAULT_SIZE: Readonly<Record<WizardingOutdoorStyle, { readonly w: number; readonly h: number }>> = {
  castle_courtyard: { w: 54, h: 44 },
  hogsmeade_village: { w: 56, h: 42 },
  quidditch_pitch: { w: 54, h: 42 },
  black_lake: { w: 52, h: 42 },
  forbidden_forest: { w: 52, h: 42 },
  greenhouse_grounds: { w: 50, h: 40 },
};

export interface WizardingCell { readonly x: number; readonly y: number }
export interface WizardingRect { readonly x: number; readonly y: number; readonly w: number; readonly h: number }
export interface WizardingPlacedBuilding {
  readonly kit: string;
  readonly name: string;
  readonly rect: WizardingRect;
  readonly doors: readonly WizardingCell[];
  readonly access: readonly WizardingCell[];
}
export interface WizardingSpec {
  readonly width: number;
  readonly height: number;
  readonly style: WizardingOutdoorStyle;
  readonly seed?: number;
}
export interface WizardingResult {
  readonly lower: number[];
  readonly upper: number[];
  readonly buildings: WizardingPlacedBuilding[];
  readonly start: WizardingCell;
  readonly props: { readonly kit: string; readonly x: number; readonly y: number }[];
  readonly placements?: StructurePlacement[];
}

export interface WizardingAutotilePalette {
  readonly variantMap: Readonly<Record<string, number>>;
  readonly bodies16?: readonly number[];
}

export interface WizardingPalette {
  readonly ground: Readonly<Record<string, number>>;
  readonly base4x4?: Readonly<Record<string, readonly number[]>>;
  readonly autotiles?: Readonly<Record<string, WizardingAutotilePalette>>;
  readonly kit: (id: string) => StructureKitDef | undefined;
}

export function wizardingPaletteFromTileset(
  ts: Pick<TilesetDef, "tileGroups" | "structureKits"> & { readonly autotileGroups?: readonly AutotileGroup[] },
): WizardingPalette {
  const ground: Record<string, number> = {};
  const base4x4: Record<string, readonly number[]> = {};
  for (const g of ts.tileGroups ?? []) {
    if ((g.role === "terrain" || g.role === "water") && g.tileIds.length >= 1) {
      if (g.id.startsWith("wz:wz-v2-ter-")) {
        ground[g.id.slice(3)] = g.tileIds[0]!;
      } else if (g.id.startsWith("wz:wz-v3-ter-") && g.tileIds.length === 16) {
        base4x4[g.id.slice(3)] = g.tileIds;
        ground[`${g.id.slice(3)}-a`] = g.tileIds[0]!;
      }
    }
  }
  const autotiles: Record<string, WizardingAutotilePalette> = {};
  for (const ag of ts.autotileGroups ?? []) {
    if (ag.id.startsWith("wz-v3-at-")) {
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

function hashCell(x: number, y: number, seed: number): number {
  let h = (Math.imul(x + 11, 374761393) ^ Math.imul(y + 17, 668265263) ^ Math.imul(seed + 1, 2147483647)) >>> 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177) >>> 0;
  return (h ^ (h >>> 16)) >>> 0;
}

type GroundMat = "grass" | "snowfield" | "stone" | "snow" | "dirt" | "turf" | "water";
type Use = GroundMat | "building" | "prop" | "wall" | "bridge";

function canonMask8(m: number): number {
  const n = m & 1, e = m & 2, s = m & 4, w = m & 8;
  let out = m & 15;
  if (n && e) out |= m & 16;
  if (s && e) out |= m & 32;
  if (s && w) out |= m & 64;
  if (n && w) out |= m & 128;
  return out;
}

const AT_ID_OF: Readonly<Record<Exclude<GroundMat, "grass" | "snowfield">, string>> = {
  water: "wz-v3-at-black-lake",
  stone: "wz-v3-at-flagstone-road",
  snow: "wz-v3-at-snow-cobble",
  dirt: "wz-v3-at-forest-dirt",
  turf: "wz-v3-at-quidditch-turf",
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
  readonly recorder: DeferredPlacementRecorder;
  readonly buildings: WizardingPlacedBuilding[] = [];
  readonly props: { kit: string; x: number; y: number }[] = [];

  constructor(
    w: number,
    h: number,
    readonly pal: WizardingPalette,
    readonly rng: () => number,
    readonly seed: number,
    readonly baseMat: "grass" | "snowfield" = "grass",
  ) {
    this.W = w;
    this.H = h;
    this.lower = new Array<number>(w * h).fill(0);
    this.upper = new Array<number>(w * h).fill(-1);
    this.groundMat = new Array<GroundMat>(w * h).fill(baseMat);
    this.fixedLower = new Array<boolean>(w * h).fill(false);
    this.use = new Array<Use>(w * h).fill(baseMat);
    this.reserved = new Array<boolean>(w * h).fill(false);
    this.recorder = createDeferredPlacementRecorder(w, h);
  }

  inBounds(x: number, y: number): boolean {
    return x >= 0 && y >= 0 && x < this.W && y < this.H;
  }

  private fallbackTile(mat: GroundMat, x: number, y: number): number {
    const sfx = (["a", "b", "c", "d"] as const)[hashCell(x, y, this.seed) % 4]!;
    const v2Prefix =
      mat === "stone" ? "wz-v2-ter-castle-courtyard"
      : mat === "snow" || mat === "snowfield" ? "wz-v2-ter-snow-cobble"
      : mat === "turf" ? "wz-v2-ter-quidditch-turf"
      : mat === "water" ? "wz-v2-ter-black-lake"
      : "wz-v2-ter-highland-grass";
    return (
      this.pal.ground[`${v2Prefix}-${sfx}`]
      ?? this.pal.ground[`${v2Prefix}-a`]
      ?? this.pal.ground["wz-v2-ter-highland-grass-a"]
      ?? 1
    );
  }

  private baseGroundTile(mat: "grass" | "snowfield", x: number, y: number): number {
    const key = mat === "snowfield" ? "wz-v3-ter-snowfield" : "wz-v3-ter-highland-grass";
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

  paint(r: WizardingRect, kind: GroundMat): void {
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        this.paintCell(x, y, kind);
      }
    }
  }

  paintRounded(r: WizardingRect, kind: GroundMat, cornerCut = 2): void {
    for (let dy = 0; dy < r.h; dy++) {
      const distY = Math.min(dy, r.h - 1 - dy);
      for (let dx = 0; dx < r.w; dx++) {
        const distX = Math.min(dx, r.w - 1 - dx);
        if (distX + distY < cornerCut) continue;
        this.paintCell(r.x + dx, r.y + dy, kind);
      }
    }
  }

  reserve(r: WizardingRect): void {
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        if (this.inBounds(x, y)) this.reserved[y * this.W + x] = true;
      }
    }
  }

  roadLine(x0: number, y0: number, x1: number, y1: number, width: number, mat: GroundMat = "stone"): void {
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

  canPlace(r: WizardingRect, margin: number, allow: readonly Use[]): boolean {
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

  placeBuilding(
    kitId: string,
    x: number,
    y: number,
    roadY?: number,
    roadMat: GroundMat = "stone",
  ): WizardingPlacedBuilding | undefined {
    const kit = this.pal.kit(kitId);
    if (!kit) return undefined;
    const r: WizardingRect = { x, y, w: kit.width, h: kit.height };
    if (!this.canPlace(r, 1, ["grass", "snowfield", "stone", "snow", "dirt", "turf"])) return undefined;
    const ent = (kit.parts ?? []).find((p) => p.kind === "entrance");
    const dxs = ent
      ? Array.from({ length: ent.w ?? 1 }, (_, k) => ent.dx + k)
      : [Math.floor(kit.width / 2)];
    const doorDy = ent?.dy ?? kit.height - 1;
    const doors = dxs.map((dx) => ({ x: x + dx, y: y + doorDy }));
    const access = dxs.map((dx) => ({ x: x + dx, y: y + doorDy + 1 }));
    const outerAccess = dxs.map((dx) => ({ x: x + dx, y: y + kit.height }));
    for (const a of outerAccess) {
      if (!this.inBounds(a.x, a.y + 1)) return undefined;
    }
    this.stampRaw(kitId, x, y, "building");
    for (let i = 0; i < outerAccess.length; i++) {
      const a = outerAccess[i]!;
      const innerA = access[i]!;
      this.paintCell(a.x, a.y, roadMat);
      this.paintCell(a.x, a.y + 1, roadMat);
      this.reserve({ x: a.x, y: innerA.y, w: 1, h: a.y - innerA.y + 2 });
      if (roadY !== undefined) {
        const yMin = Math.min(a.y, roadY), yMax = Math.max(a.y, roadY);
        this.paint({ x: a.x, y: yMin, w: 2, h: yMax - yMin + 1 }, roadMat);
        this.reserve({ x: a.x, y: yMin, w: 2, h: yMax - yMin + 1 });
      }
    }
    const placed: WizardingPlacedBuilding = { kit: kit.id, name: kit.name ?? kit.id, rect: r, doors, access };
    this.buildings.push(placed);
    return placed;
  }

  placeBuildingChoice(
    kitIds: readonly string[],
    x: number,
    y: number,
    roadY?: number,
    roadMat: GroundMat = "stone",
  ): WizardingPlacedBuilding | undefined {
    for (const id of kitIds) {
      for (const [sx, sy] of [[0, 0], [0, -1], [-1, 0], [1, 0], [-2, -1]] as const) {
        const p = this.placeBuilding(id, x + sx, y + sy, roadY, roadMat);
        if (p) return p;
      }
    }
    return undefined;
  }

  placeProp(
    kitId: string,
    x: number,
    y: number,
    allow: readonly Use[] = ["grass", "snowfield", "stone", "snow", "dirt", "turf"],
    margin = 1,
  ): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    if (!this.canPlace({ x, y, w: kit.width, h: kit.height }, margin, allow)) return false;
    this.stampRaw(kitId, x, y, "prop");
    this.props.push({ kit: kit.id, x, y });
    return true;
  }

  scatterTrees(treeIds: readonly string[], count: number): void {
    for (let i = 0; i < count * 10 && count > 0; i++) {
      const id = treeIds[Math.floor(this.rng() * treeIds.length)]!;
      const kit = this.pal.kit(id);
      if (!kit) continue;
      const x = 1 + Math.floor(this.rng() * (this.W - kit.width - 2));
      const y = 1 + Math.floor(this.rng() * (this.H - kit.height - 2));
      if (this.placeProp(id, x, y, ["grass", "snowfield"], 1)) count--;
    }
  }

  computeGroundLower(): number[] {
    const out = new Array<number>(this.W * this.H);
    for (let y = 0; y < this.H; y++) {
      for (let x = 0; x < this.W; x++) {
        const idx = y * this.W + x;
        const mat = this.groundMat[idx]!;
        if (mat === "grass" || mat === "snowfield") {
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

export function composeWizardingWorld(spec: WizardingSpec, pal: WizardingPalette): WizardingResult {
  const { width: W, height: H, style } = spec;
  const seed = spec.seed ?? 1;
  const rng = mulberry(seed * 7919 + 313);
  const baseMat: "grass" | "snowfield" = style === "hogsmeade_village" ? "snowfield" : "grass";
  const b = new Board(W, H, pal, rng, seed, baseMat);
  const cx = Math.floor(W / 2);
  const cy = Math.floor(H / 2);

  const mainMat: GroundMat =
    style === "hogsmeade_village" ? "snow"
    : style === "forbidden_forest" ? "dirt"
    : "stone";
  const northStop = style === "castle_courtyard" ? 15 : 0;
  b.roadLine(cx, H - 1, cx, northStop, 3, mainMat);
  b.roadLine(0, cy, W - 1, cy, 3, mainMat);

  if (style === "castle_courtyard") {
    // Grand Hogwarts Gothic Courtyard with rounded limestone terrace, Great Hall, Owlery Skybridge & Herbology Cloister
    b.paintRounded({ x: 9, y: 8, w: W - 18, h: H - 17 }, "stone", 3);
    const placedHall = b.placeBuildingChoice(["wz-bgen-astronomy-great-hall"], cx - 8, 2, 15, "stone");
    if (!placedHall) {
      b.placeBuilding("wz-bgen-diagon-spellbook-arcade", cx - 4, 2, 13, "stone");
      b.placeBuilding("wz-ogv2-bld-owl-post-tower", 10, 4, 15, "stone");
      b.placeBuilding("wz-bgen-herbology-glass-cloister", W - 15, 4, 15, "stone");
    }
    b.placeBuildingChoice(["wz-bgen-owlery-dorm-skybridge", "wz-v2-bld-greenhouse"], 8, cy + 2, cy, "stone");
    b.placeBuilding("wz-ogv2-bld-owl-post-tower", W - 15, cy + 3, cy, "stone");
    const gateY = H - 8;
    b.stampRaw("wz-v2-gate-boar-arch", cx - 3, gateY, "wall");
    b.reserve({ x: cx - 1, y: gateY, w: 2, h: 6 });
    // Continuous south & side cloister framing around the Gothic courtyard terrace
    for (let x = 10; x + 4 <= cx - 3; x += 4) {
      b.placeProp("wz-v2-wall-cloister-h", x, gateY + 1, ["grass", "stone"], 0);
    }
    for (let x = cx + 3; x + 4 <= W - 10; x += 4) {
      b.placeProp("wz-v2-wall-cloister-h", x, gateY + 1, ["grass", "stone"], 0);
    }
    b.placeProp("wz-v2-wall-cloister-v", 8, 14, ["grass", "stone"], 0);
    b.placeProp("wz-v2-wall-cloister-v", W - 10, 14, ["grass", "stone"], 0);
    b.placeProp("wz-v4-nat-courtyard-hedge", cx - 8, 12, ["stone"], 0);
    b.placeProp("wz-v4-nat-courtyard-hedge", cx + 5, 12, ["stone"], 0);
    b.placeProp(pal.kit("wz-ogv2-ancient-rune-fountain-basin") ? "wz-ogv2-ancient-rune-fountain-basin" : "wz-v2-prop-courtyard-fountain", cx + 3, 15, ["stone"], 1);
    b.placeProp("wz-ogv2-courtyard-griffin-sundial", cx - 6, cy + 4, ["stone", "grass"], 1);
    b.placeProp("wz-v2-prop-magic-streetlamp", cx - 5, 15, ["stone"], 0);
    b.placeProp("wz-v2-prop-magic-streetlamp", cx + 4, cy + 3, ["stone"], 0);
    b.scatterTrees(["wz-v2-nat-forbidden-pine", "wz-v4-nat-highland-oak", "wz-v2-nat-whomping-willow"], 12);
  } else if (style === "hogsmeade_village") {
    // Snow-Blanketed Hogsmeade Wizard Shopping High Street (snowfield base + 47-blob snowbank cobble lanes + winter snow pines!)
    const northSt = 11;
    const southSt = H - 8;
    const midY = Math.max(northSt + 2, cy - 7);
    b.roadLine(4, northSt, W - 5, northSt, 3, "snow");
    b.roadLine(4, southSt, W - 5, southSt, 3, "snow");
    b.paintRounded({ x: cx - 5, y: cy - 3, w: 11, h: 7 }, "snow", 2);
    b.placeBuilding("wz-v2-bld-three-broomsticks", 5, 2, northSt, "snow");
    b.placeBuilding("wz-v2-bld-honeydukes", 14, 3, northSt, "snow");
    b.placeBuilding("wz-ogv2-bld-wand-shop", cx + 3, 2, northSt, "snow");
    b.placeBuilding("wz-ogv2-bld-apothecary-magic", W - 11, 2, northSt, "snow");
    b.placeBuilding("wz-v2-bld-tome-scroll-shop", 7, midY, cy, "snow");
    b.placeBuilding("wz-v2-bld-joke-shop", W - 13, midY, cy, "snow");
    b.placeBuilding("wz-ogv2-bld-owl-post-tower", 9, cy + 2, southSt, "snow");
    b.placeBuilding("wz-v2-bld-hagrid-hut", W - 14, cy + 3, southSt, "snow");
    b.placeProp("wz-veh-magic-coach-a", cx + 4, cy + 4, ["snowfield", "snow"], 1);
    b.placeProp("wz-v2-prop-magic-streetlamp", cx - 4, northSt + 2, ["snowfield", "snow"], 0);
    b.placeProp("wz-v2-prop-magic-streetlamp", cx + 3, southSt - 4, ["snowfield", "snow"], 0);
    const winterTrees = pal.kit("wz-v4-nat-snow-pine")
      ? ["wz-v4-nat-snow-pine", "wz-v4-nat-snow-pine-small"]
      : ["wz-v2-nat-forbidden-pine"];
    b.scatterTrees(winterTrees, 15);
  } else if (style === "quidditch_pitch") {
    // Unbroken Rounded-Oval Outdoor Quidditch Pitch framed by stone perimeter track, 4 house towers & triple goal hoops
    const pitchW = W - 20;
    const pitchH = H - 16;
    b.roadLine(cx, H - 1, cx, 0, 2, "stone");
    b.roadLine(0, cy, W - 1, cy, 2, "stone");
    b.paintRounded({ x: 9, y: 7, w: pitchW + 2, h: pitchH + 2 }, "stone", 4);
    b.paintRounded({ x: 10, y: 8, w: pitchW, h: pitchH }, "turf", 4);
    b.placeBuilding("wz-ogv2-bld-owl-post-tower", 3, 3, cy, "stone");
    b.placeBuilding("wz-v2-bld-hagrid-hut", W - 8, 4, cy, "stone");
    b.placeProp("wz-v2-qd-tower-crimson", 11, 4, ["grass", "stone", "turf"], 0);
    b.placeProp("wz-v2-qd-tower-emerald", W - 14, 4, ["grass", "stone", "turf"], 0);
    b.placeProp("wz-v2-qd-tower-cobalt", 11, cy + 3, ["grass", "stone", "turf"], 0);
    b.placeProp("wz-v2-qd-tower-amber", W - 14, cy + 3, ["grass", "stone", "turf"], 0);
    b.placeProp("wz-v2-qd-goal-hoops", 16, cy - 5, ["turf", "stone"], 1);
    b.placeProp("wz-v2-qd-goal-hoops", W - 21, cy - 5, ["turf", "stone"], 1);
    b.placeProp("wz-v2-qd-trunk-rack", cx + 3, H - 7, ["grass", "stone"], 0);
    b.scatterTrees(["wz-v2-nat-forbidden-pine", "wz-v4-nat-highland-oak"], 9);
  } else if (style === "black_lake") {
    // Organic curving Scottish Loch with coves, narrowing cleanly to 4 cells under the Viaduct Bridge!
    const lakeX = Math.max(13, Math.floor(W * 0.30));
    for (let y = 0; y < H; y++) {
      if (y >= cy - 2 && y <= cy + 2) {
        // Strait for the 4x3 viaduct stone bridge
        b.paint({ x: lakeX, y, w: 4, h: 1 }, "water");
      } else {
        const distFromStrait = y < cy - 2 ? (cy - 2 - y) : (y - (cy + 2));
        const widen = Math.min(3, Math.floor(distFromStrait / 3));
        const drift = Math.round(Math.sin((y + seed) * 0.35));
        const xLeft = Math.max(10, lakeX - widen + Math.min(0, drift));
        const xRight = Math.min(cx - 2, lakeX + 4 + widen + Math.max(0, drift));
        b.paint({ x: xLeft, y, w: Math.max(5, xRight - xLeft), h: 1 }, "water");
      }
    }
    b.stampRaw("wz-v2-prop-viaduct-bridge", lakeX, cy - 1, "bridge");
    b.reserve({ x: lakeX - 1, y: cy - 1, w: 6, h: 3 });
    b.paintRounded({ x: cx - 1, y: 8, w: W - cx - 4, h: 10 }, "stone", 3);
    b.placeBuildingChoice(["wz-bgen-potions-boathouse-terrace", "wz-v2-bld-boathouse"], cx + 2, 3, 14, "stone");
    b.placeBuilding("wz-ogv2-bld-owl-post-tower", W - 12, 4, 15, "stone");
    b.placeBuildingChoice(["wz-bgen-diagon-spellbook-arcade", "wz-bgen-astronomy-great-hall"], cx + 2, cy + 2, cy, "stone");
    b.placeBuilding("wz-v2-bld-hagrid-hut", 3, 5, cy, "stone");
    b.placeProp("wz-v2-prop-magic-boat", lakeX, 7, ["water"], 0);
    b.placeProp("wz-v2-prop-magic-boat", lakeX + 1, cy + 6, ["water"], 0);
    b.placeProp("wz-v4-nat-lake-reeds-rock", lakeX - 3, 9, ["grass"], 0);
    b.placeProp("wz-v4-nat-lake-reeds-rock", lakeX + 5, cy + 5, ["grass"], 0);
    b.placeProp("wz-v2-nat-whomping-willow", 3, cy + 4, ["grass"], 1);
    b.scatterTrees(["wz-v2-nat-forbidden-pine", "wz-v4-nat-highland-oak"], 12);
  } else if (style === "forbidden_forest") {
    // Forbidden Forest Edge: Mossy woodland dirt paths (47-blob), Gamekeeper's Hut, Pumpkin Patch & Coaches
    const clearY = 12;
    b.roadLine(6, clearY, W - 7, clearY, 3, "dirt");
    b.paintRounded({ x: cx - 4, y: cy - 3, w: 9, h: 7 }, "dirt", 2);
    b.placeBuilding("wz-v2-bld-hagrid-hut", 9, 5, clearY, "dirt");
    b.placeBuilding("wz-v2-bld-greenhouse", cx + 3, 4, clearY, "dirt");
    b.placeBuilding("wz-ogv2-bld-owl-post-tower", W - 12, 3, clearY, "dirt");
    b.placeBuilding("wz-v2-bld-three-broomsticks", 9, cy + 3, cy, "dirt");
    const gateY = H - 8;
    b.stampRaw("wz-v2-gate-boar-arch", cx - 3, gateY, "wall");
    b.reserve({ x: cx - 1, y: gateY, w: 2, h: 6 });
    b.placeProp("wz-v2-nat-pumpkin-patch", 15, 7, ["grass", "dirt"], 0);
    b.placeProp("wz-v2-nat-pumpkin-patch", 15, 10, ["grass", "dirt"], 0);
    b.placeProp("wz-v4-nat-lake-reeds-rock", 6, 8, ["grass", "dirt"], 0);
    b.placeProp("wz-veh-magic-coach-a", cx + 4, cy + 4, ["grass", "dirt"], 1);
    b.placeProp("wz-veh-magic-coach-a", cx + 11, cy + 4, ["grass", "dirt"], 1);
    b.placeProp("wz-v2-nat-whomping-willow", W - 14, cy + 3, ["grass"], 1);
    b.scatterTrees(["wz-v2-nat-forbidden-pine", "wz-v4-nat-highland-oak", "wz-v2-nat-whomping-willow"], 22);
  } else {
    // greenhouse_grounds: Herbology Conservatory Complex with stone walks, topiary hedges & recessed loam garden beds
    b.paintRounded({ x: 8, y: 8, w: W - 16, h: H - 16 }, "stone", 3);
    b.paintRounded({ x: cx + 2, y: cy + 2, w: 10, h: 7 }, "dirt", 2);
    b.placeBuildingChoice(["wz-bgen-herbology-glass-cloister", "wz-v2-bld-greenhouse"], 8, 2, 13, "stone");
    b.placeBuilding("wz-v2-bld-greenhouse", cx + 3, 4, 13, "stone");
    b.placeBuilding("wz-ogv2-bld-apothecary-magic", W - 14, 4, 14, "stone");
    b.placeBuildingChoice(["wz-bgen-diagon-spellbook-arcade", "wz-ogv2-bld-owl-post-tower"], 9, cy + 2, cy, "stone");
    b.placeBuilding("wz-v2-bld-tome-scroll-shop", W - 15, cy + 3, cy, "stone");
    b.placeProp("wz-v4-nat-courtyard-hedge", 10, 12, ["stone"], 0);
    b.placeProp("wz-v4-nat-courtyard-hedge", cx + 3, 12, ["stone"], 0);
    b.placeProp("wz-v2-prop-courtyard-fountain", cx - 5, 13, ["stone"], 1);
    b.placeProp("wz-v2-nat-pumpkin-patch", cx + 4, cy + 3, ["stone", "dirt", "grass"], 1);
    b.placeProp("wz-v2-nat-whomping-willow", cx + 3, H - 10, ["grass", "stone", "dirt"], 0);
    b.scatterTrees(["wz-v2-nat-forbidden-pine", "wz-v4-nat-highland-oak"], 12);
  }

  const baseLower = b.finalizeGround();

  const start: WizardingCell = { x: cx, y: H - 2 };
  return { lower: b.lower, upper: b.upper, buildings: b.buildings, start, props: b.props, placements: b.recorder.build(baseLower) };
}
