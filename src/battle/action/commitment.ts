// 소울라이크(Soulslike) 3단 공격 커밋먼트 · 스태미나 리젠 지연 · 실시간 에스트 음용 순수 상태 머신.
// Phaser·DOM·씬 의존 없음.

import type { ActionWeaponArchetype, ComboStepSpec } from "@/battle/action/weaponArchetypes";
import type { ActionCombatRuleset } from "@/project/types";

export const SOULSLIKE_STAMINA_REGEN_DELAY_MS = 850;
export const SOULSLIKE_EXHAUSTED_REGEN_DELAY_MS = 1400;
export const DEFAULT_ESTUS_MAX_CHARGES = 4;
export const DEFAULT_ESTUS_HEAL_PERCENT = 45;
export const DEFAULT_ESTUS_DRINK_MS = 780;

export interface WeaponCommitmentFrameSpec {
  readonly startupMs: number;
  readonly activeMs: number;
  readonly recoveryMs: number;
  /** 후딜 진입 후 몇 ms 부터 구르기 캔슬이 허용되는가(후딜 전체 중 후반 창만 열림). */
  readonly rollCancelAfterRecoveryMs: number;
  readonly totalMs: number;
  /** 타격 판정 순간 전방 마이크로 루트모션 전진 거리(타일). */
  readonly forwardStepTiles: number;
  /** 대형무기 막타 등 늦은 선딜~판정 구간의 하이퍼아머 피해 경감(0이면 없음). */
  readonly hyperArmorReduction: number;
}

const ARCHETYPE_SOULSLIKE_FRAMES: Readonly<
  Record<ActionWeaponArchetype, { readonly startupMs: number; readonly activeMs: number; readonly recoveryMs: number }>
> = {
  dagger: { startupMs: 95, activeMs: 70, recoveryMs: 150 },
  sword: { startupMs: 165, activeMs: 85, recoveryMs: 230 },
  spear: { startupMs: 190, activeMs: 85, recoveryMs: 255 },
  heavy: { startupMs: 275, activeMs: 105, recoveryMs: 350 },
  ranged: { startupMs: 200, activeMs: 60, recoveryMs: 220 },
};

export interface AuthoredWeaponCommitmentInput {
  readonly startupMs?: number;
  readonly activeMs?: number;
  readonly recoveryMs?: number;
}

export function resolveWeaponCommitmentFrames(
  archetype: ActionWeaponArchetype,
  step: Pick<ComboStepSpec, "cooldownMultiplier" | "finisher" | "lungeTiles">,
  authored: AuthoredWeaponCommitmentInput | undefined,
  baseCooldownMs: number,
  ruleset: ActionCombatRuleset,
): WeaponCommitmentFrameSpec {
  const hasAuthoredFrames =
    (authored?.startupMs ?? 0) > 0 || (authored?.activeMs ?? 0) > 0 || (authored?.recoveryMs ?? 0) > 0;
  if (ruleset !== "soulslike" && !hasAuthoredFrames) {
    const total = Math.max(50, Math.round(baseCooldownMs * step.cooldownMultiplier));
    return {
      startupMs: 0,
      activeMs: Math.min(90, Math.round(total * 0.35)),
      recoveryMs: Math.max(0, total - Math.min(90, Math.round(total * 0.35))),
      rollCancelAfterRecoveryMs: 0,
      totalMs: total,
      forwardStepTiles: 0,
      hyperArmorReduction: 0,
    };
  }

  const preset = ARCHETYPE_SOULSLIKE_FRAMES[archetype];
  const tempoScale = Math.max(0.65, Math.min(1.65, step.cooldownMultiplier * (step.finisher ? 1.12 : 1)));
  const startupMs = Math.max(
    40,
    Math.round((authored?.startupMs ?? preset.startupMs) * (authored?.startupMs !== undefined ? 1 : tempoScale)),
  );
  const activeMs = Math.max(
    40,
    Math.round((authored?.activeMs ?? preset.activeMs) * (authored?.activeMs !== undefined ? 1 : 1)),
  );
  const recoveryMs = Math.max(
    60,
    Math.round((authored?.recoveryMs ?? preset.recoveryMs) * (authored?.recoveryMs !== undefined ? 1 : tempoScale)),
  );
  // 후딜의 앞 60%는 발이 완전히 묶이고, 뒤 40% 구간에서만 구르기(롤캔슬)로 빠져나올 수 있다.
  const rollCancelAfterRecoveryMs = Math.round(recoveryMs * 0.58);
  const forwardStepTiles = archetype === "ranged" ? 0 : Math.min(0.55, Math.max(0.18, step.lungeTiles * 1.45));
  const hyperArmorReduction = archetype === "heavy" && step.finisher ? 0.45 : 0;

  return {
    startupMs,
    activeMs,
    recoveryMs,
    rollCancelAfterRecoveryMs,
    totalMs: startupMs + activeMs + recoveryMs,
    forwardStepTiles,
    hyperArmorReduction,
  };
}

export type SwingCommitmentPhase = "idle" | "startup" | "active" | "recovery";

export interface SwingCommitmentState {
  phase: SwingCommitmentPhase;
  phaseRemainingMs: number;
  phaseElapsedMs: number;
  frames: WeaponCommitmentFrameSpec | null;
  step: ComboStepSpec | null;
  archetype: ActionWeaponArchetype;
  hasStruck: boolean;
}

export function createSwingCommitmentState(): SwingCommitmentState {
  return {
    phase: "idle",
    phaseRemainingMs: 0,
    phaseElapsedMs: 0,
    frames: null,
    step: null,
    archetype: "sword",
    hasStruck: false,
  };
}

export function startSwingCommitment(
  state: SwingCommitmentState,
  archetype: ActionWeaponArchetype,
  step: ComboStepSpec,
  frames: WeaponCommitmentFrameSpec,
): { readonly strikeImmediately: boolean } {
  state.archetype = archetype;
  state.step = step;
  state.frames = frames;
  state.phaseElapsedMs = 0;

  if (frames.startupMs <= 0) {
    state.phase = "active";
    state.phaseRemainingMs = frames.activeMs;
    state.hasStruck = true;
    return { strikeImmediately: true };
  }

  state.phase = "startup";
  state.phaseRemainingMs = frames.startupMs;
  state.hasStruck = false;
  return { strikeImmediately: false };
}

export interface SwingCommitmentTickOutcome {
  /** 이번 틱에 선딜이 끝나 실제 타격 판정(히트박스·투사체)을 발사해야 하는가. */
  readonly triggerStrike: boolean;
  /** 플레이어 이동이 발묶임 상태인가. */
  readonly movementLocked: boolean;
  /** 구르기 캔슬이 가능한 구간에 도달했는가. */
  readonly canRollCancel: boolean;
  readonly phase: SwingCommitmentPhase;
}

export function tickSwingCommitment(state: SwingCommitmentState, deltaMs: number): SwingCommitmentTickOutcome {
  if (state.phase === "idle" || !state.frames) {
    return { triggerStrike: false, movementLocked: false, canRollCancel: true, phase: "idle" };
  }
  let remainingDelta = Number.isFinite(deltaMs) ? Math.max(0, deltaMs) : 0;
  let triggerStrike = false;

  while (remainingDelta > 0 && (state.phase as SwingCommitmentPhase) !== "idle") {
    const consume = Math.min(remainingDelta, state.phaseRemainingMs);
    state.phaseRemainingMs -= consume;
    state.phaseElapsedMs += consume;
    remainingDelta -= consume;

    if (state.phaseRemainingMs <= 0) {
      if (state.phase === "startup") {
        state.phase = "active";
        state.phaseRemainingMs = state.frames.activeMs;
        state.phaseElapsedMs = 0;
        if (!state.hasStruck) {
          state.hasStruck = true;
          triggerStrike = true;
        }
      } else if (state.phase === "active") {
        state.phase = "recovery";
        state.phaseRemainingMs = state.frames.recoveryMs;
        state.phaseElapsedMs = 0;
      } else {
        resetSwingCommitment(state);
        break;
      }
    }
  }

  return currentCommitmentStatus(state, triggerStrike);
}

export function currentCommitmentStatus(
  state: SwingCommitmentState,
  triggerStrike = false,
): SwingCommitmentTickOutcome {
  if (state.phase === "idle" || !state.frames) {
    return { triggerStrike, movementLocked: false, canRollCancel: true, phase: "idle" };
  }
  const isCommittedRuleset = state.frames.startupMs > 0;
  if (!isCommittedRuleset) {
    return { triggerStrike, movementLocked: false, canRollCancel: true, phase: state.phase };
  }
  const canRollCancel =
    state.phase === "recovery" && state.phaseElapsedMs >= state.frames.rollCancelAfterRecoveryMs;
  return {
    triggerStrike,
    movementLocked: true,
    canRollCancel,
    phase: state.phase,
  };
}

export function tryRollCancelCommitment(state: SwingCommitmentState): boolean {
  const status = currentCommitmentStatus(state);
  if (state.phase === "idle") return true;
  if (!status.canRollCancel) return false;
  resetSwingCommitment(state);
  return true;
}

export function resetSwingCommitment(state: SwingCommitmentState): void {
  state.phase = "idle";
  state.phaseRemainingMs = 0;
  state.phaseElapsedMs = 0;
  state.frames = null;
  state.step = null;
  state.hasStruck = false;
}

/** 선딜 중 피격 시 하이퍼아머가 없으면 공격 모션이 끊긴다. */
export function interruptCommitmentOnHit(state: SwingCommitmentState): {
  readonly interrupted: boolean;
  readonly hyperArmorReduction: number;
} {
  if (state.phase === "idle" || !state.frames || state.frames.startupMs <= 0) {
    return { interrupted: false, hyperArmorReduction: 0 };
  }
  const hyper = state.frames.hyperArmorReduction;
  if (hyper > 0 && (state.phase === "active" || state.phaseElapsedMs >= state.frames.startupMs * 0.45)) {
    return { interrupted: false, hyperArmorReduction: hyper };
  }
  if (state.phase === "startup") {
    resetSwingCommitment(state);
    return { interrupted: true, hyperArmorReduction: 0 };
  }
  return { interrupted: false, hyperArmorReduction: 0 };
}

/** 스태미나 소비 직후 리젠 정지 타이머를 건다(바닥까지 고갈되면 더 긴 페널티 부여). */
export function armStaminaRegenDelay(prevDelayMs: number, baseDelayMs: number, remainingStamina: number): number {
  const safeBase = Number.isFinite(baseDelayMs) ? Math.max(0, baseDelayMs) : 0;
  if (safeBase <= 0) return Math.max(0, prevDelayMs);
  const applied = remainingStamina <= 0.01
    ? Math.max(safeBase, Math.round(safeBase * (SOULSLIKE_EXHAUSTED_REGEN_DELAY_MS / SOULSLIKE_STAMINA_REGEN_DELAY_MS)))
    : safeBase;
  return Math.max(prevDelayMs, applied);
}

export interface StaminaRegenTickInput {
  readonly stamina: number;
  readonly staminaMax: number;
  readonly regenPerSec: number;
  readonly regenDelayMs: number;
  readonly deltaMs: number;
  /** 가드 유지·스윙 커밋먼트·구르기 진행·가드 브레이크 중에는 리젠이 멈춘다. */
  readonly blocked: boolean;
}

export interface StaminaRegenTickOutcome {
  readonly stamina: number;
  readonly regenDelayMs: number;
}

export function tickStaminaRegen(input: StaminaRegenTickInput): StaminaRegenTickOutcome {
  const delta = Number.isFinite(input.deltaMs) ? Math.max(0, input.deltaMs) : 0;
  const stamina = Math.max(0, input.stamina);
  if (input.blocked) {
    return { stamina, regenDelayMs: Math.max(0, input.regenDelayMs) };
  }
  if (input.regenDelayMs > 0) {
    const nextDelay = Math.max(0, input.regenDelayMs - delta);
    const leftover = Math.max(0, delta - input.regenDelayMs);
    if (leftover <= 0) {
      return { stamina, regenDelayMs: nextDelay };
    }
    const gained = (Math.max(0, input.regenPerSec) * leftover) / 1000;
    return {
      stamina: Math.min(input.staminaMax, stamina + gained),
      regenDelayMs: 0,
    };
  }
  const gained = (Math.max(0, input.regenPerSec) * delta) / 1000;
  return {
    stamina: Math.min(input.staminaMax, stamina + gained),
    regenDelayMs: 0,
  };
}

export interface EstusFlaskState {
  charges: number;
  maxCharges: number;
  drinkingRemainingMs: number;
  drinkTotalMs: number;
}

export function createEstusFlaskState(maxCharges: number): EstusFlaskState {
  const clamped = Math.max(0, Math.round(maxCharges));
  return {
    charges: clamped,
    maxCharges: clamped,
    drinkingRemainingMs: 0,
    drinkTotalMs: 0,
  };
}

export function tryStartEstusDrink(
  flask: EstusFlaskState,
  drinkMs: number,
  currentHp: number,
  maxHp: number,
  busy: boolean,
): boolean {
  if (busy || flask.maxCharges <= 0 || flask.charges <= 0 || flask.drinkingRemainingMs > 0) return false;
  if (currentHp <= 0 || currentHp >= maxHp) return false;
  flask.charges -= 1;
  const duration = Math.max(150, Math.round(drinkMs));
  flask.drinkingRemainingMs = duration;
  flask.drinkTotalMs = duration;
  return true;
}

export function tickEstusDrink(
  flask: EstusFlaskState,
  deltaMs: number,
  healPercent: number,
  maxHp: number,
): { readonly completedHealAmount: number; readonly drinking: boolean } {
  if (flask.drinkingRemainingMs <= 0) {
    return { completedHealAmount: 0, drinking: false };
  }
  const delta = Number.isFinite(deltaMs) ? Math.max(0, deltaMs) : 0;
  flask.drinkingRemainingMs = Math.max(0, flask.drinkingRemainingMs - delta);
  if (flask.drinkingRemainingMs === 0) {
    flask.drinkTotalMs = 0;
    const heal = Math.max(1, Math.round((Math.max(1, maxHp) * Math.max(5, Math.min(100, healPercent))) / 100));
    return { completedHealAmount: heal, drinking: false };
  }
  return { completedHealAmount: 0, drinking: true };
}

export function interruptEstusDrink(flask: EstusFlaskState): boolean {
  if (flask.drinkingRemainingMs <= 0) return false;
  flask.drinkingRemainingMs = 0;
  flask.drinkTotalMs = 0;
  return true;
}
