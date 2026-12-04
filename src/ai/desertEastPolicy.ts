// 사막·동양풍(desert_east) 조수 연결 — 사막·오아시스·바자르·피라미드·아라비안·실크로드 요청이 버들항 로마풍 사막(author_beodeul_town theme:desert) 대신 이 칩셋으로 가게 한다.
// gothicPolicy·campusPolicy 와 같은 모양(대상 판정 + 포인터 줄 + 상세 줄 + 노트)이다.
//  - desert_east 는 번들에 구워졌다(2026-10-14, 야외·실내 한 시트, defaultAssets 의 ensureBundledTilesets 가 모든 프로젝트에 붙인다). 그래도 길은 «프로젝트에 칩셋이 있을 때만» 열린다.
//  - 「로마풍 사막」「버들항 사막」처럼 버들항을 가리키면 버들항이 이긴다(이 정책은 null). jp_city·고딕·캠퍼스가 먼저 잡으면 부르지 않는다.
// 배치는 구성기(src/project/desertEastComposer.ts)가 짠다 — 조수는 용도(kind)·씨앗만 고른다(맵 품질은 구성기의 조화 규칙이 지킨다).
// 주의: 노트·문장은 모델 지시문에 실린다 — PAW 전용 게이트를 켜는 낱말(현대·모던·modern)을 쓰지 않는다.

import type { IntentDeclaration } from "@/ai/intentDeclaration";
import type { Project, TilesetDef } from "@/project/types";

export const DESERT_EAST_TILESET_ID = "desert_east";
const DESERT_EAST_TEXTURE = "tex_desert_east";

export function isDesertEastTilesetDef(tileset: Pick<TilesetDef, "image"> | undefined): boolean {
  return tileset?.image.type === "bundled" && tileset.image.id === DESERT_EAST_TEXTURE;
}

export function namesDesertEastTileset(text: string | undefined): boolean {
  const low = (text ?? "").toLowerCase();
  return low.includes("desert_east") || low.includes("desert-east") || low.includes("oprn-desert-east");
}
/** 사막·동양풍 칩셋 식별자 일치 판정 — 자연어 키워드 정규식 제거. */
export function describesDesertEast(text: string | undefined): boolean {
  return namesDesertEastTileset(text);
}
export function hasDesertEastTileset(project: Pick<Project, "tilesets">): boolean {
  const def = project.tilesets[DESERT_EAST_TILESET_ID];
  return !!def && isDesertEastTilesetDef(def);
}

export interface DesertEastTarget {
  readonly mapId?: string;
  readonly lived?: boolean;
  /** 실내(찻집·가게·알현실·묘실·목욕탕·여관) 요청. */
  readonly indoor?: boolean;
  /** 야외 용도 — 노트에 kind 로 권한다. */
  readonly kinds?: readonly string[];
  /** 야외 요청이 함께 말한 실내(묘실·찻집 …). */
  readonly rooms?: readonly string[];
}

const DESERT_OUTDOORS = ["oasis", "bazaar", "palace", "pyramid", "caravanserai"] as const;
const DESERT_ROOMS = ["teahouse", "shop", "palace_hall", "tomb", "hammam", "inn"] as const;

export function desertKindsFor(text: string): string[] {
  const low = text.toLowerCase();
  const out = DESERT_OUTDOORS.filter((k) => low.includes(k));
  return out.length ? [...out] : ["oasis"];
}

export function desertRoomKindsFor(text: string): string[] {
  const low = text.toLowerCase();
  return DESERT_ROOMS.filter((k) => low.includes(k));
}

/**
 * 이 요청이 사막·동양풍 칩셋 작업인가 — 대상 맵이 desert_east 이거나 LLM 의도 선언이 compose_desert_east_* / desert_east 식별자를 가리킬 때.
 */
export function desertEastTargetFor(
  project: Pick<Project, "tilesets" | "maps">,
  intent: Pick<IntentDeclaration, "mode" | "space" | "source"> & { readonly tools?: readonly string[] },
  requestText: string | undefined,
  mapId: string | null | undefined,
  lived: boolean,
): DesertEastTarget | null {
  if (intent.source !== "llm" || (intent.mode !== "create" && intent.mode !== "modify")) return null;
  if (!hasDesertEastTileset(project)) return null;
  const text = requestText ?? "";
  const map = mapId ? project.maps[mapId] : undefined;
  if (map && isDesertEastTilesetDef(project.tilesets[map.tilesetId])) return { mapId: map.id, lived, kinds: desertKindsFor(text) };
  if (intent.mode !== "create") return null;
  const pickedTool = intent.tools?.some((t) => t === "compose_desert_east_map" || t === "compose_desert_east_room") === true;
  if (!pickedTool && !namesDesertEastTileset(text)) return null;
  const rooms = desertRoomKindsFor(text);
  if (intent.space === "interior" || intent.tools?.includes("compose_desert_east_room")) return { indoor: true, kinds: rooms };
  return { kinds: desertKindsFor(text), rooms };
}

export function scopeUsesDesertEast(project: Pick<Project, "tilesets" | "maps">, mapIds: readonly string[]): boolean {
  return mapIds.some((id) => isDesertEastTilesetDef(project.tilesets[project.maps[id]?.tilesetId ?? ""]));
}

/** 첫 요청부터 스키마가 보여야 하는 도구. */
export const DESERT_EAST_EXPOSED_TOOLS: readonly string[] = [
  "list_tileset_references", "read_tileset_reference", "create_map", "resize_map", "compose_desert_east_map", "compose_desert_east_room", "link_desert_east_interior",
  "list_tileset_objects", "stamp_tileset_object", "check_reachability", "show_map_region", "ask_tileset_change",
];

export const DESERT_EAST_POINTER_LINE =
  "사막·오아시스·바자르(시장 거리)·피라미드·지구라트·아라비안·실크로드 대상 숙소·사막 궁전 풍경은 번들 칩셋 desert_east(사막·동양풍 손 도트)로 짓는다 — 버들항 author_beodeul_town theme:\"desert\" 는 「로마풍 사막」을 말했을 때만 쓴다: "
  + "새 맵 create_map tilesetId:\"desert_east\" 로 만들고, 크기는 resize_map 으로 맞춘 뒤 "
  + "compose_desert_east_map({kind:\"oasis\"|\"bazaar\"|\"palace\"|\"pyramid\"|\"caravanserai\", seed}) 한 번으로 땅·길·건물·소품을 깐다(오아시스 48×36·바자르 48×32·궁전 46×38·피라미드 48×36·대상 숙소 40×32 언저리). "
  + "실내(찻집·가게·궁전 알현실·피라미드 묘실·목욕탕·여관)는 desert_east 맵을 하나 더 만들어 compose_desert_east_room({kind:\"teahouse\"|\"shop\"|\"palace_hall\"|\"tomb\"|\"hammam\"|\"inn\"}) 로 짓고 link_desert_east_interior 로 야외 문과 잇는다. "
  + "칸 번호로 칠하지 않는다 — 소품을 더할 때만 list_tileset_objects → stamp_tileset_object(문 접근칸·길은 막지 않는다). 사람은 Actor1 캐릭터 이벤트로 놓는다. "
  + "단 「피라미드 던전」「왕묘 던전」처럼 던전을 말하면 여러 방·함정·보스가 있는 던전이다 — desert_east 묘실 한 칸이 아니라 author_dungeon({type:\"pyramid\"}) 한 번으로 짓는다.";

export const DESERT_EAST_DETAIL_LINE =
  "이 작업의 맵은 사막·동양풍 칩셋(desert_east)이다. ⓪ 땅·길·건물·소품은 compose_desert_east_map 이 조화 규칙(바닥은 모래 한 재질 + 길·광장·풀·물·사구만 모서리 왕 타일, 건물 문은 남향·접근칸은 길, 소품은 맞는 땅 위·겹침 없음, 빈 땅마다 용도)을 지켜 한 번에 깐다. 손댄 맵을 다시 깔려면 replace:true. "
  + "① 결과 data.buildings[].doors 가 건물 문 칸(막힘)이고 access 가 문 앞 접근칸(걷는다) — 실내를 잇는 이동은 link_desert_east_interior 가 접근칸에 건다. "
  + "② 피라미드 입구(de-pyramid-door)는 compose 결과에 건물로 들어 있다 — 묘실(compose_desert_east_room kind:\"tomb\")과 잇는다. "
  + "③ compose 결과는 완성본이다 — 사용자가 따로 원하지 않으면 유적 조각·석재·소품을 낱개로 더 흩지 않는다(흩은 조각은 땅·짝 규칙을 모르고 떠 보인다). 소품을 더할 때는 길·광장·문 접근칸과 그 아래 한 칸, 물 칸을 피하고, 야자·갈대는 풀 위, 노점·분수는 포석 위, 낙타·천막은 모래 위에 둔다. ④ 마지막에 check_reachability 로 시작 칸 → 모든 문을 확인한다.";

export function desertEastPromptLines(project: Pick<Project, "tilesets" | "maps">, mapIds: readonly string[]): string[] {
  if (!hasDesertEastTileset(project)) return [];
  return scopeUsesDesertEast(project, mapIds) ? [DESERT_EAST_POINTER_LINE, DESERT_EAST_DETAIL_LINE] : [DESERT_EAST_POINTER_LINE];
}

const SIZE: Readonly<Record<string, string>> = { oasis: "48×36", bazaar: "48×32", palace: "46×38", pyramid: "48×36", caravanserai: "40×32" };
const ROOM_SIZE: Readonly<Record<string, string>> = { teahouse: "13×10", shop: "11×9", palace_hall: "17×14", tomb: "15×17", hammam: "13×11", inn: "13×10" };

export function formatDesertEastNote(target: DesertEastTarget, targetMap: { id: string; width: number; height: number } | null): string {
  if (target.indoor) {
    const kinds = target.kinds?.length ? target.kinds : ["teahouse"];
    return [
      "[사막·동양풍 실내 — desert_east] 이 요청은 사막·동양풍 실내다. 판타지 손 도트 실내(atlas_biome_interior)·build_hand_interior_room 은 쓰지 않는다(벽·바닥 결이 다르다).",
      `짓는 법: 방마다 create_map({name, width, height, tilesetId:"desert_east"}) → compose_desert_east_room({mapId, kind, seed}) 한 번. 이 요청의 방: ${kinds.map((k) => `${k}(${ROOM_SIZE[k] ?? "13×10"})`).join(" · ")}. `
        + "피라미드 «유적과 내부»처럼 야외도 함께 말했으면 야외(compose_desert_east_map kind:\"pyramid\")를 먼저 짓고 결과의 피라미드 입구 문과 묘실을 link_desert_east_interior 로 잇는다.",
      "도구가 벽·천장 테·바닥·가구·문 틈을 짜고 문에서 모든 바닥이 닿는지 확인한다 — 가구를 낱칸으로 더 칠하지 않는다.",
    ].join("\n");
  }
  const kinds = target.kinds?.length ? target.kinds : ["oasis"];
  const where = target.mapId && !target.lived
    ? `지금 맵 '${target.mapId}'(${targetMap?.width ?? "?"}×${targetMap?.height ?? "?"})은 desert_east 이고 비어 있다 → 크기를 맞춘 뒤 이 맵에 짓는다.`
    : target.mapId
      ? `지금 맵 '${target.mapId}' 는 desert_east 이고 이미 내용이 있다 → 다시 짜려면 compose_desert_east_map(replace:true), 더하려면 빈 땅에 stamp_tileset_object.`
      : `desert_east 맵이 아직 없다 → create_map({name, width, height, tilesetId:"desert_east"}) 로 새 맵을 바로 만든다.`;
  return [
    "[사막·동양풍 시공 — desert_east] 이 요청의 칩셋은 번들 사막·동양풍 칩셋(desert_east)이다. 버들항 author_beodeul_town(theme desert, 로마풍)은 쓰지 않는다.",
    where,
    `순서: (선택) list_tileset_references({tilesetId:"desert_east"}) 로 배치 규칙·예제를 읽는다 → create_map/resize_map → compose_desert_east_map({mapId, kind, seed}) — 이 요청의 kind: ${kinds.map((k) => `${k}(${SIZE[k] ?? "48×36"})`).join(" · ")}`
      + " → 실내를 말했으면 compose_desert_east_room 으로 방 맵을 짓고 link_desert_east_interior 로 문과 잇는다 → check_reachability. 길·집을 손으로 깔지 않는다.",
    "compose 결과는 완성본이다: 사용자가 더 원하지 않으면 stamp_tileset_object 로 유적 조각·석재·소품을 낱개로 더 흩지 않는다(구성기는 땅 재질·짝·용도를 맞춰 놓지만 낱개 찍기는 그 규칙을 모른다). 확인은 show_map_region 한두 번이면 된다.",
    ...(target.rooms?.length ? [`이 요청은 실내도 말했다: ${target.rooms.map((k) => `${k}(${ROOM_SIZE[k] ?? "13×10"})`).join(" · ")} — 야외를 깐 뒤 방 맵마다 create_map(tilesetId:"desert_east") → compose_desert_east_room → link_desert_east_interior(door = 야외 결과 data.buildings 의 문 칸, interiorMapId).`] : []),
  ].join("\n");
}

/** 컨셉 카드 무대 낱말 → 타일셋 id(seed.json tilesetHints 와 BUILDABLE_CONCEPT_TILESETS 에 같은 줄이 있다). */
export const DESERT_EAST_CONCEPT_HINT: Readonly<Record<string, string>> = { "사막·오아시스·아라비안": DESERT_EAST_TILESET_ID };
