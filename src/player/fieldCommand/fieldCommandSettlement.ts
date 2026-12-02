// player/fieldCommand/fieldCommandSettlement.ts
// 현장 커맨드 전투(Field Command Battle)의 RPG 표준 계약 계층:
// - 장비 스탯·상태이상 반영 능력치 산출
// - 전투 중 아이템 조회·소모·회복/부활/상태해제 적용
// - 승리 보상(EXP·레벨업·스킬 해금·드롭 아이템·골드·TP·AP)·도감·오토세이브·플러그인 훅 정산
// - 전멸 시 canLose 분기 및 게임오버(applyBattleDefeat) 처리

import type { BattleLevelUpResult } from "@/battle/battleLevelUp";
import type { BattleResult } from "@/battle/runtime";
import type { BattleBattlerSnapshot, BattleRewardsSnapshot } from "@/battle/types";
import { stopAudioChannel } from "@/player/audio";
import { requestAutosaveWhenIdle } from "@/player/autosave";
import { enterBattleAudio, exitBattleAudio, type BattleAudioSession } from "@/player/battleAudio";
import { applyBattleRewardsToSession } from "@/player/battleRewardsToSession";
import { applyBattleDefeat } from "@/player/playSceneDefeat";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { getSessionPluginHost } from "@/player/plugins/pluginHost";
import { recordBestiaryBattle } from "@/project/bestiary";
import { effectiveActorEquipment } from "@/project/equipmentRules";
import { transitionItemStates } from "@/project/itemTransitions";
import { nextSessionRandom, type PlaySession } from "@/project/session";
import { effectiveActorClassId } from "@/project/sessionClass";
import type { ActorRecord, EnemyRecord, ItemRecord, Project } from "@/project/types";
import { el } from "@/util/dom";

export interface FieldActorComputedStats {
  readonly hp: number;
  readonly maxHp: number;
  readonly mp: number;
  readonly maxMp: number;
  readonly atk: number;
  readonly mag: number;
  readonly def: number;
  readonly agi: number;
  readonly level: number;
  readonly stateIds: string[];
}

export interface UsableFieldItemEntry {
  readonly item: ItemRecord;
  readonly count: number;
}

export interface FieldRewardSummary {
  readonly exp: number;
  readonly gold: number;
  readonly droppedItemNames: readonly string[];
  readonly levelUps: readonly BattleLevelUpResult[];
}

export function computeFieldActorStats(
  project: Project,
  session: PlaySession,
  actor: ActorRecord,
): FieldActorComputedStats {
  const level = Math.max(1, session.actorLevels?.[actor.id] ?? actor.initialLevel ?? 1);
  const classId = effectiveActorClassId(project, session, actor.id) ?? actor.classId;
  const cls = project.database.classes.find((c) => c.id === classId);
  const curves = actor.parameterCurves ?? cls?.parameterCurves;
  const vitals = session.actorVitals?.[actor.id];

  // 합산 장비 보너스 반영
  const equipped = effectiveActorEquipment(project, actor, session.actorEquipment?.[actor.id], classId);
  let eqAtk = 0;
  let eqDef = 0;
  let eqMag = 0;
  let eqAgi = 0;
  for (const eqId of Object.values(equipped)) {
    if (!eqId) continue;
    const eqRec = project.database.equipment.find((e) => e.id === eqId);
    if (!eqRec) continue;
    eqAtk += eqRec.statBonuses.attack ?? 0;
    eqDef += eqRec.statBonuses.defense ?? 0;
    eqMag += eqRec.statBonuses.mind ?? 0;
    eqAgi += eqRec.statBonuses.agility ?? 0;
  }

  const baseHp = curves?.maxHp?.[level - 1] ?? 240 + level * 8;
  const baseMp = curves?.maxMp?.[level - 1] ?? 42 + level * 3;
  const atk = Math.max(1, (curves?.attack?.[level - 1] ?? 40) + level * 2 + eqAtk);
  const def = Math.max(1, (curves?.defense?.[level - 1] ?? 24) + level * 2 + eqDef);
  const mag = Math.max(1, (curves?.mind?.[level - 1] ?? 40) + level * 2 + eqMag);
  const agi = Math.max(5, (curves?.agility?.[level - 1] ?? 26) + level * 2 + eqAgi);

  const maxHp = Math.max(50, vitals?.maxHp ?? baseHp);
  const maxMp = Math.max(10, vitals?.maxMp ?? baseMp);
  const stateIds = [...(session.actorStateIds?.[actor.id] ?? [])];

  return {
    hp: Math.max(1, Math.min(maxHp, vitals?.hp ?? maxHp)),
    maxHp,
    mp: Math.max(0, Math.min(maxMp, vitals?.mp ?? maxMp)),
    maxMp,
    atk,
    mag,
    def,
    agi,
    level,
    stateIds,
  };
}

export function listUsableFieldBattleItems(
  project: Project,
  session: PlaySession,
  actor: ActorRecord,
): UsableFieldItemEntry[] {
  const classId = effectiveActorClassId(project, session, actor.id) ?? actor.classId;
  const out: UsableFieldItemEntry[] = [];
  for (const item of project.database.items) {
    const count = session.inventory?.[item.id] ?? 0;
    if (count <= 0) continue;
    if (item.onlyUsableInMenu || item.occasion === "never" || item.occasion === "field") continue;
    if (item.occasionBattle === false && item.occasion !== "always" && item.occasion !== "battle") continue;
    if (item.usableActorIds.length > 0 && !item.usableActorIds.includes(actor.id)) continue;
    if (item.usableClassIds.length > 0 && (!classId || !item.usableClassIds.includes(classId))) continue;
    const hasEffect =
      item.hpRecovery.flat > 0
      || item.hpRecovery.percentMax > 0
      || item.mpRecovery.flat > 0
      || item.mpRecovery.percentMax > 0
      || item.healStateIds.length > 0
      || Boolean(item.skillId || item.activateSkillId);
    if (!hasEffect) continue;
    out.push({ item, count });
  }
  return out;
}

export function consumeFieldBattleItem(project: Project, session: PlaySession, item: ItemRecord): void {
  if (!item.consumable) return;
  const next = transitionItemStates(
    { inventory: session.inventory ?? {}, itemUseCharges: session.itemUseCharges ?? {} },
    project.database.items,
    [{ kind: "successfulUse", itemId: item.id }],
  );
  session.inventory = next.inventory;
  session.itemUseCharges = next.itemUseCharges;
}

export function rollFieldEnemyRewards(
  _project: Project,
  session: PlaySession,
  enemyRecords: readonly EnemyRecord[],
): BattleRewardsSnapshot {
  let exp = 0;
  let gold = 0;
  let tp = 0;
  let ap = 0;
  let maxEnemyLevel = 1;
  const items: string[] = [];

  for (const rec of enemyRecords) {
    const rw = rec.rewards;
    exp += Math.max(0, Math.round(rw?.exp ?? 0));
    gold += Math.max(0, Math.round(rw?.gold ?? 0));
    tp += Math.max(0, Math.round(rw?.tp ?? 0));
    ap += Math.max(0, Math.round(rw?.ap ?? 0));
    if (rec.level && rec.level > maxEnemyLevel) maxEnemyLevel = rec.level;

    if (rw?.drops !== undefined) {
      for (const drop of rw.drops) {
        if (!drop.itemId || drop.ratePercent <= 0) continue;
        const roll = nextSessionRandom(session, "battle") * 100;
        if (roll < drop.ratePercent) {
          const qty = Math.max(1, Math.round(drop.quantity || 1));
          for (let q = 0; q < qty; q += 1) items.push(drop.itemId);
        }
      }
    } else if (rw?.dropItemId && (rw.dropRatePercent ?? 0) > 0) {
      const roll = nextSessionRandom(session, "battle") * 100;
      if (roll < rw.dropRatePercent) {
        items.push(rw.dropItemId);
      }
    }
  }

  return {
    exp,
    gold,
    items,
    enemyLevel: maxEnemyLevel,
    ...(tp > 0 ? { tp } : {}),
    ...(ap > 0 ? { ap } : {}),
  };
}

export function startFieldBattleAudio(project: Project, session: PlaySession): BattleAudioSession {
  return enterBattleAudio(project, session);
}

export interface SettleFieldBattleInput {
  readonly scene: PlaySceneContext;
  readonly project: Project;
  readonly session: PlaySession;
  readonly savedAudio: BattleAudioSession;
  readonly troopId: string;
  readonly canLose: boolean;
  readonly result: BattleResult | null;
  readonly partySnapshots: readonly {
    readonly id: string;
    readonly name: string;
    readonly hp: number;
    readonly maxHp: number;
    readonly mp: number;
    readonly maxMp: number;
    readonly stateIds: readonly string[];
  }[];
  readonly enemySnapshots: readonly {
    readonly record: EnemyRecord;
    readonly hp: number;
  }[];
}

export function settleFieldCommandBattle(input: SettleFieldBattleInput): {
  readonly finalResult: BattleResult | null;
  readonly summary?: FieldRewardSummary;
} {
  const { scene, project, session, savedAudio, troopId, canLose, result, partySnapshots, enemySnapshots } = input;
  if (!result) {
    exitBattleAudio(project, session, savedAudio);
    return { finalResult: null };
  }

  const terminalDefeat = result === "defeat" && !canLose;
  if (terminalDefeat) {
    stopAudioChannel("bgm");
    session.audio.bgm = savedAudio.fieldBgm ? { ...savedAudio.fieldBgm } : undefined;
  } else {
    exitBattleAudio(project, session, savedAudio);
  }

  const rewards: BattleRewardsSnapshot =
    result === "victory"
      ? rollFieldEnemyRewards(
          project,
          session,
          enemySnapshots.map((e) => e.record),
        )
      : { exp: 0, gold: 0, items: [] };

  const actors: BattleBattlerSnapshot[] = partySnapshots.map((p) => {
    const survivedHp = result === "defeat" && canLose ? Math.max(1, p.hp) : Math.max(0, p.hp);
    return {
      id: p.id,
      recordId: p.id,
      name: p.name,
      hp: survivedHp,
      maxHp: p.maxHp,
      mp: Math.max(0, p.mp),
      maxMp: p.maxMp,
      gauge: 0,
      defeated: survivedHp <= 0,
      defending: false,
      pose: survivedHp <= 0 ? "dead" : "idle",
      stateIds: survivedHp <= 0 ? [] : [...p.stateIds],
      skillIds: [],
    };
  });

  const levelUps = applyBattleRewardsToSession(
    session,
    {
      result,
      canLose,
      rewards,
      actors,
      participatingActorIds: partySnapshots.map((p) => p.id),
    },
    project,
  );

  recordBestiaryBattle(
    project,
    session,
    enemySnapshots.map((e) => ({ recordId: e.record.id, hp: Math.max(0, e.hp) })),
    result,
  );
  getSessionPluginHost(session)?.dispatchHook("onBattleEnd", { result, troopId }, 100);

  if (result === "victory") {
    requestAutosaveWhenIdle(session, "battleVictory");
  }

  if (terminalDefeat) {
    session.battleResult = "defeat";
    applyBattleDefeat(scene);
    return { finalResult: null };
  }

  session.battleResult = result;
  const droppedItemNames = rewards.items.map(
    (itemId) => project.database.items.find((it) => it.id === itemId)?.name ?? itemId,
  );

  return {
    finalResult: result,
    summary:
      result === "victory"
        ? {
            exp: rewards.exp,
            gold: rewards.gold,
            droppedItemNames,
            levelUps,
          }
        : undefined,
  };
}

export function createFieldVictoryCard(summary: FieldRewardSummary): HTMLElement {
  const card = el("div", { class: "fc-victory-card", dataset: { testid: "fc-victory-card" } });
  const row1 = el("div", { class: "fc-victory-row" });
  row1.append(
    el("span", { text: "★ 현장 제압 전리품 정산" }),
    el("span", { class: "fc-victory-badge", text: `+${summary.exp} EXP · +${summary.gold} G` }),
  );
  card.append(row1);

  if (summary.levelUps.length > 0) {
    for (const lv of summary.levelUps) {
      const skillNames = lv.learnedSkillIds
        .map((sid) => sid)
        .join(", ");
      const lvText = skillNames
        ? `⬆ ${lv.actorName} Lv.${lv.fromLevel} → Lv.${lv.toLevel} (신규 기술 습득!)`
        : `⬆ ${lv.actorName} Lv.${lv.fromLevel} → Lv.${lv.toLevel}!`;
      card.append(el("div", { class: "fc-victory-row", text: lvText }));
    }
  }

  if (summary.droppedItemNames.length > 0) {
    card.append(
      el("div", {
        class: "fc-victory-row",
        text: `🎁 전리품 획득: ${summary.droppedItemNames.join(", ")}`,
      }),
    );
  }
  return card;
}
