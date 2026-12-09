import { actor1PoseSheetsForIndex, type Actor1AutoPoseSheetKeys } from "@/assets/actorPosesCharsets";
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import { effectiveActorEquipment } from "@/project/equipmentRules";
import { effectiveActorClassId } from "@/project/sessionClass";
import { store } from "@/project/store";
import { boardedVehicleId } from "@/project/vehicles";
import { setCharacterBaseOrigin } from "./characterOrigin";
import { furniturePushFrames } from "./furniturePushAnimation";
import { doorWalkInActive } from "./playSceneDoorEntry";
import type { PlaySceneContext } from "./playSceneTypes";

const ACTOR1_BASE_TEXTURE = "tex_easyrpg_charset_actor1";
const SWING_POSE_WINDOW_MS = 240;
const WALK_PATTERN_SEQUENCE = [0, 1, 2, 1] as const;

const BOW_WEAPON_RE = /(?:bow|crossbow|활|석궁|궁)/iu;
const THRUST_WEAPON_RE = /(?:spear|lance|pike|halberd|trident|rapier|staff|창|랜스|폴암|할버드|삼지창|레이피어|지팡이)/iu;

interface SwingWindowTracker {
  totalCooldownMs: number;
  lastRemainingMs: number;
}

const swingTrackers = new WeakMap<object, SwingWindowTracker>();
/** `applyPoseSlotFrame` 이 실제로 씌운 일시적 포즈 텍스처 키만 추적해, 외부 텍스처나 부분 스텁을 덮어쓰지 않는다. */
const activeAutoPoseTextures = new WeakMap<object, string>();

function resolveLeadActor1PoseSheets(scene: PlaySceneContext): Actor1AutoPoseSheetKeys | null {
  if (scene.playerSprite?.texture !== ACTOR1_BASE_TEXTURE) return null;
  if (boardedVehicleId(scene.session)) return null;
  return actor1PoseSheetsForIndex(scene.playerSprite.characterIndex);
}

/** 선두 캐릭터가 내장 Actor1(0~7) 4방향 전투 포즈 시트 대상인지 판정한다(그 외 캐릭터는 분리형 무기 피벗 사용). */
export function hasLeadActor1PoseSheets(scene: PlaySceneContext): boolean {
  return resolveLeadActor1PoseSheets(scene) !== null;
}

function hasPoseTexture(scene: PlaySceneContext, textureKey: string): boolean {
  return typeof scene.textures?.exists === "function" && scene.textures.exists(textureKey);
}

function applyPoseSlotFrame(
  scene: PlaySceneContext,
  textureKey: string,
  characterIndex: number,
  pattern: number,
): boolean {
  const player = scene.player;
  if (
    !player ||
    typeof player.setTexture !== "function" ||
    typeof player.setFrame !== "function" ||
    !hasPoseTexture(scene, textureKey)
  ) {
    return false;
  }
  if (player.texture?.key !== textureKey) {
    player.setTexture(textureKey);
    setCharacterBaseOrigin(player, undefined);
  }
  activeAutoPoseTextures.set(player, textureKey);
  player.setFrame(
    charsetFrameIndex({
      characterIndex,
      direction: scene.facing,
      pattern,
    }),
  );
  return true;
}

/** 일시적 액션·탐험 포즈가 끝났을 때 선두 캐릭터의 정본 보행 텍스처로 즉시 복원한다. */
export function restorePlayerBasePose(scene: PlaySceneContext): void {
  const player = scene.player;
  const base = scene.playerSprite;
  if (!player || !base) return;
  const activePoseKey = activeAutoPoseTextures.get(player);
  if (!activePoseKey) return;
  activeAutoPoseTextures.delete(player);
  if (typeof player.setTexture !== "function" || typeof player.setFrame !== "function") return;
  if (player.texture?.key && player.texture.key !== activePoseKey) return;
  if (player.texture?.key !== base.texture) {
    player.setTexture(base.texture);
    setCharacterBaseOrigin(player, base.origin);
  }
  player.setFrame(
    scene.moving ? base.walkFrameFor(scene.facing, scene.walkFrame) : base.idleFrameFor(scene.facing),
  );
}

/**
 * 점프·단차 체공 중 포즈 프레임 적용 (`applyHopFrame` 직전에 호출해 리프트 원점 계약을 보존한다).
 * progress 구간별로 도약 준비(0) → 공중 체공(1) → 착지 쿠션(2)을 그린다.
 */
export function applyPlayerHopAutoPose(scene: PlaySceneContext, progress: number): boolean {
  const sheets = resolveLeadActor1PoseSheets(scene);
  if (!sheets) return false;
  const clamped = Math.max(0, Math.min(1, progress));
  const pattern = clamped < 0.22 ? 0 : clamped < 0.82 ? 1 : 2;
  return applyPoseSlotFrame(scene, sheets.exploreTextureKey, 0, pattern);
}

function resolveHeroSwingSlot(scene: PlaySceneContext): number {
  const project = store.getCurrent();
  if (!project?.database) return 2;
  const leadId = scene.session?.partyActorIds?.[0];
  const actor = leadId ? project.database.actors.find((entry) => entry.id === leadId) : undefined;
  if (!actor) return 2;
  const classId = effectiveActorClassId(project, scene.session, actor.id);
  const weaponId = effectiveActorEquipment(project, actor, scene.session.actorEquipment?.[actor.id], classId).weapon;
  if (!weaponId) return 2;
  const weapon = project.database.equipment.find((entry) => entry.id === weaponId);
  const haystack = `${weaponId} ${weapon?.name ?? ""}`;
  if (BOW_WEAPON_RE.test(haystack)) return 4;
  if (THRUST_WEAPON_RE.test(haystack)) return 3;
  return 2;
}

function resolveSwingPattern(state: NonNullable<PlaySceneContext["actionCombatState"]>): number | null {
  const remaining = state.swingCooldownMs;
  if (remaining <= 0) {
    swingTrackers.delete(state);
    return null;
  }
  let tracker = swingTrackers.get(state);
  if (!tracker || remaining > tracker.lastRemainingMs) {
    tracker = { totalCooldownMs: remaining, lastRemainingMs: remaining };
    swingTrackers.set(state, tracker);
  } else {
    tracker.lastRemainingMs = remaining;
  }
  const elapsed = Math.max(0, tracker.totalCooldownMs - remaining);
  const windowMs = Math.min(tracker.totalCooldownMs, SWING_POSE_WINDOW_MS);
  if (windowMs <= 0 || elapsed > windowMs) return null;
  const ratio = elapsed / windowMs;
  const basePattern = ratio < 0.3 ? 0 : ratio < 0.7 ? 1 : 2;
  return state.combo?.lastStep?.reverseSweep ? 2 - basePattern : basePattern;
}

/**
 * 매 틱·전투 갱신 말미에 Actor1(0~7) 선두 파티원의 일시적 액션·탐험 자동 포즈를 동기화한다.
 * 평상시 정지·일반 보행에서는 항상 원래 `playerSprite.texture`(`tex_easyrpg_charset_actor1`)를 유지한다.
 */
export function syncPlayerAutoPose(scene: PlaySceneContext): void {
  if (!scene.player || !scene.playerSprite) return;
  // 체공 중 리프트 원점(characterHopRuntime)과 문간 진입 연출은 각자 전용 경로가 소유한다.
  if (scene.playerHop || doorWalkInActive(scene)) return;
  const sheets = resolveLeadActor1PoseSheets(scene);
  if (!sheets) {
    restorePlayerBasePose(scene);
    return;
  }

  const combat = scene.actionCombatState;
  if (combat) {
    const swingPattern = resolveSwingPattern(combat);
    if (swingPattern !== null && applyPoseSlotFrame(scene, sheets.combatTextureKey, resolveHeroSwingSlot(scene), swingPattern)) {
      return;
    }
    if (combat.dodgeIframesMs > 0) {
      const totalDodge = Math.max(1, combat.config.dodgeIframesMs);
      const ratio = 1 - Math.min(1, combat.dodgeIframesMs / totalDodge);
      const pattern = ratio < 0.28 ? 0 : ratio < 0.75 ? 1 : 2;
      if (applyPoseSlotFrame(scene, sheets.combatTextureKey, 1, pattern)) return;
    }
    if (combat.skillCharge) {
      const held = combat.skillCharge.heldMs ?? 0;
      const pattern = held < 200 ? 0 : held < 500 ? 1 : 2;
      if (applyPoseSlotFrame(scene, sheets.combatTextureKey, 6, pattern)) return;
    }
    if (combat.guarding) {
      const pattern = combat.playerFlashMs > 0 ? 1 : 0;
      if (applyPoseSlotFrame(scene, sheets.combatTextureKey, 5, pattern)) return;
    }
    if (combat.playerFlashMs > 0) {
      const pattern = combat.playerFlashMs > 100 ? 0 : 1;
      if (applyPoseSlotFrame(scene, sheets.combatTextureKey, 7, pattern)) return;
    }
  }

  if (furniturePushFrames(scene) !== undefined) {
    const pattern = scene.moveElapsedFrames <= 2 ? 0 : Math.floor(scene.moveProgress * 4) % 2;
    if (applyPoseSlotFrame(scene, sheets.minigameTextureKey, 6, pattern)) return;
  }

  if (scene.moving && scene.playerSlideKind !== null) {
    const pattern = Math.abs(Math.trunc(scene.walkFrame)) % 3;
    if (applyPoseSlotFrame(scene, sheets.exploreTextureKey, 6, pattern)) return;
  }

  if (scene.dashing && scene.moving) {
    const pattern = WALK_PATTERN_SEQUENCE[Math.abs(Math.trunc(scene.walkFrame)) % WALK_PATTERN_SEQUENCE.length] ?? 1;
    if (applyPoseSlotFrame(scene, sheets.combatTextureKey, 0, pattern)) return;
  }

  restorePlayerBasePose(scene);
}
