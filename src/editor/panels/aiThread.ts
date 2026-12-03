// editor/panels/aiThread.ts
// 조수 창의 스레드(= 저장된 대화 하나)가 들고 다니는 상태 묶음.
//
// 왜 따로 두는가: 조수 창(aiChatPanel.ts)은 «지금 대화» 하나만 쥐고 있어서, 새 대화를 열거나 이전 대화를 열면
// 돌던 턴을 접어야 했다(retireConversationTurn). 이제 창은 스레드 여러 개를 함께 들고, 그중 하나를 **보여 줄** 뿐이다.
// 대화에 딸린 것(세션·기록·로그·작업 카드·진행 스트림·되묻기·이어 하기·사용량 …)은 전부 여기 산다.
// 창 전체의 겉모양(상태 글·중단 단추·패널 클래스·캔버스 진행)은 창이 갖고, 보이는 스레드일 때만 바꾼다.
// 스레드의 로그는 붙어 있지 않을 수도 있다 — 숨은 스레드의 실행은 자기 로그에 말풍선을 계속 쌓고, 다시 보면 그대로 보인다.
import type { AuditEntry } from "@/ai/assistantSession";
import type { ConversationChangedRegion, ConversationDatabaseTarget } from "@/ai/mapConversationStore";
import type { RunOutcome } from "@/ai/runOutcome";
import type { AiCanvasProgress } from "@/editor/aiCanvasProgress";
import type { MapRunRegion } from "@/editor/aiMapRunQueue";
import type { RegionWarning } from "@/editor/regionResultCard";
import { el } from "@/util/dom";
import type { ChatController } from "./aiChatPanelHelpers";
import { createConversationLogHost, type ConversationLogHost, type ConversationWorkSink, type ToolChipRenderer } from "./aiConversationLog";
import { conversationScroll, type ConversationScroll } from "./aiConversationScroll";
import type { CreationFeed } from "./aiCreationCards";
import type { AiRunStream } from "./aiRunStream";
import type { AiWorkCard } from "./aiWorkStrip";

/** 대화 누적 사용량 — 컴포저의 「N턴 · N토큰」. */
export interface AiThreadSpend {
  readonly turns: number;
  readonly tokens: number;
  readonly costUsd?: number;
  readonly billing?: "subscription" | "api" | "unknown";
}

/** 영역에 시킨 턴 — 결과 카드를 맵 위 영역 아래에도 띄운다. */
export interface AiThreadRegionTurn {
  readonly mapId: string;
  readonly region: { readonly x: number; readonly y: number; readonly width: number; readonly height: number };
  /** 사용자가 원래 드래그한 원본 선택 영역(재시도·같은 영역 매칭 시 반복 확장을 막기 위해 분리 보관). */
  readonly selectedRegion?: { readonly x: number; readonly y: number; readonly width: number; readonly height: number };
  readonly instruction: string;
}

/** 앞 턴이 도는 동안 같은 스레드에 들어온 전송 — 앞 턴이 끝나면 차례로 보낸다. */
export interface AiThreadPendingSend {
  readonly kind?: "legacy" | "pi";
  readonly text: string;
  readonly displayAs?: string;
  readonly closedDecisionNote?: string;
  readonly handoff?: {
    readonly display: string;
    readonly full: string;
    readonly team?: boolean;
    readonly images?: readonly string[];
  } | null;
  readonly selection?: {
    readonly mapId: string;
    readonly x: number;
    readonly y: number;
    readonly width: number;
    readonly height: number;
  } | null;
}

export interface AiThread {
  /** 대화 기록 id(`ai_conversations`) — 스레드 id 이기도 하다. 바뀌지 않는다. */
  readonly id: string;
  /**
   * 이 대화가 속한 프로젝트 저장 범위 키(conversationScopeKey). 저장 때 store 를 다시 읽지 않는다(프로젝트 전환 직후의 저장이 남의 키로 가지 않게).
   * 호출자가 null 로 만들 수 있다(그때는 창이 지금 프로젝트 키를 채워 쓴다).
   */
  scope: string | null;
  /** 대화의 집 맵(threadHome.ts) — 기록에서 정하거나 첫 사용자 말 때 정해지고 바뀌지 않는다. null 은 「게임 전체」. */
  homeMapId: string | null;
  /** 집 맵이 이미 정해졌는가. `startThreadFor(null)` 이나 기록에서 확정된 null 은 true 라 첫 사용자 말에서도 바뀌지 않는다. */
  homeDecided: boolean;
  /** 스레드 역할 — "lead" 는 프로젝트 상주 오케스트레이터(맵/세션 비종속), "worker" 는 개별 실행 스레드. */
  role: "lead" | "worker";
  /** 리드가 위임해 만든 워커 스레드일 때 부여된 워커 식별자. */
  leadWorkerId: string | null;
  /** 리드가 위임한 워커 역할(되묻기 응답·재시도에서도 reviewer 읽기 전용 제약을 유지한다). */
  leadWorkerRole?: "builder" | "reviewer";
  /** 이 워커를 위임한 소유 리드 스레드 id. */
  leadOwnerThreadId?: string;
  /** 사용자가 우클릭 「이름 바꾸기」로 직접 정한 제목(없으면 null). 자동 제목이 덮어쓰지 않는다. */
  customTitle: string | null;
  /** 맵별로 조수가 바꾼 확실한 영역(타일·이벤트 diff 또는 구조화된 도구 인자). 짐작값은 넣지 않는다. */
  changedRegions: Record<string, ConversationChangedRegion>;
  /** 조수가 바꾼 자료집 항목(「게임 전체」 스레드를 열 때 해당 줄을 보여 준다). */
  databaseTarget: ConversationDatabaseTarget | null;
  readonly controller: ChatController;
  /** 이 스레드 전용 로그. 보이는 스레드만 창에 붙는다. */
  readonly log: HTMLElement;
  readonly logHost: ConversationLogHost;
  /** 로그의 따라가기·「새 응답 보기」 단추. */
  readonly scroll: ConversationScroll;
  turnBusy: boolean;
  /**
   * 이 스레드의 컴포저 잠금을 연 턴의 번호. 0 이면 잠금이 없다.
   * 늦게 끝난 턴은 자기 번호일 때만 잠금을 푼다(aiComposerLock).
   */
  composerOwner: number;
  /** 앞 턴이 도는 동안 들어온 전송 — 턴이 끝나면 차례로 보낸다. */
  readonly pendingSends: AiThreadPendingSend[];
  /** 이 스레드가 대기열(aiMapRunQueue)에 올려 둔 활성 표 번호(돌거나 기다리는 중). */
  readonly ticketIds: Set<number>;
  /** 활성 표를 즉시 놓아 주는 콜백(프로젝트 전환 때 `cancel` 직후 슬롯을 풀어 표를 `cancelled` 로 마친다). */
  readonly ticketReleases: Map<number, () => void>;
  /** 도는 턴의 중단 컨트롤러(중단 단추가 이것을 누른다). */
  abort: AbortController | null;
  /** Pi 턴의 컨트롤러 — Pi 턴이 돌 때 `abort` 와 같다. */
  piRun: AbortController | null;
  /** 옛 세션 경로(executeTurn) 턴이 도는 중 — 그 턴은 창 겉모양과 한 몸이라 스레드를 바꾸면 접는다. */
  legacyTurn: boolean;
  abortNoticeShown: boolean;
  /** 이 스레드 턴이 띄운 캔버스 진행 카드. */
  canvasProgress: AiCanvasProgress | null;
  /** 컴포저 위 작업 스트림 카드 — 보이는 스레드의 것만 창에 붙는다. */
  liveStatus: AiRunStream | null;
  /** 만든 것 카드 — 작업 스트림 바로 위. */
  creationFeed: CreationFeed | null;
  creationFeedRelease: (() => void) | null;
  workCard: AiWorkCard | null;
  workCardTitle: string;
  pendingReviewPrompt: HTMLElement | null;
  /** Pi 경로의 종료 4축. */
  piRunOutcome: RunOutcome | null;
  spend: AiThreadSpend;
  /** 질문 카드로 사용자가 승인한 칩셋 계열. */
  approvedTilesetFamilies: string[];
  /** 의도 선언의 되묻기를 보이고 멈춘 턴 — 다음 전송이 그 답이다. */
  pendingClarify: { readonly text: string; readonly question: string } | null;
  /** «이어 하기» 단추가 보낸 요청 — 같은 글의 Pi 턴이 한 번 가져간다. */
  pendingResume: { readonly from: string; readonly task: string; readonly doneMapIds: readonly string[] } | null;
  /** 조수 답에 고를 거리가 있다 — 답을 기다리는 동안 접지 않는다. */
  pendingQuestion: boolean;
  /** 다음 세션에 넣을 이전 대화 요약(복원·되감기가 채우고 세션이 한 번 소비한다). */
  pendingPriorTranscript: string | null;
  startScreen: HTMLElement | null;
  recoveryNotice: HTMLElement | null;
  recoveryGeneration: number;
  regionTurn: AiThreadRegionTurn | null;
  regionWarnings: readonly RegionWarning[];
  /** 앞 턴이 대기열에서 잡은 맵 키("*" = 프로젝트 전체). */
  foregroundRunKey: string | undefined;
  /** 앞 턴이 대기열에서 잡은 드래그 영역. */
  foregroundRunRegion: MapRunRegion | undefined;
  /**
   * 도는 앞 턴이 아직 기록 배열에 넣지 않은 꼬리(사용자 말·«실행 중» 표지, #5188-4) — 이 스레드의 어떤 저장도 이것을 덧붙인다.
   * 앞 턴이 끝나면 뗀다.
   */
  readonly pendingTails: Set<(entries: readonly AuditEntry[]) => AuditEntry[]>;
  /** 이 스레드의 턴이 끝나기를 기다리는 쪽(다리의 waitUntilIdle). */
  readonly idleWaiters: Set<() => void>;
  /** 마지막 상태 글 — 다시 볼 때 창의 상태 글을 이것으로 맞춘다. */
  lastStatus: string;
}

export interface AiThreadInit {
  readonly id: string;
  readonly scope: string | null;
  readonly homeMapId: string | null;
  readonly homeDecided?: boolean;
  readonly role?: "lead" | "worker";
  readonly leadWorkerId?: string | null;
  readonly leadWorkerRole?: "builder" | "reviewer";
  readonly leadOwnerThreadId?: string;
  readonly customTitle?: string | null;
  readonly changedRegions?: Readonly<Record<string, ConversationChangedRegion>>;
  readonly databaseTarget?: ConversationDatabaseTarget | null;
  readonly entries?: readonly AuditEntry[];
}

export function isLeadThread(thread: Pick<AiThread, "role"> | null | undefined): boolean {
  return thread?.role === "lead";
}

/** 창이 스레드 로그에 꽂는 배선. 스레드마다 자기 작업 카드로 가야 하므로 받는 쪽은 스레드를 받아 만든다. */
export interface AiThreadHooks {
  readonly renderChip?: ToolChipRenderer;
  readonly workSink?: (thread: AiThread) => ConversationWorkSink;
  /** 시작 화면이 걷혔다 — 창이 빈 대화 겉모양을 다시 판정한다. */
  readonly onStartScreenRemoved?: () => void;
}

export function createAiThread(init: AiThreadInit, hooks: AiThreadHooks = {}): AiThread {
  const log = el("div", {
    class: "ai-chat-log",
    attrs: { tabindex: "0", role: "region", "aria-label": "조수 대화" },
    dataset: { testid: "ai-chat-log", editorNavigationOwner: "true", threadId: init.id },
  });
  const thread: Omit<AiThread, "logHost"> & { logHost: ConversationLogHost | null } = {
    id: init.id,
    scope: init.scope,
    homeMapId: init.homeMapId,
    homeDecided: init.homeDecided ?? init.homeMapId !== null,
    role: init.role ?? "worker",
    leadWorkerId: init.leadWorkerId ?? null,
    ...(init.leadWorkerRole ? { leadWorkerRole: init.leadWorkerRole } : {}),
    ...(init.leadOwnerThreadId ? { leadOwnerThreadId: init.leadOwnerThreadId } : {}),
    customTitle: init.customTitle?.trim() || null,
    changedRegions: init.changedRegions ? { ...init.changedRegions } : {},
    databaseTarget: init.databaseTarget ?? null,
    controller: { session: null, auditHistory: [...(init.entries ?? [])], statusTimeline: [] },
    log,
    logHost: null,
    scroll: conversationScroll(log),
    turnBusy: false,
    composerOwner: 0,
    pendingSends: [],
    ticketIds: new Set(),
    ticketReleases: new Map(),
    abort: null,
    piRun: null,
    legacyTurn: false,
    abortNoticeShown: false,
    canvasProgress: null,
    liveStatus: null,
    creationFeed: null,
    creationFeedRelease: null,
    workCard: null,
    workCardTitle: "",
    pendingReviewPrompt: null,
    piRunOutcome: null,
    spend: { turns: 0, tokens: 0 },
    approvedTilesetFamilies: [],
    pendingClarify: null,
    pendingResume: null,
    pendingQuestion: false,
    pendingPriorTranscript: null,
    startScreen: null,
    recoveryNotice: null,
    recoveryGeneration: 0,
    regionTurn: null,
    regionWarnings: [],
    foregroundRunKey: undefined,
    foregroundRunRegion: undefined,
    pendingTails: new Set(),
    idleWaiters: new Set(),
    lastStatus: "대기",
  };
  const done = thread as AiThread;
  thread.logHost = createConversationLogHost({
    log,
    removeStartScreen: () => {
      done.startScreen?.remove();
      done.startScreen = null;
      hooks.onStartScreenRemoved?.();
    },
    ...(hooks.renderChip ? { renderChip: hooks.renderChip } : {}),
    ...(hooks.workSink ? { workSink: hooks.workSink(done) } : {}),
  });
  return done;
}

/** 이 스레드에 남길 것이 아직 없다(기록·로그·턴·대기 전송·지정 제목 모두 비었다) — 보던 스레드를 떠날 때 버려도 된다. */
export function isBlankIdleThread(thread: AiThread): boolean {
  return !thread.turnBusy && thread.pendingSends.length === 0 && thread.pendingTails.size === 0
    && !thread.customTitle
    && thread.controller.auditHistory.length === 0 && (thread.controller.session?.getAuditEntries().length ?? 0) === 0
    && thread.log.childElementCount === 0;
}
