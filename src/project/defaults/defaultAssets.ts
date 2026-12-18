import {ATLAS_CARTOGRAPHY_TEXTURE, createAtlasCartographyTileset, ensureAtlasCartographyReferences} from "./atlasCartography";
import { WORLDMAP_SELECTED_TEXTURE, createWorldmapSelectedTileset, ensureWorldmapSelectedTileset } from "./worldmapSelected";
import { WORLDMAP_AUTHORING_TEXTURE, WORLDMAP_AUTHORING_ID, createWorldmapAuthoringTileset, ensureWorldmapAuthoringBrushes } from './worldmapAuthoring';
import { BEODEUL_CITY_TEXTURE, createBeodeulCityTileset, ensureBeodeulCityReferences, ensureBeodeulCityTileset, beodeulCityBundledReferenceDocuments } from "./beodeulCity";
import {ensureBeodeulFacilityKits} from './beodeulFacilities';
import {BEODEUL_ORGANIC_TEXTURE,createBeodeulOrganicTileset,ensureBeodeulOrganicTileset,ensureBeodeulOrganic} from './beodeulOrganic';
import { ensureBeodeulFantasy } from "./beodeulFantasy";
import { ensureBeodeulPlaceableObjects, upgradeBeodeulCrateStackGrafts } from "./beodeulPlaceableObjects";
import {BEODEUL_FORMS_TEXTURE,createBeodeulFormsTileset,ensureBeodeulFormsTileset,ensureBeodeulForms} from './beodeulForms';
import {BEODEUL_REVIEWED_TEXTURE,createBeodeulReviewedTileset,ensureBeodeulReviewedTileset,ensureBeodeulReviewed} from './beodeulReviewed';
import {BEODEUL_MASSING_TEXTURE,createBeodeulMassingTileset,ensureBeodeulMassingTileset,ensureBeodeulMassing} from './beodeulMassing';
import { BEODEUL_DOOR_TEXTURE, createBeodeulDoorTileset, ensureBeodeulDoorReferences } from "./beodeulDoor";
import { BEODEUL_GROUND_TEXTURE, createBeodeulGroundTileset, ensureBeodeulGroundReferences } from "./beodeulGround";
import { BEODEUL_FOREST_TRUNKS_TEXTURE, createBeodeulForestTrunksTileset } from "./beodeulForestTrunks";
import { BEODEUL_NATURE_TEXTURE, createBeodeulNatureTileset } from "./beodeulNature";
import { BEODEUL_WARM_TREES_TEXTURE, createBeodeulWarmTreesTileset } from './beodeulWarmTrees';
import { BEODEUL_ARCHITECTURE_TEXTURE, createBeodeulArchitectureTileset, ensureBeodeulArchitectureTileset } from './beodeulArchitecture';
import { JOSEON_BARAM_TEXTURE, createJoseonBaramTileset, ensureJoseonBaramReferences, ensureJoseonBaramTileset, joseonBaramBundledReferenceDocuments } from "./joseonBaram";
import { MODERN_CITY_TEXTURE, createModernCityTileset, ensureModernCityReferences, ensureModernCityTileset, modernCityBundledReferenceDocuments } from "./modernCity";
import { JP_CITY_TEXTURE, createJpCityTileset, ensureJpCityReferences, ensureJpCityTileset, jpCityBundledReferenceDocuments } from "./jpCity";
import { WIZARDING_WORLD_TEXTURE, createWizardingWorldTileset, ensureWizardingWorldReferences, ensureWizardingWorldTileset, wizardingWorldBundledReferenceDocuments } from "./wizardingWorld";
import { PIRATE_ISLES_TEXTURE, createPirateIslesTileset, ensurePirateIslesReferences, ensurePirateIslesTileset, pirateIslesBundledReferenceDocuments } from "./pirateIsles";
import { SENGOKU_EDO_TEXTURE, createSengokuEdoTileset, ensureSengokuEdoReferences, ensureSengokuEdoTileset, sengokuEdoBundledReferenceDocuments } from "./sengokuEdo";
import { MURIM_WUXIA_TEXTURE, createMurimWuxiaTileset, ensureMurimWuxiaReferences, ensureMurimWuxiaTileset, murimWuxiaBundledReferenceDocuments } from "./murimWuxia";
import { SKY_ISLAND_TEXTURE, createSkyIslandTileset, ensureSkyIslandReferences, ensureSkyIslandTileset, skyIslandBundledReferenceDocuments } from "./skyIsland";
import { BEODEUL_WAVE_PLACES_TEXTURE, beodeulWavePlacesBundledReferenceDocuments, createBeodeulWavePlacesTileset, ensureBeodeulWavePlacesReferences, ensureBeodeulWavePlacesTileset } from "./beodeulWavePlaces";
import { STEAMPUNK_CITY_TEXTURE, createSteampunkCityTileset, ensureSteampunkCityReferences, ensureSteampunkCityTileset, steampunkCityBundledReferenceDocuments } from "./steampunkCity";
import { CYBERPUNK_CITY_TEXTURE, createCyberpunkCityTileset, ensureCyberpunkCityReferences, ensureCyberpunkCityTileset, cyberpunkCityBundledReferenceDocuments } from "./cyberpunkCity";
import { FARM_VALLEY_TEXTURE, createFarmValleyTileset, ensureFarmValleyReferences, ensureFarmValleyTileset, farmValleyBundledReferenceDocuments } from "./farmValley";
import { WILD_FRONTIER_TEXTURE, createWildFrontierTileset, ensureWildFrontierReferences, ensureWildFrontierTileset, wildFrontierBundledReferenceDocuments } from "./wildFrontier";
import { HUNTER_GATE_TEXTURE, createHunterGateTileset, ensureHunterGateReferences, ensureHunterGateTileset, hunterGateBundledReferenceDocuments } from "./hunterGate";
import { OCCULT_ZOMBIE_TEXTURE, createOccultZombieTileset, ensureOccultZombieReferences, ensureOccultZombieTileset, occultZombieBundledReferenceDocuments } from "./occultZombie";
import { MODERN_CAMPUS_TEXTURE, createModernCampusTileset, ensureModernCampusReferences, ensureModernCampusTileset, modernCampusBundledReferenceDocuments } from "./modernCampus";
import { SF_STATION_TEXTURE, createSfStationTileset, ensureSfStationReferences, ensureSfStationTileset, sfStationBundledReferenceDocuments } from "./sfStation";
import { WASTELAND_RUINS_TEXTURE, createWastelandRuinsTileset, ensureWastelandRuinsReferences, ensureWastelandRuinsTileset, wastelandRuinsBundledReferenceDocuments } from "./wastelandRuins";
import { GOTHIC_MANOR_TEXTURE, createGothicManorTileset, ensureGothicManorReferences, ensureGothicManorTileset, gothicManorBundledReferenceDocuments } from "./gothicManor";
import { PREHISTORIC_TEXTURE, createPrehistoricTileset, ensurePrehistoricReferences, ensurePrehistoricTileset, prehistoricBundledReferenceDocuments } from "./prehistoric";
import { DESERT_EAST_TEXTURE, createDesertEastTileset, ensureDesertEastReferences, ensureDesertEastTileset, desertEastBundledReferenceDocuments } from "./desertEast";
import { SNOW_NORTH_TEXTURE, createSnowNorthTileset, ensureSnowNorthReferences, ensureSnowNorthTileset, snowNorthBundledReferenceDocuments } from "./snowNorth";
import { createEmeraldMonsterKitTileset, emeraldMonsterKitBundledReferenceDocuments, ensureEmeraldMonsterKitTileset, isEmeraldMonsterKitTexture } from "./emeraldMonsterKit";
import { createMonsterKitTileset, ensureMonsterKitTileset, isMonsterKitTexture, monsterKitBundledReferenceDocuments } from "./monsterKit";
import { removeLegacyStairEntranceReferences } from "./legacyStairEntranceCleanup";
import { ATLAS_VEHICLES_TEXTURE, createAtlasVehiclesTileset, ensureAtlasVehiclesReferences } from "./atlasVehicles";
import { ATLAS_BIOME_INTERIOR_TEXTURE, createAtlasBiomeInteriorTileset, ensureAtlasBiomeInteriorCurrent, atlasBiomeInteriorBundledReferenceDocuments } from "./atlasBiomeInterior";
import { BUNDLED_JSON_KEYS, BUNDLED_LOOK_JSON_KEYS, bundledJsonKeyForTexture, bundledJsonLoaded, bundledLookJsonLoaded, preloadBundledJson, preloadBundledLookJson, type BundledJsonKey, type BundledJsonProgress } from "./bundledJson";
import type { TilesetReferenceCategory } from "../tilesetReferences";
import type { AssetSet, GameMap, PassFlag, ResourceKind, ResourceProfile, SpriteDef, TilesetDef } from "../types";
import { CC0_ICON_ASSETS } from "@/assets/cc0IconAssets";
import { CC0_AUDIO_ASSETS } from "@/assets/cc0AudioAssets";
import { OPRN_BGM_ASSETS } from "@/assets/oprnBgmAssets";
import { WORLDMAP_BGM_ASSETS } from "@/assets/worldmapBgmAssets";
import { BUNDLED_EASYRPG_CHARSET_ASSETS, BUNDLED_EASYRPG_CHIPSET_ASSETS, bundledChipsetSheetHeight, bundledChipsetTilesPerRow, bundledChipsetTileSize, bundledEasyRpgTilesetId } from "@/assets/bundled";
import { EASYRPG_RTP_ASSETS } from "@/assets/easyrpgRtp";
import { AUTHORABLE_FACESET_FACE_ASSETS, GENERATED_FACESET_FACE_IDS, LEGACY_FACESET_SHEET_IDS } from "@/assets/facesetFaceAssets";
import { isRetiredResourceId } from "@/assets/retiredAssets";
import previousFaceNames from "@/assets/previousFaceReferenceNames.json" with { type: "json" };
import { FACE_IMAGE_SIZE } from "@/assets/resourceSlicing";
import { getResourceProfileSpec } from "@/project/resourceProfiles";
import { refreshMvPackGuide } from "@/project/rpgmakerMv/refreshGuide";
import { applyCombinedTownHarness, applyEasyRpgThemeMetadataPacks, ensureTilesetHarnesses } from "@/project/tilesetHarness";
import { bundledAssetRef, COMBINED_TOWN_TILESET_ID, COMBINED_TOWN_TILESET_NAME, COMBINED_TOWN_TILESET_TEXTURE_KEY, DEFAULT_EASYRPG_CHARSET_ID, DEFAULT_TILE_COUNT, DEFAULT_TILE_SIZE, DEFAULT_TILESET_ID, DEFAULT_TILESET_TEXTURE_KEY, DEFAULT_TILES_PER_ROW, LEGACY_RM_TILESET_ID, LEGACY_RM_TILESET_TEXTURE_KEY } from "./constants";
import { isSolidChipsetTile, isUpperChipsetTile, terrainTagForChipsetTile } from "./chipsetMapping";
import { EXTRA_LAYER_KEYS } from "@/project/mapLayers";
import { attachWorkshopTiles, detachWorkshopTiles } from "../workshopTiles";
import { hasPendingDefaultTilesets, pendingDefaultTilesetBuilder, registerLazyDefaultTileset } from "./lazyDefaultTilesets";
import { isFreshBundledTileset } from "../bundledTilesetLazy";

const DUNGEON_TILESET_ID = "easyrpg_chipset_dungeon";
const INTERIOR_TILESET_ID = "easyrpg_chipset_interior";

function passable(): PassFlag {
  return { up: true, down: true, left: true, right: true };
}

function solid(): PassFlag {
  return { up: false, down: false, left: false, right: false };
}

function isUpperTile(index: number): boolean {
  return isUpperChipsetTile(index);
}

function isSolidTile(index: number): boolean {
  return isSolidChipsetTile(index);
}

/** 새 프로젝트의 기본 타일셋 = 버들항(2026-09-30~). 합본 마을은 `combinedTownTileset()`. */
export function defaultTileset(): TilesetDef {
  return bundledEasyRpgTileset(bundledAssetForTextureKey(DEFAULT_TILESET_TEXTURE_KEY));
}

/** 합본 마을(EasyRPG CC0) — 예전 기본. 기존 프로젝트와 TILE.* 칸 번호가 이 타일셋을 가리킨다. */
export function combinedTownTileset(): TilesetDef {
  return makeBundledTileset(COMBINED_TOWN_TILESET_ID, COMBINED_TOWN_TILESET_NAME, COMBINED_TOWN_TILESET_TEXTURE_KEY);
}

function bundledAssetForTextureKey(textureKey: string): (typeof BUNDLED_EASYRPG_CHIPSET_ASSETS)[number] {
  const asset = BUNDLED_EASYRPG_CHIPSET_ASSETS.find((candidate) => candidate.textureKey === textureKey);
  if (!asset) throw new Error(`번들 칩셋 목록에 ${textureKey} 가 없습니다.`);
  return asset;
}

function makeBundledTileset(id: string, name: string, textureKey: string): TilesetDef {
  const count = DEFAULT_TILE_COUNT;
  const passability: PassFlag[] = [];
  const priority: ("lower" | "upper")[] = [];
  const terrain: number[] = [];
  const useBundledNumberDefaults = textureKey === COMBINED_TOWN_TILESET_TEXTURE_KEY;
  for (let index = 0; index < count; index++) {
    passability.push(useBundledNumberDefaults && isSolidTile(index) ? solid() : passable());
    priority.push(useBundledNumberDefaults && isUpperTile(index) ? "upper" : "lower");
    terrain.push(useBundledNumberDefaults ? terrainTagForChipsetTile(index) : 0);
  }
  const tileset: TilesetDef = {
    id,
    name,
    image: bundledAssetRef(textureKey),
    kind: "rpg2k",
    tileSize: DEFAULT_TILE_SIZE,
    tilesPerRow: DEFAULT_TILES_PER_ROW,
    count,
    passability,
    priority,
    terrain,
    tileMeta: Array.from({ length: count }, () => ({
      label: "",
      description: "",
    })),
    tileGroups: [],
  };
  applyCombinedTownHarness(tileset);
  return tileset;
}

const bundledReferenceSourceCache = new Map<string, string | null>();
function bundledReferenceSourceOwnerId(asset: (typeof BUNDLED_EASYRPG_CHIPSET_ASSETS)[number]): string | null {
  const id = bundledTilesetIdForAsset(asset);
  const cached = bundledReferenceSourceCache.get(id);
  if (cached !== undefined) return cached;
  // 대형 정의 JSON 을 읽는 18개 호스트 타일셋은 참고문서 소유자 자체이며 referenceSourceTilesetId 를 쓰지 않는다.
  if (bundledJsonKeyForTexture(asset.textureKey) !== undefined) {
    bundledReferenceSourceCache.set(id, null);
    return null;
  }
  const owner = bundledEasyRpgTileset(asset).referenceSourceTilesetId ?? null;
  bundledReferenceSourceCache.set(id, owner);
  return owner;
}

export function defaultTilesets(onlyIds?: Iterable<string>): Record<string, TilesetDef> {
  if (onlyIds !== undefined) {
    const wanted = new Set<string>();
    const queue = [...onlyIds];
    while (queue.length > 0) {
      const id = queue.shift()!;
      if (wanted.has(id)) continue;
      wanted.add(id);
      const asset = bundledAssetForTilesetId(id);
      if (!asset) continue;
      const ownerId = bundledReferenceSourceOwnerId(asset);
      if (ownerId && !wanted.has(ownerId)) queue.push(ownerId);
    }
    const tilesets: Record<string, TilesetDef> = {};
    for (const id of wanted) {
      const asset = bundledAssetForTilesetId(id);
      if (asset) registerLazyDefaultTileset(tilesets, id, () => bundledEasyRpgTileset(asset));
    }
    if (Object.keys(tilesets).length > 0) return tilesets;
  }
  // 기본(버들항)이 맨 앞이고 합본 마을은 번들 목록에서 이어서 들어간다 — 기존 프로젝트가 계속 쓰는 타일셋이다.
  // 각 자리는 처음 읽힐 때만 사본을 만든다(lazyDefaultTilesets.ts) — 키 순서·값·대입·삭제는 즉시 생성과 같다.
  const tilesets: Record<string, TilesetDef> = {};
  registerLazyDefaultTileset(tilesets, DEFAULT_TILESET_ID, () => defaultTileset());
  const seen = new Set<string>([DEFAULT_TILESET_ID]);
  for (const asset of BUNDLED_EASYRPG_CHIPSET_ASSETS) {
    const id = bundledTilesetIdForAsset(asset);
    if (seen.has(id)) continue;
    seen.add(id);
    registerLazyDefaultTileset(tilesets, id, () => bundledEasyRpgTileset(asset));
  }
  return tilesets;
}

/**
 * 번들 타일셋 하나만 새로 만든다 — `defaultTilesets()[id]` 와 같은 값이지만 나머지를 만들지 않는다.
 * 번들에 없는 id 면 아무것도 만들지 않고 undefined 다.
 *
 * 왜(2026-10-14 실측, 번들 타일셋 30+개 · 데이터 55MB): 모듈 평가 때 `defaultTilesets()[한 id]` 로 시트 하나의 모양만 읽던 곳이
 * 전부(3~9MB 짜리 복제 수십 개, 0.6s)를 만들어 버렸다. 그 id(EasyRPG 실내)는 2026-10-07 부터 번들에도 없어 결과는 늘 undefined 였다.
 */
export function bundledTilesetById(id: string): TilesetDef | undefined {
  if (id === DEFAULT_TILESET_ID) return defaultTileset();
  for (const asset of BUNDLED_EASYRPG_CHIPSET_ASSETS) {
    if (bundledTilesetIdForAsset(asset) === id) return bundledEasyRpgTileset(asset);
  }
  return undefined;
}

function bundledAssetForTilesetId(id: string): (typeof BUNDLED_EASYRPG_CHIPSET_ASSETS)[number] | undefined {
  if (id === DEFAULT_TILESET_ID) return bundledAssetForTextureKey(DEFAULT_TILESET_TEXTURE_KEY);
  return BUNDLED_EASYRPG_CHIPSET_ASSETS.find((asset) => bundledTilesetIdForAsset(asset) === id);
}

/**
 * 번들 타일셋 id 의 정의를 지금 동기 읽기 없이 만들 수 있는가. 번들 id 가 아니면 undefined.
 * 저장 보기(bundledTilesetDiff.ts)는 이것이 true 일 때만 번들 정의와 비교한다 — 편집기에서 동기 XHR 을 부르지 않는다.
 */
export function bundledTilesetDefinitionReady(id: string): boolean | undefined {
  const asset = bundledAssetForTilesetId(id);
  if (!asset) return undefined;
  const key = bundledJsonKeyForTexture(asset.textureKey);
  return key === undefined || bundledJsonLoaded(key);
}

/** 번들 타일셋 id 들의 정의 JSON 을 읽어 둔다(차이로 저장한 프로젝트를 되돌리기 전에 await). 읽을 것이 없으면 null. */
export function preloadBundledTilesetDefinitions(ids: Iterable<string>, progress?: BundledJsonProgress): Promise<void> | null {
  const keys = new Set<BundledJsonKey>();
  for (const id of ids) {
    const asset = bundledAssetForTilesetId(id);
    const key = asset ? bundledJsonKeyForTexture(asset.textureKey) : undefined;
    if (key && !bundledJsonLoaded(key)) keys.add(key);
    if (key === "jpCityTileset" && !bundledJsonLoaded("jpCityStreetCatalog")) keys.add("jpCityStreetCatalog");
  }
  return keys.size > 0 ? preloadBundledJson([...keys], progress) : null;
}

/** 정의 JSON 을 지연으로 읽는 번들 칩셋 → 정의 없이 참고문서만 만드는 함수(새 사본의 referenceDocuments 와 같은 값). */
const REFERENCE_DOCS_WITHOUT_DEFINITION: Readonly<Record<string, () => TilesetReferenceCategory[]>> = {
  [JP_CITY_TEXTURE]: jpCityBundledReferenceDocuments,
  [BEODEUL_CITY_TEXTURE]: beodeulCityBundledReferenceDocuments,
  [MODERN_CITY_TEXTURE]: modernCityBundledReferenceDocuments,
  [JOSEON_BARAM_TEXTURE]: joseonBaramBundledReferenceDocuments,
  [ATLAS_BIOME_INTERIOR_TEXTURE]: atlasBiomeInteriorBundledReferenceDocuments,
  [WIZARDING_WORLD_TEXTURE]: wizardingWorldBundledReferenceDocuments,
  [GOTHIC_MANOR_TEXTURE]: gothicManorBundledReferenceDocuments,
  [PIRATE_ISLES_TEXTURE]: pirateIslesBundledReferenceDocuments,
  [SF_STATION_TEXTURE]: sfStationBundledReferenceDocuments,
  [WASTELAND_RUINS_TEXTURE]: wastelandRuinsBundledReferenceDocuments,
  [SENGOKU_EDO_TEXTURE]: sengokuEdoBundledReferenceDocuments,
  [MURIM_WUXIA_TEXTURE]: murimWuxiaBundledReferenceDocuments,
  [MODERN_CAMPUS_TEXTURE]: modernCampusBundledReferenceDocuments,
  [STEAMPUNK_CITY_TEXTURE]: steampunkCityBundledReferenceDocuments,
  [CYBERPUNK_CITY_TEXTURE]: cyberpunkCityBundledReferenceDocuments,
  [FARM_VALLEY_TEXTURE]: farmValleyBundledReferenceDocuments,
  [WILD_FRONTIER_TEXTURE]: wildFrontierBundledReferenceDocuments,
  [HUNTER_GATE_TEXTURE]: hunterGateBundledReferenceDocuments,
  [OCCULT_ZOMBIE_TEXTURE]: occultZombieBundledReferenceDocuments,
  [SNOW_NORTH_TEXTURE]: snowNorthBundledReferenceDocuments,
  [DESERT_EAST_TEXTURE]: desertEastBundledReferenceDocuments,
  [PREHISTORIC_TEXTURE]: prehistoricBundledReferenceDocuments,
  [SKY_ISLAND_TEXTURE]: skyIslandBundledReferenceDocuments,
  [BEODEUL_WAVE_PLACES_TEXTURE]: beodeulWavePlacesBundledReferenceDocuments,
};

/**
 * 번들 타일셋 id 의 «새 사본이 들고 태어나는» 참고문서 — `bundledTilesetById(id)?.referenceDocuments` 와 같은 값이다.
 * 로드는 저장본에서 뺀 번들 참고문서를 이것으로 되돌린다(installReferenceOwners.ts). 정의 JSON 이 큰 칩셋은 정의를 읽지 않고 만든다 —
 * 그래야 프로젝트를 여는 데 번들 정의 43MB 가 필요 없다(2026-10-20).
 */
export function bundledReferenceDocumentsById(id: string): TilesetDef["referenceDocuments"] | undefined {
  const asset = id === DEFAULT_TILESET_ID
    ? bundledAssetForTextureKey(DEFAULT_TILESET_TEXTURE_KEY)
    : BUNDLED_EASYRPG_CHIPSET_ASSETS.find((candidate) => bundledTilesetIdForAsset(candidate) === id);
  if (!asset) return undefined;
  const docs = REFERENCE_DOCS_WITHOUT_DEFINITION[asset.textureKey];
  if (docs) return docs();
  // 몬스터 수집 시트는 정의가 정적이지만 칸 표 복제가 로드마다 약 0.1s 였다(2026-10-20 프로파일) — 문서만 만든다.
  if (isMonsterKitTexture(asset.textureKey)) return monsterKitBundledReferenceDocuments(asset.textureKey);
  if (isEmeraldMonsterKitTexture(asset.textureKey)) return emeraldMonsterKitBundledReferenceDocuments(asset.textureKey);
  return bundledEasyRpgTileset(asset).referenceDocuments;
}

/**
 * 번들 타일셋 전부를 만들거나 맞추는 데 필요한 정의 JSON 을 읽어 둔다(편집기에서 새 프로젝트·첫 부팅 정규화 전에 await).
 * 이미 다 있으면(정적 출처 = 테스트·헤드리스·Electron 메인, 또는 읽기 끝) null 이다 — 그때는 await 하지 않아 로드 경로의 순서가 예전 그대로다.
 */
/**
 * `bundledEasyRpgTileset(asset)` 가 만드는 순정 정의가 `ensureBundledTilesets` 전체(칸 보강·하네스·참고문서 정리)를
 * 거친 뒤와 완전히 동일한 번들 타일셋 ID 집합 (`applyCustomChipsetMinimalHarness` 면제 테마 칩셋 16종).
 * 아직 깨어나지 않은 지연 기본 자리(`pendingDefaultTilesetBuilder`)가 이 집합에 속하면
 * 미리 읽기(`preloadBundledTilesetDefinitionsForNormalization`)와 정규화(`ensureBundledTilesets`) 모두
 * getter 를 깨우지 않고 그대로 지연 상태로 유지한다.
 */
const SELF_NORMALIZED_PENDING_DEFAULT_TILESET_IDS = new Set<string>([
  bundledEasyRpgTilesetId(JOSEON_BARAM_TEXTURE),
  bundledEasyRpgTilesetId(MODERN_CITY_TEXTURE),
  bundledEasyRpgTilesetId(JP_CITY_TEXTURE),
  bundledEasyRpgTilesetId(WIZARDING_WORLD_TEXTURE),
  bundledEasyRpgTilesetId(SENGOKU_EDO_TEXTURE),
  bundledEasyRpgTilesetId(MURIM_WUXIA_TEXTURE),
  bundledEasyRpgTilesetId(SKY_ISLAND_TEXTURE),
  bundledEasyRpgTilesetId(STEAMPUNK_CITY_TEXTURE),
  bundledEasyRpgTilesetId(CYBERPUNK_CITY_TEXTURE),
  bundledEasyRpgTilesetId(SF_STATION_TEXTURE),
  bundledEasyRpgTilesetId(MODERN_CAMPUS_TEXTURE),
  bundledEasyRpgTilesetId(PREHISTORIC_TEXTURE),
  bundledEasyRpgTilesetId(DESERT_EAST_TEXTURE),
  bundledEasyRpgTilesetId(SNOW_NORTH_TEXTURE),
  bundledEasyRpgTilesetId(WASTELAND_RUINS_TEXTURE),
  bundledEasyRpgTilesetId(WILD_FRONTIER_TEXTURE),
  bundledEasyRpgTilesetId(ATLAS_BIOME_INTERIOR_TEXTURE),
]);

function isSelfNormalizedPendingDefaultTileset(tilesets: Readonly<Record<string, unknown>>, id: string): boolean {
  return SELF_NORMALIZED_PENDING_DEFAULT_TILESET_IDS.has(id) && pendingDefaultTilesetBuilder(tilesets, id) !== undefined;
}

/**
 * 부팅 정규화(ensureBundledTilesets)가 읽을 번들 정의만 읽어 둔다. 구운 «새 항목»(freshStarter.ts)과
 * 정규화가 멱등인 미접근 지연 기본 타일셋은 건너뛰어 불필요한 정의 JSON 읽기를 피하고,
 * 정규화가 필요한 지연 기본 타일셋은 getter 를 깨우기 전에 비동기로 미리 읽어 동기 XHR 을 막는다.
 * 읽을 것이 없으면 null.
 */
export function preloadBundledTilesetDefinitionsForNormalization(project: {
  readonly tilesets: Readonly<Record<string, unknown>>;
  readonly maps?: Readonly<Record<string, { readonly tilesetId?: string }>>;
}): Promise<void> | null {
  const hasPending = hasPendingDefaultTilesets(project.tilesets);
  const mapTilesetIds = hasPending && project.maps
    ? new Set(Object.values(project.maps).map((map) => map?.tilesetId).filter((id): id is string => typeof id === "string"))
    : null;
  const ids = BUNDLED_EASYRPG_CHIPSET_ASSETS.map(bundledTilesetIdForAsset).filter((id) => {
    if (hasPending && pendingDefaultTilesetBuilder(project.tilesets, id)) {
      return !SELF_NORMALIZED_PENDING_DEFAULT_TILESET_IDS.has(id) || (mapTilesetIds?.has(id) ?? false);
    }
    return !isFreshBundledTileset(project.tilesets[id]);
  });
  return preloadBundledTilesetDefinitions(ids);
}

export function preloadAllBundledTilesetDefinitions(): Promise<void> | null {
  const needsCore = !BUNDLED_JSON_KEYS.every(bundledJsonLoaded);
  const needsLook = !BUNDLED_LOOK_JSON_KEYS.every(bundledLookJsonLoaded);
  if (!needsCore && !needsLook) return null;
  return Promise.all([
    needsCore ? preloadBundledJson(BUNDLED_JSON_KEYS) : undefined,
    needsLook ? preloadBundledLookJson(BUNDLED_LOOK_JSON_KEYS) : undefined,
  ]).then(() => undefined);
}

// 숲마을·기후 마을·선별 소품·Tibo 실내·합본 마을+레트로 월드 시트의 보강 단계는 2026-10-07 저작권 정리로 그 칩셋과 함께 지웠다.
// 옛 프로젝트에 남은 그 타일셋 정의는 그대로 읽힌다(번들 목록에 없으니 여기서 건드리지 않는다).
export function ensureBundledTilesets(project: { tilesets: Record<string, TilesetDef>; maps?: Readonly<Record<string, { tilesetId?: string }>> }): boolean {
  let changed = false;
  const hasPending = hasPendingDefaultTilesets(project.tilesets);
  for (const id of Object.keys(project.tilesets)) {
    if (hasPending && pendingDefaultTilesetBuilder(project.tilesets, id)) continue;
    const tileset = project.tilesets[id]!;
    if (!isFreshBundledTileset(tileset)) changed = upgradeBeodeulCrateStackGrafts(tileset) || changed;
  }
  for (const asset of BUNDLED_EASYRPG_CHIPSET_ASSETS) {
    // 존재 확인이 **먼저**다. 생성자를 먼저 부르면 타일셋이 이미 있는 흔한 경우에도
    // 3~5MB 짜리 JSON 사본을 만들어 그대로 버린다 — 실측 2026-09-22: 프로젝트 로드마다
    // 164ms 였고 그 대부분이 버려지는 사본이었다(수정 후 26ms).
    const id = bundledTilesetIdForAsset(asset);
    // 순정 정의 자체가 이미 정규화 완료인 미접근 지연 기본 타일셋은 getter 를 깨우지 않고 그대로 둔다.
    if (hasPending && isSelfNormalizedPendingDefaultTileset(project.tilesets, id)) continue;
    // 구운 «정규화한 새 타일셋»에서 만든 항목은 이미 이 정규화를 거쳤다(freshStarter.ts) — 지연 항목을 되돌리지 않게 건너뛴다.
    if (isFreshBundledTileset(project.tilesets[id])) continue;
    if (project.tilesets[id]) {
      if (asset.textureKey === ATLAS_CARTOGRAPHY_TEXTURE) changed = ensureAtlasCartographyReferences(project.tilesets[id]) || changed;
      // 공방에서 그려 넣은 칸(맵 기물)은 번들 끝 뒤에 붙어 있다. 아래 ensure 가 번들 칸을 늘리면 겹치므로
      // 떼어 두었다가 새 끝 뒤에 다시 붙인다(번호가 바뀌면 맵 칸도 고친다). 손 도트 실내는 자기 ensure 가 한다.
      const parkedWorkshop = asset.textureKey === ATLAS_BIOME_INTERIOR_TEXTURE ? null : detachWorkshopTiles(project.tilesets[id], project);
      if (asset.textureKey === WORLDMAP_SELECTED_TEXTURE) changed = ensureWorldmapSelectedTileset(project.tilesets[id]) || changed;
      if (asset.textureKey === BEODEUL_DOOR_TEXTURE) changed = ensureBeodeulDoorReferences(project.tilesets[id]) || changed;
      if (asset.textureKey === BEODEUL_ARCHITECTURE_TEXTURE) changed = ensureBeodeulArchitectureTileset(project.tilesets[id]) || changed;
      if (asset.textureKey === BEODEUL_FORMS_TEXTURE) changed = ensureBeodeulFormsTileset(project.tilesets[id]) || changed;
      if (asset.textureKey === BEODEUL_REVIEWED_TEXTURE) changed = ensureBeodeulReviewedTileset(project.tilesets[id]) || changed;
      if (asset.textureKey === BEODEUL_MASSING_TEXTURE) changed = ensureBeodeulMassingTileset(project.tilesets[id]) || changed;
      if (asset.textureKey === BEODEUL_ORGANIC_TEXTURE) changed = ensureBeodeulOrganicTileset(project.tilesets[id]) || changed;
      if (asset.textureKey === BEODEUL_GROUND_TEXTURE || asset.textureKey === BEODEUL_CITY_TEXTURE)
        changed = ensureBeodeulGroundReferences(project.tilesets[id]) || changed;
      // 버들항 v6 (tiledata/beodeul-city): the shipped city guidance for older copies.
      if (asset.textureKey === BEODEUL_CITY_TEXTURE) {
        changed = ensureBeodeulCityTileset(project.tilesets[id], project) || changed;
        changed = ensureBeodeulCityReferences(project.tilesets[id]) || changed;
        changed = ensureBeodeulFacilityKits(project.tilesets[id]) || changed;
        changed = ensureBeodeulForms(project.tilesets[id]) || changed;
        changed = ensureBeodeulReviewed(project.tilesets[id]) || changed;
        changed = ensureBeodeulMassing(project.tilesets[id]) || changed;
        changed = ensureBeodeulOrganic(project.tilesets[id]) || changed;
        changed = ensureBeodeulFantasy(project.tilesets[id]) || changed;
        changed = ensureBeodeulPlaceableObjects(project.tilesets[id]) || changed;
      }
      // 조선 · 바람의나라풍 (tiledata/joseon-village): 번들 칸 표와 참고문서를 옛 사본에도 맞춘다.
      if (asset.textureKey === JOSEON_BARAM_TEXTURE) {
        changed = ensureJoseonBaramTileset(project.tilesets[id], project) || changed;
        changed = ensureJoseonBaramReferences(project.tilesets[id]) || changed;
      }
      // 현대 도시 · 도쿄풍 (modern-chipset 하네스 굽기): 번들 칸 표와 참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === MODERN_CITY_TEXTURE) {
        changed = ensureModernCityTileset(project.tilesets[id], project) || changed;
        changed = ensureModernCityReferences(project.tilesets[id]) || changed;
      }
      // 일본 도시 (jp_city 굽기): modern_city 와 별개 번들. 번들 칸 표·`jp-` 부품/오토타일·참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === JP_CITY_TEXTURE) {
        changed = ensureJpCityTileset(project.tilesets[id], project) || changed;
        changed = ensureJpCityReferences(project.tilesets[id]) || changed;
      }
      // 마법 학교 · 해리포터풍 (wizarding_world 굽기): 번들 칸 표·`wz-` 부품/오토타일·참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === WIZARDING_WORLD_TEXTURE) {
        changed = ensureWizardingWorldTileset(project.tilesets[id], project) || changed;
        changed = ensureWizardingWorldReferences(project.tilesets[id]) || changed;
      }
      // 열대 군도·해적 항구 (pirate_isles 굽기): 번들 칸 표·`pi-` 부품/오토타일·참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === PIRATE_ISLES_TEXTURE) {
        changed = ensurePirateIslesTileset(project.tilesets[id], project) || changed;
        changed = ensurePirateIslesReferences(project.tilesets[id]) || changed;
      }
      // 전국·에도 일본 (sengoku_edo 굽기): 번들 칸 표·`se-` 부품·참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === SENGOKU_EDO_TEXTURE) {
        changed = ensureSengokuEdoTileset(project.tilesets[id], project) || changed;
        changed = ensureSengokuEdoReferences(project.tilesets[id]) || changed;
      }
      // 무림 강호 · 중원 협객 (murim_wuxia 굽기): 번들 칸 표·`mu-` 부품·참고문서를 옛 사본에도 맞춘다.
      if (asset.textureKey === MURIM_WUXIA_TEXTURE) {
        changed = ensureMurimWuxiaTileset(project.tilesets[id], project) || changed;
        changed = ensureMurimWuxiaReferences(project.tilesets[id]) || changed;
      }
      // 하늘섬 (sky_island 굽기): 번들 칸 표·`si-` 부품·참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === SKY_ISLAND_TEXTURE) {
        changed = ensureSkyIslandTileset(project.tilesets[id], project) || changed;
        changed = ensureSkyIslandReferences(project.tilesets[id]) || changed;
      }
      // 버들항 웨이브 장소 (원본 그림 칸, 되살림 2026-10-29): 칸 표·`bd-wave-` 참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === BEODEUL_WAVE_PLACES_TEXTURE) {
        changed = ensureBeodeulWavePlacesTileset(project.tilesets[id]) || changed;
        changed = ensureBeodeulWavePlacesReferences(project.tilesets[id]) || changed;
      }
      // 스팀펑크 도시 (steampunk_city 굽기): 번들 칸 표·`sp-` 부품·참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === STEAMPUNK_CITY_TEXTURE) {
        changed = ensureSteampunkCityTileset(project.tilesets[id], project) || changed;
        changed = ensureSteampunkCityReferences(project.tilesets[id]) || changed;
      }
      // 사이버펑크 네온 시티 (cyberpunk_city 굽기): 번들 칸 표·`cp-` 부품·참고문서를 옛 사본에도 맞춘다.
      if (asset.textureKey === CYBERPUNK_CITY_TEXTURE) {
        changed = ensureCyberpunkCityTileset(project.tilesets[id], project) || changed;
        changed = ensureCyberpunkCityReferences(project.tilesets[id]) || changed;
      }
      if (asset.textureKey === FARM_VALLEY_TEXTURE) {
        changed = ensureFarmValleyTileset(project.tilesets[id], project) || changed;
        changed = ensureFarmValleyReferences(project.tilesets[id]) || changed;
      }
      if (asset.textureKey === WILD_FRONTIER_TEXTURE) {
        changed = ensureWildFrontierTileset(project.tilesets[id], project) || changed;
        changed = ensureWildFrontierReferences(project.tilesets[id]) || changed;
      }
      if (asset.textureKey === HUNTER_GATE_TEXTURE) {
        changed = ensureHunterGateTileset(project.tilesets[id], project) || changed;
        changed = ensureHunterGateReferences(project.tilesets[id]) || changed;
      }
      if (asset.textureKey === OCCULT_ZOMBIE_TEXTURE) {
        changed = ensureOccultZombieTileset(project.tilesets[id], project) || changed;
        changed = ensureOccultZombieReferences(project.tilesets[id]) || changed;
      }
      // 현대 학교·캠퍼스 (modern_campus 굽기): 번들 칸 표·`mc-` 부품·참고문서(야외 mc-·실내 mci-)를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === MODERN_CAMPUS_TEXTURE) {
        changed = ensureModernCampusTileset(project.tilesets[id], project) || changed;
        changed = ensureModernCampusReferences(project.tilesets[id]) || changed;
      }
      // SF 정거장·네온 거리 (sf_station 굽기): 번들 칸 표·`sf-` 부품/오토타일·참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === SF_STATION_TEXTURE) {
        changed = ensureSfStationTileset(project.tilesets[id], project) || changed;
        changed = ensureSfStationReferences(project.tilesets[id]) || changed;
      }
      // 폐허·황무지 (wasteland_ruins 굽기): 번들 칸 표·`wl-` 부품/오토타일·참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === WASTELAND_RUINS_TEXTURE) {
        changed = ensureWastelandRuinsTileset(project.tilesets[id], project) || changed;
        changed = ensureWastelandRuinsReferences(project.tilesets[id]) || changed;
      }
      // 고딕 저택·묘지 (gothic_manor 굽기): 번들 칸 표·`gm-` 부품/오토타일·참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === GOTHIC_MANOR_TEXTURE) {
        changed = ensureGothicManorTileset(project.tilesets[id], project) || changed;
        changed = ensureGothicManorReferences(project.tilesets[id]) || changed;
      }
      // 선사 시대 원시 세계 (prehistoric 굽기): 번들 칸 표·`ph-` 부품·참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === PREHISTORIC_TEXTURE) {
        changed = ensurePrehistoricTileset(project.tilesets[id], project) || changed;
        changed = ensurePrehistoricReferences(project.tilesets[id]) || changed;
      }
      // 사막·동양풍 (desert_east 굽기): 번들 칸 표·`de-` 부품·참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === DESERT_EAST_TEXTURE) {
        changed = ensureDesertEastTileset(project.tilesets[id], project) || changed;
        changed = ensureDesertEastReferences(project.tilesets[id]) || changed;
      }
      // 북방 설원 (snow_north 굽기): 번들 칸 표·`sn-` 부품·참고문서를 옛 사본에도 맞춘다(칸 번호는 덧붙이기 전용).
      if (asset.textureKey === SNOW_NORTH_TEXTURE) {
        changed = ensureSnowNorthTileset(project.tilesets[id], project) || changed;
        changed = ensureSnowNorthReferences(project.tilesets[id]) || changed;
      }
      if (asset.textureKey === ATLAS_VEHICLES_TEXTURE) changed = ensureAtlasVehiclesReferences(project.tilesets[id]) || changed;
      // 몬스터 수집 손 도트 시트(지역별): 다시 구운 시트면 칸 표를 번들 것으로, 아니면 빠진 번들 킷만 더한다.
      if (isMonsterKitTexture(asset.textureKey)) changed = ensureMonsterKitTileset(project.tilesets[id], project) || changed;
      if (isEmeraldMonsterKitTexture(asset.textureKey)) changed = ensureEmeraldMonsterKitTileset(project.tilesets[id]) || changed;
      // 생성 칩셋 공용 실내(손 도트 v5): 옛 정의(Tibo 번호 기반)는 새 정의로 통째로 바꾼다. 옛 칩셋을 쓰던 맵은 그대로 두고 경고만.
      if (asset.textureKey === ATLAS_BIOME_INTERIOR_TEXTURE) changed = ensureAtlasBiomeInteriorCurrent(project, id) || changed;
      if (parkedWorkshop) changed = attachWorkshopTiles(project, id, parkedWorkshop) || changed;
      continue;
    }
    project.tilesets[id] = bundledEasyRpgTileset(asset);
    changed = true;
  }
  const hasPendingAfter = hasPendingDefaultTilesets(project.tilesets);
  const skipInPostPass = (id: string): boolean => {
    if (hasPendingAfter && pendingDefaultTilesetBuilder(project.tilesets, id)) {
      return SELF_NORMALIZED_PENDING_DEFAULT_TILESET_IDS.has(id);
    }
    return isFreshBundledTileset(project.tilesets[id]);
  };
  const keys = Object.keys(project.tilesets);
  const tilesets: Record<string, TilesetDef> = keys.some(skipInPostPass)
    ? Object.fromEntries(keys.filter((id) => !skipInPostPass(id)).map((id) => [id, project.tilesets[id]!]))
    : project.tilesets;
  changed = ensureTilesetHarnesses({ tilesets }) || changed;
  // 옛 번들 「계단 입구」 참고문서(그림 삭제됨)를 저장된 사본에서 뗀다(legacyStairEntranceCleanup.ts).
  for (const tileset of Object.values(tilesets)) changed = removeLegacyStairEntranceReferences(tileset) || changed;
  for (const tileset of Object.values(tilesets)) if (tileset.mvPack) changed = refreshMvPackGuide(tileset) || changed;
  changed = ensureWorldmapAuthoringBrushes({ tilesets }) || changed;
  return changed;
}

export function removeLegacyRmTileset(project: { maps: Record<string, GameMap>; tilesets: Record<string, TilesetDef> }): boolean {
  let changed = false;
  for (const map of Object.values(project.maps)) {
    if (map.tilesetId !== LEGACY_RM_TILESET_ID) continue;
    map.tilesetId = legacyRmTilesetReplacementId(map);
    changed = true;
  }
  if (project.tilesets[LEGACY_RM_TILESET_ID]) {
    delete project.tilesets[LEGACY_RM_TILESET_ID];
    changed = true;
  }
  return changed;
}

/** removeLegacySpriteReferences 가 이미 깨끗하다고 확인한 공유 항목(타일셋·업로드 자산 객체). */
const cleanSharedEntries = new WeakSet<object>();
const LEGACY_SKIP_KEYS = new Set<string>([
  "lowerTiles", "upperTiles", "lowerTileStacks", "upperTileStacks", "relief", "shadowTiles",
  ...(EXTRA_LAYER_KEYS as readonly string[]),
]);

export function removeLegacySpriteReferences(project: unknown, alreadyCleanBaseline?: unknown): boolean {
  let changed = false;
  // 호스트가 저장마다 부른다. 얼린 가지는 호스트가 저장 행에서 읽은 타일셋 본문이다 — 저장될 때 이미 이 복구를
  // 지났고(같은 규칙으로 수렴), 바꿀 수도 없다. 실측(2026-09-28, 팀 호스트 저장 한 번): 문서 순회 1.2s 중 대부분이 여기였다.
  const seen = new WeakSet<object>();
  // When replacing store.current with a new snapshot that shares unchanged subtrees (database, maps[id],
  // assets, resourceProfiles, tilesets) by identity with the already-cleaned baseline, skip re-walking them.
  if (isRecord(project) && isRecord(alreadyCleanBaseline)) {
    for (const key in project) {
      if (!Object.prototype.hasOwnProperty.call(project, key)) continue;
      const val = project[key];
      const baseVal = alreadyCleanBaseline[key];
      if (val !== null && typeof val === "object" && val === baseVal) {
        seen.add(val);
      }
    }
    if (isRecord(project.maps) && isRecord(alreadyCleanBaseline.maps)) {
      for (const id in project.maps) {
        if (!Object.prototype.hasOwnProperty.call(project.maps, id)) continue;
        const m = project.maps[id];
        if (m !== null && typeof m === "object" && m === alreadyCleanBaseline.maps[id]) seen.add(m);
      }
    }
    if (isRecord(project.database) && isRecord(alreadyCleanBaseline.database)) {
      for (const key in project.database) {
        if (!Object.prototype.hasOwnProperty.call(project.database, key)) continue;
        const t = project.database[key];
        if (t !== null && typeof t === "object" && t === alreadyCleanBaseline.database[key]) seen.add(t);
      }
    }
  }

  // 타일셋·업로드 자산 항목은 스토어·스냅샷·draft 가 객체째 공유하고 제자리에서 고치지 않는다(projectClone 계약).
  // 한 번 깨끗하다고 본 항목은 다시 훑지 않는다. 왜(2026-09-28 실측, 새 프로젝트 149MB): 편집·적용마다 이 청소가
  // 타일셋 347개와 업로드 자산 66MB 를 전부 훑어 240ms 였다.
  const visitSharedDictionary = (dictionary: Record<string, unknown>): void => {
    for (const key of Object.keys(dictionary)) {
      if (isLegacySpriteReference(key)) {
        delete dictionary[key];
        changed = true;
        continue;
      }
      if (pendingDefaultTilesetBuilder(dictionary, key)) continue;
      const item = dictionary[key];
      if (!isRecord(item)) {
        visit(item);
        continue;
      }
      // 구운 «정규화한 새 타일셋» 항목은 이미 이 청소를 거쳤다 — 훑으면 지연 항목을 되돌린다(freshStarter.ts).
      if (cleanSharedEntries.has(item) || isFreshBundledTileset(item)) continue;
      const changedBefore = changed;
      changed = false;
      visit(item);
      if (!changed) cleanSharedEntries.add(item);
      changed = changed || changedBefore;
    }
  };

  const visit = (value: unknown): void => {
    if (value !== null && typeof value === "object") {
      if (Object.isFrozen(value) || seen.has(value)) return;
      seen.add(value);
    }
    if (Array.isArray(value)) {
      for (let index = 0; index < value.length; index += 1) {
        const item = value[index];
        if (typeof item === "string") {
          if (isLegacySpriteReference(item)) {
            value[index] = DEFAULT_EASYRPG_CHARSET_ID;
            changed = true;
          }
          continue;
        }
        if (item !== null && typeof item === "object") visit(item);
      }
      return;
    }

    if (!isRecord(value)) return;

    if (Array.isArray(value.resourceProfiles)) {
      const nextProfiles = value.resourceProfiles.filter((profile) => (
        !isRecord(profile) || !isLegacySpriteReference(profile.assetId)
      ));
      if (nextProfiles.length !== value.resourceProfiles.length) {
        value.resourceProfiles = nextProfiles;
        changed = true;
      }
    }

    for (const key in value) {
      if (!Object.prototype.hasOwnProperty.call(value, key)) continue;
      // Tile grids are number arrays. Walking every cell looking for a sprite id
      // made heavy-project load scan millions of numbers for a match that cannot occur.
      if (LEGACY_SKIP_KEYS.has(key)) continue;
      const item = value[key];
      if (isLegacySpriteReference(key)) {
        delete value[key];
        changed = true;
        continue;
      }
      if (typeof item === "string") {
        if (isLegacySpriteReference(item)) {
          value[key] = DEFAULT_EASYRPG_CHARSET_ID;
          changed = true;
        }
        continue;
      }
      if (item === null || typeof item !== "object") continue;
      if ((key === "tilesets" || key === "uploaded") && isRecord(item)) {
        visitSharedDictionary(item);
        continue;
      }
      visit(item);
    }
  };

  visit(project);
  return changed;
}

function isLegacySpriteReference(value: unknown): value is string {
  return typeof value === "string" && LEGACY_SPRITE_REFERENCES.has(value);
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

const LEGACY_SPRITE_REFERENCES = new Set([
  ["npc", "villager"].join("_"),
  ["tex", "npc", "villager"].join("_"),
  ["DEFAULT", "SPRITE", "NPC"].join("_"),
  ["TEX", "NPC"].join("_"),
]);

function legacyRmTilesetReplacementId(map: Pick<GameMap, "id" | "name">): string {
  const label = `${map.id} ${map.name}`.toLowerCase();
  if (label.includes("dungeon") || label.includes("던전")) return DUNGEON_TILESET_ID;
  if (label.includes("interior") || label.includes("실내")) return INTERIOR_TILESET_ID;
  return COMBINED_TOWN_TILESET_ID;
}

function bundledEasyRpgTileset(asset: (typeof BUNDLED_EASYRPG_CHIPSET_ASSETS)[number]): TilesetDef {
  if (asset.textureKey === WORLDMAP_AUTHORING_TEXTURE) return createWorldmapAuthoringTileset();
  const tileset = bundledEasyRpgTilesetBase(asset);
  return tileset;
}

function bundledEasyRpgTilesetBase(asset: (typeof BUNDLED_EASYRPG_CHIPSET_ASSETS)[number]): TilesetDef {
  if (asset.textureKey === BEODEUL_DOOR_TEXTURE) return createBeodeulDoorTileset();
  if (asset.textureKey === BEODEUL_GROUND_TEXTURE) return createBeodeulGroundTileset();
  if (asset.textureKey === BEODEUL_FOREST_TRUNKS_TEXTURE) return createBeodeulForestTrunksTileset();
  if (asset.textureKey === BEODEUL_NATURE_TEXTURE) return createBeodeulNatureTileset();
  if (asset.textureKey === BEODEUL_WARM_TREES_TEXTURE) return createBeodeulWarmTreesTileset();
  if (asset.textureKey === BEODEUL_ARCHITECTURE_TEXTURE) return createBeodeulArchitectureTileset();
  if (asset.textureKey === BEODEUL_FORMS_TEXTURE) return createBeodeulFormsTileset();
  if (asset.textureKey === BEODEUL_ORGANIC_TEXTURE) return createBeodeulOrganicTileset();
  if (asset.textureKey === BEODEUL_REVIEWED_TEXTURE) return createBeodeulReviewedTileset();
  if (asset.textureKey === BEODEUL_MASSING_TEXTURE) return createBeodeulMassingTileset();
  if (asset.textureKey === BEODEUL_CITY_TEXTURE) return createBeodeulCityTileset();
  if (asset.textureKey === JOSEON_BARAM_TEXTURE) return createJoseonBaramTileset();
  if (asset.textureKey === MODERN_CITY_TEXTURE) return createModernCityTileset();
  if (asset.textureKey === JP_CITY_TEXTURE) return createJpCityTileset();
  if (asset.textureKey === WIZARDING_WORLD_TEXTURE) return createWizardingWorldTileset();
  if (asset.textureKey === PIRATE_ISLES_TEXTURE) return createPirateIslesTileset();
  if (asset.textureKey === SENGOKU_EDO_TEXTURE) return createSengokuEdoTileset();
  if (asset.textureKey === MURIM_WUXIA_TEXTURE) return createMurimWuxiaTileset();
  if (asset.textureKey === SKY_ISLAND_TEXTURE) return createSkyIslandTileset();
  if (asset.textureKey === BEODEUL_WAVE_PLACES_TEXTURE) return createBeodeulWavePlacesTileset();
  if (asset.textureKey === STEAMPUNK_CITY_TEXTURE) return createSteampunkCityTileset();
  if (asset.textureKey === CYBERPUNK_CITY_TEXTURE) return createCyberpunkCityTileset();
  if (asset.textureKey === FARM_VALLEY_TEXTURE) return createFarmValleyTileset();
  if (asset.textureKey === WILD_FRONTIER_TEXTURE) return createWildFrontierTileset();
  if (asset.textureKey === HUNTER_GATE_TEXTURE) return createHunterGateTileset();
  if (asset.textureKey === OCCULT_ZOMBIE_TEXTURE) return createOccultZombieTileset();
  if (asset.textureKey === MODERN_CAMPUS_TEXTURE) return createModernCampusTileset();
  if (asset.textureKey === SF_STATION_TEXTURE) return createSfStationTileset();
  if (asset.textureKey === WASTELAND_RUINS_TEXTURE) return createWastelandRuinsTileset();
  if (asset.textureKey === GOTHIC_MANOR_TEXTURE) return createGothicManorTileset();
  if (asset.textureKey === PREHISTORIC_TEXTURE) return createPrehistoricTileset();
  if (asset.textureKey === DESERT_EAST_TEXTURE) return createDesertEastTileset();
  if (asset.textureKey === SNOW_NORTH_TEXTURE) return createSnowNorthTileset();
  if (isMonsterKitTexture(asset.textureKey)) return createMonsterKitTileset(asset.textureKey);
  if (isEmeraldMonsterKitTexture(asset.textureKey)) return createEmeraldMonsterKitTileset(asset.textureKey);
  if (asset.textureKey === ATLAS_VEHICLES_TEXTURE) return createAtlasVehiclesTileset();
  if (asset.textureKey === ATLAS_BIOME_INTERIOR_TEXTURE) return createAtlasBiomeInteriorTileset();
  if (asset.textureKey === ATLAS_CARTOGRAPHY_TEXTURE) return createAtlasCartographyTileset();
  if (asset.textureKey === WORLDMAP_SELECTED_TEXTURE) {
    // 앞 480칸 메타는 예전 EasyRPG 월드 시트 정의를 그대로 쓴다. 그 시트 그림은 지웠고(2026-10-07) 정의만 칸 번호로 남는다.
    const base = bundledStandardChipsetTileset({ textureKey: "tex_easyrpg_chipset_world", name: "월드 지형" });
    ensureTilesetHarnesses({ tilesets: { [base.id]: base } });
    return createWorldmapSelectedTileset(base);
  }
  return bundledStandardChipsetTileset(asset);
}

/**
 * 타일셋 id 만 계산한다 — 생성자를 부르지 않는다.
 *
 * 왜 별도 함수인가: 특수 생성자들은 3~5MB 짜리 JSON 을 통째로 복제한다
 * (`createForestHarmonyTileset` 37ms, `createCastleTileset` 4ms — 실측 2026-09-22).
 * `ensureBundledTilesets` 는 "이미 있으면 참고문서만 보강" 이 정상 경로인데, 생성자를 먼저
 * 부르면 그 사본을 만들어 그대로 버린다. id 는 텍스처 키에서 바로 나오므로 복제가 필요 없다.
 *
 * 특수 타일셋의 id 는 각 모듈의 상수와 같아야 한다 — 다르면 존재 확인이 빗나가 타일셋이
 * 중복 생성된다. 그 계약은 `test/bundledTilesetIdParity.test.ts` 가 생성자 결과와 대조한다.
 */
function bundledTilesetIdForAsset(asset: (typeof BUNDLED_EASYRPG_CHIPSET_ASSETS)[number]): string {
  if (asset.textureKey === WORLDMAP_AUTHORING_TEXTURE) return WORLDMAP_AUTHORING_ID;
  return bundledEasyRpgTilesetId(asset.textureKey);
}

/** 계약 테스트 전용 — id 계산이 생성자 결과와 같은지 대조한다. */
export const bundledTilesetIdForAssetForTest = bundledTilesetIdForAsset;

/**
 * 2026-10-07 저작권 정리로 번들에서 지운 EasyRPG 시트(실내·합본 마을 등)의 타일셋 정의를 칸 번호만으로 다시 만든다.
 * 그 전에 만든 프로젝트가 저장본에 들고 있는 정의와 같은 경로(bundledStandardChipsetTileset)다 — 그림 파일은 없다.
 * 새 프로젝트에 넣지 않는다. 옛 저장본 호환을 재현해야 하는 쪽(테스트 픽스처·이관 도구)만 쓴다.
 */
export function retiredEasyRpgChipsetTileset(textureKey: string, name: string): TilesetDef {
  return bundledStandardChipsetTileset({ textureKey, name });
}

function bundledStandardChipsetTileset(asset: { readonly textureKey: string; readonly name: string }): TilesetDef {
  const tileset = makeBundledTileset(bundledEasyRpgTilesetId(asset.textureKey), asset.name, asset.textureKey);
  tileset.tileMeta = Array.from({ length: tileset.count }, () => ({
    label: "",
    description: "",
    source: "unknown",
  }));
  tileset.tileGroups = [];
  applyEasyRpgThemeMetadataPacks(tileset);
  return tileset;
}

export function defaultSprites(): Record<string, SpriteDef> {
  return {};
}

export function defaultAssetSet(): AssetSet {
  return {
    sprites: defaultSprites(),
    uploaded: {},
  };
}

let cachedDefaultResourceProfiles: readonly ResourceProfile[] | null = null;

export function defaultResourceProfiles(): ResourceProfile[] {
  if (cachedDefaultResourceProfiles) {
    return cachedDefaultResourceProfiles.map((profile) => ({ ...profile }));
  }
  const profiles: ResourceProfile[] = [
    {
      kind: "chipset",
      name: COMBINED_TOWN_TILESET_NAME,
      tileWidth: tileWidthForEasyRpgKind("chipset"),
      tileHeight: tileHeightForEasyRpgKind("chipset"),
      imageWidth: 480,
      imageHeight: 256,
      assetId: COMBINED_TOWN_TILESET_TEXTURE_KEY,
    },
    ...BUNDLED_EASYRPG_CHIPSET_ASSETS.filter((asset) => asset.textureKey !== COMBINED_TOWN_TILESET_TEXTURE_KEY).map((asset) => ({
      kind: "chipset" as const,
      name: asset.name,
      // 16px 규격이 아닌 시트(Slates 32px)는 자기 기하를 그대로 보고한다 — 16 으로 적으면
      // 자료 보관함 미리보기가 시트를 2배로 잘못 잘라 보여준다.
      tileWidth: bundledChipsetTileSize(asset.textureKey),
      tileHeight: bundledChipsetTileSize(asset.textureKey),
      imageWidth: bundledChipsetTilesPerRow(asset.textureKey) * bundledChipsetTileSize(asset.textureKey),
      // 확장 시트(Tibo 1056·합본 마을+레트로 월드맵+숲 나무 608)는 256 이 아니다 — 칸 수에서 유도한다.
      imageHeight: bundledChipsetSheetHeight(asset.textureKey),
      assetId: asset.textureKey,
    })),
    ...BUNDLED_EASYRPG_CHARSET_ASSETS.map((asset) => ({
      kind: "charset" as const,
      name: asset.name,
      tileWidth: tileWidthForEasyRpgKind("charset"),
      tileHeight: tileHeightForEasyRpgKind("charset"),
      imageWidth: 288,
      imageHeight: 256,
      assetId: asset.textureKey,
    })),
  ];
  // 기본 타일셋(버들항)의 자료 프로필이 칩셋 목록 맨 앞에 오게 한다.
  const defaultProfileIndex = profiles.findIndex((profile) => profile.assetId === DEFAULT_TILESET_TEXTURE_KEY);
  if (defaultProfileIndex > 0) profiles.unshift(...profiles.splice(defaultProfileIndex, 1));
  const seenAssetIds = new Set<string>(profiles.map((profile) => profile.assetId).filter((id): id is string => id !== undefined));
  for (const asset of CC0_ICON_ASSETS) {
    if (seenAssetIds.has(asset.id)) continue;
    seenAssetIds.add(asset.id);
    profiles.push({
      kind: "picture",
      name: asset.name,
      imageWidth: asset.imageWidth,
      imageHeight: asset.imageHeight,
      assetId: asset.id,
    });
  }
  for (const asset of CC0_AUDIO_ASSETS) {
    if (seenAssetIds.has(asset.id)) continue;
    seenAssetIds.add(asset.id);
    profiles.push({
      kind: asset.kind,
      name: asset.name,
      assetId: asset.id,
    });
  }
  for (const asset of [...OPRN_BGM_ASSETS, ...WORLDMAP_BGM_ASSETS]) {
    if (seenAssetIds.has(asset.id)) continue;
    seenAssetIds.add(asset.id);
    profiles.push({ kind: asset.kind, name: asset.name, assetId: asset.id });
  }
  // 얼굴은 낱장 파일이 리소스다. 4x4 시트(EASYRPG_RTP_ASSETS 의 faceset 행)는 v3 로드 해석용으로만
  // 남아 있는 레거시라 저자에게 보이는 리소스 목록에는 등록하지 않는다. 생성 시리즈(hero-XX-face)
  // 낱장도 같은 이유로 뺀다 — 저장본 호환용 등록만 FACESET_FACE_ASSETS 에 남긴다.
  for (const face of AUTHORABLE_FACESET_FACE_ASSETS) {
    if (seenAssetIds.has(face.id)) continue;
    seenAssetIds.add(face.id);
    profiles.push({
      kind: "faceset",
      name: face.name,
      imageWidth: FACE_IMAGE_SIZE,
      imageHeight: FACE_IMAGE_SIZE,
      assetId: face.id,
    });
  }
  for (const asset of EASYRPG_RTP_ASSETS) {
    const kind = resourceKindForEasyRpgCategory(asset.category);
    if (kind === "faceset") continue;
    if (seenAssetIds.has(asset.id)) continue;
    seenAssetIds.add(asset.id);
    profiles.push({
      kind,
      name: asset.name,
      tileWidth: tileWidthForEasyRpgKind(kind),
      tileHeight: tileHeightForEasyRpgKind(kind),
      imageWidth: imageWidthForEasyRpgKind(kind, asset.fileName),
      imageHeight: imageHeightForEasyRpgKind(kind, asset.fileName),
      assetId: asset.id,
    });
  }
  cachedDefaultResourceProfiles = profiles;
  return profiles.map((profile) => ({ ...profile }));
}

export function ensureBundledResourceProfiles(project: { resourceProfiles: ResourceProfile[]; assets?: { uploaded?: Record<string, unknown> } }): boolean {
  // 이미 저장된 프로젝트에 남아 있는 4x4 얼굴 시트 프로필도 걷어낸다 — 그대로 두면
  // 리소스 관리자에 192x192 시트가 계속 보인다(실측: 얼굴 그래픽 목록이 낱장 112장 대신 시트 5장이었다).
  // 생성 시리즈 낱장 프로필(generated-actor-hero-XX-face-NN)도 같은 규칙으로 걷어낸다 —
  // 저작 목록에서 내렸으므로, 저장본의 남은 프로필은 로드 한 번에 수렴시킨다.
  const defaultProfiles = defaultResourceProfiles();
  const defaultAssetIds = new Set(
    defaultProfiles.map((profile) => profile.assetId).filter((assetId): assetId is string => assetId !== undefined),
  );
  const staleFaceSheetIds = new Set<string>(LEGACY_FACESET_SHEET_IDS);
  const nextResourceProfiles = project.resourceProfiles.filter(
    (profile) => profile.assetId !== LEGACY_RM_TILESET_TEXTURE_KEY
      && !(profile.assetId !== undefined
        && !defaultAssetIds.has(profile.assetId)
        && !project.assets?.uploaded?.[profile.assetId]
        && isRetiredResourceId(profile.assetId))
      && !(profile.kind === "faceset" && profile.assetId !== undefined
        && !project.assets?.uploaded?.[profile.assetId]
        && (staleFaceSheetIds.has(profile.assetId) || GENERATED_FACESET_FACE_IDS.has(profile.assetId)))
  );
  let changed = nextResourceProfiles.length !== project.resourceProfiles.length;
  const itemIconAssets = new Map(CC0_ICON_ASSETS.map((asset) => [asset.id, asset]));
  const faces = new Map(AUTHORABLE_FACESET_FACE_ASSETS.map(face => [face.id, face]));
  for (const profile of nextResourceProfiles) {
    const previousName = profile.assetId ? (previousFaceNames as Readonly<Record<string, string>>)[profile.assetId] : undefined;
    const face = profile.assetId ? faces.get(profile.assetId) : undefined;
    if (profile.kind === "faceset" && face && previousName === profile.name && !project.assets?.uploaded?.[face.id]) {
      profile.name = face.name;
      changed = true;
    }
    const asset = profile.assetId ? itemIconAssets.get(profile.assetId) : undefined;
    if (!asset || profile.kind !== "picture") continue;
    if (profile.imageWidth === asset.imageWidth && profile.imageHeight === asset.imageHeight) continue;
    profile.imageWidth = asset.imageWidth;
    profile.imageHeight = asset.imageHeight;
    changed = true;
  }
  project.resourceProfiles = nextResourceProfiles;
  const existingAssetIds = new Set(project.resourceProfiles.map((profile) => profile.assetId).filter((assetId) => assetId !== undefined));
  for (const profile of defaultProfiles) {
    if (profile.assetId === undefined) continue;
    if (existingAssetIds.has(profile.assetId)) continue;
    project.resourceProfiles.push({ ...profile });
    existingAssetIds.add(profile.assetId);
    changed = true;
  }
  return changed;
}

function resourceKindForEasyRpgCategory(category: (typeof EASYRPG_RTP_ASSETS)[number]["category"]): ResourceKind {
  return category;
}

function tileWidthForEasyRpgKind(kind: ResourceKind): number | undefined {
  return getResourceProfileSpec(kind).tileWidth;
}

function tileHeightForEasyRpgKind(kind: ResourceKind): number | undefined {
  return getResourceProfileSpec(kind).tileHeight;
}

function imageWidthForEasyRpgKind(kind: ResourceKind, fileName: string): number | undefined {
  const slicing = getResourceProfileSpec(kind).slicing;
  if (slicing.kind === "grid" && slicing.sheetWidth !== undefined) return slicing.sheetWidth;
  if (kind === "title" || kind === "gameOver") return 320;
  if (kind === "system") return 160;
  if (kind === "system2") return 80;
  if (kind === "monster") return 64;
  if (kind === "picture") return 100;
  if (kind === "backdrop") return fileName.startsWith("Planet") ? 320 : 640;
  return undefined;
}

function imageHeightForEasyRpgKind(kind: ResourceKind, fileName: string): number | undefined {
  const slicing = getResourceProfileSpec(kind).slicing;
  if (slicing.kind === "grid" && slicing.sheetHeight !== undefined) return slicing.sheetHeight;
  if (kind === "title" || kind === "gameOver") return 240;
  if (kind === "system") return 80;
  if (kind === "system2") return 96;
  if (kind === "monster") return 64;
  if (kind === "picture") return 100;
  if (kind === "backdrop") return fileName.startsWith("Planet") ? 240 : 480;
  return undefined;
}
