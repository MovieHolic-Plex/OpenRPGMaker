import { terrainHeight, terrainBlocksProjectile, terrainLineOfSight, terrainVisionRange } from "@/project/terrainGameplay";
import { mapTileSize } from "@/project/tileGeometry";
import { runtimeMapWorldScale } from "@/player/runtimeViewScale";
import { canPayActionSkill } from "@/battle/action/skillEffects";
import { actionFieldSlow } from "./actionFieldSlow";
import { mountActionFeelTuner } from "./actionFeelTuner";
import { actionSkillCooldownRatio, applyActionFieldStatus, canCastActionProfile, castActionFieldProfile, clearActionSkills, markActionCast, updateActionSkills } from "./playSceneActionSkills";
import { normalizeActionSkillProfile } from "@/project/actionCombat";
import type { ActionSkillProfile } from "@/project/types";
import { actorOwnedSkillIds } from "@/project/growth/runtime";
import { store } from "@/project/store";
import { projectFontStack } from "@/project/fontRegistry";
import { findGiantBossCharsetAsset } from "@/assets/giantBossCharsets";
import { DEFAULT_ATTACK_COOLDOWN_MS, DEFAULT_PROJECTILE_SPEED_TILES_PER_SEC, isActionCombatMap, resolveActionCombatConfig, resolveRuntimeEnemyActionProfile } from "@/project/actionCombat";
import {
  cellInArc,
  expandRect,
} from "@/battle/action/hitbox";
import { enemyMeleeCells, telegraphAlpha } from "@/battle/action/areaPattern";
import { attackIsEligible, pickEnemyAttack } from "@/battle/action/enemyKit";
import { bufferAttackPress, createAttackBuffer, tickAttackBuffer } from "@/battle/action/attackWindow";
import { computeContactDamage, computeSwingDamage } from "@/battle/action/combatMath";
import { consumeHitstop } from "@/battle/action/hitstop";
import { canActInMode, resolveStaggerOnHit, tickStagger } from "@/battle/action/stagger";
import {
  applyBossPoiseDamage,
  BOSS_BREAK_DAMAGE_MULTIPLIER,
  BOSS_BREAK_DURATION_MS,
  BOSS_RIPOSTE_DAMAGE_MULTIPLIER,
  bossTempoScale,
  checkBossPhaseTransition,
  consumeBossRiposte,
  createBossRuntimeState,
  POISE_DAMAGE_FINISHER,
  POISE_DAMAGE_HEAVY,
  POISE_DAMAGE_LIGHT,
  POISE_DAMAGE_PARRY,
  POISE_DAMAGE_SKILL,
  tickBossRuntimeState,
} from "@/battle/action/bossPhase";
import {
  armStaminaRegenDelay,
  createEstusFlaskState,
  createSwingCommitmentState,
  currentCommitmentStatus,
  interruptCommitmentOnHit,
  interruptEstusDrink,
  resetSwingCommitment,
  resolveWeaponCommitmentFrames,
  startSwingCommitment,
  tickEstusDrink,
  tickStaminaRegen,
  tickSwingCommitment,
  tryRollCancelCommitment,
  tryStartEstusDrink,
} from "@/battle/action/commitment";
import { resolveKnockback } from "@/battle/action/knockback";
import { resolveDodgeStep } from "@/battle/action/dodge";
import {
  footHalfExtents,
  SUBTILE_PILLAR_OFFSET_Y,
  SUBTILE_PILLAR_RADIUS,
} from "@/battle/action/subtilePhysics";
import { readSceneSubtilePosition, triggerSceneSubtileDodgeRoll } from "@/player/subtileState";
import { reliefLiftPx, spriteReliefLiftPx } from "@/player/playSceneRelief";
import { resolvePlayerBody } from "@/project/playerFootprint";
import { reliefAllowsStep } from "@/project/relief/walk";
import { resolveCellCollisionShape } from "@/project/tilesetSubCollision";
import { GUARD_BREAK_DAMAGE_MULTIPLIER, guardedDamage, resolveGuardImpact, resolveGuardStep } from "@/battle/action/guard";
import {
  advanceGuardHoldWindow,
  BACKSTAB_DAMAGE_MULTIPLIER,
  COUNTER_DAMAGE_MULTIPLIER,
  evaluateActionDefense,
  PARRY_GROGGY_MS,
  SPEAR_TIP_DAMAGE_MULTIPLIER,
  WALL_SLAM_BONUS_MULTIPLIER,
} from "@/battle/action/parry";
import {
  advanceComboSwing,
  createComboTracker,
  effectiveWeaponReach,
  inferWeaponArchetype,
  isBehindFacing,
  isSpearTipSweetSpot,
  tickComboTracker,
  weaponSwingOverlapsBody,
  type ActionWeaponArchetype,
  type ComboStepSpec,
} from "@/battle/action/weaponArchetypes";
import { kiteBandForAttack } from "@/battle/action/kiting";
import { activeActionSkillId, cycleActionSkillSlot, resolveActionSkillSlots } from "@/battle/action/skillSlots";
import { advanceSkillCharge } from "@/battle/battleInputSequence";
import { shouldApplyContactDamage } from "@/battle/action/contact";
import { resolveHostileTarget, resolveNpcDamage, type FactionCombatantRef } from "@/battle/action/factionTargeting";
import {
  applyPlayerKillReputation,
  effectiveFactionStance,
} from "@/project/factionRuntime";
import {
  DEFAULT_ENEMY_FACTION_ID,
  factionAggression,
  isHittableByFaction,
  isProtectedFromNpcs,
  PLAYER_FACTION_ID,
  resolveFactionTable,
  stanceBarColor,
  willAttackOnSight,
} from "@/project/factions";
import { playAudioCommand } from "@/player/audio";
import { resolveFieldSpawnVictory, syncFieldSpawnEventsIntoMap } from "@/player/fieldSpawns";
import { recordFieldSpawnKill } from "@/player/playSceneFieldSpawns";
import { syncActorVitals } from "@/project/sessionVitals";
import { floorActorExperience, normalizeActorRecord } from "@/project/actorModel";
import { nextSessionRandom } from "@/project/session";
// 데미지 숫자·파티클·텔레그래프·스윙 아크는 **타일 중앙**(characterSpriteX)이 맞다 —
// 캐릭터 그림이 아니라 칸을 가리키는 표식이다. 적 스프라이트를 다시 놓는
// applyKnockback·startWindup·stepDash 만 발자국 중앙(footprintSpriteX)을 쓴다.
// 같은 파일에 둘이 섞여 있으니 일괄 치환은 오답이다.
import {
  characterDepth,
  characterSpriteX,
  characterSpriteY,
  footprintSpriteX,
  MAP_UPPER_LAYER_DEPTH,
} from "@/player/characterDepth";
import { footprintBounds, pointRect, rectsOverlap } from "@/project/footprint";
import { inBounds, isPassable } from "@/project/collision";
import { moveRuntimeEventPosition, runtimeEventViewsForMap } from "@/project/runtimeEventState";
import { monsterTypesForRecord, typeChartMultiplierForTypes } from "@/battle/typeChart";
import { applyActorLevelUp } from "@/player/battleRewardsToSession";
import { expForRewardActor, rewardActorIds } from "@/battle/rewardPolicy";
import { actorDerivedStats } from "@/battle/battleBattlers";
import { battleSkillMpCost } from "@/battle/battleSkillUse";
import { effectiveActorClassId } from "@/project/sessionClass";
import { effectiveActorEquipment } from "@/project/equipmentRules";
import { transitionItemState } from "@/project/itemTransitions";
import type { Dir, EnemyActionAttack, EnemyRecord, FootprintRect, Project } from "@/project/types";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import {
  ACTION_STAMINA_MAX,
  ACTION_STAMINA_REGEN_PER_SEC,
  ACTION_SWING_STAMINA_COST,
  PLAYER_COMBATANT_ID,
  RETALIATION_LATCH_MS,
  TARGET_RETARGET_MS,
  type ActionCombatSceneState,
  type ActionEnemyState,
} from "@/player/actionCombatTypes";
import { mountActionHud } from "@/player/actionHud";
import { redrawProjectileTrails, spawnHitSparks, spawnImpactSlash, spawnShockwaveRing } from "@/player/actionVfx";
import { updateActionAlliesForScene } from "@/player/actionAllies";
import {
  playDetachedWeaponSwing,
  spawnDodgeAfterimages,
  syncDetachedGuardShield,
  syncDetachedIdleWeapon,
} from "@/player/actionWeaponRig";
import { doorWalkInActive } from "@/player/playSceneDoorEntry";
import { placePlayerOnCurrentMap } from "@/player/playSceneMapCommands";
import {
  collectArenaExitTiles,
  dropBloodstainOnDeath,
  ensureInitialBonfireForScene,
  getSoulslikeSessionState,
  recordSoulslikeBonfire,
  tryReclaimBloodstain,
} from "@/player/soulslikeLoop";
import { restorePlayerBasePose, syncPlayerAutoPose } from "@/player/playerAutoPose";
import {
  resetCharacterLocomotion,
  syncCharacterLocomotion,
  triggerCharacterHurtJolt,
  triggerCharacterSwingPulse,
} from "@/player/characterLocomotion";
import type { ActionCombatObservation, ActionCombatOutcome } from "@/testing/actionCombatProof";

const combatObservers = new WeakMap<PlaySceneContext, Set<(entry: ActionCombatObservation) => void>>();

/** Explicit QA subscribers only; normal player frames allocate no observations. */
export function subscribeActionCombatObservations(
  scene: PlaySceneContext, receive: (entry: ActionCombatObservation) => void,
): () => void {
  if (scene.game.registry.get("qaInstrumentation") !== true) return () => {};
  let sequence = 0;
  const listener = (entry: ActionCombatObservation): void => receive({ ...entry, sequence: ++sequence });
  const listeners = combatObservers.get(scene) ?? new Set();
  listeners.add(listener);
  combatObservers.set(scene, listeners);
  return () => {
    listeners.delete(listener);
    if (listeners.size === 0) combatObservers.delete(scene);
  };
}

function observeCombat(
  scene: PlaySceneContext, outcome: ActionCombatOutcome, before: number, after: number,
  eventId?: string, attackId?: string,
): void {
  const listeners = combatObservers.get(scene);
  if (!listeners) return;
  const entry: ActionCombatObservation = {
    outcome, mapId: scene.map.id, sequence: 0, before, after,
    ...(eventId ? { eventId } : {}), ...(attackId ? { attackId } : {}),
  };
  for (const receive of listeners) receive(entry);
}

const ENEMY_FLASH_MS = 130;
const PLAYER_FLASH_MS = 200;
const SWING_VFX_MS = 185;
const COMBAT_DEPTH = MAP_UPPER_LAYER_DEPTH + 1;
const DASH_STEP_MS = 70;
// 히트스톱: 타격 순간 액션 전투 갱신만 아주 짧게 건너뛴다(게임 전체는 얼리지 않음).
const HITSTOP_HIT_ENEMY_MS = 70;
const HITSTOP_PLAYER_HURT_MS = 110;
// 넉백: 한 타일을 밀려나는 데 걸리는 시간. 히트스톱이 풀린 직후 튀듯 밀린다.
const KNOCKBACK_TWEEN_MS = 120;
// 사망 연출: 적이 같은 프레임에 사라지지 않고 흰 섬광 → 페이드로 꺼진다.
const DEATH_BEAT_MS = 220;
// 액션 전투 효과음 SE 리소스(EasyRPG RTP 사운드). 프로젝트에 해당 SE 가 없으면 resolveAudioSource 가 null 을 반환해 무음.
const SE_SWING_RESOURCE_ID = "easyrpg-sound-attack1";
const SE_HIT_ENEMY_RESOURCE_ID = "easyrpg-sound-blow2";
const SE_PLAYER_HURT_RESOURCE_ID = "easyrpg-sound-damage2";
// 생략된 aggroRange 에 대한 타깃 탐색 시야. fieldSpawns 의 sightRange 기본값과 맞췄다.
const DEFAULT_TARGET_SIGHT_RANGE = 8;

interface FillTintable {
  setTint?: (color: number) => { setTintMode?: (mode: number) => unknown } | void;
  setTintFill?: (color: number) => unknown;
}

function setFillTint(target: FillTintable | undefined | null, color: number): void {
  if (!target) return;
  if (typeof target.setTint === "function") {
    target.setTint(color)?.setTintMode?.(Phaser.TintModes.FILL);
  } else {
    target.setTintFill?.(color);
  }
}

export function isActionCombatSceneActive(scene: PlaySceneContext): boolean {
  return scene.actionCombatState !== null;
}

export function isActionPlayerMovementLocked(scene: PlaySceneContext): boolean {
  const state = scene.actionCombatState;
  if (!state) return false;
  if ((state.bonfireRespawnTimerMs ?? 0) > 0) return true;
  if (state.guardBreakMs > 0) return true;
  if (state.estus.drinkingRemainingMs > 0) return true;
  return currentCommitmentStatus(state.commitment).movementLocked;
}

export function canAimDuringActionStartup(scene: PlaySceneContext): boolean {
  const state = scene.actionCombatState;
  if (!state || state.guardBreakMs > 0 || state.estus.drinkingRemainingMs > 0) return false;
  const c = state.commitment;
  return c.phase === "startup" && c.frames !== null && c.phaseElapsedMs <= c.frames.startupMs * 0.45;
}

export function canRollCancelActionCommitment(scene: PlaySceneContext): boolean {
  const state = scene.actionCombatState;
  if (!state) return false;
  if ((state.bonfireRespawnTimerMs ?? 0) > 0 || state.guardBreakMs > 0 || state.estus.drinkingRemainingMs > 0) return false;
  if (state.dodgeIframesMs > 0 || state.dodgeRecoveryMs > 0) return false;
  return tryRollCancelCommitment(state.commitment);
}

/** 소울라이크 noCombatPause: 적대 액션 적이 교전 중일 때 ESC 상태 메뉴를 열어도 전투 시간이 흐른다. */
export function shouldKeepActionCombatLiveDuringMenu(scene: PlaySceneContext): boolean {
  const state = scene.actionCombatState;
  if (!state || !state.config.noCombatPause || scene.running) return false;
  const canvas = scene.game?.canvas;
  const root = canvas?.parentElement?.closest(".play-stage") ?? canvas?.ownerDocument;
  if (!root || root.querySelector("[data-testid='game-over-screen'], [data-testid='ending-screen']")) return false;
  if (!root.querySelector("[data-testid='main-menu']")) return false;
  for (const enemy of state.enemies.values()) {
    if (enemy.hp > 0 && !enemy.dying && (enemy.targetId === PLAYER_COMBATANT_ID || enemy.mode !== "combat")) {
      return true;
    }
  }
  return false;
}

/** 화톳불(축복) 휴식: 파티 전원 완전 회복 + 에스트 충전 + 리스폰 좌표 갱신 + 일반 적 부활. */
export function restAtActionBonfire(scene: PlaySceneContext, label?: string): void {
  const project = store.getCurrent();
  for (const actorId of scene.session.partyActorIds) {
    syncActorVitals(project, scene.session.actorVitals, actorId);
    const v = scene.session.actorVitals[actorId];
    if (v) {
      v.hp = v.maxHp;
      v.mp = v.maxMp;
    }
    if (scene.session.actorStateIds?.[actorId]) {
      scene.session.actorStateIds[actorId] = scene.session.actorStateIds[actorId]!.filter((s) => s !== "state_death");
    }
  }
  const cfg = scene.actionCombatState?.config ?? resolveActionCombatConfig(project);
  recordSoulslikeBonfire(
    scene.session,
    { mapId: scene.map.id, x: scene.tileX, y: scene.tileY, facing: scene.facing, label },
    cfg.estusMaxCharges,
  );
  const state = scene.actionCombatState;
  if (state) {
    state.stamina = ACTION_STAMINA_MAX;
    state.staminaRegenDelayMs = 0;
    state.guardBreakMs = 0;
    state.estus.maxCharges = cfg.estusMaxCharges;
    state.estus.charges = cfg.estusMaxCharges;
    state.estus.drinkingRemainingMs = 0;
    state.arenaBannerText = label ? `${label} — 화톳불 휴식 · 에스트 충전 완료` : "화톳불 휴식 · 에스트 플라스크 충전 완료";
    state.arenaBannerMs = 2400;
    state.lastHudSignature = "";
  }
}

export function initializeActionCombatForScene(scene: PlaySceneContext): void {
  destroyActionCombatVisuals(scene);
  const project = store.getCurrent();
  if (!isActionCombatMap(project, scene.map)) {
    scene.actionCombatState = null;
    scene.input_.setAttackMode(false);
    return;
  }
  const config = resolveActionCombatConfig(project);
  const estus = createEstusFlaskState(config.estusMaxCharges);
  const soulsSession = getSoulslikeSessionState(scene.session);
  if (config.estusMaxCharges > 0) {
    if (soulsSession.estusCharges === undefined) {
      soulsSession.estusCharges = config.estusMaxCharges;
    }
    estus.charges = Math.max(0, Math.min(config.estusMaxCharges, soulsSession.estusCharges));
  }
  if (config.bonfireRespawn) {
    ensureInitialBonfireForScene(project, scene.map, scene.session, scene.tileX, scene.tileY, scene.facing);
  }
  const state: ActionCombatSceneState = {
    config,
    factions: resolveFactionTable(project.factions),
    factionStanceOverrides: scene.session.factionStanceOverrides ??= {},
    enemies: new Map(),
    projectiles: [],
    projectileSerial: 0,
    playerIframesMs: 0,
    dodgeIframesMs: 0,
    dodgeRecoveryMs: 0,
    dodgeRollMs: 0,
    playerFlashMs: 0,
    swingCooldownMs: 0,
    combo: createComboTracker(),
    commitment: createSwingCommitmentState(),
    attackBuffer: createAttackBuffer(),
    stamina: ACTION_STAMINA_MAX,
    staminaRegenDelayMs: 0,
    guardBreakMs: 0,
    estus,
    guarding: false,
    guardHeldMs: -1,
    counterEmpowerMs: 0,
    parryFlashMs: 0,
    guardMultiplier: 1,
    skillSlotIds: [],
    activeSkillSlot: 0,
    hitstopMs: 0,
    lastHudSignature: "",
  };
  scene.actionCombatState = state;
  scene.input_.setAttackMode(true);
  refreshActionSkillSlots(scene, state);
  syncActionEnemiesForScene(scene);
  const hasBoss = [...state.enemies.values()].some((enemy) => enemy.bossState?.isBoss);
  const hostEl = scene.game?.canvas?.closest?.(".play-stage") ?? null;
  if (!state.hud && (config.hearts || config.stamina || config.estusMaxCharges > 0 || hasBoss || scene.map.actionArena)) {
    state.hud = mountActionHud(hostEl instanceof HTMLElement ? hostEl : null) ?? undefined;
    state.hud?.setHpVisible(config.hearts);
  }
  state.feelTuner = mountActionFeelTuner(
    scene,
    hostEl instanceof HTMLElement ? hostEl : null,
    () => spawnPracticeDummyForScene(scene),
  ) ?? undefined;
  updateActionHudModel(scene, state);
  state.projectileGraphics = scene.add.graphics();
  state.projectileGraphics.setDepth(COMBAT_DEPTH + 1);
  state.fogGateGraphics = scene.add.graphics();
  state.fogGateGraphics.setDepth(COMBAT_DEPTH + 1);
  state.bloodstainGraphics = scene.add.graphics();
  state.bloodstainGraphics.setDepth(characterDepth("same", 0) - 5);
  if (config.enemyHpBars !== "never") {
    state.barsGraphics = scene.add.graphics();
    state.barsGraphics.setDepth(COMBAT_DEPTH);
  }
}

function destroyActionCombatVisuals(scene: PlaySceneContext): void {
  const state = scene.actionCombatState;
  if (!state) return;
  for (const enemy of state.enemies.values()) cleanupEnemyVisuals(scene, enemy);
  clearActionSkills(scene);
  for (const projectile of state.projectiles) projectile.object.destroy();
  state.projectiles.length = 0;
  state.feelTuner?.destroy();
  state.hud?.destroy();
  state.barsGraphics?.destroy();
  state.projectileGraphics?.destroy();
  state.fogGateGraphics?.destroy();
  state.bloodstainGraphics?.destroy();
  state.debugGraphics?.destroy();
  syncDetachedGuardShield(scene, false);
  syncDetachedIdleWeapon(scene, false);
  resetCharacterLocomotion(scene);
  scene.player.clearTint();
  scene.actionCombatState = null;
  restorePlayerBasePose(scene);
}

export function updateActionCombatForScene(scene: PlaySceneContext, deltaMs: number): void {
  const state = scene.actionCombatState;
  if (!state) return;
  if (scene.running) {
    syncDetachedGuardShield(scene, false);
    syncDetachedIdleWeapon(scene, false);
    if (!scene.playerHop && !doorWalkInActive(scene)) {
      restorePlayerBasePose(scene);
      resetCharacterLocomotion(scene);
    }
    return;
  }
  // 히트스톱: 남은 시간이 있으면 이번 프레임 갱신을 건너뛴다(입력 큐는 막지 않음).
  const hitstop = consumeHitstop(state.hitstopMs, deltaMs);
  state.hitstopMs = hitstop.nextRemainingMs;
  if (hitstop.skipUpdate) return;
  if ((state.bonfireRespawnTimerMs ?? 0) > 0) {
    state.bonfireRespawnTimerMs = Math.max(0, (state.bonfireRespawnTimerMs ?? 0) - deltaMs);
    if (state.bonfireRespawnTimerMs === 0) {
      completeSoulslikeBonfireRespawn(scene, state);
      return;
    }
    updateActionHudModel(scene, state);
    return;
  }
  syncActionEnemiesForScene(scene);
  // 슬롯 순환 및 에스트 음용(H) 엣지는 이동/조사 경로가 아니라 여기서 바로 소모한다.
  if (scene.input_.consumeSkillCycleEdge()) cycleActionSkillSlotForScene(scene, state);
  if (scene.input_.consumeFlaskEdge?.()) tryDrinkActionEstusFlask(scene, state);
  const quickSlot = scene.input_.consumeQuickSkillSlot?.() ?? null;
  if (quickSlot !== null && !scene.map.farmableArea?.length) {
    refreshActionSkillSlots(scene, state);
    if (quickSlot >= 0 && quickSlot < state.skillSlotIds.length) {
      const targetSkillId = state.skillSlotIds[quickSlot];
      if (state.skillCharge && state.skillCharge.skillId !== targetSkillId) {
        state.skillCharge = undefined;
      }
      state.activeSkillSlot = quickSlot;
      tryActionSkillCast(scene);
    }
  }
  const tunerOpen = typeof document !== "undefined" && Boolean(document.querySelector(".action-feel-tuner-root.is-open"));
  if (!tunerOpen) {
    updateActionAlliesForScene(
      scene,
      state,
      deltaMs,
      (id) => enemyFractionalTilePosition(scene, id),
      (enemy, damage, x, y) => hitActionEnemy(scene, state, enemy, damage, x, y),
      () => {
        state.skillCharge = undefined;
        restorePlayerBasePose(scene);
        resetCharacterLocomotion(scene);
        refreshActionSkillSlots(scene, state);
      },
    );
  }
  updatePlayerGuard(scene, state, deltaMs);
  tickActionTimers(scene, state, deltaMs);
  updatePlayerDodge(scene, state, deltaMs);
  updateEnemyModes(scene, state, deltaMs);
  updateProjectiles(scene, state, deltaMs);
  updateActionSkills(scene, deltaMs, (id) => enemyFractionalTilePosition(scene, id),
    (enemy, profile, elementId) => hitProfileEnemy(scene, state, enemy, profile, elementId));
  applyContactDamage(scene, state);
  syncPlayerAutoPose(scene);
  syncCharacterLocomotion(scene, deltaMs);
  syncDetachedGuardShield(scene, state.guarding, state.parryFlashMs > 0);
  syncDetachedIdleWeapon(
    scene,
    state.dodgeIframesMs <= 0 && !state.skillCharge,
    deltaMs,
  );
  redrawProjectileTrails(scene, state.projectileGraphics, state.projectiles);
  redrawSoulslikeFieldOverlays(scene, state, deltaMs);
  redrawEnemyHpBars(scene, state);
  redrawDebugHitboxes(scene, state);
  updateActionHudModel(scene, state);
}

function shakeActionCamera(
  scene: PlaySceneContext,
  state: ActionCombatSceneState,
  durationMs: number,
  baseIntensity: number,
): void {
  const scale = (state.config.cameraShakePercent ?? 100) / 100;
  if (scale <= 0 || durationMs <= 0) return;
  scene.cameras?.main?.shake?.(durationMs, baseIntensity * scale);
}

function tickActionTimers(scene: PlaySceneContext, state: ActionCombatSceneState, deltaMs: number): void {
  state.playerIframesMs = Math.max(0, state.playerIframesMs - deltaMs);
  state.dodgeRollMs = Math.max(0, state.dodgeRollMs - deltaMs);
  state.counterEmpowerMs = Math.max(0, state.counterEmpowerMs - deltaMs);
  state.parryFlashMs = Math.max(0, state.parryFlashMs - deltaMs);
  state.guardBreakMs = Math.max(0, state.guardBreakMs - deltaMs);
  if (state.arenaBannerMs && state.arenaBannerMs > 0) {
    state.arenaBannerMs = Math.max(0, state.arenaBannerMs - deltaMs);
    if (state.arenaBannerMs === 0) state.arenaBannerText = undefined;
  }
  tickComboTracker(state.combo, deltaMs);

  // 소울라이크 3단 공격 커밋먼트(선딜 → 유효 판정 발화 → 발묶임 후딜) 진행.
  const commitOut = tickSwingCommitment(state.commitment, deltaMs);
  if (commitOut.triggerStrike) {
    executeCommittedActionCombatStrike(scene, state);
  }

  // 실시간 에스트 플라스크(H 키) 제자리 음용 타이머 진행.
  if (state.estus.drinkingRemainingMs > 0) {
    const project = store.getCurrent();
    const leadId = scene.session.partyActorIds[0];
    if (leadId) {
      syncActorVitals(project, scene.session.actorVitals, leadId);
      const vitals = scene.session.actorVitals[leadId];
      if (vitals && vitals.hp > 0) {
        const estusOut = tickEstusDrink(state.estus, deltaMs, state.config.estusHealPercent, vitals.maxHp);
        if (estusOut.completedHealAmount > 0) {
          const beforeHp = vitals.hp;
          vitals.hp = Math.min(vitals.maxHp, vitals.hp + estusOut.completedHealAmount);
          const actualHeal = vitals.hp - beforeHp;
          const tile = mapTileSize(scene.map);
          const pPos = playerFractionalTilePosition(scene);
          const wx = characterSpriteX(pPos.x, tile);
          const wy = characterSpriteY(pPos.y, tile) - 22;
          spawnShockwaveRing(scene, wx, wy + 12, { color: 0xffd166, maxRadiusPx: 26, durationMs: 260 });
          spawnDamageNumber(scene, wx, wy, `에스트 +${Math.max(1, actualHeal)}`, "#9be37e", true);
          playActionSe(SE_SWING_RESOURCE_ID);
          if (state.playerFlashMs <= 0) scene.player.clearTint();
        }
      }
    }
  }

  // 쿨다운 중 눌린 공격은 버퍼에 기록되고, 커밋먼트와 쿨다운이 모두 끝나는 프레임에 딱 한 번 발화한다.
  const cooldownBefore = state.swingCooldownMs;
  state.swingCooldownMs = Math.max(0, cooldownBefore - deltaMs);
  const buffered = tickAttackBuffer(state.attackBuffer, cooldownBefore, deltaMs);
  if (buffered.fired && !commitOut.movementLocked && state.guardBreakMs <= 0 && state.estus.drinkingRemainingMs <= 0) {
    performActionCombatSwing(scene, state);
  }
  if (state.config.staminaEnabled) {
    // 가드 유지·커밋먼트 발묶임·소울라이크 회피 무적·가드 브레이크 중에는 회복하지 않으며, 소비 직후 리젠 정지 지연(850ms/1400ms)을 지킨다.
    const before = state.stamina;
    const regenOut = tickStaminaRegen({
      stamina: state.stamina,
      staminaMax: ACTION_STAMINA_MAX,
      regenPerSec: state.config.staminaRegenPerSec ?? ACTION_STAMINA_REGEN_PER_SEC,
      regenDelayMs: state.staminaRegenDelayMs,
      deltaMs,
      blocked:
        state.guarding
        || (state.config.ruleset === "soulslike" && state.dodgeIframesMs > 0)
        || commitOut.movementLocked
        || state.guardBreakMs > 0,
    });
    state.stamina = regenOut.stamina;
    state.staminaRegenDelayMs = regenOut.regenDelayMs;
    if (state.stamina > before) observeCombat(scene, "stamina-recovered", before, state.stamina);
  }
  if (state.playerFlashMs > 0) {
    state.playerFlashMs = Math.max(0, state.playerFlashMs - deltaMs);
    if (state.playerFlashMs === 0 && state.estus.drinkingRemainingMs <= 0) scene.player.clearTint();
  }
  for (const enemy of state.enemies.values()) {
    if (enemy.bossState) {
      tickBossRuntimeState(enemy.bossState, deltaMs, { ruleset: state.config.ruleset });
    }
    if (enemy.groggyMs && enemy.groggyMs > 0) {
      enemy.groggyMs = Math.max(0, enemy.groggyMs - deltaMs);
    }
    if (enemy.flashMs > 0) {
      enemy.flashMs = Math.max(0, enemy.flashMs - deltaMs);
      if (enemy.flashMs === 0) scene.eventSprites.get(enemy.eventId)?.clearTint();
    }
    enemy.retargetMs = Math.max(0, enemy.retargetMs - deltaMs);
    if (enemy.forcedTargetMs > 0) {
      enemy.forcedTargetMs = Math.max(0, enemy.forcedTargetMs - deltaMs);
      if (enemy.forcedTargetMs === 0) enemy.forcedTargetId = undefined;
    }
  }
  checkSoulslikeBloodstainReclaim(scene, state);
}

function effectiveEnemyFootprint(
  authoredFootprint: import("@/project/types").CharacterFootprint,
  authoredPassRows: number,
  spriteId: string | undefined,
): { readonly footprint: import("@/project/types").CharacterFootprint; readonly passRows: number } {
  if (authoredFootprint.width === 1 && authoredFootprint.height === 1 && spriteId) {
    const giant = findGiantBossCharsetAsset(spriteId);
    if (giant) return { footprint: giant.footprint, passRows: giant.passRows };
  }
  return { footprint: authoredFootprint, passRows: authoredPassRows };
}

export function syncActionEnemiesForScene(scene: PlaySceneContext): void {
  const state = scene.actionCombatState;
  if (!state) return;
  if (scene.fieldSpawnState && state.fieldSpawnRuntime !== scene.fieldSpawnState) {
    for (const enemy of state.enemies.values()) {
      if (enemy.sourceKind !== "event") cleanupEnemyVisuals(scene, enemy);
    }
    for (const [id, enemy] of [...state.enemies.entries()]) {
      if (enemy.sourceKind !== "event") state.enemies.delete(id);
    }
    clearActionSkills(scene);
    for (const projectile of state.projectiles) projectile.object.destroy();
    state.projectiles.length = 0;
    state.fieldSpawnRuntime = scene.fieldSpawnState;
  }
  const project = store.getCurrent();
  const aliveIds = new Set<string>();

  if (scene.fieldSpawnState) {
    for (const entry of scene.fieldSpawnState.entries) {
      const spawnGraphicId = entry.spawn.graphic?.sprite?.id;
      for (const instance of entry.alive) {
        aliveIds.add(instance.eventId);
        if (state.enemies.has(instance.eventId)) continue;
        const record = resolveSpawnEnemyRecord(project, instance.troopId);
        if (!record) continue;
        const profile = resolveRuntimeEnemyActionProfile(record);
        const bossState = createBossRuntimeState(profile);
        const spriteKey = spawnGraphicId ?? scene.eventSprites?.get?.(instance.eventId)?.texture?.key;
        const { footprint, passRows } = effectiveEnemyFootprint(instance.footprint, instance.passRows, spriteKey);
        state.enemies.set(instance.eventId, {
          eventId: instance.eventId,
          enemyId: record.id,
          enemyName: record.name,
          sourceKind: "spawn",
          bossState,
          factionId: resolveSpawnFactionId(scene, instance.eventId, record),
          hp: record.stats.maxHp,
          maxHp: record.stats.maxHp,
          defense: record.stats.defense,
          contactDamage: profile.contactDamage,
          attack: record.stats.attack,
          exp: record.rewards.exp,
          actionAttack: profile.attack,
          attackKit: attackKitOf(profile),
          lastAttackIndex: -1,
          gold: record.rewards.gold,
          dropItemId: record.rewards.dropItemId,
          dropRatePercent: record.rewards.dropRatePercent,
          knockbackResist: profile.knockbackResist ?? (bossState?.isBoss ? 0.9 : 0),
          footprint,
          passRows,
          homeTile: {
            x: instance.x,
            y: instance.y,
            direction: scene.eventPositions[instance.eventId]?.direction ?? "down",
          },
          flashMs: 0,
          mode: "combat",
          modeTimerMs: 0,
          attackCooldownMs: 0,
          retargetMs: 0,
          forcedTargetMs: 0,
        });
        if (bossState?.isBoss && !state.hud) {
          const host = scene.game?.canvas?.closest?.(".play-stage") ?? null;
          state.hud = mountActionHud(host instanceof HTMLElement ? host : null) ?? undefined;
          state.hud?.setHpVisible(state.config?.hearts ?? false);
        }
      }
    }
  }

  // 일반 맵 이벤트 직접 바인딩(EventPage.actionEnemy): FieldSpawn 우회 없이 활성 페이지가 곧 실시간 적/보스가 된다.
  const hasDirectEventEnemies = Array.isArray(scene.map?.events)
    && scene.map.events.some((ev) => ev.pages?.some((page) => page.actionEnemy !== undefined));
  if (hasDirectEventEnemies) {
    const activeEventPageKeys = new Set<string>();
    for (const view of runtimeEventViewsForMap(project, scene.map, scene.session, scene.eventPositions)) {
      const binding = view.page?.actionEnemy;
      if (!binding || view.transparent || aliveIds.has(view.event.id)) continue;
      const pageId = view.page?.id ?? "";
      const defeatedKey = `${view.event.id}::${pageId}`;
      activeEventPageKeys.add(defeatedKey);
      if (state.defeatedEventPages?.has(defeatedKey)) {
        scene.eventSprites?.get?.(view.event.id)?.setVisible?.(false);
        const mover = scene.autonomousNPCs?.get?.(view.event.id);
        if (mover) {
          mover.actionFrozen = true;
          mover.activeMove = null;
        }
        continue;
      }
      const record = project.database.enemies.find((entry) => entry.id === binding.enemyId);
      if (!record) continue;
      aliveIds.add(view.event.id);
      const existing = state.enemies.get(view.event.id);
      if (existing) {
        if (existing.sourceKind === "event" && existing.eventPageId === pageId && existing.enemyId === binding.enemyId) {
          continue;
        }
        cleanupEnemyVisuals(scene, existing);
        state.enemies.delete(view.event.id);
      }
      const profile = resolveRuntimeEnemyActionProfile(record, binding.boss === true);
      const bossState = createBossRuntimeState(profile, binding.boss === true);
      const { footprint, passRows } = effectiveEnemyFootprint(view.footprint, view.passRows, view.sprite?.id);
      state.enemies.set(view.event.id, {
        eventId: view.event.id,
        enemyId: record.id,
        enemyName: record.name,
        sourceKind: "event",
        eventPageId: pageId,
        eventBinding: binding,
        bossState,
        factionId: binding.factionId ?? (record.factionId && record.factionId.length > 0 ? record.factionId : DEFAULT_ENEMY_FACTION_ID),
        hp: record.stats.maxHp,
        maxHp: record.stats.maxHp,
        defense: record.stats.defense,
        contactDamage: profile.contactDamage,
        attack: record.stats.attack,
        exp: record.rewards.exp,
        actionAttack: profile.attack,
        attackKit: attackKitOf(profile),
        lastAttackIndex: -1,
        gold: record.rewards.gold,
        dropItemId: record.rewards.dropItemId,
        dropRatePercent: record.rewards.dropRatePercent,
        knockbackResist: profile.knockbackResist ?? (bossState?.isBoss ? 1 : 0),
        footprint,
        passRows,
        homeTile: {
          x: view.x,
          y: view.y,
          direction: view.direction ?? "down",
        },
        flashMs: 0,
        mode: "combat",
        modeTimerMs: 0,
        attackCooldownMs: 0,
        retargetMs: 0,
        forcedTargetMs: 0,
      });
      if (bossState?.isBoss && !state.hud) {
        const host = scene.game?.canvas?.closest?.(".play-stage") ?? null;
        state.hud = mountActionHud(host instanceof HTMLElement ? host : null) ?? undefined;
        state.hud?.setHpVisible(state.config?.hearts ?? false);
      }
    }
    if (state.defeatedEventPages && state.defeatedEventPages.size > 0) {
      for (const key of [...state.defeatedEventPages]) {
        if (!activeEventPageKeys.has(key)) state.defeatedEventPages.delete(key);
      }
    }
  } else if (state.defeatedEventPages && state.defeatedEventPages.size > 0) {
    state.defeatedEventPages.clear();
  }

  for (const [eventId, enemy] of [...state.enemies.entries()]) {
    if (!aliveIds.has(eventId)) {
      cleanupEnemyVisuals(scene, enemy);
      state.enemies.delete(eventId);
    }
  }

  if (!state.arenaHadHostiles && state.factions && scene.map?.actionArena) {
    for (const enemy of state.enemies.values()) {
      if (enemy.hp > 0 && !enemy.dying && effectiveFactionStance(state.factions, state.factionStanceOverrides, enemy.factionId, PLAYER_FACTION_ID) < 0) {
        state.arenaHadHostiles = true;
        break;
      }
    }
  }
}

function attackKitOf(profile: EnemyRecord["actionProfile"]): readonly EnemyActionAttack[] {
  if (!profile?.attack) return [];
  return [profile.attack, ...(profile.extraAttacks ?? [])];
}

function resolveSpawnEnemyRecord(project: Project, troopId: string): EnemyRecord | undefined {
  const troop = project.database.troops.find((entry) => entry.id === troopId);
  const enemyId = troop?.members?.[0]?.enemyId ?? troop?.enemyIds[0];
  if (!enemyId) return undefined;
  return project.database.enemies.find((entry) => entry.id === enemyId);
}

// 진영 우선순위: 스폰 정의 > 적 레코드 > 예약 진영 enemy. 스폰 쪽이 이기는 이유는
// 같은 적 레코드를 산적/경비병 양쪽에 배치할 수 있어야 하기 때문이다.
function resolveSpawnFactionId(scene: PlaySceneContext, eventId: string, record: EnemyRecord): string {
  for (const entry of scene.fieldSpawnState?.entries ?? []) {
    if (!entry.alive.some((instance) => instance.eventId === eventId)) continue;
    if (entry.spawn.factionId !== undefined && entry.spawn.factionId.length > 0) return entry.spawn.factionId;
    break;
  }
  return record.factionId !== undefined && record.factionId.length > 0 ? record.factionId : DEFAULT_ENEMY_FACTION_ID;
}

// 전투원 스냅샷. 플레이어와 살아 있는 액션 적을 하나의 목록으로 합쳐 타깃 탐색에 넘긴다.
function combatantRefs(scene: PlaySceneContext, state: ActionCombatSceneState): FactionCombatantRef[] {
  const refs: FactionCombatantRef[] = [{
    id: PLAYER_COMBATANT_ID,
    factionId: PLAYER_FACTION_ID,
    x: scene.tileX,
    y: scene.tileY,
  }];
  for (const enemy of state.enemies.values()) {
    if (enemy.dying === true || enemy.hp <= 0) continue;
    const pos = enemyTilePosition(scene, enemy.eventId);
    if (!pos) continue;
    refs.push({ id: enemy.eventId, factionId: enemy.factionId, x: pos.x, y: pos.y });
  }
  return refs;
}

// 대상이 이번 프레임에 점유한 칸들. 플레이어는 이동 중 예약 칸 및 서브타일 위치를 포함한다.
function targetTiles(scene: PlaySceneContext, targetId: string): { x: number; y: number }[] {
  if (targetId === PLAYER_COMBATANT_ID) {
    const tiles = [{ x: scene.tileX, y: scene.tileY }];
    const sub = readSceneSubtilePosition(scene);
    if (sub) {
      const rx = Math.round(sub.x);
      const ry = Math.round(sub.y);
      if (!tiles.some((t) => t.x === rx && t.y === ry)) tiles.push({ x: rx, y: ry });
    } else if (scene.moving) {
      tiles.push({ x: scene.movingTo.x, y: scene.movingTo.y });
    }
    return tiles;
  }
  const pos = enemyTilePosition(scene, targetId);
  return pos ? [pos] : [];
}

function acquireEnemyTarget(
  scene: PlaySceneContext,
  state: ActionCombatSceneState,
  enemy: ActionEnemyState,
  pos: { x: number; y: number },
  refs: readonly FactionCombatantRef[]
): FactionCombatantRef | null {
  const cached = enemy.targetId === undefined
    ? undefined
    : refs.find((ref) => ref.id === enemy.targetId);
  // 예고한 공격은 예고한 자리에 떨어진다 — 선딜/돌진 중에는 대상을 바꾸지 않는다.
  if (enemy.mode === "windup" || enemy.mode === "dash") return cached ?? null;
  const cachedStillHostile = cached && (
    enemy.forcedTargetId === cached.id
    || willAttackOnSight(
      effectiveFactionStance(state.factions, state.factionStanceOverrides, enemy.factionId, cached.factionId),
      factionAggression(state.factions, enemy.factionId),
    )
  );
  if (enemy.retargetMs > 0 && cachedStillHostile && (enemy.forcedTargetId === cached.id || terrainLineOfSight(scene.map, pos, cached, store.getCurrent().tilesets[scene.map.tilesetId]))) return cached;
  enemy.retargetMs = TARGET_RETARGET_MS;
  const sightRange = scene.autonomousNPCs.get(enemy.eventId)?.sightRange ?? DEFAULT_TARGET_SIGHT_RANGE;
  const target = resolveHostileTarget({
    self: { id: enemy.eventId, factionId: enemy.factionId, x: pos.x, y: pos.y },
    candidates: refs.filter(ref => ref.id === enemy.forcedTargetId || terrainLineOfSight(scene.map, pos, ref, store.getCurrent().tilesets[scene.map.tilesetId])),
    table: state.factions,
    stanceOverrides: state.factionStanceOverrides,
    aggroRange: terrainVisionRange(scene.map, pos, sightRange),
    forcedTargetId: enemy.forcedTargetId,
  });
  enemy.targetId = target?.id;
  return target;
}

// 보복 래치. 태도가 중립이어도 맞은 쪽은 가해자를 노린다.
function latchRetaliation(victim: ActionEnemyState, attackerId: string): void {
  if (victim.eventId === attackerId) return;
  victim.forcedTargetId = attackerId;
  victim.forcedTargetMs = RETALIATION_LATCH_MS;
  victim.targetId = attackerId;
  victim.retargetMs = TARGET_RETARGET_MS;
}

// 적 공격의 단일 피해 출구. 대상이 플레이어면 기존 게이트를, NPC 면 NPC 전용 경로를 탄다.
function damageActionTarget(
  scene: PlaySceneContext,
  state: ActionCombatSceneState,
  attacker: ActionEnemyState,
  targetId: string,
  damage: number,
  fromTileX: number,
  fromTileY: number
): void {
  if (targetId === PLAYER_COMBATANT_ID) {
    damagePlayer(scene, state, damage, fromTileX, fromTileY, attacker.eventId,
      `${attacker.eventId}:${attacker.actionAttack?.kind}:${damage}:${fromTileX}:${fromTileY}`);
    return;
  }
  const victim = state.enemies.get(targetId);
  if (!victim) return;
  damageEnemyByNpc(scene, state, victim, attacker.eventId, damage);
}

// NPC 가 NPC 를 때린 결과. 플레이어 보상·처치 영속·킬 스위치는 일부러 건드리지 않는다 —
// 저작자의 진행 트리거가 앰비언트 싸움으로 저절로 켜지면 안 된다.
function damageEnemyByNpc(
  scene: PlaySceneContext,
  state: ActionCombatSceneState,
  victim: ActionEnemyState,
  attackerId: string,
  damage: number
): void {
  if (victim.dying === true) return;
  const pos = enemyTilePosition(scene, victim.eventId);
  const outcome = resolveNpcDamage({
    hp: victim.hp,
    damage,
    protectedFromNpcs: isProtectedFromNpcs(state.factions, victim.factionId),
  });
  victim.hp = outcome.hp;
  victim.flashMs = ENEMY_FLASH_MS;
  setFillTint(scene.eventSprites.get(victim.eventId), 0xffffff);
  if (pos) {
    spawnDamageNumber(scene, characterSpriteX(pos.x, mapTileSize(scene.map)), characterSpriteY(pos.y, mapTileSize(scene.map)) - 20, String(Math.max(0, Math.round(damage))), "#d7c7ff");
  }
  latchRetaliation(victim, attackerId);
  if (!outcome.died) {
    staggerActionEnemy(scene, victim);
    return;
  }
  victim.dying = true;
  playEnemyDeathBeat(scene, victim);
  cleanupEnemyVisuals(scene, victim);
  state.enemies.delete(victim.eventId);
  for (const other of state.enemies.values()) {
    if (other.targetId === victim.eventId) other.targetId = undefined;
    if (other.forcedTargetId === victim.eventId) {
      other.forcedTargetId = undefined;
      other.forcedTargetMs = 0;
    }
  }
  finalizeDefeatedEnemyWorldState(scene, state, victim);
}

// 보간 중인 적의 소수 타일 좌표. 라운딩 전 값이라 서브타일 겹침 판정에 쓴다.
function enemyFractionalTilePosition(scene: PlaySceneContext, eventId: string): { x: number; y: number } | null {
  const pos = scene.eventPositions[eventId];
  if (pos) {
    const mover = scene.autonomousNPCs.get(eventId);
    const move = mover?.activeMove;
    if (move && mover) {
      const progress = Math.min(1, move.elapsedMs / Math.max(1, mover.moveDurationMs));
      return {
        x: move.fromX + (move.toX - move.fromX) * progress,
        y: move.fromY + (move.toY - move.fromY) * progress,
      };
    }
    return { x: pos.x, y: pos.y };
  }
  if (!scene.fieldSpawnState) return null;
  for (const entry of scene.fieldSpawnState.entries) {
    const instance = entry.alive.find((candidate) => candidate.eventId === eventId);
    if (instance) return { x: instance.x, y: instance.y };
  }
  return null;
}

function enemyTilePosition(scene: PlaySceneContext, eventId: string): { x: number; y: number } | null {
  const pos = enemyFractionalTilePosition(scene, eventId);
  if (!pos) return null;
  return { x: Math.round(pos.x), y: Math.round(pos.y) };
}

/** 보간/서브타일 이동 중인 플레이어의 실시간 소수 타일 좌표(정지 중이면 정수 tileX/tileY). */
function playerFractionalTilePosition(scene: PlaySceneContext): { readonly x: number; readonly y: number } {
  const subtile = readSceneSubtilePosition(scene);
  if (subtile) return subtile;
  if (
    scene.moving
    && scene.movingFrom
    && scene.movingTo
    && typeof scene.moveProgress === "number"
    && Number.isFinite(scene.moveProgress)
  ) {
    const t = Math.max(0, Math.min(1, scene.moveProgress));
    return {
      x: scene.movingFrom.x + (scene.movingTo.x - scene.movingFrom.x) * t,
      y: scene.movingFrom.y + (scene.movingTo.y - scene.movingFrom.y) * t,
    };
  }
  return { x: scene.tileX, y: scene.tileY };
}

/**
 * 적의 **몸 사각**(정수 칸). 전투 판정 전부가 이것을 쓴다.
 * 발자국 없는 적은 앵커 한 칸이라 사각 판정이 곧 점 판정이다(항등).
 */
function enemyBodyRectAt(enemy: ActionEnemyState, x: number, y: number): FootprintRect {
  return footprintBounds(x, y, enemy.footprint);
}

// Shift 새 눌림 + 이동(또는 전용 회피 B/Ctrl)이 결합될 때 1회 버스트 회피 롤을 발동한다.
// 소울라이크 모드에서는 구르기 후딜(dodgeRecoveryMs) 동안 다음 회피가 잠기고 롤캐치에 노출된다.
function updatePlayerDodge(scene: PlaySceneContext, state: ActionCombatSceneState, deltaMs: number): void {
  const dodgeArmed = typeof scene.input_.isDodgeArmed === "function"
    ? scene.input_.isDodgeArmed()
    : scene.dashing;
  const canRollNow =
    state.guardBreakMs <= 0
    && state.estus.drinkingRemainingMs <= 0
    && (state.commitment.phase === "idle" || currentCommitmentStatus(state.commitment).canRollCancel);
  const requested =
    state.config.staminaEnabled
    && !state.guarding
    && canRollNow
    && dodgeArmed
    && scene.moving
    && scene.inputEnabled;
  const outcome = resolveDodgeStep({
    stamina: state.stamina,
    cost: state.config.dodgeStaminaCost,
    iframesMs: state.config.dodgeIframesMs,
    activeIframesMs: state.dodgeIframesMs,
    recoveryMs: state.config.dodgeRecoveryMs,
    activeRecoveryMs: state.dodgeRecoveryMs,
    deltaMs,
    requested,
  });
  const before = state.stamina;
  state.stamina = outcome.stamina;
  state.dodgeIframesMs = outcome.iframesRemainingMs;
  state.dodgeRecoveryMs = outcome.recoveryRemainingMs;
  if (outcome.started) {
    scene.input_.consumeDodgeArm?.();
    resetSwingCommitment(state.commitment);
    state.staminaRegenDelayMs = armStaminaRegenDelay(
      state.staminaRegenDelayMs,
      state.config.staminaRegenDelayMs,
      state.stamina,
    );
    state.dodgeRollMs = Math.min(260, Math.max(170, outcome.iframesRemainingMs));
    triggerSceneSubtileDodgeRoll(scene, scene.facing, state.dodgeRollMs + Math.round(state.config.dodgeRecoveryMs * 0.25));
    spawnDodgeAfterimages(scene);
  }
  if (state.stamina < before) observeCombat(scene, "stamina-spent", before, state.stamina);
}

// 홀드 가드 + 저스트 가드(패링) 입력 창 추적.
function updatePlayerGuard(scene: PlaySceneContext, state: ActionCombatSceneState, deltaMs: number): void {
  const requested = state.config.staminaEnabled && scene.inputEnabled && !scene.running && scene.input_.isGuardHeld();
  const outcome = resolveGuardStep({
    stamina: state.stamina,
    reductionPercent: state.config.guardDamageReductionPercent,
    drainPerSec: state.config.guardStaminaDrainPerSec,
    deltaMs,
    requested,
    dodging: state.dodgeIframesMs > 0 || state.dodgeRecoveryMs > 0,
    locked:
      state.guardBreakMs > 0
      || currentCommitmentStatus(state.commitment).movementLocked
      || state.estus.drinkingRemainingMs > 0,
  });
  state.stamina = outcome.stamina;
  state.guarding = outcome.guarding;
  state.guardMultiplier = outcome.damageMultiplier;
  state.guardHeldMs = advanceGuardHoldWindow(state.guardHeldMs, outcome.guarding && requested, deltaMs);
}

function applyContactDamage(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  const targets = [{ x: scene.tileX, y: scene.tileY }];
  if (scene.moving) targets.push({ x: scene.movingTo.x, y: scene.movingTo.y });
  for (const enemy of state.enemies.values()) {
    if (!canActInMode(enemy.mode)) continue;
    if (enemy.targetId !== PLAYER_COMBATANT_ID) continue;
    // 접촉 억까 방지: contactDamage: 0 으로 명시됐거나, 예고 공격(attackKit)이 있는데 별도 접촉 피해를
    // 저작하지 않은 무기형 적은 예고 없는 몸통 인접 피해를 주지 않는다.
    if (enemy.contactDamage === 0) continue;
    if (enemy.contactDamage === undefined && enemy.attackKit.length > 0) continue;
    const pos = enemyTilePosition(scene, enemy.eventId);
    if (!pos) continue;
    const moving = scene.autonomousNPCs.get(enemy.eventId)?.activeMove != null;
    if (!shouldApplyContactDamage({
      enemyTile: pos,
      enemyBody: enemyBodyRectAt(enemy, pos.x, pos.y),
      playerTiles: targets,
      mode: enemy.mode,
      moving,
    })) continue;
    const lead = leadActorStats(scene);
    if (!lead) return;
    const damage = computeContactDamage({
      contactDamage: enemy.contactDamage,
      enemyAttack: enemy.attack,
      defenderDefense: lead.defense,
    });
    damagePlayer(scene, state, damage, pos.x, pos.y);
    return;
  }
}

type PlayerDamageResult = "parry" | "dodged" | "damaged" | "ignored";

function damagePlayer(
  scene: PlaySceneContext, state: ActionCombatSceneState, damage: number,
  _fromTileX: number, _fromTileY: number, eventId?: string, attackId?: string,
): PlayerDamageResult {
  if (damage <= 0) return "ignored";
  if (state.playerIframesMs > 0) return "ignored";

  const defense = evaluateActionDefense({
    incomingDamage: damage,
    guarding: state.guarding,
    guardHeldMs: state.guardHeldMs,
    guardDamageFn: (raw) => guardedDamage(raw, state.guardMultiplier),
    dodgeIframesMs: state.dodgeIframesMs,
    dodgeTotalMs: Math.max(1, state.config.dodgeIframesMs),
    stamina: state.stamina,
    staminaMax: ACTION_STAMINA_MAX,
    parryWindowMs: state.config.parryWindowMs,
  });

  const pPos = playerFractionalTilePosition(scene);
  const tile = mapTileSize(scene.map);
  const playerWorldX = characterSpriteX(pPos.x, tile);
  const playerWorldY = characterSpriteY(pPos.y, tile) - 22;

  if (defense.kind === "dodge" || defense.kind === "perfect-dodge") {
    const hp = scene.session.actorVitals[scene.session.partyActorIds[0] ?? ""]?.hp;
    if (hp !== undefined && hp > 0) observeCombat(scene, "dodge-rejection", hp, hp, eventId, attackId);
    if (defense.kind === "perfect-dodge") {
      if (defense.stamina > state.stamina) {
        const beforeSt = state.stamina;
        state.stamina = defense.stamina;
        observeCombat(scene, "stamina-recovered", beforeSt, state.stamina);
      }
      state.counterEmpowerMs = Math.max(state.counterEmpowerMs, defense.empowerCounterMs);
      state.playerFlashMs = 130;
      setFillTint(scene.player, 0x7fe7ff);
      spawnDamageNumber(scene, playerWorldX, playerWorldY, "극한회피!", "#7fe7ff");
    }
    return "dodged";
  }

  if (defense.kind === "parry") {
    if (defense.stamina > state.stamina) {
      const beforeSt = state.stamina;
      state.stamina = defense.stamina;
      observeCombat(scene, "stamina-recovered", beforeSt, state.stamina);
    }
    state.counterEmpowerMs = Math.max(state.counterEmpowerMs, defense.empowerCounterMs);
    state.parryFlashMs = 200;
    state.playerFlashMs = 150;
    state.hitstopMs = Math.max(state.hitstopMs, Math.max(40, state.config.hitstopMs ?? 95));
    setFillTint(scene.player, 0xfff1a8);
    shakeActionCamera(scene, state, 75, 0.0045);
    playActionSe(SE_SWING_RESOURCE_ID);
    spawnDamageNumber(scene, playerWorldX, playerWorldY, "PARRY!", "#ffe680");
    spawnShockwaveRing(scene, playerWorldX, playerWorldY + 12, { color: 0xffe680, maxRadiusPx: 24, durationMs: 220 });
    if (eventId) {
      const attacker = state.enemies.get(eventId);
      if (attacker && !attacker.dying && attacker.hp > 0) {
        if (attacker.bossState) {
          const poiseRes = applyBossPoiseDamage(attacker.bossState, POISE_DAMAGE_PARRY, { ruleset: state.config.ruleset });
          if (poiseRes.triggeredBreak) {
            const breakMs = poiseRes.breakDurationMs || BOSS_BREAK_DURATION_MS;
            staggerActionEnemy(scene, attacker, breakMs);
            attacker.groggyMs = breakMs;
            const bPos = enemyTilePosition(scene, attacker.eventId);
            if (bPos) {
              const bx = characterSpriteX(bPos.x, tile);
              const by = characterSpriteY(bPos.y, tile) - 24;
              spawnDamageNumber(scene, bx, by, "BREAK!", "#ffcf5c");
              spawnShockwaveRing(scene, bx, by + 12, { color: 0xffcf5c, maxRadiusPx: 38, durationMs: 340 });
            }
          } else if (attacker.bossState.brokenMs <= 0) {
            staggerActionEnemy(scene, attacker, Math.round(PARRY_GROGGY_MS * 0.5));
          }
        } else {
          staggerActionEnemy(scene, attacker, PARRY_GROGGY_MS);
          attacker.groggyMs = PARRY_GROGGY_MS;
        }
      }
    }
    return "parry";
  }

  let dealt = defense.damageDealt;
  let guardBrokenNow = false;
  if (defense.kind === "guard" && state.config.ruleset === "soulslike") {
    const beforeSt = state.stamina;
    const impact = resolveGuardImpact({
      stamina: state.stamina,
      incomingDamage: damage,
      reductionPercent: state.config.guardDamageReductionPercent,
      stability: leadShieldStability(scene, state),
    });
    state.stamina = impact.nextStamina;
    if (state.stamina < beforeSt) observeCombat(scene, "stamina-spent", beforeSt, state.stamina);
    state.staminaRegenDelayMs = armStaminaRegenDelay(
      state.staminaRegenDelayMs,
      state.config.staminaRegenDelayMs,
      state.stamina,
    );
    dealt = impact.damageDealt;
    if (impact.guardBroken) {
      guardBrokenNow = true;
      state.guardBreakMs = impact.guardBreakMs;
      state.guarding = false;
      shakeActionCamera(scene, state, 190, 0.019);
      spawnShockwaveRing(scene, playerWorldX, playerWorldY + 12, { color: 0xff595e, maxRadiusPx: 34, durationMs: 320 });
    }
  }

  let rollCaught = false;
  let drinkInterrupted = false;
  if (defense.kind === "hit") {
    rollCaught = state.dodgeRecoveryMs > 0 && state.dodgeIframesMs <= 0;
    const commitHit = interruptCommitmentOnHit(state.commitment);
    drinkInterrupted = interruptEstusDrink(state.estus);
    const vulnMult = state.guardBreakMs > 0 ? GUARD_BREAK_DAMAGE_MULTIPLIER : 1;
    const armorMult = 1 - commitHit.hyperArmorReduction;
    dealt = Math.max(1, Math.round(dealt * vulnMult * armorMult));
  }

  if (dealt <= 0) return "ignored";
  const project = store.getCurrent();
  const leadId = scene.session.partyActorIds[0];
  if (!leadId) return "ignored";
  syncActorVitals(project, scene.session.actorVitals, leadId);
  const vitals = scene.session.actorVitals[leadId];
  if (!vitals || vitals.hp <= 0) return "ignored";
  const before = vitals.hp;
  vitals.hp = Math.max(0, vitals.hp - dealt);
  observeCombat(scene, "player-damage", before, vitals.hp, eventId, attackId);
  state.playerIframesMs = state.config.playerIframesMs;
  state.playerFlashMs = PLAYER_FLASH_MS;
  state.hitstopMs = Math.max(state.hitstopMs, state.config.hurtHitstopMs ?? HITSTOP_PLAYER_HURT_MS);
  triggerCharacterHurtJolt(scene, _fromTileX, _fromTileY);
  setFillTint(scene.player, guardBrokenNow ? 0xff4444 : state.guarding ? 0x88bbff : 0xff7777);
  shakeActionCamera(scene, state, 90, 0.006);
  playActionSe(SE_PLAYER_HURT_RESOURCE_ID);
  // noCombatPause 중 상태 메뉴가 열려 있을 때 피격당하면 즉시 메뉴를 닫아 전투 화면으로 복귀시킨다.
  if (state.config.noCombatPause && typeof window !== "undefined") {
    const root = scene.game?.canvas?.parentElement?.closest(".play-stage") ?? scene.game?.canvas?.ownerDocument;
    if (root?.querySelector("[data-testid='main-menu']")) {
      window.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    }
  }
  const hurtTag = guardBrokenNow
    ? `GUARD BREAK! -${dealt}`
    : drinkInterrupted
      ? `음용 차단! -${dealt}`
      : rollCaught
        ? `ROLL CATCH! -${dealt}`
        : `-${dealt}`;
  const hurtColor = guardBrokenNow ? "#ff8a80" : state.guarding ? "#9bd0ff" : "#ff6655";
  spawnDamageNumber(scene, playerWorldX, playerWorldY, hurtTag, hurtColor, guardBrokenNow || rollCaught);
  if (vitals.hp <= 0) killPartyForActionCombat(scene);
  return "damaged";
}

function killPartyForActionCombat(scene: PlaySceneContext): void {
  const state = scene.actionCombatState;
  if (state?.config.bonfireRespawn) {
    beginSoulslikeDeathAndBonfireRespawn(scene, state);
    return;
  }
  const project = store.getCurrent();
  for (const actorId of scene.session.partyActorIds) {
    syncActorVitals(project, scene.session.actorVitals, actorId);
    const vitals = scene.session.actorVitals[actorId];
    if (vitals) vitals.hp = 0;
    scene.session.actorStateIds ??= {};
    const states = new Set(scene.session.actorStateIds[actorId] ?? []);
    states.add("state_death");
    scene.session.actorStateIds[actorId] = [...states];
  }
  scene.showGameOverScreen("몬스터에게 쓰러졌습니다.");
}

export function tryActionCombatSwing(scene: PlaySceneContext): void {
  const state = scene.actionCombatState;
  if (!state || scene.running || !scene.inputEnabled) return;
  if ((state.bonfireRespawnTimerMs ?? 0) > 0 || state.guardBreakMs > 0 || state.estus.drinkingRemainingMs > 0) return;
  // 커밋먼트 진행 중이거나 쿨다운 중 입력은 버퍼에 기록해 두면 종료 프레임에 한 번 발화한다.
  if (state.swingCooldownMs > 0 || currentCommitmentStatus(state.commitment).movementLocked) {
    bufferAttackPress(state.attackBuffer);
    return;
  }
  performActionCombatSwing(scene, state);
}

function performActionCombatSwing(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  if (state.guardBreakMs > 0 || state.estus.drinkingRemainingMs > 0 || state.dodgeIframesMs > 0 || state.dodgeRecoveryMs > 0) return;
  const swingCost = state.config.swingStaminaCost ?? ACTION_SWING_STAMINA_COST;
  if (state.config.staminaEnabled && state.stamina < swingCost) return;
  const lead = leadActorSwingProfile(scene);
  if (!lead) return;
  const step = advanceComboSwing(state.combo, lead.archetype, lead.cooldownMs);
  const frames = resolveWeaponCommitmentFrames(
    lead.archetype,
    step,
    { startupMs: lead.startupMs, activeMs: lead.activeMs, recoveryMs: lead.recoveryMs },
    lead.cooldownMs,
    state.config.ruleset,
  );
  state.swingCooldownMs = frames.totalMs;
  if (state.config.staminaEnabled) {
    const before = state.stamina;
    state.stamina = Math.max(0, state.stamina - swingCost);
    state.staminaRegenDelayMs = armStaminaRegenDelay(
      state.staminaRegenDelayMs,
      state.config.staminaRegenDelayMs,
      state.stamina,
    );
    observeCombat(scene, "stamina-spent", before, state.stamina);
  }

  const started = startSwingCommitment(state.commitment, lead.archetype, step, frames);
  if (!started.strikeImmediately) {
    // 소울라이크 선딜(startupMs) 구간: 이동이 잠긴 채 무기를 뒤로 당기는 예비 동작을 먼저 보여준다.
    state.playerFlashMs = Math.min(110, frames.startupMs);
    setFillTint(scene.player, 0xffe8b3);
    syncPlayerAutoPose(scene);
    syncCharacterLocomotion(scene, 0);
    return;
  }

  executeCommittedActionCombatStrike(scene, state);
}

function executeCommittedActionCombatStrike(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  const lead = leadActorSwingProfile(scene);
  if (!lead) return;
  const step = state.commitment.step ?? state.combo.lastStep ?? advanceComboSwing(state.combo, lead.archetype, lead.cooldownMs);
  const pPos = playerFractionalTilePosition(scene);
  flashSwingArc(scene, scene.facing, lead.range, lead.archetype, step, pPos);
  pulsePlayerSwing(scene, step, scene.facing, lead.archetype, state.swingCooldownMs);
  syncPlayerAutoPose(scene);
  syncCharacterLocomotion(scene, 0);
  playDetachedWeaponSwing(scene, scene.facing, lead.archetype, step, Math.min(240, Math.max(135, state.swingCooldownMs)));
  playActionSe(SE_SWING_RESOURCE_ID);
  const project = store.getCurrent();
  const isSouls = state.config.ruleset === "soulslike";
  const counterActive = state.counterEmpowerMs > 0;
  const counterMult = counterActive ? (state.config.counterMultiplier ?? COUNTER_DAMAGE_MULTIPLIER) : 1;
  const stepDamageMult = step.finisher && lead.finisherMultiplier !== undefined
    ? lead.finisherMultiplier
    : step.damageMultiplier;
  let landedAnyMelee = false;

  for (const enemy of [...state.enemies.values()]) {
    const pos = enemyFractionalTilePosition(scene, enemy.eventId);
    if (!pos || !weaponSwingOverlapsBody(lead.archetype, scene.facing, pPos.x, pPos.y, lead.range, pos.x, pos.y, enemy.footprint)) continue;
    landedAnyMelee = true;
    const base = computeSwingDamage({
      attackerAttack: lead.attack,
      defenderDefense: enemy.defense,
      bonus: lead.damageBonus,
      rand: () => nextSessionRandom(scene.session, "battle"),
    });
    const enemyFacing = scene.eventPositions[enemy.eventId]?.direction ?? "down";
    const backstab = lead.archetype === "dagger" && isBehindFacing(pPos.x, pPos.y, pos.x, pos.y, enemyFacing);
    const spearTip = lead.archetype === "spear" && isSpearTipSweetSpot(pPos.x, pPos.y, pos.x, pos.y, lead.range);
    const bossBroken = (enemy.bossState?.brokenMs ?? 0) > 0;
    const parriedGroggy = !bossBroken && (enemy.groggyMs ?? 0) > 0;
    const closeEnoughForRiposte = Math.hypot(pos.x - pPos.x, pos.y - pPos.y) <= Math.max(1.85, enemy.footprint.width + 0.65);

    let riposteTriggered = false;
    let groggyMult = 1;
    if (isSouls && closeEnoughForRiposte && (bossBroken || parriedGroggy)) {
      if (bossBroken && enemy.bossState) {
        consumeBossRiposte(enemy.bossState);
      }
      enemy.groggyMs = 0;
      riposteTriggered = true;
      groggyMult = BOSS_RIPOSTE_DAMAGE_MULTIPLIER;
    } else if (bossBroken) {
      groggyMult = BOSS_BREAK_DAMAGE_MULTIPLIER;
    } else if (parriedGroggy) {
      groggyMult = 1.35;
    }

    const posMult = (backstab ? BACKSTAB_DAMAGE_MULTIPLIER : 1) * (spearTip ? SPEAR_TIP_DAMAGE_MULTIPLIER : 1);
    const typeMult = typeChartMultiplierForTypes(project, lead.elementId, [], monsterTypesForRecord(project, enemy.enemyId));
    const damage = Math.max(1, Math.round(base * stepDamageMult * counterMult * groggyMult * posMult * typeMult));
    const tag = riposteTriggered
      ? "치명 일격!"
      : bossBroken
        ? "BREAK"
        : counterActive
          ? "COUNTER!"
          : backstab
            ? "BACKSTAB!"
            : spearTip
              ? "CRITICAL!"
              : undefined;
    const heavyWallSlam = riposteTriggered || lead.archetype === "heavy" || step.finisher;
    const defaultPoise = lead.archetype === "heavy"
      ? POISE_DAMAGE_HEAVY
      : step.finisher
        ? POISE_DAMAGE_FINISHER
        : POISE_DAMAGE_LIGHT;
    const poiseDamage = riposteTriggered
      ? 0
      : lead.poiseDamage !== undefined
        ? Math.round(lead.poiseDamage * (step.finisher ? 1.45 : 1))
        : defaultPoise;
    if (riposteTriggered) {
      state.hitstopMs = Math.max(state.hitstopMs, 165);
      const tile = mapTileSize(scene.map);
      spawnShockwaveRing(scene, characterSpriteX(pos.x, tile), characterSpriteY(pos.y, tile) - 12, {
        color: 0xff4d6d,
        maxRadiusPx: 46,
        durationMs: 360,
      });
    }
    const before = enemy.hp;
    hitActionEnemy(scene, state, enemy, damage, pos.x, pos.y, {
      tag,
      heavyWallSlam,
      poiseDamage,
      knockbackScale: lead.knockbackScale,
    });
    if (enemy.hp < before) observeCombat(scene, "swing-hit", before, enemy.hp, enemy.eventId);
  }

  // 원거리 무기(활·석궁·마법봉)는 근접 적이 안 닿았을 때 정면으로 화살/마력탄을 쏜다.
  if (lead.archetype === "ranged" && !landedAnyMelee && state.projectiles.length < 128) {
    const dir = dirDelta(scene.facing);
    const boltBase = computeSwingDamage({
      attackerAttack: lead.attack,
      defenderDefense: 0,
      bonus: lead.damageBonus,
      rand: () => nextSessionRandom(scene.session, "battle"),
    });
    spawnProjectileFrom(scene, state, {
      faction: "player",
      ownerId: PLAYER_COMBATANT_ID,
      ownerFactionId: PLAYER_FACTION_ID,
      x: pPos.x,
      y: pPos.y,
      dirX: dir.x,
      dirY: dir.y,
      speedTilesPerSec: 11,
      damage: Math.max(1, Math.round(boltBase * stepDamageMult * counterMult)),
      elementId: lead.elementId,
      maxRangeTiles: Math.max(6, lead.range),
      color: step.finisher ? 0xffe07d : 0x8be0ff,
    });
    landedAnyMelee = true;
  }

  if (counterActive && landedAnyMelee) {
    state.counterEmpowerMs = 0;
  }
}

/**
 * 홀드 차지 진행. 스킬 키를 떼는 순간 누른 시간의 chargeTiers 배율로 발동한다.
 * 차지 중이 아니면 아무 일도 하지 않는다(chargeTiers 없는 스킬은 누르는 즉시 발동 — 기존과 같다).
 */
export function updateActionSkillCharge(scene: PlaySceneContext, deltaMs: number, held: boolean): void {
  const state = scene.actionCombatState;
  const charge = state?.skillCharge;
  if (!state || !charge) return;
  if (charge.actorId && scene.session.partyActorIds[0] !== charge.actorId) {
    state.skillCharge = undefined;
    return;
  }
  const skill = store.getCurrent().database.skills.find((entry) => entry.id === charge.skillId);
  const multiplier = advanceSkillCharge(charge, skill?.actionSkill?.chargeTiers, deltaMs, held);
  if (multiplier === undefined) return;
  const chargedSkillId = charge.skillId;
  state.skillCharge = undefined;
  tryActionSkillCast(scene, multiplier, chargedSkillId);
}

export function tryActionSkillCast(scene: PlaySceneContext, chargeMultiplier?: number, explicitSkillId?: string): void {
  const state = scene.actionCombatState;
  if (!state || scene.running || !scene.inputEnabled) return;
  const project = store.getCurrent();
  const leadId = scene.session.partyActorIds[0];
  if (!leadId) return;
  syncActorVitals(project, scene.session.actorVitals, leadId);
  const vitals = scene.session.actorVitals[leadId];
  if (!vitals) return;
  // 예전에는 배운 스킬 중 actionSkill 이 붙은 맨 앞 하나만 find 로 집어 나머지는 닿지 않았다.
  // 지금은 슬롯 목록을 재해석하고 **활성 슬롯**(차지 발동이면 차지 시작 당시 skillId)을 쓴다.
  refreshActionSkillSlots(scene, state);
  const skillId = explicitSkillId
    ? (state.skillSlotIds.includes(explicitSkillId) ? explicitSkillId : undefined)
    : activeActionSkillId(state.skillSlotIds, state.activeSkillSlot);
  if (!skillId) return;
  const skill = project.database.skills.find((entry) => entry.id === skillId);
  if (!skill?.actionSkill) return;
  const normalized = normalizeActionSkillProfile(skill.actionSkill);
  if (!normalized || vitals.hp <= 0 || !canCastActionProfile(scene, normalized)) return;
  // 차지 단계가 있는 스킬은 누르는 순간 차지를 시작하고, 떼는 순간(updateActionSkillCharge) 발동한다.
  if (normalized.chargeTiers && chargeMultiplier === undefined) {
    state.skillCharge = { skillId, actorId: leadId, heldMs: 0 };
    return;
  }
  const profile = chargeMultiplier && chargeMultiplier !== 1
    ? { ...normalized, damage: Math.max(1, Math.round(normalized.damage * chargeMultiplier)) }
    : normalized;
  if (profile.kind === "projectile" && state.projectiles.length >= 128) return;
  const mpCost = battleSkillMpCost(skill, vitals.maxMp);
  const ammo = profile.itemCost;
  if (!canPayActionSkill(vitals.mp, mpCost, scene.session.inventory, ammo)) return;
  vitals.mp -= mpCost;
  if (ammo) commitItemRemoval(project, scene, ammo.itemId, ammo.amount);
  markActionCast(scene, profile);
  if (profile.kind !== "projectile") {
    flashSwingArc(scene, scene.facing, profile.kind === "melee" ? profile.range : 1);
    playActionSe(SE_SWING_RESOURCE_ID);
    castActionFieldProfile(scene, profile, skill.elementId, (id) => enemyFractionalTilePosition(scene, id),
      (enemy, effect, elementId) => hitProfileEnemy(scene, state, enemy, effect, elementId));
    return;
  }
  const dir = dirDelta(scene.facing);
  const pPos = playerFractionalTilePosition(scene);
  spawnProjectileFrom(scene, state, {
    faction: "player",
    ownerId: PLAYER_COMBATANT_ID,
    ownerFactionId: PLAYER_FACTION_ID,
    x: pPos.x,
    y: pPos.y,
    dirX: dir.x,
    dirY: dir.y,
    fieldStatus: profile.fieldStatus,
    speedTilesPerSec: profile.speedTilesPerSec ?? DEFAULT_PROJECTILE_SPEED_TILES_PER_SEC,
    damage: profile.damage,
    elementId: skill.elementId,
    maxRangeTiles: profile.range,
    color: 0x66ccff,
  });
}

function hitProfileEnemy(scene: PlaySceneContext, state: ActionCombatSceneState, enemy: ActionEnemyState,
  profile: ActionSkillProfile, elementId?: string): boolean {
  if (enemy.hp <= 0 || enemy.dying || !isHittableByFaction(effectiveFactionStance(state.factions,
    state.factionStanceOverrides, PLAYER_FACTION_ID, enemy.factionId))) return false;
  const pos = enemyTilePosition(scene, enemy.eventId);
  if (!pos) return false;
  const breakMult = (enemy.bossState?.brokenMs ?? 0) > 0 ? BOSS_BREAK_DAMAGE_MULTIPLIER : 1;
  const multiplier = typeChartMultiplierForTypes(store.getCurrent(), elementId, [], monsterTypesForRecord(store.getCurrent(), enemy.enemyId));
  hitActionEnemy(scene, state, enemy, Math.max(1, Math.round(profile.damage * multiplier * breakMult)), pos.x, pos.y, { poiseDamage: POISE_DAMAGE_SKILL });
  applyActionFieldStatus(scene, enemy, profile);
  return true;
}

// 주인공이 배운 스킬 id 목록(레벌/클래스 오버라이드 반영).
function leadLearnedSkillIds(scene: PlaySceneContext, project: Project, leadId: string): readonly string[] {
  const actor = project.database.actors.find((entry) => entry.id === leadId);
  if (!actor) return [];
  return actorOwnedSkillIds(project, scene.session, leadId);
}

// 배운 스킬 → 액션 슬롯 재해석. 슬롯이 줄어들어 활성 인덱스가 범위를 벗어나면 0 번으로 스냅된다.
function refreshActionSkillSlots(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  const project = store.getCurrent();
  const leadId = scene.session.partyActorIds[0];
  const learned = leadId ? leadLearnedSkillIds(scene, project, leadId) : [];
  state.skillSlotIds = resolveActionSkillSlots(learned, (skillId) => (
    project.database.skills.find((entry) => entry.id === skillId)?.actionSkill != null
  ));
  if (state.activeSkillSlot >= state.skillSlotIds.length) state.activeSkillSlot = 0;
}

function cycleActionSkillSlotForScene(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  refreshActionSkillSlots(scene, state);
  const nextSlot = cycleActionSkillSlot(state.activeSkillSlot, state.skillSlotIds.length);
  if (nextSlot !== state.activeSkillSlot) {
    state.skillCharge = undefined;
  }
  state.activeSkillSlot = nextSlot;
}

/** HUD 표시용 슬롯 이름. 스킬 레코드가 사라지면 id 를 그대로 보여준다. */
function actionSkillSlotNames(project: Project, slotIds: readonly string[]): string[] {
  return slotIds.map((id) => project.database.skills.find((entry) => entry.id === id)?.name ?? id);
}

interface HitEnemyOptions {
  readonly tag?: string;
  readonly heavyWallSlam?: boolean;
  readonly poiseDamage?: number;
  readonly knockbackScale?: number;
}

function hitActionEnemy(
  scene: PlaySceneContext,
  state: ActionCombatSceneState,
  enemy: ActionEnemyState,
  damage: number,
  tileX: number,
  tileY: number,
  options?: HitEnemyOptions,
): void {
  // 이미 사망 연출에 들어간 적은 다시 맞지 않는다(보상 이중 지급 방지).
  if (enemy.dying) return;
  if ((enemy.bossState?.roarMs ?? 0) > 0) return;
  const tile = mapTileSize(scene.map);
  const worldX = characterSpriteX(tileX, tile);
  const worldY = characterSpriteY(tileY, tile) - 16;
  const hpBefore = enemy.hp;
  enemy.hp = Math.max(0, enemy.hp - damage);
  enemy.flashMs = ENEMY_FLASH_MS;
  const heavyImpact = Boolean(options?.heavyWallSlam || options?.tag);
  const baseHitstop = state.config.hitstopMs ?? HITSTOP_HIT_ENEMY_MS;
  const appliedHitstop = baseHitstop > 0 ? (heavyImpact ? Math.round(baseHitstop * 1.4) : baseHitstop) : 0;
  state.hitstopMs = Math.max(state.hitstopMs, appliedHitstop);

  const pPos = playerFractionalTilePosition(scene);
  const rawDx = tileX - pPos.x;
  const rawDy = tileY - pPos.y;
  const rawLen = Math.hypot(rawDx, rawDy);
  const fallbackDir = dirDelta(scene.facing);
  const hitDirX = rawLen > 0.05 ? rawDx / rawLen : fallbackDir.x;
  const hitDirY = rawLen > 0.05 ? rawDy / rawLen : fallbackDir.y;

  setFillTint(scene.eventSprites.get(enemy.eventId), 0xffffff);
  shakeActionCamera(scene, state, heavyImpact ? 130 : 90, heavyImpact ? 0.0155 : 0.0095);
  playActionSe(SE_HIT_ENEMY_RESOURCE_ID);
  spawnHitSparks(scene, worldX, worldY, heavyImpact ? 0xff9e44 : 0xffe680, heavyImpact ? 12 : 9);
  spawnImpactSlash(scene, worldX, worldY, hitDirX, hitDirY, {
    color: heavyImpact ? 0xff9e44 : 0x8be4ff,
    heavy: heavyImpact,
  });
  if (heavyImpact) {
    spawnShockwaveRing(scene, worldX, worldY + 2, { color: 0xffb347, maxRadiusPx: 24, durationMs: 210 });
  }
  const labelText = options?.tag ? `${options.tag} ${damage}` : String(damage);
  const labelColor = options?.tag ? "#fff3b0" : heavyImpact ? "#ffb84d" : "#ffe066";
  spawnDamageNumber(scene, worldX, worldY - 6, labelText, labelColor, heavyImpact);
  latchRetaliation(enemy, PLAYER_COMBATANT_ID);

  if (enemy.hp > 0) {
    let skipStagger = false;
    if (enemy.bossState) {
      const phaseCheck = checkBossPhaseTransition(enemy.bossState, enemy.hp, enemy.maxHp);
      if (phaseCheck.transitioned) {
        shakeActionCamera(scene, state, 230, 0.023);
        spawnShockwaveRing(scene, worldX, worldY + 4, { color: 0xff4433, maxRadiusPx: 48, durationMs: 380 });
        spawnDamageNumber(scene, worldX, worldY - 18, `PHASE ${phaseCheck.phase}!`, "#ff7a66", true);
        state.arenaBannerText = `${enemy.enemyName ?? "보스"} · Phase ${phaseCheck.phase} 각성!`;
        state.arenaBannerMs = 2000;
      }
      const poiseRes = applyBossPoiseDamage(enemy.bossState, options?.poiseDamage ?? POISE_DAMAGE_LIGHT, {
        ruleset: state.config.ruleset,
      });
      if (poiseRes.triggeredBreak) {
        const breakMs = poiseRes.breakDurationMs || BOSS_BREAK_DURATION_MS;
        staggerActionEnemy(scene, enemy, breakMs);
        enemy.groggyMs = breakMs;
        shakeActionCamera(scene, state, 210, 0.021);
        spawnShockwaveRing(scene, worldX, worldY + 4, { color: 0xffcf5c, maxRadiusPx: 44, durationMs: 360 });
        spawnDamageNumber(scene, worldX, worldY - 16, "BREAK!", "#ffcf5c", true);
        skipStagger = true;
      } else if (poiseRes.superArmorHeld) {
        skipStagger = true;
      }
    }
    if (!skipStagger && (!enemy.bossState || enemy.bossState.brokenMs <= 0)) {
      staggerActionEnemy(scene, enemy);
    }
    const prevPos = enemyTilePosition(scene, enemy.eventId);
    const slammedWall = applyKnockback(scene, state, enemy, options?.knockbackScale);
    const afterPos = enemyTilePosition(scene, enemy.eventId);
    const displaced = Boolean(prevPos && afterPos && (prevPos.x !== afterPos.x || prevPos.y !== afterPos.y));
    playEnemyHitImpact(scene, enemy, hitDirX, hitDirY, heavyImpact, displaced);
    if (slammedWall && options?.heavyWallSlam && enemy.hp > 0) {
      const slamBonus = Math.max(1, Math.round(damage * WALL_SLAM_BONUS_MULTIPLIER));
      enemy.hp = Math.max(0, enemy.hp - slamBonus);
      shakeActionCamera(scene, state, 155, 0.0185);
      spawnShockwaveRing(scene, worldX, worldY + 2, { color: 0xff7849, maxRadiusPx: 30, durationMs: 250 });
      spawnDamageNumber(scene, worldX, worldY - 18, `벽격돌 +${slamBonus}`, "#ff9e66", true);
    }
    if (enemy.hp > 0) return;
  }

  // 사망: 보상은 여기서 정확히 한 번 떨어지고, 사라지는 연출만 뒤로 미룬다.
  enemy.dying = true;
  observeCombat(scene, "enemy-defeat", hpBefore, enemy.hp, enemy.eventId);
  applyKillReputation(state, enemy.factionId);
  grantActionKillRewards(scene, enemy, tileX, tileY);
  if (enemy.bossState?.isBoss) {
    shakeActionCamera(scene, state, 240, 0.024);
    spawnShockwaveRing(scene, worldX, worldY + 4, { color: 0xffe680, maxRadiusPx: 54, durationMs: 440 });
    state.arenaBannerText = `${enemy.enemyName ?? "보스"} 격파!`;
    state.arenaBannerMs = 3000;
  } else {
    spawnShockwaveRing(scene, worldX, worldY + 2, { color: 0xffd166, maxRadiusPx: 26, durationMs: 240 });
  }
  playEnemyDeathBeat(scene, enemy, hitDirX, hitDirY);
  cleanupEnemyVisuals(scene, enemy);
  state.enemies.delete(enemy.eventId);
  finalizeDefeatedEnemyWorldState(scene, state, enemy);
}

function finalizeDefeatedEnemyWorldState(
  scene: PlaySceneContext,
  state: ActionCombatSceneState,
  enemy: ActionEnemyState,
): void {
  if (enemy.sourceKind === "event") {
    (state.defeatedEventPages ??= new Set()).add(`${enemy.eventId}::${enemy.eventPageId ?? ""}`);
    const binding = enemy.eventBinding;
    if (binding?.onDefeatSelfSwitch) {
      scene.session.selfSwitches ??= {};
      scene.session.selfSwitches[enemy.eventId] ??= {};
      scene.session.selfSwitches[enemy.eventId][binding.onDefeatSelfSwitch] = true;
    }
    if (binding?.onDefeatSwitchId) {
      scene.session.switches[binding.onDefeatSwitchId] = true;
    }
    refreshSceneEntitiesAfterActionDefeat(scene);
  } else if (scene.fieldSpawnState) {
    recordFieldSpawnKill(scene, resolveFieldSpawnVictory(scene.fieldSpawnState, enemy.eventId));
    syncFieldSpawnEventsIntoMap(scene.map, scene.fieldSpawnState, scene.eventPositions);
    scene.renderTiles();
    scene.registerPageMoveRoutes();
  }
  syncActionEnemiesForScene(scene);
  checkActionArenaClear(scene, state);
}

function refreshSceneEntitiesAfterActionDefeat(scene: PlaySceneContext): void {
  if (typeof scene.refreshRuntimeEntities === "function") {
    scene.refreshRuntimeEntities();
  } else {
    scene.renderTiles();
    scene.registerPageMoveRoutes();
  }
  scene.refreshRuntimeSurfaces?.();
}

function checkActionArenaClear(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  if (state.arenaCleared || !state.arenaHadHostiles || !scene.map.actionArena) return;
  const remainingHostiles = [...state.enemies.values()].some((enemy) =>
    enemy.hp > 0
    && !enemy.dying
    && effectiveFactionStance(state.factions, state.factionStanceOverrides, enemy.factionId, PLAYER_FACTION_ID) < 0,
  );
  if (remainingHostiles) return;
  state.arenaCleared = true;
  const arena = scene.map.actionArena;
  if (arena.onClearSwitchId) {
    scene.session.switches[arena.onClearSwitchId] = true;
    refreshSceneEntitiesAfterActionDefeat(scene);
  }
  state.arenaBannerText = arena.clearBannerText ?? "구역 제압 완료 — 봉인이 해제되었다!";
  state.arenaBannerMs = 3200;
}

// 피격 타격감 연출: 히트스톱 구간 고주파 피격 진동(Hit-shudder) + 피격 스쿼시&스트레치 + 제자리 반동(보스·벽 막힘 포함).
function playEnemyHitImpact(
  scene: PlaySceneContext,
  enemy: ActionEnemyState,
  hitDirX: number,
  hitDirY: number,
  heavy: boolean,
  displaced: boolean,
): void {
  const sprite = scene.eventSprites.get(enemy.eventId);
  if (!sprite || typeof scene.tweens?.add !== "function") return;
  const baseW = sprite.displayWidth;
  const baseH = sprite.displayHeight;
  if (baseW > 4 && baseH > 4) {
    const sw = heavy ? 1.28 : 1.2;
    const sh = heavy ? 0.75 : 0.82;
    sprite.setDisplaySize(baseW * sw, baseH * sh);
    const sizeProg = { t: 0 };
    scene.tweens.add({
      targets: sizeProg,
      t: 1,
      duration: heavy ? 145 : 115,
      ease: "Back.easeOut",
      onUpdate: () => {
        const curW = baseW * (sw + (1 - sw) * sizeProg.t);
        const curH = baseH * (sh + (1 - sh) * sizeProg.t);
        if (sprite.active !== false) sprite.setDisplaySize(curW, curH);
      },
      onComplete: () => {
        if (sprite.active !== false) sprite.setDisplaySize(baseW, baseH);
      },
    });
  }

  if (!displaced) {
    const pos = enemyTilePosition(scene, enemy.eventId);
    if (!pos) return;
    const tile = mapTileSize(scene.map);
    const anchorX = footprintSpriteX(pos.x, enemy.footprint, tile);
    const anchorY = characterSpriteY(pos.y, tile);
    const recoilPx = heavy ? 6.2 : 4.2;
    const jitterPx = heavy ? 3.4 : 2.4;
    const perpX = -hitDirY;
    const perpY = hitDirX;
    const jolt = { t: 0 };
    enemy.knockbackTween?.stop();
    enemy.knockbackTween = scene.tweens.add({
      targets: jolt,
      t: 1,
      duration: heavy ? 165 : 130,
      ease: "Quad.easeOut",
      onUpdate: () => {
        if (sprite.active === false) return;
        const u = jolt.t;
        if (u < 0.42) {
          const osc = Math.sin((u / 0.42) * Math.PI * 5) * jitterPx;
          const push = (u / 0.42) * recoilPx * 0.65;
          sprite.setPosition(anchorX + hitDirX * push + perpX * osc, anchorY + hitDirY * push + perpY * osc);
        } else {
          const back = 1 - (u - 0.42) / 0.58;
          sprite.setPosition(anchorX + hitDirX * recoilPx * back, anchorY + hitDirY * recoilPx * back);
        }
      },
      onComplete: () => {
        enemy.knockbackTween = undefined;
        if (sprite.active !== false) sprite.setPosition(anchorX, anchorY);
      },
    });
  }
}

// 사망 연출(데스 비트). 적 이벤트/스프라이트는 스폰 정리와 함께 이번 프레임에 사라지므로,
// 같은 자리에 스프라이트 사본(고스트)을 하나 남겨 타격 반대 방향으로 튕겨 나가며 흰 섬광 → 페이드로 꺼뜨린다.
// 규칙 상태(보상/스폰)는 이미 확정돼 있어서 연출이 전투 판정에 끼어들지 않는다.
function playEnemyDeathBeat(scene: PlaySceneContext, enemy: ActionEnemyState, hitDirX = 0, hitDirY = -1): void {
  const sprite = scene.eventSprites.get(enemy.eventId);
  if (!sprite) return;
  const ghost = scene.add.sprite(sprite.x, sprite.y, sprite.texture.key, sprite.frame.name);
  ghost.setOrigin(sprite.originX, sprite.originY);
  ghost.setDisplaySize(sprite.displayWidth, sprite.displayHeight);
  ghost.setDepth(COMBAT_DEPTH);
  setFillTint(ghost, 0xffffff);
  const launchPx = mapTileSize(scene.map) * (enemy.bossState?.isBoss ? 0.55 : 0.95);
  scene.tweens.add({
    targets: ghost,
    alpha: 0,
    scaleX: ghost.scaleX * 1.34,
    scaleY: ghost.scaleY * 0.66,
    x: ghost.x + hitDirX * launchPx,
    y: ghost.y + hitDirY * launchPx - mapTileSize(scene.map) * 0.35,
    angle: hitDirX >= 0 ? 16 : -16,
    duration: DEATH_BEAT_MS + 40,
    ease: "Cubic.easeOut",
    onComplete: () => ghost.destroy(),
  });
}

// 피격 경직. 진행 중이던 선딜/돌진을 실제로 끊는다: 텔레그래프와 점멸 트윈을 없애고,
// 예약된 공격 상태를 버리고, 경직 창 동안 이동/행동을 얼린다.
function staggerActionEnemy(scene: PlaySceneContext, enemy: ActionEnemyState, overrideDurationMs?: number): void {
  const outcome = resolveStaggerOnHit({ mode: enemy.mode });
  if (outcome.cancelWindup || enemy.mode === "windup") {
    enemy.telegraph?.destroy();
    enemy.telegraph = undefined;
    stopWindupTelegraph(scene, enemy);
  }
  if (outcome.cancelDash) enemy.dash = undefined;
  const baseTimerMs = enemy.mode === "stagger" ? Math.max(enemy.modeTimerMs, outcome.modeTimerMs) : outcome.modeTimerMs;
  enemy.mode = outcome.mode;
  enemy.modeTimerMs = overrideDurationMs !== undefined ? Math.max(baseTimerMs, overrideDurationMs) : baseTimerMs;
  const mover = scene.autonomousNPCs.get(enemy.eventId);
  if (mover) {
    mover.actionFrozen = true;
    mover.activeMove = null;
  }
}

function applyKillReputation(state: ActionCombatSceneState, defeatedFactionId: string): void {
  const config = store.getCurrent().factions?.playerKillReputation;
  if (!config) return;
  const next = applyPlayerKillReputation(
    state.factions,
    state.factionStanceOverrides,
    defeatedFactionId,
    config.weight,
  );
  replaceFactionStanceOverrides(state.factionStanceOverrides, next);
  // 타깃 캐시는 최대 400ms 남아 있을 수 있다. 평판 변경 직후 전원이 다시 판단해야
  // "진행 중 싸움이 반응한다"는 계약이 프레임 단위로 지켜진다.
  for (const combatant of state.enemies.values()) combatant.retargetMs = 0;
}

function replaceFactionStanceOverrides(
  target: Record<string, number>,
  source: Readonly<Record<string, number>>,
): void {
  for (const key of Object.keys(target)) delete target[key];
  Object.assign(target, source);
}

function grantActionKillRewards(scene: PlaySceneContext, enemy: ActionEnemyState, tileX: number, tileY: number): void {
  const rewardTotal = (): number => scene.session.gold
    + Object.values(scene.session.actorExperience).reduce((sum, value) => sum + value, 0)
    + Object.values(scene.session.inventory).reduce((sum, value) => sum + value, 0);
  const before = combatObservers.has(scene) ? rewardTotal() : 0;
  let text = "";
  if (enemy.gold > 0) {
    scene.session.gold += enemy.gold;
    text = `+${enemy.gold}G`;
  }
  if (enemy.exp > 0) {
    const project = store.getCurrent();
    let leveledUp = false;
    const recipients = rewardActorIds(project, scene.session.partyActorIds, scene.session.partyActorIds);
    for (const actorId of recipients) {
      const gained = expForRewardActor(enemy.exp, scene.session.actorLevels[actorId] ?? 1, undefined, project.system.rewardPolicy);
      // 턴제 전투 보상 적립과 같은 바닥에서 더한다 — 저장 EXP 0 에 더하면 Lv14 동료도 누적 전체를 다시 모아야 했다(ultrabrain #4216 검토).
      floorActorExperience(project, scene.session, actorId);
      scene.session.actorExperience[actorId] = (scene.session.actorExperience[actorId] ?? 0) + gained;
      if (applyActorLevelUp(scene.session, project, actorId)) leveledUp = true;
    }
    text = text ? `${text} EXP+${enemy.exp}` : `EXP+${enemy.exp}`;
    if (leveledUp) {
      spawnDamageNumber(scene, characterSpriteX(scene.tileX, mapTileSize(scene.map)), characterSpriteY(scene.tileY, mapTileSize(scene.map)) - 40, "LEVEL UP!", "#8fd3ff");
    }
  }
  if (enemy.dropItemId && enemy.dropRatePercent > 0) {
    const roll = nextSessionRandom(scene.session, "battle") * 100;
    if (roll < enemy.dropRatePercent) {
      commitItemGrant(store.getCurrent(), scene, enemy.dropItemId, 1);
      text = text ? `${text} +아이템` : "+아이템";
    }
  }
  if (text) spawnDamageNumber(scene, characterSpriteX(tileX, mapTileSize(scene.map)), characterSpriteY(tileY, mapTileSize(scene.map)) - 34, text, "#9be37e");
  if (combatObservers.has(scene)) {
    const after = rewardTotal();
    if (after > before) observeCombat(scene, "reward-granted", before, after, enemy.eventId);
  }
}

function commitItemGrant(project: Project, scene: PlaySceneContext, itemId: string, amount: number): void {
  commitItemTransition(scene, transitionItemState(scene.session, project.database.items, { kind: "grant", itemId, amount }));
}

function commitItemRemoval(project: Project, scene: PlaySceneContext, itemId: string, amount: number): void {
  commitItemTransition(scene, transitionItemState(scene.session, project.database.items, { kind: "remove", itemId, amount }));
}

function commitItemTransition(
  scene: PlaySceneContext,
  next: { readonly inventory: Record<string, number>; readonly itemUseCharges: Record<string, number> },
): void {
  scene.session.inventory = next.inventory;
  scene.session.itemUseCharges = next.itemUseCharges;
}

interface LeadSwingProfile {
  readonly archetype: ActionWeaponArchetype;
  readonly attack: number;
  readonly defense: number;
  readonly range: number;
  readonly cooldownMs: number;
  readonly damageBonus: number;
  readonly elementId: string | undefined;
  readonly finisherMultiplier?: number;
  readonly knockbackScale?: number;
  readonly poiseDamage?: number;
  readonly startupMs?: number;
  readonly activeMs?: number;
  readonly recoveryMs?: number;
}

function leadActorSwingProfile(scene: PlaySceneContext): LeadSwingProfile | null {
  const project = store.getCurrent();
  const leadId = scene.session.partyActorIds[0];
  const actor = project.database.actors.find((entry) => entry.id === leadId);
  if (!actor) return null;
  const normalized = normalizeActorRecord(actor);
  const level = scene.session.actorLevels?.[leadId] ?? normalized.initialLevel;
  const config = scene.actionCombatState?.config;
  const weaponId = effectiveActorEquipment(project, actor, scene.session.actorEquipment?.[actor.id], effectiveActorClassId(project, scene.session, actor.id)).weapon;
  const weapon = project.database.equipment.find((entry) => entry.id === weaponId);
  const profile = weapon?.actionWeapon;
  const archetype = inferWeaponArchetype(weaponId, weapon?.name, profile?.archetype);
  const stats = actorDerivedStats(project, normalized, {
    level, classOverrides: scene.session.classOverrides, promotionLineage: scene.session.promotionLineage,
    growthProgress: scene.session.growthProgress, paramBonuses: scene.session.actorParamBonuses?.[actor.id],
    equipment: effectiveActorEquipment(project, actor, scene.session.actorEquipment?.[actor.id], effectiveActorClassId(project, scene.session, actor.id)),
  });
  return {
    archetype,
    attack: stats.attack,
    defense: stats.defense,
    range: effectiveWeaponReach(archetype, profile?.swingRange, config?.swingRange ?? 1),
    cooldownMs: profile?.swingCooldownMs ?? config?.swingCooldownMs ?? 350,
    damageBonus: (config?.swingDamageBonus ?? 0) + (profile?.swingDamageBonus ?? 0),
    elementId: weapon?.attackElementIds?.[0],
    finisherMultiplier: profile?.finisherMultiplier,
    knockbackScale: profile?.knockbackScale,
    poiseDamage: profile?.poiseDamage,
    startupMs: profile?.startupMs,
    activeMs: profile?.activeMs,
    recoveryMs: profile?.recoveryMs,
  };
}

function leadShieldStability(scene: PlaySceneContext, state: ActionCombatSceneState): number {
  const project = store.getCurrent();
  const leadId = scene.session.partyActorIds[0];
  const actor = project.database.actors.find((entry) => entry.id === leadId);
  if (!actor) return state.config.guardStability;
  const shieldId = effectiveActorEquipment(
    project,
    actor,
    scene.session.actorEquipment?.[actor.id],
    effectiveActorClassId(project, scene.session, actor.id),
  ).shield;
  const shield = project.database.equipment.find((entry) => entry.id === shieldId);
  if (shield?.actionWeapon?.shieldStability !== undefined) return shield.actionWeapon.shieldStability;
  if (shield) {
    const defBonus = shield.statBonuses?.defense ?? 0;
    return Math.min(82, Math.max(35, state.config.guardStability + Math.round((defBonus - 8) * 1.2)));
  }
  return Math.max(25, state.config.guardStability - 15);
}

function tryDrinkActionEstusFlask(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  if (state.config.estusMaxCharges <= 0 || scene.running || !scene.inputEnabled) return;
  const project = store.getCurrent();
  const leadId = scene.session.partyActorIds[0];
  if (!leadId) return;
  syncActorVitals(project, scene.session.actorVitals, leadId);
  const vitals = scene.session.actorVitals[leadId];
  if (!vitals) return;
  const busy =
    (state.bonfireRespawnTimerMs ?? 0) > 0
    || state.guardBreakMs > 0
    || state.commitment.phase !== "idle"
    || state.dodgeIframesMs > 0
    || state.dodgeRecoveryMs > 0
    || scene.moving;
  const tile = mapTileSize(scene.map);
  const pPos = playerFractionalTilePosition(scene);
  const wx = characterSpriteX(pPos.x, tile);
  const wy = characterSpriteY(pPos.y, tile) - 22;

  if (state.estus.charges <= 0) {
    spawnDamageNumber(scene, wx, wy, "에스트 소진!", "#94a3b8");
    return;
  }
  if (vitals.hp >= vitals.maxHp) {
    spawnDamageNumber(scene, wx, wy, "HP 가득 참", "#94a3b8");
    return;
  }
  if (!tryStartEstusDrink(state.estus, state.config.estusDrinkMs, vitals.hp, vitals.maxHp, busy)) {
    return;
  }
  getSoulslikeSessionState(scene.session).estusCharges = state.estus.charges;
  setFillTint(scene.player, 0xffd166);
  spawnShockwaveRing(scene, wx, wy + 12, { color: 0xffd166, maxRadiusPx: 18, durationMs: state.config.estusDrinkMs });
  spawnDamageNumber(scene, wx, wy, "에스트 음용...", "#ffe082");
  state.lastHudSignature = "";
}

function beginSoulslikeDeathAndBonfireRespawn(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  if ((state.bonfireRespawnTimerMs ?? 0) > 0) return;
  const project = store.getCurrent();
  ensureInitialBonfireForScene(project, scene.map, scene.session, scene.tileX, scene.tileY, scene.facing);
  const stain = dropBloodstainOnDeath(scene.session, scene.map.id, scene.tileX, scene.tileY);
  resetSwingCommitment(state.commitment);
  interruptEstusDrink(state.estus);
  state.guardBreakMs = 0;
  state.guarding = false;
  state.fogGateActive = false;
  state.bonfireRespawnTimerMs = 1050;
  setFillTint(scene.player, 0xaa2222);
  shakeActionCamera(scene, state, 240, 0.022);
  const lostMsg = stain && stain.gold > 0 ? ` (${stain.gold}G 혈흔 유실)` : "";
  state.arenaBannerText = `YOU DIED — 화톳불에서 부활합니다${lostMsg}`;
  state.arenaBannerMs = 2500;
  state.lastHudSignature = "";
}

function completeSoulslikeBonfireRespawn(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  const project = store.getCurrent();
  const souls = getSoulslikeSessionState(scene.session);
  const bonfire = souls.bonfire ?? ensureInitialBonfireForScene(project, scene.map, scene.session, scene.tileX, scene.tileY, scene.facing);

  for (const actorId of scene.session.partyActorIds) {
    syncActorVitals(project, scene.session.actorVitals, actorId);
    const vitals = scene.session.actorVitals[actorId];
    if (vitals) {
      vitals.hp = vitals.maxHp;
      vitals.mp = vitals.maxMp;
    }
    if (scene.session.actorStateIds?.[actorId]) {
      scene.session.actorStateIds[actorId] = scene.session.actorStateIds[actorId]!.filter((s) => s !== "state_death");
    }
  }

  souls.estusCharges = state.config.estusMaxCharges;
  state.estus.maxCharges = state.config.estusMaxCharges;
  state.estus.charges = state.config.estusMaxCharges;
  state.estus.drinkingRemainingMs = 0;
  state.stamina = ACTION_STAMINA_MAX;
  state.staminaRegenDelayMs = 0;
  state.guardBreakMs = 0;
  state.playerIframesMs = 900;
  state.fogGateActive = false;
  scene.player.clearTint();

  for (const projectile of state.projectiles) projectile.object.destroy();
  state.projectiles.length = 0;

  if (bonfire.mapId !== scene.map.id && project.maps[bonfire.mapId]) {
    void scene.transferTo({
      mapId: bonfire.mapId,
      x: bonfire.x,
      y: bonfire.y,
      direction: bonfire.facing,
      fade: "black",
    });
    return;
  }

  // 같은 맵 내 화톳불 리스폰: 비보스 처치 적 및 살아 있는 보스의 체력·체간·위치를 초기화한다.
  state.defeatedEventPages?.clear();
  for (const enemy of state.enemies.values()) {
    cleanupEnemyVisuals(scene, enemy);
    enemy.hp = enemy.maxHp;
    enemy.mode = "combat";
    enemy.modeTimerMs = 0;
    enemy.attackCooldownMs = 600;
    enemy.targetId = undefined;
    enemy.forcedTargetId = undefined;
    enemy.forcedTargetMs = 0;
    enemy.queuedComboIndex = undefined;
    enemy.groggyMs = 0;
    if (enemy.bossState) {
      enemy.bossState.poise = enemy.bossState.maxPoise;
      enemy.bossState.brokenMs = 0;
      enemy.bossState.roarMs = 0;
      enemy.bossState.phase = 1;
      enemy.bossState.timeSincePoiseHitMs = 0;
      enemy.bossState.triggeredThresholds.clear();
    }
    if (enemy.homeTile) {
      moveRuntimeEventPosition(scene.eventPositions, enemy.eventId, enemy.homeTile.x, enemy.homeTile.y, enemy.homeTile.direction);
      const sp = scene.eventSprites.get(enemy.eventId);
      if (sp) {
        const tile = mapTileSize(scene.map);
        sp.setPosition(footprintSpriteX(enemy.homeTile.x, enemy.footprint, tile), characterSpriteY(enemy.homeTile.y, tile));
      }
    }
  }
  placePlayerOnCurrentMap(scene, bonfire.x, bonfire.y);
  scene.facing = bonfire.facing;
  refreshSceneEntitiesAfterActionDefeat(scene);
  syncActionEnemiesForScene(scene);
  state.arenaBannerText = "화톳불 귀환 · 에스트 충전 (사망 지점의 혈흔을 회수하세요)";
  state.arenaBannerMs = 2600;
  state.lastHudSignature = "";
}

function checkSoulslikeBloodstainReclaim(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  const reclaimed = tryReclaimBloodstain(scene.session, scene.map.id, scene.tileX, scene.tileY);
  if (!reclaimed) return;
  const tile = mapTileSize(scene.map);
  const wx = characterSpriteX(scene.tileX, tile);
  const wy = characterSpriteY(scene.tileY, tile) - 20;
  spawnShockwaveRing(scene, wx, wy + 10, { color: 0x52ffb8, maxRadiusPx: 32, durationMs: 320 });
  const label = reclaimed.gold > 0 ? `혈흔 회수! +${reclaimed.gold}G` : "유실 혈흔 회수!";
  spawnDamageNumber(scene, wx, wy, label, "#6ee7b7", true);
  state.arenaBannerText = label;
  state.arenaBannerMs = 2200;
  state.lastHudSignature = "";
}

let soulslikeOverlayPulseMs = 0;

function redrawSoulslikeFieldOverlays(scene: PlaySceneContext, state: ActionCombatSceneState, deltaMs: number): void {
  soulslikeOverlayPulseMs = (soulslikeOverlayPulseMs + Math.max(0, deltaMs)) % 2400;
  const pulse = 0.55 + 0.35 * Math.sin((soulslikeOverlayPulseMs / 2400) * Math.PI * 2);
  const tile = mapTileSize(scene.map);

  // 1) 보스 어그로 진입 시 출입구 안개문(Fog Gate) 자동 봉쇄
  const fogAllowed =
    (state.config.ruleset === "soulslike" || scene.map.actionArena?.fogGate === true)
    && scene.map.actionArena?.fogGate !== false;
  const bossAggroed = fogAllowed && [...state.enemies.values()].some(
    (e) => e.bossState?.isBoss && e.hp > 0 && !e.dying && (e.targetId === PLAYER_COMBATANT_ID || e.mode !== "combat"),
  );
  if (bossAggroed && !state.fogGateActive) {
    state.fogGateActive = true;
  } else if (!bossAggroed && state.fogGateActive) {
    state.fogGateActive = false;
  }

  const fg = state.fogGateGraphics;
  if (fg) {
    fg.clear();
    if (state.fogGateActive) {
      const exits = collectArenaExitTiles(store.getCurrent(), scene.map, scene.session, scene.eventPositions);
      for (const exit of exits) {
        const rx = characterSpriteX(exit.x, tile) - tile / 2;
        const ry = characterSpriteY(exit.y, tile) - tile;
        fg.fillStyle(0x0f172a, 0.72);
        fg.fillRect(rx - 2, ry - 5, tile + 4, tile + 6);
        fg.fillStyle(0x94a3b8, 0.58 * pulse);
        fg.fillRect(rx, ry - 4, tile, tile + 4);
        fg.fillStyle(0xf1f5f9, 0.78 * pulse);
        fg.fillRect(rx + 2, ry - 3, 3, tile + 2);
        fg.fillRect(rx + Math.max(4, tile - 5), ry - 3, 3, tile + 2);
        fg.fillStyle(0x38bdf8, 0.45 * pulse);
        fg.fillRect(rx + 5, ry - 2, Math.max(2, tile - 10), tile);
      }
    }
  }

  // 2) 화톳불(Bonfire) 거점 & 사망 지점 유실 혈흔(Bloodstain) 렌더링
  const bg = state.bloodstainGraphics;
  if (bg) {
    bg.clear();
    const bonfire = scene.map.actionArena?.bonfire;
    if (bonfire && (state.config.ruleset === "soulslike" || state.config.bonfireRespawn)) {
      const bx = characterSpriteX(bonfire.x, tile);
      const by = characterSpriteY(bonfire.y, tile) - tile * 0.35;
      // 재의 화로 석조 테두리 + 꽂힌 나선검 + 일렁이는 불꽃
      bg.fillStyle(0xf97316, 0.24 * pulse);
      bg.fillCircle(bx, by - 1, tile * 0.62);
      bg.fillStyle(0x334155, 0.92);
      bg.fillCircle(bx, by + 2, tile * 0.34);
      bg.fillStyle(0xea580c, 0.88 * pulse);
      bg.fillCircle(bx, by, tile * 0.23);
      bg.fillStyle(0xfef08a, 0.95);
      bg.fillCircle(bx, by - 1, tile * 0.12);
      bg.fillStyle(0xcbd5e1, 0.95);
      bg.fillRect(bx - 1, by - 9, 2, 9);
      bg.fillRect(bx - 3, by - 7, 6, 1.5);
    }
    const stain = getSoulslikeSessionState(scene.session).bloodstain;
    if (stain && stain.mapId === scene.map.id) {
      const cx = characterSpriteX(stain.x, tile);
      const cy = characterSpriteY(stain.y, tile) - tile * 0.45;
      bg.fillStyle(0x10b981, 0.32 * pulse);
      bg.fillCircle(cx, cy, tile * 0.56);
      bg.fillStyle(0x34d399, 0.88 * pulse);
      bg.fillCircle(cx, cy - 2, tile * 0.28);
      bg.fillStyle(0xfef08a, 0.98);
      bg.fillCircle(cx, cy - 2, tile * 0.13);
    }
  }
}

function leadActorStats(scene: PlaySceneContext): { attack: number; defense: number } | null {
  const profile = leadActorSwingProfile(scene);
  return profile ? { attack: profile.attack, defense: profile.defense } : null;
}

// 스윙 궤적: 보간 중인 플레이어의 실제 위치(originPos)에서 나가며,
// 콤보 역베기(reverseSweep), 창 직선 관통 빔, 중무기 광폭 클리브 색조를 구분해 그린다.
const SWING_SWEEP_DEG = 132;
const SWING_TRAIL_DEG = 74;
// 화면 좌표(y 아래로 증가) 기준 정면 각도.
const FACING_ANGLE_DEG: Record<Dir, number> = { right: 0, down: 90, left: 180, up: -90 };

function flashSwingArc(
  scene: PlaySceneContext,
  facing: Dir,
  range: number,
  archetype: ActionWeaponArchetype = "sword",
  step?: ComboStepSpec,
  originPos?: { readonly x: number; readonly y: number },
): void {
  const graphics = scene.add.graphics();
  graphics.setDepth(COMBAT_DEPTH);
  const tile = mapTileSize(scene.map);
  const pos = originPos ?? playerFractionalTilePosition(scene);
  const centerX = typeof scene.player?.x === "number" ? scene.player.x : characterSpriteX(pos.x, tile);
  const centerY = (typeof scene.player?.y === "number" ? scene.player.y : characterSpriteY(pos.y, tile)) - tile / 2;
  const facingDeg = FACING_ANGLE_DEG[facing];

  if (archetype === "spear") {
    const rad = Phaser.Math.DegToRad(facingDeg);
    const perpRad = rad + Math.PI / 2;
    const maxLen = tile * (Math.max(1.4, range) + 0.55);
    const halfWidth = (step?.finisher ? 4.5 : 3.2) * (tile / 16);
    const progress = { t: 0 };
    scene.tweens.add({
      targets: progress,
      t: 1,
      duration: SWING_VFX_MS,
      ease: "Cubic.easeOut",
      onUpdate: () => {
        const t = progress.t;
        const fade = 1 - t * 0.85;
        const tipDist = maxLen * Math.min(1, t * 1.45);
        const baseDist = maxLen * Math.max(0.12, t * 0.55);
        const bx = centerX + Math.cos(rad) * baseDist;
        const by = centerY + Math.sin(rad) * baseDist;
        const tx = centerX + Math.cos(rad) * tipDist;
        const ty = centerY + Math.sin(rad) * tipDist;
        const wx = Math.cos(perpRad) * halfWidth;
        const wy = Math.sin(perpRad) * halfWidth;
        graphics.clear();
        graphics.fillStyle(step?.finisher ? 0xffd27d : 0x9be7ff, 0.5 * fade);
        graphics.fillPoints(
          [
            { x: bx - wx, y: by - wy },
            { x: tx, y: ty },
            { x: bx + wx, y: by + wy },
          ] as Phaser.Math.Vector2[],
          true,
          true,
        );
        graphics.fillStyle(0xffffff, 0.95 * fade);
        graphics.fillPoints(
          [
            { x: bx - wx * 0.45, y: by - wy * 0.45 },
            { x: tx, y: ty },
            { x: bx + wx * 0.45, y: by + wy * 0.45 },
          ] as Phaser.Math.Vector2[],
          true,
          true,
        );
      },
      onComplete: () => graphics.destroy(),
    });
    return;
  }

  const sweepDeg = step?.sweepDeg ?? SWING_SWEEP_DEG;
  const reverse = step?.reverseSweep === true;
  const radius = tile * (0.76 * Math.max(1, range) + (step?.finisher ? 1.02 : 0.82));
  const outerTint = archetype === "heavy"
    ? 0xff943d
    : step?.finisher
      ? 0xffdc6b
      : 0x6ecbff;
  const bandThickness = archetype === "heavy" ? 16 : step?.finisher ? 14 : 11;

  const progress = { t: 0 };
  scene.tweens.add({
    targets: progress,
    t: 1,
    duration: SWING_VFX_MS,
    ease: "Cubic.easeOut",
    onUpdate: () => {
      const t = progress.t;
      const fade = 1 - t * 0.92;
      const sweepT = t < 0.35 ? Math.pow(t / 0.35, 0.58) * 0.88 : 0.88 + ((t - 0.35) / 0.65) * 0.12;
      graphics.clear();
      if (!reverse) {
        const startDeg = facingDeg - sweepDeg / 2;
        const leadDeg = startDeg + sweepDeg * sweepT;
        const tailDeg = Math.max(startDeg, leadDeg - SWING_TRAIL_DEG * 1.15) === leadDeg
          ? leadDeg - Math.min(SWING_TRAIL_DEG, 14)
          : Math.max(startDeg, leadDeg - SWING_TRAIL_DEG * 1.15);
        strokeArcBand(graphics, centerX, centerY, radius, tailDeg, leadDeg, bandThickness, outerTint, 0.76 * fade);
        strokeArcBand(graphics, centerX, centerY, radius + 1, tailDeg, leadDeg, 5.5, 0xffffff, Math.min(1, 1.05 * fade));
        strokeArcBand(graphics, centerX, centerY, radius + 1.5, Math.max(tailDeg, leadDeg - 22), leadDeg, 8.5, 0xffffff, Math.min(1, 1.1 * fade));
      } else {
        const startDeg = facingDeg + sweepDeg / 2;
        const leadDeg = startDeg - sweepDeg * sweepT;
        const tailDeg = Math.min(startDeg, leadDeg + SWING_TRAIL_DEG * 1.15) === leadDeg
          ? leadDeg + Math.min(SWING_TRAIL_DEG, 14)
          : Math.min(startDeg, leadDeg + SWING_TRAIL_DEG * 1.15);
        strokeArcBand(graphics, centerX, centerY, radius, leadDeg, tailDeg, bandThickness, outerTint, 0.76 * fade);
        strokeArcBand(graphics, centerX, centerY, radius + 1, leadDeg, tailDeg, 5.5, 0xffffff, Math.min(1, 1.05 * fade));
        strokeArcBand(graphics, centerX, centerY, radius + 1.5, leadDeg, Math.min(tailDeg, leadDeg + 22), 8.5, 0xffffff, Math.min(1, 1.1 * fade));
      }
    },
    onComplete: () => graphics.destroy(),
  });
}

function pulsePlayerSwing(
  scene: PlaySceneContext,
  step?: ComboStepSpec,
  facing?: Dir,
  archetype?: ActionWeaponArchetype,
  cooldownMs?: number,
): void {
  scene.tweens?.killTweensOf?.(scene.player);
  triggerCharacterSwingPulse(scene, {
    facing: facing ?? scene.facing,
    finisher: step?.finisher === true,
    thrust: archetype === "spear",
    durationMs: Math.min(220, Math.max(145, Math.round((cooldownMs ?? SWING_VFX_MS) * 0.72))),
  });
}

// 초승달 한 겹. lineStyle + arc + strokePath 는 이 씬에서 화면에 나오지 않는다
// (HP 바처럼 fill 계열만 그려진다 — 실측 확인). 그래서 바깥/안쪽 반지름을 따라
// 점을 뽑아 **채워진 띠**로 그린다.
const ARC_SEGMENTS = 16;

function strokeArcBand(
  graphics: Phaser.GameObjects.Graphics,
  centerX: number,
  centerY: number,
  radius: number,
  fromDeg: number,
  toDeg: number,
  thickness: number,
  color: number,
  alpha: number
): void {
  if (alpha <= 0 || toDeg <= fromDeg) return;
  const outer = radius + thickness / 2;
  const inner = Math.max(1, radius - thickness / 2);
  const points: Phaser.Types.Math.Vector2Like[] = [];
  for (let step = 0; step <= ARC_SEGMENTS; step += 1) {
    const rad = Phaser.Math.DegToRad(fromDeg + ((toDeg - fromDeg) * step) / ARC_SEGMENTS);
    points.push({ x: centerX + Math.cos(rad) * outer, y: centerY + Math.sin(rad) * outer });
  }
  for (let step = ARC_SEGMENTS; step >= 0; step -= 1) {
    const rad = Phaser.Math.DegToRad(fromDeg + ((toDeg - fromDeg) * step) / ARC_SEGMENTS);
    points.push({ x: centerX + Math.cos(rad) * inner, y: centerY + Math.sin(rad) * inner });
  }
  graphics.fillStyle(color, alpha);
  graphics.fillPoints(points as Phaser.Math.Vector2[], true, true);
}

// 뜨는 데미지 숫자: 타격 순간 1.55배 팝업(Back.easeOut) 후 포물선 상승·페이드아웃으로 타격 쾌감을 살린다.
const DAMAGE_NUMBER_FONT_PX = 9.5;
const DAMAGE_NUMBER_HEAVY_FONT_PX = 11.5;
const DAMAGE_NUMBER_RISE_PX = 15;
let damageJitterSeed = 0;

function spawnDamageNumber(
  scene: PlaySceneContext,
  worldX: number,
  worldY: number,
  text: string,
  color: string,
  heavy = false,
): void {
  damageJitterSeed = (damageJitterSeed + 1) % 5;
  const jitterX = (damageJitterSeed - 2) * 2.2;
  const fontPx = heavy ? DAMAGE_NUMBER_HEAVY_FONT_PX : DAMAGE_NUMBER_FONT_PX;
  const label = scene.add.text(worldX + jitterX, worldY, text, {
    fontFamily: projectFontStack(store.getCurrent().system.fonts, "mono"),
    fontSize: `${fontPx}px`,
    fontStyle: "bold",
    color,
    stroke: "#000000",
    strokeThickness: heavy ? 3 : 2.5,
  });
  label.setOrigin(0.5, 1);
  label.setDepth(COMBAT_DEPTH + 4);
  const worldScale = runtimeMapWorldScale(scene);
  const popScale = worldScale * (heavy ? 1.62 : 1.44);
  label.setScale(popScale);
  scene.tweens.add({
    targets: label,
    scaleX: worldScale,
    scaleY: worldScale,
    duration: 110,
    ease: "Back.easeOut",
  });
  scene.tweens.add({
    targets: label,
    y: worldY - DAMAGE_NUMBER_RISE_PX * worldScale,
    alpha: 0,
    delay: 95,
    duration: 540,
    ease: "Cubic.easeOut",
    onComplete: () => label.destroy(),
  });
}

function redrawEnemyHpBars(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  const graphics = state.barsGraphics;
  if (!graphics) return;
  graphics.clear();
  for (const enemy of state.enemies.values()) {
    if (enemy.bossState?.isBoss) continue;
    if (state.config.enemyHpBars === "damaged" && enemy.hp >= enemy.maxHp) continue;
    const sprite = scene.eventSprites.get(enemy.eventId);
    if (!sprite) continue;
    const position = scene.eventPositions[enemy.eventId];
    if (position && scene.map.terrainDesign?.gameplay?.visionBlocking &&
      (Math.hypot(position.x - scene.tileX, position.y - scene.tileY) > terrainVisionRange(scene.map, { x: scene.tileX, y: scene.tileY }, scene.map.terrainDesign.gameplay.visionRadius)
      || !terrainLineOfSight(scene.map, { x: scene.tileX, y: scene.tileY }, position, store.getCurrent().tilesets[scene.map.tilesetId]))) continue;
    const barWidth = Math.max(22, Math.min(44, enemy.footprint.width * 20));
    const x = sprite.x - barWidth / 2;
    const isLowBody = enemy.footprint.height === 1 && /slime|슬라임/iu.test(`${enemy.enemyId} ${enemy.eventId}`);
    const headHeight = Math.round(sprite.displayHeight * (enemy.footprint.height > 1 ? 0.88 : isLowBody ? 0.44 : 0.66));
    const y = state.debugHitboxes ? sprite.y + 3 : sprite.y - headHeight - 3;
    const ratio = enemy.maxHp > 0 ? Math.max(0, Math.min(1, enemy.hp / enemy.maxHp)) : 0;
    // 테두리 색 = 플레이어 기준 태도. NPC 난전에서 누가 적인지 읽힐 유일한 단서다.
    graphics.fillStyle(stanceBarColor(effectiveFactionStance(state.factions, state.factionStanceOverrides, PLAYER_FACTION_ID, enemy.factionId)), 0.9);
    graphics.fillRect(x - 1, y - 1, barWidth + 2, 5);
    graphics.fillStyle(ratio > 0.3 ? 0x7ec850 : 0xe05c4a, 1);
    graphics.fillRect(x, y, Math.max(0, Math.round(barWidth * ratio)), 3);
  }
}

function resolveActiveBossHudModel(state: ActionCombatSceneState): import("@/player/actionCombatTypes").ActionBossHudModel | undefined {
  for (const enemy of state.enemies.values()) {
    const boss = enemy.bossState;
    if (!boss?.isBoss || enemy.hp <= 0 || enemy.dying) continue;
    return {
      name: enemy.enemyName ?? enemy.enemyId,
      title: boss.title,
      phase: boss.phase,
      hp: enemy.hp,
      maxHp: enemy.maxHp,
      poise: Math.round(boss.poise),
      maxPoise: boss.maxPoise,
      brokenMs: Math.round(boss.brokenMs),
      thresholds: boss.thresholds,
    };
  }
  return undefined;
}

function updateActionHudModel(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  if (!state.hud) return;
  const project = store.getCurrent();
  const leadId = scene.session.partyActorIds[0];
  if (!leadId) return;
  syncActorVitals(project, scene.session.actorVitals, leadId);
  const vitals = scene.session.actorVitals[leadId];
  if (!vitals) return;
  const actor = project.database.actors.find(entry => entry.id === leadId);
  if (!actor) return;
  const weaponId = effectiveActorEquipment(project, actor, scene.session.actorEquipment?.[leadId],
    effectiveActorClassId(project, scene.session, leadId)).weapon;
  const weaponName = project.database.equipment.find(equipment => equipment.id === weaponId)?.name ?? "맨손";
  const comboActive = (state.combo.windowRemainingMs > 0 || state.swingCooldownMs > 0) && state.combo.lastStep;
  const comboLabel = comboActive && state.combo.lastStep ? `${state.combo.lastStep.stepIndex + 1}타` : undefined;
  const counterReady = state.counterEmpowerMs > 0;
  const statusTag = state.guardBreakMs > 0
    ? "🛡가드붕괴!"
    : state.estus.drinkingRemainingMs > 0
      ? "🧪음용중"
      : state.commitment.phase === "startup"
        ? "선딜"
        : state.commitment.phase === "recovery" && (state.commitment.frames?.startupMs ?? 0) > 0
          ? "후딜"
          : undefined;
  const estusDrinkRatio = state.estus.drinkTotalMs > 0
    ? Math.round((state.estus.drinkingRemainingMs / state.estus.drinkTotalMs) * 20) / 20
    : 0;
  const cdRatio = Math.round(actionSkillCooldownRatio(scene) * 20) / 20;
  const boss = resolveActiveBossHudModel(state);
  const bannerText = (state.arenaBannerMs ?? 0) > 0 ? state.arenaBannerText : undefined;
  const bossSig = boss ? `${boss.name}:${boss.phase}:${boss.hp}:${boss.poise}:${Math.ceil(boss.brokenMs / 100)}` : "";
  const signature = `${weaponId}/${weaponName}|${comboLabel ?? ""}|${statusTag ?? ""}|${counterReady}|${vitals.hp}/${vitals.maxHp}|${vitals.mp}/${vitals.maxMp}|${Math.round(state.stamina)}|${state.config.stamina}|${state.estus.charges}/${state.estus.maxCharges}:${estusDrinkRatio}|${state.skillSlotIds.join(",")}|${cdRatio}|${state.activeSkillSlot}|${state.guarding}|${bossSig}|${bannerText ?? ""}`;
  if (signature === state.lastHudSignature) return;
  state.lastHudSignature = signature;
  state.hud.update({
    weaponName,
    comboLabel,
    counterReady,
    statusTag,
    hp: vitals.hp,
    maxHp: vitals.maxHp,
    mp: vitals.mp,
    maxMp: vitals.maxMp,
    stamina: Math.round(state.stamina),
    staminaMax: ACTION_STAMINA_MAX,
    showStamina: state.config.stamina,
    estusCharges: state.estus.charges,
    estusMaxCharges: state.estus.maxCharges,
    estusDrinkRatio,
    skillSlotNames: actionSkillSlotNames(project, state.skillSlotIds),
    skillCooldownRatio: cdRatio,
    activeSkillSlot: state.activeSkillSlot,
    guarding: state.guarding,
    boss,
    bannerText,
  });
}

function cleanupEnemyVisuals(scene: PlaySceneContext, enemy: ActionEnemyState): void {
  enemy.telegraph?.destroy();
  enemy.telegraph = undefined;
  enemy.knockbackTween?.stop();
  enemy.knockbackTween = undefined;
  stopWindupTelegraph(scene, enemy);
  const mover = scene.autonomousNPCs.get(enemy.eventId);
  if (mover) mover.actionFrozen = false;
  scene.eventSprites.get(enemy.eventId)?.clearTint();
}

// 액션 전투 효과음 재생. 리소스가 프로젝트에 없으면 playAudioCommand 가 조용히 no-op.
function playActionSe(resourceId: string): void {
  playAudioCommand({ resourceId, loop: false }, store.getCurrent());
}

function redrawDebugHitboxes(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  if (!state.debugHitboxes) {
    state.debugGraphics?.clear();
    return;
  }
  if (!state.debugGraphics) {
    state.debugGraphics = scene.add.graphics();
    state.debugGraphics.setDepth(COMBAT_DEPTH + 2);
  }
  const g = state.debugGraphics;
  g.clear();
  const tile = mapTileSize(scene.map);
  const pPos = playerFractionalTilePosition(scene);
  const project = store.getCurrent();
  const subtileActive = readSceneSubtilePosition(scene) !== null;

  if (subtileActive) {
    // 주변 9×7 타일의 서브타일 지형 충돌체(원형 기둥·반칸 난간·45° 경사·단차 절벽)를 시각화한다.
    const acx = scene.tileX;
    const acy = scene.tileY;
    for (let dy = -3; dy <= 3; dy += 1) {
      for (let dx = -4; dx <= 4; dx += 1) {
        const tx = acx + dx;
        const ty = acy + dy;
        if (!inBounds(scene.map, tx, ty)) continue;
        const cellLiftPx = reliefLiftPx(scene.map, tx, ty, tile);
        // 단차 절벽(reliefAllowsStep 차단 경계) 마젠타 안전선(3D 고도 들림 보정 반영)
        for (const [nx, ny, ex0, ey0, ex1, ey1] of [
          [tx, ty - 1, tx * tile, ty * tile - cellLiftPx, (tx + 1) * tile, ty * tile - cellLiftPx],
          [tx, ty + 1, tx * tile, (ty + 1) * tile - cellLiftPx, (tx + 1) * tile, (ty + 1) * tile - cellLiftPx],
          [tx - 1, ty, tx * tile, ty * tile - cellLiftPx, tx * tile, (ty + 1) * tile - cellLiftPx],
          [tx + 1, ty, (tx + 1) * tile, ty * tile - cellLiftPx, (tx + 1) * tile, (ty + 1) * tile - cellLiftPx],
        ] as const) {
          if (inBounds(scene.map, nx, ny) && !reliefAllowsStep(scene.map.relief, tx, ty, nx, ny)) {
            g.lineStyle(2.0, 0xf43f5e, 0.96);
            g.beginPath();
            g.moveTo(ex0, ey0);
            g.lineTo(ex1, ey1);
            g.strokePath();
          }
        }
        const shape = resolveCellCollisionShape(project, scene.map, tx, ty);
        if (shape === "none") continue;
        if (shape === "pillar") {
          const cxPx = (tx + 0.5) * tile;
          const cyPx = (ty + 0.5 + SUBTILE_PILLAR_OFFSET_Y) * tile - cellLiftPx;
          const rPx = SUBTILE_PILLAR_RADIUS * tile;
          g.lineStyle(1.8, 0xf59e0b, 1);
          g.fillStyle(0xfbbf24, 0.28);
          g.fillCircle(cxPx, cyPx, rPx);
          g.strokeCircle(cxPx, cyPx, rPx);
        } else if (shape === "bottomHalf" || shape === "q12") {
          g.lineStyle(1, 0xfbbf24, 0.9);
          g.fillStyle(0xfbbf24, 0.2);
          g.fillRect(tx * tile, (ty + 0.5) * tile - cellLiftPx, tile, tile * 0.5);
          g.strokeRect(tx * tile, (ty + 0.5) * tile - cellLiftPx, tile, tile * 0.5);
        } else if (shape === "topHalf" || shape === "q3") {
          g.lineStyle(1, 0xfbbf24, 0.9);
          g.fillStyle(0xfbbf24, 0.2);
          g.fillRect(tx * tile, ty * tile - cellLiftPx, tile, tile * 0.5);
          g.strokeRect(tx * tile, ty * tile - cellLiftPx, tile, tile * 0.5);
        } else if (shape === "leftHalf" || shape === "q5") {
          g.lineStyle(1, 0xfbbf24, 0.9);
          g.fillStyle(0xfbbf24, 0.2);
          g.fillRect(tx * tile, ty * tile - cellLiftPx, tile * 0.5, tile);
          g.strokeRect(tx * tile, ty * tile - cellLiftPx, tile * 0.5, tile);
        } else if (shape === "rightHalf" || shape === "q10") {
          g.lineStyle(1, 0xfbbf24, 0.9);
          g.fillStyle(0xfbbf24, 0.2);
          g.fillRect((tx + 0.5) * tile, ty * tile - cellLiftPx, tile * 0.5, tile);
          g.strokeRect((tx + 0.5) * tile, ty * tile - cellLiftPx, tile * 0.5, tile);
        } else if (shape === "wallBase") {
          g.lineStyle(1, 0xfbbf24, 0.9);
          g.fillStyle(0xfbbf24, 0.22);
          g.fillRect(tx * tile, (ty + 0.62) * tile - cellLiftPx, tile, tile * 0.38);
          g.strokeRect(tx * tile, (ty + 0.62) * tile - cellLiftPx, tile, tile * 0.38);
        } else if (shape.startsWith("slope")) {
          g.lineStyle(1.2, 0xa78bfa, 0.92);
          g.fillStyle(0xa78bfa, 0.22);
          const l = tx * tile;
          const r = (tx + 1) * tile;
          const t = ty * tile - cellLiftPx;
          const b = (ty + 1) * tile - cellLiftPx;
          const pts =
            shape === "slopeNW"
              ? [{ x: l, y: t }, { x: r, y: t }, { x: l, y: b }]
              : shape === "slopeNE"
                ? [{ x: l, y: t }, { x: r, y: t }, { x: r, y: b }]
                : shape === "slopeSW"
                  ? [{ x: l, y: t }, { x: l, y: b }, { x: r, y: b }]
                  : [{ x: r, y: t }, { x: r, y: b }, { x: l, y: b }];
          g.fillPoints(pts as Phaser.Math.Vector2[], true, true);
          g.strokePoints(pts as Phaser.Math.Vector2[], true, true);
        } else {
          g.lineStyle(0.8, 0x94a3b8, 0.55);
          g.fillStyle(0x64748b, 0.14);
          g.fillRect(tx * tile, ty * tile - cellLiftPx, tile, tile);
          g.strokeRect(tx * tile, ty * tile - cellLiftPx, tile, tile);
        }
      }
    }

    // 플레이어 실제 서브타일 발밑 충돌 상자(에메랄드 9.0×7.0px, 3D 단차 들림 반영)
    const body = resolvePlayerBody(project, scene.session);
    const { halfW, halfH } = footHalfExtents(body.footprint, body.passRows);
    const playerLiftPx = scene.player ? spriteReliefLiftPx(scene.map, { x: (pPos.x + 0.5) * tile, y: (pPos.y + 1) * tile }) : 0;
    const fxPx = (pPos.x + 0.5 - halfW) * tile;
    const fyPx = (pPos.y + 0.5 - halfH) * tile - playerLiftPx;
    const fwPx = halfW * 2 * tile;
    const fhPx = halfH * 2 * tile;
    g.lineStyle(1.6, 0x34d399, 1);
    g.fillStyle(0x10b981, 0.34);
    g.fillRect(fxPx, fyPx, fwPx, fhPx);
    g.strokeRect(fxPx, fyPx, fwPx, fhPx);
  } else {
    // 고전 격자 모드 플레이어 몸체(녹색 16×16)
    g.lineStyle(1, 0x4ade80, 0.95);
    g.fillStyle(0x4ade80, 0.14);
    g.fillRect(pPos.x * tile, pPos.y * tile, tile, tile);
    g.strokeRect(pPos.x * tile, pPos.y * tile, tile, tile);
  }

  // 현재 무기 스윙 판정칸(시안)
  const lead = leadActorSwingProfile(scene);
  if (lead) {
    const span = Math.max(2, lead.range + 1);
    const cx = Math.round(pPos.x);
    const cy = Math.round(pPos.y);
    g.lineStyle(1, 0x38bdf8, 0.85);
    g.fillStyle(0x38bdf8, 0.16);
    for (let dy = -span; dy <= span; dy += 1) {
      for (let dx = -span; dx <= span; dx += 1) {
        const tx = cx + dx;
        const ty = cy + dy;
        if (!inBounds(scene.map, tx, ty)) continue;
        if (weaponSwingOverlapsBody(lead.archetype, scene.facing, pPos.x, pPos.y, lead.range, tx, ty, { width: 1, height: 1 })) {
          g.fillRect(tx * tile + 1, ty * tile + 1, Math.max(1, tile - 2), Math.max(1, tile - 2));
          g.strokeRect(tx * tile + 1, ty * tile + 1, Math.max(1, tile - 2), Math.max(1, tile - 2));
        }
      }
    }
  }

  // 적 몸통 사각(보스·선딜은 황금/적색 강조)
  for (const enemy of state.enemies.values()) {
    if (enemy.hp <= 0 || enemy.dying) continue;
    const pos = enemyTilePosition(scene, enemy.eventId);
    if (!pos) continue;
    const body = enemyBodyRectAt(enemy, pos.x, pos.y);
    const color = enemy.mode === "windup" ? 0xfacc15 : enemy.bossState?.isBoss ? 0xf97316 : 0xf87171;
    g.lineStyle(1, color, 0.95);
    g.fillStyle(color, 0.16);
    const rx = body.left * tile;
    const ry = body.top * tile;
    const rw = (body.right - body.left + 1) * tile;
    const rh = (body.bottom - body.top + 1) * tile;
    g.fillRect(rx, ry, rw, rh);
    g.strokeRect(rx, ry, rw, rh);
  }
}

function spawnPracticeDummyForScene(scene: PlaySceneContext): void {
  const project = store.getCurrent();
  const map = scene.map;
  if (!map || !Array.isArray(map.events)) return;
  const firstEnemy = project.database.enemies.find((e) => (e.stats?.maxHp ?? 0) > 0);
  if (!firstEnemy) return;
  const tunerOpen = typeof document !== "undefined" && Boolean(document.querySelector(".action-feel-tuner-root.is-open"));
  if (tunerOpen && (scene.facing === "right" || scene.tileX >= Math.floor(map.width * 0.45))) {
    scene.facing = "down";
  }
  const d = dirDelta(scene.facing);
  let tx = scene.tileX + d.x;
  let ty = scene.tileY + d.y;
  if (!inBounds(map, tx, ty) || !isPassable(project, map, tx, ty)) {
    tx = scene.tileX + d.x * 2;
    ty = scene.tileY + d.y * 2;
  }
  if (!inBounds(map, tx, ty)) return;
  const evId = `ev_tuner_dummy_${Date.now().toString(36)}`;
  map.events.push({
    id: evId,
    name: "연습 표적",
    x: tx,
    y: ty,
    trigger: { kind: "action" },
    commands: [],
    pages: [
      {
        id: `${evId}_p1`,
        name: "교전",
        conditions: [],
        graphic: { sprite: { type: "bundled", id: "tex_easyrpg_charset_monster1" }, direction: "down", pattern: 1 },
        trigger: { kind: "action" },
        priority: "same",
        actionEnemy: { enemyId: firstEnemy.id, onDefeatSelfSwitch: "A" },
        movement: { type: "fixed", speed: 3, frequency: 3 },
        commands: [],
      },
      {
        id: `${evId}_p2`,
        name: "처치됨",
        conditions: [{ kind: "selfSwitch", key: "A", value: true }],
        graphic: { transparent: true },
        trigger: { kind: "action" },
        priority: "below",
        overlapForbidden: false,
        movement: { type: "fixed", speed: 3, frequency: 3 },
        commands: [],
      },
    ],
  });
  scene.eventPositions[evId] = { x: tx, y: ty, direction: "down" };
  refreshSceneEntitiesAfterActionDefeat(scene);
  syncActionEnemiesForScene(scene);
}

// 실제 넉백. 규칙(방향/저항/막힘)은 resolveKnockback 이 정하고, 여기서는 런타임 좌표를 옮기고
// 스프라이트를 **새 타일로** 보낸다(예전에는 5px 밀었다가 제자리로 돌아와 위치가 그대로였다).
function applyKnockback(
  scene: PlaySceneContext,
  state: ActionCombatSceneState,
  enemy: ActionEnemyState,
  weaponKnockbackScale?: number,
): boolean {
  const kbScale = (state.config.knockbackScale ?? 1) * (weaponKnockbackScale ?? 1);
  if (kbScale <= 0.05) return false;
  const from = enemyTilePosition(scene, enemy.eventId);
  if (!from) return false;
  const project = store.getCurrent();
  const scaledResist = Math.max(0, Math.min(1, enemy.knockbackResist / Math.max(0.2, kbScale)));
  const outcome = resolveKnockback({
    enemyTile: from,
    playerTile: { x: scene.tileX, y: scene.tileY },
    knockbackResist: scaledResist,
    roll: nextSessionRandom(scene.session, "battle"),
    inBounds: (x, y) => inBounds(scene.map, x, y),
    isPassable: (x, y) => isPassable(project, scene.map, x, y),
    isOccupied: (x, y) => otherEnemyOccupiesTile(scene, state, enemy.eventId, x, y),
  });
  if (!outcome.displaced) {
    return outcome.reason === "blocked" || outcome.reason === "out-of-bounds";
  }
  moveRuntimeEventPosition(scene.eventPositions, enemy.eventId, outcome.x, outcome.y, scene.eventPositions[enemy.eventId]?.direction ?? "down");
  const sprite = scene.eventSprites.get(enemy.eventId);
  if (!sprite) return false;
  enemy.knockbackTween?.stop();
  enemy.knockbackTween = scene.tweens.add({
    targets: sprite,
    x: footprintSpriteX(outcome.x, enemy.footprint, mapTileSize(scene.map)),
    y: characterSpriteY(outcome.y, mapTileSize(scene.map)),
    duration: KNOCKBACK_TWEEN_MS,
    ease: "Quad.easeOut",
    onComplete: () => {
      enemy.knockbackTween = undefined;
      sprite.setPosition(footprintSpriteX(outcome.x, enemy.footprint, mapTileSize(scene.map)), characterSpriteY(outcome.y, mapTileSize(scene.map)));
    },
  });
  return false;
}

// 넉백 목적지가 다른 적의 **몸** 안인가. 앵커 비교만 하던 시절에는 3x3 적의 몸통 안으로
// 다른 적을 밀어 넣을 수 있었다.
function otherEnemyOccupiesTile(scene: PlaySceneContext, state: ActionCombatSceneState, selfEventId: string, x: number, y: number): boolean {
  for (const other of state.enemies.values()) {
    if (other.eventId === selfEventId) continue;
    const pos = enemyTilePosition(scene, other.eventId);
    if (pos && rectsOverlap(enemyBodyRectAt(other, pos.x, pos.y), pointRect(x, y))) return true;
  }
  return false;
}

function dominantAxisDir(dx: number, dy: number): Dir {
  if (Math.abs(dx) >= Math.abs(dy)) return dx >= 0 ? "right" : "left";
  return dy >= 0 ? "down" : "up";
}

function dirDelta(dir: Dir): { x: -1 | 0 | 1; y: -1 | 0 | 1 } {
  switch (dir) {
    case "down": return { x: 0, y: 1 };
    case "left": return { x: -1, y: 0 };
    case "right": return { x: 1, y: 0 };
    case "up": return { x: 0, y: -1 };
  }
}

function updateEnemyModes(scene: PlaySceneContext, state: ActionCombatSceneState, frameDeltaMs: number): void {
  const refs = combatantRefs(scene, state);
  for (const enemy of state.enemies.values()) {
    const slowMover = scene.autonomousNPCs.get(enemy.eventId);
    const deltaMs = frameDeltaMs * (slowMover ? actionFieldSlow.get(slowMover) ?? 1 : 1);
    enemy.attackCooldownMs = Math.max(0, enemy.attackCooldownMs - deltaMs);
    const pos = enemyTilePosition(scene, enemy.eventId);
    if (!pos) continue;
    // 원거리 적은 거리를 지킨다: 추객 묘버에 밴드를 심어 주면 붙지 않게 한다.
    const mover = scene.autonomousNPCs.get(enemy.eventId);
    if (mover) mover.kite = kiteBandForAttack(enemy.attackKit[0]) ?? undefined;
    const target = acquireEnemyTarget(scene, state, enemy, pos, refs);
    // 믄버는 기본적으로 플레이어를 췔는다. NPC 를 노릴 때만 목표 좌표를 심어 준다.
    if (mover) {
      mover.chaseTarget = target !== null && target.id !== PLAYER_COMBATANT_ID
        ? { x: target.x, y: target.y }
        : undefined;
    }
    const dx = (target?.x ?? pos.x) - pos.x;
    const dy = (target?.y ?? pos.y) - pos.y;
    const cheby = target ? Math.max(Math.abs(dx), Math.abs(dy)) : Number.POSITIVE_INFINITY;
    const attack = enemy.actionAttack;
    switch (enemy.mode) {
      case "combat": {
        if (!attack || enemy.attackCooldownMs > 0 || !target) break;
        const targetHealing = target.id === PLAYER_COMBATANT_ID && state.estus.drinkingRemainingMs > 0;
        if (enemy.attackKit.length > 1) {
          const picked = pickEnemyAttack(enemy.attackKit, enemy.lastAttackIndex, {
            distance: cheby,
            aligned: dx === 0 || dy === 0,
            hpPercent: (enemy.hp / Math.max(1, enemy.maxHp)) * 100,
            queuedComboIndex: enemy.queuedComboIndex,
            targetHealing,
          });
          enemy.queuedComboIndex = undefined;
          const chosen = picked >= 0 ? enemy.attackKit[picked] : undefined;
          if (chosen) {
            enemy.lastAttackIndex = picked;
            enemy.actionAttack = chosen;
            startWindup(scene, state, enemy, chosen, pos.x, pos.y, dx, dy);
          }
          break;
        }
        enemy.queuedComboIndex = undefined;
        if (attackIsEligible(attack, { distance: cheby, aligned: dx === 0 || dy === 0, hpPercent: 100, targetHealing })) {
          startWindup(scene, state, enemy, attack, pos.x, pos.y, dx, dy);
        }
        break;
      }
      case "windup": {
        enemy.modeTimerMs -= deltaMs;
        if (enemy.modeTimerMs <= 0) executeStrike(scene, state, enemy, attack, pos);
        else if (attack) {
          const totalWindup = Math.max(100, enemy.initialWindupMs ?? attack.windupMs);
          const elapsed = Math.max(0, totalWindup - enemy.modeTimerMs);
          const trackingRatio = attack.turnTrackingRatio ?? (state.config.ruleset === "soulslike" ? 0.55 : 0);
          if (trackingRatio > 0 && target && elapsed <= totalWindup * trackingRatio && (dx !== 0 || dy !== 0)) {
            const nextDir = dominantAxisDir(dx, dy);
            const curDir = scene.eventPositions[enemy.eventId]?.direction ?? "down";
            if (nextDir !== curDir) {
              if (mover) mover.facing = nextDir;
              moveRuntimeEventPosition(scene.eventPositions, enemy.eventId, pos.x, pos.y, nextDir);
              if (state.config.telegraphStyle !== "spriteTell") {
                enemy.telegraph?.destroy();
                enemy.telegraph = undefined;
                drawTelegraph(scene, state, enemy, attack, pos.x, pos.y, nextDir, dx, dy);
              }
            }
          }
          // 타격 직전 105ms 동안 적 스프라이트·예고가 밝게 튀어 패링/구르기 타이밍을 알려준다.
          const parryCue = enemy.modeTimerMs <= 105;
          if (state.config.telegraphStyle === "spriteTell") {
            updateSpriteTellWindup(scene, enemy, attack, pos.x, pos.y, elapsed / totalWindup, parryCue);
          } else {
            enemy.telegraph?.setAlpha(parryCue ? 0.88 : telegraphAlpha(elapsed, totalWindup));
            if (parryCue) scene.eventSprites.get(enemy.eventId)?.setTint?.(0xffdf88);
          }
        }
        break;
      }
      case "dash": {
        stepDash(scene, state, enemy, deltaMs);
        break;
      }
      case "stagger": {
        enemy.queuedComboIndex = undefined;
        const staggered = tickStagger({
          modeTimerMs: enemy.modeTimerMs,
          deltaMs,
          attackCooldownMs: enemy.attackCooldownMs,
          armCooldownMs: attack?.cooldownMs ?? DEFAULT_ATTACK_COOLDOWN_MS,
        });
        enemy.modeTimerMs = staggered.modeTimerMs;
        enemy.attackCooldownMs = staggered.attackCooldownMs;
        if (staggered.mode === "combat") endRecover(scene, enemy, attack);
        break;
      }
      case "recover": {
        enemy.modeTimerMs -= deltaMs;
        if (enemy.modeTimerMs <= 0) {
          if (enemy.queuedComboIndex !== undefined) {
            enemy.mode = "combat";
            enemy.attackCooldownMs = 0;
            if (mover) mover.actionFrozen = false;
            if (enemy.flashMs <= 0) scene.eventSprites.get(enemy.eventId)?.clearTint();
          } else {
            endRecover(scene, enemy, attack);
          }
        }
        break;
      }
    }
  }
}

function startWindup(
  scene: PlaySceneContext,
  state: ActionCombatSceneState,
  enemy: ActionEnemyState,
  attack: EnemyActionAttack,
  ex: number,
  ey: number,
  dx: number,
  dy: number,
): void {
  enemy.mode = "windup";
  const tempo = enemy.bossState ? bossTempoScale(enemy.bossState.phase) : 1;
  const windupDuration = state.config.ruleset === "soulslike"
    ? Math.max(120, Math.round(attack.windupMs * tempo * (attack.delayFeint ? 1.24 : 1)))
    : attack.windupMs;
  enemy.modeTimerMs = windupDuration;
  enemy.initialWindupMs = windupDuration;
  const mover = scene.autonomousNPCs.get(enemy.eventId);
  const wasInterpolating = mover?.activeMove != null;
  if (mover) {
    mover.actionFrozen = true;
    mover.facing = dominantAxisDir(dx, dy);
    mover.activeMove = null;
  }
  const sprite = scene.eventSprites.get(enemy.eventId);
  const targetX = footprintSpriteX(ex, enemy.footprint, mapTileSize(scene.map));
  const targetY = characterSpriteY(ey, mapTileSize(scene.map));
  // 보간 이동 중 선딜에 들어갈 때 정수 칸으로 순간이동하지 않고 55ms 동안 부드럽게 안착시킨다.
  if (sprite && wasInterpolating && Math.hypot((sprite.x ?? targetX) - targetX, (sprite.y ?? targetY) - targetY) > 1.5) {
    scene.tweens.add({ targets: sprite, x: targetX, y: targetY, duration: 55, ease: "Quad.easeOut" });
  } else if (sprite) {
    sprite.setPosition(targetX, targetY);
  }
  const dir = dominantAxisDir(dx, dy);
  moveRuntimeEventPosition(scene.eventPositions, enemy.eventId, ex, ey, dir);
  startWindupTelegraph(scene, enemy, sprite);
  drawTelegraph(scene, state, enemy, attack, ex, ey, dir, dx, dy);
}

// windup 예고 시각화: 공격 범위는 캐릭터 발밑 바닥 예고 칸(drawTelegraph) 또는 도트 예비동작(spriteTell)이 보여준다.
function startWindupTelegraph(_scene: PlaySceneContext, _enemy: ActionEnemyState, sprite: Phaser.GameObjects.Sprite | undefined): void {
  if (!sprite) return;
  stopWindupTelegraph(_scene, _enemy);
  sprite.setAlpha?.(1);
}

// windup 종료/취소 시 예고 시각화 원복. tint 나 코일 오프셋이 남지 않도록 정위치로 되돌린다.
function stopWindupTelegraph(scene: PlaySceneContext, enemy: ActionEnemyState): void {
  if (enemy.windupTween) {
    enemy.windupTween.stop();
    enemy.windupTween = undefined;
  }
  const sprite = scene.eventSprites.get(enemy.eventId);
  if (!sprite) return;
  sprite.setAlpha(1);
  const pos = scene.eventPositions[enemy.eventId];
  if (pos && !enemy.knockbackTween) {
    const tile = mapTileSize(scene.map);
    sprite.setPosition(footprintSpriteX(pos.x, enemy.footprint, tile), characterSpriteY(pos.y, tile));
  }
  // 피격 흰색 플래시가 진행 중이면 그 tint 를 지우지 않는다.
  if (enemy.flashMs <= 0) sprite.clearTint();
}

/** 소울라이크 도트 예비동작(spriteTell): MMO 바닥 정답 장판을 치우고 적 몸의 백스텝 코일·안광 섬광·타격 직전 칼날 번뜩임만으로 모션을 읽게 한다. */
function updateSpriteTellWindup(
  scene: PlaySceneContext,
  enemy: ActionEnemyState,
  attack: EnemyActionAttack,
  ex: number,
  ey: number,
  progress01: number,
  parryCue: boolean,
): void {
  const tile = mapTileSize(scene.map);
  const sprite = scene.eventSprites.get(enemy.eventId);
  const dir = scene.eventPositions[enemy.eventId]?.direction ?? "down";
  const d = dirDelta(dir);
  const baseX = footprintSpriteX(ex, enemy.footprint, tile);
  const baseY = characterSpriteY(ey, tile);
  // 엇박(delayFeint)은 60~85% 구간에서 무기를 치켜든 채 정지해 이른 패닉 구르기를 유도한다.
  const coilCurve = attack.delayFeint && progress01 > 0.56 && progress01 < 0.86
    ? 1
    : Math.sin(Math.min(1, progress01 * 1.15) * (Math.PI * 0.5));
  const coilPx = (enemy.bossState?.isBoss ? 5.2 : 3.4) * coilCurve;
  if (sprite && !enemy.knockbackTween) {
    sprite.setPosition(baseX - d.x * coilPx, baseY - d.y * coilPx - coilCurve * 1.6);
    if (parryCue) {
      sprite.setTint?.(0xfff1a8);
    } else if (attack.healPunish) {
      sprite.setTint?.(0xff8a80);
    } else if (enemy.flashMs <= 0) {
      sprite.clearTint?.();
    }
  }
  const g = enemy.telegraph;
  if (!g) return;
  g.clear();
  const headY = baseY - Math.max(14, enemy.footprint.height * tile * 0.62);
  const eyeX = baseX + d.x * 4;
  const ringColor = parryCue ? 0xfff3b0 : attack.delayFeint ? 0xf97316 : 0xef4444;
  const radius = (enemy.bossState?.isBoss ? 13 : 8) * (0.65 + progress01 * 0.5);
  g.lineStyle(parryCue ? 2.2 : 1.4, ringColor, parryCue ? 0.95 : 0.62);
  g.strokeCircle(eyeX, headY, radius);
  // 십자 안광 번뜩임
  const flare = parryCue ? 7 : 4;
  g.fillStyle(parryCue ? 0xffffff : 0xff6b6b, parryCue ? 0.95 : 0.8);
  g.fillRect(eyeX - flare, headY - 1, flare * 2, 2);
  g.fillRect(eyeX - 1, headY - flare, 2, flare * 2);
  g.setAlpha(1);
}

function drawTelegraph(
  scene: PlaySceneContext,
  state: ActionCombatSceneState,
  enemy: ActionEnemyState,
  attack: EnemyActionAttack,
  ex: number,
  ey: number,
  dir: Dir,
  dx: number,
  dy: number,
): void {
  const graphics = scene.add.graphics();
  if (state.config.telegraphStyle === "spriteTell") {
    graphics.setDepth(COMBAT_DEPTH + 2);
    enemy.telegraph = graphics;
    updateSpriteTellWindup(scene, enemy, attack, ex, ey, 0, false);
    return;
  }
  // 바닥 예고 칸은 지형·바닥 해치 위, 모든 서 있는 캐릭터(same=200,000+) 아래에 그려 주인공/동료 도트를 주황 베일로 덮지 않는다.
  graphics.setDepth(characterDepth("same", 0) - 10);
  graphics.fillStyle(0xff3322, 1);
  const project = store.getCurrent();
  const cells: { x: number; y: number }[] = [];
  if (attack.kind === "melee") {
    // 예고는 executeStrike 와 **같은 호**를 그려야 한다 — 몸 사각에서 뻗는 호로 맞춘다.
    cells.push(...enemyMeleeCells(attack.shape, dir, ex, ey, attack.range, enemy.footprint));
  } else if (attack.kind === "dash") {
    const delta = dirDelta(dir);
    for (let step = 1; step <= attack.range; step += 1) {
      const cx = ex + delta.x * step;
      const cy = ey + delta.y * step;
      if (!inBounds(scene.map, cx, cy) || !isPassable(project, scene.map, cx, cy)) break;
      cells.push({ x: cx, y: cy });
    }
  } else {
    const len = Math.max(1, Math.round(Math.hypot(dx, dy)));
    for (let step = 1; step <= Math.min(attack.range, len); step += 1) {
      const cx = ex + Math.round((dx / len) * step);
      const cy = ey + Math.round((dy / len) * step);
      if (!inBounds(scene.map, cx, cy)) break;
      if (!cells.some((c) => c.x === cx && c.y === cy)) cells.push({ x: cx, y: cy });
    }
  }
  enemy.telegraph = graphics;
  const tile = mapTileSize(scene.map);
  for (const cell of cells) {
    const rx = characterSpriteX(cell.x, tile) - tile / 2;
    const ry = characterSpriteY(cell.y, tile) - tile;
    // 외곽 경계 테두리 + 안쪽 반투명 면으로 바닥 가독성을 높인다.
    graphics.fillStyle(0xffaa66, 0.95);
    graphics.fillRect(rx, ry, tile, tile);
    graphics.fillStyle(0xff3322, 0.72);
    graphics.fillRect(rx + 1, ry + 1, Math.max(1, tile - 2), Math.max(1, tile - 2));
  }
  graphics.setAlpha(telegraphAlpha(0, attack.windupMs));
}

function tryEnemyStrikeLunge(
  scene: PlaySceneContext,
  state: ActionCombatSceneState,
  enemy: ActionEnemyState,
  from: { readonly x: number; readonly y: number },
  dir: Dir,
  lungeTiles: number,
): { readonly x: number; readonly y: number } {
  if (lungeTiles <= 0) return from;
  const project = store.getCurrent();
  const delta = dirDelta(dir);
  let curX = from.x;
  let curY = from.y;
  for (let step = 1; step <= lungeTiles; step += 1) {
    const nx = curX + delta.x;
    const ny = curY + delta.y;
    const nextRect = enemyBodyRectAt(enemy, nx, ny);
    let blocked = false;
    for (let ry = nextRect.top; ry <= nextRect.bottom && !blocked; ry += 1) {
      for (let rx = nextRect.left; rx <= nextRect.right; rx += 1) {
        if (!inBounds(scene.map, rx, ry) || !isPassable(project, scene.map, rx, ry)) {
          blocked = true;
          break;
        }
        if ((rx === scene.tileX && ry === scene.tileY) || otherEnemyOccupiesTile(scene, state, enemy.eventId, rx, ry)) {
          blocked = true;
          break;
        }
      }
    }
    if (blocked) break;
    curX = nx;
    curY = ny;
  }
  if (curX !== from.x || curY !== from.y) {
    moveRuntimeEventPosition(scene.eventPositions, enemy.eventId, curX, curY, dir);
    const sprite = scene.eventSprites.get(enemy.eventId);
    if (sprite) {
      const tile = mapTileSize(scene.map);
      const tx = footprintSpriteX(curX, enemy.footprint, tile);
      const ty = characterSpriteY(curY, tile);
      scene.tweens?.add?.({ targets: sprite, x: tx, y: ty, duration: 80, ease: "Cubic.easeOut" });
    }
  }
  return { x: curX, y: curY };
}

function executeStrike(scene: PlaySceneContext, state: ActionCombatSceneState, enemy: ActionEnemyState, attack: EnemyActionAttack | undefined, pos: { x: number; y: number }): void {
  enemy.telegraph?.destroy();
  enemy.telegraph = undefined;
  stopWindupTelegraph(scene, enemy);
  if (!attack) {
    endRecover(scene, enemy, attack);
    return;
  }
  const dir = scene.eventPositions[enemy.eventId]?.direction ?? "down";
  const targetId = enemy.targetId;
  const tiles = targetId !== undefined ? targetTiles(scene, targetId) : [];
  if (attack.kind === "melee") {
    const defaultBossLunge = state.config.ruleset === "soulslike" && enemy.bossState?.isBoss ? 1 : 0;
    const strikeOrigin = tryEnemyStrikeLunge(scene, state, enemy, pos, dir, attack.lungeTiles ?? defaultBossLunge);
    // 스윙 원점은 앵커가 아니라 **몸 사각의 앞면**이다 — 3x3 적이 팔을 뻗으면 사거리가
    // 앵커에서만 자라는 게 아니라 몸통 폭 전체에서 자란다. 1x1 이면 앵커 한 칸이라 항등이다.
    const arc = enemyMeleeCells(attack.shape, dir, strikeOrigin.x, strikeOrigin.y, attack.range, enemy.footprint);
    const hit = tiles.find((tile) => cellInArc(arc, tile.x, tile.y));
    if (hit && targetId !== undefined) {
      damageActionTarget(scene, state, enemy, targetId, attack.damage, hit.x, hit.y);
    }
    if (enemy.mode !== "stagger") {
      enterRecoverOrQueueCombo(state, enemy, attack, strikeOrigin, tiles[0]);
    }
    return;
  }
  if (attack.kind === "projectile") {
    spawnProjectileFrom(scene, state, {
      faction: "enemy",
      ownerId: enemy.eventId,
      ownerFactionId: enemy.factionId,
      x: pos.x,
      y: pos.y,
      dirX: 0,
      dirY: 0,
      aimAt: tiles[0],
      speedTilesPerSec: attack.projectileSpeedTilesPerSec ?? DEFAULT_PROJECTILE_SPEED_TILES_PER_SEC,
      damage: attack.damage,
      elementId: undefined,
      maxRangeTiles: attack.range,
      color: 0xff7733,
    });
    enterRecoverOrQueueCombo(state, enemy, attack, pos, tiles[0]);
    return;
  }
  const delta = dirDelta(dir);
  const nextX = pos.x + delta.x;
  const nextY = pos.y + delta.y;
  enemy.dash = { dirX: delta.x, dirY: delta.y, tilesLeft: attack.range, stepProgressMs: 0, fromX: pos.x, fromY: pos.y, toX: nextX, toY: nextY };
  enemy.mode = "dash";
}

function enterRecoverOrQueueCombo(
  state: ActionCombatSceneState,
  enemy: ActionEnemyState,
  attack: EnemyActionAttack,
  enemyPos: { readonly x: number; readonly y: number },
  targetPos: { readonly x: number; readonly y: number } | undefined,
): void {
  if (
    state.config.ruleset === "soulslike"
    && attack.comboNextIndex !== undefined
    && attack.comboNextIndex >= 0
    && attack.comboNextIndex < enemy.attackKit.length
    && targetPos
  ) {
    const nextAtk = enemy.attackKit[attack.comboNextIndex];
    const dist = Math.max(Math.abs(targetPos.x - enemyPos.x), Math.abs(targetPos.y - enemyPos.y));
    const maxChainDist = (nextAtk?.range ?? attack.range) + (nextAtk?.lungeTiles ?? 1) + 1;
    if (dist <= maxChainDist) {
      enemy.queuedComboIndex = attack.comboNextIndex;
      enemy.mode = "recover";
      enemy.modeTimerMs = Math.min(180, Math.max(95, Math.round(attack.recoverMs * 0.35)));
      return;
    }
  }
  enterRecover(enemy, attack);
}

function enterRecover(enemy: ActionEnemyState, attack: EnemyActionAttack): void {
  enemy.mode = "recover";
  enemy.modeTimerMs = attack.recoverMs;
}

function endRecover(scene: PlaySceneContext, enemy: ActionEnemyState, attack: EnemyActionAttack | undefined): void {
  enemy.mode = "combat";
  enemy.dash = undefined;
  const tempo = enemy.bossState ? bossTempoScale(enemy.bossState.phase) : 1;
  enemy.attackCooldownMs = Math.round((attack?.cooldownMs ?? DEFAULT_ATTACK_COOLDOWN_MS) * tempo);
  const mover = scene.autonomousNPCs.get(enemy.eventId);
  if (mover) mover.actionFrozen = false;
  if (enemy.flashMs <= 0) scene.eventSprites.get(enemy.eventId)?.clearTint();
}

function stepDash(scene: PlaySceneContext, state: ActionCombatSceneState, enemy: ActionEnemyState, deltaMs: number): void {
  const dash = enemy.dash;
  const attack = enemy.actionAttack;
  if (!dash || !attack) {
    endRecover(scene, enemy, attack);
    return;
  }
  dash.stepProgressMs += deltaMs;
  const sprite = scene.eventSprites.get(enemy.eventId);
  if (dash.stepProgressMs < DASH_STEP_MS) {
    if (sprite) {
      const progress = dash.stepProgressMs / DASH_STEP_MS;
      sprite.setPosition(
        footprintSpriteX(dash.fromX + (dash.toX - dash.fromX) * progress, enemy.footprint, mapTileSize(scene.map)),
        characterSpriteY(dash.fromY + (dash.toY - dash.fromY) * progress, mapTileSize(scene.map))
      );
    }
    return;
  }
  dash.stepProgressMs = 0;
  const project = store.getCurrent();
  const targetId = enemy.targetId;
  const tiles = targetId !== undefined ? targetTiles(scene, targetId) : [];
  // 돌진 명중은 도착 칸의 **몸 사각**이 대상 칸을 덮는지로 본다. 앵커 일치만 보면
  // 3x3 적이 대상을 몸으로 관통하며 지나간다. 1x1 이면 사각이 앵커 한 칸이라 항등이다.
  const dashBody = enemyBodyRectAt(enemy, dash.toX, dash.toY);
  const hitTile = tiles.find((tile) => rectsOverlap(dashBody, pointRect(tile.x, tile.y)));
  const hitsTarget = hitTile !== undefined;
  if (hitsTarget || !inBounds(scene.map, dash.toX, dash.toY) || !isPassable(project, scene.map, dash.toX, dash.toY)) {
    if (hitsTarget && targetId !== undefined) {
      damageActionTarget(scene, state, enemy, targetId, attack.damage, dash.fromX, dash.fromY);
    }
    if (sprite) sprite.setPosition(footprintSpriteX(dash.fromX, enemy.footprint, mapTileSize(scene.map)), characterSpriteY(dash.fromY, mapTileSize(scene.map)));
    if (enemy.mode !== "stagger") {
      enterRecover(enemy, attack);
    }
    return;
  }
  moveRuntimeEventPosition(scene.eventPositions, enemy.eventId, dash.toX, dash.toY, scene.eventPositions[enemy.eventId]?.direction ?? "down");
  dash.tilesLeft -= 1;
  // 인접 판정도 몸 사각을 1칸 부풀려서 본다 — 앵커 체비셰프 거리로 재면 3x3 적의 몸이
  // 대상에 이미 닿아 있는데도 "아직 2칸" 이라 돌진을 계속한다.
  const adjacentToTarget = tiles.some((tile) => rectsOverlap(expandRect(dashBody, 1), pointRect(tile.x, tile.y)));
  if (dash.tilesLeft <= 0 || adjacentToTarget) {
    enterRecover(enemy, attack);
    return;
  }
  dash.fromX = dash.toX;
  dash.fromY = dash.toY;
  dash.toX += dash.dirX;
  dash.toY += dash.dirY;
}

interface ProjectileSpawnSpec {
  readonly fieldStatus?: ActionSkillProfile["fieldStatus"];
  readonly faction: "enemy" | "player";
  readonly ownerId: string;
  readonly ownerFactionId: string;
  readonly x: number;
  readonly y: number;
  readonly dirX: number;
  readonly dirY: number;
  readonly aimAt?: { readonly x: number; readonly y: number } | undefined;
  readonly speedTilesPerSec: number;
  readonly damage: number;
  readonly elementId: string | undefined;
  readonly maxRangeTiles: number;
  readonly color: number;
}

function spawnProjectileFrom(scene: PlaySceneContext, state: ActionCombatSceneState, spec: ProjectileSpawnSpec): void {
  let dirX = spec.dirX;
  let dirY = spec.dirY;
  if (spec.aimAt) {
    const dx = spec.aimAt.x - spec.x;
    const dy = spec.aimAt.y - spec.y;
    const len = Math.max(0.001, Math.hypot(dx, dy));
    dirX = dx / len;
    dirY = dy / len;
  }
  const object = scene.add.circle(characterSpriteX(spec.x, mapTileSize(scene.map)), characterSpriteY(spec.y, mapTileSize(scene.map)) - mapTileSize(scene.map) / 2, 3, spec.color);
  object.setDepth(COMBAT_DEPTH + 1);
  object.setStrokeStyle(1, spec.faction === "player" ? 0xddf4ff : 0xffdd88);
  state.projectileSerial += 1;
  state.projectiles.push({
    id: state.projectileSerial,
    faction: spec.faction,
    ownerId: spec.ownerId,
    ownerFactionId: spec.ownerFactionId,
    x: spec.x,
    y: spec.y,
    dirX,
    dirY,
    flightHeight: terrainHeight(scene.map, Math.round(spec.x), Math.round(spec.y)) + (scene.map.terrainDesign?.gameplay?.eyeHeight ?? 1),
    speedTilesPerMs: spec.speedTilesPerSec / 1000,
    damage: spec.damage,
    color: spec.color,
    elementId: spec.elementId,
    fieldStatus: spec.fieldStatus,
    traveledTiles: 0,
    maxRangeTiles: spec.maxRangeTiles,
    object,
  });
  if (spec.faction === "enemy") {
    observeCombat(scene, "enemy-projectile", state.projectiles.length - 1, state.projectiles.length, spec.ownerId);
  }
}

function updateProjectiles(scene: PlaySceneContext, state: ActionCombatSceneState, deltaMs: number): void {
  if (state.projectiles.length === 0) return;
  const project = store.getCurrent();
  const subPos = readSceneSubtilePosition(scene);
  const playerTiles = [{ x: scene.tileX, y: scene.tileY }];
  if (!subPos && scene.moving) playerTiles.push({ x: scene.movingTo.x, y: scene.movingTo.y });
  for (let i = state.projectiles.length - 1; i >= 0; i -= 1) {
    const p = state.projectiles[i]!;
    let remaining = p.speedTilesPerMs * deltaMs;
    let consumed = false;
    let blocked = false;
    while (remaining > 0 && !consumed && !blocked) {
      const step = Math.min(0.5, remaining, p.maxRangeTiles - p.traveledTiles);
      if (step <= 0) { blocked = true; break; }
      remaining -= step;
      p.x += p.dirX * step;
      p.y += p.dirY * step;
      p.traveledTiles += step;
      const tx = Math.round(p.x);
      const ty = Math.round(p.y);
      blocked = !inBounds(scene.map, tx, ty) || !isPassable(project, scene.map, tx, ty) || terrainBlocksProjectile(scene.map, tx, ty, p.flightHeight);
      if (blocked) break;
      // 유탄 명중: 발사자 진영에 우호(1 이상)가 아닌 전투원은 전부 맞는다.
      // 서브타일 모드에서는 정수 반올림 칸 대신 실제 연속 발·몸통 원형 반경(0.46타일)으로 정밀 판정해 반 칸(8px) 옆걸음 회피가 작동한다!
      const hitsPlayer = subPos
        ? Math.hypot(p.x - subPos.x, p.y - subPos.y) <= 0.46
        : playerTiles.some((t) => t.x === tx && t.y === ty);
      if (
        p.ownerId !== PLAYER_COMBATANT_ID
        && isHittableByFaction(effectiveFactionStance(state.factions, state.factionStanceOverrides, p.ownerFactionId, PLAYER_FACTION_ID))
        && hitsPlayer
      ) {
        const result = damagePlayer(scene, state, p.damage, tx, ty, p.ownerId);
        if (result === "parry" && state.projectiles.length < 128) {
          // 저스트 가드(패링)로 적 투사체를 쳐내면 발사자에게 1.4배 위력으로 반사된다.
          spawnProjectileFrom(scene, state, {
            faction: "player",
            ownerId: PLAYER_COMBATANT_ID,
            ownerFactionId: PLAYER_FACTION_ID,
            x: p.x,
            y: p.y,
            dirX: -p.dirX,
            dirY: -p.dirY,
            speedTilesPerSec: Math.min(24, Math.max(10, p.speedTilesPerMs * 1350)),
            damage: Math.max(1, Math.round(p.damage * 1.4)),
            elementId: p.elementId,
            maxRangeTiles: Math.max(6, p.maxRangeTiles),
            color: 0xffe885,
          });
        }
        consumed = true;
        break;
      }
      for (const enemy of [...state.enemies.values()]) {
        if (enemy.eventId === p.ownerId || enemy.dying || enemy.hp <= 0) continue;
        const pos = enemyTilePosition(scene, enemy.eventId);
        // 투사체는 **몸 사각** 어디에 닿아도 명중이다 — 앵커 칸만 보면 3x3 적을 관통했다.
        // 진영 게이트는 main 의 판정을 그대로 통과시킨다(기하만 넓힌다).
        if (!pos || !rectsOverlap(enemyBodyRectAt(enemy, pos.x, pos.y), pointRect(tx, ty))) continue;
        if (!isHittableByFaction(effectiveFactionStance(state.factions, state.factionStanceOverrides, p.ownerFactionId, enemy.factionId))) continue;
        const multiplier = typeChartMultiplierForTypes(project, p.elementId, [], monsterTypesForRecord(project, enemy.enemyId));
        const damage = Math.max(1, Math.round(p.damage * multiplier));
        if (p.ownerId === PLAYER_COMBATANT_ID) {
          hitActionEnemy(scene, state, enemy, damage, tx, ty);
          applyActionFieldStatus(scene, enemy, { kind: "projectile", damage: p.damage, range: p.maxRangeTiles, fieldStatus: p.fieldStatus });
        }
        else damageEnemyByNpc(scene, state, enemy, p.ownerId, damage);
        consumed = true;
        break;
      }
    }
    p.object.setPosition(characterSpriteX(p.x, mapTileSize(scene.map)), characterSpriteY(p.y, mapTileSize(scene.map)) - mapTileSize(scene.map) / 2 - (scene.map.terrainDesign?.gameplay?.projectileHeight ? (p.flightHeight - (scene.map.terrainDesign.gameplay.eyeHeight ?? 1)) * mapTileSize(scene.map) : 0));
    if (consumed || blocked || p.traveledTiles >= p.maxRangeTiles) {
      p.object.destroy();
      state.projectiles.splice(i, 1);
    }
  }
}
