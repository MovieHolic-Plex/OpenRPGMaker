import { applyJournalLine } from "./journalCommands";
import { executePluginCommand } from "./pluginCommand";
import { getSessionPluginHost } from "@/player/plugins/pluginHost";
import { normalizeLiftRide } from "@/project/eventCommands/liftRide";
import { isParticlePreset, normalizeParticleDurationMs, normalizeParticleSizePercent, normalizeShakeDirection } from "@/project/eventCommands/cinematicStaging";
import { playerChoiceText } from "@/project/choiceText";
import { playMonsterSfx } from "@/player/monsterSfx";
import { playProjectSeCue } from "@/player/seCuePlayback";
import { monsterCampaign } from "@/project/monsterJournal";
import { normalizeBlendMode } from "@/project/blendMode";
import { normalizeEasing } from "@/project/easing";
import { applyHighScore, applyKeyPoll, quickTimeStep, teleportMenuStep, timedChoiceStep } from "./minigameCommands";
import { recordGalleryUnlock } from "@/project/gallery";
import { galleryActive, listGallerySlots } from "@/project/vnExtras";
import { recordGalleryUnlockOnDevice } from "@/player/deviceRecords";
import { NEW_GAME_PLUS_FLAG } from "@/project/newGamePlus";
import { textBodyOf } from "@/project/io/rewriteLegacyDialogue";
import { isAppearanceExpressionResource, resolveAppearancePortrait } from "@/project/characterAppearances";
import {
  adjustEffectiveFactionStance,
  setEffectiveFactionStance,
} from "@/project/factionRuntime";
import { resolveFactionTable } from "@/project/factions";
import type { Command, Condition, EndingDef, FaceGraphic, GameEvent, M2CommandFields, SwitchValue } from "@/project/types";

import { clampEmoteDurationMs } from "@/project/emotes";
import {
  clampActionGaugeDurationMs,
  clampImpactDurationMs,
  clampImpactHitstopMs,
  clampImpactShakeIntensity,
  clampInputTextMaxLength,
  clampLocationBannerDurationMs,
  clampPushPullSpeed,
  clampPushPullSteps,
  clampSpeechBubbleDurationMs,
  IMPACT_PRESET_DEFAULTS,
} from "@/project/expansionCommands";
import {
  clampBossIntroDurationMs,
  clampCrisisDurationSec,
  clampLeapDurationMs,
  clampLeapHeightPx,
  clampLeapOffset,
  clampProjectileArcPx,
  clampProjectileDurationMs,
  clampScrollSpeed,
  clampToastDurationMs,
  clampVisionAngle,
  clampVisionRange,
  normalizeLockAnswer,
} from "@/project/expansionCommandsV3";
import { clampFloatingTextDurationMs } from "@/project/floatingText";
import { craftRecipe } from "@/project/craftRecipes";
import { craftShopRows } from "@/project/craftShop";
import { applyItemUpgrade } from "@/project/upgrades";
import { setEquippedTool } from "@/project/toolActions";
import { changeLifeSkillXp } from "@/project/lifeSkillProgress";
import { partySkillContext } from "@/project/partySkills";
import { affectionVariableOwner } from "@/project/affectionVariables";
import { friendshipKey, changeFriendship, changeGold, changeItem, changeParty, DEFAULT_MESSAGE_WINDOW_SETTINGS, evalCondition, getFriendship, getSwitch, changeActorSkill, nextSessionRandom, setSwitch, setTimer, setVariable, type ConditionEvalContext, type PlaySession } from "@/project/session";
import { chanceResultValue, pickChanceIndex } from "@/project/eventCommands/chanceCommand";
import type { SocialHost } from "@/project/socialKey";
import { promoteActor } from "@/project/sessionClass";
import { changeActorEquipment, changeActorExperience, changeActorLevel, changeActorVital, recoverAll } from "@/project/sessionActorCommands";
import { syncActorVitals } from "@/project/sessionVitals";
import { m2CommandById } from "@/project/eventCommands/m2Catalog";
import {
  coordinateFailurePolicy,
  coordinateFallbackPolicy,
  describeDestinationFailure,
  movementResultSwitchId,
  movementResultVariableId,
  resolveDestination,
} from "@/project/eventCommands/coordinateDestination";
import { movementResultLogText, recordMovementResult } from "@/player/movementResult";
import { resolveEventPage } from "@/project/io";
import { runtimePageContext } from "@/project/runtimeEventState";
import { runtimeMap } from "@/project/runtimeMap";
import { collectResourceIds } from "@/project/io/resourceReferenceValidation";
import type { CommandExecution, Frame, InterpreterState, PendingStep, StagingTarget, StepResult } from "@/player/interpreter/types";
import { breakLoop, gotoLabel, hasLabel, pushFrame, pushLoopFrame } from "@/player/interpreter/stack";
import { executeScriptCommand } from "@/player/interpreter/scriptCommand";
import { choiceView, choicesHaveConditions, MAX_SHOWN_CHOICES } from "@/project/choiceView";
import { presentableItems } from "@/player/interpreter/presentItem";
import { advanceScheduleRun, buildSchedulePlanView } from "@/player/interpreter/schedule";
import { executeM2RuntimeCommand, memorizedBgmPlayback, relocateM2Events } from "@/player/interpreter/m2Runtime";
import { fieldBoolean, fieldNumber, fieldString } from "@/player/interpreter/m2RuntimeFields";
import { recordSoundLayer, removeEventId, waitConditionMet } from "@/player/interpreter/m2ModernRuntime";
import { ensureM2Runtime } from "@/player/interpreter/m2RuntimeState";
import { HIDE_SHOW_SCREEN_FADE_MS, planScreenEffect } from "@/player/interpreter/screenEffectPlan";
import type { RuntimeCameraTarget } from "@/project/sessionRuntimeTypes"
import { CUTSCENE_END_LABEL, beginCutsceneControl, endCutsceneControl } from "@/player/cutsceneControl";
import { saveSessionCheckpoint } from "@/player/checkpoints";
import { compileCutscene, CutsceneValidationError, withoutEndingBeats, type CutsceneBeat } from "@/editor/cutscene";
import { addFollowerToSession, removeFollowerFromSession, syncPartyFollowers } from "@/project/followers";
import { addSessionLight, removeSessionLight, setSessionLighting } from "@/project/lightingRules";
import { normalizeWeatherParams, parseWeather, weatherToRuntimeString } from "@/player/weather/weatherModel";
import { evolveMonster, giveMonster, moveMonster } from "@/project/monsterCollection";
import { fuseMonsters, removeMonster, tradeMonster } from "@/project/monsterTrade";
import { recallPartySet, storePartySet } from "@/project/partySets";
import { setSessionDifficulty } from "@/project/difficulty";
import { advanceFarmPlotsForDay } from "@/player/farming";
import { resolvePricedShopStock } from "@/project/shopPrice";
import {
  advanceRoguelikeRunFloor,
  endRoguelikeRun,
  resetRoguelikeRunRoom,
  setRoguelikeRunFlag,
  startRoguelikeRun,
} from "@/project/roguelikeRun";
import { cachedSightBlocker } from "@/project/sightBlockers";
import { roguelikeRoomId } from "@/project/roguelikeRooms";

import { setRelationshipState } from "@/project/relationshipState";
/** 「어디에/누구」 필드 → 대상. this-event 는 지금 실행 중인 이벤트, event 는 eventId 칸. */
function stagingTarget(fields: M2CommandFields, currentEventId: string | undefined, allowTile: boolean): StagingTarget {
  const target = fieldString(fields, "target", "this-event");
  if (target === "player") return { kind: "player" };
  if (target === "tile" && allowTile) return { kind: "tile", x: Math.trunc(fieldNumber(fields, "x", 0)), y: Math.trunc(fieldNumber(fields, "y", 0)) };
  const eventId = target === "event" ? fieldString(fields, "eventId", "") : target === "this-event" ? currentEventId ?? "" : target;
  return eventId ? { kind: "event", eventId } : { kind: "player" };
}

function pause(pending: PendingStep, step: Exclude<StepResult, { kind: "done" }>): CommandExecution {
  return { kind: "pause", pending, step };
}

/** 지금 글 바로 다음 명령이 질문(prompt) 없는 선택지인가. 질문이 있으면 선택지 틀에 질문이 서므로 앞 글은 따로 읽힌다. */
function textLeadsIntoChoices(frame: Frame): boolean {
  const next = frame.commands[frame.pc + 1];
  return next?.kind === "choices" && !next.prompt?.trim() && next.options.length > 0;
}

function resumeNext(frame: Frame): CommandExecution {
  frame.pc += 1;
  return { kind: "continue" };
}

function callCommonEvent(state: InterpreterState, frame: Frame, commonEventId: string): CommandExecution {
  // 플레이 씬은 세션에 공용 이벤트를 실어 두지만(playSceneInterpreter), 헤드리스 경로(run_scene_test·qa:game 자동 플레이)는
  // 세션만 만들고 싣지 않아 모든 callCommonEvent 가 「공통 이벤트 없음」으로 조용히 건너뛰어졌다 — 프로젝트 정의로 폴백한다.
  const commonEvent = (state.session.commonEvents ?? state.project?.commonEvents)?.find((entry) => entry.id === commonEventId);
  if (commonEvent?.commands.length) {
    if (pushFrame(state, commonEvent.commands)) return { kind: "continue" };
    console.warn("[interpreter] common event recursion limit");
  } else {
    state.onUnverified?.(`Unsupported missing common event: ${commonEventId}`);
    console.warn(`[interpreter] 공통 이벤트 없음: ${commonEventId}`);
  }
  return resumeNext(frame);
}

// 맵 이벤트 호출: 현재 맵의 eventId 이벤트를 찾아 활성 페이지의 commands 를 실행한다.
// 페이지가 없는 레거시 이벤트는 최상위 commands 로 폴백한다(RM2K3 "Call Event" 동작).
function callMapEvent(state: InterpreterState, frame: Frame, eventId: string): CommandExecution {
  const project = state.project;
  const map = project?.maps[state.session.currentMapId];
  const event = map?.events.find((entry) => entry.id === eventId);
  if (!project || !map || !event) {
    console.warn(`[interpreter] 맵 이벤트 없음: ${eventId}`);
    return resumeNext(frame);
  }
  const page = resolveEventPage(event, state.session, runtimePageContext(project, runtimeMap(map, state.session), state.session, state.eventPositions));
  const commands = page?.commands ?? event.commands;
  if (commands.length) {
    if (pushFrame(state, commands)) return { kind: "continue" };
    console.warn("[interpreter] map event recursion limit");
  }
  return resumeNext(frame);
}

function executeM2Command(
  state: InterpreterState,
  frame: Frame,
  command: Extract<Command, { kind: "m2Command" }>
): CommandExecution {
  const entry = m2CommandById(command.commandId);
  if (!entry) {
    console.warn(`[interpreter] M2 command is unclassified: ${command.commandId}`);
    return resumeNext(frame);
  }
  const m2Context = { currentEventId: state.currentEventId, project: state.project, eventPositions: state.eventPositions };

  if (entry.existingKind === "displayTextSettings") {
    // Legacy commands may omit these optional settings; omission is not a malformed command.
    const fields = { ...DEFAULT_MESSAGE_WINDOW_SETTINGS, ...command.fields };
    const format = fieldString(fields, "format", DEFAULT_MESSAGE_WINDOW_SETTINGS.format);
    const position = fieldString(fields, "position", DEFAULT_MESSAGE_WINDOW_SETTINGS.position);
    state.session.messageWindowSettings = {
      format: format === "transparent" ? format : "normal",
      position: position === "top" || position === "center" ? position : "bottom",
      preventObscuringPlayer: fieldBoolean(fields, "preventObscuringPlayer", DEFAULT_MESSAGE_WINDOW_SETTINGS.preventObscuringPlayer),
      allowEventMovementDuringWait: fieldBoolean(fields, "allowEventMovementDuringWait", DEFAULT_MESSAGE_WINDOW_SETTINGS.allowEventMovementDuringWait),
    };
    return resumeNext(frame);
  }

  // 명작 공백 #1·#24 — 미니게임 키트와 순간이동 메뉴.
  if (entry.title === "Key Poll") {
    applyKeyPoll(state.session, command.fields);
    return resumeNext(frame);
  }
  if (entry.title === "High Score") {
    applyHighScore(state.session, command.fields);
    return resumeNext(frame);
  }
  // 이야기 일지 — 즉시 끝나는 기록 명령(ESC 메뉴 「일지」 가 읽는다).
  if (entry.title === "Journal Line") {
    applyJournalLine(state.session, command.fields);
    return resumeNext(frame);
  }
  if (entry.title === "Timed Choice") return pause("timedChoice", timedChoiceStep(command.fields));
  if (entry.title === "Quick Time Event") return pause("quickTimeEvent", quickTimeStep(command.fields));
  if (entry.title === "Teleport Menu") {
    const step = teleportMenuStep(state.session, command.fields, state.project?.maps ?? {});
    if (step === "forbidden") {
      const resultVariableId = fieldString(command.fields, "resultVariableId", "");
      if (resultVariableId) state.session.variables[resultVariableId] = -1;
      return resumeNext(frame);
    }
    return pause("teleportMenu", step);
  }

  if (entry.title === "Camera Control" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    return pause("cameraControl", cameraControlStep(command.fields, state.currentEventId));
  }

  if (entry.title === "Set Event Location" || entry.title === "Swap Event Location") {
    const eventIds = relocateM2Events(state.session, entry.title, command.fields, m2Context);
    return eventIds.length ? pause("relocateEvents", { kind: "relocateEvents", eventIds }) : resumeNext(frame);
  }

  if (entry.title === "Get On/Off Vehicle" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    return pause("vehicle", { kind: "vehicle", boarded: ensureM2Runtime(state.session).system["vehicle_boarded"] === true });
  }

  if (entry.title === "Spawn Event" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    return pause("spawnEvent", { kind: "spawnEvent", eventId: spawnEventId(command.fields) });
  }

  if (entry.title === "Remove Event" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    return pause("removeEvent", { kind: "removeEvent", eventId: removeEventId(command.fields, state.currentEventId) });
  }

  if (entry.title === "Move Picture" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    const pictureId = fieldString(command.fields, "pictureId", "pic1");
    const picture = state.session.pictures?.[pictureId];
    if (picture && shouldWaitForPicture(command.fields)) {
      return pause("showPicture", { kind: "showPicture", ...picture, waitForPicture: true });
    }
    return resumeNext(frame);
  }

  if (entry.title === "Advanced Dialogue" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    // 레거시 m2-209: 문장 표시(text) 와 동일 경로로 통합. autoAdvance/emotion 전달.
    return pause("text", {
      kind: "text",
      speaker: fieldString(command.fields, "speaker", "") || undefined,
      body: fieldString(command.fields, "body", ""),
      face: state.currentFace,
      settings: state.session.messageWindowSettings,
      autoAdvance: fieldBoolean(command.fields, "autoAdvance", false),
      emotion: fieldString(command.fields, "emotion", "neutral") || undefined,
    });
  }

  if (entry.title === "Sound Layer") {
    const audio = recordSoundLayer(state.session, ensureM2Runtime(state.session), command.fields);
    return pause("playAudio", { kind: "playAudio", ...audio });
  }

  if (entry.title === "Fadeout BGM") return pause("stopAudio", { kind: "stopAudio", channel: "bgm" });

  if (entry.title === "Play Memorized BGM" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    const memorized = memorizedBgmPlayback(state.session.m2Runtime);
    if (memorized) {
      return pause("playAudio", {
        kind: "playAudio",
        resourceId: memorized.resourceId,
        loop: true,
        channel: "bgm",
        ...(memorized.volume === undefined ? {} : { volume: memorized.volume }),
        ...(memorized.fadeInMs === undefined ? {} : { fadeInMs: memorized.fadeInMs }),
      });
    }
    return resumeNext(frame);
  }

  if (entry.title === "Wait Until") {
    // Record once, then re-evaluate after each short wait (including parallel processes).
    if (!state.waitUntil) executeM2RuntimeCommand(state.session, entry, { ...command, fields: { condition: "switchOn", target: "", value: "", timeoutMs: 0, ...command.fields } }, m2Context);
    const condition = fieldString(command.fields, "condition", "switchOn");
    const target = fieldString(command.fields, "target", "");
    const met = waitConditionMet(state.session, { condition, target, value: command.fields.value === undefined ? "" : fieldString(command.fields, "value", "") }, {
      project: state.project,
      isEventIdle: target => state.isEventIdle?.(!target || target === "this-event" ? state.currentEventId ?? "" : target) ?? false,
    });
    state.session.flags[`m2-wait:${condition}:${target}`] = met;
    const timeout = Math.max(0, fieldNumber(command.fields, "timeoutMs", 0));
    const elapsed = state.waitUntil?.elapsedMs ?? 0;
    if (met || (timeout > 0 && elapsed >= timeout)) {
      state.waitUntil = undefined;
      return resumeNext(frame);
    }
    const ms = timeout > 0 ? Math.min(50, timeout - elapsed) : 50;
    state.waitUntil = { elapsedMs: elapsed, intervalMs: ms };
    return pause("waitUntil", { kind: "wait", ms, allowParallelEvents: true });
  }

  if (entry.title === "Pathfind Move") {
    executeM2RuntimeCommand(state.session, entry, command, m2Context);
    const resultVariableId = movementResultVariableId(command.fields);
    const resultSwitchId = movementResultSwitchId(command.fields);
    const onFailure = coordinateFailurePolicy(command.fields);
    // 부재 키를 0 으로 메꾸지 않는 원시 조회다. `getVariable` 은 `?? 0` 이므로
    // 「변수 없음」과 「값이 0」을 지운다 — 이 이슈의 원래 결함이 그것이다.
    const destination = resolveDestination(command.fields, (variableId) => state.session.variables[variableId]);
    if (!destination.ok) {
      const detail = describeDestinationFailure(destination);
      console.warn(`[m2] Pathfind Move — ${movementResultLogText("invalidInput", detail)}`);
      state.session.flags.pathfindSucceeded = false;
      recordMovementResult(state.session, { resultVariableId, resultSwitchId }, "invalidInput");
      // 이동 단계를 아예 내지 않는다 — 대기 설정이여도 기다릴 것이 없으므로
      // 목적지가 무효한 대기 명령은 항상 여기에서 종료한다.
      if (onFailure === "stop") return { kind: "done" };
      return resumeNext(frame);
    }
    return pause("pathfindMove", {
      kind: "pathfindMove",
      target: fieldString(command.fields, "target", "this-event"),
      x: destination.x,
      y: destination.y,
      speed: Math.max(1, Math.min(8, fieldNumber(command.fields, "speed", 4))),
      wait: fieldBoolean(command.fields, "wait", true),
      // 기본값은 단계에 싣지 않는다 — 옛 고정 좌표 명령이 내는 단계는 바이트 단위로
      // 이전과 같은 모양이어야 한다(기존 계약 테스트가 toEqual 로 재는 자리다).
      ...(resultVariableId ? { resultVariableId } : {}),
      ...(resultSwitchId ? { resultSwitchId } : {}),
      ...(onFailure === "stop" ? { onFailure } : {}),
      ...(coordinateFallbackPolicy(command.fields) === "nearest" ? { fallback: "nearest" as const } : {}),
    });
  }

  if (entry.title === "Play Movie") {
    return pause("playMovie", {
      kind: "playMovie",
      resourceId: command.fields.resourceId !== undefined
        ? fieldString(command.fields, "resourceId", "") : fieldString(command.fields, "value", ""),
      wait: fieldBoolean(command.fields, "wait", true),
      skippable: fieldBoolean(command.fields, "skippable", true),
    });
  }

  if (entry.title === "End Event Processing") {
    executeM2RuntimeCommand(state.session, entry, command, m2Context);
    return { kind: "done" };
  }

  if (entry.title === "Open Save Menu" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    return pause("openSaveMenu", { kind: "openSaveMenu" });
  }
  if (entry.title === "Open Menu Screen" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    // fields.screen 은 선택 — 'monster-box' 면 메뉴 대신 보관함(PC) 화면을 연다. 생략하면 이전과 같은 단계 모양.
    const menuActorId = typeof command.fields.actorId === "string" ? command.fields.actorId.trim() : "";
      return pause("openMenuScreen", {
        kind: "openMenuScreen",
        ...(command.fields.screen === "monster-box" ? { screen: "monster-box" as const } : {}),
        // screen:"skills" — 스킬 장착 화면을 actorId(없으면 파티장) 로 바로 연다.
        ...(command.fields.screen === "skills" ? { screen: "skills" as const, ...(menuActorId ? { actorId: menuActorId } : {}) } : {}),
      });
  }
  if (entry.title === "Open Load Menu" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    return pause("openLoadMenu", { kind: "openLoadMenu" });
  }
  if (entry.title === "Exit Game" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    return pause("returnToTitle", { kind: "returnToTitle" });
  }
  if (entry.title === "Toggle ATB Wait Mode" || entry.title === "Toggle Fullscreen Mode" || entry.title === "Open Video Options") {
    executeM2RuntimeCommand(state.session, entry, command, m2Context);
    return resumeNext(frame);
  }

  if (entry.title === "Erase Event" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    return pause("eraseEvent", { kind: "eraseEvent", eventId: state.currentEventId });
  }

  if (entry.title === "Wait for All Movement" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    return pause("waitForAllMovement", { kind: "waitForAllMovement" });
  }

  if (entry.title === "Stop All Movement" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    return pause("stopAllMovement", { kind: "stopAllMovement" });
  }

  // 화면 숨기기/표시는 페이드가 끝난 뒤에 다음 명령이 시작한다. 안 기다리면 대사가 검게 덮이는 도중에 뜬다.
  if ((entry.title === "Hide Screen" || entry.title === "Show Screen") && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    state.onScreenFade?.();
    return pause("wait", { kind: "wait", ms: HIDE_SHOW_SCREEN_FADE_MS });
  }

  // 일회성 화면 효과: 상태 기록(executeM2RuntimeCommand) 후 플레이어에 위임.
  // wait:false(컷신 동시 연출 등)이면 화면을 막지 않고 바로 다음 명령과 함께 돈다.
  if (entry.title === "Flash Screen" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    const rgb = screenColorToRgb(fieldString(command.fields, "color", "white"));
    const wait = fieldBoolean(command.fields, "wait", true);
    return pause("flashScreen", {
      kind: "flashScreen",
      red: rgb.red,
      green: rgb.green,
      blue: rgb.blue,
      durationMs: clampMs(fieldNumber(command.fields, "durationMs", 300)),
      ...(wait ? {} : { wait: false }),
    });
  }

  // 모던 Screen Effect 의 flash 옵션도 구식 Flash Screen 과 같은 카메라 경로를 탄다.
  // 지속형(tint/fade)·날씨는 applyScreenEffect 가 runtime.screen 에 반영해 두므로
  // 여기서는 일회형만 블로킹 pause 로 넘긴다.
  if (entry.title === "Screen Effect" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    const effect = fieldString(command.fields, "effect", "fadeIn");
    if (effect === "fadeIn" || effect === "fadeOut") state.onScreenFade?.();
    const plan = planScreenEffect(
      effect,
      hasM2Field(command.fields, "value") ? fieldString(command.fields, "value", "") : "",
      fieldNumber(command.fields, "durationMs", 300)
    );
    if (plan.kind !== "flash") return resumeNext(frame);
    const rgb = screenColorToRgb(plan.color);
    const wait = fieldBoolean(command.fields, "wait", true);
    return pause("flashScreen", {
      kind: "flashScreen",
      red: rgb.red,
      green: rgb.green,
      blue: rgb.blue,
      durationMs: clampMs(plan.durationMs),
      ...(wait ? {} : { wait: false }),
    });
  }

  if (entry.title === "Shake Screen" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    const direction = normalizeShakeDirection(command.fields.direction);
    const wait = fieldBoolean(command.fields, "wait", true);
    return pause("shakeScreen", {
      kind: "shakeScreen",
      intensity: fieldNumber(command.fields, "intensity", 3),
      durationMs: clampMs(fieldNumber(command.fields, "durationMs", 400)),
      ...(direction !== "both" ? { direction } : {}),
      ...(wait ? {} : { wait: false }),
    });
  }

  // 필드 연출(2026-10-02) — 파티클과 캐릭터 모습 효과. 대상 해석만 여기서 하고 그리기는 장면이 한다.
  if (entry.title === "Particle Effect") {
    const preset = fieldString(command.fields, "preset", "sparkle");
    return pause("particleEffect", {
      kind: "particleEffect",
      preset: isParticlePreset(preset) ? preset : "sparkle",
      target: stagingTarget(command.fields, state.currentEventId, true),
      durationMs: normalizeParticleDurationMs(command.fields.durationMs),
      sizePercent: normalizeParticleSizePercent(command.fields.sizePercent),
      wait: fieldBoolean(command.fields, "wait", false),
    });
  }
  if (entry.title === "Lift Ride") {
    return pause("liftRide", { kind: "liftRide", ...normalizeLiftRide(command.fields) });
  }
  if (entry.title === "Sprite Look") {
    const target = stagingTarget(command.fields, state.currentEventId, false);
    return pause("spriteLook", { kind: "spriteLook", target: target.kind === "tile" ? { kind: "player" } : target, fields: { ...command.fields } });
  }

  if (entry.title === "Scroll Map" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    return pause("scrollMap", {
      kind: "scrollMap",
      direction: scrollDirection(fieldString(command.fields, "direction", fieldString(command.fields, "target", "down"))),
      distanceTiles: Math.max(0, hasM2Field(command.fields, "distance") ? fieldNumber(command.fields, "distance", 0) : hasM2Field(command.fields, "value") ? fieldNumber(command.fields, "value", 0) : 0),
      durationMs: scrollDurationMs(command.fields),
      wait: fieldBoolean(command.fields, "wait", true),
      returnToPlayer: (hasM2Field(command.fields, "return") && fieldBoolean(command.fields, "return", false)) || (hasM2Field(command.fields, "mode") && fieldString(command.fields, "mode", "") === "return"),
      lock: fieldBoolean(command.fields, "lock", false) || fieldString(command.fields, "mode", "") === "lock",
    });
  }

  if (entry.title === "Set Weather Effects" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    const weather = parseWeather(state.session.m2Runtime?.screen.weather);
    return pause("setWeather", {
      kind: "setWeather",
      weather: weather.kind,
      intensity: weather.intensity,
      transitionMs: Math.max(0, Math.round(fieldNumber(command.fields, "transitionMs", fieldNumber(command.fields, "durationMs", 0)))),
    });
  }

  if (entry.title === "Checkpoint Save" && executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    saveCheckpoint(state);
    return resumeNext(frame);
  }

  if (executeM2RuntimeCommand(state.session, entry, command, m2Context)) {
    return resumeNext(frame);
  }

  switch (entry.runtimeSupport) {
    case "editor-only":
      console.warn(`[interpreter] M2 editor-only command skipped: ${entry.label}`);
      return resumeNext(frame);
    case "runtime-partial":
      console.warn(`[interpreter] M2 partial runtime command had no map effect: ${entry.label}`);
      return resumeNext(frame);
    case "runtime-full":
      console.warn(`[interpreter] M2 runtime command should use native command kind: ${entry.label}`);
      return resumeNext(frame);
  }
}

function saveCheckpoint(state: InterpreterState, label?: string): void {
  if (!state.project) {
    console.warn("[interpreter] checkpointSave skipped: project context missing");
    return;
  }
  saveSessionCheckpoint(state.project, state.session as PlaySession, label);
}

function advanceCommandMinutes(command: Extract<Command, { kind: "advanceTime" }>): number {
  const minutes = Number.isFinite(command.minutes ?? 0) ? command.minutes ?? 0 : 0;
  const hours = Number.isFinite(command.hours ?? 0) ? command.hours ?? 0 : 0;
  return Math.max(0, Math.trunc(minutes + hours * 60));
}

function killParty(state: InterpreterState): void {
  for (const actorId of state.session.partyActorIds) {
    if (state.project) syncActorVitals(state.project, state.session.actorVitals, actorId);
    const vitals = state.session.actorVitals[actorId];
    if (vitals) vitals.hp = 0;
    state.session.actorStateIds ??= {};
    const states = new Set(state.session.actorStateIds[actorId] ?? []);
    states.add("state_death");
    state.session.actorStateIds[actorId] = [...states];
  }
}

// 에필로그 끝에 붙는 합성 ending 명령 → 실제로 본 엔딩 id. 저작된 ending 명령은 클리어가 아니다.
const ENDING_CLEAR_COMMANDS = new WeakMap<Command, string>();
/** 다음 막으로 이어지는 엔딩(EndingDef.continueTo) — 에필로그 뒤 마지막 명령에 붙인다. */
const ENDING_CONTINUE_COMMANDS = new WeakMap<Command, import("@/project/types").EndingContinueTo>();
// 에필로그 안의 문장 명령. 스킵(대사창 읽기 보조)은 이 글을 절대 건너뛰지 않는다 — StepResult text 의 endingEpilogue.
const ENDING_EPILOGUE_TEXT = new WeakSet<Command>();
// 에필로그 글을 대사창으로 보인 뒤에 오는 엔딩 명령 — 카드가 그 글을 요약으로 한 번 더 싣지 않게(첫사랑 r5: 엔딩 A 글이 두 번).
const ENDING_AFTER_EPILOGUE = new WeakSet<Command>();

function endingConditionsMet(state: InterpreterState, ending: EndingDef): boolean {
  return ending.conditions.every((condition) => condition.kind === "newGamePlus"
    ? (state.session.flags[NEW_GAME_PLUS_FLAG] === true) === condition.value
    : evalCondition(
      state.session,
      condition,
      resolveSocialHost(state) ?? state.currentEventId,
      locationEvalContext(state),
    ));
}

function triggerEnding(
  state: InterpreterState,
  frame: Frame,
  endingId: string | undefined
): CommandExecution {
  const project = state.project;
  const endings = project?.endings ?? [];
  // 이름 있는 호출도 그 엔딩의 conditions 를 본다. 호감 ≥ 6 을 엔딩에만 적어 두고
  // triggerEnding(endingId) 만 부르면, 예전에는 조건이 무시되어 호감 0에도 고백이 성공했다
  // (2026-09-24 연애 도그푸딩 「골목 라디오의 밤」). 조건이 거짓이면 타이틀로 쫓지 않고 다음 명령으로 넘어간다.
  if (endingId) {
    const named = endings.find((ending) => ending.id === endingId);
    if (named && !endingConditionsMet(state, named)) return resumeNext(frame);
  }
  const ending = project ? selectEnding(endings, state, endingId) : undefined;
  if (!ending) {
    console.warn(`[interpreter] 엔딩을 선택할 수 없습니다: ${endingId ?? "(auto)"}`);
    return pause("returnToTitle", { kind: "returnToTitle", title: "엔딩", message: "조건에 맞는 엔딩이 없습니다." });
  }

  state.session.flags[`ending:${ending.id}`] = true;
  getSessionPluginHost(state.session)?.dispatchHook("onEnding", { endingId: ending.id });
  const clear = { endingId: ending.id };
  const finalCommand: Command = { kind: "ending", title: ending.name, message: "", ...(ending.presentation ? { presentation: ending.presentation } : {}) };
  ENDING_CLEAR_COMMANDS.set(finalCommand, ending.id);
  if (ending.continueTo) ENDING_CONTINUE_COMMANDS.set(finalCommand, ending.continueTo);
  const epilogueCommands = compileEndingEpilogue(state, ending);
  for (const epilogueCommand of epilogueCommands) {
    if (epilogueCommand.kind === "text") ENDING_EPILOGUE_TEXT.add(epilogueCommand);
  }
  if (epilogueCommands.some((epilogueCommand) => epilogueCommand.kind === "text")) ENDING_AFTER_EPILOGUE.add(finalCommand);
  if (epilogueCommands.length > 0 && pushFrame(state, [...epilogueCommands, finalCommand])) {
    return { kind: "continue" };
  }
  return pause("returnToTitle", { kind: "returnToTitle", title: ending.name, message: "", clear, ...(ending.presentation ? { presentation: ending.presentation } : {}), ...(ending.continueTo ? { continueTo: ending.continueTo } : {}) });
}

function selectEnding(
  endings: readonly EndingDef[],
  state: InterpreterState,
  endingId: string | undefined
): EndingDef | undefined {
  if (endingId) return endings.find((ending) => ending.id === endingId);
  return endings
    .filter((ending) => endingConditionsMet(state, ending))
    .sort((a, b) => (b.priority ?? 0) - (a.priority ?? 0))[0];
}

function compileEndingEpilogue(state: InterpreterState, ending: EndingDef): Command[] {
  if (!state.project || !ending.epilogue || ending.epilogue.length === 0) return [];
  const eventIds = new Set<string>();
  for (const map of Object.values(state.project.maps)) {
    for (const event of map.events) eventIds.add(event.id);
  }
  try {
    // 에필로그 안에서 엔딩을 다시 부르면 에필로그가 무한 반복된다 — 옛 저장본도 여기서 막는다.
    return compileCutscene(withoutEndingBeats(ending.epilogue as CutsceneBeat[]).beats, {
      resetFace: true,
      context: { eventIds, resourceIds: collectResourceIds(state.project) },
    });
  } catch (cause) {
    if (cause instanceof CutsceneValidationError) {
      console.warn(`[interpreter] 엔딩 에필로그 검증 실패(${ending.id}): ${cause.reasons.join(" / ")}`);
      return [];
    }
    throw cause;
  }
}

export function executeCommand(
  state: InterpreterState,
  frame: Frame,
  command: Command
): CommandExecution {
  state.beforeCommand?.(command);
  switch (command.kind) {
    case "changeFace": {
      // 말을 다른 상대에게 돌릴 때: [듣는 사람 얼굴(반대 자리)] [화자 얼굴] [대사] — 앞 얼굴을 듣는 사람으로 남긴다(첫사랑 r9 편의점:
      // 점원 다음 지후에게 말하는데 듣는 사람 자리에 점원이 남았다). 대사 사이에 한 번만 바꾸는 보통 흐름에는 영향이 없다.
      const previousFace = state.currentFace;
      const hadFaceSinceText = state.faceSinceText === true;
      state.faceSinceText = true;
      state.faceSpeaker = undefined;
      const keepListener = (next: FaceGraphic | undefined): void => {
        state.listenerFace = hadFaceSinceText && previousFace && next && (previousFace.position === "right") !== (next.position === "right")
          ? previousFace
          : undefined;
      };
      if (command.appearanceId !== undefined) {
        // 명시 표정 resourceId 가 같은 외형의 표정 세트에 속하면 appearanceId 의 기본 슬롯보다 우선한다.
        const useExplicitExpressionResource = !command.expression && Boolean(command.resourceId)
          && isAppearanceExpressionResource(state.project, command.appearanceId, command.resourceId);
        if (useExplicitExpressionResource) {
          state.currentFace = {
            resourceId: command.resourceId,
            ...(command.presentation ? { presentation: command.presentation } : {}),
            ...(command.fullScale !== undefined ? { fullScale: command.fullScale } : {}),
            position: command.position,
            flipHorizontally: command.flipHorizontally,
          };
          keepListener(state.currentFace);
          return resumeNext(frame);
        }
        const face = state.project
          ? resolveAppearancePortrait(state.project, command.appearanceId, command.presentation ?? "face", command.expression)
          : undefined;
        state.currentFace = face
          ? {
              ...face,
              ...(command.fullScale !== undefined ? { fullScale: command.fullScale } : {}),
              position: command.position,
              flipHorizontally: command.flipHorizontally,
            }
          : undefined;
        keepListener(state.currentFace);
        return resumeNext(frame);
      }
      state.currentFace = command.resourceId
        ? {
            resourceId: command.resourceId,
            ...(command.presentation ? { presentation: command.presentation } : {}),
            ...(command.fullScale !== undefined ? { fullScale: command.fullScale } : {}),
            position: command.position,
            flipHorizontally: command.flipHorizontally,
          }
        : undefined;
      keepListener(state.currentFace);
      return resumeNext(frame);
    }
    case "text": {
      const listenerFace = state.listenerFace;
      const speaker = resolveSpeakerToken(state, command.speaker);
      const trimmedSpeaker = speaker?.trim() || undefined;
      if (state.faceSinceText) {
        state.faceSpeaker = trimmedSpeaker;
      } else if (state.currentFace && trimmedSpeaker && state.faceSpeaker && trimmedSpeaker !== state.faceSpeaker) {
        // changeFace 해제 없이 다른 화자로 넘어간 경우(예: 이현 → 도깨비, 카이 → 브로커) 이전 화자의 흉상이 남지 않게 지운다(JRPG R6 P1).
        state.currentFace = undefined;
        state.faceSpeaker = undefined;
      }
      state.listenerFace = undefined;
      state.faceSinceText = false;
      return pause("text", {
        kind: "text",
        speaker,
        body: textBodyOf(command),
        face: state.currentFace,
        ...(listenerFace ? { listenerFace } : {}),
        settings: state.session.messageWindowSettings,
        autoAdvance: command.autoAdvance === true,
        emotion: command.emotion,
        ...(command.style ? { style: command.style } : {}),
        ...(command.context ? { context: command.context } : {}),
        ...(command.container ? { container: command.container } : {}),
        ...(command.position ? { position: command.position } : {}),
        ...(command.voiceResourceId ? { voiceResourceId: command.voiceResourceId } : {}),
        ...(ENDING_EPILOGUE_TEXT.has(command) ? { endingEpilogue: true } : {}),
        // 바로 뒤가 질문 없는 선택지면 이 글이 곧 질문이다 — 끝 쪽 커서를 ▼ 로 그리고, 결정 키 한 번에 선택지가 이 글을 틀에 남긴 채 뜬다.
        ...(textLeadsIntoChoices(frame) ? { beforeChoices: true } : {}),
        ...(command.speakerActor ? { speakerActor: command.speakerActor } : {}),
        ...(command.addressee ? { addressee: command.addressee } : {}),
        ...(command.autoFace === false ? { autoFace: false } : {}),
        ...(command.bustSide === "stage" ? { bustSide: "stage" as const } : {}),
        ...(command.listenerBust ? { listenerBust: command.listenerBust } : {}),
        ...(command.calling === true ? { calling: true } : {}),
      });
    }
    case "choices": {
      // 조건 붙은 줄(showWhen·enableWhen)은 지금 세션으로 한 번 평가해 굳힌다 — 재개는 이 표로 원래 번호를 찾는다.
      const view = choicesHaveConditions(command)
        ? choiceView(command, (condition) => evalCondition(
          state.session,
          condition,
          conditionReadsSocialHost(condition) ? resolveSocialHost(state) ?? state.currentEventId : state.currentEventId,
          locationEvalContext(state),
        ))
        : undefined;
      // 보일 줄이 하나도 없으면 창을 띄우지 않고 지나간다(빈 선택지 창에 갇히지 않게).
      if (view && view.options.length === 0) {
        state.choiceView = undefined;
        return resumeNext(frame);
      }
      state.choiceView = view;
      return pause("choices", {
        kind: "choices",
        prompt: command.prompt,
        options: view ? view.options : command.options.slice(0, MAX_SHOWN_CHOICES).map((option) => ({ text: playerChoiceText(option.text) })),
        settings: state.session.messageWindowSettings ?? DEFAULT_MESSAGE_WINDOW_SETTINGS,
        cancelBehavior: view ? view.cancelBehavior : command.cancelBehavior,
      });
    }
    case "presentItem":
      return pause("presentItem", {
        kind: "presentItem",
        prompt: command.prompt,
        items: presentableItems(state.session, command, state.project),
        settings: state.session.messageWindowSettings ?? DEFAULT_MESSAGE_WINDOW_SETTINGS,
      });
    case "planSchedule": {
      const view = buildSchedulePlanView(state.project, state.session, command);
      if (!view) {
        console.warn(`[interpreter] 일정표 없음(또는 슬롯 0): ${command.scheduleId}`);
        return resumeNext(frame);
      }
      return pause("planSchedule", { kind: "planSchedule", view });
    }
    case "runSchedule": {
      // 슬롯 하나를 실행할 때마다 이 명령으로 되돌아온다. 자식 프레임이 끝나면 부모 pc 가 +1 되므로
      // (advanceCompletedFrame) 미리 -1 해 두어 같은 명령이 다시 실행되게 한다. 진행 위치는 session.scheduleRun —
      // 공용 이벤트가 맵을 옮겨도 맵 진입 경로가 같은 명령으로 이어 간다.
      for (;;) {
        const commonEventId = advanceScheduleRun(state.project, state.session, command);
        if (commonEventId === undefined) return resumeNext(frame);
        const commonEvent = (state.session.commonEvents ?? state.project?.commonEvents)?.find((entry) => entry.id === commonEventId);
        if (commonEvent?.commands.length && pushFrame(state, commonEvent.commands)) {
          frame.pc -= 1;
          return { kind: "continue" };
        }
        state.onUnverified?.(`Unsupported missing common event: ${commonEventId}`);
        console.warn(`[interpreter] 일정 활동의 공통 이벤트 없음: ${commonEventId}`);
      }
    }
    case "fork": {
      // 소셜 host(characterId) 는 호감도·관계 조건만 읽는다. 나머지는 event id 만 쓰므로 프로젝트 전체 이벤트를
      // 뒤지지 않는다 — 병렬 이벤트의 조건 분기마다 이벤트 수만큼 선형 탐색하던 비용(8,000개 ≈ 550ms/틱)이다.
      const host = conditionReadsSocialHost(command.condition) ? resolveSocialHost(state) ?? state.currentEventId : state.currentEventId;
      const branch = evalCondition(state.session, command.condition, host, locationEvalContext(state)) ? command.then : command.else ?? [];
      if (pushFrame(state, branch)) return { kind: "continue" };
      return resumeNext(frame);
    }
    case "chance": {
      const picked = pickChanceIndex(command.branches, nextSessionRandom(state.session, "chance"));
      if (picked !== undefined) {
        if (command.resultVariableId?.trim()) {
          setVariable(state.session, command.resultVariableId.trim(), "=", chanceResultValue(command.branches, picked, command.resultIndexBase ?? 1));
        }
        if (pushFrame(state, command.branches[picked]?.then ?? [])) return { kind: "continue" };
      }
      return resumeNext(frame);
    }
    case "setSwitch": {
      const next = resolveSwitchValue(state.session, command.switchId, command.value);
      const wasOn = getSwitch(state.session, command.switchId);
      setSwitch(state.session, command.switchId, next);
      // 몬스터 장르: 캠페인 배지 스위치가 새로 켜지면 배지 획득 팡파레.
      if (next && !wasOn && state.project && monsterCampaign(state.project)?.badges.some((badge) => badge.switchId === command.switchId)) {
        playMonsterSfx(state.project, "badge-get");
      }
      // 퀘스트 완료 스위치(sw_<퀘스트>_done, quest/questDef questFlagIds)가 새로 켜지면 퀘스트 완료 징글(questComplete 자리, ME). 자리가 비면 무음.
      if (next && !wasOn && state.project && /^sw_.+_done$/u.test(command.switchId) && (state.project.quests ?? []).some((quest) => "key" in quest && `sw_${quest.key}_done` === command.switchId)) {
        playProjectSeCue("questComplete", state.project);
      }
      return resumeNext(frame);
    }
    case "setVariable": {
      const before = state.session.variables[command.variableId] ?? 0;
      setVariable(
        state.session,
        command.variableId,
        command.op,
        typeof command.value === "number" ? command.value : state.session.variables[command.value.id] ?? 0
      );
      // 「인물 호감」 이름의 변수는 변화량을 그 인물의 engine friendship 에도 더한다 — 선택지가 올린 호감이 ESC·HUD·호감 엔딩에 그대로 보이게(affectionVariables.ts).
      const owner = state.project ? affectionVariableOwner(state.project, command.variableId) : undefined;
      if (owner) {
        const delta = (state.session.variables[command.variableId] ?? 0) - before;
        if (delta !== 0) changeFriendship(state.session, owner, delta);
      }
      return resumeNext(frame);
    }
    case "timer": {
      const timerId = command.timerId ?? "timer1";
      if (command.action === "set") setTimer(state.session, timerId, command.seconds ?? 0);
      if (command.action === "start" && command.seconds !== undefined) setTimer(state.session, timerId, command.seconds);
      return pause("timer", { kind: "timer", action: command.action, seconds: command.seconds, timerId });
    }
    case "advanceTime":
      return pause("advanceTime", {
        kind: "advanceTime",
        minutes: advanceCommandMinutes(command),
        days: command.days,
      });
    case "advanceCropGrowth":
      if (state.project) advanceFarmPlotsForDay(state.project, state.session as PlaySession, command.days);
      return resumeNext(frame);
    case "setTime":
      return pause("setTime", { kind: "setTime", hour: command.hour, minute: command.minute });
    case "sleepUntilMorning":
      return pause("sleepUntilMorning", { kind: "sleepUntilMorning" });
    case "inputWait":
      return pause("inputWait", { kind: "inputWait", variableId: command.variableId });
    case "inputNumber":
      return pause("inputNumber", {
        kind: "inputNumber",
        variableId: command.variableId,
        digits: command.digits,
        prompt: command.prompt,
        showPad: command.showPad,
        settings: state.session.messageWindowSettings ?? DEFAULT_MESSAGE_WINDOW_SETTINGS,
      });
    case "label":
      if (state.fastForwardLabel === command.name) {
        state.fastForwardLabel = undefined;
        state.onFastForwardEnd?.();
      }
      return resumeNext(frame);
    case "gotoLabel":
      if (!gotoLabel(state.stack, command.name)) {
        console.warn(`[interpreter] 라벨을 찾을 수 없음: ${command.name}`);
        frame.pc += 1;
      }
      return { kind: "continue" };
    case "loop": {
      frame.pc += 1;
      // 빈 본문이면 한 번의 반복도 의미가 없으므로 건너뛴다.
      if (command.body.length === 0) return { kind: "continue" };
      if (pushLoopFrame(state, command.body, frame.commands, frame.pc - 1)) {
        return { kind: "continue" };
      }
      console.warn("[interpreter] 루프 본문 프레임 push 실패 (스택 한계)");
      return { kind: "continue" };
    }
    case "breakLoop":
      // A malformed break outside a loop is a warned no-op. Advancing the
      // current frame is essential: otherwise the interpreter executes this
      // same command until the global instruction budget is exhausted.
      if (!breakLoop(state)) return resumeNext(frame);
      return { kind: "continue" };
    case "transfer":
      return pause("transfer", { kind: "transfer", mapId: command.mapId, x: command.x, y: command.y, direction: command.direction, fade: command.fade, transition: command.transition, ...(typeof command.door === "boolean" ? { door: command.door } : {}) });
    case "wait": {
      const ms =
        command.variableId && command.variableId.trim()
          ? Math.max(0, Math.trunc(Number(state.session.variables[command.variableId] ?? 0) || 0))
          : command.ms;
      return pause("wait", { kind: "wait", ms });
    }
    case "changeTile":
      return pause("changeTile", {
        kind: "changeTile",
        mapId: command.mapId,
        layer: command.layer,
        x: command.x,
        y: command.y,
        tile: command.tile,
      });
    case "moveEvent":
      return pause("moveEvent", {
        kind: "moveEvent",
        eventId: command.eventId,
        moves: command.route.moves,
        repeat: command.route.repeat,
        wait: command.route.wait === true,
        // 생략·true 는 막힌 걸음을 소비하는 기존 동작. false 만 단계에 실어
        // 페이지 순찰과 같은 «막히면 그 걸음을 다시» 계약을 플레이어·NPC 경로에 전달한다.
        ...(command.route.skippable === false ? { skippable: false as const } : {}),
      });
    case "setEventGraphicPattern":
      return pause("setEventGraphicPattern", {
        kind: "setEventGraphicPattern",
        eventId: command.eventId,
        pattern: command.pattern,
      });
    case "battleProcessing":
      return pause("battleProcessing", {
        kind: "battleProcessing",
        troopId: command.troopId,
        canEscape: command.canEscape,
        canLose: command.canLose,
        battleFlow: command.battleFlow,
        troopSource: command.troopSource,
        troopVariableId: command.troopVariableId,
        branchOnResult: command.branchOnResult,
        formation: command.formation,
        // 이 전투를 기동한 맵 이벤트(커먼 이벤트 경유 시에도 호출 원점 이벤트).
        // 트룹 배틀 이벤트의 selfSwitch 조건/setSelfSwitch 커맨드의 소유 이벤트가 된다.
        ownerEventId: state.currentEventId,
      });
    case "showPicture":
      if (command.recordInGallery === true && state.project && galleryActive(state.project)) {
        const liveSlots = listGallerySlots(state.project);
        recordGalleryUnlock(state.session, command.resourceId, new Set(liveSlots));
        // 열린 CG 는 기기 기록에도 바로 남긴다(저장 없이 종료해도·다른 슬롯·새 게임에서도 열려 있다).
        if (typeof localStorage !== "undefined") recordGalleryUnlockOnDevice(localStorage, command.resourceId, liveSlots);
      }
      return pause("showPicture", {
        kind: "showPicture",
        pictureId: command.pictureId,
        resourceId: command.resourceId,
        x: command.x,
        y: command.y,
        scale: command.scale,
        opacity: command.opacity,
        rotation: command.rotation,
        durationMs: command.durationMs,
        ...(command.easing ? { easing: command.easing } : {}),
        ...(normalizeBlendMode(command.blendMode) ? { blendMode: normalizeBlendMode(command.blendMode) } : {}),
        waitForPicture: command.waitForPicture,
      });
    case "erasePicture":
      return pause("erasePicture", { kind: "erasePicture", pictureId: command.pictureId });
    case "playAudio":
      return pause("playAudio", {
        kind: "playAudio",
        resourceId: command.resourceId,
        loop: command.loop,
        ...(command.channel === undefined ? {} : { channel: command.channel }),
        ...(command.fadeInMs === undefined ? {} : { fadeInMs: command.fadeInMs }),
        ...(command.volume === undefined ? {} : { volume: command.volume }),
      });
    case "stopAudio":
      return pause("stopAudio", command.channel === undefined ? { kind: "stopAudio" } : { kind: "stopAudio", channel: command.channel });
    case "cutsceneControl":
      if (command.mode === "begin") beginCutsceneControl(state.session, state.currentEventId, command.skippable === true);
      else {
        endCutsceneControl(state.session, state.currentEventId);
        // `cutscene_end` 라벨 없이 `cutsceneControl(end)` 만 둔 컷신도 끝까지 빨리 감은 뒤 정상 해제한다.
        if (state.fastForwardLabel === CUTSCENE_END_LABEL && !hasLabel(state.stack, CUTSCENE_END_LABEL)) {
          state.fastForwardLabel = undefined;
          state.onFastForwardEnd?.();
        }
      }
      return resumeNext(frame);
    case "displayTextSettings": {
      state.session.messageWindowSettings = {
        format: command.format,
        position: command.position,
        preventObscuringPlayer: command.preventObscuringPlayer,
        allowEventMovementDuringWait: command.allowEventMovementDuringWait,
      };
      return resumeNext(frame);
    }
    case "shop":
      return pause("shop", {
        kind: "shop",
        itemIds: command.itemIds,
        title: command.title,
        items: state.project
          ? resolvePricedShopStock(state.project, state.session, command, resolveCurrentGameEvent(state))
          : undefined,
        allowSell: command.allowSell,
        quantityMode: command.quantityMode,
        shopType: command.shopType,
        shopUiPreset: command.shopUiPreset,
        messageType: command.messageType,
        merchantGold: command.merchantGold,
        branchOnTransaction: command.branchOnTransaction,
        // 아래 필드들이 빠져 있어서 에디터의 「빈 상점 분기」·「추가 서비스」 카드가
        // 저장은 되지만 런타임에 도달하지 않았다(설정해도 게임이 달라지지 않음).
        branchOnFailedTransaction: command.branchOnFailedTransaction,
        shopServiceKind: command.shopServiceKind,
        appraisalUnidentifiedPool: command.appraisalUnidentifiedPool,
        loyaltyTierId: command.loyaltyTierId,
        mileageRate: command.mileageRate,
        investmentLevel: command.investmentLevel,
        restockPolicy: command.restockPolicy,
        economy: command.economy,
        blackMarketFlag: command.blackMarketFlag,
        festivalFlag: command.festivalFlag,
      });

    case "inn": {
      const innPrice = typeof command.price === "number" ? command.price : ((command.price as unknown as { kind?: string; id?: string })?.kind === "var" ? Math.trunc(state.session.variables[(command.price as unknown as { id: string }).id] ?? 0) : 0);
      return pause("inn", {
        kind: "inn",
        price: innPrice,
        note: command.note,
        question: command.question,
        recoverMp: command.recoverMp,
        advanceToMorning: command.advanceToMorning,
        restDurationMs: command.restDurationMs,
        wakeDurationMs: command.wakeDurationMs,
        branchOnNotEnoughGold: command.branchOnNotEnoughGold,
      });
    }
    case "checkpointSave":
      saveCheckpoint(state, command.label);
      return resumeNext(frame);
    case "openSaveMenu":
      return pause("openSaveMenu", { kind: "openSaveMenu" });
    case "spawnFieldEnemy":
      return pause("spawnFieldEnemy", { kind: "spawnFieldEnemy", spawn: command.spawn });
    case "despawnFieldEnemy":
      return pause("despawnFieldEnemy", { kind: "despawnFieldEnemy", spawnId: command.spawnId });
    case "tacticsBattle":
      return pause("tacticsBattle", {
        kind: "tacticsBattle",
        troopId: command.troopId,
        width: command.width,
        height: command.height,
        canLose: command.canLose === true,
      });
    case "runControl": {
      switch (command.action) {
        case "start": {
          const seed = command.seed ?? Math.floor(nextSessionRandom(state.session, "misc") * 0x1_0000_0000);
          startRoguelikeRun(state.session, {
            seed,
            runId: command.runId,
            startFloor: command.startFloor,
          });
          break;
        }
        case "advance":
          advanceRoguelikeRunFloor(state.session, command.amount);
          break;
        case "end":
          endRoguelikeRun(state.session, command.result);
          break;
        case "setFlag":
          setRoguelikeRunFlag(state.session, command.flag, command.value);
          break;
        case "resetRoom":
          {
            const map = state.project?.maps[state.session.currentMapId];
            resetRoguelikeRunRoom(state.session, command.roomId ?? (map ? roguelikeRoomId(map) : state.session.currentMapId));
          }
          break;
      }
      return resumeNext(frame);
    }
    case "killPlayer":
      killParty(state);
      return pause("gameOver", { kind: "gameOver", message: command.message, ...(command.gameOverId ? { gameOverId: command.gameOverId } : {}) });
    case "triggerEnding":
      return triggerEnding(state, frame, command.endingId);
    case "gameOver":
      return pause("gameOver", { kind: "gameOver", ...(command.gameOverId ? { gameOverId: command.gameOverId } : {}) });
    case "ending": {
      const clearedEndingId = ENDING_CLEAR_COMMANDS.get(command);
      const continueTo = ENDING_CONTINUE_COMMANDS.get(command);
      return pause("returnToTitle", {
        kind: "returnToTitle",
        title: command.title,
        message: command.message,
        ...(clearedEndingId ? { clear: { endingId: clearedEndingId } } : {}),
        ...(command.presentation ? { presentation: command.presentation } : {}),
        ...(continueTo ? { continueTo } : {}),
        ...(ENDING_AFTER_EPILOGUE.has(command) ? { epiloguePlayed: true } : {}),
      });
    }
    case "returnToTitle":
      return pause("returnToTitle", { kind: "returnToTitle" });
    case "callCommonEvent":
      return callCommonEvent(state, frame, command.commonEventId);
    case "callMapEvent":
      return callMapEvent(state, frame, command.eventId);
    case "learnSkill":
      changeActorSkill(state.session, command.actorId, command.skillId, command.action ?? "learn");
      return resumeNext(frame);
    case "changeExp":
      changeActorExperience(state.session, command);
      return resumeNext(frame);
    case "changeLevel":
      changeActorLevel(state.session, command, state.project);
      return resumeNext(frame);
    case "changeLifeSkillExp": {
      if (state.project) {
        const amount = typeof command.amount === "number"
          ? command.amount
          : state.session.variables[command.amount.id] ?? 0;
        changeLifeSkillXp(state.project, state.session as PlaySession, command.skillId, command.op, amount);
      }
      return resumeNext(frame);
    }
    case "promoteActor": {
      const result = state.project
        ? promoteActor(state.session, state.project, command.actorId, command.toClassId || undefined)
        : { ok: false as const, actorId: command.actorId, reason: "project-not-available" };
      state.session.flags.promoteActorSuccess = result.ok;
      const branch = result.ok ? command.successBranch : command.failureBranch;
      if (branch?.length && pushFrame(state, branch)) return { kind: "continue" };
      return resumeNext(frame);
    }
    case "changeEquipment":
      if (state.project) changeActorEquipment(state.session, state.project, command);
      return resumeNext(frame);
    case "changeActorHp":
    case "changeActorMp":
      changeActorVital(state.session, command);
      return resumeNext(frame);
    case "recoverAll":
      recoverAll(state.session, command.actorId, state.project);
      // 몬스터 장르: 파티 전체 회복(센터)은 회복 징글. 개별 대상 회복·다른 장르는 소리 없음(예전 그대로).
      if (state.project && !command.actorId) playMonsterSfx(state.project, "center-heal");
      return resumeNext(frame);
    case "enterHeroName": {
      const actor = state.project?.database.actors.find((record) => record.id === command.actorId);
      const textTarget = command.stringVariableId;
      return pause("enterHeroName", {
        kind: "enterHeroName",
        actorId: command.actorId,
        maxLength: command.maxLength,
        showInitialName: command.showInitialName,
        currentName: textTarget ? (state.session.stringVariables?.[textTarget] ?? "") : (actor?.name ?? ""),
        ...(command.prompt ? { prompt: command.prompt } : {}),
        ...(command.presentation === "showcase" ? { presentation: "showcase" as const } : {}),
      });
    }
    case "changeGold": {
      const amount = typeof command.amount === "number"
        ? command.amount
        : state.session.variables[command.amount.id] ?? 0;
      changeGold(state.session, command.op, amount);
      return resumeNext(frame);
    }
    case "changeItem": {
      const amount = typeof command.amount === "number"
        ? command.amount
        : state.session.variables[command.amount.id] ?? 0;
      const gained = changeItem(state.session, command.itemId, command.op, amount);
      // 몬스터 장르: 아이템을 얻었을 때(=, += 로 늘었고 amount>0) 획득 소리.
      // 아이템을 얻었을 때(=, += 로 늘었고 amount>0): 저작한 「아이템 획득」 자리 → 몬스터 장르 획득 소리.
      if (gained && state.project && command.op !== "-=" && amount > 0 && !playProjectSeCue("itemGet", state.project)) playMonsterSfx(state.project, "item-get");
      return resumeNext(frame);
    }
    case "craftRecipe": {
      const result = state.project && craftRecipe(state.project, state.session as PlaySession, command.recipeId);
      if (command.resultVariableId !== undefined) setVariable(state.session, command.resultVariableId, "=", result?.ok ? 1 : 0);
      return resumeNext(frame);
    }
    case "openCraftShop": {
      if (!state.project) return resumeNext(frame);
      const rows = craftShopRows(state.project, state.session as PlaySession, command);
      // 보일 제작법이 하나도 없으면 빈 창에 가두지 않는다(편집기 lint 가 빈 목록·없는 id 를 잡는다).
      if (rows.length === 0) return resumeNext(frame);
      const notice = state.craftShopNotice;
      state.craftShopNotice = undefined;
      return pause("craftShop", {
        kind: "craftShop",
        ...(command.title ? { title: command.title } : {}),
        ...(command.speaker ? { speaker: command.speaker } : {}),
        rows,
        gold: state.session.gold,
        ...(notice ? { notice } : {}),
      });
    }
    case "applyItemUpgrade": {
      const result = state.project && applyItemUpgrade(state.project, state.session as PlaySession, command.upgradeId);
      if (command.resultVariableId !== undefined) setVariable(state.session, command.resultVariableId, "=", result?.ok ? 1 : 0);
      return resumeNext(frame);
    }
    case "equipTool":
      setEquippedTool(state.session as PlaySession, command.itemId);
      return resumeNext(frame);
    case "openChest": {
      const chestId = (command.chestId ?? "").trim() || resolveOpenChestId(state);
      const {
        displayName, template, layout, showIcons, capacity, allowBulk, allowSort,
        showCategories, goldVault, lockSwitchId, lockItemId, allowedItemTypes,
      } = command;
      return pause("openChest", {
        kind: "openChest",
        chestId,
        ...(displayName ? { displayName } : {}),
        ...(template ? { template } : {}),
        ...(layout ? { layout } : {}),
        ...(showIcons !== undefined ? { showIcons } : {}),
        ...(capacity !== undefined ? { capacity } : {}),
        ...(allowBulk !== undefined ? { allowBulk } : {}),
        ...(allowSort !== undefined ? { allowSort } : {}),
        ...(showCategories !== undefined ? { showCategories } : {}),
        ...(goldVault !== undefined ? { goldVault } : {}),
        ...(lockSwitchId ? { lockSwitchId } : {}),
        ...(lockItemId ? { lockItemId } : {}),
        ...(allowedItemTypes && allowedItemTypes.length > 0 ? { allowedItemTypes } : {}),
      });
    }
    case "changeFriendship":
      changeFriendship(state.session, command.npcKey, command.delta, resolveSocialHost(state));
      if (command.npcKey) state.onFriendshipChanged?.(command.npcKey, command.delta);
      return resumeNext(frame);
    case "setRelationship": {
      const npcKey = friendshipKey(command.npcKey, resolveSocialHost(state));
      if (npcKey) setRelationshipState(state.session, npcKey, command.state);
      return resumeNext(frame);
    }
    case "changeFactionStance": {
      if (!state.project) return resumeNext(frame);
      const table = resolveFactionTable(state.project.factions);
      const delta = command.op === "-=" ? -command.value : command.value;
      const next = command.op === "="
        ? setEffectiveFactionStance(table, state.session.factionStanceOverrides, command.a, command.b, command.value)
        : adjustEffectiveFactionStance(table, state.session.factionStanceOverrides, command.a, command.b, delta);
      state.session.factionStanceOverrides ??= {};
      for (const key of Object.keys(state.session.factionStanceOverrides)) delete state.session.factionStanceOverrides[key];
      Object.assign(state.session.factionStanceOverrides, next);
      state.onFactionStanceChanged?.();
      return resumeNext(frame);
    }
    case "getFriendship":
      setVariable(state.session, command.variableId, "=", getFriendship(state.session, command.npcKey, resolveSocialHost(state)));
      return resumeNext(frame);
    case "changeParty": {
      const joined = command.action === "add" && !state.session.partyActorIds.includes(command.actorId);
      changeParty(state.session, command.actorId, command.action, state.project);
      // 동료 합류 징글(partyJoin 자리, ME 채널) — 실제로 새로 들어왔을 때만. 자리가 비면 무음.
      if (joined && state.project && state.session.partyActorIds.includes(command.actorId)) playProjectSeCue("partyJoin", state.project);
      if (state.project) syncPartyFollowers(state.project, state.session as PlaySession);
      return resumeNext(frame);
    }
    case "giveMonster":
      if (state.project) giveMonster(state.project, state.session as PlaySession, command);
      return resumeNext(frame);
    case "moveMonster":
      if (state.project) moveMonster(state.session as PlaySession, command.instanceId, command.to, state.project);
      else moveMonster(state.session as PlaySession, command.instanceId, command.to);
      return resumeNext(frame);
    case "evolveMonster": {
      const result = state.project
        ? evolveMonster(state.project, state.session as PlaySession, { instanceId: command.instanceId, toSpeciesId: command.toSpeciesId, allowItemEvolution: true })
        : { ok: false as const };
      state.session.flags.evolveMonsterSuccess = result.ok;
      const branch = result.ok ? command.successBranch : command.failureBranch;
      if (branch?.length && pushFrame(state, branch)) return { kind: "continue" };
      return resumeNext(frame);
    }
    case "addFollower":
      if (state.project) addFollowerToSession(state.project, state.session as PlaySession, command);
      return resumeNext(frame);
    case "removeFollower":
      removeFollowerFromSession(state.session as PlaySession, command);
      return resumeNext(frame);
    case "setLighting": {
      const transitionMs = Math.max(0, Math.round(command.transitionMs ?? 0));
      if (transitionMs > 0) {
        return pause("setLighting", {
          kind: "setLighting",
          ambient: command.ambient,
          color: command.color,
          transitionMs,
        });
      }
      setSessionLighting(state.session, command);
      return resumeNext(frame);
    }
    case "addLight":
      addSessionLight(state.session, command.source);
      return resumeNext(frame);
    case "removeLight":
      removeSessionLight(state.session, command);
      return resumeNext(frame);
    case "setWeather": {
      const weather = normalizeWeatherParams({ kind: command.weather, intensity: command.intensity });
      ensureM2Runtime(state.session).screen.weather = weatherToRuntimeString(weather);
      return pause("setWeather", {
        kind: "setWeather",
        weather: weather.kind,
        intensity: weather.intensity,
        transitionMs: Math.max(0, Math.round(command.transitionMs ?? 0)),
      });
    }
    case "showAnimation":
      return pause("showAnimation", {
        kind: "showAnimation",
        target: command.target,
        animationId: command.animationId,
        wait: command.wait === true,
      });
    case "showEmote":
      return pause("showEmote", {
        kind: "showEmote",
        target: command.target,
        emote: command.emote,
        durationMs: clampEmoteDurationMs(command.durationMs),
      });
    case "floatingText":
      if (!command.text.trim()) return resumeNext(frame);
      return pause("floatingText", {
        kind: "floatingText",
        text: command.text.trim(),
        target: command.target,
        tone: command.tone ?? "info",
        durationMs: clampFloatingTextDurationMs(command.durationMs),
        wait: command.wait === true,
      });
    case "setStringVariable": {
      const id = command.stringVariableId.trim();
      if (id) {
        state.session.stringVariables ??= {};
        if (command.op === "clear") {
          state.session.stringVariables[id] = "";
        } else if (command.op === "+=") {
          const prev = state.session.stringVariables[id] ?? "";
          state.session.stringVariables[id] = (prev + (command.value ?? "")).slice(0, 10_000);
        } else {
          state.session.stringVariables[id] = String(command.value ?? "").slice(0, 10_000);
        }
      }
      return resumeNext(frame);
    }
    case "inputText":
      return pause("inputText", {
        kind: "inputText",
        stringVariableId: command.stringVariableId.trim(),
        prompt: command.prompt ?? "내용을 입력하세요",
        placeholder: command.placeholder ?? "",
        defaultValue: command.defaultValue ?? (command.stringVariableId ? (state.session.stringVariables?.[command.stringVariableId] ?? "") : ""),
        maxLength: clampInputTextMaxLength(command.maxLength),
        allowCancel: command.allowCancel !== false,
      });
    case "readDocument":
      return pause("readDocument", {
        kind: "readDocument",
        title: command.title,
        subtitle: command.subtitle,
        style: command.style ?? "parchment",
        pages: command.pages.length > 0 ? command.pages : [""],
      });
    case "actionGauge":
      return pause("actionGauge", {
        kind: "actionGauge",
        label: command.label || "진행 중...",
        durationMs: clampActionGaugeDurationMs(command.durationMs),
        style: command.style ?? "gather",
        allowCancel: command.allowCancel !== false,
      });
    case "locationBanner":
      if (!command.title.trim()) return resumeNext(frame);
      return pause("locationBanner", {
        kind: "locationBanner",
        title: command.title.trim(),
        eyebrow: command.eyebrow,
        subtitle: command.subtitle,
        theme: command.theme ?? "classic",
        durationMs: clampLocationBannerDurationMs(command.durationMs),
        wait: command.wait === true,
      });
    case "speechBubble":
      if (!command.text.trim()) return resumeNext(frame);
      return pause("speechBubble", {
        kind: "speechBubble",
        text: command.text.trim(),
        target: command.target,
        mood: command.mood ?? "normal",
        durationMs: clampSpeechBubbleDurationMs(command.durationMs),
        wait: command.wait === true,
      });
    case "pushPullObject":
      return pause("pushPullObject", {
        kind: "pushPullObject",
        targetEventId: command.targetEventId ?? "",
        mode: command.mode ?? "push",
        direction: command.direction ?? "fromPlayer",
        steps: clampPushPullSteps(command.steps),
        speed: clampPushPullSpeed(command.speed),
        passabilityCheck: command.passabilityCheck !== false,
        successSwitchId: command.successSwitchId,
        goalX: command.goalX,
        goalY: command.goalY,
        goalSwitchId: command.goalSwitchId,
        wait: command.wait !== false,
      });
    case "impactFrame": {
      const preset = command.preset ?? "hit";
      return pause("impactFrame", {
        kind: "impactFrame",
        preset,
        hitstopMs: clampImpactHitstopMs(command.hitstopMs, preset),
        flashColor: command.flashColor ?? IMPACT_PRESET_DEFAULTS[preset].flashColor,
        shakeIntensity: clampImpactShakeIntensity(command.shakeIntensity, preset),
        durationMs: clampImpactDurationMs(command.durationMs, preset),
        wait: command.wait !== false,
      });
    }
    case "inspectHotspot":
      if (command.hotspots.length === 0) return resumeNext(frame);
      return pause("inspectHotspot", {
        kind: "inspectHotspot",
        title: command.title || "현장 조사",
        subtitle: command.subtitle,
        hotspots: command.hotspots,
        allowCancel: command.allowCancel !== false,
      });
    case "combinationLock": {
      const mode = command.mode ?? "digits";
      return pause("combinationLock", {
        kind: "combinationLock",
        prompt: command.prompt ?? "자물쇠 암호를 맞추세요",
        mode,
        answer: normalizeLockAnswer(command.answer, mode),
        allowCancel: command.allowCancel !== false,
      });
    }
    case "characterLeap":
      return pause("characterLeap", {
        kind: "characterLeap",
        target: command.target,
        dx: clampLeapOffset(command.dx),
        dy: clampLeapOffset(command.dy),
        heightPx: clampLeapHeightPx(command.heightPx),
        durationMs: clampLeapDurationMs(command.durationMs),
        passabilityCheck: command.passabilityCheck !== false,
        dustEffect: command.dustEffect !== false,
        wait: command.wait !== false,
      });
    case "throwProjectile":
      return pause("throwProjectile", {
        kind: "throwProjectile",
        from: command.from,
        to: command.to,
        style: command.style ?? "arrow",
        arcHeightPx: clampProjectileArcPx(command.arcHeightPx),
        durationMs: clampProjectileDurationMs(command.durationMs),
        hitSwitchId: command.hitSwitchId,
        wait: command.wait !== false,
      });
    case "toastNotification": {
      if (command.grantItemId?.trim()) {
        const itemId = command.grantItemId.trim();
        const delta = Math.max(1, Math.trunc(command.grantCount ?? 1));
        state.session.inventory[itemId] = (state.session.inventory[itemId] ?? 0) + delta;
      }
      if (typeof command.grantGold === "number" && Number.isFinite(command.grantGold) && command.grantGold !== 0) {
        state.session.gold = Math.max(0, state.session.gold + Math.trunc(command.grantGold));
      }
      if (!command.title.trim()) return resumeNext(frame);
      return pause("toastNotification", {
        kind: "toastNotification",
        title: command.title.trim(),
        subtitle: command.subtitle,
        tone: command.tone ?? "item",
        durationMs: clampToastDurationMs(command.durationMs),
        wait: command.wait === true,
      });
    }
    case "bossIntroCard":
      if (!command.title.trim()) return resumeNext(frame);
      return pause("bossIntroCard", {
        kind: "bossIntroCard",
        title: command.title.trim(),
        epithet: command.epithet,
        subtitle: command.subtitle,
        theme: command.theme ?? "boss",
        durationMs: clampBossIntroDurationMs(command.durationMs),
        wait: command.wait !== false,
      });
    case "radialChoiceWheel":
      return pause("radialChoiceWheel", {
        kind: "radialChoiceWheel",
        prompt: command.prompt,
        upLabel: command.upLabel || "살피기",
        rightLabel: command.rightLabel || "사용",
        downLabel: command.downLabel,
        leftLabel: command.leftLabel,
        allowCancel: command.allowCancel !== false,
      });
    case "scrollingText":
      if (!command.body.trim()) return resumeNext(frame);
      return pause("scrollingText", {
        kind: "scrollingText",
        heading: command.heading,
        body: command.body,
        backdrop: command.backdrop ?? "dim",
        speedPxPerSec: clampScrollSpeed(command.speedPxPerSec),
        skippable: command.skippable !== false,
      });
    case "visionCone":
      return pause("visionCone", {
        kind: "visionCone",
        targetEventId: command.targetEventId ?? "",
        mode: command.mode ?? "enable",
        rangeTiles: clampVisionRange(command.rangeTiles),
        angleDeg: clampVisionAngle(command.angleDeg),
        color: command.color ?? "amber",
        detectedSwitchId: command.detectedSwitchId,
      });
    case "crisisCountdown":
      return pause("crisisCountdown", {
        kind: "crisisCountdown",
        mode: command.mode ?? "start",
        label: command.label ?? "제한 시간",
        durationSec: clampCrisisDurationSec(command.durationSec),
        style: command.style ?? "danger",
        expireSwitchId: command.expireSwitchId,
      });
    case "playMovie":
      return pause("playMovie", {
        kind: "playMovie",
        resourceId: command.resourceId,
        wait: command.wait !== false,
        skippable: command.skippable !== false,
      });
    case "setFlag":
      state.session.flags[command.flag] = command.value;
      return resumeNext(frame);
    case "setSelfSwitch": {
      // A first-time dialogue writes its receipt after the text, only when it was played.
      if (command.skipDuringFastForward && state.fastForwardLabel !== undefined) return resumeNext(frame);
      const eventId = state.currentEventId;
      if (eventId) {
        state.session.selfSwitches ??= {};
        state.session.selfSwitches[eventId] ??= {};
        state.session.selfSwitches[eventId][command.key] = command.value;
      }
      return resumeNext(frame);
    }
    case "m2Command":
      return executeM2Command(state, frame, command);
    case "setDifficulty":
      if (state.project) setSessionDifficulty(state.project.system, state.session, command.difficultyId);
      return resumeNext(frame);
    case "storeParty": {
      const saved = storePartySet(state.session as PlaySession, command.partySetId, command, state.project);
      state.session.flags.storePartySuccess = saved;
      // A subsequent recall could otherwise load an older snapshot for this slot.
      return saved ? resumeNext(frame) : { kind: "done" };
    }
    case "recallParty": {
      if (!state.project) return resumeNext(frame);
      const recalled = recallPartySet(state.project, state.session as PlaySession, command.partySetId);
      state.session.flags.recallPartySuccess = recalled.ok;
      if (!recalled.ok) return resumeNext(frame);
      syncPartyFollowers(state.project, state.session as PlaySession);
      // 자리 이동은 transfer 가 소유한다 — 같은 맵이어도 플레이어 스프라이트를 옮기는 길은 이것뿐이다.
      if (!recalled.moved) return resumeNext(frame);
      return pause("transfer", { kind: "transfer", mapId: recalled.set.mapId, x: recalled.set.x, y: recalled.set.y });
    }
    case "removeMonster": {
      const result = state.project ? removeMonster(state.project, state.session as PlaySession, command.instanceId) : { ok: false };
      state.session.flags.removeMonsterSuccess = result.ok;
      return resumeNext(frame);
    }
    case "tradeMonster": {
      const result = state.project ? tradeMonster(state.project, state.session as PlaySession, command) : { ok: false };
      state.session.flags.tradeMonsterSuccess = result.ok;
      return resumeNext(frame);
    }
    case "fuseMonsters": {
      const result = state.project
        ? fuseMonsters(state.project, state.session as PlaySession, command.instanceIdA, command.instanceIdB)
        : { ok: false };
      state.session.flags.fuseMonstersSuccess = result.ok;
      return resumeNext(frame);
    }
    case "script":
      return executeScriptCommand(state, frame, command, executeCommand);
    case "pluginCommand":
      return executePluginCommand(state, frame, command, executeCommand);
    default:
      console.warn("[interpreter] 알 수 없는 command kind, 이벤트 중단");
      return { kind: "done" };
  }
}

const SCREEN_COLOR_RGB: Record<string, { red: number; green: number; blue: number }> = {
  white: { red: 255, green: 255, blue: 255 },
  red: { red: 255, green: 0, blue: 0 },
  green: { red: 0, green: 255, blue: 0 },
  blue: { red: 0, green: 0, blue: 255 },
  yellow: { red: 255, green: 255, blue: 0 },
  purple: { red: 180, green: 0, blue: 255 },
  black: { red: 0, green: 0, blue: 0 },
  neutral: { red: 200, green: 200, blue: 200 },
  // 회상 색조. 조수가 value:"sepia" 를 쓰는데(2026-09-27 조수 시험) 모르는 이름은 흰색 45% 로 떨어져
  // 화면이 하얗게 바랬다 — 가장 흔한 회상 표현이라 이름으로 받는다.
  sepia: { red: 160, green: 115, blue: 60 },
};

// 이름으로 지원하는 화면 색인가. 에디터가 "이 값을 알아볼 수 있는가"를 런타임과
// 같은 목록으로 판단하려면 필요하다(screenColorToRgb 는 모를 경우 조용하게 흰색으로 돌린다).
export function isScreenColorName(color: string): boolean {
  return Object.hasOwn(SCREEN_COLOR_RGB, color);
}

// 화면 효과 색상 문자열(white/red/.../neutral 또는 #rrggbb)을 RGB 로 변환한다.
export function screenColorToRgb(color: string): { red: number; green: number; blue: number } {
  const named = SCREEN_COLOR_RGB[color];
  if (named) return named;
  const hexMatch = color.match(/^#?([0-9a-f]{6})$/i);
  if (hexMatch) {
    const value = parseInt(hexMatch[1] ?? "", 16);
    return { red: (value >> 16) & 255, green: (value >> 8) & 255, blue: value & 255 };
  }
  return SCREEN_COLOR_RGB.white;
}

// 화면 효과 지속시간을 안전한 범위(50ms~5000ms)로 묶는다.
export function clampMs(ms: number): number {
  if (!Number.isFinite(ms) || ms <= 0) return 300;
  return Math.max(50, Math.min(5000, Math.round(ms)));
}

function scrollDirection(value: string): "down" | "left" | "right" | "up" {
  switch (value) {
    case "left":
    case "right":
    case "up":
    case "down":
      return value;
    default:
      return "down";
  }
}

function scrollDurationMs(fields: M2CommandFields): number {
  const explicit = hasM2Field(fields, "durationMs") ? fieldNumber(fields, "durationMs", 0) : hasM2Field(fields, "duration") ? fieldNumber(fields, "duration", 0) : 0;
  if (explicit > 0) return clampMs(explicit);
  const distance = Math.max(0, hasM2Field(fields, "distance") ? fieldNumber(fields, "distance", 0) : hasM2Field(fields, "value") ? fieldNumber(fields, "value", 0) : 0);
  const speed = Math.max(1, Math.min(6, fieldNumber(fields, "speed", 4)));
  return clampMs(distance * (700 - speed * 80));
}

function cameraControlStep(
  fields: M2CommandFields,
  currentEventId: string | undefined
): Extract<StepResult, { kind: "cameraControl" }> {
  const mode = cameraControlMode(fieldString(fields, "mode", "panTo"));
  return {
    kind: "cameraControl",
    mode,
    target: cameraTarget(fields, currentEventId, mode),
    durationMs: cameraDurationMs(hasM2Field(fields, "durationMs") ? fieldNumber(fields, "durationMs", 300) : hasM2Field(fields, "duration") ? fieldNumber(fields, "duration", 300) : 300),
    wait: fieldBoolean(fields, "wait", true),
    returnToPlayer: mode === "return" || (hasM2Field(fields, "return") ? fieldBoolean(fields, "return", false) : false),
    offsetX: optionalNumberField(fields, "offsetX"),
    offsetY: optionalNumberField(fields, "offsetY"),
    zoom: optionalNumberField(fields, "zoom"),
    ...(normalizeEasing(fields.easing) ? { easing: normalizeEasing(fields.easing) } : {}),
  };
}

function cameraControlMode(value: string): Extract<StepResult, { kind: "cameraControl" }>["mode"] {
  switch (value) {
    case "follow":
      return "follow";
    case "lock":
    case "fixed":
      return "fixed";
    case "return":
    case "restore":
    case "followPlayer":
      return "return";
    case "panTo":
    case "pan":
    case "zoom":
    default:
      return "pan";
  }
}

function cameraTarget(
  fields: M2CommandFields,
  currentEventId: string | undefined,
  mode: Extract<StepResult, { kind: "cameraControl" }>["mode"]
): RuntimeCameraTarget {
  if (mode === "return") return { kind: "player" };
  const target = hasM2Field(fields, "target") ? fieldString(fields, "target", "player") : "player";
  const x = hasM2Field(fields, "x") ? fieldNumber(fields, "x", 0) : 0;
  const y = hasM2Field(fields, "y") ? fieldNumber(fields, "y", 0) : 0;
  if (usesCoordinateTarget(fields, target, mode, x, y)) return { kind: "position", x, y };
  const eventId = explicitCameraEventId(fields, target, currentEventId);
  if (eventId) return { kind: "event", eventId };
  return { kind: "player" };
}

function usesCoordinateTarget(
  fields: M2CommandFields,
  target: string,
  mode: Extract<StepResult, { kind: "cameraControl" }>["mode"],
  x: number,
  y: number
): boolean {
  if (target === "screen" || target === "position" || target === "fixed") return true;
  return mode === "pan" && (x !== 0 || y !== 0) && !hasM2Field(fields, "targetEventId") && !hasM2Field(fields, "eventId");
}

function explicitCameraEventId(
  fields: M2CommandFields,
  target: string,
  currentEventId: string | undefined
): string {
  const fieldEventId = hasM2Field(fields, "targetEventId") ? fieldString(fields, "targetEventId", "") : hasM2Field(fields, "eventId") ? fieldString(fields, "eventId", "") : "";
  if (fieldEventId) return fieldEventId;
  if (target === "this-event") return currentEventId ?? "";
  if (target.startsWith("event:")) return target.slice("event:".length);
  if (target && target !== "player" && target !== "screen" && target !== "position" && target !== "fixed") return target;
  return "";
}

function cameraDurationMs(value: number): number {
  if (!Number.isFinite(value) || value <= 0) return 0;
  return Math.min(60_000, Math.round(value));
}

function optionalNumberField(fields: M2CommandFields, key: string): number | undefined {
  return hasM2Field(fields, key) ? fieldNumber(fields, key, 0) : undefined;
}

function shouldWaitForPicture(fields: M2CommandFields): boolean {
  return fieldBoolean(fields, "waitForPicture", fieldBoolean(fields, "wait", false));
}

function spawnEventId(fields: M2CommandFields): string {
  const templateEventId = fieldString(fields, "templateEventId", fieldString(fields, "prefabId", ""));
  return fieldString(fields, "eventId", templateEventId ? `${templateEventId}_spawn` : "spawned-event");
}

function hasM2Field(fields: M2CommandFields, key: string): boolean {
  return Object.prototype.hasOwnProperty.call(fields, key) && fields[key] !== undefined;
}
function resolveOpenChestId(state: InterpreterState): string {
  const event = resolveCurrentGameEvent(state);
  const mapId = state.session.currentMapId;
  if (event) {
    const x = Math.trunc(Number(event.x) || 0);
    const y = Math.trunc(Number(event.y) || 0);
    return `chest_${mapId}_${x}_${y}`;
  }
  return `chest_${mapId}_0_0`;
}

/**
 * `insideLocation` 조건이 읽는 명명 로케이션 기하. 항상 **세션의 현재 맵**이 원처다 —
 * 조건은 맵 경계를 넘지 않으므로 맵 복사본은 자기 로케이션을 보게 된다.
 * 프로젝트를 부채로 돌리는 잡트리(단위 테스트 등)에서는 해석 불가 = 거짓이다.
 */
function locationEvalContext(state: InterpreterState): ConditionEvalContext {
  const positions = state.eventPositions;
  const map = state.project?.maps[state.session.currentMapId];
  const blocksSight = cachedSightBlocker(state.project, map);
  return {
    map,
    ...(blocksSight ? { blocksSight } : {}),
    ...(map ? { mapEvents: () => map.events } : {}),
    ...partySkillContext(state.project, state.session),
    // 걷는 NPC 의 실시간 칸은 장면 eventPositions 에 있다(eventSeesPlayer 가 읽는다).
    ...(positions ? { eventPosition: (eventId: string) => positions[eventId] } : {}),
  };
}

/** 조건 트리가 host 의 characterId 를 읽는가(호감도·관계). evalCondition 의 hostSocial 사용처와 맞춘다. */
function conditionReadsSocialHost(condition: Condition | undefined): boolean {
  if (!condition) return false;
  switch (condition.kind) {
    case "friendshipAtLeast":
    case "relationshipAtLeast":
      return true;
    case "all":
    case "any":
      return condition.conditions.some(conditionReadsSocialHost);
    case "not":
      return conditionReadsSocialHost(condition.condition);
    default:
      return false;
  }
}

function resolveSocialHost(state: InterpreterState): SocialHost | undefined {
  const eventId = state.currentEventId;
  if (!eventId || !state.project) return eventId ? { id: eventId } : undefined;
  for (const map of Object.values(state.project.maps)) {
    const event = map.events.find((entry) => entry.id === eventId);
    if (event) return { id: event.id, characterId: event.characterId };
  }
  // Spawned/runtime-only ids: no characterId available.
  return { id: eventId };
}

function resolveCurrentGameEvent(state: InterpreterState): GameEvent | undefined {
  const eventId = state.currentEventId;
  if (!eventId || !state.project) return undefined;
  for (const map of Object.values(state.project.maps)) {
    const event = map.events.find((entry) => entry.id === eventId);
    if (event) return event;
  }
  return undefined;
}

function resolveSwitchValue(session: { switches: Record<string, boolean>; variables: Record<string, number> }, switchId: string, value: SwitchValue): boolean {
  if (typeof value === "boolean") return value;
  if (value === "toggle") return !getSwitch(session as any, switchId);
  return (session.variables[value.id] ?? 0) !== 0;
}

/**
 * 화자 칸에 남은 이동 대상 토큰(「@player」·「player」)을 주인공 이름으로 — 조수 컷신이 말하는 사람을 이동 대상 id 로 적어
 * 공포 저택 오프닝 이름표에 「@player」가 그대로 떴다(2026-10-25 판정 J11). 주인공 = 파티 맨 앞 배우.
 */
function resolveSpeakerToken(state: { readonly session: { readonly partyActorIds: readonly string[]; readonly actorNames?: Readonly<Record<string, string>> }; readonly project?: { readonly database: { readonly actors: readonly { readonly id: string; readonly name: string }[] } } }, speaker: string | undefined): string | undefined {
  const raw = speaker?.trim();
  if (!raw || !/^@?(player|hero)$/iu.test(raw)) return speaker;
  const leaderId = state.session.partyActorIds[0];
  const actor = leaderId ? state.project?.database.actors.find((entry) => entry.id === leaderId) : undefined;
  return (leaderId && state.session.actorNames?.[leaderId]) || actor?.name || undefined;
}
