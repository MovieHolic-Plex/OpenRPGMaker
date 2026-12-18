// 조수 v2 일본 도시(jp_city) 빌더 — PlaceSpec(street·house, village+jp-modern) → v1 결정론 도구 인자.
//   거리: compose_jp_city_street(상가·주택가·시타마치·쇼텐가이) 또는 compose_jp_region(학교·역·신사… 지역 30종).
//         요청한 소품(자판기·공원·횡단보도…)은 거리 계획(순수 함수 — 게임 열쇠가 있으면 도구가 실제로 쓰는 planJpCityScene, 없으면 planJpCityStreet)을 씨앗별로 미리 보고 다 들어가는 씨앗을 고른다.
//   집:   build_hand_interior_room({tileset:"jp_city", layout:{program}}) — 일본 집·가게 실내 예제 구성. 2층이면 위층을 짓고 계단을 잇는다.
// 모델은 칸·좌표를 쓰지 않는다. 도구가 못 하는 것은 missingArt 로 정직하게 보고한다(대체물을 지어내지 않는다).
import { cityInteriorSeed } from "./cityInteriorSeed";
import { isBlankMap } from "@/editor/tools/mapEmptiness";
import { blankCurrentMap } from "../placeTarget";
import { jpRegionById } from "@/editor/jpCity/japaneseRegionsCatalog";
import { isPassable } from "@/project/collision";
import { layerTileAt } from "@/project/mapLayers";
import { JP_CITY_ID } from "@/project/defaults/jpCity";
import { planJpCityScene, STREET_BAKED } from "@/project/jpCitySceneComposer";
import { NEW_BUILDING_KITS, SCENE_BUILDINGS, SCENE_KIND_FOR_REGION } from "@/project/jpCitySceneKinds";
import { sceneKindById } from "@/project/jpCitySceneKinds";
import { sceneCrosswalkTile } from "@/project/jpCitySceneRun";
import { planJpCityStreet, type JpStreetStyle } from "@/project/jpCityStreetComposer";
import { GROUND_FAMILIES } from "@/project/jpCityStreetPieces";
import type { GameMap, Project } from "@/project/types";
import type { BuildRun, PlaceBuildResult, PlaceBuilder, PlaceRecord, PlaceSpec } from "../../shared/types";
import { placeStyleOf } from "../placeStyles";

const num = (v: unknown): number | undefined => (typeof v === "number" && Number.isFinite(v) ? v : undefined);
const KNOWN_HINTS = new Set(["seed", "variant", "region", "style", "parkForest", "width", "height", "program", "length", "plaza", "landmark", "shops", "mirror", "avoidProps"]);

/** 카드에 싣는 흔한 지역 id(그 밖의 compose_jp_region 지역 id 도 spec.preset 으로 받는다). */
const JP_COMMON_REGIONS: readonly string[] = ["rail_crossing_neighborhood", "abandoned_forest_railway", "rural_wayside_station", "station_plaza", "university_avenue", "high_school_grounds", "torii_shrine_precinct", "buddhist_temple_pagoda", "castle_moat_ruins", "ancient_stone_ruins", "jizo_mountain_pass", "danchi_complex", "onsen_ryokan_town", "fishing_harbor_market", "coastal_seaside_road", "terraced_rice_village", "bamboo_mountain_trail", "mountain_ropeway_lookout", "gorge_waterfall_trail", "alpine_marsh_boardwalk", "matsuri_festival_grounds", "civic_museum_plaza", "yokocho_alley", "business_district", "canal_promenade", "slope_stair_town", "machiya_quarter", "quiet_residential"];

/** 옛 거리 조합기(게임 열쇠 없는 거리)의 가게 id — spec.features 에 그대로 쓴다. */
const OLD_STREET_SHOPS: ReadonlySet<string> = new Set(["konbini", "izakaya", "ramen", "cafe", "sento", "bento", "machiya", "apartment", "office", "garage"]);

/** 계획에서 확인할 수 있는 거리 소품 id — spec.features 에 그대로 쓴다. 계획의 찍기 id 또는 공원 구획으로 확인한다. */
const hasId = (p: PlanView, ...needles: string[]): boolean => p.ids.some((id) => needles.some((n) => id.includes(n)));
export const JP_STREET_PROPS: Readonly<Record<string, readonly [string, (plan: PlanView) => boolean]>> = {
  vending: ["자판기", (p) => hasId(p, "vending")],
  park: ["공원", (p) => p.parks > 0],
  crosswalk: ["횡단보도", (p) => hasId(p, "crosswalk")],
  signal: ["신호등", (p) => hasId(p, "signal")],
  "bus-stop": ["버스 정류장", (p) => hasId(p, "bus-stop")],
  "post-box": ["우체통", (p) => hasId(p, "post-box", "postbox")],
  river: ["하천", (p) => hasId(p, "jp-river")],
  bridge: ["다리", (p) => hasId(p, "bridge")],
  bench: ["벤치", (p) => hasId(p, "bench")],
  sakura: ["벚나무", (p) => hasId(p, "sakura")],
  bicycle: ["자전거", (p) => hasId(p, "bike")],
  car: ["자동차", (p) => hasId(p, "car-", "parking", "coin")],
  lamp: ["가로등", (p) => hasId(p, "lamp", "lantern-post")],
  "street-trees": ["가로수", (p) => hasId(p, "tree-")],
  nobori: ["노보리", (p) => hasId(p, "nobori", "street-flag")],
  supermarket: ["슈퍼마켓 건물", (p) => hasId(p, "supermarket")],
  clinic: ["의원 건물", (p) => hasId(p, "clinic")],
  "post-office": ["우체국 건물", (p) => hasId(p, "post-office")],
  mansion: ["맨션", (p) => hasId(p, "mansion")],
};
/** 주택가 짜임이 아닌 거리에도 집을 섞어 달라는 feature id. */
const HOUSES_FEATURE = "houses";

interface PlanView { ids: string[]; parks: number }

/** 새 건물 가족에서 줄에 세울 수 있는 키트(신사 본전·역사 정면·초대형은 제 자리 규칙이 따로 있다). */
const ASKABLE_KITS = NEW_BUILDING_KITS.filter((b) => b.cat !== "sacred" && b.cat !== "landmark" && b.cat !== "xlarge");
// 소품 id 와 같은 꼬리(clinic · mansion)는 거리에서 소품으로 읽는다(소품 확인이 그 건물을 찾는다) — 카드의 꼬리 줄에서 뺀다.
const KIT_TAILS: readonly string[] = ASKABLE_KITS.map((b) => b.id.slice("jp-bldg-f-".length)).filter((tail) => !Object.hasOwn(JP_STREET_PROPS, tail));
const KIT_TAILS_LINE = KIT_TAILS.join(" ");
const SHOP_HINT_SET = new Set(["furuhon", "kissa", "kusuri", "ramen", "pan", "izakaya", "sushi", "hana", "tokoya", "sentaku", "konbini", "office"]);
const SHOP_HINT_TAILS = KIT_TAILS.filter((tail) => SHOP_HINT_SET.has(tail)).join("·");
/** 가게 feature → 키트 id: 키트 id 그대로(kit:jp_city/ 앞붙임 허용, 옛 가족 키트도) 또는 새 가족 꼬리(«ramen» → jp-bldg-f-ramen). 이름·별칭으로 찾지 않는다. */
export function jpKitForFeature(feature: string): string | undefined {
  const raw = feature.trim().toLowerCase();
  const w = raw.startsWith("kit:jp_city/") ? raw.slice("kit:jp_city/".length) : raw;
  if (!w) return undefined;
  if (SCENE_BUILDINGS.some((b) => b.id === w)) return w;
  return ASKABLE_KITS.find((b) => b.id === `jp-bldg-f-${w}`)?.id;
}

/** 빼 달라는 소품 — hints.avoidProps(쉼표 목록)의 id 를 그대로 compose_jp_city_street avoidProps 로. */
function jpAvoidProps(spec: PlaceSpec): string[] {
  const hinted = spec.hints?.avoidProps;
  return typeof hinted === "string" ? [...new Set(hinted.split(/[,\s·]+/u).map((x) => x.trim().toLowerCase()).filter(Boolean))] : [];
}

/** spec.features 를 한 번 나눈다 — 소품 id · houses · 그 밖(가게 키트로 보거나 모르는 말로 알린다). zones 는 거리에서 읽지 않는다. */
const featureIds = (spec: PlaceSpec): string[] => [...new Set((spec.features ?? []).map((f) => String(f).trim()).filter(Boolean))];

/** 역전 짜임 손잡이(hints 의 낱값) → compose_jp_region layout. */
function stationLayout(spec: PlaceSpec): Record<string, unknown> {
  const h = spec.hints ?? {};
  const out: Record<string, unknown> = {};
  if (typeof h.plaza === "string") out.plaza = h.plaza;
  if (typeof h.landmark === "string") out.landmark = h.landmark;
  if (typeof h.shops === "string") out.shops = h.shops.split(/[,\s·]+/).map((x) => x.trim().toLowerCase()).filter(Boolean);
  if (typeof h.mirror === "boolean") out.mirror = h.mirror;
  return out;
}

/** 거리 짜임 판(spec.preset 이 이 값이면 그 짜임). */
const STREET_STYLES: readonly JpStreetStyle[] = ["shopping", "residential", "shitamachi", "shotengai"];
const asStreetStyle = (v: unknown): JpStreetStyle | undefined => (STREET_STYLES as readonly unknown[]).includes(typeof v === "string" ? v.trim().toLowerCase() : v) ? (String(v).trim().toLowerCase() as JpStreetStyle) : undefined;

/** 지역(한 맵 = 한 지역 문법): spec.preset 이 지역 id 면 그것, 아니면 hints.region. 이름·낱말로 고르지 않는다. */
function pickRegion(spec: PlaceSpec): string | undefined {
  for (const asked of [spec.preset, spec.hints?.region]) if (typeof asked === "string" && jpRegionById(asked.trim())) return asked.trim();
  return undefined;
}

/** 거리 짜임: spec.preset · hints.style 이 짜임 id 면 그것, 아니면 상가(shopping). 이름·낱말로 고르지 않는다. */
function pickStyle(spec: PlaceSpec): JpStreetStyle {
  return asStreetStyle(spec.preset) ?? asStreetStyle(spec.hints?.style) ?? "shopping";
}

const SIZES: Record<string, [number, number]> = { small: [40, 28], medium: [48, 36], large: [60, 48] };

/** 거리 장면 구성기로 지을 때의 미리 보기 조건 — 도구가 실제로 세우는 계획과 같아야 한다(게임 열쇠·횡단보도 칸·이름 붙인 종류). */
interface SceneView { readonly key: string; readonly crosswalkTile?: number; readonly kind?: string }

function planView(mapId: string, w: number, h: number, seed: number, style: JpStreetStyle, shops: string[], scene?: SceneView): PlanView {
  if (scene) {
    const sp = planJpCityScene({ mapId, width: w, height: h, seed, style, shops, key: scene.key, ...(scene.crosswalkTile !== undefined ? { crosswalkTile: scene.crosswalkTile } : {}), ...(scene.kind ? { kind: scene.kind } : {}) });
    const sids = sp.steps.filter((s) => s.tool === "stamp_object" || s.tool === "build_jp_city_building").map((s) => String((s.args as Record<string, unknown>).objectId ?? (s.args as Record<string, unknown>).kind ?? (s.args as Record<string, unknown>).preset ?? ""));
    // 횡단보도는 줄무늬 칸을 칠하는 단계라 id 가 없다 — 확인 규칙이 읽는 낱말로 적는다.
    if (sp.steps.some((s) => s.tool === "paint_tiles" && (s.args as Record<string, unknown>).tile === scene.crosswalkTile)) sids.push("crosswalk");
    // 새 거리 조각(jp-st-*)은 이름이 다르다 — 확인 규칙이 읽는 낱말로 옮겨 적는다(자판기·횡단보도·정류장·하천·다리·주차).
    if (sp.fable) {
      const st = sids.filter((id) => id.includes("/jp-st-")).map((id) => id.split("/jp-st-")[1]!.split("--")[0]!);
      if (st.some((n) => n.startsWith("vend-"))) sids.push("vending");
      if (st.some((n) => n.startsWith("mark-zebra"))) sids.push("crosswalk");
      if (st.some((n) => n.startsWith("busstop"))) sids.push("bus-stop");
      if (st.some((n) => n === "paymachine" || n === "sign-p")) sids.push("parking");
      if (st.some((n) => n.startsWith("bridge-"))) sids.push("bridge");
      if (sp.fable.gfam.includes(GROUND_FAMILIES.indexOf("water"))) sids.push("jp-river");
    }
    return { ids: sids, parks: sp.pieces.filter((u) => u === "park").length };
  }
  const plan = planJpCityStreet({ mapId, width: w, height: h, seed, style, shops });
  const ids = plan.steps.filter((s) => s.tool === "stamp_object" || s.tool === "build_jp_city_building").map((s) => String((s.args as Record<string, unknown>).objectId ?? (s.args as Record<string, unknown>).kind ?? (s.args as Record<string, unknown>).preset ?? ""));
  return { ids, parks: plan.parks?.length ?? 0 };
}

interface JpState { readonly kind: "street" | "region" | "house"; readonly baseSeed: number; readonly seed: number; readonly args: Record<string, unknown>; readonly upperMapId?: string }

/** 지을 맵: 이전 기록 → spec.mapId → 지금 맵이 빈 맵이면 그 맵 → 없음(새 맵). */
function targetMap(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): string | undefined {
  if (previous?.result.mapIds[0] && run.ctx.project.maps[previous.result.mapIds[0]]) return previous.result.mapIds[0];
  if (spec.mapId && run.ctx.project.maps[spec.mapId]) return spec.mapId;
  return blankCurrentMap(run, spec);
}

/** 거리 줄(walkRows) 위의 걸음 칸 — 가운데에 가까운 것. 없으면 가장 큰 걸음 덩이에서 가운데에 가까운 칸. */
function roadCell(project: Project, map: GameMap, rows: readonly number[]): { x: number; y: number } | undefined {
  // 맨땅 우선: 위층(3·4층)·위층 겹침·이벤트가 없는 걸음 칸 — 분수 꼭대기·나무 수관 밑 같은 「걸을 수는 있는」 칸에 서지 않게.
  const bare = (x: number, y: number) => {
    const i = y * map.width + x;
    return isPassable(project, map, x, y) && layerTileAt(map, 3, i) < 0 && layerTileAt(map, 4, i) < 0 && !map.upperTileStacks?.[i] && !(map.events ?? []).some((e) => e.x === x && e.y === y);
  };
  return cellWhere(map, rows, bare) ?? cellWhere(map, rows, (x, y) => isPassable(project, map, x, y));
}

function cellWhere(map: GameMap, rows: readonly number[], ok: (x: number, y: number) => boolean): { x: number; y: number } | undefined {
  const cx = Math.floor(map.width / 2);
  for (const y of rows) {
    if (y < 0 || y >= map.height) continue;
    for (let d = 0; d < map.width; d++) for (const x of [cx + d, cx - d]) if (x >= 0 && x < map.width && ok(x, y)) return { x, y };
  }
  const seen = new Uint8Array(map.width * map.height);
  let best: { x: number; y: number; size: number; dist: number } | undefined;
  for (let i = 0; i < seen.length; i++) {
    const sx = i % map.width, sy = Math.floor(i / map.width);
    if (seen[i] || !ok(sx, sy)) continue;
    const comp: number[] = [i]; seen[i] = 1;
    for (let k = 0; k < comp.length; k++) {
      const c = comp[k]!, x = c % map.width, y = Math.floor(c / map.width);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = x + dx, ny = y + dy, ni = ny * map.width + nx;
        if (nx < 0 || ny < 0 || nx >= map.width || ny >= map.height || seen[ni] || !ok(nx, ny)) continue;
        seen[ni] = 1; comp.push(ni);
      }
    }
    if (best && comp.length < best.size) continue;
    let pick = comp[0]!, dist = Infinity;
    for (const c of comp) { const dd = Math.abs((c % map.width) - cx) + Math.abs(Math.floor(c / map.width) - Math.floor(map.height / 2)); if (dd < dist) { dist = dd; pick = c; } }
    if (!best || comp.length > best.size) best = { x: pick % map.width, y: Math.floor(pick / map.width), size: comp.length, dist };
  }
  return best ? { x: best.x, y: best.y } : undefined;
}

/** 시작 칸이 이 맵이면 걸음 칸(거리 줄)으로 맞추고, 들어오는 칸을 돌려준다. */
function settleEntrance(run: BuildRun, mapId: string, rows: readonly number[], warnings: string[]): { mapId: string; x: number; y: number } | undefined {
  const project = run.ctx.project;
  const map = project.maps[mapId];
  if (!map) return undefined;
  const start = project.startPos;
  // 거리 줄을 아는 거리 맵만 지금 시작 칸을 믿는다. 지역 맵은 도구가 고른 칸이 고가선 위·구석일 수 있어 가장 큰 걸음 덩이의 가운데로 맞춘다.
  if (project.startMapId === mapId && start && rows.includes(start.y) && isPassable(project, map, start.x, start.y)) return { mapId, x: start.x, y: start.y };
  const cell = roadCell(project, map, rows);
  if (!cell) { warnings.push("걸을 수 있는 칸을 찾지 못했다"); return undefined; }
  if (project.startMapId === mapId && (start?.x !== cell.x || start?.y !== cell.y)) run.call("set_start_position", { mapId, x: cell.x, y: cell.y });
  return { mapId, ...cell };
}

/** jp_city 맵 준비: 대상이 빈 다른 칩셋 맵이면 칩셋을 바꾸고 크기를 맞춘다. 없거나 쓸 수 없으면 새 맵. */
function prepareStreetMap(run: BuildRun, spec: PlaceSpec, target: string | undefined, w: number, h: number, warnings: string[]): string | undefined {
  const project = run.ctx.project;
  const map = target ? project.maps[target] : undefined;
  if (map && map.tilesetId === JP_CITY_ID) {
    if (map.width !== w || map.height !== h) run.call("resize_map", { mapId: map.id, width: w, height: h });
    return map.id;
  }
  // 빈 다른 칩셋 맵(빈 시작 맵): 칩셋만 바꾸면 옛 바탕 칸이 jp_city 에서 막힌 칸이 된다 — 지우고 같은 id 로 jp_city 맵을 새로 만든다.
  let reuseId: string | undefined;
  let spare: string | undefined;
  if (map && isBlankMap(map)) {
    // 시작 맵은 마지막 한 장이면 못 지운다 — 작은 임시 맵을 하나 두고 지운 뒤, 같은 id 로 다시 만들고 임시 맵을 지운다.
    const tmp = run.call("create_map", { name: "임시", width: 3, height: 3, tilesetId: JP_CITY_ID });
    spare = tmp.ok ? (tmp.data as { mapId?: string } | undefined)?.mapId : undefined;
    if (run.call("remove_map", { mapId: map.id }).ok) reuseId = map.id;
    else warnings.push(`빈 맵 ${map.id} 를 비우지 못해 새 맵에 지었다`);
  } else if (map) warnings.push(`맵 ${map.id} 는 다른 칩셋(${map.tilesetId})의 손댄 맵이라 덮지 않고 새 맵에 지었다`);
  const made = run.call("create_map", { name: spec.name, width: w, height: h, tilesetId: JP_CITY_ID, ...(reuseId ? { id: reuseId } : {}) });
  const id = (made.data as { mapId?: string } | undefined)?.mapId;
  if (spare && run.ctx.project.maps[spare]) run.call("remove_map", { mapId: spare });
  return made.ok && typeof id === "string" ? id : undefined;
}

function buildStreet(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): PlaceBuildResult {
  const first = run.calls.length;
  const warnings: string[] = [];
  const missing: string[] = [];
  const prev = previous?.result.state as JpState | undefined;
  for (const key of Object.keys(spec.hints ?? {})) if (!KNOWN_HINTS.has(key)) warnings.push(`알 수 없는 hints.${key} 는 무시했다`);
  const region = spec.type === "house" ? undefined : pickRegion(spec);
  const variant = num(spec.hints?.variant) ?? 0;
  const baseSeed = (num(spec.hints?.seed) ?? prev?.baseSeed ?? (spec.salt ?? 0) % 9973) + variant * 101;
  const sizeKey = spec.size ?? "medium";
  // 빼 달라는 소품은 hints.avoidProps 의 id 로만 받는다 — features 의 «no bicycle» 같은 말을 읽지 않는다.
  const avoid = jpAvoidProps(spec);
  const features = featureIds(spec);

  let w: number, h: number;
  const r = region ? jpRegionById(region) : undefined;
  // 새 건물 가족이 구워져 있고 조수 실행(게임 열쇠)이면: 건물이 줄지어 선 지역(역전·오피스 거리·요코초·신사 앞…)은 지역 문법(옛 손 도트 건물) 대신 거리 장면 구성기의 종류로 짓는다 — 한 게임에 건물 가족 하나.
  const newFamily = !!(run.ctx.assistantRun && run.ctx.lookKey?.trim()) && STREET_BAKED && NEW_BUILDING_KITS.length > 0;
  const regionKind = r && newFamily ? sceneKindById(SCENE_KIND_FOR_REGION[r.id]) : undefined;
  if (r && !regionKind) {
    const scale = sizeKey === "small" ? 0.8 : sizeKey === "large" ? 1.25 : 1;
    w = Math.max(40, Math.round(r.size[0] * scale)); h = Math.max(28, Math.round(r.size[1] * scale));
    // 거리 길이(역전): 모델이 고른 길이 → 폭. 안 고르면 씨앗으로 셋 중 하나(늘 같은 폭이면 같은 장면으로 읽힌다).
    if (r.id === "station_plaza") {
      const len = spec.hints?.length === "short" || spec.hints?.length === "medium" || spec.hints?.length === "long" ? spec.hints.length : (["short", "medium", "long"] as const)[Math.abs(baseSeed) % 3]!;
      w = Math.round(w * ({ short: 0.85, medium: 1, long: 1.3 } as const)[len]);
    }
  } else [w, h] = SIZES[sizeKey] ?? SIZES.medium!;
  w = num(spec.hints?.width) ?? w; h = num(spec.hints?.height) ?? h;
  w = Math.max(40, Math.min(200, Math.round(w))); h = Math.max(28, Math.min(200, Math.round(h)));

  const mapId = prepareStreetMap(run, spec, targetMap(run, spec, previous), w, h, warnings);
  if (!mapId) return { ok: false, mapIds: [], summary: "jp_city 맵을 만들지 못했다", warnings, missingArt: missing, calls: run.calls.slice(first) };

  let args: Record<string, unknown>;
  let seed = baseSeed;
  let kind: JpState["kind"];
  if (r && !regionKind) {
    kind = "region";
    args = { mapId, region: r.id, seed, replace: true, layout: stationLayout(spec) };
    if (features.length) warnings.push(`features ${features.join("·")} — ${r.ko} 지도는 지역 문법대로 놓아 하나씩 확인하지 않았다`);
  } else {
    kind = "street";
    // hints.style 에 거리 종류 id(ekimae·kawazoi …)가 오면 그 종류로 짓는다. 도구가 장면 구성기로 짓는 조건(조수 실행의 게임 열쇠, 또는 이름 붙인 종류)이면 미리 보기도 그 계획으로.
    const named = [spec.preset, spec.hints?.style].map((v) => (typeof v === "string" ? sceneKindById(v.trim()) : undefined)).find(Boolean) ?? regionKind;
    const namedStyle = asStreetStyle(named?.styles[0]);
    const style: JpStreetStyle = namedStyle ?? pickStyle(spec);
    const gameKey = run.ctx.assistantRun && run.ctx.lookKey?.trim() ? run.ctx.lookKey : named ? "default" : undefined;
    const sceneView: SceneView | undefined = gameKey ? { key: gameKey, crosswalkTile: sceneCrosswalkTile(run.ctx.project.tilesets[JP_CITY_ID]), ...(named ? { kind: named.id } : {}) } : undefined;
    // 요청 feature 하나하나(정확한 id): 소품 id → 계획 확인 · houses → 집 섞기 · 가게 → 키트 id(새 가족 거리) 또는 옛 가게 id(옛 거리) · 그 밖은 정직하게 못 함.
    // hints.shops(«konbini,ramen»)도 가게 목록으로 같은 길을 탄다. 이름·별칭·가까운 이름으로 찾지 않는다.
    const hintShops = typeof spec.hints?.shops === "string" ? spec.hints.shops.split(/[,·\s]+/u).map((x) => x.trim()).filter(Boolean) : [];
    const checks = new Map<string, (p: PlanView) => boolean>();
    const shopSet = new Set<string>();
    let wantHouses = false;
    const addShop = (wd: string): void => {
      const id = wd.toLowerCase();
      if (id === HOUSES_FEATURE) { wantHouses = true; return; }
      const shop = newFamily ? jpKitForFeature(wd) : OLD_STREET_SHOPS.has(id) ? id : undefined;
      if (shop) { shopSet.add(shop); return; }
      missing.push(newFamily
        ? `${wd}(거리 feature id 가 아니다 — 가게는 키트 꼬리 ${KIT_TAILS_LINE.split(" ").slice(0, 6).join("·")}… 또는 키트 id, 소품은 ${Object.keys(JP_STREET_PROPS).join("·")})`
        : `${wd}(거리 feature id 가 아니다 — 가게 ${[...OLD_STREET_SHOPS].join("·")}, 소품 ${Object.keys(JP_STREET_PROPS).join("·")})`);
    };
    for (const wd of features) {
      const id = wd.toLowerCase();
      const prop = Object.hasOwn(JP_STREET_PROPS, id) ? JP_STREET_PROPS[id] : undefined;
      if (prop) { checks.set(prop[0], prop[1]); continue; }
      addShop(wd);
    }
    for (const wd of hintShops) addShop(wd);
    const shops = [...shopSet];
    const shopsFor = (st: JpStreetStyle): string[] => (st !== "residential" && wantHouses && !shops.includes("house") ? [...shops, "house"] : shops);
    // 씨앗 고르기: 같은 크기·짜임·가게로 계획을 미리 보고(순수 함수) 요청 소품이 다 들어가는 첫 씨앗. 공원은 주택가 짜임에서 더 잘 나온다.
    let bestSeed = baseSeed, bestScore = -1, bestStyle = style;
    // 요청 소품이 다 안 들어가면 다른 짜임(상가↔주택가)도 본다 — 바꿨으면 경고로 알린다.
    // 주택가·골목 요청은 상가 짜임으로 넘어가지 않는다(2026-10-23 3차: 「주택가 골목」이 이자카야·사무소 거리로 바뀌어 «집 서너 채»를 못 지켰다).
    // 소품 하나를 못 넣는 쪽이 집 거리를 상가로 바꾸는 쪽보다 낫다 — 못 넣은 소품은 missingArt 로 정직하게 알린다.
    // 다른 짜임으로 넘어갈 때 집 거리(주택가·골목)는 집 거리끼리 — 모델이 고른 짜임으로 본다(이름 낱말로 보지 않는다).
    const homey = style === "residential" || style === "shitamachi";
    const styles: JpStreetStyle[] = named ? [style] : homey
      ? [style, ...(["residential", "shitamachi"] as const).filter((st) => st !== style)]
      : [style, ...(["residential", "shopping"] as const).filter((st) => st !== style)];
    outer: for (const st of styles) {
      for (let s = baseSeed; s < baseSeed + 40; s++) {
        const view = planView(mapId, w, h, s, st, shopsFor(st), sceneView);
        // 요청한 가게가 실제로 선 수도 센다(가게 하나 = 소품 둘) — 다 선 씨앗을 고른다.
        const stood = newFamily ? shops.filter((id) => view.ids.some((v) => v.endsWith(`/${id}`))).length : 0;
        const score = [...checks].reduce((n, [what, f]) => n + (f(view) ? (what === "공원" ? 3 : 1) : 0), 0) + stood * 2; // 공원은 구획 하나라 소품보다 무겁다
        if (score > bestScore) { bestScore = score; bestSeed = s; bestStyle = st; }
        if (score === checks.size + (checks.has("공원") ? 2 : 0) + (newFamily ? shops.length * 2 : 0)) break outer;
      }
    }
    if (bestStyle !== style) warnings.push(`요청 소품이 ${style} 짜임에는 함께 안 들어가 ${bestStyle} 짜임으로 짰다`);
    const finalShops = shopsFor(bestStyle);
    const finalView = planView(mapId, w, h, bestSeed, bestStyle, finalShops, sceneView);
    for (const [what, f] of checks) if (!f(finalView)) missing.push(`${what}(씨앗 40개 안에서 이 크기·짜임 거리에 함께 못 놓음)`);
    if (newFamily) for (const id of shops) if (!finalView.ids.some((v) => v.endsWith(`/${id}`))) missing.push(`${NEW_BUILDING_KITS.find((b) => b.id === id)?.ko ?? id}(${id} — 이 크기 거리에 자리가 없어 못 세움. 더 큰 size 로 짓는다)`);
    seed = bestSeed;
    args = { mapId, seed, style: named ? named.id : bestStyle, replace: true, ...(finalShops.length ? { shops: finalShops } : {}), ...(avoid.length ? { avoidProps: avoid } : {}),
      ...(typeof spec.hints?.parkForest === "string" ? { parkForest: spec.hints.parkForest } : {}) };
  }
  const res = run.call(kind === "region" ? "compose_jp_region" : "compose_jp_city_street", args);
  const calls = run.calls.slice(first);
  if (!res.ok) return { ok: false, mapIds: [mapId], summary: `일본 거리 짓기 실패: ${res.summary}`, warnings: [...warnings, ...(res.issues ?? []).map((i) => i.message)], missingArt: missing, calls, state: prev };
  // 도구의 «자리가 없어 못 세웠다»는 위에서 missingArt 로 이미 적었다.
  // 쓰기 도구의 경고는 diff.warnings 로 온다(«무엇으로 세웠다» · 닿지 않는 문 · 키운 맵).
  const toolWarnings = [...(res.warnings ?? []), ...((res as { diff?: { warnings?: string[] } }).diff?.warnings ?? [])];
  warnings.push(...toolWarnings.filter((m, i) => toolWarnings.indexOf(m) === i && !warnings.includes(m) && !(newFamily && m.includes("자리가 없어 못 세웠다"))));
  const data = (res.data ?? {}) as Record<string, unknown>;
  const freeKits = Array.isArray(data.freeKits) ? (data.freeKits as string[]) : [];
  const rows = Array.isArray(data.walkRows) ? (data.walkRows as number[]) : [];
  const entrance = settleEntrance(run, mapId, rows, warnings);
  const shopsBuilt = Array.isArray(data.shopsBuilt) ? (data.shopsBuilt as string[]) : [];
  // 장면 구성기로 지은 거리는 종류와 장면 벌 이름을 요약에 적는다(모델이 읽는 글 — 영어).
  const sceneNote = typeof data.streetKind === "string" ? ` — street kind «${String(data.streetKindName ?? data.streetKind)}» (${data.streetKind}); scenes: ${(Array.isArray(data.scenes) ? (data.scenes as string[]) : []).join(" · ")}` : "";
  const what = kind === "region" ? `${r!.ko}` : `${String(data.style ?? args.style)} 거리, 건물 ${num(data.built) ?? "?"}채·소품 ${num(data.props) ?? "?"}개${sceneNote}`;
  const state: JpState = { kind, baseSeed: baseSeed - variant * 101, seed, args };
  return {
    ok: true, mapIds: [mapId], ...(entrance ? { entrance } : {}),
    summary: `${spec.name}: ${what} (${w}×${h}, seed ${seed})${shopsBuilt.length ? ` — 문: ${shopsBuilt.slice(0, 6).join(" · ")}` : ""}${freeKits.length ? ` — 같은 화풍으로 더 세울 수 있는 건물 키트(jp-bldg-f-<이름>, 아직 안 선 것): ${freeKits.join(" ")}` : ""}`,
    warnings, missingArt: missing, calls: run.calls.slice(first), state,
  };
}

/** 일본 실내 예제 구성(program) id — spec.preset 에 그대로 쓴다. */
const JP_HOUSE_PROGRAMS: readonly string[] = ["konbini", "supermarket", "ramen", "izakaya", "sushi", "gyudon", "famires", "manga-cafe", "kissaten", "bakery", "bookstore", "pharmacy", "florist", "yaoya", "barber", "sento", "laundry", "koban", "karaoke", "game-center", "pachinko", "cinema", "ryokan", "business-hotel-1f", "hospital-1f", "clinic", "bank", "public-library", "city-hall", "museum-gallery", "mall-1f", "post-office", "kindergarten", "gym", "school-2f", "school-1f", "station-platform", "train-car", "station", "office-1f", "mansion-lobby", "mansion-2ldk", "mokuchin", "apartment-1k", "hiraya", "house-1f"];
/** 실내 판(spec.preset) — 예제 구성 id. */
const JP_HOUSE_PROGRAM_IDS: ReadonlySet<string> = new Set(JP_HOUSE_PROGRAMS);
const JP_HOUSE_PROGRAM_IDS_LINE = [...JP_HOUSE_PROGRAM_IDS].join(" · ");
/** 지역 판 — 카드에 싣는 흔한 지역(그 밖의 compose_jp_region 지역 id 도 받는다). */
const JP_REGION_PRESET_LINE = JP_COMMON_REGIONS.join(" · ");
const UPPER_FLOOR: Record<string, string> = { "house-1f": "house-2f", "school-1f": "school-2f", "office-1f": "office-floor", "mall-1f": "mall-2f", "hospital-1f": "hospital-2f", "business-hotel-1f": "business-hotel-floor" };
/** zones.kind 로 직접 줄 수 있는 일본 집 방 종류(list_hand_interior_parts roomKinds 의 집 쪽). */
const ROOM_KINDS = new Set(["toilet", "kitchen", "hall", "dressing", "ldk", "genkan", "bath", "kids", "washitsu", "bedroom", "study", "oneroom", "unitbath"]);

function buildHouse(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): PlaceBuildResult {
  const first = run.calls.length;
  const warnings: string[] = [];
  const missing: string[] = [];
  const prev = previous?.result.state as JpState | undefined;
  for (const key of Object.keys(spec.hints ?? {})) if (!KNOWN_HINTS.has(key)) warnings.push(`알 수 없는 hints.${key} 는 무시했다`);
  const { seed, baseSeed } = cityInteriorSeed(spec, prev?.baseSeed);
  // 방 직접 지정(zones.kind 가 일본 집 방 종류 id 그대로 — 별칭 표 없음). 아니면 예제 구성.
  const roomZones = (spec.zones ?? []).filter((z) => z.floor === undefined || z.floor === 1).map((z) => z.kind.trim().toLowerCase());
  // 예제 구성(program)은 모델이 고른 spec.preset(예전 이름 hints.program) — 이름·낱말로 고르지 않는다. 판을 고르면 방 직접 지정보다 먼저다.
  const preset = typeof spec.preset === "string" ? spec.preset.trim() : "";
  if (preset && !JP_HOUSE_PROGRAM_IDS.has(preset)) warnings.push(`preset «${preset}» is not a Japanese interior program — built house-1f. Programs: ${JP_HOUSE_PROGRAM_IDS_LINE}`);
  const explicitProgram = preset && JP_HOUSE_PROGRAM_IDS.has(preset) ? preset : typeof spec.hints?.program === "string" ? spec.hints.program.trim() : "";
  const customRooms = !explicitProgram && roomZones.length > 0 && roomZones.every((k) => ROOM_KINDS.has(k));
  if (roomZones.length && !customRooms && !explicitProgram) for (const k of roomZones) if (!ROOM_KINDS.has(k)) missing.push(`${k} 방(일본 집 방 종류에 없음 — 예제 구성으로 지었다)`);
  const program = explicitProgram || "house-1f";
  for (const z of spec.zones ?? []) for (const a of z.anchors ?? []) missing.push(`${a}(주인공 물건 지정은 일본 실내 예제 구성에서 못 함 — 견본 가구 한 벌)`);
  if (spec.exits?.some((e) => e !== "south")) missing.push("남쪽 말고 다른 출구(손 도트 실내는 남쪽 출구만)");

  const target = targetMap(run, spec, previous);
  const layout: Record<string, unknown> = customRooms
    ? { rooms: roomZones.map((kind, i) => ({ id: `${kind}${i + 1}`, kind })), seed }
    : { program, seed };
  const base: Record<string, unknown> = { tileset: JP_CITY_ID, name: spec.name, layout, ...(target ? { mapId: target, replace: true } : {}) };
  let res = run.call("build_hand_interior_room", base);
  if (!res.ok && target) res = run.call("build_hand_interior_room", { ...base, mapId: undefined, replace: undefined });
  if (!res.ok) return { ok: false, mapIds: [], summary: `일본 실내 짓기 실패: ${res.summary}`, warnings, missingArt: missing, calls: run.calls.slice(first), state: prev };
  const data = (res.data ?? {}) as Record<string, unknown>;
  const mapId = String(data.mapId);
  const mapIds = [mapId];
  warnings.push(...(res.warnings ?? []));
  let upperMapId: string | undefined;
  const upper = UPPER_FLOOR[program];
  const wantUpper = (spec.floors ?? 1) >= 2 || (spec.zones ?? []).some((z) => (z.floor ?? 1) >= 2);
  if (wantUpper && (!upper || customRooms)) missing.push(`위층(${customRooms ? "방 직접 지정" : program} 은 위층 예제 구성이 없음)`);
  if (wantUpper && upper && !customRooms) {
    const stair = (Array.isArray(data.travel) ? data.travel as { x: number; y: number }[] : [])[0];
    const prevUp = prev?.upperMapId && run.ctx.project.maps[prev.upperMapId] ? prev.upperMapId : undefined;
    const upBase: Record<string, unknown> = { tileset: JP_CITY_ID, name: `${spec.name} 2층`, layout: { program: upper, seed }, ...(prevUp ? { mapId: prevUp, replace: true } : {}) };
    const up = stair ? run.call("build_hand_interior_room", upBase) : undefined;
    const ud = (up?.data ?? {}) as Record<string, unknown>;
    const upStair = (Array.isArray(ud.travel) ? ud.travel as { x: number; y: number }[] : [])[0];
    const upEntry = (Array.isArray(ud.entrance) ? ud.entrance as { x: number; y: number }[] : [])[0];
    if (!stair) missing.push("위층(1층에 올라가는 계단이 없다)");
    else if (!up?.ok || !upStair || !upEntry) missing.push(`위층 짓기 실패: ${String(up?.summary ?? "").slice(0, 120)}`);
    else {
      upperMapId = String(ud.mapId);
      // 계단 잇기: 1층 계단 칸 → 위층 도착 칸, 위층 계단 구멍 → 1층 계단 곁 걸음 칸(계단 칸 자신은 피한다 — 다시 밟으면 되돌아간다).
      const f1 = run.ctx.project.maps[mapId]!;
      const landing = [[1, 0], [-1, 0], [0, 1], [1, 1], [-1, 1], [0, 2]].map(([dx, dy]) => ({ x: stair.x + dx!, y: stair.y + dy! }))
        .find((c) => c.x >= 0 && c.y >= 0 && c.x < f1.width && c.y < f1.height && isPassable(run.ctx.project, f1, c.x, c.y));
      const down = landing ? run.call("build_hand_interior_room", { ...upBase, mapId: upperMapId, replace: true, links: [{ x: upStair.x, y: upStair.y, toMapId: mapId, toX: landing.x, toY: landing.y, direction: "down" }] }) : undefined;
      const upLink = down?.ok ? run.call("build_hand_interior_room", { ...base, mapId, replace: true, links: [{ x: stair.x, y: stair.y, toMapId: upperMapId, toX: upEntry.x, toY: upEntry.y, direction: "up" }] }) : undefined;
      if (down?.ok && upLink?.ok) mapIds.push(upperMapId);
      else {
        missing.push(`위층 계단 잇기 실패: ${landing ? String((down?.ok ? upLink : down)?.summary ?? "").slice(0, 120) : "1층 계단 곁에 내릴 칸이 없다"}`);
        // 잇지 못한 위층은 고아 맵으로 남기지 않는다(이전 짓기에서 이어 둔 위층이었으면 그대로 둔다).
        if (!prevUp && run.ctx.project.maps[upperMapId]) run.call("remove_map", { mapId: upperMapId });
        upperMapId = prevUp;
      }
    }
  }
  // 들어오는 칸: 출입구 틈 바로 위(틈은 나가는 자리). 시작 맵이면 시작 칸도 거기로.
  const map = run.ctx.project.maps[mapId]!;
  const ent = (Array.isArray(data.entrance) ? data.entrance as { x: number; y: number }[] : [])[0];
  let entrance: { mapId: string; x: number; y: number } | undefined;
  if (ent) {
    const inside = [{ x: ent.x, y: ent.y - 1 }, ent].find((c) => c.y >= 0 && isPassable(run.ctx.project, map, c.x, c.y)) ?? ent;
    entrance = { mapId, ...inside };
    const sp = run.ctx.project.startPos;
    if (run.ctx.project.startMapId === mapId && (!sp || sp.x !== inside.x || sp.y !== inside.y)) run.call("set_start_position", { mapId, x: inside.x, y: inside.y });
  }
  const state: JpState = { kind: "house", baseSeed, seed, args: base, ...(upperMapId ? { upperMapId } : {}) };
  const label = customRooms ? `방 ${roomZones.join("·")}` : `예제 구성 ${program}`;
  return {
    ok: true, mapIds, ...(entrance ? { entrance } : {}),
    summary: `${spec.name}: 일본 실내 ${label} (${num(data.width)}×${num(data.height)}, seed ${seed})${mapIds.length > 1 ? ` + 위층 ${mapIds[1]}(계단 이음)` : ""}`,
    warnings, missingArt: missing, calls: run.calls.slice(first), state,
  };
}

export const JP_CITY_BUILDER: PlaceBuilder = {
  id: "jp-city",
  // 거리·집은 앞의 화풍 빌더(조선·마법 학교·한국 현대)가 받지 않으면 이 빌더가 기본으로 짓는다. 마을은 style jp-modern 일 때만.
  accepts: (spec) => spec.type === "street" || spec.type === "house" || (spec.type === "village" && placeStyleOf(spec) === "jp-modern"),
  build: (run, spec, previous) => (spec.type === "house" ? buildHouse(run, spec, previous) : buildStreet(run, spec, previous)),
};

/** v2 계획 모델에게 주는 일본 도시 지식(≤900자). */
export const JP_CITY_CARD =
  "[Modern Japan type:street|house, style jp-modern] street = one street map; spec.preset picks its layout (shopping default · residential · shitamachi · shotengai · a street kind · a district — list on first use). features = exact ids: " +
  "shops = building kit tails (konbini·ramen·izakaya·kissa… list on first use) or kit ids, props vending·park·crosswalk·signal·bus-stop·post-box·river·bridge·bench·sakura·bicycle·car·lamp, houses. " +
  "size small 40×28 · medium 48×36 · large 60×48. house = one home or shop interior; spec.preset = program id (default house-1f; floors 2 = two floors + stairs). " +
  `Without a preset, zones kind can set rooms directly (ldk·washitsu·bedroom·kitchen·genkan·bath·toilet·study). Props to leave out: hints.avoidProps «bike,vend,car,bench,planter,nobori,cone». After building a street and its interiors, link each shop door with link_jp_city_interior{mapId:street, door:{x,y} from the summary «문: … (x,y)», interiorMapId} — it places both transfers, the door kind and the konbini chime (no extra sound command). People: add_people / add_street_walkers. Towers and subway lines are not possible here (reported). hints: variant·parkForest. For a station front pick the layout yourself: hints.length short|medium|long, hints.plaza rotary|crossing|square, hints.landmark fountain|hachiko|clock|zelkova|kiosk, hints.shops «furuhon,kissa,…» (exact kit tails from ${SHOP_HINT_TAILS}… — full list on first use), hints.mirror — set only what the request decided (every layout has a crosswalk). Leave unmentioned knobs empty — empty varies per run; filled makes the same request always give the same street.`;

/** 판(preset) 목록 — 화풍을 처음 쓸 때(make_place 화풍 관문) 또는 read_specs street 로 준다(지시문 예산). */
export const JP_CITY_PRESETS_CARD =
  "[jp-modern presets] street spec.preset: shopping (default) · residential · shitamachi (alley) · shotengai (covered arcade) · a street kind id · or one district " +
  `(one map = one district grammar): ${JP_REGION_PRESET_LINE} (or any compose_jp_region id). house spec.preset = program id (default house-1f): ${JP_HOUSE_PROGRAM_IDS_LINE}. street features shop kit tails: ${KIT_TAILS_LINE}.`;
