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

function pickIndoor(text: string): IndoorRoom {
  return INDOOR_RULES.find(([re]) => re.test(text))?.[1] ?? DEFAULT_INDOOR;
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
  const firstZone = zones[0]!;
  const room = pickIndoor(`${spec.name} ${spec.theme ?? ""} ${firstZone.kind} ${firstZone.purpose ?? ""}`);
  const seed = 1 + (seedBase % 8999);
  const res = run.call("build_hand_interior_room", {
    tileset: "wizarding_world",
    name: spec.name,
    ...(mainTarget ? { mapId: mainTarget } : {}),
    layout: { program: room.program, seed },
  });
  const data = (res.data ?? {}) as { mapId?: string };
  const builtId = data.mapId ?? mainTarget;
  const after = run.ctx.project;
  const mainMap = builtId ? after.maps[builtId] : undefined;
  if (!res.ok || !builtId || !mainMap) {
    return { ok: false, mapIds: prevIds, summary: `마법 학교 「${spec.name}」(${room.label}) 짓기 실패: ${String(res.summary ?? "").slice(0, 220)}`, warnings, missingArt, calls: run.calls.slice(first) };
  }
  const entry = after.startMapId === builtId && after.startPos
    ? { mapId: builtId, x: after.startPos.x, y: after.startPos.y }
    : { mapId: builtId, ...lowestPassable(after, mainMap) };
  return {
    ok: true,
    mapIds: [builtId],
    entrance: entry,
    summary: `${spec.name}: 마법 학교 칩셋(wizarding_world) ${room.label} (${mainMap.width}×${mainMap.height})`,
    warnings,
    missingArt,
    calls: run.calls.slice(first),
    state: { mapIds: [builtId] } satisfies WizState,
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
