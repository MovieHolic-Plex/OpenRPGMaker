import { SMALL_TASK_SCOPE_REFUSAL, smallTaskRefusal, smallTaskTools } from "../../src/editor/smallTask/tools.ts";
import { checkSmallTaskScope } from "../../src/ai/smallTaskScope.ts";
import { PrimitiveError } from "../../src/editor/smallTask/primitives/errors.ts";
import { jsonEqual } from "../../src/util/structuralJson.ts";
import { APPLY_SMALL_TASK_PRIMITIVE, isSmallTaskPrimitiveTool, runSmallTaskPrimitiveTool, SMALL_TASK_PRIMITIVE_TOOLS, type SmallTaskToolContext } from "../../src/editor/tools/smallTaskPrimitiveTools.ts";
import { normalizeToolArgs } from "../../src/editor/tools/toolRunner.ts";
import { PiMonsterGameProduction } from '../../src/ai/piAgent/monsterGameProduction.ts';
import { requestsEmeraldMonsterGame, classifyMonsterGameRequest, MONSTER_GAME_INITIAL_TOOLS, MONSTER_GAME_PRODUCTION_PROMPT, monsterScaleNote, isMonsterRequestTurn, withoutIntentNote } from '../../src/ai/piAgent/monsterGameRequest.ts';
import { monsterAssetsAllowed, toolHiddenByMonsterLock } from '../../src/project/genreLockMonsterAssets.ts';
import { EMERALD_MONSTER_AUTHORING_GUIDE, isEmeraldMonsterStyle } from '../../src/project/emeraldMonsterStyle.ts';
import { PiNpcLayoutProduction } from '../../src/ai/piAgent/npcLayoutProduction.ts';
import { GAME_SYSTEM_REQUEST_PATTERN, PiGameSystemProduction } from '../../src/ai/piAgent/gameSystemProduction.ts';
import { PiRomanceProduction } from '../../src/ai/piAgent/romanceProduction.ts';
import { piTimer } from './piRunTiming.mjs';
import { PiInteriorCompletion } from '../../src/ai/piAgent/interiorCompletion.ts';
import type { InteriorRequirements } from '../../src/project/interiorPlacementAudit.ts';
import { randomUUID } from "node:crypto";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { join, normalize } from "node:path";

import { cloneProjectSharingSharedDictionaries } from '../../src/project/projectClone.ts';
import { PiTilesetReferenceGate } from "../../src/ai/piAgent/tilesetReferenceGate.ts";
import { PiCharsetSelectionGate } from '../../src/ai/piAgent/charsetSelectionGate.ts';
import { charsetPreviewCandidates } from '../../src/ai/charsetPreview.ts';
import { TILESET_REFERENCE_READ_TOOLS } from "../../src/editor/tools/tilesetReferenceTools.ts";
import { SET_BUILD_SPEC_TOOL } from "../../src/ai/session/sessionTools.ts";
import { normalizeBuildSpec, plannedGrowthForSpec, validateBuildSpec, type BuildSpec } from "../../src/ai/buildSpec.ts";
import { growthGuidanceLine } from "../../src/ai/session/buildSpecGate.ts";
import type { ActivityVisual } from "../../src/ai/activityVisual";
import { inspectPiLayoutQuality, piLayoutRepairPrompt, piLayoutShortfallPrompt } from "../../src/ai/piAgent/layoutQuality.ts";
import { FEATURE_CHECKLIST_SYSTEM_PROMPT, FEATURE_REVIEW_MAX_CROPS, FEATURE_REVIEW_MAX_REBUILDS, FEATURE_REVIEW_SOFT_BUDGET_MS, PiFeatureChecklist, SET_FEATURE_CHECKLIST_DESCRIPTION, SET_FEATURE_CHECKLIST_PARAMETERS, featureChecklistSummary, featureJudgePrompt, featureRepairPrompt, featureShortfallPrompt, parseFeatureJudge, featureCriticPrompt, parseFeatureCritic, criticToVerdict, featurePolishSystemPrompt, type FeatureJudgeImage, type FeatureVerdict } from "../../src/ai/piAgent/featureReview.ts";
import { roomSpecOf } from "../../src/editor/handInterior/builder.ts";
import { applyHandInteriorEdit, type HandInteriorEdit } from "../../src/editor/handInterior/edit.ts";
import { INTERIOR_BARE_FLOOR_LIMIT, measureInteriorBareFloor } from "../../src/editor/handInterior/bareFloor.ts";
import { conceptSkipsLayoutQuality } from "../../src/ai/conceptCards.ts";
import { PiRepeatBreaker } from "../../src/ai/piAgent/repeatBreaker.ts";
import { inspectPromptPayload } from "../../src/ai/authoring/promptInspection.ts";
import { setClientEditHistory } from "../../src/editor/tools/historyTools.ts";
import { setPlanGrid } from "../../src/editor/tools/planGridBuild.ts";
import { activityPayload } from "../../src/ai/activityTrace.ts";
import { finishSpatialToolAcceptance, authorMergedSpatialProposal } from "../../src/editor/tools/spatialToolState.ts";
import { mergeMapBundles } from "../../src/ai/piAgent/mapBundle.ts";
import type { PiProjectCheckpoint } from "../../src/ai/piAgent/protocol.ts";
import { createWriterTool } from "./piWriterTool.ts";
import { completeProvider } from "./ohMyPiPiAiRuntime.ts";
import { expandPiContentParallelToolCalls } from "../../src/ai/parallelToolCallUnpack.ts";
import { findRegionWriteViolation } from "../../src/ai/piAgent/regionWriteGuard.ts";
import { mapRunRegion } from "../../src/ai/piAgent/mapRunLocks.mjs";
import { guardLeadChat, resolveSplitConfig } from "../../src/ai/v2/turn/split.ts";
import { setCutsceneArtGenerator } from '../../src/editor/tools/cutsceneArtTools';
import { probeCutscene } from '../../src/editor/cutscenePreview/probe';
import { cutscenePreviewImages } from '../../src/editor/tools/cutscenePreviewTools';
import { critiqueCutscene } from './cutsceneCritic.ts';
import { DEFAULT_PLAY_RESOLUTION } from '../../src/project/playResolution';
import { setCutsceneAssetFetcher } from '../../src/editor/cutsceneArt/charsetFrames';
import { appendFileSync, readFileSync as readBundledAsset } from 'node:fs';
import { join as joinBundledAsset } from 'node:path';
import { createPiPresentationTool, createWorkerDotTextChat, createWorkerImageGenerator, PI_PRESENTATION_GENERATORS } from './piPresentationTools';
import { executeWorkerBattleBackdrop, executeWorkerGameOverImage, executeWorkerImageAsset } from './piWorkerImageTools.ts';
import { generateAppearancePortraitStill, type AppearancePortraitTarget } from '../../src/editor/characterAppearanceGeneration.ts';
import { hasCodexImageAuth } from './codexImageRuntime.ts';
import { getOhMyPiProvider } from '../../src/ai/ohMyPiProviders.ts';
import { DEFAULT_IMAGE_PROVIDER_ID } from '../../src/ai/imageModelCatalog.ts';
import { setDotTextChat } from '../../src/ai/dotTextArt';
import { presentationArtIds, presentationArtImages } from '../../src/editor/tools/presentationTools';
// 순수 Node / Electron 호환 Pi 에이전트 런타임. `@earendil-works/pi-agent-core` 루프에 레지스트리 툴을 붙여
// 프로젝트 사본 위에서 작업을 끝까지 돈다. 결과 프로젝트는 `done` 이벤트로 돌려주고, 적용(커밋 게이트·
// undo·저장)은 호출자(브라우저 패널 또는 CLI)가 맡는다.
//
// 이 파일만 pi-agent-core 코어를 알고 있다. 어댑터(src/ai/piAgent/*)는 순수라서, 코어를 바꾸려면
// 이 파일 하나를 다시 쓰면 된다.

import { Agent, type StreamFn } from "@earendil-works/pi-agent-core";
import { streamSimple, validateToolArguments } from "@earendil-works/pi-ai/compat";
import { createAssistantMessageEventStream, getCurrentSystemPrompt, getCurrentTools, type ThinkingLevel } from "@earendil-works/pi-ai";
type Effort = ThinkingLevel | "off";
import { isCliContextExhaustedError } from "../../src/ai/piAgent/cliContextBudget.ts";
import { CLI_CALL_TOOL, CLI_LAZY_TOOLS_LINE, cliToolFreezeOn } from "../../src/ai/piAgent/cliToolFreeze.ts";
import { coerceToolArgs } from "../../src/ai/piAgent/argCoerce.ts";
import { ArgShapeError, refusalLoopRefusal, refusalSignature, repairToolArgs, repeatedRefusalHint, repeatedShapeHint, shapeErrorSignature, shapeLoopRefusal, wrongTypeFieldHint } from "../../src/ai/piAgent/argRepair.ts";
import type { RoleModel } from "../../src/ai/modelRoles.ts";
import { resolveOhMyPiModel } from "./ohMyPiModel.ts";
import { codexVersionFetch, getCodexClientVersion } from "./codexClientVersion.ts";
import {
  createPiToolset,
  formatPiToolFailure,
  selectPiToolDefinitions,
  harvestFindToolsNames,
  resolvePiToolShape,
  type PiToolCallRecord,
  type PiToolExecResult,
  type PiToolShape,
} from "../../src/ai/piAgent/toolAdapter.ts";
import { buildToolCapabilityIndex } from "../../src/ai/toolCapabilityIndex.ts";
import { exportSpatialToolProof } from "../../src/editor/tools/spatialToolState.ts";
import { createDeltaRelay } from "../../src/ai/piAgent/deltaRelay.ts";
import { applyMapDeltas, diffMapsForDelta } from "../../src/ai/piAgent/mapDelta.ts";
import { absorbForeignChanges, absorbForeignMapChanges, hasForeignMapChanges } from "../../src/ai/piAgent/runLedger.ts";
import { buildPiAgentSystemPrompt } from "../../src/ai/piAgent/systemPrompt.ts";
import { buildLeadSystemPrompt, createLeadOrchestratorTools, LEAD_READ_TOOL_NAMES } from "../../src/ai/piAgent/leadOrchestrator.ts";
import { gameDesignBriefContext } from "../../src/project/gameDesignBrief.ts";
import { isModelStallError, isTransientProviderStreamError, modelStallFailure, modelStallLimits, PI_PROVIDER_STREAM_RETRY_LIMIT, providerStreamResumePrompt, withModelStallLimits } from "../../src/ai/piAgent/providerRetry.ts";
import { assertSafeOpenAiCompatUrl, explainOpenAiCompatRunError, guardedOpenAiCompatFetch, openAiCompatStreamDeadlines, shapeOpenAiCompatCall } from "./openAiCompatModel.ts";
import { isOpenAiCompatProviderId } from "../../src/ai/openAiCompat.ts";
import { PLAN_EXECUTION_REKICK, ULTRABRAIN_PLAN_HEADING } from "../../src/ai/piAgent/planExecution.ts";
import { buildsWholeGame, wantsWholeGame } from "../../src/ai/v2/request/readers.ts";
import { isFreshProject } from "../../src/ai/v2/request/scope.ts";
import { applyLookDefaults } from "../../src/ai/v2/story/shipDefaults.ts";
import { DIALOGUE_POLISH_FAMILIES, DIALOGUE_POLISH_MAX_ROUNDS, DIALOGUE_POLISH_ROUND_TOKENS, DIALOGUE_POLISH_ROUND_TURNS, DIALOGUE_POLISH_TOOLS, baseDialogueTexts, dialoguePolishHookEnabled, dialoguePolishPairs, dialoguePolishReportText, dialoguePolishRewriteGate, dialoguePolishRoundPrompt, dialoguePolishWanted, emptyMeaningTally, emptyPolishReport, isRunWrittenText, lintPolishLines, noteDialoguePolishCall, runWrittenDialogueLines, screenPolishEdits, type DialoguePolishPair, type DialoguePolishReport } from "../../src/ai/piAgent/dialoguePolishHook.ts";
import { knownSpeakerNames, liftDialogueSpeakerLabelsTool, parseSpeakerLabel, type SpeakerLabelOutcome } from "../../src/editor/dialogue/dialogueSpeakerLabel.ts";
import { dialogueGuardNames, resolveDialogueEditLine } from "../../src/editor/tools/dialogueTools.ts";
import { collectDialogueLines } from "../../src/editor/dialogue/dialogueIndex.ts";
import { readDialogueDesk } from "../../src/project/dialogueDesk.ts";
import { addPiAgentUsage, changedProjectKeys, PI_AGENT_DEFAULT_TIMEOUT_MS, PI_MAP_LOSS_DECLINED_PREFIX, piMapScopeGuard, restoreCheckpointProject, slimProjectForWire, snapshotProjectKeepingHeavy, slimDoneEvent, type PiAgentDoneEvent, type PiAgentEvent, type PiAgentRequest, type PiAgentUsage, type PiCheckpointHeavyKey } from "../../src/ai/piAgent/protocol.ts";
import { normalizePiThinkingLevel } from "../../src/ai/piAgent/thinkingLevel.ts";
import { antigravityToolEnumPayload } from "./ohMyPiToolEnums.ts";
import { searchWebWithCodex } from "./codexWebSearchRuntime.ts";
import { WEB_SEARCH_TOOL } from "../../src/editor/tools/webSearchTool.ts";
import { mergeConstructionLogs } from "../../src/editor/tools/constructionLog.ts";
import { setWorldmapBuilder } from "../../src/editor/worldmap/worldmapBuild.ts";
import { buildWorldmap } from "./worldmapBuild.mjs";
import type { GameEvent, GameMap, Project } from "../../src/project/types.ts";
import type { ToolContext, ToolResult } from "../../src/editor/tools/types.ts";
import { runTool } from '../../src/editor/tools/index.ts';
import { ITEM_ICON_AUTO_WALL_MS, ITEM_ICON_MAX_ATTEMPTS, ITEM_ICON_RUN_BUDGET, ITEM_ICON_TOOL, iconRecordOf, livePlaceholderIcons, prepareItemIconTargets } from '../../src/editor/tools/itemIconTools.ts';
import { drawItemIcons, itemIconSummary } from './piItemIcons.ts';
import { APPEARANCE_GENERATION_TOOL, linkActorsToAppearance, prepareOrCreateAppearanceGeneration } from '../../src/editor/tools/characterAppearanceTools.ts';
import { defaultDialogueExpressions, inferAppearanceArtStyle, projectUsesExpressionSets } from '../../src/editor/appearanceArtStyle.ts';
import { APPEARANCE_IMAGE_ASSET_HINT } from '../../src/editor/assistantPortraitPolicy.ts';
import { pointPairedFacesAtAppearance } from '../../src/editor/characterAppearanceGeneration.ts';
import { characterBrief, characterRoleOf } from '../../src/ai/characterFit.ts';
import { CHARACTER_MAKE_WALL_MS, characterMakeSummary, drawFaces, eventsWearing, facelessFitCharacters, facelessNewAppearances, makeCharacters, misfitCharacters } from './piCharacterMaking.ts';
import { runToolDefinition } from '../../src/editor/tools/toolRunner.ts';
import { prepareMapBackgroundGeneration } from '../../src/editor/tools/mapBackgroundGenerationTool.ts';
import { emptyTopRows } from '../../src/project/mapBackgroundVisibility.ts';
import { isEmptyAssistantReply, messagesHaveImages, stripImages } from '../../src/ai/piAgent/emptyReply.ts';
import { firstPromptImages, USER_IMAGES_ATTACHED_STATUS, USER_IMAGES_DROPPED_STATUS, USER_IMAGES_DROPPED_TEXT, userImagesPromptNote, type UserImageContent } from '../../src/ai/piAgent/userImages.ts';
import { mapTileSize } from '../../src/project/tileGeometry.ts';
import { composeVisiblePanorama } from '../../src/editor/mapPanoramaGeneration.ts';
import { prepareOpeningImageRequest, prepareOpeningLayerRequest } from '../../src/editor/tools/cinematicTools.ts';
import type { CinematicStillResult } from '../../src/editor/openingImageGeneration.ts';
import { runFfmpegHost, type FfmpegRequest } from './piFfmpegTool.ts';
import { activityThumbnail, generateBestStill, type StillCritique } from './openingStillCritic.ts';
import { localCliIdOf } from './localCliAgent/types.ts';
import { createLocalCliLoop, type LocalCliLoop } from './localCliAgent/localCliLoop.ts';
import { decideSessionResume, engineSessionReuseOn } from '../../src/ai/piAgent/sessionResume.ts';
import { recallEngineSession, rememberEngineSession } from './piEngineSessions.ts';
import { shrinkReferenceImage } from './referenceImageShrink.ts';
import { LOCAL_CLI_ADAPTERS, localCliBinary } from './localCliAgent/registry.ts';
import { animaticResourceIds } from '../../src/project/openingAnimatic.ts';
import { PiOpeningProduction, OPENING_ANIMATIC_AUTHORING_TOOLS, OPENING_PRODUCTION_PROMPT, requestsFullGameOpeningProduction, requestsOpeningProduction, openingImageProject } from '../../src/ai/piAgent/openingProduction.ts';

// 조수 도구는 이 Bun 일꾼 안에서 돈다 — 편집기 기본값(상대 /v1 fetch)은 여기서 닿지 않으므로 월드맵 빌드를 프로세스 안에서 부른다.
setWorldmapBuilder(buildWorldmap);

/**
 * 루프 운전기의 얼굴 — `@earendil-works/pi-agent-core` 의 Agent 와 로컬 CLI 루프(localCliAgent/localCliLoop.ts)가 같이 맞춘다.
 * 이 파일의 도구 표면·관문·체크포인트·완료 검사는 이 네 가지만 부른다. 그래서 두 엔진이 같은 코드로 돈다.
 */
interface PiLoopDriver {
  subscribe(listener: (event: { type: string; [key: string]: unknown }) => void): () => void;
  prompt(text: string, images?: UserImageContent[]): Promise<void>;
  steer(message: { role: "user"; content: { type: "text"; text: string }[]; timestamp: number }): void;
  abort(reason?: string): void;
}

/**
 * FIFO 공유/배타 도구 실행 관문.
 * `@earendil-works/pi-agent-core` 의 `toolExecution: "parallel"` 은 배치 전체를 병렬로 돌리고,
 * `executionMode: "sequential"` 은 배치 전체를 직렬화해 같은 턴의 병렬 검색(`web_search`)까지 막는다.
 * 이 관문은 연속된 shared 도구는 동시에 실행하고, exclusive 도구는 앞선 도구들이 끝날 때까지 기다린 뒤
 * 실행·체크포인트(발행) 끝까지 배타적으로 잡아 뒤따르는 읽기·쓰기를 FIFO 순서로 세운다.
 */
function createToolConcurrencyGate() {
  let activeShared = 0;
  let activeExclusive = false;
  const queue: Array<{ mode: "shared" | "exclusive"; grant: () => void }> = [];
  const drain = (): void => {
    while (queue.length > 0) {
      const head = queue[0]!;
      if (head.mode === "exclusive") {
        if (activeShared > 0 || activeExclusive) break;
        queue.shift();
        activeExclusive = true;
        head.grant();
        break;
      }
      if (activeExclusive) break;
      queue.shift();
      activeShared += 1;
      head.grant();
    }
  };
  const acquire = (mode: "shared" | "exclusive", signal?: AbortSignal): Promise<() => void> => {
    if (signal?.aborted) return Promise.reject(new Error("Operation aborted"));
    return new Promise((resolve, reject) => {
      let settled = false;
      const release = () => {
        if (mode === "exclusive") activeExclusive = false;
        else activeShared = Math.max(0, activeShared - 1);
        drain();
      };
      const entry = {
        mode,
        grant: () => {
          if (settled) { release(); return; }
          settled = true;
          signal?.removeEventListener("abort", onAbort);
          resolve(release);
        },
      };
      const onAbort = () => {
        if (settled) return;
        settled = true;
        const idx = queue.indexOf(entry);
        if (idx >= 0) queue.splice(idx, 1);
        drain();
        reject(new Error("Operation aborted"));
      };
      if (mode === "shared" && !activeExclusive && queue.length === 0) {
        settled = true;
        activeShared += 1;
        resolve(release);
        return;
      }
      if (mode === "exclusive" && !activeExclusive && activeShared === 0 && queue.length === 0) {
        settled = true;
        activeExclusive = true;
        resolve(release);
        return;
      }
      queue.push(entry);
      signal?.addEventListener("abort", onAbort, { once: true });
    });
  };
  return { acquire };
}

function makeAbortedAssistantMessage(model: unknown, reason: string) {
  const m = (model ?? {}) as { api?: string; provider?: string; id?: string };
  return {
    role: "assistant" as const,
    content: [] as unknown[],
    api: m.api ?? "openai-completions",
    provider: m.provider ?? "openai-codex",
    model: m.id ?? "unknown",
    usage: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0, totalTokens: 0, cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0, total: 0 } },
    stopReason: "aborted" as const,
    errorMessage: reason,
    timestamp: Date.now(),
  };
}

/**
 * `@earendil-works/pi-agent-core` 스트림 어댑터:
 * 1. 이미 중단된 signal 로 들어오면 호출을 보내지 않고 저장된 중단 사유(한국어)로 즉시 종료한다.
 * 2. 스트리밍 중 signal 이 중단되면 느린/스크립트 스트림을 기다리지 않고 저장된 사유로 즉시 종료한다.
 * 3. 테스트/호출자 주입 `customStreamFn` 에는 `context.tools`·`context.systemPrompt` 호환 필드를 함께 싣는다.
 */
function wrapAgentStreamFn(
  innerStreamFn: StreamFn,
  opts: { readonly customStreamFn: boolean; readonly getAbortReason: () => string | undefined },
): StreamFn {
  return (model, context, streamOptions) => {
    const signal = streamOptions?.signal;
    if (signal?.aborted) {
      const stream = createAssistantMessageEventStream();
      const message = makeAbortedAssistantMessage(model, opts.getAbortReason() ?? "Request was aborted");
      queueMicrotask(() => {
        stream.push({ type: "error", reason: "aborted", error: message } as never);
        stream.end(message as never);
      });
      return stream;
    }
    const callContext = opts.customStreamFn
      ? ({ ...context, tools: getCurrentTools(context.messages), systemPrompt: getCurrentSystemPrompt(context.messages) } as typeof context)
      : context;
    const innerOrPromise = innerStreamFn(model, callContext, streamOptions);
    if (!signal) return innerOrPromise;
    const out = createAssistantMessageEventStream();
    let finished = false;
    const finishAborted = () => {
      if (finished) return;
      finished = true;
      const message = makeAbortedAssistantMessage(model, opts.getAbortReason() ?? "Request was aborted");
      out.push({ type: "error", reason: "aborted", error: message } as never);
      out.end(message as never);
    };
    signal.addEventListener("abort", finishAborted, { once: true });
    void (async () => {
      try {
        const inner = await innerOrPromise;
        for await (const event of inner) {
          if (finished) break;
          if (event.type === "error") {
            finished = true;
            signal.removeEventListener("abort", finishAborted);
            const reason = signal.aborted ? opts.getAbortReason() : undefined;
            if (reason && event.error && typeof event.error === "object") {
              const patched = { ...event.error, stopReason: "aborted" as const, errorMessage: reason };
              out.push({ ...event, reason: "aborted", error: patched } as never);
              out.end(patched as never);
            } else {
              out.push(event as never);
              out.end((event.error ?? makeAbortedAssistantMessage(model, "Provider error")) as never);
            }
            return;
          }
          if (event.type === "done") {
            finished = true;
            signal.removeEventListener("abort", finishAborted);
            out.push(event as never);
            out.end(event.message as never);
            return;
          }
          out.push(event as never);
        }
        if (!finished) {
          finished = true;
          signal.removeEventListener("abort", finishAborted);
          const finalMessage = await inner.result();
          out.end(finalMessage as never);
        }
      } catch (error) {
        if (finished) return;
        finished = true;
        signal.removeEventListener("abort", finishAborted);
        const msg = signal.aborted
          ? (opts.getAbortReason() ?? "Request was aborted")
          : (error instanceof Error ? error.message : String(error));
        const message = {
          ...makeAbortedAssistantMessage(model, msg),
          stopReason: (signal.aborted ? "aborted" : "error") as "aborted" | "error",
        };
        out.push({ type: "error", reason: signal.aborted ? "aborted" : "error", error: message } as never);
        out.end(message as never);
      }
    })();
    return out;
  };
}

/** 글만 든 대화(리드 계획·검토)를 로컬 CLI 한 번짜리 글로 — 역할 머리표를 붙여 잇는다. */
function localCliPromptText(messages: readonly unknown[]): string {
  return messages.map((message) => {
    const m = message as { role?: string; content?: unknown };
    const body = typeof m.content === "string" ? m.content : Array.isArray(m.content) ? m.content.map((part) => String((part as { text?: string }).text ?? "")).join("\n") : "";
    return `[${m.role ?? "user"}]\n${body}`;
  }).join("\n\n");
}

/** 로컬 CLI 제공자(`local-cli:claude|codex|gemini`)의 한 번짜리 글 생성 — 내부 보조 호출(event_command_assist·도트 글)용. */
function localCliChat(cli: NonNullable<ReturnType<typeof localCliIdOf>>, model: string | undefined, onUsage?: (usage: { input: number; output: number; cacheRead: number; cacheWrite: number; calls: number }, costUsd?: number) => void, effort?: "low" | "medium" | "high") {
  return async (messages: readonly unknown[], signal?: AbortSignal): Promise<string> => {
    const images: { mimeType: string; data: string }[] = [];
    const text = messages.map((message) => {
      const m = message as { role?: string; content?: unknown };
      const body = typeof m.content === "string" ? m.content : Array.isArray(m.content) ? m.content.map((part) => {
        const p = part as { type?: string; text?: string; image_url?: { url?: string } | string };
        const url = typeof p.image_url === "string" ? p.image_url : p.image_url?.url;
        const match = p.type === "image_url" && typeof url === "string" ? /^data:(image\/[a-z+.-]+);base64,(.+)$/isu.exec(url) : null;
        if (match) { images.push({ mimeType: match[1]!, data: match[2]! }); return `[그림 ${images.length}]`; }
        return p.text ?? "";
      }).join("\n") : "";
      return `[${m.role ?? "user"}]\n${body}`;
    }).join("\n\n");
    return LOCAL_CLI_ADAPTERS[cli].complete(text, { binary: localCliBinary(cli), ...(model ? { model } : {}), ...(effort ? { effort } : {}), ...(signal ? { signal } : {}), ...(images.length ? { images } : {}), ...(onUsage ? { onUsage } : {}) });
  };
}

export interface RunPiAgentOptions {
  /** Trusted request requirements for direct-authoring observations; no layout coordinates. */
  readonly interiorRequirements?: Record<string, InteriorRequirements>;
  readonly onCheckpoint?: (checkpoint: PiProjectCheckpoint, signal?: AbortSignal) => Promise<Project | void>;
  readonly apiKey?: string;
  readonly providerApiKeys?: Record<string, string | undefined>;
  readonly onEvent?: (event: PiAgentEvent) => void;
  /**
   * 레지스트리 툴 호출 하나의 전체 기록(인자·결과 원본). `tool_end` 이벤트의 결과는 활동 로그용으로 잘려 있다 —
   * 헤드리스 녹화(scripts/qa-game)가 재생에 쓸 원본은 여기서만 나온다. 관찰 전용: 실행을 바꾸지 않는다.
   */
  readonly onToolCall?: (record: PiToolCallRecord) => void;
  readonly signal?: AbortSignal;
  /** 전체 실행 상한(ms). 기본 PI_AGENT_DEFAULT_TIMEOUT_MS(3000초). */
  readonly timeoutMs?: number;
  /** 역할별 툴 범위. 레지스트리 선택에 더해 팀 런타임의 커스텀 툴(assign_map_agent 등)을 붙인다. */
  readonly readOnlyTools?: boolean;
  /**
   * 웹 검색 전용 Codex access 토큰. 조수 제공자가 Antigravity 여도 검색은 Codex 백엔드가 하므로
   * 제공자 키와 **별개로** 해결해 넘긴다(없으면 툴이 "Codex 로그인 필요" 로 정직하게 실패한다).
   */
  readonly codexApiKey?: string;
  /** latestBase: 편집기가 마지막으로 적용한 체크포인트(워커의 accepted). 주면 그와 같은 타일셋·키는 줄에서 빼고 편집기가 그 적용본에서 되붙인다. */
  readonly renderToolImage?: (project: Project, toolName: string, data: unknown, signal?: AbortSignal, latestBase?: Project) => Promise<string>;
  /** 실제 프레임을 그린 뒤 재는 수치(팔레트 수·자막 대비·움직이는 화소 비율)를 모델에게 한글로 돌려준다. */
  readonly measureToolRender?: (project: Project, toolName: string, data: unknown, signal?: AbortSignal) => Promise<string | null>;
  readonly generateOpeningImage?: (project: Project, args: Record<string, unknown>, signal?: AbortSignal) => Promise<CinematicStillResult>;
  /**
   * Headless runners only: a model object resolved outside the bundled catalog (e.g. a provider from the user's local
   * ~/.omp/agent/models.yml, scripts/qa/beodeul-assistant-run.mts). Absent = the exact catalog resolution below.
   */
  readonly model?: ReturnType<typeof resolveOhMyPiModel>;
  readonly toolNames?: readonly string[];
  readonly extraTools?: readonly PiToolShape[];
  /**
   * 읽기만 하는 실행이 볼 최신 공유 사본(팀장). 주면 레지스트리 도구를 부를 때마다 ctx.project 를 이것으로 바꾼다 —
   * 쓰기 도구가 있는 실행에는 주지 않는다(자기 변경을 덮는다).
   */
  readonly liveProject?: () => Project;
  /** 모델 스트림 대체 — 테스트가 네트워크 없이 진짜 Agent 루프를 돌릴 때 쓰는 시임. */
  readonly streamFn?: StreamFn;
  /** Team mailbox notifications, delivered through the core steering queue at a tool boundary. */
  readonly subscribeTeamMessages?: (notify: () => void) => () => void;
  /**
   * 조수 v2(scripts/lib/assistantV2Runtime.ts) — 도구 목록을 v2 동사로 바꾸고 v1 의 낱말별 지시·완료 검사·배치 권고를 끈다.
   * 동사는 이 실행의 ctx 위에서 결정론 빌더를 부르고, 체크포인트·시공 재생·사용량 집계는 v1 과 같은 길로 간다. 없으면 v1 그대로다.
   */
  readonly v2?: PiAssistantV2Hooks;
}

export type { PiAssistantV2Env, PiAssistantV2Hooks } from "../../src/ai/v2/shared/env.ts";
import type { PiAssistantV2Env, PiAssistantV2Hooks } from "../../src/ai/v2/shared/env.ts";
import { trimContext } from "../../src/ai/v2/loop/contextTrim.ts";

/** public/ 아래 정적 그림을 data URL 로 — 저장소 public/ 먼저, 빌드 dist/ 다음. 경로 밖으로 나가는 이름은 거절. */
export async function readPublicAssetDataUrl(path: string): Promise<string | undefined> {
  const rel = normalize(path).replace(/^([/\\])+/u, "");
  if (rel.startsWith("..") || !/\.png$/iu.test(rel)) return undefined;
  const repo = fileURLToPath(new URL("../../", import.meta.url));
  for (const root of [join(repo, "public"), join(repo, "dist"), join(process.cwd(), "public"), join(process.cwd(), "dist")]) {
    try { return `data:image/png;base64,${(await readFile(join(root, rel))).toString("base64")}`; } catch { /* 다음 뿌리 */ }
  }
  return undefined;
}

/** PNG data URL 여러 장을 1배 그대로 한 장에 — 폭 1024 안에서 줄바꿈, 칸 사이 8px 어두운 틈. */
export async function combinePngDataUrls(urls: readonly string[]): Promise<string | undefined> {
  const { PNG } = await import("pngjs");
  const pics = urls.map((u) => PNG.sync.read(Buffer.from(u.slice(u.indexOf(",") + 1), "base64")));
  if (!pics.length) return undefined;
  const GAP = 8, MAX = Math.max(1024, ...pics.map((p) => p.width));
  const at: { x: number; y: number }[] = [];
  let x = 0, y = 0, rowH = 0, W = 0;
  for (const p of pics) {
    if (x > 0 && x + p.width > MAX) { x = 0; y += rowH + GAP; rowH = 0; }
    at.push({ x, y }); x += p.width + GAP; rowH = Math.max(rowH, p.height); W = Math.max(W, x - GAP);
  }
  const H = y + rowH;
  const out = new PNG({ width: W, height: H });
  for (let i = 0; i < out.data.length; i += 4) { out.data[i] = 24; out.data[i + 1] = 24; out.data[i + 2] = 28; out.data[i + 3] = 255; }
  pics.forEach((p, k) => PNG.bitblt(p, out, 0, 0, p.width, p.height, at[k]!.x, at[k]!.y));
  return `data:image/png;base64,${PNG.sync.write(out).toString("base64")}`;
}

const DEFAULT_MAX_TURNS = 200;
const DEFAULT_TIMEOUT_MS = PI_AGENT_DEFAULT_TIMEOUT_MS;
/** 제공자 끊김 뒤 이어 가기 전 대기(시도마다 곱). 끊김 직후 같은 엔드포인트를 바로 두드리면 또 끊기기 쉽다. */
const PROVIDER_RETRY_DELAY_MS = 1500;

/** 읽기 전용 실행에 덧붙이는 한 줄. 강제는 툴 목록이 하고(쓰기 툴 미제공), 이 문장은 이유를 말한다. */
const READ_ONLY_INSTRUCTION =
  "이번 실행은 읽기 전용이다. 쓰기 도구가 제공되지 않는다. 조회한 사실과 근거만 보고하고, 고칠 거리는 문장으로만 제안한다.";

/**
 * 레지스트리의 `web_search` 를 실제 네트워크 실행으로 갈아 끼우는 실행 셰이프.
 *
 * 왜 오버라이드인가: 레지스트리 툴은 **순수 함수**여야 한다(types.ts 머리말 — 브라우저 전역 접근 금지).
 * 그래서 레지스트리 쪽 `run` 은 `status:"ui-required"` 핸드오프만 만들고, 진짜 검색은 자격을 아는
 * 서버 경계가 한다 — `generate_image_asset` 이 `imageAssetGeneration` 을 거치는 것과 같은 분업이다.
 * 여기는 Bun 워커라 Codex 자격과 fetch 가 있고, 자격은 절대 브라우저로 나가지 않는다.
 */
function createWebSearchTool(options: {
  readonly codexApiKey?: string;
  readonly onCall?: (record: PiToolCallRecord) => void;
}): PiToolShape {
  return {
    name: WEB_SEARCH_TOOL,
    label: "웹 검색",
    concurrency: "shared",
    description: [
      "인터넷을 검색해 최신 사실과 출처 URL을 가져온다.",
      "학습 시점 이후의 정보(최신 버전·릴리스·요금·뉴스·현행 표준)나 실존 작품의 구체 사실이 필요할 때 쓴다.",
      "프로젝트 안의 사실(맵·이벤트·DB·위키)은 이 툴이 아니라 프로젝트 조회 툴로 읽는다.",
      "검색은 프로젝트를 바꾸지 않는다. 답을 사용자에게 전할 때는 근거 URL을 함께 밝힌다.",
    ].join(" "),
    parameters: {
      type: "object",
      additionalProperties: false,
      required: ["query"],
      properties: {
        query: {
          type: "string",
          minLength: 2,
          maxLength: 400,
          description: "찾을 내용을 한 문장이나 검색어로.",
        },
      },
    },
    async execute(toolCallId, params, signal) {
      const args = params && typeof params === "object" ? (params as Record<string, unknown>) : {};
      const outcome = await searchWebWithCodex(args.query, { apiKey: options.codexApiKey }, signal);
      if (!outcome.ok) {
        options.onCall?.({
          toolCallId, name: WEB_SEARCH_TOOL, args,
          result: { ok: false, summary: outcome.answer, issues: [{ severity: "error", code: outcome.code ?? "web-search-failed", message: outcome.answer }] },
        });
        // 어댑터와 같은 규약 — 실패는 throw 로 나가고 본문에 issues 가 실린다.
        throw new Error(JSON.stringify({
          ok: false,
          summary: outcome.answer,
          issues: [{ severity: "error", code: outcome.code ?? "web-search-failed", message: outcome.answer }],
        }));
      }
      const summary = `웹 검색 결과 ${outcome.sources.length}개 출처`;
      options.onCall?.({
        toolCallId, name: WEB_SEARCH_TOOL, args,
        result: { ok: true, summary, data: { queries: outcome.queries, sources: outcome.sources } },
      });
      return {
        content: [{
          type: "text",
          text: JSON.stringify({
            ok: true,
            summary,
            answer: outcome.answer,
            queries: outcome.queries,
            sources: outcome.sources,
            hint: "답을 사용자에게 전할 때 근거 URL을 함께 밝히고, 검색 결과를 프로젝트 사실처럼 단정하지 마라.",
          }),
        }],
        details: { queries: outcome.queries, sources: outcome.sources },
      };
    },
  };
}

/** Shared exact model resolution for Pi and completion requests. */
export const resolvePiModel = resolveOhMyPiModel;

/** pi-agent-core 가 실패한 도구 결과에 싣는 첫 텍스트(인자 검증 오류·throw 메시지). */
/**
 * 맵 한 영역을 그림으로 — show_map_region 을 읽기로 돌려 그 결과(칸 배열 포함)를 렌더러에 넘긴다.
 * 렌더러(toolImageRenderer.renderPiMapImage)는 칸 배열을 받는다. 좌표만 넘기면 「map-rendering-unavailable: invalid region」으로 거절한다 —
 * 1배 확인 루프(#3258)에서 고친 것과 같은 실패가 컷신 검토·inspect_interior_layout 그림에도 남아 있었다(2026-10-22).
 */
/** 애니메틱 샷 하나가 쓰는 그림 id(찍을 때 실을 것만). */
function animaticResourceIdsFor(project: Project, shotId: string): string[] {
  const scene = project.system.opening?.scenes.find((entry) => entry.id === shotId);
  if (!scene || scene.kind !== "animatic") return [];
  return animaticResourceIds(scene.composition);
}
/** CLI 문맥 한도로 멈춘 뒤 빈 세션에서 이어 할 첫 글 — 앞 대화가 없으니 요청을 다시 싣는다(J79). */
function cliContextResumePrompt(task: string): string {
  return [
    "[이어 하기] 앞 차례가 CLI 문맥 한도로 끊겨 대화 기록을 비웠다. 지은 것은 프로젝트에 남아 있다 — 먼저 inspect 로 지금 상태를 읽고, 아래 글에서 남은 일만 이어 한다. 이미 한 일을 다시 하지 않는다. 큰 결과(그림 여러 장·긴 이벤트)는 필요한 것만 읽는다.",
    "",
    "[이번 차례에 받은 글]",
    task.length > 6000 ? `${task.slice(0, 6000)}…` : task,
  ].join("\n");
}

export async function renderMapRegionImage(project: Project, region: { mapId: string; x: number; y: number; w: number; h: number },
  renderToolImage: NonNullable<RunPiAgentOptions["renderToolImage"]>, signal?: AbortSignal): Promise<string> {
  const copy = cloneProjectSharingSharedDictionaries(project);
  const shown = runTool({ project: copy, assistantRun: false }, "show_map_region", region, { dryRun: true });
  if (!shown.ok) throw new Error(shown.summary);
  return renderToolImage(copy, "show_map_region", shown.data, signal);
}

function toolErrorText(result: unknown): string {
  const content = (result as { content?: unknown } | undefined)?.content;
  if (!Array.isArray(content)) return "";
  const part = content.find((entry): entry is { type: "text"; text: string } => !!entry && typeof entry === "object" && (entry as { type?: unknown }).type === "text" && typeof (entry as { text?: unknown }).text === "string");
  return part ? trimText(part.text.trim(), 300) : "";
}

function withErrorDetail(summary: string, detail: string): string {
  return detail ? `${summary}: ${detail}` : summary;
}

function trimText(value: unknown, max: number): string {
  const text = typeof value === "string" ? value : JSON.stringify(value) ?? "";
  return text.length > max ? `${text.slice(0, max)}…` : text;
}

/** 몬스터 자산이 막힌 프로젝트의 게임 시스템 저작 지침 — 몬스터 수집 낱말(configure_monster_system·gen1·collector·도감·배지)을 싣지 않는다. */
const GAME_SYSTEM_PROMPT_GENERIC = '[게임 시스템 저작] read_game_systems로 실제 전투 규칙·파티·ESC 항목·지도·음악을 함께 확인한다. configure_field_menu로 실제 기능 ID를 설정한다. 매입가는 sellPriceOverrides를 읽고 set_sell_prices로 명시한다. 0G는 실제 0G 매입이므로 가격표를 추측하지 않는다. 존재하지 않는 기능을 이름만 붙여서 구현했다고 하지 않는다. 마지막 설정 뒤 review_game_systems로 불일치를 확인한다. 설정/모델 검토는 출하 플레이·저장 검증과 구분한다.';

function withStreamStallWatch(
  innerStreamFn: StreamFn,
  deadlinesFor: (model: unknown) => { readonly firstEventMs?: number; readonly idleMs?: number },
): StreamFn {
  return (model, context, options) => {
    const { firstEventMs, idleMs } = deadlinesFor(model);
    if ((!firstEventMs || firstEventMs <= 0) && (!idleMs || idleMs <= 0)) {
      return innerStreamFn(model, context, options);
    }
    const attemptAbort = new AbortController();
    const callerSignal = options?.signal;
    const combinedSignal = callerSignal ? AbortSignal.any([callerSignal, attemptAbort.signal]) : attemptAbort.signal;
    const out = createAssistantMessageEventStream();
    let settled = false;
    let firstTimer: ReturnType<typeof setTimeout> | undefined;
    let idleTimer: ReturnType<typeof setTimeout> | undefined;
    const clearTimers = () => {
      if (firstTimer !== undefined) { clearTimeout(firstTimer); firstTimer = undefined; }
      if (idleTimer !== undefined) { clearTimeout(idleTimer); idleTimer = undefined; }
    };
    const triggerStall = (reasonText: string) => {
      if (settled) return;
      settled = true;
      clearTimers();
      attemptAbort.abort(new Error(reasonText));
      const message = {
        ...makeAbortedAssistantMessage(model, reasonText),
        stopReason: "error" as const,
      };
      out.push({ type: "error", reason: "error", error: message } as never);
      out.end(message as never);
    };
    const armIdle = () => {
      if (idleTimer !== undefined) { clearTimeout(idleTimer); idleTimer = undefined; }
      if (!settled && idleMs && idleMs > 0) {
        idleTimer = setTimeout(() => triggerStall("stream stalled while waiting for the next event"), idleMs);
      }
    };
    if (firstEventMs && firstEventMs > 0) {
      firstTimer = setTimeout(() => triggerStall("stream timed out while waiting for the first event"), firstEventMs);
    }
    const onCallerAbort = () => { clearTimers(); };
    callerSignal?.addEventListener("abort", onCallerAbort, { once: true });
    void (async () => {
      try {
        const inner = await innerStreamFn(model, context, { ...options, signal: combinedSignal });
        let sawEvent = false;
        for await (const event of inner) {
          if (settled) break;
          if (!sawEvent) {
            sawEvent = true;
            if (firstTimer !== undefined) { clearTimeout(firstTimer); firstTimer = undefined; }
          }
          if (event.type === "done" || event.type === "error") {
            settled = true;
            clearTimers();
            out.push(event as never);
            out.end((event.type === "done" ? event.message : (event.error ?? makeAbortedAssistantMessage(model, "Provider error"))) as never);
            return;
          }
          armIdle();
          out.push(event as never);
        }
        if (!settled) {
          settled = true;
          clearTimers();
          out.end((await inner.result()) as never);
        }
      } catch (error) {
        if (settled) return;
        settled = true;
        clearTimers();
        const isClientAbort = Boolean(callerSignal?.aborted);
        const msg = error instanceof Error ? error.message : String(error);
        const message = {
          ...makeAbortedAssistantMessage(model, msg),
          stopReason: (isClientAbort ? "aborted" : "error") as "aborted" | "error",
        };
        out.push({ type: "error", reason: isClientAbort ? "aborted" : "error", error: message } as never);
        out.end(message as never);
      } finally {
        clearTimers();
        callerSignal?.removeEventListener("abort", onCallerAbort);
      }
    })();
    return out;
  };
}

function piProviderStream(provider: string, referenceGate: PiTilesetReferenceGate, stallLimits = modelStallLimits()): StreamFn {
  const stallEnvSet = process.env.OPRN_MODEL_FIRST_EVENT_TIMEOUT_MS !== undefined || process.env.OPRN_MODEL_IDLE_TIMEOUT_MS !== undefined;
  const resolveDeadlines = (current: { readonly firstEventMs?: number; readonly idleMs?: number }) => {
    const capped = withModelStallLimits({}, current, stallLimits);
    return { firstEventMs: capped.streamFirstEventTimeoutMs, idleMs: capped.streamIdleTimeoutMs };
  };
  if (provider === "openai-codex") {
    const base: StreamFn = ((model, context, options) => streamSimple(model, context, {
      ...options,
      transport: "sse",
      headers: { ...(options?.headers ?? {}), version: getCodexClientVersion() },
      fetch: codexVersionFetch((options as { fetch?: typeof fetch } | undefined)?.fetch ?? fetch),
    } as never)) as StreamFn;
    return stallEnvSet ? withStreamStallWatch(base, () => resolveDeadlines({})) : base;
  }
  if (isOpenAiCompatProviderId(provider)) {
    const base: StreamFn = (async (model, context, options) => {
      const shaped = shapeOpenAiCompatCall(provider, model, { ...options });
      if (typeof (shaped.model as { baseUrl?: unknown }).baseUrl === "string") {
        await assertSafeOpenAiCompatUrl((shaped.model as { baseUrl: string }).baseUrl);
      }
      return streamSimple(shaped.model as typeof model, context, {
        ...shaped.options,
        fetch: guardedOpenAiCompatFetch((options as { fetch?: typeof fetch } | undefined)?.fetch ?? fetch, () => referenceGate.omitPayloadImages()),
      } as never);
    }) as StreamFn;
    return withStreamStallWatch(base, () => resolveDeadlines(openAiCompatStreamDeadlines(provider)));
  }
  if (stallEnvSet) {
    return withStreamStallWatch(streamSimple as unknown as StreamFn, () => resolveDeadlines({}));
  }
  return streamSimple as unknown as StreamFn;
}

type RegionRect = { readonly x: number; readonly y: number; readonly w: number; readonly h: number };

function eventInsideRect(event: GameEvent, rect: RegionRect): boolean {
  return Number.isSafeInteger(event.x) && Number.isSafeInteger(event.y)
    && event.x >= rect.x && event.x < rect.x + rect.w && event.y >= rect.y && event.y < rect.y + rect.h;
}

/** Hide a new in-rect event, and later edits of events added in this turn, from the immediate mapRegion check. */
function baselineWithPlacedEvents(original: Project, before: Project, after: Project, mapId: string, rect: RegionRect): Project {
  const originalIds = new Set((original.maps[mapId]?.events ?? []).map(event => event.id));
  const beforeEvents = before.maps[mapId]?.events;
  const afterEvents = after.maps[mapId]?.events;
  const map = before.maps[mapId];
  if (!beforeEvents || !afterEvents || !map) return before;
  const beforeById = new Map(beforeEvents.map(event => [event.id, event]));
  const afterById = new Map(afterEvents.map(event => [event.id, event]));
  if (beforeById.size !== beforeEvents.length || afterById.size !== afterEvents.length) return before;
  for (const event of beforeEvents) {
    const next = afterById.get(event.id);
    if (originalIds.has(event.id)) {
      if (!next || !jsonEqual(event, next)) return before;
    } else if (!next) return before;
  }
  const originalOrder = (events: readonly GameEvent[]) => events.filter(event => originalIds.has(event.id)).map(event => event.id).join("\0");
  if (originalOrder(beforeEvents) !== originalOrder(afterEvents)) return before;
  if (afterEvents.some(event => !beforeById.has(event.id) && (originalIds.has(event.id) || !eventInsideRect(event, rect)))) return before;
  return { ...before, maps: { ...before.maps, [mapId]: { ...map, events: afterEvents.slice() } } };
}

function newEventsInRect(before: Project, after: Project, mapId: string, rect: RegionRect): GameEvent[] {
  const seen = new Set(before.maps[mapId]?.events.map(event => event.id));
  return (after.maps[mapId]?.events ?? []).filter(event => !seen.has(event.id) && eventInsideRect(event, rect));
}

function rememberPlacedEvents(baseline: Project, mapId: string, events: readonly GameEvent[]): Project {
  const map = baseline.maps[mapId];
  const seen = new Set(map.events.map(event => event.id));
  const added = events.filter(event => !seen.has(event.id));
  if (!added.length) return baseline;
  return { ...baseline, maps: { ...baseline.maps, [mapId]: {
    ...map, events: [...map.events, ...added.map(event => structuredClone(event))],
  } } };
}

/** The capsule uses the same Pi engines with a fixed catalog and a private draft. */
async function runPiSmallTask(request: PiAgentRequest, scope: NonNullable<PiAgentRequest["smallTask"]>, options: RunPiAgentOptions): Promise<PiAgentDoneEvent> {
  const started = Date.now();
  const { target, maxToolCalls, selection, draftSource } = scope;
  const base = request.project;
  const ctx: SmallTaskToolContext = {
    project: base, assistantRun: true, smallTaskTarget: target, smallTaskSelection: selection, smallTaskDraftSource: draftSource,
    ...(target.kind === "map" ? { smallTaskCommonEvents: { initialIds: new Set(base.commonEvents.map(event => event.id)) } } : {}),
    ...(target.kind === "dbEntry" ? {} : { currentMapId: target.mapId }),
  };
  const cli = localCliIdOf(request.provider);
  const model = cli ? undefined : options.model ?? resolvePiModel(request.provider, request.model);
  const keyForRun = () => options.providerApiKeys?.[request.provider] ?? options.apiKey;
  const regionScope = target.kind === "map" && selection?.rect
    ? { kind: "mapRegion", mapId: target.mapId, rect: selection.rect } as const : undefined;
  let regionBaseline = base;
  const systemPrompt = `선택한 대상의 작은 편집 하나를 맡는다. 먼저 현재 값을 읽고 요청한 것만 도구로 고친다. 기존 내용을 보존한다. list_small_task_primitives에서 맞는 동작을 찾으면 그 동작을 쓴다. 명령 줄을 고치기 전에는 get_event에서 includeCommandHashes를 켜고 줄 위치와 해시를 확인한다. 대상: ${JSON.stringify(target)}`
    + (regionScope ? ` 타일을 바꿀 수 있는 선택 영역: ${JSON.stringify(regionScope.rect)}` : "");
  const controller = new AbortController();
  const signal = options.signal ? AbortSignal.any([controller.signal, options.signal]) : controller.signal;
  const toolNames = smallTaskTools(target);
  const referenceGate = new PiTilesetReferenceGate();
  referenceGate.evidence.shrinkImage = shrinkReferenceImage;
  const onPayload = (payload: unknown) => {
    referenceGate.payload(payload);
    return payload;
  };
  let toolCalls = 0;
  let toolErrors = 0;
  let turns = 0;
  let failure: string | undefined;
  let primitiveRefusal: string | undefined;
  const refuse = (message: string): undefined => {
    failure ??= message;
    controller.abort();
    return undefined;
  };
  const readOnly = request.readOnly || options.readOnlyTools;
  const registryTools = createPiToolset(ctx, {
    toolNames, readOnly,
    referenceGate,
    eventAssistChat: async (_config, chat) => {
      if (cli) return { message: { role: "assistant", content: await localCliChat(cli, request.model)(chat.messages, signal) }, finishReason: "stop" };
      const { completion } = await completeProvider(request.provider, {
        model: model?.id, max_tokens: 8192, messages: chat.messages,
      }, { apiKey: keyForRun(), signal });
      const choice = completion.choices[0];
      return { message: { role: "assistant", content: choice?.message.content ?? "" }, finishReason: choice?.finish_reason ?? null };
    },
  });
  const primitiveTools = SMALL_TASK_PRIMITIVE_TOOLS.filter(tool => toolNames.includes(tool.name)
    && (!readOnly || tool.name !== APPLY_SMALL_TASK_PRIMITIVE)).map((tool): PiToolShape => ({
    ...tool,
    label: tool.name,
    async execute(_id, params) {
      const args = params as Record<string, unknown>;
      let result: Awaited<ReturnType<typeof runSmallTaskPrimitiveTool>>;
      try {
        result = await runSmallTaskPrimitiveTool(ctx, tool.name, args);
      } catch (error) {
        if (error instanceof PrimitiveError) primitiveRefusal = error.message;
        throw error;
      }
      return { content: [{ type: "text", text: JSON.stringify(result) }] };
    },
  }));
  const tools = [...registryTools, ...primitiveTools].map(tool => ({
    ...tool,
    concurrency: "exclusive" as const,
    async execute(id: string, params: unknown, toolSignal?: AbortSignal) {
      signal.throwIfAborted();
      if (++toolCalls > maxToolCalls) throw new Error("한 번에 할 수 있는 작업 수를 넘었어요.");
      const raw = params as Record<string, unknown>;
      const args = isSmallTaskPrimitiveTool(tool.name) ? raw : normalizeToolArgs(tool.name, tool.name === "find_events" && target.kind === "map" && raw.mapId === undefined
        ? { ...raw, mapId: target.mapId } : raw);
      const refusal = smallTaskRefusal(target, tool.name, args);
      if (refusal) {
        refuse(refusal);
        throw new Error(refusal);
      }
      const before = ctx.project;
      const primitiveId = tool.name === APPLY_SMALL_TASK_PRIMITIVE && typeof args.id === "string" ? args.id : undefined;
      const primitive = primitiveId
        ? (await import("../../src/editor/smallTask/primitives/registry.ts")).getPrimitive(primitiveId)
        : undefined;
      if (primitive?.referenceGateTool && target.kind === "map") {
        const referencePurpose = (args.args as { referencePurpose?: unknown } | undefined)?.referencePurpose;
        const gate = referenceGate.beforeWrite(ctx.project, primitive.referenceGateTool, {
          mapId: target.mapId, referencePurpose,
        });
        if (gate) throw new Error(formatPiToolFailure(gate));
      }
      const response = await tool.execute(id, args, toolSignal ?? signal);
      if (regionScope && ctx.project !== before) {
        if (primitive?.reviseRegionBaseline) {
          regionBaseline = primitive.reviseRegionBaseline(regionBaseline, ctx.project, before, regionScope.mapId);
        } else {
          const { mapId, rect } = regionScope;
          const additions = newEventsInRect(before, ctx.project, mapId, rect);
          const checkBefore = baselineWithPlacedEvents(base, before, ctx.project, mapId, rect);
          const result = checkSmallTaskScope(checkBefore, ctx.project, regionScope, draftSource);
          if (!result.ok) {
            ctx.project = before;
            refuse(result.reason);
            throw new Error(result.reason);
          }
          if (additions.length) regionBaseline = rememberPlacedEvents(regionBaseline, mapId, additions);
        }
      }
      return response;
    },
  }));
  const resolveFallbackTool = () => refuse(SMALL_TASK_SCOPE_REFUSAL);
  const effort = request.thinkingLevel;
  const local = cli ? await createLocalCliLoop({
    cli, model: request.model, signal, systemPrompt: [systemPrompt], tools, resolveFallbackTool,
    effort: effort === "low" || effort === "medium" || effort === "high" ? effort : undefined,
    webSearch: false,
    onPayload,
  }) : undefined;
  let smallTaskContext: { tools?: PiToolShape[] } | null = null;
  const agent: PiLoopDriver = local ?? new Agent({
    initialState: {
      model: model as never, systemPrompt, tools: tools as never,
      thinkingLevel: (normalizePiThinkingLevel(request.provider, effort) ?? "off") as Effort,
    },
    toolExecution: "sequential",
    getApiKey: keyForRun,
    streamFn: wrapAgentStreamFn(options.streamFn ?? piProviderStream(request.provider, referenceGate), {
      customStreamFn: Boolean(options.streamFn),
      getAbortReason: () => failure,
    }),
    onPayload,
    finishTurn: (_turn, sig) => (sig?.aborted || failure ? { action: "end" } : undefined),
    prepareRequest: ({ context }) => { smallTaskContext = context as { tools?: PiToolShape[] }; return undefined; },
    prepareNextTurnWithContext: (turn) => ({ context: { ...turn.context, tools: [...tools] as never } }),
  }) as unknown as PiLoopDriver;
  const abort = () => agent.abort(failure ?? "Request was aborted");
  const unsubscribe = agent.subscribe(event => {
    if (event.type === "turn_start") turns++;
    if (event.type === "message_end") {
      const msg = event.message as { role?: string; content?: { type?: string; name?: string }[] } | undefined;
      if (msg?.role === "assistant" && Array.isArray(msg.content)) {
        const known = smallTaskContext?.tools ?? tools;
        for (const block of msg.content) {
          if (block?.type === "toolCall" && typeof block.name === "string" && !known.some(t => t.name === block.name)) {
            resolveFallbackTool();
            return;
          }
        }
      }
    }
    if (event.type === "tool_execution_end" && event.isError) {
      toolErrors++;
      const result = event.result as PiToolExecResult | undefined;
      refuse(result?.content.find(part => part.type === "text")?.text ?? "작은 일 도구 실행 실패");
    }
    if (event.type === "message_end") {
      const message = event.message as { role?: string; stopReason?: string; errorMessage?: string } | undefined;
      if (message?.role !== "assistant") return;
      const success = (message.stopReason === "stop" || message.stopReason === "toolUse") && !message.errorMessage && !signal.aborted;
      referenceGate.complete(success);
      if (!success && !signal.aborted) refuse(message.errorMessage ?? `Provider completion ${message.stopReason}`);
    }
  });
  signal.addEventListener("abort", abort, { once: true });
  const timeout = setTimeout(() => refuse("작은 일 요청 시간 초과"), options.timeoutMs ?? PI_AGENT_DEFAULT_TIMEOUT_MS);
  try {
    signal.throwIfAborted();
    await agent.prompt(request.task);
  } catch (error) {
    // The engine may reject its promise after a host refusal or cancellation.
    if (!failure) throw error;
  } finally {
    clearTimeout(timeout);
    signal.removeEventListener("abort", abort);
    unsubscribe();
    await local?.dispose();
  }
  options.signal?.throwIfAborted();
  if (!failure && regionScope && ctx.project !== base) {
    const result = checkSmallTaskScope(regionBaseline, ctx.project, regionScope, draftSource);
    if (!result.ok) failure = result.reason;
  }
  const project = failure ? base : ctx.project;
  const done: PiAgentDoneEvent = {
    type: "done", smallTask: true, project, changedKeys: changedProjectKeys(base, project),
    ...(failure ? { stoppedEarly: failure, ...(failure === primitiveRefusal ? { smallTaskPrimitiveRefused: true } : {}) } : {}),
    stats: { ms: Date.now() - started, turns, toolCalls, toolErrors },
  };
  options.onEvent?.(slimDoneEvent(done, base));
  return done;
}

export async function runPiAgent(request: PiAgentRequest, options: RunPiAgentOptions = {}): Promise<PiAgentDoneEvent> {
  const setupTimer = piTimer("worker runPiAgent setup");
  // Workers do not run browser boot; load the same host-wide region catalog for AI tools.
  const { preparePiWorkerSharedContent } = await import('./piWorkerSharedContent');
  await preparePiWorkerSharedContent();
  if (request.smallTask && request.leadOrchestrator !== true) return runPiSmallTask(request, request.smallTask, options);
  const isLeadOrchestrator = request.leadOrchestrator === true;
  const isReadOnly = request.readOnly === true || options.readOnlyTools === true || isLeadOrchestrator;
  setupTimer.mark("sharedCatalogs");
  const emit = (event: PiAgentEvent) => options.onEvent?.({ ...event, at: event.at ?? Date.now() });
  const workerKeyFor = (provider: string) => options.providerApiKeys?.[provider] ?? (provider === request.provider ? options.apiKey : undefined);
  // 로컬 CLI 엔진: LLM 루프는 사용자의 CLI 가 돈다. 우리는 키를 쥐지 않는다(내부 보조 글 생성도 같은 CLI 로).
  const localCli = localCliIdOf(request.provider);
  if (!isLeadOrchestrator) {
    // 워커에는 브라우저 fetch 경로가 없다 — 컷신 배우/배경 그림도 오프닝 그림과 같은 이미지 경로로 만든다("fetch() URL is invalid" 실측).
    // «/assets/…» 번들 그림(캐릭터셋 걷기 프레임)도 워커에는 fetch 가 없어 저장소 public/ 에서 읽는다.
    setCutsceneAssetFetcher(async url => `data:image/png;base64,${readBundledAsset(joinBundledAsset(process.cwd(), 'public', url.replace(/^\/+/u, '').split('?')[0]!)).toString('base64')}`);
    setCutsceneArtGenerator(createWorkerImageGenerator(request, workerKeyFor));
    // 도트(컷신 style:game 소품·아이콘·generate_pixel_art)는 이미지 모델이 아니라 도트 저작 모델(텍스트)이 찍는다.
    setDotTextChat(localCli && !request.pixelModel
      ? async (messages, signal) => ({ text: await localCliChat(localCli, request.model)(messages, signal), model: request.model ?? "", provider: request.provider })
      : createWorkerDotTextChat(request, workerKeyFor));
  }
  const base = request.project;
  const lockRegion = isLeadOrchestrator ? null : mapRunRegion(request);
  const turnStartMapIds = lockRegion ? new Set(Object.keys(base.maps)) : undefined;
  // 지금 보는 맵·승인 계열은 실행기의 칩셋 계열 검사와 create_map 기본 칩셋이 읽는다(ToolContext 주석).
  const ctx: ToolContext = {
    project: cloneProjectSharingSharedDictionaries(base),
    ...(lockRegion ? { lockRegion } : {}),
    ...(request.currentMapId && base.maps[request.currentMapId] ? { currentMapId: request.currentMapId } : {}),
    ...(request.approvedTilesetFamilies?.length ? { approvedTilesetFamilies: [...request.approvedTilesetFamilies] } : {}),
    assistantRun: true,
    // 몬스터 자산 역방향 잠금: 이 요청이 몬스터 수집 요청이면 이 턴만 몬스터 도구·자산이 풀린다(워커 입구가 채운다, 없으면 task 로 판정).
    monsterTurn: isLeadOrchestrator ? false : (request.monsterTurn ?? isMonsterRequestTurn(request.task)),
    // 게임 열쇠: 놓기 도구가 같은 종류의 다른 그림(킷 변형)을 이 게임 것으로 고른다 — 한 게임은 한 모습(project/kitLook.ts).
    ...(request.projectKey ? { lookKey: String(request.projectKey) } : {}),
    // 다른 게임들이 이미 쓴 겉모습 — 겉모습을 처음 고를 때 덜 쓴 선택지를 먼저 고른다(없으면 열쇠 해시만).
    ...(Array.isArray(request.lookTaken) && request.lookTaken.length ? { lookTaken: request.lookTaken } : {}),
  };
  if (!isLeadOrchestrator) {
    setClientEditHistory(request.editHistory ?? []);
    setPlanGrid(request.planGrid ?? null);
  }
  setupTimer.mark("clone");
  const referenceGate = new PiTilesetReferenceGate();
  // 큰 참고 그림은 손실 없을 때만 정수 배율로 줄여 보낸다(D5) — 두 엔진 공통. 관문은 줄인 그 그림의 전달을 확인한다.
  referenceGate.evidence.shrinkImage = shrinkReferenceImage;
  const charsetGate = new PiCharsetSelectionGate();
  const model = localCli ? ({ id: request.model ?? "" } as unknown as ReturnType<typeof resolvePiModel>) : options.model ?? resolvePiModel(request.provider, request.model);
  // 그림을 도구 응답에 넣었다고 모델이 본 것은 아니다 — 그림을 못 받는 모델(input 에 image 가 없다)이면 pi-ai 가 그림 자리를 글 한 줄로 바꾼다.
  // 그때 「모델 입력에 포함했습니다」라고 적으면 거짓 상태다(J69, hf2-school-flash: supportsImages:false 인데 charset.image.delivered).
  // 로컬 CLI 처럼 input 을 모르면 예전처럼 전달로 본다.
  const modelSeesImages = (): boolean => { const input = (model as { input?: unknown }).input; return !Array.isArray(input) || input.includes('image'); };
  const imageStatus = (summary: string): { ok: boolean; summary: string } => modelSeesImages()
    ? { ok: true, summary }
    : { ok: false, summary: `그림을 만들었지만 이 모델(${String((model as { id?: unknown }).id ?? '')})은 그림을 받지 못해 전달되지 않았습니다 — 모델은 그림 대신 글만 봤습니다.` };
  // 어댑터와 코어 이벤트의 호출 id로 결과를 연결한다. 같은 이름의 병렬 호출도 섞지 않는다.
  const pendingSummaries = new Map<string, { ok: boolean; summary: string; result: unknown; visuals?: readonly ActivityVisual[] }>();
  const toolStartedAt = new Map<string, number>();
  // `tools` 는 Agent.initialState 에 참조로 들어가 state.tools === context.tools 가 된다.
  // 코어 루프가 매 턴 이 배열에서 요청을 만들므로, in-place push 가 곧 다음 턴의 선언이다 —
  // 배열 교체(setTools)는 진행 중 루프에 닿지 않는다(컨텍스트가 같은 배열을 잡고 있어서다).
  const tools: PiToolShape[] = [];
  const exposed = new Set<string>();
  const monsterGameProduction = new PiMonsterGameProduction(!isLeadOrchestrator && !options.v2 && !isReadOnly && (requestsEmeraldMonsterGame(request.task) || classifyMonsterGameRequest(request.task) === 'campaign'), request.task);
  const gameSystemProduction = new PiGameSystemProduction(!isLeadOrchestrator && !options.v2);
  // 채팅 한 줄 연애 게임 요청 — 도구 목록이 고정된 팀 하위 실행은 제외(팀은 finish 게이트가 한다).
  const romanceProduction = new PiRomanceProduction(!isLeadOrchestrator && !isReadOnly && !options.toolNames && !options.subscribeTeamMessages, request.task);
  const npcLayoutProduction = new PiNpcLayoutProduction();
  const openingProduction = new PiOpeningProduction(!isLeadOrchestrator && !options.v2 && !isReadOnly && !monsterGameProduction.requested && (request.openingProduction ?? requestsOpeningProduction(request.task)), request.task);
  const interiorCompletion = new PiInteriorCompletion(!isLeadOrchestrator && !isReadOnly && !!options.interiorRequirements, options.interiorRequirements);
  // 묶음 실행이면 호출 시점에 묶음 밖 맵 변경을 거부한다(병합의 「범위 밖 변경 버림」은 최후 안전망으로 남는다).
  // 계약 범위거나 호출자가 병합한다고 알린 실행(mapBundleMerge)이면 켠다 — 판정은 piMapScopeGuard 한 곳.
  const scopeGuard = isLeadOrchestrator ? {} : piMapScopeGuard(request);
  const effectiveToolNames = isLeadOrchestrator ? LEAD_READ_TOOL_NAMES : options.toolNames;
  // 몬스터 프로젝트가 아니고 이번 요청도 몬스터 수집 요청이 아니면 포켓몬식 전용 도구는 선언·능력 색인·find_tools 어디에도 나오지 않는다(실행기도 이름 호출을 거부한다).
  const allowedDefinitions = selectPiToolDefinitions(undefined, {
    readOnly: isReadOnly, toolNames: effectiveToolNames,
  }).filter(tool => !toolHiddenByMonsterLock(ctx.project, tool.name, ctx));
  // 로컬 CLI 는 Codex OAuth 에 묶인 MCP web_search 대신 각 CLI 자신의 내장 웹 검색(WebSearch / web_search / search_web / google_web_search)을 선별 허용한다.
  const nativeCliWebSearch = Boolean(localCli) && !isLeadOrchestrator && allowedDefinitions.some(tool => tool.name === WEB_SEARCH_TOOL);
  // find_tools 는 레지스트리 전체를 찾는다 — 결과를 이 실행의 경계로 걸러 「찾았는데 못 부르는」 이름을 막는다.
  const allowedNames = new Set(allowedDefinitions.map(tool => tool.name).filter(name => !(localCli && name === WEB_SEARCH_TOOL)));
  // 공간 시공 실행인가 — 선언 모델이 고른 첫 노출 도구로 판정한다. 목록이 없으면(전체 카탈로그) 모른다고 보고 싣는다.
  // 공간 규칙·밑그림 도구는 대사·가격·이름 고치기에도 매번 실렸다(2026-10-07 조수 시험: 호출마다 약 6만 토큰).
  const spatialWork = isLeadOrchestrator
    ? false
    : !request.initialToolNames || request.initialToolNames.some((name) => {
      const definition = allowedDefinitions.find(tool => tool.name === name);
      const domains: readonly string[] = definition?.domains ?? [];
      return domains.includes("tile") || domains.includes("world") || (domains.includes("map") && definition?.mode === "write");
    });
  const findToolsCallable = (name: string): boolean => allowedNames.has(name);
  // event_command_assist 는 안에서 LLM 을 한 번 더 부른다 — 워커에는 편집기 동반 서비스가 없으니 이 실행의 제공자로 보낸다.
  // 내부 보조 호출(1배 확인표 판정자·독립 비평가·컷신 판정 등)의 사용량 — 조수 루프 사용량과 따로 모아 done 통계에 넣는다(2026-10-22: 판정 토큰이 합계에서 빠져 있었다).
  const sideUsage = { calls: 0, ms: 0, input: 0, output: 0, cacheRead: 0, cacheWrite: 0, costUsd: 0 };
  const addSideUsage = (u: { input?: number; output?: number; cacheRead?: number; cacheWrite?: number }, costUsd?: number) => {
    sideUsage.input += u.input ?? 0; sideUsage.output += u.output ?? 0; sideUsage.cacheRead += u.cacheRead ?? 0; sideUsage.cacheWrite += u.cacheWrite ?? 0;
    if (costUsd) sideUsage.costUsd += costUsd;
  };
  const eventAssistChat = async (_config: unknown, chat: { messages: readonly unknown[]; signal?: AbortSignal }) => {
    const t0 = Date.now();
    sideUsage.calls += 1;
    try {
    if (localCli) return { message: { role: "assistant" as const, content: await localCliChat(localCli, request.model, addSideUsage)(chat.messages, chat.signal) }, finishReason: "stop" };
    const key = (options.providerApiKeys ? options.providerApiKeys[request.provider] : undefined) ?? options.apiKey;
    const result = await completeProvider(request.provider, {
      model: String((model as { id?: string }).id ?? request.model ?? ""), max_tokens: 8192, messages: chat.messages,
    }, { ...(key ? { apiKey: key } : {}), ...(chat.signal ? { signal: chat.signal } : {}) });
    const reported = (result.completion as { usage?: { prompt_tokens?: number; completion_tokens?: number } }).usage;
    if (reported) addSideUsage({ input: reported.prompt_tokens ?? 0, output: reported.completion_tokens ?? 0 });
    const choice = result.completion.choices[0];
    return { message: { role: "assistant" as const, content: typeof choice?.message.content === "string" ? choice.message.content : "" }, finishReason: choice?.finish_reason ?? null };
    } finally { sideUsage.ms += Date.now() - t0; }
  };
  const shapeFor = (name: string): PiToolShape | undefined => {
    if (PI_PRESENTATION_GENERATORS.some(generator => generator === name)) {
      if (isReadOnly) return undefined;
      const definition = allowedDefinitions.find(tool => tool.name === name);
      if (!definition) return undefined;
      return wrapTool(createPiPresentationTool(definition, ctx, request, { ...options, onCall: recordCall, openingProduction,
        progress: (summary, toolCallId) => emit({ type: 'execution_status', name: 'presentation.progress', ok: true, summary, data: { toolCallId } }),
        apply: async (toolName, args, signal) => {
          const write = resolvePiToolShape(ctx, toolName, { toolNames: [toolName], referenceGate, charsetGate, ...scopeGuard });
          if (!write) throw new Error(`그림 등록/연결 도구가 없습니다: ${toolName}`);
          return write.execute(`${name}:apply`, args, signal);
        },
      }));
    }
    // 웹 검색은 레지스트리 셰이프가 순수 핸드오프라 네트워크가 없다 — 비-CLI(직접 API) 경로에서만 실제 실행 셰이프로 보낸다.
    // 로컬 CLI 경로는 각 CLI 내장 웹 검색을 쓰므로 MCP web_search 를 선언하지 않는다.
    if (name === WEB_SEARCH_TOOL) {
      return !localCli && allowedDefinitions.some(tool => tool.name === WEB_SEARCH_TOOL)
        ? wrapTool(createWebSearchTool({ codexApiKey: options.codexApiKey, onCall: recordCall }))
        : undefined;
    }
    const shape = resolvePiToolShape(ctx, name, {
      readOnly: isReadOnly,
      toolNames: effectiveToolNames,
      onCall: recordCall,
      referenceGate,
      charsetGate,
      findToolsCallable,
      eventAssistChat: eventAssistChat as never,
      ...scopeGuard,
    });
    return shape ? wrapTool(shape) : undefined;
  };
  // Every discovered allowed schema must be declared; a silent quota breaks reachability.
  const declare = (shape: PiToolShape): void => {
    if (exposed.has(shape.name)) return;
    tools.push(shape);
    exposed.add(shape.name);
  };
  // 방금 쓰기 도구가 남긴 시공 단계 — 바로 다음 체크포인트에 실어 보낸다(편집기가 그 순서대로 다시 튼다).
  let pendingConstructionLogs: PiToolCallRecord["constructionLogs"];
  /** 지금 도는 호출의 인자(도구 이름별) — v2 이어 하기 기록이 체크포인트를 낳은 호출의 멱등 키를 만든다. */
  const callArgs = new Map<string, unknown>();
  // 완성 뒤 대사 윤문 고리(dialoguePolishHook.ts)의 관문 상태 — 스킬을 읽었나는 실행 전체에서, 장면 문맥은 윤문 차례 안에서 센다.
  const dialoguePolishState = { skillRead: false, contextRead: false };
  const recordCall = (record: PiToolCallRecord): void => {
    if (!isLeadOrchestrator) {
      noteDialoguePolishCall(dialoguePolishState, record.name, record.args, record.result.ok);
      openingProduction.record(record.name, record.result.ok, ctx.project, record.args);
      gameSystemProduction.record(record.name, record.result, ctx.project);
      monsterGameProduction.record(record.name, record.result, ctx.project);
      npcLayoutProduction.record(record.name,record.result,ctx.project);
      // 체크포인트 사이에 쓰기가 여러 번이면(단계 적용·비배타 도구) 같은 맵 기록을 순서대로 잇는다.
      if (record.constructionLogs?.length) pendingConstructionLogs = mergeConstructionLogs([...(pendingConstructionLogs ?? []), ...record.constructionLogs]);
      interiorCompletion.record(ctx.project, record);
    }
    try { options.onToolCall?.(record); } catch { /* recording must never change the run */ }
    if (record.toolCallId) pendingSummaries.set(record.toolCallId, { ok: record.result.ok, summary: trimText(record.result.summary, 400), result: activityPayload(record.result), visuals: record.visuals });
    // find_tools 수확 — 발견된 이름을 다음 턴 요청부터 실제로 선언한다(세션의 에스컬레이션 이식).
    // 빈 검색은 아무것도 얹지 않는다. 예전엔 전체 카탈로그(248개·≈113k 토큰)를 복원해 그 뒤 모든 호출이
    // 그만큼 무거워졌다. 이름을 아는 툴은 미노출이어도 직접 호출이 폴백으로 구제되고, 모르는 툴은 다른
    // 말로 다시 찾으면 된다 — 결과 요약이 그렇게 안내한다.
    if (record.name === "find_tools") {
      const names = harvestFindToolsNames(record.result);
      for (const name of names) {
        if (exposed.has(name)) continue;
        const shape = shapeFor(name);
        if (shape) declare(shape);
      }
    }
  };
  const incremental = !isLeadOrchestrator && !!request.applyMode && request.applyMode !== "review" && !isReadOnly && !!options.onCheckpoint;
  let accepted = snapshotProjectKeepingHeavy(ctx.project);
  // 실행별 변경 장부(runLedger.ts): «이번 실행이 바꾼 것» 을 재는 기준선. 체크포인트 ACK 에 섞여 온 남의 맵 변경을 여기에도 옮겨
  // 기준선↔ctx.project 비교(사람 만들기·배치·실내 검사·v2 끝맺음 관문)가 이 실행의 몫만 보게 한다. 시공 표시 섀도우도 같이 옮긴다.
  let runBase = base;
  let absorbIntoGhostShadow: ((sent: Project, ack: Project) => void) | undefined;
  // 편집기에 그림을 청할 때 줄은 «마지막 적용본»(accepted) 과 비교해 줄인다 — 처음 요청과 비교하면 마을이 타일셋을 한 번 바꾼 뒤로
  // 그림마다 그 타일셋(버들항 26.8MB)이 실려 한 장 왕복이 약 21초였다(2026-11-25 draft-10min). accepted 는 부르는 순간의 값을 읽는다.
  const renderToEditor: RunPiAgentOptions["renderToolImage"] = options.renderToolImage
    ? (project, toolName, data, signal) => options.renderToolImage!(project, toolName, data, signal, accepted)
    : undefined;
  // v2 함수(끝맺음 단계·청사진 경로·전투 맞춤)는 도구 draft 가 아니라 ctx.project 를 제자리에서 고친다(database.troops.push 등).
  // accepted 스냅숏은 database·assets 를 같은 객체로 공유하므로(snapshotProjectKeepingHeavy) 제자리 수정은 «그대로»로 보여
  // 체크포인트 줄에서 빠지고, 받는 쪽은 옛 DB 를 다시 붙여 「troopId 없음」 직렬화 왕복 실패로 체크포인트 전체를 거부했다.
  // 2026-10-30 jb1a/jb1b JRPG(aa8b3132a1) 모든 차례·sl1~3-1030 JRPG 전부: 끝맺음 조립(목표 이어 걸기·전투 맞춤·타이틀·게임 오버)이
  // 매 차례 통째로 되돌아가 출하 게임에 하나도 들어가지 않았다. 그래서 v2 실행은 수용할 때마다 ctx.project 가 자기 database·assets 를 갖는다.
  const ownHeavyForInPlaceEdits = (): void => {
    if (!options.v2) return;
    const own: Partial<Project> = {};
    if (ctx.project.database === accepted.database) own.database = structuredClone(ctx.project.database);
    const assets = ctx.project.assets as Project["assets"] | undefined;
    if (assets && assets === accepted.assets) own.assets = { ...assets, sprites: { ...assets.sprites }, uploaded: { ...assets.uploaded } };
    if (Object.keys(own).length) ctx.project = { ...ctx.project, ...own };
  };
  ownHeavyForInPlaceEdits();
  setupTimer.mark("snapshot");
  setupTimer.done();
  let rejected = false;
  const checkpoint = async (label: string, toolName: string, signal?: AbortSignal): Promise<void> => {
    const constructionLogs = pendingConstructionLogs;
    pendingConstructionLogs = undefined;
    const ckT0 = Date.now(); const ckSlow = (what: string): void => { const ms = Date.now() - ckT0; if (ms >= 2000) console.error(`[v2-checkpoint] ${label}: ${what} at ${Math.round(ms / 1000)}s`); };
    if (!incremental || changedProjectKeys(accepted, ctx.project).length === 0) return;
    if (options.v2?.beforeCheckpoint && v2Env) {
      try { options.v2.beforeCheckpoint(v2Env, callArgs.has(toolName) ? { name: toolName, args: callArgs.get(toolName) } : undefined); }
      catch (error) { emit({ type: "execution_status", name: "v2.resume.record_failed", ok: false, summary: `이어 하기 기록을 싣지 못함 — ${error instanceof Error ? error.message : String(error)}`.slice(0, 300) }); }
    }
    ckSlow("changedProjectKeys");
    const scoped = request.scopeStrict !== false && request.mapIds.length > 0;
    const project = scoped ? mergeMapBundles(accepted, [{ mapIds: request.mapIds, project: ctx.project, ...(request.independentMapIds?.length ? { independentMapIds: request.independentMapIds } : {}) }], { allowRegionGlobals: Boolean(lockRegion) }).project : ctx.project;
    if (scoped) authorMergedSpatialProposal(project, accepted);
    if (changedProjectKeys(accepted, project).length === 0) return;
    // 쓰기 도구는 매번 createDraft 로 전체를 복제하므로 정체성은 늘 다르다 — 내용으로 판정한다.
    // 안 그러면 타일셋 이미지(수십 MB)가 쓰기마다 체크포인트 한 줄에 실려 오간다.
    // tilesets 가 바뀌어도(마을이 숲 타일셋 하나에 이식을 더한다) 그대로인 타일셋은 빼고 보낸다(unchangedTilesetIds).
    const wire = slimProjectForWire(accepted, project);
    ckSlow("slimProjectForWire");
    const unchangedKeys: PiCheckpointHeavyKey[] = wire.unchangedKeys;
    try {
      ckSlow("before onCheckpoint (host round trip)");
      const published = await options.onCheckpoint!({
        project: cloneProjectSharingSharedDictionaries(wire.project),
        label, toolName, spatialProof: exportSpatialToolProof(project), unchangedKeys,
        ...(wire.unchangedTilesetIds.length ? { unchangedTilesetIds: wire.unchangedTilesetIds } : {}),
        ...(constructionLogs?.length ? { constructionLogs } : {}),
      }, signal ?? options.signal);
      // ACK 는 같은 모양으로 돌아온다 — 뺀 타일셋은 이쪽 사본에서 다시 붙인다.
      const merged = restoreCheckpointProject(project, published ?? project, unchangedKeys, wire.unchangedTilesetIds);
      ckSlow("after onCheckpoint+restore");
      if (hasForeignMapChanges(project.maps, merged.maps)) {
        runBase = absorbForeignChanges(runBase, project, merged);
        absorbIntoGhostShadow?.(project, merged);
      }
      ctx.project = merged;
      accepted = snapshotProjectKeepingHeavy(merged);
      ownHeavyForInPlaceEdits();
      finishSpatialToolAcceptance(ctx.project);
    } catch (error) {
      const message = error instanceof Error ? error.message : String(error);
      // 내용 무결성 거부(commit-rejected)는 방금 그 도구의 변경 탓이다 — 체크포인트는 쓰기마다 돈다.
      // 실행 전체를 죽이지 말고 그 변경만 되돌린 뒤 도구 실패로 모델에게 돌려준다(2026-09-24:
      // upsert_event 하나의 movement.speed 누락이 38호출짜리 실행을 통째로 버렸다).
      // 권위·기준선·중단은 실행 단위 문제라 그대로 중단한다.
      if (/^적용 실패\(commit-rejected\)/u.test(message) && !options.signal?.aborted) {
        ctx.project = snapshotProjectKeepingHeavy(accepted);
        ownHeavyForInPlaceEdits();
        throw new Error(`${message} — 이 도구의 변경은 적용 검증에서 거부돼 되돌렸습니다. 인자를 고쳐 다시 호출하세요.`);
      }
      // 맵 소실 확인에서 사용자가 「그만두기」를 골랐다 — 그 변경 하나를 거절한 것이지 작업 전체를 멈춘 게 아니다
      // (중단은 따로 있다). 되돌리고 모델에게 알린다. 2026-10-05 스트레스: 빈 시드 맵 삭제 거절이 팀 작업을 통째로 끝냈다.
      if (message.startsWith(PI_MAP_LOSS_DECLINED_PREFIX) && !options.signal?.aborted) {
        ctx.project = snapshotProjectKeepingHeavy(accepted);
        ownHeavyForInPlaceEdits();
        throw new Error(`${message.slice(PI_MAP_LOSS_DECLINED_PREFIX.length).trim()} 사용자가 이 변경(맵 삭제·비우기)을 거절해 되돌렸습니다. 같은 맵을 지우거나 비우지 말고 나머지 작업을 계속하세요.`);
      }
      rejected = true;
      fatal = message;
      abortAgent(fatal);
      throw error;
    }
  };
  // 팀장처럼 남이 쓰는 공유 사본을 읽기만 하는 실행 — 도구마다 최신 사본으로 갈아 끼운다(시작 사본에 머물면
  // 팀원이 만든 맵이 안 보여 같은 일을 다시 배정한다. 2026-10-05 스트레스 p-team-delete-declined: 팀장 get_database_records 가
  // 끝까지 「maps 1건」이라 「작은 숲」을 세 번 짓게 했다).
  // 도구가 도는 동안만 바꾸고 끝나면 제 사본으로 되돌린다 — 실행 끝의 배치 품질·마을 검사가 남의 변경을 이 실행의 변경으로
  // 읽고 쓰기 도구도 없는 팀장에게 수리를 시키지 않게. 읽기 도구는 겹쳐 돌 수 있어 마지막 것이 끝날 때 되돌린다.
  let liveDepth = 0;
  let ownProject = ctx.project;
  // 실내 짓기 «고친 곳만»(edit) — mapId 마다 마지막으로 성공한 build_hand_interior_room 전체 인자. 다듬기는 앞 턴의 마지막 짓기 호출에서 시작한다.
  const lastHandInteriorArgs = new Map<string, Record<string, unknown>>(Object.entries(request.polish?.lastBuilds ?? {})
    .filter(([, b]) => b.tool === "build_hand_interior_room" && !!b.args && typeof b.args === "object")
    .map(([mapId, b]) => [mapId, { ...(b.args as Record<string, unknown>), mapId }]));
  const withHandInteriorEdits = (tool: PiToolShape): PiToolShape => tool.name !== "build_hand_interior_room" ? tool : ({ ...tool,
    async execute(id, params, signal) {
      const raw = (params ?? {}) as Record<string, unknown>;
      const mapId = typeof raw.mapId === "string" ? raw.mapId : undefined;
      let args = raw, note = "";
      if (raw.edit && typeof raw.edit === "object") {
        const base = mapId ? lastHandInteriorArgs.get(mapId) : undefined;
        if (!base) throw new Error(`edit(고친 곳만)는 이 실행에서 같은 mapId 로 성공한 짓기가 있어야 쓴다${mapId ? ` — ${mapId} 의 앞선 짓기가 없다` : " — mapId 가 없다"}. 이번에는 전체 인자(plan·objects…)로 부른다.`);
        const merged = applyHandInteriorEdit(base, raw.edit as HandInteriorEdit);
        args = merged.args;
        note = merged.summary;
      }
      const result = await tool.execute(id, args as typeof params, signal);
      if (mapId) lastHandInteriorArgs.set(mapId, { ...args, mapId });
      if (note) result.content.unshift({ type: "text", text: `[${note}]` });
      return result;
    } });
  // 인자 모양 고치기(src/ai/piAgent/argRepair.ts) — 코어 검증을 느슨하게 하고 여기서 검증한다. 맞는 호출은 그대로 지나가고,
  // 실패한 호출만 뜻이 분명한 모양 실수(감싸는 객체 빠뜨림·안쪽 칸 바깥에 둠·목록 항목 id 빠뜨림)를 고쳐 한 번 더 검증한다.
  // 같은 도구가 연달아 모양 오류를 내면 오류 끝에 필수 칸 모양을 붙인다(2026-10-25: 같은 인자로 13번 실패).
  // 도구마다 연달아 난 모양 오류 수와 마지막 오류 줄(같은 오류가 되풀이되는지).
  const shapeFailures = new Map<string, { count: number; same: number; sig: string }>();
  // 도구마다 연달아 같은 문장으로 거절된 횟수(J74) — 모양이 맞아도 도구가 같은 이유로 거절하면 같은 차단기를 쓴다.
  const refusalRepeats = new Map<string, { same: number; sig: string }>();
  // 하위 도구가 되풀이해 실패하면 상위 동사로 보낸다(PiToolShape.escalateHint).
  const escalation = (tool: PiToolShape): string => { try { const hint = tool.escalateHint?.(); return hint ? `\n\n${hint}` : ""; } catch { return ""; } };
  const executeCountingRefusals = async (tool: PiToolShape, id: string, args: unknown, signal: AbortSignal | undefined) => {
    try {
      const result = await tool.execute(id, args as never, signal);
      refusalRepeats.delete(tool.name);
      return result;
    } catch (error) {
      if (signal?.aborted) throw error;
      const message = error instanceof Error ? error.message : String(error);
      const sig = refusalSignature(message);
      const prior = refusalRepeats.get(tool.name);
      const same = prior && prior.sig === sig ? prior.same + 1 : 1;
      refusalRepeats.set(tool.name, { same, sig });
      if (same >= 3) {
        emit({ type: 'execution_status', name: 'tool.refusal.loop', ok: false, summary: `${tool.name}: 같은 거절 ${same}번째 — 방법을 바꾸라고 거절` });
        throw new Error(`${refusalLoopRefusal(tool.name, sig, same, message)}${escalation(tool)}`);
      }
      if (same === 2) throw new Error(`${message}${repeatedRefusalHint(tool.name, message, same)}${escalation(tool)}`);
      throw error;
    }
  };
  const concurrencyGate = createToolConcurrencyGate();
  const startedToolCallIds = new Set<string>();
  const pendingToolArgs = new Map<string, unknown>();
  const pendingFixedNotes = new Map<string, string[]>();
  const fixedNoteKey = (toolName: string, args: unknown): string => {
    try { return `${toolName}\0${JSON.stringify(args)}`; } catch { return `${toolName}\0`; }
  };
  let isLocalLoop = false;
  let abortReason: string | undefined;
  let abortAgent = (reason?: string): void => {
    if (reason && !abortReason) abortReason = reason;
  };
  const withConcurrency = (tool: PiToolShape): PiToolShape => {
    const mode = tool.concurrency === "exclusive" ? "exclusive" as const : "shared" as const;
    return {
      ...tool,
      async execute(id, params, signal) {
        const effSignal = signal ?? options.signal;
        const release = await concurrencyGate.acquire(mode, effSignal);
        try {
          if (rejected) throw new Error(fatal ?? "적용이 중단되었습니다.");
          effSignal?.throwIfAborted();
          if (!isLocalLoop) {
            startedToolCallIds.add(id);
            toolCalls += 1;
            toolStartedAt.set(id, Date.now());
            emit({ type: "tool_start", id, name: tool.name, args: pendingToolArgs.get(id) ?? params });
          }
          return await tool.execute(id, params, signal);
        } finally {
          release();
        }
      },
    };
  };
  const withArgRepair = (tool: PiToolShape): PiToolShape => {
    if (!tool.parameters) return tool;
    const repairAndValidate = (rawParams: unknown): { valid: unknown; fixedNotes: string[] } => {
      const check = (args: unknown) => validateToolArguments(tool as never, { type: "toolCall", id: "prepare", name: tool.name, arguments: args as Record<string, unknown> } as never);
      let valid: unknown;
      // 작은 모델의 모양 습관(다른 이름·MV 숫자/명령 코드·낱값↔객체/목록) — src/ai/piAgent/argCoerce.ts. 검증 전에 한 번 맞춘다:
      // MV `list` 처럼 검증은 지나가지만 조용히 버려지는 칸도 있어서다. 고친 것은 영어로 결과에 붙인다.
      const pre = coerceToolArgs(tool.parameters, rawParams, tool.name);
      if (pre.problems.length) {
        emit({ type: 'execution_status', name: 'tool.args.unsupported', ok: false, summary: `${tool.name}: ${pre.problems[0]!.slice(0, 160)}` });
        const failures = (shapeFailures.get(tool.name)?.count ?? 0) + 1;
        shapeFailures.set(tool.name, { count: failures, same: 1, sig: "unsupported" });
        throw new ArgShapeError(pre.problems.join("\n"), failures);
      }
      let fixedNotes: string[] = [...pre.changes];
      if (pre.changes.length) emit({ type: 'execution_status', name: 'tool.args.coerced', ok: true, summary: `${tool.name}: ${pre.changes.slice(0, 4).join(" · ").slice(0, 300)}`, data: { tool: tool.name, changes: pre.changes } });
      const params = pre.args;
      try {
        valid = check(params);
      } catch (error) {
        const shaped = repairToolArgs(tool.parameters, params);
        // 작은 모델의 모양 습관(다른 이름·MV 숫자/명령 코드·낱값↔객체/목록) — src/ai/piAgent/argCoerce.ts. 고친 것은 영어로 결과에 붙인다.
        const coerced = coerceToolArgs(tool.parameters, shaped.args);
        const repaired = { args: coerced.args, changes: [...shaped.changes, ...coerced.changes] };
        fixedNotes = [...fixedNotes, ...(shaped.changes.length ? ["moved top-level fields into the object the tool expects"] : []), ...coerced.changes];
        let fixed: unknown;
        let repairedError: unknown;
        if (repaired.changes.length) { try { fixed = check(repaired.args); } catch (again) { repairedError = again; } }
        if (fixed === undefined) {
          const rawMessage = repairedError instanceof Error ? repairedError.message : error instanceof Error ? error.message : String(repairedError ?? error);
          const sig = shapeErrorSignature(rawMessage);
          const prior = shapeFailures.get(tool.name);
          const failures = (prior?.count ?? 0) + 1;
          const same = prior && prior.sig === sig ? prior.same + 1 : 1;
          shapeFailures.set(tool.name, { count: failures, same, sig });
          // 같은 오류 세 번째 — 긴 오류를 또 돌려주면 모델이 같은 호출을 되풀이했다(set_lighting_volume 13번). 거절하고 방법을 바꾸라고 한다.
          if (same >= 3) {
            emit({ type: 'execution_status', name: 'tool.args.loop', ok: false, summary: `${tool.name}: 같은 인자 모양 오류 ${same}번째 — 거절` });
            throw new ArgShapeError(`${shapeLoopRefusal(tool.name, tool.parameters, sig, same)}${escalation(tool)}`, failures);
          }
          // 모양을 고친 뒤에도 틀리면 고친 쪽 오류가 더 가깝다(남은 빈칸만 말한다) — 무엇을 고쳤는지 함께 알린다.
          const message = repairedError
            ? `[인자 모양 고침: ${repaired.changes.join(" · ")} — 그래도 남은 오류]\n${repairedError instanceof Error ? repairedError.message : String(repairedError)}`
            : error instanceof Error ? error.message : String(error);
          const fieldHint = wrongTypeFieldHint(tool.parameters, message);
          throw new ArgShapeError(failures >= 2 ? `${message}${fieldHint}${repeatedShapeHint(tool.name, tool.parameters, failures)}${escalation(tool)}` : `${message}${fieldHint}`, failures);
        }
        valid = fixed;
        emit({ type: 'execution_status', name: 'tool.args.repaired', ok: true, summary: `${tool.name}: 인자 모양을 고쳐 실행 — ${repaired.changes.join(" · ")}`, data: { tool: tool.name, changes: repaired.changes } });
      }
      shapeFailures.delete(tool.name);
      return { valid, fixedNotes };
    };
    return {
      ...tool,
      prepareArguments(rawParams: unknown) {
        const { valid, fixedNotes } = repairAndValidate(rawParams);
        if (fixedNotes.length) pendingFixedNotes.set(fixedNoteKey(tool.name, valid), fixedNotes);
        return valid;
      },
      async execute(id, params, signal) {
        const key = fixedNoteKey(tool.name, params);
        let valid: unknown = params;
        let fixedNotes: string[];
        if (pendingFixedNotes.has(key)) {
          fixedNotes = pendingFixedNotes.get(key)!;
          pendingFixedNotes.delete(key);
        } else if (isLocalLoop) {
          const repaired = repairAndValidate(params);
          valid = repaired.valid;
          fixedNotes = repaired.fixedNotes;
        } else {
          fixedNotes = [];
        }
        const ran = await executeCountingRefusals(tool, id, valid, signal);
        // 고친 모양을 모델에게 알린다 — 다음 호출부터 맞는 모양을 쓰게(조용히 고치기만 하면 같은 실수를 계속 한다).
        return fixedNotes.length ? { ...ran, content: [{ type: "text" as const, text: `[Fixed call: ${fixedNotes.slice(0, 6).join("; ")}${fixedNotes.length > 6 ? `; +${fixedNotes.length - 6} more` : ""}]` }, ...ran.content] } : ran;
      },
    };
  };
  const wrapTool = (tool: PiToolShape): PiToolShape => {
    const core = wrapCoreTool(withHandInteriorEdits(tool));
    // 이어 하기(src/ai/piAgent/runResume.ts): 앞 실행이 적용한 호출은 다시 하지 않고, 이번 호출의 인자는 체크포인트가 멱등 키를 만들 때 읽는다.
    const wrapped: PiToolShape = options.v2 ? { ...core, async execute(id, params, signal) {
      const skipped = v2Env ? options.v2?.skipAppliedCall?.(v2Env, tool.name, params) : undefined;
      if (skipped) return { content: [{ type: "text", text: skipped }], details: { ok: true, summary: skipped } };
      callArgs.set(tool.name, params);
      try { return await core.execute(id, params, signal); }
      finally { callArgs.delete(tool.name); }
    } } : core;
    const live = options.liveProject;
    return withConcurrency(withArgRepair(live ? { ...wrapped, async execute(id, params, signal) {
      if (liveDepth++ === 0) ownProject = ctx.project;
      ctx.project = cloneProjectSharingSharedDictionaries(live());
      try { return await wrapped.execute(id, params, signal); }
      finally { if (--liveDepth === 0) ctx.project = ownProject; }
    } } : wrapped));
  };
  // 걷기 칩 생성 시작 수(실행당 상한 5 — 한 장 5~12분, 이름 붙은 인물만). 모델 호출과 실행 끝 자동 만들기(piCharacterMaking.ts)가 같이 쓴다.
  const WALK_CHIP_RUN_BUDGET = 5;
  let walkChipStarts = 0;
  // 걷기 칩 시작이 성공/실패한 이벤트·외형 — 실행 끝 facelessNewAppearances / misfitCharacters·얼굴 참조 이미지 판단에 쓴다.
  const startedWalkChipAppearanceIds = new Set<string>();
  const failedWalkChipEventKeys = new Set<string>();
  const failedWalkChipAppearanceIds = new Set<string>();
  // 얼굴 그림 수(실행당 상한 — 한 장이 생성 브로커 한 번, 모델 호출과 실행 끝이 같이 쓴다).
  const PORTRAIT_RUN_BUDGET = 12;
  let portraitDraws = 0;
  const wrapCoreTool = (tool: PiToolShape): PiToolShape => !incremental && !lockRegion && !['show_map_region', 'show_spatial_design', 'inspect_interior_layout', 'show_opening_image', 'generate_opening_image', 'generate_map_background', 'generate_image_asset', 'generate_battle_backdrop', 'generate_game_over_image', 'run_ffmpeg', 'generate_opening_layer', 'preview_opening_animatic', 'preview_opening_reference', 'show_title_opening', 'list_npc_graphics', 'list_resources', 'generate_walk_chip', ITEM_ICON_TOOL, APPEARANCE_GENERATION_TOOL].includes(tool.name) ? tool : ({ ...tool,
    async execute(id, params, signal) {
      // The core owns ordering: consecutive reads overlap; writes hold an exclusive
      // barrier through publication. A second queue here would serialize reads too.
      if (rejected) throw new Error("적용이 중단되었습니다.");
      signal?.throwIfAborted();
      const beforeRegionCheck = lockRegion ? ctx.project : null;
      const beforeAccepted = accepted;
      let result: Awaited<ReturnType<PiToolShape["execute"]>>;
      {
        if (tool.name === 'run_ffmpeg') {
          const args = params as unknown as FfmpegRequest;
          if (scopeGuard.scopeMapIds?.length && !scopeGuard.scopeAllowsSystem) throw new Error('맵 한정 실행에서 리소스를 만들 수 없습니다.');
          emit({ type: 'execution_status', name: 'ffmpeg.progress', ok: true, summary: `ffmpeg 처리 중: ${args.output?.name ?? ''} (${args.output?.kind ?? ''})`, data: { toolCallId: id } });
          const made = await runFfmpegHost(ctx.project, args, signal ?? options.signal);
          const applied = runTool(ctx, 'upsert_resource', { resource: { id: made.resourceId, name: made.name, kind: made.kind, dataUrl: made.dataUrl } });
          const execution = applied.ok ? { ...applied, summary: `ffmpeg 결과 ${made.resourceId}(${made.kind}, ${(made.bytes / 1048576).toFixed(1)}MB)를 등록했습니다.`, data: { status: 'generated', resourceId: made.resourceId, kind: made.kind, bytes: made.bytes } } : applied;
          const visuals: ActivityVisual[] = made.kind === 'picture' || made.kind === 'backdrop' ? await activityThumbnail(made.dataUrl).then(uploaded => [{ kind: 'asset' as const, title: made.name, caption: 'ffmpeg 결과', phase: 'read' as const, target: `resource:${made.resourceId}`, resourceId: made.resourceId, uploaded }]).catch(() => []) : [];
          recordCall({ toolCallId: id, name: tool.name, args: params, result: execution, visuals });
          if (!execution.ok) throw new Error(execution.summary);
          result = { content: [{ type: 'text', text: JSON.stringify(execution) }], details: execution };
        } else if (tool.name === 'generate_opening_image' || tool.name === 'generate_opening_layer') {
          const args = openingProduction.withBible(params as Record<string, unknown>);
          const brief = (tool.name === 'generate_opening_layer' ? prepareOpeningLayerRequest : prepareOpeningImageRequest)(args, ctx.project);
          if (scopeGuard.scopeMapIds?.length && !scopeGuard.scopeAllowsSystem) throw new Error('맵 한정 실행에서 오프닝 리소스를 수정할 수 없습니다. 프로젝트 범위로 실행하세요.');
          if (!options.generateOpeningImage) throw new Error('오프닝 그림 생성 경로가 없습니다. 생성 미완료입니다.');
          const draft = openingImageProject(ctx.project, brief.referenceResourceIds);
          const candidates = tool.name === 'generate_opening_image' ? Math.min(3, Math.max(1, Math.trunc(Number(args.candidates)) || 1)) : 1;
          let critique: StillCritique | undefined;
          let still: CinematicStillResult;
          const thumbs: ActivityVisual[] = [], thumbJobs: Promise<unknown>[] = [];
          const stage = (summary: string): void => emit({ type: 'execution_status', name: 'opening.image.progress', ok: true, summary, data: { toolCallId: id } });
          stage(candidates > 1 ? `오프닝 그림 후보 ${candidates}장을 생성하는 중 (${String(args.angle ?? args.focus ?? '').slice(0, 40)})` : '오프닝 그림을 생성하는 중');
          if (candidates > 1) ({ still, critique } = await generateBestStill(() => options.generateOpeningImage!(draft, args, signal ?? options.signal), candidates, openingProduction.criticContext(args), signal ?? options.signal, {
            stage,
            candidate: (cid, url) => { thumbJobs.push(activityThumbnail(url).then(uploaded => thumbs.push({ kind: 'asset', title: `후보 ${cid}`, caption: '판정 대기', phase: 'draft', target: `candidate:${id}:${cid}`, uploaded })).catch(() => undefined)); },
          }));
          else still = await options.generateOpeningImage(draft, args, signal ?? options.signal);
          signal?.throwIfAborted();
          if (!still.ok) {
            const failure = { ok: false, summary: still.summary };
            recordCall({ toolCallId: id, name: tool.name, args, result: failure });
            throw new Error(still.summary);
          }
          const applied = runTool(ctx, 'upsert_resource', { resource: { id: still.resourceId, name: still.name, kind: 'backdrop', dataUrl: still.dataUrl } });
          const execution = applied.ok ? { ...applied, summary: `그림 ${still.resourceId}를 실제 생성·등록했습니다. 연결 전에 그림을 검토하세요.`, data: { status: 'generated', resourceId: still.resourceId, name: still.name, ...(critique ? { critique: critiqueSummary(critique) } : {}) } } : applied;
          if (critique && applied.ok) openingProduction.critic(still.resourceId, critique.verdict);
          if (critique) stage(`판정 ${critique.verdict} — 선택 ${critique.winnerId}${critique.scores.length ? ` (${critique.scores.map(s => `${s.id}:${(s as { total?: number }).total ?? ''}`).join(' ')})` : ''}`);
          await Promise.all(thumbJobs);
          const finalThumb = await activityThumbnail(still.dataUrl).catch(() => undefined);
          const visuals: ActivityVisual[] = [...thumbs.map(v => v.target.endsWith(`:${critique?.winnerId}`) ? { ...v, caption: '선택됨' } : { ...v, caption: '탈락' }), ...(finalThumb ? [{ kind: 'asset' as const, title: still.name ?? still.resourceId, caption: '최종 선택', phase: 'read' as const, target: `resource:${still.resourceId}`, resourceId: still.resourceId, uploaded: finalThumb }] : [])];
          recordCall({ toolCallId: id, name: tool.name, args, result: execution, visuals });
          if (!execution.ok) throw new Error(execution.summary);
          result = { content: [{ type: 'text', text: JSON.stringify(execution) }], details: execution };
        } else if (tool.name === 'generate_image_asset') {
          if (scopeGuard.scopeMapIds?.length && !scopeGuard.scopeAllowsSystem) throw new Error('맵 한정 실행에서는 새 그림 리소스를 등록할 수 없습니다. 프로젝트 범위로 실행하세요.');
          const hasImgAuth = await hasCodexImageAuth(workerKeyFor(DEFAULT_IMAGE_PROVIDER_ID));
          const pixelOnly = (params as { pixel?: unknown }).pixel === true;
          if (!pixelOnly && !hasImgAuth) {
            const failure = { ok: false, summary: '생성형 이미지 인증(ChatGPT/Codex 로그인)이 없어 그림을 만들지 못했습니다. AI 설정에서 로그인 후 다시 시도하세요.' };
            recordCall({ toolCallId: id, name: tool.name, args: params, result: failure });
            throw new Error(failure.summary);
          }
          emit({ type: 'execution_status', name: 'image.asset.progress', ok: true, summary: `그림 리소스를 생성하는 중 (${String((params as { kind?: unknown }).kind ?? 'picture')})`, data: { toolCallId: id } });
          const outcome = await executeWorkerImageAsset(ctx, params as Record<string, unknown>, {
            generateImage: createWorkerImageGenerator(request, workerKeyFor),
            runTool: (c, n, a) => runTool(c, n, a),
            signal: signal ?? options.signal,
          });
          const visuals: ActivityVisual[] = [];
          if (outcome.execution.ok && outcome.dataUrl && outcome.resourceId) {
            const uploaded = await activityThumbnail(outcome.dataUrl).catch(() => undefined);
            if (uploaded) visuals.push({ kind: 'asset', title: outcome.name ?? outcome.resourceId, caption: '새로 그린 그림', phase: 'read', target: `resource:${outcome.resourceId}`, resourceId: outcome.resourceId, uploaded });
          }
          recordCall({ toolCallId: id, name: tool.name, args: params, result: outcome.execution, ...(visuals.length ? { visuals } : {}) });
          if (!outcome.execution.ok) throw new Error(outcome.execution.summary);
          result = { content: [{ type: 'text', text: JSON.stringify(outcome.execution) }], details: outcome.execution };
        } else if (tool.name === 'generate_battle_backdrop') {
          if (scopeGuard.scopeMapIds?.length && !scopeGuard.scopeAllowsSystem) throw new Error('맵 한정 실행에서는 전투 배경 리소스를 등록할 수 없습니다. 프로젝트 범위로 실행하세요.');
          const hasImgAuth = await hasCodexImageAuth(workerKeyFor(DEFAULT_IMAGE_PROVIDER_ID));
          if (!hasImgAuth) {
            const failure = { ok: false, summary: '생성형 이미지 인증(ChatGPT/Codex 로그인)이 없어 전투 배경을 만들지 못했습니다. 기본 바이옴 배경(battle-scenery-*)을 사용하거나 로그인 후 다시 시도하세요.' };
            recordCall({ toolCallId: id, name: tool.name, args: params, result: failure });
            throw new Error(failure.summary);
          }
          emit({ type: 'execution_status', name: 'battle.backdrop.progress', ok: true, summary: '맵을 참고해 320×180 측면 전투 배경을 생성·도트화하는 중', data: { toolCallId: id } });
          const outcome = await executeWorkerBattleBackdrop(ctx, params as Record<string, unknown>, {
            generateImage: createWorkerImageGenerator(request, workerKeyFor),
            runTool: (c, n, a) => runTool(c, n, a),
            ...(renderToEditor ? { renderMap: (mapId, x, y, w, h) => renderMapRegionImage(ctx.project, { mapId, x, y, w, h }, renderToEditor!, signal ?? options.signal) } : {}),
            signal: signal ?? options.signal,
          });
          const visuals: ActivityVisual[] = [];
          if (outcome.execution.ok && outcome.dataUrl && outcome.resourceId) {
            const uploaded = await activityThumbnail(outcome.dataUrl).catch(() => undefined);
            if (uploaded) visuals.push({ kind: 'asset', title: outcome.name ?? outcome.resourceId, caption: '새로 그린 전투 배경', phase: 'read', target: `resource:${outcome.resourceId}`, resourceId: outcome.resourceId, uploaded });
          }
          recordCall({ toolCallId: id, name: tool.name, args: params, result: outcome.execution, ...(visuals.length ? { visuals } : {}) });
          if (!outcome.execution.ok) throw new Error(outcome.execution.summary);
          result = { content: [{ type: 'text', text: JSON.stringify(outcome.execution) }], details: outcome.execution };
        } else if (tool.name === 'generate_game_over_image') {
          if (scopeGuard.scopeMapIds?.length && !scopeGuard.scopeAllowsSystem) throw new Error('맵 한정 실행에서는 게임오버 배경 리소스를 등록할 수 없습니다. 프로젝트 범위로 실행하세요.');
          const hasImgAuth = await hasCodexImageAuth(workerKeyFor(DEFAULT_IMAGE_PROVIDER_ID));
          if (!hasImgAuth) {
            const failure = { ok: false, summary: '생성형 이미지 인증(ChatGPT/Codex 로그인)이 없어 게임오버 배경을 만들지 못했습니다.' };
            recordCall({ toolCallId: id, name: tool.name, args: params, result: failure });
            throw new Error(failure.summary);
          }
          emit({ type: 'execution_status', name: 'gameover.image.progress', ok: true, summary: '게임오버 배경 그림을 생성하는 중', data: { toolCallId: id } });
          const outcome = await executeWorkerGameOverImage(ctx, params as Record<string, unknown>, {
            generateImage: createWorkerImageGenerator(request, workerKeyFor),
            runTool: (c, n, a) => runTool(c, n, a),
            signal: signal ?? options.signal,
          });
          const visuals: ActivityVisual[] = [];
          if (outcome.execution.ok && outcome.dataUrl && outcome.resourceId) {
            const uploaded = await activityThumbnail(outcome.dataUrl).catch(() => undefined);
            if (uploaded) visuals.push({ kind: 'asset', title: outcome.name ?? outcome.resourceId, caption: '새로 그린 게임오버 배경', phase: 'read', target: `resource:${outcome.resourceId}`, resourceId: outcome.resourceId, uploaded });
          }
          recordCall({ toolCallId: id, name: tool.name, args: params, result: outcome.execution, ...(visuals.length ? { visuals } : {}) });
          if (!outcome.execution.ok) throw new Error(outcome.execution.summary);
          result = { content: [{ type: 'text', text: JSON.stringify(outcome.execution) }], details: outcome.execution };
        } else if (tool.name === 'generate_map_background') {
          // 맵 배경(파노라마) 그림 생성 — 브라우저의 이미지 계정으로 먼 층(+가까운 실루엣 층)을 만들고, 도트·가로 이음매 처리는
          // 브라우저(src/editor/mapPanoramaGeneration.ts)가 한다. 등록·연결은 여기서 실제 도구(upsert_resource·set_map_properties)로 한다.
          const args = prepareMapBackgroundGeneration(ctx.project, params as Record<string, unknown>);
          if (scopeGuard.scopeMapIds?.length && !scopeGuard.scopeAllowsSystem) throw new Error('맵 한정 실행에서는 새 배경 그림 리소스를 등록할 수 없습니다. 프로젝트 범위로 실행하세요.');
          if (!options.generateOpeningImage) throw new Error('그림 생성 경로가 없습니다(편집기 연결 필요). 새 배경 그림을 만들지 못했습니다 — 생성 성공으로 보고하지 마세요.');
          // 플레이어 첫 화면에서 비칠 하늘 높이(px) — 위쪽 빈 줄(비울 사각형 포함) × 칸 크기. 가까운 층 띠를 그 바닥선에 세운다.
          const bgMap = ctx.project.maps[args.mapId]!;
          const tileSize = mapTileSize(bgMap, ctx.project.tilesets[bgMap.tilesetId]);
          const clearRect = args.clearForBackground as { x?: number; y?: number; height?: number } | undefined;
          const clearedTopRows = clearRect && clearRect.y === 0 && typeof clearRect.height === 'number' ? clearRect.height : 0;
          const skyRows = Math.max(emptyTopRows(bgMap), clearedTopRows) || Math.ceil(112 / tileSize);
          const visibleTop = Math.max(32, Math.min(240, skyRows * tileSize));
          // 층들은 동시에 만든다(한 장 수십 초 — 순서대로면 두 배). 먼 층이 실패하면 아무것도 등록하지 않는다.
          // 가까운 층만 실패하면(실루엣이 아닌 그림 등) 먼 층만 연결하고 그 사실을 그대로 알린다.
          emit({ type: 'execution_status', name: 'map.background.progress', ok: true, summary: `맵 배경 그림 ${args.layers.length}장(${args.layers.map(layer => layer === 'far' ? '먼 층' : '가까운 실루엣 층').join('·')})을 만드는 중`, data: { toolCallId: id } });
          const stills = await Promise.all(args.layers.map(layer => options.generateOpeningImage!(openingImageProject(ctx.project, []), { prompt: args.prompt, name: `${args.name}${layer === 'near' ? ' — 가까운 층' : ''}`, panoramaLayer: layer, panoramaView: args.view, panoramaVisibleTop: visibleTop }, signal ?? options.signal)));
          signal?.throwIfAborted();
          const made: { layer: 'far' | 'near'; still: Extract<CinematicStillResult, { ok: true }> }[] = [];
          const dropped: string[] = [];
          for (const [index, layer] of args.layers.entries()) {
            const still = stills[index]!;
            if (!still.ok) {
              if (layer === 'near') { dropped.push(`가까운 실루엣 층은 쓸 수 없어 뺐습니다(${still.summary})`); continue; }
              const failure = { ok: false, summary: `맵 배경 그림 생성 실패(${layer}): ${still.summary} 아무것도 등록·연결하지 않았습니다. 견본(set_map_properties background.preset)으로 대신할지 사용자에게 묻고, 생성 성공으로 보고하지 마세요.` };
              recordCall({ toolCallId: id, name: tool.name, args, result: failure });
              throw new Error(failure.summary);
            }
            made.push({ layer, still });
          }
          for (const { still } of made) {
            const applied = runTool(ctx, 'upsert_resource', { resource: { id: still.resourceId, name: still.name, kind: 'backdrop', dataUrl: still.dataUrl } });
            if (!applied.ok) throw new Error(applied.summary);
          }
          const far = made.find(entry => entry.layer === 'far')!.still, near = made.find(entry => entry.layer === 'near')?.still;
          const horizon = args.view === 'horizon';
          const background = {
            imageId: far.resourceId, fit: 'cover', loopX: true, loopY: !horizon, showInEmptyCells: true,
            ...(horizon ? { scrollX: 0.1 } : { cameraFollow: 0.5 }),
            ...(near ? { layers: [{ imageId: near.resourceId, fit: 'cover', loopX: true, loopY: false, cameraFollow: 0.2 }] } : {}),
            ...(args.motion ? { motion: args.motion } : {}), ...(args.speed !== undefined ? { speed: args.speed } : {}),
          };
          const connected = runTool(ctx, 'set_map_properties', { mapId: args.mapId, background, ...(args.clearForBackground ? { clearForBackground: args.clearForBackground } : {}) });
          if (!connected.ok) throw new Error(`그림은 만들어 등록했지만(${made.map(entry => entry.still.resourceId).join(', ')}) 맵 배경 연결에 실패했습니다: ${connected.summary}`);
          const seen = horizon ? `플레이어 첫 화면에는 그림의 위쪽 ${visibleTop}px(빈 줄 ${Math.round(visibleTop / tileSize)}줄)만 비칩니다. 첨부 그림이 바로 그 첫 화면(가운데 320px 폭, 가까운 층을 겹친 것)이니 이 그림에 보이는 것만 설명하세요 — 그 아래(물·반영·땅)는 타일에 가려 보이지 않습니다.` : '첨부 그림이 첫 화면에 비치는 면입니다. 이 그림에 보이는 것만 설명하세요.';
          const execution = { ...connected, summary: `맵 배경 그림 ${made.length}장(${made.map(entry => `${entry.layer === 'far' ? '먼 층' : '가까운 층'} ${entry.still.resourceId}`).join(', ')})을 실제 생성·등록하고 ${args.mapId} 배경에 연결했습니다 — ${connected.summary}. ${dropped.length ? `${dropped.join(' ')} ` : ''}${seen}`,
            data: { status: 'generated', mapId: args.mapId, resourceIds: made.map(entry => entry.still.resourceId), view: args.view } };
          const visuals: ActivityVisual[] = [];
          for (const { still, layer } of made) {
            const uploaded = await activityThumbnail(still.dataUrl).catch(() => undefined);
            if (uploaded) visuals.push({ kind: 'asset', title: still.name, caption: layer === 'far' ? '먼 층' : '가까운 층', phase: 'read', target: `resource:${still.resourceId}`, resourceId: still.resourceId, uploaded });
          }
          recordCall({ toolCallId: id, name: tool.name, args, result: execution, visuals });
          result = { content: [{ type: 'text', text: JSON.stringify(execution) }], details: execution };
          // 모델에게는 플레이어 첫 화면에 실제로 비치는 부분만 보여 준다 — 전체 그림을 주면 가려진 아래쪽(반영·땅)까지 보고했다(2026-10-22 검수).
          const visible = await composeVisiblePanorama(far.dataUrl, near?.dataUrl, args.view, visibleTop).catch(() => undefined);
          if (visible?.startsWith('data:image/png;base64,')) result.content.push({ type: 'image', mimeType: 'image/png', data: visible.slice(visible.indexOf(',') + 1) });
          emit({ type: 'execution_status', name: 'map.background.delivered', ...imageStatus('생성한 맵 배경 그림을 모델에게 전달했습니다.'), data: { resourceIds: made.map(entry => entry.still.resourceId), toolCallId: id } });
        } else if (tool.name === ITEM_ICON_TOOL) {
          // 이름에 맞는 아이콘 그리기 — 편집기 그림 경로(generateOpeningImage 브로커, data.itemIcon)로 한 장씩 받아 등록·연결한다(scripts/lib/piItemIcons.ts).
          const targets = prepareItemIconTargets(ctx.project, params as Record<string, unknown>);
          if (scopeGuard.scopeMapIds?.length && !scopeGuard.scopeAllowsSystem) throw new Error('맵 한정 실행에서는 아이콘 그림 리소스를 등록할 수 없습니다. 프로젝트 범위로 실행하세요.');
          if (!options.generateOpeningImage) throw new Error('그림 생성 경로가 없습니다(편집기 연결 필요). 아이콘을 그리지 못했습니다 — 대신 쓴 그림이 그대로이니 그렸다고 보고하지 마세요.');
          const say = (summary: string) => emit({ type: 'execution_status', name: 'item.icon.progress', ok: true, summary, data: { toolCallId: id } });
          say(`이름에 맞는 아이콘 ${targets.length}개를 그리는 중: ${targets.map(t => t.name).join(', ')}`);
          const outcomes = await drawItemIcons(targets, { ctx, generate: options.generateOpeningImage, runTool: (c, n, a) => runTool(c, n, a), progress: say, signal: signal ?? options.signal });
          const made = outcomes.filter(o => o.ok);
          const execution = { ok: made.length > 0, summary: itemIconSummary(outcomes), data: { status: made.length === outcomes.length ? 'generated' : made.length ? 'partial' : 'failed', icons: outcomes.map(o => ({ collection: o.target.collection, id: o.target.id, name: o.target.name, ok: o.ok, ...(o.resourceId ? { resourceId: o.resourceId } : {}), ...(o.reason ? { reason: o.reason } : {}) })) } };
          const visuals: ActivityVisual[] = [];
          for (const o of made) { const uploaded = await activityThumbnail(o.dataUrl!).catch(() => undefined); if (uploaded) visuals.push({ kind: 'asset', title: o.target.name, caption: '새로 그린 아이콘', phase: 'read', target: `resource:${o.resourceId}`, resourceId: o.resourceId!, uploaded }); }
          recordCall({ toolCallId: id, name: tool.name, args: params, result: execution, visuals });
          if (!execution.ok) throw new Error(execution.summary);
          result = { content: [{ type: 'text', text: JSON.stringify(execution) }], details: execution };
        } else if (tool.name === APPEARANCE_GENERATION_TOOL) {
          // 얼굴·흉상 칸을 그려 바로 채운다. 외형이 없으면 name 으로 만들고, replace: true 면 기존 칸도 교체한다.
          const { record, slot, expressions, replace, portraitStyle, created } = prepareOrCreateAppearanceGeneration(ctx.project, { slot: 'face', ...(params as Record<string, unknown>) });
          const workerPortraitFallback = !options.generateOpeningImage && await hasCodexImageAuth(workerKeyFor(DEFAULT_IMAGE_PROVIDER_ID));
          if (!options.generateOpeningImage && !workerPortraitFallback) throw new Error('그림 생성 경로가 없습니다(편집기 연결 또는 이미지 로그인 필요). 얼굴을 그리지 못했습니다 — 그렸다고 보고하지 마세요.');
          const workerGenImage = workerPortraitFallback ? createWorkerImageGenerator(request, workerKeyFor) : undefined;
          if (failedWalkChipAppearanceIds.has(record.id)) {
            throw new Error(`외형 ${record.id} 의 걷기 칩 생성이 실패해 원래 칩과 다른 초상을 붙이지 않았습니다.`);
          }
          const requested = [...expressions];
          if (requested.length === 0 && slot === 'face' && !record.face && projectUsesExpressionSets(ctx.project)) {
            requested.push(...defaultDialogueExpressions());
          }
          const emotions: Array<string | undefined> = requested.length ? requested : [undefined];
          const actorIds = Array.isArray((params as { actorIds?: unknown }).actorIds)
            ? (params as { actorIds: unknown[] }).actorIds.filter((id): id is string => typeof id === 'string' && id.trim().length > 0)
            : [];
          // 배우가 이미 걷기 칩을 갖고 있는데 외형에 charset 참조가 비어 있으면 연결해 흉상·스프라이트 외형 일관성을 유지한다(JRPG R6 01·02 P1).
          if (!record.charset && !startedWalkChipAppearanceIds.has(record.id)) {
            const actors = ctx.project.database.actors;
            const trimmedName = record.name.trim();
            const byExplicitId = actorIds.length > 0 ? actors.find((a) => actorIds.includes(a.id)) : undefined;
            const byAppearance = !byExplicitId ? actors.find((a) => a.appearanceId === record.id) : undefined;
            const nameMatches = !byExplicitId && !byAppearance && trimmedName
              ? actors.filter((a) => a.name.trim() === trimmedName)
              : [];
            const linkedActor = byExplicitId ?? byAppearance ?? (nameMatches.length === 1 ? nameMatches[0] : undefined);
            if (linkedActor?.characterResourceId?.trim()) {
              record.charset = { resourceId: linkedActor.characterResourceId.trim(), characterIndex: linkedActor.characterIndex ?? 0 };
            }
          }
          const useCharsetRef = Boolean(record.charset) && !startedWalkChipAppearanceIds.has(record.id);
          const charsetIds = useCharsetRef && record.charset?.resourceId ? [record.charset.resourceId] : [];
          // 흉상(bust)은 고해상도 JRPG 원화를 그린 뒤 portraitStyle('pixel-hd' 144px 고밀도 도트 기본 / 'smooth' 256px)로 후처리한다.
          const style = slot === 'bust' ? 'painted' : inferAppearanceArtStyle(ctx.project);
          const made: { resourceId: string; emotion?: string; dataUrl?: string }[] = [];
          const failures: string[] = [];
          for (const emotion of emotions) {
            const key = (emotion ?? 'base').toLowerCase();
            const existingMap = slot === 'face' ? record.portraitExpressions?.face : record.portraitExpressions?.bust;
            if (!replace && emotion && existingMap?.[emotion]) continue;
            if (!replace && !emotion && record[slot] && requested.length > 0) continue;
            if (portraitDraws >= PORTRAIT_RUN_BUDGET) {
              failures.push(`이번 실행에서 얼굴·흉상을 이미 ${PORTRAIT_RUN_BUDGET}장 그렸습니다(상한).`);
              break;
            }
            portraitDraws += 1;
            let still: CinematicStillResult;
            try {
              const appearancePortrait: AppearancePortraitTarget = {
                name: record.name,
                description: record.description || record.name,
                slot,
                style,
                portraitStyle,
                appearanceId: record.id,
                ...(emotion ? { emotion } : {}),
                ...(useCharsetRef && record.charset ? { charset: record.charset } : {}),
              };
              still = options.generateOpeningImage
                ? await options.generateOpeningImage(openingImageProject(ctx.project, charsetIds), {
                    prompt: `${record.name} portrait`,
                    name: `${record.name} ${slot === 'bust' ? '상반신' : '얼굴'}`,
                    appearancePortrait,
                  }, signal ?? options.signal)
                : await generateAppearancePortraitStill({ ...appearancePortrait, charset: undefined }, {
                    project: ctx.project,
                    generateImage: workerGenImage,
                    references: async () => ({ images: [], identityCount: 0, styleCount: 0 }),
                    signal: signal ?? options.signal,
                  });
            } catch (error) {
              if ((signal ?? options.signal)?.aborted) throw error;
              still = { ok: false, code: 'image-generation-failed', summary: error instanceof Error ? error.message : String(error) };
            }
            const prefix = slot === 'bust' ? 'appearance-bust' : 'appearance-face';
            if (!still.ok || !still.resourceId.startsWith(prefix) || !still.dataUrl?.startsWith('data:image/')) {
              failures.push(still.ok ? '생성기가 초상 그림을 돌려주지 않았습니다' : (still.summary ?? '생성 실패'));
              continue;
            }
            if (/^data:image\/svg/i.test(still.dataUrl)) {
              failures.push('생성된 그림이 SVG 라서 등록하지 않았습니다');
              continue;
            }
            const kind = slot === 'face' ? 'faceset' : 'picture';
            const applied = runTool(ctx, 'upsert_resource', { resource: { id: still.resourceId, name: still.name, kind, dataUrl: still.dataUrl } });
            if (!applied.ok) { failures.push(applied.summary); continue; }
            const draft = cloneProjectSharingSharedDictionaries(ctx.project);
            const live = draft.database.characterAppearances?.find((entry) => entry.id === record.id);
            if (!live) { failures.push('그리는 동안 외형이 지워졌습니다'); continue; }
            const isBase = !emotion || key === 'neutral' || key === 'base';
            if (isBase && (replace || !live[slot])) live[slot] = { resourceId: still.resourceId };
            if (emotion) {
              const sets = live.portraitExpressions ?? (live.portraitExpressions = {});
              const map = { ...(sets[slot] ?? {}), [emotion]: still.resourceId };
              if (isBase) map.base = still.resourceId;
              sets[slot] = map;
            }
            if (slot === 'face') pointPairedFacesAtAppearance(draft, record.id);
            if (actorIds.length) linkActorsToAppearance(draft, record.id, actorIds);
            // 흉상 생성 시 이미 이 외형에 연결됐거나 이름이 같은 배우가 기본 번들 얼굴(easyrpg-*/shared-*/generated-faceset-*)을 쓰고 있으면 새 흉상으로 동기화한다(JRPG R6 03 카시안 P1).
            if (slot === 'bust' && isBase) {
              const targetName = live.name.trim();
              for (const actor of draft.database.actors) {
                const linked = actor.appearanceId === record.id || actorIds.includes(actor.id);
                const sameName = Boolean(targetName && actor.name.trim() === targetName && !actor.appearanceId);
                if (!linked && !sameName) continue;
                if (!actor.appearanceId) actor.appearanceId = record.id;
                const stockFace = !actor.faceResourceId || /^(?:easyrpg-|shared-|generated-faceset-)/u.test(actor.faceResourceId);
                if (stockFace && !live.face?.resourceId) actor.faceResourceId = still.resourceId;
              }
            }
            ctx.project = draft;
            Object.assign(record, live);
            made.push({ resourceId: still.resourceId, emotion, dataUrl: still.dataUrl });
          }
          const slotLabel = slot === 'bust' ? '흉상' : '얼굴';
          const execution = made.length
            ? {
                ok: true,
                summary: `${record.name} ${slotLabel}${made.length > 1 ? ` ${made.length}장` : ''}을 그려 외형 ${record.id} 에 넣었습니다.${created ? ' 외형 레코드를 새로 만들었습니다.' : ''} 배우는 appearanceId 로 잇습니다.${failures.length ? ` 일부 실패: ${failures.join(' / ')}` : ''}`,
                data: { status: failures.length ? 'partial' : 'generated', appearanceId: record.id, slot, resourceIds: made.map((item) => item.resourceId), expressions: made.map((item) => item.emotion ?? 'base') },
              }
            : { ok: false, summary: `${record.name} ${slotLabel}을 그리지 못했습니다: ${failures.join(' / ') || '산출이 없습니다'}. 임시 그림은 등록하지 않았습니다.` };
          const visuals: ActivityVisual[] = [];
          for (const item of made) {
            if (!item.dataUrl) continue;
            const uploaded = await activityThumbnail(item.dataUrl).catch(() => undefined);
            if (uploaded) visuals.push({ kind: 'asset', title: `${record.name} ${slotLabel}${item.emotion ? ` (${item.emotion})` : ''}`, caption: '새로 그린 초상', phase: 'read', target: `resource:${item.resourceId}`, resourceId: item.resourceId, uploaded });
          }
          recordCall({ toolCallId: id, name: tool.name, args: params, result: execution, ...(visuals.length ? { visuals } : {}) });
          if (!execution.ok) throw new Error(execution.summary);
          result = { content: [{ type: 'text', text: JSON.stringify(execution) }], details: execution };
        } else if (tool.name === 'generate_walk_chip' && walkChipStarts >= WALK_CHIP_RUN_BUDGET) {
          // 걷기 칩은 한 장에 5~12분·사용자 계정 한도를 쓴다 — 실행당 상한(이름 붙은 주요 인물만, 2026-11-05 ultrabrain AMEND).
          const failure = { ok: false, summary: `이번 실행에서 걷기 칩을 이미 ${WALK_CHIP_RUN_BUDGET}명 만들기 시작했습니다(상한). 이 인물은 가장 가까운 번들 칩으로 두고 보고에 적으세요.` };
          recordCall({ toolCallId: id, name: tool.name, args: params, result: failure });
          throw new Error(failure.summary);
        } else if (tool.name === 'generate_walk_chip') {
          // 외형 만들기·잇기는 보통 쓰기로 하고, 걷기 칩 생성은 편집기의 공방 작업 줄에 세운다(render_request 'generate_walk_chip'). 작업은 수 분
          // 걸리고 편집기가 끝내면 외형 칩을 바꾼다 — 조수는 기다리지 않는다. 시작이 실패하면 외형 연결을 되돌려 임시 칩에 새 얼굴만 덮어쓰지 않게 한다.
          const beforeWalkChipLink = ctx.project;
          result = await tool.execute(id, params, signal);
          const linked = result.details as { ok?: boolean; summary?: string; data?: { appearanceId?: string; description?: string }; diff?: unknown } | undefined;
          const want = linked?.ok !== false ? linked?.data : undefined;
          if (want?.appearanceId && want.description) {
            const appRecord = ctx.project.database.characterAppearances?.find(entry => entry.id === want.appearanceId);
            const name = appRecord?.name ?? '';
            // 모델이 쓴 짧은 설명(「금발에 붉은 앞치마를 두른 무기 상인」)에는 나이·성별이 없어 char-gen 이 소년을 골랐다(2026-11-05 실측) —
            // 이름·설명에서 역할이 읽히면 그 역할의 영어 생김새(나이·성별·상징 소품)를 덧붙인다.
            const role = characterRoleOf(`${name} ${want.description}`, `${name} ${want.description}`);
            if (role) want.description = `${want.description} — ${characterBrief(name, role)}`.slice(0, 600);
            let started: { ok: boolean; note: string };
            const eventArgs = Array.isArray((params as { events?: unknown })?.events) ? (params as { events: { mapId?: unknown; eventId?: unknown }[] }).events : [];
            try {
              if (!renderToEditor) throw new Error('편집기 연결이 없다');
              await renderToEditor(ctx.project, 'generate_walk_chip', { appearanceId: want.appearanceId, description: want.description, name }, signal ?? options.signal);
              walkChipStarts += 1;
              startedWalkChipAppearanceIds.add(want.appearanceId);
              failedWalkChipAppearanceIds.delete(want.appearanceId);
              for (const ref of eventArgs) {
                if (typeof ref?.mapId === 'string' && typeof ref?.eventId === 'string') failedWalkChipEventKeys.delete(`${ref.mapId}/${ref.eventId}`);
              }
              // 실행 끝 얼굴 그리기(facelessNewAppearances)가 걷기 칩과 같은 보강 설명을 보도록 외형 설명도 맞춘다.
              if (appRecord) appRecord.description = want.description;
              started = { ok: true, note: `편집기 공방 작업 줄에서 걷기 칩을 만들기 시작했다(보통 5~12분). 다 되면 외형 칩이 저절로 바뀌고 이은 배우·이벤트도 함께 바뀐다 — 기다리지 말고 다음 작업을 계속한다.` };
            } catch (error) {
              ctx.project = beforeWalkChipLink;
              failedWalkChipAppearanceIds.add(want.appearanceId);
              for (const ref of eventArgs) {
                if (typeof ref?.mapId === 'string' && typeof ref?.eventId === 'string') failedWalkChipEventKeys.add(`${ref.mapId}/${ref.eventId}`);
              }
              started = { ok: false, note: `걷기 칩 생성을 시작하지 못해(${error instanceof Error ? error.message : String(error)}) 외형 연결을 되돌리고 원래 칩·짝 얼굴을 유지했습니다 — 사용자에게 알린다.` };
            }
            const execution = started.ok
              ? { ...linked, ok: true, summary: `${linked?.summary ?? ''} ${started.note}`.trim(), data: { ...want, status: 'generating' as const } }
              : { ok: false, summary: started.note, data: { status: 'failed' as const, error: started.note } };
            if (!started.ok) {
              pendingSummaries.set(id, { ok: false, summary: trimText(started.note, 400), result: activityPayload(execution) });
            }
            emit({ type: 'execution_status', name: 'walkchip.started', ok: started.ok, summary: started.note, data: { toolCallId: id, ...(started.ok ? { appearanceId: want.appearanceId } : {}) } });
            result = { content: [{ type: 'text', text: JSON.stringify(execution) }], details: execution };
          }
        } else result = await tool.execute(id, params, signal);
      }
      if (lockRegion && beforeRegionCheck && accepted === beforeAccepted && ctx.project !== beforeRegionCheck) {
        const violation = findRegionWriteViolation(beforeRegionCheck, ctx.project, lockRegion, tool.name, turnStartMapIds);
        if (violation) {
          ctx.project = beforeRegionCheck;
          emit({ type: "execution_status", name: "region_guard", ok: false, summary: violation.summary, data: { toolCallId: id } });
          throw new Error(JSON.stringify(violation));
        }
      }
      if (tool.name === 'show_opening_image' || tool.name === 'generate_opening_image' || tool.name === 'generate_opening_layer') {
        if (!renderToEditor) throw new Error('오프닝 그림 시각 전달 경로가 없습니다. 시각 검토 미완료입니다.');
        const data = (result.details as { data?: { resourceId?: string } } | undefined)?.data;
        const png = await renderToEditor(openingImageProject(ctx.project, data?.resourceId ? [data.resourceId] : []), 'show_opening_image', data, signal ?? options.signal);
        if (!png) throw new Error('오프닝 그림을 모델에게 전달하지 못했습니다.');
        result.content.push({ type: 'image', mimeType: 'image/png', data: png });
        if (data?.resourceId) {openingProduction.saw(ctx.project, data.resourceId);monsterGameProduction.saw(ctx.project, data.resourceId);}
        emit({ type: 'execution_status', name: 'opening.image.delivered', ...imageStatus('실제 오프닝 그림을 모델에게 전달했습니다.'), data: { resourceId: data?.resourceId, toolCallId: id } });
      }
      if (tool.name === 'preview_opening_reference') {
        if (!renderToEditor) throw new Error('참고 프레임 전달 경로 없음.');
        const data = (result.details as { data?: unknown } | undefined)?.data;
        const png = await renderToEditor(openingImageProject(ctx.project, []), tool.name, data, signal ?? options.signal);
        if (!png) throw new Error('참고 프레임을 모델에게 전달하지 못했습니다.');
        result.content.push({ type: 'image', mimeType: 'image/png', data: png });
      }
      if (tool.name === 'preview_opening_animatic') {
        if (!renderToEditor) throw new Error('애니메틱 프레임 전달 경로가 없습니다.');
        const data = (result.details as { data?: { shotId: string; atMs: number[]; resourceIds: string[] } } | undefined)?.data;
        if (!data) throw new Error('애니메틱 프레임 요청 없음.');
        const png = await renderToEditor(openingImageProject(ctx.project, data.resourceIds), tool.name, data, signal ?? options.signal);
        if (!png) throw new Error('애니메틱 프레임을 모델에게 전달하지 못했습니다.');
        result.content.push({ type: 'image', mimeType: 'image/png', data: png });
        const measurements = await options.measureToolRender?.(openingImageProject(ctx.project, data.resourceIds), tool.name, data, signal ?? options.signal).catch(() => null);
        if (measurements) result.content.push({ type: 'text', text: measurements });
        openingProduction.sawAnimatic(ctx.project, data.shotId, data.atMs);
        emit({ type: 'execution_status', name: 'opening.animatic.delivered', ok: true, summary: `실제 합성 시간 표본을 모델에게 전달했습니다.${measurements ? ` ${measurements.slice(0, 220)}` : ''}`, data: { shotId: data.shotId, atMs: data.atMs, toolCallId: id, measured: Boolean(measurements) } });
      }
      if (tool.name === "show_map_region" || (tool.name === "inspect_interior_layout" && renderToEditor)) {
        if (!renderToEditor) throw new Error("맵 이미지 전달 경로가 없습니다. 배열만으로 시각 검토를 완료할 수 없습니다.");
        const inspectedMap = tool.name === 'inspect_interior_layout' ? ctx.project.maps[String((params as { mapId?: unknown }).mapId)] : undefined;
        const data = inspectedMap ? { mapId: inspectedMap.id, x: 0, y: 0, w: inspectedMap.width, h: inspectedMap.height } : (result.details as { data?: unknown } | undefined)?.data;
        // inspect_interior_layout 은 좌표만 있다 — 칸 배열을 붙여 그린다(좌표만 넘기면 렌더러가 거절한다).
        const png = inspectedMap
          ? await renderMapRegionImage(ctx.project, { mapId: inspectedMap.id, x: 0, y: 0, w: inspectedMap.width, h: inspectedMap.height }, renderToEditor, signal ?? options.signal)
          : await renderToEditor(cloneProjectSharingSharedDictionaries(ctx.project), tool.name, data, signal ?? options.signal);
        result.content.push({ type: "image", mimeType: "image/png", data: png });
        // 손 도트 실내(방 짓기 역할표 칩셋)는 칸 번호로 고치지 않는다(평면·가구 인자로 다시 짓는다) — 그림을 함께 보냈으면 칸 번호 배열(맵 하나 7천 자 안팎)을 뺀다.
        // 2026-10-22 다듬기 실행: show_map_region 18번 결과 글 13만 자가 대부분 이 배열이었다.
        const shownMap = tool.name === "show_map_region" && data && typeof data === "object" ? ctx.project.maps[String((data as { mapId?: unknown }).mapId)] : undefined;
        if (png && shownMap && roomSpecOf(ctx.project.tilesets[shownMap.tilesetId])) {
          for (const [index, part] of result.content.entries()) {
            if (part.type !== "text") continue;
            try {
              const parsed = JSON.parse(part.text) as { data?: Record<string, unknown> };
              if (!parsed.data || !Array.isArray(parsed.data.lower)) continue;
              const { lower: _l, upper: _u, layer2: _2, layer4: _4, shadow: _s, blockedCells, ...rest } = parsed.data;
              parsed.data = { ...rest, blockedCount: Array.isArray(blockedCells) ? blockedCells.length : 0, note: "손 도트 실내 — 칸 번호 배열은 뺐다(그림을 본다). 고칠 때는 build_hand_interior_room 인자로." };
              result.content[index] = { type: "text", text: JSON.stringify(parsed) };
            } catch { /* JSON 이 아니면 그대로 */ }
          }
        }
        if (png && data && typeof data === "object") interiorCompletion.recordPreview(ctx.project, data);
        const region = data && typeof data === 'object' ? data as Record<string, unknown> : {};
        options.onEvent?.({ type: "execution_status", name: "map.image.delivered", ...imageStatus("현재 초안 이미지를 모델 도구 응답에 포함했습니다."), data: { toolCallId: id, base64Length: png.length,
          ...Object.fromEntries(['mapId', 'x', 'y', 'w', 'h'].map(key => [key, region[key]])) } });
      }
      if (tool.name === "show_spatial_design") {
        // 오브젝트 그림 — 편집기 렌더러가 칸 배열(또는 공용 미리보기)을 PNG 로 그린다. 그림 없이 이름만으로 고르지 않게 한다.
        if (!renderToEditor) throw new Error("오브젝트 그림 전달 경로가 없습니다.");
        const data = (result.details as { data?: unknown } | undefined)?.data;
        const png = await renderToEditor(cloneProjectSharingSharedDictionaries(ctx.project), tool.name, data, signal ?? options.signal);
        result.content.push({ type: "image", mimeType: "image/png", data: png });
      }
      const charsetResult = result.details as ToolResult;
      const candidates = charsetPreviewCandidates(tool.name, charsetResult?.data);
      if (candidates.length) {
        if (!renderToEditor) throw new Error('캐릭터 칩 이미지 전달 경로가 없습니다. 텍스트만으로 외형 선택을 승인할 수 없습니다.');
        const png = await renderToEditor(cloneProjectSharingSharedDictionaries(ctx.project), tool.name, { charsetCandidates: candidates }, signal ?? options.signal);
        if (!png) throw new Error('캐릭터 칩 미리보기 이미지가 비었습니다.');
        // Gemini joins all text blocks in a function response. Keep one complete
        // JSON envelope so both the model and the delivery gate can read it.
        const textIndex = result.content.findIndex(part => part.type === 'text');
        const textPart = result.content[textIndex];
        if (!textPart || textPart.type !== 'text') throw new Error('캐릭터 검색 결과 텍스트가 없습니다.');
        result.content[textIndex] = { type: 'text', text: JSON.stringify({ ...JSON.parse(textPart.text),
          imageLegend: `실제 칩 그림의 번호는 왼쪽 위부터 행 순서입니다. ${candidates.map((row, i) => `${i + 1}: ${row.label} (${row.selectionId})`).join(' / ')}` }) };
        result.content.push({ type: 'image', mimeType: 'image/png', data: png });
        charsetGate.offer(tool.name, charsetResult, png);
        emit({ type: 'execution_status', name: 'charset.image.delivered', ...imageStatus('검색 후보의 실제 캐릭터 칩 이미지를 모델 입력에 포함했습니다.'), data: { toolCallId: id, selectionIds: candidates.map(row => row.selectionId), base64Length: png.length } });
      }
      if (tool.name === 'show_title_opening') {
        const ids = presentationArtImages(ctx.project).map(image => image.resourceId);
        // Count the image parts actually returned, not metadata or an authored success claim.
        if (ids.length !== result.content.filter(part => part.type === 'image').length) throw new Error('타이틀/오프닝 그림 전달이 일치하지 않습니다.');
        for (const resourceId of presentationArtIds(ctx.project).filter(resourceId => !ids.includes(resourceId))) {
          if (!renderToEditor) throw new Error('타이틀/오프닝 그림을 실제 자산 저장소에서 읽을 경로가 없습니다.');
          const png = await renderToEditor(cloneProjectSharingSharedDictionaries(ctx.project), tool.name, { resourceId }, signal ?? options.signal);
          result.content.push({ type: 'text', text: resourceId }, { type: 'image', mimeType: 'image/png', data: png });
          ids.push(resourceId);
        }
        // 연결된 오프닝 그림을 실제로 본 것도 오프닝 제작 확인으로 친다 — 첫 제작 타이틀·오프닝 단계의 확인 도구가 이것이다.
        for (const resourceId of ids) openingProduction.saw(ctx.project, resourceId);
        emit({ type: 'execution_status', name: 'presentation.image.delivered',
          ...imageStatus('연결된 타이틀·오프닝 원화를 모델 도구 응답에 포함했습니다.'), data: { toolCallId: id, resourceIds: ids } });
      }
      if ((tool.concurrency === "exclusive" || tool.name === APPEARANCE_GENERATION_TOOL) && request.applyMode !== "step") await checkpoint(tool.name, tool.name, signal);
      return result;
    },
  });
  const registryTools = createPiToolset(ctx, {
    domains: isLeadOrchestrator || request.initialToolNames ? undefined : request.toolDomains,
    readOnly: isReadOnly,
    toolNames: isLeadOrchestrator
      ? LEAD_READ_TOOL_NAMES
      : request.initialToolNames
        ? allowedDefinitions.filter(tool => request.initialToolNames!.includes(tool.name) || TILESET_REFERENCE_READ_TOOLS.some(name => name === tool.name)).map(tool => tool.name)
        : options.toolNames,
    onCall: recordCall,
    referenceGate,
    charsetGate,
    findToolsCallable,
    eventAssistChat: eventAssistChat as never,
    ...scopeGuard,
  });
  const stripLeadOptionalNulls = (tool: PiToolShape, rawParams: unknown): unknown => {
    if (!rawParams || typeof rawParams !== "object" || Array.isArray(rawParams)) return rawParams;
    const schema = tool.parameters as { required?: readonly string[] } | undefined;
    const required = new Set(schema?.required ?? []);
    return Object.fromEntries(
      Object.entries(rawParams as Record<string, unknown>).filter(([key, value]) => !(value === null && !required.has(key))),
    );
  };
  const leadToolSummary = (name: string, details: unknown): string => {
    const rec = details && typeof details === "object" ? (details as Record<string, unknown>) : {};
    if (name === "delegate_worker") {
      const title = typeof rec.title === "string" ? rec.title : "";
      const workerId = typeof rec.workerId === "string" ? rec.workerId : "";
      const mapLabel = typeof rec.mapName === "string" && rec.mapName
        ? rec.mapName
        : (typeof rec.mapId === "string" ? rec.mapId : "프로젝트 전체");
      return `워커 위임: ${title || workerId} (${mapLabel})`;
    }
    if (name === "list_workers") {
      const count = typeof rec.count === "number" ? rec.count : 0;
      const total = typeof rec.total === "number" ? rec.total : count;
      return `워커 ${count}건 조회 (전체 ${total}건)`;
    }
    if (name === "inspect_worker") {
      const worker = rec.worker && typeof rec.worker === "object" ? (rec.worker as Record<string, unknown>) : {};
      const title = typeof worker.title === "string" ? worker.title : (typeof worker.workerId === "string" ? worker.workerId : "");
      const status = typeof worker.status === "string" ? worker.status : "";
      return `워커 상세 조회: ${title}${status ? ` (${status})` : ""}`;
    }
    if (name === "cancel_worker") {
      const workerId = typeof rec.workerId === "string" ? rec.workerId : "";
      return `워커 취소 요청: ${workerId}`;
    }
    return "";
  };
  const wrapLeadTool = (tool: PiToolShape): PiToolShape => withConcurrency({
    ...tool,
    prepareArguments(rawParams: unknown) {
      const cleaned = stripLeadOptionalNulls(tool, rawParams);
      return validateToolArguments(tool as never, { type: "toolCall", id: "prepare", name: tool.name, arguments: cleaned as Record<string, unknown> } as never);
    },
    async execute(id, params, signal) {
      const cleaned = stripLeadOptionalNulls(tool, params);
      try {
        const result = await tool.execute(id, cleaned, signal);
        pendingSummaries.set(id, {
          ok: true,
          summary: trimText(leadToolSummary(tool.name, result.details), 400),
          result: result.details,
        });
        return result;
      } catch (error) {
        const message = error instanceof Error ? error.message : String(error);
        pendingSummaries.set(id, { ok: false, summary: trimText(message, 400), result: { ok: false, error: message } });
        throw error;
      }
    },
  } as PiToolShape);
  const leadTools = isLeadOrchestrator
    ? createLeadOrchestratorTools(ctx.project, request.leadWorkers ?? [], (action) => {
        emit({ type: "lead_action", action });
      }).map(wrapLeadTool)
    : [];
  // 레지스트리 쪽 web_search 는 순수 핸드오프라 네트워크가 없다 — 아래 실제 실행 셰이프가 대신한다.
  // 둘을 함께 선언하면 같은 이름이 두 번 나가고 어느 쪽이 도는지가 순서에 달린다.
  tools.push(
    ...registryTools.filter(tool => tool.name !== WEB_SEARCH_TOOL && !PI_PRESENTATION_GENERATORS.some(name => name === tool.name)).map(wrapTool),
    ...leadTools,
    ...(options.extraTools ?? []).map(withConcurrency),
  );
  // v2 동사 — wrapTool 을 거쳐 쓰기마다 체크포인트(실시간 적용·시공 재생)가 v1 과 같은 길로 간다.
  // 검토자 칸(request.assistantRoles.advisor) — 주 모델과 다른 모델로 따로 부른다. 키가 없는 계정이면 주 모델로 물러난다(작문과 같은 관례).
  const advisorRole = request.assistantRoles?.advisor && request.assistantRoles.advisor !== "off" ? request.assistantRoles.advisor : undefined;
  const advisorCli = advisorRole ? localCliIdOf(advisorRole.provider) : undefined;
  const advisorKey = advisorRole ? options.providerApiKeys?.[advisorRole.provider] ?? (advisorRole.provider === request.provider ? options.apiKey : undefined) : undefined;
  const advisorChat = advisorRole && (advisorCli || advisorKey) ? async (messages: readonly unknown[], signal?: AbortSignal): Promise<string> => {
    const t0 = Date.now();
    sideUsage.calls += 1;
    try {
      if (advisorCli) return await localCliChat(advisorCli, advisorRole.model, addSideUsage)(messages, signal ?? options.signal);
      const result = await completeProvider(advisorRole.provider, { model: advisorRole.model, max_tokens: 8192, messages },
        { apiKey: advisorKey!, ...(signal ?? options.signal ? { signal: signal ?? options.signal } : {}) });
      const reported = (result.completion as { usage?: { prompt_tokens?: number; completion_tokens?: number } }).usage;
      if (reported) addSideUsage({ input: reported.prompt_tokens ?? 0, output: reported.completion_tokens ?? 0 });
      const content = result.completion.choices[0]?.message.content;
      return typeof content === "string" ? content : "";
    } finally { sideUsage.ms += Date.now() - t0; }
  } : undefined;
  // 리드(OPRN_V2_SPLIT, src/ai/v2/turn/split.ts) — v2 에서만. 주 모델이 워커가 되고 리드는 계획·단계 검토만 한다. 사용량은 leadUsage 로 따로.
  // 환경 변수가 없으면 편집기 엔진 선택의 팀장(request.lead — Claude 구독 첫 실행 기본값 Opus 팀장 + Haiku 워커).
  const split = options.v2 ? resolveSplitConfig(process.env.OPRN_V2_SPLIT, request.lead) : undefined;
  const leadCli = split ? localCliIdOf(split.lead.provider) : undefined;
  const leadKey = split && !leadCli ? options.providerApiKeys?.[split.lead.provider] ?? (split.lead.provider === request.provider ? options.apiKey : undefined) : undefined;
  if (split && !leadCli && !leadKey) emit({ type: "execution_status", name: "v2.split.no_key", ok: false, summary: `리드 ${split.lead.provider}/${split.lead.model} 계정 키가 이 실행에 없음 — 나누지 않고 주 모델 혼자 한다` });
  const leadUsage = { calls: 0, ms: 0, input: 0, output: 0, cacheRead: 0, cacheWrite: 0, costUsd: 0, inChars: 0, outChars: 0 };
  const leadChatRaw = split && (leadCli || leadKey) ? async (messages: readonly unknown[], signal?: AbortSignal): Promise<string> => {
    const t0 = Date.now();
    const inChars = JSON.stringify(messages).length;
    const got = { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 };
    const onUsage = (u: { input?: number; output?: number; cacheRead?: number; cacheWrite?: number }, costUsd?: number) => {
      got.input += u.input ?? 0; got.output += u.output ?? 0; got.cacheRead += u.cacheRead ?? 0; got.cacheWrite += u.cacheWrite ?? 0;
      if (costUsd) leadUsage.costUsd += costUsd;
    };
    let text = "";
    try {
      if (leadCli) text = await LOCAL_CLI_ADAPTERS[leadCli].complete(localCliPromptText(messages), { binary: localCliBinary(leadCli), model: split.lead.model, ...(split.lead.effort ? { effort: split.lead.effort } : {}), ...(signal ?? options.signal ? { signal: signal ?? options.signal } : {}), onUsage });
      else {
        const result = await completeProvider(split.lead.provider, { model: split.lead.model, max_tokens: 8192, messages, ...(split.lead.effort ? { reasoning: { effort: split.lead.effort } } : {}) }, { apiKey: leadKey!, ...(signal ?? options.signal ? { signal: signal ?? options.signal } : {}) });
        const reported = (result.completion as { usage?: { prompt_tokens?: number; completion_tokens?: number } }).usage;
        if (reported) onUsage({ input: reported.prompt_tokens ?? 0, output: reported.completion_tokens ?? 0 });
        const content = result.completion.choices[0]?.message.content;
        text = typeof content === "string" ? content : "";
      }
      return text;
    } finally {
      const ms = Date.now() - t0;
      leadUsage.calls += 1; leadUsage.ms += ms; leadUsage.inChars += inChars; leadUsage.outChars += text.length;
      leadUsage.input += got.input; leadUsage.output += got.output; leadUsage.cacheRead += got.cacheRead; leadUsage.cacheWrite += got.cacheWrite;
      if (process.env.OPRN_CALL_LOG) {
        try { appendFileSync(process.env.OPRN_CALL_LOG, `${JSON.stringify({ ts: new Date().toISOString(), role: "lead", model: split.lead.model, provider: split.lead.provider, ms, totalChars: inChars, out: { text: text.length }, usage: got })}\n`); } catch { /* 기록 실패는 실행을 바꾸지 않는다 */ }
      }
    }
  } : undefined;
  // 리드가 한 번 실패하면(모델 없음·요금제에 없는 모델·연결 오류) 이 실행 동안 끄고 워커 혼자 한다(src/ai/v2/turn/split.ts guardLeadChat).
  const leadChat = leadChatRaw ? guardLeadChat(leadChatRaw, (signal) => Boolean((signal ?? options.signal)?.aborted)) : undefined;
  // 재주입 차례·첫 요청: 다음 지시의 첫 모델 호출 하나만 도구 호출을 강제한다(아래 Agent 의 getToolChoice 가 한 번 쓰고 내린다).
  // 문자열이면 그 도구 하나(v2 첫 호출 todo init — omo first-turn), true 면 «required».
  let forceToolTurn: boolean | string = false;
  // 다음 후속 지시 앞에서 대화 기록을 비운다(J78) — 아래 v2 후속 고리가 한 번 쓰고 내린다.
  let freshContextNext = false;
  // 모델 대화가 비워진 횟수(새 CLI 대화·기록 비우기) — v2 가 기록으로 준 지식 카드를 다시 줄지 본다(env.contextEpoch).
  let contextEpoch = 0;
  // H3 다음 호출 우선(src/ai/v2/loop/nextCall.ts): 코어의 SoftToolRequirement — 알림 한 번, 그래도 다른 도구면 그 도구를 강제(최대 2번).
  // 코어는 강제 3번째에 실행을 던져 끝내므로 getToolChoice 가 3번 내준 뒤에는 내린다.
  let lastContextTrim = 0;
  let softPref: { id: string; toolName: string; reminder: string; served: number; reminded: boolean } | undefined;
  let softSeq = 0;
  // v2 필요할 때 싣는 도구(src/ai/v2/tools/toolExposure.ts): 강제·우선할 도구나 load_tools 가 고른 도구를 다음 호출 전에 선언한다(in-place push).
  const ensureV2Tool = (name: string): void => {
    if (exposed.has(name)) return;
    const lazy = options.v2?.lazyTool?.(name);
    if (lazy) declare(wrapTool(lazy));
  };
  const canGenerateImages = !isLeadOrchestrator && !isReadOnly && await hasCodexImageAuth(workerKeyFor(DEFAULT_IMAGE_PROVIDER_ID));
  const resolvedModelId = String((model as { id?: unknown }).id ?? "").trim()
    || getOhMyPiProvider(request.provider)?.defaultModel?.trim()
    || undefined;
  const v2Env: PiAssistantV2Env | undefined = options.v2 ? {
    ctx, request, emit, record: recordCall,
    runBase: () => runBase,
    ...(resolvedModelId ? { modelId: resolvedModelId } : {}),
    requireToolNextTurn: (toolName?: string) => { if (toolName) ensureV2Tool(toolName); forceToolTurn = toolName ?? true; },
    preferToolNextTurn: (toolName: string, reminder: string) => { ensureV2Tool(toolName); softPref = { id: `v2-next-${++softSeq}`, toolName, reminder, served: 0, reminded: false }; },
    declareTool: (tool: PiToolShape) => { if (!exposed.has(tool.name)) declare(wrapTool(tool)); },
    // 로컬 CLI 는 대화 중 도구 목록을 고정한다(cliToolFreeze.ts) — 실은 도구는 call_tool 로 부른다.
    ...(localCli && cliToolFreezeOn() ? { lazyToolsVia: CLI_CALL_TOOL } : {}),
    clearToolPreference: () => { softPref = undefined; },
    freshContextNextTurn: () => { freshContextNext = true; },
    contextEpoch: () => contextEpoch,
    checkpoint: (label: string) => request.applyMode !== "step" ? checkpoint(label, label, options.signal) : Promise.resolve(),
    sideChat: async (messages, signal) => {
      const reply = await eventAssistChat(null, { messages, ...(signal ?? options.signal ? { signal: signal ?? options.signal } : {}) });
      return typeof reply.message.content === "string" ? reply.message.content : "";
    },
    // 그림 생성(generate_art): Codex 이미지 인증이 준비돼 있을 때만 생성기를 준다 — 인증이 없으면 사전 판별로 무생성 경로를 탄다.
    canGenerateImages,
    ...(canGenerateImages ? { generateImage: createWorkerImageGenerator(request, workerKeyFor) } : {}),
    ...(advisorChat ? { advisorChat, advisorModel: `${advisorRole!.provider}/${advisorRole!.model}` } : {}),
    ...(leadChat ? { leadChat, leadModel: `${split!.lead.provider}/${split!.lead.model}${split!.lead.effort ? `@${split!.lead.effort}` : ""}` } : {}),
    ...(renderToEditor ? { renderArt: async (art: { resourceId: string } | { shotId: string; atMs: readonly number[] }) => {
      const ids = "resourceId" in art ? [art.resourceId] : animaticResourceIdsFor(ctx.project, art.shotId);
      const tool = "resourceId" in art ? "show_opening_image" : "preview_opening_animatic";
      const data = "resourceId" in art ? { resourceId: art.resourceId } : { shotId: art.shotId, atMs: [...art.atMs], resourceIds: ids, bare: true };
      const png = await renderToEditor!(openingImageProject(ctx.project, ids), tool, data, options.signal);
      return png.startsWith("data:") ? png : `data:image/png;base64,${png}`;
    } } : {}),
    roleChat: async (role: { provider: string; model: string; effort?: "low" | "medium" | "high" }, messages: readonly unknown[], signal?: AbortSignal): Promise<string> => {
      const t0 = Date.now();
      sideUsage.calls += 1;
      try {
        const cli = localCliIdOf(role.provider);
        // 강도도 넘긴다 — 화면 검수의 Claude 검수자는 조수 기본(Sonnet 5.5 · high)이다(src/ai/v2/judge/vqa.ts LOCAL_CLI_REVIEWERS).
        if (cli) return await localCliChat(cli, role.model, addSideUsage, role.effort)(messages, signal ?? options.signal);
        const key = options.providerApiKeys?.[role.provider] ?? (role.provider === request.provider ? options.apiKey : undefined);
        if (!key) throw new Error(`${role.provider} 계정 키가 이 실행에 없음`);
        const result = await completeProvider(role.provider, { model: role.model, max_tokens: 8192, messages, ...(role.effort ? { reasoning: { effort: role.effort } } : {}) }, { apiKey: key, ...(signal ?? options.signal ? { signal: signal ?? options.signal } : {}) });
        const reported = (result.completion as { usage?: { prompt_tokens?: number; completion_tokens?: number } }).usage;
        if (reported) addSideUsage({ input: reported.prompt_tokens ?? 0, output: reported.completion_tokens ?? 0 });
        const content = result.completion.choices[0]?.message.content;
        return typeof content === "string" ? content : "";
      } finally { sideUsage.ms += Date.now() - t0; }
    },
    keyedProviders: new Set([...Object.entries(options.providerApiKeys ?? {}).filter(([, key]) => Boolean(key)).map(([id]) => id), ...(options.apiKey ? [request.provider] : []), ...(localCliIdOf(request.provider) ? [request.provider] : [])]),
    ...(renderToEditor ? { render: async (mapId: string, x: number, y: number, w: number, h: number) => `data:image/png;base64,${await renderMapRegionImage(ctx.project, { mapId, x, y, w, h }, renderToEditor!, options.signal)}` } : {}),
    readPublicAsset: readPublicAssetDataUrl,
    combinePictures: combinePngDataUrls,
    ...(/^(one|each|none)$/u.test(process.env.OPRN_ROOM_PARTS_PICTURES ?? "") ? { roomPartsPictures: process.env.OPRN_ROOM_PARTS_PICTURES as "one" | "each" | "none" } : {}),
    ...(/^(slim|full)$/u.test(process.env.OPRN_ROOM_PARTS_TEXT ?? "") ? { roomPartsText: process.env.OPRN_ROOM_PARTS_TEXT as "slim" | "full" } : {}),
    ...(options.signal ? { signal: options.signal } : {}),
    toolsetOptions: { referenceGate, charsetGate, findToolsCallable, eventAssistChat: eventAssistChat as never, ...scopeGuard },
  } : undefined;
  if (options.v2 && v2Env) tools.push(...options.v2.tools(v2Env).map(wrapTool));
  for (const tool of tools) exposed.add(tool.name);
  // 인게임 오프닝(시작 맵 컷신)은 애니메틱·그림책 도구 40여 개가 필요 없다 — 다 내보내면 도구 목록이 20만 자를 넘어 로컬 CLI 세션이 문맥을 채우고 멈췄다
  // (2026-10-22 실측: 컷신 요청이 도구 102개·목록 198K 자로 세 번 자동 압축 뒤 끝났다). 그 밖의 도구는 find_tools 로 부른다.
  const IN_GAME_OPENING_TOOLS = ['get_opening', 'set_opening', 'author_opening_stage', 'configure_opening_entry', 'script_cutscene', 'script_cutscene_staged', 'read_directing_guide', 'show_map_region', 'upsert_event', 'generate_title_art', 'generate_art', 'get_title_screen', 'set_title_screen', 'set_game_audio'];
  if (openingProduction.requested) for (const name of openingProduction.inGame ? IN_GAME_OPENING_TOOLS : ['recommend_opening_engine', 'compose_3d_opening', 'compose_opening', 'author_opening_stage', 'make_opening_storybook', 'generate_art', 'plan_opening', 'show_opening_image', 'get_opening', 'review_opening', 'list_opening_media', 'generate_opening_image', 'set_opening', 'edit_opening', 'get_animatic_capabilities', 'get_opening_references', 'preview_opening_reference', 'configure_opening_entry', 'create_opening_animatic_shot', 'place_opening_background', 'upsert_opening_layer', 'remove_opening_layer', 'animate_opening_layer', 'apply_opening_motion', 'animate_opening_camera', 'set_opening_transition', 'upsert_opening_audio_cue', 'remove_opening_audio_cue', 'retime_opening_shot', 'inspect_opening_timeline', 'preview_opening_animatic', 'generate_opening_layer', 'set_opening_pixel_grid', 'set_opening_region_loop', 'upsert_opening_light_fx', 'upsert_opening_emote', 'set_opening_caption', 'apply_opening_walk', 'place_opening_charset_actor', 'get_opening_direction', 'get_music_composer', 'compose_music', 'get_music_score', 'set_game_audio', 'generate_title_art', 'get_title_screen', 'set_title_screen', 'show_title_opening', 'run_ffmpeg', 'generate_original_bgm', 'generate_original_se', 'script_cutscene', 'script_cutscene_staged', 'read_directing_guide', 'show_map_region', 'upsert_event']) {
    const shape = shapeFor(name); if (shape) declare(shape);
  }
  if (!isLeadOrchestrator && !openingProduction.requested && !isReadOnly && (romanceProduction.requested || requestsFullGameOpeningProduction(request.task) || /plan_opening|set_opening|create_opening_animatic_shot|set_opening_pixel_grid|오프닝|opening\b/iu.test(request.task))) {
    for (const name of OPENING_ANIMATIC_AUTHORING_TOOLS) { const shape = shapeFor(name); if (shape) declare(shape); }
  }
  if (!isLeadOrchestrator && monsterGameProduction.requested) for (const name of MONSTER_GAME_INITIAL_TOOLS) { const shape=shapeFor(name);if(shape)declare(shape); }
  if (!isLeadOrchestrator && /npc|주민|인물|배치|순찰|움직/iu.test(request.task)) for(const name of ['read_npc_layout','configure_npc_patrol']) {const shape=shapeFor(name);if(shape)declare(shape);}
  if (!isLeadOrchestrator && GAME_SYSTEM_REQUEST_PATTERN.test(request.task)) for (const name of ['read_game_systems','set_sell_prices','configure_shop_presentation','configure_field_menu','set_dialogue_system','set_vn_extras','set_vn_look','configure_monster_campaign','configure_monster_system','review_game_systems','get_music_composer','compose_music','get_music_score','set_game_audio']) { const shape = shapeFor(name); if(shape) declare(shape); }
  if (!isLeadOrchestrator) for (const name of PI_PRESENTATION_GENERATORS) {
    if (!registryTools.some(tool => tool.name === name)) continue;
    const shape = shapeFor(name);
    if (shape) declare(shape);
  }
  if (!isLeadOrchestrator && !localCli && allowedDefinitions.some(tool => tool.name === WEB_SEARCH_TOOL)) {
    // 비-CLI 경로에서는 Codex 자격이 없어도 선언한다 — 툴이 실패 이유를 말하는 편이 "없는 툴" 보다 정직하다.
    // 로컬 CLI 경로는 각 CLI 내장 웹 검색(nativeCliWebSearch)을 쓰므로 MCP web_search 를 중복 노출하지 않는다.
    declare(wrapTool(createWebSearchTool({ codexApiKey: options.codexApiKey, onCall: recordCall })));
  }
  if (incremental && request.applyMode === "step") tools.push(wrapTool({
    name: "finish_stage", label: "단계 적용",
    concurrency: "exclusive",
    description: "지형·건물/길·NPC/이벤트 등 의미 있는 한 단계를 마친 뒤 호출한다. 사용자 승인 전에는 다음 단계로 진행하지 않는다.",
    parameters: { type: "object", properties: { title: { type: "string" } }, required: ["title"] },
    async execute(_id, params, signal) {
      await checkpoint(String((params as { title?: string }).title || "작업 단계"), "finish_stage", signal);
      return { content: [{ type: "text", text: "단계가 적용되었습니다. 다음 단계로 진행하세요." }] };
    },
  }));
  if (!isLeadOrchestrator && !isReadOnly && spatialWork) tools.push(withConcurrency({
    name: "set_build_spec", label: "공간 밑그림",
    description: "시공 전에 맵 위에 영역과 순서를 표시하는 밑그림을 제출한다. 타일을 변경하거나 시공을 승인하지 않는다. 실제 배치는 별도 쓰기 도구로 실행한다.",
    parameters: SET_BUILD_SPEC_TOOL.function.parameters,
    async execute(_id, params) {
      // Pi 의 밑그림은 표시용이다 — 타일을 바꾸지도, 시공을 승인·차단하지도 않는다. 그래서 형식이 깨진 명세
      // (코드 없는 오류: mapId·assets·필드 타입)만 거부하고, 맵 경계·교차·기존 내용 판정(코드 있는 오류)은
      // 표시한 뒤 경고로 돌려준다. r0735: 20×15 맵에 author_village 가 키울 64×40 마을을 그렸다가
      // 「맵 크기 밖」으로 통째로 거부됐고, 거부는 아무것도 지키지 않았다(밑그림 없이 시공은 그대로 진행).
      const issues = validateBuildSpec(ctx.project, params);
      const errors = issues.filter(issue => issue.severity === "error");
      const malformed = errors.filter(issue => !issue.code);
      if (malformed.length) throw new Error(`set_build_spec 형식 오류 — ${malformed.map(issue => issue.message).join(" / ")}`);
      const spec = normalizeBuildSpec(params as BuildSpec);
      const map = ctx.project.maps[spec.mapId];
      const growth = map && !spec.plannedMap && errors.some(issue => issue.code === "spec-asset-out-of-map") ? plannedGrowthForSpec(map, spec) : null;
      const advisories = [
        ...errors.map(issue => issue.message),
        ...(growth ? [growthGuidanceLine(spec.mapId, growth)] : []),
      ];
      emit({ type: "execution_status", name: "set_build_spec", ok: true, summary: "밑그림을 맵에 표시했습니다.", data: spec });
      const text = advisories.length
        ? `밑그림을 표시했습니다. 다만 지금 맵 기준으로 맞지 않는 곳이 있습니다(시공은 막지 않음):\n- ${advisories.join("\n- ")}\n시공 도구의 결과로 확인하세요.`
        : "밑그림을 표시했습니다. 이제 실제 시공 도구를 실행하세요.";
      return { content: [{ type: "text", text }] };
    },
  }));
  // 요청 특징 확인표(featureReview.ts) — 짓기 턴에서 조수가 적고, 끝에 실행기가 1배 그림으로 항목마다 확인한다.
  // 팀 하위 실행(도구 목록 고정)·몬스터 캠페인·오프닝 제작은 각자 완료 검사가 따로 있어 뺀다.
  // 다듬기 모드(request.polish) — 이미 지은 맵을 1배 검토→고치기로 더 오래 다듬는다. 짓기 턴이 아니어도 켠다.
  const polish = !isLeadOrchestrator && request.polish && !isReadOnly ? request.polish : undefined;
  const featureReviewEnabled = !isLeadOrchestrator && ((!isReadOnly && spatialWork && !options.toolNames
    && !monsterGameProduction.requested && !openingProduction.requested) || !!polish);
  const featureChecklist = new PiFeatureChecklist();
  const emitFeatureChecklist = (ok = true) => {
    const snapshot = featureChecklist.snapshot();
    emit({ type: "execution_status", name: "feature_checklist", ok, summary: featureChecklistSummary(snapshot), data: snapshot });
  };
  if (featureReviewEnabled) tools.push(withConcurrency({
    name: "set_feature_checklist", label: "확인표",
    description: SET_FEATURE_CHECKLIST_DESCRIPTION,
    parameters: SET_FEATURE_CHECKLIST_PARAMETERS as never,
    async execute(_id, params) {
      const text = featureChecklist.set(params, (mapId) => { const m = ctx.project.maps[mapId]; return m ? { width: m.width, height: m.height } : undefined; });
      emitFeatureChecklist();
      return { content: [{ type: "text", text }] };
    },
  }));
  for (const tool of tools) exposed.add(tool.name);
  const selectedWriter = request.roleModels?.writer;
  const writerKeyFor = (role: RoleModel) => options.providerApiKeys?.[role.provider] ?? (role.provider === request.provider ? options.apiKey : undefined);
  // 작문 계정(예: ChatGPT 주 계정 + Google 작문)이 연결돼 있지 않으면 작문을 실행 모델로 대신한다.
  // 연결 없는 계정 때문에 대사 작업 전체가 죽지 않게 한다(providerSelection.workProviderIds 와 짝).
  // 로컬 CLI 엔진은 키가 없다 — 키가 연결된 작문 계정이 따로 있을 때만 작문을 맡기고, 아니면 실행 모델(CLI)이 직접 쓴다.
  const writer = localCli ? (selectedWriter && writerKeyFor(selectedWriter) ? selectedWriter : undefined)
    : selectedWriter && !writerKeyFor(selectedWriter) && selectedWriter.provider !== request.provider
    ? (request.roleModels?.deep ?? { provider: request.provider, model: String((model as { id?: string }).id ?? request.model ?? ""), thinkingLevel: "medium" as const })
    : selectedWriter;
  if (!isLeadOrchestrator && writer && !options.toolNames) {
    const writerTool = createWriterTool(writer, completeProvider,
      writerKeyFor(writer),
      gameDesignBriefContext(base.gameDesignBrief));
    tools.push(writerTool);
    exposed.add(writerTool.name);
  }
  const systemPrompt = request.systemPrompt
    ? [...request.systemPrompt]
    : isLeadOrchestrator
      ? buildLeadSystemPrompt(ctx.project, {
          currentMapId: request.currentMapId,
          selection: request.leadSelection,
          workers: request.leadWorkers,
        })
      : buildPiAgentSystemPrompt(base, request.mapIds, request.scopeStrict !== false, { spatialWork, request: request.task, ...(request.projectKey ? { variation: { projectKey: String(request.projectKey), request: request.task } } : {}) });
  // v2 는 낱말별 v1 지시(없는 도구 이름을 부른다)를 싣지 않는다 — 지시문은 v2 카드가 정한다.
  if (!options.v2 && !isLeadOrchestrator) {
  if (openingProduction.requested) systemPrompt.push(OPENING_PRODUCTION_PROMPT);
  if (monsterGameProduction.requested) systemPrompt.push(MONSTER_GAME_PRODUCTION_PROMPT + monsterScaleNote(request.task), EMERALD_MONSTER_AUTHORING_GUIDE);
  else if (isEmeraldMonsterStyle(base)) systemPrompt.push(EMERALD_MONSTER_AUTHORING_GUIDE);
  if (/npc|주민|인물|배치|순찰|움직/iu.test(request.task)) systemPrompt.push('[NPC 저작] read_npc_layout으로 실제 좌표/외형/충돌을 읽는다. 주민 순찰은 configure_npc_patrol의 닫힌 안전 경로를 쓴다. 교수·상인·중요 이야기 인물은 접근 가능한 고정 자리로 둔다. 랜덤 이동을 전원에게 넣거나 캐릭터 시트 칸을 이름만 추측하지 않는다. 실제 그림을 확인한다.');
  if (/갤러리|엔딩 목록|엔딩 회상|엔딩 체크|세이브 카드|저장 칸|저장 썸네일|gallery|ending list|save card/iu.test(request.task)) systemPrompt.push('[미연시 추가 화면] 갤러리(잠긴 CG 칸 표시·본 엔딩 회상)·엔딩 목록(저작된 엔딩 정의를 읽어 자동으로 채움, 인물별·결말 3종 체크리스트)·세이브 카드(날짜+마지막 대사 한 줄)는 set_vn_extras 하나로 켜고 끈다. 연애·관계 중심 게임은 이미 전부 켜져 있으니 새로 켤 필요 없이 read_game_systems 의 vnExtras 를 먼저 읽는다. 바꿀 때는 필요한 칸만 보낸다(gallery, galleryShowLocked, endings, endingsHideUnseen, saveCards, language: ko|en|ja|zh|auto|inherit). 새 그림은 만들지 않는다: 갤러리 칸은 showPicture recordInGallery 로 저작된 그림이고 엔딩 목록은 저작된 엔딩 정의다 — 둘이 없으면 비어 보이니 먼저 지은 것을 확인한다. ESC 메뉴에 넣으려면 configure_field_menu preset:custom add:[{command:endings,label:엔딩}] 를 쓴다(기능도 함께 켜진다). 설정 뒤 review_game_systems 로 불일치를 확인하고 실제 플레이 검증은 별도다.');
  if (/백로그|오토|스킵|대사 기록|대사창|미연시|backlog/iu.test(request.task)) systemPrompt.push('[대사창 읽기 보조] 백로그(지난 대사·고른 선택지, 세이브에 저장)·오토·스킵·숨기기 단추는 set_dialogue_system 하나로 켜고 끈다. 연애·관계 중심 게임은 이미 전부 켜져 있으니 새로 켤 필요 없이 read_game_systems 의 dialogueSystem 을 먼저 읽는다. 바꿀 때는 필요한 칸만 보낸다(backlog, backlogLimit 20~500, auto, skip, hideButton, language, defaults{textSpeed, autoSpeed, skipScope, windowOpacity}). ESC 메뉴에 백로그를 넣으려면 configure_field_menu preset:custom add:[{command:backlog,label:백로그}] 를 쓴다(백로그도 함께 켜진다). 스킵은 선택지·엔딩·넘기기금지 글에서 항상 멈추며 이는 설정이 아니다. 설정 뒤 review_game_systems 로 불일치를 확인하고, 실제 플레이 검증을 했다고 주장하지 않는다.');
  if ((monsterAssetsAllowed(ctx.project, ctx) ? /시스템|상점|shop|메뉴|포켓몬|몬스터/iu : /시스템|상점|shop|메뉴/iu).test(withoutIntentNote(request.task))) systemPrompt.push(monsterAssetsAllowed(ctx.project, ctx) ? '[게임 시스템 저작] read_game_systems로 실제 전투 규칙·파티·ESC 항목·도감/지도/배지·음악을 함께 확인한다. configure_monster_system rules:gen1, presentation:collector 또는 configure_field_menu로 실제 기능 ID를 설정한다. 상점 스킨은 configure_shop_presentation preset:collector로 명시하고 실제 eventPresetCounts를 확인한다. 매입가는 sellPriceOverrides를 읽고 set_sell_prices로 명시한다. 0G는 실제 0G 매입이므로 가격표를 추측하지 않는다. status는 몬스터 상태이고 원정 수첩은 trainer-card다. 존재하지 않는 기능을 이름만 붙여서 구현했다고 하지 않는다. 마지막 설정 뒤 review_game_systems로 불일치를 확인한다. 설정/모델 검토는 출하 플레이·저장 검증과 구분한다.' : GAME_SYSTEM_PROMPT_GENERIC);
  if (/음악|작곡|\bost\b|\bbgm\b/iu.test(request.task)) systemPrompt.push('[음악 저작] 기존 recommend_bgm은 곡 선택이다. 새 곡 요청이면 get_music_composer -> compose_music -> get_music_score -> set_game_audio로 실제 원문 음표와 독립 파트를 만든다. 모티프/응답/쉼/구간별 악기 진입을 설계한다. 다른 게임의 곡을 복사하지 않는다. WAV 바이트와 측정값은 실제 합성이며 모델은 소리를 듣지 않는다. 원곡 수준/청취 완료/스튜디오 오케스트라라고 주장하지 않는다. 세션/M2 전투곡 우선순위를 확인한다.');
  if (allowedDefinitions.some(tool => tool.name === "find_tools")) {
    const openingSupport = new Set(['find_tools', 'get_project_summary', 'get_database_records', 'get_event', 'find_events', 'list_resources', 'recommend_bgm', 'read_project_wiki', 'get_music_composer', 'compose_music', 'get_music_score', 'set_game_audio']);
    systemPrompt.push(buildToolCapabilityIndex(openingProduction.requested ? allowedDefinitions.filter(t => /opening|animatic/.test(t.name) || openingSupport.has(t.name)) : allowedDefinitions));
  }
  }
  // 읽기 전용은 툴 목록으로 강제된다(options.readOnlyTools). 이 한 줄은 모델이 "왜 답만 하는지" 알게 한다 —
  // 이유를 모르면 쓰기를 시도하며 턴을 태운다.
  if (request.readOnly && !isLeadOrchestrator) systemPrompt.push(READ_ONLY_INSTRUCTION);
  if (!isLeadOrchestrator && !isReadOnly && spatialWork) systemPrompt.push("집·마을처럼 여러 영역을 시공할 때는 먼저 set_build_spec으로 실제 좌표와 buildOrder를 제출하여 사용자가 맵에서 밑그림을 보게 하라. 밑그림은 타일 배치가 아니다. 제출 후 반드시 실제 시공 도구를 실행하라. 단순 한 영역 칠하기는 도구 좌표로 작업 영역을 표시하므로 생략할 수 있다.");
  if (featureReviewEnabled) systemPrompt.push(FEATURE_CHECKLIST_SYSTEM_PROMPT);
  if (polish) systemPrompt.push(featurePolishSystemPrompt(polish));
  if (incremental && request.applyMode === "step") systemPrompt.push("작업을 지형, 건물·길, NPC·이벤트 등 의미 있는 단계로 나누고 각 단계를 끝낼 때 반드시 finish_stage를 호출하라. 승인 결과를 받기 전 다음 단계의 쓰기 도구를 호출하지 마라. 도구 호출마다 승인받지 말고 작업 단위로 묶어라.");
  if (!isLeadOrchestrator && request.applyMode === "yolo") systemPrompt.push("YOLO: 별도 검수·승인 요청 없이 요청한 변경을 최대한 실행하라. 사용자 범위와 데이터 형식은 지켜라.");
  if (!isLeadOrchestrator && writer && tools.some(tool => tool.name === "consult_writer")) systemPrompt.push("You are Deep, responsible for careful implementation and validation. For multi-scene story, lore, or quest prose, consult_writer delegates authorship to Writer. Pass relevant context, then apply its output using project tools. For a single NPC or short greeting/shop/inn lines, write the dialogue directly in place_npc without calling consult_writer. Do not call Writer for mechanical work.");
  const apiKey = options.providerApiKeys ? options.providerApiKeys[request.provider] : options.apiKey;
  // 사고 강도는 여기서 한 번 낮춘다 — 레인·팀·CLI 호출자가 자기 요청을 짜도 antigravity 실행이 죽지 않게 한다.
  // 실측(2026-09-26): "off" 를 보내면 HTTP 200 스트림에 error 이벤트 `Thinking effort off is not supported by
  // google-antigravity/gemini-3.8-flash. Supported efforts: minimal, low, medium, high` 가 실려 첫 턴에서 끝난다.
  const thinkingLevel = localCli ? undefined : normalizePiThinkingLevel(request.provider, request.thinkingLevel);
  // 모델 호출 기록(OPRN_CALL_LOG=<jsonl 경로>) — 사용량을 돌려주지 않는 중계기(8318 등)의 토큰 추정과 호출별 지연을 재려고(2026-11-01 값싼 모델 대조).
  // 한 줄 = 한 호출: 보낸 본문 글자 수(지시문·도구 목록·대화), 받은 글자 수(글·생각·도구 인자), 걸린 시간, 제공자가 준 사용량(있으면).
  const callLog = (() => {
    let pending: { at: number; systemChars: number; toolsChars: number; messagesChars: number; totalChars: number; messages: number; toolChoice?: unknown; tools?: number } | undefined;
    const len = (v: unknown) => (v === undefined ? 0 : typeof v === "string" ? v.length : JSON.stringify(v).length);
    return {
      request(payload: unknown) {
        try {
          const p = (payload ?? {}) as { system?: unknown; tools?: unknown; messages?: unknown[]; contents?: unknown[]; systemInstruction?: unknown; tool_choice?: unknown; toolChoice?: unknown; toolConfig?: unknown };
          const msgs = (p.messages ?? p.contents ?? []) as Array<{ role?: string }>;
          const sys = p.system ?? p.systemInstruction ?? msgs.filter((m) => m?.role === "system" || m?.role === "developer");
          pending = { at: Date.now(), systemChars: len(sys), toolsChars: len(p.tools), messagesChars: len(msgs.filter((m) => m?.role !== "system" && m?.role !== "developer")), totalChars: len(payload), messages: msgs.length,
            toolChoice: p.tool_choice ?? p.toolChoice ?? p.toolConfig, tools: Array.isArray(p.tools) ? p.tools.length : undefined };
        } catch { pending = undefined; }
      },
      response(message: { content?: unknown[]; usage?: unknown; stopReason?: string; errorMessage?: string }) {
        if (!pending) return;
        const out = { text: 0, thinking: 0, toolArgs: 0, calls: 0 };
        for (const b of (message.content ?? []) as Array<{ type?: string; text?: string; thinking?: string; arguments?: unknown }>) {
          if (b?.type === "text") out.text += (b.text ?? "").length;
          else if (b?.type === "thinking") out.thinking += (b.thinking ?? "").length;
          else if (b?.type === "toolCall") { out.toolArgs += len(b.arguments); out.calls += 1; }
        }
        const line = { ts: new Date().toISOString(), model: String((model as { id?: string }).id ?? request.model ?? ""), provider: request.provider, ms: Date.now() - pending.at, ...pending, at: undefined,
          out, usage: message.usage ?? null, stop: message.stopReason, ...(message.errorMessage ? { error: String(message.errorMessage).slice(0, 200) } : {}) };
        pending = undefined;
        try { appendFileSync(process.env.OPRN_CALL_LOG!, `${JSON.stringify(line)}\n`); } catch { /* 기록 실패는 실행을 바꾸지 않는다 */ }
      },
    };
  })();
  const onPayload = (payload: unknown) => {
    const outgoing = request.provider === "google-antigravity"
      ? antigravityToolEnumPayload(String((model as { id?: string }).id ?? ""), tools)(payload)
      : payload;
    referenceGate.payload(outgoing);
    charsetGate.payload(outgoing);
    // 로컬 CLI 는 요청 본문을 우리가 못 본다 — 관문에 넘기는 것은 «모델에게 넘어간 도구 결과»뿐이라 프롬프트 검사로 내보내지 않는다.
    if (localCli) return outgoing;
    if (process.env.OPRN_CALL_LOG) callLog.request(outgoing);
    // Observe the actual provider payload after normalization, not a rebuilt prompt.
    try {
      emit({ type: "prompt_inspection", snapshot: inspectPromptPayload(outgoing,
        "Pi provider payload · 전송 시도", String((model as { id?: string }).id ?? ""),
        [apiKey ?? "", ...Object.values(options.providerApiKeys ?? {}).filter((key): key is string => Boolean(key))]) });
    } catch { /* inspection must never change provider behavior */ }
    return outgoing;
  };
  // 미노출 툴 호출 구제 — 축소 노출(core+도메인) 아래서 모델이 find_tools 없이 곧바로 이름을
  // 쳐도, 레지스트리에 있고 실행 경계(readOnly·toolNames) 안이면 실제로 실행된다.
  // 경계 밖 이름은 undefined → 평범한 "tool not found" 결과가 모델의 자가수정을 돌린다.
  const fallbackWrapped = new Map<string, PiToolShape>();
  const resolveFallbackTool = (name: string) => {
    if (isLeadOrchestrator) return tools.find((tool) => tool.name === name);
    // 완성 뒤 윤문 차례에는 윤문 도구 밖의 이름을 풀지 않는다(dialoguePolishHook.ts — 그 차례는 글만 고친다).
    if (polishBudget && !DIALOGUE_POLISH_TOOLS.includes(name)) return undefined;
    // v2: 필요할 때 싣는 사본(영어·같은 감싸개)을 먼저 — 이름으로 바로 부른 호출은 그 자리에서 싣고 실행한다. 없는 이름은 영어 거절 글.
    if (options.v2) {
      const lazy = options.v2.lazyTool?.(name);
      if (lazy) { ensureV2Tool(name); return tools.find((tool) => tool.name === name); }
      const v1 = shapeFor(name);
      if (v1) {
        // 할 일 감싸개로 한 번만 싼다 — call_tool 로 부른 옛 도구도 writeTools 에 실제 이름으로 남는다.
        const shaped = fallbackWrapped.get(name) ?? options.v2.wrapFallback?.(v1) ?? v1;
        fallbackWrapped.set(name, shaped);
        if (!exposed.has(name)) declare(shaped);
        return shaped;
      }
      const text = options.v2.unknownToolText?.(name);
      return text ? { name, label: name, description: text, parameters: { type: "object", additionalProperties: true }, async execute() { throw new Error(text); } } as PiToolShape : undefined;
    }
    const shape = shapeFor(name);
    if (shape && !exposed.has(name)) declare(shape);
    return shape;
  };
  const localLoopSystemPrompt = isLeadOrchestrator
    ? [
        "너는 OPRN 에디터(RPG 제작 도구)의 상주 리드 오케스트레이터다. 프로젝트 조회와 워커 위임·관리는 oprn MCP 서버에 직접 제공된 도구로만 수행한다. 파일·셸·웹 도구는 없다.",
        ...systemPrompt,
      ]
    : [
        nativeCliWebSearch
          ? "너는 OPRN 에디터(RPG 제작 도구)의 조수다. 프로젝트는 oprn MCP 서버의 도구로만 읽고 고친다. 파일·셸·브라우저·웹페치 도구는 없다. 최신 사실이나 실존 작품 레퍼런스 확인이 필요할 때는 이 CLI의 내장 웹 검색 도구를 쓴다."
          : "너는 OPRN 에디터(RPG 제작 도구)의 조수다. 프로젝트는 oprn MCP 서버의 도구로만 읽고 고친다. 파일·셸·웹 도구는 없다.",
        cliToolFreezeOn()
          ? `${CLI_LAZY_TOOLS_LINE} When done, briefly tell the user in Korean what you changed.`
          : "find_tools 로 찾은 도구는 다음 단계부터 도구 목록에 나타난다(이름 앞에 CLI 가 붙이는 접두가 있을 수 있다). 끝나면 사용자에게 한국어로 무엇을 바꿨는지 짧게 보고한다.",
        ...systemPrompt,
      ];
  const sessionKey = request.sessionKey;
  const sessionReuseEnabled = Boolean(localCli) && engineSessionReuseOn({ OPRN_ENGINE_SESSION: process.env.OPRN_ENGINE_SESSION });
  const sessionDecision = decideSessionResume({
    requestedSessionId: recallEngineSession(sessionKey)?.sessionId,
    previous: recallEngineSession(sessionKey)?.fingerprint,
    current: { systemPrompt: localLoopSystemPrompt.join("\n\n"), toolNames: tools.map((tool) => tool.name), model: request.model ?? "" },
    engineCanResume: true,
    reuseEnabled: sessionReuseEnabled,
  });
  const resumeSessionId = sessionDecision.kind === "resume" ? sessionDecision.sessionId : undefined;
  // 조용한 폐기가 없게: 못 이었으면 왜인지 상태 줄로 남긴다(측정·문의 대응의 근거).
  if (localCli && sessionDecision.kind === "fresh" && sessionDecision.reason !== "이어 쓸 대화가 없다(이 요청의 첫 실행)") {
    emit({ type: "execution_status", name: "engine.session.fresh", ok: true, summary: `이전 대화를 잇지 않고 새로 연다 — ${sessionDecision.reason}` });
  } else if (resumeSessionId) {
    emit({ type: "execution_status", name: "engine.session.resume", ok: true, summary: "앞 실행의 CLI 대화를 이어 간다 — 지시문·도구·모델이 같다", data: { sessionId: resumeSessionId } });
  }
  const localLoop: LocalCliLoop | undefined = localCli ? await createLocalCliLoop({
    cli: localCli,
    systemPrompt: localLoopSystemPrompt,
    tools, onPayload, resolveFallbackTool,
    webSearch: nativeCliWebSearch,
    ...(options.v2?.callSchema ? { callSchema: options.v2.callSchema } : {}),
    ...(request.model ? { model: request.model } : {}),
    ...(request.thinkingLevel === "low" || request.thinkingLevel === "medium" || request.thinkingLevel === "high" ? { effort: request.thinkingLevel } : {}),
    ...(options.signal ? { signal: options.signal } : {}),
    ...(sessionKey && sessionReuseEnabled ? { promptKey: sessionKey } : {}),
    ...(resumeSessionId ? { resumeSessionId } : {}),
    onStatus: (name, summary, data) => emit({ type: "execution_status", name, ok: true, summary, data }),
  }) : undefined;
  // 빈 답 지키기(src/ai/piAgent/emptyReply.ts): 그림이 든 요청 뒤 빈 완료면 남은 요청에서 그림을 글로 바꿔 다시 묻는다.
  let imagesStripped = false;
  let lastRequestHadImages = false;
  let emptyRetries = 0;
  // 모델 호출 무응답 한도(src/ai/piAgent/providerRetry.ts). 감시가 끊은 호출은 같은 기록으로 stallLimits.retries 번만 다시 요청한다.
  const stallLimits = modelStallLimits();
  let stallRetries = 0;
  // 이 실행이 사용자에게 글로 된 답을 한 번이라도 냈나 — 없이 «정상» 끝나면 빈 보고로 정착시키지 않는다.
  let answered = false;
  /** 모델이 마지막으로 낸 글 — 완성 뒤 윤문 고리가 짓기 보고를 지우지 않고 그 뒤에 윤문 결과를 붙인 최종 보고를 낸다. */
  let lastAssistantText = "";
  /** 할 일 도구 강제(keepToolsOn) 호출과 보통 호출의 걸린 시간 — 강제가 제공자를 느리게 하면 끈다. */
  const keepTiming: { forced: number[]; free: number[]; pending?: { kind: "forced" | "free"; at: number }; off?: boolean } = { forced: [], free: [] };
  const resolveToolChoice = () => {
    keepTiming.pending = undefined;
    if (!forceToolTurn && softPref) {
      const api = (model as { api?: string }).api;
      if ((api === "anthropic-messages" && thinkingLevel && String(thinkingLevel) !== "off") || !tools.some((tool) => tool.name === softPref!.toolName)) {
        softPref = undefined;
      } else if (softPref.reminded && softPref.served > 0) {
        if (softPref.served <= 2) return { type: "tool" as const, name: softPref.toolName };
        softPref = undefined;
      }
    }
    if (!forceToolTurn) {
      const api = (model as { api?: string }).api;
      let keep = false;
      try { keep = !!(options.v2?.keepToolsOn && v2Env && options.v2.keepToolsOn(v2Env)); } catch { keep = false; }
      const med = (xs: number[]) => [...xs].sort((a, b) => a - b)[Math.floor(xs.length / 2)] ?? 0;
      const slow = keepTiming.forced.length >= 2 && keepTiming.free.length >= 2 && med(keepTiming.forced) > 2.5 * med(keepTiming.free);
      if (slow && !keepTiming.off) { keepTiming.off = true; emit({ type: "execution_status", name: "v2.keep_tools.off", ok: true, summary: `도구 강제 중단 — 강제 호출 ${Math.round(med(keepTiming.forced) / 1000)}초 vs 보통 ${Math.round(med(keepTiming.free) / 1000)}초` }); }
      const forced = keep && !keepTiming.off && !(api === "anthropic-messages" && thinkingLevel && String(thinkingLevel) !== "off");
      keepTiming.pending = { kind: forced ? "forced" : "free", at: Date.now() };
      return forced ? "required" : undefined;
    }
    keepTiming.pending = undefined;
    const want = forceToolTurn;
    forceToolTurn = false;
    if (want === true) return "required";
    const api = (model as { api?: string }).api;
    if (api === "anthropic-messages" && thinkingLevel && String(thinkingLevel) !== "off") return undefined;
    if (!tools.some((tool) => tool.name === want)) return "required";
    return { type: "tool", name: want };
  };
  const onPayloadWithChoice = (payload: unknown) => {
    const basePayload = onPayload(payload);
    const choice = resolveToolChoice();
    if (!choice || !basePayload || typeof basePayload !== "object") return basePayload;
    const api = (model as { api?: string }).api;
    if (api === "openai-completions") {
      const tool_choice = choice === "required"
        ? "required"
        : { type: "function", function: { name: choice.name } };
      return { ...(basePayload as Record<string, unknown>), tool_choice };
    }
    if (api === "openai-responses" || api === "openai-codex-responses") {
      // Responses API 는 name 이 최상위에 온다(Chat Completions 의 중첩 function 객체가 아니다).
      const tool_choice = choice === "required"
        ? "required"
        : { type: "function", name: choice.name };
      return { ...(basePayload as Record<string, unknown>), tool_choice };
    }
    if (api === "anthropic-messages") {
      const tool_choice = choice === "required" ? { type: "any" } : { type: "tool", name: choice.name };
      return { ...(basePayload as Record<string, unknown>), tool_choice };
    }
    return basePayload;
  };
  const systemPromptText = Array.isArray(systemPrompt) ? systemPrompt.join("\n\n") : String(systemPrompt ?? "");
  isLocalLoop = Boolean(localLoop);
  let activeAgentContext: { tools?: PiToolShape[] } | null = null;
  let fatal: string | undefined;
  const agent: PiLoopDriver = localLoop ?? new Agent({
    transformContext: async (messages: unknown[]) => {
      lastRequestHadImages = messagesHaveImages(messages);
      let shaped = imagesStripped && lastRequestHadImages ? stripImages(messages) : messages;
      // H6 v2 문맥 정리(src/ai/v2/loop/contextTrim.ts): 오래된 도구 결과 줄이기 + 그 호출에만 붙는 상태 카드.
      if (options.v2?.stateCard && v2Env) {
        let card: string | undefined;
        try { card = options.v2.stateCard(v2Env); } catch { card = undefined; }
        const trimmedCtx = trimContext(shaped, card);
        if (trimmedCtx.trimmed > lastContextTrim) { lastContextTrim = trimmedCtx.trimmed; emit({ type: "execution_status", name: "v2.hook.context", ok: true, summary: `문맥 정리 — 오래된 도구 결과 ${trimmedCtx.trimmed}개 줄임(${Math.round(trimmedCtx.savedChars / 1000)}천 자)` }); }
        shaped = trimmedCtx.messages;
      }
      return shaped as never;
    },
    initialState: {
      systemPrompt: systemPromptText,
      model: model as never,
      ...(thinkingLevel ? { thinkingLevel: thinkingLevel as never } : {}),
      tools: tools as never,
    },
    // 요청마다 다시 읽는다 — 긴 실행 도중 호스트가 갱신한 키가 providerApiKeys 에 들어온다(piWorkerKeys.ts).
    ...(apiKey ? { getApiKey: () => ((options.providerApiKeys ? options.providerApiKeys[request.provider] : undefined) ?? apiKey) as never } : {}),
    streamFn: wrapAgentStreamFn(options.streamFn ?? piProviderStream(request.provider, referenceGate, stallLimits), {
      customStreamFn: Boolean(options.streamFn),
      getAbortReason: () => abortReason ?? fatal,
    }),
    // 실행 하나 = 캐시 세션 하나. 제공자 프롬프트 캐시(prompt_cache_key 등)가 이 id 로 같은 접두부를 묶는다 —
    // 없으면 매 호출 도구 스키마·시스템 프롬프트 전체가 새로 과금됐다.
    sessionId: `oprn-${randomUUID()}`,
    onPayload: onPayloadWithChoice as never,
    finishTurn: (_turn, sig) => (sig?.aborted || rejected || fatal ? { action: "end" } : undefined),
    prepareRequest: ({ context }) => {
      activeAgentContext = context as { tools?: PiToolShape[] };
      // 현재 허용 도구 목록과 정확히 일치시킨다(윤문 차례 등 도구 교체 시 이전 쓰기 도구가 남지 않게).
      activeAgentContext.tools = [...tools];
      return undefined;
    },
    prepareNextTurnWithContext: (turn) => ({ context: { ...turn.context, tools: [...tools] as never } }),
  }) as unknown as PiLoopDriver;
  const syncAgentTools = (): void => {
    if (!localLoop && "state" in agent) {
      (agent as unknown as { state: { tools: PiToolShape[] } }).state.tools = [...tools];
    }
  };
  abortAgent = (reason?: string) => {
    if (reason && !abortReason) abortReason = reason;
    agent.abort(reason);
  };
  // 미노출 툴 호출 구제(resolveFallbackTool): message_end 는 executeToolCalls 직전에 불리므로,
  // 모델이 아직 선언되지 않은 도구를 부르면 여기서 activeAgentContext.tools 에 바로 끼워 넣어 실행되게 한다.
  const unsubscribeFallback = localLoop ? () => undefined : agent.subscribe((event) => {
    if (event.type !== "message_end" || !activeAgentContext?.tools) return;
    const msg = event.message as { role?: string; content?: { type?: string; name?: string }[] } | undefined;
    if (msg?.role !== "assistant" || !Array.isArray(msg.content)) return;
    expandPiContentParallelToolCalls(msg.content);
    for (const block of msg.content) {
      if (block?.type !== "toolCall" || typeof block.name !== "string") continue;
      if (activeAgentContext.tools.some((entry) => entry.name === block.name)) continue;
      const fallback = resolveFallbackTool(block.name);
      if (fallback) activeAgentContext.tools.push(fallback);
    }
  });
  const maxTurns = request.maxTurns ?? DEFAULT_MAX_TURNS;
  let turns = 0;
  let toolCalls = 0;
  let toolErrors = 0;
  let usage: PiAgentUsage | undefined;
  /** 완성 뒤 윤문 차례가 도는 동안만 있다 — 그 차례의 시작 차례 수·토큰과 예산 초과 여부. */
  let polishBudget: { startTurns: number; startTokens: number; over: boolean } | undefined;
  let dialoguePolishReport: DialoguePolishReport | undefined;
  // 턴 상한으로 멈춘 실행 — 모델은 더 못 부르지만 모델 없는 결정적 끝마무리(겉모습 기본값·마지막 체크포인트)는 해도 된다.
  let stoppedAtTurnCap = false;
  // 제공자 스트림이 도중에 끊긴 오류. 실행을 끝내지 않고 같은 기록 위에서 이어 가기 턴을 연다(providerRetry.ts).
  let resumeAfter: string | undefined;
  let providerRetries = 0;
  let cliContextResets = 0;
  let cliContextResetPending = false;
  const started = Date.now();
  emit({ type: "start", provider: request.provider, model: String((model as { id?: string }).id ?? ""), toolCount: tools.length });
  // 모델 스트림 조각은 버리지 않고 합쳐 중계한다 — 이게 없어서 모델이 생각하는 동안 와이어가 비었다(실측 2026-09-14).
  const deltas = createDeltaRelay(emit);
  // 캔버스 시공 표시(고스트)의 재료. 결과 프로젝트는 맨 끝 `done` 에만 실리므로, 툴마다 «바뀐 칸만»
  // 흘리지 않으면 브라우저 캔버스는 턴이 끝날 때까지 조용하다(2026-09-17 회귀: Pi 가 조수 채팅의
  // 유일한 실행 경로가 된 뒤 시공 표시가 통째로 사라졌다).
  //
  // 섀도우를 한 번만 복제하고 증분으로 따라가는 이유: 툴마다 전체를 다시 복제하면 43맵 프로젝트에서
  // 툴 호출 하나가 수십 MB 복제가 된다. 여기서는 diff 가 어차피 훑는 것만 훑고, 적용은 바뀐 칸뿐이다.
  let ghostShadow = isLeadOrchestrator ? ({} as Record<string, GameMap>) : (structuredClone(base.maps ?? {}) as Record<string, GameMap>);
  const emitMapDelta = (): number => {
    if (isLeadOrchestrator) return 0;
    const changes = diffMapsForDelta(ghostShadow, ctx.project.maps ?? {});
    if (changes.length === 0) return 0;
    ghostShadow = applyMapDeltas(ghostShadow, changes);
    emit({ type: "map_delta", maps: changes });
    return changes.length;
  };
  // 남의 변경(체크포인트 ACK)은 섀도우에 조용히 옮긴다 — 다시 흘리면 사람 편집이 AI 시공으로 보이고 따라가기 카메라가 그쪽으로 간다.
  absorbIntoGhostShadow = (sent, ack) => { ghostShadow = absorbForeignMapChanges(ghostShadow, sent.maps, ack.maps); };
  const repeats = new PiRepeatBreaker();
  let lastWaitSnapshot: string | undefined;
  const toolArgs = new Map<string, unknown>();
  const unsubscribe = agent.subscribe((event: { type: string; [key: string]: unknown }) => {
    if (event.type === "message_update") {
      const part = event.assistantMessageEvent as { type?: string; delta?: unknown } | undefined;
      if (part?.type === "thinking_delta" || part?.type === "text_delta") {
        deltas.push(part.type === "thinking_delta" ? "thinking" : "text", typeof part.delta === "string" ? part.delta : "");
      }
      return;
    }
    if (event.type === "turn_start" || event.type === "tool_execution_start" || event.type === "message_end") deltas.flush();
    if (event.type === "turn_start") {
      pendingFixedNotes.clear();
      turns += 1;
      emit({ type: "turn", index: turns });
      // 윤문 차례 예산(dialoguePolishHook.ts) — 넘으면 윤문 도구가 거절하고, 한 번 «멈추고 보고» 를 알린다. 실행을 끊지는 않는다.
      if (polishBudget && !polishBudget.over && (turns - polishBudget.startTurns > DIALOGUE_POLISH_ROUND_TURNS
        || (usage ? usage.input + usage.output : 0) - polishBudget.startTokens > DIALOGUE_POLISH_ROUND_TOKENS)) {
        polishBudget.over = true;
        agent.steer({ role: "user", content: [{ type: "text", text: "[윤문 예산] 이 윤문 차례의 예산을 다 썼다. 도구를 더 부르지 말고 지금까지 고친 것과 남긴 것을 두세 줄로 보고하고 끝낸다." }], timestamp: Date.now() });
      }
      // 읽기 전용 턴(계획·질문)은 턴 상한에 걸리면 아무 말도 못 하고 죽는다(2026-10-12: 계획 턴이 읽기만 30번 하다 첫 제작 전체가 중단).
      // 상한 가까이에서 한 번 «지금 쓰라» 고 알린다 — 읽은 것은 이미 모델의 기록에 있다.
      if (request.readOnly && !isLeadOrchestrator && maxTurns >= 10 && turns === Math.floor(maxTurns * 0.75)) {
        agent.steer({ role: "user", content: [{ type: "text", text: `[턴 예산] 읽기 턴이 ${maxTurns - turns}번 남았다. 더 읽지 말고 지금까지 읽은 것으로 결과(계획)를 작성해 끝내라. 부족한 정보는 가정으로 적고 실행 턴이 다시 읽는다.` }], timestamp: Date.now() });
      }
      if (turns > maxTurns) {
        // abort 에 사유를 실어야 한다. 사유 없이 부르면 pi-agent-core 가 합성하는 aborted 메시지의
        // errorMessage 가 일반 문구 "Request was aborted" 가 되고, 아래 message_end 가 그것을 사용자에게
        // 보낸다(실측 2026-09-17: 「마을 만들어달라」가 균형 레벨 16턴을 넘길 때마다 그 영문만 보였다).
        fatal = `턴 상한(${maxTurns})을 넘어 중단했습니다.`;
        stoppedAtTurnCap = true;
        abortAgent(fatal);
      }
      return;
    }
    if (event.type === "tool_execution_start") {
      const callId = String(event.toolCallId ?? "");
      pendingToolArgs.set(callId, event.args);
      toolArgs.set(callId, event.args);
      if (localLoop) {
        toolCalls += 1;
        toolStartedAt.set(callId, Date.now());
        emit({ type: "tool_start", id: callId, name: String(event.toolName ?? ""), args: event.args });
      }
      return;
    }
    if (event.type === "tool_execution_end") {
      const name = String(event.toolName ?? "");
      const callId = String(event.toolCallId ?? "");
      const wasStarted = Boolean(localLoop) || startedToolCallIds.has(callId);
      const rawArgs = pendingToolArgs.get(callId);
      pendingToolArgs.delete(callId);
      startedToolCallIds.delete(callId);
      if (!wasStarted && !rejected && !options.signal?.aborted && !abortReason) {
        toolCalls += 1;
        emit({ type: "tool_start", id: callId, name, args: rawArgs });
      }
      if (event.isError) toolErrors += 1;
      const record = pendingSummaries.get(callId);
      pendingSummaries.delete(callId);
      const toolAt = toolStartedAt.get(callId);
      toolStartedAt.delete(callId);
      // A registry write can succeed but its publication can still be rejected.
      // In that case the core's failure must override the earlier draft receipt.
      const publicationFailed = event.isError && record?.ok;
      // 모델이 실제로 받은 글(영어 거절·고리 메모 포함) — 요약(summary)은 화면·장부용 원문 한국어 400자라 «Fixed call 을 따랐나» 를 잴 수 없었다.
      const modelText = ((event.result as { content?: Array<{ type?: string; text?: string }> } | undefined)?.content ?? [])
        .filter((part) => part.type === "text" && typeof part.text === "string").map((part) => part.text!).join("\n").slice(0, 4000);
      emit({
        type: "tool_end",
        ...(modelText ? { modelText } : {}),
        result: publicationFailed ? activityPayload(event.result) : record?.result ?? activityPayload(event.result),
        visuals: record?.visuals,
        ...(toolAt === undefined ? {} : { durationMs: Date.now() - toolAt }),
        id: String(event.toolCallId ?? ""),
        name,
        ok: !event.isError && (record?.ok ?? true),
        // 실패 사유를 요약에 싣는다 — 일반 문구만 남기면 녹화(tools.jsonl)로 원인을 알 수 없었다
        // (r0735: rename_switch·set_build_spec 의 인자 오류, show_map_region 의 이미지 경로 부재).
        summary: withErrorDetail(
          publicationFailed ? "변경 적용 실패 또는 실행 중단" : record?.summary ?? (event.isError ? "실행 실패(인자 검증 또는 예외)" : (name === WEB_SEARCH_TOOL ? modelText : "")),
          event.isError && (publicationFailed || !record) ? toolErrorText(event.result) : "",
        ),
      });
      // 진단: 도구 결과가 모델에게 얼마나 크게 갔나(글자 수·그림 수) — 큰 결과 뒤에 모델이 멈추거나 사유를 지어내는지 가르려고(2026-10-29 3c Argon room_parts).
      if (process.env.OPRN_TURN_DIAG) {
        const parts = ((event.result as { content?: Array<{ type?: string; text?: string }> } | undefined)?.content ?? []);
        emit({ type: "execution_status", name: "tool.size", ok: true, summary: `${name} 결과 글 ${parts.filter((p) => p.type === "text").reduce((n, p) => n + (p.text?.length ?? 0), 0)}자 · 그림 ${parts.filter((p) => p.type === "image").length}장${event.isError ? " · 오류" : ""}` });
      }
      // 순서 계약: 무엇을 했나(tool_end) 다음에 무엇이 바뀌었나(map_delta). 브라우저 다리가
      // 실행 중 도구 이름을 먼저 세우고 그 아래 칸을 그린다.
      const changed = emitMapDelta() > 0;
      const startArgs = toolArgs.get(callId);
      toolArgs.delete(callId);
      const endArgs = event.args && typeof event.args === "object" && Object.keys(event.args as Record<string, unknown>).length > 0
        ? event.args
        : undefined;
      const args = endArgs ?? startArgs;
      // Codex 네이티브 웹 검색은 item.started 에서 query 가 비고 item.completed 에서 채워진다.
      // 완료 시점의 query 를 우선 쓰고, 끝내 인자가 비어 있는 웹 검색은 서로 다른 검색을 동일 호출로 오판하지 않게 반복 검사에서 제외한다.
      const emptyWebSearch = name === WEB_SEARCH_TOOL && (!args || (typeof args === "object" && Object.keys(args as Record<string, unknown>).length === 0));
      // wait_agents 는 팀장 자신이 맵을 고치지 않고 백그라운드 팀원 완료·메시지 도착을 기다리는 동기화 도구다.
      // 직전 wait_agents 관측과 비교해 실제로 새 완료·진전이 생겼을 때만 반복 카운터를 리셋하고, 변화 없는 재호출(이미 completed·미열람 메일 정체)은 그대로 감지한다.
      let waitProgressed = false;
      if (name === "wait_agents") {
        let snapshot = modelText;
        let reason = "";
        try {
          const parsed = JSON.parse(modelText) as {
            reason?: unknown;
            unreadMessages?: unknown;
            agents?: Array<{ agentId?: unknown; state?: unknown; turns?: unknown; toolCalls?: unknown }>;
          };
          reason = typeof parsed.reason === "string" ? parsed.reason : "";
          const agents = Array.isArray(parsed.agents)
            ? parsed.agents.map((a) => `${String(a.agentId ?? "")}:${String(a.state ?? "")}:${String(a.turns ?? "")}:${String(a.toolCalls ?? "")}`).sort()
            : [];
          snapshot = JSON.stringify({ reason, unreadMessages: Boolean(parsed.unreadMessages), agents });
        } catch { /* fallback to raw modelText */ }
        waitProgressed = (reason === "agent_finished" || reason === "messages" || reason === "completed")
          && snapshot !== lastWaitSnapshot;
        lastWaitSnapshot = snapshot;
      }
      const repeat = emptyWebSearch ? undefined : repeats.observe(name, args, changed || waitProgressed);
      if (repeat?.action === "steer") {
        emit({ type: "execution_status", name: "repeat_guard", ok: false, summary: repeat.message });
        agent.steer({ role: "user", content: [{ type: "text", text: repeat.message }], timestamp: Date.now() });
      } else if (repeat?.action === "stop") {
        fatal = fatal ?? repeat.message;
        abortAgent(fatal);
      }
      return;
    }
    if (event.type === "message_end" && process.env.OPRN_TURN_DIAG) {
      const m = event.message as { role?: string; content?: Array<{ type?: string; text?: string; name?: string }>; stopReason?: string; usage?: unknown } | undefined;
      // 오류로 끝난 차례는 제공자 오류 글도 싣는다 — 「호출 횟수 초과」처럼 모델이 지어낸 사유와 실제 제공자 오류를 가르려면 필요하다(2026-10-29 3c Argon).
      const errText = (event.message as { errorMessage?: string } | undefined)?.errorMessage;
      if (m?.role === "assistant") emit({ type: "execution_status", name: "turn.diag", ok: true, summary: `${errText ? `error=${JSON.stringify(String(errText).slice(0, 240))} ` : ""}stop=${m.stopReason} blocks=${(m.content ?? []).map(b => b.type === "text" ? `text(${(b.text ?? "").length})` : b.type === "toolCall" ? `call:${b.name}` : String(b.type)).join(",") || "none"} text=${JSON.stringify((m.content ?? []).filter(b => b.type === "text").map(b => b.text).join(" ").slice(0, 160))}` });
    }
    if (event.type === "message_end") {
      const message = event.message as { role?: string; content?: unknown[]; usage?: unknown; stopReason?: string; errorMessage?: string } | undefined;
      if (!message || message.role !== "assistant") return;
      if (process.env.OPRN_CALL_LOG && !localLoop) callLog.response(message);
      if (keepTiming.pending && message.stopReason !== "error" && message.stopReason !== "aborted") keepTiming[keepTiming.pending.kind].push(Date.now() - keepTiming.pending.at);
      keepTiming.pending = undefined;
      if (!localLoop && softPref && message.stopReason !== "error" && message.stopReason !== "aborted") {
        const calledNames = (message.content ?? [])
          .filter((part): part is { type: "toolCall"; name: string } => !!part && typeof part === "object" && (part as { type?: string }).type === "toolCall" && typeof (part as { name?: unknown }).name === "string")
          .map((part) => part.name);
        if (calledNames.includes(softPref.toolName) || calledNames.includes("todo")) {
          softPref = undefined;
        } else if (calledNames.length > 0) {
          if (!softPref.reminded) {
            softPref.reminded = true;
            agent.steer({ role: "user", content: [{ type: "text", text: softPref.reminder }], timestamp: Date.now() });
          } else {
            softPref.served += 1;
            if (softPref.served > 2) softPref = undefined;
          }
        } else if (softPref.reminded) {
          // tool_choice 강제 뒤에도 텍스트만 반환하면 잘못된 도구 호출과 같은 예산(최대 2회)을 차감한다.
          softPref.served += 1;
          if (softPref.served > 2) softPref = undefined;
        }
      }
      referenceGate.complete(message.stopReason !== "error" && message.stopReason !== "aborted" && !message.errorMessage && !options.signal?.aborted);
      const receivedCharsets = charsetGate.complete(message.stopReason !== "error" && message.stopReason !== "aborted" && !message.errorMessage && !options.signal?.aborted);
      if (receivedCharsets.length) emit({ type: 'execution_status', name: 'charset.image.received', ok: true,
        summary: '실제 제공자 입력에 검색 결과와 칩 이미지가 포함된 뒤 모델 응답이 완료됐습니다.', data: { selectionIds: receivedCharsets } });
      const text = (message.content ?? [])
        .filter((part): part is { type: "text"; text: string } => !!part && typeof part === "object" && (part as { type?: string }).type === "text")
        .map((part) => part.text)
        .join("");
      if (text.trim()) { emit({ type: "assistant", text }); answered = true; lastAssistantText = text.trim(); }
      usage = addPiAgentUsage(usage, message.usage);
      { const u = message.usage as { input?: number; cacheRead?: number } | undefined; if (u && typeof u.input === "number") console.error(`[pi-usage] input=${u.input} cacheRead=${u.cacheRead ?? 0}`); } // 턴별 입력 토큰(읽기 전용 계측)
      // 글도 도구 호출도 없는 «정상 끝» = 제공자가 답을 못 만든 것. 끝난 차례로 두지 않고 한 번 더 묻는다(그림이 원인이면 그림을 빼고).
      // 로컬 CLI 는 도구 호출 블록·사용량 결과를 내용 없는 message_end 로 알린다 — 빈 답으로 보지 않는다(끝에 보고가 없으면 아래 run.no_answer).
      if (!localLoop && !fatal && !options.signal?.aborted && isEmptyAssistantReply(message)) {
        const imageCause = lastRequestHadImages && !imagesStripped;
        if (imageCause) imagesStripped = true;
        if (imageCause || emptyRetries < 1) {
          if (!imageCause) emptyRetries += 1;
          resumeAfter = imageCause ? "그림이 든 요청에 AI 가 빈 답을 보냄" : "AI 가 빈 답을 보냄";
          emit({ type: "execution_status", name: "provider_empty_reply", ok: false, summary: imageCause
            ? "이 AI 연결이 그림이 든 요청에 빈 답을 보냈습니다 — 이 실행의 남은 요청에서 그림을 빼고 다시 묻습니다."
            : "AI 가 빈 답을 보냈습니다 — 한 번 더 묻습니다." });
        } else {
          fatal = fatal ?? "AI 모델이 빈 답만 보내 작업을 마치지 못했습니다. 다른 모델로 바꾸거나 다시 보내 주세요.";
          emit({ type: "error", message: fatal });
        }
      }
      if (message.stopReason === "error" || message.errorMessage) {
        // 로컬 CLI 가 문맥 한도로 멈췄다(J79 「Autocompact is thrashing」) — 같은 세션으로는 다시 찬다. 세션을 비우고 한 번 이어 한다.
        if (!fatal && !options.signal?.aborted && localLoop && cliContextResets < 1 && isCliContextExhaustedError(message.errorMessage)) {
          cliContextResets += 1;
          cliContextResetPending = true;
          resumeAfter = message.errorMessage;
          emit({ type: "execution_status", name: "local-cli.context_reset", ok: false, summary: "CLI 문맥이 한도에 차서 멈췄습니다 — 대화 기록을 비우고 요청과 지금 프로젝트에서 한 번 이어 합니다." });
          return;
        }
        // 무응답 감시가 끊은 호출: 같은 기록으로 stallLimits.retries 번 다시 요청, 그다음은 이 차례를 깔끔히 끝낸다(다음 차례로 넘어간다).
        if (!fatal && !options.signal?.aborted && isModelStallError(message.errorMessage)) {
          if (stallRetries < stallLimits.retries) {
            stallRetries += 1;
            resumeAfter = message.errorMessage;
            emit({ type: "execution_status", name: "provider_stall_retry", ok: false, summary: `AI 모델이 응답하지 않아 같은 요청을 다시 보냅니다 (${stallRetries}/${stallLimits.retries}): ${message.errorMessage}` });
            return;
          }
          fatal = modelStallFailure(stallRetries, stallLimits);
          emit({ type: "execution_status", name: "provider_stall_giveup", ok: false, summary: fatal });
          emit({ type: "error", message: fatal });
          return;
        }
        // 우리가 먼저 정한 사유(턴·시간 상한, 클라이언트 끊김)가 있으면 그것이 이긴다 — 코어가 합성한
        // aborted 메시지의 문구로 덮어쓰지 않는다.
        if (!fatal && !options.signal?.aborted && providerRetries < PI_PROVIDER_STREAM_RETRY_LIMIT
          && isTransientProviderStreamError(message.errorMessage)) {
          resumeAfter = message.errorMessage;
          emit({ type: "execution_status", name: "provider_retry", summary: `제공자 연결이 끊겨 이어서 진행합니다 (${providerRetries + 1}/${PI_PROVIDER_STREAM_RETRY_LIMIT}): ${message.errorMessage}` });
          return;
        }
        fatal = fatal ?? (/^Request was aborted\.?$/.test(message.errorMessage ?? "") && !options.signal?.aborted
          ? `AI 모델의 첫 응답이 늦어 제공자 쪽에서 요청이 끊겼습니다(이어 가기 ${providerRetries}번 뒤). 같은 요청을 다시 보내면 이어서 합니다.`
          : explainOpenAiCompatRunError(request.provider, message.errorMessage)) ?? "제공자 오류";
        emit({ type: "error", message: fatal });
      }
    }
  });
  const timer = setTimeout(() => {
    fatal = fatal ?? "시간 상한을 넘어 중단했습니다.";
    abortAgent(fatal);
  }, options.timeoutMs ?? DEFAULT_TIMEOUT_MS);
  const onAbort = () => {
    fatal = fatal ?? "클라이언트가 중단했습니다.";
    console.error(`[pi-agent] aborted by client after ${turns} turns / ${toolCalls} tool calls`);
    abortAgent(fatal);
  };
  options.signal?.addEventListener("abort", onAbort, { once: true });
  const unsubscribeTeamMessages = options.subscribeTeamMessages?.(() => {
    agent.steer({ role: "user", content: [{ type: "text", text: "[팀 메시지 도착] read_team_messages로 새 메시지를 확인하세요. 팀장(orchestrator-1)이 보낸 좌표 정정·현재 맵 진행 승인·작업 변경 지시는 배정된 맵·도구 권한 안에서 현재 작업에 반영하고, 다른 팀원의 메시지는 협업 정보로만 참고하세요(배정 범위·읽기 전용 권한은 변경되지 않습니다)." }], timestamp: Date.now() });
  });
  const promptResuming = async (text: string, images: readonly UserImageContent[] = []): Promise<void> => {
    syncAgentTools();
    if (images.length) await agent.prompt(text, [...images]);
    else await agent.prompt(text);
    while (resumeAfter && !fatal && !rejected && !options.signal?.aborted) {
      resumeAfter = undefined;
      if (cliContextResetPending && localLoop) {
        cliContextResetPending = false;
        contextEpoch += 1;
        await localLoop.resetSession();
        emit({ type: "execution_status", name: "v2.context.reset", ok: true, summary: "CLI 문맥 한도 — 앞 대화 기록을 비우고 요청만 다시 싣고 이어 한다" });
        await agent.prompt(cliContextResumePrompt(text));
        continue;
      }
      providerRetries += 1;
      await new Promise<void>((resolve) => {
        if (options.signal?.aborted) { resolve(); return; }
        const onRetryAbort = () => { clearTimeout(retryTimer); resolve(); };
        const retryTimer = setTimeout(() => {
          options.signal?.removeEventListener("abort", onRetryAbort);
          resolve();
        }, PROVIDER_RETRY_DELAY_MS * providerRetries);
        options.signal?.addEventListener("abort", onRetryAbort, { once: true });
      });
      if (fatal || rejected || options.signal?.aborted) break;
      syncAgentTools();
      await agent.prompt(providerStreamResumePrompt(providerRetries, PI_PROVIDER_STREAM_RETRY_LIMIT));
    }
    // 이어 가기를 못 한 채 끝났다면(한도 소진·중단) 끊김 자체가 실행의 끝 사유다.
    if (resumeAfter) {
      fatal = fatal ?? (/^Request was aborted\.?$/.test(resumeAfter) ? `AI 모델의 첫 응답이 늦어 제공자 쪽에서 요청이 끊겼습니다(이어 가기 ${providerRetries}번 뒤). 같은 요청을 다시 보내면 이어서 합니다.` : resumeAfter);
      emit({ type: "error", message: fatal });
      resumeAfter = undefined;
    }
  };
  // 완성 뒤 대사 윤문 고리(src/ai/piAgent/dialoguePolishHook.ts). 지시가 아니라 실행기 단계다:
  // 린트·전후 계수는 모델 없이 여기서, 윤문 차례에는 윤문 도구만 남기고, 쓰기는 «이번 실행이 쓴 줄 = 바로 고침 / 사람이 쓴 줄 = 제안» 으로 실행기가 가른다.
  const runDialoguePolishHook = async (): Promise<DialoguePolishReport> => {
    const t0 = Date.now();
    // 편집기는 마지막 보고 하나만 말풍선으로 보인다 — 짓기 보고를 남겨 두었다가 윤문 결과를 붙여 다시 낸다.
    const buildReport = lastAssistantText;
    const tokensNow = () => (usage ? usage.input + usage.output : 0);
    const tokens0 = tokensNow();
    const baseTexts = baseDialogueTexts(base);
    let written = runWrittenDialogueLines(ctx.project, baseTexts, request.task);
    if (!dialoguePolishWanted(written.length, wantsWholeGame(request.task))) {
      const report = emptyPolishReport(`새로 쓴 글 ${written.length}줄 — 게임 완성·큰 덩어리가 아니라 건너뜀`, written.length);
      emit({ type: "execution_status", name: "dialogue_polish.skip", ok: true, summary: report.reason!, data: report });
      return report;
    }
    let lint: Awaited<ReturnType<typeof lintPolishLines>>;
    // 글 앞 「이름: 」 라벨은 모델에게 맡기지 않는다 — 실행기가 화자 칸(이름표)으로 옮기고, 화자 칸이 없는 자리면 그대로 두고 세지 않는다
    // (dialogueSpeakerLabel.ts — 모델은 라벨을 지우거나 「직원이 말한다」 서술로 바꿔 글을 망쳤다). 다른 쓰기 도구와 같은 초안·적용 검증을 지난다.
    let labelOutcomes: SpeakerLabelOutcome[] = [];
    const labelIds = written.filter((line) => parseSpeakerLabel(line.text, knownSpeakerNames(ctx.project)) !== undefined).map((line) => line.id);
    if (labelIds.length) {
      const lifted = runToolDefinition(ctx, liftDialogueSpeakerLabelsTool, { lineIds: labelIds });
      labelOutcomes = lifted.ok ? ((lifted.data as { outcomes?: SpeakerLabelOutcome[] } | undefined)?.outcomes ?? []) : [];
      const moved = labelOutcomes.filter((outcome) => outcome.action === "lifted").length;
      emit({ type: "execution_status", name: "dialogue_polish.speaker_labels", ok: lifted.ok,
        summary: lifted.ok ? `글 앞 「이름:」 라벨 ${labelIds.length}줄 — 화자 칸으로 옮김 ${moved}, 화자 칸이 없거나 다른 이름이라 그대로 둠 ${labelOutcomes.length - moved}(세지 않음)` : `라벨 옮기기 실패: ${lifted.summary}`,
        data: { outcomes: labelOutcomes } });
      written = runWrittenDialogueLines(ctx.project, baseTexts, request.task);
    }
    try { lint = await lintPolishLines(written, knownSpeakerNames(ctx.project)); }
    catch (error) {
      const report = emptyPolishReport(`윤문 린터를 불러오지 못해 건너뜀(${error instanceof Error ? error.message.slice(0, 160) : String(error)})`, written.length, Date.now() - t0);
      emit({ type: "execution_status", name: "dialogue_polish", ok: false, summary: report.reason!, data: report });
      emit({ type: "assistant", text: [buildReport, dialoguePolishReportText(report)].filter(Boolean).join("\n\n") });
      return report;
    }
    const first = lint;
    const meaningTally = emptyMeaningTally();
    const linesAtStart = new Map(collectDialogueLines(ctx.project, { includeDescriptions: true }).map((line) => [line.id, line]));
    const proposalsAtStart = new Set(readDialogueDesk(ctx.project).proposals.map((proposal) => proposal.id));
    emit({ type: "execution_status", name: "dialogue_polish.lint", ok: lint.target === 0,
      summary: `완성 뒤 대사 윤문: 새로 쓴 글 ${written.length}줄 린트 — 고칠 적중 ${lint.target}건(${Object.entries(lint.byFamily).map(([k, v]) => `${k} ${v}`).join(", ") || "없음"}) · 전체 적중 ${lint.all}건`,
      data: { newLines: written.length, target: lint.target, all: lint.all, byFamily: lint.byFamily, families: DIALOGUE_POLISH_FAMILIES } });
    // 윤문 차례의 도구 — 레지스트리 정의를 이름으로 직접 푼다(v2·이름 지정 실행도 같은 도구). 예산을 넘으면 거절한다.
    const budgetGuard = (shape: PiToolShape): PiToolShape => ({ ...shape, async execute(id, params, signal) {
      if (polishBudget?.over) throw new Error("윤문 예산을 다 썼다 — 도구를 더 부르지 말고 지금까지 고친 것과 남긴 것을 보고한다.");
      return shape.execute(id, params, signal);
    } });
    const splitRewrite = (shape: PiToolShape): PiToolShape => ({ ...shape, async execute(id, params, signal) {
      const gate = dialoguePolishRewriteGate(dialoguePolishState);
      if (gate) throw new Error(gate);
      const { allowMeaningChange: _ignored, ...args } = params && typeof params === "object" ? params as Record<string, unknown> : {};
      // 뜻 보존 관문(dialogueMeaningGuard.ts) — 윤문은 뜻을 바꾸지 않는다. 거절한 편집은 도구에 넘기지 않고 이유를 돌려준다(같은 예산 안에서 다시 고친다).
      const screened = screenPolishEdits(Array.isArray(args.edits) ? args.edits : [], (edit) => resolveDialogueEditLine(ctx.project, edit), dialogueGuardNames(ctx.project), meaningTally);
      const guardNote = screened.notes.length ? `뜻 보존 관문이 ${screened.notes.length}줄을 거절했다(적용 안 함) — 뜻은 그대로 두고 말투만 다시 고쳐 보낸다:\n${screened.notes.map((note) => `- ${note}`).join("\n")}` : "";
      if (!screened.kept.length) throw new Error(guardNote || "고칠 줄이 없다.");
      const edits = screened.kept;
      const owned: unknown[] = [], human: unknown[] = [];
      for (const edit of edits) {
        const line = edit && typeof edit === "object" ? resolveDialogueEditLine(ctx.project, edit as Record<string, unknown>) : undefined;
        (line && !isRunWrittenText(line.text, baseTexts) ? human : owned).push(edit);
      }
      const parts: PiToolExecResult[] = [], errors: string[] = [];
      for (const [group, mode, suffix] of [[owned, "apply", ""], [human, "propose", ":human"]] as const) {
        if (!group.length) continue;
        try {
          parts.push(await shape.execute(`${id}${suffix}`, { ...args, edits: group, mode, ...(mode === "propose" && !args.instruction ? { instruction: "완성 뒤 대사 윤문(자동 단계)" } : {}) }, signal));
        } catch (error) {
          if (signal?.aborted) throw error;
          errors.push(error instanceof Error ? error.message : String(error));
        }
      }
      if (!parts.length) throw new Error([...errors, guardNote].filter(Boolean).join(" / ") || "고칠 줄이 없다.");
      const note = [
        ...(human.length ? [`실행기: 사람이 쓴 줄 ${human.length}개는 바꾸지 않고 「대사」 탭 제안으로 남겼다. 이번 실행이 쓴 줄 ${owned.length}개는 바로 고쳤다.`] : []),
        ...errors.map((message) => `일부 거절: ${message.slice(0, 400)}`),
        ...(guardNote ? [guardNote] : []),
      ].join("\n");
      return { content: [...parts.flatMap((part) => part.content), ...(note ? [{ type: "text" as const, text: note }] : [])], details: parts[0]!.details };
    } });
    const polishTools = DIALOGUE_POLISH_TOOLS.flatMap((name) => {
      const shape = resolvePiToolShape(ctx, name, { toolNames: [name], onCall: recordCall, referenceGate, charsetGate, ...scopeGuard });
      return shape ? [wrapTool(budgetGuard(name === "rewrite_dialogue" ? splitRewrite(shape) : shape))] : [];
    });
    let rounds = 0;
    let stopReason: string | undefined;
    const saved = tools.slice();
    try {
      for (let round = 1; round <= DIALOGUE_POLISH_MAX_ROUNDS && lint.target > 0; round++) {
        if (fatal || rejected || options.signal?.aborted || turns >= maxTurns - 1) { stopReason = "턴 상한·중단으로 더 돌지 않음."; break; }
        if (!polishTools.some((tool) => tool.name === "rewrite_dialogue")) { stopReason = "rewrite_dialogue 도구를 찾지 못함."; break; }
        tools.splice(0, tools.length, ...polishTools);
        dialoguePolishState.contextRead = false;
        // 로컬 CLI(Claude Code 등)는 MCP tools/list 를 대화 시작 때 받아 둔다 — 배열만 바꾸면 CLI 는 옛 목록을 보고
        // 「대사를 고칠 수단이 없다」로 끝냈다(2026-10-30 opus 실측: 적중 21 → 21, 호출 0). 프로세스를 다시 열어 윤문 도구 목록을
        // 다시 받게 하되 **대화는 잇는다** — 예전에는 새 대화로 열어 지시문+도구(72~89k 토큰)를 통째로 다시 썼다.
        if (localLoop) {
          // 재사용을 끈 실행(OPRN_ENGINE_SESSION=0)은 예전 그대로 새 대화로 연다 — 끄면 옛 동작이 그대로 재현되게.
          if (sessionReuseEnabled) {
            await localLoop.restartSession();
          } else {
            contextEpoch += 1;
            await localLoop.resetSession();
          }
          dialoguePolishState.skillRead = false;
          emit({ type: "execution_status", name: "dialogue_polish.context_reset", ok: true, summary: sessionReuseEnabled
            ? "로컬 CLI — 윤문 도구 목록을 다시 받도록 프로세스를 다시 연다(대화는 이어 간다)"
            : "로컬 CLI — 윤문 도구 목록을 다시 받도록 새 대화로 연다" });
        }
        polishBudget = { startTurns: turns, startTokens: tokensNow(), over: false };
        emit({ type: "execution_status", name: "dialogue_polish.round", ok: true, summary: `완성 뒤 대사 윤문 ${round}/${DIALOGUE_POLISH_MAX_ROUNDS}차례 — 고칠 적중 ${lint.target}건, 줄 ${lint.rows.length}개를 조수에게 맡김(윤문 도구만)` });
        const previous = lint;
        await promptResuming(dialoguePolishRoundPrompt(ctx.project, lint, round, DIALOGUE_POLISH_MAX_ROUNDS, round > 1 ? first : undefined));
        rounds = round;
        const overBudget = polishBudget.over;
        polishBudget = undefined;
        tools.splice(0, tools.length, ...saved);
        lint = await lintPolishLines(runWrittenDialogueLines(ctx.project, baseTexts, request.task), knownSpeakerNames(ctx.project));
        emit({ type: "execution_status", name: "dialogue_polish.relint", ok: lint.target === 0, summary: `윤문 ${round}차례 뒤 다시 린트(실행기): 고칠 적중 ${previous.target} → ${lint.target}건` });
        if (overBudget) { stopReason = `윤문 차례 예산(${DIALOGUE_POLISH_ROUND_TURNS}차례·${DIALOGUE_POLISH_ROUND_TOKENS}토큰)에 닿아 멈춤.`; break; }
        if (lint.target >= previous.target) { stopReason = "앞 차례보다 줄지 않아 더 돌지 않음."; break; }
      }
    } finally {
      tools.splice(0, tools.length, ...saved);
      polishBudget = undefined;
    }
    const proposals = readDialogueDesk(ctx.project).proposals.filter((proposal) => !proposalsAtStart.has(proposal.id));
    const labelPairs: DialoguePolishPair[] = labelOutcomes.flatMap((outcome) => outcome.action === "lifted"
      ? [{ id: outcome.id, speaker: outcome.name, nameplate: outcome.name, where: linesAtStart.get(outcome.id)?.groupLabel ?? "", before: outcome.before, after: outcome.after, how: "label" as const }] : []);
    const pairs = [...labelPairs, ...dialoguePolishPairs(linesAtStart, ctx.project, proposals)];
    const report: DialoguePolishReport = {
      ran: true, ...(first.target === 0 ? { reason: "고칠 적중이 없어 윤문 차례를 돌리지 않음." } : stopReason ? { reason: stopReason } : {}),
      newLines: written.length, before: first.target, after: lint.target, beforeByFamily: first.byFamily, afterByFamily: lint.byFamily,
      beforeAll: first.all, afterAll: lint.all, rounds, applied: pairs.filter((pair) => pair.how === "apply").length, proposed: proposals.length,
      labelsLifted: labelPairs.length, labelsKept: labelOutcomes.length - labelPairs.length,
      pairs: pairs.slice(0, 80), ms: Date.now() - t0, tokens: tokensNow() - tokens0, meaningGuard: meaningTally,
    };
    emit({ type: "execution_status", name: "dialogue_polish.meaning_guard", ok: true,
      summary: `뜻 보존 관문: 윤문 편집 통과 ${meaningTally.passed} · 거절 ${meaningTally.rejected}(${Object.entries(meaningTally.byKind).map(([kind, n]) => `${kind} ${n}`).join(", ")})`,
      data: meaningTally });
    emit({ type: "execution_status", name: "dialogue_polish", ok: report.after === 0, summary: dialoguePolishReportText(report), data: report });
    const polishReply = rounds && lastAssistantText !== buildReport ? lastAssistantText : "";
    emit({ type: "assistant", text: [buildReport, polishReply ? `[대사 윤문 차례의 조수 보고]\n${polishReply}` : "", dialoguePolishReportText(report)].filter(Boolean).join("\n\n") });
    return report;
  };
  try {
    if (options.v2?.beforeFirstPrompt && v2Env) options.v2.beforeFirstPrompt(v2Env);
    let firstSuffix: string | undefined;
    if (options.v2?.firstPromptSuffix && v2Env) {
      try { firstSuffix = await options.v2.firstPromptSuffix(v2Env); }
      catch (error) { emit({ type: "execution_status", name: "v2.first_prompt_suffix", ok: false, summary: `첫 지시 덧붙이기 실패 — 요청만 보낸다: ${error instanceof Error ? error.message : String(error)}` }); }
    }
    const firstText = firstSuffix ? `${request.task}\n\n${firstSuffix}` : request.task;
    // 첫 화면 참고 그림은 첫 사용자 차례에만 싣는다. 그림을 못 받는 엔진(Gemini CLI·글 전용 모델)이면 글만 보내고 알린다.
    const userImages = firstPromptImages({ urls: request.userImages, localCli, modelInput: (model as { input?: unknown }).input });
    if (userImages.dropped) emit({ type: "execution_status", name: USER_IMAGES_DROPPED_STATUS, ok: false, summary: USER_IMAGES_DROPPED_TEXT, data: { dropped: userImages.dropped } });
    else if (userImages.images.length) emit({ type: "execution_status", name: USER_IMAGES_ATTACHED_STATUS, ok: true, summary: `참고 그림 ${userImages.images.length}장을 첫 요청에 실었습니다.`, data: { count: userImages.images.length } });
    await promptResuming(userImages.images.length ? `${firstText}\n\n${userImagesPromptNote(userImages.images.length)}` : firstText, userImages.images);
    // 계획을 받은 실행 턴이 쓰기 0건으로 끝나면 한 번만 되민다(planExecution.ts — 계획 턴의 「읽기 전용」 자기소개를
    // 지금 턴 얘기로 읽고 계획만 다시 써서 끝낸 실측). 계획 없는 턴(질문·짧은 수정)은 건드리지 않는다.
    if (!isLeadOrchestrator && !fatal && !rejected && !isReadOnly && request.task.includes(ULTRABRAIN_PLAN_HEADING)
      && changedProjectKeys(base, ctx.project).length === 0 && turns < maxTurns && !options.signal?.aborted) {
      emit({ type: "execution_status", name: "plan_execution_rekick", ok: false, summary: "계획만 다시 쓰고 바뀐 것 없이 끝나 실행을 한 번 더 요청합니다." });
      await promptResuming(PLAN_EXECUTION_REKICK);
    }
    // v2 할 일 고리(src/ai/v2/loop): 모델이 멈출 때마다 afterMain 이 열린 항목·기계 확인 ✗·관문·비평·화면 검수를 보고 숨은 재주입 글을 돌려준다.
    // 같은 대화로 이어 돈다(로컬 CLI 도 같은 세션). 멈춤 규칙(묶음당 8·진척 없음 2·서명 같음·ask_user)은 afterMain 안에 있다.
    for (let round = 0; options.v2?.afterMain && v2Env && round < (options.v2?.maxRounds ?? 2) && !fatal && !rejected && !options.signal?.aborted && turns < maxTurns; round++) {
      const followUp = await options.v2.afterMain(v2Env, round);
      if (!followUp || fatal || rejected || options.signal?.aborted) break;
      if (freshContextNext) {
        freshContextNext = false;
        // 로컬 CLI 는 새 대화로, Pi 코어는 기록을 비운다(시스템 지시·도구는 그대로). 후속 글이 요청·결함·맵 요약을 스스로 담는다.
        contextEpoch += 1;
        if (localLoop) await localLoop.resetSession();
        else (agent as unknown as { clearMessages(): void }).clearMessages();
        emit({ type: "execution_status", name: "v2.context.reset", ok: true, summary: "고치기 차례 — 앞 대화 기록을 비우고 결함·맵 요약만으로 시작" });
      }
      await promptResuming(followUp);
    }
    // 인게임 컷신은 조수의 보고가 아니라 객관 측정 + 독립 판정자로 검증한다(openingProduction.recordCutsceneReview).
    const reviewInGameCutscene = async (): Promise<void> => {
      if (!openingProduction.inGame) return;
      const start = ctx.project.maps[ctx.project.startMapId];
      // 그림(showPicture) 없는 script_cutscene 도 잰다 — 그림 있는 컷신만 재면 검증이 끝내 안 돌고 「객관 검증이 아직 실행되지 않았습니다」만
      // 세 번 반복하다 실패로 끝났다(2026-10-23 실측, 컷신 4판). inspect 의 판단도 자동 실행 이벤트 존재 하나다.
      const isCutscenePage = (pg: { trigger?: unknown; commands: readonly unknown[] }) => (pg.trigger as { kind?: string } | undefined)?.kind === 'auto' && pg.commands.length > 0;
      const autoEvents = (start?.events ?? []).filter(e => (e.pages ?? []).some(isCutscenePage));
      if (!start || !autoEvents.length) return;
      const fingerprint = openingProduction.cutsceneFingerprint(ctx.project);
      if (openingProduction.hasCutsceneReview(fingerprint)) return;
      // 시작 맵의 자동 컷신은 전부 잰다 — 옛 컷신이 남은 채 새 이벤트가 따로 생기면(실측) 둘이 겹쳐 재생된다.
      const probes = autoEvents.map(e => ({ event: e, page: e.pages!.find(isCutscenePage)! }))
        .map(({ event, page }) => ({ event, probe: probeCutscene(ctx.project, page.commands, ctx.project.system.playResolution ?? DEFAULT_PLAY_RESOLUTION) }));
      const merged = probes.flatMap(({ event, probe }) => probe.issues.map(issue => (probes.length > 1 ? `[이벤트 ${event.id}] ` : '') + issue));
      if (probes.length > 1) merged.push(`시작 맵에 자동 컷신 이벤트가 ${probes.length}개(${probes.map(p => p.event.id).join(', ')})라 겹쳐 재생됩니다. 하나만 남기세요 — script_cutscene_staged 에 eventId 를 주어 기존 것을 대체하거나, 쓸모없는 이벤트를 지우세요.`);
      const main = probes.slice().sort((a, b) => b.probe.subjects.length - a.probe.subjects.length)[0]!;
      const event = main.event, probe = { ...main.probe, issues: merged };
      emit({ type: 'execution_status', name: 'cutscene.review', ok: merged.length === 0, summary: `컷신 객관 측정(${probes.length}개): ${probes.map(p => `${p.event.id}: ${p.probe.summary}`).join(' || ')}${merged.length ? ` — 문제 ${merged.length}건` : ' — 통과'}`, data: probe });
      if (probe.issues.length || !renderToEditor) { openingProduction.recordCutsceneReview(fingerprint, probe.issues); return; }
      emit({ type: 'execution_status', name: 'cutscene.review.judging', ok: true, summary: '독립 판정자가 맵 그림과 컷신 핵심 장면을 보고 합격 여부를 가리는 중' });
      let mapImage: string | undefined, sheetImage: string | undefined;
      // 맵 그림 없이 판정하면 배경이 검게 나와 「검은 배경이 맵을 가린다」는 허위 지적이 반복된다(2026-10-15 3~4라운드 실측) — 세 번 시도하고, 끝내 못 얻으면 판정을 건너뛴다.
      let mapError = '';
      const windows = [{ w: start.width, h: start.height }, { w: 36, h: 24 }, { w: 24, h: 16 }];
      for (const win of windows) {
        if (mapImage) break;
        const w = Math.min(win.w, start.width), h = Math.min(win.h, start.height);
        const x = Math.max(0, Math.min(start.width - w, Math.round(((event as { x?: number }).x ?? start.width / 2) - w / 2))), y = Math.max(0, Math.min(start.height - h, Math.round(((event as { y?: number }).y ?? start.height / 2) - h / 2)));
        try { mapImage = `data:image/png;base64,${await renderMapRegionImage(ctx.project, { mapId: start.id, x, y, w, h }, renderToEditor, options.signal)}`; } catch (error) { mapImage = undefined; mapError = error instanceof Error ? error.message : String(error); if (options.signal?.aborted) return; }
      }
      if (!mapImage) { emit({ type: 'execution_status', name: 'cutscene.review.judged', ok: false, summary: `시작 맵 그림을 얻지 못해 독립 판정을 건너뜁니다(${mapError.slice(0, 160)}) — 합격으로 보고하지 않습니다` }); openingProduction.recordCutsceneReview(fingerprint, [], { verdict: 'unjudged', scores: {}, fix: '시작 맵 그림 렌더 실패', judge: 'none' }); return; }
      let motionImage: string | undefined;
      try { const imgs = await cutscenePreviewImages(ctx.project, { mapId: start.id, eventId: event.id }, mapImage ? { mapImage } : undefined); sheetImage = imgs[0]?.dataUrl; motionImage = imgs[1]?.dataUrl; } catch { sheetImage = undefined; }
      const critique = await critiqueCutscene({ brief: request.task, probeSummary: probe.summary, ...(mapImage ? { mapImage } : {}), ...(sheetImage ? { sheetImage } : {}), ...(motionImage ? { motionImage } : {}), ...(options.signal ? { signal: options.signal } : {}),
        fallbackChat: async (messages, signal) => { const reply = await eventAssistChat(null, { messages, ...(signal ? { signal } : {}) }); return typeof reply.message.content === 'string' ? reply.message.content : ''; } });
      openingProduction.recordCutsceneReview(fingerprint, [], critique);
      emit({ type: 'execution_status', name: 'cutscene.review.judged', ok: critique.verdict === 'accept', summary: critique.verdict === 'unjudged' ? `독립 판정 불가(${critique.fix}) — 합격으로 보고하지 않습니다` : `독립 판정자(${critique.judge}) ${critique.verdict === 'accept' ? '합격' : '불합격'}: ${Object.entries(critique.scores).map(([k, v]) => `${k} ${v}`).join(', ')}${critique.fix ? ` — ${critique.fix}` : ''}`, data: critique });
    };
    let previousOpeningIssues = '';
    for (let attempt = 0; !isLeadOrchestrator && !options.v2 && !fatal && !rejected && attempt < (openingProduction.inGame ? 3 : openingProduction.requiresPixelAnimatic ? 4 : 2) && turns < maxTurns && !options.signal?.aborted; attempt++) {
      await reviewInGameCutscene();
      const issues = [...openingProduction.inspect(ctx.project, base),...gameSystemProduction.inspect(ctx.project),...npcLayoutProduction.inspect(ctx.project),...monsterGameProduction.inspect(ctx.project),...romanceProduction.inspect(ctx.project)], signature = JSON.stringify(issues);
      if (!issues.length || (signature === previousOpeningIssues && !openingProduction.inGame && !openingProduction.requiresPixelAnimatic)) break;

      previousOpeningIssues = signature;
      emit({ type: 'execution_status', name: 'opening.production.incomplete', ok: false, summary: issues.join(' '), data: { issues, playbackVerified: false } });
      await promptResuming('오프닝/게임 시스템/전체 몬스터 캠페인/연애 게임 저작 완료 검사에서 다음 문제가 남았습니다. 가능한 단계를 실제로 수행하고, 생성/이미지 전달이 막혔으면 실패와 미검증 범위를 명시하세요. 불가능한 단계는 같은 인자로 반복하지 마세요.'
        + (openingProduction.inGame ? ' 계획이나 설명을 글로 쓰지 말고 지금 바로 도구를 호출해 맵을 칠하고 컷신 이벤트를 넣으세요.' : '')
        + (openingProduction.requiresPixelAnimatic ? ' 새 게임 오프닝을 정지 슬라이드로 두지 말고, recommend_opening_engine 으로 이 작품에 맞는 패러다임(compose_3d_opening 3D/2.5D · compose_opening 2D 60기법/에디토리얼 OP · author_opening_stage 실제 맵 라이브 무대 · make_opening_storybook 넘김형 그림책 · 또는 레트로일 때 create_opening_animatic_shot 384×216 + set_opening_pixel_grid)을 완성한 뒤 preview_opening_animatic 및 review_opening 으로 검수를 마무리하세요.' : '')
        + '\n' + signature);
    }
    // 인게임 컷신은 고치기를 3번까지만 한다 — 판정자 지적을 따라 값을 이리저리 돌리는 루프가 턴 상한까지 이어졌다(gen-28: 97턴, 끝내 불합격).
    // 남은 문제는 더 고치게 하지 않고 사용자에게 있는 그대로 보고하게 한다.
    if (!isLeadOrchestrator && (openingProduction.inGame || openingProduction.requiresPixelAnimatic) && !fatal && !rejected && turns < maxTurns && !options.signal?.aborted) {
      await reviewInGameCutscene();
      const left = openingProduction.inspect(ctx.project, base);
      if (left.length) {
        emit({ type: 'execution_status', name: 'opening.unresolved', ok: false, summary: left.join(' '), data: { issues: left, playbackVerified: false } });
        await promptResuming(`${openingProduction.requiresPixelAnimatic ? '오프닝 연출 완료 조건' : '컷신'}을 여러 번 시도했지만 다음 문제가 남았습니다: ${left.join(' / ')}\n더 고치지 못하면 지금 상태와 실패 원인을 사용자에게 크게 보고하세요. 통과했다고 쓰지 마세요.`);
      }
    }
    // 요청 특징 1배 확인 루프(featureReview.ts) — 짓기 턴의 맵을 1배로 그려 항목마다 별도 판정 호출에 묻고, 안 읽히는 항목을 고치게 한다.
    const reviewedMapIds = new Set<string>();
    // 독립 비평가는 기본으로 켠다. OPRN_FEATURE_CRITIC=0 이면 끄고 옛 「방 전체」 확인표 항목으로 돌아간다(A/B 시험용).
    const featureCriticEnabled = process.env.OPRN_FEATURE_CRITIC !== "0";
    const pngSize = (dataUrl: string): { width: number; height: number } | undefined => {
      const b64 = dataUrl.slice(dataUrl.indexOf(",") + 1, dataUrl.indexOf(",") + 1 + 44);
      const bytes = Buffer.from(b64, "base64");
      return bytes.length >= 24 ? { width: bytes.readUInt32BE(16), height: bytes.readUInt32BE(20) } : undefined;
    };
    if (featureReviewEnabled && renderToEditor && !fatal && !rejected && !options.signal?.aborted) {
      const mapChanged = (id: string): boolean => {
        const now = ctx.project.maps[id], was = base.maps[id];
        if (!now) return false;
        if (!was || now.width !== was.width || now.height !== was.height || now.tilesetId !== was.tilesetId) return true;
        for (let i = 0; i < now.lowerTiles.length; i++) if (now.lowerTiles[i] !== was.lowerTiles[i] || now.upperTiles[i] !== was.upperTiles[i]) return true;
        return false;
      };
      const handInterior = (id: string): boolean => {
        const map = ctx.project.maps[id];
        return !!map && !!roomSpecOf(ctx.project.tilesets[map.tilesetId]) && map.climate?.mode === "indoor";
      };
      // 다듬기는 바뀌지 않은 맵도 본다 — 요청 범위(mapIds·지금 맵)의 맵과 항목이 가리키는 맵.
      const polishScope = polish ? (polish.mapIds?.length ? polish.mapIds : [...request.mapIds, ...(request.currentMapId ? [request.currentMapId] : [])]).filter((id) => !!ctx.project.maps[id]) : [];
      const targetIds = (): string[] => {
        const changed = (id: string) => mapChanged(id) || polishScope.includes(id);
        const named = featureChecklist.judgeItems.map((i) => i.mapId).filter((id): id is string => !!id && !!ctx.project.maps[id] && (changed(id) || !!polish));
        const interiors = Object.keys(ctx.project.maps).filter((id) => handInterior(id) && changed(id));
        return [...new Set([...named, ...interiors])].slice(0, 3);
      };
      const reviewTask = polish?.request ?? request.task;
      const maxRebuilds = polish ? Math.max(1, Math.min(20, polish.maxRounds)) : FEATURE_REVIEW_MAX_REBUILDS;
      const budgetMs = polish ? Math.max(60_000, polish.budgetMs) : FEATURE_REVIEW_SOFT_BUDGET_MS;
      // 그림 렌더러는 show_map_region 결과(칸 배열 포함)를 받는다 — 좌표만 넘기면 「invalid region」으로 거절한다. 읽기 도구를 그대로 돌려 그 결과를 넘긴다.
      const renderErrors: string[] = [];
      const render = async (mapId: string, x: number, y: number, w: number, h: number): Promise<string | undefined> => {
        try {
          return `data:image/png;base64,${await renderMapRegionImage(ctx.project, { mapId, x, y, w, h }, renderToEditor!, options.signal)}`;
        } catch (error) {
          if (options.signal?.aborted) throw error;
          renderErrors.push(`${mapId} (${x},${y}) ${w}×${h}: ${error instanceof Error ? error.message.slice(0, 160) : String(error)}`);
          return undefined;
        }
      };
      const judgeRound = async (targets: readonly string[]) => {
        const t0 = Date.now();
        // 빈 바닥은 판정자가 아니라 보정된 자로 잰다(bareFloor.ts).
        const measured: FeatureVerdict[] = [];
        for (const id of targets) {
          if (!handInterior(id)) continue;
          const map = ctx.project.maps[id]!;
          const bare = measureInteriorBareFloor(ctx.project, map);
          if (!bare || bare.floorCells < 40) continue;
          const itemId = `bare-floor:${id}`;
          featureChecklist.setMeasured({ id: itemId, text: `${map.name}: 맨바닥 덩이 ≤${INTERIOR_BARE_FLOOR_LIMIT}% (1배)`, mapId: id });
          const where = bare.regions.map((r) => `(${r.x},${r.y}) ${r.w}×${r.h}`).join(" · ");
          measured.push(bare.pct <= INTERIOR_BARE_FLOOR_LIMIT
            ? { id: itemId, state: "pass", why: `빈 바닥 ${bare.pct}%` }
            : { id: itemId, state: "fail", why: `빈 바닥 ${bare.pct}% — 큰 빈 덩이 ${where}`, fix: "그 빈 띠를 평면에서 '#' 로 들여 방을 좁히거나, 그 자리에 쓰임 하나를 정해 가구 한 벌(앵커+짝, 깔개)을 둔다" });
        }
        const images: FeatureJudgeImage[] = [];
        const fullImages = new Map<string, string>();
        for (const id of targets) {
          const map = ctx.project.maps[id]!;
          const full = await render(id, 0, 0, map.width, map.height);
          if (full) { images.push({ label: `${map.name} (${id}) 맵 전체 ${map.width}×${map.height}칸 — 약 1배`, dataUrl: full }); fullImages.set(id, full); }
        }
        // 독립 비평가(featureCriticPrompt) — 요청 원문과 1배 전체 그림만 받는 별도 호출. 확인표 판정과 함께 돌린다.
        const criticRuns = featureCriticEnabled ? [...fullImages].map(async ([id, dataUrl]) => {
          const map = ctx.project.maps[id]!;
          const itemId = `critic:${id}`;
          featureChecklist.setMeasured({ id: itemId, text: `${map.name}: 독립 비평(축 1·2·6) major 0`, mapId: id });
          try {
            const px = pngSize(dataUrl);
            const others = [...fullImages].filter(([other]) => other !== id);
            const reply = await eventAssistChat(null, { messages: [{ role: "user", content: [
              { type: "text", text: featureCriticPrompt(reviewTask, map.name, map, px, others.map(([other]) => ctx.project.maps[other]!.name)) },
              { type: "image_url", image_url: { url: dataUrl } }, ...others.map(([, url]) => ({ type: "image_url", image_url: { url } }))] }], ...(options.signal ? { signal: options.signal } : {}) });
            const critic = parseFeatureCritic(typeof reply.message.content === "string" ? reply.message.content : "", id, 1 + others.length);
            emit({ type: "execution_status", name: "feature_review.critic", ok: !critic.problem && critic.majors.length === 0, summary: `${map.name} 독립 비평 ${critic.score ?? "?"}점 · major ${critic.majors.length}${critic.problem ? ` · ${critic.problem}` : ""}`, data: critic });
            return criticToVerdict(itemId, critic);
          } catch (error) {
            if (options.signal?.aborted) throw error;
            return { id: itemId, state: "unjudged" as const, why: `비평 호출 실패: ${error instanceof Error ? error.message.slice(0, 160) : String(error)}` };
          }
        }) : [];
        let crops = 0;
        for (const item of featureChecklist.judgeItems) {
          if (crops >= FEATURE_REVIEW_MAX_CROPS || !item.mapId || !item.area || !targets.includes(item.mapId)) continue;
          const map = ctx.project.maps[item.mapId]!;
          const x = Math.max(0, item.area.x - 1), y = Math.max(0, item.area.y - 1);
          const w = Math.min(map.width - x, item.area.w + 2), h = Math.min(map.height - y, item.area.h + 2);
          const crop = await render(item.mapId, x, y, w, h);
          if (crop) { images.push({ label: `항목 ${item.id} 자리 — ${item.mapId} 칸 (${x},${y}) ${w}×${h} 잘라 냄(2배)`, dataUrl: crop }); crops++; }
        }
        const derive = featureChecklist.size === 0;
        // 방 전체 구성(vqa 축 1) — 조수가 적은 항목은 이름 붙은 특징뿐이라, 쓰임 없는 구역·허공은 실행기가 항목 하나로 붙여 묻는다.
        if (!derive && !featureCriticEnabled) targets.forEach((id, n) => { if (handInterior(id)) featureChecklist.ensureRunnerItem(`whole-room-${n + 1}`, `${ctx.project.maps[id]!.name}: 방 전체가 요청한 장소로 한눈에 읽히고, 구역마다 쓰임이 보이며 쓰임 없는 빈 구역·검은 허공이 없다`, id); });
        let verdicts: FeatureVerdict[] = [];
        let imagesSeen: number | undefined;
        let judge = "none";
        if (images.length) {
          emit({ type: "execution_status", name: "feature_review.judging", ok: true, summary: `1배 그림 ${images.length}장으로 확인표 ${derive ? "(요청에서 항목 뽑기 포함) " : ""}판정 중` });
          const prompt = featureJudgePrompt(reviewTask, featureChecklist.judgeItems, images, derive);
          const messages = [{ role: "user", content: [{ type: "text", text: prompt }, ...images.map((img) => ({ type: "image_url", image_url: { url: img.dataUrl } }))] }];
          try {
            const reply = await eventAssistChat(null, { messages, ...(options.signal ? { signal: options.signal } : {}) });
            const text = typeof reply.message.content === "string" ? reply.message.content : "";
            const parsed = parseFeatureJudge(text, featureChecklist.judgeItems, images.length, derive);
            if (derive && parsed.derived?.length) featureChecklist.set({ items: parsed.derived }, (mapId) => { const m = ctx.project.maps[mapId]; return m ? { width: m.width, height: m.height } : undefined; }, "derived");
            verdicts = parsed.verdicts;
            imagesSeen = parsed.imagesSeen;
            judge = localCli ? `local-cli:${localCli}/${request.model ?? ""}` : `${request.provider}/${request.model ?? ""}`;
            if (parsed.problem) emit({ type: "execution_status", name: "feature_review.unjudged", ok: false, summary: parsed.problem });
          } catch (error) {
            if (options.signal?.aborted) throw error;
            verdicts = featureChecklist.judgeItems.map((i) => ({ id: i.id, state: "unjudged" as const, why: `판정 호출 실패: ${error instanceof Error ? error.message.slice(0, 160) : String(error)}` }));
          }
        } else {
          verdicts = featureChecklist.judgeItems.map((i) => ({ id: i.id, state: "unjudged" as const, why: `1배 그림을 얻지 못했다 — ${renderErrors.slice(-1)[0] ?? "렌더 경로 없음"}` }));
        }
        measured.push(...await Promise.all(criticRuns));
        const round = featureChecklist.record({ verdicts: [...verdicts, ...measured], imagesSent: images.length, ...(imagesSeen !== undefined ? { imagesSeen } : {}), judge, ms: Date.now() - t0 });
        emit({ type: "execution_status", name: "feature_review", ok: round.verdicts.every((v) => v.state === "pass"),
          summary: `1배 확인 ${round.round}바퀴 — 통과 ${round.verdicts.filter((v) => v.state === "pass").length} · 안 읽힘 ${round.verdicts.filter((v) => v.state === "fail").length} · 판정 불가 ${round.verdicts.filter((v) => v.state === "unjudged").length} (그림 ${images.length}장 보냄, 판정자가 받은 그림 ${imagesSeen ?? "?"}장, ${Math.round(round.ms / 1000)}초)${renderErrors.length ? ` · 렌더 실패 ${renderErrors.length}: ${renderErrors.slice(-2).join(" / ")}` : ""}`,
          data: { round: round.round, imagesSent: images.length, imagesSeen, judge } });
        emitFeatureChecklist(round.verdicts.every((v) => v.state === "pass"));
        return round;
      };
      let previousFailing = "", unchanged = 0, longestRepair = 0;
      for (let rebuild = 0; ; rebuild++) {
        if (fatal || rejected || options.signal?.aborted || turns >= maxTurns) break;
        const targets = targetIds();
        if (!targets.length) break;
        targets.forEach((id) => reviewedMapIds.add(id));
        const round = await judgeRound(targets);
        const open = round.verdicts.filter((v) => v.state !== "pass");
        if (!open.length) break;
        const failing = round.verdicts.filter((v) => v.state === "fail");
        // 고치기 한 바퀴가 3~6분 걸린다(Sonnet high 의 평면 다시 쓰기) — 지난 바퀴 길이(처음은 3분)를 더해 한도를 넘길 바퀴는 시작하지 않는다.
        const overBudget = Date.now() - started + Math.max(180_000, longestRepair) > budgetMs;
        // 같은 항목이 두 번 고친 뒤에도 그대로 실패면 더 돌려도 같은 자리를 맴돈다 — 바퀴를 아껴 보고로 넘긴다.
        const failingKey = failing.map((v) => v.id).sort().join("|");
        unchanged = failingKey && failingKey === previousFailing ? unchanged + 1 : 0;
        previousFailing = failingKey;
        const stuck = unchanged >= (polish ? 3 : 2);
        if (!failing.length || rebuild >= maxRebuilds || overBudget || stuck || turns >= maxTurns) {
          const reason = !failing.length ? "판정자가 일부 항목을 판정하지 못했다(확인 안 됨)." : rebuild >= maxRebuilds ? `고치기 ${maxRebuilds}바퀴를 다 썼다.` : stuck ? "같은 항목이 두 번 고친 뒤에도 그대로 안 읽힌다." : overBudget ? "작업 시간 한도에 닿아 더 고치지 않는다." : "턴 한도에 닿았다.";
          emit({ type: "execution_status", name: "feature_review.unresolved", ok: false, summary: `${reason} 남은 항목 ${open.length}개` });
          if (!fatal && !rejected && turns < maxTurns && !options.signal?.aborted) await promptResuming(featureShortfallPrompt(featureChecklist.allItems, round.verdicts, reason));
          break;
        }
        const repairStarted = Date.now();
        emit({ type: "execution_status", name: "feature_review.repair", ok: true, summary: `${polish ? "다듬기" : "고치기"} ${rebuild + 1}/${maxRebuilds}바퀴 · 경과 ${Math.round((Date.now() - started) / 60_000)}분${polish ? ` / ${Math.round(budgetMs / 60_000)}분` : ""}`, data: { round: rebuild + 1, maxRounds: maxRebuilds, elapsedMs: Date.now() - started, budgetMs, polish: !!polish } });
        await promptResuming(featureRepairPrompt(rebuild + 1, maxRebuilds, featureChecklist.allItems, round.verdicts));
        longestRepair = Math.max(longestRepair, Date.now() - repairStarted);
      }
      if (featureChecklist.roundCount) { featureChecklist.finish(); emitFeatureChecklist(featureChecklist.latest()?.verdicts.every((v) => v.state === "pass") ?? false); }
    }
    // v1 게임 하나를 만드는 요청: 모델이 끝내 안 고른 겉모습 기본값(전투 곡·전투 배경·파티 모습·창 모양·게임 오버)을 v2 끝맺음과 같은 규칙으로 채운다.
    // 실측(2026-11-05 gpt-only-game 5차, Terra 혼자): 다섯 판 모두 엔딩까지 플레이됐지만 네 판이 편집기 기본 전투 곡·배경·게임 오버를 그대로 냈다.
    // 맵 범위 실행(scopeStrict + mapIds)은 체크포인트가 그 맵만 합친다 — system·database·meta 채움이 사라지므로 부르지 않는다.
    const mapScoped = request.scopeStrict !== false && request.mapIds.length > 0;
    // 턴 상한·시간 예산으로 afterMain 의 ③ autoBuild(applyShipDefaults)가 돌지 못한 v2 전체 게임도 포함해
    // 겉모습 기본값(uiLook · menuUiStyle · 전투 배경 · 보스 5×4 · 더미 정리)을 안전망으로 채운다(JRPG R5 6/6 menuUiStyle:null 회귀 방지).
    const needsLookSafetyNet = !options.v2 || !ctx.project.system.uiLook || !ctx.project.system.menuUiStyle;
    const builtWholeGameThisTurn =
      wantsWholeGame(request.task)
      || buildsWholeGame(ctx.project, request.task)
      || (isFreshProject(base) && Object.values(ctx.project.maps).some((m) => (m.events?.length ?? 0) > 0));
    if (!isLeadOrchestrator && needsLookSafetyNet && !mapScoped && (!fatal || stoppedAtTurnCap) && !rejected && !isReadOnly && !options.signal?.aborted && builtWholeGameThisTurn) {
      // v1 은 database 등을 accepted 와 참조로 공유한다(ownHeavyForInPlaceEdits 는 v2 전용) — 제자리로 고치면 마지막 체크포인트가 변경을 못 본다.
      // 채우기가 만지는 네 키(system·maps·database·meta)만 복제한 초안에 적용한다.
      const draft: Project = { ...ctx.project, system: structuredClone(ctx.project.system), maps: structuredClone(ctx.project.maps), database: structuredClone(ctx.project.database), meta: structuredClone(ctx.project.meta) };
      const filled = applyLookDefaults(draft, request.task, request.projectKey ? String(request.projectKey) : "");
      if (filled.length) ctx.project = draft;
      if (filled.length) emit({ type: "execution_status", name: "look_defaults", ok: true, summary: `편집기 기본 겉모습을 채움: ${filled.join(" · ").slice(0, 300)}` });
    }
    // 이름에 맞는 아이콘이 없어 「대신 쓴 그림」(종류 기본 그림)이 붙은 레코드는 모델이 generate_item_icon 을 안 불렀어도 여기서 그린다 —
    // 사람이 고르지 않는다(2026-11-05 오너: 「이제 사람이 고르지 않아. AI 가 해야함」). 이어 짓기가 다 끝난 뒤라 이름·삭제가 확정됐고,
    // 마지막 체크포인트 전이라 연결이 함께 발행된다. 팀 구성원은 리드가 맡는다. 두 번 실패한 레코드는 대신 쓴 그림으로 남긴다.
    const iconMapScoped = request.scopeStrict !== false && request.mapIds.length > 0;
    const postTurnSoftBudgetMs = (() => {
      const raw = typeof process !== "undefined" ? Number(process.env?.OPRN_V2_TURN_BUDGET_MS ?? 630_000) : 630_000;
      return Number.isFinite(raw) && raw > 0 ? raw : 630_000;
    })();
    const overPostTurnArtBudget = Date.now() - started >= postTurnSoftBudgetMs;
    if (overPostTurnArtBudget && !isLeadOrchestrator && !fatal && !rejected && !isReadOnly && !options.signal?.aborted) {
      emit({ type: "execution_status", name: "v2.budget.skip_post_art", ok: true, summary: `턴 시간 예산(${Math.round((Date.now() - started) / 1000)}초) 도달 — 후처리 아이콘·캐릭터 자동 생성과 대사 윤문을 건너뛰고 정상 마감` });
    }
    if (!overPostTurnArtBudget && !isLeadOrchestrator && options.generateOpeningImage && !options.subscribeTeamMessages && !iconMapScoped && !(scopeGuard.scopeMapIds?.length && !scopeGuard.scopeAllowsSystem)
      && (!fatal || stoppedAtTurnCap) && !rejected && !isReadOnly && !options.signal?.aborted) {
      const pending = livePlaceholderIcons(ctx.project).filter(entry => entry.mark.attempts < ITEM_ICON_MAX_ATTEMPTS).slice(0, ITEM_ICON_RUN_BUDGET);
      if (pending.length) {
        const say = (summary: string) => emit({ type: 'execution_status', name: 'item.icon.progress', ok: true, summary });
        say(`이름에 맞는 아이콘이 없어 대신 쓴 그림 ${pending.length}개를 새로 그립니다: ${pending.map(entry => iconRecordOf(ctx.project, entry.collection, entry.id)?.name ?? entry.id).join(', ')}`);
        // The run budget (12) is larger than one model call's limit (8) — passing the default threw here and the run ended with no done event (2026-11-16 VM theme rewrite: 12 renamed states).
        const targets = prepareItemIconTargets(ctx.project, { targets: pending.map(({ collection, id }) => ({ collection, id })) }, ITEM_ICON_RUN_BUDGET);
        const iconDeadline = Math.min(Date.now() + ITEM_ICON_AUTO_WALL_MS, started + postTurnSoftBudgetMs + 45_000);
        const outcomes = await drawItemIcons(targets, { ctx, generate: options.generateOpeningImage, runTool: (c, n, a) => runTool(c, n, a), progress: say, ...(options.signal ? { signal: options.signal } : {}), deadline: iconDeadline });
        emit({ type: 'execution_status', name: 'item.icon.auto', ok: outcomes.every(o => o.ok), summary: itemIconSummary(outcomes), data: { made: outcomes.filter(o => o.ok).length, failed: outcomes.filter(o => !o.ok).length } });
      }
      // 역할과 맞지 않는 번들 칩으로 선 이름 붙은 사람(「무기점 주인」이 여관 앞치마 칩)을 만든다 — 걷기 칩은 공방 작업, 얼굴은 생성 브로커.
      // 모델이 generate_walk_chip 으로 만든 외형도 얼굴이 없으면 여기서 그린다(도구 응답 45초를 막지 않는다). 사람이 고르거나 적용하지 않는다.
      const misfits = misfitCharacters(ctx.project, runBase).filter(entry => !failedWalkChipEventKeys.has(`${entry.mapId}/${entry.eventId}`));
      const chipsLeft = Math.max(0, WALK_CHIP_RUN_BUDGET - walkChipStarts);
      const faceless = facelessNewAppearances(ctx.project, runBase, failedWalkChipAppearanceIds, startedWalkChipAppearanceIds);
      if (Date.now() - started < postTurnSoftBudgetMs && (misfits.length || faceless.length || facelessFitCharacters(ctx.project, runBase).length)) {
        const say = (summary: string) => emit({ type: 'execution_status', name: 'character.make.progress', ok: true, summary });
        const deadline = Math.min(Date.now() + CHARACTER_MAKE_WALL_MS, started + postTurnSoftBudgetMs + 45_000);
        const deps = {
          ctx, runTool: (c: ToolContext, n: string, a: Record<string, unknown>) => runTool(c, n, a), progress: say, deadline,
          drawFace: (args: Record<string, unknown>, signal?: AbortSignal) => {
            const charsetId = (args.appearancePortrait as { charset?: { resourceId?: string } } | undefined)?.charset?.resourceId;
            return options.generateOpeningImage!(openingImageProject(ctx.project, charsetId ? [charsetId] : []), args, signal);
          },
          ...(options.signal ? { signal: options.signal } : {}),
        };
        const startChip = renderToEditor ? async (appearanceId: string, description: string, name: string) => {
          await renderToEditor!(ctx.project, 'generate_walk_chip', { appearanceId, description, name }, options.signal);
          walkChipStarts += 1;
          startedWalkChipAppearanceIds.add(appearanceId);
        } : undefined;
        const facesLeft = () => Math.max(0, PORTRAIT_RUN_BUDGET - portraitDraws);
        const countedDraw = (args: Record<string, unknown>, signal?: AbortSignal) => {
          if (facesLeft() <= 0) return Promise.resolve({ ok: false as const, code: 'budget', summary: `이번 실행의 얼굴·흉상 상한 ${PORTRAIT_RUN_BUDGET}장을 다 썼다` });
          portraitDraws += 1;
          return deps.drawFace(args, signal);
        };
        const made = await makeCharacters(misfits, { ...deps, drawFace: countedDraw, chipsLeft, ...(startChip ? { startChip } : {}) });
        const madeIds = new Set(made.flatMap(o => o.appearanceId ? [o.appearanceId] : []));
        const faces = await drawFaces(faceless.filter(job => !madeIds.has(job.appearanceId)), { ...deps, drawFace: countedDraw });
        // 칩은 역할에 맞는데 검토된 짝 얼굴이 없어 대사창에 얼굴이 없는 사람(REFMAP 칩 대부분) — 외형을 잇고 얼굴만 그린다.
        const fitFaceless = facelessFitCharacters(ctx.project, runBase);
        const faceOnlyCap = facesLeft();
        const faceOnly = fitFaceless.length ? await makeCharacters(fitFaceless, { ...deps, drawFace: countedDraw, chipsLeft: faceOnlyCap, faceOnly: true }) : [];
        const outcomes = [...made, ...faces, ...faceOnly];
        const skippedAll = [...misfits.slice(chipsLeft), ...fitFaceless.slice(faceOnlyCap)];
        emit({ type: 'execution_status', name: 'character.make.auto', ok: outcomes.length > 0 && outcomes.every(o => Boolean(o.faceResourceId)) && skippedAll.length === 0, summary: characterMakeSummary(outcomes, skippedAll),
          data: { characters: outcomes.map(o => ({ name: o.target.name, appearanceId: o.appearanceId, chipStarted: o.chipStarted, faceResourceId: o.faceResourceId, reason: o.reason })) } });
      }
    }
    // 배치 품질은 권고 한 번뿐이다 — 거부하지 않고, 두 번째 결과는 숫자만 알린다(layoutQuality.ts).
    // 개념 카드가 빈칸이 정상이라고 한 공간(미궁 통로 등)은 빈칸·대칭 수리를 시키지 않는다(src/ai/conceptCards.ts).
    // 구성기가 구역마다 쓰임을 정해 깐 맵(composed-layout 표식, 예: compose_steampunk_city_map)도 뺀다 — inspectPiLayoutQuality 가 isComposedLayoutMap 으로 스스로 건너뛴다.
    // 전체 몬스터 게임도 뺀다 — 맵은 검수된 공용 캠페인이 깔고(포켓몬 마을·센터는 원래 트였고 대칭이다), 고칠 도구가 없어
    // 조수가 repair 를 한 번 더 부른 뒤 「마지막 변경 뒤 read/review_monster_game」 완료 검사에 걸려 실행 실패로 끝났다(2026-10-06 실측).
    if (!isLeadOrchestrator && !options.v2 && !fatal && !rejected && !isReadOnly && turns < maxTurns && !options.signal?.aborted && !conceptSkipsLayoutQuality(request.task) && !monsterGameProduction.requested) {
      const describe = (issues: typeof layout) => issues.map(i => `${i.mapId} ${i.problems.join(", ")}`).join(" / ");
      // 1배 특징 확인을 거친 맵은 빈 바닥(보정된 자)까지 그 루프가 봤다 — 옛 권고를 한 번 더 돌리지 않는다.
      let layout = inspectPiLayoutQuality(ctx.project, runBase, request.mapIds, reviewedMapIds);
      // 권고는 한 번뿐이다(팩 세트 맵 check_pack_map 재권고는 2026-10-07 팩 프리셋과 함께 지웠다).
      if (layout.length && turns < maxTurns && !options.signal?.aborted) {
        emit({ type: "execution_status", name: "layout_quality", ok: false, summary: `배치 품질 기준 미달 — 한 번 더 고칩니다: ${describe(layout)}`, data: layout });
        await promptResuming(piLayoutRepairPrompt(layout));
        layout = inspectPiLayoutQuality(ctx.project, runBase, request.mapIds, reviewedMapIds);
        emit({ type: "execution_status", name: "layout_quality", ok: layout.length === 0,
          summary: layout.length ? `배치 품질 수리 뒤에도 기준 미달: ${describe(layout)}` : "배치 품질 기준 통과", data: layout });
        // 다시 잰 숫자는 조수가 모른다 — 수리 턴의 보고가 「이상 없음」으로 끝났다(2026-10-11 사막 2건). 미달이면 고치게 하지 않고 보고에 적게만 한다.
        if (layout.length && !fatal && !rejected && turns < maxTurns && !options.signal?.aborted) await promptResuming(piLayoutShortfallPrompt(layout));
      }
    }
    let previousInteriorIssues = '';
    for (let attempt = 0; !isLeadOrchestrator && !fatal && !rejected && attempt < 2; attempt++) {
      const problems = interiorCompletion.inspect(ctx.project, runBase);
      const signature = JSON.stringify(problems);
      if (!problems.length || signature === previousInteriorIssues || turns >= maxTurns || options.signal?.aborted) break;
      previousInteriorIssues = signature;
      for (const name of ['inspect_interior_layout', 'show_map_region', 'paint_tiles', 'get_map_region']) {
        const shape = shapeFor(name); if (shape) declare(shape);
      }
      await agent.prompt('실내 완료 검사에서 다음 문제가 남았습니다. 완료라고 말하지 말고 실제 타일을 직접 수정하세요. 요청 조건을 줄이거나 가구로 빈칸만 메우지 마세요. 수정 후 같은 요구조건으로 inspect_interior_layout과 전체 show_map_region을 다시 호출하세요. 이 메시지는 오류 진단이며 정답 배치가 아닙니다.\n' + signature);
    }
    // 완성 뒤 대사 윤문 고리(src/ai/piAgent/dialoguePolishHook.ts) — 다른 완료 검사·고치기가 다 끝난 맨 끝에서 돈다(그 단계들도 글을 쓴다).
    // 드래그 선택 영역 직행(lockRegion)은 명시 요청(request.dialoguePolish === true)이 없는 한 별도 대사 윤문 라운드를 돌리지 않는다.
    if (!overPostTurnArtBudget && Date.now() - started < postTurnSoftBudgetMs && !isLeadOrchestrator && !fatal && !rejected && !options.signal?.aborted && (!lockRegion || request.dialoguePolish === true) && dialoguePolishHookEnabled({
      requested: request.dialoguePolish, readOnly: isReadOnly, teamMember: !!options.subscribeTeamMessages,
      featurePolish: !!polish, env: process.env.OPRN_DIALOGUE_POLISH_HOOK,
    })) {
      dialoguePolishReport = await runDialoguePolishHook();
    }
  } finally {
    unsubscribeTeamMessages?.();
    clearTimeout(timer);
    options.signal?.removeEventListener("abort", onAbort);
    unsubscribeFallback();
    unsubscribe();
    deltas.dispose();
    await localLoop?.dispose();
  }
  if (rejected) throw new Error(fatal || "적용이 중단되었습니다.");
  // 마지막 한 방울 — 툴 경계 밖에서 바뀐 것까지 캔버스에 닿게 한다. 이미 보낸 것은 diff 가 걸러낸다.
  // 턴 상한으로 멈춘 실행도 보낸다 — 위 겉모습 채움처럼 모델 없이 바뀐 것이 있다.
  if ((!fatal || (stoppedAtTurnCap && !options.signal?.aborted)) && !rejected) {
    // 마지막 체크포인트의 내용 거부는 되돌린 상태(마지막 수용본)로 마무리한다.
    const capFatal = stoppedAtTurnCap ? fatal : undefined;
    try { await checkpoint("마지막 단계", "finish_stage"); }
    catch (error) {
      // 턴 상한 실행의 끝마무리가 거부됐다 — 모델 작업은 이미 도구마다 보냈다. 끝마무리만 버리고 턴 상한 중단으로 끝낸다(실행을 던지지 않는다).
      if (capFatal) {
        rejected = false;
        fatal = capFatal;
        ctx.project = snapshotProjectKeepingHeavy(accepted);
      } else if (rejected) throw error;
      emit({ type: "error", message: error instanceof Error ? error.message : String(error) });
    }
  }
  emitMapDelta();
  if (fatal && toolCalls === 0) throw Object.assign(new Error(fatal), { status: 502 });
  // 글 답 없이 끝난 실행(2026-10-25 romance-seoul-v2: 적용 대기 46분 중단 뒤 다음 차례들이 20초 만에 빈 답으로 «정착»했다).
  // 빈 보고로 두지 않고, 무엇을 했는지와 함께 «보고 없이 끝났다»고 정직하게 남긴다.
  if (!fatal && !answered && !options.signal?.aborted) {
    const note = toolCalls
      ? `AI 가 도구를 ${toolCalls}번 쓴 뒤 보고 없이 끝났습니다(오류 ${toolErrors}번). 요청이 다 됐는지 확인되지 않았습니다 — 결과를 확인하거나 다시 보내 주세요.`
      : "AI 가 아무 일도 하지 않고 보고 없이 끝났습니다. 요청은 처리되지 않았습니다 — 다시 보내 주세요(같으면 모델을 바꿔 보세요).";
    emit({ type: "execution_status", name: "run.no_answer", ok: false, summary: note });
    emit({ type: "assistant", text: note });
  }
  const interiorProblems = isLeadOrchestrator ? [] : interiorCompletion.inspect(ctx.project, runBase);
  if (interiorProblems.length) emit({ type: 'error', message: '실내 미완료: ' + JSON.stringify(interiorProblems) });
  const done: PiAgentDoneEvent = {
    ...(monsterGameProduction.requested ? { monsterGameProduction: { issues: monsterGameProduction.inspect(ctx.project), playbackVerified: false as const } } : {}),
    ...(gameSystemProduction.requested ? { gameSystemProduction: { issues: gameSystemProduction.inspect(ctx.project), playbackVerified: false as const } } : {}),
    ...(openingProduction.requested ? { openingProduction: { issues: openingProduction.inspect(ctx.project, base), playbackVerified: false as const } } : {}),
    ...(isLeadOrchestrator ? {} : { interiorCompletion: interiorProblems }),
    type: "done",
    ...(dialoguePolishReport ? { dialoguePolish: dialoguePolishReport } : {}),
    ...(fatal ? { stoppedEarly: fatal } : {}),
    project: isLeadOrchestrator ? base : ctx.project,
    stats: { ms: Date.now() - started, turns, toolCalls, toolErrors, ...(usage ? { usage } : {}), ...(localLoop ? (() => { const local = localLoop.stats(); return { engine: local.engine, billing: local.billing, ...(local.costUsd !== undefined ? { costUsd: local.costUsd } : {}),
      exposure: { systemChars: local.weight.systemChars, toolsListed: local.weight.listCount, listChars: local.weight.listChars, listChanged: local.listChanged,
        ...(local.weight.systemSections ? { systemSections: local.weight.systemSections } : {}), ...(local.weight.listTop ? { listTop: local.weight.listTop } : {}), ...(local.weight.firstList ? { firstList: local.weight.firstList } : {}),
        ...(local.weight.requests ? { requests: local.weight.requests } : {}), results: local.weight.results } }; })() : {}),
      ...(sideUsage.calls ? { review: { ...sideUsage, totalTokens: sideUsage.input + sideUsage.output + sideUsage.cacheRead + sideUsage.cacheWrite } } : {}),
      ...(leadUsage.calls ? { lead: { ...leadUsage, model: split?.lead.model, totalTokens: leadUsage.input + leadUsage.output + leadUsage.cacheRead + leadUsage.cacheWrite } } : {}) },
    ...(localLoop ? { session: { reused: Boolean(resumeSessionId), ...(localLoop.conversationId() ? { conversationId: localLoop.conversationId()! } : {}), ...(sessionDecision.kind === "fresh" ? { skippedReason: sessionDecision.reason } : {}) } } : {}),
    changedKeys: isLeadOrchestrator ? [] : changedProjectKeys(base, ctx.project),
    // 정본 증거는 이 프로세스 안에만 살아 있다 — 브라우저 수용 게이트가 쓸 수 있게 다이제스트로 내보낸다.
    spatialProof: isLeadOrchestrator ? null : exportSpatialToolProof(ctx.project),
  };
  // 다음 워커 실행이 같은 지시문·도구·모델이면 이 대화를 이어 쓸 수 있게 남긴다(piEngineSessions.ts).
  if (localLoop && sessionKey) {
    const conversationId = localLoop.conversationId();
    if (conversationId) rememberEngineSession(sessionKey, localLoop.conversationFingerprint(), conversationId);
  }
  emit(slimDoneEvent(done, base));
  return done;
}

/** 모델에게 돌려줄 판정 요약. 점수표 전체가 아니라 고른 이유와 다음 행동만 준다. */
function critiqueSummary(critique: StillCritique) {
  const winner = critique.scores.find(s => s.id === critique.winnerId);
  return { verdict: critique.verdict, judge: critique.judge, winnerId: critique.winnerId, winnerTotal: winner?.total, winnerNotes: winner?.notes, candidates: critique.scores.map(s => ({ id: s.id, total: s.total, cast: s.cast, notes: s.notes })), ...(critique.verdict === 'regenerate' ? { fix: critique.fix } : {}) };
}
