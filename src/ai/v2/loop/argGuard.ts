// H2 — 도구 호출 전 인자 검사·보정과, 거절 뒤 결정적 다시 부르기(할 일 고리 갈고리).
// 모델이 읽는 고침·돌려보냄 글은 영어다(2026-10-30 사용자 결정 — 싼 모델은 영어 되먹임을 더 잘 쓴다). 도구 거절 문장을 가르는 정규식은 한국어 그대로.
//
// 왜(2026-10-30 omo-loop-1030b terra 판, 도구 실패 원문을 센 것): 싼 모델은 도구 자체가 아니라 «인자 모양»에서 무너졌다.
//   · create_transfer_pair 에 doorAt 을 출입구(x,y)와 같은 칸으로(74건) — 규칙은 doorAt=(x,y-1)
//   · place_field_enemy 에 스키마의 모든 칸을 기본값으로(patrol·graphic·빈 directions, 110건) — 「관계없는 칸」 거절
//   · upsert_troop 에 members:[] 를 같이 보내 enemyIds 가 지워짐(14건) · upsert_item repelSteps:0 · referencePurpose:""
//   · stamp_object 를 맵 밖(19,-4)에(42건) · 이동 도착 칸을 덮어 무결성 거부(42건) · 완성된 집 위(18건)
//   · get_event 에 이벤트 이름이나 다른 맵 id(8건)
// 규칙은 각 도구의 검증 글(거절 문장)에서 뽑아 이 파일 한 곳(PRE_RULES·RETRY_RULES)에 모은다.
//   - 답이 하나뿐이면 조용히 고쳐 실행하고 결과에 「고침: …」을 붙인다(arg_fix · retry_fix).
//   - 아니면 실행하지 않고 고친 호출 예시를 돌려준다(arg_reject).
// 이 층은 모델이 «흔히 저지르는 모양»을 잡는다 — 도구 자체 정규화(도구가 빈 members 로 enemyIds 를 지우는 것 등)는 도구 쪽 몫이다.
import type { GameEvent, GameMap, Project } from "@/project/types";
import { isPassable } from "@/project/collision";
import { getTool } from "@/editor/tools/toolRegistry";
import { flatWrapperShape } from "../tools/flatWrapper";
import { activeToolLockRegion } from "@/editor/tools/types";
import { resolveObject } from "@/editor/tools/sharedObjectTools";
import { isBuildingKit } from "@/editor/tools/buildingSite";
import { SEED_START_MAP_ID } from "@/editor/tools/startOnBuiltMap";
import { PIXEL_ZOOM_SNAP_MAX_HEIGHT, pixelSnappedCameraZoom, resolveCameraZoom } from "@/project/cameraZoom";
import { projectReferenceTileSize } from "@/project/mapViewScale";
import { PLAY_RESOLUTION_LIMITS, resolvePlayResolution } from "@/project/playResolution";
import {
  ADAPTIVE_DEFAULT_MAX_HEIGHT,
  ADAPTIVE_DEFAULT_MAX_WIDTH,
  isAdaptiveDefaultEligible,
  resolvePlaySurfaceScaleMode,
} from "@/project/playSurfaceScaleMode";
import { isEntranceArt } from "../place/entrances";
import { nameScore } from "../todo/names";

type Obj = Record<string, unknown>;
type Schema = { type?: string | string[]; properties?: Record<string, Schema>; required?: readonly string[]; items?: Schema; enum?: readonly unknown[] };
type Cell = { x: number; y: number };

/** 편집기 레지스트리 도구인가(v2 동사가 아니라 빌려 쓰는 도구). 기본값 걷어 내기는 이쪽에만 — v2 동사는 명세를 스스로 읽는다. */
export const isRegistryTool = (name: string): boolean => { try { return !!getTool(name); } catch { return false; } };

const isObj = (v: unknown): v is Obj => !!v && typeof v === "object" && !Array.isArray(v);
const num = (v: unknown): number | undefined => typeof v === "number" && Number.isFinite(v) ? v : typeof v === "string" && /^-?\d+$/u.test(v.trim()) ? Number(v) : undefined;
const clone = <T>(v: T): T => JSON.parse(JSON.stringify(v)) as T;

/**
 * 선택 enum 칸에 온 "none" 이 «비워 둔다» 는 뜻인가 — 도구의 진짜 enum 에 "none" 이 없을 때만.
 * 값 하나짜리 선택 enum 은 v2 가 "none" 을 더해 보여 준다(tools/toolExposure withNone); 진짜 값이 "none" 인 칸(날씨 none 등)은 건드리지 않는다.
 */
const unsetWord = (real: Schema | undefined, v: unknown): boolean => v === "none" && Array.isArray(real?.enum) && !real.enum.includes("none");

function pruneDefaults(schema: Schema | undefined, value: unknown, real?: Schema): { value: unknown; removed: string[] } {
  const removed: string[] = [];
  // 스마트 LLM 은 0/false/""/[] 를 의도적으로 보낼 수 있으므로(대량 초기화·끄기 등),
  // v2 스키마가 1-값 선택 enum 에 합성해 넣은 "none" 비움 표지(toolExposure.withNone)만 걷어 낸다.
  const walk = (s: Schema | undefined, r: Schema | undefined, v: unknown, p: string): unknown => {
    const itemS = s?.items ?? r?.items;
    if (Array.isArray(v)) return itemS ? v.map((x, i) => walk(s?.items, r?.items, x, `${p}[${i}]`)) : v;
    const props = s?.properties ?? r?.properties;
    if (!isObj(v) || !props) return v;
    const required = new Set((s?.properties ? s.required : r?.required) ?? []);
    const out: Obj = {};
    for (const [k, child] of Object.entries(v)) {
      const cs = props[k];
      const cr = r?.properties?.[k];
      const at = p ? `${p}.${k}` : k;
      if (cs && !required.has(k) && unsetWord(cr, child)) {
        removed.push(at);
        continue;
      }
      const next = cs ? walk(s?.properties?.[k], cr, child, at) : child;
      if (cs && !required.has(k) && isObj(next) && !Object.keys(next).length && isObj(child) && Object.keys(child).length) {
        removed.push(at);
        continue;
      }
      out[k] = next;
    }
    return out;
  };
  return { value: walk(schema, real, value, ""), removed };
}

// ───────────── 프로젝트 조회 ─────────────

const eventsOf = (map: GameMap | undefined): GameEvent[] => (map?.events ?? []) as GameEvent[];
export function findMapId(project: Project, ref: unknown): string | undefined {
  if (typeof ref !== "string" || !ref.trim()) return undefined;
  if (project.maps[ref]) return ref;
  const scored = Object.values(project.maps).map((m) => ({ id: m.id, s: nameScore(ref, m.name) })).filter((c) => c.s > 0);
  const best = Math.max(0, ...scored.map((c) => c.s));
  const top = scored.filter((c) => c.s === best);
  return best && top.length === 1 ? top[0]!.id : undefined;
}
/** 이벤트 id 로 찾기: 그 맵 → 모든 맵(하나뿐일 때) → 그 맵의 이름 같은 이벤트(하나뿐일 때). */
export function locateEvent(project: Project, mapId: string | undefined, ref: string): { mapId: string; eventId: string; how: string } | undefined {
  const map = mapId ? project.maps[mapId] : undefined;
  if (map && eventsOf(map).some((e) => e.id === ref)) return { mapId: map.id, eventId: ref, how: "" };
  const holders = Object.values(project.maps).filter((m) => eventsOf(m).some((e) => e.id === ref));
  if (holders.length === 1) return { mapId: holders[0]!.id, eventId: ref, how: `event ${ref} is on ${holders[0]!.name ?? holders[0]!.id} (${holders[0]!.id})` };
  const pool = map ? [map] : Object.values(project.maps);
  const named = pool.flatMap((m) => eventsOf(m).filter((e) => nameScore(ref, e.name) === 3).map((e) => ({ m, e })));
  if (named.length === 1) return { mapId: named[0]!.m.id, eventId: named[0]!.e.id, how: `"${ref}" is an event name — its id is ${named[0]!.e.id}` };
  return undefined;
}
export function eventListLine(project: Project, mapId: string | undefined, limit = 12): string {
  const map = mapId ? project.maps[mapId] : undefined;
  if (!map) return "";
  return eventsOf(map).slice(0, limit).map((e) => `${e.id}${e.name ? `(${e.name})` : ""}`).join(", ");
}
const inBounds = (map: GameMap, x: number, y: number) => x >= 0 && y >= 0 && x < map.width && y < map.height;

// ───────────── 규칙 표 ─────────────

type PreOutcome = { kind: "ok"; args: unknown; notes: string[] } | { kind: "reject"; message: string };
interface PreRule {
  /** 이 규칙이 보는 도구(정규식 또는 이름) */
  readonly tool: RegExp;
  /** 규칙 이름(기록용) — 원래 거절 글 요지 */
  readonly id: string;
  readonly apply: (args: Obj, project: Project) => { args?: Obj; note?: string; reject?: string } | undefined;
}

/** create_transfer_pair 한 끝: doorAt 은 문 하단 칸, 출입구(x,y)는 바로 남쪽(x=doorAt.x, y=doorAt.y+1). 어긋나면 걸을 수 있는 쪽으로 맞춘다. */
function fixTransferEnd(project: Project, end: unknown, label: string): { end?: Obj; note?: string } {
  if (!isObj(end) || !isObj(end.doorAt)) return {};
  const x = num(end.x), y = num(end.y), dx = num(end.doorAt.x), dy = num(end.doorAt.y);
  if (x === undefined || y === undefined || dx === undefined || dy === undefined) return {};
  if (dx === x && dy === y - 1) return {};
  const map = typeof end.mapId === "string" ? project.maps[end.mapId] : undefined;
  const walk = (cx: number, cy: number) => !!map && inBounds(map, cx, cy) && isPassable(project, map, cx, cy);
  // x,y 가 걸을 수 있는 문턱·계단 그림 자체인데 doorAt 에 같은 칸을 넣은 경우, 위쪽 벽을 문으로 오판하지 않도록 doorAt 만 뺀다.
  if (dx === x && dy === y && map && walk(x, y) && isEntranceArt(project, map, x, y) && !isEntranceArt(project, map, x, y - 1)) {
    const { doorAt: _d, ...rest } = end;
    return { end: rest, note: `${label}: (${x},${y}) is a walkable entrance cell itself — removed redundant doorAt` };
  }
  // 후보 ① 출입구(x,y)를 지키고 문을 그 위 칸으로 ② 문을 지키고 출입구를 그 아래 칸으로. 출입구 칸이 걸을 수 있는 것만.
  // 단, (x,y-1)이 문 그림이 아니고 (dx,dy)가 다른 방향(동/서/남)에 인접해 있으면 엉뚱한 북쪽 칸으로 강제 덮어쓰지 않고 doorAt 을 뺀다.
  const northIsDoor = !!map && inBounds(map, x, y - 1) && (isEntranceArt(project, map, x, y - 1) || !walk(x, y - 1));
  const keepEntry = walk(x, y) && northIsDoor ? { ...end, doorAt: { x, y: y - 1 } } : undefined;
  const keepDoor = walk(dx, dy + 1) ? { ...end, x: dx, y: dy + 1 } : undefined;
  if (keepEntry) return { end: keepEntry, note: `${label}: doorAt (${dx},${dy}) was not directly above the entrance (${x},${y}) — doorAt set to (${x},${y - 1})` };
  if (keepDoor) return { end: keepDoor, note: `${label}: entrance (${x},${y}) moved to (${dx},${dy + 1}), directly below the door (${dx},${dy})` };
  // 둘 다 못 걸으면 doorAt 을 뺀다 — 도구가 걸어 닿는 가장 가까운 칸으로 옮겨 잇는다.
  const { doorAt: _d, ...rest } = end;
  return { end: rest, note: `${label}: neither doorAt (${dx},${dy}) nor entrance (${x},${y}) could be aligned — removed doorAt (the tool links at the nearest walkable cell)` };
}

/** 기물 하나의 칸 상자와 입구(있으면). 못 풀면 undefined. */
function objectBox(project: Project, objectId: unknown): { w: number; h: number; entrances: Cell[]; building: boolean } | undefined {
  if (typeof objectId !== "string") return undefined;
  try {
    const r = resolveObject(project, objectId);
    return { w: r.pattern.width, h: r.pattern.height, building: isBuildingKit(r.kit), entrances: (r.entrances ?? []).map((p) => ({ x: Number((p as { x?: number }).x ?? 0), y: Number((p as { y?: number }).y ?? 0) })) };
  } catch { return undefined; }
}
const PRE_RULES: readonly PreRule[] = [
  {
    tool: /^create_transfer_pair$/u, id: "transfer-doorAt",
    apply(args, project) {
      const a = fixTransferEnd(project, args.a, "A"), b = fixTransferEnd(project, args.b, "B");
      if (!a.end && !b.end) return undefined;
      return { args: { ...args, ...(a.end ? { a: a.end } : {}), ...(b.end ? { b: b.end } : {}) }, note: [a.note, b.note].filter(Boolean).join(" · ") };
    },
  },
  {
    // 'patrol 은 behavior:"patrol" 또는 "chase"(순찰+추격) 에서만 씁니다' — 제자리 보초에 순찰 칸을 같이 보내면 거절된다.
    tool: /^place_field_enemy$/u, id: "field-enemy-patrol-behavior",
    apply(args) {
      const behavior = String(args.behavior ?? "stationary");
      if (args.patrol === undefined || behavior === "patrol" || behavior === "chase") return undefined;
      const { patrol: _p, ...rest } = args;
      return { args: rest, note: `removed patrol — behavior "${behavior}" takes no patrol route` };
    },
  },
  {
    // '트룹에는 최소 1마리의 적(enemyIds/members)이 필요합니다' — 비면 이름이 맞는 적 하나를 찾아 넣는다(하나뿐일 때).
    tool: /^upsert_troop$/u, id: "troop-members",
    apply(args, project) {
      const troop = isObj(args.troop) ? args.troop : args;
      const ids = Array.isArray(troop.enemyIds) ? troop.enemyIds : [];
      const members = Array.isArray(troop.members) ? troop.members : [];
      if (ids.length || members.length) return undefined;
      // 이미 있는 트룹을 고치는 호출이면(기존 id) 적을 안 보내도 남는다.
      const existing = (project.database?.troops ?? []).find((t) => String((t as { id?: unknown }).id) === String(troop.id ?? ""));
      if (existing) return undefined;
      const enemies = (project.database?.enemies ?? []) as { id: string; name?: string }[];
      const name = String(troop.name ?? "").replace(/\s*(보스|무리|그룹|일당|부대|boss)\s*$/iu, "");
      const scored = enemies.map((e) => ({ e, s: nameScore(name, e.name) })).filter((c) => c.s > 0);
      const best = Math.max(0, ...scored.map((c) => c.s));
      const top = scored.filter((c) => c.s === best);
      if (best && top.length === 1) {
        const fixed = { ...troop, enemyIds: [top[0]!.e.id] };
        return { args: isObj(args.troop) ? { ...args, troop: fixed } : fixed, note: `the troop had no enemy — put the name-matching enemy ${top[0]!.e.id} (${top[0]!.e.name}) in enemyIds` };
      }
      const rawPool = top.length ? top.map((c) => c.e) : enemies;
      const picked: typeof enemies = [];
      const seenArt = new Set<string>();
      const nonSlime = rawPool.filter((e) => !/(?:slime|ooze|슬라임|점액)/iu.test(`${e.id} ${e.name ?? ""}`));
      const ordered = top.length ? rawPool : [...nonSlime, ...rawPool];
      for (const e of ordered) {
        const art = String((e as { monsterResourceId?: unknown }).monsterResourceId ?? e.id);
        if (seenArt.has(art)) continue;
        seenArt.add(art);
        picked.push(e);
        if (picked.length >= 6) break;
      }
      const cands = (picked.length ? picked : rawPool.slice(0, 6)).map((e) => `${e.id}(${e.name ?? ""})`).join(", ");
      return { reject: `A troop needs at least one enemy — call again with an enemy id in enemyIds: upsert_troop({troop:{id:"${String(troop.id ?? "troop_…")}", name:"${String(troop.name ?? "")}", enemyIds:["<enemy id>"]}}). Candidates: ${cands}` };
    },
  },
  {
    // upsert_event 에 id 없이 이름·좌표만(새 이벤트를 MV 식으로 적는 작은 모델 습관, 2026-11-01 deepseek·flash 대조) —
    // 같은 이름 이벤트가 그 맵에 하나뿐이면 그 id(고치기), 없고 좌표가 있으면 새 id 를 붙인다(새로 만들기). 둘 다 아니면 그대로(원래 거절).
    tool: /^upsert_event$/u, id: "event-new-id",
    apply(args, project) {
      const inner = isObj(args.event) ? args.event : args;
      if (typeof inner.id === "string" && inner.id.trim()) return undefined;
      const mapId = findMapId(project, args.mapId) ?? (typeof args.mapId === "string" ? args.mapId : undefined);
      const map = mapId ? project.maps[mapId] : undefined;
      if (!map) return undefined;
      const name = typeof inner.name === "string" ? inner.name.trim() : "";
      const same = name ? eventsOf(map).filter((e) => (e.name ?? "").trim() === name) : [];
      let id: string | undefined;
      let note: string;
      if (same.length === 1) { id = same[0]!.id; note = `id was missing — «${name}» already exists on this map, so this edits ${id}`; }
      else if (num(inner.x) !== undefined && num(inner.y) !== undefined && same.length === 0) {
        const taken = new Set(eventsOf(map).map((e) => e.id));
        let n = taken.size + 1;
        while (taken.has(`ev_new_${n}`)) n += 1;
        id = `ev_new_${n}`; note = `id was missing — created a new event with id ${id} (use this id to edit it later)`;
      } else return undefined;
      const fixed = { ...inner, id };
      return { args: isObj(args.event) ? { ...args, event: fixed } : fixed, note };
    },
  },
  {
    // 이벤트 id 가 그 맵에 없다 — 다른 맵에 하나뿐이면 맵을, 이벤트 이름이면 id 로 바꾼다.
    tool: /^(get_event|move_event|patch_event_page|add_event_page|remove_event|duplicate_event)$/u, id: "event-id",
    apply(args, project) {
      if (typeof args.eventId !== "string" || !args.eventId.trim()) return undefined;
      const mapId = findMapId(project, args.mapId) ?? (typeof args.mapId === "string" ? args.mapId : undefined);
      const mapFixed = mapId && mapId !== args.mapId ? { mapId } : {};
      const map = mapId ? project.maps[mapId] : undefined;
      if (map && eventsOf(map).some((e) => e.id === args.eventId)) return Object.keys(mapFixed).length ? { args: { ...args, ...mapFixed }, note: `mapId "${String(args.mapId)}" → ${mapId}` } : undefined;
      const hit = locateEvent(project, mapId, args.eventId);
      if (hit) return { args: { ...args, mapId: hit.mapId, eventId: hit.eventId }, note: hit.how };
      return { reject: `Event ${args.eventId} is not on ${map ? `${map.name ?? map.id} (${map.id})` : "any map"} — it was deleted, or rebuilt with a new id. Events on that map: ${eventListLine(project, mapId) || "(no such map)"}. Call ${String((args as { __tool?: string }).__tool ?? "the same tool")} again with a listed id, or todo block(reason) if the event you need is gone.` };
    },
  },
  {
    // stamp_object: 맵 밖(완전히 벗어남)이면 맵 안 가장 가까운 자리로, 입구 기물을 출입구 이벤트 곁에 찍으면 입구 칸을 그 이벤트에 맞추고,
    // 완성된 집·이동 도착 칸을 덮으면 가장 가까운 빈 자리로.
    tool: /^stamp_object$/u, id: "stamp-place",
    apply(args, project) {
      const map = typeof args.mapId === "string" ? project.maps[args.mapId] : undefined;
      const x = num(args.x), y = num(args.y);
      const box = map ? objectBox(project, args.objectId) : undefined;
      if (!map || x === undefined || y === undefined || !box) return undefined;
      const { w, h } = box;
      const notes: string[] = [];
      let nx = x, ny = y, aligned = false;
      // 입구 하나짜리 기물(굴·문 입구)을 출입구 이벤트 2칸 안에 찍으면 입구 칸을 그 이벤트 칸에 맞춘다 — 그림과 이동 칸이 어긋나지 않게.
      if (box.entrances.length === 1) {
        const ent = box.entrances[0]!;
        const gates = eventsOf(map).filter((e) => JSON.stringify(e.pages ?? e.commands ?? []).includes("\"transfer\""));
        const near = gates.map((e) => ({ e, d: Math.max(Math.abs(e.x - (x + ent.x)), Math.abs(e.y - (y + ent.y))) })).filter((g) => g.d > 0 && g.d <= 2).sort((a, b) => a.d - b.d);
        if (near.length && (near.length === 1 || near[0]!.d < near[1]!.d)) {
          const g = near[0]!.e;
          nx = g.x - ent.x; ny = g.y - ent.y; aligned = true;
          notes.push(`aligned the entrance cell with the transfer event ${g.name ?? g.id} (${g.x},${g.y}): (${x},${y})→(${nx},${ny})`);
        }
      }
      if (nx + w <= 0 || ny + h <= 0 || nx >= map.width || ny >= map.height) {
        const cx = Math.min(Math.max(nx, 0), map.width - w), cy = Math.min(Math.max(ny, 0), map.height - h);
        notes.push(`${w}x${h} at (${nx},${ny}) is outside the ${map.width}x${map.height} map — moved to (${cx},${cy})`);
        nx = cx; ny = cy;
      }
      const lock = activeToolLockRegion(project);
      const mapLock = lock && lock.mapId === map.id ? lock : null;
      // 드래그 선택 영역 안에서 onOverlap:'replace' 로 기존 집을 직접 교체하는 경우: argGuard 가 딴 자리로 밀지 않고 stamp_object 의 교체 로직에 맡긴다.
      if (mapLock && args.onOverlap === "replace") {
        if (nx === x && ny === y) return undefined;
        return { args: { ...args, x: nx, y: ny }, note: notes.join(" · ") };
      }
      // 건물(입구가 있는 건물 킷): 자리가 어긋나도 거절하지 않는다 — 도구가 가장 가까운 맞는 자리로 옮기고 발자국·문 앞을 치운 뒤 무엇을 고쳤는지 알린다
      // (editor/tools/buildingSite.ts). 출입구 이벤트에 맞춘 입구 기물은 그 자리를 지킨다.
      if (box.building && !aligned && args.site === undefined) return { args: { ...args, x: nx, y: ny, site: "fix" }, ...(notes.length ? { note: notes.join(" · ") } : {}) };
      // 일반 오브젝트(나무·횃불·소품 등)는 argGuard 가 임의 반경 4칸으로 좌표를 이동·거절하지 않고 stamp_object 본체(onOverlap·보호 검사)에 맡긴다.
      if (nx === x && ny === y) return undefined;
      return { args: { ...args, x: nx, y: ny }, note: notes.join(" · ") };
    },
  },
  {
    // set_map_properties: 린트 오기(cameraZoom)로 인한 실패(30건)와 도트 화면 소수 줌 스래싱(1.4~2.5, 15건)·과확대(3× → 10×5.6칸)를 실행 전에 막는다.
    tool: /^set_map_properties$/u, id: "set-map-zoom",
    apply(args, project) {
      const notes: string[] = [];
      let next: Obj = args;
      if ("cameraZoom" in next && next.zoom === undefined && typeof next.cameraZoom === "number" && Number.isFinite(next.cameraZoom)) {
        const { cameraZoom, ...rest } = next;
        next = { ...rest, zoom: cameraZoom };
        notes.push("set_map_properties uses 'zoom', not 'cameraZoom' — renamed to zoom");
      }
      const zoom = next.zoom;
      if (typeof zoom === "number" && Number.isFinite(zoom) && zoom > 1) {
        const res = resolvePlayResolution(project.system);
        const lowResPixel = project.system?.dialogueStyle !== "dual-fullbody-veil" && res.height <= PIXEL_ZOOM_SNAP_MAX_HEIGHT;
        if (lowResPixel) {
          const snapped = pixelSnappedCameraZoom(zoom, project.system);
          const tile = projectReferenceTileSize(project);
          const maxSafe = maxSafePixelZoom(res, tile);
          if (snapped > maxSafe) {
            return {
              reject: `zoom=${zoom} on ${res.width}×${res.height} shrinks the viewport to ${(res.width / (tile * snapped)).toFixed(1)}×${(res.height / (tile * snapped)).toFixed(1)} tiles (minimum ${MIN_PIXEL_VIEW_TILES_W}×${MIN_PIXEL_VIEW_TILES_H}). Keep integer zoom <= ${maxSafe} on this resolution, or expand the map instead.`,
            };
          }
          if (Math.abs(snapped - zoom) > 1e-6) {
            const globalZoom = resolveCameraZoom(project.system);
            if (snapped === 1 && globalZoom !== 1) {
              return {
                reject: `zoom=${zoom} snaps to 1 on ${res.width}×${res.height}, which would clear the map override and inherit project cameraZoom=${globalZoom}. Send an explicit integer zoom (or change project cameraZoom if asked).`,
              };
            }
            next = { ...next, zoom: snapped };
            notes.push(`pixel-art screen (${res.width}×${res.height}) requires integer zoom — snapped ${zoom} → ${snapped}`);
          }
        }
      }
      return notes.length ? { args: next, note: notes.join(" · ") } : undefined;
    },
  },
  {
    // set_project_settings: 도트 화면 전역 과확대·소수 배율 스래싱과 배율 없는 HD playResolution 급변을 막는다.
    tool: /^set_project_settings$/u, id: "project-view-zoom",
    apply(args, project) {
      const rawRes = isObj(args.playResolution) ? args.playResolution : undefined;
      if (rawRes) {
        const rw = typeof rawRes.width === "number" ? rawRes.width : NaN;
        const rh = typeof rawRes.height === "number" ? rawRes.height : NaN;
        if (
          !Number.isFinite(rw) || !Number.isFinite(rh)
          || rw < PLAY_RESOLUTION_LIMITS.minWidth || rh < PLAY_RESOLUTION_LIMITS.minHeight
          || rw > PLAY_RESOLUTION_LIMITS.maxWidth || rh > PLAY_RESOLUTION_LIMITS.maxHeight
        ) {
          return {
            reject: `playResolution ${String(rawRes.width)}×${String(rawRes.height)} is out of bounds (${PLAY_RESOLUTION_LIMITS.minWidth}×${PLAY_RESOLUTION_LIMITS.minHeight}..${PLAY_RESOLUTION_LIMITS.maxWidth}×${PLAY_RESOLUTION_LIMITS.maxHeight}). Only change playResolution when the user explicitly asks.`,
          };
        }
      }
      const nextDialogueStyle = (isObj(args.dialogue) && typeof args.dialogue.style === "string"
        ? args.dialogue.style
        : project.system?.dialogueStyle) as Project["system"]["dialogueStyle"];
      const nextResInput = rawRes
        ? { width: rawRes.width as number, height: rawRes.height as number }
        : project.system?.playResolution;
      const nextSystem = {
        ...project.system,
        ...(nextResInput ? { playResolution: nextResInput } : {}),
        ...(nextDialogueStyle ? { dialogueStyle: nextDialogueStyle } : {}),
      };
      const tile = projectReferenceTileSize(project);
      const hasExplicitZoom = typeof args.cameraZoom === "number" && Number.isFinite(args.cameraZoom);
      const effectiveZoom = hasExplicitZoom ? (args.cameraZoom as number) : resolveCameraZoom(nextSystem);
      if (rawRes) {
        const rh = rawRes.height as number;
        const rw = rawRes.width as number;
        if (rh > PIXEL_ZOOM_SNAP_MAX_HEIGHT && nextDialogueStyle !== "dual-fullbody-veil" && effectiveZoom <= 1.2) {
          return {
            reject: `playResolution ${rw}×${rh} with cameraZoom ${effectiveZoom} stretches the viewport to ${Math.round(rw / (tile * effectiveZoom))}×${Math.round(rh / (tile * effectiveZoom))} tiles. Pass a matching cameraZoom (e.g. 1440×1080 + cameraZoom:4.5) or leave playResolution unchanged.`,
          };
        }
      }
      if ((hasExplicitZoom || rawRes) && effectiveZoom > 1) {
        const res = resolvePlayResolution(nextSystem);
        const lowResPixel = nextDialogueStyle !== "dual-fullbody-veil" && res.height <= PIXEL_ZOOM_SNAP_MAX_HEIGHT;
        if (lowResPixel) {
          const snapped = pixelSnappedCameraZoom(effectiveZoom, nextSystem);
          const maxSafe = maxSafePixelZoom(res, tile);
          if (snapped > maxSafe) {
            return {
              reject: `cameraZoom=${effectiveZoom} on ${res.width}×${res.height} (${tile}px tiles) shrinks the global viewport to ${(res.width / (tile * snapped)).toFixed(1)}×${(res.height / (tile * snapped)).toFixed(1)} tiles. Keep global cameraZoom <= ${maxSafe} (pass cameraZoom with playResolution when downsizing).`,
            };
          }
          if (hasExplicitZoom && Math.abs(snapped - effectiveZoom) > 1e-6) {
            return {
              args: { ...args, cameraZoom: snapped },
              note: `pixel-art screen (${res.width}×${res.height}) requires integer cameraZoom — snapped ${effectiveZoom} → ${snapped}`,
            };
          }
        }
      }
      return undefined;
    },
  },
  {
    // set_play_settings: adaptive 는 저해상도 1× 도트 화면(≤640×400, cameraZoom 1) 전용이다.
    // 고해상도(>640×400) 또는 cameraZoom > 1 프로젝트에 adaptive 를 요청하면 fit(dual-fullbody-veil/에메랄드는 integer)으로 고친다.
    tool: /^set_play_settings$/u, id: "play-surface-scale-adaptive",
    apply(args, project) {
      if (args.playSurfaceScale !== "adaptive") return undefined;
      const res = resolvePlayResolution(project.system);
      if (isAdaptiveDefaultEligible({ ...project.system, playResolution: res })) return undefined;
      const fallback = resolvePlaySurfaceScaleMode({
        meta: project.meta,
        system: { ...project.system, playSurfaceScale: undefined },
      });
      const zoom = resolveCameraZoom(project.system);
      return {
        args: { ...args, playSurfaceScale: fallback },
        note: `playSurfaceScale="adaptive" is reserved for low-res 1× pixel viewports (≤${ADAPTIVE_DEFAULT_MAX_WIDTH}×${ADAPTIVE_DEFAULT_MAX_HEIGHT}, cameraZoom 1); this project is ${res.width}×${res.height} @ cameraZoom ${zoom} — rewrote to "${fallback}"`,
      };
    },
  },
];

/** 도트 게임(≤540p)에서 줌으로 시야가 이 칸 수 미만으로 쪼개지지 않게 지키는 최소 가시 타일 수. */
const MIN_PIXEL_VIEW_TILES_W = 12;
const MIN_PIXEL_VIEW_TILES_H = 8;
function maxSafePixelZoom(res: { readonly width: number; readonly height: number }, tileSize = 16): number {
  const ts = tileSize > 0 ? tileSize : 16;
  return Math.max(1, Math.floor(Math.min(res.width / (ts * MIN_PIXEL_VIEW_TILES_W), res.height / (ts * MIN_PIXEL_VIEW_TILES_H))));
}

/**
 * 실행 전 검사. schema = 모델이 본 도구 인자 스키마. 돌려주는 값: 고친 인자(+고침 글) 또는 돌려보냄.
 * 레지스트리 도구만 기본값 걷어 내기를 하고, 규칙 표는 이름이 맞는 도구에만 돈다.
 */
export function preCheck(toolName: string, schema: unknown, rawArgs: unknown, project: Project): PreOutcome {
  if (!isObj(rawArgs)) return { kind: "ok", args: rawArgs, notes: [] };
  const notes: string[] = [];
  let args: Obj = clone(rawArgs);
  if (isRegistryTool(toolName)) {
    const rawReal = getTool(toolName)?.parameters as Schema | undefined;
    const realSchema = (rawReal ? flatWrapperShape(toolName, rawReal)?.parameters : undefined) ?? rawReal;
    const pruned = pruneDefaults(schema as Schema, args, realSchema as Schema | undefined);
    if (pruned.removed.length) {
      args = pruned.value as Obj;
      notes.push(`stripped unset "none" placeholder(s): ${pruned.removed.slice(0, 8).join(", ")}${pruned.removed.length > 8 ? ` +${pruned.removed.length - 8} more` : ""}`);
    }
  }
  // 치워진 빈 시작 맵(blankStart.ts retireSeedStart)의 id 를 아직 쓰는 호출은 지금 시작 맵으로 보낸다 — 조수는 첫 지시문에서 본 그 id 를 계속 쓴다.
  if (!project.maps[SEED_START_MAP_ID] && project.maps[project.startMapId]) {
    let hit = false;
    const swap = (o: Obj): Obj => { const out: Obj = { ...o }; for (const k of ["mapId", "fromMapId", "toMapId"]) if (out[k] === SEED_START_MAP_ID) { out[k] = project.startMapId; hit = true; } return out; };
    let next = swap(args);
    for (const k of ["patch", "a", "b", "spec", "event", "from", "to"]) if (isObj(next[k])) next = { ...next, [k]: swap(next[k] as Obj) };
    if (hit) { args = next; notes.push(`${SEED_START_MAP_ID} (the empty start map) was removed when the first place was built — used ${project.startMapId} («${project.maps[project.startMapId]!.name ?? ""}») instead`); }
  }
  for (const rule of PRE_RULES) {
    if (!rule.tool.test(toolName)) continue;
    let out;
    try { out = rule.apply({ ...args, __tool: toolName } as Obj, project); } catch { out = undefined; }
    if (!out) continue;
    if (out.reject) return { kind: "reject", message: out.reject };
    if (out.args) { const { __tool: _t, ...clean } = out.args as Obj & { __tool?: string }; args = clean; }
    if (out.note) notes.push(out.note);
  }
  return { kind: "ok", args, notes };
}

// ───────────── 거절 뒤 결정적 다시 부르기 ─────────────

/** 거절 글 하나로 다시 부를 인자(차례로 시도) — 없으면 빈 배열. 각 후보에 고침 글. */
export function retryCandidates(toolName: string, schema: unknown, args: unknown, failure: string, project: Project): { args: Obj; note: string }[] {
  if (!isObj(args)) return [];
  const out: { args: Obj; note: string }[] = [];
  const body = failure.replace(/^[^:]*실행 실패:\s*/u, "");
  // ① 「<칸> 은/는 …」 형 검증 거절: 그 칸이 선택 칸이고 값이 기본값처럼 보이거나(0·빈 것), 글이 «…에서만/…만 허용»이면 빼고 다시.
  const field = /^(?:Error:\s*)?([A-Za-z_][\w]*(?:\.[A-Za-z_][\w]*)*)\s*(?:은|는|이|가|에는)\s/u.exec(body)?.[1];
  if (field) {
    const parts = field.split(".");
    const top = parts[0]!;
    const s = schema as Schema | undefined;
    const rawReal = getTool(toolName)?.parameters as Schema | undefined;
    const realRoot = ((rawReal ? flatWrapperShape(toolName, rawReal)?.parameters : undefined) ?? rawReal) as Schema | undefined;
    const holder = isObj(args[top]) || top in args ? args : Object.values(args).find((v) => isObj(v) && top in (v as Obj)) as Obj | undefined;
    const holderKey = holder === args ? undefined : Object.keys(args).find((k) => args[k] === holder);
    const exposedHolder = holderKey ? s?.properties?.[holderKey] : s;
    const holderSchema = exposedHolder?.properties ? exposedHolder : (holderKey ? realRoot?.properties?.[holderKey] : realRoot);
    const value = holder?.[top];
    const optional = !!holderSchema?.properties?.[top] && !(holderSchema.required ?? []).includes(top);
    const defaultLike = value === 0 || value === false || value === null || value === "" || (Array.isArray(value) && value.length === 0);
    if (holder && value !== undefined && optional && (defaultLike || /에서만|만 허용|만 씁니다|다릅니다/u.test(body))) {
      const { [top]: _drop, ...rest } = holder;
      out.push({ args: holderKey ? { ...args, [holderKey]: rest } : rest, note: `${field} was rejected — called again without the optional field ${holderKey ? `${holderKey}.` : ""}${top}` });
    }
  }
  // ①-b 캐릭터 칩 관문(「캐릭터 그림 선택을 되돌렸습니다」): 페이지 고치기에 그림 말고 다른 칸도 있으면 그림만 빼고 다시 — 나머지는 저장된다.
  if (/캐릭터 그림 선택을 되돌렸습니다/u.test(body) && toolName === "patch_event_page" && isObj(args.set) && "graphic" in args.set && Object.keys(args.set).length > 1) {
    const { graphic: _g, ...set } = args.set;
    out.push({ args: { ...args, set }, note: "the graphic was not picked from a list_npc_graphics result you have seen — saved the other page fields and left the graphic as it was" });
  }
  // ② 「존재하지 않는 이벤트 'X'」·「이벤트를 찾을 수 없습니다: X」: X 가 이벤트 이름이고 하나뿐이면 인자 속 X 를 id 로 바꿔 다시.
  const ghost = /존재하지 않는 이벤트 '([^']+)'|이벤트를 찾을 수 없습니다:\s*([^\s(]+)/u.exec(body);
  const ghostName = ghost?.[1] ?? ghost?.[2];
  if (ghostName) {
    const hit = locateEvent(project, typeof args.mapId === "string" ? args.mapId : undefined, ghostName);
    if (hit && hit.eventId !== ghostName) {
      const replaced = JSON.parse(JSON.stringify(args).split(JSON.stringify(ghostName)).join(JSON.stringify(hit.eventId))) as Obj;
      out.push({ args: hit.mapId && typeof args.mapId === "string" && args.mapId !== hit.mapId ? { ...replaced, mapId: hit.mapId } : replaced, note: `${hit.how} — called again with that id` });
    }
  }
  return out;
}
