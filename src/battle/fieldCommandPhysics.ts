// battle/fieldCommandPhysics.ts
// 현장 커맨드 전투(Field Command Battle) 순수 2D 실공간 기하 & 지형 물리(엄폐·벽 격돌·수면 감전·용암 반응) 판정기.

import { inBounds, isPassable, tileAt } from "@/project/collision";
import type { ResolvedFieldCommandConfig } from "@/project/fieldCommandCombat";
import type { FieldSkillProfile, GameMap, Project } from "@/project/types";

export type FieldTerrainKind = "floor" | "wall" | "water" | "lava";

export interface FieldGrid {
  readonly width: number;
  readonly height: number;
  readonly cells: readonly FieldTerrainKind[];
  at(x: number, y: number): FieldTerrainKind;
  canStand(x: number, y: number): boolean;
}

export interface SpatialPoint {
  readonly x: number;
  readonly y: number;
}

export interface SpatialUnit {
  readonly id: string;
  readonly x: number;
  readonly y: number;
  /** 발밑 앵커 기준 가로·세로 타일 크기 (기본 1×1, 해골룡 3×3, 거신 3×9, 고룡 10×10). */
  readonly widthTiles: number;
  readonly heightTiles: number;
  readonly alive: boolean;
}

export interface FieldTargetingOutcome {
  readonly hitIds: readonly string[];
  readonly blockedAtTile?: SpatialPoint;
  readonly waterChainIds: readonly string[];
}

export interface FieldDisplacementOutcome {
  readonly unitId: string;
  readonly from: SpatialPoint;
  readonly to: SpatialPoint;
  readonly wallSlam: boolean;
  readonly lavaBurn: boolean;
  /** 넉백 도중 다른 적과 당구처럼 충돌했을 때 그 적의 ID (양쪽 모두 충돌 피해 + 조준/차징 캔슬!). */
  readonly collidedWithUnitId?: string;
}

export interface ColossalPartSpec {
  readonly partId: string;
  readonly label: string;
  /** 보스 발밑 앵커 (x, y) 대비 타일 오프셋 */
  readonly offsetX: number;
  readonly offsetY: number;
  readonly broken: boolean;
}

export type FacingCardinal = "up" | "down" | "left" | "right";

export interface PositionalAdvantage {
  readonly isBackstab: boolean;
  readonly isFlank: boolean;
  readonly damageMultiplier: number;
  readonly bonusLockBreaks: number;
  readonly linkedAllyIds: readonly string[];
}

/**
 * GameMap 과 타일셋에서 현장 전투용 지형 격자(바닥 · 벽/기둥 · 전도성 수면 · 용암)를 추출한다.
 * 테스트·특수 기믹용으로 맵 타일 이름/태그뿐 아니라 명시적 terrainHint 도 함께 읽는다.
 */
export function buildFieldGrid(project: Pick<Project, "tilesets">, map: GameMap): FieldGrid {
  const tileset = project.tilesets[map.tilesetId];
  const cells: FieldTerrainKind[] = new Array(map.width * map.height).fill("floor");

  for (let y = 0; y < map.height; y += 1) {
    for (let x = 0; x < map.width; x += 1) {
      const idx = y * map.width + x;
      const waterDepth = map.terrainDesign?.waterDepth?.[idx] ?? 0;
      const passable = isPassable(project, map, x, y);
      const t = tileAt(map, x, y);
      const lowerMeta = tileset?.tileMeta?.[t.lower];
      const lowerLabel = `${lowerMeta?.label ?? ""} ${(lowerMeta?.tags ?? []).join(" ")}`.toLowerCase();

      // 1) Solid upper-layer props (boulders, pillars, statues) are ALWAYS occluding walls!
      if (t.upper >= 0 && !passable && waterDepth <= 0) {
        cells[idx] = "wall";
        continue;
      }

      // 2) Molten lava hazard: must be impassable lava/magma (never walkable '굳은 용암 판' basalt floor!)
      if (!passable && /lava|magma|용암|화구|불길/.test(lowerLabel) && !/굳은|식어|암반|바닥/.test(lowerLabel)) {
        cells[idx] = "lava";
        continue;
      }

      // 3) Conductive water surface (shallow waterDepth > 0 or explicit water lower tile)
      if (waterDepth > 0 || (t.upper < 0 && /맑은 물|얕은 물|물웅덩이|물 웅덩이|연못|수면|강물|여울|^water\b/.test(lowerLabel))) {
        cells[idx] = "water";
        continue;
      }

      // 4) Any other impassable tile is a solid wall
      if (!passable) {
        cells[idx] = "wall";
      }
    }
  }

  return {
    width: map.width,
    height: map.height,
    cells,
    at(x: number, y: number): FieldTerrainKind {
      if (!inBounds(map, x, y)) return "wall";
      return cells[y * map.width + x] ?? "wall";
    },
    canStand(x: number, y: number): boolean {
      if (!inBounds(map, x, y)) return false;
      const idx = y * map.width + x;
      const kind = cells[idx];
      if (kind === "wall" || kind === "lava") return false;
      const waterDepth = map.terrainDesign?.waterDepth?.[idx] ?? 0;
      return isPassable(project, map, x, y) || (kind === "water" && waterDepth === 1);
    },
  };
}

function pointToSegmentDist(px: number, py: number, x0: number, y0: number, x1: number, y1: number): number {
  const dx = x1 - x0;
  const dy = y1 - y0;
  const lenSq = dx * dx + dy * dy;
  if (lenSq < 1e-6) return Math.hypot(px - x0, py - y0);
  const t = Math.max(0, Math.min(1, ((px - x0) * dx + (py - y0) * dy) / lenSq));
  return Math.hypot(px - (x0 + t * dx), py - (y0 + t * dy));
}

export function colossalAimPoint(unit: Pick<SpatialUnit, "x" | "y" | "heightTiles">): SpatialPoint {
  return {
    x: unit.x,
    y: unit.heightTiles >= 6 ? unit.y - Math.min(3, unit.heightTiles * 0.28) : unit.y,
  };
}
export function raycastWallBlock(grid: FieldGrid, from: SpatialPoint, to: SpatialPoint): SpatialPoint | undefined {
  let x0 = Math.round(from.x), y0 = Math.round(from.y);
  const x1 = Math.round(to.x), y1 = Math.round(to.y);
  const dx = Math.abs(x1 - x0), dy = -Math.abs(y1 - y0);
  const sx = x0 < x1 ? 1 : -1;
  const sy = y0 < y1 ? 1 : -1;
  let err = dx + dy;
  let first = true;
  while (true) {
    if (!first && !(x0 === x1 && y0 === y1)) {
      if (grid.at(x0, y0) === "wall") return { x: x0, y: y0 };
    }
    first = false;
    if (x0 === x1 && y0 === y1) break;
    const e2 = 2 * err;
    if (e2 >= dy) { err += dy; x0 += sx; }
    if (e2 <= dx) { err += dx; y0 += sy; }
  }
  return undefined;
}

/** 유닛의 타일 몸 사각(발밑 기준)에서 점 (px, py) 까지의 최소 거리. 거대 보스(3×9·10×10)의 넓은 몸통 전체가 범위에 닿게 한다. */
export function distanceToUnitBody(unit: SpatialUnit, px: number, py: number): number {
  const halfW = (Math.max(1, unit.widthTiles) - 1) * 0.5;
  const left = unit.x - halfW;
  const right = unit.x + halfW;
  // 탑뷰에서 몸통 히트는 발밑 하단 최대 4칸까지를 유효 지면 타격권으로 본다(상단 아트워크 과다 판정 방지).
  const effH = Math.min(4, Math.max(1, unit.heightTiles));
  const top = unit.y - (effH - 1);
  const bottom = unit.y;
  const cx = Math.max(left, Math.min(right, px));
  const cy = Math.max(top, Math.min(bottom, py));
  return Math.hypot(px - cx, py - cy);
}

/** 선분 AB 와 유닛 몸 사각 사이의 최소 거리. */
function segmentDistanceToUnit(ax: number, ay: number, bx: number, by: number, unit: SpatialUnit): number {
  const vx = bx - ax, vy = by - ay;
  const lenSq = vx * vx + vy * vy;
  if (lenSq < 1e-5) return distanceToUnitBody(unit, ax, ay);
  let best = Infinity;
  for (let i = 0; i <= 8; i += 1) {
    const t = i / 8;
    const sx = ax + vx * t;
    const sy = ay + vy * t;
    best = Math.min(best, distanceToUnitBody(unit, sx, sy));
  }
  return best;
}

/** 점 P 가 삼각형 ABC 내부(또는 경계 0.6칸 이내)에 있는지 판정(3인 델타 합체기). */
function pointInTriangle(px: number, py: number, a: SpatialPoint, b: SpatialPoint, c: SpatialPoint): boolean {
  const sign = (p1: SpatialPoint, p2: SpatialPoint, p3: SpatialPoint) =>
    (p1.x - p3.x) * (p2.y - p3.y) - (p2.x - p3.x) * (p1.y - p3.y);
  const p = { x: px, y: py };
  const d1 = sign(p, a, b), d2 = sign(p, b, c), d3 = sign(p, c, a);
  const hasNeg = (d1 < -0.4) || (d2 < -0.4) || (d3 < -0.4);
  const hasPos = (d1 > 0.4) || (d2 > 0.4) || (d3 > 0.4);
  return !(hasNeg && hasPos);
}

/** 연결된 수면(water) 타일을 BFS 로 따라가 감전 연쇄되는 적 id 목록을 반환한다. */
export function resolveWaterChainIds(
  grid: FieldGrid,
  seedTiles: readonly SpatialPoint[],
  enemies: readonly SpatialUnit[],
  alreadyHitIds: ReadonlySet<string>,
): string[] {
  const visited = new Set<string>();
  const queue: SpatialPoint[] = [];
  for (const pt of seedTiles) {
    const rx = Math.round(pt.x), ry = Math.round(pt.y);
    if (grid.at(rx, ry) === "water") {
      const key = `${rx},${ry}`;
      if (!visited.has(key)) {
        visited.add(key);
        queue.push({ x: rx, y: ry });
      }
    }
  }
  while (queue.length > 0 && visited.size < 96) {
    const cur = queue.shift()!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = cur.x + dx, ny = cur.y + dy;
      const key = `${nx},${ny}`;
      if (!visited.has(key) && grid.at(nx, ny) === "water") {
        visited.add(key);
        queue.push({ x: nx, y: ny });
      }
    }
  }
  if (visited.size === 0) return [];
  const chained: string[] = [];
  for (const enemy of enemies) {
    if (!enemy.alive || alreadyHitIds.has(enemy.id)) continue;
    for (const key of visited) {
      const [wx, wy] = key.split(",").map(Number);
      if (distanceToUnitBody(enemy, wx!, wy!) <= 0.85) {
        chained.push(enemy.id);
        break;
      }
    }
  }
  return chained;
}

/**
 * 현장 기술의 공간 도형·지형 엄폐·합체기 결계·수면 감전 연쇄를 한 번에 계산한다.
 */
export function evaluateFieldSkillTargets(options: {
  readonly grid: FieldGrid;
  readonly config: ResolvedFieldCommandConfig;
  readonly profile: FieldSkillProfile;
  readonly caster: SpatialPoint;
  readonly primaryTarget: SpatialUnit;
  readonly enemies: readonly SpatialUnit[];
  readonly comboPartners?: readonly SpatialPoint[];
  readonly aimOverride?: SpatialPoint;
}): FieldTargetingOutcome {
  const { grid, config, profile, caster, primaryTarget, enemies, comboPartners, aimOverride } = options;
  const checkWalls = config.terrainPhysics && profile.lineOfSight !== "ignoreWalls";
  let blockedAtTile: SpatialPoint | undefined;

  const aimPt = aimOverride ?? colossalAimPoint(primaryTarget);
  const hitSet = new Set<string>();

  // 3인 삼각 결계 합체기 (Delta Force / 삼각 성좌포)
  if (profile.comboZone === "triangle" && comboPartners && comboPartners.length >= 2) {
    const a = caster, b = comboPartners[0]!, c = comboPartners[1]!;
    for (const foe of enemies) {
      if (!foe.alive) continue;
      if (pointInTriangle(foe.x, foe.y, a, b, c) || distanceToUnitBody(foe, aimPt.x, aimPt.y) <= profile.radiusTiles) {
        hitSet.add(foe.id);
      }
    }
  } else if (profile.comboZone === "cross" && comboPartners && comboPartners.length >= 1) {
    // 2인 X-Strike(십자 교차 참격): 조준점을 중심으로 대각선 X자 양날 궤적 안의 모든 적을 베어낸다!
    const span = Math.max(1.85, profile.radiusTiles * 1.15);
    const bandHalfW = Math.max(0.85, profile.radiusTiles * 0.48);
    for (const foe of enemies) {
      if (!foe.alive) continue;
      const dDiag1 = segmentDistanceToUnit(aimPt.x - span, aimPt.y + span, aimPt.x + span, aimPt.y - span, foe);
      const dDiag2 = segmentDistanceToUnit(aimPt.x + span, aimPt.y + span, aimPt.x - span, aimPt.y - span, foe);
      if (Math.min(dDiag1, dDiag2) <= bandHalfW) {
        hitSet.add(foe.id);
      }
    }
  } else if (profile.comboZone === "betweenLine" && comboPartners && comboPartners.length >= 1) {
    const partner = comboPartners[0]!;
    const bandHalfW = Math.max(0.75, profile.radiusTiles * 0.55);
    for (const foe of enemies) {
      if (!foe.alive) continue;
      const dCross1 = segmentDistanceToUnit(caster.x, caster.y, aimPt.x, aimPt.y, foe);
      const dCross2 = segmentDistanceToUnit(partner.x, partner.y, aimPt.x, aimPt.y, foe);
      const dLink = segmentDistanceToUnit(caster.x, caster.y, partner.x, partner.y, foe);
      if (Math.min(dCross1, dCross2, dLink) <= bandHalfW) {
        hitSet.add(foe.id);
      }
    }
  } else if (profile.shape === "selfCircle") {
    for (const foe of enemies) {
      if (foe.alive && distanceToUnitBody(foe, caster.x, caster.y) <= profile.radiusTiles) {
        hitSet.add(foe.id);
      }
    }
  } else if (profile.shape === "ray") {
    const dx = aimPt.x - caster.x;
    const dy = aimPt.y - caster.y;
    const len = Math.max(0.5, Math.hypot(dx, dy));
    const ux = dx / len, uy = dy / len;
    let endX = caster.x + ux * profile.rangeTiles;
    let endY = caster.y + uy * profile.rangeTiles;
    if (checkWalls) {
      const wall = raycastWallBlock(grid, caster, { x: endX, y: endY });
      if (wall) {
        blockedAtTile = wall;
        endX = wall.x - ux * 0.4;
        endY = wall.y - uy * 0.4;
      }
    }
    const halfW = Math.max(0.68, profile.radiusTiles * 0.58);
    for (const foe of enemies) {
      if (foe.alive && segmentDistanceToUnit(caster.x, caster.y, endX, endY, foe) <= halfW) {
        hitSet.add(foe.id);
      }
    }
  } else if (profile.shape === "cone") {
    const dx = aimPt.x - caster.x;
    const dy = aimPt.y - caster.y;
    const len = Math.max(0.5, Math.hypot(dx, dy));
    const ux = dx / len, uy = dy / len;
    for (const foe of enemies) {
      if (!foe.alive) continue;
      const dist = distanceToUnitBody(foe, caster.x, caster.y);
      if (dist > profile.rangeTiles) continue;
      const fx = foe.x - caster.x, fy = foe.y - caster.y;
      const fl = Math.max(0.5, Math.hypot(fx, fy));
      const cos = (fx * ux + fy * uy) / fl;
      if (cos >= 0.74 && (!checkWalls || !raycastWallBlock(grid, caster, foe))) {
        hitSet.add(foe.id);
      }
    }
  } else if (profile.shape === "targetCircle") {
    if (checkWalls) blockedAtTile = raycastWallBlock(grid, caster, aimPt);
    if (!blockedAtTile) {
      for (const foe of enemies) {
        if (foe.alive && distanceToUnitBody(foe, aimPt.x, aimPt.y) <= profile.radiusTiles) {
          hitSet.add(foe.id);
        }
      }
    }
  } else {
    // single
    if (checkWalls) blockedAtTile = raycastWallBlock(grid, caster, aimPt);
    if (!blockedAtTile && primaryTarget.alive) hitSet.add(primaryTarget.id);
  }

  const hitIds = [...hitSet];
  const waterChainIds = config.terrainPhysics && config.waterChainLightning && profile.element === "lightning" && hitIds.length > 0
    ? resolveWaterChainIds(
        grid,
        enemies.filter((e) => hitSet.has(e.id)).map((e) => ({ x: e.x, y: e.y })),
        enemies,
        hitSet,
      )
    : [];

  return { hitIds, ...(blockedAtTile ? { blockedAtTile } : {}), waterChainIds };
}

/** 턴 내 자유 이동(옵션 ②·③)에서 시전자가 걸어갈 수 있는 보행 가능 타일 목록. */
export function computeReachableMoveTiles(
  grid: FieldGrid,
  origin: SpatialPoint,
  radiusTiles: number,
  occupied: readonly SpatialPoint[],
): SpatialPoint[] {
  if (radiusTiles <= 0) return [];
  const rCeil = Math.ceil(radiusTiles);
  const blocked = new Set(occupied.map((p) => `${Math.round(p.x)},${Math.round(p.y)}`));
  blocked.delete(`${Math.round(origin.x)},${Math.round(origin.y)}`);
  const visited = new Set<string>([`${Math.round(origin.x)},${Math.round(origin.y)}`]);
  const queue: Array<{ x: number; y: number; dist: number }> = [{ x: Math.round(origin.x), y: Math.round(origin.y), dist: 0 }];
  const out: SpatialPoint[] = [];

  while (queue.length > 0) {
    const cur = queue.shift()!;
    out.push({ x: cur.x, y: cur.y });
    if (cur.dist >= rCeil) continue;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = cur.x + dx, ny = cur.y + dy;
      const key = `${nx},${ny}`;
      if (visited.has(key) || blocked.has(key)) continue;
      if (!grid.canStand(nx, ny)) continue;
      if (Math.hypot(nx - origin.x, ny - origin.y) > radiusTiles + 0.25) continue;
      visited.add(key);
      queue.push({ x: nx, y: ny, dist: cur.dist + 1 });
    }
  }
  return out;
}

/** 끌어모으기(pullCenter) 및 넉백(knockback + 벽 격돌/용암 추락/적끼리 볼링 충돌) 결과를 계산한다. */
export function computeSkillDisplacements(options: {
  readonly grid: FieldGrid;
  readonly config: ResolvedFieldCommandConfig;
  readonly profile: FieldSkillProfile;
  readonly caster: SpatialPoint;
  readonly center: SpatialPoint;
  readonly hitUnits: readonly SpatialUnit[];
  readonly allOccupied: readonly SpatialPoint[];
  readonly allEnemies?: readonly SpatialUnit[];
}): FieldDisplacementOutcome[] {
  const { grid, config, profile, caster, center, hitUnits, allOccupied, allEnemies = [] } = options;
  if (!profile.displace || profile.displace === "none") return [];
  const steps = Math.max(1, profile.displaceTiles ?? 2);
  const taken = new Set(allOccupied.map((p) => `${Math.round(p.x)},${Math.round(p.y)}`));
  const results: FieldDisplacementOutcome[] = [];

  for (const unit of hitUnits) {
    // 3×9 거신이나 10×10 고정 초대형 보스는 밀리거나 끌려가지 않는다(무게 면역).
    if (unit.widthTiles >= 4 || unit.heightTiles >= 6) continue;
    taken.delete(`${Math.round(unit.x)},${Math.round(unit.y)}`);
    let curX = Math.round(unit.x), curY = Math.round(unit.y);
    let wallSlam = false;
    let lavaBurn = false;
    let collidedWithUnitId: string | undefined;

    if (profile.displace === "knockback") {
      const dx = unit.x - caster.x;
      const dy = unit.y - caster.y;
      const len = Math.max(0.5, Math.hypot(dx, dy));
      const sx = Math.round(dx / len), sy = Math.round(dy / len);
      for (let i = 0; i < steps; i += 1) {
        const nx = curX + sx, ny = curY + sy;
        // 적끼리 당구 충돌(Monster Bowling) 판정!
        const hitOther = allEnemies.find(
          (other) => other.alive && other.id !== unit.id && distanceToUnitBody(other, nx, ny) <= 0.65,
        );
        if (hitOther) {
          collidedWithUnitId = hitOther.id;
          break;
        }
        const kind = grid.at(nx, ny);
        if (kind === "wall") {
          if (config.terrainPhysics) wallSlam = true;
          break;
        }
        if (kind === "lava") {
          if (config.terrainPhysics) lavaBurn = true;
          break;
        }
        if (taken.has(`${nx},${ny}`) || !grid.canStand(nx, ny)) break;
        curX = nx;
        curY = ny;
      }
    } else if (profile.displace === "pullCenter") {
      for (let i = 0; i < steps; i += 1) {
        const dx = center.x - curX;
        const dy = center.y - curY;
        const dist = Math.hypot(dx, dy);
        if (dist <= 1.1) break;
        const nx = curX + Math.sign(Math.round(dx));
        const ny = curY + Math.sign(Math.round(dy));
        if (taken.has(`${nx},${ny}`) || !grid.canStand(nx, ny)) break;
        curX = nx;
        curY = ny;
      }
    }

    taken.add(`${curX},${curY}`);
    if (curX !== Math.round(unit.x) || curY !== Math.round(unit.y) || wallSlam || lavaBurn || collidedWithUnitId) {
      results.push({
        unitId: unit.id,
        from: { x: unit.x, y: unit.y },
        to: { x: curX, y: curY },
        wallSlam,
        lavaBurn,
        ...(collidedWithUnitId ? { collidedWithUnitId } : {}),
      });
    }
  }
  return results;
}

/**
 * 3×9 거신 / 10×10 고룡의 다부위 약점(좌익·용염핵·우익 등) 중 이번 기술 도형에 스치는 모든 부위 ID를 계산한다.
 * 직선 관통기(ray)나 삼각 결계(triangle) 각도를 잘 맞추면 한 번에 2~3개 부위가 연쇄 폭발한다!
 */
export function evaluateHitColossalParts(options: {
  readonly profile: FieldSkillProfile;
  readonly caster: SpatialPoint;
  readonly primaryTarget: SpatialUnit;
  readonly boss: SpatialUnit;
  readonly parts: readonly ColossalPartSpec[];
  readonly comboPartners?: readonly SpatialPoint[];
  readonly blockedAtTile?: SpatialPoint;
  readonly aimOverride?: SpatialPoint;
  readonly aimedPartId?: string;
}): string[] {
  const { profile, caster, primaryTarget, boss, parts, comboPartners, blockedAtTile, aimOverride, aimedPartId } = options;
  if (parts.length === 0 || !boss.alive) return [];
  if (blockedAtTile && profile.shape !== "ray") return [];

  const partUnits: SpatialUnit[] = parts
    .filter((p) => !p.broken)
    .map((p) => ({
      id: p.partId,
      x: boss.x + p.offsetX,
      y: boss.y + p.offsetY,
      widthTiles: 1.6,
      heightTiles: 1.6,
      alive: true,
    }));
  if (partUnits.length === 0) return [];

  // 플레이어가 개별 부위(예: 수리 두부·외장 실드)를 레티클로 직접 조준한 단일기면 그 부위를 정확히 저격!
  if (profile.shape === "single" && (!profile.comboZone || profile.comboZone === "none") && aimedPartId) {
    const direct = partUnits.find((pu) => pu.id === aimedPartId);
    if (direct) return [direct.id];
  }

  const aimPt = aimOverride ?? (primaryTarget.id === boss.id ? colossalAimPoint(boss) : { x: primaryTarget.x, y: primaryTarget.y });
  const hitIds: string[] = [];
  if (profile.comboZone === "triangle" && comboPartners && comboPartners.length >= 2) {
    const a = caster, b = comboPartners[0]!, c = comboPartners[1]!;
    for (const pu of partUnits) {
      if (pointInTriangle(pu.x, pu.y, a, b, c) || Math.hypot(pu.x - aimPt.x, pu.y - aimPt.y) <= profile.radiusTiles + 0.9) {
        hitIds.push(pu.id);
      }
    }
  } else if (profile.comboZone === "cross" && comboPartners && comboPartners.length >= 1) {
    const span = Math.max(1.85, profile.radiusTiles * 1.15);
    const bandHalfW = Math.max(0.85, profile.radiusTiles * 0.52);
    for (const pu of partUnits) {
      const dDiag1 = pointToSegmentDist(pu.x, pu.y, aimPt.x - span, aimPt.y + span, aimPt.x + span, aimPt.y - span);
      const dDiag2 = pointToSegmentDist(pu.x, pu.y, aimPt.x + span, aimPt.y + span, aimPt.x - span, aimPt.y - span);
      if (Math.min(dDiag1, dDiag2) <= bandHalfW) {
        hitIds.push(pu.id);
      }
    }
  } else if (profile.comboZone === "betweenLine" && comboPartners && comboPartners.length >= 1) {
    const mate = comboPartners[0]!;
    const bandHalfW = Math.max(0.85, profile.radiusTiles * 0.55);
    for (const pu of partUnits) {
      const dCross1 = pointToSegmentDist(pu.x, pu.y, caster.x, caster.y, aimPt.x, aimPt.y);
      const dCross2 = pointToSegmentDist(pu.x, pu.y, mate.x, mate.y, aimPt.x, aimPt.y);
      const dLink = pointToSegmentDist(pu.x, pu.y, caster.x, caster.y, mate.x, mate.y);
      if (Math.min(dCross1, dCross2, dLink) <= bandHalfW) {
        hitIds.push(pu.id);
      }
    }
  } else if (profile.shape === "ray") {
    const dx = aimPt.x - caster.x;
    const dy = aimPt.y - caster.y;
    const len = Math.max(0.5, Math.hypot(dx, dy));
    const ux = dx / len, uy = dy / len;
    const endX = blockedAtTile ? blockedAtTile.x - ux * 0.4 : caster.x + ux * profile.rangeTiles;
    const endY = blockedAtTile ? blockedAtTile.y - uy * 0.4 : caster.y + uy * profile.rangeTiles;
    const halfW = Math.max(0.68, profile.radiusTiles * 0.58);
    for (const pu of partUnits) {
      if (pointToSegmentDist(pu.x, pu.y, caster.x, caster.y, endX, endY) <= halfW) {
        hitIds.push(pu.id);
      }
    }
  } else if (profile.shape === "targetCircle" || profile.shape === "selfCircle") {
    const cx = profile.shape === "selfCircle" ? caster.x : aimPt.x;
    const cy = profile.shape === "selfCircle" ? caster.y : aimPt.y;
    for (const pu of partUnits) {
      if (Math.hypot(pu.x - cx, pu.y - cy) <= profile.radiusTiles + 0.75) {
        hitIds.push(pu.id);
      }
    }
  }

  // 단일 타격이라도 보스 본체를 맞혔다면 가장 가까운 부위 1개는 반드시 타격
  if (hitIds.length === 0 && primaryTarget.id === boss.id) {
    let best = partUnits[0]!;
    let bestDist = Math.hypot(best.x - caster.x, best.y - caster.y);
    for (const pu of partUnits.slice(1)) {
      const d = Math.hypot(pu.x - caster.x, pu.y - caster.y);
      if (d < bestDist) {
        best = pu;
        bestDist = d;
      }
    }
    hitIds.push(best.id);
  }
  return hitIds;
}

/**
 * 시전자 위치와 적의 바라보는 방향(facing), 아군 위치를 비교해
 * 백어택(1.5× + 자물쇠 추가 파괴) / 측면 기습(1.2×) / 인접 동료 협공(Link Rush)을 판정한다.
 */
export function evaluatePositionalAdvantage(options: {
  readonly casterId: string;
  readonly caster: SpatialPoint;
  readonly target: SpatialPoint;
  readonly targetFacing: FacingCardinal;
  readonly allies: readonly { readonly id: string; readonly x: number; readonly y: number; readonly alive: boolean }[];
}): PositionalAdvantage {
  const { casterId, caster, target, targetFacing, allies } = options;
  const fVec = targetFacing === "down" ? { x: 0, y: 1 }
    : targetFacing === "up" ? { x: 0, y: -1 }
    : targetFacing === "left" ? { x: -1, y: 0 }
    : { x: 1, y: 0 };

  const vx = caster.x - target.x;
  const vy = caster.y - target.y;
  const len = Math.hypot(vx, vy);
  let isBackstab = false;
  let isFlank = false;
  if (len >= 0.5) {
    const dot = (vx / len) * fVec.x + (vy / len) * fVec.y;
    if (dot <= -0.35) isBackstab = true;
    else if (dot <= 0.25) isFlank = true;
  }

  const linkedAllyIds = allies
    .filter((a) => a.alive && a.id !== casterId && Math.hypot(a.x - caster.x, a.y - caster.y) <= 1.75)
    .map((a) => a.id);

  return {
    isBackstab,
    isFlank,
    damageMultiplier: isBackstab ? 1.5 : isFlank ? 1.2 : 1.0,
    bonusLockBreaks: isBackstab ? 1 : 0,
    linkedAllyIds,
  };
}

/** 옵션 ③에서 적이 기둥에 가려진 아군을 쏘려 할 때 시야가 트이는 옆걸음 칸(1~2칸)을 찾는다(바보 AI 방지). */
export function findFlankTileForLineOfSight(
  grid: FieldGrid,
  enemy: SpatialUnit,
  target: SpatialPoint,
  occupied: readonly SpatialPoint[],
): SpatialPoint | undefined {
  if (enemy.widthTiles >= 4 || enemy.heightTiles >= 6) return undefined;
  if (!raycastWallBlock(grid, enemy, target)) return undefined;
  const blocked = new Set(occupied.map((p) => `${Math.round(p.x)},${Math.round(p.y)}`));
  for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [2, 0], [-2, 0]] as const) {
    const nx = Math.round(enemy.x) + dx, ny = Math.round(enemy.y) + dy;
    if (blocked.has(`${nx},${ny}`) || !grid.canStand(nx, ny)) continue;
    if (!raycastWallBlock(grid, { x: nx, y: ny }, target)) return { x: nx, y: ny };
  }
  return undefined;
}
