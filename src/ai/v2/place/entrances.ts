// 건물 입구 · 선언된 문·계단 칸 — 칩셋이 선언한 것만 읽는다: 구조 키트(tileset.structureKits)의 entrance 부품 칸. 타일 이름표의 낱말은 읽지 않는다.
// 왜: 이름표가 「…문」으로 끝나는 칸을 문으로 읽으면 구성기 칩셋에서는 걸어서 지나는 성문만 잡히고(집은 키트 한 덩이라 문 이름표가 따로 없다)
// 「신문」 같은 물건도 문이 된다. 키트는 어느 칸이 들어가는 문인지 스스로 적어 둔다 — 문 칸은 막힌 그림이고 바로 아래 칸이 문 앞이다.
import { roomSpecOf } from "@/editor/handInterior/builder";
import { isPassable } from "@/project/collision";
import { kitBaseTile } from "@/project/houseSetTiles";
import { labelHasWord, labelNames } from "@/project/labelWords";
import { isDoorArtCell } from "@/project/staging/doorCells";
import { readTileset } from "@/project/lazyTilesetRead";
import { tilesetSurface } from "@/project/tilesetSurface";
import type { GameMap, Project, TilesetDef } from "@/project/types";

export interface Entrance {
  /** 문 그림 칸(막힌 칸). */
  readonly x: number;
  readonly y: number;
  /** 문 앞 칸 — 걸어서 서는 칸. */
  readonly front: { readonly x: number; readonly y: number };
  /** 이 문을 적어 둔 키트의 이름. */
  readonly kit: string;
}

type Kit = { name?: string; id?: string; rows?: { tiles?: number[]; upperTiles?: number[] }[]; parts?: { kind?: string; dx?: number; dy?: number; w?: number; h?: number }[] };
type Meta = { role?: string; passage?: string } | undefined;

const LAYERS = ["lowerTiles", "lowerOverlayTiles", "upperTiles", "upperOverlayTiles"] as const;
/** 쓰기 도구가 타일셋을 복제하므로 객체가 아니라 id·크기로 기억한다. */
const cache = new Map<string, Map<number, string>>();

/** 통과형 아치·성문·다리(걸어서 지나가는 통로)가 아니라 건물 안으로 들어가는 문인가. */
function isPassThroughPart(partId: string | undefined): boolean {
  if (!partId) return false;
  const low = partId.toLowerCase();
  return low === "walk" || low === "gate" || low.startsWith("gate-") || low.startsWith("postern");
}

/** 키트의 entrance 부품 칸에 놓이는 그림 타일 → 그 키트 이름. 그 칸 밑에 깔리는 땅 타일(걷는 바닥)은 문 그림이 아니다. */
function entranceTiles(tileset: TilesetDef | undefined): Map<number, string> {
  const kits = ((tileset as { structureKits?: readonly Kit[] } | undefined)?.structureKits ?? []) as readonly Kit[];
  const meta = ((tileset as { tileMeta?: unknown } | undefined)?.tileMeta ?? []) as Meta[];
  const key = `${tileset?.id}|${meta.length}|${kits.length}`;
  const hit = cache.get(key);
  if (hit) return hit;
  const out = new Map<number, string>();
  const isSolidDoorTile = (t: number | undefined): t is number => {
    if (typeof t !== "number" || t < 0) return false;
    const m = meta[t];
    if (m && (m.passage === "passable" || m.role === "terrain" || m.role === "empty")) return false;
    return true;
  };
  for (const kit of kits) for (const part of kit.parts ?? []) {
    if (part.kind !== "entrance" || typeof part.dx !== "number" || typeof part.dy !== "number") continue;
    const w = part.w ?? 1, h = part.h ?? 1;
    let added = false;
    for (let y = part.dy; y < part.dy + h; y++) for (let x = part.dx; x < part.dx + w; x++) {
      const row = kit.rows?.[y];
      for (const t of [row?.tiles?.[x], row?.upperTiles?.[x]]) {
        if (!isSolidDoorTile(t) || out.has(t)) continue;
        out.set(t, String(kit.name ?? kit.id ?? ""));
        added = true;
      }
    }
    // 조선(joseon_baram)·버들항 v5 건물(bd-v5-bld-*)처럼 entrance 부품이 문 바로 앞 디딤돌(passable) 칸에 찍힌 키트:
    // 바로 위 칸(part.dy - 1)의 막힌 문 그림 타일을 건물 문으로 등록해 buildingEntrances·isEntranceArt 가 모두 잡히게 한다.
    if (!added && part.dy > 0 && !isPassThroughPart((part as { id?: string }).id)) {
      const aboveRow = kit.rows?.[part.dy - 1];
      for (let x = part.dx; x < part.dx + w; x++) {
        for (const t of [aboveRow?.tiles?.[x], aboveRow?.upperTiles?.[x]]) {
          if (!isSolidDoorTile(t) || out.has(t)) continue;
          out.set(t, String(kit.name ?? kit.id ?? ""));
        }
      }
    }
  }
  if (cache.size > 64) cache.clear();
  cache.set(key, out);
  return out;
}

/** 이 맵에 놓인 건물들의 입구: 키트가 문이라고 적은 그림 칸 가운데 막힌 칸이고 바로 아래가 걸을 수 있는 칸인 것. 위에서 아래, 왼쪽에서 오른쪽 순. */
export function buildingEntrances(project: Project, map: GameMap): Entrance[] {
  const tiles = entranceTiles(project.tilesets[map.tilesetId]);
  if (!tiles.size) return [];
  const base = kitBaseTile(project.tilesets[map.tilesetId]);   // 집 벌 칸은 원본 킷의 같은 자리 칸으로 읽는다(벌 집의 문도 그 킷의 문이다)
  const m = map as unknown as Record<string, ArrayLike<number> | undefined>;
  const out: Entrance[] = [];
  for (let y = 0; y < map.height - 1; y++) for (let x = 0; x < map.width; x++) {
    const i = y * map.width + x;
    let kit: string | undefined;
    for (const layer of LAYERS) { const raw = m[layer]?.[i]; const t = typeof raw === "number" ? base(raw) : raw; if (typeof t === "number" && t >= 0 && tiles.has(t)) { kit = tiles.get(t); break; } }
    if (kit === undefined || isPassable(project, map, x, y) || !isPassable(project, map, x, y + 1)) continue;
    out.push({ x, y, front: { x, y: y + 1 }, kit });
  }
  return out;
}

// ── 선언된 문·계단 칸 — 이벤트를 «문 그림»「계단 그림」에 앉힐 때 읽는다. 이름표 낱말(「…문」「계단」)이 아니라 칩셋이 적어 둔 것만:
//   문 = 건물 키트의 입구 칸(위) + 방 키트의 문 기물(kind door·sidedoor, 또는 쓰임 travel 인데 계단이 아닌 것 — 둥근 문·승강기·통로)
//   계단 = 방 키트의 계단 기물(stairs up·down) + 칩셋 표면 계약의 계단 칸(역할·꼬리표)
// 이름표로 읽던 때는 「금고문」을 빼는 낱말 목록이 따로 있었고, 「지구라트(계단 신전)」「비상계단 아파트」가 계단이었다.

type RoomTiles = { readonly doors: ReadonlySet<number>; readonly stairs: ReadonlySet<number>; readonly seats: ReadonlySet<number>; readonly windows: ReadonlySet<number> };
const roomCache = new Map<string, RoomTiles>();

const hasLowerWord = (text: string, word: string): boolean => {
  let from = 0;
  const isAlpha = (c: string) => c >= "a" && c <= "z";
  while (from <= text.length - word.length) {
    const idx = text.indexOf(word, from);
    if (idx < 0) return false;
    const before = idx > 0 ? text[idx - 1]! : "";
    const after = idx + word.length < text.length ? text[idx + word.length]! : "";
    if (!isAlpha(before) && !isAlpha(after)) return true;
    from = idx + 1;
  }
  return false;
};

function roomKitTiles(tileset: TilesetDef | undefined): RoomTiles {
  const S = roomSpecOf(tileset);
  const key = `${tileset?.id}|${S ? Object.keys(S.objects).length : 0}`;
  const hit = roomCache.get(key);
  if (hit) return hit;
  const doors = new Set<number>(), stairs = new Set<number>(), seats = new Set<number>(), windows = new Set<number>();
  for (const [id, d] of Object.entries(S?.objects ?? {})) {
    const into = d.stairs ? stairs : d.kind === "door" || d.kind === "sidedoor" || d.use?.includes("travel") ? doors
      : d.use?.includes("sit") ? seats : d.category === "window" || (d.kind === "hang" && hasLowerWord(id, "window")) ? windows : undefined;
    if (into) for (const cell of d.cells) { const t = cell[2]; if (typeof t === "number" && t >= 0) into.add(t); }
  }
  const out = { doors, stairs, seats, windows };
  if (roomCache.size > 64) roomCache.clear();
  roomCache.set(key, out);
  return out;
}

/** 이 타일들이 놓인 칸 가운데 맨 아래 칸(사람이 서서 여는·오르는 쪽). 세로로 이어진 그림은 아래 칸 하나만. */
function bottomCells(map: GameMap, tiles: ReadonlySet<number>): { x: number; y: number }[] {
  if (!tiles.size) return [];
  const m = map as unknown as Record<string, ArrayLike<number> | undefined>;
  const on = (x: number, y: number) => y < map.height && LAYERS.some((layer) => { const t = m[layer]?.[y * map.width + x]; return typeof t === "number" && t >= 0 && tiles.has(t); });
  const out: { x: number; y: number }[] = [];
  for (let y = 0; y < map.height; y++) for (let x = 0; x < map.width; x++) if (on(x, y) && !on(x, y + 1)) out.push({ x, y });
  return out;
}

/** 이 맵의 문 칸 — 건물 입구 칸과 방 키트 문 기물의 맨 아래 칸. */
export function declaredDoorCells(project: Project, map: GameMap): { x: number; y: number }[] {
  const seen = new Set<number>();
  const out: { x: number; y: number }[] = [];
  for (const c of [...buildingEntrances(project, map), ...bottomCells(map, roomKitTiles(project.tilesets[map.tilesetId]).doors)]) {
    const i = c.y * map.width + c.x;
    if (!seen.has(i)) { seen.add(i); out.push({ x: c.x, y: c.y }); }
  }
  return out;
}

/** 이벤트의 명령이 옮겨 가는 맵 id 들. */
function transferMaps(node: unknown, out = new Set<string>()): Set<string> {
  if (Array.isArray(node)) { for (const n of node) transferMaps(n, out); return out; }
  if (!node || typeof node !== "object") return out;
  const cmd = node as { kind?: unknown; mapId?: unknown };
  if (cmd.kind === "transfer" && typeof cmd.mapId === "string") out.add(cmd.mapId);
  for (const v of Object.values(node)) if (v && typeof v === "object") transferMaps(v, out);
  return out;
}

/**
 * 문 이름 이벤트(자물쇠가 달린 문)가 앉아도 되는 문 칸 — 가로로 맞닿은 문 칸은 한 입구다.
 * leadsTo(그 이벤트가 여는 장소의 맵)가 있으면 그 맵으로 가는 이동이 선 입구의 남은 칸만, 없으면 어디로도 이어지지 않는 입구의 칸만.
 * 다른 곳으로 가는 입구의 남은 칸(두 칸 문의 옆 칸)은 남의 건물 문이라 내주지 않는다.
 */
export function stepDoorCells(project: Project, map: GameMap, leadsTo?: string): { x: number; y: number }[] {
  const doors = declaredDoorCells(project, map);
  const key = (x: number, y: number) => y * map.width + x;
  const isDoor = new Set(doors.map((d) => key(d.x, d.y)));
  // 문 칸 위나 바로 앞 칸에 선 이동 이벤트가 그 문의 갈 곳이다.
  const goes = new Map<number, Set<string>>();
  for (const ev of map.events ?? []) {
    const at = isDoor.has(key(ev.x, ev.y)) ? key(ev.x, ev.y) : isDoor.has(key(ev.x, ev.y - 1)) ? key(ev.x, ev.y - 1) : -1;
    const to = at >= 0 ? transferMaps(ev.pages ?? []) : undefined;
    if (to?.size) goes.set(at, new Set([...(goes.get(at) ?? []), ...to]));
  }
  return doors.filter((d) => {
    const to = new Set(goes.get(key(d.x, d.y)) ?? []);
    for (const dir of [-1, 1]) for (let x = d.x + dir; x >= 0 && x < map.width && isDoor.has(key(x, d.y)); x += dir) for (const id of goes.get(key(x, d.y)) ?? []) to.add(id);
    const free = !(map.events ?? []).some((ev) => ev.x === d.x && ev.y === d.y && transferMaps(ev.pages ?? []).size > 0);
    return free && (leadsTo ? to.has(leadsTo) : to.size === 0);
  });
}

/** 지나다니는 그림(문·계단·창·벽걸이)의 타일 — 조사할 물건으로 바닥에 새로 찍지 않는다(place/fixtures). */
export function passageTiles(tileset: TilesetDef | undefined): ReadonlySet<number> {
  const room = roomKitTiles(tileset), surface = tilesetSurface(tileset);
  const hung = Object.values(roomSpecOf(tileset)?.objects ?? {}).filter((d) => d.kind === "hang").flatMap((d) => d.cells.map((c) => c[2])).filter((t): t is number => typeof t === "number" && t >= 0);
  return new Set([...room.doors, ...room.stairs, ...room.windows, ...surface.doors, ...surface.stairs, ...entranceTiles(tileset).keys(), ...hung]);
}

/** 이 맵의 계단 칸(맨 아래 칸) — 방 키트의 계단 기물과 칩셋 표면 계약의 계단. */
export function declaredStairCells(project: Project, map: GameMap): { x: number; y: number }[] {
  const tileset = project.tilesets[map.tilesetId];
  const tiles = new Set([...roomKitTiles(tileset).stairs, ...tilesetSurface(tileset).stairs]);
  return bottomCells(map, tiles);
}

// ── 자리 고르기(place/where.ts)가 읽는 칸 — 건물 · 계단 · 앉는 가구 · 창. 이름표에 그 글자가 들었는지로 읽지 않는다:
//   건물 = 굽기가 건물·벽·지붕이라 적은 타일(역할) + 입구를 적어 둔 구조 키트의 그림 타일 — 바깥에서 「한쪽」「벽 쪽」은 건물 벽 앞이다
//   계단 = 위와 같다(방 키트 계단 기물 + 표면 계약의 계단 칸)
//   앉는 가구 = 방 키트가 앉는 것이라 적은 기물(쓰임 sit) + 이름이 의자·탁자인 것(온전한 낱말 — project/labelWords.ts)
//   창 = 방 키트의 창 기물(갈래 window · 벽걸이인데 id 가 window) + 이름이 「…창」으로 끝나는 것 + 굽기가 창이라 적은 벽 타일(꼬리표)
// 글자로 읽던 때는 「사다리꼴 지붕」이 계단, 「정류장 지붕(기둥 + 벤치)」이 의자, 문에 난 「작은 유리창」이 창이었고 정작 「커튼 창」은 창이 아니었다.
const SEAT_WORDS = ["의자", "걸상", "벤치", "스툴", "탁자", "식탁", "테이블", "chair", "stool", "bench", "table"] as const;
const WINDOW_WORDS = ["창", "창문", "window"] as const;
/** 벽 타일(역할 wall·terrain)에 굽기가 붙인 창 꼬리표 — 소품의 「창」 꼬리표는 무기 창일 수 있어 읽지 않는다(도장 「목검·창 걸이」). */
const WINDOW_TAGS = new Set(["창", "창문", "전망창", "window", "窓"]);

type NamedTiles = { readonly seats: ReadonlySet<number>; readonly windows: ReadonlySet<number>; readonly buildings: ReadonlySet<number>; /** 들어가는 문을 적어 둔 키트(집 한 채)의 그림만 — 방의 벽·지붕 역할 타일은 빼고. */ readonly houses: ReadonlySet<number> };
const BUILDING_ROLES = new Set(["building", "wall", "roof"]);
const namedCache = new Map<string, NamedTiles>();

function namedTiles(tileset: TilesetDef | undefined): NamedTiles {
  const meta = ((tileset as { tileMeta?: unknown } | undefined)?.tileMeta ?? []) as ({ label?: string; role?: string; tags?: readonly string[] } | null | undefined)[];
  const key = `${tileset?.id}|${meta.length}|${((tileset as { structureKits?: readonly Kit[] } | undefined)?.structureKits ?? []).length}`;
  const hit = namedCache.get(key);
  if (hit) return hit;
  const seats = new Set<number>(), windows = new Set<number>(), buildings = new Set<number>();
  const ground = (tile: number): boolean => { const m = meta[tile] as { role?: string; passage?: string } | null | undefined; return !!m && (m.passage === "passable" || m.role === "terrain" || m.role === "empty"); };
  // 구조 키트에는 가구·소품 묶음도 있다 — 들어가는 문을 적어 둔 키트가 건물이다.
  for (const kit of ((tileset as { structureKits?: readonly Kit[] } | undefined)?.structureKits ?? []) as readonly Kit[]) {
    if (!kit.parts?.some((part) => part.kind === "entrance")) continue;
    for (const row of kit.rows ?? []) for (const t of [...(row.tiles ?? []), ...(row.upperTiles ?? [])]) if (typeof t === "number" && t >= 0 && !ground(t)) buildings.add(t);
  }
  const houses = new Set(buildings);
  meta.forEach((m, tile) => {
    if (m?.role && BUILDING_ROLES.has(m.role)) buildings.add(tile);
    if (!m?.label) return;
    if (SEAT_WORDS.some((word) => labelHasWord(m.label!, word))) seats.add(tile);
    if (WINDOW_WORDS.some((word) => labelNames(m.label!, word)) || ((m.role === "wall" || m.role === "terrain") && m.tags?.some((tag) => WINDOW_TAGS.has(tag)))) windows.add(tile);
  });
  const out = { seats, windows, buildings, houses };
  if (namedCache.size > 64) namedCache.clear();
  namedCache.set(key, out);
  return out;
}

/** 칸마다 1 — 그 칸(어느 층이든)에 건물·계단·앉는 가구·창이 놓였다. */
export interface PlaceMarks { readonly buildings: Uint8Array; readonly stairs: Uint8Array; readonly seats: Uint8Array; readonly windows: Uint8Array }

export function placeMarks(project: Project, map: GameMap): PlaceMarks {
  const tileset = project.tilesets[map.tilesetId];
  const kit = roomKitTiles(tileset), named = namedTiles(tileset), surfaceStairs = tilesetSurface(tileset).stairs;
  const n = map.width * map.height;
  const buildings = new Uint8Array(n), stairs = new Uint8Array(n), seats = new Uint8Array(n), windows = new Uint8Array(n);
  const m = map as unknown as Record<string, ArrayLike<number> | undefined>;
  const base = kitBaseTile(tileset);
  for (const layer of LAYERS) {
    const tiles = m[layer];
    if (!tiles) continue;
    for (let i = 0; i < n; i++) {
      const raw = tiles[i];
      if (typeof raw !== "number" || raw < 0) continue;
      const t = base(raw);
      if (named.buildings.has(t)) buildings[i] = 1;
      if (kit.stairs.has(t) || surfaceStairs.has(t)) stairs[i] = 1;
      if (kit.seats.has(t) || named.seats.has(t)) seats[i] = 1;
      if (kit.windows.has(t) || named.windows.has(t)) windows[i] = 1;
    }
  }
  return { buildings, stairs, seats, windows };
}

/**
 * 건물 뒤 띠 — 남쪽으로 세 칸 안에 건물 그림이 있고 북쪽으로 세 칸 안에 맵 끝·막힌 칸이 있는, 깊이 네 칸까지의 걷는 띠(칸마다 1).
 * 여기 선 사람·상자는 지붕 줄 뒤에 숨어 찾지 못한다(2026-11-12 r1s-fun: 곁가지 의뢰인 (2,1)·보물상자 (5,1) 이 공장 지붕 뒤 띠에 섰다). 자리를 고르는 쪽이 피한다.
 */
export function behindBuildingStrip(project: Project, map: GameMap): Uint8Array {
  const w = map.width, h = map.height;
  const houses = namedTiles(project.tilesets[map.tilesetId]).houses;
  const m = map as unknown as Record<string, ArrayLike<number> | undefined>;
  const buildings = new Uint8Array(w * h);
  for (const layer of LAYERS) { const tiles = m[layer]; for (let i = 0; tiles && i < w * h; i++) if (houses.has(tiles[i] ?? -1)) buildings[i] = 1; }
  const out = new Uint8Array(w * h);
  const open = (x: number, y: number) => y >= 0 && y < h && isPassable(project, map, x, y) && !buildings[y * w + x];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    if (!open(x, y)) continue;
    let south = 1, north = 1;
    while (south <= 3 && open(x, y + south)) south += 1;
    while (north <= 3 && open(x, y - north)) north += 1;
    if (south <= 3 && y + south < h && buildings[(y + south) * w + x] && north <= 3 && south + north - 1 <= 4) out[y * w + x] = 1;
  }
  return out;
}

// ── 드나드는 그림 — 「이 칸이 문·계단 그림인가」. 출하 검사(입구 그림 옆 맨바닥)와 맵 잇기·층 이동 도구가 같이 읽는다:
//   건물 키트의 입구 그림 · 방 키트의 문·계단 기물 · 표면 계약의 계단 · 표면 계약의 낱장 문(굽기가 문이라 적은 꼬리표 — 버들항 「집 문」, 성채 「오크 문」)
// 입구를 적어 둔 키트의 나머지 그림은 꼬리표가 문이어도 문이 아니다(그 키트가 어느 칸이 문인지 이미 적었다).
// 이름표 낱말로 읽던 때는 「가문비」「얼음 구멍」「무너진 아치 문」「성벽(활 구멍)」과 설명에 「양개문」이 든 건물의 모든 칸이 문 그림이라,
// 나무 밑 칸에 이은 출입구의 트리거가 나무 위로 올라갔다. 아무것도 적지 않은 칩셋(올린 것 — 표면 선언·입구 키트·방 키트가 없다)만 이름표로 읽는다.
const artCache = new Map<string, ReadonlySet<number> | null>();

/** 이 칩셋의 드나드는 그림 타일. null = 아무것도 적지 않은 칩셋(이름표로 읽는다). */
function entranceArtTiles(tileset: TilesetDef | undefined): ReadonlySet<number> | null {
  const kits = ((tileset as { structureKits?: readonly Kit[] } | undefined)?.structureKits ?? []) as readonly Kit[];
  const meta = ((tileset as { tileMeta?: unknown } | undefined)?.tileMeta ?? []) as Meta[];
  const spec = roomSpecOf(tileset);
  const key = `${tileset?.id}|${meta.length}|${kits.length}|${spec ? Object.keys(spec.objects).length : 0}`;
  const hit = artCache.get(key);
  if (hit !== undefined) return hit;
  const kit = entranceTiles(tileset), room = roomKitTiles(tileset), surface = tilesetSurface(tileset);
  let out: Set<number> | null = null;
  if (surface.declared || kit.size || spec) {
    out = new Set([...kit.keys(), ...room.doors, ...room.stairs, ...surface.stairs]);
    const kitBody = new Set<number>();
    for (const k of kits) {
      if (!k.parts?.some((part) => part.kind === "entrance")) continue;
      for (const row of k.rows ?? []) for (const t of [...(row.tiles ?? []), ...(row.upperTiles ?? [])]) if (typeof t === "number" && t >= 0) kitBody.add(t);
    }
    for (const t of surface.doors) if (!kitBody.has(t)) out.add(t);
  }
  if (artCache.size > 64) artCache.clear();
  artCache.set(key, out);
  return out;
}

/** 이 칸(어느 층이든)에 드나드는 그림이 놓였는가. */
export function isEntranceArt(project: Project, map: GameMap, x: number, y: number): boolean {
  if (x < 0 || y < 0 || x >= map.width || y >= map.height) return false;
  const ts = readTileset(project.tilesets, map.tilesetId);
  const tiles = entranceArtTiles(ts);
  if (!tiles) return isDoorArtCell(project, map, x, y);
  const m = map as unknown as Record<string, ArrayLike<number> | undefined>;
  const base = kitBaseTile(ts);
  return LAYERS.some((layer) => { const t = m[layer]?.[y * map.width + x]; return typeof t === "number" && t >= 0 && tiles.has(base(t)); });
}

/** 드나드는 그림이 놓인 칸(칸 번호 y*w+x) — 「입구 그림 옆 맨바닥에 선 이벤트」 출하 검사(judge/discoverability.ts offArtEntrances)가 맵을 한 번 훑어 읽는다. */
export function entranceArtCells(project: Project, map: GameMap): Set<number> {
  const out = new Set<number>();
  const tiles = entranceArtTiles(readTileset(project.tilesets, map.tilesetId));
  if (tiles && !tiles.size) return out;
  for (let y = 0; y < map.height; y++) for (let x = 0; x < map.width; x++) if (isEntranceArt(project, map, x, y)) out.add(y * map.width + x);
  return out;
}
