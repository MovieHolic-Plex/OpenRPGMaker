// project/skyIslandComposer.ts
// 하늘섬(sky_island) 맵 구성기 — 용도(마을 village · 신전 shrine · 부두 dock · 섬 사슬 archipelago · 실내 방 넷)·씨앗·맵 크기만 주면 매번 다른 한 장을 짠다.
//
// 순서: 계획(섬 덩이·쓰임 구역) → 섬(풀 가장자리 13칸 + 남쪽 밑면 바위 기둥) → 땅(길·광장·밭·시내·폭포) → 건물(문 남향, 접근칸에서 길까지)
//       → 다리(밧줄·돌다리·잔교) → 소품(규칙·여백) → 빈 땅 쓰임(숲 덩이·쉼터) → 하늘 꾸밈(구름 덩이·뿌리) → 도달 검사(BFS).
// 조화 규칙(jp_city·캠퍼스 적대 검수 교훈, ~/claude-viz/harmony-qa.html):
//   - 물건은 맞는 땅 위에만 선다: 건물·나무·소품의 발 줄은 섬 안쪽 풀(가장자리 칸 아님), 작물은 밭, 구름 덩이는 하늘. 잔교·다리 칸 위에는 절대 소품을 덮어쓰지 않는다.
//   - 건물·소품은 발자국 + 여백을 예약하고 겹치지 않는다. 길·광장·다리·잔교 칸에 소품을 두지 않는다. 문 앞 접근칸과 그 아래 한 칸은 비운다.
//   - 문은 실제 그려진 문짝 열(DOOR_OVERRIDE)에 정확히 맞춰 길로 잇는다(접근칸 → 길망). 다리 두 끝은 길 또는 풀에 닿는다.
//   - 실내 4×3 벽 키트는 방 가로 폭이 4의 배수일 때만 온전한 단위로 타일링하고, 2×2 벽 장식은 기둥 경계를 피한 아치 중앙(dx%4===1)에 건다.
// 순수 함수다(프로젝트를 모른다). 칸 번호는 호출자가 준 사전(palette)에서 얻는다 — 도구(skyIslandTools.ts)는 번들 정의에서, QA 스크립트는 구운 JSON 에서.

export type SkyIslandStyle = "village" | "shrine" | "dock" | "archipelago";
export type SkyRoomStyle = "cottage" | "shrine" | "cabin" | "observatory";
export type SkyComposeStyle = SkyIslandStyle | `room-${SkyRoomStyle}`;

export interface SkyKit {
  readonly id: string;
  readonly width: number;
  readonly height: number;
  readonly rows: readonly { readonly tiles: readonly number[]; readonly upperTiles?: readonly number[] }[];
  /** 출입구 부품(가로 문 칸) — 없으면 문 없는 소품. */
  readonly door?: { readonly dx: number; readonly w: number };
  /** 비연속 쌍문·비대칭 문 등 실제 그려진 문 열 목록(지정되면 door 대신 우선). */
  readonly doorCols?: readonly number[];
  /** 문 앞 포석 앞마당 열 목록(쌍문 사이 기둥 앞까지 함께 포석으로 잇는다). */
  readonly forecourtCols?: readonly number[];
}

export interface SkyPalette {
  /** 한 칸 조각 id(grass·gs-n·path-1 …, `si-` 없이) → 칸 번호. 없으면 -1. */
  tile(piece: string): number;
  /** 키트(`si-` 붙은 id). */
  kit(id: string): SkyKit | undefined;
  /** 칸 번호의 통행: walk 걷는다 · block 막힘 · star ★(아래 층이 정한다). */
  pass(tile: number): "walk" | "block" | "star";
}

export interface SkyCell { readonly x: number; readonly y: number }
export interface SkyBuilding { readonly name: string; readonly kit: string; readonly rect: { x: number; y: number; w: number; h: number }; readonly doors: SkyCell[]; readonly access: SkyCell[] }
export interface SkyBridge { readonly kind: "rope" | "stone" | "rope-v" | "pier"; readonly from: SkyCell; readonly to: SkyCell }

export interface SkySpec {
  readonly width: number;
  readonly height: number;
  readonly style: SkyComposeStyle;
  readonly seed?: number;
}

export interface SkyResult {
  readonly lower: number[];
  readonly upper: number[];
  readonly buildings: SkyBuilding[];
  readonly bridges: SkyBridge[];
  readonly start: SkyCell;
  /** 실내 방: 나가는 문 칸(맨 아래 줄). 야외는 빈 배열. */
  readonly exits: SkyCell[];
  readonly props: { kit: string; x: number; y: number }[];
  readonly zones: { name: string; use: string; rect: { x: number; y: number; w: number; h: number } }[];
  readonly notes: string[];
}

/** 최소 크기. */
export const SKY_MIN_SIZE: Readonly<Record<SkyComposeStyle, { w: number; h: number }>> = {
  village: { w: 44, h: 32 }, shrine: { w: 44, h: 40 }, dock: { w: 50, h: 30 }, archipelago: { w: 48, h: 40 },
  "room-cottage": { w: 11, h: 11 }, "room-shrine": { w: 13, h: 14 }, "room-cabin": { w: 11, h: 10 }, "room-observatory": { w: 13, h: 12 },
};

const BUILDING_NAME: Readonly<Record<string, string>> = {
  "si-cottage-red": "빨간 지붕 오두막",
  "si-cottage-blue": "푸른 지붕 집",
  "si-tower-house": "돌탑 집",
  "si-windmill": "풍차",
  "si-lighthouse": "하늘 등대",
  "si-shrine": "하늘 신전",
  "si-observatory": "천문대",
  "si-dockhouse": "부두 관리소",
  "si-ogv2-bld-wind-windmill": "백대리석 바람 풍차탑",
  "si-ogv2-bld-celestial-sanctum": "황금날개 천공 성전",
  "si-ogv2-bld-skyship-dock": "비공정 계류 정박소",
  "si-f18-bld-skyship-dockhouse": "비공정 중앙 계류 터미널",
  "si-f18-bld-wind-crystal-cathedral": "바람의 수정 대성당",
  "si-f18-bld-celestial-observatory": "천문 별자리 관측 돔",
  "si-f18-bld-cloud-weaver-atelier": "구름실 방직 의상 공방",
  "si-f18-bld-skyknight-barracks": "천공 기사단 병영관",
  "si-f18-bld-griffin-aviary": "그리폰 조련 둥지탑",
  "si-f18-bld-cloudberry-bakery": "구름열매 베이커리 카페",
  "si-f18-bld-aether-forge-smithy": "에테르 수정 기관 공방",
  "si-f18-bld-council-spire-hall": "천공 원로원 의사당",
  "si-f18-bld-skypirate-tavern": "비공정 선원 주점 순풍정",
  "si-f18-bld-sunstone-greenhouse": "태양석 부유 식물 온실",
  "si-f18-bld-aether-lighthouse": "항로 유도 에테르 등대",
  "si-f18-bld-ancient-sky-shrine": "고대 익인족 유적 신전",
};

/** 실제 도트 그림의 문짝 픽셀 위치에 맞춘 출입구 보정표(비대칭 상점·홀수 폭 건물·쌍문 터미널). */
const DOOR_OVERRIDE: Readonly<Record<string, { readonly doorCols: readonly number[]; readonly forecourtCols?: readonly number[] }>> = {
  "si-f18-bld-skyship-dockhouse": { doorCols: [3, 5], forecourtCols: [3, 4, 5] },
  "si-f18-bld-wind-crystal-cathedral": { doorCols: [3, 4] },
  "si-f18-bld-council-spire-hall": { doorCols: [3, 4] },
  "si-f18-bld-celestial-observatory": { doorCols: [3] },
  "si-f18-bld-cloud-weaver-atelier": { doorCols: [4] },
  "si-f18-bld-cloudberry-bakery": { doorCols: [4] },
  "si-f18-bld-skyknight-barracks": { doorCols: [3] },
  "si-f18-bld-griffin-aviary": { doorCols: [2, 3] },
  "si-f18-bld-aether-forge-smithy": { doorCols: [4] },
  "si-f18-bld-skypirate-tavern": { doorCols: [3] },
  "si-f18-bld-sunstone-greenhouse": { doorCols: [2, 3] },
  "si-f18-bld-aether-lighthouse": { doorCols: [2] },
  "si-f18-bld-ancient-sky-shrine": { doorCols: [3] },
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
const ri = (rng: () => number, a: number, b: number): number => a + Math.floor(rng() * (b - a + 1));

type Use = "sky" | "grass" | "edge" | "under" | "path" | "plaza" | "field" | "cloud" | "water" | "bridge" | "bld" | "prop" | "deck" | "floor" | "wall" | "void";
interface Rect { x: number; y: number; w: number; h: number }

class Board {
  readonly lower: number[];
  readonly upper: number[];
  readonly use: Use[];
  readonly reserved: boolean[];
  readonly isle: number[];
  readonly buildings: SkyBuilding[] = [];
  readonly bridges: SkyBridge[] = [];
  readonly props: { kit: string; x: number; y: number }[] = [];
  readonly zones: { name: string; use: string; rect: Rect }[] = [];
  readonly notes: string[] = [];
  readonly targets: SkyCell[] = [];
  isles = 0;
  constructor(readonly W: number, readonly H: number, readonly pal: SkyPalette, readonly seed: number, ground: string, use: Use) {
    this.lower = new Array(W * H).fill(this.t(ground));
    this.upper = new Array(W * H).fill(-1);
    this.use = new Array(W * H).fill(use);
    this.reserved = new Array(W * H).fill(false);
    this.isle = new Array(W * H).fill(-1);
  }
  in(x: number, y: number): boolean { return x >= 0 && y >= 0 && x < this.W && y < this.H; }
  k(x: number, y: number): number { return y * this.W + x; }
  u(x: number, y: number): Use | null { return this.in(x, y) ? this.use[this.k(x, y)]! : null; }
  t(piece: string): number {
    const id = this.pal.tile(piece);
    if (id < 0) throw new Error(`하늘섬 칩셋에 조각 ${piece} 이 없다`);
    return id;
  }
  setLower(x: number, y: number, piece: string, use?: Use): void {
    if (!this.in(x, y)) return;
    const k = this.k(x, y); this.lower[k] = this.t(piece); if (use) this.use[k] = use;
  }
  setUpper(x: number, y: number, piece: string, use?: Use): void {
    if (!this.in(x, y)) return;
    const k = this.k(x, y); this.upper[k] = this.t(piece); if (use) this.use[k] = use;
  }
  reserve(r: Rect): void { for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) if (this.in(x, y)) this.reserved[this.k(x, y)] = true; }

  // ───────────── 섬 ─────────────
  /** 풀 섬(gs) 또는 구름 섬(cs) 하나를 깐다. 모양 = 직사각형들의 합(맨 아랫줄이 평평해야 한다 — 덧붙임은 위쪽으로만). 밑면은 바로 아래에. */
  island(rects: readonly Rect[], mat: "gs" | "cs", shallow: readonly number[] = []): Set<number> {
    const id = this.isles++;
    const cells = new Set<number>();
    for (const r of rects) for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) if (this.in(x, y)) cells.add(this.k(x, y));
    const g = (x: number, y: number) => this.in(x, y) && cells.has(this.k(x, y));
    for (const k of cells) {
      const x = k % this.W, y = Math.floor(k / this.W);
      if (this.use[k] !== "sky") throw new Error(`섬이 다른 것과 겹친다 (${x},${y})`);
      const n = g(x, y - 1), s = g(x, y + 1), w = g(x - 1, y), e = g(x + 1, y);
      let kind: string | null = null;
      if (!n && !w) kind = "nw"; else if (!n && !e) kind = "ne"; else if (!s && !w) kind = "sw"; else if (!s && !e) kind = "se";
      else if (!n) kind = "n"; else if (!s) kind = "s"; else if (!w) kind = "w"; else if (!e) kind = "e";
      else if (!g(x - 1, y - 1)) kind = "inw"; else if (!g(x + 1, y - 1)) kind = "ine"; else if (!g(x - 1, y + 1)) kind = "isw"; else if (!g(x + 1, y + 1)) kind = "ise";
      this.isle[k] = id;
      if (kind) { this.lower[k] = this.t(`${mat}-${kind}`); this.use[k] = "edge"; }
      else { this.lower[k] = this.t(mat === "gs" ? "grass" : "cloud"); this.use[k] = mat === "gs" ? "grass" : "cloud"; }
    }
    const bottoms = [...cells].filter((k) => !cells.has(k + this.W)).map((k) => ({ x: k % this.W, y: Math.floor(k / this.W) })).sort((a, b) => a.y - b.y || a.x - b.x);
    const runs: SkyCell[][] = [];
    for (const c of bottoms) { const last = runs[runs.length - 1]; if (last && last[last.length - 1]!.y === c.y && last[last.length - 1]!.x === c.x - 1) last.push(c); else runs.push([c]); }
    for (const run of runs) {
      const Wd = run.length, y0 = run[0]!.y + 1;
      if (mat === "cs") {
        run.forEach((c, i) => this.underCell(c.x, y0, i === 0 ? "billow-l" : i === Wd - 1 ? "billow-r" : hash2(c.x, y0, this.seed) < 0.35 ? "billow-b" : "billow"));
        continue;
      }
      const dmax = Math.min(8, 2 + Math.floor(Wd / 3.2));
      const peaks = Wd >= 16 && hash2(Wd, y0, this.seed + 5) < 0.5
        ? [0.3 + (hash2(1, y0, this.seed + 6) - 0.5) * 0.12, 0.68 + (hash2(2, y0, this.seed + 6) - 0.5) * 0.12]
        : [0.5 + (hash2(3, y0, this.seed + 6) - 0.5) * 0.3];
      const tgt = run.map((c, i) => {
        const u = (i + 0.5) / Wd;
        let v = 0;
        for (const pk of peaks) v = Math.max(v, Math.pow(Math.max(0, 1 - Math.abs(u - pk) / Math.max(pk, 1 - pk)), 1.5) * (pk === peaks[0] ? 1 : 0.8));
        const lim = shallow.some((sx) => Math.abs(sx - c.x) <= 1) ? 2 : 99;
        return Math.min(lim, 2 + (dmax - 2) * v + (hash2(i, y0, this.seed + 1) - 0.5) * 1.4);
      });
      const L = new Array(Wd).fill(2), Rr = new Array(Wd).fill(2);
      for (let i = 1; i < Wd; i++) L[i] = L[i - 1] + (tgt[i]! > L[i - 1] + 0.4 ? 1 : tgt[i]! < L[i - 1] - 0.6 ? -1 : 0);
      for (let i = Wd - 2; i >= 0; i--) Rr[i] = Rr[i + 1] + (tgt[i]! > Rr[i + 1] + 0.4 ? 1 : tgt[i]! < Rr[i + 1] - 0.6 ? -1 : 0);
      const d = L.map((v, i) => Math.max(2, Math.min(v, Rr[i], Math.ceil(tgt[i]! + 0.5))));
      run.forEach((c, i) => {
        const endL = i === 0, endR = i === Wd - 1;
        for (let r = 0; r < d[i]!; r++) {
          let id: string;
          if (r === 0) id = endL ? "face-top-l" : endR ? "face-top-r" : hash2(c.x, 5, this.seed) < 0.25 ? "face-top-b" : hash2(c.x, 6, this.seed) < 0.06 ? "face-top-crystal" : "face-top";
          else if (r < d[i]! - 1) {
            const ol = !endL && d[i - 1] === r + 1, or = !endR && d[i + 1] === r + 1;
            const side = ol && or ? "face-mid-olr" : ol ? "face-mid-ol" : or ? "face-mid-or" : null;
            id = side && this.pal.tile(side) >= 0 ? side : hash2(c.x, r, this.seed) < 0.3 ? "face-mid-b" : "face-mid";
          } else {
            const ol = !endL && d[i - 1]! <= r, or = !endR && d[i + 1]! <= r;
            const side = ol && or ? "tip-olr" : ol ? "tip-ol" : or ? "tip-or" : null;
            id = endL ? "tip-l" : endR ? "tip-r" : side && this.pal.tile(side) >= 0 ? side : `tip-${"abcd"[Math.floor(hash2(c.x, y0, this.seed + 3) * 4)]}`;
          }
          this.underCell(c.x, y0 + r, id);
        }
      });
    }
    return cells;
  }
  underCell(x: number, y: number, piece: string): void {
    if (!this.in(x, y)) return;
    const k = this.k(x, y);
    if (this.use[k] !== "sky") throw new Error(`섬 밑면이 다른 것과 겹친다 (${x},${y})`);
    this.lower[k] = this.t(piece); this.use[k] = "under";
  }
  /** 섬 안쪽 풀 칸(가장자리 아님)인가. */
  inner(x: number, y: number): boolean { const u = this.u(x, y); return u === "grass"; }

  // ───────────── 땅 ─────────────
  path(x: number, y: number): void {
    if (!this.in(x, y)) return;
    const k = this.k(x, y);
    if (this.use[k] !== "grass" && this.use[k] !== "path") return;
    this.lower[k] = this.t(`path-${1 + Math.floor(hash2(x, y, this.seed + 9) * 3)}`); this.use[k] = "path";
  }
  hpath(x0: number, x1: number, y: number): void { for (let x = Math.min(x0, x1); x <= Math.max(x0, x1); x++) this.path(x, y); }
  vpath(x: number, y0: number, y1: number): void { for (let y = Math.min(y0, y1); y <= Math.max(y0, y1); y++) this.path(x, y); }
  /** 테두리 있는 네모 땅(plaza·field). 안쪽 풀 칸에만 깐다. */
  patch(base: "plaza" | "field", r: Rect, use: Use, rim = true): boolean {
    for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) { const u = this.u(x, y); if (u === "path") continue; if (u !== "grass" || this.reserved[this.k(x, y)]) return false; }
    for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) {
      const kk = !rim ? "" : (y === r.y ? "n" : y === r.y + r.h - 1 ? "s" : "") + (x === r.x ? "w" : x === r.x + r.w - 1 ? "e" : "");
      this.setLower(x, y, kk ? `${base}-${kk}` : base, use);
    }
    this.zones.push({ name: base === "plaza" ? "광장" : "밭", use: base, rect: r });
    return true;
  }

  // ───────────── 물건 ─────────────
  kitOf(id: string): SkyKit {
    const kit = this.pal.kit(id);
    if (!kit) throw new Error(`하늘섬 칩셋에 키트 ${id} 가 없다`);
    return kit;
  }
  /** 발 줄(맨 아랫줄)은 ground 쓰임 위, 나머지 줄은 섬 칸(풀·가장자리) 위 — 하늘로 삐져나가지 않는다. 여백 칸에는 다른 물건이 없어야 한다. */
  canPlace(kit: SkyKit, x: number, y: number, margin: number, ground: readonly Use[] = ["grass"], body: readonly Use[] = ["grass", "edge"]): boolean {
    for (let yy = y - margin; yy < y + kit.height + margin; yy++) for (let xx = x - margin; xx < x + kit.width + margin; xx++) {
      const inside = xx >= x && yy >= y && xx < x + kit.width && yy < y + kit.height;
      if (!this.in(xx, yy)) { if (inside) return false; continue; }
      const k = this.k(xx, yy), u = this.use[k]!;
      if (inside) {
        const foot = yy === y + kit.height - 1;
        if (this.reserved[k]) return false;
        if (foot ? !ground.includes(u) : !(body.includes(u) || ground.includes(u))) return false;
        const row = kit.rows[yy - y];
        if (row && (row.tiles[xx - x] ?? -1) >= 0 && !ground.includes(u) && u !== "wall") return false;
      } else if (u === "bld" || u === "prop") return false;
    }
    return true;
  }
  stamp(kit: SkyKit, x: number, y: number, use: Use): void {
    kit.rows.forEach((row, r) => {
      for (let c = 0; c < kit.width; c++) {
        const X = x + c, Y = y + r;
        if (!this.in(X, Y)) continue;
        const k = this.k(X, Y), lo = row.tiles[c] ?? -1, up = row.upperTiles?.[c] ?? -1;
        if (use === "bld" || use === "prop") this.reserved[k] = true;
        if (lo < 0 && up < 0) continue;
        if (lo >= 0) this.lower[k] = lo;
        if (up >= 0) this.upper[k] = up;
        this.use[k] = use;
      }
    });
  }
  prop(id: string, x: number, y: number, margin = 1, ground: readonly Use[] = ["grass"], body?: readonly Use[]): boolean {
    const kit = this.pal.kit(id);
    if (!kit || !this.canPlace(kit, x, y, margin, ground, body)) return false;
    const decal = kit.rows.every((r) => [...r.tiles, ...(r.upperTiles ?? [])].every((t) => t < 0 || this.pal.pass(t) !== "block"));
    if (decal) {
      const before = kit.rows.map((_, r) => Array.from({ length: kit.width }, (_, c) => this.u(x + c, y + r)));
      this.stamp(kit, x, y, "prop");
      before.forEach((row, r) => row.forEach((u, c) => { if (u) this.use[this.k(x + c, y + r)] = u; }));
      this.reserve({ x, y, w: kit.width, h: kit.height });
    } else this.stamp(kit, x, y, "prop");
    this.props.push({ kit: id, x, y });
    return true;
  }
  /** 건물: 실제 문짝 열(doorCols)과 앞마당 열(forecourtCols)을 길로 깔고, 서·동·남 둘레 한 칸을 예약한다. */
  building(id: string, x: number, y: number, margin = 1): SkyBuilding | null {
    const kit = this.pal.kit(id);
    if (!kit) { this.notes.push(`${id} 키트가 없어 뺐다`); return null; }
    if (!this.canPlace(kit, x, y, margin, ["grass"], ["grass", "edge"])) return null;
    const ov = DOOR_OVERRIDE[id];
    const dCols = ov?.doorCols ?? kit.doorCols ?? (kit.door ? Array.from({ length: kit.door.w }, (_, i) => kit.door!.dx + i) : []);
    const fCols = ov?.forecourtCols ?? kit.forecourtCols ?? dCols;
    for (const dx of fCols) {
      const ax = x + dx, ay = y + kit.height;
      if (!this.inner(ax, ay) && this.u(ax, ay) !== "path") return null;
    }
    this.stamp(kit, x, y, "bld");
    const doors = dCols.map((dx) => ({ x: x + dx, y: y + kit.height - 1 }));
    const access = dCols.map((dx) => ({ x: x + dx, y: y + kit.height }));
    for (const dx of fCols) {
      const ax = x + dx, ay = y + kit.height;
      this.path(ax, ay);
      this.reserve({ x: ax, y: ay, w: 1, h: 2 });
    }
    for (const a of access) this.targets.push(a);
    this.reserve({ x: x - 1, y, w: 1, h: kit.height + 1 });
    this.reserve({ x: x + kit.width, y, w: 1, h: kit.height + 1 });
    this.reserve({ x: x - 1, y: y + kit.height, w: kit.width + 2, h: 1 });
    const b = { name: BUILDING_NAME[id] ?? id, kit: id, rect: { x, y, w: kit.width, h: kit.height }, doors, access };
    this.buildings.push(b);
    return b;
  }
  /** 잔교 끝 남쪽 순수 하늘 위에 비공정을 측면 계류한다(풀·섬·잔교 칸과 겹치지 않는다). */
  moorAirshipAtPierTip(id: string, pierX: number, pierY0: number, pierRows: number, midshipCol: number): boolean {
    const ship = this.pal.kit(id);
    if (!ship) return false;
    const shipX = pierX + 1 - midshipCol;
    const shipY = pierY0 + pierRows + 1;
    if (shipX < 0 || shipY < 0 || shipX + ship.width > this.W || shipY + ship.height > this.H) return false;
    for (let yy = shipY; yy < shipY + ship.height; yy++) {
      for (let xx = shipX; xx < shipX + ship.width; xx++) {
        if (this.u(xx, yy) !== "sky" || this.upper[this.k(xx, yy)]! >= 0 || this.reserved[this.k(xx, yy)]) return false;
      }
    }
    this.stamp(ship, shipX, shipY, "prop");
    this.props.push({ kit: id, x: shipX, y: shipY });
    this.zones.push({
      name: `${id.replace(/^si-(?:f18-veh-)?/, "")} 계류`,
      use: "airship",
      rect: { x: shipX, y: shipY, w: ship.width, h: ship.height },
    });
    return true;
  }
  /** 문 접근칸(및 쌍문 앞마당 열)에서 아래로 내려가 길망(path·plaza·deck)에 닿을 때까지 길을 낸다. */
  connect(b: SkyBuilding): void {
    const isNet = (x: number, y: number) => { const u = this.u(x, y); return u === "path" || u === "plaza" || u === "deck"; };
    const ov = DOOR_OVERRIDE[b.kit];
    const cols = ov?.forecourtCols ? ov.forecourtCols.map((dx) => ({ x: b.rect.x + dx, y: b.rect.y + b.rect.h })) : b.access;
    for (const a of cols) {
      let y = a.y + 1;
      if (isNet(a.x, y)) continue;
      for (let guard = 0; guard < this.H; guard++, y++) {
        const u = this.u(a.x, y);
        if (u !== "grass" && u !== "path") break;
        if (isNet(a.x, y)) break;
        this.path(a.x, y);
        if (isNet(a.x, y + 1) || isNet(a.x - 1, y) || isNet(a.x + 1, y)) break;
        let done = false;
        for (let dist = 2; dist <= 8 && !done; dist++) for (const dir of [-1, 1]) {
          const x = a.x + dir * dist;
          if (!isNet(x, y)) continue;
          let ok = true;
          for (let i = 1; i < dist; i++) { const uu = this.u(a.x + dir * i, y); if (uu !== "grass" && uu !== "path") ok = false; }
          if (ok) { for (let i = 1; i < dist; i++) this.path(a.x + dir * i, y); done = true; break; }
        }
        if (done) break;
      }
    }
  }

  // ───────────── 다리·잔교(모든 칸 예약 — 소품 덮어쓰기 원천 차단) ─────────────
  ropeH(x0: number, x1: number, y: number): void {
    this.setUpper(x0, y, "bridge-h-w", "bridge"); this.setUpper(x1, y, "bridge-h-e", "bridge");
    for (let x = x0 + 1; x < x1; x++) this.setUpper(x, y, "bridge-h", "bridge");
    this.reserve({ x: x0, y, w: x1 - x0 + 1, h: 1 });
    this.bridges.push({ kind: "rope", from: { x: x0, y }, to: { x: x1, y } }); this.targets.push({ x: x1, y });
  }
  ropeV(x: number, y0: number, y1: number): void {
    this.setUpper(x, y0, "bridge-v-n", "bridge"); this.setUpper(x, y1, "bridge-v-s", "bridge");
    for (let y = y0 + 1; y < y1; y++) this.setUpper(x, y, "bridge-v", "bridge");
    this.reserve({ x, y: y0, w: 1, h: y1 - y0 + 1 });
    this.bridges.push({ kind: "rope-v", from: { x, y: y0 }, to: { x, y: y1 } }); this.targets.push({ x, y: y1 });
  }
  stoneH(x0: number, x1: number, y: number): void {
    this.setUpper(x0, y, "sbridge-w", "bridge"); this.setUpper(x1, y, "sbridge-e", "bridge");
    for (let x = x0 + 1; x < x1; x++) this.setUpper(x, y, "sbridge", "bridge");
    this.reserve({ x: x0, y, w: x1 - x0 + 1, h: 1 });
    if (x1 - x0 >= 3) {
      this.setUpper(x0 + 1, y + 1, "sbridge-arch-w"); this.setUpper(x1 - 1, y + 1, "sbridge-arch-e");
      for (let x = x0 + 2; x < x1 - 1; x++) this.setUpper(x, y + 1, "sbridge-arch");
      this.reserve({ x: x0 + 1, y: y + 1, w: x1 - x0 - 1, h: 1 });
    }
    this.bridges.push({ kind: "stone", from: { x: x0, y }, to: { x: x1, y } }); this.targets.push({ x: x1, y });
  }
  /** 잔교: 섬 맨 아랫줄(y0)부터 rows 줄, 폭 3(x0..x0+2) + 맨 끝 아래 버팀. 모든 잔교·버팀 칸을 예약해 소품이 덮어쓰지 못하게 한다. */
  pier(x0: number, y0: number, rows: number): void {
    for (let r = 0; r < rows; r++) {
      const last = r === rows - 1;
      ["w", "c", "e"].forEach((p, i) => this.setUpper(x0 + i, y0 + r, `pier-${last ? (p === "c" ? "s" : `s${p}`) : p}`, "bridge"));
    }
    ["w", "c", "e"].forEach((p, i) => this.setUpper(x0 + i, y0 + rows, `pier-struts-${p}`, "bridge"));
    this.reserve({ x: x0, y: y0, w: 3, h: rows + 1 });
    this.bridges.push({ kind: "pier", from: { x: x0 + 1, y: y0 - 1 }, to: { x: x0 + 1, y: y0 + rows - 1 } });
    this.targets.push({ x: x0 + 1, y: y0 + rows - 1 });
  }

  // ───────────── 물 ─────────────
  stream(x: number, y0: number): boolean {
    let y = y0;
    while (this.in(x, y + 1) && (this.u(x, y + 1) === "grass" || this.u(x, y + 1) === "path" || this.u(x, y + 1) === "edge")) y++;
    if (this.u(x, y) !== "edge") return false;
    for (let yy = y0; yy < y; yy++) {
      const wasPath = this.u(x, yy) === "path";
      this.setLower(x, yy, "stream", "water");
      if (wasPath) { this.setUpper(x, yy, "bridge-h", "bridge"); this.reserve({ x, y: yy, w: 1, h: 1 }); }
    }
    this.setLower(x, y, "stream-lip", "water");
    let yy = y + 1;
    while (this.in(x, yy) && this.u(x, yy) === "under") { this.setUpper(x, yy, "falls-face"); yy++; }
    for (let i = 0; i < 2 && this.in(x, yy) && this.u(x, yy) === "sky"; i++, yy++) { this.setUpper(x, yy, "falls-air"); this.use[this.k(x, yy)] = "water"; }
    if (this.in(x, yy) && this.u(x, yy) === "sky") { this.setUpper(x, yy, "falls-mist"); this.use[this.k(x, yy)] = "water"; }
    this.zones.push({ name: "시내·폭포", use: "water", rect: { x, y: y0, w: 1, h: yy - y0 + 1 } });
    return true;
  }

  // ───────────── 바닥 변주·빈 땅 쓰임·하늘 ─────────────
  groundVariety(): void {
    const grass = this.t("grass"), gb = this.pal.tile("grass-b"), gf = this.pal.tile("grass-flower"), gfb = this.pal.tile("grass-flower-b");
    const shade = [this.pal.tile("grass-shade-a"), this.pal.tile("grass-shade-b")].filter((t) => t >= 0);
    const tuft = [this.pal.tile("grass-tuft-a"), this.pal.tile("grass-tuft-b")].filter((t) => t >= 0);
    const light = [gb, this.pal.tile("grass-b2"), this.pal.tile("grass-b3")].filter((t) => t >= 0);
    if (this.pal.tile("road") >= 0) {
      const paved = (x: number, y: number) => this.in(x, y) && (this.u(x, y) === "path" || this.u(x, y) === "plaza");
      for (let y = 0; y < this.H; y++) for (let x = 0; x < this.W; x++) {
        if (this.u(x, y) !== "path") continue;
        const sd = (paved(x, y - 1) ? "" : "n") + (paved(x, y + 1) ? "" : "s") + (paved(x - 1, y) ? "" : "w") + (paved(x + 1, y) ? "" : "e");
        const id = sd ? `road-${sd}` : hash2(x, y, this.seed + 27) < 0.3 ? "road-b" : "road";
        const t = this.pal.tile(id);
        if (t >= 0) this.lower[this.k(x, y)] = t;
      }
    }
    const sky = this.t("sky"), glint = this.pal.tile("sky-glint");
    for (let y = 0; y < this.H; y++) for (let x = 0; x < this.W; x++) {
      const k = this.k(x, y);
      if (this.use[k] === "grass" && this.lower[k] === grass) {
        const n = vnoise(x + 1000, y + 1000, 6, this.seed) * 0.8 + vnoise(x + 1000, y + 1000, 3, this.seed + 7) * 0.2;
        const dn = vnoise(x + 2000, y + 2000, 5, this.seed + 17) * 0.75 + vnoise(x + 2000, y + 2000, 2, this.seed + 19) * 0.25;
        const f = vnoise(x + 500, y + 500, 5, this.seed + 13);
        const h = hash2(x, y, this.seed + 23);
        if (shade.length && dn > 0.64 && h < 0.7) this.lower[k] = shade[Math.floor(hash2(x, y, this.seed + 24) * shade.length)]!;
        else if (light.length && n > 0.6 && h < 0.4) this.lower[k] = light[Math.floor(hash2(x, y, this.seed + 26) * light.length)]!;
        else if (tuft.length && h > 0.955) this.lower[k] = tuft[Math.floor(hash2(x, y, this.seed + 25) * tuft.length)]!;
        else if (gf >= 0 && f < 0.17 && hash2(x, y, this.seed + 3) < 0.5) this.lower[k] = hash2(x, y, this.seed + 4) < 0.5 || gfb < 0 ? gf : gfb;
      } else if (this.use[k] === "sky" && this.lower[k] === sky && glint >= 0 && hash2(x, y, this.seed + 21) < 0.025) this.lower[k] = glint;
    }
  }
  emptyBlock(x: number, y: number, w: number, h: number): boolean {
    for (let yy = y - 1; yy <= y + h; yy++) for (let xx = x - 1; xx <= x + w; xx++) {
      if (!this.in(xx, yy)) return false;
      const k = this.k(xx, yy), u = this.use[k]!;
      const inside = xx >= x && yy >= y && xx < x + w && yy < y + h;
      if (inside ? (u !== "grass" || this.reserved[k]) : (u === "bld" || u === "prop")) return false;
    }
    return true;
  }
  grove(
    rng: () => number,
    x: number,
    y: number,
    n: number,
    kinds: readonly string[] = ["si-f18-nat-golden-suntree", "si-f18-nat-azure-cloud-willow", "si-tree-big", "si-tree-round", "si-tree-blossom"],
  ): number {
    const offs = [[0, 0], [3, 1], [-3, 1], [1, 2], [4, -1], [-2, -1], [2, 1], [-2, 1]];
    let planted = 0;
    for (const [dx, dy] of offs) {
      if (planted >= n) break;
      const id = pick(rng, kinds);
      if (
        this.prop(id, x + dx!, y + dy!, 0)
        || (id.startsWith("si-f18-nat-") && this.prop("si-tree-big", x + dx!, y + dy!, 0))
        || this.prop("si-tree-round", x + dx!, y + dy!, 0)
      ) planted++;
    }
    for (const [dx, dy] of [[1, 3], [-1, 3], [3, 2], [2, 3], [-2, 2]]) {
      if (rng() < 0.5) this.prop(pick(rng, ["si-bush", "si-bush-flower", "si-tallgrass", "si-tree-young"]), x + dx!, y + dy!, 0);
    }
    return planted;
  }
  fillEmpty(rng: () => number, max: number, kinds: readonly ("grove" | "meadow" | "rocks" | "rest")[] = ["grove", "rest", "meadow", "rocks", "grove"]): number {
    const spots: SkyCell[] = [];
    for (let y = 1; y < this.H - 4; y++) for (let x = 1; x < this.W - 4; x++) spots.push({ x, y });
    for (let i = spots.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [spots[i], spots[j]] = [spots[j]!, spots[i]!]; }
    let n = 0;
    for (const size of [[6, 5], [4, 4]] as const) for (const { x, y } of spots) {
      if (n >= max) break;
      if (!this.emptyBlock(x, y, size[0], size[1])) continue;
      const kind = size[0] === 4 ? "grove" : kinds[n % kinds.length]!;
      if (kind === "grove") {
        if (!this.grove(rng, x + 1, y, size[0] === 4 ? 1 : ri(rng, 2, 3))) continue;
        this.zones.push({ name: "하늘 나무숲", use: "grove", rect: { x, y, w: size[0], h: size[1] } });
      } else if (kind === "meadow") {
        let k = 0;
        this.prop("si-f18-nat-starflower-planter", x + 1, y + 1, 0);
        for (let yy = y; yy < y + size[1]; yy++) for (let xx = x; xx < x + size[0]; xx++) {
          if (vnoise(xx + 300, yy + 300, 2, this.seed + n) > 0.48 && this.prop(pick(rng, ["si-flowers-a", "si-flowers-b", "si-tallgrass"]), xx, yy, 0)) k++;
        }
        if (k < 2) continue;
        this.prop(pick(rng, ["si-f18-prop-carrier-bird-coop", "si-beehive", "si-bush-flower"]), x + ri(rng, 1, size[0] - 2), y, 0);
        this.zones.push({ name: "별꽃 풀밭", use: "meadow", rect: { x, y, w: size[0], h: size[1] } });
      } else if (kind === "rest") {
        if (!this.prop("si-f18-prop-marble-wing-bench", x + 1, y + 3, 0) && !this.prop("si-bench", x + 2, y + 3, 0)) continue;
        this.grove(rng, x + 1, y, 1, ["si-f18-nat-azure-cloud-willow", "si-tree-blossom", "si-tree-round"]);
        this.prop("si-f18-prop-floating-lanterns", x + 4, y + 1, 0) || this.prop("si-flowers-a", x + 4, y + 3, 0);
        this.zones.push({ name: "날개 쉼터", use: "rest", rect: { x, y, w: size[0], h: size[1] } });
      } else {
        if (!this.prop("si-f18-prop-levitation-core-monolith", x + 1, y, 0) && !this.prop("si-f18-nat-floating-cairn-rocks", x + 1, y + 1, 0) && !this.prop("si-rock-big", x + 2, y + 1, 0)) continue;
        this.prop("si-crystal-cluster", x + 4, y + 2, 0); this.prop("si-crystal-small", x, y + 3, 0); this.prop("si-tallgrass", x + 4, y + 4, 0);
        this.zones.push({ name: "부유 마력석", use: "rocks", rect: { x, y, w: size[0], h: size[1] } });
      }
      n++;
    }
    return n;
  }
  emptyCount(): number {
    let n = 0;
    for (let y = 1; y < this.H - 5; y++) for (let x = 1; x < this.W - 6; x++) if (this.emptyBlock(x, y, 6, 5)) n++;
    return n;
  }
  edgeAccents(rng: () => number): void {
    for (let y = 1; y < this.H - 1; y++) for (let x = 1; x < this.W - 1; x++) {
      if (this.use[this.k(x, y)] !== "grass" || this.reserved[this.k(x, y)]) continue;
      const nearEdge = ["edge"].includes(this.u(x, y + 1) ?? "") || this.u(x - 1, y) === "edge" || this.u(x + 1, y) === "edge";
      if (!nearEdge || vnoise(x + 70, y + 70, 3, this.seed + 41) < 0.64 || hash2(x, y, this.seed + 42) < 0.38) continue;
      const k = rng();
      this.prop(k < 0.5 ? "si-tallgrass" : k < 0.8 ? pick(rng, ["si-flowers-a", "si-flowers-b"]) : "si-rock-small", x, y, 0);
    }
  }
  skyDecor(rng: () => number): void {
    const farFromLand = (r: Rect) => {
      for (let y = r.y - 2; y < r.y + r.h + 2; y++) for (let x = r.x - 2; x < r.x + r.w + 2; x++) {
        if (!this.in(x, y)) continue;
        if (this.use[this.k(x, y)] !== "sky" || this.reserved[this.k(x, y)]) return false;
      }
      return true;
    };
    let placed = 0;
    for (let tries = 0; tries < 300 && placed < Math.max(2, Math.floor(this.W * this.H / 300)); tries++) {
      const id = pick(rng, ["si-cloud-puff-s", "si-cloud-puff-m", "si-cloud-puff-m", "si-cloud-puff-l"]);
      const kit = this.pal.kit(id); if (!kit) continue;
      const x = ri(rng, 0, this.W - kit.width), y = ri(rng, 0, this.H - kit.height);
      if (!farFromLand({ x, y, w: kit.width, h: kit.height })) continue;
      this.stamp(kit, x, y, "prop"); this.props.push({ kit: id, x, y }); placed++;
    }
    const top = new Set([this.pal.tile("face-top"), this.pal.tile("face-top-b")]);
    for (let y = 0; y < this.H - 2; y++) for (let x = 0; x < this.W; x++) {
      const k = this.k(x, y);
      if (this.use[k] !== "under" || !top.has(this.lower[k]!) || this.upper[k]! >= 0 || this.reserved[k]) continue;
      const r = hash2(x, y, this.seed + 61);
      if (r < 0.05 && this.upper[this.k(x, y + 1)]! < 0 && !this.reserved[this.k(x, y + 1)] && (this.u(x, y + 1) === "under" || this.u(x, y + 1) === "sky")) {
        this.stamp(this.kitOf("si-roots-hang"), x, y, "under"); this.reserve({ x, y, w: 1, h: 2 }); this.props.push({ kit: "si-roots-hang", x, y });
      }
    }
  }
  spring(x: number, yMin: number, yMax = this.H - 4): boolean {
    for (let yy = yMax; yy >= yMin; yy--) {
      const kit = this.pal.kit("si-pond"); if (!kit || !this.canPlace(kit, x - 1, yy, 0)) continue;
      let y = yy + 2, ok = false;
      while (this.in(x, y)) { const u = this.u(x, y); if (u === "edge") { ok = true; break; } if (u !== "grass" && u !== "path") break; y++; }
      if (!ok || y - (yy + 2) > 4) continue;
      this.prop("si-pond", x - 1, yy, 0);
      return this.stream(x, yy + 2);
    }
    return false;
  }
  lampNear(x: number, y: number): boolean {
    for (const [dx, dy] of [[1, -1], [-1, -1], [1, 0], [-1, 0], [2, -1], [-2, -1]] as const) {
      if (this.prop("si-f18-prop-aether-streetlamp", x + dx, y + dy - 2, 0)) return true;
    }
    for (const [dx, dy] of [[1, -1], [-1, -1], [1, 0], [-1, 0], [2, -1], [-2, -1]] as const) {
      if (this.prop("si-lamppost", x + dx, y + dy - 1, 0)) return true;
    }
    return false;
  }
  fenceAround(r: Rect, gateX: number, gateSide: "n" | "s" = "n"): void {
    const top = r.y - 1, bot = r.y + r.h;
    for (let x = r.x - 1; x <= r.x + r.w; x++) {
      const id = x === r.x - 1 ? "si-fence-w" : x === r.x + r.w ? "si-fence-e" : "si-fence-h";
      if (!(x === gateX && gateSide === "n")) this.prop(id, x, top, 0, ["grass", "path", "edge"]);
      if (!(x === gateX && gateSide === "s")) this.prop(id, x, bot, 0, ["grass", "path", "edge"]);
    }
    for (let y = r.y; y < r.y + r.h; y++) { this.prop("si-fence-v", r.x - 1, y, 0, ["grass", "edge"]); this.prop("si-fence-v", r.x + r.w, y, 0, ["grass", "edge"]); }
  }

  // ───────────── 도달 ─────────────
  walk(x: number, y: number): boolean {
    if (!this.in(x, y)) return false;
    const k = this.k(x, y), up = this.upper[k]!;
    if (up >= 0) { const p = this.pal.pass(up); if (p !== "star") return p === "walk"; }
    return this.pal.pass(this.lower[k]!) === "walk";
  }
  reach(from: SkyCell): Set<number> {
    const seen = new Set<number>(); if (!this.walk(from.x, from.y)) return seen;
    seen.add(this.k(from.x, from.y)); const q: SkyCell[] = [from];
    while (q.length) {
      const c = q.pop()!;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = c.x + dx, ny = c.y + dy;
        if (!this.in(nx, ny) || seen.has(this.k(nx, ny)) || !this.walk(nx, ny)) continue;
        seen.add(this.k(nx, ny)); q.push({ x: nx, y: ny });
      }
    }
    return seen;
  }
}

// ═══════════════════════ 섬 모양 ═══════════════════════
function isleRects(rng: () => number, x: number, y: number, w: number, h: number, lobes = 2): Rect[] {
  const rs: Rect[] = [{ x, y, w, h }];
  const n = ri(rng, 0, lobes);
  for (let i = 0; i < n; i++) {
    const lw = ri(rng, 4, Math.max(4, Math.floor(w / 2))), lx = ri(rng, x + 2, Math.max(x + 2, x + w - lw - 2)), lh = 1;
    if (y - lh >= 1) rs.push({ x: lx, y: y - lh, w: lw, h: lh });
  }
  return rs;
}
function cutTop(r: Rect, side: "w" | "e", cw: number, ch: number): Rect[] {
  return side === "w"
    ? [{ x: r.x + cw, y: r.y, w: r.w - cw, h: r.h }, { x: r.x, y: r.y + ch, w: cw, h: r.h - ch }]
    : [{ x: r.x, y: r.y, w: r.w - cw, h: r.h }, { x: r.x + r.w - cw, y: r.y + ch, w: cw, h: r.h - ch }];
}

// ═══════════════════════ 마을 ═══════════════════════
function composeVillage(b: Board, rng: () => number): SkyCell {
  const { W, H } = b;
  const flip = rng() < 0.5;
  const bw = W >= 48 ? 12 : 11, gap = 4;
  const ah = Math.min(H - 12, 18 + ri(rng, 0, 1));
  const aw = W - 4 - bw - gap;
  const ax = flip ? 2 + bw + gap : 2, ay = 2;
  const pr = ay + 9;
  const body = cutTop({ x: ax, y: ay, w: aw, h: ah }, flip ? "e" : "w", 3, 2);
  b.island([...body, ...isleRects(rng, ax + 4, ay, aw - 8, ah, 2).slice(1)], "gs");
  const bx = flip ? 2 : ax + aw + gap, by = ay + 1, bh = 14;
  b.island([{ x: bx, y: by, w: bw, h: bh }], "gs");
  const px0 = ax + 1, px1 = ax + aw - 2;
  b.hpath(px0, px1, pr);
  b.zones.push({ name: "천공 큰길", use: "path", rect: { x: px0, y: pr, w: px1 - px0 + 1, h: 1 } });

  // 큰길 북쪽: 천공 왕국 건물 줄(베이커리·방직 공방·대성당/의사당/기관 공방, 실제 문짝 열에 맞춰 길 연결)
  const grandPool = W >= 48
    ? ["si-f18-bld-wind-crystal-cathedral", "si-f18-bld-aether-forge-smithy", "si-f18-bld-council-spire-hall"]
    : ["si-f18-bld-aether-forge-smithy", "si-f18-bld-sunstone-greenhouse"];
  const shopPool = ["si-f18-bld-cloudberry-bakery", "si-f18-bld-cloud-weaver-atelier"];
  if (rng() < 0.5) shopPool.reverse();
  const order = [shopPool[0]!, pick(rng, grandPool), shopPool[1]!];
  let x = px0 + 1 + (W >= 48 ? ri(rng, 0, 1) : 0);
  const placed: SkyBuilding[] = [];
  for (const id of order) {
    const kit = b.pal.kit(id); if (!kit) continue;
    let done = false;
    const lifts = kit.height >= 7 ? [0] : (rng() < 0.5 ? [1, 0] : [0, 1]);
    for (let dx = 0; dx < 4 && !done; dx++) for (const lift of lifts) {
      const top = pr - 1 - lift - kit.height;
      if (top < ay + 1 || done) continue;
      const bb = b.building(id, x + dx, top, 1);
      if (bb) { placed.push(bb); x = x + dx + kit.width + (W >= 48 ? 2 : 1); done = true; }
    }
    if (!done) b.notes.push(`${BUILDING_NAME[id] ?? id} 자리가 없어 뺐다`);
  }
  for (const bb of placed) b.connect(bb);

  for (const gx of [px1 - 4, px0 + 1, Math.floor((px0 + px1) / 2) - 2]) {
    b.prop("si-f18-nat-golden-suntree", gx, pr - 6, 0) || b.prop("si-f18-nat-azure-cloud-willow", gx, pr - 5, 0);
  }
  b.grove(rng, px0 + 2, ay + 1, 2, ["si-f18-nat-golden-suntree", "si-f18-nat-azure-cloud-willow", "si-tree-blossom", "si-tree-round"]);

  // 큰길 남쪽: 날개 분수·하늘과일 가판대 광장 + 울타리 밭 + 황금 태양수·샘 폭포
  const southTop = pr + 2;
  const pw = W >= 48 ? 11 : 9, ph = 5;
  const fw = 6, fh = 3;
  const plazaX = flip ? px1 - pw : px0 + 1;
  const fieldX = flip ? px0 + 1 : px1 - fw - 1;
  if (b.patch("plaza", { x: plazaX, y: southTop, w: pw, h: ph }, "plaza", false)) {
    const cxp = plazaX + Math.floor(pw / 2);
    b.vpath(cxp, pr + 1, southTop - 1);
    const ftnX = flip ? plazaX : plazaX + pw - 4;
    const stallX = flip ? plazaX + pw - 4 : plazaX;
    b.prop("si-f18-prop-winged-fountain", ftnX, southTop, 0, ["plaza"], ["plaza"]);
    b.prop("si-f18-prop-skyfruit-stall", stallX, southTop, 0, ["plaza"], ["plaza"]);
    b.prop("si-f18-prop-marble-wing-bench", stallX, southTop + 3, 0, ["plaza"], ["plaza"]);
    b.prop("si-f18-nat-starflower-planter", flip ? plazaX : plazaX + pw - 3, southTop + 4, 0, ["plaza", "grass"], ["plaza", "grass"]);
    b.lampNear(cxp, southTop);
  } else b.notes.push("광장 자리가 없어 뺐다");

  const field = { x: fieldX, y: southTop + 1, w: fw, h: fh };
  if (b.patch("field", field, "field")) {
    const gateX = field.x + Math.floor(fw / 2);
    for (let yy = field.y; yy < field.y + fh; yy++) for (let xx = field.x; xx < field.x + fw; xx++) {
      if (xx === gateX && yy === field.y) continue;
      b.prop(["si-crop-wheat", "si-crop-cabbage", "si-crop-sprout"][(yy - field.y) % 3]!, xx, yy, 0, ["field"], ["field"]);
    }
    b.fenceAround(field, gateX);
    b.vpath(gateX, pr + 1, field.y - 1);
  }

  const gapL = flip ? field.x + fw + 2 : plazaX + pw + 1;
  const gapR = flip ? plazaX - 1 : field.x - 2;
  const midX = Math.floor((gapL + gapR) / 2);
  b.spring(midX, southTop + 3);
  b.prop("si-f18-nat-golden-suntree", gapL, southTop - 1, 0) || b.prop("si-f18-nat-golden-suntree", gapL, southTop, 0);
  b.prop("si-f18-nat-azure-cloud-willow", gapR - 3, southTop - 1, 0) || b.prop("si-f18-nat-azure-cloud-willow", gapL + 4, southTop, 0);
  b.prop("si-f18-prop-cloudwool-cart", gapR - 2, southTop + 4, 0) || b.prop("si-haybale", gapL, southTop + 4, 0);

  // 옆 별자리 관측 섬: 밧줄 다리 + 천문 별자리 관측 돔(7×6, 중앙 문 dx=3) + 황금 해시계·날개 벤치
  const aEdgeX = flip ? ax : ax + aw - 1, bEdgeX = flip ? bx + bw - 1 : bx;
  b.ropeH(Math.min(aEdgeX, bEdgeX), Math.max(aEdgeX, bEdgeX), pr);
  b.hpath(bx + 1, bx + bw - 2, pr);
  const obsKit = b.kitOf("si-f18-bld-celestial-observatory");
  const tx = bx + Math.floor((bw - obsKit.width) / 2);
  const tw = b.building("si-f18-bld-celestial-observatory", tx, pr - 1 - obsKit.height, 1)
    ?? b.building("si-observatory", bx + Math.floor((bw - 5) / 2), pr - 7, 1);
  if (tw) b.connect(tw); else b.notes.push("관측 섬 건물 자리가 없다");
  b.lampNear(flip ? bx + bw - 2 : bx + 1, pr);
  b.prop("si-f18-prop-celestial-sundial", bx + 1, pr + 1, 0);
  b.prop("si-f18-prop-marble-wing-bench", bx + bw - 4, pr + 2, 0) || b.prop("si-bench", bx + bw - 3, pr + 2, 0);
  b.prop("si-f18-prop-feather-banner-pole", flip ? ax + 1 : ax + aw - 3, pr - 4, 0) || b.prop("si-signpost", flip ? ax + 1 : ax + aw - 2, pr - 2, 0);
  b.lampNear(flip ? ax + 2 : ax + aw - 3, pr);
  if (placed[0]) b.lampNear(placed[0].access[0]!.x, pr);
  b.fillEmpty(rng, 8);
  b.edgeAccents(rng);
  return { x: px0 + 2, y: pr };
}

// ═══════════════════════ 신전 ═══════════════════════
function composeShrine(b: Board, rng: () => number): SkyCell {
  const { W, H } = b;
  const side: "w" | "e" = rng() < 0.5 ? "w" : "e";
  const sw = Math.min(W - 22, 24), sh = 17;
  const ow = 9, oh = 8, sgap = 4;
  const sx = side === "w" ? Math.max(1 + ow + sgap, Math.floor((W - sw) / 2)) : Math.min(W - 2 - ow - sgap - sw, Math.floor((W - sw) / 2));
  const sy = 2;
  const cx = sx + Math.floor(sw / 2);
  b.island(cutTop({ x: sx, y: sy, w: sw, h: sh }, side === "w" ? "e" : "w", 3, 2), "gs", [cx]);
  const gw = 13, gh = 7, gx = cx - Math.floor(gw / 2), gy = sy + sh + 8;
  if (gy + gh + 4 > H) throw new Error("신전 맵이 낮다 — 높이를 늘린다");
  b.island([{ x: gx, y: gy, w: gw, h: gh }], "gs", [cx - 3, cx + 3]);

  const shrineId = rng() < 0.65 ? "si-f18-bld-wind-crystal-cathedral" : "si-f18-bld-ancient-sky-shrine";
  const shrineKit = b.kitOf(shrineId);
  const shrine = b.building(shrineId, cx - Math.floor(shrineKit.width / 2), sy + 1, 1);
  if (!shrine) throw new Error("신전 자리가 없다");
  const a0 = shrine.access[0]!;
  const pw = shrine.access.length === 2 ? 12 : 11, ph = 4;
  const savedRes = shrine.access.map((ac) => { const idx = b.k(ac.x, ac.y + 1); const old = b.reserved[idx]!; b.reserved[idx] = false; return [idx, old] as const; });
  const px = a0.x - 5;
  if (!b.patch("plaza", { x: px, y: a0.y + 1, w: pw, h: ph }, "plaza")) b.notes.push("신전 앞 광장 자리가 없다");
  for (const [idx, old] of savedRes) b.reserved[idx] = old;

  b.vpath(a0.x, a0.y + ph + 1, sy + sh - 2);
  if (shrine.access[1]) b.vpath(shrine.access[1].x, a0.y + ph + 1, sy + sh - 2);
  b.zones.push({ name: "참배길", use: "path", rect: { x: a0.x, y: a0.y + ph + 1, w: shrine.access.length, h: sy + sh - 2 - (a0.y + ph) } });

  const by = a0.y + 2;
  const oy = by - 3;
  const ox = side === "w" ? sx - sgap - ow : sx + sw + sgap;
  b.island([{ x: ox, y: oy, w: ow, h: oh }], "gs");
  b.stoneH(side === "w" ? ox + ow - 1 : sx + sw - 1, side === "w" ? sx : ox, by);
  b.hpath(side === "w" ? sx + 1 : px + pw, side === "w" ? px - 1 : sx + sw - 2, by);

  b.prop("si-f18-prop-winged-fountain", px + 1, a0.y + 1, 0, ["plaza"], ["plaza"])
    || b.prop("si-f18-prop-levitation-core-monolith", px + 1, a0.y + 1, 0, ["plaza"], ["plaza"]);
  b.prop("si-f18-prop-levitation-core-monolith", px + pw - 4, a0.y + 1, 0, ["plaza"], ["plaza"])
    || b.prop("si-f18-prop-wind-organ-pipes", px + pw - 4, a0.y + 1, 0, ["plaza"], ["plaza"]);
  b.prop("si-f18-prop-feather-banner-pole", shrine.rect.x - 3, shrine.rect.y + shrine.rect.h - 4, 0);
  b.prop("si-f18-prop-feather-banner-pole", shrine.rect.x + shrine.rect.w + 1, shrine.rect.y + shrine.rect.h - 4, 0);

  const py = a0.y + ph + 1;
  b.prop("si-f18-prop-aether-streetlamp", a0.x - 2, py - 1, 0) || b.prop("si-stele", a0.x - 1, py, 0);
  b.prop("si-f18-prop-aether-streetlamp", a0.x + 3, py - 1, 0) || b.prop("si-stele", a0.x + 2, py, 0);
  b.spring(side === "w" ? sx + sw - 4 : sx + 3, a0.y + 4);
  b.grove(rng, sx + 2, sy + 1, 2, ["si-f18-nat-golden-suntree", "si-f18-nat-azure-cloud-willow", "si-tree-blossom"]);
  b.grove(rng, sx + sw - 6, sy + 2, 2, ["si-f18-nat-azure-cloud-willow", "si-f18-nat-golden-suntree", "si-tree-blossom"]);

  b.ropeV(a0.x, sy + sh - 1, gy);
  b.vpath(a0.x, gy + 1, gy + gh - 2);
  b.prop("si-f18-prop-rune-teleport-pad", gx + 1, gy + 2, 0);
  b.prop("si-f18-prop-windchime-arch", gx + gw - 4, gy + 2, 0) || b.prop("si-f18-nat-starflower-planter", gx + gw - 4, gy + 3, 0);
  b.lampNear(a0.x, gy + 2);

  b.hpath(side === "w" ? ox + 2 : ox + 1, side === "w" ? ox + ow - 2 : ox + ow - 3, by);
  b.prop("si-f18-prop-celestial-sundial", ox + 3, by - 3, 0) || b.prop("si-birdbath", ox + 4, by - 2, 0);
  b.prop("si-f18-prop-marble-wing-bench", ox + 3, by + 2, 0) || b.prop("si-bench", ox + 3, by + 2, 0);
  b.prop("si-f18-nat-starflower-planter", side === "w" ? ox + 1 : ox + ow - 4, by + 2, 0);
  b.fillEmpty(rng, 4, ["grove", "rest", "meadow"]);
  b.edgeAccents(rng);
  return { x: a0.x, y: gy + gh - 2 };
}

// ═══════════════════════ 부두 ═══════════════════════
function composeDock(b: Board, rng: () => number): SkyCell {
  const { W, H } = b;
  const east = rng() < 0.5;
  const ww = W >= 53 ? 15 : 13, wh = 13, gap = 4;
  const aw = Math.min(30, W - ww - gap - 5), ah = 14;
  if (ah + 14 > H) throw new Error("부두 맵이 낮다 — 높이를 늘린다");
  const wx = east ? 2 : 2 + aw + gap, wy = 2;
  const ax = east ? wx + ww + gap : 2, ay = 2;

  // 본섬 동·서 잔교 2곳(기함 갈레온 · 쾌속선) 자리 밑면만 얕게(2줄) 깎고 가운데는 웅장한 바위 기둥을 살린다.
  const pierMainX = east ? ax + aw - 6 : ax + 3;
  const pierSkiffX = east ? ax + 2 : ax + aw - 5;
  const mainShallow: number[] = [];
  for (let dx = -3; dx <= 6; dx++) mainShallow.push(pierMainX + dx);
  for (let dx = -2; dx <= 4; dx++) mainShallow.push(pierSkiffX + dx);
  b.island([...cutTop({ x: ax, y: ay, w: aw, h: ah }, east ? "w" : "e", 3, 2)], "gs", mainShallow);

  const pr = ay + 8;
  const bottomY = ay + ah - 1;
  b.hpath(ax + 1, ax + aw - 2, pr);
  b.zones.push({ name: "비공정 항구 큰길", use: "path", rect: { x: ax + 1, y: pr, w: aw - 2, h: 1 } });

  // 항로 유도 에테르 등대(5×7, 중앙 문 dx=2) + 비공정 중앙 계류 터미널(9×6, 쌍문 dx=3·5 + 3칸 포석 앞마당)
  const lh = b.kitOf("si-f18-bld-aether-lighthouse"), dh = b.kitOf("si-f18-bld-skyship-dockhouse");
  const lhx = east ? ax + aw - lh.width - 1 : ax + 1;
  const light = b.building("si-f18-bld-aether-lighthouse", lhx, pr - 1 - lh.height, 1);
  const dhx = east ? lhx - 2 - dh.width : lhx + lh.width + 2;
  const dock = b.building("si-f18-bld-skyship-dockhouse", dhx, pr - 1 - dh.height, 1);
  for (const bb of [dock, light]) if (bb) b.connect(bb);
  if (!light || !dock) b.notes.push("등대·터미널 자리가 모자라다");

  // 터미널 반대쪽 북쪽 녹지: 황금 태양수(4×5) + 풍력 회전 탑(3×5)
  const greenX = east ? ax + 1 : dhx + dh.width + 2;
  b.prop("si-f18-nat-golden-suntree", greenX, pr - 6, 0) || b.prop("si-f18-nat-azure-cloud-willow", greenX, pr - 5, 0);
  b.prop("si-f18-str-wind-vane-pylon", east ? greenX + 5 : ax + aw - 4, ay + 2, 0);

  // 제1잔교(기함 부두): 잔교 끝 남쪽 하늘에 왕립 기함 비공정 갈레온(8×4) 중앙 선체(col=3) 정렬 계류
  const mainPierRows = 5;
  b.vpath(pierMainX + 1, pr + 1, bottomY - 1);
  b.pier(pierMainX, bottomY, mainPierRows);
  if (!b.moorAirshipAtPierTip("si-f18-veh-royal-sky-galleon", pierMainX, bottomY, mainPierRows, 3)) {
    b.notes.push("왕립 기함 갈레온 계류 자리가 부족하다");
  }
  // 계류 말뚝·밧줄은 잔교 위가 아닌 잔교 머리 옆 풀밭에만 놓는다(잔교 외곽 난간 보존)
  b.prop("si-ropecoil", east ? pierMainX - 1 : pierMainX + 3, bottomY - 1, 0);
  b.prop("si-f18-prop-windsock-mast", east ? pierMainX + 3 : pierMainX - 2, bottomY - 4, 0)
    || b.prop("si-windsock", east ? pierMainX + 3 : pierMainX - 1, bottomY - 2, 0);

  // 제2잔교(정찰 부두): 반대편 잔교 끝 남쪽 하늘에 고속 정찰 비공정 쾌속선(5×3) 조종석 중앙(col=2) 정렬 계류
  const skiffPierRows = 4;
  b.vpath(pierSkiffX + 1, pr + 1, bottomY - 1);
  b.pier(pierSkiffX, bottomY, skiffPierRows);
  if (!b.moorAirshipAtPierTip("si-f18-veh-cloud-cutter-skiff", pierSkiffX, bottomY, skiffPierRows, 2)) {
    b.notes.push("구름 쾌속선 계류 자리가 부족하다");
  }
  b.prop("si-bollard", east ? pierSkiffX + 3 : pierSkiffX - 1, bottomY - 1, 0);

  // 본섬 남쪽 중앙: 탑승·화물 광장(시간표 게시판·대닻 기념비·황동 볼라드) + 하늘빛 구름버들
  const spanL = Math.min(pierMainX, pierSkiffX) + 4;
  const spanR = Math.max(pierMainX, pierSkiffX) - 2;
  const yw = Math.min(11, spanR - spanL - 4);
  const yx = east ? spanR - yw : spanL + 4;
  const yy = pr + 1;
  if (yw >= 8 && b.patch("plaza", { x: yx, y: yy, w: yw, h: 3 }, "plaza", false)) {
    b.zones.push({ name: "탑승·화물 광장", use: "yard", rect: { x: yx, y: yy, w: yw, h: 3 } });
    b.prop("si-f18-prop-skymap-board", yx, yy, 0, ["plaza"], ["plaza"]);
    b.prop("si-f18-prop-sky-anchor-monument", yx + yw - 3, yy, 0, ["plaza"], ["plaza"]);
    b.prop("si-f18-prop-brass-mooring-bollard", yx + Math.floor(yw / 2) - 1, yy + 1, 0, ["plaza"], ["plaza"]);
  }
  b.prop("si-f18-nat-azure-cloud-willow", east ? spanL : spanR - 3, pr + 1, 0)
    || b.prop("si-f18-prop-cloudwool-cart", east ? spanL : spanR - 2, pr + 2, 0);

  // 주점·화물창고 섬: 밧줄 다리 + 선원 주점 순풍정(7×5, 중앙 문 dx=3) + 화물 잔교 끝 열기구 화물 운반선(6×4) 중앙(col=2) 계류
  const cargoPierX = wx + Math.floor((ww - 3) / 2);
  const wShallow = Array.from({ length: ww }, (_, i) => wx + i);
  b.island([{ x: wx, y: wy, w: ww, h: wh }], "gs", wShallow);
  const wBottomY = wy + wh - 1;
  const landing = east ? wx + ww - 1 : wx;
  b.ropeH(east ? landing : ax + aw - 1, east ? ax : landing, pr);

  const tavKit = b.kitOf("si-f18-bld-skypirate-tavern");
  const tavX = east ? wx + 1 : wx + ww - 1 - tavKit.width;
  const tavern = b.building("si-f18-bld-skypirate-tavern", tavX, pr - 1 - tavKit.height, 0)
    ?? b.building("si-cottage-blue", east ? wx + 1 : wx + ww - 6, pr - 6, 0);
  if (tavern) {
    const door = tavern.access[0]!;
    b.hpath(Math.min(door.x, east ? landing - 1 : landing + 1), Math.max(door.x, east ? landing - 1 : landing + 1), pr);
    b.connect(tavern);
  } else b.notes.push("주점 섬 건물 자리가 없다");

  b.hpath(Math.min(cargoPierX + 1, east ? landing - 1 : landing + 1), Math.max(cargoPierX + 1, east ? landing - 1 : landing + 1), pr);
  b.vpath(cargoPierX + 1, pr + 1, wBottomY - 1);
  const cargoPierRows = 4;
  b.pier(cargoPierX, wBottomY, cargoPierRows);
  if (!b.moorAirshipAtPierTip("si-f18-veh-balloon-cargo-barge", cargoPierX, wBottomY, cargoPierRows, 2)) {
    b.notes.push("열기구 화물 운반선 계류 자리가 부족하다");
  }
  b.prop("si-ropecoil", cargoPierX - 1, wBottomY - 1, 0);
  b.prop("si-f18-prop-cloudwool-cart", east ? wx + 1 : wx + ww - 4, pr + 1, 0);
  b.prop("si-f18-nat-starflower-planter", east ? wx + ww - 4 : wx + 1, pr + 1, 0);
  if (ww >= 15) {
    b.prop("si-f18-prop-skyfruit-stall", east ? wx + ww - 5 : wx + 1, pr - 4, 0)
      || b.prop("si-f18-prop-floating-lanterns", east ? wx + ww - 3 : wx + 1, pr - 4, 0);
  }
  b.lampNear(east ? landing - 1 : landing + 1, pr);
  b.lampNear(east ? ax + 1 : ax + aw - 2, pr);
  b.fillEmpty(rng, 5, ["grove", "rest", "rocks"]);
  b.edgeAccents(rng);
  return { x: ax + Math.floor(aw / 2), y: pr };
}

// ═══════════════════════ 섬 사슬 ═══════════════════════
function composeArchipelago(b: Board, rng: () => number): SkyCell {
  const { W, H } = b;
  const A = { x: 2, y: 2, w: 19 + ri(rng, 0, 2), h: 12 };
  const Bx = A.x + A.w + 4 + ri(rng, 0, 1);
  const B = { x: Bx, y: 2, w: W - 2 - Bx, h: 12 };
  const C = { x: 2 + ri(rng, 0, 1), y: A.y + A.h + 7, w: 19, h: 12 };
  const Dx = C.x + C.w + 5;
  const D = { x: Dx, y: B.y + B.h + 7, w: W - 2 - Dx, h: 12 };
  if (B.w < 16 || D.w < 16) throw new Error("섬 사슬 맵이 좁다 — 폭을 늘린다");
  if (D.y + D.h + 5 > H || C.y + C.h + 5 > H) throw new Error("섬 사슬 맵이 낮다 — 높이를 늘린다");
  const rab = A.y + 8;
  const cr = D.y + 8;
  const xac = Math.max(A.x + 3, Math.min(A.x + A.w - 4, C.x + 4 + ri(rng, 0, 4)));
  const xbd = Math.max(Math.max(B.x, D.x) + 3, Math.min(Math.min(B.x + B.w, D.x + D.w) - 4, D.x + D.w - 6 - ri(rng, 0, 3)));
  const aShallow = Array.from({ length: A.w }, (_, i) => A.x + i);
  const bShallow = Array.from({ length: B.w }, (_, i) => B.x + i);
  const cShallow = Array.from({ length: C.w }, (_, i) => C.x + i);
  const dShallow = Array.from({ length: D.w }, (_, i) => D.x + i);
  b.island(cutTop(A, "w", 3, 2), "gs", aShallow);
  b.island(cutTop(B, "e", 3, 2), "gs", bShallow);
  b.island([C], "gs", cShallow);
  b.island(cutTop(D, "e", 2, 1), "gs", dShallow);

  b.hpath(A.x + 1, A.x + A.w - 1, rab); b.hpath(B.x, B.x + B.w - 2, rab);
  b.ropeH(A.x + A.w - 1, B.x, rab);
  b.vpath(xac, rab + 1, A.y + A.h - 2); b.ropeV(xac, A.y + A.h - 1, C.y); b.vpath(xac, C.y + 1, cr);
  b.vpath(xbd, rab + 1, B.y + B.h - 2); b.ropeV(xbd, B.y + B.h - 1, D.y); b.vpath(xbd, D.y + 1, cr);
  b.hpath(C.x + 1, C.x + C.w - 1, cr); b.hpath(D.x, D.x + D.w - 2, cr);
  b.stoneH(C.x + C.w - 1, D.x, cr);
  for (const [x, y] of [[xac, C.y + 1], [xac, C.y + 2], [xbd, D.y + 1], [xbd, D.y + 2], [A.x + A.w - 2, rab], [B.x + 1, rab]] as const) {
    b.reserve({ x, y, w: 1, h: 1 });
  }

  const aHomes = rng() < 0.5
    ? ["si-f18-bld-cloudberry-bakery", "si-f18-bld-cloud-weaver-atelier"]
    : ["si-f18-bld-cloud-weaver-atelier", "si-f18-bld-skyknight-barracks"];
  let hx = A.x + 2;
  for (const id of aHomes) {
    const kit = b.kitOf(id);
    for (let dx = 0; dx < 5; dx++) {
      const bb = b.building(id, hx + dx, rab - 1 - (rng() < 0.4 ? 1 : 0) - kit.height, 1)
        ?? b.building(id, hx + dx, rab - 1 - kit.height, 1);
      if (bb) { b.connect(bb); hx = hx + dx + kit.width + 2; break; }
    }
  }
  b.lampNear(A.x + A.w - 3, rab);

  const bBldId = rng() < 0.6 ? "si-f18-bld-aether-forge-smithy" : "si-f18-bld-sunstone-greenhouse";
  const bKit = b.kitOf(bBldId);
  const mill = b.building(bBldId, B.x + 2, rab - 1 - bKit.height, 1);
  if (mill) b.connect(mill);
  const fw = Math.min(6, B.w - 13), field = { x: B.x + 10, y: B.y + 3, w: fw, h: 3 };
  if (fw >= 4 && b.patch("field", field, "field")) {
    const gateX = field.x + Math.floor(fw / 2);
    for (let yy = field.y; yy < field.y + field.h; yy++) for (let xx = field.x; xx < field.x + fw; xx++) {
      b.prop(yy === field.y + 1 ? "si-crop-cabbage" : "si-crop-wheat", xx, yy, 0, ["field"], ["field"]);
    }
    b.fenceAround(field, gateX, "s");
    b.vpath(gateX, field.y + field.h, rab - 1);
    b.prop("si-f18-prop-cloudwool-cart", field.x, rab + 1, 0) || b.prop("si-haybale", field.x, rab + 1, 0);
  }
  b.lampNear(B.x + 1, rab);

  const left = xac > C.x + C.w / 2;
  const mx = left ? C.x + 1 : C.x + C.w - 10;
  if (b.patch("plaza", { x: mx, y: cr - 5, w: 9, h: 4 }, "plaza", false)) {
    b.vpath(mx + 4, cr - 1, cr - 1);
    b.prop("si-f18-prop-winged-fountain", left ? mx : mx + 5, cr - 5, 0, ["plaza"], ["plaza"]);
    b.prop("si-f18-prop-skyfruit-stall", left ? mx + 5 : mx, cr - 5, 0, ["plaza"], ["plaza"]);
    b.zones.push({ name: "하늘 장터", use: "market", rect: { x: mx, y: cr - 5, w: 9, h: 4 } });
  }
  b.prop("si-f18-prop-marble-wing-bench", left ? C.x + C.w - 5 : C.x + 2, cr + 1, 0)
    || b.prop("si-bench", left ? C.x + C.w - 4 : C.x + 2, cr + 1, 0);
  b.lampNear(C.x + C.w - 2, cr);

  const obsKit = b.kitOf("si-f18-bld-celestial-observatory");
  const obsX = xbd < D.x + D.w / 2 ? D.x + D.w - 2 - obsKit.width : D.x + 2;
  const obs = b.building("si-f18-bld-celestial-observatory", obsX, cr - 1 - obsKit.height, 1)
    ?? b.building("si-observatory", obsX, cr - 7, 1);
  if (obs) b.connect(obs);
  const padX = xbd < D.x + D.w / 2 ? D.x + 1 : D.x + D.w - 4;
  b.prop("si-f18-prop-rune-teleport-pad", padX, cr - 4, 0);
  b.prop("si-f18-prop-celestial-sundial", padX, cr + 1, 0)
    || b.prop("si-f18-prop-levitation-core-monolith", padX, cr - 4, 0);
  b.lampNear(D.x + 1, cr);
  b.fillEmpty(rng, 8, ["grove", "rest", "meadow", "rocks"]);
  b.edgeAccents(rng);
  return { x: A.x + 3, y: rab };
}

// ═══════════════════════ 실내 방 ═══════════════════════
type Furn = (b: Board, x0: number, y0: number, w: number, h: number, ex: number, wallRows: number, rng: () => number) => void;
const F: readonly Use[] = ["floor"], FW: readonly Use[] = ["floor", "wall"];

/** 4×4 바닥 키트를 4배수 폭·높이 방 마루에 온전한 단위로 타일링한다. */
function tileRoomFloorWithKit(b: Board, kitId: string, x0: number, y0: number, w: number, h: number): void {
  const kit = b.pal.kit(kitId);
  if (!kit || w % kit.width !== 0 || h % kit.height !== 0) return;
  for (let dy = 0; dy < h; dy++) {
    const row = kit.rows[dy % kit.height]!;
    for (let dx = 0; dx < w; dx++) {
      const t = row.tiles[dx % kit.width] ?? -1;
      if (t >= 0) { b.lower[b.k(x0 + dx, y0 + dy)] = t; b.use[b.k(x0 + dx, y0 + dy)] = "floor"; }
    }
  }
}

/** 4×3 내벽 키트를 4배수 폭(`w % 4 === 0`) 북벽에만 온전한 베이 단위로 타일링한다(잘린 벽 조각 원천 금지). */
function tileNorthWallWithKit(b: Board, kitId: string, x0: number, y0: number, w: number): boolean {
  const kit = b.pal.kit(kitId);
  if (!kit || kit.height !== 3 || y0 < 3 || w % kit.width !== 0) return false;
  for (let ry = 0; ry < 3; ry++) {
    const row = kit.rows[ry]!;
    for (let dx = 0; dx < w; dx++) {
      const t = row.tiles[dx % kit.width] ?? -1;
      if (t >= 0) { b.lower[b.k(x0 + dx, y0 - 3 + ry)] = t; b.use[b.k(x0 + dx, y0 - 3 + ry)] = "wall"; }
    }
  }
  return true;
}

const ROOM: Readonly<Record<SkyRoomStyle, { minW: number; minH: number; floor: string; wall: string; wallKit?: string; floorKit?: string; win: [string, string | null][]; furn: Furn }>> = {
  cottage: {
    minW: 9, minH: 7, floor: "floor-wood", wall: "plaster",
    win: [["wall-plaster-win", "wall-plaster-low-win"], ["wall-plaster-win", "wall-plaster-low-win"]],
    furn: (b, x0, y0, w, h, _ex, wallRows, rng) => {
      if (wallRows >= 3) b.prop("si-f18-in-wall-wind-compass", x0 + 5, y0 - 3, 0, FW, FW);
      b.prop("si-f18-in-clouddown-canopy-bed", x0, y0 - 1, 0, F, FW)
        || b.prop("si-bed", x0, y0 - 1, 0, F, FW);
      b.prop("si-hearth", x0 + w - 4, y0 - 1, 0, F, FW);
      b.prop("si-f18-in-winged-sky-chest", x0 + w - 2, y0 - 1, 0, F, FW)
        || b.prop("si-wardrobe", x0 + w - 2, y0 - 1, 0, F, FW);
      b.prop("si-f18-in-cloud-porcelain-teaset", x0 + w - 3, y0 + 2, 0, F, F)
        || b.prop("si-table", x0 + w - 3, y0 + 3, 0, F, F);
      if (rng() < 0.5) {
        b.prop("si-f18-in-skytavern-brass-bar", x0, y0 + h - 3, 0, F, F)
          || b.prop("si-f18-in-skysilk-woven-rug", x0, y0 + 3, 0, F, F);
      } else {
        b.prop("si-f18-in-skysilk-woven-rug", x0, y0 + 3, 0, F, F);
        b.prop("si-f18-in-floating-orb-lamp", x0, y0 + h - 3, 0, F, F);
      }
      b.prop("si-plant", x0 + w - 1, y0 + h - 1, 0, F);
    },
  },
  shrine: {
    minW: 11, minH: 10, floor: "floor-mosaic", wall: "stone",
    wallKit: "si-f18-in-marble-gold-wall",
    floorKit: "si-f18-ter-sanctum-mosaic",
    win: [["wall-stone-arch", null], ["banner-wall", null], ["wall-stone-arch", null]],
    furn: (b, x0, y0, w, h, ex, wallRows) => {
      // 4×3 백옥 금장 내벽은 2칸마다 아치 창(dx=0..1, 2..3, 4..5 …)이고 홀수→짝수 경계가 기둥이다 — 아치 정중앙(짝수 dx)에만 2×2 문장을 대칭으로 건다.
      if (wallRows >= 3 && w % 4 === 0) {
        if (w >= 16) {
          b.prop("si-f18-in-wall-winged-crest", x0 + 4, y0 - 3, 0, FW, FW);   // dx = 4..5 (3번째 아치 정중앙, 좌벽에서 4칸)
          b.prop("si-f18-in-wall-winged-crest", x0 + 10, y0 - 3, 0, FW, FW);  // dx = 10..11 (6번째 아치 정중앙, 우벽에서 4칸)
        } else {
          b.prop("si-f18-in-wall-winged-crest", x0 + 4, y0 - 3, 0, FW, FW);
        }
      }
      // 정면 중앙(출구 열 ex 기준): 대신관 황금 날개 보좌(3×3) + 바람의 성전 독서 제단(3×3)
      b.prop("si-f18-in-sun-hierophant-throne", ex - 1, y0 - 1, 0, F, FW)
        || b.prop("si-altar", ex - 1, y0 - 1, 0, F, FW);
      let rugStart = y0 + 2;
      if (h >= 12) {
        if (b.prop("si-f18-in-winged-lectern-altar", ex - 1, y0 + 3, 0, F, F)) rugStart = y0 + 6;
      } else {
        b.prop("si-offering", ex, y0 + 2, 0, F);
        rugStart = y0 + 3;
      }
      const rug = b.kitOf("si-rug-long");
      for (let y = rugStart; y + 1 <= y0 + h - 1; y += 2) {
        b.stamp(rug, ex, y, "floor"); b.props.push({ kit: "si-rug-long", x: ex, y }); b.reserve({ x: ex, y, w: 1, h: 2 });
      }
      // 북벽 좌우: 천공 고문서 서가(4×3) · 에테르 비약 진열장(3×3)
      b.prop("si-f18-in-skyscroll-bookcase", x0, y0 - 1, 0, F, FW);
      b.prop("si-f18-in-aether-vial-cabinet", x0 + w - 3, y0 - 1, 0, F, FW);

      if (w >= 16 && h >= 12) {
        // 16×12 대형 성소: y0 행 전체를 열어 통행 포켓을 없애고, 보좌 대각선 앞 좌우 대칭 위치에 부유 촛대 배치
        b.prop("si-f18-in-levitating-candelabra", ex - 4, y0 + 1, 0, F, F);
        b.prop("si-f18-in-levitating-candelabra", ex + 3, y0 + 1, 0, F, F);
        b.prop("si-f18-in-golden-wind-harp", x0, y0 + 4, 0, F, F);
        b.prop("si-f18-in-skysilk-woven-rug", x0 + 3, y0 + 5, 0, F, F);
        b.prop("si-f18-in-armillary-orrery", x0 + w - 2, y0 + 4, 0, F, F);
        b.prop("si-f18-in-winged-sky-chest", ex + 3, y0 + 5, 0, F, F);
        b.prop("si-f18-in-skyknight-armor-stand", x0, y0 + h - 4, 0, F, F);
        b.prop("si-f18-in-skyknight-armor-stand", x0 + w - 2, y0 + h - 4, 0, F, F);
        b.prop("si-f18-in-floating-orb-lamp", ex - 3, y0 + h - 4, 0, F, F);
        b.prop("si-f18-in-floating-orb-lamp", ex + 3, y0 + h - 4, 0, F, F);
      } else {
        b.prop("si-f18-in-golden-wind-harp", x0, y0 + 3, 0, F, F);
        b.prop("si-f18-in-winged-lectern-altar", x0 + w - 3, y0 + 3, 0, F, F)
          || b.prop("si-f18-in-skyknight-armor-stand", x0 + w - 2, y0 + 3, 0, F, F);
        b.prop("si-f18-in-levitating-candelabra", x0, y0 + h - 3, 0, F, F);
        b.prop("si-f18-in-winged-sky-chest", x0 + w - 2, y0 + h - 2, 0, F, F);
        b.prop("si-f18-in-floating-orb-lamp", ex - 2, y0 + 4, 0, F, F);
        b.prop("si-f18-in-floating-orb-lamp", ex + 2, y0 + 4, 0, F, F);
      }
    },
  },
  cabin: {
    minW: 9, minH: 6, floor: "floor-deck", wall: "wood",
    wallKit: "si-f18-in-skyship-bulkhead-wall",
    win: [["wall-wood-port", null], ["wall-wood-port", null], ["wall-wood-port", null]],
    furn: (b, x0, y0, w, h, ex, wallRows, rng) => {
      if (wallRows >= 3 && w % 4 === 0) b.prop("si-f18-in-wall-cloud-porthole", x0 + 4, y0 - 3, 0, FW, FW);
      else b.prop("si-f18-in-wall-brass-propeller", ex - 1, y0 - 2, 0, FW, FW);
      b.prop("si-f18-in-skyship-helm-wheel", x0, y0 - 1, 0, F, FW)
        || b.prop("si-helm", ex, y0 - 1, 0, F, FW);
      b.prop("si-f18-in-aether-engine-core", x0 + w - 4, y0 - 1, 0, F, FW);
      if (rng() < 0.5) {
        b.prop("si-f18-in-starchart-holo-table", x0, y0 + h - 3, 0, F, F)
          || b.prop("si-f18-in-crew-hammock-bunk", x0, y0 + h - 3, 0, F, F);
      } else {
        b.prop("si-f18-in-crew-hammock-bunk", x0, y0 + h - 3, 0, F, F)
          || b.prop("si-f18-in-skytavern-brass-bar", x0, y0 + h - 2, 0, F, F);
      }
      b.prop("si-f18-in-cargo-hold-net-crates", x0 + w - 3, y0 + h - 2, 0, F, F)
        || b.prop("si-chest", x0 + w - 1, y0 + h - 1, 0, F);
    },
  },
  observatory: {
    minW: 11, minH: 8, floor: "floor-wood", wall: "star",
    win: [["wall-star-sky", null], ["wall-star-sky", null]],
    furn: (b, x0, y0, w, h, ex, wallRows) => {
      if (wallRows >= 3) b.prop("si-f18-in-wall-wind-compass", x0 + 5, y0 - 3, 0, FW, FW);
      b.prop("si-f18-in-observatory-window-scope", ex - 1, y0 - 1, 0, F, FW)
        || b.prop("si-telescope", ex - 1, y0 - 1, 0, F, FW);
      b.prop("si-f18-in-skyscroll-bookcase", x0, y0 - 1, 0, F, FW);
      b.prop("si-f18-in-aether-condenser-rig", x0 + w - 3, y0 - 1, 0, F, FW);
      b.prop("si-f18-in-starchart-holo-table", x0, y0 + 3, 0, F, F);
      b.prop("si-f18-in-armillary-orrery", x0 + w - 2, y0 + 2, 0, F, F);
      b.prop("si-f18-in-navigator-sextant-desk", x0 + w - 3, y0 + h - 2, 0, F, F);
      b.prop("si-f18-in-floating-orb-lamp", x0, y0 + h - 2, 0, F, F)
        || b.prop("si-plant", x0, y0 + h - 1, 0, F);
    },
  },
};

function composeRoom(b: Board, style: SkyRoomStyle, rng: () => number): { start: SkyCell; exits: SkyCell[] } {
  const R = ROOM[style];
  const availW = Math.min(16, Math.max(R.minW, b.W - 2));
  const aligned4W = availW - (availW % 4);
  // 4×3 내벽 키트는 가로 폭을 정확히 4의 배수(예: 12·16)로 맞출 수 있을 때만 쓰고, 작은 방(SKY_MIN_SIZE)은 1칸 단위 기본 벽을 쓴다.
  const useTallWall = Boolean(R.wallKit && b.H - R.minH >= 4 && aligned4W >= R.minW && b.pal.kit(R.wallKit));
  const w = useTallWall ? aligned4W : (availW % 2 === 1 ? availW : availW - 1);
  const wallRows = useTallWall ? 3 : 2;
  const topPad = b.H >= R.minH + wallRows + 2 ? 1 : 0;
  const rawH = Math.min(12, Math.max(R.minH, b.H - (wallRows + 1 + topPad * 2)));
  const h = R.floorKit && w % 4 === 0 && rawH >= 12 ? rawH - (rawH % 4) : rawH;
  const x0 = Math.floor((b.W - w) / 2);
  const y0 = Math.max(wallRows + topPad, Math.floor((b.H - h - (wallRows + 1)) / 2) + wallRows);
  const wallUp = `wall-${R.wall}`, wallLo = `wall-${R.wall}-low`;
  const winX = R.win.length === 2 ? [x0 + 2, x0 + w - 3] : [x0 + 2, x0 + Math.floor(w / 2), x0 + w - 3];

  for (let x = x0; x < x0 + w; x++) {
    const wi = winX.indexOf(x);
    const [up, lo] = wi >= 0 ? R.win[wi]! : [wallUp, null];
    const upIsWall = up.startsWith("wall-");
    b.setLower(x, y0 - 2, upIsWall ? up : wallUp, "wall");
    if (!upIsWall && !useTallWall) { const kit = b.pal.kit(`si-${up}`); if (kit) b.stamp(kit, x, y0 - 2, "wall"); }
    b.setLower(x, y0 - 1, lo ?? wallLo, "wall");
    for (let y = y0; y < y0 + h; y++) b.setLower(x, y, R.floor, "floor");
    b.setLower(x, y0 + h, "void-s", "void");
  }
  if (useTallWall && R.wallKit) tileNorthWallWithKit(b, R.wallKit, x0, y0, w);
  if (R.floorKit && w % 4 === 0 && h % 4 === 0) tileRoomFloorWithKit(b, R.floorKit, x0, y0, w, h);

  for (let y = y0 - wallRows; y < y0 + h; y++) { b.setLower(x0 - 1, y, "void-w", "void"); b.setLower(x0 + w, y, "void-e", "void"); }
  b.setLower(x0 - 1, y0 + h, "void-sw", "void"); b.setLower(x0 + w, y0 + h, "void-se", "void");
  const ex = x0 + Math.floor(w / 2);
  b.setLower(ex, y0 + h, "exit-mat", "floor");
  b.reserve({ x: ex, y: y0 + h - 2, w: 1, h: 3 });
  R.furn(b, x0, y0, w, h, ex, wallRows, rng);
  b.zones.push({ name: `${style} 방`, use: "room", rect: { x: x0, y: y0, w, h } });
  b.targets.push({ x: ex, y: y0 + h });
  return { start: { x: ex, y: y0 + h - 1 }, exits: [{ x: ex, y: y0 + h }] };
}

/** 한 장을 짠다. 칸이 모자라면 Error(호출자가 ToolError 로 바꾼다). */
export function composeSkyIsland(spec: SkySpec, pal: SkyPalette): SkyResult {
  const min = SKY_MIN_SIZE[spec.style];
  if (!min) throw new Error(`모르는 style ${spec.style}`);
  if (spec.width < min.w || spec.height < min.h) throw new Error(`맵이 작다(${spec.width}×${spec.height}) — ${spec.style} 는 ${min.w}×${min.h} 이상이어야 한다`);
  const seed = (spec.seed ?? 0) >>> 0;
  const room = spec.style.startsWith("room-") ? spec.style.slice(5) as SkyRoomStyle : null;
  const rng = mulberry(seed * 7919 + spec.style.length * 131 + 17);
  const b = new Board(spec.width, spec.height, pal, seed, room ? "void" : "sky", room ? "void" : "sky");
  let start: SkyCell, exits: SkyCell[] = [];
  if (room) { const r = composeRoom(b, room, rng); start = r.start; exits = r.exits; }
  else {
    start = spec.style === "village" ? composeVillage(b, rng) : spec.style === "shrine" ? composeShrine(b, rng) : spec.style === "dock" ? composeDock(b, rng) : composeArchipelago(b, rng);
    b.skyDecor(rng);
    b.groundVariety();
  }
  const seen = b.reach(start);
  if (!seen.size) throw new Error(`시작 칸 (${start.x},${start.y}) 이 막혔다`);
  const miss = b.targets.filter((c) => !seen.has(b.k(c.x, c.y)));
  if (miss.length) throw new Error(`닿지 못한 칸 ${miss.slice(0, 4).map((c) => `(${c.x},${c.y})`).join(" ")} — seed 를 바꾼다`);
  let pocket = 0;
  for (let y = 0; y < b.H; y++) for (let x = 0; x < b.W; x++) {
    const k = b.k(x, y);
    if (b.pal.pass(b.lower[k]!) === "walk" && b.walk(x, y) && !seen.has(k)) pocket++;
  }
  if (pocket && room) throw new Error(`방 바닥 ${pocket}칸이 출구에서 닿지 않는다 — 가구 배치를 바꾼다`);
  if (pocket) b.notes.push(`닿지 않는 걷는 칸 ${pocket}`);
  return { lower: b.lower, upper: b.upper, buildings: b.buildings, bridges: b.bridges, start, exits, props: b.props, zones: b.zones.map((z) => ({ ...z, rect: { ...z.rect } })), notes: b.notes };
}

/** 번들 정의(TilesetDef 모양)에서 사전을 만든다: 한 칸 조각은 그룹 `si:si-<조각 id>`, 키트는 structureKits(출입구 부품 + DOOR_OVERRIDE 보정). */
export function skyPaletteFromTileset(def: {
  readonly tileGroups?: readonly { readonly id: string; readonly tileIds: readonly number[] }[];
  readonly structureKits?: readonly unknown[];
  readonly passability?: readonly { readonly up?: boolean; readonly down?: boolean; readonly left?: boolean; readonly right?: boolean }[];
  readonly tileMeta?: readonly ({ readonly passage?: string } | null | undefined)[];
}): SkyPalette {
  const groups = new Map((def.tileGroups ?? []).map((g) => [g.id, g.tileIds] as const));
  const kits = new Map<string, SkyKit>();
  for (const raw of def.structureKits ?? []) {
    const k = raw as { id: string; width: number; height: number; rows: SkyKit["rows"]; parts?: { kind: string; dx: number; w: number }[] };
    if (!k?.id || !Array.isArray(k.rows)) continue;
    const part = k.parts?.find((p) => p.kind === "entrance");
    const ov = DOOR_OVERRIDE[k.id];
    kits.set(k.id, {
      id: k.id,
      width: k.width,
      height: k.height,
      rows: k.rows,
      door: ov && ov.doorCols.length === 1
        ? { dx: ov.doorCols[0]!, w: 1 }
        : (part ? { dx: part.dx, w: part.w } : undefined),
      doorCols: ov?.doorCols,
      forecourtCols: ov?.forecourtCols,
    });
  }
  const single = (id: string): SkyKit | undefined => {
    const t = groups.get(`si:${id}`)?.[0];
    if (t === undefined) return undefined;
    const upper = (def.tileMeta?.[t] as { defaultLayer?: string } | null | undefined)?.defaultLayer === "upper";
    return { id, width: 1, height: 1, rows: [upper ? { tiles: [-1], upperTiles: [t] } : { tiles: [t] }] };
  };
  return {
    tile: (piece) => groups.get(`si:si-${piece.replace(/^si-/, "")}`)?.[0] ?? -1,
    kit: (id) => { const k = id.startsWith("si-") ? id : `si-${id}`; return kits.get(k) ?? single(k); },
    pass: (t) => {
      if (def.tileMeta?.[t]?.passage === "star") return "star";
      const p = def.passability?.[t];
      return p && (p.up || p.down || p.left || p.right) ? "walk" : "block";
    },
  };
}
