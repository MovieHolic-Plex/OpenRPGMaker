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
  /** 이 규칙이 보는 도구 이름 목록 */
  readonly tools: readonly string[];
  /** 규칙 이름(기록용) — 원래 거절 글 요지 */
  readonly id: string;
  readonly apply: (args: Obj, project: Project) => { args?: Obj; note?: string; reject?: string } | undefined;
}

/** create_transfer_pair 한 끝: span:{x,y,w,h} 정규화 및 doorAt 인접 정렬. */
function fixTransferEnd(project: Project, end: unknown, label: string): { end?: Obj; note?: string } {
  if (!isObj(end)) return {};
  let nextEnd: Obj | undefined;
  const notes: string[] = [];
  if (isObj(end.span)) {
    const sx = num(end.span.x), sy = num(end.span.y);
    const sw = num(end.span.width ?? end.span.w), sh = num(end.span.height ?? end.span.h);
    if (sx !== undefined && sy !== undefined) {
      const { span: _s, ...rest } = end;
      nextEnd = { ...rest, x: sx, y: sy, ...(sw !== undefined && sw > 1 ? { width: sw } : {}), ...(sh !== undefined && sh > 1 ? { height: sh } : {}) };
      notes.push(`${label}: normalized span → x:${sx},y:${sy}${sw && sw > 1 ? `,width:${sw}` : ""}${sh && sh > 1 ? `,height:${sh}` : ""}`);
    }
  }
  const cur = nextEnd ?? end;
  if (!isObj(cur.doorAt)) return nextEnd ? { end: nextEnd, note: notes.join(" · ") } : {};
  const x = num(cur.x), y = num(cur.y), dx = num(cur.doorAt.x), dy = num(cur.doorAt.y);
  if (x === undefined || y === undefined || dx === undefined || dy === undefined) return nextEnd ? { end: nextEnd, note: notes.join(" · ") } : {};
  // 상하좌우 1칸 인접이면 4방향 외벽 문(남/북/동/서) 모두 유효하다.
  if (Math.abs(dx - x) + Math.abs(dy - y) === 1) return nextEnd ? { end: nextEnd, note: notes.join(" · ") } : {};
  const map = typeof cur.mapId === "string" ? project.maps[cur.mapId] : undefined;
  const walk = (cx: number, cy: number) => !!map && inBounds(map, cx, cy) && isPassable(project, map, cx, cy);
  // x,y 가 걸을 수 있는 문턱·계단 그림 자체인데 doorAt 에 같은 칸을 넣은 경우, 위쪽 벽을 문으로 오판하지 않도록 doorAt 만 뺀다.
  if (dx === x && dy === y && map && walk(x, y) && isEntranceArt(project, map, x, y) && !isEntranceArt(project, map, x, y - 1)) {
    const { doorAt: _d, ...rest } = cur;
    return { end: rest, note: [...notes, `${label}: (${x},${y}) is a walkable entrance cell itself — removed redundant doorAt`].join(" · ") };
  }
  // 후보 ① 문을 지키고 출입구를 문과 인접한 통행 칸(남→북→동→서)으로 ② 출입구(x,y)를 지키고 문을 바로 북쪽 문 칸으로.
  const adjacentFront = ([[0, 1], [0, -1], [1, 0], [-1, 0]] as const).find(([ox, oy]) => walk(dx + ox, dy + oy));
  const keepDoor = adjacentFront ? { ...cur, x: dx + adjacentFront[0], y: dy + adjacentFront[1] } : undefined;
  const northIsDoor = !!map && inBounds(map, x, y - 1) && (isEntranceArt(project, map, x, y - 1) || !walk(x, y - 1));
  const keepEntry = walk(x, y) && northIsDoor ? { ...cur, doorAt: { x, y: y - 1 } } : undefined;
  // x,y == doorAt 인 경우(모델이 문 칸을 양쪽에 넣음): 문 아래 통행 칸이 있으면 keepDoor 우선!
  if (dx === x && dy === y && keepDoor) return { end: keepDoor, note: [...notes, `${label}: entrance (${x},${y}) matched doorAt — moved front to (${keepDoor.x},${keepDoor.y}) beside door (${dx},${dy})`].join(" · ") };
  if (keepEntry) return { end: keepEntry, note: [...notes, `${label}: doorAt (${dx},${dy}) was not adjacent to entrance (${x},${y}) — doorAt set to (${x},${y - 1})`].join(" · ") };
  if (keepDoor) return { end: keepDoor, note: [...notes, `${label}: entrance (${x},${y}) moved to (${keepDoor.x},${keepDoor.y}), adjacent to door (${dx},${dy})`].join(" · ") };
  // 둘 다 못 걸으면 doorAt 을 뺀다 — 도구가 걸어 닿는 가장 가까운 칸으로 옮겨 잇는다.
  const { doorAt: _d, ...rest } = cur;
  return { end: rest, note: [...notes, `${label}: neither doorAt (${dx},${dy}) nor entrance (${x},${y}) could be aligned — removed doorAt (the tool links at the nearest walkable cell)`].join(" · ") };
}

/** 이벤트 조건·명령·트리거에서 모델이 흔히 틀리는 별칭 키를 정규화한다(upsert_event · patch_event_page · add_event_page). */
function normalizeEventPayload(node: unknown, notes: string[]): boolean {
  let changed = false;
  const fixTrigger = (owner: Obj, path: string): void => {
    if (typeof owner.trigger === "string" && owner.trigger.trim()) {
      const kind = owner.trigger.trim() === "touch" ? "playerTouch" : owner.trigger.trim();
      owner.trigger = { kind };
      notes.push(`${path}.trigger "${kind}" → {kind:"${kind}"}`);
      changed = true;
    }
  };
  const fixConditions = (list: unknown, path: string): void => {
    if (!Array.isArray(list)) return;
    for (const raw of list) {
      if (!isObj(raw)) continue;
      if (raw.kind === "switch") {
        if (typeof raw.id === "string" && raw.switchId === undefined) {
          raw.switchId = raw.id; delete raw.id;
          notes.push(`${path}: switch condition id → switchId`); changed = true;
        }
        if (raw.value === undefined) { raw.value = true; notes.push(`${path}: switch condition value → true`); changed = true; }
      } else if (raw.kind === "variable" && typeof raw.id === "string" && raw.variableId === undefined) {
        raw.variableId = raw.id; delete raw.id;
        notes.push(`${path}: variable condition id → variableId`); changed = true;
      } else if (raw.kind === "item") {
        if (typeof raw.id === "string" && raw.itemId === undefined) {
          raw.itemId = raw.id; delete raw.id;
          notes.push(`${path}: item condition id → itemId`); changed = true;
        }
        if (raw.present === undefined) { raw.present = true; notes.push(`${path}: item condition present → true`); changed = true; }
      } else if (raw.kind === "selfSwitch") {
        if (typeof raw.id === "string" && raw.key === undefined) {
          raw.key = raw.id; delete raw.id;
          notes.push(`${path}: selfSwitch condition id → key`); changed = true;
        }
        if (raw.value === undefined) { raw.value = true; notes.push(`${path}: selfSwitch condition value → true`); changed = true; }
      }
      if (Array.isArray(raw.conditions)) fixConditions(raw.conditions, `${path}.conditions`);
      if (isObj(raw.condition)) fixConditions([raw.condition], `${path}.condition`);
    }
  };
  const fixCommands = (list: unknown, path: string): void => {
    if (!Array.isArray(list)) return;
    for (const raw of list) {
      if (!isObj(raw)) continue;
      if (raw.kind === "text" && typeof raw.text === "string" && raw.body === undefined) {
        raw.body = raw.text; delete raw.text;
        notes.push(`${path}: text command 'text' → 'body'`); changed = true;
      } else if (raw.kind === "setSwitch" && typeof raw.id === "string" && raw.switchId === undefined) {
        raw.switchId = raw.id; delete raw.id;
        notes.push(`${path}: setSwitch 'id' → 'switchId'`); changed = true;
      } else if (raw.kind === "setVariable" && typeof raw.id === "string" && raw.variableId === undefined) {
        raw.variableId = raw.id; delete raw.id;
        notes.push(`${path}: setVariable 'id' → 'variableId'`); changed = true;
      } else if (raw.kind === "changeItem" && typeof raw.id === "string" && raw.itemId === undefined) {
        raw.itemId = raw.id; delete raw.id;
        notes.push(`${path}: changeItem 'id' → 'itemId'`); changed = true;
      } else if (raw.kind === "transfer" && typeof raw.targetMapId === "string" && raw.mapId === undefined) {
        raw.mapId = raw.targetMapId; delete raw.targetMapId;
        notes.push(`${path}: transfer 'targetMapId' → 'mapId'`); changed = true;
      }
      if (isObj(raw.condition)) fixConditions([raw.condition], `${path}.condition`);
      for (const bk of ["then", "else", "body", "thenBranch", "elseBranch", "branch", "victoryBranch", "defeatBranch", "escapeBranch", "otherwiseBranch", "cancelBranch"] as const) {
        if (Array.isArray(raw[bk])) fixCommands(raw[bk], `${path}.${bk}`);
      }
      if (Array.isArray(raw.options)) {
        for (const opt of raw.options) if (isObj(opt) && Array.isArray(opt.branch)) fixCommands(opt.branch, `${path}.options[].branch`);
      }
    }
  };
  const fixPage = (pg: Obj, path: string): void => {
    fixTrigger(pg, path);
    if (pg.animationType === "none") {
      pg.animationType = "fixedGraphic";
      notes.push(`${path}.animationType "none" → "fixedGraphic"`);
      changed = true;
    }
    fixConditions(pg.conditions, `${path}.conditions`);
    fixCommands(pg.commands, `${path}.commands`);
  };
  if (!isObj(node)) return false;
  if (isObj(node.event)) {
    const ev = node.event;
    fixTrigger(ev, "event");
    fixCommands(ev.commands, "event.commands");
    if (Array.isArray(ev.pages)) ev.pages.forEach((pg, i) => { if (isObj(pg)) fixPage(pg, `event.pages[${i}]`); });
  }
  if (isObj(node.set)) fixPage(node.set, "set");
  if (isObj(node.page)) fixPage(node.page, "page");
  return changed;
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
    tools: ["create_transfer_pair"], id: "transfer-doorAt",
    apply(args, project) {
      const a = fixTransferEnd(project, args.a, "A"), b = fixTransferEnd(project, args.b, "B");
      if (!a.end && !b.end) return undefined;
      return { args: { ...args, ...(a.end ? { a: a.end } : {}), ...(b.end ? { b: b.end } : {}) }, note: [a.note, b.note].filter(Boolean).join(" · ") };
    },
  },
  {
    // 'patrol 은 behavior:"patrol" 또는 "chase"(순찰+추격) 에서만 씁니다' — 제자리 보초에 순찰 칸을 같이 보내면 거절된다.
    tools: ["place_field_enemy"], id: "field-enemy-patrol-behavior",
    apply(args) {
      const behavior = String(args.behavior ?? "stationary");
      if (args.patrol === undefined || behavior === "patrol" || behavior === "chase") return undefined;
      const { patrol: _p, ...rest } = args;
      return { args: rest, note: `removed patrol — behavior "${behavior}" takes no patrol route` };
    },
  },
  {
    // '트룹에는 최소 1마리의 적(enemyIds/members)이 필요합니다' — 비면 정확히 이름이 맞는 적 하나를 넣거나 후보를 안내한다.
    tools: ["upsert_troop"], id: "troop-members",
    apply(args, project) {
      const troop = isObj(args.troop) ? args.troop : args;
      const ids = Array.isArray(troop.enemyIds) ? troop.enemyIds : [];
      const members = Array.isArray(troop.members) ? troop.members : [];
      if (ids.length || members.length) return undefined;
      // 이미 있는 트룹을 고치는 호출이면(기존 id) 적을 안 보내도 남는다.
      const existing = (project.database?.troops ?? []).find((t) => String((t as { id?: unknown }).id) === String(troop.id ?? ""));
      if (existing) return undefined;
      const enemies = (project.database?.enemies ?? []) as { id: string; name?: string }[];
      const name = String(troop.name ?? "").trim();
      const scored = enemies.map((e) => ({ e, s: nameScore(name, e.name) })).filter((c) => c.s > 0);
      const best = Math.max(0, ...scored.map((c) => c.s));
      const top = scored.filter((c) => c.s === best);
      if (best && top.length === 1) {
        const fixed = { ...troop, enemyIds: [top[0]!.e.id] };
        return { args: isObj(args.troop) ? { ...args, troop: fixed } : fixed, note: `the troop had no enemy — put the name-matching enemy ${top[0]!.e.id} (${top[0]!.e.name}) in enemyIds` };
      }
      const rawPool = top.length ? top.map((c) => c.e) : enemies;
      const isSlimeEnemy = (e: { id: string }): boolean => e.id.toLowerCase().includes("slime");
      const ordered = top.length ? rawPool : [...rawPool.filter((e) => !isSlimeEnemy(e)), ...rawPool.filter(isSlimeEnemy)];
      const picked: typeof enemies = [];
      const seenArt = new Set<string>();
      for (const e of ordered) {
        const art = String((e as { monsterResourceId?: unknown }).monsterResourceId ?? e.id);
        if (seenArt.has(art)) continue;
        seenArt.add(art);
        picked.push(e);
        if (picked.length >= 6) break;
      }
      const cands = (picked.length ? picked : ordered.slice(0, 6)).map((e) => `${e.id}(${e.name ?? ""})`).join(", ");
      return { reject: `A troop needs at least one enemy — call again with an enemy id in enemyIds: upsert_troop({troop:{id:"${String(troop.id ?? "troop_…")}", name:"${String(troop.name ?? "")}", enemyIds:["<enemy id>"]}}). Candidates: ${cands}` };
    },
  },
  {
    // upsert_event · patch_event_page · add_event_page: trigger 문자열, animationType:"none", text.text→body, condition/command 의 id→switchId/variableId/itemId 오기 정규화.
    tools: ["upsert_event", "patch_event_page", "add_event_page"], id: "event-schema-normalize",
    apply(args) {
      const notes: string[] = [];
      const copy = clone(args);
      if (!normalizeEventPayload(copy, notes)) return undefined;
      return { args: copy, note: notes.slice(0, 6).join(" · ") };
    },
  },
  {
    // upsert_event 에 id 없이 이름·좌표만 — 같은 이름 이벤트가 그 맵에 하나뿐이면 그 id(고치기), 없고 좌표가 있으면 새 id 를 붙인다.
    tools: ["upsert_event"], id: "event-new-id",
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
    tools: ["get_event", "move_event", "patch_event_page", "add_event_page", "remove_event", "duplicate_event"], id: "event-id",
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
    tools: ["stamp_object"], id: "stamp-place",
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
    tools: ["set_map_properties"], id: "set-map-zoom",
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
        const lowResPixel = project.system?.dialogueStyle !== "dual-fullbody-veil" && project.system?.dialogueStyle !== "cinematic-bust-veil" && res.height <= PIXEL_ZOOM_SNAP_MAX_HEIGHT;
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
    tools: ["set_project_settings"], id: "project-view-zoom",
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
        if (rh > PIXEL_ZOOM_SNAP_MAX_HEIGHT && nextDialogueStyle !== "dual-fullbody-veil" && nextDialogueStyle !== "cinematic-bust-veil" && effectiveZoom <= 1.2) {
          return {
            reject: `playResolution ${rw}×${rh} with cameraZoom ${effectiveZoom} stretches the viewport to ${Math.round(rw / (tile * effectiveZoom))}×${Math.round(rh / (tile * effectiveZoom))} tiles. Pass a matching cameraZoom (prefer 1280×720 + cameraZoom:3 for standard 26.7×15 or cameraZoom:4 for close-up 20×11.25) or leave playResolution unchanged.`,
          };
        }
      }
      if ((hasExplicitZoom || rawRes) && effectiveZoom > 1) {
        const res = resolvePlayResolution(nextSystem);
        const lowResPixel = nextDialogueStyle !== "dual-fullbody-veil" && nextDialogueStyle !== "cinematic-bust-veil" && res.height <= PIXEL_ZOOM_SNAP_MAX_HEIGHT;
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
    // get_database_records: GPT-6.2 Sol 이 collection 대신 kind/type/table 을 보내는 실수 보정(key-gated-door-built 실측 2026-12-05).
    tools: ["get_database_records"], id: "db-records-collection-alias",
    apply(args) {
      if (args.collection !== undefined) return undefined;
      for (const alias of ["kind", "type", "table"] as const) {
        if (typeof args[alias] === "string" && args[alias]) {
          const next: Obj = { ...args, collection: args[alias] };
          delete next[alias];
          return { args: next, note: `${alias} → collection ("${args[alias]}")` };
        }
      }
      return undefined;
    },
  },
  {
    // run_scene_test: 시작 칸 start 를 막힌 조사(action) 이벤트 칸 자체에 두고 바로 interact 를 걸면 실패한다(key-gated-door-built 실측 2026-12-05).
    // 시작 칸에 action 이벤트가 있고 이동/방향전환(move/walk/set/face)이나 동일 맵 playerAt 단언 없이 바로 상호작용할 때만
    // 인접한 통행 가능 칸으로 1칸 물리고 실제 러너가 읽는 {kind:"face",dir} 스텝을 맨 앞에 넣는다.
    tools: ["run_scene_test"], id: "scene-test-start-passable",
    apply(args, project) {
      const mapId = typeof args.mapId === "string" ? args.mapId : project.startMapId;
      const map = project.maps[mapId];
      const start = isObj(args.start) ? args.start : undefined;
      if (!map || !start || typeof start.x !== "number" || typeof start.y !== "number") return undefined;
      const sx = start.x, sy = start.y;
      if (sx < 0 || sy < 0 || sx >= map.width || sy >= map.height) return undefined;
      if (isPassable(project, map, sx, sy)) return undefined;
      const rawSteps = Array.isArray(args.steps) ? args.steps : [];
      const steps = rawSteps.filter(isObj);
      // 이동·위치변경(move/walk/set) 전 동일 맵 playerAt 단언이 있거나 명시적 face 가 앞서면 원래 시작 좌표를 건드리지 않는다.
      let seesImmediateInteract = false;
      for (const st of steps) {
        const k = typeof st.kind === "string" ? st.kind : "";
        if (k === "expect" && st.playerAt !== undefined && (st.mapId === undefined || st.mapId === mapId)) return undefined;
        if (!seesImmediateInteract && k === "face") return undefined;
        if (k === "move" || k === "walk" || k === "set") break;
        if (!seesImmediateInteract && (k === "interact" || k === "gift" || k === "present" || k === "useFieldSkill")) {
          seesImmediateInteract = true;
        }
      }
      const actionEventAtStart = (map.events ?? []).some((ev) => {
        if (ev.x !== sx || ev.y !== sy) return false;
        const pages = ev.pages ?? [];
        if (pages.length > 0) return pages.some((p) => p.trigger?.kind === "action" || Boolean(p.interaction));
        return !ev.trigger || ev.trigger.kind === "action";
      });
      if (!seesImmediateInteract || !actionEventAtStart) return undefined;
      const dirs: readonly { dx: number; dy: number; face: "up" | "down" | "left" | "right" }[] = [
        { dx: 0, dy: 1, face: "up" },
        { dx: 0, dy: -1, face: "down" },
        { dx: -1, dy: 0, face: "right" },
        { dx: 1, dy: 0, face: "left" },
      ];
      for (const d of dirs) {
        const nx = sx + d.dx, ny = sy + d.dy;
        if (nx >= 0 && ny >= 0 && nx < map.width && ny < map.height && isPassable(project, map, nx, ny)) {
          return {
            args: { ...args, start: { ...start, x: nx, y: ny }, steps: [{ kind: "face", dir: d.face }, ...rawSteps] },
            note: `start (${sx},${sy}) is an impassable action-event cell — stepped to adjacent walkable (${nx},${ny}) and prepended {kind:"face",dir:"${d.face}"}`,
          };
        }
      }
      return undefined;
    },
  },
  {
    // upsert_event / patch_event_page / add_event_page: 전투용 적 원화(generated-enemy-*)를 필드 이벤트 graphic 으로 넣으면
    // 맵 렌더/VQA가 깨진다(encounter-foe-built 실측 2026-12-05). 호출 전에 즉시 안내한다.
    tools: ["upsert_event", "patch_event_page", "add_event_page"], id: "event-non-charset-sprite",
    apply(args) {
      const badSprite = (node: unknown): string | undefined => {
        if (!isObj(node)) return undefined;
        const g = isObj(node.graphic) ? node.graphic : undefined;
        const sp = isObj(g?.sprite) ? g.sprite : undefined;
        const id = typeof sp?.id === "string" ? sp.id : "";
        if (id.startsWith("generated-enemy-") || id.startsWith("enemy_")) return id;
        return undefined;
      };
      let hit: string | undefined;
      if (isObj(args.event)) {
        hit = badSprite(args.event);
        if (!hit && Array.isArray(args.event.pages)) {
          for (const pg of args.event.pages) { hit = badSprite(pg); if (hit) break; }
        }
      }
      if (!hit && isObj(args.set)) hit = badSprite(args.set);
      if (!hit && isObj(args.page)) hit = badSprite(args.page);
      if (!hit) return undefined;
      return {
        reject: `Event graphic sprite "${hit}" is a battle enemy image, not a walking field charset — it cannot render on the map. Call list_npc_graphics({query:"슬라임" or monster kind}) for a valid charset sprite, or use place_field_enemy directly.`,
      };
    },
  },
  {
    // set_play_settings: adaptive 는 저해상도 1× 도트 화면(≤640×400, cameraZoom 1) 전용이다.
    // 고해상도(>640×400) 또는 cameraZoom > 1 프로젝트에 adaptive 를 요청하면 fit(dual-fullbody-veil/에메랄드는 integer)으로 고친다.
    tools: ["set_play_settings"], id: "play-surface-scale-adaptive",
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
    if (!rule.tools.includes(toolName)) continue;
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

/** 거절 문장 스크래핑 기반 자동 재시도 제거 — LLM이 거절 사유를 읽고 직접 수정해 재호출한다. */
export function retryCandidates(_toolName: string, _schema: unknown, _args: unknown, _failure: string, _project: Project): { args: Obj; note: string }[] {
  return [];
}
