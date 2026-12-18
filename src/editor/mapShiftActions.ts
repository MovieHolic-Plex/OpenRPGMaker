import { TILE } from "@/project/defaults";
import { extendMapLower, refitExtendedMapEdges } from "@/project/mapGroundFill";
import { shiftMapDoors } from "@/project/mapDoorKinds";
import { remapExtraLayers } from "@/project/mapLayers";
import { shiftMapLocations } from "@/project/mapNamedLocations";
import { structureRectFitsMap } from "@/project/structurePlacements";
import { store } from "@/project/store";
import type { GameMap, MapId, Project } from "@/project/types";

export type MapShiftOffset = {
  readonly dx: number;
  readonly dy: number;
};

type ShiftSpec = {
  readonly dx: number;
  readonly dy: number;
  readonly height: number;
  readonly width: number;
};

export function applyMapShift(project: Project, mapId: MapId, offset: MapShiftOffset): boolean {
  const dx = Math.trunc(offset.dx);
  const dy = Math.trunc(offset.dy);
  if (dx === 0 && dy === 0) return false;
  const map = project.maps[mapId];
  if (!map) return false;
  const spec: ShiftSpec = { dx, dy, height: map.height, width: map.width };
  // 밀려서 생긴 왼쪽·위 빈 칸은 잔디 고정이 아니라 가장자리 바탕을 잇는다(resizeMap 과 같은 규칙).
  // 출입구 틈·천장 테두리는 복제하지 않는다.
  map.lowerTiles = extendMapLower(map, project.tilesets, spec.width, spec.height, dx, dy);
  map.upperTiles = shiftedTiles(map.upperTiles, spec, TILE.EMPTY);
  replaceShiftedStacks(map, spec);
  refitExtendedMapEdges(map, project.tilesets, dx, dy, spec.width, spec.height);
  remapExtraLayers(map, spec.width, spec.height, (target) => {
    const x = (target % spec.width) - spec.dx;
    const y = Math.floor(target / spec.width) - spec.dy;
    return isInside(x, y, spec) ? y * spec.width + x : -1;
  });
  for (const event of map.events) {
    event.x = clamp(event.x + dx, 0, map.width - 1);
    event.y = clamp(event.y + dy, 0, map.height - 1);
  }
  // 로케이션·문 정의도 내용과 같은 방향으로 민다 — 타일과 어긋나면 조건과 문 연출이 거짓말을 한다.
  shiftMapLocations(map, dx, dy);
  shiftMapDoors(map, dx, dy);
  if (map.structurePlacements?.length) {
    const shifted = map.structurePlacements
      .map((placement) => ({ ...placement, x: placement.x + dx, y: placement.y + dy }))
      .filter((placement) => structureRectFitsMap(placement, map));
    if (shifted.length > 0) map.structurePlacements = shifted;
    else delete map.structurePlacements;
  }
  if (project.startMapId === mapId) {
    project.startPos = {
      x: clamp(project.startPos.x + dx, 0, map.width - 1),
      y: clamp(project.startPos.y + dy, 0, map.height - 1),
    };
  }
  return true;
}

export function shiftMapContent(mapId: MapId, offset: MapShiftOffset): boolean {
  let shifted = false;
  store.update((project) => {
    shifted = applyMapShift(project, mapId, offset);
  }, { scope: "map", mapId });
  return shifted;
}

function shiftedTiles(source: readonly number[], spec: ShiftSpec, fillTile: number): number[] {
  const next = new Array<number>(spec.width * spec.height).fill(fillTile);
  for (let y = 0; y < spec.height; y += 1) {
    for (let x = 0; x < spec.width; x += 1) {
      const targetX = x + spec.dx;
      const targetY = y + spec.dy;
      if (!isInside(targetX, targetY, spec)) continue;
      next[targetY * spec.width + targetX] = source[y * spec.width + x] ?? fillTile;
    }
  }
  return next;
}

function replaceShiftedStacks(map: GameMap, spec: ShiftSpec): void {
  const lowerStacks = shiftedStacks(map.lowerTileStacks, spec);
  const upperStacks = shiftedStacks(map.upperTileStacks, spec);
  if (lowerStacks) map.lowerTileStacks = lowerStacks;
  else delete map.lowerTileStacks;
  if (upperStacks) map.upperTileStacks = upperStacks;
  else delete map.upperTileStacks;
}

function shiftedStacks(source: Record<number, number[]> | undefined, spec: ShiftSpec): Record<number, number[]> | undefined {
  if (!source) return undefined;
  const next: Record<number, number[]> = {};
  for (const [key, stack] of Object.entries(source)) {
    const index = Number(key);
    if (!Number.isInteger(index) || index < 0) continue;
    const x = index % spec.width;
    const y = Math.floor(index / spec.width);
    const targetX = x + spec.dx;
    const targetY = y + spec.dy;
    if (!isInside(targetX, targetY, spec) || stack.length === 0) continue;
    next[targetY * spec.width + targetX] = [...stack];
  }
  return Object.keys(next).length > 0 ? next : undefined;
}

function isInside(x: number, y: number, spec: ShiftSpec): boolean {
  return x >= 0 && y >= 0 && x < spec.width && y < spec.height;
}

function clamp(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}
