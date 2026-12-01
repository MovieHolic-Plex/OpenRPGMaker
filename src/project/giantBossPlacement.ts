import { GIANT_BOSS_FOOTPRINT, GIANT_BOSS_PASS_ROWS } from "@/assets/giantBossCharsets";
import { canMove, isPassable } from "./collision";
import { footprintBounds, passageBounds } from "./footprint";
import { objectClusterAt } from "./objectFootprint";
import type { CharacterFootprint, GameEvent, GameMap, Project } from "./types";

export interface GiantBossBounds {
  readonly left: number;
  readonly top: number;
  readonly right: number;
  readonly bottom: number;
}

export interface FitGiantBossOptions {
  readonly footprint?: CharacterFootprint;
  readonly passRows?: number;
  readonly ignoreEventId?: string;
  readonly allowMove?: boolean;
  readonly maxMoveDist?: number;
  readonly protectedCells?: ReadonlySet<string>;
  readonly seedHint?: { readonly x: number; readonly y: number };
  readonly allowedBounds?: GiantBossBounds;
  readonly allowedCell?: (x: number, y: number) => boolean;
}

export interface FitGiantBossResult {
  readonly x: number;
  readonly y: number;
  readonly footprint: CharacterFootprint;
  readonly passRows: number;
  readonly moved: boolean;
  readonly downgraded: boolean;
  /** 1×1 폴백조차 통행을 끊는 외길이어서 차단(`overlapForbidden`)을 풀어야 함을 뜻한다. */
  readonly cutsPassage?: boolean;
}

function commandsContainTransfer(commands: readonly unknown[] | undefined): boolean {
  for (const raw of commands ?? []) {
    if (!raw || typeof raw !== "object") continue;
    const cmd = raw as Record<string, unknown>;
    if (cmd.kind === "transfer") return true;
    for (const val of Object.values(cmd)) {
      if (Array.isArray(val) && commandsContainTransfer(val)) return true;
      if (val && typeof val === "object" && !Array.isArray(val)) {
        for (const inner of Object.values(val as Record<string, unknown>)) {
          if (Array.isArray(inner) && commandsContainTransfer(inner)) return true;
        }
      }
    }
  }
  return false;
}

function isTransferEvent(ev: GameEvent): boolean {
  return commandsContainTransfer(ev.commands) || (ev.pages ?? []).some((pg) => commandsContainTransfer(pg.commands));
}

function occupiedCellsOnMap(map: GameMap, ignoreEventId?: string): Set<string> {
  const out = new Set<string>();
  for (const ev of map.events ?? []) {
    if (ev.id === ignoreEventId) continue;
    out.add(`${ev.x},${ev.y}`);
    for (const pg of ev.pages ?? []) {
      if (!pg.graphic || ("transparent" in pg.graphic && pg.graphic.transparent) || !pg.footprint) continue;
      if (pg.footprint.width <= 1 && pg.footprint.height <= 1) continue;
      const rect = footprintBounds(ev.x, ev.y, pg.footprint);
      for (let ry = rect.top; ry <= rect.bottom; ry++) {
        for (let rx = rect.left; rx <= rect.right; rx++) out.add(`${rx},${ry}`);
      }
    }
  }
  return out;
}

function existingBlockingIndices(map: GameMap, ignoreEventId?: string): Set<number> {
  const w = map.width;
  const h = map.height;
  const out = new Set<number>();
  const addCell = (x: number, y: number): void => {
    if (x >= 0 && y >= 0 && x < w && y < h) out.add(y * w + x);
  };
  for (const ev of map.events ?? []) {
    if (ev.id === ignoreEventId || isTransferEvent(ev)) continue;
    if (!ev.pages?.length) {
      addCell(ev.x, ev.y);
      continue;
    }
    for (const pg of ev.pages) {
      if ((pg.priority ?? "same") !== "same" || pg.overlapForbidden === false) continue;
      if (pg.footprint && (pg.footprint.width > 1 || pg.footprint.height > 1)) {
        const rect = passageBounds(ev.x, ev.y, pg.footprint, pg.passRows ?? pg.footprint.height);
        for (let ry = rect.top; ry <= rect.bottom; ry++) {
          for (let rx = rect.left; rx <= rect.right; rx++) addCell(rx, ry);
        }
      } else {
        addCell(ev.x, ev.y);
      }
    }
  }
  return out;
}

function directedReach(
  project: Project,
  map: GameMap,
  seed: { readonly x: number; readonly y: number },
  blocked: ReadonlySet<number>,
): Uint8Array {
  const w = map.width;
  const h = map.height;
  const seen = new Uint8Array(w * h);
  if (seed.x < 0 || seed.y < 0 || seed.x >= w || seed.y >= h) return seen;
  const startIdx = seed.y * w + seed.x;
  if (blocked.has(startIdx) || !isPassable(project, map, seed.x, seed.y)) return seen;
  const q: Array<{ x: number; y: number }> = [{ x: seed.x, y: seed.y }];
  seen[startIdx] = 1;
  for (let i = 0; i < q.length; i++) {
    const cur = q[i]!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = cur.x + dx;
      const ny = cur.y + dy;
      if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
      if (!canMove(project, map, cur.x, cur.y, nx, ny)) continue;
      const nk = ny * w + nx;
      if (seen[nk] || blocked.has(nk)) continue;
      seen[nk] = 1;
      q.push({ x: nx, y: ny });
    }
  }
  return seen;
}

function findReachSeed(
  project: Project,
  map: GameMap,
  target: { readonly x: number; readonly y: number },
  baseBlocked: ReadonlySet<number>,
  seedHint?: { readonly x: number; readonly y: number },
): { seed?: { x: number; y: number }; reach?: Uint8Array } {
  const w = map.width;
  const targetIdx = target.y * w + target.x;
  const trySeed = (cand: { readonly x: number; readonly y: number } | undefined): { seed: { x: number; y: number }; reach: Uint8Array } | undefined => {
    if (!cand || cand.x < 0 || cand.y < 0 || cand.x >= w || cand.y >= map.height) return undefined;
    if (!isPassable(project, map, cand.x, cand.y)) return undefined;
    const unseeded = new Set(baseBlocked);
    unseeded.delete(cand.y * w + cand.x);
    const reach = directedReach(project, map, cand, unseeded);
    if (reach[targetIdx]) return { seed: { x: cand.x, y: cand.y }, reach };
    return undefined;
  };

  if (project.startMapId === map.id && project.startPos) {
    const hit = trySeed(project.startPos);
    if (hit) return hit;
  }
  if (seedHint) {
    const hit = trySeed(seedHint);
    if (hit) return hit;
  }

  const localBlocked = new Set(baseBlocked);
  localBlocked.delete(targetIdx);
  const local = directedReach(project, map, target, localBlocked);
  let bestSeed: { x: number; y: number } | undefined;
  let bestReach: Uint8Array | undefined;
  let bestDist = -1;
  for (let k = 0; k < local.length; k++) {
    if (!local[k]) continue;
    const x = k % w;
    const y = Math.floor(k / w);
    const dd = Math.abs(x - target.x) + Math.abs(y - target.y);
    if (dd <= bestDist) continue;
    const candReach = directedReach(project, map, { x, y }, baseBlocked);
    if (candReach[targetIdx]) {
      bestDist = dd;
      bestSeed = { x, y };
      bestReach = candReach;
    }
  }
  return bestSeed && bestReach ? { seed: bestSeed, reach: bestReach } : {};
}

/**
 * 3×3 거대 보스가 벽·기물·다른 이벤트·시작점과 겹치지 않고 일방통행(`canMove`) 및 기존 차단 이벤트를 포함한 길을 끊지 않는 칸과 충돌 행(`passRows`)을 고른다.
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

  const baseBlocked = existingBlockingIndices(map, opts?.ignoreEventId);
  const { seed, reach } = findReachSeed(project, map, at, baseBlocked, opts?.seedHint);
  const occupied = occupiedCellsOnMap(map, opts?.ignoreEventId);
  const protectedSet = opts?.protectedCells;
  const startOnMap = project.startMapId === map.id && project.startPos ? project.startPos : undefined;

  const inAllowed = (cx: number, cy: number): boolean => {
    if (opts?.allowedBounds) {
      const b = opts.allowedBounds;
      if (cx < b.left || cx > b.right || cy < b.top || cy > b.bottom) return false;
    }
    if (opts?.allowedCell && !opts.allowedCell(cx, cy)) return false;
    return true;
  };

  const cellFree = (x: number, y: number): boolean =>
    x >= 0 && y >= 0 && x < w && y < h
    && (!startOnMap || x !== startOnMap.x || y !== startOnMap.y)
    && isPassable(project, map, x, y)
    && !objectClusterAt(project, map, x, y)
    && !occupied.has(`${x},${y}`)
    && (map.upperTiles?.[y * w + x] ?? -1) < 0;

  const keepsConnected = (bx: number, by: number, fp: CharacterFootprint, blockRows: number): boolean => {
    if (!reach || !seed) return true;
    const halfLeft = Math.floor((fp.width - 1) / 2);
    const dxList = Array.from({ length: fp.width }, (_, i) => i - halfLeft);
    const bossBlocked = new Set<number>();
    for (let r = 0; r < blockRows; r++) {
      const ry = by - r;
      if (ry < 0 || ry >= h) return false;
      for (const dx of dxList) {
        const rx = bx + dx;
        if (rx < 0 || rx >= w) return false;
        if (protectedSet?.has(`${rx},${ry}`)) return false;
        bossBlocked.add(ry * w + rx);
      }
    }
    const seedIdx = seed.y * w + seed.x;
    if (bossBlocked.has(seedIdx)) return false;
    const combinedBlocked = new Set(baseBlocked);
    combinedBlocked.delete(seedIdx);
    for (const idx of bossBlocked) combinedBlocked.add(idx);
    const seen = directedReach(project, map, seed, combinedBlocked);
    for (let k = 0; k < reach.length; k++) {
      if (reach[k] && !bossBlocked.has(k) && !seen[k]) return false;
    }
    const leftEdge = bx - halfLeft - 1;
    const rightEdge = bx - halfLeft + fp.width;
    const canStandFront = by + 1 < h && dxList.some((dx) => {
      const rx = bx + dx;
      return rx >= 0 && rx < w && seen[(by + 1) * w + rx] === 1;
    });
    const canStandSide = Array.from({ length: blockRows }, (_, r) => by - r).some(
      (ry) => ry >= 0 && ((leftEdge >= 0 && seen[ry * w + leftEdge] === 1) || (rightEdge < w && seen[ry * w + rightEdge] === 1)),
    );
    return canStandFront || canStandSide;
  };

  const fitsAt = (x: number, y: number, fp: CharacterFootprint, blockRows: number): boolean => {
    if (!inAllowed(x, y)) return false;
    if (protectedSet?.has(`${x},${y}`)) return false;
    const halfLeft = Math.floor((fp.width - 1) / 2);
    for (let i = 0; i < fp.width; i++) {
      const dx = i - halfLeft;
      for (let r = 0; r < fp.height; r++) {
        const cx = x + dx;
        const cy = y - r;
        if (opts?.allowedBounds) {
          const b = opts.allowedBounds;
          if (cx < b.left || cx > b.right || cy < b.top || cy > b.bottom) return false;
        }
        if (!cellFree(cx, cy)) return false;
      }
    }
    return keepsConnected(x, y, fp, blockRows);
  };

  const searchWith = (fp: CharacterFootprint, blockRows: number): { x: number; y: number; moved: boolean } | undefined => {
    if (fitsAt(at.x, at.y, fp, blockRows)) return { x: at.x, y: at.y, moved: false };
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
          if (!canMove(project, map, cur.x, cur.y, nx, ny)) continue;
          visited.add(key);
          next.push({ x: nx, y: ny });
        }
      }
      const hit = [...next].sort((a, b) => a.y - b.y || a.x - b.x).find((c) => fitsAt(c.x, c.y, fp, blockRows));
      if (hit) return { x: hit.x, y: hit.y, moved: true };
      frontier = next;
    }
    return undefined;
  };

  const primary = searchWith(targetFp, targetRows);
  if (primary) {
    return { x: primary.x, y: primary.y, footprint: targetFp, passRows: targetRows, moved: primary.moved, downgraded: false, cutsPassage: false };
  }
  if (targetRows > 1) {
    const singleRow = searchWith(targetFp, 1);
    if (singleRow) {
      return { x: singleRow.x, y: singleRow.y, footprint: targetFp, passRows: 1, moved: singleRow.moved, downgraded: true, cutsPassage: false };
    }
  }
  const unitSafe = searchWith({ width: 1, height: 1 }, 1);
  if (unitSafe) {
    return { x: unitSafe.x, y: unitSafe.y, footprint: { width: 1, height: 1 }, passRows: 1, moved: unitSafe.moved, downgraded: true, cutsPassage: false };
  }
  const cutsPassage = !keepsConnected(at.x, at.y, { width: 1, height: 1 }, 1);
  return { x: at.x, y: at.y, footprint: { width: 1, height: 1 }, passRows: 1, moved: false, downgraded: true, cutsPassage };
}
