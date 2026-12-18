// editor/tools/mapDoorTools.ts
// 문 종류·크기 적기 — set_map_door, 그리고 이동 문을 놓는 도구들(link_jp_city_interior·create_transfer_pair·link_maps)이 부르는 자동 기록.
//
// 문 그림은 칩셋 타일이라 프레임이 없다. 문이 「어떻게」 열리는지(유리 자동문은 양옆으로 미끄러지고, 여닫이는 경첩으로 접히고,
// 셔터는 말려 올라간다)와 「얼마나 큰지」(1×1·1×2·2×2 두 짝)를 map.doors 에 적으면 런타임(player/playSceneDoors.ts)이 그 문 그림
// 전체를 그 종류대로 연다. 추론 규칙은 project/mapDoorKinds.ts 한 곳 — 런타임도 정의가 없는 옛 맵에 같은 규칙을 쓴다.
import { buildingEntrances } from "@/ai/v2/place/entrances";
import { isRoadCell } from "@/ai/v2/place/surface";
import { handInteriorMapExits } from "@/editor/handInterior/exits";
import { DOOR_KINDS, inferMapDoor, recordInferredMapDoor, removeMapDoorsOver, upsertMapDoor, type DoorKind, type InferredMapDoor } from "@/project/mapDoorKinds";
import { doorKindName } from "@/project/eventCommands/doorAnimation";
import { isPassable } from "@/project/collision";
import type { GameEvent, GameMap, Project } from "@/project/types";
import { readMapsValues, readOnlyTilesetsView } from "./changeset";
import { requireMap } from "./mapHelpers";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";

type Cell = { readonly x: number; readonly y: number };

function hasTransfer(event: GameEvent): boolean {
  return JSON.stringify(event.pages ?? []).includes('"kind":"transfer"');
}

function incomingTransferLandings(project: Project, mapId: string): Set<string> {
  const landings = new Set<string>();
  const visit = (node: unknown): void => {
    if (Array.isArray(node)) { for (const item of node) visit(item); return; }
    if (!node || typeof node !== "object") return;
    const rec = node as Record<string, unknown>;
    if (rec.kind === "transfer" && rec.mapId === mapId && typeof rec.x === "number" && typeof rec.y === "number") {
      landings.add(`${rec.x},${rec.y}`);
      return;
    }
    for (const [k, v] of Object.entries(rec)) {
      if (k === "conditions" || k === "condition" || k === "graphic" || k === "route" || k === "moveRoute") continue;
      if (v && typeof v === "object") visit(v);
    }
  };
  for (const m of readMapsValues(project)) {
    for (const ev of m.events ?? []) {
      visit(ev.pages?.length ? ev.pages : ev.commands);
    }
  }
  return landings;
}

/** widenDoorTriggers / widenInteriorExitTriggers / widenEdgeRoadTriggers 가 sourceId 에서 복제한 클론 이벤트 id 인가. */
export function isWidenedDoorCloneId(eventId: string, sourceId: string): boolean {
  if (!eventId.startsWith(`${sourceId}_`)) return false;
  return /^(?:[lrud]\d+|w\d+)$/u.test(eventId.slice(sourceId.length + 1));
}

/**
 * 두 칸 이상 폭의 문에 이동 발판이 한 칸뿐이면, 같은 줄(문 그림 맨 아래 줄 = 부딪힘/통과, 문 앞 줄 = 밟기)의 다른 문 칸에 같은 이동 발판을 복제한다.
 * 왜: 편의점 유리문(2칸)의 오른쪽 짝 앞으로 걸어가면 유리에 막혀 들어가지 못했다(마왕 편의점, 2026-10-30). 복제한 이벤트 id 를 돌려준다.
 * 단, 다른 맵에서 돌아오는 착지(landing) 칸 위에는 밟기 발판을 덮어쓰지 않아 즉시 재전이(무한 왕복)를 막는다.
 */
export function widenDoorTriggers(project: Project, map: GameMap, rect: { x: number; y: number; w: number; h: number }): string[] {
  if (rect.w < 2) return [];
  const bottom = rect.y + rect.h - 1;
  const added: string[] = [];
  const used = new Set(readMapsValues(project).flatMap((m) => (m.events ?? []).map((e) => e.id)));
  const landings = incomingTransferLandings(project, map.id);
  for (const row of [bottom, bottom + 1]) {
    const source = (map.events ?? []).find((e) => e.y === row && e.x >= rect.x && e.x < rect.x + rect.w && hasTransfer(e));
    if (!source) continue;
    const sourceWalk = isPassable(project, map, source.x, row);
    for (let x = rect.x; x < rect.x + rect.w; x++) {
      if (x === source.x || (map.events ?? []).some((e) => e.x === x && e.y === row)) continue;
      const walk = isPassable(project, map, x, row);
      // 원래 발판과 같은 성질의 칸에만 복제한다(막힌 문 칸 ↔ 막힌 문 칸, 걸을 수 있는 문턱·문 앞 줄 ↔ 걸을 수 있는 칸).
      if (walk !== sourceWalk) continue;
      // 밟기 발판(걸을 수 있는 칸)을 귀환 착지점 위에 덮어쓰면 도착 즉시 재전이 루프가 된다.
      if (walk && landings.has(`${x},${row}`)) continue;
      let id = `${source.id}_${x - source.x > 0 ? "r" : "l"}${Math.abs(x - source.x)}`;
      for (let n = 2; used.has(id); n++) id = `${source.id}_w${n}`;
      used.add(id);
      const clone = structuredClone(source) as GameEvent;
      clone.id = id; clone.x = x;
      for (const page of clone.pages ?? []) page.id = `${id}_${page.id.replace(/^.*?_page/u, "page")}`;
      map.events = [...(map.events ?? []), clone];
      added.push(id);
    }
  }
  return added;
}

/**
 * 실내 외벽 출구(남쪽 2~4칸 틈 · 동/서/북쪽 2~4칸 통행 틈)의 한 칸에 이동 발판이 놓이면,
 * 같은 출구 틈의 나머지 통행 칸에도 같은 이동 발판을 복제해 어느 칸으로 걸어 나가도 정상 이동되게 한다.
 */
export function widenInteriorExitTriggers(project: Project, map: GameMap, gate: Cell): string[] {
  const m = map as unknown as { mapRole?: string; climate?: { mode?: string } };
  const isIndoor = m.mapRole === "interior" || m.climate?.mode === "indoor" || map.tilesetId === "atlas_biome_interior";
  if (!isIndoor) return [];
  const source = (map.events ?? []).find((e) => e.x === gate.x && e.y === gate.y && hasTransfer(e));
  if (!source) return [];
  const ro = readOnlyTilesetsView(project);
  // 1) 남쪽 외벽 출구 틈(handInteriorMapExits)
  if (gate.y === map.height - 1) {
    const span = handInteriorMapExits(ro, map).find((s) => gate.x >= s.x && gate.x < s.x + s.width);
    if (span && span.width >= 2 && span.width <= 4) {
      return widenDoorTriggers(project, map, { x: span.x, y: span.y, w: span.width, h: 1 });
    }
  }
  // 2) 북쪽 외벽 출구 틈(y === 0)
  if (gate.y === 0 && isPassable(ro, map, gate.x, 0)) {
    let left = gate.x, right = gate.x;
    while (left > 0 && isPassable(ro, map, left - 1, 0) && isPassable(ro, map, left - 1, 1)) left -= 1;
    while (right + 1 < map.width && isPassable(ro, map, right + 1, 0) && isPassable(ro, map, right + 1, 1)) right += 1;
    const w = right - left + 1;
    if (w >= 2 && w <= 4) return widenDoorTriggers(project, map, { x: left, y: 0, w, h: 1 });
  }
  // 3) 서쪽·동쪽 세로 외벽 출구 틈(x === 0 또는 x === width - 1)
  if ((gate.x === 0 || gate.x === map.width - 1) && isPassable(ro, map, gate.x, gate.y)) {
    const inX = gate.x === 0 ? 1 : map.width - 2;
    let top = gate.y, bottom = gate.y;
    while (top > 0 && isPassable(ro, map, gate.x, top - 1) && isPassable(ro, map, inX, top - 1)) top -= 1;
    while (bottom + 1 < map.height && isPassable(ro, map, gate.x, bottom + 1) && isPassable(ro, map, inX, bottom + 1)) bottom += 1;
    const h = bottom - top + 1;
    if (h >= 2 && h <= 4) {
      const added: string[] = [];
      const used = new Set(readMapsValues(project).flatMap((mm) => (mm.events ?? []).map((e) => e.id)));
      const landings = incomingTransferLandings(project, map.id);
      for (let y = top; y <= bottom; y++) {
        if (y === source.y || (map.events ?? []).some((e) => e.x === gate.x && e.y === y)) continue;
        if (landings.has(`${gate.x},${y}`)) continue;
        let id = `${source.id}_${y - source.y > 0 ? "d" : "u"}${Math.abs(y - source.y)}`;
        for (let n = 2; used.has(id); n++) id = `${source.id}_w${n}`;
        used.add(id);
        const clone = structuredClone(source) as GameEvent;
        clone.id = id; clone.y = y;
        for (const page of clone.pages ?? []) page.id = `${id}_${page.id.replace(/^.*?_page/u, "page")}`;
        map.events = [...(map.events ?? []), clone];
        added.push(id);
      }
      return added;
    }
  }
  return [];
}

/** 야외 맵 가장자리(동·서·남·북 끝)의 폭 2~4칸 도로에 이동 발판이 1칸만 박히면 길 가장자리 차선으로 걸어 나가도 안 넘어가므로, 이어진 도로 차선 전체로 복제한다. */
export function widenEdgeRoadTriggers(project: Project, map: GameMap, gate: Cell): string[] {
  const m = map as unknown as { mapRole?: string; climate?: { mode?: string } };
  if (m.mapRole === "interior" || m.climate?.mode === "indoor" || map.tilesetId === "atlas_biome_interior") return [];
  const onTop = gate.y === 0;
  const onBottom = gate.y === map.height - 1;
  const onLeft = gate.x === 0;
  const onRight = gate.x === map.width - 1;
  if (!onTop && !onBottom && !onLeft && !onRight) return [];
  const source = (map.events ?? []).find((e) => e.x === gate.x && e.y === gate.y && hasTransfer(e));
  if (!source) return [];
  const ro = readOnlyTilesetsView(project);
  if (!isPassable(ro, map, gate.x, gate.y) || !isRoadCell(ro, map, gate.x, gate.y)) return [];
  if (onTop || onBottom) {
    const inY = onTop ? 1 : map.height - 2;
    let left = gate.x, right = gate.x;
    while (left > 0 && isPassable(ro, map, left - 1, gate.y) && isRoadCell(ro, map, left - 1, gate.y) && isPassable(ro, map, left - 1, inY)) left -= 1;
    while (right + 1 < map.width && isPassable(ro, map, right + 1, gate.y) && isRoadCell(ro, map, right + 1, gate.y) && isPassable(ro, map, right + 1, inY)) right += 1;
    const w = right - left + 1;
    if (w >= 2 && w <= 4) return widenDoorTriggers(project, map, { x: left, y: gate.y, w, h: 1 });
    return [];
  }
  const inX = onLeft ? 1 : map.width - 2;
  let top = gate.y, bottom = gate.y;
  while (top > 0 && isPassable(ro, map, gate.x, top - 1) && isRoadCell(ro, map, gate.x, top - 1) && isPassable(ro, map, inX, top - 1)) top -= 1;
  while (bottom + 1 < map.height && isPassable(ro, map, gate.x, bottom + 1) && isRoadCell(ro, map, gate.x, bottom + 1) && isPassable(ro, map, inX, bottom + 1)) bottom += 1;
  const h = bottom - top + 1;
  if (h < 2 || h > 4) return [];
  const added: string[] = [];
  const used = new Set(readMapsValues(project).flatMap((mm) => (mm.events ?? []).map((e) => e.id)));
  const landings = incomingTransferLandings(project, map.id);
  for (let y = top; y <= bottom; y++) {
    if (y === source.y || (map.events ?? []).some((e) => e.x === gate.x && e.y === y)) continue;
    if (landings.has(`${gate.x},${y}`)) continue;
    let id = `${source.id}_${y - source.y > 0 ? "d" : "u"}${Math.abs(y - source.y)}`;
    for (let n = 2; used.has(id); n++) id = `${source.id}_w${n}`;
    used.add(id);
    const clone = structuredClone(source) as GameEvent;
    clone.id = id; clone.y = y;
    for (const page of clone.pages ?? []) page.id = `${id}_${page.id.replace(/^.*?_page/u, "page")}`;
    map.events = [...(map.events ?? []), clone];
    added.push(id);
  }
  return added;
}

export interface DetectedOpeningSpan {
  readonly kind: "door" | "interior-exit" | "edge-road" | "edge-gap";
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
}

/** 단일 칸 gate가 속한 연속 다중 칸 개구부(2~12칸 문·실내 출구·경계 도로·경계 개방 통로)를 읽기 전용으로 탐지한다(자동 변조 없음). */
export function detectContiguousOpeningSpan(project: Project, map: GameMap, gate: Cell): DetectedOpeningSpan | null {
  const ro = readOnlyTilesetsView(project);
  // 1) 등록된 2칸 이상 건물 문
  const entrances = buildingEntrances(ro, map);
  const hit = entrances.find((e) => e.x === gate.x && (e.y === gate.y || e.front.y === gate.y));
  if (hit) {
    let left = hit.x, right = hit.x;
    while (entrances.some((e) => e.y === hit.y && e.x === left - 1 && e.kit === hit.kit)) left -= 1;
    while (entrances.some((e) => e.y === hit.y && e.x === right + 1 && e.kit === hit.kit)) right += 1;
    const width = right - left + 1;
    if (width >= 2) return { kind: "door", x: left, y: hit.y, width, height: 1 };
  }
  const m = map as unknown as { mapRole?: string; climate?: { mode?: string } };
  const isIndoor = m.mapRole === "interior" || m.climate?.mode === "indoor" || map.tilesetId === "atlas_biome_interior";
  // 2) 실내 외벽 출구 틈
  if (isIndoor) {
    if (gate.y === map.height - 1) {
      const span = handInteriorMapExits(ro, map).find((s) => gate.x >= s.x && gate.x < s.x + s.width);
      if (span && span.width >= 2 && span.width <= 8) return { kind: "interior-exit", x: span.x, y: span.y, width: span.width, height: 1 };
    }
    if (gate.y === 0 && isPassable(ro, map, gate.x, 0)) {
      let l = gate.x, r = gate.x;
      while (l > 0 && isPassable(ro, map, l - 1, 0) && isPassable(ro, map, l - 1, 1)) l--;
      while (r + 1 < map.width && isPassable(ro, map, r + 1, 0) && isPassable(ro, map, r + 1, 1)) r++;
      if (r - l + 1 >= 2 && r - l + 1 <= 8) return { kind: "interior-exit", x: l, y: 0, width: r - l + 1, height: 1 };
    }
    if ((gate.x === 0 || gate.x === map.width - 1) && isPassable(ro, map, gate.x, gate.y)) {
      const inX = gate.x === 0 ? 1 : map.width - 2;
      let t = gate.y, b = gate.y;
      while (t > 0 && isPassable(ro, map, gate.x, t - 1) && isPassable(ro, map, inX, t - 1)) t--;
      while (b + 1 < map.height && isPassable(ro, map, gate.x, b + 1) && isPassable(ro, map, inX, b + 1)) b++;
      if (b - t + 1 >= 2 && b - t + 1 <= 8) return { kind: "interior-exit", x: gate.x, y: t, width: 1, height: b - t + 1 };
    }
    return null;
  }
  // 3) 야외 경계 도로 또는 양옆 막힌 경계 개방 통로
  const onTop = gate.y === 0, onBottom = gate.y === map.height - 1, onLeft = gate.x === 0, onRight = gate.x === map.width - 1;
  if ((!onTop && !onBottom && !onLeft && !onRight) || !isPassable(ro, map, gate.x, gate.y)) return null;
  const road = isRoadCell(ro, map, gate.x, gate.y);
  if (onTop || onBottom) {
    const inY = onTop ? 1 : map.height - 2;
    let l = gate.x, r = gate.x;
    const match = (x: number) => isPassable(ro, map, x, gate.y) && isPassable(ro, map, x, inY) && (road ? isRoadCell(ro, map, x, gate.y) : true);
    while (l > 0 && match(l - 1)) l--;
    while (r + 1 < map.width && match(r + 1)) r++;
    const w = r - l + 1;
    if (w >= 2 && w <= 12 && (road || (l > 0 && !isPassable(ro, map, l - 1, gate.y) && r + 1 < map.width && !isPassable(ro, map, r + 1, gate.y)))) {
      return { kind: road ? "edge-road" : "edge-gap", x: l, y: gate.y, width: w, height: 1 };
    }
  } else {
    const inX = onLeft ? 1 : map.width - 2;
    let t = gate.y, b = gate.y;
    const match = (y: number) => isPassable(ro, map, gate.x, y) && isPassable(ro, map, inX, y) && (road ? isRoadCell(ro, map, gate.x, y) : true);
    while (t > 0 && match(t - 1)) t--;
    while (b + 1 < map.height && match(b + 1)) b++;
    const h = b - t + 1;
    if (h >= 2 && h <= 12 && (road || (t > 0 && !isPassable(ro, map, gate.x, t - 1) && b + 1 < map.height && !isPassable(ro, map, gate.x, b + 1)))) {
      return { kind: road ? "edge-road" : "edge-gap", x: gate.x, y: t, width: 1, height: h };
    }
  }
  return null;
}

/** 이동 문을 놓은 도구가 부른다 — 문 종류(자동문·미닫이·셔터·두 짝) 애니메이션 메타를 적는다.
 *  LLM이 직접 다중 칸(explicitSpan=true)을 지정하면 코드 사후 자동 복제를 실행하지 않는다.
 *  단일 칸 호출에서는 등록된 2칸 이상 건물 문 짝(자동문·상가문)만 최소 보호하고, 도로·실내 출구·비도로 통로 폭은 LLM이 spanHint를 보고 직접 판단한다. */
export function recordDoorForGate(
  project: Project,
  map: GameMap,
  gate: Cell,
  options: { readonly explicitSpan?: boolean } = {},
): { door?: InferredMapDoor; widened: string[] } {
  const ro = readOnlyTilesetsView(project);
  const door = recordInferredMapDoor(ro, map, gate);
  if (options.explicitSpan) {
    return { ...(door ? { door } : {}), widened: [] };
  }
  if (door) return { door, widened: widenDoorTriggers(project, map, door.rect) };
  const entrances = buildingEntrances(ro, map);
  const hit = entrances.find((e) => e.x === gate.x && (e.y === gate.y || e.front.y === gate.y));
  if (hit) {
    let left = hit.x, right = hit.x;
    while (entrances.some((e) => e.y === hit.y && e.x === left - 1 && e.kit === hit.kit)) left -= 1;
    while (entrances.some((e) => e.y === hit.y && e.x === right + 1 && e.kit === hit.kit)) right += 1;
    const w = right - left + 1;
    if (w >= 2) return { widened: widenDoorTriggers(project, map, { x: left, y: hit.y, w, h: 1 }) };
  }
  return { widened: [] };
}

/**
 * 문 앞 칸 gate 의 이동 이벤트를 문에 묶는다 — 이벤트는 문 칸에 서고(막힌 칸이면 같은 층 부딪힘), 그 문으로 나오는 도착은 문 앞 칸(gate)에
 * 문을 등지고 선다. 왜: 문 앞 칸을 밟는 순간 옮기면 「문 앞에 서자마자 이동」이다(2026-10-30 사용자). 문 칸 이벤트는 문 앞에서
 * 문 쪽으로 걸어 들어갈 때만 발동하고, 런타임이 문을 열고 문간으로 한 걸음 들어간 뒤 옮긴다(project/doorEntries.ts).
 * 문: doorAt(문 앞 칸과 맞닿은 칸) 또는 gate 바로 위의 문 그림(mapDoorKinds.inferMapDoor — 통로·아치·계단 같은 문짝 없는 출구는 빼고).
 * 문 칸에 이미 다른 이벤트가 있거나 문이 없으면 null(옛 발판 그대로).
 */
export function bindGateToDoor(project: Project, map: GameMap, gate: Cell, doorAt?: Cell, ignoreIds: ReadonlySet<string> = new Set()): { door: Cell; landing: Cell; bump: boolean; direction: "up" | "down" | "left" | "right" } | null {
  const inside = (c: Cell) => c.x >= 0 && c.y >= 0 && c.x < map.width && c.y < map.height;
  let door: Cell | null = null;
  if (doorAt && inside(doorAt) && Math.abs(doorAt.x - gate.x) + Math.abs(doorAt.y - gate.y) === 1) door = doorAt;
  else if (!doorAt) {
    const inferred = inferMapDoor(readOnlyTilesetsView(project), map, gate);
    const bottom = inferred ? inferred.rect.y + inferred.rect.h - 1 : -1;
    if (inferred && inferred.kind !== "none" && bottom === gate.y - 1 && gate.x >= inferred.rect.x && gate.x < inferred.rect.x + inferred.rect.w) door = { x: gate.x, y: bottom };
  }
  if (!door) return null;
  if ((map.events ?? []).some((e) => e.x === door!.x && e.y === door!.y && !ignoreIds.has(e.id))) return null;
  const dx = gate.x - door.x, dy = gate.y - door.y;
  const direction = dy > 0 ? "down" : dy < 0 ? "up" : dx > 0 ? "right" : "left";
  return { door, landing: gate, bump: !isPassable(project, map, door.x, door.y), direction };
}

export function doorLine(door: InferredMapDoor): string {
  // 차임이 이미 걸렸으면 적는다 — 「들어갈 때 차임」 요청에 모델이 문 이벤트를 patch_event_page 로 덮어 transfer 를 지웠다(2026-10-30 asst-parity 마왕 편의점, opus·terra 둘 다).
  return `${door.kind}(${door.rect.w}×${door.rect.h}, (${door.rect.x},${door.rect.y}))${door.def?.chimeSe ? " +입점 차임(이미 켜짐 — 문 이벤트에 소리 명령을 따로 넣지 않는다)" : ""}`;
}

const KIND_KO: Record<DoorKind, string> = {
  auto: "유리 자동문(다가가면 양옆으로 미끄러져 열림)", swing: "여닫이 외짝", double: "두 짝 여닫이", slide: "미닫이(손으로)", shutter: "셔터(말려 올라감)", kit: "열림 그림 짝(타일셋 그림으로)", none: "문짝 없는 출구(연출 없음)",
};

export const SET_MAP_DOOR_TOOL: ToolDefinition = {
  name: "set_map_door",
  mode: "write",
  domains: ["map", "event"],
  fillsCurrentMapId: true,
  description: "맵의 문 하나가 어떻게 열리는지(종류)와 크기를 적는다 — 런타임이 그 문 그림 전체(여러 칸)를 그 종류대로 연다. "
    + "kind: auto(편의점·역·맨션 로비 유리 자동문 — 다가가면 양옆으로 미끄러져 열리고 떠나면 닫힘, 들어갈 때 연출이 겹치지 않음) · swing(여닫이 외짝, 1×1·1×2) · "
    + "double(두 짝 여닫이 — 성문·대문·교회 문, 2×1·2×2, 두 짝이 같이 열림) · slide(손으로 여는 미닫이·격자문·장지) · shutter(셔터·롤업, 말려 올라감) · "
    + "none(통로·아치 — 문짝 없음, 연출 끔) · detect(생략과 같다 — 그림 이름표·조립 부품에서 종류와 크기를 추론). "
    + "x,y = 문 그림의 아무 칸이나 문 바로 아래 문 앞 칸(이동 발판 칸). width/height = 문 그림 칸 수(생략하면 그림에서 추론: 일체형 가게 정면 문 2×2, 찍힌 문 키트 크기, 같은 이름표가 이어진 폭, 윗칸이 벽이면 높이 2). "
    + "문짝 사각형(문틀 안쪽)은 런타임이 그림에서 잰다. 넓은 문(2칸 이상)인데 이동 발판이 한 칸뿐이면 같은 줄 다른 문 칸에도 같은 발판을 복제한다(widenTrigger:false 로 끈다). "
    + "chime:true = 주인공이 열 때 편의점 입점 차임(편의점 가게 정면은 기본 켬). openSe/closeSe = 소리 리소스 id. "
    + "link_jp_city_interior·create_transfer_pair·link_maps 는 자동문·미닫이·셔터·두 짝 문을 스스로 적는다 — 결과가 틀렸을 때(예: 일반 문인데 자동문으로 열림) 이 도구로 kind 를 바로잡는다. 열림 그림 짝이 있는 문(던전 문 등)은 적지 않아도 그 그림으로 열린다.",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string", description: "맵 id. 생략하면 지금 보는 맵" },
      x: { type: "integer", minimum: 0, description: "문 그림 칸 또는 문 앞 칸 x" },
      y: { type: "integer", minimum: 0, description: "문 그림 칸 또는 문 앞 칸 y" },
      kind: { type: "string", enum: [...DOOR_KINDS.filter((k) => k !== "kit"), "detect"], description: "문 종류. 생략·detect = 그림에서 추론" },
      width: { type: "integer", minimum: 1, maximum: 4, description: "문 그림 폭(칸). 생략 = 추론" },
      height: { type: "integer", minimum: 1, maximum: 4, description: "문 그림 높이(칸). 생략 = 추론(윗칸이 벽이면 2)" },
      hinge: { type: "string", enum: ["left", "right"], description: "외짝 여닫이 경첩 쪽. 생략 = left" },
      chime: { type: "boolean", description: "자동문: 주인공이 열 때 입점 차임" },
      openSe: { type: "string", description: "여는 소리 리소스 id(생략 = 종류 기본)" },
      closeSe: { type: "string", description: "닫는 소리 리소스 id(자동문)" },
      widenTrigger: { type: "boolean", description: "넓은 문의 이동 발판을 문 폭만큼 넓힌다. 기본 true" },
    },
    required: ["x", "y"],
    additionalProperties: false,
  },
  run(draft, args): ToolExecResult {
    const mapId = typeof args.mapId === "string" && args.mapId.trim() ? args.mapId.trim() : "";
    if (!mapId) throw new ToolError("mapId 가 없고 지금 보는 맵도 없다", { code: "map-not-found" });
    const map = requireMap(draft, mapId);
    const at = { x: Number(args.x), y: Number(args.y) };
    if (!(at.x >= 0 && at.y >= 0 && at.x < map.width && at.y < map.height)) throw new ToolError(`(${at.x},${at.y}) 는 맵 밖이다`, { code: "invalid-args", mapId });
    const wanted = typeof args.kind === "string" && args.kind !== "detect" ? (args.kind as DoorKind) : undefined;
    const inferred = inferMapDoor(draft, map, at, {
      ...(wanted ? { kind: wanted } : {}),
      ...(Number.isInteger(args.width) ? { width: Number(args.width) } : {}),
      ...(Number.isInteger(args.height) ? { height: Number(args.height) } : {}),
      ...(args.hinge === "left" || args.hinge === "right" ? { hinge: args.hinge } : {}),
      ...(typeof args.chime === "boolean" ? { chime: args.chime } : {}),
      ...(typeof args.openSe === "string" && args.openSe ? { openSe: args.openSe } : {}),
      ...(typeof args.closeSe === "string" && args.closeSe ? { closeSe: args.closeSe } : {}),
    });
    if (!inferred) {
      throw new ToolError(`(${at.x},${at.y}) 와 그 윗칸에 문 그림이 없다 — 문 그림 칸(또는 문 바로 아래 칸)을 주거나 kind 와 width/height 를 함께 준다`, { code: "not-a-door", mapId, x: at.x, y: at.y });
    }
    if (!inferred.def) {
      const removed = removeMapDoorsOver(map, inferred.rect);
      return {
        summary: `${map.name} (${inferred.rect.x},${inferred.rect.y}) ${inferred.rect.w}×${inferred.rect.h} 문: ${KIND_KO[inferred.kind]} — ${inferred.reason}${removed ? ` · 적혀 있던 문 정의 ${removed}개를 지웠다` : ""}`,
        data: { mapId, kind: inferred.kind, rect: inferred.rect, door: null },
      };
    }
    upsertMapDoor(map, inferred.def);
    const widened = args.widenTrigger === false ? [] : widenDoorTriggers(draft, map, inferred.rect);
    const kindName = doorKindName(inferred.def);
    return {
      summary: `${map.name} 문 (${inferred.rect.x},${inferred.rect.y}) ${inferred.rect.w}×${inferred.rect.h} = ${KIND_KO[kindName]} — ${inferred.reason}${inferred.def.chimeSe ? " · 입점 차임" : ""}${widened.length ? ` · 이동 발판을 문 폭만큼 넓혔다(${widened.join(", ")})` : ""}`,
      data: { mapId, kind: kindName, rect: inferred.rect, door: inferred.def, widenedEventIds: widened },
    };
  },
};

export const MAP_DOOR_TOOLS: readonly ToolDefinition[] = [SET_MAP_DOOR_TOOL];
