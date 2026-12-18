import { playLiftRide } from "@/player/playSceneLiftRide";
import { armDialogueConfirmRelease } from "@/player/confirmMashGuard";
import { releaseOrphanedFadeOut } from "@/player/playSceneScreenEffects";
import { sendMapPursuersHome, sendPursuerHome } from "@/player/pursuitNavigation";
import { isTouchUiHost } from "@/player/touchTap";
import { stepStopReason, stopsReading } from "@/project/dialogueSystem";
import { applySpriteLookStep, playParticleEffect } from "@/player/playSceneFieldStaging";
import { playQuickTimeEvent, playTeleportMenu, playTimedChoice } from "@/player/playSceneMinigames";
import { mapTileSize } from "@/project/tileGeometry";
import { cancelFurniturePush } from './furniturePushAnimation';
import { friendshipDeltaEmote } from "@/project/emotes";
import { showRelationshipPulse } from "@/player/playSceneRelationshipPulse";
import { showSceneEmote } from "@/player/playSceneEmotes";
import {
  playActionGaugeOverlay,
  playImpactFrame,
  playInputTextOverlay,
  playLocationBannerOverlay,
  playPushPullObject,
  playReadDocumentOverlay,
  playSpeechBubble,
} from "@/player/playSceneExpansionRuntime";
import {
  applyCrisisCountdownStep,
  applyVisionConeStep,
  playBossIntroOverlay,
  playCharacterLeap,
  playCombinationLockOverlay,
  playInspectHotspotOverlay,
  playRadialChoiceWheelOverlay,
  playScrollingTextOverlay,
  playThrowProjectile,
  playToastNotificationOverlay,
} from "@/player/playSceneExpansionRuntimeV3";
import { showSceneFloatingText } from "@/player/playSceneFloatingText";
import {
  clearAudioState,
  erasePictureState,
  evalCondition,
  DEFAULT_MESSAGE_WINDOW_SETTINGS,
  setAudioState,
  showPictureState,
} from "@/project/session";
import { playMonsterSfx } from "@/player/monsterSfx";
import { actorPictureActorId } from "@/player/pictures/pictureResources";
import { playDoorOpenBeforeTransfer } from "@/player/playSceneFieldFx";
import { walkIntoDoorway } from "@/player/playSceneDoorEntry";
import { store } from "@/project/store";
import { battleStepCanLose } from "@/player/battleDuel";
import { COMPANION_SCENE_FLAG, syncFollowerSceneVisibility } from "@/player/playSceneFollowers";
import { setEventSpritePattern } from "@/player/eventSpriteResources";
import { playAudioCommand, stopAudioChannel, stopAudioCommand } from "@/player/audio";
import { resolveEventPage } from "@/project/io";
import { createInterpreter, type StepResult } from "@/player/interpreter";
import type { Interpreter } from "@/player/interpreter";
import { applyDialogueFacing } from "@/player/playSceneDialogueFacing";
import { stageBusts } from "@/player/playSceneBustStage";
import { playInn, playShop } from "@/player/playSceneCommerce";
import { playOpenChest } from "@/player/playSceneChest";
import { dialogueHost, dialogueUi } from "@/player/playSceneDom";
import { resolveDialogueSpeakerName } from "@/player/dialogue";
import { showNameEntry } from "@/player/nameEntry/nameEntryOverlay";
import { nameEntryShowcaseHero } from "@/player/nameEntry/nameEntryShowcase";
import { applyTimerStep } from "@/player/playSceneTimers";
import { startPlayerRoute } from "@/player/playSceneMovement";
import { holdBlockedCommandRoute } from "@/player/playerRouteState";
import { PLAYER_MOVE_TARGET } from "@/project/moveRouteTarget";
import { resolvePlayerBody } from "@/project/playerFootprint";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { resourceDisplayName, showAudioIndicator } from "@/player/resourceDisplay";
import { assertNever } from "@/player/playSceneTypes";
import { tryBoardVehicle, tryGetOffVehicle } from "@/player/playSceneVehicles";
import type { Command, MessageWindowSettings, MoveCommand } from "@/project/types";
import { characterSpriteY, footprintSpriteX } from "@/player/characterDepth";
import { waitForEventKey } from "@/player/eventInput";
import { abortHop, PLAYER_SHADOW_KEY } from "@/player/characterHopRuntime";
import { applyCameraControl, interruptCameraForCutsceneSkip, restoreCameraAfterCutsceneSkip } from "@/player/playSceneCamera";
import { cutsceneRouteEnd, placeAtRouteEnd, settleInFlightCutsceneRoutes } from "@/player/cutsceneInstantMove";
import { fastForwardAction, withoutWait } from "@/player/cutsceneFastForward";
import { cameraViewOrigin } from "@/player/cameraScreen";
import { applyLightingStep } from "@/player/playSceneLighting";
import { playMapAnimation } from "@/player/playSceneMapAnimations";
import { playPathfindMove, settlePathfindInstantly } from "@/player/playScenePathfinding";
import { conditionWaitScenes, isRuntimeEventIdle } from "@/player/runtimeConditionWait";
import { playMovieOverlay } from "@/player/playSceneMovies";
import { applyWeatherStep } from "@/player/playSceneWeather";
import { applyEventRelocationStep, placePlayerOnCurrentMap } from "@/player/playSceneMapCommands";
import { recoverPlayerFromTerrain } from "@/project/terrainLandingRecovery";
import { showBattleAdmissionError } from "@/player/playSceneOverlays";
import { recordSceneSafetyStop } from "@/player/playSceneSafetyStop";
import { runtimeEventViewsForMap, runtimePageContext, type RuntimeEventView } from "@/project/runtimeEventState"
import {
  CUTSCENE_END_LABEL,
  isCutsceneInputLocked,
  isCutsceneSkippable,
  releaseCutsceneControlForOwner,
} from "@/player/cutsceneControl";
import { isFieldSpawnEventId } from "@/player/fieldSpawns";
import { isActionCombatSceneActive } from "@/player/playSceneActionCombat";
import { despawnFieldEnemyForScene, runFieldSpawnEventBattle, spawnFieldEnemyForScene } from "@/player/playSceneFieldSpawns";
import { playCommandBattle } from "./commandBattle";
import { claimForeground, foregroundOwner } from "./foregroundControl";
import { applyAdvanceTimeStep, applySetTimeStep } from "@/player/playSceneTime";
import { advanceSocialSlotClock } from "@/player/socialSlotClock";
import { friendshipDisplayMax, resolveSocialLoop, socialSlotsExhausted } from "@/project/socialLoop";
import { resolveTimeSystem } from "@/project/gameTime";
import { formatFriendshipFeedback, isGiftableEvent, isGiftSystemEnabled, isTalkFriendshipEnabled, trySocialTalk } from "@/project/friendship";
import { playGiftSelection } from "@/player/playSceneGift";
import { playPresentItem } from "@/player/playScenePresentItem";
import { playCraftShop } from "@/player/playSceneCraftShop";
import { playPlanSchedule } from "@/player/playScenePlanSchedule";
import { playTacticsBattle } from "@/player/playSceneTactics";
import { applyBattleDefeat } from "@/player/playSceneDefeat";
import { completeDetectionEncounter } from "@/project/npcBehavior";
import { diagnosticObserved, diagnosticToken, publishDiagnostic } from "@/util/diagnosticObserver";
import { getCharacterProfile, resolveCharacterSpeaker } from "@/project/characterProfiles";
import { resolveDialogueLook } from "@/project/dialogueStyles";
import { effectiveDialogueStyleId } from "@/project/uiLook";
import { dialogueSceneHooks } from "@/player/playSceneDialogueHooks";
import { reportEndingClear } from "@/player/playSceneOverlays";
import { activeEventRunLog } from "@/player/eventRunLog";
import { emitChaseNoise } from "@/player/chaseNoise";
import { CHASE_NOISE_RADIUS } from "@/project/chaseBrain";

export type RunCommandsOptions = {
  readonly allowNested?: boolean;
  readonly isCurrent?: () => boolean;
  readonly onComplete?: () => void;
  /** 전투 입장 거부처럼 호스트가 처리한 실패로 끝났을 때(완료 영수증은 남기지 않는다). */
  readonly onHandledFailure?: () => void;
  readonly continueAfterTransfer?: boolean;
};

/** 조사로 실행한 이벤트의 첫 단 명령이 스위치·셀프 스위치를 바꾸면 레버 소리, 효과음만 울리면 작은 소리. */
function actionEventNoiseRadius(trigger: string, commands: readonly Command[]): number {
  if (trigger !== "action") return 0;
  let radius = 0;
  for (const command of commands) {
    if (command.kind === "setSwitch" || command.kind === "setSelfSwitch") return CHASE_NOISE_RADIUS.lever;
    if (command.kind === "playAudio" && (command.channel === "se" || (command.channel === undefined && !command.loop))) radius = CHASE_NOISE_RADIUS.sound;
  }
  return radius;
}

export async function runEvent(scene: PlaySceneContext, eventId: string): Promise<void> {
  if (scene.running) return;
  if (isFieldSpawnEventId(eventId) && isActionCombatSceneActive(scene)) { scene.lastActionTargetKey = ""; return; }
  if (isFieldSpawnEventId(eventId) && await runFieldSpawnEventBattle(scene, eventId)) return;
  const view = runtimeEventViewsForMap(store.getCurrent(), scene.map, scene.session, scene.eventPositions)
    .find((entry) => entry.event.id === eventId);
  if (!view) { scene.lastActionTargetKey = ""; return; }
  const event = view.event;
  const page = view.page;
  if (!page && event.condition && !evalCondition(scene.session, event.condition, undefined, { map: scene.map })) { scene.lastActionTargetKey = ""; return; }
  const dialogue = dialogueUi(scene);
  if (!dialogue) {
    console.warn("[player] dialogue UI missing");
    scene.lastActionTargetKey = "";
    return;
  }
  const commands = page?.commands ?? event.commands;
  const session = scene.session;
  // 레버·스위치·효과음을 울린 조사 이벤트는 소리를 낸다 — 곁의 추격자가 듣고 그 자리로 와서 뒤진다(@/player/chaseNoise).
  const noise = actionEventNoiseRadius(view.trigger.kind, commands);
  if (noise > 0) emitChaseNoise(session, scene.map.id, { x: view.x, y: view.y }, noise);
  const completionPageId = page?.detectionEncounter ? page.id : undefined;
  const options: RunCommandsOptions = completionPageId === undefined ? {} : {
    continueAfterTransfer: true,
    onComplete: () => completeDetectionEncounter(session, eventId, completionPageId),
  };
  const activeSession = scene.session;
  try {
    if (shouldOfferGiftMenu(event, page, store.getCurrent())) {
      armDialogueConfirmRelease();
      const action = await showGiftMenu(scene, event, page?.name);
      if (action === "talk") await runTalkPath(scene, event, commands, eventId, options);
      else if (action === "gift") await runGiftSelection(scene, event);
      else scene.lastActionTargetKey = "";
      return;
    }
    await runTalkPath(scene, event, commands, eventId, options);
  } catch (error) {
    // Social feedback is outside runCommands, but has the same cancellation boundary.
    if (error instanceof DOMException && error.name === "AbortError"
      && (scene.session !== activeSession || scene.sys?.isActive() === false)) return;
    throw error;
  }
}

/**
 * 메뉴 «바라보는 대상에 사용»: 아이템 사용 페이지(itemUsed 조건)의 명령을 그 이벤트 소유로 실행한다.
 * 실행하는 동안 session.itemUsedId 가 남아 있어 페이지 안의 조건 분기도 같은 아이템을 본다.
 */
export async function runItemUsePage(scene: PlaySceneContext, eventId: string, commands: readonly Command[], itemId: string): Promise<void> {
  if (scene.running) return;
  const session = scene.session;
  session.itemUsedId = itemId;
  try {
    await runCommands(scene, commands, eventId);
  } finally {
    if (session.itemUsedId === itemId) delete session.itemUsedId;
    scene.refreshRuntimeSurfaces();
  }
}

async function runGiftSelection(scene: PlaySceneContext, event: CommandSourceEvent): Promise<void> {
  const activeSession = scene.session;
  const previousRunning = scene.running;
  const previousInputEnabled = scene.inputEnabled;
  scene.running = true;
  scene.setInputEnabled(false);
  try {
    await playGiftSelection(scene, event);
  } finally {
    if (scene.session === activeSession && !scene.battleAbortController && scene.sys?.isActive() !== false) {
      scene.running = previousRunning;
      scene.lastActionTargetKey = "";
      scene.setInputEnabled(previousInputEnabled);
      // 대화 세션이 끝나는 자리 — 퇴장 연출을 재생하고 빠진다(transfer 만 하드 컷).
      dialogueUi(scene)?.close();
      scene.refreshRuntimeSurfaces();
    }
  }
}

async function runTalkPath(
  scene: PlaySceneContext,
  event: CommandSourceEvent,
  commands: readonly Command[],
  eventId: string,
  options: RunCommandsOptions = {}
): Promise<void> {
  const activeSession = scene.session;
  await runCommands(scene, commands, eventId, options);
  // An abandoned command run is not a completed social interaction.
  if (scene.session !== activeSession || scene.sys?.isActive() === false) return;
  // Action-scoped, once per interaction (not gift path; multi-text cannot re-fire).
  if (!isTalkFriendshipEnabled(event)) return;
  const page = resolveEventPage(event, scene.session, runtimePageContext(store.getCurrent(), scene.map, scene.session, scene.eventPositions));
  const trigger = page?.trigger ?? event.trigger;
  if (trigger.kind !== "action") return;
  const result = trySocialTalk(scene.session, event, store.getCurrent());
  if (!result.ok && result.reason !== "no-slots") return;
  const project = store.getCurrent();
  const loop = resolveSocialLoop(project);
  let endsDay = false;
  if (result.ok) {
    // 소셜 루프: 호감 대화 한 번이 하루 시간대 한 칸을 쓴다 — 시계도 그만큼 간다.
    advanceSocialSlotClock(project, scene.session);
    endsDay = !!loop && socialSlotsExhausted(scene.session, loop) && resolveTimeSystem(project)?.forceSleep === true;
    showSceneEmote(scene, event.id, friendshipDeltaEmote(result.delta));
  }
  scene.syncRuntimeState();
  const dialogue = dialogueUi(scene);
  if (!dialogue) return;
  const previousRunning = scene.running;
  const previousInputEnabled = scene.inputEnabled;
  scene.running = true;
  scene.setInputEnabled(false);
  try {
    const feedback = result.ok
      ? formatFriendshipFeedback({ delta: result.delta, friendship: result.friendship, max: friendshipDisplayMax(project) })
        + (result.capped ? " (오늘은 이 사람에게서 얻을 수 있는 만큼 얻었다)" : "")
        + (result.slotsLeft !== undefined ? ` · 오늘 남은 시간 ${result.slotsLeft}` : "")
        + (endsDay ? " · 하루가 저문다." : "")
      : "오늘은 더 이야기할 시간이 없다. 내일 다시 만나자.";
    await dialogue.showText({
      speaker: resolveCharacterSpeaker(store.getCurrent(), event),
      body: feedback,
      textContext: { session: scene.session, project: store.getCurrent() },
      playerTileY: scene.tileY,
      mapHeight: scene.map.height,
    });
  } catch (error) {
    // 마지막 칸의 시계는 하루 끝 1분 앞에 서 있어, 피드백이 떠 있는 동안 자연 시계가 강제 취침을 먼저 건다 — 그 취침이
    // 열린 대사를 가져가며 끊는 것이다(런타임 QA 실측 「Text cancelled」). 하루가 이미 넘어가는 중이면 정상 흐름이다.
    const takenOverBySleep = endsDay && scene.timeSleepInProgress
      && error instanceof DOMException && error.name === "AbortError";
    if (!takenOverBySleep) throw error;
  } finally {
    // 취침이 이미 대화창(에필로그)을 쥐고 있으면 여기서 닫지 않는다.
    if (scene.session === activeSession && !scene.battleAbortController && scene.sys?.isActive() !== false) {
      scene.running = previousRunning;
      scene.lastActionTargetKey = "";
      scene.setInputEnabled(previousInputEnabled);
      if (!scene.timeSleepInProgress) dialogue.close();
      scene.refreshRuntimeSurfaces();
    }
  }
  // 칸을 다 쓴 날은 저문다 — 잠자리 이벤트가 없어도 하루가 넘어가고, 기한 엔딩(onDayEnd)이 센다.
  if (endsDay && scene.session === activeSession && scene.sys?.isActive() !== false) await scene.sleepUntilMorning();
}

function shouldOfferGiftMenu(event: CommandSourceEvent, page: RuntimeEventView["page"] | undefined, project: ReturnType<typeof store.getCurrent>): boolean {
  const trigger = page?.trigger ?? event.trigger;
  return trigger.kind === "action" && isGiftSystemEnabled(project) && isGiftableEvent(project, event);
}

type CommandSourceEvent = RuntimeEventView["event"];

async function showGiftMenu(
  scene: PlaySceneContext,
  event: CommandSourceEvent,
  speaker: string | undefined
): Promise<"talk" | "gift" | "cancel"> {
  const dialogue = dialogueUi(scene);
  if (!dialogue) return "cancel";
  const previousRunning = scene.running;
  const previousInputEnabled = scene.inputEnabled;
  scene.running = true;
  scene.setInputEnabled(false);
  try {
    const choice = await dialogue.showChoices({
      prompt: getCharacterProfile(store.getCurrent(), event.characterId)?.displayName ?? speaker ?? event.id,
      options: [{ text: "대화하기" }, { text: "선물하기" }, { text: "취소" }],
      settings: scene.session.messageWindowSettings ?? DEFAULT_MESSAGE_WINDOW_SETTINGS,
      cancelBehavior: "choice3",
      textContext: { session: scene.session, project: store.getCurrent() },
      playerTileY: scene.tileY,
      mapHeight: scene.map.height,
    });
    if (choice === 1) return "gift";
    if (choice === 0) return "talk";
    return "cancel";
  } finally {
    scene.running = previousRunning;
    scene.setInputEnabled(previousInputEnabled);
  }
}

export async function runCommands(
  scene: PlaySceneContext,
  commands: readonly Command[],
  currentEventId?: string,
  options: RunCommandsOptions = {}
): Promise<void> {
  if (scene.running && options.allowNested !== true) return;
  const dialogue = dialogueUi(scene);
  if (!dialogue) { console.warn("[player] dialogue UI missing"); return; }
  const previousRunning = scene.running, previousInputEnabled = scene.inputEnabled;
  const lease = options.allowNested === true ? undefined : claimForeground(scene);
  if (options.allowNested !== true && !lease) return;
  armDialogueConfirmRelease();
  const owner = foregroundOwner(scene), activeSession = scene.session;
  const current = () => scene.session === activeSession && foregroundOwner(scene) === owner
    && owner?.current() !== false && options.isCurrent?.() !== false;
  scene.running = true; scene.setInputEnabled(false);
  const project = store.getCurrent();
  const runTrace = activeEventRunLog()?.trace("foreground", activeSession, currentEventId);
  const base = createInterpreter([...commands], activeSession, project, {
    onScreenFade: armDialogueConfirmRelease,
    ...(runTrace ? { trace: runTrace } : {}),
    currentEventId, continueAfterTransfer: options.continueAfterTransfer, getEventPositions: () => scene.eventPositions,
    isEventIdle: target => isRuntimeEventIdle(scene, target),
    onFactionStanceChanged: () => invalidateFactionRetargetCache(scene),
    onFriendshipChanged: (npcKey, delta) => showRelationshipPulse(scene, npcKey, delta),
    onSafetyStop: (stop) => recordSceneSafetyStop(scene, stop),
    // 건너뛴 장면의 카메라·레터박스는 라벨에 닿는 순간 되돌린다 — 라벨 뒤 정리 명령이 그 위에 다시 정할 수 있게(D3).
    onFastForwardEnd: () => { cameraRestorePending = false; restoreCameraAfterCutsceneSkip(scene); },
  });
  let cameraRestorePending = false;
  // An awaited UI result must never resume commands after its owner/page/session was cancelled.
  const interpreter: Interpreter = { ...base, resume: value => current() ? base.resume(value) : { kind: "done" } };
  const skipController = createCutsceneSkipController(scene, interpreter, () => { cameraRestorePending = true; });
  const diagnosticOwner = diagnosticToken();
  const changedTerrainMaps = new Set<string>();
  const observe = (phase: "started" | "completed" | "cancelled" | "failed") => {
    if (phase !== "started") runTrace?.end(phase);
    if (diagnosticOwner && diagnosticOwner === diagnosticToken() && diagnosticObserved("event")) publishDiagnostic({ category: "event", phase, count: commands.length });
  };
  observe("started");
  try {
    let result = interpreter.start(), normalCompletion = true, handledFailure = false, lostBattle = false, fastForwardSteps = 0;
    // 첫 걸음이 다른 맵으로 가는 이동(문·출구 이벤트)이면 지금 맵을 다시 그리지 않는다 — 곧 버릴 맵의 타일·이벤트를
    // 다시 깔면서 쓰레기 수거까지 겹쳐, 문 칸을 밟는 순간 한 프레임이 100ms 넘게 멈췄다(2026-10-24 프로파일).
    if (!(result.kind === "transfer" && result.mapId !== scene.map.id)) scene.refreshRuntimeSurfaces();
    while (result.kind !== "done" && current()) {
      const step = result;
      // 컷신 안에서 연 전투·메뉴 동안에는 「Esc 두 번: 컷신 건너뛰기」를 내린다 — 전투 화면 오른쪽 위 배속 표시 자리를 덮고
      // 전투 안내 띠와 겹쳤고(폴른 스타 1막 VQA 2026-10-31), 저장 메뉴의 명령 목록 머리를 덮었다(2막 첫 플레이 B13).
      // 화면 전체를 차지하는 UI 걸음(SCREEN_UI_STEPS)이 끝나 다음 걸음이 오면 다시 뜬다.
      // 선택지·입력·전투·메뉴처럼 플레이어가 고르는 걸음 동안에는 건너뛰기를 받지 않는다 — 그 창의 취소 키도 Esc 라,
      // 취소하려고 두 번 누른 Esc 가 몰래 빨리 감기를 걸어 고른 뒤의 대사가 사라졌다. 안내도 내린다.
      const choosing = fastForwardAction(step) === "stop";
      skipController.setChoosing(choosing);
      if (choosing || SCREEN_UI_STEPS.has(step.kind)) scene.clearRuntimeOverlay("cutscene-skip-hint");
      else if (isCutsceneSkippable(activeSession)) scene.showRuntimeOverlay("cutscene-skip-hint", isTouchUiHost(scene.game?.canvas) ? "B 두 번: 컷신 건너뛰기" : "Esc 두 번: 컷신 건너뛰기");
      if (step.kind === "changeTile") changedTerrainMaps.add(step.mapId);
      if (interpreter.isFastForwarding()) {
        const action = fastForwardAction(step);
        if (action === "stop" || ++fastForwardSteps > FAST_FORWARD_STEP_LIMIT) {
          // 고르기·전투·맵 이동은 대신하지 않는다. 상한을 넘긴 빨리 감기(끝나지 않는 Wait Until 등)는 예전처럼 라벨로 뛴다.
          // 멈추면 남은 장면은 연출 카메라 그대로 본다 — 되돌리지 않는다(D3).
          if (action === "stop") { interpreter.endFastForward(); cameraRestorePending = false; }
          else { result = interpreter.jumpToLabel(CUTSCENE_END_LABEL); scene.refreshRuntimeSurfaces(); continue; }
          scene.refreshRuntimeSurfaces();
        } else if (action === "place") {
          result = placeDuringFastForward(scene, interpreter, step, currentEventId)
            ?? await consumeBlockingStep(scene, interpreter, withoutWait(step), currentEventId, skipController, current, () => { handledFailure = true; });
          continue;
        } else if (action === "skip") {
          result = interpreter.resume(undefined);
          if (!interpreter.isFastForwarding()) scene.refreshRuntimeSurfaces();
          continue;
        } else {
          result = await consumeBlockingStep(scene, interpreter, withoutWait(step), currentEventId, skipController, current, () => { handledFailure = true; });
          continue;
        }
      }
      result = await consumeBlockingStep(scene, interpreter, step, currentEventId, skipController, current, () => { handledFailure = true; });
      if (step.kind === "gameOver" || step.kind === "returnToTitle") normalCompletion = false;
      if (step.kind === "battleProcessing" && !battleStepCanLose(store.getCurrent(), step, activeSession) && activeSession.battleResult === "defeat") normalCompletion = false;
      // 진 전투는 시야선 트레이너(발견 이벤트)의 「끝낸 만남」 영수증으로 세지 않는다 — 센터에서 돌아와 다시 시야에 들면 또 걸어온다.
      if (step.kind === "battleProcessing" && activeSession.battleResult === "defeat") lostBattle = true;
    }
    if (result.kind === "done" && base.isDone() && normalCompletion && current()) {
      observe("completed"); if (!lostBattle) options.onComplete?.();
    } else observe(handledFailure ? "failed" : "cancelled");
    if (handledFailure) options.onHandledFailure?.();
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError"
      && (!current() || scene.sys?.isActive() === false)) { observe("cancelled"); return; }
    observe("failed");
    throw error;
  } finally {
    skipController.dispose(); releaseCutsceneControlForOwner(activeSession, currentEventId);
    // 빨리 감다가 라벨 전에 이벤트가 끝났다(맵 이동으로 끝나는 이벤트 등) — 연출 카메라를 남기지 않는다.
    if (cameraRestorePending && scene.session === activeSession) restoreCameraAfterCutsceneSkip(scene);
    // 컷신 이벤트가 정상 종료·취소·맵 이동 중 어느 경로로 끝나든 잠금이 풀렸으면 레터박스와 Esc 힌트를 확실히 걷는다(jrpg4-03).
    const orphanScreen = activeSession.m2Runtime?.screen;
    if (orphanScreen?.letterbox && !isCutsceneInputLocked(activeSession)) {
      delete orphanScreen.letterbox;
      orphanScreen.letterboxDurationMs = 0;
    }
    const owns = scene.session === activeSession && foregroundOwner(scene) === owner && !owner?.signal.aborted
      && !scene.battleAbortController && scene.sys?.isActive() !== false;
    if (owns) {
      scene.clearRuntimeOverlay("cutscene-skip-hint"); scene.lastActionTargetKey = "";
      if (changedTerrainMaps.has(scene.session.currentMapId) && scene.playerRoute?.through !== true) {
        const landing = recoverPlayerFromTerrain(project, scene.session, scene.eventPositions);
        if (landing) placePlayerOnCurrentMap(scene, landing.x, landing.y);
      }
      if (lease) { lease.release(); releaseOrphanedFadeOut(scene); }
      else { scene.running = previousRunning; scene.setInputEnabled(previousInputEnabled); }
      dialogue.close(); scene.refreshRuntimeSurfaces();
    } else {
      // 맵 이동·전투 진입·중단으로 소유권이 끝날 때도 컷신 건너뛰기 힌트가 다음 맵으로 새지 않게 내린다(jrpg1-02·03 · jrpg4-03).
      if (!isCutsceneSkippable(activeSession) || !isCutsceneInputLocked(activeSession) || scene.battleAbortController || scene.sys?.isActive() === false) {
        scene.clearRuntimeOverlay("cutscene-skip-hint");
      }
      lease?.release(false);
    }
  }
}

/** 한 번의 건너뛰기가 빨리 감을 걸음 상한. 넘으면 라벨로 뛴다. */
const FAST_FORWARD_STEP_LIMIT = 2000;

type CutsceneSkipController = {
  dispose(): void;
  takeResult(): StepResult | null;
  waitForSkip(): Promise<void>;
  /** 지금 걸음이 플레이어가 고르는 창(선택지·입력·전투·메뉴)이면 Esc 두 번을 건너뛰기로 읽지 않는다. */
  setChoosing(choosing: boolean): void;
};

function createCutsceneSkipController(scene: PlaySceneContext, interpreter: Interpreter, onFastForwardBegin: () => void): CutsceneSkipController {
  let lastEscapeAt = -Infinity;
  let choosing = false;
  let result: StepResult | null = null;
  let waiters: Array<() => void> = [];
  const notify = (): void => {
    const pending = waiters;
    waiters = [];
    for (const resolve of pending) resolve();
  };
  const triggerSkip = (): void => {
    if (!isCutsceneSkippable(scene.session) || result || choosing) return;
    // 라벨(또는 cutsceneControl end)까지 빨리 감는다(cutsceneFastForward.ts) — 라벨이 없는 장면만 예전처럼 끝낸다.
    if (interpreter.beginFastForward(CUTSCENE_END_LABEL)) {
      onFastForwardBegin();
      interruptCameraForCutsceneSkip(scene);
      settleInFlightCutsceneRoutes(scene);
    } else {
      settleInFlightCutsceneRoutes(scene);
      result = interpreter.jumpToLabel(CUTSCENE_END_LABEL);
      restoreCameraAfterCutsceneSkip(scene);
    }
    scene.refreshRuntimeSurfaces();
    notify();
  };
  const requestSkip = (event: KeyboardEvent): void => {
    if (event.key !== "Escape" || !isCutsceneSkippable(scene.session) || result) return;
    if (choosing) { lastEscapeAt = -Infinity; return; }
    const now = performance.now();
    const secondEscape = now - lastEscapeAt <= 900;
    lastEscapeAt = now;
    if (!secondEscape) return;
    // 한 번 건너뛴 뒤 연타의 셋째 Esc 가 다음 건너뛰기의 「첫 번」이 되지 않게 새로 시작한다.
    lastEscapeAt = -Infinity;
    event.preventDefault();
    event.stopImmediatePropagation();
    triggerSkip();
  };
  const onHintPointer = (event: Event): void => {
    const target = event.target;
    if (!(target instanceof Element) || !target.closest('[data-testid="cutscene-skip-hint"]')) return;
    if (!isCutsceneSkippable(scene.session) || result || choosing) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    triggerSkip();
  };
  document.addEventListener("keydown", requestSkip, true);
  document.addEventListener("pointerup", onHintPointer, true);
  return {
    dispose(): void {
      document.removeEventListener("keydown", requestSkip, true);
      document.removeEventListener("pointerup", onHintPointer, true);
      waiters = [];
    },
    takeResult(): StepResult | null {
      const next = result;
      result = null;
      return next;
    },
    setChoosing(next: boolean): void {
      choosing = next;
    },
    waitForSkip(): Promise<void> {
      if (result || interpreter.isFastForwarding()) return Promise.resolve();
      return new Promise((resolve) => waiters.push(resolve));
    },
  };
}

function waitWithCutsceneSkip(ms: number, skipController: CutsceneSkipController, signal?: AbortSignal): Promise<void> {
  const duration = Number.isFinite(ms) ? Math.min(2 ** 31 - 1, Math.max(0, Math.round(ms))) : 0;
  if (duration === 0 || signal?.aborted) return Promise.resolve();
  return new Promise<void>((resolve) => {
    let settled = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const finish = (): void => {
      if (settled) return;
      settled = true;
      if (timer !== undefined) {
        clearTimeout(timer);
        timer = undefined;
      }
      signal?.removeEventListener("abort", finish);
      resolve();
    };
    const setTimer = typeof window !== "undefined" && typeof window.setTimeout === "function" ? window.setTimeout : setTimeout;
    timer = setTimer(finish, duration);
    signal?.addEventListener("abort", finish, { once: true });
    void skipController.waitForSkip().then(finish);
  });
}

/**
 * 컷신 건너뛰기 표시를 내려야 하는 걸음 — 자기 화면(전투·메뉴·상점·입력 창·영상)을 띄워 그 머리·목록을 차지하는 것들.
 * 대사·선택지·이동·연출 걸음은 표시가 오른쪽 위 구석에 남아도 겹치지 않는다(대사 창은 아래).
 */
const SCREEN_UI_STEPS: ReadonlySet<string> = new Set([
  "battleProcessing", "tacticsBattle", "openSaveMenu", "openLoadMenu", "openMenuScreen", "shop", "inn", "teleportMenu",
  "enterHeroName", "inputNumber", "inputText", "readDocument", "actionGauge", "presentItem", "craftShop", "planSchedule", "playMovie", "quickTimeEvent", "gameOver", "returnToTitle",
]);

async function consumeBlockingStep(
  scene: PlaySceneContext,
  interpreter: Interpreter,
  step: Exclude<StepResult, { kind: "done" }>,
  currentEventId: string | undefined,
  skipController: CutsceneSkipController,
  isCurrent: () => boolean,
  onHandledFailure: () => void
): Promise<StepResult> {
  const dialogue = dialogueUi(scene);
  if (!dialogue) return { kind: "done" };
  // 오토·스킵은 사람이 직접 고르거나 장면이 바뀌는 단계(선택지·이동·전투·상점·엔딩…)에서 반드시 멈춘다(project/dialogueSystem.ts stopsReading).
  if (stopsReading(step.kind)) dialogue.stopReading?.(stepStopReason(step.kind));
  switch (step.kind) {
    case "text": {
      scene.syncRuntimeState();
      const project = store.getCurrent();
      const textContext = { session: scene.session, project };
      const event = step.speaker === undefined && currentEventId
        ? runtimeEventViewsForMap(project, scene.map, scene.session, scene.eventPositions).find((view) => view.event.id === currentEventId)?.event
        : undefined;
      const authoredSpeaker = step.speaker ?? getCharacterProfile(project, event?.characterId)?.displayName;
      const speaker = resolveDialogueSpeakerName(authoredSpeaker, textContext) ?? authoredSpeaker;
      markCompanionSpeaking(project, scene, speaker);
      // 말하는 인물이 듣는 인물 쪽으로 돈다(둘 다 맵에 있고 가까울 때, text.autoFace=false 면 안 돈다).
      applyDialogueFacing(scene, step, currentEventId);
      // 흉상 좌우·듣는 흉상을 맵 위 자리로(text.bustSide = "stage").
      // 단, 전체화면 이벤트 CG(showPicture at 0,0, opacity≥200, scale≥95)가 깔려 있을 때는 CG 위 흉상 이중 겹침을 자동 숨긴다.
      const hasFullscreenCg = Object.values(scene.session.pictures ?? {}).some(
        (pic) =>
          (pic.x ?? 0) === 0 &&
          (pic.y ?? 0) === 0 &&
          (pic.opacity ?? 255) >= 200 &&
          (pic.scale ?? 100) >= 95 &&
          !actorPictureActorId(pic.resourceId),
      );
      const staged = hasFullscreenCg ? null : stageBusts(scene, step);
      const baseLook = resolveDialogueLook(
        !project.system.dialogueStyle && project.maps && project.tilesets
          ? { ...project, system: { ...project.system, dialogueStyle: effectiveDialogueStyleId(project) } }
          : project,
        {
          speaker,
          characterId: event?.characterId,
          style: step.style,
          context: step.context,
          container: step.container,
          emotion: step.emotion,
        },
      );
      const shown = dialogue.showText({
        speaker,
        look: hasFullscreenCg ? { ...baseLook, hideFace: true } : baseLook,
        ...dialogueSceneHooks(scene, { speaker, speakerActor: step.speakerActor, currentEventId }),
        body: step.body,
        face: hasFullscreenCg ? undefined : (staged ? staged.face : step.face),
        ...(hasFullscreenCg ? {} : staged ? { stageListener: true, ...(staged.listenerFace ? { listenerFace: staged.listenerFace } : {}) } : step.listenerFace ? { listenerFace: step.listenerFace } : {}),
        settings: textWindowSettings(scene.session.messageWindowSettings ?? DEFAULT_MESSAGE_WINDOW_SETTINGS, step.position),
        textContext,
        playerTileY: scene.tileY,
        mapHeight: scene.map.height,
        ...playerScreenYOf(scene),
        autoAdvance: step.autoAdvance === true,
        emotion: step.emotion,
        ...(step.voiceResourceId ? { voiceResourceId: step.voiceResourceId } : {}),
        ...(step.endingEpilogue ? { endingEpilogue: true } : {}),
        ...(step.beforeChoices ? { beforeChoices: true } : {}),
      });
      // 「Esc 두 번: 컷신 건너뛰기」는 대사가 떠 있을 때도 바로 끝나야 한다 — 대사 창이 닫히기를 기다리면
      // 두 번 눌러도 창이 그대로라 안내가 거짓말이 됐다(2026-10-29 마법학교 오프닝 실측: Esc 12번에도 첫 줄 그대로).
      const outcome = await Promise.race([
        shown.then(() => "shown" as const),
        skipController.waitForSkip().then(() => "skip" as const),
      ]);
      if (outcome === "skip") {
        shown.catch(() => undefined);
        dialogue.close();
      }
      {
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "choices":
      {
        const choice = await dialogue.showChoices({
          prompt: step.prompt,
          options: step.options,
          settings: step.settings,
          cancelBehavior: step.cancelBehavior,
          textContext: { session: scene.session, project: store.getCurrent() },
          playerTileY: scene.tileY,
          mapHeight: scene.map.height,
          // 대사와 같은 화면 속 높이로 가림을 판정한다(타일 높이만 보면 카메라가 맵 끝에 걸릴 때 대사와 다른 쪽을 고른다).
          ...playerScreenYOf(scene),
        });
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
        return resumeWithChoice(scene, interpreter, choice);
      }
    case "presentItem": {
      const itemId = await playPresentItem(scene, step);
      const skipped = skipController.takeResult();
      if (skipped) return skipped;
      return itemId === undefined ? resumeAfterSurface(scene, interpreter) : resumeWithValue(scene, interpreter, itemId);
    }
    case "craftShop": {
      const recipeId = await playCraftShop(scene, step);
      const skipped = skipController.takeResult();
      if (skipped) return skipped;
      return recipeId === undefined ? resumeAfterSurface(scene, interpreter) : resumeWithValue(scene, interpreter, recipeId);
    }
    case "planSchedule": {
      const picks = await playPlanSchedule(scene, step);
      const skipped = skipController.takeResult();
      if (skipped) return skipped;
      return resumeWithValue(scene, interpreter, picks);
    }
    case "wait":
      // 앞선 비대기 Move Picture 등의 세션 상태를 wait 시작 전에 DOM 으로 반영해 트윈이 즉시 돌게 한다.
      scene.syncRuntimeState();
      if (step.allowParallelEvents) conditionWaitScenes.add(scene);
      try { await waitWithCutsceneSkip(step.ms, skipController, foregroundOwner(scene)?.signal); }
      finally { if (step.allowParallelEvents) conditionWaitScenes.delete(scene); }
      {
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    case "inputWait": {
      const session = scene.session;
      const abort = new AbortController();
      const cancel = (): void => abort.abort();
      scene.events?.once("shutdown", cancel);
      scene.events?.once("destroy", cancel);
      try {
        const keyCode = await waitForEventKey(abort.signal);
        if (scene.session !== session || scene.sys?.isActive() === false) return { kind: "done" };
        return step.variableId ? resumeWithValue(scene, interpreter, keyCode) : resumeAfterSurface(scene, interpreter);
      } finally {
        scene.events?.off("shutdown", cancel);
        scene.events?.off("destroy", cancel);
      }
    }
    case "inputNumber":
      return resumeWithValue(scene, interpreter, await dialogue.showNumberInput({
        digits: step.digits,
        prompt: step.prompt,
        showPad: step.showPad,
        settings: step.settings,
        playerTileY: scene.tileY,
        mapHeight: scene.map.height,
      }));
    case "enterHeroName": {
      const host = dialogueHost(scene);
      if (!host) return resumeInterpreter(interpreter);
      const name = await showNameEntry(host, {
        currentName: step.currentName,
        maxLength: step.maxLength,
        showInitialName: step.showInitialName,
        ...(step.prompt ? { prompt: step.prompt } : {}),
        ...(step.presentation === "showcase" ? { showcase: { hero: nameEntryShowcaseHero(store.getCurrent(), scene.session, step.actorId) } } : {}),
      });
      const result = interpreter.resume(name);
      // 액터 이름 변경을 메뉴/전투 표시에 즉시 반영.
      scene.refreshRuntimeSurfaces();
      scene.syncRuntimeState();
      return result;
    }
    case "timer":
      applyTimerStep(scene, step);
      return resumeAfterSurface(scene, interpreter);
    case "advanceTime":
      await applyAdvanceTimeStep(scene, step);
      return resumeAfterSurface(scene, interpreter);
    case "setTime":
      applySetTimeStep(scene, step);
      return resumeAfterSurface(scene, interpreter);
    case "sleepUntilMorning":
      if (!await scene.sleepUntilMorning()) return { kind: "done" };
      return resumeAfterSurface(scene, interpreter);
    case "transfer": {
      dialogue.hide();
      const owner = foregroundOwner(scene);
      const finishTransfer = owner?.beginAuthoredTransfer(step.mapId);
      if (owner && !finishTransfer) return { kind: "done" };
      // 몬스터 장르: 다른 맵으로 드나드는 문 소리(체육관 이름이면 무거운 문). 다른 장르는 무음 그대로.
      let genreDoorSound = false;
      if (step.mapId !== scene.map.id) {
        const project = store.getCurrent();
        const destinationName = project.maps[step.mapId]?.name ?? "";
        genreDoorSound = playMonsterSfx(project, /체육관|gym/i.test(destinationName) ? "gym-door" : "door-open") === true;
      }
      // 문 열림 연출: door 생략 = 자동(문 캐릭터 시트이거나 이벤트 칸·바로 윗칸에 여닫는 문 타일일 때만),
      // true = 켜기(주인공 앞 문 타일까지 찾는다), false = 끄기. 성문·통로·맵 가장자리·계단은 자동에서 연출이 없다.
      // 문 앞 칸에서 문으로 들어가는 이동이면 문이 열린 뒤 주인공이 문간으로 한 걸음 들어가는 모습을 보이고 옮긴다(playSceneDoorEntry).
      let walkedIn: { readonly mapId: string; readonly x: number; readonly y: number } | null = null;
      if (step.mapId !== scene.map.id && step.door !== false) {
        try { await playDoorOpenBeforeTransfer(scene, currentEventId, { silent: genreDoorSound, mode: step.door === true ? "on" : "auto" }); } catch (error) { console.warn("[player] door open fx", error); }
        const at = { mapId: scene.map.id, x: scene.player.x, y: scene.player.y };
        try { if (await walkIntoDoorway(scene, currentEventId)) walkedIn = at; } catch (error) { console.warn("[player] door walk-in", error); }
      }
      // 추격자의 접촉 페이지가 주인공을 다른 맵으로 보내면(붙잡혀 끌려감) 그 추격자는 제자리로 — 돌아오자마자 재포획 방지.
      // 같은 맵의 다른 추격자도 같이 — 남은 하나가 길목에 서 있으면 재도전이 곧 재포획이다.
      if (step.mapId !== scene.map.id && currentEventId && sendPursuerHome(scene.session, currentEventId)) sendMapPursuersHome(scene.session, scene.map.id);
      try { await scene.transferTo(step); }
      finally {
        finishTransfer?.();
        // 옮기지 못했으면(여행 제한 등) 문간에 들어간 그림을 제자리로.
        if (walkedIn && scene.map.id === walkedIn.mapId) { scene.player.setPosition(walkedIn.x, walkedIn.y); scene.player.setFrame(scene.playerSprite.idleFrameFor(scene.facing)); }
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "changeTile":
      scene.applyChangeTileStep(step);
      return resumeAfterSurface(scene, interpreter);
    case "openSaveMenu":
    case "openMenuScreen":
    case "openLoadMenu": {
      dialogue.hide();
      const session = scene.session;
      const callback: unknown = scene.game.registry.get(step.kind);
      if (typeof callback === "function") await callback(step.kind === "openMenuScreen" ? step.screen : undefined, step.kind === "openMenuScreen" ? step.actorId : undefined);
      return scene.session === session ? resumeInterpreter(interpreter) : { kind: "done" };
    }
    case "spawnFieldEnemy":
      spawnFieldEnemyForScene(scene, step.spawn);
      return resumeAfterSurface(scene, interpreter);
    case "despawnFieldEnemy":
      despawnFieldEnemyForScene(scene, step.spawnId);
      return resumeAfterSurface(scene, interpreter);
    case "tacticsBattle": {
      dialogue.hide();
      const result = await playTacticsBattle(scene, step);
      // null = 전투 도중 플레이가 끝났다. 이벤트를 더 진행하지 않는다(battleProcessing 의 null 과 같다).
      if (result === null) return { kind: "done" };
      if (result === undefined) return resumeAfterSurface(scene, interpreter);
      // 패배 불허 전투의 패배는 게임 오버다(battleProcessing 과 같은 규칙).
      if (result === "defeat" && !step.canLose) { applyBattleDefeat(scene); return { kind: "done" }; }
      scene.refreshRuntimeSurfaces();
      return resumeWithValue(scene, interpreter, result);
    }
    case "setEventGraphicPattern":
      applyEventGraphicPatternStep(scene, step, currentEventId);
      return resumeInterpreter(interpreter);
    case "pathfindMove": {
      const abort = new AbortController();
      const pending = playPathfindMove(scene, step, currentEventId, abort.signal);
      if (step.wait) {
        // 대기하는 명령은 반드시 끝난다: playPathfindMove 는 막힘·경로 없음·중단을
        // 모두 해결된 결과로 돌려주므로 영원히 기다리는 경로가 없다(OPRN-OUT-013).
        const outcome = await Promise.race([pending, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) { abort.abort(); return skipped; }
        if (interpreter.isFastForwarding()) abort.abort();
        if (step.onFailure === "stop" && outcome !== undefined && outcome !== "arrived") {
          scene.refreshRuntimeSurfaces();
          return { kind: "done" };
        }
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "moveEvent": {
      const target = resolveMoveEventTarget(step.eventId, currentEventId);
      const moves = bindStageTargets(step.moves, currentEventId);
      const waitAbort = new AbortController();
      const onSkip = (): void => waitAbort.abort();
      if (target === PLAYER_MOVE_TARGET) {
        // 주인공 강제 이동: 이벤트 무버가 아니라 플레이어를 한 칸씩 걷게 한다.
        startPlayerRoute(scene, moves, step.repeat);
        if (step.skippable === false && scene.playerRoute) scene.playerRoute.preserveBlockedSteps = true;
        if (step.wait) {
          void skipController.waitForSkip().then(onSkip);
          await waitForPlayerRouteComplete(scene, waitAbort.signal);
          waitAbort.abort();
        }
      } else {
        scene.registerAutonomousMover(target, moves, step.repeat);
        scene.commandMoveRouteEventIds.add(target);
        if (step.skippable === false) holdBlockedCommandRoute(scene.autonomousNPCs.get(target));
        if (step.wait) {
          void skipController.waitForSkip().then(onSkip);
          await waitForMoverComplete(scene, target, waitAbort.signal);
          waitAbort.abort();
        }
      }
      {
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "eraseEvent":
      eraseRuntimeEvent(scene, step.eventId ?? currentEventId);
      return resumeAfterSurface(scene, interpreter);
    case "waitForAllMovement": {
      const waitAbort = new AbortController();
      void skipController.waitForSkip().then(() => waitAbort.abort());
      await waitForAllCommandMovement(scene, waitAbort.signal);
      waitAbort.abort();
      const skipped = skipController.takeResult();
      if (skipped) return skipped;
      return resumeAfterSurface(scene, interpreter);
    }
    case "stopAllMovement":
      stopCommandMovement(scene);
      return resumeAfterSurface(scene, interpreter);
    case "battleProcessing": {
      try {
        const result = await playCommandBattle(scene, step, isCurrent, isCurrent, currentEventId);
        if (result === null || (result === "defeat" && !battleStepCanLose(store.getCurrent(), step, scene.session))) return { kind: "done" };
        armDialogueConfirmRelease();
        return resumeWithValue(scene, interpreter, result);
      } catch (error) {
        onHandledFailure();
        console.error("[player] event battle failed", error);
        await showBattleAdmissionError(scene, error);
        return { kind: "done" }; // Do not resume the interpreter or invent a battle result.
      }
    }
    case "showPicture":
      showPictureState(scene.session, step);
      scene.showRuntimeOverlay("picture-overlay", resourceDisplayName(step.resourceId, step.pictureId || step.resourceId));
      scene.syncRuntimeState();
      if (step.waitForPicture === true) {
        await waitWithCutsceneSkip(step.durationMs ?? 0, skipController, foregroundOwner(scene)?.signal);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeInterpreter(interpreter);
    case "erasePicture":
      erasePictureState(scene.session, step.pictureId);
      scene.clearRuntimeOverlay("picture-overlay");
      scene.syncRuntimeState();
      return resumeInterpreter(interpreter);
    case "playAudio":
      setAudioState(scene.session, step);
      playAudioCommand(step, store.getCurrent());
      showAudioIndicator(scene, step);
      scene.syncRuntimeState();
      return resumeInterpreter(interpreter);
    case "stopAudio":
      clearAudioState(scene.session, step.channel);
      if (step.channel === undefined) stopAudioCommand();
      else stopAudioChannel(step.channel);
      if (step.channel === undefined || step.channel === "bgm") scene.clearRuntimeOverlay("audio-indicator");
      scene.syncRuntimeState();
      return resumeInterpreter(interpreter);
    case "flashScreen": {
      scene.syncRuntimeState();
      const done = scene.flashScreen(step);
      if (step.wait !== false) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      } else {
        void done.catch(() => undefined);
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "shakeScreen": {
      scene.syncRuntimeState();
      const done = scene.shakeScreen(step);
      if (step.wait !== false) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      } else {
        void done.catch(() => undefined);
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "particleEffect": {
      const done = playParticleEffect(scene, step, currentEventId);
      if (step.wait) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "spriteLook":
      applySpriteLookStep(scene, step, currentEventId);
      return resumeAfterSurface(scene, interpreter);
    case "liftRide": {
      const done = playLiftRide(scene, step);
      if (step.wait) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "scrollMap": {
      await Promise.race([scene.panScreen(step), skipController.waitForSkip()]);
      const skipped = skipController.takeResult();
      if (skipped) return skipped;
      return resumeAfterSurface(scene, interpreter);
    }
    case "cameraControl": {
      await Promise.race([applyCameraControl(scene, step), skipController.waitForSkip()]);
      const skipped = skipController.takeResult();
      if (skipped) return skipped;
      return resumeAfterSurface(scene, interpreter);
    }
    case "setLighting": {
      await Promise.race([applyLightingStep(scene, step), skipController.waitForSkip()]);
      const skipped = skipController.takeResult();
      if (skipped) return skipped;
      return resumeAfterSurface(scene, interpreter);
    }
    case "setWeather":
      applyWeatherStep(scene, step);
      return resumeAfterSurface(scene, interpreter);
    case "showAnimation": {
      const done = playMapAnimation(scene, step, currentEventId);
      if (step.wait) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "showEmote":
      showSceneEmote(
        scene,
        step.target === "player" ? "player" : step.target.eventId || currentEventId || "",
        step.emote,
        step.durationMs,
      );
      return resumeAfterSurface(scene, interpreter);
    case "floatingText": {
      const done = showSceneFloatingText(scene, step, currentEventId);
      if (step.wait) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "inputText": {
      const ownerSignal = foregroundOwner(scene)?.signal;
      const result = await playInputTextOverlay(scene, step, ownerSignal);
      if (!isCurrent()) return { kind: "done" };
      return interpreter.resume(result.cancelled ? undefined : result.value);
    }
    case "readDocument": {
      const ownerSignal = foregroundOwner(scene)?.signal;
      await playReadDocumentOverlay(scene, step, ownerSignal);
      if (!isCurrent()) return { kind: "done" };
      return resumeAfterSurface(scene, interpreter);
    }
    case "actionGauge": {
      const ownerSignal = foregroundOwner(scene)?.signal;
      const completed = await playActionGaugeOverlay(scene, step, ownerSignal);
      if (!isCurrent()) return { kind: "done" };
      return interpreter.resume(completed);
    }
    case "locationBanner": {
      const done = playLocationBannerOverlay(scene, step);
      if (step.wait) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "speechBubble": {
      const done = playSpeechBubble(scene, step, currentEventId);
      if (step.wait) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "pushPullObject": {
      const done = playPushPullObject(scene, step, currentEventId);
      if (step.wait) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "impactFrame": {
      const done = playImpactFrame(scene, step);
      if (step.wait) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "inspectHotspot": {
      const ownerSignal = foregroundOwner(scene)?.signal;
      const completedAll = await playInspectHotspotOverlay(scene, step, ownerSignal);
      if (!isCurrent()) return { kind: "done" };
      return interpreter.resume(completedAll);
    }
    case "combinationLock": {
      const ownerSignal = foregroundOwner(scene)?.signal;
      const unlocked = await playCombinationLockOverlay(scene, step, ownerSignal);
      if (!isCurrent()) return { kind: "done" };
      return interpreter.resume(unlocked);
    }
    case "characterLeap": {
      const done = playCharacterLeap(scene, step, currentEventId);
      if (step.wait) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "throwProjectile": {
      const done = playThrowProjectile(scene, step, currentEventId);
      if (step.wait) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "toastNotification": {
      const done = playToastNotificationOverlay(scene, step);
      if (step.wait) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "bossIntroCard": {
      const done = playBossIntroOverlay(scene, step);
      if (step.wait) {
        await Promise.race([done, skipController.waitForSkip()]);
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "radialChoiceWheel": {
      const ownerSignal = foregroundOwner(scene)?.signal;
      const picked = await playRadialChoiceWheelOverlay(scene, step, ownerSignal);
      if (!isCurrent()) return { kind: "done" };
      return interpreter.resume(picked);
    }
    case "scrollingText": {
      const ownerSignal = foregroundOwner(scene)?.signal;
      await playScrollingTextOverlay(scene, step, ownerSignal);
      if (!isCurrent()) return { kind: "done" };
      return resumeAfterSurface(scene, interpreter);
    }
    case "visionCone":
      applyVisionConeStep(scene, step, currentEventId);
      return resumeAfterSurface(scene, interpreter);
    case "crisisCountdown":
      applyCrisisCountdownStep(scene, step);
      return resumeAfterSurface(scene, interpreter);
    case "playMovie": {
      if (!step.wait) {
        // wait:false 는 이벤트가 끝난 뒤에도 계속 재생되어야 하므로 ownerSignal(이벤트 종료)에 묶지 않는다.
        // 씬 종료(shutdown/destroy)와 세션 교체(applySession → cancelSceneMovieOverlays)가 정리를 맡는다.
        void playMovieOverlay(scene, step);
        return resumeAfterSurface(scene, interpreter);
      }
      const movieAbort = new AbortController();
      const ownerSignal = foregroundOwner(scene)?.signal;
      const forwardOwnerAbort = (): void => movieAbort.abort();
      ownerSignal?.addEventListener("abort", forwardOwnerAbort, { once: true });
      const played = playMovieOverlay(scene, step, { signal: movieAbort.signal });
      try {
        void skipController.waitForSkip().then(() => movieAbort.abort());
        await played;
        const skipped = skipController.takeResult();
        if (skipped) return skipped;
      } finally {
        ownerSignal?.removeEventListener("abort", forwardOwnerAbort);
        movieAbort.abort();
      }
      return resumeAfterSurface(scene, interpreter);
    }
    case "relocateEvents":
      applyEventRelocationStep(scene, step);
      return resumeAfterSurface(scene, interpreter);
    case "vehicle":
      if (step.boarded) tryBoardVehicle(scene);
      else tryGetOffVehicle(scene);
      return resumeAfterSurface(scene, interpreter);
    case "spawnEvent":
      refreshSpawnedEvent(scene, step.eventId);
      return resumeAfterSurface(scene, interpreter);
    case "removeEvent":
      removeRuntimeEvent(scene, step.eventId);
      return resumeAfterSurface(scene, interpreter);
    case "openChest":
      await playOpenChest(scene, {
        ...step,
        mapId: scene.map.id,
        x: scene.tileX,
        y: scene.tileY,
      });
      return resumeAfterSurface(scene, interpreter);
    case "shop":
      // 상점 원장은 맵+이벤트로 가른다 — 예전에는 전부 "global" 하나를 공유해서 대장간에서
      // 흥정하다 상인을 화나게 하면 잡화점 주인도 같이 화나 있었다.
      return resumeWithValue(
        scene,
        interpreter,
        await playShop(scene, step, { mapId: scene.map?.id, eventId: currentEventId }),
      );
    case "inn":
      return resumeWithValue(scene, interpreter, await playInn(scene, step));
    case "gameOver":
      scene.showGameOverScreen(step.message, step.gameOverId);
      return resumeInterpreter(interpreter);
    case "returnToTitle":
      reportEndingClear(scene, step.clear);
      if (step.title !== undefined || step.message !== undefined || step.presentation) {
        scene.showEndingScreen(step.title ?? "", step.message ?? "", step.presentation, step.clear?.endingId, step.continueTo, step.epiloguePlayed);
      } else {
        scene.returnToTitle();
      }
      return resumeInterpreter(interpreter);
    case "timedChoice":
      return resumeWithValue(scene, interpreter, await playTimedChoice(scene, step));
    case "quickTimeEvent":
      return resumeWithValue(scene, interpreter, await playQuickTimeEvent(scene, step));
    case "teleportMenu":
      return resumeWithValue(scene, interpreter, await playTeleportMenu(scene, step));
    case "debugStep": {
      // 테스트 플레이 「한 단계」: 🛠 패널의 「다음」·끄기·컷신 건너뛰기 중 먼저 오는 것까지 멈춘다.
      await Promise.race([activeEventRunLog()?.waitForNext() ?? Promise.resolve(), skipController.waitForSkip()]);
      const skipped = skipController.takeResult();
      if (skipped) return skipped;
      return resumeInterpreter(interpreter);
    }
    default:
      return assertNever(step);
  }
}

/**
 * 빨리 감기의 이동 걸음(D2): 걷지 않고 끝 칸에 세운다. 걸음 말고 다른 일이 섞인 경로는 null — 호출부가 기다림 없이 그대로 건다.
 * 길 찾기의 「실패하면 중단」은 실제로 걸었을 때와 같이 이벤트를 끝낸다.
 */
function placeDuringFastForward(
  scene: PlaySceneContext,
  interpreter: Interpreter,
  step: Exclude<StepResult, { kind: "done" }>,
  currentEventId: string | undefined,
): StepResult | null {
  if (step.kind === "pathfindMove") {
    const outcome = settlePathfindInstantly(scene, step, currentEventId);
    if (step.wait && step.onFailure === "stop" && outcome !== "arrived") {
      scene.refreshRuntimeSurfaces();
      return { kind: "done" };
    }
    return resumeAfterSurface(scene, interpreter);
  }
  if (step.kind !== "moveEvent") return null;
  const target = resolveMoveEventTarget(step.eventId, currentEventId);
  const end = cutsceneRouteEnd(scene, target, bindStageTargets(step.moves, currentEventId));
  if (!end) return null;
  placeAtRouteEnd(scene, target, end);
  return resumeAfterSurface(scene, interpreter);
}

function resolveMoveEventTarget(eventId: string, currentEventId: string | undefined): string {
  return eventId || currentEventId || "";
}

function applyEventGraphicPatternStep(
  scene: PlaySceneContext,
  step: Extract<StepResult, { kind: "setEventGraphicPattern" }>,
  currentEventId: string | undefined
): void {
  const eventId = step.eventId || currentEventId;
  if (!eventId) return;
  // Persist across refreshRuntimeSurfaces so door open frames survive wait/transfer mid-sequence.
  scene.eventGraphicPatternOverrides.set(eventId, step.pattern);
  setEventSpritePattern(store.getCurrent(), scene.eventSprites.get(eventId), step.pattern);
  scene.syncRuntimeState();
}

function pollUntilOrAbort(scene: PlaySceneContext, isDone: () => boolean, signal?: AbortSignal, timeoutMs = 30000): Promise<void> {
  if (signal?.aborted || isDone()) return Promise.resolve();
  return new Promise((resolve) => {
    let settled = false;
    let rafId: number | undefined;
    const ownerSignal = foregroundOwner(scene)?.signal;
    const startedAt = performance.now();
    const finish = (): void => {
      if (settled) return;
      settled = true;
      if (rafId !== undefined) {
        cancelAnimationFrame(rafId);
        rafId = undefined;
      }
      signal?.removeEventListener("abort", finish);
      ownerSignal?.removeEventListener("abort", finish);
      scene.events?.off("shutdown", finish);
      scene.events?.off("destroy", finish);
      resolve();
    };
    signal?.addEventListener("abort", finish, { once: true });
    ownerSignal?.addEventListener("abort", finish, { once: true });
    scene.events?.once("shutdown", finish);
    scene.events?.once("destroy", finish);
    const check = (): void => {
      if (settled) return;
      if (signal?.aborted || ownerSignal?.aborted || scene.sys?.isActive() === false || isDone() || performance.now() - startedAt >= timeoutMs) {
        finish();
        return;
      }
      rafId = requestAnimationFrame(check);
    };
    rafId = requestAnimationFrame(check);
  });
}

// moveEvent 의 wait 옵션: mover 가 활동을 마칠 때(autonomousNPCs 에서 제거될 때)까지 대기.
// 반복(repeat) mover는 완료되지 않으므로 wait 와 함께 쓰면 무한 대기가 되나,
// RM2K3 동작과 일관되게 비반복 경로에만 의미를 둔다. 안전 가드로 최대 30초 후 타임아웃.
function waitForMoverComplete(scene: PlaySceneContext, eventId: string, signal?: AbortSignal): Promise<void> {
  return pollUntilOrAbort(scene, () => !scene.autonomousNPCs.has(eventId), signal);
}

function waitForAllCommandMovement(scene: PlaySceneContext, signal?: AbortSignal): Promise<void> {
  return pollUntilOrAbort(scene, () => {
    const hasCommandMover = [...scene.commandMoveRouteEventIds].some((eventId) => scene.autonomousNPCs.has(eventId));
    return !hasCommandMover && !scene.playerRoute && !scene.moving;
  }, signal);
}

// 주인공 강제 이동 루트가 끝날 때(scene.playerRoute 가 비워질 때)까지 대기. 안전 타임아웃 30초.
function waitForPlayerRouteComplete(scene: PlaySceneContext, signal?: AbortSignal): Promise<void> {
  return pollUntilOrAbort(scene, () => !scene.playerRoute, signal);
}

function eraseRuntimeEvent(scene: PlaySceneContext, eventId: string | undefined): void {
  if (!eventId) return;
  scene.session.erasedEventIds = [...new Set([...(scene.session.erasedEventIds ?? []), eventId])];
  removeRuntimeEvent(scene, eventId);
}

function refreshSpawnedEvent(scene: PlaySceneContext, eventId: string): void {
  if (!eventId) return;
  scene.autonomousNPCs.delete(eventId);
  scene.commandMoveRouteEventIds.delete(eventId);
  scene.pageMoveRouteEventIds.delete(eventId);
}

function removeRuntimeEvent(scene: PlaySceneContext, eventId: string | undefined): void {
  if (!eventId) return;
  scene.autonomousNPCs.delete(eventId);
  scene.commandMoveRouteEventIds.delete(eventId);
  scene.pageMoveRouteEventIds.delete(eventId);
  scene.eventSprites.get(eventId)?.destroy();
  scene.eventSprites.delete(eventId);
}

function stopCommandMovement(scene: PlaySceneContext): void {
  cancelFurniturePush(scene);
  for (const eventId of scene.commandMoveRouteEventIds) scene.autonomousNPCs.delete(eventId);
  scene.commandMoveRouteEventIds.clear();
  scene.playerRoute = null;
  scene.playerSlide = null;
  scene.playerSlideKind = null;
  // 체공 중에 이동이 취소되면 원점 리프트가 남아 주인공이 공중에 붙는다.
  if (scene.playerHop) {
    scene.playerHop = null;
    abortHop(scene, PLAYER_SHADOW_KEY, scene.player);
  }
  if (scene.moving) {
    scene.moving = false;
    scene.moveProgress = 0;
    scene.movingTo = { ...scene.movingFrom };
    // 이동을 끊고 스프라이트를 되돌릴 때도 **몸 중앙**이다. 1x1 이면 타일 중앙과 같다.
    const footprint = resolvePlayerBody(store.getCurrent(), scene.session).footprint;
    scene.player.setPosition(footprintSpriteX(scene.tileX, footprint, mapTileSize(scene.map)), characterSpriteY(scene.tileY, mapTileSize(scene.map)));
  }
}

function invalidateFactionRetargetCache(scene: PlaySceneContext): void {
  for (const combatant of scene.actionCombatState?.enemies.values() ?? []) combatant.retargetMs = 0;
}

function resumeAfterSurface(scene: PlaySceneContext, interpreter: Interpreter): StepResult {
  const result = resumeInterpreter(interpreter);
  scene.refreshRuntimeSurfaces();
  return result;
}

function resumeWithChoice(
  scene: PlaySceneContext,
  interpreter: Interpreter,
  index: number
): StepResult {
  return resumeWithValue(scene, interpreter, index);
}

function resumeWithValue(
  scene: PlaySceneContext,
  interpreter: Interpreter,
  value: number | boolean | string | readonly string[]
): StepResult {
  const result = interpreter.resume(value);
  scene.refreshRuntimeSurfaces();
  return result;
}

function resumeInterpreter(interpreter: Interpreter): StepResult {
  return interpreter.resume(undefined);
}



/** 이 한 줄의 대화창 위치 지정(position)을 문장 표시 설정에 덮는다 — auto 는 주인공 가림 회피를 켜고, top·center·bottom 은 고정한다. */
function textWindowSettings(base: MessageWindowSettings, position: "auto" | "top" | "center" | "bottom" | undefined): MessageWindowSettings {
  if (!position) return base;
  if (position === "auto") return { ...base, preventObscuringPlayer: true };
  return { ...base, position, preventObscuringPlayer: false };
}

/** 카메라를 거친 화면 속 주인공 높이(0~1). 스프라이트·카메라가 없으면 비워 타일 위치로 판정하게 둔다. */
function playerScreenYOf(scene: PlaySceneContext): { playerScreenY?: number } {
  const camera = scene.cameras?.main;
  const sprite = scene.player;
  if (!camera || !sprite || !(camera.height > 0)) return {};
  const centerY = sprite.y - (sprite.displayHeight > 0 ? sprite.displayHeight : 0) * (sprite.originY ?? 1) + (sprite.displayHeight > 0 ? sprite.displayHeight : 0) / 2;
  // 카메라 origin 기준 확대를 반영한다(cameraScreen.ts). 예전 (y - scrollY) * zoom 은 배율 2(아스트라 호라이즌)에서
  // 화면 가운데 주인공을 1.00(맨 아래)으로 읽어 창을 위로 보냈다.
  const ratio = ((centerY - cameraViewOrigin(camera).top) * camera.zoom) / camera.height;
  return Number.isFinite(ratio) ? { playerScreenY: Math.max(0, Math.min(1, ratio)) } : {};
}

/** 다가가기·쪽으로 돌기의 대상 "@this"(이 이벤트)를 실제 id 로 묶는다 — 경로를 받는 인물은 명령을 실행한 이벤트를 모른다. */
function bindStageTargets(moves: MoveCommand[], currentEventId: string | undefined): MoveCommand[] {
  if (!moves.some((m) => (m.kind === "approach" || m.kind === "turnToward") && (m.target === "@this" || m.target === "this-event"))) return moves;
  return moves.map((m) => (m.kind === "approach" || m.kind === "turnToward") && (m.target === "@this" || m.target === "this-event")
    ? { ...m, target: currentEventId ?? "" } : m);
}

/**
 * companions.display "scenesOnly"(FF6 식): 도는 이벤트에서 선두가 아닌 파티원이 말하면 그 이벤트가 끝날 때까지
 * 동료를 주인공 옆에 세운다. 평범한 NPC 대화에서는 동료가 튀어나오지 않는다.
 */
function markCompanionSpeaking(project: ReturnType<typeof store.getCurrent>, scene: PlaySceneContext, speaker: string | undefined): void {
  if (project.system.companions?.display !== "scenesOnly" || !speaker?.trim()) return;
  if (scene.session.flags[COMPANION_SCENE_FLAG] === true) return;
  const name = speaker.trim();
  const companions = scene.session.partyActorIds.slice(1);
  const speaks = companions.some((actorId) => {
    const own = scene.session.actorNames?.[actorId]?.trim();
    const record = project.database.actors.find((actor) => actor.id === actorId);
    return name === own || name === record?.name?.trim() || name === record?.nickname?.trim();
  });
  if (!speaks) return;
  scene.session.flags[COMPANION_SCENE_FLAG] = true;
  syncFollowerSceneVisibility(scene);
}
