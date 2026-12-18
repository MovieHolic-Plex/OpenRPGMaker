// 조수 v2 청사진 — 게임 하나를 짓기 전에 쓰는 설계(write_blueprint)와, 그 설계에서 저절로 나오는 출하 검사.
//
// 왜(2026-10-28 스위트·청사진 방식, ~/z-project/assistant-whole-game/HANDOFF-suite-blueprint.md): 장르마다 플레이 판정 결함을
// 사후 검사로 하나씩 막았지만 설계 단계가 없어 «엔딩까지 길이 끊김·조건을 켜는 곳 없음»이 되풀이됐다. 청사진의 핵심 경로
// (장소 → 이벤트 → 조건 → 다음 장소)를 데이터로 걸어 본다: 맵이 있나, 시작에서 걸어 닿나, 이벤트가 있나, 조건을 켜는 곳이
// 그 단계 전에 있나, 마지막이 엔딩을 부르나. 순수 함수(프로젝트만 읽는다) — shipBlockers 가 부른다.
import type { GameEvent, GameMap, Project } from "@/project/types";
import { BLUEPRINT_HUD_CHOICES, STEP_KINDS, gameBlueprintText, normalizeGameBlueprint, type GameBlueprint, type GameBlueprintStepKind } from "@/project/gameBlueprint";
import { PROJECT_DIALOGUE_CONTAINER_IDS } from "@/project/dialogueStyles";
import { UI_LOOK_IDS } from "@/project/uiLook";
import { walkGame } from "./makeGame";
import { unreachableEvents } from "../judge/eventReach";
import { isEscapeBlueprint } from "../request/scope";
import { WORLD_CANON_TONES } from "@/project/world/canon";
import { REALTIME_ACTION_STUDIO_ENABLED } from "../../../../electron/shared/realtimeAction";

export type Obj = Record<string, unknown>;
export const obj = (v: unknown): Obj | undefined => (v && typeof v === "object" && !Array.isArray(v) ? (v as Obj) : undefined);
export interface BlueprintBlocker { readonly id: string; readonly message: string; readonly evidence: string }

export const BLUEPRINT_CARD = [
  "[Blueprint first — write_blueprint] For a request to make a whole game, write one design sheet for the game with write_blueprint before building places (build verbs are rejected without a blueprint).",
  "- playerGoal: one guiding line for a new player (what leads to the ending). The judge gets only this line and plays the game to the end.",
  "- Size: a new game is a first playable version (scale:\"mvp\", the default) — 3 to 5 places, ONE core loop (genre: talk + one errand, one battle, catch one monster, one clue chain…), 5-10 minutes from start to the last step. An mvp builds NO ending event: the last step is where the first version stops (code marks it), and «ending» below is only the planned goal of the full game. The user grows it later with the next request («다음 지역 만들어 줘»). Only when the user explicitly asks for a big, long or complete game send scale:\"full\" (6–8 steps, 6–8 places).",
  "- steps: the critical path from start to ending — 3–6 steps for mvp, 6–8 for full (spread over 2+ places; each step reads the switch the previous step turned on — the finish gate measures that chain depth). Per step: kind · place · event (for a person, the person's name) · who · action · needs · gives · feeling — as each field says.",
  "- kind decides what code builds for the step: talk = a named person (who) speaks your lines and hands over the next lead · find = the player examines or picks up a thing · battle = the player must win a fight against who · puzzle = a number lock whose answer is written in an earlier step's lines · choice = who offers 2–3 options and each option changes something the player sees later. A path of «examine X, then examine Y» is a walking tour, not a game — players score it lowest. Mix the kinds: at least 2 talk steps with different people, a battle in an adventure or RPG, a puzzle or a choice, and never 3 find steps in a row.",
  "- cast, world, items: the people and the world of THIS game — code turns them into the database (world canon, hero and companion actors in the party, their class, one signature skill each, the boss, item records). cast = {hero:{name, role, looks, bio, skill}, companions:[2–3 people who travel with the hero, same fields], boss:{name, role, bio}} (no boss in a game without fights). world = {name, premise, rules:[1–4 rules of this world], tones}. items = 3–5 things that belong to this world (not «potion», not the step keys). Names come from the request's own setting — never a default like «주인공».",
  "- ending: {name, how, feeling, closing}. how = design note, never shown (several endings: the basic one's path, the rest here). closing = 2–4 lines the player reads on the ending screen: what happened, what became of the people.",
  "- After building the places call build_blueprint_path once — the function builds an event per step, uses the previous step's gives as the condition, and makes the last one call the ending (do not match them one by one with upsert_event/define_ending). Give dialogue only via steps[{id, lines, …}]: write lines for every talk, choice and battle step (2–4 short lines in that person's own voice — what they want, fear or know; not «X was examined»), and for a choice step also choices:[{text, lines, later}] (later = one line shown at the ending that tells what this choice led to). Per step also write goal and item.",
  "- While building, use place and event names exactly as in the blueprint (an unnamed event may use its id in event). If they change, call write_blueprint again to match the real names. The ship check walks this path as data (do the map and event exist, can you walk there from the start, does an earlier step have the event that turns on the condition, does the last event call the ending).",
  "- Bespoke art (when image gen is on): plan generate_art(title/cg/gameOver), generate_character_appearance(bust) & generate_battle_backdrop — checked by finish gate.",
].join("\n");

export const WRITE_BLUEPRINT_SCHEMA = {
  type: "object",
  properties: {
    title: { type: "string" },
    genre: { type: "string", description: "short genre word (horror, romance, JRPG…)" },
    places: { type: "array", maxItems: 12, description: "every place of the game when the prompt has a [World of this game] card (the first is the start) — code builds them with build_places", items: { type: "object", properties: {
      name: { type: "string", description: "map name (steps[].place uses this exact name)" },
      kind: { type: "string", description: "a place kind id from the [World of this game] card" },
      from: { type: "string", description: "name of the place this one is entered from (default: the place listed before it)" },
    }, required: ["name", "kind"] } },
    look: { type: "string", enum: [...UI_LOOK_IDS], description: "UI look set (dialogue+menu+battle+HUD shell)" },
    dialogueContainer: { type: "string", enum: [...PROJECT_DIALOGUE_CONTAINER_IDS], description: "box (bottom dialogue window) or balloon (consistent overhead speech bubbles)" },
    hud: { type: "string", enum: [...BLUEPRINT_HUD_CHOICES], description: "Field HUD theme (off = objective line only)" },
    scale: { type: "string", enum: ["mvp", "small", "full"], description: "mvp (default for a new game) = first playable version: 3 to 5 places, one core loop, 3 to 6 steps, 5-10 minutes from start to the last step. An mvp has NO ending: the last step is the stopping point and the assistant tells the user the first version is done (the ending field is only the planned goal of the full game, not built). The user grows it later («다음 지역 만들어 줘»). small = the request asks for a short or tiny game (a new game's first blueprint counts small as mvp: no ending). full = only when the user explicitly asks for a big, long or complete full-size game (many regions, 40 minutes+). The gates count this blueprint's own places and steps for mvp and small." },
    battles: { type: "boolean", description: "false only if the request says fights are not needed" },
    battleMethod: {
      type: "string",
      enum: REALTIME_ACTION_STUDIO_ENABLED ? ["side", "fieldCommand", "action", "monster"] : ["side", "fieldCommand", "monster"],
      description: REALTIME_ACTION_STUDIO_ENABLED
        ? "primary combat engine when requested: side (turn-based JRPG), fieldCommand (seamless on-map ATB/combo), action (real-time 2D swing/dodge/parry), monster (Gen1 capture)"
        : "primary combat engine when requested: side (turn-based JRPG), fieldCommand (seamless on-map ATB/spatial/combo), monster (Gen1 capture)",
    },
    cast: { type: "object", description: "the hero, 2–3 companions and the boss of this game — code makes their actors, class, signature skill and profile", properties: {
      hero: { type: "object", properties: { name: { type: "string" }, role: { type: "string", description: "class or role word (becomes the class name)" }, looks: { type: "string", description: "sex and age" }, bio: { type: "string", description: "one line about them" }, skill: { type: "string", description: "name of their signature skill" } }, required: ["name"] },
      companions: { type: "array", maxItems: 3, items: { type: "object", properties: { name: { type: "string" }, role: { type: "string" }, looks: { type: "string" }, bio: { type: "string" }, skill: { type: "string" } }, required: ["name"] } },
      boss: { type: "object", properties: { name: { type: "string" }, role: { type: "string" }, bio: { type: "string" } }, required: ["name"] },
    } },
    world: { type: "object", description: "the world of this game — becomes the world canon", properties: {
      name: { type: "string" }, premise: { type: "string", description: "one or two sentences: what kind of world, what is wrong" },
      rules: { type: "array", maxItems: 4, items: { type: "string" } },
      tones: { type: "array", items: { type: "string", enum: [...WORLD_CANON_TONES] } },
    } },
    items: { type: "array", maxItems: 8, items: { type: "string" }, description: "3–5 item names that belong to this world (become item records)" },
    playerGoal: { type: "string", description: "one guiding line for a new player (within 140 chars)" },
    opening: { type: "array", items: { type: "string" }, description: "2–4 lines the player reads in the opening, before the first map — narration that sets the scene: who they are, what is wrong here. Not the goal restated, no answer to what must be found, no game words (boss, quest, level)." },
    steps: { type: "array", minItems: 2, maxItems: 12, items: { type: "object", properties: {
      id: { type: "string", description: "s1, s2 …" },
      kind: { type: "string", enum: [...STEP_KINDS], description: "talk (a named person) · find (examine or pick up) · battle (win a fight) · puzzle (number lock) · choice (options with different results)" },
      who: { type: "string", description: "talk · choice · battle: that person's or foe's name (speaker name and character art). Same who again in the same place = the same one character. A choice at a thing (console, altar): the thing's name — its lines show as narration" },
      looks: { type: "string", description: "who's sex and age (old woman · young man) — picks the art" },
      place: { type: "string", description: "map name (exactly the name you will build)" },
      event: { type: "string", description: "event name on that map (exactly the name you will build)" },
      action: { type: "string", description: "design note: what the player does (never shown)" },
      needs: { type: "string", description: "what opens this step (omit for the first step)" },
      gives: { type: "string", description: "what opens the next step (key, switch, affection) — the last one is the ending" },
      feeling: { type: "string", description: "the feeling of this scene (never shown)" },
    }, required: ["place", "event", "action", "gives", "feeling"] } },
    ending: { type: "object", properties: { name: { type: "string" }, how: { type: "string", description: "design note: how the player reaches this ending (never shown in the game)" }, feeling: { type: "string" }, closing: { type: "array", items: { type: "string" }, description: "2–4 lines the player reads on the ending screen — narration of what happened and what became of the people (by name). Not a condition, not a note." } }, required: ["name", "how", "feeling"] },
  },
  // title·genre 는 빠뜨려도 된다 — 다시 쓸 때 앞 청사진·프로젝트 제목으로 채운다(mt2 Flash: 매 턴 이 둘이 빠져 한 번씩 실패했다).
  required: ["playerGoal", "steps", "ending"],
} as const;

/** 모델 입력 → 청사진. 틀리면 { error }. */
export function parseBlueprintArgs(args: unknown, request: string, now = new Date()): { blueprint: GameBlueprint } | { error: string } {
  try {
    const raw = obj(args) ?? {};
    return { blueprint: normalizeGameBlueprint({ ...raw, version: 1, request: request.slice(0, 600), updatedAt: now.toISOString() }) };
  } catch (error) {
    return { error: error instanceof Error ? error.message : String(error) };
  }
}

/** 처음 쓴 청사진이 맵 관문(6장)·깊이 관문(5)의 최소 입력에 못 미치면 이유 한 줄, 아니면 undefined. 서로 다른 장소 2곳 미만 또는 단계 6 미만. */
export const MIN_BLUEPRINT_PLACES = 2;
export const MIN_BLUEPRINT_STEPS = 6;
/** 첫 판 MVP 청사진의 단계 하한(핵심 루프 하나: 만나고 → 하고 → 끝). */
export const MVP_MIN_STEPS = 3;
export function thinBlueprintReason(bp: GameBlueprint): string | undefined {
  // 요청이 작은 게임을 청했다고 모델이 적었으면(scale) 얇다고 알리지 않는다 — 관문도 이 청사진의 크기를 센다(judge/blueprintScale.ts). 돌려주는 글은 알림이다(거절이 아니다).
  if (bp.scale === "small") return undefined;
  const places = [...new Set(bp.steps.map((step) => norm(step.place)))].filter(Boolean);
  // 첫 판 MVP 는 장소 2곳 이상·단계 3 이상이면 충분하다 — 더 키우는 것은 사용자의 다음 요청이다.
  if (bp.scale === "mvp") return places.length >= MIN_BLUEPRINT_PLACES && bp.steps.length >= MVP_MIN_STEPS ? undefined
    : `the blueprint has ${bp.steps.length} step(s) over ${places.length} place(s) — a first playable version (mvp) has ${MVP_MIN_STEPS} to 6 steps over 2 or more places, 5-10 minutes from start to the last step (no ending).`;
  if (places.length >= MIN_BLUEPRINT_PLACES && bp.steps.length >= MIN_BLUEPRINT_STEPS) return undefined;
  const first = bp.steps[0]?.place ?? "장소";
  return `the blueprint has ${bp.steps.length} step(s) over ${places.length} place(s) — a full-size game has 6 to 8 steps over 3 or more places (split one place like «${first} 앞», «${first} 안쪽», «지하 통로»), each step with a new event name; for a deliberately short game send scale:"small".`;
}

/**
 * 단계 종류가 고르게 섞였나 — 문제면 모델에게 돌려줄 영어 한 줄들, 없으면 [].
 * 왜(2026-10-30~31 Terra 38판 눈가림 판정): 청사진 단계가 전부 «X 를 살펴보았다 → 『Y』를 알아냈다» 여서 재미 2.79/10 — 선택 0.26/3 · 인물 1.08/3 · 퍼즐 1.14/3.
 * 종류를 적지 않은 단계는 find 로 센다. needBattle = 모험·RPG(싸움이 있어야 하는 게임).
 */
export function stepMixProblems(bp: Pick<GameBlueprint, "steps">, needBattle: boolean): string[] {
  const kinds = bp.steps.map((st) => st.kind ?? "find");
  const count = (k: GameBlueprintStepKind) => kinds.filter((x) => x === k).length;
  const problems: string[] = [];
  const unnamed = bp.steps.filter((st) => (st.kind === "talk" || st.kind === "choice" || st.kind === "battle") && !st.who?.trim());
  if (unnamed.length) problems.push(`step ${unnamed.map((st) => st.id).join(", ")} needs who (the person's or foe's name).`);
  const people = new Set(bp.steps.filter((st) => st.kind === "talk" || st.kind === "choice").map((st) => st.who?.trim()).filter(Boolean));
  if (count("talk") + count("choice") < 2 || people.size < 2) problems.push(`only ${people.size} named ${people.size === 1 ? "person" : "people"} to talk to — make at least 2 steps talk (or choice) with different people (who).`);
  if (needBattle && !count("battle")) problems.push("no battle step — an adventure needs at least one fight the player must win (kind battle, who = the foe); if the request says fights are not needed, send battles:false instead.");
  if (!count("puzzle") && !count("choice")) problems.push("no puzzle and no choice step — add one (puzzle = number lock with its answer in an earlier step's lines; choice = options with different results).");
  let run = 0;
  for (const k of kinds) { run = k === "find" ? run + 1 : 0; if (run >= 3) { problems.push("3 find steps in a row — break them up with a talk, battle, puzzle or choice step."); break; } }
  return problems;
}

export function blueprintPin(project: Project): string[] {
  return project.gameBlueprint ? [gameBlueprintText(project.gameBlueprint)] : [];
}

// ── 데이터로 경로 걷기 ─────────────────────────────────────────────────────────

const STRIP_CHARS = new Set([..." ·・,.!?'\"「」『』()[]~-_/\t\n\r"]);
const norm = (s: string) => [...s.normalize("NFC").toLowerCase()].filter((ch) => !STRIP_CHARS.has(ch)).join("");
/** 이름이 같거나 한쪽이 다른 쪽을 품는다(「카페」 ↔ 「카페 온기」). 두 글자 미만은 같을 때만. */
function sameName(a: string, b: string): boolean {
  const x = norm(a), y = norm(b);
  if (!x || !y) return false;
  if (x === y) return true;
  const [short, long] = x.length <= y.length ? [x, y] : [y, x];
  return short.length >= 2 && long.includes(short);
}

export function findMap(project: Project, name: string): GameMap | undefined {
  const maps = Object.values(project.maps);
  return maps.find((m) => m.id === name || norm(m.name ?? "") === norm(name)) ?? maps.find((m) => sameName(m.name ?? "", name));
}
export function findEvent(map: GameMap, name: string): GameEvent | undefined {
  const evs = map.events ?? [];
  const label = (e: GameEvent) => String((e as unknown as Obj).name ?? "");
  return evs.find((e) => e.id === name || norm(label(e)) === norm(name)) ?? evs.find((e) => sameName(label(e), name));
}

const BRANCH_KEYS = new Set(["then", "else", "branch", "commands", "body", "loop", "beats"]);
const isBranchKey = (key: string): boolean => BRANCH_KEYS.has(key) || key.endsWith("Branch");

export function walk(list: unknown, visit: (cmd: Obj) => void): void {
  if (!Array.isArray(list)) return;
  for (const raw of list) {
    const cmd = obj(raw);
    if (!cmd) continue;
    visit(cmd);
    // 갈래 이름은 명령마다 다르다 — 전투 victoryBranch/defeatBranch/escapeBranch, 상점 transactionBranch… 「…Branch」 배열은 모두 걷는다
    // (2026-10-29 standin monster: 챔피언 전투 victoryBranch 의 setSwitch mx_ending 을 못 봐 blueprint-condition-unset 거짓 막힘).
    for (const [key, value] of Object.entries(cmd)) if (Array.isArray(value) && isBranchKey(key)) walk(value, visit);
    if (Array.isArray(cmd.options)) for (const o of cmd.options) walk(obj(o)?.branch, visit);
    if (Array.isArray(cmd.branches)) for (const b of cmd.branches) walk(obj(b)?.commands, visit);
  }
}
export function pagesOf(ev: GameEvent): Obj[] {
  const pages = ((ev as unknown as Obj).pages as unknown[] | undefined) ?? [];
  return pages.map((p) => obj(p) ?? {});
}
function leafConds(page: Obj): Obj[] {
  const out: Obj[] = [];
  const visit = (c: unknown): void => {
    if (Array.isArray(c)) { c.forEach(visit); return; }
    const o = obj(c);
    if (!o) return;
    if (Array.isArray(o.all)) o.all.forEach(visit);
    else if (Array.isArray(o.any)) o.any.forEach(visit);
    else out.push(o);
  };
  visit(page.conditions);
  return out;
}

type Setter = { switches: Set<string>; items: Set<string>; variables: Set<string>; ends: boolean; commonEvents: Set<string> };
export function settersOf(commands: unknown): Setter {
  const s: Setter = { switches: new Set(), items: new Set(), variables: new Set(), ends: false, commonEvents: new Set() };
  walk(commands, (cmd) => {
    if (cmd.kind === "setSwitch" && cmd.value !== false) s.switches.add(String(cmd.switchId));
    else if (cmd.kind === "changeItem" && cmd.op !== "-=") s.items.add(String(cmd.itemId));
    else if (cmd.kind === "setVariable" && cmd.op !== "-=") s.variables.add(String(cmd.variableId));
    else if (cmd.kind === "triggerEnding") s.ends = true;
    else if (cmd.kind === "script" && typeof cmd.source === "string" && /\btriggerEnding\s*\(/u.test(cmd.source)) s.ends = true;
    else if (cmd.kind === "callCommonEvent") s.commonEvents.add(String(cmd.commonEventId));
    // 상점 구입도 물건을 준다.
    else if (cmd.kind === "shop") for (const id of (cmd.itemIds as unknown[] | undefined) ?? []) s.items.add(String(id));
  });
  return s;
}
function merge(into: Setter, from: Setter): void {
  for (const k of ["switches", "items", "variables", "commonEvents"] as const) for (const v of from[k]) into[k].add(v);
  into.ends ||= from.ends;
}
/** 이벤트 하나가 (부르는 공통 이벤트 및 실시간 액션 처치 스위치까지) 켜는 것. */
export function eventSetter(project: Project, ev: GameEvent): Setter {
  const pgs = pagesOf(ev);
  const s = settersOf(pgs.map((p) => p.commands).flat());
  for (const p of pgs) {
    const ae = obj(p.actionEnemy);
    if (ae && typeof ae.onDefeatSwitchId === "string" && ae.onDefeatSwitchId.trim()) {
      s.switches.add(ae.onDefeatSwitchId.trim());
    }
  }
  merge(s, settersOf((ev as unknown as Obj).commands));
  const ces = new Map(((project.commonEvents ?? []) as unknown as Obj[]).map((ce) => [String(ce.id), ce]));
  const seen = new Set<string>();
  const queue = [...s.commonEvents];
  while (queue.length) {
    const id = queue.shift()!;
    if (seen.has(id)) continue;
    seen.add(id);
    const sub = settersOf(ces.get(id)?.commands);
    merge(s, sub);
    queue.push(...sub.commonEvents);
  }
  return s;
}

/** 이벤트 하나가 (부르는 공통 이벤트까지) 켜는 스위치·주는 아이템·엔딩 호출 — 경로 빌더가 모델이 지은 단계를 그대로 두고 뒤 단계를 이을 때. */
export function eventGives(project: Project, ev: GameEvent): { switches: string[]; items: string[]; ends: boolean } {
  const s = eventSetter(project, ev);
  return { switches: [...s.switches], items: [...s.items], ends: s.ends };
}

/** 페이지가 열리는 조건(스위치·아이템·변수) — 한 페이지라도 조건이 다 채워질 수 있으면 그 이벤트는 열린다. */
type PageNeed = { kind: "switch" | "item" | "variable"; id: string };
const POSITIVE_OPS = new Set([">=", ">", "=="]);
export function pageNeeds(page: Obj): PageNeed[] {
  return leafConds(page).flatMap((c): PageNeed[] => c.kind === "switch" && c.value !== false && c.switchId !== undefined ? [{ kind: "switch" as const, id: String(c.switchId) }]
    : c.kind === "item" && c.present !== false && c.itemId !== undefined ? [{ kind: "item" as const, id: String(c.itemId) }]
      : c.kind === "variable" && c.variableId !== undefined && Number(c.value ?? 0) > 0 && POSITIVE_OPS.has(String(c.op ?? "")) ? [{ kind: "variable" as const, id: String(c.variableId) }] : []);
}
export const hasCommands = (page: Obj) => Array.isArray(page.commands) && page.commands.length > 0;

// ── 번호·암호 단계 ─────────────────────────────────────────────────────────
/** 청사진 단계가 번호·암호를 맞히는 단계인가(명시적 kind === "puzzle"). */
export function isCodeStep(step: { readonly event: string; readonly action: string; readonly gives: string; readonly needs?: string; readonly kind?: GameBlueprintStepKind }): boolean {
  return step.kind === "puzzle";
}
const isInput = (cmd: Obj) => cmd.kind === "inputNumber" || (cmd.kind === "choices" && Array.isArray(cmd.options) && cmd.options.length > 1);
const progresses = (cmd: Obj) => cmd.kind === "triggerEnding" || (cmd.kind === "setSwitch" && cmd.value !== false) || (cmd.kind === "changeItem" && cmd.op !== "-=") || cmd.kind === "transfer";
/** 명령 목록(공통 이벤트 호출 포함)에 입력이 있나. */
function hasInput(project: Project, commands: unknown, seen = new Set<string>()): boolean {
  let found = false;
  const ces = new Map(((project.commonEvents ?? []) as unknown as Obj[]).map((ce) => [String(ce.id), ce]));
  walk(commands, (cmd) => {
    if (found) return;
    if (isInput(cmd)) found = true;
    else if (cmd.kind === "callCommonEvent") { const id = String(cmd.commonEventId); if (!seen.has(id)) { seen.add(id); found = hasInput(project, ces.get(id)?.commands, seen); } }
  });
  return found;
}
/** 입력(번호·고르기) 뒤 갈래 안에서만 켜지는 스위치·변수 — 이것을 조건으로 건 페이지는 입력을 거친 뒤에만 열린다. */
function inputGatedFlags(project: Project): Set<string> {
  const out = new Set<string>();
  const pages = Object.values(project.maps).flatMap((m) => (m.events ?? []).flatMap((ev) => pagesOf(ev)));
  const lists = [...pages.map((p) => p.commands), ...((project.commonEvents ?? []) as unknown as Obj[]).map((ce) => ce.commands)];
  for (const list of lists) {
    if (!Array.isArray(list) || !hasInput(project, list)) continue;
    // 맨 윗줄(갈래 밖)에서 켜는 것은 입력과 상관없이 켜진다 — 갈래 안에서 켜는 것만.
    const top = new Set((list as unknown[]).map((c) => obj(c)).filter((c): c is Obj => !!c && c.kind === "setSwitch").map((c) => String(c.switchId)));
    walk(list, (cmd) => {
      if (cmd.kind === "setSwitch" && cmd.value !== false && !top.has(String(cmd.switchId))) out.add(`switch:${String(cmd.switchId)}`);
      if (cmd.kind === "inputNumber" && cmd.variableId !== undefined) out.add(`variable:${String(cmd.variableId)}`);
    });
  }
  return out;
}
/**
 * 번호·암호 단계 이벤트가 정말 입력을 거쳐야 넘어가나. 넘어가게 하는(엔딩·스위치·아이템·이동) 페이지마다
 * (a) 그 페이지에 입력이 있고 넘어가는 명령이 입력 뒤 갈래 안에만 있거나, (b) 입력 갈래에서만 켜지는 스위치·변수를 조건으로 건다.
 * 아니면 그 페이지 설명을 돌려준다(통과면 undefined).
 */
export function codeStepBypass(project: Project, ev: GameEvent): string | undefined {
  const gated = inputGatedFlags(project);
  for (const [i, page] of pagesOf(ev).entries()) {
    const cmds = Array.isArray(page.commands) ? (page.commands as unknown[]) : [];
    let moves = false;
    walk(cmds, (c) => { if (progresses(c)) moves = true; });
    if (!moves) continue;
    const conds = leafConds(page);
    if (conds.some((c) => (c.kind === "switch" && c.value !== false && gated.has(`switch:${String(c.switchId)}`)) || (c.kind === "variable" && gated.has(`variable:${String(c.variableId)}`)))) continue;
    if (hasInput(project, cmds)) {
      const bare = cmds.map((c) => obj(c)).find((c) => !!c && progresses(c));
      if (!bare) continue;
      return `${i + 1}쪽이 번호를 받고도 맞든 틀리든 ${String(bare.kind)} 를 한다(정답 갈래 밖)`;
    }
    return `${i + 1}쪽이 번호 입력·고르기 없이 ${cmds.map((c) => obj(c)).filter((c) => !!c && progresses(c)).map((c) => String(c!.kind)).join("·") || "다음으로 넘기기"} 를 한다`;
  }
  return undefined;
}

// ── 전투 단계 ─────────────────────────────────────────────────────────────
/** 청사진 단계가 싸워 이기는 단계인가(명시적 kind === "battle"). */
export function isBattleStep(step: { readonly event: string; readonly action: string; readonly kind?: GameBlueprintStepKind }): boolean {
  return step.kind === "battle";
}
const isVictoryFork = (cmd: Obj) => cmd.kind === "fork" && obj(cmd.condition)?.kind === "battleResult" && obj(cmd.condition)?.result === "victory";
const isBattleBranchCmd = (cmd: Obj) => cmd.kind === "battleProcessing" || cmd.kind === "tacticsBattle";
/** 명령 목록에서 전투 승리 갈래 밖에 있는 넘어가는 명령(첫 것). */
function progressOutsideVictory(list: unknown): Obj | undefined {
  if (!Array.isArray(list)) return undefined;
  for (const raw of list) {
    const cmd = obj(raw);
    if (!cmd) continue;
    if (progresses(cmd)) return cmd;
    for (const [key, value] of Object.entries(cmd)) {
      if (!Array.isArray(value)) continue;
      if (isVictoryFork(cmd) && key === "then") continue;
      if (isBattleBranchCmd(cmd) && key === "victoryBranch") continue;
      if (isBranchKey(key)) { const hit = progressOutsideVictory(value); if (hit) return hit; }
    }
    if (Array.isArray(cmd.options)) for (const o of cmd.options) { const hit = progressOutsideVictory(obj(o)?.branch); if (hit) return hit; }
  }
  return undefined;
}
/** 전투 승리 갈래(턴제·8×6 격자전·실시간 액션 처치/아레나 클리어) 안에서만 켜지는 스위치 — 그 스위치를 조건으로 건 페이지는 이긴 뒤에만 열린다. */
export function victoryGatedSwitches(project: Project): Set<string> {
  const out = new Set<string>();
  for (const m of Object.values(project.maps)) {
    if (typeof m.actionArena?.onClearSwitchId === "string" && m.actionArena.onClearSwitchId.trim()) {
      out.add(m.actionArena.onClearSwitchId.trim());
    }
    for (const ev of m.events ?? []) {
      for (const p of pagesOf(ev)) {
        const ae = obj(p.actionEnemy);
        if (ae && typeof ae.onDefeatSwitchId === "string" && ae.onDefeatSwitchId.trim()) {
          out.add(ae.onDefeatSwitchId.trim());
        }
      }
    }
  }
  const lists = [...Object.values(project.maps).flatMap((m) => (m.events ?? []).flatMap((ev) => pagesOf(ev).map((p) => p.commands))), ...((project.commonEvents ?? []) as unknown as Obj[]).map((ce) => ce.commands)];
  for (const list of lists) walk(list, (cmd) => {
    const inside = isVictoryFork(cmd) ? cmd.then : isBattleBranchCmd(cmd) ? cmd.victoryBranch : undefined;
    walk(inside, (c) => { if (c.kind === "setSwitch" && c.value !== false && c.switchId !== undefined) out.add(String(c.switchId)); });
  });
  // 같은 스위치를 승리 갈래 밖에서도 켜면 이긴 표시가 아니다.
  for (const list of lists) {
    const outside = (l: unknown): void => {
      if (!Array.isArray(l)) return;
      for (const raw of l) {
        const cmd = obj(raw);
        if (!cmd) continue;
        if (cmd.kind === "setSwitch" && cmd.value !== false) out.delete(String(cmd.switchId));
        for (const [key, value] of Object.entries(cmd)) if (Array.isArray(value) && !(isVictoryFork(cmd) && key === "then") && !(isBattleBranchCmd(cmd) && key === "victoryBranch") && isBranchKey(key)) outside(value);
      }
    };
    outside(list);
  }
  return out;
}
/** 전투 단계 이벤트가 정말 이겨야 넘어가나. 넘어가는 페이지마다 승리 스위치(또는 실시간 액션 처치 셀프스위치) 조건이거나, 넘어가는 명령이 승리 갈래 안에만 있다. 아니면 설명. */
export function battleStepBypass(project: Project, ev: GameEvent): string | undefined {
  const won = victoryGatedSwitches(project);
  const pgs = pagesOf(ev);
  const actionDefeatSelfKeys = new Set<string>();
  for (const p of pgs) {
    const ae = obj(p.actionEnemy);
    if (ae && typeof ae.enemyId === "string" && ae.enemyId.trim()) {
      actionDefeatSelfKeys.add(typeof ae.onDefeatSelfSwitch === "string" && ae.onDefeatSelfSwitch ? ae.onDefeatSelfSwitch : "A");
    }
  }
  for (const [i, page] of pgs.entries()) {
    let moves = false;
    walk(page.commands, (c) => { if (progresses(c)) moves = true; });
    if (!moves) continue;
    const conds = leafConds(page);
    if (conds.some((c) => c.kind === "switch" && c.value !== false && won.has(String(c.switchId)))) continue;
    if (actionDefeatSelfKeys.size > 0 && conds.some((c) => c.kind === "selfSwitch" && c.value !== false && actionDefeatSelfKeys.has(String(c.key ?? "")))) continue;
    const bare = progressOutsideVictory(page.commands);
    if (!bare) continue;
    let fights = false;
    walk(page.commands, (c) => { if (isBattleBranchCmd(c)) fights = true; });
    return fights ? `${i + 1}쪽이 전투 결과와 상관없이(승리 갈래 밖) ${String(bare.kind)} 를 한다` : `${i + 1}쪽이 전투 없이 ${String(bare.kind)} 를 한다(보스를 이긴 표시 스위치를 조건으로 걸지 않았다)`;
  }
  return undefined;
}

// ── 갇힌 방에서 걸어 나가는 길 ─────────────────────────────────────────────
// 왜(2026-10-29 mt3 flash 방탈출): 밀실 남쪽 틈에 시작 «빈 맵»으로 가는 이동 칸이 조건 없이 남아, 잠긴 방인데 걸어서 나갔다.
// 빈 시작 맵 은퇴(blankStart.ts)는 자리표시 맵만 치우므로, 장소 맵이 아니면서 그림이 있는 맵(옛 마을·현관)으로 가는 출구는 못 잡는다.
/** 조건 없이 열리는 페이지에서 청사진 장소가 아닌 맵으로 가는 이동. */
interface EscapeLeak { readonly mapId: string; readonly eventId: string; readonly x: number; readonly y: number; readonly toMapId: string }
export function escapeLeaks(project: Project): EscapeLeak[] {
  const bp = project.gameBlueprint;
  if (!bp || !isEscapeBlueprint(bp)) return [];
  const places = new Set(bp.steps.flatMap((s) => { const m = findMap(project, s.place); return m ? [m.id] : []; }));
  const out: EscapeLeak[] = [];
  for (const mapId of places) for (const ev of project.maps[mapId]?.events ?? []) {
    for (const page of pagesOf(ev)) {
      if (leafConds(page).length) continue;
      let to: string | undefined;
      walk(page.commands, (cmd) => { if (!to && cmd.kind === "transfer" && typeof cmd.mapId === "string" && !places.has(cmd.mapId)) to = cmd.mapId; });
      if (to) { out.push({ mapId, eventId: ev.id, x: ev.x, y: ev.y, toMapId: to }); break; }
    }
  }
  return out;
}

/** 경로 막힘의 고칠 동사 한 줄 — 하위 도구(upsert_event·define_ending…)를 하나씩 맞추게 하지 않는다(2026-10-28 mt2 Flash: upsert_event 6번 인자 실패). */
const BLUEPRINT_PATH_FIX = "고치기: build_blueprint_path 를 한 번 부른다 — 청사진 단계대로 이벤트·조건·스위치·아이템·엔딩 호출을 함수가 짓는다(대사만 steps[{id,lines}] 로 준다).";
export const BLUEPRINT_PATH_IDS: ReadonlySet<string> = new Set(["blueprint-event-unreachable", "blueprint-event-missing", "blueprint-event-empty", "blueprint-condition-unset", "blueprint-condition-order", "blueprint-no-ending", "blueprint-code-bypass", "blueprint-battle-bypass", "blueprint-escape-leak"]);

interface BlueprintWalk {
  readonly blockers: BlueprintBlocker[];
  readonly lines: string[];
}

/** 청사진 경로를 데이터로 걷는다. 청사진이 없으면 빈 결과. */
/**
 * 청사진 단계 이벤트와 이름이 같은데 다른 맵에 남은 사본 — 그 사본이 전투를 하거나 엔딩을 부르면 단계를 건너뛰는 지름길이다.
 * 2026-10-29 vm3 flash jrpg: 「마왕과의 결전」이 동굴(청사진 장소)과 시작 마을 둘에 있었고, 마을 쪽이 열쇠만 있으면 바로 싸우고 엔딩 — 자동 플레이가 동굴을 건너뛰었다.
 */
export function strayStepCopies(project: Project): { mapId: string; eventId: string; x: number; y: number; step: string; canonicalMapId: string }[] {
  const bp = project.gameBlueprint;
  if (!bp) return [];
  const out: { mapId: string; eventId: string; x: number; y: number; step: string; canonicalMapId: string }[] = [];
  for (const step of bp.steps) {
    const home = findMap(project, step.place);
    const canonical = home ? findEvent(home, step.event) : undefined;
    if (!home || !canonical || !pagesOf(canonical).some(hasCommands)) continue;
    for (const map of Object.values(project.maps)) {
      if (map.id === home.id) continue;
      for (const ev of map.events ?? []) {
        if (norm(String((ev as unknown as Obj).name ?? "")) !== norm(step.event)) continue;
        const text = JSON.stringify(pagesOf(ev));
        if (!eventSetter(project, ev).ends && !text.includes('"battleProcessing"')) continue;
        out.push({ mapId: map.id, eventId: ev.id, x: ev.x, y: ev.y, step: step.id, canonicalMapId: home.id });
      }
    }
  }
  return out;
}

export function walkBlueprint(project: Project): BlueprintWalk {
  const bp = project.gameBlueprint;
  if (!bp) return { blockers: [], lines: [] };
  const blockers: BlueprintBlocker[] = [];
  const lines: string[] = [];
  const add = (id: string, message: string, evidence: string) => blockers.push({ id, message, evidence });
  const resolved = bp.steps.map((step) => {
    const map = findMap(project, step.place);
    const ev = map ? findEvent(map, step.event) : undefined;
    return { step, map, ev };
  });
  // 1) 맵·이벤트가 있나
  for (const r of resolved) {
    if (!r.map) { add("blueprint-place-missing", `청사진 ${r.step.id} 의 장소 「${r.step.place}」 맵이 없다 — 짓거나, 다른 이름으로 지었으면 write_blueprint 로 청사진의 place 를 실제 맵 이름에 맞춘다.`, `${r.step.id} place=${r.step.place}`); continue; }
    if (!r.ev) add("blueprint-event-missing", `청사진 ${r.step.id} 의 이벤트 「${r.step.event}」가 「${r.map.name}」(${r.map.id})에 없다 — 이 단계(${r.step.action})를 할 이벤트를 두거나, 다른 이름으로 두었으면 write_blueprint 로 event 를 실제 이벤트 이름에 맞춘다.`, `${r.step.id} ${r.map.id} event=${r.step.event}`);
  }
  // 2) 시작에서 걸어 닿나
  const mapIds = [...new Set(resolved.flatMap((r) => r.map ? [r.map.id] : []))];
  if (mapIds.length) {
    const path = walkGame(project, mapIds);
    for (const id of path.unreached) {
      const step = resolved.find((r) => r.map?.id === id)!.step;
      add("blueprint-place-unreachable", `청사진 ${step.id} 의 「${project.maps[id]?.name ?? id}」(${id}) 에 시작 맵에서 문·길을 따라 걸어 닿지 못한다 — create_transfer_pair 로 앞 단계 장소와 잇는다.`, `${step.id} ${id}`);
    }
  }
  // 2b) 단계 이벤트 옆에 걸어 가 설 칸이 있나(시작점·착지점에서, 같은 높이 이벤트는 못 지난다) — mt2 deepseek: 쪽지가 통로를 막아 자물쇠에 못 갔다.
  for (const r of resolved) {
    if (!r.map || !r.ev) continue;
    if (unreachableEvents(project, r.map.id, [r.ev.id]).length) add("blueprint-event-unreachable", `청사진 ${r.step.id} 「${r.step.event}」(${r.map.id} ${r.ev.id}, (${r.ev.x},${r.ev.y})) 옆에 걸어 가서 설 칸이 없다(벽이나 다른 이벤트가 길목을 막았다) — 플레이어가 조사할 수 없다.`, `${r.step.id} ${r.ev.id} (${r.ev.x},${r.ev.y})`);
  }
  // 3) 조건을 켜는 곳이 그 단계 전에 있나(또는 경로 밖 아무 이벤트가 켜나)
  const stepSetters = resolved.map((r) => r.ev ? eventSetter(project, r.ev) : undefined);
  const pathIds = new Set(resolved.flatMap((r) => r.ev && r.map ? [`${r.map.id}/${r.ev.id}`] : []));
  const offPath: Setter = { switches: new Set(), items: new Set(), variables: new Set(), ends: false, commonEvents: new Set() };
  for (const map of Object.values(project.maps)) for (const ev of map.events ?? []) if (!pathIds.has(`${map.id}/${ev.id}`)) merge(offPath, eventSetter(project, ev));
  const nameOf = (kind: string, id: string): string => {
    const list = kind === "switch" ? project.switches : kind === "variable" ? project.variables : (project.database.items as unknown as { id: string; name?: string }[] | undefined);
    const hit = (list as unknown as { id: string; name?: string }[] | undefined)?.find((x) => String(x.id) === id);
    return hit?.name ? `${hit.name}(${id})` : id;
  };
  resolved.forEach((r, k) => {
    if (!r.ev || !r.map) return;
    const pages0 = pagesOf(r.ev).filter(hasCommands);
    // 일을 하는 페이지(켜기·주기·엔딩·이동·전투)만 본다 — 조건 없는 「아직 조사할 필요가 없다」 잠김 페이지가 있으면 단계가 열린 것으로 쳐서,
    // 일하는 페이지의 조건(「사건 조사 시작」)을 아무도 켜지 않는 것을 못 봤다(2026-10-29 vm3 argon 추리: 자동 플레이가 2층 창문에서 멈춤).
    const doing = pages0.filter((page) => {
      const s = settersOf(page.commands);
      if (s.ends || s.switches.size > 0 || s.items.size > 0 || s.variables.size > 0) return true;
      let hit = false;
      walk(page.commands, (c) => { if (c.kind === "transfer" || c.kind === "battleProcessing") hit = true; });
      return hit;
    });
    // 같은 이벤트가 뒤 단계도 맡으면(「여관 주인」이 의뢰와 범인 지목을 함께) 뒤 단계 조건만 거는 페이지는 그 뒤 단계의 일이다 — 여기서 「순서가 틀렸다」고 하지 않는다.
    const sharedLater = resolved.some((o, j) => j > k && o.ev?.id === r.ev!.id && o.map?.id === r.map!.id);
    const laterOnly = (page: Obj) => { const before = new Set<string>(); for (let j = 0; j < k; j++) if (stepSetters[j]) for (const id of [...stepSetters[j]!.switches, ...stepSetters[j]!.items]) before.add(id); return pageNeeds(page).some((n) => !before.has(n.id) && !offPath.switches.has(n.id) && !offPath.items.has(n.id)); };
    const pool = doing.length ? doing : pages0;
    const own = sharedLater ? pool.filter((page) => !laterOnly(page)) : pool;
    const pages = own.length ? own : sharedLater ? pages0.filter((page) => !laterOnly(page)) : pool;
    if (!pages.length) return;
    if (!pages0.length) { add("blueprint-event-empty", `청사진 ${r.step.id} 「${r.step.event}」(${r.map.id} ${r.ev.id}) 에 실행할 명령이 하나도 없다 — ${r.step.action} 를 할 수 있게 대사·선택·결과를 넣는다.`, `${r.step.id} ${r.ev.id}`); return; }
    const before: Setter = { switches: new Set(), items: new Set(), variables: new Set(), ends: false, commonEvents: new Set() };
    // 자기 자신이 켜는 것(다른 페이지·날마다 오르는 카운터)도 앞에 있는 것으로 본다 — 다시 말을 걸면 열린다.
    for (let j = 0; j <= k; j++) if (stepSetters[j]) merge(before, stepSetters[j]!);
    const after: Setter = { switches: new Set(), items: new Set(), variables: new Set(), ends: false, commonEvents: new Set() };
    for (let j = k + 1; j < stepSetters.length; j++) if (stepSetters[j]) merge(after, stepSetters[j]!);
    const has = (s: Setter, n: { kind: string; id: string }) => n.kind === "switch" ? s.switches.has(n.id) : n.kind === "item" ? s.items.has(n.id) : s.variables.has(n.id);
    // 열리는 페이지가 하나라도 있으면 통과. 아니면 가장 가까운 페이지의 막힌 조건을 짚는다.
    const verdicts = pages.map((page) => {
      const needs = pageNeeds(page);
      const never = needs.filter((n) => !has(before, n) && !has(offPath, n) && !has(after, n));
      const late = needs.filter((n) => !has(before, n) && !has(offPath, n) && has(after, n));
      return { never, late };
    });
    if (verdicts.some((v) => !v.never.length && !v.late.length)) return;
    const best = [...verdicts].sort((a, b) => a.never.length - b.never.length || a.late.length - b.late.length)[0]!;
    if (best.never.length) add("blueprint-condition-unset", `청사진 ${r.step.id} 「${r.step.event}」(${r.map.id} ${r.ev.id}) 의 페이지가 ${best.never.map((n) => `${n.kind === "switch" ? "스위치" : n.kind === "item" ? "아이템" : "변수"} ${nameOf(n.kind, n.id)}`).join("·")} 를 조건으로 거는데 그것을 켜는·주는 이벤트가 게임 어디에도 없다 — 앞 단계(${resolved[k - 1]?.step.event ?? "시작"})의 결과에서 켜게 한다.`, `${r.step.id} ${r.ev.id} needs ${best.never.map((n) => n.id).join(",")}`);
    else add("blueprint-condition-order", `청사진 ${r.step.id} 「${r.step.event}」 의 조건 ${best.late.map((n) => nameOf(n.kind, n.id)).join("·")} 은 뒤 단계에서만 켜진다 — 앞 단계에서 켜지게 순서를 바로잡는다.`, `${r.step.id} ${r.ev.id} late ${best.late.map((n) => n.id).join(",")}`);
  });
  // 3b) 번호·암호를 맞히는 단계가 정말 입력을 거쳐야 넘어가나(조사만 하면 엔딩이 나오지 않나).
  for (const r of resolved) {
    if (!r.ev || !r.map || !isCodeStep(r.step)) continue;
    const why = codeStepBypass(project, r.ev);
    if (why) add("blueprint-code-bypass", `청사진 ${r.step.id} 「${r.step.event}」(${r.map.id} ${r.ev.id}) 은 번호·암호를 맞히는 단계(${r.step.action})인데 ${why} — 조사만 하면 ${r === resolved.at(-1) ? "엔딩" : "다음 단계"}로 넘어가 퍼즐이 없다.`, `${r.step.id} ${r.ev.id} ${why}`);
  }
  // 3b') 싸워 이기는 단계가 정말 이겨야 넘어가나(보스를 지나쳐 조사만 해도 엔딩이 나오지 않나).
  for (const r of resolved) {
    if (!r.ev || !r.map || isCodeStep(r.step) || !isBattleStep(r.step)) continue;
    const why = battleStepBypass(project, r.ev);
    if (why) add("blueprint-battle-bypass", `청사진 ${r.step.id} 「${r.step.event}」(${r.map.id} ${r.ev.id}) 은 싸워 이기는 단계(${r.step.action})인데 ${why} — 이기지 않아도 ${r === resolved.at(-1) ? "엔딩" : "다음 단계"}로 넘어간다. build_blueprint_path 를 다시 부르면 그 맵 보스 전투의 승리 스위치를 조건으로 걸거나(보스가 없으면 이 이벤트 안에서 싸우고 승리 갈래에서만) 넘어가게 고친다.`, `${r.step.id} ${r.ev.id} ${why}`);
  }
  // 3c) 갇힌 방 게임인데 청사진 장소 밖으로 조건 없이 걸어 나가는 이동이 있나.
  for (const leak of escapeLeaks(project)) add("blueprint-escape-leak", `방탈출 청사진인데 「${project.maps[leak.mapId]?.name ?? leak.mapId}」(${leak.mapId}) (${leak.x},${leak.y}) 이동 ${leak.eventId} 가 조건 없이 청사진 장소가 아닌 「${project.maps[leak.toMapId]?.name ?? leak.toMapId}」(${leak.toMapId})로 나간다 — 잠긴 방을 퍼즐 없이 걸어서 빠져나간다.`, `${leak.mapId} ${leak.eventId} → ${leak.toMapId}`);
  // 4) 마지막 단계가 엔딩을 부르나 — 직접, 공통 이벤트로, 또는 켠 스위치가 여는 다른 이벤트(자동 실행 엔딩)로.
  const last = resolved.at(-1);
  if (last?.ev && last.map) {
    const s = stepSetters.at(-1)!;
    let ends = s.ends;
    if (!ends) for (const map of Object.values(project.maps)) for (const ev of map.events ?? []) {
      if (ends) break;
      for (const page of pagesOf(ev)) {
        const needs = pageNeeds(page);
        if (needs.length && needs.some((n) => (n.kind === "switch" ? s.switches : n.kind === "item" ? s.items : s.variables).has(n.id)) && settersOf(page.commands).ends) { ends = true; break; }
      }
    }
    // 첫 판 MVP 는 엔딩을 만들지 않는다 — 마지막 단계는 끝 지점 스위치까지(judge/blueprintScale.MVP_REACHED_SWITCH).
    if (!ends && bp.scale !== "mvp") add("blueprint-no-ending", `청사진 마지막 단계 ${last.step.id} 「${last.step.event}」(${last.map.id} ${last.ev.id}) 가 엔딩을 부르지 않는다 — 이 이벤트(또는 이 이벤트가 켜는 스위치로 열리는 자동 실행 이벤트)에 엔딩 「${bp.ending.name}」을 연결한다.`, `${last.step.id} ${last.ev.id}`);
  }
  // 5) 게임 어디에도 엔딩을 부르는 맵 이벤트가 없다 — 마지막 단계 이벤트가 없어 4)가 건너뛰어도 막는다(mt2 Flash·Argon: define_ending 만 하고 끝났다).
  if (bp.scale !== "mvp" && !blockers.some((b) => b.id === "blueprint-no-ending")) {
    const anyEnding = Object.values(project.maps).some((map) => (map.events ?? []).some((ev) => eventSetter(project, ev).ends));
    // 맨 앞에 둔다 — 출하 검사는 앞 6개만 싣는다.
    if (!anyEnding) blockers.unshift({ id: "blueprint-no-ending", message: `게임 어디에도 엔딩 「${bp.ending.name}」을 부르는 맵 이벤트가 없다(define_ending 은 정의일 뿐이다) — 새 플레이어가 게임을 끝낼 수 없다.`, evidence: `triggerEnding 0 · endings ${(project.endings ?? []).length}` });
  }
  // 경로 막힘에는 고칠 동사 한 줄을 붙인다(한 번만 — 메시지마다 같은 줄을 반복하지 않는다).
  const firstPath = blockers.findIndex((b) => BLUEPRINT_PATH_IDS.has(b.id));
  if (firstPath >= 0) blockers[firstPath] = { ...blockers[firstPath]!, message: `${blockers[firstPath]!.message} ${BLUEPRINT_PATH_FIX}` };
  lines.push(`청사진 경로 ${bp.steps.length}단계: ${resolved.map((r) => `${r.step.id} ${r.map ? "맵✓" : "맵✗"}${r.ev ? "이벤트✓" : r.map ? "이벤트✗" : ""}`).join(" · ")} · 막힘 ${blockers.length}`);
  return { blockers, lines };
}

// ── 설계자(다른 모델)가 청사진을 쓰는 길 — 비교 C(Argon 설계 + Flash 실행) ──────────────────────

/** 설계자에게 청사진 JSON 하나를 받아 온다. 한 번 틀리면 틀린 이유를 그대로 붙여 한 번 더. */
export async function designBlueprint(chat: (messages: readonly unknown[], signal?: AbortSignal) => Promise<string>, task: string, brief: string, signal?: AbortSignal): Promise<{ blueprint: GameBlueprint } | { error: string }> {
  const system = [
    "너는 RPG 편집기 조수의 설계자다. 사용자 요청으로 게임 하나의 청사진을 JSON 한 덩어리로만 쓴다(설명·코드 울타리 없이).",
    BLUEPRINT_CARD,
    `JSON 모양: ${JSON.stringify(WRITE_BLUEPRINT_SCHEMA)}`,
    "장소는 이 편집기가 지을 수 있는 것(마을·거리·집·실내 방·던전·동굴)으로. 크기는 기본이 첫 판 MVP(scale:\"mvp\"): 장소 3~5곳(장소마다 10×10 이상·사람이나 조사 이벤트 하나), 핵심 루프 하나, 핵심 경로 3~6단계(단계마다 앞 단계가 켠 스위치를 조건으로 읽는다), 새 플레이어가 5~10분 안에 마지막 단계에 닿는 크기이고 엔딩 이벤트는 만들지 않는다(마지막 단계가 첫 판의 끝 지점, ending 칸은 나중 전체 게임의 목표). 요청이 큰 게임·긴 게임을 분명히 청할 때만 scale:\"full\" 로 장소 6~8곳·단계 6~8·40분 크기로 쓴다.",
  ].join("\n");
  let last = "";
  for (let attempt = 0; attempt < 2; attempt++) {
    const user = attempt === 0 ? `요청: ${task}\n\n${brief}` : `앞 답을 읽지 못했다: ${last}\n같은 요청으로 JSON 한 덩어리만 다시 쓴다.\n요청: ${task}`;
    let reply = "";
    try { reply = await chat([{ role: "system", content: system }, { role: "user", content: user }], signal); }
    catch (error) { return { error: `설계자 호출 실패: ${error instanceof Error ? error.message : String(error)}` }; }
    const body = reply.slice(reply.indexOf("{"), reply.lastIndexOf("}") + 1);
    let parsed: unknown;
    try { parsed = JSON.parse(body); } catch (error) { last = `JSON 이 아니다(${error instanceof Error ? error.message : String(error)})`; continue; }
    const result = parseBlueprintArgs(parsed, task);
    if ("blueprint" in result) return result;
    last = result.error;
  }
  return { error: `설계자 청사진을 읽지 못했다: ${last}` };
}

/** 짓는 동사 결과 뒤에 붙이는 청사진 진행(매 단계가 청사진과 대조되게). */
export function blueprintProgressNote(project: Project): string | undefined {
  if (!project.gameBlueprint) return undefined;
  const walked = walkBlueprint(project);
  return ["[청사진 진행]", ...walked.lines, ...walked.blockers.slice(0, 4).map((b) => `- ${b.message}`)].join("\n");
}
