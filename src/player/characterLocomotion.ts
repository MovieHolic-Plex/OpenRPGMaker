import { CHARSET_FRAME_HEIGHT, CHARSET_FRAME_WIDTH } from "@/assets/easyrpgRtp";
import { characterBaseOrigin } from "@/player/characterOrigin";
import { RUN_CYCLE_STEPS, runStepBodyDy } from "@/player/characterRunSheet";
import { furniturePushFrames } from "@/player/furniturePushAnimation";
import type { Dir } from "@/player/input";
import { playerCharacterScale } from "@/player/playerCharacterScale";
import { doorWalkInActive } from "@/player/playSceneDoorEntry";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { reliefFieldOf } from "@/player/reliefStrips";
import { isSideViewMap } from "@/player/sideViewPhysics";
import { readSceneSubtilePosition } from "@/player/subtileState";
import { footLift } from "@/project/relief/screen";
import { mapTileSize } from "@/project/tileGeometry";
import { boardedVehicleId } from "@/project/vehicles";

function prefersReducedMotion(): boolean {
  if (typeof window === "undefined" || typeof window.matchMedia !== "function") return false;
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

export interface SwingPulseSnapshot {
  readonly progress: number;
  readonly facing: Dir;
  readonly finisher: boolean;
  readonly thrust: boolean;
}

export interface HurtJoltSnapshot {
  readonly progress: number;
  readonly dx: number;
  readonly dy: number;
}

export interface LocomotionPoseInput {
  readonly moving: boolean;
  readonly dashing: boolean;
  readonly moveProgress: number;
  readonly facing: Dir;
  readonly combatActive: boolean;
  readonly guarding: boolean;
  readonly parryFlash: boolean;
  readonly dodgeProgress: number | null;
  readonly swing: SwingPulseSnapshot | null;
  readonly hurt: HurtJoltSnapshot | null;
}

export interface LocomotionPose {
  readonly scaleX: number;
  readonly scaleY: number;
  /** 정수 픽셀 단위 가로 오프셋(우측 +px). Mixel 방지를 위해 항상 정수 픽셀로 양자화된다. */
  readonly offsetX: number;
  /** 정수 픽셀 단위 세로 리프트(위쪽 +px). Mixel 방지를 위해 항상 정수 픽셀로 양자화된다. */
  readonly liftY: number;
  /** 24×32 픽셀아트 외곽선 및 Phaser 4 쿼드 보존을 위해 본체 회전은 항상 0°로 고정한다. */
  readonly targetAngleDeg: 0;
}

interface ActiveSwingPulse {
  elapsedMs: number;
  readonly durationMs: number;
  readonly facing: Dir;
  readonly finisher: boolean;
  readonly thrust: boolean;
}

interface ActiveHurtJolt {
  elapsedMs: number;
  readonly durationMs: number;
  readonly dx: number;
  readonly dy: number;
}

interface SceneLocomotionState {
  lastWorldTileX: number;
  lastWorldTileY: number;
  hasLastWorldTile: boolean;
  runDistanceTiles: number;
  runStep: number;
  lastDustStepIndex: number;
  sprintBridgeMs: number;
  wasSprinting: boolean;
  lastSprintFacing: Dir | null;
  wasDodging: boolean;
  dodgeTotalMs: number;
  swing: ActiveSwingPulse | null;
  hurt: ActiveHurtJolt | null;
  dirtyTransform: boolean;
}

/** 한 보폭 프레임당 전진 타일 거리(0.52칸 × 4프레임 = 2.08칸이 좌·우 1주기 → 발 미끄러짐 0). */
const RUN_FRAME_DISTANCE_TILES = 0.52;
/** 타일 경계 착지 1틱(16.7ms) 동안 moving=false 로 잠깐 떨어져도 질주 포즈가 깜빡이지 않게 잇는 브리지. */
const SPRINT_BOUNDARY_BRIDGE_MS = 42;
const HURT_JOLT_DURATION_MS = 110;

const locomotionStates = new WeakMap<object, SceneLocomotionState>();

function clamp01(value: number): number {
  if (!Number.isFinite(value)) return 0;
  return Math.max(0, Math.min(1, value));
}

function dirVector(dir: Dir): { readonly x: number; readonly y: number } {
  switch (dir) {
    case "right":
      return { x: 1, y: 0 };
    case "left":
      return { x: -1, y: 0 };
    case "down":
      return { x: 0, y: 1 };
    case "up":
      return { x: 0, y: -1 };
  }
}

function getOrCreateState(scene: object): SceneLocomotionState {
  let state = locomotionStates.get(scene);
  if (!state) {
    state = {
      lastWorldTileX: 0,
      lastWorldTileY: 0,
      hasLastWorldTile: false,
      runDistanceTiles: 0,
      runStep: 0,
      lastDustStepIndex: -1,
      sprintBridgeMs: 0,
      wasSprinting: false,
      lastSprintFacing: null,
      wasDodging: false,
      dodgeTotalMs: 220,
      swing: null,
      hurt: null,
      dirtyTransform: false,
    };
    locomotionStates.set(scene, state);
  }
  return state;
}

function fractionalTileOf(scene: PlaySceneContext): { readonly x: number; readonly y: number } {
  const subtile = readSceneSubtilePosition(scene);
  if (subtile) return subtile;
  if (
    scene.moving &&
    scene.movingFrom &&
    scene.movingTo &&
    typeof scene.moveProgress === "number" &&
    Number.isFinite(scene.moveProgress)
  ) {
    const t = clamp01(scene.moveProgress);
    return {
      x: scene.movingFrom.x + (scene.movingTo.x - scene.movingFrom.x) * t,
      y: scene.movingFrom.y + (scene.movingTo.y - scene.movingFrom.y) * t,
    };
  }
  return { x: scene.tileX ?? 0, y: scene.tileY ?? 0 };
}

/**
 * 실제 이동 거리 기반 단일 질주 보폭 위상(0..3) 조회.
 * 타일 경계 1틱 깜빡임 없이 연속 보폭을 유지하며, 멈추거나 Shift 를 떼면 즉시 null 을 반환한다.
 */
export function activePlayerRunStep(scene: PlaySceneContext): number | null {
  if (
    !scene.player ||
    scene.running ||
    scene.playerHop !== null ||
    doorWalkInActive(scene) ||
    Boolean(boardedVehicleId(scene.session)) ||
    (scene.map && isSideViewMap(scene.map)) ||
    furniturePushFrames(scene) !== undefined ||
    (scene.playerSlideKind !== null && scene.playerSlideKind !== undefined)
  ) {
    return null;
  }
  const state = getOrCreateState(scene);
  const pos = fractionalTileOf(scene);
  if (!state.hasLastWorldTile) {
    state.lastWorldTileX = pos.x;
    state.lastWorldTileY = pos.y;
    state.hasLastWorldTile = true;
  }

  if (!scene.dashing) {
    state.sprintBridgeMs = 0;
    state.runDistanceTiles = 0;
    state.lastWorldTileX = pos.x;
    state.lastWorldTileY = pos.y;
    return null;
  }

  if (scene.moving) {
    const dx = pos.x - state.lastWorldTileX;
    const dy = pos.y - state.lastWorldTileY;
    const dist = Math.hypot(dx, dy);
    if (dist > 0 && dist < 2.5) {
      state.runDistanceTiles += dist;
    }
    state.lastWorldTileX = pos.x;
    state.lastWorldTileY = pos.y;
    state.sprintBridgeMs = SPRINT_BOUNDARY_BRIDGE_MS;
    state.runStep = Math.floor(state.runDistanceTiles / RUN_FRAME_DISTANCE_TILES) % RUN_CYCLE_STEPS;
    return state.runStep;
  }

  state.lastWorldTileX = pos.x;
  state.lastWorldTileY = pos.y;
  if (state.sprintBridgeMs > 0) {
    return state.runStep;
  }
  return null;
}

/** 현재 프레임 주인공의 정수 도트 체공 변위(0 또는 -1px, 무기 손 앵커 동기화용). */
export function currentPlayerSpritePixelDy(scene: PlaySceneContext): number {
  const combat = scene.actionCombatState;
  if (combat && combat.dodgeIframesMs > 0) {
    const total = Math.max(1, combat.config.dodgeIframesMs);
    const ratio = clamp01(1 - combat.dodgeIframesMs / total);
    return -1 - Math.round(2 * Math.sin(ratio * Math.PI));
  }
  const step = activePlayerRunStep(scene);
  if (step !== null) return runStepBodyDy(step);
  return 0;
}

/**
 * 무회전(angle=0°)·정수 픽셀 격자 보존형 마이크로 모션 평가기.
 * 질주 자체의 1px 리프트·전경사는 `characterRunSheet` 의 4프레임 정수 도트가 직접 담당하므로
 * 여기서는 회피 스텝(정수 2px 도약), 가드 브레이스(정수 ±1px), 3박자 공격 런지(정수 -1→+3/+4px), 피격 반동만 계산한다.
 */
export function evaluateLocomotionPose(input: LocomotionPoseInput): LocomotionPose {
  let offsetX = 0;
  let liftY = 0;

  if (input.dodgeProgress !== null) {
    const t = clamp01(input.dodgeProgress);
    liftY += Math.round(2 * Math.sin(t * Math.PI));
  }

  if (input.guarding && input.dodgeProgress === null) {
    const bracePx = input.parryFlash ? 2 : -1;
    if (input.facing === "right") offsetX += bracePx;
    else if (input.facing === "left") offsetX -= bracePx;
    else if (input.facing === "down") liftY -= Math.round(bracePx * 0.5);
    else liftY += Math.round(bracePx * 0.5);
  }

  if (input.swing !== null) {
    const t = clamp01(input.swing.progress);
    const peakPx = input.swing.finisher ? 4 : input.swing.thrust ? 4 : 3;
    let rawReach = 0;
    if (t < 0.14) {
      rawReach = -1 * (t / 0.14);
    } else if (t < 0.45) {
      const u = (t - 0.14) / 0.31;
      rawReach = -1 + (peakPx + 1) * (1 - Math.pow(1 - u, 2.2));
    } else {
      const r = (t - 0.45) / 0.55;
      rawReach = peakPx * Math.pow(1 - r, 2.0);
    }
    const reach = Math.round(rawReach);
    switch (input.swing.facing) {
      case "right":
        offsetX += reach;
        break;
      case "left":
        offsetX -= reach;
        break;
      case "down":
        liftY -= reach;
        break;
      case "up":
        liftY += reach;
        break;
    }
  }

  if (input.hurt !== null) {
    const t = clamp01(input.hurt.progress);
    const jolt = Math.round(3 * Math.pow(1 - t, 2));
    offsetX += Math.round(input.hurt.dx * jolt);
    liftY -= Math.round(input.hurt.dy * jolt);
  }

  return {
    scaleX: 1,
    scaleY: 1,
    offsetX,
    liftY,
    targetAngleDeg: 0,
  };
}

export function triggerCharacterSwingPulse(
  scene: PlaySceneContext,
  options: { readonly facing: Dir; readonly finisher?: boolean; readonly thrust?: boolean; readonly durationMs?: number },
): void {
  const state = getOrCreateState(scene);
  state.swing = {
    elapsedMs: 0,
    durationMs: Math.max(110, options.durationMs ?? (options.finisher ? 195 : 155)),
    facing: options.facing,
    finisher: options.finisher === true,
    thrust: options.thrust === true,
  };
}

export function triggerCharacterHurtJolt(
  scene: PlaySceneContext,
  fromTileX: number,
  fromTileY: number,
): void {
  const state = getOrCreateState(scene);
  let dx = (scene.tileX ?? 0) - fromTileX;
  let dy = (scene.tileY ?? 0) - fromTileY;
  const len = Math.hypot(dx, dy);
  if (len > 0.001) {
    dx /= len;
    dy /= len;
  } else {
    const fallback = dirVector(scene.facing ?? "down");
    dx = -fallback.x;
    dy = -fallback.y;
  }
  state.hurt = {
    elapsedMs: 0,
    durationMs: HURT_JOLT_DURATION_MS,
    dx,
    dy,
  };
}

/**
 * 도트 규격 준수 정사각 픽셀 먼지 칩(2×2px · 1×1px, 정수 좌표 스냅 — 벡터 원 `add.circle` 금지!).
 * 실제 발 접지 프레임(Contact 0·2), 급선회 스키드, 순간 회피 도약/착지 접점에서만 터진다.
 */
export function spawnFootstepDust(
  scene: PlaySceneContext,
  facing: Dir,
  kind: "footfall" | "skid-turn" | "dodge-launch" | "dodge-land",
): void {
  if (prefersReducedMotion()) return;
  const addRect = (scene.add as { rectangle?: (x: number, y: number, w: number, h: number, color: number, alpha?: number) => Phaser.GameObjects.Rectangle } | undefined)?.rectangle;
  if (typeof addRect !== "function" || typeof scene.tweens?.add !== "function" || !scene.player) return;
  const px = scene.player.x;
  const rawPy = scene.player.y;
  if (typeof px !== "number" || typeof rawPy !== "number") return;
  const tileSize = Math.max(1, mapTileSize(scene.map));
  const reliefField = scene.map ? reliefFieldOf(scene.map.relief) : null;
  const liftPx = reliefField ? footLift(reliefField, px / tileSize, rawPy / tileSize) * tileSize : 0;
  const py = rawPy - liftPx;

  const baseScale = Math.max(1, Math.round(scene.map ? playerCharacterScale(scene) : 1));
  const dir = dirVector(facing);
  const count = kind === "footfall" ? 2 : 3;
  const baseDepth = Math.max(0, (typeof scene.player.depth === "number" ? scene.player.depth : 10) - 0.35);

  for (let i = 0; i < count; i += 1) {
    const spread = Math.round((i - (count - 1) * 0.5) * 3 * baseScale);
    const perpX = -dir.y * spread;
    const perpY = dir.x * Math.round(spread * 0.5);
    const startX = Math.round(px - dir.x * 3 * baseScale + perpX);
    const startY = Math.round(py - 1 * baseScale + perpY);
    const chipSize = (i === 0 && kind !== "footfall" ? 2 : i % 2 === 0 ? 2 : 1) * baseScale;
    const color = i % 2 === 0 ? 0xe8dfd0 : 0xc9bca8;
    const chip = addRect.call(scene.add, startX, startY, chipSize, chipSize, color, kind === "footfall" ? 0.62 : 0.78);
    chip.setOrigin?.(0.5, 0.5);
    chip.setDepth?.(baseDepth);

    const driftBack = (kind === "footfall" ? 4 : 6) * baseScale;
    const targetX = Math.round(startX - dir.x * driftBack + perpX * 0.5);
    const targetY = Math.round(startY - dir.y * Math.round(driftBack * 0.5) - (2 + i) * baseScale);

    scene.tweens.add({
      targets: chip,
      x: targetX,
      y: targetY,
      alpha: 0,
      duration: kind === "footfall" ? 135 : 185,
      ease: "Linear",
      onComplete: () => chip.destroy?.(),
    });
  }
}

function clearSpriteAngle(sprite: object): void {
  const candidate = sprite as { setAngle?: (deg: number) => unknown; angle?: number };
  if (typeof candidate.setAngle === "function" && candidate.angle) {
    candidate.setAngle(0);
  } else if ("angle" in candidate && typeof candidate.angle === "number" && candidate.angle !== 0) {
    candidate.angle = 0;
  }
}

function spriteFrameDimensions(sprite: object): { readonly width: number; readonly height: number } {
  const candidate = sprite as {
    readonly width?: number;
    readonly height?: number;
    readonly frame?: { readonly realWidth?: number; readonly realHeight?: number };
  };
  const width =
    typeof candidate.frame?.realWidth === "number" && candidate.frame.realWidth > 0
      ? candidate.frame.realWidth
      : typeof candidate.width === "number" && candidate.width > 0
        ? candidate.width
        : CHARSET_FRAME_WIDTH;
  const height =
    typeof candidate.frame?.realHeight === "number" && candidate.frame.realHeight > 0
      ? candidate.frame.realHeight
      : typeof candidate.height === "number" && candidate.height > 0
        ? candidate.height
        : CHARSET_FRAME_HEIGHT;
  return { width, height };
}

export function resetCharacterLocomotion(scene: PlaySceneContext): void {
  const state = locomotionStates.get(scene);
  const player = scene.player;
  if (!state || !player) return;
  state.swing = null;
  state.hurt = null;
  state.wasSprinting = false;
  state.wasDodging = false;
  state.sprintBridgeMs = 0;
  state.runDistanceTiles = 0;
  state.lastDustStepIndex = -1;
  if (!state.dirtyTransform) return;
  state.dirtyTransform = false;
  const baseScale = scene.map ? playerCharacterScale(scene) : 1;
  player.setScale?.(baseScale, baseScale);
  const baseOrigin = characterBaseOrigin(player);
  player.setOrigin?.(baseOrigin.x, baseOrigin.y);
  clearSpriteAngle(player);
}

/**
 * 매 프레임 주인공의 거리 기반 질주 보폭·도트 발먼지·정수 픽셀 전투 오프셋을 동기화한다.
 * 본체 회전(angle)과 연속 비정수 스케일은 일절 사용하지 않아 1px 도트 외곽선을 100% 보존한다.
 */
export function syncCharacterLocomotion(scene: PlaySceneContext, deltaMs: number): void {
  const player = scene.player;
  if (!player) return;

  if (
    scene.playerHop !== null ||
    doorWalkInActive(scene) ||
    Boolean(boardedVehicleId(scene.session)) ||
    (scene.map && isSideViewMap(scene.map)) ||
    furniturePushFrames(scene) !== undefined ||
    (scene.playerSlideKind !== null && scene.playerSlideKind !== undefined)
  ) {
    if (scene.playerHop === null && !doorWalkInActive(scene)) {
      resetCharacterLocomotion(scene);
    } else {
      clearSpriteAngle(player);
    }
    return;
  }

  const state = getOrCreateState(scene);
  const dt = Math.max(0, Math.min(80, deltaMs));
  const combat = scene.actionCombatState ?? null;
  const reduced = prefersReducedMotion();

  if (!scene.moving && state.sprintBridgeMs > 0 && dt > 0) {
    state.sprintBridgeMs = Math.max(0, state.sprintBridgeMs - dt);
    if (state.sprintBridgeMs === 0) {
      state.runDistanceTiles = 0;
      state.lastDustStepIndex = -1;
    }
  }

  if (state.swing) {
    state.swing.elapsedMs += dt;
    if (state.swing.elapsedMs >= state.swing.durationMs) state.swing = null;
  }
  if (state.hurt) {
    state.hurt.elapsedMs += dt;
    if (state.hurt.elapsedMs >= state.hurt.durationMs) state.hurt = null;
  }

  const activeDodgeMs = Math.max(combat?.dodgeRollMs ?? 0, combat?.dodgeIframesMs ?? 0);
  const dodgingNow = activeDodgeMs > 0 && Boolean(combat);
  if (dodgingNow && !state.wasDodging) {
    state.dodgeTotalMs = Math.max(160, activeDodgeMs);
    spawnFootstepDust(scene, scene.facing, "dodge-launch");
  } else if (!dodgingNow && state.wasDodging) {
    spawnFootstepDust(scene, scene.facing, "dodge-land");
  }
  state.wasDodging = dodgingNow;

  // 거리 기반 질주 접지(Contact 0·2) 발먼지 & 급선회 스키드 먼지
  const runStep = activePlayerRunStep(scene);
  const sprintingNow = runStep !== null && !dodgingNow;
  if (sprintingNow) {
    const rawStepIndex = Math.floor(state.runDistanceTiles / RUN_FRAME_DISTANCE_TILES);
    if (!state.wasSprinting) {
      state.lastSprintFacing = scene.facing;
      state.lastDustStepIndex = rawStepIndex;
      spawnFootstepDust(scene, scene.facing, "footfall");
    } else {
      if (state.lastSprintFacing && state.lastSprintFacing !== scene.facing) {
        spawnFootstepDust(scene, scene.facing, "skid-turn");
        state.lastSprintFacing = scene.facing;
      }
      if (rawStepIndex !== state.lastDustStepIndex && (runStep === 0 || runStep === 2)) {
        state.lastDustStepIndex = rawStepIndex;
        spawnFootstepDust(scene, scene.facing, "footfall");
      }
    }
  } else {
    state.lastDustStepIndex = -1;
  }
  state.wasSprinting = sprintingNow;

  const dodgeProgress = dodgingNow
    ? clamp01(1 - activeDodgeMs / Math.max(1, state.dodgeTotalMs))
    : null;

  const pose = reduced
    ? { scaleX: 1, scaleY: 1, offsetX: 0, liftY: 0, targetAngleDeg: 0 as const }
    : evaluateLocomotionPose({
        moving: Boolean(scene.moving),
        dashing: Boolean(scene.dashing),
        moveProgress: scene.moveProgress ?? 0,
        facing: scene.facing ?? "down",
        combatActive: Boolean(combat) && !scene.running,
        guarding: Boolean(combat?.guarding),
        parryFlash: (combat?.parryFlashMs ?? 0) > 0,
        dodgeProgress,
        swing: state.swing
          ? {
              progress: state.swing.elapsedMs / state.swing.durationMs,
              facing: state.swing.facing,
              finisher: state.swing.finisher,
              thrust: state.swing.thrust,
            }
          : null,
        hurt: state.hurt
          ? {
              progress: state.hurt.elapsedMs / state.hurt.durationMs,
              dx: state.hurt.dx,
              dy: state.hurt.dy,
            }
          : null,
      });

  const isNeutral = pose.offsetX === 0 && pose.liftY === 0;
  if (isNeutral && !state.dirtyTransform) {
    return;
  }

  const baseScale = scene.map ? playerCharacterScale(scene) : 1;
  player.setScale?.(baseScale, baseScale);
  clearSpriteAngle(player);

  if (typeof player.setOrigin === "function") {
    const baseOrigin = characterBaseOrigin(player);
    if (isNeutral) {
      player.setOrigin(baseOrigin.x, baseOrigin.y);
    } else {
      const { width, height } = spriteFrameDimensions(player);
      const denomX = Math.max(1, width * Math.abs(baseScale));
      const denomY = Math.max(1, height * Math.abs(baseScale));
      player.setOrigin(baseOrigin.x - pose.offsetX / denomX, baseOrigin.y + pose.liftY / denomY);
    }
  }

  state.dirtyTransform = !isNeutral;
}

/** 동료(팔로워)는 Phaser 4 쿼드 보존을 위해 회전·원점 변위를 일절 걸지 않고 순수 4프레임 질주 시트만 사용한다. */
export function applyFollowerLocomotion(sprite: object): void {
  clearSpriteAngle(sprite);
}

export function resetFollowerLocomotion(sprite: object): void {
  const candidate = sprite as { setOrigin?: (x: number, y: number) => unknown };
  if (typeof candidate.setOrigin === "function") {
    const baseOrigin = characterBaseOrigin(sprite);
    candidate.setOrigin(baseOrigin.x, baseOrigin.y);
  }
  clearSpriteAngle(sprite);
}
