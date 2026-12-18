// 조수 v2 — 손 도트 실내 방 구획 측정(roomAt·roomBarePct)·킷 ID 조회(handObjectKitId)·도달 검사(access).
// 자동 방 채우기(dress_room)는 비활성화되었다(#5735) — 기물은 spec.layout · review_layout · edit_place layoutPatch 로 직접 배치한다.
import { isPassable } from "@/project/collision";
import type { GameMap, Project } from "@/project/types";
import { startCell } from "../../judge/machineChecks";
import { terrainReachability } from "@/project/terrainReachability";
import type { BuildRun } from "../../shared/types";

const HAND_LAYOUT_ROOM_TAG = "hand-layout-room";
/** 방 빈 바닥 목표(방 바닥 칸 대비 2×2 맨바닥 덩이 %). */
export const DRESS_ROOM_TARGET = 30;

export type RoomRect = { readonly name: string; readonly x0: number; readonly y0: number; readonly x1: number; readonly y1: number };

/** 방 = 손 도트 방 구획(location). at 칸이 든 것, 없으면 undefined. */
export function roomAt(map: GameMap, at: { x: number; y: number }): RoomRect | undefined {
  const hit = (map.locations ?? []).filter((l) => (l.tags ?? []).includes(HAND_LAYOUT_ROOM_TAG))
    .filter((l) => at.x >= l.x && at.x < l.x + l.w && at.y >= l.y && at.y < l.y + l.h)
    .sort((a, b) => a.w * a.h - b.w * b.h)[0];
  return hit ? { name: hit.name, x0: hit.x, y0: hit.y, x1: hit.x + hit.w - 1, y1: hit.y + hit.h - 1 } : undefined;
}

function freeFloor(project: Project, map: GameMap, x: number, y: number): boolean {
  if (x < 0 || y < 0 || x >= map.width || y >= map.height) return false;
  const i = y * map.width + x;
  return isPassable(project, map, x, y) && (map.lowerOverlayTiles?.[i] ?? -1) < 0 && (map.upperTiles[i] ?? -1) < 0
    && (map.upperOverlayTiles?.[i] ?? -1) < 0 && !(map.events ?? []).some((e) => e.x === x && e.y === y);
}

/** 방 빈 바닥 % — 2×2 이상 맨바닥 덩이에 드는 칸 ÷ 방 바닥 칸(bareFloor.ts 와 같은 눈, 방 하나만). */
export function roomBarePct(project: Project, map: GameMap, room: RoomRect): number {
  const w = room.x1 - room.x0 + 1, h = room.y1 - room.y0 + 1;
  const free = (x: number, y: number) => freeFloor(project, map, room.x0 + x, room.y0 + y);
  const tileset = project.tilesets[map.tilesetId];
  let floor = 0;
  const bare = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const lower = map.lowerTiles[(room.y0 + y) * map.width + room.x0 + x] ?? -1;
    const pass = lower >= 0 ? tileset?.passability?.[lower] : undefined;
    if (pass && (pass.up || pass.down || pass.left || pass.right)) floor++;
  }
  for (let y = 0; y + 1 < h; y++) for (let x = 0; x + 1 < w; x++) {
    if (free(x, y) && free(x + 1, y) && free(x, y + 1) && free(x + 1, y + 1)) bare[y * w + x] = bare[y * w + x + 1] = bare[(y + 1) * w + x] = bare[(y + 1) * w + x + 1] = 1;
  }
  let n = 0;
  for (const b of bare) n += b;
  return floor ? Math.round((100 * n) / floor) : 0;
}

/**
 * 손 도트 부품 id → 그 칩셋의 킷 id. 칩셋마다 머리가 다르다: 손 도트 v5 는 hand-interior:<id>, modern_city 는 mc-in-<id>
 * (또는 mc-in-opus-<id>).
 */
export function handObjectKitId(project: Project, tilesetId: string, id: string): string | undefined {
  const kits = project.tilesets[tilesetId]?.structureKits ?? [];
  for (const k of [`hand-interior:${id}`, `mc-in-${id}`, `mc-in-opus-${id}`, id]) if (kits.some((kit) => kit.id === k)) return k;
  return kits.filter((kit) => kit.id.endsWith(`:${id}`) || kit.id.endsWith(`-${id}`)).sort((a, b) => a.id.length - b.id.length)[0]?.id;
}

/** 걸어서 닿는 정도: 닿지 못하는 걸을 칸 수 + 손이 닿지 않게 된 이벤트 수. 놓기 전보다 늘면 그 가구는 되돌린다. */
export function access(project: Project, mapId: string): { stranded: number; cutOff: number } {
  const map = project.maps[mapId]!;
  const start = startCell(project, map);
  if (!start) return { stranded: Infinity, cutOff: Infinity };
  const reach = terrainReachability(project, map, start);
  let stranded = 0;
  for (let y = 0; y < map.height; y++) for (let x = 0; x < map.width; x++) if (isPassable(project, map, x, y) && !reach[y * map.width + x]) stranded++;
  const touch = (x: number, y: number) => x >= 0 && y >= 0 && x < map.width && y < map.height && !!reach[y * map.width + x];
  const cutOff = (map.events ?? []).filter((e) => !touch(e.x, e.y) && !touch(e.x + 1, e.y) && !touch(e.x - 1, e.y) && !touch(e.x, e.y + 1) && !touch(e.x, e.y - 1)).length;
  return { stranded, cutOff };
}

interface DressRoomResult { readonly ok: boolean; readonly summary: string; readonly placed: readonly string[]; readonly before: number; readonly after: number }

/** 자동 방 채우기(dress_room)는 비활성화되었다 — review_layout 또는 edit_place layoutPatch 로 기물을 직접 배치한다. */
export function dressRoom(run: BuildRun, mapId: string, at: { x: number; y: number }, _purpose: string, _target = DRESS_ROOM_TARGET): DressRoomResult {
  const map0 = run.ctx.project.maps[mapId];
  const room = map0 ? roomAt(map0, at) : undefined;
  const before = map0 && room ? roomBarePct(run.ctx.project, map0, room) : 0;
  return {
    ok: false,
    summary: `자동 방 채우기(dress_room)는 비활성화되었습니다 — review_layout 또는 edit_place({patch:{mapId:"${mapId}", layoutPatch:{add_objects/add_wall_items}}})로 기물을 직접 배치하세요.`,
    placed: [],
    before,
    after: before,
  };
}
