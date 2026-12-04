// 고딕 저택(gothic_manor) 조수 연결 — 자연어 키워드 정규식 추측을 제거하고,
// 대상 맵 타일셋·명시적 칩셋 ID·구조화 선언(declare_turn.world)만 사용한다.

import type { IntentDeclaration } from "@/ai/intentDeclaration";
import type { Project, TilesetDef } from "@/project/types";

export const GOTHIC_MANOR_TILESET_ID = "gothic_manor";
const GOTHIC_MANOR_TEXTURE = "tex_gothic_manor";

export function isGothicManorTilesetDef(tileset: Pick<TilesetDef, "image" | "id"> | undefined): boolean {
  return !!tileset && (tileset.id === GOTHIC_MANOR_TILESET_ID || (tileset.image.type === "bundled" && tileset.image.id === GOTHIC_MANOR_TEXTURE));
}

const GOTHIC_ID_TOKENS = ["gothic_manor", "gothic-manor"] as const;

export function namesGothicManorTileset(text: string | undefined): boolean {
  if (!text) return false;
  const low = text.toLowerCase();
  return GOTHIC_ID_TOKENS.some((t) => low.includes(t));
}

/** 자연어 키워드 정규식 판정을 제거했다 — 세계/칩셋 선택은 declare_turn.world 또는 명시적 칩셋 ID로 한다. */
export function describesGothicPlace(_text: string | undefined): boolean {
  return false;
}

export interface GothicTarget {
  /** 대상 맵이 이미 gothic_manor 면 그 맵 — 아니면 새 맵(또는 칩셋 안내). */
  readonly mapId?: string;
  readonly lived?: boolean;
}

/**
 * 이 요청이 고딕 저택 칩셋 작업인가.
 *  - 대상 맵이 이미 gothic_manor 면 그 맵(생성·수정).
 *  - 아니면 프로젝트에 칩셋이 있고 생성 요청이 명시적 칩셋 ID(gothic_manor)를 부른 경우.
 */
export function gothicTargetFor(
  project: Pick<Project, "tilesets" | "maps">,
  intent: Pick<IntentDeclaration, "mode" | "space" | "source">,
  requestText: string | undefined,
  mapId: string | null | undefined,
  lived: boolean,
): GothicTarget | null {
  if (intent.source !== "llm" || (intent.mode !== "create" && intent.mode !== "modify")) return null;
  const map = mapId ? project.maps[mapId] : undefined;
  if (map && isGothicManorTilesetDef(project.tilesets[map.tilesetId])) return { mapId: map.id, lived };
  if (intent.mode !== "create") return null;
  if (!Object.values(project.tilesets).some(isGothicManorTilesetDef)) return null;
  return namesGothicManorTileset(requestText) ? {} : null;
}

/** 범위 맵 중 하나라도 gothic_manor 인가(시스템 프롬프트 상세 줄 조건). */
export function scopeUsesGothic(project: Pick<Project, "tilesets" | "maps">, mapIds: readonly string[]): boolean {
  return mapIds.some((id) => isGothicManorTilesetDef(project.tilesets[project.maps[id]?.tilesetId ?? ""]));
}

/** gothic_manor 작업 첫 요청부터 스키마가 보여야 하는 도구 — 장소 빌더 → 참고문서 → 이벤트 → 접근칸 검사. */
export const GOTHIC_EXPOSED_TOOLS: readonly string[] = [
  "list_gothic_places", "build_gothic_place", "list_tileset_references", "read_tileset_reference", "stamp_object",
  "check_reachability", "show_map_region", "ask_tileset_change",
];

/** 시스템 프롬프트 한 줄(항상) — 칩셋이 있다는 사실과 길을 알린다. 칩셋이 프로젝트에 없으면 붙이지 않는다(gothicPromptLines). */
export const GOTHIC_POINTER_LINE =
  "호러·흉가·저택·공동묘지·예배당·납골당·미술관 분위기의 어두운 고딕 장소는 번들 칩셋 gothic_manor 로 짓는다(진짜 판타지 성·왕궁·마왕성 요청은 이 칩셋이 아니다): "
  + "장소 한 장은 build_gothic_place 한 번 — 야외 place:\"manor-grounds\"(흉가 저택과 정원)·\"graveyard\"(공동묘지와 예배당)·\"gallery-plaza\"(미술관 앞마당), "
  + "실내 place:\"hall\"·\"library\"·\"bedroom\"·\"kitchen\"·\"cellar\"·\"chapel\"·\"crypt\"·\"gallery\"(전시실). 목록은 list_gothic_places. 이 칩셋 맵을 낱칸 칠하기로 처음부터 그리지 않는다.";

/** gothic_manor 맵이 범위에 있을 때만 붙는 상세 순서. */
export const GOTHIC_DETAIL_LINE =
  "이 작업의 맵은 고딕 저택 칩셋(gothic_manor)이다. ① 새 장소는 build_gothic_place({place, name, seed}) 로 짓는다 — 둘레 철책·정문·건물·길·소품이 한 번에 들어가고 모든 문까지 길이 이어진다. "
  + "② 맵을 이을 때는 결과의 transferEndpoints[].endpoint 를 create_transfer_pair 의 a/b 에 그대로 넣는다(바깥 건물 문은 doorAt 까지 들어 있다 — 좌표를 고쳐 쓰지 않는다). 문 아래 접근 칸에는 NPC·물건을 세우지 않는다. "
  + "③ 한 요청 = 바깥 한 장 + 안 한 장 이상: 흉가 저택 → manor-grounds + hall, 공동묘지·예배당 → graveyard + chapel, 미술관 → gallery-plaza + gallery. 따로 지어 문으로 잇는다. 은신처(옷장·침대)는 기물 앞 칸에 상호작용 이벤트를 건다. "
  + "지은 맵을 크기·밀도만 바꾸려고 다시 짓지 않는다(들어오는 문이 어긋난다) — 더할 것은 stamp_object 로. "
  + "④ 소품을 더할 때만 list_tileset_references({tilesetId:\"gothic_manor\"}) 의 gm-kits-… 사전 id 로 stamp_object 하고, 끝나면 check_reachability 로 정문에서 모든 문에 닿는지 본다.";

/** 시스템 프롬프트에 붙일 줄들. 칩셋이 프로젝트에 없으면 아무것도 붙이지 않는다. */
export function gothicPromptLines(project: Pick<Project, "tilesets" | "maps">, mapIds: readonly string[]): string[] {
  if (!Object.values(project.tilesets).some(isGothicManorTilesetDef)) return [];
  return scopeUsesGothic(project, mapIds) ? [GOTHIC_POINTER_LINE, GOTHIC_DETAIL_LINE] : [GOTHIC_POINTER_LINE];
}

/** 의도 노트(모델 지시문 뒤에 붙는다). */
export function formatGothicNote(target: GothicTarget, targetMap: { id: string; width: number; height: number } | null): string {
  const where = target.mapId && !target.lived
    ? `지금 맵 '${target.mapId}'(${targetMap?.width ?? "?"}×${targetMap?.height ?? "?"})은 gothic_manor 이고 비어 있다 → 이 맵에 짓는다.`
    : target.mapId
      ? `지금 맵 '${target.mapId}' 는 gothic_manor 이고 이미 내용이 있다 → get_map_region 으로 빈 곳을 찾아 더한다(기존 칸을 지우지 않는다).`
      : "gothic_manor 맵이 아직 없다 → build_gothic_place({place, name}) 가 새 맵을 만들어 짓는다(mapId 생략). 지금 보는 맵이 다른 계열이어도 새 맵이라 괜찮다.";
  return [
    "[고딕 저택 시공 — gothic_manor] 이 요청의 칩셋은 번들 고딕 저택(gothic_manor)이다. 판타지 성 칩셋·버들항 도구는 쓰지 않는다.",
    where,
    "순서: build_gothic_place({place, name, seed}) 로 장소 한 장(야외 manor-grounds·graveyard·gallery-plaza, 실내 hall·library·bedroom·kitchen·cellar·chapel·crypt·gallery) → 바깥 한 장과 안 한 장(흉가 저택 manor-grounds+hall · 묘지 graveyard+chapel · 미술관 gallery-plaza+gallery) → 두 결과의 transferEndpoints[].endpoint 를 create_transfer_pair 의 a/b 에 그대로 → check_reachability. 지은 맵을 다시 짓지 않는다. 낱칸으로 처음부터 칠하지 않는다.",
  ].join("\n");
}
