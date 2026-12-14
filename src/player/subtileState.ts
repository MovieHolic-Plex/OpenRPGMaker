import {
  createSubtileRollState,
  startSubtileRoll,
  SUBTILE_ROLL_DEFAULT_MS,
  SUBTILE_ROLL_DISTANCE_TILES,
  type SubtileRollState,
} from "@/battle/action/subtilePhysics";
import type { Dir } from "@/project/types";

export interface SceneSubtileRuntime {
  mapId: string;
  x: number;
  y: number;
  anchorX: number;
  anchorY: number;
  active: boolean;
  freeWalking: boolean;
  roll: SubtileRollState;
  lastInputX: number;
  lastInputY: number;
  wasPassThroughEnemies: boolean;
  pushTargetEventId: string;
  pushHoldMs: number;
  touchCooldowns: Map<string, number>;
}

const subtileSceneStates = new WeakMap<object, SceneSubtileRuntime>();

export function subtileStateForScene(scene: object): SceneSubtileRuntime {
  let state = subtileSceneStates.get(scene);
  if (!state) {
    state = {
      mapId: "",
      x: 0,
      y: 0,
      anchorX: 0,
      anchorY: 0,
      active: false,
      freeWalking: false,
      roll: createSubtileRollState(),
      lastInputX: 0,
      lastInputY: 0,
      wasPassThroughEnemies: false,
      pushTargetEventId: "",
      pushHoldMs: 0,
      touchCooldowns: new Map(),
    };
    subtileSceneStates.set(scene, state);
  }
  return state;
}

export function resetSceneSubtileState(
  scene: object & { readonly map?: { readonly id?: string } },
  tileX: number,
  tileY: number,
): void {
  const st = subtileStateForScene(scene);
  st.mapId = scene.map?.id ?? "";
  st.x = tileX;
  st.y = tileY;
  st.anchorX = tileX;
  st.anchorY = tileY;
  st.freeWalking = false;
  st.roll.active = false;
  st.roll.elapsedMs = 0;
  st.wasPassThroughEnemies = false;
  st.pushTargetEventId = "";
  st.pushHoldMs = 0;
  st.touchCooldowns.clear();
}

/**
 * 현재 씬에서 서브타일("pixel") 물리 엔진이 플레이어 좌표를 소유하고 있으면 연속 실수 타일 좌표 `{ x, y }` 를 돌려준다.
 * 고전 그리드 모드거나 강제 루트·점프·얼음 슬라이드 중에는 `null` 을 돌려줘 기존 보간기가 그대로 작동한다.
 */
export function readSceneSubtilePosition(
  scene: object & {
    readonly map?: { readonly id?: string };
    readonly playerRoute?: unknown;
    readonly playerHop?: unknown;
    readonly playerSlide?: unknown;
  },
): { readonly x: number; readonly y: number } | null {
  const st = subtileSceneStates.get(scene);
  if (!st || !st.active) return null;
  if (scene.map?.id && st.mapId !== scene.map.id) return null;
  if (scene.playerRoute || scene.playerHop || scene.playerSlide) return null;
  return { x: st.x, y: st.y };
}

export function isSubtileFreeWalkActive(scene: object): boolean {
  const st = subtileSceneStates.get(scene);
  return Boolean(st && st.active && st.freeWalking && !st.roll.active);
}

export function isSubtileRollActive(scene: object): boolean {
  const st = subtileSceneStates.get(scene);
  return Boolean(st && st.active && st.roll.active);
}

export function triggerSceneSubtileDodgeRoll(
  scene: object,
  fallbackFacing: Dir,
  durationMs = SUBTILE_ROLL_DEFAULT_MS,
  totalTiles = SUBTILE_ROLL_DISTANCE_TILES,
): boolean {
  const st = subtileSceneStates.get(scene);
  if (!st || !st.active) return false;
  startSubtileRoll(st.roll, st.lastInputX, st.lastInputY, fallbackFacing, durationMs, totalTiles);
  st.freeWalking = false;
  return true;
}
