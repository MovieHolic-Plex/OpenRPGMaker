// 전국·에도 일본(sengoku_edo) 조수 연결 — 자연어 키워드 정규식 추측을 제거하고,
// 대상 맵 타일셋·명시적 칩셋 ID·구조화 선언(declare_turn.world)만 사용한다.

import type { IntentDeclaration } from "@/ai/intentDeclaration";
import type { Project, TilesetDef } from "@/project/types";
import { SENGOKU_DEFAULT_SIZE, SENGOKU_STYLE_KO, type SengokuStyle } from "@/project/sengokuEdoComposer";

export const SENGOKU_TILESET_ID = "sengoku_edo";
const SENGOKU_TEXTURE = "tex_sengoku_edo";

export function isSengokuTilesetDef(tileset: Pick<TilesetDef, "image"> | undefined): boolean {
  return tileset?.image.type === "bundled" && tileset.image.id === SENGOKU_TEXTURE;
}

const SENGOKU_ID_TOKENS = ["sengoku_edo", "sengoku-edo", "oprn-sengoku"] as const;
const SENGOKU_STYLE_IDS = Object.keys(SENGOKU_STYLE_KO) as readonly SengokuStyle[];

export function namesSengokuTileset(text: string | undefined): boolean {
  if (!text) return false;
  const low = text.toLowerCase();
  return SENGOKU_ID_TOKENS.some((t) => low.includes(t));
}

/** 자연어 키워드 정규식 판정을 제거했다 — 세계/칩셋 선택은 declare_turn.world 또는 명시적 칩셋 ID로 한다. */
export function describesSengoku(_text: string | undefined): boolean {
  return false;
}

export function hasSengokuTileset(project: Pick<Project, "tilesets">): boolean {
  const def = project.tilesets[SENGOKU_TILESET_ID];
  return !!def && isSengokuTilesetDef(def);
}

export interface SengokuTarget {
  readonly mapId?: string;
  readonly lived?: boolean;
  /** 실내(다다미 방·다실·알현실·여관 방) 요청. */
  readonly indoor?: boolean;
  /** 구성 용도(compose_sengoku_edo_map style). */
  readonly style?: SengokuStyle;
  /** 함께 지을 실내 방 종류. */
  readonly alsoRooms?: readonly string[];
}

/** 명시적 style id 가 텍스트에 있으면 반환하고, 아니면 기본값 castle_town. */
export function sengokuStyleFor(text: string | undefined): SengokuStyle {
  if (text) {
    const low = text.toLowerCase();
    for (const style of SENGOKU_STYLE_IDS) {
      if (low.includes(style)) return style;
    }
  }
  return "castle_town";
}

/**
 * 이 요청이 전국·에도 칩셋 작업인가.
 *  - 대상 맵이 이미 sengoku_edo 이면 그 맵(생성·수정).
 *  - 아니면 생성 요청이 명시적 칩셋 ID(sengoku_edo)를 부른 경우 — 프로젝트에 칩셋이 있을 때만.
 */
export function sengokuTargetFor(
  project: Pick<Project, "tilesets" | "maps">,
  intent: Pick<IntentDeclaration, "mode" | "space" | "source">,
  requestText: string | undefined,
  mapId: string | null | undefined,
  lived: boolean,
): SengokuTarget | null {
  if (intent.source !== "llm" || (intent.mode !== "create" && intent.mode !== "modify")) return null;
  if (!hasSengokuTileset(project)) return null;
  const text = requestText ?? "";
  const map = mapId ? project.maps[mapId] : undefined;
  if (map && isSengokuTilesetDef(project.tilesets[map.tilesetId])) return { mapId: map.id, lived, style: sengokuStyleFor(text) };
  if (intent.mode !== "create") return null;
  if (!namesSengokuTileset(text)) return null;
  if (intent.space === "interior") return { indoor: true, alsoRooms: [] };
  if (intent.space !== "outdoor" && intent.space !== "both" && intent.space !== "unclear") return null;
  return { style: sengokuStyleFor(text), alsoRooms: [] };
}

export function scopeUsesSengoku(project: Pick<Project, "tilesets" | "maps">, mapIds: readonly string[]): boolean {
  return mapIds.some((id) => isSengokuTilesetDef(project.tilesets[project.maps[id]?.tilesetId ?? ""]));
}

export const SENGOKU_EXPOSED_TOOLS: readonly string[] = [
  "list_tileset_references", "read_tileset_reference", "create_map", "resize_map", "show_map_region", "check_reachability", "ask_tileset_change",
  "compose_sengoku_edo_map", "link_sengoku_edo_interior", "list_hand_interior_parts", "build_hand_interior_room", "list_tileset_objects", "stamp_tileset_object", "create_transfer_pair",
];

export const SENGOKU_ROOM_KINDS: readonly string[] = ["washitsu", "guest", "tea", "audience", "shop", "kitchen", "farm", "dojo", "bath", "bedroom", "study"];
export const SENGOKU_PROGRAMS: readonly string[] = ["samurai-house", "ryokan-1f", "ryokan-2f", "castle-hall", "machiya", "minka", "dojo"];

const STYLE_LIST = (Object.keys(SENGOKU_STYLE_KO) as SengokuStyle[]).map((s) => `${s}=${SENGOKU_STYLE_KO[s]}`).join(" · ");

export const SENGOKU_POINTER_LINE =
  "전국시대·에도·사무라이·성하마을·일본 전통 마을·신사·절·여관 거리·다실 풍경은 번들 칩셋 sengoku_edo 로 짓는다(현대 일본 거리는 jp_city, 조선은 joseon_baram): "
  + "새 맵 create_map tilesetId:\"sengoku_edo\" 로 바로 만든다. 야외는 compose_sengoku_edo_map({style, seed}) 한 번으로 깐다 — style: " + STYLE_LIST + ". "
  + "도구가 건물·길·물·논·소품 배치와 문 접근칸·통행을 맞추고, 맵이 비었는데 작으면 알맞게 키운다. 낱칸 번호로 건물·나무를 칠하지 않는다. "
  + "건물 안(다다미 방·다실·여관 손님방·성 알현실·가게·농가·도장)은 build_hand_interior_room({tileset:\"sengoku_edo\", name, floor:\"se-floor-tatami\", wall:\"se-wall-fusuma\", layout:{program:\"samurai-house\"} 또는 {rooms:[{kind:\"tea\"}]}}) — floor·wall 은 필수 로 짓고 link_sengoku_edo_interior 로 문과 잇는다. 사람은 Actor1 캐릭터 이벤트.";

export const SENGOKU_DETAIL_LINE =
  "이 작업의 맵은 전국·에도 칩셋(sengoku_edo)이다. ⓪ 야외는 compose_sengoku_edo_map 으로 한 번에 깔고(손댄 맵은 replace:true, 다른 배치는 seed 를 바꾼다) 결과 data.buildings 의 문 칸을 실내 이음에 쓴다. "
  + "① 건물은 모두 남향이고 문 칸은 막힘, 바로 아래 접근칸은 길이다 — 소품을 더할 때 문 앞 두 칸과 길을 막지 않는다. ② 물(해자·강)·논은 걸을 수 없고 다리(se-bridge-*) 상판만 건넌다. "
  + "③ 구성 도구가 소품·나무까지 놓는다 — 덧찍지 않는다. 문장이 특정 물건을 요구할 때만 read_tileset_reference({tilesetId:\"sengoku_edo\", categoryId:\"se-outdoor\"}) 를 읽은 다음 응답에서 stamp_tileset_object({…, referencePurpose:\"se-outdoor\"}) 로, 빈 풀밭에 3칸 이상 띄워 한두 개만(석등·고마이누는 참배길 옆, 노점·길등은 길가, 볏단·우물은 마당). 맵 크기는 줄이지 않는다. "
  + "④ 실내 방 종류 " + SENGOKU_ROOM_KINDS.join("·") + " · 방 구성 " + SENGOKU_PROGRAMS.join("·") + ". ⑤ check_reachability 로 시작 칸 → 문까지 확인한다.";

export function sengokuPromptLines(project: Pick<Project, "tilesets" | "maps">, mapIds: readonly string[]): string[] {
  if (!hasSengokuTileset(project)) return [];
  return scopeUsesSengoku(project, mapIds) ? [SENGOKU_POINTER_LINE, SENGOKU_DETAIL_LINE] : [SENGOKU_POINTER_LINE];
}

export function formatSengokuNote(target: SengokuTarget, targetMap: { id: string; width: number; height: number } | null): string {
  if (target.indoor) return [
    "[전국·에도 실내 — sengoku_edo 칩셋] 이 요청은 일본 옛 실내다. 판타지 실내(atlas_biome_interior)·현대 일본 집(jp_city)은 쓰지 않는다.",
    "짓는 법: build_hand_interior_room({tileset:\"sengoku_edo\", name, floor:\"se-floor-tatami\", wall:\"se-wall-fusuma\", layout:{…}}) 한 번 — "
      + "무가 저택(다다미 방·다실·침방·서재) {program:\"samurai-house\"}; 여관 {program:\"ryokan-1f\"}·{program:\"ryokan-2f\"}; 성 알현실 {program:\"castle-hall\"}(floor se-floor-tatami-gold, wall se-wall-fusuma-gold); "
      + "가게 {program:\"machiya\"}(floor se-floor-wood, wall se-wall-board); 농가 {program:\"minka\"}; 도장 {program:\"dojo\"}; 방 하나면 {rooms:[{kind:\"tea\"}]} 처럼 kind 하나. "
      + "floor 는 se-floor-tatami·se-floor-tatami-gold·se-floor-wood·se-floor-doma, wall 은 se-wall-shoji·se-wall-fusuma·se-wall-fusuma-gold·se-wall-plaster·se-wall-board 중에서.",
    "만든 뒤 data.layout.picture 로 배치를 보고, 출입구에서 닿지 못한 바닥이 0인지 확인한다.",
  ].join("\n");
  const style = target.style ?? "castle_town";
  const size = SENGOKU_DEFAULT_SIZE[style];
  const where = target.mapId && !target.lived
    ? `지금 맵 '${target.mapId}'(${targetMap?.width ?? "?"}×${targetMap?.height ?? "?"})은 sengoku_edo 이고 비어 있다 → 이 맵에 compose_sengoku_edo_map 을 부른다(작으면 도구가 ${size.w}×${size.h} 로 키운다).`
    : target.mapId
      ? `지금 맵 '${target.mapId}' 는 sengoku_edo 이고 이미 내용이 있다 → 다시 깔려면 replace:true(사용자가 갈아엎기를 원할 때만), 아니면 stamp_tileset_object 로 빈 땅에 더한다.`
      : `sengoku_edo 맵이 아직 없다 → 바로 create_map({name, width:${size.w}, height:${size.h}, tilesetId:"sengoku_edo"}) 로 새 맵을 만든다. 크기를 이보다 줄이지 않는다.`;
  const rooms = target.alsoRooms?.length
    ? ` 문장이 실내(${target.alsoRooms.join("·")})도 말했다 — 야외를 깐 뒤 그 건물 문에 build_hand_interior_room({tileset:"sengoku_edo", name, floor:"se-floor-tatami", wall:"${target.alsoRooms.includes("guest") ? "se-wall-shoji" : "se-wall-fusuma"}", layout:{rooms:[${target.alsoRooms.map((k) => `{kind:"${k}"}`).join(",")}]}}) 로 짓고(floor·wall 필수) link_sengoku_edo_interior({mapId, door: compose 결과 data.buildings[].doors[0], interiorMapId}) 로 잇는다. 다실(tea)은 compose 결과의 se-chashitsu 문에 잇는다.`
    : "";
  return [
    "[전국·에도 시공 — sengoku_edo 칩셋] 이 요청의 칩셋은 번들 sengoku_edo(전국·에도 일본 손 도트)다. author_beodeul_town·jp_city 조립 도구·조선 장소는 쓰지 않는다.",
    where,
    `순서: create_map(필요하면) → compose_sengoku_edo_map({mapId, style:"${style}", seed}) — 이 요청에 맞는 용도는 ${style}(${SENGOKU_STYLE_KO[style]}). 다른 용도: ${STYLE_LIST}. `
      + "결과 summary 의 건물·문 목록을 사용자에게 알리고, 손으로 다시 칠하거나 소품을 덧찍지 않는다(구성 도구가 소품·나무까지 놓는다). 한 번 깐 맵을 다시 깔지 않는다." + rooms,
  ].join("\n");
}

export const SENGOKU_CONCEPT_HINT: Readonly<Record<string, string>> = { "전국·에도 일본·사무라이": SENGOKU_TILESET_ID };
