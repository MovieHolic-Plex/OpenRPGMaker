// 조수 v2 사람·조사 이벤트 놓기 규칙 — 놓을 때(people.ts·add_people)와 끝맺음 검사(gameChecks.ts)가 같이 쓴다.
//
// 왜(2026-10-25 판정):
//  J5  마을 동쪽 외길 출구 옆에 선 농부가 배회하다 출구 한 칸을 막았다 — 길막 검사는 «선 칸»만 보고, 배회가 닿는 칸과 출구 외길은 안 봤다.
//  J6  무기점 주인이 카운터 앞(손님 쪽)에 서서 빈 바닥 너머로 말했다 — 「카운터 앞」이 «주인 자리»로 풀렸다. 카운터는 북쪽 = 주인, 남쪽 = 손님.
//  J40 옷장 숨기 이벤트가 옷장 그림 아래 칸이 아니라 옷장 앞에 놓인 상자 위에 있었다 — 조사 이벤트가 말하는 물건 위에 있지 않았다.
//  사용자 규칙(2026-10-25): 사람은 차도·선로 한가운데 서서 말하지 않는다. 보도·가게 안·벤치·카운터·문 앞에 선다.
// 순수 함수 — 칩셋 이름표·태그(라벨)로 판정한다.
import { canMove, isPassable } from "@/project/collision";
import { counterApproachCells } from "@/project/counterTiles";
import { isDoorArtCell } from "@/project/staging/doorCells";
import type { GameEvent, GameMap, Project } from "@/project/types";
import { buildingEntrances, isEntranceArt } from "./entrances";

type Cell = { readonly x: number; readonly y: number };
const DIRS = [[0, -1], [0, 1], [-1, 0], [1, 0]] as const;

type Meta = { label?: string; tags?: readonly string[] } | undefined;
function metaOf(project: Project, map: GameMap, tile: number | undefined): Meta {
  if (typeof tile !== "number" || tile < 0) return undefined;
  return (project.tilesets[map.tilesetId]?.tileMeta as unknown as Meta[] | undefined)?.[tile];
}
function layerTiles(map: GameMap, i: number): (number | undefined)[] {
  const m = map as unknown as { lowerTiles?: ArrayLike<number>; lowerOverlayTiles?: ArrayLike<number>; upperTiles?: ArrayLike<number>; upperOverlayTiles?: ArrayLike<number> };
  return [m.lowerTiles?.[i], m.lowerOverlayTiles?.[i], m.upperTiles?.[i], m.upperOverlayTiles?.[i]];
}

// ───────────── 차도·선로 ─────────────

const hasAny = (text: string, words: readonly string[]): boolean => {
  const low = text.toLowerCase();
  return words.some((w) => low.includes(w));
};

const stripParenSuffix = (s: string): string => {
  const trimmed = s.trimEnd();
  if (!trimmed.endsWith(")")) return trimmed;
  const open = trimmed.lastIndexOf("(");
  return open >= 0 ? trimmed.slice(0, open).trimEnd() : trimmed;
};

const LANE_TAGS = new Set(["차도", "차선", "아스팔트", "횡단보도", "선로", "철도", "레일", "crosswalk", "rail", "railway", "asphalt", "roadway"]);
const WALK_TAGS = new Set(["보도", "인도", "광장", "sidewalk", "pavement", "plaza", "walk"]);
const MODERN_ROAD_TAGS = ["modern-city", "jp-city", "시타마치"] as const;

function isLaneMeta(m: Meta): boolean {
  if (!m) return false;
  const tags = m.tags ?? [];
  const lowTags = tags.map((t) => t.toLowerCase());
  if (lowTags.some((t) => WALK_TAGS.has(t))) return false;
  if (lowTags.some((t) => LANE_TAGS.has(t))) return true;
  return lowTags.includes("road") && MODERN_ROAD_TAGS.some((tok) => lowTags.some((t) => t.includes(tok))) && !lowTags.includes("lane") && !lowTags.includes("sidewalk");
}

/** 횡단보도 칸 집합(바닥 두 층의 태그로) — 차도지만 사람이 건너는 칸. */
export function crosswalkCells(project: Project, map: GameMap): Set<number> {
  const out = new Set<number>();
  const cache = new Map<number, boolean>();
  const test = (t: number | undefined): boolean => {
    if (typeof t !== "number" || t < 0) return false;
    let hit = cache.get(t);
    if (hit === undefined) {
      const m = metaOf(project, map, t);
      hit = !!m && (m.tags ?? []).some((g) => { const low = g.toLowerCase(); return low === "횡단보도" || low === "crosswalk"; });
      cache.set(t, hit);
    }
    return hit;
  };
  const m = map as unknown as { lowerTiles?: ArrayLike<number>; lowerOverlayTiles?: ArrayLike<number> };
  for (let i = 0; i < map.width * map.height; i++) if (test(m.lowerTiles?.[i]) || test(m.lowerOverlayTiles?.[i])) out.add(i);
  return out;
}

/** 차도·선로 칸 집합(바닥 두 층의 이름표로). 실내·판타지 맵은 보통 비어 있다. */
export function laneCells(project: Project, map: GameMap): Set<number> {
  const out = new Set<number>();
  const cache = new Map<number, boolean>();
  const test = (t: number | undefined): boolean => {
    if (typeof t !== "number" || t < 0) return false;
    let hit = cache.get(t);
    if (hit === undefined) { hit = isLaneMeta(metaOf(project, map, t)); cache.set(t, hit); }
    return hit;
  };
  const m = map as unknown as { lowerTiles?: ArrayLike<number>; lowerOverlayTiles?: ArrayLike<number> };
  for (let i = 0; i < map.width * map.height; i++) if (test(m.lowerTiles?.[i]) || test(m.lowerOverlayTiles?.[i])) out.add(i);
  return out;
}

// ───────────── 사람 이벤트 ─────────────

function hasTransfer(ev: GameEvent): boolean {
  const lists: unknown[][] = [ev.commands ?? [], ...((ev.pages ?? []).map((p) => p.commands ?? []))];
  return lists.some((cmds) => cmds.some((c) => (c as { kind?: string }).kind === "transfer"));
}
/** 그림이 있는 사람(걷기 칩) 이벤트. */
export function isPersonEvent(ev: GameEvent): boolean {
  if (hasTransfer(ev)) return false;
  return (ev.pages ?? []).some((p) => { const g = p.graphic as { sprite?: unknown; appearanceId?: unknown } | undefined; return !!(g && (g.sprite || g.appearanceId)); });
}
/** 이 사람이 배회하는가(어느 페이지든 random). */
export function wanders(ev: GameEvent): boolean {
  return (ev.pages ?? []).some((p) => (p.movement as { type?: string } | undefined)?.type === "random");
}

/** from 에서 걸어 닿는 칸(막는 칸 제외). */
function reachFrom(project: Project, map: GameMap, from: Cell, blocked: ReadonlySet<number>, limit = Infinity): Map<number, number> {
  const w = map.width;
  const dist = new Map<number, number>();
  const s = from.y * w + from.x;
  if (!isPassable(project, map, from.x, from.y)) return dist;
  dist.set(s, 0);
  const q = [s];
  for (let k = 0; k < q.length; k++) {
    const i = q[k]!;
    const d = dist.get(i)!;
    if (d >= limit) continue;
    const x = i % w, y = (i - x) / w;
    for (const [dx, dy] of DIRS) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= w || ny >= map.height) continue;
      const j = ny * w + nx;
      if (dist.has(j) || blocked.has(j) || !canMove(project, map, x, y, nx, ny)) continue;
      dist.set(j, d + 1);
      q.push(j);
    }
  }
  return dist;
}

/** 맵 밖으로 나가는 이동 칸(문·가장자리 출구) — 이동 이벤트가 있는 칸. */
export function exitCells(map: GameMap): Cell[] {
  return (map.events ?? []).filter(hasTransfer).map((e) => ({ x: e.x, y: e.y }));
}

/**
 * 출구 목: 출구 칸에서 걸어 들어가는 길이 한 칸 폭인 구간(출구 칸 포함, 최대 depth 칸). 여기에 사람이 서거나 배회해 들어오면 길이 막힌다.
 * 한 칸 폭 = 그 칸을 막으면 출구 칸이 맵 안쪽 큰 땅과 끊긴다.
 */
export function exitThroats(project: Project, map: GameMap, depth = 4): Set<number> {
  const w = map.width;
  const out = new Set<number>();
  const others = new Set<number>();
  for (const e of map.events ?? []) if (!hasTransfer(e)) others.add(e.y * w + e.x);
  for (const exit of exitCells(map)) {
    if (!isPassable(project, map, exit.x, exit.y)) continue;
    const all = reachFrom(project, map, exit, new Set());
    if (all.size < 8) continue;
    const near = reachFrom(project, map, exit, new Set(), depth);
    for (const [i] of near) {
      // 이 칸을 막으면 출구에서 닿는 칸이 크게 준다(출구 쪽만 남는다) → 목.
      const blocked = new Set([i]);
      const after = i === exit.y * w + exit.x ? 0 : reachFrom(project, map, exit, blocked).size;
      if (after < all.size * 0.5) out.add(i);
    }
    out.add(exit.y * w + exit.x);
    // 출구 바로 앞 칸(맵 안쪽으로 한 칸): 여기 선 사람은 문·가장자리 길을 몸으로 막는다(J5 — 동쪽 문 바로 앞 농부).
    // 안쪽 = 가장 가까운 맵 가장자리의 반대쪽. 좁은 출구(들어서는 이웃이 둘 이하)는 이웃 칸 전부.
    const ways = DIRS.map(([dx, dy]) => ({ x: exit.x + dx, y: exit.y + dy })).filter((n) => n.x >= 0 && n.y >= 0 && n.x < w && n.y < map.height && canMove(project, map, n.x, n.y, exit.x, exit.y));
    const edges = [[exit.x, 1, 0], [w - 1 - exit.x, -1, 0], [exit.y, 0, 1], [map.height - 1 - exit.y, 0, -1]] as const;
    const [, ix, iy] = [...edges].sort((a, b) => a[0] - b[0])[0]!;
    for (const n of ways) if (ways.length <= 2 || (n.x === exit.x + ix && n.y === exit.y + iy)) out.add(n.y * w + n.x);
  }
  return out;
}

/** 배회하는 사람이 닿을 수 있는 칸(제자리에서 radius 걸음, 다른 사람 칸 제외). 런타임 배회는 범위 제한이 없어 넉넉히 본다. */
export function wanderReach(project: Project, map: GameMap, ev: GameEvent, radius = 6): Set<number> {
  const w = map.width;
  const blocked = new Set<number>();
  for (const e of map.events ?? []) if (e.id !== ev.id && !hasTransfer(e)) blocked.add(e.y * w + e.x);
  return new Set(reachFrom(project, map, { x: ev.x, y: ev.y }, blocked, radius).keys());
}

// ───────────── 카운터 ─────────────

const COUNTER_TOKENS = ["counter", "register", "reception", "카운터", "계산대", "접수대", "창구"] as const;
const CHAIR_TOKENS = ["chair", "stool", "의자"] as const;
const SHOPKEEPER_ROLES = new Set(["shopkeeper", "clerk", "merchant", "vendor", "cashier", "bartender", "innkeeper", "receptionist"]);

/** 칸에 카운터 그림이 있는가(덮개·바닥 층 어디든). */
export function isCounterArt(project: Project, map: GameMap, x: number, y: number): boolean {
  if (x < 0 || y < 0 || x >= map.width || y >= map.height) return false;
  return layerTiles(map, y * map.width + x).some((t) => {
    const m = metaOf(project, map, t);
    const label = m?.label ?? "";
    return !!m && hasAny(label, COUNTER_TOKENS) && !hasAny(label, CHAIR_TOKENS);
  });
}
export function isShopkeeperName(name: string | undefined): boolean {
  const low = (name ?? "").trim().toLowerCase();
  return SHOPKEEPER_ROLES.has(low);
}
/**
 * 카운터 옆 사람의 쪽: 바로 남쪽(아래)이 카운터면 «주인 쪽(behind)», 바로 북쪽(위)이 카운터면 «손님 쪽(front)».
 * 카운터 그림은 북쪽에 주인, 남쪽에 손님이 서게 그려졌다(부품 설명 「북쪽=주인, 남쪽=손님」).
 */
export function counterSide(project: Project, map: GameMap, c: Cell): "behind" | "front" | "beside" | undefined {
  if (isCounterArt(project, map, c.x, c.y + 1)) return "behind";
  if (isCounterArt(project, map, c.x, c.y - 1)) return "front";
  const below = isCounterArt(project, map, c.x - 1, c.y + 1) || isCounterArt(project, map, c.x + 1, c.y + 1);
  const above = isCounterArt(project, map, c.x - 1, c.y - 1) || isCounterArt(project, map, c.x + 1, c.y - 1);
  if (below && !above) return "behind";
  if (above && !below) return "front";
  if (isCounterArt(project, map, c.x - 1, c.y) || isCounterArt(project, map, c.x + 1, c.y)) return "beside";
  return undefined;
}

// ───────────── 조사 이벤트와 물건 ─────────────

function labelsAt(project: Project, map: GameMap, x: number, y: number): string[] {
  if (x < 0 || y < 0 || x >= map.width || y >= map.height) return [];
  return layerTiles(map, y * map.width + x).map((t) => metaOf(project, map, t)?.label ?? "").filter(Boolean);
}
/** 덮개 층(물건 층)에 그림이 있는 칸인가 — 바닥 무늬(양탄자 등 아래 덮개)는 물건으로 치지 않는다. */
function upperObjectAt(project: Project, map: GameMap, x: number, y: number): boolean {
  const i = y * map.width + x;
  const m = map as unknown as { upperTiles?: ArrayLike<number>; upperOverlayTiles?: ArrayLike<number> };
  return [m.upperTiles?.[i], m.upperOverlayTiles?.[i]].some((t) => !!metaOf(project, map, t)?.label);
}
/**
 * 조사 이벤트가 이름이 직접 가리키는 구조 라벨 «위·앞»에 있는가.
 * 정확한 라벨 일치만 확인하며 자연어 키워드 추론은 수행하지 않는다.
 */
export function objectEventFit(project: Project, map: GameMap, ev: { name?: string; x: number; y: number }): { ok: boolean; label: string; onLabel: string; nearest?: Cell } | undefined {
  const want = (ev.name ?? "").trim().toLowerCase();
  if (!want) return undefined;
  const matchesLabel = (l: string): boolean => stripParenSuffix(l).trim().toLowerCase() === want;
  const own = labelsAt(project, map, ev.x, ev.y);
  const ownHit = own.find(matchesLabel);
  if (ownHit) return { ok: true, label: want, onLabel: ownHit };
  const above = labelsAt(project, map, ev.x, ev.y - 1).find(matchesLabel);
  if (above && !upperObjectAt(project, map, ev.x, ev.y)) return { ok: true, label: want, onLabel: above };
  let nearest: Cell | undefined, best = Infinity;
  for (let y = Math.max(0, ev.y - 6); y <= Math.min(map.height - 1, ev.y + 6); y++) for (let x = Math.max(0, ev.x - 6); x <= Math.min(map.width - 1, ev.x + 6); x++) {
    if (!labelsAt(project, map, x, y).some(matchesLabel)) continue;
    let by = y;
    while (by + 1 < map.height && labelsAt(project, map, x, by + 1).some(matchesLabel)) by++;
    const d = Math.abs(x - ev.x) + Math.abs(by - ev.y);
    if (d < best) { best = d; nearest = { x, y: by }; }
  }
  if (!nearest) return undefined;
  const onLabel = own.map(stripParenSuffix).join("·");
  return { ok: false, label: want, onLabel, nearest };
}

// ───────────── 출입구 그림 ─────────────

const GATE_TOKENS = ["stair", "ladder", "door", "gate", "adit", "mouth", "arch", "exit", "path", "road", "bridge", "mat", "rug", "shadow", "계단", "사다리", "문", "입구", "출구", "갱구", "굴", "아치", "통로", "길", "다리", "발판", "매트", "깔개", "그림자"] as const;
const PATH_ONLY_TOKENS = ["길", "path", "road", "모랫길", "흙길"] as const;
const LOOSE_PROP_TOKENS = ["moss", "mushroom", "crystal", "stalag", "stone", "rock", "rubble", "bone", "skull", "grass", "bush", "flower", "crate", "chest", "barrel", "sack", "pot", "candle", "이끼", "버섯", "수정", "결정", "석순", "돌", "바위", "자갈", "부스러기", "뼈", "해골", "풀", "덤불", "꽃", "상자", "궤짝", "통", "자루", "화분", "양초", "촛"] as const;
function upperLabelsAt(project: Project, map: GameMap, x: number, y: number): string[] {
  if (x < 0 || y < 0 || x >= map.width || y >= map.height) return [];
  const i = y * map.width + x;
  const m = map as unknown as { upperTiles?: ArrayLike<number>; upperOverlayTiles?: ArrayLike<number> };
  return [m.upperTiles?.[i], m.upperOverlayTiles?.[i]].map((t) => metaOf(project, map, t)?.label ?? "").filter(Boolean);
}
function transferTargets(ev: GameEvent): string[] {
  const lists: unknown[][] = [ev.commands ?? [], ...((ev.pages ?? []).map((p) => p.commands ?? []))];
  return lists.flat().filter((c) => (c as { kind?: string }).kind === "transfer").map((c) => String((c as { mapId?: unknown }).mapId ?? ""));
}

const BRIDGE_TOKENS = ["bridge", "다리", "부교", "널다리"] as const;
const BRIDGE_EXCLUDE = ["다리미", "사다리"] as const;
const WET_TOKENS = ["water", "lake", "canal", "swamp", "lava", "ice", "void", "sea", "물", "강", "호수", "운하", "늪", "용암", "얼음", "허공", "바다", "폭포"] as const;
export function dryBridges(project: Project, map: GameMap): Cell[] {
  const w = map.width, h = map.height;
  const m = map as unknown as { lowerTiles?: ArrayLike<number>; lowerOverlayTiles?: ArrayLike<number> };
  const ground = (i: number): string[] => [m.lowerTiles?.[i], m.lowerOverlayTiles?.[i]].map((t) => metaOf(project, map, t)?.label ?? "").filter(Boolean);
  const isBridge = (i: number) => ground(i).some((l) => hasAny(l, BRIDGE_TOKENS) && !hasAny(l, BRIDGE_EXCLUDE));
  const isWet = (i: number) => ground(i).some((l) => hasAny(l, WET_TOKENS) && !hasAny(l, BRIDGE_TOKENS)) || ((map as unknown as { terrainDesign?: { waterDepth?: ArrayLike<number> } }).terrainDesign?.waterDepth?.[i] ?? 0) > 0;
  const seen = new Uint8Array(w * h);
  const out: Cell[] = [];
  for (let s0 = 0; s0 < w * h; s0++) {
    if (seen[s0] || !isBridge(s0)) continue;
    const run = [s0]; seen[s0] = 1; let wet = false;
    for (let k = 0; k < run.length; k++) {
      const c = run[k]!, cx = c % w, cy = (c - cx) / w;
      for (const [dx, dy] of DIRS) {
        const nx = cx + dx, ny = cy + dy;
        if (nx < 0 || ny < 0 || nx >= w || ny >= h) { wet = true; continue; }
        const j = ny * w + nx;
        if (isWet(j)) wet = true;
        else if (!seen[j] && isBridge(j)) { seen[j] = 1; run.push(j); }
      }
    }
    if (!wet) out.push({ x: s0 % w, y: Math.floor(s0 / w) });
  }
  return out;
}

const BOAT_TOKENS = ["rowboat", "raft", "canoe", "boat", "작은 배", "조각배", "나룻배", "보트", "카누", "뗏목"] as const;
const SHORE_TOKENS = ["sand", "beach", "pier", "quay", "dock", "jetty", "wharf", "모래", "해변", "갯벌", "선착장", "부두", "잔교", "나루"] as const;
export function inlandBoats(project: Project, map: GameMap): Cell[] {
  const w = map.width, h = map.height;
  const m = map as unknown as { lowerTiles?: ArrayLike<number>; lowerOverlayTiles?: ArrayLike<number>; upperTiles?: ArrayLike<number> };
  const depth = (map as unknown as { terrainDesign?: { waterDepth?: ArrayLike<number> } }).terrainDesign?.waterDepth;
  const ground = (i: number): string[] => [m.lowerTiles?.[i], m.lowerOverlayTiles?.[i]].map((t) => metaOf(project, map, t)?.label ?? "");
  const wet = (i: number): boolean => ground(i).some((l) => hasAny(l, WET_TOKENS)) || (depth?.[i] ?? 0) > 0;
  const out: Cell[] = [];
  const taken = new Set<number>();
  for (let i = 0; i < w * h; i++) {
    if (taken.has(i) || !hasAny(metaOf(project, map, m.upperTiles?.[i])?.label ?? "", BOAT_TOKENS)) continue;
    const x = i % w, y = Math.floor(i / w);
    let shore = ground(i).some((l) => hasAny(l, SHORE_TOKENS));
    for (let dy = -3; dy <= 3 && !shore; dy++) for (let dx = -3; dx <= 3; dx++) {
      const nx = x + dx, ny = y + dy;
      if (nx >= 0 && ny >= 0 && nx < w && ny < h && wet(ny * w + nx)) { shore = true; break; }
    }
    if (shore) continue;
    for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) taken.add((y + dy) * w + x + dx);
    out.push({ x, y });
  }
  return out;
}

// ───────────── 맵 하나 검사(끝맺음 관문) ─────────────

export interface PlacementProblem { readonly kind: "npc-lane" | "npc-exit" | "npc-counter" | "event-object" | "transfer-prop" | "door-bare" | "door-off-art"; readonly eventId: string; readonly name: string; readonly at: Cell; readonly detail: string }

export function placementProblems(project: Project, map: GameMap, eventIds?: ReadonlySet<string>): PlacementProblem[] {
  const out: PlacementProblem[] = [];
  const w = map.width;
  const lanes = laneCells(project, map);
  let throats: Set<number> | undefined;
  let bldgDoors: ReturnType<typeof buildingEntrances> | undefined;
  for (const ev of map.events ?? []) {
    if (eventIds && !eventIds.has(ev.id)) continue;
    const name = ev.name ?? ev.id;
    const i = ev.y * w + ev.x;
    if (isPersonEvent(ev)) {
      const roam = wanders(ev) ? wanderReach(project, map, ev) : new Set([i]);
      if (lanes.size) {
        const onLane = lanes.has(i) ? i : [...roam].find((j) => lanes.has(j));
        if (onLane !== undefined) out.push({ kind: "npc-lane", eventId: ev.id, name, at: { x: ev.x, y: ev.y }, detail: lanes.has(i) ? `차도·선로 칸 (${ev.x},${ev.y}) 한가운데 서 있다` : `배회하다 차도·선로 칸 (${onLane % w},${Math.floor(onLane / w)})으로 걸어 들어간다` });
      }
      throats ??= exitThroats(project, map);
      const inThroat = throats.has(i) ? i : wanders(ev) ? [...roam].find((j) => throats!.has(j)) : undefined;
      if (inThroat !== undefined) out.push({ kind: "npc-exit", eventId: ev.id, name, at: { x: ev.x, y: ev.y }, detail: throats.has(i) ? `출구 길목·문 바로 앞 (${ev.x},${ev.y})에 서서 길을 막는다` : `배회하다 출구 길목·문 바로 앞 (${inThroat % w},${Math.floor(inThroat / w)})으로 들어가 길을 막는다` });
      if (isShopkeeperName(name) && counterSide(project, map, ev) === "front") {
        // 너머 대화는 테이블·탁자·책상에만 허용되므로, 북쪽(주인 자리)에 실제로 말을 걸 수 있는 칸(옆에서 접근 가능하거나 테이블·탁자 너머 도달 가능)이 있을 때만 옮기라고 알린다.
        const ts = project.tilesets[map.tilesetId];
        const hasTalkableBehind = [ev.y - 2, ev.y - 3].some((by) => {
          if (by < 0 || !isPassable(project, map, ev.x, by) || counterSide(project, map, { x: ev.x, y: by }) !== "behind") return false;
          const directNeighbor = DIRS.some(([dx, dy]) => {
            const nx = ev.x + dx, ny = by + dy;
            return nx >= 0 && ny >= 0 && nx < map.width && ny < map.height && isPassable(project, map, nx, ny);
          });
          if (directNeighbor) return true;
          return counterApproachCells(ts, map, { x: ev.x, y: by }).some((a) => isPassable(project, map, a.x, a.y));
        });
        if (hasTalkableBehind) {
          out.push({ kind: "npc-counter", eventId: ev.id, name, at: { x: ev.x, y: ev.y }, detail: `탁자·카운터 앞 손님 쪽 (${ev.x},${ev.y})에 서 있다 — 북쪽 주인 자리가 비어 있다` });
        }
      }
      continue;
    }
    if (hasTransfer(ev)) {
      const prop = isDoorArtCell(project, map, ev.x, ev.y) || isEntranceArt(project, map, ev.x, ev.y) ? undefined : upperLabelsAt(project, map, ev.x, ev.y).find((l) => !hasAny(l, GATE_TOKENS) && hasAny(l, LOOSE_PROP_TOKENS));
      if (prop) out.push({ kind: "transfer-prop", eventId: ev.id, name, at: { x: ev.x, y: ev.y }, detail: `출입구 (${ev.x},${ev.y}) 가 물건 그림 「${stripParenSuffix(prop)}」 위에 있다 — 물건을 밟으면 순간 이동하는 것처럼 보인다` });
      const edge = ev.x === 0 || ev.y === 0 || ev.x === map.width - 1 || ev.y === map.height - 1;
      const srcMeta = map as unknown as { mapRole?: string; climate?: { mode?: string } };
      const outdoor = srcMeta.mapRole !== "dungeon" && srcMeta.mapRole !== "interior" && srcMeta.climate?.mode !== "indoor";
      const targets = transferTargets(ev).map((id) => project.maps[id]).filter((m): m is GameMap => Boolean(m));
      const toInterior = targets.find((m) => { const mr = m as unknown as { mapRole?: string; climate?: { mode?: string } }; return mr.mapRole === "interior" || mr.climate?.mode === "indoor"; });
      const toDungeon = targets.find((m) => (m as unknown as { mapRole?: string }).mapRole === "dungeon");
      if (outdoor && !edge && !isEntranceArt(project, map, ev.x, ev.y) && (toInterior || toDungeon)) {
        bldgDoors ??= buildingEntrances(project, map);
        const onDoorFront = bldgDoors.some((d) => d.front.x === ev.x && d.front.y === ev.y);
        if (!onDoorFront) {
          const nearDoor = bldgDoors
            .filter((d) => !(map.events ?? []).some((other) => other.id !== ev.id && hasTransfer(other) && other.x === d.x && other.y === d.y))
            .filter((d) => Math.abs(d.x - ev.x) <= 2 && Math.min(Math.abs(d.y - ev.y), Math.abs(d.front.y - ev.y)) <= 1)
            .sort((a, b) => (Math.abs(a.x - ev.x) + Math.abs(a.y - ev.y)) - (Math.abs(b.x - ev.x) + Math.abs(b.y - ev.y)))[0];
          if (nearDoor) {
            out.push({ kind: "door-off-art", eventId: ev.id, name, at: { x: ev.x, y: ev.y }, detail: `출입구 (${ev.x},${ev.y}) 가 바로 옆 건물 문 (${nearDoor.x},${nearDoor.y}) [문앞 (${nearDoor.front.x},${nearDoor.front.y})] 이 아닌 빈 칸에 있다` });
            continue;
          }
        }
      }
      const to = toDungeon ?? toInterior;
      const art = [0, -1, 1].some((dy) => isEntranceArt(project, map, ev.x, ev.y + dy) || isDoorArtCell(project, map, ev.x, ev.y + dy) || [...labelsAt(project, map, ev.x, ev.y + dy)].some((l) => hasAny(l, GATE_TOKENS) && !hasAny(l, PATH_ONLY_TOKENS)));
      if (to && outdoor && !art && !edge) {
        const destKind = toDungeon ? "던전" : "실내";
        out.push({ kind: "door-bare", eventId: ev.id, name, at: { x: ev.x, y: ev.y }, detail: `「${to.name ?? to.id}」(${destKind})으로 들어가는 출입구 (${ev.x},${ev.y}) 에 ${toDungeon ? "굴 입구·문·계단" : "건물 문"} 그림이 없다 — 맨땅·풀밭에서 갑자기 ${destKind}로 들어간다` });
      }
      continue;
    }
    const action = (ev.pages ?? []).some((p) => (p.trigger as { kind?: string } | undefined)?.kind === "action");
    if (!action) continue;
    const fit = objectEventFit(project, map, ev);
    if (fit && !fit.ok && fit.nearest) out.push({ kind: "event-object", eventId: ev.id, name, at: { x: ev.x, y: ev.y }, detail: `이름이 말하는 물건이 이 칸(${ev.x},${ev.y}${fit.onLabel ? `, 그림 「${fit.onLabel}」` : ""})에 없다 — 그 물건은 (${fit.nearest.x},${fit.nearest.y})에 있다` });
  }
  return out;
}
