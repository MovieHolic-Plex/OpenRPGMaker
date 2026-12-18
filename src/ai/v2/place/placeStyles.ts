// 조수 v2 장소 화풍(style)과 미리 짜인 배치(preset) — 어느 빌더가 짓고 그 빌더의 어느 판을 쓰는지는 모델이 명세에 적은 값으로만 정한다.
//
// 왜(2026-11-30 오너 「아직도 저딴 게 있냐 … 이제 똑똑한 모델만 쓴다 — 정규식 말고 차라리 LLM 이 judge 하게」):
// 빌더 고르기(조선·일본·한국 현대·마법 학교·몬스터)와 빌더 안의 판 고르기(국내성/마을 20호, 주막/관아, 연회장/기숙사…)가
// 장소 이름·테마·요청 원문의 낱말 정규식(JOSEON_WORDS · JP_MODERN_WORDS · /도성|성곽/ · /촌|시골/ …)이었다.
// 이제 style 은 아래 id 하나(또는 구조 있는 값 world:<세계>:<종류> · pool:<칩셋>), preset 은 그 화풍의 판 id 하나다.
// 값이 없으면 정해진 기본(판타지 = 버들항 마을·던전·실내, 각 화풍의 첫 판)으로 짓는다 — 낱말로 추측하지 않는다.
import type { PlaceSpec } from "../shared/types";

export interface PlaceStyle {
  readonly id: string;
  /** 모델 카드 한 줄(영어). */
  readonly about: string;
}

/** 모델이 고르는 화풍 — 앞이 기본(fantasy). */
export const PLACE_STYLES = [
  { id: "fantasy", about: "default medieval fantasy (beodeul_city): village, dungeon, cave, interior (or villageCanvas)" },
  { id: "wild_frontier", about: "open-world BoTW-style fantasy kingdom across all 5 waves — highlands, Sheikah shrines, 4-biome caves, Kakariko/Hateno/Lurelin villages, Zora/Goron/Gerudo/Rito domains, Hyrule Castle, Temple of Time, Korok Forest/Great Deku Tree & 12 live animations (wild_frontier): author directly in spec.villageCanvas" },
  { id: "joseon", about: "Joseon-dynasty Korea (joseon_baram): author village/street in spec.villageCanvas" },
  { id: "kr-modern", about: "present-day Korea (modern_city): author street in spec.villageCanvas or built-in preset; interior" },
  { id: "jp-modern", about: "present-day Japan (jp_city): author street/village in spec.villageCanvas or preset; house" },
  { id: "wizarding", about: "magic school (wizarding_world): author outdoor in spec.villageCanvas or preset; interior" },
  { id: "steampunk", about: "Victorian steampunk city (steampunk_city): author outdoor in spec.villageCanvas or preset; interior" },
  { id: "cyberpunk", about: "neon cyberpunk megacity (cyberpunk_city): author outdoor in spec.villageCanvas or preset; interior" },
  { id: "snow_north", about: "snowbound north (snow_north): author outdoor village/lake/market in spec.villageCanvas" },
  { id: "desert_east", about: "Arabian desert oasis/bazaar (desert_east): author outdoor in spec.villageCanvas" },
  { id: "pirate_isles", about: "tropical pirate islands/ship (pirate_isles): for an open pirate ship deck use style:'world:pirate_isles:deck' (compose_pirate_isles_map{kind:'deck'}) and for ship captain cabin/hold use style:'world:pirate_isles:ship'; for custom island harbor/beach use spec.villageCanvas" },
  { id: "sky_island", about: "floating sky islands (sky_island): author outdoor in spec.villageCanvas" },
  { id: "prehistoric", about: "primeval village/volcano (prehistoric): author outdoor in spec.villageCanvas" },
  { id: "sf_station", about: "sci-fi orbital station/moonbase (sf_station): author outdoor in spec.villageCanvas" },
  { id: "wasteland", about: "post-apocalyptic ruins (wasteland_ruins): author outdoor in spec.villageCanvas" },
  { id: "farm_valley", about: "cozy farm/orchard valley (farm_valley): author outdoor in spec.villageCanvas" },
  { id: "hunter_gate", about: "modern hunter/dimensional gate (hunter_gate): author outdoor in spec.villageCanvas" },
  { id: "occult_zombie", about: "K-occult quarantine/shaman village (occult_zombie): author outdoor in spec.villageCanvas" },
  { id: "sengoku", about: "Sengoku/Edo Japan (sengoku_edo): outdoor via spec.villageCanvas, interior via spec.layout" },
  { id: "murim", about: "wuxia martial world (murim_wuxia): outdoor via spec.villageCanvas, interior via spec.layout" },
  { id: "campus", about: "modern school/campus (modern_campus): for a school rooftop call compose_campus_grounds{style:'rooftop'}; for campus grounds use compose_campus_grounds{style:'school'|'university'} or spec.villageCanvas; classroom/interior via spec.layout" },
  { id: "gothic", about: "gothic manor/graveyard (gothic_manor): outdoor via spec.villageCanvas, interior via spec.layout" },
  { id: "modern", about: "global modern city streets (street with preset jp|kr|cn|us|eu|sea|kp|af|latam|global) and modern interiors (interior with layout, modern_city)" },
  { id: "monster", about: "monster-collecting (Pokémon-like) starter town: village, empty project only" },
] as const satisfies readonly PlaceStyle[];

export type PlaceStyleId = (typeof PLACE_STYLES)[number]["id"];
export const DEFAULT_PLACE_STYLE: PlaceStyleId = "fantasy";
export const PLACE_STYLE_IDS: readonly PlaceStyleId[] = PLACE_STYLES.map((s) => s.id);

/** 버들항 마을 빌더(village·칸 배치 마을)가 받지 않는 화풍 — 그 화풍의 마을은 제 빌더 또는 공용 villageCanvas 빌더가 짓는다. */
export const NOT_BEODEUL_VILLAGE: ReadonlySet<string> = new Set<PlaceStyleId>([
  "wild_frontier", "jp-modern", "wizarding", "steampunk", "cyberpunk", "sengoku", "murim", "campus", "gothic",
  "snow_north", "desert_east", "pirate_isles", "sky_island", "prehistoric", "sf_station",
  "wasteland", "farm_valley", "hunter_gate", "occult_zombie",
]);

/** 구조 있는 화풍 값 — 세계 장소(world.ts)와 칩셋 풀 마을(villageChipsetPool.ts). 앞붙이를 떼어 읽는다(낱말 판정이 아니다). */
export const STRUCTURED_STYLE_PREFIXES = ["world:", "pool:"] as const;
export const isStructuredStyle = (style: string | undefined): boolean => !!style && STRUCTURED_STYLE_PREFIXES.some((p) => style.startsWith(p));

/**
 * 명세의 화풍 id — 표에 있는 값과 글자 그대로 같을 때만 그 화풍(대소문자·앞뒤 빈칸만 다듬는다). 없거나 모르는 값이면 기본(fantasy).
 * 구조 있는 값(world:…·pool:…)은 fantasy 가 아니라 그 값을 받는 빌더가 따로 본다 — 여기서는 undefined.
 */
export function placeStyleOf(spec: Pick<PlaceSpec, "style">): PlaceStyleId | undefined {
  const raw = (spec.style ?? "").trim();
  if (isStructuredStyle(raw)) return undefined;
  const id = raw.toLowerCase();
  return (PLACE_STYLE_IDS as readonly string[]).includes(id) ? (id as PlaceStyleId) : DEFAULT_PLACE_STYLE;
}

/** 적은 화풍이 표에 없는 값이면 그 값(빈 값·구조 있는 값은 아니다) — make_place 가 기본으로 지었다고 알린다. */
export function unknownPlaceStyle(spec: Pick<PlaceSpec, "style">): string | undefined {
  const raw = (spec.style ?? "").trim();
  if (!raw || isStructuredStyle(raw)) return undefined;
  return (PLACE_STYLE_IDS as readonly string[]).includes(raw.toLowerCase()) ? undefined : raw;
}

export interface PlacePreset {
  readonly id: string;
  /** 모델 카드 한 줄(영어). */
  readonly about: string;
}

/** 명세의 판 id(앞뒤 빈칸만 다듬고 소문자) — 그 목록에 있을 때만, 없으면 undefined(빌더가 기본 판을 쓴다). */
export function presetOf<T extends PlacePreset>(value: unknown, presets: readonly T[]): T | undefined {
  if (typeof value !== "string") return undefined;
  const id = value.trim().toLowerCase();
  return id ? presets.find((p) => p.id === id) : undefined;
}

/** 명세가 적은 판(spec.preset)이 그 목록에 없는 값이면 그 값 — 빌더가 기본 판으로 지었다고 경고한다. */
export function unknownPreset(value: unknown, presets: readonly PlacePreset[]): string | undefined {
  return typeof value === "string" && value.trim() && !presetOf(value, presets) ? value.trim() : undefined;
}

const line = (presets: readonly PlacePreset[]): string => presets.map((p) => `${p.id} (${p.about})`).join(" · ");

/** 화풍 카드 — 장소 짓기 카드 맨 앞에 싣는다. style·preset 은 모델이 고른다(코드는 낱말로 고르지 않는다). */
export function placeStyleCard(): string {
  return `[Place style — you choose] spec.style = one id: ${PLACE_STYLES.map((s) => s.id).join(" · ")} (ids explained in the make_place schema). `
    + "Omit for fantasy; a village with no style, theme or hints.kind gets this game's own village chipset. Never guessed from names — a snow village needs style:\"snow_north\", a cyberpunk street needs style:\"cyberpunk\". "
    + "For outdoor village/street maps, author a bespoke layout in spec.villageCanvas (1st make_place call returns the chipset's terrain & kit catalog; use spec.preset only if asked for a static reference map).";
}

export { line as presetLine };
