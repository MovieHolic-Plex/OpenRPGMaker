// 액션 RPG 멀티페이즈 보스 & 강인도(Poise / Break) 순수 상태 머신.
// Phaser·씬 의존 없음.

export const DEFAULT_BOSS_MAX_POISE = 100;
export const BOSS_BREAK_DURATION_MS = 3400;
export const BOSS_BREAK_DAMAGE_MULTIPLIER = 1.6;
export const BOSS_PHASE_ROAR_INVULN_MS = 480;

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
  /** BREAK 그로기 남은 시간(ms). 0보다 크면 행동 불능 + 받는 피해 1.6배. */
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
}

export function applyBossPoiseDamage(state: BossRuntimeState, poiseDamage: number): PoiseDamageOutcome {
  if (state.brokenMs > 0) {
    return { triggeredBreak: false, superArmorHeld: false };
  }
  const dmg = Number.isFinite(poiseDamage) ? Math.max(0, poiseDamage) : 0;
  state.poise = Math.max(0, state.poise - dmg);
  if (state.poise <= 0) {
    state.brokenMs = BOSS_BREAK_DURATION_MS;
    return { triggeredBreak: true, superArmorHeld: false };
  }
  return { triggeredBreak: false, superArmorHeld: true };
}

/** 프레임 진행: BREAK 나 포효 타이머를 깎고, BREAK 가 끝나면 강인도를 최대치로 복구한다. */
export function tickBossRuntimeState(state: BossRuntimeState, deltaMs: number): { readonly recoveredFromBreak: boolean } {
  const safeDelta = Number.isFinite(deltaMs) ? Math.max(0, deltaMs) : 0;
  if (state.roarMs > 0) {
    state.roarMs = Math.max(0, state.roarMs - safeDelta);
  }
  if (state.brokenMs > 0) {
    state.brokenMs = Math.max(0, state.brokenMs - safeDelta);
    if (state.brokenMs === 0) {
      state.poise = state.maxPoise;
      return { recoveredFromBreak: true };
    }
  }
  return { recoveredFromBreak: false };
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
    // 새 페이즈 진입 시 BREAK 가 아니면 강인도를 최소 50% 이상 채워 위압감을 살린다.
    if (state.brokenMs <= 0) {
      state.poise = Math.max(state.poise, Math.round(state.maxPoise * 0.6));
    }
  }
  return { transitioned, phase: state.phase, tempoScale: bossTempoScale(state.phase) };
}

export function bossTempoScale(phase: number): number {
  if (phase <= 1) return 1;
  if (phase === 2) return 0.82;
  return 0.7;
}
