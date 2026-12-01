// editor/panels/aiLeadOrchestrator.ts
// 프로젝트 상주 「리드」 오케스트레이터의 브라우저 측 워커 레지스트리·위임 카드·완료 자동 보고 제어기.
//
// 리드는 단일 맵·세션에 종속되지 않고, `delegate_worker` / `cancel_worker` 액션으로 독립 워커 스레드
// (`aiThread` + `aiMapRunQueue`)를 비동기 실행·취소한다. 워커가 끝나면(완료·검토 필요·실패·중단)
// 리드 대화 로그와 감사 기록에 결과를 자동 보고해, 후속 대화에서 리드가 전체 진행을 이어서 판단한다.

import {
  formatLeadWorkerSettlementSummary,
  type LeadActionEvent,
  type LeadWorkerRegion,
  type LeadWorkerStatus,
  type LeadWorkerSummary,
} from "@/ai/piAgent/leadOrchestrator";
import { mapRunQueue, type MapRunTicket } from "@/editor/aiMapRunQueue";
import { currentPresences, subscribeAiPresence, type Presence } from "@/editor/panels/aiPresence";
import { store } from "@/project/store";
import { el } from "@/util/dom";

export interface LeadOrchestratorCallbacks {
  readonly openWorkerThread: (threadId: string) => void;
  readonly abortWorkerThread: (threadId: string) => void;
  readonly locateMap: (mapId: string, region?: LeadWorkerRegion) => void;
  readonly onFollowLog?: (log: HTMLElement) => void;
}

export interface LeadWorkerSettlement {
  readonly status: "done" | "review" | "failed" | "cancelled";
  readonly summary?: string;
  readonly error?: string;
}

interface TrackedWorker {
  readonly workerId: string;
  readonly threadId: string;
  ticketId?: number;
  readonly title: string;
  readonly task: string;
  readonly mapId: string | null;
  readonly region?: LeadWorkerRegion;
  status: LeadWorkerStatus;
  action?: string;
  summary?: string;
  error?: string;
  readonly startedAt: number;
  endedAt?: number;
  cancelRequested: boolean;
  settledReported: boolean;
  card?: {
    readonly root: HTMLElement;
    readonly stateBadge: HTMLElement;
    readonly actionLine: HTMLElement;
    readonly cancelBtn: HTMLButtonElement;
  };
  reportCard?: {
    readonly root: HTMLElement;
    readonly stateBadge: HTMLElement;
    readonly detail: HTMLElement;
  };
}

const STATUS_LABEL: Readonly<Record<LeadWorkerStatus, string>> = {
  waiting: "대기 중",
  running: "실행 중",
  review: "검토 필요",
  done: "완료",
  failed: "실패",
  cancelled: "중단됨",
};

function mapNameOf(mapId: string | null): string | null {
  if (!mapId) return null;
  return store.getCurrent().maps[mapId]?.name?.trim() || mapId;
}

function ticketToStatus(ticket: MapRunTicket): LeadWorkerStatus {
  switch (ticket.status) {
    case "waiting": return "waiting";
    case "running": return "running";
    case "done": return "done";
    case "failed": return "failed";
    case "cancelled": return "cancelled";
  }
}

function presenceToStatus(presence: Presence): LeadWorkerStatus {
  switch (presence.state) {
    case "waiting": return "waiting";
    case "working": return "running";
    case "review": return "review";
    case "draft":
    case "applied": return "done";
    case "failed": return "failed";
  }
}

function isActiveStatus(status: LeadWorkerStatus): boolean {
  return status === "waiting" || status === "running";
}

function formatRegionTag(region: LeadWorkerRegion | undefined): string {
  return region ? ` (${region.x},${region.y} ${region.width}×${region.height})` : "";
}

export interface AiLeadOrchestrator {
  /** 현재 프로젝트의 모든 활성·최근 워커 스냅샷(리드 요청 컨텍스트 및 list_workers 입력). */
  snapshot(): LeadWorkerSummary[];
  /** 현재 대기·실행 중인 워커 수(리드 헤더 배지용). */
  activeCount(): number;
  /** 리드 위임으로 생성된 워커를 등록하고 리드 로그에 실시간 상태 카드를 붙인다. */
  registerDelegation(
    action: Extract<LeadActionEvent, { kind: "delegate" }>,
    threadId: string,
    leadLog: HTMLElement,
  ): void;
  /** 워커가 aiMapRunQueue 표를 받았을 때 연결한다. */
  attachTicket(workerId: string, ticketId: number): void;
  /** 워커 스레드 id 로 추적 중인 워커 id 를 찾는다. */
  workerIdForThread(threadId: string): string | null;
  /** 리드가 `cancel_worker` 를 부르거나 사용자가 카드에서 중단을 눌렀을 때. */
  cancelWorker(workerId: string): boolean;
  /** 워커가 사용자에게 되묻기 응답을 기다리는 중임을 표시한다(최종 정산 전이므로 settledReported 는 올리지 않는다). */
  markWorkerClarifying(threadId: string, question: string): void;
  /** 위임 워커가 종료(완료·검토·실패·중단)됐을 때 리드 로그에 자동 보고 카드를 붙이고 감사 요약 문장을 돌려준다. */
  reportWorkerSettled(
    threadId: string,
    outcome: LeadWorkerSettlement,
    leadLog: HTMLElement,
  ): { readonly workerId: string; readonly auditText: string } | null;
  /** 검토 대기("review") 워커가 사용자에 의해 적용/버리기 완료됐을 때 상태·카드를 갱신하고 감사 요약 문장을 돌려준다. */
  resolveReview(threadId: string, applied: boolean): { readonly workerId: string; readonly auditText: string } | null;
  /** 활성 워커 수·상태 변화를 구독한다. */
  subscribe(listener: () => void): () => void;
  /** 프로젝트 전환 시 추적 레지스트리를 비운다. */
  reset(): void;
  /** 패널 언마운트 시 구독 정리. */
  dispose(): void;
}

export function createAiLeadOrchestrator(
  callbacks: LeadOrchestratorCallbacks,
  clock: () => number = () => Date.now(),
): AiLeadOrchestrator {
  const workers = new Map<string, TrackedWorker>();
  const byThreadId = new Map<string, string>();
  const listeners = new Set<() => void>();
  let disposed = false;
  let lastActiveCount = 0;

  const computeActiveCount = (): number => {
    const seenTickets = new Set<number>();
    let count = 0;
    for (const entry of workers.values()) {
      if (entry.ticketId !== undefined) seenTickets.add(entry.ticketId);
      if (isActiveStatus(entry.status)) count += 1;
    }
    for (const ticket of mapRunQueue().tickets()) {
      if (seenTickets.has(ticket.id)) continue;
      if (ticket.status === "waiting" || ticket.status === "running") count += 1;
    }
    return count;
  };

  const notify = (): void => {
    lastActiveCount = computeActiveCount();
    for (const listener of [...listeners]) {
      try { listener(); } catch (error) { console.warn("[aiLeadOrchestrator] listener", error); }
    }
  };

  const syncCard = (entry: TrackedWorker): void => {
    if (!entry.card) return;
    const { root, stateBadge, actionLine, cancelBtn } = entry.card;
    if (root.dataset.state !== entry.status) root.dataset.state = entry.status;
    const badgeText = STATUS_LABEL[entry.status];
    if (stateBadge.textContent !== badgeText) stateBadge.textContent = badgeText;
    const detail = entry.status === "failed" && entry.error
      ? entry.error
      : entry.summary || entry.action || (entry.status === "waiting" ? "차례를 기다리는 중" : "");
    if (actionLine.textContent !== detail) actionLine.textContent = detail;
    actionLine.hidden = !detail;
    cancelBtn.hidden = !isActiveStatus(entry.status);
  };

  const syncFromLiveSignals = (): void => {
    if (disposed) return;
    const tickets = mapRunQueue().tickets();
    const presences = currentPresences();
    const ticketById = new Map<number, MapRunTicket>();
    for (const t of tickets) ticketById.set(t.id, t);
    const presenceByTicket = new Map<number, Presence>();
    for (const p of presences) {
      if (p.ticketId !== undefined) presenceByTicket.set(p.ticketId, p);
    }

    let changed = false;
    for (const entry of workers.values()) {
      if (entry.settledReported || entry.cancelRequested) continue;
      const ticket = entry.ticketId !== undefined
        ? ticketById.get(entry.ticketId)
        : tickets.find((t) => t.threadId === entry.threadId);
      if (ticket && entry.ticketId === undefined) {
        entry.ticketId = ticket.id;
      }
      const presence = entry.ticketId !== undefined ? presenceByTicket.get(entry.ticketId) : undefined;
      const nextStatus: LeadWorkerStatus = presence
        ? presenceToStatus(presence)
        : ticket
          ? ticketToStatus(ticket)
          : entry.status;
      const nextAction = presence?.action ?? (ticket?.status === "waiting"
        ? (ticket.ahead > 0 ? `앞 작업 ${ticket.ahead}건 대기 중` : "시작 대기 중")
        : entry.action);
      if (entry.status !== nextStatus || entry.action !== nextAction) {
        entry.status = nextStatus;
        entry.action = nextAction;
        if (!isActiveStatus(nextStatus) && entry.endedAt === undefined) entry.endedAt = clock();
        syncCard(entry);
        changed = true;
      }
    }
    if (changed || computeActiveCount() !== lastActiveCount) notify();
  };

  const offQueue = mapRunQueue().subscribe(syncFromLiveSignals);
  const offPresence = subscribeAiPresence(() => syncFromLiveSignals());

  const cancelWorker = (workerId: string): boolean => {
    const tracked = workers.get(workerId);
    if (tracked) {
      if (!isActiveStatus(tracked.status)) return false;
      tracked.cancelRequested = true;
      tracked.status = "cancelled";
      tracked.endedAt = clock();
      syncCard(tracked);
      if (tracked.ticketId !== undefined) mapRunQueue().cancel(tracked.ticketId);
      callbacks.abortWorkerThread(tracked.threadId);
      notify();
      return true;
    }
    const ticketMatch = /^ticket:(\d+)$/u.exec(workerId);
    if (ticketMatch) {
      const id = Number(ticketMatch[1]);
      const ticket = mapRunQueue().tickets().find((t) => t.id === id);
      if (!ticket || (ticket.status !== "waiting" && ticket.status !== "running")) return false;
      mapRunQueue().cancel(id);
      if (ticket.threadId) callbacks.abortWorkerThread(ticket.threadId);
      notify();
      return true;
    }
    return false;
  };

  const buildDelegationCard = (entry: TrackedWorker): NonNullable<TrackedWorker["card"]> => {
    const mapLabel = mapNameOf(entry.mapId) ?? "게임 전체";
    const stateBadge = el("span", {
      class: "ai-status-lead-badge",
      text: STATUS_LABEL[entry.status],
      dataset: { testid: "ai-lead-worker-state" },
    });
    const actionLine = el("p", {
      class: "ai-status-lead-detail",
      text: "작업 대기열에 등록됨",
    });
    const openBtn = el("button", {
      class: "ai-status-btn",
      text: "워커 열기",
      attrs: { type: "button" },
      dataset: { testid: "ai-lead-worker-open" },
      on: { click: () => callbacks.openWorkerThread(entry.threadId) },
    });
    const cancelBtn = el("button", {
      class: "ai-status-btn is-stop",
      text: "중단",
      attrs: { type: "button" },
      dataset: { testid: "ai-lead-worker-cancel" },
      on: { click: () => { cancelWorker(entry.workerId); } },
    }) as HTMLButtonElement;
    const actions: HTMLElement[] = [openBtn];
    if (entry.mapId) {
      const targetMapId = entry.mapId;
      actions.push(el("button", {
        class: "ai-status-btn",
        text: "맵 보기",
        attrs: { type: "button" },
        dataset: { testid: "ai-lead-worker-locate" },
        on: { click: () => callbacks.locateMap(targetMapId, entry.region) },
      }));
    }
    actions.push(cancelBtn);
    const root = el("div", {
      class: "ai-status-lead-card",
      dataset: {
        testid: "ai-lead-worker-card",
        workerId: entry.workerId,
        threadId: entry.threadId,
        state: entry.status,
      },
      children: [
        el("div", {
          class: "ai-status-lead-head",
          children: [
            el("strong", { class: "ai-status-lead-title", text: entry.title }),
            el("span", { class: "ai-status-lead-scope", text: `${mapLabel}${formatRegionTag(entry.region)}` }),
            stateBadge,
          ],
        }),
        actionLine,
        el("div", { class: "ai-status-lead-actions", children: actions }),
      ],
    });
    return { root, stateBadge, actionLine, cancelBtn };
  };

  const toSummary = (entry: TrackedWorker): LeadWorkerSummary => ({
    workerId: entry.workerId,
    threadId: entry.threadId,
    ...(entry.ticketId !== undefined ? { ticketId: entry.ticketId } : {}),
    title: entry.title,
    task: entry.task,
    mapId: entry.mapId,
    mapName: mapNameOf(entry.mapId),
    ...(entry.region ? { region: entry.region } : {}),
    status: entry.status,
    ...(entry.action ? { action: entry.action } : {}),
    ...(entry.summary ? { summary: entry.summary } : {}),
    ...(entry.error ? { error: entry.error } : {}),
    startedAt: entry.startedAt,
    ...(entry.endedAt !== undefined ? { endedAt: entry.endedAt } : {}),
  });

  return {
    snapshot(): LeadWorkerSummary[] {
      syncFromLiveSignals();
      const out: LeadWorkerSummary[] = [];
      const seenTicketIds = new Set<number>();
      for (const entry of workers.values()) {
        if (entry.ticketId !== undefined) seenTicketIds.add(entry.ticketId);
        out.push(toSummary(entry));
      }
      // 리드가 직접 만들지 않은 외부 워커(영역 드래그·사이드바 수동 실행 등)도 리드가 파악하도록 합친다.
      const presences = currentPresences();
      for (const ticket of mapRunQueue().tickets()) {
        if (seenTicketIds.has(ticket.id)) continue;
        if (ticket.status !== "waiting" && ticket.status !== "running") continue;
        const mapId = ticket.mapKey !== "__project__" ? ticket.mapKey : null;
        const presence = presences.find((p) => p.ticketId === ticket.id);
        out.push({
          workerId: `ticket:${ticket.id}`,
          ...(ticket.threadId ? { threadId: ticket.threadId } : {}),
          ticketId: ticket.id,
          title: ticket.label.slice(0, 48),
          task: ticket.label,
          mapId,
          mapName: mapNameOf(mapId),
          ...(ticket.region ? { region: ticket.region } : {}),
          status: presence ? presenceToStatus(presence) : ticketToStatus(ticket),
          ...(presence?.action ? { action: presence.action } : {}),
          ...(ticket.startedAt !== null ? { startedAt: ticket.startedAt } : {}),
        });
      }
      return out;
    },

    activeCount(): number {
      syncFromLiveSignals();
      return computeActiveCount();
    },

    registerDelegation(action, threadId, leadLog): void {
      if (disposed) return;
      const entry: TrackedWorker = {
        workerId: action.workerId,
        threadId,
        title: action.title,
        task: action.task,
        mapId: action.mapId,
        ...(action.region ? { region: action.region } : {}),
        status: "waiting",
        startedAt: clock(),
        cancelRequested: false,
        settledReported: false,
      };
      entry.card = buildDelegationCard(entry);
      workers.set(entry.workerId, entry);
      byThreadId.set(threadId, entry.workerId);
      leadLog.append(entry.card.root);
      callbacks.onFollowLog?.(leadLog);
      notify();
    },

    attachTicket(workerId, ticketId): void {
      const entry = workers.get(workerId);
      if (!entry) return;
      entry.ticketId = ticketId;
      if (!entry.settledReported && entry.status === "review") {
        entry.status = "waiting";
        entry.action = undefined;
        syncCard(entry);
      }
      syncFromLiveSignals();
    },

    markWorkerClarifying(threadId, question): void {
      if (disposed) return;
      const workerId = byThreadId.get(threadId);
      if (!workerId) return;
      const entry = workers.get(workerId);
      if (!entry || entry.settledReported || entry.cancelRequested) return;
      entry.status = "review";
      entry.action = `추가 확인 대기 중: ${question.replace(/\s+/gu, " ").trim().slice(0, 120)}`;
      syncCard(entry);
      notify();
    },

    workerIdForThread(threadId): string | null {
      return byThreadId.get(threadId) ?? null;
    },

    cancelWorker,

    reportWorkerSettled(threadId, outcome, leadLog): { readonly workerId: string; readonly auditText: string } | null {
      if (disposed) return null;
      const workerId = byThreadId.get(threadId);
      if (!workerId) return null;
      const entry = workers.get(workerId);
      if (!entry || entry.settledReported) return null;
      entry.settledReported = true;
      entry.status = outcome.status;
      entry.endedAt = clock();
      if (outcome.summary) entry.summary = outcome.summary;
      if (outcome.error) entry.error = outcome.error;
      syncCard(entry);

      const mapLabel = mapNameOf(entry.mapId) ?? "게임 전체";
      const auditText = formatLeadWorkerSettlementSummary({
        workerId: entry.workerId,
        title: entry.title,
        mapName: mapLabel,
        status: entry.status,
        summary: entry.summary,
        error: entry.error,
      });

      const reportActions: HTMLElement[] = [
        el("button", {
          class: "ai-status-btn",
          text: "워커 열기",
          attrs: { type: "button" },
          dataset: { testid: "ai-lead-report-open" },
          on: { click: () => callbacks.openWorkerThread(entry.threadId) },
        }),
      ];
      if (entry.mapId) {
        const targetMapId = entry.mapId;
        reportActions.push(el("button", {
          class: "ai-status-btn",
          text: "맵 보기",
          attrs: { type: "button" },
          dataset: { testid: "ai-lead-report-locate" },
          on: { click: () => callbacks.locateMap(targetMapId, entry.region) },
        }));
      }
      const reportBody = entry.status === "failed"
        ? (entry.error || "워커가 작업을 마치지 못했습니다.")
        : entry.status === "review"
          ? (entry.summary || "워커 초안이 검토를 기다리고 있습니다.")
          : entry.status === "cancelled"
            ? "워커 작업이 중단되었습니다."
            : (entry.summary || "워커 작업을 반영했습니다.");

      const reportBadge = el("span", { class: "ai-status-lead-badge", text: STATUS_LABEL[entry.status] });
      const reportDetail = el("p", { class: "ai-status-lead-detail", text: reportBody });
      const reportNode = el("div", {
        class: "ai-status-lead-card is-report",
        dataset: {
          testid: "ai-lead-worker-report",
          workerId: entry.workerId,
          threadId: entry.threadId,
          state: entry.status,
        },
        children: [
          el("div", {
            class: "ai-status-lead-head",
            children: [
              el("strong", { class: "ai-status-lead-title", text: `워커 보고 · ${entry.title}` }),
              el("span", { class: "ai-status-lead-scope", text: `${mapLabel}${formatRegionTag(entry.region)}` }),
              reportBadge,
            ],
          }),
          reportDetail,
          el("div", { class: "ai-status-lead-actions", children: reportActions }),
        ],
      });
      entry.reportCard = { root: reportNode, stateBadge: reportBadge, detail: reportDetail };
      leadLog.append(reportNode);
      callbacks.onFollowLog?.(leadLog);
      notify();
      return { workerId: entry.workerId, auditText };
    },

    resolveReview(threadId, applied): { readonly workerId: string; readonly auditText: string } | null {
      if (disposed) return null;
      const workerId = byThreadId.get(threadId);
      if (!workerId) return null;
      const entry = workers.get(workerId);
      if (!entry || entry.status !== "review") return null;
      entry.status = applied ? "done" : "cancelled";
      entry.summary = applied ? "검토 후 변경을 적용했습니다." : "검토 후 초안을 버렸습니다.";
      entry.endedAt = clock();
      syncCard(entry);
      if (entry.reportCard) {
        entry.reportCard.root.dataset.state = entry.status;
        entry.reportCard.stateBadge.textContent = STATUS_LABEL[entry.status];
        entry.reportCard.detail.textContent = entry.summary;
      }
      const mapLabel = mapNameOf(entry.mapId) ?? "게임 전체";
      const auditText = formatLeadWorkerSettlementSummary({
        workerId: entry.workerId,
        title: entry.title,
        mapName: mapLabel,
        status: entry.status,
        summary: entry.summary,
        error: entry.error,
      });
      notify();
      return { workerId: entry.workerId, auditText };
    },

    subscribe(listener): () => void {
      listeners.add(listener);
      return () => { listeners.delete(listener); };
    },

    reset(): void {
      workers.clear();
      byThreadId.clear();
      notify();
    },

    dispose(): void {
      if (disposed) return;
      disposed = true;
      offQueue();
      offPresence();
      listeners.clear();
      workers.clear();
      byThreadId.clear();
    },
  };
}
