// omo 고리(할 일 목록 + 기계 검증 + 미완료면 다시 돌기)의 할 일 항목 타입.
// 판정은 ./checks.ts 의 runTodoCheck 가 한다(순수 함수, 프로젝트만 읽음).
import type { Project } from "@/project/types";

export type { Project };

export type TodoStatus = "pending" | "in_progress" | "completed" | "blocked" | "dropped";

export type TodoPlaceKind = "village" | "interior" | "dungeon" | "cave" | "field" | "street";

/**
 * 요청이 바란 장치 — 모델이 todo 항목에 check:{kind:"asked", what} 로 적는다. 끝맺음 게임 검사(judge/gameAskedChecks · gameStoryChecks ·
 * storyFlowChecks · requestedFeatures · sideEffectChecks · combatChecks)는 요청 글의 낱말이 아니라 이 선언만 읽는다(2026-11-30 하네스 걷기 §10 4번).
 * look_change · removal 은 허락이다 — 선언이 없으면 그림 바꾸기·지우기를 «시키지 않은 변경»으로 짚는다. random_encounters 도 같다(선언 없이 켠 조우를 짚는다).
 */
export const TODO_ASKS = [
  "weather", "shake", "flash", "chase_music", "working_shop", "timed_whereabouts", "open_field", "random_encounters", "battle", "ending",
  "status_effect", "cure", "combo_skill", "clue_lock", "chaser_behavior", "after_step", "flashback", "act_end", "letterbox", "opening",
  "per_day", "chaser", "darkness", "hiding", "look_change", "removal",
] as const;
export type TodoAsk = (typeof TODO_ASKS)[number];

/** 「만들어 달라」 요청으로 쓴 항목이면 true — 이번 턴에 새로 생기거나 바뀐 대상(TodoCheckContext.changed)만 통과로 센다. */
interface TodoCheckCommon { fresh?: boolean }

type TodoCheckBody =
  | { kind: "place"; name: string; placeKind?: TodoPlaceKind }
  | { kind: "person"; name: string; map?: string }
  | { kind: "talk"; who: string; says?: string }
  | { kind: "battle"; who?: string; map?: string; boss?: boolean }
  | { kind: "link"; from: string; to: string }
  | { kind: "ending"; map?: string }
  | { kind: "item"; name: string; gives?: boolean }
  | { kind: "present_evidence"; item: string; to?: string }
  | { kind: "objective"; text?: string }
  | { kind: "reachable"; target: string; from?: string }
  | { kind: "party_join"; name: string; map?: string }
  /** 실내 방(맵 하나)이 서로 다른 구역 min 개 이상으로 나뉘고, 구역마다 초점 기물이 놓여 닿으며, 구역마다 갈 이유가 있고, 같은 기물 줄 반복이 적다. */
  | { kind: "room_zones"; map: string; min?: number }
  /** 모델이 선언한 방 그래프(roomGraph)대로 지어졌나: 방 수·연결·모든 방 도달·선언한 계단·곁방·방마다 랜드마크가 놓이고 닿음. */
  | { kind: "room_graph"; map: string }
  | { kind: "layout_built"; map: string }
  | { kind: "layout_review"; map: string }
  /** 번호 자물쇠: 숫자 입력 → 그 변수 == code 분기(맞으면 무엇이 열림), hintAfter 면 틀린 횟수를 세어 그 횟수에 힌트 대사. */
  | { kind: "code_lock"; code: string; hintAfter?: number; on?: string }
  /** 요청이 바란 장치 선언 — 끝맺음 게임 검사가 그 장치가 실제로 있나 본다(TODO_ASKS). 항목 자체는 판정 없이 통과한다. */
  | { kind: "asked"; what: TodoAsk }
  | { kind: "none" };

export type TodoCheck = TodoCheckBody & TodoCheckCommon;

/** 항목이 가리키는 실제 대상 id — 고리가 쓰기 동사 전후 프로젝트 차이로 채운다(모델 기억에 기대지 않는다). eventIds 는 「mapId:eventId」 또는 eventId. */
export interface TodoRefs { mapIds?: string[]; eventIds?: string[]; itemIds?: string[]; troopIds?: string[] }

/** 이번 턴 기준선 대비 새로 생기거나 바뀐 것(고리가 넘긴다). eventKeys 는 「mapId:eventId」. */
export interface TodoChanged { mapIds: Set<string>; eventKeys: Set<string>; itemIds: Set<string>; troopIds: Set<string> }

export interface TodoCheckContext { startMapId?: string; changed?: TodoChanged; refs?: TodoRefs }

type TodoCheckKind = TodoCheckBody["kind"];

export interface TodoItem {
  id: string;
  phase: string;
  content: string;
  /** 모델이 받는 글(영어) — 끝맺음 관문 항목만. 보고·화면·기록에는 content(한국어)가 실린다. */
  en?: string;
  status: TodoStatus;
  check?: TodoCheck;
  dependsOn?: string[];
  blockedReason?: string;
  attempts: number;
  /** 고리가 자동으로 묶는 대상 id. 있으면 판정은 이 id 들만 본다. */
  refs?: TodoRefs;
  source: "model" | "gate" | "critic" | "vqa";
  /** 다듬기 급(화면 검수) — 남아도 완료를 막지 않고, 한 번 건넨 뒤 다시 열지 않는다. 없으면 보통 항목. */
  severity?: "polish";
}

export interface CheckResult {
  pass: boolean;
  /** 사람이 보는 판정 글(한국어 — 최종 보고·장부). */
  detail: string;
  /** 모델이 받는 같은 판정의 영어 글(runTodoItemCheck 가 채운다). */
  en?: string;
  evidence?: { mapId?: string; eventId?: string; x?: number; y?: number };
  /** 이 항목의 일을 빌더가 이미 했다(세계 구성기가 깐 맵의 방 검사) — 고리가 모델의 done 을 기다리지 않고 닫는다. */
  covered?: true;
}

const TODO_CHECK_KINDS = [
  "place",
  "person",
  "talk",
  "battle",
  "link",
  "ending",
  "item",
  "present_evidence",
  "objective",
  "reachable",
  "party_join",
  "room_zones",
  "room_graph",
  "layout_built",
  "layout_review",
  "code_lock",
  "asked",
  "none",
] as const satisfies readonly TodoCheckKind[];

const TODO_PLACE_KINDS = ["village", "interior", "dungeon", "cave", "field", "street"] as const satisfies readonly TodoPlaceKind[];

/** kind 별로 반드시 있어야 하는 칸. 모델 인자 검사(parseTodoCheck)가 쓴다. */
const TODO_CHECK_REQUIRED: Record<TodoCheckKind, readonly string[]> = {
  place: ["name"],
  person: ["name"],
  talk: ["who"],
  battle: [],
  link: ["from", "to"],
  ending: [],
  item: ["name"],
  present_evidence: ["item"],
  objective: [],
  reachable: ["target"],
  party_join: ["name"],
  room_zones: ["map"],
  room_graph: ["map"],
  layout_built: ["map"],
  layout_review: ["map"],
  code_lock: ["code"],
  asked: ["what"],
  none: [],
};

/**
 * 모델 도구 인자용 JSON 스키마. Gemini/OpenAI 함수 선언 제약 때문에
 * oneOf·자유 키 객체·빈 enum·빈 문자열 enum 을 쓰지 않는 평평한 객체 하나다.
 * kind 별 필수 칸은 description 에 적고 parseTodoCheck 로 검사한다.
 */
export const TODO_CHECK_SCHEMA = {
  type: "object",
  description:
    "How a machine checks that this todo is finished. Required fields per kind: place=name, person=name, talk=who, link=from+to, item=name, present_evidence=item, reachable=target, party_join=name, room_zones=map, room_graph=map, layout_built=map, layout_review=map, code_lock=code, asked=what. battle, ending, objective and none need no field. If a machine cannot see it, kind=none. Names are the in-game names (any language).",
  properties: {
    kind: {
      type: "string",
      enum: [...TODO_CHECK_KINDS],
      description:
        "place=a place (map) with that name exists, person=a person with that name is on a map, talk=that person has dialogue, battle=a battle is triggered (boss=boss battle), link=you can walk from map `from` into map `to`, ending=an ending is reached (map=from that map), item=that item exists (gives=it is actually given), present_evidence=that evidence can be presented, objective=an objective line is set, reachable=target is reachable on foot from the start (or from), party_join=a companion with that name joins the party (a changeParty add in a live event reachable on foot), room_zones=that interior map has min distinct zones, each with its focal part placed and reachable and a reason to go there (person, inspect point, stairs), without rows of the same furniture, layout_built=that interior map still holds the regions and pieces of the spec.layout it was laid from, landmark reachable, layout_review=you looked at that laid interior as a player and sent review_layout rounds (2 by default, an empty patch when nothing is wrong), room_graph=that interior map was built as the room graph you declared (room count, connections, every room reachable, declared stairs and side rooms present, each room's landmark placed and reachable), code_lock=a number lock: a live event asks for a number (inputNumber), the right code opens something (switch, transfer or ending), and with hintAfter the wrong tries are counted and a hint line shows at that count, asked=the request asks for a feature (what) — write one per feature the user asked for, none=a reviewer checks by eye",
    },
    name: { type: "string", description: "name for place/person/item; the companion (actor) name for party_join" },
    placeKind: { type: "string", enum: [...TODO_PLACE_KINDS], description: "kind of place (optional)" },
    map: { type: "string", description: "narrow person/battle/ending to this map name (optional) — for ending, the event that calls the ending must be on that map. For room_zones, room_graph, layout_built and layout_review: the interior map to check (required)" },
    min: { type: "number", description: "room_zones: minimum number of distinct zones (default 2; 1 only when the request really asks for a tiny room)" },
    who: { type: "string", description: "person name for talk/battle" },
    says: { type: "string", description: "word that must appear in the talk dialogue (optional)" },
    boss: { type: "boolean", description: "true if the battle must be a boss battle" },
    from: { type: "string", description: "source map for link; start map for reachable (optional)" },
    to: { type: "string", description: "destination map for link; the person receiving present_evidence (optional)" },
    gives: { type: "boolean", description: "true if the item must actually be given" },
    item: { type: "string", description: "evidence item name for present_evidence" },
    text: { type: "string", description: "word that must appear in the objective line (optional)" },
    target: { type: "string", description: "target for reachable (event, person or map name)" },
    what: { type: "string", enum: [...TODO_ASKS], description: "asked: a feature the user's request asks for; the finish check verifies it is really in the game. look_change, removal and random_encounters also permit those changes" },
    code: { type: "string", description: "code_lock: the right number (digits)" },
    hintAfter: { type: "number", description: "code_lock: wrong tries before the hint line shows (optional)" },
    on: { type: "string", description: "code_lock: in-game name of the event that holds the lock, e.g. the safe or keypad the request names (optional)" },
    fresh: { type: "boolean", description: "true if this request must create or change it (default true) — something that already existed does not pass. false to only confirm something that exists" },
  },
  required: ["kind"],
} as const;

/** 모델이 보낸 인자를 TodoCheck 로. 틀리면 { error } — 모델이 고칠 수 있게 문장으로. */
export function parseTodoCheck(raw: unknown): TodoCheck | { error: string } {
  if (!raw || typeof raw !== "object") return { error: "check must be an object" };
  const r = raw as Record<string, unknown>;
  const kind = r.kind;
  if (typeof kind !== "string" || !(TODO_CHECK_KINDS as readonly string[]).includes(kind)) {
    return { error: `check.kind must be one of ${TODO_CHECK_KINDS.join("|")} (got: ${String(kind)})` };
  }
  const k = kind as TodoCheckKind;
  const str = (key: string): string | undefined => {
    const v = r[key];
    return typeof v === "string" && v.trim() ? v.trim() : undefined;
  };
  const missing = TODO_CHECK_REQUIRED[k].filter((key) => !str(key));
  if (missing.length) return { error: `check.kind=${k} needs the field(s) ${missing.join(", ")}` };
  if (k === "asked" && !(TODO_ASKS as readonly string[]).includes(str("what")!)) return { error: `check.what must be one of ${TODO_ASKS.join("|")}` };
  const bool = (key: string): boolean | undefined => (typeof r[key] === "boolean" ? (r[key] as boolean) : undefined);
  const clean = <T extends object>(o: T): T =>
    Object.fromEntries(Object.entries(o).filter(([, v]) => v !== undefined)) as T;
  const body = ((): TodoCheckBody => { switch (k) {
    case "place": {
      const pk = str("placeKind");
      const placeKind = pk && (TODO_PLACE_KINDS as readonly string[]).includes(pk) ? (pk as TodoPlaceKind) : undefined;
      return clean({ kind: k, name: str("name")!, placeKind });
    }
    case "person":
      return clean({ kind: k, name: str("name")!, map: str("map") });
    case "talk":
      return clean({ kind: k, who: str("who")!, says: str("says") });
    case "battle":
      return clean({ kind: k, who: str("who") ?? str("name"), map: str("map"), boss: bool("boss") });
    case "link":
      return { kind: k, from: str("from")!, to: str("to")! };
    case "ending":
      return clean({ kind: k, map: str("map") });
    case "item":
      return clean({ kind: k, name: str("name")!, gives: bool("gives") });
    case "present_evidence":
      return clean({ kind: k, item: str("item")!, to: str("to") ?? str("who") });
    case "objective":
      return clean({ kind: k, text: str("text") });
    case "reachable":
      return clean({ kind: k, target: str("target")!, from: str("from") });
    case "party_join":
      return clean({ kind: k, name: str("name")!, map: str("map") });
    case "room_zones": {
      const n = typeof r.min === "number" && Number.isFinite(r.min) ? Math.max(1, Math.min(6, Math.round(r.min))) : undefined;
      return clean({ kind: k, map: str("map")!, min: n });
    }
    case "room_graph":
    case "layout_built":
    case "layout_review":
      return clean({ kind: k, map: str("map")! });
    case "code_lock": {
      const code = str("code")!.replace(/\D/gu, "");
      const n = typeof r.hintAfter === "number" && Number.isFinite(r.hintAfter) ? Math.max(1, Math.min(9, Math.round(r.hintAfter))) : undefined;
      return clean({ kind: k, code, hintAfter: n, on: str("on") });
    }
    case "asked": {
      return { kind: k, what: str("what") as TodoAsk };
    }
    case "none":
      return { kind: k };
  } })();
  const fresh = bool("fresh");
  return body.kind === "none" ? body : { ...body, fresh: fresh ?? true };
}

/** 모델에게 보이는 항목 글 — 영어 글이 있으면 그것, 없으면 쓴 글 그대로. */
export const modelText = (item: TodoItem): string => item.en ?? item.content;

/** 모델에게 보이는 항목 글을 앞에서 자른다 — 영어 글은 같은 뜻에 글자가 더 들어 상한을 1.8배로 둔다(토큰은 한국어 상한과 비슷하다). */
export const modelTextCut = (item: TodoItem, max: number): string => modelText(item).slice(0, item.en ? Math.round(max * 1.8) : max);

/** 할 일 목록이 선언한 «바란 장치» — 끝맺음 게임 검사가 요청 글 대신 읽는다. 버린(dropped) 항목은 세지 않는다. */
export function askedFeatures(items: readonly Pick<TodoItem, "status" | "check">[] | undefined): ReadonlySet<TodoAsk> {
  return new Set((items ?? []).flatMap((i) => (i.status !== "dropped" && i.check?.kind === "asked" ? [i.check.what] : [])));
}
export const NO_ASKS: ReadonlySet<TodoAsk> = new Set();
