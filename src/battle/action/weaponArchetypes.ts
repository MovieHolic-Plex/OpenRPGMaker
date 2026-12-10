import { characterFootprintCells } from "@/project/footprint";
import { swingArcOverlapsBody } from "@/battle/action/hitbox";
import type { CharacterFootprint, Dir } from "@/project/types";

export const ACTION_WEAPON_ARCHETYPES = ["sword", "spear", "dagger", "heavy", "ranged"] as const;
export type ActionWeaponArchetype = (typeof ACTION_WEAPON_ARCHETYPES)[number];

export const ACTION_FALLBACK_WEAPON_ICONS: Readonly<Record<ActionWeaponArchetype, string>> = {
  sword: "cc0-jetrel-steel-sword",
  spear: "cc0-jetrel-gen-spear-iron",
  dagger: "cc0-jetrel-scout-dagger",
  heavy: "cc0-jetrel-gen-axe-battle",
  ranged: "cc0-jetrel-gen-bow-short",
};

export const ACTION_FALLBACK_SHIELD_ICON = "cc0-jetrel-iron-shield";

export const ACTION_DEFAULT_RIG_TEXTURE_KEYS: readonly string[] = [
  ...Object.values(ACTION_FALLBACK_WEAPON_ICONS),
  ACTION_FALLBACK_SHIELD_ICON,
  "cc0-jetrel-oak-shield",
  "cc0-jetrel-iron-sword",
];

export function isActionWeaponArchetype(value: unknown): value is ActionWeaponArchetype {
  return typeof value === "string" && (ACTION_WEAPON_ARCHETYPES as readonly string[]).includes(value);
}

const RANGED_RE = /(?:bow|crossbow|wand|rod|활|석궁|궁|완드|마법봉)/iu;
const SPEAR_RE = /(?:spear|lance|pike|halberd|trident|polearm|staff|창|랜스|폴암|할버드|삼지창|봉|지팡이)/iu;
const DAGGER_RE = /(?:dagger|knife|kunai|claw|dirk|stiletto|단검|나이프|비수|수리검|클로)/iu;
const HEAVY_RE = /(?:greatsword|claymore|axe|hammer|mace|club|maul|대검|클레이모어|도끼|해머|망치|둔기|철퇴|곤봉)/iu;

export function inferWeaponArchetype(
  weaponId?: string,
  weaponName?: string,
  explicit?: ActionWeaponArchetype,
): ActionWeaponArchetype {
  if (explicit && isActionWeaponArchetype(explicit)) return explicit;
  const haystack = `${weaponId ?? ""} ${weaponName ?? ""}`.trim();
  if (!haystack) return "sword";
  if (RANGED_RE.test(haystack)) return "ranged";
  if (SPEAR_RE.test(haystack)) return "spear";
  if (DAGGER_RE.test(haystack)) return "dagger";
  if (HEAVY_RE.test(haystack)) return "heavy";
  return "sword";
}

export interface ComboStepSpec {
  readonly stepIndex: number;
  readonly totalSteps: number;
  readonly damageMultiplier: number;
  readonly cooldownMultiplier: number;
  readonly sweepDeg: number;
  readonly reverseSweep: boolean;
  readonly finisher: boolean;
  readonly lungeTiles: number;
}

const COMBO_CHAINS: Readonly<Record<ActionWeaponArchetype, readonly Omit<ComboStepSpec, "stepIndex" | "totalSteps">[]>> = {
  sword: [
    { damageMultiplier: 1.0, cooldownMultiplier: 1.0, sweepDeg: 132, reverseSweep: false, finisher: false, lungeTiles: 0.14 },
    { damageMultiplier: 1.12, cooldownMultiplier: 0.92, sweepDeg: 132, reverseSweep: true, finisher: false, lungeTiles: 0.16 },
    { damageMultiplier: 1.38, cooldownMultiplier: 1.18, sweepDeg: 172, reverseSweep: false, finisher: true, lungeTiles: 0.26 },
  ],
  spear: [
    { damageMultiplier: 1.0, cooldownMultiplier: 0.95, sweepDeg: 44, reverseSweep: false, finisher: false, lungeTiles: 0.2 },
    { damageMultiplier: 1.1, cooldownMultiplier: 0.9, sweepDeg: 44, reverseSweep: true, finisher: false, lungeTiles: 0.22 },
    { damageMultiplier: 1.35, cooldownMultiplier: 1.15, sweepDeg: 64, reverseSweep: false, finisher: true, lungeTiles: 0.32 },
  ],
  dagger: [
    { damageMultiplier: 0.86, cooldownMultiplier: 0.72, sweepDeg: 108, reverseSweep: false, finisher: false, lungeTiles: 0.1 },
    { damageMultiplier: 0.94, cooldownMultiplier: 0.72, sweepDeg: 108, reverseSweep: true, finisher: false, lungeTiles: 0.12 },
    { damageMultiplier: 1.04, cooldownMultiplier: 0.75, sweepDeg: 118, reverseSweep: false, finisher: false, lungeTiles: 0.14 },
    { damageMultiplier: 1.34, cooldownMultiplier: 1.0, sweepDeg: 152, reverseSweep: true, finisher: true, lungeTiles: 0.22 },
  ],
  heavy: [
    { damageMultiplier: 1.22, cooldownMultiplier: 1.24, sweepDeg: 156, reverseSweep: false, finisher: false, lungeTiles: 0.18 },
    { damageMultiplier: 1.55, cooldownMultiplier: 1.38, sweepDeg: 196, reverseSweep: true, finisher: true, lungeTiles: 0.28 },
  ],
  ranged: [
    { damageMultiplier: 0.95, cooldownMultiplier: 1.0, sweepDeg: 92, reverseSweep: false, finisher: false, lungeTiles: 0 },
    { damageMultiplier: 1.15, cooldownMultiplier: 1.08, sweepDeg: 92, reverseSweep: true, finisher: true, lungeTiles: 0 },
  ],
};

/** 쿨다운이 끝난 뒤 다음 연타를 이어갈 수 있는 유예 시간(ms). */
export const COMBO_GRACE_AFTER_COOLDOWN_MS = 520;

export interface ComboTrackerState {
  archetype: ActionWeaponArchetype;
  nextIndex: number;
  windowRemainingMs: number;
  lastStep: ComboStepSpec | null;
}

export function createComboTracker(): ComboTrackerState {
  return { archetype: "sword", nextIndex: 0, windowRemainingMs: 0, lastStep: null };
}

export function tickComboTracker(tracker: ComboTrackerState, deltaMs: number): void {
  if (tracker.windowRemainingMs <= 0) return;
  tracker.windowRemainingMs = Math.max(0, tracker.windowRemainingMs - Math.max(0, deltaMs));
  if (tracker.windowRemainingMs === 0) {
    tracker.nextIndex = 0;
  }
}

export function advanceComboSwing(
  tracker: ComboTrackerState,
  archetype: ActionWeaponArchetype,
  baseCooldownMs: number,
): ComboStepSpec {
  const chain = COMBO_CHAINS[archetype];
  const index = tracker.archetype === archetype && tracker.windowRemainingMs > 0
    ? tracker.nextIndex % chain.length
    : 0;
  const raw = chain[index]!;
  const step: ComboStepSpec = {
    ...raw,
    stepIndex: index,
    totalSteps: chain.length,
  };
  const stepCooldown = Math.max(50, Math.round(baseCooldownMs * step.cooldownMultiplier));
  tracker.archetype = archetype;
  tracker.lastStep = step;
  if (index + 1 >= chain.length) {
    tracker.nextIndex = 0;
    tracker.windowRemainingMs = 0;
  } else {
    tracker.nextIndex = index + 1;
    tracker.windowRemainingMs = stepCooldown + COMBO_GRACE_AFTER_COOLDOWN_MS;
  }
  return step;
}

export function effectiveWeaponReach(
  archetype: ActionWeaponArchetype,
  authoredRange: number | undefined,
  defaultRange: number,
): number {
  if (authoredRange !== undefined) return Math.max(1, authoredRange);
  if (archetype === "spear") return Math.max(2, defaultRange);
  return Math.max(1, defaultRange);
}

export function isBehindFacing(
  attackerX: number,
  attackerY: number,
  targetX: number,
  targetY: number,
  targetFacing: Dir,
): boolean {
  const dx = attackerX - targetX;
  const dy = attackerY - targetY;
  switch (targetFacing) {
    case "up": return dy >= 0.35 && Math.abs(dy) >= Math.abs(dx) * 0.6;
    case "down": return dy <= -0.35 && Math.abs(dy) >= Math.abs(dx) * 0.6;
    case "left": return dx >= 0.35 && Math.abs(dx) >= Math.abs(dy) * 0.6;
    case "right": return dx <= -0.35 && Math.abs(dx) >= Math.abs(dy) * 0.6;
  }
}

export function isSpearTipSweetSpot(
  originX: number,
  originY: number,
  targetX: number,
  targetY: number,
  reach: number,
): boolean {
  const dist = Math.hypot(targetX - originX, targetY - originY);
  return reach >= 2 && dist >= Math.max(1.35, reach - 0.65);
}

function forwardAndLateral(
  facing: Dir,
  originX: number,
  originY: number,
  bx: number,
  by: number,
): { readonly forward: number; readonly lateral: number } {
  const dx = bx - originX;
  const dy = by - originY;
  switch (facing) {
    case "right": return { forward: dx, lateral: Math.abs(dy) };
    case "left": return { forward: -dx, lateral: Math.abs(dy) };
    case "down": return { forward: dy, lateral: Math.abs(dx) };
    case "up": return { forward: -dy, lateral: Math.abs(dx) };
  }
}

export function weaponSwingOverlapsBody(
  archetype: ActionWeaponArchetype,
  facing: Dir,
  originX: number,
  originY: number,
  range: number,
  targetX: number,
  targetY: number,
  footprint: CharacterFootprint,
): boolean {
  if (archetype === "spear") {
    const maxForward = Math.max(1, range) + 0.5;
    for (const offset of characterFootprintCells(0, 0, footprint)) {
      const { forward, lateral } = forwardAndLateral(facing, originX, originY, targetX + offset.x, targetY + offset.y);
      if (forward > 0.35 && forward < maxForward && lateral < 0.62) return true;
    }
    return false;
  }
  return swingArcOverlapsBody(facing, originX, originY, range, targetX, targetY, footprint);
}
