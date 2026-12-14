// project/occultZombieComposer.ts
// K-오컬트 퇴마 & 도심 격리 (occult_zombie) 단독 맵 작곡기 —
// 4x4 토로이달 심리스 지형((y%4)*4 + (x%4)) + 47-블롭 8방 오토타일(N=1, NE=2, E=4, SE=8, S=16, SW=32, W=64, NW=128) +
// 엄격한 2D 충돌 방지 스탬퍼(rows[ry].tiles -> lower, rows[ry].upperTiles -> upper).
import type { AutotileGroup, PassFlag, StructureKitDef, TilesetDef } from "./types";

export const OCCULT_ZOMBIE_STYLES = [
  "quarantine_district",
  "shaman_cursed_village",
  "hospital_shrine_interior",
] as const;

export type OccultZombieStyle = (typeof OCCULT_ZOMBIE_STYLES)[number];

export const OCCULT_ZOMBIE_STYLE_KO: Readonly<Record<OccultZombieStyle, string>> = {
  quarantine_district: "봉쇄된 한국 도심 감염 격리구역 (세광병원·우리마트·적벽돌빌라·검문소·대피소)",
  shaman_cursed_village: "산속 무당 신당·당산나무 굿판 저주 마을 (천지신당·폐사당·장승·봉인우물)",
  hospital_shrine_interior: "폐병원 수술실·영안실 & 비밀 신당·생존자 대피소 복합 실내",
};

export const OCCULT_ZOMBIE_MIN_SIZE: Readonly<Record<OccultZombieStyle, { readonly w: number; readonly h: number }>> = {
  quarantine_district: { w: 44, h: 36 },
  shaman_cursed_village: { w: 42, h: 34 },
  hospital_shrine_interior: { w: 40, h: 30 },
};

export const OCCULT_ZOMBIE_DEFAULT_SIZE: Readonly<Record<OccultZombieStyle, { readonly w: number; readonly h: number }>> = {
  quarantine_district: { w: 50, h: 40 },
  shaman_cursed_village: { w: 48, h: 38 },
  hospital_shrine_interior: { w: 44, h: 34 },
};

export interface OccultZombieCell {
  readonly x: number;
  readonly y: number;
}

export interface OccultZombieRect {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
}

export interface OccultZombiePlacedBuilding {
  readonly kit: string;
  readonly name: string;
  readonly rect: OccultZombieRect;
  readonly doors: readonly OccultZombieCell[];
  readonly access: readonly OccultZombieCell[];
}

export interface OccultZombieSpec {
  readonly width: number;
  readonly height: number;
  readonly style: OccultZombieStyle;
  readonly seed?: number;
}

export interface OccultZombieResult {
  readonly lower: number[];
  readonly upper: number[];
  readonly buildings: OccultZombiePlacedBuilding[];
  readonly start: OccultZombieCell;
  readonly props: { readonly kit: string; readonly x: number; readonly y: number }[];
}

export interface OccultZombieAutotilePalette {
  readonly variantMap: Readonly<Record<string, number>>;
  readonly bodies16?: readonly number[];
}

export interface OccultZombiePalette {
  readonly ground: Readonly<Record<string, number>>;
  readonly base4x4: Readonly<Record<string, readonly number[]>>;
  readonly autotiles: Readonly<Record<string, OccultZombieAutotilePalette>>;
  readonly kit: (id: string) => StructureKitDef | undefined;
  readonly isTilePassable: (tileId: number) => boolean;
}

const BUILDING_KO: Readonly<Record<string, string>> = {
  "oz-bgen-quarantine-trauma-hospital": "격리 권역응급의료센터 본관",
  "oz-bgen-barricaded-high-school": "봉쇄된 한국 고등학교 본관",
  "oz-bgen-civil-defense-bunker": "방재청사 지하방공호 통제소",
  "oz-bgen-skybridge-apartments": "격리 주상복합 트윈 오피스텔",
  "oz-bgen-sealed-police-precinct": "바리케이드 지방경찰청 기동대",
  "oz-bgen-virology-clock-institute": "구시가지 전염병 연구원",
  "oz-bld-abandoned-hospital": "폐쇄된 세광병원 본관",
  "oz-bld-shaman-shrine": "천지신당 무당 점집",
  "oz-bld-looted-mart": "약탈당한 우리마트",
  "oz-bld-old-redbrick-villa": "부적 봉인 적벽돌 다세대 빌라",
  "oz-bld-military-checkpoint": "군 방역 격리구역 검문소",
  "oz-bld-subway-shelter-entrance": "지하철 대피소 계단 입구",
  "oz-bld-decon-medical-tent": "야전 제독 방역 에어텐트",
};

export function occultZombiePaletteFromTileset(
  ts: Pick<TilesetDef, "tileGroups" | "structureKits"> & {
    readonly autotileGroups?: readonly AutotileGroup[];
    readonly passability?: readonly PassFlag[];
  },
): OccultZombiePalette {
  const ground: Record<string, number> = {};
  const base4x4: Record<string, readonly number[]> = {};

  for (const g of ts.tileGroups ?? []) {
    if ((g.role === "terrain" || g.role === "water") && g.tileIds.length >= 1) {
      const cleanId = g.id.startsWith("oz:") ? g.id.slice(3) : g.id;
      if (cleanId.startsWith("oz-ter-")) {
        ground[cleanId] = g.tileIds[0]!;
        if (g.tileIds.length === 16) {
          base4x4[cleanId] = g.tileIds;
        }
      }
    }
  }

  const kits = new Map<string, StructureKitDef>();
  for (const k of ts.structureKits ?? []) {
    kits.set(k.id, k);
    if (k.id.startsWith("oz-ter-") && k.width === 4 && k.height === 4 && !base4x4[k.id]) {
      const flat: number[] = [];
      for (let ry = 0; ry < 4; ry++) {
        for (let rx = 0; rx < 4; rx++) {
          flat.push(k.rows[ry]?.tiles[rx] ?? 0);
        }
      }
      if (flat.length === 16) {
        base4x4[k.id] = flat;
        ground[k.id] = flat[0]!;
      }
    }
  }

  const autotiles: Record<string, OccultZombieAutotilePalette> = {};
  for (const ag of ts.autotileGroups ?? []) {
    if (ag.id.startsWith("oz-at-")) {
      const b16 = ag.interiorVariants?.[0];
      autotiles[ag.id] = {
        variantMap: ag.variantMap,
        ...(b16 && b16.length === 16 ? { bodies16: b16 } : {}),
      };
    }
  }

  const pass = ts.passability;
  const isTilePassable = (tileId: number): boolean => {
    if (tileId < 0) return false;
    if (!pass || tileId >= pass.length) {
      // Fallback if passability array omitted: stagnant canal (81..96, 708..754) & walls (499..522) blocked
      if ((tileId >= 81 && tileId <= 96) || (tileId >= 708 && tileId <= 754)) return false;
      if (tileId >= 499 && tileId <= 522) return false;
      return true;
    }
    const p = pass[tileId];
    return Boolean(p && p.up && p.down && p.left && p.right);
  };

  return {
    ground,
    base4x4,
    autotiles,
    kit: (id: string) => kits.get(id) ?? kits.get(`oz-${id}`),
    isTilePassable,
  };
}

function mulberry32(seed: number): () => number {
  let a = (seed ^ 0x9e3779b9) >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

type SurfaceKind =
  | "void"
  | "asphalt"
  | "pave"
  | "earth"
  | "canal"
  | "ward"
  | "wood";

const SURFACE_TO_TERRAIN: Readonly<Record<Exclude<SurfaceKind, "void">, string>> = {
  asphalt: "oz-ter-alley-asphalt",
  pave: "oz-ter-quarantine-pave",
  earth: "oz-ter-shrine-earth",
  canal: "oz-ter-stagnant-canal",
  ward: "oz-ter-ward-tile",
  wood: "oz-ter-shrine-wood",
};

const SURFACE_TO_AUTOTILE: Readonly<Partial<Record<SurfaceKind, string>>> = {
  pave: "oz-at-pave-on-asphalt",
  earth: "oz-at-earth-on-asphalt",
  canal: "oz-at-canal-on-asphalt",
};

/**
 * 8-bit blob autotile bitmask matching occultZombieTileset.json:
 * N=1, NE=2(if N&E), E=4, SE=8(if S&E), S=16, SW=32(if S&W), W=64, NW=128(if N&W)
 */
function computeBlobMask8(
  W: number,
  H: number,
  surface: readonly SurfaceKind[],
  x: number,
  y: number,
  target: SurfaceKind,
): number {
  const same = (nx: number, ny: number): boolean => {
    if (nx < 0 || ny < 0 || nx >= W || ny >= H) return true;
    return surface[ny * W + nx] === target;
  };
  const n = same(x, y - 1);
  const e = same(x + 1, y);
  const s = same(x, y + 1);
  const w = same(x - 1, y);
  const ne = n && e && same(x + 1, y - 1);
  const se = s && e && same(x + 1, y + 1);
  const sw = s && w && same(x - 1, y + 1);
  const nw = n && w && same(x - 1, y - 1);

  return (
    (n ? 1 : 0) |
    (ne ? 2 : 0) |
    (e ? 4 : 0) |
    (se ? 8 : 0) |
    (s ? 16 : 0) |
    (sw ? 32 : 0) |
    (w ? 64 : 0) |
    (nw ? 128 : 0)
  );
}

class Stage {
  readonly W: number;
  readonly H: number;
  readonly surface: SurfaceKind[];
  readonly lower: number[];
  readonly upper: number[];
  readonly occupied: boolean[];
  readonly keepClear: boolean[];
  readonly buildings: OccultZombiePlacedBuilding[] = [];
  readonly props: { kit: string; x: number; y: number }[] = [];
  readonly rng: () => number;
  readonly flipX: boolean;

  constructor(
    w: number,
    h: number,
    readonly pal: OccultZombiePalette,
    readonly seed: number,
    initialSurface: SurfaceKind,
  ) {
    this.W = w;
    this.H = h;
    this.surface = new Array<SurfaceKind>(w * h).fill(initialSurface);
    this.lower = new Array<number>(w * h).fill(-1);
    this.upper = new Array<number>(w * h).fill(-1);
    this.occupied = new Array<boolean>(w * h).fill(false);
    this.keepClear = new Array<boolean>(w * h).fill(false);
    this.rng = mulberry32(seed);
    this.flipX = seed !== 1 && this.rng() < 0.5;
  }

  mx(x: number, w = 1): number {
    return this.flipX ? this.W - x - w : x;
  }

  mapCell(pt: OccultZombieCell): OccultZombieCell {
    return { x: this.mx(pt.x, 1), y: pt.y };
  }

  inBounds(x: number, y: number): boolean {
    return x >= 0 && y >= 0 && x < this.W && y < this.H;
  }

  idx(x: number, y: number): number {
    return y * this.W + x;
  }

  fillSurface(x0: number, y0: number, w: number, h: number, kind: SurfaceKind): void {
    const sx0 = this.mx(x0, w);
    for (let dy = 0; dy < h; dy++) {
      const y = y0 + dy;
      if (y < 0 || y >= this.H) continue;
      for (let dx = 0; dx < w; dx++) {
        const x = sx0 + dx;
        if (x < 0 || x >= this.W) continue;
        this.surface[this.idx(x, y)] = kind;
      }
    }
  }

  reserveClear(x0: number, y0: number, w: number, h: number): void {
    const sx0 = this.mx(x0, w);
    for (let dy = 0; dy < h; dy++) {
      for (let dx = 0; dx < w; dx++) {
        const x = sx0 + dx;
        const y = y0 + dy;
        if (this.inBounds(x, y)) {
          this.keepClear[this.idx(x, y)] = true;
        }
      }
    }
  }

  /**
   * Enforce a 1-tile `asphalt` transition collar wherever two different `on-asphalt`
   * autotiles (`pave`, `earth`, `canal`) would otherwise touch 8-directionally,
   * preventing baked asphalt corner halos.
   */
  enforceHaloFreeAutotileBuffers(): void {
    const isAt = (s: SurfaceKind): boolean => s === "pave" || s === "earth" || s === "canal";
    const toAsphalt: number[] = [];
    for (let y = 0; y < this.H; y++) {
      for (let x = 0; x < this.W; x++) {
        const s = this.surface[this.idx(x, y)]!;
        if (s !== "earth" && s !== "pave") continue;
        let touchesOther = false;
        for (let dy = -1; dy <= 1 && !touchesOther; dy++) {
          for (let dx = -1; dx <= 1; dx++) {
            if (dx === 0 && dy === 0) continue;
            const nx = x + dx;
            const ny = y + dy;
            if (!this.inBounds(nx, ny)) continue;
            const ns = this.surface[this.idx(nx, ny)]!;
            if (isAt(ns) && ns !== s) {
              touchesOther = true;
              break;
            }
          }
        }
        if (touchesOther) {
          toAsphalt.push(this.idx(x, y));
        }
      }
    }
    for (const i of toAsphalt) {
      this.surface[i] = "asphalt";
    }
  }

  terrainTileAt(terId: string, x: number, y: number): number {
    const b16 = this.pal.base4x4[terId];
    if (b16 && b16.length === 16) {
      return b16[(y % 4) * 4 + (x % 4)]!;
    }
    return this.pal.ground[terId] ?? 1;
  }

  bakeGroundLayer(): void {
    for (let y = 0; y < this.H; y++) {
      for (let x = 0; x < this.W; x++) {
        const i = this.idx(x, y);
        const s = this.surface[i]!;
        if (s === "void") {
          this.lower[i] = -1;
          continue;
        }
        const atId = SURFACE_TO_AUTOTILE[s];
        const at = atId ? this.pal.autotiles[atId] : undefined;
        if (at) {
          const mask = computeBlobMask8(this.W, this.H, this.surface, x, y, s);
          if (mask === 255 && at.bodies16 && at.bodies16.length === 16) {
            this.lower[i] = at.bodies16[(y % 4) * 4 + (x % 4)]!;
            continue;
          }
          const mapped = at.variantMap[String(mask)];
          if (mapped !== undefined) {
            this.lower[i] = mapped;
            continue;
          }
        }
        const terId = SURFACE_TO_TERRAIN[s];
        this.lower[i] = this.terrainTileAt(terId, x, y);
      }
    }
  }

  canPlace(
    x: number,
    y: number,
    w: number,
    h: number,
    opts?: { allowKeepClear?: boolean; pad?: number; requireLand?: boolean },
  ): boolean {
    const pad = opts?.pad ?? 0;
    if (x < 0 || y < 0 || x + w > this.W || y + h > this.H) return false;

    for (let dy = -pad; dy < h + pad; dy++) {
      for (let dx = -pad; dx < w + pad; dx++) {
        const gx = x + dx;
        const gy = y + dy;
        if (!this.inBounds(gx, gy)) continue;
        const i = this.idx(gx, gy);
        if (this.occupied[i]) return false;
        const insideFootprint = dx >= 0 && dx < w && dy >= 0 && dy < h;
        if (insideFootprint) {
          if (!opts?.allowKeepClear && this.keepClear[i]) return false;
          const surf = this.surface[i];
          if (surf === "void" || (opts?.requireLand !== false && surf === "canal")) return false;
        }
      }
    }
    return true;
  }

  /**
   * Stamp a structureKit at raw board coordinates (no flip applied).
   */
  private stampKitRaw(
    kitId: string,
    x: number,
    y: number,
    opts?: { asBuilding?: boolean; allowKeepClear?: boolean; pad?: number; recordProp?: boolean },
  ): boolean {
    const k = this.pal.kit(kitId);
    if (!k) return false;
    if (!this.canPlace(x, y, k.width, k.height, { allowKeepClear: opts?.allowKeepClear, pad: opts?.pad ?? 0 })) {
      return false;
    }

    for (let ry = 0; ry < k.height; ry++) {
      const row = k.rows[ry];
      if (!row) continue;
      for (let rx = 0; rx < k.width; rx++) {
        const gx = x + rx;
        const gy = y + ry;
        const i = this.idx(gx, gy);
        const lo = row.tiles[rx] ?? -1;
        const up = row.upperTiles?.[rx] ?? -1;
        if (lo >= 0) {
          this.lower[i] = lo;
        }
        if (up >= 0) {
          this.upper[i] = up;
        }
        this.occupied[i] = true;
      }
    }

    if (opts?.asBuilding) {
      const ent = (k.parts ?? []).find((p) => p.kind === "entrance");
      let doorDx = ent ? ent.dx : Math.floor(k.width / 2);
      const doorW = ent ? Math.max(1, ent.w) : 1;
      const doorDy = ent ? ent.dy : k.height - 1;
      if (!ent) {
        // If parts has no explicit entrance (e.g. military checkpoint where center cols 2..3 are open boom-gate lane),
        // pick a blocked bottom-row cell such as the guardhouse booth door at dx=1.
        const checkBlocked = (dx: number): boolean => !this.isWalkable(x + dx, y + doorDy);
        if (!checkBlocked(doorDx)) {
          for (let cand = 1; cand < k.width; cand++) {
            if (checkBlocked(cand)) {
              doorDx = cand;
              break;
            }
          }
        }
      }
      const doors: OccultZombieCell[] = [];
      const access: OccultZombieCell[] = [];
      for (let d = 0; d < doorW; d++) {
        const cx = x + doorDx + d;
        const cy = y + doorDy;
        doors.push({ x: cx, y: cy });
        if (this.inBounds(cx, cy + 1)) {
          access.push({ x: cx, y: cy + 1 });
          this.keepClear[this.idx(cx, cy + 1)] = true;
        }
        for (let py = cy + 1; py <= y + k.height + 1; py++) {
          if (this.inBounds(cx, py)) this.keepClear[this.idx(cx, py)] = true;
        }
      }
      this.buildings.push({
        kit: k.id,
        name: BUILDING_KO[k.id] ?? k.name ?? k.id,
        rect: { x, y, w: k.width, h: k.height },
        doors,
        access,
      });
    } else if (opts?.recordProp !== false) {
      this.props.push({ kit: k.id, x, y });
    }

    return true;
  }

  /**
   * Stamp a structureKit respecting BOTH `rows[ry].tiles[rx]` (lower) AND `rows[ry].upperTiles[rx]` (upper)
   * with strict 2D bounding-box collision prevention and optional stage mirror.
   */
  stampKit(
    kitId: string,
    x: number,
    y: number,
    opts?: { asBuilding?: boolean; allowKeepClear?: boolean; pad?: number; recordProp?: boolean },
  ): boolean {
    const k = this.pal.kit(kitId);
    if (!k) return false;
    return this.stampKitRaw(kitId, this.mx(x, k.width), y, opts);
  }

  stampBuildingChoice(
    candidates: readonly string[],
    x: number,
    y: number,
    shifts: readonly [number, number][] = [[0, 0], [-1, 0], [1, 0], [-2, 0], [0, -1], [0, 1]],
  ): string | undefined {
    for (const id of candidates) {
      for (const [sx, sy] of shifts) {
        if (this.stampKit(id, x + sx, y + sy, { asBuilding: true })) return id;
      }
    }
    return undefined;
  }

  /**
   * Stamp full 4x3 indoor wall kits (`oz-in-wall-hospital` or `oz-in-wall-shrine`) across a `0 mod 4` span
   * so horizontal wall runs never slice emergency exit signs, talismans, scrolls, or taenghwa paintings.
   */
  stampIndoorWallSpan(wallKitId: string, x0: number, y0: number, spanWidth: number): void {
    const k = this.pal.kit(wallKitId);
    if (!k || k.width !== 4 || k.height !== 3 || spanWidth <= 0) return;
    if (spanWidth % 4 !== 0) {
      throw new Error(`Indoor wall span (${wallKitId}) must be a multiple of 4 tiles, got ${spanWidth}`);
    }

    const sx0 = this.mx(x0, spanWidth);
    for (let cx = sx0; cx < sx0 + spanWidth; cx += 4) {
      for (let ry = 0; ry < 3; ry++) {
        for (let rx = 0; rx < 4; rx++) {
          const gx = cx + rx;
          const gy = y0 + ry;
          if (!this.inBounds(gx, gy)) continue;
          const i = this.idx(gx, gy);
          const lo = k.rows[ry]?.tiles[rx] ?? -1;
          const up = k.rows[ry]?.upperTiles?.[rx] ?? -1;
          if (lo >= 0) this.lower[i] = lo;
          if (up >= 0) this.upper[i] = up;
          this.occupied[i] = true;
        }
      }
      this.props.push({ kit: k.id, x: cx, y: y0 });
    }
  }

  isWalkable(x: number, y: number): boolean {
    if (!this.inBounds(x, y)) return false;
    const i = this.idx(x, y);
    const lo = this.lower[i] ?? -1;
    if (lo < 0 || !this.pal.isTilePassable(lo)) return false;
    const up = this.upper[i] ?? -1;
    if (up >= 0 && !this.pal.isTilePassable(up)) return false;
    return true;
  }

  reachableFrom(start: OccultZombieCell): Set<number> {
    const seen = new Set<number>();
    if (!this.isWalkable(start.x, start.y)) return seen;
    const startIdx = this.idx(start.x, start.y);
    seen.add(startIdx);
    const queue: OccultZombieCell[] = [start];
    while (queue.length > 0) {
      const cur = queue.pop()!;
      for (const [dx, dy] of [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ] as const) {
        const nx = cur.x + dx;
        const ny = cur.y + dy;
        if (!this.inBounds(nx, ny)) continue;
        const ni = this.idx(nx, ny);
        if (!seen.has(ni) && this.isWalkable(nx, ny)) {
          seen.add(ni);
          queue.push({ x: nx, y: ny });
        }
      }
    }
    return seen;
  }

  stampSafeProp(
    kitId: string,
    x: number,
    y: number,
    start: OccultZombieCell,
    mustReach: readonly OccultZombieCell[],
    opts?: { pad?: number },
  ): boolean {
    const k = this.pal.kit(kitId);
    if (!k) return false;
    const px = this.mx(x, k.width);
    if (!this.canPlace(px, y, k.width, k.height, { pad: opts?.pad ?? 0 })) return false;

    const prevLo: { i: number; v: number }[] = [];
    const prevUp: { i: number; v: number }[] = [];
    const prevOcc: { i: number; v: boolean }[] = [];
    for (let ry = 0; ry < k.height; ry++) {
      for (let rx = 0; rx < k.width; rx++) {
        const i = this.idx(px + rx, y + ry);
        prevLo.push({ i, v: this.lower[i]! });
        prevUp.push({ i, v: this.upper[i]! });
        prevOcc.push({ i, v: this.occupied[i]! });
      }
    }

    const ok = this.stampKitRaw(kitId, px, y, { pad: opts?.pad ?? 0 });
    if (!ok) return false;

    const seen = this.reachableFrom(start);
    const allOk =
      seen.has(this.idx(start.x, start.y)) &&
      mustReach.every((pt) => !this.inBounds(pt.x, pt.y) || seen.has(this.idx(pt.x, pt.y)));
    if (allOk) return true;

    for (const e of prevLo) this.lower[e.i] = e.v;
    for (const e of prevUp) this.upper[e.i] = e.v;
    for (const e of prevOcc) this.occupied[e.i] = e.v;
    this.props.pop();
    return false;
  }
}

// ============================================================================
// 1. QUARANTINE DISTRICT (`quarantine_district`, default 50x40)
// ============================================================================
function composeQuarantineDistrict(pal: OccultZombiePalette, W: number, H: number, seed: number): OccultZombieResult {
  const st = new Stage(W, H, pal, seed, "asphalt");
  const jitter = seed === 1 ? 1 : Math.floor(st.rng() * 3);
  const shiftX = seed === 1 ? 0 : Math.floor(st.rng() * 5) - 2;
  const shiftY = seed === 1 ? 0 : Math.floor(st.rng() * 3) - 1;
  const swapSouth = seed !== 1 && st.rng() < 0.5;

  // Main N-S Quarantine Boulevard (6 tiles wide) & E-W Cross Avenue (5 tiles wide)
  const rdX0 = Math.floor(W * 0.44) + shiftX; // 22 on W=50
  const rdW = 6;
  const rdX1 = rdX0 + rdW - 1; // 27 on W=50
  const rdY0 = Math.floor(H * 0.45) + shiftY; // 18 on H=40
  const rdH = 5;
  const rdY1 = rdY0 + rdH - 1; // 22 on H=40

  // 4 Urban Sidewalk Blocks (`oz-at-pave-on-asphalt`)
  // NW Block: Abandoned Sekwang Hospital Compound
  const nwX = 2;
  const nwY = 2;
  const nwW = rdX0 - nwX - 1; // 19 (x=2..20)
  const nwH = rdY0 - nwY - 1; // 15 (y=2..16)
  st.fillSurface(nwX, nwY, nwW, nwH, "pave");

  // NE Block: Split into Uri-Mart West Parcel + Wet Back-Alley + Sealed Red-Brick Villa East Parcel
  const neX = rdX1 + 2; // 29
  const neY = 2;
  const neTotalW = W - 2 - neX; // 19 (x=29..47)
  const neH = rdY0 - neY - 1; // 15 (y=2..16)
  const alleySplitW = Math.max(8, Math.floor((neTotalW - 2) / 2)); // 8 -> mart x=29..36, alley x=37..38, villa x=39..47
  st.fillSurface(neX, neY, alleySplitW + 1, neH, "pave"); // x=29..37
  st.fillSurface(neX + alleySplitW + 3, neY, neTotalW - alleySplitW - 3, neH, "pave"); // x=40..47 (alley at x=38..39)

  // SW Block: Sealed Villa Tenement & Sandbagged Subway Shelter Concourse
  const swX = 2;
  const swY = rdY1 + 2; // 24
  const swW = rdX0 - swX - 1; // 19 (x=2..20)
  const swH = H - 3 - swY; // 13 (y=24..36)
  st.fillSurface(swX, swY, swW, swH, "pave");

  // SE Block: Military Quarantine Checkpoint & Yellow Decon Medical Tent Triage Compound
  const seX = rdX1 + 2; // 29
  const seY = rdY1 + 2; // 24
  const seW = W - 2 - seX; // 19 (x=29..47)
  const seH = H - 3 - seY; // 13 (y=24..36)
  st.fillSurface(seX, seY, seW, seH, "pave");

  st.enforceHaloFreeAutotileBuffers();
  st.bakeGroundLayer();

  // Central Player Start at the Main Quarantine Crossroads
  const startLogical: OccultZombieCell = { x: rdX0 + 4, y: rdY0 + 2 }; // (26, 20)
  st.reserveClear(startLogical.x - 1, startLogical.y - 1, 3, 3);
  // Keep primary arterial spines walkable from north/south/east/west
  st.reserveClear(rdX0 + 4, 0, 2, H); // Clear 2-tile N-S checkpoint lane (x=26..27)
  st.reserveClear(0, rdY0 + 2, W, 2); // Clear 2-tile E-W avenue lane (y=20..21)
  const start = st.mapCell(startLogical);

  // --- Stamp Major Landmarks & Buildings (building-gen modular compounds first, compact fallbacks) ---
  const hospX = nwX + 2 + jitter;
  const hospY = nwY + 1;
  st.stampBuildingChoice(["oz-bgen-quarantine-trauma-hospital", "oz-bld-abandoned-hospital"], hospX, hospY);

  const martX = neX + 1;
  const martY = neY + 1;
  const placedNeCompound = st.stampBuildingChoice(["oz-bgen-skybridge-apartments"], martX + 1, martY);
  const villa1X = neX + alleySplitW + 4;
  const villa1Y = neY + 1 + jitter;
  if (!placedNeCompound) {
    st.stampKit("oz-f18-bld-shuttered-convenience", martX, martY + 1, { asBuilding: true });
    st.stampKit("oz-bld-old-redbrick-villa", villa1X, villa1Y, { asBuilding: true });
  }

  const villa2X = swX + 1;
  const villa2Y = swY + 1;
  const subX = swX + 11 + jitter;
  const subY = swY + 1;
  const swChoices = swapSouth
    ? ["oz-bgen-sealed-police-precinct", "oz-bgen-civil-defense-bunker"]
    : ["oz-bgen-barricaded-high-school"];
  if (!st.stampBuildingChoice(swChoices, villa2X + 1, villa2Y)) {
    st.stampKit("oz-bld-old-redbrick-villa", villa2X, villa2Y, { asBuilding: true });
    st.stampKit("oz-bld-subway-shelter-entrance", subX, subY, { asBuilding: true });
  }

  const milX = seX + 1;
  const milY = seY + 1;
  const tentX = seX + 10 + jitter;
  const tentY = seY + 1;
  const seChoices = swapSouth
    ? ["oz-bgen-barricaded-high-school", "oz-bgen-civil-defense-bunker"]
    : ["oz-bgen-sealed-police-precinct", "oz-bgen-civil-defense-bunker"];
  if (!st.stampBuildingChoice(seChoices, milX + 1, milY)) {
    st.stampKit("oz-f18-bld-barricaded-police-box", milX, milY, { asBuilding: true });
    st.stampKit("oz-f18-bld-fire-rescue-station", tentX, tentY, { asBuilding: true });
  }

  const mustReach: OccultZombieCell[] = [
    ...st.buildings.flatMap((b) => b.access),
    st.mapCell({ x: rdX0 + 4, y: 1 }),
    st.mapCell({ x: rdX0 + 4, y: H - 2 }),
    st.mapCell({ x: 1, y: rdY0 + 2 }),
    st.mapCell({ x: W - 2, y: rdY0 + 2 }),
  ];

  // --- Stamp Seamless Perimeter Fences, Jersey Razor-Wire Cordons, Vehicles & Props ---
  // Hospital compound chainlink perimeter (west & east sides + front cordon flanking hospital ambulance gate)
  st.stampSafeProp("oz-str-chainlink-fence-v", nwX, nwY + 1, start, mustReach);
  st.stampSafeProp("oz-str-chainlink-fence-v", nwX, nwY + 5, start, mustReach);
  st.stampSafeProp("oz-str-chainlink-fence-v", nwX, nwY + 9, start, mustReach);
  st.stampSafeProp("oz-str-chainlink-fence-v", nwX + nwW - 1, nwY + 1, start, mustReach);
  st.stampSafeProp("oz-str-chainlink-fence-v", nwX + nwW - 1, nwY + 5, start, mustReach);
  st.stampSafeProp("oz-str-chainlink-fence-h", nwX + 1, nwY + nwH - 2, start, mustReach);
  st.stampSafeProp("oz-str-chainlink-fence-h", nwX + nwW - 5, nwY + nwH - 2, start, mustReach);

  // SE Military Compound outer chainlink fence
  st.stampSafeProp("oz-str-chainlink-fence-v", seX + seW - 1, seY + 1, start, mustReach);
  st.stampSafeProp("oz-str-chainlink-fence-v", seX + seW - 1, seY + 5, start, mustReach);
  st.stampSafeProp("oz-str-chainlink-fence-h", seX + seW - 5, seY + seH - 2, start, mustReach);

  // SW Subway Shelter perimeter chainlink fence
  st.stampSafeProp("oz-str-chainlink-fence-v", swX + swW - 1, swY + 1, start, mustReach);
  st.stampSafeProp("oz-str-chainlink-fence-v", swX + swW - 1, swY + 5, start, mustReach);

  // Concrete Jersey Razor-Wire Quarantine Cordons (`oz-str-jersey-wire-wall-h`, 4x2)
  // North avenue blockade (leaves checkpoint lane x=rdX0+4..rdX0+5 open)
  st.stampSafeProp("oz-str-jersey-wire-wall-h", rdX0, 2, start, mustReach);
  // South avenue double blockade & perimeter quarantine line
  st.stampSafeProp("oz-str-jersey-wire-wall-h", rdX0, H - 5, start, mustReach);
  st.stampSafeProp("oz-str-jersey-wire-wall-h", swX + 6, H - 3, start, mustReach);
  st.stampSafeProp("oz-str-jersey-wire-wall-h", swX + 10, H - 3, start, mustReach);
  st.stampSafeProp("oz-str-jersey-wire-wall-h", seX + 2, H - 3, start, mustReach);
  st.stampSafeProp("oz-str-jersey-wire-wall-h", seX + 6, H - 3, start, mustReach);
  // West & East cross-avenue chicane barricades (leaving y=rdY0+2..rdY0+4 open)
  st.stampSafeProp("oz-str-jersey-wire-wall-h", 12, rdY0, start, mustReach);
  st.stampSafeProp("oz-str-chainlink-fence-h", neX + 12, rdY0, start, mustReach);

  // Emergency Vehicles (`oz-veh-quarantine-ambulance` 5x2, `oz-veh-police-barricade-car` 4x2)
  // 119 Quarantine Ambulance outside Sekwang Hospital gate + second ambulance by Decon Medical Tent
  st.stampSafeProp("oz-veh-quarantine-ambulance", nwX + 3, rdY0, start, mustReach);
  st.stampSafeProp("oz-veh-quarantine-ambulance", tentX, seY + 8, start, mustReach);
  // Police Cruiser Barricades at main boulevard & Uri-Mart intersection
  st.stampSafeProp("oz-veh-police-barricade-car", rdX0, rdY0 - 6, start, mustReach);
  st.stampSafeProp("oz-veh-police-barricade-car", neX + 2, rdY0, start, mustReach);
  st.stampSafeProp("oz-veh-police-barricade-car", rdX0, rdY1 + 5, start, mustReach);

  // Urban Outbreak Clutter: Toppled Mart Carts (`oz-prop-looted-carts-trash` 3x2) & Water Ration Stations (`oz-prop-emergency-water-station` 3x2)
  st.stampSafeProp("oz-prop-looted-carts-trash", martX, martY + 8, start, mustReach);
  st.stampSafeProp("oz-prop-looted-carts-trash", martX + 4, martY + 9, start, mustReach);
  st.stampSafeProp("oz-prop-looted-carts-trash", swX + 7, swY + 9, start, mustReach);
  st.stampSafeProp("oz-prop-looted-carts-trash", villa1X + 2, villa1Y + 9, start, mustReach);

  st.stampSafeProp("oz-prop-emergency-water-station", subX, subY + 7, start, mustReach);
  st.stampSafeProp("oz-prop-emergency-water-station", milX + 1, seY + 8, start, mustReach);
  st.stampSafeProp("oz-prop-emergency-water-station", hospX + 10, hospY + 8, start, mustReach);

  // Subtle occult crossover hint in the sealed red-brick villa parcel: shaman bamboo flags warning of a curse inside the quarantine zone
  st.stampSafeProp("oz-prop-shaman-bamboo-flags", neX + alleySplitW + 3, neY + 10, start, mustReach);

  return {
    lower: st.lower,
    upper: st.upper,
    buildings: st.buildings,
    start,
    props: st.props,
  };
}

// ============================================================================
// 2. SHAMAN CURSED VILLAGE (`shaman_cursed_village`, default 48x38)
// ============================================================================
function composeShamanCursedVillage(pal: OccultZombiePalette, W: number, H: number, seed: number): OccultZombieResult {
  // Base is `asphalt` (wet mountain slate road & stone drainage channel bed),
  // overlaid with organic stepped `earth` (`oz-at-earth-on-asphalt` -> `oz-ter-shrine-earth`) shrine grounds
  // and `canal` (`oz-at-canal-on-asphalt`) stagnant drainage ditches!
  const st = new Stage(W, H, pal, seed, "asphalt");
  const midShift = seed === 1 ? 0 : Math.floor(st.rng() * 5) - 2;
  const midX = Math.floor(W / 2) + midShift; // 24 on W=48
  const jitter = seed === 1 ? 1 : Math.floor(st.rng() * 3);
  const swapNorthBuildings = seed !== 1 && st.rng() < 0.5;
  const swapMidBuildings = seed !== 1 && st.rng() < 0.5;
  const eastLaneY = seed === 1 ? 24 : 22 + Math.floor(st.rng() * 4);
  const dangsanY = seed === 1 ? 12 : 11 + Math.floor(st.rng() * 3);

  // Fill sacred mountain sanctuary with `earth`, then sculpt organic mountain slate roads & stagnant drainage gullies
  st.fillSurface(2, 2, W - 4, H - 10, "earth");

  // Smooth rounded corner bevels on upper mountain sanctuary so it feels natural, not a boxy rectangle
  st.fillSurface(2, 2, 3, 2, "asphalt");
  st.fillSurface(W - 5, 2, 3, 2, "asphalt");

  // South approach mountain road (`asphalt`) leading into the village Jangseung gate (`y = H - 14 .. H - 1`)
  st.fillSurface(midX - 3, H - 13, 6, 13, "asphalt");

  // Winding asphalt lane along East Village Edge below the old red-brick villa (`x = W - 12 .. W - 1, y = eastLaneY .. H - 1`)
  st.fillSurface(W - 12, eastLaneY, 12, H - eastLaneY, "asphalt");

  // West stagnant gully culvert bed (`x = 1..6, y = 14..H-1`)
  st.fillSurface(1, 14, 5, H - 14, "asphalt");

  // Carve Stagnant Drainage Canals (`oz-at-canal-on-asphalt`) strictly inside the `asphalt` culvert beds
  // 1) West stagnant mountain stream & cursed drainage basin
  st.fillSurface(2, 16, 2, H - 19, "canal");
  st.fillSurface(3, H - 6, midX - 8, 3, "canal");
  // 2) East stagnant roadside drainage ditch
  st.fillSurface(midX + 5, H - 6, W - midX - 8, 3, "canal");

  // Guarantee >= 1-tile `asphalt` collar around all `canal` cells so zero halos ever occur
  st.enforceHaloFreeAutotileBuffers();
  st.bakeGroundLayer();

  // Player Start on the South Approach Road between the Jangseung Totem Gate
  const startLogical: OccultZombieCell = { x: midX, y: H - 5 };
  // Reserve narrow walkable arteries AROUND (not through!) the central Dangsan ritual mound,
  // giving the wide bunker side extra clearance so all 4 buildings always land cleanly.
  st.reserveClear(midX - 1, H - 14, 2, 13);
  st.reserveClear(swapMidBuildings ? midX - 8 : midX - 6, 13, 1, 12);
  st.reserveClear(swapMidBuildings ? midX + 6 : midX + 8, 13, 1, 12);
  const start = st.mapCell(startLogical);

  // --- Stamp K-Occult Buildings ---
  const shamanX = 8 + jitter;
  const shamanY = 3;
  const ancX = W - 16 - jitter;
  const ancY = 2;
  if (swapNorthBuildings) {
    st.stampBuildingChoice(["oz-bgen-virology-clock-institute", "oz-bld-shaman-shrine"], shamanX - 1, ancY);
    st.stampKit("oz-bld-shaman-shrine", ancX + 1, shamanY, { asBuilding: true });
  } else {
    st.stampKit("oz-bld-shaman-shrine", shamanX, shamanY, { asBuilding: true });
    st.stampBuildingChoice(["oz-bgen-virology-clock-institute", "oz-bld-shaman-shrine"], ancX - 2, ancY);
  }

  const villaX = W - 10;
  const villaY = 15;
  const bunkerShifts: readonly [number, number][] = [
    [0, 0], [1, 0], [-1, 0], [2, 0], [-2, 0], [0, 1], [0, -1], [0, 2], [-3, 0], [3, 0],
  ];
  if (swapMidBuildings) {
    st.stampKit("oz-bld-old-redbrick-villa", 6, villaY, { asBuilding: true });
    st.stampBuildingChoice(["oz-bgen-civil-defense-bunker", "oz-bld-subway-shelter-entrance"], W - 15, villaY, bunkerShifts);
  } else {
    st.stampKit("oz-bld-old-redbrick-villa", villaX, villaY, { asBuilding: true });
    st.stampBuildingChoice(["oz-bgen-civil-defense-bunker", "oz-bld-subway-shelter-entrance"], 6, 15, bunkerShifts);
  }

  const mustReach: OccultZombieCell[] = [
    ...st.buildings.flatMap((b) => b.access),
    st.mapCell({ x: midX, y: H - 2 }),
    st.mapCell({ x: midX, y: 11 }),
  ];

  // --- Stamp Giant Sacred Dangsan Trees, Gut Ritual Tables, Jangseung Totems, Cursed Wells & Bamboo Flags ---
  // HERO CENTERPIECE: Giant Sacred Dangsan Tree with 5-color Obangsaek ribbons (`oz-tree-sacred-dangsan`, 3x4)
  // + Outdoor Gut Exorcism Ritual Table (`oz-prop-exorcism-ritual-table`, 4x2) right before it!
  const dangsanX = midX - 1; // 23..25
  st.stampSafeProp("oz-tree-sacred-dangsan", dangsanX, dangsanY, start, mustReach);
  st.stampSafeProp("oz-prop-exorcism-ritual-table", midX - 2, dangsanY + 5, start, mustReach);

  // Flanking Shaman Bamboo Flag Poles & Lanterns (`oz-prop-shaman-bamboo-flags`, 2x4) framing the central gut ritual court
  st.stampSafeProp("oz-prop-shaman-bamboo-flags", midX - 6, dangsanY + 2, start, mustReach);
  st.stampSafeProp("oz-prop-shaman-bamboo-flags", midX + 5, dangsanY + 2, start, mustReach);

  // Shaman Shrine (`천지신당`) Forecourt Flags & Secondary Gut Offering Table
  st.stampSafeProp("oz-prop-shaman-bamboo-flags", shamanX - 3, shamanY + 2, start, mustReach);
  st.stampSafeProp("oz-prop-shaman-bamboo-flags", shamanX + 7, shamanY + 2, start, mustReach);
  st.stampSafeProp("oz-prop-exorcism-ritual-table", shamanX + 1, shamanY + 8, start, mustReach);

  // Forbidden Ancestral Shrine (`폐사당`) Bamboo Flags & Talisman-Sealed Cursed Wells (`oz-prop-talisman-sealed-well`, 3x3)
  st.stampSafeProp("oz-prop-shaman-bamboo-flags", ancX + 6, ancY + 1, start, mustReach);
  st.stampSafeProp("oz-prop-talisman-sealed-well", ancX + 2, ancY + 7, start, mustReach);
  st.stampSafeProp("oz-prop-talisman-sealed-well", 12, 22, start, mustReach);

  // Twin `천하대장군·지하여장군` Jangseung Guardian Totem Pairs (`oz-prop-jangseung-totem-pair`, 3x3)
  // Guarding the South Village Entrance & the Forbidden NE Ancestral Shrine path
  st.stampSafeProp("oz-prop-jangseung-totem-pair", midX - 7, H - 13, start, mustReach);
  st.stampSafeProp("oz-prop-jangseung-totem-pair", midX + 4, H - 13, start, mustReach);
  st.stampSafeProp("oz-prop-jangseung-totem-pair", ancX - 5, ancY + 2, start, mustReach);

  // Sacred Mountain Dangsan Grove framing the four corners of the cursed valley
  st.stampSafeProp("oz-tree-sacred-dangsan", 4, 4, start, mustReach);
  st.stampSafeProp("oz-tree-sacred-dangsan", W - 7, 4, start, mustReach);
  st.stampSafeProp("oz-tree-sacred-dangsan", 8, H - 13, start, mustReach);
  st.stampSafeProp("oz-tree-sacred-dangsan", midX + 9, H - 16, start, mustReach);

  // Village Edge Quarantine Police Barricade at the South Culvert Bridge
  st.stampSafeProp("oz-veh-police-barricade-car", midX + 4, H - 2, start, mustReach);
  st.stampSafeProp("oz-str-jersey-wire-wall-h", midX - 8, H - 2, start, mustReach);

  return {
    lower: st.lower,
    upper: st.upper,
    buildings: st.buildings,
    start,
    props: st.props,
  };
}

// ============================================================================
// 3. HOSPITAL & SHRINE INTERIOR (`hospital_shrine_interior`, default 44x34)
// ============================================================================
function composeHospitalShrineInterior(pal: OccultZombiePalette, W: number, H: number, seed: number): OccultZombieResult {
  const st = new Stage(W, H, pal, seed, "void");
  const jitter = seed === 1 ? 1 : Math.floor(st.rng() * 3);
  const shiftMidY = seed === 1 ? 0 : Math.floor(st.rng() * 3) - 1;

  // Architectural Multi-Wing Layout (default W=44, H=34):
  // - Symmetric outer void border: x=0 and x=43 on W=44, y=0 and y=H-1
  // - Both wings forced to exact `0 mod 4` widths (`5 x 4 = 20` on W=44) so EVERY `oz-in-wall-hospital`
  //   and `oz-in-wall-shrine` run uses full 4x3 kits with ZERO half-bay slicing!
  //   - West Wing (`oz-ter-ward-tile` + `oz-in-wall-hospital`): x = 1..20 (width 20)
  //   - Central Structural Wall Spine (2-tile void divider): x = 21..22
  //   - East Wing (`oz-ter-shrine-wood` + `oz-in-wall-shrine`): x = 23..42 (width 20)
  const wingBlocks = Math.max(4, Math.floor((W - 4) / 8)); // 5 on W=44 -> wingW = 20
  const westW = wingBlocks * 4;
  const eastW = wingBlocks * 4;
  const westX0 = Math.floor((W - (westW + 2 + eastW)) / 2); // 1 on W=44
  const splitX = westX0 + westW; // 21 on W=44 (x = 21..22)
  const eastX0 = splitX + 2; // 23 on W=44 (x = 23..42)

  const midWallY = Math.floor((H - 2) / 2) + shiftMidY; // 16 on H=34 (3-row partition wall at y=16..18)
  const roomBottomY = H - 2; // 32 on H=34 (floor runs y=4..15 and y=19..32)

  // Paint West Wing (`ward` = `oz-ter-ward-tile`) & East Wing (`wood` = `oz-ter-shrine-wood`)
  st.fillSurface(westX0, 1, westW, roomBottomY, "ward");
  st.fillSurface(eastX0, 1, eastW, roomBottomY, "wood");

  // Carve two clean 2-tile-tall horizontal doorway thresholds through the central wall spine (`x = splitX .. splitX + 1`):
  // 1) North Secret Hospital-to-Sanctum Passage (`y = 10..11`)
  const upperPassY = Math.min(midWallY - 4, 10);
  st.fillSurface(splitX, upperPassY, 1, 2, "ward");
  st.fillSurface(splitX + 1, upperPassY, 1, 2, "wood");

  // 2) South Main Hospital-to-Shelter Corridor (`y = 25..26`)
  const lowerPassY = Math.min(roomBottomY - 5, midWallY + 9);
  st.fillSurface(splitX, lowerPassY, 1, 2, "ward");
  st.fillSurface(splitX + 1, lowerPassY, 1, 2, "wood");

  st.bakeGroundLayer();

  // --- Stamp 3-Row North Exterior Walls (`y = 1..3`, 5x4 = 20 tiles each, 0 mod 4!) ---
  st.stampIndoorWallSpan("oz-in-wall-hospital", westX0, 1, westW);
  st.stampIndoorWallSpan("oz-in-wall-shrine", eastX0, 1, eastW);

  // --- Stamp 3-Row Mid-Wing Partition Walls (`y = midWallY .. midWallY + 2`) with 0-mod-4 Spans & 4-Tile Archway Openings! ---
  // West Hospital Partition: leftSpan = 8 (2x4), doorGap = 4 (x = 9..12), rightSpan = 8 (2x4)
  const doorGap = 4;
  const westLeftSpan = Math.max(4, Math.floor((westW - doorGap) / 8) * 4); // 8 on westW=20
  const westDoorX = westX0 + westLeftSpan; // 9 on W=44 (x = 9..12)
  const westRightSpan = westW - westLeftSpan - doorGap; // 8 on westW=20
  st.stampIndoorWallSpan("oz-in-wall-hospital", westX0, midWallY, westLeftSpan);
  st.stampIndoorWallSpan("oz-in-wall-hospital", westDoorX + doorGap, midWallY, westRightSpan);
  st.reserveClear(westDoorX, midWallY - 2, doorGap, 7);

  // East Shaman/Shelter Partition: leftSpan = 8 (2x4), doorGap = 4 (x = 31..34), rightSpan = 8 (2x4)
  const eastLeftSpan = Math.max(4, Math.floor((eastW - doorGap) / 8) * 4); // 8 on eastW=20
  const eastDoorX = eastX0 + eastLeftSpan; // 31 on W=44 (x = 31..34)
  const eastRightSpan = eastW - eastLeftSpan - doorGap; // 8 on eastW=20
  st.stampIndoorWallSpan("oz-in-wall-shrine", eastX0, midWallY, eastLeftSpan);
  st.stampIndoorWallSpan("oz-in-wall-shrine", eastDoorX + doorGap, midWallY, eastRightSpan);
  st.reserveClear(eastDoorX, midWallY - 2, doorGap, 7);

  // Reserve cross-wing passage corridors
  st.reserveClear(splitX - 1, upperPassY, 4, 2);
  st.reserveClear(splitX - 1, lowerPassY, 4, 2);

  // Start inside the South Emergency Ward Triage Hallway
  const startLogical: OccultZombieCell = { x: westDoorX + 1, y: lowerPassY };
  st.reserveClear(startLogical.x - 1, startLogical.y - 1, 3, 3);
  const start = st.mapCell(startLogical);

  const mustReach: OccultZombieCell[] = [
    st.mapCell({ x: westX0 + 2, y: Math.min(13, midWallY - 1) }), // NW Operating Room
    st.mapCell({ x: splitX - 2, y: upperPassY }), // NW Morgue -> Secret Sanctum door
    st.mapCell({ x: eastX0 + 2, y: upperPassY }), // NE Shaman Sanctum
    st.mapCell({ x: westDoorX + 1, y: midWallY + 3 }), // SW Hospital Ward
    st.mapCell({ x: eastDoorX + 1, y: midWallY + 3 }), // SE Survivor Shelter
    st.mapCell({ x: eastX0 + eastW - 3, y: roomBottomY - 1 }), // SE Shelter Corner
  ];

  // ==========================================================================
  // Room 1 (NW): Abandoned Operating Theater & Morgue (`y = 4 .. midWallY - 1`)
  // ==========================================================================
  // Chainlink security partition dividing Operating Theater (left) and Cold Morgue (right), leaving south walkway open
  const morgueDivX = westX0 + Math.min(10, westLeftSpan + 2); // 11 on W=44
  st.stampSafeProp("oz-str-chainlink-fence-v", morgueDivX, 4, start, mustReach);
  st.stampSafeProp("oz-str-chainlink-fence-v", morgueDivX, 8, start, mustReach);

  // Flush against north hospital wall (`y = 4`): Broken Med Cabinets (OR) + Twin Morgue Coolers (Morgue)
  st.stampSafeProp("oz-in-broken-med-cabinet", westX0 + 1, 4, start, mustReach);
  st.stampSafeProp("oz-in-broken-med-cabinet", westX0 + 6, 4, start, mustReach);
  st.stampSafeProp("oz-in-morgue-coolers", morgueDivX + 1, 4, start, mustReach);
  st.stampSafeProp("oz-in-morgue-coolers", morgueDivX + 5, 4, start, mustReach);

  // Centerpiece Operating Table & Surgical Lamp (`oz-in-operating-table-light`, 4x3) + Morgue Gurney (`oz-in-gurney-iv-stand`, 3x2)
  st.stampSafeProp("oz-in-operating-table-light", westX0 + 3 + jitter, 9, start, mustReach);
  st.stampSafeProp("oz-in-gurney-iv-stand", morgueDivX + 3, 9, start, mustReach);

  // ==========================================================================
  // Room 2 (SW): Abandoned Emergency Ward & Triage Corridor (`y = midWallY + 3 .. roomBottomY`)
  // ==========================================================================
  const southFloorY = midWallY + 3; // 19
  st.stampSafeProp("oz-in-broken-med-cabinet", westX0 + 1, southFloorY, start, mustReach);
  st.stampSafeProp("oz-in-morgue-coolers", westDoorX + doorGap + 2, southFloorY, start, mustReach);

  // Abandoned Trauma Gurneys & Secondary Operating Bay
  st.stampSafeProp("oz-in-gurney-iv-stand", westX0 + 1, southFloorY + 5, start, mustReach);
  st.stampSafeProp("oz-in-gurney-iv-stand", westX0 + 1, southFloorY + 9, start, mustReach);
  st.stampSafeProp("oz-in-operating-table-light", westDoorX + doorGap + 2, southFloorY + 9, start, mustReach);
  st.stampSafeProp("oz-prop-emergency-water-station", westX0 + 5, southFloorY + 10, start, mustReach);

  // ==========================================================================
  // Room 3 (NE): Secret Shaman Exorcism Sanctum (`y = 4 .. midWallY - 1`)
  // ==========================================================================
  // Flush against north shrine Taenghwa wall (`y = 4`): Main Shaman Altar (`5x3`) flanked by Cursed Jar Seal Cabinets (`3x3`)
  const altarX = eastX0 + Math.floor((eastW - 5) / 2); // 30 on W=44
  st.stampSafeProp("oz-in-shaman-main-altar", altarX, 4, start, mustReach);
  st.stampSafeProp("oz-in-cursed-jar-cabinet", eastX0 + 1, 4, start, mustReach);
  st.stampSafeProp("oz-in-cursed-jar-cabinet", eastX0 + eastW - 4, 4, start, mustReach);

  // Twin Talisman Crafting Desks (`oz-in-talisman-desk`, 3x2) + Ritual Offering Table (`oz-prop-exorcism-ritual-table`, 4x2)
  st.stampSafeProp("oz-in-talisman-desk", eastX0 + 2, 8, start, mustReach);
  st.stampSafeProp("oz-in-talisman-desk", eastX0 + eastW - 5, 8, start, mustReach);
  st.stampSafeProp("oz-prop-exorcism-ritual-table", altarX + 1, 11, start, mustReach);

  // ==========================================================================
  // Room 4 (SE): Survivor Subway Shelter Zone (`y = midWallY + 3 .. roomBottomY`)
  // ==========================================================================
  // Disaster Relief Pop-Up Tents (`oz-in-shelter-pop-tent`, 3x3)
  st.stampSafeProp("oz-in-shelter-pop-tent", eastX0 + 1, southFloorY, start, mustReach);
  st.stampSafeProp("oz-in-shelter-pop-tent", eastDoorX + doorGap, southFloorY, start, mustReach);
  st.stampSafeProp("oz-in-shelter-pop-tent", eastX0 + eastW - 4, southFloorY + 5, start, mustReach);
  st.stampSafeProp("oz-in-shelter-pop-tent", eastX0 + 1, southFloorY + 9, start, mustReach);

  // Survivor Situation Radio & Map Tables (`oz-in-survivor-radio-map`, 4x2)
  st.stampSafeProp("oz-in-survivor-radio-map", eastX0 + 3 + jitter, southFloorY + 5, start, mustReach);
  st.stampSafeProp("oz-in-survivor-radio-map", eastDoorX, southFloorY + 9, start, mustReach);

  // Bottled Water & Ramen Supply Stacks (`oz-in-supply-water-stack`, 3x2) + Emergency Ration Dispenser
  st.stampSafeProp("oz-in-supply-water-stack", eastX0 + eastW - 4, southFloorY, start, mustReach);
  st.stampSafeProp("oz-in-supply-water-stack", eastX0 + eastW - 4, southFloorY + 9, start, mustReach);
  st.stampSafeProp("oz-prop-emergency-water-station", eastDoorX + 2, southFloorY + 5, start, mustReach);

  return {
    lower: st.lower,
    upper: st.upper,
    buildings: st.buildings,
    start,
    props: st.props,
  };
}

export function composeOccultZombie(
  pal: OccultZombiePalette,
  spec: OccultZombieSpec,
): OccultZombieResult {
  const def = OCCULT_ZOMBIE_DEFAULT_SIZE[spec.style];
  const min = OCCULT_ZOMBIE_MIN_SIZE[spec.style];
  const W = Math.max(min.w, Math.floor(spec.width || def.w));
  const H = Math.max(min.h, Math.floor(spec.height || def.h));
  const seed = typeof spec.seed === "number" && Number.isFinite(spec.seed) ? Math.floor(spec.seed) : 1;

  switch (spec.style) {
    case "quarantine_district":
      return composeQuarantineDistrict(pal, W, H, seed);
    case "shaman_cursed_village":
      return composeShamanCursedVillage(pal, W, H, seed);
    case "hospital_shrine_interior":
      return composeHospitalShrineInterior(pal, W, H, seed);
  }
}
