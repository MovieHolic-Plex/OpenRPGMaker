// 이벤트 편집기 맨 아래 「한 줄 고치기」. 오른쪽 조수 채팅 세션을 빌리지 않고 이벤트별 독립
// 병렬 실행기(runToolAsync / runSmallTask)로 바로 고친다.
//
// 동시성 규칙:
//  - 서로 다른 이벤트는 같은 맵에서도 동시에 병렬 실행된다(오른쪽 조수와 완전 분리).
//  - 같은 이벤트에 연속 요청이 들어오면 이벤트별 FIFO 대기열로 차례대로 실행해 덮어쓰기를 막는다.
//  - 편집기 창을 닫아도 실행은 끊지 않고 맵 위 이벤트 왼쪽 위 숫자 아이콘에 계속 표시되며,
//    끝나면 맵 이벤트에 바로 반영된다(사람이 그 사이 직접 고쳤으면 덮지 않고 오류 배지로 알림).
//  - 범위는 지금 연 이벤트(모든 페이지)와 같은 맵 다른 이벤트의 명령이다(퍼즐처럼 이벤트 여럿에 걸친 고치기).
//    그 밖(다른 맵·자료집·이벤트 모습·조건)을 건드리면 통째로 버린다.
import { conversationScopeKey } from "@/ai/conversationStore";
import { isAssistantEndpointReady } from "@/ai/assistantEndpoint";
import { loadAiConfig } from "@/ai/llmClient";
import {
  cancelEventAiRuns,
  registerEventAiRun,
  scheduleEventAiTurn,
  subscribeEventAiStatus,
  type EventAiRunHandle,
} from "@/editor/eventAiStatus";
import { replaceEventPageCommands } from "@/editor/eventPages";
import { recordProjectSnapshot } from "@/editor/mapEditHistory";
import { runToolAsync } from "@/editor/tools/asyncToolRunner";
import { EVENT_COMMAND_ASSIST_TOOL } from "@/editor/tools/eventCommandAssistTool";
import { store } from "@/project/store";
import type { Command, EventPage, GameEvent, MapId, Project } from "@/project/types";
import { el } from "@/util/dom";
import { jsonEqual } from "@/util/structuralJson";
import { countCommandDiff, diffCommandLists, hasCommandDiffChanges, type CommandDiffRow } from "./commandDiff";
import { viewLevelHintFor, type ViewLevelSignal } from "./viewLevelHint";

export const EVENT_EDIT_HIGHLIGHT_MS = 2500;
const EVENT_AI_EDIT_CONCURRENCY = 6;

export interface EventEditPageChange {
  readonly eventId: string;
  readonly pageId: string;
  readonly before: readonly Command[];
  readonly after: readonly Command[];
}

export interface EditStep {
  readonly changes: readonly EventEditPageChange[];
  readonly summary: string;
}

export interface EventAiEditExecutionRequest {
  readonly mode: "page" | "linked";
  readonly mapId: MapId;
  readonly eventId: string;
  readonly pageId: string;
  readonly prompt: string;
  readonly before: Project;
  readonly signal: AbortSignal;
}

export interface EventAiEditExecutionResult {
  readonly ok: boolean;
  readonly after?: Project;
  readonly error?: string;
  readonly summaryText?: string;
}

export type EventAiEditExecutor = (request: EventAiEditExecutionRequest) => Promise<EventAiEditExecutionResult>;

interface QueuedEditTask {
  readonly id: number;
  readonly projectKey: string;
  readonly eventKey: string;
  readonly mapId: MapId;
  readonly eventId: string;
  readonly pageId: string;
  readonly prompt: string;
  readonly controller: AbortController;
  readonly handle: EventAiRunHandle;
  cancelled: boolean;
  running: boolean;
  startedAt: number;
}

interface LineState {
  steps: EditStep[];
  status: { text: string; kind: "ok" | "fail" | "busy" | "hint" | "" };
  draft: string;
  changed: Map<string, Set<string>>;
  changedAt: number;
  undoCount: number;
}

const states = new Map<string, LineState>();
let statesProject = "";
let nextTaskId = 1;
const taskQueue: QueuedEditTask[] = [];
const liveApplyByEvent = new Map<string, {
  readonly apply: (eventId: string, pageId: string, commands: readonly Command[]) => void;
  readonly isConnected: () => boolean;
}>();
const liveSurfaceByEvent = new Map<string, () => void>();
let liveInput: HTMLInputElement | null = null;
let liveRun: (() => boolean) | null = null;
let customExecutor: EventAiEditExecutor | null = null;
let projectSwitchUnsub: (() => void) | null = null;
const undoListeners = new Set<(eventKey: string, count: number) => void>();

function currentProjectKey(): string {
  const identity = store.getProjectIdentity();
  return `${identity.kind}:${identity.id}`;
}

function keyOf(mapId: MapId, eventId: string): string {
  const project = currentProjectKey();
  if (project !== statesProject) {
    abortAllQueuedTasks();
    states.clear();
    liveApplyByEvent.clear();
    liveSurfaceByEvent.clear();
    statesProject = project;
  }
  return `${mapId}:${eventId}`;
}

function ensureProjectSwitchWatch(): void {
  if (projectSwitchUnsub) return;
  projectSwitchUnsub = store.subscribe((_project, change) => {
    if (change.projectSwitch !== true) return;
    abortAllQueuedTasks();
    states.clear();
    liveApplyByEvent.clear();
    liveSurfaceByEvent.clear();
    statesProject = currentProjectKey();
  });
}

function stateOf(key: string): LineState {
  let state = states.get(key);
  if (!state) {
    state = { steps: [], status: { text: "", kind: "" }, draft: "", changed: new Map(), changedAt: 0, undoCount: 0 };
    states.set(key, state);
  }
  return state;
}

function tasksForEvent(eventKey: string): QueuedEditTask[] {
  return taskQueue.filter((task) => task.eventKey === eventKey && !task.cancelled);
}

function notifySurface(eventKey: string): void {
  liveSurfaceByEvent.get(eventKey)?.();
}

function abortAllQueuedTasks(): void {
  for (const task of [...taskQueue]) {
    task.cancelled = true;
    task.controller.abort();
    task.handle.dismiss();
  }
  taskQueue.length = 0;
}

/** 테스트 전용: 이벤트 한 줄 고치기 실행기를 주입한다(null 로 복원). */
export function setEventAiEditExecutorForTest(executor: EventAiEditExecutor | null): void {
  customExecutor = executor;
}

/** 말로 고친 것을 되돌린 횟수(이 이벤트). 신호 기반 「보통」 제안이 듣는다. */
export function onEventEditLineUndo(listener: (eventKey: string, count: number) => void): () => void {
  undoListeners.add(listener);
  return () => undoListeners.delete(listener);
}

/** 이 페이지에서 방금 바뀐 맨 위 명령 경로(JSON). 2.5초가 지나면 빈 집합. */
export function eventEditLineChangedPaths(mapId: MapId, eventId: string, pageId: string, now = Date.now()): ReadonlySet<string> {
  const state = states.get(keyOf(mapId, eventId));
  if (!state || now - state.changedAt > EVENT_EDIT_HIGHLIGHT_MS) return new Set();
  return state.changed.get(pageId) ?? new Set();
}

/** 우클릭 「AI 로 이벤트 …」 같은 입구가 열린 편집기의 입력칸으로 초점을 준다. */
export function focusEventEditLine(): boolean {
  if (!liveInput?.isConnected) return false;
  liveInput.focus();
  return true;
}

/**
 * 경고 팝오버의 「조수에게 고쳐달라 하기」 등 내부 입구가 현재 이벤트의 한 줄 고치기에
 * 구체적인 수리 요청을 채우고 즉시 실행한다.
 */
export function submitEventEditLine(text: string): boolean {
  const trimmed = text.trim();
  if (!trimmed || !liveInput?.isConnected || liveInput.disabled || !liveRun) return false;
  liveInput.value = trimmed;
  liveInput.dispatchEvent(new Event("input", { bubbles: true }));
  liveInput.focus();
  return liveRun();
}

/** 막히는 신호 하나. 보기 제안이 나오면(쉬움·보통, 14일 안 처음) 열린 편집기의 요약줄 자리에 한 줄 띄운다. */
export function noteViewLevelSignal(signal: ViewLevelSignal): boolean {
  if (!liveInput?.isConnected) return false;
  const eventKey = liveInput.dataset.eventKey;
  if (!eventKey) return false;
  const hint = viewLevelHintFor(signal);
  if (!hint) return false;
  const state = stateOf(eventKey);
  state.status = { text: hint, kind: "hint" };
  notifySurface(eventKey);
  return true;
}

export function resetEventEditLineForTest(): void {
  abortAllQueuedTasks();
  for (const waiter of slotWaiters.splice(0)) {
    waiter.signal.removeEventListener("abort", waiter.onAbort);
  }
  activeEditSlots = 0;
  states.clear();
  liveApplyByEvent.clear();
  liveSurfaceByEvent.clear();
  statesProject = "";
  liveInput = null;
  liveRun = null;
  customExecutor = null;
  undoListeners.clear();
}

/** 맨 위 명령 경로 중 바뀐 것(지운 줄은 그 뒤 줄 자리). */
export function changedTopLevelPaths(before: readonly Command[], after: readonly Command[]): Set<string> {
  const rows = diffCommandLists(before, after);
  const changed = new Set<string>();
  let afterIndex = 0;
  for (const row of rows) {
    if (row.status === "remove") {
      changed.add(JSON.stringify([Math.min(afterIndex, Math.max(0, after.length - 1))]));
      continue;
    }
    if (row.status !== "keep" || hasCommandDiffChanges([row])) changed.add(JSON.stringify([afterIndex]));
    afterIndex += 1;
  }
  return changed;
}

function fieldOf(value: object | undefined, key: string): unknown {
  return value === undefined ? undefined : (value as unknown as Record<string, unknown>)[key];
}

function eventOf(project: Project, mapId: MapId, eventId: string): GameEvent | undefined {
  return project.maps[mapId]?.events.find((event) => event.id === eventId);
}

/**
 * 초안이 이 맵 이벤트들의 페이지 명령만 바꿨는지. 바꿨으면 (이벤트, 페이지)별 변경(연 이벤트 먼저), 아니면 이유.
 * 다른 맵·자료집·맵 설정이나 이벤트의 명령 아닌 칸(그림·조건·페이지 수), 이벤트 더하기·빼기는 거절한다.
 */
export function eventCommandChanges(
  before: Project, after: Project, mapId: MapId, eventId: string,
): { ok: true; changes: EventEditPageChange[] } | { ok: false; reason: string } {
  const outside = "이 맵 이벤트 밖까지 바꾸려 해서 하나도 바꾸지 않았어요.";
  for (const key of new Set([...Object.keys(before), ...Object.keys(after)])) {
    if (key === "maps") continue;
    if (!jsonEqual(fieldOf(before, key), fieldOf(after, key))) return { ok: false, reason: outside };
  }
  for (const id of new Set([...Object.keys(before.maps), ...Object.keys(after.maps)])) {
    const oldMap = before.maps[id];
    const newMap = after.maps[id];
    if (id !== mapId) {
      if (!jsonEqual(oldMap, newMap)) return { ok: false, reason: outside };
      continue;
    }
    if (!oldMap || !newMap) return { ok: false, reason: outside };
    for (const field of new Set([...Object.keys(oldMap), ...Object.keys(newMap)])) {
      if (field === "events") continue;
      if (!jsonEqual(fieldOf(oldMap, field), fieldOf(newMap, field))) return { ok: false, reason: outside };
    }
    if (oldMap.events.length !== newMap.events.length) return { ok: false, reason: outside };
    for (let index = 0; index < oldMap.events.length; index += 1) {
      if (oldMap.events[index]!.id !== newMap.events[index]!.id) return { ok: false, reason: outside };
    }
  }
  const oldEvents = before.maps[mapId]?.events ?? [];
  const newEvents = after.maps[mapId]?.events ?? [];
  if (!oldEvents.some((event) => event.id === eventId)) return { ok: false, reason: "고칠 이벤트를 찾지 못했어요." };
  const shape = "명령 말고 이벤트 설정(모습·조건·페이지)까지 바꾸려 해서 하나도 바꾸지 않았어요.";
  const own: EventEditPageChange[] = [];
  const others: EventEditPageChange[] = [];
  for (let index = 0; index < oldEvents.length; index += 1) {
    const oldEvent = oldEvents[index]!;
    const newEvent = newEvents[index]!;
    if (jsonEqual(oldEvent, newEvent)) continue;
    const { pages: oldPages = [], ...oldRest } = oldEvent;
    const { pages: newPages = [], ...newRest } = newEvent;
    if (!jsonEqual(oldRest, newRest) || oldPages.length !== newPages.length) return { ok: false, reason: shape };
    for (let pageIndex = 0; pageIndex < oldPages.length; pageIndex += 1) {
      const { commands: oldCommands, ...oldPage } = oldPages[pageIndex]!;
      const { commands: newCommands, ...newPage } = newPages[pageIndex]!;
      if (!jsonEqual(oldPage, newPage)) return { ok: false, reason: shape };
      if (jsonEqual(oldCommands, newCommands)) continue;
      const change = { eventId: oldEvent.id, pageId: oldPages[pageIndex]!.id, before: oldCommands, after: newCommands };
      (oldEvent.id === eventId ? own : others).push(change);
    }
  }
  return { ok: true, changes: [...own, ...others] };
}

const LINK_KEYS = /"(switchId|variableId|itemId)":"([^"]+)"/gu;
/** 이보다 많은 이벤트 명령이 쓰는 스위치·변수는 이야기 전체 깃발이라 연결로 보지 않는다(마을 허브가 수십 개를 끌고 왔다). */
export const LINKED_REF_MAX_EVENTS = 4;
export const LINKED_EVENTS_MAX = 5;

/**
 * 같은 맵에서 이 이벤트와 **명령**이 같은 스위치·변수·물건을 쓰는 이벤트(퍼즐 손잡이·상자처럼 이어진 것).
 * 페이지 조건만 같은 것은 연결이 아니고, 맵에서 넓게 쓰는 깃발은 빼며, 겹치는 것이 많은 순으로 최대 다섯.
 */
export function linkedMapEvents(project: Project, mapId: MapId, eventId: string): GameEvent[] {
  const events = project.maps[mapId]?.events ?? [];
  const refsOf = (event: GameEvent): Set<string> => {
    const refs = new Set<string>();
    const text = JSON.stringify((event.pages ?? []).map((page) => page.commands));
    for (const match of text.matchAll(LINK_KEYS)) refs.add(`${match[1]}:${match[2]}`);
    return refs;
  };
  const refsByEvent = new Map(events.map((event) => [event.id, refsOf(event)]));
  const users = new Map<string, number>();
  for (const refs of refsByEvent.values()) for (const ref of refs) users.set(ref, (users.get(ref) ?? 0) + 1);
  const ownRefs = [...(refsByEvent.get(eventId) ?? [])].filter((ref) => (users.get(ref) ?? 0) <= LINKED_REF_MAX_EVENTS);
  if (ownRefs.length === 0) return [];
  return events
    .filter((event) => event.id !== eventId)
    .map((event) => ({ event, shared: ownRefs.filter((ref) => refsByEvent.get(event.id)!.has(ref)).length }))
    .filter((row) => row.shared > 0)
    .sort((a, b) => b.shared - a.shared)
    .slice(0, LINKED_EVENTS_MAX)
    .map((row) => row.event);
}

function pageLabel(pages: readonly EventPage[], pageId: string): string {
  const index = pages.findIndex((page) => page.id === pageId);
  const name = pages[index]?.name?.trim();
  return name || `${index + 1}페이지`;
}

/**
 * 「무엇이 바뀌었나」 한 줄: 무엇을 · 어디(연 이벤트의 페이지, 다른 이벤트는 이름). 조수의 마지막 말이 짧으면 그것을 앞에 쓴다.
 * 여러 이벤트면 「이벤트 n개」를 붙인다.
 */
export function editStepSummary(
  changes: readonly EventEditPageChange[], pages: readonly EventPage[], assistantText?: string,
  openEventId?: string, eventNameOf: (eventId: string) => string = (id) => id,
): string {
  const rows: CommandDiffRow[] = changes.flatMap((change) => diffCommandLists(change.before, change.after));
  const counts = countCommandDiff(rows, new Set());
  const parts: string[] = [];
  if (counts.changed > 0) parts.push(`${counts.changed}줄 고침`);
  if (counts.added > 0) parts.push(`${counts.added}줄 더함`);
  if (counts.removed > 0) parts.push(`${counts.removed}줄 지움`);
  const labels: string[] = [];
  for (const change of changes) {
    const label = openEventId === undefined || change.eventId === openEventId
      ? pageLabel(pages, change.pageId)
      : eventNameOf(change.eventId);
    if (!labels.includes(label)) labels.push(label);
  }
  const eventCount = new Set(changes.map((change) => change.eventId)).size;
  const where = [eventCount > 1 ? `이벤트 ${eventCount}개` : "", labels.join(" · ")].filter(Boolean).join(": ");
  const said = assistantText?.replace(/\s+/gu, " ").trim().split(/(?<=[.!?。])\s/u)[0] ?? "";
  const head = said && said.length <= 60 ? said : parts.join(" · ");
  return [head, where].filter(Boolean).join(" · ");
}

export interface EventEditLineOptions {
  readonly mapId: MapId;
  readonly eventId: string;
  readonly activePageId: string;
  readonly pages: readonly EventPage[];
  /** 페이지마다 명령 기록을 거쳐 바꾼다(Ctrl+Z 와 같은 기록). 같은 맵 다른 이벤트도 온다. */
  readonly applyPage: (eventId: string, pageId: string, commands: readonly Command[]) => void;
  readonly undoPage: (eventId: string, pageId: string) => void;
}

export function livePageCommands(mapId: MapId, eventId: string, pageId: string): readonly Command[] | undefined {
  return eventOf(store.getCurrent(), mapId, eventId)?.pages?.find((page) => page.id === pageId)?.commands;
}

/**
 * Ctrl+Z 로 이미 되돌린 단계는 기록에서 뺀다 — 단계의 결과가 지금 명령과 같아야 산 단계다.
 * 여러 이벤트 단계가 일부만 되돌아갔으면(연 이벤트만 Ctrl+Z) 남은 이벤트도 되돌려 한 단계를 통째로 지킨다.
 */
export function pruneUndoneSteps(
  state: { steps: EditStep[] }, mapId: MapId, undoPage?: (eventId: string, pageId: string) => void,
): void {
  while (state.steps.length > 0) {
    const last = state.steps[state.steps.length - 1]!;
    const alive = last.changes.filter((change) => jsonEqual(livePageCommands(mapId, change.eventId, change.pageId), change.after));
    if (alive.length === last.changes.length) return;
    state.steps.pop();
    if (undoPage) for (const change of alive) undoPage(change.eventId, change.pageId);
  }
}

function eventName(mapId: MapId, eventId: string): string {
  return eventOf(store.getCurrent(), mapId, eventId)?.name?.trim() || eventId;
}

function linkedPromptFor(project: Project, mapId: MapId, eventId: string, activePageId: string, text: string): string {
  const ev = eventOf(project, mapId, eventId);
  const pages = (ev?.pages ?? []).map((page, index) => `${index + 1}「${page.name?.trim() || `페이지 ${index + 1}`}」(pageId ${page.id})`).join(", ");
  const active = (ev?.pages ?? []).findIndex((page) => page.id === activePageId) + 1;
  const linked = linkedMapEvents(project, mapId, eventId)
    .map((event) => `「${event.name?.trim() || event.id}」(eventId ${event.id})`);
  return [
    `[이벤트 편집기 한 줄 고치기] 지금 연 이벤트: 「${ev?.name?.trim() || eventId}」 (mapId ${mapId}, eventId ${eventId}).`,
    `페이지: ${pages}. 사용자가 보고 있는 페이지: ${Math.max(1, active)}.`,
    ...(linked.length > 0 ? [`같은 스위치·변수로 이어진 같은 맵 이벤트: ${linked.join(", ")}.`] : []),
    "이 이벤트의 페이지 명령을 고친다. 요청이 퍼즐 정답·순서처럼 이어진 이벤트에 걸리면 같은 맵 이벤트의 페이지 명령도 함께 고친다.",
    "다른 맵·자료집, 이벤트의 모습·조건·페이지 수는 바꾸지 않고 이벤트를 더하거나 지우지 않는다. 요청이 여러 페이지에 걸리면 해당 페이지를 모두 고친다.",
    `요청: ${text}`,
  ].join("\n");
}

async function defaultExecuteEventEdit(request: EventAiEditExecutionRequest): Promise<EventAiEditExecutionResult> {
  const config = loadAiConfig();
  if (!isAssistantEndpointReady(config)) {
    return {
      ok: false,
      error: config.authMode === "chatgpt"
        ? "AI 설정에서 ChatGPT 연결과 모델을 먼저 확인하세요."
        : "AI 설정에서 연결 방식(구독 로그인 또는 API 키)과 모델을 먼저 확인하세요.",
    };
  }
  if (request.mode === "page") {
    const ctx = { project: structuredClone(request.before), currentMapId: request.mapId };
    const result = await runToolAsync(
      ctx,
      EVENT_COMMAND_ASSIST_TOOL,
      {
        mapId: request.mapId,
        eventId: request.eventId,
        pageId: request.pageId,
        prompt: request.prompt,
        mode: "edit",
      },
      {
        config,
        signal: request.signal,
        projectScopeKey: conversationScopeKey(store.getProjectIdentity(), request.before),
        eventCommandScope: { mapId: request.mapId, eventId: request.eventId, pageId: request.pageId, mode: "edit" },
      },
    );
    if (!result.ok) {
      return { ok: false, error: result.summary || "명령을 고치지 못했어요." };
    }
    return { ok: true, after: ctx.project };
  }

  // 이어진 이벤트(퍼즐 손잡이 등) 폴백도 오른쪽 조수 패널을 거치지 않고 독립 smallTask 워커로 돌린다.
  const [{ runSmallTask }, { mapTarget }] = await Promise.all([
    import("@/editor/smallTask/run"),
    import("@/editor/smallTask/target"),
  ]);
  const target = mapTarget(request.before, request.mapId);
  if (!target) return { ok: false, error: "대상 맵을 찾지 못했어요." };
  const after = await runSmallTask(request.before, target, request.prompt, request.signal, request.before);
  return { ok: true, after };
}

let activeEditSlots = 0;
const slotWaiters: Array<{ readonly resolve: () => void; readonly reject: (err: unknown) => void; readonly signal: AbortSignal; readonly onAbort: () => void }> = [];

function acquireEditSlot(signal: AbortSignal): Promise<void> {
  if (signal.aborted) return Promise.reject(signal.reason ?? new DOMException("Aborted", "AbortError"));
  if (activeEditSlots < EVENT_AI_EDIT_CONCURRENCY) {
    activeEditSlots += 1;
    return Promise.resolve();
  }
  return new Promise<void>((resolve, reject) => {
    const waiter = {
      resolve,
      reject,
      signal,
      onAbort: () => {
        const idx = slotWaiters.indexOf(waiter);
        if (idx >= 0) slotWaiters.splice(idx, 1);
        reject(signal.reason ?? new DOMException("Aborted", "AbortError"));
      },
    };
    signal.addEventListener("abort", waiter.onAbort, { once: true });
    slotWaiters.push(waiter);
  });
}

function releaseEditSlot(): void {
  activeEditSlots = Math.max(0, activeEditSlots - 1);
  while (activeEditSlots < EVENT_AI_EDIT_CONCURRENCY && slotWaiters.length > 0) {
    const next = slotWaiters.shift()!;
    next.signal.removeEventListener("abort", next.onAbort);
    if (next.signal.aborted) continue;
    activeEditSlots += 1;
    next.resolve();
  }
}

async function runQueuedTask(task: QueuedEditTask): Promise<void> {
  const executor = customExecutor ?? defaultExecuteEventEdit;
  const state = stateOf(task.eventKey);
  try {
    await scheduleEventAiTurn(task.mapId, task.eventId, task.controller.signal, async () => {
      if (task.cancelled || task.controller.signal.aborted) return;
      if (currentProjectKey() !== task.projectKey) return;
      // 공용 이벤트 차례가 왔을 때만 전역 동시 실행 슬롯(6개)을 점유한다.
      await acquireEditSlot(task.controller.signal);
      try {
        if (task.cancelled || task.controller.signal.aborted) return;
        if (currentProjectKey() !== task.projectKey) return;
        task.running = true;
        task.startedAt = performance.now();
        task.handle.setRunning("명령 고치는 중…");
        notifySurface(task.eventKey);

        const before = store.getCurrent();
        const ev = eventOf(before, task.mapId, task.eventId);
        if (!ev) {
          task.handle.dismiss();
          return;
        }
        const pages = ev.pages ?? [];
        if (!pages.some((p) => p.id === task.pageId)) {
          throw new Error("대상 페이지가 삭제되어 고치지 않았어요.");
        }
        const targetPageId = task.pageId;

        let result = await executor({
          mode: "page",
          mapId: task.mapId,
          eventId: task.eventId,
          pageId: targetPageId,
          prompt: task.prompt,
          before,
          signal: task.controller.signal,
        });
        if (task.cancelled || task.controller.signal.aborted || currentProjectKey() !== task.projectKey) return;

        const linked = linkedMapEvents(before, task.mapId, task.eventId);
        const hasPageChanges = result.ok && result.after
          ? (() => {
              const checked = eventCommandChanges(before, result.after, task.mapId, task.eventId);
              return checked.ok && checked.changes.length > 0;
            })()
          : false;

        if (!hasPageChanges && (linked.length > 0 || pages.length > 1) && !/중단/u.test(result.error ?? "")) {
          task.handle.setStage(linked.length > 0 ? "이어진 이벤트까지 보고 있어요…" : "다른 페이지까지 보고 있어요…");
          notifySurface(task.eventKey);
          result = await executor({
            mode: "linked",
            mapId: task.mapId,
            eventId: task.eventId,
            pageId: targetPageId,
            prompt: linkedPromptFor(before, task.mapId, task.eventId, targetPageId, task.prompt),
            before,
            signal: task.controller.signal,
          });
          if (task.cancelled || task.controller.signal.aborted || currentProjectKey() !== task.projectKey) return;
        }

        if (!result.ok) throw new Error(result.error || "이벤트를 고치지 못했어요.");
        if (!result.after) throw new Error("바꿀 곳을 찾지 못했어요. 무엇을 어디서 바꿀지 다시 말해 주세요.");

        const checked = eventCommandChanges(before, result.after, task.mapId, task.eventId);
        if (!checked.ok) throw new Error(checked.reason);
        if (checked.changes.length === 0) throw new Error("바뀌는 것이 없었어요. 무엇을 어디서 바꿀지 다시 말해 주세요.");

        for (const change of checked.changes) {
          if (!jsonEqual(livePageCommands(task.mapId, change.eventId, change.pageId), change.before)) {
            throw new Error("고치는 사이 이벤트가 바뀌었어요. 다시 Enter 하세요.");
          }
        }

        const liveEvent = eventOf(store.getCurrent(), task.mapId, task.eventId);
        if (!liveEvent) {
          task.handle.dismiss();
          return;
        }
        const line = editStepSummary(
          checked.changes, liveEvent.pages ?? [], result.summaryText, task.eventId, (id) => eventName(task.mapId, id),
        );
        state.changed = new Map(checked.changes
          .filter((change) => change.eventId === task.eventId)
          .map((change) => [change.pageId, changedTopLevelPaths(change.before, change.after)]));
        state.changedAt = Date.now();
        state.status = { text: line, kind: "ok" };

        const liveEntry = liveApplyByEvent.get(task.eventKey);
        if (liveEntry && liveEntry.isConnected()) {
          // 열린 편집기 commandToolbarHistory 에 기록된 단계만 로컬 「되돌리기」 스택에 쌓는다.
          state.steps.push({ changes: checked.changes, summary: line });
          for (const change of [...checked.changes].reverse()) liveEntry.apply(change.eventId, change.pageId, change.after);
        } else {
          if (liveEntry) liveApplyByEvent.delete(task.eventKey);
          // 편집기 창이 닫힌 뒤 끝난 작업은 맵 되돌리기 한 칸과 함께 바로 반영한다(맵 Ctrl+Z 대상).
          recordProjectSnapshot("AI 이벤트 고치기: " + line, task.mapId, { kind: "map", mapId: task.mapId });
          for (const change of [...checked.changes].reverse()) {
            replaceEventPageCommands(task.mapId, change.eventId, change.pageId, change.after);
          }
        }
        task.handle.succeed(line);
        scheduleHighlightClear();
        notifySurface(task.eventKey);
      } finally {
        releaseEditSlot();
      }
    });
  } catch (cause) {
    if (task.cancelled || task.controller.signal.aborted) {
      task.handle.dismiss();
      state.status = { text: "고치기를 멈췄어요.", kind: "ok" };
      notifySurface(task.eventKey);
      return;
    }
    const reason = cause instanceof Error ? cause.message : String(cause);
    state.status = { text: `못 고쳤어요: ${reason}`, kind: "fail" };
    task.handle.fail(reason);
    notifySurface(task.eventKey);
  } finally {
    task.running = false;
    const idx = taskQueue.indexOf(task);
    if (idx >= 0) taskQueue.splice(idx, 1);
    notifySurface(task.eventKey);
  }
}

function enqueueEdit(mapId: MapId, eventId: string, pageId: string, prompt: string): boolean {
  const trimmed = prompt.trim();
  if (!trimmed) return false;
  ensureProjectSwitchWatch();
  const eventKey = keyOf(mapId, eventId);
  const state = stateOf(eventKey);
  const controller = new AbortController();
  const taskId = nextTaskId++;
  let taskRef: QueuedEditTask | null = null;
  const cancelTask = (): void => {
    if (!taskRef || taskRef.cancelled) return;
    taskRef.cancelled = true;
    taskRef.controller.abort();
    const idx = taskQueue.indexOf(taskRef);
    if (idx >= 0 && !taskRef.running) taskQueue.splice(idx, 1);
    taskRef.handle.dismiss();
    notifySurface(eventKey);
  };
  // 새 요청은 항상 queued 로 등록하고, 공용 이벤트 차례 + 실행 슬롯을 확보했을 때만 setRunning 으로 바꾼다.
  const handle = registerEventAiRun({
    mapId,
    eventId,
    kind: "edit",
    prompt: trimmed,
    initialState: "queued",
    stage: "차례를 기다리는 중…",
    cancel: cancelTask,
  });
  const task: QueuedEditTask = {
    id: taskId,
    projectKey: currentProjectKey(),
    eventKey,
    mapId,
    eventId,
    pageId,
    prompt: trimmed,
    controller,
    handle,
    cancelled: false,
    running: false,
    startedAt: performance.now(),
  };
  taskRef = task;
  taskQueue.push(task);
  state.draft = "";
  // 제출 즉시 공용 이벤트 FIFO 차례를 예약해 smallTask 와의 순서를 정확히 지킨다.
  void runQueuedTask(task);
  notifySurface(eventKey);
  return true;
}

export function renderEventEditLine(options: EventEditLineOptions): HTMLElement {
  ensureProjectSwitchWatch();
  const key = keyOf(options.mapId, options.eventId);
  const state = stateOf(key);
  pruneUndoneSteps(state, options.mapId, options.undoPage);

  const summary = el("p", {
    class: "event-edit-line-summary",
    text: state.status.text,
    attrs: { role: "status", "aria-live": "polite" },
    dataset: { testid: "event-edit-line-summary", kind: state.status.kind },
  });
  const input = el("input", {
    class: "event-edit-line-input",
    attrs: {
      type: "text",
      placeholder: "이 이벤트를 어떻게 고칠까요? 적고 Enter",
      "aria-label": "이 이벤트를 말로 고치기",
      enterkeyhint: "send",
    },
    dataset: { testid: "event-edit-line-input", eventKey: key },
  }) as HTMLInputElement;
  input.value = state.draft;

  const undoCount = el("span", { class: "event-edit-line-undo-count", text: String(state.steps.length) });
  const undo = el("button", {
    class: "event-edit-line-undo",
    attrs: { type: "button", title: "말로 고친 것을 한 단계 되돌립니다 (Ctrl+Z)", "aria-label": `되돌리기, ${state.steps.length}단계`, "aria-keyshortcuts": "Control+z Meta+z" },
    dataset: { testid: "event-edit-line-undo" },
    children: [el("span", { class: "event-edit-line-undo-label", text: "되돌리기" }), undoCount],
  }) as HTMLButtonElement;

  const askStop = (): void => {
    const active = tasksForEvent(key);
    if (active.length === 0) return;
    cancelEventAiRuns(options.mapId, options.eventId);
    state.status = { text: "고치기를 멈췄어요.", kind: "ok" };
    syncView();
  };

  const stop = el("button", {
    class: "event-edit-line-stop",
    attrs: { type: "button", title: "고치기를 멈춥니다", "aria-label": "한 줄 고치기 중단" },
    dataset: { testid: "event-edit-line-stop" },
    text: "중단",
    on: { click: askStop },
  }) as HTMLButtonElement;

  let ticker: ReturnType<typeof setInterval> | null = null;
  let unsubStatus: (() => void) | null = null;

  const liveApplyEntry = { apply: options.applyPage, isConnected: () => summary.isConnected };
  const cleanupDetached = (): void => {
    if (ticker !== null) { clearInterval(ticker); ticker = null; }
    unsubStatus?.();
    unsubStatus = null;
    if (liveSurfaceByEvent.get(key) === syncView) liveSurfaceByEvent.delete(key);
    if (liveApplyByEvent.get(key) === liveApplyEntry) liveApplyByEvent.delete(key);
  };

  const syncView = (): void => {
    if (!summary.isConnected && ticker !== null) {
      cleanupDetached();
      return;
    }
    const active = tasksForEvent(key);
    const runningTask = active.find((t) => t.running);
    const queuedCount = active.filter((t) => !t.running).length;

    if (active.length > 0) {
      const elapsedSec = runningTask ? Math.floor((performance.now() - runningTask.startedAt) / 1000) : 0;
      const base = runningTask
        ? `고치는 중…${elapsedSec > 0 ? ` ${elapsedSec}초` : ""}`
        : "차례를 기다리는 중…";
      const suffix = queuedCount > 0 ? ` · 대기 ${queuedCount}` : "";
      summary.textContent = `${base}${suffix} (창을 닫아도 계속 돌아요)`;
      summary.dataset.kind = "busy";
      summary.hidden = false;
      stop.hidden = false;
      if (ticker === null) {
        ticker = setInterval(() => {
          if (!summary.isConnected) { cleanupDetached(); return; }
          syncView();
        }, 1000);
      }
    } else {
      if (ticker !== null) { clearInterval(ticker); ticker = null; }
      summary.textContent = state.status.text;
      summary.dataset.kind = state.status.kind;
      summary.hidden = !state.status.text;
      stop.hidden = true;
    }

    undoCount.textContent = String(state.steps.length);
    undo.setAttribute("aria-label", `되돌리기, ${state.steps.length}단계`);
    undo.hidden = state.steps.length === 0;
  };

  const run = (): boolean => {
    const text = input.value.trim();
    if (!text) return false;
    const queued = enqueueEdit(options.mapId, options.eventId, options.activePageId, text);
    if (queued) {
      input.value = "";
      syncView();
    }
    return queued;
  };

  input.addEventListener("input", () => { state.draft = input.value; });
  input.addEventListener("keydown", (event) => {
    if (!(event instanceof KeyboardEvent)) return;
    if (event.key === "Escape" && tasksForEvent(key).length > 0) {
      event.preventDefault();
      event.stopPropagation();
      askStop();
      return;
    }
    if (event.key === "Enter" && !event.isComposing) {
      event.preventDefault();
      run();
    }
  });
  undo.addEventListener("click", () => {
    pruneUndoneSteps(state, options.mapId, options.undoPage);
    const step = state.steps.pop();
    if (!step) return;
    state.undoCount += 1;
    state.changed = new Map();
    state.status = { text: `되돌렸어요: ${step.summary}`, kind: "ok" };
    for (const change of [...step.changes].reverse()) options.undoPage(change.eventId, change.pageId);
    for (const listener of [...undoListeners]) listener(key, state.undoCount);
    if (state.undoCount === 2) noteViewLevelSignal("undo-twice");
    syncView();
  });

  liveInput = input;
  liveRun = run;
  liveApplyByEvent.set(key, liveApplyEntry);
  liveSurfaceByEvent.set(key, syncView);
  unsubStatus = subscribeEventAiStatus(() => {
    if (!summary.isConnected) { cleanupDetached(); return; }
    syncView();
  });
  syncView();

  return el("div", {
    class: "event-edit-line",
    dataset: { testid: "event-edit-line" },
    children: [
      summary,
      el("div", { class: "event-edit-line-row", children: [input, stop, undo] }),
    ],
  });
}

let highlightTimer: ReturnType<typeof setTimeout> | null = null;
function scheduleHighlightClear(): void {
  if (highlightTimer !== null) clearTimeout(highlightTimer);
  highlightTimer = setTimeout(() => {
    highlightTimer = null;
    if (typeof document === "undefined") return;
    for (const node of document.querySelectorAll(".event-scene-card.is-changed, .cmd-item.is-line-changed")) {
      node.classList.remove("is-changed", "is-line-changed");
      node.querySelector(".event-scene-card-changed")?.remove();
    }
  }, EVENT_EDIT_HIGHLIGHT_MS);
}
