// project/structureObjectEdit.ts
// 「기물」 단위 편집의 순수 계층 — 찍힌 배치(GameMap.structurePlacements)를 통째로 옮기고·복제하고·
// 앞뒤를 바꾸는 계산만 한다. store·킷 정의·페인트 경로에는 의존하지 않는다(배선은 editor/structureObjectActions.ts).
//
// 규약은 structurePlacements.ts 를 그대로 따른다 — 배열 순서 = 겹침 순서(나중이 이김), 복원은 날것 대입.

import { setLayerTileAt } from "@/project/mapLayers";
import { clearTileStack } from "@/project/mapOverlayTiles";
import { structurePlacementsOf, structureRectFitsMap, type StructureRect } from "@/project/structurePlacements";
import type { GameMap, StructurePlacement } from "@/project/types";

export interface StructureCellRef {
  readonly dx: number;
  readonly dy: number;
  readonly layer: "lower" | "upper";
}

export type StructureReorderDirection = "front" | "back";

export function structureRectOf(placement: Pick<StructurePlacement, "x" | "y" | "w" | "h">): StructureRect {
  return { x: placement.x, y: placement.y, w: placement.w, h: placement.h };
}

export function structureRectsOverlap(a: StructureRect, b: StructureRect): boolean {
  return a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
}

/**
 * 사각형 안에서 막힌 칸. 판정은 호출자가 넘기는 통행 함수(맵의 실제 통행 데이터)가 한다 —
 * 기물 종류별 하드코딩 없이, 지금 맵에 놓인 타일 그대로를 읽는다.
 */
export function blockedCellsInRect(
  rect: StructureRect,
  isBlocked: (x: number, y: number) => boolean,
): readonly { readonly x: number; readonly y: number }[] {
  const cells: { x: number; y: number }[] = [];
  for (let y = rect.y; y < rect.y + rect.h; y += 1) {
    for (let x = rect.x; x < rect.x + rect.w; x += 1) {
      if (isBlocked(x, y)) cells.push({ x, y });
    }
  }
  return cells;
}

/** 끌어 옮긴 뒤의 사각형. 맵을 벗어나면 null. */
export function movedStructureRect(
  map: Pick<GameMap, "width" | "height">,
  placement: Pick<StructurePlacement, "x" | "y" | "w" | "h">,
  dx: number,
  dy: number,
): StructureRect | null {
  const rect = { x: placement.x + dx, y: placement.y + dy, w: placement.w, h: placement.h };
  return structureRectFitsMap(rect, map) ? rect : null;
}

/**
 * 복제본을 놓을 자리 — 원본 바로 오른쪽 → 아래 → 왼쪽 → 위 순서로, 맵 안이고 다른 기물과 겹치지 않는 첫 자리.
 * 네 곳이 다 막혔으면 null(호출자가 알린다). 원본과 맞붙게 두어야 「복제했다」가 눈에 바로 보인다.
 */
export function duplicateStructureOrigin(
  map: GameMap,
  placement: StructurePlacement,
): { readonly x: number; readonly y: number } | null {
  const others = structurePlacementsOf(map);
  const candidates = [
    { x: placement.x + placement.w, y: placement.y },
    { x: placement.x, y: placement.y + placement.h },
    { x: placement.x - placement.w, y: placement.y },
    { x: placement.x, y: placement.y - placement.h },
  ];
  for (const origin of candidates) {
    const rect = { x: origin.x, y: origin.y, w: placement.w, h: placement.h };
    if (!structureRectFitsMap(rect, map)) continue;
    if (others.some((other) => structureRectsOverlap(structureRectOf(other), rect))) continue;
    return origin;
  }
  return null;
}

/**
 * 앞/뒤 바꾸기의 새 배열 순서(id). 겹치는 기물이 없어 보이는 것이 달라지지 않으면 null.
 * - front: 이 기물보다 **나중에** 찍힌 것 중 겹치는 것이 있을 때만, 맨 끝(가장 위)으로 보낸다.
 * - back: 이 기물보다 **먼저** 찍힌 것 중 겹치는 것이 있을 때만, 그중 가장 이른 것 바로 앞으로 보낸다.
 */
export function structureReorderPlan(
  placements: readonly StructurePlacement[],
  placementId: string,
  direction: StructureReorderDirection,
): readonly string[] | null {
  const index = placements.findIndex((placement) => placement.id === placementId);
  if (index < 0) return null;
  const target = placements[index]!;
  const rect = structureRectOf(target);
  const ids = placements.map((placement) => placement.id);
  if (direction === "front") {
    const coveredByLater = placements.slice(index + 1).some((other) => structureRectsOverlap(structureRectOf(other), rect));
    if (!coveredByLater) return null;
    return [...ids.slice(0, index), ...ids.slice(index + 1), placementId];
  }
  const firstEarlier = placements.slice(0, index).findIndex((other) => structureRectsOverlap(structureRectOf(other), rect));
  if (firstEarlier < 0) return null;
  const rest = ids.filter((id) => id !== placementId);
  return [...rest.slice(0, firstEarlier), placementId, ...rest.slice(firstEarlier)];
}

/** 두 순서가 처음 갈라지는 자리. 같으면 길이. */
export function firstOrderDifference(previous: readonly string[], next: readonly string[]): number {
  const length = Math.min(previous.length, next.length);
  for (let index = 0; index < length; index += 1) {
    if (previous[index] !== next[index]) return index;
  }
  return length;
}

/**
 * 기물이 **실제로 칠한 칸·층만** `before` 로 날것 복원한다(structurePlacements 규약 3).
 * 사각형 전체를 되돌리는 restoreStructurePlacementTiles 와 달리, 기물을 찍은 뒤 그 둘레 바닥에
 * 새로 칠한 타일은 건드리지 않는다 — 기물을 옮겨도 바닥 작업이 지워지지 않게.
 */
/** `restoreStructureCells` 의 skipLayerCells 열쇠 — 층까지 넣어 같은 칸의 다른 층은 막지 않는다. */
export function structureLayerCellKey(layer: "lower" | "upper", index: number): string {
  return `${layer}:${index}`;
}

export function restoreStructureCells(
  map: GameMap,
  placement: StructurePlacement,
  cells: readonly StructureCellRef[],
  options: { readonly skipCells?: ReadonlySet<number>; readonly skipLayerCells?: ReadonlySet<string> } = {},
): number {
  const skipCells = options.skipCells ?? new Set<number>();
  const skipLayerCells = options.skipLayerCells ?? new Set<string>();
  let restored = 0;
  for (const cell of cells) {
    if (cell.dx < 0 || cell.dy < 0 || cell.dx >= placement.w || cell.dy >= placement.h) continue;
    const x = placement.x + cell.dx;
    const y = placement.y + cell.dy;
    if (x < 0 || y < 0 || x >= map.width || y >= map.height) continue;
    const index = y * map.width + x;
    if (skipCells.has(index) || skipLayerCells.has(structureLayerCellKey(cell.layer, index))) continue;
    const local = cell.dy * placement.w + cell.dx;
    const tile = cell.layer === "lower" ? placement.before.lower[local] : placement.before.upper[local];
    if (tile === undefined) continue;
    clearTileStack(map, cell.layer, index);
    if (cell.layer === "lower") {
      map.lowerTiles[index] = tile;
      const lo2 = placement.before.lowerOverlay?.[local];
      if (lo2 !== undefined) setLayerTileAt(map, 2, index, lo2);
    } else {
      map.upperTiles[index] = tile;
      const up2 = placement.before.upperOverlay?.[local];
      if (up2 !== undefined) setLayerTileAt(map, 4, index, up2);
      // 실내 flat 가구(러그·발깔개)는 킷 셀은 upper 이지만 실제 그림은 2층(lowerOverlayTiles)에 깔린다.
      const lo2 = placement.before.lowerOverlay?.[local];
      if (lo2 !== undefined) setLayerTileAt(map, 2, index, lo2);
    }
    restored += 1;
  }
  return restored;
}

/** id 순서대로 배열을 다시 세운다. 순서에 없는 배치는 뒤에 원래 순서로 남긴다(잃지 않는다). */
export function orderStructurePlacements(
  placements: readonly StructurePlacement[],
  order: readonly string[],
): StructurePlacement[] {
  const byId = new Map(placements.map((placement) => [placement.id, placement]));
  const ordered: StructurePlacement[] = [];
  for (const id of order) {
    const placement = byId.get(id);
    if (!placement) continue;
    ordered.push(placement);
    byId.delete(id);
  }
  return [...ordered, ...placements.filter((placement) => byId.has(placement.id))];
}
