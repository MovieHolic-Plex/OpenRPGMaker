// 조수 v2 한국 현대 도시 빌더 — 「현대 한국·서울」 요청의 거리·실내를 modern_city 칩셋으로 짓는다.
//   거리: compose_modern_city_street({korean:true}) — 한글 입간판·점자 블록·버스 쉘터. 일본 거리(jp_city)는 역 이름·간판이 가나라 한국 배경에 못 쓴다
//         (2026-10-25 조수만으로 게임 만들기 G8: 「현대 한국」 연애 게임 거리에 「さくら駅」).
//   실내: build_hand_interior_room({tileset:"modern_city", layout:{program}}) — 카페(바 카운터·좌석)·편의점·지하철역·사무실…
//         (G9: 카페 「온기」가 일본 집 거실 ldk 10×7 로 지어졌다).
// 모델은 칸·좌표를 쓰지 않는다. 못 하는 것은 missingArt 로 정직하게 보고한다.
import { districtKindFromTitle } from "@/project/modernCityDistrictKinds";
import { cityInteriorSeed } from "./cityInteriorSeed";
import { FACILITY_CATALOG } from "@/editor/handInterior/facilityVenues";
import { NEIGHBORHOOD_KONBINI } from "@/editor/handInterior/neighborhoodKonbini";
import { isBlankMap } from "@/editor/tools/mapEmptiness";
import { isPassable } from "@/project/collision";
import { labelHasWord, labelWithoutNotes } from "@/project/labelWords";
import type { Project } from "@/project/types";
import type { BuildRun, PlaceBuildResult, PlaceBuilder, PlaceRecord, PlaceSpec } from "../../shared/types";

const MODERN_CITY_ID = "modern_city";

/** 한국 현대 배경 낱말 — 요청 원문이나 명세에 있으면 거리·집을 이 빌더가 맡는다. 「조선」 같은 옛 한국은 아니다. */
const KR_MODERN_WORDS = /kr-modern|korea|서울|부산|인천|대구|대전|홍대|강남|명동|신촌|이태원|성수|현대\s*한국|한국\s*(?:현대|도시|거리|동네|배경)|한국의\s*(?:도시|거리|동네)/iu;

/** make_place·make_game 이 원문 요청을 보고 명세에 문화권 표시를 붙인다(계획 모델이 style 을 빠뜨려도 일본 거리로 새지 않게). */
export function localizePlaceSpec<T extends PlaceSpec>(spec: T, task: string): T {
  if (spec.type !== "street" && spec.type !== "house") return spec;
  if (/jp-modern|japan|일본|fantasy|판타지|wizard|sengoku/iu.test(spec.style ?? "")) return spec;
  if (!KR_MODERN_WORDS.test(task) && !KR_MODERN_WORDS.test(`${spec.name} ${spec.style ?? ""} ${spec.theme ?? ""}`)) return spec;
  return /kr-modern/iu.test(spec.style ?? "") ? spec : { ...spec, style: spec.style ? `${spec.style} kr-modern` : "kr-modern" };
}

export const MODERN_KR_CARD =
  "[Modern Korea type:street|house, style kr-modern] Use for Seoul or modern Korea. " +
  "street = Korean district, sized to the requested shops. For a specific setting use hints.district: sangga-alley, villa-town, apt-complex, blvd-office, market, campus-town, riverside, station-front. " +
  "features can request shops: 편의점, 카페, 은행, 병원, 사무실, 호텔, 백화점, 아파트, 주택, 빵집, 우체국, 경찰서. " +
  "house = one interior in that city: PC방 (PC bang: gaming seats, counter, snack bar) · 고깃집/삼겹살집 (Korean BBQ) · 실내포차/치킨호프 (pocha, draft beer) · 분식집/국밥집 (tteokbokki, kimbap, gukbap) · 코인노래방/당구장 (coin karaoke, billiards) · 스터디카페/헬스장 (study cafe, fitness gym) · 찜질방/불가마 (Korean sauna) · 카페 (bar counter, seats) · 편의점 · 지하철역 (subway station) · 사무실 · 아파트 · 빌딩 로비 (lobby) · 은행 · 병원 · 마트 · 백화점 · 영화관 (cinema) · 식당 (restaurant) · 미술관 (gallery) · 도서관 (library) · 시청 (city hall) · 의원 (clinic) · 빵집 카페 · 창고 (warehouse). Use the full venue name or hints.program.";

type Rule = readonly [RegExp, string];
const has = (text: string, re: RegExp): boolean => re.test(text);
const num = (v: unknown): number | undefined => (typeof v === "number" && Number.isFinite(v) ? v : undefined);
const textOf = (spec: PlaceSpec): string => [spec.name, spec.theme, ...(spec.features ?? []), ...(spec.zones ?? []).map((z) => `${z.kind} ${z.purpose ?? ""}`)].join(" ");

/** 실내 낱말 → modern_city 예제 구성(program). 앞이 우선 — 이름 낱말이 방 종류(zones)보다 먼저다. */
const PROGRAM_RULES: readonly Rule[] = [
  [/pc\s*방|피시방|pc[\s_-]?bang|게임방/iu, "mc_pcbang"],
  [/고깃집|고기집|삼겹살집|숯불갈비|한우집|구이집/iu, "mc_kbbq"],
  [/실내\s*포차|포장마차|포차|치킨\s*호프|치킨집|호프집|생맥주집/iu, "mc_pocha"],
  [/분식집|분식|떡볶이집|김밥집|국밥집|순대국집/iu, "mc_bunsik"],
  [/코인\s*노래방|동전\s*노래방|코노|노래\s*연습장|당구장/iu, "mc_coin_karaoke"],
  [/스터디\s*카페|독서실|헬스장|피트니스|pt\s*샵/iu, "mc_studycafe"],
  [/찜질방|불가마|한증막|사우나/iu, "mc_jjimjilbang"],
  [/올리브영|다이소|드럭\s*스토어|생활\s*용품점|화장품\s*가게/iu, "mc_olive_daiso"],
  [/입시\s*학원|수학\s*학원|영어\s*학원|미술\s*학원|피아노\s*학원|음악\s*학원|종합\s*학원|보습\s*학원|학원/iu, "mc_hagwon"],
  [/보드\s*게임\s*카페|보드\s*게임방|방탈출\s*카페|방탈출/iu, "mc_board_escape"],
  [/헤어\s*살롱|헤어샵|미용실|네일샵|뷰티\s*살롱/iu, "mc_kr_salon"],
  [/예식장|결혼식장|웨딩홀|장례식장|연회장/iu, "mc_wedding_hall"],
  [/군부대|생활관|내무반|충성\s*마트|군\s*마트|\bpx\b/iu, "mc_barracks_px"],
  [/bakery|빵집|베이커리/i, "mc_bakery_cafe"], [/cafe|café|coffee|카페|커피|찻집|바리스타/i, "cafe"], [/konbini|convenience|편의점/i, "konbini"],
  [/subway|metro|지하철|전철|승강장|역사|(?:^|\s)역(?:$|\s)/i, "subway-station"], [/concourse|대합실|환승/i, "concourse"],
  [/department|백화점/i, "department-store"], [/super|mart|마트|슈퍼/i, "supermarket-mart"], [/hospital|병원|병동/i, "hospital-ward"], [/clinic|의원|내과|치과/i, "clinic"],
  [/cinema|movie|영화관|오락실|arcade/i, "cinema-arcade"], [/restaurant|bar|식당|레스토랑|술집|(?:^|\s)바(?:$|\s)/i, "restaurant-bar"], [/museum|gallery|미술관|박물관/i, "museum-gallery"],
  [/library|도서관/i, "library"], [/city hall|시청|구청|주민센터/i, "city-hall"], [/bank|은행/i, "bank"], [/office|사무실|오피스|회사/i, "office-floor"],
  [/lobby|로비/i, "lobby"], [/warehouse|창고/i, "warehouse"], [/apartment|아파트|원룸|오피스텔|집|자취|방|home|house/i, "apartment"],
];

// A general request for these venues keeps the existing floor plan. A more specific catalog name can select a larger facility.
const DEFAULT_VENUES = new Set(["cafe", "konbini", "cinema-arcade", "warehouse"]);
const KR_PRIORITY_VENUES = new Set([
  "mc_pcbang", "mc_kbbq", "mc_pocha", "mc_bunsik", "mc_coin_karaoke", "mc_studycafe", "mc_jjimjilbang",
  "mc_olive_daiso", "mc_hagwon", "mc_board_escape", "mc_kr_salon", "mc_wedding_hall", "mc_barracks_px",
]);
const venueNameSize = (name: string) => name.replace(/[^\p{L}\p{N}]/gu, "").length;
const flexibleSpacing = (name: string): RegExp | undefined => {
  if (!/^[가-힣\s]+$/u.test(name)) return undefined;
  const syllables = [...name.replace(/\s+/gu, "")].join("\\s*");
  return new RegExp(`(?<![\\p{L}\\p{N}])${syllables}(?![\\p{L}\\p{N}])`, "gu");
};
const FACILITY_NAMES = FACILITY_CATALOG.flatMap((entry) =>
  [...new Set([labelWithoutNotes(entry.ko).trim(), entry.map, entry.program, ...(entry.aliases ?? [])])]
    .map((name) => ({ name, spacing: flexibleSpacing(name), size: venueNameSize(name), program: entry.program })))
  .filter(({ size }) => size > 0)
  .sort((a, b) => b.size - a.size);

function matchProgram(text: string): { program: string; fallback?: string } | undefined {
  const facility = FACILITY_NAMES.find(({ name, spacing }) => labelHasWord(spacing ? text.replace(spacing, name) : text, name));
  for (const [rule, program] of PROGRAM_RULES) {
    const match = rule.exec(text);
    if (!match) continue;
    const precise = facility && !KR_PRIORITY_VENUES.has(program) && (!DEFAULT_VENUES.has(program) || facility.size > venueNameSize(match[0]));
    return { program: precise ? facility.program : program, fallback: program };
  }
  return facility ? { program: facility.program } : undefined;
}

function inferProgram(spec: PlaceSpec): string | undefined {
  const named = matchProgram(spec.name);
  if (!named) return matchProgram(textOf(spec))?.program;
  if (named.program !== named.fallback || !spec.theme) return named.program;
  const theme = matchProgram(spec.theme);
  // A more specific theme can refine a generic name when both refer to the same kind of venue.
  return theme?.fallback === named.program ? theme.program : named.program;
}

function targetMap(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): string | undefined {
  if (previous?.result.mapIds[0] && run.ctx.project.maps[previous.result.mapIds[0]]) return previous.result.mapIds[0];
  if (spec.mapId && run.ctx.project.maps[spec.mapId]) return spec.mapId;
  const cur = run.ctx.currentMapId ? run.ctx.project.maps[run.ctx.currentMapId] : undefined;
  if (cur && isBlankMap(cur)) return cur.id;
  return undefined;
}

/** 거리 맵: 같은 칩셋이면 크기만 맞추고, 빈 다른 칩셋 맵이면 같은 id 로 다시 만든다(옛 바탕 칸이 막힌 칸이 되지 않게). */
function prepareStreetMap(run: BuildRun, spec: PlaceSpec, target: string | undefined, w: number, h: number, warnings: string[]): string | undefined {
  const project: Project = run.ctx.project;
  const map = target ? project.maps[target] : undefined;
  if (map && map.tilesetId === MODERN_CITY_ID) {
    if (map.width !== w || map.height !== h) run.call("resize_map", { mapId: map.id, width: w, height: h });
    return map.id;
  }
  let reuseId: string | undefined;
  let spare: string | undefined;
  if (map && isBlankMap(map)) {
    const tmp = run.call("create_map", { name: "임시", width: 3, height: 3, tilesetId: MODERN_CITY_ID });
    spare = tmp.ok ? (tmp.data as { mapId?: string } | undefined)?.mapId : undefined;
    if (run.call("remove_map", { mapId: map.id }).ok) reuseId = map.id;
    else warnings.push(`빈 맵 ${map.id} 를 비우지 못해 새 맵에 지었다`);
  } else if (map) warnings.push(`맵 ${map.id} 는 다른 칩셋(${map.tilesetId})의 손댄 맵이라 덮지 않고 새 맵에 지었다`);
  const made = run.call("create_map", { name: spec.name, width: w, height: h, tilesetId: MODERN_CITY_ID, ...(reuseId ? { id: reuseId } : {}) });
  const id = (made.data as { mapId?: string } | undefined)?.mapId;
  if (spare && run.ctx.project.maps[spare]) run.call("remove_map", { mapId: spare });
  return made.ok && typeof id === "string" ? id : undefined;
}

const SHOP_WORDS: readonly Rule[] = [
  [/편의점|convenience|konbini/i, "편의점"], [/카페|커피|cafe|찻집/i, "카페"], [/은행|bank/i, "은행"], [/병원|의원|hospital|clinic/i, "병원"],
  [/사무|오피스|회사|office/i, "사무실"], [/호텔|hotel/i, "호텔"], [/백화점|department/i, "백화점"], [/아파트|apartment|오피스텔/i, "아파트"],
  [/주택|house/i, "주택"], [/빵집|베이커리|bakery/i, "빵집"], [/우체국|post office/i, "우체국"], [/경찰|파출소|police/i, "경찰서"], [/창고|warehouse/i, "창고"],
];

interface KrState { readonly seed: number; readonly baseSeed?: number; readonly program?: string; readonly district?: string }

function buildStreet(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): PlaceBuildResult {
  const first = run.calls.length;
  const warnings: string[] = [];
  const missing: string[] = [];
  const prev = previous?.result.state as KrState | undefined;
  const text = textOf(spec);
  // 크기를 안 주면 가게 수로 정한다 — 가게 다섯의 동네 거리를 60×48 로 지었더니 새 플레이어가 한 시간 동안 집 현관을 못 찾았다(J95).
  const wanted = SHOP_WORDS.filter(([re]) => has(text, re)).length;
  const size = spec.size ?? (wanted <= 3 ? "small" : wanted <= 6 ? "medium" : "large");
  let [w, h] = size === "small" ? [44, 34] : size === "medium" ? [52, 40] : [60, 48];
  w = Math.max(40, Math.min(80, Math.round(num(spec.hints?.width) ?? w))); h = Math.max(30, Math.min(64, Math.round(num(spec.hints?.height) ?? h)));
  const mapId = prepareStreetMap(run, spec, targetMap(run, spec, previous), w, h, warnings);
  if (!mapId) return { ok: false, mapIds: [], summary: "modern_city 맵을 만들지 못했다", warnings, missingArt: missing, calls: run.calls.slice(first) };
  const shops = [...new Set(SHOP_WORDS.filter(([re]) => has(text, re)).map(([, s]) => s))];
  if (/subway|지하철|전철|역/iu.test(text)) warnings.push("지하철 입구 계단은 거리에 서지만 승강장은 house(지하철역)로 따로 지어 잇는다");
  const baseSeed = Math.max(0, Math.floor(num(spec.hints?.seed) ?? prev?.seed ?? (spec.salt ?? 0) % 9973));
  // 지구 종류: 명세가 이름을 주면 그 종류, 아니면 구성기가 게임 열쇠·씨앗·요청 사실(크기·가게 수)로 고른다. 고쳐 지을 때는 처음 고른 종류를 지킨다.
  const hint = typeof spec.hints?.district === "string" ? spec.hints.district.trim() : "";
  // A saved pre-district street has a seed but no district. Keep its original street plan on rebuild.
  const district = hint || (prev ? prev.district : districtKindFromTitle(spec.name)?.id ?? "auto");
  const args = { mapId, korean: true, ...(district ? { district } : {}), replace: true, ...(shops.length ? { shops } : {}) };
  let res = run.call("compose_modern_city_street", { ...args, seed: baseSeed });
  let seed = baseSeed;
  for (let k = 1; !res.ok && k <= 6; k++) { seed = baseSeed + k; res = run.call("compose_modern_city_street", { ...args, seed }); }
  if (!res.ok) return { ok: false, mapIds: [mapId], summary: `한국 거리 짓기 실패: ${res.summary}`, warnings: [...warnings, ...(res.issues ?? []).map((i) => i.message)], missingArt: missing, calls: run.calls.slice(first), state: prev };
  warnings.push(...(res.warnings ?? []));
  const data = (res.data ?? {}) as { start?: { x: number; y: number }; buildings?: { name: string; program: string | null }[]; district?: { id: string } | null };
  const kind = data.district ?? undefined;
  const start = data.start;
  const built = (data.buildings ?? []).map((b) => b.name);
  for (const s of shops) if (!built.some((b) => b.includes(s.slice(0, 2)))) missing.push(`${s}(거리 구성기가 이 크기 거리에 못 세움)`);
  // 같은 가게가 둘(「카페」·「카페 2」)이면 이야기의 가게가 어느 쪽인지 헷갈린다 — 이어 줄 한 곳 말고는 문을 잠근 간판으로 남는다(J95 미끼 카페).
  const twins = built.filter((b) => / \d+$/u.test(b));
  if (twins.length) warnings.push(`같은 종류 가게가 여럿이다(${twins.join(" · ")}) — 이야기에 나오는 가게 하나만 실내와 잇고, 나머지는 들어갈 수 없다는 안내가 뜨는지 확인한다. 새 플레이어가 간판만 보고 엉뚱한 가게로 간다.`);
  return {
    ok: true, mapIds: [mapId], ...(start ? { entrance: { mapId, ...start } } : {}),
    summary: `${spec.name}: 한국 도시 거리 ${w}×${h}(seed ${seed}${kind ? `, district ${kind.id}` : ""}) — 건물 ${built.length}채${built.length ? `: ${built.slice(0, 8).join(" · ")}` : ""}. 건물 문은 그 실내(house kr-modern)와 link_modern_city_interior 로 잇는다`,
    warnings, missingArt: missing, calls: run.calls.slice(first), state: { seed, ...(kind ? { district: kind.id } : {}) } satisfies KrState,
  };
}

function buildHouse(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): PlaceBuildResult {
  const first = run.calls.length;
  const warnings: string[] = [];
  const missing: string[] = [];
  const prev = previous?.result.state as KrState | undefined;
  const inferredProgram = inferProgram(spec);
  const target = targetMap(run, spec, previous);
  const existing = target ? run.ctx.project.maps[target] : undefined;
  // Keep the saved program when the place still asks for the same kind of venue.
  const savedProgram = previous && (!inferredProgram || inferredProgram === inferProgram(previous.spec)) ? prev?.program : undefined;
  const newStore = inferredProgram === "konbini" && spec.hints?.seed === undefined && !previous && (!existing || isBlankMap(existing));
  const explicitProgram = typeof spec.hints?.program === "string" ? spec.hints.program.trim() : "";
  const program = explicitProgram || (savedProgram ?? (newStore ? NEIGHBORHOOD_KONBINI : inferredProgram ?? "apartment"));
  const selected = cityInteriorSeed(spec, prev?.baseSeed ?? prev?.seed);
  // 예전 한국 실내는 variant를 기록만 했다. 이름·가구만 고칠 때는 실제로 지은 씨앗을 유지한다.
  const sameSelection = previous?.spec.hints?.seed === spec.hints?.seed && previous?.spec.hints?.variant === spec.hints?.variant;
  const seed = prev && sameSelection ? prev.seed : Math.floor(selected.seed);
  const baseSeed = selected.baseSeed;
  for (const z of spec.zones ?? []) for (const a of z.anchors ?? []) missing.push(`${a}(주인공 물건 지정은 예제 구성에서 못 함 — 견본 가구 한 벌)`);
  if ((spec.floors ?? 1) >= 2) missing.push("위층(한국 도시 실내는 한 층씩 — 위층은 따로 지어 잇는다)");
  const base: Record<string, unknown> = { tileset: MODERN_CITY_ID, name: spec.name, layout: { program, seed }, ...(target ? { mapId: target, replace: true } : {}) };
  let res = run.call("build_hand_interior_room", base);
  if (!res.ok && target) res = run.call("build_hand_interior_room", { ...base, mapId: undefined, replace: undefined });
  if (!res.ok) return { ok: false, mapIds: [], summary: `한국 도시 실내 짓기 실패: ${res.summary}`, warnings, missingArt: missing, calls: run.calls.slice(first), state: prev };
  warnings.push(...(res.warnings ?? []));
  const data = (res.data ?? {}) as Record<string, unknown>;
  const mapId = String(data.mapId);
  const map = run.ctx.project.maps[mapId]!;
  const ent = (Array.isArray(data.entrance) ? data.entrance as { x: number; y: number }[] : [])[0];
  let entrance: { mapId: string; x: number; y: number } | undefined;
  if (ent) {
    const inside = [{ x: ent.x, y: ent.y - 1 }, ent].find((c) => c.y >= 0 && isPassable(run.ctx.project, map, c.x, c.y)) ?? ent;
    entrance = { mapId, ...inside };
    const sp = run.ctx.project.startPos;
    if (run.ctx.project.startMapId === mapId && (!sp || sp.x !== inside.x || sp.y !== inside.y)) run.call("set_start_position", { mapId, x: inside.x, y: inside.y });
  }
  return {
    ok: true, mapIds: [mapId], ...(entrance ? { entrance } : {}),
    summary: `${spec.name}: 한국 도시 실내 ${program} (${num(data.width)}×${num(data.height)}, seed ${seed})`,
    warnings, missingArt: missing, calls: run.calls.slice(first), state: { seed, baseSeed, program } satisfies KrState,
  };
}

export const MODERN_KR_BUILDER: PlaceBuilder = {
  id: "kr-modern",
  accepts: (spec) => (spec.type === "street" || spec.type === "house") && /kr-modern|korea|한국/iu.test(spec.style ?? ""),
  build: (run, spec, previous) => (spec.type === "house" ? buildHouse(run, spec, previous) : buildStreet(run, spec, previous)),
};
