// 적 한 마리가 가진 공격 묶음에서 다음 공격(분기형 콤보 체인 · 에스트 사냥 추격기 · 기본 순환)을 고른다.
//
// 아이디어 출처: OpenWorld(MIT, Copyright (c) 2026 The OpenWorld authors)의 packages/modules/src/kits/kit.ts —
// 몬스터의 스킬 묶음과 스킬마다 거는 발동 조건(거리 띠·정렬·체력 비율). 코드는 가져오지 않았고,
// 이 저장소의 공격 시작 문(playSceneActionCombat 의 combat 모드)과 같은 규칙을 순수 함수로 옮겨 새로 썼다.
// 난수를 쓰지 않아 같은 상황이면 항상 같은 공격이 나온다.
import type { EnemyActionAttack } from "@/project/types";

export const MAX_ENEMY_KIT_EXTRA_ATTACKS = 3;

export interface EnemyAttackContext {
  /** 대상까지 체비쇼프 거리(칸). */
  readonly distance: number;
  /** 대상이 같은 행이나 같은 열에 있는가(돌진 조건). */
  readonly aligned: boolean;
  /** 남은 체력 비율 0..100. */
  readonly hpPercent: number;
  /** 직전 타격의 comboNextIndex 로 예약된 후속 연계 패턴 번호. 유효 사거리 안이면 최우선 발화한다. */
  readonly queuedComboIndex?: number;
  /** 대상(플레이어)이 현재 에스트 플라스크 음용 중인가. true 면 healPunish 추격기를 최우선 발화한다. */
  readonly targetHealing?: boolean;
}

/** 이 공격을 지금 시작할 수 있는가. 근접 공격에 lungeTiles 도약이 있으면 도약 사거리까지 포함한다. */
export function attackIsEligible(attack: EnemyActionAttack, ctx: EnemyAttackContext): boolean {
  if (attack.hpBelowPercent !== undefined && ctx.hpPercent > attack.hpBelowPercent) return false;
  if (attack.kind === "melee") {
    const lungeBonus = Math.max(0, attack.lungeTiles ?? 0);
    return ctx.distance <= attack.range + lungeBonus;
  }
  if (attack.kind === "projectile") return ctx.distance <= attack.range && ctx.distance >= 2;
  return ctx.distance <= attack.range && ctx.distance >= 2 && ctx.aligned;
}

/**
 * 1) 예약된 콤보 후속타(queuedComboIndex)가 유효 거리 안에 있으면 즉시 연계한다.
 * 2) 플레이어가 에스트를 마시는 중(targetHealing)이면 healPunish 추격기를 최우선 발동한다.
 * 3) 그 외에는 직전에 쓴 공격 다음 칸부터 한 바퀴 돌며 처음으로 쓸 수 있는 공격 번호를 돌려준다.
 */
export function pickEnemyAttack(attacks: readonly EnemyActionAttack[], lastIndex: number, ctx: EnemyAttackContext): number {
  const count = attacks.length;
  if (count === 0) return -1;

  if (ctx.queuedComboIndex !== undefined && ctx.queuedComboIndex >= 0 && ctx.queuedComboIndex < count) {
    const comboTarget = attacks[ctx.queuedComboIndex];
    if (comboTarget && attackIsEligible(comboTarget, ctx)) {
      return ctx.queuedComboIndex;
    }
  }

  if (ctx.targetHealing) {
    for (let idx = 0; idx < count; idx += 1) {
      const candidate = attacks[idx];
      if (candidate?.healPunish && attackIsEligible(candidate, ctx)) {
        return idx;
      }
    }
  }

  for (let step = 1; step <= count; step += 1) {
    const index = (((lastIndex + step) % count) + count) % count;
    const attack = attacks[index];
    if (attack && attackIsEligible(attack, ctx)) return index;
  }
  return -1;
}
