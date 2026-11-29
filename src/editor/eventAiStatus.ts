// editor/eventAiStatus.ts
// 이벤트 내 AI(한 줄 고치기·경고 빠른 수리·조수에게 맡기기·우클릭 AI로 여기에 이벤트)의
// 실행 상태를 한 곳에서 관리한다.
//
// 왜 오른쪽 조수 패널에 띄우지 않는가:
//  - 이벤트 내부 AI는 오른쪽 조수 채팅 스레드와 완전히 독립적으로 돌며,
//    맵 위 이벤트 타일 왼쪽 위와 열린 이벤트 편집기 헤더 왼쪽 위의 작은 숫자 아이콘으로만
//    실행·대기 개수를 표시한다(맵 목록 왼쪽 LLM 숫자 배지 #5433과 같은 규칙).
//  - 서로 다른 이벤트는 같은 맵에서도 병렬로 동시에 돌고, 같은 이벤트에 들어온 연속 요청은
//    이벤트별 FIFO 대기열로 차례대로 실행해 덮어쓰기 충돌을 막는다.

import { JOB_TONE_CSS, jobTone } from "@/editor/aiJobNumbers";
import { eventAiQueue, type EventAiJob } from "@/editor/eventAiQueue/eventAiQueue";
import { store } from "@/project/store";
import type { MapId, Project } from "@/project/types";
import { createLogger } from "@/util/logger";

const log = createLogger("event-ai-status");

export type EventAiRunKind = "edit" | "small-task" | "create";
export type EventAiRunState = "queued" | "running" | "done" | "error";

export interface EventAiRunEntry {
  readonly id: number;
  readonly mapId: MapId;
  readonly eventId?: string;
  readonly cellJobId?: number;
  readonly x?: number;
  readonly y?: number;
  readonly kind: EventAiRunKind;
  readonly prompt: string;
  state: EventAiRunState;
  stage: string;
  error: string | null;
  readonly startedAt: number;
  finishedAt: number | null;
  readonly cancel?: () => void;
  readonly retry?: () => void;
  readonly dismiss?: () => void;
}

export interface EventAiBadge {
  /** 고유 키: `event:<mapId>:<eventId>` 또는 `cell:<mapId>:<x>,<y>` */
  readonly key: string;
  readonly mapId: MapId;
  readonly eventId?: string;
  readonly cellJobId?: number;
  readonly x: number;
  readonly y: number;
  readonly runningCount: number;
  readonly queuedCount: number;
  readonly activeCount: number;
  readonly state: EventAiRunState;
  /** 아이콘 안에 그리는 짧은 문자열: 실행·대기 합계 숫자, 완료 ✓, 오류 ! */
  readonly text: string;
  /** 마우스를 올리면 보이는 한 줄 설명. */
  readonly title: string;
  readonly tone: number;
  readonly toneCss: string;
  readonly runs: readonly EventAiRunEntry[];
}

export interface RegisterEventAiRunInput {
  readonly mapId: MapId;
  readonly eventId: string;
  readonly kind: Exclude<EventAiRunKind, "create">;
  readonly prompt: string;
  readonly initialState?: "queued" | "running";
  readonly stage?: string;
  readonly cancel?: () => void;
  readonly retry?: () => void;
}

export interface EventAiRunHandle {
  readonly id: number;
  setRunning(stage?: string): void;
  setStage(stage: string): void;
  succeed(stage?: string): void;
  fail(error: string): void;
  dismiss(): void;
}

/** 완료 직후 ✓ 배지를 잠깐 보여준 뒤 깔끔하게 치우는 유지 시간(ms). */
export const EVENT_AI_DONE_HOLD_MS = 1600;

type Listener = () => void;

let nextRunId = 1;
const runs = new Map<number, EventAiRunEntry>();
const cleanupTimers = new Map<number, ReturnType<typeof setTimeout>>();
const recentPlaced = new Map<string, { readonly mapId: MapId; readonly eventId: string; readonly x: number; readonly y: number; readonly prompt: string; readonly placedAt: number; readonly timer: ReturnType<typeof setTimeout> }>();
const seenPlacedJobIds = new Set<number>();
const listeners = new Set<Listener>();
const toneByKey = new Map<string, number>();
const eventTurnTail = new Map<string, Promise<void>>();
let nextToneSeed = 1;

let queueUnsub: (() => void) | null = null;
let storeUnsub: (() => void) | null = null;

function toneForKey(key: string): number {
  const existing = toneByKey.get(key);
  if (existing !== undefined) return existing;
  const assigned = jobTone(nextToneSeed++);
  toneByKey.set(key, assigned);
  return assigned;
}

function emit(): void {
  for (const listener of [...listeners]) {
    try { listener(); } catch (error) { log.warn("status listener failed", error); }
  }
}

function clearTimer(id: number): void {
  const timer = cleanupTimers.get(id);
  if (timer !== undefined) {
    clearTimeout(timer);
    cleanupTimers.delete(id);
  }
}

function scheduleAutoDismiss(id: number, ms = EVENT_AI_DONE_HOLD_MS): void {
  clearTimer(id);
  const timer = setTimeout(() => {
    cleanupTimers.delete(id);
    if (runs.delete(id)) emit();
  }, ms);
  cleanupTimers.set(id, timer);
}

function syncPlacedJobsFromQueue(): void {
  const liveIds = new Set<number>();
  let sawNewPlaced = false;
  for (const job of eventAiQueue.list()) {
    liveIds.add(job.id);
    if (job.state === "placed" && job.placedEventId && !seenPlacedJobIds.has(job.id)) {
      seenPlacedJobIds.add(job.id);
      sawNewPlaced = true;
      const key = `event:${job.mapId}:${job.placedEventId}`;
      const existing = recentPlaced.get(key);
      if (existing) clearTimeout(existing.timer);
      const timer = setTimeout(() => {
        recentPlaced.delete(key);
        emit();
      }, EVENT_AI_DONE_HOLD_MS);
      recentPlaced.set(key, {
        mapId: job.mapId,
        eventId: job.placedEventId,
        x: job.x,
        y: job.y,
        prompt: job.prompt,
        placedAt: Date.now(),
        timer,
      });
    }
  }
  for (const id of [...seenPlacedJobIds]) {
    if (!liveIds.has(id)) seenPlacedJobIds.delete(id);
  }
  // 완료 영수증을 recentPlaced 에 옮겼으므로 자동 배치 큐에서는 placed 항목을 바로 비워 draft 메모리가 쌓이지 않게 한다.
  if (sawNewPlaced && eventAiQueue.settings.autoPlace) {
    eventAiQueue.clearPlaced();
  }
}

function ensureWatchers(): void {
  if (!queueUnsub) {
    queueUnsub = eventAiQueue.subscribe(() => {
      syncPlacedJobsFromQueue();
      emit();
    });
  }
  if (!storeUnsub) {
    storeUnsub = store.subscribe((_project, change) => {
      if (change.projectSwitch === true) clearAllRuns();
    });
  }
}

function clearAllRuns(): void {
  for (const run of runs.values()) {
    if (run.state === "running" || run.state === "queued") {
      try { run.cancel?.(); } catch { /* ignore */ }
    }
  }
  for (const timer of cleanupTimers.values()) clearTimeout(timer);
  cleanupTimers.clear();
  for (const entry of recentPlaced.values()) clearTimeout(entry.timer);
  recentPlaced.clear();
  seenPlacedJobIds.clear();
  runs.clear();
  toneByKey.clear();
  eventTurnTail.clear();
  nextToneSeed = 1;
  emit();
}

/**
 * 같은 이벤트에 대한 모든 AI 진입점(한 줄 고치기·조수에게 맡기기 등)이 차례대로 실행되도록
 * 공용 이벤트별 FIFO 슬롯을 예약한다. 서로 다른 이벤트는 서로 기다리지 않고 병렬로 돈다.
 */
export function scheduleEventAiTurn<T>(
  mapId: MapId,
  eventId: string,
  signal: AbortSignal,
  run: () => Promise<T>,
): Promise<T> {
  const key = `${mapId}:${eventId}`;
  const prev = eventTurnTail.get(key) ?? Promise.resolve();
  let release!: () => void;
  const currentDone = new Promise<void>((resolve) => { release = resolve; });
  const nextTail = prev.then(() => currentDone);
  eventTurnTail.set(key, nextTail);
  // B 가 A 를 기다리다 취소되더라도 A 가 끝난 뒤에야 꼬리를 정리해야, C 가 A 와 겹쳐 실행되지 않는다.
  void nextTail.finally(() => {
    if (eventTurnTail.get(key) === nextTail) eventTurnTail.delete(key);
  });

  const waitPrev = new Promise<void>((resolve, reject) => {
    if (signal.aborted) { reject(signal.reason ?? new DOMException("Aborted", "AbortError")); return; }
    const onAbort = () => reject(signal.reason ?? new DOMException("Aborted", "AbortError"));
    signal.addEventListener("abort", onAbort, { once: true });
    void prev.then(() => {
      signal.removeEventListener("abort", onAbort);
      if (signal.aborted) reject(signal.reason ?? new DOMException("Aborted", "AbortError"));
      else resolve();
    });
  });

  return waitPrev
    .then(() => run())
    .finally(() => {
      release();
    });
}

export function subscribeEventAiStatus(listener: Listener): () => void {
  ensureWatchers();
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}

/** 이벤트 내 AI 실행을 등록한다. 반환된 핸들로 진행·완료·실패·해제를 알린다. */
export function registerEventAiRun(input: RegisterEventAiRunInput): EventAiRunHandle {
  ensureWatchers();
  const id = nextRunId++;
  // 같은 이벤트의 이전 오류/완료 잔상은 새 요청이 들어오면 정리한다.
  for (const [otherId, other] of runs) {
    if (other.mapId === input.mapId && other.eventId === input.eventId && (other.state === "done" || other.state === "error")) {
      clearTimer(otherId);
      runs.delete(otherId);
    }
  }
  const entry: EventAiRunEntry = {
    id,
    mapId: input.mapId,
    eventId: input.eventId,
    kind: input.kind,
    prompt: input.prompt.trim(),
    state: input.initialState ?? "running",
    stage: input.stage ?? (input.initialState === "queued" ? "앞선 요청을 기다리는 중" : "AI 작업 중…"),
    error: null,
    startedAt: Date.now(),
    finishedAt: null,
    cancel: input.cancel,
    retry: input.retry,
    dismiss: () => {
      clearTimer(id);
      if (runs.delete(id)) emit();
    },
  };
  runs.set(id, entry);
  emit();

  return {
    id,
    setRunning(stage = "AI 작업 중…") {
      const current = runs.get(id);
      if (!current) return;
      current.state = "running";
      current.stage = stage;
      current.error = null;
      emit();
    },
    setStage(stage: string) {
      const current = runs.get(id);
      if (!current || current.stage === stage) return;
      current.stage = stage;
      emit();
    },
    succeed(stage = "반영 완료") {
      const current = runs.get(id);
      if (!current) return;
      current.state = "done";
      current.stage = stage;
      current.error = null;
      current.finishedAt = Date.now();
      scheduleAutoDismiss(id);
      emit();
    },
    fail(error: string) {
      const current = runs.get(id);
      if (!current) return;
      clearTimer(id);
      current.state = "error";
      current.stage = "";
      current.error = error;
      current.finishedAt = Date.now();
      emit();
    },
    dismiss() {
      clearTimer(id);
      if (runs.delete(id)) emit();
    },
  };
}

export function cancelEventAiRuns(mapId: MapId, eventId: string): void {
  const matching = [...runs.entries()].filter(([, run]) => run.mapId === mapId && run.eventId === eventId);
  if (matching.length === 0) return;
  // 대기 중(queued) 작업을 먼저 빼고 나서 실행 중(running) 작업을 중단해야,
  // 실행 중 중단이 대기열을 pump 해 취소 대상 대기 작업을 시작해 버리는 경쟁을 막는다.
  const ordered = [
    ...matching.filter(([, run]) => run.state === "queued"),
    ...matching.filter(([, run]) => run.state === "running"),
    ...matching.filter(([, run]) => run.state !== "queued" && run.state !== "running"),
  ];
  for (const [id] of ordered) {
    clearTimer(id);
    runs.delete(id);
  }
  for (const [, run] of ordered) {
    if (run.state === "queued" || run.state === "running") {
      try { run.cancel?.(); } catch { /* ignore */ }
    }
  }
  emit();
}

export function dismissEventAiStatus(mapId: MapId, eventId: string): void {
  let changed = false;
  for (const [id, run] of [...runs]) {
    if (run.mapId !== mapId || run.eventId !== eventId) continue;
    if (run.state === "done" || run.state === "error") {
      clearTimer(id);
      runs.delete(id);
      changed = true;
    }
  }
  const placedKey = `event:${mapId}:${eventId}`;
  const placed = recentPlaced.get(placedKey);
  if (placed) {
    clearTimeout(placed.timer);
    recentPlaced.delete(placedKey);
    changed = true;
  }
  if (changed) emit();
}

function summarizeTitle(list: readonly EventAiRunEntry[], runningCount: number, queuedCount: number, state: EventAiRunState): string {
  const firstPrompt = list[0]?.prompt ? `«${list[0].prompt.slice(0, 40)}${list[0].prompt.length > 40 ? "…" : ""}»` : "";
  if (runningCount > 0 && queuedCount > 0) {
    const head = `AI ${runningCount + queuedCount}개 진행 중 (실행 ${runningCount} · 대기 ${queuedCount})`;
    return firstPrompt ? `${head} · ${firstPrompt}` : head;
  }
  if (runningCount > 0) {
    const head = `AI ${runningCount}개 실행 중`;
    return firstPrompt ? `${head} · ${firstPrompt}` : head;
  }
  if (queuedCount > 0) {
    const head = `AI ${queuedCount}개 대기 중`;
    return firstPrompt ? `${head} · ${firstPrompt}` : head;
  }
  if (state === "error") {
    const err = list.find((r) => r.state === "error")?.error ?? "요청을 처리하지 못했어요.";
    return `AI 오류 · ${err}`;
  }
  return firstPrompt ? `AI 반영 완료 · ${firstPrompt}` : "AI 반영 완료";
}

function cellJobAsRun(job: EventAiJob): EventAiRunEntry | null {
  if (job.state === "placed") return null;
  const state: EventAiRunState =
    job.state === "running" ? "running"
      : job.state === "queued" ? "queued"
        : job.state === "failed" ? "error"
          : "done";
  return {
    id: -job.id,
    mapId: job.mapId,
    cellJobId: job.id,
    x: job.x,
    y: job.y,
    kind: "create",
    prompt: job.prompt,
    state,
    stage: job.state === "ready" ? "배치 대기 중" : job.stage || (state === "running" ? "이벤트 만드는 중…" : "대기 중"),
    error: job.error,
    startedAt: job.createdAt,
    finishedAt: state === "done" || state === "error" ? Date.now() : null,
    cancel: () => eventAiQueue.discard(job.id),
    retry: () => eventAiQueue.retry(job.id),
    dismiss: () => eventAiQueue.discard(job.id),
  };
}

function buildBadge(
  key: string,
  mapId: MapId,
  x: number,
  y: number,
  list: readonly EventAiRunEntry[],
  extra?: { readonly eventId?: string; readonly cellJobId?: number },
): EventAiBadge {
  let runningCount = 0;
  let queuedCount = 0;
  let hasError = false;
  for (const item of list) {
    if (item.state === "running") runningCount += 1;
    else if (item.state === "queued") queuedCount += 1;
    else if (item.state === "error") hasError = true;
  }
  const activeCount = runningCount + queuedCount;
  const state: EventAiRunState =
    runningCount > 0 ? "running"
      : queuedCount > 0 ? "queued"
        : hasError ? "error"
          : "done";
  const text = activeCount > 0 ? String(activeCount) : state === "error" ? "!" : "✓";
  const tone = toneForKey(key);
  const toneCss = JOB_TONE_CSS[tone % JOB_TONE_CSS.length] ?? JOB_TONE_CSS[0]!;
  return {
    key,
    mapId,
    ...(extra?.eventId ? { eventId: extra.eventId } : {}),
    ...(extra?.cellJobId !== undefined ? { cellJobId: extra.cellJobId } : {}),
    x,
    y,
    runningCount,
    queuedCount,
    activeCount,
    state,
    text,
    title: summarizeTitle(list, runningCount, queuedCount, state),
    tone,
    toneCss,
    runs: list,
  };
}

/** 지정 맵의 모든 이벤트·빈 칸 생성 AI 배지를 반환한다. */
export function eventAiBadgesForMap(mapId: MapId | null | undefined, project: Project = store.getCurrent()): readonly EventAiBadge[] {
  if (!mapId) return [];
  ensureWatchers();
  const map = project.maps[mapId];
  if (!map) return [];
  const eventsById = new Map(map.events.map((ev) => [ev.id, ev]));
  const byEvent = new Map<string, EventAiRunEntry[]>();

  for (const run of runs.values()) {
    if (run.mapId !== mapId || !run.eventId) continue;
    if (!eventsById.has(run.eventId)) continue;
    const list = byEvent.get(run.eventId);
    if (list) list.push(run); else byEvent.set(run.eventId, [run]);
  }

  for (const placed of recentPlaced.values()) {
    if (placed.mapId !== mapId || !eventsById.has(placed.eventId)) continue;
    if (byEvent.has(placed.eventId)) continue;
    byEvent.set(placed.eventId, [{
      id: 0,
      mapId,
      eventId: placed.eventId,
      x: placed.x,
      y: placed.y,
      kind: "create",
      prompt: placed.prompt,
      state: "done",
      stage: "배치 완료",
      error: null,
      startedAt: placed.placedAt,
      finishedAt: placed.placedAt,
    }]);
  }

  const out: EventAiBadge[] = [];
  for (const [eventId, list] of byEvent) {
    const ev = eventsById.get(eventId);
    if (!ev) continue;
    out.push(buildBadge(`event:${mapId}:${eventId}`, mapId, ev.x, ev.y, list, { eventId }));
  }

  // 우클릭 「AI로 여기에 이벤트」 빈 칸 생성 작업도 같은 왼쪽 위 숫자 배지로 통일한다.
  for (const job of eventAiQueue.list()) {
    if (job.mapId !== mapId || job.state === "placed") continue;
    const run = cellJobAsRun(job);
    if (!run) continue;
    out.push(buildBadge(`cell:${mapId}:${job.x},${job.y}`, mapId, job.x, job.y, [run], { cellJobId: job.id }));
  }

  return out;
}

/** 특정 이벤트의 현재 AI 배지(열린 이벤트 편집기 헤더 왼쪽 위 표시용). */
export function eventAiBadgeForEvent(mapId: MapId, eventId: string, project: Project = store.getCurrent()): EventAiBadge | null {
  return eventAiBadgesForMap(mapId, project).find((badge) => badge.eventId === eventId) ?? null;
}

/** 특정 이벤트에서 실행 중 또는 대기 중인 AI 작업 개수. */
export function activeEventAiCount(mapId: MapId, eventId: string): number {
  let count = 0;
  for (const run of runs.values()) {
    if (run.mapId === mapId && run.eventId === eventId && (run.state === "running" || run.state === "queued")) {
      count += 1;
    }
  }
  return count;
}

/** 테스트 전용 초기화. */
export function resetEventAiStatusForTest(): void {
  for (const timer of cleanupTimers.values()) clearTimeout(timer);
  cleanupTimers.clear();
  for (const entry of recentPlaced.values()) clearTimeout(entry.timer);
  recentPlaced.clear();
  seenPlacedJobIds.clear();
  runs.clear();
  toneByKey.clear();
  eventTurnTail.clear();
  nextToneSeed = 1;
  nextRunId = 1;
  emit();
}
