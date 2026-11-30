// 조수 v2 마법 학교(해리포터풍) 빌더 — 「마법학교·기숙사·마법 수업」 요청의 방·야외를 wizarding_world v2/v4 구성기·방 프로그램으로 짓는다.
// 모델이 spec.layout(wz-v2-in-wall-* 등 칸 배치)을 직접 적어 보낸 실내 요청은 accepts=false 로 넘겨 interiorBuilder 가 그대로 시공한다.
import { isBlankMap } from "@/editor/tools/mapEmptiness";
import { isPassable } from "@/project/collision";
import type { GameMap, Project } from "@/project/types";
import type { BuildRun, PlaceBuildResult, PlaceBuilder, PlaceRecord, PlaceSpec, ZoneSpec } from "../../shared/types";
import { hasLayout } from "./interiorLayoutBuild";
import { stableHash } from "./joseon";

/** 마법 학교 낱말 — 요청 원문·명세에 있으면 이 빌더가 맡는다(마법사의 탑·연금술 공방 같은 일반 판타지는 아니다). */
export const WIZARDING_WORDS = /wizard|hogwart|호그와트|호그스미드|마법\s*학교|마법학교|마법\s*학원|기숙사|마법\s*수업|마법약\s*(?:교실|수업)|퀴디치|입학식/iu;

type IndoorRoom = { readonly program: string; readonly label: string };
type OutdoorKind = { readonly style: string; readonly width: number; readonly height: number; readonly label: string };

const INDOOR_RULES: readonly (readonly [RegExp, IndoorRoom])[] = [
  [/휴게실|common\s*room/iu, { program: "wz-common-room", label: "기숙사 휴게실" }],
  [/기숙사|침실|숙소|dorm|bedroom/iu, { program: "wz-dorm", label: "기숙사 침실" }],
  [/연회장|대강당|강당|식당|입학\s*홀|대전|복도|회랑|통로|great\s*hall|dining|entrance|corridor|hall\s*way|입구|현관/iu, { program: "wz-great-hall", label: "성채 대연회장" }],
  [/마법약|물약|potion|교실|수업|강의실|classroom|alchemy|연금/iu, { program: "wz-potions", label: "지하 마법약 교실" }],
  [/도서관|서고|서재|연구실|천문|관측|별자리|시계탑|시계|library|study|archive|astronom|clock/iu, { program: "wz-library", label: "마법 도서관·천문실" }],
  [/병동|의무실|양호실|치료|infirmary|hospital/iu, { program: "wz-infirmary", label: "성채 병동" }],
  [/온실|약초|식물|greenhouse|herb/iu, { program: "wz-greenhouse", label: "약초학 온실" }],
  [/부엉이|올빼미|우체국|우편|owl|post/iu, { program: "wz-owlery", label: "부엉이 우편탑" }],
  [/지팡이|서점|wand|scroll|tome/iu, { program: "wz-wandshop", label: "지팡이·마도서 상점" }],
  [/과자|사탕|허니듀크|창고|honeyduke|sweet|candy/iu, { program: "wz-honeydukes", label: "허니듀크 과자점" }],
  [/주점|버터맥주|스리브룸|tavern|pub|broomstick|inn/iu, { program: "wz-three-broomsticks", label: "스리브룸스틱스 주점" }],
  [/홀|hall/iu, { program: "wz-great-hall", label: "성채 대연회장" }],
];
const DEFAULT_INDOOR: IndoorRoom = { program: "wz-great-hall", label: "성채 대연회장" };

const OUTDOOR_RULES: readonly (readonly [RegExp, OutdoorKind])[] = [
  [/호그스미드|상점가|겨울\s*마을|hogsmeade|shopping\s*street/iu, { style: "hogsmeade_village", width: 56, height: 42, label: "호그스미드 상점가" }],
  [/퀴디치|경기장|quidditch|stadium|pitch/iu, { style: "quidditch_pitch", width: 54, height: 42, label: "퀴디치 경기장" }],
  [/호수|보트|선착|lake|boat/iu, { style: "black_lake", width: 52, height: 42, label: "검은 호수 선착장" }],
  [/마차|숲|오두막|forest|carriage|hagrid|forbidden/iu, { style: "forbidden_forest", width: 52, height: 42, label: "금지된 숲 가장자리" }],
  [/온실|약초|정원|greenhouse|herb|conservatory/iu, { style: "greenhouse_grounds", width: 50, height: 40, label: "약초학 온실 정원" }],
  [/중정|안뜰|성채|학교|호그와트|courtyard|castle|hogwart/iu, { style: "castle_courtyard", width: 54, height: 44, label: "호그와트 성채 중정" }],
];
const DEFAULT_OUTDOOR: OutdoorKind = { style: "castle_courtyard", width: 54, height: 44, label: "호그와트 성채 중정" };

const requestKeyOf = (spec: PlaceSpec): number => typeof spec.hints?.requestKey === "number" ? spec.hints.requestKey : stableHash(spec.name);

interface WizState { readonly mapIds: readonly string[] }

function zonesOf(spec: PlaceSpec): ZoneSpec[] {
  return spec.zones?.length ? [...spec.zones] : [{ kind: spec.name, purpose: spec.theme ?? spec.name } as ZoneSpec];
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

function matchIndoor(text: string): IndoorRoom | undefined {
  return INDOOR_RULES.find(([re]) => re.test(text))?.[1];
}

function pickOutdoor(text: string): OutdoorKind {
  return OUTDOOR_RULES.find(([re]) => re.test(text))?.[1] ?? DEFAULT_OUTDOOR;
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
    for (const id of [spec.hints?.newMap === true ? undefined : run.ctx.currentMapId, project.startMapId]) {
      const map = id ? project.maps[id] : undefined;
      if (map && isBlankMap(map)) { mainTarget = map.id; break; }
    }
  }
  const seedBase = requestKeyOf(spec) + (previous ? (previous.rounds + 1) * 7919 : 0);

  if (outdoor) {
    const kind = pickOutdoor(`${spec.name} ${spec.theme ?? ""} ${(spec.features ?? []).join(" ")}`);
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
  const explicitZones = Boolean(spec.zones?.length);
  if (zones.length > 4) {
    warnings.push(`방 ${zones.length}개 중 최대 4개까지만 지었다 — 나머지(${zones.slice(4).map((z) => z.purpose ?? z.kind).join("·")})는 따로 make_place 로`);
  }
  const targetZones = zones.slice(0, 4);
  const builtRooms: { zoneKey: string; mapId: string; label: string }[] = [];
  const usedSpots = new Map<string, Set<string>>();

  const buildOne = (zone: ZoneSpec, index: number, targetMapId: string | undefined, mapName: string): boolean => {
    const zoneText = `${zone.kind} ${zone.purpose ?? ""}`;
    const placeText = `${spec.name} ${spec.theme ?? ""}`;
    const room = (explicitZones ? matchIndoor(zoneText) ?? (index === 0 ? matchIndoor(placeText) : undefined) : matchIndoor(placeText) ?? matchIndoor(zoneText)) ?? DEFAULT_INDOOR;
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
  accepts: (spec) =>
    /wizard/iu.test(spec.style ?? "")
    && (spec.type === "interior" || spec.type === "village" || spec.type === "street" || spec.type === "house")
    && !((spec.type === "interior" || spec.type === "house") && hasLayout(spec)),
  build,
};

export const WIZARDING_CARD = "[Magic school style:wizarding] For magic school, dormitory, Hogsmeade or Hogwarts-style requests put wizarding in style (do not build a generic fantasy interior). " +
  "Custom multi-zone rooms: pass spec.layout with wizarding_world walls (wz-v2-in-wall-castle-arch, wz-v2-in-wall-portrait, wz-v2-in-wall-dungeon, wz-v2-in-wall-greenhouse, wz-v2-in-wall-sweetshop, wz-v4-in-wall-infirmary-lime) and floors (wz-v3-in-floor-*). " +
  "Preset rooms (no spec.layout): 대연회장 (great hall) · 기숙사 침실 (dormitory) · 기숙사 휴게실 (common room) · 마법약 교실 (potions classroom) · 도서관·천문실 (library) · 병동 (infirmary) · 온실 (greenhouse) · 부엉이 우편탑 (owlery) · 지팡이 상점 (wand shop) · 허니듀크 과자점 (honeydukes) · 스리브룸스틱스 주점 (three broomsticks). " +
  "Outdoor (type:village): 호그와트 성채 중정 · 호그스미드 상점가 · 퀴디치 경기장 · 검은 호수 선착장 · 금지된 숲 · 약초학 온실 정원.";
