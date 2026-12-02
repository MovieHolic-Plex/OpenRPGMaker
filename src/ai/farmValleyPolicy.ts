// 농장·목장 힐링 라이프 (farm_valley) 조수 연결 — 목장·농장·과수원·양조장·직판장·귀농 힐링 라이프 요청이 farm_valley 칩셋으로 가게 한다.
import type { Project, TilesetDef } from "@/project/types";
import { FARM_VALLEY_DEFAULT_SIZE, FARM_VALLEY_STYLE_KO, type FarmValleyStyle } from "@/project/farmValleyComposer";

export const FARM_VALLEY_TILESET_ID = "farm_valley";
const FARM_VALLEY_TEXTURE = "tex_farm_valley";

export function isFarmValleyTilesetDef(tileset: Pick<TilesetDef, "image"> | undefined): boolean {
  return tileset?.image.type === "bundled" && tileset.image.id === FARM_VALLEY_TEXTURE;
}

const NAMES_FARM_VALLEY_RE = /farm[_-]?valley|oprn-farm|농장\s*·?\s*목장\s*(?:칩셋|타일셋)/iu;
const FARM_VALLEY_RE = new RegExp([
  "목장\\s*이야기", "스타듀", "귀농", "힐링\\s*(?:농장|목장|시골|슬로라이프)", "슬로\\s*라이프",
  "(?:농장|목장)\\s*(?:경영|타이쿤|시뮬레이션|라이프|마을|게임)",
  "과수원\\s*(?:마을|농장)", "와이너리", "낙농", "치즈\\s*공방", "직판장", "양봉장",
  "\\b(?:farm\\s+valley|stardew|farming\\s+life|ranch\\s+sim|homestead\\s+farm|orchard\\s+winery)\\b",
].join("|"), "iu");

const OTHER_RE = /좀비|오컬트|헌터|게이트|사이버펑크|네온|우주\s*정거장|무림|무협|마법\s*학교|호그와트|\b(?:zombie|cyberpunk|hunter\s+gate|murim|wuxia)\b/iu;

export function namesFarmValleyTileset(text: string | undefined): boolean {
  return !!text && NAMES_FARM_VALLEY_RE.test(text);
}

export function describesFarmValley(text: string | undefined): boolean {
  return !!text && FARM_VALLEY_RE.test(text) && !OTHER_RE.test(text);
}

export function hasFarmValleyTileset(project: Pick<Project, "tilesets">): boolean {
  const def = project.tilesets[FARM_VALLEY_TILESET_ID];
  return !!def && isFarmValleyTilesetDef(def);
}

export function farmValleyStyleFor(text: string | undefined): FarmValleyStyle {
  const s = text ?? "";
  if (/실내|집\s*안|주방|침실|내부/u.test(s)) return "cozy_farmhouse_interior";
  if (/과수원|포도원|양조장|와이너리|직판장|장터|풍차/u.test(s)) return "orchard_winery_market";
  return "homestead_farm";
}

export const FARM_VALLEY_EXPOSED_TOOLS: readonly string[] = [
  "compose_farm_valley_map", "link_farm_valley_interior", "list_hand_interior_parts", "build_hand_interior_room",
  "list_tileset_objects", "stamp_tileset_object", "create_transfer_pair",
];

const STYLE_LIST = (Object.keys(FARM_VALLEY_STYLE_KO) as FarmValleyStyle[])
  .map((k) => `${k}=${FARM_VALLEY_STYLE_KO[k]}(${FARM_VALLEY_DEFAULT_SIZE[k].w}×${FARM_VALLEY_DEFAULT_SIZE[k].h})`)
  .join(" · ");

export const FARM_VALLEY_POINTER_LINE =
  "농장·목장·과수원·양조장·직판장 힐링 라이프 풍경은 번들 칩셋 farm_valley 로 짓는다: "
  + "create_map({tilesetId:\"farm_valley\"}) → 야외는 compose_farm_valley_map({style, seed}) 한 번으로 깐다 — style: " + STYLE_LIST + ". "
  + "건물 안(농가·잡화점·양조장·사과주 주점·낙농공방·대장간)은 build_hand_interior_room({tileset:\"farm_valley\", name, layout:{program:\"fv-farmhouse\"|\"fv-general-store\"|\"fv-winery-cellar\"|\"fv-cider-tavern\"|\"fv-dairy-barn\"|\"fv-country-smithy\"}}) 로 지어 link_farm_valley_interior 로 문과 잇는다.";
