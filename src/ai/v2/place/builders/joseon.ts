// 조수 v2 조선(바람의나라풍) 장소 빌더 — 「조선·한양·사극·고려」 요청의 마을·실내·사냥터·동굴을 joseon_baram 으로 짓는다.
//
// 2026-12-01 탈빌더 방향: 야외 마을·거리는 정적 스냅샷을 복붙하지 않고 모델이 spec.villageCanvas(곡선 길·강·연못·건물·담장·소품)로
// 직접 설계하며, 실내 방·동굴·명시적 기준 장소(국내성 등)만 import_region_reference 로 가져온다.
import { isBlankMap } from "@/editor/tools/mapEmptiness";
import { askedPlaceTarget } from "../placeTarget";
import { prepareTool } from "@/editor/tools/asyncToolRunner";
import { isPassable } from "@/project/collision";
import type { GameMap, Project } from "@/project/types";
import { joseonDoorsOfMap } from "@/editor/tools/joseonInteriorLink";
import { placeStyleOf, presetOf, presetLine, unknownPreset, type PlacePreset } from "../placeStyles";
import type { BuildRun, PlaceBuildResult, PlaceBuilder, PlaceRecord, PlaceSpec } from "../../shared/types";

export const JOSEON_TILESET_ID = "joseon_baram";

/** 모델이 직접 좌표·곡선 길·강·건물·소품을 쓴 평면 캔버스 배치가 왔는가(탈빌더 경로). */
export function hasVillageCanvas(spec: PlaceSpec): boolean {
  const c = spec.villageCanvas;
  return !!c && typeof c === "object" && Array.isArray(c.surfaces) && Array.isArray(c.buildings) && (c.surfaces.length > 0 || c.buildings.length > 0);
}

/** 조선 야외 마을·거리 요청이 정적 스냅샷 판(preset)을 명시하지 않았고 아직 캔버스 배치도 안 줬는가 — make_place 가 카탈로그와 함께 한 번 되돌려 보내 직접 설계하게 한다. */
export function wantsJoseonCanvas(spec: PlaceSpec): boolean {
  return (spec.type === "village" || spec.type === "street") && placeStyleOf(spec) === "joseon" && !hasVillageCanvas(spec) && !presetOf(spec.preset, JOSEON_OUTDOOR_PRESETS);
}

type Pick = { readonly id: string; readonly label: string };
const VILLAGE: Pick = { id: "joseon-v20-64x56", label: "조선 마을 20호" };
const GUNGNAE: Pick = { id: "gungnae-96x96", label: "국내성(성곽 도성)" };
const GUNGNAE_FULL: Pick = { id: "gungnae-full-200x208", label: "국내성 원작 규모(큰 도성)" };
const FIELD: Pick = { id: "joseon-field-96x96", label: "조선 사냥터" };
const CAVE: Pick = { id: "joseon-cave-48x48", label: "조선 동굴" };
const HOUSE: Pick = { id: "joseon-in-house-15x15", label: "조선 민가 실내" };

/** 모델이 고르는 판(spec.preset) — 바깥(village·street). 없으면 요청 열쇠 해시로 마을 20호·국내성 중 하나(게임마다 다른 마을, 같은 요청은 같은 마을). */
export const JOSEON_OUTDOOR_PRESETS: readonly (PlacePreset & { readonly place: Pick })[] = [
  { id: "village", about: "village of 20 households", place: VILLAGE },
  { id: "gungnae", about: "walled capital Gungnae-seong", place: GUNGNAE },
  { id: "gungnae-full", about: "the full-size walled capital, very large", place: GUNGNAE_FULL },
  { id: "field", about: "hunting ground / open field", place: FIELD },
];
/** 동굴·던전 판 — 없으면 동굴. */
export const JOSEON_WILD_PRESETS: readonly (PlacePreset & { readonly place: Pick })[] = [
  { id: "cave", about: "Joseon cave", place: CAVE },
  { id: "field", about: "hunting ground", place: FIELD },
];
/** 실내 방 판 — spec.preset(첫 방)·zones[].kind(둘째 방부터, 마을 구역의 들어갈 집)에 같은 id 를 쓴다. 없으면 민가. */
export const JOSEON_ROOM_PRESETS: readonly (PlacePreset & { readonly place: Pick })[] = [
  { id: "house", about: "commoner house", place: HOUSE },
  { id: "inn", about: "jumak tavern", place: { id: "joseon-in-inn-22x16", label: "조선 주막 실내" } },
  { id: "office", about: "government office (포도청·동헌)", place: { id: "joseon-in-office-17x15", label: "조선 관아 실내" } },
  { id: "smith", about: "smithy", place: { id: "joseon-in-smith-12x10", label: "조선 대장간 실내" } },
  { id: "pharmacy", about: "apothecary", place: { id: "joseon-in-pharmacy-12x10", label: "조선 약방 실내" } },
  { id: "school", about: "seodang village school", place: { id: "joseon-in-school-16x14", label: "조선 서당 실내" } },
  { id: "throne", about: "palace throne hall", place: { id: "joseon-in-throne-24x24", label: "조선 궁 어좌전" } },
  { id: "bedchamber", about: "royal bedchamber", place: { id: "joseon-in-bedchamber-16x14", label: "조선 궁 침전" } },
  { id: "corridor", about: "palace cloister", place: { id: "joseon-in-corridor-34x10", label: "조선 궁 회랑" } },
  { id: "library", about: "palace archive", place: { id: "joseon-in-library-20x12", label: "조선 궁 서고" } },
];
const SETTLEMENTS: readonly Pick[] = [VILLAGE, GUNGNAE];

/** 요청 원문 해시(make_place 가 hints.requestKey 로 넣는다) — 없으면 장소 이름 해시. 판마다 같은 요청은 같은 값. */
export function stableHash(text: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) { h ^= text.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
  return h >>> 0;
}
const requestKeyOf = (spec: PlaceSpec): number => typeof spec.hints?.requestKey === "number" ? spec.hints.requestKey : stableHash(spec.name);

/** 방 판 id 하나 → 등록 방(없으면 undefined). */
function roomFor(kind: string | undefined): Pick | undefined {
  return presetOf(kind, JOSEON_ROOM_PRESETS)?.place;
}

/** 명세 → 가져올 등록 장소. 판은 spec.preset 만 본다 — 이름·테마 낱말로 고르지 않는다. */
export function joseonPlaceFor(spec: PlaceSpec): Pick {
  if (spec.type === "cave" || spec.type === "dungeon") return presetOf(spec.preset, JOSEON_WILD_PRESETS)?.place ?? CAVE;
  if (spec.type === "village" || spec.type === "street") return presetOf(spec.preset, JOSEON_OUTDOOR_PRESETS)?.place ?? SETTLEMENTS[requestKeyOf(spec) % SETTLEMENTS.length]!;
  return roomFor(spec.preset) ?? HOUSE;
}

const wantsMarket = (spec: PlaceSpec): boolean => (spec.features ?? []).some((f) => String(f).trim().toLowerCase() === "market");

const presetsOfType = (spec: PlaceSpec) => spec.type === "cave" || spec.type === "dungeon" ? JOSEON_WILD_PRESETS : spec.type === "village" || spec.type === "street" ? JOSEON_OUTDOOR_PRESETS : JOSEON_ROOM_PRESETS;

/** 들어오는 칸: 지도 아래 가운데에서 가장 가까운 걸을 수 있는 칸(실내는 출입문 안쪽, 마을은 남쪽 길). */
function entranceOf(project: Project, map: GameMap): { x: number; y: number } {
  let best: { x: number; y: number; d: number } | undefined;
  const cx = Math.floor(map.width / 2);
  for (let y = map.height - 1; y >= 0; y--) {
    for (let x = 0; x < map.width; x++) {
      if (!isPassable(project, map, x, y)) continue;
      const d = (map.height - 1 - y) * 3 + Math.abs(x - cx);
      if (!best || d < best.d) best = { x, y, d };
    }
    if (best && map.height - 1 - y > 4) break;
  }
  return best ? { x: best.x, y: best.y } : { x: cx, y: Math.floor(map.height / 2) };
}

/** 지을 자리: 다시 짓기는 그 맵, 명세 mapId 는 그 id(없으면 새 맵 id 로), 아니면 빈 지금 맵·빈 시작 맵을 같은 id 로 다시 쓴다. */
/** 첫 방 안에서 다른 방으로 가는 자리: 걸을 수 있고 벽(막힌 칸)에 붙은 칸 중 들어오는 칸에서 먼 순, 서로 3칸 넘게 떨어지게. */
function backSpots(project: Project, map: GameMap, entrance: { x: number; y: number }, count: number): { x: number; y: number }[] {
  const cells: { x: number; y: number; d: number }[] = [];
  for (let y = 1; y < map.height - 1; y++) for (let x = 1; x < map.width - 1; x++) {
    if (!isPassable(project, map, x, y)) continue;
    const wall = !isPassable(project, map, x, y - 1); // 북벽(또는 벽에 붙은 가구) 바로 아래 — 지나는 길 한가운데가 아니게
    if (!wall) continue;
    cells.push({ x, y, d: Math.abs(x - entrance.x) + Math.abs(y - entrance.y) });
  }
  cells.sort((a, b) => b.d - a.d || a.y - b.y || a.x - b.x);
  const out: { x: number; y: number }[] = [];
  for (const c of cells) {
    if (out.length >= count) break;
    if (out.every((o) => Math.abs(o.x - c.x) + Math.abs(o.y - c.y) > 3)) out.push({ x: c.x, y: c.y });
  }
  return out;
}

function target(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): { reuse?: string; newId?: string; refuse?: string } {
  const project = run.ctx.project;
  const own = previous?.result.mapIds[0] ?? spec.mapId;
  if (own) {
    const map = project.maps[own];
    if (!map) return { newId: own };
    if (isBlankMap(map) || (previous && map.events.length === 0)) return { reuse: own };
    if (previous) return { refuse: `${map.name} 에 이미 이벤트·사람 ${map.events.length}개가 있어 다시 짓지 않는다 — 다시 지으면 다 지워진다. 남은 문제는 add_people·move_event·stamp_object 로 고치거나 보고에 적는다.` };
    return {};
  }
  for (const id of askedPlaceTarget(spec) === "new" ? [] : [run.ctx.currentMapId, project.startMapId]) {
    const map = id ? project.maps[id] : undefined;
    if (map && isBlankMap(map)) return { reuse: map.id };
  }
  return {};
}

const DOOR_ROOM_PREFER: Readonly<Record<string, readonly string[]>> = {
  "joseon-in-inn-22x16": ["jumak", "inn"],
  "joseon-in-school-16x14": ["seodang", "seowon"],
  "joseon-in-office-17x15": ["gwanah", "giwa_house_6", "giwa_house_5"],
  "joseon-in-smith-12x10": ["smith"],
};

/** 마을·도성 구역(zones)에 대응하는 실내 방을 가져와 어울리는 건물 문과 link_joseon_interior 로 잇는다. */
function linkJoseonZoneDoors(
  run: BuildRun,
  spec: PlaceSpec,
  mapId: string,
  extraIds: string[],
  warnings: string[],
): string[] {
  const linked: string[] = [];
  const doors = [...joseonDoorsOfMap(run.ctx.project.maps[mapId]!)];
  const used = new Set<string>();
  for (const zone of spec.zones ?? []) {
    const room = roomFor(zone.kind);
    if (!room) continue;
    const free = doors.filter((d) => !used.has(`${d.door[0]},${d.door[1]}`));
    const prefs = DOOR_ROOM_PREFER[room.id];
    const door = (prefs ? free.find((d) => prefs.some((p) => d.piece.includes(p))) : undefined) ?? free[0];
    if (!door) { warnings.push(`「${zone.purpose ?? zone.kind}」을 이을 건물 문이 남지 않았다`); continue; }
    used.add(`${door.door[0]},${door.door[1]}`);
    const link = run.call("link_joseon_interior", { mapId, door: { x: door.door[0], y: door.door[1] }, place: room.id, name: `${spec.name} · ${zone.purpose?.trim() || room.label}` });
    const roomId = (link.data as { interiorMapId?: string } | undefined)?.interiorMapId;
    if (!link.ok || !roomId) { warnings.push(`「${room.label}」 잇기 실패: ${String(link.summary ?? "").slice(0, 160)}`); continue; }
    extraIds.push(roomId);
    linked.push(`${door.name} 문 (${door.door[0]},${door.door[1]}) → ${room.label}`);
  }
  return linked;
}

function buildFromCanvas(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): PlaceBuildResult {
  const first = run.calls.length;
  const warnings: string[] = [];
  const canvas = spec.villageCanvas!;
  const where = target(run, spec, previous);
  if (where.refuse) return { ok: false, mapIds: previous?.result.mapIds ?? [], summary: where.refuse, warnings, missingArt: [], calls: [], state: previous?.result.state };
  const reuse = where.reuse;
  const existingMap = reuse ? run.ctx.project.maps[reuse] : undefined;
  let reuseId: string | undefined;
  let spare: string | undefined;
  // 빈 시작 맵이 다른 칩셋이면 같은 id 로 다시 쓸 수 있게 비운다(같은 joseon_baram 이면 in-place 재사용).
  if (reuse && existingMap && existingMap.tilesetId !== JOSEON_TILESET_ID) {
    const tmp = run.call("create_map", { name: "임시", width: 3, height: 3, tilesetId: existingMap.tilesetId });
    spare = tmp.ok ? (tmp.data as { mapId?: string } | undefined)?.mapId : undefined;
    const removed = run.call("remove_map", { mapId: reuse });
    if (removed.ok) reuseId = reuse;
    else warnings.push(`빈 맵 ${reuse} 를 비우지 못해 새 맵에 지었다(${String(removed.summary ?? "").slice(0, 120)})`);
  }
  const sameTsReuse = reuse && existingMap && existingMap.tilesetId === JOSEON_TILESET_ID ? reuse : undefined;
  const res = run.call("lay_village_canvas", {
    canvas: { ...canvas, tilesetId: JOSEON_TILESET_ID },
    tilesetId: JOSEON_TILESET_ID,
    name: spec.name,
    ...(sameTsReuse ? { mapId: sameTsReuse } : reuseId ?? where.newId ? { id: reuseId ?? where.newId } : {}),
  });
  if (spare && run.ctx.project.maps[spare]) run.call("remove_map", { mapId: spare });
  const data = (res.data ?? {}) as {
    mapId?: string;
    entrance?: { x: number; y: number } | null;
    doors?: readonly { piece: string; name: string; door: readonly [number, number]; step: readonly [number, number]; front: readonly [number, number] }[];
    stats?: { buildingsCount?: number; doorsReachable?: number; doorsTotal?: number; bareGrassPct?: number };
  };
  const mapId = data.mapId;
  if (!res.ok || !mapId || !run.ctx.project.maps[mapId]) {
    return { ok: false, mapIds: [], summary: `조선 마을 캔버스 시공 실패: ${String(res.summary ?? "").slice(0, 300)}`, warnings, missingArt: [], calls: run.calls.slice(first) };
  }
  warnings.push(...(res.warnings ?? []));
  const project = run.ctx.project;
  const map = project.maps[mapId]!;
  const ent = data.entrance ?? entranceOf(project, map);
  if ((reuseId ?? sameTsReuse) && (reuseId ?? sameTsReuse) === project.startMapId) {
    run.call("set_start_position", { mapId, x: ent.x, y: ent.y });
  }
  const extraIds: string[] = [];
  const linked = linkJoseonZoneDoors(run, spec, mapId, extraIds, warnings);
  const entrance = project.startMapId === mapId && project.startPos ? { mapId, x: project.startPos.x, y: project.startPos.y } : { mapId, x: ent.x, y: ent.y };
  // build_places(실내 문 자동 연결)와 hints.door 가 이 맵의 건물 문을 읽을 수 있게 state.doors 를 남긴다.
  const rawDoors = data.doors?.length
    ? data.doors
    : joseonDoorsOfMap(map).map((d) => ({ piece: d.piece, name: d.name, door: d.door, step: d.step, front: d.step }));
  const doors = rawDoors.map((d) => ({
    x: d.front[0],
    y: d.front[1],
    door: d.door,
    front: d.front,
    kit: `${d.piece} ${d.name}`.trim(),
    label: d.name,
  }));
  const doorSummary = doors.length
    ? ` — 건물 문: ${doors.slice(0, 8).map((d) => `${d.label} door(${d.door[0]},${d.door[1]}) front(${d.front[0]},${d.front[1]})`).join(", ")}${doors.length > 8 ? ` 외 ${doors.length - 8}곳` : ""}`
    : "";
  const s = data.stats ?? {};
  return {
    ok: true,
    mapIds: [mapId, ...extraIds],
    entrance,
    summary: `${spec.name}: 조선 칩셋(joseon_baram) 직접 설계 캔버스 (${map.width}×${map.height}, 건물 ${s.buildingsCount ?? 0}채, 문 도달 ${s.doorsReachable ?? 0}/${s.doorsTotal ?? 0}, 빈풀 ${s.bareGrassPct ?? 0}%)${doorSummary}${linked.length ? ` + 들어갈 수 있는 집 ${linked.join(", ")}` : ""}`,
    warnings,
    missingArt: [],
    calls: run.calls.slice(first),
    state: { canvas: true, tilesetId: JOSEON_TILESET_ID, doors },
  };
}

function build(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): PlaceBuildResult {
  if ((spec.type === "village" || spec.type === "street" || spec.type === "cave" || spec.type === "dungeon") && hasVillageCanvas(spec)) {
    return buildFromCanvas(run, spec, previous);
  }
  const first = run.calls.length;
  const warnings: string[] = [];
  const pick = joseonPlaceFor(spec);
  const where = target(run, spec, previous);
  if (where.refuse) return { ok: false, mapIds: previous?.result.mapIds ?? [], summary: where.refuse, warnings, missingArt: [], calls: [], state: previous?.result.state };
  const reuse = where.reuse;
  // 빈 시작 맵(다른 칩셋)을 같은 id 로 다시 쓴다 — 시작 위치·맵 트리가 그대로 이어진다. 맵이 하나뿐이면 지울 수 없어 임시 맵을 둔다.
  let reuseId: string | undefined;
  let spare: string | undefined;
  if (reuse) {
    const tmp = run.call("create_map", { name: "임시", width: 3, height: 3, tilesetId: run.ctx.project.maps[reuse]!.tilesetId });
    spare = tmp.ok ? (tmp.data as { mapId?: string } | undefined)?.mapId : undefined;
    const removed = run.call("remove_map", { mapId: reuse });
    if (removed.ok) reuseId = reuse;
    else warnings.push(`빈 맵 ${reuse} 를 비우지 못해 새 맵에 지었다(${String(removed.summary ?? "").slice(0, 120)})`);
  }
  const res = run.call("import_region_reference", { id: pick.id, name: spec.name, ...(reuseId ?? where.newId ? { newMapId: reuseId ?? where.newId } : {}) });
  if (spare && run.ctx.project.maps[spare]) run.call("remove_map", { mapId: spare });
  const mapId = (res.data as { mapId?: string } | undefined)?.mapId;
  if (!res.ok || !mapId || !run.ctx.project.maps[mapId]) {
    return { ok: false, mapIds: [], summary: `조선 장소 「${pick.label}」 가져오기 실패: ${String(res.summary ?? "").slice(0, 300)}`, warnings, missingArt: [], calls: run.calls.slice(first) };
  }
  if (reuseId && reuseId === run.ctx.project.startMapId) {
    const map = run.ctx.project.maps[mapId]!;
    const ent = entranceOf(run.ctx.project, map);
    run.call("set_start_position", { mapId, x: ent.x, y: ent.y });
  }
  const missingArt: string[] = [];
  const extraIds: string[] = [];
  const unknown = unknownPreset(spec.preset, presetsOfType(spec));
  if (unknown) warnings.push(`preset «${unknown}» is not a Joseon ${spec.type} preset — built the default. Presets: ${presetLine(presetsOfType(spec))}`);
  // 장터 좌판: features 에 market 을 적었을 때만(이름·테마 낱말로 고르지 않는다).
  if ((spec.type === "village" || spec.type === "street") && wantsMarket(spec)) {
    const market = run.call("dress_joseon_market", { mapId });
    if (!market.ok) warnings.push(`장터 좌판을 앉히지 못했다: ${String(market.summary ?? "").slice(0, 160)}`);
  }
  // 마을·도성의 구역이 방을 말하면(주막·관아·약방·서당…) 등록 방을 가져와 건물 문과 link_joseon_interior 로 잇는다.
  const linked = (spec.type === "village" || spec.type === "street")
    ? linkJoseonZoneDoors(run, spec, mapId, extraIds, warnings)
    : [];
  // 방 여러 개(주막 + 뒷방): 둘째 구역부터 등록 방을 새 맵으로 가져와 첫 방 안쪽 자리와 create_transfer_pair 로 잇는다.
  const rooms: string[] = [pick.label];
  if (spec.type === "interior" && (spec.zones?.length ?? 0) > 1) {
    const main = run.ctx.project.maps[mapId]!;
    const spots = backSpots(run.ctx.project, main, entranceOf(run.ctx.project, main), spec.zones!.length - 1);
    for (const [i, zone] of spec.zones!.slice(1).entries()) {
      const label = zone.purpose?.trim() || zone.kind;
      const room = roomFor(zone.kind) ?? HOUSE;
      const spot = spots[i];
      if (!spot) { warnings.push(`「${label}」을 이을 자리를 첫 방에서 찾지 못해 짓지 않았다`); continue; }
      const sub = run.call("import_region_reference", { id: room.id, name: `${spec.name} · ${label}` });
      const subId = (sub.data as { mapId?: string } | undefined)?.mapId;
      if (!sub.ok || !subId || !run.ctx.project.maps[subId]) { warnings.push(`「${label}」(${room.label}) 가져오기 실패: ${String(sub.summary ?? "").slice(0, 120)}`); continue; }
      const subEnt = entranceOf(run.ctx.project, run.ctx.project.maps[subId]!);
      const link = run.call("create_transfer_pair", { a: { mapId, x: spot.x, y: spot.y }, b: { mapId: subId, x: subEnt.x, y: subEnt.y } });
      if (!link.ok) warnings.push(`「${label}」 잇기 실패: ${String(link.summary ?? "").slice(0, 120)}`);
      extraIds.push(subId);
      rooms.push(`${label}=${room.label}${link.ok ? `(첫 방 ${spot.x},${spot.y} 에서 이어짐)` : ""}`);
    }
  }
  const anchors = (spec.zones ?? []).flatMap((z) => z.anchors ?? []);
  if (anchors.length) warnings.push(`주인공 물건(${anchors.join("·")})은 등록 방의 가구 그대로다 — 하나하나 놓지 않았다.`);
  const project = run.ctx.project;
  const map = project.maps[mapId]!;
  const entrance = project.startMapId === mapId && project.startPos ? { mapId, x: project.startPos.x, y: project.startPos.y } : { mapId, ...entranceOf(project, map) };
  return {
    ok: true,
    mapIds: [mapId, ...extraIds],
    entrance,
    summary: `${spec.name}: 조선 칩셋(joseon_baram) 등록 장소 「${pick.label}」 (${map.width}×${map.height})${rooms.length > 1 ? ` + 이어진 방 ${rooms.slice(1).join(", ")}` : ""}${linked.length ? ` + 들어갈 수 있는 집 ${linked.join(", ")}` : ""}`,
    warnings,
    missingArt,
    calls: run.calls.slice(first),
    state: { referenceId: pick.id },
  };
}

export const JOSEON_BUILDER: PlaceBuilder = {
  id: "joseon",
  accepts: (spec) => placeStyleOf(spec) === "joseon",
  prepare: async (spec) => {
    const rooms = spec.type === "interior" ? (spec.zones ?? []).slice(1).map((z) => (roomFor(z.kind) ?? HOUSE).id)
      : spec.type === "village" || spec.type === "street" ? (spec.zones ?? []).flatMap((z) => roomFor(z.kind)?.id ?? []) : [];
    const base = hasVillageCanvas(spec) || wantsJoseonCanvas(spec) ? [] : [joseonPlaceFor(spec).id];
    const ids = new Set([...base, ...rooms]);
    await Promise.all([...ids].map((id) => prepareTool("import_region_reference", { id })));
  },
  build,
};

export const JOSEON_CARD = "[Joseon style:joseon] Put style:\"joseon\" for any Joseon / Hanyang / historical-drama / Goryeo place — the code does not read names for this. " +
  "For ALL outdoor Joseon maps (village, street, port, temple, market, hunting ground): static outdoor snapshot copying is DISABLED by default — omit spec.preset and author a unique map yourself in spec.villageCanvas (your 28-autotile + 580-kit catalog and reference composition patterns follow below / on first call; vary terrain, curved roads, rivers, bridges, wallRings, L/U hanok, multi-story inns, markets, docks, temples, or hunting wilds to fit the story). " +
  `Static reference snapshots (use spec.preset ONLY if the user explicitly asks to load that exact reference map): ${presetLine(JOSEON_OUTDOOR_PRESETS)}; zones[].kind = a room preset id makes a building enterable (linked automatically to a door). ` +
  `interior presets (first room; extra rooms = zones[1..].kind): ${presetLine(JOSEON_ROOM_PRESETS)} (no preset = house). cave/dungeon presets: ${presetLine(JOSEON_WILD_PRESETS)} (or author custom wilds/cave entrance in spec.villageCanvas).`;
