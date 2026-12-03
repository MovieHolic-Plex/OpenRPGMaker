// project/wastelandComposer.ts
// 폐허·황무지(wasteland_ruins) 고밀도 포스트아포칼립스 맵 구성기 (Wave 12 Carbon 4×4 심리스 지형 + 127 키트 이중 레이어 스탬핑)
//
// 종류(마을 종류 표 post-apoc-kit 의 세 종류와 1:1 대응):
//   settlement  볼트 방폭문 전초기지·생존자 요새 정착지: 4×4 갈라진 아스팔트 십자 대로 · 북쪽 콘크리트 벙커 슬래브 성채(Vault 07 방폭문·하이드로 돔·정수 타워·클리닉·감시탑) ·
//               남서 개방형 벙커 지휘/의무 구획 · 남동 방사능 슬러지 격리 구역 · 도로를 가로질러 열린 게이트하우스와 끊김 없는 골함석 방벽.
//   ruined-city 스크랩 하이웨이·폐허 시가·고철 기지: 바둑판 타르막 고속도로와 벙커 슬래브 보도 · 주유소 다이너 & 살룬 트럭스톱 · 고층 폐허 블록 ·
//               개방형 게이트하우스와 골함석 방벽으로 두른 버스 바리케이드 고철 장터 · 독성 슬러지 분화구와 변이체 군락 · 차선 정열 장갑 트럭·세단 잔해.
//   shanty      황무지 함석 요새 판자촌: 붉은 녹먼지 사막 바탕 · 남쪽 5차선 타르막 국도와 진입로 · 골함석 방벽·개방형 게이트하우스·저격 망루로 두른 고밀도 판자촌 요새
//               (2층 컨테이너 거처·네온 살룬 바·정수 타워·풍력/태양광 발전소·벙커 슬래브 고물 장터·드럼통 모닥불 야영지) · 외곽 독성 슬러지 웅덩이와 여호수아 선인장.
//
// 핵심 불변식:
//   1. 모든 구조물 스탬핑은 rows[ry].tiles[rx](1층 lower)와 rows[ry].upperTiles[rx](3층 upper, 평면 데칼은 2층)를 모두 기록하며,
//      엄격한 2D 바운딩 박스 점유(occupied) 검사로 기물 간 겹침을 원천 차단한다.
//   2. 바닥은 4×4 심리스 지형(wl-w12-ter-rust-dust, wl-w12-ter-cracked-tarmac, wl-w12-ter-bunker-slab, wl-w12-ter-toxic-sludge)을
//      전역 위상 (y % 4) * 4 + (x % 4) 로 깔고, 구조물이 쓴 불투명 lower 칸(fixedLower)이나 타르막 차선은 절대 침범하지 않는다.
//   3. 골함석 가로·세로 방벽은 드럼/타이어 땜질 없이 모듈 세그먼트 반복으로 모서리와 게이트하우스 타워에 빈틈없이 직결된다.
//   4. 기물을 놓을 때마다 출발 칸(spawn)에서 모든 건물 출입구 앞 접근칸과 맵 출구(must)까지 걸어 닿는지 BFS 로 검증하고 막히면 즉시 롤백한다.

import { applyComposerPlacements } from "@/project/composerPlacements";
import { setLayerTileAt, layerTileAt } from "@/project/mapLayers";
import { addMapLocation, COMPOSED_LAYOUT_TAG } from "@/project/mapNamedLocations";
import { captureStructureTiles, makeStructurePlacement, structureRectFitsMap } from "@/project/structurePlacements";
import type { GameMap, StructureKitDef, StructurePlacement, TilesetDef } from "@/project/types";

export type WastelandKind = "settlement" | "ruined-city" | "shanty";
export const WASTELAND_KINDS: readonly WastelandKind[] = ["settlement", "ruined-city", "shanty"];
export const WASTELAND_MIN_SIZE: Readonly<Record<WastelandKind, { w: number; h: number }>> = {
  settlement: { w: 40, h: 30 },
  "ruined-city": { w: 40, h: 30 },
  shanty: { w: 36, h: 28 },
};
export const WASTELAND_DEFAULT_SIZE: Readonly<Record<WastelandKind, { w: number; h: number }>> = {
  settlement: { w: 50, h: 38 },
  "ruined-city": { w: 52, h: 38 },
  shanty: { w: 48, h: 36 },
};
export const WASTELAND_KIND_KO: Readonly<Record<WastelandKind, string>> = {
  settlement: "포스트아포칼립스 생존자 정착지",
  "ruined-city": "좀비 폐허 도시",
  shanty: "황무지 판잣집 정착촌",
};

export interface WlPlaced { readonly id: string; readonly x: number; readonly y: number }
export interface WlArea {
  readonly name: string;
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly tag: string;
  readonly door?: { x: number; y: number };
}
export interface WlComposeResult {
  readonly kind: WastelandKind;
  readonly seed: number;
  readonly placed: readonly WlPlaced[];
  readonly areas: readonly WlArea[];
  readonly spawn: { x: number; y: number };
  readonly skipped: number;
  readonly summary: string;
}

type Pt = { x: number; y: number };
type GroundMat = "dust" | "tarmac" | "slab" | "sludge";
type CellRole = "empty" | "building" | "wall" | "prop" | "hazard";

const TERRAIN_KIT_ID: Readonly<Record<GroundMat, string>> = {
  dust: "wl-w12-ter-rust-dust",
  tarmac: "wl-w12-ter-cracked-tarmac",
  slab: "wl-w12-ter-bunker-slab",
  sludge: "wl-w12-ter-toxic-sludge",
};

const BUILDING_KO: Readonly<Record<string, string>> = {
  "wl-bgen-scrap-warlord-citadel": "황무지 고철 워로드 요새",
  "wl-bgen-overpass-skybridge-shanty": "붕괴 고가도로 스카이브리지 정착촌",
  "wl-bgen-rustdome-bazaar-arcade": "녹슨 돔 교역소 장터 아케이드",
  "wl-bgen-water-purifier-watchkeep": "오아시스 정수탑 요새",
  "wl-bgen-convoy-garage-depot": "장갑 수송단 정비창 본부",
  "wl-w12-vault-blast-gate": "볼트 방폭 게이트",
  "wl-w12-container-shanty-2f": "2층 컨테이너 거처",
  "wl-w12-scrap-saloon-bar": "스크랩 살룬 바",
  "wl-w12-water-purifier-tower": "정수 급수탑",
  "wl-w12-wind-solar-station": "풍력·태양광 발전소",
  "wl-w12-scrap-gatehouse": "고철 검문 게이트하우스",
  "wl-ogv2-bld-vault-blastdoor": "보조 볼트 벙커문",
  "wl-ogv2-bld-hydro-dome": "수경재배 바이오 돔",
  "wl-ogv2-bld-rust-gas-diner": "폐허 주유소 다이너",
  "wl-ogv2-bld-scrap-clinic": "생존자 의무실",
  "wl-ogv2-bld-watchtower-sniper": "중장갑 저격 감시탑",
  "wl-ogv2-bld-water-purifier": "정수 펌프장",
  "wl-shack-2f": "2층 함석 판잣집",
  "wl-container-home": "컨테이너 하우스",
  "wl-shack-a": "고철 판잣집",
  "wl-shack-b": "생존자 판잣집",
  "wl-shack-c": "함석 오두막",
  "wl-hut-stove": "난로 판잣집",
  "wl-hut-sheet": "천막 판잣집",
  "wl-lean-to": "기댄 차양막",
  "wl-tent-tarp": "방수포 천막",
  "wl-husk-h": "붕괴된 상가 빌딩",
  "wl-husk-g": "철골 폐허 타워",
  "wl-husk-tall": "고층 폐허 골조",
  "wl-husk-a": "무너진 콘크리트 건물",
  "wl-husk-b": "폐허 연립 외벽",
  "wl-husk-e": "반파된 창고 건물",
};

/** 연속 배치가 허용되는 방벽·바리케이드 모듈. */
const REPEAT_ADJACENT_OK = new Set<string>([
  "wl-w12-corrugated-wall-h",
  "wl-w12-corrugated-wall-v",
  "wl-w12-in-bunker-wall",
  "wl-w12-in-shanty-wall",
  "wl-ogv2-tire-spike-wall",
  "wl-w12-sandbag-mg-nest",
  "wl-barricade-h",
  "wl-jersey-barrier",
]);

/** 맵 하나당 최대 스탬프 상한(랜드마크·실내 소품 도장 반복 방지). */
const KIT_CAPS: Readonly<Record<string, number>> = {
  "wl-bgen-scrap-warlord-citadel": 1,
  "wl-bgen-overpass-skybridge-shanty": 1,
  "wl-bgen-rustdome-bazaar-arcade": 1,
  "wl-bgen-water-purifier-watchkeep": 1,
  "wl-bgen-convoy-garage-depot": 1,
  "wl-w12-vault-blast-gate": 1,
  "wl-ogv2-bld-vault-blastdoor": 1,
  "wl-ogv2-bld-rust-gas-diner": 2,
  "wl-ogv2-bld-hydro-dome": 2,
  "wl-ogv2-bld-scrap-clinic": 2,
  "wl-w12-scrap-saloon-bar": 2,
  "wl-w12-container-shanty-2f": 2,
  "wl-w12-water-purifier-tower": 2,
  "wl-ogv2-bld-water-purifier": 2,
  "wl-w12-wind-solar-station": 2,
  "wl-w12-scrap-gatehouse": 2,
  "wl-ogv2-bld-watchtower-sniper": 2,
  "wl-w12-sniper-watchtower": 4,
  "wl-w12-siren-radio-mast": 2,
  "wl-ogv2-radio-beacon-mast": 2,
  "wl-w12-armored-rig-truck": 2,
  "wl-w12-rusted-bus-shelter": 2,
  "wl-ogv2-rusted-bus-shelter": 1,
  "wl-ogv2-mutant-specimen-vat": 1,
  "wl-ogv2-caravan-water-trough": 1,
  "wl-ogv2-hydro-planter-trough": 1,
  "wl-ogv2-drum-stove-camp": 1,
  "wl-w12-in-ammo-crate-stack": 1,
  "wl-drums": 4,
  "wl-tyres": 4,
  "wl-crates": 4,
  "wl-w12-wrecked-sedan": 3,
  "wl-ogv2-armored-buggy": 2,
  "wl-car-rust-h": 2,
  "wl-car-rust-v": 2,
  "wl-van-rust": 2,
  "wl-husk-h": 1,
  "wl-husk-g": 1,
  "wl-husk-tall": 2,
  "wl-husk-a": 2,
  "wl-husk-b": 2,
  "wl-husk-e": 2,
};

function rngOf(seed: number): () => number {
  let a = (seed * 2654435761 + 0x9e3779b9) >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function hash2(x: number, y: number, s: number): number {
  let h = (Math.imul(x | 0, 0x9e3779b1) ^ Math.imul(y | 0, 0x85ebca77) ^ Math.imul(s | 0, 0xc2b2ae3d)) >>> 0;
  h ^= h >>> 16;
  h = Math.imul(h, 0x85ebca6b);
  h ^= h >>> 13;
  h = Math.imul(h, 0xc2b2ae35);
  h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}

function rotatePool<T>(xs: readonly T[], shift: number): T[] {
  if (!xs.length) return [];
  const k = ((shift % xs.length) + xs.length) % xs.length;
  return [...xs.slice(k), ...xs.slice(0, k)];
}

interface StampOptions {
  readonly role?: CellRole;
  readonly padX?: number;
  readonly padY?: number;
  readonly allowEdge?: boolean;
}

interface CellSnapshot {
  readonly idx: number;
  readonly l1: number;
  readonly l2: number;
  readonly l3: number;
  readonly occ: boolean;
  readonly fix: boolean;
  readonly role: CellRole;
}

class Board {
  readonly w: number;
  readonly h: number;
  private readonly kits = new Map<string, StructureKitDef>();
  private readonly terrain4x4 = new Map<GroundMat, readonly number[]>();
  readonly groundMat: GroundMat[];
  /** 엄격한 2D 바운딩 박스 점유 배열 — 어떤 두 구조물의 사각형 영역도 서로 겹칠 수 없다. */
  readonly occupied: boolean[];
  /** 구조물이 1층(lowerTiles)에 직접 찍은 불투명 셀 — 지형 칠하기가 절대 덮어쓰지 않는다. */
  readonly fixedLower: boolean[];
  /** 보행 통로·도로 중앙선·문 앞 접근칸 예약. */
  readonly keep: boolean[];
  readonly cellRole: CellRole[];
  readonly placed: WlPlaced[] = [];
  readonly placements: StructurePlacement[] = [];
  readonly counts = new Map<string, number>();
  skipped = 0;
  readonly rng: () => number;

  constructor(readonly map: GameMap, readonly ts: TilesetDef, readonly seed: number) {
    this.w = map.width;
    this.h = map.height;
    for (const k of ts.structureKits ?? []) {
      this.kits.set(k.id, k);
    }
    for (const mat of ["dust", "tarmac", "slab", "sludge"] as const) {
      const kid = TERRAIN_KIT_ID[mat];
      const grp = (ts.tileGroups ?? []).find((g) => g.id === `wl:${kid}` || g.id.endsWith(kid));
      if (grp && grp.tileIds.length >= 16) {
        this.terrain4x4.set(mat, grp.tileIds.slice(0, 16));
        continue;
      }
      const k = this.kits.get(kid);
      if (k && k.width === 4 && k.height === 4) {
        const ids: number[] = [];
        for (let ry = 0; ry < 4; ry++) {
          for (let rx = 0; rx < 4; rx++) ids.push(k.rows[ry]?.tiles[rx] ?? 0);
        }
        this.terrain4x4.set(mat, ids);
      }
    }
    const n = this.w * this.h;
    this.groundMat = new Array<GroundMat>(n).fill("dust");
    this.occupied = new Array<boolean>(n).fill(false);
    this.fixedLower = new Array<boolean>(n).fill(false);
    this.keep = new Array<boolean>(n).fill(false);
    this.cellRole = new Array<CellRole>(n).fill("empty");
    this.rng = rngOf(seed);
  }

  canonId(id: string): string {
    return id.startsWith("wl-") ? id : `wl-${id}`;
  }

  kit(id: string): StructureKitDef | undefined {
    return this.kits.get(this.canonId(id));
  }

  kitSize(id: string): { w: number; h: number } | undefined {
    const k = this.kit(id);
    return k ? { w: k.width, h: k.height } : undefined;
  }

  idx(x: number, y: number): number {
    return y * this.w + x;
  }

  inb(x: number, y: number): boolean {
    return x >= 0 && y >= 0 && x < this.w && y < this.h;
  }

  int(lo: number, hi: number): number {
    if (hi <= lo) return lo;
    return lo + Math.floor(this.rng() * (hi - lo + 1));
  }

  chance(p: number): boolean {
    return this.rng() < p;
  }

  pick<T>(xs: readonly T[]): T {
    return xs[Math.floor(this.rng() * xs.length)]!;
  }

  shuffle<T>(xs: readonly T[]): T[] {
    const a = [...xs];
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(this.rng() * (i + 1));
      [a[i], a[j]] = [a[j]!, a[i]!];
    }
    return a;
  }

  /** 4×4 심리스 지형 위상 타일: (y % 4) * 4 + (x % 4). */
  terrainTileAt(mat: GroundMat, x: number, y: number): number {
    const grid = this.terrain4x4.get(mat);
    if (grid && grid.length === 16) {
      const phase = (((y % 4) + 4) % 4) * 4 + (((x % 4) + 4) % 4);
      return grid[phase]!;
    }
    const fallbackKit = this.kit(mat === "slab" ? "slab-a" : "dirt-b");
    if (fallbackKit) {
      return fallbackKit.rows[y % fallbackKit.height]?.tiles[x % fallbackKit.width] ?? 2;
    }
    return 2;
  }

  paintCell(x: number, y: number, mat: GroundMat): void {
    if (!this.inb(x, y)) return;
    const i = this.idx(x, y);
    this.groundMat[i] = mat;
    if (!this.fixedLower[i]) {
      setLayerTileAt(this.map, 1, i, this.terrainTileAt(mat, x, y));
    }
  }

  paintRect(x0: number, y0: number, w: number, h: number, mat: GroundMat): void {
    for (let y = y0; y < y0 + h; y++) {
      for (let x = x0; x < x0 + w; x++) {
        this.paintCell(x, y, mat);
      }
    }
  }

  paintChamferRect(x0: number, y0: number, w: number, h: number, mat: GroundMat, cut = 1): void {
    for (let dy = 0; dy < h; dy++) {
      const distY = Math.min(dy, h - 1 - dy);
      for (let dx = 0; dx < w; dx++) {
        const distX = Math.min(dx, w - 1 - dx);
        if (distX + distY < cut) continue;
        this.paintCell(x0 + dx, y0 + dy, mat);
      }
    }
  }

  fillAllGround(mat: GroundMat): void {
    this.paintRect(0, 0, this.w, this.h, mat);
  }

  markKeep(x0: number, y0: number, w = 1, h = 1): void {
    for (let dy = 0; dy < h; dy++) {
      for (let dx = 0; dx < w; dx++) {
        if (this.inb(x0 + dx, y0 + dy)) {
          this.keep[this.idx(x0 + dx, y0 + dy)] = true;
        }
      }
    }
  }

  private isFlat(t: number): boolean {
    const m = this.ts.tileMeta?.[t];
    return this.ts.priority[t] === "lower" && !!m?.locked && m.defaultLayer === "upper";
  }

  passableTile(t: number): boolean {
    return t < 0 || this.ts.passability[t]?.up !== false;
  }

  walkable(x: number, y: number): boolean {
    if (!this.inb(x, y)) return false;
    const i = this.idx(x, y);
    const lo = this.map.lowerTiles[i] ?? -1;
    if (lo < 0 || !this.passableTile(lo)) return false;
    return this.passableTile(layerTileAt(this.map, 2, i)) && this.passableTile(layerTileAt(this.map, 3, i));
  }

  reach(start: Pt): Uint8Array {
    const seen = new Uint8Array(this.w * this.h);
    if (!this.walkable(start.x, start.y)) return seen;
    const sIdx = this.idx(start.x, start.y);
    const stack = [sIdx];
    seen[sIdx] = 1;
    while (stack.length) {
      const i = stack.pop()!;
      const x = i % this.w;
      const y = (i - x) / this.w;
      for (const [nx, ny] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]] as const) {
        if (!this.inb(nx, ny)) continue;
        const j = this.idx(nx, ny);
        if (!seen[j] && this.walkable(nx, ny)) {
          seen[j] = 1;
          stack.push(j);
        }
      }
    }
    return seen;
  }

  reachesAll(start: Pt, must: readonly Pt[]): boolean {
    const seen = this.reach(start);
    return must.every((p) => this.inb(p.x, p.y) && seen[this.idx(p.x, p.y)] === 1);
  }

  private snapshotCell(x: number, y: number): CellSnapshot {
    const i = this.idx(x, y);
    return {
      idx: i,
      l1: layerTileAt(this.map, 1, i),
      l2: layerTileAt(this.map, 2, i),
      l3: layerTileAt(this.map, 3, i),
      occ: this.occupied[i]!,
      fix: this.fixedLower[i]!,
      role: this.cellRole[i]!,
    };
  }

  private writeKitCell(x: number, y: number, lo: number, up: number, role: CellRole): void {
    const i = this.idx(x, y);
    if (lo >= 0) {
      setLayerTileAt(this.map, 1, i, lo);
      this.fixedLower[i] = true;
    }
    if (up >= 0) {
      if (this.isFlat(up)) setLayerTileAt(this.map, 2, i, up);
      else setLayerTileAt(this.map, 3, i, up);
    }
    this.occupied[i] = true;
    this.cellRole[i] = role;
  }

  private rollback(snaps: readonly CellSnapshot[]): void {
    for (let j = snaps.length - 1; j >= 0; j--) {
      const s = snaps[j]!;
      setLayerTileAt(this.map, 1, s.idx, s.l1);
      setLayerTileAt(this.map, 2, s.idx, s.l2);
      setLayerTileAt(this.map, 3, s.idx, s.l3);
      this.occupied[s.idx] = s.occ;
      this.fixedLower[s.idx] = s.fix;
      this.cellRole[s.idx] = s.role;
    }
  }

  canStamp(id: string, x: number, y: number, opts: StampOptions = {}): boolean {
    const cid = this.canonId(id);
    const k = this.kits.get(cid);
    if (!k) return false;
    const cap = KIT_CAPS[cid];
    if (cap !== undefined && (this.counts.get(cid) ?? 0) >= cap) return false;

    const marginEdge = opts.allowEdge ? 0 : 1;
    if (x < marginEdge || y < marginEdge || x + k.width > this.w - marginEdge || y + k.height > this.h - marginEdge) {
      return false;
    }

    if (!REPEAT_ADJACENT_OK.has(cid)) {
      const minGap = k.width * k.height >= 20 ? 9 : k.width * k.height >= 9 ? 5 : 3;
      for (const p of this.placed) {
        if (p.id !== cid) continue;
        if (
          x < p.x + k.width + minGap &&
          p.x < x + k.width + minGap &&
          y < p.y + k.height + minGap &&
          p.y < y + k.height + minGap
        ) {
          return false;
        }
      }
    }

    const padX = opts.padX ?? 0;
    const padY = opts.padY ?? 0;
    for (let yy = y - padY; yy < y + k.height + padY; yy++) {
      for (let xx = x - padX; xx < x + k.width + padX; xx++) {
        if (!this.inb(xx, yy)) continue;
        const i = this.idx(xx, yy);
        const inside = xx >= x && xx < x + k.width && yy >= y && yy < y + k.height;
        if (inside) {
          if (this.occupied[i] || this.keep[i] || this.fixedLower[i]) return false;
          if (this.groundMat[i] === "sludge") return false;
          if (layerTileAt(this.map, 3, i) >= 0) return false;
        } else {
          if (this.occupied[i] && this.cellRole[i] !== "wall") return false;
        }
      }
    }
    return true;
  }

  private applyKit(k: StructureKitDef, x: number, y: number, role: CellRole): CellSnapshot[] {
    const snaps: CellSnapshot[] = [];
    for (let ry = 0; ry < k.height; ry++) {
      const row = k.rows[ry];
      for (let rx = 0; rx < k.width; rx++) {
        const X = x + rx;
        const Y = y + ry;
        snaps.push(this.snapshotCell(X, Y));
        const lo = row?.tiles[rx] ?? -1;
        const up = row?.upperTiles?.[rx] ?? -1;
        this.writeKitCell(X, Y, lo, up, role);
      }
    }
    return snaps;
  }

  stampSafe(id: string, x: number, y: number, spawn: Pt, must: readonly Pt[], opts: StampOptions = {}): boolean {
    const cid = this.canonId(id);
    const k = this.kits.get(cid);
    if (!k) {
      this.skipped++;
      return false;
    }
    if (!this.canStamp(cid, x, y, opts)) return false;

    const rect = { x, y, w: k.width, h: k.height };
    const before = structureRectFitsMap(rect, this.map) ? captureStructureTiles(this.map, rect) : undefined;
    const snaps = this.applyKit(k, x, y, opts.role ?? "prop");
    if (!this.reachesAll(spawn, must)) {
      this.rollback(snaps);
      return false;
    }
    if (before) this.placements.push(makeStructurePlacement(this.map, { kitId: k.id, rect, before, source: "ai" }));
    this.placed.push({ id: cid, x, y });
    this.counts.set(cid, (this.counts.get(cid) ?? 0) + 1);
    return true;
  }

  /**
   * 개방형 고철 게이트하우스(wl-w12-scrap-gatehouse, 6×4):
   * 가운데 2칸(dx=2..3) 실제 차도/보행 통로는 100% 열린 채로 비워 두고,
   * 양옆 무장 초소 기둥(dx=0..1 및 dx=4..5)만 도로 양쪽에 정확히 걸터앉혀 스탬프한다!
   */
  stampOpenScrapGatehouse(
    gateRoadX: number,
    footY: number,
    spawn: Pt,
    must: readonly Pt[],
    areas: WlArea[],
    label = "검문 게이트하우스",
  ): boolean {
    const cid = "wl-w12-scrap-gatehouse";
    const k = this.kits.get(cid);
    if (!k || k.width !== 6 || k.height !== 4) return false;
    const x = gateRoadX - 2;
    const y = footY - 3;
    if (x < 1 || y < 1 || x + 6 > this.w - 1 || y + 4 > this.h - 1) return false;

    const towerCols = [0, 1, 4, 5] as const;
    for (let ry = 0; ry < 4; ry++) {
      for (const rx of towerCols) {
        const X = x + rx;
        const Y = y + ry;
        const i = this.idx(X, Y);
        if (this.occupied[i] || this.keep[i] || this.fixedLower[i] || this.groundMat[i] === "sludge") {
          return false;
        }
        if (layerTileAt(this.map, 3, i) >= 0) return false;
      }
    }

    const rect = { x, y, w: 6, h: 4 };
    const before = structureRectFitsMap(rect, this.map) ? captureStructureTiles(this.map, rect) : undefined;
    const snaps: CellSnapshot[] = [];
    for (let ry = 0; ry < 4; ry++) {
      const row = k.rows[ry];
      for (const rx of towerCols) {
        const X = x + rx;
        const Y = y + ry;
        snaps.push(this.snapshotCell(X, Y));
        const lo = row?.tiles[rx] ?? -1;
        const up = row?.upperTiles?.[rx] ?? -1;
        this.writeKitCell(X, Y, lo, up, "wall");
      }
    }

    if (!this.reachesAll(spawn, must)) {
      this.rollback(snaps);
      return false;
    }

    if (before) this.placements.push(makeStructurePlacement(this.map, { kitId: k.id, rect, before, source: "ai" }));
    this.markKeep(gateRoadX, y, 2, 4);
    this.placed.push({ id: cid, x, y });
    this.counts.set(cid, (this.counts.get(cid) ?? 0) + 1);
    areas.push({ name: label, x, y, w: 6, h: 4, tag: cid, door: { x: gateRoadX, y: footY } });
    return true;
  }

  stampFirst(
    ids: readonly string[],
    spots: readonly Pt[],
    spawn: Pt,
    must: readonly Pt[],
    opts: StampOptions = {},
  ): WlPlaced | undefined {
    for (const id of ids) {
      for (const pt of spots) {
        if (this.stampSafe(id, pt.x, pt.y, spawn, must, opts)) {
          return this.placed[this.placed.length - 1];
        }
      }
    }
    return undefined;
  }

  entranceOf(id: string): { dx: number; dy: number; w: number } | undefined {
    const k = this.kit(id);
    if (!k) return undefined;
    const ent = (k.parts ?? []).find((p) => p.kind === "entrance");
    if (ent) return { dx: ent.dx, dy: ent.dy, w: ent.w ?? 1 };
    if (BUILDING_KO[k.id]) {
      return { dx: Math.floor(k.width / 2), dy: k.height - 1, w: 1 };
    }
    return undefined;
  }

  placeBuildingAtFoot(
    id: string,
    x: number,
    footY: number,
    spawn: Pt,
    must: Pt[],
    areas: WlArea[],
    apronMat?: GroundMat,
    customLabel?: string,
  ): WlArea | undefined {
    const cid = this.canonId(id);
    const k = this.kit(cid);
    if (!k) return undefined;
    const y = footY - k.height + 1;
    if (y < 1 || footY + 1 >= this.h - 1) return undefined;

    const ent = this.entranceOf(cid);
    if (ent) {
      for (let dw = 0; dw < ent.w; dw++) {
        const ax = x + ent.dx + dw;
        const ay = y + ent.dy + 1;
        if (!this.inb(ax, ay) || this.occupied[this.idx(ax, ay)] || this.groundMat[this.idx(ax, ay)] === "sludge") {
          return undefined;
        }
      }
    }

    if (!this.stampSafe(cid, x, y, spawn, must, { role: "building" })) return undefined;

    let doorPt: Pt | undefined;
    if (ent) {
      doorPt = { x: x + ent.dx, y: y + ent.dy };
      for (let dw = 0; dw < ent.w; dw++) {
        const ax = x + ent.dx + dw;
        for (let py = y + ent.dy + 1; py <= footY + 1; py++) {
          if (!this.inb(ax, py)) continue;
          // 타르막 도로 칸은 절대 슬래브로 덮어쓰지 않는다!
          if (apronMat && this.groundMat[this.idx(ax, py)] !== "tarmac") {
            this.paintCell(ax, py, apronMat);
          }
          this.markKeep(ax, py, 1, 1);
        }
      }
      const front = { x: doorPt.x, y: doorPt.y + 1 };
      if (this.walkable(front.x, front.y) && this.reachesAll(spawn, [...must, front])) {
        must.push(front);
      }
    }

    const area: WlArea = {
      name: customLabel ?? BUILDING_KO[cid] ?? k.name ?? cid,
      x,
      y,
      w: k.width,
      h: k.height,
      tag: cid,
      ...(doorPt ? { door: doorPt } : {}),
    };
    areas.push(area);
    return area;
  }

  packBuildingRow(
    candidates: readonly string[],
    x0: number,
    x1: number,
    footY: number,
    spawn: Pt,
    must: Pt[],
    areas: WlArea[],
    gapRange: readonly [number, number] = [1, 2],
    apronMat?: GroundMat,
  ): WlArea[] {
    const out: WlArea[] = [];
    let curX = x0;
    const pool = [...candidates];
    let cursor = 0;
    while (curX + 3 <= x1 && cursor < pool.length * 2) {
      let placedOne: WlArea | undefined;
      for (let i = 0; i < pool.length; i++) {
        const id = pool[(cursor + i) % pool.length]!;
        const sz = this.kitSize(id);
        if (!sz || curX + sz.w - 1 > x1) continue;
        for (let dx = 0; dx <= 2 && curX + dx + sz.w - 1 <= x1; dx++) {
          const area = this.placeBuildingAtFoot(id, curX + dx, footY, spawn, must, areas, apronMat);
          if (area) {
            placedOne = area;
            out.push(area);
            curX = area.x + area.w + this.int(gapRange[0], gapRange[1]);
            cursor = cursor + i + 1;
            break;
          }
        }
        if (placedOne) break;
      }
      if (!placedOne) curX += 2;
    }
    return out;
  }

  /**
   * 끊김 없는 골함석 가로 방벽(wl-w12-corrugated-wall-h, 4×2):
   * 드럼·타이어 땜질 없이 4칸 단위로 채우고, 끝의 1~3칸 잔여 폭도 골함석 기둥+패널 열([0], [0,3], [0,1,3])로 빈틈없이 마감한다.
   */
  buildHorizontalWall(
    x0: number,
    x1: number,
    footY: number,
    gaps: readonly { x0: number; x1: number }[],
    spawn: Pt,
    must: readonly Pt[],
    allowSpikeMix = true,
  ): void {
    const wallKit = this.kits.get("wl-w12-corrugated-wall-h");
    if (!wallKit || footY < 1 || footY >= this.h) return;
    const topY = footY - 1;

    const isBlockedCol = (xx: number): boolean => {
      if (!this.inb(xx, topY) || !this.inb(xx, footY)) return true;
      if (gaps.some((g) => xx >= g.x0 && xx <= g.x1)) return true;
      for (const yy of [topY, footY]) {
        const i = this.idx(xx, yy);
        if (this.occupied[i] || this.keep[i] || this.fixedLower[i] || this.groundMat[i] === "sludge") return true;
        if (layerTileAt(this.map, 3, i) >= 0) return true;
      }
      return false;
    };

    let x = x0;
    let segIdx = 0;
    while (x <= x1) {
      if (isBlockedCol(x)) {
        x++;
        continue;
      }
      let segEnd = x;
      while (segEnd + 1 <= x1 && !isBlockedCol(segEnd + 1)) segEnd++;

      let cur = x;
      while (cur <= segEnd) {
        const rem = segEnd - cur + 1;
        if (rem >= 4) {
          const useSpike = allowSpikeMix && rem >= 8 && segIdx % 4 === 2 && this.kits.has("wl-ogv2-tire-spike-wall");
          const kid = useSpike ? "wl-ogv2-tire-spike-wall" : "wl-w12-corrugated-wall-h";
          if (this.stampSafe(kid, cur, topY, spawn, must, { role: "wall", allowEdge: true })) {
            cur += 4;
            segIdx++;
            continue;
          }
        }
        // 1~3칸 잔여 구간: wl-w12-corrugated-wall-h 의 좌/중/우 패널 열로 정확히 맞춤 마감
        const cols = rem === 3 ? [0, 1, 3] : rem === 2 ? [0, 3] : [0];
        const snaps: CellSnapshot[] = [];
        for (let dx = 0; dx < cols.length; dx++) {
          const srcCol = cols[dx]!;
          for (let ry = 0; ry < 2; ry++) {
            const X = cur + dx;
            const Y = topY + ry;
            snaps.push(this.snapshotCell(X, Y));
            const row = wallKit.rows[ry];
            this.writeKitCell(X, Y, row?.tiles[srcCol] ?? -1, row?.upperTiles?.[srcCol] ?? -1, "wall");
          }
        }
        if (!this.reachesAll(spawn, must)) {
          this.rollback(snaps);
        } else {
          this.placed.push({ id: "wl-w12-corrugated-wall-h", x: cur, y: topY });
          this.counts.set("wl-w12-corrugated-wall-h", (this.counts.get("wl-w12-corrugated-wall-h") ?? 0) + 1);
        }
        cur += cols.length;
      }

      x = segEnd + 1;
    }
  }

  /**
   * 끊김 없는 골함석 세로 방벽(wl-w12-corrugated-wall-v, 1×4):
   * 상단 캡(dy=0) + 중간 몸통 반복(dy=1,2) + 하단 베이스(dy=3)로 어떤 세로 길이든 빈틈없이 모서리 가로벽과 직결한다.
   */
  buildVerticalWall(
    x: number,
    y0: number,
    y1: number,
    gaps: readonly { y0: number; y1: number }[],
    spawn: Pt,
    must: readonly Pt[],
  ): void {
    const wallKit = this.kits.get("wl-w12-corrugated-wall-v");
    if (!wallKit || x < 0 || x >= this.w) return;

    const isBlockedRow = (yy: number): boolean => {
      if (!this.inb(x, yy)) return true;
      if (gaps.some((g) => yy >= g.y0 && yy <= g.y1)) return true;
      const i = this.idx(x, yy);
      if (this.occupied[i] || this.keep[i] || this.fixedLower[i] || this.groundMat[i] === "sludge") return true;
      if (layerTileAt(this.map, 3, i) >= 0) return true;
      return false;
    };

    let y = y0;
    while (y <= y1) {
      if (isBlockedRow(y)) {
        y++;
        continue;
      }
      let segEnd = y;
      while (segEnd + 1 <= y1 && !isBlockedRow(segEnd + 1)) segEnd++;

      const span = segEnd - y + 1;
      const snaps: CellSnapshot[] = [];
      for (let dy = 0; dy < span; dy++) {
        const Y = y + dy;
        const srcRow =
          span === 1
            ? 3
            : dy === 0
              ? 0
              : dy === span - 1
                ? 3
                : 1 + ((dy - 1) % 2);
        snaps.push(this.snapshotCell(x, Y));
        const row = wallKit.rows[srcRow];
        this.writeKitCell(x, Y, row?.tiles[0] ?? -1, row?.upperTiles?.[0] ?? -1, "wall");
      }

      if (!this.reachesAll(spawn, must)) {
        this.rollback(snaps);
      } else {
        this.placed.push({ id: "wl-w12-corrugated-wall-v", x, y });
        this.counts.set("wl-w12-corrugated-wall-v", (this.counts.get("wl-w12-corrugated-wall-v") ?? 0) + 1);
      }

      y = segEnd + 1;
    }
  }

  scatterPropsInBox(
    ids: readonly string[],
    count: number,
    x0: number,
    y0: number,
    x1: number,
    y1: number,
    spawn: Pt,
    must: readonly Pt[],
    pad = 1,
  ): number {
    if (x1 < x0 || y1 < y0 || !ids.length) return 0;
    let n = 0;
    const rotated = rotatePool(ids, this.seed + x0 + y0);
    for (let tries = 0; n < count && tries < count * 42; tries++) {
      const id = rotated[(tries + n) % rotated.length]!;
      const sz = this.kitSize(id);
      if (!sz || x1 - x0 + 1 < sz.w || y1 - y0 + 1 < sz.h) continue;
      const px = this.int(x0, x1 - sz.w + 1);
      const py = this.int(y0, y1 - sz.h + 1);
      if (this.stampSafe(id, px, py, spawn, must, { role: "prop", padX: pad, padY: pad })) {
        n++;
      }
    }
    return n;
  }

  buildToxicHazardZone(
    x0: number,
    y0: number,
    w: number,
    h: number,
    spawn: Pt,
    must: readonly Pt[],
    areas: WlArea[],
    label = "방사능 슬러지 오염지대",
  ): void {
    const pw = Math.max(4, Math.min(w - 2, 6));
    const ph = Math.max(3, Math.min(h - 2, 5));
    const px = x0 + Math.floor((w - pw) / 2);
    const py = y0 + Math.floor((h - ph) / 2);

    for (let yy = py; yy < py + ph; yy++) {
      for (let xx = px; xx < px + pw; xx++) {
        if (!this.inb(xx, yy)) continue;
        const dist = Math.min(xx - px, px + pw - 1 - xx) + Math.min(yy - py, py + ph - 1 - yy);
        if (pw >= 5 && ph >= 4 && dist === 0) continue;
        const i = this.idx(xx, yy);
        if (this.keep[i] || this.occupied[i]) continue;
        this.paintCell(xx, yy, "sludge");
      }
    }
    if (!this.reachesAll(spawn, must)) {
      this.paintRect(px, py, pw, ph, "dust");
    }

    const rimSpots: Pt[] = [
      { x: px - 3, y: py - 1 },
      { x: px + pw, y: py - 1 },
      { x: px - 3, y: py + ph - 2 },
      { x: px + pw, y: py + ph - 2 },
      { x: px, y: py - 3 },
      { x: px + Math.max(0, pw - 3), y: py + ph },
    ];
    this.stampFirst(["wl-w12-mutant-egg-cluster"], rimSpots, spawn, must, { role: "hazard" });
    this.stampFirst(["wl-w12-rad-hazard-drums"], rimSpots.slice().reverse(), spawn, must, { role: "hazard" });
    this.stampFirst(
      ["wl-ogv2-hazmat-barrels-spill", "wl-ogv2-mutant-specimen-vat", "wl-w12-dead-joshua-cactus"],
      rimSpots,
      spawn,
      must,
      { role: "hazard" },
    );

    areas.push({ name: label, x: x0, y: y0, w, h, tag: "toxic-hazard" });
  }
}

function sprinkleSubtleRoadCracks(b: Board): void {
  const crackTiles: number[] = [];
  for (const id of ["road-crack-a", "road-crack-b", "road-crack-c"]) {
    const k = b.kit(id);
    const t = k?.rows[0]?.upperTiles?.[0] ?? k?.rows[0]?.tiles[0] ?? -1;
    if (t >= 0) crackTiles.push(t);
  }
  if (!crackTiles.length) return;
  const used: Pt[] = [];
  for (let y = 2; y < b.h - 2; y++) {
    for (let x = 2; x < b.w - 2; x++) {
      const i = b.idx(x, y);
      if (b.occupied[i] || b.fixedLower[i] || b.groundMat[i] !== "tarmac") continue;
      if (layerTileAt(b.map, 2, i) >= 0 || layerTileAt(b.map, 3, i) >= 0) continue;
      if (hash2(x * 7 + 3, y * 13 + 5, b.seed + 701) > 0.016) continue;
      if (used.some((p) => Math.abs(p.x - x) + Math.abs(p.y - y) < 8)) continue;
      const t = crackTiles[Math.floor(hash2(y, x, b.seed + 709) * crackTiles.length)]!;
      setLayerTileAt(b.map, 2, i, t);
      used.push({ x, y });
    }
  }
}

function fillRemainingPockets(b: Board, kind: WastelandKind, spawn: Pt, must: readonly Pt[]): void {
  const anchorsByKind: Readonly<Record<WastelandKind, readonly string[]>> = {
    shanty: [
      "wl-w12-fuel-tank-skid",
      "wl-w12-burn-barrel-camp",
      "wl-w12-salvage-market-stall",
      "wl-ogv2-scrap-generator",
      "wl-ogv2-caravan-water-trough",
      "wl-ogv2-hydro-planter-trough",
      "wl-w12-dead-joshua-cactus",
    ],
    settlement: [
      "wl-w12-fuel-tank-skid",
      "wl-ogv2-scrap-generator",
      "wl-ogv2-hydro-planter-trough",
      "wl-w12-burn-barrel-camp",
      "wl-w12-dead-joshua-cactus",
      "wl-ogv2-solar-wind-rig",
      "wl-ogv2-weapon-armor-bench",
    ],
    "ruined-city": [
      "wl-w12-fuel-tank-skid",
      "wl-w12-rad-hazard-drums",
      "wl-w12-burn-barrel-camp",
      "wl-w12-dead-joshua-cactus",
      "wl-ogv2-hazmat-barrels-spill",
      "wl-ogv2-scrap-generator",
      "wl-scrap-heap",
    ],
  };
  const smallClutter = [
    "wl-ogv2-weapon-armor-bench",
    "wl-ogv2-oldworld-vending-relic",
    "wl-ogv2-caravan-water-trough",
    "wl-crates",
    "wl-solar-scrap",
  ];

  const isEmptyWindow = (x0: number, y0: number, w: number, h: number): boolean => {
    for (let y = y0; y < y0 + h; y++) {
      for (let x = x0; x < x0 + w; x++) {
        if (!b.inb(x, y)) return false;
        const i = b.idx(x, y);
        if (b.occupied[i] || b.keep[i] || b.groundMat[i] === "sludge" || b.groundMat[i] === "tarmac") {
          return false;
        }
      }
    }
    return true;
  };

  let filled = 0;
  for (let y = 2; y + 4 < b.h - 1 && filled < 12; y += 3) {
    for (let x = 2; x + 5 < b.w - 1 && filled < 12; x += 4) {
      if (!isEmptyWindow(x, y, 5, 4)) continue;
      const pool = rotatePool(anchorsByKind[kind], b.seed + x * 3 + y * 5);
      const placed = b.stampFirst(pool, [{ x: x + 1, y: y + 1 }, { x, y }], spawn, must, {
        role: "prop",
        padX: 1,
        padY: 1,
      });
      if (placed) {
        filled++;
        b.scatterPropsInBox(smallClutter, 1, x, y, Math.min(b.w - 2, x + 5), Math.min(b.h - 2, y + 4), spawn, must, 1);
      }
    }
  }
}

// ─────────────────────────────────────────────────────────────────────────────
// 1. shanty — 황무지 함석 요새 판자촌 (w12-shanty-fortress)
// ─────────────────────────────────────────────────────────────────────────────
function composeShanty(b: Board): { areas: WlArea[]; spawn: Pt; must: Pt[] } {
  const { w: Wd, h: Hd } = b;
  const areas: WlArea[] = [];
  b.fillAllGround("dust");

  const flipX = (b.seed & 2) !== 0;
  // 남쪽 5차선 타르막 국도(북쪽 차선 2줄 + 중앙 보행선 1줄 + 남쪽 차선 2줄 -> 모든 차량이 100% 타르막 위에 안착!)
  const roadY = Hd - 6;
  b.paintRect(0, roadY, Wd, 5, "tarmac");

  const spawn: Pt = { x: 2, y: roadY + 2 };
  const must: Pt[] = [{ x: Wd - 3, y: roadY + 2 }];
  b.markKeep(1, roadY + 2, Wd - 2, 1);

  if (Wd >= 46) {
    const compoundTrim = 10;
    const outerX = flipX ? 1 : Wd - compoundTrim;
    const innerFx0 = flipX ? compoundTrim + 1 : 2;
    const innerFx1 = flipX ? Wd - 3 : Wd - compoundTrim - 2;
    const fy0 = 2;
    const fy1 = roadY - 2;

    const gateCenter = Math.floor((innerFx0 + innerFx1) / 2);
    const gateRoadX = gateCenter - 1; // 2칸 폭 정문 차도 (gateRoadX .. gateRoadX + 1)

    const plazaW = Math.min(16, Math.max(10, Math.floor((innerFx1 - innerFx0) * 0.44)));
    const useTallBgen = Hd >= 36;
    const upperWalkY = useTallBgen ? fy0 + 12 : fy0 + 9;
    const plazaY = upperWalkY + 2;
    const plazaH = Math.min(useTallBgen ? 5 : 7, Math.max(4, Math.min(fy1 - plazaY - 2, Math.floor((fy1 - fy0) * 0.28))));

    const plazaX = Math.max(innerFx0 + 2, Math.min(innerFx1 - plazaW - 1, gateCenter - Math.floor(plazaW / 2)));

    b.paintRect(plazaX, plazaY, plazaW, plazaH, "slab");
    b.paintRect(innerFx0 + 2, upperWalkY, innerFx1 - innerFx0 - 3, 2, "slab");
    // 정문 2칸 진입 포장도로(국도에서 광장까지 직결)
    b.paintRect(gateRoadX, plazaY + plazaH, 2, roadY - (plazaY + plazaH), "slab");

    b.markKeep(innerFx0 + 2, upperWalkY, innerFx1 - innerFx0 - 3, 1);
    b.markKeep(gateRoadX, upperWalkY, 2, roadY - upperWalkY + 2);

    // ── 요새 외벽 둘레 (개방형 게이트하우스가 실제 2칸 진입 도로 위에 정확히 걸터앉고, 사방 골함석 성벽이 빈틈없이 직결!)
    const rearGapX = innerFx0 + 9;
    b.markKeep(rearGapX, fy0 - 1, 2, 3);

    b.stampOpenScrapGatehouse(gateRoadX, fy1, spawn, must, areas, "정문 검문 게이트하우스");
    b.buildHorizontalWall(innerFx0, innerFx1, fy1, [{ x0: gateRoadX - 2, x1: gateRoadX + 3 }], spawn, must);
    b.buildHorizontalWall(innerFx0, innerFx1, fy0 + 1, [{ x0: rearGapX, x1: rearGapX + 1 }], spawn, must);
    b.buildVerticalWall(innerFx0, fy0 + 2, fy1 - 2, [], spawn, must);
    b.buildVerticalWall(innerFx1, fy0 + 2, fy1 - 2, [], spawn, must);

    b.stampSafe("wl-w12-sniper-watchtower", innerFx0 + 1, fy1 - 6, spawn, must, { role: "building" });
    b.stampSafe("wl-w12-sniper-watchtower", innerFx1 - 3, fy0 + 2, spawn, must, { role: "building" });
    b.stampSafe("wl-w12-sandbag-mg-nest", gateRoadX + 3, roadY - 1, spawn, must, { role: "wall" });

    // 외곽 황무지: 독성 슬러지 오염 웅덩이 + 선인장 + 사이렌 타워
    b.buildToxicHazardZone(outerX, Math.max(12, roadY - 13), compoundTrim - 1, 9, spawn, must, areas, "외곽 독성 슬러지 웅덩이");
    b.stampFirst(["wl-w12-dead-joshua-cactus"], [{ x: outerX + 2, y: 3 }, { x: outerX + 1, y: 4 }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-w12-siren-radio-mast", "wl-ogv2-radio-beacon-mast"], [{ x: outerX + 5, y: 5 }, { x: outerX + 1, y: 6 }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-w12-dead-joshua-cactus"], [{ x: outerX + 4, y: roadY - 4 }, { x: outerX + 1, y: roadY - 4 }], spawn, must, { role: "prop" });

    // ── 상단 주력 랜드마크 건물 줄
    const topHeroPool = rotatePool(
      [
        "wl-bgen-overpass-skybridge-shanty",
        "wl-bgen-rustdome-bazaar-arcade",
        "wl-bgen-water-purifier-watchkeep",
        "wl-w12-container-shanty-2f",
        "wl-w12-scrap-saloon-bar",
        "wl-w12-water-purifier-tower",
        "wl-ogv2-bld-scrap-clinic",
        "wl-ogv2-bld-hydro-dome",
      ],
      b.seed - 1,
    );
    b.packBuildingRow(topHeroPool, innerFx0 + 2, innerFx1 - 4, upperWalkY - 1, spawn, must, areas, [1, 1], "slab");

    // ── 중단 좌·우 거처 및 풍력·태양광 발전 지구
    const midFootY = plazaY + plazaH - 1;
    b.packBuildingRow(
      ["wl-w12-wind-solar-station", "wl-container-home", "wl-shack-a"],
      innerFx0 + 2,
      plazaX - 2,
      midFootY,
      spawn,
      must,
      areas,
      [1, 1],
      "dust",
    );
    b.packBuildingRow(
      ["wl-shack-2f", "wl-shack-b", "wl-hut-stove"],
      plazaX + plazaW + 1,
      innerFx1 - 2,
      midFootY,
      spawn,
      must,
      areas,
      [1, 1],
      "dust",
    );

    // ── 중앙 벙커 슬래브 장터 & 모닥불 야영 광장
    b.stampFirst(["wl-w12-salvage-market-stall"], [{ x: plazaX + 1, y: plazaY + 1 }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-ogv2-scrap-barter-stall"], [{ x: plazaX + plazaW - 5, y: plazaY + 1 }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-w12-burn-barrel-camp"], [{ x: plazaX + 1, y: plazaY + plazaH - 3 }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-ogv2-weapon-armor-bench"], [{ x: plazaX + plazaW - 4, y: plazaY + plazaH - 3 }], spawn, must, { role: "prop" });
    areas.push({ name: "고물 거래 장터 광장", x: plazaX, y: plazaY, w: plazaW, h: plazaH, tag: "market-plaza" });

    // ── 하단 성벽 안쪽 연료·발전·수경 구역
    const southYardY0 = midFootY + 2;
    if (fy1 - 2 >= southYardY0 + 1) {
      b.stampFirst(
        ["wl-w12-fuel-tank-skid"],
        [{ x: innerFx0 + 5, y: southYardY0 }, { x: gateRoadX + 5, y: southYardY0 }],
        spawn,
        must,
        { role: "prop" },
      );
      b.scatterPropsInBox(
        [
          "wl-ogv2-scrap-generator",
          "wl-ogv2-hydro-planter-trough",
          "wl-ogv2-caravan-water-trough",
          "wl-ogv2-drum-stove-camp",
          "wl-ogv2-oldworld-vending-relic",
          "wl-w12-in-ammo-crate-stack",
        ],
        5,
        innerFx0 + 2,
        southYardY0,
        innerFx1 - 2,
        fy1 - 2,
        spawn,
        must,
        1,
      );
    }

    areas.push({
      name: "함석 요새 판자촌",
      x: innerFx0,
      y: fy0,
      w: innerFx1 - innerFx0 + 1,
      h: fy1 - fy0 + 1,
      tag: "shanty-fortress",
      door: { x: gateRoadX, y: fy1 },
    });
  } else {
    // 최소 크기(36×28 ~ 45×35) 대응 컴팩트 요새
    const fx0 = 2;
    const fx1 = Wd - 3;
    const fy0 = 2;
    const fy1 = roadY - 2;
    const gateRoadX = Math.floor(Wd / 2) - 1;
    const upperWalkY = fy0 + 8;
    const plazaX = gateRoadX - 5;
    const plazaY = upperWalkY + 2;
    const plazaW = 12;
    const plazaH = Math.max(4, fy1 - plazaY - 2);

    b.paintRect(plazaX, plazaY, plazaW, plazaH, "slab");
    b.paintRect(fx0 + 2, upperWalkY, fx1 - fx0 - 3, 2, "slab");
    b.paintRect(gateRoadX, plazaY + plazaH, 2, roadY - (plazaY + plazaH), "slab");
    b.markKeep(fx0 + 2, upperWalkY, fx1 - fx0 - 3, 1);
    b.markKeep(gateRoadX, upperWalkY, 2, roadY - upperWalkY + 2);

    b.stampOpenScrapGatehouse(gateRoadX, fy1, spawn, must, areas, "정문 검문 게이트하우스");
    b.buildHorizontalWall(fx0, fx1, fy1, [{ x0: gateRoadX - 2, x1: gateRoadX + 3 }], spawn, must);
    b.buildHorizontalWall(fx0, fx1, fy0 + 1, [], spawn, must);
    b.buildVerticalWall(fx0, fy0 + 2, fy1 - 2, [], spawn, must);
    b.buildVerticalWall(fx1, fy0 + 2, fy1 - 2, [], spawn, must);
    b.packBuildingRow(
      ["wl-w12-container-shanty-2f", "wl-w12-scrap-saloon-bar", "wl-w12-water-purifier-tower", "wl-ogv2-bld-scrap-clinic"],
      fx0 + 2,
      fx1 - 2,
      upperWalkY - 1,
      spawn,
      must,
      areas,
      [1, 1],
      "slab",
    );
    b.stampFirst(["wl-w12-salvage-market-stall"], [{ x: plazaX + 1, y: plazaY + 1 }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-w12-burn-barrel-camp"], [{ x: plazaX + plazaW - 4, y: plazaY + 1 }], spawn, must, { role: "prop" });
  }

  // ── 남쪽 5차선 타르막 국도 차량(북 차선 roadY..roadY+1, 남 차선 roadY+3..roadY+4 — 100% 타르막 차선 안!)
  b.stampFirst(["wl-w12-armored-rig-truck"], [{ x: 4, y: roadY }, { x: 6, y: roadY }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-w12-rusted-bus-shelter"], [{ x: Wd - 15, y: roadY }, { x: Wd - 17, y: roadY }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-w12-wrecked-sedan"], [{ x: 12, y: roadY + 3 }, { x: Wd - 9, y: roadY + 3 }], spawn, must, { role: "prop" });

  return { areas, spawn, must };
}

// ─────────────────────────────────────────────────────────────────────────────
// 2. settlement — 볼트 방폭문 전초기지 & 생존자 요새 (w12-vault-outpost)
// ─────────────────────────────────────────────────────────────────────────────
function composeSettlement(b: Board): { areas: WlArea[]; spawn: Pt; must: Pt[] } {
  const { w: Wd, h: Hd } = b;
  const areas: WlArea[] = [];
  b.fillAllGround("dust");

  const flipX = (b.seed & 2) !== 0;
  // 동서 5차선 타르막 대로(roadY..roadY+4) + 양옆 1줄 벙커 슬래브 보도턱 + 중앙 남북 진입 대로
  const roadY = Math.max(19, Math.floor(Hd * 0.6));
  const aveX = Math.floor(Wd / 2) - 2; // 4칸 남북 대로(중앙 2칸 aveX+1..aveX+2 보행축)
  const gateRoadX = aveX + 1;

  b.paintRect(0, roadY, Wd, 5, "tarmac");
  b.paintRect(aveX, roadY, 4, Hd - roadY, "tarmac");
  b.paintRect(1, roadY - 1, Wd - 2, 1, "slab");
  for (let x = 1; x < Wd - 1; x++) {
    if (x < aveX || x >= aveX + 4) b.paintCell(x, roadY + 5, "slab");
  }

  const spawn: Pt = { x: 2, y: roadY + 2 };
  const must: Pt[] = [
    { x: Wd - 3, y: roadY + 2 },
    { x: gateRoadX, y: Hd - 2 },
  ];
  b.markKeep(1, roadY + 2, Wd - 2, 1);
  b.markKeep(gateRoadX, 9, 2, Hd - 10);

  // ── 북쪽 볼트 방폭문 성채 플랫폼 (직사각형 슬래브 — 모서리 챔퍼 흙 노출 원천 제거!)
  const citX0 = 3;
  const citX1 = Wd - 4;
  const citY0 = 2;
  const citY1 = roadY - 2;
  b.paintRect(citX0, citY0, citX1 - citX0 + 1, citY1 - citY0 + 1, "slab");

  const citWalkY = Wd >= 48 && Hd >= 38 ? citY0 + 12 : citY0 + 8;
  b.markKeep(citX0 + 4, citWalkY, Math.max(4, citX1 - citX0 - 7), 1);

  // 1) 북쪽 중앙 랜드마크: Vault 07 방폭 게이트(성채 북벽 중앙에 매립!)
  const vaultX = gateRoadX - 3;
  b.placeBuildingAtFoot(
    "wl-w12-vault-blast-gate",
    vaultX,
    citY0 + 6,
    spawn,
    must,
    areas,
    "slab",
    "볼트 07 방폭 게이트",
  );

  // 2) 성채 4면 골함석 방벽 + 정문 개방형 게이트하우스(실제 중앙 진입로 gateRoadX..gateRoadX+1 위에 직결!)를 먼저 완공!
  b.stampOpenScrapGatehouse(gateRoadX, citY1, spawn, must, areas, "성채 정문 게이트하우스");
  b.buildHorizontalWall(citX0, citX1, citY0 + 1, [{ x0: vaultX, x1: vaultX + 7 }], spawn, must, false);
  b.buildHorizontalWall(citX0, citX1, citY1, [{ x0: gateRoadX - 2, x1: gateRoadX + 3 }], spawn, must);
  b.buildVerticalWall(citX0, citY0 + 2, citY1 - 2, [], spawn, must);
  b.buildVerticalWall(citX1, citY0 + 2, citY1 - 2, [], spawn, must);

  // 성채 내부 모서리 저격 망루(citWalkY 통로 간섭 없이 남서·남동 성벽 코너 직결!) & 정문 앞 기관총 진지
  b.stampSafe("wl-w12-sniper-watchtower", citX0 + 1, citY1 - 5, spawn, must, { role: "building" });
  b.stampSafe("wl-w12-sniper-watchtower", citX1 - 3, citY1 - 5, spawn, must, { role: "building" });
  b.stampFirst(["wl-w12-sandbag-mg-nest"], [{ x: gateRoadX + 4, y: citY1 + 1 }], spawn, must, { role: "wall" });

  // 3) 북쪽 상단 날개 건물 줄 (여유 맵에서는 bgen 정수탑·장터·수송단 본부 + 수경 바이오돔 우선 배치!)
  const topWingFootY = Wd >= 48 && Hd >= 38 ? citY0 + 11 : citY0 + 7;
  const leftWingPool = flipX
    ? ["wl-bgen-water-purifier-watchkeep", "wl-bgen-rustdome-bazaar-arcade", "wl-ogv2-bld-hydro-dome", "wl-ogv2-bld-scrap-clinic", "wl-w12-wind-solar-station"]
    : ["wl-bgen-convoy-garage-depot", "wl-bgen-water-purifier-watchkeep", "wl-ogv2-bld-hydro-dome", "wl-ogv2-bld-water-purifier", "wl-ogv2-bld-scrap-clinic"];
  const rightWingPool = flipX
    ? ["wl-bgen-convoy-garage-depot", "wl-ogv2-bld-hydro-dome", "wl-ogv2-bld-water-purifier", "wl-ogv2-bld-rust-gas-diner", "wl-ogv2-bld-scrap-clinic"]
    : ["wl-bgen-rustdome-bazaar-arcade", "wl-ogv2-bld-hydro-dome", "wl-ogv2-bld-scrap-clinic", "wl-ogv2-bld-rust-gas-diner", "wl-w12-wind-solar-station"];

  b.packBuildingRow(leftWingPool, citX0 + 2, vaultX - 2, topWingFootY, spawn, must, areas, [1, 2], "slab");
  b.packBuildingRow(rightWingPool, vaultX + 9, citX1 - 2, topWingFootY, spawn, must, areas, [1, 2], "slab");

  // 4) 성채 중단·하단 마당 구획 (제염 아치·무전 마스트·교역 매대·모닥불·정비대; 대형 높이 맵에서는 2열 중형 건물 동반!)
  const midFootY = citY1 - 3;
  if (citY1 - citWalkY >= 5) {
    b.stampFirst(
      ["wl-ogv2-rad-decon-arch"],
      [{ x: gateRoadX - 4, y: citWalkY + 1 }, { x: gateRoadX + 3, y: citWalkY + 1 }],
      spawn,
      must,
      { role: "prop" },
    );
    b.stampFirst(
      ["wl-w12-siren-radio-mast", "wl-ogv2-radio-beacon-mast"],
      [{ x: gateRoadX + 3, y: citWalkY + 1 }, { x: gateRoadX - 3, y: citWalkY + 1 }],
      spawn,
      must,
      { role: "prop" },
    );

    if (midFootY - citWalkY >= 6) {
      b.packBuildingRow(
        ["wl-w12-water-purifier-tower", "wl-w12-scrap-saloon-bar", "wl-w12-wind-solar-station"],
        citX0 + 5,
        gateRoadX - 5,
        midFootY,
        spawn,
        must,
        areas,
        [1, 2],
        "slab",
      );
      b.packBuildingRow(
        ["wl-w12-container-shanty-2f", "wl-ogv2-bld-watchtower-sniper"],
        gateRoadX + 6,
        citX1 - 5,
        midFootY,
        spawn,
        must,
        areas,
        [1, 2],
        "slab",
      );
    } else {
      b.stampFirst(
        ["wl-w12-salvage-market-stall"],
        [{ x: citX0 + 6, y: citWalkY + 1 }, { x: citX0 + 5, y: citWalkY + 1 }],
        spawn,
        must,
        { role: "prop" },
      );
      b.stampFirst(
        ["wl-ogv2-scrap-barter-stall"],
        [{ x: citX1 - 9, y: citWalkY + 1 }, { x: gateRoadX + 6, y: citWalkY + 1 }],
        spawn,
        must,
        { role: "prop" },
      );
      b.stampFirst(
        ["wl-w12-burn-barrel-camp"],
        [{ x: citX0 + 12, y: citWalkY + 1 }, { x: gateRoadX - 8, y: citWalkY + 1 }],
        spawn,
        must,
        { role: "prop" },
      );
    }

    // 실내 기물(wl-w12-in-*) 완전 배제 — 순수 야외 정착지 기물만 자연스럽게 분산!
    b.scatterPropsInBox(
      [
        "wl-w12-salvage-market-stall",
        "wl-w12-burn-barrel-camp",
        "wl-ogv2-weapon-armor-bench",
        "wl-ogv2-hydro-planter-trough",
        "wl-ogv2-caravan-water-trough",
        "wl-w12-fuel-tank-skid",
      ],
      5,
      citX0 + 4,
      citWalkY + 1,
      citX1 - 4,
      citY1 - 2,
      spawn,
      must,
      1,
    );
  }

  areas.push({
    name: "볼트 07 방폭문 성채",
    x: citX0,
    y: citY0,
    w: citX1 - citX0 + 1,
    h: citY1 - citY0 + 1,
    tag: "vault-citadel",
    door: { x: gateRoadX, y: citY1 },
  });

  // ── 남서/남동 두 하단 사분면: (A) 개방형 볼트 지휘·수경·의무 구획 + (B) 방사능 격리 구역 & 수송 전초
  const southY0 = roadY + 6;
  const southY1 = Hd - 2;
  const southH = southY1 - southY0 + 1;

  const bunkerLeft = !flipX;
  const bkx0 = bunkerLeft ? 2 : aveX + 5;
  const bkx1 = bunkerLeft ? aveX - 2 : Wd - 3;
  const hzx0 = bunkerLeft ? aveX + 5 : 2;
  const hzx1 = bunkerLeft ? Wd - 3 : aveX - 2;

  if (southH >= 7 && bkx1 - bkx0 >= 14) {
    const bw = Math.min(18, bkx1 - bkx0 - 1);
    const bx = bkx0 + 1;
    const by = southY0;
    const bh = southH;
    // 챔퍼 없는 직사각형 슬래브로 좌·우 벽 하단 흙 노출 제거!
    b.paintRect(bx, by, bw, bh, "slab");
    const bDoorX = bx + Math.floor(bw / 2) - 1;
    b.paintRect(bDoorX, roadY + 5, 2, 1, "slab");
    b.markKeep(bDoorX, roadY + 4, 2, bh + 2);

    for (let wx = bx + 1; wx + 4 <= bx + bw - 1; wx += 4) {
      if (wx <= bDoorX + 1 && wx + 4 > bDoorX) continue;
      b.stampSafe("wl-w12-in-bunker-wall", wx, by, spawn, must, { role: "wall" });
    }
    b.buildVerticalWall(bx, by, by + bh - 1, [], spawn, must);
    b.buildVerticalWall(bx + bw - 1, by, by + bh - 1, [], spawn, must);

    const innerY = by + 3;
    if (innerY + 2 <= by + bh) {
      b.stampFirst(["wl-w12-in-vault-overseer-desk"], [{ x: bx + 2, y: innerY }], spawn, must, { role: "prop" });
      b.stampFirst(["wl-w12-in-hydroponics-rack"], [{ x: bx + bw - 5, y: innerY }], spawn, must, { role: "prop" });
      b.stampFirst(["wl-w12-in-ham-radio-desk"], [{ x: bx + 2, y: by + bh - 2 }], spawn, must, { role: "prop" });
      b.stampFirst(["wl-w12-in-medbay-cot"], [{ x: bDoorX - 3, y: by + bh - 2 }, { x: bDoorX + 2, y: by + bh - 2 }], spawn, must, { role: "prop" });
      b.stampFirst(["wl-w12-in-ration-shelf"], [{ x: bx + bw - 5, y: by + bh - 3 }], spawn, must, { role: "prop" });
    }
    areas.push({
      name: "개방형 볼트 지휘·수경 구획",
      x: bx,
      y: by,
      w: bw,
      h: bh,
      tag: "vault-bunker-bay",
      door: { x: bDoorX, y: by },
    });
  }

  if (southH >= 6 && hzx1 - hzx0 >= 10) {
    const hw = Math.min(11, hzx1 - hzx0);
    const hx = hzx1 - hw + 1;
    b.buildToxicHazardZone(hx, southY0, hw, Math.min(8, southH), spawn, must, areas, "방사능 폐기물 격리 구역");
    if (hx - hzx0 >= 6) {
      b.paintRect(hzx0 + 1, southY0, hx - hzx0 - 2, southH, "slab");
      b.stampFirst(["wl-w12-fuel-tank-skid"], [{ x: hzx0 + 2, y: southY0 + 1 }], spawn, must, { role: "prop" });
      b.stampFirst(["wl-ogv2-scrap-barter-stall", "wl-w12-salvage-market-stall"], [{ x: hzx0 + 2, y: southY1 - 3 }], spawn, must, { role: "prop" });
      b.scatterPropsInBox(
        ["wl-w12-burn-barrel-camp", "wl-w12-dead-joshua-cactus", "wl-ogv2-armored-buggy"],
        2,
        hzx0,
        southY0,
        hx - 1,
        southY1,
        spawn,
        must,
        1,
      );
    }
  }

  // ── 5차선 타르막 대로 위 수송 호송대 (북 차선 roadY..roadY+1, 남 차선 roadY+3..roadY+4 -> 보도 침범 0!)
  b.stampFirst(["wl-w12-armored-rig-truck"], [{ x: 4, y: roadY }, { x: aveX + 6, y: roadY }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-w12-rusted-bus-shelter"], [{ x: Wd - 14, y: roadY + 3 }, { x: 12, y: roadY + 3 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-w12-wrecked-sedan"], [{ x: Math.max(4, aveX - 9), y: roadY + 3 }, { x: aveX + 6, y: roadY + 3 }], spawn, must, { role: "prop" });

  return { areas, spawn, must };
}

// ─────────────────────────────────────────────────────────────────────────────
// 3. ruined-city — 스크랩 하이웨이·주유소 다이너·고철 폐허 도시 (w12-highway-salvage)
// ─────────────────────────────────────────────────────────────────────────────
function composeRuinedCity(b: Board): { areas: WlArea[]; spawn: Pt; must: Pt[] } {
  const { w: Wd, h: Hd } = b;
  const areas: WlArea[] = [];
  b.fillAllGround("dust");

  const hy = Math.floor(Hd * 0.45);
  const vx0 = Math.max(13, Math.floor(Wd * 0.27));
  const vx1 = Math.min(Wd - 16, Math.floor(Wd * 0.67));

  b.paintRect(0, hy, Wd, 5, "tarmac");
  b.paintRect(vx0, 0, 3, Hd, "tarmac");
  b.paintRect(vx1, 0, 3, Hd, "tarmac");

  for (let y = 0; y < Hd; y++) {
    for (let x = 0; x < Wd; x++) {
      if (b.groundMat[b.idx(x, y)] === "tarmac") continue;
      const nearRoad = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(
        ([dx, dy]) => b.inb(x + dx!, y + dy!) && b.groundMat[b.idx(x + dx!, y + dy!)] === "tarmac",
      );
      if (nearRoad) b.paintCell(x, y, "slab");
    }
  }

  // 남북 3차선 도로에서 보행 보호 차선을 오른쪽 열(vx+2)에 두어 왼쪽 2열(vx..vx+1)에 세로 차량이 100% 타르막 안쪽으로 주차되게 한다!
  const spawn: Pt = { x: 2, y: hy + 2 };
  const must: Pt[] = [
    { x: Wd - 3, y: hy + 2 },
    { x: vx0 + 2, y: 2 },
    { x: vx1 + 2, y: Hd - 3 },
  ];
  b.markKeep(1, hy + 2, Wd - 2, 1);
  b.markKeep(vx0 + 2, 1, 1, Hd - 2);
  b.markKeep(vx1 + 2, 1, 1, Hd - 2);

  const topFootY = hy - 2; // y=15 (보도 y=16 바로 위!)
  const botTopY = hy + 6;  // y=23 (보도 y=22 바로 아래!)
  const botFootY = Hd - 2;

  // ── [상단 서쪽 블록 U1] 챔퍼 구멍 없는 직사각형 슬래브(y=2..topFootY)
  b.paintRect(2, 2, vx0 - 3, topFootY - 1, "slab");
  b.packBuildingRow(["wl-husk-h", "wl-husk-tall", "wl-husk-a"], 2, vx0 - 2, topFootY, spawn, must, areas, [1, 1], "slab");
  if (topFootY - 9 >= 5) {
    b.packBuildingRow(["wl-ogv2-bld-scrap-clinic", "wl-husk-e"], 2, vx0 - 2, 6, spawn, must, areas, [1, 2], "slab");
  }
  b.scatterPropsInBox(
    ["wl-rubble-pile", "wl-scrap-heap", "wl-w12-burn-barrel-camp", "wl-lamp-broken"],
    3,
    2,
    2,
    vx0 - 2,
    Math.max(4, topFootY - 8),
    spawn,
    must,
    1,
  );
  areas.push({ name: "붕괴된 고층 시가 블록", x: 2, y: 2, w: vx0 - 3, h: topFootY - 1, tag: "ruined-downtown" });

  // ── [상단 중앙 블록 U2] 하이웨이 주유소 다이너 & 스크랩 살룬 트럭스톱 (보도까지 빈틈없는 슬래브!)
  const u2x0 = vx0 + 4;
  const u2x1 = vx1 - 2;
  b.paintRect(u2x0, 2, u2x1 - u2x0 + 1, topFootY - 1, "slab");
  const pumpRowFootY = Hd >= 36 ? Math.max(11, topFootY - 3) : Math.max(7, topFootY - 5);
  b.markKeep(u2x0, pumpRowFootY + 1, u2x1 - u2x0 + 1, 1);
  b.packBuildingRow(
    ["wl-bgen-convoy-garage-depot", "wl-ogv2-bld-rust-gas-diner", "wl-w12-scrap-saloon-bar", "wl-ogv2-bld-scrap-clinic"],
    u2x0,
    u2x1,
    pumpRowFootY,
    spawn,
    must,
    areas,
    [1, 1],
    "slab",
  );
  b.stampFirst(["wl-w12-fuel-tank-skid"], [{ x: u2x0 + 1, y: topFootY - 2 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-ogv2-armored-buggy"], [{ x: u2x0 + 6, y: topFootY - 2 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-w12-siren-radio-mast"], [{ x: u2x1 - 1, y: topFootY - 4 }, { x: u2x0, y: 2 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-ogv2-oldworld-vending-relic"], [{ x: u2x0 + 1, y: 2 }, { x: u2x1 - 3, y: 2 }], spawn, must, { role: "prop" });
  areas.push({ name: "하이웨이 주유소·살룬 트럭스톱", x: u2x0, y: 2, w: u2x1 - u2x0 + 1, h: topFootY - 1, tag: "gas-truckstop" });

  // ── [상단 동쪽 블록 U3] 녹슨 돔 장터 / 2층 컨테이너 거처 & 정수 타워 초소 (보도까지 빈틈없는 슬래브!)
  const u3x0 = vx1 + 4;
  const u3x1 = Wd - 2;
  b.paintRect(u3x0, 2, u3x1 - u3x0, topFootY - 1, "slab");
  b.packBuildingRow(
    ["wl-bgen-rustdome-bazaar-arcade", "wl-bgen-water-purifier-watchkeep", "wl-w12-container-shanty-2f", "wl-w12-water-purifier-tower", "wl-husk-b"],
    u3x0,
    u3x1,
    topFootY,
    spawn,
    must,
    areas,
    [1, 1],
    "slab",
  );
  b.stampFirst(["wl-w12-sniper-watchtower"], [{ x: u3x1 - 3, y: 2 }, { x: u3x0 + 1, y: 2 }], spawn, must, { role: "building" });
  b.scatterPropsInBox(
    ["wl-w12-burn-barrel-camp", "wl-w12-in-ammo-crate-stack", "wl-ogv2-caravan-water-trough"],
    3,
    u3x0,
    2,
    u3x1 - 1,
    Math.max(4, topFootY - 7),
    spawn,
    must,
    1,
  );

  // ── [하단 서쪽 블록 L1] 개방형 게이트하우스가 정문 통로를 감싸는 밀폐형 고철 기지(botTopY 부터 직결 슬래브!)
  const l1x0 = 2;
  const l1x1 = vx0 - 2;
  if (botFootY - botTopY >= 8 && l1x1 - l1x0 >= 9) {
    const gateRoadX = l1x0 + Math.floor((l1x1 - l1x0) / 2);
    const wallFootY = botTopY + 3;
    b.paintRect(l1x0, botTopY, l1x1 - l1x0 + 1, botFootY - botTopY + 1, "slab");
    b.markKeep(gateRoadX, hy + 4, 2, 7);

    b.stampOpenScrapGatehouse(gateRoadX, wallFootY, spawn, must, areas, "고철 기지 정문 게이트하우스");
    b.buildHorizontalWall(l1x0, l1x1, wallFootY, [{ x0: gateRoadX - 2, x1: gateRoadX + 3 }], spawn, must, false);
    b.buildVerticalWall(l1x0, wallFootY + 1, botFootY, [], spawn, must);
    b.buildVerticalWall(l1x1, wallFootY + 1, botFootY, [], spawn, must);

    b.stampFirst(["wl-w12-rusted-bus-shelter"], [{ x: l1x0 + 2, y: botFootY - 2 }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-w12-salvage-market-stall"], [{ x: l1x0 + 1, y: wallFootY + 2 }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-ogv2-scrap-barter-stall"], [{ x: l1x1 - 4, y: wallFootY + 2 }], spawn, must, { role: "prop" });
    areas.push({
      name: "버스 바리케이드 고철 기지",
      x: l1x0,
      y: botTopY,
      w: l1x1 - l1x0 + 1,
      h: botFootY - botTopY + 1,
      tag: "salvage-yard",
      door: { x: gateRoadX, y: wallFootY },
    });
  }

  // ── [하단 중앙 블록 L2] 볼트 방폭 게이트 벙커 · 풍력 태양광 스테이션 (botTopY 부터 직결 슬래브 — 1칸 흙 띠 제거!)
  const l2x0 = vx0 + 4;
  const l2x1 = vx1 - 2;
  if (botFootY - botTopY >= 7 && l2x1 - l2x0 >= 10) {
    b.paintRect(l2x0, botTopY, l2x1 - l2x0 + 1, botFootY - botTopY + 1, "slab");
    b.packBuildingRow(
      ["wl-w12-vault-blast-gate", "wl-w12-wind-solar-station", "wl-ogv2-bld-hydro-dome"],
      l2x0,
      l2x1,
      botFootY - 2,
      spawn,
      must,
      areas,
      [1, 1],
      "slab",
    );
    b.scatterPropsInBox(
      [
        "wl-ogv2-rad-decon-arch",
        "wl-ogv2-scrap-generator",
        "wl-ogv2-drum-stove-camp",
        "wl-ogv2-weapon-armor-bench",
      ],
      4,
      l2x0 + 1,
      botTopY + 1,
      l2x1 - 1,
      botFootY - 8,
      spawn,
      must,
      1,
    );
    areas.push({ name: "하이웨이 벙커·발전 구획", x: l2x0, y: botTopY, w: l2x1 - l2x0 + 1, h: botFootY - botTopY + 1, tag: "bunker-power" });
  }

  // ── [하단 동쪽 블록 L3] 독성 슬러지 분화구 & 변이체 알 군락 + 여호수아 황무지
  const l3x0 = vx1 + 4;
  const l3x1 = Wd - 2;
  if (botFootY - botTopY >= 7 && l3x1 - l3x0 >= 8) {
    b.buildToxicHazardZone(
      l3x0,
      botTopY + 1,
      l3x1 - l3x0,
      Math.min(10, botFootY - botTopY - 2),
      spawn,
      must,
      areas,
      "독성 슬러지 분화구·변이 군락",
    );
    b.stampFirst(["wl-ogv2-tire-spike-wall"], [{ x: l3x0 + 1, y: botTopY }], spawn, must, { role: "wall" });
    b.scatterPropsInBox(
      [
        "wl-w12-dead-joshua-cactus",
        "wl-w12-mutant-egg-cluster",
        "wl-w12-rad-hazard-drums",
        "wl-ogv2-mutant-specimen-vat",
      ],
      4,
      l3x0,
      botTopY + 2,
      l3x1,
      botFootY,
      spawn,
      must,
      1,
    );
  }

  // ── 스크랩 하이웨이 차선 위 차량(모든 바퀴와 차체가 100% 타르막 내부에 정렬!)
  b.stampFirst(["wl-w12-armored-rig-truck"], [{ x: 4, y: hy }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-w12-armored-rig-truck"], [{ x: vx1 + 5, y: hy + 3 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-w12-rusted-bus-shelter"], [{ x: u2x0 + 6, y: hy + 3 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-w12-wrecked-sedan"], [{ x: vx1 - 6, y: hy }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-w12-wrecked-sedan"], [{ x: Wd - 7, y: hy }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-w12-sandbag-mg-nest"], [{ x: vx0 - 5, y: hy + 3 }], spawn, must, { role: "wall" });
  // 세로 도로(vx0..vx0+2, vx1..vx1+2)에서 x=vx0 / x=vx1 은 2칸 폭 차량이 100% 타르막 위에 놓인다!
  b.stampFirst(["wl-car-rust-v"], [{ x: vx1, y: botTopY + 3 }, { x: vx0, y: 5 }], spawn, must, { role: "prop" });

  for (const lx of [u2x0, u2x1, u3x0]) {
    if (lx < Wd - 2) b.stampSafe("wl-lamp-broken", lx, hy - 3, spawn, must, { role: "prop" });
  }

  areas.push({ name: "스크랩 하이웨이 폐허 구역", x: 0, y: 0, w: Wd, h: Hd, tag: "ruined-city" });
  return { areas, spawn, must };
}

/** 맵 한 장을 짠다. 땅·2층·3층·4층을 덮어쓴다(이벤트는 건드리지 않는다). tileset 은 번들 wasteland_ruins 사본. */
export function composeWastelandMap(map: GameMap, tileset: TilesetDef, kind: WastelandKind, seed: number): WlComposeResult {
  const b = new Board(map, tileset, seed + (kind === "settlement" ? 0 : kind === "ruined-city" ? 7919 : 15887));
  const total = map.width * map.height;
  for (let i = 0; i < total; i++) {
    setLayerTileAt(map, 1, i, -1);
    setLayerTileAt(map, 2, i, -1);
    setLayerTileAt(map, 3, i, -1);
    setLayerTileAt(map, 4, i, -1);
  }

  const out =
    kind === "settlement"
      ? composeSettlement(b)
      : kind === "ruined-city"
        ? composeRuinedCity(b)
        : composeShanty(b);

  fillRemainingPockets(b, kind, out.spawn, out.must);
  sprinkleSubtleRoadCracks(b);
  applyComposerPlacements(map, tileset, b.placements);

  const counts = new Map<string, number>();
  for (const p of b.placed) {
    const short = p.id.replace(/^wl-/, "");
    counts.set(short, (counts.get(short) ?? 0) + 1);
  }
  const top = [...counts.entries()]
    .sort((a, c) => c[1] - a[1])
    .slice(0, 8)
    .map(([id, n]) => `${id}×${n}`)
    .join(", ");

  return {
    kind,
    seed,
    placed: b.placed,
    areas: out.areas,
    spawn: out.spawn,
    skipped: b.skipped,
    summary: `${WASTELAND_KIND_KO[kind]} ${map.width}×${map.height} (seed ${seed}) — 구역 ${out.areas.length}곳 · 기물 ${b.placed.length}개(${top})`,
  };
}

/** 구역·건물을 맵 이름표로 남긴다(옛 wl-area 이름표는 지운다). */
export function labelWastelandAreas(map: GameMap, areas: readonly WlArea[]): string[] {
  map.locations = (map.locations ?? []).filter((l) => !(l.tags ?? []).includes("wl-area"));
  const lines: string[] = [];
  const seen = new Map<string, number>();
  for (const a of areas) {
    const n = (seen.get(a.name) ?? 0) + 1;
    seen.set(a.name, n);
    const name = n > 1 ? `${a.name} ${n}` : a.name;
    const note = a.door ? `문 (${a.door.x},${a.door.y}) · 문 앞 접근칸 (${a.door.x},${a.door.y + 1})` : "구역";
    const added = addMapLocation(map, {
      name,
      x: a.x,
      y: a.y,
      w: a.w,
      h: a.h,
      note,
      tags: ["wl-area", COMPOSED_LAYOUT_TAG, a.tag],
    });
    if (added.ok) lines.push(a.door ? `${name} 문 (${a.door.x},${a.door.y})` : name);
  }
  return lines;
}

/** 요청 글 → 종류 추정. */
export function wastelandKindFromText(text: string): WastelandKind {
  if (/좀비|폐허\s*(?:도시|거리|고속도로)|버려진\s*도시|하이웨이|ruined\s*city|highway|zombie/iu.test(text)) return "ruined-city";
  if (/황무지|판잣집|고철\s*마을|함석\s*요새|wasteland|shanty/iu.test(text)) return "shanty";
  return "settlement";
}
