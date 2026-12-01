// project/sengokuEdoComposer.ts
// 전국·에도 일본(sengoku_edo) 야외 구성기 — 용도(style)·씨앗·맵 크기만 주면 매번 다른 한 장을 짠다.
//
// 순서는 campusComposer·jpCityStreetComposer 와 같다: 계획(띠·구획) → 건물(키트, 문 남향, 접근칸 예약) → 길(문마다 접근칸에서 길망까지) → 소품(용도·여백) → 바닥 가장자리·변주.
// 조화 규칙(jp_city 적대 검수 교훈, ~/claude-viz/harmony-qa.html):
//   - 바닥은 구역마다 한 재질(풀밭 위에 흙길·돌길만 다른 재질). 띠 전체를 한 칸으로 덮지 않는다 — 덩이 잡음으로 변주.
//   - 건물·소품은 발자국 + 여백을 예약하고 겹치지 않는다. 문 칸은 막힘, 바로 아래 접근칸과 그 아래 한 칸은 비운다.
//   - 소품은 물·길·다리·문 접근칸 위에 절대 두지 않는다(길가 풀밭·마당·정원·자갈·이끼 위에만 배치). 빈 땅은 쓰임(숲 덩이·밭·정원)을 준다.
// 순수 함수다(프로젝트를 모른다). 칸 번호는 호출자가 준 사전(palette)에서 얻는다 — 도구(sengokuEdoTools.ts)는 번들 정의에서, QA 스크립트는 구운 JSON 에서.

export type SengokuStyle = "castle_town" | "inn_street" | "samurai" | "castle" | "temple" | "village";
export const SENGOKU_STYLES: readonly SengokuStyle[] = ["castle_town", "inn_street", "samurai", "castle", "temple", "village"];

export interface SengokuKit {
  readonly id: string;
  readonly width: number;
  readonly height: number;
  readonly rows: readonly { readonly tiles: readonly number[]; readonly upperTiles?: readonly number[] }[];
  readonly door?: { readonly dx: number; readonly w: number };
}
export interface SengokuPalette {
  /** 한 칸 바닥 조각 이름(grass·road·water-n …) → 칸 번호. 없으면 -1. */
  tile(piece: string): number;
  kit(id: string): SengokuKit | undefined;
}
export interface SengokuCell { readonly x: number; readonly y: number }
export interface SengokuBuilding { readonly name: string; readonly kit: string; readonly rect: { x: number; y: number; w: number; h: number }; readonly doors: SengokuCell[]; readonly access: SengokuCell[] }
export interface SengokuSpec { readonly width: number; readonly height: number; readonly style: SengokuStyle; readonly seed?: number }
export interface SengokuResult {
  readonly lower: number[];
  readonly upper: number[];
  readonly buildings: SengokuBuilding[];
  readonly start: SengokuCell;
  readonly props: { kit: string; x: number; y: number }[];
  readonly notes: string[];
}

export const SENGOKU_MIN_SIZE: Readonly<Record<SengokuStyle, { w: number; h: number }>> = {
  castle_town: { w: 48, h: 48 }, inn_street: { w: 48, h: 40 }, samurai: { w: 48, h: 36 }, castle: { w: 40, h: 36 }, temple: { w: 50, h: 36 }, village: { w: 48, h: 40 },
};
export const SENGOKU_DEFAULT_SIZE: Readonly<Record<SengokuStyle, { w: number; h: number }>> = {
  castle_town: { w: 56, h: 48 }, inn_street: { w: 56, h: 40 }, samurai: { w: 52, h: 36 }, castle: { w: 44, h: 38 }, temple: { w: 54, h: 38 }, village: { w: 54, h: 42 },
};
export const SENGOKU_STYLE_KO: Readonly<Record<SengokuStyle, string>> = {
  castle_town: "성하마을(성 + 해자 + 마치야 거리)", inn_street: "여관 거리(가도 역참 마을)", samurai: "무가 저택 거리(담·문·정원·다실)",
  castle: "성(천수각·성벽·망루·해자)", temple: "신사·절 경내", village: "농촌 마을(논·초가·강·다리)",
};

const NAME: Readonly<Record<string, string>> = {
  "se-machiya-a": "마치야", "se-machiya-b": "마치야", "se-machiya-c": "마치야", "se-shop-rice": "쌀가게", "se-shop-sake": "술도가", "se-shop-cloth": "포목점",
  "se-chaya": "찻집", "se-chaya-thatch": "초가 찻집", "se-ryokan": "여관", "se-onsen": "온천", "se-smithy": "대장간", "se-dojo": "도장", "se-samurai-house": "무가 저택",
  "se-castle-keep": "천수각", "se-shrine": "신사 본전", "se-temple-hall": "절 본당", "se-minka": "농가", "se-minka-small": "작은 농가", "se-kura": "곳간", "se-chashitsu": "다실",
  "se-f18-bld-tenshu-keep": "천수각", "se-f18-bld-otemon-gatehouse": "오테몬 문루", "se-f18-bld-kabuki-za": "가부키자",
  "se-f18-bld-sento-bathhouse": "센토 목욕탕", "se-f18-bld-katana-forge": "도검 대장간", "se-f18-bld-kura-storehouse": "토장 곳간",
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
  const out = [...xs];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [out[i], out[j]] = [out[j]!, out[i]!];
  }
  return out;
}

/** 칸 쓰임. 바닥 재질과 놓기 규칙을 같이 정한다. */
type Use = "grass" | "road" | "stone" | "gravel" | "moss" | "yard" | "water" | "paddy" | "field" | "bridge" | "bld" | "prop" | "wall";
const DIRT: readonly Use[] = ["road", "yard"];
const WALKWAY: readonly Use[] = ["road", "stone", "yard", "bridge"];
const FORBIDDEN_PROP_USES: readonly Use[] = ["water", "road", "bridge", "bld", "prop", "wall", "paddy"];
interface Rect { x: number; y: number; w: number; h: number }

const k = (id: string): string => (id.startsWith("se-") ? id : `se-${id}`);

class Board {
  readonly lower: number[];
  readonly upper: number[];
  readonly use: Use[];
  readonly reserved: boolean[];
  readonly buildings: SengokuBuilding[] = [];
  readonly props: { kit: string; x: number; y: number }[] = [];
  readonly notes: string[] = [];
  constructor(readonly W: number, readonly H: number, readonly pal: SengokuPalette, readonly rng: () => number) {
    const g = this.t("grass");
    this.lower = new Array(W * H).fill(g);
    this.upper = new Array(W * H).fill(-1);
    this.use = new Array(W * H).fill("grass");
    this.reserved = new Array(W * H).fill(false);
  }
  in(x: number, y: number): boolean { return x >= 0 && y >= 0 && x < this.W && y < this.H; }
  u(x: number, y: number): Use | null { return this.in(x, y) ? this.use[y * this.W + x]! : null; }
  t(piece: string): number {
    const id = this.pal.tile(piece);
    if (id < 0) throw new Error(`전국·에도 칩셋에 바닥 조각 ${piece} 이 없다`);
    return id;
  }
  /** 바닥 칠하기. 건물·소품·담·다리 칸은 건드리지 않는다. */
  fill(piece: string, r: Rect, use: Use): void {
    const id = this.t(piece);
    for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) {
      if (!this.in(x, y)) continue;
      const i = y * this.W + x;
      if (this.use[i] === "bld" || this.use[i] === "prop" || this.use[i] === "wall" || this.use[i] === "bridge") continue;
      this.lower[i] = id; this.use[i] = use;
    }
  }
  /** 정원 디딤돌(투명 위층 조각 814): 아래층 풀·이끼는 그대로 두고 위층에 얹어 투명 구멍이 나지 않게 한다. */
  stepping(r: Rect): void {
    const st = this.pal.tile("stepping-stones");
    if (st < 0) { this.fill("cobble", r, "stone"); return; }
    for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) {
      if (!this.in(x, y)) continue;
      const i = y * this.W + x;
      if (this.use[i] === "bld" || this.use[i] === "prop" || this.use[i] === "wall" || this.use[i] === "bridge") continue;
      if (this.upper[i] < 0) this.upper[i] = st;
      this.use[i] = "stone";
    }
  }
  free(r: Rect, margin: number, allow: readonly Use[] = ["grass"]): boolean {
    for (let y = r.y - margin; y < r.y + r.h + margin; y++) for (let x = r.x - margin; x < r.x + r.w + margin; x++) {
      const inside = x >= r.x && y >= r.y && x < r.x + r.w && y < r.y + r.h;
      if (!this.in(x, y)) { if (inside) return false; continue; }
      const i = y * this.W + x;
      if (inside) { if (!allow.includes(this.use[i]!) || this.reserved[i]) return false; }
      else if (this.use[i] === "bld" || this.use[i] === "prop" || this.use[i] === "wall" || this.reserved[i]) return false;
    }
    return true;
  }
  reserve(r: Rect): void {
    for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) if (this.in(x, y)) this.reserved[y * this.W + x] = true;
  }
  size(id: string): { w: number; h: number } {
    const kit = this.pal.kit(k(id));
    if (!kit) throw new Error(`전국·에도 칩셋에 키트 ${k(id)} 가 없다`);
    return { w: kit.width, h: kit.height };
  }
  has(id: string): boolean { return !!this.pal.kit(k(id)); }
  stamp(id: string, x: number, y: number, use: Use): SengokuKit {
    const kit = this.pal.kit(k(id));
    if (!kit) throw new Error(`전국·에도 칩셋에 키트 ${k(id)} 가 없다`);
    kit.rows.forEach((row, r) => {
      for (let c = 0; c < kit.width; c++) {
        const X = x + c, Y = y + r;
        if (!this.in(X, Y)) continue;
        const i = Y * this.W + X, lo = row.tiles[c] ?? -1, up = row.upperTiles?.[c] ?? -1;
        if (lo < 0 && up < 0) continue;
        if (lo >= 0) this.lower[i] = lo;
        if (up >= 0) this.upper[i] = up;
        this.use[i] = use;
      }
    });
    return kit;
  }
  /** 소품 하나: 발자국(+여백)이 허용 바닥이고 비었을 때만. 물·길·다리·문 접근칸 위에는 절대 놓지 않는다. */
  prop(id: string, x: number, y: number, margin = 1, allow: readonly Use[] = ["grass"]): boolean {
    if (!this.has(id)) return false;
    const safeAllow = allow.filter((u) => !FORBIDDEN_PROP_USES.includes(u));
    if (!safeAllow.length) return false;
    const s = this.size(id);
    if (!this.free({ x, y, w: s.w, h: s.h }, margin, safeAllow)) return false;
    this.stamp(id, x, y, "prop"); this.props.push({ kit: k(id), x, y });
    this.reserve({ x, y, w: s.w, h: s.h });
    return true;
  }
  /** 다리처럼 물 위에 얹는 키트(쓰임 bridge — 밑 물 칸은 그대로). */
  overlay(id: string, x: number, y: number, use: Use): boolean {
    if (!this.has(id)) return false;
    const kit = this.stamp(id, x, y, use); this.props.push({ kit: k(id), x, y });
    this.reserve({ x, y, w: kit.width, h: kit.height });
    return true;
  }
  /** 건물: 발자국 전체를 예약하고, 문 바로 아래 접근칸과 그 아래 한 칸을 비운다. */
  building(id: string, x: number, y: number): SengokuBuilding {
    const kit = this.stamp(id, x, y, "bld");
    this.reserve({ x, y, w: kit.width, h: kit.height });
    for (let yy = y; yy < y + kit.height; yy++) for (let xx = x; xx < x + kit.width; xx++) if (this.in(xx, yy)) { const i = yy * this.W + xx; if (this.use[i] === "grass" || this.use[i] === "yard") this.use[i] = "bld"; }
    const d = kit.door;
    const doors = d ? Array.from({ length: d.w }, (_, i) => ({ x: x + d.dx + i, y: y + kit.height - 1 })) : [];
    const access = doors.map((c) => ({ x: c.x, y: c.y + 1 }));
    for (const a of access) this.reserve({ x: a.x, y: a.y, w: 1, h: 2 });
    const b = { name: NAME[k(id)] ?? k(id), kit: k(id), rect: { x, y, w: kit.width, h: kit.height }, doors, access };
    if (doors.length) this.buildings.push(b);
    return b;
  }
  /** 접근칸에서 걷는 길망(road·stone·yard·bridge)까지 아래로 → 옆으로 곧은 길. 놓은 통로는 예약해 소품이 막지 못하게 한다. */
  connect(b: SengokuBuilding, piece: string, use: Use): void {
    if (!b.access.length) return;
    const isNet = (x: number, y: number) => { const u = this.u(x, y); return u !== null && WALKWAY.includes(u); };
    const a0 = b.access[0]!, w = b.access.length;
    if (b.access.every((a) => isNet(a.x, a.y))) return;
    let y = a0.y;
    for (let guard = 0; guard < this.H; guard++) {
      this.fill(piece, { x: a0.x, y, w, h: 1 }, use);
      this.reserve({ x: a0.x, y, w, h: 1 });
      if (b.access.some((a) => isNet(a.x, y + 1))) return;
      for (let dist = 1; dist <= 24; dist++) {
        for (const dir of [-1, 1]) {
          const x = dir < 0 ? a0.x - dist : a0.x + w - 1 + dist;
          if (!isNet(x, y)) continue;
          const x0 = Math.min(x, a0.x), x1 = Math.max(x, a0.x + w - 1);
          let blocked = false;
          for (let i = x0; i <= x1; i++) { const u = this.u(i, y); if (u === "bld" || u === "prop" || u === "wall" || u === "water" || u === "paddy") blocked = true; }
          if (!blocked) { this.fill(piece, { x: x0, y, w: x1 - x0 + 1, h: 1 }, use); this.reserve({ x: x0, y, w: x1 - x0 + 1, h: 1 }); return; }
        }
      }
      const belowBlocked = b.access.some((a) => {
        const below = this.u(a.x, y + 1);
        return below === null || below === "bld" || below === "prop" || below === "wall" || below === "water" || below === "paddy";
      });
      if (belowBlocked) { this.notes.push(`${b.name} 문 길을 잇지 못했다`); return; }
      y++;
    }
  }
  /** 물 사각형(해자·강·연못). 가장자리는 마감 단계(finish)가 축대로 바꾼다. */
  water(r: Rect): void { this.fill("water", r, "water"); }
  /** 논 한 배미: 둘레는 논두렁 칸, 안쪽은 물논. */
  paddy(r: Rect, inner: string): boolean {
    if (!this.free(r, 0, ["grass"])) return false;
    if (inner !== "paddy") { this.fill(inner, r, "paddy"); return true; }
    for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) {
      const n = y === r.y, s = y === r.y + r.h - 1, w = x === r.x, e = x === r.x + r.w - 1;
      const nm = n && w ? "paddy-nw" : n && e ? "paddy-ne" : s && w ? "paddy-sw" : s && e ? "paddy-se" : n ? "paddy-n" : s ? "paddy-s" : w ? "paddy-w" : e ? "paddy-e" : inner;
      this.fill(this.pal.tile(nm) >= 0 ? nm : inner, { x, y, w: 1, h: 1 }, "paddy");
    }
    return true;
  }
  /** 나무 덩이: 빈 풀밭 6×6 에 나무 하나 + 덤불·바위. */
  groves(max: number, trees: readonly string[], bushes: readonly string[]): number {
    let n = 0;
    for (let tries = 0; tries < 500 && n < max; tries++) {
      const x = 1 + Math.floor(this.rng() * (this.W - 7)), y = 1 + Math.floor(this.rng() * (this.H - 7));
      if (!this.free({ x, y, w: 6, h: 6 }, 0)) continue;
      if (!this.prop(pick(this.rng, trees), x + 1 + Math.floor(this.rng() * 2), y + 1, 0)) continue;
      n++;
      if (this.rng() < 0.7) this.prop(pick(this.rng, bushes), x + 4, y + 4, 0);
      if (this.rng() < 0.4) this.prop(pick(this.rng, bushes), x, y + 4, 0);
    }
    return n;
  }
  /** 마감: 풀밭↔흙길 가장자리, 물가 축대, 바닥 변주. */
  finish(seed: number): void {
    const { W, H } = this;
    const dirt = (x: number, y: number) => { const u = this.u(x, y); return u !== null && DIRT.includes(u); };
    const wT = this.t("water");
    const wet = (x: number, y: number) => { const u = this.u(x, y); return u === null || u === "water" || u === "bridge" || this.lower[y * W + x] === wT; };
    const grass = this.t("grass");
    const gB = this.pal.tile("grass-b"), gF = this.pal.tile("grass-flower");
    const rB = this.pal.tile("road-b"), rC = this.pal.tile("road-c"), road = this.t("road");
    const cob = this.pal.tile("cobble"), cobM = this.pal.tile("cobble-moss");
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = y * W + x, u = this.use[i];
      if (u === "water" && this.lower[i] === this.t("water")) {
        const n = !wet(x, y - 1), s = !wet(x, y + 1), w = !wet(x - 1, y), e = !wet(x + 1, y);
        const nm = n && w ? "water-nw" : n && e ? "water-ne" : s && w ? "water-sw" : s && e ? "water-se" : n ? "water-n" : s ? "water-s" : w ? "water-w" : e ? "water-e" : null;
        if (nm && this.pal.tile(nm) >= 0) this.lower[i] = this.pal.tile(nm);
      } else if (u === "grass" && this.lower[i] === grass) {
        const n = dirt(x, y - 1), s = dirt(x, y + 1), w = dirt(x - 1, y), e = dirt(x + 1, y);
        const nm = n && w ? "grass-edge-nw" : n && e ? "grass-edge-ne" : s && w ? "grass-edge-sw" : s && e ? "grass-edge-se" : n ? "grass-edge-n" : s ? "grass-edge-s" : w ? "grass-edge-w" : e ? "grass-edge-e" : null;
        if (nm && this.pal.tile(nm) >= 0) { this.lower[i] = this.pal.tile(nm); continue; }
        const v = vnoise(x + 900, y + 900, 7, seed) * 0.8 + vnoise(x + 900, y + 900, 3, seed + 5) * 0.2;
        const f = vnoise(x + 300, y + 300, 6, seed + 11);
        if (gB >= 0 && (v > 0.7 || (v > 0.58 && hash2(x, y, seed + 31) < (v - 0.58) / 0.12))) this.lower[i] = gB;
        else if (gF >= 0 && f < 0.15 && hash2(x, y, seed + 3) < 0.4) this.lower[i] = gF;
      } else if (u === "road" && this.lower[i] === road) {
        const v = vnoise(x + 50, y + 50, 5, seed + 17);
        if (rB >= 0 && v > 0.6) this.lower[i] = rB;
        else if (rC >= 0 && v < 0.2 && hash2(x, y, seed + 9) < 0.5) this.lower[i] = rC;
      } else if (u === "stone" && this.lower[i] === cob && cobM >= 0) {
        if (vnoise(x + 70, y + 70, 4, seed + 23) > 0.7) this.lower[i] = cobM;
      }
    }
  }
}

// ───────────────────────── 공통 조각 ─────────────────────────
/** 남향 집 줄: 밑변 baseY(문 줄), 접근칸 baseY+1 은 길. priority 랜드마크를 먼저 배치하고 나머지는 kinds 로 채운다. 집 사이 1칸 골목에는 길등·덤불. */
function houseRow(
  b: Board,
  x0: number,
  x1: number,
  baseY: number,
  kinds: readonly string[],
  skip: readonly [number, number][] = [],
  maxH = 6,
  priority: readonly string[] = [],
): SengokuBuilding[] {
  const out: SengokuBuilding[] = [];
  let x = x0;
  const blocked = (a: number, w: number) => skip.some(([s0, s1]) => a <= s1 && a + w - 1 >= s0);
  const prio = priority.filter((id) => b.has(id) && b.size(id).h <= maxH);
  const canFit = (id: string, atX: number) => {
    const s = b.size(id);
    return atX + s.w - 1 <= x1 && !blocked(atX, s.w) && b.free({ x: atX, y: baseY - s.h + 1, w: s.w, h: s.h }, 0, ["grass", "yard"]);
  };
  let guard = 0;
  while (x < x1 && guard++ < 80) {
    let chosen: string | null = null;
    const pi = prio.findIndex((id) => canFit(id, x));
    if (pi >= 0) {
      chosen = prio.splice(pi, 1)[0]!;
    } else {
      const choices = kinds.filter((id) => b.has(id) && b.size(id).h <= maxH && canFit(id, x));
      if (choices.length) chosen = pick(b.rng, choices);
    }
    if (!chosen) { x++; continue; }
    const s = b.size(chosen);
    out.push(b.building(chosen, x, baseY - s.h + 1));
    x += s.w;
    // 집 사이 1칸 틈: 길가 풀밭 위에 길등(1×2) 또는 관목·물통(길 칸은 침범하지 않는다)
    if (x <= x1 && !blocked(x, 1)) {
      if (b.rng() < 0.5) b.prop("street-lantern", x, baseY - 1, 0, ["grass", "yard"]);
      else b.prop(pick(b.rng, ["azalea", "hedge", "rock-small", "bucket-stack"]), x, baseY, 0, ["grass", "yard"]);
    }
    x += 1;
  }
  return out;
}

/** 길가 풀밭·마당(grass/yard) 가장자리에 길등을 일정 간격으로 세운다(길·문 접근칸 제외). */
function lanternsOnGrass(b: Board, x0: number, x1: number, y: number, every: number): void {
  for (let x = x0; x <= x1; x += every) {
    for (const dx of [0, 1, -1, 2]) if (b.prop("street-lantern", x + dx, y, 0, ["grass", "yard"])) break;
  }
}

/** 성 덩이: Carbon 천수각(se-f18-bld-tenshu-keep) + 앞마당 + 성벽·망루·성문 + 해자(서·동·남) + 다리. 돌려주는 값: 다리 아래 첫 줄 y, 다리 칸 x. */
function castleBlock(b: Board, cx: number, y0: number): { below: number; bridgeX: number; x0: number; x1: number } {
  const keepId = b.has("se-f18-bld-tenshu-keep") ? "se-f18-bld-tenshu-keep" : "castle-keep";
  const ks = b.size(keepId), gs = b.size("castle-gate");
  const kx = cx - Math.floor((ks.w - 1) / 2);                  // 출입구(2칸 또는 1칸)를 cx, cx+1 에 정렬
  const ky = y0 + ks.h - 1;                                    // 천수각 밑변
  const wb = ky + (ks.h <= 8 ? 9 : 7);                         // 성벽 밑변(천수각 앞마당 확보)
  const x0 = cx - 12, x1 = cx + 13;                            // 성벽 서·동 끝 칸
  // 해자(서·동 3칸, 남 5칸) — 북쪽 끝(0줄)까지 이어 북쪽 우회를 막는다.
  b.water({ x: x0 - 3, y: 0, w: 3, h: wb + 6 });
  b.water({ x: x1 + 1, y: 0, w: 3, h: wb + 6 });
  b.water({ x: x0 - 3, y: wb + 1, w: x1 - x0 + 7, h: 5 });
  // 성 안: 천수각 + 돌길(천수각 문 → 성문)
  const keep = b.building(keepId, kx, y0);
  const gx = cx - 2;                                           // 성문 통로 = gx+2, gx+3 = cx, cx+1
  b.fill("cobble", { x: cx, y: ky + 1, w: 2, h: wb - ky - 4 }, "stone");
  b.fill("cobble", { x: cx - 3, y: ky + 1, w: 8, h: 2 }, "stone");
  // 성벽 남쪽 줄(망루 · 담 · 성문 · 담 · 망루)
  const ts = b.has("castle-turret") ? b.size("castle-turret") : null;
  if (ts) { b.building("castle-turret", x0, wb - ts.h + 1); b.building("castle-turret", x1 - ts.w + 1, wb - ts.h + 1); }
  const tw = ts ? ts.w : 0;
  for (let x = x0 + tw; x <= x1 - tw; x++) { if (x >= gx && x < gx + gs.w) continue; b.stamp("castle-wall", x, wb - 2, "wall"); b.reserve({ x, y: wb - 2, w: 1, h: 3 }); }
  b.stamp("castle-gate", gx, wb - gs.h + 1, "wall");
  b.reserve({ x: gx, y: wb - gs.h + 1, w: gs.w, h: gs.h });
  for (let y = wb - gs.h + 1; y <= wb; y++) for (const x of [cx, cx + 1]) { const i = y * b.W + x; b.use[i] = "stone"; b.lower[i] = b.t("cobble"); }
  // 서·동 성벽(세로)
  const sideTop = 0, sideBot = wb - (ts ? ts.h : 3);
  for (let y = sideTop; y <= sideBot; y++) for (const x of [x0, x1]) { b.stamp("castle-wall-v", x, y, "wall"); b.reserve({ x, y, w: 1, h: 1 }); }
  // 해자 다리(성문 통로 아래)
  const bridge = b.has("bridge-plain") ? "bridge-plain" : "bridge-arch";
  b.overlay(bridge, cx - 1, wb + 1, "bridge");
  b.connect(keep, "cobble", "stone");
  // 성 안 소나무·유키미 석등(천수각 양옆 마당 풀밭)
  for (const [tx, ty] of [[x0 + 2, y0 + 1], [x0 + 2, y0 + 5], [x1 - 4, y0 + 1], [x1 - 4, y0 + 5]] as const) b.prop("tree-pine", tx, ty, 0, ["grass"]);
  if (!b.prop("se-f18-prop-yukimi-lantern", cx - 6, ky + 2, 0, ["grass"])) b.prop("lantern-stone", cx - 5, ky + 2, 0, ["grass"]);
  if (!b.prop("se-f18-prop-yukimi-lantern", cx + 5, ky + 2, 0, ["grass"])) b.prop("lantern-stone", cx + 5, ky + 2, 0, ["grass"]);
  return { below: wb + 6, bridgeX: cx, x0: x0 - 3, x1: x1 + 3 };
}

// ───────────────────────── 성하마을 ─────────────────────────
function composeCastleTown(b: Board): SengokuCell {
  const { W, H, rng } = b;
  const cx = Math.floor(W / 2) - 1 + Math.floor(rng() * 3) - 1;
  const c = castleBlock(b, cx, 1);
  const roadA = c.below;                                       // 성 앞 큰길(3줄)
  b.fill("road", { x: 0, y: roadA, w: W, h: 3 }, "road");
  const msx0 = cx - 1, msx1 = cx + 2;                          // 남북 대로(4칸)
  b.fill("road", { x: msx0, y: roadA, w: 4, h: H - roadA }, "road");
  const shops = ["machiya-a", "machiya-b", "machiya-c", "shop-rice", "shop-sake", "shop-cloth", "chaya", "smithy"];
  const rows: { base: number; road: number }[] = [];
  let y = roadA + 4;                                           // 큰길 아래 풀밭 1줄 + 최대 6칸 건물 줄
  while (y + 5 + 3 <= H) { const base = y + 5; rows.push({ base, road: base + 1 }); y = base + 5; }
  if (!rows.length) b.notes.push("집 줄을 놓을 높이가 없다");
  const skip: [number, number][] = [[msx0 - 1, msx1 + 1]];
  const flip = rng() < 0.5;
  const rowPrios: readonly [readonly string[], readonly string[]][] = [
    flip
      ? [["se-f18-bld-sento-bathhouse", "shop-sake"], ["se-f18-bld-kabuki-za", "ryokan"]]
      : [["se-f18-bld-kabuki-za", "shop-cloth"], ["se-f18-bld-sento-bathhouse", "ryokan"]],
    flip
      ? [["se-f18-bld-kura-storehouse", "shop-rice"], ["se-f18-bld-katana-forge", "chaya"]]
      : [["se-f18-bld-katana-forge", "shop-rice"], ["se-f18-bld-kura-storehouse", "shop-sake"]],
  ];
  rows.forEach((r, ri) => {
    b.fill("road", { x: 0, y: r.road, w: W, h: Math.min(3, H - r.road) }, "road");
    const [pLeft, pRight] = rowPrios[ri] ?? [[], []];
    houseRow(b, 1, msx0 - 2, r.base, shops, skip, 6, pLeft);
    houseRow(b, msx1 + 2, W - 2, r.base, shops, skip, 6, pRight);
  });
  // 성 앞 큰길 북쪽 광장(해자 바깥 양옆 마당 — 길·물을 침범하지 않는다): 당고 찻집 노점·화재 망루·마쓰리 야구라 북·다이묘 가마
  const westPlazaX = Math.max(1, c.x0 - 5);
  b.fill("road-b", { x: westPlazaX, y: roadA - 3, w: 4, h: 3 }, "yard");
  b.prop("se-f18-prop-dango-chaya-stall", westPlazaX, roadA - 3, 0, ["yard", "grass"]);
  b.prop("se-f18-str-hinomi-watchtower", westPlazaX, roadA - 9, 0, ["grass", "yard"]);

  const eastPlazaX = c.x1 + 2;
  if (eastPlazaX + 4 <= W - 1) {
    b.fill("road-b", { x: eastPlazaX, y: roadA - 3, w: 3, h: 3 }, "yard");
    b.prop("se-f18-prop-matsuri-yagura-drum", eastPlazaX, roadA - 3, 0, ["yard", "grass"]);
    b.prop("se-f18-prop-daimyo-kago", eastPlazaX, roadA - 6, 0, ["grass", "yard"]);
  }
  // 남쪽 거리 끝자락 마당·풀밭(길 아래 3줄 여유): 술통 더미·쌀가마 파렛트·대나무 쓰쿠바이·노점·방문판
  const lastRoadEnd = rows.length ? rows[rows.length - 1]!.road + 3 : roadA + 3;
  if (lastRoadEnd + 3 <= H) {
    b.fill("road-b", { x: 2, y: lastRoadEnd, w: 7, h: 3 }, "yard");
    b.prop("se-f18-prop-sake-komodaru-stack", 2, lastRoadEnd, 0, ["yard", "grass"]);
    b.prop("se-f18-prop-rice-tawara-pallet", 6, lastRoadEnd, 0, ["yard", "grass"]);
    b.prop("notice-board", msx0 - 3, lastRoadEnd, 0, ["grass", "yard"]);
    b.prop("se-f18-prop-tsukubai-bamboo", msx1 + 3, lastRoadEnd, 0, ["grass", "yard"]);
    for (const [id, dx] of [["stall-food", 7], ["stall-veg", 11], ["stall-fish", 15]] as const) {
      b.prop(id, msx1 + dx, lastRoadEnd, 0, ["grass", "yard"]);
    }
    lanternsOnGrass(b, 12, msx0 - 5, lastRoadEnd, 6);
  }
  // 해자 바깥 북쪽 숲 띠: 버드나무·벚나무·단풍·대숲
  for (const tx of [Math.max(1, c.x0 - 9), c.x1 + 6]) {
    if (tx >= 1 && tx + 3 <= W - 1) {
      for (let ty = 1; ty + 3 <= roadA - 7; ty += 5) b.prop(pick(rng, ["tree-willow", "tree-cherry", "tree-pine"]), tx, ty, 0, ["grass"]);
    }
  }
  b.groves(Math.floor(W * H / 420), ["tree-pine", "tree-cherry", "tree-maple", "bamboo"], ["azalea", "rock-small"]);
  return { x: cx, y: H - 1 };
}

// ───────────────────────── 여관 거리(역참) ─────────────────────────
function composeInnStreet(b: Board): SengokuCell {
  const { W, H, rng } = b;
  const base = 9;                                              // 북쪽 집 줄 밑변
  const road = base + 1;                                       // 가도(4줄, y=10..13)
  b.fill("road", { x: 0, y: road, w: W, h: 4 }, "road");
  const laneX = Math.floor(W * (0.45 + rng() * 0.14));         // 남쪽 샛길(2칸)
  const prio = shuffle(rng, [
    "ryokan",
    "se-f18-bld-sento-bathhouse",
    "se-f18-bld-kabuki-za",
    "se-f18-bld-katana-forge",
    "se-f18-bld-kura-storehouse",
  ]);
  const kinds = ["chaya", "chaya-thatch", "machiya-a", "machiya-c", "shop-sake", "shop-rice", "ryokan"];
  houseRow(b, 1, W - 2, base, kinds, [], 6, prio);
  // 집 뒤(북쪽) 띠: 대숲·작은 소나무
  for (let x = 1; x < W - 3; x += 5 + Math.floor(rng() * 3)) b.prop(pick(rng, ["bamboo", "tree-pine-small", "bamboo"]), x, 0, 0, ["grass"]);

  // 강(5줄) + 아치 다리 + 남북 샛길(먼저 놓아 소품과 겹치지 않게 한다)
  const ry = road + 4 + 7;                                     // y=21 (가도 남쪽 휴게 띠 7줄 확보)
  if (ry + 5 < H - 4) {
    b.water({ x: 0, y: ry, w: W, h: 5 });
    b.fill("road", { x: laneX, y: road + 4, w: 2, h: ry - road - 4 }, "road");
    b.overlay("bridge-arch", laneX - 1, ry, "bridge");
    b.fill("road", { x: laneX, y: ry + 5, w: 2, h: H - ry - 5 }, "road");

    // 가도 남쪽 역참 휴게터·장터(길 밖 마당·풀밭 위에만 배치): 당고 찻집·다이묘 가마·술통·쌀가마·화재 망루·방문판·지장보살
    const restY = road + 4;                                    // y=14
    b.fill("road-b", { x: 2, y: restY, w: 10, h: 3 }, "yard");
    b.prop("se-f18-prop-dango-chaya-stall", 2, restY, 0, ["yard", "grass"]);
    b.prop("se-f18-prop-daimyo-kago", 7, restY, 0, ["yard", "grass"]);
    b.prop("se-f18-prop-sake-komodaru-stack", 13, restY, 0, ["grass", "yard"]);
    b.prop("se-f18-str-hinomi-watchtower", laneX - 4, restY, 0, ["grass", "yard"]);
    b.prop("notice-board", laneX + 3, restY, 0, ["grass", "yard"]);
    b.prop("jizo", laneX + 6, restY, 0, ["grass", "yard"]);
    b.fill("road-b", { x: laneX + 9, y: restY, w: 6, h: 2 }, "yard");
    b.prop("se-f18-prop-rice-tawara-pallet", laneX + 9, restY, 0, ["yard", "grass"]);
    b.prop("cart", laneX + 13, restY, 0, ["yard", "grass"]);
    lanternsOnGrass(b, 17, laneX - 6, restY, 6);
    lanternsOnGrass(b, laneX + 17, W - 4, restY, 7);

    // 강 북쪽 둑 가로수(삼나무·버드나무)
    for (let x = 2; x < W - 4; x += 5 + Math.floor(rng() * 2)) {
      if (x + 2 >= laneX - 2 && x <= laneX + 3) continue;
      b.prop(pick(rng, ["tree-cedar", "tree-willow", "tree-cherry"]), x, ry - 4, 0, ["grass"]);
    }

    // 강 남쪽: 농가 + 마당 + 논
    const sy = ry + 6;
    const fh = H - sy - 1;
    if (fh >= 5) {
      const mk = b.building("minka", laneX + 4, sy);
      b.fill("road-b", { x: laneX + 2, y: sy + mk.rect.h, w: mk.rect.w + 3, h: 1 }, "yard");
      b.connect(mk, "road", "road");
      b.prop("se-f18-prop-rice-tawara-pallet", mk.rect.x + mk.rect.w + 1, sy + 2, 0, ["grass", "yard"]);
      for (let x = 1; x + 6 <= laneX - 1; x += 7) b.paddy({ x, y: sy, w: 6, h: Math.min(5, fh) }, pick(rng, ["paddy", "paddy-grown"]));
      for (let x = mk.rect.x + mk.rect.w + 5; x + 6 <= W - 1; x += 7) b.paddy({ x, y: sy, w: 6, h: Math.min(5, fh) }, pick(rng, ["paddy", "paddy-grown", "paddy-ripe"]));
      b.prop("haystack", laneX - 3, H - 3, 0, ["grass"]);
    }
  } else b.notes.push("강을 놓을 높이가 없다");
  b.groves(Math.floor(W * H / 520), ["tree-pine", "tree-maple", "tree-cherry"], ["azalea", "rock-small"]);
  return { x: 0, y: road + 2 };
}

/** 마른 산수(가레산스이) 한 판: 갈퀴 자갈 + 가장자리 물결 자갈 한 줄 + 바위 셋(큰 것 하나). */
function zenGarden(b: Board, x: number, y: number, w: number, h: number): void {
  b.fill("gravel", { x, y, w, h }, "gravel");
  b.fill("gravel-wave", { x, y, w, h: 1 }, "gravel");
  if (h >= 4) b.fill("gravel-wave", { x, y: y + h - 1, w, h: 1 }, "gravel");
  b.prop("rock-big", x + 1 + Math.floor(b.rng() * 2), y + 1, 0, ["gravel"]);
  b.prop("rock-small", x + w - 2, y + 1 + Math.floor(b.rng() * 2), 0, ["gravel"]);
  b.prop("rock-small", x + Math.floor(w / 2), y + h - 2, 0, ["gravel"]);
}

// ───────────────────────── 무가 저택 거리 ─────────────────────────
function compound(b: Board, x0: number, x1: number, top: number, wallY: number, withTea: boolean, main: string): void {
  const { rng } = b;
  const gs = b.size("samurai-gate");
  const hs = b.size(main);
  const hx = x0 + 1 + Math.floor(rng() * Math.max(1, x1 - x0 - hs.w - 1));
  const hy = top + 1;
  const house = b.building(main, Math.min(hx, x1 - hs.w), hy);
  // 대문: 담 줄 가운데쯤, 통로 2칸(문루 가운데)
  const gx = Math.max(x0 + 1, Math.min(x1 - gs.w, house.access[0] ? house.access[0].x - 1 : x0 + 2));
  b.stamp("samurai-gate", gx, wallY - gs.h + 1, "wall");
  b.reserve({ x: gx, y: wallY - gs.h + 1, w: gs.w, h: gs.h });
  for (let y = wallY - gs.h + 1; y <= wallY; y++) for (const x of [gx + 1, gx + 2]) { const i = y * b.W + x; b.use[i] = "stone"; b.lower[i] = b.t("cobble"); }
  // 앞담(대문 자리 빼고)
  for (let x = x0; x <= x1; x++) { if (x >= gx && x < gx + gs.w) continue; b.stamp("wall-plaster", x, wallY - 1, "wall"); b.reserve({ x, y: wallY - 1, w: 1, h: 2 }); }
  // 대문 → 저택 문: 돌길(2칸)
  const ax = house.access[0]!.x;
  const py0 = house.access[0]!.y, py1 = wallY - gs.h;
  b.fill("cobble", { x: gx + 1, y: Math.min(py0, py1), w: 2, h: Math.abs(py1 - py0) + 1 }, "stone");
  b.reserve({ x: gx + 1, y: Math.min(py0, py1), w: 2, h: Math.abs(py1 - py0) + 1 });
  const xa = Math.min(ax, gx + 1), xb = Math.max(ax + house.access.length - 1, gx + 2);
  b.fill("cobble", { x: xa, y: py0, w: xb - xa + 1, h: 1 }, "stone");
  b.reserve({ x: xa, y: py0, w: xb - xa + 1, h: 1 });
  // 정원: 마른 산수 · 연못 · 소나무 · 유키미 석등 · 대나무 쓰쿠바이 · 토장 곳간
  const gy0 = hy + hs.h + 2, gy1 = wallY - gs.h - 1;
  const gardenLeft = gx - x0 > x1 - gx - gs.w;
  const zx0 = gardenLeft ? x0 + 1 : gx + gs.w + 1, zx1 = gardenLeft ? gx - 2 : x1 - 1;
  let pondAt: { gw: number; gh: number } | null = null;
  if (zx1 - zx0 >= 5 && gy1 - gy0 >= 4) {
    const gw = Math.min(8, zx1 - zx0 + 1), gh = Math.min(5, gy1 - gy0 + 1);
    zenGarden(b, zx0, gy0, gw, gh);
    pondAt = { gw, gh };
  }
  const ox0 = gardenLeft ? gx + gs.w + 1 : x0 + 1, ox1 = gardenLeft ? x1 - 1 : gx - 2;
  const regions: [number, number, number][] = [[ox0, ox1, gy0]];
  if (pondAt) { regions.push([zx0 + pondAt.gw + 2, zx1, gy0]); regions.push([zx0 + 1, zx1, gy0 + pondAt.gh + 2]); }
  let cxp = -1, cyp = -1;
  const subBld = withTea ? "chashitsu" : (b.has("se-f18-bld-kura-storehouse") ? "se-f18-bld-kura-storehouse" : "chashitsu");
  const cs = b.has(subBld) ? b.size(subBld) : { w: 0, h: 0 };
  if (cs.w) for (const [rx0, rx1, ry0] of regions) {
    for (let yy = ry0; yy + cs.h + 2 <= gy1 && cxp < 0; yy++) for (const xx of [gardenLeft ? rx1 - cs.w + 1 : rx0, gardenLeft ? rx1 - cs.w - 1 : rx0 + 2]) {
      if (xx >= rx0 && xx + cs.w - 1 <= rx1 && b.free({ x: xx, y: yy, w: cs.w, h: cs.h + 1 }, 0, ["grass"])) { cxp = xx; cyp = yy; break; }
    }
    if (cxp >= 0) break;
  }
  if (cxp >= 0) {
    const sub = b.building(subBld, cxp, cyp);
    if (withTea) b.fill("moss", { x: cxp - 1, y: cyp + cs.h, w: cs.w + 2, h: Math.min(3, Math.max(1, gy1 - cyp - cs.h)) }, "moss");
    const a = sub.access[0]!;
    const stoneX = gx + 1;
    const yLink = Math.min(gy1, a.y + 1);
    for (let yy = a.y; yy <= yLink; yy++) { b.stepping({ x: a.x, y: yy, w: sub.access.length, h: 1 }); b.reserve({ x: a.x, y: yy, w: sub.access.length, h: 1 }); }
    for (let xx = Math.min(a.x, stoneX); xx <= Math.max(a.x, stoneX); xx++) if (b.u(xx, yLink) !== "stone") { b.stepping({ x: xx, y: yLink, w: 1, h: 1 }); b.reserve({ x: xx, y: yLink, w: 1, h: 1 }); }
    if (withTea) {
      if (!b.prop("se-f18-prop-tsukubai-bamboo", a.x + (gardenLeft ? -2 : 2), a.y, 0, ["moss", "grass"])) {
        b.prop("tsukubai", a.x + (gardenLeft ? -2 : 2), a.y + 1, 0, ["moss", "grass"]);
      }
      b.prop("tree-maple", gardenLeft ? cxp - 3 : cxp + cs.w, cyp, 0, ["grass", "moss"]);
    } else {
      b.prop("se-f18-prop-rice-tawara-pallet", a.x + (gardenLeft ? -3 : 2), a.y, 0, ["grass", "yard"]);
    }
  }
  if (pondAt) {
    const { gw, gh } = pondAt;
    const pw = Math.min(5, zx1 - zx0 - 1), ph = 3, py = gy0 + gh + 2;
    if (py + ph <= gy1 && pw >= 3 && b.free({ x: zx0 + 1, y: py, w: pw, h: ph }, 0, ["grass"])) {
      b.water({ x: zx0 + 1, y: py, w: pw, h: ph });
      if (!b.prop("se-f18-prop-yukimi-lantern", zx0 + pw + 2, py, 0, ["grass", "moss"])) b.prop("lantern-stone", zx0 + pw + 2, py, 0, ["grass"]);
      b.prop("tree-pine-small", zx0 + pw + 2, py + ph - 1, 0, ["grass"]);
    }
    b.prop("tree-pine", zx0 + gw + 1, gy0, 0, ["grass"]) || b.prop("tree-pine-small", zx0 + gw + 1, gy0, 0, ["grass"]);
  }
  // 대문 안쪽 마당 가마·무기 울타리·우물
  if (withTea) b.prop("se-f18-prop-daimyo-kago", gardenLeft ? zx0 : ox0, gy1 - 1, 0, ["grass", "yard"]);
  else b.prop("se-f18-prop-bamboo-spear-fence", gardenLeft ? zx0 : ox0, gy1 - 1, 0, ["grass", "yard"]);
  b.prop("tree-pine", x0 + 1, top + 1, 0, ["grass"]) || b.prop("tree-pine-small", x0 + 1, top + 1, 0, ["grass"]);
  b.prop("well", x1 - 3, top + 2, 0, ["grass"]);
}

function composeSamurai(b: Board): SengokuCell {
  const { W, H, rng } = b;
  const road = H - 4;
  b.fill("road", { x: 0, y: road, w: W, h: 4 }, "road");
  const wallY = road - 1;
  // 북쪽 담(1·2줄), 그 위 소나무·대나무
  for (let x = 0; x < W; x++) { b.stamp("wall-plaster", x, 1, "wall"); b.reserve({ x, y: 1, w: 1, h: 2 }); }
  const n = Math.max(2, Math.floor((W - 1) / 24));
  const cw = Math.floor((W - 1) / n);
  for (let i = 0; i < n; i++) {
    const x0 = i * cw + (i === 0 ? 0 : 1), x1 = i === n - 1 ? W - 1 : (i + 1) * cw - 1;
    if (i < n - 1) for (let y = 3; y <= wallY - 2; y++) { b.stamp("wall-plaster-v", x1 + 1, y, "wall"); b.reserve({ x: x1 + 1, y, w: 1, h: 1 }); }
    const main = i === 1 && b.has("dojo") ? "dojo" : "samurai-house";
    compound(b, x0 + (i === 0 ? 1 : 0), x1 - (i === n - 1 ? 1 : 0), 3, wallY, i === 0, main);
  }
  for (let x = 2; x < W - 3; x += 6 + Math.floor(rng() * 4)) b.prop(pick(rng, ["tree-pine-small", "bamboo"]), x, 0, 0, ["grass"]);
  return { x: 0, y: road + 2 };
}

// ───────────────────────── 성 ─────────────────────────
function composeCastle(b: Board): SengokuCell {
  const { W, H } = b;
  const cx = Math.floor(W / 2) - 1;
  const c = castleBlock(b, cx, 1);
  // 해자 앞 외성 광장(돌길) → 남쪽 큰길
  const roadY = H - 3;
  b.fill("road", { x: 0, y: roadY, w: W, h: 3 }, "road");
  b.fill("cobble", { x: cx - 1, y: c.below, w: 4, h: roadY - c.below }, "stone");
  b.reserve({ x: cx - 1, y: c.below, w: 4, h: roadY - c.below });
  // 외성 양익 부속 건물: 서쪽 도검 대장간(무기고), 동쪽 토장 곳간(군량고) — 문은 남쪽 큰길(roadY)로 바로 열린다
  if (roadY - c.below >= 8) {
    if (b.has("se-f18-bld-katana-forge")) b.building("se-f18-bld-katana-forge", 2, roadY - 5);
    if (b.has("se-f18-bld-kura-storehouse")) b.building("se-f18-bld-kura-storehouse", W - 7, roadY - 5);
  }
  // 외성 본진 진막·죽창 울타리·다이묘 가마·군량 쌀가마·망루
  b.prop("se-f18-str-hinomi-watchtower", 1, Math.max(1, c.below - 6), 0, ["grass"]);
  b.prop("se-f18-prop-jinmaku-camp-screen", cx - 7, c.below + 1, 0, ["grass"]);
  b.prop("se-f18-prop-bamboo-spear-fence", cx + 5, c.below + 1, 0, ["grass"]);
  b.prop("se-f18-prop-daimyo-kago", cx - 7, c.below + 4, 0, ["grass"]);
  b.prop("se-f18-prop-rice-tawara-pallet", cx + 5, c.below + 4, 0, ["grass"]);
  for (let y = c.below + 1; y < roadY - 2; y += 3) {
    b.prop("lantern-stone", cx - 2, y, 0, ["grass"]);
    b.prop("lantern-stone", cx + 3, y, 0, ["grass"]);
  }
  b.groves(Math.floor(W * H / 480), ["tree-pine", "tree-cedar", "tree-maple"], ["azalea", "rock-small"]);
  return { x: cx, y: H - 1 };
}

// ───────────────────────── 신사·절 ─────────────────────────
function composeTemple(b: Board): SengokuCell {
  const { W, H, rng } = b;
  const roadY = H - 3;
  b.fill("road", { x: 0, y: roadY, w: W, h: 3 }, "road");
  const split = Math.floor(W * 0.42);
  // ── 신사(서쪽) ──
  const ss = b.size("shrine");
  const sx = Math.floor(split / 2) - 2, sy = 3;
  const shrine = b.building("shrine", sx, sy);
  const ax = shrine.access[0]!.x;                              // 참배길 2칸 = ax, ax+1
  const ts = b.size("torii");
  const tY = roadY - ts.h;
  b.fill("cobble", { x: ax, y: sy + ss.h, w: 2, h: roadY - sy - ss.h }, "stone");
  b.fill("cobble", { x: ax - 2, y: sy + ss.h, w: 6, h: 2 }, "stone");
  b.reserve({ x: ax, y: sy + ss.h, w: 2, h: roadY - sy - ss.h });
  b.stamp("torii", ax - 1, tY, "wall");
  b.reserve({ x: ax - 1, y: tY, w: ts.w, h: ts.h });
  for (let y = tY; y < tY + ts.h; y++) for (const x of [ax, ax + 1]) { const i = y * b.W + x; b.use[i] = "stone"; }
  // 고마이누 한 쌍·석등 줄·손 씻는 곳·에마 걸이·작은 사당·새전함
  b.prop("komainu", ax - 2, sy + ss.h + 2, 0, ["grass"]);
  b.prop("komainu-l", ax + 3, sy + ss.h + 2, 0, ["grass"]);
  for (let y = sy + ss.h + 5; y < tY - 1; y += 4) { b.prop("lantern-stone", ax - 2, y, 0, ["grass"]); b.prop("lantern-stone", ax + 3, y, 0, ["grass"]); }
  b.prop("chozuya", ax - 5, sy + ss.h + 3, 0, ["grass"]);
  b.prop("ema-rack", ax + 4, sy + ss.h, 0, ["grass"]);
  b.prop("hokora", sx + ss.w + 2, sy + 1, 0, ["grass"]);
  b.prop("offering-box", ax - 2, sy + ss.h + 1, 0, ["stone"]) || b.prop("offering-box", ax + 2, sy + ss.h + 1, 0, ["stone"]);
  // 신사 봉납 술통(菰樽)·마쓰리 야구라 북·참배객 당고 찻집 노점
  b.prop("se-f18-prop-sake-komodaru-stack", ax + 5, sy + ss.h + 4, 0, ["grass"]);
  b.prop("se-f18-prop-matsuri-yagura-drum", 2, sy + ss.h + 9, 0, ["grass"]);
  b.fill("road-b", { x: 2, y: roadY - 4, w: 4, h: 3 }, "yard");
  b.prop("se-f18-prop-dango-chaya-stall", 2, roadY - 4, 0, ["yard", "grass"]);
  b.prop("tree-cedar", sx - 3, sy, 0, ["grass"]);

  // ── 절(동쪽) ──
  const hs = b.size("temple-hall"), gs = b.size("temple-gate");
  const hx = split + Math.max(7, Math.floor((W - split - hs.w) / 2) - 2), hy = 3;
  const hall = b.building("temple-hall", hx, hy);
  const tx = hall.access[0]!.x;
  const gx = tx - 2;
  b.fill("cobble", { x: tx, y: hy + hs.h, w: 2, h: roadY - hy - hs.h }, "stone");
  b.reserve({ x: tx, y: hy + hs.h, w: 2, h: roadY - hy - hs.h });
  b.stamp("temple-gate", gx, roadY - gs.h, "wall");
  b.reserve({ x: gx, y: roadY - gs.h, w: gs.w, h: gs.h });
  for (let y = roadY - gs.h; y < roadY; y++) for (const x of [tx, tx + 1]) { const i = y * b.W + x; b.use[i] = "stone"; b.lower[i] = b.t("cobble"); }
  b.prop("incense", tx + 3, hy + hs.h + 1, 0, ["grass"]);
  b.prop("pagoda", hx + hs.w + 3, 2, 0, ["grass"]) || b.prop("pagoda", W - 5, 2, 0, ["grass"]);
  b.prop("bell-tower", hx - 5, hy + 1, 0, ["grass"]);

  // 경장·보장(토장 곳간 se-f18-bld-kura-storehouse) — 탑 남쪽 경내에 두고 참배길과 돌길로 연결
  if (b.has("se-f18-bld-kura-storehouse") && tx + 10 < W) {
    const kx = tx + 5, ky = 15;
    const kura = b.building("se-f18-bld-kura-storehouse", kx, ky);
    const ka = kura.access[0]!;
    b.fill("cobble", { x: tx + 2, y: ka.y, w: ka.x - (tx + 2) + 1, h: 1 }, "stone");
    b.reserve({ x: tx + 2, y: ka.y, w: ka.x - (tx + 2) + 1, h: 1 });
  }
  // 산문 바깥 참배 가마
  b.prop("se-f18-prop-daimyo-kago", gx + gs.w + 2, roadY - 3, 0, ["grass", "yard"]);

  // 마른 산수 정원 + 이끼 다정(대나무 쓰쿠바이·유키미 석등)
  const gy0 = hy + hs.h + 3, gy1 = roadY - gs.h - 2;
  if (gy1 - gy0 >= 4) {
    const zx0 = split + 2, zx1 = tx - 3;
    if (zx1 - zx0 >= 5) {
      const gw = Math.min(8, zx1 - zx0 + 1), gh = Math.min(5, gy1 - gy0 - 2);
      const qx = zx0 + Math.floor((zx1 - zx0 + 1 - gw) / 2), qy = gy0;
      zenGarden(b, qx, qy, gw, gh);
      const my = qy + gh + 1;
      if (my + 2 <= gy1) {
        b.stepping({ x: qx + 3, y: my, w: 1, h: 2 });
        b.prop("se-f18-prop-tsukubai-bamboo", qx + 1, my, 0, ["grass", "moss"]);
        b.prop("se-f18-prop-yukimi-lantern", qx + 4, my, 0, ["grass", "moss"]);
      }
      b.prop("tree-pine", qx - 3, qy, 0, ["grass"]) || b.prop("tree-pine-small", qx - 2, qy, 0, ["grass"]);
    }
    b.prop("tree-maple", tx + 3, roadY - gs.h - 4, 0, ["grass"]);
    b.prop("jizo", gx - 2, roadY - 3, 0, ["grass"]);
  }
  // 경계 대숲 덩이
  for (let y = 1 + Math.floor(rng() * 2); y < roadY - 6; y += 5 + Math.floor(rng() * 2)) {
    const jx = split - 2 + Math.floor(rng() * 2);
    b.prop("bamboo", jx, y, 0, ["grass"]);
    if (rng() < 0.5) b.prop("azalea", jx + 1, y + 3, 0, ["grass"]);
  }
  b.groves(Math.floor(W * H / 420), ["tree-cedar", "tree-maple", "tree-pine", "tree-cherry"], ["azalea", "rock-small"]);
  return { x: ax, y: H - 1 };
}

// ───────────────────────── 농촌 ─────────────────────────
function composeVillage(b: Board): SengokuCell {
  const { W, H, rng } = b;
  const lx = Math.floor(W * (0.36 + rng() * 0.22));            // 남북 길(2칸 = lx, lx+1)
  const roadY = 12;                                            // 동서 마을길(2줄)
  const ry = Math.max(roadY + 13, H - 13);                     // 강(5줄)
  b.fill("road", { x: 0, y: roadY, w: W, h: 2 }, "road");
  b.fill("road", { x: lx, y: 0, w: 2, h: ry }, "road");
  b.water({ x: 0, y: ry, w: W, h: 5 });
  b.overlay("bridge-arch", lx - 1, ry, "bridge");
  b.fill("road", { x: lx, y: ry + 5, w: 2, h: H - ry - 5 }, "road");

  // 마을길 북쪽: 농가·토장 곳간·도검 대장간 줄 + 어귀 화재 망루
  const base = roadY - 1;
  houseRow(
    b,
    1,
    W - 2,
    base,
    ["minka", "minka-small", "chaya-thatch", "kura", "barn"],
    [[lx - 1, lx + 6]],
    5,
    ["se-f18-bld-kura-storehouse", "se-f18-bld-katana-forge", "minka"],
  );
  b.prop("se-f18-str-hinomi-watchtower", lx + 3, base - 4, 0, ["grass", "yard"]);

  // 마을 사거리 남쪽 공터(풀밭·마당): 우물·당고 노점·수확 쌀가마·술통
  const plazaY = roadY + 2;
  b.fill("road-b", { x: lx + 3, y: plazaY, w: 8, h: 3 }, "yard");
  b.prop("se-f18-prop-rice-tawara-pallet", lx + 3, plazaY, 0, ["yard", "grass"]);
  b.prop("se-f18-prop-sake-komodaru-stack", lx + 7, plazaY, 0, ["yard", "grass"]);
  b.fill("road-b", { x: lx - 6, y: plazaY, w: 5, h: 3 }, "yard");
  b.prop("se-f18-prop-dango-chaya-stall", lx - 5, plazaY, 0, ["yard", "grass"]);
  b.prop("well", lx - 9, plazaY, 0, ["grass", "yard"]);

  // 집 뒤 대숲·잡목림
  for (let x = 1; x < W - 3; x += 4 + Math.floor(rng() * 4)) {
    if (rng() < 0.25) continue;
    b.prop(pick(rng, ["bamboo", "tree-pine-small", "bamboo", "tree-cedar", "tree-maple"]), x, Math.floor(rng() * 2), 0, ["grass"]);
  }
  // 마을길 ~ 강 사이: 논 + 채소밭
  const py0 = roadY + 6, py1 = ry - 2;
  for (const [x0, x1] of [[1, lx - 2], [lx + 3, W - 2]] as const) {
    let y = py0;
    while (y + 4 <= py1) {
      const h = Math.min(5, py1 - y + 1);
      let x = x0;
      while (x + 5 <= x1) {
        const w = Math.min(7, x1 - x + 1);
        if (b.rng() < 0.18) { b.fill(pick(rng, ["field", "field-bare"]), { x, y, w: Math.min(4, w), h: Math.min(3, h) }, "field"); }
        else b.paddy({ x, y, w, h }, pick(rng, ["paddy", "paddy-grown", "paddy-grown", "paddy-ripe"]));
        x += w + 1;
      }
      y += h + 1;
    }
  }
  for (let i = 0; i < 3; i++) b.prop("haystack", 1 + Math.floor(rng() * (W - 4)), py0 + Math.floor(rng() * Math.max(1, py1 - py0)), 0, ["grass"]);
  // 강 북쪽·남쪽 둑(물 위에는 소품을 놓지 않는다): 버드나무·지장보살
  b.prop("tree-willow", lx - 5, ry - 3, 0, ["grass"]);
  b.prop("tree-willow", W - 6, ry - 3, 0, ["grass"]);
  b.prop("jizo", lx + 3, ry + 6, 0, ["grass"]);

  // 강 남쪽: 작은 농가 + 쌀가마 + 논
  const sy = ry + 6;
  if (H - sy >= 5) {
    const mk = b.building("minka-small", lx + 5, sy);
    b.connect(mk, "road-b", "yard");
    b.prop("se-f18-prop-rice-tawara-pallet", lx + 10, sy + 1, 0, ["grass", "yard"]);
    for (let x = 1; x + 6 <= lx - 1; x += 7) b.paddy({ x, y: sy, w: 6, h: Math.min(4, H - sy - 1) }, pick(rng, ["paddy-grown", "paddy-ripe"]));
    b.prop("cart", lx + 14, sy + 1, 0, ["grass", "yard"]);
  }
  b.groves(Math.floor(W * H / 600), ["tree-pine", "tree-cherry", "tree-maple"], ["azalea", "rock-small"]);
  return { x: lx, y: H - 1 };
}

/** 한 장을 짠다. 칸이 모자라면 Error(호출자가 ToolError 로 바꾼다). */
export function composeSengokuEdo(spec: SengokuSpec, pal: SengokuPalette): SengokuResult {
  const min = SENGOKU_MIN_SIZE[spec.style];
  if (!min) throw new Error(`모르는 style ${spec.style} — ${SENGOKU_STYLES.join("|")}`);
  if (spec.width < min.w || spec.height < min.h) throw new Error(`맵이 작다(${spec.width}×${spec.height}) — ${spec.style} 는 ${min.w}×${min.h} 이상이어야 한다`);
  const seed = (spec.seed ?? 0) >>> 0;
  const rng = mulberry(seed * 7919 + SENGOKU_STYLES.indexOf(spec.style) * 131 + 7);
  const b = new Board(spec.width, spec.height, pal, rng);
  const start = spec.style === "castle_town" ? composeCastleTown(b) : spec.style === "inn_street" ? composeInnStreet(b) : spec.style === "samurai" ? composeSamurai(b)
    : spec.style === "castle" ? composeCastle(b) : spec.style === "temple" ? composeTemple(b) : composeVillage(b);
  for (const d of b.buildings) b.connect(d, "road-b", "yard");
  b.finish(seed);
  return { lower: b.lower, upper: b.upper, buildings: b.buildings, start, props: b.props, notes: b.notes };
}

/** 번들 정의(TilesetDef 모양)에서 사전을 만든다: 한 칸 바닥은 그룹 `se:se-<조각>`, 키트는 structureKits(출입구 부품). */
export function sengokuPaletteFromTileset(def: {
  readonly tileGroups?: readonly { readonly id: string; readonly tileIds: readonly number[] }[];
  readonly structureKits?: readonly unknown[];
}): SengokuPalette {
  const groups = new Map((def.tileGroups ?? []).map((g) => [g.id, g.tileIds] as const));
  const kits = new Map<string, SengokuKit>();
  for (const raw of def.structureKits ?? []) {
    const q = raw as { id: string; width: number; height: number; rows: SengokuKit["rows"]; parts?: { kind: string; dx: number; w: number }[] };
    if (!q?.id || !Array.isArray(q.rows)) continue;
    const part = q.parts?.find((p) => p.kind === "entrance");
    kits.set(q.id, { id: q.id, width: q.width, height: q.height, rows: q.rows, door: part ? { dx: part.dx, w: part.w } : undefined });
  }
  return {
    tile: (piece) => groups.get(`se:se-${piece.replace(/^se-/, "")}`)?.[0] ?? -1,
    kit: (id) => kits.get(id),
  };
}
