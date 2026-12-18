// project/actionCombat.ts
// 실시간 액션 전투 옵트인 패키지의 스키마 정규화 + 런타임 설정 해석.
// timeSystem/monsterCollection과 같은 패턴: 생략 시 레거시(턴제 라우팅) 유지.

import { isEnemyAttackShape } from "@/battle/action/areaPattern";
import { normalizePhaseThresholds } from "@/battle/action/bossPhase";
import {
  DEFAULT_ESTUS_DRINK_MS,
  DEFAULT_ESTUS_HEAL_PERCENT,
  DEFAULT_ESTUS_MAX_CHARGES,
  SOULSLIKE_STAMINA_REGEN_DELAY_MS,
} from "@/battle/action/commitment";
import { MAX_ENEMY_KIT_EXTRA_ATTACKS } from "@/battle/action/enemyKit";
import { DEFAULT_GUARD_STABILITY, GUARD_MAX_DAMAGE_REDUCTION_PERCENT } from "@/battle/action/guard";
import { isActionWeaponArchetype } from "@/battle/action/weaponArchetypes";
import { normalizeChargeTiers } from "@/battle/battleInputSequence";

import type {
  ActionCombatHudConfig,
  ActionCombatRuleset,
  ActionFeelPresetId,
  ActionSkillProfile,
  ActionTelegraphStyle,
  ActionWeaponProfile,
  EnemyActionAttack,
  EnemyActionProfile,
  EnemyRecord,
  GameMap,
  Project,
  SystemActionCombat,
} from "@/project/types";

export const DEFAULT_PLAYER_IFRAMES_MS = 800;
export const DEFAULT_SWING_COOLDOWN_MS = 350;
export const DEFAULT_SWING_RANGE = 1;
export const DEFAULT_DODGE_STAMINA_COST = 25;
export const DEFAULT_DODGE_IFRAMES_MS = 300;
export const DEFAULT_SOULSLIKE_DODGE_IFRAMES_MS = 220;
export const DEFAULT_SOULSLIKE_DODGE_RECOVERY_MS = 190;
export const DEFAULT_GUARD_DAMAGE_REDUCTION_PERCENT = 50;
export const DEFAULT_GUARD_STAMINA_DRAIN_PER_SEC = 20;
export const DEFAULT_HITSTOP_MS = 70;
export const DEFAULT_HURT_HITSTOP_MS = 110;
export const DEFAULT_CAMERA_SHAKE_PERCENT = 100;
export const DEFAULT_PARRY_WINDOW_MS = 145;
export const DEFAULT_COUNTER_MULTIPLIER = 1.35;
export const DEFAULT_KNOCKBACK_SCALE = 1;
export const DEFAULT_STAMINA_REGEN_PER_SEC = 20;
export const DEFAULT_SWING_STAMINA_COST = 10;

export function isActionCombatRuleset(value: unknown): value is ActionCombatRuleset {
  return value === "arcade" || value === "soulslike";
}

export function isActionTelegraphStyle(value: unknown): value is ActionTelegraphStyle {
  return value === "floor" || value === "spriteTell";
}

export function applyActionRuleset(
  base: Partial<SystemActionCombat> | undefined,
  ruleset: ActionCombatRuleset,
): SystemActionCombat {
  if (ruleset === "soulslike") {
    return normalizeActionCombatConfig({
      ...(base ?? {}),
      enabled: true,
      ruleset: "soulslike",
      feelPreset: "heavy",
      playerIframesMs: 420,
      swingCooldownMs: 420,
      dodgeIframesMs: DEFAULT_SOULSLIKE_DODGE_IFRAMES_MS,
      dodgeRecoveryMs: DEFAULT_SOULSLIKE_DODGE_RECOVERY_MS,
      dodgeStaminaCost: 26,
      staminaRegenDelayMs: SOULSLIKE_STAMINA_REGEN_DELAY_MS,
      staminaRegenPerSec: 22,
      swingStaminaCost: 16,
      guardDamageReductionPercent: 80,
      guardStaminaDrainPerSec: 10,
      guardStability: DEFAULT_GUARD_STABILITY,
      parryWindowMs: 130,
      counterMultiplier: 1.9,
      hitstopMs: 95,
      hurtHitstopMs: 135,
      cameraShakePercent: 130,
      estusMaxCharges: DEFAULT_ESTUS_MAX_CHARGES,
      estusHealPercent: DEFAULT_ESTUS_HEAL_PERCENT,
      estusDrinkMs: DEFAULT_ESTUS_DRINK_MS,
      noCombatPause: true,
      telegraphStyle: "spriteTell",
      bonfireRespawn: true,
      hud: { ...(base?.hud ?? {}), hearts: true, stamina: true, enemyHpBars: base?.hud?.enemyHpBars ?? "damaged" },
    })!;
  }
  const copy: Partial<SystemActionCombat> = { ...(base ?? {}), enabled: true };
  delete copy.ruleset;
  delete copy.dodgeRecoveryMs;
  delete copy.staminaRegenDelayMs;
  delete copy.guardStability;
  delete copy.estusMaxCharges;
  delete copy.estusHealPercent;
  delete copy.estusDrinkMs;
  delete copy.noCombatPause;
  delete copy.telegraphStyle;
  delete copy.bonfireRespawn;
  return applyActionFeelPreset(copy, "standard");
}

export interface ActionFeelPresetValues {
  readonly label: string;
  readonly summary: string;
  readonly swingCooldownMs: number;
  readonly dodgeIframesMs: number;
  readonly dodgeStaminaCost: number;
  readonly hitstopMs: number;
  readonly hurtHitstopMs: number;
  readonly cameraShakePercent: number;
  readonly parryWindowMs: number;
  readonly counterMultiplier: number;
  readonly knockbackScale: number;
  readonly staminaRegenPerSec: number;
  readonly swingStaminaCost: number;
}

export const ACTION_FEEL_PRESETS: Readonly<Record<Exclude<ActionFeelPresetId, "custom">, ActionFeelPresetValues>> = {
  arcade: {
    label: "경쾌 · 고속 연타",
    summary: "빠른 연타·넉넉한 패링 허용창·높은 스태미나 회복",
    swingCooldownMs: 250,
    dodgeIframesMs: 360,
    dodgeStaminaCost: 18,
    hitstopMs: 35,
    hurtHitstopMs: 75,
    cameraShakePercent: 75,
    parryWindowMs: 210,
    counterMultiplier: 1.5,
    knockbackScale: 0.85,
    staminaRegenPerSec: 32,
    swingStaminaCost: 6,
  },
  standard: {
    label: "표준 · 공수 균형",
    summary: "공수 균형이 잡힌 기본 실시간 액션 감각",
    swingCooldownMs: DEFAULT_SWING_COOLDOWN_MS,
    dodgeIframesMs: DEFAULT_DODGE_IFRAMES_MS,
    dodgeStaminaCost: DEFAULT_DODGE_STAMINA_COST,
    hitstopMs: DEFAULT_HITSTOP_MS,
    hurtHitstopMs: DEFAULT_HURT_HITSTOP_MS,
    cameraShakePercent: DEFAULT_CAMERA_SHAKE_PERCENT,
    parryWindowMs: DEFAULT_PARRY_WINDOW_MS,
    counterMultiplier: DEFAULT_COUNTER_MULTIPLIER,
    knockbackScale: DEFAULT_KNOCKBACK_SCALE,
    staminaRegenPerSec: DEFAULT_STAMINA_REGEN_PER_SEC,
    swingStaminaCost: DEFAULT_SWING_STAMINA_COST,
  },
  heavy: {
    label: "묵직 · 중량 타격",
    summary: "강한 역경직·화면 진동·정교한 패링과 고배율 카운터",
    swingCooldownMs: 460,
    dodgeIframesMs: 260,
    dodgeStaminaCost: 30,
    hitstopMs: 120,
    hurtHitstopMs: 150,
    cameraShakePercent: 155,
    parryWindowMs: 120,
    counterMultiplier: 1.9,
    knockbackScale: 1.45,
    staminaRegenPerSec: 15,
    swingStaminaCost: 15,
  },
};

export function isActionFeelPresetId(value: unknown): value is ActionFeelPresetId {
  return value === "arcade" || value === "standard" || value === "heavy" || value === "custom";
}

export function applyActionFeelPreset(
  base: Partial<SystemActionCombat> | undefined,
  presetId: Exclude<ActionFeelPresetId, "custom">,
): SystemActionCombat {
  const p = ACTION_FEEL_PRESETS[presetId];
  const next = normalizeActionCombatConfig({
    ...(base ?? {}),
    enabled: true,
    feelPreset: presetId,
    swingCooldownMs: p.swingCooldownMs,
    dodgeIframesMs: p.dodgeIframesMs,
    dodgeStaminaCost: p.dodgeStaminaCost,
    hitstopMs: p.hitstopMs,
    hurtHitstopMs: p.hurtHitstopMs,
    cameraShakePercent: p.cameraShakePercent,
    parryWindowMs: p.parryWindowMs,
    counterMultiplier: p.counterMultiplier,
    knockbackScale: p.knockbackScale,
    staminaRegenPerSec: p.staminaRegenPerSec,
    swingStaminaCost: p.swingStaminaCost,
  })!;
  // 표준 프리셋은 기본값 생략 규약을 지키도록 기본값과 같은 수치 필드를 지운다.
  if (presetId === "standard") {
    delete next.feelPreset;
    delete next.swingCooldownMs;
    delete next.dodgeIframesMs;
    delete next.dodgeStaminaCost;
    delete next.hitstopMs;
    delete next.hurtHitstopMs;
    delete next.cameraShakePercent;
    delete next.parryWindowMs;
    delete next.counterMultiplier;
    delete next.knockbackScale;
    delete next.staminaRegenPerSec;
    delete next.swingStaminaCost;
  }
  return next;
}

export function detectActionFeelPreset(cfg: ResolvedActionCombatConfig, explicit?: ActionFeelPresetId): ActionFeelPresetId {
  if (explicit && isActionFeelPresetId(explicit)) return explicit;
  for (const id of ["standard", "arcade", "heavy"] as const) {
    const p = ACTION_FEEL_PRESETS[id];
    if (
      cfg.swingCooldownMs === p.swingCooldownMs
      && cfg.dodgeIframesMs === p.dodgeIframesMs
      && cfg.hitstopMs === p.hitstopMs
      && cfg.cameraShakePercent === p.cameraShakePercent
      && cfg.parryWindowMs === p.parryWindowMs
      && Math.abs(cfg.counterMultiplier - p.counterMultiplier) < 0.01
      && Math.abs(cfg.knockbackScale - p.knockbackScale) < 0.01
      && cfg.staminaRegenPerSec === p.staminaRegenPerSec
      && cfg.swingStaminaCost === p.swingStaminaCost
    ) {
      return id;
    }
  }
  return "custom";
}

export interface ResolvedActionCombatConfig {
  readonly ruleset: ActionCombatRuleset;
  readonly feelPreset: ActionFeelPresetId;
  readonly playerIframesMs: number;
  readonly swingCooldownMs: number;
  readonly swingDamageBonus: number;
  readonly swingRange: number;
  readonly hearts: boolean;
  /** 스태미나 바 **표시** 여부(hud.stamina). 소모 규칙과 무관. */
  readonly stamina: boolean;
  /** 스태미나 소모 규칙이 도는가. 액션 전투 맵에서는 기본 true. */
  readonly staminaEnabled: boolean;
  readonly dodgeStaminaCost: number;
  readonly dodgeIframesMs: number;
  readonly dodgeRecoveryMs: number;
  readonly staminaRegenDelayMs: number;
  readonly guardStability: number;
  readonly estusMaxCharges: number;
  readonly estusHealPercent: number;
  readonly estusDrinkMs: number;
  readonly noCombatPause: boolean;
  readonly telegraphStyle: ActionTelegraphStyle;
  readonly bonfireRespawn: boolean;
  /** 가드 중 피해 감소율(%). 0..90. */
  readonly guardDamageReductionPercent: number;
  /** 가드 유지 초당 스태미나 소모. */
  readonly guardStaminaDrainPerSec: number;
  readonly hitstopMs: number;
  readonly hurtHitstopMs: number;
  readonly cameraShakePercent: number;
  readonly parryWindowMs: number;
  readonly counterMultiplier: number;
  readonly knockbackScale: number;
  readonly staminaRegenPerSec: number;
  readonly swingStaminaCost: number;
  readonly enemyHpBars: "always" | "damaged" | "never";
  readonly fourWayMovement: boolean;
  readonly subtileMovement: boolean;
}

function clampInt(value: unknown, min: number, max: number, fallback: number): number {
  const n = typeof value === "number" && Number.isFinite(value) ? Math.round(value) : fallback;
  return Math.min(max, Math.max(min, n));
}

function clampFloat(value: unknown, min: number, max: number, fallback: number): number {
  const n = typeof value === "number" && Number.isFinite(value) ? Math.round(value * 100) / 100 : fallback;
  return Math.min(max, Math.max(min, n));
}

function clamp01(value: unknown): number {
  const n = typeof value === "number" && Number.isFinite(value) ? value : 0;
  return Math.min(1, Math.max(0, n));
}

export function normalizeActionCombatHud(hud: ActionCombatHudConfig | undefined): ActionCombatHudConfig | undefined {
  if (!hud || typeof hud !== "object") return undefined;
  const out: ActionCombatHudConfig = {};
  if (hud.hearts !== undefined) out.hearts = hud.hearts === true;
  if (hud.stamina !== undefined) out.stamina = hud.stamina === true;
  if (hud.enemyHpBars === "always" || hud.enemyHpBars === "damaged" || hud.enemyHpBars === "never") {
    out.enemyHpBars = hud.enemyHpBars;
  }
  return Object.keys(out).length > 0 ? out : undefined;
}

export function normalizeActionCombatConfig(config: Partial<SystemActionCombat> | undefined): SystemActionCombat | undefined {
  if (!config || typeof config !== "object") return undefined;
  const hud = normalizeActionCombatHud(config.hud);
  const out: SystemActionCombat = { enabled: config.enabled === true };
  if (isActionCombatRuleset(config.ruleset) && config.ruleset !== "arcade") out.ruleset = config.ruleset;
  if (isActionFeelPresetId(config.feelPreset) && config.feelPreset !== "standard") out.feelPreset = config.feelPreset;
  if (config.playerIframesMs !== undefined) out.playerIframesMs = clampInt(config.playerIframesMs, 0, 10000, DEFAULT_PLAYER_IFRAMES_MS);
  if (config.swingCooldownMs !== undefined) out.swingCooldownMs = clampInt(config.swingCooldownMs, 50, 5000, DEFAULT_SWING_COOLDOWN_MS);
  if (config.swingDamageBonus !== undefined) out.swingDamageBonus = clampInt(config.swingDamageBonus, 0, 9999, 0);
  // 에디터에서 켤 수 있는 토글이므로 정규화가 값을 삼키면 안 된다(기본 false 는 저장하지 않는다).
  if (config.fourWayMovement === true) out.fourWayMovement = true;
  if (config.subtileMovement === false) out.subtileMovement = false;
  if (config.allies === true) out.allies = true;
  if (config.dodgeStaminaCost !== undefined) out.dodgeStaminaCost = clampInt(config.dodgeStaminaCost, 0, 100, DEFAULT_DODGE_STAMINA_COST);
  if (config.dodgeIframesMs !== undefined) out.dodgeIframesMs = clampInt(config.dodgeIframesMs, 0, 3000, DEFAULT_DODGE_IFRAMES_MS);
  if (config.dodgeRecoveryMs !== undefined) out.dodgeRecoveryMs = clampInt(config.dodgeRecoveryMs, 0, 1500, 0);
  if (config.staminaRegenDelayMs !== undefined) out.staminaRegenDelayMs = clampInt(config.staminaRegenDelayMs, 0, 3000, 0);
  if (config.guardStability !== undefined) out.guardStability = clampInt(config.guardStability, 0, 85, DEFAULT_GUARD_STABILITY);
  if (config.estusMaxCharges !== undefined) out.estusMaxCharges = clampInt(config.estusMaxCharges, 0, 15, 0);
  if (config.estusHealPercent !== undefined) out.estusHealPercent = clampInt(config.estusHealPercent, 10, 100, DEFAULT_ESTUS_HEAL_PERCENT);
  if (config.estusDrinkMs !== undefined) out.estusDrinkMs = clampInt(config.estusDrinkMs, 200, 2500, DEFAULT_ESTUS_DRINK_MS);
  if (config.noCombatPause !== undefined) out.noCombatPause = config.noCombatPause === true;
  if (isActionTelegraphStyle(config.telegraphStyle) && config.telegraphStyle !== "floor") out.telegraphStyle = config.telegraphStyle;
  if (config.bonfireRespawn !== undefined) out.bonfireRespawn = config.bonfireRespawn === true;
  if (config.guardDamageReductionPercent !== undefined) {
    out.guardDamageReductionPercent = clampInt(config.guardDamageReductionPercent, 0, GUARD_MAX_DAMAGE_REDUCTION_PERCENT, DEFAULT_GUARD_DAMAGE_REDUCTION_PERCENT);
  }
  if (config.guardStaminaDrainPerSec !== undefined) {
    out.guardStaminaDrainPerSec = clampInt(config.guardStaminaDrainPerSec, 0, 100, DEFAULT_GUARD_STAMINA_DRAIN_PER_SEC);
  }
  if (config.hitstopMs !== undefined) out.hitstopMs = clampInt(config.hitstopMs, 0, 250, DEFAULT_HITSTOP_MS);
  if (config.hurtHitstopMs !== undefined) out.hurtHitstopMs = clampInt(config.hurtHitstopMs, 0, 300, DEFAULT_HURT_HITSTOP_MS);
  if (config.cameraShakePercent !== undefined) out.cameraShakePercent = clampInt(config.cameraShakePercent, 0, 300, DEFAULT_CAMERA_SHAKE_PERCENT);
  if (config.parryWindowMs !== undefined) out.parryWindowMs = clampInt(config.parryWindowMs, 40, 500, DEFAULT_PARRY_WINDOW_MS);
  if (config.counterMultiplier !== undefined) out.counterMultiplier = clampFloat(config.counterMultiplier, 1, 4, DEFAULT_COUNTER_MULTIPLIER);
  if (config.knockbackScale !== undefined) out.knockbackScale = clampFloat(config.knockbackScale, 0, 2.5, DEFAULT_KNOCKBACK_SCALE);
  if (config.staminaRegenPerSec !== undefined) out.staminaRegenPerSec = clampInt(config.staminaRegenPerSec, 1, 100, DEFAULT_STAMINA_REGEN_PER_SEC);
  if (config.swingStaminaCost !== undefined) out.swingStaminaCost = clampInt(config.swingStaminaCost, 0, 50, DEFAULT_SWING_STAMINA_COST);
  if (hud) out.hud = hud;
  return out;
}

export const DEFAULT_ATTACK_COOLDOWN_MS = 1200;
export const DEFAULT_PROJECTILE_SPEED_TILES_PER_SEC = 6;

export function normalizeActionWeaponProfile(profile: Partial<ActionWeaponProfile> | undefined): ActionWeaponProfile | undefined {
  if (!profile || typeof profile !== "object") return undefined;
  const out: ActionWeaponProfile = {};
  if (isActionWeaponArchetype(profile.archetype)) out.archetype = profile.archetype;
  if (profile.swingRange !== undefined) out.swingRange = clampInt(profile.swingRange, 1, 5, 1);
  if (profile.swingCooldownMs !== undefined) out.swingCooldownMs = clampInt(profile.swingCooldownMs, 50, 5000, DEFAULT_SWING_COOLDOWN_MS);
  if (profile.swingDamageBonus !== undefined) out.swingDamageBonus = clampInt(profile.swingDamageBonus, 0, 9999, 0);
  if (profile.finisherMultiplier !== undefined) out.finisherMultiplier = clampFloat(profile.finisherMultiplier, 1, 3.5, 1.35);
  if (profile.knockbackScale !== undefined) out.knockbackScale = clampFloat(profile.knockbackScale, 0, 2.5, 1);
  if (profile.poiseDamage !== undefined) out.poiseDamage = clampInt(profile.poiseDamage, 1, 200, 12);
  if (profile.visualScale !== undefined) out.visualScale = clampFloat(profile.visualScale, 0.5, 2, 1);
  if (profile.startupMs !== undefined) out.startupMs = clampInt(profile.startupMs, 30, 1500, 165);
  if (profile.activeMs !== undefined) out.activeMs = clampInt(profile.activeMs, 30, 800, 85);
  if (profile.recoveryMs !== undefined) out.recoveryMs = clampInt(profile.recoveryMs, 40, 2000, 230);
  if (profile.shieldStability !== undefined) out.shieldStability = clampInt(profile.shieldStability, 0, 85, DEFAULT_GUARD_STABILITY);
  return Object.keys(out).length > 0 ? out : undefined;
}

export function normalizeActionSkillProfile(profile: Partial<ActionSkillProfile> | undefined): ActionSkillProfile | undefined {
  if (!profile || typeof profile !== "object") return undefined;
  if (profile.kind !== "projectile" && profile.kind !== "melee" && profile.kind !== "dash" && profile.kind !== "trap") return undefined;
  const out: ActionSkillProfile = {
    kind: profile.kind,
    damage: clampInt(profile.damage, 1, 9999, 1),
    range: clampInt(profile.range, 1, 20, 8),
  };
  if (profile.cooldownMs !== undefined) out.cooldownMs = clampInt(profile.cooldownMs, 50, 30000, 350);
  if (profile.durationMs !== undefined) out.durationMs = clampInt(profile.durationMs, 100, 30000, 5000);
  if (profile.fieldStatus?.kind === "poison" || profile.fieldStatus?.kind === "slow") {
    out.fieldStatus = { kind: profile.fieldStatus.kind, durationMs: clampInt(profile.fieldStatus.durationMs, 100, 30000, 3000) };
  }
  if (profile.speedTilesPerSec !== undefined) out.speedTilesPerSec = clampInt(profile.speedTilesPerSec, 1, 30, DEFAULT_PROJECTILE_SPEED_TILES_PER_SEC);
  if (profile.itemCost && typeof profile.itemCost.itemId === "string" && profile.itemCost.itemId.length > 0) {
    out.itemCost = { itemId: profile.itemCost.itemId, amount: clampInt(profile.itemCost.amount, 1, 99, 1) };
  }
  const chargeTiers = normalizeChargeTiers(profile.chargeTiers);
  if (chargeTiers) out.chargeTiers = chargeTiers;
  return out;
}

export function normalizeEnemyActionAttack(attack: Partial<EnemyActionAttack> | undefined): EnemyActionAttack | undefined {
  if (!attack || typeof attack !== "object") return undefined;
  if (attack.kind !== "melee" && attack.kind !== "projectile" && attack.kind !== "dash") return undefined;
  const out: EnemyActionAttack = {
    kind: attack.kind,
    windupMs: clampInt(attack.windupMs, 100, 5000, 500),
    recoverMs: clampInt(attack.recoverMs, 0, 5000, 500),
    damage: clampInt(attack.damage, 1, 9999, 1),
    range: clampInt(attack.range, 1, 20, 1),
  };
  if (attack.kind === "melee" && isEnemyAttackShape(attack.shape) && attack.shape !== "arc") out.shape = attack.shape;
  if (attack.hpBelowPercent !== undefined) out.hpBelowPercent = clampInt(attack.hpBelowPercent, 1, 99, 50);
  if (attack.cooldownMs !== undefined) out.cooldownMs = clampInt(attack.cooldownMs, 0, 30000, DEFAULT_ATTACK_COOLDOWN_MS);
  if (attack.projectileSpeedTilesPerSec !== undefined) {
    out.projectileSpeedTilesPerSec = clampInt(attack.projectileSpeedTilesPerSec, 1, 30, DEFAULT_PROJECTILE_SPEED_TILES_PER_SEC);
  }
  if (attack.comboNextIndex !== undefined) {
    const cIdx = clampInt(attack.comboNextIndex, -1, MAX_ENEMY_KIT_EXTRA_ATTACKS, -1);
    if (cIdx >= 0) out.comboNextIndex = cIdx;
  }
  if (attack.turnTrackingRatio !== undefined) out.turnTrackingRatio = clampFloat(attack.turnTrackingRatio, 0, 0.85, 0.55);
  if (attack.lungeTiles !== undefined) {
    const lunge = clampInt(attack.lungeTiles, 0, 4, 0);
    if (lunge > 0) out.lungeTiles = lunge;
  }
  if (attack.healPunish === true) out.healPunish = true;
  if (attack.delayFeint === true) out.delayFeint = true;
  return out;
}

export function normalizeEnemyActionProfile(profile: Partial<EnemyActionProfile> | undefined): EnemyActionProfile | undefined {
  if (!profile || typeof profile !== "object") return undefined;
  const out: EnemyActionProfile = {};
  if (profile.contactDamage !== undefined) out.contactDamage = clampInt(profile.contactDamage, 0, 9999, 0);
  if (profile.moveIntervalMs !== undefined) out.moveIntervalMs = clampInt(profile.moveIntervalMs, 50, 10000, 500);
  if (profile.aggroRange !== undefined) out.aggroRange = clampInt(profile.aggroRange, 1, 30, 5);
  if (profile.knockbackResist !== undefined) out.knockbackResist = clamp01(profile.knockbackResist);
  const attack = normalizeEnemyActionAttack(profile.attack);
  if (attack) {
    delete attack.hpBelowPercent;
    out.attack = attack;
  }
  const extras = Array.isArray(profile.extraAttacks)
    ? profile.extraAttacks.slice(0, MAX_ENEMY_KIT_EXTRA_ATTACKS).map((entry) => normalizeEnemyActionAttack(entry)).filter((entry): entry is EnemyActionAttack => entry !== undefined)
    : [];
  if (attack && extras.length > 0) out.extraAttacks = extras;
  if (profile.boss === true) out.boss = true;
  if (typeof profile.bossTitle === "string" && profile.bossTitle.trim().length > 0) {
    out.bossTitle = profile.bossTitle.trim().slice(0, 64);
  }
  if (profile.maxPoise !== undefined) out.maxPoise = clampInt(profile.maxPoise, 10, 9999, 100);
  if (Array.isArray(profile.phaseThresholds) && profile.phaseThresholds.length > 0) {
    const thresholds = normalizePhaseThresholds(profile.phaseThresholds, false);
    if (thresholds.length > 0) out.phaseThresholds = thresholds;
  }
  return Object.keys(out).length > 0 ? out : undefined;
}

// 액션 전투 활성 조건: 시스템 패키지 enabled + 맵 옵트인(actionCombat: true).
// 둘 다 명시되어야 한다 — 어느 하나만 켜진 프로젝트/맵은 레거시 턴제로 남는다.
export function isActionCombatMap(project: Project, map: GameMap | undefined | null): boolean {
  return project.system.actionCombat?.enabled === true && map?.actionCombat === true;
}

export function resolveActionCombatConfig(project: Project): ResolvedActionCombatConfig {
  const raw = project.system.actionCombat;
  const ruleset: ActionCombatRuleset = raw?.ruleset === "soulslike" ? "soulslike" : "arcade";
  const isSouls = ruleset === "soulslike";
  const base: Omit<ResolvedActionCombatConfig, "feelPreset"> = {
    ruleset,
    playerIframesMs: clampInt(raw?.playerIframesMs, 0, 10000, isSouls ? 420 : DEFAULT_PLAYER_IFRAMES_MS),
    swingCooldownMs: clampInt(raw?.swingCooldownMs, 50, 5000, isSouls ? 420 : DEFAULT_SWING_COOLDOWN_MS),
    swingDamageBonus: clampInt(raw?.swingDamageBonus, 0, 9999, 0),
    swingRange: DEFAULT_SWING_RANGE,
    hearts: raw?.hud?.hearts !== false,
    // hud.stamina 는 표시 토글일 뿐이다. 소울라이크에서는 생략 시에도 스태미나 게이지를 기본 표시한다.
    stamina: isSouls ? raw?.hud?.stamina !== false : raw?.hud?.stamina === true,
    staminaEnabled: true,
    dodgeStaminaCost: clampInt(raw?.dodgeStaminaCost, 0, 100, isSouls ? 26 : DEFAULT_DODGE_STAMINA_COST),
    dodgeIframesMs: clampInt(raw?.dodgeIframesMs, 0, 3000, isSouls ? DEFAULT_SOULSLIKE_DODGE_IFRAMES_MS : DEFAULT_DODGE_IFRAMES_MS),
    dodgeRecoveryMs: clampInt(raw?.dodgeRecoveryMs, 0, 1500, isSouls ? DEFAULT_SOULSLIKE_DODGE_RECOVERY_MS : 0),
    staminaRegenDelayMs: clampInt(raw?.staminaRegenDelayMs, 0, 3000, isSouls ? SOULSLIKE_STAMINA_REGEN_DELAY_MS : 0),
    guardStability: clampInt(raw?.guardStability, 0, 85, DEFAULT_GUARD_STABILITY),
    estusMaxCharges: clampInt(raw?.estusMaxCharges, 0, 15, isSouls ? DEFAULT_ESTUS_MAX_CHARGES : 0),
    estusHealPercent: clampInt(raw?.estusHealPercent, 10, 100, DEFAULT_ESTUS_HEAL_PERCENT),
    estusDrinkMs: clampInt(raw?.estusDrinkMs, 200, 2500, DEFAULT_ESTUS_DRINK_MS),
    noCombatPause: raw?.noCombatPause !== undefined ? raw.noCombatPause === true : isSouls,
    telegraphStyle: isActionTelegraphStyle(raw?.telegraphStyle) ? raw.telegraphStyle : (isSouls ? "spriteTell" : "floor"),
    bonfireRespawn: raw?.bonfireRespawn !== undefined ? raw.bonfireRespawn === true : isSouls,
    guardDamageReductionPercent: clampInt(
      raw?.guardDamageReductionPercent,
      0,
      GUARD_MAX_DAMAGE_REDUCTION_PERCENT,
      isSouls ? 80 : DEFAULT_GUARD_DAMAGE_REDUCTION_PERCENT,
    ),
    guardStaminaDrainPerSec: clampInt(raw?.guardStaminaDrainPerSec, 0, 100, isSouls ? 10 : DEFAULT_GUARD_STAMINA_DRAIN_PER_SEC),
    hitstopMs: clampInt(raw?.hitstopMs, 0, 250, isSouls ? 95 : DEFAULT_HITSTOP_MS),
    hurtHitstopMs: clampInt(raw?.hurtHitstopMs, 0, 300, isSouls ? 135 : DEFAULT_HURT_HITSTOP_MS),
    cameraShakePercent: clampInt(raw?.cameraShakePercent, 0, 300, isSouls ? 130 : DEFAULT_CAMERA_SHAKE_PERCENT),
    parryWindowMs: clampInt(raw?.parryWindowMs, 40, 500, isSouls ? 130 : DEFAULT_PARRY_WINDOW_MS),
    counterMultiplier: clampFloat(raw?.counterMultiplier, 1, 4, isSouls ? 1.9 : DEFAULT_COUNTER_MULTIPLIER),
    knockbackScale: clampFloat(raw?.knockbackScale, 0, 2.5, DEFAULT_KNOCKBACK_SCALE),
    staminaRegenPerSec: clampInt(raw?.staminaRegenPerSec, 1, 100, isSouls ? 22 : DEFAULT_STAMINA_REGEN_PER_SEC),
    swingStaminaCost: clampInt(raw?.swingStaminaCost, 0, 50, isSouls ? 16 : DEFAULT_SWING_STAMINA_COST),
    enemyHpBars: raw?.hud?.enemyHpBars ?? "damaged",
    fourWayMovement: raw?.fourWayMovement === true,
    subtileMovement: raw?.fourWayMovement === true ? false : raw?.subtileMovement !== false,
  };
  return {
    ...base,
    feelPreset: detectActionFeelPreset({ ...base, feelPreset: "standard" }, raw?.feelPreset),
  };
}

const RANGED_ENEMY_RE =
  /(?:궁수|사수|석궁|총잡이|저격|마도|마법|리치|주술|위저드|마녀|밴시|요정|정령|사제|네크로|사령|눈알|주시자|archer|bow|crossbow|sniper|gunner|mage|wizard|witch|lich|warlock|necromancer|shaman|priest|banshee|wisp|fairy|caster|eye)/iu;
const SWIFT_ENEMY_RE =
  /(?:박쥐|늑대|멧돼지|표범|호랑이|벌|말벌|거미|전갈|도적|암살|자객|닌자|하피|와이번|사냥개|구울|bat|wolf|hound|boar|panther|tiger|bee|wasp|hornet|spider|scorpion|rogue|assassin|ninja|harpy|ghoul)/iu;
const BOSS_TIER_ENEMY_RE =
  /(?:드래곤|화룡|골룡|마왕|대군주|군주|거신|타이탄|히드라|베히모스|아크데몬|데스\s*나이트|기마왕|여왕|황제|보스|수호신|dragon|dracolich|overlord|archfiend|archdemon|titan|colossus|hydra|behemoth|emperor|queen|boss)/iu;

/**
 * 런타임 전용 적 액션 프로필 해석기.
 * - 저작된 `record.actionProfile` 이 있으면(접촉 전용 `{ contactDamage }` 픽스처 포함) 100% 그대로 존중한다.
 * - `record.actionProfile` 이 아예 없는 일반 DB 몬스터(기본 100여 종 슬라임·늑대·언데드·조선 요괴·드래곤 등)를
 *   액션 맵(FieldSpawn 또는 EventPage.actionEnemy)에 배치했을 때만 이름·스탯·보스 여부에 맞는 실시간 패턴을 합성한다.
 */
export function resolveRuntimeEnemyActionProfile(
  record: Pick<EnemyRecord, "id" | "name" | "level" | "stats" | "actionProfile">,
  forceBoss = false,
): EnemyActionProfile {
  if (record.actionProfile !== undefined) {
    return record.actionProfile;
  }
  const rawAtk = record.stats?.attack ?? 0;
  const rawMind = record.stats?.mind ?? 0;
  // 공격·정신이 모두 0 이하인 더미/과녁 픽스처는 비공격 상태로 유지한다.
  if (!forceBoss && rawAtk <= 0 && rawMind <= 0) {
    return {};
  }
  const haystack = `${record.id} ${record.name}`;
  const atk = Math.max(1, rawAtk || 16);
  const mind = Math.max(1, rawMind || atk);
  const agi = Math.max(1, record.stats?.agility ?? 12);
  const maxHp = Math.max(1, record.stats?.maxHp ?? 60);
  const level = record.level ?? 1;

  // 턴제 공격력(30~200)을 액션 전투 1타 피해(8~34) 대역으로 부드럽게 압축한다.
  const baseDamage = clampInt(Math.round(6 + Math.sqrt(atk) * 1.9), 7, 34, 12);
  const isBoss = forceBoss || BOSS_TIER_ENEMY_RE.test(haystack) || level >= 35 || maxHp >= 750;

  if (isBoss) {
    const rangedPrimary = RANGED_ENEMY_RE.test(haystack);
    return {
      boss: true,
      maxPoise: clampInt(Math.round(36 + Math.sqrt(maxHp) * 1.8), 40, 96, 60),
      phaseThresholds: [55],
      knockbackResist: 0.9,
      aggroRange: 10,
      moveIntervalMs: 400,
      attack: rangedPrimary
        ? { kind: "projectile", windupMs: 480, recoverMs: 380, damage: baseDamage, range: 8, cooldownMs: 1050, projectileSpeedTilesPerSec: 8 }
        : { kind: "melee", shape: "arc", windupMs: 560, recoverMs: 450, damage: baseDamage, range: 1, cooldownMs: 1020 },
      extraAttacks: [
        { kind: "melee", shape: "circle", windupMs: 680, recoverMs: 500, damage: Math.min(42, Math.round(baseDamage * 1.25)), range: 2, cooldownMs: 1350, hpBelowPercent: 55 },
        rangedPrimary
          ? { kind: "dash", windupMs: 520, recoverMs: 440, damage: baseDamage, range: 4, cooldownMs: 1400, hpBelowPercent: 55 }
          : { kind: "projectile", windupMs: 480, recoverMs: 380, damage: Math.max(6, Math.round(baseDamage * 0.85)), range: 7, cooldownMs: 1150, projectileSpeedTilesPerSec: 7 },
      ],
    };
  }

  if (RANGED_ENEMY_RE.test(haystack) || mind >= atk * 1.22) {
    return {
      aggroRange: 9,
      moveIntervalMs: 480,
      knockbackResist: 0,
      attack: {
        kind: "projectile",
        windupMs: 520,
        recoverMs: 400,
        damage: Math.max(6, Math.round(baseDamage * 0.9)),
        range: 7,
        cooldownMs: 1200,
        projectileSpeedTilesPerSec: 7,
      },
    };
  }

  if (SWIFT_ENEMY_RE.test(haystack) || agi >= atk * 1.18) {
    return {
      aggroRange: 8,
      moveIntervalMs: 320,
      knockbackResist: 0,
      attack: { kind: "melee", shape: "arc", windupMs: 400, recoverMs: 320, damage: Math.max(6, Math.round(baseDamage * 0.9)), range: 1, cooldownMs: 900 },
      extraAttacks: [
        { kind: "dash", windupMs: 460, recoverMs: 420, damage: baseDamage, range: 3, cooldownMs: 1350 },
      ],
    };
  }

  return {
    aggroRange: 7,
    moveIntervalMs: 440,
    knockbackResist: maxHp >= 220 ? 0.45 : 0,
    attack: {
      kind: "melee",
      shape: "arc",
      windupMs: 500,
      recoverMs: 420,
      damage: baseDamage,
      range: 1,
      cooldownMs: 1100,
    },
  };
}
