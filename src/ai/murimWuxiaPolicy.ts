// 무림 강호 · 중원 협객 (murim_wuxia) 조수 연결 — 무림·무협·강호·문파·객잔·표국·장경각·마교 요청이 murim_wuxia 칩셋으로 가게 한다.
import type { Project, TilesetDef } from "@/project/types";
import { MURIM_DEFAULT_SIZE, MURIM_STYLE_KO, type MurimStyle } from "@/project/murimWuxiaComposer";

export const MURIM_TILESET_ID = "murim_wuxia";
const MURIM_TEXTURE = "tex_murim_wuxia";

export function isMurimTilesetDef(tileset: Pick<TilesetDef, "image"> | undefined): boolean {
  return tileset?.image.type === "bundled" && tileset.image.id === MURIM_TEXTURE;
}

export function namesMurimTileset(text: string | undefined): boolean {
  const low = (text ?? "").toLowerCase();
  return low.includes("murim_wuxia") || low.includes("murim-wuxia") || low.includes("oprn-murim");
}

export function describesMurim(text: string | undefined): boolean {
  return namesMurimTileset(text);
}

export function hasMurimTileset(project: Pick<Project, "tilesets">): boolean {
  const def = project.tilesets[MURIM_TILESET_ID];
  return !!def && isMurimTilesetDef(def);
}

const MURIM_STYLES: ReadonlySet<string> = new Set<MurimStyle>([
  "sect_mountain", "jianghu_town", "bamboo_hermitage", "martial_dojo", "scholar_quarter", "demon_sanctum",
]);

export function murimStyleFor(text: string | undefined): MurimStyle {
  const low = (text ?? "").trim().toLowerCase();
  if (MURIM_STYLES.has(low)) return low as MurimStyle;
  return "sect_mountain";
}

export const MURIM_EXPOSED_TOOLS: readonly string[] = [
  "compose_murim_wuxia_map", "link_murim_wuxia_interior", "list_hand_interior_parts", "build_hand_interior_room",
  "list_tileset_objects", "stamp_tileset_object", "create_transfer_pair",
];

const STYLE_LIST = (Object.keys(MURIM_STYLE_KO) as MurimStyle[])
  .map((k) => `${k}=${MURIM_STYLE_KO[k]}(${MURIM_DEFAULT_SIZE[k].w}×${MURIM_DEFAULT_SIZE[k].h})`)
  .join(" · ");

export const MURIM_POINTER_LINE =
  "무림·무협·강호·문파·객잔·표국·무관·마교 풍경은 번들 칩셋 murim_wuxia 로 짓는다(조선은 joseon_baram, 일본 전국·에도는 sengoku_edo): "
  + "create_map({tilesetId:\"murim_wuxia\"}) → 야외는 compose_murim_wuxia_map({style, seed}) 한 번으로 깐다 — style: " + STYLE_LIST + ". "
  + "건물 안(객잔·대전·장경각·무관·단약방·거처·상점)은 build_hand_interior_room({tileset:\"murim_wuxia\", name, floor:\"mu-in-floor-wood\", wall:\"mu-in-wall-inn\", layout:{program:\"mu-inn-1f\"}}) 로 지어 link_murim_wuxia_interior 로 문과 잇는다.";
