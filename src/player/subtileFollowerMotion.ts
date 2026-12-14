import { stepSubtileMovement, type SubtileDynamicObstacle } from "@/battle/action/subtilePhysics";
import { characterSpriteX, characterSpriteY, updateCharacterDepth, type CharacterSprite } from "@/player/characterDepth";
import { applyFollowerLocomotion, resetFollowerLocomotion } from "@/player/characterLocomotion";
import { ensureCharacterRunSheet, runSheetFrameIndex } from "@/player/characterRunSheet";
import { charsetIdleFrameIndex, charsetWalkFrameIndex } from "@/player/charsetMotion";
import { isCutsceneInputLocked } from "@/player/cutsceneControl";
import type { Dir } from "@/player/input";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { readSceneSubtilePosition } from "@/player/subtileState";
import { resolveMapMovementMode } from "@/project/movementMode";
import { reliefClimbAt } from "@/project/relief/walk";
import { runtimeEventViewsForMap } from "@/project/runtimeEventState";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import type { Project } from "@/project/types";
import { boardedVehicleId } from "@/project/vehicles";

const RIBBON_SAMPLE_DIST_TILES = 0.08;
const MAX_RIBBON_POINTS = 240;
const PRIMARY_DESIRED_GAP_TILES = 1.34;
const CHAIN_DESIRED_GAP_TILES = 1.22;
const CHASE_START_MARGIN_TILES = 0.18;
const PERSONAL_SPACE_MIN_TILES = 0.88;
const WALK_STRIDE_TILES = 0.30;
const RUN_STRIDE_TILES = 0.36;
const WALK_PATTERN_CYCLE = [0, 1, 2, 1] as const;

export interface SubtileFollowerRenderEntry {
  readonly key: string;
  readonly actorId?: string;
  readonly sprite: CharacterSprite & {
    x: number;
    y: number;
    depth: number;
    visible: boolean;
    texture?: { key?: string };
    setPosition(x: number, y: number): unknown;
    setTexture?(key: string, frame?: string | number): unknown;
    setFrame(frame: string | number): unknown;
    setDepth(depth: number): unknown;
    setVisible(v: boolean): unknown;
  };
  readonly texture: string;
  readonly baseFrame: number;
  readonly isCharset: boolean;
  readonly isMonster: boolean;
  direction: Dir;
  slot: { readonly x: number; readonly y: number };
  onSyncBack(nextDirection: Dir, nextSlot: { readonly x: number; readonly y: number }): void;
}

interface CompanionUnitState {
  x: number;
  y: number;
  anchorX: number;
  anchorY: number;
  vx: number;
  vy: number;
  chasing: boolean;
  facing: Dir;
  facingHoldMs: number;
  gazeHoldMs: number;
  idleHoldMs: number;
  stalledMs: number;
  strideTiles: number;
}

interface SceneSubtileFollowerState {
  mapId: string;
  lastHeroX: number;
  lastHeroY: number;
  heroSpeed: number;
  ribbon: { x: number; y: number }[];
  units: Map<string, CompanionUnitState>;
}

const sceneStates = new WeakMap<object, SceneSubtileFollowerState>();

function getOrCreateSceneState(scene: PlaySceneContext, heroX: number, heroY: number): SceneSubtileFollowerState {
  let st = sceneStates.get(scene);
  if (!st || st.mapId !== scene.map.id || Math.hypot(heroX - st.lastHeroX, heroY - st.lastHeroY) > 4.0) {
    st = {
      mapId: scene.map.id,
      lastHeroX: heroX,
      lastHeroY: heroY,
      heroSpeed: 0,
      ribbon: [{ x: heroX, y: heroY }],
      units: new Map(),
    };
    sceneStates.set(scene, st);
  }
  return st;
}

function sampleRibbonBack(ribbon: readonly { x: number; y: number }[], targetArc: number): { x: number; y: number } {
  if (ribbon.length === 0) return { x: 0, y: 0 };
  let acc = 0;
  for (let i = 0; i < ribbon.length - 1; i += 1) {
    const a = ribbon[i]!;
    const b = ribbon[i + 1]!;
    const seg = Math.hypot(b.x - a.x, b.y - a.y);
    if (acc + seg >= targetArc && seg > 1e-5) {
      const t = (targetArc - acc) / seg;
      return {
        x: a.x + (b.x - a.x) * t,
        y: a.y + (b.y - a.y) * t,
      };
    }
    acc += seg;
  }
  return ribbon[ribbon.length - 1]!;
}

/**
 * 주인공이 실제로 밟고 지나간 무충돌 곡선 리본 위로 현재 동료 좌표를 투영하여
 * 모퉁이·기둥·3D 계단(map.relief)에서 절벽 가로지르기 없이 앞쪽 0.56칸 당근점(carrot)을 따라가게 조향한다.
 */
function steerCarrotOnRibbon(
  ribbon: readonly { x: number; y: number }[],
  goalArc: number,
  ux: number,
  uy: number,
): { readonly carrot: { x: number; y: number }; readonly goal: { x: number; y: number }; readonly arcHere: number } {
  const goal = sampleRibbonBack(ribbon, goalArc);
  if (ribbon.length < 2) return { carrot: goal, goal, arcHere: goalArc };

  let acc = 0;
  let bestDistSq = Infinity;
  let bestArc = goalArc;
  const searchMinArc = goalArc * 0.55;

  for (let i = 0; i < ribbon.length - 1; i += 1) {
    const a = ribbon[i]!;
    const b = ribbon[i + 1]!;
    const abx = b.x - a.x;
    const aby = b.y - a.y;
    const segLenSq = abx * abx + aby * aby;
    const segLen = Math.sqrt(segLenSq);
    if (segLen > 1e-5 && acc + segLen >= searchMinArc) {
      const t = Math.max(0, Math.min(1, ((ux - a.x) * abx + (uy - a.y) * aby) / segLenSq));
      const arcAt = acc + t * segLen;
      if (arcAt >= searchMinArc) {
        const px = a.x + abx * t;
        const py = a.y + aby * t;
        const dSq = (ux - px) * (ux - px) + (uy - py) * (uy - py);
        if (dSq < bestDistSq) {
          bestDistSq = dSq;
          bestArc = arcAt;
        }
      }
    }
    acc += segLen;
  }

  const distOffRibbon = Math.sqrt(bestDistSq);
  if (distOffRibbon <= 1.35 && bestArc > goalArc + 0.30) {
    const carrotArc = Math.max(goalArc, bestArc - 0.56);
    return {
      carrot: sampleRibbonBack(ribbon, carrotArc),
      goal,
      arcHere: bestArc,
    };
  }
  return { carrot: goal, goal, arcHere: Math.max(goalArc, bestArc) };
}

/**
 * 3/4 탑뷰 4방향 도트 규약: 45° 대각선 이동 시 정면/후면 응시 채 옆으로 미끄러지는 게걸음을 막기 위해
 * 좌/우 측면 프로필을 우선 채택하고, 수직 비중이 뚜렷할 때(ay > ax * 1.35)만 상/하로 전환한다.
 */
function chooseFollowerFacingDir(dx: number, dy: number, current: Dir): Dir {
  const ax = Math.abs(dx);
  const ay = Math.abs(dy);
  if (ax < 1e-4 && ay < 1e-4) return current;
  const currentIsHoriz = current === "left" || current === "right";
  if (currentIsHoriz) {
    if (ay > ax * 1.35) return dy < 0 ? "up" : "down";
    if (ax > 1e-4) return dx < 0 ? "left" : "right";
    return dy < 0 ? "up" : "down";
  }
  if (ax >= ay * 0.76) return dx < 0 ? "left" : "right";
  if (ay > 1e-4) return dy < 0 ? "up" : "down";
  return dx < 0 ? "left" : "right";
}

function collectMapObstaclesForFollower(scene: PlaySceneContext, project: Project): SubtileDynamicObstacle[] {
  const obstacles: SubtileDynamicObstacle[] = [];
  const actionEnemies = scene.actionCombatState?.enemies;
  for (const view of runtimeEventViewsForMap(project, scene.map, scene.session, scene.eventPositions)) {
    const id = view.event.id;
    const isActionEnemy = Boolean(
      (actionEnemies?.has(id) && !(actionEnemies.get(id)?.dying) && (actionEnemies.get(id)?.hp ?? 0) > 0)
      || (view.page?.actionEnemy !== undefined && !view.transparent),
    );
    const blocksPassage = view.priority === "same" && view.overlapForbidden;
    if (!blocksPassage && !isActionEnemy) continue;
    obstacles.push({
      id,
      passRect: view.passRect,
      isActionEnemy,
      exactPos: { x: view.x, y: view.y },
    });
  }
  return obstacles;
}

/** 액션 전투 동료 AI(`actionAllies.ts`)가 실제 필드에 서 있는 동료의 실시간 논리 칸을 조회한다. */
export function readSubtileFollowerLogicalTile(
  scene: PlaySceneContext,
  actorId: string,
): { readonly x: number; readonly y: number } | null {
  const st = sceneStates.get(scene);
  if (!st || st.mapId !== scene.map?.id) return null;
  const unit = st.units.get(`follower:actor:${actorId}`);
  if (!unit) return null;
  return { x: unit.anchorX, y: unit.anchorY };
}

/**
 * `syncFollowerSprites` 가 이벤트·피격(`refreshRuntimeSurfaces`)으로 중간 호출될 때
 * 서브타일 동료가 옛 정수 궤적 칸으로 1프레임 순간이동(깜빡임)하지 않도록 현재 연속 타일 좌표를 돌려준다.
 */
export function readSubtileFollowerWorldTile(
  scene: PlaySceneContext,
  key: string,
): { readonly x: number; readonly y: number; readonly facing: Dir } | null {
  const st = sceneStates.get(scene);
  if (!st || st.mapId !== scene.map?.id) return null;
  const unit = st.units.get(key);
  if (!unit) return null;
  return { x: unit.x, y: unit.y, facing: unit.facing };
}

/** 맵 전환·강제 스냅(`options.snap === true`) 시 연속 리본 추종 상태를 즉시 초기화한다. */
export function clearSubtileFollowerState(scene: PlaySceneContext): void {
  sceneStates.delete(scene);
}

/** 액션 전투 동료가 적을 타격했을 때 해당 적 쪽으로 시선을 즉시 돌린다. */
export function notifySubtileFollowerStrike(
  scene: PlaySceneContext,
  actorId: string,
  targetX: number,
  targetY: number,
): void {
  const st = sceneStates.get(scene);
  if (!st || st.mapId !== scene.map?.id) return;
  const unit = st.units.get(`follower:actor:${actorId}`);
  if (!unit) return;
  const dx = targetX - unit.x;
  const dy = targetY - unit.y;
  if (Math.hypot(dx, dy) > 0.05) {
    unit.facing = chooseFollowerFacingDir(dx, dy, unit.facing);
    unit.facingHoldMs = 260;
    unit.gazeHoldMs = 340;
  }
}

/**
 * 서브타일("pixel") 이동 맵에서 동료의 연속 리본 당근 추종·속도 피드포워드·개인 간격 양보·지면 동기 보폭을 구동한다.
 * 고전 격자("grid") 맵이나 컷신 대열("scenesOnly" / "abreast") 중에는 `false` 를 반환해 기존 격자 팔로워 엔진을 그대로 유지한다.
 */
export function updateSubtileFollowerMotion(
  scene: PlaySceneContext,
  deltaMs: number,
  entries: readonly SubtileFollowerRenderEntry[],
  storySceneActive: boolean,
): boolean {
  if (!scene.map || entries.length === 0) return false;
  const project = store.getCurrent();
  if (boardedVehicleId(scene.session)) return false;
  if (resolveMapMovementMode(project, scene.map, scene.session) !== "pixel") {
    sceneStates.delete(scene);
    return false;
  }
  const companions = project.system.companions;
  if (storySceneActive || isCutsceneInputLocked(scene.session)) {
    if (companions?.display === "scenesOnly" || companions?.sceneFormation === "abreast") {
      return false;
    }
  }

  const subHero = readSceneSubtilePosition(scene);
  const tileSize = mapTileSize(scene.map);
  if (!(tileSize > 0)) return false;
  const heroX = subHero ? subHero.x : (scene.player ? scene.player.x / tileSize - 0.5 : scene.tileX);
  const heroY = subHero ? subHero.y : (scene.player ? scene.player.y / tileSize - 1 : scene.tileY);

  const dtClampedMs = Math.min(50, Math.max(1, deltaMs));
  const dtSec = dtClampedMs / 1000;

  const st = getOrCreateSceneState(scene, heroX, heroY);
  const heroStepDist = Math.hypot(heroX - st.lastHeroX, heroY - st.lastHeroY);
  const instHeroSpeed = heroStepDist < 3.5 ? heroStepDist / dtSec : 0;
  const heroAlpha = 1 - Math.exp(-dtClampedMs / 45);
  st.heroSpeed += (instHeroSpeed - st.heroSpeed) * heroAlpha;
  if (st.heroSpeed < 0.08 && !scene.moving) st.heroSpeed = 0;
  st.lastHeroX = heroX;
  st.lastHeroY = heroY;

  const head = st.ribbon[0]!;
  if (Math.hypot(heroX - head.x, heroY - head.y) >= RIBBON_SAMPLE_DIST_TILES) {
    st.ribbon.unshift({ x: heroX, y: heroY });
    if (st.ribbon.length > MAX_RIBBON_POINTS) st.ribbon.length = MAX_RIBBON_POINTS;
  }

  const obstacles = scene.running ? [] : collectMapObstaclesForFollower(scene, project);
  const seenKeys = new Set<string>();

  let leaderPos = { x: heroX, y: heroY };
  let cumulativeArc = 0;

  for (let idx = 0; idx < entries.length; idx += 1) {
    const entry = entries[idx]!;
    seenKeys.add(entry.key);
    const desiredGap = idx === 0 ? PRIMARY_DESIRED_GAP_TILES : CHAIN_DESIRED_GAP_TILES;
    const chaseStartGap = desiredGap + CHASE_START_MARGIN_TILES;
    cumulativeArc += desiredGap;

    let unit = st.units.get(entry.key);
    if (!unit) {
      const initX = Number.isFinite(entry.sprite.x) ? entry.sprite.x / tileSize - 0.5 : entry.slot.x;
      const initY = Number.isFinite(entry.sprite.y) ? entry.sprite.y / tileSize - 1 : entry.slot.y;
      const spriteNear = Math.hypot(initX - leaderPos.x, initY - leaderPos.y) <= 3.6;
      const slotNear = Math.hypot(entry.slot.x - leaderPos.x, entry.slot.y - leaderPos.y) <= 3.6;
      const sx = spriteNear ? initX : slotNear ? entry.slot.x : leaderPos.x;
      const sy = spriteNear ? initY : slotNear ? entry.slot.y : leaderPos.y;
      unit = {
        x: sx,
        y: sy,
        anchorX: Math.max(0, Math.min(scene.map.width - 1, Math.round(sx))),
        anchorY: Math.max(0, Math.min(scene.map.height - 1, Math.round(sy))),
        vx: 0,
        vy: 0,
        chasing: false,
        facing: entry.direction,
        facingHoldMs: 0,
        gazeHoldMs: 0,
        idleHoldMs: 0,
        stalledMs: 0,
        strideTiles: 0,
      };
      // 주인공과 겹친 초기 스폰/워프 직후라면 주인공 시선 반대쪽 1.3칸으로 무충돌 분리 배치한다.
      if (Math.hypot(unit.x - leaderPos.x, unit.y - leaderPos.y) < 0.35) {
        const back =
          scene.facing === "up"
            ? { dx: 0, dy: desiredGap }
            : scene.facing === "down"
              ? { dx: 0, dy: -desiredGap }
              : scene.facing === "left"
                ? { dx: desiredGap, dy: 0 }
                : { dx: -desiredGap, dy: 0 };
        const stepped = stepSubtileMovement({
          project,
          map: scene.map,
          x: unit.x,
          y: unit.y,
          anchorX: unit.anchorX,
          anchorY: unit.anchorY,
          moveDx: back.dx,
          moveDy: back.dy,
          obstacles,
          passThroughEnemies: true,
          allowCornerSlide: true,
        });
        unit.x = stepped.x;
        unit.y = stepped.y;
        unit.anchorX = stepped.anchorX;
        unit.anchorY = stepped.anchorY;
        if (st.ribbon.length === 1) {
          st.ribbon.push({ x: unit.x, y: unit.y });
        }
      }
      st.units.set(entry.key, unit);
    }

    unit.facingHoldMs = Math.max(0, unit.facingHoldMs - dtClampedMs);
    unit.gazeHoldMs = Math.max(0, unit.gazeHoldMs - dtClampedMs);

    const toLeaderX = leaderPos.x - unit.x;
    const toLeaderY = leaderPos.y - unit.y;
    const distToLeader = Math.hypot(toLeaderX, toLeaderY);

    const { carrot, goal, arcHere } = steerCarrotOnRibbon(st.ribbon, cumulativeArc, unit.x, unit.y);
    const distToGoal = Math.hypot(goal.x - unit.x, goal.y - unit.y);

    if (!unit.chasing) {
      if (distToLeader > chaseStartGap || (st.heroSpeed > 0.6 && distToLeader > desiredGap + 0.06)) {
        unit.chasing = true;
      }
    } else if (distToLeader <= desiredGap + 0.03 || (distToGoal < 0.07 && st.heroSpeed < 0.25)) {
      unit.chasing = false;
    }

    let desiredVx = 0;
    let desiredVy = 0;

    if (!scene.running) {
      if (unit.chasing && distToLeader > desiredGap * 0.85) {
        let dirX = carrot.x - unit.x;
        let dirY = carrot.y - unit.y;
        const alongTrail = arcHere > cumulativeArc + 0.30;
        // 주인공이 급회전해 옛 리본 끝점이 오히려 주인공 반대편에 놓였을 때만 리더 직후방으로 부드럽게 재조향한다.
        if (!alongTrail && (dirX * toLeaderX + dirY * toLeaderY <= 0.01 || Math.hypot(dirX, dirY) < 0.05)) {
          const invL = 1 / Math.max(1e-4, distToLeader);
          const goalX = leaderPos.x - toLeaderX * invL * desiredGap;
          const goalY = leaderPos.y - toLeaderY * invL * desiredGap;
          dirX = goalX - unit.x;
          dirY = goalY - unit.y;
        }
        const dirLen = Math.hypot(dirX, dirY);
        if (dirLen > 0.025) {
          const arcExcess = Math.max(distToLeader - desiredGap, arcHere - cumulativeArc);
          const maxSpeed = scene.dashing || arcExcess > 1.25 ? 11.2 : 7.8;
          const targetSpeed =
            st.heroSpeed > 0.35
              ? Math.min(maxSpeed, Math.max(1.8, st.heroSpeed * 0.98 + arcExcess * 5.8))
              : Math.min(maxSpeed, Math.max(1.4, Math.min(distToGoal, Math.max(0.12, arcExcess)) * 8.2));
          desiredVx = (dirX / dirLen) * targetSpeed;
          desiredVy = (dirY / dirLen) * targetSpeed;
        }
      } else if (distToLeader < PERSONAL_SPACE_MIN_TILES) {
        // 주인공이 동료 쪽으로 다가서면 몸이 겹치지 않도록 비스듬히 반 걸음 양보한다(절벽·벽 충돌 완벽 준수).
        unit.chasing = false;
        let awayX = -toLeaderX;
        let awayY = -toLeaderY;
        if (Math.hypot(awayX, awayY) < 0.04) {
          awayX = scene.facing === "left" ? -1 : scene.facing === "right" ? 1 : 0.45;
          awayY = scene.facing === "up" ? -1 : scene.facing === "down" ? 1 : 0.45;
        } else {
          awayX += -toLeaderY * 0.34;
          awayY += toLeaderX * 0.34;
        }
        const awayLen = Math.hypot(awayX, awayY);
        const yieldSpeed = Math.min(4.8, Math.max(1.2, (PERSONAL_SPACE_MIN_TILES + 0.08 - distToLeader) * 8.2));
        desiredVx = (awayX / awayLen) * yieldSpeed;
        desiredVy = (awayY / awayLen) * yieldSpeed;
      }
    }

    const smoothTauMs = desiredVx === 0 && desiredVy === 0 ? 28 : 42;
    const alpha = 1 - Math.exp(-dtClampedMs / smoothTauMs);
    unit.vx += (desiredVx - unit.vx) * alpha;
    unit.vy += (desiredVy - unit.vy) * alpha;
    if (Math.hypot(unit.vx, unit.vy) < 0.16 && desiredVx === 0 && desiredVy === 0) {
      unit.vx = 0;
      unit.vy = 0;
    }

    const prevX = unit.x;
    const prevY = unit.y;
    if (Math.abs(unit.vx) > 1e-4 || Math.abs(unit.vy) > 1e-4) {
      const res = stepSubtileMovement({
        project,
        map: scene.map,
        x: unit.x,
        y: unit.y,
        anchorX: unit.anchorX,
        anchorY: unit.anchorY,
        moveDx: unit.vx * dtSec,
        moveDy: unit.vy * dtSec,
        obstacles,
        passThroughEnemies: true,
        allowCornerSlide: true,
      });
      unit.x = res.x;
      unit.y = res.y;
      unit.anchorX = res.anchorX;
      unit.anchorY = res.anchorY;
    }

    const movedTiles = Math.hypot(unit.x - prevX, unit.y - prevY);
    const desiredSpeed = Math.hypot(desiredVx, desiredVy);
    if (!scene.running && desiredSpeed > 2.0 && movedTiles < 0.004 && distToLeader > 2.4) {
      unit.stalledMs += dtClampedMs;
    } else {
      unit.stalledMs = Math.max(0, unit.stalledMs - dtClampedMs * 2);
    }

    // 극단적 장애물 끼임(>780ms 정체) 또는 원거리 이탈(>6.8칸) 시 주인공 리본 뒤 안전 지점으로 즉시 합류 복구
    if (!scene.running && (unit.stalledMs > 780 || distToLeader > 6.8)) {
      unit.x = goal.x;
      unit.y = goal.y;
      unit.anchorX = Math.max(0, Math.min(scene.map.width - 1, Math.round(goal.x)));
      unit.anchorY = Math.max(0, Math.min(scene.map.height - 1, Math.round(goal.y)));
      unit.vx = 0;
      unit.vy = 0;
      unit.stalledMs = 0;
    }

    const realSpeed = movedTiles / Math.max(1e-4, dtSec);
    const isMoving = realSpeed > 0.32;

    if (isMoving) {
      unit.idleHoldMs = 0;
      const nextDir = chooseFollowerFacingDir(unit.x - prevX, unit.y - prevY, unit.facing);
      if (
        Math.abs(unit.x - prevX) < 0.04
        && (reliefClimbAt(scene.map.relief, unit.anchorX, unit.anchorY)
          || reliefClimbAt(scene.map.relief, unit.anchorX, unit.anchorY + Math.sign(unit.y - prevY)))
      ) {
        unit.facing = "up";
      } else if (nextDir !== unit.facing && unit.facingHoldMs <= 0) {
        unit.facing = nextDir;
        unit.facingHoldMs = 75;
      }
      unit.gazeHoldMs = 160;
    } else {
      unit.idleHoldMs += dtClampedMs;
      if (distToLeader > 0.35 && unit.gazeHoldMs <= 0) {
        const gazeDir = chooseFollowerFacingDir(toLeaderX, toLeaderY, unit.facing);
        if (gazeDir !== unit.facing) {
          unit.facing = gazeDir;
          unit.gazeHoldMs = 200;
        }
      }
    }

    entry.sprite.setVisible(true);
    entry.sprite.setPosition(characterSpriteX(unit.x, tileSize), characterSpriteY(unit.y, tileSize));
    updateCharacterDepth(entry.sprite, "same");
    if (entry.isMonster && scene.player && typeof scene.player.depth === "number" && entry.sprite.depth >= scene.player.depth) {
      entry.sprite.setDepth(scene.player.depth - 0.5);
    }

    if (entry.isCharset) {
      if (isMoving) {
        unit.strideTiles += movedTiles;
        const useRunSheet = realSpeed > 8.1 && !entry.isMonster;
        const runKey = useRunSheet ? ensureCharacterRunSheet(scene, entry.texture, entry.baseFrame, true) : undefined;
        if (runKey && typeof entry.sprite.setTexture === "function") {
          if (entry.sprite.texture?.key !== runKey) entry.sprite.setTexture(runKey);
          const runStep = Math.floor(unit.strideTiles / RUN_STRIDE_TILES);
          entry.sprite.setFrame(runSheetFrameIndex(unit.facing, runStep));
        } else {
          if (typeof entry.sprite.setTexture === "function" && entry.sprite.texture?.key && entry.sprite.texture.key !== entry.texture) {
            entry.sprite.setTexture(entry.texture);
          }
          const stepIdx = WALK_PATTERN_CYCLE[Math.floor(unit.strideTiles / WALK_STRIDE_TILES) % WALK_PATTERN_CYCLE.length]!;
          entry.sprite.setFrame(charsetWalkFrameIndex(entry.baseFrame, unit.facing, stepIdx));
        }
        applyFollowerLocomotion(entry.sprite);
      } else {
        if (unit.idleHoldMs > 160) {
          unit.strideTiles = 0;
        }
        if (typeof entry.sprite.setTexture === "function" && entry.sprite.texture?.key && entry.sprite.texture.key !== entry.texture) {
          entry.sprite.setTexture(entry.texture);
        }
        entry.sprite.setFrame(charsetIdleFrameIndex(entry.baseFrame, unit.facing));
        resetFollowerLocomotion(entry.sprite);
      }
    }

    entry.onSyncBack(unit.facing, { x: unit.anchorX, y: unit.anchorY });
    leaderPos = { x: unit.x, y: unit.y };
  }

  for (const key of [...st.units.keys()]) {
    if (!seenKeys.has(key)) st.units.delete(key);
  }
  return true;
}
