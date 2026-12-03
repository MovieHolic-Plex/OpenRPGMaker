// compose_jp_city_street — 일본 도시(jp_city) 맵 한 장을 씨앗과 가게 목록으로 거리째 짠다.
// 견본을 붙이는 것이 아니라 부품 사전·거리 칸·소품을 규칙으로 엮는다(src/project/jpCityStreetComposer.ts). 같은 인자는 같은 거리, 씨앗이 다르면 다른 거리.
import { JP_REGIONS } from "@/editor/jpCity/japaneseRegionsCatalog";
import { isPassable } from "@/project/collision";
import { isJpCityTileset, JP_CITY_FAMILY, JP_CITY_ID } from "@/project/defaults/jpCity";
import { blankFillTileFor } from "@/project/defaults/defaultMaps";
import { labelStreetBuildings, planJpCityStreet, runJpStreetPlan, type JpStreetStyle } from "@/project/jpCityStreetComposer";
import { planJpCityScene } from "@/project/jpCitySceneComposer";
import { NEW_BUILDING_KITS, SCENE_BUILDINGS, SCENE_KINDS, sceneEn, sceneKindById, sceneKitNear } from "@/project/jpCitySceneKinds";
import { labelSceneBuildings, runJpScenePlan, sceneCrosswalkTile, type SceneBuilt } from "@/project/jpCitySceneRun";
import { flavorAvailable } from "@/project/jpShitamachiStreet";
import { activeKitLook } from "@/project/kitLook";
import { fillLotUses } from "@/project/jpCityLotUse";
import { setLayerTileAt } from "@/project/mapLayers";
import { clearTileStack } from "@/project/mapOverlayTiles";
import type { GameMap, Project } from "@/project/types";
import { inMainWalkComponent, mainWalkComponent } from "@/project/walkComponent";
import { claimStartIfBlank } from "./composerStart";
import { requireMap } from "./mapHelpers";
import { hasJpForestR4, paintJpForestArea } from "@/editor/jpCity/forestPainter";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";

// toolRegistry 가 이 파일을 (jpCityTools 를 거쳐) 불러오므로 레지스트리를 직접 import 하면 순환이다 — 레지스트리가 만들어진 뒤 조회 함수를 꽂는다.
let lookup: (name: string) => ToolDefinition | undefined = () => undefined;
export function bindStreetToolLookup(fn: (name: string) => ToolDefinition | undefined): void { lookup = fn; }

function isUntouched(map: GameMap): boolean {
  return map.lowerTiles.every((t) => t === map.lowerTiles[0]) && map.upperTiles.every((t) => t === -1);
}

function pickStreetStartPos(project: Project, map: GameMap, walkRows: readonly number[]): { x: number; y: number } {
  if (project.startMapId === map.id && isPassable(project, map, project.startPos.x, project.startPos.y)) {
    return project.startPos;
  }
  const cx = Math.floor(map.width / 2), cy = Math.floor(map.height / 2);
  for (const y of walkRows) {
    if (y < 0 || y >= map.height) continue;
    for (let d = 0; d < map.width; d++) {
      for (const x of [cx + d, cx - d]) {
        if (x >= 0 && x < map.width && isPassable(project, map, x, y)) return { x, y };
      }
    }
  }
  for (let r = 0; r < Math.max(map.width, map.height); r++) {
    for (let dy = -r; dy <= r; dy++) {
      for (let dx = -r; dx <= r; dx++) {
        if (Math.abs(dx) !== r && Math.abs(dy) !== r) continue;
        const x = cx + dx, y = cy + dy;
        if (x >= 0 && x < map.width && y >= 0 && y < map.height && isPassable(project, map, x, y)) return { x, y };
      }
    }
  }
  return { x: cx, y: cy };
}


/** avoidProps 낱말 → 키트 id 마디. 모르는 낱말은 그대로 마디로 쓴다. */
const AVOID_PROP_ALIASES: Record<string, string> = { "자전거": "bike", "자판기": "vend", "자동차": "car", "차": "car", "벤치": "bench", "화분": "planter", "노보리": "nobori", "라바콘": "cone" };
function avoidPropPatterns(value: unknown): string[] {
  if (!Array.isArray(value)) return [];
  return [...new Set(value.filter((v): v is string => typeof v === "string").map((v) => v.trim().toLowerCase()).filter(Boolean).map((v) => AVOID_PROP_ALIASES[v] ?? v))];
}
/** 소품 찍기(stamp_object kit:jp_city/…) 중 avoidProps 에 걸린 것인가. */
function avoidedProp(patterns: readonly string[], tool: string, args: Record<string, unknown>): boolean {
  if (!patterns.length || tool !== "stamp_object" || typeof args.objectId !== "string") return false;
  const id = args.objectId.toLowerCase().replace(/^kit:jp_city\//u, "");
  // 길 표시(jp-road-…)는 땅이라 빼지 않는다. 낱말은 id 마디로 맞춘다 — 「car」가 카포트(carport)를 지우지 않게 짧은 낱말(3자 이하)은 마디 전체, 긴 낱말은 마디 앞부분.
  if (!id.startsWith("jp-") || id.startsWith("jp-road-")) return false;
  const parts = id.split("-");
  return patterns.some((p) => parts.some((part) => (p.length <= 3 ? part === p : part.startsWith(p))));
}

/** style 에 거리 종류 id 를 주면 그 종류로 짓는다(id 목록은 enum — 종류 자료 src/assets/jpCityStreetKinds.json). 모델이 읽는 글이라 영어, 짧게. */
const STREET_KIND_NOTE = "Or a street kind id to fix the layout family ";

export const COMPOSE_JP_CITY_STREET_TOOL: ToolDefinition = {
  name: "compose_jp_city_street",
  mode: "write",
  domains: ["tile", "map"],
  fillsCurrentMapId: true,
  description: "일본 도시(jp_city) 맵 한 장을 거리째 짠다 — 뒷줄 건물·보도·도로(횡단보도·차)·앞줄 건물·가로등·자판기·자전거·노보리를 규칙으로 배치한다. 견본을 붙이는 게 아니라 씨앗마다 다른 거리가 나온다. "
    + "shops 에 기획의 가게를 넣으면 그 가게가 먼저 건물이 된다(konbini·izakaya·ramen·cafe·shop·office·apartment·house·machiya·garage·sento·bento). style: shopping(상가 거리) | residential(주택가). "
    + "40×28 보다 작은 맵은 그 크기로 키운다. 손댄 맵은 replace:true 여야 다시 짠다(땅·건물·소품을 지우고, 이벤트는 그대로 둔다 — 건물이 막는 칸 위 이벤트는 옮긴다). 짠 뒤 build_jp_city_building 으로 건물을 고치거나 link_jp_city_interior 로 문마다 실내를 잇는다. "
    + "상가가 아닌 일본 장소(학교·단치·건널목·신사·사찰·성·등산로·계곡·온천 마을·다랑논·항구·해변·무인역 등 30종)는 region 에 list_jp_regions 의 id 를 준다(compose_jp_region 과 같다).",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string", description: "대상 맵 id(생략하면 지금 보는 맵). 칩셋이 jp_city 여야 한다" },
      seed: { type: "integer", minimum: 0, description: "거리 씨앗 — 다른 값이면 다른 거리. 생략하면 0" },
      style: { type: "string", description: STREET_KIND_NOTE + `(${SCENE_KINDS.map((k) => k.id).join(" ")}) ` + "shopping 상가 · residential 주택가 · shitamachi 시타마치 골목(청과 가게·벽돌 술집·자판기 골목·옥상 안테나·골목 계단·콘크리트 판석 보도) · shotengai 쇼텐가이 아케이드 상가(붉은 차양 아케이드·大門通 아치·코인 주차·변압기 전신주)" },
      shops: { type: "array", items: { type: "string" }, description: "거리에 꼭 넣을 가게(앞에서부터 건물에 배정) — 가게 종류 또는 건물 키트 id. 이름이 없으면 가장 가까운 키트로 세우고 알린다" },
      replace: { type: "boolean", description: "이미 칠한 맵을 지우고 다시 짠다" },
      region: { type: "string", enum: JP_REGIONS.map((r) => r.id), description: "일본 지역 30종 id(list_jp_regions) — 주면 style·shops 대신 그 지역 문법으로 짓는다" },
      parkForest: { type: "string", enum: ["grove", "dense", "none"], description: "공원 구획 뒤쪽 잔디에 숲 — grove 덩이 숲(기본) · dense 빽빽한 숲 · none 숲 없음(나무 키트 몇 그루만)" },
      grounding: { type: "boolean", description: "옛 인자 — 무시한다. 숲 나무 밑 땅 그늘(접지)은 늘 켜진다" },
      lotsOnly: { type: "boolean", description: "다시 짜지 않고 이미 지은 jp_city 맵의 남은 빈 대지만 쓰임(코인 주차·골목 자판기·놀이터·텃밭·공사장·광장 꾸밈)으로 채운다 — 건물을 손으로 더하거나 옮긴 뒤 부른다" },
      avoidProps: { type: "array", items: { type: "string" }, description: "이 거리에 두지 않을 소품 — 키트 id 마디(bike·vend·car·bench·planter·nobori·cone…) 또는 자전거·자판기·자동차·벤치·화분·노보리. 예: [\"bike\"] 면 자전거·자전거 거치대·자전거 무리·자전거 보관소를 하나도 찍지 않는다(그 자리는 바닥 그대로 걷는 칸). 길 표시는 빼지 않는다" },
    },
    additionalProperties: false,
  },
  invalidArgsExample: { seed: 3, style: "shopping", shops: ["konbini", "cafe"] },
  run(draft: Project, args): ToolExecResult {
    if (typeof args.region === "string" && args.region) {
      const tool = lookup("compose_jp_region");
      if (!tool) throw new ToolError("도구 compose_jp_region 이 없다", { code: "unknown-tool" });
      return tool.run(draft, { region: args.region, ...(typeof args.mapId === "string" ? { mapId: args.mapId } : {}), ...(typeof args.seed === "number" ? { seed: args.seed } : {}), ...(args.replace === true ? { replace: true } : {}), ...(args.grounding === false ? { grounding: false } : {}) });
    }
    const mapId = typeof args.mapId === "string" && args.mapId.trim() ? args.mapId.trim() : "";
    if (!mapId) throw new ToolError("mapId 가 없고 지금 보는 맵도 없다 — 거리를 짤 jp_city 맵 id 를 준다", { code: "map-not-found" });
    let map = requireMap(draft, mapId);
    const tileset = draft.tilesets[map.tilesetId];
    if (!tileset || !isJpCityTileset(tileset)) {
      throw new ToolError(`맵 '${map.name}'(${mapId}) 의 칩셋 '${map.tilesetId}' 은 일본 도시(${JP_CITY_ID}, 계열 ${JP_CITY_FAMILY})가 아니다 — 이 도구는 jp_city 맵에서만 동작한다.`, { code: "wrong-tileset", mapId });
    }
    const avoid = avoidPropPatterns(args.avoidProps);
    let avoided = 0;
    const avoidNote = () => (avoid.length ? ` 빼 달라는 소품(${avoid.join("·")}) ${avoided}개는 찍지 않았다.` : "");
    if (args.lotsOnly === true) {
      const style0: JpStreetStyle = args.style === "residential" ? "residential" : "shopping";
      const work = structuredClone(draft);                              // 복제본에서 채우고 끝나면 반영(중간 실패로 반쯤 채운 맵이 남지 않게)
      const lot = fillLotUses({ mapId, seed: typeof args.seed === "number" ? args.seed : 0, style: style0, view: () => ({ map: work.maps[mapId]!, tileset: work.tilesets[work.maps[mapId]!.tilesetId]! }), call: (name, a) => {
        if (avoidedProp(avoid, name, a)) { avoided++; return undefined; }
        const tool = lookup(name);
        if (!tool) throw new ToolError(`도구 ${name} 이 없다`, { code: "unknown-tool" });
        return tool.run(work, a).data;
      } });
      draft.maps[mapId] = work.maps[mapId]!;
      for (const [id, ts] of Object.entries(work.tilesets)) draft.tilesets[id] = ts;
      const kinds = [...new Set(lot.uses.map((u) => u.use))].join("·") || "없음";
      return {
        summary: `빈터 쓰임 ${lot.uses.length}곳(${kinds}) · 소품 ${lot.props}개 — 소품 없는 대지 ${(lot.emptyBefore * 100).toFixed(0)}% → ${(lot.emptyAfter * 100).toFixed(0)}%.${avoidNote()} show_map_region 으로 확인한다.`,
        data: { mapId, uses: lot.uses, props: lot.props, emptyBefore: lot.emptyBefore, emptyAfter: lot.emptyAfter },
      };
    }
    if (!isUntouched(map) && args.replace !== true) throw new ToolError("이미 칠한 맵이다 — 지우고 다시 짜려면 replace:true 를 준다(이벤트는 남는다)", { code: "map-not-blank", mapId });
    // style 에 거리 종류 id(ekimae·kawazoi …)가 오면 그 종류로 — 그 종류가 속한 꼴로 읽고, 열쇠 없는 호출이어도 장면 구성기로 짓는다.
    const namedKind = typeof args.style === "string" ? sceneKindById(args.style) : undefined;
    const askedStyle = namedKind ? namedKind.styles[0] : args.style;
    const asked: JpStreetStyle = askedStyle === "residential" || askedStyle === "shitamachi" || askedStyle === "shotengai" ? askedStyle : "shopping";
    const style: JpStreetStyle = (asked === "shitamachi" || asked === "shotengai") && !flavorAvailable(tileset, asked) ? "shopping" : asked;
    const warnings = style !== asked && !activeKitLook() && !namedKind ? [`이 칩셋에 ${asked} 키트가 아직 구워지지 않아 기본 상가 거리(shopping)로 짰다`] : [];
    // 모르는 style 은 거절하지 않는다 — 기본 상가 거리로 짓고 알린다.
    if (typeof args.style === "string" && args.style && !namedKind && askedStyle !== asked) warnings.push(`style '${args.style}' 은 없는 종류라 기본 상가 거리(shopping)로 짰다 — 종류: shopping · residential · shitamachi · shotengai · ${SCENE_KINDS.map((k) => k.id).join(" · ")}`);
    // 작은 맵은 거절하지 않는다 — 거리가 서는 가장 작은 크기(40×28)로 키우고 알린다.
    if (map.width < 40 || map.height < 28) {
      const was = `${map.width}×${map.height}`;
      const resize = lookup("resize_map");
      if (!resize) throw new ToolError("도구 resize_map 이 없다", { code: "unknown-tool" });
      resize.run(draft, { mapId, width: Math.max(40, map.width), height: Math.max(28, map.height) });
      map = requireMap(draft, mapId);
      warnings.push(`맵이 작아(${was}) ${map.width}×${map.height} 로 키워 지었다`);
    }
    const sceneKey = activeKitLook() ?? (namedKind ? "default" : undefined);
    // 요청한 건물: 키트 id(가족을 가리지 않는다) · 가게 종류는 그대로, 그 밖의 이름은 가장 가까운 새 건물 키트로 세우고 무엇으로 세웠는지 알린다.
    const askedShops = Array.isArray(args.shops) ? args.shops.filter((s): s is string => typeof s === "string" && !!s.trim()) : [];
    const shopNotes: string[] = [];
    const shops = !sceneKey ? askedShops : [...new Set(askedShops.map((s) => {
      const name = s.trim();
      if (SCENE_BUILDINGS.some((b) => b.role === name)) return name;
      const near = sceneKitNear(name);
      if (!near) { shopNotes.push(`'${name}' 에 가까운 건물 키트가 없어 세우지 않았다`); return name; }
      if (near.how === "nearest") shopNotes.push(`'${name}' 은(는) 가장 가까운 ${near.kit.ko}(${near.kit.id})로 세웠다`);
      return near.kit.id;
    }))];
    const seed = typeof args.seed === "number" && Number.isInteger(args.seed) ? args.seed : 0;

    // 복제본에서 짠 뒤 성공하면 반영한다 — 중간 실패로 반쯤 지운 맵이 남지 않게.
    const next: Project = { ...draft, maps: { ...draft.maps, [mapId]: structuredClone(map) }, tilesets: { ...draft.tilesets, [map.tilesetId]: structuredClone(draft.tilesets[map.tilesetId]!) } };
    const target = next.maps[mapId]!;
    target.lowerTiles.fill(blankFillTileFor(JP_CITY_ID, 0, next.tilesets[map.tilesetId]!));
    for (let i = 0; i < target.lowerTiles.length; i++) { setLayerTileAt(target, 3, i, -1); setLayerTileAt(target, 4, i, -1); clearTileStack(target, "upper", i); }
    delete target.structurePlacements;
    const crosswalkTile = sceneCrosswalkTile(tileset);
    // 조수가 짓는 거리(게임 열쇠가 켜진 호출)는 거리 장면 구성기로 — 게임마다 종류·톤·건물 순서가 다르다. 열쇠 없는 호출은 옛 배치 그대로(대표작·손 호출).
    const scene = sceneKey ? planJpCityScene({ mapId, width: target.width, height: target.height, seed, style: asked, shops, key: sceneKey, crosswalkTile, ...(namedKind ? { kind: namedKind.id } : {}) }) : undefined;
    const plan = scene ?? planJpCityStreet({ mapId, width: target.width, height: target.height, seed, style, shops, crosswalkTile, ...(avoid.length ? { avoidProps: avoid } : {}) });
    const callStep = (name: string, a: Record<string, unknown>) => {
      if (avoidedProp(avoid, name, a)) { avoided++; return undefined; }
      const tool = lookup(name);
      if (!tool) throw new ToolError(`도구 ${name} 이 없다`, { code: "unknown-tool" });
      const res = tool.run(next, a);
      return (res.data ?? undefined) as { rect?: { x0: number; y0: number; w: number; h: number }; doors?: { x: number; y: number }[] } | undefined;
    };
    const viewNow = () => ({ map: next.maps[mapId]!, tileset: next.tilesets[map.tilesetId]! });
    const outcome = scene
      ? runJpScenePlan(scene, callStep, viewNow, avoid.length ? (id) => { if (!avoidedProp(avoid, "stamp_object", { objectId: `kit:jp_city/${id}` })) return false; avoided++; return true; } : undefined)
      : runJpStreetPlan(plan, callStep, viewNow);
    // 건물이 한 채도 안 선 거리만 실패다(빈 맵이 남는다). 적게 선 거리는 그대로 두고 알린다.
    if (outcome.built < 1) throw new ToolError("거리를 짜지 못했다 — 건물이 한 채도 서지 않았다. 맵을 더 크게 하거나 다른 seed 를 준다", { code: "compose-failed", mapId });
    if (outcome.built < 4) warnings.push(`건물이 ${outcome.built}채만 섰다 — 더 채우려면 맵을 키우거나 다른 seed 로 다시 짠다`);
    // 요청한 건물 가운데 자리가 없어 못 선 것, 그리고 이 거리와 같은 화풍으로 손으로 더 세울 수 있는 건물 키트(아직 안 선 것).
    const stoodIds = new Set((scene?.placed ?? []).flatMap((p) => (p.kit ? [p.kit.id, p.role] : [p.role])));
    if (scene) for (const s of shops) if (!stoodIds.has(s) && !shopNotes.some((n) => n.startsWith(`'${s}'`))) shopNotes.push(`${SCENE_BUILDINGS.find((b) => b.id === s)?.ko ?? s}(${s})은(는) 이 크기 거리에 자리가 없어 못 세웠다 — 더 큰 맵에 짓거나 stamp_object 로 직접 세운다`);
    warnings.push(...shopNotes);
    const freeKits = scene?.fable ? NEW_BUILDING_KITS.filter((b) => !stoodIds.has(b.id)).map((b) => b.id.slice("jp-bldg-f-".length)) : [];
    const kitNote = freeKits.length ? ` 같은 화풍으로 더 세울 수 있는 건물 키트(jp-bldg-f-<이름>, 아직 안 선 것): ${freeKits.join(" ")}.` : "";
    const built = next.maps[mapId]!;
    // 공원 숲: 공원 구획 뒤쪽(북쪽) 절반 남짓 잔디에 나무 composer 숲(입구 판석·연못·벤치·나무 키트 칸은 건너뛴다).
    let parkForestCells = 0;
    const parkForest = args.parkForest === "dense" || args.parkForest === "none" ? args.parkForest : "grove";
    if (parkForest !== "none" && plan.parks?.length && hasJpForestR4(next.tilesets[map.tilesetId]!)) {
      const want = new Uint8Array(built.width * built.height);
      for (const p of plan.parks) {
        const rows = Math.max(4, Math.ceil(p.h * 0.55));
        for (let y = Math.max(0, p.y); y < Math.min(built.height, p.y + rows); y++) for (let x = Math.max(0, p.x); x < Math.min(built.width, p.x + p.w); x++) want[y * built.width + x] = 1;
      }
      parkForestCells = paintJpForestArea(built, next.tilesets[map.tilesetId]!, want, { forestType: parkForest, grounding: args.grounding !== false, seed })?.floorCells ?? 0;
    }
    built.locations = (built.locations ?? []).filter((l) => !(l.tags ?? []).includes("jp-building"));    // 다시 짜면 옛 건물 위치 이름표는 지운다
    const labels = scene ? labelSceneBuildings(built, outcome.buildings as SceneBuilt[]) : labelStreetBuildings(built, outcome.buildings);
    // 문 앞이 큰길에서 걸어서 닿지 않는 건물(맵 끝 뒷골목에 갇힌 남쪽 줄 등)은 이름표에 적고 경고한다 — link_jp_city_interior 가 거부한다.
    const walk = mainWalkComponent(next, built);
    const deadDoors: string[] = [];
    for (const loc of built.locations ?? []) {
      if (!(loc.tags ?? []).includes("jp-building")) continue;
      const m = /문 앞 접근칸 \((\d+),(\d+)\)/u.exec(loc.note ?? "");
      if (!m || inMainWalkComponent(walk, built, { x: Number(m[1]), y: Number(m[2]) })) continue;
      loc.note = `${loc.note} · 문 앞이 큰길에서 걸어서 닿지 않음 — 실내를 잇지 말 것`;
      deadDoors.push(`${loc.name} (${m[1]},${Number(m[2]) - 1})`);
    }
    if (deadDoors.length) warnings.push(`큰길에서 걸어서 닿지 않는 건물 문 ${deadDoors.length}곳: ${deadDoors.join(" · ")} — 이 문에는 실내를 잇지 않는다(다른 문을 쓰거나 seed 를 바꾼다)`);
    draft.maps[mapId] = built;
    for (const [id, ts] of Object.entries(next.tilesets)) draft.tilesets[id] = ts;
    const startNote = claimStartIfBlank(draft, mapId, pickStreetStartPos(draft, built, plan.walkRows)).note;
    return {
      summary: `${plan.summary} — 건물 ${outcome.built}채(못 지은 자리 ${outcome.skipped}) · 소품 ${outcome.props}개, 빈터 쓰임 ${outcome.lotUses.length}곳(${[...new Set(outcome.lotUses.map((u) => u.use))].join("·") || "없음"})${parkForestCells ? `, 공원 숲 ${parkForestCells}칸` : ""}. 건물 문: ${labels.join(" · ")}. 문마다 가게에 맞는 실내를 link_jp_city_interior 로 잇는다(건물 이름표는 list_map_locations).${kitNote}${avoidNote()}${startNote}`,
      data: { mapId, seed, style: scene ? asked : style, ...(scene ? { streetKind: scene.kind.id, streetKindName: scene.kind.en, scenes: scene.scenes.map(sceneEn), blockUses: scene.pieces } : {}), parkForestCells, shopsBuilt: labels, ...(shopNotes.length ? { shopNotes } : {}), ...(freeKits.length ? { freeKits } : {}), built: outcome.built, skipped: outcome.skipped, props: outcome.props - avoided, walkRows: plan.walkRows, ...(avoid.length ? { avoidedProps: avoided } : {}) },
      ...(warnings.length ? { warnings } : {}),
    };
  },
};
