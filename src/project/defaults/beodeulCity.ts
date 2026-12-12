// 버들항 v6 (로마풍 항구 도시, 100×100, 세 단) — the Python render (scripts/content/lib/city_v6) cut into one bundled
// 16px sheet. Built by scripts/content/build-beodeul-city.py (sheet + src/assets/beodeulCityTileset.json), references by
// scripts/content/prepare-beodeul-city-references.mjs (src/assets/beodeulCityReferences.json). openwiki/beodeul-city.md.
//
// Every cell of the city is a tile (lower = ground, upper = what the objects put over it); animated cells are
// consecutive frames with animationStrips. The structure kits are the districts and houses of the city, cut from it.
import sheet from "@/assets/beodeulCitySheet.json" with { type: "json" };
import { bundledJson } from "./bundledJson";
/** 번들 정의 JSON — 처음 쓸 때 읽는다(bundledJson.ts). 칸 수·한 줄 폭은 같은 굽기가 쓰는 작은 시트 메타(`beodeulCitySheet.json`)에서 읽는다. */
const data = () => bundledJson("beodeulCityTileset");
import references from "@/assets/beodeulCityReferences.json" with { type: "json" };
import { beodeulGroundReferences } from './beodeulGround';
import {beodeulFacilityReferences,ensureBeodeulFacilityKits} from './beodeulFacilities';
import {beodeulFormsHostReferences,ensureBeodeulForms} from './beodeulForms';
import {ensureBeodeulOrganic} from './beodeulOrganic';
import { ensureBeodeulFantasy } from "./beodeulFantasy";
import { ensureBeodeulPlaceableObjects } from "./beodeulPlaceableObjects";
import {stampBeodeulKitUse} from './beodeulKitUse';
import {beodeulReviewedHostReferences,ensureBeodeulReviewed} from './beodeulReviewed';
import {beodeulMassingHostReferences,ensureBeodeulMassing} from './beodeulMassing';
import type { AutotileGroup, PassFlag, StructureKitDef, TileAiMetadata, TileGroupMetadata, TilesetDef } from "../types";
import type { TilesetReferenceCategory } from "../tilesetReferences";
import { copyBundleEnd, relocateLocalTail, type LocalTailRelocation, type RelocationProject } from "./localTailRelocation";

/** 이번 실행에서 옮긴 사본 꼬리(진단용 — 로드 로그·증거 스크립트가 읽는다). */
export const beodeulTailRelocations: (LocalTailRelocation & { projectTileset: string })[] = [];

export const BEODEUL_CITY_TEXTURE = "tex_beodeul_city";
export const BEODEUL_CITY_ID = "beodeul_city";
export const BEODEUL_CITY_TILE_COUNT: number = sheet.count;
export const BEODEUL_CITY_TILES_PER_ROW: number = sheet.tilesPerRow;
/**
 * 도시 시트(build-beodeul-city.py) 의 칸 수. 그 뒤(23,936~)는 버들항 변형 20곳에서 사용자가 고른 조각 칸이다
 * (scripts/content/beodeul-picks/bake_picks.py, 키트 `bd-pick-*`). 덧붙이기 전용 — 앞 칸 번호는 바뀌지 않는다.
 */
export const BEODEUL_CITY_BASE_COUNT = 23936;
/**
 * 농장(beodeul_farm, 2026-10-13 첫 판 · 2026-10-14 2판 다시 그림 · 같은 날 3판 버들항 화풍 정렬 + 흙길 오토타일 `beodeul_farm_lane`·풀 무늬): 고른 조각 꼬리(27,648칸) 바로 뒤 768칸. 오토타일 `farmland`(농사 런타임이 경작지를 그릴 때 읽는 id)·
 * `farmland_watered`(런타임이 물 준 칸을 그릴 때 읽는 id), 작물 10칸, 울타리 13칸, 헛간 6×6·닭장 3×3, 키트 `bd-farm-*`. 번들이 소유하며 덧붙이기 전용이다
 * (scripts/content/beodeul-farm/bake_farm.py — 2판의 새 칸은 같은 768칸 안 빈 자리라 총 칸 수는 그대로다).
 */
export const BEODEUL_FARM_BASE = 27648;
export const BEODEUL_FARM_KIT_PREFIX = "bd-farm-";
export const BEODEUL_FARM_AUTOTILE_IDS: readonly string[] = ["farmland", "farmland_watered", "beodeul_farm_lane"];
/**
 * 던전 천장 테두리(2026-10-14 적대 QA, scripts/content/beodeul-dungeon/bake_dungeon_ceiling.py): 농장 꼬리(~28,415) 바로 뒤 한 행 128칸.
 * 변형 던전 렌더와 같은 함수(dlib.ceiling)로 자른 47 모양 × 결 2 + 허공 결 2. 오토타일 `beodeul_dungeon_ceiling`(+`_b`) —
 * author_beodeul_dungeon 이 방·통로 바깥 천장을 이 그룹으로 깔아 바닥·벽과 닿는 쪽마다 벽 두께 띠를 두른다. 번들 소유, 덧붙이기 전용.
 */
export const BEODEUL_DUNGEON_CEILING_BASE = 28416;
export const BEODEUL_DUNGEON_AUTOTILE_IDS: readonly string[] = ["beodeul_dungeon_ceiling", "beodeul_dungeon_ceiling_b"];
/**
 * 마을 성벽(2026-10-22 3판, scripts/content/beodeul-wall/bake_wall.py · wall_art.py): 던전 천장 꼬리(~28,543) 바로 뒤 두 행 256칸.
 * 3/4 성벽 윗면 두 줄·앞면 세 줄·2×2 모서리·두 열 세로 성벽·틈 끝 마감, 4×7 성문루(아치 터널·닫힌 문), 3×7 망루, 3×3 옆 계단, 2층 땅 그림자.
 * 키트 `bd-wall-*`, 칸 묶음 `beodeul:town_wall*`. author_beodeul_town walls:true 가 마을 둘레에 쓴다(beodeulTownWall.ts). 번들 소유, 덧붙이기 전용.
 */
export const BEODEUL_TOWN_WALL_BASE = 28544;
export const BEODEUL_WALL_KIT_PREFIX = "bd-wall-";
/**
 * 던전 gap 묶음(2026-10-23, scripts/content/beodeul-dungeon/bake_gap.py): 성벽 꼬리(~29,567) 바로 뒤. dungeon-chipset 하네스에서 고른 조각 —
 * 바위 채움·물·용암·얼음 오토타일(`beodeul_dungeon_rock_<줄>` 등, 4장면은 animationStrips), 키트 `bd-dg-*`(문·레버·고블린 야영·말뚝 울·탑 링·화살 구멍 창).
 * 칸 그림의 정본은 tiledata/beodeul-dungeon/gap/ (덧붙이기 전용 — 다시 고른 조각은 새 칸, 옛 칸은 남는다). 번들 소유.
 */
export const BEODEUL_DUNGEON_GAP_BASE = 29568;
export const BEODEUL_DUNGEON_GAP_KIT_PREFIX = "bd-dg-";
/** gap 오토타일 id(줄마다·얼음). 천장(beodeul_dungeon_ceiling*)과 구별한다. */
export const isBeodeulDungeonGapAutotile = (id: string): boolean => /^beodeul_dungeon_(rock|water|lava|ice|theme_)/.test(id) || /^beodeul_dungeon_ceiling_(ice|sand|void)$/.test(id);
/**
 * 던전 주제 묶음(2026-10-23 dungeon-themes, scripts/content/beodeul-dungeon/bake_theme.py): gap 꼬리(~30,847) 바로 뒤. 숲·늪·피라미드·얼음·마법탑·마계·
 * 광산·묘지·성 주제 기물 키트 `bd-pick-dungeon-theme-*`(시공기 TK 이름), 오토타일 `beodeul_dungeon_theme_*`·천장 테두리 `beodeul_dungeon_ceiling_(ice|sand|void)`.
 * gap 꼬리와 같은 막힘 규칙을 따른다(그 자리에 이식 칸이 있는 사본은 둘 다 받지 않는다). 칸 정본 tiledata/beodeul-dungeon/theme/.
 */
export const BEODEUL_DUNGEON_THEME_BASE = 30848;
export const BEODEUL_DUNGEON_THEME_KIT_PREFIX = "bd-pick-dungeon-theme-";
export const BEODEUL_DUNGEON_THEME2_KIT_PREFIX = "bd-pick-dungeon-theme2-";
/** 동굴 기물 꼬리(2026-10-29, bake_cave.py, 33,920~): object-gen 으로 그린 석순·수정·뼈 더미·계단 등. 주제 2 꼬리 뒤라 같은 막힘(theme2Blocked)을 따른다. */
export const BEODEUL_DUNGEON_CAVE_KIT_PREFIX = "bd-pick-dungeon-cave-";
/**
 * 쓰임 마당 바닥(2026-10-22 village-art, scripts/content/beodeul-yard/bake_yard.py · yard_art.py): 던전 주제 꼬리(~33,151) 바로 뒤 두 행 256칸(33,152~33,407: 마당 71칸, 포도나무 줄 16칸 33,223~, 판석→흙 가장자리 129칸 33,239~ `beodeul_yard_flag_dirt`).
 * 2026-10-24 main 의 던전 gap·주제 꼬리가 29,568~ 를 먼저 차지해 29,568 에서 33,024 로, 2026-10-25 main 의 주제 꼬리가 33,151 까지 늘어 다시 33,152 로 옮겼다(덧붙이기 전용, main 에 나간 적 없는 번호).
 * 8방 오토타일 셋 — 자갈 마당 `beodeul_yard_cobble`·다진 흙 마당 `beodeul_yard_dirt`·판석 마당 `beodeul_yard_flag`(속 변형 8, 가장자리·바깥/안쪽 모서리).
 * dress_village_quarter 가 광산·포도원·신전 폐허·성벽 장터 덩이 밑에 깐다. 키트 `bd-yard-*`, 칸 묶음 `beodeul:yard_*`. 번들 소유.
 */
export const BEODEUL_YARD_BASE = 33152;
export const BEODEUL_YARD_KIT_PREFIX = "bd-yard-";
export const BEODEUL_YARD_AUTOTILE_IDS: readonly string[] = ["beodeul_yard_cobble", "beodeul_yard_dirt", "beodeul_yard_flag"];
/**
 * 왕도 아스텔 묶음(2026-10-27, scripts/content/beodeul-capital/bake_capital.py · capital_art.py): 마당 꼬리(~33,407) 바로 뒤.
 * 파란 원뿔 둥근 성벽 탑·운하 수문(북·남)·광장 분수·포고 단·왕실 깃대·벽걸이 깃발·방패·왕실 가로등·쌍등·운하 선착 계단·갑문 —
 * 키트 `bd-capital-*`, 칸 묶음 `beodeul:capital_*`. 번들 소유, 덧붙이기 전용.
 */
export const BEODEUL_CAPITAL_BASE = 33408;
export const BEODEUL_CAPITAL_KIT_PREFIX = "bd-capital-";
/**
 * 던전 주제 2 묶음(2026-10-27, scripts/content/beodeul-dungeon/bake_theme2.py): 왕도 꼬리(~33,663) 바로 뒤. 주제 꼬리(30,848~33,151)는
 * 마당 꼬리에 막혀 자랄 수 없어(출하된 번호를 옮기면 저장된 맵이 깨진다) 큰 조각을 시트 끝에 덧붙인다 — 첫 조각은 마계 판석 밭 14×10 + 벽 밑 그늘 줄.
 * 키트 `bd-pick-dungeon-theme2-*`, 칸 묶음 `beodeul:dungeon_theme2*`. 번들 소유, 덧붙이기 전용. 칸 정본 tiledata/beodeul-dungeon/theme2/.
 */
export const BEODEUL_DUNGEON_THEME2_BASE = 33664;
/** 주제 2 꼬리의 오토타일(2026-11-09): 설원 밟힌 눈길(폴른 스타 서리나루 길·광장). 기존 사본에도 주제 2 칸과 함께 들어간다. */
export const BEODEUL_THEME2_AUTOTILE_IDS = ["beodeul_snow_road"];
/** v2 저대비 바닥·47-블롭 오토타일(59,776~60,799, 2026-11-29): 풀밭 4×4 · 길 포석 · 광장 판석 · 모랫길 · 마당 흙 판석. */
export const BEODEUL_V2_FLOOR_AUTOTILE_IDS: readonly string[] = [
  "beodeul_meadow_4x4",
  "beodeul_road_autotile",
  "beodeul_plaza_autotile",
  "beodeul_sand_autotile",
  "beodeul_yard_flag_dirt",
];
export const BEODEUL_V2_FLOOR_GROUP_IDS: readonly string[] = [
  "beodeul:paving",
  "beodeul:sand",
];
/** v3·v4 자연·세계관 지형 및 8~12프레임 수역·액체 오토타일(38,272~46,463 및 56,704~59,775, 2026-11-30). */
export const BEODEUL_V3_TERRAIN_AUTOTILE_IDS: readonly string[] = [
  "beodeul_water_clear_brook",
  "beodeul_water_deep_sea",
  "beodeul_water_jade_pond",
  "beodeul_water_marsh_bog",
  "beodeul_water_surf_foam",
  "beodeul_water_mountain_rapid",
  "beodeul_water_hot_spring",
  "beodeul_water_starlight_mana",
  "beodeul_liquid_poison_mire",
  "beodeul_liquid_molten_lava",
  "beodeul_grass_clover",
  "beodeul_grass_tall",
  "beodeul_grass_moss",
  "beodeul_grass_dry",
  "beodeul_grass_heath",
  "beodeul_grass_blue_moonflower",
  "beodeul_grass_white_flower",
  "beodeul_ground_red_ochre",
  "beodeul_ground_wet_mud",
  "beodeul_ground_beach_sand",
  "beodeul_ground_river_gravel",
  "beodeul_ground_forest_humus",
  "beodeul_ground_limestone",
  "beodeul_ground_elven_marble",
  "beodeul_ground_scorched_battle",
  "beodeul_ground_northern_snow",
  "beodeul_ground_corrupt_miasma",
  "beodeul_canal_lake_47",
  "beodeul_lakeshore_grass",
  "beodeul_lakeshore_sand",
];
export const BEODEUL_V3_TERRAIN_GROUP_IDS: readonly string[] = [
  "beodeul:water_clear_brook",
  "beodeul:water_deep_sea",
  "beodeul:water_jade_pond",
  "beodeul:water_marsh_bog",
  "beodeul:water_surf_foam",
  "beodeul:water_mountain_rapid",
  "beodeul:water_hot_spring",
  "beodeul:water_starlight_mana",
  "beodeul:liquid_poison_mire",
  "beodeul:liquid_molten_lava",
  "beodeul:grass_clover",
  "beodeul:grass_tall",
  "beodeul:grass_moss",
  "beodeul:grass_dry",
  "beodeul:grass_heath",
  "beodeul:grass_blue_moonflower",
  "beodeul:grass_white_flower",
  "beodeul:ground_red_ochre",
  "beodeul:ground_wet_mud",
  "beodeul:ground_beach_sand",
  "beodeul:ground_river_gravel",
  "beodeul:ground_forest_humus",
  "beodeul:ground_limestone",
  "beodeul:ground_elven_marble",
  "beodeul:ground_scorched_battle",
  "beodeul:ground_northern_snow",
  "beodeul:ground_corrupt_miasma",
];
/** v7 6대 판타지 서브장르 지형 14종 · 8프레임 액체/수역 4종 오토타일(37,853~38,271 · 60,416~60,799 · 61,824~65,535, 2026-12-01). */
export const BEODEUL_V7_TERRAIN_AUTOTILE_IDS: readonly string[] = [
  "beodeul_ter_starlight_plaza",
  "beodeul_ter_archive_checker",
  "beodeul_ter_glowing_mycelium",
  "beodeul_ter_labyrinth_moss_slab",
  "beodeul_ter_carnivore_vine_turf",
  "beodeul_ter_abyss_basalt_ledge",
  "beodeul_ter_abyss_flower_carpet",
  "beodeul_ter_trench_mud_track",
  "beodeul_ter_citadel_ash_brick",
  "beodeul_ter_misty_moor_heather",
  "beodeul_ter_ancient_bronze_plate",
  "beodeul_ter_golden_cobble_road",
  "beodeul_ter_frost_tundra_scree",
  "beodeul_ter_obsidian_altar_tile",
  "beodeul_liquid_dungeon_canal",
  "beodeul_liquid_acid_slime",
  "beodeul_liquid_moonlit_mirror",
  "beodeul_liquid_crimson_eclipse",
];
export const BEODEUL_V7_TERRAIN_GROUP_IDS: readonly string[] = [
  "beodeul:ter_starlight_plaza",
  "beodeul:ter_archive_checker",
  "beodeul:ter_glowing_mycelium",
  "beodeul:ter_labyrinth_moss_slab",
  "beodeul:ter_carnivore_vine_turf",
  "beodeul:ter_abyss_basalt_ledge",
  "beodeul:ter_abyss_flower_carpet",
  "beodeul:ter_trench_mud_track",
  "beodeul:ter_citadel_ash_brick",
  "beodeul:ter_misty_moor_heather",
  "beodeul:ter_ancient_bronze_plate",
  "beodeul:ter_golden_cobble_road",
  "beodeul:ter_frost_tundra_scree",
  "beodeul:ter_obsidian_altar_tile",
  "beodeul:liquid_dungeon_canal",
  "beodeul:liquid_acid_slime",
  "beodeul:liquid_moonlit_mirror",
  "beodeul:liquid_crimson_eclipse",
];
/** 고른 조각 키트 id 머리. 번들이 소유한다(기존 사본에서 같은 id 는 번들 것으로 바꾼다). */
export const BEODEUL_PICK_KIT_PREFIX = "bd-pick-";
/**
 * 버들항은 처음부터 코드로 그린 생성 칩셋이다(2026-09-29 EasyRPG 계열 폐기 결정). 시트 JSON 은 "easyrpg" 로 적혀 있어
 * 숲마을과 같은 계열로 묶였고, 계열 검사가 버들항 맵에서 숲마을 새 맵으로 가는 것을 막지 못했다.
 */
export const BEODEUL_CITY_FAMILY = "oprn-atlas";
const REFERENCES = references as unknown as TilesetReferenceCategory[];

/** 새 사본의 기본 참고문서(시설·형태·허용 건물 문서는 아래 create 의 ensure 들이 덧붙인다). */
function baseReferenceDocuments(): TilesetReferenceCategory[] {
  return [...structuredClone(REFERENCES),...beodeulGroundReferences()];
}

/**
 * 새 사본이 들고 태어나는 참고문서 전부 — `createBeodeulCityTileset().referenceDocuments` 와 같은 값을 정의 JSON 없이 만든다
 * (로드가 저장본에서 뺀 번들 참고문서를 되돌릴 때 쓴다, installReferenceOwners.ts). create 의 ensure 셋은 새 용도를 끝에 덧붙인다.
 * 용도 id 가 겹치면(합치기 규칙이 끼면) 통째로 만든 값을 쓴다.
 */
export function beodeulCityBundledReferenceDocuments(): TilesetReferenceCategory[] {
  const docs = baseReferenceDocuments();
  const ids = new Set(docs.map((category) => category.id));
  for (const category of [...beodeulFacilityReferences(), ...beodeulFormsHostReferences(), ...beodeulReviewedHostReferences(), ...beodeulMassingHostReferences()]) {
    if (ids.has(category.id)) return createBeodeulCityTileset().referenceDocuments ?? [];
    ids.add(category.id);
    docs.push(structuredClone(category));
  }
  return docs;
}

/** Independent copy of the shipped tileset, born with its reference documents. */
export function createBeodeulCityTileset(placeables: "current" | "pre-ingest" = "current"): TilesetDef {
  const tileset = createBeodeulCityBase();
  ensureBeodeulPlaceableObjects(tileset, placeables);
  return tileset;
}

function createBeodeulCityBase(): TilesetDef {
  const tileset:TilesetDef = {
    id: BEODEUL_CITY_ID,
    name: data().name,
    image: { type: "bundled", id: BEODEUL_CITY_TEXTURE },
    kind: "custom",
    family: BEODEUL_CITY_FAMILY,
    tileSize: data().tileSize,
    tilesPerRow: sheet.tilesPerRow,
    count: sheet.count,
    passability: structuredClone(data().passability) as PassFlag[],
    priority: [...data().priority] as ("lower" | "upper")[],
    terrain: [...data().terrain],
    tileMeta: structuredClone(data().tileMeta) as TileAiMetadata[],
    tileGroups: structuredClone(data().tileGroups) as TileGroupMetadata[],
    animationStrips: structuredClone(data().animationStrips),
    structureKits: structuredClone(data().structureKits) as unknown as StructureKitDef[],
    autotileGroups: structuredClone(data().autotileGroups) as unknown as AutotileGroup[],
    referenceDocuments: baseReferenceDocuments(),
    // 방 짓기 역할표: 버들항 집 안(실내 토막)은 이 칩셋으로 짓는다 — 사양 src/assets/beodeulInteriorSpec.json.
    roomKit: { builtin: BEODEUL_CITY_ID },
  };
  ensureBeodeulFacilityKits(tileset);
  ensureBeodeulForms(tileset);
  ensureBeodeulReviewed(tileset);
  ensureBeodeulMassing(tileset);
  ensureBeodeulOrganic(tileset);
  ensureBeodeulFantasy(tileset);
  // 문 달린 건물 킷 전부에 크기 단(tier:)과 표에 있는 안의 방 종류(interior:)를 적는다 — beodeulKitUse.ts.
  stampBeodeulKitUse(tileset);
  return tileset;
}

/**
 * Keep the shipped guidance current in older copies. The bundle owns every document/image whose id starts with `bd-`
 * (the learning result belongs to the bundle, not to one project row): a shipped category that is missing is added, and in a
 * shipped category that exists the `bd-` entries are replaced by the shipped ones. Entries an author added (other ids),
 * authored categories and shared pointers are left alone. Round 4 needed this: the round-3 copies still taught the square grid.
 */
export function ensureBeodeulCityReferences(tileset: TilesetDef): boolean {
  if (tileset.id !== BEODEUL_CITY_ID || tileset.image.type !== "bundled" || tileset.image.id !== BEODEUL_CITY_TEXTURE
    || tileset.referenceSourceTilesetId) return false;
  const own = (id: string) => id.startsWith("bd-");
  const cats = [...(tileset.referenceDocuments ?? [])];
  let changed = false;
  // 성벽 꼬리를 받지 못한 사본(그 자리에 이식 칸이 있던 옛 사본)에는 성벽 참고문서를 심지 않는다 — 없는 칸을 가리키게 된다
  const hasWall = (tileset.tileMeta?.[BEODEUL_TOWN_WALL_BASE]?.label ?? "").includes("성벽");
  // 이야기 기물 꼬리(34,944~)도 같다 — 그 칸을 받지 못한 사본에는 그 참고문서를 심지 않는다
  const hasObjects = (tileset.tileMeta?.[BEODEUL_OBJECTS_BASE]?.label ?? "").startsWith("버들항 기물");
  for (const shipped of REFERENCES) {
    if (shipped.id === "beodeul-town-wall" && !hasWall) continue;
    if (shipped.id === "beodeul-objects" && !hasObjects) continue;
    const i = cats.findIndex(existing => existing.id === shipped.id);
    if (i < 0) { cats.push(structuredClone(shipped)); changed = true; continue; }
    const cur = cats[i]!;
    const next = { ...cur, name: shipped.name, description: shipped.description,
      documents: [...(cur.documents ?? []).filter(doc => !own(doc.id)), ...shipped.documents],
      images: [...(cur.images ?? []).filter(image => !own(image.id)), ...shipped.images] } as TilesetReferenceCategory;
    if (JSON.stringify(next) !== JSON.stringify(cur)) { cats[i] = structuredClone(next); changed = true; }
  }
  if (changed) tileset.referenceDocuments = cats;
  return changed;
}

/**
 * A copy cut from an older sheet (another cell count) points at tile numbers that no longer exist, so its cell tables are
 * replaced by the shipped ones (tile tables, groups, autotiles, kits, strips). Same-count copies — including ones whose
 * author added groups or kits — are left alone. When the cell tables are replaced, the shipped reference categories (same
 * category id) are replaced too: their cell numbers belong to the old sheet. Authored categories stay; missing shipped ones are
 * added by ensureBeodeulCityReferences. A same-count copy only gains the shipped kits it lacks (by kit id).
 *
 * Picked-parts extension (2026-10-01): the sheet grows only at the end (BEODEUL_CITY_BASE_COUNT onward = the picked Beodeul
 * variant parts). A copy whose count is between the base and the shipped count is the same city sheet with a shorter (or no)
 * picks tail, so it is extended in place: the cell tables from the base onward are taken from the bundle (the bundle owns that
 * range), animation strips in that range are replaced, bundle-owned `bd-pick-*` kits are replaced/added, and every other kit,
 * group and authored entry stays. Cells 0..base-1 are not touched, so maps painted on the city sheet do not change.
 */
export function ensureBeodeulCityTileset(tileset: TilesetDef, project?: RelocationProject): boolean {
  if (tileset.id !== BEODEUL_CITY_ID || tileset.image.type !== "bundled" || tileset.image.id !== BEODEUL_CITY_TEXTURE) return false;
  // 옛 사본은 계열이 "easyrpg" 로 들어 있다 — 생성 칩셋 계열로 고친다.
  const kitFixed = !tileset.roomKit;
  if (kitFixed) tileset.roomKit = { builtin: BEODEUL_CITY_ID };
  const familyFixed = tileset.family !== BEODEUL_CITY_FAMILY || kitFixed;
  if (tileset.family !== BEODEUL_CITY_FAMILY) tileset.family = BEODEUL_CITY_FAMILY;
  const citySheet = tileset.autotileGroups?.some(group => group.id === "beodeul_road_autotile") ?? false;
  if (citySheet && tileset.count >= BEODEUL_CITY_BASE_COUNT) {
    // 사본의 번들 끝 = 바탕 이후 첫 이식 칸(없으면 칸 수). 더 새 번들에서 저장된 사본(번들 끝이 지금보다 뒤)은 칸 표를 줄이지 않는다.
    const copyEnd = copyBundleEnd(tileset, BEODEUL_CITY_BASE_COUNT);
    if (copyEnd > sheet.count) return familyFixed;
    // 그 뒤 프로젝트 이식 칸(민가·형태·허용 건물·바닥·공방 칸)이 지금 번들 꼬리(농장·던전 천장·성벽 …)와 겹치면 새 번들 끝 뒤로 통째로 민다 —
    // 이 칩셋을 쓰는 맵·킷·오토타일·changeTile 의 번호도 같이 고친다(localTailRelocation.ts). 그래야 기존 프로젝트도 새 꼬리를 받는다.
    const moved = project && copyEnd < sheet.count ? relocateLocalTail(project, tileset.id, BEODEUL_CITY_BASE_COUNT, sheet.count) : null;
    if (moved) beodeulTailRelocations.push({ projectTileset: tileset.id, ...moved });
    // 옮기지 못한 사본(프로젝트 없이 부른 경우)은 예전처럼 겹치는 꼬리를 받지 않는다.
    // 농장 꼬리(27,648~28,415)가 생기기 전에 저장된 사본은 그 자리에 공방·기물 이식 칸(tileGrafts)을 이미 쓰고 있을 수 있다.
    // 번들 꼬리를 덮으면 그 칸의 통행·그림이 바뀌므로 그 사본은 농장 칸을 받지 않는다(밭은 단색 흙 폴백).
    const grafts = tileset.tileGrafts ?? [];
    if (grafts.some(graft => graft.targetTile >= BEODEUL_FARM_BASE && graft.targetTile < BEODEUL_DUNGEON_CEILING_BASE)) return familyFixed || !!moved;
    // 던전 천장 꼬리(28,416~)도 같은 이유: 그 자리에 이식 칸을 쓴 사본은 꼬리를 농장 끝까지만 받는다(던전은 테두리 없는 허공으로 물러선다).
    const dungeonBlocked = grafts.some(graft => graft.targetTile >= BEODEUL_DUNGEON_CEILING_BASE && graft.targetTile < BEODEUL_TOWN_WALL_BASE);
    // 성벽 꼬리(28,544~)도 같다: 그 자리에 이식 칸을 쓴 사본은 꼬리를 던전 천장 끝까지만 받고 성벽 키트·묶음도 받지 않는다(마을은 성벽 없이 지어진다).
    const wallBlocked = dungeonBlocked || grafts.some(graft => graft.targetTile >= BEODEUL_TOWN_WALL_BASE && graft.targetTile < BEODEUL_DUNGEON_GAP_BASE);
    // 던전 gap 꼬리(29,568~)도 같다: 그 자리에 이식 칸을 쓴 사본은 성벽 끝까지만 받고 bd-dg 키트·gap 오토타일도 받지 않는다(시공기는 옛 천장·물로 물러선다).
    const gapBlocked = wallBlocked || grafts.some(graft => graft.targetTile >= BEODEUL_DUNGEON_GAP_BASE && graft.targetTile < BEODEUL_YARD_BASE);
    // 마당 바닥 꼬리(33,152~)도 같다: 그 자리에 이식 칸을 쓴 사본은 던전 주제 끝까지만 받고 마당 오토타일·키트를 받지 않는다(쓰임 덩이는 마당 없이 풀밭에 앉는다).
    const yardBlocked = gapBlocked || grafts.some(graft => graft.targetTile >= BEODEUL_YARD_BASE && graft.targetTile < BEODEUL_CAPITAL_BASE);
    // 왕도 아스텔 꼬리(33,408~)도 같다: 그 자리에 이식 칸을 쓴 사본은 마당 끝까지만 받고 bd-capital 키트·묶음을 받지 않는다.
    const capitalBlocked = yardBlocked || grafts.some(graft => graft.targetTile >= BEODEUL_CAPITAL_BASE && graft.targetTile < BEODEUL_DUNGEON_THEME2_BASE);
    // 던전 주제 2 꼬리(33,664~)도 같다: 그 자리에 이식 칸을 쓴 사본은 왕도 끝까지만 받고 주제 2 키트(bd-pick-dungeon-theme2-*)를 받지 않는다(마계 바닥은 옛 주제 바닥으로 물러선다).
    const theme2Blocked = capitalBlocked || grafts.some(graft => graft.targetTile >= BEODEUL_DUNGEON_THEME2_BASE && graft.targetTile < sheet.count);
    const limit = dungeonBlocked ? BEODEUL_DUNGEON_CEILING_BASE : wallBlocked ? BEODEUL_TOWN_WALL_BASE : gapBlocked ? BEODEUL_DUNGEON_GAP_BASE : yardBlocked ? BEODEUL_YARD_BASE
      : capitalBlocked ? BEODEUL_CAPITAL_BASE : theme2Blocked ? BEODEUL_DUNGEON_THEME2_BASE : sheet.count;
    const extended = extendPickedParts(tileset, limit);
    const farm = mergeShippedFarm(tileset, !dungeonBlocked, !wallBlocked, !gapBlocked, !yardBlocked, !capitalBlocked, !theme2Blocked);
    return mergeShippedKits(tileset, !wallBlocked, !gapBlocked, !yardBlocked, !capitalBlocked, !theme2Blocked) || extended || farm || familyFixed || !!moved;
  }
  const fresh = createBeodeulCityBase();
  tileset.count = fresh.count;
  tileset.tilesPerRow = fresh.tilesPerRow;
  tileset.passability = fresh.passability;
  tileset.priority = fresh.priority;
  tileset.terrain = fresh.terrain;
  tileset.tileMeta = fresh.tileMeta;
  tileset.tileGroups = fresh.tileGroups;
  tileset.animationStrips = fresh.animationStrips;
  tileset.structureKits = fresh.structureKits;
  tileset.autotileGroups = fresh.autotileGroups;
  if (!tileset.referenceSourceTilesetId && tileset.referenceDocuments?.length) {
    const shipped = new Map(REFERENCES.map(category => [category.id, category]));
    tileset.referenceDocuments = tileset.referenceDocuments.map(category => shipped.has(category.id) ? structuredClone(shipped.get(category.id)!) : category);
  }
  return true;
}

/** Cell tables from BEODEUL_CITY_BASE_COUNT on are the bundle's: copy them in (and grow the copy to the shipped count). */
function extendPickedParts(tileset: TilesetDef, limit: number = sheet.count): boolean {
  const base = BEODEUL_CITY_BASE_COUNT;
  const shippedPass = data().passability as PassFlag[];
  const shippedMeta = data().tileMeta as TileAiMetadata[];
  const end = Math.min(limit, sheet.count);
  // 막힌 사본(limit < 시트 끝)은 end 뒤 칸(그 사본의 이식 칸)을 그대로 둔다 — 표를 end 까지만 번들 것으로 바꾸고 칸 수는 줄이지 않는다
  const count = Math.max(tileset.count, end);
  const same = tileset.count === count
    && JSON.stringify(tileset.passability.slice(base, end)) === JSON.stringify(shippedPass.slice(base, end))
    && JSON.stringify(tileset.priority.slice(base, end)) === JSON.stringify(data().priority.slice(base, end))
    && JSON.stringify((tileset.tileMeta ?? []).slice(base, end)) === JSON.stringify(shippedMeta.slice(base, end));
  const shippedStrips = data().animationStrips.filter(strip => strip.baseTile >= base && strip.baseTile < end);
  // end 뒤 띠는 그 사본의 이식 칸 것이다(옮긴 꼬리) — 두고, [base, end) 만 번들 것으로 맞춘다
  const ownStrips = (tileset.animationStrips ?? []).filter(strip => strip.baseTile >= base && strip.baseTile < end);
  if (same && JSON.stringify(ownStrips) === JSON.stringify(shippedStrips)) return false;
  tileset.count = count;
  tileset.passability = [...tileset.passability.slice(0, base), ...structuredClone(shippedPass.slice(base, end)), ...tileset.passability.slice(end)];
  tileset.priority = [...tileset.priority.slice(0, base), ...(data().priority.slice(base, end) as ("lower" | "upper")[]), ...tileset.priority.slice(end)];
  tileset.terrain = [...tileset.terrain.slice(0, base), ...data().terrain.slice(base, end), ...tileset.terrain.slice(end)];
  tileset.tileMeta = [...(tileset.tileMeta ?? []).slice(0, base), ...structuredClone(shippedMeta.slice(base, end)), ...(tileset.tileMeta ?? []).slice(end)];
  tileset.animationStrips = [...(tileset.animationStrips ?? []).filter(strip => strip.baseTile < base), ...structuredClone(shippedStrips),
    ...(tileset.animationStrips ?? []).filter(strip => strip.baseTile >= end)];
  return true;
}

/** Shipped kits the copy lacks are added (by id); bundle-owned `bd-pick-*` kits are replaced by the shipped ones. Others stay. */
/**
 * 이야기 기물 꼬리(34,944~, scripts/content/beodeul-objects/bake.py)의 킷 접두사 — 샘·동굴 입구·유적 입구·게시판·쪽지·봉인 제단·널빤지 길 등 16종과
 * 종류별 변형 50종(우물·벤치·이정표 등의 다른 그림, ai.variantOf = 원본 킷 id). 3/4 관문 미통과 — 오너 면제 묶음 fable-oneshot-2026-11-12 ·
 * fable-variety-beodeul-2026-11-12 로 구웠다. 번들 소유라 옛 사본의 같은 id 킷은 번들 것으로 맞춘다.
 */
export const BEODEUL_OBJECTS_KIT_PREFIX = "bd-obj-";
/** 이야기 기물 꼬리의 첫 칸(옛 상수도 꼬리 34,816~34,943 바로 뒤). 한 줄 128칸씩(줄 수는 src/assets/beodeulCitySheet.json 의 count 가 정한다) — 이야기 기물 16종 · 종류별 변형 50종(ai.variantOf) · 새 종류 105종(2026-11-14, 면제 묶음 fable-objects100-beodeul-2026-11-14) · 마을 종류별 기물(2026-11-14, 면제 묶음 fable-objects300-beodeul-2026-11-14, 킷 태그 kind:<종류 id>) 순서로 이어진다. */
export const BEODEUL_OBJECTS_BASE = 34944;
/**
 * 참고 건물 유형 토막(46,464~, scripts/content/beodeul-ref-buildings/bake.py)의 킷 접두사 — 오너의 참고 그림 여섯 장에 서 있는 건물 유형(농장 · 일터 · 읍 · 항구 · 성읍) 44종.
 * 3/4 관문 미통과 — 오너 면제 묶음 fable-refbuildings-beodeul-2026-11-15 로 구웠다. 번들 소유라 옛 사본의 같은 id 킷은 번들 것으로 맞춘다. 이야기 기물 꼬리 뒤라 같은 막힘(theme2)을 따른다.
 */
export const BEODEUL_REF_BUILDING_KIT_PREFIX = "bd-bld-ref-";
/**
 * 실내 토막 `fable_interior`(48,512~52,607 고정 예약, scripts/content/beodeul-interiors/bake.py)의 킷 접두사 — 버들항 집 안의 벽면·바닥·벽 윗면 테두리·가구.
 * 방은 방 짓기 역할표(roomKit builtin beodeul_city, 사양 src/assets/beodeulInteriorSpec.json)로 짓는다. 3/4 관문 미통과 — 오너 면제 묶음 fable-interiors-beodeul-2026-11-15.
 * 번들 소유라 옛 사본의 같은 id 킷은 번들 것으로 맞춘다. 참고 건물 토막 뒤라 같은 막힘(theme2)을 따른다.
 */
export const BEODEUL_INTERIOR_KIT_PREFIX = "bd-in:";
/** v4 생동 기물·장치 및 천년 마법사 여정·괴물 사냥꾼 연대기 세계관 기물 80종(38,272~46,463, 2026-11-30). */
export const BEODEUL_V4_KIT_PREFIX = "bd-v4-";
/** v5 변경 용병과 잿빛 마녀·천년여정·괴물사냥꾼 출입 건물·수목·다리·유적담장·개척길드 50종(44,792~46,463, 2026-12-01). */
export const BEODEUL_V5_KIT_PREFIX = "bd-v5-";
/** v6 천년 여정 서사시 전 장(1~8장: 유성우·수련·북부성채·설산·1~3차 마법시험·황금도시·여신의비석·제도·영혼성소) 완결 에셋 60종(36,188~38,271 및 60,412~60,799, 2026-12-01). */
export const BEODEUL_V6_KIT_PREFIX = "bd-v6-";
/** v7 타일 모듈형 조립 건물 레시피 60종(`bd-v7-mod-*`, 4×5 소형 민가~16×10 대성당·아카데미·성채, 2026-12-01). */
export const BEODEUL_V7_MOD_KIT_PREFIX = "bd-v7-mod-";
/** v7 판타지 실내 가구·장치 멀티프레임 기물 24종(`bd-v7-in-*`, 2026-12-01). */
export const BEODEUL_V7_IN_KIT_PREFIX = "bd-v7-in-";
/** v8 왕도 광장·시장 노점·성곽 공성·야영 캠프(70종) 및 던전 보스 봉인·유물·함정 기믹(40종) Carbon Medium 기물(`bd-v8-*`, 2026-12-03). */
export const BEODEUL_V8_KIT_PREFIX = "bd-v8-";
/** building-gen 조립형 중·대형 건축물 및 2-Layer 모듈러 카탈로그(`bd-bgen-*`, 2026-12-03~12). */
export const BEODEUL_BGEN_KIT_PREFIX = "bd-bgen-";
/** Fable-DNA 버들항 항구·석조·분수대·돌계단·수양버들 선별 기물 18종(`bd-fable-*`, 2026-12-12). */
export const BEODEUL_FABLE_KIT_PREFIX = "bd-fable-";
/** 기존 사본에도 자동 이관하는 모듈러 건축·항구 기물 팔레트 묶음 id 목록. */
export const BEODEUL_MODULAR_GROUP_IDS: readonly string[] = [
  "beodeul:building-gen-landmarks",
  "bd:building-gen-catalog100",
  "bd:classic-rpg-houses",
  "bd:fable-harbor-and-stonework",
];

function mergeShippedKits(tileset: TilesetDef, withWall = true, withGap = true, withYard = true, withCapital = true, withTheme2 = true): boolean {
  const shipped = structuredClone(data().structureKits as unknown as StructureKitDef[]).filter(kit => (withWall || !kit.id.startsWith(BEODEUL_WALL_KIT_PREFIX))
    && (withGap || (!kit.id.startsWith(BEODEUL_DUNGEON_GAP_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_DUNGEON_THEME_KIT_PREFIX)))
    // 주제 2 꼬리를 못 받는 사본(그 자리에 이식 칸, 옮길 프로젝트 없이 부름)은 그 뒤 꼬리(동굴 기물·이야기 기물)의 칸도 없다 — 그 킷도 받지 않는다.
    && (withTheme2 || (!kit.id.startsWith(BEODEUL_DUNGEON_THEME2_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_DUNGEON_CAVE_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_OBJECTS_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_REF_BUILDING_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_INTERIOR_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_V4_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_V5_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_V6_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_V7_MOD_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_V7_IN_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_V8_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_BGEN_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_FABLE_KIT_PREFIX)))
    && (withYard || !kit.id.startsWith(BEODEUL_YARD_KIT_PREFIX)) && (withCapital || !kit.id.startsWith(BEODEUL_CAPITAL_KIT_PREFIX)));
  stampBeodeulKitUse({ structureKits: shipped });
  const shippedById = new Map(shipped.map(kit => [kit.id, kit]));
  const current = tileset.structureKits ?? [];
  let changed = false;
  const kept = current.filter(kit => {
    if (!kit.id.startsWith(BEODEUL_PICK_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_FARM_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_WALL_KIT_PREFIX)
      && !kit.id.startsWith(BEODEUL_DUNGEON_GAP_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_YARD_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_CAPITAL_KIT_PREFIX)
      && !kit.id.startsWith(BEODEUL_OBJECTS_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_REF_BUILDING_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_INTERIOR_KIT_PREFIX)
      && !kit.id.startsWith(BEODEUL_V4_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_V5_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_V6_KIT_PREFIX)
      && !kit.id.startsWith(BEODEUL_V7_MOD_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_V7_IN_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_V8_KIT_PREFIX)
      && !kit.id.startsWith(BEODEUL_BGEN_KIT_PREFIX) && !kit.id.startsWith(BEODEUL_FABLE_KIT_PREFIX)) return true;
    const ship = shippedById.get(kit.id);
    if (!ship) { changed = true; return false; }                       // a pick that was dropped from the bundle
    if (JSON.stringify(ship) !== JSON.stringify(kit)) { changed = true; return false; }
    return true;
  });
  const have = new Set(kept.map(kit => kit.id));
  const missing = shipped.filter(kit => !have.has(kit.id));
  if (!missing.length && !changed) return false;
  tileset.structureKits = [...kept, ...structuredClone(missing)];
  return true;
}

/**
 * 농장·던전 천장 오토타일과 칸 묶음은 번들 소유(같은 id 는 번들 것으로 바꾸고, 없으면 더한다). 칸 그림·표는 extendPickedParts 가 꼬리째 들여온다.
 * 이 단계가 없으면 칸만 생기고 `farmland` 그룹이 없어 기존 프로젝트의 농사 런타임이 단색 흙 폴백을 쓴다.
 */
function mergeShippedFarm(tileset: TilesetDef, withDungeon = true, withWall = true, withGap = true, withYard = true, withCapital = true, withTheme2 = true): boolean {
  let changed = false;
  const groups = [...(tileset.autotileGroups ?? [])];
  for (const shipped of data().autotileGroups as unknown as AutotileGroup[]) {
    if (!BEODEUL_FARM_AUTOTILE_IDS.includes(shipped.id) && !(withDungeon && BEODEUL_DUNGEON_AUTOTILE_IDS.includes(shipped.id))
      && !(withGap && isBeodeulDungeonGapAutotile(shipped.id)) && !(withYard && BEODEUL_YARD_AUTOTILE_IDS.includes(shipped.id))
      && !(withTheme2 && (BEODEUL_THEME2_AUTOTILE_IDS.includes(shipped.id) || BEODEUL_V2_FLOOR_AUTOTILE_IDS.includes(shipped.id) || BEODEUL_V3_TERRAIN_AUTOTILE_IDS.includes(shipped.id) || BEODEUL_V7_TERRAIN_AUTOTILE_IDS.includes(shipped.id)))) continue;
    const i = groups.findIndex(group => group.id === shipped.id);
    if (i < 0) { groups.push(structuredClone(shipped)); changed = true; }
    else if (JSON.stringify(groups[i]) !== JSON.stringify(shipped)) { groups[i] = structuredClone(shipped); changed = true; }
  }
  if (changed) tileset.autotileGroups = groups;
  const tileGroups = [...(tileset.tileGroups ?? [])];
  let groupsChanged = false;
  for (const shipped of data().tileGroups as unknown as TileGroupMetadata[]) {
    if (!shipped.id.startsWith("beodeul:farm") && !(withDungeon && shipped.id === "beodeul:dungeon_ceiling")
      && !(withWall && shipped.id.startsWith("beodeul:town_wall")) && !(withGap && (shipped.id.startsWith("beodeul:dungeon_gap") || shipped.id.startsWith("beodeul:dungeon_theme"))) && !(withYard && shipped.id.startsWith("beodeul:yard"))
      && !(withCapital && shipped.id.startsWith("beodeul:capital")) && !(withTheme2 && (BEODEUL_V2_FLOOR_GROUP_IDS.includes(shipped.id) || BEODEUL_V3_TERRAIN_GROUP_IDS.includes(shipped.id) || BEODEUL_V7_TERRAIN_GROUP_IDS.includes(shipped.id) || BEODEUL_MODULAR_GROUP_IDS.includes(shipped.id)))) continue;
    const i = tileGroups.findIndex(group => group.id === shipped.id);
    if (i < 0) { tileGroups.push(structuredClone(shipped)); groupsChanged = true; }
    else if (JSON.stringify(tileGroups[i]) !== JSON.stringify(shipped)) { tileGroups[i] = structuredClone(shipped); groupsChanged = true; }
  }
  if (groupsChanged) tileset.tileGroups = tileGroups;
  return changed || groupsChanged;
}
