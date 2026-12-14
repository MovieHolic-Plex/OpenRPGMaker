import { cellPassability, inBounds, isPassable, ledgeDirectionAt } from "@/project/collision";
import { footprintBounds } from "@/project/footprint";
import { reliefAllowsStep } from "@/project/relief/walk";
import { resolveCellCollisionShape } from "@/project/tilesetSubCollision";
import type { CharacterFootprint, Dir, FootprintRect, GameMap, PassFlag, Project, TileCollisionShapeCode } from "@/project/types";

/** 1×1 기본 캐릭터 발밑 충돌 상자 반폭/반높이(타일 단위: 1.0 = 16px → 약 9.0×7.0px 발판). */
export const SUBTILE_FOOT_HALF_W = 0.28;
export const SUBTILE_FOOT_HALF_H = 0.22;

/** 기둥·나무 밑동·배럴("pillar") 원형 충돌 반지름(타일 단위: 0.32 = 5.12px 반지름, 지름 10.24px). */
export const SUBTILE_PILLAR_RADIUS = 0.32;
export const SUBTILE_PILLAR_OFFSET_Y = 0.03;

/** 직교 이동 중 문틀·기둥 모서리에 살짝 걸렸을 때 옆 빈 통로로 미끄러져 들어가는 최대 보정 폭(타일 단위: ±0.40 = ±6.4px). */
export const SUBTILE_CORNER_SLIDE_RANGE = 0.40;

/** 기본 벡터 회피 구르기 총 이동 거리(타일)와 지속 시간(ms). */
export const SUBTILE_ROLL_DISTANCE_TILES = 2.32;
export const SUBTILE_ROLL_DEFAULT_MS = 250;

export interface SubtileDynamicObstacle {
  readonly id: string;
  readonly passRect: FootprintRect;
  /** 실시간 액션 적/보스 여부(구르기 무적 프레임 중 몸통 통과 허용, 비구르기 시 원형/둥근 충돌). */
  readonly isActionEnemy?: boolean;
  /** 실시간 보간 중인 소수 타일 중심 좌표(1×1 적 원형 충돌 정밀화용). */
  readonly exactPos?: { readonly x: number; readonly y: number };
  /** 플레이어 접촉 시 이벤트 발동 대상인가(playerTouch / eventTouch). */
  readonly touchTrigger?: boolean;
}

export interface SubtileRollState {
  active: boolean;
  dirX: number;
  dirY: number;
  elapsedMs: number;
  durationMs: number;
  totalTiles: number;
}

export interface SubtileStepInput {
  readonly project: Project;
  readonly map: GameMap;
  /** 현재 연속 타일 좌표(정수 (tx, ty) = 그 칸 정중앙 발밑 정지 위치). */
  readonly x: number;
  readonly y: number;
  /** 현재 논리 정수 타일 좌표(항상 통행 가능한 칸 불변식 유지). */
  readonly anchorX: number;
  readonly anchorY: number;
  /** 요청 이동 변위(타일 단위). 대각선은 호출부 또는 normalizeMoveVector 로 정규화. */
  readonly moveDx: number;
  readonly moveDy: number;
  readonly footprint?: CharacterFootprint;
  readonly passRows?: number;
  readonly obstacles?: readonly SubtileDynamicObstacle[];
  /** 구르기 무적 창 중 적 몸통 통과 허용 여부(벽·절벽·난간·일반 NPC는 여전히 100% 차단). */
  readonly passThroughEnemies?: boolean;
  /** 문틀·기둥 모서리 자동 활주 활성화(기본 true, 넉백·구르기 중에도 자연 반사/활주). */
  readonly allowCornerSlide?: boolean;
  /** 한 방향 턱(ledge) 감지용 입력 방향. */
  readonly pressedDir?: Dir | null;
  readonly noclip?: boolean;
}

export interface SubtileStepResult {
  readonly x: number;
  readonly y: number;
  readonly anchorX: number;
  readonly anchorY: number;
  readonly blockedX: boolean;
  readonly blockedY: boolean;
  readonly cornerSlid: boolean;
  readonly touchedObstacleIds: readonly string[];
  /** 한 방향 턱(ledge) 앞에서 해당 방향으로 밀었을 때 발동할 턱 점프 목표 방향. */
  readonly triggeredLedge?: { readonly dir: Dir; readonly ledgeX: number; readonly ledgeY: number };
}

type Aabb = {
  readonly minX: number;
  readonly maxX: number;
  readonly minY: number;
  readonly maxY: number;
  readonly obstacleId?: string;
};

type CircleCollider = {
  readonly cx: number;
  readonly cy: number;
  readonly r: number;
  readonly obstacleId?: string;
};

type SlopeCorner = "NE" | "NW" | "SE" | "SW";

type SlopeCollider = {
  readonly cellX: number;
  readonly cellY: number;
  readonly corner: SlopeCorner;
};

interface LocalCollisionField {
  readonly aabbs: Aabb[];
  readonly circles: CircleCollider[];
  readonly slopes: SlopeCollider[];
  readonly ledgeHits: { readonly dir: Dir; readonly x: number; readonly y: number }[];
}

export function createSubtileRollState(): SubtileRollState {
  return {
    active: false,
    dirX: 0,
    dirY: 1,
    elapsedMs: 0,
    durationMs: SUBTILE_ROLL_DEFAULT_MS,
    totalTiles: SUBTILE_ROLL_DISTANCE_TILES,
  };
}

/** 8방향(또는 임의 2D 입력) 이동 벡터를 길이 1 이하로 정규화해 대각선 √2 속도 폭주를 막는다. */
export function normalizeSubtileInputVector(rawX: number, rawY: number, fourWay = false): { readonly vx: number; readonly vy: number } {
  if (rawX === 0 && rawY === 0) return { vx: 0, vy: 0 };
  if (fourWay) {
    if (Math.abs(rawX) >= Math.abs(rawY)) return { vx: Math.sign(rawX), vy: 0 };
    return { vx: 0, vy: Math.sign(rawY) };
  }
  const len = Math.hypot(rawX, rawY);
  if (len <= 1e-6) return { vx: 0, vy: 0 };
  const scale = len > 1 ? 1 / len : 1;
  return { vx: (rawX / len) * Math.min(1, len) * (scale === 1 ? 1 : 1), vy: (rawY / len) * Math.min(1, len) * (scale === 1 ? 1 : 1) };
}

export function startSubtileRoll(
  roll: SubtileRollState,
  rawDirX: number,
  rawDirY: number,
  fallbackFacing: Dir,
  durationMs = SUBTILE_ROLL_DEFAULT_MS,
  totalTiles = SUBTILE_ROLL_DISTANCE_TILES,
): void {
  let dx = rawDirX;
  let dy = rawDirY;
  if (Math.abs(dx) < 1e-4 && Math.abs(dy) < 1e-4) {
    const d = dirUnit(fallbackFacing);
    dx = d.x;
    dy = d.y;
  }
  const len = Math.max(1e-6, Math.hypot(dx, dy));
  roll.active = true;
  roll.dirX = dx / len;
  roll.dirY = dy / len;
  roll.elapsedMs = 0;
  roll.durationMs = Math.max(90, durationMs);
  roll.totalTiles = Math.max(0.6, totalTiles);
}

/**
 * 감속 곡선 `v(u) = (3/2) * (1 - u^2)` (`∫_0^1 (3/2)(1 - u^2) du = 1.0`)을 정확히 적분해
 * 프레임 주사율과 무관하게 총 구르기 이동 거리가 `totalTiles` 로 일치하도록 이번 프레임 변위를 돌려준다.
 */
export function advanceSubtileRollDisplacement(
  roll: SubtileRollState,
  deltaMs: number,
): { readonly dx: number; readonly dy: number; readonly active: boolean } {
  if (!roll.active || deltaMs <= 0) {
    return { dx: 0, dy: 0, active: roll.active };
  }
  const dur = Math.max(1, roll.durationMs);
  const u0 = Math.min(1, Math.max(0, roll.elapsedMs / dur));
  roll.elapsedMs = Math.min(dur, roll.elapsedMs + deltaMs);
  const u1 = Math.min(1, Math.max(0, roll.elapsedMs / dur));
  // F(u) = 1.5 * (u - u^3 / 3) → F(0) = 0, F(1) = 1
  const f0 = 1.5 * (u0 - (u0 * u0 * u0) / 3);
  const f1 = 1.5 * (u1 - (u1 * u1 * u1) / 3);
  const dist = Math.max(0, (f1 - f0) * roll.totalTiles);
  if (roll.elapsedMs >= dur - 1e-4) {
    roll.active = false;
  }
  return {
    dx: roll.dirX * dist,
    dy: roll.dirY * dist,
    active: roll.active,
  };
}

export function footHalfExtents(footprint?: CharacterFootprint, passRows?: number): { readonly halfW: number; readonly halfH: number } {
  const w = Math.max(1, Math.floor(footprint?.width ?? 1));
  const h = Math.max(1, Math.floor(passRows ?? footprint?.height ?? 1));
  return {
    halfW: (w - 1) * 0.5 + SUBTILE_FOOT_HALF_W,
    halfH: (h - 1) * 0.5 + SUBTILE_FOOT_HALF_H,
  };
}

function dirUnit(dir: Dir): { readonly x: number; readonly y: number } {
  switch (dir) {
    case "left":
      return { x: -1, y: 0 };
    case "right":
      return { x: 1, y: 0 };
    case "up":
      return { x: 0, y: -1 };
    case "down":
      return { x: 0, y: 1 };
  }
}

function oppositeDir(dir: Dir): Dir {
  switch (dir) {
    case "left":
      return "right";
    case "right":
      return "left";
    case "up":
      return "down";
    case "down":
      return "up";
  }
}

function passAllowsDir(pass: PassFlag, dir: Dir): boolean {
  return pass[dir];
}

function emitCellSubShape(field: LocalCollisionField, cx: number, cy: number, shape: TileCollisionShapeCode): void {
  if (shape === "none") return;
  const l = cx - 0.5;
  const r = cx + 0.5;
  const t = cy - 0.5;
  const b = cy + 0.5;

  switch (shape) {
    case "full":
    case "q15":
      field.aabbs.push({ minX: l, maxX: r, minY: t, maxY: b });
      return;
    case "bottomHalf":
    case "q12":
      field.aabbs.push({ minX: l, maxX: r, minY: cy, maxY: b });
      return;
    case "topHalf":
    case "q3":
      field.aabbs.push({ minX: l, maxX: r, minY: t, maxY: cy });
      return;
    case "leftHalf":
    case "q5":
      field.aabbs.push({ minX: l, maxX: cx, minY: t, maxY: b });
      return;
    case "rightHalf":
    case "q10":
      field.aabbs.push({ minX: cx, maxX: r, minY: t, maxY: b });
      return;
    case "wallBase":
      field.aabbs.push({ minX: l, maxX: r, minY: cy + 0.12, maxY: b });
      return;
    case "pillar":
      field.circles.push({ cx, cy: cy + SUBTILE_PILLAR_OFFSET_Y, r: SUBTILE_PILLAR_RADIUS });
      return;
    case "slopeNE":
      field.slopes.push({ cellX: cx, cellY: cy, corner: "NE" });
      return;
    case "slopeNW":
      field.slopes.push({ cellX: cx, cellY: cy, corner: "NW" });
      return;
    case "slopeSE":
      field.slopes.push({ cellX: cx, cellY: cy, corner: "SE" });
      return;
    case "slopeSW":
      field.slopes.push({ cellX: cx, cellY: cy, corner: "SW" });
      return;
    default: {
      // q1..q14 4분면 비트마스크(1=NW, 2=NE, 4=SW, 8=SE)
      const mask = Number(shape.slice(1));
      if (!Number.isInteger(mask) || mask <= 0) {
        field.aabbs.push({ minX: l, maxX: r, minY: t, maxY: b });
        return;
      }
      if (mask & 1) field.aabbs.push({ minX: l, maxX: cx, minY: t, maxY: cy });
      if (mask & 2) field.aabbs.push({ minX: cx, maxX: r, minY: t, maxY: cy });
      if (mask & 4) field.aabbs.push({ minX: l, maxX: cx, minY: cy, maxY: b });
      if (mask & 8) field.aabbs.push({ minX: cx, maxX: r, minY: cy, maxY: b });
    }
  }
}

/**
 * 기준 정수 칸 `(anchorX, anchorY)` 주변 3×3 이웃에 대해:
 * 1) `map.relief` 단차 절벽 & 계단 옆 난간(`reliefAllowsStep`) 경계 장벽
 * 2) 4방향 `PassFlag` 단방향/양방향 얇은 울타리·카운터 경계 장벽
 * 3) 한 방향 턱(`ledgeDirectionAt`) 경계 장벽 + 점프 트리거 후보
 * 4) 대각선 코너 끼임 방지(양쪽 직교 이웃이 모두 막힌 경우 대각 통과 원천 봉쇄 — `eventPassageBlock.ts` 정합)
 * 5) 타일 내부 서브타일 충돌 형상(`pillar` 원형, `half`/`wallBase` 사각, `slope*` 45° 경사면, `q1..q14` 4분면)
 * 6) 동적 솔리드 이벤트 및 액션 적 충돌체(구르기 무적 중 적 몸통 통과)
 * 를 수집한다.
 */
function buildLocalCollisionField(
  project: Project,
  map: GameMap,
  anchorX: number,
  anchorY: number,
  obstacles: readonly SubtileDynamicObstacle[],
  passThroughEnemies: boolean,
  footHalfH = SUBTILE_FOOT_HALF_H,
): LocalCollisionField {
  const field: LocalCollisionField = {
    aabbs: [],
    circles: [],
    slopes: [],
    ledgeHits: [],
  };
  const tileset = project.tilesets[map.tilesetId];
  const cellPassAt = (tx: number, ty: number): PassFlag =>
    tileset && inBounds(map, tx, ty)
      ? cellPassability(tileset, map, ty * map.width + tx)
      : { up: true, down: true, left: true, right: true };
  const sourcePass = cellPassAt(anchorX, anchorY);

  const WALL_THICK = 0.5;
  const addEdgeWall = (dir: Dir): void => {
    const l = anchorX - 0.5;
    const r = anchorX + 0.5;
    const t = anchorY - 0.5;
    const b = anchorY + 0.5;
    switch (dir) {
      case "up":
        field.aabbs.push({ minX: l - 1, maxX: r + 1, minY: t - WALL_THICK, maxY: t });
        break;
      case "down":
        field.aabbs.push({ minX: l - 1, maxX: r + 1, minY: b, maxY: b + WALL_THICK });
        break;
      case "left":
        field.aabbs.push({ minX: l - WALL_THICK, maxX: l, minY: t - 1, maxY: b + 1 });
        break;
      case "right":
        field.aabbs.push({ minX: r, maxX: r + WALL_THICK, minY: t - 1, maxY: b + 1 });
        break;
    }
  };

  const hasSolidBlockingEventOnCell = (cx: number, cy: number): boolean => {
    for (const obs of obstacles) {
      if (passThroughEnemies && obs.isActionEnemy) continue;
      if (cx >= obs.passRect.left && cx <= obs.passRect.right && cy >= obs.passRect.top && cy <= obs.passRect.bottom) {
        return true;
      }
    }
    return false;
  };

  // 직교 4방향 경계 게이트 판정
  const orthoOpen: Record<Dir, boolean> = { up: true, down: true, left: true, right: true };
  const cardinals: readonly { readonly dir: Dir; readonly dx: number; readonly dy: number }[] = [
    { dir: "up", dx: 0, dy: -1 },
    { dir: "down", dx: 0, dy: 1 },
    { dir: "left", dx: -1, dy: 0 },
    { dir: "right", dx: 1, dy: 0 },
  ];

  for (const { dir, dx, dy } of cardinals) {
    const nx = anchorX + dx;
    const ny = anchorY + dy;
    if (!inBounds(map, nx, ny)) {
      orthoOpen[dir] = false;
      addEdgeWall(dir);
      continue;
    }
    if (!reliefAllowsStep(map.relief, anchorX, anchorY, nx, ny)) {
      orthoOpen[dir] = false;
      addEdgeWall(dir);
      continue;
    }
    if (tileset) {
      const ledge = ledgeDirectionAt(tileset, map, nx, ny);
      if (ledge !== null) {
        orthoOpen[dir] = false;
        addEdgeWall(dir);
        if (ledge === dir) {
          field.ledgeHits.push({ dir, x: nx, y: ny });
        }
        continue;
      }
    }
    if (!passAllowsDir(sourcePass, dir)) {
      orthoOpen[dir] = false;
      addEdgeWall(dir);
      continue;
    }
    const targetPass = cellPassAt(nx, ny);
    const opp = oppositeDir(dir);
    if (!passAllowsDir(targetPass, opp)) {
      const targetShape = resolveCellCollisionShape(project, map, nx, ny);
      if (targetShape === "none") {
        // 부분 방향 울타리/카운터로 인해 이 방향 진입만 차단된 경우 → 경계선 차단.
        orthoOpen[dir] = false;
        addEdgeWall(dir);
        continue;
      }
      // 완전 막힘(X) 또는 서브형상("pillar" 등): 대각선 핀치 계산에서는 X 타일 자체를 직교 통과 불가로 기록한다.
      if (targetShape === "full" || !isPassable(project, map, nx, ny)) {
        orthoOpen[dir] = false;
      }
    }
    if (hasSolidBlockingEventOnCell(nx, ny)) {
      orthoOpen[dir] = false;
    }
  }

  // 3/4 투영 남쪽 절벽 림 정렬: characterSpriteY(y) = (y + 1) * tileSize 이므로 남쪽 절벽이 있는 열(col)에서
  // y > anchorY 로 넘어가면 발끝이 절벽 석재 테두리 밖 허공으로 삐져나가고 footLift 행(Math.ceil(y+1)-1)이 아래 단으로 떨어진다.
  // 남쪽 절벽 열에 한해 발밑 하단을 anchorY + footHalfH(즉 중심 y <= anchorY)로 맞춰 절벽 끝 석재 테두리 위에 정확히 세운다.
  if (map.relief && anchorY + 1 < map.height) {
    for (let dx = -1; dx <= 1; dx += 1) {
      const col = anchorX + dx;
      if (col < 0 || col >= map.width) continue;
      if (!reliefAllowsStep(map.relief, col, anchorY, col, anchorY + 1)) {
        field.aabbs.push({
          minX: col - 0.5,
          maxX: col + 0.5,
          minY: anchorY + footHalfH,
          maxY: anchorY + 0.5 + WALL_THICK,
        });
      }
    }
  }

  // 주변 3×3 칸 지형 서브형상 및 대각선 핀치/절벽 봉쇄
  for (let dy = -1; dy <= 1; dy += 1) {
    for (let dx = -1; dx <= 1; dx += 1) {
      const cx = anchorX + dx;
      const cy = anchorY + dy;
      if (!inBounds(map, cx, cy)) {
        field.aabbs.push({ minX: cx - 0.5, maxX: cx + 0.5, minY: cy - 0.5, maxY: cy + 0.5 });
        continue;
      }

      if (dx !== 0 && dy !== 0) {
        const dirH: Dir = dx < 0 ? "left" : "right";
        const dirV: Dir = dy < 0 ? "up" : "down";
        // 대각 코너 핀치 불변식: 양쪽 직교 이웃이 모두 막혔으면 대각선 틈새 비집고 들어가기를 원천 차단!
        const pinched = !orthoOpen[dirH] && !orthoOpen[dirV];
        // 또한 대각 칸으로 이어지는 유효한 직교 다리(relief + PassFlag)가 하나도 없으면 대각 칸 진입 차단!
        const bridgeH =
          orthoOpen[dirH]
          && reliefAllowsStep(map.relief, anchorX + dx, anchorY, cx, cy)
          && (!tileset || (
            passAllowsDir(cellPassAt(anchorX + dx, anchorY), dirV)
            && ledgeDirectionAt(tileset, map, cx, cy) === null
          ));
        const bridgeV =
          orthoOpen[dirV]
          && reliefAllowsStep(map.relief, anchorX, anchorY + dy, cx, cy)
          && (!tileset || (
            passAllowsDir(cellPassAt(anchorX, anchorY + dy), dirH)
            && ledgeDirectionAt(tileset, map, cx, cy) === null
          ));
        if (pinched || (!bridgeH && !bridgeV)) {
          field.aabbs.push({ minX: cx - 0.5, maxX: cx + 0.5, minY: cy - 0.5, maxY: cy + 0.5 });
          continue;
        }
        // 대각 칸 진입 방향의 부분 PassFlag 검사
        if (tileset) {
          const diagPass = cellPassAt(cx, cy);
          const allowFromH = bridgeH && passAllowsDir(diagPass, oppositeDir(dirV));
          const allowFromV = bridgeV && passAllowsDir(diagPass, oppositeDir(dirH));
          if (!allowFromH && !allowFromV && resolveCellCollisionShape(project, map, cx, cy) === "none") {
            field.aabbs.push({ minX: cx - 0.5, maxX: cx + 0.5, minY: cy - 0.5, maxY: cy + 0.5 });
            continue;
          }
        }
      }

      if (dx === 0 && dy === 0) continue;
      const shape = resolveCellCollisionShape(project, map, cx, cy);
      emitCellSubShape(field, cx, cy, shape);
    }
  }

  // 동적 이벤트·적 충돌체 추가
  for (const obs of obstacles) {
    if (passThroughEnemies && obs.isActionEnemy) continue;
    const rect = obs.passRect;
    if (
      rect.right < anchorX - 2
      || rect.left > anchorX + 2
      || rect.bottom < anchorY - 2
      || rect.top > anchorY + 2
    ) {
      continue;
    }
    const singleCell = rect.left === rect.right && rect.top === rect.bottom;
    if (obs.isActionEnemy && singleCell) {
      const cx = obs.exactPos ? obs.exactPos.x : rect.left;
      const cy = obs.exactPos ? obs.exactPos.y : rect.top;
      field.circles.push({ cx, cy, r: 0.33, obstacleId: obs.id });
    } else {
      const padX = obs.isActionEnemy ? 0.42 : 0.46;
      const padTop = obs.isActionEnemy ? 0.38 : 0.44;
      const padBottom = obs.isActionEnemy ? 0.42 : 0.46;
      field.aabbs.push({
        minX: rect.left - padX,
        maxX: rect.right + padX,
        minY: rect.top - padTop,
        maxY: rect.bottom + padBottom,
        obstacleId: obs.id,
      });
    }
  }

  return field;
}

function resolveFootAgainstField(
  px: number,
  py: number,
  halfW: number,
  halfH: number,
  field: LocalCollisionField,
  touchedIds: Set<string>,
): { x: number; y: number; pushedX: boolean; pushedY: boolean } {
  let x = px;
  let y = py;
  let pushedX = false;
  let pushedY = false;

  // 2회 반복 투영으로 모서리 다중 접촉(벽+기둥, 경사면+벽)에서도 침투 0 보장.
  for (let iter = 0; iter < 2; iter += 1) {
    // 1) AABB 충돌 해소(최소 침투 축 투영)
    for (const box of field.aabbs) {
      const overlapX = Math.min(x + halfW, box.maxX) - Math.max(x - halfW, box.minX);
      const overlapY = Math.min(y + halfH, box.maxY) - Math.max(y - halfH, box.minY);
      if (overlapX <= 1e-6 || overlapY <= 1e-6) continue;
      if (box.obstacleId) touchedIds.add(box.obstacleId);
      const boxCenterX = (box.minX + box.maxX) * 0.5;
      const boxCenterY = (box.minY + box.maxY) * 0.5;
      if (overlapX < overlapY) {
        x += x < boxCenterX ? -overlapX : overlapX;
        pushedX = true;
      } else {
        y += y < boxCenterY ? -overlapY : overlapY;
        pushedY = true;
      }
    }

    // 2) 원형 기둥/적 충돌 해소(발 상자 위 최근접점 ↔ 원 중심 방사형 밀어내기 → 매끄러운 360° 원호 활주!)
    for (const circle of field.circles) {
      const closestX = Math.max(x - halfW, Math.min(circle.cx, x + halfW));
      const closestY = Math.max(y - halfH, Math.min(circle.cy, y + halfH));
      const dx = x === closestX && y === closestY ? x - circle.cx : closestX - circle.cx;
      const dy = x === closestX && y === closestY ? y - circle.cy : closestY - circle.cy;
      const distSq = dx * dx + dy * dy;
      if (circle.cx >= x - halfW && circle.cx <= x + halfW && circle.cy >= y - halfH && circle.cy <= y + halfH) {
        // 원 중심이 발 상자 안까지 들어온 극단 케이스
        const cdx = x - circle.cx;
        const cdy = y - circle.cy;
        const clen = Math.hypot(cdx, cdy);
        const nx = clen > 1e-5 ? cdx / clen : 0;
        const ny = clen > 1e-5 ? cdy / clen : 1;
        const targetDist = circle.r + Math.max(halfW, halfH) + 0.01;
        x = circle.cx + nx * targetDist;
        y = circle.cy + ny * targetDist;
        if (Math.abs(nx) > 0.2) pushedX = true;
        if (Math.abs(ny) > 0.2) pushedY = true;
        if (circle.obstacleId) touchedIds.add(circle.obstacleId);
        continue;
      }
      if (distSq >= circle.r * circle.r - 1e-9) continue;
      if (circle.obstacleId) touchedIds.add(circle.obstacleId);
      const dist = Math.sqrt(Math.max(1e-12, distSq));
      // closest 점은 발 상자 경계 위 점, 원 바깥으로 (circle.r - dist) 만큼 밀어낸다.
      const nx = (x - circle.cx) / Math.max(1e-5, Math.hypot(x - circle.cx, y - circle.cy));
      const ny = (y - circle.cy) / Math.max(1e-5, Math.hypot(x - circle.cx, y - circle.cy));
      const push = circle.r - dist;
      const pnx = dist > 1e-5 ? dx / dist : nx;
      const pny = dist > 1e-5 ? dy / dist : ny;
      x += pnx * push;
      y += pny * push;
      if (Math.abs(pnx) > 0.25) pushedX = true;
      if (Math.abs(pny) > 0.25) pushedY = true;
    }

    // 3) 45° 경사면(slopeNE/NW/SE/SW) 충돌 해소
    for (const slope of field.slopes) {
      const l = slope.cellX - 0.5;
      const r = slope.cellX + 0.5;
      const t = slope.cellY - 0.5;
      const b = slope.cellY + 0.5;
      if (x + halfW <= l || x - halfW >= r || y + halfH <= t || y - halfH >= b) continue;
      // 막힌 코너 쪽의 발 상자 꼭짓점이 45° 대각 반평면을 침범했는지 검사한다.
      // 셀 내부 로컬 좌표 u = px - l ∈ [0,1], v = py - t ∈ [0,1]
      if (slope.corner === "NW") {
        // 막힌 영역: u + v < 1 (좌상 삼각형) → 발 상자 좌상 꼭짓점 (x - halfW, y - halfH) 가 가장 깊게 침투
        const u = (x - halfW) - l;
        const v = (y - halfH) - t;
        const pen = 1 - (u + v);
        if (pen > 0 && u < 1 && v < 1) {
          const shift = pen * 0.5;
          x += shift;
          y += shift;
          pushedX = true;
          pushedY = true;
        }
      } else if (slope.corner === "NE") {
        // 막힌 영역: (1 - u) + v < 1 → u - v > 0 (우상 삼각형), 발 상자 우상 꼭짓점 (x + halfW, y - halfH)
        const u = (x + halfW) - l;
        const v = (y - halfH) - t;
        const pen = u - v;
        if (pen > 0 && u > 0 && v < 1) {
          const shift = pen * 0.5;
          x -= shift;
          y += shift;
          pushedX = true;
          pushedY = true;
        }
      } else if (slope.corner === "SW") {
        // 막힌 영역: v - u > 0 (좌하 삼각형), 발 상자 좌하 꼭짓점 (x - halfW, y + halfH)
        const u = (x - halfW) - l;
        const v = (y + halfH) - t;
        const pen = v - u;
        if (pen > 0 && u < 1 && v > 0) {
          const shift = pen * 0.5;
          x += shift;
          y -= shift;
          pushedX = true;
          pushedY = true;
        }
      } else if (slope.corner === "SE") {
        // 막힌 영역: u + v > 1 (우하 삼각형), 발 상자 우하 꼭짓점 (x + halfW, y + halfH)
        const u = (x + halfW) - l;
        const v = (y + halfH) - t;
        const pen = (u + v) - 1;
        if (pen > 0 && u > 0 && v > 0) {
          const shift = pen * 0.5;
          x -= shift;
          y -= shift;
          pushedX = true;
          pushedY = true;
        }
      }
    }
  }

  return { x, y, pushedX, pushedY };
}

/**
 * 연속 좌표 `(fx, fy)` 에서 새로운 논리 정수 타일 `(anchorX, anchorY)` 를 안전하게 갱신한다.
 * 핵심 불변식: 기둥("pillar")이나 반칸 소품("bottomHalf")이 놓인 `X` 타일의 투명 여백 모서리를 스쳐 지나갈 때에도
 * `anchorX, anchorY` (`scene.tileX/Y`, `session.x/y`) 는 **절대로 통행 불가(`X`) 칸으로 넘어가지 않고**
 * 항상 걸을 수 있는 유효 칸 위에만 머문다!
 */
export function resolveSafeLogicalAnchor(
  project: Project,
  map: GameMap,
  fx: number,
  fy: number,
  prevAnchorX: number,
  prevAnchorY: number,
  obstacles: readonly SubtileDynamicObstacle[],
  passThroughEnemies: boolean,
): { readonly x: number; readonly y: number } {
  const candX = Math.max(0, Math.min(map.width - 1, Math.round(fx)));
  const candY = Math.max(0, Math.min(map.height - 1, Math.round(fy)));
  if (candX === prevAnchorX && candY === prevAnchorY) {
    return { x: prevAnchorX, y: prevAnchorY };
  }

  const isCellValidAnchor = (tx: number, ty: number): boolean => {
    if (!inBounds(map, tx, ty)) return false;
    if (!isPassable(project, map, tx, ty)) return false;
    const tileset = project.tilesets[map.tilesetId];
    if (tileset && ledgeDirectionAt(tileset, map, tx, ty) !== null) return false;
    for (const obs of obstacles) {
      if (passThroughEnemies && obs.isActionEnemy) continue;
      if (tx >= obs.passRect.left && tx <= obs.passRect.right && ty >= obs.passRect.top && ty <= obs.passRect.bottom) {
        return false;
      }
    }
    return true;
  };

  const canReachFromPrev = (tx: number, ty: number): boolean => {
    const dx = tx - prevAnchorX;
    const dy = ty - prevAnchorY;
    if (dx === 0 && dy === 0) return true;
    if (Math.abs(dx) + Math.abs(dy) === 1) {
      return reliefAllowsStep(map.relief, prevAnchorX, prevAnchorY, tx, ty) && isCellValidAnchor(tx, ty);
    }
    if (Math.abs(dx) === 1 && Math.abs(dy) === 1) {
      if (!isCellValidAnchor(tx, ty)) return false;
      const viaH =
        isCellValidAnchor(prevAnchorX + dx, prevAnchorY)
        && reliefAllowsStep(map.relief, prevAnchorX, prevAnchorY, prevAnchorX + dx, prevAnchorY)
        && reliefAllowsStep(map.relief, prevAnchorX + dx, prevAnchorY, tx, ty);
      const viaV =
        isCellValidAnchor(prevAnchorX, prevAnchorY + dy)
        && reliefAllowsStep(map.relief, prevAnchorX, prevAnchorY, prevAnchorX, prevAnchorY + dy)
        && reliefAllowsStep(map.relief, prevAnchorX, prevAnchorY + dy, tx, ty);
      return viaH || viaV;
    }
    return isCellValidAnchor(tx, ty);
  };

  if (canReachFromPrev(candX, candY)) {
    return { x: candX, y: candY };
  }

  // 후보 칸이 기둥/반칸 X 타일 여백이면 두 축 중 유효한 단일 직교 이웃으로만 앵커를 전진시킨다.
  const candidates: { x: number; y: number; dist: number }[] = [];
  for (const [tx, ty] of [
    [candX, prevAnchorY],
    [prevAnchorX, candY],
  ] as const) {
    if ((tx !== prevAnchorX || ty !== prevAnchorY) && canReachFromPrev(tx, ty)) {
      candidates.push({ x: tx, y: ty, dist: Math.hypot(fx - tx, fy - ty) });
    }
  }
  candidates.sort((a, b) => a.dist - b.dist);
  if (candidates.length > 0) {
    return { x: candidates[0]!.x, y: candidates[0]!.y };
  }
  return { x: prevAnchorX, y: prevAnchorY };
}

/**
 * 서브타일 연속 이동 물리 스텝(Swept Substep + Directed Relief/PassFlag Boundary Gate + Corner Sliding).
 * 한 프레임 이동량이 클 때(고속 구르기·넉백·낮은 FPS) 터널링이 절대 일어나지 않도록 0.18타일(≈2.9px) 단위로 쪼개 적분한다.
 */
export function stepSubtileMovement(input: SubtileStepInput): SubtileStepResult {
  const { project, map, footprint, passRows } = input;
  const { halfW, halfH } = footHalfExtents(footprint, passRows);
  const obstacles = input.obstacles ?? [];
  const passThroughEnemies = input.passThroughEnemies === true;
  const allowCornerSlide = input.allowCornerSlide !== false;

  if (input.noclip) {
    const nx = Math.max(-0.5 + halfW, Math.min(map.width - 0.5 - halfW, input.x + input.moveDx));
    const ny = Math.max(-0.5 + halfH, Math.min(map.height - 0.5 - halfH, input.y + input.moveDy));
    return {
      x: nx,
      y: ny,
      anchorX: Math.max(0, Math.min(map.width - 1, Math.round(nx))),
      anchorY: Math.max(0, Math.min(map.height - 1, Math.round(ny))),
      blockedX: false,
      blockedY: false,
      cornerSlid: false,
      touchedObstacleIds: [],
    };
  }

  const totalDist = Math.hypot(input.moveDx, input.moveDy);
  const substeps = Math.max(1, Math.min(12, Math.ceil(totalDist / 0.18)));
  const stepDx = input.moveDx / substeps;
  const stepDy = input.moveDy / substeps;

  let curX = input.x;
  let curY = input.y;
  let anchorX = input.anchorX;
  let anchorY = input.anchorY;
  let anyBlockedX = false;
  let anyBlockedY = false;
  let cornerSlid = false;
  const touchedIds = new Set<string>();
  let triggeredLedge: { readonly dir: Dir; readonly ledgeX: number; readonly ledgeY: number } | undefined;

  const minMapX = -0.5 + halfW;
  const maxMapX = Math.max(minMapX, map.width - 0.5 - halfW);
  const minMapY = -0.5 + halfH;
  const maxMapY = Math.max(minMapY, map.height - 0.5 - halfH);

  for (let s = 0; s < substeps; s += 1) {
    const field = buildLocalCollisionField(project, map, anchorX, anchorY, obstacles, passThroughEnemies, halfH);
    const beforeX = curX;
    const beforeY = curY;

    const tryX = Math.max(minMapX, Math.min(maxMapX, curX + stepDx));
    const tryY = Math.max(minMapY, Math.min(maxMapY, curY + stepDy));

    const resolved = resolveFootAgainstField(tryX, tryY, halfW, halfH, field, touchedIds);
    curX = Math.max(minMapX, Math.min(maxMapX, resolved.x));
    curY = Math.max(minMapY, Math.min(maxMapY, resolved.y));

    if (
      (Math.abs(stepDy) <= 1e-5 && Math.abs(curY - beforeY) > 1e-4)
      || (Math.abs(stepDx) <= 1e-5 && Math.abs(curX - beforeX) > 1e-4)
    ) {
      cornerSlid = true;
    }

    const blockedOnX = Math.abs(stepDx) > 1e-5 && Math.abs(curX - beforeX) < Math.abs(stepDx) * 0.35;
    const blockedOnY = Math.abs(stepDy) > 1e-5 && Math.abs(curY - beforeY) < Math.abs(stepDy) * 0.35;
    if (blockedOnX) anyBlockedX = true;
    if (blockedOnY) anyBlockedY = true;

    // 한 방향 턱(ledge) 점프 감지: 정면 경계에 닿은 채 턱 방향으로 밀면 2칸 점프 신호를 반환한다.
    if (!triggeredLedge && input.pressedDir && (blockedOnX || blockedOnY)) {
      const hit = field.ledgeHits.find((entry) => entry.dir === input.pressedDir);
      if (hit) {
        const edgeDist =
          hit.dir === "down"
            ? Math.abs((curY + halfH) - (anchorY + 0.5))
            : hit.dir === "up"
              ? Math.abs((curY - halfH) - (anchorY - 0.5))
              : hit.dir === "right"
                ? Math.abs((curX + halfW) - (anchorX + 0.5))
                : Math.abs((curX - halfW) - (anchorX - 0.5));
        if (edgeDist <= 0.08) {
          triggeredLedge = { dir: hit.dir, ledgeX: hit.x, ledgeY: hit.y };
        }
      }
    }

    // 직교 이동 중 문틀·기둥 모서리 자동 슬라이딩(±0.40 타일 범위 안에서 빈 통로가 열려 있으면 옆으로 부드럽게 유도)
    if (allowCornerSlide && !triggeredLedge) {
      const pureHorizontal = Math.abs(stepDx) > 1e-4 && Math.abs(stepDy) <= 1e-5 && blockedOnX;
      const pureVertical = Math.abs(stepDy) > 1e-4 && Math.abs(stepDx) <= 1e-5 && blockedOnY;
      if (pureHorizontal) {
        const slideDir = findCornerSlideSign(beforeX, beforeY, Math.sign(stepDx), "x", halfW, halfH, field, minMapX, maxMapX, minMapY, maxMapY);
        if (slideDir !== 0) {
          const slideStep = Math.abs(stepDx) * 0.88 * slideDir;
          const probeTouches = new Set<string>();
          const slid = resolveFootAgainstField(
            curX,
            Math.max(minMapY, Math.min(maxMapY, curY + slideStep)),
            halfW,
            halfH,
            field,
            probeTouches,
          );
          if (Math.abs(slid.y - curY) > 1e-4) {
            curY = Math.max(minMapY, Math.min(maxMapY, slid.y));
            cornerSlid = true;
          }
        }
      } else if (pureVertical) {
        const slideDir = findCornerSlideSign(beforeX, beforeY, Math.sign(stepDy), "y", halfW, halfH, field, minMapX, maxMapX, minMapY, maxMapY);
        if (slideDir !== 0) {
          const slideStep = Math.abs(stepDy) * 0.88 * slideDir;
          const probeTouches = new Set<string>();
          const slid = resolveFootAgainstField(
            Math.max(minMapX, Math.min(maxMapX, curX + slideStep)),
            curY,
            halfW,
            halfH,
            field,
            probeTouches,
          );
          if (Math.abs(slid.x - curX) > 1e-4) {
            curX = Math.max(minMapX, Math.min(maxMapX, slid.x));
            cornerSlid = true;
          }
        }
      }
    }

    const nextAnchor = resolveSafeLogicalAnchor(
      project,
      map,
      curX,
      curY,
      anchorX,
      anchorY,
      obstacles,
      passThroughEnemies,
    );
    anchorX = nextAnchor.x;
    anchorY = nextAnchor.y;
  }

  return {
    x: curX,
    y: curY,
    anchorX,
    anchorY,
    blockedX: anyBlockedX,
    blockedY: anyBlockedY,
    cornerSlid,
    touchedObstacleIds: [...touchedIds],
    ...(triggeredLedge ? { triggeredLedge } : {}),
  };
}

function findCornerSlideSign(
  x: number,
  y: number,
  forwardSign: number,
  axis: "x" | "y",
  halfW: number,
  halfH: number,
  field: LocalCollisionField,
  minMapX: number,
  maxMapX: number,
  minMapY: number,
  maxMapY: number,
): -1 | 0 | 1 {
  const forwardProbe = 0.14 * forwardSign;
  const dummy = new Set<string>();
  for (const offset of [0.10, 0.20, 0.30, SUBTILE_CORNER_SLIDE_RANGE]) {
    let minusOpen = false;
    let plusOpen = false;

    if (axis === "x") {
      const tx = Math.max(minMapX, Math.min(maxMapX, x + forwardProbe));
      const ym = Math.max(minMapY, Math.min(maxMapY, y - offset));
      const yp = Math.max(minMapY, Math.min(maxMapY, y + offset));
      const rm = resolveFootAgainstField(tx, ym, halfW, halfH, field, dummy);
      const rp = resolveFootAgainstField(tx, yp, halfW, halfH, field, dummy);
      minusOpen = Math.abs(rm.x - x) > Math.abs(forwardProbe) * 0.65;
      plusOpen = Math.abs(rp.x - x) > Math.abs(forwardProbe) * 0.65;
    } else {
      const ty = Math.max(minMapY, Math.min(maxMapY, y + forwardProbe));
      const xm = Math.max(minMapX, Math.min(maxMapX, x - offset));
      const xp = Math.max(minMapX, Math.min(maxMapX, x + offset));
      const rm = resolveFootAgainstField(xm, ty, halfW, halfH, field, dummy);
      const rp = resolveFootAgainstField(xp, ty, halfW, halfH, field, dummy);
      minusOpen = Math.abs(rm.y - y) > Math.abs(forwardProbe) * 0.65;
      plusOpen = Math.abs(rp.y - y) > Math.abs(forwardProbe) * 0.65;
    }

    if (minusOpen && !plusOpen) return -1;
    if (plusOpen && !minusOpen) return 1;
    if (minusOpen && plusOpen) {
      // 양쪽 다 열려 있으면(예: 중앙 작은 기둥 정면 충돌) 타일 격자 중심선에서 이미 치우친 쪽으로 비켜간다.
      const frac = axis === "x" ? y - Math.round(y) : x - Math.round(x);
      return frac < 0 ? -1 : 1;
    }
  }
  return 0;
}

/**
 * 구르기 무적 창이 끝난 순간 적 몸통과 겹쳐 있으면 가장 가까운 안전한 위치로 부드럽게 밀어내
 * 플레이어와 적이 한 칸 안에 영구 중첩되지 않게 보장한다.
 */
export function depenetrateFromEnemiesAfterRoll(
  project: Project,
  map: GameMap,
  x: number,
  y: number,
  anchorX: number,
  anchorY: number,
  obstacles: readonly SubtileDynamicObstacle[],
  footprint?: CharacterFootprint,
  passRows?: number,
): { readonly x: number; readonly y: number; readonly anchorX: number; readonly anchorY: number } {
  const { halfW, halfH } = footHalfExtents(footprint, passRows);
  const field = buildLocalCollisionField(project, map, anchorX, anchorY, obstacles, false);
  const touched = new Set<string>();
  const res = resolveFootAgainstField(x, y, halfW, halfH, field, touched);
  const minMapX = -0.5 + halfW;
  const maxMapX = Math.max(minMapX, map.width - 0.5 - halfW);
  const minMapY = -0.5 + halfH;
  const maxMapY = Math.max(minMapY, map.height - 0.5 - halfH);
  const nx = Math.max(minMapX, Math.min(maxMapX, res.x));
  const ny = Math.max(minMapY, Math.min(maxMapY, res.y));
  const nextAnchor = resolveSafeLogicalAnchor(project, map, nx, ny, anchorX, anchorY, obstacles, false);
  return { x: nx, y: ny, anchorX: nextAnchor.x, anchorY: nextAnchor.y };
}

/**
 * 서브타일 자유 위치 `(fx, fy)` 에서 확인(Z) 버튼을 눌렀을 때 전방 광선/탐색 상자(`폭 ±0.44, 깊이 1.08`)에 걸리는
 * 정면 조사 후보 칸들을 시선 중심선 정렬 순으로 돌려준다.
 *
 * 덕분에 상자·NPC·비석·화톳불 앞에서 반 칸(`±7px`) 어긋나 서 있어도 헛스윙 없이 정확히 대상을 조사한다!
 */
export function subtileActionCandidateCells(
  fx: number,
  fy: number,
  facing: Dir,
  footprint?: CharacterFootprint,
): { readonly x: number; readonly y: number }[] {
  const d = dirUnit(facing);
  const body = footprintBounds(Math.round(fx), Math.round(fy), footprint ?? { width: 1, height: 1 });
  const reachForward = d.x !== 0
    ? (footprint?.width ?? 1) * 0.5 + 0.54
    : (footprint?.height ?? 1) * 0.5 + 0.54;

  // 전방 레이 샘플 지점(가까운 정면 0.62칸, 표준 정면 1.0칸) × 좌우 오프셋(0, -0.42, +0.42)
  const lateralOffsets = [0, -0.42, 0.42];
  const depthOffsets = [0.62, Math.max(0.95, reachForward)];
  const scored = new Map<string, { x: number; y: number; score: number }>();

  for (const depth of depthOffsets) {
    for (const lat of lateralOffsets) {
      const px = fx + d.x * depth + (-d.y) * lat;
      const py = fy + d.y * depth + d.x * lat;
      const cx = Math.round(px);
      const cy = Math.round(py);
      // 자기 몸통 내부 칸은 정면 후보에서 제외(발밑 조사는 별도 후순위로 돈다).
      if (cx >= body.left && cx <= body.right && cy >= body.top && cy <= body.bottom) {
        // 단, 플레이어가 칸 가장자리(예: fy=4.62 에서 북쪽 칸 4 를 바라봄)에 서서 Math.round(fy)=5 인 경우는 허용됨.
        const forwardDot = (cx - fx) * d.x + (cy - fy) * d.y;
        if (forwardDot < 0.32) continue;
      }
      const forwardDist = (cx - fx) * d.x + (cy - fy) * d.y;
      if (forwardDist < 0.25 || forwardDist > reachForward + 0.65) continue;
      const lateralDist = Math.abs((cx - fx) * (-d.y) + (cy - fy) * d.x);
      if (lateralDist > 0.88) continue;
      const score = lateralDist * 2.2 + Math.abs(forwardDist - 0.92);
      const key = `${cx},${cy}`;
      const prev = scored.get(key);
      if (!prev || score < prev.score) {
        scored.set(key, { x: cx, y: cy, score });
      }
    }
  }

  return [...scored.values()]
    .sort((a, b) => a.score - b.score)
    .map(({ x, y }) => ({ x, y }));
}
