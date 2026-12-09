// project/steampunkCityComposer.ts
// 스팀펑크 도시(steampunk_city) 구성기 — 용도(거리 street | 공장·역 industrial | 운하 부두 dock | 실내 여섯 가지)·씨앗·맵 크기만 주면 매번 다른 한 장을 짠다.
//
// 왜: 사용자는 옛 시안의 «그림»뿐 아니라 «물건 배치»를 싫어했다(띠 통째 칠한 바닥, 아무 데나 흩은 소품, 막힌 문). 그래서 배치는 모델이 아니라 이 함수가 한다.
//   순서는 계획(구역 줄) → 블록(건물·선로·운하·광장) → 소품(규칙·여백) 이다. 조수는 용도·씨앗·건물만 고른다.
// 조화 규칙(jp_city·캠퍼스 적대 검수 교훈을 그대로 따른다):
//   - 빈 땅마다 쓰임이 있다: 석탄 마당·시장·측선·철 울타리 쌈지 공원·공방 마당·하역장·비행선 정박장. 띠 전체를 한 재질로 덮지 않는다 — 변주는 값 잡음 덩이.
//   - 소품은 자기 바닥 위에만(석탄은 석탄재 마당, 노점은 광장 포석, 벤치는 공원·승강장, 계선주는 둑) 놓는다. 발자국 + 여백을 예약하고 겹치지 않는다.
//   - 위층 칸은 한 칸에 하나뿐이다 — 키트끼리 위층이 겹치면 놓지 않는다(가스등 머리가 건물 앞면을 지우지 않게).
//   - 문 칸은 막힘, 바로 아래 접근칸과 그 아래 한 칸은 비운다. 소품 하나를 놓을 때마다 시작 칸 BFS 로 «이미 닿던 칸이 끊기지 않는지» 확인하고, 끊으면 되돌린다.
// 순수 함수다(프로젝트를 모른다). 칸 번호·통행은 호출자가 준 사전(palette)에서 얻는다 — 도구(steampunkCityTools.ts)는 번들 정의에서, QA 스크립트는 구운 JSON 에서.

import {
  createComposerPlacementTracker,
  createDeferredPlacementRecorder,
  type ComposerPlacementTracker,
  type DeferredPlacementRecorder,
  type RecordedStampCell,
} from "./composerPlacements";
import type { StructureKitDef, StructurePlacement } from "./types";
import { discoverComposerKits, resolveLatestKitId, type DiscoverKitsFilter } from "./kitAutoResolve";
import steampunkRoomSpec from "@/assets/steampunkRoomSpec.json" with { type: "json" };

export type SteampunkOutdoorStyle = "street" | "industrial" | "dock";
export type SteampunkRoomStyle = "boiler-room" | "engine-room" | "workshop" | "lab" | "inn" | "tavern";
export type SteampunkStyle = SteampunkOutdoorStyle | SteampunkRoomStyle;
export const STEAMPUNK_OUTDOOR_STYLES: readonly SteampunkOutdoorStyle[] = ["street", "industrial", "dock"];
export const STEAMPUNK_ROOM_STYLES: readonly SteampunkRoomStyle[] = ["boiler-room", "engine-room", "workshop", "lab", "inn", "tavern"];

export interface SteampunkKit {
  readonly id: string;
  readonly name?: string;
  readonly width: number;
  readonly height: number;
  readonly rows: readonly { readonly tiles: readonly number[]; readonly upperTiles?: readonly number[] }[];
  /** 출입구 부품(가로 문 칸 · dy 생략 시 맨 아랫줄) — 없으면 문 없는 소품. */
  readonly door?: { readonly dx: number; readonly dy?: number; readonly w: number };
}

export interface SteampunkAutotilePalette {
  readonly variantMap: Readonly<Record<string, number>>;
  readonly bodies16?: readonly number[];
}

export interface SteampunkPalette {
  /** 한 칸 바닥 조각 이름(cobble, water …) → 칸 번호(애니메이션이면 첫 프레임). 없으면 -1. */
  tile(piece: string): number;
  /** 키트(sp-…) — 없으면 undefined(관문 미통과로 빠진 판). */
  kit(id: string): SteampunkKit | undefined;
  /** 칸이 걸을 수 있는가(번들 통행 표). */
  pass(tile: number): boolean;
  /** Carbon v2 4×4 심리스 바닥 격자(`sp-v2-ter-*` → 16칸). */
  readonly base4x4?: Readonly<Record<string, readonly number[]>>;
  /** Carbon v2 47-블롭 오토타일(`sp-v2-at-*`). */
  readonly autotiles?: Readonly<Record<string, SteampunkAutotilePalette>>;
  /** 칩셋에 새로 구워진 활성 킷을 역할·크기·태그로 동적 발견한다. */
  discover?(filter: DiscoverKitsFilter): string[];
}

export interface SteampunkCell { readonly x: number; readonly y: number }
export interface SteampunkBuilding { readonly name: string; readonly kit: string; readonly rect: { x: number; y: number; w: number; h: number }; readonly doors: SteampunkCell[]; readonly access: SteampunkCell[] }

export interface SteampunkSpec {
  readonly width: number;
  readonly height: number;
  readonly style: SteampunkStyle;
  readonly seed?: number;
  /** 북쪽 건물 줄을 바꾼다(키트 끝말, 예 inn·tavern·shop-gears). 비우면 씨앗이 고른다. 실내에는 쓰지 않는다. */
  readonly buildings?: readonly string[];
}

export interface SteampunkResult {
  readonly lower: number[];
  readonly upper: number[];
  readonly buildings: SteampunkBuilding[];
  readonly start: SteampunkCell;
  /** 맵 출입구(야외: 남쪽 가장자리 걸음 칸 / 실내: 맨 아래 줄 출입구 틈). */
  readonly exits: SteampunkCell[];
  readonly props: { kit: string; x: number; y: number }[];
  /** 구역(이름·용도·사각형) — 도구가 맵 장소로 남긴다. */
  readonly zones: { name: string; use: string; rect: { x: number; y: number; w: number; h: number } }[];
  readonly notes: string[];
  /** 에디터 기물 편집용 배치 목록(source: "ai"). */
  readonly placements?: StructurePlacement[];
}

/** 최소 크기. */
export const STEAMPUNK_MIN_SIZE: Readonly<Record<SteampunkStyle, { w: number; h: number }>> = {
  street: { w: 44, h: 34 }, industrial: { w: 48, h: 40 }, dock: { w: 46, h: 34 },
  "boiler-room": { w: 14, h: 11 }, "engine-room": { w: 16, h: 12 }, workshop: { w: 15, h: 11 }, lab: { w: 14, h: 11 }, inn: { w: 16, h: 12 }, tavern: { w: 16, h: 12 },
};

const BUILDING_NAME: Readonly<Record<string, string>> = {
  "sp-row-3": "연립주택", "sp-row-4": "연립주택", "sp-row-flush-3": "연립주택", "sp-row-soot-3": "노동자 주택", "sp-row-soot-4": "노동자 주택",
  "sp-shop-gears": "부품 가게", "sp-shop-apoth": "약방", "sp-shop-bakery": "빵집", "sp-inn": "여관", "sp-tavern": "선술집",
  "sp-factory": "공장", "sp-boiler-house": "보일러실", "sp-warehouse": "창고", "sp-station": "기차역", "sp-clock-tower": "시계탑",
  "sp-guild-hall": "조합 회관", "sp-workshop": "기계 공방", "sp-lab": "연구소", "sp-pump-house": "펌프장", "sp-dock-warehouse": "부두 창고",
};

function mulberry(seed: number): () => number {
  let s = seed >>> 0;
  return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
function hash2(x: number, y: number, s: number): number {
  let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(s, 2246822519);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
function vnoise(x: number, y: number, g: number, s: number): number {
  const gx = Math.floor(x / g), gy = Math.floor(y / g), fx = (x % g) / g, fy = (y % g) / g;
  const a = hash2(gx, gy, s), b = hash2(gx + 1, gy, s), c = hash2(gx, gy + 1, s), d = hash2(gx + 1, gy + 1, s);
  const sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
  return (a * (1 - sx) + b * sx) * (1 - sy) + (c * (1 - sx) + d * sx) * sy;
}
function pick<T>(rng: () => number, xs: readonly T[]): T { return xs[Math.floor(rng() * xs.length)]!; }
function shuffle<T>(rng: () => number, xs: readonly T[]): T[] {
  const a = [...xs];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [a[i], a[j]] = [a[j]!, a[i]!]; }
  return a;
}

/** 칸 용도 — 소품은 자기 용도 바닥에만 놓는다. */
type Use = "lane" | "walk" | "road" | "plaza" | "yard" | "park" | "rail" | "water" | "quay" | "deck" | "platform" | "pipe" | "bld" | "prop" | "fence" | "floor" | "wall" | "ceil";
interface Rect { x: number; y: number; w: number; h: number }

class Board {
  readonly lower: number[];
  readonly upper: number[];
  readonly use: Use[];
  readonly reserved: boolean[];
  readonly tracker: ComposerPlacementTracker;
  readonly buildings: SteampunkBuilding[] = [];
  readonly props: { kit: string; x: number; y: number }[] = [];
  readonly zones: SteampunkResult["zones"] = [];
  readonly notes: string[] = [];
  /** 소품 단계 BFS 기준 칸(시작 칸). null 이면 연결 검사를 하지 않는다(구조 단계). */
  start: SteampunkCell | null = null;
  /** 바깥 맵 — 소품이 걷는 칸 하나를 세 면으로 가둔 «한 칸 주머니» 를 만들면 놓지 않는다(보도의 통·가로등·환기구 사이 한 칸). */
  openAir = false;
  private exits(x: number, y: number): number { return [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([dx, dy]) => this.walk(x + dx!, y + dy!)).length; }
  constructor(readonly W: number, readonly H: number, readonly pal: SteampunkPalette, ground: number, groundUse: Use) {
    this.lower = new Array(W * H).fill(ground);
    this.upper = new Array(W * H).fill(-1);
    this.use = new Array(W * H).fill(groundUse);
    this.reserved = new Array(W * H).fill(false);
    this.tracker = createComposerPlacementTracker(W, H, { lower: this.lower, upper: this.upper });
  }
  in(x: number, y: number): boolean { return x >= 0 && y >= 0 && x < this.W && y < this.H; }
  t(piece: string): number {
    const id = this.pal.tile(piece);
    if (id < 0) throw new Error(`스팀펑크 칩셋에 바닥 조각 ${piece} 이 없다`);
    return id;
  }
  has(kitId: string): boolean { return !!this.pal.kit(kitId); }
  walk(x: number, y: number): boolean {
    if (!this.in(x, y)) return false;
    const k = y * this.W + x, lo = this.lower[k]!, up = this.upper[k]!;
    return this.pal.pass(lo) && (up < 0 || this.pal.pass(up));
  }
  /** 바닥 칠: 건물·소품·담 칸은 건너뛴다. */
  fill(piece: string, r: Rect, use: Use): void {
    const id = this.t(piece);
    for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) {
      if (!this.in(x, y)) continue;
      const k = y * this.W + x;
      if (this.use[k] === "bld" || this.use[k] === "prop" || this.use[k] === "fence") continue;
      this.lower[k] = id; this.use[k] = use;
    }
  }
  set(piece: string, x: number, y: number, use: Use, layer: "lower" | "upper" = "lower"): void {
    if (!this.in(x, y)) return;
    const k = y * this.W + x;
    if (layer === "lower") this.lower[k] = this.t(piece); else this.upper[k] = this.t(piece);
    this.use[k] = use;
  }
  zone(name: string, use: string, r: Rect): void { this.zones.push({ name, use, rect: { ...r } }); }
  /** topAllow 가 있으면 맨 윗줄은 그 용도(벽면 아랫줄에 등을 대는 키 큰 가구)여야 한다. */
  free(r: Rect, margin: number, allow: readonly Use[], topAllow?: readonly Use[]): boolean {
    for (let y = r.y - margin; y < r.y + r.h + margin; y++) for (let x = r.x - margin; x < r.x + r.w + margin; x++) {
      const inside = x >= r.x && y >= r.y && x < r.x + r.w && y < r.y + r.h;
      if (!this.in(x, y)) { if (inside) return false; continue; }
      const k = y * this.W + x;
      if (inside) { if (!(topAllow && y === r.y ? topAllow : allow).includes(this.use[k]!) || this.reserved[k] || this.upper[k]! >= 0) return false; }
      else if (this.use[k] === "bld" || this.use[k] === "prop" || this.reserved[k]) return false;
    }
    return true;
  }
  reserve(r: Rect): void {
    for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) if (this.in(x, y)) this.reserved[y * this.W + x] = true;
  }
  kitSize(id: string): { w: number; h: number } {
    const k = this.pal.kit(id);
    if (!k) throw new Error(`스팀펑크 칩셋에 키트 ${id} 가 없다`);
    return { w: k.width, h: k.height };
  }
  stamp(kitId: string, x: number, y: number, use: Use): SteampunkKit {
    const kit = this.pal.kit(kitId);
    if (!kit) throw new Error(`스팀펑크 칩셋에 키트 ${kitId} 가 없다`);
    return this.tracker.track(kit.id, x, y, kit.width, kit.height, () => {
      kit.rows.forEach((row, r) => {
        for (let c = 0; c < kit.width; c++) {
          const X = x + c, Y = y + r;
          if (!this.in(X, Y)) continue;
          const k = Y * this.W + X, lo = row.tiles[c] ?? -1, up = row.upperTiles?.[c] ?? -1;
          if (lo < 0 && up < 0) continue;
          if (lo >= 0) this.lower[k] = lo;
          if (up >= 0) this.upper[k] = up;
          // 소품의 별 칸(뒤로 지나가는 윗줄)은 바닥 용도를 그대로 둔다 — 막힌 칸·아래층 조각 칸만 «prop»
          if (use !== "prop" || lo >= 0 || !this.pal.pass(up)) this.use[k] = use;
        }
      });
      return kit;
    });
  }
  private reach(): Set<number> {
    const s = this.start;
    const seen = new Set<number>();
    if (!s || !this.walk(s.x, s.y)) return seen;
    seen.add(s.y * this.W + s.x);
    const q: number[] = [s.y * this.W + s.x];
    while (q.length) {
      const k = q.pop()!, x = k % this.W, y = (k - x) / this.W;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = x + dx, ny = y + dy, nk = ny * this.W + nx;
        if (!this.in(nx, ny) || seen.has(nk) || !this.walk(nx, ny)) continue;
        seen.add(nk); q.push(nk);
      }
    }
    return seen;
  }
  /**
   * 소품 하나: 발자국(+여백)이 비었고, 바닥 용도가 allow 안이고, 위층이 겹치지 않을 때만.
   * 시작 칸이 정해진 뒤(소품 단계)에는 놓은 뒤 BFS 로 «이미 닿던 칸 중 아직 걸을 수 있는 칸이 끊기지 않았는지» 보고, 끊으면 되돌린다.
   */
  prop(kitId: string, x: number, y: number, margin: number, allow: readonly Use[], topAllow?: readonly Use[]): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    const r = { x, y, w: kit.width, h: kit.height };
    if (!this.free(r, margin, allow, topAllow)) return false;
    const before = this.start ? this.reach() : null;
    const ring: [number, number, number][] = [];
    if (this.openAir) for (let yy = y - 1; yy <= y + kit.height; yy++) for (let xx = x - 1; xx <= x + kit.width; xx++) {
      const edge = xx < x || yy < y || xx >= x + kit.width || yy >= y + kit.height;
      if (edge && this.walk(xx, yy)) ring.push([xx, yy, this.exits(xx, yy)]);
    }
    const saved: [number, number, number, Use][] = [];
    for (let yy = y; yy < y + kit.height; yy++) for (let xx = x; xx < x + kit.width; xx++) {
      if (!this.in(xx, yy)) continue;
      const k = yy * this.W + xx; saved.push([k, this.lower[k]!, this.upper[k]!, this.use[k]!]);
    }
    const plLen = this.tracker.placements.length;
    this.stamp(kitId, x, y, "prop");
    if (before) {
      const after = this.reach();
      let cut = ring.some(([xx, yy, was]) => was >= 2 && this.walk(xx, yy) && this.exits(xx, yy) <= 1);
      for (const k of before) { if (!after.has(k) && this.walk(k % this.W, Math.floor(k / this.W))) { cut = true; break; } }
      if (cut) { for (const [k, lo, up, u] of saved) { this.lower[k] = lo; this.upper[k] = up; this.use[k] = u; } this.tracker.truncate(plLen); return false; }
    }
    this.props.push({ kit: kitId, x, y });
    return true;
  }
  /** 같은 소품을 범위 안 여러 자리에 시도해 하나를 놓는다. */
  propNear(kitId: string, spots: readonly [number, number][], margin: number, allow: readonly Use[]): boolean {
    for (const [x, y] of spots) if (this.prop(kitId, x, y, margin, allow)) return true;
    return false;
  }
  building(kitId: string, x: number, y: number): SteampunkBuilding {
    const kit = this.stamp(kitId, x, y, "bld");
    const d = kit.door ?? { dx: Math.floor(kit.width / 2) - 1, w: 2 };
    const doors = Array.from({ length: d.w }, (_, i) => ({ x: x + d.dx + i, y: y + kit.height - 1 }));
    const access = doors.map((c) => ({ x: c.x, y: c.y + 1 }));
    for (const a of access) this.reserve({ x: a.x, y: a.y, w: 1, h: 2 });
    const b = { name: BUILDING_NAME[kitId] ?? kitId, kit: kitId, rect: { x, y, w: kit.width, h: kit.height }, doors, access };
    this.buildings.push(b);
    return b;
  }
  /** 바닥 변주: 큰 덩이 값 잡음으로만(띠 통째·자잘한 점 금지). */
  variety(seed: number): void {
    // 판석 배수 홈(flag-b)은 덩이로 섞으면 점 네 개 상자가 줄지어 보인다(자체 검수) — 아래에서 드문 낱칸으로만 섞는다.
    const swaps: [string, string, number, number][] = [["cobble", "cobble-b", 0.66, 6], ["cinder", "cinder-b", 0.62, 6]];
    for (const [base, alt, cut, g] of swaps) {
      const a = this.pal.tile(base), b = this.pal.tile(alt);
      if (a < 0 || b < 0) continue;
      for (let y = 0; y < this.H; y++) for (let x = 0; x < this.W; x++) {
        const k = y * this.W + x;
        if (this.lower[k] !== a) continue;
        const n = vnoise(x + 300, y + 300, g, seed + base.length) * 0.8 + vnoise(x + 300, y + 300, 2, seed + 9) * 0.2;
        if (n > cut) this.lower[k] = b;
      }
    }
    const fl = this.pal.tile("flag"), flb = this.pal.tile("flag-b");
    if (fl >= 0 && flb >= 0) for (let y = 0; y < this.H; y++) for (let x = 0; x < this.W; x++) {
      const k = y * this.W + x;
      if (this.lower[k] === fl && hash2(x, y, seed + 77) < 0.025) this.lower[k] = flb;
    }
    // 낱칸 변주(화풍 정렬 2026-10-14): 같은 16px 무늬 반복을 깨는 금 간 돌·그을린 벽돌·잔돌 적은 마당 — 이음새 없이 이어지는 칸이라 낱칸으로 흩는다.
    const singles: [string, string, number][] = [["cobble", "cobble-c", 0.16], ["flag", "flag-c", 0.07], ["brickpave", "brickpave-b", 0.22], ["cinder", "cinder-c", 0.3]];
    for (const [base, alt, p] of singles) {
      const a = this.pal.tile(base), b = this.pal.tile(alt);
      if (a < 0 || b < 0) continue;
      for (let y = 0; y < this.H; y++) for (let x = 0; x < this.W; x++) {
        const k = y * this.W + x;
        if (this.lower[k] === a && hash2(x, y, seed + base.length * 13 + 5) < p) this.lower[k] = b;
      }
    }
    // 기름 밴 자갈: 공장 앞·선로 곁 자갈에 드문 덩이
    const cob = this.pal.tile("cobble"), oil = this.pal.tile("cobble-oil");
    if (cob >= 0 && oil >= 0) for (let y = 0; y < this.H; y++) for (let x = 0; x < this.W; x++) {
      const k = y * this.W + x;
      if (this.lower[k] === cob && vnoise(x + 50, y + 50, 4, seed + 31) > 0.8 && hash2(x, y, seed) < 0.7) this.lower[k] = oil;
    }
  }
}

function kitIdOf(name: string): string { return name.startsWith("sp-") ? name : `sp-${name}`; }

/** 가스 가로등: 보도 바깥 줄(y)을 따라 step 칸마다 — 문 접근칸·위층이 겹치면 옆 칸으로 한 칸 민다. */
function lampsAlong(b: Board, x0: number, x1: number, footY: number, step: number, allow: readonly Use[], kit = "sp-gas-lamp"): number {
  let n = 0;
  const h = b.has(kit) ? b.kitSize(kit).h : 3;
  for (let x = x0; x <= x1; x += step) {
    if (b.propNear(kit, [[x, footY - h + 1], [x + 1, footY - h + 1], [x - 1, footY - h + 1]], 0, allow)) n++;
  }
  return n;
}

/** 철 울타리 쌈지 공원: 사각형 둘레 철 울타리(동서 fence, 남북 fence-v), 북쪽 가운데 출입구 2칸, 안은 풀 + 플라타너스 + 벤치 + 화분. */
function pocketPark(b: Board, rng: () => number, r: Rect, gateSide: "n" | "s" = "n"): void {
  b.fill("grass", { x: r.x + 1, y: r.y + 1, w: r.w - 2, h: r.h - 2 }, "park");
  b.zone("쌈지 공원", "철 울타리 공원", r);
  const gx = r.x + Math.floor(r.w / 2) - 1;
  const gy = gateSide === "n" ? r.y : r.y + r.h - 1;
  for (let x = r.x; x < r.x + r.w; x++) {
    for (const y of [r.y, r.y + r.h - 1]) {
      if (y === gy && (x === gx || x === gx + 1)) { b.fill("flag", { x, y, w: 1, h: 1 }, "walk"); continue; }
      if (b.has("sp-fence")) b.stamp("sp-fence", x, y, "fence");
    }
  }
  for (let y = r.y + 1; y < r.y + r.h - 1; y++) for (const x of [r.x, r.x + r.w - 1]) if (b.has("sp-fence-v")) b.stamp("sp-fence-v", x, y, "fence");
  // 출입구 안쪽 한 칸은 비운다
  b.reserve({ x: gx, y: gateSide === "n" ? r.y + 1 : r.y + r.h - 2, w: 2, h: 1 });
  const ix0 = r.x + 1, ix1 = r.x + r.w - 2, iy0 = r.y + 1, iy1 = r.y + r.h - 2;
  // 나무: 안쪽 북서·남동(또는 반대) 모퉁이에 — 출입구에서 비켜
  const left = rng() < 0.5;
  b.propNear("sp-plane-tree", [[left ? ix0 : ix1 - 1, iy0], [left ? ix0 + 1 : ix1 - 2, iy0]], 0, ["park"]);
  if (r.w >= 10) b.propNear("sp-plane-tree", [[left ? ix1 - 1 : ix0, iy1 - 2], [left ? ix1 - 2 : ix0 + 1, iy1 - 2]], 0, ["park"]);
  // 가운데 분수 또는 벤치 둘
  const cx = r.x + Math.floor(r.w / 2);
  if (r.w >= 9 && r.h >= 7 && rng() < 0.5) b.prop("sp-fountain", cx - 1, Math.floor((iy0 + iy1) / 2), 1, ["park"]);
  b.propNear("sp-bench", [[cx - 1, iy1], [cx - 3, iy1], [cx + 1, iy1]], 0, ["park"]);
  b.propNear("sp-bench", [[left ? ix1 - 1 : ix0, Math.floor((iy0 + iy1) / 2)], [left ? ix1 - 1 : ix0, iy1 - 1]], 0, ["park"]);
  b.propNear("sp-planter", [[left ? ix1 : ix0, iy0], [left ? ix1 : ix0, iy1]], 0, ["park"]);
}

// ───────────────────────── 북쪽 건물 줄 공통 ─────────────────────────
interface RowPlan { ids: string[]; gaps: number[] }
/** 왼쪽부터 건물을 밑변(baseY)에 맞춰 세운다. gap 0 은 어깨를 붙인 연립, 1~2 칸 틈은 골목(바닥 piece). */
function buildingRow(b: Board, plan: RowPlan, x0: number, baseY: number): SteampunkBuilding[] {
  const out: SteampunkBuilding[] = [];
  let x = x0;
  plan.ids.forEach((id, i) => {
    const sz = b.kitSize(id);
    out.push(b.building(id, x, baseY - sz.h + 1));
    x += sz.w + (plan.gaps[i] ?? 0);
  });
  return out;
}
function rowWidth(b: Board, plan: RowPlan): number { return plan.ids.reduce((s, id, i) => s + b.kitSize(id).w + (i < plan.ids.length - 1 ? plan.gaps[i] ?? 0 : 0), 0); }
/** 폭 W 안에 들어가게 뒤에서부터 뺀다. */
function fitRow(b: Board, plan: RowPlan, W: number): RowPlan {
  const p = { ids: [...plan.ids], gaps: [...plan.gaps] };
  while (p.ids.length > 1 && rowWidth(b, p) > W) { p.ids.pop(); p.gaps.pop(); }
  return p;
}
/** 남는 폭을 양끝 연립 주택으로 메운다 — 가운데 정렬로 생긴 양옆 빈 석탄재 공터(QA S1·D2). 앞·뒤 번갈아 골목 2칸을 두고 붙인다. */
function padRow(b: Board, rng: () => number, plan: RowPlan, W: number, fillers: readonly string[]): RowPlan {
  let p = { ids: [...plan.ids], gaps: [...plan.gaps.slice(0, Math.max(0, plan.ids.length - 1))] };
  const fs = fillers.map(kitIdOf).filter((id) => b.has(id));
  if (!fs.length) return plan;
  for (let i = 0, front = rng() < 0.5; i < 8; i++, front = !front) {
    const id = pick(rng, fs);
    const tryP = front ? { ids: [id, ...p.ids], gaps: [2, ...p.gaps] } : { ids: [...p.ids, id], gaps: [...p.gaps, 2] };
    if (rowWidth(b, tryP) <= W - 2) p = tryP;
  }
  return p;
}
/** 묶음 소품: 사각형 가운데에서 가까운 빈 자리부터 하나씩(흩뿌리지 않고 한 덩이로). */
function cluster(b: Board, r: Rect, kits: readonly string[], allow: readonly Use[], margin = 0): number {
  const cx = r.x + r.w / 2, cy = r.y + r.h / 2; let n = 0;
  for (const kit of kits) {
    if (!b.has(kit)) continue;
    const s = b.kitSize(kit), spots: [number, number][] = [];
    for (let y = r.y; y + s.h <= r.y + r.h; y++) for (let x = r.x; x + s.w <= r.x + r.w; x++) spots.push([x, y]);
    spots.sort((a, c) => Math.hypot(a[0] + s.w / 2 - cx, a[1] + s.h / 2 - cy) - Math.hypot(c[0] + s.w / 2 - cx, c[1] + s.h / 2 - cy));
    if (b.propNear(kit, spots, margin, allow)) n++;
  }
  return n;
}
/** 건물 줄 위(뒷마당) 빈 칸: 키 낮은 건물 위에 생긴 2줄 이상 틈에 뒷마당 소품 하나(통·상자·석탄). */
function backyards(b: Board, rng: () => number, blds: readonly SteampunkBuilding[]): void {
  // 건물 사이 골목 안쪽(건물 벽에 붙여)에만 통·상자 하나 — 지붕 위 빈 땅에 두면 «지붕 위 상자»로 읽혔다(자체 검수).
  for (let i = 0; i < blds.length - 1; i++) {
    const a = blds[i]!, c = blds[i + 1]!, gx = a.rect.x + a.rect.w, gw = c.rect.x - gx;
    if (gw < 2) continue;
    const kit = pick(rng, ["sp-barrel", "sp-barrel", "sp-crate-in"]);
    if (!b.has(kit)) continue;
    const sz = b.kitSize(kit), bottom = Math.min(a.rect.y + a.rect.h, c.rect.y + c.rect.h) - 2;
    b.propNear(kit, [[gx, bottom - sz.h + 1], [gx + gw - sz.w, bottom - sz.h + 1]], 0, ["lane", "yard"]);
  }
}

/** 이 폭까지의 틈은 골목이다 — 건물 밑변 줄에서 가로 담으로 닫는다. 더 넓으면 옆 마당이라 열어 두고 지붕 뒤만 세로 담으로 닫는다. */
const ALLEY_MAX = 3;
/**
 * 건물 줄 뒤를 닫는다 — 지붕 뒤 석탄재 마당은 보이기만 하고 걸어 들어가지 못한다.
 * 왜(2026-11-13 r2s-fun 플레이): 건물 사이 골목이 보도에서 맵 윗변까지 뚫려 있어 플레이어가 지붕 뒤 두 줄을 걸어 다녔다 — 어디로도 가지 않는 길이다.
 * 소품을 다 놓은 뒤에 부른다(굴뚝·물탱크가 선 칸은 이미 막혀 있어 건너뛴다).
 */
function closeRowBack(b: Board): void {
  if (!b.has("sp-fence")) return;
  const post = (kit: string, x: number, y: number) => { if (b.walk(x, y)) b.stamp(kit, x, y, "fence"); };
  const side = b.has("sp-fence-v") ? "sp-fence-v" : "sp-fence";
  // 쓰임 없는 땅(석탄재 마당·골목 바닥) — 길·보도·광장이 지붕 뒤로 지나가는 줄(역 앞 건물 줄)은 닫지 않는다.
  const idle = (x: number, y: number) => !b.in(x, y) || b.use[y * b.W + x] === "lane" || b.use[y * b.W + x] === "yard" || b.use[y * b.W + x] === "prop";
  for (const baseY of new Set(b.buildings.map((d) => d.rect.y + d.rect.h - 1))) {
    const row = b.buildings.filter((d) => d.rect.y + d.rect.h - 1 === baseY).sort((a, c) => a.rect.x - c.rect.x);
    if (!row.every((d) => Array.from({ length: d.rect.w }, (_, i) => idle(d.rect.x + i, d.rect.y - 1)).every(Boolean))) continue;
    const gaps = row.map((d, i) => ({ x0: i ? row[i - 1]!.rect.x + row[i - 1]!.rect.w : 0, x1: d.rect.x - 1, l: i ? row[i - 1] : undefined, r: d as SteampunkBuilding | undefined }));
    const last = row[row.length - 1]!;
    gaps.push({ x0: last.rect.x + last.rect.w, x1: b.W - 1, l: last, r: undefined });
    for (const g of gaps) {
      if (g.x1 < g.x0) continue;
      if (g.x1 - g.x0 + 1 <= ALLEY_MAX) { for (let x = g.x0; x <= g.x1; x++) post("sp-fence", x, baseY); continue; }
      if (g.l) for (let y = 0; y < g.l.rect.y; y++) post(side, g.x0, y);
      if (g.r) for (let y = 0; y < g.r.rect.y; y++) post(side, g.x1, y);
    }
  }
}

// ───────────────────────── 거리 ─────────────────────────
function composeStreet(b: Board, rng: () => number, want: readonly string[]): SteampunkCell {
  const { W, H } = b;
  // ① 북쪽 건물 줄: 연립 한 덩이(어깨 붙임) · 골목 · 가게 둘 · 골목 · 여관/조합 회관 · 골목 · 선술집
  const terrace = pick(rng, [["row-3", "row-flush-3", "row-4"], ["row-4", "row-flush-3", "row-3"], ["row-3", "row-4"]]);
  const shops = shuffle(rng, ["shop-gears", "shop-apoth", "shop-bakery"]).slice(0, 2);
  const big = pick(rng, ["inn", "guild-hall"]);
  let ids = want.length ? want.map(kitIdOf) : [...terrace, ...shops, big, "tavern"].map(kitIdOf);
  ids = ids.filter((id) => b.has(id));
  const gaps = want.length ? ids.map(() => 2) : ids.map((_, i) => i < terrace.length - 1 ? 0 : 2);
  let plan = fitRow(b, { ids, gaps }, W - 2);
  if (rowWidth(b, plan) < W - 14 && b.has("sp-clock-tower") && !plan.ids.includes("sp-clock-tower")) plan = { ids: [...plan.ids, "sp-clock-tower"], gaps: [...plan.gaps.slice(0, plan.ids.length - 1), 2, 0] };
  plan = fitRow(b, plan, W - 2);
  if (!want.length) plan = padRow(b, rng, plan, W, ["row-3", "row-4", "row-soot-3"]);
  const maxH = Math.max(...plan.ids.map((id) => b.kitSize(id).h));
  const baseY = maxH;                                     // 맨 윗줄(0)은 뒷골목
  const left = Math.max(1, Math.floor((W - rowWidth(b, plan)) / 2));
  b.fill("cinder", { x: 0, y: 0, w: W, h: baseY + 1 }, "lane");
  b.zone("뒷골목·뒷마당", "건물 뒤 석탄재 마당", { x: 0, y: 0, w: W, h: baseY });
  const blds = buildingRow(b, plan, left, baseY);
  // 골목: 건물 사이 틈을 자갈로(보도 → 뒷골목)
  for (let i = 0; i < blds.length - 1; i++) {
    const a = blds[i]!, c = blds[i + 1]!, gx = a.rect.x + a.rect.w, gw = c.rect.x - gx;
    if (gw > 0) b.fill("cobble", { x: gx, y: 0, w: gw, h: baseY + 1 }, "lane");
  }
  // ② 북쪽 보도 3줄 + 연석 · 차도 5줄(둘째·셋째 줄 노면 궤도) · 연석 · 남쪽 보도 — 6줄 차도는 빈 검은 띠였다(QA S2)
  const sw0 = baseY + 1;
  b.fill("flag", { x: 0, y: sw0, w: W, h: 3 }, "walk");
  b.fill("curb-s", { x: 0, y: sw0 + 3, w: W, h: 1 }, "walk");
  const r0 = sw0 + 4, RH = 5;
  b.fill("cobble", { x: 0, y: r0, w: W, h: RH }, "road");
  b.fill("tram-n", { x: 0, y: r0 + 1, w: W, h: 1 }, "road");
  b.fill("tram-s", { x: 0, y: r0 + 2, w: W, h: 1 }, "road");
  b.zone("큰길", "자갈 차도 + 노면 궤도", { x: 0, y: r0, w: W, h: RH });
  b.fill("curb-n", { x: 0, y: r0 + RH, w: W, h: 1 }, "walk");
  const sw1 = r0 + RH + 1;
  b.fill("flag", { x: 0, y: sw1, w: W, h: H - sw1 }, "walk");
  // ③ 남쪽: 판석 보도 위에 벽돌 시장 광장(판석 테 1칸 안쪽) + 쌈지 공원 — 벽돌 바닥은 광장에만
  const p0 = sw1 + 1, p1 = H - 2;
  const parkW = Math.min(12, Math.max(9, Math.floor(W / 4)));
  const parkEast = rng() < 0.5;
  const park: Rect = { x: parkEast ? W - parkW - 1 : 1, y: p0 + 1, w: parkW, h: Math.min(9, p1 - p0) };
  const mx0 = parkEast ? 1 : park.x + park.w + 1, mx1 = parkEast ? park.x - 2 : W - 2;
  b.fill("brickpave", { x: mx0 + 1, y: p0 + 1, w: mx1 - mx0 - 1, h: p1 - p0 }, "plaza");
  b.zone("시장 광장", "노점·기념비 광장", { x: mx0, y: p0, w: mx1 - mx0 + 1, h: p1 - p0 + 1 });
  const start = { x: Math.floor((mx0 + mx1) / 2), y: H - 1 };
  // 판석 건널목 두 곳: 광장 가운데 열 · 공원 출입구 열(궤도 두 줄은 그대로 지나간다). 전차 자리는 비켜 둔다.
  const tramX = Math.max(1, Math.min(W - 6, Math.floor(W * (0.25 + rng() * 0.5))));
  const crossXs = [start.x - 1, park.x + Math.floor(park.w / 2) - 1].filter((x) => x + 1 < tramX - 1 || x > tramX + 4);
  for (const x of crossXs) for (const y of [r0, r0 + 3, r0 + 4]) b.fill("flag", { x, y, w: 2, h: 1 }, "walk");
  for (const x of crossXs) b.zone("건널목", "판석 건널목", { x, y: r0, w: 2, h: RH });
  b.start = start;
  // ── 소품(이제부터 BFS 연결 검사) ──
  pocketPark(b, rng, park, "n");
  // 광장 가운데: 톱니 기념비(또는 분수) + 네 모퉁이 광장 가스등 + 벤치 둘
  const cx = Math.floor((mx0 + mx1) / 2) + Math.floor(rng() * 3) - 1, cy = p0 + Math.floor((p1 - p0) / 2) + 1;
  const mono = rng() < 0.6 && b.has("sp-gear-monument") ? "sp-gear-monument" : "sp-fountain";
  const ms = b.kitSize(mono);
  const mx = cx - Math.floor(ms.w / 2), my = cy - ms.h + 1;
  if (b.prop(mono, mx, my, 1, ["plaza"])) {
    // 광장 가스등은 대각 두 모퉁이에만(네 개를 붙이면 기둥 숲처럼 보였다 — 자체 검수)
    for (const [lx, ly] of [[mx - 2, my - 2], [mx + ms.w + 1, my + ms.h - 1]] as const) b.prop("sp-plaza-lamp", lx, ly, 0, ["plaza"]);
    b.propNear("sp-bench", [[mx, my + ms.h + 1], [mx - 1, my + ms.h + 1]], 0, ["plaza"]);
    b.propNear("sp-bench", [[mx + ms.w - 2, my - 2], [mx + ms.w - 1, my - 2]], 0, ["plaza"]);
  }
  // 노점 줄: 광장 북쪽(남쪽 보도 바로 밑)에 2~3개, 노점 사이 1칸, 앞 2칸 손님 자리
  const stalls = shuffle(rng, ["sp-stall-fruit", "sp-stall-parts", "sp-stall-fish"]);
  const stallSide = mx > (mx0 + mx1) / 2 ? "w" : "e";
  let sx = stallSide === "w" ? mx0 + 2 : mx1 - 4;
  for (const st of stalls) {
    if (b.prop(st, sx, p0 + 1, 0, ["plaza"])) b.reserve({ x: sx, y: p0 + 4, w: 3, h: 2 });
    sx += stallSide === "w" ? 4 : -4;
  }
  // 노점 무리 끝 한 곳에만 상자·통·손수레 묶음(노점마다 같은 자리에 하나씩 찍으면 일렬로 줄 섰다 — QA S3)
  const endX = stallSide === "w" ? sx : sx + 1;
  cluster(b, { x: endX - 1, y: p0 + 1, w: 4, h: 4 }, ["sp-crates", "sp-barrel", "sp-handcart"], ["plaza"]);
  // 광장 모퉁이: 가판대·광고탑·시계 기둥
  b.propNear("sp-kiosk", [[mx1 - 2, p1 - 2], [mx0 + 1, p1 - 2]], 1, ["plaza"]);
  b.propNear("sp-poster-column", [[mx0 + 1, p1 - 3], [mx1 - 1, p1 - 3]], 1, ["plaza"]);
  b.propNear("sp-clock-post", [[stallSide === "w" ? mx1 - 1 : mx0 + 1, p0 + 1]], 1, ["plaza"]);
  // ④ 거리 소품: 북쪽 보도 바깥 줄 가스등 6칸 간격, 우체통·소화전, 증기 구멍, 전차 정류장 + 전차
  lampsAlong(b, 2, W - 2, sw0 + 2, 6, ["walk"]);
  b.propNear("sp-tram-shelter", [[tramX, sw0 + 1], [tramX + 2, sw0 + 1], [tramX - 3, sw0 + 1]], 0, ["walk"]);
  b.prop("sp-steam-tram", tramX, r0, 0, ["road"]);
  b.propNear("sp-pillar-box", [[tramX + 5, sw0 + 1], [tramX + 7, sw0 + 1], [tramX - 4, sw0 + 1]], 0, ["walk"]);
  b.propNear("sp-hydrant", [[1, sw0 + 2], [W - 2, sw0 + 2]], 0, ["walk"]);
  for (const vx of [Math.floor(W * 0.2), Math.floor(W * 0.7)]) b.propNear("sp-steam-vent", [[vx, sw0 + 1], [vx + 1, sw0 + 1], [vx + 2, sw0 + 1]], 0, ["walk"]);
  // 가게 문 양옆 화분 한 쌍(문 칸·접근칸은 비운다), 선술집 문 옆 통
  for (const bd of blds) {
    const a = bd.access[0]!, z = bd.access[bd.access.length - 1]!;
    if (/shop|inn|guild/.test(bd.kit)) { b.prop("sp-planter", a.x - 1, a.y, 0, ["walk"]); b.prop("sp-planter", z.x + 1, z.y, 0, ["walk"]); }
    else if (/tavern/.test(bd.kit)) { b.propNear("sp-barrels", [[z.x + 1, a.y], [a.x - 2, a.y]], 0, ["walk"]); }
  }
  // 남쪽 보도(차도 쪽 줄) 가로수 — 북쪽 가스등과 엇갈리게 8칸 간격
  for (let x = 3; x < W - 3; x += 8) b.propNear("sp-plane-tree", [[x, sw1 - 1], [x + 1, sw1 - 1]], 0, ["walk"]);
  backyards(b, rng, blds);
  return start;
}

// ───────────────────────── 공장 지대 + 철도역 ─────────────────────────
function pipePiece(n: boolean, e: boolean, s: boolean, w: boolean): string {
  const key = `${n ? "n" : ""}${e ? "e" : ""}${s ? "s" : ""}${w ? "w" : ""}`;
  const map: Record<string, string> = { ew: "pipe-ew", ns: "pipe-ns", ne: "pipe-ne", nw: "pipe-nw", es: "pipe-se", sw: "pipe-sw", new: "pipe-new", esw: "pipe-sew", nes: "pipe-nes", nsw: "pipe-nsw", e: "pipe-e", w: "pipe-w", n: "pipe-n", s: "pipe-s", nesw: "pipe-nes" };
  return map[key] ?? "pipe-ew";
}
/** 배관 도랑: cells(칸 집합) + into(북쪽 건물 벽으로 들어가는 칸). 이웃으로 모양을 고르고, crossing 칸은 덮개(걷는다). */
function pipes(b: Board, cells: readonly SteampunkCell[], into: ReadonlySet<string>, crossing: ReadonlySet<string>): void {
  const has = new Set(cells.map((c) => `${c.x},${c.y}`));
  for (const c of cells) {
    const n = has.has(`${c.x},${c.y - 1}`) || into.has(`${c.x},${c.y}`), s = has.has(`${c.x},${c.y + 1}`), e = has.has(`${c.x + 1},${c.y}`), w = has.has(`${c.x - 1},${c.y}`);
    let piece = pipePiece(n, e, s, w);
    if (crossing.has(`${c.x},${c.y}`)) piece = (e || w) && !(n || s) ? "pipe-grate-ew" : (n || s) && !(e || w) ? "pipe-grate-ns" : piece;
    if (b.pal.tile(piece) < 0) continue;
    b.set(piece, c.x, c.y, crossing.has(`${c.x},${c.y}`) ? "yard" : "pipe");
  }
}

function composeIndustrial(b: Board, rng: () => number, want: readonly string[]): SteampunkCell {
  const { W, H } = b;
  // ① 공장 줄(북쪽): 공장 · 보일러실 · (창고|공방) — 공장과 보일러실 사이 2칸 틈에 독립 굴뚝
  const third = pick(rng, ["warehouse", "workshop"]);
  let ids = (want.length ? want : (rng() < 0.5 ? ["factory", "boiler-house", third] : [third, "boiler-house", "factory"])).map(kitIdOf).filter((id) => b.has(id));
  let plan = fitRow(b, { ids, gaps: ids.map(() => 2) }, W - (b.has("sp-gasometer") ? 7 : 2));
  ids = plan.ids;
  // 남는 폭(가스 저장탑 자리 7칸 제외)은 노동자 주택 줄로 메운다 — 빈 석탄재 마당이 넓게 남았다(자체 검수)
  for (const extra of ["row-soot-4", "row-soot-3", "row-soot-3"].map(kitIdOf)) {
    if (!b.has(extra)) continue;
    const tryPlan = { ids: [...plan.ids, extra], gaps: [...plan.gaps.slice(0, plan.ids.length - 1), 2, 0] };
    if (rowWidth(b, tryPlan) <= W - 9) plan = tryPlan;
  }
  ids = plan.ids;
  const maxH = Math.max(...ids.map((id) => b.kitSize(id).h));
  const baseY = maxH;
  b.fill("cinder", { x: 0, y: 0, w: W, h: H }, "yard");
  const left = 1 + Math.floor(rng() * 2);
  const blds = buildingRow(b, plan, left, baseY);
  const rowEnd = blds.length ? blds[blds.length - 1]!.rect.x + blds[blds.length - 1]!.rect.w : left;
  // ② 공장 마당(7줄) · 철 울타리(출입구 3칸) · 자갈 길(3줄)
  const y0 = baseY + 1, fenceY = baseY + 8, road = fenceY + 1;
  b.zone("공장 마당", "석탄재 마당·석탄·배관", { x: 0, y: y0, w: W, h: 7 });
  const gateX = Math.max(2, Math.min(W - 5, Math.floor(W / 2) + Math.floor(rng() * 7) - 3));
  b.fill("cobble", { x: 0, y: road, w: W, h: 3 }, "road");
  b.zone("공장 앞길", "자갈 길", { x: 0, y: road, w: W, h: 3 });
  // ③ 역 앞 판석 광장 · 역 · 승강장 2줄 · 승강장 끝 · 본선 · 석탄재 · 측선 · 석탄재
  const st = b.has("sp-station") ? b.kitSize("sp-station") : { w: 8, h: 8 };
  const stY0 = road + 3, stBase = stY0 + st.h - 1;
  const pl0 = stBase + 1, edge = pl0 + 2, main = edge + 1, siding = main + 3;
  if (siding + 4 >= H) throw new Error(`맵이 낮다(${H}) — 공장 줄·역·선로 두 가닥이 들어가려면 ${siding + 3} 줄 이상이어야 한다`);
  const stX = Math.max(1, Math.min(W - st.w - 1, gateX - Math.floor(st.w / 2) + (rng() < 0.5 ? -6 : 6)));
  const platX0 = Math.max(0, stX - 6), platX1 = Math.min(W - 1, stX + st.w + 6);
  b.fill("flag", { x: 0, y: stY0, w: W, h: st.h }, "walk");
  b.zone("역 앞 광장", "판석 광장", { x: 0, y: stY0, w: W, h: st.h });
  b.fill("platform", { x: platX0, y: pl0, w: platX1 - platX0 + 1, h: 2 }, "platform");
  b.fill("platform-edge", { x: platX0, y: edge, w: platX1 - platX0 + 1, h: 1 }, "quay");
  b.zone("승강장", "승강장", { x: platX0, y: pl0, w: platX1 - platX0 + 1, h: 3 });
  b.fill("rail-n", { x: 0, y: main, w: W, h: 1 }, "rail"); b.fill("rail-s", { x: 0, y: main + 1, w: W, h: 1 }, "rail");
  b.fill("rail-n", { x: 0, y: siding, w: W, h: 1 }, "rail"); b.fill("rail-s", { x: 0, y: siding + 1, w: W, h: 1 }, "rail");
  b.zone("본선", "선로", { x: 0, y: main, w: W, h: 2 });
  b.zone("화물 측선", "측선·하역장", { x: 0, y: siding - 1, w: W, h: H - siding + 1 });
  const station = b.has("sp-station") ? b.building("sp-station", stX, stY0) : null;
  // 역 양옆: 측선 쪽 화물 창고 + 반대쪽 철도원 연립 — 판석 광장이 맵 폭 전체라 역 양옆이 넓게 비었다(QA F2). 광장은 역 앞으로 좁아진다.
  const sideRow = (x0: number, x1: number, kits: readonly string[], gap: number): void => {
    let x = x0;
    for (const id of kits.map(kitIdOf)) {
      if (!b.has(id)) continue;
      const s = b.kitSize(id);
      if (s.h > st.h || x + s.w - 1 > x1) continue;
      b.building(id, x, stBase - s.h + 1); x += s.w + gap;
    }
  };
  const towerRoom = 7;   // 급수탑 자리(승강장 서쪽 끝 밖)
  sideRow(stX + st.w + 4, W - 2, ["warehouse", "row-soot-3", "row-soot-3"], 2);
  sideRow(1, Math.max(0, platX0 - towerRoom), ["row-soot-3", "row-soot-3", "row-soot-3", "workshop"], 0);
  // 공장 마당 석탄재와 역 광장 사이 철 울타리
  for (let x = 0; x < W; x++) { if (x >= gateX && x < gateX + 3) continue; if (b.has("sp-fence")) b.stamp("sp-fence", x, fenceY, "fence"); }
  b.fill("cobble", { x: gateX, y: fenceY, w: 3, h: 1 }, "road");
  // 배관: 보일러실 → 공장(또는 옆 건물) — 앞 3줄째 E-W, 문 접근 열·출입구 열을 지나는 칸은 덮개
  const boiler = blds.find((d) => d.kit === "sp-boiler-house");
  const pipeY = y0 + 2;
  const crossing = new Set<string>();
  for (const d of blds) for (const a of d.access) crossing.add(`${a.x},${pipeY}`);
  for (let x = gateX; x < gateX + 3; x++) crossing.add(`${x},${pipeY}`);
  if (boiler) {
    const others = blds.filter((d) => d !== boiler && /factory|warehouse|workshop/.test(d.kit));   // 배관은 공장 건물로만(주택에는 들이지 않는다)
    const cells: SteampunkCell[] = []; const into = new Set<string>();
    const bx = boiler.rect.x + (boiler.doors[0]!.x - boiler.rect.x > 1 ? 1 : boiler.rect.w - 2);
    for (const o of others) {
      const ox = o.rect.x + (o.rect.x < boiler.rect.x ? o.rect.w - 2 : 1);
      if (blds.some((d) => d.access.some((a) => a.x === ox))) continue;
      for (const [x, top] of [[bx, true], [ox, true]] as const) { for (let y = y0; y < pipeY; y++) cells.push({ x, y }); if (top) into.add(`${x},${y0}`); }
      for (let x = Math.min(bx, ox); x <= Math.max(bx, ox); x++) cells.push({ x, y: pipeY });
    }
    // 배관이 지나는 북쪽 세로 토막이 문 접근칸을 막지 않게, 세로 토막은 접근 열을 피했다. 마당 출입구 쪽으로 증기 구멍 하나.
    const uniq = new Map(cells.map((c) => [`${c.x},${c.y}`, c] as const));
    pipes(b, [...uniq.values()], into, crossing);
    b.zone("배관 도랑", "보일러실 → 공장 증기 배관", { x: Math.min(...[...uniq.values()].map((c) => c.x)), y: y0, w: Math.max(1, Math.max(...[...uniq.values()].map((c) => c.x)) - Math.min(...[...uniq.values()].map((c) => c.x)) + 1), h: pipeY - y0 + 1 });
  }
  const start = { x: gateX + 1, y: road + 1 };
  b.start = start;
  // ── 소품 ──
  // 굴뚝 + 연기: 공장 줄 건물 사이 2칸 틈, 없으면 줄 끝
  const gapsX: number[] = [];
  for (let i = 0; i < blds.length - 1; i++) { const a = blds[i]!, c = blds[i + 1]!; if (c.rect.x - (a.rect.x + a.rect.w) >= 2) gapsX.push(a.rect.x + a.rect.w); }
  const chimneyX = gapsX.length ? gapsX[0]! : Math.min(W - 3, rowEnd + 1);
  if (b.has("sp-chimney")) {
    const ch = b.kitSize("sp-chimney");
    const cy = baseY - ch.h + 1;
    if (b.prop("sp-chimney", chimneyX, cy, 0, ["yard"]) && b.has("sp-stack-smoke")) {
      const sm = b.kitSize("sp-stack-smoke");
      // 연기 조각은 굴뚝 머리 칸 위에 겹쳐 찍는다(머리 칸 = 연기 왼쪽 아래 칸) — 굴뚝 머리 위층을 연기 그림으로 바꾼다.
      if (cy - sm.h + 1 >= 0) { b.stamp("sp-stack-smoke", chimneyX, cy - sm.h + 1, "prop"); b.props.push({ kit: "sp-stack-smoke", x: chimneyX, y: cy - sm.h + 1 }); }
    }
  }
  // 가스 저장탑: 줄 끝 뒤편
  if (b.has("sp-gasometer") && b.propNear("sp-gasometer", [[W - 5, baseY - 3], [rowEnd + 2, baseY - 3]], 0, ["yard"])) {
    const g = b.props[b.props.length - 1]!;
    b.propNear("sp-steam-vent", [[g.x - 2, g.y + 4], [g.x + 1, g.y + 5]], 0, ["yard"]);
    b.propNear("sp-barrels", [[g.x, g.y + 5], [g.x + 2, g.y + 5]], 0, ["yard"]);
  }
  // 석탄 마당: 보일러실 앞 옆쪽에 석탄 상자 + 석탄 더미 + 광차 줄
  if (boiler) {
    const bx0 = boiler.rect.x, bx1 = boiler.rect.x + boiler.rect.w;
    b.propNear("sp-coal-bunker", [[bx0, y0 + 3], [bx1 - 2, y0 + 3], [bx0 - 3, y0 + 3]], 0, ["yard"]);
    b.propNear("sp-coal-heap", [[bx0 - 3, y0 + 5], [bx1, y0 + 5], [bx0, y0 + 5]], 0, ["yard"]);
    for (let k = 0; k < 3; k++) b.propNear("sp-minecart", [[bx1 + 1 + k, y0 + 4], [bx0 - 2 - k, y0 + 4]], 0, ["yard"]);
  }
  for (const d of blds) {
    if (/warehouse|workshop/.test(d.kit)) {
      const z = d.access[d.access.length - 1]!;
      b.propNear("sp-crates", [[z.x + 2, y0 + 3], [d.access[0]!.x - 3, y0 + 3]], 0, ["yard"]);
      b.propNear("sp-handcart", [[z.x + 2, y0 + 5], [d.access[0]!.x - 3, y0 + 5]], 0, ["yard"]);
    }
    if (/factory/.test(d.kit)) b.propNear("sp-scrap-heap", [[d.rect.x, y0 + 5], [d.rect.x + d.rect.w - 2, y0 + 5]], 0, ["yard"]);
  }
  b.propNear("sp-steam-vent", [[gateX - 2, y0 + 4], [gateX + 4, y0 + 4]], 0, ["yard"]);
  // 노동자 주택 앞: 문 옆 통·화분 · 가장 넓은 빈 마당 구간은 석탄 야적장 — 마당 동쪽 절반이 쓰임 없이 비었다(QA F1)
  for (const d of blds) if (/row-soot/.test(d.kit)) { const a = d.access[0]!; b.propNear(pick(rng, ["sp-barrel", "sp-planter"]), [[a.x + 1, a.y], [a.x - 1, a.y]], 0, ["yard"]); }
  {
    const works = blds.filter((d) => /factory|boiler|warehouse|workshop/.test(d.kit));
    const wx1 = works.length ? Math.max(...works.map((d) => d.rect.x + d.rect.w)) : 0;
    const yx0 = Math.max(wx1 + 1, 1), yx1 = W - 2;
    if (yx1 - yx0 >= 8) {
      const r = { x: yx0 + 1, y: y0 + 3, w: Math.min(12, yx1 - yx0 - 1), h: 4 };
      b.zone("석탄 야적장", "석탄 더미·광차·고철", r);
      cluster(b, r, ["sp-coal-heap", "sp-coal-heap", "sp-coal-bunker", "sp-minecart", "sp-minecart", "sp-scrap-heap", "sp-coal-heap"], ["yard"]);
    }
  }
  // 역 앞 광장: 가판대·시계 기둥·광고탑·가로수·벤치, 길 쪽 가스등
  if (station) {
    const sa = station.access[0]!;
    b.propNear("sp-kiosk", [[stX - 4, stY0 + 1], [stX + st.w + 2, stY0 + 1]], 1, ["walk"]);
    b.propNear("sp-clock-post", [[stX - 2, stY0 + st.h - 3], [stX + st.w + 1, stY0 + st.h - 3]], 1, ["walk"]);
    b.propNear("sp-poster-column", [[stX + st.w + 3, stY0 + 4], [stX - 5, stY0 + 4]], 1, ["walk"]);
    for (let tx = 2; tx < W - 3; tx += 7) if (tx + 2 < stX - 1 || tx > stX + st.w) b.propNear("sp-plane-tree", [[tx, stY0], [tx + 1, stY0]], 1, ["walk"]);
    for (const tx of [stX - 3, stX + st.w + 2]) b.propNear("sp-planter", [[tx, stBase], [tx, stBase - 1]], 0, ["walk"]);
    b.propNear("sp-bench", [[stX + st.w + 6, stY0 + 5], [stX - 9, stY0 + 5]], 0, ["walk"]);
    lampsAlong(b, 3, W - 3, stY0 + 2, 9, ["walk"], "sp-gas-lamp");
    // 승강장: 벤치·광장 가스등·시계 기둥(문 앞은 비운다)
    b.propNear("sp-bench", [[sa.x - 4, pl0], [sa.x + 4, pl0]], 0, ["platform"]);
    b.propNear("sp-bench", [[sa.x + 5, pl0], [sa.x - 6, pl0]], 0, ["platform"]);
    // 열차: 승강장 옆 본선 — 동쪽이 앞(기관차) + 탄수차 + 객차 둘
    const train = ["sp-coach", "sp-coach", "sp-tender", "sp-locomotive"].filter((k) => b.has(k));
    const tw = train.reduce((s, k) => s + b.kitSize(k).w, 0);
    let tx = Math.max(0, Math.min(W - tw, Math.floor((platX0 + platX1 - tw) / 2)));
    for (const k of train) { b.stamp(k, tx, main - 1, "prop"); b.props.push({ kit: k, x: tx, y: main - 1 }); tx += b.kitSize(k).w; }
    // 신호등: 승강장 끝 바로 밖(선로 북쪽 줄), 급수탑: 승강장 반대 끝 밖
    b.propNear("sp-rail-signal", [[platX1 + 1, edge - 2], [platX1 + 2, edge - 2]], 0, ["yard", "walk"]);
    b.propNear("sp-water-tower", [[platX0 - 4, edge - 4], [platX0 - 5, edge - 4]], 0, ["yard", "walk"]);
  }
  // 측선: 서쪽 끝 차막이, 화물칸 줄, 동쪽 하역장에 문형 기중기 + 상자
  b.prop("sp-buffer-stop", 0, siding, 0, ["rail"]);
  const wagons = shuffle(rng, ["sp-wagon-coal", "sp-wagon-box", "sp-wagon-coal"]).filter((k) => b.has(k));
  let wx = 2;
  for (const k of wagons) { b.stamp(k, wx, siding - 1, "prop"); b.props.push({ kit: k, x: wx, y: siding - 1 }); wx += b.kitSize(k).w; }
  if (b.has("sp-gantry-crane")) {
    const gc = b.kitSize("sp-gantry-crane");
    b.propNear("sp-gantry-crane", [[W - gc.w - 4, siding + 2 - gc.h + 1 + 1], [W - gc.w - 8, siding + 2 - gc.h + 1 + 1]], 0, ["yard", "rail"]);
  }
  b.propNear("sp-crates", [[W - 3, siding + 2], [W - 12, siding + 2]], 0, ["yard"]);
  b.propNear("sp-coal-heap", [[wx + 2, siding + 2], [wx + 5, siding + 2]], 0, ["yard"]);
  return start;
}

// ───────────────────────── 운하 부두 ─────────────────────────
function composeDock(b: Board, rng: () => number, want: readonly string[]): SteampunkCell {
  const { W, H } = b;
  const ids0 = want.length ? want : shuffle(rng, ["dock-warehouse", "warehouse", "tavern"]).concat(rng() < 0.5 ? ["pump-house"] : ["lab"]);
  let plan = fitRow(b, { ids: ids0.map(kitIdOf).filter((id) => b.has(id)), gaps: ids0.map(() => 3) }, W - 2);
  if (!want.length) plan = padRow(b, rng, plan, W, ["row-soot-3", "row-soot-4"]);
  const maxH = Math.max(...plan.ids.map((id) => b.kitSize(id).h));
  const baseY = maxH;
  b.fill("cinder", { x: 0, y: 0, w: W, h: baseY + 1 }, "lane");
  const left = Math.max(1, Math.floor((W - rowWidth(b, plan)) / 2));
  const blds = buildingRow(b, plan, left, baseY);
  // 둑길 4줄(자갈) · 석축 · 물 4줄 · 갓돌 · 남쪽 산책로 2줄 · 정박장/시장 · 맨 아래 보도
  const q0 = baseY + 1, quay = q0 + 4, w0 = quay + 1, lip = w0 + 4, s0 = lip + 1;
  b.fill("cobble", { x: 0, y: q0, w: W, h: 4 }, "road");
  b.zone("둑길·하역장", "자갈 둑길", { x: 0, y: q0, w: W, h: 4 });
  b.fill("quay", { x: 0, y: quay, w: W, h: 1 }, "quay");
  b.fill("water", { x: 0, y: w0, w: W, h: 4 }, "water");
  b.fill("quay-lip", { x: 0, y: lip, w: W, h: 1 }, "walk");
  b.zone("운하", "물", { x: 0, y: quay, w: W, h: 6 });
  b.fill("flag", { x: 0, y: s0, w: W, h: 2 }, "walk");
  b.fill("flag", { x: 0, y: s0 + 2, w: W, h: H - s0 - 2 }, "walk");
  // 돌다리(남북): 4칸 폭, 운하 전체(석축~갓돌)를 덮는다
  const bx = Math.max(2, Math.min(W - 6, Math.floor(W * (0.35 + rng() * 0.3))));
  for (let y = quay; y <= lip; y++) { b.set("bridge-w", bx, y, "walk"); b.set("bridge-m", bx + 1, y, "walk"); b.set("bridge-m", bx + 2, y, "walk"); b.set("bridge-e", bx + 3, y, "walk"); }
  b.zone("돌다리", "운하를 건너는 다리", { x: bx, y: quay, w: 4, h: lip - quay + 1 });
  // 나무 잔교: 북쪽 둑에서 물로 2줄 + 끝(물 위)
  const pierLeft = bx > W / 2;
  const px = pierLeft ? Math.max(1, bx - 12) : Math.min(W - 5, bx + 10);
  for (let y = quay; y < w0 + 2; y++) b.fill("deck", { x: px, y, w: 3, h: 1 }, "deck");
  b.fill("deck-edge", { x: px, y: w0 + 2, w: 3, h: 1 }, "quay");
  b.zone("잔교", "나무 부두", { x: px, y: quay, w: 3, h: w0 + 3 - quay });
  // 비행선 정박장: 남쪽 광장 한쪽에 판자 마당(계류탑 + 비행선)
  const air = b.has("sp-airship-docked") && b.has("sp-mooring-mast");
  const aw = air ? b.kitSize("sp-mooring-mast").w + b.kitSize("sp-airship-docked").w + 2 : 0;
  const ah = air ? Math.max(b.kitSize("sp-airship-docked").h, b.kitSize("sp-mooring-mast").h) + 1 : 0;
  const ax = pierLeft ? W - aw - 1 : 1, ay = s0 + 2;
  const airFits = air && ay + ah <= H - 1;
  if (airFits) { b.fill("deck", { x: ax, y: ay, w: aw, h: ah }, "deck"); b.zone("비행선 정박장", "판자 정박장·계류탑", { x: ax, y: ay, w: aw, h: ah }); }
  else if (air) b.notes.push("맵이 낮아 비행선 정박장을 뺐다(남쪽 광장이 6줄 이상이어야 한다)");
  const start = { x: bx + 1, y: H - 1 };
  b.start = start;
  // ── 소품 ──
  // 둑 줄(석축 바로 위 줄): 계선주 5칸 간격, 밧줄 사리, 증기 기중기, 하역 상자
  const qe = quay - 1;
  for (let x = 1; x < W - 1; x += 5) { if (x >= bx - 1 && x <= bx + 4) continue; if (x >= px - 1 && x <= px + 3) continue; b.prop("sp-bollard", x, qe, 0, ["road"]); }
  if (b.has("sp-jib-crane")) {
    const jc = b.kitSize("sp-jib-crane");
    const dw = blds.find((d) => /dock-warehouse|warehouse/.test(d.kit));
    const jx = dw ? dw.rect.x + dw.rect.w - jc.w : W - jc.w - 2;
    b.propNear("sp-jib-crane", [[jx, qe - jc.h + 1], [jx - 3, qe - jc.h + 1], [jx + 3, qe - jc.h + 1]], 0, ["road"]);
  }
  for (const d of blds) {
    const a = d.access[0]!, z = d.access[d.access.length - 1]!;
    if (/warehouse/.test(d.kit)) { b.propNear("sp-crates", [[z.x + 2, q0 + 1], [a.x - 3, q0 + 1]], 0, ["road"]); b.propNear("sp-handcart", [[a.x - 3, q0 + 2], [z.x + 2, q0 + 2]], 0, ["road"]); }
    if (/tavern/.test(d.kit)) b.propNear("sp-barrels", [[z.x + 1, a.y], [a.x - 2, a.y]], 0, ["road"]);
    if (/pump-house/.test(d.kit) && b.has("sp-water-tower")) b.propNear("sp-water-tower", [[d.rect.x + d.rect.w + 1, baseY - 4], [d.rect.x - 4, baseY - 4]], 0, ["lane", "road"]);
  }
  lampsAlong(b, 3, W - 3, q0 + 1, 8, ["road"]);
  // 물 위: 바지선(다리·잔교를 피해) · 나룻배(잔교 옆)
  if (b.has("sp-barge")) {
    const bw = b.kitSize("sp-barge").w;
    const spots: [number, number][] = [];
    for (let x = 1; x + bw < W; x += 2) if (x + bw < bx - 1 || x > bx + 4) if (x + bw < px - 1 || x > px + 3) spots.push([x, w0 + 1]);
    b.propNear("sp-barge", shuffle(rng, spots).slice(0, 12), 0, ["water"]);
  }
  b.propNear("sp-rowboat", [[px + 3, w0 + 1], [px - 2, w0 + 1], [px + 3, w0]], 0, ["water"]);
  // 잔교 위 밧줄 사리(평면 덧그림)
  if (b.pal.tile("rope-coil") >= 0) b.set("rope-coil", px + 1, w0, "deck", "upper");
  // 남쪽: 정박장(계류탑 서쪽 + 비행선), 곤돌라 앞 1칸 비움, 상자·밧줄
  if (airFits) {
    const mm = b.kitSize("sp-mooring-mast"), ad = b.kitSize("sp-airship-docked");
    b.prop("sp-mooring-mast", ax + 1, ay + ah - 1 - mm.h + 1, 0, ["deck"]);
    const shipX = ax + 1 + mm.w, shipY = ay + ah - 1 - ad.h;
    if (b.prop("sp-airship-docked", shipX, shipY, 0, ["deck"])) b.reserve({ x: shipX + Math.floor(ad.w / 2) - 1, y: shipY + ad.h, w: 2, h: 1 });
    b.propNear("sp-crates", [[ax + aw - 2, ay], [ax + aw - 2, ay + 2]], 0, ["deck"]);
  }
  // 생선 시장: 정박장 반대쪽 광장에 노점 둘 + 벤치 + 가로수
  const mx0 = pierLeft ? 1 : (airFits ? ax + aw + 1 : 1), mx1 = pierLeft ? (airFits ? ax - 2 : W - 2) : W - 2;
  // 시장은 아래 보도 한 줄 위까지 내린다(아래쪽 빈 판석 — QA D1)
  const mkt = { x: mx0, y: s0 + 2, w: Math.min(14, Math.max(1, mx1 - mx0 + 1)), h: Math.max(1, H - s0 - 3) };
  b.fill("brickpave", mkt, "plaza");
  b.zone("생선 시장", "노점 광장", mkt);
  let sx = mx0 + 1;
  for (const st of ["sp-stall-fish", pick(rng, ["sp-stall-fruit", "sp-stall-parts"])]) { if (b.prop(st, sx, s0 + 2, 0, ["plaza"])) b.reserve({ x: sx, y: s0 + 5, w: 3, h: 1 }); sx += 4; }
  b.propNear("sp-barrels", [[sx, s0 + 3], [sx + 1, s0 + 3]], 0, ["plaza"]);
  b.propNear("sp-handcart", [[mx0 + 1, s0 + 6], [mx0 + 5, s0 + 6]], 0, ["plaza"]);
  // 시장 안 아래쪽: 광고탑·가판대·벤치 — 노점 줄 밑이 빈 포석이었다
  cluster(b, { x: mkt.x + 1, y: s0 + 6, w: mkt.w - 2, h: Math.max(1, mkt.h - 5) }, ["sp-poster-column", "sp-bench", "sp-kiosk", "sp-crates"], ["plaza"], 1);
  lampsAlong(b, 2, W - 2, s0 + 1, 11, ["walk"]);
  // 산책로: 운하를 보는 벤치(가스등 사이) — 남쪽 산책로가 비었다(QA D1)
  for (let x = 7; x < W - 3; x += 11) if (x + 1 < bx - 1 || x > bx + 4) b.propNear("sp-bench", [[x, s0], [x + 1, s0], [x - 1, s0]], 0, ["walk"]);
  // 시장 옆 남은 광장: 철 울타리 쌈지 공원 — 시장 끝부터 정박장(또는 맵 끝)까지 남김없이(가운데 빈 판석 — QA D1)
  const parkX0 = Math.min(mx1 - 9, mkt.x + mkt.w + 1), parkW = mx1 - parkX0;
  if (parkW >= 8 && H - s0 - 4 >= 6) pocketPark(b, rng, { x: parkX0, y: s0 + 3, w: Math.min(parkW, 18), h: H - s0 - 4 }, "n");
  backyards(b, rng, blds);
  return start;
}

// ───────────────────────── 실내 ─────────────────────────
interface RoomLook { floor: string; wall: "brick" | "panel" | "iron"; windows: boolean }
const ROOM_LOOK: Readonly<Record<SteampunkRoomStyle, RoomLook>> = {
  "boiler-room": { floor: "floor-stone", wall: "brick", windows: false },
  "engine-room": { floor: "floor-iron", wall: "iron", windows: false },
  workshop: { floor: "floor-plank", wall: "brick", windows: true },
  lab: { floor: "floor-checker", wall: "panel", windows: true },
  inn: { floor: "floor-herring", wall: "panel", windows: true },
  tavern: { floor: "floor-plank", wall: "panel", windows: false },
};
const ROOM_NAME: Readonly<Record<SteampunkRoomStyle, string>> = { "boiler-room": "보일러실", "engine-room": "기관실", workshop: "기계 공방", lab: "연구실", inn: "여관 응접실", tavern: "선술집" };

interface RoomLookV2 {
  readonly floor: keyof typeof steampunkRoomSpec.floors;
  readonly wall: keyof typeof steampunkRoomSpec.walls;
  readonly ceiling: keyof typeof steampunkRoomSpec.ceilings;
}
const ROOM_LOOK_V2: Readonly<Record<SteampunkRoomStyle, RoomLookV2>> = {
  "boiler-room": { floor: "sp-v2-flr-boiler-ironplate", wall: "sp-v2-iwall-riveted-boiler", ceiling: "sp-edge-iron" },
  "engine-room": { floor: "sp-v2-flr-brass-inlay-stone", wall: "sp-v2-iwall-clockwork-arch", ceiling: "sp-edge-iron" },
  workshop: { floor: "sp-v2-flr-workshop-plank", wall: "sp-v2-iwall-brick-pipe", ceiling: "sp-edge-brick" },
  lab: { floor: "sp-v2-flr-victorian-checker", wall: "sp-v2-iwall-brass-wainscot", ceiling: "sp-edge-brass" },
  inn: { floor: "sp-v2-flr-oak-herringbone", wall: "sp-v2-iwall-mahogany-pub", ceiling: "sp-edge-brass" },
  tavern: { floor: "sp-v2-flr-velvet-pub-carpet", wall: "sp-v2-iwall-mahogany-pub", ceiling: "sp-edge-brass" },
};

/**
 * Carbon v2 / OGv2 화풍 통일 실내 구성기(6종).
 * - steampunkRoomSpec.json 의 4×4 심리스 v2 바닥·2줄 v2 벽면(그림자 포함)·테두리 천장 몰딩을 깐다.
 * - 모든 기물은 쿨 빅토리아 화풍 통일 sp-ogv2-in-* / sp-ogv2-bgen-* 만 사용한다.
 * - engine-room 은 이야기 기물 계약(sp-great-heart · sp-stop-lever · 큰 방 sp-engine)을 100% 보존한다.
 */
function composeRoomV2(b: Board, rng: () => number, style: SteampunkRoomStyle): SteampunkCell | null {
  const look = ROOM_LOOK_V2[style];
  const flr = steampunkRoomSpec.floors[look.floor];
  const wal = steampunkRoomSpec.walls[look.wall];
  const ceil = steampunkRoomSpec.ceilings[look.ceiling];
  const corners = (steampunkRoomSpec.ceilingCorners as Readonly<Record<string, Readonly<Record<string, number>>>> | undefined)?.[look.ceiling];
  if (!flr || !wal || !ceil || !b.pal.pass(flr.tiles[0]!) || !b.has("sp-ogv2-in-boiler-furnace-core")) return null;

  const { W, H } = b;
  const fx0 = 1, fx1 = W - 2, fy0 = 3, fy1 = H - 2;
  const ex = Math.floor(W / 2) - 1;
  const isInside = (x: number, y: number): boolean =>
    (x >= fx0 && x <= fx1 && y >= 1 && y <= fy1) || (y === H - 1 && (x === ex || x === ex + 1));

  // 1) 바닥·벽·천장 테두리(그림자·몰딩·안쪽 모서리 비트마스크 포함)
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const k = y * W + x;
      if (isInside(x, y)) {
        const west = isInside(x - 1, y) ? 0 : 1;
        if (y === 1 || y === 2) {
          const row = y - 1;
          b.lower[k] = wal.tiles[(row * wal.cols + (x % wal.cols)) * 2 + west]!;
          b.use[k] = "wall";
        } else {
          const sh = (y === fy0 ? 1 : 0) | (west ? 2 : 0);
          b.lower[k] = flr.tiles[((y % flr.rows) * flr.cols + (x % flr.cols)) * 4 + sh]!;
          b.use[k] = "floor";
        }
      } else {
        const nv = y === 0 ? 1 : 0;
        const oS = isInside(x, y + 1);
        const oN = isInside(x, y - 1);
        const oW = isInside(x - 1, y);
        const oE = isInside(x + 1, y);
        const bits = (oS ? 1 : 0) | (oN ? 2 : 0) | (oW ? 4 : 0) | (oE ? 8 : 0) | (16 * nv);
        const diag =
          (!oS && !oW && isInside(x - 1, y + 1) ? 1 : 0)
          | (!oS && !oE && isInside(x + 1, y + 1) ? 2 : 0)
          | (!oN && !oW && isInside(x - 1, y - 1) ? 4 : 0)
          | (!oN && !oE && isInside(x + 1, y - 1) ? 8 : 0);
        b.lower[k] = (diag ? corners?.[`${bits}:${diag}`] : undefined) ?? ceil[bits] ?? ceil[0]!;
        b.use[k] = "ceil";
      }
    }
  }

  b.reserve({ x: ex, y: H - 3, w: 2, h: 3 });
  b.zone(ROOM_NAME[style], style, { x: fx0, y: fy0, w: fx1 - fx0 + 1, h: fy1 - fy0 + 1 });
  const start = { x: ex, y: H - 1 };
  b.start = start;

  const xs = (from: number, to: number) => {
    const out: number[] = [];
    for (let x = from; x <= to; x++) out.push(x);
    return out;
  };
  const leftFirst = rng() < 0.5;
  const sideXs = (w: number) => (leftFirst ? xs(fx0, fx1 - w + 1) : xs(fx0, fx1 - w + 1).reverse());
  const cx = Math.floor((fx0 + fx1) / 2);

  /** 북쪽 벽에 등을 대는 v2 기물(윗줄 row 0 이 벽면 아랫줄 y=2 에 겹쳐 자연스럽게 밀착한다). */
  const backWall = (kit: string, xCandidates: readonly number[], margin = 0): { x: number; y: number } | null => {
    if (!b.has(kit)) return null;
    const s = b.kitSize(kit);
    const y = s.h >= 2 ? fy0 - 1 : fy0;
    for (const x of xCandidates) {
      if (b.prop(kit, x, y, margin, ["floor"], y === fy0 - 1 ? ["wall"] : undefined)) {
        return { x, y };
      }
    }
    return null;
  };
  /** 벽면(y=1..2)에 거는 창문·설계판 — 가구 윗줄과 겹치지 않는 빈 벽 구간에만 건다. */
  const wallHang = (kit: string, xCandidates: readonly number[]): boolean => {
    if (!b.has(kit)) return false;
    const s = b.kitSize(kit);
    for (const x of xCandidates) {
      if (b.free({ x, y: 1, w: s.w, h: s.h }, 0, ["wall"])) {
        b.stamp(kit, x, 1, "wall");
        b.props.push({ kit, x, y: 1 });
        return true;
      }
    }
    return false;
  };
  /** 방 구석(남서·남동)에 배치. */
  const corner = (kit: string, preferLeft?: boolean): boolean => {
    if (!b.has(kit)) return false;
    const s = b.kitSize(kit);
    const spots: [number, number][] = preferLeft === undefined
      ? shuffle(rng, [[fx0, fy1 - s.h + 1], [fx1 - s.w + 1, fy1 - s.h + 1]])
      : preferLeft
        ? [[fx0, fy1 - s.h + 1], [fx1 - s.w + 1, fy1 - s.h + 1]]
        : [[fx1 - s.w + 1, fy1 - s.h + 1], [fx0, fy1 - s.h + 1]];
    return b.propNear(kit, spots, 0, ["floor"]);
  };
  /** 방 안쪽 자유 공간에 여백을 두고 배치. */
  const anywhere = (kit: string, n: number, margin = 1): number => {
    if (!b.has(kit)) return 0;
    const s = b.kitSize(kit);
    let k = 0;
    const spots = shuffle(
      rng,
      xs(fx0, fx1 - s.w + 1).flatMap((x) => xs(fy0 + 2, fy1 - s.h + 1).map((y) => [x, y] as [number, number])),
    );
    for (const [x, y] of spots) {
      if (k >= n) break;
      if (b.prop(kit, x, y, margin, ["floor"])) k++;
    }
    return k;
  };

  switch (style) {
    case "boiler-room": {
      const bw = b.kitSize("sp-ogv2-in-boiler-furnace-core").w;
      const bxs = leftFirst ? [cx - bw, cx - bw - 1, cx - bw + 1, fx0 + 1] : [cx + 1, cx, cx + 2, fx1 - bw];
      const boiler = backWall("sp-ogv2-in-boiler-furnace-core", bxs);
      if (boiler) {
        b.reserve({ x: boiler.x, y: boiler.y + 3, w: bw, h: 2 });
        // 보일러 옆 석탄 호퍼함 + 석탄 더미(Wave A)
        const hopSpots: [number, number][] = [
          [boiler.x + bw + 1, fy0 + 2],
          [boiler.x - 3, fy0 + 2],
          [boiler.x + bw + 1, fy0 + 1],
          [boiler.x - 3, fy0 + 1],
        ];
        if (b.propNear("sp-ogv2-in-coal-hopper-bin", hopSpots, 0, ["floor"])) {
          const c = b.props[b.props.length - 1]!;
          b.propNear("sp-ogv2-bgen-coal-mound", [[c.x, c.y + 2], [c.x + 2, c.y], [c.x - 2, c.y]], 0, ["floor"]);
        }
      }
      backWall("sp-ogv2-in-brass-pressure-manifold", leftFirst ? xs(cx + 1, fx1 - 2) : xs(fx0, cx - 3).reverse());
      backWall("sp-ogv2-in-copper-condenser-vat", leftFirst ? xs(fx1 - 2, fx1 - 1).reverse() : xs(fx0, fx0 + 1));
      backWall("sp-ogv2-in-tool-pegboard-cabinet", sideXs(2));
      wallHang("sp-ogv2-in-porthole-sky-window", [cx, fx0 + 1, fx1 - 2, ...xs(fx0, fx1 - 1)]);
      // 남쪽 구역: 제어 콘솔 + 화물 상자(Wave A)
      const deskLeft = !leftFirst;
      b.propNear(
        "sp-ogv2-in-valve-control-desk",
        deskLeft ? [[fx0 + 1, fy1 - 2], [fx0, fy1 - 1]] : [[fx1 - 3, fy1 - 2], [fx1 - 2, fy1 - 1]],
        0,
        ["floor"],
      );
      corner("sp-ogv2-bgen-crate-yard", !deskLeft);
      if (W >= 18) anywhere("sp-ogv2-in-coal-hopper-bin", 1, 1);
      break;
    }

    case "engine-room": {
      // 이야기 기물 계약 보존(steampunkCityStoryObjects.test.ts):
      // 대심장(sp-great-heart) 방 가운데 + 정지 레버(sp-stop-lever) 곁 + 큰 방(>=20x10) 옆 sp-engine
      let heart = false;
      if (b.has("sp-great-heart")) {
        const hs = b.kitSize("sp-great-heart");
        const hx = cx - Math.floor(hs.w / 2) + 1;
        const hy = Math.max(fy0 + 1, Math.floor((fy0 + fy1) / 2) - 2);
        if (b.propNear("sp-great-heart", [[hx, hy], [hx - 1, hy], [hx + 1, hy], [hx, hy + 1]], 1, ["floor"])) {
          heart = true;
          const p = b.props[b.props.length - 1]!;
          b.reserve({ x: p.x, y: p.y - 1, w: hs.w, h: 1 });    // 기관 뒤 한 줄도 걷는다
          b.reserve({ x: p.x, y: p.y + hs.h, w: hs.w, h: 1 }); // 기관 앞줄
          if (b.has("sp-stop-lever")) {
            const ls = b.kitSize("sp-stop-lever");
            const ly = p.y + hs.h - ls.h;
            const left: [number, number][] = [[p.x - 2, ly], [p.x - 1, ly]];
            const right: [number, number][] = [[p.x + hs.w + 1, ly], [p.x + hs.w, ly]];
            if (b.propNear("sp-stop-lever", leftFirst ? [...left, ...right] : [...right, ...left], 0, ["floor"])) {
              const l = b.props[b.props.length - 1]!;
              b.reserve({ x: l.x, y: l.y + ls.h, w: 1, h: 1 }); // 레버 당기는 자리
            }
          }
        }
      }
      const ew = b.has("sp-engine") ? b.kitSize("sp-engine").w : 4;
      const roomy = fx1 - fx0 + 1 >= 20 && fy1 - fy0 + 1 >= 10;
      if (b.has("sp-engine") && !heart) {
        b.propNear("sp-engine", [[cx - Math.floor(ew / 2), fy0 + 2], [cx - Math.floor(ew / 2) - 1, fy0 + 2]], 1, ["floor"]);
      } else if (b.has("sp-engine") && roomy) {
        b.propNear(
          "sp-engine",
          leftFirst
            ? [[fx1 - ew - 1, fy0 + 2], [fx1 - ew, fy0 + 2], [fx1 - ew - 1, fy0 + 3], [fx1 - ew, fy0 + 3]]
            : [[fx0 + 2, fy0 + 2], [fx0 + 1, fy0 + 2], [fx0 + 2, fy0 + 3], [fx0 + 1, fy0 + 3]],
          1,
          ["floor"],
        );
      }
      // 주변 기물: 100% 통일 sp-ogv2-in-* / Wave A
      backWall("sp-ogv2-in-brass-pressure-manifold", sideXs(3));
      backWall("sp-ogv2-in-copper-condenser-vat", leftFirst ? xs(fx1 - 2, fx1 - 1).reverse() : xs(fx0, fx0 + 1));
      backWall("sp-ogv2-in-tool-pegboard-cabinet", sideXs(2));
      wallHang("sp-ogv2-in-porthole-sky-window", [cx - 1, fx0 + 1, fx1 - 2, ...xs(fx0, fx1 - 1)]);
      corner("sp-ogv2-in-valve-control-desk", leftFirst);
      corner("sp-ogv2-in-battery-jar-bank", !leftFirst);
      if (roomy) anywhere("sp-ogv2-bgen-crate-yard", 1, 1);
      break;
    }

    case "workshop": {
      backWall("sp-ogv2-in-parts-pigeonhole-shelf", sideXs(3));
      backWall("sp-ogv2-in-tool-pegboard-cabinet", leftFirst ? xs(cx - 1, fx1 - 2) : xs(fx0, cx - 1).reverse());
      backWall("sp-ogv2-in-vertical-piston-press", leftFirst ? xs(fx1 - 2, fx1 - 1).reverse() : xs(fx0, fx0 + 1));
      backWall("sp-ogv2-in-grandfather-gear-clock", xs(fx0, fx1));
      wallHang("sp-ogv2-in-gear-blueprint-board", [cx - 1, ...xs(fx0, fx1 - 2)]);
      wallHang("sp-ogv2-in-brass-arch-window", [cx, fx0 + 1, fx1 - 2, ...xs(fx0, fx1 - 1)]);
      // 작업 구역: 시계공 작업대 + 기어 선반 + 오토마톤 조립대
      b.propNear("sp-ogv2-in-clockmaker-workbench", leftFirst ? [[fx0 + 1, fy0 + 3], [fx0, fy0 + 3]] : [[fx1 - 3, fy0 + 3], [fx1 - 2, fy0 + 3]], 1, ["floor"]);
      b.propNear("sp-ogv2-in-gear-lathe-machine", leftFirst ? [[cx + 1, fy0 + 3], [cx, fy0 + 3]] : [[cx - 3, fy0 + 3], [cx - 2, fy0 + 3]], 1, ["floor"]);
      if (H >= 13) anywhere("sp-ogv2-in-automaton-assembly-frame", 1, 1);
      corner("sp-ogv2-bgen-handcart", leftFirst);
      corner("sp-ogv2-bgen-crate-yard", !leftFirst);
      break;
    }

    case "lab": {
      // 중앙 연금 증류대
      b.propNear("sp-ogv2-in-alchemical-glass-distiller", [[cx - 1, fy0 + 3], [cx - 2, fy0 + 3], [cx, fy0 + 3]], 1, ["floor"]);
      // 북쪽 벽: 분류 선반장 + 청사진 제도대 + 기송관 단말대
      backWall("sp-ogv2-in-parts-pigeonhole-shelf", sideXs(3));
      backWall("sp-ogv2-in-blueprint-drafting-table", leftFirst ? xs(cx, fx1 - 2) : xs(fx0, cx - 2).reverse());
      backWall("sp-ogv2-in-pneumatic-tube-terminal", leftFirst ? xs(fx1 - 2, fx1 - 1).reverse() : xs(fx0, fx0 + 1));
      wallHang("sp-ogv2-in-brass-arch-window", [cx - 1, fx0 + 1, fx1 - 2, ...xs(fx0, fx1 - 1)]);
      wallHang("sp-ogv2-in-gear-blueprint-board", xs(fx0, fx1 - 2));
      // 구석: 볼타 아크 방전 코일 + 라이덴 전지 뱅크 + 황동 혼천의
      corner("sp-ogv2-in-voltaic-coil-rack", !leftFirst);
      corner("sp-ogv2-in-battery-jar-bank", leftFirst);
      anywhere("sp-ogv2-in-brass-orrery-globe", 1, 1);
      break;
    }

    case "inn": {
      // 접수 부스(북쪽 벽 근처, 앞 2칸 비움) + 주철 단지 난로 + 괘종시계 + 옷장
      const booth = backWall("sp-ogv2-in-brass-ticket-booth", [cx - 1, cx - 2, cx, ...sideXs(3)]);
      if (booth) b.reserve({ x: booth.x, y: booth.y + 3, w: 3, h: 2 });
      backWall("sp-ogv2-in-cast-iron-potbelly-stove", leftFirst ? xs(fx0, cx - 3) : xs(cx + 2, fx1 - 1).reverse());
      backWall("sp-ogv2-in-grandfather-gear-clock", leftFirst ? xs(cx + 2, fx1) : xs(fx0, cx - 2).reverse());
      backWall("sp-ogv2-in-oak-wardrobe-trunk", sideXs(2));
      wallHang("sp-ogv2-in-brass-arch-window", [fx0 + 2, fx1 - 3, ...xs(fx0, fx1 - 1)]);
      // 중앙 빅토리아 양탄자(밟고 지나감)
      b.propNear("sp-ogv2-in-gas-chandelier-rug", [[cx - 1, fy1 - 4], [cx - 2, fy1 - 4], [cx - 1, fy1 - 3]], 0, ["floor"]);
      // 응접 소파·대합실 벤치·티 사모바르·축음기·여행 트렁크
      b.propNear(
        "sp-ogv2-in-leather-chesterfield-sofa",
        leftFirst ? [[fx0 + 1, fy0 + 4], [fx0, fy0 + 4]] : [[fx1 - 3, fy0 + 4], [fx1 - 2, fy0 + 4]],
        0,
        ["floor"],
      );
      b.propNear(
        "sp-ogv2-in-steam-tea-samovar",
        leftFirst ? [[fx1 - 2, fy0 + 4], [fx1 - 3, fy0 + 4]] : [[fx0 + 1, fy0 + 4], [fx0, fy0 + 4]],
        0,
        ["floor"],
      );
      corner("sp-ogv2-in-luggage-steamer-stack", leftFirst);
      corner("sp-ogv2-in-gramophone-horn-stand", !leftFirst);
      if (W >= 20) anywhere("sp-ogv2-in-station-oak-bench", 1, 1);
      break;
    }

    case "tavern": {
      // 북쪽 벽 백바 진열장 + 한 칸 띄운 마호가니 바 카운터(바텐더 통로 확보)
      const backbar = backWall("sp-ogv2-in-brass-beer-tap-backbar", [cx - 2, cx - 1, cx - 3, ...sideXs(4)]);
      if (backbar) {
        const barX = backbar.x;
        const barY = backbar.y + 3; // y=5 (backbar y=2..4 바로 아래 한 칸 바텐더 통로? backbar solid y=3..4 -> bar overhang y=5, solid y=6!)
        if (b.prop("sp-ogv2-in-mahogany-brass-bar", barX, barY, 0, ["floor"])) {
          b.reserve({ x: barX, y: barY + 2, w: 4, h: 1 });
        }
      } else {
        b.propNear("sp-ogv2-in-mahogany-brass-bar", [[cx - 2, fy0 + 1], [cx - 1, fy0 + 1]], 0, ["floor"]);
      }
      backWall("sp-ogv2-in-cast-iron-potbelly-stove", leftFirst ? xs(fx0, cx - 4) : xs(cx + 3, fx1 - 1).reverse());
      backWall("sp-ogv2-in-grandfather-gear-clock", leftFirst ? xs(cx + 3, fx1) : xs(fx0, cx - 3).reverse());
      wallHang("sp-ogv2-in-brass-arch-window", [fx0 + 1, fx1 - 2, ...xs(fx0, fx1 - 1)]);
      // 홀 원탁 세트(의자·맥주잔·등불 포함) 2~3개 + 응접 소파
      const tableCount = Math.max(2, Math.min(3, Math.floor((W * H) / 90)));
      const tableSpots: [number, number][] = leftFirst
        ? [[fx0 + 1, fy1 - 3], [fx1 - 3, fy1 - 3], [fx1 - 4, fy0 + 3], [fx0 + 1, fy0 + 3]]
        : [[fx1 - 3, fy1 - 3], [fx0 + 1, fy1 - 3], [fx0 + 1, fy0 + 3], [fx1 - 4, fy0 + 3]];
      let placedTables = 0;
      for (const [tx, ty] of tableSpots) {
        if (placedTables >= tableCount) break;
        if (b.prop("sp-ogv2-in-pub-round-table-set", tx, ty, 0, ["floor"])) placedTables++;
      }
      if (placedTables < tableCount) anywhere("sp-ogv2-in-pub-round-table-set", tableCount - placedTables, 1);
      b.propNear(
        "sp-ogv2-in-leather-chesterfield-sofa",
        leftFirst ? [[fx0 + 1, fy0 + 3], [fx0, fy0 + 3], [fx1 - 3, fy0 + 3]] : [[fx1 - 3, fy0 + 3], [fx1 - 2, fy0 + 3], [fx0 + 1, fy0 + 3]],
        0,
        ["floor"],
      );
      corner("sp-ogv2-in-gramophone-horn-stand", leftFirst);
      corner("sp-ogv2-in-steam-tea-samovar", !leftFirst);
      break;
    }
  }

  return start;
}

/**
 * 방 한 칸: 바깥 테두리 천장, 맨 윗줄 안쪽 두 줄 벽면(위·아래), 바닥, 맨 아래 줄 가운데 출입구 틈(2칸).
 * 벽 장식은 벽면 두 줄에만, 가구는 바닥에만 놓는다.
 */
function composeRoom(b: Board, rng: () => number, style: SteampunkRoomStyle): SteampunkCell {
  const v2Start = composeRoomV2(b, rng, style);
  if (v2Start) return v2Start;
  const { W, H } = b;
  const look = ROOM_LOOK[style];
  b.fill("ceiling", { x: 0, y: 0, w: W, h: H }, "ceil");
  const fx0 = 1, fx1 = W - 2, fy0 = 3, fy1 = H - 2;
  b.fill(look.floor, { x: fx0, y: fy0, w: fx1 - fx0 + 1, h: fy1 - fy0 + 1 }, "floor");
  for (let x = fx0; x <= fx1; x++) { b.set(`wall-${look.wall}-u`, x, 1, "wall"); b.set(`wall-${look.wall}-d`, x, 2, "wall"); }
  if (look.windows && look.wall === "brick") for (let x = fx0 + 2; x < fx1 - 1; x += 5) { b.set("wall-window-u", x, 1, "wall"); b.set("wall-window-d", x, 2, "wall"); }
  const ex = Math.floor(W / 2) - 1;
  b.fill(look.floor, { x: ex, y: H - 1, w: 2, h: 1 }, "floor");
  b.reserve({ x: ex, y: H - 3, w: 2, h: 3 });                         // 출입구와 그 안쪽 두 줄은 비운다
  b.zone(ROOM_NAME[style], style, { x: fx0, y: fy0, w: fx1 - fx0 + 1, h: fy1 - fy0 + 1 });
  const start = { x: ex, y: H - 1 };
  b.start = start;
  const wallDeco = (kit: string, xs: readonly number[]) => { for (const x of xs) if (b.has(kit)) { const s = b.kitSize(kit); if (b.free({ x, y: 3 - s.h, w: s.w, h: s.h }, 0, ["wall"])) { b.stamp(kit, x, 3 - s.h, "wall"); b.props.push({ kit, x, y: 3 - s.h }); return true; } } return false; };
  const deco2 = (kit: string, xs: readonly number[]) => { for (const x of xs) if (b.has(kit)) { const s = b.kitSize(kit); if (b.free({ x, y: 1, w: s.w, h: s.h }, 0, ["wall"])) { b.stamp(kit, x, 1, "wall"); b.props.push({ kit, x, y: 1 }); return true; } } return false; };
  /** 북쪽 벽에 등을 대는 가구(키 큰 가구는 윗줄이 벽면 아랫줄에 겹친다). */
  const backWall = (kit: string, xs: readonly number[], margin = 0) => {
    if (!b.has(kit)) return false;
    const tall = /bookshelf|curio|wardrobe|dresser|fireplace|drill|tesla|boiler|engine|pipe-wall/.test(kit);
    const y = tall ? fy0 - 1 : fy0;
    // 키 큰 가구의 윗줄은 벽면(아랫줄) 위에 겹친다 — 그 벽 칸에 장식이 없어야 한다
    for (const x of xs) if (b.prop(kit, x, y, margin, ["floor"], tall ? ["wall"] : undefined)) return true;
    return false;
  };
  const xs = (from: number, to: number) => { const out: number[] = []; for (let x = from; x <= to; x++) out.push(x); return out; };
  const leftFirst = rng() < 0.5;
  const sideXs = (w: number) => leftFirst ? xs(fx0, fx1 - w + 1) : xs(fx0, fx1 - w + 1).reverse();
  const anywhere = (kit: string, n: number, margin = 1) => {
    if (!b.has(kit)) return 0;
    const s = b.kitSize(kit); let k = 0;
    const spots = shuffle(rng, xs(fx0, fx1 - s.w + 1).flatMap((x) => xs(fy0 + 1, fy1 - s.h + 1).map((y) => [x, y] as [number, number])));
    for (const [x, y] of spots) { if (k >= n) break; if (b.prop(kit, x, y, margin, ["floor"])) k++; }
    return k;
  };
  const corner = (kit: string) => {
    if (!b.has(kit)) return false;
    const s = b.kitSize(kit);
    return b.propNear(kit, shuffle(rng, [[fx0, fy1 - s.h + 1], [fx1 - s.w + 1, fy1 - s.h + 1]] as [number, number][]), 0, ["floor"]);
  };
  const cx = Math.floor((fx0 + fx1) / 2);
  switch (style) {
    case "boiler-room": {
      // 보일러는 북쪽 벽 앞 가운데에서 한쪽으로, 옆에 석탄 통, 반대쪽 벽 앞 화덕, 벽에는 배관·압력계·밸브, 화실 문 앞 2칸 비움
      const bw = b.has("sp-boiler") ? b.kitSize("sp-boiler").w : 3;
      const bxs = leftFirst ? [cx - bw - 1, cx - bw, cx - bw - 2] : [cx + 1, cx + 2, cx];
      if (backWall("sp-boiler", bxs)) {
        const p = b.props[b.props.length - 1]!; b.reserve({ x: p.x, y: p.y + 3, w: bw, h: 2 });
        // 석탄 통 → 바로 아래 석탄 더미 → 옆 광차: 화실까지 한 줄 연료 동선(더미가 방 가운데 떠 있었다 — QA B1)
        if (b.propNear("sp-coal-bin", [[p.x + bw + 1, fy0 + 2], [p.x - 3, fy0 + 2]], 0, ["floor"])) {
          const c = b.props[b.props.length - 1]!;
          b.propNear("sp-coal-heap", [[c.x, c.y + 1], [c.x, c.y + 2]], 0, ["floor"]);
          b.propNear("sp-minecart", [[c.x + 2, c.y + 1], [c.x - 1, c.y + 1], [c.x + 2, c.y]], 0, ["floor"]);
        }
      }
      backWall("sp-furnace", leftFirst ? xs(cx + 2, fx1 - 1) : xs(fx0, cx - 3).reverse(), 0);
      // 벽 배관은 두세 토막(양쪽 벽 끝과 가운데), 그 사이에 압력계·밸브 — 보일러실 벽은 배관이 주인공이다
      for (const x of leftFirst ? [fx1, fx1 - 2, cx] : [fx0, fx0 + 2, cx]) deco2("sp-pipe-wall", [x, x + 1, x - 1]);
      deco2("sp-gauge-wall", xs(fx0, fx1)); wallDeco("sp-valve-wheel", xs(fx0, fx1).reverse()); wallDeco("sp-valve-wheel", xs(fx0, fx1));
      // 모퉁이 창고(상자·자루를 한 덩이로) + 반대 모퉁이 화부 작업대·걸상 — 아랫쪽 절반이 비었다(QA B1)
      const storeLeft = !leftFirst;
      cluster(b, { x: storeLeft ? fx0 : fx1 - 2, y: fy1 - 1, w: 3, h: 2 }, ["sp-crate-in", "sp-sack", "sp-sack", "sp-crate-in"], ["floor"]);
      if (b.propNear("sp-workbench", storeLeft ? [[fx1 - 2, fy1 - 1], [fx1 - 3, fy1 - 1]] : [[fx0, fy1 - 1], [fx0 + 1, fy1 - 1]], 0, ["floor"])) {
        const w = b.props[b.props.length - 1]!;
        b.propNear("sp-stool", [[storeLeft ? w.x - 1 : w.x + 3, w.y + 1], [w.x + 1, w.y - 1]], 0, ["floor"]);
      }
      break;
    }
    case "engine-room": {
      // 방의 중심 기물은 대심장 기관(4×3)이다 — 방 가운데(출입구와 같은 축), 뒤 한 줄과 앞 한 줄은 걷는 바닥. 곁에 한 칸 띄워 정지 레버, 그 앞 칸도 비운다.
      // 왜(2026-11-13 «증기의 심장» 플레이): 기관실이 낮은 실린더 기관 하나뿐인 빈 바닥이었다. 낮은 기관(sp-engine)은 큰 방에서 옆 기계로만 놓고, 대심장 키트가 없는 옛 사본에서는 예전처럼 가운데에 놓는다.
      let heart = false;
      if (b.has("sp-great-heart")) {
        const hs = b.kitSize("sp-great-heart");
        const hx = cx - Math.floor(hs.w / 2) + 1, hy = Math.max(fy0 + 1, Math.floor((fy0 + fy1) / 2) - 2);
        if (b.propNear("sp-great-heart", [[hx, hy], [hx - 1, hy], [hx + 1, hy], [hx, hy + 1]], 1, ["floor"])) {
          heart = true;
          const p = b.props[b.props.length - 1]!;
          b.reserve({ x: p.x, y: p.y + hs.h, w: hs.w, h: 1 });   // 기관 앞줄
          if (b.has("sp-stop-lever")) {
            const ls = b.kitSize("sp-stop-lever"), ly = p.y + hs.h - ls.h;   // 레버 발치가 기관 받침 줄에 맞는다
            const left: [number, number][] = [[p.x - 2, ly], [p.x - 1, ly]], right: [number, number][] = [[p.x + hs.w + 1, ly], [p.x + hs.w, ly]];
            if (b.propNear("sp-stop-lever", leftFirst ? [...left, ...right] : [...right, ...left], 0, ["floor"])) {
              const l = b.props[b.props.length - 1]!;
              b.reserve({ x: l.x, y: l.y + ls.h, w: 1, h: 1 });   // 레버를 당기는 자리
            }
          }
        }
      }
      const ew = b.has("sp-engine") ? b.kitSize("sp-engine").w : 4;
      const roomy = fx1 - fx0 + 1 >= 20 && fy1 - fy0 + 1 >= 10;
      if (b.has("sp-engine") && !heart) b.propNear("sp-engine", [[cx - Math.floor(ew / 2), fy0 + 2], [cx - Math.floor(ew / 2) - 1, fy0 + 2], [cx - Math.floor(ew / 2) + 1, fy0 + 3]], 1, ["floor"]);
      // 큰 방의 옆 기계: 발전기(북쪽 벽, leftFirst 쪽)의 맞은편 구석 쪽에.
      else if (b.has("sp-engine") && roomy) b.propNear("sp-engine", leftFirst ? [[fx1 - ew - 1, fy0 + 2], [fx1 - ew, fy0 + 2], [fx1 - ew - 1, fy0 + 3]] : [[fx0 + 2, fy0 + 2], [fx0 + 1, fy0 + 2], [fx0 + 2, fy0 + 3]], 1, ["floor"]);
      backWall("sp-dynamo", sideXs(2));
      wallDeco("sp-tool-rack", leftFirst ? xs(fx1 - 3, fx1 - 1) : xs(fx0, fx0 + 2));
      deco2("sp-pipe-wall", xs(fx0, fx1)); deco2("sp-gauge-wall", xs(fx0 + 2, fx1)); wallDeco("sp-valve-wheel", xs(fx0, fx1).reverse());
      corner("sp-crate-in"); corner("sp-coal-bin");
      break;
    }
    case "workshop": {
      backWall("sp-workbench", sideXs(3));
      backWall("sp-lathe", leftFirst ? xs(cx, fx1 - 2) : xs(fx0, cx - 3).reverse());
      backWall("sp-drill-press", xs(fx0, fx1));
      wallDeco("sp-tool-rack", xs(fx0, fx1 - 1)); deco2("sp-wall-clock-gear", xs(fx0, fx1).reverse());
      if (backWall("sp-furnace", leftFirst ? xs(fx0, fx1).reverse() : xs(fx0, fx1))) { const p = b.props[b.props.length - 1]!; b.propNear("sp-anvil", [[p.x, p.y + 3], [p.x + 1, p.y + 3]], 0, ["floor"]); }
      corner("sp-crates"); anywhere("sp-crate-in", 2); anywhere("sp-handcart", 1);
      break;
    }
    case "lab": {
      if (b.has("sp-lab-bench")) b.propNear("sp-lab-bench", [[cx - 1, fy0 + 3], [cx - 2, fy0 + 3], [cx, fy0 + 4]], 1, ["floor"]);
      backWall("sp-curio-cabinet", sideXs(2)); backWall("sp-bookshelf", sideXs(2)); backWall("sp-drafting-table", sideXs(2));
      deco2("sp-shelf-wall", xs(fx0, fx1 - 1)); deco2("sp-wall-clock-gear", xs(fx0, fx1).reverse());
      if (b.has("sp-tesla-coil")) { const s = b.kitSize("sp-tesla-coil"); b.propNear("sp-tesla-coil", [[leftFirst ? fx1 - 1 : fx0 + 1, fy1 - s.h], [leftFirst ? fx0 + 1 : fx1 - 1, fy1 - s.h]], 1, ["floor"]); }
      anywhere("sp-chair", 2, 0); anywhere("sp-crate-in", 1);
      break;
    }
    case "inn": {
      // 접수대: 북쪽 벽에서 한 칸 띄워(뒤 1칸 통로), 앞 2칸 비움
      for (const x of [cx - 1, cx - 2, cx]) if (b.prop("sp-inn-counter", x, fy0 + 1, 0, ["floor"])) { b.reserve({ x, y: fy0, w: 3, h: 1 }); b.reserve({ x, y: fy0 + 3, w: 3, h: 2 }); break; }
      backWall("sp-fireplace", leftFirst ? xs(fx0, cx - 4) : xs(cx + 3, fx1 - 2).reverse());
      // 계단은 여기서 놓지 않는다 — 어디로도 가지 않는 계단이 된다. 위층·옆방을 이을 때 잇는 쪽이 계단 키트를 찍는다(조수 v2 place/stairLinks).
      backWall("sp-bookshelf", xs(fx0, fx1));
      deco2("sp-wall-clock-gear", xs(fx0, fx1)); deco2("sp-shelf-wall", xs(fx0, fx1 - 1).reverse());
      if (b.has("sp-rug")) b.propNear("sp-rug", [[cx - 1, fy1 - 4], [cx - 2, fy1 - 4]], 0, ["floor"]);
      const t = anywhere("sp-tavern-table", 2, 1);
      if (t) for (const p of b.props.filter((q) => q.kit === "sp-tavern-table")) { b.propNear("sp-chair", [[p.x, p.y - 1], [p.x + 1, p.y - 1]], 0, ["floor"]); b.propNear("sp-stool", [[p.x + 2, p.y + 1], [p.x - 1, p.y + 1]], 0, ["floor"]); }
      corner("sp-planter");
      break;
    }
    case "tavern": {
      // 바: 북쪽 벽에서 한 칸 띄워 동서로(뒤 1칸 바텐더 통로), 바 앞 걸상 줄, 벽엔 술통 받침대
      if (b.has("sp-bar-counter")) {
        const bw = b.kitSize("sp-bar-counter").w;
        for (const x of [cx - Math.floor(bw / 2), cx - Math.floor(bw / 2) - 2, cx - Math.floor(bw / 2) + 2]) {
          if (b.prop("sp-bar-counter", x, fy0 + 1, 0, ["floor"])) { b.reserve({ x, y: fy0, w: bw, h: 1 }); for (let i = 0; i < bw; i += 2) b.prop("sp-stool", x + i, fy0 + 3, 0, ["floor"]); break; }
        }
      }
      backWall("sp-barrel-rack", sideXs(2));
      backWall("sp-fireplace", leftFirst ? xs(fx0, fx1).reverse() : xs(fx0, fx1));
      deco2("sp-shelf-wall", xs(fx0, fx1 - 1)); deco2("sp-wall-clock-gear", xs(fx0, fx1).reverse());
      const n = anywhere("sp-tavern-table", Math.max(2, Math.floor((W * H) / 70)), 1);
      if (n) for (const p of b.props.filter((q) => q.kit === "sp-tavern-table")) { b.propNear("sp-stool", [[p.x - 1, p.y + 1], [p.x + 2, p.y]], 0, ["floor"]); b.propNear("sp-chair", [[p.x, p.y - 1], [p.x + 1, p.y - 1]], 0, ["floor"]); }
      corner("sp-barrels"); corner("sp-barrel");
      break;
    }
  }
  return start;
}

// ───────────────────────── Carbon v2 야외 구성기 (street / industrial / dock) ─────────────────────────
type V2BaseMat = "turf" | "cinder" | "cobbleBase";
type V2AutoMat = "cobble" | "cinderPatch" | "cobbleCinder" | "grate" | "brick" | "canal";
type V2GroundMat = V2BaseMat | V2AutoMat;
type V2Use = V2GroundMat | "building" | "prop" | "rail" | "bridge" | "arch";

const V2_BASE_KEY: Readonly<Record<V2BaseMat, string>> = {
  turf: "sp-v2-ter-soot-turf",
  cinder: "sp-v2-ter-coal-cinder",
  cobbleBase: "sp-v2-ter-soot-cobble",
};

const V2_AT_KEY: Readonly<Record<V2AutoMat, string>> = {
  cobble: "sp-v2-at-cobble-on-turf",
  cinderPatch: "sp-v2-at-cinder-on-turf",
  cobbleCinder: "sp-v2-at-cobble-on-cinder",
  grate: "sp-v2-at-brass-grate-on-cinder",
  brick: "sp-v2-at-brick-on-cobble",
  canal: "sp-v2-at-canal-on-cobble",
};

function canonMask8(m: number): number {
  const n = m & 1, e = m & 2, s = m & 4, w = m & 8;
  let out = m & 15;
  if (n && e) out |= m & 16;
  if (s && e) out |= m & 32;
  if (s && w) out |= m & 64;
  if (n && w) out |= m & 128;
  return out;
}

const V2_SHORT_BUILDING_POOLS: Readonly<Record<string, readonly string[]>> = {
  inn: ["sp-bgen-victorian-pub-hotel", "sp-bgen-gaslamp-tavern"],
  tavern: ["sp-bgen-gaslamp-tavern", "sp-bgen-victorian-pub-hotel"],
  "shop-gears": ["sp-bgen-brass-gear-shop", "sp-bgen-clockwork-workshop", "sp-bgen-foundry-smithy"],
  "shop-apoth": ["sp-bgen-royal-apothecary", "sp-bgen-terrace-cottage"],
  "shop-bakery": ["sp-bgen-steam-bakery", "sp-bgen-brass-gear-shop"],
  "row-3": ["sp-bgen-town-rowhouse", "sp-bgen-terrace-cottage"],
  "row-flush-3": ["sp-bgen-town-rowhouse", "sp-bgen-terrace-cottage", "sp-bgen-boiler-pumphouse"],
  "row-4": ["sp-bgen-terrace-cottage", "sp-bgen-town-rowhouse"],
  "row-soot-3": ["sp-bgen-terrace-cottage", "sp-bgen-boiler-pumphouse", "sp-bgen-town-rowhouse"],
  "row-soot-4": ["sp-bgen-town-rowhouse", "sp-bgen-foundry-smithy", "sp-bgen-terrace-cottage"],
  "guild-hall": ["sp-bgen-crystal-exhibition-portico", "sp-bgen-clockwork-parliament-spire", "sp-bgen-airship-berth-office"],
  "clock-tower": ["sp-bgen-clockwork-parliament-spire", "sp-bgen-pressure-gauge-tower", "sp-bgen-clockwork-workshop"],
  factory: ["sp-bgen-guild-rail-foundry", "sp-bgen-turbine-generator", "sp-bgen-foundry-smithy", "sp-bgen-boiler-foundry-courtyard"],
  "boiler-house": ["sp-bgen-boiler-pumphouse", "sp-bgen-turbine-generator", "sp-ogv2-bgen-grand-boiler", "sp-bgen-boiler-foundry-courtyard"],
  warehouse: ["sp-bgen-coal-depot", "sp-bgen-zeppelin-hangar", "sp-bgen-canal-warehouse", "sp-bgen-boiler-foundry-courtyard"],
  "dock-warehouse": ["sp-bgen-zeppelin-hangar", "sp-bgen-airship-berth-office", "sp-bgen-canal-warehouse", "sp-bgen-airship-gantry-skybridge"],
  station: ["sp-bgen-steam-station-arcade", "sp-bgen-airship-berth-office", "sp-ogv2-bgen-viaduct-station"],
  workshop: ["sp-bgen-foundry-smithy", "sp-bgen-clockwork-workshop", "sp-bgen-pressure-gauge-tower"],
  lab: ["sp-bgen-royal-apothecary", "sp-bgen-pressure-gauge-tower", "sp-bgen-crystal-exhibition-portico"],
  "pump-house": ["sp-bgen-boiler-pumphouse", "sp-bgen-pressure-gauge-tower", "sp-bgen-canal-warehouse"],
};

function resolveV2BuildingOverride(raw: string, pal: SteampunkPalette, idx: number, seed: number, maxHeight?: number): string | undefined {
  const trimmed = raw.trim();
  if (!trimmed) return undefined;
  if ((trimmed.startsWith("sp-bgen-") || trimmed.startsWith("sp-v2-") || trimmed.startsWith("sp-ogv2-") || trimmed.startsWith("sp-v4-")) && pal.kit(trimmed)) {
    return trimmed;
  }
  const short = trimmed.replace(/^sp-/, "");
  const pool = V2_SHORT_BUILDING_POOLS[short];
  if (pool) {
    const avail = pool.filter((id) => Boolean(pal.kit(id)));
    const fit = maxHeight !== undefined ? avail.filter((id) => (pal.kit(id)?.height ?? 0) <= maxHeight) : avail;
    const pickFrom = fit.length > 0 ? fit : avail;
    if (pickFrom.length > 0) {
      return pickFrom[Math.abs(seed * 5 + idx * 3) % pickFrom.length];
    }
  }
  const direct = trimmed.startsWith("sp-") ? trimmed : `sp-${trimmed}`;
  return pal.kit(direct) ? direct : undefined;
}

function v2BuildingLabel(kit: SteampunkKit): string {
  if (kit.name && kit.name.trim()) return kit.name.trim();
  return BUILDING_NAME[kit.id] ?? kit.id;
}

class V2Board {
  readonly lower: number[];
  readonly upper: number[];
  readonly groundMat: V2GroundMat[];
  readonly fixedLower: boolean[];
  readonly use: V2Use[];
  readonly reserved: boolean[];
  readonly recorder: DeferredPlacementRecorder;
  readonly buildings: SteampunkBuilding[] = [];
  readonly props: { kit: string; x: number; y: number }[] = [];
  readonly zones: SteampunkResult["zones"] = [];
  readonly notes: string[] = [];
  start: SteampunkCell | null = null;
  exitsList: SteampunkCell[] = [];

  constructor(
    readonly W: number,
    readonly H: number,
    readonly pal: SteampunkPalette,
    readonly rng: () => number,
    readonly seed: number,
    readonly baseMat: V2BaseMat,
  ) {
    this.lower = new Array<number>(W * H).fill(0);
    this.upper = new Array<number>(W * H).fill(-1);
    this.groundMat = new Array<V2GroundMat>(W * H).fill(baseMat);
    this.fixedLower = new Array<boolean>(W * H).fill(false);
    this.use = new Array<V2Use>(W * H).fill(baseMat);
    this.reserved = new Array<boolean>(W * H).fill(false);
    this.recorder = createDeferredPlacementRecorder(W, H);
  }

  inBounds(x: number, y: number): boolean {
    return x >= 0 && y >= 0 && x < this.W && y < this.H;
  }

  walk(x: number, y: number): boolean {
    if (!this.inBounds(x, y)) return false;
    const idx = y * this.W + x;
    const lo = this.lower[idx]!;
    const up = this.upper[idx]!;
    return this.pal.pass(lo) && (up < 0 || this.pal.pass(up));
  }

  zone(name: string, use: string, rect: Rect): void {
    this.zones.push({ name, use, rect });
  }

  private baseTile(mat: V2BaseMat, x: number, y: number): number {
    const grid = this.pal.base4x4?.[V2_BASE_KEY[mat]];
    if (grid && grid.length === 16) {
      return grid[(y % 4) * 4 + (x % 4)]!;
    }
    const fallbackPiece = mat === "turf" ? "grass" : mat === "cinder" ? "cinder" : "cobble";
    const t = this.pal.tile(fallbackPiece);
    return t >= 0 ? t : Math.max(0, this.pal.tile("cobble"));
  }

  paintCell(x: number, y: number, mat: V2GroundMat): void {
    if (!this.inBounds(x, y)) return;
    const idx = y * this.W + x;
    this.groundMat[idx] = mat;
    const u = this.use[idx];
    if (u !== "building" && u !== "prop" && u !== "bridge" && u !== "arch" && u !== "rail") {
      this.use[idx] = mat;
    }
  }

  paint(r: Rect, mat: V2GroundMat): void {
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        this.paintCell(x, y, mat);
      }
    }
  }

  paintRounded(r: Rect, mat: V2GroundMat, cornerCut = 2): void {
    for (let dy = 0; dy < r.h; dy++) {
      const distY = Math.min(dy, r.h - 1 - dy);
      for (let dx = 0; dx < r.w; dx++) {
        const distX = Math.min(dx, r.w - 1 - dx);
        if (distX + distY < cornerCut) continue;
        this.paintCell(r.x + dx, r.y + dy, mat);
      }
    }
  }

  reserve(r: Rect): void {
    for (let y = r.y; y < r.y + r.h; y++) {
      for (let x = r.x; x < r.x + r.w; x++) {
        if (this.inBounds(x, y)) this.reserved[y * this.W + x] = true;
      }
    }
  }

  roadLine(
    x0: number,
    y0: number,
    x1: number,
    y1: number,
    width: number,
    mat: V2GroundMat,
    reserveRoad = true,
    reserveWidth = Math.min(2, width),
  ): void {
    const half = Math.floor(width / 2);
    const rHalf = Math.floor(reserveWidth / 2);
    if (x0 === x1) {
      const ya = Math.min(y0, y1), yb = Math.max(y0, y1);
      const r: Rect = { x: x0 - half, y: ya, w: width, h: yb - ya + 1 };
      this.paint(r, mat);
      if (reserveRoad) this.reserve({ x: x0 - rHalf, y: ya, w: reserveWidth, h: yb - ya + 1 });
    } else if (y0 === y1) {
      const xa = Math.min(x0, x1), xb = Math.max(x0, x1);
      const r: Rect = { x: xa, y: y0 - half, w: xb - xa + 1, h: width };
      this.paint(r, mat);
      if (reserveRoad) this.reserve({ x: xa, y: y0 - rHalf, w: xb - xa + 1, h: reserveWidth });
    }
  }

  canPlace(
    r: Rect,
    margin: number,
    allow: readonly V2Use[],
    allowRailUpper = false,
    allowPartyWall = false,
  ): boolean {
    const minY = allowPartyWall ? 0 : 1;
    if (r.x < 1 || r.y < minY || r.x + r.w > this.W - 1 || r.y + r.h > this.H - 1) return false;
    const mx = allowPartyWall ? 0 : margin;
    for (let y = r.y - margin; y < r.y + r.h + margin; y++) {
      if (y < 0) continue;
      for (let x = r.x - mx; x < r.x + r.w + mx; x++) {
        if (!this.inBounds(x, y)) continue;
        const idx = y * this.W + x;
        const insideFoot = x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h;
        if (insideFoot) {
          if (this.reserved[idx] || !allow.includes(this.use[idx]!)) return false;
          if (this.upper[idx]! >= 0 && !(allowRailUpper && this.use[idx] === "rail")) return false;
        } else if (this.use[idx] === "building" || this.use[idx] === "bridge" || this.use[idx] === "arch") {
          return false;
        }
      }
    }
    return true;
  }

  stampRaw(kitId: string, x: number, y: number, mark: V2Use): SteampunkKit | undefined {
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
    roadY: number,
    roadMat: V2GroundMat,
    allowGround: readonly V2Use[],
    allowPartyWall = false,
    singleRowApron = false,
  ): SteampunkBuilding | undefined {
    const kit = this.pal.kit(kitId);
    if (!kit) return undefined;
    const r: Rect = { x, y, w: kit.width, h: kit.height };
    if (!this.canPlace(r, 1, allowGround, false, allowPartyWall)) return undefined;
    const ent = kit.door;
    const doorDy = ent?.dy ?? kit.height - 1;
    const dxs = ent
      ? Array.from({ length: ent.w }, (_, k) => ent.dx + k)
      : [Math.floor(kit.width / 2)];
    const doors = dxs.map((dx) => ({ x: x + dx, y: y + doorDy }));
    const access = dxs.map((dx) => ({ x: x + dx, y: y + doorDy + 1 }));
    for (const a of access) {
      const southExitY = singleRowApron ? Math.max(a.y, roadY) : Math.max(a.y + 1, y + kit.height, roadY);
      if (!this.inBounds(a.x, southExitY) || a.x < 1 || a.x >= this.W - 1) return undefined;
      for (let py = a.y; py <= southExitY; py++) {
        const u = this.use[py * this.W + a.x];
        if (u === "canal" || u === "building" || u === "bridge") return undefined;
      }
    }
    this.stampRaw(kitId, x, y, "building");
    // Paint full sidewalk apron immediately in front of building so storefront clutter sits on clean cobble/brick!
    const apronEnd = singleRowApron ? Math.max(y + kit.height, roadY) : Math.max(y + kit.height + 1, roadY);
    for (let ax = x; ax < x + kit.width; ax++) {
      for (let py = y + kit.height; py <= Math.min(this.H - 2, apronEnd); py++) {
        const u = this.use[py * this.W + ax];
        if (u !== "building" && u !== "canal" && u !== "bridge") {
          this.paintCell(ax, py, roadMat);
        }
      }
    }
    for (const a of access) {
      const southExitY = singleRowApron ? Math.max(a.y, roadY) : Math.max(a.y + 1, y + kit.height, roadY);
      for (let py = a.y; py <= southExitY; py++) {
        this.paintCell(a.x, py, roadMat);
      }
      this.reserve({ x: a.x, y: a.y, w: 1, h: southExitY - a.y + 1 });
    }
    const placed: SteampunkBuilding = {
      name: v2BuildingLabel(kit),
      kit: kit.id,
      rect: r,
      doors,
      access,
    };
    this.buildings.push(placed);
    return placed;
  }

  computeGroundLower(): number[] {
    const out = new Array<number>(this.W * this.H);
    for (let y = 0; y < this.H; y++) {
      for (let x = 0; x < this.W; x++) {
        const idx = y * this.W + x;
        const mat = this.groundMat[idx]!;
        if (mat === "turf" || mat === "cinder" || mat === "cobbleBase") {
          out[idx] = this.baseTile(mat, x, y);
          continue;
        }
        const atId = V2_AT_KEY[mat];
        const at = this.pal.autotiles?.[atId];
        if (!at) {
          out[idx] = this.baseTile(this.baseMat, x, y);
          continue;
        }
        const sameAt = (nx: number, ny: number): boolean => {
          if (!this.inBounds(nx, ny)) return true;
          const nm = this.groundMat[ny * this.W + nx]!;
          if (mat === "cobble") return nm === "cobble" || nm === "brick";
          if (mat === "cobbleCinder") return nm === "cobbleCinder" || nm === "brick";
          return nm === mat;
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
          out[idx] = at.variantMap[String(cm)] ?? at.variantMap["255"] ?? this.baseTile(this.baseMat, x, y);
        }
      }
    }
    return out;
  }

  finalizeGround(): void {
    const ground = this.computeGroundLower();
    for (let i = 0; i < ground.length; i++) {
      if (!this.fixedLower[i]) this.lower[i] = ground[i]!;
    }
  }

  checkAllReachable(): boolean {
    if (!this.start || !this.walk(this.start.x, this.start.y)) return false;
    const seen = new Set<number>([this.start.y * this.W + this.start.x]);
    const q: SteampunkCell[] = [this.start];
    while (q.length > 0) {
      const cur = q.pop()!;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = cur.x + dx, ny = cur.y + dy;
        const k = ny * this.W + nx;
        if (!this.inBounds(nx, ny) || seen.has(k) || !this.walk(nx, ny)) continue;
        seen.add(k);
        q.push({ x: nx, y: ny });
      }
    }
    for (const bld of this.buildings) {
      for (const d of bld.doors) {
        if (this.walk(d.x, d.y)) return false;
      }
      for (const a of bld.access) {
        if (!this.walk(a.x, a.y) || !seen.has(a.y * this.W + a.x)) return false;
        const hasOutLanding = [
          { x: a.x, y: a.y + 1 },
          { x: a.x - 1, y: a.y + 1 },
          { x: a.x + 1, y: a.y + 1 },
          { x: a.x, y: a.y + 2 },
          { x: a.x - 1, y: a.y },
          { x: a.x + 1, y: a.y },
        ].some((c) => this.inBounds(c.x, c.y) && this.walk(c.x, c.y));
        if (!hasOutLanding) return false;
      }
    }
    for (const ex of this.exitsList) {
      if (!this.walk(ex.x, ex.y) || !seen.has(ex.y * this.W + ex.x)) return false;
    }
    return true;
  }

  /**
   * Stamp a prop AFTER `finalizeGround()` with automatic BFS rollback if any door/access/landing/exit breaks.
   */
  placePropSafe(
    kitId: string,
    x: number,
    y: number,
    allow: readonly V2Use[],
    margin = 1,
    allowRailUpper = false,
    ignoreReserved = false,
  ): boolean {
    const kit = this.pal.kit(kitId);
    if (!kit) return false;
    const r: Rect = { x, y, w: kit.width, h: kit.height };
    if (r.x < 1 || r.y < 1 || r.x + r.w > this.W - 1 || r.y + r.h > this.H - 1) return false;
    for (let cy = r.y - margin; cy < r.y + r.h + margin; cy++) {
      for (let cx = r.x - margin; cx < r.x + r.w + margin; cx++) {
        if (!this.inBounds(cx, cy)) continue;
        const idx = cy * this.W + cx;
        const insideFoot = cx >= r.x && cx < r.x + r.w && cy >= r.y && cy < r.y + r.h;
        if (insideFoot) {
          if ((!ignoreReserved && this.reserved[idx]) || !allow.includes(this.use[idx]!)) return false;
          if (this.upper[idx]! >= 0 && !(allowRailUpper && this.use[idx] === "rail")) return false;
        } else if (this.use[idx] === "building" || this.use[idx] === "bridge" || this.use[idx] === "arch") {
          return false;
        }
      }
    }

    const snap: { idx: number; lo: number; up: number; fl: boolean; u: V2Use }[] = [];
    for (let dy = 0; dy < kit.height; dy++) {
      for (let dx = 0; dx < kit.width; dx++) {
        const idx = (y + dy) * this.W + (x + dx);
        snap.push({
          idx,
          lo: this.lower[idx]!,
          up: this.upper[idx]!,
          fl: this.fixedLower[idx]!,
          u: this.use[idx]!,
        });
      }
    }

    const mark: V2Use = kitId.includes("arch") || kitId.includes("gate") ? "arch" : "prop";
    const plLen = this.recorder.stamps.length;
    this.stampRaw(kitId, x, y, mark);
    if (!this.checkAllReachable()) {
      for (const s of snap) {
        this.lower[s.idx] = s.lo;
        this.upper[s.idx] = s.up;
        this.fixedLower[s.idx] = s.fl;
        this.use[s.idx] = s.u;
      }
      this.recorder.truncate(plLen);
      return false;
    }
    this.props.push({ kit: kit.id, x, y });
    return true;
  }

  placePropNearSafe(
    kitId: string,
    spots: readonly (readonly [number, number])[],
    allow: readonly V2Use[],
    margin = 1,
    allowRailUpper = false,
  ): boolean {
    for (const [x, y] of spots) {
      if (this.placePropSafe(kitId, x, y, allow, margin, allowRailUpper)) return true;
    }
    return false;
  }

  scatterTreesSafe(treeIds: readonly string[], count: number, allow: readonly V2Use[]): void {
    const avail = treeIds.filter((id) => Boolean(this.pal.kit(id)));
    if (avail.length === 0) return;
    for (let i = 0; i < count * 14 && count > 0; i++) {
      const id = avail[Math.floor(this.rng() * avail.length)]!;
      const kit = this.pal.kit(id)!;
      const x = 1 + Math.floor(this.rng() * (this.W - kit.width - 2));
      const y = 1 + Math.floor(this.rng() * (this.H - kit.height - 2));
      if (this.placePropSafe(id, x, y, allow, 1)) count--;
    }
  }
}

const FLUSH_INFILL_BUILDINGS: readonly string[] = [
  "sp-bgen-town-rowhouse",
  "sp-bgen-terrace-cottage",
  "sp-bgen-brass-gear-shop",
  "sp-bgen-steam-bakery",
  "sp-bgen-royal-apothecary",
  "sp-bgen-clockwork-workshop",
  "sp-bgen-gaslamp-tavern",
  "sp-bgen-canal-warehouse",
  "sp-bgen-boiler-pumphouse",
  "sp-bgen-foundry-smithy",
  "sp-bgen-coal-depot",
  "sp-bgen-pressure-gauge-tower",
  "sp-bgen-turbine-generator",
  "sp-bgen-airship-berth-office",
];

function packBuildingRow(
  b: V2Board,
  xStart: number,
  xEnd: number,
  southFaceY: number,
  roadY: number,
  roadMat: V2GroundMat,
  allowGround: readonly V2Use[],
  wantQueue: string[],
  pools: readonly (readonly string[])[],
  seed: number,
  tightPartyWall = true,
): void {
  let cursor = xStart;
  let slot = 0;
  let prevPlaced: SteampunkBuilding | undefined;
  while (cursor + 4 <= xEnd && slot < 14) {
    const candidates: string[] = [];
    if (wantQueue.length > 0) {
      candidates.push(wantQueue[0]!);
    }
    const pool = pools[(slot + Math.abs(seed)) % pools.length]!;
    const rot = Math.abs(seed * 13 + slot * 7);
    for (let k = 0; k < pool.length; k++) {
      const id = pool[(rot + k) % pool.length]!;
      if (!candidates.includes(id)) candidates.push(id);
    }
    for (let k = 0; k < FLUSH_INFILL_BUILDINGS.length; k++) {
      const inf = FLUSH_INFILL_BUILDINGS[(rot + k) % FLUSH_INFILL_BUILDINGS.length]!;
      if (!candidates.includes(inf)) candidates.push(inf);
    }

    let placed: SteampunkBuilding | undefined;
    let usedWant = false;
    // Pass 1: strictly unique across the entire map (`count === 0`); Pass 2: max 2 & never adjacent (`prevPlaced.kit !== cid`)!
    for (const maxAllowed of [0, 1]) {
      if (placed) break;
      for (const cid of candidates) {
        const kit = b.pal.kit(cid);
        if (!kit) continue;
        const usedCnt = b.buildings.filter((prev) => prev.kit === cid).length;
        if (usedCnt > maxAllowed) continue;
        if (prevPlaced && prevPlaced.kit === cid) continue;
        // Leave a 1-tile alley when adjacent building heights differ by >= 2 tiles so tall upper walls don't jut awkwardly!
        const heightJumpGap = prevPlaced && tightPartyWall && Math.abs(prevPlaced.rect.h - kit.height) >= 2 ? 1 : 0;
        const tryX = cursor + heightJumpGap;
        if (tryX + kit.width > xEnd) continue;
        const rawY = southFaceY - kit.height + 1;
        if (rawY < (tightPartyWall ? 0 : 1)) continue;
        const y = rawY;
        placed = b.placeBuilding(cid, tryX, y, roadY, roadMat, allowGround, tightPartyWall);
        if (placed) {
          cursor = tryX;
          if (wantQueue.length > 0 && cid === wantQueue[0]) usedWant = true;
          break;
        }
      }
    }
    if (usedWant) wantQueue.shift();
    if (placed) {
      prevPlaced = placed;
      cursor += placed.rect.w + (tightPartyWall ? 0 : 1);
      slot++;
    } else {
      prevPlaced = undefined;
      cursor += 1;
      slot++;
    }
  }
}

/**
 * Hug bespoke `object-gen-v2` storefront clutter (`2×2` & `1×2`) flush against retail/residential building fronts,
 * ONLY when the wall row behind `ry=0` is 100% opaque `lowerTiles` (`fixedLower && upper < 0`) so props NEVER punch holes
 * into walls, and skipping heavy industrial landmarks (`boiler`, `pumpworks`, `viaduct-station`, `canteen`, `gatehouse`).
 */
function hugStorefrontClutter(
  b: V2Board,
  allow: readonly V2Use[],
  clutter2x2: readonly string[],
  clutter1x2: readonly string[],
  seed: number,
): void {
  const c2 = clutter2x2.filter((id) => Boolean(b.pal.kit(id)));
  const c1 = clutter1x2.filter((id) => Boolean(b.pal.kit(id)));
  if (c2.length === 0 && c1.length === 0) return;

  b.buildings.forEach((bld, bi) => {
    if (/boiler|pumpworks|viaduct-station|canteen|gatehouse|-bgen-/.test(bld.kit)) return;
    const doorXs = new Set(bld.doors.map((d) => d.x));
    const pyTop = bld.rect.y + bld.rect.h - 1;
    const pyBot = pyTop + 1;
    if (pyBot >= b.H - 1) return;

    if (c2.length > 0 && bld.rect.w >= 6) {
      const id2 = c2[Math.abs(seed * 5 + bi * 3) % c2.length]!;
      const lx = bld.rect.x;
      const topA = pyTop * b.W + lx;
      const topB = pyTop * b.W + lx + 1;
      const botA = pyBot * b.W + lx;
      const botB = pyBot * b.W + lx + 1;
      if (
        !doorXs.has(lx) && !doorXs.has(lx + 1) && !doorXs.has(lx + 2)
        && b.fixedLower[topA] && b.fixedLower[topB]
        && b.upper[topA]! < 0 && b.upper[topB]! < 0
        && !b.reserved[botA] && !b.reserved[botB]
        && allow.includes(b.use[botA]!) && allow.includes(b.use[botB]!)
        && b.upper[botA]! < 0 && b.upper[botB]! < 0
      ) {
        const snap = [topA, topB, botA, botB].map((idx) => ({
          idx, lo: b.lower[idx]!, up: b.upper[idx]!, fl: b.fixedLower[idx]!, u: b.use[idx]!,
        }));
        b.stampRaw(id2, lx, pyTop, "prop");
        b.use[topA] = "building";
        b.use[topB] = "building";
        if (b.checkAllReachable()) {
          b.props.push({ kit: id2, x: lx, y: pyTop });
        } else {
          for (const s of snap) {
            b.lower[s.idx] = s.lo; b.upper[s.idx] = s.up; b.fixedLower[s.idx] = s.fl; b.use[s.idx] = s.u;
          }
        }
      }
    }
    if (c1.length > 0) {
      const id1 = c1[Math.abs(seed * 7 + bi * 5 + 1) % c1.length]!;
      const rx = bld.rect.x + bld.rect.w - 1;
      const topR = pyTop * b.W + rx;
      const botR = pyBot * b.W + rx;
      if (
        !doorXs.has(rx) && !doorXs.has(rx - 1)
        && b.fixedLower[topR] && b.upper[topR]! < 0
        && !b.reserved[botR]
        && allow.includes(b.use[botR]!)
        && b.upper[botR]! < 0
      ) {
        const snap = [topR, botR].map((idx) => ({
          idx, lo: b.lower[idx]!, up: b.upper[idx]!, fl: b.fixedLower[idx]!, u: b.use[idx]!,
        }));
        b.stampRaw(id1, rx, pyTop, "prop");
        b.use[topR] = "building";
        if (b.checkAllReachable()) {
          b.props.push({ kit: id1, x: rx, y: pyTop });
        } else {
          for (const s of snap) {
            b.lower[s.idx] = s.lo; b.upper[s.idx] = s.up; b.fixedLower[s.idx] = s.fl; b.use[s.idx] = s.u;
          }
        }
      }
    }
  });
}

/**
 * Stamp a flush-fitting architectural/mechanical module (viaduct wall, walk-through arch, grand staircase,
 * factory perimeter wall, copper pipe manifold, tank rig, or compound gate) AFTER `finalizeGround()`,
 * rolling back automatically if BFS reachability to any building door or exit would break.
 */
function stampStructureSafe(
  b: V2Board,
  kitId: string,
  x: number,
  y: number,
  mark: V2Use = "prop",
  allowTopOverlap = false,
): boolean {
  const kit = b.pal.kit(kitId);
  if (!kit) return false;
  if (x < 0 || y < 0 || x + kit.width > b.W || y + kit.height > b.H) return false;

  for (let dy = 0; dy < kit.height; dy++) {
    const row = kit.rows[dy];
    if (!row) continue;
    for (let dx = 0; dx < kit.width; dx++) {
      const lo = row.tiles[dx] ?? -1;
      const up = row.upperTiles?.[dx] ?? -1;
      if (lo < 0 && up < 0) continue;
      const idx = (y + dy) * b.W + (x + dx);
      if (b.use[idx] === "building") return false;
      if (!allowTopOverlap && b.upper[idx]! >= 0 && b.use[idx] !== "rail") return false;
    }
  }

  const snap: { idx: number; lo: number; up: number; fl: boolean; u: V2Use }[] = [];
  for (let dy = 0; dy < kit.height; dy++) {
    for (let dx = 0; dx < kit.width; dx++) {
      const idx = (y + dy) * b.W + (x + dx);
      snap.push({
        idx,
        lo: b.lower[idx]!,
        up: b.upper[idx]!,
        fl: b.fixedLower[idx]!,
        u: b.use[idx]!,
      });
    }
  }

  b.stampRaw(kitId, x, y, mark);
  if (!b.checkAllReachable()) {
    for (const s of snap) {
      b.lower[s.idx] = s.lo;
      b.upper[s.idx] = s.up;
      b.fixedLower[s.idx] = s.fl;
      b.use[s.idx] = s.u;
    }
    return false;
  }
  b.props.push({ kit: kit.id, x, y });
  return true;
}

/**
 * Stamp a continuous background enclosure wall (`sp-v4-perim-factory-seg`, `sp-v4-perim-east-wing`, `sp-v4-viaduct-wall-ivy`)
 * behind foreground buildings: only unoccupied cells (`upper < 0 && use !== "building" && use !== "arch"`) receive wall tiles,
 * so background factory walls NEVER abort or leave empty holes when touching a boiler chimney or gatehouse!
 */
function stampBackgroundWallSafe(
  b: V2Board,
  kitId: string,
  x: number,
  y: number,
  mark: V2Use = "prop",
): boolean {
  const kit = b.pal.kit(kitId);
  if (!kit || x < 0 || y < 0 || x + kit.width > b.W || y + kit.height > b.H) return false;
  const snap: { idx: number; lo: number; up: number; fl: boolean; u: V2Use }[] = [];
  let wroteAny = false;
  for (let dy = 0; dy < kit.height; dy++) {
    const row = kit.rows[dy];
    if (!row) continue;
    for (let dx = 0; dx < kit.width; dx++) {
      const X = x + dx, Y = y + dy;
      const idx = Y * b.W + X;
      const lo = row.tiles[dx] ?? -1;
      const up = row.upperTiles?.[dx] ?? -1;
      if (lo < 0 && up < 0) continue;
      if (b.use[idx] === "arch") continue;
      // Allow solid `lower` wall bricks (`lo >= 0`) to fill behind foreground `upper` smoke/chimney tops (`!fixedLower`),
      // while never overwriting an occupied solid building body (`fixedLower`) or an occupied `upper` sprite!
      const canWriteLo = lo >= 0 && !b.fixedLower[idx];
      const canWriteUp = up >= 0 && !b.fixedLower[idx] && b.use[idx] !== "building" && b.upper[idx]! < 0;
      if (!canWriteLo && !canWriteUp) continue;
      snap.push({
        idx,
        lo: b.lower[idx]!,
        up: b.upper[idx]!,
        fl: b.fixedLower[idx]!,
        u: b.use[idx]!,
      });
      if (canWriteLo) {
        b.lower[idx] = lo;
        b.fixedLower[idx] = true;
      }
      if (canWriteUp) {
        b.upper[idx] = up;
      }
      if (b.use[idx] !== "building") b.use[idx] = mark;
      wroteAny = true;
    }
  }
  if (!wroteAny) return false;
  if (!b.checkAllReachable()) {
    for (const s of snap) {
      b.lower[s.idx] = s.lo;
      b.upper[s.idx] = s.up;
      b.fixedLower[s.idx] = s.fl;
      b.use[s.idx] = s.u;
    }
    return false;
  }
  b.props.push({ kit: kit.id, x, y });
  return true;
}

/**
 * Carbon v2 야외 맵도 북쪽 건물 줄 지붕 뒤(y < rect.y)의 막다른 틈을 무쇠 창살 담(`sp-fence` / `sp-fence-v`)으로 닫는다.
 */
function closeV2NorthRowBack(b: V2Board): SteampunkResult {
  const hFence = b.pal.kit("sp-fence") ? "sp-fence" : undefined;
  const vFence = b.pal.kit("sp-fence-v") ? "sp-fence-v" : hFence;
  const postSafe = (kitId: string | undefined, x: number, y: number): void => {
    if (!kitId || !b.inBounds(x, y) || !b.walk(x, y)) return;
    const idx = y * b.W + x;
    if (b.use[idx] === "canal" || b.use[idx] === "bridge" || b.use[idx] === "building") return;
    const prevLo = b.lower[idx]!;
    const prevUp = b.upper[idx]!;
    const prevFl = b.fixedLower[idx]!;
    const prevUse = b.use[idx]!;
    b.stampRaw(kitId, x, y, "prop");
    if (!b.checkAllReachable()) {
      b.lower[idx] = prevLo;
      b.upper[idx] = prevUp;
      b.fixedLower[idx] = prevFl;
      b.use[idx] = prevUse;
      return;
    }
    b.props.push({ kit: kitId, x, y });
  };
  const colBlockedTopY = (x: number, y0: number, y1: number): number => {
    for (let y = y0; y <= y1; y++) {
      if (!b.walk(x, y)) return y;
    }
    return y1 + 1;
  };
  const northBlds = b.buildings
    .filter((d) => d.rect.y < b.H / 3 || d.doors.some((c) => c.y <= Math.ceil(b.H / 3)))
    .sort((a, c) => a.rect.x - c.rect.x);
  for (const d of northBlds) {
    const yBottom = d.rect.y + d.rect.h - 1;
    const leftTop = colBlockedTopY(d.rect.x, d.rect.y, yBottom);
    const rightTop = colBlockedTopY(d.rect.x + d.rect.w - 1, d.rect.y, yBottom);
    for (let y = 0; y < leftTop; y++) {
      postSafe(vFence, d.rect.x - 1, y);
    }
    for (let y = 0; y < rightTop; y++) {
      postSafe(vFence, d.rect.x + d.rect.w, y);
    }
    // 건물 본체와 맞닿은 배관·담장 클러스터 위쪽(y < topY)의 비예약 막다른 빈 칸도 함께 닫는다.
    const seedX = d.doors[0]?.x ?? d.rect.x + Math.floor(d.rect.w / 2);
    const seedY = (d.doors[0]?.y ?? yBottom + 1) - 1;
    if (b.inBounds(seedX, seedY) && !b.walk(seedX, seedY)) {
      const body = new Set<number>([seedY * b.W + seedX]);
      const stack = [seedY * b.W + seedX];
      while (stack.length && body.size < 600) {
        const k = stack.pop()!, cx = k % b.W, cy = (k - cx) / b.W;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
          const nx = cx + dx, ny = cy + dy, nk = ny * b.W + nx;
          if (b.inBounds(nx, ny) && ny <= seedY + 1 && !b.walk(nx, ny) && !body.has(nk)) {
            body.add(nk);
            stack.push(nk);
          }
        }
      }
      const topByCol = new Map<number, number>();
      for (const k of body) {
        const cx = k % b.W, cy = (k - cx) / b.W;
        topByCol.set(cx, Math.min(topByCol.get(cx) ?? Infinity, cy));
      }
      for (const [cx, y0] of topByCol) {
        if (cx >= d.rect.x && cx < d.rect.x + d.rect.w) continue;
        for (let y = y0 - 1; y >= 0 && b.walk(cx, y); y--) {
          if (!b.reserved[y * b.W + cx]) postSafe(vFence, cx, y);
        }
      }
    }
  }
  return {
    lower: b.lower,
    upper: b.upper,
    buildings: b.buildings,
    start: b.start!,
    exits: b.exitsList,
    props: b.props,
    zones: b.zones,
    notes: b.notes,
    placements: b.recorder.build(b.computeGroundLower()),
  };
}

function composeSteampunkV2Outdoor(
  spec: SteampunkSpec,
  pal: SteampunkPalette,
  seed: number,
  rng: () => number,
): SteampunkResult {
  const W = spec.width;
  const H = spec.height;
  const cx = Math.floor(W / 2);
  const cy = Math.floor(H / 2);
  const streetUpperMaxH = spec.style === "street" ? (H >= 40 ? 10 : H >= 38 ? 7 : 6) : undefined;
  const wantQueue = (spec.buildings ?? [])
    .map((raw, i) => resolveV2BuildingOverride(raw, pal, i, seed, streetUpperMaxH))
    .filter((id): id is string => Boolean(id));

  const pickOne = (ids: readonly string[], salt: number): string | undefined => {
    const avail = ids.filter((id) => Boolean(pal.kit(id)));
    if (avail.length === 0) return undefined;
    return avail[Math.abs(seed * 11 + salt * 7) % avail.length];
  };

  // ═══════════════════════════════════════════════════════════════════════════
  // 1. `street` — High-Density Two-Tier Red-Brick Railway Viaduct, 3 Vaulted Arches,
  //               Connected Rowhouses + Twin Rose-Tree Planters + Steam Pumpworks!
  // ═══════════════════════════════════════════════════════════════════════════
  if (spec.style === "street") {
    const b = new V2Board(W, H, pal, rng, seed, "cinder");
    const allowStreet: readonly V2Use[] = ["cinder", "cobbleCinder", "brick", "grate"];
    const viaductY = H >= 40 ? 15 : H >= 38 ? 12 : 11;
    const upperRoadY = viaductY - 4;                 // 11 on H=40 -> 10 full rows (y=0..9) for bgen Upper Skyline!
    const railY = viaductY - 2;                      // 13 on H=40
    const lowerMidY = viaductY + 8;                  // 23 on H=40
    const rowFaceY = Math.min(H - 9, viaductY + 15); // 30 on H=40 (y=24..30)
    const forecourtRoadY = rowFaceY + 2;             // 32 on H=40
    const southPromY = H - 4;                        // 36 on H=40
    const archPassX = W >= 50 ? 21 : Math.max(15, cx - 4);
    const aveCenterX = archPassX + 4;
    const grandStairsX = W >= 50 ? 1 : 2;

    // Upper Station Colonnade Walk & Civic Avenue (`y = upperRoadY - 1 .. upperRoadY + 1`)
    b.paint({ x: 1, y: upperRoadY - 1, w: W - 2, h: 3 }, "cobbleCinder");
    b.reserve({ x: 2, y: upperRoadY - 1, w: W - 4, h: 1 });
    b.paint({ x: grandStairsX + 5, y: railY, w: W - (grandStairsX + 6), h: 2 }, "cobbleCinder");

    // Left Grand Staircase Connector (`x = grandStairsX .. grandStairsX + 4`, stopping cobble at `viaductY + 7` so `y = lowerMidY` stays uniform dark cinder!)
    b.paint({ x: grandStairsX, y: upperRoadY, w: 5, h: viaductY + 8 - upperRoadY }, "cobbleCinder");
    b.reserve({ x: grandStairsX + 1, y: upperRoadY, w: 3, h: lowerMidY - upperRoadY + 1 });
    b.reserve({ x: grandStairsX + 1, y: lowerMidY, w: archPassX + 3 - grandStairsX, h: 1 });

    // Broad Central Vaulted Cobblestone Promenade (`8w` straight down from the center arch)
    b.paint({ x: archPassX, y: upperRoadY, w: 8, h: H - upperRoadY }, "cobbleCinder");
    b.reserve({ x: archPassX + 2, y: upperRoadY, w: 4, h: H - upperRoadY });
    if (W >= 50) {
      b.paint({ x: archPassX - 4, y: lowerMidY + 1, w: 16, h: 6 }, "cobbleCinder");
    }

    // Rowhouse/Pumpworks Forecourt Street & South Promenade
    b.paint({ x: 1, y: rowFaceY + 1, w: W - 2, h: 2 }, "cobbleCinder");
    b.reserve({ x: 2, y: forecourtRoadY, w: W - 4, h: 1 });
    b.paint({ x: 1, y: southPromY - 1, w: W - 2, h: 2 }, "cobbleCinder");
    b.reserve({ x: 2, y: southPromY, w: W - 4, h: 1 });

    if (southPromY - forecourtRoadY >= 3) {
      b.paint({ x: 2, y: forecourtRoadY + 1, w: archPassX - 3, h: southPromY - forecourtRoadY - 1 }, "brick");
      b.paint({ x: archPassX + 9, y: forecourtRoadY + 1, w: W - archPassX - 11, h: southPromY - forecourtRoadY - 1 }, "grate");
    }

    b.zone("고가 기차역과 상부 벽-대-벽 시계탑 거리", "upper-viaduct-town", { x: 1, y: 0, w: W - 2, h: viaductY });
    b.zone("적벽돌 고가 철도 아치교와 하부 공방", "railway-viaduct", { x: 1, y: viaductY, w: W - 2, h: 8 });
    b.zone("무간격 연립 적벽돌 타운하우스와 앞마당", "workers-terrace", { x: 1, y: lowerMidY + 1, w: archPassX - 1, h: H - lowerMidY - 2 });
    b.zone("시립 증기 펌프장·압력탱크·하역 마당", "pumpworks-yard", { x: archPassX + 8, y: lowerMidY + 1, w: W - archPassX - 9, h: H - lowerMidY - 2 });

    // 1) Upper Tier Wall-to-Wall Diverse Civic & Shop Skyline
    const defaultStationId = pal.kit("sp-ogv2-bgen-viaduct-station") ? "sp-ogv2-bgen-viaduct-station" : "sp-bgen-steam-station-arcade";
    const requestedStation = wantQueue[0];
    const requestedStationY = requestedStation ? upperRoadY - 1 - (pal.kit(requestedStation)?.height ?? 6) : -1;
    let stationPlaced = requestedStation && requestedStationY >= 0
      ? b.placeBuilding(requestedStation, 1, requestedStationY, upperRoadY - 1, "cobbleCinder", allowStreet, true, true)
      : undefined;
    if (stationPlaced) {
      wantQueue.shift();
    } else {
      stationPlaced = b.placeBuilding(defaultStationId, 1, Math.max(0, upperRoadY - 7), upperRoadY - 1, "cobbleCinder", allowStreet, true, true);
    }
    const extraStreetBlds = pal.discover?.({
      role: "building",
      requireEntrance: true,
      exclude: /실내|indoor|interior|-in-|-iwall-|industrial|foundry|depot|mooring/iu,
      minWidth: 3,
      maxWidth: 7,
      maxHeight: 9,
      excludeIds: new Set(["sp-bgen-victorian-pub-hotel", "sp-bgen-crystal-exhibition-portico", "sp-bgen-steam-station-arcade", "sp-ogv2-bgen-grand-boiler", "sp-ogv2-bgen-sub-boiler-shed", "sp-ogv2-bgen-viaduct-station", "sp-ogv2-bgen-ind-gatehouse"]),
    }) ?? [];
    const upperTownPools: readonly (readonly string[])[] = [
      ["sp-bgen-victorian-pub-hotel", "sp-bgen-crystal-exhibition-portico", "sp-bgen-gaslamp-tavern", ...extraStreetBlds.slice(0, 2)],
      ["sp-bgen-steam-station-arcade", "sp-bgen-clockwork-workshop", "sp-bgen-pressure-gauge-tower", ...extraStreetBlds.slice(1, 3)],
      ["sp-bgen-brass-gear-shop", "sp-bgen-gaslamp-tavern", "sp-bgen-foundry-smithy"],
      ["sp-bgen-royal-apothecary", "sp-bgen-steam-bakery", "sp-bgen-boiler-pumphouse"],
      ["sp-bgen-steam-bakery", "sp-bgen-terrace-cottage", "sp-bgen-town-rowhouse"],
      ["sp-bgen-town-rowhouse", "sp-bgen-terrace-cottage", "sp-bgen-coal-depot"],
    ];
    packBuildingRow(b, 11, W - 1, upperRoadY - 2, upperRoadY - 1, "cobbleCinder", allowStreet, wantQueue, upperTownPools, seed, true);

    // 2) Lower Tier West: Unified `sp-bgen-*` Victorian Town Terrace Row (`x = 1..archPassX - 2`)
    const lowerWestPools: readonly (readonly string[])[] = [
      ["sp-bgen-town-rowhouse", "sp-bgen-steam-bakery", "sp-bgen-terrace-cottage"],
      ["sp-bgen-brass-gear-shop", "sp-bgen-royal-apothecary", "sp-bgen-clockwork-workshop"],
    ];
    packBuildingRow(b, 1, archPassX - 2, rowFaceY, forecourtRoadY, "cobbleCinder", allowStreet, wantQueue, lowerWestPools, seed + 3, true);

    // 3) Lower Tier East: Unified `sp-bgen-*` Workshop / Pumphouse / Tavern Row!
    const pumpX = W >= 50 ? archPassX + 12 : archPassX + 8;
    const placedPump = false;
    const lowerEastPools: readonly (readonly string[])[] = [
      ["sp-bgen-boiler-pumphouse", "sp-bgen-foundry-smithy", "sp-bgen-canal-warehouse"],
      ["sp-bgen-coal-depot", "sp-bgen-gaslamp-tavern", "sp-bgen-pressure-gauge-tower"],
    ];
    packBuildingRow(b, archPassX + 8, W - 1, rowFaceY, forecourtRoadY, "cobbleCinder", allowStreet, wantQueue, lowerEastPools, seed + 7, true);

    const start: SteampunkCell = { x: aveCenterX - 1, y: H - 2 };
    b.start = start;
    b.exitsList = [start];
    b.finalizeGround();

    // ── Assemble 100% Edge-to-Edge 8-Tall Red-Brick Railway Viaduct (`x = 1..49`, ZERO overlap, ZERO end gaps!) ──
    stampStructureSafe(b, "sp-ogv2-bgen-viaduct-grand-stairs", grandStairsX, viaductY, "arch");
    stampStructureSafe(b, "sp-ogv2-bgen-viaduct-arch-passage", archPassX, viaductY, "arch");

    const westCursor0 = grandStairsX + 5;
    const westSpanW = archPassX - westCursor0;
    if (westSpanW >= 15) {
      stampStructureSafe(b, "sp-ogv2-bgen-viaduct-wall-ivy", westCursor0, viaductY, "prop");
      stampStructureSafe(b, "sp-ogv2-bgen-viaduct-arch-workshop", westCursor0 + 3, viaductY, "prop");
      for (let wx = westCursor0 + 12; wx + 3 <= archPassX; wx += 3) {
        stampStructureSafe(b, "sp-ogv2-bgen-viaduct-wall-ivy", wx, viaductY, "prop");
      }
    } else if (westSpanW >= 9) {
      stampStructureSafe(b, "sp-ogv2-bgen-viaduct-arch-workshop", westCursor0, viaductY, "prop");
      for (let wx = westCursor0 + 9; wx + 3 <= archPassX; wx += 3) {
        stampStructureSafe(b, "sp-ogv2-bgen-viaduct-wall-ivy", wx, viaductY, "prop");
      }
    }

    const eastStart = archPassX + 8;
    const eastSpanW = W - eastStart;
    if (eastSpanW >= 15) {
      stampStructureSafe(b, "sp-ogv2-bgen-viaduct-wall-ivy", eastStart, viaductY, "prop");
      stampStructureSafe(b, "sp-ogv2-bgen-viaduct-arch-depot", eastStart + 3, viaductY, "prop");
      for (let ex = eastStart + 12; ex + 3 <= W; ex += 3) {
        stampBackgroundWallSafe(b, "sp-ogv2-bgen-viaduct-wall-ivy", ex, viaductY, "prop");
      }
      stampStructureSafe(b, "sp-ogv2-bgen-water-tower", W - 4, viaductY + 3, "prop", true);
    } else if (eastSpanW >= 9) {
      stampStructureSafe(b, "sp-ogv2-bgen-viaduct-arch-depot", eastStart, viaductY, "prop");
      for (let ex = eastStart + 9; ex + 3 <= W; ex += 3) {
        stampBackgroundWallSafe(b, "sp-ogv2-bgen-viaduct-wall-ivy", ex, viaductY, "prop");
      }
    }

    // Raised Granite Station Platform Curb (`1..4` & `8..19`) + Platform Stairs (`5..7`) + Unbroken Lower Rails + Forward Train!
    if (pal.kit("sp-ogv2-bgen-platform-curb-4w")) {
      stampStructureSafe(b, "sp-ogv2-bgen-platform-curb-4w", 1, upperRoadY, "prop");
      stampStructureSafe(b, "sp-ogv2-bgen-platform-stairs", 5, upperRoadY, "arch");
      stampStructureSafe(b, "sp-ogv2-bgen-platform-curb-4w", 8, upperRoadY, "prop");
      stampStructureSafe(b, "sp-ogv2-bgen-platform-curb-4w", 12, upperRoadY, "prop");
      stampStructureSafe(b, "sp-ogv2-bgen-platform-curb-4w", 16, upperRoadY, "prop");
    } else {
      stampStructureSafe(b, "sp-ogv2-bgen-platform-stairs", 5, upperRoadY, "arch");
    }
    if (pal.kit("sp-v2-prop-railway-track-h")) {
      for (let rx = grandStairsX + 5; rx + 4 <= W; rx += 4) {
        b.stampRaw("sp-v2-prop-railway-track-h", rx, railY, "rail");
        b.props.push({ kit: "sp-v2-prop-railway-track-h", x: rx, y: railY });
      }
    }
    const trainX = Math.max(18, W - 24);
    stampStructureSafe(b, "sp-ogv2-bgen-locomotive", trainX, railY - 1, "prop", true);
    stampStructureSafe(b, "sp-ogv2-bgen-pullman-coach", trainX + 7, railY - 1, "prop", true);
    if (trainX + 19 <= W - 4) {
      stampStructureSafe(b, "sp-ogv2-bgen-pullman-coach", trainX + 13, railY - 1, "prop", true);
    }
    stampStructureSafe(b, "sp-ogv2-bgen-rail-semaphore", W - 4, railY - 2, "prop", true);

    if (placedPump && pumpX + 16 <= W) {
      stampStructureSafe(b, "sp-v4-verdigris-tank-rig", pumpX + 10, rowFaceY - 6, "prop");
    }

    // Alternating Ivy & Plain South Retaining Embankment Walls + Closing Red-Brick End Piers (`sp-ogv2-bgen-wall-end-pier-1w`)!
    let lastLeftWallEnd = 0;
    for (let fx = 0, wi = 0; fx + 4 <= archPassX - 1; fx += 4, wi++) {
      const wid = wi % 2 === 0 ? "sp-ogv2-bgen-compound-wall-4w" : "sp-ogv2-bgen-compound-wall-plain-4w";
      if (stampStructureSafe(b, wid, fx, H - 3, "prop")) lastLeftWallEnd = fx + 4;
    }
    if (lastLeftWallEnd > 0 && lastLeftWallEnd < archPassX) {
      stampStructureSafe(b, "sp-ogv2-bgen-wall-end-pier-1w", lastLeftWallEnd, H - 3, "prop");
    }
    let lastRightWallEnd = 0;
    for (let fx = archPassX + 8, wi = 0; fx + 4 <= W - 1; fx += 4, wi++) {
      const wid = wi % 2 === 1 ? "sp-ogv2-bgen-compound-wall-4w" : "sp-ogv2-bgen-compound-wall-plain-4w";
      if (stampStructureSafe(b, wid, fx, H - 3, "prop")) lastRightWallEnd = fx + 4;
    }
    if (lastRightWallEnd > 0 && lastRightWallEnd < W) {
      stampStructureSafe(b, "sp-ogv2-bgen-wall-end-pier-1w", lastRightWallEnd, H - 3, "prop");
    }

    // Cast-Iron Victorian Gaslamps & London Plane Tree Planters!
    stampStructureSafe(b, "sp-ogv2-bgen-gaslamp-pillar", archPassX + 2, viaductY + 4, "prop", true);
    stampStructureSafe(b, "sp-ogv2-bgen-gaslamp-pillar", archPassX + 5, viaductY + 4, "prop", true);
    stampStructureSafe(b, "sp-ogv2-bgen-gaslamp-pillar", archPassX + 1, H - 4, "prop", true);
    stampStructureSafe(b, "sp-ogv2-bgen-gaslamp-pillar", archPassX + 6, H - 4, "prop", true);
    b.placePropNearSafe("sp-ogv2-bgen-tree-planter", [[archPassX - 4, lowerMidY + 2], [archPassX - 4, rowFaceY + 3]], allowStreet, 0);
    b.placePropNearSafe("sp-ogv2-bgen-tree-planter", [[archPassX + 8, lowerMidY + 2], [archPassX + 8, rowFaceY + 3]], allowStreet, 0);

    // Residential Rowhouse Forecourt & Industrial Grate Yard (`bgen`-matched hero props)
    b.placePropNearSafe("sp-ogv2-bgen-shrub-bed", [[2, forecourtRoadY + 1], [3, forecourtRoadY + 1]], allowStreet, 0);
    b.placePropNearSafe("sp-ogv2-bgen-park-bench-set", [[7, forecourtRoadY + 1], [8, forecourtRoadY + 1]], allowStreet, 0);
    b.placePropNearSafe("sp-ogv2-bgen-market-stall", [[13, forecourtRoadY + 1], [12, forecourtRoadY + 1]], allowStreet, 0);
    b.placePropNearSafe("sp-ogv2-bgen-shrub-bed", [[17, forecourtRoadY + 2], [2, forecourtRoadY + 3]], allowStreet, 0);
    b.placePropNearSafe("sp-ogv2-bgen-steam-carriage", [[29, upperRoadY], [35, upperRoadY]], allowStreet, 0);

    b.placePropNearSafe("sp-ogv2-bgen-steam-carriage", [[W - 8, forecourtRoadY + 1], [pumpX + 9, forecourtRoadY + 1]], allowStreet, 0);
    b.placePropNearSafe("sp-ogv2-bgen-crate-yard", [[W - 12, forecourtRoadY + 1], [pumpX + 6, forecourtRoadY + 1]], allowStreet, 0);
    b.placePropNearSafe("sp-ogv2-bgen-flywheel-skid", [[archPassX + 9, forecourtRoadY + 1], [pumpX, forecourtRoadY + 1]], allowStreet, 0);
    b.placePropNearSafe("sp-ogv2-bgen-handcart", [[pumpX + 2, forecourtRoadY + 2], [archPassX + 14, forecourtRoadY + 2]], allowStreet, 0);

    hugStorefrontClutter(
      b,
      allowStreet,
      ["sp-ogv2-bgen-crate-yard", "sp-ogv2-bgen-handcart"],
      ["sp-ogv2-bgen-gaslamp-pillar", "sp-ogv2-bgen-shrub-bed"],
      seed,
    );
    sprinkleDiscoveredV2Props(b, allowStreet, "street", seed);

    return closeV2NorthRowBack(b);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // 2. `industrial` — 100% Enclosed Red-Brick Factory Compound, Central Copper Boiler,
  //                   3-Shed Connected Valve-Pipe Manifold, Coal Tipple & Sealed Wall!
  // ═══════════════════════════════════════════════════════════════════════════
  if (spec.style === "industrial") {
    const b = new V2Board(W, H, pal, rng, seed, "cinder");
    const allowInd: readonly V2Use[] = ["cinder", "cobbleCinder", "grate"];
    const has3Sheds = H >= 44 && W >= 52;
    const boilerX = W >= 52 ? 20 : cx - 5;
    const boilerY = 5;
    const leftArchX = W >= 52 ? 11 : boilerX - 8;
    const rightArchX = boilerX + 13;
    const pipeX = boilerX + 16;
    const shedX = boilerX + 19;
    const courtyardRoadY = has3Sheds ? 24 : 22;
    const gateY = H >= 46 ? H - 19 : H - 16;
    const southRoadY = H - 6;
    const railY = H - 4;
    const gateX = cx - 2;

    // Clean U-Shaped Cobblestone Haul Loop (no oversized cobble slab below boiler!)
    b.paint({ x: 4, y: 6, w: leftArchX - 2, h: 1 }, "cobbleCinder");
    b.reserve({ x: 5, y: 6, w: leftArchX - 3, h: 1 });
    b.paint({ x: leftArchX + 1, y: 4, w: 2, h: courtyardRoadY - 2 }, "cobbleCinder");
    b.reserve({ x: leftArchX + 1, y: 4, w: 2, h: courtyardRoadY - 2 });
    b.paint({ x: rightArchX + 1, y: 4, w: 2, h: courtyardRoadY - 2 }, "cobbleCinder");
    b.reserve({ x: rightArchX + 1, y: 4, w: 2, h: courtyardRoadY - 2 });
    b.paintRounded({ x: leftArchX + 1, y: courtyardRoadY - 1, w: rightArchX - leftArchX + 2, h: 3 }, "cobbleCinder", 1);
    b.reserve({ x: leftArchX + 1, y: courtyardRoadY, w: rightArchX - leftArchX + 2, h: 1 });
    // Narrow 2-tile boiler front walkway connecting pit grate (`y=14`) down to haul loop (`y=23`)!
    b.paint({ x: boilerX + 4, y: boilerY + 9, w: 2, h: courtyardRoadY - (boilerY + 9) }, "cobbleCinder");
    b.reserve({ x: boilerX + 4, y: boilerY + 8, w: 2, h: courtyardRoadY - (boilerY + 8) + 1 });

    // East Sub-Boiler Sheds 1-tile alleys & bypass lane (`x = shedX + 7`)
    if (shedX + 7 < W - 1) {
      b.paint({ x: shedX, y: 12, w: 8, h: 1 }, "cobbleCinder");
      b.paint({ x: shedX, y: 18, w: 8, h: 1 }, "cobbleCinder");
      b.paint({ x: shedX + 7, y: 12, w: 1, h: courtyardRoadY - 10 }, "cobbleCinder");
      b.reserve({ x: shedX + 7, y: 12, w: 1, h: courtyardRoadY - 10 });
      b.paint({ x: rightArchX + 1, y: courtyardRoadY, w: shedX + 8 - rightArchX, h: 2 }, "cobbleCinder");
      b.reserve({ x: rightArchX + 1, y: courtyardRoadY, w: shedX + 8 - rightArchX, h: 1 });
    }

    // Central Compound Gate Avenue straight down across the railway to `start`
    b.paint({ x: gateX, y: courtyardRoadY, w: 4, h: H - courtyardRoadY }, "cobbleCinder");
    b.reserve({ x: gateX + 1, y: courtyardRoadY, w: 2, h: H - courtyardRoadY });

    // Lower Workers' Foundry Street & Southern Railway Bed
    b.paint({ x: 1, y: southRoadY - 1, w: W - 2, h: 3 }, "cobbleCinder");
    b.reserve({ x: 2, y: southRoadY, w: W - 4, h: 1 });
    b.paint({ x: 0, y: railY, w: W, h: 3 }, "cobbleCinder");

    // Tight Sunken Cast-Iron Grate Pit (`y = 6..13`, flush with boiler & twin stone stairs — ZERO skinny grate tails!)
    b.paint({ x: boilerX - 2, y: boilerY + 1, w: 14, h: 8 }, "grate");
    b.paint({ x: 2, y: courtyardRoadY, w: leftArchX + 1, h: 2 }, "cobbleCinder");
    b.reserve({ x: 3, y: courtyardRoadY, w: leftArchX, h: 1 });

    b.zone("중앙 대형 적동 보일러 피트", "boiler-pit", { x: boilerX - 2, y: boilerY, w: 14, h: 9 });
    b.zone("3연동 밸브 배관망 부속 화로 공방열", "sub-boiler-sheds", { x: pipeX, y: 7, w: W - pipeX - 1, h: 18 });
    b.zone("석탄 호퍼·컨베이어·광차 야적장", "coal-tipple-yard", { x: 1, y: 7, w: leftArchX, h: 10 });
    b.zone("하부 벽-대-벽 주물 공장 거리와 증기 철도", "lower-foundry-row", { x: 1, y: gateY + 3, w: W - 2, h: H - gateY - 4 });

    // 1) NW Industrial Gatehouse (`10×6` at `(1, 0..5)`)
    const nwGatehouse = wantQueue.shift() ?? (
      W >= 52 && pal.kit("sp-ogv2-bgen-ind-gatehouse")
        ? "sp-ogv2-bgen-ind-gatehouse"
        : pickOne(["sp-bgen-foundry-smithy", "sp-bgen-coal-depot"], 1)
    );
    if (nwGatehouse) {
      b.placeBuilding(nwGatehouse, 1, 0, 6, "cobbleCinder", allowInd, true, true);
    }

    // 2) Monumental Central Riveted Gunmetal & Verdigris Steam Boiler (`10×8` at `(boilerX, 5)`, `singleRowApron = true` on `grate`!)
    if (pal.kit("sp-ogv2-bgen-grand-boiler")) {
      b.placeBuilding("sp-ogv2-bgen-grand-boiler", boilerX, boilerY, boilerY + 8, "grate", allowInd, true, true);
    }

    // 3) THREE Stacked Sub-Boiler Sheds (`7×5`)
    let placedShed1 = false;
    let placedShed2 = false;
    let placedShed3 = false;
    if (has3Sheds && pal.kit("sp-ogv2-bgen-sub-boiler-shed") && pal.kit("sp-ogv2-bgen-pipe-cross-valve")) {
      placedShed1 = Boolean(b.placeBuilding("sp-ogv2-bgen-sub-boiler-shed", shedX, 7, 12, "cobbleCinder", allowInd, true, true));
      placedShed2 = Boolean(b.placeBuilding("sp-ogv2-bgen-sub-boiler-shed", shedX, 13, 18, "cobbleCinder", allowInd, true, true));
      placedShed3 = Boolean(b.placeBuilding("sp-ogv2-bgen-sub-boiler-shed", shedX, 19, courtyardRoadY, "cobbleCinder", allowInd, true, true));
    } else if (pal.kit("sp-ogv2-bgen-sub-boiler-shed") && shedX + 7 < W - 1) {
      placedShed1 = Boolean(b.placeBuilding("sp-ogv2-bgen-sub-boiler-shed", shedX, 9, 14, "cobbleCinder", allowInd, true, true));
      placedShed2 = Boolean(b.placeBuilding("sp-ogv2-bgen-sub-boiler-shed", shedX, 16, courtyardRoadY, "cobbleCinder", allowInd, true, true));
    }

    // 4) South-West Industrial Workshop/Smithy (`6×6` at `(2, canteenY)`)
    const canteenY = courtyardRoadY - 6;
    if (pal.kit("sp-bgen-foundry-smithy") && leftArchX >= 10) {
      b.placeBuilding("sp-bgen-foundry-smithy", 2, canteenY - 1, courtyardRoadY, "cobbleCinder", allowInd, true, true);
    }

    // 5) Distinct West vs East Lower Foundry Rows — 100% Unified `sp-bgen-*`!
    const lowerWestFoundryPools: readonly (readonly string[])[] = [
      ["sp-bgen-guild-rail-foundry", "sp-bgen-turbine-generator", "sp-bgen-boiler-foundry-courtyard"],
      ["sp-bgen-coal-depot", "sp-bgen-boiler-pumphouse", "sp-bgen-foundry-smithy"],
      ["sp-bgen-pressure-gauge-tower", "sp-bgen-town-rowhouse", "sp-bgen-terrace-cottage"],
    ];
    const lowerEastFoundryPools: readonly (readonly string[])[] = [
      ["sp-bgen-turbine-generator", "sp-bgen-coal-depot", "sp-bgen-guild-rail-foundry", "sp-bgen-zeppelin-hangar"],
      ["sp-bgen-pressure-gauge-tower", "sp-bgen-boiler-pumphouse", "sp-bgen-clockwork-workshop"],
      ["sp-bgen-gaslamp-tavern", "sp-bgen-terrace-cottage", "sp-bgen-town-rowhouse"],
    ];
    packBuildingRow(b, 1, gateX, southRoadY - 2, southRoadY, "cobbleCinder", allowInd, wantQueue, lowerWestFoundryPools, seed + 3, true);
    packBuildingRow(b, gateX + 4, W - 1, southRoadY - 2, southRoadY, "cobbleCinder", allowInd, wantQueue, lowerEastFoundryPools, seed + 19, true);

    const start: SteampunkCell = { x: gateX + 1, y: H - 2 };
    b.start = start;
    b.exitsList = [start];
    b.finalizeGround();

    // ── 100% Exact-Fit North Factory Perimeter Wall + Clean L-Turned 6-Story East Wing! ──
    stampStructureSafe(b, "sp-ogv2-bgen-perim-factory-arch", leftArchX, 0, "arch", true);
    stampStructureSafe(b, "sp-ogv2-bgen-perim-factory-arch", rightArchX, 0, "arch", true);
    for (let px = 1; px + 6 <= leftArchX; px += 6) {
      stampBackgroundWallSafe(b, "sp-ogv2-bgen-perim-factory-seg", px, 0, "prop");
    }
    for (let px = leftArchX + 4; px + 6 <= rightArchX; px += 6) {
      stampBackgroundWallSafe(b, "sp-ogv2-bgen-perim-factory-seg", px, 0, "prop");
    }
    if (rightArchX - (leftArchX + 4) === 16) {
      stampBackgroundWallSafe(b, "sp-ogv2-bgen-perim-pilaster-4w", rightArchX - 4, 0, "prop");
    }
    let eastWallX = rightArchX + 4;
    while (eastWallX + 6 <= W - 5) {
      stampBackgroundWallSafe(b, "sp-ogv2-bgen-perim-factory-seg", eastWallX, 0, "prop");
      eastWallX += 6;
    }
    if (eastWallX + 4 <= W - 5 && pal.kit("sp-ogv2-bgen-perim-pilaster-4w")) {
      stampBackgroundWallSafe(b, "sp-ogv2-bgen-perim-pilaster-4w", eastWallX, 0, "prop");
    }
    if (H >= 44 && pal.kit("sp-ogv2-bgen-perim-east-wing-top") && pal.kit("sp-ogv2-bgen-perim-east-wing-base")) {
      stampBackgroundWallSafe(b, "sp-ogv2-bgen-perim-east-wing-top", W - 5, 0, "prop");
      stampBackgroundWallSafe(b, "sp-ogv2-bgen-perim-east-wing-base", W - 5, 9, "prop");
    } else {
      stampBackgroundWallSafe(b, "sp-ogv2-bgen-perim-east-wing-top", W - 5, 0, "prop");
    }

    // ── Boiler Pit Stone Staircases (aligned flush at `boilerY + 4 = 9..12`!) & 3-Valve Connected Verdigris Pipe Manifold! ──
    stampStructureSafe(b, "sp-ogv2-bgen-pit-stairs-l", boilerX - 2, boilerY + 4, "arch");
    stampStructureSafe(b, "sp-ogv2-bgen-pit-stairs-r", boilerX + 10, boilerY + 4, "arch");

    if (placedShed1) {
      for (let hx = boilerX + 10; hx + 2 <= pipeX; hx += 2) {
        stampStructureSafe(b, "sp-ogv2-bgen-pipe-h-2w", hx, boilerY + 4, "prop", true);
      }
      if (has3Sheds && placedShed2 && placedShed3) {
        stampStructureSafe(b, "sp-ogv2-bgen-pipe-cross-valve", pipeX, 9, "prop", true);
        stampStructureSafe(b, "sp-ogv2-bgen-pipe-v-2h", pipeX, 11, "prop", true);
        stampStructureSafe(b, "sp-ogv2-bgen-pipe-v-2h", pipeX, 13, "prop", true);
        stampStructureSafe(b, "sp-ogv2-bgen-pipe-tee-valve", pipeX, 15, "prop", true);
        stampStructureSafe(b, "sp-ogv2-bgen-pipe-v-2h", pipeX, 17, "prop", true);
        stampStructureSafe(b, "sp-ogv2-bgen-pipe-v-2h", pipeX, 19, "prop", true);
        stampStructureSafe(b, "sp-ogv2-bgen-pipe-elbow-ne", pipeX, 21, "prop", true);
      } else {
        stampStructureSafe(b, "sp-ogv2-bgen-pipe-elbow-se", pipeX, boilerY + 4, "prop", true);
        if (placedShed2) {
          stampStructureSafe(b, "sp-ogv2-bgen-pipe-tee-valve", pipeX, 11, "prop", true);
          stampStructureSafe(b, "sp-ogv2-bgen-pipe-v-2h", pipeX, 13, "prop", true);
          stampStructureSafe(b, "sp-ogv2-bgen-pipe-v-2h", pipeX, 15, "prop", true);
          stampStructureSafe(b, "sp-ogv2-bgen-pipe-elbow-ne", pipeX, 18, "prop", true);
        } else {
          stampStructureSafe(b, "sp-ogv2-bgen-pipe-elbow-ne", pipeX, 11, "prop", true);
        }
      }
    }

    // ── West Coal Hopper + Gantry Crane + Coal Mounds + CINDER Spur Track + Courtyard Benches! ──
    stampStructureSafe(b, "sp-ogv2-bgen-coal-hopper", 1, 7, "prop");
    stampStructureSafe(b, "sp-ogv2-bgen-gantry-crane", 8, 8, "prop");
    stampStructureSafe(b, "sp-ogv2-bgen-coal-mound", 1, 13, "prop");
    const spurKit = pal.kit("sp-v4-cinder-spur-track") ? "sp-v4-cinder-spur-track" : "sp-v2-prop-railway-track-h";
    if (pal.kit(spurKit) && leftArchX >= 11) {
      b.stampRaw(spurKit, 5, 14, "rail");
      b.props.push({ kit: spurKit, x: 5, y: 14 });
      stampStructureSafe(b, "sp-ogv2-bgen-handcart", 6, 14, "prop", true);
      stampStructureSafe(b, "sp-ogv2-bgen-rail-buffer", 9, 14, "prop", true);
    }
    stampStructureSafe(b, "sp-ogv2-bgen-notice-board", 9, canteenY + 2, "prop");
    b.placePropNearSafe("sp-ogv2-bgen-tree-planter", [[14, canteenY], [14, canteenY - 1]], allowInd, 0);
    b.placePropNearSafe("sp-ogv2-bgen-park-bench-set", [[2, courtyardRoadY + 1], [6, courtyardRoadY + 1]], allowInd, 0);

    // ── Curated Courtyard Machinery & Cargo Clusters ──
    b.placePropNearSafe("sp-ogv2-bgen-flywheel-skid", [[boilerX - 2, boilerY + 11], [boilerX - 1, boilerY + 11]], allowInd, 0);
    b.placePropNearSafe("sp-ogv2-bgen-flywheel-skid", [[boilerX + 9, boilerY + 11], [boilerX + 8, boilerY + 11]], allowInd, 0);
    b.placePropNearSafe("sp-ogv2-bgen-coal-mound", [[boilerX - 2, boilerY + 15], [boilerX + 8, boilerY + 15]], allowInd, 0);
    b.placePropNearSafe("sp-ogv2-bgen-crate-yard", [[15, 8], [boilerX - 2, boilerY + 16]], allowInd, 0);
    b.placePropNearSafe("sp-ogv2-bgen-crate-yard", [[pipeX, 6], [pipeX - 1, courtyardRoadY + 1]], allowInd, 0);
    b.placePropNearSafe("sp-ogv2-bgen-handcart", [[shedX + 1, courtyardRoadY + 1], [boilerX + 9, boilerY + 15]], allowInd, 0);
    b.placePropNearSafe("sp-ogv2-bgen-shrub-bed", [[gateX - 5, gateY - 3], [gateX - 4, gateY - 3]], allowInd, 0);
    b.placePropNearSafe("sp-ogv2-bgen-shrub-bed", [[gateX + 6, gateY - 3], [gateX + 5, gateY - 3]], allowInd, 0);

    // ── Edge-to-Edge Sealed Industrial Compound Wall (`ind-wall` left + `ind-wall-r` right -> ZERO double pier & capped right end!) ──
    stampStructureSafe(b, "sp-ogv2-bgen-iron-gear-gate", gateX, gateY - 1, "arch");
    for (let wx = gateX - 4, wi = 0; wx >= -3; wx -= 4, wi++) {
      const wid = wi % 2 === 0 ? "sp-ogv2-bgen-ind-wall-4w" : "sp-ogv2-bgen-ind-wall-ivy-4w";
      stampBackgroundWallSafe(b, wid, Math.max(0, wx), gateY - 1, "prop");
      if (wx <= 0) break;
    }
    for (let wx = gateX + 4, wi = 0; wx < W; wx += 4, wi++) {
      const wid = pal.kit("sp-ogv2-bgen-ind-wall-r-4w")
        ? (wi % 2 === 0 ? "sp-ogv2-bgen-ind-wall-r-4w" : "sp-ogv2-bgen-ind-wall-r-ivy-4w")
        : (wi % 2 === 1 ? "sp-ogv2-bgen-ind-wall-4w" : "sp-ogv2-bgen-ind-wall-ivy-4w");
      stampBackgroundWallSafe(b, wid, Math.min(wx, W - 4), gateY - 1, "prop");
      if (wx + 4 >= W) break;
    }

    // ── Unbroken Southern Steam Railway Line + 100% Coupled Eastbound Consist (`[Coach][Tender][Locomotive ->]`)! ──
    if (pal.kit("sp-v2-prop-railway-track-h")) {
      for (let rx = 0; rx + 4 <= W; rx += 4) {
        b.stampRaw("sp-v2-prop-railway-track-h", rx, railY, "rail");
        b.props.push({ kit: "sp-v2-prop-railway-track-h", x: rx, y: railY });
      }
    }
    b.placePropSafe("sp-ogv2-bgen-rail-buffer", 1, railY, ["cobbleCinder", "cinder", "rail"], 0, true);
    const indTrainX = gateX + 5;
    stampStructureSafe(b, "sp-ogv2-bgen-locomotive", indTrainX, railY - 1, "prop", true);
    stampStructureSafe(b, "sp-ogv2-bgen-pullman-coach", indTrainX + 7, railY - 1, "prop", true);
    if (indTrainX + 19 <= W - 1) {
      stampStructureSafe(b, "sp-ogv2-bgen-rail-semaphore", indTrainX + 19, railY - 2, "prop", true);
    }
    b.placePropNearSafe("sp-ogv2-bgen-steam-carriage", [[6, southRoadY - 1], [13, southRoadY - 1]], allowInd, 0);

    for (const [gx, gy] of [[gateX - 1, gateY - 3], [gateX + 4, gateY - 3], [gateX - 1, southRoadY - 1], [gateX + 4, southRoadY - 1]] as const) {
      b.placePropNearSafe("sp-ogv2-bgen-gaslamp-pillar", [[gx, gy]], allowInd, 0);
    }
    hugStorefrontClutter(
      b,
      allowInd,
      ["sp-ogv2-bgen-crate-yard", "sp-ogv2-bgen-flywheel-skid"],
      ["sp-ogv2-bgen-gaslamp-pillar", "sp-ogv2-bgen-shrub-bed"],
      seed,
    );
    sprinkleDiscoveredV2Props(b, allowInd, "industrial", seed);

    return closeV2NorthRowBack(b);
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // 3. `dock` — Uniform 6-Wide Thames Emerald Canal, N–S Moored Narrowboats,
  //             8×4 Granite/Iron Bridge, Dedicated Coal Quay & Moored Airship Pad!
  // ═══════════════════════════════════════════════════════════════════════════
  const b = new V2Board(W, H, pal, rng, seed, "cobbleBase");
  const canalW = 6;
  const canalX = Math.max(15, Math.min(17, Math.floor(W * 0.32))); // 16 on W=50 -> uniform canal `x = 16..21`!
  const bridgeY = cy - 1;
  const northQuayY = 10;
  const startX = Math.min(W - 6, canalX + canalW + 3); // 25 on W=50
  const allowDock: readonly V2Use[] = ["cobbleBase", "brick", "grate"];

  // Uniform 6-tile-wide emerald canal straight from top (`y = 0`) to bottom (`y = H - 1`)
  b.paint({ x: canalX, y: 0, w: canalW, h: H }, "canal");

  // East Quayside Market Plaza (`brick`) + Dedicated SE Cast-Iron Airship Mooring Deck (`grate` inside `brick`)!
  // West Quay (`x = 1..15`) stays uniform heavy granite stone (`cobbleBase`) so Coal Hopper & Mounds NEVER straddle brick curbs!
  b.paint({ x: canalX + canalW + 2, y: northQuayY, w: W - (canalX + canalW + 3), h: Math.max(8, bridgeY - northQuayY + 3) }, "brick");
  b.paint({ x: startX + 2, y: bridgeY + 4, w: Math.max(8, W - startX - 3), h: H - bridgeY - 7 }, "brick");
  if (W >= 50) {
    b.paint({ x: W - 18, y: bridgeY + 5, w: 16, h: 7 }, "grate");
  }

  // Unified 8x4 Basalt & Riveted Cast-Iron Canal Bridge (`x = canalX - 1 .. canalX + canalW`)
  const bridgeKit = pal.kit("sp-ogv2-bgen-canal-bridge") ? "sp-ogv2-bgen-canal-bridge" : "sp-v4-canal-iron-bridge-8w";
  b.stampRaw(bridgeKit, canalX - 1, bridgeY, "bridge");
  b.props.push({ kit: bridgeKit, x: canalX - 1, y: bridgeY });

  b.reserve({ x: startX - 1, y: northQuayY, w: 2, h: H - northQuayY });
  b.reserve({ x: 2, y: bridgeY + 1, w: W - 4, h: 2 });
  b.reserve({ x: canalX + canalW + 1, y: northQuayY, w: W - (canalX + canalW + 3), h: 1 });
  b.reserve({ x: 2, y: northQuayY - 1, w: canalX - 3, h: 1 });
  b.reserve({ x: canalX - 2, y: northQuayY - 1, w: 1, h: H - northQuayY - 2 });

  b.zone("템즈 에메랄드 운하와 화강암 무쇠 아치교", "canal", { x: canalX - 1, y: 0, w: canalW + 2, h: H });
  b.zone("운하 증기 펌프장과 압력탱크·시장 부두", "canal-pumpworks", { x: canalX + canalW + 1, y: northQuayY, w: W - canalX - canalW - 2, h: 9 });
  b.zone("비행정 계류 마스트·전용 착륙 갑판", "airship-apron", { x: startX + 2, y: bridgeY + 4, w: Math.max(8, W - startX - 3), h: H - bridgeY - 7 });
  b.zone("서안 연립 타운하우스·석탄 호퍼 부두", "west-quay", { x: 1, y: 1, w: canalX - 2, h: H - 2 });

  // 1) West Quayside North: 100% Unified `sp-bgen-*` Airship & Coal Dock Row (`x = 1..14`)!
  const westNorthPools: readonly (readonly string[])[] = [
    ["sp-bgen-coal-depot", "sp-bgen-airship-berth-office", "sp-bgen-town-rowhouse", "sp-bgen-terrace-cottage"],
    ["sp-bgen-boiler-pumphouse", "sp-bgen-foundry-smithy", "sp-bgen-steam-bakery"],
  ];
  packBuildingRow(b, 1, canalX - 1, northQuayY - 2, northQuayY - 1, "cobbleBase", allowDock, wantQueue, westNorthPools, seed + 1, true);

  // 2) West Quayside South: 100% Unified `sp-bgen-*` Hangar, Berth & Industrial Dock Frontage!
  const westSouthPools: readonly (readonly string[])[] = [
    ["sp-bgen-zeppelin-hangar", "sp-bgen-airship-berth-office", "sp-bgen-pressure-gauge-tower", "sp-bgen-coal-depot", "sp-bgen-canal-warehouse"],
    ["sp-bgen-boiler-pumphouse", "sp-bgen-foundry-smithy", "sp-bgen-gaslamp-tavern", "sp-bgen-town-rowhouse"],
  ];
  packBuildingRow(b, 1, canalX - 1, bridgeY + 9, bridgeY + 10, "cobbleBase", allowDock, wantQueue, westSouthPools, seed + 5, true);

  // 3) East Quayside North: 100% Unified `sp-bgen-*` Airship Terminal, Gauge Tower & Harbor Row!
  const eastPumpX = canalX + canalW + 1;
  const dockPlacedPump = false;
  const dockEastStart = eastPumpX;
  const dockEastPools: readonly (readonly string[])[] = [
    ["sp-bgen-airship-berth-office", "sp-bgen-zeppelin-hangar", "sp-bgen-turbine-generator"],
    ["sp-bgen-pressure-gauge-tower", "sp-bgen-boiler-pumphouse", "sp-bgen-foundry-smithy"],
    ["sp-bgen-clockwork-workshop", "sp-bgen-brass-gear-shop", "sp-bgen-royal-apothecary", "sp-bgen-gaslamp-tavern"],
  ];
  if (dockEastStart + 4 <= W - 1) {
    packBuildingRow(b, dockEastStart, W - 1, northQuayY - 2, northQuayY, "brick", allowDock, wantQueue, dockEastPools, seed, true);
  }

  const start: SteampunkCell = { x: startX, y: H - 2 };
  b.start = start;
  b.exitsList = [start];
  b.finalizeGround();

  if (dockPlacedPump) {
    stampStructureSafe(b, "sp-v4-verdigris-tank-rig", eastPumpX + 10, northQuayY - 8, "prop");
  }

  // Alternating Ivy & Plain South Embankment Walls + Closing Brick Piers (`sp-ogv2-bgen-wall-end-pier-1w`) all the way to Canal & East Border!
  let dockLeftWallEnd = 0;
  for (let fx = 2, wi = 0; fx + 4 <= canalX - 2; fx += 4, wi++) {
    const wid = wi % 2 === 0 ? "sp-ogv2-bgen-compound-wall-4w" : "sp-ogv2-bgen-compound-wall-plain-4w";
    if (stampStructureSafe(b, wid, fx, H - 3, "prop")) dockLeftWallEnd = fx + 4;
  }
  if (dockLeftWallEnd > 0 && dockLeftWallEnd <= canalX - 2) {
    stampStructureSafe(b, "sp-ogv2-bgen-wall-end-pier-1w", dockLeftWallEnd, H - 3, "prop");
  }
  let dockRightWallEnd = 0;
  for (let fx = startX + 3, wi = 0; fx + 4 <= W - 1; fx += 4, wi++) {
    const wid = wi % 2 === 1 ? "sp-ogv2-bgen-compound-wall-4w" : "sp-ogv2-bgen-compound-wall-plain-4w";
    if (stampStructureSafe(b, wid, fx, H - 3, "prop")) dockRightWallEnd = fx + 4;
  }
  if (dockRightWallEnd > 0 && dockRightWallEnd < W) {
    stampStructureSafe(b, "sp-ogv2-bgen-wall-end-pier-1w", dockRightWallEnd, H - 3, "prop");
  }
  stampStructureSafe(b, "sp-v2-prop-iron-railing-h", canalX + canalW + 2, bridgeY - 2, "prop");
  stampStructureSafe(b, "sp-v2-prop-iron-railing-h", canalX - 5, bridgeY - 2, "prop");

  // NORTH–SOUTH (`3×6`) Canal Barges moored lengthwise alongside West & East quay walls (leaving 3 tiles of open water!)
  if (pal.kit("sp-ogv2-bgen-canal-barge-a") && pal.kit("sp-ogv2-bgen-canal-barge-b")) {
    b.placePropNearSafe("sp-ogv2-bgen-canal-barge-a", [[canalX, 3], [canalX, 4]], ["canal"], 0);
    b.placePropNearSafe("sp-ogv2-bgen-canal-barge-b", [[canalX + 3, bridgeY + 6], [canalX + 3, bridgeY + 7]], ["canal"], 0);
  }

  // Waterside Cargo Cranes right beside the moored N–S barges!
  b.placePropNearSafe("sp-ogv2-bgen-cargo-crane", [[canalX + canalW, bridgeY + 7], [canalX + canalW, 5]], allowDock, 0);
  b.placePropNearSafe("sp-ogv2-bgen-cargo-crane", [[canalX - 3, 5], [canalX - 3, bridgeY + 6]], allowDock, 0);

  // West Granite Coal Quay: Hopper + Gantry Crane + Coal Mounds + Crate Stack
  stampStructureSafe(b, "sp-ogv2-bgen-coal-hopper", 1, northQuayY, "prop");
  stampStructureSafe(b, "sp-ogv2-bgen-gantry-crane", 8, northQuayY + 1, "prop");
  b.placePropNearSafe("sp-ogv2-bgen-coal-mound", [[2, northQuayY + 6], [8, northQuayY + 6]], allowDock, 0);
  b.placePropNearSafe("sp-ogv2-bgen-crate-yard", [[9, northQuayY + 6], [7, northQuayY + 6]], allowDock, 0);
  b.placePropNearSafe("sp-ogv2-bgen-park-bench-set", [[2, H - 6], [6, H - 6]], allowDock, 0);

  // Bustling East Quayside Market Plaza (`bgen`-matched fountain, stalls, benches, plane tree)
  b.placePropNearSafe("sp-ogv2-bgen-gear-fountain", [[eastPumpX + 3, northQuayY + 2], [eastPumpX + 4, northQuayY + 2]], allowDock, 0);
  b.placePropNearSafe("sp-ogv2-bgen-market-stall", [[eastPumpX + 9, northQuayY + 2], [eastPumpX + 10, northQuayY + 2]], allowDock, 0);
  b.placePropNearSafe("sp-ogv2-bgen-market-stall", [[eastPumpX + 14, northQuayY + 2], [eastPumpX + 15, northQuayY + 2]], allowDock, 0);
  b.placePropNearSafe("sp-ogv2-bgen-park-bench-set", [[eastPumpX + 9, northQuayY + 6], [eastPumpX + 5, northQuayY + 6]], allowDock, 0);
  b.placePropNearSafe("sp-ogv2-bgen-tree-planter", [[W - 6, northQuayY + 2], [W - 7, northQuayY + 2]], allowDock, 0);

  // Dedicated SE Cast-Iron Airship Mooring Pad (`grate`: Mooring Pylon + Storm-Grey Dirigible!)
  b.placePropNearSafe("sp-ogv2-bgen-mooring-pylon", [[W - 4, bridgeY + 5], [W - 5, bridgeY + 5]], allowDock, 0);
  b.placePropNearSafe("sp-ogv2-bgen-airship-dirigible", [[W - 14, bridgeY + 5], [W - 15, bridgeY + 5]], allowDock, 0);
  // Road cargo vehicles & crates stay on the West/South brick cargo lane outside the grate landing pad!
  b.placePropNearSafe("sp-ogv2-bgen-crate-yard", [[startX + 2, bridgeY + 5], [startX + 3, bridgeY + 5]], allowDock, 0);
  b.placePropNearSafe("sp-ogv2-bgen-handcart", [[startX + 2, bridgeY + 8], [startX + 3, bridgeY + 8]], allowDock, 0);
  b.placePropNearSafe("sp-ogv2-bgen-steam-carriage", [[startX + 2, H - 7], [startX + 3, H - 7]], allowDock, 0);
  b.placePropNearSafe("sp-ogv2-bgen-steam-carriage", [[startX + 10, H - 7], [startX + 11, H - 7]], allowDock, 0);
  b.placePropNearSafe("sp-ogv2-bgen-tree-planter", [[W - 6, H - 9], [W - 7, H - 9]], allowDock, 0);

  for (const [gx, gy] of [[canalX - 2, bridgeY - 2], [canalX + canalW + 1, bridgeY - 2], [startX - 2, H - 4], [startX + 2, H - 4]] as const) {
    stampStructureSafe(b, "sp-ogv2-bgen-gaslamp-pillar", gx, gy, "prop", true);
  }
  hugStorefrontClutter(
    b,
    allowDock,
    ["sp-ogv2-bgen-crate-yard", "sp-ogv2-bgen-handcart"],
    ["sp-ogv2-bgen-gaslamp-pillar", "sp-ogv2-bgen-shrub-bed"],
    seed,
  );
  sprinkleDiscoveredV2Props(b, allowDock, "dock", seed);

  return closeV2NorthRowBack(b);
}

const SP_OUTDOOR_AUTO_EXCLUDE_RE = /실내|indoor|interior|모듈 부품|modular-part|bgen-part|응접실|서재|객실|주점|카운터|침실|소파|축음기|연금|증류기|천체구의|차분연산기|자동인형|공압배관|망원경|보일러 기관|발전코일|-in-|-iwall-|chair|nightstand|wardrobe|bed|desk|cabinet|bookshelf|stool|sofa|crate-in|bar-counter|inn-counter|lathe|workbench|curio|furnace|anvil|drill-press|barge|boat|ship|airship|locomotive|tender|coach|tram|rail|viaduct|arch-gate|pipe|배관|platform|승강장|curb|perim|외벽|gear-gate|정문|stairs|fence|wall|bridge|다리|crane|hopper|boiler|보일러|decal|story|great-heart|hatch|room-door|ledger|lever/iu;

function sprinkleDiscoveredV2Props(
  b: V2Board,
  allow: readonly V2Use[],
  style: SteampunkOutdoorStyle,
  seed: number,
): void {
  const placed = new Set(b.props.map((p) => p.kit));
  const includeRe = style === "industrial"
    ? /ogv2|광차|석탄|수레|화물|화덕|기계|통|상자|가판|우체통|벤치|차량|트럭|삼륜|kiosk|cart|wagon|hopper|bench|crate/iu
    : style === "dock"
      ? /ogv2|수레|가판|키오스크|차량|마차|테라스|벤치|통|상자|삼륜|옴니버스|쿠페|kiosk|carriage|terrace|tricycle|omnibus|coupe|bench/iu
      : /ogv2|키오스크|가판|테라스|마차|쿠페|삼륜|옴니버스|벤치|우체통|가로등|kiosk|terrace|carriage|coupe|tricycle|omnibus|bench|postbox/iu;
  const discovered = (b.pal.discover?.({
    role: "prop",
    forbidEntrance: true,
    include: includeRe,
    exclude: SP_OUTDOOR_AUTO_EXCLUDE_RE,
    minWidth: 1,
    maxWidth: 6,
    minHeight: 1,
    maxHeight: 3,
    excludeIds: placed,
  }) ?? []).filter((id) => id.startsWith("sp-ogv2-bgen-"));
  if (!discovered.length) return;
  const rng = mulberry(seed * 4871 + style.length * 919);
  const picks = shuffle(rng, discovered);
  const anchors: [number, number][] = [];
  for (let y = 8; y < b.H - 4; y += 3) {
    for (let x = 2; x < b.W - 4; x += 5) {
      anchors.push([x, y]);
    }
  }
  const shuffledAnchors = shuffle(rng, anchors);
  let added = 0;
  for (const kitId of picks) {
    if (added >= 3) break;
    const spots = shuffledAnchors.slice(added * 8, added * 8 + 14);
    if (spots.length && b.placePropNearSafe(kitId, spots, allow, 1)) {
      added++;
    }
  }
}

/** 한 장을 짠다. 칸이 모자라면 Error(호출자가 ToolError 로 바꾼다). */
export function composeSteampunkCity(spec: SteampunkSpec, pal: SteampunkPalette): SteampunkResult {
  const min = STEAMPUNK_MIN_SIZE[spec.style];
  if (!min) throw new Error(`알 수 없는 style ${spec.style}`);
  if (spec.width < min.w || spec.height < min.h) throw new Error(`맵이 작다(${spec.width}×${spec.height}) — ${spec.style} 는 ${min.w}×${min.h} 이상이어야 한다`);
  const seed = (spec.seed ?? 0) >>> 0;
  const rng = mulberry(seed * 7919 + spec.style.length * 131);
  const indoor = (STEAMPUNK_ROOM_STYLES as readonly string[]).includes(spec.style);
  const hasV2Outdoor = Boolean(
    !indoor
    && pal.kit("sp-v2-house-01")
    && pal.autotiles?.["sp-v2-at-cobble-on-turf"]
    && pal.base4x4?.["sp-v2-ter-soot-turf"],
  );
  if (hasV2Outdoor) {
    return composeSteampunkV2Outdoor(spec, pal, seed, rng);
  }
  const b = new Board(spec.width, spec.height, pal, pal.tile(indoor ? "ceiling" : "cobble"), indoor ? "ceil" : "road");
  b.openAir = !indoor;
  const want = spec.buildings ?? [];
  let start: SteampunkCell;
  if (spec.style === "street") start = composeStreet(b, rng, want);
  else if (spec.style === "industrial") start = composeIndustrial(b, rng, want);
  else if (spec.style === "dock") start = composeDock(b, rng, want);
  else start = composeRoom(b, rng, spec.style as SteampunkRoomStyle);
  if (!indoor) { closeRowBack(b); b.variety(seed); }
  const exits: SteampunkCell[] = [];
  if (indoor) { for (let x = 0; x < b.W; x++) if (b.walk(x, b.H - 1)) exits.push({ x, y: b.H - 1 }); }
  else exits.push(start);
  return { lower: b.lower, upper: b.upper, buildings: b.buildings, start, exits, props: b.props, zones: b.zones, notes: b.notes, placements: b.tracker.placements };
}

/** 번들 정의(TilesetDef 모양)에서 사전을 만든다: 한 칸 바닥은 그룹 `sp:sp-<조각>`, v2 4×4 바닥·47-블롭 오토타일·키트(출입구 dy 포함)·통행을 함께 뽑는다. */
export function steampunkPaletteFromTileset(def: {
  readonly tileGroups?: readonly { readonly id: string; readonly tileIds: readonly number[] }[];
  readonly autotileGroups?: readonly {
    readonly id: string;
    readonly variantMap: Readonly<Record<string, number>>;
    readonly interiorVariants?: readonly (readonly number[])[];
  }[];
  readonly structureKits?: readonly unknown[];
  readonly passability?: readonly { readonly up?: boolean }[];
}): SteampunkPalette {
  const groups = new Map((def.tileGroups ?? []).map((g) => [g.id, g.tileIds] as const));
  const base4x4: Record<string, readonly number[]> = {};
  for (const g of def.tileGroups ?? []) {
    if (g.id.startsWith("sp:sp-v2-ter-") && g.tileIds.length === 16) {
      base4x4[g.id.slice(3)] = g.tileIds;
    }
  }
  const autotiles: Record<string, SteampunkAutotilePalette> = {};
  for (const ag of def.autotileGroups ?? []) {
    if (ag.id.startsWith("sp-v2-at-")) {
      const b16 = ag.interiorVariants?.[0];
      autotiles[ag.id] = {
        variantMap: ag.variantMap,
        ...(b16 && b16.length === 16 ? { bodies16: b16 } : {}),
      };
    }
  }
  const kits = new Map<string, SteampunkKit>();
  for (const raw of def.structureKits ?? []) {
    const k = raw as {
      id: string;
      name?: string;
      width: number;
      height: number;
      rows: SteampunkKit["rows"];
      parts?: { kind: string; dx: number; dy?: number; w: number }[];
    };
    if (!k?.id || !Array.isArray(k.rows)) continue;
    const part = k.parts?.find((p) => p.kind === "entrance");
    kits.set(k.id, {
      id: k.id,
      ...(k.name ? { name: k.name } : {}),
      width: k.width,
      height: k.height,
      rows: k.rows,
      door: part ? { dx: part.dx, ...(typeof part.dy === "number" ? { dy: part.dy } : {}), w: part.w } : undefined,
    });
  }
  const rawKits = (def.structureKits ?? []) as readonly StructureKitDef[];
  const kitsLike = { structureKits: rawKits };
  const pass = def.passability ?? [];
  return {
    tile: (piece) => {
      const clean = piece.replace(/^sp-/, "");
      const legacy = groups.get(`sp:sp-${clean}`)?.[0];
      if (legacy !== undefined) return legacy;
      if (clean === "cobble") return base4x4["sp-v2-ter-soot-cobble"]?.[0] ?? -1;
      if (clean === "grass") return base4x4["sp-v2-ter-soot-turf"]?.[0] ?? -1;
      if (clean === "cinder") return base4x4["sp-v2-ter-coal-cinder"]?.[0] ?? -1;
      if (clean === "water") return base4x4["sp-v2-ter-canal-water"]?.[0] ?? -1;
      return -1;
    },
    kit: (id) => kits.get(resolveLatestKitId(kitsLike, id)) ?? kits.get(id),
    pass: (t) => t >= 0 && !!pass[t]?.up,
    base4x4,
    autotiles,
    discover: (filter) => discoverComposerKits(kitsLike, filter).map((k) => k.id),
  };
}
