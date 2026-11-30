import { formationDamage } from "@/battle/battleFormation";
import { evaluateDamageFormula, formulaBattlerContext } from "@/battle/damageFormula";
import type { MutableBattler } from "@/battle/battleBattlers";
import { computeGen1BaseDamage as computeExactGen1BaseDamage } from "@/battle/gen1/damage";
import type { Project } from "@/project/types";
import type { Rng } from "@/util/rng";

export {
  accuracyByteFromPercent,
  applyGen1StabAndType,
  computeGen1BaseDamageResult,
  gen1CriticalThreshold,
  isGen1CriticalHit,
  resolveGen1DamagingMove,
  scaleGen1DamageStats,
  scaledGen1Accuracy,
} from "@/battle/gen1/damage";
export { createGen1ByteRng } from "@/battle/gen1/rng";
export type { Gen1MoveInput, Gen1MoveResolution } from "@/battle/gen1/damage";

// magical 속성의 데미지 감소를 mind(마법 방어력) 로 라우팅할지 판정하는 **단일 권위자**.
// runtime 과 predict 가 반드시 같은 판정을 써야 예측/실제 데미지 parity 가 유지된다.
//
// battleModel === "gen1" 에서만 활성화한다. 이유:
//  - `.omo/plans/pokemon-clone-feature.md` task 1 은 "Must NOT change RM2k3 behavior",
//    task 2 는 "defense mis-wire — **fix in gen1 path**" 를 명시한다.
//  - normalizeElementKind 의 폴백이 "magical" 이고 기본 속성 17개 중 13개가 magical 이므로,
//    게이트 없이 적용하면 저장된 모든 RM2k3 프로젝트의 화염·냉기·번개 데미지가 마이그레이션
//    없이 바뀐다. 실제로 그 상태였다.
export function usesMagicalDefense(project: Project, elementId: string | undefined): boolean {
  if (!elementId) return false;
  if (project.system.battleModel !== "gen1") return false;
  return project.database.elements?.find((entry) => entry.id === elementId)?.kind === "magical";
}

// Gen1 코어 데미지 공식을 쓸지 판정하는 **단일 권위자**. runtime(실제) · battlePredict(예측) ·
// 적 AI 유틸리티 · tune_enemy 역산이 모두 이 함수를 통해야 네 경로의 산식이 갈라지지 않는다.
// rm2k3 는 뺄셈식(`power + floor(stat/2) - floor(def/2)`)을 바이트 단위로 유지한다.
export function usesGen1Damage(project: Project): boolean {
  return project.system.battleModel === "gen1";
}

// Gen1 랜덤 계수 범위(217~255)/255. 최대값 대비 최소 85%.
export const GEN1_RANDOM_MIN = 217;
export const GEN1_RANDOM_MAX = 255;
// 예측(기댓값)용 중앙값 — (217+255)/2. battlePredict 가 이 값으로 평균을 낸다.
export const GEN1_RANDOM_MEDIAN = (GEN1_RANDOM_MIN + GEN1_RANDOM_MAX) / 2;

export interface Gen1BaseDamageInput {
  readonly level: number;
  readonly power: number;
  readonly attack: number;
  readonly defense: number;
  // Gen1 크리티컬은 배율이 아니라 **공식 안의 레벨을 2배**로 만든다.
  readonly critical?: boolean;
}

// Gen1 코어: floor(floor(floor((2L/5+2) · Power · A / D) / 50)) + 2.
// 층층이 floor 라 순서를 바꾸면 값이 달라진다 — 원작 순서를 그대로 지킨다.
// 상성·STAB·랜덤 계수는 이 함수 **밖**에서 곱한다(원작 적용 순서: base → 상성 → 랜덤).
export function computeGen1BaseDamage(input: Gen1BaseDamageInput): number {
  return computeExactGen1BaseDamage(input);
}

export const DEFAULT_SKILL_VARIANCE = 10;
/**
 * 기본 크리티컬 확률 4% → 10%.
 *
 * 4% 는 25턴에 1번이라 대부분의 전투에서 한 번도 보이지 않았다. 전용 효과음·플래시·
 * 화면 흔들림을 다 만들어 놓고 발동을 안 하니 투자가 회수되지 않는다. 실측 분포에서
 * 크리 구간(86~107)이 일반(56~70)과 겹치지 않아 "운 좋게 크게 박혔다"가 아니라
 * "다른 등급의 공격"으로 읽히던 문제도 배율을 낮춰 접하게 만들면서 함께 완화한다.
 */
export const DEFAULT_SKILL_CRIT_RATE = 10;
/** 1.5 → 1.35. 확률을 올린 대신 배율을 낮춰 한 방 결정력을 유지하되 편차를 줄인다. */
export const DEFAULT_SKILL_CRIT_MULT = 1.35;
/**
 * 뺄셈식 방어의 **데미지 하한 비율**.
 *
 * `power + floor(stat/2) - floor(def/2)` 는 방어력이 공격력을 넘기면 0 으로 붕괴한다.
 * 실측: 기본 프로젝트의 Lv1 주인공(방어 72) 상대로 초반 적 24종 중 12종이 정확히
 * 0 을 줬다 — 위험이 없으니 긴장도 없고, 0 데미지는 화면 표시조차 없었다.
 * 방어를 뚫지 못한 공격도 방어 적용 전 위력의 이 비율만큼은 반드시 깎는다(최소 1).
 * 값이 0 보다 큰 데미지에는 아무 영향이 없다 — 붕괴 구간만 구제한다.
 */
export const MIN_DAMAGE_RATIO = 0.125;

export interface SkillLikeEffect {
  readonly damageFormula?: string;
  readonly hitMultiplier?: number;
  readonly formulaBase?: number;
  readonly power: number;
  readonly statistic: "attack" | "mind";
  readonly effect: "damage" | "healing" | "support" | "switch";
  // healing/damage 가 적용되는 자원. 기본 hp.
  readonly affects?: "hp" | "mp";
  // 명중률(0~100). 기본 100. 데미지 적용 전에 롤하여 빗나가면 0.
  readonly hitRate?: number;
  // 데미지 분산(0~100). ±variance% 범위 랜덤. 기본 DEFAULT_SKILL_VARIANCE(10).
  readonly variance?: number;
  // 크리티컬 발동 확률(0~100). 기본 DEFAULT_SKILL_CRIT_RATE(4).
  readonly criticalRate?: number;
  // 크리티컬 배율. 기본 DEFAULT_SKILL_CRIT_MULT(1.5).
  readonly criticalMultiplier?: number;
  // 속성 상성 배율. 기본 1.0. 1.5=약점, 0.5=내성 등.
  readonly elementMultiplier?: number;
  // 시전자 능력치 배율(공격 상승 상태 등). 기본 1.0.
  readonly attackerStatMultiplier?: number;
  // 대상 방어력 배율(방어 하락 상태 등). 기본 1.0.
  readonly targetDefenseMultiplier?: number;
  // gen1 모델 + magical 속성인 경우 true — 대상의 mind(마법 방어력) 로 감소시킨다.
  // rm2k3(기본)·physical 속성·무속성이면 defense(물리 방어력) 를 쓴다. usesMagicalDefense() 로 판정.
  readonly useMagicalDefense?: boolean;
  // 감쇠식 방어 사용 여부. true면 defense/(def+80) 감쇠, false면 기존 뺄셈 유지.
  readonly useDiminishingDefense?: boolean;
  // Gen1 코어 공식을 쓸 때의 **시전자 레벨**. 값이 있으면 뺄셈식 대신 Gen1 경로를 탄다
  // (판정은 usesGen1Damage, 레벨은 battler.level). variance/criticalMultiplier 는 이 경로에서
  // 무시된다 — Gen1 은 분산이 217~255/255 이고 크리티컬은 레벨 2배다.
  readonly gen1AttackerLevel?: number;
  readonly rng?: Rng;
  /** Optional plugin damage modifier (`onModifyDamage`, openwiki/plugins.md). */
  readonly modifyDamage?: (amount: number, critical: boolean) => number;
}

export type SkillApplyResult = { hit: boolean; amount: number; critical: boolean };

export function applySkillLike(user: MutableBattler, target: MutableBattler, spec: SkillLikeEffect): SkillApplyResult {
  if (spec.damageFormula) {
    const formula = evaluateDamageFormula(spec.damageFormula, formulaBattlerContext(
      { ...user, attackPower: Math.round(user.attackPower * (spec.attackerStatMultiplier ?? 1)), mind: Math.round(user.mind * (spec.attackerStatMultiplier ?? 1)) },
      { ...target, defense: target.defense * (spec.targetDefenseMultiplier ?? 1), mind: target.mind * (spec.targetDefenseMultiplier ?? 1) }, spec.power));
    if (formula.ok) spec = { ...spec, formulaBase: formula.value };
  }
  const baseStat = spec.statistic === "mind" ? user.mind : user.attackPower;
  const stat = Math.round(baseStat * (spec.attackerStatMultiplier ?? 1));
  if (spec.effect === "healing") {
    const result = computeMagnitude(spec.power, target, "heal", stat, spec);
    if (spec.affects === "mp") {
      target.mp = Math.min(target.maxMp, target.mp + result.amount);
    } else {
      target.hp = Math.min(target.maxHp, target.hp + result.amount);
    }
    return { hit: true, amount: result.amount, critical: false };
  }
  if (spec.effect === "support" || spec.effect === "switch") return { hit: true, amount: 0, critical: false };
  // 명중 판정(데미지 효과만). hitRate 기본 100.
  const hitRate = spec.hitRate ?? 100;
  const rng = spec.rng ?? fallbackRng;
  if (rng() * 100 >= hitRate) {
    return { hit: false, amount: 0, critical: false };
  }
  const magnitude = computeMagnitude(spec.power, target, "damage", stat, spec);
  if (magnitude.amount < 0) {
    if (spec.affects === "mp") target.mp = Math.min(target.maxMp, target.mp + Math.abs(magnitude.amount));
    else target.hp = Math.min(target.maxHp, target.hp + Math.abs(magnitude.amount));
    return { hit: true, amount: magnitude.amount, critical: false };
  }
  let amount = formationDamage(magnitude.amount, user.row, target.row, spec.statistic, spec.effect);
  if (spec.modifyDamage && amount > 0) {
    const modified = spec.modifyDamage(amount, magnitude.critical);
    if (Number.isFinite(modified)) amount = Math.max(0, Math.round(modified));
  }
  const dealt = spec.affects === "mp" ? (target.mp = Math.max(0, target.mp - amount), amount) : applyDamage(target, amount);
  return { hit: true, amount: dealt, critical: magnitude.critical };
}

export function computeDiminishingDefenseReduction(defense: number): number {
  // 감쇠식: defense/(defense+80) 감쇠 — 방어 40→33% 감소, 80→50%, 160→67%. 탱커 체감 확보.
  return defense / (defense + 80);
}

function computeMagnitude(
  power: number,
  target: MutableBattler,
  mode: "damage" | "heal",
  sourceStat: number,
  spec: SkillLikeEffect
): { amount: number; critical: boolean } {
  let magnitude = spec.formulaBase ?? (power + Math.floor(sourceStat / 2));
  if (spec.formulaBase === 0) return { amount: 0, critical: false };
  if (mode === "heal") {
    return { amount: Math.round(applyVariance(magnitude, spec) * (spec.hitMultiplier ?? 1)), critical: false };
  }
  // Gen1 모델: 레벨 기반 코어 공식으로 갈아탄다. 회복은 원작에 대응물이 없어 rm2k3 식을 공유한다.
  if (spec.gen1AttackerLevel !== undefined && spec.formulaBase === undefined) {
    return computeGen1Magnitude(power, target, sourceStat, spec, spec.gen1AttackerLevel);
  }
  // 속성 상성 배율(기본 1.0)
  const elementMultiplier = spec.elementMultiplier ?? 1;
  magnitude = Math.round(magnitude * elementMultiplier);
  if (elementMultiplier === 0) return { amount: 0, critical: false };
  if (elementMultiplier < 0) return { amount: Math.round(magnitude * (spec.hitMultiplier ?? 1)), critical: false };
  // 분산(±variance%)
  magnitude = applyVariance(magnitude, spec);
  // 크리티컬(확률×배율) — 기본 4% / ×1.5. 스킬이 명시하면 그 값 사용.
  const criticalRate = spec.criticalRate ?? DEFAULT_SKILL_CRIT_RATE;
  const critical = criticalRate > 0 && (spec.rng ?? fallbackRng)() * 100 < criticalRate;
  if (critical) {
    magnitude = Math.round(magnitude * (spec.criticalMultiplier ?? DEFAULT_SKILL_CRIT_MULT));
  }
  // 방어 반감 + 대상 방어력(방어 하락 상태 등의 배율 반영)
  // 마법 속성(kind="magical") 은 mind(마법 방어력) 로 감소, 물리는 defense.
  const baseDefense = spec.useMagicalDefense ? target.mind : target.defense;
  const effectiveDefense = baseDefense * (spec.targetDefenseMultiplier ?? 1);
  // A/B 테스트: spec.useDiminishingDefense가 true면 감쇠식, 아니면 기존 뺄셈 유지(호환).
  // gen1 모델 또는 명시 플래그에서 감쇠식을 쓰면 탱커 체감이 회복된다.
  // 방어 적용 전 위력 — 하한(MIN_DAMAGE_RATIO) 계산의 기준이다.
  const preDefense = magnitude;
  if (spec.formulaBase !== undefined) {
    // Authored formula already defines defense.
  } else if ((spec as SkillLikeEffect & { useDiminishingDefense?: boolean }).useDiminishingDefense) {
    const reduction = effectiveDefense / (effectiveDefense + 80);
    magnitude = Math.round(magnitude * (1 - reduction));
  } else {
    magnitude -= Math.floor(effectiveDefense / 2);
  }
  // 뺄셈식이 0 으로 붕괴한 구간만 하한으로 구제한다. 0 보다 큰 결과는 손대지 않는다.
  const floorDamage = preDefense > 0 ? Math.max(1, Math.floor(preDefense * MIN_DAMAGE_RATIO)) : 0;
  if (magnitude < floorDamage) magnitude = floorDamage;
  // 방어 자세는 하한 뒤에 적용한다 — 웅크리면 하한선 아래로도 내려갈 수 있어야
  // "방어했다"가 실제 이득으로 읽힌다.
  if (target.defending) magnitude = Math.floor(magnitude / 2);
  return { amount: Math.round((magnitude <= 0 ? 0 : Math.max(1, magnitude)) * (spec.hitMultiplier ?? 1)), critical };
}

// Gen1 적용 순서: 크리티컬 판정 → 코어 공식(레벨 2배) → 상성/STAB → 랜덤 217~255/255 → 방어 자세.
// rng 호출 순서(크리 → 랜덤)가 계약이다. 테스트가 이 순서로 결정론 rng 를 넣는다.
function computeGen1Magnitude(
  power: number,
  target: MutableBattler,
  sourceStat: number,
  spec: SkillLikeEffect,
  level: number
): { amount: number; critical: boolean } {
  const elementMultiplier = spec.elementMultiplier ?? 1;
  if (elementMultiplier === 0) return { amount: 0, critical: false };
  const rng = spec.rng ?? fallbackRng;
  const criticalRate = spec.criticalRate ?? DEFAULT_SKILL_CRIT_RATE;
  const critical = criticalRate > 0 && rng() * 100 < criticalRate;
  const baseDefense = spec.useMagicalDefense ? target.mind : target.defense;
  const base = computeGen1BaseDamage({
    level,
    power,
    attack: sourceStat,
    defense: baseDefense * (spec.targetDefenseMultiplier ?? 1),
    critical,
  });
  // 흡수(음수 배율)는 rm2k3 와 같은 계약으로 음수 amount 를 돌려준다 — applySkillLike 가 회복시킨다.
  if (elementMultiplier < 0) return { amount: Math.round(base * elementMultiplier * (spec.hitMultiplier ?? 1)), critical: false };
  let magnitude = Math.floor(base * elementMultiplier);
  // 랜덤 계수는 원작대로 데미지가 1 이하일 때 건너뛴다(1 이 0 으로 뭉개지는 것을 막는다).
  if (magnitude > 1) {
    const roll = GEN1_RANDOM_MIN + Math.floor(rng() * (GEN1_RANDOM_MAX - GEN1_RANDOM_MIN + 1));
    magnitude = Math.floor((magnitude * Math.min(GEN1_RANDOM_MAX, roll)) / GEN1_RANDOM_MAX);
  }
  if (target.defending) magnitude = Math.floor(magnitude / 2);
  return { amount: Math.round((magnitude <= 0 ? 0 : Math.max(1, magnitude)) * (spec.hitMultiplier ?? 1)), critical };
}

function applyVariance(magnitude: number, spec: SkillLikeEffect): number {
  // 분산(±variance%). 미지정 시 DEFAULT_SKILL_VARIANCE(10) — 전투 긴장감 확보.
  const variance = spec.variance ?? DEFAULT_SKILL_VARIANCE;
  if (variance <= 0) return magnitude;
  const factor = 1 + ((spec.rng ?? fallbackRng)() * 2 - 1) * (variance / 100);
  return Math.max(1, Math.round(magnitude * factor));
}

/**
 * HP 를 깎고 **실제로 깎인 양**을 돌려준다.
 *
 * HP 는 0 미만으로 내려가지 않지만, 보고값은 **굴린 데미지 원본**이다.
 * 예전에는 "실제로 깎인 양"(잔여 HP 클램프)을 보고했는데, 그러면 잡는 타격마다
 * 표기가 정확히 잔여 HP 와 같아져(92 최대 적: 85 → "7 피해") 롤이 숨겨지고
 * 타격감의 일관성이 사라진다(적대 리뷰 §5). 메시지도 같은 값(lastActionResult.amount)을
 * 쓰므로 팝업/메시지 parity 는 유지된다.
 */
function applyDamage(target: MutableBattler, amount: number): number {
  target.hp = Math.max(0, target.hp - amount);
  return amount;
}

function fallbackRng(): number {
  throw new Error("applySkillLike requires an rng; pass a deterministic rng for replay/safety.");
}
