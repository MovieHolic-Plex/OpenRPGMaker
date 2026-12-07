// 조수 v2 한국 현대 도시 빌더 — style kr-modern 명세의 거리·실내를 modern_city 칩셋으로 짓는다. 지구 종류·실내 판은 모델이 고른 spec.preset 으로만 정한다(2026-11-30).
//   거리: compose_modern_city_street({korean:true}) — 한글 입간판·점자 블록·버스 쉘터. 일본 거리(jp_city)는 역 이름·간판이 가나라 한국 배경에 못 쓴다
//         (2026-10-25 조수만으로 게임 만들기 G8: 「현대 한국」 연애 게임 거리에 「さくら駅」).
//   실내: build_hand_interior_room({tileset:"modern_city", layout:{program}}) — 카페(바 카운터·좌석)·편의점·지하철역·사무실…
//         (G9: 카페 「온기」가 일본 집 거실 ldk 10×7 로 지어졌다).
// 모델은 칸·좌표를 쓰지 않는다. 못 하는 것은 missingArt 로 정직하게 보고한다.
import { KR_DISTRICT_KINDS } from "@/project/modernCityDistrictKinds";
import { MODERN_CITY_REGIONS, resolveModernCityRegion } from "@/project/modernCityRegions";
import { placeStyleOf } from "../placeStyles";
import { hasLayout } from "./interiorLayoutBuild";
import { cityInteriorSeed } from "./cityInteriorSeed";
import { FACILITY_CATALOG } from "@/editor/handInterior/facilityVenues";
import { NEIGHBORHOOD_KONBINI } from "@/editor/handInterior/neighborhoodKonbini";
import { isBlankMap } from "@/editor/tools/mapEmptiness";
import { blankCurrentMap } from "../placeTarget";
import { isPassable } from "@/project/collision";
import { labelWithoutNotes } from "@/project/labelWords";
import type { Project } from "@/project/types";
import type { BuildRun, PlaceBuildResult, PlaceBuilder, PlaceRecord, PlaceSpec } from "../../shared/types";

const MODERN_CITY_ID = "modern_city";

const num = (v: unknown): number | undefined => (typeof v === "number" && Number.isFinite(v) ? v : undefined);

/** 실내 판(spec.preset = program id) — 한국 쪽 예제 구성 + 시설 카탈로그. 모델이 고른다 — 이름 낱말로 고르지 않는다. */
const KR_HOUSE_PROGRAMS: readonly { readonly id: string; readonly ko: string }[] = [
  { id: "mc_konbini_jp", ko: "24시 편의점" }, { id: "mc_kr_nonghyup", ko: "농협·하나로마트" },
  { id: "mc_pcbang", ko: "PC방" }, { id: "mc_kbbq", ko: "고깃집" }, { id: "mc_pocha", ko: "실내포차·치킨호프" }, { id: "mc_bunsik", ko: "분식·국밥집" },
  { id: "mc_coin_karaoke", ko: "코인노래방·당구장" }, { id: "mc_studycafe", ko: "스터디카페·헬스장" }, { id: "mc_jjimjilbang", ko: "찜질방" }, { id: "mc_olive_daiso", ko: "올리브영·다이소" },
  { id: "mc_hagwon", ko: "학원" }, { id: "mc_board_escape", ko: "보드게임카페·방탈출" }, { id: "mc_kr_salon", ko: "미용실" }, { id: "mc_wedding_hall", ko: "예식장" }, { id: "mc_barracks_px", ko: "군부대 PX" },
  { id: "mc_vet", ko: "동물병원" }, { id: "mc_kr_dabang", ko: "옛날 다방" }, { id: "mc_kr_gukbap", ko: "장터 국밥집" }, { id: "mc_kr_barber", ko: "이용원·이발관" },
  { id: "cafe", ko: "카페" }, { id: "subway-station", ko: "지하철역" }, { id: "concourse", ko: "역 대합실" }, { id: "department-store", ko: "백화점" },
  { id: "supermarket-mart", ko: "마트" }, { id: "hospital-ward", ko: "병원" }, { id: "clinic", ko: "의원" }, { id: "cinema-arcade", ko: "영화관·오락실" }, { id: "restaurant-bar", ko: "식당·바" },
  { id: "museum-gallery", ko: "미술관" }, { id: "library", ko: "도서관" }, { id: "city-hall", ko: "시청" }, { id: "bank", ko: "은행" }, { id: "office-floor", ko: "사무실" },
  { id: "lobby", ko: "빌딩 로비" }, { id: "warehouse", ko: "창고" }, { id: "apartment", ko: "아파트·원룸" },
  ...FACILITY_CATALOG.map((entry) => ({ id: entry.program, ko: labelWithoutNotes(entry.ko).trim() })),
].filter((p, i, all) => all.findIndex((q) => q.id === p.id) === i);
/** 외관 건물 키트 program: 태그와 구형 별칭 — 목록 카드에는 중복 노출하지 않고 정규 program 으로 연결한다. */
const KR_PROGRAM_ALIASES: Readonly<Record<string, string>> = {
  mc_konbini: "mc_konbini_jp",
  mc_cinema: "cinema-arcade",
  mc_department_store: "department-store",
};
const KR_HOUSE_PROGRAM_IDS = new Set([...KR_HOUSE_PROGRAMS.map((p) => p.id), "konbini", ...Object.keys(KR_PROGRAM_ALIASES)]);
const KR_HOUSE_PROGRAM_LINE = KR_HOUSE_PROGRAMS.map((p) => `${p.id} ${p.ko}`).join(" · ");

/** 명세의 실내 판 — spec.preset, 없으면 hints.program(예전 이름). 표에 없는 값은 undefined. */
function askedProgram(spec: PlaceSpec): { program?: string; unknown?: string } {
  const raw = typeof spec.preset === "string" ? spec.preset.trim() : "";
  if (raw) {
    if (!KR_HOUSE_PROGRAM_IDS.has(raw)) return { unknown: raw };
    return { program: KR_PROGRAM_ALIASES[raw] ?? raw };
  }
  // hints.program 은 도구가 받는 값(program id · 견본 한국어 이름) 그대로 넘긴다 — 예전 명세와 같다.
  const legacy = typeof spec.hints?.program === "string" ? spec.hints.program.trim() : "";
  return legacy ? { program: KR_PROGRAM_ALIASES[legacy] ?? legacy } : {};
}

function targetMap(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): string | undefined {
  if (previous?.result.mapIds[0] && run.ctx.project.maps[previous.result.mapIds[0]]) return previous.result.mapIds[0];
  if (spec.mapId && run.ctx.project.maps[spec.mapId]) return spec.mapId;
  return blankCurrentMap(run, spec);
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

/** 거리에 세울 수 있는 가게 — spec.features 에 이 말을 그대로 쓴다(이름·목적 글을 낱말로 읽지 않는다). */
export const KR_STREET_SHOPS = ["편의점", "카페", "은행", "병원", "사무실", "호텔", "백화점", "아파트", "주택", "빵집", "우체국", "경찰서", "창고"] as const;
const KR_SHOP_SET: ReadonlySet<string> = new Set(KR_STREET_SHOPS);

/** spec.features 가운데 가게 이름(정확히 같은 말)과 그 밖의 말. */
export function krStreetShops(spec: PlaceSpec): { shops: string[]; unknown: string[] } {
  const said = [...new Set((spec.features ?? []).map((f) => String(f).trim()).filter(Boolean))];
  return { shops: said.filter((f) => KR_SHOP_SET.has(f)), unknown: said.filter((f) => !KR_SHOP_SET.has(f)) };
}

interface KrState { readonly seed: number; readonly baseSeed?: number; readonly program?: string; readonly district?: string; readonly region?: string }

function askedRegion(spec: PlaceSpec, prev?: KrState) {
  const hintRegion = typeof spec.hints?.region === "string" ? spec.hints.region.trim() : "";
  if (hintRegion) return resolveModernCityRegion(hintRegion);
  const preset = typeof spec.preset === "string" ? spec.preset.trim() : "";
  if (preset) {
    const resolved = resolveModernCityRegion(preset);
    if (resolved) return resolved;
  }
  const hasExplicitDistrict = Boolean(preset || (typeof spec.hints?.district === "string" && spec.hints.district.trim()));
  if (!hasExplicitDistrict && prev?.region) return resolveModernCityRegion(prev.region);
  if (!hasExplicitDistrict && placeStyleOf(spec) === "modern") return resolveModernCityRegion("global");
  return undefined;
}

function buildStreet(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): PlaceBuildResult {
  const first = run.calls.length;
  const warnings: string[] = [];
  const missing: string[] = [];
  const prev = previous?.result.state as KrState | undefined;
  const region = askedRegion(spec, prev);
  const regionalFeatures = [...new Set((spec.features ?? []).map((f) => String(f).trim()).filter(Boolean))];
  const { shops: krShops, unknown } = krStreetShops(spec);
  const shops = region ? regionalFeatures : krShops;
  if (!region && unknown.length) warnings.push(`features 「${unknown.join("」「")}」는 거리 가게 이름이 아니라 쓰지 않았다 — 가게는 ${KR_STREET_SHOPS.join("·")} 가운데 그대로 쓴다`);
  // 크기를 안 주면 가게 수로 정한다 — 가게 다섯의 동네 거리를 60×48 로 지었더니 새 플레이어가 한 시간 동안 집 현관을 못 찾았다(J95).
  const wanted = shops.length;
  const size = spec.size ?? (wanted <= 3 ? "small" : wanted <= 6 ? "medium" : "large");
  let [w, h] = size === "small" ? [44, 34] : size === "medium" ? [52, 40] : [60, 48];
  w = Math.max(40, Math.min(80, Math.round(num(spec.hints?.width) ?? w))); h = Math.max(30, Math.min(64, Math.round(num(spec.hints?.height) ?? h)));
  const mapId = prepareStreetMap(run, spec, targetMap(run, spec, previous), w, h, warnings);
  if (!mapId) return { ok: false, mapIds: [], summary: "modern_city 맵을 만들지 못했다", warnings, missingArt: missing, calls: run.calls.slice(first) };
  const baseSeed = Math.max(0, Math.floor(num(spec.hints?.seed) ?? prev?.seed ?? (spec.salt ?? 0) % 9973));
  // 지구 종류: 명세가 이름을 주면 그 종류, 아니면 구성기가 게임 열쇠·씨앗·요청 사실(크기·가게 수)로 고른다. 고쳐 지을 때는 처음 고른 종류를 지킨다.
  // 지구 종류는 모델이 고른 spec.preset(예전 이름 hints.district) — 맵 이름 낱말로 고르지 않는다. 없으면 구성기가 게임 열쇠·씨앗으로.
  const hint = typeof spec.preset === "string" && spec.preset.trim() ? spec.preset.trim() : typeof spec.hints?.district === "string" ? spec.hints.district.trim() : "";
  // A saved pre-district street has a seed but no district. Keep its original street plan on rebuild.
  const district = region ? undefined : (hint || (prev ? prev.district : "auto"));
  const args = region
    ? { mapId, region: region.id, ...(region.id === "kr" ? { korean: true } : {}), replace: true, ...(shops.length ? { shops } : {}) }
    : { mapId, korean: true, ...(district ? { district } : {}), replace: true, ...(shops.length ? { shops } : {}) };
  let res = run.call("compose_modern_city_street", { ...args, seed: baseSeed });
  let seed = baseSeed;
  for (let k = 1; !res.ok && k <= 6; k++) { seed = baseSeed + k; res = run.call("compose_modern_city_street", { ...args, seed }); }
  if (!res.ok) return { ok: false, mapIds: [mapId], summary: `${region ? `${region.ko} 현대 거리` : "한국 거리"} 짓기 실패: ${res.summary}`, warnings: [...warnings, ...(res.issues ?? []).map((i) => i.message)], missingArt: missing, calls: run.calls.slice(first), state: prev };
  warnings.push(...(res.warnings ?? []));
  const data = (res.data ?? {}) as { start?: { x: number; y: number }; buildings?: { name: string; program: string | null }[]; district?: { id: string } | null; region?: { id: string; ko: string; en: string } | null };
  const kind = data.district ?? undefined;
  const builtRegion = data.region ?? undefined;
  const start = data.start;
  const built = (data.buildings ?? []).map((b) => b.name);
  if (!region) {
    for (const s of shops) if (!built.some((b) => b.includes(s.slice(0, 2)))) missing.push(`${s}(거리 구성기가 이 크기 거리에 못 세움)`);
  }
  // 같은 가게가 둘(「카페」·「카페 2」)이면 이야기의 가게가 어느 쪽인지 헷갈린다 — 이어 줄 한 곳 말고는 문을 잠근 간판으로 남는다(J95 미끼 카페).
  const builtSet = new Set(built);
  const twins = built.filter((b) => {
    const sp = b.lastIndexOf(" ");
    if (sp <= 0 || sp === b.length - 1) return false;
    const tail = b.slice(sp + 1);
    return [...tail].every((c) => c >= "0" && c <= "9") && builtSet.has(b.slice(0, sp));
  });
  if (twins.length) warnings.push(`같은 종류 가게가 여럿이다(${twins.join(" · ")}) — 이야기에 나오는 가게 하나만 실내와 잇고, 나머지는 들어갈 수 없다는 안내가 뜨는지 확인한다. 새 플레이어가 간판만 보고 엉뚱한 가게로 간다.`);
  return {
    ok: true, mapIds: [mapId], ...(start ? { entrance: { mapId, ...start } } : {}),
    summary: builtRegion
      ? `${spec.name}: ${builtRegion.ko}(${builtRegion.en}) 현대 도시 거리 ${w}×${h}(seed ${seed}, region ${builtRegion.id}) — 건물 ${built.length}채${built.length ? `: ${built.slice(0, 8).join(" · ")}` : ""}. 건물 문은 실내(modern_city)와 link_modern_city_interior 로 잇는다`
      : `${spec.name}: 한국 도시 거리 ${w}×${h}(seed ${seed}${kind ? `, district ${kind.id}` : ""}) — 건물 ${built.length}채${built.length ? `: ${built.slice(0, 8).join(" · ")}` : ""}. 건물 문은 그 실내(house kr-modern)와 link_modern_city_interior 로 잇는다`,
    warnings, missingArt: missing, calls: run.calls.slice(first),
    state: { seed, ...(kind ? { district: kind.id } : {}), ...(builtRegion ? { region: builtRegion.id } : {}) } satisfies KrState,
  };
}

function buildHouse(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): PlaceBuildResult {
  const first = run.calls.length;
  const warnings: string[] = [];
  const missing: string[] = [];
  const prev = previous?.result.state as KrState | undefined;
  const asked = askedProgram(spec);
  if (asked.unknown) warnings.push(`preset «${asked.unknown}» is not a Korean interior program — built ${previous ? "the saved one" : "apartment"}. Programs: ${KR_HOUSE_PROGRAM_LINE}`);
  const target = targetMap(run, spec, previous);
  const existing = target ? run.ctx.project.maps[target] : undefined;
  // 고쳐 지을 때는 같은 판을 청하면(또는 판을 안 적으면) 처음 지은 판을 지킨다.
  const savedProgram = previous && (!asked.program || asked.program === askedProgram(previous.spec).program) ? prev?.program : undefined;
  const newStore = asked.program === "konbini" && spec.hints?.seed === undefined && !previous && (!existing || isBlankMap(existing));
  const program = savedProgram ?? (newStore ? NEIGHBORHOOD_KONBINI : asked.program ?? "apartment");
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
  // 자동 견본 복사 배제(2026-12-02): type:"interior" 는 interiorBuilder 로 보내 LLM 이 spec.layout 으로 직접 설계한다.
  accepts: (spec) =>
    (placeStyleOf(spec) === "kr-modern" && (spec.type === "street" || (spec.type === "house" && !hasLayout(spec))))
    || (placeStyleOf(spec) === "modern" && spec.type === "street"),
  build: (run, spec, previous) => (spec.type === "street" ? buildStreet(run, spec, previous) : buildHouse(run, spec, previous)),
};

/** 늘 싣는 짧은 카드 — 판(preset) 목록은 화풍을 처음 쓸 때 MODERN_KR_PRESETS_CARD 로 준다(지시문 예산). */
export const MODERN_KR_CARD =
  "[Modern Korea / Global Modern City type:street|house|interior, style kr-modern|modern] " +
  "kr-modern street = Korean district sized to the requested shops; " +
  `modern street (or kr-modern with regional preset) = global 10-region modular building street (${MODERN_CITY_REGIONS.map((d) => d.id).join("/")}); ` +
  `kr-modern street features = shop names, each exactly one of: ${KR_STREET_SHOPS.join(", ")} (other words are ignored unless using a global region preset). ` +
  "★ For modern Korean INTERIORS (type:\"interior\"): design the room yourself with spec.layout (do NOT rely on hardcoded house presets, which are often sparse or mismatched to specific venues). " +
  "Call find_pieces({style:\"kr-modern\", tags:[…]}) or find_pieces({style:\"kr-modern\", category:\"...\"}) to inspect modern_city's 577 described objects, floors and walls, then call make_place({type:\"interior\", style:\"kr-modern\", layout:{…}}) and refine with review_layout. " +
  "Only use type:\"house\" + spec.preset (list on first street/house use) if the user explicitly asks for a built-in preset or quick street-door interior.";

export const MODERN_KR_PRESETS_CARD =
  `[kr-modern / modern presets] street spec.preset = Korean district id: ${KR_DISTRICT_KINDS.map((k) => k.id).join(", ")} (no preset = chosen by game key); ` +
  `OR global architectural region id: ${MODERN_CITY_REGIONS.map((d) => `${d.id}(${d.en})`).join(", ")}. ` +
  `For type:"interior", prefer find_pieces({style:"kr-modern"}) + spec.layout over presets for denser, tailored rooms. ` +
  `Optional house spec.preset (when explicitly requested, no spec.layout): ${KR_HOUSE_PROGRAM_LINE}.`;
