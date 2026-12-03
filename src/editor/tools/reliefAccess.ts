// 높은 땅에 걸어 올라갈 수 있는지(F3·F7). 1:1 평지 격자 언덕(flatGridTerrain)과 구 relief 맵 모두
// 실제 통행(canMove)으로 세고, 놓을 수 있는 돌계단/경사로 자리를 제안한다.
import { flatHillStats, planFlatStairOnDraft, type FlatClipRegion } from "@/editor/flatGridTerrain";
import { planReliefRamp } from "@/editor/reliefRampPlan";
import { isPassable } from "@/project/collision";
import { terrainReachability } from "@/project/terrainReachability";
import type { GameMap, Project, TilesetDef } from "@/project/types";

type Box = [number, number, number, number];
export interface ReliefUnreachableRegion { rect: Box; cells: number; minLevel: number; maxLevel: number; ramp: { x: number; y: number } | null }
export interface ReliefAccessReport {
  start: { x: number; y: number } | null;
  highCells: number;
  unreachableHigh: number;
  regions: ReliefUnreachableRegion[];
  text: string;
}

const N4 = [[0, -1], [0, 1], [-1, 0], [1, 0]] as const;

function pickStart(project: Project, map: GameMap, levels: ArrayLike<number>): { x: number; y: number } | null {
  const start = project.startMapId === map.id ? project.startPos : undefined;
  if (start && isPassable(project, map, start.x, start.y)) return start;
  // 출발점이 없는 맵: 가장 낮은 단에서 가장 넓게 이어진 걸을 수 있는 땅의 한 칸.
  let min = Infinity;
  for (let i = 0; i < levels.length; i++) if ((levels[i] ?? 0) < min) min = levels[i] ?? 0;
  const seen = new Uint8Array(levels.length);
  let best: { x: number; y: number } | null = null, bestSize = 0;
  for (let i = 0; i < levels.length; i++) {
    if (seen[i] || levels[i] !== min) continue;
    const x = i % map.width, y = Math.floor(i / map.width);
    if (!isPassable(project, map, x, y)) { seen[i] = 1; continue; }
    const reached = terrainReachability(project, map, { x, y });
    let size = 0;
    for (let j = 0; j < reached.length; j++) if (reached[j]) { size++; if (levels[j] === min) seen[j] = 1; }
    if (size > bestSize) { bestSize = size; best = { x, y }; }
    if (bestSize * 2 > levels.length) break;
  }
  return best;
}

function rampForLegacy(map: GameMap, cells: readonly number[], reached: Uint8Array): { x: number; y: number } | null {
  let tried = 0;
  for (const i of cells) {
    const x = i % map.width, y = Math.floor(i / map.width);
    const touches = N4.some(([dx, dy]) => {
      const X = x + dx, Y = y + dy;
      return X >= 0 && Y >= 0 && X < map.width && Y < map.height && reached[Y * map.width + X] === 1;
    });
    if (!touches) continue;
    if (++tried > 40) break;
    if (planReliefRamp(map, { x, y, face: "top" }, 2, false).ok) return { x, y };
  }
  return null;
}

function planConnectsReachedToRegion(
  map: GameMap,
  planCells: readonly { x: number; y: number }[],
  reached: Uint8Array,
  regionCells: ReadonlySet<number>,
): boolean {
  let touchesReached = false;
  let touchesRegion = false;
  for (const c of planCells) {
    const ci = c.y * map.width + c.x;
    if (regionCells.has(ci)) touchesRegion = true;
    for (const [dx, dy] of N4) {
      const nx = c.x + dx;
      const ny = c.y + dy;
      if (nx < 0 || ny < 0 || nx >= map.width || ny >= map.height) continue;
      const ni = ny * map.width + nx;
      if (reached[ni] === 1) touchesReached = true;
      if (regionCells.has(ni)) touchesRegion = true;
    }
    if (touchesReached && touchesRegion) return true;
  }
  return touchesReached && touchesRegion;
}

function stairForFlat(
  map: GameMap,
  tileset: TilesetDef,
  box: Box,
  regionCells: ReadonlySet<number>,
  reached: Uint8Array,
  clipRegion?: FlatClipRegion,
): { x: number; y: number } | null {
  const [x0, y0, x1, y1] = box;
  const midX = Math.floor((x0 + x1) / 2);
  // 1. 남쪽 절벽 중앙 우선(고원 남쪽 끝 y1 아래 1~2줄이 2단 흙절벽, y1+3 이 아래 땅)
  const xs: number[] = [];
  for (let d = 0; d <= Math.max(midX - x0, x1 - midX); d += 1) {
    if (midX + d <= x1) xs.push(midX + d);
    if (d > 0 && midX - d >= x0) xs.push(midX - d);
  }
  for (const x of xs) {
    for (const dy of [1, 2, 0]) {
      const y = y1 + dy;
      if (y < 0 || y >= map.height) continue;
      const plan = planFlatStairOnDraft(map, tileset, { x, y }, 2, undefined, clipRegion);
      if (!plan.ok || !plan.cells.length) continue;
      if (!planConnectsReachedToRegion(map, plan.cells, reached, regionCells)) continue;
      const bottomY = Math.max(...plan.cells.map((c) => c.y));
      return { x: plan.cells[0]!.x, y: bottomY };
    }
  }
  // 2. 남쪽이 막혀 있으면 북·서·동 테두리 탐색(실제로 reached 와 해당 regionCells 를 잇는 자리만 채택)
  const rimProbes: { x: number; y: number }[] = [];
  if (y0 > 0) {
    for (let x = x0; x <= x1; x += 1) rimProbes.push({ x, y: y0 - 1 });
  }
  if (x0 > 0) {
    for (let y = y0; y <= y1; y += 1) rimProbes.push({ x: x0 - 1, y });
  }
  if (x1 + 1 < map.width) {
    for (let y = y0; y <= y1; y += 1) rimProbes.push({ x: x1 + 1, y });
  }
  for (const probe of rimProbes) {
    const plan = planFlatStairOnDraft(map, tileset, probe, 2, undefined, clipRegion);
    if (!plan.ok || !plan.cells.length) continue;
    if (planConnectsReachedToRegion(map, plan.cells, reached, regionCells)) {
      return plan.cells[0]!;
    }
  }
  return null;
}

/** 출발점(시작 맵이면 시작 위치)에서 실제로 걸어 닿지 못하는 높은 땅을 센다. 높이가 없으면 null. */
export function reliefAccess(project: Project, map: GameMap, clipRegion?: FlatClipRegion): ReliefAccessReport | null {
  const legacyLevels = map.relief?.levels;
  const isLegacy = Boolean(legacyLevels && legacyLevels.some((v) => v > 0));
  const tileset = project.tilesets[map.tilesetId];
  const flat = !isLegacy ? flatHillStats(map, tileset) : null;
  const levels: ArrayLike<number> | undefined = isLegacy ? legacyLevels : (flat && flat.maxTier > 0 ? flat.levels : undefined);
  if (!levels) return null;

  const start = pickStart(project, map, levels);
  const reached = start ? terrainReachability(project, map, start) : new Uint8Array(levels.length);
  const base = start ? levels[start.y * map.width + start.x] ?? 0 : 0;
  const lost = new Uint8Array(levels.length);
  let highCells = 0, unreachableHigh = 0;
  for (let i = 0; i < levels.length; i++) {
    if ((levels[i] ?? 0) <= base) continue;
    const x = i % map.width, y = Math.floor(i / map.width);
    if (!isPassable(project, map, x, y)) continue;
    highCells++;
    if (!reached[i]) { lost[i] = 1; unreachableHigh++; }
  }
  const found: { region: ReliefUnreachableRegion; cells: number[] }[] = [];
  for (let i = 0; i < lost.length; i++) {
    if (lost[i] !== 1) continue;
    const cells: number[] = [], queue = [i], box: Box = [map.width, map.height, 0, 0];
    let minLevel = Infinity, maxLevel = 0;
    lost[i] = 2;
    while (queue.length) {
      const c = queue.pop()!, x = c % map.width, y = Math.floor(c / map.width);
      cells.push(c);
      minLevel = Math.min(minLevel, levels[c] ?? 0); maxLevel = Math.max(maxLevel, levels[c] ?? 0);
      box[0] = Math.min(box[0], x); box[1] = Math.min(box[1], y); box[2] = Math.max(box[2], x); box[3] = Math.max(box[3], y);
      for (const [dx, dy] of N4) {
        const X = x + dx, Y = y + dy, j = Y * map.width + X;
        if (X >= 0 && Y >= 0 && X < map.width && Y < map.height && lost[j] === 1) { lost[j] = 2; queue.push(j); }
      }
    }
    found.push({ region: { rect: box, cells: cells.length, minLevel, maxLevel, ramp: null }, cells });
  }
  found.sort((a, b) => b.cells.length - a.cells.length);
  for (const entry of found.slice(0, 5)) {
    entry.region.ramp = isLegacy
      ? rampForLegacy(map, entry.cells, reached)
      : (tileset ? stairForFlat(map, tileset, entry.region.rect, new Set(entry.cells), reached, clipRegion) : null);
  }
  const regions = found.map((entry) => entry.region);
  const top = regions.slice(0, 5);
  const startText = start ? `(${start.x},${start.y})` : "없음";
  const lines = [`통행: 출발점 ${startText}에서 걸어 닿는 높은 땅 ${highCells - unreachableHigh}/${highCells}칸, 도달 못 하는 높은 땅 ${unreachableHigh}칸`];
  if (unreachableHigh > 0) {
    const levelText = (g: ReliefUnreachableRegion) => g.minLevel === g.maxLevel ? `${g.minLevel}단` : `${g.minLevel}~${g.maxLevel}단`;
    lines.push(`  ${top.map((g) => `${JSON.stringify(g.rect)} ${levelText(g)} ${g.cells}칸` + (g.ramp ? ` → place_terrain_ramp at {"x":${g.ramp.x},"y":${g.ramp.y}}` : " → 둘레가 고르지 않아 계단 자리 없음, 남쪽 절벽을 확보하거나 lay_terrain_road 로 연결하세요")).join("; ")}`);
    lines.push(isLegacy
      ? "제안: 단 차이는 경사로 없이는 오를 수 없다. 여러 단이면 아래 단부터 한 단씩 경사로를 놓고 check_relief 로 다시 본다. 장식이면 그대로 둔다."
      : "제안: 1:1 평지 격자 언덕은 절벽에 돌계단(place_terrain_ramp 또는 lay_terrain_road)을 놓아야 걸어 오를 수 있다. 여러 단이면 아래 단부터 한 단씩 돌계단을 놓고 check_relief 로 다시 본다.");
  }
  return { start, highCells, unreachableHigh, regions, text: lines.join("\n") };
}
