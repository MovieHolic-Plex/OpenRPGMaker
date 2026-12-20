// Declarative Pokemon-style Field Skills / HM Obstacles system.
//
// Supports all 4 classic overworld HM obstacle interactions:
//   - "cut":       Slice thin trees/thorns blocking paths
//   - "rockSmash": Shatter cracked boulders blocking caves/routes
//   - "strength":  Push heavy boulders onto target pit slots to flip switches
//   - "surf":      Ride across water tiles with splash effects
//
// Produces BOTH standard OpenRPGMaker `Command[]` / `GameEvent` definitions
// (usable directly in map builders & event editors) AND structured metadata
// consumed by `src/player/playSceneFieldHm.ts` for GBA monster cut-in banners,
// SFX playback (`hm-cut`, `hm-rock-smash`, `hm-surf`), particle bursts, boulder
// pit-slot snap triggers, and surf state toggles.

import { monsterSfxResourceId, type MonsterSfxCue } from "@/assets/monsterSfxAssets";
import { monsterBattlePartyOf, monsterDisplayName, monsterSkillIds, monsterSpeciesById } from "@/project/monsterCollection";
import { monsterCampaign } from "@/project/monsterJournal";
import type { PlaySession } from "@/project/session";
import type {
  Command,
  Condition,
  EventPageGraphic,
  GameEvent,
  Project,
  SelfSwitchKey,
} from "@/project/types";

export type FieldObstacleKind = "cut" | "rockSmash" | "strength" | "surf";

/** Serializable session switch tracking active Surf traversal state. */
export const HM_SURFING_SWITCH_ID = "__oprn_hm_surfing";

export interface FieldObstacleSpec {
  readonly kind: FieldObstacleKind;
  readonly label: string;
  readonly moveLabel: string;
  readonly sfxCue: MonsterSfxCue;
  readonly accentColor: string;
  readonly defaultSkillKeywords: readonly string[];
  readonly defaultElementTypes: readonly string[];
  readonly promptText: string;
  readonly successText: string;
  readonly lockedText: string;
}

export const FIELD_OBSTACLE_DEFAULTS: Readonly<Record<FieldObstacleKind, FieldObstacleSpec>> = {
  cut: {
    kind: "cut",
    label: "풀베기 나무",
    moveLabel: "풀베기",
    sfxCue: "hm-cut",
    accentColor: "#38c172",
    defaultSkillKeywords: ["cut", "slash", "leaf", "풀베기", "베기", "잎날리기", "할퀴기"],
    defaultElementTypes: ["grass", "bug", "steel", "normal"],
    promptText: "베어낼 수 있을 것 같은 가느다란 나무다. 풀베기를 사용할까?",
    successText: "풀베기로 장애물을 말끔히 베어냈다!",
    lockedText: "가느다란 나무가 길을 막고 있다. 풀베기 기술이나 배지가 필요해 보인다.",
  },
  rockSmash: {
    kind: "rockSmash",
    label: "균열 바위",
    moveLabel: "바위깨기",
    sfxCue: "hm-rock-smash",
    accentColor: "#d97724",
    defaultSkillKeywords: ["rock_smash", "rocksmash", "smash", "punch", "바위깨기", "깨기", "격투", "돌팔매"],
    defaultElementTypes: ["fighting", "rock", "ground", "steel"],
    promptText: "금이 가 있는 바위다. 바위깨기로 부술까?",
    successText: "바위깨기로 바위를 산산조각 냈다!",
    lockedText: "단단하지만 금이 간 바위다. 바위깨기 기술이나 배지가 필요해 보인다.",
  },
  strength: {
    kind: "strength",
    label: "무거운 바위",
    moveLabel: "괴력",
    sfxCue: "hm-rock-smash",
    accentColor: "#8c7a6b",
    defaultSkillKeywords: ["strength", "push", "quake", "괴력", "밀기", "지진"],
    defaultElementTypes: ["fighting", "rock", "ground", "normal"],
    promptText: "아주 무거운 바위다. 괴력을 사용하면 밀 수 있을 것 같다!",
    successText: "괴력이 발동했다! 바위를 밀어 움직일 수 있다.",
    lockedText: "꿈쩍도 하지 않는 커다란 바위다. 괴력 기술이나 배지가 필요하다.",
  },
  surf: {
    kind: "surf",
    label: "잔잔한 수면",
    moveLabel: "파도타기",
    sfxCue: "hm-surf",
    accentColor: "#2d9cdb",
    defaultSkillKeywords: ["surf", "splash", "wave", "hydro", "파도타기", "물장구", "파도"],
    defaultElementTypes: ["water", "ice"],
    promptText: "깊고 푸른 수면이 펼쳐져 있다. 파도타기를 사용할까?",
    successText: "파도타기로 물 위를 힘차게 나아간다!",
    lockedText: "깊은 물이라 건널 수 없다. 파도타기 기술이나 배지가 필요해 보인다.",
  },
};

export interface FieldObstaclePitTarget {
  readonly x: number;
  readonly y: number;
  readonly switchId: string;
  readonly selfSwitch?: SelfSwitchKey;
}

export interface FieldObstacleOptions {
  /** Required badge/progression switch ID (e.g. `"sw_badge_1"`). */
  readonly requiredSwitchId?: string;
  /** Minimum number of gym badges required. */
  readonly requiredBadgeCount?: number;
  /** Specific skill IDs that satisfy this HM check (any match passes). */
  readonly requiredSkillIds?: readonly string[];
  /** Monster species element types that satisfy this HM check (any match passes). */
  readonly requiredElementTypes?: readonly string[];
  /**
   * When true, EITHER the required switch/badge OR a capable party monster satisfies the check.
   * When false (default when both switch and skill/type are provided), badge/switch must be unlocked
   * AND party must have a capable monster (or if only one requirement is provided, that one suffices).
   */
  readonly allowEitherRequirement?: boolean;
  /** Target global switch flipped ON when cut/rockSmash clears the obstacle (or surf toggles). */
  readonly targetSwitchId?: string;
  /** Event self-switch flipped ON when cleared (`cut` / `rockSmash` default to `"A"`). */
  readonly targetSelfSwitch?: SelfSwitchKey;
  /** Pit-slot snap target for `strength` boulders. */
  readonly pitTarget?: FieldObstaclePitTarget;
  /** Custom dialogue copy overrides. */
  readonly promptText?: string;
  readonly successText?: string;
  readonly lockedText?: string;
  readonly moveLabel?: string;
  /** Optional fallback monster display name if party has no monster instances yet. */
  readonly fallbackMonsterName?: string;
  /** Skip confirmation choice prompt and activate immediately on action. */
  readonly autoActivate?: boolean;
}

export interface FieldObstacleEventOptions extends FieldObstacleOptions {
  readonly name?: string;
  readonly graphic?: EventPageGraphic;
  readonly clearedGraphic?: EventPageGraphic;
}

export interface FieldSkillCheckResult {
  readonly ok: boolean;
  readonly reason?: "badge" | "skill";
  readonly performerName?: string;
  readonly performerSpeciesId?: string;
  readonly performerSpriteResourceId?: string;
  readonly moveName: string;
}

export interface ParsedFieldObstacleMeta {
  readonly kind: FieldObstacleKind;
  readonly requiredSwitchId?: string;
  readonly targetSwitchId?: string;
  readonly pitX?: number;
  readonly pitY?: number;
  readonly pitSwitchId?: string;
}

/** Encode lightweight HM metadata into an event name token (`[hm:cut ...]`) for zero-schema runtime detection. */
export function encodeFieldObstacleTag(kind: FieldObstacleKind, opts: FieldObstacleOptions = {}): string {
  const parts: string[] = [kind];
  if (opts.requiredSwitchId) parts.push(`req=${opts.requiredSwitchId}`);
  if (opts.targetSwitchId) parts.push(`sw=${opts.targetSwitchId}`);
  if (opts.pitTarget) {
    parts.push(`pit=${Math.trunc(opts.pitTarget.x)},${Math.trunc(opts.pitTarget.y)}`);
    parts.push(`pitsw=${opts.pitTarget.switchId}`);
  }
  return `[hm:${parts.join(";")}]`;
}

const HM_TAG_RE = /\[hm:([^\]]+)\]/i;

/** Parse `[hm:...]` metadata from an event's name or id, returning null for ordinary events. */
export function parseFieldObstacleMeta(
  event: { readonly name?: string; readonly id?: string } | undefined,
): ParsedFieldObstacleMeta | null {
  if (!event) return null;
  const source = event.name ?? "";
  const match = HM_TAG_RE.exec(source);
  if (!match?.[1]) return null;
  const tokens = match[1].split(";").map((t) => t.trim()).filter(Boolean);
  const rawKind = tokens[0];
  if (rawKind !== "cut" && rawKind !== "rockSmash" && rawKind !== "strength" && rawKind !== "surf") {
    return null;
  }
  let requiredSwitchId: string | undefined;
  let targetSwitchId: string | undefined;
  let pitX: number | undefined;
  let pitY: number | undefined;
  let pitSwitchId: string | undefined;
  for (let i = 1; i < tokens.length; i += 1) {
    const token = tokens[i]!;
    if (token.startsWith("req=")) requiredSwitchId = token.slice(4);
    else if (token.startsWith("sw=")) targetSwitchId = token.slice(3);
    else if (token.startsWith("pitsw=")) pitSwitchId = token.slice(6);
    else if (token.startsWith("pit=")) {
      const [xs, ys] = token.slice(4).split(",");
      const x = Number(xs);
      const y = Number(ys);
      if (Number.isFinite(x) && Number.isFinite(y)) {
        pitX = Math.trunc(x);
        pitY = Math.trunc(y);
      }
    }
  }
  return {
    kind: rawKind,
    ...(requiredSwitchId ? { requiredSwitchId } : {}),
    ...(targetSwitchId ? { targetSwitchId } : {}),
    ...(pitX !== undefined && pitY !== undefined ? { pitX, pitY } : {}),
    ...(pitSwitchId ? { pitSwitchId } : {}),
  };
}

function countEarnedBadges(project: Project, session: PlaySession): number {
  const campaign = monsterCampaign(project);
  if (campaign?.badges?.length) {
    return campaign.badges.filter((badge) => Boolean(session.switches[badge.switchId])).length;
  }
  let count = 0;
  for (const [key, val] of Object.entries(session.switches)) {
    if (val && /(?:^mx_badge_|^sw_badge_|badge_\d+)/i.test(key)) count += 1;
  }
  return count;
}

/**
 * Evaluate whether the current party/session satisfies the badge/switch AND/OR
 * monster move/type capability required for a field HM obstacle.
 */
export function checkPartyFieldSkillCapability(
  project: Project,
  session: PlaySession,
  kind: FieldObstacleKind,
  opts: FieldObstacleOptions = {},
): FieldSkillCheckResult {
  const spec = FIELD_OBSTACLE_DEFAULTS[kind];
  const moveName = opts.moveLabel ?? spec.moveLabel;

  const hasSwitchGate = Boolean(opts.requiredSwitchId);
  const hasBadgeGate = (opts.requiredBadgeCount ?? 0) > 0;
  const switchPassed = !hasSwitchGate || Boolean(session.switches[opts.requiredSwitchId!]);
  const badgePassed = !hasBadgeGate || countEarnedBadges(project, session) >= (opts.requiredBadgeCount ?? 0);
  const gatePassed = switchPassed && badgePassed;

  const targetSkills = new Set((opts.requiredSkillIds ?? []).map((id) => id.toLowerCase()));
  const targetTypes = new Set(
    (opts.requiredElementTypes ?? spec.defaultElementTypes).map((t) => t.toLowerCase()),
  );
  const keywords = spec.defaultSkillKeywords;

  const { party } = monsterBattlePartyOf(project, session);
  let matchedMonster:
    | { name: string; speciesId: string; spriteResourceId?: string }
    | undefined;

  for (const instance of party) {
    if ((instance.currentHp ?? 1) <= 0) continue;
    const species = monsterSpeciesById(project, instance.speciesId);
    const knownSkillIds = monsterSkillIds(project, instance);

    // 1. Explicit required skill ID match
    const hasExplicitSkill = targetSkills.size > 0 && knownSkillIds.some((id) => targetSkills.has(id.toLowerCase()));
    // 2. Skill ID / name keyword match (e.g. "cut", "바위깨기", "surf")
    const hasKeywordSkill = knownSkillIds.some((skillId) => {
      const skill = project.database.skills.find((s) => s.id === skillId);
      const hay = `${skillId} ${skill?.name ?? ""}`.toLowerCase();
      return keywords.some((kw) => hay.includes(kw));
    });
    // 3. Species element type capability match (e.g. Water monster for Surf, Grass/Bug for Cut)
    const speciesTypes = (species?.types ?? []).map((t) => t.toLowerCase());
    const hasElementType = speciesTypes.some((t) => targetTypes.has(t));

    if (hasExplicitSkill || hasKeywordSkill || (targetSkills.size === 0 && hasElementType)) {
      matchedMonster = {
        name: monsterDisplayName(project, instance),
        speciesId: instance.speciesId,
        spriteResourceId: species?.graphic.monsterResourceId,
      };
      break;
    }
  }

  // Fallback performer for badge/switch-only or actor-party games
  const leadInstance = party.find((m) => (m.currentHp ?? 1) > 0) ?? party[0];
  const leadSpecies = leadInstance ? monsterSpeciesById(project, leadInstance.speciesId) : undefined;
  const fallbackPerformerName =
    leadInstance
      ? monsterDisplayName(project, leadInstance)
      : opts.fallbackMonsterName ?? project.database.actors.find((a) => a.id === session.partyActorIds[0])?.name ?? "파트너";

  const hasGate = hasSwitchGate || hasBadgeGate;
  if (opts.allowEitherRequirement && hasGate) {
    if (gatePassed || matchedMonster) {
      return {
        ok: true,
        performerName: matchedMonster?.name ?? fallbackPerformerName,
        performerSpeciesId: matchedMonster?.speciesId ?? leadInstance?.speciesId,
        performerSpriteResourceId: matchedMonster?.spriteResourceId ?? leadSpecies?.graphic.monsterResourceId,
        moveName,
      };
    }
    return { ok: false, reason: "badge", moveName };
  }

  if (!gatePassed) {
    return { ok: false, reason: "badge", moveName };
  }

  // If explicit skills or party monsters exist, verify skill/type capability;
  // if only a badge/switch gate was specified and the party has no monsters yet, the gate suffices.
  if (party.length > 0 && !matchedMonster) {
    return { ok: false, reason: "skill", moveName };
  }
  if (targetSkills.size > 0 && !matchedMonster) {
    return { ok: false, reason: "skill", moveName };
  }

  return {
    ok: true,
    performerName: matchedMonster?.name ?? fallbackPerformerName,
    performerSpeciesId: matchedMonster?.speciesId ?? leadInstance?.speciesId,
    performerSpriteResourceId: matchedMonster?.spriteResourceId ?? leadSpecies?.graphic.monsterResourceId,
    moveName,
  };
}

function buildCapabilityCondition(kind: FieldObstacleKind, opts: FieldObstacleOptions): Condition | null {
  const gateConditions: Condition[] = [];
  if (opts.requiredSwitchId) {
    gateConditions.push({ kind: "switch", switchId: opts.requiredSwitchId, value: true });
  }
  if ((opts.requiredBadgeCount ?? 0) > 0) {
    gateConditions.push({ kind: "badgeCount", op: ">=", value: opts.requiredBadgeCount! });
  }
  const skillConditions: Condition[] = (opts.requiredSkillIds ?? []).map((skillId) => ({
    kind: "partyKnowsSkill",
    skillId,
    present: true,
  }));

  const gateCond: Condition | null =
    gateConditions.length === 0
      ? null
      : gateConditions.length === 1
        ? gateConditions[0]!
        : { kind: "all", conditions: gateConditions };
  const skillCond: Condition | null =
    skillConditions.length === 0
      ? null
      : skillConditions.length === 1
        ? skillConditions[0]!
        : { kind: "any", conditions: skillConditions };

  if (gateCond && skillCond) {
    return opts.allowEitherRequirement
      ? { kind: "any", conditions: [gateCond, skillCond] }
      : { kind: "all", conditions: [gateCond, skillCond] };
  }
  if (gateCond) return gateCond;
  if (skillCond) return skillCond;
  // Surf with no explicit gate requires surf switch or is open via runtime check
  void kind;
  return null;
}

/**
 * Build standard OpenRPGMaker `Command[]` for a Pokemon HM field obstacle.
 * Generates badge/skill conditional branches, confirmation choice, monster SFX,
 * impact/shake feedback, and target switch / self-switch updates.
 */
export function buildFieldObstacleCommands(
  kind: FieldObstacleKind,
  opts: FieldObstacleOptions = {},
): Command[] {
  const spec = FIELD_OBSTACLE_DEFAULTS[kind];
  const promptText = opts.promptText ?? spec.promptText;
  const successText = opts.successText ?? spec.successText;
  const lockedText = opts.lockedText ?? spec.lockedText;
  const sfxResourceId = monsterSfxResourceId(spec.sfxCue);

  const executeCommands: Command[] = [
    { kind: "playAudio", resourceId: sfxResourceId, loop: false, channel: "se" },
  ];

  if (kind === "cut") {
    executeCommands.push(
      { kind: "impactFrame", preset: "hit", hitstopMs: 50, flashColor: "white", shakeIntensity: 2, durationMs: 140, wait: false },
      { kind: "floatingText", text: `${opts.moveLabel ?? spec.moveLabel}!`, target: "player", tone: "heal", durationMs: 750, wait: false },
    );
    if (opts.targetSwitchId) executeCommands.push({ kind: "setSwitch", switchId: opts.targetSwitchId, value: true });
    executeCommands.push({ kind: "setSelfSwitch", key: opts.targetSelfSwitch ?? "A", value: true });
    executeCommands.push({ kind: "text", body: successText });
  } else if (kind === "rockSmash") {
    executeCommands.push(
      { kind: "impactFrame", preset: "collapse", hitstopMs: 70, flashColor: "yellow", shakeIntensity: 5, durationMs: 180, wait: false },
      { kind: "floatingText", text: `${opts.moveLabel ?? spec.moveLabel}!`, target: "player", tone: "damage", durationMs: 750, wait: false },
    );
    if (opts.targetSwitchId) executeCommands.push({ kind: "setSwitch", switchId: opts.targetSwitchId, value: true });
    executeCommands.push({ kind: "setSelfSwitch", key: opts.targetSelfSwitch ?? "A", value: true });
    executeCommands.push({ kind: "text", body: successText });
  } else if (kind === "strength") {
    executeCommands.push(
      { kind: "impactFrame", preset: "roar", hitstopMs: 45, flashColor: "yellow", shakeIntensity: 3, durationMs: 120, wait: false },
      {
        kind: "pushPullObject",
        mode: "push",
        direction: "fromPlayer",
        steps: 1,
        passabilityCheck: true,
        ...(opts.pitTarget
          ? {
              goalX: opts.pitTarget.x,
              goalY: opts.pitTarget.y,
              goalSwitchId: opts.pitTarget.switchId,
            }
          : {}),
        ...(opts.targetSwitchId ? { successSwitchId: opts.targetSwitchId } : {}),
        wait: true,
      },
    );
    executeCommands.push({ kind: "text", body: successText });
  } else if (kind === "surf") {
    executeCommands.push(
      { kind: "setSwitch", switchId: opts.targetSwitchId ?? HM_SURFING_SWITCH_ID, value: true },
      { kind: "floatingText", text: `${opts.moveLabel ?? spec.moveLabel}!`, target: "player", tone: "info", durationMs: 800, wait: false },
      { kind: "text", body: successText },
    );
  }

  const actionBlock: Command[] = opts.autoActivate
    ? executeCommands
    : [
        {
          kind: "choices",
          prompt: promptText,
          cancelBehavior: "choice2",
          options: [
            { text: `${opts.moveLabel ?? spec.moveLabel} 사용`, branch: executeCommands },
            { text: "그만둔다", branch: [] },
          ],
        },
      ];

  const condition = buildCapabilityCondition(kind, opts);
  if (!condition) return actionBlock;

  return [
    {
      kind: "fork",
      condition,
      then: actionBlock,
      else: [{ kind: "text", body: lockedText }],
    },
  ];
}

/**
 * Create a complete, map-ready `GameEvent` for a Pokemon HM field obstacle.
 * - `cut` / `rockSmash`: 2-page event (Page 1 solid obstacle, Page 2 cleared when self-switch / switch is ON).
 * - `strength`: pushable boulder event leveraging `interaction: { kind: "pushable" }` + `[hm:strength;...]` pit-slot metadata.
 * - `surf`: shore-edge action event toggling Surf traversal.
 */
export function createFieldObstacleEvent(
  id: string,
  x: number,
  y: number,
  kind: FieldObstacleKind,
  opts: FieldObstacleEventOptions = {},
): GameEvent {
  const spec = FIELD_OBSTACLE_DEFAULTS[kind];
  const tag = encodeFieldObstacleTag(kind, opts);
  const displayName = `${opts.name ?? spec.label} ${tag}`;
  const defaultGraphic: EventPageGraphic = opts.graphic ?? { transparent: false };
  const commands = buildFieldObstacleCommands(kind, opts);
  const selfSwitchKey: SelfSwitchKey = opts.targetSelfSwitch ?? "A";

  const activePage = {
    id: `${id}_active`,
    name: spec.label,
    conditions: [] as Condition[],
    graphic: defaultGraphic,
    trigger: { kind: "action" as const },
    priority: kind === "surf" ? ("below" as const) : ("same" as const),
    overlapForbidden: kind !== "surf",
    ...(kind === "strength"
      ? {
          interaction: {
            kind: "pushable" as const,
            sound: monsterSfxResourceId("hm-rock-smash"),
          },
        }
      : {}),
    movement: { type: "fixed" as const, speed: 3, frequency: 3 },
    commands,
  };

  if (kind === "cut" || kind === "rockSmash") {
    const clearedConditions: Condition[] = opts.targetSwitchId
      ? [{ kind: "any", conditions: [{ kind: "selfSwitch", key: selfSwitchKey, value: true }, { kind: "switch", switchId: opts.targetSwitchId, value: true }] }]
      : [{ kind: "selfSwitch", key: selfSwitchKey, value: true }];
    return {
      id,
      name: displayName,
      x: Math.trunc(x),
      y: Math.trunc(y),
      trigger: { kind: "action" },
      commands,
      pages: [
        activePage,
        {
          id: `${id}_cleared`,
          name: `${spec.label} (제거됨)`,
          conditions: clearedConditions,
          graphic: opts.clearedGraphic ?? { transparent: true },
          trigger: { kind: "action" },
          priority: "below",
          overlapForbidden: false,
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [],
        },
      ],
    };
  }

  return {
    id,
    name: displayName,
    x: Math.trunc(x),
    y: Math.trunc(y),
    trigger: { kind: "action" },
    commands,
    pages: [activePage],
  };
}
