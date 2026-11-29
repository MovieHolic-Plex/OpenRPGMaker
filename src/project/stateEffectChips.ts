// 자료집 「상태」 카드가 보여주는 짧은 효과 칩. 전투가 읽는 stateBehavior 와 같은 값이다.
import { stateBehavior } from "@/battle/battleStates";
import type { StateRecord } from "@/project/types";

export type StateEffectChipTone = "harm" | "buff" | "time" | "neutral";

export type StateEffectChip = {
  readonly label: string;
  readonly tone: StateEffectChipTone;
};

function formatNumber(value: number): string {
  return String(Math.round(value * 100) / 100);
}

function pushChip(bucket: StateEffectChip[], label: string, tone: StateEffectChipTone): void {
  if (!bucket.some((chip) => chip.label === label)) bucket.push({ label, tone });
}

/** 전투불능은 HP 0 과 짝인 엔진 상태라 자료집 레코드가 없다. 목록 맨 위 카드가 이 칩을 쓴다. */
export function knockoutStateChips(): readonly StateEffectChip[] {
  return [
    { label: "HP 0", tone: "harm" },
    { label: "행동 불가", tone: "harm" },
    { label: "부활로 풀림", tone: "time" },
  ];
}

/** 한 상태가 전투에서 하는 일을 짧은 칩으로. limit 는 목록(3)과 편집(6)이 나눈다. */
export function stateEffectChips(record: StateRecord, limit = 3): StateEffectChip[] {
  const behavior = stateBehavior(record);
  const effects: StateEffectChip[] = [];
  const times: StateEffectChip[] = [];

  if (record.runtimeEffects?.incapacitates) pushChip(effects, "전투 불능", "harm");
  if (behavior.restrictsAction || behavior.freezesGauge) pushChip(effects, "행동 불가", "harm");
  if (behavior.blocksSkillUse) pushChip(effects, "스킬 불가", "harm");
  if (behavior.forcedAction === "attackRandom") pushChip(effects, "무작위 공격", "harm");
  if (behavior.forcedAction === "rage") pushChip(effects, "자동 행동", "harm");
  if (behavior.hpDamagePercentPerTurn > 0) pushChip(effects, `턴마다 HP -${formatNumber(behavior.hpDamagePercentPerTurn)}%`, "harm");
  if (behavior.hpHealPercentPerTurn > 0) pushChip(effects, `턴마다 HP +${formatNumber(behavior.hpHealPercentPerTurn)}%`, "buff");
  if (behavior.attackMultiplier !== 1) pushChip(effects, `공격 ×${formatNumber(behavior.attackMultiplier)}`, behavior.attackMultiplier > 1 ? "buff" : "harm");
  if (behavior.defenseMultiplier !== 1) pushChip(effects, `방어 ×${formatNumber(behavior.defenseMultiplier)}`, behavior.defenseMultiplier > 1 ? "buff" : "harm");
  if (behavior.agilityMultiplier !== 1) pushChip(effects, `민첩 ×${formatNumber(behavior.agilityMultiplier)}`, behavior.agilityMultiplier > 1 ? "buff" : "harm");
  if (typeof record.accuracyModifier === "number" && record.accuracyModifier !== 100) {
    pushChip(effects, `명중 ${formatNumber(record.accuracyModifier)}%`, record.accuracyModifier < 100 ? "harm" : "buff");
  }
  if (behavior.evasionChance > 0) pushChip(effects, `회피 ${formatNumber(behavior.evasionChance)}%`, "buff");
  if (behavior.counterChance > 0) pushChip(effects, `반격 ${formatNumber(behavior.counterChance)}%`, "buff");
  if (behavior.cover) pushChip(effects, "대신 맞음", "buff");
  if (behavior.reraisePercent > 0) pushChip(effects, `쓰러지면 HP ${formatNumber(behavior.reraisePercent)}%`, "buff");
  if (behavior.reflect) pushChip(effects, "마법 반사", "buff");
  if (behavior.taunt) pushChip(effects, "도발", "neutral");
  if (behavior.doomTurns > 0) pushChip(effects, `${behavior.doomTurns}턴 뒤 전투불능`, "harm");
  if (behavior.invertHealing) pushChip(effects, "회복이 피해", "harm");
  if (behavior.physicalDefenseMultiplier !== 1) pushChip(effects, `물리 방어 ×${formatNumber(behavior.physicalDefenseMultiplier)}`, "buff");
  if (behavior.magicDefenseMultiplier !== 1) pushChip(effects, `마법 방어 ×${formatNumber(behavior.magicDefenseMultiplier)}`, "buff");

  if (behavior.maxTurns > 0) pushChip(times, `${behavior.maxTurns}턴`, "time");
  else if (behavior.recoverNaturallyFromTurn === 2 && behavior.recoverNaturallyChance >= 100 && behavior.restrictsAction) {
    // 2턴째 업킵에서 반드시 풀린다. 게이지 전투에서는 그 전에 행동을 한 번 막는다.
    pushChip(times, "1회", "time");
  } else if (behavior.recoverNaturallyFromTurn > 0 && behavior.recoverNaturallyChance >= 100 && behavior.restrictsAction) {
    pushChip(times, `${behavior.recoverNaturallyFromTurn}턴째 풀림`, "time");
  } else if (behavior.recoverNaturallyFromTurn > 0 && behavior.recoverNaturallyChance > 0) {
    pushChip(times, `${behavior.recoverNaturallyFromTurn}턴~`, "time");
  }
  if (behavior.recoverWhenHitChance > 0) pushChip(times, "피격 시 풀림", "time");
  if (!behavior.removeOnBattleEnd) pushChip(times, "전투 후 유지", "neutral");

  const reserve = times.length > 0 ? 1 : 0;
  const shown = effects.slice(0, Math.max(1, limit - reserve));
  for (const chip of times) {
    if (shown.length >= limit) break;
    shown.push(chip);
  }
  return shown.slice(0, limit);
}
