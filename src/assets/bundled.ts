import { MONSTER_KIT_CHIPSET_ASSETS, monsterKitSheet } from "./monsterKitAssets";
import { loadUploadedEventSprites, registerUploadedEventSpriteFrames } from "./uploadedEventSprites";
import { CC0_ICON_ASSETS, resolveCc0IconAssetUrl } from './cc0IconAssets';
import {
  interactivePropFrameName,
  interactivePropFromSpriteId,
  interactivePropSpriteId,
  interactivePropStripUrl,
  type InteractivePropEntry,
} from "@/project/interactiveProps";
import {
  transitVehicleFromSpriteId,
  transitVehicleImageUrl,
  transitVehicleSpriteId,
} from "@/project/transitVehicleSprites";
import { tilesetEventSourceTileset } from "@/project/tilesetEventSprites";
import { registerProjectTilesetKitTextures } from "@/assets/tilesetKitTextures";
import type { TransitVehicleDef } from "@/project/mapTransit";
import { uploadedAssetUrl } from "@/project/persistence/assetAccessors";
import { isFreshBundledTileset } from "@/project/bundledTilesetLazy";
import { hasPendingDefaultTilesets, pendingDefaultTilesetBuilder } from "@/project/defaults/lazyDefaultTilesets";
import { isStoreOwnedEntry } from "@/project/projectClone";
import bundledSheetCounts from "./bundledSheetCounts.json" with { type: "json" };
import beodeulCitySheet from "./beodeulCitySheet.json" with { type: "json" };
import beodeulGroundCatalog from './beodeulGroundCatalog.json' with { type: "json" };
import beodeulForestTrunksCatalog from './beodeulForestTrunks.json' with { type: "json" };
import { tilesetLookSheetCount } from './tilesetLooks';
import { activeTileGrafts } from './tileGrafts';
import { patchGraftedTextureInPlace } from "./tileGraftTexture";
import { houseSetSheetCount } from './houseSets';
import { tilesetStandSheetCount } from './tilesetStands';
import { tilesetWaterSheetCount } from './tilesetWater';
import beodeulWarmTreesCatalog from './beodeulWarmTreesCatalog.json' with { type: "json" };
import beodeulArchitectureCatalog from './beodeulArchitectureCatalog.json' with { type: "json" };
import beodeulFormsCatalog from './beodeulFormsCatalog.json' with { type: "json" };
import beodeulOrganicCatalog from './beodeulOrganicCatalog.json' with { type: "json" };
import beodeulSpiritCatalog from './beodeulSpiritCatalog.json' with { type: "json" };
import beodeulFantasySheet from "./beodeulFantasySheet.json" with { type: "json" };
import joseonBaramSheet from "./joseonBaramSheet.json" with { type: "json" };
import modernCitySheet from "./modernCitySheet.json" with { type: "json" };
import jpCitySheet from "./jpCitySheet.json" with { type: "json" };
import wizardingWorldSheet from "./wizardingWorldSheet.json" with { type: "json" };
import pirateIslesSheet from "./pirateIslesSheet.json" with { type: "json" };
import sengokuEdoSheet from "./sengokuEdoSheet.json" with { type: "json" };
import murimWuxiaSheet from "./murimWuxiaSheet.json" with { type: "json" };
import skyIslandSheet from "./skyIslandSheet.json" with { type: "json" };
import beodeulWavePlacesSheet from "./beodeulWavePlacesSheet.json" with { type: "json" };
import steampunkCitySheet from "./steampunkCitySheet.json" with { type: "json" };
import cyberpunkCitySheet from "./cyberpunkCitySheet.json" with { type: "json" };
import farmValleySheet from "./farmValleySheet.json" with { type: "json" };
import wildFrontierSheet from "./wildFrontierSheet.json" with { type: "json" };
import hunterGateSheet from "./hunterGateSheet.json" with { type: "json" };
import occultZombieSheet from "./occultZombieSheet.json" with { type: "json" };
import modernCampusSheet from "./modernCampusSheet.json" with { type: "json" };
import sfStationSheet from "./sfStationSheet.json" with { type: "json" };
import wastelandRuinsSheet from "./wastelandRuinsSheet.json" with { type: "json" };
import gothicManorSheet from "./gothicManorSheet.json" with { type: "json" };
import prehistoricSheet from "./prehistoricSheet.json" with { type: "json" };
import desertEastSheet from "./desertEastSheet.json" with { type: "json" };
import snowNorthSheet from "./snowNorthSheet.json" with { type: "json" };
import worldmapSelectedSheet from "./worldmapSelectedSheet.json" with { type: "json" };
import atlasBiomeInterior from "./atlasBiomeInteriorSheet.json" with { type: "json" };
import { BEODEUL_OBJECT_IMAGE_ASSETS, beodeulPlaceableObjectForTexture } from "./beodeulPlaceableObjects";
import { withInlineAsset } from "@/assets/inlineAssetStore";
import {
  applyRememberedChipsetBands,
  frameOriginForTexture,
  installLazyTileFrames,
  LAZY_TILE_FRAME_THRESHOLD,
  markChipsetTextureKey,
  rememberedChipsetImage,
  sliceChipsetBandSources,
} from "@/assets/chipsetTextureBands";
import { loadUploadedTilesets, registerUploadedTilesets } from "./uploadedTilesets";
import type Phaser from "phaser";
import { BUILTIN_SPRITE_SLICING, RESOURCE_SLICING } from "@/assets/resourceSlicing";
import {
  CHARSET_FRAME_COUNT,
  CHARSET_FRAME_HEIGHT,
  CHARSET_FRAME_WIDTH,
  CHARSET_SHEET_COLUMNS,
  decodeCharsetFrameIndex,
} from "@/assets/easyrpgRtp";
import {
  applyTransparentColorKeyToCanvas,
  chipsetLoadTextureKey,
  createTransparentColorKeyCanvas,
  isColorKeyedChipsetTextureKey,
  isTransparentColorKeySourceImage,
  rawChipsetTextureKey,
} from "@/assets/chipsetTransparency";
import { CHIPSET_ANIMATION_FPS, CHIPSET_ANIMATION_STRIPS } from "@/project/defaults/chipsetAnimation";
import {
  CASTLE_TILESET_TEXTURE_KEY,
  CASTLE_REFERENCE_TILESET_TEXTURE_KEY,
  LPC_WOODEN_FURNITURE_16_TEXTURE_KEY,
  LPC_WOODEN_FURNITURE_TILESET_TEXTURE_KEY,
} from "@/project/defaults/constants";
import { CHARSET_ASSETS } from "@/assets/charsetCatalog";
import { actor1PoseSheetsForIndex } from "@/assets/actorPosesCharsets";
import { GIANT_BOSS_CHARSET_ASSETS } from "@/assets/giantBossCharsets";
import { GIANT_AIRSHIP_CHARSET_ASSETS } from "@/assets/giantAirshipCharsets";
import { vehicleSheet } from "@/project/vehicles";
import { EASYRPG_PICTURE_ASSETS } from "@/assets/easyrpgRtp";
import { FARMING_CROP_SPRITE_ASSETS } from "@/assets/farmingSprites";
import { generatedMonsterSpriteUrl, isGeneratedMonsterSprite } from "@/assets/generatedMonsterSprites";
import { cropGraphicStages } from "@/project/farmModel";
import { SCARLOXY_CHIPSET_ASSETS } from "@/assets/scarloxyPack";
import { EMERALD_MONSTER_KIT_CHIPSET_ASSETS, emeraldMonsterKitSheet } from "@/assets/emeraldMonsterKitAssets";
import { EMOTE_ASSET_PATH, EMOTE_FRAME_SIZE, EMOTE_KINDS, EMOTE_TEXTURE_KEY } from "@/project/emotes";
import { ACTION_DEFAULT_RIG_TEXTURE_KEYS } from "@/battle/action/weaponArchetypes";
import { PLACEABLE_OVERLAY_IMAGE_ASSETS, PLACEABLE_OVERLAY_TEXTURE_KEYS, PLACEABLE_TREE_FRAME, PLACEABLE_TREE_TEXTURE_KEY } from "@/player/placeableOverlayGraphics";
import type { GameMap, Project, TilesetDef } from "@/project/types";
import { bundledChipsetTileSize, bundledChipsetTilesPerRow } from "./bundledChipsetGeometry";
/** 이식·룩 베이크 텍스처를 지웠다는 씬 이벤트. 그 텍스처를 쓰던 타일 객체를 가진 씬은 곧바로 다시 지어야 한다. */
export const BAKED_TILE_TEXTURES_REMOVED_EVENT = "oprn:baked-tile-textures-removed";

export { bundledChipsetTileSize, bundledChipsetTilesPerRow } from "./bundledChipsetGeometry";
export { isColorKeyedChipsetTextureKey } from "@/assets/chipsetTransparency";

export const TEX_TILESET = "tex_tiles_default";
export const TEX_DIALOGUE_FRAME = "tex_dialogue_frame";

/** [LPC] Wooden Furniture texture key — re-exported for defaults/webExport wiring. */
export { LPC_WOODEN_FURNITURE_16_TEXTURE_KEY, LPC_WOODEN_FURNITURE_TILESET_TEXTURE_KEY } from "@/project/defaults/constants";

export type BundledImageAsset = {
  readonly textureKey: string;
  readonly path: string;
  readonly name: string;
};

export const TILE_SIZE = RESOURCE_SLICING.chipset.cellWidth;
export const TILES_PER_ROW = RESOURCE_SLICING.chipset.columns;
export const TILE_FRAME_COUNT = RESOURCE_SLICING.chipset.count;

/**
 * Slates 32×32px orthogonal tileset (Ivan Voirol, CC-BY 4.0) — 1792×704 = 56열×22행 = 1232칸.
 * 상단 32px 제목 띠는 잘라낸 본문만 번들한다. 출처·라이선스는 `public/assets/ATTRIBUTION.md`.
 */
export const SLATES_32_TEXTURE_KEY = "tex_slates_32";
export const SLATES_32_TILE_SIZE = 32;
export const SLATES_32_TILES_PER_ROW = 56;
const TILE_QUARTER_SIZE = TILE_SIZE / 2;
const TILE_QUARTERS = [
  { name: "nw", dx: 0, dy: 0 },
  { name: "ne", dx: TILE_QUARTER_SIZE, dy: 0 },
  { name: "sw", dx: 0, dy: TILE_QUARTER_SIZE },
  { name: "se", dx: TILE_QUARTER_SIZE, dy: TILE_QUARTER_SIZE },
] as const;

export const SPRITE_FRAMES = BUILTIN_SPRITE_SLICING.count;
export const SPRITE_COLS = BUILTIN_SPRITE_SLICING.columns;
export const SPRITE_ROWS = BUILTIN_SPRITE_SLICING.rows;
export const SPRITE_FRAME_WIDTH = BUILTIN_SPRITE_SLICING.cellWidth;
export const SPRITE_FRAME_HEIGHT = BUILTIN_SPRITE_SLICING.cellHeight;
export { CHARSET_FRAME_HEIGHT, CHARSET_FRAME_WIDTH } from "@/assets/easyrpgRtp";

// 2026-10-07 저작권 정리: 예전 기본 시트(EasyRPG Exterior)를 지웠다. 기본 텍스처 키(tex_tiles_default)는 부팅·옛 맵 호환에
// 필요해 같은 크기의 빈(투명) 시트로 남긴다 — 이 키로 그린 옛 맵은 빈 칸으로 보인다.
export const ASSET_TILESET = "assets/blank-chipset.png";
const ASSET_DIALOGUE_FRAME = "assets/dialogue-frame.png";

// 표시명 규약 (2026-08-21 출처 정리) —
// `name` 은 자료 보관함·타일셋 선택 드롭다운에 **사용자에게 그대로 보인다.** 예전 이름은
// "RM2K3 Original ChipSet" / "EasyRPG RTP … ChipSet" 이었는데 둘 다 문제였다:
//   · "RM2K3 Original" 은 **거짓이면서 위험한 이름**이었다. public/assets/ATTRIBUTION.md
//     기준 이 파일의 실제 출처는 EasyRPG RTP 의 `ChipSet/Exterior.png`(JasonPerry, CC0)
//     이고 Enterbrain 의 독점 RTP 가 아니다. 그런데 이름이 "원본"을 주장해, 파일 목록을
//     훑는 사람이 침해로 오해할 소지가 있었다. 파일명도 easyrpg-chipset-exterior.png 로 옮겼다.
//   · "RTP" 는 Enterbrain 의 용어다. EasyRPG 는 그 **대체본**이므로 굳이 쓸 이유가 없다.
// 이제 이름은 한국어 용도 + 출처 + 라이선스를 말한다. 라이선스 근거는 ATTRIBUTION.md.
const CORE_BUNDLED_IMAGE_ASSETS = [
  { textureKey: TEX_TILESET, path: ASSET_TILESET, name: "기본 빈 칩셋 (예전 EasyRPG 바깥 시트는 삭제)" },
  { textureKey: TEX_DIALOGUE_FRAME, path: ASSET_DIALOGUE_FRAME, name: "기본 대사창 테두리" },
] as const satisfies readonly BundledImageAsset[];

export const FOREST_FANTASY_TOWN_TEXTURE_KEY = "tex_forest_harmony_fantasy_town";

/** The reference composite is loaded only by projects that explicitly use its board tileset. */
// 참고·이식 시트(숲마을 부품·던전 재칠 등)는 저작권 정리(2026-10-07)로 전부 지웠다. 자리만 남긴다.
// 버들항 겉모습 그림판(2026-11-12) — 타일셋이 아니라 «게임마다 고른 겉모습» 이 겹쳐 그리는 그림만 든 시트다(assets/tilesetLooks.ts,
// 굽기 scripts/content/beodeul-looks/bake.py). 겉모습을 고른 프로젝트만 싣는다(tileset.look.textureKey 문자열로 찾는다).
export const BUNDLED_REFERENCE_CHIPSET_ASSETS: readonly BundledImageAsset[] = [
  ...BEODEUL_OBJECT_IMAGE_ASSETS,
  {textureKey:"tex_beodeul_looks",path:"assets/beodeul-looks/chipset.png",name:"버들항 · 게임마다 다른 겉모습(바닥·길·광장 재질, 나무 수종)"},
  // 버들항 집 벌 그림판(2026-11-13) — 집 벌을 고른 게임의 집 칸이 이식 원본으로 가리킨다(assets/houseSets.ts, 굽기 scripts/content/beodeul-houses/bake.py).
  {textureKey:"tex_beodeul_houses",path:"assets/beodeul-houses/chipset.png",name:"버들항 · 게임마다 다른 집 벌"},
  // 버들항 숲 그림판(2026-11-13) — 숲 구성(섞인 수종 나무·다시 지은 숲 수관)이 겹쳐 그리고, 숲 바닥·풀밭 얼룩 덧그림 칸이 이식 원본으로 가리킨다
  // (assets/tilesetStands.ts, 굽기 scripts/content/beodeul-looks/bake_stands.py). 고른 프로젝트만 싣는다(tileset.look.standKey 문자열로 찾는다).
  {textureKey:"tex_beodeul_stands",path:"assets/beodeul-stands/chipset.png",name:"버들항 · 게임마다 다른 숲(섞인 수종·숲 수관·숲 바닥·풀밭 얼룩)"},
  // 버들항 물 그림판(2026-11-14) — 물가 둑·깊은 물 띠·폭포 덧그림 칸이 이식 원본으로 가리키고, 물빛을 고른 게임의 물 칸이 겹쳐 그린다
  // (assets/tilesetWater.ts, 굽기 scripts/content/beodeul-water/bake.py). 쓰는 프로젝트만 싣는다(이식 원본 이름·tileset.look.waterKey 문자열로 찾는다).
  {textureKey:"tex_beodeul_water",path:"assets/beodeul-water/chipset.png",name:"버들항 · 물가 둑·깊은 물·폭포와 게임마다 다른 물빛"},
  // 버들항 12종 물 색깔 팔레트(2026-12-01) — Carbon(gemini-4-carbon) 8프레임 심리스 물결 시트(12종×8프레임=96칸).
  // 굽기 scripts/content/beodeul-water/bake_palettes.py, 메타 src/assets/beodeulWaterPalettes.json. 쓰는 프로젝트만 싣는다.
  {textureKey:"tex_beodeul_water_palettes",path:"assets/beodeul-water-palettes/chipset.png",name:"버들항 · 12종 자연·분위기 물 색깔 팔레트 (8프레임 물결, Carbon 도트)"},
  // 버들항 나무·덤불 2톤 솔리드 그림자(2026-12-02) — 집·모닥불과 동일한 슬레이트-네이비 톤(RGB 22,26,38 · 알파 142/74) 5종 크기 프리셋(32칸).
  // 굽기 scripts/content/beodeul-water/bake_tree_shadows.py, 메타 src/assets/beodeulTreeShadows.json. 쓰는 프로젝트만 싣는다.
  {textureKey:"tex_beodeul_tree_shadows",path:"assets/beodeul-tree-shadows/chipset.png",name:"버들항 · 나무·덤불 2톤 솔리드 그림자"},
  // 버들항 정령 숲 기물(2026-11-16) — 깎아지른 지형의 정령 숲 갈래가 beodeul_city 에 이식할 때 이식 원본으로 가리킨다
  // (project/defaults/beodeulSpirit.ts, 굽기 scripts/content/sheer-terrain/bake_spirit.py). 이식한 프로젝트만 싣는다.
  {textureKey:"tex_beodeul_spirit",path:"assets/beodeul-spirit/chipset.png",name:"버들항 · 정령 숲 기물(큰 활엽수·고목·정령 버섯·꽃)"},
  // 버들항 판타지 대서사 기물(2026-12-01) — 6대 판타지 서브장르 멀티프레임 기물 66종(bd-v7-kit-*). beodeul_city 가 이식 원본으로 가리킨다
  // (project/defaults/beodeulFantasy.ts, 굽기 scripts/content/ogv2-beodeul-v7/bake_beodeul_v7.py).
  {textureKey:"tex_beodeul_fantasy",path:"assets/beodeul-fantasy/chipset.png",name:"버들항 · 판타지 대서사 세계관 기물 66종 (Carbon 도트)"},
];

export const BUNDLED_EASYRPG_CHIPSET_ASSETS = [
  {textureKey:'tex_beodeul_warm_trees',path:'assets/beodeul-warm-trees/chipset.png',name:'버들항 · 따뜻한 황록 나무·숲'},
  {textureKey:"tex_beodeul_door",path:"assets/beodeul-door/door-states.png",name:"버들항 · 문 열림 손 도트 시안"},
  {textureKey:"tex_beodeul_ground",path:"assets/beodeul-ground/chipset.png",name:"버들항 · 기초·밑동·잔디 꾸미기"},
  // 숲 composer 활엽수 줄기 T3(2026-10-24 사용자 선택). 재생성 scripts/content/fallen-forest-trunks/bake.py, 정의 project/defaults/beodeulForestTrunks.ts.
  {textureKey:"tex_beodeul_forest_trunks",path:"assets/beodeul-forest-trunks/chipset.png",name:"버들항 · 숲 나무 줄기(나무껍질 대비)"},
  // 버들항 자연 덧그림(2026-10-11) — 그림자·자연 물가·풀밭 가장자리 2층 덧그림. 재생성 scripts/content/build-beodeul-nature.py, 정의 project/defaults/beodeulNature.ts.
  {textureKey:"tex_beodeul_nature",path:"assets/beodeul-nature/chipset.png",name:"버들항 · 자연 덧그림(그림자·물가·풀밭 가장자리)"},
  {textureKey:'tex_beodeul_architecture',path:'assets/beodeul-architecture/chipset.png',name:'버들항 · 원본 보존 민가·성당'},
  {textureKey:'tex_beodeul_forms',path:'assets/beodeul-forms/chipset.png',name:'버들항 · 건물 구조 여섯 계열'},
  {textureKey:'tex_beodeul_reviewed',path:'assets/beodeul-reviewed/chipset.png',name:'버들항 · 사람이 허용한 건물'},
  {textureKey:'tex_beodeul_massing',path:'assets/beodeul-massing/chipset.png',name:'버들항 · 중세 건물(덩어리 모형)'},
  // 버들항 자연 기물(2026-10-24) — 바위·덤불·통나무·버섯·들꽃·고사리·고목. 굽기 scripts/content/beodeul-organic/bake.py(object-gate 출구), 정의 project/defaults/beodeulOrganic.ts
  {textureKey:'tex_beodeul_organic',path:'assets/beodeul-organic/chipset.png',name:'버들항 · 자연 기물(바위·덤불·통나무·버섯·들꽃)'},
  // 버들항 v6(2026-09-28) — 로마풍 항구 도시 손 도트 렌더를 16px 칸으로 자른 시트(칸마다 땅/윗부분, 움직임 animationStrips).
  // 재생성: scripts/content/build-beodeul-city.py, 정의는 project/defaults/beodeulCity.ts, openwiki/beodeul-city.md.
  {textureKey:"tex_beodeul_city",path:"assets/beodeul-city/beodeul-city-chipset.png",name:"버들항 v6 · 로마풍 항구 도시 (손 도트)"},
  // 조선 · 바람의나라풍(2026-10-02) — 손 도트 조각(집·나무·담·성문·궁궐) + 오토타일(흙길·마당·강·논) 한 장. 마을 20호·국내성 맵이 같은 시트를 쓴다.
  // 재생성: scripts/content/build-joseon-tileset.py (입력만 바꿔 같은 명령), 정의는 project/defaults/joseonBaram.ts, openwiki/joseon-baram.md.
  {textureKey:"tex_joseon_baram",path:"assets/joseon-baram/joseon-baram-chipset.png",name:"조선 · 바람의나라풍 (손 도트)"},
  // 현대 도시 · 도쿄풍(2026-10) — modern-chipset 하네스가 합성한 도시(건물·도로·소품·차량)를 16px 칸으로 자른 시트. 칸 번호는 덧붙이기 전용.
  // 재생성: src/harnesses/modern-chipset/bake_tileset.py, 정의는 project/defaults/modernCity.ts, openwiki/modern-city.md.
  {textureKey:"tex_modern_city",path:"assets/modern-city/modern-city-chipset.png",name:"현대 도시 · 도쿄풍 (도트)"},
  // 일본 도시(2026-10) — modern3 팔레트 손 도트 상가·주택·역·신사를 48열 16px 칸으로 구운 시트. modern_city 와 별개 번들이다. 칸 번호는 덧붙이기 전용(자리 키 핀).
  // 재생성: scripts/content/jp-city/bake_jp.py, 정의는 project/defaults/jpCity.ts, openwiki/jp-city.md.
  {textureKey:"tex_jp_city",path:"assets/jp-city/jp-city-chipset.png",name:"일본 도시 · 상가·주택·역·신사 (도트)"},
  // 마법 학교 · 해리포터풍(2026-10) — HP 테마 42색 손 도트(성채 벽·12개 공간 기물·자연·탈것·생물·효과 움직임)를 48열 16px 칸으로 구운 시트. 칸 번호는 덧붙이기 전용(자리 키 핀).
  // 재생성: scripts/content/wizarding/bake_wz.py (검수 통과 조각만), 정의는 project/defaults/wizardingWorld.ts, openwiki/wizarding-world.md.
  {textureKey:"tex_wizarding_world",path:"assets/wizarding-world/wizarding-world-chipset.png",name:"마법 학교 · 해리포터풍 (손 도트)"},
  // 열대 군도·해적 항구(2026-10-14) — 잠긴 팔레트 코드 손 도트(해안 덩이 오토타일·야자·항구 건물·요새·배·실내 가구)를 48열 16px 칸으로 구운 시트. 칸 번호는 덧붙이기 전용(자리 키 핀).
  // 재생성: scripts/content/pirate-isles/pi_bake.py (object-gate 통과 조각만) → pi_refs.py, 정의는 project/defaults/pirateIsles.ts, openwiki/pirate-isles.md.
  {textureKey:"tex_pirate_isles",path:"assets/pirate-isles/pirate-isles-chipset.png",name:"열대 군도·해적 항구 (손 도트)"},
  // 전국·에도 일본(2026-10) — 잠긴 sengoku 팔레트 손 도트 야외(마치야·가게·여관·무가 저택·천수각·신사·절·농가·다리·논·해자·소품)와 실내(다다미·장지·후스마·이로리·다실·알현실)를 48열 16px 칸으로 구운 시트. 칸 번호는 덧붙이기 전용(자리 키 핀).
  // 재생성: scripts/content/sengoku-edo/bake_se.py (object-gate 통과 조각만), 정의는 project/defaults/sengokuEdo.ts, openwiki/sengoku-edo.md.
  {textureKey:"tex_sengoku_edo",path:"assets/sengoku-edo/sengoku-edo-chipset.png",name:"전국·에도 일본 (손 도트)"},
  // 무림 강호 · 중원 협객 (2026-11) — 잠긴 fable-city 팔레트 Carbon Medium 1-pass 야외(문파 전각·객잔·표국·무관·사합원·마교·산문·죽림)와 실내를 48열 16px 칸으로 구운 시트.
  // 재생성: scripts/content/murim-wuxia/bake_mu.py, 정의는 project/defaults/murimWuxia.ts.
  {textureKey:"tex_murim_wuxia",path:"assets/murim-wuxia/murim-wuxia-chipset.png",name:"무림 강호 · 중원 협객 (Carbon 도트)"},
  // 하늘섬(2026-10) — 하늘섬 전용 팔레트 손 도트(풀·구름 섬 가장자리와 밑면 바위·구름 바닥·밧줄/돌다리·잔교·폭포·건물·섬 소품·비공정·실내 방 넷)를 48열 16px 칸으로 구운 시트. 칸 번호는 덧붙이기 전용(자리 키 핀).
  // 재생성: scripts/content/sky-island/bake_si.py (object-gate 통과 조각만), 정의는 project/defaults/skyIsland.ts, openwiki/sky-island.md.
  {textureKey:"tex_sky_island",path:"assets/sky-island/sky-island-chipset.png",name:"하늘섬 (손 도트)"},
  // 재생성: tiledata/beodeul-variants/_revive/bake.py — 버들항 웨이브 장소 넷의 원본 그림 칸(2026-10-29 되살림), 정의 project/defaults/beodeulWavePlaces.ts.
  {textureKey:"tex_beodeul_wave_places",path:"assets/beodeul-wave-places/beodeul-wave-places-chipset.png",name:"버들항 웨이브 장소 (원본 그림 칸)"},
  // 스팀펑크 도시(2026-10) — 자체 잠금 팔레트 손 도트 야외(공장·보일러실·시계탑·연립·가게·배관 도랑·선로·증기 열차·기중기·급수탑·비행선 정박장·운하)와
  // 실내(공방·보일러실·기관실·연구실·여관·선술집)를 48열 16px 칸으로 구운 시트. 칸 번호는 덧붙이기 전용(자리 키 핀).
  // 재생성: scripts/content/steampunk-city/bake_sp.py (object-gate 통과 조각만), 정의는 project/defaults/steampunkCity.ts, openwiki/steampunk-city.md.
  {textureKey:"tex_steampunk_city",path:"assets/steampunk-city/steampunk-city-chipset.png",name:"스팀펑크 도시 · 빅토리아 증기·비공정 (Carbon 도트)"},
  // 사이버펑크 네온 시티(2026-11) — 잠긴 fable-city 팔레트 Carbon Medium 야외(42종 3/4 네온 빌딩·야시장·구룡 뒷골목·메가코프 광장·운하·차량)와 실내(리퍼닥·네온 클럽·넷러너 아지트·캡슐 햅·라멘 바)를 48열 16px 칸으로 구운 독립 시트.
  // 재생성: scripts/content/ogv2-cyberpunk-v1/bake_cp_v1.py, 정의는 project/defaults/cyberpunkCity.ts.
  {textureKey:"tex_cyberpunk_city",path:"assets/cyberpunk-city/cyberpunk-city-chipset.png",name:"사이버펑크 네온 시티 · 메가코프 & 뒷골목 (Carbon 도트)"},
  {textureKey:"tex_farm_valley",path:"assets/farm-valley/farm-valley-chipset.png",name:"농장·목장 힐링 라이프 (Carbon 도트)"},
  {textureKey:"tex_wild_frontier",path:"assets/wild-frontier/wild-frontier-chipset.png",name:"야생의 대지 · 오픈월드 판타지 (Carbon 도트)"},
  {textureKey:"tex_hunter_gate",path:"assets/hunter-gate/hunter-gate-chipset.png",name:"헌터·현대 던전 게이트 (Carbon 도트)"},
  {textureKey:"tex_occult_zombie",path:"assets/occult-zombie/occult-zombie-chipset.png",name:"K-오컬트 퇴마 & 도심 격리 (Carbon 도트)"},
  // 현대 학교·캠퍼스(2026-10) — modern3 팔레트 손 도트 야외(교문·담·교사 15종·운동장·교정 소품·바닥·도로)와 실내(교실·복도·도서관·보건실·급식실·기숙사 가구·바닥·벽면)를 48열 16px 칸으로 구운 시트. 칸 번호는 덧붙이기 전용(자리 키 핀).
  // 재생성: scripts/content/modern-campus/bake_mc.py (object-gate 통과 조각만), 정의는 project/defaults/modernCampus.ts, openwiki/modern-campus.md.
  {textureKey:"tex_modern_campus",path:"assets/modern-campus/modern-campus-chipset.png",name:"현대 학교·캠퍼스 (손 도트)"},
  // SF 정거장·네온 거리(2026-10-14) — 잠긴 팔레트 손 도트(정거장 실내·달 기지 야외·사이버 네온 거리)를 48열 16px 칸으로 구운 시트. 칸 번호는 덧붙이기 전용(자리 키 핀).
  // 재생성: scripts/content/sf-station/sf_bake.py (object-gate 통과 조각만) → sf_refs.py, 정의는 project/defaults/sfStation.ts, openwiki/sf-station.md.
  {textureKey:"tex_sf_station",path:"assets/sf-station/sf-station-chipset.png",name:"SF 정거장·네온 거리 (손 도트)"},
  // 폐허·황무지(2026-10-22) — modern_city 팔레트에 잠긴 손 도트(갈라진 아스팔트·잔해·무너진 건물·고철 판잣집·바리케이드·녹슨 차·급수탑·모닥불·장터)를 48열 16px 칸으로 구운 시트.
  // 칸 번호는 덧붙이기 전용(자리 키 핀). 재생성: scripts/content/wasteland-ruins/wl_bake.py (object-gate 출구 통과 조각만), 정의는 project/defaults/wastelandRuins.ts, openwiki/wasteland-ruins.md.
  {textureKey:"tex_wasteland_ruins",path:"assets/wasteland-ruins/wasteland-ruins-chipset.png",name:"폐허·황무지 (손 도트)"},
  // 고딕 저택·묘지 · 호러(2026-10) — 잠긴 고딕 팔레트 손 도트(저택·예배당·묘지·미술관 건물, 묘비·고사목·철책, 실내 벽 셋·바닥·가구·전시실)를 48열 16px 칸으로 구운 시트.
  // 3/4 관문(object-gate) 영수증이 현재 그림 해시에 PASS 인 조각만 굽는다. 칸 번호는 덧붙이기 전용(자리 키 핀).
  // 재생성: scripts/content/gothic-manor/bake_gm.py, 정의는 project/defaults/gothicManor.ts, openwiki/gothic-manor.md.
  {textureKey:"tex_gothic_manor",path:"assets/gothic-manor/gothic-manor-chipset.png",name:"고딕 저택·묘지 · 호러 (손 도트)"},
  // 선사 시대 원시 세계(2026-10) — 자체 잠금 팔레트 손 도트 야외(움집·가죽 천막·매머드 뼈 집·족장 긴 집·동굴 입구·모닥불·선돌·토템·고사리·소철·화산·용암·타르·공룡 화석·밧줄 다리,
  // 꼭짓점 가장자리 바닥 9쌍)와 실내(동굴 거처·벽화 회랑·족장 집·무당 천막)를 48열 16px 칸으로 구운 시트. 칸 번호는 덧붙이기 전용(자리 키 핀).
  // 재생성: scripts/content/prehistoric/bake_ph.py (object-gate 통과 조각만), 정의는 project/defaults/prehistoric.ts, openwiki/prehistoric.md.
  {textureKey:"tex_prehistoric",path:"assets/prehistoric/prehistoric-chipset.png",name:"선사 시대 원시 세계 (손 도트)"},
  // 사막·동양풍(2026-10) — 실크로드·아라비아·이집트 사막 도시(평지붕 흙집·돔·바자르·첨탑·궁전·성벽·피라미드·오아시스·천막·폐허·사구 모서리 왕 타일)와 실내 여섯을 48열 16px 칸으로 구운 시트. 칸 번호는 덧붙이기 전용(자리 키 핀).
  // 재생성: scripts/content/desert-east/bake_de.py (object-gate 통과 조각만), 정의는 project/defaults/desertEast.ts, openwiki/desert-east.md.
  {textureKey:"tex_desert_east",path:"assets/desert-east/desert-east-chipset.png",name:"사막·동양풍 (손 도트)"},
  // 북방 설원(2026-10-14) — 자체 잠금 팔레트(차가운 파랑·흰색 + 따뜻한 창불) 손 도트 야외(통나무 오두막·긴 집·회관·통널 교회·사우나·훈제막·낚시 오두막·얼음집·방앗간·망루·목책 문루·얼음 동굴 입구·얼어붙은 폭포,
  // 썰매·장작·건조대·화로·노점·오로라 깃발, 눈·얼음·툰드라·서리 풀·진창·열린 물 오토타일 6)와 실내(오두막·회관·선술집·사우나·얼음 동굴)를 48열 16px 칸으로 구운 시트. 칸 번호는 덧붙이기 전용(자리 키 핀).
  // 재생성: scripts/content/snow-north/bake_sn.py (object-gate 통과 조각만) → bake_refs_sn.py, 정의는 project/defaults/snowNorth.ts, openwiki/snow-north.md.
  {textureKey:"tex_snow_north",path:"assets/snow-north/snow-north-chipset.png",name:"북방 설원 (손 도트)"},
  {textureKey:"tex_worldmap_selected",path:"assets/worldmap-icons/worldmap-selected.png",name:"월드맵 · 사람 선택 아이콘"},
  {textureKey:"tex_worldmap_authoring",path:"assets/worldmap-icons/worldmap-authoring.png",name:"월드맵 · 연결 지형 붓"},
  // 생성 칩셋(oprn-atlas) 공용 실내 — 손 도트 실내 v5 전용 시트(tiledata/hand-interior/v5, 가구·바닥·벽·천장·자동 타일·예제 26맵).
  // 그림·정의는 scripts/content/hand-interior/build_tileset.py, 정의 모듈은 project/defaults/atlasBiomeInterior.ts.
  {textureKey:"tex_atlas_biome_interior",path:"assets/atlas-interior/interior-chipset.png",name:"실내 · 손 도트 v5 (아틀라스)"},
  // 탈것·장면 조각(배·비공정·마차·축제·처형대·하늘) — EasyRPG 배 시트(CC0) 결로 찍은 손 도트. 정의는 project/defaults/atlasVehicles.ts,
  // 재생성: scripts/content/atlas-scenes/build_vehicles.py + register-vehicles.mjs. 출처 assets/atlas-scenes/CREDITS.txt.
  { textureKey: "tex_oprn_atlas_vehicles", path: "assets/atlas-scenes/vehicles.png", name: "탈것·장면 조각 · 배·비공정·마차·축제 (EasyRPG 배 시트 CC0 + 손 도트)" },
  ...SCARLOXY_CHIPSET_ASSETS,
  ...MONSTER_KIT_CHIPSET_ASSETS,
  ...EMERALD_MONSTER_KIT_CHIPSET_ASSETS,
  { textureKey: "tex_atlas_cartography", path: "assets/atlas-cartography/chipset.png", name: "지도 지형 · 새 손 도트 32px" },
] as const satisfies readonly BundledImageAsset[];

/** 번들 칩셋의 칸 수. 480칸 규격이 아닌 확장 시트(Tibo 실내 확장·합본 마을+레트로 월드맵)만 여기서 갈라진다. */
export function bundledChipsetFrameCount(key: string): number {
  const object = beodeulPlaceableObjectForTexture(key);
  if (object) return object.widthTiles * object.heightTiles;
  if (key === "tex_atlas_cartography") return 136;
  if (key === 'tex_beodeul_warm_trees') return beodeulWarmTreesCatalog.count;
  if (key === "tex_beodeul_door") return 16;
  if (key === "tex_beodeul_ground") return beodeulGroundCatalog.count;
  if (key === "tex_beodeul_forest_trunks") return beodeulForestTrunksCatalog.count;
  if (key === "tex_beodeul_nature") return bundledSheetCounts.tex_beodeul_nature.count;
  if (tilesetLookSheetCount(key) !== undefined) return tilesetLookSheetCount(key)!;
  if (houseSetSheetCount(key) !== undefined) return houseSetSheetCount(key)!;
  if (tilesetStandSheetCount(key) !== undefined) return tilesetStandSheetCount(key)!;
  if (tilesetWaterSheetCount(key) !== undefined) return tilesetWaterSheetCount(key)!;
  if (key === "tex_beodeul_water_palettes") return 96;
  if (key === "tex_beodeul_tree_shadows") return 32;
  if (key === 'tex_beodeul_architecture') return beodeulArchitectureCatalog.count;
  if (key === 'tex_beodeul_forms') return beodeulFormsCatalog.count;
  if (key === 'tex_beodeul_reviewed') return bundledSheetCounts.tex_beodeul_reviewed.count;
  if (key === 'tex_beodeul_massing') return bundledSheetCounts.tex_beodeul_massing.count;
  if (key === 'tex_beodeul_organic') return beodeulOrganicCatalog.count;
  if (key === 'tex_beodeul_spirit') return beodeulSpiritCatalog.count;
  if (key === "tex_beodeul_fantasy") return beodeulFantasySheet.count;
  if (key === "tex_oprn_atlas_vehicles") return bundledSheetCounts.tex_oprn_atlas_vehicles.count;
  if (key === "tex_beodeul_city") return beodeulCitySheet.count;
  if (key === "tex_joseon_baram") return joseonBaramSheet.count;
  if (key === "tex_modern_city") return modernCitySheet.count;
  if (key === "tex_jp_city") return jpCitySheet.count;
  if (key === "tex_wizarding_world") return wizardingWorldSheet.count;
  if (key === "tex_pirate_isles") return pirateIslesSheet.count;
  if (key === "tex_sengoku_edo") return sengokuEdoSheet.count;
  if (key === "tex_murim_wuxia") return murimWuxiaSheet.count;
  if (key === "tex_sky_island") return skyIslandSheet.count;
  if (key === "tex_beodeul_wave_places") return beodeulWavePlacesSheet.count;
  if (key === "tex_steampunk_city") return steampunkCitySheet.count;
  if (key === "tex_cyberpunk_city") return cyberpunkCitySheet.count;
  if (key === "tex_farm_valley") return farmValleySheet.count;
  if (key === "tex_wild_frontier") return wildFrontierSheet.count;
  if (key === "tex_hunter_gate") return hunterGateSheet.count;
  if (key === "tex_occult_zombie") return occultZombieSheet.count;
  if (key === "tex_modern_campus") return modernCampusSheet.count;
  if (key === "tex_sf_station") return sfStationSheet.count;
  if (key === "tex_wasteland_ruins") return wastelandRuinsSheet.count;
  if (key === "tex_gothic_manor") return gothicManorSheet.count;
  if (key === "tex_prehistoric") return prehistoricSheet.count;
  if (key === "tex_desert_east") return desertEastSheet.count;
  if (key === "tex_snow_north") return snowNorthSheet.count;
  const monsterKit = monsterKitSheet(key) ?? emeraldMonsterKitSheet(key);
  if (monsterKit) return monsterKit.count;
  if (key === "tex_worldmap_selected") return worldmapSelectedSheet.count;
  if (key === "tex_worldmap_authoring") return bundledSheetCounts.tex_worldmap_authoring.count;
  if (key === "tex_atlas_biome_interior") return atlasBiomeInterior.count;
  return TILE_FRAME_COUNT;
}

/** 번들 칩셋 시트의 세로 픽셀 — 자료 보관함 프로필(imageHeight)이 실제 파일과 맞게 한다. */
export function bundledChipsetSheetHeight(key: string): number {
  return Math.ceil(bundledChipsetFrameCount(key) / bundledChipsetTilesPerRow(key)) * bundledChipsetTileSize(key);
}

export function bundledEasyRpgTilesetId(textureKey: string): string {
  return textureKey.startsWith("tex_") ? textureKey.slice(4) : textureKey;
}

export const BUNDLED_EASYRPG_CHARSET_ASSETS =
  CHARSET_ASSETS satisfies readonly BundledImageAsset[];

const EXTRA_BUNDLED_IMAGE_ASSETS = [
  ...BUNDLED_EASYRPG_CHIPSET_ASSETS,
  ...BUNDLED_REFERENCE_CHIPSET_ASSETS,
  ...BUNDLED_EASYRPG_CHARSET_ASSETS,
  ...GIANT_BOSS_CHARSET_ASSETS,
  ...GIANT_AIRSHIP_CHARSET_ASSETS,
  ...PLACEABLE_OVERLAY_IMAGE_ASSETS,
] as const satisfies readonly BundledImageAsset[];

export const BUNDLED_IMAGE_ASSETS = [
  ...CORE_BUNDLED_IMAGE_ASSETS,
  ...EXTRA_BUNDLED_IMAGE_ASSETS,
] as const satisfies readonly BundledImageAsset[];

export function findBundledImageAsset(textureKey: string): BundledImageAsset | undefined {
  return BUNDLED_IMAGE_ASSETS.find((asset) => asset.textureKey === textureKey);
}

const RAW_CHARSET_TEXTURE_SUFFIX = "__raw";
export function loadBundledAssets(scene: { readonly load: Pick<Phaser.Loader.LoaderPlugin, "image" | "on"> }, project?: Project, options: { readonly onlyMapTilesets?: boolean } = {}): void {
  const usedTextures = project ? projectBundledTextureKeys(project, { skipActorPoses: options.onlyMapTilesets }) : null;
  loadUploadedTilesets(scene, project, options);
  loadUploadedEventSprites(scene, project, project ? collectPlayReferencedStrings(project) : undefined);
  markChipsetTextureKey(TEX_TILESET, bundledChipsetTileSize(TEX_TILESET));
  scene.load.image(TEX_TILESET, withInlineAsset(ASSET_TILESET));
  for (const asset of BUNDLED_EASYRPG_CHIPSET_ASSETS) {
    if (usedTextures && !usedTextures.has(asset.textureKey)) continue;
    const loadKey = chipsetLoadTextureKey(asset.textureKey);
    markChipsetTextureKey(loadKey, bundledChipsetTileSize(asset.textureKey));
    scene.load.image(loadKey, withInlineAsset(asset.path));
  }
  for (const asset of BUNDLED_REFERENCE_CHIPSET_ASSETS) {
    if (usedTextures && !usedTextures.has(asset.textureKey)) continue;
    const loadKey = chipsetLoadTextureKey(asset.textureKey);
    markChipsetTextureKey(loadKey, bundledChipsetTileSize(asset.textureKey));
    scene.load.image(loadKey, withInlineAsset(asset.path));
  }
  for (const asset of BUNDLED_EASYRPG_CHARSET_ASSETS) {
    if (usedTextures && !usedTextures.has(asset.textureKey)) continue;
    scene.load.image(rawCharsetTextureKey(asset.textureKey), withInlineAsset(asset.path));
  }
  for (const asset of [...GIANT_BOSS_CHARSET_ASSETS, ...GIANT_AIRSHIP_CHARSET_ASSETS]) {
    if (usedTextures && !usedTextures.has(asset.textureKey)) continue;
    scene.load.image(rawCharsetTextureKey(asset.textureKey), withInlineAsset(asset.path));
  }
  for (const asset of Object.values(project?.assets.uploaded ?? {})) {
    // 번들 캐릭셋과 같은 규약 — 원본은 raw 키로 싣고, asset.id 는 색상 키를 뺀 캔버스가 가진다.
    if (asset.kind === "charset") scene.load.image(rawCharsetTextureKey(asset.id), uploadedAssetUrl(asset));
    else if (asset.kind === "monster") scene.load.image(asset.id, uploadedAssetUrl(asset));
  }
  for (const asset of FARMING_CROP_SPRITE_ASSETS) {
    if (usedTextures && !usedTextures.has(asset.id)) continue;
    scene.load.image(asset.id, withInlineAsset(asset.path));
  }
  for (const asset of PLACEABLE_OVERLAY_IMAGE_ASSETS) {
    if (usedTextures && !usedTextures.has(asset.textureKey)) continue;
    scene.load.image(asset.textureKey, withInlineAsset(asset.path));
  }
  for (const asset of EASYRPG_PICTURE_ASSETS) {
    if (!usedTextures?.has(asset.id)) continue;
    scene.load.image(asset.id, withInlineAsset(asset.path));
  }
  for (const id of usedTextures ?? []) {
    // Project-owned sprites/uploads keep their existing texture ownership.
    if (project?.assets.sprites[id] || project?.assets.uploaded[id]) continue;
    const prop = interactivePropFromSpriteId(id, project);
    if (prop) {
      scene.load.image(id, withInlineAsset(interactivePropStripUrl(prop, project)));
      continue;
    }
    const vehicle = transitVehicleFromSpriteId(id);
    if (vehicle) {
      scene.load.image(id, withInlineAsset(transitVehicleImageUrl(vehicle)));
      continue;
    }
    const iconUrl = resolveCc0IconAssetUrl(id);
    const url = iconUrl ?? generatedMonsterSpriteUrl(id);
    if (url) scene.load.image(id, iconUrl ? withInlineAsset(url) : url);
  }
  scene.load.image(TEX_DIALOGUE_FRAME, withInlineAsset(ASSET_DIALOGUE_FRAME));
  scene.load.image(EMOTE_TEXTURE_KEY, withInlineAsset(EMOTE_ASSET_PATH));

  scene.load.on("loaderror", (file: Phaser.Loader.File) => {
    if (
      file.key === TEX_TILESET ||
      file.key === TEX_DIALOGUE_FRAME ||
      isExtraBundledLoadKey(file.key)
    ) {
      console.error(
        `[assets] 에셋 파일 로드 실패: ${file.key} -> ${file.url}. public/assets/ 를 확인하세요.`
      );
    }
  });
}

export function registerBundledFrames(scene: Phaser.Scene, project?: Project, options: { readonly onlyMapTilesets?: boolean } = {}): void {
  const usedTextures = project ? projectBundledTextureKeys(project, { skipActorPoses: options.onlyMapTilesets }) : null;
  if (!scene.textures.exists(TEX_TILESET)) {
    console.error(
      `[assets] ${TEX_TILESET} 가 로드되지 않았습니다. 에셋 파일을 확인하세요.`
    );
    return;
  }
  registerTileFrames(scene, TEX_TILESET);
  if (scene.textures.exists(PLACEABLE_TREE_TEXTURE_KEY)) {
    const tree = scene.textures.get(PLACEABLE_TREE_TEXTURE_KEY);
    const f = PLACEABLE_TREE_FRAME;
    if (!tree.has(f.name)) tree.add(f.name, 0, f.x, f.y, f.width, f.height);
  }
  for (const asset of BUNDLED_EASYRPG_CHIPSET_ASSETS) {
    if (usedTextures && !usedTextures.has(asset.textureKey)) continue;
    if (isColorKeyedChipsetTextureKey(asset.textureKey)) {
      registerTransparentChipsetTexture(scene, asset);
    }
    if (!scene.textures.exists(asset.textureKey)) {
      console.error(`[assets] ${asset.textureKey} 가 로드되지 않았습니다. EasyRPG ChipSet 파일을 확인하세요.`);
      continue;
    }
    registerTileFrames(
      scene,
      asset.textureKey,
      bundledChipsetFrameCount(asset.textureKey),
      bundledChipsetTileSize(asset.textureKey),
      bundledChipsetTilesPerRow(asset.textureKey),
    );
  }
  for (const asset of BUNDLED_REFERENCE_CHIPSET_ASSETS) {
    if (usedTextures && !usedTextures.has(asset.textureKey)) continue;
    if (!scene.textures.exists(asset.textureKey)) {
      console.error(`[assets] ${asset.textureKey} 가 로드되지 않았습니다. 참고 이미지 파일을 확인하세요.`);
      continue;
    }
    registerTileFrames(scene, asset.textureKey, bundledChipsetFrameCount(asset.textureKey), bundledChipsetTileSize(asset.textureKey), bundledChipsetTilesPerRow(asset.textureKey));
  }
  registerTileAnimations(scene, [
    TEX_TILESET,
    ...BUNDLED_EASYRPG_CHIPSET_ASSETS
      .filter((asset) => !usedTextures || usedTextures.has(asset.textureKey))
      .map((asset) => asset.textureKey),
    ...BUNDLED_REFERENCE_CHIPSET_ASSETS
      .filter((asset) => !usedTextures || usedTextures.has(asset.textureKey))
      .map((asset) => asset.textureKey),
  ]);
  registerEasyRpgCharsetTextures(scene, usedTextures);
  registerUploadedCharsetTextures(scene, project);
  registerUploadedTilesets(scene, project);
  registerUploadedEventSpriteFrames(scene, project);
  registerFarmingCropFrames(scene, usedTextures);
  registerInteractivePropFrames(scene, usedTextures, project);
  registerTransitVehicleFrames(scene, usedTextures);
  registerProjectTilesetKitTextures(scene, project);
  registerEmoteFrames(scene);
}

/** 멀티프레임 상호작용 오브젝트 스트립 텍스처에 `f0`..`fN-1` 프레임을 등록한다. */
export function registerInteractivePropTextureFrames(
  scene: Phaser.Scene,
  textureKey: string,
  prop: InteractivePropEntry,
): void {
  if (!scene.textures.exists(textureKey)) return;
  const texture = scene.textures.get(textureKey);
  if (texture.has(interactivePropFrameName(0))) return;
  const source = texture.getSourceImage() as HTMLImageElement | HTMLCanvasElement | undefined;
  const srcW = source ? uploadedSourceWidth(source) : prop.frameWidth * prop.frames;
  const srcH = source ? uploadedSourceHeight(source) : prop.frameHeight;
  for (let i = 0; i < prop.frames; i += 1) {
    const x = Math.min(Math.max(0, srcW - 1), i * prop.frameWidth);
    const w = Math.max(1, Math.min(prop.frameWidth, srcW - x));
    const h = Math.max(1, Math.min(prop.frameHeight, srcH));
    texture.add(interactivePropFrameName(i), 0, x, 0, w, h);
  }
}

function registerInteractivePropFrames(
  scene: Phaser.Scene,
  usedTextures: ReadonlySet<string> | null,
  project?: Project,
): void {
  for (const id of usedTextures ?? []) {
    const prop = interactivePropFromSpriteId(id, project);
    if (!prop) continue;
    registerInteractivePropTextureFrames(scene, id, prop);
  }
}

interface DeferredInteractivePropEntry {
  readonly prop: InteractivePropEntry;
  readonly project?: Project;
}
const deferredInteractivePropLoads = new WeakMap<Phaser.Scene, Map<string, DeferredInteractivePropEntry>>();

function queueInteractivePropImage(
  scene: Phaser.Scene,
  inFlight: Set<string>,
  key: string,
  prop: InteractivePropEntry,
  project?: Project,
): void {
  inFlight.add(key);
  const finish = (): void => {
    inFlight.delete(key);
    scene.load.off(`filecomplete-image-${key}`, onComplete);
    scene.load.off("loaderror", onError);
  };
  const onComplete = (): void => {
    finish();
    registerInteractivePropTextureFrames(scene, key, prop);
    flushBundledLoadCallbacks(scene, key);
  };
  const onError = (file: { readonly key?: string }): void => {
    if (file.key !== key) return;
    finish();
    clearBundledLoadCallbacks(scene, key);
  };
  scene.load.once(`filecomplete-image-${key}`, onComplete);
  scene.load.on("loaderror", onError);
  scene.load.image(key, withInlineAsset(interactivePropStripUrl(prop, project)));
}

/** 호버 미리보기·동적 배치 등에서 단일 상호작용 오브젝트 텍스처를 씬에 싣고 프레임을 등록한다. */
export function ensureInteractivePropTexture(
  scene: Phaser.Scene,
  prop: InteractivePropEntry,
  project?: Project,
  onRegistered?: () => void,
): boolean {
  const key = interactivePropSpriteId(prop.id);
  if (scene.textures.exists(key)) {
    registerInteractivePropTextureFrames(scene, key, prop);
    return scene.textures.get(key).has(interactivePropFrameName(0));
  }
  const inFlight = bundledLoadsInFlight.get(scene) ?? new Set<string>();
  bundledLoadsInFlight.set(scene, inFlight);
  if (onRegistered) registerBundledLoadCallback(scene, key, onRegistered);
  if (inFlight.has(key)) return false;
  // Phaser 로더가 이미 LOADING/PROCESSING 중이면 start() 가 무시되고 list.clear() 로
  // 파일이 버려질 수 있다 — 씬별 배치에 모아 두었다가 현재 로드가 끝날 때 한꺼번에 시작한다.
  if (isLoaderBusy(scene)) {
    inFlight.add(key);
    let batch = deferredInteractivePropLoads.get(scene);
    const shouldArm = !batch;
    if (!batch) {
      batch = new Map();
      deferredInteractivePropLoads.set(scene, batch);
    }
    batch.set(key, { prop, project });
    if (shouldArm) {
      scene.load.once("complete", () => {
        const pending = deferredInteractivePropLoads.get(scene);
        deferredInteractivePropLoads.delete(scene);
        if (!pending || pending.size === 0) return;
        for (const k of pending.keys()) inFlight.delete(k);
        if (!isSceneActiveForLoad(scene)) {
          for (const k of pending.keys()) clearBundledLoadCallbacks(scene, k);
          return;
        }
        let queued = 0;
        for (const [k, entry] of pending) {
          if (scene.textures.exists(k)) {
            registerInteractivePropTextureFrames(scene, k, entry.prop);
            flushBundledLoadCallbacks(scene, k);
            continue;
          }
          if (isLoaderBusy(scene)) {
            ensureInteractivePropTexture(scene, entry.prop, entry.project);
            continue;
          }
          queueInteractivePropImage(scene, inFlight, k, entry.prop, entry.project);
          queued += 1;
        }
        if (queued > 0) scene.load.start();
      });
    }
    return false;
  }
  queueInteractivePropImage(scene, inFlight, key, prop, project);
  scene.load.start();
  return false;
}

/** 4방향 차량(`tveh:<id>`) 텍스처에 `right`/`left`/`up`/`down` 등 시트 프레임을 등록한다. */
export function registerTransitVehicleTextureFrames(
  scene: Phaser.Scene,
  textureKey: string,
  vehicle: TransitVehicleDef,
): void {
  if (!scene.textures.exists(textureKey)) return;
  const texture = scene.textures.get(textureKey);
  for (const [name, rect] of Object.entries(vehicle.frames)) {
    if (rect && !texture.has(name)) {
      texture.add(name, 0, rect.x, rect.y, rect.w, rect.h);
    }
  }
}

function registerTransitVehicleFrames(
  scene: Phaser.Scene,
  usedTextures: ReadonlySet<string> | null,
): void {
  for (const id of usedTextures ?? []) {
    const vehicle = transitVehicleFromSpriteId(id);
    if (!vehicle) continue;
    registerTransitVehicleTextureFrames(scene, id, vehicle);
  }
}

const deferredTransitVehicleLoads = new WeakMap<Phaser.Scene, Map<string, TransitVehicleDef>>();

function queueTransitVehicleImage(
  scene: Phaser.Scene,
  inFlight: Set<string>,
  key: string,
  vehicle: TransitVehicleDef,
): void {
  inFlight.add(key);
  const finish = (): void => {
    inFlight.delete(key);
    scene.load.off(`filecomplete-image-${key}`, onComplete);
    scene.load.off("loaderror", onError);
  };
  const onComplete = (): void => {
    finish();
    registerTransitVehicleTextureFrames(scene, key, vehicle);
    flushBundledLoadCallbacks(scene, key);
  };
  const onError = (file: { readonly key?: string }): void => {
    if (file.key !== key) return;
    finish();
    clearBundledLoadCallbacks(scene, key);
  };
  scene.load.once(`filecomplete-image-${key}`, onComplete);
  scene.load.on("loaderror", onError);
  scene.load.image(key, withInlineAsset(transitVehicleImageUrl(vehicle)));
}

/** 동적 배치·편집 직후 단일 4방향 차량 텍스처를 씬에 싣고 프레임을 등록한다. */
export function ensureTransitVehicleTexture(
  scene: Phaser.Scene,
  vehicle: TransitVehicleDef,
  onRegistered?: () => void,
): boolean {
  const key = transitVehicleSpriteId(vehicle.id);
  if (scene.textures.exists(key)) {
    registerTransitVehicleTextureFrames(scene, key, vehicle);
    return true;
  }
  const inFlight = bundledLoadsInFlight.get(scene) ?? new Set<string>();
  bundledLoadsInFlight.set(scene, inFlight);
  if (onRegistered) registerBundledLoadCallback(scene, key, onRegistered);
  if (inFlight.has(key)) return false;
  if (isLoaderBusy(scene)) {
    inFlight.add(key);
    let batch = deferredTransitVehicleLoads.get(scene);
    const shouldArm = !batch;
    if (!batch) {
      batch = new Map();
      deferredTransitVehicleLoads.set(scene, batch);
    }
    batch.set(key, vehicle);
    if (shouldArm) {
      scene.load.once("complete", () => {
        const pending = deferredTransitVehicleLoads.get(scene);
        deferredTransitVehicleLoads.delete(scene);
        if (!pending || pending.size === 0) return;
        for (const k of pending.keys()) inFlight.delete(k);
        if (!isSceneActiveForLoad(scene)) {
          for (const k of pending.keys()) clearBundledLoadCallbacks(scene, k);
          return;
        }
        let queued = 0;
        for (const [k, def] of pending) {
          if (scene.textures.exists(k)) {
            registerTransitVehicleTextureFrames(scene, k, def);
            flushBundledLoadCallbacks(scene, k);
            continue;
          }
          if (isLoaderBusy(scene)) {
            ensureTransitVehicleTexture(scene, def);
            continue;
          }
          queueTransitVehicleImage(scene, inFlight, k, def);
          queued += 1;
        }
        if (queued > 0) scene.load.start();
      });
    }
    return false;
  }
  queueTransitVehicleImage(scene, inFlight, key, vehicle);
  scene.load.start();
  return false;
}

/** 씬별·키별 대기 콜백. 같은 키를 호버와 배치(ensureBundledProjectTextures)가 동시에 요청해도 둘 다 알림을 받는다. */
const bundledLoadCallbacks = new WeakMap<Phaser.Scene, Map<string, Set<() => void>>>();

function registerBundledLoadCallback(scene: Phaser.Scene, key: string, cb: () => void): void {
  const byKey = bundledLoadCallbacks.get(scene) ?? new Map<string, Set<() => void>>();
  bundledLoadCallbacks.set(scene, byKey);
  const set = byKey.get(key) ?? new Set<() => void>();
  set.add(cb);
  byKey.set(key, set);
}

function flushBundledLoadCallbacks(scene: Phaser.Scene, key: string): void {
  const byKey = bundledLoadCallbacks.get(scene);
  const set = byKey?.get(key);
  if (!set) return;
  byKey!.delete(key);
  for (const cb of set) cb();
}

function clearBundledLoadCallbacks(scene: Phaser.Scene, key: string): void {
  bundledLoadCallbacks.get(scene)?.delete(key);
}

// 이모트 시트(16x16 프레임 가로 나열) — 프레임 인덱스 = EMOTE_KINDS 순서.
function registerEmoteFrames(scene: Phaser.Scene): void {
  if (!scene.textures.exists(EMOTE_TEXTURE_KEY)) {
    console.error(`[assets] ${EMOTE_TEXTURE_KEY} 가 로드되지 않았습니다. node scripts/gen-emote-sheet.mjs 를 실행하세요.`);
    return;
  }
  const texture = scene.textures.get(EMOTE_TEXTURE_KEY);
  const existing = texture.getFrameNames();
  EMOTE_KINDS.forEach((_kind, frameIndex) => {
    if (existing.includes(String(frameIndex))) return;
    texture.add(frameIndex, 0, frameIndex * EMOTE_FRAME_SIZE, 0, EMOTE_FRAME_SIZE, EMOTE_FRAME_SIZE);
  });
}

// 작물 성장 시트(16x16 프레임 가로 나열)를 성장 단계 인덱스로 접근할 수 있게 숫자 프레임을 등록한다.
function registerFarmingCropFrames(scene: Phaser.Scene, usedTextures: ReadonlySet<string> | null = null): void {
  for (const asset of FARMING_CROP_SPRITE_ASSETS) {
    if (usedTextures && !usedTextures.has(asset.id)) continue;
    if (!scene.textures.exists(asset.id)) {
      console.error(`[assets] ${asset.id} 가 로드되지 않았습니다. 농사 작물 스프라이트 파일을 확인하세요.`);
      continue;
    }
    const texture = scene.textures.get(asset.id);
    const existing = texture.getFrameNames();
    for (let frameIndex = 0; frameIndex < asset.frameCount; frameIndex += 1) {
      if (existing.includes(String(frameIndex))) continue;
      texture.add(frameIndex, 0, frameIndex * asset.frameWidth, 0, asset.frameWidth, asset.frameHeight);
    }
  }
}

// frameCount: 확장 타일셋(타일 이식)용 — 기본 480(TILE_FRAME_COUNT)은 불변, 확장분만 추가 등록.
export function registerTilesetTextureFrames(
  scene: Phaser.Scene,
  textureKey: string,
  frameCount: number = TILE_FRAME_COUNT,
  tileSize = bundledChipsetTileSize(textureKey),
  tilesPerRow = bundledChipsetTilesPerRow(textureKey),
): void {
  registerTileFrames(
    scene,
    textureKey,
    frameCount,
    tileSize,
    tilesPerRow,
  );
  if (tileSize === TILE_SIZE) registerTileAnimationsForTexture(scene, textureKey);
}

function registerTransparentChipsetTexture(scene: Phaser.Scene, asset: BundledImageAsset): void {
  if (scene.textures.exists(asset.textureKey)) return;
  const rawKey = rawChipsetTextureKey(asset.textureKey);
  if (!scene.textures.exists(rawKey)) {
    console.error(`[assets] ${rawKey} 가 로드되지 않았습니다. EasyRPG ChipSet 파일을 확인하세요.`);
    return;
  }
  const full = rememberedChipsetImage(rawKey);
  const source = (full && isTransparentColorKeySourceImage(full)) ? full : scene.textures.get(rawKey).getSourceImage();
  if (!isTransparentColorKeySourceImage(source)) {
    console.error(`[assets] ${rawKey} 원본 이미지를 캔버스로 변환할 수 없습니다.`);
    return;
  }
  const tileSize = bundledChipsetTileSize(asset.textureKey);
  const sliced = sliceChipsetBandSources(source, tileSize);
  if (sliced && sliced.canvases.length > 1) {
    for (const band of sliced.canvases) {
      applyTransparentColorKeyToCanvas(asset.textureKey, band);
    }
    const texture = scene.textures.create(asset.textureKey, sliced.canvases);
    if (!texture) {
      console.error(`[assets] ${asset.textureKey} 분할 텍스처 등록에 실패했습니다.`);
      return;
    }
    (texture as { __oprnBandCols?: number }).__oprnBandCols = sliced.columns;
    return;
  }
  const canvas = createTransparentColorKeyCanvas(asset.textureKey, source);
  if (!canvas) {
    console.error(`[assets] ${rawKey} 투명색 캔버스를 만들 수 없습니다.`);
    return;
  }
  const texture = scene.textures.addCanvas(asset.textureKey, canvas);
  if (!texture) {
    console.error(`[assets] ${asset.textureKey} 텍스처 등록에 실패했습니다.`);
  }
}

function registerEasyRpgCharsetTextures(scene: Phaser.Scene, usedTextures: ReadonlySet<string> | null = null): void {
  for (const asset of [...BUNDLED_EASYRPG_CHARSET_ASSETS, ...GIANT_BOSS_CHARSET_ASSETS, ...GIANT_AIRSHIP_CHARSET_ASSETS]) {
    if (usedTextures && !usedTextures.has(asset.textureKey)) continue;
    if (scene.textures.exists(asset.textureKey)) continue;
    const rawKey = rawCharsetTextureKey(asset.textureKey);
    if (!scene.textures.exists(rawKey)) {
      console.error(`[assets] ${rawKey} 가 로드되지 않았습니다. EasyRPG CharSet 파일을 확인하세요.`);
      continue;
    }
    const source = scene.textures.get(rawKey).getSourceImage();
    if (!isTransparentColorKeySourceImage(source)) {
      console.error(`[assets] ${rawKey} 원본 이미지를 캔버스로 변환할 수 없습니다.`);
      continue;
    }
    const canvas = createTransparentColorKeyCanvas(asset.textureKey, source);
    if (!canvas) {
      console.error(`[assets] ${rawKey} 투명색 캔버스를 만들 수 없습니다.`);
      continue;
    }
    const texture = scene.textures.addCanvas(asset.textureKey, canvas);
    if (!texture) {
      console.error(`[assets] ${asset.textureKey} 텍스처 등록에 실패했습니다.`);
      continue;
    }
    const cellW = "cellWidth" in asset && typeof asset.cellWidth === "number" ? asset.cellWidth : CHARSET_FRAME_WIDTH;
    const cellH = "cellHeight" in asset && typeof asset.cellHeight === "number" ? asset.cellHeight : CHARSET_FRAME_HEIGHT;
    registerCharsetTextureFrames(texture, cellW, cellH);
  }
}

/**
 * 자료 보관함에 올린 캐릭터셋을 번들 캐릭셋과 **같은 파이프라인**으로 등록한다.
 *
 * 원본 RM2000 캐릭셋은 배경이 단색(청록·마젠타)이고 알파가 없다. raw 키로 실은 원본에서
 * 색상 키를 뺀 캔버스를 만들어 `asset.id` 로 올려야 편집 맵·인게임 어디서도 스프라이트
 * 주위에 배경 사각형이 남지 않는다. 에디터 DOM 미리보기는 이미
 * `applyCharsetFrameCrop` 이 같은 처리를 하므로, 이 함수로 Phaser 쪽 규약이 맞춰진다.
 */
export function registerUploadedCharsetTextures(scene: Phaser.Scene, project?: Project): void {
  for (const asset of Object.values(project?.assets.uploaded ?? {})) {
    if (asset.kind !== "charset") continue;
    if (scene.textures.exists(asset.id)) continue;
    const rawKey = rawCharsetTextureKey(asset.id);
    if (!scene.textures.exists(rawKey)) continue;
    const source = scene.textures.get(rawKey).getSourceImage();
    if (!isTransparentColorKeySourceImage(source)) {
      console.error(`[assets] ${rawKey} 원본 이미지를 캔버스로 변환할 수 없습니다.`);
      continue;
    }
    const width = uploadedSourceWidth(source);
    const height = uploadedSourceHeight(source);
    if (width !== RESOURCE_SLICING.charset.sheetWidth || height !== RESOURCE_SLICING.charset.sheetHeight) {
      console.error(`[assets] Unsupported charset dimensions: ${asset.id} (${width}x${height})`);
      continue;
    }
    const canvas = createTransparentColorKeyCanvas(asset.id, source);
    if (!canvas) {
      console.error(`[assets] ${rawKey} 투명색 캔버스를 만들 수 없습니다.`);
      continue;
    }
    const texture = scene.textures.addCanvas(asset.id, canvas);
    if (!texture) {
      console.error(`[assets] ${asset.id} 텍스처 등록에 실패했습니다.`);
      continue;
    }
    registerCharsetTextureFrames(texture);
  }
}

/** 씬별 진행 중인 업로드 캐릭셋 로드 키. 같은 자산을 매 store 변경마다 다시 싣지 않기 위한 것. */
const uploadedCharsetLoadsInFlight = new WeakMap<Phaser.Scene, Set<string>>();
const uploadedCharsetDeferred = new WeakMap<Phaser.Scene, { waiting: boolean; project: Project; callbacks: Set<() => void> }>();

function isLoaderBusy(scene: Phaser.Scene): boolean {
  const load = scene.load as { isLoading?: () => boolean };
  return typeof load.isLoading === "function" && load.isLoading();
}

/** Phaser.Scenes.SHUTDOWN (8), DESTROYED (9). CREATING(4) 중 호출도 허용한다. */
const PHASER_SCENE_SHUTDOWN = 8;

function isSceneActiveForLoad(scene: Phaser.Scene): boolean {
  const sys = (scene as {
    sys?: {
      readonly isActive?: () => boolean;
      readonly settings?: { readonly status?: number };
      readonly game?: { readonly pendingDestroy?: boolean };
    };
  }).sys;
  if (!sys) return true;
  if (sys.game?.pendingDestroy) return false;
  const status = sys.settings?.status;
  if (typeof status === "number") return status < PHASER_SCENE_SHUTDOWN;
  return sys.isActive ? sys.isActive() : true;
}

/**
 * 실행 중인 씬에 **부팅 이후 들어온** 업로드 캐릭터셋을 뒤늦게 실어 준다.
 *
 * `loadBundledAssets` 는 preload 한 번뿐이라, 자료 보관함에서 방금 가져온 캐릭셋은
 * 텍스처가 없어 이벤트 마커가 Phaser 의 "빠진 텍스처" 사각형으로 그려졌다. 새로고침해야
 * 보이던 것이 이 함수로 그 자리에서 보인다.
 */
export function ensureUploadedCharsetTextures(
  scene: Phaser.Scene,
  project: Project,
  onRegistered?: () => void
): void {
  registerUploadedCharsetTextures(scene, project);
  const inFlight = uploadedCharsetLoadsInFlight.get(scene) ?? new Set<string>();
  uploadedCharsetLoadsInFlight.set(scene, inFlight);
  const pendingAssets: { readonly rawKey: string; readonly url: string }[] = [];
  for (const asset of Object.values(project.assets.uploaded)) {
    if (asset.kind !== "charset") continue;
    if (scene.textures.exists(asset.id)) continue;
    const rawKey = rawCharsetTextureKey(asset.id);
    if (scene.textures.exists(rawKey) || inFlight.has(rawKey)) continue;
    const url = uploadedAssetUrl(asset);
    if (!url) continue;
    pendingAssets.push({ rawKey, url });
  }
  if (pendingAssets.length === 0) return;
  if (isLoaderBusy(scene)) {
    let deferred = uploadedCharsetDeferred.get(scene);
    if (!deferred) {
      deferred = { waiting: false, project, callbacks: new Set() };
      uploadedCharsetDeferred.set(scene, deferred);
    }
    deferred.project = project;
    if (onRegistered) deferred.callbacks.add(onRegistered);
    if (!deferred.waiting) {
      deferred.waiting = true;
      scene.load.once("complete", () => {
        deferred!.waiting = false;
        const latest = deferred!.project;
        const callbacks = [...deferred!.callbacks];
        deferred!.callbacks.clear();
        if (!isSceneActiveForLoad(scene)) {
          uploadedCharsetDeferred.delete(scene);
          return;
        }
        ensureUploadedCharsetTextures(scene, latest, callbacks.length > 0 ? () => { for (const cb of callbacks) cb(); } : undefined);
      });
    }
    return;
  }
  const queued: string[] = [];
  for (const { rawKey, url } of pendingAssets) {
    inFlight.add(rawKey);
    queued.push(rawKey);
    scene.load.image(rawKey, url);
  }
  scene.load.once("complete", () => {
    for (const rawKey of queued) inFlight.delete(rawKey);
    registerUploadedCharsetTextures(scene, project);
    onRegistered?.();
  });
  scene.load.start();
}

/** 씬별 진행 중인 번들 텍스처 로드 키. 같은 칩셋을 매 store 변경마다 다시 싣지 않기 위한 것. */
const bundledLoadsInFlight = new WeakMap<Phaser.Scene, Set<string>>();
type DeferredBundledLoad = {
  waiting: boolean;
  project: Project;
  callbacks: Set<() => void>;
  /** null 이면 프로젝트 전체 검사, Set 이면 칩셋 키 단건 로드만 보류. */
  onlyChipsetKeys: Set<string> | null;
};

function patchOrInvalidateBakedChipsetTextures(
  scene: Phaser.Scene,
  project: Project,
  loadedChipsetKeys: ReadonlySet<string>,
): void {
  if (loadedChipsetKeys.size === 0) return;
  unusedGraftSourceCache.delete(project);
  bundledTextureKeyCache.delete(project);
  registerUploadedTilesets(scene, project);   // 늦게 실린 번들 시트의 저작 스트립
  // 새 이식 소스가 뒤늦게 실렸으면 기존 띠 캔버스에서 해당 소스 이식만 제자리 패치한다(69MB 전체 재베이크·5띠 texImage2D 회피).
  // 제자리 패치가 안 되는 텍스처(__look_·미추적·비캔버스)만 지워 다음 프레임에 다시 굽는다.
  let removedBakedTexture = false;
  const textureKeys = typeof scene.textures.getTextureKeys === "function" ? scene.textures.getTextureKeys() : [];
  for (const key of textureKeys) {
    if (key.includes("__grafts_") && !key.includes("__look_")) {
      if (patchGraftedTextureInPlace(scene, key, loadedChipsetKeys) !== "rebuild") continue;
      scene.textures.remove(key);
      removedBakedTexture = true;
    } else if (key.includes("__look_")) {
      scene.textures.remove(key);
      removedBakedTexture = true;
    }
  }
  // 지운 텍스처를 가리키던 타일 그림은 이번 프레임 그리기에서 원본(source) 없는 프레임을 만나 렌더 루프를
  // 통째로 멈춘다(이후 맵이 다시 그려지지 않는다). 다음 프레임 예약으로는 늦다 — 같은 틱 안에서 씬이 다시 짓게 알린다.
  if (removedBakedTexture) scene.events?.emit(BAKED_TILE_TEXTURES_REMOVED_EVENT);
}
const bundledLoadsDeferred = new WeakMap<Phaser.Scene, DeferredBundledLoad>();
const bundledLoadRetryCounts = new WeakMap<Phaser.Scene, Map<string, number>>();
const bundledLoadRetryTimers = new WeakMap<Phaser.Scene, Map<string, ReturnType<typeof setTimeout>>>();
const MAX_BUNDLED_TEXTURE_RETRIES = 2;
const BUNDLED_TEXTURE_RETRY_BASE_MS = 350;

function isRetryableAssetPath(path: string): boolean {
  const url = withInlineAsset(path);
  return url.length > 0 && !url.startsWith("data:") && !url.startsWith("blob:");
}

function scheduleBundledTextureRetry(
  scene: Phaser.Scene,
  project: Project,
  loadKey: string,
  path: string,
  onRegistered?: () => void,
): boolean {
  if (!isRetryableAssetPath(path) || !isSceneActiveForLoad(scene)) return false;
  const counts = bundledLoadRetryCounts.get(scene) ?? new Map<string, number>();
  bundledLoadRetryCounts.set(scene, counts);
  const current = counts.get(loadKey) ?? 0;
  if (current >= MAX_BUNDLED_TEXTURE_RETRIES) return false;
  const timers = bundledLoadRetryTimers.get(scene) ?? new Map<string, ReturnType<typeof setTimeout>>();
  bundledLoadRetryTimers.set(scene, timers);
  if (timers.has(loadKey)) return true;
  const nextAttempt = current + 1;
  counts.set(loadKey, nextAttempt);
  const timer = setTimeout(() => {
    timers.delete(loadKey);
    if (!isSceneActiveForLoad(scene)) {
      clearBundledLoadCallbacks(scene, loadKey);
      return;
    }
    ensureBundledProjectTextures(scene, project, onRegistered);
  }, BUNDLED_TEXTURE_RETRY_BASE_MS * nextAttempt);
  timers.set(loadKey, timer);
  return true;
}

/**
 * 실행 중인 씬에 **부팅 이후 쓰이기 시작한** 번들 칩셋·캐릭터셋·작물 그림을 뒤늦게 실어 준다.
 *
 * `loadBundledAssets` 는 preload 한 번뿐이고 그때 프로젝트가 쓰던 텍스처만 싣는다. 실측(2026-09-23):
 * 조수가 새 프로젝트 맵을 숲마을 칩셋으로 바꾸자 편집 캔버스 전체가 Phaser 의 "빠진 텍스처" 빗금으로
 * 그려졌다(`__MISSING tile_1141` 경고 수만 건). 새로고침해야 보이던 것이 이 함수로 그 자리에서 보인다.
 *
 * Phaser LoaderPlugin 은 이미 LOADING/PROCESSING 중일 때 `start()` 를 무시하고 `loadComplete()` 에서
 * `list.clear()` 로 늦게 추가된 파일을 지워 버릴 수 있다. 로더가 바쁘면 현재 배치가 끝난 직후
 * 새 배치로 시작하고, 일시적 네트워크/429 오류로 실패한 번들 칩셋은 지수 백오프로 자동 재시도한다.
 */
export function ensureBundledProjectTextures(
  scene: Phaser.Scene,
  project: Project,
  onRegistered?: () => void,
  options?: { readonly onlyChipsetKeys?: readonly string[]; readonly skipActorPoses?: boolean }
): void {
  const onlyKeys = options?.onlyChipsetKeys;
  const inFlight = bundledLoadsInFlight.get(scene) ?? new Set<string>();
  bundledLoadsInFlight.set(scene, inFlight);
  const chipsets: BundledImageAsset[] = [];
  const charsetAssets: BundledImageAsset[] = [];
  const cropAssets: { readonly id: string; readonly path: string }[] = [];
  const objectAssets: { readonly id: string; readonly path: string }[] = [];
  const propEntries = new Map<string, InteractivePropEntry>();
  const vehicleEntries = new Map<string, TransitVehicleDef>();
  const alreadyInFlightKeys: string[] = [];

  if (onlyKeys) {
    const syncRegisteredKeys = new Set<string>();
    for (let i = 0; i < onlyKeys.length; i += 1) {
      const asset = BUNDLED_CHIPSET_BY_KEY.get(onlyKeys[i]!);
      if (!asset || scene.textures.exists(asset.textureKey)) continue;
      const loadKey = chipsetLoadTextureKey(asset.textureKey);
      if (scene.textures.exists(loadKey)) {
        if (isColorKeyedChipsetTextureKey(asset.textureKey)) {
          registerTransparentChipsetTexture(scene, asset);
          if (scene.textures.exists(asset.textureKey)) {
            registerTilesetTextureFrames(scene, asset.textureKey, bundledChipsetFrameCount(asset.textureKey));
            syncRegisteredKeys.add(asset.textureKey);
          }
        }
        continue;
      }
      if (inFlight.has(loadKey)) {
        alreadyInFlightKeys.push(loadKey);
        continue;
      }
      chipsets.push(asset);
    }
    if (syncRegisteredKeys.size > 0) {
      patchOrInvalidateBakedChipsetTextures(scene, project, syncRegisteredKeys);
      onRegistered?.();
    }
  } else {
  const used = projectBundledTextureKeys(project, { skipActorPoses: options?.skipActorPoses });
  const syncRegisteredKeys = new Set<string>();

  for (const asset of [...BUNDLED_EASYRPG_CHIPSET_ASSETS, ...BUNDLED_REFERENCE_CHIPSET_ASSETS]) {
    if (!used.has(asset.textureKey) || scene.textures.exists(asset.textureKey)) continue;
    const loadKey = chipsetLoadTextureKey(asset.textureKey);
    if (scene.textures.exists(loadKey)) {
      if (isColorKeyedChipsetTextureKey(asset.textureKey)) {
        registerTransparentChipsetTexture(scene, asset);
        if (scene.textures.exists(asset.textureKey)) {
          registerTilesetTextureFrames(scene, asset.textureKey, bundledChipsetFrameCount(asset.textureKey));
          syncRegisteredKeys.add(asset.textureKey);
        }
      }
      continue;
    }
    if (inFlight.has(loadKey)) {
      alreadyInFlightKeys.push(loadKey);
      continue;
    }
    chipsets.push(asset);
  }
  for (const asset of [...BUNDLED_EASYRPG_CHARSET_ASSETS, ...GIANT_BOSS_CHARSET_ASSETS, ...GIANT_AIRSHIP_CHARSET_ASSETS]) {
    if (!used.has(asset.textureKey) || scene.textures.exists(asset.textureKey)) continue;
    const loadKey = rawCharsetTextureKey(asset.textureKey);
    if (scene.textures.exists(loadKey)) continue;
    if (inFlight.has(loadKey)) {
      alreadyInFlightKeys.push(loadKey);
      continue;
    }
    charsetAssets.push(asset);
  }
  for (const asset of FARMING_CROP_SPRITE_ASSETS) {
    if (!used.has(asset.id) || scene.textures.exists(asset.id)) continue;
    if (inFlight.has(asset.id)) {
      alreadyInFlightKeys.push(asset.id);
      continue;
    }
    cropAssets.push(asset);
  }
  for (const asset of CC0_ICON_ASSETS) {
    if (!used.has(asset.id) || project.assets.sprites[asset.id] || project.assets.uploaded[asset.id]
      || scene.textures.exists(asset.id)) continue;
    if (inFlight.has(asset.id)) {
      alreadyInFlightKeys.push(asset.id);
      continue;
    }
    objectAssets.push(asset);
  }
  for (const id of used) {
    if (!isGeneratedMonsterSprite(id) || project.assets.sprites[id] || project.assets.uploaded[id]
      || scene.textures.exists(id)) continue;
    if (inFlight.has(id)) {
      alreadyInFlightKeys.push(id);
      continue;
    }
    const url = generatedMonsterSpriteUrl(id);
    if (url) objectAssets.push({ id, path: url });
  }
  for (const id of used) {
    const prop = interactivePropFromSpriteId(id, project);
    if (prop) {
      if (scene.textures.exists(id)) {
        registerInteractivePropTextureFrames(scene, id, prop);
        continue;
      }
      if (inFlight.has(id)) {
        alreadyInFlightKeys.push(id);
        continue;
      }
      propEntries.set(id, prop);
      continue;
    }
    const vehicle = transitVehicleFromSpriteId(id);
    if (!vehicle) continue;
    if (scene.textures.exists(id)) {
      registerTransitVehicleTextureFrames(scene, id, vehicle);
      continue;
    }
    if (inFlight.has(id)) {
      alreadyInFlightKeys.push(id);
      continue;
    }
    vehicleEntries.set(id, vehicle);
  }
  if (syncRegisteredKeys.size > 0) {
    patchOrInvalidateBakedChipsetTextures(scene, project, syncRegisteredKeys);
    onRegistered?.();
  }
  }
  if (onRegistered && alreadyInFlightKeys.length > 0) {
    for (const key of alreadyInFlightKeys) registerBundledLoadCallback(scene, key, onRegistered);
  }
  if (chipsets.length === 0 && charsetAssets.length === 0 && cropAssets.length === 0 && objectAssets.length === 0 && propEntries.size === 0 && vehicleEntries.size === 0) return;

  if (isLoaderBusy(scene)) {
    let deferred = bundledLoadsDeferred.get(scene);
    if (!deferred) {
      deferred = { waiting: false, project, callbacks: new Set(), onlyChipsetKeys: onlyKeys ? new Set(onlyKeys) : null };
      bundledLoadsDeferred.set(scene, deferred);
    } else {
      deferred.project = project;
      if (!onlyKeys) {
        deferred.onlyChipsetKeys = null;
      } else if (deferred.onlyChipsetKeys !== null) {
        for (const key of onlyKeys) deferred.onlyChipsetKeys.add(key);
      }
    }
    if (onRegistered) deferred.callbacks.add(onRegistered);
    if (!deferred.waiting) {
      deferred.waiting = true;
      scene.load.once("complete", () => {
        const latestProject = deferred!.project;
        const callbacks = [...deferred!.callbacks];
        const deferredOnlyKeys = deferred!.onlyChipsetKeys ? [...deferred!.onlyChipsetKeys] : null;
        bundledLoadsDeferred.delete(scene);
        if (!isSceneActiveForLoad(scene)) {
          return;
        }
        const notify = callbacks.length > 0 ? () => { for (const cb of callbacks) cb(); } : undefined;
        ensureBundledProjectTextures(
          scene,
          latestProject,
          notify,
          deferredOnlyKeys ? { onlyChipsetKeys: deferredOnlyKeys } : undefined,
        );
      });
    }
    return;
  }

  const queue = (loadKey: string, path: string): void => {
    inFlight.add(loadKey);
    scene.load.image(loadKey, withInlineAsset(path));
  };
  const charsetKeys = new Set<string>();
  const cropIds = new Set<string>();
  const objectIds = new Set<string>();
  for (const asset of chipsets) {
    const loadKey = chipsetLoadTextureKey(asset.textureKey);
    markChipsetTextureKey(loadKey, bundledChipsetTileSize(asset.textureKey));
    queue(loadKey, asset.path);
  }
  for (const asset of charsetAssets) {
    queue(rawCharsetTextureKey(asset.textureKey), asset.path);
    charsetKeys.add(asset.textureKey);
  }
  for (const asset of cropAssets) {
    queue(asset.id, asset.path);
    cropIds.add(asset.id);
  }
  for (const asset of objectAssets) {
    queue(asset.id, asset.path);
    objectIds.add(asset.id);
  }
  for (const [id, prop] of propEntries) {
    queue(id, interactivePropStripUrl(prop, project));
  }
  for (const [id, vehicle] of vehicleEntries) {
    queue(id, transitVehicleImageUrl(vehicle));
  }
  scene.load.once("complete", () => {
    const counts = bundledLoadRetryCounts.get(scene);
    const loadedChipsetKeys = new Set<string>();
    const loadedChipsetLoadKeys: string[] = [];
    const failedChipsets: { readonly asset: BundledImageAsset; readonly loadKey: string }[] = [];
    for (const asset of chipsets) {
      const loadKey = chipsetLoadTextureKey(asset.textureKey);
      inFlight.delete(loadKey);
      if (isColorKeyedChipsetTextureKey(asset.textureKey)) registerTransparentChipsetTexture(scene, asset);
      if (!scene.textures.exists(asset.textureKey)) {
        failedChipsets.push({ asset, loadKey });
        continue;
      }
      loadedChipsetKeys.add(asset.textureKey);
      loadedChipsetLoadKeys.push(loadKey);
      counts?.delete(loadKey);
      registerTilesetTextureFrames(scene, asset.textureKey, bundledChipsetFrameCount(asset.textureKey));
    }
    if (loadedChipsetKeys.size > 0) {
      patchOrInvalidateBakedChipsetTextures(scene, project, loadedChipsetKeys);
    }
    // 콜백은 이식 패치·캐시 무효화 이후에 실행해야 합류한 호출자가 갱신된 텍스처를 본다.
    for (const loadKey of loadedChipsetLoadKeys) flushBundledLoadCallbacks(scene, loadKey);
    const loadedCharsetLoadKeys: string[] = [];
    for (const asset of charsetAssets) {
      const loadKey = rawCharsetTextureKey(asset.textureKey);
      inFlight.delete(loadKey);
      if (scene.textures.exists(loadKey)) {
        counts?.delete(loadKey);
        loadedCharsetLoadKeys.push(loadKey);
      } else if (!scheduleBundledTextureRetry(scene, project, loadKey, asset.path, onRegistered)) {
        clearBundledLoadCallbacks(scene, loadKey);
      }
    }
    if (charsetKeys.size > 0) registerEasyRpgCharsetTextures(scene, charsetKeys);
    for (const loadKey of loadedCharsetLoadKeys) flushBundledLoadCallbacks(scene, loadKey);

    const loadedCropIds: string[] = [];
    for (const asset of cropAssets) {
      inFlight.delete(asset.id);
      if (scene.textures.exists(asset.id)) {
        counts?.delete(asset.id);
        loadedCropIds.push(asset.id);
      } else if (!scheduleBundledTextureRetry(scene, project, asset.id, asset.path, onRegistered)) {
        clearBundledLoadCallbacks(scene, asset.id);
      }
    }
    if (cropIds.size > 0) registerFarmingCropFrames(scene, cropIds);
    for (const id of loadedCropIds) flushBundledLoadCallbacks(scene, id);

    for (const asset of objectAssets) {
      inFlight.delete(asset.id);
      if (scene.textures.exists(asset.id)) {
        counts?.delete(asset.id);
        flushBundledLoadCallbacks(scene, asset.id);
      } else if (!scheduleBundledTextureRetry(scene, project, asset.id, asset.path, onRegistered)) {
        clearBundledLoadCallbacks(scene, asset.id);
      }
    }
    for (const [id, prop] of propEntries) {
      inFlight.delete(id);
      if (scene.textures.exists(id)) {
        counts?.delete(id);
        registerInteractivePropTextureFrames(scene, id, prop);
        flushBundledLoadCallbacks(scene, id);
      } else {
        clearBundledLoadCallbacks(scene, id);
      }
    }
    for (const [id, vehicle] of vehicleEntries) {
      inFlight.delete(id);
      if (scene.textures.exists(id)) {
        counts?.delete(id);
        registerTransitVehicleTextureFrames(scene, id, vehicle);
        flushBundledLoadCallbacks(scene, id);
      } else {
        clearBundledLoadCallbacks(scene, id);
      }
    }
    for (const { asset, loadKey } of failedChipsets) {
      if (!scheduleBundledTextureRetry(scene, project, loadKey, asset.path, onRegistered)) {
        clearBundledLoadCallbacks(scene, loadKey);
      }
    }
    registerProjectTilesetKitTextures(scene, project);
    onRegistered?.();
  });
  scene.load.start();
}

function removeAnimationsForTexture(scene: Phaser.Scene, textureKey: string): void {
  const anims = scene.anims as unknown as {
    remove?: (key: string) => unknown;
    anims?: { entries?: Record<string, unknown> };
  } | undefined;
  if (!anims || typeof anims.remove !== "function") return;
  const prefix = `${textureKey}:`;
  const keys = new Set<string>();
  const entries = anims.anims?.entries;
  if (entries && typeof entries === "object") {
    for (const key of Object.keys(entries)) {
      if (key.startsWith(prefix) || (textureKey === TEX_TILESET && CHIPSET_ANIMATION_STRIPS.some((s) => key === s.key || key.startsWith(`${s.key}_`)))) {
        keys.add(key);
      }
    }
  }
  for (const strip of CHIPSET_ANIMATION_STRIPS) {
    keys.add(chipsetAnimationKey(textureKey, strip.key));
    for (const quarter of TILE_QUARTERS) {
      keys.add(chipsetAnimationKey(textureKey, `${strip.key}_${quarter.name}`));
    }
  }
  for (const key of keys) {
    if (scene.anims.exists(key)) anims.remove(key);
  }
}

/**
 * preload 단계에서 일시적 네트워크/429 오류로 실패해 플레이스홀더로 대체된 번들 칩셋을 복구한다.
 * 플레이스홀더 텍스처와 그 프레임을 붙잡고 있는 애니메이션을 먼저 지우고 `ensureBundledProjectTextures` 의
 * 재시도 경로로 다시 받아 프레임·애니메이션을 복원한다.
 * `onRecovered` 에는 이번 복구에서 실제로 텍스처가 복원된 번들 칩셋 키(원본·raw loadKey 포함) 집합이 전달된다.
 */
export function recoverFailedBundledChipsets(
  scene: Phaser.Scene,
  project: Project,
  failedLoadKeys: Iterable<string>,
  onRecovered: (recoveredKeys: ReadonlySet<string>) => void,
): void {
  const byLoadKey = new Map<string, BundledImageAsset>();
  for (const asset of [...BUNDLED_EASYRPG_CHIPSET_ASSETS, ...BUNDLED_REFERENCE_CHIPSET_ASSETS]) {
    byLoadKey.set(asset.textureKey, asset);
    byLoadKey.set(chipsetLoadTextureKey(asset.textureKey), asset);
  }
  const targetAssets: BundledImageAsset[] = [];
  const seenTextureKeys = new Set<string>();
  for (const failedKey of failedLoadKeys) {
    const asset = byLoadKey.get(failedKey);
    if (!asset || seenTextureKeys.has(asset.textureKey)) continue;
    seenTextureKeys.add(asset.textureKey);
    removeAnimationsForTexture(scene, asset.textureKey);
    const loadKey = chipsetLoadTextureKey(asset.textureKey);
    if (scene.textures.exists(loadKey)) scene.textures.remove(loadKey);
    if (loadKey !== asset.textureKey && scene.textures.exists(asset.textureKey)) scene.textures.remove(asset.textureKey);
    targetAssets.push(asset);
  }
  if (targetAssets.length === 0) return;
  bundledLoadRetryCounts.get(scene)?.clear();
  ensureBundledProjectTextures(scene, project, () => {
    const recovered = new Set<string>();
    for (const asset of targetAssets) {
      if (scene.textures.exists(asset.textureKey)) {
        recovered.add(asset.textureKey);
        recovered.add(chipsetLoadTextureKey(asset.textureKey));
      }
    }
    if (recovered.size > 0) onRecovered(recovered);
  });
}

function uploadedSourceWidth(source: HTMLImageElement | HTMLCanvasElement): number {
  return source instanceof HTMLImageElement ? source.naturalWidth || source.width : source.width;
}

function uploadedSourceHeight(source: HTMLImageElement | HTMLCanvasElement): number {
  return source instanceof HTMLImageElement ? source.naturalHeight || source.height : source.height;
}

const bundledTextureKeyCache = new WeakMap<Project, Set<string>>();
const bundledTextureKeyNoPoseCache = new WeakMap<Project, Set<string>>();

function reachableActorIdSet(project: Project, nonActorStrings: ReadonlySet<string>): Set<string> {
  const ids = new Set<string>();
  for (const id of project.session?.partyActorIds ?? []) ids.add(id);
  const lead = project.database.actors?.[0]?.id;
  if (lead) ids.add(lead);
  for (const actor of project.database.actors ?? []) {
    if (nonActorStrings.has(actor.id)) ids.add(actor.id);
  }
  return ids;
}

function projectBundledTextureKeys(project: Project, options: { readonly skipActorPoses?: boolean } = {}): Set<string> {
  const cache = options.skipActorPoses ? bundledTextureKeyNoPoseCache : bundledTextureKeyCache;
  const cached = cache.get(project);
  if (cached) return cached;
  const strings = collectPlayReferencedStrings(project);
  const keys = new Set<string>([TEX_TILESET, TEX_DIALOGUE_FRAME]);
  for (const id of strings) {
    if (isGeneratedMonsterSprite(id)) keys.add(id);
  }
  // 필드 스폰의 그림은 적 레코드에만 있고, 맵 이벤트는 부팅 뒤에 만들어진다.
  // 적 도감 전체의 monsterResourceId 는 여기서 다시 넣지 않는다.
  for (const id of fieldSpawnMonsterResourceIds(project)) {
    if (isGeneratedMonsterSprite(id)) keys.add(id);
  }
  const unusedGraftSources = unusedGraftSourceTextureKeys(project, strings);
  for (const asset of BUNDLED_EASYRPG_CHIPSET_ASSETS) {
    if (strings.has(asset.textureKey) && !unusedGraftSources.has(asset.textureKey)) keys.add(asset.textureKey);
  }
  for (const asset of BUNDLED_REFERENCE_CHIPSET_ASSETS) {
    if (strings.has(asset.textureKey) && !unusedGraftSources.has(asset.textureKey)) keys.add(asset.textureKey);
  }
  for (const asset of BUNDLED_EASYRPG_CHARSET_ASSETS) {
    if (strings.has(asset.id) || strings.has(asset.textureKey)) keys.add(asset.textureKey);
  }
  for (const asset of [...GIANT_BOSS_CHARSET_ASSETS, ...GIANT_AIRSHIP_CHARSET_ASSETS]) {
    if (strings.has(asset.id) || strings.has(asset.textureKey)) keys.add(asset.textureKey);
  }
  // Actor1(0~7) 파티 인물을 쓰는 프로젝트는 실제 파티·맵 이벤트에서 쓰이는 인물만 런타임 자동 포즈 시트를 적재한다.
  // 136명 기본 DB 전체를 순회해 32장 미사용 포즈 시트를 부팅에 싣던 병목을 제거하고, 맵 에디터(skipActorPoses)는 포즈 시트를 건너뛴다.
  if (!options.skipActorPoses && keys.has("tex_easyrpg_charset_actor1")) {
    const reachableActors = reachableActorIdSet(project, strings);
    const actor1Indices = new Set<number>();
    for (const actor of project.database.actors ?? []) {
      if (!reachableActors.has(actor.id)) continue;
      const resId = actor.characterResourceId;
      if (!resId || resId === "easyrpg-charset-actor1" || resId === "tex_easyrpg_charset_actor1") {
        actor1Indices.add(actor.characterIndex ?? 0);
      }
    }
    for (const map of Object.values(project.maps ?? {})) {
      for (const event of map.events ?? []) {
        const refId = event.sprite?.id;
        if (refId === "easyrpg-charset-actor1" || refId === "tex_easyrpg_charset_actor1") {
          for (let i = 0; i < 8; i += 1) actor1Indices.add(i);
        }
        for (const page of event.pages ?? []) {
          const g = page.graphic;
          const sid = g?.sprite?.id;
          if (sid === "easyrpg-charset-actor1" || sid === "tex_easyrpg_charset_actor1") {
            const p = g?.pattern;
            if (typeof p === "number" && Number.isFinite(p)) actor1Indices.add(decodeCharsetFrameIndex(p).characterIndex);
            else for (let i = 0; i < 8; i += 1) actor1Indices.add(i);
          }
        }
      }
    }
    if (actor1Indices.size === 0) actor1Indices.add(0);
    for (const idx of actor1Indices) {
      const sheets = actor1PoseSheetsForIndex(idx);
      if (!sheets) continue;
      keys.add(sheets.dailyTextureKey);
      keys.add(sheets.minigameTextureKey);
      keys.add(sheets.combatTextureKey);
      keys.add(sheets.exploreTextureKey);
    }
  }
  // 탈것 그림은 system.vehicles 가 있으면 쓴다(id 만 저장하므로 문자열 수집에 안 걸린다).
  for (const vehicle of project.system.vehicles ?? []) keys.add(vehicleSheet(vehicle.id, vehicle).textureKey);
  // 자동 배선된 작물 그래픽은 프로젝트 문자열에 없다(저장하지 않는다) — 그래서 해석해서 더한다.
  const cropAssetIds = new Set<string>();
  for (const crop of project.database.crops ?? []) {
    for (const stage of cropGraphicStages(crop)) {
      if (stage.resourceId) cropAssetIds.add(stage.resourceId);
    }
  }
  for (const asset of FARMING_CROP_SPRITE_ASSETS) {
    if (strings.has(asset.id) || cropAssetIds.has(asset.id)) keys.add(asset.id);
  }
  const objectIds = spatialGraphicResourceIds(project);
  for (const map of Object.values(project.maps)) {
    for (const event of map.events) {
      if (event.sprite?.id) objectIds.add(event.sprite.id);
      for (const page of event.pages ?? []) {
        if (page.graphic.sprite?.id) objectIds.add(page.graphic.sprite.id);
        if (page.interaction?.kind === "container" && page.interaction.propId) {
          objectIds.add(interactivePropSpriteId(page.interaction.propId));
        }
      }
    }
  }
  for (const asset of EASYRPG_PICTURE_ASSETS) {
    if (objectIds.has(asset.id)) keys.add(asset.id);
  }
  if (project.system.actionCombat?.enabled || Object.values(project.maps).some((m) => m.actionCombat === true)) {
    for (const eq of project.database.equipment) {
      if (eq.imageResourceId) objectIds.add(eq.imageResourceId);
      if (eq.iconResourceId) objectIds.add(eq.iconResourceId);
    }
    for (const rigKey of ACTION_DEFAULT_RIG_TEXTURE_KEYS) objectIds.add(rigKey);
  }
  for (const asset of CC0_ICON_ASSETS) {
    if (objectIds.has(asset.id)) keys.add(asset.id);
  }
  for (const id of objectIds) {
    if (interactivePropFromSpriteId(id, project) || transitVehicleFromSpriteId(id)) keys.add(id);
    const ts = tilesetEventSourceTileset(project, id);
    if (ts?.image.type === "bundled") keys.add(ts.image.id);
  }
  for (const id of strings) {
    if (interactivePropFromSpriteId(id, project) || transitVehicleFromSpriteId(id)) keys.add(id);
    const ts = tilesetEventSourceTileset(project, id);
    if (ts?.image.type === "bundled") keys.add(ts.image.id);
  }
  // Rock/gem charset + tree chipset frames are hardcoded by the placeable overlay renderer,
  // so they are not always present as project strings even when rocks/trees exist in session.
  for (const textureKey of PLACEABLE_OVERLAY_TEXTURE_KEYS) keys.add(textureKey);
  cache.set(project, keys);
  return keys;
}

function spatialGraphicResourceIds(project: Project): Set<string> {
  const ids = new Set<string>();
  const add = (id: string | undefined): void => {
    if (id) ids.add(id);
  };
  for (const type of project.database.farmBuildingTypes ?? []) {
    for (const level of type.levels) {
      add(level.graphicResourceId);
      for (const resourceId of Object.values(level.orientationGraphicResourceIds ?? {})) add(resourceId);
    }
  }
  for (const type of project.database.homeDecorationTypes ?? []) {
    add(type.graphicResourceId);
    for (const resourceId of Object.values(type.orientationGraphicResourceIds ?? {})) add(resourceId);
  }
  return ids;
}

/**
 * 쓰이는 타일셋의 이식 소스 칩셋 중, 그 소스가 이식하는 칸(targetTile)이 프로젝트 어디에도(맵 칸·이벤트 명령·DB — 타일셋·자산 밖의 모든 수)
 * 안 나오는 것. 씬은 이것을 싣지 않는다 — 개별 이식 단위로 판정해, 타일셋에 이식 칸이 몇 개만 쓰여도 쓰지 않는 1,300여 장의
 * 버들항 기물 PNG(assets/beodeul-objects)가 한꺼번에 부팅·내보내기에 실려 429 차단을 유발하지 않게 한다(2026-11-29).
 * 편집 중 새 이식 칸을 처음 칠하면 EditScene 이 ensureBundledProjectTextures 로 그때 싣는다.
 */
const unusedGraftSourceCache = new WeakMap<Project, Set<string>>();

export function unusedGraftSourceTextureKeysForProject(project: Project): ReadonlySet<string> {
  const cached = unusedGraftSourceCache.get(project);
  if (cached) return cached;
  const result = unusedGraftSourceTextureKeys(project, collectPlayReferencedStrings(project));
  unusedGraftSourceCache.set(project, result);
  return result;
}

export function unusedGraftSourceTextureKeys(project: Project, strings: ReadonlySet<string>): Set<string> {
  const numbers = new Set<number>();
  collectProjectNumbers({ ...project, tilesets: {}, assets: {}, resourceProfiles: [] }, numbers);
  const hasPending = hasPendingDefaultTilesets(project.tilesets);
  const referencedTilesets: TilesetDef[] = [];
  for (const id of Object.keys(project.tilesets)) {
    if (!strings.has(id)) continue;
    if (hasPending && pendingDefaultTilesetBuilder(project.tilesets, id)) continue;
    const tileset = project.tilesets[id];
    if (!tileset) continue;
    referencedTilesets.push(tileset);
    for (const strip of tileset.animationStrips ?? []) {
      const members: number[] = [strip.baseTile];
      if (strip.tailTile !== undefined) {
        for (let frame = 1; frame < strip.frames; frame += 1) members.push(strip.tailTile + frame - 1);
      } else {
        for (let frame = 1; frame < strip.frames; frame += 1) members.push(strip.baseTile + frame);
      }
      if (!members.some((tileId) => numbers.has(tileId))) continue;
      for (const tileId of members) numbers.add(tileId);
    }
  }
  const outside = new Set<string>();
  collectProjectStrings({ ...project, resourceProfiles: [], tilesets: {} }, outside);
  const keep = new Set<string>();
  const candidates = new Set<string>();
  for (const tileset of referencedTilesets) {
    if (tileset.image?.type === "bundled") keep.add(tileset.image.id);
    const grafts = activeTileGrafts(tileset);
    for (const graft of grafts) (numbers.has(graft.targetTile) ? keep : candidates).add(graft.sourceChipset);
  }
  for (const key of keep) candidates.delete(key);
  for (const key of outside) candidates.delete(key);
  return candidates;
}

type GraftUseIndex = {
  readonly graftsRef: unknown;
  readonly graftsLength: number;
  readonly sources: readonly string[];
  readonly tileToSource: ReadonlyMap<number, string>;
  readonly stripFramesByTile: ReadonlyMap<number, readonly number[]>;
};
const graftUseCache = new WeakMap<object, GraftUseIndex>();

function graftUseIndexForTileset(tileset: TilesetDef): GraftUseIndex {
  const graftsRef = tileset.tileGrafts;
  const graftsLength = graftsRef?.length ?? 0;
  let entry = graftUseCache.get(tileset);
  if (!entry || entry.graftsRef !== graftsRef || entry.graftsLength !== graftsLength) {
    const tileToSource = new Map<number, string>();
    const sourceSet = new Set<string>();
    for (const graft of activeTileGrafts(tileset)) {
      if (!BUNDLED_CHIPSET_TEXTURE_KEYS.has(graft.sourceChipset)) continue;
      tileToSource.set(graft.targetTile, graft.sourceChipset);
      sourceSet.add(graft.sourceChipset);
    }
    const stripFramesByTile = new Map<number, number[]>();
    for (const strip of tileset.animationStrips ?? []) {
      const members: number[] = [strip.baseTile];
      if (strip.tailTile !== undefined) {
        for (let frame = 1; frame < strip.frames; frame += 1) members.push(strip.tailTile + frame - 1);
      } else {
        for (let frame = 1; frame < strip.frames; frame += 1) members.push(strip.baseTile + frame);
      }
      if (members.length < 2) continue;
      for (let i = 0; i < members.length; i += 1) {
        const frame = members[i]!;
        let list = stripFramesByTile.get(frame);
        if (!list) { list = []; stripFramesByTile.set(frame, list); }
        for (let j = 0; j < members.length; j += 1) list.push(members[j]!);
      }
    }
    entry = { graftsRef, graftsLength, sources: [...sourceSet], tileToSource, stripFramesByTile };
    graftUseCache.set(tileset, entry);
  }
  return entry;
}

/**
 * 이 맵이 타일셋의 이식 칸을 쓰는데 그 이식의 번들 소스 칩셋이 아직 씬에 없는가 — 편집 중 이식 칸을 처음 칠했을 때
 * EditScene 이 ensureBundledProjectTextures 를 부를지 정한다(unusedGraftSourceTextureKeys 가 부팅에서 뺀 것을 그때 싣는다).
 */
export function mapNeedsUnloadedGraftSources(map: GameMap, tileset: TilesetDef, loaded: (textureKey: string) => boolean): boolean {
  return unloadedGraftSourcesForMap(map, tileset, loaded).length > 0;
}

/** 맵이 쓰는 이식 칸 가운데 소스 칩셋이 아직 안 실린 것들의 소스 키(중복 없음). */
export function unloadedGraftSourcesForMap(map: GameMap, tileset: TilesetDef, loaded: (textureKey: string) => boolean): string[] {
  const { sources, tileToSource, stripFramesByTile } = graftUseIndexForTileset(tileset);
  if (sources.length === 0) return [];
  // 맵에 실제로 놓인 타일의 이식 소스만 먼저 추린 뒤 loaded() 를 호출한다 — 버들항처럼 소스 1,778개인
  // 타일셋에서 매 칠하기마다 scene.textures.exists() 를 3,556번 호출하는 비용(25ms)을 0~10회로 줄인다.
  const usedSources = new Set<string>();
  const addTile = (tile: number): void => {
    if (tile < 0) return;
    const source = tileToSource.get(tile);
    if (source !== undefined) usedSources.add(source);
    const stripFrames = stripFramesByTile.get(tile);
    if (stripFrames) {
      for (let i = 0; i < stripFrames.length; i += 1) {
        const s = tileToSource.get(stripFrames[i]!);
        if (s !== undefined) usedSources.add(s);
      }
    }
  };
  const scanArray = (arr: readonly number[] | undefined): void => {
    if (!arr) return;
    for (let i = 0; i < arr.length; i += 1) addTile(arr[i]!);
  };
  const scanStacks = (stacks: Record<string, readonly number[]> | undefined): void => {
    if (!stacks) return;
    for (const key in stacks) {
      if (Object.prototype.hasOwnProperty.call(stacks, key)) scanArray(stacks[key]);
    }
  };
  scanArray(map.lowerTiles);
  scanArray(map.upperTiles);
  scanArray(map.lowerOverlayTiles);
  scanArray(map.upperOverlayTiles);
  scanStacks(map.lowerTileStacks);
  scanStacks(map.upperTileStacks);
  for (const event of map.events ?? []) {
    for (const page of event.pages ?? []) {
      const tileId = (page.graphic as { readonly tileId?: number } | undefined)?.tileId;
      if (typeof tileId === "number") addTile(tileId);
    }
  }
  if (usedSources.size === 0) return [];
  const missing: string[] = [];
  for (const source of usedSources) {
    if (!loaded(source) && !loaded(rawChipsetTextureKey(source))) missing.push(source);
  }
  return missing;
}

const BUNDLED_CHIPSET_BY_KEY: ReadonlyMap<string, BundledImageAsset> = new Map(
  [...BUNDLED_EASYRPG_CHIPSET_ASSETS, ...BUNDLED_REFERENCE_CHIPSET_ASSETS].map((asset) => [asset.textureKey, asset] as const),
);
const BUNDLED_CHIPSET_TEXTURE_KEYS: ReadonlySet<string> = new Set(BUNDLED_CHIPSET_BY_KEY.keys());

function collectProjectNumbers(value: unknown, out: Set<number>): void {
  if (typeof value === "number") { out.add(value); return; }
  if (value === null || typeof value !== "object") return;
  if (Array.isArray(value)) {
    for (let i = 0; i < value.length; i += 1) {
      const item = value[i];
      if (typeof item === "number") out.add(item);
      else if (item !== null && typeof item === "object") collectProjectNumbers(item, out);
    }
    return;
  }
  const record = value as Record<string, unknown>;
  for (const key in record) {
    if (!Object.prototype.hasOwnProperty.call(record, key)) continue;
    const child = record[key];
    if (typeof child === "number") out.add(child);
    else if (child !== null && typeof child === "object") collectProjectNumbers(child, out);
  }
}

const MAP_NUMERIC_ONLY_PLAY_KEYS = new Set([
  "lowerTiles",
  "upperTiles",
  "lowerTileStacks",
  "upperTileStacks",
  "lowerOverlayTiles",
  "upperOverlayTiles",
  "shadowBits",
  // 아래 편집·레이아웃 메타 필드는 런타임 에셋 ID 를 담지 않는다 — 36맵·수천 배치 프로젝트에서
  // collectPlayStrings 가 structurePlacements[].before 배열을 재귀 순회하던 수백 ms 병목을 제거한다.
  "structurePlacements",
  "doodadGroups",
  "relief",
  "terrainDesign",
  "layoutPlan",
  "planningItems",
]);

const TILESET_NUMERIC_ONLY_PLAY_KEYS = new Set([
  "passability",
  "priority",
  "terrain",
]);

const tilesetPlayStringCache = new WeakMap<object, readonly string[]>();
const eventsPlayStringCache = new WeakMap<object, { readonly length: number; readonly strings: readonly string[] }>();

function collectProjectStrings(value: unknown, out: Set<string>, parentKey = ""): void {
  collectPlayStrings(value, out, parentKey);
}

/**
 * 플레이 부팅이 실제로 읽는 문자열.
 * 리소스 프로필과, 어떤 맵도 가리키지 않는 타일셋 카탈로그는 제외한다.
 */
export function collectPlayReferencedStrings(project: Project): Set<string> {
  const strings = new Set<string>();
  // 기본 DB 136명 전체 배우를 무조건 순회하면 미사용 캐릭셋 15종+포즈 시트 32장이 부팅에 전부 실린다.
  // 파티·맵 이벤트·공통 이벤트·트룹·시스템 등에서 실제 도달 가능한 배우만 문자열 수집에 포함한다.
  const dbWithoutActors = project.database ? { ...project.database, actors: [] } : project.database;
  collectProjectStrings({ ...project, resourceProfiles: [], tilesets: {}, database: dbWithoutActors }, strings);
  const reachableActors = reachableActorIdSet(project, strings);
  for (const actor of project.database?.actors ?? []) {
    if (reachableActors.has(actor.id)) collectProjectStrings(actor, strings, "actors");
  }
  for (const id of Object.keys(project.tilesets)) {
    if (!strings.has(id)) continue;
    const tileset = project.tilesets[id];
    if (!tileset) continue;
    const immutable = isStoreOwnedEntry(tileset) || Object.isFrozen(tileset) || isFreshBundledTileset(tileset);
    if (immutable) {
      let cached = tilesetPlayStringCache.get(tileset);
      if (!cached) {
        const local = new Set<string>();
        collectProjectStrings(tileset, local, "__tileset__");
        cached = [...local];
        tilesetPlayStringCache.set(tileset, cached);
      }
      for (let i = 0; i < cached.length; i += 1) strings.add(cached[i]!);
    } else {
      collectProjectStrings(tileset, strings, "__tileset__");
    }
  }
  return strings;
}

function collectPlayStrings(value: unknown, out: Set<string>, parentKey: string): void {
  if (typeof value === "string") {
    out.add(value);
    return;
  }
  if (value === null || typeof value !== "object") return;
  if (Array.isArray(value)) {
    for (let i = 0; i < value.length; i += 1) {
      const item = value[i];
      if (typeof item === "string") out.add(item);
      else if (item !== null && typeof item === "object") collectPlayStrings(item, out, "");
    }
    return;
  }
  const record = value as Record<string, unknown>;
  const isMapDictionary = parentKey === "maps";
  for (const childKey in record) {
    if (!Object.prototype.hasOwnProperty.call(record, childKey)) continue;
    const child = record[childKey];
    if (isMapDictionary) {
      // Keys in project.maps are arbitrary user map IDs (e.g. "terrain", "priority", "uploaded"); never drop a map entry by key name.
      if (child !== null && typeof child === "object") collectPlayStrings(child, out, "__map__");
      continue;
    }
    if (parentKey === "assets" && childKey === "uploaded") continue;
    // 적·종족 도감의 필드 그림 id. 전투 초상은 전투 DOM 이 그때 받고,
    // 맵에 깔린 스폰만 fieldSpawnMonsterResourceIds 가 다시 넣는다.
    if (childKey === "monsterResourceId" && typeof child === "string") continue;
    if (parentKey === "__map__" && MAP_NUMERIC_ONLY_PLAY_KEYS.has(childKey)) continue;
    if (parentKey === "__map__" && childKey === "events" && Array.isArray(child)) {
      const canCacheEvents = isStoreOwnedEntry(value) || isStoreOwnedEntry(child) || Object.isFrozen(child);
      if (canCacheEvents) {
        let cached = eventsPlayStringCache.get(child);
        if (!cached || cached.length !== child.length) {
          const local = new Set<string>();
          collectPlayStrings(child, local, "events");
          cached = { length: child.length, strings: [...local] };
          eventsPlayStringCache.set(child, cached);
        }
        for (let i = 0; i < cached.strings.length; i += 1) out.add(cached.strings[i]!);
      } else {
        collectPlayStrings(child, out, "events");
      }
      continue;
    }
    if (parentKey === "__tileset__" && TILESET_NUMERIC_ONLY_PLAY_KEYS.has(childKey) && Array.isArray(child)) continue;
    if (typeof child === "string") out.add(child);
    else if (child !== null && typeof child === "object") collectPlayStrings(child, out, childKey);
  }
}

/** defaultFieldSpawnGraphic 과 같은 적 선택. 이벤트 생성 전에 그 그림만 미리 싣는다. */
function fieldSpawnMonsterResourceIds(project: Project): readonly string[] {
  const ids: string[] = [];
  for (const map of Object.values(project.maps)) {
    for (const spawn of map.fieldSpawns ?? []) {
      const troop = project.database.troops.find((entry) => entry.id === spawn.troopId);
      const firstEnemyId = troop?.members?.find((member) => member.hidden !== true)?.enemyId ?? troop?.enemyIds?.[0];
      const resourceId = project.database.enemies.find((enemy) => enemy.id === firstEnemyId)?.monsterResourceId;
      if (resourceId) ids.push(resourceId);
    }
  }
  return ids;
}

function registerCharsetTextureFrames(
  texture: Phaser.Textures.Texture,
  cellWidth: number = CHARSET_FRAME_WIDTH,
  cellHeight: number = CHARSET_FRAME_HEIGHT,
): void {
  for (let frameIndex = 0; frameIndex < CHARSET_FRAME_COUNT; frameIndex += 1) {
    const column = frameIndex % CHARSET_SHEET_COLUMNS;
    const row = Math.floor(frameIndex / CHARSET_SHEET_COLUMNS);
    texture.add(
      frameIndex,
      0,
      column * cellWidth,
      row * cellHeight,
      cellWidth,
      cellHeight
    );
  }
}

export function rawCharsetTextureKey(textureKey: string): string {
  return `${textureKey}${RAW_CHARSET_TEXTURE_SUFFIX}`;
}

function isExtraBundledLoadKey(fileKey: string): boolean {
  return (
    EXTRA_BUNDLED_IMAGE_ASSETS.some(
      (asset) =>
        asset.textureKey === fileKey ||
        rawCharsetTextureKey(asset.textureKey) === fileKey ||
        rawChipsetTextureKey(asset.textureKey) === fileKey
    ) || FARMING_CROP_SPRITE_ASSETS.some((asset) => asset.id === fileKey)
  );
}

function registerTileFrames(
  scene: Phaser.Scene,
  textureKey: string,
  frameCount: number = TILE_FRAME_COUNT,
  tileSize = bundledChipsetTileSize(textureKey),
  tilesPerRow = bundledChipsetTilesPerRow(textureKey),
): void {
  const quarterSize = tileSize / 2;
  const quarters = [
    { name: "nw", dx: 0, dy: 0 },
    { name: "ne", dx: quarterSize, dy: 0 },
    { name: "sw", dx: 0, dy: quarterSize },
    { name: "se", dx: quarterSize, dy: quarterSize },
  ] as const;
  const tex = scene.textures.get(textureKey);
  applyRememberedChipsetBands(tex);
  if (frameCount > LAZY_TILE_FRAME_THRESHOLD) {
    installLazyTileFrames(tex, frameCount, tileSize, tilesPerRow);
    return;
  }
  // 배열 includes 는 칸 수의 제곱이다 — 2,400칸 시트 하나에 90ms 를 썼다(2026-10-29).
  const existing = new Set(tex.getFrameNames());
  // 마지막 프레임까지 이미 있으면 완료 — 확장 타일셋(frameCount > 480)은 확장분만 이어서 등록한다.
  if (existing.has("tile_0") && existing.has("tile_0_nw") && existing.has(`tile_${frameCount - 1}_se`)) return;
  for (let i = 0; i < frameCount; i++) {
    const origin = frameOriginForTexture(tex, i, tilesPerRow, tileSize);
    if (!existing.has(`tile_${i}`)) {
      tex.add(`tile_${i}`, origin.sourceIndex, origin.x, origin.y, tileSize, tileSize);
    }
    for (const quarter of quarters) {
      const frameName = `tile_${i}_${quarter.name}`;
      if (!existing.has(frameName)) {
        tex.add(frameName, origin.sourceIndex, origin.x + quarter.dx, origin.y + quarter.dy, quarterSize, quarterSize);
      }
    }
  }
}

export function chipsetAnimationKey(textureKey: string, animationKey: string): string {
  return textureKey === TEX_TILESET ? animationKey : `${textureKey}:${animationKey}`;
}

function registerTileAnimations(scene: Phaser.Scene, textureKeys: readonly string[]): void {
  for (const textureKey of textureKeys) {
    if (!scene.textures.exists(textureKey) || bundledChipsetTileSize(textureKey) !== TILE_SIZE) continue;
    registerTileAnimationsForTexture(scene, textureKey);
  }
}

function registerTileAnimationsForTexture(scene: Phaser.Scene, textureKey: string): void {
  if (
    textureKey === CASTLE_TILESET_TEXTURE_KEY ||
    textureKey.startsWith(`${CASTLE_TILESET_TEXTURE_KEY}__`) ||
    textureKey === CASTLE_REFERENCE_TILESET_TEXTURE_KEY ||
    textureKey === LPC_WOODEN_FURNITURE_TILESET_TEXTURE_KEY ||
    textureKey === LPC_WOODEN_FURNITURE_16_TEXTURE_KEY
  ) return;
  const texture = scene.textures.get(textureKey);
  for (const strip of CHIPSET_ANIMATION_STRIPS) {
    // 물·폭포 스트립은 EasyRPG 480칸 배치(최대 tile_214)를 전제한다. 그보다 작은 부품 시트
    // (선별 소품 84칸·마을 부품 180칸·나무 윗단 180칸·잔디 사선 10칸)는 그 프레임을 등록하지 않으므로
    // 만들면 Phaser 가 'has no frame' 경고를 스트립마다 낸다. 실측 2026-09-26: 새 프로젝트에서 약 400건.
    if (!strip.frames.every((frame) => texture.has(`tile_${frame}`))) continue;
    const stripKey = chipsetAnimationKey(textureKey, strip.key);
    if (scene.anims.exists(stripKey)) continue;
    const frameRate = strip.fps > 0 ? strip.fps : CHIPSET_ANIMATION_FPS;
    scene.anims.create({
      key: stripKey,
      frames: strip.frames.map((frame) => ({ key: textureKey, frame: `tile_${frame}` })),
      frameRate,
      repeat: -1,
    });
    for (const quarter of TILE_QUARTERS) {
      const key = chipsetAnimationKey(textureKey, `${strip.key}_${quarter.name}`);
      if (scene.anims.exists(key)) continue;
      scene.anims.create({
        key,
        frames: strip.frames.map((frame) => ({ key: textureKey, frame: `tile_${frame}_${quarter.name}` })),
        frameRate,
        repeat: -1,
      });
    }
  }
}

export function tileSourceXY(index: number, tilesPerRow: number = TILES_PER_ROW, tileSize: number = TILE_SIZE): { sx: number; sy: number } {
  if (index < 0) return { sx: 0, sy: 0 };
  const col = index % tilesPerRow;
  const row = Math.floor(index / tilesPerRow);
  return { sx: col * tileSize, sy: row * tileSize };
}

export function spriteFrameIndex(dir: number, frm: number): number {
  return dir * SPRITE_COLS + frm;
}
