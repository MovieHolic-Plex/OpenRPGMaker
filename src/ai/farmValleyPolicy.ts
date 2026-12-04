// 농장·목장 힐링 라이프 (farm_valley) 조수 연결 — 목장·농장·과수원·양조장·직판장·귀농 힐링 라이프 요청이 farm_valley 칩셋으로 가게 한다.
import type { Project, TilesetDef } from "@/project/types";
import { FARM_VALLEY_DEFAULT_SIZE, FARM_VALLEY_STYLE_KO, type FarmValleyStyle } from "@/project/farmValleyComposer";

export const FARM_VALLEY_TILESET_ID = "farm_valley";
const FARM_VALLEY_TEXTURE = "tex_farm_valley";

export function isFarmValleyTilesetDef(tileset: Pick<TilesetDef, "image"> | undefined): boolean {
  return tileset?.image.type === "bundled" && tileset.image.id === FARM_VALLEY_TEXTURE;
}

export function namesFarmValleyTileset(text: string | undefined): boolean {
  const low = (text ?? "").toLowerCase();
  return low.includes("farm_valley") || low.includes("farm-valley") || low.includes("oprn-farm");
}

export function describesFarmValley(text: string | undefined): boolean {
  return namesFarmValleyTileset(text);
}

export function hasFarmValleyTileset(project: Pick<Project, "tilesets">): boolean {
  const def = project.tilesets[FARM_VALLEY_TILESET_ID];
  return !!def && isFarmValleyTilesetDef(def);
}

const FARM_VALLEY_STYLES: ReadonlySet<string> = new Set<FarmValleyStyle>([
  "homestead_farm", "orchard_winery_market", "cozy_farmhouse_interior",
]);

export function farmValleyStyleFor(text: string | undefined): FarmValleyStyle {
  const low = (text ?? "").trim().toLowerCase();
  if (FARM_VALLEY_STYLES.has(low)) return low as FarmValleyStyle;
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
