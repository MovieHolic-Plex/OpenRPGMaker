import { actor1PoseSheetsForIndex, type Actor1AutoPoseSheetKeys } from "@/assets/actorPosesCharsets";
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import { boardedVehicleId } from "@/project/vehicles";
import { activePlayerRunStep } from "./characterLocomotion";
import { setCharacterBaseOrigin } from "./characterOrigin";
import { ensureCharacterRunSheet, runSheetFrameIndex } from "./characterRunSheet";
import { furniturePushFrames } from "./furniturePushAnimation";
import { doorWalkInActive } from "./playSceneDoorEntry";
import type { PlaySceneContext } from "./playSceneTypes";

const ACTOR1_BASE_TEXTURE = "tex_easyrpg_charset_actor1";
const WALK_PATTERN_SEQUENCE = [0, 1, 2, 1] as const;

/** 일시적 자동 포즈·전용 질주 텍스처가 실제로 씌워진 키만 추적해 외부 텍스처나 부분 스텁을 덮어쓰지 않는다. */
const activeAutoPoseTextures = new WeakMap<object, string>();

function resolveLeadActor1PoseSheets(scene: PlaySceneContext): Actor1AutoPoseSheetKeys | null {
  if (scene.playerSprite?.texture !== ACTOR1_BASE_TEXTURE) return null;
  if (boardedVehicleId(scene.session)) return null;
  return actor1PoseSheetsForIndex(scene.playerSprite.characterIndex);
}

/** 선두 캐릭터가 내장 Actor1(0~7) 4방향 전투 포즈 시트 대상인지 판정한다(방패 가드·차지·점프 등 활용). */
export function hasLeadActor1PoseSheets(scene: PlaySceneContext): boolean {
  return resolveLeadActor1PoseSheets(scene) !== null;
}

/** 현재 프레임에 자동 포즈 또는 전용 질주 텍스처가 활성 적용되어 있는지 반환한다. */
export function hasActivePlayerAutoPose(scene: PlaySceneContext): boolean {
  return Boolean(scene.player && activeAutoPoseTextures.has(scene.player));
}

function hasPoseTexture(scene: PlaySceneContext, textureKey: string): boolean {
  return typeof scene.textures?.exists === "function" && scene.textures.exists(textureKey);
}

function applyDirectPoseFrame(
  scene: PlaySceneContext,
  textureKey: string,
  frameIndex: number,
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
    setCharacterBaseOrigin(player, scene.playerSprite?.origin);
  }
  activeAutoPoseTextures.set(player, textureKey);
  player.setFrame(frameIndex);
  return true;
}

function applyPoseSlotFrame(
  scene: PlaySceneContext,
  textureKey: string,
  characterIndex: number,
  pattern: number,
): boolean {
  return applyDirectPoseFrame(
    scene,
    textureKey,
    charsetFrameIndex({
      characterIndex,
      direction: scene.facing,
      pattern,
    }),
  );
}

/** 일시적 액션·탐험·질주 포즈가 끝났을 때 선두 캐릭터의 정본 보행 텍스처로 즉시 복원한다. */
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
 */
export function applyPlayerHopAutoPose(scene: PlaySceneContext, progress: number): boolean {
  const sheets = resolveLeadActor1PoseSheets(scene);
  if (!sheets) return false;
  const clamped = Math.max(0, Math.min(1, progress));
  const pattern = clamped < 0.22 ? 0 : clamped < 0.82 ? 1 : 2;
  return applyPoseSlotFrame(scene, sheets.exploreTextureKey, 0, pattern);
}

/**
 * 매 틱·전투 갱신 말미에 선두 파티원의 질주(전 캐릭터 공통 4프레임 정수 도트 질주 시트) 및
 * Actor1(0~7) 전용 가드·차지·피격·밀기·슬라이드 자동 포즈를 동기화한다.
 */
export function syncPlayerAutoPose(scene: PlaySceneContext): boolean {
  if (!scene.player || !scene.playerSprite) return false;
  if (scene.playerHop || doorWalkInActive(scene)) return false;

  const sheets = resolveLeadActor1PoseSheets(scene);
  const combat = scene.actionCombatState;

  // 1) 순간 회피(B/Ctrl/더블탭 Shift): 납작하게 엎드리는 구형 Slot 1 대신 전 캐릭터 등신대 도약 질주 프레임(1 → 3) 사용
  if (combat && combat.dodgeIframesMs > 0 && !boardedVehicleId(scene.session)) {
    const runKey = ensureCharacterRunSheet(scene, scene.playerSprite.texture, scene.playerSprite.characterIndex);
    if (runKey) {
      const totalDodge = Math.max(1, combat.config.dodgeIframesMs);
      const ratio = 1 - Math.min(1, combat.dodgeIframesMs / totalDodge);
      const evadeStep = ratio < 0.55 ? 1 : 3;
      if (applyDirectPoseFrame(scene, runKey, runSheetFrameIndex(scene.facing, evadeStep))) {
        return true;
      }
    }
  }

  // 2) Actor1 전용 상체 상태 포즈 (차지 · 방패 가드 · 정지 피격 · 가구 밀기 · 얼음 슬라이드)
  if (sheets) {
    if (combat) {
      if (combat.skillCharge) {
        const held = combat.skillCharge.heldMs ?? 0;
        const pattern = held < 200 ? 0 : held < 500 ? 1 : 2;
        if (applyPoseSlotFrame(scene, sheets.combatTextureKey, 6, pattern)) return true;
      }
      // 가드(combat.guarding)는 Slot 5 고정 석상 포즈(북향 "up" 에 정면 얼굴·고정 검방패가 박혀 있고 다리가 0프레임으로 얼어붙어
      // 게걸음 시 바닥을 미끄러지던 원화)를 쓰지 않는다. 정본 4방향 보행/대기 다리 모션 + 실제 장착 무기 크로스가드로 구동한다.
      // 북향("up") Slot 7 피격 원화에 정면 눈이 그려져 있어 피격 순간 고개가 180° 뒤집히는 결함을 막기 위해 북향은 기본 방향 칩+리코일을 유지한다.
      if (
        scene.facing !== "up" &&
        combat.playerFlashMs > 0 &&
        (combat.swingCooldownMs ?? 0) <= 0 &&
        combat.dodgeIframesMs <= 0
      ) {
        const pattern = combat.playerFlashMs > 100 ? 0 : 1;
        if (applyPoseSlotFrame(scene, sheets.combatTextureKey, 7, pattern)) return true;
      }
    }

    if (furniturePushFrames(scene) !== undefined) {
      const pattern = scene.moveElapsedFrames <= 2 ? 0 : Math.floor(scene.moveProgress * 4) % 2;
      if (applyPoseSlotFrame(scene, sheets.minigameTextureKey, 6, pattern)) return true;
    }

    if (scene.moving && scene.playerSlideKind !== null) {
      const pattern = Math.abs(Math.trunc(scene.walkFrame)) % 3;
      if (applyPoseSlotFrame(scene, sheets.exploreTextureKey, 6, pattern)) return true;
    }
  }

  // 3) 지속 질주(Shift 홀드): 전 캐릭터(Actor1 · Scarloxy · FantasyPeople 200+) 공통 4보폭 정수 도트 질주 시트 구동
  const runStep = activePlayerRunStep(scene);
  if (runStep !== null && (combat?.swingCooldownMs ?? 0) <= 0) {
    const runKey = ensureCharacterRunSheet(scene, scene.playerSprite.texture, scene.playerSprite.characterIndex);
    if (runKey && applyDirectPoseFrame(scene, runKey, runSheetFrameIndex(scene.facing, runStep))) {
      return true;
    }
    // 캔버스가 없는 헤드리스 단위 테스트 더블(test/playerAutoPose.test.ts)에서는 기존 combatTextureKey Slot 0 계약을 유지한다.
    if (sheets && scene.dashing && scene.moving) {
      const pattern = WALK_PATTERN_SEQUENCE[Math.abs(Math.trunc(scene.walkFrame)) % WALK_PATTERN_SEQUENCE.length] ?? 1;
      if (applyPoseSlotFrame(scene, sheets.combatTextureKey, 0, pattern)) return true;
    }
  }

  restorePlayerBasePose(scene);
  return false;
}
