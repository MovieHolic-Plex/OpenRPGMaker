import { GIANT_BOSS_FOOTPRINT, GIANT_BOSS_PASS_ROWS } from "@/assets/giantBossCharsets";
import { isPassable } from "./collision";
import { passageBounds } from "./footprint";
import { objectClusterAt } from "./objectFootprint";
import { terrainReachability } from "./terrainReachability";
import type { CharacterFootprint, GameMap, Project } from "./types";

export interface FitGiantBossOptions {
  readonly footprint?: CharacterFootprint;
  readonly passRows?: number;
  readonly ignoreEventId?: string;
  readonly allowMove?: boolean;
  readonly maxMoveDist?: number;
  readonly protectedCells?: ReadonlySet<string>;
}

export interface FitGiantBossResult {
  readonly x: number;
  readonly y: number;
  readonly footprint: CharacterFootprint;
  readonly passRows: number;
  readonly moved: boolean;
  readonly downgraded: boolean;
}

function findReachSeed(project: Project, map: GameMap, target: { x: number; y: number }): { seed?: { x: number; y: number }; reach?: Uint8Array } {
  const w = map.width;
  if (project.startMapId === map.id && project.startPos && isPassable(project, map, project.startPos.x, project.startPos.y)) {
    const reach = terrainReachability(project, map, project.startPos);
    if (reach[target.y * w + target.x]) return { seed: project.startPos, reach };
  }
  const local = terrainReachability(project, map, target);
  let far: { x: number; y: number } | undefined;
  let best = -1;
  for (let k = 0; k < local.length; k++) {
    if (!local[k]) continue;
    const x = k % w;
    const y = Math.floor(k / w);
    const dd = Math.abs(x - target.x) + Math.abs(y - target.y);
    if (dd > best) {
      best = dd;
      far = { x, y };
    }
  }
  return far ? { seed: far, reach: terrainReachability(project, map, far) } : {};
}

function occupiedCellsOnMap(map: GameMap, ignoreEventId?: string): Set<string> {
  const out = new Set<string>();
  for (const ev of map.events ?? []) {
    if (ev.id === ignoreEventId) continue;
    out.add(`${ev.x},${ev.y}`);
    for (const pg of ev.pages ?? []) {
      if (!pg.graphic || ("transparent" in pg.graphic && pg.graphic.transparent) || !pg.footprint) continue;
      if (pg.footprint.width <= 1 && pg.footprint.height <= 1) continue;
      const rect = passageBounds(ev.x, ev.y, pg.footprint, pg.passRows ?? pg.footprint.height);
      for (let ry = rect.top; ry <= rect.bottom; ry++) {
        for (let rx = rect.left; rx <= rect.right; rx++) out.add(`${rx},${ry}`);
      }
    }
  }
  return out;
}

/**
 * 3×3 거대 보스가 벽·기물·다른 이벤트와 겹치지 않고 길을 끊지 않는 칸과 충돌 행(`passRows`)을 고른다.
 * 1순위: (3×3, passRows=2) 현재 칸 → 반경 내 이동
 * 2순위: (3×3, passRows=1) 현재 칸 → 반경 내 이동 (좁은 통로에서 상체 위 줄만 통과 허용)
 * 3순위: (1×1, passRows=1) 현재 칸 유지 (1칸 외길 등 3×3 몸이 아예 못 서는 지형에서 길 끊김 방지)
 */
export function fitGiantBossPlacement(
  project: Project,
  map: GameMap,
  at: { readonly x: number; readonly y: number },
  opts?: FitGiantBossOptions,
): FitGiantBossResult {
  const targetFp = opts?.footprint ?? GIANT_BOSS_FOOTPRINT;
  const targetRows = opts?.passRows ?? GIANT_BOSS_PASS_ROWS;
  const allowMove = opts?.allowMove !== false;
  const maxDist = opts?.maxMoveDist ?? 6;
  const w = map.width;
  const h = map.height;
  const halfLeft = Math.floor((targetFp.width - 1) / 2);
  const dxList = Array.from({ length: targetFp.width }, (_, i) => i - halfLeft);

  const { seed, reach } = findReachSeed(project, map, at);
  const occupied = occupiedCellsOnMap(map, opts?.ignoreEventId);
  const protectedSet = opts?.protectedCells;

  const cellFree = (x: number, y: number): boolean =>
    x >= 0 && y >= 0 && x < w && y < h
    && isPassable(project, map, x, y)
    && !objectClusterAt(project, map, x, y)
    && !occupied.has(`${x},${y}`)
    && (map.upperTiles?.[y * w + x] ?? -1) < 0;

  const keepsConnected = (bx: number, by: number, blockRows: number): boolean => {
    if (!reach || !seed) return true;
    const blocked = new Set<number>();
    for (let r = 0; r < blockRows; r++) {
      const ry = by - r;
      if (ry < 0 || ry >= h) return false;
      for (const dx of dxList) {
        const rx = bx + dx;
        if (rx < 0 || rx >= w) return false;
        if (protectedSet?.has(`${rx},${ry}`)) return false;
        blocked.add(ry * w + rx);
      }
    }
    if (blocked.has(seed.y * w + seed.x)) return false;
    const seen = new Uint8Array(reach.length);
    const q: Array<{ x: number; y: number }> = [seed];
    seen[seed.y * w + seed.x] = 1;
    for (let i = 0; i < q.length; i++) {
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = q[i]!.x + dx;
        const ny = q[i]!.y + dy;
        const k = ny * w + nx;
        if (nx < 0 || ny < 0 || nx >= w || ny >= h || seen[k] || !reach[k] || blocked.has(k)) continue;
        seen[k] = 1;
        q.push({ x: nx, y: ny });
      }
    }
    for (let k = 0; k < reach.length; k++) {
      if (reach[k] && !blocked.has(k) && !seen[k]) return false;
    }
    const leftEdge = bx - halfLeft - 1;
    const rightEdge = bx - halfLeft + targetFp.width;
    const canStandFront = by + 1 < h && dxList.some((dx) => {
      const rx = bx + dx;
      return rx >= 0 && rx < w && seen[(by + 1) * w + rx] === 1;
    });
    const canStandSide = Array.from({ length: blockRows }, (_, r) => by - r).some(
      (ry) => ry >= 0 && ((leftEdge >= 0 && seen[ry * w + leftEdge] === 1) || (rightEdge < w && seen[ry * w + rightEdge] === 1)),
    );
    return canStandFront || canStandSide;
  };

  const fitsAt = (x: number, y: number, blockRows: number): boolean => {
    if (protectedSet?.has(`${x},${y}`)) return false;
    for (const dx of dxList) {
      for (let r = 0; r < targetFp.height; r++) {
        if (!cellFree(x + dx, y - r)) return false;
      }
    }
    return keepsConnected(x, y, blockRows);
  };

  const searchWith = (blockRows: number): { x: number; y: number; moved: boolean } | undefined => {
    if (fitsAt(at.x, at.y, blockRows)) return { x: at.x, y: at.y, moved: false };
    if (!allowMove) return undefined;
    const visited = new Set<string>([`${at.x},${at.y}`]);
    let frontier: Array<{ x: number; y: number }> = [{ x: at.x, y: at.y }];
    for (let dist = 1; dist <= maxDist && frontier.length > 0; dist++) {
      const next: Array<{ x: number; y: number }> = [];
      for (const cur of frontier) {
        for (const [dx, dy] of [[0, -1], [-1, 0], [1, 0], [0, 1]] as const) {
          const nx = cur.x + dx;
          const ny = cur.y + dy;
          const key = `${nx},${ny}`;
          if (visited.has(key) || nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
          visited.add(key);
          if (isPassable(project, map, nx, ny)) next.push({ x: nx, y: ny });
        }
      }
      const hit = [...next].sort((a, b) => a.y - b.y || a.x - b.x).find((c) => fitsAt(c.x, c.y, blockRows));
      if (hit) return { x: hit.x, y: hit.y, moved: true };
      frontier = next;
    }
    return undefined;
  };

  const primary = searchWith(targetRows);
  if (primary) {
    return { x: primary.x, y: primary.y, footprint: targetFp, passRows: targetRows, moved: primary.moved, downgraded: false };
  }
  if (targetRows > 1) {
    const singleRow = searchWith(1);
    if (singleRow) {
      return { x: singleRow.x, y: singleRow.y, footprint: targetFp, passRows: 1, moved: singleRow.moved, downgraded: true };
    }
  }
  return { x: at.x, y: at.y, footprint: { width: 1, height: 1 }, passRows: 1, moved: false, downgraded: true };
}
