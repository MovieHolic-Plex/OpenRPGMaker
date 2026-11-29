// 무림 강호 · 중원 협객 (murim_wuxia) 조수 연결 — 무림·무협·강호·문파·객잔·표국·장경각·마교 요청이 murim_wuxia 칩셋으로 가게 한다.
import type { Project, TilesetDef } from "@/project/types";
import { MURIM_DEFAULT_SIZE, MURIM_STYLE_KO, type MurimStyle } from "@/project/murimWuxiaComposer";

export const MURIM_TILESET_ID = "murim_wuxia";
const MURIM_TEXTURE = "tex_murim_wuxia";

export function isMurimTilesetDef(tileset: Pick<TilesetDef, "image"> | undefined): boolean {
  return tileset?.image.type === "bundled" && tileset.image.id === MURIM_TEXTURE;
}

const NAMES_MURIM_RE = /murim[_-]?wuxia|oprn-murim|무림\s*·?\s*강호\s*(?:칩셋|타일셋)/iu;
const MURIM_RE = new RegExp([
  "무림", "무협", "강호", "중원\\s*(?:무림|협객|문파)", "정파", "사파", "마교", "혈교", "개방",
  "소림", "무당", "화산파", "아미파", "공동파", "점창파", "청성파", "곤륜파", "남궁세가", "제갈세가", "당문", "사천당가",
  "객잔", "표국", "장경각", "연무장", "비무대", "뇌대", "장문인", "주검방", "단약방", "약왕곡", "협객", "검객",
  "(?:무림|무협|강호|권법|검법|문파|무술|사범|수련)[^.?!\\n]{0,12}무관(?!하|한|히)|무관\\s*(?:도장|사범|관주|수련|제자)",
  "\\b(?:murim|wuxia|jianghu|martial\\s+sect|shaolin|wudang)\\b",
].join("|"), "iu");

const OTHER_RE = /조선|한옥|바람의\s*나라|암행어사|포도청|전국\s*시대|센고쿠|사무라이|쇼군|편의점|지하철|현대|아파트|마법\s*학교|호그와트|\b(?:joseon|sengoku|samurai|modern)\b/iu;

export function namesMurimTileset(text: string | undefined): boolean {
  return !!text && NAMES_MURIM_RE.test(text);
}

export function describesMurim(text: string | undefined): boolean {
  return !!text && MURIM_RE.test(text) && !OTHER_RE.test(text);
}

export function hasMurimTileset(project: Pick<Project, "tilesets">): boolean {
  const def = project.tilesets[MURIM_TILESET_ID];
  return !!def && isMurimTilesetDef(def);
}

export function murimStyleFor(text: string | undefined): MurimStyle {
  const s = text ?? "";
  if (/마교|혈마|혈교|사파|천마/u.test(s)) return "demon_sanctum";
  if (/죽림|대나무|도화|은거|논검정|절벽\s*정자/u.test(s)) return "bamboo_hermitage";
  if (/무관(?!하|한|히)|비무대|뇌대|연무장|수련장/u.test(s)) return "martial_dojo";
  if (/강남|사합원|비단|포목|전장|운하/u.test(s)) return "scholar_quarter";
  if (/객잔|주루|표국|거리|저자|장터/u.test(s)) return "jianghu_town";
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
