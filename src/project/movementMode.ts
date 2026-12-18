import { isActionCombatMap } from "@/project/actionCombat";
import type { GameMap, MapMovementMode, MovementMode, Project, TileCollisionShapeCode } from "@/project/types";
import { boardedVehicleId } from "@/project/vehicles";
import { isWorldPaceMap } from "@/project/worldMapPace";

export const TILE_COLLISION_SHAPE_CODES: ReadonlySet<TileCollisionShapeCode> = new Set<TileCollisionShapeCode>([
  "none",
  "full",
  "bottomHalf",
  "topHalf",
  "leftHalf",
  "rightHalf",
  "wallBase",
  "pillar",
  "slopeNE",
  "slopeNW",
  "slopeSE",
  "slopeSW",
  "q1",
  "q2",
  "q3",
  "q4",
  "q5",
  "q6",
  "q7",
  "q8",
  "q9",
  "q10",
  "q11",
  "q12",
  "q13",
  "q14",
  "q15",
]);

export function isMovementMode(value: unknown): value is MovementMode {
  return value === "grid" || value === "pixel";
}

export function isMapMovementMode(value: unknown): value is MapMovementMode {
  return value === "inherit" || value === "grid" || value === "pixel";
}

export function isTileCollisionShapeCode(value: unknown): value is TileCollisionShapeCode {
  return typeof value === "string" && TILE_COLLISION_SHAPE_CODES.has(value as TileCollisionShapeCode);
}

/**
 * 현재 맵에서 주인공이 사용할 이동 물리 모드("grid" | "pixel")를 결정한다.
 *
 * 강제 그리드("grid") 예외:
 * - 옆보기(sideView) 플랫폼 물리 맵
 * - 월드맵 키트 / 세계지도 보폭 맵
 * - 탑승형 탈것(소형선·대형선·비행선·광산수레 등) 탑승 중
 *
 * 우선순위:
 * 1. `map.movementMode` 가 `"grid"` 또는 `"pixel"` 로 명시된 경우 그 값.
 * 2. `project.system.movementMode` 가 `"pixel"` 또는 `"grid"` 로 명시된 경우 그 값.
 * 3. 실시간 액션 전투 맵(`isActionCombatMap`)이고 `fourWayMovement` 가 아니며 `subtileMovement !== false` 이면 `"pixel"`.
 * 4. 그 외 모든 고전 JRPG·수집·농장·추리·퍼즐 맵은 `"grid"` (기존 559개 그리드 가정 모듈 0% 회귀).
 */
export function resolveMapMovementMode(
  project: Project,
  map: GameMap | undefined | null,
  session?: Parameters<typeof boardedVehicleId>[0] | null,
): MovementMode {
  if (!map) return "grid";
  if (map.sideView === true) return "grid";
  if (map.worldmapSource !== undefined || isWorldPaceMap(map)) return "grid";
  if (session && boardedVehicleId(session) !== undefined) return "grid";

  if (map.movementMode === "grid") return "grid";
  if (map.movementMode === "pixel") return "pixel";

  if (project.system.movementMode === "pixel") return "pixel";
  if (project.system.movementMode === "grid") return "grid";

  if (isActionCombatMap(project, map)) {
    if (project.system.actionCombat?.fourWayMovement === true) return "grid";
    if (project.system.actionCombat?.subtileMovement === false) return "grid";
    return "pixel";
  }

  return "grid";
}
