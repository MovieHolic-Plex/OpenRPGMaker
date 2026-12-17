import type { MutableBattler } from "@/battle/battleBattlers";
import { predictSkillDamage, predictSkillDamageFor } from "@/battle/battlePredict";
import { usesGen1Damage } from "@/battle/battleDamage";
import {
  gen1MajorStatusBlockedByType,
  gen1StatusMoveBlockedByTargetType,
  readGen1MajorStatus,
} from "@/battle/gen1/status";
import { statStageOf, type StatStageKey } from "@/battle/statStages";
import { battlerTypes, gen1CanonicalTypeForId, typeChartMultiplierForTypes, type Gen1CanonicalType } from "@/battle/typeChart";
import type { BattleBattlerSnapshot, BattleCaptureResultSnapshot, BattleTimelineEntrySnapshot } from "@/battle/types";
import type { ItemId, Project, SkillId, SkillRecord, SkillWeatherKind, TroopRecord } from "@/project/types";

export type TrainerAiTier = "wild" | "trainer" | "ace" | "boss";

export interface TrainerBagItem {
  readonly itemId?: string;
  count: number;
  readonly label: string;
  readonly healPercent: number;
}

export interface AcePhaseConfig {
  readonly triggerOn?: "entry" | "lowHp" | "either";
  readonly hpPercentThreshold?: number;
  readonly message?: string;
  readonly weather?: SkillWeatherKind | "sunny";
  readonly statBoosts?: Readonly<Partial<Record<StatStageKey, number>>>;
  readonly auraLabel?: string;
}

export interface TroopAiMetadata {
  readonly aiTier?: TrainerAiTier;
  readonly trainerItems?: readonly {
    readonly itemId?: string;
    readonly count?: number;
    readonly label?: string;
    readonly healPercent?: number;
  }[];
  readonly acePhase?: AcePhaseConfig;
  readonly tags?: readonly string[];
  readonly isBoss?: boolean;
  readonly boss?: boolean;
}

export interface HeldItemTriggerMeta {
  readonly itemId: string;
  readonly itemName: string;
  readonly effectKind: "heal" | "cure" | "regen" | "endure";
}

export interface AcePhaseTriggerMeta {
  readonly enemyId: string;
  readonly enemyName: string;
  readonly weather?: SkillWeatherKind;
  readonly statBoosts?: Readonly<Partial<Record<StatStageKey, number>>>;
  readonly auraLabel?: string;
}

export type BattleTimelineEventKind = "acePhaseTrigger" | "heldItemTrigger" | "trainerHeal" | "tacticalSwitch";

export type ExtendedBattleTimelineEntry = BattleTimelineEntrySnapshot & {
  readonly eventKind?: BattleTimelineEventKind;
  readonly acePhaseTrigger?: AcePhaseTriggerMeta;
  readonly heldItemTrigger?: HeldItemTriggerMeta;
  readonly criticalCapture?: boolean;
  readonly captureItemId?: ItemId;
};

export type ExtendedBattleCaptureResult = BattleCaptureResultSnapshot & {
  readonly criticalCapture?: boolean;
};

export type ExtendedBattleBattlerSnapshot = BattleBattlerSnapshot & {
  readonly astralResonance?: boolean;
};

/** Authentic 4-tier capture escape lines keyed by shake count (0..3). */
export const CAPTURE_ESCAPE_LINES_4TIER: readonly [string, string, string, string] = [
  "아앗! 몬스터가 볼에서 튀어나왔다!",
  "아깝다! 잡힌 줄 알았는데!",
  "조금만 더 있었으면!",
  "으악! 눈앞에서 놓쳤다!",
];

export const MAX_TACTICAL_SWITCHES_PER_BATTLE = 2;

export function normalizeAceWeather(weather: SkillWeatherKind | "sunny" | undefined): SkillWeatherKind | undefined {
  if (!weather) return undefined;
  if (weather === "sunny") return "sun";
  if (weather === "sun" || weather === "rain" || weather === "sandstorm" || weather === "hail") return weather;
  return undefined;
}

/** Infer tactical AI tier cleanly from optional troop metadata, tags, or boss/trainer flags. */
export function resolveTroopAiTier(troop: TroopRecord, enemies: readonly MutableBattler[]): TrainerAiTier {
  const meta = troop as TroopRecord & TroopAiMetadata;
  if (meta.aiTier === "wild" || meta.aiTier === "trainer" || meta.aiTier === "ace" || meta.aiTier === "boss") {
    return meta.aiTier;
  }
  const tags = (meta.tags ?? []).map((t) => String(t).toLowerCase());
  const name = troop.name ?? "";
  if (
    meta.acePhase
    || meta.isBoss === true
    || meta.boss === true
    || tags.some((t) => t === "boss" || t === "gym" || t === "champion" || t === "elite")
    || /관장|챔피언|사천왕|보스|리더|마스터/u.test(name)
  ) {
    return "boss";
  }
  if (
    troop.trainerBattle === true
    && (
      tags.some((t) => t === "ace" || t === "rival" || t === "veteran")
      || /에이스|라이벌|수석|간부|엘리트/u.test(name)
      || enemies.filter((e) => !e.hidden).length >= 3
    )
  ) {
    return "ace";
  }
  if (troop.trainerBattle === true) return "trainer";
  return "wild";
}

/** Resolve mutable per-battle trainer bag items from optional troop metadata. */
export function resolveTrainerItems(troop: TroopRecord, _tier: TrainerAiTier): TrainerBagItem[] {
  const meta = troop as TroopRecord & TroopAiMetadata;
  if (!Array.isArray(meta.trainerItems) || meta.trainerItems.length === 0) return [];
  const items: TrainerBagItem[] = [];
  for (const raw of meta.trainerItems) {
    if (!raw || typeof raw !== "object") continue;
    const count = Math.max(0, Math.trunc(raw.count ?? 1));
    if (count <= 0) continue;
    const healPercent = Math.max(10, Math.min(100, Number.isFinite(raw.healPercent) ? Number(raw.healPercent) : 50));
    const label = (raw.label ?? "").trim() || (healPercent >= 90 ? "풀회복약" : healPercent >= 50 ? "좋은상처약" : "상처약");
    items.push({
      ...(raw.itemId ? { itemId: raw.itemId } : {}),
      count,
      label,
      healPercent,
    });
  }
  return items;
}

/** Resolve optional boss ace phase config from troop metadata. */
export function resolveAcePhaseConfig(troop: TroopRecord): AcePhaseConfig | undefined {
  const meta = troop as TroopRecord & TroopAiMetadata;
  if (!meta.acePhase || typeof meta.acePhase !== "object") return undefined;
  return meta.acePhase;
}

/** Pure type-effectiveness multiplier (without STAB) for an attack element against a defender. */
export function pureTypeEffectiveness(
  project: Project,
  elementId: string | undefined,
  defenderTypes: readonly string[],
): number {
  if (!elementId) return 1;
  return typeChartMultiplierForTypes(project, elementId, [], defenderTypes);
}

/** Rough single-hit damage estimate used by AI scoring & threat checks. */
function estimateMoveDamage(
  project: Project,
  user: MutableBattler,
  target: MutableBattler,
  skill: SkillRecord,
  userSnapshot: BattleBattlerSnapshot,
  targetSnapshot: BattleBattlerSnapshot,
): number {
  if (skill.effect.kind !== "damage") return 0;
  if (!skill.damageFormula && !skill.hitSequence && skill.criticalRate === undefined && skill.criticalMultiplier === undefined && !skill.cooldownTurns) {
    const stat = skill.effect.statistic === "mind" ? "mind" : "attack";
    if (usesGen1Damage(project)) {
      return predictSkillDamage(project, userSnapshot, {
        power: skill.power,
        statistic: stat,
        effect: "damage",
        elementId: skill.elementId,
      }, targetSnapshot).amount;
    }
    const source = stat === "mind" ? user.mind : user.attackPower;
    return Math.max(0, skill.power + Math.floor(source / 2) - Math.floor(target.defense / 2));
  }
  return predictSkillDamageFor(project, userSnapshot, skill, targetSnapshot).amount;
}

export interface TrainerMoveScoreInput {
  readonly project: Project;
  readonly tier: TrainerAiTier;
  readonly user: MutableBattler;
  readonly target: MutableBattler;
  readonly skill: SkillRecord;
  readonly userSnapshot: BattleBattlerSnapshot;
  readonly targetSnapshot: BattleBattlerSnapshot;
  readonly gen1: boolean;
}

/**
 * Tactical move scorer for trainer / ace / boss AI tiers.
 * Rewards kill confirmation, type-effectiveness, STAB, and avoids redundant status ailments.
 */
export function scoreMoveForTrainerAi(input: TrainerMoveScoreInput): number {
  const { project, tier, user, target, skill, userSnapshot, targetSnapshot, gen1 } = input;
  const userTypes = battlerTypes(project, user);
  const targetTypes = battlerTypes(project, target);
  const hpRatio = user.hp / Math.max(1, user.maxHp);
  const targetHpRatio = target.hp / Math.max(1, target.maxHp);

  if (skill.effect.kind === "damage") {
    const eff = pureTypeEffectiveness(project, skill.elementId, targetTypes);
    if (eff <= 0) return -9999;

    const stab = Boolean(skill.elementId && userTypes.includes(skill.elementId));
    const expected = estimateMoveDamage(project, user, target, skill, userSnapshot, targetSnapshot);
    const kills = expected >= target.hp && target.hp > 0;
    const accuracyScale = Math.max(0.45, Math.min(1, (skill.hitRate ?? 100) / 100));

    let score = expected * accuracyScale;
    // Type effectiveness & STAB awareness
    if (eff >= 4) score += 220;
    else if (eff >= 2) score += 120;
    else if (eff < 1) score *= 0.65;

    if (stab) score += Math.max(18, expected * 0.25);

    // Kill confirmation strongly preferred; priority moves get an extra clinch bonus
    if (kills) {
      const priority = skill.movePriority ?? 0;
      score += 1400 + priority * 80 + accuracyScale * 120;
    } else if (tier === "ace" || tier === "boss") {
      // Favor finishing weakened opponents cleanly
      score += (1 - targetHpRatio) * 35;
    }

    // Secondary status bonus if target doesn't already have it
    if (skill.stateEffects?.length) {
      const existingMajor = readGen1MajorStatus(target.stateIds, target.stateTurns, project.database.states);
      for (const effState of skill.stateEffects) {
        if (effState.operation !== "add") continue;
        if (target.stateIds.includes(effState.stateId)) continue;
        const rec = project.database.states.find((s) => s.id === effState.stateId);
        if (gen1 && rec?.gen1MajorStatus && existingMajor) continue;
        score += Math.min(30, effState.chance * 0.35);
      }
    }

    return score;
  }

  if (skill.effect.kind === "healing") {
    if (target.hp <= 0) return 0;
    const targetMissing = target.maxHp - target.hp;
    if (targetMissing <= 0 || targetHpRatio >= 0.85) return -600;
    if (targetHpRatio <= 0.4) return 420 + targetMissing * 1.5;
    if (targetHpRatio <= 0.6) return 140 + targetMissing * 0.7;
    return -150;
  }

  // Support / status / stat-stage skills
  let score = 0;
  let hasActionableEffect = false;

  // Stat-stage effects
  const stageEffects = skill.statStageEffects ?? [];
  if (stageEffects.length > 0) {
    for (const se of stageEffects) {
      const subject = se.target === "self" ? user : target;
      const cur = statStageOf(subject.statStages, se.stat);
      const isBuff = se.target === "self" ? se.stages > 0 : se.stages < 0;
      if (se.stages > 0 && cur >= 6) continue;
      if (se.stages < 0 && cur <= -6) continue;
      hasActionableEffect = true;
      if (isBuff) {
        if (se.target === "self") {
          // Setup when healthy; avoid setting up at critical HP
          if (hpRatio > 0.5 && cur < 2) {
            score += (tier === "boss" ? 115 : tier === "ace" ? 95 : 55) * Math.abs(se.stages);
          } else if (hpRatio <= 0.3) {
            score -= 120;
          } else {
            score += 20;
          }
        } else {
          // Debuffing opponent
          score += targetHpRatio > 0.45 ? 55 * Math.abs(se.stages) : 15;
        }
      }
    }
  }

  // Status ailment effects — strictly avoid redundant ailments!
  const stateEffects = skill.stateEffects ?? [];
  if (stateEffects.length > 0) {
    const existingMajor = readGen1MajorStatus(target.stateIds, target.stateTurns, project.database.states);
    const canonicalMoveType = gen1CanonicalTypeForId(project, skill.elementId);
    const canonicalTargetTypes = targetTypes
      .map((typeId) => gen1CanonicalTypeForId(project, typeId))
      .filter((t): t is Gen1CanonicalType => t !== undefined);
    let anyUsefulStatus = false;
    for (const se of stateEffects) {
      if (se.operation === "remove") {
        if (target.stateIds.includes(se.stateId)) {
          anyUsefulStatus = true;
          hasActionableEffect = true;
          score += 220;
        }
        continue;
      }
      // operation === "add"
      if (target.stateIds.includes(se.stateId)) continue;
      const stateRec = project.database.states.find((s) => s.id === se.stateId);
      if (gen1 && stateRec?.gen1MajorStatus) {
        if (existingMajor) continue;
        if (gen1MajorStatusBlockedByType(stateRec.gen1MajorStatus, canonicalMoveType, canonicalTargetTypes, "status")) continue;
        if (gen1StatusMoveBlockedByTargetType(stateRec.gen1MajorStatus, canonicalMoveType, canonicalTargetTypes)) continue;
      }
      anyUsefulStatus = true;
      hasActionableEffect = true;
      const majorWeight = stateRec?.gen1MajorStatus === "sleep"
        ? 145
        : stateRec?.gen1MajorStatus === "paralysis" || stateRec?.gen1MajorStatus === "burn"
          ? 125
          : stateRec?.gen1MajorStatus === "toxic" || stateRec?.gen1MajorStatus === "poison"
            ? 110
            : 85;
      score += targetHpRatio > 0.3 ? majorWeight * Math.max(0.5, se.chance / 100) : 25;
    }
    if (!anyUsefulStatus && stageEffects.length === 0) {
      return -800;
    }
  }

  // Weather skills
  if (skill.weather) {
    hasActionableEffect = true;
    score += hpRatio > 0.45 ? 95 : 20;
  }

  if (!hasActionableEffect) return -700;
  return score;
}

/** Worst incoming type multiplier from opponent's types against a defender. */
export function worstIncomingTypeMultiplier(
  project: Project,
  attacker: { readonly speciesId?: string; readonly recordId: string; readonly skillIds?: readonly SkillId[] },
  defender: { readonly speciesId?: string; readonly recordId: string },
): number {
  const defTypes = battlerTypes(project, defender);
  if (defTypes.length === 0) return 1;
  const attackElements = new Set<string>(battlerTypes(project, attacker));
  for (const skillId of attacker.skillIds ?? []) {
    const skill = project.database.skills.find((s) => s.id === skillId);
    if (skill?.effect.kind === "damage" && skill.elementId) {
      attackElements.add(skill.elementId);
    }
  }
  let worst = 1;
  for (const elem of attackElements) {
    const mult = pureTypeEffectiveness(project, elem, defTypes);
    if (mult > worst) worst = mult;
  }
  return worst;
}

/** Best offensive type multiplier (with STAB bonus weighted) a candidate can hit an opponent with. */
export function bestOffensiveTypeMultiplier(
  project: Project,
  attacker: { readonly speciesId?: string; readonly recordId: string; readonly skillIds?: readonly SkillId[] },
  defender: { readonly speciesId?: string; readonly recordId: string },
): { readonly pureEff: number; readonly effectiveScore: number } {
  const atkTypes = battlerTypes(project, attacker);
  const defTypes = battlerTypes(project, defender);
  let bestPure = 1;
  let bestWeighted = 1;
  const elements = new Set<string>();
  for (const skillId of attacker.skillIds ?? []) {
    const skill = project.database.skills.find((s) => s.id === skillId);
    if (skill?.effect.kind === "damage" && skill.elementId) elements.add(skill.elementId);
  }
  if (elements.size === 0) {
    for (const t of atkTypes) elements.add(t);
  }
  if (elements.size === 0) return { pureEff: 1, effectiveScore: 1 };
  bestPure = 0;
  bestWeighted = 0;
  for (const elem of elements) {
    const eff = pureTypeEffectiveness(project, elem, defTypes);
    const stab = atkTypes.includes(elem) ? 1.5 : 1;
    if (eff > bestPure) bestPure = eff;
    if (eff * stab > bestWeighted) bestWeighted = eff * stab;
  }
  return { pureEff: bestPure, effectiveScore: bestWeighted };
}

/** Score a candidate battler's overall matchup against an active opponent (higher = better). */
export function matchupScoreAgainst(
  project: Project,
  candidate: { readonly speciesId?: string; readonly recordId: string; readonly skillIds?: readonly SkillId[]; readonly hp: number; readonly maxHp: number },
  opponent: { readonly speciesId?: string; readonly recordId: string; readonly skillIds?: readonly SkillId[] },
): number {
  const offense = bestOffensiveTypeMultiplier(project, candidate, opponent);
  const incoming = worstIncomingTypeMultiplier(project, opponent, candidate);
  const hpRatio = candidate.hp / Math.max(1, candidate.maxHp);

  let defBonus = 0;
  if (incoming === 0) defBonus = 130;
  else if (incoming <= 0.25) defBonus = 95;
  else if (incoming <= 0.5) defBonus = 60;
  else if (incoming >= 4) defBonus = -140;
  else if (incoming >= 2) defBonus = -85;

  const offBonus = offense.effectiveScore * 55;
  const healthBonus = hpRatio * 45;
  return offBonus + defBonus + healthBonus;
}

/**
 * Smart Switch-In for ace/boss trainers: pick the healthiest remaining bench monster
 * with the best offensive & defensive matchup against the player's active monster.
 */
export function pickBestSwitchInEnemy(
  project: Project,
  bench: readonly MutableBattler[],
  activePlayers: readonly MutableBattler[],
): MutableBattler | undefined {
  const livingBench = bench.filter((e) => e.hp > 0 && !e.hidden);
  if (livingBench.length === 0) return undefined;
  const foe = activePlayers.find((a) => a.hp > 0);
  if (!foe) return livingBench[0];

  let best = livingBench[0]!;
  let bestScore = -Infinity;
  for (const candidate of livingBench) {
    const score = matchupScoreAgainst(project, candidate, foe);
    if (score > bestScore) {
      bestScore = score;
      best = candidate;
    }
  }
  return best;
}

/**
 * Active Defensive Switch-Out for ace/boss trainers:
 * Switch out when active monster takes ≥2× weakness, lacks super-effective coverage,
 * and a healthy bench ally resists the opponent (capped by maxSwitches per battle).
 */
export function shouldTacticalSwitchOut(
  project: Project,
  activeEnemy: MutableBattler,
  bench: readonly MutableBattler[],
  activePlayer: MutableBattler | undefined,
  switchesUsed: number,
  maxSwitches: number = MAX_TACTICAL_SWITCHES_PER_BATTLE,
): MutableBattler | undefined {
  if (!activePlayer || activePlayer.hp <= 0 || activeEnemy.hp <= 0) return undefined;
  if (switchesUsed >= maxSwitches) return undefined;
  const livingBench = bench.filter((e) => e.id !== activeEnemy.id && e.hp > 0 && !e.hidden);
  if (livingBench.length === 0) return undefined;

  // Do not switch out if already nearly fainted (waste of switch tempo)
  if (activeEnemy.hp / Math.max(1, activeEnemy.maxHp) < 0.2) return undefined;

  const incoming = worstIncomingTypeMultiplier(project, activePlayer, activeEnemy);
  if (incoming < 2) return undefined;

  const ownOffense = bestOffensiveTypeMultiplier(project, activeEnemy, activePlayer);
  if (ownOffense.pureEff >= 2) return undefined;

  const currentScore = matchupScoreAgainst(project, activeEnemy, activePlayer);
  let bestAlly: MutableBattler | undefined;
  let bestScore = currentScore + 55;
  for (const ally of livingBench) {
    if (ally.hp / Math.max(1, ally.maxHp) < 0.45) continue;
    const allyIncoming = worstIncomingTypeMultiplier(project, activePlayer, ally);
    if (allyIncoming > 0.5) continue;
    const allyScore = matchupScoreAgainst(project, ally, activePlayer);
    if (allyScore > bestScore) {
      bestScore = allyScore;
      bestAlly = ally;
    }
  }
  return bestAlly;
}

/**
 * Trainer Bag Healing decision:
 * Trigger when active enemy HP ≤ 32% and healing won't immediately be wasted by an outspeed OHKO.
 */
export function shouldUseTrainerItem(
  project: Project,
  activeEnemy: MutableBattler,
  activePlayer: MutableBattler | undefined,
  items: readonly TrainerBagItem[],
): TrainerBagItem | undefined {
  if (activeEnemy.hp <= 0) return undefined;
  const hpRatio = activeEnemy.hp / Math.max(1, activeEnemy.maxHp);
  if (hpRatio > 0.32) return undefined;

  const usable = items.filter((item) => item.count > 0);
  if (usable.length === 0) return undefined;

  // Pick the potion that best restores the missing HP without overkill, or largest if critical
  const missingPct = (1 - hpRatio) * 100;
  const chosen = [...usable].sort((a, b) => Math.abs(a.healPercent - missingPct) - Math.abs(b.healPercent - missingPct))[0];
  if (!chosen) return undefined;

  // Avoid futile healing if opponent is faster and hits super-effectively for more than post-heal HP
  if (activePlayer && activePlayer.hp > 0) {
    const incomingMult = worstIncomingTypeMultiplier(project, activePlayer, activeEnemy);
    const healAmount = Math.max(1, Math.round((activeEnemy.maxHp * chosen.healPercent) / 100));
    const postHealHp = Math.min(activeEnemy.maxHp, activeEnemy.hp + healAmount);
    const playerFaster = activePlayer.agility > activeEnemy.agility;
    if (playerFaster && incomingMult >= 2) {
      const roughThreat = Math.max(activePlayer.attackPower, activePlayer.mind) * incomingMult * 0.9;
      if (roughThreat >= postHealHp * 1.15) return undefined;
    }
  }

  return chosen;
}

/**
 * Dex-scaled Critical Capture chance (0..0.45).
 * Returns 0 when caughtSpeciesCount === 0 so fresh-save deterministic tests are unaffected.
 */
export function computeCriticalCaptureChance(caughtSpeciesCount: number, baseRate: number): number {
  if (caughtSpeciesCount <= 0 || baseRate <= 0) return 0;
  const dexMult = caughtSpeciesCount < 5
    ? 0.35
    : caughtSpeciesCount < 15
      ? 0.7
      : caughtSpeciesCount < 30
        ? 1.15
        : caughtSpeciesCount < 60
          ? 1.65
          : 2.2;
  return Math.max(0, Math.min(0.45, (Math.min(1, baseRate) * dexMult) / 4.5));
}

export type SwitchMatchupBadge = "advantage" | "disadvantage" | "neutral";

/** 1-line matchup evaluation for the party switch menu (`유리 ▲` / `불리 ▼`). */
export function evaluateMatchupBadge(
  project: Project,
  candidate: BattleBattlerSnapshot,
  opponent: BattleBattlerSnapshot | undefined,
): SwitchMatchupBadge {
  if (!opponent || !project.system.typeChart) return "neutral";
  const candTypes = battlerTypes(project, candidate);
  const foeTypes = battlerTypes(project, opponent);
  if (candTypes.length === 0 || foeTypes.length === 0) return "neutral";

  const offense = bestOffensiveTypeMultiplier(project, candidate, opponent);
  const incoming = worstIncomingTypeMultiplier(project, opponent, candidate);

  const offGood = offense.pureEff >= 2;
  const defGood = incoming <= 0.5;
  const defBad = incoming >= 2;
  const offBad = offense.pureEff <= 0.5;

  if ((offGood && !defBad) || (defGood && !offBad && offense.pureEff >= 1)) return "advantage";
  if ((defBad && !offGood) || (offBad && incoming >= 1)) return "disadvantage";
  return "neutral";
}
