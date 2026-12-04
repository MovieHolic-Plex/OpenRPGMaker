// 하늘섬(sky_island) 조수 연결 — 자연어 키워드 정규식 추측을 제거하고,
// 대상 맵 타일셋·명시적 칩셋 ID·구조화 선언(declare_turn.world)만 사용한다.

import type { IntentDeclaration } from "@/ai/intentDeclaration";
import type { Project, TilesetDef } from "@/project/types";

export const SKY_ISLAND_TILESET_ID = "sky_island";
const SKY_ISLAND_TEXTURE = "tex_sky_island";

export function isSkyIslandTilesetDef(tileset: Pick<TilesetDef, "image"> | undefined): boolean {
  return tileset?.image.type === "bundled" && tileset.image.id === SKY_ISLAND_TEXTURE;
}

const SKY_ID_TOKENS = ["sky_island", "sky-island", "oprn-sky"] as const;

export function namesSkyIslandTileset(text: string | undefined): boolean {
  if (!text) return false;
  const low = text.toLowerCase();
  return SKY_ID_TOKENS.some((t) => low.includes(t));
}

/** 자연어 키워드 정규식 판정을 제거했다 — 세계/칩셋 선택은 declare_turn.world 또는 명시적 칩셋 ID로 한다. */
export function describesSkyIsland(_text: string | undefined): boolean {
  return false;
}

/** 프로젝트가 sky_island 번들 칩셋을 갖고 있는가. */
export function hasSkyIslandTileset(project: Pick<Project, "tilesets">): boolean {
  const def = project.tilesets[SKY_ISLAND_TILESET_ID];
  return !!def && isSkyIslandTilesetDef(def);
}

export type SkyIslandStyleHint = "village" | "shrine" | "dock" | "archipelago" | "room-cottage" | "room-shrine" | "room-cabin" | "room-observatory";

export interface SkyIslandTarget {
  /** 대상 맵이 이미 sky_island 면 그 맵 — 아니면 새 맵을 만든다. */
  readonly mapId?: string;
  readonly lived?: boolean;
  /** 구성 종류(compose_sky_island_map style). */
  readonly style: SkyIslandStyleHint;
}

const SKY_INDOOR_STYLES: readonly SkyIslandStyleHint[] = ["room-cabin", "room-observatory", "room-shrine", "room-cottage"];
const SKY_OUTDOOR_STYLES: readonly SkyIslandStyleHint[] = ["dock", "shrine", "archipelago", "village"];

/** 명시적 style id 가 텍스트에 있으면 반환하고, 아니면 실내/야외 기본값을 반환한다. */
export function skyIslandStyleFor(text: string, interior: boolean): SkyIslandStyleHint {
  const low = text.toLowerCase();
  if (interior) {
    for (const style of SKY_INDOOR_STYLES) if (low.includes(style)) return style;
    return "room-cottage";
  }
  for (const style of SKY_INDOOR_STYLES) if (low.includes(style)) return style;
  for (const style of SKY_OUTDOOR_STYLES) if (low.includes(style)) return style;
  return "village";
}

/**
 * 이 요청이 하늘섬 칩셋 작업인가.
 *  - 대상 맵이 이미 sky_island 면 그 맵(생성·수정만).
 *  - 아니면 생성 요청이 명시적 칩셋 ID(sky_island)를 부른 경우 — 프로젝트에 칩셋이 있을 때만.
 */
export function skyIslandTargetFor(
  project: Pick<Project, "tilesets" | "maps">,
  intent: Pick<IntentDeclaration, "mode" | "space" | "source">,
  requestText: string | undefined,
  mapId: string | null | undefined,
  lived: boolean,
): SkyIslandTarget | null {
  if (intent.source !== "llm" || (intent.mode !== "create" && intent.mode !== "modify")) return null;
  if (!hasSkyIslandTileset(project)) return null;
  const text = requestText ?? "";
  const map = mapId ? project.maps[mapId] : undefined;
  if (map && isSkyIslandTilesetDef(project.tilesets[map.tilesetId])) return { mapId: map.id, lived, style: skyIslandStyleFor(text, intent.space === "interior") };
  if (intent.mode !== "create") return null;
  if (!namesSkyIslandTileset(text)) return null;
  return { style: skyIslandStyleFor(text, intent.space === "interior") };
}

/** 범위 맵 중 하나라도 sky_island 인가(시스템 프롬프트 상세 줄 조건). */
export function scopeUsesSkyIsland(project: Pick<Project, "tilesets" | "maps">, mapIds: readonly string[]): boolean {
  return mapIds.some((id) => isSkyIslandTilesetDef(project.tilesets[project.maps[id]?.tilesetId ?? ""]));
}

/** 하늘섬 작업 첫 요청부터 스키마가 보여야 하는 도구. */
export const SKY_ISLAND_EXPOSED_TOOLS: readonly string[] = [
  "list_tileset_references", "read_tileset_reference", "create_map", "resize_map", "compose_sky_island_map", "link_sky_island_interior",
  "list_tileset_objects", "stamp_tileset_object", "check_reachability", "show_map_region", "ask_tileset_change",
];

/** 시스템 프롬프트 한 줄 — 칩셋이 프로젝트에 있을 때만 붙는다. */
export const SKY_ISLAND_POINTER_LINE =
  "하늘섬·공중섬·떠 있는 섬·구름 위 신전·비공정 부두 풍경은 번들 칩셋 sky_island 로 짓는다: 새 맵 create_map tilesetId:\"sky_island\" 로 만들고, "
  + "그다음 compose_sky_island_map({style, seed}) 한 번으로 섬·건물·다리·소품을 함께 깐다 — style: village 마을 · shrine 신전 섬 · dock 비공정 부두 · archipelago 섬 사슬 · room-cottage/room-shrine/room-cabin/room-observatory 실내. "
  + "빈 맵이면 도구가 크기를 맞춘다. 낱칸 번호로 섬을 칠하지 않는다. 건물 실내는 room-… 로 새 맵을 짓고 link_sky_island_interior 로 문과 잇는다. 사람은 Actor1 캐릭터 이벤트로 놓는다.";

/** sky_island 맵이 범위에 있을 때만 붙는 상세 순서. */
export const SKY_ISLAND_DETAIL_LINE =
  "이 작업의 맵은 하늘섬 칩셋(sky_island)이다. ⓪ 땅은 compose_sky_island_map 으로 깐다(손댄 맵은 replace:true, 다른 배치는 seed 를 바꾼다). 결과 data.buildings[].doors 는 실내 이음에, data.zones 는 이벤트 자리 고르기에 쓴다. "
  + "① 하늘·섬 밑면 바위 칸은 막힘이다(섬 테두리 풀 칸은 걷지만 물건은 두지 않는다) — 물건·이벤트는 섬 안쪽 풀·길·광장에만 둔다. 다리·잔교 칸은 걷는다. "
  + "② 소품을 더할 때는 list_tileset_objects({tilesetId:\"sky_island\"}) → stamp_tileset_object 로 키트째 찍고, 문 앞 접근칸·길·다리·잔교를 막지 않는다. "
  + "③ 끝나면 check_reachability 로 시작 칸에서 문·다리 끝까지 닿는지 확인한다. 참고문서 list_tileset_references({tilesetId:\"sky_island\"}) 에 조각 사전·예제 배열·오류 그림이 있다.";

export function skyIslandPromptLines(project: Pick<Project, "tilesets" | "maps">, mapIds: readonly string[]): string[] {
  if (!hasSkyIslandTileset(project)) return [];
  return scopeUsesSkyIsland(project, mapIds) ? [SKY_ISLAND_POINTER_LINE, SKY_ISLAND_DETAIL_LINE] : [SKY_ISLAND_POINTER_LINE];
}

const STYLE_KO: Readonly<Record<SkyIslandStyleHint, string>> = {
  village: "하늘섬 마을", shrine: "구름 위 신전 섬", dock: "비공정 부두", archipelago: "섬 사슬",
  "room-cottage": "오두막 실내", "room-shrine": "신전 실내", "room-cabin": "비공정 선실", "room-observatory": "천문대 실내",
};

/** 의도 노트(모델 지시문 뒤에 붙는다). */
export function formatSkyIslandNote(target: SkyIslandTarget, targetMap: { id: string; width: number; height: number } | null): string {
  const where = target.mapId && !target.lived
    ? `지금 맵 '${target.mapId}'(${targetMap?.width ?? "?"}×${targetMap?.height ?? "?"})은 하늘섬 칩셋이고 비어 있다 → 이 맵에 compose_sky_island_map({mapId:"${target.mapId}", style:"${target.style}", seed}) 를 부른다(작으면 도구가 늘린다).`
    : target.mapId
      ? `지금 맵 '${target.mapId}' 는 하늘섬 칩셋이고 이미 내용이 있다 → 다시 짜려면 compose_sky_island_map({replace:true}) 를, 더하기만 하려면 list_tileset_objects → stamp_tileset_object 로 빈 풀에 더한다(기존 칸을 지우지 않는다).`
      : `하늘섬 맵이 아직 없다 → create_map({name, width:50, height:34, tilesetId:"sky_island"}) 로 새 맵을 바로 만들고 compose_sky_island_map({style:"${target.style}", seed}) 를 부른다.`;
  return [
    `[하늘섬 시공 — 하늘섬 칩셋] 이 요청의 칩셋은 번들 하늘섬 칩셋(sky_island)이다. 문장에서 읽은 구성은 ${STYLE_KO[target.style]}(style "${target.style}")이다 — 요청이 다른 것을 말하면 그쪽을 고른다. author_beodeul_town·다른 칩셋 도구는 쓰지 않는다.`,
    where,
    "키트 id 는 list_tileset_objects 결과에 있는 것만 쓴다(없는 id 를 지어 부르지 않는다). 구성 결과는 이미 채워져 있다 — 더할 때는 빈 풀 덩이에 한두 개, 건물 둘레 1칸·길 옆 칸은 비운다.",
    "순서: compose_sky_island_map 한 번 → 결과를 읽고(건물·다리·쓰임 구역) → 필요하면 건물 실내를 새 맵에 compose_sky_island_map(style:\"room-…\") 로 짓고 link_sky_island_interior 로 문과 잇는다 → 사람·이벤트는 섬 안쪽 길·광장에 → check_reachability. 낱칸 번호로 섬·하늘을 칠하지 않는다.",
  ].join("\n");
}

/** 컨셉 카드의 무대 낱말 → 타일셋 id(harness-data/game-concepts/seed.json tilesetHints 와 같은 줄). */
export const SKY_ISLAND_CONCEPT_HINT: Readonly<Record<string, string>> = { "하늘섬·비공정": SKY_ISLAND_TILESET_ID };
