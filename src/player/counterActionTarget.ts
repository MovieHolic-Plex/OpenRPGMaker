// player/counterActionTarget.ts
// 카운터·탁자 너머 조사 대상 탐색의 단일 진실원.
// performAction(playSceneMovement) · 상호작용 안내(playSceneZoneFeedback) · 포인터 탭 이동(playScenePointerMove) ·
// 헤드리스 러너(sceneTestRunner)가 모두 같은 판정을 써서 표시·클릭·실행 불일치를 없앤다.
import { counterReachTarget } from "@/project/counterTiles";
import { pointRect, rectsOverlap } from "@/project/footprint";
import {
  findBlockingEventOverlappingRect,
  forEachRuntimeEventView,
  runtimeEventViewById,
  type RuntimeEventPositions,
  type RuntimeEventView,
} from "@/project/runtimeEventState";
import type { PlaySessionLike } from "@/project/sessionRuntimeTypes";
import type { Command, GameMap, Project } from "@/project/types";
import { nestedCommandLists } from "@/project/authoredCommandIndex";
import type { AutonomousMover } from "@/player/playSceneTypes";
import { isTravelPage } from "@/player/nearbyActionTarget";

export interface CounterActionScene {
  readonly map: GameMap;
  readonly session: PlaySessionLike;
  readonly eventPositions: RuntimeEventPositions;
  readonly autonomousNPCs?: ReadonlyMap<string, Pick<AutonomousMover, "activeMove" | "vacated">>;
}

const OBJECT_SPRITE_ID = /(?:^|[_-])object\d+(?:$|[_-])/iu;

function hasNamedSpeaker(commands: readonly Command[]): boolean {
  return commands.some((command) =>
    (command.kind === "text" && typeof command.speaker === "string" && command.speaker.trim() !== "")
    || nestedCommandLists(command).some(hasNamedSpeaker));
}

/**
 * 카운터·탁자 너머에서 말을 걸 수 있는 대상인가.
 * - action 트리거이고 보이는 스프라이트가 있어야 한다(투명 기물·바닥 마커 제외).
 * - 명령이 비어 있는(no-op) 이벤트는 건너뛴다(빈 장식 이벤트가 진짜 NPC 를 가리거나 디바운스를 먹지 않게).
 * - 숨기(hiding)·밀기(pushable)·상호작용 프롭(propId: 항아리/상자/자판기 등)·장소 이동 전용(문·계단·포털)은 제외한다.
 * - 보물상자·레버·문 같은 오브젝트 칩셋(object1/object2)은 이름 붙은 화자가 말하는 경우가 아니면 제외한다.
 */
export function isTalkableAcrossCounter(view: RuntimeEventView | undefined): view is RuntimeEventView {
  if (!view || view.trigger.kind !== "action") return false;
  if (view.transparent || !view.sprite) return false;
  const interaction = view.page?.interaction;
  if (interaction?.kind === "hiding" || interaction?.kind === "pushable") return false;
  if (typeof (interaction as { propId?: unknown } | undefined)?.propId === "string" && (interaction as { propId: string }).propId.trim() !== "") {
    return false;
  }
  if (isTravelPage(view.page)) return false;
  const commands = view.page ? view.page.commands : view.event.commands;
  if (!Array.isArray(commands) || commands.length === 0) return false;
  const spriteId = view.sprite.type === "bundled" ? view.sprite.id : "";
  if (OBJECT_SPRITE_ID.test(spriteId) && !hasNamedSpeaker(commands)) return false;
  return true;
}

/**
 * 칸 (x,y) 에 겹친 모든 action 이벤트 중 실제로 실행 가능한 첫 번째 이벤트를 찾는다.
 * 같은 칸에 명령이 비어 있는 투명 마커와 실제 조사 이벤트(장부·계산대)가 겹쳐 있을 때
 * 첫 번째 빈 마커에서 멈추어 실제 정면 이벤트를 건너뛰는 버그를 막는다.
 */
export function findActionableEventAt(
  scene: CounterActionScene,
  project: Pick<Project, "maps" | "tilesets"> & Partial<Pick<Project, "database" | "assets">>,
  x: number,
  y: number,
): RuntimeEventView | undefined {
  const rect = pointRect(x, y);
  let found: RuntimeEventView | undefined;
  forEachRuntimeEventView(project, scene.map, scene.session, scene.eventPositions, (view) => {
    if (!rectsOverlap(view.bodyRect, rect)) return false;
    if (!view.page && (view.event.pages?.length ?? 0) > 0) return false;
    if (view.trigger.kind !== "action") return false;
    if (!hasActionableBehavior(view)) return false;
    found = view;
    return true;
  }, rect);
  return found;
}

/**
 * 칸 (x,y) 에서 카운터 너머로 말 걸 수 있는 이벤트를 찾는다.
 * 같은 칸에 투명 마커·빈 이벤트와 NPC 가 겹쳐 있어도 첫 번째 이벤트에서 멈추지 않고 전부 확인한다.
 * 카운터 뒤에서 방금 걸어 나간(activeMove 출발 칸 / VACATED_GRACE_MS) NPC 도 잡는다.
 */
export function findTalkableAcrossCounterAt(
  scene: CounterActionScene,
  project: Pick<Project, "maps" | "tilesets"> & Partial<Pick<Project, "database" | "assets">>,
  x: number,
  y: number,
): RuntimeEventView | undefined {
  const rect = pointRect(x, y);
  let found: RuntimeEventView | undefined;
  forEachRuntimeEventView(project, scene.map, scene.session, scene.eventPositions, (view) => {
    if (!rectsOverlap(view.bodyRect, rect)) return false;
    if (!view.page && (view.event.pages?.length ?? 0) > 0) return false;
    if (!isTalkableAcrossCounter(view)) return false;
    found = view;
    return true;
  }, rect);
  if (found) return found;
  if (!scene.autonomousNPCs) return undefined;
  const now = typeof performance !== "undefined" ? performance.now() : Date.now();
  for (const [id, mover] of scene.autonomousNPCs) {
    const move = mover.activeMove;
    const leaving = move && move.fromX === x && move.fromY === y && (move.toX !== x || move.toY !== y);
    const left = mover.vacated && mover.vacated.x === x && mover.vacated.y === y && mover.vacated.until > now;
    if (!leaving && !left) continue;
    const view = runtimeEventViewById(project, scene.map, scene.session, scene.eventPositions, id);
    if (isTalkableAcrossCounter(view)) return view;
  }
  return undefined;
}

/**
 * 정면 칸 (frontX, frontY) 에서 카운터·탁자를 넘어 닿는 대화 가능 이벤트를 찾는다.
 * 2칸 연속 카운터의 중간 칸에 다른 막힌 이벤트(상자·문·비대화 인물 등)가 서 있으면 그 너머를 뚫지 않는다.
 */
export function findActionEventAcrossCounter(
  scene: CounterActionScene,
  project: Pick<Project, "maps" | "tilesets"> & Partial<Pick<Project, "database" | "assets">>,
  frontX: number,
  frontY: number,
  delta: { readonly x: number; readonly y: number },
): RuntimeEventView | undefined {
  const tileset = project.tilesets[scene.map.tilesetId];
  let found: RuntimeEventView | undefined;
  counterReachTarget(
    tileset,
    scene.map,
    { x: frontX, y: frontY },
    delta,
    (x, y) => {
      const view = findTalkableAcrossCounterAt(scene, project, x, y);
      if (!view) return false;
      found = view;
      return true;
    },
    {
      isBlockedStep: (x, y) =>
        findBlockingEventOverlappingRect(project, scene.map, scene.session, scene.eventPositions, pointRect(x, y)) !== undefined,
    },
  );
  return found;
}

/**
 * 정면 칸의 이벤트가 실제로 실행 가능한 조사 대상인가.
 * 카운터 칸 위에 명령이 비어 있는(no-op) 투명 마커 이벤트가 얹혀 있을 때 카운터 너머 대화를 가로막지 않게 구분한다.
 */
export function hasActionableBehavior(view: RuntimeEventView | undefined): view is RuntimeEventView {
  if (!view) return false;
  const kind = view.page?.interaction?.kind;
  if (kind === "hiding" || kind === "pushable") return true;
  const commands = view.page ? view.page.commands : view.event.commands;
  return Array.isArray(commands) && commands.length > 0;
}
