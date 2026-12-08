// project/gothicManorComposer.ts
// 고딕 대저택 · 핏빛 예배당 공동묘지 · 추리 사건 대저택 실내 (gothic_manor Wave12 Carbon) 전용 결정론 구성기.
// 4x4 심리스 지형((y%4)*4 + (x%4) 위상) + 키트 lower/upper 동시 스탬프 + 엄격한 2D 점유 충돌 방지(겹침 0건).
import type { AutotileGroup, TilesetDef } from "./types";

export type GothicManorStyle =
  | "manor_estate"
  | "crimson_chapel_graveyard"
  | "detective_manor_interior";

export const GOTHIC_MANOR_STYLES: readonly GothicManorStyle[] = [
  "manor_estate",
  "crimson_chapel_graveyard",
  "detective_manor_interior",
] as const;

export const GOTHIC_MANOR_MIN_SIZE: Readonly<Record<GothicManorStyle, { readonly w: number; readonly h: number }>> = {
  manor_estate: { w: 46, h: 38 },
  crimson_chapel_graveyard: { w: 44, h: 36 },
  detective_manor_interior: { w: 40, h: 32 },
};

export const GOTHIC_MANOR_DEFAULT_SIZE: Readonly<Record<GothicManorStyle, { readonly w: number; readonly h: number }>> = {
  manor_estate: { w: 50, h: 40 },
  crimson_chapel_graveyard: { w: 48, h: 38 },
  detective_manor_interior: { w: 44, h: 34 },
};

export const GOTHIC_MANOR_STYLE_KO: Readonly<Record<GothicManorStyle, string>> = {
  manor_estate: "폭풍의 고딕 대저택 영지(주철 정문·가고일 핏빛 분수 광장·본관·종탑·유리온실·영구마차)",
  crimson_chapel_graveyard: "핏빛 스테인드글라스 예배당·계단식 공동묘지(귀족 영묘·통곡의 천사상·파헤친 무덤·고목)",
  detective_manor_interior: "살인사건 추리 대저택 실내(사건 현장 응접실·탐정 서재·대식당 파이프오르간·침실·비밀 지하묘 연구실)",
};

export interface GothicManorKit {
  readonly id: string;
  readonly width: number;
  readonly height: number;
  readonly rows: readonly { readonly tiles: readonly number[]; readonly upperTiles?: readonly number[] }[];
  readonly door?: { readonly dx: number; readonly dy: number; readonly w: number };
}

export interface GothicManorPalette {
  tile(piece: string): number;
  terrain4x4(id: string, x: number, y: number): number;
  kit(id: string): GothicManorKit | undefined;
}

export interface GothicManorCell {
  readonly x: number;
  readonly y: number;
}

export interface GothicManorBuilding {
  readonly name: string;
  readonly kit: string;
  readonly rect: { readonly x: number; readonly y: number; readonly w: number; readonly h: number };
  readonly doors: GothicManorCell[];
  readonly access: GothicManorCell[];
}

export interface GothicManorSpec {
  readonly width: number;
  readonly height: number;
  readonly style: GothicManorStyle;
  readonly seed?: number;
}

export interface GothicManorResult {
  readonly lower: number[];
  readonly upper: number[];
  readonly buildings: GothicManorBuilding[];
  readonly start: GothicManorCell;
  readonly props: { readonly kit: string; readonly x: number; readonly y: number }[];
  readonly notes: string[];
}

const BLD_NAME: Readonly<Record<string, string>> = {
  "gm-bgen-vampire-rose-manor": "뱀파이어 장미창 대저택",
  "gm-bgen-gargoyle-belfry-abbey": "가고일 종루 고딕 대수도원",
  "gm-bgen-wrought-crypt-cloister": "흑철 회랑 납골 성소",
  "gm-bgen-sanatorium-skybridge": "폐쇄된 고딕 요양원 쌍둥이 병동",
  "gm-bgen-bloodmoon-mausoleum-terrace": "혈월 언덕 대영묘 제단",
  "gm-w12-manor-main-wing": "폭풍의 고딕 대저택 본관",
  "gm-w12-crimson-chapel": "핏빛 스테인드글라스 고딕 예배당",
  "gm-w12-clock-belltower": "자정 괘종 종탑 별관",
  "gm-w12-family-mausoleum": "귀족 가문 석조 영묘",
  "gm-w12-conservatory-glass": "독초 유리 온실 별채",
  "gm-w12-caretaker-lodge": "묘지기 석조 오두막",
  "gm-ogv2-bld-mausoleum-crypt": "가고일 석조 납골묘당",
  "gm-ogv2-bld-gargoyle-chapel": "장미창 첨탑 예배당",
};

const fullKitId = (id: string): string => (id.startsWith("gm-") ? id : `gm-${id}`);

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

export function gothicManorPaletteFromTileset(
  tileset: Pick<TilesetDef, "tileGroups" | "structureKits"> & { readonly autotileGroups?: readonly AutotileGroup[] },
): GothicManorPalette {
  const tiles = new Map<string, number>();
  const terrains4x4 = new Map<string, readonly number[]>();

  for (const g of tileset.tileGroups ?? []) {
    const tids = g.tileIds ?? [];
    if (tids.length === 1) {
      tiles.set(g.id, tids[0]!);
      if (g.id.startsWith("gm:floor:")) {
        const short = g.id.slice("gm:floor:".length);
        tiles.set(short, tids[0]!);
        if (short.startsWith("gm-")) tiles.set(short.slice(3), tids[0]!);
      } else if (g.id.startsWith("gm:")) {
        tiles.set(g.id.slice(3), tids[0]!);
      }
    } else if (tids.length === 16 && g.id.startsWith("gm:gm-w12-ter-")) {
      const key = g.id.slice(3);
      terrains4x4.set(key, tids);
      terrains4x4.set(key.replace(/^gm-w12-ter-/, ""), tids);
    }
  }

  const kits = new Map<string, GothicManorKit>();
  for (const k of tileset.structureKits ?? []) {
    const ent = (k.parts ?? []).find((p) => p.kind === "entrance") as
      | { dx?: number; dy?: number; w?: number }
      | undefined;
    const def: GothicManorKit = {
      id: k.id,
      width: k.width,
      height: k.height,
      rows: k.rows,
      ...(ent && typeof ent.dx === "number"
        ? { door: { dx: ent.dx, dy: ent.dy ?? k.height - 1, w: ent.w ?? 1 } }
        : {}),
    };
    kits.set(k.id, def);
    if (k.id.startsWith("gm-w12-ter-") && k.width === 4 && k.height === 4 && !terrains4x4.has(k.id)) {
      const flat: number[] = [];
      for (const r of k.rows) {
        for (let rx = 0; rx < 4; rx++) flat.push(r.tiles[rx] ?? 0);
      }
      if (flat.length === 16) {
        terrains4x4.set(k.id, flat);
        terrains4x4.set(k.id.replace(/^gm-w12-ter-/, ""), flat);
      }
    }
  }

  return {
    tile: (piece) => tiles.get(piece) ?? tiles.get(`gm-${piece}`) ?? tiles.get(`gm:floor:${piece}`) ?? -1,
    terrain4x4: (id, x, y) => {
      const norm = id.startsWith("gm-w12-ter-") ? id : `gm-w12-ter-${id}`;
      const arr = terrains4x4.get(norm) ?? terrains4x4.get(id);
      if (!arr || arr.length < 16) return -1;
      const px = ((x % 4) + 4) % 4;
      const py = ((y % 4) + 4) % 4;
      return arr[py * 4 + px]!;
    },
    kit: (id) => kits.get(fullKitId(id)) ?? kits.get(id),
  };
}

type TerrainKind = "dead-lawn" | "cobble-dark" | "graveyard-soil" | "manor-parquet";
type CellUse = "lawn" | "cobble" | "soil" | "parquet" | "bld" | "prop" | "fence" | "wall" | "carpet";

interface Rect {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
}

class ManorBoard {
  readonly lower: number[];
  readonly upper: number[];
  readonly use: CellUse[];
  readonly occupied: boolean[];
  readonly roadReserved: boolean[];
  readonly buildings: GothicManorBuilding[] = [];
  readonly props: { kit: string; x: number; y: number }[] = [];
  readonly notes: string[] = [];

  constructor(
    readonly W: number,
    readonly H: number,
    readonly pal: GothicManorPalette,
    baseTerrain: TerrainKind,
  ) {
    if (this.pal.terrain4x4(baseTerrain, 0, 0) < 0) {
      throw new Error(`gothic_manor 4x4 지형 gm-w12-ter-${baseTerrain} 이 타일셋에 없습니다`);
    }
    this.lower = new Array<number>(W * H).fill(0);
    this.upper = new Array<number>(W * H).fill(-1);
    const initialUse: CellUse =
      baseTerrain === "manor-parquet"
        ? "parquet"
        : baseTerrain === "cobble-dark"
          ? "cobble"
          : baseTerrain === "graveyard-soil"
            ? "soil"
            : "lawn";
    this.use = new Array<CellUse>(W * H).fill(initialUse);
    this.occupied = new Array<boolean>(W * H).fill(false);
    this.roadReserved = new Array<boolean>(W * H).fill(false);

    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        this.lower[y * W + x] = this.terrainTile(baseTerrain, x, y);
      }
    }
  }

  inBounds(x: number, y: number): boolean {
    return x >= 0 && y >= 0 && x < this.W && y < this.H;
  }

  terrainTile(kind: TerrainKind, x: number, y: number): number {
    const t = this.pal.terrain4x4(kind, x, y);
    if (t >= 0) return t;
    return kind === "manor-parquet" ? this.pal.tile("gm-fl-parquet-a") : this.pal.tile("gm-ground-grass-a");
  }

  paintTerrain(r: Rect, kind: TerrainKind, reserveRoad = false): void {
    const nextUse: CellUse =
      kind === "manor-parquet"
        ? "parquet"
        : kind === "cobble-dark"
          ? "cobble"
          : kind === "graveyard-soil"
            ? "soil"
            : "lawn";
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        if (!this.inBounds(x, y)) continue;
        const i = y * this.W + x;
        if (this.occupied[i]) continue;
        this.lower[i] = this.terrainTile(kind, x, y);
        this.use[i] = nextUse;
        if (reserveRoad) this.roadReserved[i] = true;
      }
    }
  }

  reserve(r: Rect): void {
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        if (this.inBounds(x, y)) this.roadReserved[y * this.W + x] = true;
      }
    }
  }

  canOccupy(r: Rect, margin = 0, ignoreRoadReserve = false): boolean {
    if (r.x < 0 || r.y < 0 || r.x + r.w > this.W || r.y + r.h > this.H) return false;
    for (let y = r.y - margin; y < r.y + r.h + margin; y++) {
      for (let x = r.x - margin; x < r.x + r.w + margin; x++) {
        if (!this.inBounds(x, y)) continue;
        const inside = x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h;
        const i = y * this.W + x;
        if (this.occupied[i]) return false;
        if (inside && !ignoreRoadReserve && this.roadReserved[i]) return false;
      }
    }
    return true;
  }

  stampKit(
    kitId: string,
    x: number,
    y: number,
    use: CellUse,
    opts: { margin?: number; ignoreRoadReserve?: boolean; recordProp?: boolean } = {},
  ): GothicManorKit | undefined {
    const kit = this.pal.kit(kitId);
    if (!kit) return undefined;
    const margin = opts.margin ?? 0;
    const ignoreRoad = opts.ignoreRoadReserve ?? true;
    if (!this.canOccupy({ x, y, w: kit.width, h: kit.height }, margin, ignoreRoad)) {
      return undefined;
    }
    for (let ry = 0; ry < kit.height; ry++) {
      const row = kit.rows[ry];
      if (!row) continue;
      for (let rx = 0; rx < kit.width; rx++) {
        const X = x + rx;
        const Y = y + ry;
        const i = Y * this.W + X;
        const lo = row.tiles[rx] ?? -1;
        const up = row.upperTiles?.[rx] ?? -1;
        if (lo >= 0) {
          this.lower[i] = lo;
          if (up < 0) this.upper[i] = -1;
        }
        if (up >= 0) {
          this.upper[i] = up;
        }
        this.occupied[i] = true;
        this.use[i] = use;
      }
    }
    if (opts.recordProp) {
      this.props.push({ kit: kit.id, x, y });
    }
    return kit;
  }

  /**
   * Stamp left & right gargoyle stone piers + swung-open iron gate leaves (dx=0..1 and dx=4..5)
   * of gm-w12-wrought-iron-gate (6x4), leaving a 100% open, passable 2-tile cobble carriageway at dx=2..3!
   */
  stampOpenWroughtGate(x: number, y: number): boolean {
    const kit = this.pal.kit("gm-w12-wrought-iron-gate");
    if (!kit || kit.width !== 6 || kit.height !== 4) return false;
    if (
      !this.canOccupy({ x, y, w: 2, h: 4 }, 0, true) ||
      !this.canOccupy({ x: x + 4, y, w: 2, h: 4 }, 0, true)
    ) {
      return false;
    }
    for (let ry = 0; ry < 4; ry++) {
      const row = kit.rows[ry]!;
      for (const rx of [0, 1, 4, 5]) {
        const i = (y + ry) * this.W + (x + rx);
        const lo = row.tiles[rx] ?? -1;
        const up = row.upperTiles?.[rx] ?? -1;
        if (lo >= 0) {
          this.lower[i] = lo;
          if (up < 0) this.upper[i] = -1;
        }
        if (up >= 0) {
          this.upper[i] = up;
        }
        this.occupied[i] = true;
        this.use[i] = "fence";
      }
    }
    // Ensure center 2-tile carriageway (dx=2..3) is paved dark cobble & reserved passable road
    this.paintTerrain({ x: x + 2, y, w: 2, h: 4 }, "cobble-dark", true);
    this.props.push({ kit: kit.id, x, y });
    return true;
  }

  /** Stamp an even-width run (2, 4, 6...) of gm-w12-stone-iron-fence-h so every bay terminates on a stone half-post. */
  stampHorizontalFenceRun(x: number, y: number, width: number): void {
    const fh = this.pal.kit("gm-w12-stone-iron-fence-h");
    if (!fh || width <= 0) return;
    let curX = x;
    let rem = width;
    while (rem > 0) {
      const w = rem >= 4 ? 4 : Math.min(2, rem);
      if (this.canOccupy({ x: curX, y, w, h: 2 }, 0, true)) {
        for (let ry = 0; ry < 2; ry++) {
          const row = fh.rows[ry]!;
          for (let rx = 0; rx < w; rx++) {
            const i = (y + ry) * this.W + (curX + rx);
            const lo = row.tiles[rx] ?? -1;
            const up = row.upperTiles?.[rx] ?? -1;
            if (lo >= 0) {
              this.lower[i] = lo;
              if (up < 0) this.upper[i] = -1;
            }
            if (up >= 0) this.upper[i] = up;
            this.occupied[i] = true;
            this.use[i] = "fence";
          }
        }
      }
      curX += w;
      rem -= w;
    }
  }

  /** Stamp a 1x2 carved Gothic stone fence post (dy=0 cap + dy=3 solid base from gm-w12-stone-iron-fence-v). */
  stampFencePier(x: number, y: number, solidTopRail = false): void {
    const fv = this.pal.kit("gm-w12-stone-iron-fence-v");
    if (!fv || !this.canOccupy({ x, y, w: 1, h: 2 }, 0, true)) return;
    const topTile = fv.rows[solidTopRail ? 2 : 0]?.upperTiles?.[0] ?? -1;
    const botTile = fv.rows[3]?.upperTiles?.[0] ?? -1;
    const iTop = y * this.W + x;
    const iBot = (y + 1) * this.W + x;
    if (topTile >= 0) {
      this.upper[iTop] = topTile;
      this.occupied[iTop] = true;
      this.use[iTop] = "fence";
    }
    if (botTile >= 0) {
      this.upper[iBot] = botTile;
      this.occupied[iBot] = true;
      this.use[iBot] = "fence";
    }
  }

  /** Stamp a standalone horizontal retaining fence capped on BOTH left and right ends by 1x2 Gothic stone piers. */
  stampCappedHorizontalFence(x: number, y: number, innerEvenWidth: number): void {
    if (!this.canOccupy({ x, y, w: innerEvenWidth + 2, h: 2 }, 0, false)) return;
    this.stampFencePier(x, y, false);
    this.stampHorizontalFenceRun(x + 1, y, innerEvenWidth);
    this.stampFencePier(x + 1 + innerEvenWidth, y, false);
  }

  /**
   * Build a 100% sealed, pier-to-pier stone-iron perimeter enclosure around [westX..eastX] x [1..fenceSouthY+1]
   * with an open 2-tile carriageway gate at (gateX..gateX+5, gateY..gateY+3).
   */
  stampSealedEstatePerimeter(westX: number, eastX: number, gateX: number, gateY: number): void {
    const fv = this.pal.kit("gm-w12-stone-iron-fence-v");
    if (!fv) return;
    const fenceSouthY = gateY + 2;

    // 1. North corner stone piers + continuous North horizontal fence run
    this.stampFencePier(westX, 1, false);
    this.stampFencePier(eastX, 1, false);
    this.stampHorizontalFenceRun(westX + 1, 1, eastX - westX - 1);

    // 2. Continuous solid vertical iron-stone rails (dy=1,2 — zero gaps, 100% solid!) along westX & eastX
    for (let y = 3; y <= fenceSouthY - 1; y++) {
      const railRow = (y - 3) % 3 === 0 ? 1 : 2;
      const tid = fv.rows[railRow]?.upperTiles?.[0] ?? -1;
      if (tid < 0) continue;
      for (const x of [westX, eastX]) {
        if (!this.inBounds(x, y)) continue;
        const i = y * this.W + x;
        if (this.occupied[i]) continue;
        this.upper[i] = tid;
        this.occupied[i] = true;
        this.use[i] = "fence";
      }
    }

    // 3. South corner stone piers seamlessly joined to the vertical iron rails above (solidTopRail = true)
    this.stampFencePier(westX, fenceSouthY, true);
    this.stampFencePier(eastX, fenceSouthY, true);

    // 4. Open 2-tile carriageway Wrought-Iron Gate + continuous South-West & South-East fence runs
    this.stampOpenWroughtGate(gateX, gateY);
    this.stampHorizontalFenceRun(westX + 1, fenceSouthY, gateX - (westX + 1));
    this.stampHorizontalFenceRun(gateX + 6, fenceSouthY, eastX - (gateX + 6));
  }

  placeBuilding(
    kitId: string,
    x: number,
    y: number,
    connectToY?: number,
    paveKind: TerrainKind = "cobble-dark",
  ): boolean {
    const kit = this.stampKit(kitId, x, y, "bld", { margin: 0, ignoreRoadReserve: true, recordProp: false });
    if (!kit) return false;
    const doorDx = kit.door?.dx ?? Math.floor(kit.width / 2);
    const doorDy = kit.door?.dy ?? kit.height - 1;
    const doorW = kit.door?.w ?? 1;
    const doors: GothicManorCell[] = [];
    const access: GothicManorCell[] = [];
    for (let k = 0; k < doorW; k++) {
      const dx = x + doorDx + k;
      doors.push({ x: dx, y: y + doorDy });
      access.push({ x: dx, y: y + doorDy + 1 });
    }
    // Pave full-width building apron + reserve clear entry south of door
    this.paintTerrain({ x, y: y + kit.height, w: kit.width, h: 2 }, paveKind, false);
    this.reserve({ x: doors[0]!.x - 1, y: y + doorDy + 1, w: doorW + 2, h: Math.max(2, kit.height - doorDy + 1) });
    if (connectToY !== undefined) {
      const y0 = Math.min(y + kit.height, connectToY);
      const y1 = Math.max(y + kit.height, connectToY);
      this.paintTerrain({ x: doors[0]!.x, y: y0, w: Math.max(2, doorW), h: y1 - y0 + 1 }, paveKind, true);
    }
    this.buildings.push({
      name: BLD_NAME[kit.id] ?? kit.id,
      kit: kit.id,
      rect: { x, y, w: kit.width, h: kit.height },
      doors,
      access,
    });
    return true;
  }

  placeBuildingChoice(
    kitIds: readonly string[],
    x: number,
    y: number,
    connectToY?: number,
    paveKind: TerrainKind = "cobble-dark",
  ): string | undefined {
    for (const id of kitIds) {
      for (const [sx, sy] of [[0, 0], [0, -1], [-1, 0], [1, 0], [-2, -1]] as const) {
        if (this.placeBuilding(id, x + sx, y + sy, connectToY, paveKind)) return id;
      }
    }
    return undefined;
  }

  placeProp(
    kitId: string,
    x: number,
    y: number,
    opts: { margin?: number; ignoreRoadReserve?: boolean } = {},
  ): boolean {
    return Boolean(
      this.stampKit(kitId, x, y, "prop", {
        margin: opts.margin ?? 0,
        ignoreRoadReserve: opts.ignoreRoadReserve ?? false,
        recordProp: true,
      }),
    );
  }

  /** Stamp wall-mounted props (portraits, triptychs) onto upper directly over lower-layer wainscoted walls. */
  hangOnWall(kitId: string, x: number, y: number): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    if (x < 0 || y < 0 || x + kit.width > this.W || y + kit.height > this.H) return false;
    for (let ry = 0; ry < kit.height; ry++) {
      for (let rx = 0; rx < kit.width; rx++) {
        const i = (y + ry) * this.W + (x + rx);
        if (this.use[i] !== "wall" || this.upper[i] !== -1) return false;
      }
    }
    for (let ry = 0; ry < kit.height; ry++) {
      const row = kit.rows[ry]!;
      for (let rx = 0; rx < kit.width; rx++) {
        const up = row.upperTiles?.[rx] ?? -1;
        if (up >= 0) {
          this.upper[(y + ry) * this.W + (x + rx)] = up;
        }
      }
    }
    this.props.push({ kit: kit.id, x, y });
    return true;
  }

  /** Stamp horizontal segments of gm-w12-in-wall-wainscot (4x3) with strict collision prevention. */
  stampWainscotWallSegment(x: number, y: number, width: number): void {
    const kit = this.pal.kit("gm-w12-in-wall-wainscot");
    if (!kit || width <= 0) return;
    let curX = x;
    let rem = width;
    while (rem > 0) {
      const w = rem >= 4 ? 4 : rem;
      if (this.canOccupy({ x: curX, y, w, h: kit.height }, 0, true)) {
        for (let ry = 0; ry < kit.height; ry++) {
          const row = kit.rows[ry]!;
          for (let rx = 0; rx < w; rx++) {
            const i = (y + ry) * this.W + (curX + rx);
            const lo = row.tiles[rx] ?? -1;
            if (lo >= 0) {
              this.lower[i] = lo;
              this.upper[i] = -1;
            }
            this.occupied[i] = true;
            this.use[i] = "wall";
          }
        }
      }
      curX += w;
      rem -= w;
    }
  }

  /** Place a single upper-layer oak wall cap tile (gm-wm-w / gm-wm-e / gm-wm-s / corners) on parquet floor. */
  placeUpperWallTile(x: number, y: number, tileId: number): void {
    if (!this.inBounds(x, y) || tileId < 0) return;
    const i = y * this.W + x;
    if (this.occupied[i]) return;
    this.upper[i] = tileId;
    this.occupied[i] = true;
    this.use[i] = "wall";
  }
}

function buildManorEstate(b: ManorBoard, rng: () => number): GothicManorCell {
  const { W, H } = b;
  const flip = rng() < 0.5;
  const cx = Math.floor(W / 2); // 25 on 50x40
  const gateX = cx - 3; // 22..27 (open carriageway at 24..25)
  const gateY = H - 6; // 34..37 on H=40
  const fenceSouthY = gateY + 2; // 36..37
  // Ensure even fence span on both sides of gate: gateX - (westX + 1) = 20, eastX - (gateX + 6) = 20 on W=50
  const halfFence = Math.max(16, Math.floor((Math.min(gateX - 1, W - 2 - (gateX + 6))) / 2) * 2);
  const westX = gateX - 1 - halfFence; // 1 on W=50
  const eastX = gateX + 6 + halfFence; // 48 on W=50

  // 1. Cobble avenues, central gargoyle fountain plaza, manor forecourt & carriage bay
  const plazaTop = 16;
  const plazaBot = 26;
  const driveY = 24;
  // South processional approach from map south edge through open wrought-iron carriageway into central plaza
  b.paintTerrain({ x: gateX + 1, y: plazaBot, w: 4, h: H - plazaBot }, "cobble-dark", true);
  // Central Gargoyle Blood Fountain Plaza
  b.paintTerrain({ x: cx - 8, y: plazaTop, w: 16, h: plazaBot - plazaTop + 1 }, "cobble-dark", false);
  b.reserve({ x: cx - 4, y: plazaTop + 1, w: 8, h: 2 });
  b.reserve({ x: cx - 4, y: plazaBot - 2, w: 8, h: 3 });
  b.reserve({ x: cx - 5, y: plazaTop + 2, w: 2, h: 7 });
  b.reserve({ x: cx + 3, y: plazaTop + 2, w: 2, h: 7 });

  // Upper Manor Forecourt Terrace
  b.paintTerrain({ x: cx - 7, y: 12, w: 14, h: 5 }, "cobble-dark", false);
  b.reserve({ x: cx - 2, y: 12, w: 4, h: 5 });
  // East-West Carriage Drive
  b.paintTerrain({ x: westX + 4, y: driveY, w: eastX - westX - 7, h: 3 }, "cobble-dark", true);
  // Expanded Victorian Hearse Carriage Bay (SE or SW plaza shoulder by seed)
  b.paintTerrain({ x: flip ? cx - 14 : cx + 4, y: driveY, w: 11, h: 5 }, "cobble-dark", false);
  // Subtle graveyard soil garden beds under rose parterres & cursed well yard
  b.paintTerrain({ x: westX + 4, y: 29, w: 12, h: 6 }, "graveyard-soil", false);
  b.paintTerrain({ x: eastX - 13, y: 29, w: 10, h: 6 }, "graveyard-soil", false);
  b.paintTerrain({ x: flip ? eastX - 11 : westX + 8, y: 29, w: 5, h: 4 }, "cobble-dark", false);

  // 2. Sealed Pier-to-Pier Stone-Iron Perimeter Enclosure + Open 2-Tile Wrought-Iron Carriageway Gate
  b.stampSealedEstatePerimeter(westX, eastX, gateX, gateY);

  // 3. Grand Estate Buildings (building-gen rose manor centerpiece first, legacy wing fallback; seed swaps side wings)
  const placedManor = b.placeBuildingChoice(["gm-bgen-vampire-rose-manor"], cx - 8, 3, 16, "cobble-dark");
  if (!placedManor) {
    b.placeBuilding("gm-w12-manor-main-wing", cx - 5, 4, 16, "cobble-dark");
    b.placeBuilding("gm-w12-clock-belltower", flip ? cx + 7 : cx - 12, 3, 15, "cobble-dark");
    b.paintTerrain({ x: flip ? cx + 6 : cx - 11, y: 14, w: 5, h: 3 }, "cobble-dark", true);
    b.placeBuilding("gm-ogv2-bld-mausoleum-crypt", flip ? cx - 12 : cx + 8, 5, 15, "cobble-dark");
    b.paintTerrain({ x: flip ? cx - 11 : cx + 6, y: 14, w: 5, h: 3 }, "cobble-dark", true);
  } else {
    b.placeBuilding("gm-ogv2-bld-mausoleum-crypt", flip ? westX + 3 : cx + 10, 5, 15, "cobble-dark");
  }
  const altWing = rng() < 0.5
    ? ["gm-w12-conservatory-glass", "gm-bgen-wrought-crypt-cloister"]
    : ["gm-bgen-wrought-crypt-cloister", "gm-w12-conservatory-glass"];
  if (flip) {
    b.placeBuilding("gm-w12-caretaker-lodge", westX + 3, 15, driveY, "cobble-dark");
    b.placeBuildingChoice(altWing, eastX - 11, 14, driveY, "cobble-dark");
  } else {
    b.placeBuildingChoice(altWing, westX + 3, 14, driveY, "cobble-dark");
    b.placeBuilding("gm-w12-caretaker-lodge", eastX - 8, 15, driveY, "cobble-dark");
  }

  // 4. Centerpiece Fountain, Parked Victorian Hearse Carriage, Cursed Well & Symmetrical Props
  b.placeProp("gm-w12-gargoyle-fountain", cx - 2, plazaTop + 3, { ignoreRoadReserve: true });
  b.placeProp("gm-w12-hearse-carriage", flip ? cx - 11 : cx + 5, driveY + 2, { ignoreRoadReserve: true });
  b.placeProp("gm-w12-courtyard-well-cursed", flip ? eastX - 10 : westX + 9, 29, { ignoreRoadReserve: true });

  // Gargoyle sentinel plinths flanking the south entrance avenue & upper forecourt
  b.placeProp("gm-w12-gargoyle-plinth", gateX - 2, gateY - 4, { ignoreRoadReserve: true });
  b.placeProp("gm-w12-gargoyle-plinth", gateX + 6, gateY - 4, { ignoreRoadReserve: true });

  // Withered stone benches & urns overlooking the fountain plaza
  b.placeProp("gm-w12-withered-bench-urn", cx - 7, plazaTop + 1, { ignoreRoadReserve: true });
  b.placeProp("gm-w12-withered-bench-urn", cx + 4, plazaTop + 1, { ignoreRoadReserve: true });

  // Thorny crimson rose hedges framing terraces & parterre gardens
  const roseSpots: readonly [number, number][] = [
    [cx - 12, 19],
    [cx + 9, 19],
    [westX + 4, 29],
    [westX + 13, 29],
    [eastX - 13, 30],
    [eastX - 8, 30],
    [eastX - 11, 33],
  ];
  for (const [rx, ry] of roseSpots) {
    b.placeProp("gm-w12-thorny-rose-hedge", rx, ry, { ignoreRoadReserve: false });
  }

  // Pale cast-iron gas streetlamps lining avenues & forecourt
  const lampSpots: readonly [number, number][] = [
    [cx - 6, 10],
    [cx + 5, 10],
    [cx - 8, 20],
    [cx + 7, 20],
    [gateX, gateY - 7],
    [gateX + 5, gateY - 7],
    [westX + 11, driveY - 3],
    [eastX - 11, driveY - 3],
  ];
  for (const [lx, ly] of lampSpots) {
    b.placeProp("gm-w12-gas-streetlamp", lx, ly, { ignoreRoadReserve: false });
  }

  // Brooding dead oaks with ravens in outer estate corners
  const oakSpots: readonly [number, number][] = [
    [westX + 3, 4],
    [westX + 7, 9],
    [eastX - 6, 4],
    [eastX - 10, 9],
    [westX + 2, fenceSouthY - 6],
    [eastX - 5, fenceSouthY - 6],
  ];
  for (const [ox, oy] of oakSpots) {
    b.placeProp("gm-w12-dead-oak-ravens", ox, oy, { ignoreRoadReserve: false });
  }

  const accentId = rng() > 0.5 ? "gm-lantern-pillar" : "gm-urn";
  b.placeProp(accentId, westX + 13, 15, { margin: 0 });
  b.placeProp(accentId, eastX - 13, 15, { margin: 0 });

  b.notes.push("manor_estate: 개방형 주철 정문·사면 밀봉 석조 철책·가고일 분수 광장·본관·종탑·유리온실·묘지기 오두막·영구 마차 배치 완료");
  return { x: gateX + 2, y: H - 2 };
}

function buildCrimsonChapelGraveyard(b: ManorBoard, rng: () => number): GothicManorCell {
  const { W, H } = b;
  const flip = rng() < 0.5;
  const altPlot = rng() < 0.5;
  const altSanctuary = rng() < 0.5;
  const gateX = Math.floor(W / 2) - 3; // 21..26 on W=48 (open carriageway at 23..24)
  const gateY = H - 6; // 32..35 on H=38
  const fenceSouthY = gateY + 2; // 34..35
  // Symmetric even fence runs: halfFence = 18 -> westX = 2, eastX = 45 on W=48
  const halfFence = Math.max(16, Math.floor((Math.min(gateX - 1, W - 2 - (gateX + 6))) / 2) * 2);
  const westX = gateX - 1 - halfFence; // 2 on W=48
  const eastX = gateX + 6 + halfFence; // 45 on W=48

  // 1. Processional Dark Cobble Nave Walk & Sanctuary Cross-Avenues
  const upperCrossY = altSanctuary ? 14 : 13;
  const lowerCrossY = 23;
  b.paintTerrain({ x: gateX + 1, y: 12, w: 4, h: H - 12 }, "cobble-dark", true);
  b.paintTerrain({ x: westX + 5, y: upperCrossY, w: eastX - westX - 9, h: 3 }, "cobble-dark", true);
  b.paintTerrain({ x: westX + 4, y: lowerCrossY, w: eastX - westX - 7, h: 2 }, "cobble-dark", true);

  // 4 Terraced Cemetery Enclosures paved in packed graveyard soil (symmetric around nave walk)
  b.paintTerrain({ x: westX + 10, y: 16, w: 8, h: 7 }, "graveyard-soil", false);
  b.paintTerrain({ x: gateX + 7, y: 16, w: 8, h: 7 }, "graveyard-soil", false);
  b.paintTerrain({ x: westX + 5, y: 26, w: 12, h: 7 }, "graveyard-soil", false);
  b.paintTerrain({ x: gateX + 8, y: 26, w: 12, h: 7 }, "graveyard-soil", false);

  // 2. Sealed Pier-to-Pier Stone-Iron Perimeter Enclosure + Open 2-Tile Cemetery Gate
  b.stampSealedEstatePerimeter(westX, eastX, gateX, gateY);

  // 3. Crimson Chapel / Gargoyle Belfry Abbey, Aristocratic Family Mausoleums & Caretaker Lodge (seed varies abbey/chapel & side wings)
  const placedAbbey = !altSanctuary
    ? b.placeBuildingChoice(["gm-bgen-gargoyle-belfry-abbey"], gateX - 4, 2, upperCrossY, "cobble-dark")
    : undefined;
  if (!placedAbbey) {
    b.placeBuilding("gm-w12-crimson-chapel", gateX - 1, 3, upperCrossY, "cobble-dark");
    b.placeBuilding("gm-w12-family-mausoleum", westX + 7, 6, upperCrossY, "cobble-dark");
    b.placeBuilding("gm-w12-family-mausoleum", eastX - 11, 6, upperCrossY, "cobble-dark");
  } else {
    b.placeBuilding("gm-w12-family-mausoleum", westX + 5, 5, upperCrossY, "cobble-dark");
    b.placeBuilding("gm-w12-family-mausoleum", eastX - 10, 5, upperCrossY, "cobble-dark");
  }
  if (flip) {
    b.placeBuilding("gm-w12-caretaker-lodge", westX + 4, 16, lowerCrossY, "cobble-dark");
    b.placeBuilding("gm-ogv2-bld-mausoleum-crypt", eastX - 9, 16, lowerCrossY, "cobble-dark");
  } else {
    b.placeBuilding("gm-ogv2-bld-mausoleum-crypt", westX + 4, 16, lowerCrossY, "cobble-dark");
    b.placeBuilding("gm-w12-caretaker-lodge", eastX - 8, 16, lowerCrossY, "cobble-dark");
  }

  // 4. Terraced Cemetery Enclosures: Pier-Capped Retaining Fences (ZERO severed bars!), Angels, Open Graves & Clusters
  b.stampCappedHorizontalFence(westX + 5, 25, 2); // 4w pier-to-pier at x=7..10
  b.stampCappedHorizontalFence(westX + 13, 25, 2); // 4w pier-to-pier at x=15..18
  b.stampCappedHorizontalFence(gateX + 8, 25, 2); // 4w pier-to-pier at x=29..32
  b.stampCappedHorizontalFence(gateX + 16, 25, 2); // 4w pier-to-pier at x=37..40

  // Upper-West & Upper-East Terraces (swapped/varied by seed)
  if (flip) {
    b.placeProp("gm-w12-open-grave-coffin", westX + 11, 18, { ignoreRoadReserve: false });
    b.placeProp("gm-wheelbarrow", westX + 15, 20, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-weeping-angel-tomb", gateX + 10, 16, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-tombstone-cluster", gateX + 9, 21, { ignoreRoadReserve: false });
  } else {
    b.placeProp("gm-w12-weeping-angel-tomb", westX + 12, 16, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-tombstone-cluster", westX + 11, 21, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-weeping-angel-tomb", gateX + 11, 16, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-open-grave-coffin", gateX + 7, 19, { ignoreRoadReserve: false });
    b.placeProp("gm-wheelbarrow", gateX + 11, 21, { ignoreRoadReserve: false });
  }

  // Lower Burial Plots (swapped/varied by seed)
  if (altPlot) {
    b.placeProp("gm-w12-weeping-angel-tomb", westX + 6, 28, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-tombstone-cluster", westX + 11, 28, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-withered-bench-urn", westX + 12, 31, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-open-grave-coffin", gateX + 8, 28, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-tombstone-cluster", gateX + 13, 28, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-tombstone-cluster", gateX + 15, 31, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-withered-bench-urn", gateX + 8, 31, { ignoreRoadReserve: false });
  } else {
    b.placeProp("gm-w12-tombstone-cluster", westX + 5, 28, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-open-grave-coffin", westX + 10, 28, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-tombstone-cluster", westX + 13, 31, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-withered-bench-urn", westX + 6, 31, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-tombstone-cluster", gateX + 8, 28, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-weeping-angel-tomb", gateX + 13, 28, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-tombstone-cluster", gateX + 16, 28, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-withered-bench-urn", gateX + 9, 31, { ignoreRoadReserve: false });
  }

  // Thorny rose hedges flanking the Chapel apse inside the North fence
  b.placeProp("gm-w12-thorny-rose-hedge", gateX - 5, 4, { ignoreRoadReserve: false });
  b.placeProp("gm-w12-thorny-rose-hedge", gateX + 8, 4, { ignoreRoadReserve: false });

  // Sentinel Gargoyle Plinths guarding Chapel sanctuary & South Cemetery Gate
  b.placeProp("gm-w12-gargoyle-plinth", gateX - 3, 10, { ignoreRoadReserve: false });
  b.placeProp("gm-w12-gargoyle-plinth", gateX + 7, 10, { ignoreRoadReserve: false });
  b.placeProp("gm-w12-gargoyle-plinth", gateX - 2, gateY - 3, { ignoreRoadReserve: false });
  b.placeProp("gm-w12-gargoyle-plinth", gateX + 6, gateY - 3, { ignoreRoadReserve: false });

  // Gas Streetlamps along the processional nave walk & cross-walks
  const lampSpots: readonly [number, number][] = [
    [gateX, 16],
    [gateX + 5, 16],
    [gateX, 25],
    [gateX + 5, 25],
    [westX + 13, 10],
    [eastX - 13, 10],
  ];
  for (const [lx, ly] of lampSpots) {
    b.placeProp("gm-w12-gas-streetlamp", lx, ly, { ignoreRoadReserve: false });
  }

  // Brooding Dead Oaks with Ravens in the 4 outer corners of the graveyard
  const oakSpots: readonly [number, number][] = [
    [westX + 2, 4],
    [eastX - 5, 4],
    [westX + 1, fenceSouthY - 6],
    [eastX - 4, fenceSouthY - 6],
  ];
  for (const [ox, oy] of oakSpots) {
    b.placeProp("gm-w12-dead-oak-ravens", ox, oy, { ignoreRoadReserve: false });
  }

  if (rng() < 0.5) {
    b.placeProp("gm-tomb-cross", westX + 2, 11, { margin: 0 });
    b.placeProp("gm-tomb-cross", eastX - 2, 11, { margin: 0 });
    b.placeProp("gm-ogv2-weeping-angel-grave-monument", westX + 16, 17, { ignoreRoadReserve: false });
    b.placeProp("gm-ogv2-celtic-cross-tombstone-trio", gateX + 7, 16, { ignoreRoadReserve: false });
  } else {
    b.placeProp("gm-ogv2-celtic-cross-tombstone-trio", westX + 11, 16, { ignoreRoadReserve: false });
    b.placeProp("gm-ogv2-weeping-angel-grave-monument", gateX + 14, 17, { ignoreRoadReserve: false });
    b.placeProp("gm-w12-courtyard-well-cursed", westX + 2, 11, { ignoreRoadReserve: false });
  }

  b.notes.push("crimson_chapel_graveyard: 개방형 주철 정문·밀봉 석조 철책·핏빛 예배당·쌍둥이 귀족 영묘·천사상·파헤친 무덤 배치 완료");
  return { x: gateX + 2, y: H - 2 };
}

function buildDetectiveManorInterior(b: ManorBoard, rng: () => number): GothicManorCell {
  const { W, H, pal } = b;
  const tNw = pal.tile("gm-wm-nw") >= 0 ? pal.tile("gm-wm-nw") : 930;
  const tW = pal.tile("gm-wm-w") >= 0 ? pal.tile("gm-wm-w") : 931;
  const tNe = pal.tile("gm-wm-ne") >= 0 ? pal.tile("gm-wm-ne") : 932;
  const tE = pal.tile("gm-wm-e") >= 0 ? pal.tile("gm-wm-e") : 933;
  const tS = pal.tile("gm-wm-s") >= 0 ? pal.tile("gm-wm-s") : 934;
  const tSw = pal.tile("gm-wm-sw") >= 0 ? pal.tile("gm-wm-sw") : 935;
  const tSe = pal.tile("gm-wm-se") >= 0 ? pal.tile("gm-wm-se") : 936;

  const foyerW = 8;
  const westWingW = Math.floor((W - 4 - foyerW) / 2); // 16 on W=44
  const westDivX = 1 + westWingW; // 17 on W=44
  const eastDivX = westDivX + 1 + foyerW; // 26 on W=44
  const eastWingW = W - 1 - (eastDivX + 1); // 16 on W=44
  const midWallY = Math.floor((H - 4) / 2); // 15..17 on H=34
  const cryptDivX = eastDivX + 1 + 8; // 35 on W=44
  const foyerDoorX = westDivX + 1 + Math.floor((foyerW - 2) / 2); // 21..22 on W=44

  // 1. Exterior Perimeter Walls (North 3-row gm-w12-in-wall-wainscot, West/East/South oak wall caps + 2-tile South Entrance)
  b.placeUpperWallTile(0, 0, tNw);
  b.placeUpperWallTile(W - 1, 0, tNe);
  for (let y = 1; y < H - 1; y++) {
    b.placeUpperWallTile(0, y, tW);
    b.placeUpperWallTile(W - 1, y, tE);
  }
  b.placeUpperWallTile(0, H - 1, tSw);
  b.placeUpperWallTile(W - 1, H - 1, tSe);
  for (let x = 1; x < W - 1; x++) {
    if (x === foyerDoorX || x === foyerDoorX + 1) continue;
    b.placeUpperWallTile(x, H - 1, tS);
  }

  // North Exterior Wainscot Walls across West Wing, Grand Foyer, and East Wing
  b.stampWainscotWallSegment(1, 0, westWingW);
  b.stampWainscotWallSegment(westDivX + 1, 0, foyerW);
  b.stampWainscotWallSegment(eastDivX + 1, 0, eastWingW);

  // 2. Interior Room-Dividing Walls with Clean 2-Tile Doorway Openings!
  const upperDoorY = 8;
  const lowerDoorY = midWallY + 9;
  const cryptDoorY = midWallY + 10;

  for (let y = 0; y < H - 1; y++) {
    if (y === upperDoorY || y === upperDoorY + 1 || y === lowerDoorY || y === lowerDoorY + 1) continue;
    b.placeUpperWallTile(westDivX, y, y === 0 ? tNw : tW);
  }
  b.placeUpperWallTile(westDivX, H - 1, tS);

  for (let y = 0; y < H - 1; y++) {
    if (y === upperDoorY || y === upperDoorY + 1 || y === lowerDoorY || y === lowerDoorY + 1) continue;
    b.placeUpperWallTile(eastDivX, y, y === 0 ? tNe : tE);
  }
  b.placeUpperWallTile(eastDivX, H - 1, tS);

  const westDoorX = 7;
  b.stampWainscotWallSegment(1, midWallY, westDoorX - 1);
  b.stampWainscotWallSegment(westDoorX + 2, midWallY, westWingW - (westDoorX + 1));

  const eastDoorX = eastDivX + 5;
  b.stampWainscotWallSegment(eastDivX + 1, midWallY, eastDoorX - (eastDivX + 1));
  b.stampWainscotWallSegment(eastDoorX + 2, midWallY, W - 1 - (eastDoorX + 2));

  for (let y = midWallY + 3; y < H - 1; y++) {
    if (y === cryptDoorY || y === cryptDoorY + 1) continue;
    b.placeUpperWallTile(cryptDivX, y, tE);
  }
  b.placeUpperWallTile(cryptDivX, H - 1, tS);

  // Reserve all 2-tile doorway approaches
  b.reserve({ x: foyerDoorX, y: 7, w: 2, h: H - 7 });
  b.reserve({ x: westDivX - 2, y: upperDoorY, w: 5, h: 2 });
  b.reserve({ x: westDivX - 2, y: lowerDoorY, w: 5, h: 2 });
  b.reserve({ x: eastDivX - 2, y: upperDoorY, w: 5, h: 2 });
  b.reserve({ x: eastDivX - 2, y: lowerDoorY, w: 5, h: 2 });
  b.reserve({ x: westDoorX, y: midWallY - 2, w: 2, h: 7 });
  b.reserve({ x: eastDoorX, y: midWallY - 2, w: 2, h: 7 });
  b.reserve({ x: cryptDivX - 2, y: cryptDoorY, w: 5, h: 2 });

  // 3. Room 1 (NW): Detective Study — Clue Board, Secret Revolving Bookcase, Occult Orrery Desk
  b.placeProp("gm-w12-in-secret-bookcase", 2, 3, { ignoreRoadReserve: false });
  b.placeProp("gm-w12-in-detective-clue-board", 7, 3, { ignoreRoadReserve: false });
  b.placeProp("gm-bookshelf", 12, 3, { ignoreRoadReserve: false });
  b.placeProp("gm-bookshelf", 14, 3, { ignoreRoadReserve: false });
  b.placeProp("gm-armchair", 2, 9, { ignoreRoadReserve: false });
  b.placeProp("gm-ogv2-occult-orrery-desk", 3, 9, { ignoreRoadReserve: false });
  b.placeProp("gm-rug-persian", 11, 7, { ignoreRoadReserve: false });
  b.placeProp("gm-desk", 11, 11, { ignoreRoadReserve: false });
  b.placeProp("gm-candelabra", 15, 11, { ignoreRoadReserve: false });

  // 4. Room 2 (SW): Crime Scene Parlor — Crime Scene Persian Rug, Stag Gothic Fireplace, Grandfather Clock
  const parlorTop = midWallY + 3;
  b.placeProp("gm-w12-in-grandfather-clock", 2, parlorTop, { ignoreRoadReserve: false });
  b.placeProp("gm-w12-in-gothic-fireplace", 11, parlorTop, { ignoreRoadReserve: false });
  b.placeProp("gm-candelabra", 15, parlorTop + 1, { ignoreRoadReserve: false });
  b.placeProp("gm-w12-in-crime-scene-rug", 6, parlorTop + 6, { ignoreRoadReserve: false });
  b.placeProp("gm-ogv2-velvet-chaise-portrait", 2, parlorTop + 6, { ignoreRoadReserve: false });
  b.placeProp("gm-sofa", 11, H - 5, { ignoreRoadReserve: false });
  b.placeProp("gm-armchair", 2, H - 5, { ignoreRoadReserve: false });
  b.placeProp("gm-table-round", 4, H - 4, { ignoreRoadReserve: false });

  // 5. Room 3 (Center): Grand Foyer Gallery — Rose Altar, Cursed Halberd Armors & Royal Crimson Runner
  b.placeProp("gm-ogv2-stained-rose-altar", foyerDoorX - 1, 3, { ignoreRoadReserve: true });
  b.placeProp("gm-candelabra", westDivX + 1, 3, { ignoreRoadReserve: false });
  b.placeProp("gm-candelabra", eastDivX - 1, 3, { ignoreRoadReserve: false });
  b.placeProp("gm-ogv2-cursed-armor-halberd", westDivX + 1, 13, { ignoreRoadReserve: false });
  b.placeProp("gm-ogv2-cursed-armor-halberd", eastDivX - 2, 13, { ignoreRoadReserve: false });
  b.placeProp("gm-ogv2-gallery-vitrine", westDivX + 1, H - 6, { ignoreRoadReserve: false });
  b.placeProp("gm-ogv2-grandfather-pendulum-clock", eastDivX - 2, H - 6, { ignoreRoadReserve: false });
  for (let ry = 7; ry < H - 1; ry++) {
    b.stampKit("gm-runner-ns", foyerDoorX, ry, "carpet", { ignoreRoadReserve: true });
  }
  for (const dy of [upperDoorY, lowerDoorY]) {
    for (let rx = westDivX - 1; rx <= foyerDoorX - 1; rx++) {
      b.stampKit("gm-runner-ew", rx, dy, "carpet", { ignoreRoadReserve: true });
    }
    for (let rx = foyerDoorX + 2; rx <= eastDivX + 1; rx++) {
      b.stampKit("gm-runner-ew", rx, dy, "carpet", { ignoreRoadReserve: true });
    }
  }

  // 6. Room 4 (NE): Grand Banquet Hall — Wall-Hung Triptych + Portrait on North Wainscot (y=0..1),
  //    Floor-Standing Harpsichord, Suit of Armor Pair, Pipe-Organ Altar & Long Banquet Table!
  const bx0 = eastDivX + 1; // 27 on W=44
  const flipBanquet = rng() < 0.5;
  b.hangOnWall(flipBanquet ? "gm-paint-portrait" : "gm-ogv2-gallery-triptych", bx0 + 4, 0);
  b.hangOnWall(flipBanquet ? "gm-ogv2-gallery-triptych" : "gm-paint-portrait", bx0 + 7, 0);
  b.placeProp("gm-w12-in-suit-of-armor-pair", flipBanquet ? bx0 + 12 : bx0 + 1, 3, { ignoreRoadReserve: false });
  b.placeProp("gm-ogv2-harpsichord-candelabra", flipBanquet ? bx0 + 8 : bx0 + 5, 3, { ignoreRoadReserve: false });
  b.placeProp("gm-ogv2-pipe-organ-altar", flipBanquet ? bx0 + 2 : bx0 + 9, 3, { ignoreRoadReserve: false });
  b.placeProp("gm-c-candelabra", flipBanquet ? bx0 + 1 : bx0 + 13, 3, { ignoreRoadReserve: false });
  b.placeProp("gm-w12-in-long-banquet-table", bx0 + (flipBanquet ? 3 : 5), 8, { ignoreRoadReserve: false });
  b.placeProp("gm-ogv2-blood-chalice-sideboard", bx0 + (flipBanquet ? 2 : 11), 12, { ignoreRoadReserve: false });
  b.placeProp("gm-c-candelabra", bx0 + (flipBanquet ? 13 : 1), 11, { ignoreRoadReserve: false });

  // 7. Room 5a (SE-West): Master Bedroom — Crimson Canopy Four-Poster Bed & Cursed Mirror Vanity
  const flipBed = rng() < 0.5;
  b.placeProp("gm-w12-in-canopy-fourposter", flipBed ? bx0 + 3 : bx0, parlorTop, { ignoreRoadReserve: false });
  b.placeProp("gm-c-wardrobe", flipBed ? bx0 : bx0 + 6, parlorTop, { ignoreRoadReserve: false });
  b.placeProp("gm-c-rug-persian", bx0 + (flipBed ? 2 : 4), parlorTop + 5, { ignoreRoadReserve: true });
  b.placeProp("gm-w12-in-cursed-mirror-vanity", bx0 + (flipBed ? 5 : 1), H - 6, { ignoreRoadReserve: false });
  b.placeProp("gm-c-candelabra", bx0 + (flipBed ? 1 : 5), H - 5, { ignoreRoadReserve: false });

  // 8. Room 5b (SE-East): Secret Vampire Crypt & Alchemy Autopsy Lab
  const cx0 = cryptDivX + 1; // 36 on W=44
  const flipCrypt = rng() < 0.5;
  b.placeProp("gm-w12-in-vampire-sarcophagus", cx0 + 1, flipCrypt ? H - 6 : parlorTop, { ignoreRoadReserve: false });
  b.placeProp("gm-ogv2-iron-maiden-reliquary", W - 4, parlorTop + (flipCrypt ? 1 : 4), { ignoreRoadReserve: false });
  b.placeProp("gm-w12-in-alchemy-autopsy-table", cx0 + 1, flipCrypt ? parlorTop : H - 5, { ignoreRoadReserve: false });
  b.placeProp("gm-ov-ritual", cx0 + 1, parlorTop + 4, { ignoreRoadReserve: false });

  b.notes.push(
    "detective_manor_interior: 사건 현장 응접실·탐정 서재·중앙 홀·대식당(벽걸이 3연작화·하프시코드·파이프오르간)·침실·비밀 지하묘 실험실 완료",
  );
  return { x: foyerDoorX, y: H - 2 };
}

export function composeGothicManor(pal: GothicManorPalette, spec: GothicManorSpec): GothicManorResult;
export function composeGothicManor(spec: GothicManorSpec, pal: GothicManorPalette): GothicManorResult;
export function composeGothicManor(
  a: GothicManorPalette | GothicManorSpec,
  b: GothicManorSpec | GothicManorPalette,
): GothicManorResult {
  const [pal, spec] =
    "style" in a
      ? [b as GothicManorPalette, a as GothicManorSpec]
      : [a as GothicManorPalette, b as GothicManorSpec];

  const min = GOTHIC_MANOR_MIN_SIZE[spec.style];
  const W = Math.max(min.w, Math.floor(spec.width));
  const H = Math.max(min.h, Math.floor(spec.height));
  const seed = spec.seed ?? 1;
  const rng = mulberry(seed * 7919 + 313);

  const baseTerrain: TerrainKind =
    spec.style === "detective_manor_interior" ? "manor-parquet" : "dead-lawn";
  const board = new ManorBoard(W, H, pal, baseTerrain);

  let start: GothicManorCell;
  if (spec.style === "manor_estate") {
    start = buildManorEstate(board, rng);
  } else if (spec.style === "crimson_chapel_graveyard") {
    start = buildCrimsonChapelGraveyard(board, rng);
  } else {
    start = buildDetectiveManorInterior(board, rng);
  }

  return {
    lower: board.lower,
    upper: board.upper,
    buildings: board.buildings,
    start,
    props: board.props,
    notes: board.notes,
  };
}
