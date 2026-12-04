// 관문·비평·화면 검수가 짚은 것을 할 일 항목으로 맞춘다(옛 «한 바퀴 더» 글 대신 — 2026-10-30 omo 고리).
// 같은 문제(열쇠)는 새 항목을 만들지 않고, 닫힌 항목이면 다시 연다(시도 +1). 사라진 문제의 항목은 함수가 닫는다.
import type { V2GateProblem } from "./finishGate";
import { TODO_MAX_ATTEMPTS, isOpen, type TodoStore } from "../loop/todoStore";
import type { TodoItem } from "../todo/types";
import type { ProjectIndex } from "../loop/refs";

/** 출하 차단 중 «편집기 기본값이 남았다» 계열(shipChecks EDITOR_DEFAULT_INVENTORY 의 그림·오프닝·제목) — 앞 턴 결과라는 이유로 면제하지 않는다. */
const SHIP_DEFAULT_LEAK: ReadonlySet<string> = new Set(["ending-bg", "ending-screen", "title-image", "title-name", "bundled-picture", "art-generation", "opening", "opening-music", "opening-missing", "maps-min", "quests-min", "act-depth-min"]);

/** 관문이 낸 항목의 열쇠인가 — 판정 묶음(game·ship·scene·play)이나 장소 고치기(place). 검토자(adv·lead)·화면 검수(vqa) 열쇠는 아니다. */
const GATE_KEY_PREFIXES = ["game:", "ship:", "scene:", "play:", "place:"] as const;
const isGateKey = (key: string): boolean => GATE_KEY_PREFIXES.some((p) => key.startsWith(p));

const keyOf = (store: TodoStore, item: TodoItem): string | undefined => store.meta.get(item.id)?.key;

/** 다시 연 항목이 시도 상한이면 막힘으로 닫는다. */
function capReopened(store: TodoStore, items: readonly TodoItem[], what: string): TodoItem[] {
  const capped: TodoItem[] = [];
  for (const item of items) {
    if (item.attempts >= TODO_MAX_ATTEMPTS && isOpen(item.status)) { store.block(item, `${what} — ${item.attempts}번 다시 나옴, 고치지 못함`, "auto"); capped.push(item); }
  }
  return capped;
}

/**
 * 끝맺음 관문 문제(v2GateProblems)를 gate·critic 항목으로. capMapIds = 고치기 상한에 닿은 장소 맵 — 그 맵의 장소 항목이 문제 목록에서 사라져도
 * «고쳐짐»이 아니라 «상한»이다(막힘으로 닫는다).
 */
const ID_PREFIXES = ["sw_", "var_", "ev_", "map_", "item_", "troop_", "enemy_", "actor_", "skill_", "state_", "class_", "armor_", "weapon_", "chest_", "npc_", "tex_"] as const;
const isWordChar = (c: string | undefined): boolean => !!c && ((c >= "a" && c <= "z") || (c >= "A" && c <= "Z") || (c >= "0" && c <= "9") || c === "_");
const isLowerIdent = (s: string): boolean => {
  if (!s.includes("_") || s.startsWith("_") || s.endsWith("_") || s.includes("__")) return false;
  if (!(s[0]! >= "a" && s[0]! <= "z")) return false;
  for (let i = 1; i < s.length; i++) {
    const c = s[i]!;
    if (!((c >= "a" && c <= "z") || (c >= "0" && c <= "9") || c === "_")) return false;
  }
  return !ID_PREFIXES.some((p) => s.startsWith(p));
};

function scanTools(text: string): { named: string[]; mentioned: string[] } {
  const named: string[] = [];
  const mentioned: string[] = [];
  const seenNamed = new Set<string>(), seenMentioned = new Set<string>();
  let i = 0;
  while (i < text.length) {
    if (!isWordChar(text[i])) { i++; continue; }
    let j = i;
    while (j < text.length && isWordChar(text[j])) j++;
    const tok = text.slice(i, j);
    if (isLowerIdent(tok)) {
      if (!seenMentioned.has(tok)) { seenMentioned.add(tok); mentioned.push(tok); }
      let k = j;
      while (k < text.length && (text[k] === " " || text[k] === "\t")) k++;
      if ((text[k] === "{" || text[k] === "(") && !seenNamed.has(tok)) { seenNamed.add(tok); named.push(tok); }
    }
    i = j;
  }
  return { named, mentioned };
}

/** 문제 글이 고치는 법으로 이르는 도구 이름들(`configure_field_menu{…}`·`upsert_actor(…)` 모양). */
function namedTools(text: string): string[] { return scanTools(text).named; }

/** 문제 글에 이름만 나온 도구 후보(«create_transfer_pair 로 잇는다» — 호출 모양이 아니다). 싣는 데만 쓴다 — 없는 이름이어도 항목을 빼지 않는다. */
function mentionedTools(text: string): string[] { return scanTools(text).mentioned; }

function parseNextCall(text: string): { verb: string; argsJson: string } | undefined {
  const marker = "Next call: ";
  const start = text.indexOf(marker);
  if (start < 0) return undefined;
  const lineEnd = text.indexOf("\n", start);
  const slice = lineEnd >= 0 ? text.slice(start + marker.length, lineEnd) : text.slice(start + marker.length);
  const open = slice.indexOf("({");
  if (open <= 0) return undefined;
  const verb = slice.slice(0, open);
  for (let k = 0; k < verb.length; k++) if (!isWordChar(verb[k])) return undefined;
  const close = slice.indexOf("})", open + 1);
  if (close < 0) return undefined;
  return { verb, argsJson: slice.slice(open + 1, close + 1) };
}

function scanEventIds(text: string): string[] {
  const out = new Set<string>();
  const isEvChar = (c: string | undefined) => !!c && (isWordChar(c) || c === "-");
  let idx = text.indexOf("ev_");
  while (idx >= 0) {
    if (!isWordChar(text[idx - 1])) {
      let end = idx + 3;
      while (end < text.length && isEvChar(text[end])) end++;
      if (end > idx + 3) out.add(text.slice(idx, end));
    }
    idx = text.indexOf("ev_", idx + 3);
  }
  return [...out];
}

/**
 * addTool = 관문 글이 이른 도구 하나를 모델의 도구 목록에 올린다: "loaded" = 지금 올렸다(묶음 밖 도구·아직 안 실은 도구), "ready" = 이미 목록에 있다, undefined = 조수 v2 에 없는 이름.
 * loaded = 고치기 차례를 위해 올린 도구 이름, unfixable = 고치는 도구가 v2 에 없어 뺀 항목(완료를 막지 않는다 — 최종 보고에 적는다).
 */
export function syncGateItems(store: TodoStore, problems: readonly V2GateProblem[], capMapIds: ReadonlySet<string>, available?: ReadonlySet<string>, addTool?: (name: string) => "loaded" | "ready" | undefined): { opened: TodoItem[]; closed: TodoItem[]; capped: TodoItem[]; loaded: string[]; unfixable: TodoItem[] } {
  // 2026-11-11 전에 저장된 할 일은 글로 만든 열쇠를 들고 있다 — 같은 문제가 지금도 있으면 지금 열쇠로 옮긴다(막힌 채 이어 받은 항목이 새 항목으로 다시 열리지 않게).
  for (const p of problems) {
    const old = p.textKey && p.textKey !== p.key ? store.byKey(p.textKey) : undefined;
    if (old && !store.byKey(p.key)) store.meta.set(old.id, { ...(store.meta.get(old.id) ?? {}), key: p.key });
  }
  const keys = new Set(problems.map((p) => p.key));
  const closed: TodoItem[] = [];
  for (const item of store.items) {
    if (item.source !== "gate" && item.source !== "critic") continue;
    const key = keyOf(store, item);
    if (!key || !isGateKey(key) || keys.has(key)) continue;
    // 앞 턴에서 막힌 채 이어 받은 항목인데 이번 턴 검사에는 안 나온다 — 고쳐진 것이 아니라 검사의 기준(시작 저장본·이 실행이 지은 장소)이 옮겨 간 것이다.
    // 이번 턴의 일이 아니므로 뺀다(막힌 채 두면 다시 나올 길이 없어 그 뒤 모든 턴이 미완료가 된다).
    if (item.status === "blocked" && store.meta.get(item.id)?.restored) { store.drop(item, `앞 턴에서 막힘(${item.blockedReason ?? "이유 없음"}) — 이번 턴 함수 검사에는 나오지 않는다(기존 결함)`, "auto"); closed.push(item); continue; }
    if (!isOpen(item.status) && !(item.status === "completed" && store.meta.get(item.id)?.closedBy === "model")) continue;
    const mapId = key.startsWith("place:") ? key.slice(6, key.indexOf(":", 6)) : "";
    if (mapId && capMapIds.has(mapId)) store.block(item, "장소 고치기 상한에 닿음 — 남은 문제로 보고", "auto");
    else store.done(item, { pass: true, detail: "함수 검사에서 사라짐" }, "auto");
    closed.push(item);
  }
  const opened = [
    ...store.append("함수 검사", problems.filter((p) => p.source === "gate").map((p) => ({ content: p.text, key: p.key, ...(p.en ? { en: p.en } : {}) })), "gate"),
    ...store.append("비평", problems.filter((p) => p.source === "critic").map((p) => ({ content: p.text, key: p.key })), "critic"),
  ];
  const capped = capReopened(store, opened, "같은 문제");
  // 고치는 법으로 이른 도구가 이 요청의 묶음에 없으면 고치기 차례에 싣는다 — «도구가 없다» 막힘에 완료가 걸리지 않게. 조수 v2 에 없는 이름일 때만 뺀 채 보고한다.
  const loaded: string[] = [];
  const unfixable: TodoItem[] = [];
  if (available) for (const item of opened) {
    if (!isOpen(item.status)) continue;
    const full = problems.find((p) => p.key === keyOf(store, item))?.text ?? item.content;
    const named = namedTools(full);
    // 이름만 나온 도구(«create_transfer_pair 로 잇는다»)도 싣는다 — 2026-11-12 Haiku village-chief-house: 호출 모양이 아니라 안 실렸고 모델이 «도구가 없다» 로 막았다.
    const all = [...named, ...mentionedTools(full).filter((t) => !named.includes(t))];
    if (!all.length) continue;
    const state = all.map((t) => addTool?.(t) ?? (available.has(t) ? "ready" as const : undefined));
    loaded.push(...all.filter((t, k) => state[k] === "loaded" && !loaded.includes(t)));
    if (!named.length || state.some((s) => s)) continue;
    store.drop(item, `고치는 도구(${named.join(", ")})가 조수 v2 에 없다 — 이 요청에서 고칠 수 없음`, "auto");
    unfixable.push(item);
  }
  // 게임 검사·관문이 «이 호출이면 풀린다» 를 문구 맨 끝에 적었는데 항목 내용은 220자에서 잘린다(todoStore) —
  // 잘리지 않은 문제 글에서 꺼내 항목의 다음 호출(meta.nextCall)로 둔다. 재주입의 «Next call» 이 이 호출 그대로 나간다.
  // 출하 차단 줄은 «[출하 차단 id] 문구 고치지 못하면 …» 로 꼬리 문장이 붙는다(verbs.ts gameProblemTexts) — 호출은 문구 끝이 아니라 중간에 있으므로 끝 고정 없이 첫 «})» 까지 읽는다(JSON 안에는 «})» 가 없다).
  // 같은 열쇠의 항목이 아직 열려 있으면 append 는 opened 에 넣지 않는다 — 호출이 바뀌었거나 모델이 호출해 meta 가 지워졌어도 다시 채우도록 열린 gate 항목 전부를 돈다.
  for (const item of store.items) {
    if (item.source !== "gate" || !isOpen(item.status)) continue;
    const call = parseNextCall(problems.find((p) => p.key === keyOf(store, item))?.text ?? "");
    if (!call || (available && !available.has(call.verb))) continue;
    try {
      const args: unknown = JSON.parse(call.argsJson);
      if (args && typeof args === "object" && !Array.isArray(args)) store.meta.set(item.id, { ...(store.meta.get(item.id) ?? {}), nextCall: { verb: call.verb, text: `${call.verb}(${call.argsJson})` } });
    } catch { /* 뼈대로 */ }
  }
  return { opened: opened.filter((i) => !capped.includes(i) && !unfixable.includes(i)), closed, capped, loaded, unfixable };
}

/** 무-Todo 직행 턴용: 끝맺음 관문 문제에서 고치는 도구를 싣고, 조수 v2 에 고치는 도구가 없는 문제는 뺀다. */
export function prepareDirectGateRepair(
  problems: readonly V2GateProblem[],
  available?: ReadonlySet<string>,
  addTool?: (name: string) => "loaded" | "ready" | undefined,
): { fixable: V2GateProblem[]; loaded: string[]; unfixable: V2GateProblem[] } {
  const fixable: V2GateProblem[] = [];
  const unfixable: V2GateProblem[] = [];
  const loaded: string[] = [];
  for (const p of problems) {
    if (!available) { fixable.push(p); continue; }
    const named = namedTools(p.text);
    const all = [...named, ...mentionedTools(p.text).filter((t) => !named.includes(t))];
    if (!all.length) { fixable.push(p); continue; }
    const states = all.map((t) => addTool?.(t) ?? (available.has(t) ? "ready" as const : undefined));
    for (const [k, t] of all.entries()) if (states[k] === "loaded" && !loaded.includes(t)) loaded.push(t);
    if (!named.length || states.some(Boolean)) fixable.push(p);
    else unfixable.push(p);
  }
  return { fixable, loaded, unfixable };
}

/**
 * 시작 저장본에 이미 있던 결함을 가른다(2026-10-30 감독: 이번 턴에 생긴 결함만 완료를 막는다).
 *  - 게임 검사 문제의 열쇠가 시작 저장본 검사(v2BaselineGameKeys)에도 있으면 기존 결함
 *  - 문제 글이 짚는 이벤트(ev_…)가 모두 시작 저장본에 같은 지문으로 있거나 함수 마감만 건드렸으면(조수가 안 건드린 기존 이벤트) 기존 결함 — 요청 범위 밖
 * 장소 고치기(place:)는 이번 실행이 지은 장소라 늘 이번 턴 결함이다.
 */
export function splitPreexisting(problems: readonly V2GateProblem[], baselineKeys: ReadonlySet<string> | undefined, baseline: ProjectIndex | undefined, now: ProjectIndex | undefined, autoTouched?: ReadonlyMap<string, string>): { current: V2GateProblem[]; preexisting: V2GateProblem[] } {
  const current: V2GateProblem[] = [];
  const preexisting: V2GateProblem[] = [];
  const byId = new Map<string, string[]>();
  for (const key of now?.events.keys() ?? []) { const id = key.slice(key.indexOf(":") + 1); byId.set(id, [...(byId.get(id) ?? []), key]); }
  for (const p of problems) {
    if (!p.finding) { current.push(p); continue; }
    // 편집기 기본값이 남은 것(출하 차단 ending-bg·title-image·opening…)은 시작 저장본에 있었어도 이번 턴이 끝낼 일이다 — 이어 하는 턴의 시작 저장본은 앞 턴의 결과라
    // 기본 그림도 «기존 결함»이 되어 완료를 막지 못했다(2026-11-09 assistant-reward village-1: 엔딩 기본 그림이 2턴째에 항목이 안 됐다).
    // 시작 저장본 대조는 글까지 같아야 한다 — 같은 규칙이라도 이번 턴에 새로 생긴 것(글이 다르다)은 기존 결함이 아니다.
    if (baselineKeys?.has(p.textKey ?? p.key) && !(p.finding.judge === "ship" && SHIP_DEFAULT_LEAK.has(p.finding.id))) { preexisting.push(p); continue; }
    if (p.finding.judge === "play") { current.push(p); continue; }
    const ids = p.finding.target?.eventId ? [p.finding.target.eventId] : scanEventIds(p.text);
    const keys = ids.flatMap((id) => byId.get(id) ?? []);
    // 함수 마감(출구 길 잇기·출구 넓히기)만 건드린 기존 이벤트도 «조수가 안 건드림»으로 본다 — 2026-10-30 boss-room: 마감이 버들마을 출구를 옮기자
    // 원래 그림 없던 출구가 이번 턴 변경으로 잡혀 세 판 모두 할 일이 됐다.
    const untouched = !!baseline && !!now && ids.length > 0 && keys.length > 0
      && keys.every((k) => baseline.events.get(k) === now.events.get(k) || (autoTouched?.has(k) && autoTouched.get(k) === now.events.get(k)));
    (untouched ? preexisting : current).push(p);
  }
  return { current, preexisting };
}
