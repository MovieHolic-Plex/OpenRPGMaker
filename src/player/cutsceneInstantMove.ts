/**
 * 컷신 빨리 감기의 이동 — 인물을 걷게 하지 않고 경로가 끝날 칸에 바로 세운다(오너 결정 2026-11-26 D2).
 * 건너뛰기 전에는 걷기 명령을 통째로 버려 인물이 처음 자리에 남았다(끝까지 보면 다른 자리).
 *
 * 막힌 칸 규칙: 걸음마다 지형(canMove)·다른 고체 인물·주인공(인물을 옮길 때)을 본다. 막힌 걸음은 그 자리에 선 채 방향만 바꾼다 —
 * 실제 걷기에서 막힌 걸음이 버려지는 기본값과 같다. `skippable: false`(막히면 풀릴 때까지 기다림) 경로도 즉시 배치에서는 같은 규칙을 쓴다.
 * 걸음 말고 다른 일을 하는 경로(스위치·그림·투명·통과·문으로 나가기·다른 맵으로)는 칸만 옮기면 그 일이 빠지므로 배치하지 않는다 —
 * 호출부는 그 경로를 기다림 없이 그대로 걸린다(상태는 같아지고 걸음만 늦다).
 */
import { canMove, isPassable } from "@/project/collision";
import { wrapLoopPosition } from "@/project/mapLoop";
import { PLAYER_MOVE_TARGET } from "@/project/moveRouteTarget";
import { findBlockingRuntimeEventAtInMap, runtimeEventViewById } from "@/project/runtimeEventState";
import { runtimeMap } from "@/project/runtimeMap";
import { DIR_DELTA, planApproach } from "@/project/staging/approach";
import { store } from "@/project/store";
import type { Dir, MoveCommand } from "@/project/types";
import { applyEventRelocationStep, placePlayerOnCurrentMap } from "@/player/playSceneMapCommands";
import type { PlaySceneContext } from "@/player/playSceneTypes";

type Cell = { x: number; y: number };

/** 칸·상태를 한 번에 끝낼 수 있는 걸음들(이동·회전·통과·불투명도·스위치). 나머지가 섞이면 배치하지 않는다. */
const SETTLABLE_MOVES: ReadonlySet<MoveCommand["kind"]> = new Set([
  "move", "moveDiagonal", "stepForward", "jump", "placeAt", "approach",
  "turn", "turnTowardPlayer", "turnAwayFromPlayer", "turnToward", "turnRelative", "turnRandom",
  "wait", "changeSpeed", "changeFrequency", "setAnimation", "setDirectionFix", "playSe",
  "setThrough", "changeOpacity", "setSwitch", "doorCue",
]);

const OPPOSITE: Readonly<Record<Dir, Dir>> = { up: "down", down: "up", left: "right", right: "left" };
const RIGHT_OF: Readonly<Record<Dir, Dir>> = { up: "right", right: "down", down: "left", left: "up" };

function dirToward(from: Cell, to: Cell): Dir | undefined {
  const dx = to.x - from.x, dy = to.y - from.y;
  if (dx === 0 && dy === 0) return undefined;
  if (Math.abs(dx) >= Math.abs(dy)) return dx > 0 ? "right" : "left";
  return dy > 0 ? "down" : "up";
}

export type RouteSwitchChange = { readonly switchId: string; readonly value: boolean };

export type RouteEnd = {
  readonly x: number;
  readonly y: number;
  readonly facing?: Dir;
  readonly opacity?: number;
  readonly opacityPageId?: string;
  readonly switches?: readonly RouteSwitchChange[];
};

export type CutsceneRouteInit = {
  readonly start?: Cell;
  readonly facing?: Dir;
  readonly through?: boolean;
  readonly directionFix?: boolean;
  readonly opacity?: number;
};

/**
 * `target`(이벤트 id 또는 주인공)이 `moves` 를 끝까지 걸었을 때 설 칸과 상태 변화(불투명도·스위치).
 * 즉시 정산할 수 없는 명령(다른 맵 이동·그래픽 교체 등)이 섞인 경로면 null. 대상이 이 맵에 없어도 null.
 */
export function cutsceneRouteEnd(
  scene: PlaySceneContext,
  target: string,
  moves: readonly MoveCommand[],
  init?: CutsceneRouteInit,
): RouteEnd | null {
  if (!moves.every((move) => move && SETTLABLE_MOVES.has(move.kind) && (move.kind !== "doorCue" || move.frame === undefined))) return null;
  const project = store.getCurrent();
  let simSession = scene.session;
  let simSwitchesCloned = false;
  let map = runtimeMap(scene.map, simSession);
  const isPlayer = target === PLAYER_MOVE_TARGET;
  const view = isPlayer ? undefined : runtimeEventViewById(project, scene.map, simSession, scene.eventPositions, target);
  if (!isPlayer && !view) return null;
  const mover = isPlayer ? undefined : scene.autonomousNPCs?.get(target);
  const player: Cell = { x: scene.tileX, y: scene.tileY };
  const me: Cell = init?.start
    ? { x: init.start.x, y: init.start.y }
    : isPlayer ? { ...player } : { x: view!.x, y: view!.y };
  let facing: Dir | undefined = init?.facing ?? (isPlayer ? scene.facing : mover?.facing ?? view!.direction);
  let through = init?.through ?? (isPlayer ? scene.playerRoute?.through === true : mover?.through === true);
  let directionFix = isPlayer ? false : (init?.directionFix ?? mover?.directionFix === true);
  let opacity = init?.opacity ?? (isPlayer ? 255 : (scene.eventOpacityOverrides?.get(target)?.opacity ?? mover?.opacity ?? 255));
  let opacityChanged = false;
  let opacityPageId: string | undefined;
  const switches: RouteSwitchChange[] = [];
  const cellOf = (ref: string | undefined): Cell | null => {
    const r = (ref ?? "").trim();
    if (r === PLAYER_MOVE_TARGET || r === "player") return isPlayer ? { ...me } : player;
    if (!r) return null;
    const other = runtimeEventViewById(project, scene.map, simSession, scene.eventPositions, r);
    return other ? { x: other.x, y: other.y } : null;
  };
  const inBounds = (c: Cell): boolean => c.x >= 0 && c.y >= 0 && c.x < map.width && c.y < map.height;
  const occupied = (c: Cell): boolean => {
    if (!isPlayer && c.x === player.x && c.y === player.y) return true;
    const blocker = findBlockingRuntimeEventAtInMap(project, map, simSession, scene.eventPositions, c.x, c.y);
    return blocker !== undefined && blocker.event.id !== target;
  };
  const step = (to: Cell, diagonal: boolean): void => {
    if (through) {
      if (inBounds(to)) { me.x = to.x; me.y = to.y; }
      return;
    }
    const terrain = diagonal ? isPassable(project, map, to.x, to.y) : canMove(project, map, me.x, me.y, to.x, to.y);
    if (terrain && !occupied(to)) { me.x = to.x; me.y = to.y; }
  };
  const faceIfUnfixed = (dir: Dir): void => { if (!directionFix) facing = dir; };
  for (const move of moves) {
    switch (move.kind) {
      case "move": {
        const d = DIR_DELTA[move.dir];
        faceIfUnfixed(move.dir);
        step({ x: me.x + d.x, y: me.y + d.y }, false);
        break;
      }
      case "stepForward": {
        const dir = facing ?? "down";
        const d = DIR_DELTA[dir];
        step({ x: me.x + d.x, y: me.y + d.y }, false);
        break;
      }
      case "moveDiagonal":
        faceIfUnfixed(move.horizontal);
        step({ x: me.x + (move.horizontal === "left" ? -1 : 1), y: me.y + (move.vertical === "up" ? -1 : 1) }, true);
        break;
      case "jump": {
        const dir = facing ?? "down";
        const d = DIR_DELTA[dir];
        const to = move.dx || move.dy ? { x: me.x + (move.dx || 0), y: me.y + (move.dy || 0) } : { x: me.x + d.x * 2, y: me.y + d.y * 2 };
        if (through ? inBounds(to) : (isPassable(project, map, to.x, to.y) && !occupied(to))) { me.x = to.x; me.y = to.y; }
        break;
      }
      case "placeAt":
        me.x = move.x; me.y = move.y;
        break;
      case "approach": {
        const goal = move.target ? cellOf(move.target) : Number.isFinite(move.x) && Number.isFinite(move.y) ? { x: move.x!, y: move.y! } : null;
        if (!goal) break;
        const plan = planApproach({
          width: map.width, height: map.height,
          canStep: (a, b) => through ? inBounds(b) : canMove(project, map, a.x, a.y, b.x, b.y),
          canStand: (c) => through ? inBounds(c) : (isPassable(project, map, c.x, c.y) && !occupied(c)),
        }, me, goal, move.distance);
        if (plan) { me.x = plan.goal.x; me.y = plan.goal.y; if (plan.face) faceIfUnfixed(plan.face); }
        break;
      }
      case "turn": faceIfUnfixed(move.dir); break;
      case "turnTowardPlayer": { const d = dirToward(me, player); if (d) faceIfUnfixed(d); break; }
      case "turnAwayFromPlayer": { const d = dirToward(me, player); if (d) faceIfUnfixed(OPPOSITE[d]); break; }
      case "turnToward": {
        const goal = move.target ? cellOf(move.target) : Number.isFinite(move.x) && Number.isFinite(move.y) ? { x: move.x!, y: move.y! } : null;
        if (goal) { const d = dirToward(me, goal); if (d) faceIfUnfixed(d); }
        break;
      }
      case "turnRelative":
        if (facing) faceIfUnfixed(move.turn === "turn180" ? OPPOSITE[facing] : move.turn === "left90" ? OPPOSITE[RIGHT_OF[facing]] : RIGHT_OF[facing]);
        break;
      case "setThrough":
        through = move.enabled;
        break;
      case "setDirectionFix":
        if (!isPlayer) directionFix = move.enabled;
        break;
      case "changeOpacity":
        opacity = Math.max(0, Math.min(255, Math.round(opacity + move.delta)));
        opacityChanged = true;
        if (!isPlayer) {
          opacityPageId = runtimeEventViewById(project, scene.map, simSession, scene.eventPositions, target)?.pageId;
        }
        break;
      case "setSwitch": {
        const switchId = move.switchId.trim();
        if (switchId.length > 0) {
          switches.push({ switchId, value: move.value });
          if (!simSwitchesCloned) {
            simSession = { ...simSession, switches: { ...simSession.switches } };
            simSwitchesCloned = true;
          }
          simSession.switches[switchId] = move.value;
          map = runtimeMap(scene.map, simSession);
        }
        break;
      }
      default:
        break;
    }
  }
  return {
    x: me.x,
    y: me.y,
    ...(facing ? { facing } : {}),
    ...(opacityChanged ? { opacity, ...(opacityPageId ? { opacityPageId } : {}) } : {}),
    ...(switches.length > 0 ? { switches } : {}),
  };
}

export function placeAtRouteEnd(scene: PlaySceneContext, target: string, end: RouteEnd): void {
  if (target === PLAYER_MOVE_TARGET) {
    scene.playerRoute = null;
    scene.moving = false;
    if (end.facing) scene.facing = end.facing;
    placePlayerOnCurrentMap(scene, end.x, end.y);
    if (end.facing && scene.player && scene.playerSprite) scene.player.setFrame(scene.playerSprite.idleFrameFor(end.facing));
    if (end.switches) {
      for (const s of end.switches) scene.session.switches[s.switchId] = s.value;
    }
    return;
  }
  scene.commandMoveRouteEventIds?.delete(target);
  applyEventRelocationStep(scene, { kind: "relocateEvents", eventIds: [target] });
  const before = scene.eventPositions[target];
  const direction = end.facing ?? before?.direction;
  scene.eventPositions[target] = { x: end.x, y: end.y, ...(direction ? { direction } : {}) };
  if (end.opacity !== undefined) {
    const pageId = end.opacityPageId ?? runtimeEventViewById(store.getCurrent(), scene.map, scene.session, scene.eventPositions, target)?.pageId;
    if (end.opacity >= 255) scene.eventOpacityOverrides?.delete(target);
    else if (pageId) scene.eventOpacityOverrides?.set(target, { pageId, opacity: end.opacity });
    const sprite = scene.eventSprites?.get(target);
    if (sprite && typeof (sprite as { setAlpha?: unknown }).setAlpha === "function") {
      (sprite as { setAlpha(a: number): void }).setAlpha(end.opacity / 255);
    }
  }
  if (end.switches) {
    for (const s of end.switches) scene.session.switches[s.switchId] = s.value;
  }
}

/**
 * 컷신 건너뛰기를 누른 순간 이미 걷고 있던 비반복 명령 이동 경로(NPC 행진·주인공 강제 이동)를
 * 끝 칸과 경로 안 스위치·불투명도까지 즉시 정산한다. 그래야 뒤따르는 스위치 대기 루프가
 * 헛돌다 라벨로 강제 점프하며 아이템·대사 보상을 잃지 않는다.
 */
export function settleInFlightCutsceneRoutes(scene: PlaySceneContext): void {
  const playerRoute = scene.playerRoute;
  if (
    playerRoute &&
    !playerRoute.repeat &&
    !playerRoute.pointer &&
    !playerRoute.yieldsToEvents &&
    Array.isArray(playerRoute.moves)
  ) {
    const startIdx = typeof playerRoute.index === "number" ? Math.max(0, playerRoute.index) : 0;
    const remaining = playerRoute.moves.slice(startIdx);
    const start =
      scene.moving && scene.movingTo
        ? wrapLoopPosition(scene.map, scene.movingTo.x, scene.movingTo.y)
        : undefined;
    const end = cutsceneRouteEnd(scene, PLAYER_MOVE_TARGET, remaining, {
      ...(start ? { start } : {}),
      through: playerRoute.through === true,
    });
    if (end) placeAtRouteEnd(scene, PLAYER_MOVE_TARGET, end);
  }
  const activeIds = [...(scene.commandMoveRouteEventIds ?? [])];
  for (const eventId of activeIds) {
    const mover = scene.autonomousNPCs?.get(eventId);
    if (!mover || mover.repeat || !Array.isArray(mover.moves)) continue;
    const startStep = typeof mover.step === "number" ? Math.max(0, mover.step) : 0;
    const remaining = mover.moves.slice(startStep);
    const start = mover.activeMove ? { x: mover.activeMove.toX, y: mover.activeMove.toY } : undefined;
    const end = cutsceneRouteEnd(scene, eventId, remaining, {
      ...(start ? { start } : {}),
      facing: mover.facing,
      through: mover.through,
      directionFix: mover.directionFix,
      opacity: mover.opacity,
    });
    if (end) placeAtRouteEnd(scene, eventId, end);
  }
}
