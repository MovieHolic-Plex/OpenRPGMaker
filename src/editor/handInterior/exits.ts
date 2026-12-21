import { passabilityOf } from '@/project/collision';
import { layerTileAt } from '@/project/mapLayers';
import type { GameMap, Project } from '@/project/types';
import { analyseHandInteriorPlan, autoOuterEdgePassages } from './builder';

export type InteriorExitSide = 'south' | 'north' | 'west' | 'east';

export interface InteriorExitSpan {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly side?: InteriorExitSide;
  readonly cells?: readonly { readonly x: number; readonly y: number }[];
}

function southSpans(width: number, height: number, open: (x: number) => boolean): InteriorExitSpan[] {
  const spans: InteriorExitSpan[] = [];
  for (let x = 0; x < width;) {
    if (!open(x)) { x++; continue; }
    const start = x++;
    while (x < width && open(x)) x++;
    const w = x - start;
    spans.push({
      x: start,
      y: height - 1,
      width: w,
      side: 'south',
      cells: Array.from({ length: w }, (_, dx) => ({ x: start + dx, y: height - 1 })),
    });
  }
  return spans;
}

/** start는 BFS의 출발 칸일 뿐이다. 기본 남쪽 출구 폭은 평면의 남쪽 바닥 틈에서 읽는다(기존 호환). */
export function handInteriorPlanExits(plan: readonly string[]): InteriorExitSpan[] {
  const a = analyseHandInteriorPlan(plan);
  return southSpans(a.W, a.H, x => a.isFloor(x, a.H - 1));
}

/** 남쪽 출구 틈은 설치된 1층 구조로 잰다(doorHouse·interiorExitLint 기존 계약 호환). */
export function handInteriorMapExits(project: Project, map: GameMap): InteriorExitSpan[] {
  const tileset = project.tilesets[map.tilesetId];
  if (!tileset) return [];
  return southSpans(map.width, map.height, x => {
    const flags = passabilityOf(tileset, layerTileAt(map, 1, (map.height - 1) * map.width + x), -1, -1, -1);
    return flags.up || flags.down || flags.left || flags.right;
  });
}

/** 평면의 4방향(남·북·서·동) 외벽 출입구 틈을 모두 찾는다. */
export function handInteriorPlanAllExits(plan: readonly string[]): InteriorExitSpan[] {
  const a = analyseHandInteriorPlan(plan);
  const autoPass = new Set(autoOuterEdgePassages(plan).map((p) => `${p.x},${p.y}`));
  const isWalk = (x: number, y: number) => a.isFloor(x, y) || autoPass.has(`${x},${y}`);
  const out: InteriorExitSpan[] = [...southSpans(a.W, a.H, x => isWalk(x, a.H - 1))];

  // 북쪽 외벽 출구(y = 0, 양옆이 막힌 1~4칸 출입구)
  if (a.H >= 3) {
    for (let x = 1; x < a.W - 1;) {
      if (!isWalk(x, 0) || !isWalk(x, 1)) { x++; continue; }
      const start = x++;
      while (x < a.W - 1 && isWalk(x, 0) && isWalk(x, 1)) x++;
      const w = x - start;
      if (w <= 4) {
        out.push({
          x: start,
          y: 0,
          width: w,
          side: 'north',
          cells: Array.from({ length: w }, (_, dx) => ({ x: start + dx, y: 0 })),
        });
      }
    }
  }

  // 서쪽(x = 0) 및 동쪽(x = W - 1) 외벽 출구
  for (const [side, edgeX, inX] of [['west', 0, 1], ['east', a.W - 1, a.W - 2]] as const) {
    if (a.W < 3) continue;
    for (let y = 1; y < a.H - 1;) {
      if (!isWalk(edgeX, y) || !isWalk(inX, y)) { y++; continue; }
      const start = y++;
      while (y < a.H - 1 && isWalk(edgeX, y) && isWalk(inX, y)) y++;
      const h = y - start;
      if (h <= 4) {
        out.push({
          x: edgeX,
          y: start,
          width: h,
          side,
          cells: Array.from({ length: h }, (_, dy) => ({ x: edgeX, y: start + dy })),
        });
      }
    }
  }
  return out;
}

/** 설치된 맵의 4방향(남·북·서·동) 외벽 출입구 틈을 모두 찾는다. */
export function handInteriorMapAllExits(project: Project, map: GameMap): InteriorExitSpan[] {
  const tileset = project.tilesets[map.tilesetId];
  if (!tileset) return [];
  const walk1 = (x: number, y: number) => {
    const flags = passabilityOf(tileset, layerTileAt(map, 1, y * map.width + x), -1, -1, -1);
    return flags.up || flags.down || flags.left || flags.right;
  };
  const out: InteriorExitSpan[] = [...southSpans(map.width, map.height, x => walk1(x, map.height - 1))];
  if (map.height >= 3) {
    for (let x = 1; x < map.width - 1;) {
      if (!walk1(x, 0) || !walk1(x, 1)) { x++; continue; }
      const start = x++;
      while (x < map.width - 1 && walk1(x, 0) && walk1(x, 1)) x++;
      const w = x - start;
      if (w <= 4) {
        out.push({
          x: start,
          y: 0,
          width: w,
          side: 'north',
          cells: Array.from({ length: w }, (_, dx) => ({ x: start + dx, y: 0 })),
        });
      }
    }
  }
  for (const [side, edgeX, inX] of [['west', 0, 1], ['east', map.width - 1, map.width - 2]] as const) {
    if (map.width < 3) continue;
    for (let y = 1; y < map.height - 1;) {
      if (!walk1(edgeX, y) || !walk1(inX, y)) { y++; continue; }
      const start = y++;
      while (y < map.height - 1 && walk1(edgeX, y) && walk1(inX, y)) y++;
      const h = y - start;
      if (h <= 4) {
        out.push({
          x: edgeX,
          y: start,
          width: h,
          side,
          cells: Array.from({ length: h }, (_, dy) => ({ x: edgeX, y: start + dy })),
        });
      }
    }
  }
  return out;
}
