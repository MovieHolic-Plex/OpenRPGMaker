// 조수 v2 — 자리 고르기: 자리 낱말(입구·문 앞·«X 옆»…)이나 칸을 «실제로 걸어 닿고 길을 막지 않는 칸»으로 옮긴다. 사람·사건·물건·옮기기가 이 규칙 하나를 쓴다.
import type { Dir, GameMap, Project } from "@/project/types";
import { activeToolLockRegion, type ToolLockRegion } from "@/editor/tools/types";
import { isPassable } from "@/project/collision";
import { terrainReachability } from "@/project/terrainReachability";
import { counterSide, exitThroats, isCounterArt, isShopkeeperName, laneCells } from "./placementRules";
import { labelHasWord } from "@/project/labelWords";
import { Cell, DIRS, eventsOf, transferCells, eventBodyCells, eventBlockers, walkReach, walkStart, dist, shortestPathCells, openness, edgeExitCells, groundBlocks, tileLabel, layers, objectAt } from "./cells";
import { behindBuildingStrip, declaredDoorCells, placeMarks } from "./entrances";
import { roadCells } from "./surface";
import { standableYard } from "@/editor/tools/beodeulSettlementRank";
import { personSpotContext, personSpotCost } from "./personSpot";
import { coveredCell } from "./underRoof";
import { villageSceneByWord } from "@/project/villageKindPlan";

export interface WhereResolution {
  /** 사람이 설 칸 — 물건(footprint)이면 발밑 맨 아래 줄의 왼쪽 칸(generate_missing_object·stamp_tileset_object 의 base). */
  readonly cell: Cell;
  /** 낱말을 못 알아듣거나 못 찾아 기본 자리로 갔을 때의 한 줄. */
  readonly note?: string;
  /** 낱말이 가리킨 자리가 아니라 기본 자리(방 안·시작 근처)로 갔다 — 부르는 쪽이 note 글을 읽지 않고 가른다. */
  readonly fallback?: true;
  /** 그 낱말이 가리킨 기준점(입구면 길이 나가는 가장자리 칸, 문 앞이면 문 칸, «바 옆»이면 바 칸). */
  readonly anchor?: Cell;
  /** 무엇으로 풀었나 한 줄(보고용): 「홀(tavern) 서쪽 벽 앞」「카운터 옆」. */
  readonly how?: string;
  /** 그 자리에서 볼 방향(문지기는 길 쪽). */
  readonly face?: Dir;
  /** 물건이면 발밑(막히는) 칸들. */
  readonly cells?: readonly Cell[];
}

/** 물건 크기: 가로 w 칸, 발밑(막힘) foot 줄, 그 위로 캐릭터 위에 그려지는 over 줄. base = 발밑 맨 아래 줄 왼쪽 칸. */
export interface Footprint {
  readonly w: number;
  readonly foot: number;
  readonly over: number;
}

type Side = "north" | "south" | "east" | "west";

interface RoomRect { readonly name: string; readonly x: number; readonly y: number; readonly w: number; readonly h: number }

interface WhereIntent {
  readonly kind: "entrance" | "plaza" | "door" | "near" | "side" | "wall" | "corner" | "window" | "center" | "default";
  readonly room?: RoomRect;
  readonly roomWord?: string;
  readonly object?: string;
  readonly relation?: "side" | "front" | "back" | "near";
  readonly wall?: Side;
  /** «<건물> 문 앞» 의 건물 낱말(「편의점」) — 맵에 그 이름으로 적힌 건물의 문을 쓴다. */
  readonly building?: string;
}

/** 방 낱말 → 손 도트 실내 방 이름(layout kind). */
const ROOM_WORDS: ReadonlyArray<readonly [RegExp, readonly string[]]> = [
  [/홀|주점|선술집|술집|본관|로비|접객|손님방 ?말고|hall|tavern|lobby|main ?room|bar ?room/i, ["tavern", "hall", "inn_hall", "lobby", "main", "dining", "shop", "pub"]],
  [/부엌|주방|조리실|kitchen/i, ["kitchen"]],
  [/침실|객실|손님방|bedroom|guest ?room/i, ["bedroom", "inn_room", "guest"]],
  [/서재|도서|study|library/i, ["study", "library"]],
  [/창고|저장고|storage|cellar|warehouse/i, ["storage", "cellar", "warehouse"]],
  [/천문|관측|observatory/i, ["observatory"]],
  [/가게|상점|매장|shop|store/i, ["shop", "store"]],
];

/** 물건 낱말 → 타일 이름표에서 찾을 말. */
const OBJECT_ALIASES: ReadonlyArray<readonly [RegExp, readonly string[]]> = [
  [/^바$|바 ?카운터|^bar$|bar counter/i, ["카운터", "counter"]],
  [/카운터|계산대|counter/i, ["카운터", "계산대", "counter"]],
  [/벽난로|난로|fireplace|hearth/i, ["벽난로", "난로", "fireplace"]],
  [/화덕|레인지|오븐|stove|oven/i, ["화덕", "레인지", "오븐", "stove"]],
  [/침대|bed/i, ["침대", "bed"]],
  [/책장|서가|bookshelf|bookcase/i, ["책장", "서가", "bookshelf"]],
  [/우물|well/i, ["우물", "well"]],
  [/분수|fountain/i, ["분수", "fountain"]],
  [/게시판|알림판|notice/i, ["게시판", "알림판", "notice"]],
  [/표지판|팻말|이정표|안내판|sign ?post|^sign$/i, ["표지판", "팻말", "이정표", "안내판", "signpost", "sign"]],
  [/비석|묘비|gravestone|tombstone/i, ["비석", "묘비", "gravestone", "tombstone"]],
  [/계단|stair/i, ["계단", "stair"]],
  [/탁자|테이블|식탁|table/i, ["탁자", "식탁", "테이블", "table"]],
  [/술통|barrel|keg/i, ["술통", "barrel", "keg"]],
  [/창문|창$|window/i, ["창문", "창", "window"]],
];

/**
 * 물건 낱말 → 칩셋이 적어 둔 칸(길 = 표면 계약 · 문 = 건물 입구와 방 키트 문 · 계단 = 계단 기물과 표면 계약).
 * 이름표에서는 겹낱말(흙길·성문·돌계단)이라 낱말로 안 잡히고, 글자로 잡으면 「신문」이 문이다. 꾸미는 말이 앞에 붙어도(「동굴로 가는 길」) 끝 낱말로 읽는다.
 */
const DECLARED_WORDS: ReadonlyArray<readonly [RegExp, "road" | "door" | "stairs"]> = [
  [/(^|\s)(길|도로|골목|road|street|path)$/i, "road"], [/(^|\s)(문|대문|door)$/i, "door"], [/(^|\s)(계단|stairs?)$/i, "stairs"],
];
const declaredKind = (word: string): "road" | "door" | "stairs" | undefined => DECLARED_WORDS.find(([re]) => re.test(word.trim()))?.[1];

function roomsOf(map: GameMap): RoomRect[] {
  const locs = (map.locations ?? []) as unknown as { name?: string; x?: number; y?: number; w?: number; h?: number; tags?: string[] }[];
  return locs
    .filter((l) => typeof l.x === "number" && typeof l.y === "number" && typeof l.w === "number" && typeof l.h === "number" && (l.tags ?? []).includes("hand-layout-room"))
    .map((l) => ({ name: String(l.name ?? ""), x: l.x!, y: l.y!, w: l.w!, h: l.h! }));
}

/** 맵의 장소 기록에서 이 이름의 건물 문 칸 — 기록의 이름이 그 낱말로 시작하고(「편의점 건물」) 메모에 「문 (x,y)」 가 있는 것. */
function namedBuildingDoor(map: GameMap, word: string): Cell | undefined {
  const want = word.replace(/\s+/gu, "").toLowerCase();
  if (!want) return undefined;
  const locs = (map.locations ?? []) as unknown as { name?: string; note?: string; x?: number; y?: number; w?: number; h?: number }[];
  for (const l of locs) {
    const name = String(l.name ?? "").replace(/\s+/gu, "").toLowerCase();
    if (!name || !(name === want || name.startsWith(want) || want.startsWith(name.replace(/건물$/u, "")))) continue;
    const m = /문 \((\d+),(\d+)\)/u.exec(String(l.note ?? ""));
    if (m) return { x: Number(m[1]), y: Number(m[2]) };
  }
  return undefined;
}

function buildingDoorsOf(map: GameMap): Cell[] {
  const locs = (map.locations ?? []) as unknown as { note?: string }[];
  return locs.flatMap((l) => { const m = /문 \((\d+),(\d+)\)/u.exec(String(l.note ?? "")); return m ? [{ x: Number(m[1]), y: Number(m[2]) }] : []; });
}

function inRoom(room: RoomRect, c: Cell, pad = 0): boolean {
  return c.x >= room.x - pad && c.y >= room.y - pad && c.x < room.x + room.w + pad && c.y < room.y + room.h + pad;
}

function parseWhere(map: GameMap, word: string | undefined): WhereIntent {
  const w = (word ?? "").trim().toLowerCase();
  if (!w) return { kind: "default" };
  const rooms = roomsOf(map);
  let room: RoomRect | undefined;
  let roomWord: string | undefined;
  for (const [re, names] of ROOM_WORDS) {
    const m = re.exec(w);
    if (!m) continue;
    roomWord = m[0];
    room = rooms.find((r) => names.some((n) => r.name.toLowerCase().includes(n)));
    // «홀» 은 이름이 달라도 가장 큰 방(손님을 받는 방)이다.
    if (!room && names.includes("tavern") && rooms.length) room = [...rooms].sort((a, b) => b.w * b.h - a.w * a.h)[0];
    break;
  }
  const base = { ...(room ? { room } : {}), ...(roomWord ? { roomWord } : {}) };
  if (/문 ?앞|문앞|현관|doorway|front door/.test(w)) {
    const building = /^(.*?)\s*(?:의\s*)?(?:문 ?앞|문앞|현관|doorway|front door)/u.exec(w)?.[1]?.trim().replace(/^(그|저|이)\s+/u, "");
    return { kind: "door", ...base, ...(building ? { building } : {}) };
  }
  const rel = /^(.*?)\s*(?:의\s*)?(옆|곁|근처|가까이|주변|앞|뒤|beside|next to|near|in front of|behind)/u.exec(w);
  if (rel) {
    let obj = rel[1]!.trim();
    if (roomWord) obj = obj.replace(roomWord, "").trim();
    obj = obj.replace(/^(그|저|이)\s+/u, "").split(/\s+/u).filter(Boolean).slice(-2).join(" ");
    const relation = /앞|in front/.test(rel[2]!) ? "front" : /뒤|behind/.test(rel[2]!) ? "back" : /옆|곁|beside|next/.test(rel[2]!) ? "side" : "near";
    if (obj && /^(입구|출입구|정문|entrance|gate)$/.test(obj)) return { kind: "entrance", ...base };
    if (obj && /^(창|창문|창가|window)$/.test(obj)) return { kind: "window", ...base };
    if (obj && !/^(벽|wall)$/.test(obj)) return { kind: "near", object: obj, relation, ...base };
  }
  if (/입구|성문|정문|출입구|마을 ?어귀|어귀|entrance|gate|entry/.test(w)) return { kind: "entrance", ...base };
  const wall = /(북|남|동|서)\s*쪽?\s*벽|(north|south|east|west)(?:ern)?\s+wall/u.exec(w);
  if (wall) {
    const d = wall[1] ?? wall[2]!;
    const side: Side = /북|north/.test(d) ? "north" : /남|south/.test(d) ? "south" : /동|east/.test(d) ? "east" : "west";
    return { kind: "wall", wall: side, ...base };
  }
  if (/구석|모퉁이|corner/.test(w)) return { kind: "corner", ...base };
  if (/창가|창문|window/.test(w)) return { kind: "window", ...base };
  // 바깥 맵의 「광장 한쪽」 은 광장이다 — 「한쪽」 이 먼저 잡히면 맵 테두리(벽 없음)에 붙는다(2026-10-31 jb1a terra: 촌장이 (0,20) 서쪽 끝 한 칸에 서서 판정자가 한참 찾았다).
  if (!room && /광장|plaza|square/.test(w)) return { kind: "plaza", ...base };
  if (/한\s*쪽|한\s*켠|가장자리|벽\s*쪽|벽가|벽\s*앞|벽\s*옆|\bside\b|edge|along the wall/.test(w)) return { kind: "side", ...base };
  if (/가운데|중앙|한가운데|center|centre|middle/.test(w)) return room ? { kind: "center", ...base } : { kind: "plaza", ...base };
  if (/광장|plaza|square/.test(w)) return { kind: "plaza", ...base };
  if (room) return { kind: "center", ...base };
  return { kind: "default" };
}

function objectAliases(word: string): string[] {
  const out: string[] = [];
  for (const [re, names] of OBJECT_ALIASES) if (re.test(word)) out.push(...names);
  return out.length ? out : [word];
}

/** 이름표가 그 물건을 온전한 낱말로 부르는 칸들의 덩이(가장 그럴듯한 하나) — 글자 포함으로 찾으면 「나무 옆」이 「회칠 벽(나무 격자 창)」, 「문 옆」이 「성문」이었다. */
function findObjectBox(project: Project, map: GameMap, word: string, room: RoomRect | undefined, near: Cell, declared?: Uint8Array): { x0: number; y0: number; x1: number; y1: number; label: string } | undefined {
  const aliases = objectAliases(word).map((a) => a.toLowerCase());
  const ts = project.tilesets[map.tilesetId];
  let best: { x0: number; y0: number; x1: number; y1: number; label: string; score: number } | undefined;
  // 1) structurePlacements 에 기록된 다중 타일 킷(표지판·집·기물)이면 전체 발자국을 그대로 쓴다.
  //    단, declared(문·계단처럼 건물/벽 안의 정확한 칸 표시)가 주어졌을 때는 건물 전체 발자국으로 키우지 않는다.
  if (!declared) for (const p of map.structurePlacements ?? []) {
    const kit = ts?.structureKits?.find((k) => k.id === p.kitId);
    const label = kit?.name ?? p.kitId;
    if (!aliases.some((a) => labelHasWord(label, a) || labelHasWord(p.kitId, a))) continue;
    const x0 = p.x, y0 = p.y, x1 = p.x + p.w - 1, y1 = p.y + p.h - 1;
    if (room && !inRoom(room, { x: Math.floor((x0 + x1) / 2), y: Math.floor((y0 + y1) / 2) }, 1)) continue;
    const score = p.w * p.h * 2 + 4 - dist({ x: (x0 + x1) / 2, y: (y0 + y1) / 2 }, near) * 0.3;
    if (!best || score > best.score) best = { x0, y0, x1, y1, label, score };
  }
  const { lower, lowerOverlay, upper, upperOverlay } = layers(map);
  const hit = new Uint8Array(map.width * map.height);
  const labels = new Map<number, string>();
  const labelCache = new Map<number, boolean>();
  const matches = (t: number | undefined): string | undefined => {
    if (typeof t !== "number" || t < 0) return undefined;
    const label = tileLabel(project, map, t);
    let ok = labelCache.get(t);
    if (ok === undefined) { ok = !!label && aliases.some((a) => labelHasWord(label, a)) && !/바닥|floor/i.test(label); labelCache.set(t, ok); }
    return ok ? label : undefined;
  };
  const hasUpperArt = (idx: number): boolean => ((upperOverlay?.[idx] ?? -1) >= 0) || ((upper?.[idx] ?? -1) >= 0);
  for (let y = 0; y < map.height; y++) for (let x = 0; x < map.width; x++) {
    if (room && !inRoom(room, { x, y }, 1)) continue;
    const i = y * map.width + x;
    const label = matches(upperOverlay?.[i]) ?? matches(upper?.[i]) ?? matches(lowerOverlay?.[i]) ?? matches(lower?.[i]) ?? (declared?.[i] ? word : undefined);
    if (label) { hit[i] = 1; labels.set(i, label); }
  }
  // 8방향 덩이 + 단일 칸만 이름표가 붙은 다중 타일 소품(2×2 표지판 등)은 인접 4방향 윗층 발자국으로 확장한다(최대 4×4).
  const seen = new Uint8Array(hit.length);
  for (let i = 0; i < hit.length; i++) {
    if (!hit[i] || seen[i]) continue;
    const q = [i];
    seen[i] = 1;
    let x0 = Infinity, y0 = Infinity, x1 = -1, y1 = -1;
    for (let k = 0; k < q.length; k++) {
      const j = q[k]!;
      const x = j % map.width, y = (j - x) / map.width;
      x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y);
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
        const nx = x + dx, ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= map.width || ny >= map.height) continue;
        const n = ny * map.width + nx;
        if (hit[n] && !seen[n]) { seen[n] = 1; q.push(n); }
      }
    }
    if (!declared && q.some((idx) => hasUpperArt(idx))) {
      const expSeen = new Set<number>(q);
      const eq = [...q];
      let ex0 = x0, ey0 = y0, ex1 = x1, ey1 = y1;
      for (let k = 0; k < eq.length && expSeen.size <= 12; k++) {
        const j = eq[k]!;
        const x = j % map.width, y = (j - x) / map.width;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
          const nx = x + dx, ny = y + dy;
          if (nx < 0 || ny < 0 || nx >= map.width || ny >= map.height) continue;
          const n = ny * map.width + nx;
          if (expSeen.has(n) || !hasUpperArt(n)) continue;
          const nx0 = Math.min(ex0, nx), nx1 = Math.max(ex1, nx), ny0 = Math.min(ey0, ny), ny1 = Math.max(ey1, ny);
          if (nx1 - nx0 + 1 > 4 || ny1 - ny0 + 1 > 4) continue;
          expSeen.add(n);
          eq.push(n);
          ex0 = nx0; ex1 = nx1; ey0 = ny0; ey1 = ny1;
        }
      }
      x0 = ex0; y0 = ey0; x1 = ex1; y1 = ey1;
    }
    const score = q.length * 2 - dist({ x: (x0 + x1) / 2, y: (y0 + y1) / 2 }, near) * 0.3;
    if (!best || score > best.score) best = { x0, y0, x1, y1, label: labels.get(i) ?? word, score };
  }
  return best;
}

/** 이름으로 찾은 물건의 칸(덩이 맨 아랫줄 가운데 — 플레이어가 마주 보는 칸). 조사 지점처럼 이벤트를 물건 위에 올릴 때 쓴다. */
export function objectCellByName(project: Project, map: GameMap, word: string): { cell: Cell; label: string } | undefined {
  const name = word.trim();
  if (!name) return undefined;
  const box = findObjectBox(project, map, name, undefined, walkStart(project, map)) ?? findEventBox(map, name, undefined, walkStart(project, map), undefined);
  return box ? { cell: { x: Math.floor((box.x0 + box.x1) / 2), y: box.y1 }, label: box.label } : undefined;
}

/** 다른 맵(또는 같은 맵 다른 칸)에서 mapId 로 오는 이동 명령의 도착 칸들. */
export function incomingLandings(project: Project, mapId: string): Cell[] {
  const out: Cell[] = [];
  const seen = new Set<string>();
  const walk = (n: unknown): void => {
    if (Array.isArray(n)) { n.forEach(walk); return; }
    if (!n || typeof n !== "object") return;
    const o = n as { kind?: unknown; mapId?: unknown; x?: unknown; y?: unknown };
    if (o.kind === "transfer" && o.mapId === mapId && typeof o.x === "number" && typeof o.y === "number" && !seen.has(`${o.x},${o.y}`)) { seen.add(`${o.x},${o.y}`); out.push({ x: o.x, y: o.y }); }
    for (const v of Object.values(n)) if (v && typeof v === "object") walk(v);
  };
  for (const m of Object.values(project.maps)) for (const ev of m.events ?? []) walk(ev.pages ?? []);
  return out;
}

/** «촌장 옆»처럼 물건이 아니라 사람·사건 이름을 가리킬 때: 이름에 그 낱말이 든 이벤트의 칸(방 안 것, 기준점에 가까운 것 먼저). */
function findEventBox(map: GameMap, word: string, room: RoomRect | undefined, near: Cell, exceptId: string | undefined): { x0: number; y0: number; x1: number; y1: number; label: string } | undefined {
  const want = word.toLowerCase();
  const hit = eventsOf(map)
    .filter((e) => e.id !== exceptId && (e.id.toLowerCase() === want || (e.name ?? "").toLowerCase().includes(want)) && (!room || inRoom(room, e, 1)))
    .sort((a, b) => dist(a, near) - dist(b, near))[0];
  return hit ? { x0: hit.x, y0: hit.y, x1: hit.x, y1: hit.y, label: hit.name ?? hit.id } : undefined;
}

/**
 * 자리 낱말 → 실제로 걸어 닿는 빈 칸(물건이면 발밑 칸들이 다 비고, 막아도 길이 끊기지 않는 base). 못 찾으면 기본 자리(시작 근처) + note.
 * 알아듣는 낱말: 입구·성문 / 광장·가운데 / 문 앞 / «X 옆·앞·뒤»(카운터·바·벽난로·우물… 칩셋 이름표로 찾는다) /
 * 한쪽·벽 쪽 / 북쪽 벽(남·동·서) / 구석 / 창가 — 방 낱말(홀·부엌·침실…)이 같이 오면 손 도트 실내의 그 방 안에서.
 * avoid: 이미 쓴 칸(다른 사람·컷신 자리). exceptId: 옮기는 이벤트 자신.
 */
export function resolveWhere(
  project: Project,
  map: GameMap,
  word: string | undefined,
  opts: { at?: Cell; avoid?: readonly Cell[]; keepFree?: readonly Cell[]; footprint?: Footprint; role?: string; exceptId?: string; /** at 이 길 위여도 그대로 쓴다 — 부른 쪽이 정한 자리다(제 집 문 옆: place/program.ts programAnchor 가 길을 끊지 않는 칸만 준다). */ roadOk?: boolean; lockRegion?: ToolLockRegion | null } = {},
): WhereResolution {
  const w = map.width;
  const rawLock = opts.lockRegion !== undefined ? opts.lockRegion : activeToolLockRegion(project);
  const lock = rawLock && rawLock.mapId === map.id ? rawLock : null;
  const lockCenter = lock ? { x: Math.floor(lock.x + lock.width / 2), y: Math.floor(lock.y + lock.height / 2) } : null;
  const start = walkStart(project, map);
  const blockers = eventBlockers(map, opts.exceptId);
  const bodies = eventBodyCells(map, opts.exceptId);
  const reach = terrainReachability(project, map, start);
  const transferList = transferCells(map);
  const transfers = new Set(transferList.map((c) => c.y * w + c.x));
  const avoid = new Set((opts.avoid ?? []).map((c) => c.y * w + c.x));
  for (const c of opts.keepFree ?? []) avoid.add(c.y * w + c.x);
  // 다른 맵에서 이 맵으로 오는 이동의 도착 칸에는 이벤트를 두지 않는다 — 커밋이 «월드 그래프 transfer 목적지에 이벤트가 겹칩니다»로 거절한다
  // (2026-10-30 omo-unfinished terra boss-room: 「입구」 컷신 add_event 가 보스 방 도착 칸 (9,21)에 서서 한 번 실패).
  for (const c of incomingLandings(project, map.id)) avoid.add(c.y * w + c.x);
  const playerStart = project.startMapId === map.id ? project.startPos : null;
  const fp = opts.footprint;
  const isObject = !!fp;
  const indoor = (map as unknown as { climate?: { mode?: string } }).climate?.mode === "indoor" || roomsOf(map).length > 0;
  // 계단·앉는 가구·창이 놓인 칸 — 칩셋이 적어 둔 것과 물건 이름으로(place/entrances.ts placeMarks).
  const marks = placeMarks(project, map);

  const inMap = (c: Cell): boolean => c.x >= 0 && c.y >= 0 && c.x < w && c.y < map.height;
  const inLock = (c: Cell): boolean => !lock || (c.x >= lock.x && c.y >= lock.y && c.x < lock.x + lock.width && c.y < lock.y + lock.height);
  const inside = (c: Cell): boolean => inMap(c) && inLock(c);
  // 사람은 차도·선로 칸과 하나뿐인 출구 길목에 서지 않는다(2026-10-25 사용자 규칙·J5). 물건(footprint)도 차도에 놓지 않는다.
  const lanes = laneCells(project, map);
  const throats = fp ? new Set<number>() : exitThroats(project, map);
  const usableCell = (c: Cell): boolean => {
    if (!inside(c)) return false;
    const i = c.y * w + c.x;
    if (!reach[i] || blockers.has(i) || bodies.has(i) || transfers.has(i) || avoid.has(i) || lanes.has(i) || throats.has(i)) return false;
    if (playerStart && c.x === playerStart.x && c.y === playerStart.y) return false;
    // 사람은 시작 칸 바로 위·아래에 세우지 않는다 — 3/4 시점에서 주인공 머리 위에 다른 사람이 올라탄 것처럼 겹쳤다(2026-10-29 야외 VQA vm2 terra jrpg 319·350).
    if (!fp && playerStart && c.x === playerStart.x && Math.abs(c.y - playerStart.y) === 1) return false;
    if ((isObject || indoor) && objectAt(map, c)) return false; // 가구·소품 칸 위에 서거나 놓지 않는다
    return true;
  };
  const footCells = (b: Cell): Cell[] => {
    if (!fp) return [b];
    const out: Cell[] = [];
    for (let dy = 0; dy < fp.foot; dy++) for (let dx = 0; dx < fp.w; dx++) out.push({ x: b.x + dx, y: b.y - dy });
    return out;
  };
  const overCells = (b: Cell): Cell[] => {
    if (!fp) return [];
    const out: Cell[] = [];
    for (let dy = 0; dy < fp.over; dy++) for (let dx = 0; dx < fp.w; dx++) out.push({ x: b.x + dx, y: b.y - fp.foot - dy });
    return out;
  };
  const fits = (b: Cell): boolean => {
    if (!footCells(b).every(usableCell)) return false;
    // 위로 솟은 줄: 맵 안이고 다른 가구 위로 겹치지 않는다(벽 앞이면 벽 면에 걸치는 것은 괜찮다).
    return overCells(b).every((c) => inside(c) && !objectAt(map, c) && !transfers.has(c.y * w + c.x) && !blockers.has(c.y * w + c.x));
  };
  const cells: Cell[] = [];
  for (let y = 0; y < map.height; y++) for (let x = 0; x < w; x++) if (fits({ x, y })) cells.push({ x, y });
  // 바깥 맵의 사람은 맵 끝 칸에 서지 않는다 — 한쪽에서만 말을 걸 수 있고 화면 끝에 숨는다(2026-11-15 r5 «물레강 마을»: 입구 곁 주민이 (41,13) 끝 칸에 섰다). 안쪽에 설 칸이 하나도 없을 때만 남긴다.
  if (!fp && !indoor) { const inner = cells.filter((c) => c.x > 0 && c.y > 0 && c.x < w - 1 && c.y < map.height - 1); if (inner.length) cells.splice(0, cells.length, ...inner); }

  const before = walkReach(project, map, start, blockers);
  const connectedWithout = (block: readonly Cell[]): boolean => {
    if (block.some((c) => c.x === start.x && c.y === start.y)) return false;
    const blocked = new Set(blockers);
    for (const c of block) blocked.add(c.y * w + c.x);
    const after = walkReach(project, map, start, blocked);
    for (let i = 0; i < before.length; i++) if (before[i] && !blocked.has(i) && !after[i]) return false;
    // 물건은 다른 가구(탁자·의자·카운터) 앞의 쓰는 칸을 막지 않는다 — 그 가구 둘레에 걸어 닿는 칸이 하나는 남아야 한다.
    return true;
  };
  // 바깥 맵의 사람은 길 위가 아니라 길가에 선다(2026-10-23 3차 몬스터 마을: 주민 둘이 큰길 한가운데 서서 길을 좁혔다).
  const outdoorRoads = !fp && !indoor ? roadCells(project, map) : undefined;
  // 넓은 흙 마당의 속은 길 한가운데가 아니다(beodeulSettlementRank.standableYard) — 시골 마을의 사람은 마당·문 앞 닳은 자리에 선다. 길 줄기와 문 바로 앞 칸은 여전히 피한다.
  const yardOk = outdoorRoads?.size ? standableYard(map, project.tilesets[map.tilesetId], outdoorRoads) : undefined;
  const roadCost = (c: Cell): number => (!opts.roadOk && outdoorRoads?.has(c.y * w + c.x) && !yardOk?.has(c.y * w + c.x) ? 8 : 0);
  // 실내 사람은 문 곁·가구의 하나뿐인 접근 칸·다른 사람 바로 위아래·양탄자 가운데를 피한다(personSpotCost).
  const spotCtx = !fp && indoor ? personSpotContext(project, map, opts.exceptId) : undefined;
  const spotCost = (c: Cell): number => (spotCtx ? personSpotCost(project, map, c, spotCtx) : 0);
  // 바깥 맵의 사람은 지붕·나무 머리·기둥 머리 그림 밑(걸을 수 있지만 윗층 그림이 덮는 칸)에 서지 않는다 — 가려져 안 보이고, 끝맺음이 한 칸 옮기면
  // 출구 마감 지문이 낡아 다시 돌 횟수를 쓴다(2026-11-13 은행 jrpg-w2: 광장 한가운데 기념 기둥 머리 밑에 선 주민 → 늦게 지은 오프닝이 마감을 못 받음).
  const coverCost = (c: Cell): number => (!fp && !indoor && coveredCell(project, map, c.x, c.y) ? 8 : 0);
  const pick = (score: (c: Cell) => number): Cell | undefined => {
    const ranked = cells.map((c) => ({ c, s: score(c) + roadCost(c) + spotCost(c) + coverCost(c) })).filter((r) => Number.isFinite(r.s)).sort((a, b) => a.s - b.s);
    let tries = 0;
    for (const { c } of ranked) {
      if (++tries > 80) break;
      if (connectedWithout(footCells(c))) return c;
    }
    return undefined;
  };
  const done = (cell: Cell, extra: Omit<WhereResolution, "cell" | "cells">): WhereResolution => ({ cell, ...extra, ...(fp ? { cells: footCells(cell) } : {}) });

  // 칸을 직접 줬으면 가장 가까운 쓸 수 있는 칸. 자리 낱말과 함께 온 (0,0) 은 정한 칸이 아니라 선택 칸을 기본값으로 채운 것이다
  // (GPT 계열 — 「벽난로 앞」 과 at:{0,0} 이 같이 와 낱말을 버리고 맵 모서리 근처에 섰다). 모서리를 가리키려면 낱말 없이 at 만 준다.
  const givenAt = opts.at && !(opts.at.x === 0 && opts.at.y === 0 && word?.trim()) ? opts.at : undefined;
  if (givenAt) {
    const at = givenAt;
    const c = pick((q) => dist(q, at));
    if (c) {
      const moved = c.x !== at.x || c.y !== at.y;
      return done(c, { ...(moved ? { note: `at (${at.x},${at.y}) 은 ${fp ? `${fp.w}×${fp.foot + fp.over} 물건을 놓을 수 없는` : "못 서는"} 칸이라 (${c.x},${c.y}) 로 옮겼다.` } : {}), how: `칸 (${c.x},${c.y})` });
    }
  }

  // 마을 종류의 장면 이름(«대장간 마당»·«그물 말리는 터» — 빌더가 맵에 적어 둔 것): 그 무더기 곁의 설 칸에서 가장 가까운 쓸 수 있는 칸.
  const sceneHit = fp ? undefined : villageSceneByWord(map, word);
  if (sceneHit) {
    const stand = sceneHit.front ?? { x: sceneHit.x + Math.floor(sceneHit.w / 2), y: sceneHit.y + sceneHit.h };
    const box = { x0: sceneHit.x, y0: sceneHit.y, x1: sceneHit.x + sceneHit.w - 1, y1: sceneHit.y + sceneHit.h - 1 };
    const off = (q: Cell) => Math.max(q.x < box.x0 ? box.x0 - q.x : q.x > box.x1 ? q.x - box.x1 : 0, q.y < box.y0 ? box.y0 - q.y : q.y > box.y1 ? q.y - box.y1 : 0);
    const c = pick((q) => (off(q) >= 1 && off(q) <= 3 ? dist(q, stand) : Infinity));
    if (c) return done(c, { anchor: { x: sceneHit.x, y: sceneHit.y }, how: `${sceneHit.label}(${sceneHit.x},${sceneHit.y}) 곁`, face: dirTowardCell(c, { x: Math.round((box.x0 + box.x1) / 2), y: Math.round((box.y0 + box.y1) / 2) }) });
  }

  // 도움 함수: 방 안 칸의 벽 쪽(이웃이 방 밖이거나, 가구 아닌 못 가는 칸·벽 그림).
  const wallish = (x: number, y: number, room: RoomRect | undefined): boolean => {
    // 바깥 맵의 테두리는 벽이 아니다 — 맵 끝 한 칸에 사람을 세우면 한쪽에서만 말을 걸 수 있고 화면 끝에 숨는다(jb1a terra 촌장 (0,20)).
    if (x < 0 || y < 0 || x >= w || y >= map.height) return indoor || !!room;
    if (room && !inRoom(room, { x, y })) return true;
    const c = { x, y };
    if (isPassable(project, map, x, y)) return false;
    // 벽 = 물건 없이 막힌 칸 · 바닥층이 막힌 칸(벽면에 건 그림·창) · 건물 그림 칸. 걸을 수 있는 바닥 위에 선 가구·소품은 벽이 아니다.
    return !objectAt(map, c) || groundBlocks(project, map, c) || !!marks.buildings[y * w + x];
  };
  const wallSides = (b: Cell, room: RoomRect | undefined): Set<Side> => {
    const out = new Set<Side>();
    for (const c of footCells(b)) {
      if (wallish(c.x - 1, c.y, room)) out.add("west");
      if (wallish(c.x + 1, c.y, room)) out.add("east");
      if (wallish(c.x, c.y + 1, room)) out.add("south");
    }
    // 북쪽: 발밑 맨 윗줄(물건이면 위로 솟은 줄 위) 바로 위가 벽.
    const topY = fp ? b.y - fp.foot - fp.over + 1 : b.y;
    for (let dx = 0; dx < (fp?.w ?? 1); dx++) if (wallish(b.x + dx, topY - 1, room) || (fp && fp.over > 0 && wallish(b.x + dx, b.y - fp.foot, room))) out.add("north");
    return out;
  };
  const doors = [...transferList, ...(indoor ? edgeExitCells(map, reach) : [])];
  const doorDist = (b: Cell): number => Math.min(99, ...doors.map((d) => Math.min(...footCells(b).map((c) => dist(c, d)))));
  /** 창 곁 — 옆 칸이 창이거나, 제 줄·옆 줄에서 위로 벽 칸만 지나 세 칸 안에 창(창은 벽면 윗줄에 걸리고, 창 바로 밑은 흔히 가구다). */
  const byWindow = (b: Cell, room: RoomRect | undefined): boolean => touches(b, marks.windows) || footCells(b).some((c) => [-1, 0, 1].some((dx) => {
    const x = c.x + dx;
    if (x < 0 || x >= w) return false;
    for (let y = c.y - 1; y >= 0 && y >= c.y - 3; y--) {
      if (marks.windows[y * w + x]) return true;
      if (!wallish(x, y, room)) return false;
    }
    return false;
  }));
  /** 문 칸과 그 앞 depth 칸 — 칩셋이 적어 둔 문(건물 입구·방 키트 문). */
  const doorSpots = (depth: number): Uint8Array => {
    const mask = new Uint8Array(w * map.height);
    for (const d of declaredDoorCells(project, map)) for (let dy = 0; dy <= depth && d.y + dy < map.height; dy++) mask[(d.y + dy) * w + d.x] = 1;
    return mask;
  };
  const touches = (b: Cell, mask: Uint8Array): boolean => footCells(b).some((c) => DIRS.some(([dx, dy]) => {
    const n = { x: c.x + dx, y: c.y + dy };
    return inMap(n) && !!mask[n.y * w + n.x];
  }));

  const intent = parseWhere(map, word);
  const room = intent.room;
  const roomName = room ? `${intent.roomWord ?? room.name}(${room.name})` : "";
  const roomOk = (b: Cell): boolean => !room || footCells(b).every((c) => inRoom(room, c));
  if (intent.roomWord && !room) {
    // 방 낱말을 알아들었지만 이 맵에 그 방 기록이 없다 — 맵 전체에서 푼다.
  }
  const sideName: Record<Side, string> = { north: "북쪽 벽", south: "남쪽 벽", east: "동쪽 벽", west: "서쪽 벽" };

  // 가게 주인은 카운터 뒤(북쪽)에 선다 — 「카운터 앞」이라 써도 손님 자리(남쪽)에 세우지 않는다(2026-10-25 J6: 무기점 주인이 빈 바닥 너머로 말했다).
  const keeper = !fp && isShopkeeperName(`${opts.role ?? ""}`);
  if (keeper && intent.kind !== "near" && intent.kind !== "entrance" && intent.kind !== "door" && indoor) {
    const behind = cells.filter((c) => counterSide(project, map, c) === "behind" && (!room || inRoom(room, c)));
    const c = behind.length ? pick((q) => (counterSide(project, map, q) === "behind" && (!room || inRoom(room, q)) ? dist(q, start) * 0.05 : Infinity)) : undefined;
    if (c) return done(c, { how: "카운터 뒤(주인 쪽)", face: "down" });
  }
  if (intent.kind === "near" && intent.object) {
    const centre = room ? { x: room.x + room.w / 2, y: room.y + room.h / 2 } : start;
    const declared = declaredKind(intent.object);
    if (declared === "road") {
      // 「길 옆」 = 길가: 길 칸에 붙은, 길이 아닌 칸. 길은 맵을 가로질러 덩이의 «옆»이 없다.
      const roads = roadCells(project, map);
      const roadBeside = (q: Cell): Cell | undefined => DIRS.map(([dx, dy]) => ({ x: q.x + dx, y: q.y + dy })).find((n) => inside(n) && roads.has(n.y * w + n.x));
      const c = roads.size ? pick((q) => (roomOk(q) && !footCells(q).some((f) => roads.has(f.y * w + f.x)) && footCells(q).some(roadBeside) ? Math.abs(dist(q, centre) - 4) * 0.2 - Math.min(openness(reach, map, q), 14) * 0.05 : Infinity)) : undefined;
      if (c) return done(c, { anchor: roadBeside(c) ?? c, how: "길가(길 칸 곁)", face: dirTowardCell(c, roadBeside(c) ?? c) });
    }
    // 문은 문 칸과 그 앞 칸이 한 덩이다 — 「문 옆」은 문 앞 칸의 옆이라 드나드는 칸을 막지 않는다.
    const spots = declared === "stairs" ? marks.stairs : declared === "door" ? doorSpots(1) : undefined;
    const box = findObjectBox(project, map, intent.object, room, centre, spots) ?? findEventBox(map, intent.object, room, centre, opts.exceptId);
    if (box) {
      const cx = (box.x0 + box.x1) / 2;
      const counterBox = isCounterArt(project, map, box.x0, box.y1);
      let rel = keeper && counterBox ? "back" : intent.relation ?? "near";
      const score = (b: Cell): number => {
        if (!roomOk(b)) return Infinity;
        const feet = footCells(b);
        const fx0 = Math.min(...feet.map((f) => f.x)), fx1 = Math.max(...feet.map((f) => f.x));
        const fy0 = Math.min(...feet.map((f) => f.y)), fy1 = Math.max(...feet.map((f) => f.y));
        const gapX = fx1 < box.x0 ? box.x0 - fx1 : fx0 > box.x1 ? fx0 - box.x1 : 0;
        const gapY = fy1 < box.y0 ? box.y0 - fy1 : fy0 > box.y1 ? fy0 - box.y1 : 0;
        let s: number;
        if (rel === "side") s = gapX === 0 || gapY > 1 ? Infinity : (gapX - 1) * 2 + Math.abs(fy1 - box.y1) * 0.5;
        else if (rel === "front") s = fy0 <= box.y1 || gapX > 1 ? Infinity : (fy0 - box.y1 - 1) * 1.5 + Math.abs((fx0 + fx1) / 2 - cx) * 0.3;
        else if (rel === "back") s = fy1 >= box.y0 || gapX > 1 ? Infinity : (box.y0 - fy1 - 1) * 1.5 + Math.abs((fx0 + fx1) / 2 - cx) * 0.3;
        else s = Math.max(gapX, gapY) === 0 ? Infinity : Math.max(gapX, gapY) - 1 + (gapX && gapY ? 0.5 : 0);
        if (!Number.isFinite(s) || Math.max(gapX, gapY) > 3) return Infinity;
        // 문이 길로 바로 열리는 거리: 건물 벽 바로 밑 길 칸은 길 한가운데가 아니다 — 길 값 때문에 문에서 세 칸 떨어진 집 사이 틈에 섰다.
        const shoulder = declared === "door" && !!outdoorRoads?.has(b.y * w + b.x) && b.y > 0 && !!marks.buildings[(b.y - 1) * w + b.x];
        return s + (doorDist(b) < 3 ? 6 : 0) + (isObject && touches(b, marks.seats) ? 2 : 0) + (touches(b, marks.stairs) ? 4 : 0) - (shoulder ? 6 : 0);
      };
      let c = pick(score);
      // 그 쪽(옆·앞·뒤)이 벽·가구로 막혔으면 둘레 아무 쪽(근처)으로 — 부엌 화덕은 옆이 다 조리대다.
      if (!c && rel !== "near") { rel = "near"; c = pick(score); }
      const relWord = rel === "side" ? "옆" : rel === "front" ? "앞" : rel === "back" ? "뒤" : "근처";
      if (c) return done(c, { anchor: { x: box.x0, y: box.y0 }, how: `${roomName ? `${roomName} ` : ""}${box.label}(${box.x0},${box.y0}) ${relWord}`,
        face: dirTowardCell(c, { x: Math.round(cx), y: Math.round((box.y0 + box.y1) / 2) }) });
    }
    // 물건을 못 찾으면 방 낱말만으로(아래).
  }

  if (intent.kind === "entrance") {
    // 길이 맵 밖으로 나가는 곳: 가장자리에서 걸어 닿는 길 칸(없으면 가장자리 칸) — 시작에서 가장 가까운 것.
    const roads = roadCells(project, map);
    const edge = edgeExitCells(map, reach);
    const roadEdge = edge.filter((c) => roads.has(c.y * w + c.x));
    const exit = (roadEdge.length ? roadEdge : edge).sort((a, b) => dist(a, start) - dist(b, start))[0];
    if (exit) {
      const onRoad = shortestPathCells(project, map, exit, start, blockers);
      const adjRoad = (q: Cell): Cell | undefined => DIRS.map(([dx, dy]) => ({ x: q.x + dx, y: q.y + dy })).find((n) => inside(n) && (roads.size ? roads.has(n.y * w + n.x) : onRoad.has(n.y * w + n.x)));
      const c = pick((q) => {
        if (fp && !roomOk(q)) return Infinity;
        const d = dist(q, exit);
        const i = q.y * w + q.x;
        const isRoad = roads.has(i) || onRoad.has(i);
        const beside = !!adjRoad(q);
        const onEdge = q.x === 0 || q.y === 0 || q.x === w - 1 || q.y === map.height - 1;
        return Math.abs(d - 2.5) + (isRoad ? 8 : 0) + (beside ? 0 : 4) + (onEdge ? 2 : 0) + (objectAt(map, q) ? 3 : 0) - Math.min(openness(reach, map, q), 14) * 0.05;
      });
      if (c) {
        // 길을 따라 마을 안쪽을 본다(들어오는 길 옆에 서서 안쪽 길을 지킨다): 입구에서 길로 5칸쯤 들어간 칸 쪽.
        const inner = [...onRoad].map((i) => ({ x: i % w, y: Math.floor(i / w) })).sort((a, b) => Math.abs(dist(a, exit) - 5) - Math.abs(dist(b, exit) - 5))[0];
        const face = inner && (inner.x !== exit.x || inner.y !== exit.y) ? dirTowardCell(exit, inner) : adjRoad(c) ? dirTowardCell(c, adjRoad(c)!) : undefined;
        return done(c, { anchor: exit, how: `입구 — 길이 맵 밖으로 나가는 (${exit.x},${exit.y}) 곁 길가, 마을 안쪽을 봄`, ...(face ? { face } : {}) });
      }
    }
  } else if (intent.kind === "plaza") {
    const centre = lockCenter ?? { x: Math.floor(w / 2), y: Math.floor(map.height / 2) };
    const c = pick((q) => -openness(reach, map, q, 2) + dist(q, centre) * 0.4);
    if (c) return done(c, { anchor: centre, how: "광장(트인 한가운데)" });
  } else if (intent.kind === "door") {
    // «편의점 문 앞»: 맵이 그 이름으로 적어 둔 건물(거리·마을 빌더의 장소 기록 — 「편의점 건물」, 「문 (27,9)」)의 문 — 그 건물이 없을 때만 가까운 문.
    // 왜(2026-11-16 r7 R6 · N4): 거리 빌더가 «편의점 문 (27,9)» 를 결과에 적은 바로 뒤 add_people 이 같은 낱말을 못 찾아 넷을 시작 근처에 두었다.
    const named = intent.building ? namedBuildingDoor(map, intent.building) : undefined;
    const linked = (indoor ? doors : transferList).filter((d) => reach[d.y * w + d.x]);
    // 이어진 문(이동 이벤트)이 없는 바깥 맵이면 장소 기록의 건물 문들 가운데 가까운 것.
    const recorded = !indoor && !linked.length ? buildingDoorsOf(map) : [];
    const doorList = named ? [named] : (linked.length ? linked : recorded).sort((a, b) => dist(a, start) - dist(b, start));
    const door = doorList[0];
    if (door) {
      const c = pick((q) => {
        const d = dist(q, door);
        const inFront = q.x === door.x && (q.y === door.y + 1 || q.y === door.y - 1);
        return Math.abs(d - 2) + (inFront ? 5 : 0) + (d > 4 ? 20 : 0);
      });
      const unnamed = intent.building && !named ? ` — 이 맵에 「${intent.building}」 건물이 없어 가장 가까운 문` : "";
      if (c) return done(c, { anchor: door, how: `문 (${door.x},${door.y}) 앞${unnamed}` });
    }
  } else if (intent.kind === "side" || intent.kind === "wall" || intent.kind === "corner" || intent.kind === "window") {
    const want = intent.wall;
    // 건물 벽 앞에 설 때 드나드는 문 앞 두 칸과, 바깥 맵의 가장자리 칸(화면 끝에 숨는다)은 피한다.
    const doorway = doorSpots(2);
    const awkward = (b: Cell): boolean => footCells(b).some((c) => !!doorway[c.y * w + c.x] || (!indoor && (c.x === 0 || c.y === 0 || c.x === w - 1 || c.y === map.height - 1)));
    const midY = room ? room.y + room.h / 2 : map.height / 2;
    const midX = room ? room.x + room.w / 2 : w / 2;
    const span = room ? Math.max(room.w, room.h) : Math.max(w, map.height);
    const c = pick((b) => {
      if (!roomOk(b)) return Infinity;
      const sides = wallSides(b, room);
      let s: number;
      if (intent.kind === "wall") s = sides.has(want!) ? 0 : Infinity;
      else if (intent.kind === "corner") s = (sides.has("west") || sides.has("east")) && (sides.has("north") || sides.has("south")) ? (sides.has("south") ? 2 : 0) : Infinity;
      else if (intent.kind === "window") s = byWindow(b, room) ? 0 : sides.size ? 5 : Infinity;
      // 한쪽: 옆벽(동·서)이 먼저, 북벽은 다음, 문이 있는 남벽은 마지막.
      else s = sides.has("west") || sides.has("east") ? 0 : sides.has("north") ? 1.5 : sides.has("south") ? 4 : Infinity;
      if (!Number.isFinite(s)) return Infinity;
      const along = intent.kind === "wall" && (want === "north" || want === "south") ? Math.abs(b.x + (fp?.w ?? 1) / 2 - midX) : Math.abs(b.y - midY);
      return s + (doorDist(b) < 4 ? 8 : 0) + (awkward(b) ? 8 : 0) + (touches(b, marks.seats) ? 3 : 0) + (touches(b, marks.stairs) ? 5 : 0) + (along / span) * 2;
    });
    if (c) {
      const sides = [...wallSides(c, room)].filter((s) => s !== "south" || intent.wall === "south");
      // 창이 없는 맵에서 「창가」는 벽 앞이다 — 창가라고 보고하지 않는다(창 없는 무덤·오아시스 물가가 「창가」로 적혔다).
      const noWindow = intent.kind === "window" && !byWindow(c, room);
      const label = intent.kind === "wall" ? sideName[want!] : intent.kind === "corner" ? "구석" : intent.kind === "window" && !noWindow ? "창가" : `한쪽(${sides.map((s) => sideName[s]).join("·") || "벽"} 앞)`;
      const face: Dir | undefined = sides.includes("west") ? "right" : sides.includes("east") ? "left" : sides.includes("north") ? "down" : undefined;
      return done(c, { how: `${roomName ? `${roomName} ` : ""}${label}`, ...(face ? { face } : {}),
        ...(noWindow ? { note: `No window stands by a free cell ${room ? `in ${roomName}` : "on this map"} — '${word}' went to a wall at (${c.x},${c.y}) instead.`, fallback: true as const } : {}) });
    }
  } else if (intent.kind === "center" && room) {
    const centre = { x: Math.floor(room.x + room.w / 2), y: Math.floor(room.y + room.h / 2) };
    const c = pick((b) => (roomOk(b) ? dist(b, centre) - Math.min(openness(reach, map, b), 14) * 0.05 + (doorDist(b) < 3 ? 6 : 0) : Infinity));
    if (c) return done(c, { anchor: centre, how: `${roomName} 가운데` });
  }

  // 방 낱말만 알아들은 경우: 그 방 안에서 기본(벽 쪽·문에서 먼 곳).
  if (room) {
    const centre = { x: Math.floor(room.x + room.w / 2), y: Math.floor(room.y + room.h / 2) };
    const c = pick((b) => (roomOk(b) ? (wallSides(b, room).size ? 0 : 2) + (doorDist(b) < 4 ? 8 : 0) + dist(b, centre) * 0.1 : Infinity));
    if (c) {
      const missed = intent.kind !== "default" && intent.kind !== "center";
      return done(c, { how: `${roomName} 안`, ...(missed ? { note: `'${word}' 의 자리를 ${roomName} 에서 못 찾아 그 방 안 (${c.x},${c.y}) 에 두었다.`, fallback: true as const } : {}) });
    }
  }

  // 기본: 들어서는 칸 근처(3~4칸), 트인 곳. 시작 맵이 아니면 «시작» 은 가장 큰 걸음 덩이의 왼쪽 위 칸일 뿐이라 들어오는 칸에서 잰다 — 건물 뒤 띠는 피한다.
  // 청사진 단계 이벤트(role "event")는 전처럼 start 에서 잰다 — 종류를 안 적은 옛 청사진의 단계가 전부 문 앞 한 줄에 모였다(명세 은행 jrpg-v2: 길 60칸 → 13칸).
  // 방 안도 전과 같다 — 지붕 뒤 띠는 바깥 맵의 일이고, 방에서는 문 앞으로 당겨진 사람이 단계 사람 곁을 막았다(jrpg-x1 「강지기의 집」).
  const arrive = lockCenter ?? (playerStart || opts.role === "event" || indoor ? start : incomingLandings(project, map.id).find((q) => inside(q) && reach[q.y * w + q.x]) ?? start);
  const strip = indoor ? undefined : behindBuildingStrip(project, map);
  const c = pick((q) => (lockCenter ? dist(q, lockCenter) : Math.abs(dist(q, arrive) - 3.5)) - Math.min(openness(reach, map, q), 14) * 0.05 + (objectAt(map, q) ? 3 : 0) + (strip?.[q.y * w + q.x] ? 12 : 0));
  if (c) {
    const miss = intent.kind === "default" ? (word ? `자리 낱말 '${word}' 을 몰라` : undefined) : `'${word}' 자리를 이 맵에서 못 찾아`;
    return done(c, { how: lockCenter ? "선택 영역 안" : "시작 근처", ...(miss ? { note: `${miss} ${lockCenter ? "선택 영역 안" : "시작 지점 근처"} (${c.x},${c.y}) 에 두었다.`, fallback: true as const } : {}) });
  }
  return done(lockCenter ?? start, { note: fp ? `${fp.w}×${fp.foot + fp.over} 물건을 길을 막지 않고 놓을 빈 바닥을 못 찾았다.` : "걸어 닿는 빈 칸을 못 찾았다.", fallback: true });
}

function dirTowardCell(from: Cell, to: Cell): Dir {
  const dx = to.x - from.x, dy = to.y - from.y;
  if (Math.abs(dx) >= Math.abs(dy) && dx !== 0) return dx > 0 ? "right" : "left";
  return dy < 0 ? "up" : "down";
}
