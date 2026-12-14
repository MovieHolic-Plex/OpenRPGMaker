import {
  applyBossPoiseDamage,
  BOSS_BREAK_DAMAGE_MULTIPLIER,
  BOSS_RIPOSTE_DAMAGE_MULTIPLIER,
  bossTempoScale,
  checkBossPhaseTransition,
  consumeBossRiposte,
  createBossRuntimeState,
  POISE_DAMAGE_LIGHT,
  tickBossRuntimeState,
} from "@/battle/action/bossPhase";
import { computeContactDamage, computeSwingDamage } from "@/battle/action/combatMath";
import {
  armStaminaRegenDelay,
  createEstusFlaskState,
  createSwingCommitmentState,
  interruptCommitmentOnHit,
  interruptEstusDrink,
  resolveWeaponCommitmentFrames,
  SOULSLIKE_STAMINA_REGEN_DELAY_MS,
  startSwingCommitment,
  tickEstusDrink,
  tickStaminaRegen,
  tickSwingCommitment,
  tryStartEstusDrink,
} from "@/battle/action/commitment";
import { resolveDodgeStep, tickDodgeIframes } from "@/battle/action/dodge";
import { pickEnemyAttack } from "@/battle/action/enemyKit";
import {
  DEFAULT_GUARD_STABILITY,
  GUARD_BREAK_DAMAGE_MULTIPLIER,
  guardedDamage,
  resolveGuardImpact,
  resolveGuardStep,
} from "@/battle/action/guard";
import { resolveStaggerOnHit, tickStagger, type ActionModeName } from "@/battle/action/stagger";
import { advanceComboSwing, createComboTracker, tickComboTracker, type ActionWeaponArchetype } from "@/battle/action/weaponArchetypes";
import type { ActionCombatRuleset, EnemyActionAttack } from "@/project/types";

export type ActionSimStrategy = "default" | "mash" | "souls-disciplined";

export interface ActionSimPlayer {
  readonly maxHp: number;
  readonly attack: number;
  readonly swingCooldownMs: number;
  readonly swingDamageBonus?: number;
  readonly defense?: number;
  readonly ruleset?: ActionCombatRuleset;
  readonly archetype?: ActionWeaponArchetype;
  readonly startupMs?: number;
  readonly activeMs?: number;
  readonly recoveryMs?: number;
  readonly swingStaminaCost?: number;
  /** 회피·가드에 쓰는 스태미나. 생략 시 100. */
  readonly stamina?: number;
  readonly staminaRegenPerSec?: number;
  readonly staminaRegenDelayMs?: number;
  /** 회피 1회 비용. 생략 시 25. */
  readonly dodgeCost?: number;
  /** 성공한 회피가 열어주는 무적 창(ms). 생략 시 300. */
  readonly dodgeIframesMs?: number;
  /** 소울라이크 구르기 후딜 취약 창(ms). 생략 시 아케이드 0, 소울라이크 190. */
  readonly dodgeRecoveryMs?: number;
  /** 가드 중 피해 감소율(%). 생략 시 50. */
  readonly guardReductionPercent?: number;
  /** 가드 유지 초당 스태미나 소모. 생략 시 10. */
  readonly guardDrainPerSec?: number;
  /** 방패 안정도(0~85). 소울라이크 가드 피격 시 스태미나 충격 차감에 사용. */
  readonly guardStability?: number;
  readonly estusCharges?: number;
  readonly estusHealPercent?: number;
  readonly estusDrinkMs?: number;
  readonly poiseDamage?: number;
  readonly strategy?: ActionSimStrategy;
}

export interface ActionSimEnemy {
  readonly maxHp: number;
  readonly defense: number;
  readonly contactDamage: number;
  readonly attack?: EnemyActionAttack;
  readonly extraAttacks?: readonly EnemyActionAttack[];
  readonly boss?: boolean;
  readonly maxPoise?: number;
  readonly phaseThresholds?: readonly number[];
}

export interface ActionSimResult {
  readonly winner: "player" | "enemy" | "timeout";
  readonly durationMs: number;
  readonly playerSwings: number;
  readonly enemyStrikes: number;
  readonly playerHpLeft: number;
  readonly enemyHpLeft: number;
  readonly guardBreaks?: number;
  readonly poiseBreaks?: number;
  readonly estusUsed?: number;
  readonly rollCatches?: number;
}

const SIM_MAX_MS = 120_000;
const STEP_MS = 50;
const DEFAULT_STAMINA = 100;
const DEFAULT_DODGE_COST = 25;
const DEFAULT_DODGE_IFRAMES_MS = 300;
const DEFAULT_GUARD_REDUCTION_PERCENT = 50;
const DEFAULT_GUARD_DRAIN_PER_SEC = 10;
const NO_ATTACK_CONTACT_PULSE_MS = 1000;
const NO_ATTACK_FALLBACK_COOLDOWN_MS = 1200;

function lcg(seed: number): () => number {
  let state = seed >>> 0;
  return () => {
    state = (state * 1664525 + 1013904223) >>> 0;
    return state / 0xffffffff;
  };
}

/**
 * 균형 시뮬레이터 — 씬이 쓰는 순수 규칙 모듈을 그대로 소비한다.
 * - 기본(arcade + default strategy): 기존 아케이드 계약 테스트와 100% 동일하게 동작한다.
 * - soulslike / boss / strategy 지정 시: 3단 스윙 커밋먼트, 구르기 롤캐치 후딜, 스태미나 리젠 정지,
 *   방패 안정도 가드 브레이크, 보스 슈퍼아머·6초 체간 자연회복·콤보 트리·에스트 사냥까지 정밀 시뮬레이션한다.
 */
export function simulateActionCombat(player: ActionSimPlayer, enemy: ActionSimEnemy, seed = 1): ActionSimResult {
  const ruleset: ActionCombatRuleset = player.ruleset ?? "arcade";
  const strategy: ActionSimStrategy = player.strategy ?? "default";
  const hasExtendedSim =
    ruleset === "soulslike"
    || strategy !== "default"
    || enemy.boss === true
    || (enemy.maxPoise ?? 0) > 0
    || (enemy.extraAttacks?.length ?? 0) > 0;

  if (!hasExtendedSim) {
    return simulateClassicArcadeCombat(player, enemy, seed);
  }
  return simulateExtendedCombat(player, enemy, ruleset, strategy, seed);
}

function simulateClassicArcadeCombat(player: ActionSimPlayer, enemy: ActionSimEnemy, seed: number): ActionSimResult {
  const rand = lcg(seed);
  let playerHp = player.maxHp;
  let enemyHp = enemy.maxHp;
  let swingTimer = 0;
  let playerSwings = 0;
  let enemyStrikes = 0;

  let stamina = player.stamina ?? DEFAULT_STAMINA;
  const dodgeCost = player.dodgeCost ?? DEFAULT_DODGE_COST;
  const dodgeIframesMs = player.dodgeIframesMs ?? DEFAULT_DODGE_IFRAMES_MS;
  const guardReductionPercent = player.guardReductionPercent ?? DEFAULT_GUARD_REDUCTION_PERCENT;
  const guardDrainPerSec = player.guardDrainPerSec ?? DEFAULT_GUARD_DRAIN_PER_SEC;
  let iframesRemainingMs = 0;
  let guardDamageMultiplier = 1;

  const attack = enemy.attack;
  const fallbackCooldownMs = attack?.cooldownMs ?? NO_ATTACK_FALLBACK_COOLDOWN_MS;
  let enemyMode: ActionModeName = "combat";
  let phaseTimer = attack ? fallbackCooldownMs : NO_ATTACK_CONTACT_PULSE_MS;
  let staggerRemainingMs = 0;
  let armCooldownOnStaggerEnd = 0;

  for (let t = 0; t < SIM_MAX_MS; t += STEP_MS) {
    const dodge = resolveDodgeStep({
      stamina,
      cost: dodgeCost,
      iframesMs: dodgeIframesMs,
      activeIframesMs: iframesRemainingMs,
      deltaMs: STEP_MS,
      requested: enemyMode === "windup",
    });
    stamina = dodge.stamina;
    iframesRemainingMs = dodge.iframesRemainingMs;
    const guard = resolveGuardStep({
      stamina,
      reductionPercent: guardReductionPercent,
      drainPerSec: guardDrainPerSec,
      deltaMs: STEP_MS,
      requested: true,
      dodging: dodge.invulnerable,
    });
    stamina = guard.stamina;
    guardDamageMultiplier = guard.damageMultiplier;

    swingTimer -= STEP_MS;
    if (swingTimer <= 0 && enemyHp > 0) {
      swingTimer = player.swingCooldownMs;
      playerSwings += 1;
      enemyHp -= computeSwingDamage({
        attackerAttack: player.attack,
        defenderDefense: enemy.defense,
        bonus: player.swingDamageBonus ?? 0,
        rand,
      });
      if (enemyHp <= 0) {
        return { winner: "player", durationMs: t, playerSwings, enemyStrikes, playerHpLeft: playerHp, enemyHpLeft: Math.max(0, enemyHp) };
      }
      const stagger = resolveStaggerOnHit({ mode: enemyMode });
      enemyMode = stagger.mode;
      staggerRemainingMs = stagger.modeTimerMs;
      armCooldownOnStaggerEnd = stagger.cancelWindup ? fallbackCooldownMs : 0;
    }

    if (enemyMode === "stagger") {
      phaseTimer = Math.max(0, phaseTimer - STEP_MS);
      const tick = tickStagger({
        modeTimerMs: staggerRemainingMs,
        deltaMs: STEP_MS,
        attackCooldownMs: phaseTimer,
        armCooldownMs: armCooldownOnStaggerEnd,
      });
      staggerRemainingMs = tick.modeTimerMs;
      if (tick.mode === "combat") {
        enemyMode = "combat";
        armCooldownOnStaggerEnd = 0;
      }
      continue;
    }

    phaseTimer -= STEP_MS;
    if (phaseTimer > 0) continue;
    switch (enemyMode) {
      case "combat": {
        if (!attack) {
          playerHp -= incomingDamage(
            computeContactDamage({ contactDamage: enemy.contactDamage, enemyAttack: 0, defenderDefense: 0 })
          );
          enemyStrikes += 1;
          phaseTimer = NO_ATTACK_CONTACT_PULSE_MS;
          break;
        }
        enemyMode = "windup";
        phaseTimer = attack.windupMs;
        break;
      }
      case "windup": {
        const profile = enemy.attack;
        if (!profile) break;
        const raw = computeSwingDamage({ attackerAttack: profile.damage, defenderDefense: 0, bonus: 0, rand });
        playerHp -= incomingDamage(raw);
        enemyStrikes += 1;
        enemyMode = "recover";
        phaseTimer = profile.recoverMs;
        break;
      }
      case "recover": {
        enemyMode = "combat";
        phaseTimer = fallbackCooldownMs;
        break;
      }
    }
    if (playerHp <= 0) {
      return { winner: "enemy", durationMs: t, playerSwings, enemyStrikes, playerHpLeft: Math.max(0, playerHp), enemyHpLeft: enemyHp };
    }
  }
  return { winner: "timeout", durationMs: SIM_MAX_MS, playerSwings, enemyStrikes, playerHpLeft: playerHp, enemyHpLeft: enemyHp };

  function incomingDamage(raw: number): number {
    if (tickDodgeIframes(iframesRemainingMs, 0) > 0) return 0;
    return guardedDamage(raw, guardDamageMultiplier);
  }
}

function simulateExtendedCombat(
  player: ActionSimPlayer,
  enemy: ActionSimEnemy,
  ruleset: ActionCombatRuleset,
  strategy: ActionSimStrategy,
  seed: number,
): ActionSimResult {
  const rand = lcg(seed);
  const isSouls = ruleset === "soulslike";
  let playerHp = player.maxHp;
  let enemyHp = enemy.maxHp;
  let playerSwings = 0;
  let enemyStrikes = 0;
  let guardBreaks = 0;
  let poiseBreaks = 0;
  let estusUsed = 0;
  let rollCatches = 0;

  const staminaMax = player.stamina ?? DEFAULT_STAMINA;
  let stamina = staminaMax;
  let staminaDelayMs = 0;
  const regenPerSec = player.staminaRegenPerSec ?? (isSouls ? 22 : 24);
  const baseRegenDelayMs = player.staminaRegenDelayMs ?? (isSouls ? SOULSLIKE_STAMINA_REGEN_DELAY_MS : 0);
  const swingStaminaCost = player.swingStaminaCost ?? (isSouls ? 16 : 8);

  const dodgeCost = player.dodgeCost ?? (isSouls ? 26 : DEFAULT_DODGE_COST);
  const dodgeIframesMs = player.dodgeIframesMs ?? (isSouls ? 220 : DEFAULT_DODGE_IFRAMES_MS);
  const dodgeRecoveryMs = player.dodgeRecoveryMs ?? (isSouls ? 190 : 0);
  let iframesRemainingMs = 0;
  let dodgeRecoveryRemainingMs = 0;

  const guardReductionPercent = player.guardReductionPercent ?? (isSouls ? 80 : DEFAULT_GUARD_REDUCTION_PERCENT);
  const guardDrainPerSec = player.guardDrainPerSec ?? (isSouls ? 10 : DEFAULT_GUARD_DRAIN_PER_SEC);
  const guardStability = player.guardStability ?? DEFAULT_GUARD_STABILITY;
  let guardBreakMs = 0;

  const archetype: ActionWeaponArchetype = player.archetype ?? "sword";
  const combo = createComboTracker();
  const commitment = createSwingCommitmentState();
  let swingCooldownMs = 0;

  const estus = createEstusFlaskState(player.estusCharges ?? (isSouls ? 4 : 0));
  const estusHealPct = player.estusHealPercent ?? 45;
  const estusDrinkMs = player.estusDrinkMs ?? 780;

  const bossState = createBossRuntimeState(
    enemy.boss || (enemy.maxPoise ?? 0) > 0
      ? { boss: enemy.boss, maxPoise: enemy.maxPoise, phaseThresholds: enemy.phaseThresholds }
      : undefined,
  );
  const attackKit: readonly EnemyActionAttack[] = enemy.attack
    ? [enemy.attack, ...(enemy.extraAttacks ?? [])]
    : [];
  let lastAttackIndex = -1;
  let queuedComboIndex: number | undefined;
  let currentAttack: EnemyActionAttack | undefined = attackKit[0];

  let enemyMode: ActionModeName = "combat";
  let phaseTimer = currentAttack ? Math.min(450, currentAttack.cooldownMs ?? NO_ATTACK_FALLBACK_COOLDOWN_MS) : NO_ATTACK_CONTACT_PULSE_MS;
  let staggerRemainingMs = 0;
  let armCooldownOnStaggerEnd = 0;

  for (let t = 0; t < SIM_MAX_MS; t += STEP_MS) {
    guardBreakMs = Math.max(0, guardBreakMs - STEP_MS);
    swingCooldownMs = Math.max(0, swingCooldownMs - STEP_MS);
    tickComboTracker(combo, STEP_MS);

    if (bossState) {
      tickBossRuntimeState(bossState, STEP_MS, { ruleset });
    }

    const estusTick = tickEstusDrink(estus, STEP_MS, estusHealPct, player.maxHp);
    if (estusTick.completedHealAmount > 0) {
      playerHp = Math.min(player.maxHp, playerHp + estusTick.completedHealAmount);
    }

    const commitTick = tickSwingCommitment(commitment, STEP_MS);
    if (commitTick.triggerStrike && enemyHp > 0) {
      executeSimPlayerStrike();
      if (enemyHp <= 0) {
        return {
          winner: "player",
          durationMs: t,
          playerSwings,
          enemyStrikes,
          playerHpLeft: playerHp,
          enemyHpLeft: 0,
          guardBreaks,
          poiseBreaks,
          estusUsed,
          rollCatches,
        };
      }
    }

    const actionBusy =
      guardBreakMs > 0
      || estus.drinkingRemainingMs > 0
      || (commitTick.movementLocked && !commitTick.canRollCancel);

    // 1. 에스트 음용 의사결정: 숙련 플레이어는 보스 후딜(recover)이나 BREAK 중에만 마신다.
    if (
      !actionBusy
      && strategy !== "mash"
      && estus.charges > 0
      && playerHp <= player.maxHp * 0.48
      && (enemyMode === "recover" || (bossState?.brokenMs ?? 0) > 350)
    ) {
      if (tryStartEstusDrink(estus, estusDrinkMs, playerHp, player.maxHp, false)) {
        estusUsed += 1;
      }
    }

    // 2. 회피 & 패링 & 가드 의사결정
    const parryWindowMs = isSouls ? 130 : 145;
    const wantParry =
      strategy === "souls-disciplined"
      && enemyMode === "windup"
      && currentAttack?.kind !== "projectile"
      && phaseTimer <= STEP_MS
      && stamina >= 15
      && rand() < 0.24;

    const wantDodge =
      strategy === "mash" || wantParry
        ? false
        : strategy === "souls-disciplined"
          // 숙련자는 보스 타격 직전(선딜 잔여 <= dodgeIframesMs * 0.82)에만 침착하게 구른다(16% 확률로 엇박 실수 허용).
          ? enemyMode === "windup" && phaseTimer <= Math.max(100, Math.round(dodgeIframesMs * 0.82)) && rand() > 0.16
          : enemyMode === "windup" && phaseTimer <= Math.max(100, dodgeIframesMs);

    const canDodgeNow =
      guardBreakMs <= 0
      && estus.drinkingRemainingMs <= 0
      && (commitment.phase === "idle" || commitTick.canRollCancel);

    const dodge = resolveDodgeStep({
      stamina,
      cost: dodgeCost,
      iframesMs: dodgeIframesMs,
      activeIframesMs: iframesRemainingMs,
      recoveryMs: dodgeRecoveryMs,
      activeRecoveryMs: dodgeRecoveryRemainingMs,
      deltaMs: STEP_MS,
      requested: canDodgeNow && wantDodge,
    });
    if (dodge.started) {
      commitment.phase = "idle";
      staminaDelayMs = armStaminaRegenDelay(staminaDelayMs, baseRegenDelayMs, dodge.stamina);
    }
    stamina = dodge.stamina;
    iframesRemainingMs = dodge.iframesRemainingMs;
    dodgeRecoveryRemainingMs = dodge.recoveryRemainingMs;

    const wantGuard =
      strategy === "mash"
        ? false
        : wantParry
          ? true
          : strategy === "souls-disciplined"
            ? enemyMode === "windup" && phaseTimer <= STEP_MS * 2 && !dodge.invulnerable && stamina >= 42
            : enemyMode === "windup" && !dodge.invulnerable;

    const guard = resolveGuardStep({
      stamina,
      reductionPercent: guardReductionPercent,
      drainPerSec: guardDrainPerSec,
      deltaMs: STEP_MS,
      requested: wantGuard,
      dodging: dodge.invulnerable || dodge.inRecovery,
      locked: guardBreakMs > 0 || commitTick.movementLocked || estus.drinkingRemainingMs > 0,
    });
    stamina = guard.stamina;

    // 3. 스태미나 회복(리젠 딜레이 적용)
    const regenOut = tickStaminaRegen({
      stamina,
      staminaMax,
      regenPerSec,
      regenDelayMs: staminaDelayMs,
      deltaMs: STEP_MS,
      blocked:
        guard.guarding
        || (isSouls && dodge.invulnerable)
        || commitTick.movementLocked
        || guardBreakMs > 0,
    });
    stamina = regenOut.stamina;
    staminaDelayMs = regenOut.regenDelayMs;

    // 4. 플레이어 공격 시작 의사결정
    const canStartSwing =
      guardBreakMs <= 0
      && estus.drinkingRemainingMs <= 0
      && commitment.phase === "idle"
      && !dodge.invulnerable
      && !dodge.inRecovery
      && swingCooldownMs <= 0
      && stamina >= swingStaminaCost;

    // 숙련 플레이어는 보스의 콤보가 끝난 진짜 후딜(recover && !queuedComboIndex)이나 BREAK 그로기, 혹은 넉넉한 중립 창에서만 1~2타를 넣고 빠진다.
    const shouldSwing =
      strategy === "souls-disciplined"
        ? (bossState?.brokenMs ?? 0) > 0
          || (enemyMode === "recover" && queuedComboIndex === undefined && phaseTimer >= 140 && stamina >= dodgeCost + swingStaminaCost)
          || (enemyMode === "combat" && queuedComboIndex === undefined && phaseTimer >= 360 && stamina >= dodgeCost + swingStaminaCost)
        : true;

    if (canStartSwing && shouldSwing && enemyHp > 0) {
      const step = advanceComboSwing(combo, archetype, player.swingCooldownMs);
      const frames = resolveWeaponCommitmentFrames(
        archetype,
        step,
        { startupMs: player.startupMs, activeMs: player.activeMs, recoveryMs: player.recoveryMs },
        player.swingCooldownMs,
        ruleset,
      );
      stamina = Math.max(0, stamina - swingStaminaCost);
      staminaDelayMs = armStaminaRegenDelay(staminaDelayMs, baseRegenDelayMs, stamina);
      swingCooldownMs = frames.totalMs;
      const started = startSwingCommitment(commitment, archetype, step, frames);
      if (started.strikeImmediately) {
        executeSimPlayerStrike();
        if (enemyHp <= 0) {
          return {
            winner: "player",
            durationMs: t,
            playerSwings,
            enemyStrikes,
            playerHpLeft: playerHp,
            enemyHpLeft: 0,
            guardBreaks,
            poiseBreaks,
            estusUsed,
            rollCatches,
          };
        }
      }
    }

    // 5. 적 상태 머신
    if ((bossState?.roarMs ?? 0) > 0) {
      continue;
    }
    if ((enemyMode as ActionModeName) === "stagger" || (bossState?.brokenMs ?? 0) > 0) {
      phaseTimer = Math.max(0, phaseTimer - STEP_MS);
      const tick = tickStagger({
        modeTimerMs: Math.max(staggerRemainingMs, bossState?.brokenMs ?? 0),
        deltaMs: STEP_MS,
        attackCooldownMs: phaseTimer,
        armCooldownMs: armCooldownOnStaggerEnd,
      });
      staggerRemainingMs = tick.modeTimerMs;
      if (tick.mode === "combat" && (bossState?.brokenMs ?? 0) <= 0) {
        enemyMode = "combat";
        armCooldownOnStaggerEnd = 0;
      }
      continue;
    }

    phaseTimer -= STEP_MS;
    if (phaseTimer > 0) continue;

    switch (enemyMode) {
      case "combat": {
        if (attackKit.length === 0) {
          const cDmg = computeContactDamage({
            contactDamage: enemy.contactDamage,
            enemyAttack: 0,
            defenderDefense: player.defense ?? 0,
          });
          applyIncomingToPlayer(cDmg, dodge.invulnerable, dodge.inRecovery, guard.guarding, guard.damageMultiplier);
          enemyStrikes += 1;
          phaseTimer = NO_ATTACK_CONTACT_PULSE_MS;
          break;
        }
        const hpPercent = (enemyHp / Math.max(1, enemy.maxHp)) * 100;
        const picked = pickEnemyAttack(attackKit, lastAttackIndex, {
          distance: 1,
          aligned: true,
          hpPercent,
          queuedComboIndex,
          targetHealing: estus.drinkingRemainingMs > 0,
        });
        queuedComboIndex = undefined;
        const chosen = picked >= 0 ? attackKit[picked] : attackKit[0];
        if (!chosen) break;
        lastAttackIndex = picked >= 0 ? picked : 0;
        currentAttack = chosen;
        enemyMode = "windup";
        const tempo = bossState ? bossTempoScale(bossState.phase) : 1;
        phaseTimer = Math.max(100, Math.round(chosen.windupMs * tempo));
        break;
      }
      case "windup": {
        if (!currentAttack) break;
        if (wantParry && guard.guarding && parryWindowMs > 0) {
          stamina = Math.min(staminaMax, stamina + 18);
          if (bossState) {
            const pRes = applyBossPoiseDamage(bossState, 46, { ruleset });
            if (pRes.triggeredBreak) {
              poiseBreaks += 1;
              enemyMode = "stagger";
              staggerRemainingMs = pRes.breakDurationMs;
              queuedComboIndex = undefined;
              break;
            }
          }
          queuedComboIndex = undefined;
          enemyMode = "recover";
          phaseTimer = Math.max(480, currentAttack.recoverMs);
          break;
        }
        const raw = computeSwingDamage({
          attackerAttack: currentAttack.damage,
          defenderDefense: player.defense ?? 0,
          bonus: 0,
          rand,
        });
        applyIncomingToPlayer(raw, dodge.invulnerable, dodge.inRecovery, guard.guarding, guard.damageMultiplier);
        enemyStrikes += 1;

        if (
          isSouls
          && currentAttack.comboNextIndex !== undefined
          && currentAttack.comboNextIndex >= 0
          && currentAttack.comboNextIndex < attackKit.length
        ) {
          queuedComboIndex = currentAttack.comboNextIndex;
          enemyMode = "combat";
          phaseTimer = 140;
        } else {
          enemyMode = "recover";
          phaseTimer = currentAttack.recoverMs;
        }
        break;
      }
      case "recover": {
        enemyMode = "combat";
        const tempo = bossState ? bossTempoScale(bossState.phase) : 1;
        const baseCd = currentAttack?.cooldownMs ?? NO_ATTACK_FALLBACK_COOLDOWN_MS;
        phaseTimer = Math.max(120, Math.round(baseCd * tempo));
        break;
      }
    }

    if (playerHp <= 0) {
      return {
        winner: "enemy",
        durationMs: t,
        playerSwings,
        enemyStrikes,
        playerHpLeft: 0,
        enemyHpLeft: enemyHp,
        guardBreaks,
        poiseBreaks,
        estusUsed,
        rollCatches,
      };
    }
  }

  return {
    winner: "timeout",
    durationMs: SIM_MAX_MS,
    playerSwings,
    enemyStrikes,
    playerHpLeft: playerHp,
    enemyHpLeft: enemyHp,
    guardBreaks,
    poiseBreaks,
    estusUsed,
    rollCatches,
  };

  function executeSimPlayerStrike(): void {
    playerSwings += 1;
    const stepMult = commitment.step?.damageMultiplier ?? 1;
    const base = computeSwingDamage({
      attackerAttack: player.attack,
      defenderDefense: enemy.defense,
      bonus: player.swingDamageBonus ?? 0,
      rand,
    });
    const bossBroken = (bossState?.brokenMs ?? 0) > 0;
    let mult = stepMult;
    if (bossBroken && bossState) {
      if (isSouls) {
        consumeBossRiposte(bossState);
        mult *= BOSS_RIPOSTE_DAMAGE_MULTIPLIER;
      } else {
        mult *= BOSS_BREAK_DAMAGE_MULTIPLIER;
      }
    }
    enemyHp = Math.max(0, enemyHp - Math.max(1, Math.round(base * mult)));
    if (enemyHp <= 0) return;

    if (bossState) {
      checkBossPhaseTransition(bossState, enemyHp, enemy.maxHp);
      const pDmg = player.poiseDamage ?? POISE_DAMAGE_LIGHT;
      const poiseRes = applyBossPoiseDamage(bossState, pDmg, { ruleset });
      if (poiseRes.triggeredBreak) {
        poiseBreaks += 1;
        enemyMode = "stagger";
        staggerRemainingMs = poiseRes.breakDurationMs;
        queuedComboIndex = undefined;
      }
      return;
    }

    const stagger = resolveStaggerOnHit({ mode: enemyMode });
    enemyMode = stagger.mode;
    staggerRemainingMs = stagger.modeTimerMs;
    armCooldownOnStaggerEnd = stagger.cancelWindup
      ? (currentAttack?.cooldownMs ?? NO_ATTACK_FALLBACK_COOLDOWN_MS)
      : 0;
  }

  function applyIncomingToPlayer(
    raw: number,
    invulnerable: boolean,
    inRollRecovery: boolean,
    guarding: boolean,
    guardMult: number,
  ): void {
    if (invulnerable) return;
    if (inRollRecovery) rollCatches += 1;

    if (guarding) {
      if (isSouls) {
        const impact = resolveGuardImpact({
          stamina,
          incomingDamage: raw,
          reductionPercent: guardReductionPercent,
          stability: guardStability,
        });
        stamina = impact.nextStamina;
        staminaDelayMs = armStaminaRegenDelay(staminaDelayMs, baseRegenDelayMs, stamina);
        playerHp -= impact.damageDealt;
        if (impact.guardBroken) {
          guardBreaks += 1;
          guardBreakMs = impact.guardBreakMs;
        }
        return;
      }
      playerHp -= guardedDamage(raw, guardMult);
      return;
    }

    const commitInterrupt = interruptCommitmentOnHit(commitment);
    interruptEstusDrink(estus);
    const vulnMult = guardBreakMs > 0 ? GUARD_BREAK_DAMAGE_MULTIPLIER : 1;
    const armorMult = 1 - commitInterrupt.hyperArmorReduction;
    playerHp -= Math.max(1, Math.round(raw * vulnMult * armorMult));
  }
}
