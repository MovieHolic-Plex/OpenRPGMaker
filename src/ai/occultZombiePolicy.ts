// K-오컬트 퇴마 & 도심 격리 (occult_zombie) 조수 연결 — K-오컬트·퇴마·무당 신당·좀비 격리·폐병원·아포칼립스 요청이 occult_zombie 칩셋으로 가게 한다.
import type { Project, TilesetDef } from "@/project/types";
import { OCCULT_ZOMBIE_DEFAULT_SIZE, OCCULT_ZOMBIE_STYLE_KO, type OccultZombieStyle } from "@/project/occultZombieComposer";

export const OCCULT_ZOMBIE_TILESET_ID = "occult_zombie";
const OCCULT_ZOMBIE_TEXTURE = "tex_occult_zombie";

export function isOccultZombieTilesetDef(tileset: Pick<TilesetDef, "image"> | undefined): boolean {
  return tileset?.image.type === "bundled" && tileset.image.id === OCCULT_ZOMBIE_TEXTURE;
}

export function namesOccultZombieTileset(text: string | undefined): boolean {
  const low = (text ?? "").toLowerCase();
  return low.includes("occult_zombie") || low.includes("occult-zombie") || low.includes("oprn-occult");
}

export function describesOccultZombie(text: string | undefined): boolean {
  return namesOccultZombieTileset(text);
}

export function hasOccultZombieTileset(project: Pick<Project, "tilesets">): boolean {
  const def = project.tilesets[OCCULT_ZOMBIE_TILESET_ID];
  return !!def && isOccultZombieTilesetDef(def);
}

const OCCULT_ZOMBIE_STYLES: ReadonlySet<string> = new Set<OccultZombieStyle>([
  "quarantine_district", "shaman_cursed_village", "hospital_shrine_interior",
]);

export function occultZombieStyleFor(text: string | undefined): OccultZombieStyle {
  const low = (text ?? "").trim().toLowerCase();
  if (OCCULT_ZOMBIE_STYLES.has(low)) return low as OccultZombieStyle;
  return "quarantine_district";
}

export const OCCULT_ZOMBIE_EXPOSED_TOOLS: readonly string[] = [
  "compose_occult_zombie_map", "link_occult_zombie_interior", "list_hand_interior_parts", "build_hand_interior_room",
  "list_tileset_objects", "stamp_tileset_object", "create_transfer_pair",
];

const STYLE_LIST = (Object.keys(OCCULT_ZOMBIE_STYLE_KO) as OccultZombieStyle[])
  .map((k) => `${k}=${OCCULT_ZOMBIE_STYLE_KO[k]}(${OCCULT_ZOMBIE_DEFAULT_SIZE[k].w}×${OCCULT_ZOMBIE_DEFAULT_SIZE[k].h})`)
  .join(" · ");

export const OCCULT_ZOMBIE_POINTER_LINE =
  "K-오컬트 퇴마·무당 신당·한국 도심 좀비 격리구역 풍경은 번들 칩셋 occult_zombie 로 짓는다: "
  + "create_map({tilesetId:\"occult_zombie\"}) → 야외는 compose_occult_zombie_map({style, seed}) 한 번으로 깐다 — style: " + STYLE_LIST + ". "
  + "건물 안(폐병원 병동·무당 신당·봉쇄 교실·지하철 대피소·약탈 마트·파출소 무기고)은 build_hand_interior_room({tileset:\"occult_zombie\", name, layout:{program:\"oz-hospital-ward\"|\"oz-shaman-sanctum\"|\"oz-cursed-classroom\"|\"oz-subway-shelter\"|\"oz-looted-mart-in\"|\"oz-police-outpost\"}}) 로 지어 link_occult_zombie_interior 로 문과 잇는다.";
