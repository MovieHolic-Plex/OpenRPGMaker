// 조수 v2 마법 학교(해리포터풍) 빌더 — style wizarding 명세의 방·야외를 wizarding_world v2/v4 구성기·방 프로그램으로 짓는다.
// 어느 방·야외 판인지는 모델이 고른 spec.preset·zones[].kind(WIZARDING_ROOM_PRESETS·WIZARDING_OUTDOOR_PRESETS)로만 정한다(2026-11-30 낱말 고르기 걷어냄).
// 모델이 spec.layout(wz-v2-in-wall-* 등 칸 배치)을 직접 적어 보낸 실내 요청은 accepts=false 로 넘겨 interiorBuilder 가 그대로 시공한다.
import { isBlankMap } from "@/editor/tools/mapEmptiness";
import { askedPlaceTarget } from "../placeTarget";
import { isPassable } from "@/project/collision";
import type { GameMap, Project } from "@/project/types";
import type { BuildRun, PlaceBuildResult, PlaceBuilder, PlaceRecord, PlaceSpec, ZoneSpec } from "../../shared/types";
import { stableHash } from "./joseon";
import { placeStyleOf, presetLine, presetOf, unknownPreset, type PlacePreset } from "../placeStyles";

type IndoorRoom = PlacePreset & { readonly program: string; readonly label: string };
type OutdoorKind = PlacePreset & { readonly style: string; readonly width: number; readonly height: number; readonly label: string };

/** 실내 판 — spec.preset(첫 방)·zones[].kind(방마다)에 이 id 를 쓴다. 모델이 고른다 — 이름 낱말로 고르지 않는다. 없으면 대연회장. */
export const WIZARDING_ROOM_PRESETS: readonly IndoorRoom[] = [
  { id: "great-hall", about: "great hall / entrance hall", program: "wz-great-hall", label: "성채 대연회장" },
  { id: "dorm", about: "dormitory bedroom", program: "wz-dorm", label: "기숙사 침실" },
  { id: "common-room", about: "house common room", program: "wz-common-room", label: "기숙사 휴게실" },
  { id: "potions", about: "dungeon potions classroom", program: "wz-potions", label: "지하 마법약 교실" },
  { id: "library", about: "library / astronomy room", program: "wz-library", label: "마법 도서관·천문실" },
  { id: "infirmary", about: "infirmary", program: "wz-infirmary", label: "성채 병동" },
  { id: "greenhouse", about: "herbology greenhouse", program: "wz-greenhouse", label: "약초학 온실" },
  { id: "owlery", about: "owl post tower", program: "wz-owlery", label: "부엉이 우편탑" },
  { id: "wandshop", about: "wand and spellbook shop", program: "wz-wandshop", label: "지팡이·마도서 상점" },
  { id: "honeydukes", about: "sweet shop", program: "wz-honeydukes", label: "허니듀크 과자점" },
  { id: "three-broomsticks", about: "village pub", program: "wz-three-broomsticks", label: "스리브룸스틱스 주점" },
];
const DEFAULT_INDOOR: IndoorRoom = WIZARDING_ROOM_PRESETS[0]!;

/** 야외 판(type village·street) — spec.preset. 없으면 성채 중정. */
export const WIZARDING_OUTDOOR_PRESETS: readonly OutdoorKind[] = [
  { id: "courtyard", about: "castle courtyard", style: "castle_courtyard", width: 54, height: 44, label: "호그와트 성채 중정" },
  { id: "hogsmeade", about: "snowy shopping village", style: "hogsmeade_village", width: 56, height: 42, label: "호그스미드 상점가" },
  { id: "quidditch", about: "quidditch pitch", style: "quidditch_pitch", width: 54, height: 42, label: "퀴디치 경기장" },
  { id: "lake", about: "black lake boat landing", style: "black_lake", width: 52, height: 42, label: "검은 호수 선착장" },
  { id: "forest", about: "forbidden forest edge", style: "forbidden_forest", width: 52, height: 42, label: "금지된 숲 가장자리" },
  { id: "greenhouse-grounds", about: "herbology greenhouse garden", style: "greenhouse_grounds", width: 50, height: 40, label: "약초학 온실 정원" },
];
const DEFAULT_OUTDOOR: OutdoorKind = WIZARDING_OUTDOOR_PRESETS[0]!;

const requestKeyOf = (spec: PlaceSpec): number => typeof spec.hints?.requestKey === "number" ? spec.hints.requestKey : stableHash(spec.name);

interface WizState { readonly mapIds: readonly string[] }

function zonesOf(spec: PlaceSpec): ZoneSpec[] {
  return spec.zones?.length ? [...spec.zones] : [{ kind: spec.preset ?? DEFAULT_INDOOR.id, purpose: spec.theme ?? spec.name } as ZoneSpec];
}

function lowestPassable(project: Project, map: GameMap): { x: number; y: number } {
  const cx = Math.floor(map.width / 2);
  for (let y = map.height - 1; y >= 0; y--) {
    for (let d = 0; d < map.width; d++) {
      for (const x of [cx + d, cx - d]) {
        if (x >= 0 && x < map.width && isPassable(project, map, x, y)) return { x, y };
      }
    }
  }
  return { x: cx, y: Math.max(0, map.height - 2) };
}

function sideLinkSpot(project: Project, map: GameMap, side: "w" | "e" | "n", taken: ReadonlySet<string>): { x: number; y: number } | undefined {
  const free = (x: number, y: number) =>
    x >= 0 && y >= 0 && x < map.width && y < map.height
    && isPassable(project, map, x, y)
    && !taken.has(`${x},${y}`)
    && !(map.events ?? []).some((e) => e.x === x && e.y === y);
  const cx = Math.floor(map.width / 2), cy = Math.floor(map.height / 2);
  if (side === "w") {
    for (let x = 0; x < cx; x++) {
      for (let d = 0; d < map.height; d++) {
        for (const y of [cy + d, cy - d]) if (free(x, y)) return { x, y };
      }
    }
  } else if (side === "e") {
    for (let x = map.width - 1; x > cx; x--) {
      for (let d = 0; d < map.height; d++) {
        for (const y of [cy + d, cy - d]) if (free(x, y)) return { x, y };
      }
    }
  } else {
    for (let y = 0; y < cy; y++) {
      for (let d = 0; d < map.width; d++) {
        for (const x of [cx + d, cx - d]) if (free(x, y)) return { x, y };
      }
    }
  }
  return undefined;
}


function build(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): PlaceBuildResult {
  const first = run.calls.length;
  const warnings: string[] = [];
  const missingArt: string[] = [];
  const project = run.ctx.project;
  const outdoor = spec.type === "village" || spec.type === "street";
  const prevIds = (previous?.result.state as WizState | undefined)?.mapIds ?? previous?.result.mapIds ?? [];
  let mainTarget: string | undefined = prevIds[0] ?? spec.mapId;
  if (!mainTarget) {
    for (const id of askedPlaceTarget(spec) === "new" ? [] : [run.ctx.currentMapId, project.startMapId]) {
      const map = id ? project.maps[id] : undefined;
      if (map && isBlankMap(map)) { mainTarget = map.id; break; }
    }
  }
  const seedBase = requestKeyOf(spec) + ((spec.salt ?? 0) >>> 0) + (previous ? (previous.rounds + 1) * 7919 : 0);

  if (outdoor) {
    const kind = presetOf(spec.preset, WIZARDING_OUTDOOR_PRESETS) ?? DEFAULT_OUTDOOR;
    const unknown = unknownPreset(spec.preset, WIZARDING_OUTDOOR_PRESETS);
    if (unknown) warnings.push(`preset «${unknown}» is not a wizarding outdoor preset — built ${DEFAULT_OUTDOOR.id}. Presets: ${presetLine(WIZARDING_OUTDOOR_PRESETS)}`);
    let mapId: string | undefined = mainTarget;
    if (!mapId) {
      const made = run.call("create_map", { name: spec.name, width: kind.width, height: kind.height, tilesetId: "wizarding_world" });
      mapId = (made.data as { mapId?: string } | undefined)?.mapId;
      if (!made.ok || !mapId) {
        return { ok: false, mapIds: prevIds, summary: `마법 학교 야외 「${spec.name}」 맵 생성 실패: ${String(made.summary ?? "").slice(0, 200)}`, warnings, missingArt, calls: run.calls.slice(first) };
      }
    } else {
      const cur = run.ctx.project.maps[mapId];
      if (cur && (cur.tilesetId !== "wizarding_world" || cur.name !== spec.name)) {
        run.call("set_map_properties", { mapId, name: spec.name, tilesetId: "wizarding_world" });
      }
    }
    const seed = 1 + (seedBase % 8999);
    const res = run.call("compose_wizarding_world_map", { mapId, style: kind.style, seed, replace: true });
    const after = run.ctx.project;
    const builtMap = after.maps[mapId];
    if (!res.ok || !builtMap) {
      return { ok: false, mapIds: prevIds, summary: `마법 학교 「${spec.name}」(${kind.label}) 짓기 실패: ${String(res.summary ?? "").slice(0, 220)}`, warnings, missingArt, calls: run.calls.slice(first) };
    }
    const data = (res.data ?? {}) as { start?: { x?: number; y?: number } };
    const start = typeof data.start?.x === "number" && typeof data.start?.y === "number"
      ? { x: data.start.x, y: data.start.y }
      : lowestPassable(after, builtMap);
    return {
      ok: true,
      mapIds: [mapId],
      entrance: { mapId, x: start.x, y: start.y },
      summary: `${spec.name}: 마법 학교 칩셋(wizarding_world) ${kind.label} (${builtMap.width}×${builtMap.height})`,
      warnings,
      missingArt,
      calls: run.calls.slice(first),
      state: { mapIds: [mapId] } satisfies WizState,
    };
  }

  const zones = zonesOf(spec);
  { const unknown = unknownPreset(spec.preset, WIZARDING_ROOM_PRESETS); if (unknown) warnings.push(`preset «${unknown}» is not a wizarding room preset — built ${DEFAULT_INDOOR.id}. Presets: ${presetLine(WIZARDING_ROOM_PRESETS)}`); }
  if (zones.length > 4) {
    warnings.push(`방 ${zones.length}개 중 최대 4개까지만 지었다 — 나머지(${zones.slice(4).map((z) => z.purpose ?? z.kind).join("·")})는 따로 make_place 로`);
  }
  const targetZones = zones.slice(0, 4);
  const builtRooms: { zoneKey: string; mapId: string; label: string }[] = [];
  const usedSpots = new Map<string, Set<string>>();

  const buildOne = (zone: ZoneSpec, index: number, targetMapId: string | undefined, mapName: string): boolean => {
    // 방 판: 그 구역의 kind 가 판 id 면 그것, 첫 방은 spec.preset 이 먼저. 모르는 값이면 대연회장(이름 낱말로 고르지 않는다).
    const room = (index === 0 ? presetOf(spec.preset, WIZARDING_ROOM_PRESETS) : undefined) ?? presetOf(zone.kind, WIZARDING_ROOM_PRESETS) ?? DEFAULT_INDOOR;
    const seed = 1 + ((seedBase + index * 104729) % 8999);
    const res = run.call("build_hand_interior_room", {
      tileset: "wizarding_world",
      name: mapName,
      ...(targetMapId ? { mapId: targetMapId } : {}),
      replace: true,
      layout: { program: room.program, seed },
    });
    const data = (res.data ?? {}) as { mapId?: string };
    const builtId = data.mapId ?? targetMapId;
    if (!res.ok || !builtId || !run.ctx.project.maps[builtId]) {
      warnings.push(`「${zone.purpose ?? zone.kind}」(${room.label}) 짓기 실패: ${String(res.summary ?? "").slice(0, 200)}`);
      return false;
    }
    const baseKey = zone.id ?? zone.kind;
    const zoneKey = builtRooms.some((r) => r.zoneKey === baseKey) ? `${baseKey}#${index}` : baseKey;
    builtRooms.push({ zoneKey, mapId: builtId, label: `${zone.purpose ?? zone.kind}=${room.label}` });
    if (!usedSpots.has(builtId)) usedSpots.set(builtId, new Set<string>());
    return true;
  };

  if (!buildOne(targetZones[0]!, 0, mainTarget, spec.name)) {
    return { ok: false, mapIds: prevIds, summary: `마법 학교 「${spec.name}」을 짓지 못했다: ${warnings.join(" / ").slice(0, 260)}`, warnings, missingArt, calls: run.calls.slice(first) };
  }

  for (const [i, zone] of targetZones.slice(1).entries()) {
    const label = zone.purpose?.trim() || zone.kind;
    buildOne(zone, i + 1, prevIds[i + 1], `${spec.name} · ${label}`);
  }

  const sides = ["w", "e", "n"] as const;
  let linkRound = 0;
  const pickSpotFor = (curProject: Project, map: GameMap, taken: Set<string>, preferEntrance: boolean): { x: number; y: number } | undefined => {
    if (preferEntrance) {
      const low = lowestPassable(curProject, map);
      const lowFree = isPassable(curProject, map, low.x, low.y) && !taken.has(`${low.x},${low.y}`) && !(map.events ?? []).some((e) => e.x === low.x && e.y === low.y);
      if (lowFree) return low;
    }
    const primary = sides[linkRound++ % sides.length]!;
    const sideOrder = [primary, ...sides.filter((s) => s !== primary)];
    return sideOrder.map((s) => sideLinkSpot(curProject, map, s, taken)).find(Boolean);
  };

  const linkRooms = (roomA: { zoneKey: string; mapId: string; label: string }, roomB: { zoneKey: string; mapId: string; label: string }, connLabel: string): void => {
    if (roomA.mapId === roomB.mapId) return;
    const curProject = run.ctx.project;
    const mapA = curProject.maps[roomA.mapId];
    const mapB = curProject.maps[roomB.mapId];
    if (!mapA || !mapB) {
      warnings.push(`「${connLabel}」 연결 대상 맵을 찾지 못해 잇지 못했다`);
      return;
    }
    const alreadyLinked = (mapA.events ?? []).some((e) => JSON.stringify(e.pages ?? []).includes(`"mapId":"${roomB.mapId}"`));
    if (alreadyLinked) return;
    const takenA = usedSpots.get(roomA.mapId)!;
    const takenB = usedSpots.get(roomB.mapId)!;
    const from = pickSpotFor(curProject, mapA, takenA, false);
    const to = pickSpotFor(curProject, mapB, takenB, roomB.mapId !== builtRooms[0]!.mapId);
    if (!from || !to) {
      warnings.push(`「${connLabel}」 연결 칸을 찾지 못해 잇지 못했다`);
      return;
    }
    takenA.add(`${from.x},${from.y}`);
    takenB.add(`${to.x},${to.y}`);
    const link = run.call("create_transfer_pair", { a: { mapId: roomA.mapId, x: from.x, y: from.y }, b: { mapId: roomB.mapId, x: to.x, y: to.y } });
    if (!link.ok) warnings.push(`「${connLabel}」 잇기 실패: ${String(link.summary ?? "").slice(0, 160)}`);
  };

  const byKey = new Map(builtRooms.map((r) => [r.zoneKey, r] as const));
  const declaredZones = new Set<string>();
  const seenPairs = new Set<string>();
  for (const conn of spec.connections ?? []) {
    declaredZones.add(conn.a);
    declaredZones.add(conn.b);
    const pairKey = [conn.a, conn.b].sort().join("\0");
    if (seenPairs.has(pairKey)) continue;
    seenPairs.add(pairKey);
    const roomA = byKey.get(conn.a);
    const roomB = byKey.get(conn.b);
    if (!roomA || !roomB) {
      warnings.push(`연결 「${conn.a} ↔ ${conn.b}」 의 방이 지어지지 않아 잇지 못했다`);
      continue;
    }
    linkRooms(roomA, roomB, `${conn.a} ↔ ${conn.b}`);
  }
  for (const sub of builtRooms.slice(1)) {
    if (declaredZones.has(sub.zoneKey)) continue;
    linkRooms(builtRooms[0]!, sub, sub.zoneKey);
  }

  const after = run.ctx.project;
  const mainId = builtRooms[0]!.mapId;
  const mainMap = after.maps[mainId]!;
  const entry = after.startMapId === mainId && after.startPos
    ? { mapId: mainId, x: after.startPos.x, y: after.startPos.y }
    : { mapId: mainId, ...lowestPassable(after, mainMap) };
  const mapIds = builtRooms.map((r) => r.mapId);
  return {
    ok: true,
    mapIds,
    entrance: entry,
    summary: `${spec.name}: 마법 학교 칩셋(wizarding_world) ${builtRooms.map((r) => r.label).join(" · ")} (${mainMap.width}×${mainMap.height}${builtRooms.length > 1 ? `, 방 ${builtRooms.length}개 문으로 이어짐` : ""})`,
    warnings,
    missingArt,
    calls: run.calls.slice(first),
    state: { mapIds } satisfies WizState,
  };
}

export const WIZARDING_BUILDER: PlaceBuilder = {
  id: "wizarding",
  // 자동 견본 복사 배제(2026-12-02): 실내(type:"interior"·"house")는 interiorBuilder 로 보내 LLM 이 spec.layout 으로 직접 설계한다.
  accepts: (spec) =>
    placeStyleOf(spec) === "wizarding"
    && (spec.type === "village" || spec.type === "street"),
  build,
};

export const WIZARDING_CARD = "[Magic school style:wizarding] Put style:\"wizarding\" for magic school / dormitory / Hogsmeade / Hogwarts-like places (the code does not read names for this). " +
  "★ Outdoor (type:\"village\"|\"street\"): DO NOT default to a static preset — omit spec.preset and author a unique layout in spec.villageCanvas using the wizarding_world terrain & kit catalog below (stone courtyards, snow-cobble streets, lake shores, forest paths, greenhouses). " +
  "★ Interiors (type:\"interior\"): automatic room-template copying is disabled — ALWAYS call find_pieces({style:\"wizarding\", tags:[…]}) to inspect wizarding_world floors, walls and object ids, then pass spec.layout to make_place and refine with review_layout. " +
  `Built-in static presets (use ONLY if explicitly requested): ${presetLine(WIZARDING_OUTDOOR_PRESETS)}.`;
