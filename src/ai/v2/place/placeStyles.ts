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
  { id: "fantasy", about: "default medieval fantasy (Beodeul chipset): village, dungeon, cave, interior" },
  { id: "joseon", about: "Joseon-dynasty / historical Korea (joseon_baram): author village/street in spec.villageCanvas (or built-in presets for interiors/caves/reference maps)" },
  { id: "kr-modern", about: "present-day Korea (Seoul etc., modern_city chipset): street, house, interior" },
  { id: "jp-modern", about: "present-day Japan (jp_city chipset): street, house, village" },
  { id: "wizarding", about: "magic school, Hogwarts-like (wizarding_world): interior, house, village, street" },
  { id: "steampunk", about: "Victorian steampunk city (steampunk_city): interior, house, village, street" },
  { id: "cyberpunk", about: "neon cyberpunk megacity (cyberpunk_city): interior, house, village, street" },
  { id: "sengoku", about: "Sengoku/Edo Japan interiors (sengoku_edo, interior with layout)" },
  { id: "murim", about: "Chinese martial arts / wuxia interiors (murim_wuxia, interior with layout)" },
  { id: "campus", about: "modern school / campus interiors (modern_campus, interior with layout)" },
  { id: "gothic", about: "gothic manor / dark mansion interiors (gothic_manor, interior with layout)" },
  { id: "modern", about: "generic modern interiors (interior with layout, modern_city room kit)" },
  { id: "monster", about: "monster-collecting (Pokémon-like) starter town: village, empty project only" },
] as const satisfies readonly PlaceStyle[];

export type PlaceStyleId = (typeof PLACE_STYLES)[number]["id"];
export const DEFAULT_PLACE_STYLE: PlaceStyleId = "fantasy";
export const PLACE_STYLE_IDS: readonly PlaceStyleId[] = PLACE_STYLES.map((s) => s.id);

/** 버들항 마을 빌더(village·칸 배치 마을)가 받지 않는 화풍 — 그 화풍의 마을은 제 빌더가 짓거나(일본·마법 학교·스팀펑크·사이버펑크) 지을 빌더가 없다(전국). */
export const NOT_BEODEUL_VILLAGE: ReadonlySet<string> = new Set<PlaceStyleId>(["jp-modern", "wizarding", "steampunk", "cyberpunk", "sengoku"]);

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
    + "Omit for fantasy; a village with no style, theme or hints.kind gets this game's own village chipset. Never guessed from names — a Joseon tavern needs style:\"joseon\". "
    + "spec.preset = one prepared layout of that style (its ids come with the style's card on first use); omit for the default.";
}

export { line as presetLine };
