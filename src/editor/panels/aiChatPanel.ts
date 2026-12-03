import {
  COMPOSER_ABORT_GRACE_MS,
  armComposerAbortGrace,
  cancelComposerAbortGrace,
  claimThreadComposer,
  forceReleaseStaleThreadComposer,
  invalidateComposerClaim,
  isStaleThreadComposer,
  releaseThreadComposer,
} from "./aiComposerLock";
import { editorAiMapRuns } from "@/ai/piAgent/editorMapRunLocks";
import { interruptedPiRun } from "./aiPiRunInterrupted";
import { appliedByInterruptedRun, inFlightMarkerText, noteTeamProgress, readResumeMemory, resumeTaskText, type PiRunJournal, type TeamProgress } from "@/ai/piAgent/runResume";
import { applyAutoPick, collectProviderRoutes, currentProviderId } from "./aiAutoProvider";
import { decideResumeProvider } from "./aiResumeProvider";
import { providerLimitedUntil } from "@/ai/providerLimits";
import type { ActivityVisual } from "@/ai/activityVisual";
import { followConversationLog } from "./aiConversationScroll";
import type { AiCanvasProgress } from "@/editor/aiCanvasProgress";
import { defaultYieldToUi } from "@/ai/yieldToUi";
import { createAiLiveStatus } from "@/editor/panels/aiLiveStatus";
import { createAiRunStream } from "@/editor/panels/aiRunStream";
import { beginAiBackgroundActivity, endAiBackgroundActivity, isAiBackgroundActivityActive, onAiBackgroundActivityIdle } from "@/project/projectCommitLog";
import { selectEditorMap } from "@/editor/mapSelection";
import { clearMapDissolveVeil } from "@/editor/mapDissolveVeil";
import { withAssistantViewTransition } from "@/editor/assistantViewSwitch";
import { createAiReferenceView } from "@/editor/aiReferenceView";
import { clearPromptInspection } from "@/ai/authoring/promptInspection";
import { openAiAuthoringModal, closeAiAuthoringModal, type AiAuthoringTab } from "./aiAuthoring/modal";
import { formatThrownDiagnostic } from "@/ai/errorDiagnostic";
import { aiFailureTitle, describeAiFailure, mountAiFailureActions, mountAssistantErrorDetail } from "./assistantErrorDetail";
import { checkEventCommandScope } from "@/ai/eventCommandScope";
import { createProjectSuggestions } from "./aiProjectSuggestions";
import { createAiSuggestionPeek } from "./aiSuggestionPeek";
import { focusEditorRegion, navigateToEditorReference } from "@/editor/editorReferenceNavigation";
import { installDelayedTooltips } from "@/editor/delayedTooltipRollout";
import { readLatestRunCheckpoint } from "@/ai/runCheckpointStore";
import { reconcileRunCheckpoint, type RunRecovery } from "@/ai/runRecovery";
// editor/panels/aiChatPanel.ts
// LLM 어시스턴트 채팅 dock. 대화 히스토리 + 입력 + 스트리밍 표시 + 제안(changeset) 카드 + 설정 폼.
// - 이 파일은 패널 조립/배선(orchestration)을 소유한다. 순수 헬퍼·카드·설정·로그 렌더는 형제 모듈로 분리.
// - 제안 수락은 세션 draft를 store에 반영 → projectLint 게이트 → undo 체크포인트.
// - ChatGPT OAuth 토큰은 브라우저에 저장하지 않는다. API 키 폴백만 설정 localStorage를 쓴다.

import {
  getMapEditHistoryDepth,
  getMapEditHistoryMarker,
  getMapEditHistoryState,
  MAP_EDIT_HISTORY_EVENT,
  peekPreviousProject,
  revertToHistoryMarker,
  undoMapEdit,
  applyProjectWithHistory,
} from "@/editor/mapEditHistory";
import { createChangeSummaryCard, type ChangeItem, type ChangeItemKind, type ChangeUndoDeps } from "@/editor/panels/aiChangeSummaryCard";
import { createCreationFeed, type CreationFeed } from "@/editor/panels/aiCreationCards";
import { changeItemThumbnail } from "@/editor/panels/aiChangeThumbnails";
import { announceAiPlacement } from "@/editor/aiPlacementPop";
import { setSelectedRecordId } from "@/editor/panels/databaseRecordViewSession";
import { openEventEditorModal } from "@/editor/panels/eventEditor/modal";
import { prefersReducedMotion } from "@/util/reducedMotion";
import { closeDatabaseModalLazyIfOpen, openDatabaseModalLazy } from "@/editor/panels/databaseModalLazy";
import type { DatabaseTab } from "@/editor/panels/database";
import { showConfirm } from "@/editor/ui/modal";
import {
  clearAiApplyCompletion,
  completionUndoIsCurrent,
  publishAiApplyCompletion,
  subscribeAiApplyCompletion,
  type AiApplyCompletionContext,
} from "@/editor/aiApplyCompletion";
import type { ChangeSummary, MapId, Project, TilesetDef } from "@/project/types";
import type { DatabaseCollection } from "@/editor/databaseActions";
import { computeAssistantToolMode } from "@/editor/assistantToolMode";
import { editorState, editorStateChangedOnlyCanvasOverlay, editorStateChangedOnlyPaintPick } from "@/editor/editorState";
import { AI_SELECTION_CONTEXT_EVENT, aiSelectionContextDetail } from "@/editor/aiSelectionContext";
import { AI_REGION_HANDOFF_EVENT, aiRegionHandoffDetail, dismissSelectionActionChips, requestAiRegionHandoff } from "@/editor/aiRegionHandoff";
import { clearSelection } from "@/editor/mapClipboard";
import { AI_PREWARM_EVENT } from "@/editor/aiPrewarm";
import { closeRegionResultCard, regionFixInstruction, regionTurnTouched, regionWarningsFromEvent, revertRegionChanges, showRegionResultCard, showRegionResultCardOnRegionMap, type RegionWarning } from "@/editor/regionResultCard";
import { formatSelectionTerrain } from "@/editor/selectionTerrainSummary";
import {
  clearAgentGhostPreview,
  clearAgentGhostRunningTool,
} from "@/editor/agentGhostPreview";
import {
  clearAgentBlueprint,
} from "@/editor/agentBlueprint";
import { openHarnessModal } from "@/editor/panels/aiHarnessModal";
import { COMMAND_PALETTE_OPEN_EVENT, openCommandPalette } from "./commandPalette";
import { DRAFT_OVERVIEW_OPEN_EVENT } from "./draftOverviewEvents";
import { hasOpenModalLayer } from "@/editor/ui/modalStack";
import { filterToolCategories, openToolBrowserModal } from "@/editor/panels/toolBrowserModal";
import type { RegionTaskOptions, RegionTaskResult } from "@/editor/regionTask/runRegionTask";
import { getPendingRegionApply } from "@/editor/regionTask/pendingRegionApply";
import { formatMaterialLabelHint } from "@/ai/turnGuide";
import { createLlmIntentDeclarer, type IntentDeclarer } from "@/ai/intentDeclarationClient";
import type { SessionTurnScope } from "@/ai/assistantSession";
import { AUTONOMY_LEVELS, resolveAutonomy, type AutonomyLevel, type AutonomyResolution } from "@/ai/autonomyLevels";
import { configWithQuickModel } from "@/ai/quickModelSwitch";
import { AI_CONFIG_CHANGED_EVENT, isAutonomyLevel, loadAiConfig, reportTransportHealth, saveAiConfig, type AiConfig } from "@/ai/llmClient";
import { getOhMyPiProvider, parseOhMyPiProvider } from "@/ai/ohMyPiProviders";
import { quotaStatusLine } from "@/ai/providerQuota";
import { imagePlanBuildNote, type ImagePlanRead, type ImagePlanScene } from "@/ai/imagePlan";
import { hasLayout, requestImagePlanMockup } from "@/editor/imagePlanMockup";
import { builtMapOf, checkPlanFollow } from "@/editor/imagePlanFollowCheck";
import { isLocalCliProviderId, loadAssistantEngine, localCliOfProvider, saveAssistantEngine } from "@/ai/localCliEngine";
import { GOAL_MAX_TURNS, GOAL_TIMEOUT_MS } from "@/ai/piAgent/goalCommand";
import { store } from "@/project/store";
import { renderAiQuotaChip } from "./aiQuotaChip";
import { parsePiCommand, plainPiCommand, runPiCommand, type ParsedPiCommand, type PiChangeReceipt, type PiRunOptions } from "./aiPiAgentCommand";
import type { PiAgentEvent } from "@/ai/piAgent/protocol";
import { reportImageGenerationUnavailable } from "./imageGenerationGate";
import { showAiGateNotice } from "@/editor/ui/aiGateModal";
import { aiProjectRunKey } from "@/editor/aiMapRunOwnership";
import { createTeamPanel } from "./aiTeamPanel";
import { createAiTeamSidebar } from "./aiTeamSidebar";
import { createAiWorkspace } from "./aiWorkspace";
import { mountAiStatusBar } from "./aiStatusBar";
import { markDragOrigin, reportBackgroundBoard } from "./aiPresence";
import { createJobEntry } from "./aiJobEntry";
import { mountAiMapPresence } from "@/editor/aiMapPresence";
import { createTilesetChangeCard } from "./aiTilesetChangeCard";
import { createStoreCard, createStoreMusicCard, createStoreMusicNote } from "./aiStoreCard";
import { createObjectGenBatch } from "./aiObjectGenCard";
import { isObjectGenRequest } from "@/editor/workshop/objectRequest";
import type { StoreCardRequest, StoreMusicChoice } from "@/editor/tools/storeTools";
import type { TilesetChangeQuestion } from "@/editor/tools/tilesetChangeTools";
import { createAssistantWide } from "./aiAssistantWide";
import { createInlineWorkCard } from "./aiInlineWorkCard";
import { currentTeamActivity, setTeamStopHandler } from "@/ai/piAgent/teamActivity";
import { DEFAULT_PI_TEAM, resolvePiRunPlan, type PiRunPlan } from "@/ai/piAgent/executionRoute";
import { isAssistantV2Enabled } from "@/ai/v2/shared/switch";
import { formatV2RegionNote } from "@/ai/intentDeclaration";
import { resolveEffectiveRegionScope, type EffectiveRegionScope } from "@/ai/regionScopePolicy";
import { firstMvpRoute } from "@/ai/piAgent/firstMvpRoute";
import { priorRequestsNote } from "@/ai/v2/prompt/priorRequests";
import { classifyPlainPiTurn, clarifyFollowUpText, selectedEventFact } from "@/ai/piAgent/plainTurn";
import { applyMonsterIntentStart, needsMonsterKitStart } from "@/project/genrePresets";
import { resolveContextWindow } from "@/ai/contextCompaction";
import { modelForRole } from "@/ai/modelRoles";
import { remainingUserInteractionQuietMs, yieldToTask } from "@/util/yieldToTask";
import { warmHeavyWire } from "@/ai/piAgent/heavyWire";
import { createTurnTiming, type TurnTimingRecorder } from "@/ai/turnTiming";
import { combineDiffs } from "@/project/projectCommitLog";
import { el } from "@/util/dom";
import { MAP_RUN_CONCURRENCY, mapRunQueue, mapRunRegionsOverlap, type MapRunRegion, type MapRunTicket } from "@/editor/aiMapRunQueue";
import { blockingAssistantDecisions, openAssistantDecisions, readDecisionAnswer } from "./aiDecisionPrompt";
import { createFeatureChecklistView } from "./aiFeatureChecklist";
import { FEATURE_POLISH_DEFAULT, FEATURE_POLISH_TOOLS } from "@/ai/piAgent/featureReview";
import { isGenrePresetBriefRequest } from "@/ai/genrePresetBrief";
import { genId } from "@/util/id";
import { createPendingWorkTracker } from "@/util/pendingWork";
import { toast } from "@/util/toast";
import { modelDisplayName } from "@/ai/modelDisplayName";
import {
  AssistantSession,
  AGENT_RUN_MAX_TOTAL_STEPS,
  type ProposedCall,
} from "@/ai/assistantSession";
import { isWorkPlanComplete, type WorkPlan } from "@/ai/workPlan";
import { createAiStickyChecklist } from "./aiStickyChecklist";
import { renderToolImages } from "@/ai/toolImageRenderer";
import { getEditorMapViewport } from "@/editor/editorMapViewport";
import {
  conversationScopeKey,
  deleteConversationForScope,
  deriveTitle,
  hydrateConversationArchive,
  loadConversation,
  loadConversationForScope,
  loadLatestConversationForScope,
  loadLatestLeadConversationForScope,
  renameConversationForScope,
  saveConversation,
  type ConversationRecord,
} from "@/ai/conversationStore";
import {
  extractStructuredChangedRegions,
  isConversationMapIndex,
  storedChangedRegions,
  storedCustomTitle,
  storedDatabaseTarget,
  storedHomeMapId,
  storedThreadRole,
  type ConversationMapIndex,
} from "@/ai/mapConversationStore";
import {
  computePrimaryDatabaseTarget,
  computeThreadChangedRegions,
  extractDatabaseTargetFromEntries,
} from "./aiThreadChangeTargets";
import { noteAiChangeUndone } from "@/ai/preferenceSignals";
import type { AuditEntry } from "@/ai/assistantSession";
import type { ConversationTurnContext } from "@/ai/conversationTurnContext";
import { serializeAuditTranscript } from "@/ai/conversationReplay";
import { createProjectWikiCoordinator } from "@/editor/projectWikiCoordinator";
import { RunOperation } from "@/ai/runOperation";
import { EMPTY_SESSION_USAGE, formatTokenCount } from "@/ai/sessionUsage";
import { createAiContextMeter, type AiContextMeterHandle, type AiContextSnapshot } from "./aiContextMeter";
import { openAiInstructionsModal } from "./aiInstructionsModal";
import { aiActivityPersistenceState, extractCommitIdsFromAudit } from "@/ai/activityLog";
import { recordPiIntentFailure } from "@/ai/piAgent/activityLog";
import { listAiUiEvents, recordAiUiEvent } from "@/ai/uiEventLog";
import { AI_UI_ACTIONS } from "@/ai/uiEventTypes";
import { parseQuickReplies, QUICK_REPLY_MARKER } from "@/ai/interviewPrompt";
import { buildClusterEditKickoff, buildUnclassifiedAnalysisKickoff, type ClusterGroupSnapshot } from "@/ai/clusterAssistPrompt";
import { resolveSurfaceAiConfig } from "@/ai/assistantEndpoint";
import { AI_STUDIO_TOGGLE_EVENT, publishAiStudioChange } from "@/editor/aiStudioMode";
import { createAiActionMenuItems, type AiActionMenuActions } from "./aiActionMenu";
import { downloadAiUsageLogText } from "./aiUsageLogDownload";
import { createComposerElements, type ComposerElements, type ComposerMode, type ComposerPopover } from "./aiComposer";
import { createPlanningReuseControl, type PlanningReuseControl } from "./aiPlanningReuse";
import { activePlanningItems, describePlanningReuse } from "@/project/mapPlanningItems";
import { listMapPlanningItems } from "@/editor/mapPlanningActions";
import { currentPlanningMapId } from "@/editor/panels/aiPlanningList";
import { deckIcon } from "./aiDeckIcons";
import { createDeckMoveChrome } from "./aiDeckMoveChrome";
import { createDeckRail, deckStateOfTone, type DeckState } from "./aiDeckRail";
import { regionFromToolCall, renderMapChip } from "./aiMapChip";
import { toolIconKey } from "./aiToolLabels";
import { renderPreferenceMemorySettings } from "./aiPreferenceMemorySettings";
import { createCollapsedUndoButton, createDirectorRestoreButton, setRestoreButtonState } from "./aiDirectorChrome";
import { openAiSettingsModal, registerAiSettingsPanel } from "./aiSettingsModal";
import { buildMapPlacementContext, formatChestRewardHint } from "@/ai/mapPlacementContext";
import { getTool } from "@/editor/tools/toolRegistry";
import {
  formatComposerPlaceholder,
} from "./aiAgentBrief";
import {
  isAiAssistantBridgeConnected,
  openAiAssistantPanel,
  publishViewedAiThreadState,
  registerAiAssistantBridge,
  setAiBridgeLastStatus,
  unregisterAiAssistantBridge,
  withdrawAiRequirement,
  type AiBridgeAuditEntry,
  type AiBridgePendingProposal,
  type AiBridgeSendOptions,
  type AiBridgeTurnResult,
} from "@/editor/aiAssistantBridge";
import { aiThreadList } from "@/editor/aiThreadList";
import {
  ensureThreadSeenScope,
  forgetThreadSeen,
  markMapSeen,
  markThreadSeen,
  recordAiMapTouches,
  type AiMapTouch,
} from "@/editor/aiThreadSeen";
import { computeChangeSites } from "@/project/changeSites";
import { registerAiBootIntentTarget, type AiBootIntentRunOptions } from "@/editor/aiBootIntent";
import { createChatResizeChrome } from "./aiChatResizeChrome";
import {
  applyAiBackgroundOpacity,
  loadAiBackgroundOpacity,
  applyAiFontSize,
  applyAiRenderWeight,
  loadAiFontSize,
  loadAiRenderWeight,
  loadPanelCollapsed,
  saveAiFontSize,
  savePanelCollapsed,
  stepAiFontSize,
  type AiFontSize,
} from "./aiPanelLayout";
import { narrateAiActivity } from "@/editor/aiActivityNarration";
import { formatAiRunningStatus, formatToolActivityLine, renderWorkPlanChecklist, renderRunOutcome, type AutonomousRunBudget } from "./aiChatRenderers";
import { closeWorkPlanBook, openWorkPlanBook, updateWorkPlanBook } from "./aiWorkPlanModal";
import type { AiBubbleRole, ConversationLogHost } from "./aiConversationLog";
import { createAiThread, isBlankIdleThread, isLeadThread, type AiThread, type AiThreadHooks, type AiThreadInit } from "./aiThread";
import type { LeadActionEvent, LeadWorkerRegion, LeadWorkerSummary } from "@/ai/piAgent/leadOrchestrator";
import { createAiLeadOrchestrator } from "./aiLeadOrchestrator";
import { decidedThreadHomeMapId } from "@/ai/threadHome";
import { anchoredPopupPosition } from "./popupPosition";
import { createProposalHost, setAssistantMessageBadge } from "./aiProposalCard";
import { changeChipsWithAreas, type ChangePreviewInput } from "./aiChangePreview";
import type { AiWorkCard } from "./aiWorkStrip";
import { createStudioShell, type StudioShell } from "./aiStudioShell";
import { disposeAiJobList } from "./aiJobListView";
import { changedAreaLabels } from "@/project/changeAreas";
import { buildChangeLedger } from "@/project/changeLedger";
import { proposalHumanSummaryLine } from "./aiProposalSummary";
import { createAiTurnRunner } from "./aiTurnRunner";
import { openLocalDiagnosticsDialog } from "./localDiagnosticsDialog";
import type { AiRunSurface, ConversationPersistTarget as ConversationPersistTargetContract } from "./aiRunSurface";
import { getAiConnectionStatus } from "./aiConnectionStatus";
import { runWhenPointerReleased } from "@/editor/pointerStrokeGate";
import { AI_LOCK_DESCRIBEDBY, createAiLockScrim } from "./aiLockScrim";
import {
  backupProjectSnapshot,
  dropSession,
  isAiAssistDetail,
  isAiConfigReady,
  statusToneOf,
  STUDIO_MODE_KEY,
  type ChatController,
} from "./aiChatPanelHelpers";
import { sourceAttributeOf, sourceTextOf } from "@/i18n/domTranslator";

// 만든 것 카드의 「걷기 칩 만드는 중」 — 공방 작업 줄이 이 외형의 char-gen 작업을 아직 돌리는가. 줄 모듈은 처음 쓸 때 불러 둔다.
let workshopQueueModule: typeof import("@/editor/workshop/queue/workshopQueue") | undefined;
void import("@/editor/workshop/queue/workshopQueue").then((module) => { workshopQueueModule = module; }).catch(() => undefined);
/** 카드가 보이는 동안(턴이 끝난 뒤에도) 작업 줄·스토어 변화로 인물 카드를 고친다 — 칩이 5~12분 뒤 들어오거나 실패해도 표시가 맞게. */
function watchCharacterMaking(feed: CreationFeed): () => void {
  const refresh = () => feed.refreshCharacters(store.getCurrent());
  const offStore = store.subscribe(refresh);
  let offQueue: (() => void) | undefined;
  let released = false;
  void import("@/editor/workshop/queue/workshopQueue").then((module) => {
    workshopQueueModule = module;
    if (released) return;
    const queue = module.workshopQueue();
    offQueue = queue.subscribe(refresh);
    refresh();
    // IndexedDB 작업 줄을 아직 읽지 않았으면(새로고침 직후 등) 지금 로드해 상태·폴링을 복구한다.
    void queue.ensure().then(() => { if (!released) refresh(); }).catch(() => undefined);
  }).catch(() => undefined);
  return () => { released = true; offStore(); offQueue?.(); };
}
function appearanceChipState(appearanceId: string | undefined): { readonly state: "making" | "failed"; readonly error?: string } | null {
  if (!appearanceId || !workshopQueueModule) return null;
  const matching = workshopQueueModule.workshopQueue().snapshot().jobs
    .filter((view) => view.job.remote?.kind === "char-gen" && view.job.remote.appearanceId === appearanceId);
  if (!matching.length) return null;
  // 다시 시도(retry)된 이전 작업이 진행 중일 수 있으므로 생성 시각보다 활성 상태를 우선 본다.
  if (matching.some((view) => !["installed", "failed", "cancelled"].includes(view.state))) return { state: "making" };
  const latest = [...matching].sort((a, b) => b.job.createdAt - a.job.createdAt)[0];
  if (!latest || latest.state === "installed") return null;
  if (latest.state === "failed" || latest.state === "cancelled") {
    const error = latest.state === "cancelled" ? "걷기 칩 작업이 취소되었습니다." : latest.job.error ?? undefined;
    return { state: "failed", ...(error ? { error } : {}) };
  }
  return null;
}

// ── 테스트/외부 호환 re-export (기존 import 경로 유지) ──────────────
export {
  AI_FONT_SIZE_KEY,
  AI_FONT_SIZE_ORDER,
  AI_FONT_SIZE_PERCENT,
  AI_FONT_SIZE_SCALE,
  AUTO_COLLAPSE_AFTER_AI_MS,
  MAP_FIRST_MIGRATION_KEY,
  PANEL_SIZE_LIMITS,
  applyAiFontSize,
  clampPanelSize,
  clampPanelSizeToViewport,
  loadAiFontSize,
  loadPanelBarSize,
  loadPanelCollapsed,
  loadPanelSize,
  saveAiFontSize,
  savePanelBarSize,
  savePanelCollapsed,
  savePanelSize,
  stepAiFontSize,
  type AiFontSize,
  type PanelSize,
} from "./aiPanelLayout";
export {
  fallbackDiffParts,
  proposalDependencyIndexes,
  proposalHumanSummaryLine,
  proposalSummaryLines,
  proposalTechnicalDetailLines,
  proposalDecisionTitle,
  proposalDetailsToggleLabel,
  enforceProposalDependencies,
  eventIdsCreatedByCall,
  eventIdsReferencedByCall,
  mapIdCreatedByCall,
  mapIdsReferencedByCall,
  reassembleSelectedProposalProject,
} from "./aiProposalSummary";
export {
  applyVocabularyCardEdits,
  callsWithVocabularyEdits,
  failedToolRetrySummary,
  failedToolVisibleSummary,
  formatAiRunningStatus,
  formatToolActivityLine,
  hasVocabularyEdits,
  isDraftDestructiveTool,
  reasoningToggleText,
  renderToolActivityEntry,
  renderToolCallDetail,
  renderVocabularyCardList,
  renderWorkPlanChecklist,
  vocabularyCardsData,
  type ToolDetailSource,
  type VocabularyCardEdit,
} from "./aiChatRenderers";
export {
  EMPTY_PROPOSAL_NOTICE_DISMISS_MS,
  combineAuditJson,
  displayUserAuditText,
  hasDestructiveCall,
  isAiConfigReady,
  isMetadataOnlyProposal,
  isReadOnlyToolNoise,
  phaseStatusText,
  proposalHasMapTileChanges,
  proposalPreviewMapId,
  renderEmptyProposalNotice,
  shouldShowStatusInChat,
  type StatusTransition,
} from "./aiChatPanelHelpers";

/** 되묻기의 선택지 표식 줄(「[선택지] A | B」)은 이 창에 단추가 없어 날것으로 보였다 — 읽히는 한 줄로 바꾼다. */
function clarifyForChat(text: string): string {
  return text.split("\n").map((line) => line.startsWith(QUICK_REPLY_MARKER)
    ? `(골라 답해 주세요: ${line.slice(QUICK_REPLY_MARKER.length).split("|").map((option) => option.trim()).filter(Boolean).join(" · ")})`
    : line).join("\n");
}

/** 컴포저가 AI 에게 넘기는 현재 맵/선택 영역 컨텍스트. */
interface PanelMapContext {
  readonly mapId: string | null;
  readonly mapName: string | null;
  readonly selection: {
    readonly mapId: string;
    readonly x: number;
    readonly y: number;
    readonly width: number;
    readonly height: number;
  } | null;
}

/** 클러스터 킥오프 프롬프트에 넣을 그룹 스냅샷 — 없으면 null(프롬프트가 초안부터 시작한다). */
function clusterGroupSnapshot(project: Project, tilesetId: string, groupId: string): ClusterGroupSnapshot | null {
  const group = project.tilesets[tilesetId]?.tileGroups?.find((entry) => entry.id === groupId);
  if (!group) return null;
  return {
    id: group.id,
    name: group.name,
    role: group.role,
    defaultLayer: group.defaultLayer,
    tileIds: [...group.tileIds],
    description: group.description,
    placementRules: group.placementRules,
    patternGrammar: group.patternGrammar ? { kind: group.patternGrammar.kind } : null,
  };
}

// 말풍선 사후 장식은 aiBubbleDecorations.ts 가 소유한다(순수 DOM — 패널 클로저가 필요 없다).
// 기존 소비자(test/aiChatMentionThumbs.test.ts 등)를 위해 이름은 여기서도 계속 내보낸다.
export { decorateAssistantMentions, foldWorkLogs } from "./aiBubbleDecorations";

export const AI_ACTIVITY_MIN_DWELL_MS = 400;

export type AiActivityScheduler = (callback: () => void, delayMs: number) => () => void;

export interface AiChatPanelOptions {
  readonly clock?: () => number;
  readonly activityScheduler?: AiActivityScheduler;
  /** @deprecated 영역 파이프라인은 채팅에서 폐기됐다. 옛 테스트 호환용으로만 남긴다 — 읽지 않는다. */
  readonly regionTaskRunner?: (options: RegionTaskOptions) => Promise<RegionTaskResult>;
}

let cleanupAiAssistBridge: (() => void) | null = null;
let activeAiChatPanelCleanup: (() => void) | null = null;
let activePanelThreads: {
  readonly startThreadFor: (homeMapId: string | null) => AiThread;
  readonly openThread: (id: string) => Promise<void>;
  readonly openLead: () => AiThread;
  readonly renameThread: (id: string, title: string) => Promise<boolean>;
  readonly deleteThread: (id: string) => Promise<boolean>;
} | null = null;
// 패널이 띄운 비동기 저장·복원 작업. 대화 기록이 IndexedDB 로 가면서 «렌더 직후» 에는 아직 복원이
// 안 끝나 있다 — 테스트·헤드리스 하네스는 이걸로 정착을 기다린다.
const panelPendingWork = createPendingWorkTracker();

const CHANGE_ITEM_DATABASE_TAB: Readonly<Record<ChangeItemKind, DatabaseTab | undefined>> = {
  map: undefined, event: undefined, actor: "actors", item: "items", enemy: "enemies", skill: "skills", equipment: "equipment", state: "states", music: "system",
};

/** 「바뀐 것」·생성 카드의 열기 — 자료집 항목은 그 탭의 그 기록에서, 이벤트는 이벤트 편집기, 맵은 그 자리. */
function openChangeItem(item: ChangeItem, options: { readonly eventEditor: boolean }): void {
  const tab = CHANGE_ITEM_DATABASE_TAB[item.kind];
  if (tab) {
    if (tab !== "system") setSelectedRecordId(tab as DatabaseCollection, item.id, { reveal: true });
    openDatabaseModalLazy(tab);
    return;
  }
  if (!item.mapId) return;
  if (item.kind === "event" && options.eventEditor) { openEventEditorModal(item.mapId as MapId, item.id); return; }
  if (item.at) focusEditorRegion({ mapId: item.mapId, x: item.at.x, y: item.at.y, w: 1, h: 1 }, { highlight: true });
  else navigateToEditorReference({ kind: "map", mapId: item.mapId });
}

/** 패널의 비동기 저장·복원·프로젝트 전환 처리가 모두 끝날 때까지 기다린다. */
export function whenAiChatPanelSettled(): Promise<void> {
  return panelPendingWork.settled();
}

/** 마운트된 조수 창에서 `homeMapId`(null = 게임 전체)를 집으로 하는 새 스레드를 연다. */
export function startThreadFor(homeMapId: string | null): AiThread | null {
  return activePanelThreads?.startThreadFor(homeMapId) ?? null;
}

/** 마운트된 조수 창에서 지정한 스레드(대화 id)를 연다. */
export function openThread(id: string): Promise<void> {
  return activePanelThreads ? activePanelThreads.openThread(id) : Promise.resolve();
}

/** 마운트된 조수 창에서 프로젝트 상주 리드 오케스트레이터 대화로 돌아간다. */
export function openLead(): AiThread | null {
  return activePanelThreads?.openLead() ?? null;
}

/** 마운트된 조수 창에서 스레드 이름을 바꾼다(저장소 + 열린 대화 머리 갱신). */
export function renameThread(id: string, title: string): Promise<boolean> {
  return activePanelThreads ? activePanelThreads.renameThread(id, title) : Promise.resolve(false);
}

/** 마운트된 조수 창에서 스레드를 지운다(실행 정리 + 보이는 스레드면 새 대화 전환). */
export function deleteThread(id: string): Promise<boolean> {
  return activePanelThreads ? activePanelThreads.deleteThread(id) : Promise.resolve(false);
}

export function teardownAiChatPanel(): void {
  const cleanup = activeAiChatPanelCleanup;
  activeAiChatPanelCleanup = null;
  activePanelThreads = null;
  cleanup?.();
  cleanupAiAssistBridge?.();
  cleanupAiAssistBridge = null;
  unregisterAiAssistantBridge();
  registerAiBootIntentTarget(null);
  clearAiApplyCompletion();
}

function reportPiImageUnavailable(event: PiAgentEvent): void {
  const nested = event.type === "agent_event" ? event.event : event;
  if (nested.type !== "tool_end") return;
  if (nested.ok) return;
  reportImageGenerationUnavailable({ summary: nested.summary, result: nested.result, modelText: nested.modelText }, showAiGateNotice);
}

export function renderAiChatPanel(options: AiChatPanelOptions = {}): HTMLElement {
  teardownAiChatPanel();
  const now = options.clock ?? (() => Date.now());
  const scheduleActivity = options.activityScheduler ?? ((callback: () => void, delayMs: number): (() => void) => {
    if (typeof window !== "undefined" && typeof window.setTimeout === "function") {
      const timer = window.setTimeout(callback, delayMs);
      return () => window.clearTimeout(timer);
    }
    const timer = globalThis.setTimeout(callback, delayMs);
    return () => globalThis.clearTimeout(timer);
  });
  const initialProjectIdentity = store.getProjectIdentity();
  const initialProject = store.getCurrent();
  const currentProjectContextKey = conversationScopeKey(initialProjectIdentity, initialProject);
  aiThreadList().setScope(currentProjectContextKey);
  void panelPendingWork.track(ensureThreadSeenScope(currentProjectContextKey));
  const initialCurrentMapId = editorState.get().currentMapId;
  if (initialCurrentMapId && initialProject.maps[initialCurrentMapId]) {
    void markMapSeen(currentProjectContextKey, initialCurrentMapId, now());
  }
  // ── 스레드 ──
  // 창은 스레드(= 저장된 대화) 여러 개를 함께 들고, 그중 하나(viewed)를 보여 준다. 대화에 딸린 상태는 전부 스레드에 있다(aiThread.ts).
  // 스레드를 바꾸는 것은 보여 주기만 바꾼다 — 숨은 스레드의 턴은 계속 돌고 말풍선은 그 스레드 로그에 쌓인다.
  // 창 전체 겉모양(상태 글·중단 단추·패널 클래스·작업 스트림 자리)은 보이는 스레드일 때만 바꾼다.
  const threads = new Map<string, AiThread>();
  const threadHooks: AiThreadHooks = {
    // 행 앞 맵 칩 — 툴 인자/결과의 좌표를 현재 프로젝트에서 잘라 그린다(제안서 「show the work」).
    renderChip: (name, args, result) => {
      const region = regionFromToolCall(args, result);
      if (!region) return null;
      const project = store.getCurrent();
      const argMapId = typeof args?.mapId === "string" ? args.mapId : null;
      const mapId = argMapId && project.maps[argMapId] ? argMapId : (mapContext().mapId ?? project.startMapId);
      if (!mapId || !project.maps[mapId]) return null;
      return renderMapChip({ project, mapId, region, icon: toolIconKey(name) });
    },
    // Live tool rows go into the request's inline receipt — 그 스레드의 작업 카드다. Historical tool rows
    // remain available through the existing activity/conversation records.
    workSink: (thread) => ({
      appendToolEntry: (entry, meta) => {
        if (meta.live) ensureWorkCard(thread).appendStep(entry);
      },
      noteReadOnlyTool: (_name, live) => {
        if (live) ensureWorkCard(thread).noteReadOnly();
      },
      appendCard: (card) => {
        ensureWorkCard(thread).attachElement(card);
      },
    }),
    onStartScreenRemoved: () => syncGlassIdle(),
  };
  const newThread = (init: AiThreadInit): AiThread => {
    const thread = createAiThread(init, threadHooks);
    threads.set(thread.id, thread);
    return thread;
  };
  // 이 패널(대화 세션) 전체를 하나의 기록으로 저장할 id — 매 턴 끝에 누적 감사 로그를 저장한다.
  // '새 대화' 는 새 스레드를 만들고, 부팅 복원(패널 조립 끝의 restoreLatestForBoot)은 이어받은 대화의 스레드로 바꾼다.
  // 스레드의 scope 는 이 대화가 속한 프로젝트다. 저장 시점의 store 를 다시 읽으면, 프로젝트를 바꾼 직후 저장되는
  // 이전 대화가 **새 프로젝트 키로** 기록돼 다음 부팅에서 남의 프로젝트에 복원된다.
  // 프로젝트 상주 「리드」 오케스트레이터 스레드 — 단일 맵·세션에 종속되지 않고 프로젝트 전체를 조율한다.
  // 워커 스레드는 리드 위임·영역 드래그·사이드바 열기로 별도 생성/열람되며 언제든 「← 리드로 돌아가기」로 복귀한다.
  let leadThread: AiThread = newThread({ id: genId("conv"), scope: currentProjectContextKey, homeMapId: null, homeDecided: true, role: "lead" });
  let viewed: AiThread = leadThread;
  let openLeadThreadHook: () => AiThread = () => leadThread;
  let openWorkerThreadHook: (id: string) => void = () => {};
  let abortWorkerThreadHook: (id: string) => void = () => {};
  let handleLeadActionHook: (action: LeadActionEvent, ownerThread: AiThread, ownerIdentity: string) => void = () => {};
  let setRailRoleNameHook: (name: string) => void = () => {};
  let syncThreadChromeHook: () => void = () => {};
  let refreshInboxHook: () => void = () => {};
  const leadOrchestrator = createAiLeadOrchestrator({
    openWorkerThread: (threadId) => openWorkerThreadHook(threadId),
    abortWorkerThread: (threadId) => abortWorkerThreadHook(threadId),
    locateMap: (mapId, region) => {
      if (!store.getCurrent().maps[mapId]) return;
      closeDatabaseModalLazyIfOpen();
      clearMapDissolveVeil();
      if (region) {
        focusEditorRegion({ mapId, x: region.x, y: region.y, w: region.width, h: region.height }, { highlight: true });
      } else {
        selectEditorMap(mapId);
      }
    },
    onFollowLog: (log) => followConversationLog(log),
  }, now);
  const offLeadOrchestrator = leadOrchestrator.subscribe(() => {
    if (disposed) return;
    if (isLeadThread(viewed)) syncThreadChromeHook();
    refreshInboxHook();
  });
  const backToLeadText = el("span", { class: "ai-status-back-to-lead-text", text: "워커 스레드 열람 중" });
  const backToLeadButton = el("button", {
    class: "ai-status-back-to-lead-btn",
    text: "← 리드로 돌아가기",
    attrs: { type: "button" },
    dataset: { testid: "ai-back-to-lead" },
    on: { click: () => { openLeadThreadHook(); } },
  });
  const backToLeadBar = el("div", {
    class: "ai-status-back-to-lead",
    attrs: { hidden: "" },
    dataset: { testid: "ai-back-to-lead-bar" },
    children: [backToLeadText, backToLeadButton],
  });
  /** 공용 팀 활동 버스(teamActivity)를 쓰는 앞 실행 스레드 하나 — 나머지 동시·대기 스레드는 background 보드로 간다. */
  let teamBusOwner: AiThread | null = null;
  const scopeOf = (thread: AiThread): string =>
    thread.scope ?? conversationScopeKey(store.getProjectIdentity(), store.getCurrent());
  /** 스레드가 대기열(aiMapRunQueue)에 올려 둔 표를 취소한다. 전환·해제(`immediateRelease`)에서는 슬롯도 바로 놓아 표를 `cancelled` 로 마친다. */
  const cancelThreadTickets = (thread: AiThread, immediateRelease = false): void => {
    const queue = mapRunQueue();
    const ids = [...thread.ticketIds];
    const releases = [...thread.ticketReleases.values()];
    // 바로 놓지 않는 중단은 콜백을 남겨 둔다. 요청이 스스로 끝나면 그 콜백이 슬롯을 놓고,
    // 끝나지 않으면 잠금 해제(openStaleComposer)가 immediateRelease 로 놓는다.
    if (immediateRelease) {
      thread.ticketIds.clear();
      thread.ticketReleases.clear();
    }
    for (const id of ids) queue.cancel(id);
    if (immediateRelease) {
      for (const release of releases) release();
    }
  };
  /** 캔버스 진행 배너는 좌상단 동그라미 도크·왼쪽 맵 트리와 중복되어 띄우지 않는다 — 스레드 턴은 무해한 핸들만 유지한다. */
  const startThreadCanvasProgress = (thread: AiThread, _instruction: string): AiCanvasProgress => {
    thread.canvasProgress?.finish();
    const noop: AiCanvasProgress = {
      status() {},
      event() {},
      async paint() { await defaultYieldToUi(); },
      finish() {},
    };
    thread.canvasProgress = noop;
    return noop;
  };
  const syncViewedCanvasProgress = (): void => {};
  /** 옛 세션 경로(executeTurn) 턴을 낸 스레드 — 그 턴의 늦은 정산도 그 스레드에 붙는다. 없으면 보이는 스레드. */
  let legacyOwner: AiThread | null = null;
  const legacyThread = (): AiThread => legacyOwner ?? viewed;
  /** 옛 세션 경로·제안 카드가 쥐는 컨트롤러 — 그 턴의 스레드(없으면 보이는 스레드)의 것을 그때그때 가리킨다. */
  const legacyController: ChatController = {
    get session() { return legacyThread().controller.session; },
    set session(value) { legacyThread().controller.session = value; },
    get auditHistory() { return legacyThread().controller.auditHistory; },
    set auditHistory(value) { legacyThread().controller.auditHistory = value; },
    get statusTimeline() { return legacyThread().controller.statusTimeline; },
    set statusTimeline(value) { legacyThread().controller.statusTimeline = value; },
  };
  const threadEntries = (thread: AiThread): AuditEntry[] =>
    [...thread.controller.auditHistory, ...(thread.controller.session?.getAuditEntries() ?? [])];
  /** 저장할 항목 — 같은 스레드에서 아직 도는 앞 턴의 꼬리(사용자 말·«실행 중» 표지)를 지킨다(#5188-4). */
  const threadEntriesWithPending = (thread: AiThread, base: readonly AuditEntry[] = threadEntries(thread)): AuditEntry[] => {
    let all = [...base];
    for (const compose of thread.pendingTails) all = compose(all);
    return all;
  };
  let composerSurface: object | null = null;
  const setThreadBusy = (thread: AiThread, value: boolean): void => {
    if (thread.turnBusy === value) return;
    thread.turnBusy = value;
    if (!value) {
      // 이 스레드의 레거시 청구만 무효로 한다. 다른 스레드가 쉬면 보고 있는 턴의 자물쇠는 그대로 둔다.
      if (composerSurface && thread === legacyThread()) invalidateComposerClaim(composerSurface);
      cancelComposerAbortGrace(thread);
      const waiters = [...thread.idleWaiters];
      thread.idleWaiters.clear();
      for (const resolve of waiters) resolve();
    }
  };
  /** 멈춤이 이미 죽었거나 컨트롤러가 없는데 busy 만 남은 스레드의 입력창을 연다. */
  const openStaleComposer = (thread: AiThread, reason: string): boolean => {
    const stopped = thread.abort?.signal;
    if (stopped) editorAiMapRuns.releaseSignal(stopped);
    cancelThreadTickets(thread, true);
    if (teamBusOwner === thread) teamBusOwner = null;
    thread.foregroundRunKey = undefined;
    thread.foregroundRunRegion = undefined;
    if (!forceReleaseStaleThreadComposer(thread, (value) => setThreadBusy(thread, value)) && thread.turnBusy) return false;
    setStatusFor(thread, reason);
    thread.logHost.appendBubble("system", reason);
    refreshAbortButton();
    refreshSendEnabled();
    syncGlassIdle();
    if (!disposed && threads.get(thread.id) === thread && thread.pendingSends.length > 0) drainPendingSends(thread);
    return true;
  };
  const outcomeSlot = el("div");
  /** Pi 경로(2026-09-10 이후 기본)가 종료 4축을 남긴다. 세션 경로는 getRunOutcome 이 계속 소유한다 — 마지막 게시가 이긴다. */
  const refreshRunOutcome = (): void => {
    const outcome = viewed.piRunOutcome ?? viewed.controller.session?.getRunOutcome() ?? null;
    outcomeSlot.replaceChildren(...(outcome ? [renderRunOutcome(outcome)] : []));
  };
  let refreshAcceptanceMenus: () => void = () => {};
  const stickyChecklist = createAiStickyChecklist({
    onWithdraw: withdrawAiRequirement,
    onReviewApproach: checkId => {
      const session = viewed.controller.session;
      if (disposed || viewed.turnBusy || !session) return null;
      session.refreshAcceptance(store.getCurrent());
      return session.previewApproachCorrection(checkId);
    },
    onConfirmApproach: preview => {
      const session = viewed.controller.session;
      if (disposed || viewed.turnBusy || !session) return false;
      session.refreshAcceptance(store.getCurrent());
      const accepted = session.confirmApproachCorrection(preview);
      stickyChecklist.update(session.getAcceptanceSnapshot());
      refreshRunOutcome();
      return accepted;
    },
    onChange: () => refreshAcceptanceMenus(),
    onHide: () => {
      const opener = moreMenuToggle.isConnected && !moreMenuToggle.closest("[hidden]")
        && moreMenuToggle.getClientRects().length > 0 ? moreMenuToggle : input;
      if (opener.isConnected) opener.focus();
    },
  });
  let disposed = false;
  // 조수 첫 전송이 타일셋·자산 전체를 직렬화·해시하느라 메인 스레드를 수 초 멈추지 않게, 미리 만든다.
  // 단, 사용자가 채팅을 타이핑하는 동안 워밍업이 돌면 키 입력이 수 초간 얼어붙는다(2026-11-30 실측:
  // primeSharedEntryDigests 4.0s + 동기 warmRoundtripCheck 3.5s → 단일 LongTask 4,270ms).
  // 그래서 (1) 마지막 입력 뒤 WARMUP_TYPING_QUIET_MS 이상 조용할 때만 시작하고,
  // (2) 진행 중 다시 타이핑하면 다음 12ms 슬라이스에서 즉시 일시정지하며,
  // (3) send() 시점에는 대기자를 즉시 깨워 heavyWire 큐가 기다리지 않게 한다.
  // 분할 불가능한 동기 warmRoundtripCheck 는 입력 유휴 워밍업에서 돌리지 않는다(첫 적용 시점이 수행).
  const WARMUP_TYPING_QUIET_MS = 2_500;
  let heavyWireWarmupScheduled = false;
  let heavyWireWarmupRunning = false;
  let heavyWireWarmupPending = false;
  let heavyWireWarmupArmed = false;
  let lastTypingActivityAt = 0;
  let warmupUrgentForSend = false;
  let activePiDispatches = 0;
  let warmupQuietTimer: ReturnType<typeof setTimeout> | null = null;
  let warmupIdleHandle: number | null = null;
  const warmupResumeWaiters = new Set<() => void>();
  const nowPerf = (): number => (typeof performance !== "undefined" ? performance.now() : Date.now());
  const remainingWarmupQuietMs = (): number => {
    const typingRemaining = lastTypingActivityAt === 0
      ? 0
      : Math.max(0, WARMUP_TYPING_QUIET_MS - (nowPerf() - lastTypingActivityAt));
    return Math.max(typingRemaining, remainingUserInteractionQuietMs(WARMUP_TYPING_QUIET_MS));
  };
  const isTypingQuiet = (): boolean =>
    warmupUrgentForSend || activePiDispatches > 0 || remainingWarmupQuietMs() === 0;
  const flushWarmupWaiters = (): void => {
    for (const resolve of [...warmupResumeWaiters]) resolve();
    warmupResumeWaiters.clear();
  };
  const clearWarmupTimers = (): void => {
    if (warmupQuietTimer !== null) {
      clearTimeout(warmupQuietTimer);
      warmupQuietTimer = null;
    }
    if (warmupIdleHandle !== null) {
      const cancelIdle = (globalThis as { cancelIdleCallback?: (id: number) => void }).cancelIdleCallback;
      if (typeof cancelIdle === "function") cancelIdle(warmupIdleHandle);
      warmupIdleHandle = null;
    }
  };
  const waitForTypingQuiet = (): Promise<void> => {
    if (disposed || isTypingQuiet()) return Promise.resolve();
    const remaining = Math.max(50, Math.ceil(remainingWarmupQuietMs()));
    return new Promise((resolve) => {
      let timer: ReturnType<typeof setTimeout> | null = null;
      const done = (): void => {
        if (timer !== null) { clearTimeout(timer); timer = null; }
        warmupResumeWaiters.delete(done);
        resolve();
      };
      warmupResumeWaiters.add(done);
      timer = setTimeout(done, remaining);
    });
  };
  const waitForIdleBoundary = (): Promise<void> => {
    if (disposed || warmupUrgentForSend || activePiDispatches > 0) return yieldToTask();
    const idle = (globalThis as { requestIdleCallback?: (cb: () => void, options?: { timeout: number }) => number }).requestIdleCallback;
    const cancelIdle = (globalThis as { cancelIdleCallback?: (id: number) => void }).cancelIdleCallback;
    if (typeof idle !== "function") return yieldToTask();
    return new Promise((resolve) => {
      let handle: number | null = null;
      const done = (): void => {
        if (handle !== null) {
          if (typeof cancelIdle === "function") cancelIdle(handle);
          handle = null;
        }
        warmupResumeWaiters.delete(done);
        resolve();
      };
      warmupResumeWaiters.add(done);
      handle = idle(() => {
        handle = null;
        warmupResumeWaiters.delete(done);
        resolve();
      }, { timeout: 1_000 });
    });
  };
  const yieldForWarmup = async (): Promise<void> => {
    if (warmupUrgentForSend || activePiDispatches > 0) {
      await yieldToTask();
      return;
    }
    await waitForIdleBoundary();
    while (!disposed && !isTypingQuiet()) {
      await waitForTypingQuiet();
    }
  };
  const scheduleWhenQuietIdle = (run: () => void): void => {
    clearWarmupTimers();
    const delay = isTypingQuiet()
      ? 0
      : Math.max(50, Math.ceil(remainingWarmupQuietMs()));
    const enqueueIdle = (): void => {
      warmupQuietTimer = null;
      if (disposed) return;
      if (!isTypingQuiet()) {
        scheduleWhenQuietIdle(run);
        return;
      }
      const idle = (globalThis as { requestIdleCallback?: (cb: () => void, options?: { timeout: number }) => number }).requestIdleCallback;
      if (typeof idle === "function") {
        warmupIdleHandle = idle(() => {
          warmupIdleHandle = null;
          if (disposed) return;
          if (!isTypingQuiet()) {
            scheduleWhenQuietIdle(run);
            return;
          }
          run();
        }, { timeout: 5_000 });
      } else {
        warmupQuietTimer = setTimeout(() => {
          warmupQuietTimer = null;
          if (disposed) return;
          if (!isTypingQuiet()) {
            scheduleWhenQuietIdle(run);
            return;
          }
          run();
        }, 500);
      }
    };
    if (delay > 0) warmupQuietTimer = setTimeout(enqueueIdle, delay);
    else enqueueIdle();
  };
  const scheduleHeavyWireWarmup = (): void => {
    if (!heavyWireWarmupArmed || disposed) return;
    if (heavyWireWarmupRunning) {
      heavyWireWarmupPending = true;
      return;
    }
    if (heavyWireWarmupScheduled) return;
    heavyWireWarmupScheduled = true;
    scheduleWhenQuietIdle(() => {
      heavyWireWarmupScheduled = false;
      if (disposed) return;
      if (isAiBackgroundActivityActive()) {
        onAiBackgroundActivityIdle(() => scheduleHeavyWireWarmup());
        return;
      }
      warmupUrgentForSend = false;
      heavyWireWarmupRunning = true;
      warmHeavyWire(
        () => store.getCurrent(),
        (stepRun) => {
          if (disposed) return;
          const runStep = (): void => {
            if (disposed) return;
            if (!warmupUrgentForSend && isAiBackgroundActivityActive()) {
              onAiBackgroundActivityIdle(() => scheduleWhenQuietIdle(runStep));
              return;
            }
            stepRun();
          };
          scheduleWhenQuietIdle(runStep);
        },
        {
          yieldNow: yieldForWarmup,
          onDone: () => {
            heavyWireWarmupRunning = false;
            warmupUrgentForSend = false;
            if (!disposed && heavyWireWarmupPending) {
              heavyWireWarmupPending = false;
              scheduleHeavyWireWarmup();
            }
          },
        },
      );
    });
  };
  const noteUserTypingActivity = (): void => {
    lastTypingActivityAt = nowPerf();
    if (heavyWireWarmupScheduled && !heavyWireWarmupRunning) {
      heavyWireWarmupScheduled = false;
      clearWarmupTimers();
      scheduleHeavyWireWarmup();
    }
  };
  const wakeWarmupForSend = (): void => {
    if (heavyWireWarmupRunning) warmupUrgentForSend = true;
    flushWarmupWaiters();
  };
  const withActivePiForeground = async <T>(run: () => Promise<T>): Promise<T> => {
    activePiDispatches += 1;
    wakeWarmupForSend();
    try {
      return await run();
    } finally {
      activePiDispatches = Math.max(0, activePiDispatches - 1);
    }
  };
  let dialogueMeasurerWarmed = false;
  let dialogueMeasurerTimer: ReturnType<typeof setTimeout> | null = null;
  const warmDialogueMeasurerOnce = (): void => {
    if (disposed || dialogueMeasurerWarmed) return;
    dialogueMeasurerWarmed = true;
    const run = (): void => {
      dialogueMeasurerTimer = null;
      if (disposed) return;
      void import("@/editor/panels/dialogueViewShared")
        .then(({ warmDialogueMeasurerForTools }) => {
          if (!disposed) warmDialogueMeasurerForTools(store.getCurrent());
        })
        .catch(() => undefined);
    };
    // Defer dialogue DOM measurement & store.update out of the send critical path.
    dialogueMeasurerTimer = setTimeout(() => {
      dialogueMeasurerTimer = null;
      if (disposed) return;
      const ric = (globalThis as { requestIdleCallback?: (cb: () => void, opts?: { timeout: number }) => void }).requestIdleCallback;
      if (typeof ric === "function") ric(run, { timeout: 2000 });
      else run();
    }, 2500);
  };
  // 프로젝트 전환 리셋은 저장 범위 키가 아니라 런타임 identity id로 판정한다. 같은 모양의 새
  // 로컬 프로젝트는 scope가 같아도 새 identity를 발급받으므로 반드시 대화를 갈아야 한다.
  let projectIdentityId = initialProjectIdentity.id;
  // 조수가 적용하는 동안의 정체성 교체는 전환이 아니다. reset_project 는 바로 이 턴에서 새
  // identity 를 발급받으므로, 이 표식이 없으면 전환 리셋이 방금 붙은 「적용됨」 카드와
  // 그 턴의 대화를 통째로 지운다(스토어 구독은 applyProposal 안에서 동기로 터진다).
  let applyingProposal = false;
  type ConversationPersistTarget = ConversationPersistTargetContract & { readonly thread?: AiThread };
  // 현재까지의 전체 대화(폐기된 세션 + 현재 세션)를 대화 기록 저장소에 저장한다.
  // 캡처한 id/scope를 지정할 때는 같은 시점의 entries도 반드시 함께 넘겨 대화 간 오염을 막는다.
  // 저장 공간 고갈 안내는 패널 수명 동안 한 번 — 매 툴콜마다 저장하므로 그대로 두면 토스트가 쏟아진다.
  let storageFailureToasted = false;
  // 대상을 안 주면 보이는 스레드(옛 세션 경로 턴이 돌면 그 턴의 스레드)를 저장한다 — 그 스레드에서 도는 앞 턴의 꼬리(사용자 말·«실행 중» 표지)도 함께.
  const persistConversation = (target?: ConversationPersistTarget): void => {
    const savedFrom = target?.thread ?? legacyThread();
    const owner = savedFrom.controller.session;
    const operation = owner?.getRunOperation();
    const id = target?.id ?? savedFrom.id;
    const scope = target?.scope ?? scopeOf(savedFrom);
    const entries = target ? [...target.entries] : threadEntriesWithPending(savedFrom);
    if (entries.length === 0) return;
    const persistAt = now();
    if (!collapsed && savedFrom === viewed && viewed.id === id) {
      void markThreadSeen(scope, id, persistAt);
    }
    const hasThreadMeta =
      savedFrom.id === id && (
        savedFrom.homeDecided
        || savedFrom.role === "lead"
        || Boolean(savedFrom.customTitle)
        || Object.keys(savedFrom.changedRegions).length > 0
        || Boolean(savedFrom.databaseTarget)
      );
    const seedMapIndex: ConversationMapIndex | undefined = hasThreadMeta
      ? {
        viewedMapIds: [],
        targetMapIds: [],
        mapAttribution: "unknown",
        ...(savedFrom.homeDecided ? { homeMapId: savedFrom.homeMapId } : {}),
        ...(savedFrom.role === "lead" ? { role: "lead" as const } : {}),
        ...(savedFrom.customTitle ? { customTitle: savedFrom.customTitle } : {}),
        ...(Object.keys(savedFrom.changedRegions).length > 0 ? { changedRegions: { ...savedFrom.changedRegions } } : {}),
        ...(savedFrom.databaseTarget ? { databaseTarget: savedFrom.databaseTarget } : {}),
      }
      : undefined;
    // saveConversation 은 던지지 않는다(실측 2026-09-03: localStorage quota 예외가 툴콜 스트리밍 도중
    // 여기서 터져 「오류: Failed to execute 'setItem' …」 말풍선과 함께 턴이 끊겼다). 최신 1건도 못
    // 남긴 완전 실패만 사용자에게 알린다 — 조용히 메모리에만 남으면 새로 고친 뒤 대화가 사라진 이유를 모른다.
    void panelPendingWork.track(
      saveConversation({
        id,
        title: (savedFrom.id === id ? savedFrom.customTitle : null) ?? deriveTitle(entries),
        model: loadAiConfig().model,
        savedAt: persistAt,
        entries: [...entries],
        projectContextKey: scope,
        ...(seedMapIndex ? { mapIndex: seedMapIndex } : {}),
      }).then((outcome) => {
        // IndexedDB 가 있는 브라우저인데 거기 남지 않았다 — 새로 고치면 사라진다는 사실을 한 번 알린다.
        // IndexedDB 자체가 없는 환경(Node 테스트)은 알릴 곳도, 잃을 것도 없다.
        const lostOnReload = !outcome.ok || (!outcome.durable && typeof indexedDB !== "undefined");
        const stillOwned = target?.thread
          ? threads.get(id) === savedFrom
          : (viewed === savedFrom && savedFrom.id === id && savedFrom.controller.session === owner && owner?.getRunOperation() === operation);
        if (disposed || !stillOwned) {
          if (lostOnReload) console.warn("[aiConversation] Retired owner's conversation could not be persisted", id);
          return;
        }
        if (lostOnReload && !storageFailureToasted) {
          storageFailureToasted = true;
          toast("대화 기록을 이 브라우저에 저장할 수 없습니다. 이번 대화는 화면에만 남고 새로 고치면 사라집니다.", "error");
        }
      }),
    );
    refreshExportButton();
  };
  /** 스레드 하나를 그 스레드의 id·범위로 저장한다(도는 앞 턴의 꼬리 포함). */
  const persistThread = (thread: AiThread): void =>
    persistConversation({ id: thread.id, scope: scopeOf(thread), entries: threadEntriesWithPending(thread), thread });
  /** 보낸 맵의 문맥 — 대화의 집 맵(threadHomeMapId)이 첫 사용자 글에서 읽는다. */
  const turnMapContext = (runMapId: string | null): ConversationTurnContext => ({ mapId: runMapId, mapName: runMapId ? store.getCurrent().maps[runMapId]?.name ?? null : null });
  /** Pi 실행 기록(activityLog)의 사용자 줄은 맵 문맥이 없다 — 보낸 맵 문맥을 싣는다. */
  const withUserContext = (rows: readonly AuditEntry[], context: ConversationTurnContext): AuditEntry[] =>
    rows.map((row) => (row.kind === "user" && !row.context ? { ...row, context } : row));

  const status = el("span", {
    class: "ai-assistant-status",
    text: "대기",
    dataset: { testid: "ai-status", statusTone: "idle" },
  });
  // 상태 배지 전이를 타임라인에 기록한다(결함 ⑬) — 적용 실패 같은 멈춤을 로그 export로 진단한다.
  // 스레드의 것(캔버스 카드·작업 스트림·작업 카드·상태 타임라인)은 언제나, 창의 상태 글·다리·스튜디오·데크는 보이는 스레드일 때만.
  const setStatusFor = (thread: AiThread, text: string, record = true): void => {
    thread.canvasProgress?.status(text);
    thread.liveStatus?.status(text);
    thread.lastStatus = text;
    if (thread.turnBusy) thread.workCard?.setStatusLine?.(text);
    if (record) thread.controller.statusTimeline.push({ at: new Date().toISOString(), status: text });
    if (thread !== viewed) return;
    if (status.textContent !== text) status.textContent = text;
    const tone = statusToneOf(text);
    if (status.dataset.statusTone !== tone) status.dataset.statusTone = tone;
    status.parentElement?.classList.toggle("has-active-status", tone !== "idle");
    setAiBridgeLastStatus(text);
    studioShell?.setStatus(text);
    syncDeckState();
  };
  const setStatus = (text: string, record = true): void => setStatusFor(viewed, text, record);
  let panelRoot: HTMLElement | null = null;
  let studioShell: StudioShell | null = null;
  const studioToolLines: string[] = [];
  let lastStudioChange: ChangePreviewInput | null = null;
  let commandBarAnchor: HTMLElement | null = null;
  let refreshComposerPlaceholderHook: () => void = () => {};
  let triggerStartPanelThreadFor: (homeMapId: string | null) => void = () => {};
  const threadHead = el("span", {
    class: "ai-chat-thread-head",
    dataset: { testid: "ai-thread-head" },
  });
  const threadElsewhereText = el("span", { class: "ai-chat-thread-elsewhere-text" });
  let threadElsewhereTargetMapId: string | null = null;
  const threadElsewhereButton = el("button", {
    class: "ai-chat-thread-elsewhere-btn",
    attrs: { type: "button" },
    dataset: { testid: "ai-thread-elsewhere-new" },
    on: {
      click: () => {
        if (threadElsewhereTargetMapId) triggerStartPanelThreadFor(threadElsewhereTargetMapId);
      },
    },
  });
  const threadElsewhere = el("div", {
    class: "ai-chat-thread-elsewhere",
    dataset: { testid: "ai-thread-elsewhere" },
    children: [threadElsewhereText, threadElsewhereButton],
  });
  const viewedThreadPresentation = (): {
    readonly empty: boolean;
    readonly isLead: boolean;
    readonly currentMapName: string | null;
    readonly title: string;
    readonly titleAuthored: boolean;
    readonly homeLabel: string;
    readonly homeAuthored: boolean;
    readonly decidedMapHome: { readonly id: string; readonly name: string } | null;
    readonly viewingOtherMap: { readonly id: string; readonly name: string } | null;
  } => {
    const project = store.getCurrent();
    const rawCurrentMapId = editorState.get().currentMapId;
    const currentMapId = rawCurrentMapId && project.maps[rawCurrentMapId] ? rawCurrentMapId : null;
    const currentMapName = currentMapId ? (project.maps[currentMapId]?.name?.trim() || null) : null;
    const isLead = isLeadThread(viewed);
    const entries = threadEntriesWithPending(viewed);
    const hasSpoken = entries.some((entry) => entry.kind === "user" || entry.kind === "assistant")
      || viewed.turnBusy
      || viewed.pendingSends.length > 0
      || Boolean(viewed.log.querySelector("[data-testid=ai-command-row-user], [data-testid=ai-command-row-assistant]"));
    const empty = !hasSpoken && !viewed.customTitle;
    const customTitle = viewed.customTitle?.trim() ?? "";
    const derived = deriveTitle(entries).trim();
    const fallbackTitle = customTitle
      || (derived && derived !== "(빈 대화)" ? derived : viewed.workCardTitle.trim());
    const firstUserBubble = fallbackTitle
      ? ""
      : (viewed.log.querySelector("[data-testid=ai-command-row-user]")?.textContent?.replace(/\s+/gu, " ").trim() ?? "");
    const candidateTitle = fallbackTitle || firstUserBubble.slice(0, 40);
    const titleAuthored = (!empty || Boolean(customTitle)) && Boolean(candidateTitle);
    const title = isLead ? "리드" : (titleAuthored ? candidateTitle : "새 스레드");

    let homeLabel: string;
    let homeAuthored = false;
    let decidedMapHome: { readonly id: string; readonly name: string } | null = null;
    if (isLead) {
      const activeWorkers = leadOrchestrator.activeCount();
      homeLabel = activeWorkers > 0 ? `워커 ${activeWorkers} 실행 중` : "오케스트레이션";
    } else if (viewed.homeDecided) {
      const map = viewed.homeMapId ? project.maps[viewed.homeMapId] : undefined;
      if (viewed.homeMapId && map) {
        homeLabel = map.name;
        homeAuthored = true;
        decidedMapHome = { id: viewed.homeMapId, name: map.name };
      } else {
        homeLabel = "게임 전체";
      }
    } else {
      const fallbackMapId = currentMapId ?? (project.startMapId && project.maps[project.startMapId] ? project.startMapId : null);
      if (fallbackMapId) {
        homeLabel = project.maps[fallbackMapId]!.name;
        homeAuthored = true;
      } else {
        homeLabel = "게임 전체";
      }
    }

    const viewingOtherMap = !isLead && decidedMapHome && currentMapId && currentMapId !== decidedMapHome.id
      ? { id: currentMapId, name: project.maps[currentMapId]!.name }
      : null;

    return { empty, isLead, currentMapName, title, titleAuthored: isLead ? false : titleAuthored, homeLabel, homeAuthored, decidedMapHome, viewingOtherMap };
  };
  let lastHeadSig = "";
  let lastElsewhereSig = "";
  const syncThreadChrome = (precomputedInfo?: ReturnType<typeof viewedThreadPresentation>): void => {
    const info = precomputedInfo ?? viewedThreadPresentation();
    setRailRoleNameHook(info.isLead ? "리드" : "워커");
    if (backToLeadBar.hidden !== info.isLead) backToLeadBar.hidden = info.isLead;
    if (!info.isLead) {
      const workerScope = info.homeLabel ? `${info.homeLabel} 워커 스레드` : "워커 스레드";
      if (backToLeadText.textContent !== workerScope) backToLeadText.textContent = workerScope;
    }
    const headSig = `${info.titleAuthored ? "1" : "0"}:${info.title}\0${info.homeAuthored ? "1" : "0"}:${info.homeLabel}`;
    if (headSig !== lastHeadSig) {
      lastHeadSig = headSig;
      const titleNode = el("span", {
        text: info.title,
        ...(info.titleAuthored ? { attrs: { translate: "no" } } : {}),
      });
      const homeNode = el("span", {
        text: info.homeLabel,
        ...(info.homeAuthored ? { attrs: { translate: "no" } } : {}),
      });
      threadHead.replaceChildren(titleNode, " · ", homeNode);
      threadHead.title = `${info.title} · ${info.homeLabel}`;
    }
    if (info.decidedMapHome && info.viewingOtherMap && commandBarAnchor?.parentElement) {
      threadElsewhereTargetMapId = info.viewingOtherMap.id;
      const elsewhereSig = `${info.decidedMapHome.name}\0${info.viewingOtherMap.name}`;
      if (elsewhereSig !== lastElsewhereSig) {
        lastElsewhereSig = elsewhereSig;
        threadElsewhereText.replaceChildren(
          el("span", { text: info.decidedMapHome.name, attrs: { translate: "no" } }),
          " 스레드에 보냄 · 지금 보는 곳: ",
          el("span", { text: info.viewingOtherMap.name, attrs: { translate: "no" } }),
        );
        threadElsewhereButton.replaceChildren(
          el("span", { text: info.viewingOtherMap.name, attrs: { translate: "no" } }),
          "에서 새로 시키기",
        );
      }
      if (threadElsewhere.nextElementSibling !== commandBarAnchor) {
        commandBarAnchor.before(threadElsewhere);
      }
    } else {
      threadElsewhereTargetMapId = null;
      lastElsewhereSig = "";
      if (threadElsewhere.parentElement) threadElsewhere.remove();
    }
  };
  syncThreadChromeHook = () => syncThreadChrome();
  // 빈 로그 껍데기(.ai-glass-log·.ai-history-log-mount)를 접고 시작 블록을 가운데로 올리는 CSS 훅.
  // 턴 행 testid 가 아니라 **로그의 자식 유무**로 판정해야 한다 — 복원된 대화는 그 testid 를 달지
  // 않아 testid 로 세면 복원된 로그를 숨긴다. `:empty` 로도 못 잡는다 — 껍데기 안에 빈
  // .ai-chat-log 엘리먼트가 실제로 들어 있다.
  const syncConversationState = (precomputedInfo?: ReturnType<typeof viewedThreadPresentation>): void => {
    if (disposed) return;
    publishViewedAiThreadState({
      id: viewed.id,
      homeMapId: viewed.homeMapId,
      homeDecided: viewed.homeDecided,
      empty: isBlankIdleThread(viewed),
      role: viewed.role,
    });
    syncThreadChrome(precomputedInfo);
    if (!panelRoot) return;
    const nextConversation = viewed.log.childElementCount > 0 ? "active" : "empty";
    if (panelRoot.dataset.aiConversation !== nextConversation) {
      panelRoot.dataset.aiConversation = nextConversation;
    }
    if (panelRoot.dataset.aiConversationId !== viewed.id) {
      panelRoot.dataset.aiConversationId = viewed.id;
    }
  };
  // 변경 0건 알림 전용 호스트 — 쓰기가 있는 턴은 승인 없이 바로 적용되므로 결정 카드·핀·모달이 없다.
  const proposalNoticeHost = el("div", { class: "ai-proposal-notice-host" });
  const hasNonWhitespace = (value: string): boolean => {
    if (value.length === 0) return false;
    const c = value.charCodeAt(0);
    if ((c >= 33 && c <= 126) || (c >= 0xac00 && c <= 0xd7a3) || (c >= 0x3131 && c <= 0x318e)) return true;
    return value.trim().length > 0;
  };
  // 전송 버튼은 "보낼 것이 있고 한가할 때"만 준버된 상태로 보이며, 이전엔 turnBusy 만 보서
  // 보낼 게 없을 때도 흔함 없이 활성이었고, 눌러도 send() 가 `if (!text) return` 으로
  // 조용하게 끝나 아무 피드백도 없었다.
  //
  // 미입력 상태를 진짜 `disabled` 로 만들지않는 이유(실측): disabled 버튼은 tab
  // 순서에서 버리니 키보드 사용자에게는 "전송이 어때 사라진" 것이 되고 이유도
  // 설명하지 못하며(test/aiPanelChrome 탭 순서 계약이 이걸 직접 잡았다), 프로그램으로
  // 값을 넣고 click 하는 호출자도 조용하게 사망한다. 그래서 항상 초점·클릭 가능한
  // 상태로 두고, 준버 여부는 aria-disabled + 클래스로 말하고, 눌렸을 때는 send() 가
  // 이유를 돌려준다. 진짜 disabled 는 턴 진행 중(turnBusy)에만 쓴다.
  let lastSendEmpty: boolean | null = null;
  let lastSendBusy: boolean | null = null;
  const refreshSendEnabled = (): void => {
    const empty = !hasNonWhitespace(input.value);
    const busy = viewed.turnBusy;
    if (lastSendEmpty === empty && lastSendBusy === busy && !sendButton.disabled) return;
    lastSendEmpty = empty;
    lastSendBusy = busy;
    // 앞 턴이 도는 중에도 보낼 수 있다 — 그 요청은 맵별 대기열(aiMapRunQueue)로 간다: 다른 맵이면 바로 같이,
    // 같은 맵이면 앞 실행이 끝난 뒤(영역 드래그로 겹치지 않으면 동시 실행). 예전에는 여기서 버튼을 잠갔고 두 번째 요청은 버려졌다.
    sendButton.disabled = false;
    sendButton.classList.toggle("is-not-ready", empty);
    sendButton.classList.toggle("is-queueing", busy);
    const nextTitle = busy ? "보내면 대기열에 들어가요" : "보낼 지시를 입력하세요";
    if (sourceAttributeOf(sendButton, "title") !== nextTitle) sendButton.title = nextTitle;
    const nextAriaDisabled = String(empty);
    if (sendButton.getAttribute("aria-disabled") !== nextAriaDisabled) {
      sendButton.setAttribute("aria-disabled", nextAriaDisabled);
    }
  };
  let runningProgress: { startedAt: number; toolCount: number } | null = null;
  let runningPhaseStatus: string | null = null;
  let runningActivity: {
    readonly toolName: string;
    readonly row: HTMLElement;
    readonly line: HTMLElement;
  } | null = null;
  type PendingActivitySwap = {
    cancel: () => void;
    readonly finalize: () => void;
  };
  const pendingActivitySwaps: PendingActivitySwap[] = [];
  // Request-local receipt: progress and changes stay inside the left conversation.
  // Empty read-only receipts disappear when the turn finishes.
  // 작업 카드는 스레드 것이다 — 그 스레드 로그에 붙고, 중지 단추는 그 스레드의 턴을 멈춘다.
  const ensureWorkCard = (thread: AiThread = viewed): AiWorkCard => {
    if (thread.workCard) return thread.workCard;
    // 도는 턴이 있을 때만 이 카드를 「진행 중」으로 붙잡는다. 턴이 끝난 뒤 늦게 도착한 알림이
    // 만든 카드는 `finishWorkCard` 가 다시 오지 않아 영영 「작업 중」으로 남는다.
    const ownerless = !thread.turnBusy;
    const card = createInlineWorkCard({ title: thread.workCardTitle || "작업 중", onStop: () => abortThreadTurn(thread), ownerless, projectId: store.getProjectIdentity().id });
    thread.log.append(card.root);
    if (!ownerless) {
      thread.workCard = card;
      thread.log.closest(".ai-chat-panel")?.classList.add("has-running-work");
    }
    return card;
  };
  const knownThreadTitle = (threadId: string): string | null => {
    const holder = threads.get(threadId);
    if (!holder) return null;
    if (holder.customTitle?.trim()) return holder.customTitle.trim();
    const title = deriveTitle(threadEntriesWithPending(holder));
    return title && title !== "(빈 대화)" ? title : null;
  };
  const changeUndoDepsFor = (ownerThread: AiThread): ChangeUndoDeps => ({
    getCurrent: () => store.getCurrent(),
    commit: (project: Project, label: string) => applyProjectWithHistory(project, label),
    confirmOverwrite: (item: ChangeItem) => showConfirm({
      title: "그 뒤에 또 바뀌었어요",
      message: `조수가 끝난 뒤 「${item.label}」이(가) 또 바뀌었어요(직접 고쳤거나 다른 스레드가 바꿨어요). 되돌리면 그 변경도 함께 사라져요.`,
      confirmLabel: "그래도 되돌리기",
      danger: true,
    }),
    notify: (text: string) => toast(text, "info"),
    busyBy: (item: ChangeItem): string | null => {
      const targetMapId = item.kind === "map" ? item.id : item.mapId;
      for (const ticket of mapRunQueue().running()) {
        if (ticket.threadId === ownerThread.id) continue;
        const holdsAll = ticket.exclusive || ticket.mapKey === "__project__";
        if (!holdsAll && (!targetMapId || ticket.mapKey !== targetMapId)) continue;
        return (ticket.threadId ? knownThreadTitle(ticket.threadId) : null) ?? (ticket.label.trim() || "다른 스레드");
      }
      return null;
    },
  });
  const finishWorkCard = (result: { readonly ok: boolean; readonly message?: string }, thread: AiThread = viewed): void => {
    const card = thread.workCard;
    thread.workCard = null;
    if (!card) return;
    card.finish(result);
    card.discardIfEmpty();
  };
  // AI 턴/영역 작업이 끝나면 맵 우선으로 다시 접을지. 오류면 열린 상태를 유지한다.
  let collapseAfterAiWork = false;
  // executeTurn/영역 작업 콜백은 패널 크롬을 만들기 전에 정의되므로, 접힘 상태도
  // 같은 초기화 구간에 둔다. 아래 크롬 구간에서 선언하면 자동 복원 sendText가
  // TDZ 상태의 collapsed를 읽어 턴을 시작하기 전에 실패한다.
  // The right conversation dock owns the same explicit folding preference.
  let collapsed = loadPanelCollapsed(true);
  let autoCollapseTimer: number | null = null;
  // Pending questions keep the conversation engaged even without promoted reply chips(스레드 pendingQuestion).
  // 되묻기(pendingClarify)·앞 턴 맵 키(foregroundRunKey)도 스레드에 있다.
  const hasPendingQuestion = (): boolean => viewed.pendingQuestion;
  // applyCollapsed 정의 전에 턴이 잡혀도 안전한 바인딩(런타임 호출은 패널 마운트 이후).
  let expandForAiWork: () => void = () => {};
  let scheduleCollapseAfterAiWork: () => void = () => {};
  let clearAutoCollapseTimer: () => void = () => {};
  // 휘발 존(ai-rising-volatile-zone)은 사이드 도크 전용 오버레이였다. 도크가 하나가
  // 되면서 마운트되는 곳이 없어져 이 두 훅은 아무 데도 닿지 않는다 — 계약만 남긴다.
  let exportButton: HTMLButtonElement | null = null;
  const refreshExportButton = (): void => {
    if (!exportButton) return;
    exportButton.disabled = false;
    exportButton.setAttribute("aria-disabled", "false");
  };

  const input = el("textarea", {
    class: "ai-assistant-input",
    attrs: { placeholder: formatComposerPlaceholder(), rows: "1" },
    dataset: { testid: "ai-input" },
  }) as HTMLTextAreaElement;

  // 조수를 쓰려는 첫 손짓(누르기·키)에서 무거운 키 해시 워밍업을 무장한다 — 실제 작업은 타이핑이 멈춘 유휴 시간에만 돈다.
  // 대화창 실측(warmDialogueMeasurerOnce)은 포커스 시 store.update 로 DB 패널 전체 리렌더(170ms)를 유발하므로 첫 전송 시 실행한다.
  const armHeavyWireWarmup = (): void => {
    input.removeEventListener("pointerdown", armHeavyWireWarmup);
    input.removeEventListener("keydown", armHeavyWireWarmup);
    noteUserTypingActivity();
    if (heavyWireWarmupArmed) return;
    heavyWireWarmupArmed = true;
    scheduleHeavyWireWarmup();
  };
  input.addEventListener("pointerdown", armHeavyWireWarmup);
  input.addEventListener("keydown", armHeavyWireWarmup);
  input.addEventListener("pointerdown", noteUserTypingActivity);
  input.addEventListener("compositionstart", noteUserTypingActivity);
  input.addEventListener("compositionupdate", noteUserTypingActivity);

  const sendButton = el("button", {
    class: "ai-assistant-action ai-chat-send",
    attrs: { type: "button", title: "보낼 지시를 입력하세요", "aria-label": "보내기" },
    dataset: { testid: "ai-send" },
    children: [deckIcon("arrow-up")],
  }) as HTMLButtonElement;

  // 컴포저 셸은 파일 하단에서 조립된다(입력·전송·칩이 모두 있어야 하므로).
  // 그 전에 정의되는 핸들러들이 팝오버/실측을 부를 수 있어 늦은 바인딩으로 노출한다 —
  // 이 파일이 이미 쓰는 패턴(applyAssistantViewPolicy, syncGlassIdle 등)과 같다.
  let openComposerPopover: (kind: ComposerPopover | null) => void = () => {};
  // 보존 기획 재사용 제어기. 컴포저보다 아래에서 만들어지지만 칩 갱신은 그보다 앞에도 돌아간다.
  let planningReuseControl: PlanningReuseControl | null = null;
  let composerPopoverKind: () => ComposerPopover | null = () => null;
  let syncCommandBarClearance: () => void = () => {};
  /** 데크 상태(idle|run|attention|done|error)를 레일·패널·알약에 함께 바른다. 데크 조립 뒤 바인딩. */
  let syncDeckState: () => void = () => {};
  /** 레일의 「· 현재 맵」 문구. 컨텍스트 칩과 같은 구독에서 갱신한다. */
  let syncRailContext: () => void = () => {};
  /**
   * 턴의 composerMode 는 **자율성 다이얼에서 유도한다** — 지시줄에 모드 칩이 없다.
   *
   * `readonly` 레벨만 세션의 ask 레일(쓰기 툴 미노출·호출 거부·초안 불변)로 보낸다. 그 밖에는
   * `do` 이고, 질문 판정은 세션이 의도 선언의 `mode=question` 으로 자동 승격한다. 예전 「계획」
   * 칩의 일은 레벨의 `planOnly` 가 그대로 한다(세션이 두 경로를 OR 로 처리한다).
   *
   * 매번 저장소에서 다시 읽는다 — 다이얼은 설정 모달에서도 바뀌고, 전송 시점 값이 정본이다.
   */
  const currentAutonomy = (): AutonomyResolution => {
    const raw = loadAiConfig().autonomyLevel;
    return resolveAutonomy(isAutonomyLevel(raw) ? raw : "balanced");
  };
  /** 지금 다이얼 단계의 사람이 읽는 이름(「균형」 등). 상한 안내 문구가 이 이름을 부른다. */
  const currentAutonomyLabel = (): string | null => {
    const raw = loadAiConfig().autonomyLevel;
    const id = isAutonomyLevel(raw) ? raw : "balanced";
    return AUTONOMY_LEVELS.find((level) => level.id === id)?.label ?? null;
  };
  const derivedComposerMode = (): ComposerMode => (currentAutonomy().readOnly ? "ask" : "do");
  let onInputFontSizeChanged: () => void = () => {};
  const applyPanelFontSize = (size: AiFontSize): void => {
    applyAiFontSize(panel, size);
    onInputFontSizeChanged();
  };

  // 설정은 전용 모달로 연다(채팅 본문 인라인 폼 제거 — UX P0/P1).
  // 저장 시 진행 중 세션 config도 즉시 갱신한다.
  const unregisterSettingsPanel = registerAiSettingsPanel(() => ({
    fontRoot: panel,
    onSaved: (config) => {
      for (const thread of threads.values()) thread.controller.session?.updateConfig(config);
      composerShell.setModelLabel(modelChipLabel());
      composerShell.syncEffort(isAutonomyLevel(config.autonomyLevel) ? config.autonomyLevel : "balanced");
      // 팀 비트도 같은 값이다 — 설정에서 끄면 컴포저 토글이 따라와야 다음 평문이 어긋나지 않는다.
      composerShell.setPiTeam(config.piTeam ?? DEFAULT_PI_TEAM);
      composerShell.syncApplyMode();
      teamPanel.setEnabled(config.piTeam ?? DEFAULT_PI_TEAM);
    },
  }));
  const openAiSettings = (focusTarget: "first" | "apiKey" = "first"): void => {
    // The menu item is hidden before its action runs; restore to its visible opener instead.
    if (commandMenu.contains(document.activeElement)) composerShell.menuToggle.focus();
    openAiSettingsModal({ focusTarget });
  };

  // 시작 화면(빈 대화) — 첫 콘텐츠가 붙는 순간 제거된다(스레드 startScreen, aiThread.ts 의 removeStartScreen).
  // 휘발 존이 사라져 접을 것이 없다(사이드 도크 전용이었다). 호출부 계약만 유지한다.
  const hideVolatileIfIdle = (): void => {};

  // 로그 렌더 — 옛 세션 경로·창 겉모양 동작은 보이는 스레드(옛 턴이 돌면 그 턴의 스레드) 로그에 쓴다.
  // Pi 턴은 보낸 스레드의 logHost 를 직접 쓴다.
  const appendBubble = (role: AiBubbleRole, text: string): HTMLElement => legacyThread().logHost.appendBubble(role, text);
  const appendReasoning = () => legacyThread().logHost.appendReasoning();
  const closeToolActivity = (): void => legacyThread().logHost.closeToolActivity();
  const appendToolLine: ConversationLogHost["appendToolLine"] = (name, result, args, options) => legacyThread().logHost.appendToolLine(name, result, args, options);
  const appendTileThumbs: ConversationLogHost["appendTileThumbs"] = (tilesetId, tiles) => legacyThread().logHost.appendTileThumbs(tilesetId, tiles);
  const appendTileGrid: ConversationLogHost["appendTileGrid"] = (data) => legacyThread().logHost.appendTileGrid(data);
  const appendAiDocument: ConversationLogHost["appendAiDocument"] = (documentData) => legacyThread().logHost.appendAiDocument(documentData);
  const clearLastReasoning = (): void => legacyThread().logHost.clearLastReasoning();
  const isLastReasoningBox = (node: HTMLElement): boolean => legacyThread().logHost.isLastReasoningBox(node);

  const refreshLiveActivity = (): void => {
    if (!runningActivity) return;
    const narration = narrateAiActivity({ toolName: runningActivity.toolName });
    // aria-live 영역은 같은 문자열을 다시 써도 재낭독될 수 있다. 문구가 실제로 바뀔 때만 쓴다.
    if (sourceTextOf(runningActivity.line) !== narration.line) {
      runningActivity.line.textContent = narration.line;
    }
  };
  const flushPendingActivitySwapsThrough = (target?: PendingActivitySwap): void => {
    const lastIndex = target ? pendingActivitySwaps.indexOf(target) : pendingActivitySwaps.length - 1;
    if (lastIndex < 0) return;
    const ready = pendingActivitySwaps.splice(0, lastIndex + 1);
    for (const pending of ready) {
      pending.cancel();
      pending.finalize();
    }
  };
  const flushPendingActivitySwaps = (): void => flushPendingActivitySwapsThrough();
  const startLiveActivity = (toolName: string, index: number, args?: Record<string, unknown>): void => {
    // 동기 도구가 연달아 오면 앞 행을 먼저 확정해 기록 순서를 지키고 마지막 행만 머문다.
    flushPendingActivitySwaps();
    ensureWorkCard(legacyThread()).recordActivity?.({ type: "tool_start", id: toolName, name: toolName, args: args ?? {} });
    runningActivity?.row.remove();
    if (runningProgress) runningProgress.toolCount = Math.max(runningProgress.toolCount, index);
    const line = el("span", { class: "ai-activity-live-line" });
    const row = el("div", {
      class: "ai-activity-live",
      attrs: { role: "status", "aria-live": "polite" },
      dataset: { testid: "ai-activity-live", tool: toolName },
      children: [
        el("span", { class: "ai-activity-live-spinner ai-deck-spin", attrs: { "aria-hidden": "true" } }),
        line,
      ],
    });
    runningActivity = { toolName, row, line };
    refreshLiveActivity();
    ensureWorkCard(legacyThread()).live.replaceChildren(row);
    refreshRunningStatus(false);
  };
  const completeLiveActivity = (
    toolName: string,
    result: Parameters<typeof appendToolLine>[1],
    args?: Record<string, unknown>,
    visuals?: readonly ActivityVisual[],
  ): void => {
    ensureWorkCard(legacyThread()).recordActivity?.({ type: "tool_end", id: toolName, name: toolName, ok: result.ok, summary: result.summary, result: { ...result, arguments: args }, visuals });
    const matchedLiveActivity = runningActivity?.toolName === toolName;
    if (!matchedLiveActivity) bumpToolProgress();
    studioToolLines.unshift(formatToolActivityLine(toolName, result));
    if (studioToolLines.length > 40) studioToolLines.length = 40;
    studioShell?.setToolLines(studioToolLines);
    // 완료 행은 작업 띠 카드의 단계 목록에 붙는다(workSink). 조회성 성공 호출은 행이 없다(null).
    const rendered = appendToolLine(toolName, result, args, { live: true });
    if (!runningActivity || runningActivity.toolName !== toolName) return;

    const activity = runningActivity;
    const liveRow = activity.row;
    const completedHost = rendered?.parentElement ?? null;
    if (!rendered || !completedHost) {
      liveRow.remove();
      if (runningActivity === activity) runningActivity = null;
      refreshRunningStatus(false);
      return;
    }
    rendered.remove();
    const finalize = (): void => {
      if (result.ok) {
        // 라이브 행이 완료 행의 모양(칩 · 라벨/요약 · 상태)을 그대로 이어받는다 — textContent 로 평탄화하면
        // 데크 타임라인 행의 세 칸 구조가 사라진다.
        liveRow.className = rendered.className;
        liveRow.dataset.testid = "ai-tool-entry";
        if (rendered.dataset.tool) liveRow.dataset.tool = rendered.dataset.tool;
        if (rendered.title) liveRow.title = rendered.title;
        liveRow.removeAttribute("role");
        liveRow.removeAttribute("aria-live");
        liveRow.replaceChildren(...Array.from(rendered.childNodes));
      } else {
        liveRow.className = "ai-activity-completed";
        liveRow.dataset.testid = "ai-tool-entry";
        liveRow.removeAttribute("role");
        liveRow.removeAttribute("aria-live");
        liveRow.replaceChildren(rendered);
      }
      liveRow.remove();
      completedHost.append(liveRow);
      if (runningActivity === activity) runningActivity = null;
      refreshRunningStatus(false);
    };
    const pending: PendingActivitySwap = { cancel: () => {}, finalize };
    pendingActivitySwaps.push(pending);
    // 동기 도구 실행 중 흐른 벽시계 시간은 브라우저가 그린 시간이 아니다. 완료 이벤트 뒤부터
    // 온전한 표시 시간을 예약해야 긴 동기 작업도 최소 한 프레임 이상 사용자에게 보인다.
    pending.cancel = scheduleActivity(
      () => flushPendingActivitySwapsThrough(pending),
      AI_ACTIVITY_MIN_DWELL_MS,
    );
  };

  const recordAiMapFreshness = (thread: AiThread, before: Project, after: Project): void => {
    const regions = computeThreadChangedRegions(before, after);
    if (regions) {
      thread.changedRegions = { ...thread.changedRegions, ...regions };
    }
    const dbTarget = computePrimaryDatabaseTarget(before, after);
    if (dbTarget) {
      thread.databaseTarget = dbTarget;
    }
    const sites = computeChangeSites(before, after, { pad: 1 });
    if (sites.length === 0) return;
    const currentMapId = editorState.get().currentMapId;
    const byMap = new Map<string, AiMapTouch>();
    for (const site of sites) {
      if (site.kind === "map-removed" || !after.maps[site.mapId]) continue;
      const prev = byMap.get(site.mapId);
      byMap.set(site.mapId, {
        mapId: site.mapId,
        created: prev?.created === true || site.kind === "map-added",
        viewedNow: currentMapId === site.mapId,
      });
    }
    if (byMap.size > 0) {
      void recordAiMapTouches(scopeOf(thread), [...byMap.values()], now());
    }
  };

  // 사용자가 보고 싶은 것은 툴 호출 목록이 아니라 “무엇이 어떻게 바뀌었는가” 다. 자동 적용·수동
  // 재생 없이 상통 상태로 넘어가는 모든 적용 경로가 이 카드 하나로 모인다.
  const emitChangeCard = (input: {
    readonly before: Project;
    readonly after: Project;
    readonly mapId: string;
    readonly title: string;
    readonly detail?: string;
    readonly calls: readonly ProposedCall[];
  }): void => {
    recordAiMapFreshness(legacyThread(), input.before, input.after);
    const diffs = input.calls
      .map((call) => call.result?.diff)
      .filter((diff): diff is ChangeSummary => Boolean(diff));
    // 요약 카운터 + 카운터 밖 영역 이름 — 카운터 목록에 축이 없는 변경도 카드에 남는다.
    const chips = changeChipsWithAreas(
      diffs.length > 0 ? combineDiffs(diffs) : undefined,
      changedAreaLabels(input.before, input.after),
    );
    // 항목별 before → after 명세 — 큰 위임의 검토는 칩이 아니라 이걸로 한다.
    const ledger = buildChangeLedger(input.before, input.after);
    lastStudioChange = {
      before: input.before,
      after: input.after,
      mapId: input.mapId,
      title: input.title,
      ...(input.detail ? { detail: input.detail } : {}),
      chips,
      ledger,
      onUndo: () => {
        // 성향 신호(가장 강한 부정): 채팅 제안은 자동 적용되므로 수락 버튼이 없다 — 되돌리기가
        // "이건 원하는 게 아니었다"는 유일한 명시적 반응이다. 이 카드는 AI 변경 1건에 1:1로 붙어
        // 있어서 대상을 정확히 알고, 사람이 직접 그린 타일의 undo 와 섞이지 않는다.
        noteAiChangeUndone({ toolNames: input.calls.map((call) => call.name) });
        undoMapEdit();
      },
    };
    studioShell?.setChangePreview(lastStudioChange);
    ensureWorkCard(legacyThread()).attachChange(lastStudioChange);
    persistThread(legacyThread());
  };

  /**
   * Pi 경로의 적용 영수증 — 조수 세션의 변경 카드와 같은 것(지금 → 적용 후 두 장 + 칩 + 되돌리기).
   *
   * Pi 명령은 «무엇이 바뀌었나» 만 알고 카드·되돌리기·스튜디오 「변경」 탭은 패널에 있다. 그래서
   * 렌더를 명령에 넣지 않고 이 훅으로 되돌린다 — 명령은 DOM 을 모른 채로 남는다.
   * 영수증은 그 턴을 낸 스레드 로그에 붙는다. 영역 턴(thread.regionTurn)이면 맵 위 영역 아래에도 결과 카드를 띄우고,
   * 그 카드에는 조수 v2 가 알린 경고(thread.regionWarnings, v2.fast.warnings)가 실린다.
   */
  const showPiChangeReceipt = (thread: AiThread, input: PiChangeReceipt, targetCard?: AiWorkCard): void => {
    recordAiMapFreshness(thread, input.before, input.after);
    // 맵이 안 바뀐 실행은 그릴 영역이 없다 — 칩만 남은 가짜 카드를 만들지 않는다.
    const summary = createChangeSummaryCard(input.before, input.after, {
      ...changeUndoDepsFor(thread),
      reveal: (item) => openChangeItem(item, { eventEditor: false }),
      thumbnail: (item) => changeItemThumbnail(input.after, item),
    });
    if (summary) { thread.log.append(summary); followConversationLog(thread.log); }
    if (!input.mapId) return;
    const scoped = thread.regionTurn;
    const isScopedRegionTurn = Boolean(scoped && (scoped.mapId === input.mapId || regionTurnTouched(input.before, input.after, scoped.mapId, scoped.region)));
    const createdNewMaps = Object.keys(input.after.maps).some((id) => !input.before.maps[id]);
    const receiptLineage = store.getVersionToken().lineage;
    const preview: ChangePreviewInput = {
      before: input.before,
      after: input.after,
      mapId: input.mapId,
      title: input.title,
      detail: input.detail,
      chips: [...input.chips],
      ...(input.ledger ? { ledger: input.ledger } : {}),
      onUndo: () => {
        if (store.getVersionToken().lineage !== receiptLineage) {
          toast("다른 프로젝트로 바뀌어 이 변경을 되돌릴 수 없어요", "info");
          return;
        }
        noteAiChangeUndone({ toolNames: [...input.toolNames] });
        if (isScopedRegionTurn && scoped && !createdNewMaps) {
          // 동시 실행된 다른 영역 작업을 덮어쓰지 않도록 이 선택 영역의 타일·고저·이벤트만 실행 전 상태로 되돌린다.
          const reverted = revertRegionChanges(store.getCurrent(), input.before, scoped.mapId, scoped.region);
          if (reverted) {
            applyProjectWithHistory(reverted, `영역 지시 되돌림 · ${scoped.instruction.slice(0, 24)}`);
            return;
          }
          toast("이 영역은 이미 실행 전 상태예요", "info");
          return;
        }
        if (isScopedRegionTurn && scoped && createdNewMaps && store.getCurrent() !== input.after) {
          const reverted = revertRegionChanges(store.getCurrent(), input.before, scoped.mapId, scoped.region);
          if (reverted) {
            applyProjectWithHistory(reverted, `영역 지시 되돌림 · ${scoped.instruction.slice(0, 24)}`);
            toast("선택 영역을 되돌렸어요. 새 실내 맵은 다른 변경 보호를 위해 그대로 두었어요.", "info");
            return;
          }
          toast("이 영역은 이미 실행 전 상태예요", "info");
          return;
        }
        undoMapEdit();
      },
    };
    if (thread === viewed) {
      lastStudioChange = preview;
      studioShell?.setChangePreview(preview);
    }
    (targetCard ?? ensureWorkCard(thread)).attachChange(preview);
    // 영수증 맵은 «처음 바뀐 맵» 이라 「여기 집」 처럼 실내를 먼저 만든 턴에서는 실내가 된다 — 카드는 영역 맵 기준으로 판단한다.
    // 맵 위 결과 카드와 맵 전환은 공용 겉모양이다 — 보이는 스레드일 때만 띄운다(숨은 스레드가 보던 맵을 빼앗지 않게).
    if (thread === viewed && isScopedRegionTurn && scoped) {
      // 좁은 창(<1000px)에서는 조수 패널이 캔버스를 덮는다(C-57) — 결과는 맵 위 카드가 말하므로 패널을 접어 그 자리를 보인다.
      if (!collapsed && typeof window !== "undefined" && window.innerWidth < 1000) toggleCollapsed();
      const card = {
        mapId: scoped.mapId,
        region: scoped.region,
        instruction: scoped.instruction,
        before: input.before,
        after: input.after,
        onUndo: preview.onUndo!,
        onRetry: () => {
          if (store.getVersionToken().lineage !== receiptLineage) {
            toast("다른 프로젝트로 바뀌어 이 영역 지시를 다시 실행할 수 없어요", "info");
            return;
          }
          requestAiRegionHandoff({ mapId: scoped.mapId, region: scoped.selectedRegion ?? scoped.region, instruction: scoped.instruction, autoRun: true });
        },
        warnings: thread.regionWarnings,
        onFix: (warnings: readonly RegionWarning[]) => {
          if (store.getVersionToken().lineage !== receiptLineage) {
            toast("다른 프로젝트로 바뀌어 이 영역을 고칠 수 없어요", "info");
            return;
          }
          requestAiRegionHandoff({ mapId: scoped.mapId, region: scoped.selectedRegion ?? scoped.region, instruction: regionFixInstruction(warnings), autoRun: true });
        },
      };
      // 턴이 실내·던전 맵으로 화면을 옮겨 두었으면 영역 맵으로 돌아와 카드를 띄운다(돌아오는 것도 조수 화면 전환이다).
      if (editorState.get().currentMapId === scoped.mapId) showRegionResultCard(card);
      else withAssistantViewTransition(scoped.mapId, () => { showRegionResultCardOnRegionMap(card, (id) => selectEditorMap(id, { clearEventSelection: false })); });
    }
  };

  /**
   * 다음 세션에 주입할 이전 대화 기록. 대화 복원·턴 되감기가 채우고, 세션이 만들어질 때
   * 한 번 소비된다(새 대화는 비운다).
   *
   * 이것이 없으면 복원은 **화면만** 복원이다: 복원 경로는 dropSession 을 지나므로 다음 턴의
   * 세션은 시스템 프롬프트 하나로 시작하고, 사용자에게는 대화가 이어진 것처럼 보이는데 모델은
   * 직전에 무엇을 했는지 전혀 모른다. 스레드마다 따로 든다(thread.pendingPriorTranscript).
   */
  const clearRecovery = (thread: AiThread = viewed): void => { thread.recoveryGeneration++; thread.recoveryNotice?.remove(); thread.recoveryNotice = null; };

  const loadConversationCheckpoint = async (thread: AiThread): Promise<void> => {
    const generation = ++thread.recoveryGeneration;
    const id = thread.id, scope = scopeOf(thread), identity = store.getProjectIdentity().id;
    const current = (): boolean => !disposed && generation === thread.recoveryGeneration && threads.get(id) === thread
      && store.getProjectIdentity().id === identity;
    const paint = (recovery: RunRecovery): void => {
      if (!current()) return;
      thread.recoveryNotice?.remove();
      const labels = { resumable: "중단된 실행 기록이 있습니다. 남은 작업만 계속할 수 있습니다.",
        "needs-reconciliation": "적용 또는 저장 상태를 확인해야 합니다. 현재 프로젝트를 확인하세요.",
        terminal: "이 실행은 종료되었거나 사용자 입력을 기다립니다. 새 요청을 입력하세요.",
        unsupported: "대화 기록만 복원했습니다. 안전한 실행 복구 기록은 없습니다." };
      const notice = el("div", { class: "ai-retry-row", dataset: { testid: "ai-run-recovery", state: recovery.kind, next: recovery.next },
        children: [el("span", { text: labels[recovery.kind] })] });
      thread.recoveryNotice = notice;
      if (recovery.kind === "resumable") notice.append(el("button", {
        text: "남은 작업 계속", attrs: { type: "button" }, dataset: { testid: "ai-run-continue" },
        on: { click: () => {
          void panelPendingWork.track((async () => {
            // 복구 턴은 옛 세션 경로다 — 보이는 스레드에서만 돈다(알림이 그 스레드 로그에 있으니 누를 수 있으면 보이는 중이다).
            if (!current() || thread !== viewed || thread.turnBusy || !ensureConfigReadyForSend()) return;
            const latest = await readLatestRunCheckpoint(id, identity, scope);
            if (!current() || thread !== viewed || thread.turnBusy || thread.controller.session !== null) return;
            if (latest.kind !== "found") { paint(reconcileRunCheckpoint(latest, store.getCurrent())); return; }
            const decision = reconcileRunCheckpoint(latest, store.getCurrent());
            if (decision.kind !== "resumable") { paint(decision); return; }
            const session = ensureSession();
            const admitted = session.restoreCheckpoint(latest.checkpoint, latest.durable);
            if (admitted.kind !== "resumable") { paint(admitted); return; }
            const runtime = latest.checkpoint.runtime;
            if (!runtime) return;
            clearRecovery(thread);
            // 복구 턴은 체크포인트에 직렬화된 모드를 그대로 되쓴다(현재 다이얼로 유도하지 않는다) —
            // 중단된 런이 어떤 레일에서 돌던 중이었는지가 정본이다.
            const plan = session.getWorkPlan();
            if (plan) showWorkPlan(plan);
            stickyChecklist.update(session.getAcceptanceSnapshot());
            await runLegacyTurn(session, runtime.instruction, (onEvent, signal) => session.resumeRecoveredRun(onEvent, signal),
              { composerMode: runtime.composerMode, autonomous: runtime.autonomous });
          })().catch(cause => {
            if (current()) setStatusFor(thread, `실행 복구 실패: ${cause instanceof Error ? cause.message : String(cause)}`);
            else console.warn("[aiRunRecovery] Retired recovery failed", cause);
          }));
        } },
      }));
      else notice.append(el("button", { class: "ai-assistant-action", text: recovery.kind === "needs-reconciliation" ? "현재 프로젝트 확인" : "새 요청 입력",
        attrs: { type: "button" }, dataset: { testid: "ai-run-recovery-choice" }, on: { click: () => { clearRecovery(thread); input.focus(); } } }));
      thread.log.append(notice);
    };
    const read = await readLatestRunCheckpoint(id, identity, scope);
    if (!current() || thread.turnBusy || thread.controller.session !== null) return;
    paint(reconcileRunCheckpoint(read, store.getCurrent()));
  };



  // 맥락 게이지는 컴포저가 만들어질 때(파일 아래쪽) 붙는다. 복원·턴 종료 같은 이른 경로도
  // 갱신을 호출하므로 홀더 + 널 가드 한 겹을 둔다(선언 순서에 걸려 TDZ 로 죽지 않게).
  let contextMeter: AiContextMeterHandle | null = null;
  const refreshContextMeter = (): void => {
    // 갱신은 DOM 노드를 만든다 — 문서가 없으면(테스트 해체 이후에 늦게 정착한 턴 등) 그릴
    // 대상이 없다. 이 지점은 턴 정산(finally) 안에서도 불리므로, 여기서 던지면 표시가 턴을 죽인다.
    if (typeof document === "undefined") return;
    contextMeter?.refresh();
  };

  // 옛 세션 경로의 세션 — 보이는 스레드의 것이다. 세션 안 닫힘은 만든 순간의 스레드를 붙잡는다.
  const ensureSession = (): AssistantSession => {
    const thread = viewed;
    const controller = thread.controller;
    if (!controller.session) {
      backupProjectSnapshot();
      const priorTranscript = thread.pendingPriorTranscript;
      thread.pendingPriorTranscript = null;
      // 세션 시작 시간을 성능 항목으로 남긴다(«oprn:assistant-session-create») — 첫 세션이 느리다는 신고(#5188)를 실제 앱에서 잰다.
      const sessionStartedAt = performance.now();
      controller.session = new AssistantSession(store.getCurrent(), {
        checkpoint: { conversationId: thread.id, projectId: store.getProjectIdentity().id, projectContextKey: scopeOf(thread) },
        config: resolveSurfaceAiConfig("chat"),
        prepareProjectWiki: input => createProjectWikiCoordinator({
          getConfig: () => resolveSurfaceAiConfig("chat"),
          status: (text) => { if (!disposed && !input.signal?.aborted) setStatusFor(thread, text); },
        }).prepare(input),
        // 턴 시작에 사용자 발화를 모델이 한 번 읽어 의도(수정/생성·실내/야외·시설·되묻기·계획·툴)를 선언한다.
        // 되묻기·플래너·툴 노출은 그 선언만 소비한다 — 문장 키워드 스캔은 없다(2026-09-03 의도 라우터 감사).
        declareIntent: createLlmIntentDeclarer(),
        ...(priorTranscript ? { priorTranscript } : {}),
        contextOptions: {
          currentMapId: editorState.get().currentMapId ?? undefined,
          // 프로젝트 한정 성향 조회 키. 전역 성향은 이 값과 무관하게 항상 붙는다.
          projectScopeKey: scopeOf(thread),
          getViewport: () => getEditorMapViewport(),
          // 맵 이동은 세션을 끊지 않지만 시스템 프롬프트는 톨려야 한다 — 고정 값이면
          // 타일 어휘·구조 키트·맵 요약이 세션 시작 맵에 머버 라이브 뷰포트와 어긋난다.
          getCurrentMapId: () => editorState.get().currentMapId ?? null,
          // 질문 카드에서 사용자가 승인한 칩셋 계열 — 실행기 계열 검사가 이 계열로의 변경을 통과시킨다.
          getApprovedTilesetFamilies: () => thread.approvedTilesetFamilies,
        },
        // 감사 항목에 남길 턴 상황의 선택 영역 — 컨텍스트 꼬리표와 같은 조건(활성 선택만).
        getTurnSelection: () => (selectionTaskActive ? mapContext().selection : null),
        // 자율 실행 드라이버(todo 2): 패널 세션은 플래그 autonomous 로 진입하고
        // pendingSends 큐를 peek 전용 훅으로 노출한다 — 드라이버가 대기 메시지를 보면
        // 자동 계속을 양보하고 이 드레인 루프가 메시지를 전달한다(사용자 우선, 이중 전송 불가).
        // 주입 시점에 pendingSends 가 아직 선언돼 있지 않아도 참조 시점엔 항상 존재한다(클로저).
        peekPendingUserMessage: () => thread.pendingSends[0]?.text ?? null,
        // 비전(BUG C): '보여줘' 툴 이미지를 렌더해 비전 모델에 전달한다(브라우저 전용).
        renderImages: renderToolImages,
        // 컨텍스트 모드 스코핑(§2.2): 활성 UI 상태에서 결정론으로 계산 — 턴마다 재평가된다.
        toolMode: computeAssistantToolMode,
      });
      performance.measure("oprn:assistant-session-create", { start: sessionStartedAt, end: performance.now() });
    }
    return controller.session;
  };

  const proposalApi = createProposalHost({
    proposalNoticeHost,
    controller: legacyController,
    appendBubble,
    setStatus: (text, record) => setStatusFor(legacyThread(), text, record),
    onApplied: (result) => {
      const selection = editorState.get().selection;
      const applied = proposalApi.lastAppliedProposalMessage;
      const before = peekPreviousProject(1);
      if (before && applied) {
        emitChangeCard({
          before,
          after: store.getCurrent(),
          mapId: result.mapId,
          title: proposalHumanSummaryLine(applied.calls) || result.summary,
          detail: result.summary,
          calls: applied.calls,
        });
      }
      publishAiApplyCompletion({
        mapId: result.mapId,
        selection: selection?.mapId === result.mapId ? selection : null,
        instruction: result.instruction,
        summary: result.summary,
      });
    },
    onProposalSettled: () => {
      // 검토 카드가 닫힌 뒤 — 자동 펼침이었다면 맵으로 화면을 되돌린다.
      if (!viewed.turnBusy) scheduleCollapseAfterAiWork();
    },
  });
  const noteNoChanges = proposalApi.noteNoChanges;
  const applyProposal = proposalApi.applyProposal;
  // pending/last-applied message state is owned by proposalApi (getters/setters).
  const setPendingProposalMessage = (value: typeof proposalApi.pendingProposalMessage) => {
    proposalApi.pendingProposalMessage = value;
  };
  const getLastAppliedProposalMessage = () => proposalApi.lastAppliedProposalMessage;
  const setLastAppliedProposalMessage = (value: typeof proposalApi.lastAppliedProposalMessage) => {
    proposalApi.lastAppliedProposalMessage = value;
  };

  const syncTeamStopHandler = (): void => {
    // requestTeamStop() 은 공용 팀 버스(source === "chat", teamBusOwner)를 멈추는 훅이다.
    // 동시 실행 중 다른 background 스레드를 보고 있더라도 #1(chat)의 멈춤이 #2(viewed)를 끊지 않게 teamBusOwner 를 우선한다.
    const target = teamBusOwner?.piRun ? teamBusOwner : (viewed.piRun ? viewed : null);
    setTeamStopHandler(target ? () => abortThreadTurn(target) : null);
  };

  /**
   * 스레드의 턴을 접는다 — 중단·세션 런 은퇴·대기 전송 버림·슬롯 풀기.
   * **프로젝트 전환과 패널 해제에서만** 부른다. 새 대화·이전 대화 열기는 보이는 스레드만 바꾸고 돌던 턴은 그대로 둔다.
   * (옛 세션 경로 턴만은 창 겉모양과 한 몸이라 그 스레드를 떠날 때 접힌다 — viewThread.)
   */
  const retireThreadTurn = (thread: AiThread): void => {
    cancelThreadTickets(thread, true);
    if (teamBusOwner === thread) teamBusOwner = null;
    thread.abort?.abort();
    thread.controller.session?.retireRun();
    if (thread === viewed) retireMaintenance();
    thread.abort = null;
    thread.piRun = null;
    activeSelectionRegionController = null;
    activeSelectionRegionKey = null;
    thread.pendingSends.length = 0;
    refreshQueueIndicator();
    setThreadBusy(thread, false);
    if (thread === legacyThread()) endTurnProgress();
    else finishWorkCard({ ok: true }, thread);
    thread.canvasProgress?.finish();
    thread.canvasProgress = null;
    syncTeamStopHandler();
    refreshAbortButton();
  };

  /** 보이는 스레드의 작업 스트림·만든 것 카드를 컴포저 위에 붙인다. 숨은 스레드의 것은 붙이지 않는다(그 스레드를 다시 볼 때 붙는다). */
  const mountTurnChrome = (thread: AiThread): void => {
    if (thread !== viewed) return;
    const bar = composerShell.commandBar;
    if (thread.liveStatus) bar.before(thread.liveStatus.root);
    if (thread.creationFeed) (thread.liveStatus?.root ?? bar).before(thread.creationFeed.root);
  };

  let clearDeferredProposal: () => void = () => {};
  let threadViewGeneration = 0;

  /**
   * 보이는 스레드를 바꾼다 — 보여 주기만 바꾼다. 숨는 스레드의 Pi 턴은 계속 돌고 말풍선은 그 스레드 로그에 쌓인다.
   * 로그 자리에 이 스레드의 로그를 끼우고, 창 겉모양(상태 글·중단 단추·작업 스트림·종료 4축·사용량·data-ai-conversation-id)을 이 스레드로 맞춘다.
   */
  const viewThread = (thread: AiThread): void => {
    threadViewGeneration += 1;
    if (!threads.has(thread.id)) threads.set(thread.id, thread);
    const prev = viewed;
    if (thread === prev) return;
    // 옛 세션 경로 턴은 창 겉모양(진행 줄·계획 표면·제안 카드)과 한 몸이라 스레드를 따라가지 못한다 — 예전처럼 접는다.
    // (옛 러너가 스스로 다시 보낸 재시도 턴은 runLegacyTurn 을 거치지 않는다 — 진행 줄(runningProgress)로 알아본다.)
    if (prev.legacyTurn || (legacyOwner === null && runningProgress !== null)) retireThreadTurn(prev);
    // 쉬는 스레드의 세션은 걷는다(예전 대화 전환과 같다 — 감사 항목은 기록으로 옮기고 캔버스 미리보기·청사진을 치운다).
    // 도는 Pi 턴의 스레드는 건드리지 않는다 — 그 턴의 캔버스 표시는 그 턴 것이다.
    if (!prev.turnBusy) dropSession(prev.controller, getPendingRegionApply());
    retireMaintenance();
    clearWorkPlanSurface(); // 스레드 전환 — 다른 대화의 할 일 목록이 남으면 안 된다(스테일 상태 방지).
    // 제안 알림은 옛 세션의 초안에 매인다 — 세션을 걷으면 적용할 초안도 없다(예전 대화 전환과 같다).
    clearDeferredProposal();
    setPendingProposalMessage(null);
    setLastAppliedProposalMessage(null);
    proposalNoticeHost.replaceChildren();
    studioToolLines.length = 0;
    lastStudioChange = null;
    studioShell?.setToolLines(studioToolLines);
    studioShell?.setChangePreview(null);
    studioShell?.setWorkPlan(null, false);
    prev.liveStatus?.root.remove();
    prev.creationFeed?.root.remove();
    if (prev.log.parentElement) prev.log.replaceWith(thread.log);
    thread.log.closest(".ai-chat-panel")?.classList.toggle(
      "has-running-work",
      Boolean(thread.log.querySelector('.ai-work-inline[data-state="running"]')),
    );
    if (prev.scroll.notice.parentElement) prev.scroll.notice.replaceWith(thread.scroll.notice);
    viewed = thread;
    if (thread.scroll.following()) followConversationLog(thread.log);
    // 아무것도 남기지 않은 빈 스레드는 버린다 — 「새 대화」를 거듭 눌러도 빈 스레드가 쌓이지 않게.
    // 단, 프로젝트 상주 리드 스레드는 비어 있어도 항상 유지한다.
    if (prev !== leadThread && isBlankIdleThread(prev) && threads.get(prev.id) === prev) {
      prev.scroll.dispose();
      threads.delete(prev.id);
    }
    mountTurnChrome(thread);
    syncViewedCanvasProgress();
    if (!collapsed && !isBlankIdleThread(thread)) {
      void markThreadSeen(scopeOf(thread), thread.id, now());
    }
    // 세션을 걷은 스레드로 돌아오면 다음 세션이 지난 대화를 알아야 한다(복원과 같은 기록 주입).
    if (!thread.controller.session && thread.pendingPriorTranscript === null && thread.controller.auditHistory.length > 0) {
      thread.pendingPriorTranscript = serializeAuditTranscript(thread.controller.auditHistory) || null;
    }
    // 팀 데크의 「중지」 는 보이는 스레드(없으면 팀 버스 주인)의 Pi 턴을 멈춘다.
    syncTeamStopHandler();
    setStatusFor(thread, thread.lastStatus, false);
    refreshRunOutcome();
    paintConversationSpend();
    refreshQueueIndicator();
    refreshAbortButton();
    refreshExportButton();
    syncGlassIdle();
    syncConversationState();
    refreshComposerPlaceholderHook();
    refreshContextMeter();
    refreshInboxHook();
  };

  /** 저장된 대화 한 건을 스레드 로그에 그린다 — 기록에서 새로 만든 스레드에만 부른다. */
  const paintRecordIntoThread = (thread: AiThread, record: ConversationRecord, announce: boolean): void => {
    // 화면만 복원하면 사용자는 이어졌다고 믿고 모델은 아무것도 모른다 — 다음 세션에 기록 요약을
    // 함께 밀어 넣어 "이어가기"를 모델 쪽에서도 참으로 만든다.
    thread.pendingPriorTranscript = serializeAuditTranscript(record.entries) || null;
    thread.logHost.renderConversationEntries(record.entries);
    const lastAssistant = [...record.entries].reverse().find((entry) => entry.kind === "assistant" && entry.text.trim());
    if (lastAssistant?.kind === "assistant") renderQuickReplies(lastAssistant.text, thread);
    if (announce) thread.logHost.appendBubble("system", "이전 대화를 열었습니다.");
    const interrupted = interruptedPiRun(record.entries);
    if (interrupted !== null) {
      // 앱이 실행 도중 꺼졌다. 부팅 때 저절로 다시 보내지 않는다(아래 restoreLatestForBoot 주석) — 사용자가 고른다.
      clearRecovery(thread);
      // 이어 하기(#5239): 단일 실행은 프로젝트에 실린 진행 기록(assistantTodo.memory.resume)으로, 팀 실행은 표지의 끝난 맵 배정으로 남은 일만 잇는다.
      // 끝난 맵은 지금 프로젝트에 있는 것만 센다 — 표지가 자동 저장보다 먼저 저장됐을 수 있다.
      const journal = interrupted.journal;
      const current = store.getCurrent();
      const applied = journal ? appliedByInterruptedRun(journal, readResumeMemory(current.assistantTodo)) : 0;
      const doneMapIds = (journal?.doneMaps ?? []).filter((id) => current.maps[id]);
      const done = applied + doneMapIds.length;
      const notice = el("div", { class: "ai-retry-row", dataset: { testid: "ai-run-recovery", state: "interrupted", applied: String(applied), doneMaps: String(doneMapIds.length) },
        children: [el("span", { text: done > 0
          ? `앱이 꺼져 이 실행이 중단됐습니다. ${doneMapIds.length ? `끝난 맵 ${doneMapIds.length}개` : `적용된 단계 ${applied}개`}는 프로젝트에 남아 있고, 이어 하기는 남은 일만 합니다.`
          : "앱이 꺼져 이 실행이 중단됐습니다. 이미 적용된 단계는 프로젝트에 남아 있습니다." })] });
      // 단추는 이 스레드 로그에 있다 — 누를 수 있으면 보이는 중이고, 보내기는 보이는 스레드로 간다.
      if (journal) {
        const sendResume = (): void => {
          if (thread !== viewed) return;
          clearRecovery(thread);
          const text = resumeTaskText(journal, applied, doneMapIds.map((id) => `${current.maps[id]?.name?.trim() || id}(${id})`));
          thread.pendingResume = { from: journal.key, task: text.trim(), doneMapIds };
          input.value = text; input.dispatchEvent(new Event("input")); void send();
        };
        notice.append(el("button", { class: "ai-assistant-action is-primary", text: "이어 하기", attrs: { type: "button" }, dataset: { testid: "ai-run-resume" },
          on: { click: () => { void resumeOnOriginalProvider(journal, notice, sendResume); } } }));
      }
      notice.append(el("button", { class: "ai-assistant-action", text: "다시 보내기", attrs: { type: "button" }, dataset: { testid: "ai-run-resend" },
        on: { click: () => { if (thread !== viewed) return; clearRecovery(thread); input.value = interrupted.request; input.dispatchEvent(new Event("input")); void send(); } } }));
      thread.recoveryNotice = notice;
      thread.log.append(notice);
      followConversationLog(thread.log);
    } else {
      void panelPendingWork.track(loadConversationCheckpoint(thread));
    }
  };
  /** 저장된 대화에서 스레드를 만든다(로그까지 그린다). 범위는 기록의 것, 없으면 지금 프로젝트의 것. */
  const threadFromRecord = (record: ConversationRecord, announce: boolean): AiThread => {
    const index = isConversationMapIndex(record.mapIndex) ? record.mapIndex : undefined;
    const role = storedThreadRole(index) ?? "worker";
    const stored = storedHomeMapId(index);
    const decided = role === "lead" ? null : (stored !== undefined ? stored : decidedThreadHomeMapId(record.entries));
    const changedRegions = storedChangedRegions(index) ?? extractStructuredChangedRegions(record.entries);
    const databaseTarget = storedDatabaseTarget(index) ?? extractDatabaseTargetFromEntries(record.entries) ?? null;
    const thread = newThread({
      id: record.id,
      scope: record.projectContextKey ?? conversationScopeKey(store.getProjectIdentity(), store.getCurrent()),
      homeMapId: decided ?? null,
      homeDecided: role === "lead" || decided !== undefined,
      role,
      customTitle: storedCustomTitle(index) ?? null,
      ...(changedRegions ? { changedRegions } : {}),
      databaseTarget,
      entries: record.entries,
    });
    paintRecordIntoThread(thread, record, announce);
    return thread;
  };

  /**
   * 저장된 대화를 연다 — 이미 들고 있는 스레드면 그것을(숨은 동안 쌓인 말풍선 그대로), 아니면 기록에서 새로 만들어 본다.
   * 돌던 턴은 접지 않는다. `auto` 는 부팅 복원이다(빈 시작 스레드를 갈아 끼운다 — viewThread 가 빈 스레드를 버린다).
   */
  const restoreConversationRecord = (record: ConversationRecord, source: "auto" | "manual"): void => {
    // 보던 대화를 먼저 보관한다 — 도는 턴의 꼬리(사용자 말·«실행 중» 표지)도 함께.
    if (source === "manual") persistThread(viewed);
    const existing = threads.get(record.id);
    const thread = existing ?? threadFromRecord(record, source === "manual");
    viewThread(thread);
    if (source === "manual" || !collapsed) {
      void markThreadSeen(scopeOf(thread), thread.id, Math.max(now(), record.savedAt));
    }
    if (!existing) setStatusFor(thread, source === "manual" ? "이전 대화" : "대화 복원됨");
  };

  let paintConversationSpend = (): void => {};

  /**
   * 프로젝트 전환 — 모든 스레드의 턴을 접고, 닫히는 대화를 **자기 프로젝트 키**로 보관한 뒤 스레드를 비우고
   * 새 프로젝트 범위의 스레드 하나를 본다.
   *
   * `resumeTarget`: 전환 직후 이어받을 대화(있으면). 왜 인자로 받는가: 예전에는 리셋이 무조건 새 id 를 발급하고
   * 시작 화면을 깔고 `newConversation` UI 이벤트를 남긴 다음 곧바로 복원이 그것을 부쉈다.
   * 버려질 id·시작 화면은 낭비고, **이어받은 전환이 새 대화로 기록되는 것은 거짓 계측**이다 —
   * 「대화가 사라졌다」 신고를 가르는 증거가 그 이벤트다(openwiki/editor-observability.md).
   *
   * 반환값은 "버릴 이야기가 있었는가" 다 — 호출자가 안내 문구를 정한다. 이 함수는 안내(toast)를 하지 않는다.
   */
  let hydrateAbort: AbortController | null = null;
  const cancelConversationRecovery = (): void => {
    hydrateAbort?.abort();
    hydrateAbort = null;
  };
  const resetConversationState = (
    reason: "project-switch",
    resumeTarget: ConversationRecord | null = null,
    resumeLeadTarget: ConversationRecord | null = null,
  ): boolean => {
    cancelConversationRecovery();
    closeAiAuthoringModal();
    clearPromptInspection();
    clearRecovery();
    const all = [...new Set([...threads.values(), viewed])];
    // 버릴 것이 있었는지를 보관 전에 재다 — 부팅 지연 로드도 프로젝트 전환으로 보이므로,
    // 할 이야기가 없는 전환은 조용하게 재스코프만 한다.
    const discardedEntries = all.reduce((count, thread) => count + threadEntriesWithPending(thread).length, 0);
    const hadConversation = discardedEntries > 0;
    // 전환은 도는 턴을 모두 포기한다 — 그 사실과 버린 칸 수를 남긴다. 「대화가 사라졌다」는
    // 신고가 전환인지 다른 결함인지 가르는 유일한 증거다.
    recordAiUiEvent({
      surface: "panel",
      action: AI_UI_ACTIONS.newConversation,
      detail: {
        reason,
        discardedEntries,
        abortedTurn: all.some((thread) => thread.turnBusy),
        droppedQueue: all.reduce((count, thread) => count + thread.pendingSends.length, 0),
        resumed: resumeTarget !== null || resumeLeadTarget !== null,
      },
    });
    // 먼저 ownership을 끊고 abort한 뒤 큐를 버린다. 늦은 finally는 시작 당시 붙잡은 스레드와 감사 항목에만 저장한다.
    for (const thread of all) {
      retireThreadTurn(thread);
      persistThread(thread);
      thread.scroll.dispose();
      thread.creationFeedRelease?.();
      thread.creationFeedRelease = null;
    }
    threads.clear();
    leadOrchestrator.reset();
    const nextIdentity = store.getProjectIdentity();
    projectIdentityId = nextIdentity.id;
    const nextScope = conversationScopeKey(nextIdentity, store.getCurrent());
    aiThreadList().setScope(nextScope);
    void panelPendingWork.track(ensureThreadSeenScope(nextScope));
    // 새 프로젝트의 상주 리드 스레드를 복원하거나 생성한다(워커 스레드가 더 최근이어도 리드 기록을 잃지 않는다).
    const leadRecord = resumeLeadTarget
      ?? (resumeTarget && storedThreadRole(isConversationMapIndex(resumeTarget.mapIndex) ? resumeTarget.mapIndex : undefined) === "lead" ? resumeTarget : null);
    const hydratedLead = leadRecord
      ? threadFromRecord({ ...leadRecord, projectContextKey: leadRecord.projectContextKey ?? nextScope }, false)
      : newThread({ id: genId("conv"), scope: nextScope, homeMapId: null, homeDecided: true, role: "lead" });
    hydratedLead.role = "lead";
    hydratedLead.homeMapId = null;
    hydratedLead.homeDecided = true;
    leadThread = hydratedLead;
    const resumedThread = resumeTarget && resumeTarget.id !== hydratedLead.id
      ? threadFromRecord({ ...resumeTarget, projectContextKey: resumeTarget.projectContextKey ?? nextScope }, false)
      : hydratedLead;
    viewThread(resumedThread);
    // 이어받는 전환은 시작 화면을 깔지 않는다 — 복원된 대화가 그 자리를 채운다(깜빡임 제거).
    if (!resumeTarget && !leadRecord) ensureStartScreen();
    setStatus(resumeTarget || leadRecord ? "대화 복원됨" : "새 프로젝트 — 새 대화");
    return hadConversation;
  };

  /**
   * 지정한 집 맵(`null` = 게임 전체)에서 새 스레드를 시작한다 — 왼쪽 「＋ 새로 시키기」·맵 줄 클릭·불일치 줄 단추가 부른다.
   * 보이는 스레드가 이미 그 집 맵으로 확정된 빈 스레드면 새로 만들지 않고 그대로 둔다.
   */
  const startPanelThreadFor = (homeMapId: string | null, reveal = true): AiThread => {
    if (reveal) {
      workspace.showChat();
      restoreCollapsed();
    }
    closeAiAuthoringModal();
    clearPromptInspection();
    if (!isLeadThread(viewed) && isBlankIdleThread(viewed) && viewed.homeDecided && viewed.homeMapId === homeMapId) {
      threadViewGeneration += 1;
      refreshComposerPlaceholderHook();
      return viewed;
    }
    persistThread(viewed);
    const identity = store.getProjectIdentity();
    projectIdentityId = identity.id;
    const thread = newThread({
      id: genId("conv"),
      scope: conversationScopeKey(identity, store.getCurrent()),
      homeMapId,
      homeDecided: true,
      role: "worker",
    });
    viewThread(thread);
    ensureStartScreen();
    setStatus("새 대화");
    return thread;
  };

  /** 프로젝트 상주 리드 오케스트레이터 대화로 돌아간다(돌고 있는 워커 스레드는 유지). */
  const openLeadThread = (): AiThread => {
    workspace.showChat();
    restoreCollapsed();
    closeAiAuthoringModal();
    clearPromptInspection();
    if (!threads.has(leadThread.id)) {
      const identity = store.getProjectIdentity();
      leadThread = newThread({
        id: genId("conv"),
        scope: conversationScopeKey(identity, store.getCurrent()),
        homeMapId: null,
        homeDecided: true,
        role: "lead",
      });
    }
    if (viewed !== leadThread) {
      persistThread(viewed);
      viewThread(leadThread);
    } else {
      syncConversationState();
    }
    return leadThread;
  };
  openLeadThreadHook = openLeadThread;

  /** 스레드를 연다 — 메모리에 들고 있으면 즉시 바꾸고, 없으면 저장소에서 읽어 복원한다. 집 맵·바꾼 영역·자료집 항목도 함께 비춘다. */
  const openPanelThread = (id: string): Promise<void> => {
    if (disposed) return Promise.resolve();
    workspace.showChat();
    restoreCollapsed();
    const focusHome = (thread: AiThread): void => {
      const entries = threadEntriesWithPending(thread);
      if (thread.homeMapId && store.getCurrent().maps[thread.homeMapId]) {
        closeDatabaseModalLazyIfOpen();
        clearMapDissolveVeil();
        const region = thread.changedRegions[thread.homeMapId]
          ?? extractStructuredChangedRegions(entries)?.[thread.homeMapId];
        if (region) {
          focusEditorRegion(
            { mapId: thread.homeMapId, x: region.x, y: region.y, w: region.width, h: region.height },
            { highlight: true },
          );
        } else {
          selectEditorMap(thread.homeMapId);
        }
        return;
      }
      if (thread.homeDecided && thread.homeMapId === null) {
        const dbTarget = thread.databaseTarget ?? extractDatabaseTargetFromEntries(entries) ?? null;
        if (dbTarget) {
          if (dbTarget.collection && dbTarget.recordId) {
            setSelectedRecordId(dbTarget.collection as DatabaseCollection, dbTarget.recordId, { reveal: true });
          }
          openDatabaseModalLazy(dbTarget.tab as DatabaseTab);
        }
      }
    };
    const existing = threads.get(id);
    if (existing) {
      if (existing !== viewed) persistThread(viewed);
      viewThread(existing);
      void markThreadSeen(scopeOf(existing), existing.id, now());
      focusHome(existing);
      return Promise.resolve();
    }
    const capturedScope = scopeOf(viewed);
    const capturedIdentityId = projectIdentityId;
    const capturedGeneration = ++threadViewGeneration;
    return panelPendingWork.track((async () => {
      const record = (await loadConversationForScope(id, capturedScope)) ?? (await loadConversation(id));
      if (!record || disposed || projectIdentityId !== capturedIdentityId || capturedGeneration !== threadViewGeneration) return;
      if ((record.projectContextKey ?? null) !== capturedScope) return;
      restoreConversationRecord(record, "manual");
      focusHome(viewed);
    })());
  };
  const renamePanelThread = (id: string, nextTitle: string): Promise<boolean> => {
    const trimmed = nextTitle.trim().slice(0, 80);
    if (disposed || !trimmed) return Promise.resolve(false);
    const holder = threads.get(id);
    const scope = holder ? scopeOf(holder) : scopeOf(viewed);
    const applyHolderTitle = (): void => {
      if (!holder) return;
      holder.customTitle = trimmed;
      if (holder === viewed) {
        syncConversationState();
        refreshComposerPlaceholderHook();
      }
    };
    return panelPendingWork.track((async () => {
      const existing = await loadConversationForScope(id, scope);
      if (existing) {
        const renamed = await renameConversationForScope(id, scope, trimmed);
        if (!renamed.ok) return false;
        applyHolderTitle();
        if (!disposed) await aiThreadList().refresh();
        return true;
      }
      if (!holder) return false;
      applyHolderTitle();
      if (threadEntriesWithPending(holder).length > 0) {
        persistThread(holder);
        if (!disposed) await aiThreadList().refresh();
      }
      return true;
    })());
  };

  const deletePanelThread = (id: string): Promise<boolean> => {
    if (disposed) return Promise.resolve(false);
    const holder = threads.get(id);
    const scope = holder ? scopeOf(holder) : scopeOf(viewed);
    const wasViewed = viewed.id === id;
    recordAiUiEvent({
      surface: "panel",
      action: AI_UI_ACTIONS.conversationDelete,
      testid: "ai-thread-menu-delete",
      detail: { conversationId: id, wasCurrent: wasViewed, wholeConversation: true },
    });
    if (holder) {
      retireThreadTurn(holder);
      holder.scroll.dispose();
      holder.creationFeedRelease?.();
      holder.creationFeedRelease = null;
      threads.delete(id);
      if (wasViewed) {
        if (holder === leadThread) {
          const replacement = newThread({
            id: genId("conv"),
            scope,
            homeMapId: null,
            homeDecided: true,
            role: "lead",
          });
          leadThread = replacement;
          viewThread(replacement);
        } else {
          const project = store.getCurrent();
          const rawMapId = editorState.get().currentMapId;
          const homeMapId = rawMapId && project.maps[rawMapId] ? rawMapId : null;
          const replacement = newThread({
            id: genId("conv"),
            scope,
            homeMapId,
            homeDecided: homeMapId !== null,
            role: "worker",
          });
          viewThread(replacement);
        }
        ensureStartScreen();
        setStatus("새 대화");
      } else if (holder === leadThread) {
        leadThread = newThread({
          id: genId("conv"),
          scope,
          homeMapId: null,
          homeDecided: true,
          role: "lead",
        });
      }
    }
    return panelPendingWork.track((async () => {
      try {
        await deleteConversationForScope(id, scope);
        await forgetThreadSeen(scope, id);
        if (!disposed) await aiThreadList().refresh();
        return true;
      } catch (error) {
        console.warn("[aiConversation] 스레드 삭제 실패:", error);
        return false;
      }
    })());
  };

  activePanelThreads = {
    startThreadFor: startPanelThreadFor,
    openThread: openPanelThread,
    openLead: openLeadThread,
    renameThread: renamePanelThread,
    deleteThread: deletePanelThread,
  };
  openWorkerThreadHook = (threadId) => { void openPanelThread(threadId); };
  abortWorkerThreadHook = (threadId) => {
    const target = threads.get(threadId);
    if (target) abortThreadTurn(target);
  };
  triggerStartPanelThreadFor = (homeMapId) => { startPanelThreadFor(homeMapId); };

  /**
   * 새 대화 시작 — 컴포저의 ＋ 와 액션 메뉴가 공유하는 **유일한** 진입점.
   * 새 스레드를 만들어 본다. 보던 스레드의 턴은 계속 돌고, 그 결과는 그 스레드에 붙는다.
   *
   * 새 대화는 **사용자가 명시적으로 누를 때만** 생긴다. 프로젝트 전환은 이 경로를 쓰지 않는다
   * (adoptConversationForCurrentProject 참조) — 의식하지 않은 리셋이 곧 "새 세션 강요" 로 보인다.
   */
  const startNewConversation = (reason: "manual"): void => {
    workspace.showChat();
    closeAiAuthoringModal();
    clearPromptInspection();
    const prev = viewed;
    // 「대화가 사라졌다」 신고를 가르는 증거 — 이제 새 대화는 돌던 턴을 포기하지 않는다(keptTurn).
    recordAiUiEvent({
      surface: "panel",
      action: AI_UI_ACTIONS.newConversation,
      detail: { reason, discardedEntries: threadEntries(prev).length, abortedTurn: false, keptTurn: prev.turnBusy, droppedQueue: 0, resumed: false },
    });
    // 보던 대화를 먼저 보관한다 — 도는 턴이 있으면 그 턴의 사용자 말·«실행 중» 표지도 함께.
    persistThread(prev);
    const identity = store.getProjectIdentity();
    projectIdentityId = identity.id;
    const nextLead = newThread({ id: genId("conv"), scope: conversationScopeKey(identity, store.getCurrent()), homeMapId: null, homeDecided: true, role: "lead" });
    leadThread = nextLead;
    viewThread(nextLead);
    ensureStartScreen();
    setStatus("새 대화");
    toast("새 대화를 시작했습니다. 이전 대화는 기록에 저장됐습니다.", "ok");
  };

  /**
   * 프로젝트가 바뀌었을 때 — **새 세션을 강요하지 않고** 그 프로젝트의 마지막 대화를 이어받는다.
   *
   * 왜: 이전 프로젝트의 계획·제안·맵 좌표는 새 프로젝트에서 무의미하므로 대화를 갈아야 하는 것은
   * 맞다. 그런데 갈아 끼울 자리에 **빈 대화**를 넣던 것이 문제였다 — 부팅 지연 로드(로컬 신원 →
   * 원격 durable id)도 전환으로 보이므로, 방금 자동 복원한 대화가 부팅마다 다시 비워졌다.
   * 새 스코프의 저장본이 있으면 그것을 열고, 없을 때만 빈 대화로 남는다.
   */
  let adoptGeneration = 0;
  const adoptConversationForCurrentProject = async (): Promise<void> => {
    cancelConversationRecovery();
    // 새 스코프를 먼저 읽어 이어받을 대화를 정한다 — 리셋이 그 사실을 알아야 버릴 id·시작 화면·
    // 거짓 계측을 만들지 않는다. 리셋 자체는 여전히 **옛** scope/id 로 닫히는 대화를 보관한다.
    // 조회는 비동기(IndexedDB)다. 그 사이 또 전환됐으면 뒤의 전환이 처리한다 — 낡은 결과로 리셋하지 않는다.
    const generation = ++adoptGeneration;
    const nextScope = conversationScopeKey(store.getProjectIdentity(), store.getCurrent());
    const [resumedLead, resumed] = await Promise.all([
      loadLatestLeadConversationForScope(nextScope),
      loadLatestConversationForScope(nextScope),
    ]);
    if (disposed || generation !== adoptGeneration) return;
    const hadConversation = resetConversationState("project-switch", resumed, resumedLead);
    if (resumed || resumedLead) {
      // 부팅 지연 로드에서도 매번 뜨면 소음이다 — 정말 다른 대화를 밀어냈을 때만 알린다.
      if (hadConversation) toast("프로젝트를 바꿔 그 프로젝트의 이전 대화를 이어갑니다.", "ok");
      return;
    }
    if (hadConversation) {
      toast("프로젝트가 바뀌어 새 대화를 시작합니다. 이전 대화는 그 프로젝트 기록에 저장됐습니다.", "ok");
    }
  };

  // 명시적 원격 복구 — ⋯ 메뉴의 「서버에서 대화 기록 가져오기」가 부른다.
  const recoverConversationsFromRemote = (): void => {
    if (hydrateAbort) return;
    persistThread(viewed);
    const capturedScope = scopeOf(viewed);
    const capturedIdentityId = projectIdentityId;
    const controller = new AbortController();
    hydrateAbort = controller;
    const isCurrent = () =>
      !disposed
      && hydrateAbort === controller
      && projectIdentityId === capturedIdentityId
      && conversationScopeKey(store.getProjectIdentity(), store.getCurrent()) === capturedScope;
    setStatus("기록 가져오는 중…", false);
    void panelPendingWork.track((async () => {
      try {
        const result = await hydrateConversationArchive({
          projectContextKey: capturedScope,
          signal: controller.signal,
          isCurrent,
        });
        if (!isCurrent()) return;
        await aiThreadList().refresh();
        const summary = [
          result.rejected > 0 ? "가져오기 일부 누락" : "가져오기 완료",
          `가져옴 ${result.imported}`,
          `건너뜀 ${result.skipped}`,
          ...(result.rejected > 0 ? [`거부 ${result.rejected}`] : []),
        ].join(" · ");
        setStatus("대기", false);
        toast(summary, result.rejected > 0 ? "error" : "ok");
      } catch (error) {
        if (!isCurrent()) return;
        if (error instanceof Error && error.name === "AbortError") return;
        const message = error instanceof Error && error.message.trim() ? error.message : "서버 기록을 가져오지 못했습니다.";
        setStatus("대기", false);
        toast(message, "error");
      } finally {
        if (hydrateAbort === controller) hydrateAbort = null;
      }
    })());
  };

  // 수동 압축은 요약 LLM 콜 1회다 — 진행 중 턴과 겹치면 같은 messages 배열을 두 곳이 만진다.
  let compacting = false;
  let maintenance: RunOperation | null = null;
  const retireMaintenance = () => {
    maintenance?.retire();
    maintenance = null;
    compacting = false;
  };

  /**
   * 세션이 그 표면을 실제로 갖췄는지 보고 부른다.
   *
   * 왜 낙관적으로 부르지 않는가 (실측): 이 패널의 세션 슬롯에는 전체 AssistantSession 대신
   * 부분 대역이 들어오는 경로가 있다(브리지 테스트가 sendUserMessage 만 가진 객체를 꽂는다).
   * 게이지는 읽기 전용 표시인데, 없는 메서드를 부르면 그 예외가 턴 정산(finally)까지 타고
   * 올라가 **턴 자체를 죽인다** — 표시가 실행을 죽이는 방향은 절대 허용하지 않는다.
   */
  const sessionMethod = (name: string): boolean =>
    typeof (viewed.controller.session as unknown as Record<string, unknown> | null | undefined)?.[name] === "function";

  const readContextSnapshot = (): AiContextSnapshot => {
    const session = viewed.controller.session;
    return {
      usage: session && sessionMethod("getContextUsage") ? session.getContextUsage() : null,
      totals: session && sessionMethod("getUsageTotals") ? session.getUsageTotals() : EMPTY_SESSION_USAGE,
      summary: session && sessionMethod("getLatestCompactionSummary") ? session.getLatestCompactionSummary() : null,
      canUndoCompaction: session !== null && sessionMethod("canUndoCompaction") && session.canUndoCompaction(),
      busy: viewed.turnBusy || compacting,
    };
  };
  const compactContextNow = async (): Promise<void> => {
    const thread = viewed;
    const session = thread.controller.session;
    if (!session || !sessionMethod("compactNow")) {
      toast("압축할 대화가 없습니다.", "info");
      return;
    }
    if (thread.turnBusy || compacting) {
      toast("진행 중인 응답이 끝난 뒤 압축하세요", "info");
      return;
    }
    compacting = true;
    const operation = new RunOperation();
    maintenance = operation;
    const owns = () => !disposed && maintenance === operation && viewed === thread && thread.controller.session === session;
    setStatus("맥락 압축 중…");
    refreshContextMeter();
    try {
      const outcome = await session.compactNow((event) => {
        if (owns() && event.type === "status") setStatus(event.text);
      }, operation.signal);
      if (!owns()) return;
      if (outcome.kind === "done") {
        appendBubble(
          "system",
          `맥락을 압축했습니다: ${outcome.beforeTokens.toLocaleString()} → ${outcome.afterTokens.toLocaleString()} 토큰 (요약 1건으로 접음).`,
        );
        setStatus("압축 완료");
        toast("맥락을 압축했습니다.", "ok");
        // 압축은 클릭 사실만으로 결과를 모른다 — 얼마가 줄었는지가 이 액션의 전부다.
        recordAiUiEvent({
          surface: "context-panel",
          action: AI_UI_ACTIONS.contextCompact,
          testid: "ai-context-compact",
          detail: { kind: "done", beforeTokens: outcome.beforeTokens, afterTokens: outcome.afterTokens },
        });
      } else {
        appendBubble("system", `압축하지 않았습니다 — ${outcome.reason}`);
        setStatus("압축 건너뜀");
        recordAiUiEvent({
          surface: "context-panel",
          action: AI_UI_ACTIONS.contextCompact,
          testid: "ai-context-compact",
          detail: { kind: "skipped", reason: outcome.reason },
        });
      }
    } catch (error) {
      if (!owns()) { console.warn("[aiContext] Retired compaction settled", error); return; }
      appendBubble("system", `압축 실패: ${error instanceof Error ? error.message : String(error)}`);
      setStatus("압축 실패");
      recordAiUiEvent({
        surface: "context-panel",
        action: AI_UI_ACTIONS.contextCompact,
        testid: "ai-context-compact",
        detail: { kind: "error", error: error instanceof Error ? error.message : String(error) },
      });
    } finally {
      if (owns()) {
        retireMaintenance();
        refreshContextMeter();
        refreshExportButton();
      }
    }
  };

  const undoContextCompaction = (): void => {
    const session = viewed.controller.session;
    if (!session || !sessionMethod("undoLastCompaction") || viewed.turnBusy || compacting) return;
    const beforeTokens = sessionMethod("getContextUsage") ? (session.getContextUsage()?.contextTokens ?? null) : null;
    if (!session.undoLastCompaction()) {
      toast("되돌릴 압축이 없습니다.", "info");
      recordAiUiEvent({ surface: "context-panel", action: AI_UI_ACTIONS.contextCompactUndo, testid: "ai-context-compact-undo", disabled: true, detail: { kind: "nothing-to-undo" } });
      return;
    }
    appendBubble("system", "직전 압축을 되돌렸습니다. 요약 전 원문 대화로 돌아갔습니다.");
    setStatus("압축 되돌림");
    refreshContextMeter();
    recordAiUiEvent({
      surface: "context-panel",
      action: AI_UI_ACTIONS.contextCompactUndo,
      testid: "ai-context-compact-undo",
      detail: {
        kind: "done",
        beforeTokens,
        afterTokens: sessionMethod("getContextUsage") ? (session.getContextUsage()?.contextTokens ?? null) : null,
      },
    });
  };

  /**
   * 턴 되감기 — 이 지시 **직전** 상태로 대화와 프로젝트를 함께 되돌린다.
   *
   * 왜 둘을 같이 되돌리는가: 대화만 자르면 그 턴이 맵에 깔아 놓은 타일은 남는다. 사용자가 보는
   * "여기서 다시" 는 "그 시도를 없던 일로" 이므로 편집 기록 마커(mapEditHistory)도 같은 지점으로
   * 되감는다. 되돌릴 스냅샷이 없으면(그 턴이 아무것도 안 바꿨거나 링버퍼에서 밀려났으면)
   * 대화만 자르고 그 사실을 말한다 — 조용히 반쪽만 되감는 것이 가장 나쁘다.
   */
  const rewindToTurn = (turn: {
    readonly marker: number;
    readonly entries: readonly AuditEntry[];
    readonly text: string;
  }): void => {
    const thread = viewed;
    const controller = thread.controller;
    if (thread.turnBusy || compacting) {
      toast("진행 중인 응답이 끝난 뒤 되감으세요", "info");
      // 거절도 남긴다. 실측(2026-08-30 진단 스펙)에서 이 경로가 조용해서, 되감기 버튼을 눌렀는데
      // 위임 수집의 `click:ai-turn-rewind` 만 있고 의미 이벤트가 없는 «반쪽 기록» 이 나왔다.
      recordAiUiEvent({
        surface: "panel",
        action: AI_UI_ACTIONS.turnRewind,
        testid: "ai-turn-rewind",
        disabled: true,
        detail: { reason: thread.turnBusy ? "turn-busy" : "compacting" },
      });
      return;
    }
    const historyDepthBefore = getMapEditHistoryDepth();
    const reverted = revertToHistoryMarker(turn.marker);
    const entriesBefore = [...controller.auditHistory, ...(controller.session?.getAuditEntries() ?? [])].length;
    // 클릭 사실만으로는 «실제로 되돌아갔는지» 를 알 수 없다 — 되돌린 스냅샷 수와 대화 절단
    // 위치를 함께 남긴다. 되돌릴 기록이 없어 대화만 잘린 경우(revertedSnapshots 0)가 특히 중요하다.
    recordAiUiEvent({
      surface: "panel",
      action: AI_UI_ACTIONS.turnRewind,
      testid: "ai-turn-rewind",
      detail: {
        reverted,
        revertedSnapshots: Math.max(0, historyDepthBefore - getMapEditHistoryDepth()),
        entriesBefore,
        entriesAfter: turn.entries.length,
      },
    });
    dropSession(controller);
    clearWorkPlanSurface();
    // 잘린 대화도 모델에게는 이어져야 한다 — 남긴 앞부분을 다음 세션에 다시 주입한다.
    thread.pendingPriorTranscript = serializeAuditTranscript(turn.entries) || null;
    controller.auditHistory = [...turn.entries];
    setPendingProposalMessage(null);
    setLastAppliedProposalMessage(null);
    proposalNoticeHost.replaceChildren();
    thread.pendingQuestion = false;
    retireMaintenance();
    thread.log.replaceChildren();
    thread.startScreen = null;
    thread.logHost.closeToolActivity();
    thread.logHost.renderConversationEntries(turn.entries);
    thread.logHost.appendBubble(
      "system",
      reverted
        ? "이 지시 직전으로 되감았습니다. 그 뒤의 편집은 되돌렸고 지시는 입력창에 돌려놨습니다."
        : "이 지시 직전으로 대화를 되감았습니다. 되돌릴 편집 기록은 남아 있지 않았습니다.",
    );
    setStatus("되감음");
    input.value = turn.text;
    input.focus?.();
    syncGlassIdle();
    refreshExportButton();
    syncConversationState();
    persistConversation();
    refreshContextMeter();
  };

  /**
   * 사용자 버블에 「여기서 다시」를 붙인다. 마커와 앞부분 기록은 **버블을 만드는 순간**(=이 턴이
   * 아무것도 하기 전)에 캡처해야 한다 — 클릭 시점에 다시 읽으면 이미 이 턴의 결과가 섞여 있다.
   */
  const attachRewindAffordance = (bubble: HTMLElement, text: string): void => {
    const marker = getMapEditHistoryMarker();
    const entries = threadEntries(legacyThread());
    const button = el("button", {
      class: "ai-assistant-action ai-turn-rewind",
      text: "여기서 다시",
      attrs: {
        type: "button",
        title: "이 지시 이후의 대화와 편집을 되돌리고 지시를 입력창에 돌려놓습니다",
      },
      dataset: { testid: "ai-turn-rewind" },
      on: { click: () => rewindToTurn({ marker, entries, text }) },
    });
    bubble.append(el("div", { class: "ai-retry-row ai-turn-rewind-row", children: [button] }));
  };

  // Choices stay in the transcript as text, never promoted to preset-like buttons.
  // Preserve the question engagement lock so a pending answer does not auto-collapse.
  const renderQuickReplies = (assistantText: string, thread: AiThread = legacyThread()): void => {
    thread.pendingQuestion = parseQuickReplies(assistantText).length > 0;
  };

  let selectionTaskActive = false;
  let selectionActionChipsDismissed = false;
  let dismissedSelectionKey: string | null = null;
  const currentSelectionForRegionTask = ():
    | { readonly mapId: string; readonly region: { readonly x: number; readonly y: number; readonly width: number; readonly height: number } }
    | null => {
    if (!selectionTaskActive) return null;
    // 스튜디오는 맵 화면이 아니다 — 맵에서 잡은 선택이 스튜디오 지시에 범위로 따라가지 않는다(C-59).
    // (`studio` 변수는 이 함수보다 아래에서 선언된다 — 조립 중 호출에서 TDZ 를 피하려고 body 클래스를 읽는다.)
    if (typeof document !== "undefined" && document.body?.classList.contains("ai-studio-open")) return null;
    const state = editorState.get();
    const project = store.getCurrent();
    const mapId = state.currentMapId ?? project.startMapId ?? null;
    const selection = state.selection;
    if (!mapId || !selection || selection.mapId !== mapId || !project.maps[selection.mapId]) return null;
    return {
      mapId: selection.mapId,
      region: { x: selection.x, y: selection.y, width: selection.width, height: selection.height },
    };
  };

  // 사용자 메시지에 현재 맵/선택 영역을 자동 첨부한다 — "여기에 지어줘"의 '여기'를
  // 모델이 좌표로 받는다(공간 산파법의 짝: 사용자가 영역을 지정하면 그게 곧 답).
  const contextFooter = (scopeMapId?: string): string => {
    const ctx = mapContext();
    const parts = [`현재 맵: ${ctx.mapName ?? "없음"}${ctx.mapId ? ` (${ctx.mapId})` : ""}`];
    // 재료 라벨 예시는 현재 맵 타일셋의 사실이다 — 빠지면 모델이 그룹 id 를 재료로 쓰는 실수로 돌아간다.
    const tileset = tilesetForTurn(scopeMapId);
    if (tileset) parts.push(formatMaterialLabelHint(tileset).replace(/^- /, ""));
    // 상자 보상은 현재 맵의 진행도로 정한다 — 바로 깔기와 같은 기준(mapPlacementContext).
    const placement = ctx.mapId ? buildMapPlacementContext(store.getCurrent(), ctx.mapId) : null;
    if (placement) parts.push(formatChestRewardHint(placement));
    // 선택 영역은 '현재 맵의 것'이고 맵 범위 안에 있을 때만 첨부한다.
    // 맵을 전환해도 남아 있던 이전 맵의 선택(예: 10×10 맵에 (11,9))이 모델에 새 좌표로 오인되던 문제(BUG F) 방지.
    const sel = ctx.selection;
    if (selectionTaskActive && sel && sel.mapId === ctx.mapId) {
      const map = ctx.mapId ? store.getCurrent().maps[ctx.mapId] : undefined;
      const inBounds = !map || (sel.x >= 0 && sel.y >= 0 && sel.x < map.width && sel.y < map.height);
      if (inBounds) parts.push(`사용자 선택 영역: (${sel.x},${sel.y}) ${sel.width}×${sel.height}`);
      if (inBounds && map) parts.push(formatSelectionTerrain(map, sel));
    }
    // 컴포저 모드(제안서 D4·§06). 강제는 세션이 한다(sendUserMessage 옵션 composerMode — 쓰기 툴 미노출·
    // 거부, 계획만 수립). 여기 한 절은 모델이 상황을 알게 하는 안내일 뿐이다. 지시(기본)는 덧붙이지 않는다 —
    // 기계 텍스트가 사용자 채널에 실리던 「도구 규칙」 사고(2026-09-03 의도 라우터 감사)를 되풀이하지 않기 위해.
    const autonomy = currentAutonomy();
    if (autonomy.readOnly) parts.push("모드: 읽기 전용 — 변경 도구는 제공되지 않는다. 조회 도구로만 답한다");
    else if (autonomy.planOnly) parts.push("모드: 확인 — 이 턴은 계획만 세운다. 사용자가 「계속」이라고 하면 실행한다");
    return `[컨텍스트] ${parts.join(" · ")}`;
  };

  // AI busy 중 입력 큐(도그푸딩 결함 ⑨): 처리 중 들어온 메시지는 동시 실행(레이스) 대신
  // 큐에 쌓고 "기다리는 메시지 N개"로 표시한 뒤, 현재 턴이 끝나면 순서대로 전송한다. 큐는 스레드마다 있다(thread.pendingSends).
  const queueIndicator = el("div", { class: "ai-pending-queue", dataset: { testid: "ai-pending-queue" } });
  queueIndicator.hidden = true;
  const refreshQueueIndicator = (): void => {
    const count = viewed.pendingSends.length;
    queueIndicator.hidden = count === 0;
    queueIndicator.textContent = count > 0 ? `기다리는 메시지 ${count}개` : "";
  };
  const drainPendingSends = (thread: AiThread = legacyThread()): void => {
    if (disposed || threads.get(thread.id) !== thread || thread.turnBusy) return;
    const next = thread.pendingSends.shift();
    refreshQueueIndicator();
    if (!next) return;
    if (next.kind === "pi") {
      void dispatchPiSend(thread, {
        text: next.text,
        ...(next.closedDecisionNote ? { closedDecisionNote: next.closedDecisionNote } : {}),
        handoff: next.handoff ?? null,
        selection: next.selection ?? null,
      });
      return;
    }
    const project = store.getCurrent();
    const runMapId = thread.homeDecided
      ? (thread.homeMapId && project.maps[thread.homeMapId] ? thread.homeMapId : null)
      : (editorState.get().currentMapId ?? null);
    void plainPiTurn(next.text, { thread, mapId: runMapId }).then(({ command, plan, questionPromoted, initialToolNames, intentNote, timing }) =>
      runPiTurn(command, next.displayAs ?? next.text, plan, { thread, questionPromoted, initialToolNames, intentNote, timing, runMapId }));
  };

  // ── 할 일 목록 표면(작업 계획 체크리스트) ─────────────────────────────────
  // 수명은 **계획**에 묶인다 — 런이 아니다(2026-09-03). 예전에는 자율 런 동안만 살고 턴이 끝나면 걷혔는데,
  // 그러면 사용자는 조수가 뭐를 했고 뭐가 남았는지 읽을 틈이 없고 chat 모드에서는 아예 보지 못했다.
  // 지금은: 턴이 시작하면 세션의 미완료 계획을 이어받고(끝난 계획은 버린다), work_plan 이벤트마다 항목에 체크가 붙고,
  // Live chrome ends with its owner turn; the session retains the plan and audit history.
  // 마일스톤 피드(milestone_applied/proposal_paused)와 예산(used/48)은
  // 자율 런에만 있고 「자세히」 서랍에 든다. active 인 동안은 패널 자동 접기(AUTO_COLLAPSE_AFTER_AI_MS)를 막는다.
  let workPlanSurfaceState: { active: boolean; stoppedReason?: string; plan: WorkPlan | null; budget: AutonomousRunBudget | null } | null = null;
  let workPlanSurface: HTMLElement | null = null;
  let workPlanFeedHost: HTMLElement | null = null;
  // 진행 중 항목 아래 보이는 현재 툴 라벨 — tool_started 마다 그 줄만 갈아 끼운다(체크리스트 전체 재렌더 금지 — 툴콜은 수백 번 온다).
  let workPlanActivity = "";
  const removeWorkPlanSurfaceDom = (): void => {
    workPlanSurface?.remove();
    workPlanSurface = null;
    workPlanFeedHost = null;
    panel.classList.remove("is-autonomous-run");
  };
  /** 대화 경계 — 목록을 완전히 걷는다(새 대화·전환·되감기·해제). */
  const clearWorkPlanSurface = (): void => {
    outcomeSlot.replaceChildren();
    stickyChecklist.update(null);
    workPlanSurfaceState = null;
    workPlanActivity = "";
    closeWorkPlanBook();
    removeWorkPlanSurfaceDom();
    studioShell?.setWorkPlan(null, false);
  };
  /**
   * 턴 시작 — 세션이 들고 있는 미완료 계획은 이어받고(사용자 「계속」·중간 지시), 끝난 계획은 버린다.
   * 예산은 자율 진입에만 세운다(드라이버가 이어 보내는 턴 수). 새 계획은 work_plan 이벤트로 들어온다.
   * 다이얼 명시 시 예산 total 은 레벨 cap — 미지정 config 는 종래 48 그대로.
   */
  const runBudgetTotal = (): number => {
    const raw = loadAiConfig().autonomyLevel;
    return isAutonomyLevel(raw) ? Math.min(resolveAutonomy(raw).budgetCap, AGENT_RUN_MAX_TOTAL_STEPS) : AGENT_RUN_MAX_TOTAL_STEPS;
  };
  const beginWorkPlanTurn = (opts: { readonly autonomous: boolean; readonly carriedPlan: WorkPlan | null }): void => {
    outcomeSlot.replaceChildren();
    stickyChecklist.setBusy(true);
    const carried = opts.carriedPlan && !isWorkPlanComplete(opts.carriedPlan) ? opts.carriedPlan : null;
    workPlanSurfaceState = {
      active: true,
      plan: carried,
      budget: opts.autonomous ? { used: 0, total: runBudgetTotal(), exhausted: false } : null,
    };
    workPlanActivity = "";
    removeWorkPlanSurfaceDom();
    if (carried) refreshWorkPlanSurface();
    else studioShell?.setWorkPlan(null, false);
  };
  /** End live chrome, retaining plan/budget state for history and continuation. */
  const settleWorkPlanTurn = (): void => {
    refreshRunOutcome();
    stickyChecklist.setBusy(false);
    stickyChecklist.setActivity("");
    const focused = document.activeElement;
    const restoreComposerFocus = workPlanSurface?.contains(focused)
      || document.querySelector("[data-testid='ai-plan-book-overlay']")?.contains(focused);
    if (workPlanSurfaceState) workPlanSurfaceState.active = false;
    workPlanActivity = "";
    closeWorkPlanBook();
    removeWorkPlanSurfaceDom();
    studioShell?.setWorkPlan(null, false);
    if (restoreComposerFocus) input.focus();
  };
  const ensureWorkPlanSurface = (): HTMLElement => {
    if (!workPlanSurface) {
      workPlanFeedHost = el("div", { class: "ai-autonomous-feed", dataset: { testid: "ai-autonomous-feed" } });
      workPlanSurface = el("div", {
        class: "ai-autonomous-run-surface",
        dataset: { testid: "ai-autonomous-run-surface" },
      });
      // 대화 본문 선두가 아니라 컴포저 바로 위 outcomeSlot 로 옮긴다(2026-09-21) —
      // 대화를 시작하면 첫 답변 위에 목록이 얹혀 스크롤 공간을 통째로 먹던 결함.
      outcomeSlot.prepend(workPlanSurface);
    }
    panel.classList.add("is-autonomous-run");
    return workPlanSurface;
  };
  const bookInput = (): {
    plan: WorkPlan;
    active: boolean;
    activity: string;
    onStop: () => void;
  } | null => {
    const state = workPlanSurfaceState;
    if (!state?.plan) return null;
    return {
      plan: state.plan,
      active: state.active,
      activity: workPlanActivity,
      onStop: () => abortActiveTurn(),
    };
  };
  const openPlanBook = (): void => {
    const input = bookInput();
    if (!input) return;
    openWorkPlanBook(input);
  };
  // 계획 도착 시마다 앞면과(열려 있으면) 책 모달을 갱신한다.
  // 앞면은 접힌 상태가 기본 — 머리 버튼(드롭다운)을 눌러야 목록이 펼쳐진다.
  const refreshWorkPlanSurface = (): void => {
    if (!workPlanSurfaceState?.active || !workPlanSurfaceState.plan) return;
    const surface = ensureWorkPlanSurface();
    const checklist = renderWorkPlanChecklist(workPlanSurfaceState.plan, {
      active: workPlanSurfaceState.active,
      stoppedReason: workPlanSurfaceState.stoppedReason,
      budget: workPlanSurfaceState.budget ?? undefined,
      activity: workPlanActivity,
      onStop: () => abortActiveTurn(),
      onOpenBook: openPlanBook,
    });
    checklist.querySelector<HTMLElement>("[data-testid='ai-run-details']")?.append(workPlanFeedHost!);
    surface.replaceChildren(checklist);
    studioShell?.setWorkPlan(workPlanSurfaceState.plan, workPlanSurfaceState.active);
    const input = bookInput();
    if (input) updateWorkPlanBook(input);
  };
  /** work_plan 이벤트 — 어느 모드의 턴이든 계획이 오면 보인다. 턴 밖에서 오면(소유권 없는 늦은 이벤트) 무시한다.
   * 계획 책 모달은 자동으로 띄우지 않는다(2026-09: plan 팝업 제거 정책) — 앞면 체크리스트와
   * 「계획 책」 버튼으로 직접 열어본다. */
  const showWorkPlan = (plan: WorkPlan): void => {
    if (!workPlanSurfaceState) return;
    workPlanSurfaceState.plan = plan;
    refreshWorkPlanSurface();
  };
  /** tool_started — 진행 중 항목의 활동 줄만 갱신. 목록이 아직 없으면 다음 렌더가 가져가게 기억만 해 둔다. */
  const noteWorkPlanActivity = (label: string): void => {
    workPlanActivity = label;
    const notes = [
      ...(workPlanSurface?.querySelectorAll<HTMLElement>("[data-testid='ai-work-item-activity']") ?? []),
      ...document.querySelectorAll<HTMLElement>("[data-testid='ai-plan-book'] [data-testid='ai-work-item-activity']"),
    ];
    for (const note of notes) note.textContent = label;
  };
  // 마일스톤 자동 적용/적용 실패 — 목록의 「자세히」 피드에 한 줄씩 쌓는다(피드는 표면과 함께 정리된다).
  const appendMilestoneFeedLine = (kind: "applied" | "apply-failed", title: string, detail: string): void => {
    if (!workPlanSurfaceState) return;
    ensureWorkPlanSurface();
    refreshWorkPlanSurface();
    workPlanFeedHost!.append(
      el("div", {
        class: `ai-autonomous-feed-line is-${kind}`,
        dataset: { testid: `ai-milestone-feed-${kind}` },
        children: [
          el("span", { class: "ai-autonomous-feed-mark", text: kind === "applied" ? "✓" : "!" }),
          el("span", {
            class: "ai-autonomous-feed-text",
            text: `${kind === "applied" ? "마일스톤 적용" : "적용 실패"}: ${title}${detail ? ` — ${detail}` : ""}`,
          }),
        ],
      })
    );
  };

  let keyPromptBubble: HTMLElement | null = null;
  const appendOpenSettingsButton = (bubble: HTMLElement, focusTarget: "first" | "apiKey" = "apiKey"): void => {
    const button = el("button", {
      class: "ai-assistant-action ai-error-open-settings",
      text: "설정 열기",
      attrs: { type: "button", title: "어시스턴트 설정을 열고 API 키 입력으로 이동합니다" },
      dataset: { testid: "ai-error-open-settings" },
      on: { click: () => openAiSettings(focusTarget) },
    });
    bubble.append(el("div", { class: "ai-retry-row", children: [button] }));
  };
  const showMissingKeyPrompt = (): void => {
    openAiSettings("apiKey");
    if (keyPromptBubble?.parentNode) return;
    keyPromptBubble = appendBubble("system", "API 키가 필요합니다. 설정을 열어 LLM API 키와 baseUrl을 입력하세요.");
    appendOpenSettingsButton(keyPromptBubble, "apiKey");
  };
  const ensureConfigReadyForSend = (): boolean => {
    const config = loadAiConfig();
    if (isAiConfigReady(config)) return true;
    if (config.authMode === "chatgpt") {
      openAiSettings("first");
      toast("AI 설정에서 ChatGPT 연결과 모델을 확인하세요.", "error");
      return false;
    }
    showMissingKeyPrompt();
    toast("AI 설정에서 API 키를 먼저 입력하세요.", "error");
    return false;
  };
  let abortButton: HTMLButtonElement | null = null;
  // 도는 턴의 중단 컨트롤러는 스레드에 있다(thread.abort). Pi 턴의 것은 thread.piRun — 선택 영역 작업처럼 직접 abort 한다.
  let activeSelectionRegionController: AbortController | null = null;
  let activeSelectionRegionKey: string | null = null;
  const abortActiveSelectionRegionTask = (): void => {
    const regionController = activeSelectionRegionController;
    if (!regionController || regionController.signal.aborted) return;
    regionController.abort();
    if (viewed.abort === regionController) {
      setStatus("중단 중…");
      refreshAbortButton();
    }
  };
  let progressTimer: number | null = null;
  // 중단 단추는 보이는 스레드의 턴을 비춘다.
  const refreshAbortButton = (): void => {
    if (!abortButton) return;
    const running = Boolean(viewed.abort && !viewed.abort.signal.aborted);
    // 중단됐는데 요청이 끝나지 않으면 버튼은 꺼지지 않는다 — 한 번 더 누르면 입력을 연다.
    const stale = !running && isStaleThreadComposer(viewed);
    const nextHidden = !viewed.turnBusy;
    if (abortButton.hidden !== nextHidden) abortButton.hidden = nextHidden;
    abortButton.closest(".ai-composer-actions")?.classList.toggle("has-abort-visible", !nextHidden);
    const nextDisabled = !running && !stale;
    if (abortButton.disabled !== nextDisabled) abortButton.disabled = nextDisabled;
    const nextAriaDisabled = String(nextDisabled);
    if (abortButton.getAttribute("aria-disabled") !== nextAriaDisabled) abortButton.setAttribute("aria-disabled", nextAriaDisabled);
    const nextTitle = stale ? "입력을 다시 엽니다" : "멈추기 (Esc) — 진행 중인 AI 응답을 중단합니다";
    if (abortButton.title !== nextTitle) abortButton.title = nextTitle;
    const nextAriaLabel = stale ? "입력 다시 열기" : "AI 응답 중단";
    if (abortButton.getAttribute("aria-label") !== nextAriaLabel) abortButton.setAttribute("aria-label", nextAriaLabel);
    // 전송은 항상 마운트 — 진행 중엔 비활성(disabled)으로 두고 중단은 형제로 노출한다.
    if (sendButton.hidden) sendButton.hidden = false;
    refreshSendEnabled();
    // 도크 버튼을 턴 중에 잠그던 배선은 걷었다 — 바꿀 도크가 없으니 잠글 것도 없다.
  };
  const refreshRunningStatus = (record = false): void => {
    if (!runningProgress) return;
    refreshLiveActivity();
    const activityLine = runningActivity
      ? narrateAiActivity({ toolName: runningActivity.toolName }).line
      : undefined;
    // 분모는 세션의 실제 안전핀(config.maxToolCalls) — 하드코딩 분모를 쓰지 마라(실한도와 어긋나 "77/30" 같은 모순 표기를 냈다).
    // 진행 줄은 옛 세션 경로 턴의 것이다 — 그 턴의 스레드 상태다.
    setStatusFor(legacyThread(), formatAiRunningStatus(
      runningProgress.startedAt,
      now(),
      runningProgress.toolCount,
      loadAiConfig().maxToolCalls,
      runningPhaseStatus,
      activityLine,
    ), record);
  };
  const beginTurnProgress = (): void => {
    runningPhaseStatus = null;
    runningActivity = null;
    runningProgress = { startedAt: now(), toolCount: 0 };
    // 접힘 레일의 상태 점: 진행 중 표시를 켜고 직전 턴의 알림 점은 지운다.
    panel.classList.add("is-turn-running");
    panel.classList.remove("is-turn-attention", "is-turn-error");
    syncGlassIdle();
    refreshRunningStatus(true);
    if (typeof window !== "undefined" && typeof window.setInterval === "function") {
      progressTimer = window.setInterval(() => refreshRunningStatus(false), 1000);
    }
  };
  const bumpToolProgress = (): void => {
    if (!runningProgress) return;
    runningProgress.toolCount += 1;
    refreshRunningStatus(false);
  };
  const endTurnProgress = (): void => {
    // 정상·중단·오류 어느 종료든 예약된 완료 행을 먼저 확정해 스피너와 기록 유실을 막는다.
    flushPendingActivitySwaps();
    if (progressTimer !== null && typeof window !== "undefined") window.clearInterval(progressTimer);
    progressTimer = null;
    runningProgress = null;
    runningPhaseStatus = null;
    clearAgentGhostRunningTool();
    runningActivity?.row.remove();
    runningActivity = null;
    finishWorkCard({ ok: true }, legacyThread());
    panel.classList.remove("is-turn-running");
    syncGlassIdle();
  };
  /** 스레드의 턴을 멈춘다 — 중단 단추·작업 카드의 중지·팀 데크의 「중지」. */
  const abortThreadTurn = (thread: AiThread): void => {
    cancelThreadTickets(thread, false);
    const turnController = thread.abort;
    if (!turnController || turnController.signal.aborted) return;
    const regionOwner = turnController === activeSelectionRegionController || turnController === thread.piRun;
    // 중단 시점의 진행 정도를 함께 남긴다 — 툴 0개에서 끊긴 것과 40개 돌다 끊긴 것은 다른 사건이다.
    const toolsSoFar = (thread.controller.session?.getAuditEntries() ?? []).filter((entry) => entry.kind === "tool").length;
    const droppedQueue = thread.pendingSends.length;
    thread.pendingSends.length = 0;
    refreshQueueIndicator();
    if (regionOwner) turnController.abort();
    else turnRunner.abortTurn();
    if (!thread.abortNoticeShown) {
      thread.logHost.appendBubble("system", "사용자가 중단했습니다.");
      thread.abortNoticeShown = true;
    }
    thread.workCard?.setTitle(`${thread.workCardTitle || "작업"} — 중지됨`);
    setStatusFor(thread, regionOwner ? "중단 중…" : "대기");
    // 요청이 abort 를 무시하고 멈추지 않으면 유예 뒤에 입력창을 연다. 정상 종료가 먼저면 타이머는 꺼진다.
    armComposerAbortGrace(thread, COMPOSER_ABORT_GRACE_MS, () => {
      if (!isStaleThreadComposer(thread)) return;
      openStaleComposer(thread, "응답이 끝나지 않아 입력을 다시 열었어요.");
    });
    refreshAbortButton();
    recordAiUiEvent({ surface: "panel", action: AI_UI_ACTIONS.turnAbort, detail: { toolsSoFar, droppedQueue } });
  };
  const abortActiveTurn = (): void => {
    if (isStaleThreadComposer(viewed)) {
      openStaleComposer(viewed, "응답이 끝나지 않아 입력을 다시 열었어요.");
      return;
    }
    abortThreadTurn(viewed);
  };

  // 이 턴이 손댈 범위 — 현재 맵의 선택 사각형(사실). 그 안에서 작업할지, 새 맵 시공이라 참고용인지는
  // 세션의 의도 선언(useSelection)이 정한다. 예전에는 실내 낱말 정규식으로 스코프를 버렸다.
  const resolveTurnScope = (): SessionTurnScope | null => {
    // 칩을 ×로 끈 선택은 스코프가 아니다 — 끄고 보낸 「나무 세 그루」가 옛 영역 안에만 심기던 결함(2026-09-03).
    if (!selectionTaskActive) return null;
    const state = editorState.get();
    const selection = state.selection;
    if (!selection) return null;
    const project = store.getCurrent();
    const mapId = state.currentMapId ?? project.startMapId ?? null;
    if (!mapId || selection.mapId !== mapId || !project.maps[selection.mapId]) return null;
    return {
      mapId: selection.mapId,
      region: { x: selection.x, y: selection.y, width: selection.width, height: selection.height },
    };
  };
  const activeTurnSelection = (): PanelMapContext["selection"] => {
    const scope = resolveTurnScope();
    return scope ? { mapId: scope.mapId, ...scope.region } : null;
  };
  // 드래그 선택을 소비해 조수에게 보낸 직후 부른다 — 이미 전송된 선택이 빈 입력창이나 캔버스에
  // 계속 남아 다음 일반 지시까지 옛 영역에 가두지 않게 한다. (의도 해석 실패·되묻기 때는 되살린다.)
  const consumeSubmittedSelection = (consumed: NonNullable<PanelMapContext["selection"]>): void => {
    selectionTaskActive = false;
    const cur = editorState.get().selection;
    if (
      cur &&
      cur.mapId === consumed.mapId &&
      cur.x === consumed.x &&
      cur.y === consumed.y &&
      cur.width === consumed.width &&
      cur.height === consumed.height
    ) {
      clearSelection();
    } else {
      refreshContextChips();
    }
  };
  const restoreSubmittedSelectionIfUntouched = (consumed: NonNullable<PanelMapContext["selection"]>): void => {
    const state = editorState.get();
    if (state.selection !== null || (state.currentMapId ?? store.getCurrent().startMapId) !== consumed.mapId) return;
    dismissedSelectionKey = null;
    selectionTaskActive = true;
    editorState.set({ selection: consumed });
  };

  // 재료 라벨 예시를 뽑을 타일셋. 스코프가 없으면 현재 열린 맵 것을 쓴다 — 라벨 힌트가 빠지면
  // 모델이 그룹 id 를 재료로 쓰는 실수로 돌아간다.
  const tilesetForTurn = (scopeMapId?: string): TilesetDef | undefined => {
    const project = store.getCurrent();
    const mapId = scopeMapId ?? editorState.get().currentMapId ?? project.startMapId ?? null;
    if (!mapId) return undefined;
    const map = project.maps[mapId];
    return map ? project.tilesets[map.tilesetId] : undefined;
  };

  const sendText = async (
    text: string,
    displayAs?: string,
    opts?: { readonly replay?: boolean; readonly onSettled?: (error?: string) => void; readonly deferApply?: boolean; readonly eventCommandScope?: AiBridgeSendOptions["eventCommandScope"] },
  ): Promise<void> => {
    const trimmed = text.trim();
    if (!trimmed) return;
    if (!ensureConfigReadyForSend()) return;
    // 옛 세션 경로 — 보이는 스레드(옛 턴이 돌면 그 턴의 스레드)에서 돈다.
    const thread = legacyThread();
    clearRecovery(thread);
    if (thread.abort?.signal.aborted && thread.abort !== activeSelectionRegionController) turnRunner.abortTurn();
    if (thread.turnBusy) {
      thread.pendingSends.push({
        text: trimmed,
        ...(displayAs !== undefined ? { displayAs } : {}),
      });
      refreshQueueIndicator();
      return;
    }
    thread.pendingQuestion = false;
    closeToolActivity();
    thread.workCardTitle = (displayAs ?? trimmed).replace(/\s+/gu, " ").trim().slice(0, 48);
    if (!opts?.replay) attachRewindAffordance(appendBubble("user", displayAs ?? trimmed), trimmed);
    const session = ensureSession();
    // 두 턴 사이에 사용자가 데이터베이스(개념 꾸러미 등)를 고쳤을 수 있다 — 승인 대기 제안이 없으면
    // 세션 기준을 저장소 최신으로 맞춘다. 안 그러면 조수는 옛 나무를 읽는다(2026-09-02 실측).
    // 이벤트 범위 턴은 새 목표라 세션이 저장소에서 다시 맞춘다(sendUserMessage 의 rebase) — 여기서 한 번 더 맞추면 큰 프로젝트 사본을 두 번 만든다.
    if (!opts?.replay && !opts?.eventCommandScope && proposalApi.pendingProposalMessage === null) {
      session.syncBaselineFromStoreIfClean(store.getCurrent());
    }
    // 자율 드라이버 진입: agentMode "auto" 에서만 켠다(전송 시점 설정 기준).
    // "chat" 은 종전대로 턴 1개(수동 「계속」). opts.autonomous 는 세션 진입점의 명시 오버라이드(브리지/테스트).
    // 검토 게이트를 가진 표면(DB 검토 오버레이)은 마일스톤 자동 적용도 받으면 안 된다 — 검토 전에
    // 스토어가 바뀌면 「적용 전」이라는 화면의 말이 거짓이 된다. 그래서 defer 턴은 자율 드라이버를 끈다.
    const autonomous = opts?.deferApply === true ? false : loadAiConfig().agentMode === "auto";
    // 계획 모드의 첫 턴은 계획만 세우고 멈춘다(세션이 강제). 활성 계획이 있는 채 「계속」이면 실행 턴이다.
    const activePlan = session.getWorkPlan();
    const planPreview = currentAutonomy().planOnly && (!activePlan || isWorkPlanComplete(activePlan));
    // 사용자 발화 + 사실(footer: 현재 맵·선택 영역·재료 라벨 예)만 보낸다. 예전에 여기 붙던 「도구 규칙」
    // 17줄은 툴 설명으로 옮겼다 — 기계 텍스트가 사용자 채널에 실려 되묻기·플래너 스킵·툴 노출을 어긋나게
    // 했던 근인이다(2026-09-03 의도 라우터 감사). 선택 사각형은 스코프 인자로 따로 넘긴다.
    const turnScope = resolveTurnScope();
    // 보존 기획 지침은 사용자 발화 뒤·사실 줄 앞에 온다. 고른 게 없으면 빈 문자열이라 아무 것도 붙지 않는다.
    // 보낸 뒤에는 선택을 자동으로 푸는다 — 한 번 고른 재사용이 다음 턴에 조용히 또 실리면 그게 숨은 기억이다.
    const planningGuidance = opts?.eventCommandScope ? "" : planningReuse.guidanceBlock();
    if (planningGuidance) {
      const chosen = planningReuse.resolvedItems();
      appendBubble("system", `${describePlanningReuse(chosen.length, planningReuse.choice().mode)} — 이번 요청에 지침으로 넣습니다.`);
    }
    const payload = opts?.eventCommandScope ? trimmed : [trimmed, planningGuidance, contextFooter(turnScope?.mapId)]
      .filter((part) => part.length > 0)
      .join("\n\n");
    if (!opts?.eventCommandScope) planningReuse.reset();
    const composerMode = opts?.eventCommandScope ? "do" : derivedComposerMode();
    await runLegacyTurn(session, trimmed, (onEvent, signal) =>
      // instruction: 사용자 발화 원문 — 의도 선언·툴 이름 언급·능력 승격은 이것만 본다.
      session.sendUserMessage(payload, onEvent, signal, { autonomous, instruction: trimmed, scope: turnScope, composerMode,
        ...(opts?.eventCommandScope ? { eventCommandScope: opts.eventCommandScope, goalAction: "new-goal" as const } : {}) }),
      { autonomous: autonomous && !planPreview, composerMode, onSettled: opts?.onSettled, ...(opts?.deferApply === true ? { deferApply: true } : {}) }
    );
  };

  // 한 턴 실행 공통부: 최초 전송(sendUserMessage)과 오류 후 수동 재시도(retryLastTurn)가
  // 같은 스트리밍/제안/상태 처리를 공유한다(도그푸딩 결함 ⑥).
  // ── 실행 표면 ────────────────────────────────────────────────────────────
  // 채팅 턴(aiTurnRunner)과 선택 영역 작업(aiRegionTaskRunner)이 공유하는 표면. 가변 필드는
  // 접근자로 넘겨 상태의 소유권을 이 클로저에 남긴다 — 실행부는 사용자일 뿐이다.
  // 요소(panel 등)는 이 지점보다 아래에서 만들어지므로 getter 로 늦게 읽는다(TDZ 회피).
  // 옛 세션 경로의 턴은 그 턴을 낸 스레드(legacyThread)에 묶인다 — 늦은 정산도 그 스레드에 붙는다.
  const runSurface: AiRunSurface = {
    // composerSurface is assigned just below so a busy clear can drop a legacy claim.
    get panel() { return panel; },
    get log() { return legacyThread().log; },
    get sendButton() { return sendButton; },
    get controller() { return legacyController; },
    get turnBusy() { return legacyThread().turnBusy; },
    set turnBusy(value) { setThreadBusy(legacyThread(), value); },
    get disposed() { return disposed; },
    get abortNoticeShown() { return legacyThread().abortNoticeShown; },
    set abortNoticeShown(value) { legacyThread().abortNoticeShown = value; },
    get activeAbortController() { return legacyThread().abort; },
    set activeAbortController(value) { legacyThread().abort = value; },
    get collapseAfterAiWork() { return collapseAfterAiWork; },
    set collapseAfterAiWork(value) { collapseAfterAiWork = value; },
    get collapsed() { return collapsed; },
    get conversationId() { return legacyThread().id; },
    get conversationScope() { return scopeOf(legacyThread()); },
    get runningPhaseStatus() { return runningPhaseStatus; },
    set runningPhaseStatus(value) { runningPhaseStatus = value; },
    get runningProgress() { return runningProgress; },
    setStatus: (text, record) => setStatusFor(legacyThread(), text, record),
    beginTurnProgress: () => beginTurnProgress(),
    endTurnProgress: () => endTurnProgress(),
    refreshRunningStatus: (record) => refreshRunningStatus(record),
    refreshAbortButton: () => refreshAbortButton(),
    startLiveActivity: (toolName, index, args) => startLiveActivity(toolName, index, args),
    completeLiveActivity: (toolName, result, args, visuals) => completeLiveActivity(toolName, result, args, visuals),
    expandForAiWork: () => expandForAiWork(),
    scheduleCollapseAfterAiWork: () => scheduleCollapseAfterAiWork(),
    notifyIfObscuredByTestPlay: () => notifyIfObscuredByTestPlay(),
    drainPendingSends: () => drainPendingSends(),
    persistConversation: (target) => persistConversation(target),
    // 「계속」이 모드를 do 로 리셋하던 코드는 없앴다. 모드가 턴 단위였을 때는 무해했지만
    // 이제 정본은 지속 설정인 자율성 다이얼이다 — 「계속」이 사용자의 읽기 전용을 몰래 풀면
    // 다음 턴부터 쓰기 툴이 붙는다. 읽기 전용에서 「계속」은 읽기를 계속하는 뜻이다.
    sendText: (text, displayAs, opts) => sendText(text, displayAs, opts),
    appendBubble: (role, text) => appendBubble(role, text),
    appendReasoning: () => appendReasoning(),
    closeToolActivity: () => closeToolActivity(),
    clearLastReasoning: () => clearLastReasoning(),
    isLastReasoningBox: (node) => isLastReasoningBox(node),
  };
  composerSurface = runSurface;

  // `deferApply` 턴이 맡긴 초안. 적용도 폐기도 되지 않은 상태로, 브리지 표면이 사용자 확인을 받을 때까지
  // 세션 draft 에 그대로 살아 있다. `before` 는 적용 전 스토어, `after` 는 세션 초안이다.
  let deferredProposal: {
    readonly calls: readonly ProposedCall[];
    readonly assistantBubble: HTMLElement | null;
    readonly before: Project;
    readonly after: Project;
    readonly summary: string;
  } | null = null;
  clearDeferredProposal = () => { deferredProposal = null; };

  const holdProposal = (calls: readonly ProposedCall[], assistantBubble?: HTMLElement | null): void => {
    const session = legacyController.session;
    if (!session || calls.length === 0) return;
    deferredProposal = {
      calls,
      assistantBubble: assistantBubble ?? null,
      before: store.getCurrent(),
      after: session.getProposedProject(),
      summary: calls.map((call) => call.summary || call.name).join(" · "),
    };
    // 다음 턴의 기준 동기화(syncBaselineFromStoreIfClean)가 이 초안을 덮어쓰지 않게 대기 표시를 세운다.
    proposalApi.pendingProposalMessage = { calls, assistantBubble: assistantBubble ?? null, summary: deferredProposal.summary };
  };

  const pendingProposalSnapshot = (): AiBridgePendingProposal | null => (deferredProposal
    ? { callCount: deferredProposal.calls.length, summary: deferredProposal.summary, before: deferredProposal.before, after: deferredProposal.after }
    : null);

  const applyPendingProposal = async (): Promise<string | null> => {
    const pending = deferredProposal;
    if (!pending) return "적용할 변경이 없습니다.";
    if (viewed.turnBusy) return "진행 중인 작업이 끝난 뒤에 적용하세요.";
    const outcome = await applyProposal(pending.calls, pending.assistantBubble);
    if (outcome !== "applied") return "변경을 적용하지 못했습니다 — 커밋 게이트가 반려했거나 기준 프로젝트가 바뀜습니다.";
    deferredProposal = null;
    return null;
  };

  const discardPendingProposal = (): void => {
    const pending = deferredProposal;
    if (!pending) return;
    deferredProposal = null;
    proposalApi.pendingProposalMessage = null;
    viewed.controller.session?.rebaseProject(store.getCurrent());
    appendBubble("system", `검토에서 변경 ${pending.calls.length}건을 버렸습니다 — 프로젝트는 그대로입니다.`);
    setStatus("대기");
  };

  // 한 턴 실행 공통부: 최초 전송(sendUserMessage)과 오류 후 수동 재시도(retryLastTurn)가
  // 같은 스트리밍/제안/상태 처리를 공유한다(도그푸딩 결함 ⑥). 본문은 aiTurnRunner.ts.
  const turnRunner = createAiTurnRunner({
    surface: runSurface,
    get applyingProposal() { return applyingProposal; },
    set applyingProposal(value) { applyingProposal = value; },
    get projectIdentityId() { return projectIdentityId; },
    set projectIdentityId(value) { projectIdentityId = value; },
    get workPlanSurfaceState() { return workPlanSurfaceState; },
    applyProposal: (calls, assistantBubble) => applyProposal(calls, assistantBubble),
    holdProposal: (calls, assistantBubble) => holdProposal(calls, assistantBubble),
    noteNoChanges: (result, extraWarnings) => noteNoChanges(result, extraWarnings),
    beginWorkPlanTurn: (opts) => beginWorkPlanTurn(opts),
    settleWorkPlanTurn: () => settleWorkPlanTurn(),
    refreshWorkPlanSurface: () => refreshWorkPlanSurface(),
    showWorkPlan: (plan) => showWorkPlan(plan),
    showAcceptance: (snapshot) => stickyChecklist.update(snapshot),
    noteWorkPlanActivity: (label) => { noteWorkPlanActivity(label); stickyChecklist.setActivity(label); },
    appendMilestoneFeedLine: (kind, title, detail) => appendMilestoneFeedLine(kind, title, detail),
    appendTileThumbs: (tilesetId, tiles) => appendTileThumbs(tilesetId, tiles),
    appendTileGrid: (data) => appendTileGrid(data),
    appendAiDocument: (documentData) => appendAiDocument(documentData),
    hasPendingQuestion: () => hasPendingQuestion(),
    openAiSettings: (focusTarget) => openAiSettings(focusTarget),
    renderQuickReplies: (assistantText) => renderQuickReplies(assistantText, legacyThread()),
    refreshContextMeter: () => refreshContextMeter(),
  });
  const executeTurn = turnRunner.executeTurn;
  /**
   * 옛 세션 경로 턴 — 낸 스레드를 legacyOwner 로 붙잡는다(실행 표면·제안 카드가 그 스레드를 본다).
   * 그 스레드를 떠나면 viewThread 가 이 턴을 접는다. 늦은 정산까지 끝나면 놓는다.
   */
  const runLegacyTurn = async (...args: Parameters<typeof executeTurn>): Promise<void> => {
    const thread = viewed;
    legacyOwner = thread;
    thread.legacyTurn = true;
    try {
      await executeTurn(...args);
    } finally {
      thread.legacyTurn = false;
      if (legacyOwner === thread) legacyOwner = null;
    }
  };


  // 풀스크린 시연 실행 창이 AI 패널을 가리고 있으면, 턴 완료를 사용자에게 알린다
  // (도그푸딩 결함 ④ — 모달 뒤에서 턴/프로포절이 조용히 진행되던 문제). 자동으로 창을
  // 닫거나 열지 않는다: 완료 알림 + 기존 수동 버튼(편집으로/닫기)으로 확인하게 한다.
  const notifyIfObscuredByTestPlay = (): void => {
    if (typeof document === "undefined" || typeof document.querySelector !== "function") return;
    if (!document.querySelector('[data-testid="test-play-window"]')) return;
    toast("AI 응답 완료 — 시연 실행 창 뒤에 결과/제안이 있습니다. '편집으로'를 눌러 확인하세요.", "info");
  };

  /**
   * 입력창에 담긴 핸드오프 — 보이는 문장(`display`)과 실제로 보낼 지시문(`full`).
   *
   * 첫 화면·기획 인터뷰가 AI 연결 전에 프롬프트를 입력창에 담아 두면, 입력창에는 사용자 쪽 요약만
   * 보이고 보낼 때 전체 지시문이 간다. 사용자가 문장을 고치면(보이는 문장과 달라지면) 사용자가
   * 쓴 그대로 보낸다 — 고친 문장 뒤에 숨은 지시를 몰래 붙이지 않는다.
   */
  // `team`: 프리셋 첫 생성 핸드오프 — 이 한 턴만 팀으로 돈다(사용자 팀 설정은 그대로다).
  let composerHandoff: { readonly display: string; readonly full: string; readonly team?: boolean; readonly images?: readonly string[] } | null = null;
  /** 입력창을 되살릴 때 — 보낼 지시문이 보이는 문장과 다르면 핸드오프도 함께 되살린다. */
  const restoreComposer = (display: string, full?: string, team?: boolean, images?: readonly string[]): void => {
    input.value = display;
    const withImages = images?.length ? { images } : {};
    composerHandoff = team || images?.length
      ? { display, full: full ?? display, ...(team ? { team: true } : {}), ...withImages }
      : full && full !== display ? { display, full } : null;
    syncInputHeight();
    refreshSendEnabled();
  };
  /** «초안 한 장 보기» — 고치기는 입력창에 넣고 초점만, 방향 칩은 평소 보내기 경로로 바로 보낸다. */
  const openDraftView = (): void => {
    void import("./draftOverviewView").then(({ openDraftOverview }) => {
      if (disposed) return;
      openDraftOverview({
        prefill: (text) => {
          // 접힌 도크면 먼저 펼친다 — 안 보이는 입력창에 글만 넣으면 아무 일도 없는 것처럼 보인다.
          openAiAssistantPanel();
          restoreComposer(text);
          try {
            input.focus();
            input.setSelectionRange(text.length, text.length);
          } catch {
            // headless DOM may not implement focus/selection
          }
        },
        send: (text) => { restoreComposer(text); void send(); },
      });
    });
  };
  /**
   * Pi 턴 하나 — 조수 채팅의 유일한 실행 경로다(2026-09-11). 명시 `/pi` 든 평문이든 여기로 모인다:
   * 중단 버튼·상태·보드·영수증 배선이 한 곳에 있어야 두 입구가 어긋나지 않는다.
   */
  /** 실행 계획(자율성 다이얼·의도 선언) → runPiCommand 옵션. 앞에서 도는 턴과 맵별 대기열 실행이 같은 변환을 쓴다. */
  const piRunOptionsFor = (plan: PiRunPlan | null, opts?: { readonly timing?: TurnTimingRecorder; readonly initialToolNames?: readonly string[]; readonly intentNote?: string | null }): PiRunOptions => plan ? {
    viewNavigation: plan.viewNavigation === true,
    readOnly: plan.readOnly,
    routineEdit: plan.routineEdit,
    ...(plan.skipPlanTurn ? { skipPlanTurn: true } : {}),
    ...(plan.routingAudit ? { routingAudit: plan.routingAudit } : {}),
    planOnly: plan.planOnly,
    maxTurns: plan.maxTurns,
    // 상한에 걸려 멈췄을 때 「무엇을 올리면 되는지」를 말하려면 단계 이름이 필요하다.
    // 숫자만으로 역추론하지 않는다 — 레인·팀도 같은 maxTurns 를 다른 출처로 보낸다.
    ...(currentAutonomyLabel() ? { autonomyLabel: currentAutonomyLabel()! } : {}),
    thinkingLevel: plan.thinkingLevel,
    ...(opts?.timing ? { timing: opts.timing } : {}),
    ...(opts?.initialToolNames ? { initialToolNames: opts.initialToolNames } : {}),
    ...(opts?.intentNote ? { intentNote: opts.intentNote } : {}),
  } : {};
  // «이어 하기» 단추가 평소 전송 경로(맵 소유권·분류)로 보낸 요청은 thread.pendingResume — 같은 글의 runPiTurn 이 한 번 가져간다.
  /**
   * 이어 하기는 원래 실행의 연결·모델로 잇는다(aiResumeProvider.ts). 지금 연결이 다르면 원래 연결을 쓸 수 있는지 보고 되돌린다.
   * 쓸 수 없으면 알림 자리에서 사용자가 고른다 — 저절로 다른 연결로 잇지 않는다.
   */
  const resumeOnOriginalProvider = async (journal: PiRunJournal, notice: HTMLElement, proceed: () => void): Promise<void> => {
    const current = currentProviderId();
    const routes = journal.provider && journal.provider !== current ? await collectProviderRoutes((id) => providerLimitedUntil(id)) : [];
    const decision = decideResumeProvider(journal.provider, current, routes, Date.now());
    if (decision.kind === "unavailable") {
      notice.dataset.state = "provider-unavailable";
      const original = `${decision.providerId}${journal.model ? ` · ${journal.model}` : ""}`;
      notice.replaceChildren(
        el("span", { text: `원래 연결(${original})을 지금 쓸 수 없습니다(${decision.reason === "limited" ? "사용 한도" : "연결 안 됨"}). 연결을 고치거나 지금 연결로 이어 할지 고르세요.` }),
        el("button", { class: "ai-assistant-action", text: "AI 설정 열기", attrs: { type: "button" }, dataset: { testid: "ai-run-resume-settings" }, on: { click: () => openAiSettings("first") } }),
        el("button", { class: "ai-assistant-action is-primary", text: "지금 연결로 이어 하기", attrs: { type: "button" }, dataset: { testid: "ai-run-resume-current" }, on: { click: proceed } }),
      );
      return;
    }
    if (decision.kind === "switch") applyAutoPick(decision.providerId);
    // 로컬 CLI 는 모델도 원래 것으로(자동 고르기는 CLI 기본 모델로 골라 둔다).
    const cli = journal.provider ? localCliOfProvider(journal.provider) : undefined;
    const engine = loadAssistantEngine();
    if (cli && journal.model && engine?.cli === cli && loadAiConfig().model !== journal.model) saveAssistantEngine({ ...engine, routineModel: journal.model, deepModel: journal.model });
    proceed();
  };
  const runPiTurnInner = async (command: ParsedPiCommand, displayText: string, plan: PiRunPlan | null, opts: { readonly questionPromoted?: boolean; readonly slotClaimed?: boolean; readonly initialToolNames?: readonly string[]; readonly intentNote?: string | null;
    /** 이 턴을 낸 스레드 — 없으면 보이는 스레드. 턴의 말풍선·작업 카드·저장·상태는 끝까지 이 스레드에 붙는다(그 사이 다른 스레드를 봐도). */
    readonly thread?: AiThread;
    /** 보낸 문장 말풍선을 send() 가 분류 전에 이미 붙였다. */
    readonly echoed?: boolean;
    /** 모델에 보낸 전체 지시문 — 말풍선(displayText)과 다를 때만. 입력창을 되살릴 때 함께 되살린다. */
    readonly sentText?: string;
    /** 평문 턴의 단계 기록기 — 의도 선언까지 한 기록기에 담아야 total 이 턴 벽시계 전체를 덮는다.
     *  단계는 서로 중첩된다(checkpoint 는 exec·review 안에서 돌고, 병렬 그룹은 겹친다) —
     *  단계 합은 total 과 맞지 않는다. 표에서 더하지 마라. */
    readonly timing?: TurnTimingRecorder;
    /** 다듬기 실행(확인표의 「다듬기」 단추) — 계획 턴 없이 1배 확인·독립 비평→고치기를 길게 돈다. */
    readonly polish?: import("@/ai/piAgent/featureReview").FeaturePolishOptions;
    /** 첫 화면 참고 그림 — 이 턴의 첫 사용자 차례에 그림으로 실린다. */
    readonly images?: readonly string[];
    /** 보낸 순간 정한 맵 — 사용자 항목의 문맥(context.mapId)으로 남는다. */
    readonly runMapId: string | null;
    /** 이 실행이 대기열(aiMapRunQueue)에서 잡은 표. foreground 가 아니면 background 보드로 알린다. */
    readonly slotTicket?: MapRunTicket;
    /** 대기열·분류 단계에서 미리 만든 사용자 항목과 꼬리 — 이어받아 표지가 끊기지 않게 한다. */
    readonly preTurnUserEntry?: AuditEntry;
    readonly preTail?: (entries: readonly AuditEntry[]) => AuditEntry[];
    /** 프로젝트 상주 리드 오케스트레이터 턴 옵션. */
    readonly leadOrchestrator?: boolean;
    readonly leadWorkers?: readonly LeadWorkerSummary[];
    readonly leadSelection?: LeadWorkerRegion & { readonly mapId: string };
    readonly onLeadAction?: (action: LeadActionEvent) => void;
    /** 위임 워커가 정산 보고를 돌려보낼 소유 리드 스레드(새 대화로 바뀐 뒤에도 원 리드에 보고). */
    readonly delegatedLeadThread?: AiThread;
    /** 단일 맵 워커가 트리 루트(startMapId)여도 다른 독립 맵을 잠그지 않게 분리할 맵 id 목록. */
    readonly independentMapIds?: readonly string[]; }): Promise<void> => {
    // 보낸 스레드를 붙잡는다 — 감사 행·저장·말풍선은 끝날 때 보이는 스레드가 아니라 이 스레드에 붙는다.
    const thread = opts.thread ?? viewed;
    // 프로젝트를 바꿔 접힌 스레드(창이 더는 들고 있지 않다)에서는 새 실행을 시작하지 않는다 — 분류가 전환 뒤에 끝난 경우.
    if (disposed || threads.get(thread.id) !== thread) {
      if (opts.preTail) thread.pendingTails.delete(opts.preTail);
      return;
    }
    const log = thread.log;
    const say = (role: AiBubbleRole, text: string): HTMLElement => thread.logHost.appendBubble(role, text);
    // slotClaimed: 호출자(평문 경로)가 의도 분류 전에 이미 슬롯을 잡았다. 그 경우 turnBusy=true 는
    // «다른 턴이 점유 중» 이 아니라 «이 턴의 분류 단계» 다 — 여기서 다시 거부하면 자기 턴을 죽인다.
    if (thread.turnBusy && opts?.slotClaimed !== true) {
      toast("진행 중인 응답이 끝난 뒤 다시 시도하세요", "info");
      return;
    }
    thread.pendingReviewPrompt?.remove();
    thread.pendingReviewPrompt = null;
    thread.workCardTitle = (displayText || command.task).replace(/\s+/gu, " ").trim().slice(0, 48);
    if (displayText && !opts?.echoed) say("user", displayText);
    // 앱이 실행 도중 꺼지면(강제 종료·충돌) 이 대화는 저장되지 않아 다시 켰을 때 요청까지 사라졌다(#5188-4, 데스크톱 빌드 실측).
    // 시작할 때 요청과 «실행 중» 표지를 먼저 남긴다 — 정상으로 끝나면 아래 finally 가 표지 없는 기록으로 덮는다.
    const turnContext = turnMapContext(opts.runMapId);
    const turnUserEntry: AuditEntry = opts.preTurnUserEntry ?? { kind: "user", text: displayText || command.task, at: new Date().toISOString(), context: turnContext };
    let auditRecorded = false;
    const withTurnUser = (entries: readonly AuditEntry[]): AuditEntry[] =>
      auditRecorded || entries.includes(turnUserEntry) ? [...entries] : [...entries, turnUserEntry];
    // 표지에 이어 하기 기록을 붙인다(src/ai/piAgent/runResume.ts) — 같은 열쇠를 워커가 적용 호출 기록과 함께 프로젝트에 싣는다.
    const resumed = thread.pendingResume && thread.pendingResume.task === command.task ? thread.pendingResume : null;
    thread.pendingResume = null;
    const runResumeKey = crypto.randomUUID();
    const turnStartedAt = Date.now();
    const turnProvider = currentProviderId(), turnModel = loadAiConfig().model;
    // 이어 한 팀 실행은 앞에서 끝난 맵도 이 실행 것으로 이어 받는다 — 두 번 꺼져도 남는다.
    const teamProgress: TeamProgress = { spawned: new Map(), done: new Set(resumed?.doneMapIds ?? []) };
    const turnJournal = (): PiRunJournal => ({ key: runResumeKey, task: command.task, ...(displayText && displayText !== command.task ? { shown: displayText } : {}),
      mode: command.mode === "team" ? "team" : "single", ...(command.mapIds.length ? { mapIds: [...command.mapIds] } : {}), startedAt: turnStartedAt,
      ...(teamProgress.done.size ? { doneMaps: [...teamProgress.done] } : {}), provider: turnProvider, model: turnModel });
    const withInFlight = (entries: readonly AuditEntry[]): AuditEntry[] => [...withTurnUser(entries), { kind: "status", text: inFlightMarkerText(turnJournal()), at: turnUserEntry.at }];
    // 이 턴이 도는 동안 이 스레드의 어떤 저장(배경 실행·이 턴의 실행 기록·대화 전환 보관)도 사용자 말·«실행 중» 표지를 지킨다 — finally 에서 뗀다.
    if (opts.preTail) thread.pendingTails.delete(opts.preTail);
    thread.pendingTails.add(withInFlight);
    const persistInFlight = (): void => persistThread(thread);
    persistInFlight();
    if (opts?.questionPromoted) say("system", "프로젝트를 바꾸지 않고 확인해서 답할게요.");
    const progress = thread.canvasProgress ?? startThreadCanvasProgress(thread, displayText || command.task);
    thread.canvasProgress = progress;
    thread.liveStatus?.root.remove();
    const isLeadTurn = opts.leadOrchestrator === true;
    // 작업 스트림 카드(목업 v4): 조수별 도구 호출·실제 인자·결과·걸린 시간·모델 글·할 일·일꾼 미리보기. 옛 한 줄 상태는 머리줄로 품는다.
    // 리드 오케스트레이터 턴은 읽기·위임 전용이므로 하단 스트림 카드·생성 카드·인라인 작업 카드를 띄우지 않고
    // 대화 흐름과 위임 워커 행만 깔끔하게 유지한다.
    const turnBase = store.getCurrent();
    const turnFirstMvp = !isLeadTurn && firstMvpRoute(turnBase, command.task).firstMvp;
    const turnLiveStatus = isLeadTurn
      ? null
      : createAiRunStream({
          live: createAiLiveStatus({ baseProject: turnBase }),
          team: command.mode === "team",
          firstMvp: turnFirstMvp,
          onDraftView: openDraftView,
          mapName: (mapId) => store.getCurrent().maps[mapId]?.name?.trim() || undefined,
          onPreview: (mapId) => { selectEditorMap(mapId); },
        });
    thread.liveStatus = turnLiveStatus;
    const turnReference = createAiReferenceView({ images: opts?.images ?? [], baseProject: store.getCurrent() });
    // 만든 것 카드 — 실행 중 체크포인트가 스토어에 들어올 때마다 새 항목을 카드로(aiCreationCards.ts). 한 줄 상태 바로 위에 쌓인다.
    thread.creationFeed?.root.remove();
    thread.creationFeedRelease?.();
    thread.creationFeedRelease = null;
    const turnCreations: CreationFeed | null = isLeadTurn
      ? null
      : createCreationFeed(store.getCurrent(), {
          ...changeUndoDepsFor(thread),
          open: (item) => openChangeItem(item, { eventEditor: true }),
          announcePlacement: (project, item) => announceAiPlacement(project, item),
          reducedMotion: prefersReducedMotion,
          appearanceChipState: (appearanceId) => appearanceChipState(appearanceId),
        });
    thread.creationFeed = turnCreations;
    if (turnCreations) thread.creationFeedRelease = watchCharacterMaking(turnCreations);
    // 작업 스트림·만든 것 카드는 컴포저 위 공용 자리에 선다 — 보이는 스레드의 것만.
    mountTurnChrome(thread);
    const leadThinkingEl = isLeadTurn
      ? el("p", {
          class: "ai-status-lead-thinking",
          dataset: { testid: "ai-lead-thinking" },
          attrs: { role: "status", "aria-live": "polite" },
          children: [
            el("span", { class: "ai-status-lead-thinking-dot", attrs: { "aria-hidden": "true" } }),
            el("span", { text: "리드가 확인하고 있어요…" }),
          ],
        })
      : null;
    if (leadThinkingEl) {
      log.append(leadThinkingEl);
      followConversationLog(log);
    }
    const unsubscribeCreations = turnCreations
      ? store.subscribe((project) => turnCreations.observe(project))
      : () => {};
    // 호출자(dispatch·부팅)가 이미 잠갔으면 그 번호를 쓴다. 아니면 이 턴이 잠근다.
    // 어느 쪽이든 finally 가 그 번호일 때만 연다 — 늦게 끝난 턴이 다음 턴을 풀지 않는다.
    if (!thread.composerOwner) claimThreadComposer(thread, new AbortController(), (value) => setThreadBusy(thread, value));
    const piOwner = thread.composerOwner;
    let tilesetQuestion = null as TilesetChangeQuestion | null;
    const storeCards: StoreCardRequest[] = [];
    try {
    setThreadBusy(thread, true);
    refreshSendEnabled();
    const identityAtPaint = projectIdentityId;
    let paintedOk = false;
    try {
      await progress.paint();
      paintedOk = !disposed && thread.canvasProgress === progress && projectIdentityId === identityAtPaint;
    } finally {
      if (!paintedOk) {
        leadThinkingEl?.remove();
        unsubscribeCreations();
        thread.creationFeedRelease?.();
        thread.creationFeedRelease = null;
      }
    }
    if (!paintedOk) {
      thread.pendingTails.delete(withInFlight);
      if (!auditRecorded) thread.controller.auditHistory.push(turnUserEntry);
      persistThread(thread);
      return;
    }
    // 기존 턴과 같은 중단 버튼을 쓴다 — 컨트롤러를 활성 자리에 앉히고 실행 중 표시(turnBusy)를 켠다.
    // 다음 턴은 지난 턴의 종료 4축을 물고 가지 않는다 — 세션 경로 beginWorkPlanTurn 의 슬롯 클리어와 같은 수명이다.
    thread.piRunOutcome = null;
    if (thread === viewed) refreshRunOutcome();
    const piRun = new AbortController();
    if (thread.abort?.signal.aborted) piRun.abort(thread.abort.signal.reason);
    thread.piRun = piRun;
    thread.abort = piRun;
    thread.abortNoticeShown = false;
    setThreadBusy(thread, true);
    refreshAbortButton();
    let reviewCard: AiWorkCard | null = null;
    syncTeamStopHandler();
    // 유휴 판정을 갱신해야 로그 카드가 펼쳐진다 — 이 경로는 세션 턴 러너를 거치지 않아 스스로 부른다.
    syncGlassIdle();
    // 조수가 ask_tileset_change 로 물었으면 턴이 끝난 뒤 질문 카드를 띄운다(마지막 질문 하나).
    // 스토어·없는 기물 카드 — 조수가 generate_missing_object 를 한 턴에 여러 번 부르면 모두 모아 함께 줄 세운다.
    // 요청 특징 확인표 — 짓기 턴에서 조수가 적은 항목과 1배 확인 바퀴별 결과(aiFeatureChecklist.ts).
    const polishRequest = opts?.polish?.request ?? command.task;
    const featureChecklist = createFeatureChecklistView((element) => { log.append(element); followConversationLog(log); }, {
      // 다듬기는 같은 맵 범위로 평소 Pi 턴을 하나 더 보낸다 — 맵 소유권·대기열·중지 단추가 그대로 적용된다.
      // 다듬을 맵은 앞 턴 확인표가 본 맵이고, 그 맵을 지은 마지막 호출 인자를 함께 넘긴다(다듬기는 새 세션이다).
      // 단추는 이 스레드 로그에 있다 — 같은 스레드로 보낸다(프로젝트를 바꿔 스레드가 사라졌으면 보내지 않는다).
      onPolish: ({ mapIds, lastBuilds }) => {
        if (disposed || threads.get(thread.id) !== thread) return;
        void runPiTurn({ ...command, task: `[다듬기] ${polishRequest}`, ...(mapIds.length ? { mapIds } : {}) }, "다듬기 — 1배 확인·독립 비평으로 더 고칩니다(최대 30분, 중지 단추로 멈춤)", plan,
          { thread, runMapId: opts.runMapId, polish: { ...FEATURE_POLISH_DEFAULT, request: polishRequest, mapIds, lastBuilds },
            initialToolNames: [...new Set([...(opts?.initialToolNames ?? []), ...FEATURE_POLISH_TOOLS, ...Object.values(lastBuilds).map((b) => b.tool)])] });
      },
    });
    const isBackgroundTicket = opts.slotTicket ? !opts.slotTicket.foreground : false;
    const isolateSurface = isBackgroundTicket || opts.leadOrchestrator === true;
    let turnPhase: string | undefined;
    let lastWorkerAssistant = "";
    let lastWorkerError = "";
    let ranOk = false;
    let runThrew = false;
    beginAiBackgroundActivity();
    try {
      ranOk = await runPiCommand(command, {
        ...(isolateSurface ? { background: true, focus: "visible-only" as const } : {}),
        onEvent: event => {
          let nested = event;
          while (nested.type === "agent_event") nested = nested.event;
          if (nested.type === "lead_action") opts.onLeadAction?.(nested.action);
          if (nested.type === "assistant" && nested.text.trim()) lastWorkerAssistant = nested.text.trim();
          if (nested.type === "error" && nested.message.trim()) lastWorkerError = nested.message.trim();
          if (noteTeamProgress(teamProgress, event)) persistInFlight();
          progress.event(event);
          featureChecklist.event(event);
          turnLiveStatus?.event(event);
          turnReference.event(event);
          reportPiImageUnavailable(event);
          thread.regionWarnings = regionWarningsFromEvent(event) ?? thread.regionWarnings;
        },
        onActivity: (state) => {
          turnPhase = state.phase;
          if (isBackgroundTicket && opts.slotTicket) reportBackgroundBoard(opts.slotTicket.id, state);
        },
        getApprovedTilesetFamilies: () => thread.approvedTilesetFamilies,
        onTilesetChangeQuestion: (question) => { tilesetQuestion = question; },
        onStoreCard: (request) => { storeCards.push(request); },
        appendBubble: (role, line) => {
          leadThinkingEl?.remove();
          return say(role, line);
        },
        openAiSettings: () => openAiSettings("first"),
        appendProcess: isLeadTurn
          ? () => {}
          : (text) => (reviewCard ?? ensureWorkCard(thread)).attachElement(el("p", { class: "ai-work-process-note", text })),
        appendCard: isLeadTurn
          ? () => {}
          : (element) => { thread.logHost.appendChangeCard(element); },
        appendReviewPrompt: (element) => {
          reviewCard = ensureWorkCard(thread);
          thread.pendingReviewPrompt?.remove();
          thread.pendingReviewPrompt = element;
          log.append(element);
          followConversationLog(log);
        },
        setStatus: (text) => setStatusFor(thread, text),
        getCurrentMapId: () => opts.runMapId ?? editorState.get().currentMapId ?? null,
        ...(thread.foregroundRunKey !== undefined ? { runKey: thread.foregroundRunKey } : {}),
        ...(thread.foregroundRunRegion !== undefined ? { region: thread.foregroundRunRegion } : {}),
        threadId: thread.id,
        signal: piRun.signal,
        showChangeReceipt: (receipt) => showPiChangeReceipt(thread, receipt, reviewCard ?? undefined),
        onReviewResolved: (applied) => {
          reviewCard?.finish({ ok: true, message: applied ? "적용 완료" : "버림" });
          if (thread.leadWorkerId) {
            const resolved = leadOrchestrator.resolveReview(thread.id, applied);
            const targetLead = opts.delegatedLeadThread
              ?? (thread.leadOwnerThreadId ? threads.get(thread.leadOwnerThreadId) : undefined)
              ?? leadThread;
            if (resolved && !disposed && threads.get(targetLead.id) === targetLead) {
              targetLead.controller.auditHistory.push({
                kind: "status",
                text: resolved.auditText,
                at: new Date(now()).toISOString(),
              });
              persistThread(targetLead);
              syncGlassIdle();
            }
          }
        },
        // 종료 4축 — 세션이 없는 Pi 경로가 직접 게시한다(2026-09-11 실측: 20턴 내내 미렌더).
        setRunOutcome: (outcome) => { thread.piRunOutcome = outcome; if (thread === viewed) refreshRunOutcome(); },
        // Pi 경로는 세션도 없고 auditHistory 를 채우는 곳도 없어서, 브리지 audit() 이 늘 빈 배열이었다
        // (2026-09-16 실측). 세션 항목과 같은 자리에 누적해 bridge·내보내기가 같은 원천을 본다.
        // 실행 기록은 실행이 끝난 뒤 늦게 온다 — 보낸 스레드의 기록에 붙이고 그 스레드로 저장한다(그 사이 다른 스레드를 봤어도).
        // 아직 도는 중이면 «실행 중» 표지를 지킨다(꼬리) — 앱이 꺼져도 이어 하기가 남게.
        onRunAudit: (rows) => {
          const withCtx = withUserContext(rows, turnContext);
          const normalized = withCtx.some((row) => row.kind === "user") ? withCtx : [turnUserEntry, ...withCtx];
          if (!auditRecorded) {
            auditRecorded = true;
            const existingIdx = thread.controller.auditHistory.indexOf(turnUserEntry);
            if (existingIdx >= 0) thread.controller.auditHistory.splice(existingIdx, 1, ...normalized);
            else thread.controller.auditHistory.push(...normalized);
          } else {
            thread.controller.auditHistory.push(...withCtx);
          }
          persistThread(thread);
        },
        onSpend: (spend) => {
          const before = thread.spend;
          const costUsd = spend.costUsd !== undefined ? (before.costUsd ?? 0) + spend.costUsd : before.costUsd;
          const billing = spend.billing ?? before.billing;
          thread.spend = {
            turns: before.turns + spend.turns,
            tokens: before.tokens + spend.tokens,
            ...(costUsd !== undefined ? { costUsd } : {}),
            ...(billing ? { billing } : {}),
          };
          if (thread === viewed) paintConversationSpend();
        },
      }, {
        ...piRunOptionsFor(plan, opts),
        ...(opts.leadOrchestrator ? { leadOrchestrator: true, ...(opts.leadWorkers ? { leadWorkers: opts.leadWorkers } : {}), ...(opts.leadSelection ? { leadSelection: opts.leadSelection } : {}) } : {}),
        ...(opts.independentMapIds?.length ? { independentMapIds: opts.independentMapIds } : {}),
        ...(!isLeadTurn && !plan?.readOnly && !plan?.planOnly ? {
          resume: { key: runResumeKey, ...(resumed ? { from: resumed.from, ...(resumed.doneMapIds.length ? { doneMapIds: resumed.doneMapIds } : {}) } : {}) },
        } : {}),
        ...(opts?.images?.length ? { userImages: opts.images } : {}),
        ...(command.goalMode ? { maxTurns: GOAL_MAX_TURNS, timeoutMs: GOAL_TIMEOUT_MS } : {}),
        // 다듬기: 바퀴마다 모델 차례가 10~20번 든다 — 차례·시간 상한을 다듬기 한도에 맞춘다.
        ...(opts?.polish ? { polish: opts.polish, timeoutMs: opts.polish.budgetMs + 10 * 60_000, maxTurns: Math.max(plan?.maxTurns ?? 0, 40 + 20 * opts.polish.maxRounds) } : {}),
      });
    } catch (error) {
      runThrew = true;
      throw error;
    } finally {
      leadThinkingEl?.remove();
      endAiBackgroundActivity();
      unsubscribeCreations();
      turnCreations?.observe(store.getCurrent());
      progress.finish();
      const phase = isolateSurface ? turnPhase : (turnPhase ?? currentTeamActivity()?.phase);
      if (isBackgroundTicket && opts.slotTicket && phase !== "검토 대기") {
        reportBackgroundBoard(opts.slotTicket.id, null);
      }
      const turnOk = phase !== "실패" && phase !== "중단" && !piRun.signal.aborted;
      turnLiveStatus?.finish(turnOk);
      // 첫 MVP 가 끝나면 초안을 한 장으로 한 번 띄운다(보이는 스레드일 때만). 다시 볼 때는 끝 카드 링크·⌘K.
      if (turnFirstMvp && turnOk && !disposed && thread === viewed) openDraftView();
      turnReference.finish();
      if (thread.canvasProgress === progress) thread.canvasProgress = null;
      if (thread.composerOwner === piOwner) {
        // 잠금을 기다리다 멈춘 실행은 활동 단계가 없다 — 신호로 「중단」을 보인다(상태줄 turnOk 와 같은 판단).
        // 검토를 기다리는 실행은 예전처럼 「검토 필요」로 둔다.
        const stopped = phase !== "검토 대기" && (phase === "중단" || piRun.signal.aborted);
        finishWorkCard({ ok: phase !== "실패" && !stopped, message: phase === "검토 대기" ? "검토 필요" : phase === "실패" ? "실패" : stopped ? "중단" : undefined }, thread);
      }
      syncTeamStopHandler();
      refreshAbortButton();
      syncGlassIdle();
      // 실행이 끝났다(성공·실패·중지 모두) — 사용자 말은 기록에 남기고 «실행 중» 표지는 걷는다.
      thread.pendingTails.delete(withInFlight);
      if (!auditRecorded && !thread.controller.auditHistory.includes(turnUserEntry)) {
        thread.controller.auditHistory.push(turnUserEntry);
      }
      persistThread(thread);
      const reportTargetLead = opts.delegatedLeadThread ?? leadThread;
      if (thread.leadWorkerId && !disposed && threads.get(reportTargetLead.id) === reportTargetLead) {
        const stopped = phase !== "검토 대기" && (phase === "중단" || piRun.signal.aborted);
        const settlementStatus = phase === "검토 대기"
          ? "review" as const
          : phase === "실패"
            ? "failed" as const
            : stopped
              ? "cancelled" as const
              : (phase === "완료" || (ranOk && !runThrew))
                ? "done" as const
                : "failed" as const;
        const reported = leadOrchestrator.reportWorkerSettled(
          thread.id,
          {
            status: settlementStatus,
            ...(lastWorkerAssistant ? { summary: lastWorkerAssistant.slice(0, 220) } : {}),
            ...(lastWorkerError ? { error: lastWorkerError.slice(0, 220) } : {}),
          },
          reportTargetLead.log,
        );
        if (reported) {
          reportTargetLead.controller.auditHistory.push({
            kind: "status",
            text: reported.auditText,
            at: new Date(now()).toISOString(),
          });
          persistThread(reportTargetLead);
          syncGlassIdle();
        }
      }
      if (thread === viewed) refreshComposerPlaceholderHook();
    }
    } finally {
      releaseThreadComposer(thread, piOwner, (value) => setThreadBusy(thread, value));
      syncTeamStopHandler();
      refreshAbortButton();
      refreshSendEnabled();
      syncGlassIdle();
    }
    // 질문·스토어 카드는 그 스레드 로그에 붙는다 — 숨은 동안 끝났으면 다시 볼 때 보인다.
    if (tilesetQuestion && !disposed && threads.get(thread.id) === thread) showTilesetChangeCard(thread, tilesetQuestion);
    if (storeCards.length && !disposed && threads.get(thread.id) === thread) showStoreCards(thread, storeCards);
  };
  const runPiTurn: typeof runPiTurnInner = (command, displayText, plan, opts) =>
    withActivePiForeground(() => runPiTurnInner(command, displayText, plan, opts));
  /**
   * 스토어 카드(aiStoreCard). 넣기·그리기·있는 타일 고르기는 후속 요청을 평소 전송 경로로 보낸다. 올리기·숨기기는 카드 안에서 끝난다.
   * 없는 기물 그리기 요청(generate_missing_object)은 이 턴의 것을 모두 한 묶음 카드로 — 공방 작업 줄에 함께 서서 동시에 그리고,
   * 다 넣으면 후속 요청 하나로 조수가 한꺼번에 놓는다. 그 밖의 스토어 카드는 예전처럼 마지막 하나.
   * 카드는 그 스레드 로그에 붙고, 「알아서 고르기」가 숨은 스레드에서 끝나도 그 스레드의 후속 턴으로 이어간다.
   */
  const showStoreCards = (thread: AiThread, requests: readonly StoreCardRequest[]): void => {
    const log = thread.log;
    const followUp = (text: string): void => {
      if (disposed || threads.get(thread.id) !== thread) return;
      if (thread === viewed && !input.value.trim() && !thread.turnBusy) {
        restoreComposer(text);
        void send();
        return;
      }
      if (thread.turnBusy) {
        thread.pendingSends.push({ kind: "pi", text, handoff: null, selection: null });
        refreshQueueIndicator();
        return;
      }
      void dispatchPiSend(thread, { text, handoff: null, selection: null });
    };
    const objectRequests = requests.filter(isObjectGenRequest);
    // 음악 카드는 장면마다 따로 오므로(「게임 음악 전부」) 한 카드로 묶는다 — 장면마다 한 곡을 고르고 한 번에 넣는다.
    const musicChoices = requests.filter((request): request is StoreMusicChoice => request.kind === "store-music-choice");
    const other = requests.filter((request) => !isObjectGenRequest(request) && request.kind !== "store-music-choice").at(-1);
    if (objectRequests.length) log.append(createObjectGenBatch(objectRequests, followUp));
    // 기본: 조수가 이미 넣었다 → 「넣었어요 (바꾸기)」 쪽지. 「먼저 묻기」를 켠 사용자에게만 고르는 카드.
    const askChoices = musicChoices.filter((choice) => !choice.autoInstall);
    const note = createStoreMusicNote(musicChoices.filter((choice) => choice.autoInstall), followUp);
    if (note) log.append(note);
    if (askChoices.length) log.append(createStoreMusicCard(askChoices, followUp));
    if (other) log.append(createStoreCard(other, followUp));
    followConversationLog(log);
  };
  /** 칩셋 계열 변경 질문 카드. 고르면 그 스레드의 승인 목록을 고치고 후속 요청을 평소 전송 경로로 보낸다. */
  const showTilesetChangeCard = (thread: AiThread, question: TilesetChangeQuestion): void => {
    const card = createTilesetChangeCard(store.getCurrent(), question, (decision) => {
      if (disposed || thread !== viewed) return;
      if (decision.approved && !thread.approvedTilesetFamilies.includes(decision.family)) {
        thread.approvedTilesetFamilies = [...thread.approvedTilesetFamilies, decision.family];
      }
      restoreComposer(decision.followUp);
      void send();
    });
    thread.log.append(card);
    followConversationLog(thread.log);
  };
  // do 레벨의 질문 발화를 읽기 전용으로 승격하는 분류 호출 — 세션 경로의 mode=question→ask 자동
  // 승격이 Pi 이관(2026-09-11)에서 빠져 「균형」 질문 턴에 쓰기 툴이 달려 갔다(2026-09-12 실측).
  // 분류가 지연·실패하면 다이얼 그대로 두는 쪽이 안전하므로 타임아웃을 짧게 둔다.
  let piIntentDeclarer: { declarer: IntentDeclarer; timeoutMs: number } | null = null;
  /** 평문 한 줄 → Pi 명령 + 실행 계획. 팀 비트는 설정에서, 읽기 전용·계획은 자율성 다이얼에서 온다. */
  type PlainPiTurn = { readonly command: ParsedPiCommand; readonly plan: PiRunPlan; readonly questionPromoted: boolean; readonly clarify?: string; readonly widenLine?: string; readonly widen?: ImagePlanScene; readonly initialToolNames?: readonly string[]; readonly intentNote?: string | null; readonly timing: TurnTimingRecorder };
  /** 그림 도안 먼저(설정, src/ai/imagePlan.ts): 넓힌 새 장소면 도안 한 장을 받아 첨 요청 그림으로 싣는다. 계정이 없거나 실패하면 한 줄만 남기고 도안 없이 짓는다. */
  const imagePlanImages = async (widen: PlainPiTurn["widen"], say: (line: string) => void, setLine: (text: string) => void = setStatus): Promise<{ readonly images: readonly string[]; readonly note?: string; readonly read?: ImagePlanRead | null }> => {
    if (!widen || loadAiConfig().imagePlanBuild === false) return { images: [] };
    setLine((loadAiConfig().imagePlanCandidates ?? 1) > 1 ? "그림 도안 여러 장 그려 고르는 중(약 1~2분)…" : "그림 도안 그리는 중(약 1분)…");
    const candidates = loadAiConfig().imagePlanCandidates ?? 1;
    const outcome = await requestImagePlanMockup(widen, undefined, candidates);
    console.info(`imagePlan: outcome=${outcome.kind} read=${outcome.kind === "mockup" && hasLayout(outcome.read) ? "ok" : outcome.kind === "mockup" && outcome.read ? "describe-only" : "none"}`);
    if (outcome.kind !== "mockup") { say(outcome.line); return { images: [] }; }
    if (outcome.pickLine) say(outcome.pickLine);
    if (outcome.readLine) say(outcome.readLine);
    return { images: [outcome.dataUrl], note: imagePlanBuildNote(widen, outcome.read), read: outcome.read };
  };
  /** 지은 뒤 도안과 맞대기(imagePlanFollowCheck.ts): 기준 아래면 없는 요소만 고치는 후속 요청을 평소 전송 경로로 한 번 보낸다. */
  const planFollowAfterTurn = async (before: Project, plan: { readonly images: readonly string[]; readonly read?: ImagePlanRead | null }, thread: AiThread): Promise<void> => {
    const planUrl = plan.images[0];
    if (!planUrl || disposed) return;
    const map = builtMapOf(before, store.getCurrent());
    if (!map) return;
    let sentFix = false;
    try {
      setStatusFor(thread, "지은 맵을 도안과 맞대는 중…");
      const result = await checkPlanFollow(store.getCurrent(), map, planUrl, plan.read ?? null);
      // 고침 요청은 입력창을 거쳐 보이는 스레드로 간다 — 그 사이 다른 스레드를 보고 있으면 두지 않는다.
      if (!result || disposed || thread !== viewed) return;
      const pct = Math.round(result.check.score * 100);
      console.info(`imagePlan: follow=${pct} layout=${result.check.layout} missing=${result.check.elements.filter((e) => e.mark !== "present").length}`);
      thread.logHost.appendBubble("system", result.fix ? `도안과 맞대 보니 ${pct}% 따랐어요 — 빠진 것만 고칠게요.` : `도안과 맞대 보니 ${pct}% 따랐어요.`);
      // 맞대는 동안 사용자가 입력창에 쓰고 있거나 다른 턴이 돌면 덮어쓰지 않고 고침 문장만 보여 준다(ultrabrain AMEND 6).
      if (result.fix && (input.value.trim() || thread.turnBusy)) thread.logHost.appendBubble("system", `고칠 것(보내려면 입력창에 붙여 넣으세요): ${result.fix}`);
      else if (result.fix) { restoreComposer(result.fix); sentFix = true; void send(); }
    } catch (error) {
      console.info(`imagePlan: follow check failed ${error instanceof Error ? error.message : String(error)}`);
    } finally {
      // 맞대는 사이 다른 턴이 시작됐거나 고침 턴을 보냈으면 그 턴의 상태를 덮지 않는다(AMEND2 6)
      if (!sentFix && !thread.turnBusy) setStatusFor(thread, "대기");
    }
  };
  const plainPiTurnInner = async (text: string, turnOptions?: {
    readonly team?: boolean;
    /** 같이 도는 실행(맵별 대기열)은 보낸 순간의 맵·선택으로 해석한다 — 사용자는 그 사이 다른 맵으로 옮겼을 수 있다. */
    readonly mapId?: string | null;
    readonly selection?: PanelMapContext["selection"];
    readonly resolvedScope?: EffectiveRegionScope | null;
    readonly onDeclaring?: () => void;
    /** 이 차례에 사용자가 붙인 참고 그림이 있다 — 모호한 요청을 무작위 장면으로 넓히지 않는다(plainTurn hasUserImages). */
    readonly hasUserImages?: boolean;
    /** 앞선 요청 메모를 읽을 대화 기록 — 대기열 실행은 보낸 대화의 것을 넘긴다. 없으면 보낸 스레드의 것. */
    readonly priorEntries?: readonly AuditEntry[];
    /** 보낸 스레드 — 앞선 요청 메모와 「의도 읽는 중」 상태가 이 스레드 것이다. 없으면 보이는 스레드. */
    readonly thread?: AiThread;
    readonly signal?: AbortSignal;
    /** 읽기 전용 검수 위임 등 — 분류와 프로젝트 초기화 단계부터 쓰기를 원천 차단한다. */
    readonly forceReadOnly?: boolean;
  }): Promise<PlainPiTurn> => {
    const thread = turnOptions?.thread ?? viewed;
    const identityAtClassify = projectIdentityId;
    const turnMapId = turnOptions?.mapId !== undefined ? turnOptions.mapId : editorState.get().currentMapId ?? null;
    // 기록기는 턴당 하나고 의도 선언부터 산다 — 사용자가 기다리는 시간은 엔터를 누른 순간부터고, 선언 한 번이
    // 실제로 1.2~7.5s 를 삼킨다(2026-09-16 실측). 이걸 벽시계 밖에 두면 표의 total 이 그만큼 짧게 나와
    // 「어느 단계도 오래 안 걸렸는데 턴은 느렸다」는 모순이 생긴다.
    const timing = createTurnTiming();
    const selection = turnOptions?.selection !== undefined ? turnOptions.selection : activeTurnSelection();
    // 장르 프리셋 첫 생성과 첫 MVP(빈 프로젝트에서 게임 하나)는 팀이다 — 단, 선택 영역 드래그 국소 작업은 팀으로 가로채지 않는다.
    const team = turnOptions?.team === true || (!selection && firstMvpRoute(store.getCurrent(), text).team);
    // 조수 v2(기본 켜짐): 의도 선언 모델 호출을 건너뛴다 — v2 는 실행 모델이 요청을 짓기 명세로 바로 해석한다(src/ai/v2).
    if (isAssistantV2Enabled() && !team) {
      // 앞선 요청을 메모로 싣는다 — 실행마다 새 세션이라 「처음에 부탁한 대로」가 가리킬 곳이 없었다(J70).
      const priorNote = priorRequestsNote(turnOptions?.priorEntries ?? threadEntries(thread), text);
      // 영역에 시킨 턴이면 그 사각형을 알린다 — v2 는 의도 선언(범위 노트)을 건너뛰어 「여기 상점」의 「여기」가 모델에 닿지 않았다.
      const selProject = store.getCurrent();
      const selTilesetId = selection ? selProject.maps[selection.mapId]?.tilesetId ?? null : null;
      const resolvedScope = turnOptions?.resolvedScope !== undefined
        ? turnOptions.resolvedScope
        : selection ? resolveEffectiveRegionScope(selProject, selection.mapId, selection) : null;
      const regionNote = selection ? formatV2RegionNote({ mapId: selection.mapId, region: selection }, text, selTilesetId, resolvedScope) : null;
      const intentNote = [priorNote, regionNote].filter((note): note is string => !!note).join("\n") || null;
      return { command: plainPiCommand(text, "single", turnMapId), plan: { ...resolvePiRunPlan(turnOptions?.forceReadOnly ? resolveAutonomy("readonly") : currentAutonomy()), routingAudit: "assistant-v2" }, questionPromoted: false, intentNote, timing };
    }
    timing.start("intent");
    // 순수 부분(선언 → 계획·노출 툴·의도 노트)은 plainTurn.ts 가 소유한다 — 헤드리스 생성기(scripts/qa-game/gen.mts)와 같은 함수다.
    let classified: Awaited<ReturnType<typeof classifyPlainPiTurn>>;
    try {
      classified = await classifyPlainPiTurn({
        project: store.getCurrent(),
        text,
        projectKey: aiProjectRunKey(),
        currentMapId: turnMapId,
        selection: (turnOptions?.selection !== undefined ? turnOptions.selection : activeTurnSelection()) ?? null,
        selectedEvent: selectedEventFact(store.getCurrent(), turnMapId, editorState.get().selectedEventId, editorState.get().selectedEventPageId),
        hasActivePlan: workPlanSurfaceState?.active === true,
        autonomy: turnOptions?.forceReadOnly ? resolveAutonomy("readonly") : currentAutonomy(),
        // 로컬 CLI 엔진은 차례마다 CLI 프로세스를 새로 띄운다(실측 2026-10-20: codex exec 한 줄 답도 약 17초) — 30초 벽이면 의도 선언이 자주 잘린다.
        // 재시도(attempt 2)는 벽을 세 배로 — 느린 추론 공급자(DeepSeek 등)가 30초 벽에 턴을 통째로 잃었다(2026-10-25 Salad S2).
        declarer: (attempt?: number) => {
          const timeoutMs = (isLocalCliProviderId(loadAiConfig().providerId) ? 120_000 : 30_000) * (attempt && attempt > 1 ? 3 : 1);
          if (piIntentDeclarer?.timeoutMs !== timeoutMs) piIntentDeclarer = { timeoutMs, declarer: createLlmIntentDeclarer({ timeoutMs, coverageAudit: false }) };
          return piIntentDeclarer.declarer;
        },
        // 프리셋 첫 생성은 설정과 무관하게 팀이다 — 읽기 전용 다이얼이면 classifyPlainPiTurn 이 여전히 단독으로 내린다.
        piTeam: team || (loadAiConfig().piTeam ?? DEFAULT_PI_TEAM),
        onDeclaring: turnOptions?.onDeclaring ?? (() => setStatusFor(thread, "의도 읽는 중…")),
        contextWindow: resolveContextWindow(modelForRole(loadAiConfig(), "deep").model),
        ...(turnOptions?.hasUserImages ? { hasUserImages: true } : {}),
      });
    } finally {
      // 선언이 던진 턴도 그 구간이 얼마였는지 남긴다 — 해석 실패가 그 턴의 지연 전부인 경우가 있다.
      timing.end("intent");
    }
    // 포켓몬 낱말이 없어도 몬스터 수집 의도면 손대지 않은 빈 시작 맵을 몬스터 키트로 옮겨 열고 장르 잠금(monster-collect)을 건다 — 칩셋 계열은 첫 맵에서 정해진다.
    // 이미 다른 계열 맵이 있는 프로젝트는 건드리지 않는다(applyMonsterIntentStart). 분류 중 프로젝트가 바뀌었으면 새 프로젝트를 건드리지 않는다.
    if (!turnOptions?.forceReadOnly && !disposed && !turnOptions?.signal?.aborted && projectIdentityId === identityAtClassify && threads.get(thread.id) === thread && classified.monsterKit && needsMonsterKitStart(store.getCurrent())) {
      store.update((draft) => { applyMonsterIntentStart(draft); }, { scope: "project", label: "몬스터 수집 의도: 시작 맵을 몬스터 키트로 + 장르 잠금", origin: "system" });
    }
    return {
      command: plainPiCommand(text, classified.mode, turnMapId),
      plan: classified.plan,
      questionPromoted: classified.questionPromoted,
      ...(classified.clarify ? { clarify: classified.clarify } : {}),
      ...(classified.widen ? { widenLine: classified.widen.startLine, widen: { subject: classified.widen.subject, label: classified.widen.label, traits: classified.widen.traits } } : {}),
      ...(classified.initialToolNames ? { initialToolNames: classified.initialToolNames } : {}),
      intentNote: classified.intentNote,
      timing,
    };
  };
  const plainPiTurn: typeof plainPiTurnInner = (text, turnOptions) =>
    withActivePiForeground(() => plainPiTurnInner(text, turnOptions));
  // ── 맵별 실행(aiMapRunQueue) ──
  // 각 스레드는 자기 집 맵(homeMapId)의 표를 대기열에 올리고 자기 로그에서 돈다 — 다른 맵이면 동시에 돌고,
  // 같은 맵이면 앞 스레드가 끝날 때까지 기다린다(맵 하나에 조수 한 명).
  const acquireThreadMapSlot = (
    thread: AiThread,
    mapKey: string,
    label: string,
    exclusive: boolean,
    foreground: boolean,
    region: MapRunRegion | null = null,
  ): {
    readonly ticket: MapRunTicket;
    readonly waitForStart: () => Promise<{ readonly signal: AbortSignal; readonly release: () => void } | null>;
  } => {
    const queue = mapRunQueue();
    let releaseSlot: () => void = () => {};
    const done = new Promise<void>((resolve) => { releaseSlot = resolve; });
    let resolveStart: ((slot: { readonly signal: AbortSignal; readonly release: () => void } | null) => void) | null = null;
    let startedSlot: { readonly signal: AbortSignal; readonly release: () => void } | null | undefined = undefined;
    const settleStart = (value: { readonly signal: AbortSignal; readonly release: () => void } | null): void => {
      if (startedSlot !== undefined) return;
      startedSlot = value;
      resolveStart?.(value);
    };
    let ticket!: MapRunTicket;
    const unsubscribe = queue.subscribe(() => {
      if (!ticket) return;
      if (ticket.status === "cancelled" || ticket.status === "failed" || ticket.status === "done") {
        thread.ticketIds.delete(ticket.id);
        thread.ticketReleases.delete(ticket.id);
        unsubscribe();
        settleStart(null);
      }
    });
    ticket = queue.enqueue({
      mapKey,
      label,
      exclusive,
      ...(region ? { region } : {}),
      ...(foreground ? { force: true } : {}),
      threadId: thread.id,
      start: (started, signal) => {
        if (signal.aborted || disposed || threads.get(thread.id) !== thread) {
          thread.ticketIds.delete(started.id);
          thread.ticketReleases.delete(started.id);
          unsubscribe();
          settleStart(null);
          return Promise.resolve();
        }
        const onQueueAbort = (): void => { abortThreadTurn(thread); };
        signal.addEventListener("abort", onQueueAbort, { once: true });
        let released = false;
        const release = (): void => {
          if (released) return;
          released = true;
          signal.removeEventListener("abort", onQueueAbort);
          thread.ticketIds.delete(started.id);
          thread.ticketReleases.delete(started.id);
          unsubscribe();
          releaseSlot();
        };
        thread.ticketReleases.set(started.id, release);
        settleStart({ signal, release });
        return done;
      },
    });
    thread.ticketIds.add(ticket.id);
    if (ticket.status === "cancelled" || ticket.status === "failed") {
      thread.ticketIds.delete(ticket.id);
      thread.ticketReleases.delete(ticket.id);
      unsubscribe();
      settleStart(null);
    }
    return {
      ticket,
      waitForStart: () => startedSlot !== undefined
        ? Promise.resolve(startedSlot)
        : new Promise((resolve) => { resolveStart = resolve; }),
    };
  };
  // 해석 실패 말풍선: 사람 문장 + 「다시 시도」·「AI 설정 열기」, 서버 원문은 접힌 상세(C-73).
  const appendIntentFailure = (reason: string, shown: string, thread: AiThread = viewed): void => {
    const failure = describeAiFailure(reason);
    const quotaProviderId = failure.kind === "quota" ? parseOhMyPiProvider(loadAiConfig().providerId) : null;
    const quotaProvider = quotaProviderId ? getOhMyPiProvider(quotaProviderId)?.label ?? quotaProviderId : undefined;
    if (quotaProvider) {
      reportTransportHealth(false, 429, reason);
      setStatusFor(thread, quotaStatusLine(quotaProvider));
    }
    // 한도·로그인·네트워크는 원인이 이미 문장이다 — 「지시를 해석하지 못했습니다」 를 앞에 붙이면 원인이 아닌 것처럼 읽힌다.
    const cause = quotaProvider ? failure.summary.replace("이 AI 계정의", `${quotaProvider} 연결의`) : failure.summary;
    const bubble = thread.logHost.appendBubble("system", failure.kind === "other" ? `지시를 해석하지 못했습니다. ${cause}` : cause);
    mountAiFailureActions(bubble, {
      failure,
      onRetry: () => {
        if (!input.value.trim()) input.value = shown;
        syncInputHeight();
        void send();
      },
      onOpenSettings: () => openAiSettings("first"),
    });
  };
  const threadTitleOf = (threadId: string): string => knownThreadTitle(threadId) ?? "다른 스레드";
  const leadHistoryNote = (entries: readonly AuditEntry[]): string | null => {
    const lines: string[] = [];
    for (const entry of entries) {
      if (entry.kind === "user") {
        lines.push(`- 사용자: ${entry.text.replace(/\s+/gu, " ").trim().slice(0, 260)}`);
      } else if (entry.kind === "assistant") {
        lines.push(`- 리드: ${entry.text.replace(/\s+/gu, " ").trim().slice(0, 260)}`);
      } else if (entry.kind === "status" && /^\[(완료|실패|취소됨|검토 대기|워커 )/u.test(entry.text)) {
        lines.push(`- 보고: ${entry.text.replace(/\s+/gu, " ").trim().slice(0, 260)}`);
      }
    }
    const recent = lines.slice(-16);
    if (recent.length === 0) return null;
    return `[이전 리드 대화 및 워커 보고]\n${recent.join("\n")}`;
  };
  const dispatchPiSendInner = async (thread: AiThread, req: {
    readonly text: string;
    readonly closedDecisionNote?: string;
    readonly handoff: { readonly display: string; readonly full: string; readonly team?: boolean; readonly images?: readonly string[] } | null;
    readonly selection: PanelMapContext["selection"];
    readonly delegatedWorker?: { readonly workerId: string; readonly role: "builder" | "reviewer"; readonly ownerLeadThread?: AiThread };
  }): Promise<void> => {
    if (disposed || threads.get(thread.id) !== thread) return;
    warmDialogueMeasurerOnce();
    const say = (role: AiBubbleRole, line: string): HTMLElement => thread.logHost.appendBubble(role, line);
    const pendingClarify = thread.pendingClarify;
    const clarified = pendingClarify && !req.handoff && req.text && !req.text.startsWith("/")
      ? clarifyFollowUpText(pendingClarify.text, pendingClarify.question, req.text)
      : null;
    thread.pendingClarify = null;
    const baseText = clarified ?? req.handoff?.full ?? req.text;
    const shown = req.handoff || clarified ? req.text : baseText;
    const runText = req.closedDecisionNote ? `${baseText}\n\n${req.closedDecisionNote}` : baseText;
    const project = store.getCurrent();
    const delegatedWorkerId = req.delegatedWorker?.workerId ?? thread.leadWorkerId ?? null;
    const delegatedRole = req.delegatedWorker?.role ?? thread.leadWorkerRole;
    const delegatedOwnerLead = req.delegatedWorker?.ownerLeadThread
      ?? (thread.leadOwnerThreadId ? threads.get(thread.leadOwnerThreadId) : undefined);
    const isDelegated = Boolean(delegatedWorkerId);
    const isLead = isLeadThread(thread) && !isDelegated;
    if (isDelegated && thread.homeMapId && !project.maps[thread.homeMapId]) {
      const reason = `대상 맵('${thread.homeMapId}')이 삭제되어 위임 작업을 시작할 수 없습니다.`;
      say("system", reason);
      const targetLead = delegatedOwnerLead ?? leadThread;
      if (delegatedWorkerId && !disposed && threads.get(targetLead.id) === targetLead) {
        const reported = leadOrchestrator.reportWorkerSettled(thread.id, { status: "failed", error: reason }, targetLead.log);
        if (reported) {
          targetLead.controller.auditHistory.push({ kind: "status", text: reported.auditText, at: new Date(now()).toISOString() });
          persistThread(targetLead);
          syncGlassIdle();
        }
      }
      return;
    }
    const rawCurrentMapId = editorState.get().currentMapId;
    const currentMapId = rawCurrentMapId && project.maps[rawCurrentMapId] ? rawCurrentMapId : null;
    const runMapId = isLead
      ? currentMapId
      : (thread.homeMapId && project.maps[thread.homeMapId] ? thread.homeMapId : null);
    const mapKey = runMapId ?? "__project__";
    const turnSelection = req.selection && (isLead || runMapId === null || req.selection.mapId === runMapId) ? req.selection : null;
    let resolvedScope = !isLead && turnSelection ? resolveEffectiveRegionScope(project, turnSelection.mapId, turnSelection) : null;
    let effectiveTurnRegion = resolvedScope?.effective ?? (turnSelection ? { x: turnSelection.x, y: turnSelection.y, width: turnSelection.width, height: turnSelection.height } : null);
    thread.regionTurn = !isLead && turnSelection && effectiveTurnRegion
      ? {
        mapId: turnSelection.mapId,
        region: effectiveTurnRegion,
        selectedRegion: { x: turnSelection.x, y: turnSelection.y, width: turnSelection.width, height: turnSelection.height },
        instruction: shown,
      }
      : null;
    thread.regionWarnings = [];
    const explicit = isDelegated ? null : parsePiCommand(runText, project, runMapId);
    const isWelcomeHandoff = Boolean(req.handoff && req.handoff.full.trim() !== req.handoff.display.trim());
    const isLeadOrchestrationTurn = isLead && !explicit && req.handoff?.team !== true && !isWelcomeHandoff;
    // 프로젝트 전체 위임(runMapId === null)은 reviewer 포함해 대기열에서도 exclusive 로 줄 세워
    // 앞선 빌더 완료 뒤 최신 스냅샷에서 검수하게 한다(leadOrchestrator queuedBehind·mapRunLocks 와 일치).
    const exclusive = isLeadOrchestrationTurn
      ? false
      : isDelegated
        ? (runMapId === null)
        : (req.handoff?.team === true || explicit?.mode === "team"
          || loadAiConfig().piTeam === true || isGenrePresetBriefRequest(baseText) || firstMvpRoute(project, baseText).team);
    const namesOtherMap = explicit?.mapIds.some((id) => id !== runMapId) ?? false;
    let runRegion: MapRunRegion | null = !isLeadOrchestrationTurn && !exclusive && turnSelection && effectiveTurnRegion && turnSelection.mapId === runMapId && !namesOtherMap
      ? effectiveTurnRegion
      : null;
    const withRunRegion = (cmd: ParsedPiCommand): ParsedPiCommand =>
      runRegion && runMapId && cmd.mode !== "team" && !cmd.mapIds.some((id) => id !== runMapId)
        ? { ...cmd, region: { mapId: runMapId, ...runRegion } }
        : cmd;
    const queue = mapRunQueue();
    const otherBlocking = isLeadOrchestrationTurn ? [] : openAssistantDecisions().filter((d) => {
      if (d.threadId === undefined || d.threadId === thread.id) return false;
      if (exclusive || d.runKey === undefined || d.runKey === "*") return true;
      if (d.runKey !== mapKey) return false;
      if (runRegion && d.region) return mapRunRegionsOverlap(runRegion, d.region);
      return true;
    });
    const canClaimForeground = !isDelegated && !isLeadOrchestrationTurn
      && teamBusOwner === null && thread === viewed
      && queue.forMap(mapKey, runRegion ?? undefined).length === 0 && !(exclusive && queue.running().length > 0)
      && queue.running().length < MAP_RUN_CONCURRENCY;
    if (canClaimForeground) teamBusOwner = thread;
    const slot = isLeadOrchestrationTurn
      ? null
      : acquireThreadMapSlot(thread, mapKey, shown, exclusive, canClaimForeground, runRegion);
    if (delegatedWorkerId && slot) {
      leadOrchestrator.attachTicket(delegatedWorkerId, slot.ticket.id);
    }
    thread.foregroundRunKey = isLeadOrchestrationTurn ? undefined : (exclusive ? "*" : mapKey);
    thread.foregroundRunRegion = isLeadOrchestrationTurn ? undefined : (runRegion ?? undefined);
    const turnGate = new AbortController();
    const turnOwner = claimThreadComposer(thread, turnGate, (value) => setThreadBusy(thread, value));
    thread.abortNoticeShown = false;
    refreshAbortButton();
    syncTeamStopHandler();
    thread.workCardTitle = shown.replace(/\s+/gu, " ").trim().slice(0, 48);
    say("user", shown);
    if (otherBlocking.length > 0) {
      const holder = otherBlocking[otherBlocking.length - 1]!;
      const holderId = holder.threadId!;
      const holderTitle = threadTitleOf(holderId);
      const notice = say("system", `「${holderTitle}」 스레드의 확인 카드(「${holder.title}」)가 이 맵에서 답변을 기다리고 있어요. 답한 뒤 이어서 진행됩니다.`);
      notice.append(el("div", {
        class: "ai-retry-row",
        children: [
          el("button", {
            class: "ai-assistant-action",
            text: `「${holderTitle}」 열기`,
            attrs: { type: "button" },
            dataset: { testid: "ai-open-blocking-thread" },
            on: { click: () => { void openPanelThread(holderId); } },
          }),
        ],
      }));
    }
    if (!isLeadOrchestrationTurn) ensureWorkCard(thread);
    syncGlassIdle();
    const turnContext = turnMapContext(runMapId);
    const turnUserEntry: AuditEntry = { kind: "user", text: shown || baseText, at: new Date().toISOString(), context: turnContext };
    const preKey = crypto.randomUUID();
    const preJournal: PiRunJournal = {
      key: preKey,
      task: runText,
      ...(shown && shown !== runText ? { shown } : {}),
      mode: exclusive ? "team" : "single",
      ...(runMapId ? { mapIds: [runMapId] } : {}),
      startedAt: Date.now(),
      provider: currentProviderId(),
      model: loadAiConfig().model,
    };
    const queuedTail = (entries: readonly AuditEntry[]): AuditEntry[] => [
      ...(entries.includes(turnUserEntry) ? entries : [...entries, turnUserEntry]),
      { kind: "status", text: inFlightMarkerText(preJournal), at: turnUserEntry.at },
    ];
    thread.pendingTails.add(queuedTail);
    persistThread(thread);
    if (thread === viewed) refreshComposerPlaceholderHook();
    if (slot && slot.ticket.status === "waiting") {
      setStatusFor(thread, "앞 작업 끝나는 중…");
    }
    let progress: AiCanvasProgress | null = null;
    let claimedSlot: { readonly signal: AbortSignal; readonly release: () => void } | null = null;
    let settledInRunPiTurn = false;
    let waitingClarify = false;
    let earlySettlement: { readonly status: "done" | "review" | "failed" | "cancelled"; readonly summary?: string; readonly error?: string } | null = null;
    try {
      if (slot) {
        claimedSlot = await slot.waitForStart();
        if (!claimedSlot || turnGate.signal.aborted || disposed || threads.get(thread.id) !== thread) {
          earlySettlement = { status: "cancelled" };
          if (!disposed && threads.get(thread.id) === thread) {
            if (!thread.abortNoticeShown) {
              thread.logHost.appendBubble("system", "사용자가 중단했습니다.");
              thread.abortNoticeShown = true;
            }
            finishWorkCard({ ok: false, message: "중단" }, thread);
            setStatusFor(thread, "대기");
          }
          return;
        }
        // 대기열에서 앞선 워커를 기다리는 사이 대상 맵이 삭제됐으면 깨진 ID로 실행하지 않고 즉시 실패 보고한다.
        const freshProject = store.getCurrent();
        if (runMapId && !freshProject.maps[runMapId]) {
          const reason = `대상 맵('${runMapId}')이 대기 중 삭제되어 작업을 진행할 수 없습니다.`;
          earlySettlement = { status: "failed", error: reason };
          say("system", reason);
          finishWorkCard({ ok: false, message: "실패" }, thread);
          setStatusFor(thread, "대기");
          return;
        }
        // 대기열에서 기다리는 동안 앞선 워커가 맵을 바꿨을 수 있으므로 영역 범위를 최신 프로젝트 기준으로 다시 계산한다.
        if (!isLead && turnSelection && freshProject.maps[turnSelection.mapId]) {
          resolvedScope = resolveEffectiveRegionScope(freshProject, turnSelection.mapId, turnSelection);
          effectiveTurnRegion = resolvedScope?.effective ?? { x: turnSelection.x, y: turnSelection.y, width: turnSelection.width, height: turnSelection.height };
          runRegion = !isLeadOrchestrationTurn && !exclusive && effectiveTurnRegion && turnSelection.mapId === runMapId && !namesOtherMap
            ? effectiveTurnRegion
            : null;
          thread.regionTurn = {
            mapId: turnSelection.mapId,
            region: effectiveTurnRegion,
            selectedRegion: { x: turnSelection.x, y: turnSelection.y, width: turnSelection.width, height: turnSelection.height },
            instruction: shown,
          };
          thread.foregroundRunRegion = isLeadOrchestrationTurn ? undefined : (runRegion ?? undefined);
        }
      }
      progress = startThreadCanvasProgress(thread, shown);
      thread.canvasProgress = progress;
      await progress.paint();
      if (turnGate.signal.aborted || disposed || threads.get(thread.id) !== thread || thread.canvasProgress !== progress) {
        earlySettlement = { status: "cancelled" };
        return;
      }
      if (isLeadOrchestrationTurn) {
        const ownerIdentity = projectIdentityId;
        const historyNote = leadHistoryNote(threadEntries(thread));
        settledInRunPiTurn = true;
        await runPiTurn(
          { mode: "single", mapIds: [], task: runText },
          shown,
          { readOnly: true, planOnly: false, maxTurns: 16, thinkingLevel: "medium" },
          {
            thread,
            slotClaimed: true,
            echoed: true,
            runMapId,
            leadOrchestrator: true,
            leadWorkers: leadOrchestrator.snapshot(),
            ...(turnSelection ? { leadSelection: turnSelection } : {}),
            ...(historyNote ? { intentNote: historyNote } : {}),
            onLeadAction: (action) => handleLeadActionHook(action, thread, ownerIdentity),
            preTurnUserEntry: turnUserEntry,
            preTail: queuedTail,
            ...(req.handoff ? { sentText: baseText } : {}),
            ...(req.handoff?.images?.length ? { images: req.handoff.images } : {}),
          },
        );
        if (!thread.turnBusy) finishWorkCard({ ok: true }, thread);
        return;
      }
      const independentMapIds = isDelegated && runMapId
        ? Object.keys(store.getCurrent().maps).filter((id) => id !== runMapId)
        : undefined;
      if (explicit) {
        settledInRunPiTurn = true;
        await runPiTurn(withRunRegion(explicit), shown, null, {
          thread, slotClaimed: true, echoed: true, runMapId, ...(slot ? { slotTicket: slot.ticket } : {}),
          ...(independentMapIds?.length ? { independentMapIds } : {}),
          preTurnUserEntry: turnUserEntry, preTail: queuedTail,
          ...(req.handoff ? { sentText: baseText } : {}),
          ...(req.handoff?.images?.length ? { images: req.handoff.images } : {}),
        });
        return;
      }
      let classified: PlainPiTurn;
      try {
        classified = await plainPiTurn(runText, {
          thread, mapId: runMapId, selection: turnSelection, resolvedScope, signal: turnGate.signal,
          ...(delegatedRole === "reviewer" ? { forceReadOnly: true } : {}),
          ...(req.handoff?.team ? { team: true } : {}),
          ...(req.handoff?.images?.length ? { hasUserImages: true } : {}),
        });
      } catch (error) {
        const reason = error instanceof Error ? error.message : String(error);
        earlySettlement = { status: "failed", error: reason.slice(0, 220) };
        if (thread.composerOwner !== turnOwner || disposed || threads.get(thread.id) !== thread) return;
        if (turnSelection) restoreSubmittedSelectionIfUntouched(turnSelection);
        finishWorkCard({ ok: false, message: aiFailureTitle(describeAiFailure(reason).kind) }, thread);
        refreshSendEnabled();
        setStatusFor(thread, "대기");
        void recordPiIntentFailure({ instruction: baseText, error: reason, mapId: runMapId, model: loadAiConfig().model });
        appendIntentFailure(reason, shown, thread);
        return;
      }
      if (turnGate.signal.aborted || disposed || threads.get(thread.id) !== thread) {
        earlySettlement = { status: "cancelled" };
        return;
      }
      if (classified.clarify) {
        if (turnSelection) restoreSubmittedSelectionIfUntouched(turnSelection);
        thread.pendingClarify = { text: baseText, question: classified.clarify };
        say("assistant", clarifyForChat(classified.clarify));
        renderQuickReplies(classified.clarify, thread);
        finishWorkCard({ ok: true, message: "되묻기" }, thread);
        setStatusFor(thread, "대기");
        if (delegatedWorkerId) {
          waitingClarify = true;
          leadOrchestrator.markWorkerClarifying(thread.id, classified.clarify);
        }
        return;
      }
      const beforeWorkCard = (line: HTMLElement): void => {
        const card = thread.workCard;
        if (card && card.root.parentElement === thread.log) card.root.before(line);
      };
      if (classified.widenLine) beforeWorkCard(say("assistant", classified.widenLine));
      const planImages = await imagePlanImages(classified.widen, (note) => beforeWorkCard(say("system", note)), (line) => setStatusFor(thread, line));
      if (turnGate.signal.aborted || disposed || threads.get(thread.id) !== thread) {
        earlySettlement = { status: "cancelled" };
        return;
      }
      const turnImages = [...(req.handoff?.images ?? []), ...planImages.images];
      const beforePlanTurn = planImages.images.length ? structuredClone(store.getCurrent()) : null;
      const workerCommand: ParsedPiCommand = isDelegated
        ? {
          ...withRunRegion(classified.command),
          mode: "single",
          ...(runMapId ? { mapIds: [runMapId], scopedByUser: true } : {}),
        }
        : withRunRegion(classified.command);
      // reviewer 위임은 항상 읽기 전용으로 제한하고, builder 위임은 사용자의 자율성(readOnly/planOnly) 제한을 덮어쓰지 않는다.
      const effectivePlan: PiRunPlan = isDelegated && delegatedRole === "reviewer"
        ? { ...classified.plan, readOnly: true, planOnly: false }
        : classified.plan;
      settledInRunPiTurn = true;
      await runPiTurn(workerCommand, shown, effectivePlan, {
        thread, questionPromoted: classified.questionPromoted, slotClaimed: true, echoed: true, runMapId,
        ...(slot ? { slotTicket: slot.ticket } : {}),
        ...(delegatedOwnerLead ? { delegatedLeadThread: delegatedOwnerLead } : {}),
        ...(independentMapIds?.length ? { independentMapIds } : {}),
        preTurnUserEntry: turnUserEntry, preTail: queuedTail,
        ...(classified.initialToolNames ? { initialToolNames: classified.initialToolNames } : {}),
        intentNote: planImages.note ? [planImages.note, classified.intentNote].filter(Boolean).join("\n\n") : classified.intentNote,
        timing: classified.timing,
        ...(req.handoff ? { sentText: baseText } : {}),
        ...(turnImages.length ? { images: turnImages } : {}),
      });
      if (!thread.turnBusy) finishWorkCard({ ok: true }, thread);
      if (beforePlanTurn) void planFollowAfterTurn(beforePlanTurn, planImages, thread);
    } catch (error) {
      // runPiTurn 이 거절해도 잠금 finally 는 돈다. 여기서 삼키지 않으면 클릭 핸들러의 약속이 미처리 거절이 된다.
      const msg = error instanceof Error ? error.message : String(error);
      earlySettlement ??= { status: "failed", error: msg.slice(0, 220) };
      if (!disposed && threads.get(thread.id) === thread) {
        say("system", `실행하지 못했습니다: ${msg}`);
      }
    } finally {
      thread.pendingTails.delete(queuedTail);
      if (!settledInRunPiTurn && !disposed && threads.get(thread.id) === thread) {
        if (!thread.controller.auditHistory.includes(turnUserEntry)) {
          thread.controller.auditHistory.push(turnUserEntry);
        }
        persistThread(thread);
      }
      const earlyReportLead = delegatedOwnerLead ?? leadThread;
      if (delegatedWorkerId && !settledInRunPiTurn && !waitingClarify && !disposed && threads.get(earlyReportLead.id) === earlyReportLead) {
        const outcome = earlySettlement ?? { status: turnGate.signal.aborted ? "cancelled" as const : "failed" as const };
        const reported = leadOrchestrator.reportWorkerSettled(thread.id, outcome, earlyReportLead.log);
        if (reported) {
          earlyReportLead.controller.auditHistory.push({
            kind: "status",
            text: reported.auditText,
            at: new Date(now()).toISOString(),
          });
          persistThread(earlyReportLead);
          syncGlassIdle();
        }
      }
      claimedSlot?.release();
      progress?.finish();
      if (progress && thread.canvasProgress === progress) {
        thread.canvasProgress = null;
      }
      // runPiTurn 이 이 턴의 잠금을 이미 풀었으면 소유 번호는 0 이다. 그 경우에도 전면 표시를 걷는다.
      // 더 새 번호가 있으면 그 턴의 표시는 둔다.
      if (thread.composerOwner === turnOwner || thread.composerOwner === 0) {
        if (teamBusOwner === thread) teamBusOwner = null;
        thread.foregroundRunKey = undefined;
        thread.foregroundRunRegion = undefined;
      }
      releaseThreadComposer(thread, turnOwner, (value) => setThreadBusy(thread, value));
      syncTeamStopHandler();
      refreshAbortButton();
      refreshSendEnabled();
      if (!disposed && threads.get(thread.id) === thread && !turnGate.signal.aborted && !thread.turnBusy && thread.pendingSends.length > 0) {
        drainPendingSends(thread);
      }
    }
  };
  const dispatchPiSend: typeof dispatchPiSendInner = (thread, req) =>
    withActivePiForeground(() => dispatchPiSendInner(thread, req));
  // 리드의 `delegate_worker` / `cancel_worker` 액션 처리 — 독립 워커 스레드를 백그라운드 병렬 실행한다.
  handleLeadActionHook = (action: LeadActionEvent, ownerThread: AiThread, ownerIdentity: string): void => {
    if (disposed || projectIdentityId !== ownerIdentity || threads.get(ownerThread.id) !== ownerThread) return;
    if (action.kind === "cancel") {
      leadOrchestrator.cancelWorker(action.workerId);
      return;
    }
    const project = store.getCurrent();
    // 리드가 턴 도중 참조한 맵이 그 사이 삭제됐으면 프로젝트 전체로 넓히지 않고 즉시 실패 보고한다.
    if (action.mapId && !project.maps[action.mapId]) {
      const failedThreadId = `missing_${action.workerId}`;
      const missingAction = { ...action, mapId: null };
      leadOrchestrator.registerDelegation(missingAction, failedThreadId, ownerThread.log);
      const reported = leadOrchestrator.reportWorkerSettled(
        failedThreadId,
        { status: "failed", error: `대상 맵('${action.mapId}')이 삭제되어 위임 작업을 시작할 수 없습니다.` },
        ownerThread.log,
      );
      if (reported) {
        ownerThread.controller.auditHistory.push({ kind: "status", text: reported.auditText, at: new Date(now()).toISOString() });
        persistThread(ownerThread);
      }
      syncGlassIdle();
      return;
    }
    const targetMapId = action.mapId ?? null;
    const workerRole = action.role ?? "builder";
    const workerThread = newThread({
      id: genId("conv"),
      scope: scopeOf(ownerThread),
      homeMapId: targetMapId,
      homeDecided: true,
      role: "worker",
      leadWorkerId: action.workerId,
      leadWorkerRole: workerRole,
      leadOwnerThreadId: ownerThread.id,
      customTitle: action.title,
    });
    leadOrchestrator.registerDelegation(action, workerThread.id, ownerThread.log);
    syncGlassIdle();
    const workerSelection = targetMapId && action.region
      ? { mapId: targetMapId, ...action.region }
      : null;
    void dispatchPiSend(workerThread, {
      text: action.task,
      handoff: null,
      selection: workerSelection,
      delegatedWorker: { workerId: action.workerId, role: workerRole, ownerLeadThread: ownerThread },
    });
  };
  /**
   * 영역 드래그 지시가 현재 스레드를 이어 쓸지, 새 스레드로 분기할지 결정한다.
   * - 다른 맵 스레드·작업/대기 중인 스레드면 분기한다.
   * - 이미 이전 턴이 있는 유휴 스레드라도 같은 영역의 재시도·고치기면 이어 쓰고, 다른 영역을 새로 드래그한 경우에만 분기한다.
   */
  const shouldBranchRegionThread = (thread: AiThread, mapId: string, region: MapRunRegion): boolean => {
    if (thread.homeDecided && thread.homeMapId !== mapId) return true;
    if (thread.turnBusy || thread.pendingSends.length > 0) return true;
    if (isBlankIdleThread(thread)) return false;
    const prev = thread.regionTurn;
    const sameBox = (box: MapRunRegion | undefined): boolean => Boolean(
      box
      && box.x === region.x
      && box.y === region.y
      && box.width === region.width
      && box.height === region.height,
    );
    if (prev && prev.mapId === mapId && (sameBox(prev.selectedRegion) || sameBox(prev.region))) {
      return false;
    }
    return true;
  };
  const send = async (): Promise<void> => {
    // 보이는 스레드로 보낸다 — 분류를 기다리는 사이 다른 스레드를 봐도 이 턴은 끝까지 이 스레드 것이다.
    let thread = viewed;
    const typed = input.value.trim();
    // 입력창에 담긴 핸드오프를 그대로 보낼 때만 전체 지시문으로 바꾼다. 말풍선은 사용자가 본 문장이다.
    const handoff = composerHandoff && composerHandoff.display === typed ? composerHandoff : null;
    const previewText = handoff?.full ?? typed;
    if (!previewText) {
      // 조용한 return 은 "버튼이 고장났나" 로 읽혔다. 무엇이 부족한지 말하고 초점을 준다.
      toast("보낼 지시를 입력하세요", "info");
      try {
        input.focus();
      } catch {
        // headless DOM may not implement focus
      }
      return;
    }
    if (!ensureConfigReadyForSend()) return;
    const turnSelection = activeTurnSelection();
    // 영역 드래그로 시킨 일은 이미 작업 중인 워커 스레드(또는 다른 맵 워커 스레드)에 줄 세우지 않고 새 스레드로 분기한다.
    // 리드 입력창에서 직접 보낸 경우에는 리드 세션을 벗어나지 않고 선택 영역을 leadSelection 컨텍스트로 넘긴다.
    if (!isLeadThread(thread) && turnSelection && store.getCurrent().maps[turnSelection.mapId]) {
      if (shouldBranchRegionThread(thread, turnSelection.mapId, turnSelection)) {
        thread = startPanelThreadFor(turnSelection.mapId);
      }
    }
    const say = (role: AiBubbleRole, text: string): HTMLElement => thread.logHost.appendBubble(role, text);
    // 첫 사용자 말이면 이 순간의 현재 맵을 이 스레드의 집 맵으로 굳힌다.
    // 리드 스레드와 `startThreadFor(null)`·기록 확정 스레드(`homeDecided === true`)는 그대로 둔다.
    if (!isLeadThread(thread) && !thread.homeDecided) {
      thread.homeMapId = turnSelection?.mapId ?? editorState.get().currentMapId ?? null;
      thread.homeDecided = true;
      syncConversationState();
    }
    const project = store.getCurrent();
    const runMapId = thread.homeMapId && project.maps[thread.homeMapId] ? thread.homeMapId : null;
    const mapKey = runMapId ?? "__project__";
    const explicit = parsePiCommand(previewText, project, runMapId);
    const exclusive = handoff?.team === true || explicit?.mode === "team"
      || loadAiConfig().piTeam === true || isGenrePresetBriefRequest(previewText) || firstMvpRoute(project, previewText).team;
    const namesOtherMap = explicit?.mapIds.some((id) => id !== runMapId) ?? false;
    const resolvedSendScope = !exclusive && turnSelection && turnSelection.mapId === runMapId && !namesOtherMap
      ? resolveEffectiveRegionScope(project, turnSelection.mapId, turnSelection)
      : null;
    const runRegion: MapRunRegion | null = resolvedSendScope?.effective ?? null;
    // 이 스레드가 직접 열어 둔 확인 카드가 있으면 먼저 답하거나 닫는다(다른 스레드의 카드는 건드리지 않는다).
    const blocking = blockingAssistantDecisions(mapKey, exclusive, thread.id, runRegion ?? undefined);
    let closedDecisionNote: string | undefined;
    if (blocking.length > 0) {
      const answer = !handoff && !thread.pendingClarify ? readDecisionAnswer(typed) : null;
      if (answer !== null) {
        const target = blocking[blocking.length - 1]!;
        input.value = "";
        composerHandoff = null;
        syncInputHeight();
        refreshSendEnabled();
        say("user", typed);
        say("system", `「${target.title}」 카드에 「${answer ? "확인" : "그만두기"}」 단추로 답했어요.`);
        target.answer(answer, "typed");
        return;
      }
      const titles = blocking.map((d) => `「${d.title}」`).join(", ");
      for (const decision of blocking) decision.answer(false, "new-message");
      say("system", `새 요청이 와서 열린 확인 카드를 그만두기로 닫았어요(${titles}) — 그 변경은 적용하지 않고, 나머지 내용은 그대로 둡니다.`);
      closedDecisionNote = `[참고: 앞 실행의 확인 카드 ${titles}는 사용자가 답하지 않고 이 요청을 보내 「그만두기」로 닫혔다 — 그 변경(맵 삭제·비우기 등)은 적용되지 않았다.]`;
    }
    input.value = "";
    composerHandoff = null;
    syncInputHeight();
    refreshSendEnabled();
    if (turnSelection) {
      markDragOrigin({ text: previewText, mapId: turnSelection.mapId, region: turnSelection });
      consumeSubmittedSelection(turnSelection);
    }
    // 같은 스레드에서 이미 턴이 도는 중이면 이 스레드 안에서 차례를 기다린다.
    if (thread.turnBusy) {
      thread.pendingSends.push({
        kind: "pi",
        text: typed,
        ...(closedDecisionNote ? { closedDecisionNote } : {}),
        handoff,
        selection: turnSelection,
      });
      refreshQueueIndicator();
      return;
    }
    await dispatchPiSend(thread, {
      text: typed,
      ...(closedDecisionNote ? { closedDecisionNote } : {}),
      handoff,
      selection: turnSelection,
    });
  };

  sendButton.addEventListener("click", () => void send());
  input.addEventListener("keydown", (event) => {
    // 엔터 = 즉시 전송, Shift+Enter = 줄바꿈. IME 조합 중(한글 입력 확정)에는 전송하지 않는다.
    const composing = event.isComposing || (event as KeyboardEvent & { keyCode?: number }).keyCode === 229;
    // Escape 우선순위: **사용자가 연** 팝오버 → 선택 영역 작업. 팝오버가 떠 있는데 선택
    // 컨텍스트가 먼저 해제돼 사용자가 "무엇이 닫혔는지" 알 수 없던 문제를 없앤다.
    if (event.key === "Escape") {
      const popover = composerPopoverKind();
      if (popover !== null) {
        event.preventDefault();
        openComposerPopover(null);
        return;
      }
      if (selectionTaskActive) {
        event.preventDefault();
        clearSelectionTaskContext();
      }
      return;
    }
    if (event.key === "Enter" && !event.shiftKey && !composing) {
      event.preventDefault();
      void send();
      return;
    }
    noteUserTypingActivity();
  });

  // 컴포저가 AI 에게 넘기는 현재 맵/선택 영역 컨텍스트(컨텍스트 푸터·칩의 단일 소스).
  const mapContext = (): PanelMapContext => {
    const state = editorState.get();
    const project = store.getCurrent();
    const mapId = state.currentMapId ?? project.startMapId ?? null;
    return {
      mapId,
      mapName: mapId ? project.maps[mapId]?.name ?? null : null,
      selection: state.selection
        ? { mapId: state.selection.mapId, x: state.selection.x, y: state.selection.y, width: state.selection.width, height: state.selection.height }
        : null,
    };
  };

  // Empty conversations do not promote authored example prompts.
  const ensureStartScreen = (): void => {};

  // 여러 줄 입력 자동 성장 — 고정 높이 창에 30줄이 갇혀 끝부분만 보이던 결함(적대 평가 P1).
  // 내용 높이에 맞춰 늘리고, 상한(요소 max-height)부터는 스크롤로 전환한다.
  // 바 높이가 변하는 유일한 경로이므로 여기서만 clearance 를 다시 잰다.
  // 2026-11-30 최적화:
  //  - minHeight/maxHeight 는 getComputedStyle 1회 캐시(글자 크기 변경·force 때만 무효화).
  //  - 이미 minHeight 에서 축소 중이거나, 이미 maxHeight 에서 확장 중이면 0-reflow 즉시 반환
  //    (이전엔 maxHeight 초과 시 scrollHeight > clientHeight 가 영원히 참이라 키마다 강제 레이아웃 4연타).
  //  - input 이벤트에서는 rAF 1프레임 1회로 합쳐 동기 강제 레이아웃을 없애고, 높이가 실제로
  //    바뀐 경우에만 syncCommandBarClearance() 를 호출한다.
  let lastInputLength = 0;
  let lastNewlineCount = 0;
  let lastAppliedInputHeight = 0;
  let cachedInputMinHeight: number | null = null;
  let cachedInputMaxHeight: number | null = null;
  let inputHeightFrame: number | null = null;
  let inputShrinkTimer: ReturnType<typeof setTimeout> | null = null;
  let pendingShrinkSync = false;
  const INPUT_SHRINK_DEBOUNCE_MS = 120;
  const countNewlines = (value: string): number => {
    let count = 0;
    for (let i = value.indexOf("\n"); i !== -1; i = value.indexOf("\n", i + 1)) count += 1;
    return count;
  };
  const cancelInputHeightSync = (): void => {
    if (inputHeightFrame !== null && typeof cancelAnimationFrame === "function") {
      cancelAnimationFrame(inputHeightFrame);
    }
    inputHeightFrame = null;
    if (inputShrinkTimer !== null) {
      clearTimeout(inputShrinkTimer);
      inputShrinkTimer = null;
    }
    pendingShrinkSync = false;
  };
  const invalidateInputHeightMetrics = (): void => {
    cachedInputMinHeight = null;
    cachedInputMaxHeight = null;
  };
  const readInputHeightLimits = (): { readonly minHeight: number; readonly maxHeight: number } => {
    if (cachedInputMinHeight !== null && cachedInputMaxHeight !== null) {
      return { minHeight: cachedInputMinHeight, maxHeight: cachedInputMaxHeight };
    }
    if (typeof getComputedStyle !== "function") {
      cachedInputMinHeight = 0;
      cachedInputMaxHeight = 0;
      return { minHeight: 0, maxHeight: 0 };
    }
    const style = getComputedStyle(input);
    const minParsed = Number.parseFloat(style.minHeight);
    const maxParsed = Number.parseFloat(style.maxHeight);
    cachedInputMinHeight = Number.isFinite(minParsed) && minParsed > 0 ? minParsed : 0;
    cachedInputMaxHeight = Number.isFinite(maxParsed) && maxParsed > 0 ? maxParsed : 0;
    return { minHeight: cachedInputMinHeight, maxHeight: cachedInputMaxHeight };
  };
  const syncInputHeight = (force = false): void => {
    const wasPendingShrink = pendingShrinkSync;
    cancelInputHeightSync();
    if (force) invalidateInputHeightMetrics();
    const value = input.value;
    const length = value.length;
    const newlines = countNewlines(value);
    const shrinking = wasPendingShrink || length < lastInputLength || newlines < lastNewlineCount;
    lastInputLength = length;
    lastNewlineCount = newlines;
    const { minHeight, maxHeight } = readInputHeightLimits();
    if (!force) {
      if (!shrinking && maxHeight > 0 && lastAppliedInputHeight >= maxHeight) return;
      const fitsCurrentBox = Boolean(input.style.height) && input.clientHeight > 0 && input.scrollHeight <= input.clientHeight;
      if (shrinking && lastAppliedInputHeight > 0 && minHeight > 0 && lastAppliedInputHeight <= minHeight && fitsCurrentBox) return;
      if (shrinking && maxHeight > 0 && lastAppliedInputHeight >= maxHeight && input.clientHeight > 0 && input.scrollHeight > input.clientHeight + 24) return;
      if (!shrinking && fitsCurrentBox) return;
    }
    const prevHeight = lastAppliedInputHeight;
    input.style.height = "auto";
    const rawHeight = input.scrollHeight;
    const clamped = maxHeight > 0
      ? Math.min(maxHeight, Math.max(minHeight, rawHeight))
      : Math.max(minHeight, rawHeight);
    input.style.height = `${clamped}px`;
    lastAppliedInputHeight = clamped;
    if (force || clamped !== prevHeight) syncCommandBarClearance();
  };
  const scheduleInputHeightSync = (): void => {
    if (typeof requestAnimationFrame !== "function") {
      syncInputHeight();
      return;
    }
    const value = input.value;
    const length = value.length;
    const newlines = countNewlines(value);
    // 같은 줄 안에서의 연속 백스페이스는 매 키마다 height="auto" 강제 레이아웃을 치지 않고
    // 잠시 멈춘 뒤 한 번에 축소 높이를 잰다. 비우기(length===0)나 줄 수 변화는 즉시 반응한다.
    if (length > 0 && length < lastInputLength && newlines === lastNewlineCount) {
      const { minHeight } = readInputHeightLimits();
      const fitsCurrentBox = Boolean(input.style.height) && input.clientHeight > 0 && input.scrollHeight <= input.clientHeight;
      if (lastAppliedInputHeight > 0 && minHeight > 0 && lastAppliedInputHeight <= minHeight && fitsCurrentBox) {
        lastInputLength = length;
        lastNewlineCount = newlines;
        return;
      }
      pendingShrinkSync = true;
      if (inputShrinkTimer !== null) clearTimeout(inputShrinkTimer);
      inputShrinkTimer = setTimeout(() => {
        inputShrinkTimer = null;
        if (!disposed) syncInputHeight();
      }, INPUT_SHRINK_DEBOUNCE_MS);
      return;
    }
    if (inputShrinkTimer !== null) {
      clearTimeout(inputShrinkTimer);
      inputShrinkTimer = null;
    }
    if (inputHeightFrame !== null) return;
    inputHeightFrame = requestAnimationFrame(() => {
      inputHeightFrame = null;
      if (!disposed) syncInputHeight();
    });
  };
  onInputFontSizeChanged = (): void => {
    invalidateInputHeightMetrics();
    syncInputHeight(true);
  };
  input.addEventListener("input", () => {
    noteUserTypingActivity();
    if (selectionTaskActive && !selectionActionChipsDismissed && hasNonWhitespace(input.value)) {
      selectionActionChipsDismissed = true;
      dismissSelectionActionChips();
    }
    scheduleInputHeightSync();
    refreshSendEnabled();
  });
  input.addEventListener("blur", () => hideVolatileIfIdle());

  // AI가 지금 무엇을 보고 있는지 — 현재 맵 + 선택 영역 칩.
  const contextChips = el("div", { class: "ai-context-chips", dataset: { testid: "ai-context-chips" } });
  // 빈 입력창 높이는 안내문 줄 수를 따른다 — 번역문이 원문보다 길면 마지막 줄이 잘릴 수 있어 다음 프레임에 다시 잰다.
  const setComposerPlaceholder = (text: string): void => {
    if (sourceAttributeOf(input, "placeholder") === text) return;
    input.setAttribute("placeholder", text);
    // placeholder 변경은 CSS min/max-height 를 바꾸지 않으므로 force(getComputedStyle 재계산) 없이
    // 입력창이 화면에 보일 때만 가볍게 높이를 맞춘다(맵 전환마다 70ms+ 스타일 재계산 방지).
    if (!input.value && typeof requestAnimationFrame === "function") {
      requestAnimationFrame(() => {
        if (!disposed && !input.value && input.isConnected && input.offsetParent !== null) {
          const prevHeight = Number.parseFloat(input.style.height);
          syncInputHeight(Number.isFinite(prevHeight) && prevHeight > 44);
        }
      });
    }
  };
  const refreshComposerPlaceholder = (): void => {
    // 연결 상태를 함께 본다 — 미연결이면 "한 문장으로 지시" 대신 어디를 눌러야 하는지 말한다.
    // 이 함수는 store emit 마다 불린다(아래 구독). 안내문은 브리핑을 쓰지 않으므로 맵을 읽지 않고,
    // 설정도 한 번만 읽는다 — 예전엔 loadAiConfig() 를 한 식에서 두 번 부르며 localStorage 를
    // 두 번 파싱하고, 쓰이지 않는 readAgentBrief() 가 lowerTiles 전체를 훑었다.
    const aiConfig = loadAiConfig();
    const info = viewedThreadPresentation();
    const placeholder = formatComposerPlaceholder(
      isAiConfigReady(aiConfig, getAiConnectionStatus(aiConfig)),
      { empty: info.empty, homeLabel: info.homeLabel, isLead: info.isLead, currentMapLabel: info.currentMapName },
    );
    setComposerPlaceholder(placeholder);
    syncConversationState(info);
  };
  refreshComposerPlaceholderHook = refreshComposerPlaceholder;
  const clearSelectionTaskContext = (): void => {
    abortActiveSelectionRegionTask();
    if (!selectionTaskActive) return;
    selectionTaskActive = false;
    selectionActionChipsDismissed = false;
    dismissedSelectionKey = selectionKeyOf(editorState.get().selection);
    refreshContextChips();
  };
  const renderSelectionTaskChip = (
    selection: NonNullable<ReturnType<typeof currentSelectionForRegionTask>>
  ): HTMLElement =>
    el("span", {
      class: "ai-context-chip ai-selection-chip",
      dataset: { testid: "ai-selection-chip" },
      children: [
        // 사람 말로 크기만 보인다. 좌표는 title 에만 둔다(C-59).
        el("span", {
          text: `${selection.region.width}×${selection.region.height}칸 선택`,
          attrs: { title: `선택 영역 · 왼쪽 위 (${selection.region.x}, ${selection.region.y}) · ${selection.region.width}×${selection.region.height}칸` },
        }),
        el("button", {
          class: "ai-selection-chip-clear",
          children: [deckIcon("x", { size: 15 })],
          attrs: { type: "button", title: "선택 영역 AI 작업 해제", "aria-label": "선택 영역 AI 작업 해제" },
          dataset: { testid: "ai-selection-chip-clear" },
          on: {
            click: (event) => {
              event.preventDefault();
              event.stopPropagation();
              clearSelectionTaskContext();
              input.focus();
            },
          },
        }),
      ],
    });
  // 선택 영역 칩 자동 부착(스펙 §4 3-C): 새 선택은 자동 활성, ×로 끈 선택은 키가 같는 동안 재부착 금지.
  const selectionKeyOf = (sel: { mapId: string; x: number; y: number; width: number; height: number } | null): string | null =>
    sel ? `${sel.mapId}:${sel.x}:${sel.y}:${sel.width}:${sel.height}` : null;
  let syncPlanningMenu = (): void => {};
  let lastObservedSelectionKey: string | null = null;
  const refreshContextChips = (): void => {
    if (typeof document === "undefined") return; // fakeDom 해제 후 잔존 구독 가드(테스트).
    const state = editorState.get();
    const project = store.getCurrent();
    const currentSelection = state.selection;
    const currentKey = selectionKeyOf(currentSelection);
    if (currentKey !== lastObservedSelectionKey) {
      lastObservedSelectionKey = currentKey;
      selectionActionChipsDismissed = false;
    }
    const currentMapId = state.currentMapId ?? project.startMapId ?? null;
    const runnableSelectionKey = currentSelection
      && currentMapId === currentSelection.mapId
      && project.maps[currentSelection.mapId]
      ? currentKey
      : null;
    if (activeSelectionRegionKey && activeSelectionRegionKey !== runnableSelectionKey) {
      abortActiveSelectionRegionTask();
    }
    if (currentKey && currentKey !== dismissedSelectionKey) selectionTaskActive = true;
    if (!currentKey) dismissedSelectionKey = null;
    const chips: HTMLElement[] = [];
    const selection = currentSelectionForRegionTask();
    if (selectionTaskActive && !selection) selectionTaskActive = false;
    if (selection) {
      chips.push(renderSelectionTaskChip(selection));
    }
    // 보존 기획 재사용 칩 — 고른 것이 있을 때만 선다. 이 함수는 컴포저 조립 전에도 한 번 돌아가므로
    // 제어기가 아직 없을 수 있다(TDZ) — 그때는 칩이 없는 게 맞다.
    if (planningReuseControl) {
      const reuseCount = planningReuseControl.resolvedItems().length;
      planningReuseControl.chip.hidden = reuseCount === 0;
      if (reuseCount > 0) chips.push(planningReuseControl.chip);
      syncPlanningMenu();
    }
    // idle 상태는 컨텍스트 칩을 숨기지만, 선택 스코프가 붙어 있으면 그 칩만은 보여야 한다 —
    // 안 보이면 사용자는 스코프가 붙는지 모르고 ×도 누를 수 없다(2026-09-03 실측 7건 전부 display:none).
    contextChips.classList.toggle("has-selection-scope", selection !== null);
    // 칩 구성이 그대로면(선택 없음 + 재사용 칩 없음 = 빈 목록이 대부분) 자식 목록을 다시 쓰지 않는다 —
    // replaceChildren 은 같은 내용이어도 변이 통지를 내고, 맵 전환·레이어 전환마다 스타일 재계산을 부른다.
    // 선택 칩은 매번 새로 만든 요소라 선택이 있으면 항상 바뀐 것으로 본다.
    const sameChips = chips.length === contextChips.children.length
      && chips.every((chip, index) => contextChips.children[index] === chip);
    if (!sameChips) contextChips.replaceChildren(...chips);
    syncRailContext();
  };
  refreshContextChips();
  refreshComposerPlaceholder();
  let lastContextEditorState = editorState.get();
  const unsubscribeContextEditor = editorState.subscribe((state) => {
    const previous = lastContextEditorState;
    lastContextEditorState = state;
    // 타일·붓만 고른 클릭은 안내문 한 줄만 바뀐다 — 칩·레일·패널 크기는 그대로다.
    if (editorStateChangedOnlyPaintPick(previous, state)) {
      refreshComposerPlaceholder();
      return;
    }
    // 선택 사각형·붙여넣기 고스트·클립보드만 바뀐 통지(우클릭 드래그는 pointermove 마다 여기로 온다).
    // 컨텍스트 칩 하나만 달라진다 — 패널 크기 재측정(applyAssistantViewPolicy)과 스튜디오 장면·모니터 재구축은
    // 강제 레이아웃을 여러 번 불렀다(2026-09-28 트레이스: 드래그 10걸음에 1.1s, 걸음마다 약 120ms).
    if (editorStateChangedOnlyCanvasOverlay(previous, state)) {
      if (previous.selection !== state.selection) refreshContextChips();
      return;
    }
    // 이벤트 선택만 바뀐 통지는 조수 컨텍스트 칩·레일·패널 크기에 영향을 주지 않는다.
    if (
      previous.currentMapId === state.currentMapId
      && previous.layer === state.layer
      && previous.tool === state.tool
      && previous.selection === state.selection
      && (
        previous.selectedEventId !== state.selectedEventId
        || previous.selectedEventPageId !== state.selectedEventPageId
        || previous.pendingEventCoordinate !== state.pendingEventCoordinate
      )
    ) {
      return;
    }
    // 맵을 바꾸면 재사용 선택은 그 맵의 것이 아니다 — 칩보다 먼저 범위를 갈아끈는다.
    planningReuseControl?.refresh();
    refreshContextChips();
    refreshComposerPlaceholder();
    // 패널 표면(폭·여백 변수·핸들 위치)은 편집기 상태를 읽지 않는다 — 데크 크기 변화는 ResizeObserver 가,
    // 팝오버는 onPopoverChange 가 따로 맞춘다. 맵 전환 시 DOM 변경 직후 동기 rect 읽기로
    // 강제 레이아웃을 유발하지 않도록 다음 프레임으로 합쳐 적용한다.
    if (previous.currentMapId !== state.currentMapId) {
      if (state.currentMapId && store.getCurrent().maps[state.currentMapId]) {
        void markMapSeen(scopeOf(viewed), state.currentMapId, now());
      }
      scheduleAssistantViewPolicy();
    }
    if (studioShell?.attached()) {
      studioShell.refreshScenes();
      studioShell.refreshMonitor();
    }
  });
  const refreshContextUi = (): void => {
    planningReuseControl?.refresh();
    refreshContextChips();
    refreshComposerPlaceholder();
    if (studioShell?.attached()) {
      studioShell.refreshScenes();
      studioShell.refreshMonitor();
    }
  };
  // runWhenPointerReleased 는 함수 참조로 중복을 합친다 — 스트로크 내내 한 번만 돈다. 패널이 이미 닫혔으면(disposed) 건너뛴다.
  const refreshContextUiAfterPaint = (): void => {
    if (disposed) return;
    refreshContextUi();
  };
  const unsubscribeContextStore = store.subscribe((_project, change) => {
    // 무거운 키(타일셋·DB·자산)가 새 객체로 바뀌었으면 다음 턴 전송 전에 한가할 때 글·해시를 다시 만든다(heavyWire.warmHeavyWire).
    if (!disposed && (change?.scope !== "map")) scheduleHeavyWireWarmup();
    if (change?.projectSwitch) panelRoot?.querySelector(".ai-activity-toolbar")?.dispatchEvent(new Event("ai-project-switch"));
    // 항목 편집·은퇴·삭제가 저장소에서 오면 재사용 선택도 그 사실을 따른다(조용한 부활 금지).
    // 타일 칠하기·높이 붓 통지(cells/relief)는 칩·자리표시·장면 목록·모니터를 «칸 내용»으로만 흔든다(브리핑의 길·입구 결핍 문구 정도) —
    // 스트로크 중엔 걸음마다 여기서 DOM 을 다시 만들지 말고 손을 뗄 때 한 번만 맞춘다(2026-09-30 실측: 22통지 = 이 블록 변이 약 400건).
    if (change?.scope === "map" && (change.cells?.length || change.relief) && !change.projectSwitch) {
      runWhenPointerReleased(refreshContextUiAfterPaint);
    } else {
      refreshContextUi();
    }
    // 프로젝트가 바뀌었으면(새 프로젝트 생성·다른 작업 열기·로엄 복원) 대화를 새로 시작한다 —
    // 이전 프로젝트의 계획·제안·맵 좌표는 새 프로젝트에서 전부 무의미하거나 해롭다.
    const identity = store.getProjectIdentity();
    if (identity.id === projectIdentityId) {
      const thread = viewed;
      const session = thread.controller.session;
      const owner = thread.abort;
      if (session && stickyChecklist.hasSnapshot() && !disposed && !owner?.signal.aborted) {
        session.refreshAcceptance(store.getCurrent(), (event) => {
          if (!disposed && viewed === thread && thread.controller.session === session && thread.abort === owner
            && !owner?.signal.aborted && event.type === "acceptance") stickyChecklist.update(event.snapshot);
        });
        stickyChecklist.update(session.getAcceptanceSnapshot());
      }
      if (!viewed.turnBusy && !disposed) refreshRunOutcome();
      return;
    }
    stickyChecklist.update(null);
    if (applyingProposal) {
      projectIdentityId = identity.id;
      return;
    }
    // 스토어가 로드 중 여러 번 알리므로 표식을 먼저 갱신해 같은 전환이 여러 번 채택되지 않게 한다.
    projectIdentityId = identity.id;
    cancelConversationRecovery();
    // Settle the outgoing owners before async history loading. A new project's draft may
    // arrive during that lookup and must survive the later chat reset/restore. 도는 턴은 스레드마다 있다 — 모두 끊는다.
    for (const thread of new Set([...threads.values(), viewed])) {
      cancelThreadTickets(thread, true);
      if (teamBusOwner === thread) teamBusOwner = null;
      thread.abort?.abort();
      thread.abort = null;
      thread.piRun = null;
    }
    syncTeamStopHandler();
    getPendingRegionApply()?.discard();
    void panelPendingWork.track(adoptConversationForCurrentProject());
  });
  const activateSelectionTaskContext = (focus = true): void => {
    if (!editorState.get().selection) return;
    selectionTaskActive = true;
    refreshContextChips();
    if (focus) input.focus();
  };
  const handleSelectionContextEvent = (event: Event): void => {
    const detail = aiSelectionContextDetail(event);
    if (!detail?.selection) {
      clearSelectionTaskContext();
      return;
    }
    activateSelectionTaskContext(detail.focus !== false);
  };
  if (typeof window !== "undefined" && typeof window.addEventListener === "function") {
    window.addEventListener(AI_SELECTION_CONTEXT_EVENT, handleSelectionContextEvent);
  }

  // 접기 토글 — 상태는 localStorage에 유지되어 새로고침/모드 전환 후에도 기억된다.
  const collapseButton = el("button", {
    class: "ai-chat-collapse ai-composer-menu-btn",
    attrs: { type: "button", title: "조수 접기", "aria-label": "조수 접기", "aria-controls": "ai-panel-deck", "aria-expanded": String(!collapsed) },
    dataset: { testid: "ai-collapse" },
  }) as HTMLButtonElement;
  const collapsedRestore = createDirectorRestoreButton();
  collapsedRestore.setAttribute("aria-controls", "ai-panel-deck");
  collapsedRestore.setAttribute("aria-label", "조수 펼치기");
  // 접힘 상태에서도 되돌리기가 남아야 한다 — 컴포저 행은 접히면 display:none 이다.
  // 클릭을 컴포저 버튼으로 위임해 동작·배지·말풍선이 한 경로만 지나게 한다.
  const collapsedUndo = createCollapsedUndoButton(() => {
    undoAppliedButton.click();
  });
  collapsedRestore.setAttribute("aria-expanded", String(!collapsed));

  // 1차 크롬은 없다 — 얼굴 명패(createDirectorPlate)와 헤더는 폐기됐다.
  const openToolsBrowser = (): void => {
    void openToolBrowserModal();
  };
  const openHarness = (): void => {
    const controller = viewed.controller;
    const audit = threadEntries(viewed);
    void openHarnessModal({
      audit,
      statusTimeline: controller.statusTimeline,
      getSnapshot: () => controller.session?.getHarnessSnapshot() ?? null,
      // 프론트 액션은 오래된 순서로 온다 — 타임라인 병합이 시각으로 정렬하므로 그대로 넘긴다.
      uiActions: listAiUiEvents(),
      getUsage: () => (sessionMethod("getUsageTotals") ? (controller.session?.getUsageTotals() ?? EMPTY_SESSION_USAGE) : EMPTY_SESSION_USAGE),
      commitIds: extractCommitIdsFromAudit(audit),
      persistence: aiActivityPersistenceState(),
    });
  };
  // testid 호환용 숨은 트리거 (메뉴/테스트가 click 위임).
  const toolsButton = el("button", {
    class: "ai-chat-tools-button",
    text: "도구",
    attrs: { type: "button", hidden: "", "aria-hidden": "true" },
    dataset: { testid: "ai-tools-browser" },
    on: { click: openToolsBrowser },
  });
  const harnessButton = el("button", {
    class: "ai-chat-tools-button",
    text: "진단",
    attrs: { type: "button", hidden: "", "aria-hidden": "true" },
    dataset: { testid: "ai-harness" },
    on: { click: openHarness },
  });
  let applyAssistantViewPolicy: () => void = () => {};
  let assistantViewPolicyRaf: number | null = null;
  const cancelAssistantViewPolicy = (): void => {
    if (assistantViewPolicyRaf !== null && typeof cancelAnimationFrame === "function") {
      cancelAnimationFrame(assistantViewPolicyRaf);
    }
    assistantViewPolicyRaf = null;
  };
  const scheduleAssistantViewPolicy = (): void => {
    if (typeof requestAnimationFrame !== "function") {
      applyAssistantViewPolicy();
      return;
    }
    if (assistantViewPolicyRaf !== null) return;
    assistantViewPolicyRaf = requestAnimationFrame(() => {
      assistantViewPolicyRaf = null;
      if (!disposed) applyAssistantViewPolicy();
    });
  };
  let syncGlassIdle: () => void = () => {};
  // 도크 전환 진입점 5개(`chat-dock-toggle` 숨은 토글 · `ai-dock-mode-btn` 모드 배지 ·
  // `ai-chat-detach` 떼기 · 두 ☰ 메뉴의 「도크 전환」 항목)는 전부 걷었다. 남겨 두면
  // 「입력줄」이라고만 적힌 채 눌러도 토스트만 뜨는 노드가 되어, 있지도 않은 선택지를
  // 광고한다. 대신 `panel.dataset.chatDock` 은 `"float"` 로 고정 노출한다 — 레이아웃
  // 테스트가 "어디에 붙었나"를 읽는 단일 창구다.
  // z-layers: panel 30 / bar 40 / overlay 41 / palette 80 — 56/50/62 난장 정리
  const exportAudit = (): void => {
    openLocalDiagnosticsDialog();
  };
  exportButton = el("button", {
    class: "ai-assistant-action ai-export-button",
    text: "내보내기",
    attrs: { type: "button", hidden: "", "aria-hidden": "true", title: "로컬 진단 보고서", "aria-label": "로컬 진단 보고서" },
    dataset: { testid: "ai-export" },
    on: { click: exportAudit },
  }) as HTMLButtonElement;
  refreshExportButton();
  const undoLastButton = el("button", {
    class: "ai-assistant-action ai-undo-last",
    text: "되돌리기",
    attrs: { type: "button", hidden: "", "aria-hidden": "true", title: "직전 변경 되돌리기(Ctrl+Z)" },
    dataset: { testid: "ai-undo-last" },
    on: {
      click: () => {
        if (!undoMapEdit()) return;
        const reverted = getLastAppliedProposalMessage();
        if (reverted) {
          appendBubble("system", `제안 ${reverted.calls.length}건(${reverted.summary})을 되돌렸습니다.`);
          setAssistantMessageBadge(reverted.assistantBubble, "reverted");
          setLastAppliedProposalMessage(null);
        }
        toast("되돌렸습니다", "ok");
      },
    },
  }) as HTMLButtonElement;
  const refreshUndoLastButton = (): void => {
    const canUndo = getMapEditHistoryState().canUndo;
    undoLastButton.disabled = !canUndo;
    undoLastButton.setAttribute("aria-disabled", String(!canUndo));
  };
  refreshUndoLastButton();
  if (typeof window !== "undefined") window.addEventListener(MAP_EDIT_HISTORY_EVENT, refreshUndoLastButton);

  // 적용 직후 되돌리기 — 컴포저 액션 행에 사는 유일한 상시 표면. 맵 위 `ai-completion-strip`
  // 밴드를 대체한다(2026-08-30). 밴드가 하던 두 일 중 요약은 변경 카드 제목이 이미 같은
  // 문장(proposalHumanSummaryLine)으로 들고 있어 중복이었고, 남은 하나가 이 버튼이다.
  // 동작은 ☰ 메뉴·숨은 툴바 훅과 같은 `undoLastButton` 으로 위임한다 — 되돌리기 경로가
  // 갈라지면 배지("되돌림")와 시스템 말풍선이 진입점마다 달라진다.
  let appliedCompletion: AiApplyCompletionContext | null = null;
  const undoAppliedButton = el("button", {
    class: "ai-composer-undo",
    text: "되돌리기",
    attrs: { type: "button", hidden: "", "aria-hidden": "true", title: "방금 적용한 AI 변경 되돌리기" },
    dataset: { testid: "ai-composer-undo" },
    on: {
      click: () => {
        const context = appliedCompletion;
        if (!context || !completionUndoIsCurrent(context)) {
          refreshUndoApplied();
          return;
        }
        undoLastButton.click();
        clearAiApplyCompletion(context);
      },
    },
  }) as HTMLButtonElement;
  // 되돌릴 수 있을 때만 존재한다 — 히스토리 top 이 AI 체크포인트가 아니게 되면(사용자가
  // 직접 편집했거나 이미 되돌렸다) 누를 수 없는 버튼을 남기지 않고 행에서 빼 버린다.
  const refreshUndoApplied = (): void => {
    const context = appliedCompletion;
    const active = Boolean(context && completionUndoIsCurrent(context));
    undoAppliedButton.hidden = !active;
    undoAppliedButton.setAttribute("aria-hidden", String(!active));
    // 접힌 레일 쪽 진입점도 같은 신호로 여닫는다. 둘이 갈라지면 접었을 때만 되돌리기가
    // 남아 있는(또는 사라지는) 어긋난 상태가 된다.
    collapsedUndo.hidden = !active;
    collapsedUndo.setAttribute("aria-hidden", String(!active));
    if (active && context) {
      const label = `방금 적용한 변경 되돌리기 — ${context.summary}`;
      undoAppliedButton.setAttribute("title", label);
      collapsedUndo.setAttribute("title", label);
    }
  };
  refreshUndoApplied(); // 부트 직후는 되돌릴 AI 변경이 없다 — 속성과 프로퍼티를 함께 맞춘다.
  let studio = typeof localStorage !== "undefined" && localStorage.getItem(STUDIO_MODE_KEY) === "1";
  let historyOpen = false;
  let applyHistoryOpen: (next: boolean) => void = () => {};
  let applyStudio: (next: boolean) => void = () => {};
  const studioButton = el("button", {
    class: "ai-chat-tools-button",
    text: "스튜디오",
    attrs: { type: "button", hidden: "", "aria-hidden": "true", title: "AI 스튜디오", "aria-label": "AI 스튜디오 펼치기" },
    dataset: { testid: "ai-studio-toggle" },
  });
  const historyButton = el("button", {
    class: "ai-chat-tools-button",
    text: "기록",
    attrs: { type: "button", hidden: "", "aria-hidden": "true", title: "전체 기록", "aria-label": "전체 기록 열기" },
    dataset: { testid: "ai-dock-toggle" },
  });
  const newSessionButton = el("button", {
    class: "ai-chat-icon-btn ai-new-session",
    children: [deckIcon("plus")],
    attrs: {
      type: "button",
      title: "새 대화",
      "aria-label": "새 대화 시작",
    },
    dataset: { testid: "ai-new-session" },
    on: { click: () => startNewConversation("manual") },
  });
  abortButton = el("button", {
    class: "ai-assistant-action ai-abort-button",
    attrs: { type: "button", title: "멈추기 (Esc) — 진행 중인 AI 응답을 중단합니다", "aria-label": "AI 응답 중단" },
    children: [deckIcon("stop")],
    dataset: { testid: "ai-abort" },
    on: { click: abortActiveTurn },
  }) as HTMLButtonElement;
  abortButton.hidden = true;
  abortButton.disabled = true;
  abortButton.setAttribute("aria-disabled", "true");
  // 중단 버튼은 액션 행에서 전송 버튼과 자리를 나눠 쓴다(refreshAbortButton) —
  // 상태 그룹에 함께 두면 전송·중단 두 슬래브가 동시에 서 있었다.
  const statusGroup = el("div", {
    class: "ai-status-group",
    dataset: { testid: "ai-status-group" },
    children: [status],
  });
  const fontButton = el("button", {
    class: "ai-chat-tools-button",
    text: "글자 크기",
    attrs: { type: "button", hidden: "", "aria-hidden": "true", title: "글자 크기 전환", "aria-label": "글자 크기 전환" },
    dataset: { testid: "ai-font-cycle" },
    on: {
      click: () => {
        const order: AiFontSize[] = ["small", "normal", "large"];
        const next = order[(order.indexOf(loadAiFontSize()) + 1) % order.length] ?? "normal";
        saveAiFontSize(next);
        applyPanelFontSize(next);
      },
    },
  });

  // 헤더 햄버거 메뉴 (2차 액션 통합).
  const moreMenu = el("div", {
    class: "ai-more-menu",
    attrs: { role: "menu", hidden: "" },
    dataset: { testid: "ai-more-menu" },
  });
  // (구 `refreshMoreMenuDockLabel` + `moreMenuDockItem`/`commandDockItem` 삭제 — 두 ☰ 메뉴의
  //  「도크 전환」 항목 텍스트를 현재 도크에 맞춰 매번 갈아 끼우던 함수와 그 핸들이다.
  //  항목 자체가 없어졌다.)
  const closeMoreMenu = (): void => {
    moreMenu.hidden = true;
    moreMenuToggle.setAttribute("aria-expanded", "false");
  };
  const positionMoreMenu = (): void => {
    const anchor = moreMenuToggle.getBoundingClientRect();
    const width = moreMenu.offsetWidth || 228;
    const height = moreMenu.offsetHeight || 180;
    const viewport = {
      width: typeof window === "undefined" ? 1280 : window.innerWidth,
      height: typeof window === "undefined" ? 800 : window.innerHeight,
    };
    const position = anchoredPopupPosition(anchor, { width, height }, viewport);
    moreMenu.classList.add("is-viewport-anchored");
    moreMenu.style.left = `${position.left}px`;
    moreMenu.style.top = `${position.top}px`;
  };
  const moreMenuToggle = el("button", {
    class: "ai-chat-icon-btn",
    children: [deckIcon("more")],
    attrs: { type: "button", title: "더보기", "aria-label": "더보기 메뉴", "aria-expanded": "false", "aria-haspopup": "menu" },
    dataset: { testid: "ai-more-menu-toggle" },
    on: {
      click: () => {
        const open = moreMenu.hidden;
        moreMenu.hidden = !open;
        moreMenuToggle.setAttribute("aria-expanded", String(open));
        if (open) positionMoreMenu();
      },
    },
  }) as HTMLButtonElement;
  const onMoreMenuPointerDown = (event: PointerEvent): void => {
    if (moreMenu.hidden) return;
    if (event.target instanceof Node && (moreMenu.contains(event.target) || moreMenuToggle.contains(event.target))) return;
    closeMoreMenu();
  };
  const onMoreMenuKeyDown = (event: KeyboardEvent): void => {
    if (!moreMenu.hidden && event.key === "Escape") closeMoreMenu();
  };
  if (typeof document !== "undefined" && typeof document.addEventListener === "function") {
    document.addEventListener("pointerdown", onMoreMenuPointerDown);
    document.addEventListener("keydown", onMoreMenuKeyDown);
  }
  // 두 메뉴가 공유하는 항목의 유일한 구현(aiActionMenu.ts). 컨테이너·열림 상태만 표면마다 다르다.
  const sharedMenuActions: AiActionMenuActions = {
    showAcceptanceChecklist: () => stickyChecklist.show(),
    refreshWiki: () => {
      const thread = viewed;
      if (thread.turnBusy) { toast("현재 작업이 끝난 뒤 기록을 정리해주세요.", "info"); return; }
      retireMaintenance();
      const operation = new RunOperation();
      maintenance = operation;
      const session = thread.controller.session;
      const owns = () => !disposed && maintenance === operation && viewed === thread && thread.controller.session === session;
      const coordinator = createProjectWikiCoordinator({
        getConfig: () => resolveSurfaceAiConfig("chat"), status: (text) => { if (owns()) setStatus(text); },
      });
      void panelPendingWork.track(coordinator.backfill(operation.signal).then((count) => {
        if (!owns()) return;
        session?.syncBaselineFromStoreIfClean(store.getCurrent());
        appendBubble("system", `이 프로젝트의 이전 대화에서 설정집 문서 ${count}개를 정리했습니다.`);
        setStatus("기록 정리 완료");
      }, (cause: unknown) => {
        if (!owns()) { console.warn("[projectWiki] Retired maintenance settled", cause); return; }
        const message = cause instanceof Error ? cause.message : String(cause);
        const bubble = appendBubble("system", `설정집 정리를 완료하지 못했습니다: ${message}`);
        mountAssistantErrorDetail(bubble, { message, thrown: formatThrownDiagnostic(cause, { stoppedReason: "error" }) });
        setStatus("기록 정리 실패");
      }).finally(() => { if (owns()) retireMaintenance(); }));
    },
    openSettings: () => openAiSettings("first"),
    recoverConversations: () => recoverConversationsFromRemote(),
    exportAudit,
    downloadUsageLog: () => {
      downloadAiUsageLogText();
    },
    openHistory: () => {
      historyButton.click();
    },
    openTools: () => toolsButton.click(),
    openAuthoring: (tab: AiAuthoringTab) => openAiAuthoringModal(tab, {
      composer: input.value,
      apply: text => { input.value = input.value.trim() ? `${input.value}\n\n${text}` : text; input.dispatchEvent(new Event("input")); refreshSendEnabled(); input.focus(); },
    }),
    openInstructions: () => {
      openAiInstructionsModal({
        // 진행 중인 세션의 시스템 프롬프트를 그 자리에서 갈아끼운다 — 저장했는데 다음 대화까지
        // 기다려야 적용되는 지침은 "항상 주는 규칙" 이라고 할 수 없다.
        onSaved: () => { for (const thread of threads.values()) thread.controller.session?.refreshProjectContext(store.getCurrent()); },
      });
    },
    compactContext: () => {
      void compactContextNow();
    },
  };
  // 더보기: 일상 액션 + 설정. 스튜디오·하네스·글자 크기는 숨은 툴바 훅으로 유지(고급).
  const headerMenu = createAiActionMenuItems({
    variant: "header",
    close: closeMoreMenu,
    actions: sharedMenuActions,
  });
  // 더보기는 작업 접기만 담는다. 대기 화면 라디오는 빈 대화 화면과 함께 걷었다.
  const headerActionsFold = el("details", {
    class: "ai-more-actions",
    dataset: { testid: "ai-more-actions" },
    children: [
      el("summary", {
        class: "ai-more-actions-summary",
        text: "작업",
        attrs: { title: "되돌리기·내보내기·기록·툴" },
      }),
      ...headerMenu.items,
    ],
  });

  moreMenu.replaceChildren(headerActionsFold);
  const moreWrap = el("div", {
    class: "ai-more-wrap",
    children: [moreMenuToggle, moreMenu],
  });

  // 헤더는 없다 (2026-08-28 감독 지시). `.ai-chat-header` 밴드와 그 안의 얼굴 명패를
  // 통째로 걷었다 — 실측 518×73px 이 담고 있던 실기능은 ☰ 와 ▾ 뿐이었다.
  // 남은 버튼들은 아래 숨은 훅 컨테이너(`ai-chat-toolbar`)로 옮긴다. 화면에는 없고
  // (hidden + inert + display:none) 접기 상태 기계와 테스트 계약만 살아 있다.
  // "죽은 버튼" 이 아니다 — 여기 담긴 것들은 테스트가 직접 참조하거나(ai-tools-browser ·
  // ai-studio-toggle · ai-dock-toggle · ai-export · ai-undo-last · ai-harness · ai-font-cycle)
  // ☰ 메뉴 항목이 이 버튼의 click() 을 눌러 동작한다. 지우려면 테스트 계약부터 옮겨야 한다.
  // 2026-08-31 에 도크 3종(chat-dock-toggle · ai-dock-mode-btn · ai-chat-detach)은 빠졌다 —
  // 세 개 모두 도크 축이 없어진 뒤로는 누를 곳이 아니라 광고판이었다.
  const toolbar = el("div", {
    class: "ai-chat-toolbar is-empty",
    dataset: { testid: "ai-chat-toolbar" },
    attrs: { hidden: "" },
    children: [
      toolsButton, harnessButton, studioButton, historyButton, exportButton, undoLastButton, fontButton,
      // 구 헤더 잔류물. 접기 버튼은 실제 컴포저 액션 행으로 이동했고, 나머지는
      // 화면에서는 사라졌지만 테스트와 메뉴 위임용 훅으로 남는다.
      newSessionButton, moreWrap,
    ],
  });
  toolbar.inert = true;

  // "AI 가 기억한 내 성향" — 컴포저 ⌾ 버튼이 여는 팝오버의 내용.
  // 스코프를 **함수로** 넘긴다. `conversationScope` 는 '새 대화'·프로젝트 전환에서 재대입되는
  // let 이라, 값으로 굳히면 프로젝트를 바꾼 뒤에도 이전 프로젝트 성향이 목록에 남는다.
  const preferenceMemory = renderPreferenceMemorySettings({
    projectScopeKey: () => scopeOf(viewed),
  });

  // 맥락 게이지: 숫자는 전부 세션이 계산한다(자동 압축 임계와 동일 입력). 세션이 아직 없으면
  // usage 는 null 이고 게이지는 "맥락 —" 으로 남는다.
  let compactChip: HTMLButtonElement | null = null;
  contextMeter = createAiContextMeter({
    read: readContextSnapshot,
    onCompact: () => {
      void compactContextNow();
    },
    onUndoCompaction: undoContextCompaction,
    onToggle: () => {
      openComposerPopover?.(composerPopoverKind?.() === "context" ? null : "context");
      contextMeter?.refresh();
    },
    onTone: (tone) => { if (compactChip) compactChip.hidden = tone !== "near" && tone !== "warn"; },
  });

  // 하단 컴포저: 입력 + 고정 액션 행 한 줄(세로 레일 없음).
  // 추천 칩·액션 메뉴·성향은 흐름 밖 팝오버 — 바 높이는 입력 줄 수만 따른다.
  let deckRoot: HTMLElement | null = null;
  // 모델 칩(제안서 D4): 현재 모델 id 를 보인다.
  // 다이얼 명시 시 레벨 라벨을 함께 싣는다(읽기 전용 표시 — 동작은 세션 배선이 정한다).
  const modelChipLabel = (): string | null => {
    const config = loadAiConfig();
    const model = config.model.trim();
    if (model.length === 0) return null;
    const level = AUTONOMY_LEVELS.find((entry) => entry.id === config.autonomyLevel);
    const name = modelDisplayName(model);
    return level ? `${name} · ${level.label}` : name;
  };
  // 지시줄 effort 셀렉트(자율성·추론 강도) — 설정 모달을 열지 않고 바로 고른다.
  // 자율성은 resolveAutonomy 프리셋으로 추론·작업모드까지 함께 저장한다(설정 모달 다이얼과 같은 동작).
  // 추론 강도는 수동값 그대로 저장하고, 세션도 그 값을 쓴다(다이얼 덮어쓰기 없음 — phaseConfig 주석 참조).
  const applyComposerEffortConfig = (next: AiConfig): void => {
    saveAiConfig(next);
    for (const thread of threads.values()) thread.controller.session?.updateConfig(next);
    composerShell.setModelLabel(modelChipLabel());
  };
  // 보존 기획 재사용(OPRN-019). 컴포저의 명시적 선택만이 이 맵의 기획 항목을 조수 턴에 싣는다 —
  // 목록이 있다는 사실만으로는 아무 것도 실리지 않는다(숨은 강제 기억 금지).
  const planningReuse: PlanningReuseControl = createPlanningReuseControl({
    onChange: () => {
      refreshContextChips();
      refreshComposerPlaceholder();
    },
    onOpenList: () => {
      openComposerPopover?.(null);
      if (!studioShell?.attached()) applyStudio(true);
      studioShell?.openPlanning();
    },
  });
  planningReuseControl = planningReuse;
  // 칩을 누르면 그 선택을 다시 열어 무엇이 실리는지 본다 — 칩이 상태판이기만 하면 되돌릴 길이 없다.
  planningReuse.chip.addEventListener("click", () => {
    planningReuse.refresh();
    openComposerPopover("planning");
  });
  const effortInitial = loadAiConfig();
  const initialAutonomy: AutonomyLevel = isAutonomyLevel(effortInitial.autonomyLevel)
    ? effortInitial.autonomyLevel
    : "balanced";
  const composerShell: ComposerElements = createComposerElements({
    input,
    collapseButton,
    sendButton,
    abortButton,
    undoAppliedButton,
    contextChips,
    composerChips: el("div"),
    nextSteps: el("div"),
    queueIndicator,
    statusGroup,
    contextMeterButton: contextMeter.button,
    contextMeterPopover: contextMeter.popover,
    onNewChat: () => startNewConversation("manual"),
    onPopoverChange: () => syncCommandBarClearance(),
    preferenceContent: preferenceMemory.element,
    // 대화 중 증류가 목록을 바꾼다 — 열 때마다 다시 읽어야 방금 배운 성향이 보인다.
    onPreferenceOpen: () => preferenceMemory.refresh(),
    planningContent: planningReuse.content,
    // 팝오버를 여는 순간의 상자가 진상이다 — 맵 전환·항목 삭제가 그 사이에 있었을 수 있다.
    onPlanningOpen: () => planningReuse.refresh(),
    // 바깥 클릭 판정은 데크 전체 — 레일의 ⋯ 가 바 밖에 있다(데크 조립 전엔 바 기준).
    isInside: (target) => (deckRoot ?? composerShell.commandBar).contains(target),
    effortChips: {
      initialAutonomy,
      onAutonomyChange: (level) => {
        const resolved = resolveAutonomy(level);
        applyComposerEffortConfig({
          ...loadAiConfig(),
          autonomyLevel: level,
          reasoningEffort: resolved.reasoningEffort,
          agentMode: resolved.agentMode,
        });
        composerShell.syncEffort(level);
      },
    },
    modelLabel: modelChipLabel(),
    onModelPick: (model) => applyComposerEffortConfig(configWithQuickModel(loadAiConfig(), model)),
    onModelClick: () => openAiSettings("first"),
  });
  // 선택 영역 → 채팅 핸드오프. 우클릭 드래그 바·영역 메뉴·검사 패널이 보낸 문장은 여기서 채팅 턴이 된다
  // (예전의 «영역 작업» 창은 폐기). 영역은 선택 칩으로 붙어 Pi 턴의 범위가 된다.
  const handleRegionHandoff = (event: Event): void => {
    const detail = aiRegionHandoffDetail(event);
    if (!detail) return;
    closeRegionResultCard();
    const state = editorState.get();
    const selection = { mapId: detail.mapId, ...detail.region };
    const current = state.selection;
    const same = current && current.mapId === selection.mapId && current.x === selection.x && current.y === selection.y
      && current.width === selection.width && current.height === selection.height;
    if (!same || state.currentMapId !== detail.mapId) {
      editorState.set({ ...(state.currentMapId !== detail.mapId ? { currentMapId: detail.mapId } : {}), selection });
    }
    dismissedSelectionKey = null;
    selectionTaskActive = true;
    // 다른 맵에 묶인 스레드이거나, 같은 맵에서 이미 턴이 도는(또는 대기 중인) 스레드면
    // 새 스레드를 열어 영역 드래그 지시가 독립 스레드로 동시 실행·사이드바 표시되게 한다.
    if (store.getCurrent().maps[detail.mapId]) {
      if (shouldBranchRegionThread(viewed, detail.mapId, detail.region)) {
        startPanelThreadFor(detail.mapId);
      } else if (!viewed.homeDecided) {
        viewed.homeMapId = detail.mapId;
        viewed.homeDecided = true;
        syncConversationState();
      }
    }
    refreshContextChips();
    workspace.showChat();
    restoreCollapsed();
    const text = detail.instruction?.trim() ?? "";
    if (detail.autoRun === false || !text) {
      if (text) restoreComposer(text);
      try {
        input.focus();
      } catch {
        // headless DOM may not implement focus
      }
      return;
    }
    // 드래그로 시킨 대화 일 — 작업 목록·지도 상자가 드래그한 자리를 그대로 쓰게 표식을 남긴다.
    markDragOrigin({ text, mapId: detail.mapId, region: { x: detail.region.x, y: detail.region.y, width: detail.region.width, height: detail.region.height } });
    restoreComposer(text);
    void send();
  };
  if (typeof window !== "undefined" && typeof window.addEventListener === "function") {
    window.addEventListener(AI_REGION_HANDOFF_EVENT, handleRegionHandoff);
  }
  paintConversationSpend = (): void => {
    const conversationSpend = viewed.spend;
    const quiet = conversationSpend.turns === 0 && conversationSpend.tokens === 0;
    // 로컬 CLI 엔진(D8): 대화 누적에 「구독 한도 사용 · 환산 $」를 붙인다. 구독이면 청구가 아니다.
    const cost = conversationSpend.billing === "subscription"
      ? ` · 구독 한도 사용${conversationSpend.costUsd !== undefined ? ` · 환산 $${conversationSpend.costUsd.toFixed(2)}` : ""}`
      : conversationSpend.costUsd !== undefined ? ` · $${conversationSpend.costUsd.toFixed(2)}` : "";
    composerShell.setSpend(quiet ? null : `${formatTokenCount(conversationSpend.turns)}턴 · ${formatTokenCount(conversationSpend.tokens)}토큰${cost}`);
  };
  const commandBar = composerShell.commandBar;
  const commandMenu = composerShell.commandMenu;
  openComposerPopover = composerShell.openPopover;
  composerPopoverKind = composerShell.openKind;
  const stickyProposalZone = el("div", {
    class: "ai-rising-sticky-zone",
    dataset: { testid: "ai-rising-sticky-zone" },
    // 0건 알림을 맵 위에서 잃지 않는 고정 영역. 적용 완료 스트립(`ai-completion-host`)은
    // 여기 살았지만 2026-08-30 에 걷었다 — 요약은 변경 카드가, 되돌리기는 컴포저 액션
    // 행의 `ai-composer-undo` 가 맡는다(맵 위 떠 있는 밴드는 팔레트도 어긋났다).
    children: [proposalNoticeHost],
  });
  // `.ai-rising-overlay` + 그 안의 휘발 로그 존은 사이드 도크에서만 마운트되던 표면이다.
  // 도크가 하나가 되면서 마운트 조건이 영구히 거짓이 되어 통째로 걷었다. 완료 스트립과
  // 0건 알림은 원래도 여기 두면 안 됐고(스티키 존), 지금도 패널 직속 자식이다.
  const historyLogMount = el("div", { class: "ai-history-log-mount" });
  // AI 표면은 기본/전문가 공통 — expert-only board 없음. 시작 화면·스킬·기록이 동일.
  const glassLogMount = el("div", {
    class: "ai-glass-log",
    dataset: { testid: "ai-glass-log" },
    // 로그의 최초 부모. 예전에는 휘발 존이 들고 있다가 mountLog 가 즉시 옮겨 왔다.
    children: [viewed.log, viewed.scroll.notice],
  });
  const mainColumn = el("div", {
    class: "ai-chat-main",
    children: [glassLogMount, historyLogMount],
  });
  // 진단 카드는 왼쪽 패널이 아니라 **오른쪽 아래 느낌표 버튼의 팝오버**에 산다(2026-09-21).
  // 예전에는 이 자리(빈 대화 첫 화면)를 차지했는데, 대화를 시작하면 사라져 자리가 불안정했고
  // 「대화하는 곳」의 첫인상을 진단 목록이 정했다. 표면을 하나로 모은다.
  const peek = createAiSuggestionPeek();
  const suggestions = createProjectSuggestions({
    snapshot: () => ({
      project: store.getCurrent(), projectId: store.getProjectIdentity().id,
      version: (({ lineage, generation }) => `${lineage}:${generation}`)(store.getVersionToken()),
      mapId: mapContext().mapId ?? "",
      // 모델 호출의 조건. 로컬 탐지·배지는 닫혀 있어도 돌아야 하므로(느낌표가 알림이다)
      // 이 값은 **비싼 원격 턴**만 막는다. 팝오버가 열려 있고 턴 중이 아니어야 한다.
      active: !disposed && !viewed.turnBusy && typeof document !== "undefined" && document.visibilityState !== "hidden" && peek.isOpen(),
    }),
    onCountChange: count => peek.setCount(count),
    request: suggestion => {
      // 쓰던 초안을 덮지 않는다(C-74): 초안이 있으면 그 뒤에 덧붙이고 그렇게 했다고 알린다.
      const draft = input.value.trim();
      const next = suggestion.request.trim();
      if (draft && draft !== next && !draft.includes(next)) {
        input.value = `${draft}\n\n${next}`;
        toast("입력 중이던 초안 뒤에 제안을 덧붙였습니다.", "info");
      } else {
        input.value = suggestion.request;
      }
      input.dispatchEvent(new Event("input", { bubbles: true }));
      peek.close();
      // 이어가기는 보이는 대화 탭에서 이어진다(C-61) — 예전에는 작업 탭에 남아 채워진 초안이 보이지 않았다.
      restoreCollapsed();
      workspace.showChat();
      input.focus();
    },
    locate: suggestion => {
      focusEditorRegion({ mapId: suggestion.mapId, x: suggestion.x ?? 0, y: suggestion.y ?? 0, w: 1, h: 1 }, { highlight: true });
      peek.close();
    },
  });
  peek.body.append(suggestions.root);
  // 버튼을 열면 바로 한 번 살펴본다 — 닫힌 동안에는 active 가 거짓이라 타이머가 쉬고 있었다.
  peek.root.addEventListener("click", () => suggestions.refresh());
  const body = el("div", {
    class: "ai-chat-body",
    dataset: { testid: "ai-chat-body" },
    children: [mainColumn],
  });
  const setLogFontSize = (delta: number): void => {
    const next = stepAiFontSize(loadAiFontSize(), delta);
    saveAiFontSize(next);
    applyPanelFontSize(next);
  };
  // 기록 줌 스테퍼(− 100% +)는 데크에서 걷었다(제안서 §01-4). 글자 크기는 설정 모달과 Ctrl+휠.
  body.addEventListener("wheel", (event: WheelEvent) => {
    if (!event.ctrlKey && !event.metaKey) return;
    event.preventDefault();
    setLogFontSize(event.deltaY < 0 ? 1 : -1);
  }, { passive: false });

  // ── 데크: 레일 → 기록 → 컴포저를 한 유리 표면에 담는다(제안서 A, D1) ──
  const rail = createDeckRail();
  setRailRoleNameHook = (name) => rail.setRoleName(name);
  rail.root.querySelector(".ai-deck-rail-who")?.append(threadHead);
  // Primary actions stay in the header; secondary controls keep their original
  // handlers and popovers, but live in the labelled overflow menu.
  // 작업 목록 입구 — 열린 도크 위쪽(rail.actions)과 접힌 레일(collapsedRestore 옆). 둘 다 상태 줄의 「작업 N개」 와 같은 목록을 연다.
  const dockJobEntry = createJobEntry("dock");
  const railJobEntry = createJobEntry("rail");
  // 버튼 줄이기 2회차: 「새 대화」·모델 칩은 ⋯ 메뉴 안으로(아래 secondaryActions). 레일 머리는 ⋯ 와 접기만 남는다.
  rail.actions.append(dockJobEntry.button, composerShell.menuToggle, collapseButton);
  peek.headerButton.addEventListener("click", () => suggestions.refresh());
  const menuLabeled = (button: HTMLElement | null, label: string): void => {
    if (!button || button.querySelector(".ai-command-menu-label")) return;
    button.classList.add("ai-assistant-menu-row");
    button.append(el("span", { class: "ai-command-menu-label", text: label }));
  };
  menuLabeled(composerShell.newChatButton, "새 대화");
  menuLabeled(composerShell.preferenceToggle, "AI가 기억한 취향");
  menuLabeled(composerShell.planningToggle, "저장한 기획");
  const planningMenuItem = composerShell.planningToggle;
  syncPlanningMenu = (): void => {
    if (!planningMenuItem) return;
    planningMenuItem.hidden = activePlanningItems(listMapPlanningItems(currentPlanningMapId())).length === 0;
  };
  syncPlanningMenu();
  // 메뉴 안에서 새 대화를 시작하면 메뉴를 닫는다 — 빈 대화 위에 메뉴가 남아 입력칸을 가리지 않게.
  composerShell.newChatButton.addEventListener("click", () => { if (composerPopoverKind() === "menu") openComposerPopover(null); });
  // 상태 문장은 레일이 든다 — 컴포저 행의 상태 그룹은 멈추기 버튼 자리만 남는다.
  rail.statusSlot.append(status);
  const quotaChip = renderAiQuotaChip(() => openAiSettings("first"));
  // 모델 이름은 설정 시트 맨 위에만 둔다. 연결이 없을 때는 잠금 막의 「AI 연결하기」가 같은 창을 연다.
  void quotaChip;
  // ⋯ 메뉴·성향·맥락 팝오버는 토글이 있는 레일 아래 오른쪽에 붙는다 — 열림/닫힘 기계는 컴포저 것 그대로.
  // 컴포저 위로 띄우면 기록과 레일을 덮어 토글 자신이 가려진다(실측 2026-09-03).
  rail.root.append(commandMenu, composerShell.preferencePopover, composerShell.planningPopover, contextMeter.popover);
  // 팀 패널: 레일 아래 접힌 막대. 유휴 상태(본문 숨김)에서도 「누가 무엇을 하는지」 한 줄이 보인다.
  const teamPanel = createTeamPanel(loadAiConfig().piTeam ?? DEFAULT_PI_TEAM, { alwaysVisible: true });
  const deck = el("div", {
    class: "ai-deck",
    attrs: { id: "ai-panel-deck" },
    dataset: { testid: "ai-deck" },
    children: [rail.root, body, outcomeSlot, commandBar],
  });
  deckRoot = deck;
  commandBarAnchor = commandBar;
  syncThreadChrome();
  rail.root.after(backToLeadBar);

  /**
   * AI 미연결 잠금 막. 채팅창 위를 덮어 "지금은 쓸 수 없다" 를 몸으로 알게 한다.
   *
   * 왜 오버레이인가 (2026-09-22): 이전에는 placeholder 문구와 톱바 칩으로만 알렸는데,
   * 그건 **읽어야 아는** 신호다. 사용자는 지시를 쓰고 보낸 뒤에야 막힌다는 걸 알았다.
   * 이 앱에서 AI 는 핵심 시스템이므로, 없으면 그 자리가 비어 보여야 한다.
   *
   * 입력 자체를 비활성하지는 않는다 — 쓰다가 로그인하면 그대로 이어 쓸 수 있어야 하고,
   * 무엇보다 "왜 못 쓰는지" 를 읽는 동안 커서가 살아 있으면 다시 눌러 보게 된다.
   */
  const lockScrim = createAiLockScrim({
    onOpenSettings: () => openAiSettingsModal(),
    onLockChange: (locked) => {
      panel?.classList.toggle("is-ai-locked", locked);
      // 입력은 계속 쓸 수 있게 두되(이어 쓰기), 보조기술에는 잠겼다는 사실과 이유를 같은 문장으로 알린다(C-60).
      if (locked) {
        input.setAttribute("aria-disabled", "true");
        input.setAttribute("aria-describedby", AI_LOCK_DESCRIBEDBY);
      } else {
        input.removeAttribute("aria-disabled");
        if (input.getAttribute("aria-describedby") === AI_LOCK_DESCRIBEDBY) input.removeAttribute("aria-describedby");
      }
      // 막이 덮은 본문(스타터·대화 기록)은 키보드·낭독기로도 닿지 않게 한다. 막 자신과
      // 컴포저(commandBar, body 밖)는 살려 둔다 — 쓰다가 로그인하면 이어 쓸 수 있어야 한다.
      for (const child of body.children) {
        if (child !== lockScrim.element && child instanceof HTMLElement) child.inert = locked;
      }
    },
  });
  body.append(lockScrim.element);

  const panel = el("aside", {
    class: "ai-chat-panel is-left-sidebar",
    attrs: { "aria-label": "AI" },
    dataset: {
      testid: "ai-panel",
      uiDensity: "shared",
      chatDock: "float",
      aiConversation: "empty",
    },
    children: [toolbar, deck, collapsedRestore, railJobEntry.button, collapsedUndo, stickyProposalZone],
  });
  teamPanel.onToggle((open) => panel.classList.toggle("is-team-open", open));
  panelRoot = panel;
  const teamSidebar = createAiTeamSidebar({ settings: teamPanel.root });
  // The workspace owns the live team surface; wide mode temporarily moves it.
  panel.append(teamSidebar.root);
  const workspace = createAiWorkspace({ panel, deck, body, commandBar, outcome: outcomeSlot, team: teamSidebar, input,
    showTeamUi: true,
    suppressInboxPresence: (presence) => isLeadThread(viewed) && presence.ticketId !== undefined && leadOrchestrator.ownsTicket(presence.ticketId),
    requestOpen: () => restoreCollapsed(), requestFold: () => { wideAssistant.close(); if (!collapsed) toggleCollapsed(); } });
  refreshInboxHook = () => workspace.refreshInbox();
  // AI 존재감 세 표면 중 지도 쪽 둘 — 지도 위 이름표와 지도 아래 상태 줄. 같은 원천(aiPresence)만 본다.
  const unmountStatusBar = mountAiStatusBar();
  const unmountMapPresence = mountAiMapPresence();
  // panel 이 선언된 뒤에 첫 판정을 한다 — 앞에서 부르면 TDZ 로 죽는다(실측: 부팅이
  // `Cannot access 'panel' before initialization` 로 멈추고 캔버스가 그려지지 않았다).
  lockScrim.sync();
  const wideButton = el("button", { class: "ai-activity-expand", attrs: { type: "button", "aria-label": "조수 크게 보기", "aria-expanded": "false", "aria-haspopup": "dialog" }, dataset: { testid: "ai-wide-open" }, children: [deckIcon("expand"), el("span", { text: "크게 보기" })] }) as HTMLButtonElement;
  wideButton.classList.add("ai-deck-wide-open");
  wideButton.replaceChildren(deckIcon("expand"));
  deck.querySelector(".ai-deck-rail-actions")?.append(wideButton);
  const wideAssistant = createAssistantWide(panel, teamSidebar.root, wideButton, () => teamSidebar.openFirstMember(), on => workspace.setWide(on));
  // 느낌표 버튼도 같은 관례다 — 패널이 수명을 소유하고, 배치는 editor.ts 가 캔버스 영역으로 옮긴다.
  panel.append(peek.root);
  // 오버레이가 컴포저를 덮지 않도록 "바 + 열린 팝오버"의 최상단까지를 실측해 CSS 변수로 흘린다.
  // (bottom 76px 고정은 칩 행 + 여러 줄 입력으로 커진 바를 덮었다 — H01 실측.)
  // 하단 여백(--ai-command-bar-inset)도 같은 실측에서 나온다 — 144px 하드코딩은 실제
  // 바 높이와 어긋나 있었고, 두 값이 서로 다른 소스를 보면 반드시 갈라진다.
  // 데크가 표면 하나이므로 clearance 도 데크 사각형 하나에서 나온다(열린 팝오버 포함).
  let lastClearance = "";
  let lastInset = "";
  syncCommandBarClearance = (): void => {
    const rect = deck.getBoundingClientRect();
    if (rect.height <= 0 || typeof window === "undefined") return;
    const top = Math.min(rect.top, composerShell.measuredTop());
    const clearance = `${Math.max(60, Math.ceil(window.innerHeight - top) + 12)}px`;
    const inset = `${Math.max(72, Math.ceil(rect.height) + 24)}px`;
    // 같은 값을 다시 쓰지 않는다 — body 의 사용자 변수는 문서 전체 스타일을 무효화한다.
    if (clearance !== lastClearance) { lastClearance = clearance; panel.style.setProperty("--ai-command-bar-clearance", clearance); }
    if (inset !== lastInset) { lastInset = inset; document.body?.style.setProperty("--ai-command-bar-inset", inset); }
  };
  const commandBarClearanceObserver =
    typeof ResizeObserver !== "undefined" ? new ResizeObserver(syncCommandBarClearance) : null;
  commandBarClearanceObserver?.observe(deck);
  // 저장된 글자 크기를 부팅 시 즉시 적용(영속 — V3C).
  applyAiFontSize(panel, loadAiFontSize());
  applyAiBackgroundOpacity(panel, loadAiBackgroundOpacity());
  applyAiRenderWeight(loadAiRenderWeight());
  // 헤드리스/콘솔 디버깅용 하네스 접근점: window.__oprnAiHarness() → 주입 포함 원본 메시지 + 감사 로그.
  const harnessAccessor = () => viewed.controller.session?.getHarnessSnapshot() ?? null;
  if (typeof window !== "undefined") {
    window.__oprnAiHarness = harnessAccessor;
  }

  // 크기 소유자는 하나다: 컴포저 캡슐(commandBar)의 폭. 예전에는 glass=카드(폭+높이),
  // side=에디터 셸 컬럼, float=캡슐 3가지를 도크별 localStorage 키로 따로 들고 있었고
  // 리사이즈 핸들의 방향·앵커·aria 도 도크마다 갈렸다.
  const resizableDock = (): boolean =>
    !panel.classList.contains("is-studio")
    && !panel.classList.contains("is-docked")
    && !collapsed;
  // 크기 조절 크롬은 aiChatResizeChrome.ts 가 갖는다. 패널은 상태 세 질문만 넘긴다 —
  // 접힘·유리 접힘 같은 가변 플래그는 여기 `let` 이 계속 소유하므로 게터로 준다.
  const resizeChrome = createChatResizeChrome({
    panel,
    deck,
    resizable: resizableDock,
  });
  const applySize = resizeChrome.applySize;
  const mountResizeHandle = resizeChrome.mountHandle;

  // 위치 이동 크롬은 aiDeckMoveChrome.ts 가 갖는다 — 레일 드래그로 데크를 캔버스 위 아무 데나 놓는다.
  // 저장 위치(oprn:ai-deck-pos)는 패널 CSS 변수로 들어가 접힘 알약도 같은 자리에 선다.
  const moveChrome = createDeckMoveChrome({
    panel,
    deck,
    rail: rail.root,
    movable: () => !panel.classList.contains("is-left-sidebar") && resizableDock(),
  });

  /**
   * 로그 배치의 **단일 상태 함수**. (도크 × 기록/스튜디오) → 슬롯 하나.
   *
   * 예전에는 같은 `log` 엘리먼트를 `applyComposerViewPolicy`·`applyHistoryOpen`·`applyStudio`
   * 세 곳에서 제각 `remove()` + `append()` 로 재부모화해서, 어떤 상태에서 로그가 어떤
   * 마운트에 사는지를 코드만 보고는 알 수 없었다 — 기록을 닫으면 혼발 존에 넣었다가
   * 바로 뒤이어 도크 정책이 다시 유리 마운트로 집어오는 식이었다. 이제 배치는 이 둠만 정한다.
   *
   * 슬롯은 `panel.dataset.logSlot` 으로 노출한다 — 부모 체인을 뒤지지 않고 현재 배치를
   * 읽을 수 있게 하는 단일 지표다.
   */
  const mountLog = (): void => {
    // 슬롯은 둘이다: 기록/스튜디오가 열려 있으면 기록 마운트, 아니면 유리 마운트.
    // (도크 × 기록/스튜디오 3×2 표가 이 한 줄로 줄었다. "volatile" 슬롯은 사이드
    // 도크와 함께 사라졌다.)
    const slot = historyOpen || studio ? "history" : "glass";
    const target = slot === "history" ? historyLogMount : glassLogMount;
    panel.dataset.logSlot = slot;
    const { log, scroll } = viewed;
    if (log.parentElement === target) return;
    log.remove();
    target.append(log, scroll.notice);
  };
  /**
   * 조수가 **일하는 중이거나 사용자의 결정을 기다리는 중**인가 — 유휴 판정의 단일 소스.
   *
   * 왜 한 곳에 모으는가 (실측 결함): 유휴 접힘(GLASS_FOLD_IDLE_MS)과 유휴 레이아웃
   * (is-glass-idle)이 각자 "바쁨"을 따로 세고 있었고, 둘 다 진행 중인 **턴**만 봤다. 그래서
   * 턴이 끝난 뒤 8초가 지나면, 결정을 기다리는 제안 카드가 붙어 있든 대기 큐에 다음 지시가
   * 남아 있든 자율 런 표면이 살아 있든 상관없이 본문이 접혔다 — 사용자에게는 "작동 중인데
   * 닫혔다" 로 보인다. 접힘은 대화 본문(.ai-chat-body)을 통째로 접으므로 그 안에 있는 제안
   * 카드·런 체크리스트가 함께 사라진다.
   *
   * 위치: `panel` 이 만들어진 **뒤**에 둔다. 위쪽(런 표면 선언부)에 두면 조립 중 어떤 경로가
   * 이 함수를 부르는 순간 `const panel` 의 TDZ 를 읽어 ReferenceError 로 패널 전체가 죽는다 —
   * 지금 호출자는 아래 두 곳(syncGlassIdle·canScheduleGlassFold)뿐이지만, 그 사실에 기대는
   * 대신 선언 순서로 못 박는다.
   */
  const assistantEngaged = (): boolean =>
    viewed.turnBusy
    || runningProgress !== null
    || panel.classList.contains("is-turn-running")
    || compacting
    || workPlanSurfaceState?.active === true
    || viewed.pendingSends.length > 0
    || applyingProposal
    || proposalApi.pendingProposalMessage !== null
    || hasPendingQuestion();
  const syncComposerFocus = (): void => {
    const active = typeof document === "undefined" ? null : document.activeElement;
    panel.classList.toggle("is-composer-focused", Boolean(active && commandBar.contains(active)));
  };
  syncGlassIdle = (): void => {
    const log = viewed.log;
    const busy = assistantEngaged()
      || Boolean(log.querySelector("[data-testid=ai-command-row-assistant]"))
      || Boolean(log.querySelector("[data-testid=ai-command-row-user]"))
      || log.childElementCount > 0;
    const idle = !busy;
    // `is-glass-idle`(glass 전용)과 `is-map-first-idle`(dock !== "float" 조건)은 둘 다
    // float 단일 도크에서 절대 참이 될 수 없어 삭제했다. 남는 축은 하나다.
    // 유휴·빈 대화는 입력줄을 좁히고, 턴·대화가 있으면 로그 카드를 펼친다.
    workspace.setEmpty(idle && !historyOpen);
    panel.classList.toggle("is-assistant-idle", idle);
    panel.classList.toggle("is-assistant-log-open", !idle);
    syncComposerFocus();
    syncConversationState();
    syncDeckState();
  };
  // 데크 상태 하나가 레일 점·문장, 패널 data-ai-state, 접힘 알약을 함께 움직인다(제안서 P4).
  // 「확인 필요」 는 상태 배지 톤이 아니라 승인 대기·질문 대기·접힘 중 알림 점에서 나온다.
  let lastDeckState: DeckState | null = null;
  let lastDeckRestoreKey = "";
  syncDeckState = (): void => {
    const pendingApproval = proposalApi.pendingProposalMessage !== null || hasPendingQuestion();
    const attention = pendingApproval || panel.classList.contains("is-turn-attention");
    const state: DeckState = panel.classList.contains("is-turn-error")
      ? "error"
      : attention
        ? "attention"
        : deckStateOfTone(statusToneOf(sourceTextOf(status)));
    const statusText = sourceTextOf(status);
    if (state !== lastDeckState) {
      lastDeckState = state;
      rail.setState(state);
      if (panel.dataset.aiState !== state) panel.dataset.aiState = state;
    }
    const restoreKey = `${state}|${pendingApproval ? 1 : 0}|${state === "idle" ? "" : statusText}`;
    if (restoreKey !== lastDeckRestoreKey) {
      lastDeckRestoreKey = restoreKey;
      setRestoreButtonState(collapsedRestore, state, statusText, pendingApproval ? 1 : 0);
    }
  };
  let lastRailContext: string | null = null;
  syncRailContext = (): void => {
    const mapName = mapContext().mapName;
    if (mapName === lastRailContext) return;
    lastRailContext = mapName;
    rail.setContext(mapName);
  };
  syncRailContext();
  syncDeckState();
  const applyComposerViewPolicy = (): void => {
    if (!historyOpen && !studio) {
      viewed.startScreen?.remove();
      viewed.startScreen = null;
      syncGlassIdle();
    }
    mountLog();
    syncConversationState();
  };

  // 셰브론이 여닫는 것은 하나다: 패널 전체(칩 접힘). glass 도크의 본문 접힘(fold)이
  // 두 번째 축이었고 함께 사라졌다.
  const syncCollapseButtonChrome = (): void => {
    const shut = collapsed;
    const label = shut ? "조수 펼치기" : "조수 접기";
    collapseButton.replaceChildren(deckIcon(studio ? "chevron-down" : "chevron-right"));
    collapseButton.setAttribute("title", label);
    collapseButton.setAttribute("aria-label", label);
    collapseButton.setAttribute("aria-expanded", String(!shut));
  };
  const applyCollapsed = (): void => {
    if (collapsed) panel.classList.add("is-collapsed");
    else {
      panel.classList.remove("is-collapsed");
      // 접힌 동안 쌓인 알림 점(완료/오류)은 펼치는 순간 확인한 것으로 보고 지운다.
      panel.classList.remove("is-turn-attention", "is-turn-error");
    }
    syncCollapseButtonChrome();
    collapsedRestore.setAttribute("aria-expanded", String(!collapsed));
    deck.inert = collapsed;
    toolbar.inert = collapsed;
    stickyProposalZone.inert = collapsed;
    // 대화 카드가 화면에 있는지 — 지도 위·아래 진행 표시가 대화 카드와 같은 말을 되풀이하지 않게 CSS·상태 줄이 읽는다.
    // 알림(아래 dispatch)을 받는 쪽이 읽으므로 클래스를 먼저 맞춘다.
    if (typeof document !== "undefined" && document.body) document.body.classList.toggle("ai-dock-collapsed", collapsed);
    // 열린 조수 — 셸·맵 표면이 읽는 공용 상태 클래스(버튼 줄이기 2회차: 열린 동안 상단 「조수」·알약 「조수에게 맡기기」 를 걷는다).
    if (typeof document !== "undefined" && document.body) document.body.classList.toggle("has-assistant-open", !collapsed);
    panel.dispatchEvent(new Event("oprn:ai-panel-collapse", { bubbles: true }));
    if (typeof document !== "undefined" && document.body) document.body.classList.add("ai-command-bar-active");
    applySize(); // 접힘 상태에서는 커스텀 크기를 해제한다.
    syncDeckState();
  };
  clearAutoCollapseTimer = (): void => {
    if (autoCollapseTimer !== null && typeof window !== "undefined") window.clearTimeout(autoCollapseTimer);
    autoCollapseTimer = null;
  };
  // 접힌 패널을 AI 작업용으로 펼친다. 이미 열려 있으면 폭만 유지하고 종료 후 재접기 플래그는 유지.
  // 자동 경로 — 사용자의 저장된 접힘 선택(savePanelCollapsed)은 건드리지 않는다.
  expandForAiWork = (): void => {
    if (typeof window !== "undefined") window.dispatchEvent(new Event("oprn:ai-panel-open"));
    clearAutoCollapseTimer();
    workspace.showChat();
    if (!collapsed) {
      applyCollapsed();
      return;
    }
    collapsed = false;
    if (studio) applyStudio(false);
    applyCollapsed();
  };
  // 턴이 끝나면 조수를 열어 둔다. 예전에는 유리/입력줄이 0ms 로 다시 접혀
  // 답장이 48px 얼굴 뒤로 사라졌다. 접기는 접기 버튼만.
  scheduleCollapseAfterAiWork = (): void => {
    clearAutoCollapseTimer();
    collapseAfterAiWork = false;
  };
  const toggleCollapsed = (): void => {
    clearAutoCollapseTimer();
    collapsed = !collapsed;
    // 수동으로 접으면 예약 취소. 수동으로 펼치면 다음 AI 턴 전까지는 연 상태 유지.
    collapseAfterAiWork = false;
    if (collapsed && studio) applyStudio(false); // 접으면 스튜디오도 해제.
    if (collapsed && historyOpen) applyHistoryOpen(false);
    savePanelCollapsed(collapsed);
    applyCollapsed();
    if (collapsed) collapsedRestore.focus({ preventScroll: true });
    // 턴 중에 접혔는지가 「답장이 안 보였다」류 신고의 갈림길이다.
    recordAiUiEvent({ surface: "panel", action: AI_UI_ACTIONS.panelCollapse, detail: { collapsed, turnBusy: viewed.turnBusy, via: "toggle" } });
  };
  const restoreCollapsed = (): void => {
    // 공개 진입점("조수 열기" · openAiAssistantPanel · 브리지 open)이 여기로 온다.
    // 이미 열림(!collapsed)으로 기억돼 있어도 도크 불일치 등으로 가려져 있을 수 있으므로
    // 열기 신호를 보내고 DOM 상태를 다시 맞춘다.
    if (typeof window !== "undefined") window.dispatchEvent(new Event("oprn:ai-panel-open"));
    if (!isBlankIdleThread(viewed)) {
      void markThreadSeen(scopeOf(viewed), viewed.id, now());
    }
    if (!collapsed) {
      applyCollapsed();
      (input.disabled ? collapseButton : input).focus({ preventScroll: true });
      return;
    }
    clearAutoCollapseTimer();
    collapsed = false;
    collapseAfterAiWork = false; // 레일 클릭으로 연 직후 타이머에 다시 접히지 않게
    savePanelCollapsed(false);
    applyCollapsed();
    // 열자마자 칠 수 있게 입력창에 둔다 — 예전엔 「접기」 단추에 있어 입력창을 한 번 더 눌러야 했다.
    (input.disabled ? collapseButton : input).focus({ preventScroll: true });
    recordAiUiEvent({ surface: "panel", action: AI_UI_ACTIONS.panelCollapse, detail: { collapsed: false, turnBusy: viewed.turnBusy, via: "rail" } });
  };
  collapseButton.addEventListener("click", toggleCollapsed);
  collapsedRestore.addEventListener("click", restoreCollapsed);
  // 좁은 창(<1000px)에서는 도크가 캔버스 폭을 가져가지 못해 패널이 캔버스 위에 뜬다(C-57). 그때는 덮개 모드임을
  // 숨기지 않는다 — 캔버스를 덮는 막을 깔고, 막을 누르면 패널을 접는다. 넓은 창에서는 CSS 가 막을 숨긴다.
  const overlayScrim = el("div", {
    class: "ai-panel-scrim",
    attrs: { "aria-hidden": "true", title: "조수 접기" },
    dataset: { testid: "ai-panel-scrim" },
    on: { click: () => { if (!collapsed) toggleCollapsed(); } },
  });
  const mountOverlayScrim = (): void => {
    const dock = panel.closest(".ai-right-dock");
    if (dock && overlayScrim.parentElement !== dock) dock.prepend(overlayScrim);
  };
  panel.addEventListener("oprn:ai-panel-collapse", mountOverlayScrim);
  if (typeof requestAnimationFrame === "function") requestAnimationFrame(() => { if (!disposed) mountOverlayScrim(); });
  commandBar.addEventListener("focusin", syncGlassIdle);
  commandBar.addEventListener("focusout", () => {
    // focusout 은 다음 포커스보다 먼저 난다 — 같은 틱의 새 activeElement 를 읽게 미룬다.
    queueMicrotask(syncGlassIdle);
  });
  // pointerenter/leave + keydown·input·focusin·wheel·scroll 5종 리스너는 유휴 자동
  // 접힘 타이머를 다시 세기 위한 배선이었다. 타이머가 사라져 리스너도 사라진다.
  applyCollapsed();
  refreshSendEnabled(); // 부트 직후도 보낼 게 없으므로 전송은 비활성에서 시작해야 한다.

  // 적용 결과 스토어는 이제 컴포저의 되돌리기 버튼 하나만 구동한다(맵 위 밴드 없음).
  // 히스토리 이벤트도 같이 듣는다 — 사용자가 직접 편집하면 AI 체크포인트가 top 에서
  // 밀리므로 그 순간 버튼이 사라져야 한다(`completionUndoIsCurrent`).
  const renderCompletion = (context: AiApplyCompletionContext | null): void => {
    appliedCompletion = disposed ? null : context;
    refreshUndoApplied();
  };
  const unsubscribeCompletion = subscribeAiApplyCompletion(renderCompletion);
  if (typeof window !== "undefined") window.addEventListener(MAP_EDIT_HISTORY_EVENT, refreshUndoApplied);

  applyHistoryOpen = (next: boolean): void => {
    historyOpen = next;
    headerMenu.setHistoryOpen(next);
    composerMenu.setHistoryOpen(next);
    if (historyOpen) {
      panel.classList.add("is-history-open");
      panel.classList.add("is-docked");
      historyButton.replaceChildren(deckIcon("x"));
      historyButton.setAttribute("title", "전체 기록 닫기");
      historyButton.setAttribute("aria-label", "전체 기록 닫기");
    } else {
      panel.classList.remove("is-history-open", "is-docked");
      historyButton.replaceChildren(deckIcon("clock"));
      historyButton.setAttribute("title", "전체 기록 열기");
      historyButton.setAttribute("aria-label", "전체 기록 열기");
    }
    if (typeof document !== "undefined" && document.body) {
      // fixed 오버레이 inset 도킹 body 클래스는 쓰지 않는다(이중 패딩 흔들림).
      document.body.classList.remove("ai-panel-docked");
      document.body.classList.add("ai-command-bar-active");
    }
    applySize();
    applyComposerViewPolicy();
  };
  historyButton.addEventListener("click", () => applyHistoryOpen(!historyOpen));

  // 스튜디오 모드: 타일 에디터를 덮는 장면|모니터|채팅+덱 셸. 기본 입력줄 캡슐은 그대로 둔다.
  applyStudio = (next: boolean): void => {
    studio = next;
    workspace.setStudio(next);
    if (typeof localStorage !== "undefined") localStorage.setItem(STUDIO_MODE_KEY, studio ? "1" : "0");
    if (studio) {
      clearAutoCollapseTimer();
      if (collapsed) {
        collapsed = false;
        collapseAfterAiWork = false; // 스튜디오 진입은 사용자 의도 — 자동 재접기 안 함
        savePanelCollapsed(false);
        applyCollapsed();
      }
      panel.classList.add("is-studio", "chat-dock-float");
      applySize(); // 크기만 해제하고 배경 농도·글자 크기 설정은 유지한다.
      // 로그 슬롯은 기록 마운트. is-history-open 은 다른 오버레이라 붙이지 않는다.
      historyOpen = true;
      panel.classList.remove("is-docked", "is-history-open");
      if (typeof document !== "undefined" && document.body) {
        document.body.classList.remove("ai-panel-docked");
        document.body.classList.add("ai-studio-open");
      }
      studioShell?.attach(panel, { historyLogMount, commandBar });
      studioShell?.setStatus(sourceTextOf(status));
      studioShell?.setWorkPlan(workPlanSurfaceState?.active ? workPlanSurfaceState.plan : null, workPlanSurfaceState?.active === true);
      studioShell?.setChangePreview(lastStudioChange);
      studioShell?.setToolLines(studioToolLines);
      studioButton.setAttribute("aria-label", "AI 스튜디오 되돌리기");
      publishAiStudioChange(true);
      applyComposerViewPolicy();
    } else {
      studioShell?.detach();
      panel.classList.remove("is-studio", "chat-dock-float");
      studioButton.setAttribute("aria-label", "AI 스튜디오 펼치기");
      if (typeof document !== "undefined" && document.body) document.body.classList.remove("ai-studio-open");
      publishAiStudioChange(false);
      applyHistoryOpen(false);
    }
    // 선택 범위 칩은 맵 화면에서만 선다 — 스튜디오에 들어가면 걷고, 나오면 다시 붙인다(C-59).
    refreshContextChips();
  };
  const fillStudioInput = (text: string): void => {
    input.value = text;
    input.dispatchEvent(new Event("input"));
    refreshSendEnabled();
    input.focus();
  };
  studioShell = createStudioShell({
    onExit: () => applyStudio(false),
    onFontZoom: (delta) => setLogFontSize(delta),
    onUseTool: (tool) => {
      const lead = tool.description.split(/[.\n]/u)[0]?.trim() || tool.name;
      fillStudioInput(`${lead} (${tool.name})`);
    },
  });
  // 스튜디오를 «끄는» 길은 셸의 requestExit 를 지난다 — 작업 중·결과 대기 레인이 있으면 확인창이 먼저다.
  const toggleStudio = (): void => {
    if (studio && studioShell?.attached()) studioShell.requestExit();
    else applyStudio(!studio);
  };
  studioButton.addEventListener("click", toggleStudio);
  const onStudioToggleRequest = (): void => toggleStudio();
  if (typeof window !== "undefined") window.addEventListener(AI_STUDIO_TOGGLE_EVENT, onStudioToggleRequest);

  // float 컴포저 ☰ — 헤더 햄버거와 **동일한 항목 구현**(aiActionMenu.ts) + 스킬 찾기·설정.
  // 열림 상태는 컴포저 셸이 소유하므로 직접 hidden 을 만지지 않는다(두 곳이 상태를 들면
  // aria-expanded 가 실제와 갈라진다).
  const closeCommandMenu = (): void => {
    if (composerPopoverKind() === "menu") openComposerPopover(null);
  };
  const composerMenu = createAiActionMenuItems({
    meta: {
      // 값(%)이 있을 때만 메타를 붙인다 — 세션 전의 빈 자리표시를 메뉴에 올리지 않는다(C-71).
      compact: () => { const text = contextMeter.button.textContent?.trim() ?? ""; return /\d/u.test(text) ? text : null; },
      tools: () => String(filterToolCategories("").reduce((count, category) => count + category.tools.length, 0)),
      settings: () => modelChipLabel(),
    },
    variant: "composer",
    close: closeCommandMenu,
    actions: sharedMenuActions,
  });
  refreshAcceptanceMenus = () => {
    const available = stickyChecklist.hasSnapshot();
    // lib.dom 의 hidden 은 `boolean | "until-found"` 다 — 그대로 넘기면 build 의
    // tsc --noEmit 이 막는다(HEAD 에서도 깨져 있던 2건). "until-found" 는 숨은 상태이므로
    // 불리언으로 좁히는 것이 의미도 맞다.
    const hidden = Boolean(stickyChecklist.root.hidden);
    headerMenu.setAcceptanceState(available, hidden);
    composerMenu.setAcceptanceState(available, hidden);
  };
  refreshAcceptanceMenus();
  // 구 이름은 `refreshDockLabels` 였다 — 도크별 버튼 라벨을 다시 계산하는 일이 본업이었고,
  // 그 일이 없어진 지금 남은 것은 "패널 표면을 현재 상태에 맞춰 다시 그린다" 하나다.
  applyAssistantViewPolicy = (): void => {
    if (panel.dataset.chatDock !== "float") panel.dataset.chatDock = "float";
    applyComposerViewPolicy();
    syncCommandBarClearance();
    applySize();
    mountResizeHandle();
  };
  applyAssistantViewPolicy();
  // ⋯ 는 네 줄만. 나머지(지침·프리셋·진단)는 설정 시트. 모델 이름은 그 시트 맨 위.
  const byTestId = (id: string): HTMLElement | null => composerMenu.items.find((item) => item.dataset.testid === id) ?? null;
  const promoted = ["ai-command-menu-instructions", "ai-command-menu-acceptance-show", "feature16-open-quests-composer", "feature16-open-presets-composer", "feature16-open-library-composer"];
  const promotedItems = promoted.flatMap((id) => { const node = byTestId(id); return node ? [node] : []; });
  const devItems = composerMenu.advanced.filter((item) => !promoted.includes(item.dataset.testid ?? ""));
  const compactItem = devItems.find((item) => item.dataset.testid === "ai-command-menu-compact");
  if (compactItem) compactItem.hidden = true;
  let sheet: HTMLElement | null = null;
  let onSettingsEscape: (event: KeyboardEvent) => void = () => {};
  const closeSheet = (): void => {
    if (!sheet || sheet.hidden) return;
    sheet.hidden = true;
    document.removeEventListener("keydown", onSettingsEscape);
  };
  const dev = el("details", { class: "ai-command-menu-advanced ai-assistant-settings-dev", dataset: { testid: "ai-command-menu-advanced" } });
  dev.append(
    el("summary", { class: "ai-command-menu-advanced-summary", children: [el("span", { text: "고급·진단" })] }),
    ...devItems,
    el("button", {
      class: "ai-command-menu-item",
      attrs: { type: "button", role: "menuitem" },
      dataset: { testid: "ai-command-menu-wide" },
      children: [deckIcon("expand"), el("span", { class: "ai-command-menu-label", text: "크게 보기" })],
      on: { click: () => { closeSheet(); panel.querySelector<HTMLButtonElement>("[data-testid='ai-wide-open']")?.click(); } },
    }),
    el("button", {
      class: "ai-command-menu-item",
      attrs: { type: "button", role: "menuitem" },
      dataset: { testid: "ai-debug-meta-toggle" },
      children: [deckIcon("eye"), el("span", { class: "ai-command-menu-label", text: "실행 정보" })],
      on: { click: () => { const on = panel.dataset.aiDebug === "1"; if (on) delete panel.dataset.aiDebug; else panel.dataset.aiDebug = "1"; } },
    }),
  );
  const modelLine = el("button", {
    class: "ai-assistant-settings-model",
    attrs: { type: "button", "aria-label": "AI 설정 열기" },
    dataset: { testid: "ai-assistant-settings-model" },
    on: { click: () => { closeSheet(); openAiSettings("first"); } },
  }) as HTMLButtonElement;
  const paintModelLine = (): void => { modelLine.textContent = modelChipLabel() ?? "모델"; };
  paintModelLine();
  if (typeof window !== "undefined") window.addEventListener(AI_CONFIG_CHANGED_EVENT, paintModelLine);
  quotaChip.element.hidden = true;
  const settingsSheet = el("div", {
    class: "ai-composer-popover ai-assistant-settings-sheet",
    attrs: { hidden: "", role: "dialog", "aria-label": "설정" },
    dataset: { testid: "ai-assistant-settings-sheet" },
    children: [modelLine, ...promotedItems, dev, quotaChip.element],
  });
  sheet = settingsSheet;
  settingsSheet.hidden = true;
  const settingsItem = el("button", {
    class: "ai-command-menu-item ai-assistant-menu-row",
    attrs: { type: "button", role: "menuitem", "aria-label": "설정" },
    dataset: { testid: "ai-command-menu-settings" },
    children: [deckIcon("gear"), el("span", { class: "ai-command-menu-label", text: "설정" })],
    on: { click: () => {
      closeCommandMenu();
      settingsSheet.hidden = false;
      document.addEventListener("keydown", onSettingsEscape);
    } },
  });
  onSettingsEscape = (event: KeyboardEvent): void => {
    if (event.key !== "Escape" || settingsSheet.hidden) return;
    event.preventDefault();
    closeSheet();
    composerShell.menuToggle.focus();
  };
  const logItem = el("button", {
    class: "ai-command-menu-item ai-assistant-menu-row",
    attrs: { type: "button", role: "menuitem" },
    dataset: { testid: "ai-command-menu-logs" },
    children: [deckIcon("copy"), el("span", { class: "ai-command-menu-label", text: "로그 복사" })],
    on: { click: () => { closeCommandMenu(); panel.querySelector<HTMLButtonElement>("[data-testid='ai-workspace-log-copy']")?.click(); } },
  });
  commandMenu.replaceChildren(
    composerShell.newChatButton,
    settingsItem,
    ...(composerShell.preferenceToggle ? [composerShell.preferenceToggle] : []),
    logItem,
    ...(planningMenuItem ? [planningMenuItem] : []),
  );
  rail.root.append(settingsSheet);
  const onSettingsPointerDown = (event: Event): void => {
    if (settingsSheet.hidden) return;
    const target = event.target;
    if (target instanceof Node && (settingsSheet.contains(target) || settingsItem.contains(target))) return;
    closeSheet();
  };
  if (typeof document !== "undefined") document.addEventListener("pointerdown", onSettingsPointerDown);
  compactChip = el("button", {
    class: "ai-context-compact-chip",
    text: "맥락 압축",
    attrs: { type: "button", hidden: "", title: "맥락 압축" },
    dataset: { testid: "ai-context-compact-chip" },
    on: { click: () => { void compactContextNow(); } },
  }) as HTMLButtonElement;
  const composerBox = commandBar.querySelector(".ai-composer");
  if (composerBox) commandBar.insertBefore(compactChip, composerBox);
  syncGlassIdle();

  // 초기 적용: 스튜디오가 켜져 있으면 스튜디오가 이기고, 아니면 기록 패널은 숨긴다.
  if (studio) applyStudio(true);
  else applyHistoryOpen(false);

  const handleAiAssist = (event: Event): void => {
    const detail = event instanceof CustomEvent ? event.detail : null;
    if (!isAiAssistDetail(detail)) return;
    // 클러스터 킥오프는 AI 작업 — 자동 펼침 후 턴 종료 시 다시 접힐 수 있다.
    expandForAiWork();
    const thread = viewed;
    if (thread.turnBusy) {
      toast("진행 중인 응답이 끝난 뒤 다시 시도하세요");
      return;
    }
    const config = loadAiConfig();
    if (!isAiConfigReady(config)) {
      openAiSettings("apiKey");
      toast("AI 설정(엔드포인트/키)을 먼저 완료하세요", "error");
      return;
    }
    const kickoff = detail.kind === "cluster-edit"
      ? {
        prompt: buildClusterEditKickoff({
          tilesetId: detail.tilesetId,
          groupId: detail.groupId,
          group: clusterGroupSnapshot(store.getCurrent(), detail.tilesetId, detail.groupId),
        }),
        displayAs: `클러스터 수정 — ${detail.groupId}`,
      }
      : {
        prompt: buildUnclassifiedAnalysisKickoff({
          tilesetId: detail.tilesetId,
          sampleTiles: detail.sampleTiles,
          total: detail.total,
        }),
        displayAs: `미분류 분석 — ${detail.total}개`,
      };
    if (!kickoff.prompt.trim()) {
      toast("AI 분석을 시작할 수 없습니다.", "error");
      return;
    }
    void plainPiTurn(kickoff.prompt, { thread }).then(({ command, plan, questionPromoted, initialToolNames, intentNote, timing }) =>
      runPiTurn(command, kickoff.displayAs, plan, { thread, questionPromoted, initialToolNames, intentNote, timing, runMapId: editorState.get().currentMapId ?? null }));
  };

  if (typeof window !== "undefined") {
    cleanupAiAssistBridge?.();
    const targetWindow = window;
    targetWindow.addEventListener("oprn:ai-assist", handleAiAssist);
    // 이벤트 편집기를 열면 세션을 미리 만든다(aiPrewarm.ts) — 턴이 돌거나 이미 있으면 아무 것도 안 한다.
    const handlePrewarm = (): void => { if (!viewed.turnBusy && !disposed) ensureSession(); };
    targetWindow.addEventListener(AI_PREWARM_EVENT, handlePrewarm);
    cleanupAiAssistBridge = () => {
      targetWindow.removeEventListener("oprn:ai-assist", handleAiAssist);
      targetWindow.removeEventListener(AI_PREWARM_EVENT, handlePrewarm);
    };
  }

  // Ctrl/Cmd+K — 통합 커맨드 팔레트(명령+맵). 패널 수명주기와 함께 등록/해제한다.
  const onCommandPaletteKeyDown = (event: KeyboardEvent): void => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
      // 모달(자료집·리소스 관리자 등)이 떠 있으면 열지 않는다. 그때는 키를 «먹지» 않는다 — 기본 동작을 막으면
      // 그 모달의 자기 Ctrl+K(이벤트 편집기 등)가 defaultPrevented 를 보고 물러났다. 막는 것은 여는 경우뿐이다.
      if (hasOpenModalLayer()) return;
      event.preventDefault();
      openCommandPalette();
    }
  };
  // 단축키를 모르는 사용자를 위한 클릭 경로 — 탑바의 ⌘K 칩이 이 이벤트를 쏜다.
  // 단축키 등록을 이 패널의 수명주기가 소유하므로 열기 요청도 여기서 처리한다.
  const onCommandPaletteRequest = (): void => {
    openCommandPalette();
  };
  let ownsCommandPaletteHotkey = false;
  if (typeof window !== "undefined" && !(window as { __oprnCommandPaletteHotkey?: boolean }).__oprnCommandPaletteHotkey) {
    (window as { __oprnCommandPaletteHotkey?: boolean }).__oprnCommandPaletteHotkey = true;
    ownsCommandPaletteHotkey = true;
    document.addEventListener?.("keydown", onCommandPaletteKeyDown);
    window.addEventListener(COMMAND_PALETTE_OPEN_EVENT, onCommandPaletteRequest);
  }
  if (typeof window !== "undefined") window.addEventListener(DRAFT_OVERVIEW_OPEN_EVENT, openDraftView);

  // MCP/외부 에이전트 브리지: 같은 채팅 세션으로 send·로그·하네스 공유.
  // 다리는 보이는 스레드를 본다 — 기다림도 부른 순간 보이던 스레드의 턴이 끝나기를 기다린다.
  const waitUntilIdle = (timeoutMs: number): Promise<boolean> => {
    const thread = viewed;
    if (!thread.turnBusy) return Promise.resolve(!disposed);
    return new Promise(resolve => {
      const settle = (idle: boolean) => {
        clearTimeout(deadline);
        thread.idleWaiters.delete(onIdle);
        resolve(idle && !disposed);
      };
      const onIdle = () => settle(true);
      const deadline = setTimeout(() => settle(false), timeoutMs);
      thread.idleWaiters.add(onIdle);
    });
  };
  const collectAudit = (): readonly AiBridgeAuditEntry[] => {
    const merged = threadEntries(viewed);
    return merged.map((entry) => {
      const kind = entry.kind;
      if (kind === "tool") {
        // 브리지 소비자(DB AI 바)가 읽기·쓰기와 성공·실패를 가를 수 있게 모드와 결과를 실어 준다.
        return { kind: "tool", name: entry.name, summary: entry.summary, at: entry.at, mode: getTool(entry.name)?.mode, ok: entry.ok };
      }
      if (kind === "assistant" || kind === "user" || kind === "status") {
        return { kind, text: "text" in entry ? entry.text : undefined, at: entry.at };
      }
      return { kind: String(kind) };
    });
  };
  const lastAssistantFromAudit = (): string | undefined => {
    const audit = collectAudit();
    for (let i = audit.length - 1; i >= 0; i -= 1) {
      if (audit[i]?.kind === "assistant" && audit[i]?.text) return audit[i]?.text;
    }
    return undefined;
  };
  registerAiAssistantBridge({
    send: async (text: string, sendOptions?: AiBridgeSendOptions): Promise<AiBridgeTurnResult> => {
      const trimmed = text.trim();
      const requestedConversation = viewed.id;
      const entryStatus = { ready: true, turnBusy: viewed.turnBusy, configReady: isAiConfigReady(loadAiConfig()),
        lastStatus: status.textContent ?? "대기", bridgeConnected: isAiAssistantBridgeConnected(), panelMounted: true };
      if (!trimmed) {
        return { ok: false, error: "빈 메시지", status: {
          ready: true, turnBusy: viewed.turnBusy, configReady: isAiConfigReady(loadAiConfig()), lastStatus: status.textContent ?? "대기",
          bridgeConnected: isAiAssistantBridgeConnected(), panelMounted: true,
        }, audit: collectAudit(), harness: viewed.controller.session?.getHarnessSnapshot() ?? null };
      }
      if (!isAiConfigReady(loadAiConfig())) {
        openAiSettings("apiKey");
        return {
          ok: false,
          error: "AI 설정(API 키)이 필요합니다. 에디터 설정 모달을 확인하세요.",
          status: {
            ready: true, turnBusy: viewed.turnBusy, configReady: false, lastStatus: status.textContent ?? "대기",
            bridgeConnected: isAiAssistantBridgeConnected(), panelMounted: true,
          },
          audit: collectAudit(),
          harness: null,
        };
      }
      if (sendOptions?.eventCommandScope && (viewed.turnBusy || proposalApi.pendingProposalMessage !== null)) {
        return { ok: false, error: "조수의 진행 중인 작업이나 검토 중인 초안을 먼저 마무리하세요.", status: entryStatus, audit: [], harness: null };
      }
      const idle = await waitUntilIdle(120_000);
      if (!idle || disposed || requestedConversation !== viewed.id) {
        return {
          ok: false,
          error: "이전 턴이 끝나지 않아 전송하지 못했습니다.",
          status: { ...entryStatus, turnBusy: false }, audit: [], harness: null,
        };
      }
      try {
        let result: AiBridgeTurnResult | undefined;
        await sendText(trimmed, undefined, { ...(sendOptions?.deferApply === true || sendOptions?.eventCommandScope ? { deferApply: true } : {}),
          ...(sendOptions?.eventCommandScope ? { eventCommandScope: sendOptions.eventCommandScope } : {}), onSettled: (error) => {
          const audit = collectAudit();
          const eventError = sendOptions?.eventCommandScope ? error : undefined;
          result = {
            ok: eventError === undefined,
            ...(eventError === undefined ? {} : { error: eventError }),
            status: {
              ready: true, turnBusy: viewed.turnBusy, configReady: true, lastStatus: status.textContent ?? "대기",
              bridgeConnected: isAiAssistantBridgeConnected(), panelMounted: true,
            },
            audit,
            harness: viewed.controller.session?.getHarnessSnapshot() ?? null,
            lastAssistantText: lastAssistantFromAudit(),
            runOutcome: viewed.controller.session?.getRunOutcome() ?? null,
            pendingProposal: eventError === undefined ? pendingProposalSnapshot() : null,
          };
        } });
        if (!result) throw new Error("AI turn ownership retired before publication");
        if (sendOptions?.eventCommandScope) {
          const pending = result.pendingProposal;
          // The event editor owns line exclusions and its existing single-step undo.
          // Transfer the reviewed snapshot; never leave a second Apply button in chat.
          deferredProposal = null;
          proposalApi.pendingProposalMessage = null;
          viewed.controller.session?.rebaseProject(store.getCurrent());
          if (pending) {
            const scopeCheck = checkEventCommandScope(pending.before, pending.after, sendOptions.eventCommandScope);
            if (!scopeCheck.ok) return { ...result, ok: false, error: scopeCheck.reason, pendingProposal: null };
          }
          setStatus(pending ? "이벤트 편집기에서 검토 대기" : "대기");
        }
        return result;
      } catch (cause) {
        return {
          ok: false,
          error: cause instanceof Error ? cause.message : String(cause),
          status: { ...entryStatus, turnBusy: false }, audit: [], harness: null,
        };
      }
    },
    getStatus: () => ({
      ready: true,
      turnBusy: viewed.turnBusy,
      configReady: isAiConfigReady(loadAiConfig()),
      lastStatus: status.textContent ?? "대기",
      bridgeConnected: isAiAssistantBridgeConnected(),
      panelMounted: true,
    }),
    getAudit: () => collectAudit(),
    getHarness: () => viewed.controller.session?.getHarnessSnapshot() ?? null,
    applyPendingProposal: () => applyPendingProposal(),
    discardPendingProposal: () => discardPendingProposal(),
    getPendingProposal: () => pendingProposalSnapshot(),
    withdrawRequirement: (action) => {
      if (disposed || viewed.turnBusy) return false;
      const session = viewed.controller.session;
      if (!session) return false;
      const accepted = session.withdrawRequirement(action);
      stickyChecklist.update(session.getAcceptanceSnapshot());
      refreshRunOutcome();
      return accepted;
    },
    abort: () => abortActiveTurn(),
    openThread: (id) => { void openPanelThread(id); },
    openLead: () => { openLeadThread(); },
    startThread: (homeMapId, options) => { startPanelThreadFor(homeMapId, options?.reveal !== false); },
    renameThread: (id, title) => renamePanelThread(id, title),
    deleteThread: (id) => deletePanelThread(id),
    // DB 모달 AI 바 등 외부 진입점이 "채팅 도크 열기"를 요청할 때 — 접힘만 해제한다.
    openPanel: () => {
      restoreCollapsed();
      try {
        input.focus();
      } catch {
        // headless DOM 에서 focus 미지원은 펼침 자체를 막지 않는다.
      }
    },
  });

  // Welcome boot target — prefill and optional auto-send (writes still proposal-gated).
  registerAiBootIntentTarget({
    open: () => restoreCollapsed(),
    getDraft: () => input.value,
    prefill: (text: string, displayText?: string, runOptions?: AiBootIntentRunOptions) => {
      // AI 연결 전에 담아 둔 첫 화면 프롬프트 — 입력창에는 사용자 쪽 요약만, 보낼 때 전체 지시문이 간다.
      input.value = displayText ?? text;
      // 팀 옵션은 보이는 문장이 곧 보낼 문장일 때도 따라가야 한다 — 그래서 핸드오프를 그 경우에도 만든다.
      composerHandoff = runOptions?.team || runOptions?.images?.length
        ? { display: displayText ?? text, full: text, ...(runOptions.team ? { team: true } : {}), ...(runOptions.images?.length ? { images: runOptions.images } : {}) }
        : displayText && displayText !== text ? { display: displayText, full: text } : null;
      syncInputHeight();
      refreshComposerPlaceholder();
      refreshSendEnabled();
      try {
        input.focus();
      } catch {
        // ignore focus failures in headless tests
      }
    },
    send: async (text: string, displayText?: string, runOptions?: AiBootIntentRunOptions) => {
      const projectScope = JSON.stringify(store.getProjectIdentity());
      const current = (): boolean => !disposed && projectScope === JSON.stringify(store.getProjectIdentity());
      const shown = displayText?.trim() || text;
      const preserve = (): void => {
        if (current() && (!input.value.trim() || input.value.trim() === shown)) restoreComposer(shown, text, runOptions?.team, runOptions?.images);
      };
      // Project creation emits before IndexedDB conversation adoption finishes. Its reset
      // must complete before the preset enters the composer or starts a turn.
      await whenAiChatPanelSettled();
      if (!current()) return;
      const isWelcomeHandoff = Boolean(displayText && displayText.trim() !== text.trim()) || runOptions?.team === true || Boolean(runOptions?.images?.length);
      const config = loadAiConfig();
      if (!isAiConfigReady(config, getAiConnectionStatus(config))) { preserve(); return; }
      // 하단 캔버스 명령 바("리드에게 시키기")는 워커 스레드 열람 중이어도 항상 상주 리드로 라우팅하며,
      // 리드가 작업 중이면 드롭하지 않고 leadThread.pendingSends 대기열에 쌓는다.
      if (!isWelcomeHandoff) {
        const targetLead = openLeadThread();
        if (input.value.trim() === shown) { input.value = ""; composerHandoff = null; syncInputHeight(); }
        if (targetLead.turnBusy) {
          targetLead.pendingSends.push({ kind: "pi", text, handoff: null, selection: activeTurnSelection() });
          refreshQueueIndicator();
          return;
        }
        await dispatchPiSend(targetLead, { text, handoff: null, selection: activeTurnSelection() });
        return;
      }
      // Welcome boot handoffs use the same slot as typed turns, including classification.
      if (!(await waitUntilIdle(120_000)) || !current()) { preserve(); return; }
      const thread = viewed;
      if (thread.turnBusy) { preserve(); return; }
      if (input.value.trim() === shown) { input.value = ""; composerHandoff = null; syncInputHeight(); }
      const bootAbort = new AbortController();
      const bootOwner = claimThreadComposer(thread, bootAbort, (value) => setThreadBusy(thread, value));
      refreshSendEnabled();
      // 예전에는 여기서 입력창에 프롬프트 전문을 넣고 비우지 않아, 실행이 끝난 뒤에도 입력창에
      // 「한국어로 진행하고, 도구로 맵·이벤트·DB를 실제로 구성하세요.」 꼬리 줄이 남았다(2026-09-23 실측).
      // 자동 전송은 입력창을 거치지 않는다 — 말풍선이 보낸 문장을 보여 준다.
      try {
        try {
          input.focus();
        } catch {
          /* headless */
        }
        let classified: PlainPiTurn;
        try {
          classified = await plainPiTurn(text, { thread, signal: bootAbort.signal, ...(runOptions?.team ? { team: true } : {}), ...(runOptions?.images?.length ? { hasUserImages: true } : {}) });
        } catch (error) {
          // 해석이 실패해도 요청은 잃지 않는다 — 예전에는 입력창에 남은 전문으로 다시 보낼 수 있었다.
          // 중단됐거나 뒤 부팅이 이미 입력창을 맡았으면 그 턴의 상태와 초안을 덮지 않는다.
          if (current() && !bootAbort.signal.aborted && thread.composerOwner === bootOwner) {
            preserve();
            setStatusFor(thread, "대기");
            const reason = error instanceof Error ? error.message : String(error);
            void recordPiIntentFailure({ instruction: text, error: reason, mapId: editorState.get().currentMapId ?? null, model: loadAiConfig().model });
            appendIntentFailure(reason, shown, thread);
          }
          return;
        }
        const { command, plan, questionPromoted, initialToolNames, intentNote, timing } = classified;
        try {
          if (!current() || bootAbort.signal.aborted || thread.composerOwner !== bootOwner) return;
          await runPiTurn(command, shown, plan, { thread, slotClaimed: true, questionPromoted, initialToolNames, intentNote, timing, runMapId: editorState.get().currentMapId ?? null, ...(shown !== text ? { sentText: text } : {}), ...(runOptions?.images?.length ? { images: runOptions.images } : {}) });
        } catch (error) {
          // runPiTurn 이 먼저 잠금을 풀면 소유 번호는 0 이다. 취소·교체된 부팅만 빼면 실패 안내를 남긴다.
          if (current() && !bootAbort.signal.aborted && (thread.composerOwner === bootOwner || thread.composerOwner === 0)) {
            preserve();
            thread.logHost.appendBubble("system", `첫 요청을 실행하지 못했습니다: ${error instanceof Error ? error.message : String(error)}`);
          }
        }
      } finally {
        releaseThreadComposer(thread, bootOwner, (value) => setThreadBusy(thread, value));
        if (current()) {
          refreshSendEnabled();
          if (!thread.turnBusy && thread.pendingSends.length > 0) drainPendingSends(thread);
        }
      }
    },
  });
  // 부팅 복원 — 이 프로젝트 범위의 최신 대화를 이어받는다. 전역 최신 하나만 집어 스코프를 대조하는
  // 예전 방식은, 다른 프로젝트의 대화가 더 최근이면 내 대화가 있어도 복원을 포기해 새 세션이 강요되는
  // 것처럼 보였다. 조회는 비동기(IndexedDB)라 패널 조립이 끝난 뒤 도착한다 — 그 사이 사용자가 먼저
  // 움직였으면(입력·전송·프로젝트 전환) 복원하지 않는다. 진행 중인 새 대화를 덮어쓰는 것이 더 나쁘다.
  // Transcript adoption is not execution admission; an interrupted request must not be resent at boot.
  const restoreLatestForBoot = async (): Promise<void> => {
    const bootGeneration = threadViewGeneration;
    const [leadRecord, latestRecord] = await Promise.all([
      loadLatestLeadConversationForScope(currentProjectContextKey),
      loadLatestConversationForScope(currentProjectContextKey),
    ]);
    const record = leadRecord ?? latestRecord;
    if (disposed || !record || bootGeneration !== threadViewGeneration) return;
    if (scopeOf(viewed) !== currentProjectContextKey) return; // 프로젝트가 바뀌었다 — adopt 가 처리했다.
    if (viewed.turnBusy || viewed.controller.session !== null || viewed.controller.auditHistory.length > 0 || input.value.trim().length > 0) return;
    if (leadRecord) {
      const hydrated = threads.get(leadRecord.id) ?? threadFromRecord(leadRecord, false);
      hydrated.role = "lead";
      hydrated.homeMapId = null;
      hydrated.homeDecided = true;
      const oldLead = leadThread;
      leadThread = hydrated;
      viewThread(hydrated);
      if (oldLead !== hydrated && isBlankIdleThread(oldLead)) {
        oldLead.scroll.dispose();
        threads.delete(oldLead.id);
      }
      if (!collapsed) void markThreadSeen(scopeOf(hydrated), hydrated.id, Math.max(now(), leadRecord.savedAt));
      setStatusFor(hydrated, "대화 복원됨");
      return;
    }
    restoreConversationRecord(record, "auto");
  };
  void panelPendingWork.track(restoreLatestForBoot());

  activeAiChatPanelCleanup = () => {
    if (disposed) return;
    disposed = true;
    if (dialogueMeasurerTimer !== null) {
      clearTimeout(dialogueMeasurerTimer);
      dialogueMeasurerTimer = null;
    }
    clearWarmupTimers();
    flushWarmupWaiters();
    cancelInputHeightSync();
    cancelAssistantViewPolicy();
    activePanelThreads = null;
    teamBusOwner = null;
    offLeadOrchestrator();
    leadOrchestrator.dispose();
    quotaChip.dispose();
    const allThreads = [...new Set([...threads.values(), viewed])];
    for (const thread of allThreads) {
      thread.scroll.dispose();
      thread.creationFeedRelease?.();
      thread.creationFeedRelease = null;
      thread.canvasProgress?.finish();
      thread.canvasProgress = null;
    }
    lockScrim.dispose();
    cancelConversationRecovery();
    closeAiAuthoringModal();
    clearPromptInspection();
    unregisterSettingsPanel();
    // 모든 스레드를 보관하고(도는 턴의 꼬리 포함) 턴을 접는다.
    for (const thread of allThreads) persistThread(thread);

    const regionController = activeSelectionRegionController;
    const turnControllers = allThreads.map((thread) => thread.abort);
    for (const thread of allThreads) {
      cancelThreadTickets(thread, true);
      thread.abort?.abort();
      thread.controller.session?.retireRun();
      thread.abort = null;
      thread.piRun = null;
      thread.pendingSends.length = 0;
      setThreadBusy(thread, false);
    }
    retireMaintenance();
    if (regionController && !turnControllers.includes(regionController)) regionController.abort();
    activeSelectionRegionController = null;
    activeSelectionRegionKey = null;
    clearWorkPlanSurface(); // 패널 해제 — 할 일 목록 정리.
    stickyChecklist.dispose();
    endTurnProgress();
    clearAutoCollapseTimer();
    resizeChrome.dispose();
    moveChrome.dispose();
    studioShell?.dispose();
    studioShell = null;
    wideAssistant.dispose();
    unmountStatusBar();
    unmountMapPresence();
    dockJobEntry.dispose();
    railJobEntry.dispose();
    workspace.dispose();
    teamSidebar.dispose();
    suggestions.dispose();
    peek.dispose();
    disposeAiJobList();

    unsubscribeContextEditor();
    unsubscribeContextStore();
    unsubscribeCompletion();
    appliedCompletion = null;
    commandBarClearanceObserver?.disconnect();
    composerShell.dispose();
    teamPanel.dispose();

    if (typeof window !== "undefined") {
      window.removeEventListener(AI_CONFIG_CHANGED_EVENT, paintModelLine);
      window.removeEventListener(AI_SELECTION_CONTEXT_EVENT, handleSelectionContextEvent);
      window.removeEventListener(AI_REGION_HANDOFF_EVENT, handleRegionHandoff);
      window.removeEventListener(MAP_EDIT_HISTORY_EVENT, refreshUndoLastButton);
      window.removeEventListener(MAP_EDIT_HISTORY_EVENT, refreshUndoApplied);
      window.removeEventListener(AI_STUDIO_TOGGLE_EVENT, onStudioToggleRequest);
      window.removeEventListener(DRAFT_OVERVIEW_OPEN_EVENT, openDraftView);
      if (window.__oprnAiHarness === harnessAccessor) delete window.__oprnAiHarness;
      if (ownsCommandPaletteHotkey) {
        document.removeEventListener?.("keydown", onCommandPaletteKeyDown);
        window.removeEventListener(COMMAND_PALETTE_OPEN_EVENT, onCommandPaletteRequest);
        delete (window as { __oprnCommandPaletteHotkey?: boolean }).__oprnCommandPaletteHotkey;
      }
    }
    if (typeof document !== "undefined") {
      document.removeEventListener("pointerdown", onMoreMenuPointerDown);
      document.removeEventListener("pointerdown", onSettingsPointerDown);
      document.removeEventListener("keydown", onMoreMenuKeyDown);
      document.removeEventListener("keydown", onSettingsEscape);
      document.body?.classList.remove("ai-command-bar-active", "ai-panel-docked", "ai-studio-open", "ai-dock-collapsed", "has-assistant-open");
    }

    cleanupAiAssistBridge?.();
    cleanupAiAssistBridge = null;
    unregisterAiAssistantBridge();
    registerAiBootIntentTarget(null);
    clearAgentGhostPreview();
    // 패널이 사라지면 계획도 화면에 남을 이유가 없다(청사진은 더 이상 고스트에 얹혀 있지 않다).
    clearAgentBlueprint();
    panel.remove();
  };

  installDelayedTooltips(panel);
  return panel;
}
