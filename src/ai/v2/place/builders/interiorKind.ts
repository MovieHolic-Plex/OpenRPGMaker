// 실내 빌더의 밑받침 — 상태 형, 칩셋 고르기, 방 종류 매칭(resolveKind), 기물 찾기(findPart), 크기·채움 기준 수.
import { gameInteriorTable } from "../interiorCatalog";
import { CAMPUS_INTERIOR_TILESET_ID, CYBERPUNK_INTERIOR_TILESET_ID, GOTHIC_INTERIOR_TILESET_ID, HAND_INTERIOR_TILESET_ID, JP_INTERIOR_TILESET_ID, MODERN_CITY_INTERIOR_TILESET_ID, MURIM_INTERIOR_TILESET_ID, SENGOKU_INTERIOR_TILESET_ID, STEAMPUNK_INTERIOR_TILESET_ID, WIZARDING_INTERIOR_TILESET_ID, type HandInteriorSpec } from "@/editor/handInterior/builder";
import { roomTemplates } from "@/editor/handInterior/templates";
import { INTERIOR_BARE_FLOOR_LIMIT } from "@/editor/handInterior/bareFloor";
import type { PlaceSpec, ZoneSpec } from "../../shared/types";
import type { Project } from "@/project/types";
import { type VenueStamp } from "./interiorVenues";
import { exteriorLook } from "./interiorExterior";
import { placeStyleOf, type PlaceStyleId } from "../placeStyles";

export type Obj = { id: string; x: number; y: number };

export type Room = { id: string; x0: number; y0: number; x1: number; y1: number; floor?: string; wall?: string };

export interface Rebuild { rooms: Room[]; connect?: unknown[]; exit?: unknown; objects: Obj[]; tables?: { style: string; x: number; y: number; w: number; h: number }[]; goods?: Obj[]; lines?: unknown[]; daises?: unknown[] }

export interface InteriorState { readonly tilesetId: string; readonly mapId: string; readonly args: Record<string, unknown>; readonly upperMapId?: string; readonly upperArgs?: Record<string, unknown>; readonly placed: readonly { zone: string; what: string; id: string }[]; readonly stamps?: readonly VenueStamp[]; readonly venue?: string; readonly backDoor?: { readonly mapId: string; readonly args: Record<string, unknown> }; readonly adopted?: { readonly tilesetId: string; readonly args: Record<string, unknown>; readonly rooms: readonly { id: string; kind: string }[] } }

/** 화풍 id → 실내 칩셋(표 그대로 — 화풍 글자를 낱말로 읽지 않는다). 일본 현대 집은 jp 빌더(house)가 맡고, 실내 layout 은 jp_city 표를 쓴다. */
const INTERIOR_TILESET_BY_STYLE: Partial<Record<PlaceStyleId, string>> = {
  wizarding: WIZARDING_INTERIOR_TILESET_ID, steampunk: STEAMPUNK_INTERIOR_TILESET_ID, cyberpunk: CYBERPUNK_INTERIOR_TILESET_ID,
  sengoku: SENGOKU_INTERIOR_TILESET_ID, murim: MURIM_INTERIOR_TILESET_ID, campus: CAMPUS_INTERIOR_TILESET_ID, gothic: GOTHIC_INTERIOR_TILESET_ID,
  modern: MODERN_CITY_INTERIOR_TILESET_ID, "kr-modern": MODERN_CITY_INTERIOR_TILESET_ID, "jp-modern": JP_INTERIOR_TILESET_ID,
};
function tilesetFor(spec: PlaceSpec): string {
  const style = placeStyleOf(spec);
  return (style && INTERIOR_TILESET_BY_STYLE[style]) ?? HAND_INTERIOR_TILESET_ID;
}

/**
 * 이 명세를 지을 실내 칩셋 — style 낱말 → 칩셋.
 * make_place 의 설계 받기(designRooms.ts)도 이 함수로 «손 도트 실내로 지어지나»를 본다.
 */
export function interiorTilesetOf(project: Project, spec: PlaceSpec, parentMapId?: string): { tilesetId: string; note?: string } {
  const outside = exteriorLook(project, spec, parentMapId);
  const tilesetId = tilesetFor(spec);
  if (outside && tilesetId === HAND_INTERIOR_TILESET_ID) return { tilesetId: outside.tileset };
  const game = tilesetId === HAND_INTERIOR_TILESET_ID ? gameInteriorTable(project, parentMapId) : undefined;
  if (game) return { tilesetId: game };
  if (tilesetId === HAND_INTERIOR_TILESET_ID) return { tilesetId };
  return { tilesetId };
}

/** 방 종류 ID 매칭 — 정확한 정규화 ID 만 대조한다(자연어 키워드 추정 없음). 없으면 기본 방 종류로 폴백. */
export function resolveKind(tilesetId: string, zone: ZoneSpec, notes: string[], _placeName = "", _single = false, out?: { fallback?: boolean }): string {
  const kinds = new Set(roomTemplates(tilesetId).map((t) => t.kind));
  const raw = zone.kind.trim();
  if (kinds.has(raw)) return raw;
  const lower = raw.toLowerCase();
  if (kinds.has(lower)) return lower;
  const underscored = lower.replaceAll("-", "_").replaceAll(" ", "_");
  if (kinds.has(underscored)) return underscored;
  const hyphenated = lower.replaceAll("_", "-").replaceAll(" ", "-");
  if (kinds.has(hyphenated)) return hyphenated;
  const fallback = kinds.has("living") ? "living" : [...kinds][0] ?? "living";
  if (out) out.fallback = true;
  notes.push(`방 종류 「${raw}」의 견본이 없어 ${fallback} 견본으로 지었다`);
  return fallback;
}

/** 견본 가구만 놓인 첫 짓기의 맨바닥이 이보다 넓으면 큰 방을 줄여 다시 짓는다(빈 바닥 메우기 전에). */
export const SHRINK_BARE_PCT = 35;

/** 짓기가 쓰임 한 벌로 메우는 목표 — 끝맺음 검사(checks.ts bare-floor)가 문제 삼는 선(기준 15 + 여유 5)까지만. 그 아래로 메우면 과밀해진다. */
export const FILL_BARE_PCT = INTERIOR_BARE_FLOOR_LIMIT + 5;

/** 크기 낱말 → 견본 크기 배율. */
export const SCALE: Record<string, number> = { small: 0.85, medium: 1, large: 1.3 };

/** 부품 사전에서 정확한 ID 또는 정확한 한글 이름으로 가구 하나를 찾는다(동의어·크기 키워드 추정 없음). */
export function findPart(spec: HandInteriorSpec, word: string): { id: string; kind: string; w: number; h: number; stairs?: "up" | "down" } | undefined {
  const raw = word.trim();
  if (!raw) return undefined;
  const exact = spec.objects[raw];
  if (exact) return { id: raw, kind: exact.kind, w: exact.w, h: exact.h, ...(exact.stairs ? { stairs: exact.stairs } : {}) };
  const w = raw.toLowerCase();
  for (const [id, o] of Object.entries(spec.objects)) {
    if (id.toLowerCase() === w || o.ko.toLowerCase() === w) {
      return { id, kind: o.kind, w: o.w, h: o.h, ...(o.stairs ? { stairs: o.stairs } : {}) };
    }
  }
  return undefined;
}

/** 집 방 — 그 방 종류의 한 벌(침실은 침실 한 벌)을 쓴다. 가게 건물 안 침실이 가게 한 벌을 받지 않게. */
export const GENERIC_HOME: ReadonlySet<string> = new Set([
  "bedroom", "inn_room", "master_bedroom", "kitchen", "pantry", "storeroom", "cellar", "bathroom", "dining",
]);
