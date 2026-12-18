/**
 * Romance Sim Balance & Reachability Auditor (`auditRomanceBalance`).
 *
 * 프로젝트의 모든 맵 이벤트·공용 이벤트·엔딩 조건·소셜 루프 예산을 정적 스캔하여:
 *  - 각 히로인(NPC)의 호감도(엔진 friendship + 호감 변수) 최대 획득 가능치
 *  - 일수 × 하루 슬롯 예산 및 하루 호감 상한(dailyFriendshipCap) 적용 후 도달 가능치
 *  - 엔딩 조건(switch · variable · friendshipAtLeast)의 수학적 도달 가능성
 * 을 결정적으로 검증한다.
 */
import { affectionVariableOwners } from "@/project/affectionVariables";
import { resolveSocialKey } from "@/project/socialKey";
import {
  DEFAULT_SOCIAL_DAILY_FRIENDSHIP_CAP,
  DEFAULT_SOCIAL_SLOTS_PER_DAY,
  SOCIAL_FRIENDSHIP_MAX,
  resolveSocialLoop,
} from "@/project/socialLoop";
import type { Command, EndingCondition, GameEvent, Project } from "@/project/types";

export interface RomanceBalanceAuditOptions {
  /** Total campaign days available before endings trigger. Defaults to project timeSystem / 7. */
  readonly totalDays?: number;
  /** Daily action slot budget. Defaults to `project.system.socialLoop?.slotsPerDay ?? 3`. */
  readonly slotsPerDay?: number;
  /** Daily per-NPC friendship cap. Defaults to `project.system.socialLoop?.dailyFriendshipCap ?? 20`. */
  readonly dailyFriendshipCap?: number;
  /** Maximum friendship scale. Defaults to `SOCIAL_FRIENDSHIP_MAX` (100). */
  readonly maxFriendship?: number;
  /**
   * Optional per-ending required slot cost override when endings depend on specific dates/events.
   */
  readonly minimumMarginWarning?: number;
}

export interface VariableGainBounds {
  readonly variableId: string;
  readonly name: string;
  readonly minPossible: number;
  readonly maxPossible: number;
  readonly positiveSources: number;
  readonly negativeSources: number;
  readonly setValues: readonly number[];
}

export interface NpcAffectionBudget {
  readonly npcKey: string;
  readonly linkedVariableIds: readonly string[];
  readonly scriptedFriendshipMax: number;
  readonly talkFriendshipPerDay: number;
  readonly giftFriendshipPotential: number;
  readonly variableAffectionMax: number;
  readonly rawAvailableMax: number;
  readonly budgetCappedMax: number;
  readonly eventSourceCount: number;
}

export interface EndingConditionAudit {
  readonly condition: EndingCondition;
  readonly description: string;
  readonly reachable: boolean;
  readonly required?: number;
  readonly maxReachable?: number;
  readonly margin?: number;
  readonly reason?: string;
}

export interface EndingReachabilityResult {
  readonly endingId: string;
  readonly name: string;
  readonly reachable: boolean;
  readonly conditions: readonly EndingConditionAudit[];
  readonly estimatedSlotsNeeded: number;
  readonly blockers: readonly string[];
}

export interface RomanceBalanceAuditReport {
  readonly ok: boolean;
  readonly totalDays: number;
  readonly slotsPerDay: number;
  readonly totalSlotBudget: number;
  readonly dailyFriendshipCap: number;
  readonly switchesSetTrue: readonly string[];
  readonly switchesSetFalse: readonly string[];
  readonly variableBounds: Readonly<Record<string, VariableGainBounds>>;
  readonly npcAffectionBudgets: readonly NpcAffectionBudget[];
  readonly endings: readonly EndingReachabilityResult[];
  readonly unreachableEndings: readonly string[];
  readonly warnings: readonly string[];
  readonly errors: readonly string[];
}

interface BranchEffectSummary {
  readonly switchesTrue: Set<string>;
  readonly switchesFalse: Set<string>;
  readonly varPosMax: Map<string, number>;
  readonly varNegMin: Map<string, number>;
  readonly varSetValues: Map<string, Set<number>>;
  readonly varPosCount: Map<string, number>;
  readonly varNegCount: Map<string, number>;
  readonly friendshipPosMax: Map<string, number>;
  readonly friendshipEventCount: Map<string, number>;
}

function emptyEffect(): BranchEffectSummary {
  return {
    switchesTrue: new Set(),
    switchesFalse: new Set(),
    varPosMax: new Map(),
    varNegMin: new Map(),
    varSetValues: new Map(),
    varPosCount: new Map(),
    varNegCount: new Map(),
    friendshipPosMax: new Map(),
    friendshipEventCount: new Map(),
  };
}

function addMap(target: Map<string, number>, key: string, delta: number): void {
  target.set(key, (target.get(key) ?? 0) + delta);
}

function maxMap(target: Map<string, number>, key: string, value: number): void {
  const prev = target.get(key);
  target.set(key, prev === undefined ? value : Math.max(prev, value));
}

function minMap(target: Map<string, number>, key: string, value: number): void {
  const prev = target.get(key);
  target.set(key, prev === undefined ? value : Math.min(prev, value));
}

function mergeSequential(into: BranchEffectSummary, part: BranchEffectSummary): void {
  for (const s of part.switchesTrue) into.switchesTrue.add(s);
  for (const s of part.switchesFalse) into.switchesFalse.add(s);
  for (const [k, v] of part.varPosMax) addMap(into.varPosMax, k, v);
  for (const [k, v] of part.varNegMin) addMap(into.varNegMin, k, v);
  for (const [k, v] of part.varPosCount) addMap(into.varPosCount, k, v);
  for (const [k, v] of part.varNegCount) addMap(into.varNegCount, k, v);
  for (const [k, set] of part.varSetValues) {
    let dest = into.varSetValues.get(k);
    if (!dest) {
      dest = new Set();
      into.varSetValues.set(k, dest);
    }
    for (const n of set) dest.add(n);
  }
  for (const [k, v] of part.friendshipPosMax) addMap(into.friendshipPosMax, k, v);
  for (const [k, v] of part.friendshipEventCount) addMap(into.friendshipEventCount, k, v);
}

function mergeExclusive(branches: readonly BranchEffectSummary[]): BranchEffectSummary {
  const out = emptyEffect();
  for (const b of branches) {
    for (const s of b.switchesTrue) out.switchesTrue.add(s);
    for (const s of b.switchesFalse) out.switchesFalse.add(s);
    for (const [k, v] of b.varPosMax) maxMap(out.varPosMax, k, v);
    for (const [k, v] of b.varNegMin) minMap(out.varNegMin, k, v);
    for (const [k, v] of b.varPosCount) maxMap(out.varPosCount, k, v);
    for (const [k, v] of b.varNegCount) maxMap(out.varNegCount, k, v);
    for (const [k, set] of b.varSetValues) {
      let dest = out.varSetValues.get(k);
      if (!dest) {
        dest = new Set();
        out.varSetValues.set(k, dest);
      }
      for (const n of set) dest.add(n);
    }
    for (const [k, v] of b.friendshipPosMax) maxMap(out.friendshipPosMax, k, v);
    for (const [k, v] of b.friendshipEventCount) maxMap(out.friendshipEventCount, k, v);
  }
  return out;
}

type AnyCmd = Command & Record<string, unknown>;

function analyzeCommandList(
  commands: readonly Command[] | undefined,
  defaultNpcKey: string | undefined,
): BranchEffectSummary {
  const out = emptyEffect();
  if (!commands || commands.length === 0) return out;

  for (const raw of commands) {
    const cmd = raw as AnyCmd;
    if (!cmd || typeof cmd !== "object") continue;

    if (cmd.kind === "setSwitch" && typeof cmd.switchId === "string") {
      if (cmd.value === true) out.switchesTrue.add(cmd.switchId);
      else out.switchesFalse.add(cmd.switchId);
      continue;
    }

    if (cmd.kind === "setVariable" && typeof cmd.variableId === "string") {
      const val = typeof cmd.value === "number" && Number.isFinite(cmd.value) ? cmd.value : 0;
      const op = cmd.op;
      if (op === "+=") {
        if (val > 0) {
          addMap(out.varPosMax, cmd.variableId, val);
          addMap(out.varPosCount, cmd.variableId, 1);
        } else if (val < 0) {
          addMap(out.varNegMin, cmd.variableId, val);
          addMap(out.varNegCount, cmd.variableId, 1);
        }
      } else if (op === "-=") {
        if (val > 0) {
          addMap(out.varNegMin, cmd.variableId, -val);
          addMap(out.varNegCount, cmd.variableId, 1);
        } else if (val < 0) {
          addMap(out.varPosMax, cmd.variableId, -val);
          addMap(out.varPosCount, cmd.variableId, 1);
        }
      } else if (op === "=") {
        let set = out.varSetValues.get(cmd.variableId);
        if (!set) {
          set = new Set();
          out.varSetValues.set(cmd.variableId, set);
        }
        set.add(val);
        if (val > 0) addMap(out.varPosCount, cmd.variableId, 1);
      }
      continue;
    }

    if (cmd.kind === "changeFriendship") {
      const npcKey =
        (typeof cmd.npcKey === "string" && cmd.npcKey.trim()) ||
        defaultNpcKey;
      const delta = typeof cmd.delta === "number" && Number.isFinite(cmd.delta) ? cmd.delta : 0;
      if (npcKey && delta > 0) {
        addMap(out.friendshipPosMax, npcKey, delta);
        addMap(out.friendshipEventCount, npcKey, 1);
      }
      continue;
    }

    // Mutually exclusive branches: choices take max across sibling options
    if (cmd.kind === "choices") {
      const branchResults: BranchEffectSummary[] = [];
      const opts = Array.isArray(cmd.options) ? (cmd.options as { branch?: Command[] }[]) : [];
      for (const opt of opts) {
        branchResults.push(analyzeCommandList(opt?.branch, defaultNpcKey));
      }
      if (Array.isArray(cmd.cancelBranch)) {
        branchResults.push(analyzeCommandList(cmd.cancelBranch as Command[], defaultNpcKey));
      }
      mergeSequential(out, mergeExclusive(branchResults));
      continue;
    }

    // Conditional fork: either then or else executes in one pass
    if (cmd.kind === "fork") {
      const branchResults: BranchEffectSummary[] = [
        analyzeCommandList(cmd.then as Command[] | undefined, defaultNpcKey),
      ];
      if (Array.isArray(cmd.else)) {
        branchResults.push(analyzeCommandList(cmd.else as Command[], defaultNpcKey));
      } else {
        branchResults.push(emptyEffect());
      }
      mergeSequential(out, mergeExclusive(branchResults));
      continue;
    }

    // Generic fallback for any other nested command arrays (e.g. battle/shop/loop branches)
    for (const key of ["then", "else", "branch", "cancelBranch", "otherwiseBranch", "winBranch", "loseBranch", "escapeBranch", "commands", "body"]) {
      const nested = cmd[key];
      if (Array.isArray(nested)) {
        mergeSequential(out, analyzeCommandList(nested as Command[], defaultNpcKey));
      }
    }
  }

  return out;
}

function talkFriendshipDelta(event: GameEvent): number {
  const tf = (event as { talkFriendship?: boolean | { delta?: number } }).talkFriendship;
  if (!tf) return 0;
  if (tf === true) return 10;
  return typeof tf.delta === "number" && Number.isFinite(tf.delta) && tf.delta > 0 ? tf.delta : 10;
}

function inferTotalDays(project: Project, explicit?: number): number {
  if (typeof explicit === "number" && Number.isFinite(explicit) && explicit >= 1) {
    return Math.trunc(explicit);
  }
  const timeSys = project.system.timeSystem;
  if (timeSys && typeof timeSys === "object" && typeof (timeSys as { daysPerSeason?: number }).daysPerSeason === "number") {
    const dps = (timeSys as { daysPerSeason: number }).daysPerSeason;
    if (dps >= 1 && dps <= 60) return dps;
  }
  return 7;
}

export function auditRomanceBalance(
  project: Project,
  options: RomanceBalanceAuditOptions = {},
): RomanceBalanceAuditReport {
  const loop = resolveSocialLoop(project);
  const totalDays = inferTotalDays(project, options.totalDays);
  const slotsPerDay = options.slotsPerDay ?? loop?.slotsPerDay ?? DEFAULT_SOCIAL_SLOTS_PER_DAY;
  const dailyFriendshipCap = options.dailyFriendshipCap ?? loop?.dailyFriendshipCap ?? DEFAULT_SOCIAL_DAILY_FRIENDSHIP_CAP;
  const maxFriendship = options.maxFriendship ?? SOCIAL_FRIENDSHIP_MAX;
  const totalSlotBudget = totalDays * slotsPerDay;
  const minMarginWarn = options.minimumMarginWarning ?? 5;

  const totalEffect = emptyEffect();
  const talkPerDayByNpc = new Map<string, number>();
  const giftableNpcs = new Set<string>();

  for (const map of Object.values(project.maps)) {
    for (const ev of map.events) {
      const socialKey = resolveSocialKey(ev) ?? undefined;
      const talkDelta = talkFriendshipDelta(ev);
      if (socialKey && talkDelta > 0) {
        maxMap(talkPerDayByNpc, socialKey, talkDelta);
      }
      if (socialKey && project.system.giftSystem === true) {
        const hasGiftData = Boolean(
          (ev as { giftPrefs?: unknown }).giftPrefs ||
            (ev as { giftResponses?: unknown }).giftResponses,
        );
        if (hasGiftData) giftableNpcs.add(socialKey);
      }

      if (ev.pages && ev.pages.length > 0) {
        for (const page of ev.pages) {
          mergeSequential(totalEffect, analyzeCommandList(page.commands, socialKey));
        }
      } else {
        mergeSequential(totalEffect, analyzeCommandList(ev.commands, socialKey));
      }
    }
  }

  for (const ce of project.commonEvents ?? []) {
    mergeSequential(totalEffect, analyzeCommandList(ce.commands, undefined));
  }

  // Build variable bounds map
  const varNames = new Map<string, string>();
  for (const v of project.variables ?? []) {
    varNames.set(v.id, v.name);
  }
  const allVarIds = new Set<string>([
    ...varNames.keys(),
    ...totalEffect.varPosMax.keys(),
    ...totalEffect.varNegMin.keys(),
    ...totalEffect.varSetValues.keys(),
  ]);

  const variableBounds: Record<string, VariableGainBounds> = {};
  for (const varId of allVarIds) {
    const pos = totalEffect.varPosMax.get(varId) ?? 0;
    const neg = totalEffect.varNegMin.get(varId) ?? 0;
    const setVals = [...(totalEffect.varSetValues.get(varId) ?? [])].sort((a, b) => a - b);
    const maxSet = setVals.length > 0 ? Math.max(...setVals) : 0;
    const minSet = setVals.length > 0 ? Math.min(...setVals) : 0;
    const maxPossible = Math.max(pos, maxSet + pos, maxSet);
    const minPossible = Math.min(0, neg, minSet + neg, minSet);
    variableBounds[varId] = {
      variableId: varId,
      name: varNames.get(varId) ?? varId,
      minPossible,
      maxPossible,
      positiveSources: totalEffect.varPosCount.get(varId) ?? 0,
      negativeSources: totalEffect.varNegCount.get(varId) ?? 0,
      setValues: setVals,
    };
  }

  // Correlate affection variables to NPCs
  const owners = affectionVariableOwners(project);
  const varsByNpc = new Map<string, string[]>();
  for (const [varId, npcKey] of owners) {
    const list = varsByNpc.get(npcKey) ?? [];
    list.push(varId);
    varsByNpc.set(npcKey, list);
  }

  const allNpcKeys = new Set<string>([
    ...totalEffect.friendshipPosMax.keys(),
    ...talkPerDayByNpc.keys(),
    ...giftableNpcs,
    ...varsByNpc.keys(),
  ]);
  for (const ending of project.endings ?? []) {
    for (const cond of ending.conditions ?? []) {
      if (cond.kind === "friendshipAtLeast" && cond.npcKey) {
        allNpcKeys.add(cond.npcKey);
      }
    }
  }

  const npcBudgetMap = new Map<string, NpcAffectionBudget>();
  const npcAffectionBudgets: NpcAffectionBudget[] = [];
  for (const npcKey of [...allNpcKeys].sort()) {
    const linkedVariableIds = varsByNpc.get(npcKey) ?? [];
    const scriptedFriendshipMax = totalEffect.friendshipPosMax.get(npcKey) ?? 0;
    const talkPerDay = talkPerDayByNpc.get(npcKey) ?? 0;
    const giftPotential = giftableNpcs.has(npcKey) ? Math.min(totalDays * 45, maxFriendship) : 0;
    const variableAffectionMax = linkedVariableIds.reduce(
      (sum, id) => sum + (variableBounds[id]?.maxPossible ?? 0),
      0,
    );
    const talkTotal = talkPerDay * totalDays;
    const rawAvailableMax = scriptedFriendshipMax + talkTotal + giftPotential + variableAffectionMax;

    // When socialLoop is enabled, daily talk/gift gains are bounded by dailyFriendshipCap * totalDays,
    // while scripted milestone events (changeFriendship / setVariable) can still reach up to rawAvailableMax.
    const dailyCapCeiling = loop ? totalDays * dailyFriendshipCap : rawAvailableMax;
    const effectiveTalkAndGift = Math.min(talkTotal + giftPotential, dailyCapCeiling);
    const budgetCappedMax = Math.min(
      maxFriendship,
      Math.max(scriptedFriendshipMax + variableAffectionMax, effectiveTalkAndGift + scriptedFriendshipMax + variableAffectionMax),
    );

    const budget: NpcAffectionBudget = {
      npcKey,
      linkedVariableIds,
      scriptedFriendshipMax,
      talkFriendshipPerDay: talkPerDay,
      giftFriendshipPotential: giftPotential,
      variableAffectionMax,
      rawAvailableMax,
      budgetCappedMax,
      eventSourceCount: totalEffect.friendshipEventCount.get(npcKey) ?? 0,
    };
    npcBudgetMap.set(npcKey, budget);
    npcAffectionBudgets.push(budget);
  }

  // Evaluate each ending's reachability
  const endings: EndingReachabilityResult[] = [];
  const unreachableEndings: string[] = [];
  const warnings: string[] = [];
  const errors: string[] = [];

  for (const ending of project.endings ?? []) {
    const condAudits: EndingConditionAudit[] = [];
    const blockers: string[] = [];
    let estimatedSlotsNeeded = 0;

    for (const cond of ending.conditions ?? []) {
      if (cond.kind === "switch") {
        const requiredVal = cond.value;
        // Switches default to false, so requiring `false` is always trivially reachable.
        const reachable = !requiredVal || totalEffect.switchesTrue.has(cond.switchId);
        const reason = reachable ? undefined : `스위치 '${cond.switchId}' 를 true 로 켜는 명령이 프로젝트에 없습니다.`;
        if (!reachable && reason) blockers.push(reason);
        condAudits.push({
          condition: cond,
          description: `switch ${cond.switchId} == ${String(requiredVal)}`,
          reachable,
          reason,
        });
      } else if (cond.kind === "variable") {
        const bounds = variableBounds[cond.variableId];
        const maxVal = bounds?.maxPossible ?? 0;
        const minVal = bounds?.minPossible ?? 0;
        let reachable = true;
        let margin: number | undefined;
        let reason: string | undefined;

        switch (cond.op) {
          case ">=":
            reachable = maxVal >= cond.value;
            margin = maxVal - cond.value;
            if (!reachable) reason = `변수 '${cond.variableId}' 최대치(${maxVal})가 요구치(${cond.value}) 미만입니다.`;
            break;
          case ">":
            reachable = maxVal > cond.value;
            margin = maxVal - (cond.value + 1);
            if (!reachable) reason = `변수 '${cond.variableId}' 최대치(${maxVal})가 요구치(>${cond.value}) 이하입니다.`;
            break;
          case "==":
            reachable = cond.value >= minVal && cond.value <= maxVal;
            margin = Math.min(maxVal - cond.value, cond.value - minVal);
            if (!reachable) reason = `변수 '${cond.variableId}' 범위(${minVal}..${maxVal})에 ${cond.value} 이(가) 포함되지 않습니다.`;
            break;
          case "<=":
            reachable = minVal <= cond.value;
            margin = cond.value - minVal;
            if (!reachable) reason = `변수 '${cond.variableId}' 최소치(${minVal})가 요구치(<=${cond.value})를 초과합니다.`;
            break;
          case "<":
            reachable = minVal < cond.value;
            margin = cond.value - 1 - minVal;
            if (!reachable) reason = `변수 '${cond.variableId}' 최소치(${minVal})가 요구치(<${cond.value}) 이상입니다.`;
            break;
          case "!=":
            reachable = minVal !== maxVal || minVal !== cond.value;
            if (!reachable) reason = `변수 '${cond.variableId}' 가 항상 ${cond.value} 입니다.`;
            break;
        }

        if (cond.op === ">=" || cond.op === ">") {
          const avgGainPerSource = bounds && bounds.positiveSources > 0 ? Math.max(1, maxVal / bounds.positiveSources) : 10;
          estimatedSlotsNeeded = Math.max(estimatedSlotsNeeded, Math.ceil(cond.value / Math.max(1, avgGainPerSource)));
        }

        if (!reachable && reason) blockers.push(reason);
        if (reachable && margin !== undefined && margin >= 0 && margin < minMarginWarn && (cond.op === ">=" || cond.op === ">")) {
          warnings.push(`엔딩 '${ending.name}'(${ending.id}): 변수 '${cond.variableId}' 여유분이 ${margin}점으로 빠듯합니다.`);
        }
        condAudits.push({
          condition: cond,
          description: `variable ${cond.variableId} ${cond.op} ${cond.value}`,
          reachable,
          required: cond.value,
          maxReachable: maxVal,
          margin,
          reason,
        });
      } else if (cond.kind === "friendshipAtLeast") {
        const npcKey = cond.npcKey ?? "";
        const budget = npcKey ? npcBudgetMap.get(npcKey) : undefined;
        const maxReachable = budget?.budgetCappedMax ?? 0;
        const margin = maxReachable - cond.value;
        const reachable = Boolean(npcKey) && maxReachable >= cond.value;
        const daysNeeded = Math.ceil(cond.value / Math.max(1, dailyFriendshipCap));
        const withinDayBudget = !loop || daysNeeded <= totalDays || (budget?.scriptedFriendshipMax ?? 0) >= cond.value;
        const finalReachable = reachable && withinDayBudget;

        let reason: string | undefined;
        if (!npcKey) {
          reason = "friendshipAtLeast 조건에 npcKey 가 비어 있습니다.";
        } else if (!reachable) {
          reason = `NPC '${npcKey}' 최대 호감(${maxReachable})이 요구치(${cond.value})에 못 미칩니다.`;
        } else if (!withinDayBudget) {
          reason = `NPC '${npcKey}' 호감 ${cond.value} 달성에 최소 ${daysNeeded}일이 필요해 예산(${totalDays}일)을 초과합니다.`;
        }

        estimatedSlotsNeeded = Math.max(estimatedSlotsNeeded, daysNeeded);
        if (!finalReachable && reason) blockers.push(reason);
        if (finalReachable && margin < minMarginWarn) {
          warnings.push(`엔딩 '${ending.name}'(${ending.id}): '${npcKey}' 호감 여유분이 ${margin}점으로 빠듯합니다.`);
        }
        condAudits.push({
          condition: cond,
          description: `friendship(${npcKey || "?"}) >= ${cond.value}`,
          reachable: finalReachable,
          required: cond.value,
          maxReachable,
          margin,
          reason,
        });
      } else {
        condAudits.push({
          condition: cond,
          description: `condition(${cond.kind})`,
          reachable: true,
        });
      }
    }

    if (estimatedSlotsNeeded > totalSlotBudget) {
      warnings.push(
        `엔딩 '${ending.name}'(${ending.id}): 추정 필요 행동 칸(${estimatedSlotsNeeded})이 총 슬롯 예산(${totalSlotBudget})을 초과할 수 있습니다.`,
      );
    }

    const endingReachable = blockers.length === 0;
    if (!endingReachable) {
      unreachableEndings.push(ending.id);
      for (const b of blockers) {
        errors.push(`[${ending.id}] ${b}`);
      }
    }

    endings.push({
      endingId: ending.id,
      name: ending.name,
      reachable: endingReachable,
      conditions: condAudits,
      estimatedSlotsNeeded,
      blockers,
    });
  }

  return {
    ok: unreachableEndings.length === 0 && errors.length === 0,
    totalDays,
    slotsPerDay,
    totalSlotBudget,
    dailyFriendshipCap,
    switchesSetTrue: [...totalEffect.switchesTrue].sort(),
    switchesSetFalse: [...totalEffect.switchesFalse].sort(),
    variableBounds,
    npcAffectionBudgets,
    endings,
    unreachableEndings,
    warnings,
    errors,
  };
}
