// 그림체(화풍) 대분류 — 실제 픽셀 도트 화풍 호환 경계(버들류 16px 3/4 vs 몬스터 수집류 GBA풍).
//
// 왜 `tilesetFamily.ts` 와 분리하는가:
//  - 기존 `TilesetDef.family`(18종: oprn-atlas, oprn-modern, oprn-jp, oprn-joseon …)는 시대·무대(theme) 가드로,
//    조수가 조선 마을 맵 베이스(`map.tilesetId`)를 말없이 SF 정거장으로 갈아끼우는 사고를 막고 16개 전용 시공기를 분기한다.
//  - 반면 위층 프리팹·건물·실내 가구·소품을 한 팔레트에서 검색·스탬프할 때의 시각 호환 경계는
//    실제 도트 화풍 기준 딱 두 갈래(`beodeul` / `monster`, 월드맵 축척은 별도 제외)다.
import type { TilesetDef } from "./types";

export type ArtStyleGroupId = "beodeul" | "monster";

export type SharedThemeGroupId =
  | "beodeul"
  | "interior"
  | "modern"
  | "campus"
  | "jp"
  | "joseon"
  | "east"
  | "fantasy"
  | "scifi"
  | "monster-outdoor"
  | "monster-indoor"
  | "monster-emerald";

export interface SharedThemeChipDef {
  readonly id: SharedThemeGroupId;
  readonly label: string;
  readonly artStyle: ArtStyleGroupId;
}

export const SHARED_THEME_CHIPS: readonly SharedThemeChipDef[] = [
  { id: "beodeul", label: "버들항·마을", artStyle: "beodeul" },
  { id: "interior", label: "실내·가구", artStyle: "beodeul" },
  { id: "modern", label: "현대·차량", artStyle: "beodeul" },
  { id: "campus", label: "캠퍼스", artStyle: "beodeul" },
  { id: "jp", label: "일본 도시", artStyle: "beodeul" },
  { id: "joseon", label: "조선", artStyle: "beodeul" },
  { id: "east", label: "동양·무림·사막", artStyle: "beodeul" },
  { id: "fantasy", label: "판타지·자연", artStyle: "beodeul" },
  { id: "scifi", label: "SF·스팀펑크", artStyle: "beodeul" },
  { id: "monster-outdoor", label: "몬스터 야외", artStyle: "monster" },
  { id: "monster-indoor", label: "실내·체육관·던전", artStyle: "monster" },
  { id: "monster-emerald", label: "에메랄드 톤", artStyle: "monster" },
];

const BEODEUL_FAMILIES_SET = new Set<string>([
  "oprn-atlas",
  "oprn-joseon",
  "oprn-modern",
  "oprn-jp",
  "oprn-wizard",
  "oprn-pirate",
  "oprn-sengoku",
  "oprn-murim",
  "oprn-sky",
  "oprn-steampunk",
  "oprn-cyberpunk",
  "oprn-farm",
  "oprn-wild-frontier",
  "oprn-hunter",
  "oprn-occult",
  "oprn-campus",
  "oprn-scifi",
  "oprn-gothic",
  "oprn-prehistoric",
  "oprn-desert-east",
  "oprn-snow",
]);

const MONSTER_FAMILIES_SET = new Set<string>([
  "oprn-monster",
  "oprn-monster-emerald",
]);

const EXCLUDED_BUNDLED_TEXTURES = new Set<string>([
  "tex_beodeul_wave_places",
  "tex_worldmap_selected",
  "tex_worldmap_authoring",
  "tex_atlas_cartography",
]);

const MONSTER_TEXTURES_PREFIXES = [
  "tex_monster_",
  "tex_emerald_monster_",
  "tex_scarloxy_chipset_",
] as const;

const BEODEUL_EXTRA_TEXTURES = new Set<string>([
  "tex_oprn_atlas_vehicles",
]);

/**
 * 이 타일셋이 공유 프리팹 카탈로그의 어느 16px 화풍(`beodeul` | `monster`)에 속하는지 판별한다.
 * 월드맵 축척(`worldmap-kit`), 통째 장소 스냅숏 전용(`beodeul_wave_places`), 비-16px 시트,
 * 화풍 지정 없는 임의 업로드/테스트용 빈 타일셋은 `null` 을 돌려 기존 동작을 건드리지 않는다.
 */
export function tilesetArtStyleGroup(
  tileset: Pick<TilesetDef, "id" | "family" | "tileSize" | "image"> | undefined,
): ArtStyleGroupId | null {
  if (!tileset || tileset.tileSize !== 16) return null;
  if (tileset.family === "worldmap-kit" || tileset.family === "oprn-atlas-wave") return null;
  if (tileset.image.type === "bundled") {
    const tex = tileset.image.id;
    if (EXCLUDED_BUNDLED_TEXTURES.has(tex)) return null;
    if (MONSTER_TEXTURES_PREFIXES.some((prefix) => tex.startsWith(prefix))) return "monster";
    if (BEODEUL_EXTRA_TEXTURES.has(tex) || tex.startsWith("tex_beodeul_") || tex === "tex_atlas_biome_interior") {
      return "beodeul";
    }
  }
  if (tileset.family && MONSTER_FAMILIES_SET.has(tileset.family)) return "monster";
  if (tileset.family && BEODEUL_FAMILIES_SET.has(tileset.family)) return "beodeul";
  return null;
}

export function artStyleGroupLabel(style: ArtStyleGroupId): string {
  return style === "monster" ? "몬스터 수집류" : "버들류";
}

/** 번들 타일셋 id → 팔레트 테마 필터 그룹. */
export function sharedThemeGroupForTilesetId(tilesetId: string): SharedThemeGroupId | null {
  if (tilesetId === "atlas_biome_interior") return "interior";
  if (tilesetId === "beodeul-placeable-objects" || tilesetId.startsWith("beodeul_")) {
    return tilesetId === "beodeul_wave_places" ? null : "beodeul";
  }
  if (tilesetId === "modern_city" || tilesetId === "oprn_atlas_vehicles" || tilesetId === "wasteland_ruins" || tilesetId === "hunter_gate" || tilesetId === "occult_zombie") {
    return "modern";
  }
  if (tilesetId === "farm_valley" || tilesetId === "wild_frontier") return "fantasy";
  if (tilesetId === "modern_campus") return "campus";
  if (tilesetId === "jp_city") return "jp";
  if (tilesetId === "joseon_baram") return "joseon";
  if (tilesetId === "sengoku_edo" || tilesetId === "murim_wuxia" || tilesetId === "desert_east") return "east";
  if (
    tilesetId === "wizarding_world" ||
    tilesetId === "pirate_isles" ||
    tilesetId === "sky_island" ||
    tilesetId === "gothic_manor" ||
    tilesetId === "prehistoric" ||
    tilesetId === "snow_north"
  ) {
    return "fantasy";
  }
  if (tilesetId === "sf_station" || tilesetId === "steampunk_city" || tilesetId === "cyberpunk_city") return "scifi";
  if (tilesetId.startsWith("emerald_monster_")) return "monster-emerald";
  if (
    tilesetId === "monster_rooms" ||
    tilesetId === "monster_gyms" ||
    tilesetId === "monster_dungeon" ||
    tilesetId === "scarloxy_chipset_indoor"
  ) {
    return "monster-indoor";
  }
  if (tilesetId.startsWith("monster_") || tilesetId.startsWith("scarloxy_chipset_")) {
    return "monster-outdoor";
  }
  return null;
}

export function sharedThemeChipsForStyle(style: ArtStyleGroupId): readonly SharedThemeChipDef[] {
  return SHARED_THEME_CHIPS.filter((chip) => chip.artStyle === style);
}
