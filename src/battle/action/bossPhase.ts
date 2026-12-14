// 액션 RPG 멀티페이즈 보스 & 강인도(Poise / Break / 자연회복 / 앞잡기 치명일격) 순수 상태 머신.
// Phaser·씬 의존 없음.

import type { ActionCombatRuleset } from "@/project/types";

export const DEFAULT_BOSS_MAX_POISE = 100;
export const BOSS_BREAK_DURATION_MS = 3400;
export const SOULSLIKE_BOSS_BREAK_DURATION_MS = 1650;
export const BOSS_BREAK_DAMAGE_MULTIPLIER = 1.6;
export const BOSS_RIPOSTE_DAMAGE_MULTIPLIER = 2.2;
export const BOSS_PHASE_ROAR_INVULN_MS = 480;

export const SOULSLIKE_POISE_REGEN_DELAY_MS = 6000;
export const SOULSLIKE_POISE_REGEN_RATIO_PER_SEC = 0.24;

export const POISE_DAMAGE_LIGHT = 14;
export const POISE_DAMAGE_FINISHER = 28;
export const POISE_DAMAGE_HEAVY = 32;
export const POISE_DAMAGE_PARRY = 46;
export const POISE_DAMAGE_SKILL = 24;

export interface BossRuntimeState {
  readonly isBoss: boolean;
  readonly title: string | undefined;
  readonly maxPoise: number;
  poise: number;
  /** 마지막으로 체간 피해를 입은 뒤 흐른 시간(ms). 소울라이크 모드에서 6초 경과 시 체간이 자연 회복된다. */
  timeSincePoiseHitMs: number;
  /** BREAK 그로기 남은 시간(ms). 0보다 크면 행동 불능 + 받는 피해 1.6배(또는 정면 치명 일격 허용). */
  brokenMs: number;
  /** 페이즈 전환 포효 남은 시간(ms). */
  roarMs: number;
  phase: number;
  readonly thresholds: readonly number[];
  readonly triggeredThresholds: Set<number>;
}

export interface BossProfileInput {
  readonly boss?: boolean;
  readonly bossTitle?: string;
  readonly maxPoise?: number;
  readonly phaseThresholds?: readonly number[];
}

export function normalizePhaseThresholds(raw: readonly number[] | undefined, isBoss: boolean): number[] {
  if (Array.isArray(raw) && raw.length > 0) {
    const cleaned = [...new Set(
      raw
        .filter((v) => typeof v === "number" && Number.isFinite(v))
        .map((v) => Math.min(95, Math.max(5, Math.round(v)))),
    )].sort((a, b) => b - a);
    if (cleaned.length > 0) return cleaned.slice(0, 4);
  }
  return isBoss ? [60] : [];
}

export function createBossRuntimeState(input: BossProfileInput | undefined, forceBoss = false): BossRuntimeState | undefined {
  const isBoss = forceBoss || input?.boss === true;
  const hasPoise = typeof input?.maxPoise === "number" && input.maxPoise > 0;
  if (!isBoss && !hasPoise) return undefined;
  const maxPoise = Math.min(9999, Math.max(10, Math.round(input?.maxPoise ?? DEFAULT_BOSS_MAX_POISE)));
  const thresholds = normalizePhaseThresholds(input?.phaseThresholds, isBoss);
  return {
    isBoss,
    title: input?.bossTitle?.trim() || undefined,
    maxPoise,
    poise: maxPoise,
    timeSincePoiseHitMs: 0,
    brokenMs: 0,
    roarMs: 0,
    phase: 1,
    thresholds,
    triggeredThresholds: new Set(),
  };
}

export interface PoiseDamageOutcome {
  /** 이번 타격으로 강인도가 0이 되어 새로 BREAK 가 터졌는가. */
  readonly triggeredBreak: boolean;
  /** 보스가 슈퍼아머로 일반 피격 경직을 무시하는가. */
  readonly superArmorHeld: boolean;
  /** 부여된 BREAK 지속 시간(ms). */
  readonly breakDurationMs: number;
}

export function applyBossPoiseDamage(
  state: BossRuntimeState,
  poiseDamage: number,
  options?: { readonly ruleset?: ActionCombatRuleset },
): PoiseDamageOutcome {
  if (state.brokenMs > 0) {
    return { triggeredBreak: false, superArmorHeld: false, breakDurationMs: 0 };
  }
  const dmg = Number.isFinite(poiseDamage) ? Math.max(0, poiseDamage) : 0;
  if (dmg > 0) {
    state.timeSincePoiseHitMs = 0;
  }
  // 소울라이크에서는 도끼 2타(446ms) 만에 3.4초 뇌사에 빠지지 않도록 공격 한 타당 체간 감쇄 상한을 보스 최대 체간의 38%로 제한한다(패링 제외).
  const effectiveDmg =
    options?.ruleset === "soulslike" && dmg < POISE_DAMAGE_PARRY
      ? Math.min(dmg, Math.max(10, Math.round(state.maxPoise * 0.34)))
      : dmg;
  state.poise = Math.max(0, state.poise - effectiveDmg);
  if (state.poise <= 0) {
    const duration = options?.ruleset === "soulslike" ? SOULSLIKE_BOSS_BREAK_DURATION_MS : BOSS_BREAK_DURATION_MS;
    state.brokenMs = duration;
    return { triggeredBreak: true, superArmorHeld: false, breakDurationMs: duration };
  }
  return { triggeredBreak: false, superArmorHeld: true, breakDurationMs: 0 };
}

/** 정면 치명 일격(Riposte / 앞잡기) 발동 시 BREAK 그로기를 즉시 소비하고 강인도를 복구한다. */
export function consumeBossRiposte(state: BossRuntimeState): boolean {
  if (state.brokenMs <= 0) return false;
  state.brokenMs = 0;
  state.poise = state.maxPoise;
  state.timeSincePoiseHitMs = 0;
  return true;
}

/** 프레임 진행: BREAK 나 포효 타이머를 깎고, 소울라이크 모드에서는 6초 미타격 시 체간을 자연 회복한다. */
export function tickBossRuntimeState(
  state: BossRuntimeState,
  deltaMs: number,
  options?: { readonly ruleset?: ActionCombatRuleset; readonly poiseRegenDelayMs?: number },
): { readonly recoveredFromBreak: boolean; readonly poiseRegenerated: boolean } {
  const safeDelta = Number.isFinite(deltaMs) ? Math.max(0, deltaMs) : 0;
  if (state.roarMs > 0) {
    state.roarMs = Math.max(0, state.roarMs - safeDelta);
  }
  if (state.brokenMs > 0) {
    state.brokenMs = Math.max(0, state.brokenMs - safeDelta);
    if (state.brokenMs === 0) {
      state.poise = state.maxPoise;
      state.timeSincePoiseHitMs = 0;
      return { recoveredFromBreak: true, poiseRegenerated: false };
    }
    return { recoveredFromBreak: false, poiseRegenerated: false };
  }

  if (options?.ruleset === "soulslike" && state.poise < state.maxPoise) {
    state.timeSincePoiseHitMs += safeDelta;
    const delay = options.poiseRegenDelayMs ?? SOULSLIKE_POISE_REGEN_DELAY_MS;
    if (state.timeSincePoiseHitMs >= delay) {
      const before = state.poise;
      const regen = state.maxPoise * SOULSLIKE_POISE_REGEN_RATIO_PER_SEC * (safeDelta / 1000);
      state.poise = Math.min(state.maxPoise, state.poise + regen);
      return { recoveredFromBreak: false, poiseRegenerated: state.poise > before };
    }
  }
  return { recoveredFromBreak: false, poiseRegenerated: false };
}

export interface PhaseCheckOutcome {
  readonly transitioned: boolean;
  readonly phase: number;
  /** 페이즈 상승에 따른 공격 쿨다운·선딜 가속 배수(1보다 작을수록 빠름). */
  readonly tempoScale: number;
}

export function checkBossPhaseTransition(state: BossRuntimeState, hp: number, maxHp: number): PhaseCheckOutcome {
  if (hp <= 0 || maxHp <= 0 || state.thresholds.length === 0) {
    return { transitioned: false, phase: state.phase, tempoScale: bossTempoScale(state.phase) };
  }
  const percent = (hp / maxHp) * 100;
  let transitioned = false;
  for (const threshold of state.thresholds) {
    if (percent <= threshold && !state.triggeredThresholds.has(threshold)) {
      state.triggeredThresholds.add(threshold);
      state.phase += 1;
      transitioned = true;
    }
  }
  if (transitioned) {
    state.roarMs = BOSS_PHASE_ROAR_INVULN_MS;
    // 새 페이즈 진입 시 BREAK 가 아니면 강인도를 최소 60% 이상 채워 위압감을 살린다.
    if (state.brokenMs <= 0) {
      state.poise = Math.max(state.poise, Math.round(state.maxPoise * 0.6));
      state.timeSincePoiseHitMs = 0;
    }
  }
  return { transitioned, phase: state.phase, tempoScale: bossTempoScale(state.phase) };
}

export function bossTempoScale(phase: number): number {
  if (phase <= 1) return 1;
  if (phase === 2) return 0.82;
  return 0.7;
}
