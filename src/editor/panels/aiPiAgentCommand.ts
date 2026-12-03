import { observeActivitySave } from "./aiActivitySave";
import { el } from "@/util/dom";
import { ASSISTANT_CHATGPT_MODEL, resolveChatGptRunEffort } from "@/ai/chatgptDefault";
import { formatLocalCliCost } from "@/ai/localCliEngine";
import { activityNote, activityPhase, recordActivityEvent } from "@/ai/activityTrace";
import { retainActivityTrace } from "@/ai/activityTraceArchive";
import { buildFlowEvent, CLIENT_FLOW_EVENT_PREFIX } from "@/ai/v2/turn/flowLog";
import { createPiPublication } from "./aiPiPublication";
import { createAssistantViewNavigation } from "@/editor/assistantViewNavigation";
import { defaultYieldToUi, isUiInBackground } from "@/ai/yieldToUi";
import { prepareProjectInterviewBootAssets } from "../projectInterviewBootPreparation";
import { isLiveApplyMode, normalizePiApplyMode } from "@/ai/piAgent/applyMode";
import { createPendingReviewPrompt } from "./aiPendingReview";
import { completionHeadline, createRefineFindings, plainMadeSummary, refineFindingsText } from "./aiPiCompletionReport";
import { describeAppliedWrites, friendlyApplyFailure, friendlyExecutionError, GENERIC_EXECUTION_ERROR } from "@/ai/piAgent/userFacingCopy";
import { configForUltrabrain } from "@/ai/ultrabrainConfig";
import { modelForRole } from "@/ai/modelRoles";
import { executionRoleFor } from "@/ai/buildRole";
// 채팅 패널의 `/pi` 명령. Pi 에이전트(Bun 쪽 oh-my-pi 루프)를 돌리고, 결과 프로젝트에서 맵 묶음만
// 떼어 기존 커밋 게이트(applyProposedProject)로 적용한다. 진행은 로그 안 팀 보드 카드로 그린다.
//
//   /pi <지시>              현재 맵 범위, 에이전트 하나
//   /pi map_a,map_b <지시>  맵마다 에이전트 하나씩 병렬
//   team <지시>            팀장이 맵을 나눠 시공·검수 에이전트를 띄운다. 후보는 프로젝트 전체, 기본 대상은 현재 맵
//   team map_a,map_b <지시> 팀장이 쓸 후보 맵을 제한
//   /goal <목표>            최소 10개 맵과 연결·상호작용 콘텐츠를 채우는 장기 캠페인 팀 런
//   (`/team …`·`/pi team …` 도 호환된다. 일반 지시는 Pi로 바로 실행한다.)
//
// 이 파일은 패널의 나머지와 최소 접점(말풍선·상태 표시·로그 붙이기)만 공유한다 — 기존 세션 루프는 건드리지 않는다.

import { compareMapVersions, HARMONY_REPAIR_ROUNDS, reviewMapHarmony, unresolvedReviewSignature } from "@/ai/ultrabrainReview";
import { runPiAgentViaCompanion } from "@/ai/piAgent/client";
import { genId as newSessionKeyId } from "@/util/id";
import { deriveRunOutcome } from "@/ai/runOutcome";
import type { RunOutcome, RunOutcomeFacts } from "@/ai/runOutcome";
import { startPiRunLog, type PiRunContext, type PiRunFacts } from "@/ai/piAgent/activityLog";
import type { TurnTimingRecorder } from "@/ai/turnTiming";
import type { AuditEntry } from "@/ai/session/types";
import type { TilesetChangeQuestion } from "@/editor/tools/tilesetChangeTools";
import { tilesetQuestionFromEvent } from "./aiTilesetChangeCard";
import { storeCardFromEvent } from "./aiStoreCard";
import type { StoreCardRequest } from "@/editor/tools/storeTools";
import { mergeMapBundles } from "@/ai/piAgent/mapBundle";
import { USER_IMAGES_DROPPED_STATUS } from "@/ai/piAgent/userImages";
import { changedProjectKeys, restoreCheckpointProject, type PiAgentDoneEvent, type PiAgentEvent, type PiAgentMode, type PiAgentStats, type PiAgentThinkingLevel } from "@/ai/piAgent/protocol";
import type { LeadWorkerRegion, LeadWorkerSummary } from "@/ai/piAgent/leadOrchestrator";
import {
  createTeamBoardState,
  markTeamBoardAborted,
  markTeamBoardApplied,
  markTeamBoardDiscarded,
  markTeamBoardDone,
  markTeamBoardFailed,
  teamBoardFailureReason,
  markTeamBoardReview,
  reduceTeamBoard,
  type TeamBoardState,
} from "@/ai/piAgent/teamBoardState";
import { changeChipsWithAreas, openWideChangeViewer, renderChangePreviewCard, type ChangePreviewInput } from "./aiChangePreview";
import { createPiGhostBridge, scopePiGhostEvent } from "./aiPiGhostBridge";
import { loadAiConfig, reportTransportHealth } from "@/ai/llmClient";
import { isQuotaOrRateLimitError, quotaFailureCopy, quotaStatusLine } from "@/ai/providerQuota";
import { getOhMyPiProvider, parseOhMyPiProvider } from "@/ai/ohMyPiProviders";
import { acquireWhenFree, mapRunScope, independentMapRunRoots, settleMapRuns } from "@/ai/piAgent/mapRunLocks.mjs";
import { findRegionWriteViolation } from "@/ai/piAgent/regionWriteGuard";
import { editorAiMapRuns } from "@/ai/piAgent/editorMapRunLocks";
import { aiProjectRunKey } from "@/editor/aiMapRunOwnership";
import { composePiTask } from "@/ai/piAgent/executionRoute";
import { isAssistantV2Enabled } from "@/ai/v2/shared/switch";
import { buildPiRunRequest, buildUltrabrainPlanRequest, needsUltrabrainPlanTurn, prefersCallerThinking, withUltrabrainPlan } from "@/ai/piAgent/plainTurn";
import { primeSharedEntryDigests } from "@/project/persistence/core/contentDigest";
import { seedBundledTilesetDigestsSliced } from "@/project/bundledTilesetDigests";
import { yieldToTask } from "@/util/yieldToTask";
import { applyProposedProject, captureApplyAuthority } from "@/editor/tools/applyChangesetToStore";
import { mapLossConfirmRequest } from "@/ai/mapDestructionConfirm";
import { requestAssistantDecision } from "./aiDecisionPrompt";
import { createAssistantHumanEdits, type AssistantHumanEdits } from "@/editor/assistantHumanEdits";
import { adoptSpatialToolProof, authorMergedSpatialProposal, exportSpatialToolProof } from "@/editor/tools/spatialToolState";
import { summarizeChanges } from "@/editor/tools/changeset";
import { store } from "@/project/store";
import type { Project } from "@/project/types";
import { reachableMapIdsFromStart } from "@/project/mapInspection";
import { changedAreaLabels } from "@/project/changeAreas";
import { computeChangeSites } from "@/project/changeSites";
import { buildChangeLedger, type ChangeLedger } from "@/project/changeLedger";
import { createTeamBoard } from "./aiTeamBoard";
import { currentTeamActivity, publishTeamActivity, setTeamReviewActions } from "@/ai/piAgent/teamActivity";
import { loadTeamSpec } from "@/ai/piAgent/teamSpecStore";
import { judgePlayableSegment, playableSegmentGateApplies } from "@/project/playableSegment";
import { applyProjectWithHistory, getMapEditHistoryChanges, getMapEditHistoryEntries, undoMapEdit } from "@/editor/mapEditHistory";
import { isGenrePresetBriefRequest } from "@/ai/genrePresetBrief";
import { claimProjectInterviewExecution } from "@/editor/projectInterviewExecutionClaim";
import { discardConstructionLogs, offerConstructionLogs } from "@/editor/agentConstructionReveal";
import { describeMergeConflicts } from "@/project/projectMerge";
import { getPlanGrid } from "@/editor/tools/planGridBuild";
import { inspectGoalCampaign, goalProductionIssues } from "@/ai/piAgent/goalCampaignInspection";
import { GOAL_CAMPAIGN_MARKER, GOAL_MAX_TURNS, GOAL_MIN_MAPS, GOAL_TIMEOUT_MS, goalCampaignTask, goalCommandBody, isGoalCampaignTask } from "@/ai/piAgent/goalCommand";

/**
 * 이번 실행이 만들거나 고친 맵 가운데 시작 맵에서 문으로 닿지 않는 것 — 만든 것이 플레이에 안 나온다.
 * 2026-09-24 연애 4회차: 집 12채·주민 14명 마을(과 실내 14장)이 시작 맵 이동 뒤 고아로 남았는데 보고는 「완료」였다.
 */
function unreachableWorkIssues(base: Project, after: Project): string[] {
  const reachable = reachableMapIdsFromStart(after);
  const orphans = Object.values(after.maps).filter((map) => !reachable.has(map.id) && (map.events?.length ?? 0) > 0
    && base.maps[map.id] !== map);
  if (orphans.length === 0) return [];
  const names = orphans.slice(0, 3).map((map) => `'${map.name}'`).join(", ");
  return [`시작 맵에서 문으로 갈 수 없는 맵 ${orphans.length}개: ${names}${orphans.length > 3 ? " 외" : ""} — 이어 주지 않으면 거기 만든 것이 플레이에 나오지 않아요.`];
}

/**
 * 리드 오케스트레이터(읽기 전용)는 현재 맵이 참조하지 않는 미사용 타일셋(약 50개·70MB)을
 * 읽지 않는다. 참조 중인 타일셋만 추려 보내면 첫 전송 시 50여 개 타일셋 직렬화·해시·GC 를
 * 건너뛰어 전송 지연과 힙 급증을 크게 줄인다(실제 시공 워커는 전체 base 를 받는다).
 */
function projectForLeadOrchestrator(base: Project): Project {
  const dict = base.tilesets as unknown as Record<string, unknown>;
  const keys = Object.keys(dict);
  if (keys.length <= 2) return base;
  const referenced = new Set<string>();
  for (const map of Object.values(base.maps)) {
    if (map?.tilesetId) referenced.add(map.tilesetId);
  }
  const trimmed: Record<string, unknown> = {};
  let skipped = false;
  for (const id of keys) {
    if (!referenced.has(id)) {
      skipped = true;
      continue;
    }
    trimmed[id] = dict[id];
  }
  return skipped ? { ...base, tilesets: trimmed as unknown as Project["tilesets"] } : base;
}

/**
 * 리드 요청에서 생략했던 미참조 타일셋만 원본 `base` 에서 되붙여 읽기 전용 변경 검사가
 * 거짓 변경으로 실패하지 않게 한다. 실제로 전송한 타일셋에 변화가 있었다면 그대로 보존해 검사한다.
 */
function restoreLeadOmittedTilesets(base: Project, sent: Project, doneProject: Project): Project {
  if (sent === base) return doneProject;
  const sentTilesets = sent.tilesets as unknown as Record<string, unknown>;
  const baseTilesets = base.tilesets as unknown as Record<string, unknown>;
  const doneTilesets = doneProject.tilesets as unknown as Record<string, unknown>;
  let restored: Record<string, unknown> | null = null;
  for (const id of Object.keys(baseTilesets)) {
    if (Object.prototype.hasOwnProperty.call(sentTilesets, id)) continue;
    if (Object.prototype.hasOwnProperty.call(doneTilesets, id)) continue;
    restored ??= { ...doneTilesets };
    restored[id] = baseTilesets[id];
  }
  return restored ? { ...doneProject, tilesets: restored as unknown as Project["tilesets"] } : doneProject;
}

export const PI_COMMAND_PREFIX = "/pi";
export const TEAM_COMMAND_PREFIX = "/team";

export interface ParsedPiCommand {
  readonly mode: PiAgentMode;
  readonly mapIds: readonly string[];
  /** 사용자가 드래그해 지정한 단일 맵 영역. 겹치지 않는 드래그 영역끼리는 같은 맵에서도 동시 실행한다. */
  readonly region?: { readonly mapId: string; readonly x: number; readonly y: number; readonly width: number; readonly height: number };
  /** 사용자가 보고 있는 맵. 팀장이 「여기」를 해석하는 기준 — 후보(mapIds)와 별개다. 비우면 실행 시 패널의 현재 맵으로 채운다. */
  readonly currentMapId?: string | null;
  /**
   * 사용자가 `/pi 맵id,맵id …` 로 **직접 맵을 적었다**. 평문 턴이 현재 맵으로 채운 기본값과 구분한다.
   *
   * 왜 필요한가: `mapIds` 만으로는 「이 맵들만 고쳐라」(계약)와 「보통 이 맵일 것이다」(추측)가
   * 구별되지 않았고, 병합이 둘을 똑같이 계약으로 취급해 평문 턴의 DB·시스템 변경을 조용히
   * 버렸다(2026-09-17 실측). 범위를 좁히는 것은 사용자가 좁혔을 때뿐이다.
   */
  readonly scopedByUser?: boolean;
  /** `/goal` opts into the long-running campaign contract (minimum 10 connected maps). */
  readonly goalMode?: boolean;
  readonly task: string;
}

function splitMapList(first: string, project: Project): string[] | null {
  const candidates = first.split(",").map((part) => part.trim()).filter(Boolean);
  if (candidates.length === 0 || !candidates.every((id) => Boolean(project.maps[id]))) return null;
  // 같은 맵을 두 번 적으면 에이전트 둘이 한 맵을 다투게 된다 — 파서에서 하나로 접는다.
  return [...new Set(candidates)];
}

/**
 * 이 실행의 결과를 맵 묶음 병합으로 합치는가. 「범위 지정」은 사용자가 `/pi 맵id …` 로 직접 적었을 때뿐이다.
 * 평문 턴도 현재 맵을 mapIds 에 채우기 때문에 예전 조건(`mapIds.length > 0`)은 **모든 평문 턴**을 맵 묶음으로
 * 잘랐고, 그 밖(데이터베이스·시스템·퀘스트)의 변경을 전부 버렸다 — 사용자가 시킨 그 일을(2026-09-17 실측).
 * 에이전트가 둘 이상이면 결과가 여럿이라 병합이 여전히 유일한 합치는 길이다. 팀은 팀 런타임이 합친다.
 */
export function mergesMapBundles(input: { team: boolean; mapIds: readonly string[]; scopedByUser: boolean; groupCount: number }): boolean {
  return !input.team && input.mapIds.length > 0 && (input.scopedByUser || input.groupCount > 1);
}

/** 일반 지시는 기본 Pi 경로. `team …`·`/team …`·`/pi team …` → 팀 모드, `/goal …` → 장기 캠페인 팀 모드. 맵 토큰은 실제 id일 때만 인정한다. */
export function parsePiCommand(text: string, project: Project, currentMapId: string | null): ParsedPiCommand | null {
  const trimmed = text.trim();
  let mode: PiAgentMode = "single";
  let rest: string | null = null;
  const goalBody = goalCommandBody(trimmed);
  const goalMode = goalBody !== null;
  if (goalBody !== null) {
    mode = "team";
    rest = goalBody;
  }
  const teamPrefix = !goalMode && /^(?:team|\/team)(?=\s|$)/u.exec(trimmed);
  if (teamPrefix) {
    mode = "team";
    rest = trimmed.slice(teamPrefix[0].length).trim();
  } else if (!goalMode && /^\/pi(?=\s|$)/u.test(trimmed)) {
    rest = trimmed.slice(PI_COMMAND_PREFIX.length).trim();
    if (/^team(?=\s|$)/u.test(rest)) {
      mode = "team";
      rest = rest.slice(4).trim();
    }
  }
  if (rest === null) return null;
  const fallback = mode === "team" ? [] : currentMapId ? [currentMapId] : [];
  if (!rest) return { mode, mapIds: fallback, currentMapId, ...(goalMode ? { goalMode: true } : {}), task: "" };
  // `/goal` always owns the whole campaign. A leading token that happens to be a
  // map id is part of the brief, never a scope restriction that would make the
  // ten-map contract impossible.
  if (goalMode) return { mode, mapIds: [], currentMapId, goalMode: true, task: goalCampaignTask(rest) };
  const [first = "", ...others] = rest.split(/\s+/);
  const mapIds = splitMapList(first, project);
  if (mapIds && others.length > 0) return { mode, mapIds, currentMapId, scopedByUser: true, task: others.join(" ") };
  return { mode, mapIds: fallback, currentMapId, task: rest };
}

/**
 * 슬래시 없는 평문 지시 — 컴포저가 고른 실행 모드(팀 비트)를 그대로 싣는다. 팀은 후보를 비워 두되(팀장이 맵을 나눈다)
 * 현재 맵은 기본 대상으로 함께 보낸다 — 사용자는 보통 «지금 보고 있는 맵» 을 고치라고 말한다(실측 2026-09-15).
 */
export function plainPiCommand(text: string, mode: PiAgentMode, currentMapId: string | null): ParsedPiCommand {
  const goalBody = goalCommandBody(text);
  if (goalBody !== null) {
    return { mode: "team", mapIds: [], currentMapId, goalMode: true, task: goalBody ? goalCampaignTask(goalBody) : "" };
  }
  return { mode, mapIds: mode === "team" ? [] : currentMapId ? [currentMapId] : [], currentMapId, task: text.trim() };
}

// 계획 턴 문장·상한·요청 조립은 `@/ai/piAgent/plainTurn` 이 소유한다 — 헤드리스 생성기(scripts/qa-game/gen.mts)와 같은 함수를 쓴다.

/** 이 실행 하나가 해도 되는 것. 패널이 자율성 다이얼에서 풀어 넘긴다(`resolvePiRunPlan`). */
export interface PiRunOptions {
  /** Only the caller's user-intent declaration may enable location guidance. */
  readonly viewNavigation?: boolean;
  /** 기존 의도 판정이 확인한 단순 생성·수정. 단독·단일 맵일 때만 별도 모델 단계를 줄인다. */
  readonly routineEdit?: boolean;
  /** 계획 턴을 건너뛴다(PiRunPlan.skipPlanTurn — 실내 짓기). */
  readonly skipPlanTurn?: boolean;
  /** 쓰기 툴 미제공 — 질문(읽기 전용) 턴. */
  readonly readOnly?: boolean;
  /** 실행하지 않고 계획만. readOnly 와 함께 켜진다(자율성 「확인」). */
  readonly planOnly?: boolean;
  /** 다이얼의 작업 예산 → Pi 턴 상한. */
  readonly maxTurns?: number;
  /** `/goal` 장기 제작 런의 전체 벽시계 상한. */
  readonly timeoutMs?: number;
  /**
   * 그 상한을 정한 다이얼 단계의 이름(「균형」 등). 워커는 숫자만 알기 때문에 상한에 걸려 멈췄을 때
   * 「무엇을 올리면 되는지」를 말할 수 없다 — 이름은 여기서만 붙일 수 있다.
   */
  readonly autonomyLabel?: string;
  /**
   * 자율성 다이얼이 푼 사고 강도. 이것이 실행 루프의 강도를 정한다 — 단, 사용자가 역할 모델(Deep)을
   * 폴백과 다르게 저장했으면 그 저장값이 이긴다. 계획 턴·팀 턴은 다이얼과 무관하게 항상 Ultrabrain
   * 강도로 돈다(`buildPiRunRequest` 의 brainRun).
   */
  readonly thinkingLevel?: PiAgentThinkingLevel;
  /**
   * 이 턴의 단계별 벽시계 기록기(패널이 턴마다 하나 만든다). 없으면 계측만 빠지고 실행은 같다 —
   * 명시 `/pi` 나 헤드리스 호출자는 기록기를 안 싣는다.
   */
  readonly timing?: TurnTimingRecorder;
  /**
   * Legacy/domain-scoped callers may seed domains. Normal chat sends initialToolNames.
   * Both are exposure hints; discovery may expand them.
   */
  readonly toolDomains?: readonly string[];
  /** Intent-selected initial schemas. Runtime discovery can expand this list. */
  readonly initialToolNames?: readonly string[];
  /**
   * 의도 선언이 확정한 것을 본문에 전하는 노트(`buildPiIntentNote`). 계획 턴·실행 턴·팀장이 같은 문자열을
   * 읽는다. 로그·보드에는 싣지 않는다 — 거기는 사용자 문장(`command.task`)이다.
   */
  readonly intentNote?: string | null;
  /** 의도 판정 한 줄 — 활동 로그에만 싣는다(`PiRunPlan.routingAudit`). 모델에는 가지 않는다. */
  readonly routingAudit?: string;
  /** 다듬기 모드 — 계획 턴 없이 1배 검토→고치기만 N바퀴·M분 돈다(src/ai/piAgent/featureReview.ts). */
  readonly polish?: import("@/ai/piAgent/featureReview").FeaturePolishOptions;
  /** 조수 v2(src/ai/v2, 기본 꺼짐) — 계획 턴·조화 검수 없이 v2 실행기로 보낸다. 판단·짓기·비평·고치기는 워커의 v2 루프가 한다. */
  readonly assistantVersion?: "v2";
  /** 사용자가 붙인 참고 그림(data URL). 계획·실행 요청의 첫 사용자 차례에 그림으로 실린다(워커가 엔진별로 판정). */
  readonly userImages?: readonly string[];
  /**
   * 이 사용자 요청 하나의 단계(계획·실행·목표)를 같은 CLI 대화로 이을 열쇠. 패널이 턴마다 새로 만들어
   * 그 턴의 모든 요청에 같이 싣는다 — 워커는 지시문·도구·모델이 같은 실행만 전 대화를 잇는다(sessionResume.ts).
   */
  readonly sessionKey?: string;
  /** 앱 재시작 뒤 이어 하기 열쇠(src/ai/piAgent/runResume.ts). 실행 단계가 워커 하나일 때만 싣는다 — 여럿이면 기록이 서로 덮는다. */
  readonly resume?: import("@/ai/piAgent/runResume").PiRunResumeRequest;
  /** 프로젝트 상주 리드 오케스트레이터 실행(읽기 전용 + 비동기 워커 위임/조회/취소). 잠금 없이 동시 실행한다. */
  readonly leadOrchestrator?: boolean;
  readonly leadWorkers?: readonly LeadWorkerSummary[];
  readonly leadSelection?: LeadWorkerRegion & { readonly mapId: string };
  /** 단일 맵 워커가 시작 맵(트리 루트)일 때도 다른 독립 맵을 함께 잠그지 않도록 분리할 맵 id 목록. */
  readonly independentMapIds?: readonly string[];
}

/** 적용 뒤 영수증(지금 → 적용 후) 재료. 렌더는 패널이 한다 — 되돌리기와 스튜디오 「변경」 탭이 거기 있다. */
export interface PiChangeReceipt {
  readonly before: Project;
  readonly after: Project;
  readonly mapId: string | null;
  readonly title: string;
  readonly detail: string;
  readonly chips: readonly string[];
  /** 항목별 before → after 명세 — 큰 위임의 검토는 칩이 아니라 이걸로 한다. */
  readonly ledger?: ChangeLedger;
  /** 되돌리기 신호에 남길 툴 이름(성향 기억이 «가장 강한 부정» 을 이 이름으로 기록한다). */
  readonly toolNames: readonly string[];
}

export interface PiCommandSurface {
  readonly onEvent?: (event: PiAgentEvent) => void;
  readonly appendBubble: (role: "system" | "assistant", text: string) => unknown;
  /** 로그에 카드 같은 임의 요소를 붙인다(변경 영수증과 같은 자리). */
  readonly appendProcess?: (text: string) => void;
  readonly appendCard: (element: HTMLElement) => void;
  /** User decisions remain visible outside collapsed process details. */
  readonly appendReviewPrompt?: (element: HTMLElement) => void;
  readonly onReviewResolved?: (applied: boolean) => void;
  readonly setStatus: (text: string) => void;
  /** 화면 없이 도는 실행(qa-game gen 등)의 확인 답. 없으면 패널 카드로 사용자에게 묻는다. */
  readonly decide?: (request: { readonly title: string; readonly message: string; readonly lostMapIds: readonly string[] }) => Promise<boolean>;
  readonly getCurrentMapId: () => string | null;
  /**
   * 이 실행이 맵별 대기열(aiMapRunQueue)에서 잡은 맵 키. "*" = 프로젝트 전체. 확인 카드가 이 키로 열린 카드 대장에 올라,
   * 같은 맵으로 새 요청이 오면 보내기가 카드를 먼저 닫는다(aiDecisionPrompt 「열린 카드 대장」). 없으면 앞 턴 카드로 본다.
   */
  readonly runKey?: string;
  /** 이 실행이 잡은 드래그 영역 — 확인 카드가 겹치지 않는 영역 요청을 붙잡지 않게 한다. */
  readonly region?: { readonly x: number; readonly y: number; readonly width: number; readonly height: number };
  /** 이 실행을 낸 대화(스레드) id — 확인 카드가 이 id 로 열린 카드 대장에 올라, 다른 스레드의 보내기를 붙잡지 않는다. */
  readonly threadId?: string;
  /** 사용자가 이 대화에서 승인한 칩셋 계열(질문 카드 「이 타일로 바꿔도 좋아요」). 요청의 approvedTilesetFamilies 로 간다. */
  readonly getApprovedTilesetFamilies?: () => readonly string[];
  /** 조수가 ask_tileset_change 로 칩셋 계열 변경을 물었다. 패널은 턴이 끝난 뒤 질문 카드를 띄운다. */
  readonly onTilesetChangeQuestion?: (question: TilesetChangeQuestion) => void;
  /** 조수가 스토어 도구(ask_missing_tiles·store_publish·store_set_visibility)로 물었다. 패널은 턴이 끝난 뒤 카드를 띄운다. */
  readonly onStoreCard?: (request: StoreCardRequest) => void;
  /** 중단 시 미승인 변경을 폐기한다. 실시간·단계별 모드에서 이미 적용한 작업은 남는다. */
  readonly signal?: AbortSignal;
  /**
   * 적용이 끝난 뒤 영수증 카드(지금 → 적용 후)를 남긴다. 없으면 카드 없이 끝난다 —
   * 조수 세션이 하던 그 카드이고, Pi 경로에도 같은 계약(DESIGN.md 「Receipt card」)이 걸린다.
   */
  readonly showChangeReceipt?: (input: PiChangeReceipt) => void;
  /** 실행 종료 4축(실행·목표·전달·이미지) — 패널의 ai-run-outcome 라인이 그린다. 생략하면 아무도 안 보고 안 그린다. */
  readonly setRunOutcome?: (outcome: RunOutcome) => void;
  /**
   * 실행이 끝나면 그 실행의 감사 행을 넘긴다.
   *
   * Pi 경로는 세션이 없어 패널의 `controller.auditHistory` 를 아무도 채우지 않았다 — 그래서
   * 브리지(`window.__oprnAiBridge.audit()`)가 Pi 턴에서 항상 빈 배열이었고, 이 API 를 읽는
   * QA 스펙들이 툴 호출을 0으로 봤다(2026-09-16 실측). 행을 만드는 자리는 활동 로그 하나다.
   */
  readonly onRunAudit?: (rows: readonly AuditEntry[]) => void;
  /** 이번 실행이 쓴 턴·토큰. 패널이 대화 합계로 쌓아 입력줄에 짧게 보여 준다. */
  readonly onSpend?: (spend: { readonly turns: number; readonly tokens: number; readonly costUsd?: number; readonly billing?: "subscription" | "api" | "unknown" }) => void;
  /** 직접 누른 화면 이동만 follow를 쓴다. 자동 적용의 기본은 visible-only. */
  readonly focus?: "follow" | "visible-only";
  /**
   * 다른 맵에서 같이 도는 백그라운드 실행(aiMapRunQueue). 패널 공용 활동 버스(팀 레일·작업 탭 검토 스트립)에
   * 게시하지 않는다 — 앞에서 도는 실행의 표시를 덮지 않게. 진행은 onActivity 로만 받는다.
   */
  readonly background?: boolean;
  readonly onActivity?: (state: TeamBoardState) => void;
  /** 제공자 사용 한도로 멈춘 뒤 「다른 AI 연결로 바꾸기」 버튼이 여는 설정. 없으면 버튼 없이 문장만 남는다. */
  readonly openAiSettings?: () => void;
}

/** 작업 카드 한 줄 실패 사유. 한도면 어느 연결인지 말한다 — 일반 문장 「잠시 후 다시」는 몇 시간짜리 창과 모순된다. */
function boardFailureReason(providerId: string | undefined, message: string): string {
  if (!isQuotaOrRateLimitError(message)) return friendlyExecutionError(message);
  const id = parseOhMyPiProvider(providerId);
  return quotaStatusLine(getOhMyPiProvider(id)?.label ?? id);
}

/**
 * 한도·속도 제한 실패면 그 사실을 제공자 이름과 함께 말하고 처리했다고 돌려준다(호출자는 일반 실패 문장을 건너뛴다).
 * 조수 실행은 HTTP 200 스트림이라 429 가 오류 문장으로만 온다 — 여기서 전송 상태를 올려야 칩이 「사용 한도 초과」로 바뀐다.
 */
function reportQuotaStop(surface: PiCommandSurface, providerId: string | undefined, message: string, applied: boolean): boolean {
  if (!isQuotaOrRateLimitError(message)) return false;
  const id = parseOhMyPiProvider(providerId);
  const label = getOhMyPiProvider(id)?.label ?? id;
  reportTransportHealth(false, 429, message);
  surface.setStatus(quotaStatusLine(label));
  const bubble = surface.appendBubble("system", quotaFailureCopy(label, applied));
  if (surface.openAiSettings && typeof HTMLElement !== "undefined" && bubble instanceof HTMLElement) {
    const open = surface.openAiSettings;
    bubble.dataset.failureKind = "quota";
    bubble.append(el("div", { class: "ai-retry-row ai-failure-actions", children: [el("button", {
      class: "ai-assistant-action is-primary ai-quota-switch",
      text: "다른 AI 연결로 바꾸기",
      attrs: { type: "button" },
      dataset: { testid: "ai-quota-switch-provider" },
      on: { click: () => open() },
    })] }));
  }
  return true;
}

export async function runPiCommand(
  command: ParsedPiCommand,
  surface: PiCommandSurface,
  options: PiRunOptions = {},
): Promise<boolean> {
  if (command.goalMode) options = { ...options, maxTurns: GOAL_MAX_TURNS, timeoutMs: GOAL_TIMEOUT_MS };
  // v2 스위치(기본 켜짐, 2026-11-24) — 단독 평문 턴만 v2 로 간다. 목표·팀·다듬기·리드 오케스트레이터는 v1 단일 루프.
  if (!options.leadOrchestrator && !command.goalMode && command.mode !== "team" && !options.polish && isAssistantV2Enabled()) options = { ...options, assistantVersion: "v2", skipPlanTurn: true };
  if (options.leadOrchestrator) options = { ...options, readOnly: true, skipPlanTurn: true };
  const projectKey = aiProjectRunKey();
  const lockRegion = command.mode !== "team" && command.region ? command.region : null;
  const attempt = () => {
    editorAiMapRuns.refreshBundles(projectKey, store.getCurrent());
    return editorAiMapRuns.acquire(projectKey, mapRunScope({
      mode: command.mode, mapIds: command.mapIds, project: store.getCurrent(), scopeStrict: command.scopedByUser === true,
      ...(options.leadOrchestrator ? { leadOrchestrator: true } : {}),
      ...(options.independentMapIds?.length ? { independentMapIds: options.independentMapIds } : {}),
      ...(lockRegion ? { region: lockRegion } : {}),
    }), "Pi", options.independentMapIds ?? [], lockRegion);
  };
  // 대기열(맵 하나 키)과 잠금(하위 트리·프로젝트 전체)의 범위가 달라 대기열을 통과해도 여기서 막힐 수 있다 — 버리지 않고 기다린다.
  // 비어 있으면 바로 잡는다 — 이미 끊긴 신호도 실행 본문이 「중단」 결과를 게시하게 둔다. 기다림만 신호로 끊는다.
  const first = attempt();
  const claim = first.ok ? first : await acquireWhenFree(editorAiMapRuns, attempt, surface.signal ?? null, () => {
    surface.setStatus("앞 작업 끝나는 중…");
    surface.appendBubble("system", lockRegion
      ? "겹치는 영역에서 앞선 조수 작업이 진행 중이에요. 끝나면 이어서 시작합니다."
      : "이 맵을 함께 다루는 앞선 조수 작업이 진행 중이에요. 끝나면 이어서 시작합니다.");
  });
  if (!claim) return false;
  if (surface.signal) editorAiMapRuns.bindSignal(surface.signal, claim.release);
  try { return await runOwnedPiCommand(command, surface, options, projectKey); }
  finally { claim.release(); }
}

async function runOwnedPiCommand(
  command: ParsedPiCommand,
  surface: PiCommandSurface,
  options: PiRunOptions,
  projectKey: string,
): Promise<boolean> {
  const humanEdits = createAssistantHumanEdits();
  try { return await runPiCommandProtected(command, surface, options, humanEdits, projectKey); }
  finally { humanEdits.dispose(); }
}

async function runPiCommandProtected(command: ParsedPiCommand, surface: PiCommandSurface, options: PiRunOptions, humanEdits: AssistantHumanEdits, projectKey: string): Promise<boolean> {
  if (!command.task) {
    surface.appendBubble("system", command.goalMode
      ? "사용자 목표를 `/goal 목표 내용` 형식으로 입력하세요. 예: `/goal 항구 지방을 탐험하는 RPG를 처음부터 만들어줘`"
      : "지시를 바로 입력하세요. 팀 작업은 team <지시>로 시작합니다.");
    return false;
  }
  let interviewClaim: Awaited<ReturnType<typeof claimProjectInterviewExecution>> = null;
  let interviewWorkerStarted = false;
  // The welcome preset now arrives as `/goal …`, so its campaign contract wraps the
  // old genre marker. Keep the one-shot generation claim tied to the pending brief,
  // otherwise generationPending would remain set forever after the first run.
  const presetGenerationRequest = isGenrePresetBriefRequest(command.task)
    || command.goalMode && store.getCurrent().gameDesignBrief?.generationPending === true;
  if (presetGenerationRequest) {
    const identity = JSON.stringify(store.getProjectIdentity());
    await prepareProjectInterviewBootAssets();
    surface.signal?.throwIfAborted();
    if (identity !== JSON.stringify(store.getProjectIdentity())) return false;
    // Welcome posters bypass the pending-folder startup, so fence their save here.
    interviewClaim = !options.readOnly && !options.planOnly
      ? await claimProjectInterviewExecution()
      : (await store.flush()).kind === "saved" ? { restore: async () => {} } : null;
    if (!interviewClaim) {
      surface.appendBubble("system", "게임 기획 저장을 확인하지 못해 제작을 시작하지 않았어요.");
      return false;
    }
    if (identity !== JSON.stringify(store.getProjectIdentity())) return false;
  }
  // 부팅 정규화를 첫 화면 뒤로 미뤘으면(새 빌드 첫 실행) 끝난 문서를 기준으로 잡는다 — 정규화 전 기준은 곧 낡은 기준이 된다.
  // 중단은 여기서 던지지 않는다 — 아래 실행 경로가 중단을 「cancelled」 결과로 보고한다(던지면 결과 4축이 비어 남는다).
  await store.whenBootNormalized();
  // 적용 권위 요약(아래 captureApplyAuthority)은 처음 한 번 타일셋·업로드 자산 항목 전부(새 프로젝트 기본 자료만 7천만 자)를 훑는다.
  // 그 항목들은 제자리에서 고치지 않는 공유 항목이라 하나씩 양보하며 미리 요약해 믿어 둔다 — 그러면 아래 동기 요약은 맵·DB 만 센다.
  // 왜(2026-11-30 실측, 91MB 프로젝트): 첫 전송 직후 이 요약 하나가 메인 스레드를 약 1.5s 세웠다(조수에게 지시하면 에디터가 멈춤).
  // 중단돼도 끝까지 미리 한다(양보하며) — 여기서 멈추면 아래 동기 요약이 남은 항목을 한 덩어리로 다시 센다. 중단 결과는 아래 실행 경로가 낸다.
  const readOnly = options.readOnly === true || options.planOnly === true;
  const primedIdentity = store.getProjectIdentity().id;
  if (!readOnly) {
    // 미리 하는 사이 항목이 늘었으면(큰 업로드 등) 새 문서로 한 번 더 — 믿은 항목은 그대로 지나 싸다. 몇 번이면 충분하다.
    for (let round = 0; round < 3; round += 1) {
      const primed = store.getCurrent();
      // 구운 번들 요약을 먼저 심어 미수정 번들 타일셋 49개의 노드 62만 개 NodeMemo(~260MB) 할당과 장시간 GC 를 피한다.
      await seedBundledTilesetDigestsSliced(primed.tilesets as unknown as Readonly<Record<string, unknown>>, yieldToTask);
      await primeSharedEntryDigests(primed, yieldToTask);
      if (store.getCurrent() === primed) break;
    }
  }
  // 미리 하기는 큰 프로젝트에서 수 초 양보한다 — 그 사이 다른 프로젝트를 열었으면 이 실행의 기준을 새 프로젝트로 잡지 않는다.
  // 런타임 정체성 id 로 본다(실행 키는 저장소 준비 전후로 모양이 바뀐다 — 같은 프로젝트를 «바뀜» 으로 보면 안 된다).
  if (store.getProjectIdentity().id !== primedIdentity) {
    surface.appendBubble("system", "준비하는 사이 다른 프로젝트가 열려서 이 지시는 시작하지 않았어요.");
    return false;
  }
  const base = store.getCurrent();
  if (command.scopedByUser && command.mapIds.length > 0) {
    const missingMapId = command.mapIds.find((id) => !base.maps[id]);
    if (missingMapId) {
      const reason = `대상 맵('${missingMapId}')을 찾을 수 없어 작업을 시작할 수 없습니다.`;
      surface.setStatus("작업 실패");
      surface.appendBubble("system", reason);
      return false;
    }
  }
  const initialAuthority = readOnly ? undefined : captureApplyAuthority(base);
  const config = loadAiConfig();
  const applyMode = normalizePiApplyMode(config.piApply);
  const lockRegion = command.mode !== "team" && command.region ? command.region : null;
  const turnStartMapIds = lockRegion ? new Set(Object.keys(base.maps)) : undefined;
  const publication = createPiPublication(base, applyMode, surface, {
    humanEdits,
    lockRegion,
    turnStartMapIds,
    ...(initialAuthority ? { initialAuthority } : { lazyAuthority: true }),
    beforeApply: (before, next) => ghost.present(before, next, surface.signal),
    afterApply: project => ghost.accept(project),
  });
  const brain = configForUltrabrain(config);
  // 실행 모델은 일의 종류로 고른다 — 공간 시공이면 시공 역할(build, 비우면 deep 과 같다), 아니면 실행 역할(deep). src/ai/buildRole.ts.
  const executionRole = executionRoleFor(command.task, options.initialToolNames);
  const deep = modelForRole(config, executionRole);
  // 실행 루프의 사고 강도는 자율성 다이얼이 정한다 — 단, 역할 모델(Deep)을 폴백과 **다르게** 저장한
  // 사용자는 그대로 이긴다. 「저장값이 있나」로 판정하면 안 되는 이유: 설정 모달의 collect() 는 어느 컨트롤을
  // 바꿔 저장해도 역할 3개를 전부 쓴다 — 즉 설정을 한 번이라도 만진 사용자는 누구나 roleModels.deep 을
  // 갖게 되어 다이얼이 통째로 죽었다. 폴백은 modelForRole 이 소유하므로 여기서 다시 지어내지 않고
  // roleModels 를 벗긴 설정으로 한 번 더 부른다.
  // 실측(2026-09-26, 읽기 전용 3턴 도구 사용 실행): thinking high 는 턴당 약 2.9s, low 는 약 2.1s 이고
  // 전제가 1k→30k 토큰으로 커져도 0.5s 밖에 안 밀린다. 즉 다이얼을 「빠르게」로 내린 턴이 강도를 못 받으면
  // 매 왕복마다 0.8s 를 그대로 더 낸다.
  const configuredRole = executionRole === "build" && config.roleModels?.build ? "build" : "deep";
  const preferCallerThinking = !config.modelSelectionOverrides?.[configuredRole]
    && prefersCallerThinking(config.roleModels?.[configuredRole], modelForRole({ ...config, roleModels: undefined }, "deep"));
  /** 수리 실행은 `buildPiRunRequest` 를 안 거쳐 요청을 직접 짜는다 — 실행 턴과 같은 강도를 들도록 같은 판정을 한 번 더 한다. */
  const requestedThinking = preferCallerThinking && options.thinkingLevel ? options.thinkingLevel : deep.thinkingLevel;
  const execThinkingLevel: PiAgentThinkingLevel = deep.model === ASSISTANT_CHATGPT_MODEL
    ? resolveChatGptRunEffort(requestedThinking, { pinnedByUser: Boolean(config.modelSelectionOverrides?.[configuredRole]) })
    : requestedThinking;
  /**
   * 단계 하나를 계측한다. finally 로 닫는 이유: 실행이 중간에 던져도(중단·턴 상한·프로바이더 오류) 그
   * 단계는 닫혀야 한다 — 열린 채 남으면 그 구간이 표에서 통째로 빠져, 정작 알아야 하는 「실패한 턴이 어디서
   * 시간을 먹었나」가 사라진다.
   */
  const stage = async <T>(name: string, run: () => Promise<T>): Promise<T> => {
    options.timing?.start(name);
    try {
      return await run();
    } finally {
      options.timing?.end(name);
    }
  };
  const effective = options.planOnly || (command.mode === "team" && !options.readOnly)
    ? { provider: brain.providerId!, model: brain.model } : deep;
  const provider = effective.provider;
  // 조회 턴에 팀을 켜면 시공 팀원이 아무것도 못 하는 채로 예산만 태운다 — 읽기 전용은 언제나 단독이다.
  const team = command.mode === "team" && !readOnly;
  // 팀을 요청했는데 단독으로 내린 경우는 말한다 — 보드 배지 한 글자만 바뀌어서 「팀이 고장났다」로 읽혔다.
  if (command.mode === "team" && !team && !readOnly) {
    surface.appendBubble("system", "이번 요청은 마을 시공 계약이 걸려 있어 팀 대신 혼자 작업해요.");
  }
  const routineEdit = options.routineEdit === true && !readOnly && !team
    && command.mapIds.length === 1 && Boolean(base.maps[command.mapIds[0]!]);
  const mapRoots = independentMapRunRoots(base, command.mapIds);
  // 다듬기는 앞 턴이 지은 맵 묶음(층으로 이어진 홀·아래층 등)을 조수 하나가 함께 고친다 — 맵마다 나누면 서로의 맵을 고치려다 범위 밖으로 거절된다(2026-10-22 실측).
  const groups = team || options.planOnly || options.polish ? [mapRoots] : mapRoots.length > 0 ? mapRoots.map((id) => [id]) : [[] as string[]];
  // 병합 여부 한 곳 — 체크포인트 발행·최종 병합·요청의 가드 신호(mapBundleMerge)가 같은 값을 쓴다.
  // 가드가 꺼진 채 병합만 하면 범위 밖 맵 변경이 도구에선 성공하고 병합에서 버려진다.
  const mergedFromBundles = mergesMapBundles({ team, mapIds: command.mapIds, scopedByUser: command.scopedByUser === true, groupCount: groups.length });
  // 사용자가 보고 있는 맵 — 팀장의 「여기」. 명령이 못 실었으면(옛 호출자) 패널의 현재 맵으로 채운다.
  const currentMapId = command.currentMapId ?? surface.getCurrentMapId();
  const approvedTilesetFamilies = surface.getApprovedTilesetFamilies?.() ?? [];
  const planGrid = getPlanGrid();
  const historyChanges = getMapEditHistoryChanges(5);
  const editHistory = getMapEditHistoryEntries().slice(0, 20).map(entry => {
    const changes = historyChanges.filter(change => change.steps === entry.steps).map(({ steps: _steps, ...rest }) => rest);
    return { label: entry.label, mapId: entry.mapId, steps: entry.steps, ...(changes.length ? { changes } : {}) };
  });
  const here = {
    ...(currentMapId && base.maps[currentMapId] ? { currentMapId } : {}),
    ...(approvedTilesetFamilies.length ? { approvedTilesetFamilies: [...approvedTilesetFamilies] } : {}),
    // 그림 도안을 읽은 칸 도면 — build_from_plan 은 워커에서 돌아 편집기 쪽 기억(setPlanGrid)을 못 본다.
    ...(planGrid ? { planGrid } : {}),
    // 워커는 편집기의 되돌리기 스택을 못 본다 — 라벨만 실어 보내 list_edit_history 가 답하게 한다.
    ...(editHistory.length ? { editHistory } : {}),
  };
  // 끝낼 수 있는 첫 구간(src/project/playableSegment.ts). 프리셋 첫 생성이고 시작 상태가 합격한 뼈대면, AI 결과도 구간 끝까지
  // 갈 수 있어야 남는다. 못 가면 적용하지 않고, 이미 실시간 반영한 부분은 시작 상태(합격본)로 되돌린다.
  // 이후 요청에는 걸지 않는다 — 사용자가 구간 끝을 옮기거나 다음 길로 넓히는 것은 막을 일이 아니다.
  const segmentGate = !readOnly && presetGenerationRequest && playableSegmentGateApplies(base);
  /** 합격이면 null. 불합격이면 되돌리고 알린 뒤 막힌 곳을 돌려준다. */
  const enforcePlayableSegment = async (candidate: Project): Promise<string[] | null> => {
    if (!segmentGate) return null;
    surface.setStatus("첫 구간을 끝까지 걸어 보고 있어요.");
    await defaultYieldToUi();
    const verdict = judgePlayableSegment(candidate, { budgetMs: 30_000, expected: base });
    if (verdict.ok) return null;
    // 실행 중 사용자가 따로 고친 게 없을 때만 되돌린다 — 사람의 편집을 덮지 않는다.
    const untouched = changedProjectKeys(store.getCurrent(), publication.project).length === 0;
    const reverted = publication.count > 0 && untouched && applyProjectWithHistory(base, "첫 구간 합격본으로 되돌림");
    ghost.dispose();
    surface.appendProcess?.(`첫 구간 자동 플레이 막힘\n${verdict.blockers.join("\n")}`);
    surface.appendBubble("system", reverted
      ? "AI 결과로는 첫 구간을 끝까지 갈 수 없어서, 끝까지 갈 수 있던 상태로 되돌렸어요. 실행 취소로 AI 결과를 다시 볼 수 있어요."
      : publication.count > 0
        ? "AI 결과로는 첫 구간을 끝까지 갈 수 없어요. 그 사이 직접 고친 내용이 있어 되돌리지 않았어요 — 실행 취소로 되돌릴 수 있어요."
        : "AI 결과로는 첫 구간을 끝까지 갈 수 없어 적용하지 않았어요.");
    return [...verdict.blockers];
  };

  // 실행 결과 4축 — 세션 경로(assistantSession.getRunOutcome)와 같은 deriveRunOutcome 을 쓴다.
  // 실행부는 사실만 정하고 판정(목표)은 수용 검사가 소유하므로 Pi 경로에선 unassessed 가 정직한 값이다.
  const streamErrors: string[] = [];
  /**
   * 실행을 실제로 끝낸 오류(던져진 오류·읽기 전용 위반·답 없이 멈춘 턴)만 센다. 스트림 중간의 회수 가능한 오류
   * (토큰 만료 등)는 streamErrors 에 남아 캡션 다이제스트로 보이지만, 실행이 끝까지 갔으면 결과 축은 response-final 이다.
   */
  let fatalErrors = 0;
  /** 조수(팀원)가 실패해 일을 끝내지 못한 턴 — 응답 실패가 아니라 막힘(blocked)이다. */
  let blockedByAgents = false;
  const spilledKeys: string[] = [];
  let toolErrorCount = 0;
  let changedCount = 0;
  let applied = false;
  let harmonyManualReview = false;
  let unpublishedChanges = false;
  /** 사실 팩 하나를 4축으로 투영한다 — 목표 충족은 별도 수용 검사의 소유다. */
  const publishOutcome = (facts: Omit<RunOutcomeFacts, "acceptance" | "visualDelivery">): void => {
    surface.setRunOutcome?.(deriveRunOutcome({ ...facts, acceptance: null }));
  };
  /** 종료 시점의 4축 하나를 게시한다. 종료 경로가 여러 개라서 하나로 모은다. */
  const publishFinalOutcome = (): void => {
    if (!surface.setRunOutcome) return;
    const hasPendingDraft = !applied && unpublishedChanges && changedCount > 0 && (!isLiveApplyMode(applyMode) || harmonyManualReview);
    publishOutcome({
      execution: surface.signal?.aborted ? "cancelled"
        : fatalErrors > 0 || (stoppedByLimit && streamErrors.length > 0) ? "failed"
        : blockedByAgents ? "blocked" : "response-final",
      hasPendingDraft,
      hasApplied: applied || publication.count > 0,
      persistence: "none",
    });
  };
  /** 성공·실패 캡션에 오류를 묻는다 — "실패 1" 배지가 "적용됨" 캡션에 묻히지 않게(실측 2026-09-11). */
  const errorDigest = (): string => {
    if (streamErrors.length === 0 && toolErrorCount === 0) return "";
    const counts = [streamErrors.length > 0 ? `오류 ${streamErrors.length}건` : null, toolErrorCount > 0 ? `툴 실패 ${toolErrorCount}건` : null].filter((part) => part !== null);
    const first = streamErrors[0] ?? "";
    const separator = counts.length > 0 ? " — " : "";
    return ` (⚠ ${counts.join(", ")}${separator}${first})`;
  };
  // 이 실행 하나가 활동 로그 행 하나다. 시작은 pending, 끝은 같은 id 로 upsert —
  // 죽은 실행도 "무슨 지시였고 언제 시작했는지" 가 남는다(세션 턴과 같은 관례).
  const logContext: PiRunContext = {
    applyMode,
    instruction: command.task,
    mode: command.mode,
    mapIds: command.mapIds,
    mapId: command.mapIds[0] ?? surface.getCurrentMapId(),
    mapName: command.mapIds[0] ? base.maps[command.mapIds[0]]?.name ?? null : null,
    provider,
    model: effective.model,
    ...(options.routingAudit ? { routing: options.routingAudit } : {}),
  };
  const runLog = startPiRunLog(logContext);
  // 실행 도중 판정이 바뀐 사실(마을 계약 해제 등). 보드 행에는 없어서 여기 모아 활동 로그 감사에 싣는다.
  const runNotes: string[] = [];
  let lastFinishFlowKey = "";
  // boardState 는 push 마다 새 객체로 갈아 끼워지므로 호출 시점의 것을 싣는다.
  const finishLog = (facts: Omit<PiRunFacts, "board">): void => {
    const outcomeLabel = facts.stoppedReason ?? (facts.error ? "error" : facts.applied ? "applied" : "finished");
    const finishFlowKey = `${outcomeLabel}|${facts.applied}|${facts.changedCount}|${facts.error ?? ""}`;
    if (finishFlowKey !== lastFinishFlowKey && boardState.trace) {
      lastFinishFlowKey = finishFlowKey;
      const nextTrace = recordActivityEvent(boardState.trace, buildFlowEvent({
        stage: "client.finish",
        where: "src/editor/panels/aiPiAgentCommand.ts#finishLog",
        decision: outcomeLabel,
        summary: `클라이언트 종료 · outcome=${outcomeLabel} applied=${facts.applied} published=${publication.count} changed=${facts.changedCount} toolErrors=${toolErrorCount}`,
        prompt: command.task,
        inputs: {
          stoppedReason: facts.stoppedReason ?? null,
          applied: facts.applied,
          publishedCount: publication.count,
          changedCount: facts.changedCount,
          fatalErrors,
          toolErrorCount,
          stoppedByLimit,
          harmonyManualReview,
          unpublishedChanges,
          streamErrors,
          runNotes,
          error: facts.error ?? null,
        },
        ok: !facts.error && fatalErrors === 0,
      }, CLIENT_FLOW_EVENT_PREFIX), "system");
      boardState = { ...boardState, trace: nextTrace };
      retainActivityTrace(nextTrace);
      try {
        if (!background && currentTeamActivity()?.trace?.id === nextTrace.id) publishTeamActivity(boardState);
      } catch {
        // 부분 mock 환경에서는 currentTeamActivity 가 없을 수 있다.
      }
    }
    // 단계 기록은 이 행에 실린다 — 행을 만드는 자리가 하나라(startPiRunLog), 계측 때문에 두 번째 행을
    // 만들면 `npm run ai:log` 가 같은 실행을 두 건으로 세게 된다. 스냅숏은 읽기 전용이라 몇 번 찍어도 같다.
    const timing = options.timing?.snapshot();
    void runLog.finish({ ...facts, ...(facts.error === undefined && streamErrors.length ? { error: streamErrors.join("\n") } : {}), board: boardState, ...(runNotes.length ? { notes: [...runNotes] } : {}), ...(timing ? { timing } : {}) }).then(
      (rows) => surface.onRunAudit?.(rows),
      () => { /* 기록 실패는 이미 삼켜진다 — 감사 전달도 실행을 막지 않는다 */ },
    );
  };

  let boardState: TeamBoardState = createTeamBoardState(command.mode, command.task, store.getProjectIdentity().id);
  const board = createTeamBoard(boardState, { externalReview: Boolean(surface.appendReviewPrompt) });
  const background = surface.background === true;
  if (!background) setTeamReviewActions(null);
  // 리드 오케스트레이터 턴은 읽기·위임 전용이므로 대화창에 팀 보드·활동 카드를 겹쳐 쌓지 않는다.
  if (!options.leadOrchestrator) surface.appendCard(board.root);
  const sync = (): void => {
    if (boardState.trace) {
      const nextTrace = activityPhase(boardState.trace, boardState.phase, Date.now(), teamBoardFailureReason(boardState));
      boardState = { ...boardState, trace: nextTrace };
      retainActivityTrace(nextTrace);
    }
    board.update(boardState);
    surface.onActivity?.(boardState);
    if (!background) publishTeamActivity(boardState);
  };
  const push = (event: PiAgentEvent): void => {
    boardState = reduceTeamBoard(boardState, event);
    sync();
  };
  push(buildFlowEvent({
    stage: "client.entry",
    where: "src/editor/panels/aiPiAgentCommand.ts#runPiAgentCommand",
    decision: team ? "dispatch_team" : groups.length > 1 ? "dispatch_parallel" : "dispatch_single",
    summary: `클라이언트 지시 접수 · mode=${command.mode} apply=${applyMode} provider=${provider} model=${effective.model ?? "(default)"}`,
    prompt: command.task,
    inputs: {
      taskFull: command.task.slice(0, 2000),
      mode: command.mode,
      applyMode,
      provider,
      model: effective.model ?? null,
      executionRole,
      thinkingLevel: execThinkingLevel,
      currentMapId: surface.getCurrentMapId(),
      mapIds: command.mapIds,
      groups,
      region: command.region ?? null,
      readOnly: Boolean(readOnly),
      planOnly: Boolean(options.planOnly),
      goalMode: Boolean(command.goalMode),
      presetGenerationRequest,
      segmentGate,
      routingAudit: options.routingAudit ?? null,
      projectSummary: {
        mapCount: Object.keys(base.maps).length,
        startMapId: base.startMapId,
        hasBlueprint: Boolean(base.gameBlueprint),
      },
    },
  }, CLIENT_FLOW_EVENT_PREFIX));
  const teamSpec = team ? loadTeamSpec() : undefined;
  // /goal is deliberately a larger run than the user's saved team preset. Keep the
  // saved team roles, but raise the coordinator/member budget for this invocation.
  const effectiveTeamSpec = teamSpec && command.goalMode
    ? {
      ...teamSpec,
      workBudget: GOAL_MAX_TURNS,
      orchestratorNotes: `${teamSpec.orchestratorNotes}\n${GOAL_CAMPAIGN_MARKER}: 최소 10개 맵과 관련 콘텐츠를 채울 때까지 조기 종료하지 말 것.`.trim(),
      members: teamSpec.members.map(member => ({ ...member, maxTurns: Math.max(member.maxTurns, GOAL_MAX_TURNS) })),
    }
    : teamSpec;
  const scopeText = team
    ? (command.mapIds.length > 0 ? `후보 맵 ${command.mapIds.join(", ")}` : "프로젝트 전체")
    : groups.map((g) => g.join(",") || "전체").join(" · ");
  surface.setStatus(team ? "팀원들이 작업하고 있어요." : "작업하고 있어요.");

  // 단일·병렬 모드의 평평한 이벤트는 그룹 단위 행으로 감싸 보드에 넣는다. 팀 모드는 런타임이 이미 감싸서 보낸다.
  // 질문(읽기 전용)·계획 턴의 결과는 «바뀐 것» 이 아니라 **말**이다. 보드는 마지막 한 줄만 남기므로
  // 답이 될 문장을 따로 붙잡아 둔다 — 이게 없으면 질문 모드가 220자로 잘린 한 줄이 된다.
  let lastAssistantText = "";
  // 팀의 검수 팀원이 통과시킨 맵. 마지막 판정만 남긴다 — 수정 뒤 재검수가 떨어뜨리면 빠진다.
  const teamApprovedMaps = new Set<string>();
  // 캔버스 시공 표시(밑그림). 워커의 `map_delta` 를 초안으로 복원해 고스트를 그린다 — 이게 없으면
  // 결과 프로젝트가 맨 끝 `done` 에만 실려서 턴 내내 캔버스가 조용하다(2026-09-17 회귀).
  // 단일·병렬·팀이 다리 하나를 공유하며 검토 진입 시 실제 병합 결과로 보정한다.
  let pendingClientUndo = null as number | null;
  const ghost = createPiGhostBridge({ baseProject: base, isolated: surface.background === true });
  const navigateView = createAssistantViewNavigation(() => options.viewNavigation === true, {
    background: surface.background, signal: surface.signal,
  });
  /** 성공한 도구 이름(쓰기 도구만 골라 끊긴 실행의 보고에 쓴다, G43). */
  const succeededTools: string[] = [];
  /** v2 직행 쓰기 턴이 실질 도구 호출·프로젝트 변경 없이 종료됐다(완료로 오인하지 않는다). */
  let directNoActionReason: string | null = null;
  let userImagesDroppedShown = false;
  const showConstructionEvent = (event: PiAgentEvent): void => {
    surface.onEvent?.(event);
    let nested = event;
    while (nested.type === "agent_event") nested = nested.event;
    if (nested.type === "execution_status" && nested.name === "v2.todo.final" && nested.ok === false
      && (nested.data as { directNoAction?: unknown } | undefined)?.directNoAction === true) {
      directNoActionReason = "요청한 작업을 실행하지 않고 종료했습니다(실행된 도구·변경 없음).";
    }
    if (nested.type === "execution_status" && nested.name === USER_IMAGES_DROPPED_STATUS && !userImagesDroppedShown) {
      userImagesDroppedShown = true;
      surface.appendBubble("system", nested.summary);
    }
    if (nested.type === "tool_end" && nested.ok) {
      succeededTools.push(nested.name);
      const result = nested.result as { data?: unknown } | undefined;
      navigateView(nested.name, result?.data);
      // 워커의 revert_last_edit 는 초안을 건드리지 않고 되돌림만 요청한다 — 실행이 끝난 뒤 아래에서 편집기 스택으로 실행한다.
      const undo = nested.name === "revert_last_edit" ? (result?.data as { clientUndo?: unknown } | undefined)?.clientUndo : undefined;
      if (typeof undo === "number" && undo >= 1) pendingClientUndo = Math.trunc(undo);
    }
    // Live modes preview authoritative checkpoints; post-commit deltas must not replay.
    if (isLiveApplyMode(applyMode)
      && (nested.type === "map_delta" || (nested.type === "done" && event.type !== "agent_event"))) {
      ghost.observeActivity(event);
      return;
    }
    ghost.handleEvent(event);
  };
  // 워커의 「턴 상한(N)을 넘어 중단했습니다.」를 다이얼 어휘로 옮긴다. 옮기는 자리가 여기인 이유:
  // 이 문장은 `error` 이벤트 하나에서 갈라져 보드 행·실행 요약·적용 캡션·영수증·활동 로그 다섯
  // 군데로 퍼진다. 갈라지기 전에 한 번 고쳐야 다섯 군데가 같은 말을 한다.
  // 왜 필요한가(2026-09-17 실측): 상한에 걸린 7번 모두 원인도 해법도 화면에 없었다 — 사용자는
  // 자기가 내린 다이얼이 원인인 줄 모른 채 「끝났지만 바뀐 게 없습니다」만 봤다.
  const TURN_CAP_PATTERN = /^턴 상한\((\d+)\)을 넘어 중단했습니다\.$/;
  // 상한·시간에 걸려 **중간에 끊긴** 실행인가. 끊긴 실행의 결과물은 «완성된 것»이 아니라
  // «하다 만 것»이라 자동 적용하지 않는다(아래 harmonyManualReview). 회수 가능한 스트림 오류
  // (토큰 만료 등)와 구별해야 한다 — 그쪽은 끝까지 갔으면 성공이 맞다.
  const STOPPED_PATTERNS = [TURN_CAP_PATTERN, /^시간 상한을 넘어 중단했습니다\.$/, /^Request was aborted$/];
  let stoppedByLimit = false;
  /** 계획 턴이 읽기만 하다 끝난 한도(턴·시간) — 계획 없이 실행으로 넘어간다. */
  const PLAN_CAP_PATTERNS = [TURN_CAP_PATTERN, /^시간 상한을 넘어 중단했습니다\.$/];
  const explainTurnCap = (message: string): string => {
    const text = message.trim();
    if (STOPPED_PATTERNS.some((pattern) => pattern.test(text))) stoppedByLimit = true;
    const hit = TURN_CAP_PATTERN.exec(text);
    if (!hit) return message;
    const label = options.autonomyLabel;
    const dial = label ? `자율성 「${label}」의 작업 한도` : "작업 한도";
    return `${dial}(${hit[1]}턴)에 도달해 중단했습니다 — ${publication.count ? "이미 반영한 변경은 남아 있습니다." : "아직 적용하지 않은 결과는 초안으로 남습니다."} 자율성 다이얼을 올려 다시 보내세요.`;
  };
  // 검색은 실제로 길다(실측 2026-09-21: 31초). 그동안 화면이 "작업 중…"만 보여 주면 멈춘 것처럼 보인다 —
  // 무엇을 기다리는지 말해 주면 사용자가 기다릴 지 알 수 있다. 다만 **걸리는 시간은 약속하지 않는다**:
  // 예전 문구는 "십 초 정도"라고 적어 위 실측과 어긋났다. 그리고 `tool_end` 에서 반드시 이 상태를
  // 떠난다 — 듣지 않으면 검색이 끝난 뒤에도 다음 모델 턴까지 「찾는 중」이 화면에 남는다(UX-005).
  const WEB_SEARCH_STATUS = "웹에서 참고 작품을 찾는 중… (시간이 걸릴 수 있어요)";
  const trackWebSearchStatus = (event: PiAgentEvent, idleStatus: string): void => {
    if (event.type !== "tool_start" && event.type !== "tool_end") return;
    if (event.name !== "web_search") return;
    surface.setStatus(event.type === "tool_start" ? WEB_SEARCH_STATUS : idleStatus);
  };
  const wrap = (mapIds: readonly string[], index: number) => (raw: PiAgentEvent): void => {
    if (raw.type === "start" || raw.type === "team_start") interviewWorkerStarted = true;
    // heartbeat 는 연결 생존 신호다 — 클라이언트 워치독이 이미 소뱄했고, 보드에는 그릴 것이 없다.
    if (raw.type === "heartbeat") {
      if (boardState.trace) boardState = { ...boardState, trace: recordActivityEvent(boardState.trace, raw) };
      return;
    }
    const question = tilesetQuestionFromEvent(raw);
    if (question) surface.onTilesetChangeQuestion?.(question);
    const storeCard = storeCardFromEvent(raw);
    if (storeCard) surface.onStoreCard?.(storeCard);
    // 오류 문구는 갈라지기 **전에** 한 번만 고친다(explainTurnCap 주석 참고).
    const event: PiAgentEvent = raw.type === "error" ? { ...raw, message: explainTurnCap(raw.message) } : raw;
    const agentId = mapIds.join(",") || `agent-${index + 1}`;
    if (!team && event.type === "start") {
      ghost.observeActivity({ type: "agent_spawn", agentId, role: "builder", mapId: mapIds[0] ?? null,
        mapName: mapIds[0] ? base.maps[mapIds[0]]?.name ?? null : null, task: command.task });
    }
    showConstructionEvent(team ? event : scopePiGhostEvent(event, agentId));
    if (event.type === "assistant" || event.type === "team_report") lastAssistantText = event.text;
    // 팀 모드의 오류도 실행 요약에 실린다. 예전에는 여기서 곧장 return 해 streamErrors 가 늘 비었고,
    // 팀 런은 오류를 한 건도 안 낸 것처럼 기록됐다.
    if (event.type === "error" && streamErrors.length < 3) streamErrors.push(event.message);
    if (team) {
      if (event.type === "review" && event.mapId) {
        if (event.ok) teamApprovedMaps.add(event.mapId);
        else teamApprovedMaps.delete(event.mapId);
      }
      push(event);
      return;
    }
    if (event.type === "start") {
      if (options.leadOrchestrator) {
        push({ type: "agent_spawn", agentId, role: "orchestrator", mapId: null, mapName: null, task: command.task, label: "리드" });
      } else {
        push({ type: "agent_spawn", agentId, role: "builder", mapId: mapIds[0] ?? null, mapName: mapIds[0] ? base.maps[mapIds[0]]?.name ?? null : null, task: command.task });
      }
    }
    if (event.type === "error") { push({ type: "agent_event", agentId, event }); push(event); return; }
    if (event.type === "done") { push({ type: "agent_event", agentId, event }); return; }
    push({ type: "agent_event", agentId, event });
    const workingStatus = groups.length > 1 ? `작업 중… (${index + 1}/${groups.length})` : "작업 중…";
    if (event.type === "turn") surface.setStatus(workingStatus);
    trackWebSearchStatus(event, workingStatus);
  };

  let results: PiAgentDoneEvent[];
  const workerBases: Project[] = groups.map(() => base);
  const spendStats: PiAgentStats[] = [];
  const reportSpend = (): void => {
    let turns = 0;
    let tokens = 0;
    let costUsd: number | undefined;
    let billing: PiAgentStats["billing"];
    for (const stats of spendStats) {
      turns += stats.turns;
      tokens += stats.usage?.totalTokens ?? 0;
      if (stats.costUsd !== undefined) costUsd = (costUsd ?? 0) + stats.costUsd;
      billing ??= stats.billing;
    }
    if (turns > 0 || tokens > 0) surface.onSpend?.({ turns, tokens, ...(costUsd !== undefined ? { costUsd } : {}), ...(billing ? { billing } : {}) });
    // 로컬 CLI 엔진은 차례마다 쓴 양을 한 줄로 남긴다(D8) — 구독이면 청구가 아니라 한도 사용이다.
    const line = formatLocalCliCost({ ...(billing ? { billing } : {}), ...(costUsd !== undefined ? { costUsd } : {}), usage: { input: tokens, output: 0, cacheRead: 0, cacheWrite: 0 } });
    if (line && !options.leadOrchestrator) surface.appendProcess?.(`이번 차례 · ${line}`);
  };
  const regionPart = lockRegion ? { region: lockRegion } : {};
  const userImagesPart = options.userImages?.length ? { userImages: options.userImages } : {};
  // 이 턴의 모든 워커 실행(계획·실행·목표·수리)이 같은 값을 싣는다 — 워커가 지시문·도구가 같은 실행끼리만 대화를 잇는다.
  const sessionKey = options.sessionKey ?? `turn-${newSessionKeyId()}`;
  const sessionPart = { sessionKey };
  const modelTask = composePiTask(command.goalMode && !isGoalCampaignTask(command.task) ? goalCampaignTask(command.task) : command.task, options.intentNote);
  let executionTask = modelTask;
  try {
    // 모델이 읽는 지시문 = 사용자 문장 + 의도 노트. 계획 턴도 같은 것을 읽어야 계획에 author_village 같은
    // 이름이 남고, 실행 턴이 그 이름을 따라간다(노트 없이는 산문 계획 → paint_road 손작업으로 흘렀다).
    if (!options.leadOrchestrator && !options.polish && !(options.skipPlanTurn && !readOnly && !team) && needsUltrabrainPlanTurn({ readOnly, team, routineEdit, applyMode })) {
      surface.setStatus("어떻게 바꿀지 정리하고 있어요.");
      let plan = "";
      let planError = "";
      let planHitCap = false;
      const planErrorMark = streamErrors.length;
      push({ type: "agent_spawn", agentId: "ultrabrain-plan", role: "orchestrator", mapId: null, mapName: null, task: command.task, label: "계획" });
      const planned = await stage("plan", () => runPiAgentViaCompanion({ ...buildUltrabrainPlanRequest({
        brain, modelTask, mapIds: command.mapIds, ...regionPart, ...here, project: base, projectKey,
        scopedByUser: command.scopedByUser === true,
        ...(options.maxTurns === undefined ? {} : { maxTurns: options.maxTurns }),
        ...(options.initialToolNames ? { initialToolNames: options.initialToolNames } : {}),
        sessionKey,
      }), ...(options.independentMapIds?.length ? { independentMapIds: options.independentMapIds } : {}), ...userImagesPart, ...sessionPart, ...(options.timeoutMs ? { timeoutMs: options.timeoutMs } : {}) }, { signal: surface.signal, onEvent: raw => {
        if (raw.type === "heartbeat") {
          if (boardState.trace) boardState = { ...boardState, trace: recordActivityEvent(boardState.trace, raw, "ultrabrain-plan") };
          return;
        }
        const question = tilesetQuestionFromEvent(raw);
        if (question) surface.onTilesetChangeQuestion?.(question);
        const storeCard = storeCardFromEvent(raw);
        if (storeCard) surface.onStoreCard?.(storeCard);
        if (raw.type === "error" && PLAN_CAP_PATTERNS.some(pattern => pattern.test(raw.message.trim()))) planHitCap = true;
        const event: PiAgentEvent = raw.type === "error" ? { ...raw, message: explainTurnCap(raw.message) } : raw;
        showConstructionEvent(scopePiGhostEvent(event, "ultrabrain-plan"));
        push({ type: "agent_event", agentId: "ultrabrain-plan", event });
        // 계획 턴이 참고 작품을 검색하는 자리다 — 사용자는 아직 화면에 "어떻게 바꿀지 정리하고 있어요"만 보고 있다.
        trackWebSearchStatus(event, "어떻게 바꿀지 정리하고 있어요.");
        if (event.type === "assistant") plan = event.text;
        if (event.type === "error") planError = event.message;
      } }));
      surface.signal?.throwIfAborted();
      // 계획 턴이 읽기만 하다 턴 상한에 걸렸다(계획 글 없음) — 계획은 조언일 뿐이고 실행 턴이 어차피 다시 읽는다. 요청 전체를 죽이지 않고
      // 계획 없이 실행한다. 실측(2026-11-05 gpt-only-game 9차 고양이, ChatGPT Terra): 계획 턴 31턴·읽기 30번 뒤 「작업을 끝내지 못했어요」 — 빈 게임.
      const planCapped = !plan.trim() && !planned.changedKeys.length && (planHitCap || PLAN_CAP_PATTERNS.some(pattern => pattern.test(String(planned.stoppedEarly ?? "").trim())));
      if (planCapped) {
        // 계획 턴의 턴 상한 오류는 실행 결과가 아니다 — 실패·한도 판정에서 뺀다(실행 턴이 제 상한에 걸리면 다시 선다).
        stoppedByLimit = false;
        streamErrors.length = planErrorMark;
        push({ type: "agent_done", agentId: "ultrabrain-plan", ok: false, summary: "계획 턴이 턴 상한에 닿아 계획 없이 실행합니다.",
          stats: planned.stats, changedKeys: [], spills: [], conflicts: [] });
        spendStats.push(planned.stats);
      } else {
        if (planError || !plan.trim() || planned.changedKeys.length) throw new Error(planError || "Ultrabrain 계획을 완료하지 못했습니다.");
        spendStats.push(planned.stats);
        push({ type: "agent_done", agentId: "ultrabrain-plan", ok: true, summary: plan,
          stats: planned.stats, changedKeys: [], spills: [], conflicts: [] });
        (surface.appendProcess ?? ((text: string) => surface.appendBubble("assistant", text)))(`계획\n${plan}`);
        executionTask = withUltrabrainPlan(modelTask, plan);
      }
    }
    const execProject = options.leadOrchestrator ? projectForLeadOrchestrator(base) : base;
    results = await stage("exec", () => settleMapRuns(groups.map((mapIds, index) => runPiAgentViaCompanion(
      { ...buildPiRunRequest({
        team, planOnly: options.planOnly, readOnly, applyMode,
        brain, deep, writer: modelForRole(config, "writer"),
        modelTask, executionTask, mapIds, ...regionPart, ...here, project: execProject, projectKey,
        scopedByUser: command.scopedByUser === true, mapBundleMerge: mergedFromBundles,
        ...(options.maxTurns === undefined ? {} : { maxTurns: options.maxTurns }),
        ...(options.toolDomains ? { toolDomains: options.toolDomains } : {}),
        ...(options.initialToolNames ? { initialToolNames: options.initialToolNames } : {}),
        ...(effectiveTeamSpec ? { teamSpec: effectiveTeamSpec } : {}),
        preferCallerThinking,
        ...(options.thinkingLevel ? { callerThinkingLevel: options.thinkingLevel } : {}),
        ...(options.polish ? { polish: options.polish } : {}),
        sessionKey,
      }), ...userImagesPart, ...sessionPart, ...(options.leadOrchestrator ? { leadOrchestrator: true, ...(options.leadWorkers ? { leadWorkers: options.leadWorkers } : {}), ...(options.leadSelection ? { leadSelection: options.leadSelection } : {}) } : {}), ...(options.independentMapIds?.length ? { independentMapIds: options.independentMapIds } : {}), ...(!readOnly && options.resume && groups.length === 1 ? { resume: options.resume } : {}), ...(config.dialoguePolishAfterBuild === false ? { dialoguePolish: false } : {}), ...(options.assistantVersion ? { assistantVersion: options.assistantVersion } : {}), ...(options.timeoutMs ? { timeoutMs: options.timeoutMs } : {}) },
      { signal: surface.signal, returnIncompleteResult: command.goalMode === true, onEvent: wrap(mapIds, index),
        onCheckpoint: readOnly || applyMode === "review" ? undefined : async checkpoint => stage("checkpoint", async () => {
          // 이 체크포인트를 낳은 도구의 실제 시공 단계 — 적용 직후 맵 위에서 그 순서대로 다시 튼다(agentConstructionReveal).
          if (isUiInBackground()) discardConstructionLogs();
          else offerConstructionLogs(checkpoint.constructionLogs);
          // Parallel explicit map requests publish only their owned bundle on the latest accepted base.
          if (mergedFromBundles) {
            const workerBase = workerBases[index]!;
            const workerDraft = restoreCheckpointProject(workerBase, checkpoint.project, checkpoint.unchangedKeys, checkpoint.unchangedTilesetIds);
            const next = mergeMapBundles(
              publication.project,
              [{ mapIds, project: workerDraft, base: workerBase, ...(options.independentMapIds?.length ? { independentMapIds: options.independentMapIds } : {}) }],
              { allowRegionGlobals: Boolean(lockRegion) },
            ).project;
            authorMergedSpatialProposal(next, publication.project);
            const published = await publication.publish({
              ...checkpoint,
              project: next,
              unchangedKeys: undefined,
              unchangedTilesetIds: undefined,
              spatialProof: exportSpatialToolProof(next),
            });
            workerBases[index] = published;
            return published;
          } else {
            const published = await publication.publish(checkpoint);
            workerBases[index] = published;
            return published;
          }
        }),
      },
    ))));
    if (options.leadOrchestrator && execProject !== base) {
      results = results.map((done) => ({
        ...done,
        project: restoreLeadOmittedTilesets(base, execProject, done.project),
      }));
    }
    spendStats.push(...results.map((done) => done.stats));
    reportSpend();
  } catch (error) {
    if (!interviewWorkerStarted) await interviewClaim?.restore().catch(() => undefined);
    reportSpend();
    if (surface.signal?.aborted) {
      // fetch 는 abort 에서 AbortError 를 던진다 — 실패가 아니라 중단이므로 중단 경로로 돌린다(실측 2026-09-11).
      // 사용자가 멈춘 실행도 반쯤 반영한 결과가 첫 구간을 끊었으면 합격본으로 되돌린다.
      const segmentReverted = publication.count > 0 && (await enforcePlayableSegment(publication.project).catch(() => null)) !== null;
      ghost.dispose();
      publishFinalOutcome();
      boardState = markTeamBoardAborted(boardState); sync();
      finishLog({ applied: publication.count > 0, changedCount: publication.count, stoppedReason: "중단" });
      surface.setStatus("대기");
      if (!segmentReverted) surface.appendBubble("system", publication.count ? "작업을 중단했어요. 이미 반영한 변경은 남아 있으며 되돌릴 수 있어요." : "작업을 중단했어요. 변경한 내용은 적용하지 않았어요.");
      return false;
    }
    const message = error instanceof Error ? error.message : String(error);
    streamErrors.push(message);
    fatalErrors += 1;
    // 도중에 끊긴 실행(토큰 만료·연결 끊김)이 실시간으로 반쯤 반영한 결과도 같은 판정을 받는다.
    const segmentReverted = publication.count > 0 && (await enforcePlayableSegment(publication.project).catch(() => null)) !== null;
    ghost.dispose();
    publishFinalOutcome();
    boardState = markTeamBoardFailed(boardState, isQuotaOrRateLimitError(message) ? boardFailureReason(provider, message) : message); sync();
    finishLog({ applied: publication.count > 0, changedCount: publication.count, error: message });
    surface.setStatus("작업을 마치지 못했어요.");
    surface.appendProcess?.(message);
    if (reportQuotaStop(surface, provider, message, publication.count > 0 && !segmentReverted)) return false;
    surface.appendBubble("system", `${friendlyExecutionError(message)} ${segmentReverted ? "" : publication.count ? `이미 반영한 변경은 남아 있으며 되돌릴 수 있어요. ${describeAppliedWrites(succeededTools)}` : "변경한 내용은 적용하지 않았어요."}`.trim());
    return false;
  }
  if (surface.signal?.aborted) {
    ghost.dispose();
    publishFinalOutcome();
    boardState = markTeamBoardAborted(boardState); sync();
    finishLog({ applied: publication.count > 0, changedCount: publication.count, stoppedReason: "중단" });
    surface.setStatus("대기");
    surface.appendBubble("system", publication.count ? "작업을 중단했어요. 이미 반영한 변경은 남아 있으며 되돌릴 수 있어요." : "작업을 중단했어요. 변경한 내용은 적용하지 않았어요.");
    return false;
  }
  if (readOnly && results.some(result => changedProjectKeys(base, result.project).length > 0)) {
    ghost.dispose();
    streamErrors.push("읽기 전용 실행이 변경을 반환했습니다. 적용하지 않았습니다.");
    fatalErrors += 1;
    publishFinalOutcome();
    boardState = markTeamBoardFailed(boardState, streamErrors.at(-1)!); sync();
    finishLog({ applied: false, changedCount: 0, error: streamErrors.at(-1)! });
    surface.appendBubble("system", streamErrors.at(-1)!);
    surface.setStatus("적용 거부");
    return false;
  }
  // 팀 모드는 런타임이 이미 맵 묶음으로 병합해 돌려준다. 단일 범위 지정은 여기서 병합한다.
  //
  const mergeTarget = publication.count > 0 ? publication.project : base;
  let merged = mergedFromBundles
    ? mergeMapBundles(
        mergeTarget,
        results.map((done, index) => ({
          mapIds: groups[index]!,
          project: done.project,
          base: workerBases[index]!,
          ...(options.independentMapIds?.length ? { independentMapIds: options.independentMapIds } : {}),
        })),
        { allowRegionGlobals: Boolean(lockRegion) },
      )
    : { project: results[0]!.project, spills: [], conflicts: [] as string[] };
  // 수용 게이트는 «도구가 만든 제안»이라는 증거를 요구하는데, 그 프루프는 객체 정체성에 살아
  // 동반 서비스(워커)에서 건너오지 못한다. 묶음을 여기서 병합했으면 살아있는 문서 위에 얹었다는
  // 증거를 다시 찍고, 워커 결과를 그대로 적용하는 경우(팀·전체 범위)는 워커가 실어 보낸
  // 다이제스트를 되붙인다 — 없으면 게이트가 정당하게 거절한다.
  if (mergedFromBundles) authorMergedSpatialProposal(merged.project, mergeTarget);
  else adoptSpatialToolProof(merged.project, results[0]!.spatialProof, mergeTarget);
  if (merged.conflicts.length > 0) {
    surface.appendBubble("system", "여러 팀원이 같은 맵이나 설정을 바꿔 마지막 변경을 선택했어요. 적용할 내용을 확인해 주세요.");
    surface.appendProcess?.(`에이전트 둘 이상이 같은 맵·설정을 바꿨습니다(뒤의 결과 채택): ${merged.conflicts.map((id) => `\`${id}\``).join(", ")}`);
  }
  spilledKeys.push(...merged.spills.flatMap((spill) => spill.keys));
  if (spilledKeys.length) surface.appendBubble("system", "선택한 작업 범위를 벗어난 변경은 제외했어요.");
  for (const spill of merged.spills) {
    surface.appendProcess?.(`범위 밖 변경을 버렸습니다 \`${spill.mapIds.join(",")}\`: ${spill.keys.map((key) => `\`${key}\``).join(", ")}`);
  }
  let toolCalls = results.reduce((sum, done) => sum + done.stats.toolCalls, 0);
  toolErrorCount += results.reduce((sum, done) => sum + done.stats.toolErrors, 0);
  // A /goal run has a hard production floor. If the first coordinator stops after
  // the familiar two-map demo, immediately re-enter it with the current draft and
  // ask for the missing maps instead of reporting a misleading success.
  if (command.goalMode && team && !readOnly) {
    const goalProgress = inspectGoalCampaign;
    let latest = results[0]!;
    for (let pass = 0; pass < 2; pass += 1) {
      const progress = goalProgress(merged.project);
      const productionIssues = goalProductionIssues(latest);
      if (!progress.issues.length && !productionIssues.length && !latest.stoppedEarly) break;
      const remaining = Math.max(0, GOAL_MIN_MAPS - progress.mapCount);
      const contentRemaining = progress.emptyMapIds.length;
      const unreachableRemaining = Math.max(0, progress.mapCount - progress.reachableMapCount);
      surface.setStatus(`장기 목표를 이어서 만드는 중… (맵 ${progress.mapCount}/${GOAL_MIN_MAPS}, 콘텐츠 ${progress.contentMapCount}/${GOAL_MIN_MAPS})`);
      surface.appendProcess?.(`현재 맵 ${progress.mapCount}개·콘텐츠 맵 ${progress.contentMapCount}개·이동 가능 맵 ${progress.reachableMapCount}개입니다. 부족한 맵 ${remaining}개, 콘텐츠 ${contentRemaining}개, 연결 ${unreachableRemaining}개를 이어서 요청합니다.`);
      let completion: PiAgentDoneEvent;
      try {
      surface.signal?.throwIfAborted();
      completion = await stage("goal", () => runPiAgentViaCompanion({ ...buildPiRunRequest({
        team: true, planOnly: false, readOnly: false, applyMode,
        brain, deep, writer: modelForRole(config, "writer"),
        modelTask,
        executionTask: `${executionTask}\n\n[재개] 현재 프로젝트에는 맵 ${progress.mapCount}개, 실제 콘텐츠 맵 ${progress.contentMapCount}개, 시작 맵에서 이동 가능한 맵 ${progress.reachableMapCount}개가 있다. 최소 ${GOAL_MIN_MAPS}개 맵과 ${GOAL_MIN_MAPS}개 콘텐츠 맵을 만들고 모든 맵을 실제 이동 이벤트로 연결할 때까지 부족한 맵·연결·장소·상호작용 콘텐츠를 계속 채워라. 현재 미완료 진단: ${[...progress.issues, ...productionIssues, latest.stoppedEarly ?? ""].filter(Boolean).join(" / ")}. 부족한 작업을 끝낸 뒤 검수하고 finish 하라.`,
        mapIds: [], ...here, project: merged.project, projectKey,
        scopedByUser: false, mapBundleMerge: false,
        ...(options.maxTurns === undefined ? {} : { maxTurns: options.maxTurns }),
        ...(options.initialToolNames ? { initialToolNames: options.initialToolNames } : {}),
        ...(effectiveTeamSpec ? { teamSpec: effectiveTeamSpec } : {}),
        preferCallerThinking,
        ...(options.thinkingLevel ? { callerThinkingLevel: options.thinkingLevel } : {}),
        sessionKey,
      }), ...(options.timeoutMs ? { timeoutMs: options.timeoutMs } : {}) }, {
        signal: surface.signal,
        returnIncompleteResult: true,
        onEvent: wrap([], groups.length + pass),
        onCheckpoint: readOnly || applyMode === "review" ? undefined : checkpoint => stage("checkpoint", () => publication.publish(checkpoint)),
      }));
      } catch (error) {
        const message = error instanceof Error ? error.message : String(error);
        ghost.dispose();
        publishFinalOutcome();
        boardState = surface.signal?.aborted ? markTeamBoardAborted(boardState) : markTeamBoardFailed(boardState, message);
        sync();
        finishLog({ applied: publication.count > 0, changedCount: publication.count, error: message });
        surface.setStatus(surface.signal?.aborted ? "대기" : "장기 목표를 마치지 못했어요.");
        surface.appendBubble("system", `장기 목표 이어가기가 멈췄어요. ${message} 이미 반영한 변경은 남아 있습니다.`);
        return false;
      }
      spendStats.push(completion.stats);
      reportSpend();
      toolCalls += completion.stats.toolCalls;
      toolErrorCount += completion.stats.toolErrors;
      const beforeCompletion = merged.project;
      merged = { ...merged, project: completion.project };
      adoptSpatialToolProof(merged.project, completion.spatialProof, publication.count ? publication.project : base);
      latest = completion;
      results = [completion];
      if (!changedProjectKeys(beforeCompletion, completion.project).length && completion.stoppedEarly) break;
    }
    const finalGoalProgress = goalProgress(merged.project);
    const finalGoalIssues = [...finalGoalProgress.issues, ...goalProductionIssues(latest), ...(latest.stoppedEarly ? [latest.stoppedEarly] : [])];
    if (finalGoalIssues.length) {
      stoppedByLimit = true;
      streamErrors.push(`장기 목표 미완료: ${finalGoalIssues.join(" / ")}`);
    }
  }
  let changed = summarizeChanges(base, merged.project);
  // assistantTodo 는 조수 실행기 내부 장부다 — 이것만 바뀐 무-편집 턴을 실제 프로젝트 변경 적용으로 오인하지 않는다.
  let changedKeys = changedProjectKeys(base, merged.project).filter((key) => key !== "assistantTodo");
  changedCount = changedKeys.length;
  unpublishedChanges = changedProjectKeys(publication.project, merged.project).filter((key) => key !== "assistantTodo").length > 0;
  // 에이전트가 한 일이 **전부** 범위 밖이라 버려진 턴. 이건 「바뀐 것이 없다」가 아니라 실패다.
  //
  // 2026-09-17 실측: 「회복약 아이템 하나 만들어줘」에 대해 ① 계획이 "DB 변경은 병합 때 빠질 수
  // 있다"고 예고하고 ② 병합이 `database` 를 버리고 ③ 에이전트가 "등록을 완료했습니다"라고 답하고
  // ④ 시스템이 "프로젝트는 바뀌지 않았습니다"로 끝냈다. 네 문장이 한 화면에서 서로를 부정했고,
  // 화면의 모든 어휘(초록 「완료」 칩·「대기」 상태·성공으로 적힌 활동 로그)가 성공을 가리켰다.
  // 여기서 성공 어휘를 끊는다 — 무엇이 왜 버려졌는지 말하고, 실행 기록에도 실패로 남긴다.
  const droppedEverything = changedCount === 0 && spilledKeys.length > 0 && !options.planOnly;
  // 되돌려 달라는 턴: 다른 변경이 없을 때만 편집기 히스토리를 실제로 되돌린다(변경이 섞였으면 그 변경이 최신 스냅샷이라 순서가 뒤엉킨다).
  // 드래그 영역 실행(lockRegion)은 다른 병렬 영역의 히스토리를 되돌릴 수 있으므로 전역 undoMapEdit 를 실행하지 않는다.
  let undoneSteps = 0;
  if (changedCount === 0 && pendingClientUndo && !options.planOnly && !lockRegion) {
    while (undoneSteps < pendingClientUndo && undoMapEdit()) undoneSteps += 1;
  } else if (changedCount === 0 && pendingClientUndo && !options.planOnly && lockRegion) {
    surface.appendProcess?.("드래그 영역 실행에서는 전역 되돌리기를 실행할 수 없어요. 선택 영역을 해제한 뒤 요청해 주세요.");
  }
  if (changedCount === 0) {
    const answer = lastAssistantText.trim();
    const spillList = spilledKeys.map((key) => `\`${key}\``).join(", ");
    const spillReason = `요청한 변경이 이번 실행의 범위(${scopeText}) 밖이라 적용되지 않았습니다 — 버린 것: ${spillList}.`
      + " 에이전트의 답과 달리 프로젝트는 그대로입니다.";
    const noActionFailed = Boolean(directNoActionReason) && !readOnly && !options.planOnly && !undoneSteps && !droppedEverything;
    // 「적용됨」은 커밋된 실행에만 쓴다 — 계획 턴과 답(질문) 턴은 바뀌지 않는 것이 정상이고,
    // "바뀐 것이 없다" 로 끝내면 성공한 질문이 실패로 읽힌다(2026-09-12 실측).
    ghost.dispose();
    boardState = droppedEverything || streamErrors.length > 0 || noActionFailed
      ? markTeamBoardFailed(
        boardState,
        droppedEverything
          ? spillReason
          : streamErrors.length > 0
            ? boardFailureReason(provider, streamErrors[0]!)
            : directNoActionReason!,
      )
      : markTeamBoardDone(
        boardState,
        undoneSteps ? "직전 변경을 되돌렸습니다." : options.planOnly ? "계획만 세웠습니다." : answer ? "답변했습니다 — 프로젝트는 그대로입니다." : "바뀐 것이 없습니다.",
      );
    const failed = boardState.phase === "실패";
    const failureReason = failed ? teamBoardFailureReason(boardState) || "작업을 끝내지 못했어요." : undefined;
    const caption = failed
      ? droppedEverything
        ? spillReason
        : noActionFailed
          ? "요청한 작업을 실행하지 못했어요. 프로젝트는 바꾸지 않았어요."
          : "작업을 끝내지 못했어요. 프로젝트는 바꾸지 않았어요."
      : undoneSteps ? "직전 변경을 되돌렸어요."
      : options.planOnly
        ? "계획만 세웠습니다. 실행하려면 같은 지시를 다시 보내세요."
        : answer ? "프로젝트는 바뀌지 않았습니다." : "확인을 마쳤어요. 프로젝트는 바꾸지 않았어요.";
    if (failed) {
      boardState = { ...boardState, applied: caption };
      // 답 없이 멈춘 턴(스트림 오류)·범위 밖으로 다 버린 턴은 실패다. 오류 없이 조수가 실패해 끝내지 못한 턴은
      // 「막힘」으로 남긴다 — 사유는 실행 기록(finishLog error)·보드에 그대로 있다.
      if (streamErrors.length > 0) fatalErrors += 1;
      else if (droppedEverything) { streamErrors.push(failureReason!); fatalErrors += 1; }
      else blockedByAgents = true;
    }
    publishFinalOutcome();
    sync();
    finishLog({
      applied: false,
      changedCount: 0,
      stoppedReason: failed ? "작업 실패" : undoneSteps ? "되돌림" : options.planOnly ? "계획만" : answer ? "답변" : "변경 없음",
      // 실행 기록의 ok 는 error 유무로 정해진다(activityLog). 버려진 턴을 성공으로 적으면
      // `npm run ai:log --failed` 가 이 실패를 영영 못 본다.
      ...(failed ? { error: failureReason } : {}),
    });
    surface.setStatus(droppedEverything ? "적용 실패" : streamErrors.length ? "응답을 마치지 못했어요." : failed ? "작업 실패" : "대기");
    // 답이 곧 결과인 턴은 본문 말풍선이 먼저다 — 보드의 잘린 한 줄·시스템 줄이 답 앞에 서지 않게 한다.
    if (answer && !droppedEverything) surface.appendBubble("assistant", answer);
    const quotaError = streamErrors.find(isQuotaOrRateLimitError);
    if (quotaError && !droppedEverything) {
      surface.appendProcess?.(streamErrors.join("\n"));
      reportQuotaStop(surface, provider, quotaError, false);
      return false;
    }
    if (streamErrors.length) {
      surface.appendProcess?.(streamErrors.join("\n"));
      surface.appendBubble("system", stoppedByLimit ? "작업 한도에 도달해 끝까지 마치지 못했어요. 작업 범위를 줄이거나 자율성 설정을 조정해 다시 요청해 주세요." : "작업 중 일부 문제가 있었어요. 작업 과정을 확인해 주세요.");
      // 왜 멈췄는지 한 줄 — 「작업 과정을 확인」만 남기면 끊긴 턴이 사용자에게는 침묵이다(2026-10-25 조수 단독 게임 G12: 네 번 연속 아무 설명 없음).
      const reason = friendlyExecutionError(streamErrors[0]!);
      if (!stoppedByLimit && reason !== GENERIC_EXECUTION_ERROR) surface.appendBubble("system", reason);
    }
    if (droppedEverything) surface.appendProcess?.(spillReason);
    if (!(options.leadOrchestrator && !failed && !droppedEverything)) {
      surface.appendBubble("system", droppedEverything ? "요청한 변경이 선택한 작업 범위를 벗어나 적용하지 않았어요. 작업 범위를 바꿔 다시 요청해 주세요." : caption);
    }
    return !failed;
  }
  // 삭제된 시작 맵은 전체 생성의 첫 변경이 될 수 있다. 적용 후 존재하는 맵만 영수증에 쓴다.
  const receiptMapId = [
    ...changedKeys.filter(key => key.startsWith("maps.")).map(key => key.slice("maps.".length)),
    command.mapIds[0], surface.getCurrentMapId(), merged.project.startMapId,
    ...Object.keys(merged.project.maps),
  ].find(id => typeof id === "string" && Object.hasOwn(merged.project.maps, id)) ?? null;
  const receiptTitle = "변경 내용";
  // 카운터가 없는 영역(퀘스트·스토리 플래그·캐릭터·맵 연결…)까지 한 줄에 — 검토 카드와 영수증이
  // 같은 칩을 쓴다. 이게 없으면 그런 턴은 "적용/버리기" 만 있는 빈 카드로 끝났다.
  let receiptChips = changeChipsWithAreas(changed, changedAreaLabels(base, merged.project));
  // Review the merged postprocessed draft once; preserve whole-map context.
  // Negative/unavailable review keeps the existing manual proposal path, never auto-applies.
  // 예상보다 범위가 커졌으면 검토를 복원한다. 생략을 "검수 통과"로 기록하지 않는다.
  // v2 는 워커 안에서 독립 비평가가 1배 그림을 보고 고치게 했다 — 브라우저 조화 검수를 한 번 더 돌리지 않는다.
  const needsHarmonyReview = options.assistantVersion !== "v2" && applyMode !== "yolo" && (applyMode === "auto" || !routineEdit || changedKeys.some(key => key !== `maps.${command.mapIds[0]}` && key !== "tilesets" && key !== "assets" && !(key === "startPos" && merged.project.startMapId === command.mapIds[0])));
  let harmonyApproved = false;
  // 끝난 뒤 사용자에게 보여 줄 «남은 문제» — 무엇이 문제인지 말하지 않는 경고는 아무것도 알려 주지 않는다.
  let unresolvedFindings: string[] = [];
  let harmonyIssue: string | null = null;
  if (needsHarmonyReview) {
    try {
      // 팀 검수 팀원이 이미 통과시킨 맵은 다시 그려 묻지 않는다(팀 3중 검수의 마지막 겹).
      const harmonyTargets = teamApprovedMaps.size
        ? new Set(Object.keys(merged.project.maps).filter(id => !teamApprovedMaps.has(id)))
        : undefined;
      let reviews = await stage("review", () => reviewMapHarmony(base, merged.project, command.task, config, {
        ...(harmonyTargets ? { mapIds: harmonyTargets } : {}),
        signal: surface.signal,
        onStatus: text => { surface.appendProcess?.(text); surface.setStatus("바뀐 내용이 잘 맞는지 확인하고 있어요."); },
        onReview: review => {
          push({ type: "agent_spawn", agentId: `ultrabrain-${review.mapId}`, role: "reviewer", mapId: review.mapId,
            mapName: merged.project.maps[review.mapId]?.name ?? null, task: "전체 맵 조화 검수", label: "전체 검수" });
          (surface.appendProcess ?? ((text: string) => surface.appendBubble("assistant", text)))(`확인 기록 · ${merged.project.maps[review.mapId]?.name ?? review.mapId}\n${review.summary}${review.findings.length ? "\n" + review.findings.map(f => `• ${f}`).join("\n") : ""}`);
          push({ type: "review", agentId: `ultrabrain-${review.mapId}`, mapId: review.mapId, ok: review.harmonious, findings: [...review.findings] });
        },
      }));
      harmonyApproved = reviews.every(review => review.harmonious);
      // AUTO owns bounded repair; unresolved changes never masquerade as reviewed success.
      for (let attempt = 0; applyMode === "auto" && !harmonyApproved && attempt < HARMONY_REPAIR_ROUNDS; attempt++) {
        surface.signal?.throwIfAborted();
        const before = unresolvedReviewSignature(reviews);
        const repairBase = publication.count ? publication.project : merged.project;
        // 수리 전 판 — 전후 비교에서 지면 이 판으로 돌아간다(라이브 게시분 포함).
        const prePublished = publication.project;
        const preReviews = reviews;
        surface.setStatus(HARMONY_REPAIR_ROUNDS > 1 ? `AI가 검수 문제를 수정하고 있어요 (${attempt + 1}/${HARMONY_REPAIR_ROUNDS}).` : "AI가 검수 문제를 수정하고 있어요.");
        const repaired = await stage("review", () => runPiAgentViaCompanion({
          mode: "single", provider: deep.provider, model: deep.model, project: repairBase, projectKey,
          mapIds: command.mapIds, ...regionPart, ...here, scopeStrict: command.scopedByUser === true,
          task: `사용자 요청: ${command.task}\n기존 요청 범위를 유지하며 다음 검수 문제만 수정하세요.\n${reviews.filter(r => !r.harmonious).map(r => `${r.mapId}: ${r.summary} ${r.findings.join("; ")}`).join("\n")}`,
          applyMode: "auto", maxTurns: options.maxTurns, thinkingLevel: execThinkingLevel,
          // 수리 실행도 같은 의도 선별 목록에서 시작한다 — 없으면 새 Agent 가 전체 카탈로그(≈113k 토큰)를 매 호출 받는다.
          ...(options.initialToolNames ? { initialToolNames: options.initialToolNames } : {}),
          ...(options.timeoutMs ? { timeoutMs: options.timeoutMs } : {}),
          sessionKey,
        }, { signal: surface.signal, onEvent: wrap(command.mapIds, 0), onCheckpoint: c => stage("checkpoint", () => publication.publish(c)) }));
        const preRepair = merged.project;
        merged = { ...merged, project: repaired.project };
        adoptSpatialToolProof(merged.project, repaired.spatialProof, publication.count ? publication.project : base);
        // 재검수는 «떨어진 맵 + 수리가 실제로 그림을 바꾼 맵» 만 본다. 예전엔 바뀐 맵 전부를
        // 매 라운드 다시 그려, 마을 한 채 요청(외경+실내 3장)이 검수만 24회 호출로 불었다.
        const recheck = new Set<string>([
          ...reviews.filter(review => !review.harmonious).map(review => review.mapId),
          ...changedProjectKeys(preRepair, merged.project)
            .filter(key => key.startsWith("maps."))
            .map(key => key.slice("maps.".length)),
        ]);
        // 재검수와 함께 «수리 전 판 vs 수리 뒤 판» 을 맵마다 나란히 묻는다. 고친 판이 지면 수리를 통째로 되돌린다 —
        // 결함 지적을 따르다 장소의 얼굴을 깎는 일이 잦았다(2026-10-11 실험, HARMONY_REPAIR_ROUNDS 주석).
        const repairedMaps = new Set(changedProjectKeys(preRepair, merged.project)
          .filter(key => key.startsWith("maps.")).map(key => key.slice("maps.".length)));
        const [fresh, verdicts] = await Promise.all([
          stage("review", () => reviewMapHarmony(base, merged.project, command.task, config, { signal: surface.signal, mapIds: recheck })),
          repairedMaps.size
            ? stage("review", () => compareMapVersions(preRepair, merged.project, repairedMaps, command.task, config, { signal: surface.signal }))
              .catch((error: unknown) => {
                if (surface.signal?.aborted) throw error;
                surface.appendProcess?.(`전후 비교를 하지 못해 고친 판을 그대로 둡니다 — ${error instanceof Error ? error.message : String(error)}`);
                return [];
              })
            : Promise.resolve([]),
        ]);
        const worse = verdicts.filter(verdict => verdict.winner === "before");
        for (const verdict of verdicts) {
          push({ type: "review", agentId: `ultrabrain-compare-${verdict.mapId}`, mapId: verdict.mapId, ok: verdict.winner !== "before", findings: [`전후 비교: ${verdict.winner === "after" ? "고친 판이 낫다" : verdict.winner === "before" ? "이전 판이 낫다" : "비슷하다"} — ${verdict.reason}`] });
        }
        if (worse.length) {
          merged = { ...merged, project: preRepair };
          reviews = preReviews;
          harmonyApproved = reviews.every(review => review.harmonious);
          surface.appendProcess?.(`고친 판이 더 나빠 보여 이전 판으로 되돌렸어요 — ${worse.map(v => `${merged.project.maps[v.mapId]?.name ?? v.mapId}: ${v.reason}`).join(" / ")}`);
          if (publication.count && changedProjectKeys(prePublished, publication.project).length) {
            await stage("checkpoint", () => publication.publish({ project: prePublished, label: "수리 되돌림", toolName: "revert_harmony_repair", spatialProof: exportSpatialToolProof(prePublished) }));
          }
          break;
        }
        reviews = [...reviews.filter(review => !recheck.has(review.mapId)), ...fresh];
        harmonyApproved = reviews.every(review => review.harmonious);
        // 수리가 지적을 한 글자도 못 바꿨으면 다음 라운드도 못 바꾼다 — 같은 값을 내려고
        // 파이 에이전트를 한 번 더 돌리지 않는다(실측: 실내 맵을 「마을이 아니다」로 떨어뜨린
        // 판정이 두 라운드 내내 동일했고 턴이 끝나지 않았다).
        if (!harmonyApproved && unresolvedReviewSignature(reviews) === before) {
          surface.appendProcess?.("검수 지적이 수리 뒤에도 그대로라 반복을 멈췄어요 — 아래 지적은 그대로 남습니다.");
          break;
        }
      }
      unresolvedFindings = reviews.filter(review => !review.harmonious)
        .flatMap(review => review.findings.map(finding => `${merged.project.maps[review.mapId]?.name ?? review.mapId}: ${finding}`));
      changed = summarizeChanges(base, merged.project);
      changedKeys = changedProjectKeys(base, merged.project);
      changedCount = changedKeys.length;
      unpublishedChanges = changedProjectKeys(publication.project, merged.project).length > 0;
      receiptChips = changeChipsWithAreas(changed, changedAreaLabels(base, merged.project));
    } catch (error) {
      if (surface.signal?.aborted) {
        ghost.dispose();
        publishFinalOutcome();
        boardState = markTeamBoardAborted(boardState); sync();
        finishLog({ applied: publication.count > 0, changedCount, stoppedReason: "중단" });
        surface.setStatus("대기");
        return false;
      }
      const message = error instanceof Error ? error.message : String(error);
      harmonyIssue = `검수를 하지 못했어요 — ${friendlyExecutionError(message)}`;
      surface.appendProcess?.(message);
      // 검수를 «하지 못한» 원인만 말한다 — 적용 여부는 적용 시점의 표면(상태 줄·영수증·검토 카드)이
      // 말한다. 여기서 「아직 적용하지 않았으니」 를 함께 적으면 사용자가 검토 카드에서 적용한 뒤에도
      // 그 줄이 채팅에 남아 「적용 완료」·「적용됨」 과 동시에 보인다.
      // (2026-09-25 실측: 사용자 QA 원장 「AI 검수 실패와 적용 후 안내가 모순됨」, 회귀 test/piAgentRunOutcome.test.ts)
      surface.appendBubble("system", publication.count ? "변경 내용을 끝까지 검수하지 못했어요. 이미 반영한 변경은 남아 있으며 되돌릴 수 있어요." : "변경 내용을 끝까지 확인하지 못했어요.");
      push({ type: "agent_spawn", agentId: "ultrabrain", role: "reviewer", mapId: null, mapName: null, task: "전체 맵 조화 검수", label: "전체 검수" });
      // 검수를 «하지 못한 것» 은 «지적»이 아니다. 예전에는 findings=[오류문구] 로 발행되어
      // 보드에 「지적 1건」 이 생겼다 — 프로바이더 빈응답이 작품 결함처럼 보였다.
      push({ type: "agent_event", agentId: "ultrabrain", event: { type: "error", message: `검수 불가 — ${message}` } });
    }
  }
  // 시공이 실패한 런의 부분 결과는 자동 적용하지 않는다 — 사람이 반드시 본다.
  //
  // 2026-09-17 실측: 「맵 전부 지워줘」에서 시공이 「실패 · 17턴 · 중단」으로 끝났는데 검수는
  // 「검수 통과」를 찍었고, 그 부분 결과가 그대로 적용돼 맵 12개가 사라졌다. 「tile_paint 로 길을
  // 그려줘」·「여기 좀 허전한데」도 실패한 채로 타일 220·181칸을 적용 후보로 내놨다.
  // 검수는 결과물만 보므로 시공의 실패를 알지 못한다 — 실패 사실은 여기서만 합칠 수 있다.
  const builderFailed = stoppedByLimit;
  if (builderFailed) {
    // 끝내지 «못한» 원인만 말한다 — 적용 여부는 적용 시점의 표면(상태 줄·영수증·검토 카드)이
    // 말한다. 여기서 「직접 확인하고 적용해 주세요」 를 함께 적으면 사용자가 검토 카드에서 적용한
    // 뒤에도 그 줄이 채팅에 남아 「적용 완료」 와 동시에 보이고, yolo 에서는 바로 아래 자동 적용이
    // 돌아 「직접 적용해 주세요」 와 「적용 완료」 가 한 화면에 같이 나온다.
    // (2026-09-25 PR #1569 검토 지적, 회귀 test/piAgentRunOutcome.test.ts)
    surface.appendBubble(
      "system",
      publication.count ? "작업을 끝까지 마치지 못했어요. 이미 반영한 부분 결과가 남아 있으니 확인하거나 되돌려 주세요." : "작업을 끝까지 마치지 못했어요. 아래 변경은 **완성되지 않은 결과**예요.",
    );
  }
  harmonyManualReview = (needsHarmonyReview && !harmonyApproved) || builderFailed;
  if (applyMode === "auto" && harmonyManualReview && publication.count > 0) {
    // AUTO reports unresolved work; it never turns into a manual approval mode.
    merged = { ...merged, project: publication.project };
    changed = summarizeChanges(base, merged.project);
    changedKeys = changedProjectKeys(base, merged.project);
    changedCount = changedKeys.length;
    unpublishedChanges = changedProjectKeys(publication.project, merged.project).length > 0;
    receiptChips = changeChipsWithAreas(changed, changedAreaLabels(base, merged.project));
  }
  // 명세는 한 번만 계산해 검토 카드와 영수증이 **같은 것**을 쓴다 — 두 번 만들면 두 화면이 갈라진다.
  const segmentBlockers = await enforcePlayableSegment(merged.project);
  if (segmentBlockers) {
    const reason = `첫 구간을 끝까지 갈 수 없음: ${segmentBlockers[0]}`;
    changedCount = 0;
    unpublishedChanges = false;
    publishFinalOutcome();
    boardState = markTeamBoardFailed(boardState, reason); sync();
    finishLog({ applied: false, changedCount: 0, error: reason });
    surface.setStatus("적용 보류 · 첫 구간 막힘");
    return false;
  }
  const receiptLedger = buildChangeLedger(base, merged.project);
  // 적용은 한 턴에 여러 번 부려질 수 있다(단계 모드·검토 카드 다시 누르기) — 기록기가 같은 이름을 합산하므로 그 전부가 한 칸에 모인다.
  const apply = async (): Promise<boolean> => {
    surface.signal?.throwIfAborted();
    // 맵·이벤트가 사라지는 적용만 사람이 한 번 더 본다. 근거는 툴 이름이 아니라 base ↔ 제안의
    // 실제 차이다. 검토 카드가 아니라 apply() 안에 두는 이유: 자동 적용(piApply="auto")에는 카드
    // 자체가 없어서, 카드에만 붙이면 그 경로가 그대로 뚫린다(2026-09-17 실측: 「맵 전부 지워줘」
    // 한 줄에 맵 16→4, 이벤트 20→0, 확인 한 번 없이 「적용 완료」).
    const loss = mapLossConfirmRequest(publication.project, merged.project);
    if (loss && applyMode !== "yolo" && applyMode !== "auto") {
      const approved = await requestAssistantDecision(surface, {
        title: loss.title,
        message: loss.message,
        confirmLabel: loss.confirmLabel,
        cancelLabel: "그만두기",
        danger: true,
      });
      if (!approved) {
        // 취소는 되돌리기가 아니라 무변경이다. 초안도 함께 걷는다 — 「지우지 말라」는 답은
        // 결과를 남겨 둘 이유가 아니다(discardReviewed 와 같은 정리를 한다).
        ghost.dispose();
        changedCount = 0;
        publishFinalOutcome();
        boardState = markTeamBoardDiscarded(boardState); sync();
        finishLog({ applied: false, changedCount: 0, stoppedReason: "삭제 취소" });
        surface.setStatus("대기");
        surface.appendBubble("system", loss.cancelNotice);
        return false;
      }
    }
    surface.signal?.throwIfAborted();
    // 초안이 진짜 타일이 되는 순간 밑그림은 지운다 — 같은 그림이 두 겹으로 남지 않게
    // (세션 경로의 aiProposalCard.applyProposal 과 같은 관례).
    ghost.dispose();
    const alreadyPublished = publication.count > 0 && changedProjectKeys(publication.project, merged.project).length === 0;
    if (!alreadyPublished && lockRegion) {
      const violation = findRegionWriteViolation(publication.count ? publication.project : base, merged.project, lockRegion, "pi_agent", turnStartMapIds);
      if (violation) {
        publishFinalOutcome();
        boardState = markTeamBoardFailed(boardState, violation.summary); sync();
        finishLog({ applied: false, changedCount, error: violation.summary });
        surface.setStatus("적용 실패");
        surface.appendProcess?.(violation.summary);
        surface.appendBubble("system", "선택한 드래그 영역 밖의 변경이 포함되어 적용하지 않았어요.");
        return false;
      }
    }
    // 계측은 «실제 변이» 만 감싼다. 예전에는 apply 단계가 이 함수 전체였고 그 안에서 finishLog 가 불려
    // 스냅숏이 구간이 닫히기 전에 찍혔다 — 그래서 표의 apply 는 구조적으로 항상 0ms 였다(2026-09-26 리뷰 실측).
    // 사람이 삭제 확인 모달을 보는 시간도 이제 들어가지 않는다 — 알아야 하는 값은 적용 자체의 벽시계다.
    const appliedResult = alreadyPublished ? { ok: true as const } : await stage("apply", () => applyProposedProject(merged.project, {
    humanEdits,
    base: publication.authority,
    baseline: publication.baseline,
    source: "agent",
    agentName: `pi${team ? "-team" : ""}:${provider}/${config.model}`,
    summary: `Pi ${team ? "팀" : "에이전트"}: ${command.task.slice(0, 80)}`,
    toolNames: [team ? "pi_team" : "pi_agent"],
    diff: changed,
    mapDestructionApproved: loss !== null || applyMode === "yolo" || applyMode === "auto",
    skipSnapshot: applyMode !== "step" && publication.count > 0,
    snapshotLabel: `Pi ${team ? "팀" : "에이전트"} ${scopeText}`,
    snapshotMapId: command.mapIds[0] ?? surface.getCurrentMapId(),
    reason: `Pi ${team ? "팀" : `에이전트 ${groups.length}개`}, 툴콜 ${toolCalls}회`,
    // 실행 중 사람·다른 맵의 실행이 고친 것은 병합으로 살린다(겹친 자리는 지금 값).
    rebase: { lineage: publication.count ? publication.project : base },
    ownedProposal: true,
    ...(surface.focus ? { focus: surface.focus } : {}),
    ...(lockRegion ? { lockRegion } : {}),
  }));
    if (!appliedResult.ok) {
      const reason = `적용 실패(${appliedResult.reason}): ${appliedResult.issue ?? "무결성 오류"}`;
      // 화면에는 내부 사유 코드·도구 이름 없이 한 문장으로, 원문은 실행 기록(finishLog)에만 남긴다.
      const shownReason = friendlyApplyFailure(appliedResult.reason, appliedResult.issue);
      publishFinalOutcome();
      boardState = markTeamBoardFailed(boardState, shownReason); sync();
      finishLog({ applied: false, changedCount, error: reason });
      surface.setStatus("적용 실패");
      surface.appendProcess?.(reason);
      surface.appendBubble("system", "변경 내용을 적용하지 못했어요. 현재 맵과 작업 과정을 확인해 주세요.");
      return false;
    }
    if ("preservedCells" in appliedResult && appliedResult.preservedCells) surface.appendProcess?.(`직접 편집한 ${appliedResult.preservedCells}칸을 보존했어요.`);
    applied = true;
    const mergeNote = "merge" in appliedResult ? appliedResult.merge : undefined;
    if (mergeNote?.conflicts.length) surface.appendProcess?.(`다른 편집과 같은 자리를 바꿔 이미 반영된 쪽을 남겼어요: ${describeMergeConflicts(mergeNote)}`);
    publishFinalOutcome();
    const spillNotice = spilledKeys.length > 0 ? `, 범위 밖 ${spilledKeys.length}건 버림(${spilledKeys.map((key) => `\`${key}\``).join(", ")})` : "";
    const appliedText = team
      ? `적용했습니다 — 팀, 툴콜 ${toolCalls}회, 바뀐 맵·항목 ${changedCount}개${spillNotice}${errorDigest()}.`
      : `변경 내용을 적용했습니다${spillNotice}${errorDigest()}.`;
    // 끊긴 실행만 보드를 실패로 둔다. 끝까지 간 실행의 회수 가능한 오류는 「적용됨」 캡션의 ⚠ 다이제스트로 남긴다(errorDigest).
    // 반영 도중 한도에 걸린 실행 — 반영한 변경·영수증은 남기되, 「적용했어요」 성공 문장 대신 제공자 이름과 전환 안내를 낸다.
    const appliedQuotaError = streamErrors.find(isQuotaOrRateLimitError);
    boardState = appliedQuotaError
      ? markTeamBoardFailed(boardState, `${boardFailureReason(provider, appliedQuotaError)} — 이미 반영한 변경은 남아 있으며 되돌릴 수 있어요.`)
      : streamErrors.length && (fatalErrors > 0 || stoppedByLimit)
      ? markTeamBoardFailed(boardState, `${friendlyExecutionError(streamErrors[0]!)} 이미 반영한 변경은 남아 있으며 되돌릴 수 있어요.`)
      : markTeamBoardApplied(boardState, appliedText); sync();
    observeActivitySave((name, summary, status, data) => {
      if (boardState.trace) boardState = { ...boardState, trace: activityNote(boardState.trace, name, summary, status, data) };
      board.update(boardState);
      // Do not replace a newer run in the live team rail.
      if (!background && currentTeamActivity()?.trace?.id === boardState.trace?.id) publishTeamActivity(boardState);
    });
    // Keep the run alive until its final assets and connections reach the save
    // boundary. A completed worker is not an accepted project revision.
    surface.setStatus("적용됨 · 저장 중");
    let saveAccepted = false;
    try {
      saveAccepted = (await store.flush()).kind === "saved";
    } catch (error) {
      surface.appendProcess?.(`변경은 적용됐지만 저장하지 못했어요: ${error instanceof Error ? error.message : String(error)}`);
    }
    finishLog({ applied: true, changedCount, stoppedReason: "적용됨" });
    if (appliedQuotaError) {
      surface.appendProcess?.(streamErrors.join("\n"));
      if (lastAssistantText.trim()) surface.appendBubble("assistant", lastAssistantText);
      reportQuotaStop(surface, provider, appliedQuotaError, true);
      if (!saveAccepted) surface.appendBubble("system", "멈추기 전에 반영한 변경이 아직 저장되지 않았어요. 저장 표시에서 확인해 주세요.");
      surface.showChangeReceipt?.({
        before: base, after: merged.project, mapId: receiptMapId, title: receiptTitle,
        detail: "사용 한도로 멈추기 전에 반영한 변경이에요. 작업은 끝나지 않았어요.",
        chips: receiptChips, ledger: receiptLedger, toolNames: [team ? "pi_team" : "pi_agent"],
      });
      return false;
    }
    surface.setStatus(streamErrors.length ? "변경 반영됨 · 응답 중 오류" : (harmonyManualReview && applyMode !== "yolo") ? "반영됨 · 확인할 문제 있음" : saveAccepted ? "적용·저장 완료" : "적용됨 · 저장 확인 필요");
    if (streamErrors.length) surface.appendBubble("system", `${friendlyExecutionError(streamErrors[0]!)} 이미 반영한 변경은 남아 있으며 되돌릴 수 있어요. ${lastAssistantText.trim() ? "" : `${describeAppliedWrites(succeededTools)} `}저장 상태는 저장 표시에서 확인해 주세요.`);
    if (lastAssistantText.trim()) surface.appendBubble("assistant", lastAssistantText);
    if (team || !surface.showChangeReceipt || !receiptMapId) surface.appendBubble("system", `변경 내용을 적용했어요.${spilledKeys.length ? " 선택한 범위를 벗어난 변경은 제외했어요." : ""}${streamErrors.length ? " 작업 중 일부 문제가 있었어요. 작업 과정을 확인해 주세요." : ""}`);
    surface.showChangeReceipt?.({
      before: base,
      after: merged.project,
      mapId: receiptMapId,
      title: receiptTitle,
      detail: `${(harmonyManualReview && applyMode !== "yolo") ? "변경은 반영됐지만 검수 문제 또는 미완료 항목이 남아 있어요." : "변경 내용을 적용했어요."}${applyMode === "step" ? " 되돌리기는 마지막으로 적용한 단계부터 복구합니다." : ""}${spilledKeys.length ? " 선택한 범위를 벗어난 변경은 제외했어요." : ""}${streamErrors.length ? " 작업 중 일부 문제가 있었어요. 작업 과정을 확인해 주세요." : ""}`,
      chips: receiptChips,
      ledger: receiptLedger,
      toolNames: [team ? "pi_team" : "pi_agent"],
    });
    return true;
  };
  // 정책에 따라 자동 반영하거나 미적용 초안을 검토 카드에 남긴다.
  // 기준(base)이 그 사이 바뀌면 applyProposedProject 가 stale-base 로 거절한다.
  if (applyMode === "yolo" || (isLiveApplyMode(applyMode) && !harmonyManualReview)
    || (applyMode === "step" && publication.count > 0 && changedProjectKeys(publication.project, merged.project).length === 0)) return apply();
  if (applyMode === "auto" && harmonyManualReview && publication.count === 0) {
    ghost.dispose();
    surface.appendBubble("system", "AI가 문제를 해결하지 못해 결과 적용을 보류했어요. 요청을 보완해 다시 실행해 주세요.");
    publishFinalOutcome();
    boardState = markTeamBoardFailed(boardState, "검수 문제 미해결 · 적용 보류"); sync();
    finishLog({ applied: false, changedCount, error: "검수 문제 미해결" });
    surface.setStatus("적용 보류");
    return false;
  }
  if (publication.count > 0 && changedProjectKeys(publication.project, merged.project).length === 0) {
    // Live work is already real; do not present an imaginary pending draft.
    // 이미 반영된 작업이다 — 모달로 막아 봐야 되돌릴 수 있다는 사실 말고는 할 말이 없다(2026-09-23 실측:
    // 「검수 문제 또는 미완료 항목이 있어요」 모달이 무엇이 문제인지 한 줄도 말하지 않았다).
    // 대신 남은 문제를 이름으로 적는다.
    const issues = [
      ...(stoppedByLimit && streamErrors[0] ? [streamErrors[0]] : []),
      ...(harmonyIssue ? [harmonyIssue] : []),
      ...unreachableWorkIssues(base, merged.project),
      ...unresolvedFindings,
    ];
    // 첫 줄은 «무엇을 만들었나» 다(2026-09-23 실측: 「반영했지만 확인할 것이 남았어요」 + 검토 문장
    // 여러 줄이 맵 14개를 만든 실행을 실패처럼 보이게 했다). 지적은 버리지 않고 접은 칸으로 옮긴다.
    // 이름 붙은 지적이 하나도 없으면 «끝까지 확인하지 못했다» 는 사실을 머리말에 그대로 남긴다.
    // 「만들었어요」 는 적용이 끝난 뒤에만 말한다 — 삭제 확인을 거절하거나 적용이 실패하면 apply() 가 따로 말한다.
    const appliedOk = await apply();
    if (!appliedOk) return false;
    const stoppedEarly = results.find((done) => done.stoppedEarly)?.stoppedEarly;
    const bubble = surface.appendBubble("system", completionHeadline(plainMadeSummary(base, merged.project), { unverified: issues.length === 0, ...(stoppedEarly ? { stoppedEarly } : {}) }));
    if (issues.length) {
      if (bubble && typeof (bubble as HTMLElement).append === "function") (bubble as HTMLElement).append(createRefineFindings(issues));
      else surface.appendBubble("system", refineFindingsText(issues));
    }
    return true;
  }
  surface.setStatus("변경 확인 대기");
  // 밀린 증분을 마저 그린다. 밑그림은 여기서 지우지 않는다 — 사용자가 「적용/버리기」를 고르는
  // 동안 캔버스에 남아 있는 그 그림이 곧 판단 재료다. 정리는 두 버튼이 맡는다.
  ghost.reconcile(merged.project);
  // 적용 전에도 «무엇이 바뀔 것인가» 를 보여준다 — 여기가 사용자가 결정하는 자리다.
  // 같은 카드·같은 렌더러를 쓰고 배지만 「적용 전」 이다(두 번째 어휘를 만들지 않는다).
  // 보고서 모드 재료 — 지점 목록(여러 곳을 곤치면 사진도 여러 쌍) + 팀 보고 문장 + 검수 지적.
  const reviewBase = publication.count ? publication.project : base;
  const reviewSites = computeChangeSites(reviewBase, merged.project);
  const reviewFindings = boardState.agents.flatMap((agent) => agent.review && !agent.review.ok ? agent.review.findings : []);
  const reviewInput: ChangePreviewInput | null = receiptMapId === null ? null : {
    before: reviewBase,
    after: merged.project,
    mapId: receiptMapId,
    title: receiptTitle,
    sites: reviewSites,
    ...(boardState.report ? { report: boardState.report } : {}),
    ...(reviewFindings.length > 0 ? { findings: reviewFindings } : {}),
    detail: publication.count ? "일부는 이미 반영했어요. 여기에는 아직 적용하지 않은 나머지 변경을 표시합니다." : "아직 적용하지 않았어요. 변경 내용을 확인하고 적용해 주세요.",
    chips: receiptChips,
    ledger: receiptLedger,
    state: "proposed",
  };
  const reviewPreview = reviewInput ? renderChangePreviewCard(reviewInput) : null;
  // 로그 카드의 적용/버리기와 작업 탭 검토 스트립이 **같은 클로저**를 부른다 — 두 경로, 한 동작.
  let applying = false;
  let settled = false;
  const clearReview = (): void => { settled = true; prompt.root.remove(); board.setReview(null); if (!background) setTeamReviewActions(null); surface.onReviewResolved?.(applied); };
  const applyReviewed = (): void => {
    if (applying || settled) return;
    applying = true;
    prompt.setBusy(true);
    void (async () => {
      try {
        const success = await apply();
        // 한도로 멈춘 적용도 변경은 이미 반영·저장됐다 — 카드를 남기면 「적용」을 다시 눌러 같은 변경을 두 번 넣는다.
        if (success || applied || changedCount === 0) clearReview();
      } catch {
        surface.appendBubble("system", "변경 내용을 적용하지 못했어요. 다시 적용하거나 변경안을 버려 주세요.");
      } finally {
        applying = false;
        if (!settled) prompt.setBusy(false);
      }
    })();
  };
  const discardReviewed = (): void => {
    if (applying || settled) return;
    clearReview();
    ghost.dispose();
    changedCount = 0;
    publishFinalOutcome();
    boardState = markTeamBoardDiscarded(boardState); sync();
    finishLog({ applied: false, changedCount, stoppedReason: "버림" });
    surface.setStatus("대기");
    surface.appendBubble("system", "변경안을 버렸어요. 프로젝트는 그대로예요.");
  };
  const prompt = createPendingReviewPrompt({
    apply: applyReviewed, discard: discardReviewed,
    ...(reviewInput ? { report: () => { openWideChangeViewer(reviewInput); } } : {}),
  });
  (surface.appendReviewPrompt ?? surface.appendCard)(prompt.root);
  board.setReview({
    ...(reviewPreview ? { preview: reviewPreview } : {}),
    onApply: applyReviewed,
    onDiscard: discardReviewed,
  });
  if (!background) setTeamReviewActions({
    apply: applyReviewed,
    discard: discardReviewed,
    ...(reviewInput ? { openReport: () => { openWideChangeViewer(reviewInput); } } : {}),
  });
  // 「검토 대기」 게시는 버스 액션 등록 **뒤**다 — 작업 탭 스트립은 버스 게시 때만 다시 그리므로, 먼저 게시하면 버튼이 비활성으로 굳는다.
  boardState = markTeamBoardReview(boardState, receiptChips); sync();
  publishFinalOutcome();
  finishLog({ applied: false, changedCount, stoppedReason: "검토 대기" });
  return true;
}

