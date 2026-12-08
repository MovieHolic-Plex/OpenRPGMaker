// 헌터·현대 던전 게이트 (hunter_gate) 결정론 단독 작곡기 —
// Carbon Medium 4x4(64px) 저대비 토로이달 심리스 바닥 6종 + 47-모양 256-마스크 블롭 오토타일 3종 + 46종 구조물·차량·던전·실내 키트 기반.
import type { AutotileGroup, StructureKitDef, TilesetDef } from "./types";

export const HUNTER_GATE_STYLES = [
  "red_gate_outbreak",
  "abyss_boss_raid",
  "guild_awakening_hq",
] as const;

export type HunterGateStyle = (typeof HUNTER_GATE_STYLES)[number];

export const HUNTER_GATE_STYLE_KO: Readonly<Record<HunterGateStyle, string>> = {
  red_gate_outbreak: "도심 S급 레드게이트 출현 통제구역·헌터타운",
  abyss_boss_raid: "심연 군주 보스 레이드 던전·마정석 광산 회랑",
  guild_awakening_hq: "대한헌터협회 본부·마력 각성 심사 센터",
};

export const HUNTER_GATE_MIN_SIZE: Readonly<
  Record<HunterGateStyle, { readonly w: number; readonly h: number }>
> = {
  red_gate_outbreak: { w: 46, h: 38 },
  abyss_boss_raid: { w: 44, h: 36 },
  guild_awakening_hq: { w: 40, h: 30 },
};

export const HUNTER_GATE_DEFAULT_SIZE: Readonly<
  Record<HunterGateStyle, { readonly w: number; readonly h: number }>
> = {
  red_gate_outbreak: { w: 52, h: 42 },
  abyss_boss_raid: { w: 48, h: 40 },
  guild_awakening_hq: { w: 44, h: 34 },
};

export interface HunterGateCell {
  readonly x: number;
  readonly y: number;
}

export interface HunterGateRect {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
}

export interface HunterGatePlacedBuilding {
  readonly kit: string;
  readonly name: string;
  readonly rect: HunterGateRect;
  readonly doors: readonly HunterGateCell[];
  readonly access: readonly HunterGateCell[];
}

export interface HunterGatePlacedProp {
  readonly kit: string;
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
}

export interface HunterGateZone {
  readonly id: string;
  readonly name: string;
  readonly rect: HunterGateRect;
}

export interface HunterGateSpec {
  readonly style: HunterGateStyle;
  readonly width?: number;
  readonly height?: number;
  readonly seed?: number;
}

export interface HunterGateResult {
  readonly width: number;
  readonly height: number;
  readonly style: HunterGateStyle;
  readonly seed: number;
  readonly lower: number[];
  readonly upper: number[];
  readonly buildings: HunterGatePlacedBuilding[];
  readonly props: HunterGatePlacedProp[];
  readonly zones: HunterGateZone[];
  readonly start: HunterGateCell;
}

export interface HunterGateAutotilePalette {
  readonly variantMap: Readonly<Record<string, number>>;
  readonly bodies16?: readonly number[];
}

export interface HunterGatePalette {
  readonly ground: Readonly<Record<string, number>>;
  readonly base4x4: Readonly<Record<string, readonly number[]>>;
  readonly autotiles: Readonly<Record<string, HunterGateAutotilePalette>>;
  readonly kit: (id: string) => StructureKitDef | undefined;
}

const BUILDING_KO: Readonly<Record<string, string>> = {
  "hg-bgen-awakener-association-hq": "각성자협회 중앙본부 타워",
  "hg-bgen-srank-gate-bunker": "S급 차원게이트 봉쇄 방벽기지",
  "hg-bgen-manacore-skybridge-labs": "마정석 제련·연금 연구동",
  "hg-bgen-raid-guild-canopy-hall": "대형 레이드 길드 청사",
  "hg-bgen-hunter-training-courtyard": "각성자 전술훈련원 중정",
  "hg-bgen-artifact-auction-arcade": "마도구·아티팩트 경매 거래소",
  "hg-bld-hunter-assoc-hq": "대한헌터협회 본부 청사",
  "hg-bld-top-guild-tower": "성진길드 사옥",
  "hg-bld-mana-crystal-exchange": "마석거래소",
  "hg-bld-artifact-armory-shop": "각성장비 무구 상점",
  "hg-bld-awakening-clinic": "이능력 치유센터",
  "hg-bld-raid-outpost-bunker": "현장 지휘 전초기지",
};

function normKitId(id: string): string {
  return id.startsWith("hg-") ? id : `hg-${id}`;
}

export function hunterGatePaletteFromTileset(
  ts: Pick<TilesetDef, "tileGroups" | "structureKits"> & {
    readonly autotileGroups?: readonly AutotileGroup[];
  },
): HunterGatePalette {
  const ground: Record<string, number> = {};
  const base4x4: Record<string, readonly number[]> = {};
  const kits = new Map<string, StructureKitDef>();

  for (const k of ts.structureKits ?? []) {
    kits.set(k.id, k);
    if (k.id.startsWith("hg-ter-") && k.rows.length === 4) {
      const flat: number[] = [];
      for (let ry = 0; ry < 4; ry++) {
        for (let rx = 0; rx < 4; rx++) {
          const t = k.rows[ry]?.tiles[rx] ?? -1;
          if (t >= 0) flat.push(t);
        }
      }
      if (flat.length === 16) {
        base4x4[k.id] = flat;
        ground[k.id] = flat[0]!;
      }
    }
  }

  for (const g of ts.tileGroups ?? []) {
    if ((g.role === "terrain" || g.role === "water") && g.tileIds.length >= 1) {
      const rawId = g.id.startsWith("hg:") ? g.id.slice(3) : g.id;
      if (rawId.startsWith("hg-ter-")) {
        ground[rawId] = g.tileIds[0]!;
        if (g.tileIds.length === 16) {
          base4x4[rawId] = g.tileIds;
        }
      }
    }
  }

  const autotiles: Record<string, HunterGateAutotilePalette> = {};
  for (const ag of ts.autotileGroups ?? []) {
    if (ag.id.startsWith("hg-at-")) {
      const b16 = ag.interiorVariants?.[0];
      autotiles[ag.id] = {
        variantMap: ag.variantMap,
        ...(b16 && b16.length === 16 ? { bodies16: b16 } : {}),
      };
    }
  }

  return {
    ground,
    base4x4,
    autotiles,
    kit: (id: string) => kits.get(normKitId(id)),
  };
}

function mulberry(seed: number): () => number {
  let a = (seed ^ 0x9e3779b9) >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function phase4x4(x: number, y: number): number {
  const rx = ((x % 4) + 4) % 4;
  const ry = ((y % 4) + 4) % 4;
  return ry * 4 + rx;
}

/**
 * 8-bit 47-blob mask matching `hunterGateTileset.json`:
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

interface StampOptions {
  readonly ignoreKeepClear?: boolean;
  readonly recordAs?: "building" | "prop" | "none";
  readonly pad?: number;
}

class StageBoard {
  readonly lower: number[];
  readonly upper: number[];
  readonly occupied: Uint8Array;
  readonly keepClear: Uint8Array;
  readonly buildings: HunterGatePlacedBuilding[] = [];
  readonly props: HunterGatePlacedProp[] = [];
  readonly zones: HunterGateZone[] = [];

  constructor(
    readonly W: number,
    readonly H: number,
    readonly pal: HunterGatePalette,
    readonly flipX = false,
  ) {
    this.lower = new Array<number>(W * H).fill(1);
    this.upper = new Array<number>(W * H).fill(-1);
    this.occupied = new Uint8Array(W * H);
    this.keepClear = new Uint8Array(W * H);
  }

  mx(x: number, w = 1): number {
    return this.flipX ? this.W - x - w : x;
  }

  mapCell(pt: HunterGateCell): HunterGateCell {
    return { x: this.mx(pt.x, 1), y: pt.y };
  }

  mapRect(r: { x: number; y: number; w: number; h: number }): { x: number; y: number; w: number; h: number } {
    return { x: this.mx(r.x, r.w), y: r.y, w: r.w, h: r.h };
  }

  inBounds(x: number, y: number): boolean {
    return x >= 0 && y >= 0 && x < this.W && y < this.H;
  }

  idx(x: number, y: number): number {
    return y * this.W + x;
  }

  terrainTile(terId: string, x: number, y: number): number {
    const id = normKitId(terId);
    const b16 = this.pal.base4x4[id];
    if (b16 && b16.length === 16) {
      return b16[phase4x4(x, y)]!;
    }
    return this.pal.ground[id] ?? 1;
  }

  autotileAt(
    atId: string,
    fallbackTerId: string,
    x: number,
    y: number,
    inside: (cx: number, cy: number) => boolean,
  ): number {
    const ag = this.pal.autotiles[atId];
    if (!ag) {
      return this.terrainTile(fallbackTerId, x, y);
    }
    const mask = blobMask8(this.W, this.H, x, y, inside);
    if (mask === 255 && ag.bodies16 && ag.bodies16.length === 16) {
      return ag.bodies16[phase4x4(x, y)]!;
    }
    const v = ag.variantMap[String(mask)];
    return v !== undefined ? v : this.terrainTile(fallbackTerId, x, y);
  }

  private reserveRectRaw(x: number, y: number, w: number, h: number): void {
    for (let yy = y; yy < y + h; yy++) {
      for (let xx = x; xx < x + w; xx++) {
        if (this.inBounds(xx, yy)) {
          this.keepClear[this.idx(xx, yy)] = 1;
        }
      }
    }
  }

  reserveRect(x: number, y: number, w: number, h: number): void {
    this.reserveRectRaw(this.mx(x, w), y, w, h);
  }

  occupyRect(x: number, y: number, w: number, h: number): void {
    const sx = this.mx(x, w);
    for (let yy = y; yy < y + h; yy++) {
      for (let xx = sx; xx < sx + w; xx++) {
        if (this.inBounds(xx, yy)) {
          this.occupied[this.idx(xx, yy)] = 1;
        }
      }
    }
  }

  canStamp(kit: StructureKitDef, x: number, y: number, opts?: StampOptions): boolean {
    if (x < 0 || y < 0 || x + kit.width > this.W || y + kit.height > this.H) {
      return false;
    }
    const pad = opts?.pad ?? 0;
    for (let ry = -pad; ry < kit.height + pad; ry++) {
      for (let rx = -pad; rx < kit.width + pad; rx++) {
        const gx = x + rx;
        const gy = y + ry;
        if (!this.inBounds(gx, gy)) continue;
        const i = this.idx(gx, gy);
        if (this.occupied[i]) return false;
        if (
          !opts?.ignoreKeepClear &&
          rx >= 0 &&
          ry >= 0 &&
          rx < kit.width &&
          ry < kit.height &&
          this.keepClear[i]
        ) {
          return false;
        }
      }
    }
    return true;
  }

  /**
   * Stamp a structure/prop/building kit respecting BOTH `rows[ry].tiles[rx]` (lower)
   * AND `rows[ry].upperTiles[rx]` (upper) with strict 2D bounding-box collision prevention.
   */
  stampKit(kitId: string, x: number, y: number, opts?: StampOptions): boolean {
    const full = normKitId(kitId);
    const kit = this.pal.kit(full);
    if (!kit) return false;
    const px = this.mx(x, kit.width);
    if (!this.canStamp(kit, px, y, opts)) {
      return false;
    }

    for (let ry = 0; ry < kit.height; ry++) {
      const row = kit.rows[ry];
      if (!row) continue;
      for (let rx = 0; rx < kit.width; rx++) {
        const i = this.idx(px + rx, y + ry);
        const lt = row.tiles[rx] ?? -1;
        const ut = row.upperTiles?.[rx] ?? -1;
        if (lt >= 0) this.lower[i] = lt;
        if (ut >= 0) this.upper[i] = ut;
        this.occupied[i] = 1;
      }
    }

    const mode = opts?.recordAs ?? (full.startsWith("hg-bld-") || full.startsWith("hg-bgen-") ? "building" : "prop");
    if (mode === "building") {
      const ent = (kit.parts ?? []).find((p) => p.kind === "entrance") as
        | { dx?: number; dy?: number; w?: number }
        | undefined;
      const dx = ent?.dx ?? Math.max(0, Math.floor((kit.width - 2) / 2));
      const dy = ent?.dy ?? kit.height - 1;
      const dw = ent?.w ?? 2;
      const doors: HunterGateCell[] = [];
      const access: HunterGateCell[] = [];
      for (let k = 0; k < dw; k++) {
        const cx = px + dx + k;
        doors.push({ x: cx, y: y + dy });
        if (this.inBounds(cx, y + dy + 1)) {
          access.push({ x: cx, y: y + dy + 1 });
        }
      }
      // Keep doorway approach clear (2 rows south of entrance)
      this.reserveRectRaw(px + dx - 1, y + kit.height, dw + 2, 2);
      this.buildings.push({
        kit: full,
        name: BUILDING_KO[full] ?? kit.name ?? full,
        rect: { x: px, y, w: kit.width, h: kit.height },
        doors,
        access,
      });
    } else if (mode === "prop") {
      this.props.push({ kit: full, x: px, y, w: kit.width, h: kit.height });
    }
    return true;
  }

  /**
   * Stamp horizontal bay-aligned `hg-in-wall-guild` or `hg-in-wall-dungeon` segments.
   * For `hg-in-wall-guild` (4x3 with 2 self-contained 2-col pilaster+banner bays `[0..1]` and `[2..3]`),
   * any 2-tile remainder uses columns `[0..1]` so steel pilasters frame both doorway jambs cleanly
   * and banners are never sliced in half.
   */
  stampWallSpan(wallKitId: string, x0: number, y0: number, widthTiles: number): void {
    const full = normKitId(wallKitId);
    const kit = this.pal.kit(full);
    if (!kit || widthTiles <= 0 || y0 < 0 || y0 + kit.height > this.H) return;

    let cx = this.mx(x0, widthTiles);
    let rem = widthTiles;
    while (rem > 0) {
      const span = rem >= kit.width ? kit.width : rem;
      if (cx >= 0 && cx + span <= this.W) {
        let free = true;
        for (let ry = 0; ry < kit.height && free; ry++) {
          for (let rx = 0; rx < span; rx++) {
            if (this.occupied[this.idx(cx + rx, y0 + ry)]) {
              free = false;
              break;
            }
          }
        }
        if (free) {
          for (let ry = 0; ry < kit.height; ry++) {
            const row = kit.rows[ry];
            if (!row) continue;
            for (let rx = 0; rx < span; rx++) {
              const i = this.idx(cx + rx, y0 + ry);
              const lt = row.tiles[rx] ?? -1;
              const ut = row.upperTiles?.[rx] ?? -1;
              if (lt >= 0) this.lower[i] = lt;
              if (ut >= 0) this.upper[i] = ut;
              this.occupied[i] = 1;
            }
          }
        }
      }
      cx += span;
      rem -= span;
    }
  }
}

// ============================================================================
// Scene 1: `red_gate_outbreak` (52x42 default)
// Modern Korean Hunter District + S-Rank Red Gate & A-Rank Blue Gate Outbreak
// ============================================================================
function composeRedGateOutbreak(
  b: StageBoard,
  seed: number,
  rng: () => number,
): HunterGateCell {
  const { W, H } = b;
  const shiftX = Math.floor((W - 52) / 2);
  const ox = (x: number): number => x + shiftX;

  const skyFootY = 9;
  const northSidewalkEndY = 14;
  const mainRoadStartY = 15;
  const mainRoadEndY = 20;
  const plazaTopY = 21;
  const plazaBotY = H - 6; // 36 when H=42
  const plazaLeftX = Math.max(6, ox(7));
  const plazaRightX = Math.min(W - 7, ox(44));

  // 1. Paint Ground Material Grid: "asphalt" vs "plaza"
  const isPlaza = new Uint8Array(W * H);
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      let p = false;
      if (y <= northSidewalkEndY) {
        p = true; // Grand North Hunter Boulevard Promenade
      } else if (y >= mainRoadEndY + 1) {
        if (x <= 2 || x >= W - 3) {
          p = true; // West & East Ginkgo Boulevard Sidewalks
        } else if (
          x >= plazaLeftX &&
          x <= plazaRightX &&
          y >= plazaTopY &&
          y <= plazaBotY
        ) {
          // Chamfer 1-cell corners of central Rift Containment Plaza for realistic urban intersection geometry
          const corner =
            (x === plazaLeftX || x === plazaRightX) &&
            (y === plazaTopY || y === plazaBotY);
          p = !corner;
        }
      }
      if (p) isPlaza[b.idx(b.mx(x), y)] = 1;
    }
  }

  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const i = b.idx(x, y);
      if (isPlaza[i]) {
        b.lower[i] = b.autotileAt(
          "hg-at-plaza-on-asphalt",
          "hg-ter-plaza-granite",
          x,
          y,
          (cx, cy) => isPlaza[b.idx(cx, cy)] === 1,
        );
      } else {
        b.lower[i] = b.terrainTile("hg-ter-city-asphalt", x, y);
      }
    }
  }

  // Reserve central raid entry corridor from Hunter Assoc HQ down into the Rift Zone
  const centerEntryX = ox(24);
  b.reserveRect(centerEntryX, skyFootY + 1, 3, mainRoadEndY - skyFootY + 2);
  b.reserveRect(centerEntryX, plazaBotY, 3, H - plazaBotY);

  // 2. North Skyline: Iconic Korean Hunter Buildings (prioritize building-gen modular headquarters & guild halls)
  const placeSkylineSlot = (cands: readonly string[], baseX: number) => {
    for (const cid of cands) {
      const k = b.pal.kit(cid);
      if (!k) continue;
      for (const dy of [0, 1, 2]) {
        const y = Math.max(0, skyFootY + 1 - k.height + dy);
        for (const dx of [0, -1, 1, -2, 2]) {
          if (b.stampKit(cid, baseX + dx, y, { recordAs: "building" })) return cid;
        }
      }
    }
    return undefined;
  };
  const preferArcade = seed !== 1 && rng() < 0.5;
  const guildHallCands = preferArcade
    ? ["hg-bgen-artifact-auction-arcade", "hg-bgen-raid-guild-canopy-hall", "hg-bld-top-guild-tower"]
    : ["hg-bgen-raid-guild-canopy-hall", "hg-bgen-artifact-auction-arcade", "hg-bld-top-guild-tower"];
  const skylineGroups: readonly (readonly string[])[] = [
    ["hg-bgen-manacore-skybridge-labs", "hg-bld-awakening-clinic"],
    ["hg-bgen-awakener-association-hq", "hg-bld-hunter-assoc-hq"],
    guildHallCands,
  ];
  const skylineRot = seed === 1 ? 0 : Math.floor(rng() * 3);
  const skylineSlots = [ox(2), ox(18), ox(34)];
  for (let i = 0; i < skylineSlots.length; i++) {
    placeSkylineSlot(skylineGroups[(i + skylineRot) % skylineGroups.length]!, skylineSlots[i]!);
  }
  const swapSideShops = seed !== 1 && rng() < 0.5;
  placeSkylineSlot([swapSideShops ? "hg-bld-artifact-armory-shop" : "hg-bld-mana-crystal-exchange"], ox(12));
  placeSkylineSlot([swapSideShops ? "hg-bld-mana-crystal-exchange" : "hg-bld-artifact-armory-shop"], ox(42));

  // Boulevard Golden Ginkgo Trees & Hunter Rank Leaderboard Kiosks on North Promenade
  const northDecor: readonly { kit: string; x: number; y: number }[] = [
    { kit: "hg-tree-plaza-ginkgo", x: 0, y: 4 },
    { kit: "hg-tree-plaza-ginkgo", x: 0, y: 10 },
    { kit: "hg-tree-plaza-ginkgo", x: W - 3, y: 4 },
    { kit: "hg-tree-plaza-ginkgo", x: W - 3, y: 10 },
    { kit: "hg-tree-plaza-ginkgo", x: ox(9), y: 10 },
    { kit: "hg-prop-rank-board-kiosk", x: ox(18), y: 11 },
    { kit: "hg-prop-rank-board-kiosk", x: ox(29), y: 11 },
    { kit: "hg-tree-plaza-ginkgo", x: ox(39), y: 10 },
  ];
  for (const d of northDecor) {
    b.stampKit(d.kit, d.x, d.y);
  }

  // 3. Main 6-Row Asphalt Avenue: Association Scanner Truck, Black Guild SUVs & Cordon Barricades
  const jitter = seed === 1 ? 0 : rng() < 0.5 ? -1 : 1;
  b.stampKit("hg-veh-guild-suv-black", ox(5 + jitter), mainRoadStartY);
  b.stampKit("hg-veh-gate-scanner-truck", ox(13), mainRoadStartY);
  b.stampKit("hg-veh-guild-suv-black", ox(34), mainRoadStartY);
  b.stampKit("hg-veh-guild-suv-black", ox(41 + jitter), mainRoadStartY);

  // North Quarantine Cordon Barricades (`출입통제`) framing the central raid entry
  for (const bx of [ox(9), ox(15), ox(19), ox(28), ox(32), ox(38)]) {
    b.stampKit("hg-prop-control-barricade", bx, mainRoadEndY - 1);
  }

  // 4. Central & Southern Rift Outbreak Containment Zone
  // 4a. Epicenter S-Rank Crimson Red Gate (`6x6`) & East A-Rank Blue Gate (`5x5`) — swap positions on varied seeds
  const swapGates = seed !== 1 && rng() < 0.5;
  const gateDy = seed === 1 ? 0 : Math.floor(rng() * 3) - 1;
  const redGateX = ox(22);
  const redGateY = plazaTopY + 5 + gateDy; // y = 26
  const centerGateKit = swapGates ? "hg-str-blue-gate-arank" : "hg-str-red-gate-srank";
  const eastGateKit = swapGates ? "hg-str-red-gate-srank" : "hg-str-blue-gate-arank";
  b.stampKit(centerGateKit, redGateX, redGateY);

  // 4b. West Tactical Raid Command Outpost Bunker + Supply Pallet Depot
  const bunkerX = plazaLeftX + 1;
  const bunkerY = plazaTopY + 1;
  const bgenBunkerW = b.pal.kit("hg-bgen-srank-gate-bunker")?.width ?? 15;
  const bgenBunkerX = Math.max(2, Math.min(bunkerX, redGateX - bgenBunkerW - 1));
  if (!b.stampKit("hg-bgen-srank-gate-bunker", bgenBunkerX, bunkerY, { recordAs: "building" })) {
    b.stampKit("hg-bld-raid-outpost-bunker", bunkerX, bunkerY, { recordAs: "building" });
  }
  b.stampKit("hg-prop-supply-crate-pallet", bunkerX, bunkerY + 7);
  b.stampKit("hg-prop-supply-crate-pallet", bunkerX + 4, bunkerY + 7);
  b.stampKit("hg-prop-rank-board-kiosk", bunkerX + 1, bunkerY + 10);

  const pylonCoords: readonly [number, number][] = [
    [redGateX - 4, redGateY - 2],
    [redGateX + 8, redGateY - 2],
    [redGateX - 4, redGateY + 4],
    [redGateX + 8, redGateY + 4],
  ];
  for (const [px, py] of pylonCoords) {
    b.stampKit("hg-str-mana-suppression-pylon", px, py);
  }

  const redLights: readonly [number, number][] = [
    [redGateX - 2, redGateY - 4],
    [redGateX + 6, redGateY - 4],
    [redGateX - 2, redGateY + 7],
    [redGateX + 6, redGateY + 7],
  ];
  for (const [lx, ly] of redLights) {
    b.stampKit("hg-prop-portable-floodlight", lx, ly);
  }

  // 4c. East Resonance Gate (`5x5` or `6x6`) + Twin Pylons + Floodlights + Supply Pallet
  const blueGateX = ox(swapGates ? 35 : 36);
  const blueGateY = plazaTopY + 4 - gateDy; // y = 25
  b.stampKit(eastGateKit, blueGateX, blueGateY);
  b.stampKit("hg-str-mana-suppression-pylon", blueGateX - 3, blueGateY - 1);
  b.stampKit("hg-str-mana-suppression-pylon", blueGateX + 6, blueGateY - 1);
  b.stampKit("hg-prop-portable-floodlight", blueGateX - 2, blueGateY + 5);
  b.stampKit("hg-prop-portable-floodlight", blueGateX + 5, blueGateY + 5);
  b.stampKit("hg-prop-supply-crate-pallet", blueGateX + 1, blueGateY + 8);

  // 5. West & East Sidewalk Ginkgo Trees + South Perimeter Road Cordon & Vehicles
  for (const ty of [plazaTopY + 1, plazaTopY + 10]) {
    b.stampKit("hg-tree-plaza-ginkgo", 0, ty);
    b.stampKit("hg-tree-plaza-ginkgo", W - 3, ty);
  }

  const southRoadY = plazaBotY + 1;
  for (const bx of [ox(14), ox(19), ox(28), ox(33)]) {
    b.stampKit("hg-prop-control-barricade", bx, southRoadY);
  }
  b.stampKit("hg-veh-gate-scanner-truck", ox(7), southRoadY + 2);
  b.stampKit("hg-veh-guild-suv-black", ox(39), southRoadY + 2);

  b.zones.push(
    {
      id: "hunter_skyline",
      name: "대한헌터협회·성진길드 스카이라인 대로",
      rect: b.mapRect({ x: 0, y: 0, w: W, h: northSidewalkEndY + 1 }),
    },
    {
      id: "red_gate_cordon",
      name: "S급 레드게이트·A급 블루게이트 합동 봉쇄 광장",
      rect: b.mapRect({
        x: plazaLeftX,
        y: plazaTopY,
        w: plazaRightX - plazaLeftX + 1,
        h: plazaBotY - plazaTopY + 1,
      }),
    },
  );

  return b.mapCell({ x: centerEntryX + 1, y: mainRoadStartY + 2 });
}

// ============================================================================
// Scene 2: `abyss_boss_raid` (48x40 default)
// High-Rank Mana Crystal Cavern & Abyssal Monarch Boss Sanctum Raid Dungeon
// ============================================================================
function composeAbyssBossRaid(
  b: StageBoard,
  seed: number,
  rng: () => number,
): HunterGateCell {
  const { W, H } = b;
  const shiftX = Math.floor((W - 48) / 2);
  const ox = (x: number): number => x + shiftX;

  // U-shaped Abyssal Void Chasm (3 tiles wide on West & East, 3 tiles tall on South)
  // surrounded everywhere by >= 2 tiles of `abyss-slate` so `hg-at-void-on-slate` is 100% halo-free!
  const westVoidX0 = ox(12); // 12..14 (3 wide)
  const eastVoidX0 = ox(33); // 33..35 (3 wide)
  const islandX0 = westVoidX0 + 3; // 15..32 (18 wide)
  const islandX1 = eastVoidX0 - 1; // 32
  const southVoidY0 = H - 13; // 27..29 (3 tall) when H=40
  const voidTopY = 4;

  type DngMat = "cavern" | "slate" | "void";
  const mat = new Array<DngMat>(W * H).fill("cavern");

  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      let m: DngMat = "cavern";

      // Central Citadel + Moat Slate Basin (guaranteed >=2 tile slate rim around every void cell)
      if (x >= westVoidX0 - 2 && x <= eastVoidX0 + 4 && y >= 1 && y <= H - 2) {
        m = "slate";
      }
      // West Blue-Crystal Mining Gallery Slate Floor
      if (x >= 3 && x <= westVoidX0 - 1 && y >= 9 && y <= H - 7) {
        const cornerCut = x === 3 && (y === 9 || y === H - 7);
        if (!cornerCut) m = "slate";
      }
      // East Crimson-Crystal Mining Gallery Slate Floor
      if (x >= eastVoidX0 + 3 && x <= W - 4 && y >= 9 && y <= H - 7) {
        const cornerCut = x === W - 4 && (y === 9 || y === H - 7);
        if (!cornerCut) m = "slate";
      }
      // South Raid Entrance & Return Waystone Hall
      if (x >= 7 && x <= W - 8 && y >= southVoidY0 + 3 && y <= H - 2) {
        const cornerCut =
          (x === 7 || x === W - 8) && (y === southVoidY0 + 3 || y === H - 2);
        if (!cornerCut) m = "slate";
      }

      // Carve U-shaped Abyssal Void Moat inside the slate basin
      const inWestChasm =
        x >= westVoidX0 && x < westVoidX0 + 3 && y >= voidTopY && y <= southVoidY0 + 2;
      const inEastChasm =
        x >= eastVoidX0 && x < eastVoidX0 + 3 && y >= voidTopY && y <= southVoidY0 + 2;
      const inSouthChasm =
        x >= westVoidX0 &&
        x <= eastVoidX0 + 2 &&
        y >= southVoidY0 &&
        y <= southVoidY0 + 2;
      if (inWestChasm || inEastChasm || inSouthChasm) {
        m = "void";
      }

      mat[b.idx(b.mx(x), y)] = m;
    }
  }

  // Resolve 4x4 cavern + `hg-at-slate-on-cavern` + `hg-at-void-on-slate`
  // Note: `void` counts as inside `slate-on-cavern` so slate banks bordering void never draw cavern curbs!
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const i = b.idx(x, y);
      const cur = mat[i]!;
      if (cur === "cavern") {
        b.lower[i] = b.terrainTile("hg-ter-mana-cavern", x, y);
      } else if (cur === "slate") {
        b.lower[i] = b.autotileAt(
          "hg-at-slate-on-cavern",
          "hg-ter-abyss-slate",
          x,
          y,
          (cx, cy) => mat[b.idx(cx, cy)] !== "cavern",
        );
      } else {
        b.lower[i] = b.autotileAt(
          "hg-at-void-on-slate",
          "hg-ter-void-fissure",
          x,
          y,
          (cx, cy) => mat[b.idx(cx, cy)] === "void",
        );
      }
    }
  }

  // 1. Stamp East & West Ancient Rune Stone Bridges (`hg-dng-abyss-bridge-h`, 5x3)
  // Left abutment dx=0 sits on West slate bank, dx=1..3 span 3-tile void chasm, dx=4 lands on Island slate bank!
  const bridgeShift = seed === 1 ? 0 : Math.floor(rng() * 3) - 1;
  const swapVeins = seed !== 1 && rng() < 0.5;
  const chestLeft = seed !== 1 && rng() < 0.5;
  const westVein = swapVeins ? "hg-dng-mana-vein-crimson" : "hg-dng-mana-vein-blue";
  const eastVein = swapVeins ? "hg-dng-mana-vein-blue" : "hg-dng-mana-vein-crimson";
  const bridgeY = southVoidY0 - 6 + bridgeShift; // y = 21 when H=40
  b.stampKit("hg-dng-abyss-bridge-h", westVoidX0 - 1, bridgeY, {
    ignoreKeepClear: true,
  });
  b.stampKit("hg-dng-abyss-bridge-h", eastVoidX0 - 1, bridgeY, {
    ignoreKeepClear: true,
  });
  // Reserve bridge landings so props never block crossing
  b.reserveRect(westVoidX0 - 3, bridgeY, 2, 3);
  b.reserveRect(westVoidX0 + 4, bridgeY, 2, 3);
  b.reserveRect(eastVoidX0 - 3, bridgeY, 2, 3);
  b.reserveRect(eastVoidX0 + 4, bridgeY, 2, 3);

  // Mark remaining exposed void moat cells as occupied so no prop can ever step onto void
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const i = b.idx(x, y);
      if (mat[i] === "void" && !b.occupied[i]) {
        b.occupied[i] = 1;
      }
    }
  }

  // 2. Boss Sanctum North (`x = islandX0..islandX1`, 18 tiles wide: 15..32)
  // North Obsidian Back Wall (`hg-in-wall-dungeon` 4x3 x 4 = 16 tiles: 16..31, y=1..3)
  b.stampWallSpan("hg-in-wall-dungeon", islandX0 + 1, 1, 16);

  // Abyssal Monarch Boss Throne Altar (`6x6`) centered at (21, 4)
  const throneX = islandX0 + 6; // 21..26
  b.stampKit("hg-dng-boss-throne-altar", throneX, 4);

  // Twin Ancient Guardian Knight Statues (`4x5`) flanking the Boss Throne
  b.stampKit("hg-dng-ancient-statue-knight", islandX0 + 1, 4); // 16..19, y=4..8
  b.stampKit("hg-dng-ancient-statue-knight", islandX1 - 4, 4); // 28..31, y=4..8

  // Mythic Boss Rune Chest & Skill Stone (`3x2`) beside the Monarch's dais
  b.stampKit("hg-dng-boss-chest-mythic", chestLeft ? throneX - 3 : throneX + 6, 9);

  // Twin Glowing Rune Pillar Pairs (`4x4`) + Blue-Flame Braziers (`2x3`) framing the Boss Nave
  b.stampKit("hg-dng-rune-pillar-pair", islandX0 + 1, 11); // 16..19, y=11..14
  b.stampKit("hg-dng-rune-pillar-pair", islandX1 - 4, 11); // 28..31, y=11..14
  b.stampKit("hg-dng-blue-flame-brazier", throneX - 1, 11); // 20..21, y=11..13
  b.stampKit("hg-dng-blue-flame-brazier", throneX + 5, 11); // 26..27, y=11..13

  // Sanctum Gatehouse: Flush Obsidian Walls (`4x3`) + Skull-Arch Iron Portcullis (`4x4`) + Crystal Corner Seals
  const gateBaseY = 18;
  b.stampWallSpan("hg-in-wall-dungeon", throneX - 3, gateBaseY - 2, 4); // 18..21, y=16..18 (flush left of portcullis!)
  b.stampKit("hg-dng-iron-portcullis", throneX + 1, gateBaseY - 3, {
    ignoreKeepClear: true,
  }); // 22..25, y=15..18
  b.stampWallSpan("hg-in-wall-dungeon", throneX + 5, gateBaseY - 2, 4); // 26..29, y=16..18 (flush right of portcullis!)
  b.stampKit(westVein, islandX0, gateBaseY - 2); // 15..17, y=16..18 seals west chasm rim
  b.stampKit(eastVein, islandX1 - 2, gateBaseY - 2); // 30..32, y=16..18 seals east chasm rim

  // Citadel Forecourt Sentinel Braziers & Vanguard Fallen Gear
  b.stampKit("hg-dng-blue-flame-brazier", throneX - 2, gateBaseY + 1); // 19..20, y=19..21
  b.stampKit("hg-dng-blue-flame-brazier", throneX + 6, gateBaseY + 1); // 27..28, y=19..21
  b.stampKit("hg-dng-fallen-hunter-gear", throneX, southVoidY0 - 3); // 21..23, y=24..25

  // 3. West Mana Crystal Mining Chamber & Outer Cavern Veins
  const dyJitter = seed === 1 ? 0 : rng() < 0.5 ? 0 : 1;
  b.stampKit(westVein, 2, 3);
  b.stampKit(westVein, 6, 2);
  b.stampKit(westVein, 4, 10 + dyJitter);
  b.stampKit("hg-dng-mining-ore-cart", 8, 11);
  b.stampKit(westVein, 3, 16);
  b.stampKit("hg-dng-mining-ore-cart", 7, 17);
  b.stampKit("hg-dng-blue-flame-brazier", westVoidX0 - 4, bridgeY - 3);
  b.stampKit(westVein, 4, bridgeY + 5);
  b.stampKit("hg-dng-fallen-hunter-gear", 8, bridgeY + 7);
  b.stampKit(westVein, 2, H - 5);

  // 4. East Blood-Mana Mining Chamber & Outer Cavern Veins
  const ex = eastVoidX0 + 3; // 36
  b.stampKit(eastVein, W - 9, 2);
  b.stampKit(eastVein, W - 5, 3);
  b.stampKit(eastVein, W - 7, 10 + dyJitter);
  b.stampKit("hg-dng-mining-ore-cart", ex + 1, 11);
  b.stampKit(eastVein, W - 6, 16);
  b.stampKit("hg-dng-mining-ore-cart", ex + 2, 17);
  b.stampKit("hg-dng-blue-flame-brazier", ex + 2, bridgeY - 3);
  b.stampKit(eastVein, W - 7, bridgeY + 5);
  b.stampKit("hg-dng-fallen-hunter-gear", ex + 1, bridgeY + 7);
  b.stampKit(eastVein, W - 5, H - 5);

  // 5. South Entrance Return Waystone Sanctum
  const wayY = southVoidY0 + 6; // y = 33 when H=40
  const wayX = ox(22); // 22..24
  b.stampKit("hg-dng-return-waystone", wayX, wayY);
  b.stampKit("hg-dng-blue-flame-brazier", wayX - 4, wayY);
  b.stampKit("hg-dng-blue-flame-brazier", wayX + 5, wayY);
  b.stampKit("hg-dng-rune-pillar-pair", ox(12), wayY - 1);
  b.stampKit("hg-dng-rune-pillar-pair", ox(32), wayY - 1);

  b.zones.push(
    {
      id: "boss_sanctum",
      name: "심연 군주 흑요석 왕좌 성소",
      rect: b.mapRect({ x: islandX0, y: 1, w: islandX1 - islandX0 + 1, h: gateBaseY }),
    },
    {
      id: "west_blue_mine",
      name: "청색 고순도 마정석 채굴 갱도",
      rect: b.mapRect({ x: 2, y: 9, w: westVoidX0 - 2, h: H - 15 }),
    },
    {
      id: "east_crimson_mine",
      name: "적색 혈마석 광맥 갱도",
      rect: b.mapRect({ x: ex, y: 9, w: W - ex - 2, h: H - 15 }),
    },
    {
      id: "waystone_entrance",
      name: "던전 귀환 비석 입구 광장",
      rect: b.mapRect({ x: 8, y: southVoidY0 + 3, w: W - 16, h: H - southVoidY0 - 4 }),
    },
  );

  return b.mapCell({ x: wayX + 1, y: Math.min(H - 2, wayY + 3) });
}

// ============================================================================
// Scene 3: `guild_awakening_hq` (44x34 default)
// Multi-Room Hunter Association HQ, Mana Awakening Chamber & S-Rank Vault
// ============================================================================
function composeGuildAwakeningHq(
  b: StageBoard,
  seed: number,
  rng: () => number,
): HunterGateCell {
  const { W, H } = b;

  // Even-aligned interior geometry so every `hg-in-wall-guild` segment is a multiple of 2 cols
  // (preserving intact steel pilasters & Hunter Crest banners on both sides of every 2-tile doorway!)
  const inX0 = 2;
  const inX1 = W - 3; // 41 when W=44 (interior width = 40)
  const midDivX = 2 * Math.floor(W / 4) - 2; // 20..21 when W=44 (NW width=18: 2..19, NE width=20: 22..41)
  const upperWallY = 15; // 3-row horizontal wall at y = 15..17
  const nwDoorX = inX0 + 8; // 10..11 (2-tile clean doorway into Mana Awakening Chamber!)
  const neDoorX = midDivX + 10; // 30..31 (2-tile clean doorway into S-Rank Vault & Healing Wing!)

  const eastWallY = 21; // 3-row horizontal wall at y = 21..23 separating Concourse (18..20) from Raid Briefing Suite
  const southDivX = midDivX + 2; // 22..23 vertical partition between Reception Hall (2..21) and Briefing Suite (24..41)
  const seDoorX = neDoorX; // 30..31 (2-tile clean doorway into Raid Briefing & Guildmaster Suite!)
  const mainExitX = nwDoorX; // 10..11 (2-tile South Lobby Entrance!)

  // 1. Paint gleaming white `hg-ter-guild-marble` floor & dark slate structural wall mass (`#`)
  const isSolidShell = (x: number, y: number): boolean => {
    if (x < inX0 || x > inX1) return true; // West (0..1) & East (W-2..W-1) perimeter structural walls
    if (y === H - 1 && !(x >= mainExitX && x < mainExitX + 2)) return true; // South frame with 2-tile entrance opening
    if (x >= midDivX && x < midDivX + 2 && y >= 0 && y < upperWallY) return true; // North rooms vertical divider
    if (x >= southDivX && x < southDivX + 2 && y >= eastWallY && y < H) return true; // South rooms vertical divider
    return false;
  };

  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const i = b.idx(b.mx(x), y);
      if (isSolidShell(x, y)) {
        b.lower[i] = b.terrainTile("hg-ter-abyss-slate", b.mx(x), y);
        b.occupied[i] = 1;
      } else {
        b.lower[i] = b.terrainTile("hg-ter-guild-marble", b.mx(x), y);
      }
    }
  }

  // 2. Stamp Architectural `hg-in-wall-guild` (4x3) Walls with Clean 2-Tile Doorway Openings!
  // North Perimeter Wall (y = 0..2): NW Chamber (2..19) + NE Vault (22..41)
  b.stampWallSpan("hg-in-wall-guild", inX0, 0, midDivX - inX0);
  b.stampWallSpan("hg-in-wall-guild", midDivX + 2, 0, inX1 - (midDivX + 2) + 1);

  // Central Horizontal Wall (y = 15..17) with NW Doorway (10..11) and NE Doorway (30..31)
  b.stampWallSpan("hg-in-wall-guild", inX0, upperWallY, nwDoorX - inX0); // 2..9 (8 cols)
  b.stampWallSpan(
    "hg-in-wall-guild",
    nwDoorX + 2,
    upperWallY,
    neDoorX - (nwDoorX + 2),
  ); // 12..29 (18 cols, seamlessly capping midDivX 20..21!)
  b.stampWallSpan(
    "hg-in-wall-guild",
    neDoorX + 2,
    upperWallY,
    inX1 - (neDoorX + 2) + 1,
  ); // 32..41 (10 cols)

  // East Wing Briefing Suite Wall (y = 21..23) with SE Doorway (30..31)
  b.stampWallSpan(
    "hg-in-wall-guild",
    southDivX + 2,
    eastWallY,
    seDoorX - (southDivX + 2),
  ); // 24..29 (6 cols)
  b.stampWallSpan(
    "hg-in-wall-guild",
    seDoorX + 2,
    eastWallY,
    inX1 - (seDoorX + 2) + 1,
  ); // 32..41 (10 cols)

  // Reserve all 2-tile doorway openings + approach pads without blocking Reception North Wall props
  b.reserveRect(nwDoorX, upperWallY - 2, 2, 7);
  b.reserveRect(neDoorX, upperWallY - 2, 2, 11); // spans concourse straight through seDoorX!
  b.reserveRect(mainExitX, H - 3, 2, 3);
  b.reserveRect(southDivX, upperWallY + 3, neDoorX - southDivX, 3); // East Wing Concourse walkway (22..29, 18..20)

  const shift = seed === 1 ? 0 : rng() < 0.5 ? 0 : 1;

  // 3. Room 1 (NW: x=2..19, y=3..14) — Mana Awakening & DPS Calibration Chamber
  b.stampKit("hg-in-mana-orb-chamber", nwDoorX - 1, 5); // (9..12, 5..8) centerpiece orb aligned with doorway!
  b.stampKit("hg-in-mana-refiner", inX0 + 1, 4); // (3..5, 4..6)
  b.stampKit("hg-in-mana-refiner", midDivX - 4, 4); // (16..18, 4..6)
  b.stampKit("hg-in-training-dps-dummy", inX0 + 1, 10); // (3..4, 10..12)
  b.stampKit("hg-in-training-dps-dummy", inX0 + 4, 10); // (6..7, 10..12)
  b.stampKit("hg-in-training-dps-dummy", midDivX - 4, 10); // (16..17, 10..12)

  // 4. Room 2 (NE: x=22..41, y=3..14) — S-Rank Artifact Vault & Medical Recovery Suite
  const vx0 = midDivX + 2; // 22
  b.stampKit("hg-in-artifact-glass-case", vx0 + 1, 4); // (23..26, 4..6)
  b.stampKit("hg-in-artifact-glass-case", vx0 + 7, 4); // (29..32, 4..6)
  b.stampKit("hg-in-artifact-glass-case", vx0 + 13, 4); // (35..38, 4..6)
  b.stampKit("hg-in-healing-pod", vx0 + 1, 10); // (23..25, 10..12)
  b.stampKit("hg-in-healing-pod", vx0 + 12, 10); // (34..36, 10..12)
  b.stampKit("hg-in-mana-refiner", vx0 + 16, 10); // (38..40, 10..12)

  // 5. Room 3 (SW: x=2..21, y=18..32) — Grand Reception, Hunter Quest Board & Raid Waiting Lounge
  b.stampKit("hg-in-quest-board", inX0 + 1, upperWallY + 3); // (3..6, 18..20)
  b.stampKit("hg-in-quest-board", nwDoorX + 5, upperWallY + 3); // (15..18, 18..20)
  b.stampKit("hg-in-reception-counter", inX0 + 1 + shift, upperWallY + 8); // (3..7, 23..25)
  b.stampKit("hg-prop-rank-board-kiosk", nwDoorX + 5, upperWallY + 8); // (15..17, 23..25)
  b.stampKit("hg-in-lounge-sofa-set", inX0 + 1, H - 5); // (3..6, 29..30)
  b.stampKit("hg-in-lounge-sofa-set", nwDoorX + 5, H - 5); // (15..18, 29..30)

  // 6. Room 4 (SE: x=24..41, y=24..32) — Raid Command Briefing & Guildmaster Suite
  const bx0 = southDivX + 2; // 24
  b.stampKit("hg-in-raid-holo-table", seDoorX - 1, eastWallY + 5); // (29..32, 26..28) hologram war table!
  b.stampKit("hg-in-guildmaster-desk", inX1 - 5, eastWallY + 4); // (36..39, 25..26) Guildmaster desk
  b.stampKit("hg-in-lounge-sofa-set", bx0 + 1, eastWallY + 4); // (25..28, 25..26)
  b.stampKit("hg-in-lounge-sofa-set", bx0 + 1, H - 4); // (25..28, 30..31)
  b.stampKit("hg-in-artifact-glass-case", inX1 - 5, H - 5); // (36..39, 29..31)

  b.zones.push(
    {
      id: "reception_quest_hall",
      name: "헌터 협회 접수처·토벌 의뢰 홀",
      rect: b.mapRect({ x: inX0, y: upperWallY + 3, w: southDivX - inX0, h: H - upperWallY - 4 }),
    },
    {
      id: "mana_awakening_chamber",
      name: "마력 각성 등급 심사·DPS 측정실",
      rect: b.mapRect({ x: inX0, y: 3, w: midDivX - inX0, h: upperWallY - 3 }),
    },
    {
      id: "srank_vault_medical",
      name: "S급 아티팩트 보관고·마나 재생 치료실",
      rect: b.mapRect({
        x: midDivX + 2,
        y: 3,
        w: inX1 - (midDivX + 2) + 1,
        h: upperWallY - 3,
      }),
    },
    {
      id: "raid_briefing_suite",
      name: "레드게이트 공격대 브리핑·길드마스터 집무실",
      rect: b.mapRect({
        x: bx0,
        y: eastWallY + 3,
        w: inX1 - bx0 + 1,
        h: H - eastWallY - 4,
      }),
    },
  );

  return b.mapCell({ x: mainExitX, y: H - 2 });
}

export function composeHunterGate(
  pal: HunterGatePalette,
  spec: HunterGateSpec,
): HunterGateResult;
export function composeHunterGate(
  spec: HunterGateSpec,
  pal: HunterGatePalette,
): HunterGateResult;
export function composeHunterGate(
  a: HunterGatePalette | HunterGateSpec,
  b: HunterGateSpec | HunterGatePalette,
): HunterGateResult {
  const [pal, spec] =
    typeof (a as HunterGatePalette).kit === "function"
      ? [a as HunterGatePalette, b as HunterGateSpec]
      : [b as HunterGatePalette, a as HunterGateSpec];

  const style: HunterGateStyle = HUNTER_GATE_STYLES.includes(spec.style)
    ? spec.style
    : "red_gate_outbreak";
  const def = HUNTER_GATE_DEFAULT_SIZE[style];
  const min = HUNTER_GATE_MIN_SIZE[style];
  const W = Math.max(min.w, Math.floor(spec.width ?? def.w));
  const H = Math.max(min.h, Math.floor(spec.height ?? def.h));
  const seed = (spec.seed ?? 1) | 0;
  const rng = mulberry(seed);
  const flipX = seed !== 1 && rng() < 0.5;

  const board = new StageBoard(W, H, pal, flipX);
  let start: HunterGateCell;
  if (style === "red_gate_outbreak") {
    start = composeRedGateOutbreak(board, seed, rng);
  } else if (style === "abyss_boss_raid") {
    start = composeAbyssBossRaid(board, seed, rng);
  } else {
    start = composeGuildAwakeningHq(board, seed, rng);
  }

  return {
    width: W,
    height: H,
    style,
    seed,
    lower: board.lower,
    upper: board.upper,
    buildings: board.buildings,
    props: board.props,
    zones: board.zones,
    start,
  };
}
