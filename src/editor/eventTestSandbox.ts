import { canMove, isPassable } from "@/project/collision";
import { eventWithoutDraft, projectWithoutEventDrafts } from "@/project/eventDrafts";
import { eventPassageRect } from "@/project/eventFootprintQuery";
import { findLocationById, pointInLocation } from "@/project/mapNamedLocations";
import type { GameEvent, GameMap, MapId, Project } from "@/project/types";

export type EventTestSpawn = {
  readonly x: number;
  readonly y: number;
  readonly usedFallback: boolean;
  readonly diagnostic?: string;
};

export type EventTestPreparation = {
  readonly project: Project;
  readonly event: GameEvent;
  readonly mapId: MapId;
  readonly eventId: string;
  readonly spawn: EventTestSpawn;
};

/**
 * Builds a canonical in-memory project and injects only the selected event's
 * current working body. Other open drafts remain at their Apply/OK baselines.
 */
export function buildEventTestSandboxProject(
  liveProject: Project,
  mapId: MapId,
  eventId: string,
): Project | null {
  const working = liveProject.maps[mapId]?.events.find((entry) => entry.id === eventId);
  if (!working) return null;
  const sandbox = projectWithoutEventDrafts(liveProject);
  const map = sandbox.maps[mapId];
  if (!map) return null;
  const event = eventWithoutDraft(working);
  const index = map.events.findIndex((entry) => entry.id === eventId);
  if (index >= 0) map.events[index] = event;
  else map.events.push(event);
  return sandbox;
}

export function prepareEventTest(
  liveProject: Project,
  mapId: MapId,
  eventId: string,
): EventTestPreparation | null {
  const project = buildEventTestSandboxProject(liveProject, mapId, eventId);
  const map = project?.maps[mapId];
  const event = map?.events.find((entry) => entry.id === eventId);
  if (!project || !map || !event) return null;
  return {
    project,
    event,
    mapId,
    eventId,
    spawn: selectEventTestSpawn(project, map, event),
  };
}

/**
 * Down/left/right/up is the stable adjacent preference. If every adjacent cell
 * is blocked, expand in deterministic Chebyshev rings. A fully blocked map gets
 * an explicit last-resort event-cell spawn plus a diagnostic instead of a
 * silent, misleading success.
 */
export function selectEventTestSpawn(
  project: Project,
  map: GameMap,
  event: Pick<GameEvent, "id" | "x" | "y" | "trigger" | "pages">,
): EventTestSpawn {
  const occupied = new Set(
    map.events
      .filter((entry) => entry.id !== event.id)
      .map((entry) => cellKey(entry.x, entry.y)),
  );
  // 런타임과 동일하게 고체·비밀기(pushable 제외) 이벤트의 통행 사각은 경계 횡단 이동을 막는다.
  const blockingCells = new Set<string>();
  for (const entry of map.events) {
    if (entry.id === event.id) continue;
    const page = entry.pages?.[0];
    const blocks = (page?.priority ?? "same") === "same"
      && page?.overlapForbidden !== false
      && page?.interaction?.kind !== "pushable";
    if (!blocks) continue;
    const rect = eventPassageRect(entry);
    for (let ry = rect.top; ry <= rect.bottom; ry += 1) {
      for (let rx = rect.left; rx <= rect.right; rx += 1) {
        blockingCells.add(cellKey(rx, ry));
      }
    }
  }
  const usable = (x: number, y: number): boolean =>
    x >= 0
    && y >= 0
    && x < map.width
    && y < map.height
    && !occupied.has(cellKey(x, y))
    && !blockingCells.has(cellKey(x, y))
    && isPassable(project, map, x, y);

  // 구역 진입(enter) 이벤트는 구역 바깥 1칸(1걸음으로 진입 가능한 칸)에,
  // 구역 이탈(leave) 이벤트는 구역 안쪽 경계(1걸음으로 빠져나갈 수 있는 칸)에 스폰한다.
  const locTrigger = (event.pages?.length ? event.pages.map((p) => p.trigger) : [event.trigger])
    .find((t): t is { kind: "locationTransition"; locationId: string; transition: "enter" | "leave" } => t?.kind === "locationTransition");
  if (locTrigger) {
    const loc = findLocationById(map, locTrigger.locationId);
    if (loc) {
      const dirs = [[0, 1], [-1, 0], [1, 0], [0, -1]] as const;
      if (locTrigger.transition === "enter") {
        // 구역 안 통행 가능하고 막는 이벤트가 없는 칸과 1걸음으로 이어지는 구역 바깥 인접 칸을 찾는다.
        let best: { x: number; y: number; dist: number } | undefined;
        for (let ly = Math.max(0, loc.y); ly < Math.min(map.height, loc.y + loc.h); ly += 1) {
          for (let lx = Math.max(0, loc.x); lx < Math.min(map.width, loc.x + loc.w); lx += 1) {
            if (!isPassable(project, map, lx, ly) || blockingCells.has(cellKey(lx, ly))) continue;
            for (const [dx, dy] of dirs) {
              const ox = lx + dx;
              const oy = ly + dy;
              if (pointInLocation(loc, { x: ox, y: oy }) || !usable(ox, oy)) continue;
              if (!canMove(project, map, ox, oy, lx, ly)) continue;
              const dist = Math.abs(ox - event.x) + Math.abs(oy - event.y);
              if (!best || dist < best.dist) best = { x: ox, y: oy, dist };
            }
          }
        }
        if (best) return { x: best.x, y: best.y, usedFallback: false };
      } else {
        // leave: 구역 안쪽에서 막히지 않은 바깥 칸으로 1걸음 빠져나갈 수 있는 칸 우선, 없으면 구역 안 통행 가능 칸.
        let bestEdge: { x: number; y: number; dist: number } | undefined;
        let bestInside: { x: number; y: number; dist: number } | undefined;
        for (let ly = Math.max(0, loc.y); ly < Math.min(map.height, loc.y + loc.h); ly += 1) {
          for (let lx = Math.max(0, loc.x); lx < Math.min(map.width, loc.x + loc.w); lx += 1) {
            if (!usable(lx, ly)) continue;
            const dist = Math.abs(lx - event.x) + Math.abs(ly - event.y);
            if (!bestInside || dist < bestInside.dist) bestInside = { x: lx, y: ly, dist };
            const canStepOut = dirs.some(([dx, dy]) => {
              const ox = lx + dx;
              const oy = ly + dy;
              return ox >= 0 && oy >= 0 && ox < map.width && oy < map.height
                && !pointInLocation(loc, { x: ox, y: oy })
                && !blockingCells.has(cellKey(ox, oy))
                && canMove(project, map, lx, ly, ox, oy);
            });
            if (canStepOut && (!bestEdge || dist < bestEdge.dist)) bestEdge = { x: lx, y: ly, dist };
          }
        }
        const chosen = bestEdge ?? bestInside;
        if (chosen) return { x: chosen.x, y: chosen.y, usedFallback: false };
      }
    }
  }

  const adjacent = [
    { x: event.x, y: event.y + 1 },
    { x: event.x - 1, y: event.y },
    { x: event.x + 1, y: event.y },
    { x: event.x, y: event.y - 1 },
  ];
  for (const cell of adjacent) {
    if (usable(cell.x, cell.y)) return { ...cell, usedFallback: false };
  }

  const maxRadius = Math.max(map.width, map.height);
  for (let radius = 1; radius <= maxRadius; radius += 1) {
    for (let dy = -radius; dy <= radius; dy += 1) {
      for (let dx = -radius; dx <= radius; dx += 1) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== radius) continue;
        const x = event.x + dx;
        const y = event.y + dy;
        if (!usable(x, y)) continue;
        return {
          x,
          y,
          usedFallback: true,
          diagnostic: `이벤트 옆에 통행 가능하고 비어 있는 칸이 없어 가장 가까운 (${x}, ${y})에서 시작합니다.`,
        };
      }
    }
  }

  const x = Math.max(0, Math.min(map.width - 1, event.x));
  const y = Math.max(0, Math.min(map.height - 1, event.y));
  return {
    x,
    y,
    usedFallback: true,
    diagnostic: `맵에 통행 가능하고 비어 있는 시작 칸이 없습니다. 마지막 수단으로 이벤트 위치 (${x}, ${y})에서 시작하므로 이동이 제한될 수 있습니다.`,
  };
}

function cellKey(x: number, y: number): string {
  return `${x},${y}`;
}
