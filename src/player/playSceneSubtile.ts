import {
  advanceSubtileRollDisplacement,
  depenetrateFromEnemiesAfterRoll,
  normalizeSubtileInputVector,
  stepSubtileMovement,
  type SubtileDynamicObstacle,
} from "@/battle/action/subtilePhysics";
import { tilesetTextureKey } from "@/editor/tilesetImage";
import { characterSpriteY, footprintSpriteX, updateCharacterDepth } from "@/player/characterDepth";
import { furniturePushFrames } from "@/player/furniturePushAnimation";
import { facingForStep, type Dir, type InputState } from "@/player/input";
import {
  canAimDuringActionStartup,
  canRollCancelActionCommitment,
  isActionPlayerMovementLocked,
} from "@/player/playSceneActionCombat";
import { doorWalkInActive, tryEnterDoor, updateDoorEntryGuard } from "@/player/playSceneDoorEntry";
import { syncFollowerSprites } from "@/player/playSceneFollowers";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { hasActivePlayerAutoPose, syncPlayerAutoPose } from "@/player/playerAutoPose";
import { getSessionPluginHost } from "@/player/plugins/pluginHost";
import { qaNoclipForScene } from "@/player/qaRuntimeControls";
import { subtileStateForScene } from "@/player/subtileState";
import { isPassable } from "@/project/collision";
import { firesOnPlayerCollision } from "@/project/eventTouchRules";
import { recordFollowerPlayerStep } from "@/project/followers";
import { resolveMapMovementMode } from "@/project/movementMode";
import { resolvePlayerBody, type PlayerBody } from "@/project/playerFootprint";
import { reliefClimbAt } from "@/project/relief/walk";
import { runtimeEventViewsForMap, type RuntimeEventView } from "@/project/runtimeEventState";
import { slideRuleAt } from "@/project/slideTiles";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import { ensureInferredMapTilesetCollisionShapes, type TileFrameRect } from "@/project/tilesetSubCollision";
import type { Project } from "@/project/types";
import { boardedVehicleId } from "@/project/vehicles";

const DASH_SPEED_FACTOR = 1.72;
const ACTION_JOG_FACTOR = 1.18;
const GUARD_STRAFE_FACTOR = 0.68;
const SUBTILE_WALK_STRIDE_TILES = 0.28;
const SUBTILE_STRAFE_STRIDE_TILES = 0.23;
const TOUCH_EVENT_REFIRE_MS = 380;
const PUSH_CRATE_HOLD_MS = 95;

export interface SubtileTickCallbacks {
  readonly logicTickMs: number;
  onLogicalTileEntered(scene: PlaySceneContext, fromX: number, fromY: number, toX: number, toY: number): void;
  tryStartLedgeHop(scene: PlaySceneContext, body: PlayerBody, dx: number, dy: number): boolean;
  tryStartFurniturePush(scene: PlaySceneContext, event: RuntimeEventView): boolean;
  onTouchBlockingEvent(scene: PlaySceneContext, event: RuntimeEventView): void;
}

interface PhaserTextureLike {
  readonly source?: readonly { readonly image?: CanvasImageSource | null }[];
  get?(name: string | number): {
    readonly name?: string | number;
    readonly cutX?: number;
    readonly cutY?: number;
    readonly cutWidth?: number;
    readonly cutHeight?: number;
    readonly source?: { readonly image?: CanvasImageSource | null };
  } | undefined;
}

function syncSceneTilesetSubCollision(scene: PlaySceneContext, project: Project): void {
  try {
    const tileset = project.tilesets[scene.map.tilesetId];
    if (!tileset) return;
    const sceneWithResolver = scene as unknown as {
      resolveTilesetTexture?: (t: typeof tileset) => string;
      textures?: { exists?(k: string): boolean; get?(k: string): PhaserTextureLike };
    };
    const textureKey =
      typeof sceneWithResolver.resolveTilesetTexture === "function"
        ? sceneWithResolver.resolveTilesetTexture(tileset)
        : tilesetTextureKey(tileset);
    if (!textureKey) return;
    const texMgr = sceneWithResolver.textures;
    if (!texMgr || (typeof texMgr.exists === "function" && !texMgr.exists(textureKey))) return;
    const tex = texMgr.get?.(textureKey);
    if (!tex) return;
    const defaultSourceImage = tex.source?.[0]?.image ?? null;
    ensureInferredMapTilesetCollisionShapes(tileset, scene.map, defaultSourceImage, textureKey, (tile): TileFrameRect | null => {
      const f = tex.get?.(tile);
      if (!f || f.name === "__BASE" || typeof f.cutX !== "number" || typeof f.cutY !== "number") return null;
      return {
        x: f.cutX,
        y: f.cutY,
        width: f.cutWidth ?? tileset.tileSize,
        height: f.cutHeight ?? tileset.tileSize,
        sourceImage: f.source?.image ?? defaultSourceImage,
      };
    });
  } catch {
    // 텍스처 지연 로드·커스텀 스텁 환경에서도 게임 루프는 절대 중단되지 않는다.
  }
}

function collectDynamicObstacles(
  scene: PlaySceneContext,
  project: Project,
): { readonly obstacles: SubtileDynamicObstacle[]; readonly viewById: Map<string, RuntimeEventView> } {
  const obstacles: SubtileDynamicObstacle[] = [];
  const viewById = new Map<string, RuntimeEventView>();
  const actionEnemies = scene.actionCombatState?.enemies;

  for (const view of runtimeEventViewsForMap(project, scene.map, scene.session, scene.eventPositions)) {
    const id = view.event.id;
    const isActionEnemy = Boolean(
      (actionEnemies?.has(id) && !(actionEnemies.get(id)?.dying) && (actionEnemies.get(id)?.hp ?? 0) > 0)
      || (view.page?.actionEnemy !== undefined && !view.transparent),
    );
    const blocksPassage = view.priority === "same" && view.overlapForbidden;
    // 지나갈 수 없는 문·계단 칸 위의 playerTouch/touch 이벤트(below 포함)도 부딪힘 접촉 대상으로 포함한다.
    const impassableTouchDoor = firesOnPlayerCollision(view.trigger.kind) && !isPassable(project, scene.map, view.x, view.y);
    if (!blocksPassage && !isActionEnemy && !impassableTouchDoor) continue;

    let exactPos: { readonly x: number; readonly y: number } | undefined;
    const mover = scene.autonomousNPCs?.get(id);
    if (mover?.activeMove) {
      const p = Math.min(1, mover.activeMove.elapsedMs / Math.max(1, mover.moveDurationMs));
      exactPos = {
        x: mover.activeMove.fromX + (mover.activeMove.toX - mover.activeMove.fromX) * p,
        y: mover.activeMove.fromY + (mover.activeMove.toY - mover.activeMove.fromY) * p,
      };
    } else {
      exactPos = { x: view.x, y: view.y };
    }

    viewById.set(id, view);
    obstacles.push({
      id,
      passRect: view.passRect,
      isActionEnemy,
      exactPos,
      touchTrigger: firesOnPlayerCollision(view.trigger.kind),
    });
  }

  return { obstacles, viewById };
}

/**
 * 서브타일("pixel") 모드가 활성일 때 한 논리 틱(60Hz)의 연속 이동·모서리 활주·구르기·가드 게걸음을 수행한다.
 * 강제 이동 루트·점프·얼음 슬라이드·탈것·옆보기 맵에서는 `false` 를 반환해 기존 그리드 물리 엔진에 즉시 양보한다.
 */
export function tickPlayerSubtileMovement(
  scene: PlaySceneContext,
  input: InputState,
  cutsceneInputLocked: boolean,
  cb: SubtileTickCallbacks,
): boolean {
  const project = store.getCurrent();
  const st = subtileStateForScene(scene);

  const subtileEligible =
    resolveMapMovementMode(project, scene.map, scene.session) === "pixel"
    && !scene.playerRoute
    && !scene.playerHop
    && !scene.playerSlide
    && !doorWalkInActive(scene)
    && furniturePushFrames(scene) === undefined
    && !scene.session.horror?.hiding;

  if (!subtileEligible) {
    if (st.active) {
      st.active = false;
      st.freeWalking = false;
      st.roll.active = false;
    }
    return false;
  }

  syncSceneTilesetSubCollision(scene, project);

  // 맵 전환·순간이동·화톳불 부활 등으로 외부에서 scene.tileX/Y 가 바뀐 경우 즉시 재동기화한다.
  if (!st.active || st.mapId !== scene.map.id || st.anchorX !== scene.tileX || st.anchorY !== scene.tileY) {
    st.mapId = scene.map.id;
    st.x = scene.tileX;
    st.y = scene.tileY;
    st.anchorX = scene.tileX;
    st.anchorY = scene.tileY;
    st.active = true;
    st.roll.active = false;
    st.wasPassThroughEnemies = false;
    st.pushTargetEventId = "";
    st.pushHoldMs = 0;
  }

  const dtMs = cb.logicTickMs;
  for (const [evId, rem] of [...st.touchCooldowns.entries()]) {
    if (rem <= dtMs) st.touchCooldowns.delete(evId);
    else st.touchCooldowns.set(evId, rem - dtMs);
  }

  updateDoorEntryGuard(scene, input.x === 0 && input.y === 0);

  const fourWay = Boolean(project.system.actionCombat?.fourWayMovement);
  const normInput = cutsceneInputLocked ? { vx: 0, vy: 0 } : normalizeSubtileInputVector(input.x, input.y, fourWay);
  st.lastInputX = normInput.vx;
  st.lastInputY = normInput.vy;

  const dedicatedDodge = !cutsceneInputLocked && (scene.input_.consumeDedicatedDodgeEdge?.() ?? false);
  const body = resolvePlayerBody(project, scene.session);
  const { obstacles, viewById } = collectDynamicObstacles(scene, project);

  const actionState = scene.actionCombatState;
  const passThroughEnemies = (actionState?.dodgeIframesMs ?? 0) > 0;

  // 구르기 무적이 방금 끝난 프레임이면 적 몸통 겹침을 부드럽게 해소한다.
  if (st.wasPassThroughEnemies && !passThroughEnemies) {
    const depen = depenetrateFromEnemiesAfterRoll(
      project,
      scene.map,
      st.x,
      st.y,
      st.anchorX,
      st.anchorY,
      obstacles,
      body.footprint,
      body.passRows,
    );
    st.x = depen.x;
    st.y = depen.y;
    if (depen.anchorX !== st.anchorX || depen.anchorY !== st.anchorY) {
      const prevX = st.anchorX;
      const prevY = st.anchorY;
      st.anchorX = depen.anchorX;
      st.anchorY = depen.anchorY;
      cb.onLogicalTileEntered(scene, prevX, prevY, st.anchorX, st.anchorY);
    }
  }
  st.wasPassThroughEnemies = passThroughEnemies;

  let moveDx = 0;
  let moveDy = 0;
  let guardingActive = false;
  let pressedDir: Dir | null = !cutsceneInputLocked ? input.dir : null;

  if (st.roll.active) {
    const rollDisp = advanceSubtileRollDisplacement(st.roll, dtMs);
    moveDx = rollDisp.dx;
    moveDy = rollDisp.dy;
    scene.dashing = true;
    st.freeWalking = false;
  } else if (dedicatedDodge && actionState && canRollCancelActionCommitment(scene)) {
    const rollDir = input.dir ?? scene.facing;
    if (normInput.vx === 0 && normInput.vy === 0) {
      const d = rollDir === "left" ? { vx: -1, vy: 0 } : rollDir === "right" ? { vx: 1, vy: 0 } : rollDir === "up" ? { vx: 0, vy: -1 } : { vx: 0, vy: 1 };
      st.lastInputX = d.vx;
      st.lastInputY = d.vy;
    }
    scene.facing = rollDir;
    scene.dashing = true;
    scene.moving = true;
    st.freeWalking = false;
    // 실제 구르기 시작은 updatePlayerDodge 가 스태미나를 차감하며 triggerSceneSubtileDodgeRoll 을 호출한다.
    const tinyStep = 0.04;
    moveDx = st.lastInputX * tinyStep;
    moveDy = st.lastInputY * tinyStep;
  } else if (!cutsceneInputLocked && isActionPlayerMovementLocked(scene)) {
    if (input.dir && canAimDuringActionStartup(scene)) {
      scene.facing = input.dir;
    }
    scene.dashing = false;
    st.freeWalking = false;
  } else if (!cutsceneInputLocked && (normInput.vx !== 0 || normInput.vy !== 0)) {
    // 문 앞 칸에서 문 방향으로 밀면 문 진입 연출로 인계 (벽에 붙어 y가 밀린 상태에서도 anchor 타일 소유 범위 내면 즉시 진입!)
    if (input.dir && (input.x === 0 || input.y === 0)) {
      if (Math.abs(st.x - st.anchorX) < 0.52 && Math.abs(st.y - st.anchorY) < 0.52 && tryEnterDoor(scene, input.dir)) {
        st.x = st.anchorX;
        st.y = st.anchorY;
        st.freeWalking = false;
        return true;
      }
      // 통행 불가 계단·문짝 칸 위의 playerTouch/touch 이벤트(below 포함)는 모서리 활주(cornerSlide)로 옆으로 밀려나기 전에 먼저 발동한다.
      const dx = input.dir === "left" ? -1 : input.dir === "right" ? 1 : 0;
      const dy = input.dir === "up" ? -1 : input.dir === "down" ? 1 : 0;
      const cx = Math.round(st.x);
      const cy = Math.round(st.y);
      const tx = cx + dx;
      const ty = cy + dy;
      const axisGap = dx !== 0 ? (dx > 0 ? tx - st.x : st.x - tx) : (dy > 0 ? ty - st.y : st.y - ty);
      if (axisGap <= 1.28 && !isPassable(project, scene.map, tx, ty)) {
        for (const view of viewById.values()) {
          if (view.x !== tx || view.y !== ty) continue;
          if (!st.touchCooldowns.has(view.event.id) && firesOnPlayerCollision(view.trigger.kind)) {
            st.touchCooldowns.set(view.event.id, TOUCH_EVENT_REFIRE_MS);
            scene.facing = input.dir;
            st.freeWalking = false;
            cb.onTouchBlockingEvent(scene, view);
            return true;
          }
        }
      }
    }

    const guarding = Boolean(
      actionState
      && (actionState.guarding || (scene.input_.isGuardHeld?.() === true && actionState.guardBreakMs <= 0 && !st.roll.active)),
    );
    guardingActive = guarding;
    // 가드 유지 중에는 시선(facing)을 고정한 채 옆·뒤로 게걸음(Strafe)한다!
    // 비가드 이동 중에는 3/4 탑뷰 도트 규약에 맞춰 45° 대각선 이동 시 측면(좌/우) 프로필을 우선해 정면 응시 게걸음을 방지한다.
    if (!guarding) {
      const horizDir: Dir = normInput.vx < 0 ? "left" : "right";
      const vertDir: Dir = normInput.vy < 0 ? "up" : "down";
      if (input.x === 0 || input.y === 0) {
        scene.facing = input.dir ?? (Math.abs(normInput.vx) >= Math.abs(normInput.vy) ? horizDir : vertDir);
      } else {
        scene.facing = Math.abs(normInput.vx) >= Math.abs(normInput.vy) * 0.72 ? horizDir : vertDir;
      }
      if (
        Math.abs(normInput.vx) < 0.15
        && (reliefClimbAt(scene.map.relief, st.anchorX, st.anchorY)
          || reliefClimbAt(scene.map.relief, st.anchorX, st.anchorY + Math.sign(normInput.vy)))
      ) {
        scene.facing = "up";
      }
    }

    scene.dashing = !guarding && input.dash;
    const pluginSpeed = getSessionPluginHost(scene.session)?.modifyMoveSpeed(1, scene.dashing) ?? 1;
    const speedFactor = guarding
      ? GUARD_STRAFE_FACTOR
      : scene.dashing
        ? DASH_SPEED_FACTOR
        : actionState
          ? ACTION_JOG_FACTOR
          : 1;
    const tilesPerMs = (speedFactor * pluginSpeed) / Math.max(60, scene.moveDurationMs);
    const dist = tilesPerMs * dtMs;
    moveDx = normInput.vx * dist;
    moveDy = normInput.vy * dist;
    st.freeWalking = true;
    scene.lastActionTargetKey = "";
  } else {
    scene.dashing = false;
    st.freeWalking = false;
    st.pushTargetEventId = "";
    st.pushHoldMs = 0;
  }

  let movedVisually = st.roll.active;
  let actualDistTiles = 0;
  if (Math.abs(moveDx) > 1e-6 || Math.abs(moveDy) > 1e-6) {
    const beforeX = st.x;
    const beforeY = st.y;
    const res = stepSubtileMovement({
      project,
      map: scene.map,
      x: st.x,
      y: st.y,
      anchorX: st.anchorX,
      anchorY: st.anchorY,
      moveDx,
      moveDy,
      footprint: body.footprint,
      passRows: body.passRows,
      obstacles,
      passThroughEnemies,
      allowCornerSlide: !st.roll.active,
      pressedDir,
      noclip: qaNoclipForScene(scene),
    });

    // 1) 한 방향 턱(ledge) 점프 인계
    if (res.triggeredLedge && !st.roll.active) {
      const d =
        res.triggeredLedge.dir === "left"
          ? { x: -1, y: 0 }
          : res.triggeredLedge.dir === "right"
            ? { x: 1, y: 0 }
            : res.triggeredLedge.dir === "up"
              ? { x: 0, y: -1 }
              : { x: 0, y: 1 };
      st.x = st.anchorX;
      st.y = st.anchorY;
      scene.facing = facingForStep(d.x, d.y);
      if (cb.tryStartLedgeHop(scene, body, d.x, d.y)) {
        st.active = false;
        st.freeWalking = false;
        return true;
      }
    }

    st.x = res.x;
    st.y = res.y;
    const actualDx = st.x - beforeX;
    const actualDy = st.y - beforeY;
    actualDistTiles = Math.hypot(actualDx, actualDy);
    movedVisually = st.roll.active || actualDistTiles > 0.0025;

    // 벽·절벽 모서리 활주 시 벽을 마주 본 채 옆으로 미끄러지는 비의도 게걸음 제거: 실제 진행 축으로 시선을 자연 정렬한다.
    if (!guardingActive && !st.roll.active && actualDistTiles > 0.0025) {
      const climbWall =
        Math.abs(actualDx) < 0.02
        && (reliefClimbAt(scene.map.relief, res.anchorX, res.anchorY)
          || reliefClimbAt(scene.map.relief, res.anchorX, res.anchorY + Math.sign(actualDy)));
      if (climbWall) {
        scene.facing = "up";
      } else if (Math.abs(actualDx) > Math.abs(actualDy) * 1.45) {
        scene.facing = actualDx < 0 ? "left" : "right";
      } else if (Math.abs(actualDy) > Math.abs(actualDx) * 1.45) {
        scene.facing = actualDy < 0 ? "up" : "down";
      }
    }

    // 2) 동적 이벤트 접촉(playerTouch/eventTouch) 및 밀기 상자(pushable) 처리
    let pushingCandidateId = "";
    for (const obsId of res.touchedObstacleIds) {
      const view = viewById.get(obsId);
      if (!view) continue;
      if (
        !st.roll.active
        && view.page?.interaction?.kind === "pushable"
        && (input.x === 0 || input.y === 0)
        && (input.x !== 0 || input.y !== 0)
      ) {
        pushingCandidateId = obsId;
      }
      if (!st.touchCooldowns.has(obsId) && firesOnPlayerCollision(view.trigger.kind)) {
        st.touchCooldowns.set(obsId, TOUCH_EVENT_REFIRE_MS);
        cb.onTouchBlockingEvent(scene, view);
      }
    }
    // 통행 불가 타일(계단·벽 문짝 등)의 지형 충돌이 동적 장애물보다 먼저 멈춘 경우에도 정면 밀기 시 접촉 이벤트를 발동한다.
    if (res.touchedObstacleIds.length === 0 && actualDistTiles < 0.02 && pressedDir && (input.x === 0 || input.y === 0)) {
      const tx = st.anchorX + (pressedDir === "left" ? -1 : pressedDir === "right" ? 1 : 0);
      const ty = st.anchorY + (pressedDir === "up" ? -1 : pressedDir === "down" ? 1 : 0);
      for (const view of viewById.values()) {
        if (view.x !== tx || view.y !== ty) continue;
        if (!st.touchCooldowns.has(view.event.id) && firesOnPlayerCollision(view.trigger.kind)) {
          st.touchCooldowns.set(view.event.id, TOUCH_EVENT_REFIRE_MS);
          cb.onTouchBlockingEvent(scene, view);
          break;
        }
      }
    }

    if (pushingCandidateId) {
      if (st.pushTargetEventId === pushingCandidateId) {
        st.pushHoldMs += dtMs;
      } else {
        st.pushTargetEventId = pushingCandidateId;
        st.pushHoldMs = dtMs;
      }
      if (st.pushHoldMs >= PUSH_CRATE_HOLD_MS) {
        const pushView = viewById.get(pushingCandidateId);
        st.pushHoldMs = 0;
        if (pushView) {
          st.x = st.anchorX;
          st.y = st.anchorY;
          if (cb.tryStartFurniturePush(scene, pushView)) {
            st.active = false;
            st.freeWalking = false;
            return true;
          }
        }
      }
    } else {
      st.pushTargetEventId = "";
      st.pushHoldMs = 0;
    }

    // 3) 논리 정수 타일 경계 통과 시 발걸음·세이브 궤적·구역 트리거·포털·얼음 바닥 인계 실행
    if (res.anchorX !== st.anchorX || res.anchorY !== st.anchorY) {
      const prevX = st.anchorX;
      const prevY = st.anchorY;
      st.anchorX = res.anchorX;
      st.anchorY = res.anchorY;
      recordFollowerPlayerStep(scene.session, { x: prevX, y: prevY, direction: scene.facing });
      cb.onLogicalTileEntered(scene, prevX, prevY, st.anchorX, st.anchorY);

      // 접촉 이벤트(장소 이동 등)가 맵이나 좌표를 바꿔 놓았으면 즉시 종료한다.
      if (scene.map.id !== st.mapId || scene.tileX !== st.anchorX || scene.tileY !== st.anchorY) {
        st.mapId = scene.map.id;
        st.x = scene.tileX;
        st.y = scene.tileY;
        st.anchorX = scene.tileX;
        st.anchorY = scene.tileY;
        st.roll.active = false;
        st.freeWalking = false;
        return true;
      }

      // 얼음·회전 화살표 바닥(slideTiles)에 들어선 경우 정수 칸에 스냅하고 슬라이드 엔진으로 인계한다.
      const tileset = project.tilesets[scene.map.tilesetId];
      if (tileset?.slideTiles && slideRuleAt(tileset, scene.map, st.anchorX, st.anchorY) !== null) {
        st.x = st.anchorX;
        st.y = st.anchorY;
        st.active = false;
        st.freeWalking = false;
        st.roll.active = false;
        return true;
      }
    }
  }

  scene.moving = movedVisually || dedicatedDodge;
  scene.movingFrom = { x: st.anchorX, y: st.anchorY };
  scene.movingTo = { x: st.anchorX, y: st.anchorY };
  scene.moveProgress = 0;

  const size = mapTileSize(scene.map);
  scene.player.x = footprintSpriteX(st.x, body.footprint, size);
  scene.player.y = characterSpriteY(st.y, size);
  updateCharacterDepth(scene.player, "same");

  if (movedVisually) {
    // 실제 바닥 이동 거리에 1:1 비례해 다리 프레임을 넘긴다(가드 게걸음·저속 이동 시 제자리 헛발질/빙판 활주 원천 제거).
    const strideStep = guardingActive ? SUBTILE_STRAFE_STRIDE_TILES : SUBTILE_WALK_STRIDE_TILES;
    scene.walkTimer += actualDistTiles;
    while (scene.walkTimer >= strideStep) {
      scene.walkTimer -= strideStep;
      scene.walkFrame = (scene.walkFrame + 1) % Math.max(1, scene.playerSprite.walkFrameCount);
    }
    if (!hasActivePlayerAutoPose(scene)) {
      scene.player.setFrame(scene.playerSprite.walkFrameFor(scene.facing, scene.walkFrame));
    }
  } else {
    scene.walkFrame = 0;
    scene.walkTimer = 0;
    if (!hasActivePlayerAutoPose(scene)) {
      scene.player.setFrame(scene.playerSprite.idleFrameFor(scene.facing));
    }
  }

  syncPlayerAutoPose(scene);
  if ((scene.session.followers?.length ?? 0) > 0 && scene.followerSprites.size === 0 && !boardedSnapshot(scene)) {
    syncFollowerSprites(scene, { snap: true });
  }
  return true;
}

function boardedSnapshot(scene: PlaySceneContext): boolean {
  return boardedVehicleId(scene.session) !== undefined;
}
