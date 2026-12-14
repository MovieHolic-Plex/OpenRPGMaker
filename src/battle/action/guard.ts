// 홀드 가드(방어) 및 소울라이크 방패 안정도(Stability) · 가드 브레이크 순수 규칙.
// 가드 키를 누르고 있는 동안 들어오는 피해가 줄지만, 그 대가로 스태미나가 탄다.
// 소울라이크 모드에서는 타격 순간 충격량만큼 스태미나가 대량 차감되며, 0 도달 시 GUARD BREAK(1.2초 무방비)가 터진다.
// Phaser·씬 접근 없음.

/** 저자가 아무리 크게 적어도 여기까지만 깎는다 — 완전 무적 가드 금지. */
export const GUARD_MAX_DAMAGE_REDUCTION_PERCENT = 90;
export const DEFAULT_GUARD_STABILITY = 55;
export const GUARD_BREAK_DURATION_MS = 1200;
export const GUARD_BREAK_DAMAGE_MULTIPLIER = 1.6;
export const RIPOSTE_DAMAGE_MULTIPLIER = 2.2;

export interface GuardStepInput {
  /** 현재 남은 스태미나. */
  readonly stamina: number;
  /** 가드 중 피해 감소율(%). 0..GUARD_MAX_DAMAGE_REDUCTION_PERCENT 로 클램프. */
  readonly reductionPercent: number;
  /** 가드 유지 초당 스태미나 소모. 음수는 0. */
  readonly drainPerSec: number;
  /** 이번 프레임 경과 시간(ms). */
  readonly deltaMs: number;
  /** 이번 프레임 가드 키가 눌려 있는가. */
  readonly requested: boolean;
  /** 회피 무적 창이 열려 있는가. 열려 있으면 가드는 서지 않는다. */
  readonly dodging: boolean;
  /** 가드 브레이크 무방비 상태이거나 다른 행동 커밋먼트로 가드가 막혔는가. */
  readonly locked?: boolean;
}

export interface GuardStepOutcome {
  /** 이번 프레임 가드가 성립했는가. */
  readonly guarding: boolean;
  /** 드레인을 반영한 남은 스태미나. */
  readonly stamina: number;
  /** 이번 프레임 피해 배수(1 = 감소 없음). */
  readonly damageMultiplier: number;
}

function finite(value: number, fallback = 0): number {
  return Number.isFinite(value) ? value : fallback;
}

export function clampGuardReductionPercent(percent: number): number {
  const value = finite(percent);
  return Math.min(GUARD_MAX_DAMAGE_REDUCTION_PERCENT, Math.max(0, value));
}

export function clampGuardStability(stability: number): number {
  return Math.min(85, Math.max(0, Math.round(finite(stability, DEFAULT_GUARD_STABILITY))));
}

export function resolveGuardStep(input: GuardStepInput): GuardStepOutcome {
  const stamina = Math.max(0, finite(input.stamina));
  // 빈 스태미나·회피 중·가드 붕괴·입력 없음 → 가드 없음. 드레인도 없다.
  if (!input.requested || input.dodging || input.locked || stamina <= 0) {
    return { guarding: false, stamina, damageMultiplier: 1 };
  }
  const drainPerSec = Math.max(0, finite(input.drainPerSec));
  const deltaMs = Math.max(0, finite(input.deltaMs));
  const drained = Math.max(0, stamina - (drainPerSec * deltaMs) / 1000);
  const reduction = clampGuardReductionPercent(input.reductionPercent);
  return { guarding: true, stamina: drained, damageMultiplier: 1 - reduction / 100 };
}

/** 가드 배수를 실제 피해에 적용한다. 0 피해는 그대로, 그 외에는 최소 1 은 들어간다. */
export function guardedDamage(damage: number, multiplier: number): number {
  const incoming = finite(damage);
  if (incoming <= 0) return 0;
  const scale = Math.min(1, Math.max(0, finite(multiplier, 1)));
  return Math.max(1, Math.round(incoming * scale));
}

export interface GuardImpactInput {
  readonly stamina: number;
  readonly incomingDamage: number;
  readonly reductionPercent: number;
  readonly stability: number;
}

export interface GuardImpactOutcome {
  readonly nextStamina: number;
  readonly staminaCost: number;
  readonly damageDealt: number;
  readonly guardBroken: boolean;
  readonly guardBreakMs: number;
}

/**
 * 방패로 적 타격을 막았을 때의 스태미나 충격량 차감 및 가드 브레이크 판정(소울라이크 물리).
 * 스태미나 0.1 로 보스 필살기를 공짜로 막던 익스플로잇을 차단한다.
 */
export function resolveGuardImpact(input: GuardImpactInput): GuardImpactOutcome {
  const stamina = Math.max(0, finite(input.stamina));
  const incoming = Math.max(0, finite(input.incomingDamage));
  if (incoming <= 0) {
    return { nextStamina: stamina, staminaCost: 0, damageDealt: 0, guardBroken: false, guardBreakMs: 0 };
  }
  const stability = clampGuardStability(input.stability);
  const staminaCost = Math.max(6, Math.round(incoming * 1.55 * (1 - stability / 100)));
  const reduction = clampGuardReductionPercent(input.reductionPercent);

  if (stamina > staminaCost) {
    return {
      nextStamina: Math.max(0, stamina - staminaCost),
      staminaCost,
      damageDealt: guardedDamage(incoming, 1 - reduction / 100),
      guardBroken: false,
      guardBreakMs: 0,
    };
  }

  // 스태미나가 충격량을 버티지 못하고 바닥나면 방패가 튕겨 나가며 GUARD BREAK 에 빠진다.
  const bleedDamage = Math.max(2, Math.round(incoming * 0.55));
  return {
    nextStamina: 0,
    staminaCost: stamina,
    damageDealt: bleedDamage,
    guardBroken: true,
    guardBreakMs: GUARD_BREAK_DURATION_MS,
  };
}
