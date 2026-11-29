// 마법 학교 · 호그스미드 (wizarding_world v2) 결정론 야외 작곡기 — Carbon Medium 1-pass 키트 기반 6대 야외 스타일.
import type { StructureKitDef, TilesetDef } from "./types";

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
}

export interface WizardingPalette {
  readonly ground: Readonly<Record<string, number>>;
  readonly kit: (id: string) => StructureKitDef | undefined;
}

export function wizardingPaletteFromTileset(ts: Pick<TilesetDef, "tileGroups" | "structureKits">): WizardingPalette {
  const ground: Record<string, number> = {};
  for (const g of ts.tileGroups ?? []) {
    if ((g.role === "terrain" || g.role === "water") && g.tileIds.length >= 1 && g.id.startsWith("wz:wz-v2-ter-")) {
      ground[g.id.slice(3)] = g.tileIds[0]!;
    }
  }
  const kits = new Map<string, StructureKitDef>();
  for (const k of ts.structureKits ?? []) {
    kits.set(k.id, k);
  }
  return { ground, kit: (id) => kits.get(id) };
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

type Use = "grass" | "stone" | "snow" | "turf" | "water" | "building" | "prop" | "wall" | "bridge";

class Board {
  readonly W: number;
  readonly H: number;
  readonly lower: number[];
  readonly upper: number[];
  readonly use: Use[];
  readonly reserved: boolean[];
  readonly buildings: WizardingPlacedBuilding[] = [];
  readonly props: { kit: string; x: number; y: number }[] = [];

  constructor(
    w: number,
    h: number,
    readonly pal: WizardingPalette,
    readonly rng: () => number,
    readonly seed: number,
  ) {
    this.W = w;
    this.H = h;
    this.lower = new Array<number>(w * h).fill(0);
    this.upper = new Array<number>(w * h).fill(-1);
    this.use = new Array<Use>(w * h).fill("grass");
    this.reserved = new Array<boolean>(w * h).fill(false);
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        this.lower[y * w + x] = this.terrainTile("wz-v2-ter-highland-grass", x, y);
      }
    }
  }

  inBounds(x: number, y: number): boolean {
    return x >= 0 && y >= 0 && x < this.W && y < this.H;
  }

  terrainTile(prefix: string, x: number, y: number): number {
    const sfx = (["a", "b", "c", "d"] as const)[hashCell(x, y, this.seed) % 4]!;
    return (
      this.pal.ground[`${prefix}-${sfx}`]
      ?? this.pal.ground[`${prefix}-a`]
      ?? this.pal.ground["wz-v2-ter-highland-grass-a"]
      ?? 1
    );
  }

  paintCell(x: number, y: number, kind: "grass" | "stone" | "snow" | "turf" | "water"): void {
    if (!this.inBounds(x, y)) return;
    const i = y * this.W + x;
    if (this.use[i] === "building" || this.use[i] === "prop" || this.use[i] === "wall" || this.use[i] === "bridge") return;
    const prefix =
      kind === "stone" ? "wz-v2-ter-castle-courtyard"
      : kind === "snow" ? "wz-v2-ter-snow-cobble"
      : kind === "turf" ? "wz-v2-ter-quidditch-turf"
      : kind === "water" ? "wz-v2-ter-black-lake"
      : "wz-v2-ter-highland-grass";
    this.lower[i] = this.terrainTile(prefix, x, y);
    this.use[i] = kind;
  }

  paint(r: WizardingRect, kind: "grass" | "stone" | "snow" | "turf" | "water"): void {
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        this.paintCell(x, y, kind);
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

  roadLine(x0: number, y0: number, x1: number, y1: number, width: number, mat: "stone" | "snow" | "turf" = "stone"): void {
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
    for (let dy = 0; dy < kit.height; dy++) {
      const row = kit.rows[dy];
      if (!row) continue;
      for (let dx = 0; dx < kit.width; dx++) {
        const X = x + dx, Y = y + dy;
        if (!this.inBounds(X, Y)) continue;
        const idx = Y * this.W + X;
        const lo = row.tiles[dx] ?? -1;
        const up = row.upperTiles?.[dx] ?? -1;
        if (lo >= 0) this.lower[idx] = lo;
        if (up >= 0) this.upper[idx] = up;
        if (lo >= 0 || up >= 0) this.use[idx] = mark;
      }
    }
    return kit;
  }

  placeBuilding(kitId: string, x: number, y: number, roadY?: number, roadMat: "stone" | "snow" = "stone"): WizardingPlacedBuilding | undefined {
    const kit = this.pal.kit(kitId);
    if (!kit) return undefined;
    const r: WizardingRect = { x, y, w: kit.width, h: kit.height };
    if (!this.canPlace(r, 1, ["grass", "stone", "snow", "turf"])) return undefined;
    const ent = (kit.parts ?? []).find((p) => p.kind === "entrance");
    const dxs = ent
      ? Array.from({ length: ent.w ?? 1 }, (_, k) => ent.dx + k)
      : [Math.floor(kit.width / 2)];
    const doors = dxs.map((dx) => ({ x: x + dx, y: y + kit.height - 1 }));
    const access = dxs.map((dx) => ({ x: x + dx, y: y + kit.height }));
    for (const a of access) {
      if (!this.inBounds(a.x, a.y + 1)) return undefined;
    }
    this.stampRaw(kitId, x, y, "building");
    for (const a of access) {
      this.paintCell(a.x, a.y, roadMat);
      this.paintCell(a.x, a.y + 1, roadMat);
      this.reserve({ x: a.x, y: a.y, w: 1, h: 2 });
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

  placeProp(kitId: string, x: number, y: number, allow: readonly Use[] = ["grass", "stone", "snow", "turf"], margin = 1): boolean {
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
      if (this.placeProp(id, x, y, ["grass"], 1)) count--;
    }
  }
}

export function composeWizardingWorld(spec: WizardingSpec, pal: WizardingPalette): WizardingResult {
  const { width: W, height: H, style } = spec;
  const seed = spec.seed ?? 1;
  const rng = mulberry(seed * 7919 + 313);
  const b = new Board(W, H, pal, rng, seed);
  const cx = Math.floor(W / 2);
  const cy = Math.floor(H / 2);

  const mainMat: "stone" | "snow" = style === "hogsmeade_village" ? "snow" : "stone";
  const northStop = style === "castle_courtyard" ? 12 : 0;
  b.roadLine(cx, H - 1, cx, northStop, 3, mainMat);
  b.roadLine(0, cy, W - 1, cy, 3, mainMat);

  if (style === "castle_courtyard") {
    // Grand Hogwarts Gothic Courtyard with Great Hall, Clocktower, Astronomy Turret, Conservatory & Fountain
    b.paint({ x: 9, y: 8, w: W - 18, h: H - 17 }, "stone");
    b.placeBuilding("wz-v2-bld-great-hall", cx - 4, 2, 13, "stone");
    b.placeBuilding("wz-v2-bld-clocktower", 10, 4, 15, "stone");
    b.placeBuilding("wz-v2-bld-astronomy-tower", W - 15, 4, 15, "stone");
    b.placeBuilding("wz-v2-bld-greenhouse", 10, cy + 3, cy, "stone");
    b.placeBuilding("wz-ogv2-bld-owl-post-tower", W - 15, cy + 3, cy, "stone");
    // Winged-boar school gatehouse arch centered on south approach (dx=2..3 walkable!)
    const gateY = H - 8;
    b.stampRaw("wz-v2-gate-boar-arch", cx - 3, gateY, "wall");
    b.reserve({ x: cx - 1, y: gateY, w: 2, h: 6 });
    // Cloister walls framing south courtyard wings
    b.placeProp("wz-v2-wall-cloister-h", 12, H - 9, ["grass", "stone"], 0);
    b.placeProp("wz-v2-wall-cloister-h", W - 16, H - 9, ["grass", "stone"], 0);
    b.placeProp("wz-v2-prop-courtyard-fountain", cx + 3, 14, ["stone"], 1);
    b.placeProp("wz-v2-prop-magic-streetlamp", cx - 5, 15, ["stone"], 0);
    b.placeProp("wz-v2-prop-magic-streetlamp", cx + 4, cy + 3, ["stone"], 0);
    b.scatterTrees(["wz-v2-nat-forbidden-pine", "wz-v2-nat-whomping-willow"], 12);
  } else if (style === "hogsmeade_village") {
    // Snow-Dusted Hogsmeade Wizard Shopping High Street (8 distinct Carbon Medium storefronts!)
    const northSt = 11;
    const southSt = H - 8;
    const midY = Math.max(northSt + 2, cy - 7);
    b.roadLine(4, northSt, W - 5, northSt, 3, "snow");
    b.roadLine(4, southSt, W - 5, southSt, 3, "snow");
    b.placeBuilding("wz-v2-bld-three-broomsticks", 5, 2, northSt, "snow");
    b.placeBuilding("wz-v2-bld-honeydukes", 14, 3, northSt, "snow");
    b.placeBuilding("wz-ogv2-bld-wand-shop", cx + 3, 2, northSt, "snow");
    b.placeBuilding("wz-ogv2-bld-apothecary-magic", W - 11, 2, northSt, "snow");
    b.placeBuilding("wz-v2-bld-tome-scroll-shop", 7, midY, cy, "snow");
    b.placeBuilding("wz-v2-bld-joke-shop", W - 13, midY, cy, "snow");
    b.placeBuilding("wz-ogv2-bld-owl-post-tower", 9, cy + 2, southSt, "snow");
    b.placeBuilding("wz-v2-bld-hagrid-hut", W - 14, cy + 3, southSt, "snow");
    b.placeProp("wz-v2-prop-thestral-carriage", cx + 4, cy + 4, ["grass", "snow"], 1);
    b.placeProp("wz-v2-prop-magic-streetlamp", cx - 4, northSt + 2, ["grass", "snow"], 0);
    b.placeProp("wz-v2-prop-magic-streetlamp", cx + 3, southSt - 4, ["grass", "snow"], 0);
    b.scatterTrees(["wz-v2-nat-forbidden-pine"], 14);
  } else if (style === "quidditch_pitch") {
    // True Outdoor Quidditch Pitch: manicured lawn pitch, 4 house spectator towers, twin triple goal hoops & pavilion
    const pitchW = W - 20;
    const pitchH = H - 16;
    b.paint({ x: 9, y: 7, w: pitchW + 2, h: pitchH + 2 }, "stone");
    b.paint({ x: 10, y: 8, w: pitchW, h: pitchH }, "turf");
    // Restore cardinal walk crossroad strips cleanly
    b.roadLine(cx, H - 1, cx, 0, 2, "stone");
    b.roadLine(0, cy, W - 1, cy, 2, "stone");
    // Buildings outside pitch perimeter so indoor rooms (locker/tower) can connect
    b.placeBuilding("wz-v2-bld-clocktower", 3, 3, cy, "stone");
    b.placeBuilding("wz-v2-bld-hagrid-hut", W - 8, 4, cy, "stone");
    // 4 House Spectator Towers around the pitch
    b.placeProp("wz-v2-qd-tower-crimson", 11, 4, ["grass", "stone", "turf"], 0);
    b.placeProp("wz-v2-qd-tower-emerald", W - 14, 4, ["grass", "stone", "turf"], 0);
    b.placeProp("wz-v2-qd-tower-cobalt", 11, cy + 3, ["grass", "stone", "turf"], 0);
    b.placeProp("wz-v2-qd-tower-amber", W - 14, cy + 3, ["grass", "stone", "turf"], 0);
    // West & East Triple Goal Hoops facing across the pitch
    b.placeProp("wz-v2-qd-goal-hoops", 16, cy - 5, ["turf", "stone"], 1);
    b.placeProp("wz-v2-qd-goal-hoops", W - 21, cy - 5, ["turf", "stone"], 1);
    b.placeProp("wz-v2-qd-trunk-rack", cx + 3, H - 7, ["grass", "stone"], 0);
    b.scatterTrees(["wz-v2-nat-forbidden-pine"], 8);
  } else if (style === "black_lake") {
    // Scottish Black Lake Shore, Viaduct Bridge, Gothic Boathouse & Lantern Rowboats
    const lakeX = 16;
    b.paint({ x: lakeX - 1, y: 0, w: 6, h: cy - 2 }, "water");
    b.paint({ x: lakeX, y: cy - 2, w: 4, h: 5 }, "water");
    b.paint({ x: lakeX - 1, y: cy + 3, w: 6, h: H - (cy + 3) }, "water");
    // Single 4x3 viaduct bridge spanning the 4-cell strait at cy - 1 (walkable deck row y = cy!)
    b.stampRaw("wz-v2-prop-viaduct-bridge", lakeX, cy - 1, "bridge");
    b.reserve({ x: lakeX - 1, y: cy - 1, w: 6, h: 3 });
    b.paint({ x: cx - 2, y: 8, w: W - cx - 4, h: 10 }, "stone");
    b.placeBuilding("wz-v2-bld-boathouse", cx + 2, 4, 13, "stone");
    b.placeBuilding("wz-v2-bld-astronomy-tower", W - 12, 4, 15, "stone");
    b.placeBuilding("wz-v2-bld-great-hall", cx + 2, cy + 2, cy, "stone");
    b.placeBuilding("wz-v2-bld-hagrid-hut", 5, 5, cy, "stone");
    // Enchanted lantern boats floating on the Black Lake!
    b.placeProp("wz-v2-prop-magic-boat", lakeX, 7, ["water"], 0);
    b.placeProp("wz-v2-prop-magic-boat", lakeX + 1, cy + 6, ["water"], 0);
    b.placeProp("wz-v2-nat-whomping-willow", 6, cy + 4, ["grass"], 1);
    b.scatterTrees(["wz-v2-nat-forbidden-pine"], 12);
  } else if (style === "forbidden_forest") {
    // Forbidden Forest Edge: Gamekeeper's Hut, Giant Pumpkin Patch, Whomping Willows & Horseless Coaches
    const clearY = 12;
    b.roadLine(6, clearY, W - 7, clearY, 2, "stone");
    b.placeBuilding("wz-v2-bld-hagrid-hut", 9, 5, clearY, "stone");
    b.placeBuilding("wz-v2-bld-greenhouse", cx + 3, 4, clearY, "stone");
    b.placeBuilding("wz-ogv2-bld-owl-post-tower", W - 12, 3, clearY, "stone");
    b.placeBuilding("wz-v2-bld-three-broomsticks", 9, cy + 3, cy, "stone");
    const gateY = H - 8;
    b.stampRaw("wz-v2-gate-boar-arch", cx - 3, gateY, "wall");
    b.reserve({ x: cx - 1, y: gateY, w: 2, h: 6 });
    b.placeProp("wz-v2-nat-pumpkin-patch", 15, 7, ["grass", "stone"], 0);
    b.placeProp("wz-v2-nat-pumpkin-patch", 15, 10, ["grass", "stone"], 0);
    b.placeProp("wz-v2-prop-thestral-carriage", cx + 4, cy + 4, ["grass", "stone"], 1);
    b.placeProp("wz-v2-prop-thestral-carriage", cx + 11, cy + 4, ["grass", "stone"], 1);
    b.placeProp("wz-v2-nat-whomping-willow", W - 14, cy + 3, ["grass"], 1);
    b.scatterTrees(["wz-v2-nat-forbidden-pine", "wz-v2-nat-whomping-willow"], 22);
  } else {
    // greenhouse_grounds: Herbology Conservatory Complex, Apothecary & Courtyard Gardens
    b.paint({ x: 8, y: 8, w: W - 16, h: H - 16 }, "stone");
    b.placeBuilding("wz-v2-bld-greenhouse", 9, 4, 13, "stone");
    b.placeBuilding("wz-v2-bld-greenhouse", cx + 2, 4, 13, "stone");
    b.placeBuilding("wz-ogv2-bld-apothecary-magic", W - 14, 4, 14, "stone");
    b.placeBuilding("wz-v2-bld-clocktower", 10, cy + 2, cy, "stone");
    b.placeBuilding("wz-v2-bld-tome-scroll-shop", W - 15, cy + 3, cy, "stone");
    b.placeProp("wz-v2-prop-courtyard-fountain", cx - 5, 13, ["stone"], 1);
    b.placeProp("wz-v2-nat-pumpkin-patch", cx + 4, cy + 3, ["stone", "grass"], 1);
    b.placeProp("wz-v2-nat-whomping-willow", cx + 3, H - 10, ["grass", "stone"], 0);
    b.scatterTrees(["wz-v2-nat-forbidden-pine"], 12);
  }

  const start: WizardingCell = { x: cx, y: H - 2 };
  return { lower: b.lower, upper: b.upper, buildings: b.buildings, start, props: b.props };
}
