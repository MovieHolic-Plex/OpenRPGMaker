// 저스트 가드(패링) 및 극한 회피(퍼펙트 닷지) 순수 판정 모듈.
// Phaser·씬 의존 없음.

/** 가드를 누른 직후 패링으로 인정되는 입력 창(ms). */
export const PARRY_WINDOW_MS = 145;
/** 패링 성공 시 즉시 회복되는 스태미나. */
export const PARRY_STAMINA_REFUND = 18;
/** 패링당한 근접/돌진 적에게 부여되는 그로기 경직 시간(ms). */
export const PARRY_GROGGY_MS = 1150;
/** 구르기 시작 직후 극한 회피로 인정되는 입력 창(ms). */
export const PERFECT_DODGE_WINDOW_MS = 125;
/** 극한 회피 성공 시 환급되는 스태미나. */
export const PERFECT_DODGE_STAMINA_REFUND = 15;
/** 패링·극한 회피 직후 다음 평타에 실리는 카운터 강화 유지 시간(ms). */
export const COUNTER_EMPOWER_MS = 2200;
export const COUNTER_DAMAGE_MULTIPLIER = 1.35;
export const WALL_SLAM_BONUS_MULTIPLIER = 0.35;
export const BACKSTAB_DAMAGE_MULTIPLIER = 1.4;
export const SPEAR_TIP_DAMAGE_MULTIPLIER = 1.25;

/**
 * 가드 버튼을 새로 누른 순간 0ms 에서 시작해 누르고 있는 동안 누적한다.
 * 버튼을 떼면 -1 로 초기화한다(누르고만 있어도 패링이 반복 발동되는 꼼수 차단).
 */
export function advanceGuardHoldWindow(
  prevHeldMs: number,
  guardRequested: boolean,
  deltaMs: number,
): number {
  if (!guardRequested) return -1;
  const safeDelta = Number.isFinite(deltaMs) ? Math.max(0, deltaMs) : 0;
  if (prevHeldMs < 0) return 0;
  return prevHeldMs + safeDelta;
}

export interface DefenseEvalInput {
  readonly incomingDamage: number;
  readonly guarding: boolean;
  readonly guardHeldMs: number;
  readonly guardDamageFn: (damage: number) => number;
  readonly dodgeIframesMs: number;
  readonly dodgeTotalMs: number;
  readonly stamina: number;
  readonly staminaMax: number;
  readonly parryWindowMs?: number;
  readonly perfectDodgeWindowMs?: number;
}

export interface DefenseEvalOutcome {
  readonly kind: "parry" | "perfect-dodge" | "dodge" | "guard" | "hit";
  readonly damageDealt: number;
  readonly stamina: number;
  readonly empowerCounterMs: number;
}

export function evaluateActionDefense(input: DefenseEvalInput): DefenseEvalOutcome {
  const stamina = Math.max(0, input.stamina);
  const cap = Math.max(stamina, input.staminaMax);
  const parryWindow = input.parryWindowMs ?? PARRY_WINDOW_MS;
  const perfectDodgeWindow = input.perfectDodgeWindowMs ?? PERFECT_DODGE_WINDOW_MS;

  if (input.dodgeIframesMs > 0) {
    const elapsed = Math.max(0, input.dodgeTotalMs - input.dodgeIframesMs);
    if (elapsed <= perfectDodgeWindow) {
      return {
        kind: "perfect-dodge",
        damageDealt: 0,
        stamina: Math.min(cap, stamina + PERFECT_DODGE_STAMINA_REFUND),
        empowerCounterMs: COUNTER_EMPOWER_MS,
      };
    }
    return {
      kind: "dodge",
      damageDealt: 0,
      stamina,
      empowerCounterMs: 0,
    };
  }

  if (input.guarding && input.guardHeldMs >= 0 && input.guardHeldMs <= parryWindow) {
    return {
      kind: "parry",
      damageDealt: 0,
      stamina: Math.min(cap, stamina + PARRY_STAMINA_REFUND),
      empowerCounterMs: COUNTER_EMPOWER_MS,
    };
  }

  if (input.guarding) {
    return {
      kind: "guard",
      damageDealt: input.guardDamageFn(input.incomingDamage),
      stamina,
      empowerCounterMs: 0,
    };
  }

  return {
    kind: "hit",
    damageDealt: input.incomingDamage,
    stamina,
    empowerCounterMs: 0,
  };
}
