import { DEFAULT_ELEMENT_RATE_LABELS } from "@/project/actorModel";
import { normalizeEnemyActionProfile } from "@/project/actionCombat";
import { normalizeEnemyFieldBossProfile } from "@/project/fieldCommandCombat";
import { normalizeStealItems } from "@/battle/battleSpecialEffects";
import { normalizeBattleBackdropAnimation } from "@/project/battleBackdropAnimation";
import { normalizeBattleBackdropLayers } from "@/project/battleBackdropLayers";
import { normalizeTroopAfterBattle } from "@/project/troopAfterBattle";
import type {
  EnemyActionCondition,
  EnemyActionPattern,
  EnemyActionSwitchEffect,
  EnemyCritical,
  EnemyOptions,
  TroopDuelRules,
  EnemyReaction,
  DamageTypeRates,
  EnemyRecord,
  EnemyWalkChip,
  EnemyRewards,
  EnemyStats,
  BattleFlow,
  BattleEventPageRecord,
  TroopMemberRecord,
  TroopRecord,
} from "@/project/types";
import { normalizeEnemyCollapseEffect } from "@/project/enemyCollapse";
import { isTeamSwapCost } from "@/project/battleTeamModel";
import type { TroopBattleGuest } from "@/project/types/database";

/** 피해 계열 받는 피해 %(0~1000 정수) · 속성 예외. 모두 비면 생략 — 옛 JSON 바이트를 바꾸지 않는다. 상태 runtimeEffects 도 같은 규칙. */
export function normalizeDamageTypeRates(value: unknown): DamageTypeRates | undefined {
  if (!value || typeof value !== "object") return undefined;
  const clamp = (raw: number) => Math.round(Math.max(0, Math.min(1000, raw)));
  const out: DamageTypeRates = {};
  for (const key of ["physical", "magic"] as const) {
    const raw = (value as Record<string, unknown>)[key];
    if (typeof raw === "number" && Number.isFinite(raw)) out[key] = clamp(raw);
  }
  const elements = (value as Record<string, unknown>).elements;
  if (elements && typeof elements === "object" && !Array.isArray(elements)) {
    const kept: Record<string, number> = {};
    for (const [id, raw] of Object.entries(elements as Record<string, unknown>)) {
      if (id.trim() && typeof raw === "number" && Number.isFinite(raw)) kept[id.trim()] = clamp(raw);
    }
    if (Object.keys(kept).length > 0) out.elements = kept;
  }
  return Object.keys(out).length > 0 ? out : undefined;
}

export function normalizeEnemyWalkChip(raw: unknown): EnemyWalkChip | undefined {
  if (!raw || typeof raw !== "object") return undefined;
  const value = raw as Partial<EnemyWalkChip>;
  const characterResourceId = typeof value.characterResourceId === "string" ? value.characterResourceId.trim() : "";
  if (!characterResourceId) return undefined;
  const index = typeof value.characterIndex === "number" && Number.isFinite(value.characterIndex) ? Math.round(value.characterIndex) : 0;
  return { characterResourceId, characterIndex: Math.max(0, Math.min(7, index)) };
}

export function normalizeEnemyRecord(
  record: Partial<Omit<EnemyRecord, "actions">> & { actions?: readonly Partial<EnemyActionPattern>[] } & Pick<EnemyRecord, "id" | "name">,
): EnemyRecord {
  const actions = normalizeEnemyActions(record.actions, record.skillIds);
  const legacy = record as Partial<EnemyRecord> & { critical?: EnemyCritical; options?: EnemyOptions };
  const critical = normalizeCritical(legacy.critical ?? record.criticalHit);
  const options = normalizeOptions(legacy.options ?? record.attackOptions);
  const battleScalePercent = typeof record.battleScalePercent === "number" && Number.isFinite(record.battleScalePercent)
    ? Math.round(Math.max(10, Math.min(300, record.battleScalePercent)))
    : 100;
  return {
    id: record.id,
    name: record.name,
    speciesId: cleanOptionalId(record.speciesId),
    level: typeof record.level === "number" && Number.isFinite(record.level) ? clampInteger(record.level, 1, 99) : undefined,
    monsterResourceId: cleanOptionalId(record.monsterResourceId),
    ...(battleScalePercent === 100 ? {} : { battleScalePercent }),
    ...(typeof record.lungeSpeedPercent === "number" && Number.isFinite(record.lungeSpeedPercent) && Math.round(record.lungeSpeedPercent) !== 100
      ? { lungeSpeedPercent: Math.round(Math.max(25, Math.min(300, record.lungeSpeedPercent))) } : {}),
    ...(() => {
      const walkChip = normalizeEnemyWalkChip(record.walkChip);
      return walkChip ? { walkChip } : {};
    })(),
    ...(() => {
      const rates = normalizeDamageTypeRates(record.damageTypeRates);
      return rates ? { damageTypeRates: rates } : {};
    })(),
    graphicHue: clampInteger(record.graphicHue ?? 0, 0, 360),
    transparent: record.transparent ?? false,
    flying: record.flying ?? false,
    criticalHit: critical,
    attackOptions: options,
    // skillIds is the legacy skill-only projection; empty skillId means basic attack and is omitted here.
    skillIds: actions.map((action) => action.skillId).filter((skillId) => skillId.length > 0),
    stats: normalizeEnemyStats(record.stats),
    rewards: normalizeRewards(record.rewards),
    actions,
    ...(() => {
      const actionProfile = normalizeEnemyActionProfile(record.actionProfile);
      return actionProfile ? { actionProfile } : {};
    })(),
    ...(() => {
      const fieldBoss = normalizeEnemyFieldBossProfile(record.fieldBoss);
      return fieldBoss ? { fieldBoss } : {};
    })(),
    ...(typeof record.factionId === "string" && record.factionId.length > 0 ? { factionId: record.factionId } : {}),
    stateRates: record.stateRates === undefined
      ? { state_death: "C" }
      : normalizeRates(record.stateRates),
    elementRates: defaultElementRates(record.elementRates),
    ...(() => {
      const reactions = normalizeEnemyReactions(record.reactions);
      return reactions.length > 0 ? { reactions } : {};
    })(),
    ...(() => {
      const stealItems = normalizeStealItems(record.stealItems);
      return stealItems.length > 0 ? { stealItems } : {};
    })(),
    ...(normalizeEnemyCollapseEffect(record.collapseEffect) ? { collapseEffect: normalizeEnemyCollapseEffect(record.collapseEffect) } : {}),
    ...(record.hideHp === true ? { hideHp: true } : {}),
    ...(record.role === "boss" ? { role: "boss" as const } : {}),
  };
}

/** 반격 목록. trigger 가 비었거나 skillId 가 문자열이 아닌 항목은 버린다. 빈 목록은 저장하지 않는다. */
function normalizeEnemyReactions(reactions: readonly Partial<EnemyReaction>[] | undefined): EnemyReaction[] {
  if (!Array.isArray(reactions)) return [];
  return reactions
    .filter((entry): entry is Partial<EnemyReaction> & { trigger: string; skillId: string } =>
      typeof entry?.trigger === "string" && entry.trigger.trim().length > 0 && typeof entry.skillId === "string")
    .map((entry) => ({
      trigger: entry.trigger.trim(),
      skillId: entry.skillId.trim(),
      chance: clampInteger(typeof entry.chance === "number" && Number.isFinite(entry.chance) ? entry.chance : 100, 0, 100),
    }));
}

/** 도트 숲 겹 배경. 옛 숲 레퍼런스 그림(generated-battle-reference-forest)은 2026-10-03 deprecated/ 로 옮겼다. */
export const DEFAULT_BATTLE_FIELD_BACKGROUND_ID = "battle-scenery-forest";

/**
 * «그 맵 그대로» 전투 배경 — 그림이 아니라 표지다. 맵 `battleBackground`(또는 트룹 배경)가 이 값이면 그 전투만 필드 화면을 찍어 배경으로 깐다
 * (프로젝트 전체 `system.battleBackdrop: "field"` 와 같은 그림, 맵 단위). 그 장소에 맞는 측면 배경 그림이 없을 때 다른 지형 그림 대신 쓴다.
 * 필드 화면을 못 찍는 자리(편집기 전투 시험)에서는 스킨의 빈 무대가 보인다.
 */
export const FIELD_BATTLE_BACKGROUND_ID = "battle-scenery-field";

/** Only rewrite panoramas that read as unusable battle fields (noise / pure black night). */
const SKY_PANORAMA_BATTLEBACK_IDS = new Set([
  "easyrpg-backdrop-night-sky1",
  "easyrpg-backdrop-night-sky2",
  "easyrpg-backdrop-dimension-rift",
  "easyrpg-backdrop-planet1",
  "easyrpg-backdrop-planet2",
  "easyrpg-backdrop-planet3",
]);

/** 적 그룹별 승리 띠 글자의 최대 길이. 띠는 화면 가운데 한 줄이라 길면 넘친다. */
export const TROOP_VICTORY_BANNER_MAX_LENGTH = 40;

/** 적 그룹의 victoryBanner 정규화 — 앞뒤 빈칸을 걷고, 비면 undefined(키 없음), 길면 자른다. */
export function normalizeTroopVictoryBanner(value: unknown): string | undefined {
  if (typeof value !== "string") return undefined;
  const trimmed = value.trim();
  return trimmed ? Array.from(trimmed).slice(0, TROOP_VICTORY_BANNER_MAX_LENGTH).join("") : undefined;
}

export function normalizeTroopRecord(record: Partial<TroopRecord> & Pick<TroopRecord, "id" | "name">): TroopRecord {
  const members = normalizeMembers(record.members, record.enemyIds);
  return {
    id: record.id,
    name: record.name,
    enemyIds: members.map((member) => member.enemyId),
    members,
    autoAlign: record.autoAlign ?? true,
    uncapturable: record.uncapturable === true,
    ...(record.trainerBattle === true ? { trainerBattle: true } : {}),
    ...(() => {
      const sprite = record.trainerSprite;
      const id = (value: unknown): string | undefined => typeof value === "string" && value.trim() ? value.trim() : undefined;
      const front = id(sprite?.front);
      if (!front) return {};
      const back = id(sprite?.back), throwSheet = id(sprite?.throw), backThrow = id(sprite?.backThrow);
      return { trainerSprite: { front, ...(back ? { back } : {}), ...(throwSheet ? { throw: throwSheet } : {}), ...(backThrow ? { backThrow } : {}) } };
    })(),
    previewBackgroundResourceId: normalizeBattleFieldBackgroundId(record.previewBackgroundResourceId),
    // 움직이는 전투 배경. 효과가 하나도 없으면 키를 만들지 않는다(옛 JSON 바이트 유지).
    ...(() => {
      const backdropAnimation = normalizeBattleBackdropAnimation(record.backdropAnimation);
      return backdropAnimation ? { backdropAnimation } : {};
    })(),
    ...(() => {
      const backdropLayers = normalizeBattleBackdropLayers(record.backdropLayers);
      return backdropLayers ? { backdropLayers } : {};
    })(),
    battleFlow: normalizeBattleFlow(record.battleFlow),
    activeSlots: normalizeOptionalPositiveInteger(record.activeSlots),
    ...(isTeamSwapCost(record.teamSwapCost) ? { teamSwapCost: record.teamSwapCost } : {}),
    battleEventPages: uniqueBattleEventPages(record.battleEventPages ?? []),
    // 전투 뒤 이벤트. 저작된 결과가 없으면 키를 만들지 않는다(옛 JSON 바이트 유지).
    ...(() => {
      const afterBattle = normalizeTroopAfterBattle(record.afterBattle);
      return afterBattle ? { afterBattle } : {};
    })(),
    // 전투 중 손님. 없으면 키를 만들지 않는다(옛 JSON 바이트 유지).
    ...(() => {
      const battleGuests = normalizeTroopBattleGuests(record.battleGuests);
      return battleGuests.length > 0 ? { battleGuests } : {};
    })(),
    // 결투 규칙. 하나도 켜지 않았으면 키를 만들지 않는다(옛 JSON 바이트 유지).
    ...(() => {
      const duel = normalizeTroopDuel(record.duel);
      return duel ? { duel } : {};
    })(),
    // 이 그룹만의 승리 띠 글자. 비면 키를 만들지 않는다(옛 JSON 바이트 유지).
    ...(() => {
      const victoryBanner = normalizeTroopVictoryBanner(record.victoryBanner);
      return victoryBanner ? { victoryBanner } : {};
    })(),
    // 포켓몬 트레이너 전술 AI / 가방 회복 / 에이스 공명 페이즈 / 핀치 BGM (없으면 키를 만들지 않아 옛 JSON 바이트 유지).
    ...(() => {
      const ext = record as Record<string, unknown>;
      const out: Record<string, unknown> = {};
      if (ext.aiTier === "wild" || ext.aiTier === "trainer" || ext.aiTier === "ace" || ext.aiTier === "boss") {
        out.aiTier = ext.aiTier;
      }
      if (Array.isArray(ext.trainerItems) && ext.trainerItems.length > 0) {
        out.trainerItems = ext.trainerItems;
      }
      if (ext.acePhase && typeof ext.acePhase === "object" && !Array.isArray(ext.acePhase)) {
        out.acePhase = ext.acePhase;
      }
      if (typeof ext.pinchBgmResourceId === "string" && ext.pinchBgmResourceId.trim()) {
        out.pinchBgmResourceId = ext.pinchBgmResourceId.trim();
      }
      return out;
    })(),
  };
}

function clampDuelPercent(value: unknown): number | undefined {
  if (typeof value !== "number" || !Number.isFinite(value)) return undefined;
  return Math.min(100, Math.max(1, Math.round(value)));
}

/** 결투 규칙. 퍼센트는 1~100 정수, 라운드 한도는 1 이상 정수, 불리언은 true 일 때만 남긴다. 비면 undefined. */
export function normalizeTroopDuel(value: unknown): TroopDuelRules | undefined {
  if (!value || typeof value !== "object" || Array.isArray(value)) return undefined;
  const raw = value as Partial<TroopDuelRules>;
  const yieldAtPercent = clampDuelPercent(raw.yieldAtPercent);
  const playerYieldAtPercent = clampDuelPercent(raw.playerYieldAtPercent);
  const roundLimit = typeof raw.roundLimit === "number" && Number.isFinite(raw.roundLimit) && raw.roundLimit >= 1 ? Math.floor(raw.roundLimit) : undefined;
  const duel: TroopDuelRules = {
    ...(yieldAtPercent !== undefined ? { yieldAtPercent } : {}),
    ...(playerYieldAtPercent !== undefined ? { playerYieldAtPercent } : {}),
    ...(raw.forfeit === true ? { forfeit: true } : {}),
    ...(roundLimit !== undefined ? { roundLimit } : {}),
    ...(raw.noItems === true ? { noItems: true } : {}),
  };
  return Object.keys(duel).length > 0 ? duel : undefined;
}

const GUEST_TACTICS = new Set(["attackAll", "healFirst", "conserveMp"]);

/** 전투 중 손님 목록. actorId 가 빈 항목·같은 배우 중복은 버린다. 조건은 배열이 아니면 빈 목록. */
export function normalizeTroopBattleGuests(value: unknown): TroopBattleGuest[] {
  if (!Array.isArray(value)) return [];
  const seen = new Set<string>();
  const out: TroopBattleGuest[] = [];
  for (const raw of value as Partial<TroopBattleGuest>[]) {
    const actorId = typeof raw?.actorId === "string" ? raw.actorId.trim() : "";
    if (!actorId || seen.has(actorId)) continue;
    seen.add(actorId);
    const message = typeof raw.message === "string" ? raw.message.trim() : "";
    out.push({
      actorId,
      conditions: Array.isArray(raw.conditions) ? raw.conditions.filter((condition) => condition && typeof condition === "object" && typeof condition.kind === "string") : [],
      ...(typeof raw.tactic === "string" && GUEST_TACTICS.has(raw.tactic) ? { tactic: raw.tactic } : {}),
      ...(message ? { message } : {}),
    });
  }
  return out;
}

/** Repair old length-based ID collisions deterministically. References keep targeting the first page. */
function uniqueBattleEventPages(pages: readonly BattleEventPageRecord[]): BattleEventPageRecord[] {
  const reserved = new Set(pages.map((page) => page.id));
  const seen = new Set<string>();
  return pages.map((page) => {
    if (!seen.has(page.id)) { seen.add(page.id); return page; }
    let suffix = 2;
    while (reserved.has(`${page.id}_${suffix}`)) suffix += 1;
    const id = `${page.id}_${suffix}`;
    reserved.add(id);
    seen.add(id);
    return { ...page, id };
  });
}

/** Rewrite sky-panorama "backdrops" to a real side-view field; leave custom/forest ids alone. */
export function normalizeBattleFieldBackgroundId(value: unknown): string | undefined {
  const id = cleanOptionalId(value);
  if (!id) return undefined;
  if (SKY_PANORAMA_BATTLEBACK_IDS.has(id)) return DEFAULT_BATTLE_FIELD_BACKGROUND_ID;
  // 옛 전투 배경(2026-10-03 deprecated/ 또는 전투에서 은퇴): 숲 레퍼런스는 도트 숲, 은퇴 스킨 배경과
  // EasyRPG 하늘 파노라마는 도트 풀밭 겹 배경 id 로 바꿔 저장한다. 포켓몬 전투는 이 id 를 줄무늬 바닥으로 본다.
  if (id === "generated-battle-reference-forest") return DEFAULT_BATTLE_FIELD_BACKGROUND_ID;
  if (/^easyrpg-backdrop-|^battle-skin-(?!pokemon-).*-backdrop$/.test(id)) return "battle-scenery-plains";
  return id;
}

function normalizeBattleFlow(value: BattleFlow | undefined): BattleFlow | undefined {
  if (value === "strict") return "strict";
  if (value === "gauge") return "gauge";
  return undefined;
}

function normalizeOptionalPositiveInteger(value: number | undefined): number | undefined {
  if (typeof value !== "number" || !Number.isFinite(value)) return undefined;
  return Math.max(1, Math.min(99, Math.trunc(value)));
}

function normalizeEnemyStats(stats: Partial<EnemyStats> | undefined): EnemyStats {
  return {
    maxHp: clampInteger(stats?.maxHp ?? 10, 1, 99999),
    maxMp: clampInteger(stats?.maxMp ?? 0, 0, 9999),
    attack: clampInteger(stats?.attack ?? 10, 1, 999),
    defense: clampInteger(stats?.defense ?? 10, 1, 999),
    mind: clampInteger(stats?.mind ?? 10, 1, 999),
    agility: clampInteger(stats?.agility ?? 10, 1, 999),
  };
}

function normalizeRewards(rewards: Partial<EnemyRewards> | undefined): EnemyRewards {
  return {
    exp: clampInteger(rewards?.exp ?? 0, 0, 9999999),
    gold: clampInteger(rewards?.gold ?? 0, 0, 999999),
    dropItemId: cleanOptionalId(rewards?.dropItemId),
    dropRatePercent: clampInteger(rewards?.dropRatePercent ?? 0, 0, 100),
    ...(typeof rewards?.tp === "number" && Number.isFinite(rewards.tp) && rewards.tp > 0 ? { tp: clampInteger(rewards.tp, 1, 999999) } : {}),
    ...(typeof rewards?.ap === "number" && Number.isFinite(rewards.ap) && rewards.ap > 0 ? { ap: clampInteger(rewards.ap, 1, 999999) } : {}),
    ...(Array.isArray(rewards?.drops) ? { drops: rewards.drops.slice(0, 64).filter(drop => drop && cleanOptionalId(drop.itemId)).map(drop => ({
      itemId: drop.itemId.trim(), ratePercent: clampInteger(drop.ratePercent ?? 100, 0, 100),
      quantity: clampInteger(drop.quantity ?? 1, 1, 99), condition: normalizeActionCondition(drop.condition),
    })) } : {}),
  };
}

function normalizeCritical(critical: Partial<EnemyCritical> | undefined): EnemyCritical {
  return {
    enabled: critical?.enabled ?? false,
    oneIn: clampInteger(critical?.oneIn ?? 30, 1, 999),
  };
}

function normalizeOptions(options: Partial<EnemyOptions> | undefined): EnemyOptions {
  return {
    normalAttacksMiss: options?.normalAttacksMiss ?? false,
  };
}

function normalizeEnemyActions(actions: readonly Partial<EnemyActionPattern>[] | undefined, legacy: readonly string[] = []): EnemyActionPattern[] {
  const source = actions ?? legacy.map((skillId) => defaultEnemyAction(skillId));
  return source
    // skillId "" is a basic (normal) attack; keep it. Only drop missing/non-string skillId.
    .filter((action): action is Partial<EnemyActionPattern> & { skillId: string } => typeof action.skillId === "string")
    .map((action) => ({
      skillId: action.skillId,
      priority: clampInteger(action.priority ?? 50, 1, 100),
      condition: normalizeActionCondition(action.condition),
      switchOnAfterAction: normalizeActionSwitchEffect(action.switchOnAfterAction),
      switchOffAfterAction: normalizeActionSwitchEffect(action.switchOffAfterAction),
      ...(action.moveTo && Number.isFinite(action.moveTo.x) && Number.isFinite(action.moveTo.y)
        ? { moveTo: { x: clampInteger(action.moveTo.x, 0, 320), y: clampInteger(action.moveTo.y, 0, 240) } }
        : {}),
      ...(typeof action.requiresPart === "string" && action.requiresPart.trim() ? { requiresPart: action.requiresPart.trim().slice(0, 32) } : {}),
    }));
}

function defaultEnemyAction(skillId: string): Partial<EnemyActionPattern> {
  return {
    skillId,
    priority: 50,
    condition: { kind: "always" },
    switchOnAfterAction: { enabled: false },
    switchOffAfterAction: { enabled: false },
  };
}

export function normalizeActionCondition(condition: EnemyActionCondition | undefined): EnemyActionCondition {
  if (condition?.kind === "hp" || condition?.kind === "mp") {
    const minPercent = clampInteger(condition.minPercent ?? 0, 0, 100);
    return { kind: condition.kind, minPercent, maxPercent: Math.max(minPercent, clampInteger(condition.maxPercent ?? 100, 0, 100)) };
  }
  if (condition?.kind === "switch") return { kind: "switch", switchId: cleanOptionalId(condition.switchId) ?? "", value: condition.value !== false };
  if (condition?.kind === "status") return { kind: "status", stateId: cleanOptionalId(condition.stateId) ?? "", present: condition.present !== false };
  if (condition?.kind === "allies") {
    const min = clampInteger(condition.min ?? 0, 0, 99);
    return { kind: "allies", min, max: Math.max(min, clampInteger(condition.max ?? 99, 0, 99)) };
  }
  if (condition?.kind === "turn") {
    return { kind: "turn", start: clampInteger(condition.start, 1, 999), interval: clampInteger(condition.interval, 1, 999) };
  }
  return { kind: "always" };
}

function normalizeActionSwitchEffect(effect: Partial<EnemyActionSwitchEffect> | undefined): EnemyActionSwitchEffect {
  return {
    enabled: effect?.enabled ?? false,
    switchId: cleanOptionalId(effect?.switchId),
  };
}

function normalizeMembers(members: readonly Partial<TroopMemberRecord>[] | undefined, legacy: readonly string[] = []): TroopMemberRecord[] {
  const source = members ?? legacy.map((enemyId, index) => ({ enemyId, x: 104 + index * 56, y: 96 }));
  return source
    .filter((member): member is TroopMemberRecord => typeof member.enemyId === "string" && member.enemyId.length > 0)
    .map((member) => ({
      enemyId: member.enemyId,
      x: clampInteger(member.x ?? 160, 0, 320),
      y: clampInteger(member.y ?? 120, 0, 240),
      hidden: member.hidden ?? false,
      ...(typeof member.partOf === "number" && Number.isInteger(member.partOf) && member.partOf >= 0 && member.partOf < 64 ? { partOf: member.partOf } : {}),
      ...(typeof member.partTag === "string" && member.partTag.trim() ? { partTag: member.partTag.trim().slice(0, 32) } : {}),
    }));
}

function normalizeRates(rates: Record<string, unknown> | undefined): Record<string, "A" | "B" | "C" | "D" | "E"> {
  const normalized: Record<string, "A" | "B" | "C" | "D" | "E"> = {};
  for (const [id, grade] of Object.entries(rates ?? {})) normalized[id] = isRateGrade(grade) ? grade : "C";
  return normalized;
}

function defaultElementRates(overrides: Record<string, unknown> | undefined): Record<string, "A" | "B" | "C" | "D" | "E"> {
  const rates: Record<string, "A" | "B" | "C" | "D" | "E"> = {};
  for (const element of DEFAULT_ELEMENT_RATE_LABELS) rates[element.id] = "C";
  return { ...rates, ...normalizeRates(overrides) };
}

function isRateGrade(value: unknown): value is "A" | "B" | "C" | "D" | "E" {
  return value === "A" || value === "B" || value === "C" || value === "D" || value === "E";
}

function cleanOptionalId(value: unknown): string | undefined {
  // 빈 그래픽은 항상 실수라 재보완한다. 의도적으로 숨기는 경로는 transparent:true 이다.
  if (typeof value !== "string") return undefined;
  const trimmed = value.trim();
  return trimmed.length > 0 ? trimmed : undefined;
}

function clampInteger(value: number, min: number, max: number): number {
  if (!Number.isFinite(value)) return min;
  return Math.min(max, Math.max(min, Math.trunc(value)));
}
