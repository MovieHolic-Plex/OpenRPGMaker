import { terrainHeight, terrainBlocksProjectile, terrainLineOfSight, terrainVisionRange } from "@/project/terrainGameplay";
import { mapTileSize } from "@/project/tileGeometry";
import { playerCharacterScale } from "@/player/playerCharacterScale";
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
  bossTempoScale,
  checkBossPhaseTransition,
  createBossRuntimeState,
  POISE_DAMAGE_FINISHER,
  POISE_DAMAGE_HEAVY,
  POISE_DAMAGE_LIGHT,
  POISE_DAMAGE_PARRY,
  POISE_DAMAGE_SKILL,
  tickBossRuntimeState,
} from "@/battle/action/bossPhase";
import { resolveKnockback } from "@/battle/action/knockback";
import { resolveDodgeStep } from "@/battle/action/dodge";
import { guardedDamage, resolveGuardStep } from "@/battle/action/guard";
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
import { hasLeadActor1PoseSheets, restorePlayerBasePose, syncPlayerAutoPose } from "@/player/playerAutoPose";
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

export function initializeActionCombatForScene(scene: PlaySceneContext): void {
  destroyActionCombatVisuals(scene);
  const project = store.getCurrent();
  if (!isActionCombatMap(project, scene.map)) {
    scene.actionCombatState = null;
    scene.input_.setAttackMode(false);
    return;
  }
  const config = resolveActionCombatConfig(project);
  const state: ActionCombatSceneState = {
    config,
    factions: resolveFactionTable(project.factions),
    factionStanceOverrides: scene.session.factionStanceOverrides ??= {},
    enemies: new Map(),
    projectiles: [],
    projectileSerial: 0,
    playerIframesMs: 0,
    dodgeIframesMs: 0,
    dodgeRollMs: 0,
    playerFlashMs: 0,
    swingCooldownMs: 0,
    combo: createComboTracker(),
    attackBuffer: createAttackBuffer(),
    stamina: ACTION_STAMINA_MAX,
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
  if (!state.hud && (config.hearts || config.stamina || hasBoss || scene.map.actionArena)) {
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
  state.debugGraphics?.destroy();
  syncDetachedGuardShield(scene, false);
  syncDetachedIdleWeapon(scene, false);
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
    if (!scene.playerHop && !doorWalkInActive(scene)) restorePlayerBasePose(scene);
    return;
  }
  // 히트스톱: 남은 시간이 있으면 이번 프레임 갱신을 건너뛴다(입력 큐는 막지 않음).
  const hitstop = consumeHitstop(state.hitstopMs, deltaMs);
  state.hitstopMs = hitstop.nextRemainingMs;
  if (hitstop.skipUpdate) return;
  syncActionEnemiesForScene(scene);
  // 슬롯 순환 엣지는 이동/조사 경로가 아니라 여기서 바로 소모한다.
  if (scene.input_.consumeSkillCycleEdge()) cycleActionSkillSlotForScene(scene, state);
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
  const usesDetachedRig = !hasLeadActor1PoseSheets(scene);
  syncDetachedGuardShield(scene, usesDetachedRig && state.guarding, state.parryFlashMs > 0);
  syncDetachedIdleWeapon(scene, usesDetachedRig && !state.guarding);
  redrawProjectileTrails(scene, state.projectileGraphics, state.projectiles);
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
  if (state.arenaBannerMs && state.arenaBannerMs > 0) {
    state.arenaBannerMs = Math.max(0, state.arenaBannerMs - deltaMs);
    if (state.arenaBannerMs === 0) state.arenaBannerText = undefined;
  }
  tickComboTracker(state.combo, deltaMs);
  // 쿨다운 중 눌린 공격은 버퍼에 기록되고, 쿨다운이 끝나는 프레임에 딱 한 번 발화한다.
  const cooldownBefore = state.swingCooldownMs;
  state.swingCooldownMs = Math.max(0, cooldownBefore - deltaMs);
  const buffered = tickAttackBuffer(state.attackBuffer, cooldownBefore, deltaMs);
  if (buffered.fired) performActionCombatSwing(scene, state);
  if (state.config.staminaEnabled) {
    // 가드를 잡고 있는 동안은 회복하지 않는다 — 그러지 않으면 드레인이 리젬에 상쇄되어 상시 가드가 공짜가 된다.
    if (!state.guarding) {
      const before = state.stamina;
      const regenPerSec = state.config.staminaRegenPerSec ?? ACTION_STAMINA_REGEN_PER_SEC;
      state.stamina = Math.min(ACTION_STAMINA_MAX, state.stamina + (regenPerSec * deltaMs) / 1000);
      if (state.stamina > before) observeCombat(scene, "stamina-recovered", before, state.stamina);
    }
  }
  if (state.playerFlashMs > 0) {
    state.playerFlashMs = Math.max(0, state.playerFlashMs - deltaMs);
    if (state.playerFlashMs === 0) scene.player.clearTint();
  }
  for (const enemy of state.enemies.values()) {
    if (enemy.bossState) {
      tickBossRuntimeState(enemy.bossState, deltaMs);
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

// 대상이 이번 프레임에 점유한 칸들. 플레이어는 이동 중 예약 칸까지 포함한다(기존 판정과 동일).
function targetTiles(scene: PlaySceneContext, targetId: string): { x: number; y: number }[] {
  if (targetId === PLAYER_COMBATANT_ID) {
    const tiles = [{ x: scene.tileX, y: scene.tileY }];
    if (scene.moving) tiles.push({ x: scene.movingTo.x, y: scene.movingTo.y });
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

/** 보간 이동 중인 플레이어의 실시간 소수 타일 좌표(정지 중이면 정수 tileX/tileY). */
function playerFractionalTilePosition(scene: PlaySceneContext): { readonly x: number; readonly y: number } {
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

// Shift 새 눌림 + 이동이 결합될 때 1회 버스트 회피 롤을 발동한다.
// 누른 채 계속 달릴 때 스태미나가 0까지 연속 증발하던 문제를 막고, 잔상·가속을 함께 부여한다.
function updatePlayerDodge(scene: PlaySceneContext, state: ActionCombatSceneState, deltaMs: number): void {
  const dodgeArmed = typeof scene.input_.isDodgeArmed === "function"
    ? scene.input_.isDodgeArmed()
    : scene.dashing;
  const requested = state.config.staminaEnabled && !state.guarding && dodgeArmed && scene.moving && scene.inputEnabled;
  const outcome = resolveDodgeStep({
    stamina: state.stamina,
    cost: state.config.dodgeStaminaCost,
    iframesMs: state.config.dodgeIframesMs,
    activeIframesMs: state.dodgeIframesMs,
    deltaMs,
    requested,
  });
  const before = state.stamina;
  state.stamina = outcome.stamina;
  state.dodgeIframesMs = outcome.iframesRemainingMs;
  if (outcome.started) {
    scene.input_.consumeDodgeArm?.();
    state.dodgeRollMs = Math.min(260, Math.max(170, outcome.iframesRemainingMs));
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
    dodging: state.dodgeIframesMs > 0,
  });
  state.stamina = outcome.stamina;
  state.guarding = outcome.guarding;
  state.guardMultiplier = outcome.damageMultiplier;
  state.guardHeldMs = advanceGuardHoldWindow(state.guardHeldMs, requested, deltaMs);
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
          const poiseRes = applyBossPoiseDamage(attacker.bossState, POISE_DAMAGE_PARRY);
          if (poiseRes.triggeredBreak) {
            staggerActionEnemy(scene, attacker, BOSS_BREAK_DURATION_MS);
            attacker.groggyMs = BOSS_BREAK_DURATION_MS;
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

  const dealt = defense.damageDealt;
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
  setFillTint(scene.player, state.guarding ? 0x88bbff : 0xff7777);
  shakeActionCamera(scene, state, 90, 0.006);
  playActionSe(SE_PLAYER_HURT_RESOURCE_ID);
  // 플레이어 피격 숫자는 적 위치가 아니라 플레이어 머리 위에 띄운다.
  spawnDamageNumber(scene, playerWorldX, playerWorldY, `-${dealt}`, state.guarding ? "#9bd0ff" : "#ff6655");
  if (vitals.hp <= 0) killPartyForActionCombat(scene);
  return "damaged";
}

function killPartyForActionCombat(scene: PlaySceneContext): void {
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
  // 쿨다운 중 입력은 유지된다: 버퍼에 기록해 두면 쿨다운이 끝나는 프레임에 한 번 발화한다.
  if (state.swingCooldownMs > 0) {
    bufferAttackPress(state.attackBuffer);
    return;
  }
  performActionCombatSwing(scene, state);
}

function performActionCombatSwing(scene: PlaySceneContext, state: ActionCombatSceneState): void {
  const swingCost = state.config.swingStaminaCost ?? ACTION_SWING_STAMINA_COST;
  if (state.config.staminaEnabled && state.stamina < swingCost) return;
  const lead = leadActorSwingProfile(scene);
  if (!lead) return;
  const step = advanceComboSwing(state.combo, lead.archetype, lead.cooldownMs);
  state.swingCooldownMs = Math.max(50, Math.round(lead.cooldownMs * step.cooldownMultiplier));
  if (state.config.staminaEnabled) {
    const before = state.stamina;
    state.stamina = Math.max(0, state.stamina - swingCost);
    observeCombat(scene, "stamina-spent", before, state.stamina);
  }
  const pPos = playerFractionalTilePosition(scene);
  flashSwingArc(scene, scene.facing, lead.range, lead.archetype, step, pPos);
  pulsePlayerSwing(scene, step, scene.facing);
  syncPlayerAutoPose(scene);
  // Actor1 포함 모든 캐릭터 스윙 시 실제 장착 무기 도트 블레이드 피벗 스윙을 함께 재생해 시각적 타격 궤적을 명확히 한다.
  playDetachedWeaponSwing(scene, scene.facing, lead.archetype, step, Math.min(230, Math.max(135, state.swingCooldownMs)));
  playActionSe(SE_SWING_RESOURCE_ID);
  const project = store.getCurrent();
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
    const groggyMult = bossBroken
      ? BOSS_BREAK_DAMAGE_MULTIPLIER
      : (enemy.groggyMs ?? 0) > 0
        ? 1.35
        : 1;
    const posMult = (backstab ? BACKSTAB_DAMAGE_MULTIPLIER : 1) * (spearTip ? SPEAR_TIP_DAMAGE_MULTIPLIER : 1);
    const typeMult = typeChartMultiplierForTypes(project, lead.elementId, [], monsterTypesForRecord(project, enemy.enemyId));
    const damage = Math.max(1, Math.round(base * stepDamageMult * counterMult * groggyMult * posMult * typeMult));
    const tag = bossBroken ? "BREAK" : counterActive ? "COUNTER!" : backstab ? "BACKSTAB!" : spearTip ? "CRITICAL!" : undefined;
    const heavyWallSlam = lead.archetype === "heavy" || step.finisher;
    const defaultPoise = lead.archetype === "heavy"
      ? POISE_DAMAGE_HEAVY
      : step.finisher
        ? POISE_DAMAGE_FINISHER
        : POISE_DAMAGE_LIGHT;
    const poiseDamage = lead.poiseDamage !== undefined
      ? Math.round(lead.poiseDamage * (step.finisher ? 1.45 : 1))
      : defaultPoise;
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
      const poiseRes = applyBossPoiseDamage(enemy.bossState, options?.poiseDamage ?? POISE_DAMAGE_LIGHT);
      if (poiseRes.triggeredBreak) {
        staggerActionEnemy(scene, enemy, BOSS_BREAK_DURATION_MS);
        enemy.groggyMs = BOSS_BREAK_DURATION_MS;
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
  };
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

function pulsePlayerSwing(scene: PlaySceneContext, step?: ComboStepSpec, facing?: Dir): void {
  scene.tweens.killTweensOf(scene.player);
  const baseScale = playerCharacterScale(scene);
  const stretch = step?.finisher ? 1.28 : 1.19;
  const squash = step?.finisher ? 0.8 : 0.86;
  scene.player.setScale(baseScale, baseScale);
  const d = facing ? dirDelta(facing) : { x: 0, y: 0 };
  const canLunge = !scene.moving && typeof scene.player?.x === "number" && typeof scene.player?.y === "number";
  const tile = mapTileSize(scene.map);
  const anchorX = characterSpriteX(scene.tileX, tile);
  const anchorY = characterSpriteY(scene.tileY, tile);
  const lungePx = step?.finisher ? 5.8 : 3.8;
  scene.tweens.add({
    targets: scene.player,
    scaleX: baseScale * stretch,
    scaleY: baseScale * squash,
    ...(canLunge ? { x: anchorX + d.x * lungePx, y: anchorY + d.y * lungePx } : {}),
    duration: Math.round(SWING_VFX_MS * 0.28),
    yoyo: true,
    ease: "Quad.easeOut",
    onComplete: () => {
      scene.player.setScale(baseScale, baseScale);
      if (canLunge && !scene.moving) scene.player.setPosition(anchorX, anchorY);
    },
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
  const cdRatio = Math.round(actionSkillCooldownRatio(scene) * 20) / 20;
  const boss = resolveActiveBossHudModel(state);
  const bannerText = (state.arenaBannerMs ?? 0) > 0 ? state.arenaBannerText : undefined;
  const bossSig = boss ? `${boss.name}:${boss.phase}:${boss.hp}:${boss.poise}:${Math.ceil(boss.brokenMs / 100)}` : "";
  const signature = `${weaponId}/${weaponName}|${comboLabel ?? ""}|${counterReady}|${vitals.hp}/${vitals.maxHp}|${vitals.mp}/${vitals.maxMp}|${Math.round(state.stamina)}|${state.config.stamina}|${state.skillSlotIds.join(",")}|${cdRatio}|${state.activeSkillSlot}|${state.guarding}|${bossSig}|${bannerText ?? ""}`;
  if (signature === state.lastHudSignature) return;
  state.lastHudSignature = signature;
  state.hud.update({
    weaponName,
    comboLabel,
    counterReady,
    hp: vitals.hp,
    maxHp: vitals.maxHp,
    mp: vitals.mp,
    maxMp: vitals.maxMp,
    stamina: Math.round(state.stamina),
    staminaMax: ACTION_STAMINA_MAX,
    showStamina: state.config.stamina,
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

  // 플레이어 몸체(녹색)
  g.lineStyle(1, 0x4ade80, 0.95);
  g.fillStyle(0x4ade80, 0.14);
  g.fillRect(pPos.x * tile, pPos.y * tile, tile, tile);
  g.strokeRect(pPos.x * tile, pPos.y * tile, tile, tile);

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
        if (enemy.attackKit.length > 1) {
          const picked = pickEnemyAttack(enemy.attackKit, enemy.lastAttackIndex, {
            distance: cheby,
            aligned: dx === 0 || dy === 0,
            hpPercent: (enemy.hp / Math.max(1, enemy.maxHp)) * 100,
          });
          const chosen = picked >= 0 ? enemy.attackKit[picked] : undefined;
          if (chosen) {
            enemy.lastAttackIndex = picked;
            enemy.actionAttack = chosen;
            startWindup(scene, enemy, chosen, pos.x, pos.y, dx, dy);
          }
          break;
        }
        if (attackIsEligible(attack, { distance: cheby, aligned: dx === 0 || dy === 0, hpPercent: 100 })) {
          startWindup(scene, enemy, attack, pos.x, pos.y, dx, dy);
        }
        break;
      }
      case "windup": {
        enemy.modeTimerMs -= deltaMs;
        if (enemy.modeTimerMs <= 0) executeStrike(scene, state, enemy, attack, pos);
        else if (attack) {
          // 타격 직전 90ms 동안 텔레그래프와 적 스프라이트가 밝게 튀어 패링/회피 타이밍을 알려준다.
          const parryCue = enemy.modeTimerMs <= 90;
          enemy.telegraph?.setAlpha(parryCue ? 0.88 : telegraphAlpha(attack.windupMs - enemy.modeTimerMs, attack.windupMs));
          if (parryCue) scene.eventSprites.get(enemy.eventId)?.setTint?.(0xffdf88);
        }
        break;
      }
      case "dash": {
        stepDash(scene, state, enemy, deltaMs);
        break;
      }
      case "stagger": {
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
        if (enemy.modeTimerMs <= 0) endRecover(scene, enemy, attack);
        break;
      }
    }
  }
}

function startWindup(scene: PlaySceneContext, enemy: ActionEnemyState, attack: EnemyActionAttack, ex: number, ey: number, dx: number, dy: number): void {
  enemy.mode = "windup";
  enemy.modeTimerMs = attack.windupMs;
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
  drawTelegraph(scene, enemy, attack, ex, ey, dir, dx, dy);
}

// windup 예고 시각화: 공격 범위는 캐릭터 발밑 바닥 예고 칸(drawTelegraph)이 명확히 보여주므로,
// 몬스터 고유의 도트 원화 색감(예: 푸른 서리 늑대·보라 마도사)을 왜곡하는 주황 스프라이트 틴트는 입히지 않는다.
function startWindupTelegraph(_scene: PlaySceneContext, _enemy: ActionEnemyState, sprite: Phaser.GameObjects.Sprite | undefined): void {
  if (!sprite) return;
  stopWindupTelegraph(_scene, _enemy);
  sprite.setAlpha?.(1);
}

// windup 종료/취소 시 예고 시각화 원복. tint 가 남으면 적이 계속 빨갛게 보인다.
function stopWindupTelegraph(scene: PlaySceneContext, enemy: ActionEnemyState): void {
  if (enemy.windupTween) {
    enemy.windupTween.stop();
    enemy.windupTween = undefined;
  }
  const sprite = scene.eventSprites.get(enemy.eventId);
  if (!sprite) return;
  sprite.setAlpha(1);
  // 피격 흰색 플래시가 진행 중이면 그 tint 를 지우지 않는다.
  if (enemy.flashMs <= 0) sprite.clearTint();
}

function drawTelegraph(scene: PlaySceneContext, enemy: ActionEnemyState, attack: EnemyActionAttack, ex: number, ey: number, dir: Dir, dx: number, dy: number): void {
  const graphics = scene.add.graphics();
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
    // 스윙 원점은 앵커가 아니라 **몸 사각의 앞면**이다 — 3x3 적이 팔을 뻗으면 사거리가
    // 앵커에서만 자라는 게 아니라 몸통 폭 전체에서 자란다. 1x1 이면 앵커 한 칸이라 항등이다.
    // 대상 선택은 main 의 진영/타깃 모델을 그대로 쓴다(플레이어 전용이 아니다).
    const arc = enemyMeleeCells(attack.shape, dir, pos.x, pos.y, attack.range, enemy.footprint);
    const hit = tiles.find((tile) => cellInArc(arc, tile.x, tile.y));
    if (hit && targetId !== undefined) {
      damageActionTarget(scene, state, enemy, targetId, attack.damage, hit.x, hit.y);
    }
    if (enemy.mode !== "stagger") {
      enterRecover(enemy, attack);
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
    enterRecover(enemy, attack);
    return;
  }
  const delta = dirDelta(dir);
  const nextX = pos.x + delta.x;
  const nextY = pos.y + delta.y;
  enemy.dash = { dirX: delta.x, dirY: delta.y, tilesLeft: attack.range, stepProgressMs: 0, fromX: pos.x, fromY: pos.y, toX: nextX, toY: nextY };
  enemy.mode = "dash";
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
  const playerTiles = [{ x: scene.tileX, y: scene.tileY }];
  if (scene.moving) playerTiles.push({ x: scene.movingTo.x, y: scene.movingTo.y });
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
      // 같은 진영은 대각선 기본값이 동맹(2)이라 자연하게 아군 오사에서 면제된다.
      if (
        p.ownerId !== PLAYER_COMBATANT_ID
        && isHittableByFaction(effectiveFactionStance(state.factions, state.factionStanceOverrides, p.ownerFactionId, PLAYER_FACTION_ID))
        && playerTiles.some((t) => t.x === tx && t.y === ty)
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
