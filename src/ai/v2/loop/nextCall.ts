// H7 — 구조화된 할 일 확인(TodoItem.check)에서 다음 호출 뼈대를 만든다.
// 거절 문구·할 일 문구 정규식 스크래핑 기반 루프 스티어링(callInText / nextAfterFailure / strategyAfterRepeat 분기)은 제거했다 —
// LLM이 거절 사유를 직접 읽고 다음 호출과 대안 전략을 선택한다.
import type { Project } from "@/project/types";
import type { TodoItem } from "../todo/types";
import { findMapId } from "./argGuard";
import { nameScore } from "../todo/names";

type Obj = Record<string, unknown>;
export interface NextCall {
  readonly verb: string;
  readonly args: Obj;
  /** 왜 이 호출인가(한 줄) */
  readonly why: string;
  /** 인자가 다 찬 «바로 그 호출». */
  readonly exact?: boolean;
}

/** 사람·모델이 읽는 호출 한 줄 — 자리표시는 <…> 로 둔다. */
export function formatCall(call: NextCall): string {
  const body = JSON.stringify(call.args).replace(/"(<[^"<>]*>)"/gu, "$1");
  return `${call.verb}(${body.length > 420 ? `${body.slice(0, 420)}…` : body})`;
}

/** 자리표시(<…>)가 하나도 없는 호출인가. */
export const isFilledCall = (call: NextCall): boolean => !/"<[^"<>]*>"/u.test(JSON.stringify(call.args));

/** 거절 텍스트에서 다음 호출을 정규식으로 긁어 강제하는 휴리스틱 제거 — LLM이 직접 판단한다. */
export function callInText(_text: string, _verbs: readonly string[]): NextCall | undefined {
  return undefined;
}

/** 동사마다 «처음 부를 때» 쓰는 인자 뼈대(자리표시 <…>). mapId 를 알면 채운다. */
export function skeletonFor(verb: string, mapId?: string, extra: Obj = {}): Obj {
  const m = mapId ?? "<mapId>";
  switch (verb) {
    case "stamp_object": return { objectId: "<id from list_spatial_designs({kind:'object'})>", mapId: m, x: "<x>", y: "<y>", ...extra };
    case "move_event": return "x" in extra ? { mapId: m, eventId: "<eventId>", ...extra } : { mapId: m, eventId: "<eventId>", where: "<spot word, e.g. 'next to the counter' — or dx,dy steps, or x,y>", ...extra };
    case "fill_region": return { mapId: m, x: "<x>", y: "<y>", w: "<w>", h: "<h>", tile: "<tile>", ...extra };
    case "move_object": return { mapId: m, at: { x: "<x>", y: "<y>" }, to: { x: "<x>", y: "<y>" }, ...extra };
    case "dress_room": return { mapId: m, at: { x: "<floor x>", y: "<floor y>" }, purpose: "<room purpose>", ...extra };
    case "create_transfer_pair": return { a: { mapId: m, x: "<x>", y: "<y>" }, b: { mapId: "<destination mapId>", x: "<x>", y: "<y>" }, ...extra };
    case "make_place": return { type: "<interior|village|dungeon|cave>", name: "<place name>", ...extra };
    case "add_people": return { mapId: m, people: [{ role: "<role>", name: "<name>", where: "<spot word>", firstTalk: ["<line>"] }], ...extra };
    case "add_event": return { event: { kind: "cutscene", mapId: m, when: "area", where: "<zone or landmark>", beats: [{ do: "say", who: "<speaker>", text: "<line>" }] }, ...extra };
    case "get_event": return { mapId: m, eventId: "<eventId>", ...extra };
    case "inspect": return { mapId: m, ...extra };
    case "list_npc_graphics": return { query: "<the look you want, e.g. 'skeleton knight'>", ...extra };
    default: return { ...(mapId ? { mapId } : {}), ...extra };
  }
}

/** 구조화된 인자 결함(예: 적 없는 upsert_troop)에 대해서만 다음 호출을 제안한다(거절 문장 정규식 스크래핑 없음). */
export function nextAfterFailure(tool: string, args: unknown, _failure: string, project: Project, available: ReadonlySet<string>, _used: ReadonlySet<string> = new Set()): NextCall | undefined {
  if (tool === "upsert_troop" && available.has("upsert_troop") && args && typeof args === "object" && !Array.isArray(args)) {
    const rec = args as Obj;
    const nested = rec.troop && typeof rec.troop === "object" && !Array.isArray(rec.troop) ? (rec.troop as Obj) : undefined;
    const troop = nested ?? rec;
    const ids = Array.isArray(troop.enemyIds) ? troop.enemyIds : [];
    const members = Array.isArray(troop.members) ? troop.members : [];
    if (ids.length === 0 && members.length === 0) {
      const enemies = (project.database?.enemies ?? []) as { id: string; name?: string }[];
      const pick = enemies.find((e) => !e.id.toLowerCase().includes("slime")) ?? enemies[0];
      if (pick) {
        const fixed = { ...troop, enemyIds: [pick.id] };
        const nextArgs = nested ? { ...rec, troop: fixed } : fixed;
        return { verb: "upsert_troop", args: nextArgs, why: "troop needs at least one enemy", exact: true };
      }
    }
  }
  return undefined;
}

/** 같은 항목에서 같은 거절이 반복될 때 일반 전략 전환 안내만 돌려준다. */
export function strategyAfterRepeat(tool: string, _failure: string, _item: TodoItem | undefined, _available: ReadonlySet<string>): { text: string; call?: NextCall } | undefined {
  return { text: `[Change strategy] ${tool} was refused twice for the same reason — do not repeat the same verb with the same argument shape. Use another verb, or todo block(reason) and move to the next item.` };
}

const PLACE_TYPE: Record<string, string> = { village: "village", interior: "interior", dungeon: "dungeon", cave: "cave", field: "village", street: "street" };

/** H7 — 열린 항목의 다음 호출(구조화된 item.check 에서만). */
export function nextForItem(item: TodoItem, project: Project, available: ReadonlySet<string>): NextCall | undefined {
  const c = item.check;
  const has = (v: string) => available.has(v);
  const mapId = (name?: string) => findMapId(project, name);
  if (!c || c.kind === "none") return undefined;
  switch (c.kind) {
    case "place":
      // 세계 청사진 게임(world.ts)이면 장소는 build_places 한 번이 짓는다 — 목록에 없는 장소면 add 로 더한다.
      if (has("build_places") && project.gameBlueprint?.places?.length) {
        const listed = project.gameBlueprint.places.some((pl) => pl.name === c.name);
        return { verb: "build_places", args: listed ? {} : { add: [{ name: c.name, kind: "<kind from the [World of this game] card>" }] }, why: listed ? "builds and links every place of the blueprint" : "adds this place to the world and builds it" };
      }
      return has("make_place") ? { verb: "make_place", args: { type: PLACE_TYPE[c.placeKind ?? ""] ?? "<interior|village|dungeon|cave>", name: c.name }, why: "build the place" } : undefined;
    case "person": return has("add_people") ? { verb: "add_people", args: { mapId: mapId(c.map) ?? "<mapId>", people: [{ role: c.name, name: c.name, where: "<spot word>", firstTalk: ["<line>"] }] }, why: "place the person" } : undefined;
    case "talk": {
      // 그 인물이 이미 있으면 말 걸기 장면, 없으면 사람 두기(대사 포함).
      const present = Object.values(project.maps).some((m) => (m.events ?? []).some((e) => (e.name ?? "").includes(c.who)));
      if (present && has("add_event")) return { verb: "add_event", args: { event: { kind: "talk", mapId: "<mapId where that person is>", when: "talk", after: c.who, beats: [{ do: "say", who: c.who, text: c.says ? `<line containing ${c.says}>` : "<line>" }] } }, why: "a talk scene for that person" };
      return has("add_people") ? { verb: "add_people", args: { people: [{ role: c.who, name: c.who, where: "<spot word>", firstTalk: [c.says ? `<line containing ${c.says}>` : "<line>"] }] }, why: "place the person with a line" } : undefined;
    }
    case "battle": {
      if (c.boss && has("add_boss_encounter")) return { verb: "add_boss_encounter", args: { mapId: mapId(c.map) ?? "<boss room mapId>", boss: { name: c.who ?? "<boss name>", where: "<spot word>", looks: "<looks word>" }, lines: ["<line before the fight>"], afterWin: ["<line after winning>"] }, why: "talk → boss battle in one call" };
      if (has("place_field_enemy") && !c.boss) return { verb: "place_field_enemy", args: { mapId: mapId(c.map) ?? "<mapId>", x: "<x>", y: "<y>", troopId: "<troop id>", behavior: "stationary" }, why: "one visible enemy" };
      if (has("patch_event_page")) return { verb: "patch_event_page", args: { mapId: mapId(c.map) ?? "<mapId>", eventId: `<event id of ${c.who ?? "the boss"}>`, pageIndex: 0, set: { commands: ["<the existing commands, unchanged>", { kind: "battleProcessing", troopId: "<troop id>", canEscape: false }] } }, why: "append a battle command after the talk (keep the existing commands)" };
      return undefined;
    }
    case "party_join": {
      // 동료 합류: 배우(upsert_actor)가 있어야 하고, 그 인물 대화 끝에 changeParty add 를 붙인다(원래 명령은 그대로).
      if (has("patch_event_page")) return { verb: "patch_event_page", args: { mapId: mapId(c.map) ?? "<mapId where that person is>", eventId: `<event id of ${c.name}>`, pageIndex: 0, set: { commands: ["<the existing commands, unchanged>", { kind: "changeParty", actorId: `<actor id of ${c.name} — upsert_actor first if missing>`, action: "add" }] } }, why: "append a party-join command after the talk" };
      return undefined;
    }
    case "link": {
      if (!has("create_transfer_pair")) return undefined;
      return { verb: "create_transfer_pair", args: { a: { mapId: mapId(c.from) ?? `<${c.from} mapId>`, x: "<edge road-end x>", y: "<y>" }, b: { mapId: mapId(c.to) ?? `<${c.to} mapId>`, x: "<entrance x>", y: "<y>" } }, why: "link the two maps (doorAt only when there is a door picture, the cell directly above the entrance)" };
    }
    case "ending": return has("add_ending_scene") ? { verb: "add_ending_scene", args: { mapId: mapId(c.map) ?? "<ending map mapId>", title: "<ending name>", lines: ["<name>: <line>"], epilogue: ["<epilogue line>"], after: "<after what (e.g. the demon lord)> or talkTo" }, why: "lines → ending in one call" } : has("define_ending") ? { verb: "define_ending", args: { "<ending definition>": "…" }, why: "ending" } : has("add_event") ? { verb: "add_event", args: skeletonFor("add_event", mapId(c.map)), why: "ending scene" } : undefined;
    case "item": return has("upsert_item") ? { verb: "upsert_item", args: { item: { id: "<item id>", name: c.name } }, why: "item" } : undefined;
    case "code_lock": return has("author_puzzle_chain") ? { verb: "author_puzzle_chain", args: { mapId: "<mapId>", name: "<puzzle name>", links: [
      { role: "clue", name: "<existing object event name, e.g. the desk>", learn: "<clue name>", lines: ["<clue line with part of the code>"] },
      { role: "ending", name: c.on ?? "<existing lock event name>", needsAny: ["<clue name>", "<other clue names>"], code: c.code, lockedLines: ["<line when no clue has been seen>"], wrongLines: ["<wrong code line>"], ...(c.hintAfter ? { hintAfter: c.hintAfter, hintLines: ["<hint line>"] } : {}), reward: { lines: ["<opening line>"] }, endingId: "<ending id — or role:code with reward.flag to open a door instead>" },
    ] }, why: "clues → number lock (wrong-try count, hint) → opening in one call" } : undefined;
    case "objective": return has("set_objective") ? { verb: "set_objective", args: { text: c.text ? `<objective line containing ${c.text}>` : "<objective line>", at: "start" }, why: "objective line" } : undefined;
    case "layout_review": return has("review_layout") ? { verb: "review_layout", args: { mapId: mapId(c.map) ?? "<mapId>", problems: ["<what looks wrong or empty to a player, with cells>"], patch: { remove_objects: [], add_objects: [] } }, why: "self-review the laid interior as a player and patch the layout" } : undefined;
    default: return undefined;
  }
}

/**
 * H5 동사 범위 — 항목 확인 종류마다 상위 동사(한 번에 그 요소를 짓는 것)와, 상위 동사 전에 부르면 돌려보낼 하위 도구.
 * 하위 도구로 한 칸씩 조립하면 싼 모델은 이벤트 페이지·좌표를 손으로 맞추다 거절을 쌓는다(omo-loop-1030b terra: get_event 44·patch_event_page 22).
 * battle 은 «말을 걸고 → 보스전» 을 한 번에 짓는 상위 동사가 없다 — 하위 도구 조립이 유일한 길이라 돌려보내지 않고 기록만 한다.
 */
export const VERB_SCOPE: Readonly<Partial<Record<string, { high: readonly string[]; low: readonly string[] }>>> = {
  place: { high: ["build_places", "make_place", "author_forest_route", "edit_place"], low: ["stamp_object", "upsert_event", "patch_event_page", "add_event_page", "place_npc"] },
  person: { high: ["add_people"], low: ["upsert_event", "place_npc", "add_event_page"] },
  talk: { high: ["add_people", "add_event"], low: ["upsert_event", "place_npc"] },
  link: { high: ["create_transfer_pair"], low: ["upsert_event", "patch_event_page", "add_event_page"] },
  // 보스전(check.boss)만 — 잡몹 전투는 place_field_enemy·set_encounter_table 이 상위다.
  battle: { high: ["add_boss_encounter"], low: ["upsert_enemy", "upsert_troop", "patch_event_page", "add_event_page", "upsert_event", "place_npc"] },
  ending: { high: ["add_ending_scene", "author_puzzle_chain"], low: ["define_ending", "patch_event_page", "add_event_page", "upsert_event"] },
};
/** 상위 동사가 이 실행에 없을 때 하위 도구로만 짓는 확인 종류(측정 보고용) — 보스전·엔딩 동사가 실리지 않은 요청. */
export const MISSING_HIGH_VERB: Readonly<Partial<Record<string, string>>> = {
  battle: "대사 → 전투(보스전) 를 한 번에 짓는 동사가 없다 — upsert_enemy·upsert_troop·patch_event_page(battleProcessing) 조립",
  ending: "엔딩 장면(축하 대사 → 엔딩 호출)을 한 번에 짓는 동사가 없다 — add_event 대사 + define_ending·patch_event_page 조립",
};

/** 이 항목에서 이 도구를 돌려보낼까: 하위 도구이고, 이 항목에서 상위 동사를 아직 안 불렀고, 묶인 대상이 없을 때. 돌려보내면 상위 동사 호출 하나. */
export function scopeRedirect(item: TodoItem, tool: string, usedOnItem: ReadonlySet<string> | undefined, project: Project, available: ReadonlySet<string>): NextCall | undefined {
  const kind = item.check?.kind;
  const scope = kind ? VERB_SCOPE[kind] : undefined;
  if (!scope || !scope.low.includes(tool)) return undefined;
  if (kind === "battle" && !(item.check as { boss?: boolean }).boss) return undefined;
  if (!scope.high.some((v) => available.has(v))) return undefined;
  if (scope.high.some((v) => usedOnItem?.has(v))) return undefined;
  const r = item.refs;
  if (r && (r.mapIds?.length || r.eventIds?.length)) return undefined;
  // 이미 있는 대상을 고치는 항목이면 하위 도구가 맞다 — 장소 이름이 지금 맵이거나, 인물·대사 이름이 지금 이벤트 이름이면 돌려보내지 않는다.
  const c = item.check!;
  if (c.kind === "place" && findMapId(project, c.name)) return undefined;
  const who = c.kind === "person" ? c.name : c.kind === "talk" ? c.who : undefined;
  if (who && Object.values(project.maps).some((m) => (m.events ?? []).some((ev) => nameScore(who, String(ev.name ?? "")) > 0))) return undefined;
  const call = nextForItem(item, project, available);
  if (!call || !scope.high.includes(call.verb)) {
    const verb = scope.high.find((v) => available.has(v));
    return verb ? { verb, args: skeletonFor(verb), why: `the high-level verb for a ${kind} item` } : undefined;
  }
  return { ...call, why: `a ${kind} item is built with one ${call.verb} call` };
}
