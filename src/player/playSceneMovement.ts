import { reliefClimbAt } from "@/project/relief/walk";
import { getSessionPluginHost } from "@/player/plugins/pluginHost";
import { spriteReliefStepMotion } from "@/player/playSceneRelief";
import { IDENTITY_RELIEF_STEP_MOTION, type ReliefStepMotion } from "@/project/relief/screen";
import { updateFieldEnemyClashes } from "@/player/playSceneFieldEnemyClash";
import { cancelPointerRoute, consumePendingTapAction } from "@/player/playScenePointerMove";
import { showBattleAdmissionError } from "@/player/playSceneOverlays";
import { transitBlocksCell, tryBoardTransit } from "@/player/playSceneTransit";
import { heldInputSnapshot, installHeldKeyTracker } from "@/player/heldKeyTracker";
import { applyFieldStepStates } from "@/project/stateFieldSteps";
import { mapTileSize } from "@/project/tileGeometry";
import { difficultyRate } from "@/project/difficulty";
import { updateDetectionEncounters } from "./npcDetectionEncounter";
import { BattleAdmissionError } from "@/project/battleAdmission";
import { runTroopAfterBattle } from "@/player/troopAfterBattleRunner";
import { advanceFurniturePush, beginFurniturePush, clearFurniturePush, furniturePushFrames } from './furniturePushAnimation';
import { advancePursuitDoors, currentHidingInteraction, isPlayerHiding, pushObject, toggleHiding } from "./horrorRuntime";
import { refreshRuntimeEntities } from "./playSceneMapRuntime";
import { conditionWaitScenes } from "@/player/runtimeConditionWait";
import { canMoveFootprint, inBounds, isPassable, ledgeDirectionAt } from "@/project/collision";
import { qaGodModeForScene, qaNoclipForScene, qaNoEncountersForScene } from "@/player/qaRuntimeControls";
import { slideAfterStep, slideRuleAt } from "@/project/slideTiles";
import { findActionableEventAt, findActionEventAcrossCounter, hasActionableBehavior, isTalkableAcrossCounter } from "@/player/counterActionTarget";
import { objectClusterAt } from "@/project/objectFootprint";
import { loopStepTarget, wrapLoopPosition } from "@/project/mapLoop";
// 경로 세팅은 잎 모듈에 있다(가벼운 소비자가 이 파일 전체를 끌어오지 않도록) — 기존
// 임포트 경로를 깨지 않기 위해 여기서 다시 내보낸다.
export { startPlayerRoute } from "@/player/playerRouteState";
import { yieldPlayerRouteToEvents } from "@/player/playerRouteState";
import { expandApproach, turnTowardDir } from "@/player/playSceneApproach";
import { PLAYER_MOVE_TARGET } from "@/project/moveRouteTarget";
import { footprintBounds, nearestCellInRect, passageBounds } from "@/project/footprint";
import { moverVisualShift, playerVisualShift, rectsTouchVisually } from "@/player/chaseContact";
import { playerPassageRect, resolvePlayerBody, type PlayerBody } from "@/project/playerFootprint";
import { isSpatialPlacementBlocking } from "@/project/spatialOccupancy";
import { isActionCombatMap, resolveActionCombatConfig } from "@/project/actionCombat";
import { playSoundEffect, syncHeldLoop } from "@/player/audio";
import { store } from "@/project/store";
import type { MoveCommand } from "@/project/types";
import { characterSpriteY, footprintSpriteX, updateCharacterDepth } from "@/player/characterDepth";
import { fallHop, jumpHop } from "@/player/characterHop";
import { applyHopFrame, finishHop, PLAYER_SHADOW_KEY } from "@/player/characterHopRuntime";
import { applyFacing } from "@/player/playSceneAutonomousCommands";
import { facingForDelta } from "@/player/playSceneAutonomousRouteDirection";
import { setNpcIdleFrame } from "@/player/playSceneAutonomousSprites";
import type { AutonomousNpcSprite } from "@/player/playSceneAutonomousTypes";
import type { Dir, InputState } from "@/player/input";
import { facingForStep, resolveDiagonalStep } from "@/player/input";
import { assertNever, type PlayerRouteState, type PlaySceneContext } from "@/player/playSceneTypes";
import { findBlockingEventOverlappingRect,
findRuntimeEventAtInMap,
setRuntimeEventPositionDirection, } from "@/project/runtimeEventState"
import { runtimeEventViewById, runtimeEventViewsForMap, type RuntimeEventView } from "@/project/runtimeEventState"
import type { EventAnimationType, Trigger } from "@/project/types";
import { nextSessionRandom } from "@/project/session";
import { isCutsceneInputLocked } from "@/player/cutsceneControl";
import { flushPendingAutosave } from "@/player/autosave";
import { anchorSceneFormation, recordFollowerPlayerStep } from "@/project/followers";
import { beginFollowerStep } from "@/player/playSceneFollowers";
import { placePlayerOnCurrentMap } from "@/player/playSceneMapCommands";
import { updateAmbientFlyers } from "@/player/playSceneAmbientFlyers";
import { updateFollowerSpriteMotion } from "@/player/playSceneFollowers";
import { applyWalkCareTicks } from "@/project/monsterCare";
import { applyGen1FieldPoisonStep, monsterBattlePartyOf } from "@/project/monsterCollection";
import { syncFollowerSprites } from "@/player/playSceneFollowers";
import { eligibleEncounterEntries, pickEncounterForMap } from "@/player/encounters";
import { grantEscapeGrace, repelBlocksWildLevel, repelExpiredMessage, tickEncounterGuard, troopWildLevel } from "@/project/encounterGuard";
import { terrainRecordAt } from "@/project/terrainAt";
import { playFootstep } from "@/player/footsteps";
import { applyTerrainWalkDamage, scaledEncounterRate } from "@/project/terrainStep";
import { firesOnPlayerCollision, PLAYER_COLLISION_TRIGGER_KINDS } from "@/project/eventTouchRules";
import { doorWalkInActive, isDoorstepPadInScene, tryEnterDoor, updateDoorEntryGuard } from "@/player/playSceneDoorEntry";
import type { RuntimeDomOverlay } from "@/player/runtimeDom";
import type { FarmInteractionResult } from "@/player/farming";
import { farmIntentForHand, interactWithFarmPlot, farmIgnoreMessage } from "@/player/farming";
import { showFarmFeedbackMessage } from "@/player/playSceneZoneFeedback";
import { fireLocationTransitionTriggers } from "@/player/playSceneLocationTransitions";
import { interactWithLifeField } from "@/player/lifeFieldInteraction";
import { diagnosticObserved, publishDiagnostic } from "@/util/diagnosticObserver";
import { tryChestInteraction } from "@/player/playSceneChest";
import { canExamineFrom, pickNearbyActionTarget } from "@/player/nearbyActionTarget";
import { objectiveMarkerIds } from "@/player/playSceneFieldStaging";
import { interactionPromptLabel } from "@/player/zoneFeedback";
import {
  canAimDuringActionStartup,
  canRollCancelActionCommitment,
  isActionPlayerMovementLocked,
  shouldKeepActionCombatLiveDuringMenu,
  tryActionCombatSwing,
  tryActionSkillCast,
  updateActionSkillCharge,
} from "@/player/playSceneActionCombat";
import { isFogGateBlockingTransferEvent } from "@/player/soulslikeLoop";
import { applyBattleDefeat } from "@/player/playSceneDefeat";
import {
  clearLedgeGroundShadow,
  isMudCell,
  isTallGrassCell,
  spawnLedgeLandingDust,
  spawnMudSplash,
  spawnTallGrassRustle,
  syncLedgeGroundShadow,
} from "@/player/playSceneMonsterPolish";
import {
  canPushStrengthBoulder,
  canStepWhileSurfing,
  checkStrengthBoulderPitSnap,
  onPlayerStepLandedSurfSync,
  tryInteractFieldHm,
} from "@/player/playSceneFieldHm";
import { boardedVehicleId, vehicleCanEnter, vehicleSpeedFactor } from "@/project/vehicles";
import { isWorldPaceMap, WORLD_MAP_STEP_FRAMES } from "@/project/worldMapPace";
import { tryBoardVehicle, tryGetOffVehicle } from "@/player/playSceneVehicles";
import { applySideViewLanding, isSideViewMap, planSideViewTick, resolveSideViewSettings, sideViewGridFor, sideViewStateFor } from "@/player/sideViewPhysics";
import { playProjectSeCue } from "@/player/seCuePlayback";
import { applyPlayerHopAutoPose, hasActivePlayerAutoPose, restorePlayerBasePose, syncPlayerAutoPose } from "@/player/playerAutoPose";
import { syncCharacterLocomotion } from "@/player/characterLocomotion";
import { subtileActionCandidateCells } from "@/battle/action/subtilePhysics";
import { tickPlayerSubtileMovement, type SubtileTickCallbacks } from "@/player/playSceneSubtile";
import { isSubtileFreeWalkActive, readSceneSubtilePosition } from "@/player/subtileState";

type ActionEventSceneContext = Pick<
  PlaySceneContext,
  | "autonomousNPCs"
  | "eventPositions"
  | "facing"
  | "lastActionTargetKey"
  | "map"
  | "runEvent"
  | "running"
  | "session"
  | "tileX"
  | "tileY"
> & {
  readonly eventSprites: { get(eventId: string): AutonomousNpcSprite | undefined };
  readonly runtimeDom?: RuntimeDomOverlay;
  refreshRuntimeSurfaces?(): void;
  syncRuntimeState?(): void;
};

/**
 * 주인공 이동의 논리 프레임. RPG Maker 는 걸음을 시간이 아니라 프레임으로 가른다(MV: 2^speed/256
 * 타일/프레임, 60fps 고정). Phaser 는 디스플레이 주사율로 update 를 부르므로 deltaMs 를 이 틱으로 바꿔
 * 그 틱마다 RM 의 한 프레임을 돌린다.
 */
export const LOGIC_TICK_MS = 1000 / 60;

/**
 * 이번 update 에서 돌릴 논리 틱 수. 잔여를 이월하고 반올림하므로 60Hz 지터(16.2/17.1ms)에서도 프레임당
 * 정확히 1틱이고, 120Hz 는 0·1 교대, 30fps 는 2틱 — 어느 주사율에서도 1초 = 60틱이다.
 * (반올림 이월의 성질: 누적 틱 수 = round(누적 시간 / 틱) — 프레임 분할과 무관.)
 */
export function takeLogicTicks(scene: Pick<PlaySceneContext, "logicTickAccumulatorMs">, deltaMs: number): number {
  const accumulated = scene.logicTickAccumulatorMs + Math.max(0, deltaMs);
  const ticks = Math.round(accumulated / LOGIC_TICK_MS);
  scene.logicTickAccumulatorMs = accumulated - ticks * LOGIC_TICK_MS;
  return ticks;
}

export function updatePlayScene(scene: PlaySceneContext, deltaMs: number): void {
  if (isRuntimeMenuOpen(scene)) {
    scene.input_.resetEdges();
    // 메뉴가 열린 동안 누른 방향키가 닫히는 순간 유령 걸음이 되지 않게 탭 래치를 비운다.
    scene.input_.clearDirectionTaps();
    // 소울라이크 noCombatPause: 교전 중 ESC 메뉴를 열어도 보스·적·투사체 시간은 멈추지 않는다(포션 시간정지 치즈 차단).
    if (shouldKeepActionCombatLiveDuringMenu(scene)) {
      scene.updateAutonomousNPCs(deltaMs);
      scene.updateFieldSpawns(deltaMs);
      scene.updateActionCombat?.(deltaMs);
    }
    scene.syncRuntimeState();
    return;
  }
  // 전투 승리 자동 저장은 그 전투를 연 이벤트가 끝난 뒤 첫 필드 프레임에 굽는다(autosave.ts).
  if (!scene.running && !isCutsceneInputLocked(scene.session)) flushPendingAutosave(store.getCurrent(), scene.session);
  updateDetectionEncounters(scene, deltaMs);
  const world = { project: store.getCurrent(), map: scene.map, session: scene.session, positions: scene.eventPositions };
  if (!scene.running && advancePursuitDoors(world, deltaMs)) refreshRuntimeEntities(scene);
  const hidingNow = isPlayerHiding(world);
  scene.player.setVisible?.(!hidingNow);
  // 숨어 있는 동안의 고리음(심장 고동). 나오기·붙잡힘·맵 이동에서 isPlayerHiding 이 거짓이 되면 이 줄이 끈다.
  syncHeldLoop(hidingNow ? currentHidingInteraction(world)?.heldSe : undefined, world.project);
  scene.session.playTimeSeconds += deltaMs / 1000;
  // 방향 조건(주인공이 보는 쪽)은 세션만 본다 — 씬의 facing 을 매 프레임 적어 둔다.
  if (scene.session.playerFacing !== scene.facing) scene.session.playerFacing = scene.facing;
  // Key Poll(미니게임) — 이벤트가 도는 중에도 지금 눌린 키를 세션에 비춘다(세이브 안 함).
  installHeldKeyTracker();
  scene.session.heldInput = heldInputSnapshot();
  const ticks = takeLogicTicks(scene, deltaMs);
  // 틱이 없는 프레임(고주사율)에서는 입력을 읽지 않는다 — 엣지와 탭이 다음 틱 프레임으로 살아서 간다.
  if (ticks > 0) {
    const pushingAtFrameStart = furniturePushFrames(scene) !== undefined;
    // 사람·물건을 탭해 곁까지 걸어왔으면 이번 프레임에 말을 건다 — 입력을 읽기 전에 확인 엣지를 넣는다
    // (프레임 끝 resetEdges 가 소비 안 된 엣지를 지우므로 읽은 뒤에 넣으면 사라진다).
    if (!scene.running && !isCutsceneInputLocked(scene.session)) consumePendingTapAction(scene);
    const input = scene.input_.update();
    const cutsceneInputLocked = isCutsceneInputLocked(scene.session);
    for (let tick = 0; tick < ticks; tick += 1) tickPlayerMovement(scene, input, cutsceneInputLocked);
    // 액션 전투 맵에서는 확인 키 하나가 조사와 공격을 겸한다 — 정면에 조사 대상이
    // 있으면 대화가 우선하고, 없을 때만 스윙한다(적대 리뷰 10: Space 만 공격이고
    // Z 는 조사로 남아 결정 키가 둘로 쪼개져 있었다).
    let interacted = false;
    const airborne = scene.playerHop !== null;
    const canActionNow = !scene.moving || isSubtileFreeWalkActive(scene);
    if (!pushingAtFrameStart && !cutsceneInputLocked && input.actionPressed && canActionNow && !airborne) {
      // 탄 채로는 확인 키가 내리기뿐이다(RM 관례). 걷는 중에는 정면의 탈것이 조사보다 먼저다.
      interacted = boardedVehicleId(scene.session)
        ? (tryGetOffVehicle(scene), true)
        : tryBoardVehicle(scene) || handleAction(scene, event => {
            scene.moving = false;
            return tryStartFurniturePush(scene, event);
          });
      if (interacted) scene.moving = false;
    }
    if (!cutsceneInputLocked && input.attackPressed && !interacted && !airborne) tryActionCombatSwing(scene);
    if (!cutsceneInputLocked && input.skillPressed && !airborne) tryActionSkillCast(scene);
    else if (scene.actionCombatState?.skillCharge) updateActionSkillCharge(scene, ticks * LOGIC_TICK_MS, !cutsceneInputLocked && scene.input_.isSkillHeld());
    scene.input_.resetEdges();
  }
  // 팔로워 스프라이트 보간은 논리 틱과 무관하게 매 렌더 프레임 이어진다 — 고주사율(틱 0) 프레임에서도 걸음이 끊기지 않는다.
  // 주인공 틱 **뒤에** 그린다: 주인공과 함께 연 걸음은 이번 프레임의 주인공 진행도를 그대로 쓴다(beginFollowerStep).
  updateFollowerSpriteMotion(scene, deltaMs);
  // Forced event routes must progress while the interpreter awaits completion.
  // The NPC updater keeps unrelated autonomous routes paused during dialogue.
  scene.updateAutonomousNPCs(deltaMs);
  updateFieldEnemyClashes(scene, deltaMs);
  updateAmbientFlyers(scene, deltaMs);
  if (canUpdateWaitingEvents(scene) || conditionWaitScenes.has(scene)) {
    scene.updateParallelEvents(deltaMs);
  }
  scene.updateTimers(deltaMs);
  scene.updateFieldSpawns(deltaMs);
  scene.updateActionCombat?.(deltaMs);
  if (!scene.actionCombatState) syncCharacterLocomotion(scene, deltaMs);
  scene.syncRuntimeState();
}

export function isRuntimeMenuOpen(scene: Pick<PlaySceneContext, "game">): boolean {
  const canvas = scene.game.canvas;
  const playStage = canvas.parentElement?.closest(".play-stage");
  // 메뉴뿐 아니라 엔딩/게임 오버 패널이 떠 있는 동안에도 맵 입력을 차단한다
  // (엔딩 화면 뒤에서 이동/조사로 이벤트가 재실행되는 것을 막는다).
  const root = playStage ?? canvas.ownerDocument;
  return root.querySelector("[data-testid='main-menu'], [data-testid='world-atlas'], [data-testid='ending-screen'], [data-testid='game-over-screen']") !== null;
}

function canUpdateWaitingEvents(scene: PlaySceneContext): boolean {
  return !scene.running || scene.session.messageWindowSettings?.allowEventMovementDuringWait === true;
}

// 대시 배속(RM2K3 관례: 걷기 대비 약 1.8배). 160ms 걸음(10프레임)은 대시에서 5프레임이 된다 —
// RM 의 「대시 = 속도 한 단계 위 = 2배」와 같다. 다리 애니메이션 주기는 20Hz 진동(50ms) 대신
// 실제 보폭과 맞물리는 72ms(1.25배)로 조율해 얼음판 위 다리 떨림 현상을 없앤다.
const DASH_SPEED_FACTOR = 1.8;
const DASH_WALK_CADENCE_FACTOR = 1.25;
const ACTION_COMBAT_JOG_FACTOR = 1.18;
const MUD_SPEED_FACTOR = 0.75;
const WALK_FRAME_MS = 90;
/** dx/dy 를 안 준 점프의 거리. NPC 의 DEFAULT_JUMP_DISTANCE 와 같은 2 칸이다. */
const PLAYER_JUMP_DISTANCE = 2;

const pendingPushEvents = new WeakMap<
  PlaySceneContext,
  { readonly event: RuntimeEventView; readonly toX: number; readonly toY: number }
>();
const rustledStepCount = new WeakMap<PlaySceneContext, number>();

/** 지속 시간(ms)을 논리 프레임 수로. 걸음·점프·낙하 전부 이 한 곳으로 양자화한다. */
function framesForDuration(durationMs: number): number {
  return Math.max(1, Math.round(durationMs / LOGIC_TICK_MS));
}

function stepFrames(
  scene: Pick<PlaySceneContext, "actionCombatState" | "dashing" | "map" | "moveDurationMs" | "playerRoute" | "session">
    & Partial<Pick<PlaySceneContext, "movingTo" | "tileX" | "tileY">>,
  durationFactor = 1,
): number {
  const pluginSpeed = getSessionPluginHost(scene.session)?.modifyMoveSpeed(1, scene.dashing) ?? 1;
  const rollBoost = (scene.actionCombatState?.dodgeRollMs ?? 0) > 0 ? 1.55 : 1;
  const basePaceFactor = scene.dashing
    ? DASH_SPEED_FACTOR
    : scene.actionCombatState && !scene.playerRoute
      ? ACTION_COMBAT_JOG_FACTOR
      : 1;
  const targetX = scene.movingTo?.x ?? scene.tileX ?? 0;
  const targetY = scene.movingTo?.y ?? scene.tileY ?? 0;
  const mudFactor =
    !boardedVehicleId(scene.session) && isMudCell(store.getCurrent(), scene.map, targetX, targetY)
      ? MUD_SPEED_FACTOR
      : 1;
  const baseFrames = framesForDuration((scene.playerRoute?.moveDurationMs ?? scene.moveDurationMs) / (basePaceFactor * rollBoost * mudFactor) / vehicleSpeedFactor(scene.session) / pluginSpeed);
  // 프레임을 먼저 자른 뒤 두 배로 늘린다. 160ms(10프레임)가 19프레임으로 줄어들지 않게.
  const paced = isWorldPaceMap(scene.map) ? baseFrames * WORLD_MAP_STEP_FRAMES : baseFrames;
  return durationFactor === 1 ? paced : Math.max(1, Math.round(paced * durationFactor));
}

function playerReliefStepMotion(
  scene: Pick<PlaySceneContext, "map" | "movingFrom" | "movingTo" | "session">,
  footprint: PlayerBody["footprint"],
): ReliefStepMotion {
  if (boardedVehicleId(scene.session) === "airship" || isSideViewMap(scene.map)) return IDENTITY_RELIEF_STEP_MOTION;
  const footOffsetX = footprintBounds(0, 0, footprint).left + footprint.width / 2;
  return spriteReliefStepMotion(scene.map, scene.movingFrom.x, scene.movingFrom.y, scene.movingTo.x, scene.movingTo.y, footOffsetX);
}

/**
 * RPG Maker 의 Game_Player.update 한 프레임: 안 걷고 있으면 입력(또는 강제 루트)으로 걸음을 시작하고,
 * 그 다음 이번 프레임의 이동을 진행한다. 걸음이 끝나는 프레임에서는 칸 경계에 서고, 다음 걸음은
 * 다음 프레임에 그 프레임의 입력으로 시작한다 — 이어 붙이기도, 잔여 시간도 없다.
 */
const SUBTILE_CALLBACKS: SubtileTickCallbacks = {
  logicTickMs: LOGIC_TICK_MS,
  onLogicalTileEntered(scene, _fromX, _fromY, toX, toY): void {
    scene.tileX = toX;
    scene.tileY = toY;
    scene.session.x = toX;
    scene.session.y = toY;
    if (diagnosticObserved("movement")) publishDiagnostic({ category: "movement", phase: "completed", x: toX, y: toY });
    const project = store.getCurrent();
    scene.session.stepCount = (scene.session.stepCount ?? 0) + 1;
    const stepStates = applyFieldStepStates(project, scene.session);
    if (stepStates.defeated) applyBattleDefeat(scene, "상태 이상으로 쓰러졌습니다.");
    applyWalkCareTicks(project, scene.session, 1);
    applyGen1FieldPoisonStep(project, scene.session);
    applyTerrainStepDamage(scene);
    playFootstep(project, { mapId: scene.map.id, x: toX, y: toY });
    if (isMudCell(project, scene.map, toX, toY)) spawnMudSplash(scene, toX, toY);
    onPlayerStepLandedSurfSync(scene);
    fireLocationTransitionTriggers(scene);
    updatePlayerSlide(scene, project);
    fireTouchTriggers(scene);
    maybeTriggerRandomEncounter(scene);
  },
  tryStartLedgeHop(scene, body, dx, dy): boolean {
    scene.moving = false;
    return tryStartLedgeHop(scene, body, dx, dy);
  },
  tryStartFurniturePush(scene, event): boolean {
    scene.moving = false;
    return tryStartFurniturePush(scene, event);
  },
  onTouchBlockingEvent(scene, event): void {
    firePlayerTouchEvent(scene, event.event.id, event.trigger.kind);
  },
};

function tickPlayerMovement(scene: PlaySceneContext, input: InputState, cutsceneInputLocked: boolean): void {
  if (scene.session.horror?.hiding) return;
  // 체공 중에는 새 이동을 시작하지 않는다 — 공중에서 입력을 받으면 낙하가 취소된다.
  // 맵 탭으로 걷는 중에 패드·키로 방향을 넣으면 탭 경로를 그만두고 손 조작으로 넘어간다.
  if (scene.playerRoute?.pointer === true && !cutsceneInputLocked && (input.x !== 0 || input.y !== 0)) cancelPointerRoute(scene);
  if (!scene.playerHop) {
    yieldPlayerRouteToEvents(scene, cutsceneInputLocked);
    if (!scene.playerRoute && !scene.playerSlide && tickPlayerSubtileMovement(scene, input, cutsceneInputLocked, SUBTILE_CALLBACKS)) {
      return;
    }
  }
  if (!scene.moving && !scene.playerHop) {
    // 문 앞 칸에 막 나왔을 때의 보호(그 문으로 곧장 되돌아 들어가지 않기)는 칸을 떠나거나 이동 입력을 놓으면 풀린다.
    updateDoorEntryGuard(scene, input.x === 0 && input.y === 0);
    // 자유 걷기(맵 탭·QA 걷기)는 이벤트가 돌면 칸 경계에서 그만둔다 — 대사·놀래킴 동안 주인공이 계속 걸어가지 않는다(J62).
    yieldPlayerRouteToEvents(scene, cutsceneInputLocked);
    // 주인공 강제 이동 루트가 있으면 입력보다 우선해 자동으로 걷는다.
    if (scene.playerRoute) advancePlayerRoute(scene);
    // Sliding owns the next free step; a dialogue/cutscene pauses it at the tile boundary.
    else if (scene.playerSlide) {
      if (!scene.running && !cutsceneInputLocked) continuePlayerSlide(scene);
    }
    else if (isSideViewMap(scene.map) && !boardedVehicleId(scene.session)) tickSideView(scene, cutsceneInputLocked ? { x: 0, y: 0 } : input);
    else if (!cutsceneInputLocked) {
      const dedicatedDodge = scene.input_.consumeDedicatedDodgeEdge?.() ?? false;
      if (dedicatedDodge && scene.actionCombatState && canRollCancelActionCommitment(scene)) {
        const rollDir = input.dir ?? scene.facing;
        const d = directionDelta(rollDir);
        tryStartMove(scene, {
          ...input,
          dir: rollDir,
          x: d.x as -1 | 0 | 1,
          y: d.y as -1 | 0 | 1,
          dash: true,
        });
      } else if (isActionPlayerMovementLocked(scene)) {
        // 소울라이크 3단 스윙 선딜 초반에만 방향 조준 보정을 허용하고, 발걸음 이동은 완전히 잠근다.
        if (input.dir && canAimDuringActionStartup(scene)) {
          scene.facing = input.dir;
        }
      } else if (input.x !== 0 || input.y !== 0) {
        tryStartMove(scene, input);
      }
    }
  }
  if (scene.moving) {
    advancePlayerStepFrame(scene);
  } else if (scene.playerHop) {
    advancePlayerStationaryHopFrame(scene);
  } else if (!doorWalkInActive(scene)) {
    // 문간으로 걸어 들어가는 동안은 그 걸음 그림을 덮지 않는다(playSceneDoorEntry.walkIntoDoorway).
    // 활성 자동 포즈가 있으면 직후 syncPlayerAutoPose 가 텍스처 복원/갱신을 한 번에 처리해 이중 setTexture 스래싱을 막는다.
    if (!hasActivePlayerAutoPose(scene)) {
      scene.player.setFrame(scene.playerSprite.idleFrameFor(scene.facing));
    }
    // 걷기 주기는 **멈출 때** 처음으로 돌아간다. 걸음마다 되돌리면 160ms 걸음에서 패턴 0·1 만 반복돼
    // 세 번째 패턴(다른 발)이 한 번도 나오지 않는다 — RM2K3 은 걷는 동안 주기를 이어 간다.
    scene.walkFrame = 0;
    scene.walkTimer = 0;
  }
  syncPlayerAutoPose(scene);
}

/**
 * 옆보기 맵의 멈춘 틱: 중력·점프·사다리를 판정해 한 칸 걸음을 시작한다(sideViewPhysics).
 * 입력이 없어도 돈다 — 발밑이 비면 저절로 떨어져야 하기 때문이다.
 */
function tickSideView(scene: PlaySceneContext, input: { readonly x: number; readonly y: number }): void {
  const project = store.getCurrent();
  const settings = resolveSideViewSettings(scene.map);
  const state = sideViewStateFor(scene, scene.map.id);
  const plan = planSideViewTick(sideViewGridFor(project, scene.map), scene.tileX, scene.tileY, state, input, settings);
  if (plan.landedFallTiles !== undefined) {
    const landing = applySideViewLanding(project, scene.session, plan.landedFallTiles, settings);
    if (landing.defeated) { applyBattleDefeat(scene, "높은 곳에서 떨어져 쓰러졌습니다."); return; }
  }
  if (plan.dx !== 0) scene.facing = plan.dx > 0 ? "right" : "left";
  else if (plan.kind === "climb") scene.facing = plan.dy < 0 ? "up" : "down";
  if (plan.kind === "none") return;
  const nx = scene.tileX + plan.dx;
  const ny = scene.tileY + plan.dy;
  if (plan.kind === "walk") {
    const blockingEvent = findBlockingEventForPlayerBody(scene, resolvePlayerBody(project, scene.session), nx, ny);
    if (blockingEvent) { firePlayerTouchEvent(scene, blockingEvent.event.id, blockingEvent.trigger.kind); return; }
  }
  scene.dashing = false;
  beginPlayerStep(scene, nx, ny);
  scene.lastActionTargetKey = "";
}

function advancePlayerStepFrame(scene: PlaySceneContext): void {
  const hopState = scene.playerHop;
  // 점프는 자기 지속 시간으로 난다 — 대시 배속이나 이동 속도에 끌려가지 않는다.
  const pushFrames = furniturePushFrames(scene);
  // 스프라이트 가로 위치는 «몸 중앙» 이다 — 폭 2 이상이면 타일 중앙과 다르다(#250).
  const footprint = resolvePlayerBody(store.getCurrent(), scene.session).footprint;
  const reliefMotion = pushFrames || hopState ? IDENTITY_RELIEF_STEP_MOTION : playerReliefStepMotion(scene, footprint);
  const totalFrames = pushFrames ?? (hopState ? framesForDuration(hopState.hop.durationMs) : stepFrames(scene, reliefMotion.durationFactor));
  if (hopState) {
    hopState.elapsedFrames = Math.min(totalFrames, hopState.elapsedFrames + 1);
    scene.moveElapsedFrames = hopState.elapsedFrames;
  } else {
    scene.moveElapsedFrames = Math.min(totalFrames, scene.moveElapsedFrames + 1);
  }
  // 종료 판정은 정수 프레임으로 한다 — 0.1 을 열 번 더하면 1 이 아니다.
  scene.moveProgress = advanceFurniturePush(scene) ?? scene.moveElapsedFrames / totalFrames;
  if (scene.moveElapsedFrames >= totalFrames) {
    scene.moveProgress = 1;
    clearFurniturePush(scene);
    const finishedPush = pendingPushEvents.get(scene);
    if (finishedPush) pendingPushEvents.delete(scene);
    // 반복 맵에서 맵 밖으로 걸어 나간 걸음은 반대편으로 접는다. 카메라도 같은 거리만큼 옮겨 화면이 쓸려 가지 않게 한다.
    const landed = wrapLoopPosition(scene.map, scene.movingTo.x, scene.movingTo.y);
    if (landed.x !== scene.movingTo.x || landed.y !== scene.movingTo.y) {
      const size = mapTileSize(scene.map);
      const camera = scene.cameras?.main;
      if (camera) {
        camera.scrollX += (landed.x - scene.movingTo.x) * size;
        camera.scrollY += (landed.y - scene.movingTo.y) * size;
      }
      scene.movingTo = landed;
    }
    scene.tileX = scene.movingTo.x;
    scene.tileY = scene.movingTo.y;
    scene.session.x = scene.tileX;
    scene.session.y = scene.tileY;
    if (diagnosticObserved("movement")) publishDiagnostic({ category: "movement", phase: "completed", x: scene.tileX, y: scene.tileY });
    recordFollowerPlayerStep(scene.session, { x: scene.movingFrom.x, y: scene.movingFrom.y, direction: scene.facing });
    // 턱을 넘은 체공은 중간 칸도 궤적에 넣는다 — 동료가 턱 칸을 건너뛰지 않고 한 칸씩 따라온다.
    if (hopState?.via) recordFollowerPlayerStep(scene.session, { x: hopState.via.x, y: hopState.via.y, direction: scene.facing });
    const project = store.getCurrent();
    scene.session.stepCount = (scene.session.stepCount ?? 0) + 1;
    const stepStates = applyFieldStepStates(project, scene.session);
    if (stepStates.defeated) applyBattleDefeat(scene, "상태 이상으로 쓰러졌습니다.");
    applyWalkCareTicks(project, scene.session, 1);
    applyGen1FieldPoisonStep(project, scene.session);
    // 비행선은 땅에 닿지 않는다 — 지형 피해·접촉 트리거·인카운트를 건너뛴다.
    const flying = boardedVehicleId(scene.session) === "airship";
    if (!flying) applyTerrainStepDamage(scene);
    // 지형 발소리(지형 기록 → footstep-<표면> 자리). 하나도 걸려 있지 않으면 무음. 비행선·탈것은 땅을 밟지 않는다.
    if (!flying && !boardedVehicleId(scene.session)) playFootstep(project, { mapId: scene.map.id, x: scene.tileX, y: scene.tileY });
    scene.moving = false;
    scene.player.x = footprintSpriteX(scene.tileX, footprint, mapTileSize(scene.map));
    scene.player.y = characterSpriteY(scene.tileY, mapTileSize(scene.map));
    updateCharacterDepth(scene.player, "same");
    if (hopState) {
      // 착지(land 자리) — 자리가 비면 무음. 낙하 등장(countsAsStep:false)도 땅에 닿으면 같은 소리.
      playProjectSeCue("land", project);
      restorePlayerBasePose(scene);
      scene.player.setFrame(scene.playerSprite.idleFrameFor(scene.facing));
      finishHop(scene, PLAYER_SHADOW_KEY, scene.player, scene.player.x, scene.player.y, hopState.hop);
      clearLedgeGroundShadow(scene);
      if (hopState.via) {
        spawnLedgeLandingDust(scene, scene.tileX, scene.tileY);
        if (isTallGrassCell(project, scene.map, scene.tileX, scene.tileY)) {
          rustledStepCount.set(scene, scene.session.stepCount ?? 0);
          spawnTallGrassRustle(scene, scene.tileX, scene.tileY);
        }
      }
      scene.playerHop = null;
    } else if (!flying && !boardedVehicleId(scene.session)) {
      if (isMudCell(project, scene.map, scene.tileX, scene.tileY)) {
        spawnMudSplash(scene, scene.tileX, scene.tileY);
      }
    }
    if (finishedPush) {
      checkStrengthBoulderPitSnap(scene, finishedPush.event, finishedPush.toX, finishedPush.toY);
    }
    if (!flying) onPlayerStepLandedSurfSync(scene);
    syncFollowerSprites(scene);
    // 구역 드나듦은 **걸음이 끝난 직후**의 칸 하나에서 판정한다 — 보간 중인 사이값에서
    // 하면 같은 걸음에서 경경를 여러 번 가로지른 것으로 세어진다. 접촉 트리거보다 먼지
    // 부를 이유는 없지만, 접촉 트리거가 running 을 썼으면 드나듦은 기록만 남기고
    // 생략되므로 이 순서를 명시해 둔다(자리가 바뀌면 생략 대상이 바뀐다).
    fireLocationTransitionTriggers(scene);
    if (flying) { scene.playerSlide = null; scene.playerSlideKind = null; return; }
    updatePlayerSlide(scene, project);
    fireTouchTriggers(scene);
    maybeTriggerRandomEncounter(scene);
    return;
  }
  const stepProgress = reliefMotion.progress(scene.moveProgress);
  const px = linear(scene.movingFrom.x, scene.movingTo.x, stepProgress);
  const py = linear(scene.movingFrom.y, scene.movingTo.y, stepProgress);
  scene.player.x = footprintSpriteX(px, footprint, mapTileSize(scene.map));
  scene.player.y = characterSpriteY(py, mapTileSize(scene.map));
  updateCharacterDepth(scene.player, "same");
  if (hopState) {
    // 공중에서는 걸음을 젓지 않는다. 리프트는 setFrame 뒤에 얹어야 원점이 살아남는다.
    if (!applyPlayerHopAutoPose(scene, scene.moveProgress)) {
      scene.player.setFrame(scene.playerSprite.idleFrameFor(scene.facing));
    }
    if (hopState.via) {
      syncLedgeGroundShadow(scene, scene.player.x, scene.player.y, scene.moveProgress, mapTileSize(scene.map));
    }
    applyHopFrame(
      scene,
      PLAYER_SHADOW_KEY,
      scene.player,
      scene.player.x,
      scene.player.y,
      hopState.hop,
      scene.moveProgress
    );
    return;
  }
  if (pushFrames && scene.moveElapsedFrames <= 2) {
    restorePlayerBasePose(scene);
    scene.player.setFrame(scene.playerSprite.idleFrameFor(scene.facing));
    return;
  }
  scene.walkTimer += LOGIC_TICK_MS;
  const worldPace = isWorldPaceMap(scene.map) ? WORLD_MAP_STEP_FRAMES / vehicleSpeedFactor(scene.session) : 1;
  const cadenceDivisor = scene.dashing
    ? DASH_WALK_CADENCE_FACTOR
    : scene.actionCombatState && !scene.playerRoute
      ? 1.1
      : 1;
  const walkFrameMs = pushFrames ? 120 : (WALK_FRAME_MS * worldPace) / cadenceDivisor;
  while (scene.walkTimer >= walkFrameMs) {
    // 남은 시간을 버리지 않고 이월한다 — 프레임 길이와 무관하게 패턴 주기가 일정하다.
    scene.walkTimer -= walkFrameMs;
    scene.walkFrame = (scene.walkFrame + 1) % scene.playerSprite.walkFrameCount;
  }
  if (!hasActivePlayerAutoPose(scene)) {
    scene.player.setFrame(scene.playerSprite.walkFrameFor(scene.facing, scene.walkFrame));
  }
}

/** 낙하(dropIn) 는 타일 이동이 없다 — `moving` 을 쓰지 않고 리프트만 내려온다. */
function advancePlayerStationaryHopFrame(scene: PlaySceneContext): void {
  const hopState = scene.playerHop;
  if (!hopState) return;
  const totalFrames = framesForDuration(hopState.hop.durationMs);
  hopState.elapsedFrames = Math.min(totalFrames, hopState.elapsedFrames + 1);
  // 점프 중에도 가로 위치는 몸 중앙이다 — 폭 2 이상인 주인공이 착지에서 반 칸 튀지 않게 한다.
  const groundX = footprintSpriteX(scene.tileX, resolvePlayerBody(store.getCurrent(), scene.session).footprint, mapTileSize(scene.map));
  const groundY = characterSpriteY(scene.tileY, mapTileSize(scene.map));
  scene.player.x = groundX;
  scene.player.y = groundY;
  updateCharacterDepth(scene.player, "same");
  if (hopState.elapsedFrames < totalFrames) {
    const progress = hopState.elapsedFrames / totalFrames;
    if (!applyPlayerHopAutoPose(scene, progress)) {
      scene.player.setFrame(scene.playerSprite.idleFrameFor(scene.facing));
    }
    applyHopFrame(scene, PLAYER_SHADOW_KEY, scene.player, groundX, groundY, hopState.hop, progress);
    return;
  }
  restorePlayerBasePose(scene);
  scene.player.setFrame(scene.playerSprite.idleFrameFor(scene.facing));
  finishHop(scene, PLAYER_SHADOW_KEY, scene.player, groundX, groundY, hopState.hop);
  scene.playerHop = null;
}

/**
 * 걸음이 끝난 칸이 미끄러지는 바닥이면 다음에 갈 방향을 정한다(tileset.slideTiles). 강제 이동 루트 중에는
 * 루트가 이동을 정하므로 미끄러지지 않는다. 화살표 칸은 몸도 그쪽으로 돌린다 — 얼음은 들어온 방향을 본 채로 미끄러진다.
 */
function updatePlayerSlide(scene: PlaySceneContext, project: ReturnType<typeof store.getCurrent>): void {
  const tileset = project.tilesets[scene.map.tilesetId];
  const sliding = scene.playerSlideKind ?? null;
  scene.playerSlideKind = null;
  if (!tileset?.slideTiles || scene.playerRoute || isSideViewMap(scene.map) || boardedVehicleId(scene.session)) { scene.playerSlide = null; return; }
  const next = slideAfterStep(tileset, scene.map, scene.tileX, scene.tileY, scene.movingTo.x - scene.movingFrom.x, scene.movingTo.y - scene.movingFrom.y, sliding);
  // 칸·맵을 함께 적어 둔다 — 접촉 이벤트가 주인공을 다른 곳으로 옮기면 그 미끄러짐은 버린다.
  scene.playerSlide = next ? { ...next, mapId: scene.map.id, x: scene.tileX, y: scene.tileY } : null;
  const rule = next ? slideRuleAt(tileset, scene.map, scene.tileX, scene.tileY) : null;
  if (next && rule && rule !== "ice") scene.facing = facingForStep(next.dx, next.dy);
}

/** 미끄러짐 한 칸. 앞이 막혔거나(지형·솔리드 이벤트) 탈것에 탔으면 그 자리에 멈춘다. */
function continuePlayerSlide(scene: PlaySceneContext): void {
  const slide = scene.playerSlide;
  scene.playerSlide = null;
  if (!slide || boardedVehicleId(scene.session)) return;
  if (slide.mapId !== scene.map.id || slide.x !== scene.tileX || slide.y !== scene.tileY) return;
  const body = resolvePlayerBody(store.getCurrent(), scene.session);
  const nx = scene.tileX + slide.dx;
  const ny = scene.tileY + slide.dy;
  if (!playerCanStep(scene, body, slide.dx, slide.dy) || findBlockingEventForPlayerBody(scene, body, nx, ny)) return;
  scene.dashing = false;
  beginPlayerStep(scene, nx, ny);
  scene.playerSlideKind = slide.kind;
  scene.lastActionTargetKey = "";
}

function beginPlayerStep(scene: PlaySceneContext, toX: number, toY: number): void {
  scene.movingFrom = { x: scene.tileX, y: scene.tileY };
  scene.movingTo = { x: toX, y: toY };
  scene.moving = true;
  scene.moveProgress = 0;
  scene.moveElapsedFrames = 0;
  // 동료는 주인공이 떠나는 칸으로 같은 박자에 들어선다(HGSS). 걸음이 끝난 뒤 기록하던 옛 경로도 그대로 남아 있지만
  // 같은 칸은 두 번 쌓이지 않는다(recordFollowerPlayerStep).
  const reliefMotion = playerReliefStepMotion(scene, resolvePlayerBody(store.getCurrent(), scene.session).footprint);
  beginFollowerStep(scene, scene.movingFrom, scene.movingTo, stepFrames(scene, reliefMotion.durationFactor) * LOGIC_TICK_MS);
}

function tryStartMove(scene: PlaySceneContext, input: InputState): void {
  if (tryStartVehicleStep(scene, input)) return;
  // 문 앞 칸에서 문 쪽으로 걸으면 그 문으로 들어간다(문 앞 칸을 밟는 것만으로는 들어가지 않는다 — project/doorEntries.ts).
  if (input.dir && (input.x === 0 || input.y === 0) && tryEnterDoor(scene, input.dir)) return;
  const project = store.getCurrent();
  const body = resolvePlayerBody(project, scene.session);
  const canStep = (dx: number, dy: number): boolean => playerCanStep(scene, body, dx, dy);
  // 4방향 모드(서바이벌 호러 감각): 대각 입력을 한 축으로 직교화한다.
  let moveX = input.x;
  let moveY = input.y;
  if (moveX !== 0 && moveY !== 0 && isActionCombatMap(project, scene.map) && resolveActionCombatConfig(project).fourWayMovement) {
    if (input.dir === "up" || input.dir === "down") moveX = 0;
    else moveY = 0;
  }
  if (tryStartLoopStep(scene, body, moveX, moveY, input.dash)) return;
  const step = resolveDiagonalStep(moveX, moveY, canStep);
  if (!step) {
    if (diagnosticObserved("collision")) publishDiagnostic({ category: "collision", phase: "terrain", x: scene.tileX + moveX, y: scene.tileY + moveY });
    // 벽을 향해도 그 방향으로 몸은 돌린다(제자리 방향 전환).
    if (input.dir) scene.facing = input.dir;
    // 지나갈 수 없는 그림 칸(문짝·계단 입구) 위의 접촉 이벤트는 priority(same/below)와 무관하게 부딪히면 발동한다 —
    // 계단·문 그림 칸이 곧 옮기기 칸이어야 하는데, 지형 판정이 먼저 막거나 below 우선순위라 영영 안 열리던 결함을 막는다.
    if (input.dir && (moveX === 0 || moveY === 0)) {
      const d = directionDelta(input.dir);
      const nx = scene.tileX + d.x;
      const ny = scene.tileY + d.y;
      const bumped =
        findBlockingEventForPlayerBody(scene, body, nx, ny)
        ?? findRuntimeEventInScene(scene, nx, ny, PLAYER_COLLISION_TRIGGER_KINDS);
      if (bumped) firePlayerTouchEvent(scene, bumped.event.id, bumped.trigger.kind);
    }
    return;
  }
  // 지형이 열린 대각은 직선으로 그린다. 모서리 칸의 사람은 그 선 위에 있으므로, 벽과 같이
  // 열린 축으로 미끄러진다. 목적지 칸의 사람은 여기서 빼지 않는다 — 아래 막힘 검사가 그 칸에서 멈춘다.
  let dx = step.dx;
  let dy = step.dy;
  if (dx !== 0 && dy !== 0) {
    const blockH = findBlockingEventForPlayerBody(scene, body, scene.tileX + dx, scene.tileY);
    const blockV = findBlockingEventForPlayerBody(scene, body, scene.tileX, scene.tileY + dy);
    if (blockH || blockV) {
      if (!blockH) dy = 0;
      else if (!blockV) dx = 0;
      else {
        scene.facing = input.dir ?? facingForStep(dx, dy);
        const bumped = blockH ?? blockV;
        if (diagnosticObserved("collision")) publishDiagnostic({ category: "collision", phase: "event", x: scene.tileX + (blockH ? dx : 0), y: scene.tileY + (blockH ? 0 : dy) });
        firePlayerTouchEvent(scene, bumped.event.id, bumped.trigger.kind);
        return;
      }
    }
  }
  scene.facing = facingForStep(dx, dy);
  const nx = scene.tileX + dx;
  const ny = scene.tileY + dy;
  // 줄사다리·덩굴(relief 세로 이동 칸): 오를 때도 내려갈 때도 벽을 보고 매달린다
  if (dx === 0 && (reliefClimbAt(scene.map.relief, scene.tileX, scene.tileY) || reliefClimbAt(scene.map.relief, nx, ny))) scene.facing = "up";
  if (tryStartLedgeHop(scene, body, dx, dy)) return;
  const blockingEvent = findBlockingEventForPlayerBody(scene, body, nx, ny);
  if (blockingEvent) {
    scene.facing = facingForStep(dx, dy);
    // Pushing is cardinal. A diagonal collision must never move the body
    // diagonally while the object slides along only one axis.
    if (dx !== 0 && dy !== 0 || !tryStartFurniturePush(scene, blockingEvent)) {
      if (diagnosticObserved("collision")) publishDiagnostic({ category: "collision", phase: "event", x: nx, y: ny });
      firePlayerTouchEvent(scene, blockingEvent.event.id, blockingEvent.trigger.kind);
    }
    return;
  }
  scene.dashing = input.dash;
  beginPlayerStep(scene, nx, ny);
  scene.lastActionTargetKey = "";
}

/**
 * 탄 채로 한 걸음. 통행은 지형의 vehiclePassage 가 정하고(비행선은 맵 안 어디든), 턱·밀기·반복 맵
 * 접기는 쓰지 않는다. 배는 같은 층 이벤트에 막히지만 접촉 트리거는 발동하지 않는다. 걷는 중이면 false.
 */
function tryStartVehicleStep(scene: PlaySceneContext, input: InputState): boolean {
  const id = boardedVehicleId(scene.session);
  if (!id) return false;
  const project = store.getCurrent();
  const body = resolvePlayerBody(project, scene.session);
  const canStep = (dx: number, dy: number): boolean => {
    const x = scene.tileX + dx;
    const y = scene.tileY + dy;
    if (!vehicleCanEnter(project, scene.map, id, x, y)) return false;
    return id === "airship" || !findBlockingEventForPlayerBody(scene, body, x, y);
  };
  const step = resolveDiagonalStep(input.x, input.y, canStep);
  if (!step) {
    if (input.dir) scene.facing = input.dir;
    return true;
  }
  scene.facing = facingForStep(step.dx, step.dy);
  scene.dashing = false;
  beginPlayerStep(scene, scene.tileX + step.dx, scene.tileY + step.dy);
  scene.lastActionTargetKey = "";
  return true;
}

/** 턱 넘기 거리(칸). 턱 칸을 건너 그 너머에 착지한다 — 포켓몬·크로노 트리거의 한 방향 턱. */
const LEDGE_HOP_DISTANCE = 2;

/**
 * 한 방향 턱(tileset.ledgeDirections). 허용 방향으로 턱 칸에 들어서면 걷는 대신 2칸 뛰어 넘는다.
 * 다른 방향은 collision.canMove 가 이미 막았으므로 여기 오지 않는다. 착지 칸이 맵 밖·통행 불가·
 * 솔리드 이벤트면 넘지 않고 제자리에 선다(턱 위에 멈추면 되돌아올 수 없다). 1칸 몸만.
 */
function tryStartLedgeHop(scene: PlaySceneContext, body: PlayerBody, dx: number, dy: number): boolean {
  if ((dx === 0) === (dy === 0) || body.footprint.width !== 1 || body.footprint.height !== 1) return false;
  const project = store.getCurrent();
  const tileset = project.tilesets[scene.map.tilesetId];
  if (!tileset?.ledgeDirections) return false;
  const via = { x: scene.tileX + dx, y: scene.tileY + dy };
  if (ledgeDirectionAt(tileset, scene.map, via.x, via.y) !== facingForStep(dx, dy)) return false;
  const landX = scene.tileX + dx * LEDGE_HOP_DISTANCE;
  const landY = scene.tileY + dy * LEDGE_HOP_DISTANCE;
  const landable = isPassable(project, scene.map, landX, landY)
    && ledgeDirectionAt(tileset, scene.map, landX, landY) === null
    && !findBlockingEventForPlayerBody(scene, body, landX, landY);
  if (!landable) return true;
  scene.dashing = false;
  beginPlayerStep(scene, landX, landY);
  const tileSize = mapTileSize(scene.map);
  scene.playerHop = {
    hop: jumpHop({ heightPx: Math.round(tileSize * 0.9), durationMs: 320 }),
    elapsedFrames: 0,
    countsAsStep: true,
    via,
  };
  syncLedgeGroundShadow(scene, scene.player.x, scene.player.y, 0, tileSize);
  playProjectSeCue("jump");
  scene.lastActionTargetKey = "";
  return true;
}

/**
 * 반복 맵(map.loop)의 가장자리를 넘는 걸음. 맵 밖 한 칸까지 걸어 나가고, 걸음이 끝나면
 * advancePlayerStepFrame 이 반대편으로 접어 세운다. 1칸 몸만 — 큰 몸은 가장자리에서 평소처럼 막힌다.
 */
function tryStartLoopStep(scene: PlaySceneContext, body: PlayerBody, moveX: number, moveY: number, dash: boolean): boolean {
  if (!scene.map.loop || body.footprint.width !== 1 || body.footprint.height !== 1) return false;
  // 대각으로 모서리를 넘으면 넘는 축 하나로만 걷는다.
  const crossX = moveX !== 0 && loopStepTarget(scene.map, scene.tileX, scene.tileY, moveX, 0) !== null;
  const crossY = moveY !== 0 && loopStepTarget(scene.map, scene.tileX, scene.tileY, 0, moveY) !== null;
  if (!crossX && !crossY) return false;
  const dx = crossX ? moveX : 0;
  const dy = crossX ? 0 : moveY;
  const target = loopStepTarget(scene.map, scene.tileX, scene.tileY, dx, dy)!;
  scene.facing = facingForStep(dx, dy);
  const project = store.getCurrent();
  if (!isPassable(project, scene.map, target.x, target.y)) return true;
  const blockingEvent = findBlockingEventForPlayerBody(scene, body, target.x, target.y);
  if (blockingEvent) {
    firePlayerTouchEvent(scene, blockingEvent.event.id, blockingEvent.trigger.kind);
    return true;
  }
  scene.dashing = dash;
  beginPlayerStep(scene, scene.tileX + dx, scene.tileY + dy);
  scene.lastActionTargetKey = "";
  return true;
}

/** Both movement and action input use this single collision + animation transaction. */
export function tryStartFurniturePush(scene: PlaySceneContext, event: RuntimeEventView): boolean {
  if (scene.moving || scene.playerHop || furniturePushFrames(scene) || scene.autonomousNPCs.get(event.event.id)?.activeMove) return false;
  const project = store.getCurrent();
  const body = resolvePlayerBody(project, scene.session);
  const delta = directionDelta(scene.facing);
  const nx = scene.tileX + delta.x, ny = scene.tileY + delta.y;
  if (!playerCanStep(scene, body, delta.x, delta.y)) return false;
  if (findBlockingEventForPlayerBody(scene, body, nx, ny)?.event.id !== event.event.id) return false;
  if (findBlockingEventOverlappingRect(project, scene.map, scene.session, scene.eventPositions,
    playerPassageRect(body, nx, ny), event.event.id)) return false;
  if (!canPushStrengthBoulder(scene, event)) return false;
  if (!pushObject({ project, map: scene.map, session: scene.session, positions: scene.eventPositions }, event, scene.facing)) return false;
  scene.dashing = false;
  scene.lastActionTargetKey = '';
  pendingPushEvents.set(scene, { event, toX: event.x + delta.x, toY: event.y + delta.y });
  beginPlayerStep(scene, nx, ny);
  beginFurniturePush(scene, event, delta.x, delta.y);
  const pushSound = event.page?.interaction?.sound;
  if (pushSound) playSoundEffect(pushSound, project);
  return true;
}

// ── 주인공 강제 이동 루트(이동 루트 설정 → 주인공) ──
// moveEvent 명령이 주인공을 대상으로 하면 이동 단계를 큐에 넣고, 주인공이 정지할 때마다
// 다음 단계를 자연스러운 걷기로 실행한다. 장소 이동(transfer)과 달리 한 칸씩 이동한다.


function advancePlayerRoute(scene: PlaySceneContext): void {
  const facingBefore = scene.facing;
  advancePlayerRouteCommands(scene);
  // 제자리 회전(turn)도 동료가 다시 선다 — 장면 중 동료는 주인공이 보는 쪽을 따라 돌아선다(followers §sceneFacing).
  if (scene.facing !== facingBefore && !scene.moving) {
    scene.session.playerFacing = scene.facing;
    // 저작한 돌기는 장면 횡대 축도 함께 돌린다(대사 자동 돌아보기는 축을 두고 고개만 돌린다 — followers §sceneAxisFacing).
    anchorSceneFormation(scene.session, { x: scene.tileX, y: scene.tileY }, scene.facing);
    syncFollowerSprites(scene);
  }
}

function advancePlayerRouteCommands(scene: PlaySceneContext): void {
  // 이동을 시작하지 않는 명령(회전/스위치 등)은 같은 프레임에 연속 소비한다.
  // repeat + 이동 없는 루트의 프레임당 무한 루프를 막기 위해 상한을 둔다.
  let guard = 0;
  while (scene.playerRoute && !scene.moving && !scene.playerHop && guard < 64) {
    guard += 1;
    const route = scene.playerRoute;
    if (route.nextMoveDurationMs !== undefined) {
      route.moveDurationMs = route.nextMoveDurationMs;
      delete route.nextMoveDurationMs;
    }
    if (route.index >= route.moves.length) {
      if (route.repeat && route.moves.length > 0) {
        route.index = 0;
      } else {
        scene.playerRoute = null;
        return;
      }
    }
    const command = route.moves[route.index];
    route.index += 1;
    if (command && applyPlayerRouteCommand(scene, route, command)) return; // 이동 시작 → 이번 프레임 종료
    if ((command?.kind === "move" || command?.kind === "stepForward") && route.stopOnBlocked) {
      scene.playerRoute = null;
      return;
    }
    // skippable:false — 막힌 걸음을 소비하면 다음 명령(반대 방향 등)이 엉뚱한 칸에서 실행된다.
    if ((command?.kind === "move" || command?.kind === "stepForward") && route.preserveBlockedSteps) {
      route.index -= 1;
      return;
    }
  }
}

// 이동을 시작하면 true(이번 프레임 종료), 아니면 false(다음 명령 계속).
function applyPlayerRouteCommand(scene: PlaySceneContext, route: PlayerRouteState, command: MoveCommand): boolean {
  switch (command.kind) {
    case "move":
      return startPlayerRouteStep(scene, route, command.dir);
    case "stepForward":
      return startPlayerRouteStep(scene, route, scene.facing);
    case "jump":
      return startPlayerJump(scene, command);
    case "dropIn":
      return startPlayerDropIn(scene, command);
    case "turn":
      scene.facing = command.dir;
      return false;
    case "approach": {
      // 다가가기: 지금 칸에서 목적 칸까지의 보통 걸음 + 대상 쪽 돌기로 이 단계를 갈아 끼운다(playSceneApproach).
      const expansion = expandApproach(scene, PLAYER_MOVE_TARGET, { x: scene.tileX, y: scene.tileY }, command);
      route.moves = [...route.moves.slice(0, route.index - 1), ...expansion, ...route.moves.slice(route.index)];
      route.index -= 1;
      return false;
    }
    case "turnToward": {
      const dir = turnTowardDir(scene, { x: scene.tileX, y: scene.tileY }, command);
      if (dir) scene.facing = dir;
      return false;
    }
    case "turnRelative":
      scene.facing = rotatedFacing(scene.facing, command.turn);
      return false;
    case "turnRandom":
      scene.facing = rotatedFacing(scene.facing, "right90");
      return false;
    case "setSwitch":
      scene.session.switches[command.switchId] = command.value;
      return false;
    case "changeSpeed":
      scene.moveDurationMs = clampPlayerMoveDuration(scene.moveDurationMs, command.delta);
      return false;
    // 통과 ON/OFF. 상태를 **루트에** 담는다 — 씬에 담으면 루트가 끊긴 자리에 남아 일반 조작이
    // 벽을 뚫는다(수명 계약은 clearPlayerRouteThrough 주석). 이동 경로 편집기가 주인공 대상에도
    // 이 명령을 authoring 하게 열어 두고 있으므로 대상 종류로 효력을 없애면 안 된다.
    case "setThrough":
      route.through = command.enabled;
      return false;
    // 같은 맵 안 순간 이동 — NPC 와 같은 명령. 예전엔 아래 default 로 조용히 건너뛰어, 「문간에 세우고 한 걸음 걸어 나온다」
    // 컷신이 주인공을 시작 칸에 그대로 두고 그 뒤 걸음이 엉뚱한 칸에서 막혔다(첫사랑 옥상 r4: 서하가 지후에게 못 가고 문 옆에서 대화).
    case "placeAt": {
      const x = Math.round(command.x), y = Math.round(command.y);
      if (inBounds(scene.map, x, y)) placePlayerOnCurrentMap(scene, x, y);
      return false;
    }
    case "exitVia":
    case "enterVia":
      // 주인공의 문 출입은 장소 이동(transfer)이다 — 문 연출 단계는 NPC 전용.
      console.warn(`[player] ${command.kind} 는 NPC 이동 경로 전용이다(주인공은 장소 이동으로 문을 지난다) — 건너뛴다`);
      return false;
    // 주인공에게 의미 없거나 MVP 범위 밖(그래픽/투명도/NPC상대 이동 등) → 조용히 건너뛴다.
    default:
      return false;
  }
}

/**
 * 주인공 점프. NPC 와 같은 규칙이다 — dx/dy 가 0 이면 바라보는 방향 2 칸이고,
 * 통행 판정은 건너뛰고 맵 경계만 본다(RM2K3 의 점프도 지형을 무시한다).
 */
function startPlayerJump(scene: PlaySceneContext, command: Extract<MoveCommand, { kind: "jump" }>): boolean {
  const delta =
    command.dx !== 0 || command.dy !== 0
      ? { x: command.dx, y: command.dy }
      : scaleDelta(directionDelta(scene.facing), PLAYER_JUMP_DISTANCE);
  const nx = scene.tileX + delta.x;
  const ny = scene.tileY + delta.y;
  if (!inBounds(scene.map, nx, ny)) return false; // 맵 밖으로는 뛰지 않는다(건너뛴다)
  scene.facing = facingForDelta(delta.x, delta.y, scene.facing);
  scene.dashing = false;
  beginPlayerStep(scene, nx, ny);
  scene.playerHop = { hop: jumpHop(command), elapsedFrames: 0, countsAsStep: true };
  playProjectSeCue("jump");
  return true;
}

/** 낙하 등장. 제자리에서 떨어지므로 걸음 부수효과(발소리·인카운터)를 만들지 않는다. */
function startPlayerDropIn(scene: PlaySceneContext, command: Extract<MoveCommand, { kind: "dropIn" }>): boolean {
  scene.playerHop = { hop: fallHop(command), elapsedFrames: 0, countsAsStep: false };
  return true;
}

function scaleDelta(delta: { x: number; y: number }, factor: number): { x: number; y: number } {
  return { x: delta.x * factor, y: delta.y * factor };
}

function startPlayerRouteStep(scene: PlaySceneContext, route: PlayerRouteState, dir: Dir): boolean {
  scene.facing = dir;
  const delta = directionDelta(dir);
  const nx = scene.tileX + delta.x;
  const ny = scene.tileY + delta.y;
  // 통과 ON: 지형·배치물·솔리드 이벤트 판정을 전부 건너뛰고 맵 경계만 본다 —
  // NPC 의 canNpcMove(`mover.through` 분기)와 **같은 폭**이고, 앵커 한 칸으로 경계를 보는 것도
  // 그쪽과 같다. 경계를 남기는 이유: 맵 밖 좌표는 타일·이벤트 조회가 전부 빈 값이 되어
  // 걸음 완료 부수효과(지형 피해·인카운터·터치)가 의미를 잃는다.
  if (route.through) {
    if (!inBounds(scene.map, nx, ny)) return false;
    scene.dashing = route.dash === true;
    beginPlayerStep(scene, nx, ny);
    return true;
  }
  const body = resolvePlayerBody(store.getCurrent(), scene.session);
  // 강제 이동 루트도 몸 크기를 존중한다 — 3x3 주인공이 커맨드로는 벽을 뚫으면 안 된다.
  // 막히면 false. 호출측은 기본으로 이 걸음을 소비하고, preserveBlockedSteps 면 같은 걸음을 다시 시도한다.
  if (!playerCanStep(scene, body, delta.x, delta.y)) return false;
  // Force-move routes still respect same-as-characters solid events (RM2K3 character collision).
  const blockingEvent = findBlockingEventForPlayerBody(scene, body, nx, ny);
  if (blockingEvent) {
    firePlayerTouchEvent(scene, blockingEvent.event.id, blockingEvent.trigger.kind);
    return false;
  }
  scene.dashing = route.dash === true;
  beginPlayerStep(scene, nx, ny);
  return true;
}

function rotatedFacing(dir: Dir, turn: "right90" | "left90" | "turn180" | "leftOrRight90"): Dir {
  const order: Dir[] = ["up", "right", "down", "left"];
  const index = order.indexOf(dir);
  if (index < 0) return dir;
  const step = turn === "left90" ? 3 : turn === "turn180" ? 2 : 1; // right90/leftOrRight90 → 우회전(결정적)
  return order[(index + step) % 4] ?? dir;
}

function clampPlayerMoveDuration(current: number, delta: number): number {
  // delta 양수 = 빠르게(이동 시간 단축). 대략 40ms 단위.
  return Math.min(400, Math.max(60, current - delta * 40));
}

// 반환값: 조사 대상과 상호작용했는지. 액션 전투에서 "조사 없으면 스윙" 판정에 쓴다.
export function handleAction(scene: ActionEventSceneContext, pushFurniture?: (event: RuntimeEventView) => boolean): boolean {
  // No allocation, counter or receipt on the normal shipped-player path.
  if (!scene.runtimeDom?.instrumented) return performAction(scene, pushFurniture);
  const farmAttempts: FarmInteractionResult[] = [];
  const mapId = scene.map.id;
  const handled = performAction(scene, pushFurniture, farmAttempts);
  scene.runtimeDom.recordAction({ kind: "action", mapId, handled, farmAttempts }, () => scene.syncRuntimeState?.());
  return handled;
}

function performAction(
  scene: ActionEventSceneContext,
  pushFurniture?: (event: RuntimeEventView) => boolean,
  farmAttempts?: FarmInteractionResult[],
): boolean {
  const world = { project: store.getCurrent(), map: scene.map, session: scene.session, positions: scene.eventPositions };
  if (world.session.horror?.hiding) {
    const leaving = currentHidingInteraction(world);
    toggleHiding(world);
    scene.lastActionTargetKey = "";
    const exitSe = leaving?.exitSe ?? leaving?.enterSe;
    if (exitSe) playSoundEffect(exitSe, world.project);
    return true;
  }
  const delta = directionDelta(scene.facing);
  const playerBody = resolvePlayerBody(world.project, scene.session);
  const playerRect = footprintBounds(scene.tileX, scene.tileY, playerBody.footprint);
  // 1x1 에서는 (tileX + delta.x, tileY + delta.y) 와 항등이고, 2x2·3x3 큰 몸은 자기 몸 안쪽이 아닌 선행 모서리 앞 칸을 본다.
  const defaultTx = delta.x < 0 ? playerRect.left - 1 : delta.x > 0 ? playerRect.right + 1 : scene.tileX;
  const defaultTy = delta.y < 0 ? playerRect.top - 1 : delta.y > 0 ? playerRect.bottom + 1 : scene.tileY;
  const subPos = readSceneSubtilePosition(scene as object & { readonly map?: { readonly id?: string } });
  const candidateFrontCells = subPos
    ? (() => {
        // 서브타일 후보가 바라보는 축으로 2칸 앞(중간 오브젝트 너머)까지 튀지 않도록 정면 1칸 줄에만 가둔다.
        const list = subtileActionCandidateCells(subPos.x, subPos.y, scene.facing, playerBody.footprint)
          .filter((c) => (delta.x !== 0 ? c.x === defaultTx : c.y === defaultTy));
        if (!list.some((c) => c.x === defaultTx && c.y === defaultTy)) list.push({ x: defaultTx, y: defaultTy });
        return list;
      })()
    : [{ x: defaultTx, y: defaultTy }];
  let tx = candidateFrontCells[0]?.x ?? defaultTx;
  let ty = candidateFrontCells[0]?.y ?? defaultTy;
  let rawEvent: RuntimeEventView | undefined;
  for (const cand of candidateFrontCells) {
    // findActionableEventAt 만 사용해 명령이 비어 있는 투명 마커/퇴장 완료 컷신 배우가 Z 입력을 가로채
    // "투명 오브젝트에 말을 거는" 현상이나 뒤쪽/옆 실제 대상 조사를 막는 버그를 원천 차단한다.
    const hit = findActionableEventAt(scene, world.project, cand.x, cand.y)
      ?? findActionEventAcrossCounter(scene, world.project, cand.x, cand.y, delta)
      ?? findWalkerLeaving(scene, world.project, cand.x, cand.y)
      ?? findEventOnFacedObject(scene, world.project, cand.x, cand.y)
      ?? findFieldFoeFacing(scene, cand.x, cand.y);
    if (hit) {
      rawEvent = hit;
      tx = cand.x;
      ty = cand.y;
      break;
    }
  }
  // 액션 전투 맵에서 살아 있는 직접 바인딩 적/보스(page.actionEnemy)나 필드 스폰 적 앞에서는 대화가 아니라 공격(스윙)이 나가야 한다.
  const isActionFoe = Boolean(
    rawEvent
    && isActionCombatMap(world.project, scene.map)
    && (
      rawEvent.page?.actionEnemy !== undefined
      || (scene as Partial<PlaySceneContext>).actionCombatState?.enemies.has(rawEvent.event.id)
    ),
  );
  const event = isActionFoe ? undefined : rawEvent;
  if (event) {
    if (event.page?.interaction?.kind === 'hiding') {
      const hid = toggleHiding(world, event);
      if (hid && event.page.interaction.enterSe) playSoundEffect(event.page.interaction.enterSe, world.project);
      return hid;
    }
    if (event.page?.interaction?.kind === 'pushable') {
      pushFurniture?.(event);
      return true;
    }
    // 같은 대상 연타 디바운스. 실행은 안 하지만 정면에 대상이 있는 건 맞으므로
    // 상호작용으로 보고한다(여기서 false 를 주면 대화 중에 칼을 휘두른다).
    //
    // 키는 **이벤트 단위**다. 타일 단위였을 때는 다중 타일 이벤트가 제자리 회전만으로
    // 재발동했다 — 3x3 NPC 앞에서 방향만 바꾸면 정면 칸(tx,ty)이 달라지지만 여전히 같은 몸을
    // 가리키므로, 타일 키로는 매번 새 대상으로 보였다. 1x1 에서는 대상 이벤트와 정면 칸이
    // 1:1 이라 동작이 같다(이동을 시작하면 어느 쪽이든 키가 비워진다).
    if (event.event.id === scene.lastActionTargetKey) return true;
    // 다른 이벤트가 도는 중이면 runEvent 는 조용히 돌아간다. 그때 키를 먼저 박으면 걸음을 떼기 전까지
    // 같은 NPC 에게 영영 말을 못 건다(2026-09-24 몬스터 수집 도그푸딩: 관장이 사방에서 무응답).
    if (scene.running) return true;
    scene.lastActionTargetKey = event.event.id;
    if (tryInteractFieldHm(scene as PlaySceneContext, tx, ty, event)) return true;
    turnActionEventTowardPlayer(scene, event);
    void scene.runEvent(event.event.id);
    return true;
  }
  // 문 앞 칸에서 문을 보고 확인 — 그 문으로 들어간다(RM 관례: 확인 버튼은 정면의 접촉 이벤트도 발동한다).
  if (tryEnterDoor(scene, scene.facing, { viaAction: true })) return true;
  if (tryBoardTransit(scene, tx, ty)) return true;   // 정류장에 문 연 버스·전차·전철에 타기
  if (candidateFrontCells.some((cand) => tryChestInteraction(scene as any, cand.x, cand.y))) return true;
  if (candidateFrontCells.some((cand) => attemptLifeInteraction(scene, cand.x, cand.y))) return true;
  const facingFarm = attemptFarmInteraction(scene, tx, ty, farmAttempts);
  if (facingFarm.handled) return true;
  if (tryInteractFieldHm(scene as PlaySceneContext, tx, ty)) return true;
  // RM2K3 관례: 정면에 없으면 발밑(하위 우선순위) 액션 이벤트를 조사한다.
  // 바닥의 반짝임/문서처럼 플레이어가 올라선 채 조사하는 오브젝트가 여기 해당한다.
  // 단, 명령이 비어 있는 투명 마커(퇴장한 컷신 배우 등)는 무시해 곁의 실제 조사 대상을 가로막지 않는다.
  const underfoot = findActionableEventAt(scene, world.project, scene.tileX, scene.tileY);
  if (underfoot) {
    if (underfoot.event.id === scene.lastActionTargetKey) return true;
    if (scene.running) return true;
    scene.lastActionTargetKey = underfoot.event.id;
    void scene.runEvent(underfoot.event.id);
    return true;
  }
  if (tryChestInteraction(scene as any, scene.tileX, scene.tileY)) return true;
  if (attemptLifeInteraction(scene, scene.tileX, scene.tileY)) return true;
  const underfootFarm = attemptFarmInteraction(scene, scene.tileX, scene.tileY, farmAttempts);
  if (underfootFarm.handled) return true;
  // 정면·발밑에 없으면 바로 곁(상하좌우, 그다음 대각)에 몸이 닿은 조사 대상으로 돌아서서 연다(pickNearbyActionTarget 주석).
  const nearby = pickNearbyActionTarget(
    runtimeEventViewsForMap(world.project, scene.map, scene.session, scene.eventPositions),
    scene.tileX,
    scene.tileY,
    {
      front: { x: tx, y: ty },
      preferIds: new Set(objectiveMarkerIds(scene as PlaySceneContext)),
      usable: (view) => interactionPromptLabel(view.page) !== null,
      fieldFoe: isFieldFoeView,
      isCellBlocked: (x, y) => !inBounds(scene.map, x, y) || !isPassable(world.project, scene.map, x, y),
    },
  );
  if (nearby) {
    if (nearby.view.event.id === scene.lastActionTargetKey) return true;
    if (scene.running) return true;
    scene.facing = nearby.face;
    scene.lastActionTargetKey = nearby.view.event.id;
    turnActionEventTowardPlayer(scene, nearby.view);
    void scene.runEvent(nearby.view.event.id);
    return true;
  }
  // 한 번의 A 입력에 안내 문구는 최대 하나. 정면과 발밑 두 번 시도하므로 여기서 한 번만 띄운다.
  // 발밑 사유를 우선하고(플레이어가 서 있는 밭이 더 구체적인 대상), 없으면 정면 사유로 대체한다.
  const message = underfootFarm.message ?? facingFarm.message;
  if (message) showFarmFeedbackMessage(scene, message);
  return false;
}

/**
 * 정면의 보이는 적(닿으면 싸우는 eventTouch·playerTouch 이벤트 중 전투 명령이 있는 것)은 조사 단추로도 부딪힌 것과 같게 연다 — RPG Maker MV 의 확인 단추 관례.
 * 왜(2026-10-30 omo-fr-t terra 숲길 r3 판정): 서 있는 슬라임 바로 옆에서 Enter·z 를 눌러도 아무 일이 없어 «전투를 못 해 봄»으로 적었다.
 * 전투가 없는 닿기 이벤트(함정·문)는 조사로 열지 않는다.
 */
function findFieldFoeFacing(scene: ActionEventSceneContext, tx: number, ty: number): RuntimeEventView | undefined {
  const view = findRuntimeEventInScene(scene, tx, ty, ["eventTouch", "playerTouch"]);
  return view && isFieldFoeView(view) ? view : undefined;
}

/** 닿으면 싸우는 접촉 이벤트(eventTouch·playerTouch 이고 지금 페이지에 전투 명령이 있다). */
function isFieldFoeView(view: RuntimeEventView): boolean {
  if (view.trigger.kind !== "eventTouch" && view.trigger.kind !== "playerTouch") return false;
  return JSON.stringify(view.page?.commands ?? []).includes('"battleProcessing"');
}

/**
 * 걷는 NPC 는 걸음을 떼는 순간 논리 칸이 도착 칸으로 넘어가고 그림만 미끄러진다. 그래서 그림이 아직 서 있는 칸(출발 칸)을 보고
 * 눌러도 아무 일이 없었다(2026-10-29 vm3 flash 추리 판정 「얼굴 방향과 칸이 정확해야만 대화가 열린다」).
 * 정면 칸이 «지금 걸어 나가는 중인 출발 칸» 이거나 «방금(VACATED_GRACE_MS 안) 떠난 칸» 이면 그 NPC 를 대상으로 본다.
 */
function findWalkerLeaving(
  scene: ActionEventSceneContext,
  project: ReturnType<typeof store.getCurrent>,
  tx: number,
  ty: number,
): RuntimeEventView | undefined {
  const now = typeof performance !== "undefined" ? performance.now() : Date.now();
  for (const [id, mover] of scene.autonomousNPCs ?? []) {
    const move = mover.activeMove;
    const leaving = move && move.fromX === tx && move.fromY === ty && (move.toX !== tx || move.toY !== ty);
    const left = mover.vacated && mover.vacated.x === tx && mover.vacated.y === ty && mover.vacated.until > now;
    if (!leaving && !left) continue;
    const view = runtimeEventViewById(project, scene.map, scene.session, scene.eventPositions, id);
    if (view && view.trigger.kind === "action" && hasActionableBehavior(view)) return view;
  }
  return undefined;
}

/**
 * 정면 칸이 이벤트 없는 가구·문·벽 장치 그림 칸이면, 같은 그림(같은 이름표가 이어진 위층 칸, 24칸까지)을 몸으로 덮는 조사 이벤트를 대상으로 본다.
 * 왜(2026-10-29 vm5 argon 방탈출 판정): 「책장·상자·벽 장치·문이 모두 특정 칸·특정 방향에서만 반응」 — 조사 이벤트가 2칸 책장의 한 칸,
 * 2칸 문의 아래 칸에만 있으면 그림의 다른 칸 앞에서 눌러도 아무 일이 없었다. 빌드의 몸 넓히기(settleFurnitureSpots)는 문 이름·사람 그림을
 * 건너뛰고, 모델이 직접 놓은 이벤트에는 돌지 않는다. 정면 판정 자체를 «바라보는 칸의 그림이 이벤트 몸에 닿으면»으로 넓힌다.
 * 지나갈 수 있는 칸(바닥 덧그림·양탄자)은 보지 않는다. 같은 그림에 이벤트가 둘이면 정면 칸에 가까운 것.
 */
function findEventOnFacedObject(
  scene: ActionEventSceneContext,
  project: ReturnType<typeof store.getCurrent>,
  tx: number,
  ty: number,
): RuntimeEventView | undefined {
  const map = scene.map;
  if (!inBounds(map, tx, ty) || isPassable(project, map, tx, ty)) return undefined;
  const cluster = objectClusterAt(project, map, tx, ty);
  if (!cluster || cluster.cells.length > 24) return undefined;
  let best: RuntimeEventView | undefined;
  let bestD = Infinity;
  for (const i of cluster.cells) {
    const x = i % map.width, y = (i - x) / map.width;
    // 몸 안쪽에 묻힌 이벤트는 몸이 손 닿는 링에 걸릴 때만, 나머지는 이벤트 칸이 링에 있어야 열린다.
    // 예전에는 가장 가까운 것만 골라서 1×1 기물도 두 칸 건너에서 발동했다(2026-11-05 사장 보고).
    if (!canExamineFrom(cluster.cells, map.width, scene.tileX, scene.tileY, x, y)) continue;
    const view = findActionableEventAt(scene, project, x, y);
    // 가구 클러스터 확장은 책장·벽 장치 같은 기물 조사 지점 전용이다 — 기물 너머·오버행에 서 있는 사람 NPC 대화를 열어 주지 않는다.
    if (!view || isTalkableAcrossCounter(view)) continue;
    const d = Math.abs(x - tx) + Math.abs(y - ty);
    if (d < bestD) { best = view; bestD = d; }
  }
  return best;
}

function attemptLifeInteraction(scene: ActionEventSceneContext, x: number, y: number): boolean {
  const result = interactWithLifeField(store.getCurrent(), scene.session, { mapId: scene.map.id, x, y });
  if (result.kind === "unhandled") return false;
  if (result.kind === "refused") showFarmFeedbackMessage(scene, result.message);
  else if (result.kind === "encounter") {
    // 낚시에 몬스터가 걸렸다: 걷다 만나는 야생과 같은 전투 경로(뒤 이벤트·패배 처리 포함)로 싸운다.
    scene.lastActionTargetKey = "";
    scene.syncRuntimeState?.();
    const full = scene as unknown as PlaySceneContext;
    if (typeof full.playBattle === "function") void runRandomEncounterBattle(full, result.troopId, result.level);
  } else {
    scene.lastActionTargetKey = "";
    scene.refreshRuntimeSurfaces?.();
    scene.syncRuntimeState?.();
  }
  return true;
}

type FarmAttempt = { readonly handled: boolean; readonly message: string | null };

function attemptFarmInteraction(scene: ActionEventSceneContext, x: number, y: number, farmAttempts?: FarmInteractionResult[]): FarmAttempt {
  const project = store.getCurrent();
  const result = interactWithFarmPlot(
    project,
    scene.session,
    scene.map,
    x,
    y,
    farmIntentForHand(project, scene.session),
  );
  farmAttempts?.push(result);
  if (result.kind === "ignored") return { handled: false, message: farmIgnoreMessage(result.reason) };
  scene.lastActionTargetKey = "";
  scene.refreshRuntimeSurfaces?.();
  scene.syncRuntimeState?.();
  return { handled: true, message: null };
}

function turnActionEventTowardPlayer(scene: ActionEventSceneContext, event: RuntimeEventView): void {
  if (!canActionTurn(event.animationType)) return;
  const direction = directionTowardPlayer(scene, event);
  const mover = scene.autonomousNPCs.get(event.event.id);
  const frameDirection = mover ? applyFacing(mover, direction) : direction;
  setActionEventRuntimeDirection(scene, event, frameDirection);
  setNpcIdleFrame(
    scene.eventSprites.get(event.event.id),
    event.page?.graphic.pattern ?? 0,
    frameDirection,
    event.animationType,
    mover?.animationEnabled ?? true
  );
}

function canActionTurn(animationType: EventAnimationType): boolean {
  // 스펙 확인: 페이지 graphic에는 별도 directionFix 필드가 없고, 고정 방향은
  // fixedDirection 계열 animationType 및 Move Route의 setDirectionFix(mover.directionFix)로 표현된다.
  switch (animationType) {
    case "normal":
    case "step":
    case "fourFrame":
      return true;
    case "fixedDirection":
    case "fixedDirectionStep":
    case "fixedGraphic":
      return false;
    default:
      return assertNever(animationType);
  }
}

/**
 * 조사당한 이벤트가 플레이어를 향해 돌 방향.
 *
 * 델타를 앵커에서 뽑으면 안 된다 — 발자국이 여러 칸이면 앵커는 최근접 칸이 아니다.
 * 2x2 앵커 (15,18) 의 발자국은 (15,17)(16,17)(15,18)(16,18) 이고, 플레이어가 (16,19)
 * 에서 (16,18) 을 조사하면 앵커 델타는 (1,1) 이 된다. facingForDelta 는 |dx| >= |dy|
 * 에서 가로를 우선하므로 "right" 가 나온다 — 플레이어가 정남향에 있는데 옆을 본다.
 * 히트테스트는 발자국 사각으로 올라갔으니 그 결과를 쓰는 이 계산도 사각을 봐야 한다.
 *
 * 1x1 에서는 사각이 그 칸 자신이라 클램프가 항등이고 기존 동작과 같다.
 */
function directionTowardPlayer(scene: ActionEventSceneContext, event: RuntimeEventView): Dir {
  const near = nearestCellInRect(
    footprintBounds(event.x, event.y, event.footprint),
    scene.tileX,
    scene.tileY
  );
  return facingForDelta(scene.tileX - near.x, scene.tileY - near.y, event.direction ?? "down");
}

function setActionEventRuntimeDirection(
  scene: ActionEventSceneContext,
  event: RuntimeEventView,
  direction: Dir
): void {
  const location = scene.session.eventLocations?.[event.event.id];
  if (location?.mapId === scene.session.currentMapId) {
    scene.session.eventLocations[event.event.id] = { ...location, direction };
    return;
  }
  setRuntimeEventPositionDirection(scene.eventPositions, event.event.id, direction);
}

function fireTouchTriggers(scene: PlaySceneContext): void {
  const event = findRuntimeEventInScene(scene, scene.tileX, scene.tileY, PLAYER_COLLISION_TRIGGER_KINDS);
  if (event && isFogGateBlockingTransferEvent(scene, event.event.id)) return;
  // 옛 맵의 문 앞 발판(문 바로 아래 칸의 이동 이벤트)은 밟아도 발동하지 않는다 — 문 쪽으로 걸어 들어갈 때 발동한다(tryEnterDoor).
  if (event && !isDoorstepPadInScene(scene, event.event.id, scene.tileX, scene.tileY)) void scene.runEvent(event.event.id);
}

export function findRuntimeEventInScene(
  scene: Pick<PlaySceneContext, "map" | "session" | "eventPositions">,
  x: number,
  y: number,
  triggerKind: Parameters<typeof findRuntimeEventAtInMap>[6]
): RuntimeEventView | undefined {
  return findRuntimeEventAtInMap(store.getCurrent(), scene.map, scene.session, scene.eventPositions, x, y, triggerKind);
}

/**
 * 주인공이 (dx,dy) 로 한 걸음 갈 수 있나 — **통행 사각**의 선행 모서리로 지형을 본다.
 * 자유 이동과 강제 이동 루트가 **같은 판정식**을 쓰도록 여기 한 곳에 둔다.
 *
 * 1x1 직교는 canMove 1회로 환원되고, 대각도 예전 식과 **같은 값**이 나온다(항등).
 * 예전 코드는 호출부에서 대각을 L자 2구간으로 손수 분해했는데, `resolveDiagonalStep` 이
 * 이미 첫 구간 두 개(H1·V1)를 따로 물어보므로 전체 조건은 `H1 && V1 && (H2 || V2)` 였다.
 * canMoveFootprint 의 대각은 `(H1 && H2) || (V1 && V2)` 이고 바깥 게이트가 `H1 && V1`
 * 이라, 합치면 `H1 && V1 && (H2 || V2)` — 같은 식이다. 분해가 두 곳에 있을 이유가 없다.
 */
/** 탈것 몸이 주인공 통행 사각(양끝 포함)의 한 칸이라도 덮는가. */
function transitRectBlocked(scene: Pick<PlaySceneContext, "map">, rect: { left: number; right: number; top: number; bottom: number }): boolean {
  for (let y = rect.top; y <= rect.bottom; y += 1) for (let x = rect.left; x <= rect.right; x += 1) if (transitBlocksCell(scene, x, y)) return true;
  return false;
}

export function playerCanStep(
  scene: Pick<PlaySceneContext, "map" | "tileX" | "tileY"> & Partial<Pick<PlaySceneContext, "session" | "game">>,
  body: PlayerBody,
  dx: number,
  dy: number
): boolean {
  const project = store.getCurrent();
  const toX = scene.tileX + dx;
  const toY = scene.tileY + dy;
  if (qaNoclipForScene(scene)) {
    return inBounds(scene.map, toX, toY);
  }
  const canFootprintPass =
    (scene.session !== undefined && canStepWhileSurfing(project, scene.map, scene.session, toX, toY))
    || canMoveFootprint(
      project,
      scene.map,
      scene.tileX,
      scene.tileY,
      body.footprint,
      toX,
      toY,
      body.passRows,
    );
  return canFootprintPass && !transitRectBlocked(scene, playerPassageRect(body, toX, toY)) && (!scene.session || !isSpatialPlacementBlocking(
    project,
    scene.session,
    scene.map.id,
    playerPassageRect(body, toX, toY),
  ));
}

export function findBlockingEventForPlayerBody(
  scene: Pick<PlaySceneContext, "map" | "session" | "eventPositions"> & Partial<Pick<PlaySceneContext, "game">>,
  body: PlayerBody,
  x: number,
  y: number
): RuntimeEventView | undefined {
  if (qaNoclipForScene(scene)) return undefined;
  return findBlockingEventOverlappingRect(
    store.getCurrent(),
    scene.map,
    scene.session,
    scene.eventPositions,
    playerPassageRect(body, x, y)
  );
}

function firePlayerTouchEvent(scene: PlaySceneContext, eventId: string, triggerKind: Trigger["kind"]): void {
  if (!firesOnPlayerCollision(triggerKind)) return;
  if (isFogGateBlockingTransferEvent(scene, eventId)) return;
  // 걸어오는 이벤트는 걸음을 시작할 때 논리 칸을 먼저 옮긴다 — 그 칸에 부딪혀도 그림이 아직 떨어져 있으면 닿은 게 아니다(@/player/chaseContact).
  const mover = scene.autonomousNPCs.get(eventId);
  if (mover?.activeMove) {
    const project = store.getCurrent();
    const view = runtimeEventViewById(project, scene.map, scene.session, scene.eventPositions, eventId);
    if (view) {
      const own = passageBounds(view.x, view.y, view.footprint, view.passRows);
      const player = playerPassageRect(resolvePlayerBody(project, scene.session), scene.tileX, scene.tileY);
      if (!rectsTouchVisually(own, moverVisualShift(mover, view), player, playerVisualShift(scene))) return;
    }
  }
  void scene.runEvent(eventId);
}

function directionDelta(dir: Dir): { x: number; y: number } {
  switch (dir) {
    case "left":
      return { x: -1, y: 0 };
    case "right":
      return { x: 1, y: 0 };
    case "up":
      return { x: 0, y: -1 };
    case "down":
      return { x: 0, y: 1 };
  }
}

function linear(start: number, end: number, progress: number): number {
  return start + (end - start) * progress;
}

// ── 랜덤 인카운트 ──
// 맵 이동 완료 시마다 스텝 카운터를 증가시키고 encounterRate 가중치로 확률 롤.
// RM2K3의 "스텝이 쌓일수록 인카운트 확률 상승"을 단순화: 매 스텝마다
// encounterRate/1000 의 누적 확률(최소 보장값 적용)로 발생.
let encounterStepCounter = 0;
let encounterAccumulator = 0;

export function applyTerrainStepDamage(scene: PlaySceneContext): boolean {
  if (qaGodModeForScene(scene)) return false;
  const terrain = terrainRecordAt(store.getCurrent(), { mapId: scene.map.id, x: scene.tileX, y: scene.tileY });
  const damage = terrain?.record.damage ?? 0;
  if (damage <= 0) return false;
  const result = applyTerrainWalkDamage(store.getCurrent(), scene.session, damage);
  if (result.applied <= 0) return false;
  if (result.defeated) applyBattleDefeat(scene, "지형 피해로 쓰러졌습니다.");
  return result.defeated;
}

export function maybeTriggerRandomEncounter(scene: PlaySceneContext): void {
  if (scene.running) return; // 이미 전투/이벤트 진행 중이면 무시
  if (qaNoEncountersForScene(scene)) return;
  // 도망 뒤 무적 걸음·벌레퇴치: 걸음마다 남은 수를 줄인다(조우율이 0인 마을 걸음도 센다). 효과가 끝난 걸음엔 문장을 띄운다.
  const guard = tickEncounterGuard(scene.session);
  if (guard.expiredItemId !== undefined) {
    // 끝난 걸음엔 문장이 먼저다 — 같은 걸음에 전투가 겹치지 않게 이번 판정은 건너뛴다.
    void showEncounterGuardNotice(scene, repelExpiredMessage(store.getCurrent(), guard.expiredItemId));
    return;
  }
  if (guard.suppress) {
    encounterStepCounter = 0;
    encounterAccumulator = 0;
    return;
  }
  const project = store.getCurrent();
  const map = scene.map;
  const terrain = terrainRecordAt(project, { mapId: map.id, x: scene.tileX, y: scene.tileY });
  // 몬스터 장르: 풀숲(조우 확률이 있는 지형 또는 tall-grass 타일) 한 걸음마다 바스락 소리 + 바이옴 잎사귀 이펙트.
  const currentStep = scene.session.stepCount ?? 0;
  if (isTallGrassCell(project, map, scene.tileX, scene.tileY) && rustledStepCount.get(scene) !== currentStep) {
    rustledStepCount.set(scene, currentStep);
    spawnTallGrassRustle(scene, scene.tileX, scene.tileY);
  }
  const baseRate = scaledEncounterRate(map.encounterRate ?? 0, terrain?.record.encounterRatePercent);
  const rate = baseRate * difficultyRate(store.getCurrent().system, scene.session, "encounterRate");
  if (rate <= 0) return;
  // 액션 전투 맵에서는 랜덤 인카운트가 턴제 전투를 시작하지 않는다.
  // 누적값을 리셋해 맵을 나간 직후 남은 누적으로 즉시 전투가 터지지 않게 한다.
  if (isActionCombatMap(store.getCurrent(), map)) {
    encounterStepCounter = 0;
    encounterAccumulator = 0;
    return;
  }
  const position = { x: scene.tileX, y: scene.tileY };
  const hasCandidates = map.encounterTable && map.encounterTable.length > 0
    ? eligibleEncounterEntries(map, scene.session, position, store.getCurrent()).length > 0
    : (map.troopIds?.length ?? 0) > 0;
  if (!hasCandidates) return;
  // 몬스터 파티 전투인데 아직 파트너가 없으면 야생이 나오지 않는다 — 전투를 열 수 없어 매 걸음 오류 창이 떴다
  // (2026-09-24 몬스터 수집 도그푸딩: 스타터 없이 도로로 나갈 수 있는 생성 게임).
  const monsterBattle = monsterBattlePartyOf(store.getCurrent(), scene.session);
  if (monsterBattle.requested && monsterBattle.party.length === 0) return;
  encounterStepCounter += 1;
  encounterAccumulator += rate;
  // 누적 가중치가 임계(1000)를 넘으면 인카운트 발생. 매 스텝마다 rate가 쌓여
  // 결국 발생하도록 보장(rate 클수록 빠름). 발생 시 카운터/누적값 리셋.
  if (!rollRandomEncounter(scene.session, encounterAccumulator)) return;
  encounterStepCounter = 0;
  encounterAccumulator = 0;
  const picked = pickEncounterForMap(map, scene.session, position, undefined, store.getCurrent());
  if (!picked) return;
  // 낮은 레벨만 막는 벌레퇴치 — 뽑힌 야생이 파티 선두보다 약하면 이번 조우는 없던 일이다.
  if (guard.repelBelowLead && repelBlocksWildLevel(troopWildLevel(store.getCurrent(), picked.troopId, picked.level), monsterBattlePartyOf(store.getCurrent(), scene.session).party.find((monster) => (monster.currentHp ?? 1) > 0)?.level)) return;
  // 전투 시작(비동기). 전투가 끝날 때까지 맵 로직·입력을 잠근다 — 잠그지 않으면 전투
  // 오버레이 뒤에서 걸음이 계속 완료되어 게이지가 쌓이고 전투가 겹쳐 시작된다.
  void runRandomEncounterBattle(scene, picked.troopId, picked.level);
}

// runFieldSpawnEventBattle(playSceneFieldSpawns.ts) 과 같은 재진입 가드 계약이다.
async function runRandomEncounterBattle(scene: PlaySceneContext, troopId: string, enemyLevel?: number): Promise<void> {
  const session = scene.session;
  const previousInputEnabled = scene.inputEnabled;
  scene.running = true;
  scene.setInputEnabled(false);
  try {
    // 결과를 버리면 안 된다: battleResult 는 페이지 조건·분기의 SSOT 이고, 랜덤 인카운터는
    // canLose=false 라 패배가 곧 게임 오버다(sceneTestRunner 의 인카운터 경로와 같은 계약).
    const result = await scene.playBattle({ kind: "battleProcessing", troopId, canEscape: true, canLose: false, ...(enemyLevel !== undefined ? { enemyLevel } : {}) });
    if (result === null || scene.session !== session || scene.sys?.isActive() === false) return;
    session.battleResult = result;
    // 도망에 성공하면 몇 걸음은 다시 만나지 않는다(원작식). 무적 걸음은 세션에 저장된다.
    if (result === "escape") grantEscapeGrace(store.getCurrent(), session);
    if (result === "defeat") applyBattleDefeat(scene);
    // 적 그룹 「전투 뒤」 이벤트. 인카운터는 canLose=false 라 패배는 게임 오버 — 승리·도망만 돈다.
    else await runTroopAfterBattle(scene, troopId, result, () => scene.session === session);
  } catch (error) {
    if (!(error instanceof BattleAdmissionError)) throw error;
    if (scene.session === session && scene.sys?.isActive() !== false) {
      await showBattleAdmissionError(scene, error);
    }
  } finally {
    if (scene.session === session && !scene.battleAbortController && scene.sys?.isActive() !== false) {
      scene.running = false;
      scene.setInputEnabled(previousInputEnabled);
    }
  }
}

/** 필드 문장 한 줄(벌레퇴치가 끝났다 등). 다른 이벤트가 돌고 있으면 건너뛴다. */
async function showEncounterGuardNotice(scene: PlaySceneContext, body: string): Promise<void> {
  if (scene.running) return;
  const { runCommands } = await import("@/player/playSceneInterpreter");
  await runCommands(scene, [{ kind: "text", body }]);
}

// 전투 후/맵 진입 시 스텝 카운터 리셋(외부에서 호출 가능).
export function resetEncounterCounter(): void {
  encounterStepCounter = 0;
  encounterAccumulator = 0;
}

export function rollRandomEncounter(
  session: PlaySceneContext["session"],
  accumulator: number
): boolean {
  return accumulator >= 1000 || nextSessionRandom(session, "encounter") * 1000 < accumulator;
}

export function pickRandomEncounterTroop(
  session: PlaySceneContext["session"],
  troops: readonly string[]
): string | undefined {
  return troops[Math.floor(nextSessionRandom(session, "encounter") * troops.length)] ?? troops[0];
}
