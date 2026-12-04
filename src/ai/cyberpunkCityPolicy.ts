// 사이버펑크 네온 시티 (cyberpunk_city, 계열 oprn-cyberpunk) 조수 연결 — 사이버펑크·네온 시티·야시장·구룡 뒷골목·메가코프·리퍼닥·넷러너 요청이
// 이 독립 번들 칩셋과 맵 구성기(compose_cyberpunk_city_map) 및 방 조립기(build_hand_interior_room)로 가게 한다.
// 주의: 노트·문장은 모델 지시문에 실린다 — PAW 전용 게이트를 켜는 낱말(현·대·모·던 이어 쓴 말, 영어 m-o-d-e-r-n)을 쓰지 않는다.
import type { Project, TilesetDef } from "@/project/types";

export const CYBERPUNK_TILESET_ID = "cyberpunk_city";
const CYBERPUNK_TEXTURE = "tex_cyberpunk_city";

export function isCyberpunkTilesetDef(tileset: Pick<TilesetDef, "image" | "id"> | undefined): boolean {
  return !!tileset && (tileset.id === CYBERPUNK_TILESET_ID || (tileset.image.type === "bundled" && tileset.image.id === CYBERPUNK_TEXTURE));
}

export function namesCyberpunkTileset(text: string | undefined): boolean {
  const low = (text ?? "").toLowerCase();
  return low.includes("cyberpunk_city") || low.includes("cyberpunk-city") || low.includes("oprn-cyberpunk");
}

export function describesCyberpunk(text: string | undefined): boolean {
  return namesCyberpunkTileset(text);
}

export function hasCyberpunkTileset(project: Pick<Project, "tilesets">): boolean {
  const def = project.tilesets[CYBERPUNK_TILESET_ID];
  return !!def && isCyberpunkTilesetDef(def);
}

export type CyberpunkOutdoorStyle =
  | "neon_avenue"
  | "night_market"
  | "kowloon_alley"
  | "megacorp_plaza"
  | "canal_docks"
  | "cyber_mall";

const CYBERPUNK_STYLES: ReadonlySet<string> = new Set<CyberpunkOutdoorStyle>([
  "neon_avenue", "night_market", "kowloon_alley", "megacorp_plaza", "canal_docks", "cyber_mall",
]);

export function cyberpunkStyleFor(text: string | undefined): CyberpunkOutdoorStyle {
  const low = (text ?? "").trim().toLowerCase();
  if (CYBERPUNK_STYLES.has(low)) return low as CyberpunkOutdoorStyle;
  return "neon_avenue";
}

export const CYBERPUNK_EXPOSED_TOOLS: readonly string[] = [
  "compose_cyberpunk_city_map", "link_cyberpunk_city_interior", "list_hand_interior_parts", "build_hand_interior_room",
  "list_tileset_objects", "stamp_tileset_object", "create_transfer_pair", "create_map", "show_map_region", "list_map_locations", "check_reachability",
];

export const CYBERPUNK_POINTER_LINE =
  "사이버펑크·네온 시티·메가코프 광장·야시장·구룡 뒷골목·리퍼닥·넷러너 장소는 독립 번들 칩셋 cyberpunk_city(계열 oprn-cyberpunk)로 짓는다(우주 정거장·달 기지는 sf_station): "
  + "create_map({tilesetId:\"cyberpunk_city\"}) → 야외는 compose_cyberpunk_city_map({style:\"neon_avenue\"|\"night_market\"|\"kowloon_alley\"|\"megacorp_plaza\"|\"canal_docks\"|\"cyber_mall\", seed}) 한 번으로 깐다. "
  + "건물 안(리퍼닥 클리닉·네온 클럽·넷러너 아지트·메가코프 로비·캡슐 햅·라멘 바)은 build_hand_interior_room({tileset:\"cyberpunk_city\", name, layout:{program:\"cp-ripperdoc\"|\"cp-neon-club\"|\"cp-netrunner-den\"|\"cp-megacorp-lobby\"|\"cp-capsule-hab\"|\"cp-ramen-bar\"}}) 로 지어 link_cyberpunk_city_interior 로 문과 잇는다.";
