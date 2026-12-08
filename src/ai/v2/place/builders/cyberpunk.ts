// 조수 v2 사이버펑크 도시(cyberpunk_city) 빌더 — style cyberpunk 명세의 방·야외를
// cyberpunk_city 구성기(compose_cyberpunk_city_map)와 실내 다중 방 프로그램(build_hand_interior_room)으로 짓는다.
// 어느 방·야외 판인지는 모델이 고른 spec.preset·zones[].kind(CYBERPUNK_ROOM_PRESETS·CYBERPUNK_OUTDOOR_PRESETS)로만 정한다.
// 모델이 spec.layout(cp-v1-iwall-* 등 칸 배치)을 직접 적어 보낸 실내 요청은 accepts=false 로 넘겨 interiorBuilder 가 그대로 시공한다.
import { isBlankMap } from "@/editor/tools/mapEmptiness";
import { askedPlaceTarget } from "../placeTarget";
import { isPassable } from "@/project/collision";
import type { GameMap, Project } from "@/project/types";
import type { BuildRun, PlaceBuildResult, PlaceBuilder, PlaceRecord, PlaceSpec, ZoneSpec } from "../../shared/types";
import { stableHash } from "./joseon";
import { placeStyleOf, presetLine, presetOf, unknownPreset, type PlacePreset } from "../placeStyles";

type IndoorRoom = PlacePreset & { readonly program: string; readonly label: string };
type OutdoorKind = PlacePreset & { readonly style: string; readonly width: number; readonly height: number; readonly label: string };

/** 실내 판 — spec.preset(첫 방)·zones[].kind(방마다)에 이 id 를 쓴다. 없으면 네온 나이트클럽. */
export const CYBERPUNK_ROOM_PRESETS: readonly IndoorRoom[] = [
  { id: "neon-club", about: "neon nightclub / synth lounge", program: "cp-neon-club", label: "네온 나이트클럽" },
  { id: "ripperdoc", about: "ripperdoc cyberware clinic", program: "cp-ripperdoc", label: "리퍼닥 클리닉" },
  { id: "netrunner-den", about: "netrunner hacker bunker & server vault", program: "cp-netrunner-den", label: "넷러너 벙커·서버실" },
  { id: "megacorp-lobby", about: "megacorp atrium lobby & exec office", program: "cp-megacorp-lobby", label: "메가코프 아트리움·중역실" },
  { id: "capsule-hab", about: "Kowloon capsule hab quarters", program: "cp-capsule-hab", label: "구룡 캡슐합 숙소" },
  { id: "ramen-bar", about: "late-night cyber ramen bar", program: "cp-ramen-bar", label: "심야 사이버 라멘바" },
];
const DEFAULT_INDOOR: IndoorRoom = CYBERPUNK_ROOM_PRESETS[0]!;

/** 야외 판(type village·street) — spec.preset. 없으면 네온 대로. */
export const CYBERPUNK_OUTDOOR_PRESETS: readonly OutdoorKind[] = [
  { id: "neon-avenue", about: "downtown neon boulevard", style: "neon_avenue", width: 56, height: 42, label: "네온 대로 번화가" },
  { id: "night-market", about: "cyber night market & yatai street", style: "night_market", width: 54, height: 42, label: "사이버 나이트마켓" },
  { id: "kowloon-alley", about: "Kowloon slum back alley", style: "kowloon_alley", width: 52, height: 40, label: "구룡 슬럼 뒷골목" },
  { id: "megacorp-plaza", about: "megacorp central tower plaza", style: "megacorp_plaza", width: 56, height: 44, label: "메가코프 센트럴 플라자" },
  { id: "canal-docks", about: "neon industrial canal & docks", style: "canal_docks", width: 54, height: 42, label: "네온 운하 공업 부두" },
  { id: "cyber-mall", about: "hologram shopping galleria", style: "cyber_mall", width: 52, height: 40, label: "홀로그램 사이버몰 갤러리아" },
];
const DEFAULT_OUTDOOR: OutdoorKind = CYBERPUNK_OUTDOOR_PRESETS[0]!;

const requestKeyOf = (spec: PlaceSpec): number => typeof spec.hints?.requestKey === "number" ? spec.hints.requestKey : stableHash(spec.name);

interface CyberpunkState { readonly mapIds: readonly string[] }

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
  const prevIds = (previous?.result.state as CyberpunkState | undefined)?.mapIds ?? previous?.result.mapIds ?? [];
  let mainTarget: string | undefined = prevIds[0] ?? spec.mapId;
  if (!mainTarget) {
    for (const id of askedPlaceTarget(spec) === "new" ? [] : [run.ctx.currentMapId, project.startMapId]) {
      const map = id ? project.maps[id] : undefined;
      if (map && isBlankMap(map)) { mainTarget = map.id; break; }
    }
  }
  const seedBase = requestKeyOf(spec) + ((spec.salt ?? 0) >>> 0) + (previous ? (previous.rounds + 1) * 7919 : 0);

  if (outdoor) {
    const kind = presetOf(spec.preset, CYBERPUNK_OUTDOOR_PRESETS) ?? DEFAULT_OUTDOOR;
    const unknown = unknownPreset(spec.preset, CYBERPUNK_OUTDOOR_PRESETS);
    if (unknown) warnings.push(`preset «${unknown}» is not a cyberpunk outdoor preset — built ${DEFAULT_OUTDOOR.id}. Presets: ${presetLine(CYBERPUNK_OUTDOOR_PRESETS)}`);
    let mapId: string | undefined = mainTarget;
    if (!mapId) {
      const made = run.call("create_map", { name: spec.name, width: kind.width, height: kind.height, tilesetId: "cyberpunk_city" });
      mapId = (made.data as { mapId?: string } | undefined)?.mapId;
      if (!made.ok || !mapId) {
        return { ok: false, mapIds: prevIds, summary: `사이버펑크 도시 야외 「${spec.name}」 맵 생성 실패: ${String(made.summary ?? "").slice(0, 200)}`, warnings, missingArt, calls: run.calls.slice(first) };
      }
    } else {
      const cur = run.ctx.project.maps[mapId];
      if (cur && (cur.tilesetId !== "cyberpunk_city" || cur.name !== spec.name)) {
        run.call("set_map_properties", { mapId, name: spec.name, tilesetId: "cyberpunk_city" });
      }
    }
    const seed = 1 + (seedBase % 8999);
    const res = run.call("compose_cyberpunk_city_map", { mapId, style: kind.style, seed, replace: true });
    const after = run.ctx.project;
    const builtMap = after.maps[mapId];
    if (!res.ok || !builtMap) {
      return { ok: false, mapIds: prevIds, summary: `사이버펑크 도시 「${spec.name}」(${kind.label}) 짓기 실패: ${String(res.summary ?? "").slice(0, 220)}`, warnings, missingArt, calls: run.calls.slice(first) };
    }
    const data = (res.data ?? {}) as { start?: { x?: number; y?: number } };
    const start = typeof data.start?.x === "number" && typeof data.start?.y === "number"
      ? { x: data.start.x, y: data.start.y }
      : lowestPassable(after, builtMap);
    return {
      ok: true,
      mapIds: [mapId],
      entrance: { mapId, x: start.x, y: start.y },
      summary: `${spec.name}: 사이버펑크 도시 칩셋(cyberpunk_city) ${kind.label} (${builtMap.width}×${builtMap.height})`,
      warnings,
      missingArt,
      calls: run.calls.slice(first),
      state: { mapIds: [mapId] } satisfies CyberpunkState,
    };
  }

  const zones = zonesOf(spec);
  {
    const unknown = unknownPreset(spec.preset, CYBERPUNK_ROOM_PRESETS);
    if (unknown) warnings.push(`preset «${unknown}» is not a cyberpunk room preset — built ${DEFAULT_INDOOR.id}. Presets: ${presetLine(CYBERPUNK_ROOM_PRESETS)}`);
  }
  if (zones.length > 4) {
    warnings.push(`방 ${zones.length}개 중 최대 4개까지만 지었다 — 나머지(${zones.slice(4).map((z) => z.purpose ?? z.kind).join("·")})는 따로 make_place 로`);
  }
  const targetZones = zones.slice(0, 4);
  const builtRooms: { zoneKey: string; mapId: string; label: string }[] = [];
  const usedSpots = new Map<string, Set<string>>();

  const buildOne = (zone: ZoneSpec, index: number, targetMapId: string | undefined, mapName: string): boolean => {
    const room = (index === 0 ? presetOf(spec.preset, CYBERPUNK_ROOM_PRESETS) : undefined) ?? presetOf(zone.kind, CYBERPUNK_ROOM_PRESETS) ?? DEFAULT_INDOOR;
    const seed = 1 + ((seedBase + index * 104729) % 8999);
    const res = run.call("build_hand_interior_room", {
      tileset: "cyberpunk_city",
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
    return {
      ok: false,
      mapIds: prevIds,
      summary: `사이버펑크 실내 「${spec.name}」을 짓지 못했다: ${warnings.join(" / ").slice(0, 260)}`,
      warnings,
      missingArt,
      calls: run.calls.slice(first),
    };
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
    summary: `${spec.name}: 사이버펑크 도시 칩셋(cyberpunk_city) ${builtRooms.map((r) => r.label).join(" · ")} (${mainMap.width}×${mainMap.height}${builtRooms.length > 1 ? `, 방 ${builtRooms.length}개 문으로 이어짐` : ""})`,
    warnings,
    missingArt,
    calls: run.calls.slice(first),
    state: { mapIds } satisfies CyberpunkState,
  };
}

export const CYBERPUNK_BUILDER: PlaceBuilder = {
  id: "cyberpunk",
  // 자동 견본 복사 배제(2026-12-02): 실내(type:"interior"·"house")는 interiorBuilder 로 보내 LLM 이 spec.layout 으로 직접 설계한다.
  accepts: (spec) =>
    placeStyleOf(spec) === "cyberpunk"
    && (spec.type === "village" || spec.type === "street"),
  build,
};

export const CYBERPUNK_PLACE_PROMPT =
  "[Cyberpunk city style:cyberpunk] Put style:\"cyberpunk\" for cyberpunk megacity, ripperdoc clinic, netrunner bunker, megacorp HQ, neon nightclub, Kowloon slum or cyber ramen-bar places (the code does not read names for this). "
  + "★ Outdoor (type:\"village\"|\"street\"): DO NOT default to a static preset — omit spec.preset and author a DENSE, WALL-TO-WALL cyberpunk district in spec.villageCanvas (10–18 packed 2-row/3-row/arcade/megacorp/Kowloon buildings shoulder-to-shoulder along crisp orthogonal sidewalk rects, tight 2–4 tile neon back-alleys and 4–6 tile wet-tarmac avenues, overhead neon cables & holo-ribbons spanning streets, wet-road neon reflections & mirror puddles, neon standees, red chochin lanterns, streetlamps, vending/gachapon/arcade banks, yatai stalls + tables, and cyber vehicles). "
  + "★ Interiors (type:\"interior\"): automatic room-template copying is disabled — ALWAYS call find_pieces({style:\"cyberpunk\", tags:[…]}) to inspect cyberpunk_city floors, walls and object ids, then pass spec.layout to make_place and refine with review_layout. "
  + `Built-in static presets (use ONLY if explicitly requested): ${presetLine(CYBERPUNK_OUTDOOR_PRESETS)}.`;

export const CYBERPUNK_CARD = CYBERPUNK_PLACE_PROMPT;
