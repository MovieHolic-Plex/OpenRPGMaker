// editor/tools/beodeulVillage.ts — 버들항 「마을 문법」 시공기(author_beodeul_town theme ≠ city, 2026-10-01).
//
// 왜: author_beodeul_town 은 로마풍 블록 격자(bd-block-*)만 깔았다. 「마을 만들어 줘」에 바둑판 도시가 나왔고(r1 시험, 60×59),
// 사용자가 고른 버들항 변형 마을(포구·방앗간·포도원·장터, tiledata/beodeul-variants/<장소>/)과 달랐다.
// 그 변형들이 공통으로 따르는 배치 문법을 코드로 옮긴다(문서: tiledata/beodeul-city/references/bd-pick-doc-village-grammar.md):
//   1. 자연 앵커(강·바다·오아시스·얼음 못·늪)를 먼저 깐다 — 마을이 기대는 물.
//   2. 큰길 하나가 맵을 가로지른다(폭 2, 완만한 S자 굽이 — 열쇠점 사이 smoothstep). 강을 건너는 곳은 곧게, 아치 다리.
//   3. 뒷길(폭 1~2)이 큰길과 이음길로 고리를 만든다(막다른 길 없음). 한쪽 끝은 맵 가장자리 출구.
//   4. 광장(결절점)을 큰길 위에 둔다 — 가운데 우물·모닥불, 둘레에 좌판·벤치·등, 북쪽에 앵커 건물(여관·회관·대상 숙소)이 광장을 본다.
//   5. 집은 길을 바라본다: 문이 남쪽이므로 길의 북쪽 띠에 앉고, 문 앞 칸이 길이다(물러앉으면 1칸 문 앞 길). 이웃은 같은 키트를 피하고
//      간격은 1~3칸, 가끔 마당(4~6칸)을 비워 나무 덩이를 심는다 — 길이 굽으니 지붕선도 따라 굽는다.
//   6. 용도별 소품 덩이: 광장(장), 일터(방앗간·포구·대상·얼음낚시), 집 옆(살림), 밭 가장자리(허수아비·볏단).
//   7. 바깥은 밭·숲 덩이로 맺는다(일렬 금지). 남은 빈 땅은 작은 덤불·풀꽃으로만 메운다.
// 결정적이다(같은 seed·크기·theme = 같은 마을). 키트의 층·통행(3/4 규칙)은 키트가 가진 그대로 찍는다(stamp_object).
//
// 형태(form, 2026-10-11): 위 1~7 은 「광장 마을(plaza)」 하나의 문법이었다. 실험(~/exp-chunks village-forms)에서
// 「가운데 광장·큰길 위 광장·북쪽 앵커」가 늘 같은 구도를 만드는 고정관념으로 확인돼, 마을이 왜 거기 생겼나에 따라 넷으로 나눈다.
//   plaza     광장 마을 — 위 문법 그대로(장터·교역지).
//   street    길가 마을 — 광장 없이 큰길·뒷길. 앵커는 이유 있는 자리(다리 머리·포구 길 어귀·오아시스 쪽·마을 어귀)에 작은 판석 어귀와 우물 하나.
//   riverbank 물가 띠 마을(강만) — 큰길이 넓은 둑을 따라 남북으로, 들길 하나가 가장자리에서 들어온다. 앵커는 들길 어귀.
//   scatter   흩어진 마을 — 모랫길 폭 1, 집 간격 4~8칸, 갈림길 하나가 모이는 곳. 풀밭 마을은 집마다 울타리 텃밭.
// 밭은 형태와 상관없이 이어진 울타리로 두른다(풀밭 마을만 — 울타리 조각이 숲 계열이다). 문 한 칸은 길 쪽.
import { kitServesBuilding, type BuildingNeed } from "@/project/kitTier";
import { createBeodeulGroundTileset, ensureBeodeulGroundReferences } from "@/project/defaults/beodeulGround";
import { translateTiles } from "@/project/objectStamp";
import groundCatalog from "@/assets/beodeulGroundCatalog.json" with { type: "json" };
import { BEODEUL_NATURE, BEODEUL_NATURE_ID, createBeodeulNatureTileset } from "@/project/defaults/beodeulNature";
import { layerTileAt, setLayerTileAt } from "@/project/mapLayers";
import { planBeodeulCanopy, raiseBeodeulCrowns, shapeBeodeulCanopyMask, type BeodeulForestType } from "./beodeulForest";
import { invalidateReliefSlopes, rampCode, reliefAllowsStep } from "@/project/relief/walk";
import { CUT_MAX_RISE, reverseCutLength } from "@/project/relief/cutPieces";
import type { ReliefData } from "@/project/relief/types";
import { stampTownWall, townWallAvailable, townWallLayout, type TownWallPlan, type WallGap, type WallGate, type WallTower } from "./beodeulTownWall";
import { allowedVillageTerrains, planVillageTerrain, resolveVillageTerrain, TERRAIN_LABEL, VILLAGE_TERRAINS } from "./beodeulTerrain";
import { carveHeightFirstWater, defaultLandform, parseHigh, parseLandform, parseSettle, parseTiers, planHeightFirst, type HeightFirstPlan, type VillageLandform } from "./beodeulHeightFirst";
import type { Project, StructureKitDef, TilesetDef } from "@/project/types";
import { scallopTierEdges, type CodeTerrain } from "./beodeulTerrainGen";
import { autoLayout, pathRuns, routePath, type LayoutPoint, type VillageLayout } from "./beodeulCodeLayout";
import { layYardVillage, nearCells, yardParts, type YardWant } from "./beodeulYardLayout";
import { appendStructurePlacement, captureStructureTiles } from "@/project/structurePlacements";
import { CONSTRUCTION_TOOLS_V3 } from "./v3/constructionTools";
import { beodeulTreeShadowSource, resolveBeodeulTreeShadow, SHARED_OBJECT_TOOLS, withoutAutoShadow } from "./sharedObjectTools";
import { ToolError, type ToolDefinition } from "./types";
import { analyzeCityForm } from "./cityForm";
import { beginConstructionTiles, logConstructionPlan, logConstructionTiles } from "./constructionLog";
import { activeKitLook, activeTilesetLook, hasActiveTilesetLookResolver, lookHash, withKitLook, withoutHouseSet, withTreePick } from "@/project/kitLook";
import { dressBeodeulWaterLife, fallBridgeCells, hangBeodeulWaterfalls, layBeodeulWaterSurface, stoneBeodeulFords } from "./beodeulWater";
import { standKitPictures } from "@/project/standKit";
import { kitBaseTile } from "@/project/houseSetTiles";
import { projectTilesetLook, resolvePerMapTilesetLook, withTilesetLookView } from "@/project/tilesetLook";
import { houseSetTableFor } from "@/assets/houseSets";
import { tilesetLookReliefStyle } from "@/assets/tilesetLooks";
import { tilesetStand, tilesetStandTableFor } from "@/assets/tilesetStands";
import { layBeodeulGroundCover } from "./beodeulGroundCover";
import { WALK_ON, beodeulObjectsCuttingWays, beodeulRouteGuard, dressBeodeulObjects } from "./beodeulObjectSets";
import { chooseVillageKind, villageKindById, type VillageKind } from "./beodeulVillageKinds";
import { nearestBuildingKits } from "./beodeulAskedBuildings";
import { brokenVillageScenes, placeVillageScenes, sceneFootprint, type SceneReport } from "./beodeulVillageScenes";
import { clearVillageKindPlan, recordVillageKind, villageKindsTaken } from "@/project/villageKindPlan";
import { settlementGround } from "./beodeulSettlementRank";
import { planCommons } from "./beodeulCommons";
import { doorsideSpots, planEdgeDrifts } from "./beodeulEarthDressing";
import { planTownCore, squareApproaches, squareBox, squareInnerWhole, squareRing, SQUARE_FLOORS, townPrecinct } from "./beodeulTownCore";
import { TOWN_SQUARE_TAG } from "./beodeulSquareGuard";
import { addMapLocation } from "@/project/mapNamedLocations";
import { planQuay } from "./beodeulQuay";
import { emptyWindows, planLandPlots } from "./beodeulLandUse";

export const BEODEUL_VILLAGE_THEMES = ["river", "coast", "desert", "snow", "swamp"] as const;
export type BeodeulVillageTheme = (typeof BEODEUL_VILLAGE_THEMES)[number];
export const BEODEUL_VILLAGE_FORMS = ["plaza", "street", "riverbank", "scatter"] as const;
export type BeodeulVillageForm = (typeof BEODEUL_VILLAGE_FORMS)[number];
const FORM_LABEL: Record<BeodeulVillageForm, string> = { plaza: "광장 마을", street: "길가 마을", riverbank: "물가 띠 마을", scatter: "흩어진 마을" };
/** form 을 생략했을 때 seed 로 고르는 후보 — 모델이 인자를 빼도 늘 광장 마을이 나오지 않게. */
const DEFAULT_FORMS: Record<BeodeulVillageTheme, BeodeulVillageForm[]> = {
  // 광장(plaza)은 기본 후보에서 뺐다(2026-10-11 — 「중심 광장을 기본으로 삼지 말 것」인데 늪 seed 7 이 광장으로 나왔다). 장터일 때 form:"plaza" 로 명시한다.
  river: ["street", "riverbank", "scatter"], coast: ["street", "scatter"],
  desert: ["street", "scatter"], snow: ["street", "scatter"], swamp: ["street", "scatter"],
};
/** theme 에서 지을 수 있는 형태(물가 띠는 강이 있어야 한다). */
export function allowedVillageForms(theme: BeodeulVillageTheme): BeodeulVillageForm[] {
  return theme === "river" ? [...BEODEUL_VILLAGE_FORMS] : ["plaza", "street", "scatter"];
}
/** 형태를 정한다. 생략하면 seed 로(본 시공의 난수열과 따로 — 같은 seed 의 광장 마을이 예전과 같다). */
export function resolveVillageForm(theme: BeodeulVillageTheme, seed: number, form?: string): BeodeulVillageForm {
  if (form === undefined || form === "") { const xs = DEFAULT_FORMS[theme]; return xs[Math.floor(rng(seed * 2971 + 89)() * xs.length)]!; }
  if (!(BEODEUL_VILLAGE_FORMS as readonly string[]).includes(form)) throw new ToolError(`form 은 ${BEODEUL_VILLAGE_FORMS.join("|")} 중 하나다(받은 값: ${form}).`, { code: "invalid-args" });
  if (!allowedVillageForms(theme).includes(form as BeodeulVillageForm)) throw new ToolError(`form ${form} 은 theme ${theme} 에서 지을 수 없다(가능: ${allowedVillageForms(theme).join("|")}). 물가 띠(riverbank)는 강가 마을(river)만.`, { code: "invalid-args" });
  return form as BeodeulVillageForm;
}

// 게임마다 한 가지 겉모습(project/tilesetLook.ts): 숲 생김새(woods)와 절벽 둑 색(바닥 재질)은 시공기가 읽는다 — 바닥·길·나무 그림은 칸 번호 그대로 그릴 때만 겹친다.
const TS_ID = "beodeul_city";
const PAVING = "버들항 길 포석";
const PLAZA = "버들항 광장 판석";
const GRASS = "버들항 풀밭";
const WATER = "버들항 강·운하 물";

type Surface = { mat: string } | { kit: string };
interface ThemeSpec {
  label: string;
  size: [number, number];
  base: Surface; road: Surface; plaza: Surface;
  feature: "river" | "coast" | "pond" | "bog" | "none";
  pond?: { water: Surface; ring?: Surface; ringTrees: string[] };
  houses: string[]; anchors: string[];
  plazaCenter: string[]; plazaRing: string[]; plazaLamps: string[];
  home: string[]; work: string[]; workOnWater?: string[];
  field?: { decals?: string[]; sample?: Surface; kit?: string; edge: string[] };
  trees: string[]; shrubs: string[]; decals: string[];
}

/** 흩어진 마을 텃밭 안 — 밭두렁·배추 상자. */
const YARD_BEDS = ["bd-pick-wizard-tower-bed-herb", "bd-pick-wizard-tower-bed-flower", "bd-prop-crate_cabbage", "bd-pick-wizard-tower-bed-herb"];
const pick = (place: string, names: string): string[] => names.split(/\s+/).filter(Boolean).map((n) => `bd-pick-${place}-${n}`);
const CITY_HOUSES = "h101_0 h101_1 h102_0 h102_1 h103_0 h103_1 h103_2 h104_0 h106_1 h107_0 h107_1 h109_1 h110_0 h111_0 h111_1 h112_0 h113_0 h113_1 h116_0 h116_1 h117_0 h117_1 h119_0 h120_0 h122_0 h123_1 h129_0 h131_0 h132_0 h134_0 h135_0 h137_0 h138_0 h139_0"
  .split(" ").map((n) => `bd-house-${n}`);
// 지붕 팔레트(roofs, 2026-10-22 「마을을 시키면 다 비슷하다」): 강가·포구 마을의 집이 늘 붉은 기와(CITY_HOUSES)뿐이었다.
// AI 는 팔레트 이름 하나만 고르고(실험 H7 — ~/exp-creativity), 함수가 「주색 80%·둘째 20%」로 섞는다. 강조색은 앵커(여관 등)가 맡는다.
// 중세 건물(medieval, 2026-10-25): bk-massing-100 덩어리 모형을 손 도트로 그려 3/4 관문 + 독립 검수 둘을 통과한 bd-house-mk-*(beodeulMassing).
// 아직 설치되지 않은 id 는 have() 가 거른다 — 목록은 이름만 미리 적어 둔다.
const mk = (names: string): string[] => names.split(/\s+/).filter(Boolean).map((n) => `bd-house-mk-${n}`);
const m100 = (names: string): string[] => names.split(/\s+/).filter(Boolean).map((n) => `bd-bgen-m100-${n}`);
const V2_RED_HOUSES = m100(
  "architect-studio-cottage master-cobbler-boot-shop town-barber-shave-parlor whitewashed-sun-cottage "
  + "minimalist-sandstone-home stone-plinth-log-cabin honey-apiary-parlor savory-pie-tavern "
  + "stepped-beekeeper-cottage loose-leaf-tea-parlor timber-2f-townhouse porch-flat-cottage",
);
const V2_SLATE_HOUSES = m100(
  "compact-slate-parapet-studio flat-stone-hut-1f square-flat-watchblock minimalist-sandstone-home "
  + "boulder-roof-refuge master-cobbler-boot-shop marble-townhouse courier-post-office "
  + "skylight-artist-loft wand-curio-shop",
);
const V2_MOSS_HOUSES = m100(
  "thatch-woodcutter-hut turf-shepherd-cabin mossy-stone-cottage mossy-herbalist-hut flat-stone-hut-1f "
  + "narrow-thatch-gable thatch-cottage-1f moss-parapet-stone-home green-turf-roof-cottage fishermans-moss-hut",
);
const V2_LOG_HOUSES = m100(
  "thatch-woodcutter-hut trailhead-timber-shelter riverbank-angler-shack stone-plinth-log-cabin "
  + "thatch-cottage-1f narrow-thatch-gable timber-deck-bungalow flatroof-timber-weaver alpine-shingle-hunter",
);
const V2_MEDIEVAL_HOUSES = m100(
  "compact-slate-parapet-studio flat-stone-hut-1f master-cobbler-boot-shop town-barber-shave-parlor "
  + "stone-plinth-log-cabin savory-pie-tavern timber-2f-townhouse porch-flat-cottage "
  + "marble-townhouse courier-post-office",
);
const V2_CLASSIC_HOUSES = m100(
  "erpg-red-gable-cottage erpg-slate-stone-cottage erpg-log-woodsman-hut erpg-timber-weaver-home "
  + "erpg-stone-gable-cottage erpg-fisher-red-cottage erpg-country-farmhouse "
  + "erpg-general-goods-store erpg-weapon-armor-shop erpg-log-carpenter-home "
  + "erpg-herbalist-chalet erpg-crossgable-merchant-house",
);
const V2_CLASSIC_ACCENTS = m100(
  "erpg-village-bakery erpg-blacksmith-forge erpg-quay-tavern erpg-harbor-guild-inn",
);
const CLASSIC_ANCHORS = m100(
  "erpg-harbor-guild-inn erpg-adventurer-guild erpg-port-council-hall erpg-village-chapel erpg-crossgable-merchant-house erpg-quay-tavern",
);
const CLASSIC_COAST_ANCHORS = m100(
  "erpg-port-council-hall erpg-harbor-warehouse-hall erpg-harbor-guild-inn erpg-quay-tavern erpg-adventurer-guild",
);
const CLASSIC_LANDMARKS = m100(
  "erpg-village-chapel erpg-port-council-hall erpg-adventurer-guild erpg-harbor-guild-inn",
);
const CLASSIC_WORKS = m100(
  "erpg-blacksmith-forge erpg-harbor-warehouse-hall erpg-log-carpenter-home erpg-village-bakery",
);
const CLASSIC_TREES = ["bd-fable-oak-harbor", "bd-fable-willow-waterside", "bd-fable-willow-grand"];
const V2_CIVIC_ANCHORS = m100(
  "brick-awning-inn savory-pie-tavern courier-post-office honey-apiary-parlor marble-townhouse timber-2f-townhouse",
);
const V2_COAST_ANCHORS = m100(
  "port-authority-office dockside-crane-workshop fishermans-moss-hut signal-flag-harbourmaster flatroof-harbour-customs flatroof-maritime-warehouse whitewash-coastal-villa",
);
const BGEN_CIVIC_ANCHORS = [
  ...V2_CIVIC_ANCHORS,
  "bd-bgen-coaching-inn-courtyard",
  "bd-bgen-grand-arcade-market-hall",
  "bd-bgen-clocktower-city-hall",
  "bd-bgen-guild-canopy-forge-hall",
  "bd-bgen-alchemist-apothecary-lodge",
  "bd-bgen-blacksmith-foundry-courtyard",
];
const BGEN_COAST_ANCHORS = [
  ...V2_COAST_ANCHORS,
  "bd-bgen-harbour-customs-skybridge",
  "bd-bgen-coaching-inn-courtyard",
  "bd-bgen-grand-arcade-market-hall",
  "bd-bgen-harbour-bastion-citadel",
];
const MEDIEVAL_ANCHORS = [...BGEN_CIVIC_ANCHORS, ...mk("town-hall market-hall chapel inn great-hall")];
export const BEODEUL_ROOF_PALETTES = ["red", "slate", "moss", "log", "medieval", "classic"] as const;
export type BeodeulRoofPalette = (typeof BEODEUL_ROOF_PALETTES)[number];
export const ROOF_PALETTE_LABEL: Record<BeodeulRoofPalette, string> = {
  red: "붉은 기와·적벽돌",
  slate: "청회색 슬레이트·평지붕",
  moss: "이끼·초원·초가",
  log: "통나무·목조 평지붕",
  medieval: "중세 평지붕·반목조(v2)",
  classic: "클래식 RPG 박공·반목조·통나무",
};
const ROOF_PALETTES: Record<BeodeulRoofPalette, { main: string[]; accent: string[] }> = {
  red: { main: V2_RED_HOUSES, accent: m100("village-bakery brick-awning-inn") },
  slate: { main: V2_SLATE_HOUSES, accent: m100("flatroof-stone-villa flatroof-town-archive") },
  moss: { main: V2_MOSS_HOUSES, accent: m100("flatroof-apothecary-house sunlit-adobe-farmhouse") },
  log: { main: V2_LOG_HOUSES, accent: m100("hunters-timber-lodge carpenter-sawmill") },
  medieval: {
    main: V2_MEDIEVAL_HOUSES,
    accent: m100("rooftop-beer-garden flatroof-pergola-inn flatroof-sunlit-bakery flatroof-brick-atelier village-smithy"),
  },
  classic: {
    main: V2_CLASSIC_HOUSES,
    accent: V2_CLASSIC_ACCENTS,
  },
};
/** roofs 를 생략하면 seed 로(평지붕·중세 v2 · 붉은 기와 · 청회색 · 이끼) — 구형 슬롭 대신 2-Layer building-gen-v2 건물을 우선 배치한다. */
const DEFAULT_ROOFS: Partial<Record<BeodeulVillageTheme, BeodeulRoofPalette[]>> = { river: ["medieval", "red", "slate", "moss"], coast: ["medieval", "slate", "red", "moss"] };
export function roofPalettesFor(theme: BeodeulVillageTheme): BeodeulRoofPalette[] { return DEFAULT_ROOFS[theme] ? [...BEODEUL_ROOF_PALETTES] : []; }
export function resolveRoofPalette(theme: BeodeulVillageTheme, seed: number, roofs?: string): BeodeulRoofPalette | null {
  const xs = DEFAULT_ROOFS[theme];
  if (!xs) return null;
  if (roofs === undefined || roofs === "") return xs[Math.floor(rng(seed * 4099 + 211)() * xs.length)]!;
  if (!(BEODEUL_ROOF_PALETTES as readonly string[]).includes(roofs)) throw new ToolError(`roofs 는 ${BEODEUL_ROOF_PALETTES.join("·")} 중 하나다(받은 값: ${roofs}).`, { code: "invalid-args" });
  return roofs as BeodeulRoofPalette;
}
/** 강가 마을(theme river)의 물: river 강이 맵을 세로로 지나고 다리 · none 강 없는 숲 빈터·언덕 마을(물레방아·나루 없음). 생략하면 seed 로(셋에 하나꼴 none). */
export const BEODEUL_VILLAGE_WATERS = ["river", "none"] as const;
export function resolveVillageWater(theme: BeodeulVillageTheme, seed: number, form: BeodeulVillageForm, water?: string): "river" | "none" | null {
  if (theme !== "river") return null;
  if (water !== undefined && water !== "") {
    if (!(BEODEUL_VILLAGE_WATERS as readonly string[]).includes(water)) throw new ToolError(`water 는 ${BEODEUL_VILLAGE_WATERS.join("·")} 중 하나다(받은 값: ${water}).`, { code: "invalid-args" });
    return form === "riverbank" ? "river" : water as "river" | "none";
  }
  if (form === "riverbank") return "river";
  return rng(seed * 6007 + 401)() < 0.45 ? "none" : "river";
}
/** 숲(river·coast·snow 마을): edge 마을 둘레 숲 덩이(기본) · dense 숲속 빈터 — 집·길·작은 밭 사이를 숲이 메운다(숲속 마을). */
export const BEODEUL_VILLAGE_WOODS = ["edge", "dense"] as const;
export interface BeodeulVillageOptions {
  /** 이야기가 청한 큰 건물(여관·회관·성당·성) — 그 쓰임·단의 킷(킷 태그 tier:·interior:·cat:, src/project/kitTier.ts)을 모이는 곳 곁에 먼저 세운다. 요청 낱말이 아니라 청사진 장소 종류가 준다. */
  buildingNeeds?: readonly BuildingNeed[];
  /** 숲 밀도(edge·dense). 생략하면 edge. */
  woods?: string;
  /** 강가 어촌(코드 지형): 물가 길에 어촌 일터 소품 띠와 매어 둔 배. 포구(coast)는 늘. */
  fishing?: boolean;
  /** 강가 마을의 물(river·none). 생략하면 seed 로. */
  water?: string;
  /** 지붕 팔레트(river·coast 만). 생략하면 seed 로. */
  roofs?: string;
  /** 맵별 바이옴 프리셋 이름(meadow·steppe·mosswood·autumn·birch·highland·coast·frontier·terra·brickrow). */
  biome?: string;
  /** 살림집 상한(앵커 제외) — 「집 3~5채」 작은 마을. */
  houseLimit?: number;
  /** 마을 둘레 성벽(버들항 성벽 꼬리 28,544~). 평지로 짓고, 길이 성벽을 지나는 곳은 성문루(가로 성벽)·쪽문 터널(세로 성벽)이 된다. 눈·사막 마을은 눈 덮인 성벽·사암 성벽. */
  walls?: boolean;
  /** 성문 쪽(walls 일 때): S 남문(기본) · N 북문 · NS 남북 · NE/NW 북벽 동/서 · SE/SW 남벽 동/서. 그 밖에서 성벽을 지나는 길은 성벽 안에서 끊는다. */
  wallGate?: "S" | "N" | "NS" | "NE" | "NW" | "SE" | "SW";
  /** true 면 서·동 성벽을 지나는 길에 쪽문 터널을 낸다(기본 false — 「성문 하나」 요청에 옆 구멍이 생기지 않게). */
  wallSideGaps?: boolean;
  /**
   * 쓰임 덩이 마당 자리(dress_village_quarter 가 깔 마당, 둘레 포함 칸 수). 밭·숲·덤불을 놓기 전에 길에 맞닿은 한 단 풀밭을 비워 둔다(CLEAR).
   * 2026-10-23 village-art r3: 다 지은 마을에서 마당을 내면 숲을 칸 선으로 베어 계단·반쪽 나무가 남았다 — 숲이 서기 전에 자리를 남긴다.
   */
  yard?: { w: number; h: number };
  /**
   * 지형 먼저(2026-10-29 기본 순서, beodeulHeightFirst.ts): 땅 모양을 먼저 짓고 큰길·뒷길·아랫길이 그 단의 등고선을 따라간다.
   * terraces(계단식 단)·hill(언덕)·slope(산비탈)·plateau(고원)·flat(평지 — 예전 시공, 지형이 큰길에 맞춰 깎인다).
   * 생략하면 terrain 낱말(terraces→terraces, hillside→hill, highland→slope, flat→flat)이나 테마·seed 로 고른다. 성벽 마을은 평지.
   */
  landform?: string;
  /** 마을이 앉는 단: middle(가운데, 남쪽에 낮은 단·아랫길·강, 기본)·low(맨 아래). */
  settle?: string;
  /** 마을 단 위 높은 단 겹 수(1~4). */
  tiers?: number;
  /** 높은 곳 자리: north(맵 폭 전체)·center·west·east. */
  high?: string;
  /**
   * 코드 지형(2026-10-30, beodeulTerrainGen.generateCodeTerrain): 높이맵·침식·강·단을 코드가 만든 지형. 주면 landform·settle·tiers·high·지형 먼저 띠를 쓰지 않고
   * 이 지형 위에 짓는다. 크기는 맵과 같아야 한다. 집·길 자리는 layout(조수가 고른 자리)을 따르고, 없으면 autoLayout 대체.
   */
  codeTerrain?: CodeTerrain;
  /** 마을 종류(beodeulVillageKinds.ts 의 id). 주면 그 종류로, 안 주면 게임 열쇠가 있을 때 터에 맞는 종류를 고른다. 강가·포구 마을만. */
  kind?: string;
  /** 항구(큰 포구)를 청했는가 — 종류를 고를 때만 쓴다. */
  harbour?: boolean;
  /** false = 장면 터를 미리 비워 두지 않는다(터 때문에 길이 달라져 문 앞이 끊긴 마을을 다시 지을 때). */
  sceneYards?: boolean;
  /** 이 맵에서 주인공이 시작하는 칸 — 둘레를 비워 둔다(덤불·기물·장면이 서지 않는다). */
  startCell?: { x: number; y: number };
  /** 코드 지형 위 자리(조수가 그림·요약을 보고 고른다) — 함수는 놓을 수 있는지·길 연결·도달만 검사하고 옮긴 자리·실패를 보고한다. */
  layout?: VillageLayout;
  /** 자동 배치의 마당 후보를 좋은 순서로 몇째부터 쓸까(기본 0). 고른 마당이 계단·문 길을 못 내면 시공기가 스스로 다음 것으로 처음부터 다시 짓고, 후보가 없으면 예전 고리 배치로 짓는다. */
  yardTry?: number;
  /** 문 앞 자리로 쓰지 않을 칸(y*W+x). 앞서 지은 판에서 입구에서 걸어 닿지 못한 문 앞 주머니 — 부르는 쪽(authorBeodeulTown)이 넘겨 다시 짓는다. */
  noFront?: readonly number[];
  /**
   * 요청 건물(셋까지): 킷 id 나 종류 낱말(beodeulAskedBuildings.ts — cathedral · inn · market-hall · 성당). 시공기가 모이는 곳(광장) 가장자리에 스스로 앉힌다 —
   * 첫째는 큰 건물(여관) 자리를 쓰고 나머지는 그 곁에 선다. 못 앉힌 것은 layout.failed 와 data.asked 에 적는다.
   */
  buildings?: readonly string[];
  /** 조수가 자리를 준 높은 곳 건물·큰 건물에 세울 건물(킷 id 나 종류 낱말) — layout.landmark.kit · layout.anchor.kit. */
  layoutKits?: { landmark?: string; anchor?: string };
}
/** 지형 먼저: 맨 윗단 길의 높은 곳 건물(평지붕 저택·예배당·천문대·등대 · 사원·성자 무덤 · 회관·목욕집 · 사당). */
const TIER_LANDMARKS: Partial<Record<BeodeulVillageTheme, string[]>> = {
  river: [...m100("flatroof-stone-villa nested-gable-chapel flatroof-town-archive stargazing-terrace-house colonnade-flat-sanctuary"), "bd-bgen-m100-timber-watchtower", "bd-bgen-m100-village-timber-bell-chapel", "bd-bgen-m100-country-squire-manor"],
  coast: [...m100("coastal-stone-lighthouse offset-beacon-watchhouse flatroof-harbour-customs nested-gable-chapel"), "bd-bgen-m100-timber-watchtower", "bd-bgen-m100-coastal-bell-chapel"],
  desert: ["bd-pick-desert-oasis-temple", "bd-pick-desert-oasis-shrine"],
  snow: ["bd-pick-snowfield-hall", "bd-pick-snowfield-bath"],
  swamp: ["bd-pick-swamp-stilt-shrine", "bd-pick-swamp-stilt-hall"],
};
/** 지형 먼저: 낮은 단 아랫길의 일터 건물(대장간·방앗간·풍차·헛간·창고). */
const LOW_WORKS: Partial<Record<BeodeulVillageTheme, string[]>> = {
  river: [...m100("village-smithy river-watermill grain-windmill farm-granary-barn leather-saddlery grain-drying-flat-barn"), "bd-farm-barn", "bd-bgen-m100-horse-stable-barn", "bd-house-mk-granary-mill"],
  coast: [...m100("dockside-crane-workshop timber-fish-smokehouse flatroof-maritime-warehouse ship-chandlers-hall"), "bd-farm-barn", "bd-bgen-m100-brick-bonded-warehouse"],
  snow: ["bd-pick-snowfield-shed"],
  swamp: ["bd-pick-swamp-stilt-pierhut"],
};
const LEAF_TREES = ["bd-tree-03a8f7", "bd-tree-a80c85", "bd-tree-e9d9b3", "bd-tree-cc0fcb", "bd-tree-47e17a", "bd-tree-d43edd", "bd-tree-5844f6", "bd-tree-3e8732", "bd-tree-1a786c", "bd-tree-d61d7e", "bd-tree-7ecdb8", "bd-tree-1e09f0", "bd-tree-bdd36e", "bd-tree-b1d104"];
// 침엽·혼효 마을(forestType, woodland r3): 낱 나무도 숲과 같은 계열로 — 둥근 활엽 덤불이 침엽 마을을 덮지 않게(독립 검수 D10).
const CONIFER_TREES = ["bd-pick-coast-cliff-road-fir-l", "bd-pick-coast-cliff-road-fir-m", "bd-pick-coast-cliff-road-fir-m2", "bd-tree-eef4bc", "bd-tree-28ad5e", "bd-tree-c27062"];
const CONIFER_SHRUBS = ["bd-pick-coast-cliff-road-fir-s", "bd-tree-eef4bc", "bd-tree-c27062"];
const LEAF_SHRUBS = ["bd-tree-f4f319", "bd-tree-37f48b", "bd-tree-d105b2", "bd-tree-0f7ed1", "bd-tree-132848", "bd-mpart-bush-c", "bd-mpart-bush-e"];
const MEADOW = [...pick("deep-forest-path", "wild-a wild-b wild-c heath-a heath-b fern-a fern-b stones-a"), ...pick("wheat-roman-road", "wild-a wild-b")];

// 화풍 친화형 야외 기물 Role Pool (bd-v8-out 마을용 선별 + bd-obj + bd-fable — 공성 병기·던전 유물은 원천 제외)
const CIVIC_STALL_POOL = [
  "bd-market2-bakery-3x3",
  "bd-market2-produce-3x3",
  "bd-market2-bakery-cheese-4x3",
  "bd-market2-flower-produce-4x3",
  "bd-obj-awning-booth",
  "bd-obj-bread-stall",
  "bd-obj-apple-bins",
  "bd-v8-out-flower-bouquet-wheelbarrow",
  "bd-v8-out-alchemist-herb-cart",
  "bd-v8-out-outdoor-tavern-picnic-set",
  "bd-obj-scales",
  "bd-obj-bake-oven",
  "bd-obj-tailor-dummy",
];
const CIVIC_BENCH_PLANTER_POOL = [
  "bd-prop-bench_wood",
  "bd-v8-out-plaza-curved-stone-bench",
  "bd-prop-planter_round",
  "bd-v8-out-floral-stone-planter-long",
  "bd-v8-out-flower-bouquet-wheelbarrow",
  "bd-v8-out-pigeon-fountain-drinking",
  "bd-prop-flower_cart",
];
const RUSTIC_PLAZA_POOL = [
  "bd-v8-out-campfire-tripod-stewpot",
  "bd-v8-out-hay-timber-oxcart",
  "bd-v8-out-forest-honey-beehive-pair",
  "bd-obj-potters-wheel",
  "bd-obj-dye-vats",
  "bd-obj-cauldron-hearth",
  "bd-obj-ground-wares",
];
const COAST_PLAZA_POOL = [
  "bd-fable-fish-stall",
  "bd-market2-produce-3x3",
  "bd-market2-flower-produce-4x3",
  "bd-v8-out-outdoor-tavern-picnic-set",
  "bd-v8-out-harbor-capstan-anchor",
  "bd-fable-quay-cargo",
];
const CIVIC_HOME_POOL = [
  "bd-v8-out-floral-stone-planter-long",
  "bd-v8-out-flower-bouquet-wheelbarrow",
  "bd-v8-out-firewood-log-shelter",
  "bd-v8-out-herb-garden-raised-bed",
  "bd-v8-out-forest-honey-beehive-pair",
  "bd-obj-beehive-skeps",
  "bd-obj-spinning-wheel",
  "bd-obj-milk-churn",
  "bd-obj-bird-bath",
  "bd-obj-hen-nest",
  "bd-obj-rabbit-hutch",
  "bd-obj-dovecote",
  "bd-obj-rose-arch",
  "bd-obj-drying-trays",
];
const RUSTIC_HOME_POOL = [
  "bd-v8-out-firewood-log-shelter",
  "bd-v8-out-forest-honey-beehive-pair",
  "bd-v8-out-hunter-pelt-drying-frame",
  "bd-v8-out-herb-garden-raised-bed",
  "bd-obj-beehive-skeps",
  "bd-obj-spinning-wheel",
  "bd-obj-milk-churn",
  "bd-obj-yoke-buckets",
  "bd-obj-broom-bucket",
  "bd-obj-kennel",
  "bd-obj-hen-nest",
  "bd-obj-rabbit-hutch",
  "bd-obj-tool-rack",
  "bd-obj-keg-cradle",
];
const COAST_HOME_POOL = [
  "bd-obj-rope-coil",
  "bd-obj-net-floats",
  "bd-obj-oar-rack",
  "bd-obj-eel-baskets",
  "bd-v8-out-firewood-log-shelter",
  "bd-v8-out-flower-bouquet-wheelbarrow",
  "bd-obj-drying-trays",
];
const RIVER_WORK_EXTRA = [
  "bd-v8-out-covered-merchant-wagon",
  "bd-v8-out-hay-timber-oxcart",
  "bd-v8-out-grain-sack-pallet-crane",
  "bd-v8-out-wine-press-oak-vat",
  "bd-v8-out-outdoor-smithy-anvil-shed",
  "bd-v8-out-stable-hitching-trough",
  "bd-obj-plough",
  "bd-obj-hay-manger",
  "bd-obj-grindstone",
  "bd-obj-cart-wheel",
  "bd-obj-workbench",
];
const COAST_WORK_EXTRA = [
  "bd-fable-fish-stall",
  "bd-fable-quay-cargo",
  "bd-market2-produce-3x3",
  "bd-v8-out-harbor-capstan-anchor",
  "bd-v8-out-grain-sack-pallet-crane",
  "bd-obj-capstan",
  "bd-obj-rope-coil",
  "bd-obj-oar-rack",
  "bd-obj-net-floats",
  "bd-obj-eel-baskets",
];
const DIVERSE_FIELD_EDGE = [
  "bd-pick-wheat-roman-road-scarecrow",
  "bd-pick-riverside-mill-scarecrow",
  "bd-pick-riverside-mill-wheat-stooks-a",
  "bd-pick-riverside-mill-wheat-stooks-b",
  "bd-pick-riverside-mill-haystack",
  "bd-obj-turnip-pile",
  "bd-obj-bean-poles",
  "bd-obj-sunflowers",
  "bd-obj-pumpkin-patch",
  "bd-obj-compost-heap",
  "bd-obj-orchard-ladder",
  "bd-obj-yoke-buckets",
];

const THEMES: Record<BeodeulVillageTheme, ThemeSpec> = {
  river: {
    label: "강가 마을", size: [56, 44], base: { mat: GRASS }, road: { mat: PAVING }, plaza: { mat: PLAZA }, feature: "river",
    houses: [...V2_MEDIEVAL_HOUSES, ...V2_RED_HOUSES, ...CITY_HOUSES], anchors: [...V2_CIVIC_ANCHORS, "bd-house-inn", "bd-house-h124_0", "bd-house-h104_1"],
    plazaCenter: ["bd-prop-well_roofed"], plazaRing: ["bd-prop-stall_veg", "bd-prop-stall_herb_flower", "bd-prop-flower_cart", "bd-prop-veg_cart", "bd-prop-crate_apple", "bd-prop-crate_cabbage", "bd-prop-bench_wood"], plazaLamps: ["bd-prop-lamp_crook"],
    home: ["bd-prop-door_pots", "bd-prop-laundry_rack", ...pick("riverside-mill", "laundry-line"), "bd-prop-flowerbox_long", "bd-out-woodpile", "bd-prop-planter_round"],
    work: [...pick("riverside-mill", "millstones flour-cart haystack wheat-stooks-a wheat-stooks-b"), ...pick("walled-market", "sack-pile hay-bales")],
    field: { decals: pick("wheat-roman-road", "wheat-a wheat-b wheat-c"), kit: "bd-pick-vineyard-vine-field", edge: [...pick("riverside-mill", "scarecrow wheat-stooks-a wheat-stooks-b haystack"), "bd-pick-wheat-roman-road-scarecrow"] },
    trees: LEAF_TREES, shrubs: LEAF_SHRUBS, decals: MEADOW,
  },
  coast: {
    label: "포구 마을", size: [56, 40], base: { mat: GRASS }, road: { mat: PAVING }, plaza: { mat: PLAZA }, feature: "coast",
    houses: [...V2_SLATE_HOUSES, ...V2_LOG_HOUSES, ...CITY_HOUSES], anchors: [...V2_COAST_ANCHORS, "bd-house-inn", "bd-house-h124_0", "bd-house-h122_0"],
    plazaCenter: ["bd-prop-well_roofed"], plazaRing: ["bd-prop-fish_crates", "bd-prop-fish_barrel", "bd-prop-crate_fish", "bd-prop-stall_veg", "bd-prop-sandwich_board", "bd-prop-bench_wood", "bd-prop-anchor_display"], plazaLamps: ["bd-prop-lamp_crook"],
    home: ["bd-prop-door_pots", "bd-prop-laundry_rack", "bd-prop-flowerbox_long", "bd-out-woodpile", "bd-prop-net_rack"],
    work: [...pick("fishing-port", "drying-rack-a drying-rack-b lobster-pots upturned-boat"), "bd-prop-net_rack", "bd-prop-fish_crates", "bd-prop-fish_barrel", "bd-prop-mooring_bollard"],
    workOnWater: ["bd-pick-coast-cliff-road-rowboat", "bd-pick-swamp-stilt-rowboat", "bd-pick-coast-cliff-road-rowboat"],
    field: { decals: pick("wheat-roman-road", "wheat-a wheat-b wheat-c"), edge: [...pick("riverside-mill", "scarecrow haystack")] },
    trees: LEAF_TREES, shrubs: LEAF_SHRUBS, decals: [...MEADOW, ...pick("coast-cliff-road", "heath-a heath-b heath-c")],
  },
  desert: {
    label: "사막 오아시스 마을", size: [58, 44], base: { kit: "bd-pick-desert-oasis-ground-sand" }, road: { kit: "bd-pick-desert-oasis-ground-road" }, plaza: { kit: "bd-pick-desert-oasis-ground-plaza" }, feature: "pond",
    pond: { water: { kit: "bd-pick-desert-oasis-ground-water" }, ring: { kit: "bd-pick-desert-oasis-ground-lawn" }, ringTrees: pick("desert-oasis", "palm palm reed") },
    houses: pick("desert-oasis", "n1 n2 n3 n4 n5 n6 s1 s2 s3 w1 w2 e2"), anchors: pick("desert-oasis", "khan temple"),
    plazaCenter: pick("desert-oasis", "well"), plazaRing: pick("desert-oasis", "stall stall jars rug bales"), plazaLamps: [],
    home: pick("desert-oasis", "jars oven datemat"), work: pick("desert-oasis", "camel tent bales hitch jars"),
    field: { sample: { kit: "bd-pick-desert-oasis-ground-field" }, edge: pick("desert-oasis", "bales jars") },
    trees: pick("desert-oasis", "palm palm cactus"), shrubs: pick("desert-oasis", "cactus scrub scrub rock"), decals: pick("desert-oasis", "scrub bones scrub"),
  },
  snow: {
    label: "설원 마을", size: [56, 44], base: { kit: "bd-pick-snowfield-ground-snow" }, road: { kit: "bd-pick-snowfield-ground-road" }, plaza: { kit: "bd-pick-snowfield-ground-plaza" }, feature: "pond",
    pond: { water: { kit: "bd-pick-snowfield-ground-ice" }, ringTrees: pick("snowfield", "pine rock") },
    houses: pick("snowfield", "e1 e2 n2 s1 s2 w1 w2 w3 hut shed"), anchors: pick("snowfield", "hall bath"),
    plazaCenter: pick("snowfield", "bonfire well"), plazaRing: pick("snowfield", "bench board bench fishcrates"), plazaLamps: pick("snowfield", "lamp"),
    home: pick("snowfield", "firewood pile sled stool snowman fence"), work: pick("snowfield", "netrack fishcrates sled firewood bollard"),
    workOnWater: pick("snowfield", "ice-boat ice-hole ice-row ice-hole"),
    trees: pick("snowfield", "pine pine rock"), shrubs: pick("snowfield", "rock mound pine"), decals: pick("snowfield", "mound"),
  },
  swamp: {
    label: "늪 수상 마을", size: [56, 44], base: { kit: "bd-pick-swamp-stilt-ground-mud" }, road: { kit: "bd-pick-swamp-stilt-ground-path" }, plaza: { kit: "bd-pick-swamp-stilt-ground-deck" }, feature: "bog",
    pond: { water: { kit: "bd-pick-swamp-stilt-ground-water" }, ring: { kit: "bd-pick-swamp-stilt-ground-bog" }, ringTrees: pick("swamp-stilt", "mangrove snag") },
    houses: pick("swamp-stilt", "e1 e2 e2-reed e3 n1 n2 s1 s2 s2-shingle w1 w2 w3 pierhut"), anchors: pick("swamp-stilt", "hall loom shrine"),
    plazaCenter: pick("swamp-stilt", "stall"), plazaRing: pick("swamp-stilt", "lantern fish-rack reed-stack crab-trap stall"), plazaLamps: pick("swamp-stilt", "lantern"),
    home: pick("swamp-stilt", "crab-trap reed-stack moss-log pilings"), work: pick("swamp-stilt", "fish-rack reed-stack crab-trap moss-log"),
    workOnWater: pick("swamp-stilt", "ducks rowboat fishing-boat ducks"),
    field: { sample: { kit: "bd-pick-swamp-stilt-ground-reedbed" }, edge: pick("swamp-stilt", "reed-stack") },
    trees: pick("swamp-stilt", "mangrove snag mangrove"), shrubs: pick("swamp-stilt", "moss-log reed-stack"), decals: pick("swamp-stilt", "crab-trap"),
  },
};

// 칸 점유(계획 단계)
/** 집 벽에 붙여야 읽히는 살림 소품(화분·화단 상자·둥근 화분·장작더미). */
/**
 * 광장 구성(게임마다 하나 — tileset.look.plaza, 2026-11-13 «광장들이 다 비슷하다»): 모양 · 가운데 기물 · 둘레 꾸밈.
 * 강가·포구 마을만(사막·설원·늪은 자기 광장 기물이 있다). 우물은 어느 구성에서나 광장에 남는다(이야기 도구가 우물을 찾는다) — 가운데가 아니면 가장자리에.
 * 가운데 자리(data.plaza x·y)와 큰길이 광장을 지나는 줄은 그대로다. 새 그림 없음 — 버들항에 이미 있는 기물과 1차 변형.
 */
interface PlazaLook { rx: number; ry: number; rect?: boolean; wobble: number; center: string[]; ring: string[]; count: number; rows?: boolean; lamps: boolean }
const PLAZA_LOOKS: Record<string, PlazaLook> = {
  round: { rx: 4.4, ry: 4.2, wobble: 0, center: ["bd-capital-fountain"], ring: [...CIVIC_BENCH_PLANTER_POOL, "bd-v8-out-alchemist-herb-cart"], count: 5, lamps: true },
  market: { rx: 7.4, ry: 2.4, rect: true, wobble: 0, center: ["bd-prop-column_monument"], rows: true, count: 8, lamps: false,
    ring: ["bd-prop-stall_veg", "bd-prop-stall_cheese_meat", "bd-prop-stall_jug_bottle", "bd-prop-stall_herb_flower", "bd-market2-bakery-3x3", ...CIVIC_STALL_POOL, "bd-prop-veg_cart", "bd-prop-crate_apple", "bd-prop-crate_cabbage"] },
  green: { rx: 5.2, ry: 3.4, wobble: 0.12, center: ["bd-tree-d43edd", "bd-tree-5844f6", "bd-tree-b1d104"], ring: ["bd-prop-bench_wood", "bd-v8-out-plaza-curved-stone-bench", "bd-prop-flowerbed", "bd-obj-notice-board", "bd-v8-out-floral-stone-planter-long", "bd-v8-out-flower-bouquet-wheelbarrow"], count: 5, lamps: false },
  statue: { rx: 4.5, ry: 3.4, rect: true, wobble: 0, center: ["bd-prop-statue_sage"], ring: ["bd-prop-planter_round", "bd-v8-out-floral-stone-planter-long", "bd-prop-hedge", "bd-prop-flowerbed", "bd-prop-bench_wood", "bd-v8-out-plaza-curved-stone-bench", "bd-prop-tree_planter"], count: 6, lamps: true },
};
const WALL_HUG = /door_pots|flowerbox|planter|woodpile|log-shelter/;
const FREE = 0, ROAD = 1, WATERC = 2, PLAZAC = 3, BLD = 4, PROP = 5, FIELD = 6, KEEP = 7, POND_RING = 8, FENCE = 9;
/** 비워 둔 걸음 자리(울타리 문 앞에서 길까지 — 바닥은 바탕 그대로, 나무·소품·밭이 앉지 않는다). */
const CLEAR = 10;
/** 숲 덩이(이어진 수관 오토타일이 덮는 막힌 칸, 2026-10-18). */
const FOREST = 11;
/** 굴 입구 자리(갱구 3×4) — 아무것도 앉지 않고 길도 지나지 않는다. 바닥은 바탕 풀 그대로. */
const NOOK = 16;
/** 성벽 둘레 띠(walls) — 집·나무·소품이 앉지 않는다. 길은 지나가도 된다(지나는 곳이 성문·틈). */
const WALLB = 12;
/** 시공 기록(constructionLog)에 싣는 계획 분류 이름 — 편집기가 밑그림 색을 고른다. */
const PLAN_CLASSES: Record<number, string> = { [ROAD]: "road", [WATERC]: "water", [PLAZAC]: "plaza", [BLD]: "building", [PROP]: "prop", [FIELD]: "field", [KEEP]: "keep", [POND_RING]: "ring", [FENCE]: "prop", [FOREST]: "prop", [WALLB]: "keep" };
const SAND_PATH = "버들항 모랫길";

interface Kit { id: string; w: number; h: number; door: { dx: number; dy: number; innerDy: number } | null; def: StructureKitDef }
/** 언덕 절벽 양식(relief/styles.ts RELIEF_STYLES) — 풀밭은 잔디 둑 흙벽, 사막은 사암, 설원은 눈 둑, 늪은 이탄 둑. */
// 2026-10-30 「경사로를 전부 계단으로」: 같은 색·벽의 *-steps 양식 — 자동 계단(5~8)을 칩셋 bd-mpart-stairs 돌계단 화소로 칠한다(styles.ts·rampArt.json).
const RELIEF_STYLE: Record<BeodeulVillageTheme, string> = { river: "grass-steps", coast: "grass-steps", desert: "sand-steps", snow: "snow-steps", swamp: "peat-steps" };
interface Stamp { kit: string; x: number; y: number; record: boolean; /** 계획 분류(claim 이 찍은 것만) */ v?: number }
interface Street { name: string; cells: Set<number>; horizontal: boolean; width: number }

const requireTool = (tools: readonly ToolDefinition[], name: string): ToolDefinition => {
  const t = tools.find((c) => c.name === name); if (!t) throw new Error(`필수 툴 없음: ${name}`); return t;
};
const fillRegionTool = requireTool(CONSTRUCTION_TOOLS_V3, "fill_region");
const stampObjectTool = requireTool(SHARED_OBJECT_TOOLS, "stamp_object");

function rng(seed: number): () => number {
  let s = (seed ^ 0x5bd1e995) >>> 0;
  return () => { s = (Math.imul(s ^ (s >>> 15), 2246822507) + 0x9e3779b9) >>> 0; s ^= s >>> 13; return (s >>> 0) / 4294967296; };
}
const smooth = (t: number) => t * t * (3 - 2 * t);

export function themeDefaultSize(theme: BeodeulVillageTheme): [number, number] { return THEMES[theme].size; }

export interface VillageResult {
  summary: string; data: Record<string, unknown>; warnings: string[];
  /** 다 짓고도 입구에서 걸어 닿지 못한 문 앞 칸과, 그 칸에서 걸어 닿는 칸 전부(갇힌 주머니). 비어 있지 않으면 부르는 쪽이 noFront 로 넘겨 다시 짓는다. */
  doorPockets?: number[];
}

/** 버들항 마을 문법 시공. map 은 이미 만들어진(크기 확정) 버들항 맵. */
export function buildBeodeulVillage(draft: Project, mapId: string, theme: BeodeulVillageTheme, seed: number, formArg?: string, terrainArg?: string, forestType: BeodeulForestType = "broadleaf", options: BeodeulVillageOptions = {}): VillageResult {
  let form = resolveVillageForm(theme, seed, formArg);
  const codeT = options.codeTerrain ?? null;
  // 코드 지형: 마을 모양은 조수가 고른 자리가 정한다. 모이는 곳은 우물·좌판이 기본이고, 판석 광장은 청했을 때만 깐다 — layout.gather.plaza true,
  // 또는 그 값을 안 적었고 형태를 "plaza"(장터·교역 마을)로 청했을 때. (2026-11-14 오너 «마을 중앙에 항상 광장을 배치하는 이유는 도대체 뭐지»:
  // 적지 않은 plaza 를 true 로 읽어 산촌·늪·흩어진 농가까지 전부 광장 마을이 됐다 — 2026-10-11 「중심 광장을 기본으로 삼지 말 것」이 코드 지형 길에서 풀려 있었다.)
  // 흩어진 농가(scatter)를 청했으면 코드 지형에서도 길은 모두 흙 들길로 — 포장 큰길·골목이면 읍내로 읽혔다(ab14 들판 농가 두 판 모두 A)
  const scatterWanted = !!codeT && form === "scatter";
  if (codeT) form = (options.layout?.gather?.plaza ?? (formArg === "plaza")) ? "plaza" : "street";
  let roofs = resolveRoofPalette(theme, seed, options.roofs);
  const water = resolveVillageWater(theme, seed, form, options.water);
  if (options.woods !== undefined && options.woods !== "" && !(BEODEUL_VILLAGE_WOODS as readonly string[]).includes(options.woods)) throw new ToolError(`woods 는 ${BEODEUL_VILLAGE_WOODS.join("·")} 중 하나다(받은 값: ${options.woods}).`, { code: "invalid-args" });
  const denseWoods = options.woods === "dense";
  // 타일셋에 적힌 겉모습 → 이 도구 실행이 시작할 때 정해 둔 것(activeTilesetLook — 형제 게임을 피해 고른 것 포함, 같은 실행이 앞서 다른 버들항 맵을 지었어도 같다) → 열쇠로 고른 것.
  // 단, biome 이 명시되었거나 이미 이 프로젝트 안에 다른 버들항 마을이 지어져 있으면 이 맵만의 tilesetLook 을 따로 골라 마을마다 땅·물·숲이 똑같아지지 않게 한다.
  const lookTileset = draft.tilesets[TS_ID];
  const baseGameLook = lookTileset?.look
    ?? (lookTileset ? activeTilesetLook(lookTileset) : undefined)
    ?? (hasActiveTilesetLookResolver() ? undefined : projectTilesetLook(draft, TS_ID, activeKitLook()));
  const otherAuthoredCount = Object.values(draft.maps).filter((m) => m.id !== mapId && m.tilesetId === TS_ID && m.upperTiles.some((t) => t >= 0)).length;
  const perMapLook = (options.biome && options.biome.trim()) || (otherAuthoredCount > 0 && Boolean(baseGameLook))
    ? resolvePerMapTilesetLook(draft, TS_ID, {
      mapId,
      biome: options.biome,
      seedKey: `${activeKitLook() ?? "beodeul-village"}|${mapId}|${theme}|${seed}`,
    })
    : undefined;
  if (perMapLook && draft.maps[mapId]) {
    draft.maps[mapId]!.tilesetLook = perMapLook;
  }
  const gameLook = draft.maps[mapId]?.tilesetLook ?? baseGameLook;
  // 숲 생김새: 요청이 숲속 빈터(dense)·산골을 정했으면 그대로 — 아니면 그 게임의 생김새(둘레 숲 벽·작은 덩이와 빈터·가로수 줄). 없으면 예전 그대로(둥근 숲 덩이 몇).
  const woodsLook = denseWoods ? undefined : gameLook?.woods;
  const plazaLook: PlazaLook | undefined = theme === "river" || theme === "coast"
    ? (PLAZA_LOOKS[gameLook?.plaza ?? ""] ?? (roofs === "classic" ? { ...PLAZA_LOOKS.round!, center: ["bd-fable-harbor-fountain", ...PLAZA_LOOKS.round!.center] } : undefined))
    : undefined;
  const houseLimit = options.houseLimit !== undefined && Number.isInteger(options.houseLimit) && options.houseLimit > 0 ? options.houseLimit : Infinity;
  let terrainName: ReturnType<typeof resolveVillageTerrain>;
  const warnings0: string[] = [];
  let terrainNote = "";
  // 요청한 지형과 실제로 지은 지형을 따로 든다 — 대체는 요약 맨 앞에 적는다(경고에만 두면 모델이 「요청대로 지었다」고 거짓 보고했다, 2026-10-11 조수 실입력창 검수)
  const requestedTerrain = terrainArg === undefined || terrainArg === "" ? null : terrainArg;
  let terrainSwapped = false;
  try { terrainName = resolveVillageTerrain(theme, seed, terrainArg); } catch (e) {
    // 다른 theme 의 지형 이름(예: river 에 basin)은 거절하지 않고 이 theme 의 기본 지형으로 짓는다 — 선택 칸을 다 채워 보내는 모델이 있다
    if (!(VILLAGE_TERRAINS as readonly string[]).includes(terrainArg ?? "")) throw new ToolError((e as Error).message, { code: "invalid-args" });
    terrainName = resolveVillageTerrain(theme, seed);
    terrainSwapped = true;
    terrainNote = `요청한 지형 ${terrainArg}(${TERRAIN_LABEL[terrainArg as keyof typeof TERRAIN_LABEL]}) 는 이 테마(${theme})에서 못 쓴다 → ${terrainName}(${TERRAIN_LABEL[terrainName]}) 으로 지었다(가능: ${allowedVillageTerrains(theme).join("·")}).`;
  }
  // 성벽 마을은 평지로 — 성벽 둘레가 단을 넘지 않게(경사로·절벽 위 성벽 그림은 없다)
  const walls = options.walls === true && !codeT && townWallAvailable(draft.tilesets[TS_ID]);
  if (options.walls === true && !walls) warnings0.push("성벽 칸이 없는 옛 버들항 사본이라 성벽 없이 지었다(타일셋을 최신 번들로 갱신하면 성벽이 생긴다).");
  if (walls && terrainName !== "flat") { if (requestedTerrain !== null) terrainNote = `${terrainNote} 성벽 마을은 평지로 지었다(요청 지형 ${requestedTerrain} 대신 flat).`.trim(); terrainName = "flat"; }
  // 강 없는 마을(water none): 강가 마을 문법에서 물만 뺀다 — 큰길이 맵을 가로지르고, 일터는 물레방아 대신 타작마당
  const base: ThemeSpec = water === "none" ? { ...THEMES[theme], label: "숲 빈터 마을", feature: "none" } : THEMES[theme];
  // 흩어진 마을의 길은 포석이 아니라 모랫길(재료 길만 — 모래·눈·늪 표본 길은 그대로 폭 1)
  // 바닥은 정착지의 급을 따른다(beodeulSettlementRank.ts): 광장도 성벽도 청하지 않은 풀밭 마을은 돌 포장이 없다 — 길·어귀·모이는 곳이 모두 흙이다.
  const ground = settlementGround({ walls, plaza: form === "plaza", scatter: form === "scatter" || scatterWanted, houseLimit, waterfront: theme === "coast" || !!options.fishing, grass: "mat" in THEMES[theme].base });
  // 성벽 안 읍은 집이 촘촘하다 — 청한 집 수의 두 배까지 길가에 붙여 세운다(성벽 안에 밭을 두지 않아 생긴 자리)
  const houseCap = ground.pavedCore && walls && Number.isFinite(houseLimit) ? houseLimit * 2 : houseLimit;
  const townWork = ground.pavedCore && walls ? { work: [...pick("walled-market", "sack-pile"), "bd-prop-goods_pile", "bd-obj-barrel-closed", "bd-obj-crate-closed", "bd-prop-crate_apple", "bd-prop-veg_cart", "bd-obj-crate-sack"] } : {};
  const spec0: ThemeSpec = ground.pavedCore && walls ? { ...base, ...townWork } : ground.earthRoads ? { ...base, road: { mat: SAND_PATH }, plaza: { mat: SAND_PATH } } : form === "scatter" && "mat" in base.road ? { ...base, road: { mat: SAND_PATH } } : base;
  // 숲 구성(겉모습 stand — assets/tilesetStands.ts, 2026-11-13 «숲이 같은 도장의 반복»): 그 게임·맵의 통일 화풍 숲 구성(tex_beodeul_stands) 안에서
  // 주 수종 4배 · 조화 곁 수종 2배 · 강조 나무 1배로만 섞는다(세대·화풍이 다른 bd-v5/v6/v8/fable 나무를 혼입하지 않는다).
  // 활엽 나무 자리(강가·포구 마을, 침엽·혼효를 청하지 않은 마을)에만 — 겉모습에 stand 가 없는 게임은 예전 목록 그대로다.
  const stand = (theme === "river" || theme === "coast") && forestType === "broadleaf" && spec0.trees === LEAF_TREES ? tilesetStand(TS_ID, gameLook?.stand) : undefined;
  const standLoud = new Set(stand?.loud ?? []);
  const standTrees = stand ? [
    ...(stand.kits.dominant ?? []).filter((k) => !standLoud.has(k)).flatMap((k) => [k, k, k, k]),
    ...(stand.kits.companion ?? []).filter((k) => !standLoud.has(k)).flatMap((k) => [k, k]),
    ...(stand.kits.accent ?? []).filter((k) => !standLoud.has(k) && k !== "bd-tree-bdd36e"),
  ] : [];
  const specBase: ThemeSpec = stand && standTrees.length ? { ...spec0, trees: standTrees, shrubs: [...(stand.kits.shrub ?? LEAF_SHRUBS)] }
    : spec0.trees !== LEAF_TREES || forestType === "broadleaf" ? spec0
    : forestType === "conifer" ? { ...spec0, trees: CONIFER_TREES, shrubs: CONIFER_SHRUBS }
    : { ...spec0, trees: [...LEAF_TREES.slice(0, 7), ...CONIFER_TREES], shrubs: [...LEAF_SHRUBS.slice(0, 3), ...CONIFER_SHRUBS] };
  const rusticTone = roofs === "log" || roofs === "moss";
  const spec: ThemeSpec = theme === "river" || theme === "coast"
    ? {
      ...specBase,
      trees: roofs === "classic" && forestType !== "conifer"
        ? [...CLASSIC_TREES, ...CLASSIC_TREES, ...specBase.trees]
        : specBase.trees,
      plazaRing: theme === "coast"
        ? [...new Set([...specBase.plazaRing, ...COAST_PLAZA_POOL])]
        : rusticTone
          ? [...new Set([...specBase.plazaRing, ...RUSTIC_PLAZA_POOL])]
          : [...new Set([...specBase.plazaRing, ...CIVIC_STALL_POOL, ...CIVIC_BENCH_PLANTER_POOL])],
      home: theme === "coast"
        ? [...new Set([...specBase.home, ...COAST_HOME_POOL])]
        : rusticTone
          ? [...new Set([...specBase.home, ...RUSTIC_HOME_POOL])]
          : [...new Set([...specBase.home, ...CIVIC_HOME_POOL])],
      work: theme === "coast"
        ? [...new Set([...specBase.work, ...COAST_WORK_EXTRA])]
        : [...new Set([...specBase.work, ...RIVER_WORK_EXTRA])],
      ...(theme === "coast" && roofs === "classic"
        ? { workOnWater: ["bd-fable-harbor-boat", ...(specBase.workOnWater ?? [])] }
        : {}),
      ...(specBase.field
        ? { field: { ...specBase.field, edge: [...new Set([...DIVERSE_FIELD_EDGE, ...specBase.field.edge])] } }
        : {}),
    }
    : specBase;
  const fenced = "mat" in base.base; // 울타리 조각(숲 계열)은 풀밭 마을에만
  const ts: TilesetDef = draft.tilesets[TS_ID]!;
  const lookTs: TilesetDef = withTilesetLookView(ts, gameLook);
  const map0 = draft.maps[mapId]!;
  // 같은 mapId 로 다시 지을 때 옛 높이를 지운다 — 높이를 아는 stamp_object 가 시공 도중 옛 relief 를 보고 키트를 거절하지 않게(새 relief 는 12c 에서 싣는다)
  delete map0.relief;
  const W = map0.width, H = map0.height;
  if (codeT && (codeT.W !== W || codeT.H !== H)) throw new ToolError(`코드 지형 크기 ${codeT.W}×${codeT.H} 가 맵 ${W}×${H} 와 다르다.`, { code: "invalid-args" });
  const rand = rng(seed * 7919 + theme.length * 131 + 17);
  const ri = (a: number, b: number) => a + Math.floor(rand() * (b - a + 1));
  const choice = <T,>(xs: readonly T[]): T => xs[Math.floor(rand() * xs.length)]!;
  /** 덩이 붙여 키우기: 이미 선 그루 p 곁 한 자리. 옆이면 위·아래로 한 칸 어긋나게(같은 줄 옆에 세우면 덤불·측백이 한 줄로 늘어섰다), 아니면 앞뒤로(수관이 겹친다). */
  const clumpNext = (p: { x: number; y: number; w: number; h: number }, k: { w: number; h: number }): [number, number] =>
    rand() < 0.6 ? [p.x + choice([-k.w, -k.w + 1, p.w - 1, p.w]), p.y + choice([-1, 1])]
      : [p.x + ri(-1, 1), p.y + choice([-(k.h - 1), p.h - 1, Math.max(1, Math.floor(p.h / 2))])];
  const warnings: string[] = [...(terrainNote ? [terrainNote] : []), ...warnings0];
  const openLand = theme === "desert" || theme === "snow"; // 모래·눈은 트인 땅이 자연 — 빈 덩이 40칸까지, 화면당 40%까지
  // 자연 덧그림(2026-10-11, beodeul_nature): 강·바다는 돌 둑 운하 대신 흙·풀 둑, 오아시스 풀밭은 모래 위에 둥근 가장자리로 얹는다
  // 코드 지형의 강·바다도 자연 물이다 — 강을 안 고른 풀밭 마을(feature none)에 코드 지형이 강을 내면 돌 둑 운하가 들판을 지났다.
  const naturalWater = spec.feature === "river" || spec.feature === "coast" || (!!codeT && (theme === "river" || theme === "coast"));
  const lawnOverlay = theme === "desert";
  const lawnSet = new Set<number>(); // 오아시스 풀밭+못(나중에 나무·소품이 앉아도 가장자리 계산은 처음 모양으로)

  const kitIndex = new Map<string, Kit>();
  const missingHouseKinds = new Set<string>(); // 조수가 houses[].kind 로 달라 했지만 이 지붕 무리에 그 폭의 집 그림이 없는 크기
  for (const k of ts.structureKits ?? []) {
    const ent = (k.parts ?? []).find((p) => p.kind === "entrance");
    // 허용 건물(bd-house-rv-*)·참고 건물(bd-bld-ref-*)의 문은 두 칸 높이(dy = 문 윗칸) — 실제 문 앞 계산은 아랫칸(innerDy) 기준.
    // building-gen(bd-bgen-*)의 축대·중정 건물은 문 아래에서 아랫줄까지 모두 걷는 통로이므로, 길 연결용 입구(door.dy)는 아랫줄에 맞추고 실제 문(innerDy)은 따로 기억한다.
    const innerDy = ent ? (reviewedPrefix(k.id) || k.id.startsWith("bd-bld-ref-") ? ent.dy + Math.max(1, ent.h ?? 1) - 1 : ent.dy) : 0;
    const doorDy = ent ? (k.id.includes("-bgen-") ? k.height - 1 : innerDy) : 0;
    kitIndex.set(k.id, { id: k.id, w: k.width, h: k.height, door: ent ? { dx: ent.dx, dy: doorDy, innerDy } : null, def: k });
  }
  const have = (ids: readonly string[]) => ids.filter((id) => kitIndex.has(id));
  const K = (id: string) => kitIndex.get(id)!;
  const doorAtBottom = (id: string) => { const d = K(id).door; return !!d && d.dy === K(id).h - 1; };
  // 요청 건물(beodeulAskedBuildings.ts, 2026-11-16 r6 «광장 곁 대성당»): 킷 id 나 종류 낱말로 청한 건물을 모이는 곳(광장) 가장자리에 앉힌다.
  // 문이 아랫줄에 있거나 남쪽 통로가 내장된 건물 킷을 받는다. 맞는 킷이 여럿이면 building-gen 고품질 건물을 먼저 세우고 좁으면 작은 건물로 폴백한다.
  const askedNear = new Set<string>();
  const askedKits = (word: string): Kit[] => { const found = nearestBuildingKits(ts.structureKits ?? [], word); const ks = found.kits.map((d) => K(d.id)).filter((k) => doorAtBottom(k.id)); if (found.near && ks.length) askedNear.add(word); return ks; };
  const askedWords = [...new Set((options.buildings ?? []).map((w) => String(w).trim()).filter(Boolean))].slice(0, 3);
  const askedPool = new Map<string, Kit[]>([...askedWords, ...[options.layoutKits?.landmark, options.layoutKits?.anchor].filter((w): w is string => !!w && !!w.trim()).map((w) => w.trim())].map((w) => [w, askedKits(w)] as const));
  // 이야기가 청한 큰 건물(options.buildingNeeds — 청사진 장소 종류가 준 쓰임 · 단, 안쪽 칸): 모델이 낱말로 청한 건물과 같은 길(모이는 곳 가장자리)로 앉힌다.
  // 비퇴역 building-gen 킷을 최우선으로 고르고, 좁은 터 폴백용으로 일반 활성 킷을 뒤에 붙인다.
  (options.buildingNeeds ?? []).forEach((need, i) => {
    const allFit = [...kitIndex.keys()].filter((id) => doorAtBottom(id) && kitServesBuilding(K(id).def, need)).sort();
    const activeFit = allFit.filter((id) => !K(id).def.ai?.supersededBy);
    const fit = activeFit.length ? activeFit : allFit;
    if (!fit.length || [...askedPool.values()].some((ks) => ks.some((k) => fit.includes(k.id)))) return;
    const rotate = (xs: readonly string[]) => { if (!xs.length) return []; const s = Math.abs(Math.floor(seed) + i * 7) % xs.length; return [...xs.slice(s), ...xs.slice(0, s)]; };
    const bgenFit = fit.filter((id) => id.includes("-bgen-")), restFit = fit.filter((id) => !id.includes("-bgen-"));
    askedPool.set(`${need.kinds[0] ?? "building"} ${need.tiers.join("/")}`, [...rotate(bgenFit), ...rotate(restFit)].map(K));
  });
  const neededWords = [...askedPool.keys()].filter((w) => !askedWords.includes(w) && w !== options.layoutKits?.landmark?.trim() && w !== options.layoutKits?.anchor?.trim());
  askedWords.push(...neededWords);
  /** 청한 낱말 → 선 자리(킷 · 왼위 · 문 앞). 끝에 data.asked 로 나간다. */
  const askedSeats = new Map<string, { kit: string; x: number; y: number; door: { x: number; y: number } }>();
  // 마을 종류(2026-11-14, beodeulVillageKinds.ts): 강가·포구 마을은 이름으로 받은 종류나, 게임 열쇠가 있으면 터에 맞는 종류 하나로 짓는다.
  // 고르는 데 쓰는 것은 이미 아는 사실뿐이다(물·단·숲·집 수·성벽·항구·광장). 열쇠도 이름도 없으면 종류 없이 전과 같다.
  clearVillageKindPlan(map0);
  // 집 수: 청한 수 → 조수가 고른 집 자리 수 → 맵 넓이가 품는 수(작은 맵은 외딴 마을, 넓은 맵은 마을·읍).
  const villageKind: VillageKind | undefined = theme !== "river" && theme !== "coast" ? undefined : chooseVillageKind({
    water: codeT ? (codeT.water.includes(3) ? "sea" : codeT.water.includes(1) ? "river" : codeT.water.includes(2) ? "lake" : "none") : theme === "coast" ? "sea" : water === "river" ? "river" : "none",
    tiers: codeT ? codeT.maxLevel > 0 : !walls && requestedTerrain !== "flat" && options.landform !== "flat",
    deepWoods: denseWoods || woodsLook === "wall" || woodsLook === "deep", rank: ground.rank, walls, harbour: options.harbour === true, plaza: form === "plaza",
  }, activeKitLook(), seed, options.kind && villageKindById(options.kind) ? options.kind : undefined, villageKindsTaken(draft, mapId));
  if (options.kind && !villageKindById(options.kind)) warnings.push(`kind ${options.kind} is not a village kind — built without one.`);
  // 집 수를 청하지 않았으면 급이 정한다: 외딴 마을 3~5 · 마을 6~8 · 읍 10~12.
  const kindHouseCount = !villageKind ? 0 : Math.max(3, Math.min(Math.floor((W * H) / 270), (villageKind.rank === "hamlet" ? 3 : villageKind.rank === "village" ? 6 : 10) + (lookHash(`village-houses|${seed}|${villageKind.id}`) % 3)));
  // 지붕을 정하지 않았는데 조수가 houses[].kind 로 보통·큰 집을 달라 했으면, 그 폭 그림이 없는 지붕 무리(청회색·이끼는 폭 4 집뿐)를 씨앗으로 고르지 않는다 —
  // 고르면 medium·large 요청이 모두 작은 집이 되고 「작은 집만 늘어섰다」(2026-10-30 실조수 opus 강가 마을: 6채 모두 폭 4).
  if (roofs && (options.roofs === undefined || options.roofs === "")) {
    const wantKinds = new Set((options.layout?.houses ?? []).map((h) => (h as { kind?: string }).kind).filter((k): k is string => k === "medium" || k === "large"));
    const ws = (r: BeodeulRoofPalette) => have([...ROOF_PALETTES[r].main, ...ROOF_PALETTES[r].accent]).map((id) => K(id).w).filter((w) => w <= 9);
    const hasKind = (r: BeodeulRoofPalette, k: string) => ws(r).some((w) => (k === "medium" ? w >= 5 && w <= 6 : w >= 7));
    if ([...wantKinds].some((k) => !hasKind(roofs!, k))) roofs = "red";
  }
  const roofsAsked = options.roofs !== undefined && options.roofs !== ""; // 지붕 가족을 직접 말한 요청 — 그 마을은 집 벌로 갈아 끼우지 않는다
  // 집 벌을 고른 게임(tileset.look.houses)은 지붕을 말하지 않은 마을을 붉은 기와 목록으로 짓는다 — 그 목록이 벌 그림으로 통째로 바뀐다.
  // 씨앗으로 청회색·이끼 집(벌이 덮지 않는 그림)을 섞으면 한 게임 안에 두 가족이 선다. 지붕을 직접 말한 요청(roofs)은 그대로 따른다.
  if (roofs && roofs !== "red" && (options.roofs === undefined || options.roofs === "") && gameLook?.houses) roofs = "red";
  // 벌을 쓰는 붉은 기와 목록 마을은 보고의 지붕 이름도 벌 이름으로 적는다 — 조수가 «붉은 기와» 로 읽고 대사를 쓰지 않게.
  const houseSetLabel = roofs === "red" && !roofsAsked && gameLook?.houses ? houseSetTableFor(TS_ID)?.sets[gameLook.houses]?.label : undefined;
  const palette = roofs ? ROOF_PALETTES[roofs] : null;
  // 집 벌 스킨(look.houses)이 켜진 게임은 벌 표가 덮는 CITY_HOUSES를 우선 사용해 스킨이 마을 전체에 반영되게 한다.
  const houses = have(houseSetLabel ? CITY_HOUSES : (palette ? palette.main : spec.houses)).filter(doorAtBottom);
  const accentHouses = palette ? have(houseSetLabel ? ["bd-house-inn", ...palette.accent] : palette.accent).filter(doorAtBottom) : [];
  // 통나무(log) 마을의 높은 곳 건물·모이는 곳 건물은 그 지붕 무리의 강조 건물(너와 양조장·돌벽집)에서 고른다(2026-10-31 이세계 고딩 VQA:
  // 고블린 통나무 마을에 유럽식 예배당·원통 망루 집·붉은 기와 광장 여관이 섰다 — 테마 목록(TIER_LANDMARKS·spec.anchors)이 지붕을 보지 않았다).
  const culturePool = (ids: readonly string[]): readonly string[] => (roofs === "log" && accentHouses.length ? accentHouses : ids);
  if (houses.length < 3) throw new ToolError(`버들항 ${spec.label} 집 키트가 부족하다(${houses.length}). 타일셋을 최신 번들로 갱신할 것.`, { code: "beodeul-kits-missing" });

  const occ = new Uint8Array(W * H);
  const cover = new Uint8Array(W * H); // 키트 그림이 실제로 덮은 칸(투명 귀퉁이 제외) — 빈 바닥 비율용
  const idx = (x: number, y: number) => y * W + x;
  const inMap = (x: number, y: number) => x >= 0 && y >= 0 && x < W && y < H;
  const at = (x: number, y: number) => (inMap(x, y) ? occ[idx(x, y)]! : 255);
  const set = (x: number, y: number, v: number) => { if (inMap(x, y)) occ[idx(x, y)] = v; };
  const stamps: Stamp[] = [];
  // 자연 덧그림 팩은 이식 원본일 뿐(맵에 직접 칠하지 않는다) — 저장된 프로젝트의 옛 팩이 지금 목록보다 짧으면(울타리 조각 추가 등) 새로 만든다
  const natureTileset = () => { const t = draft.tilesets[BEODEUL_NATURE_ID]; return t && t.count >= BEODEUL_NATURE.count ? t : (draft.tilesets[BEODEUL_NATURE_ID] = createBeodeulNatureTileset()); };
  const surfaceAt = new Map<number, Surface>(); // 바닥 덧칠(물 고리·밭 표본)
  const decalAt = new Set<number>(); // 바닥 소품(풀꽃·밀) 찍은 칸
  const onWater = new Set<number>(); // 물 위 소품(배·오리·얼음 구멍)이 앉은 칸 — 계획 칸은 물 그대로
  const keepRoad = new Set<number>(); // 막다른 길 깎기에서 지키는 길 끝(나루처럼 물가에서 끝나는 길)
  const quaySet = new Set<number>(); // 포구의 돌 둑 칸(beodeulQuay.ts) — 판석으로 깔고, 잔교의 뭍 끝과 어구가 이 위에 선다
  const quayWalk = new Set<number>(); // 둑 칸 가운데 걷는 자리(둑이 서기 전에 길이던 칸 — 집 문 앞 · 그 길 바로 아래 칸). 어구를 세우지 않는다
  let ferry: { x: number; y: number } | null = null;
  // 시공 기록: 계획 구역이 끝날 때마다 격자를 남긴다(기록기가 꺼져 있으면 아무것도 안 한다).
  const planStep = (label: string) => logConstructionPlan(mapId, W, H, occ, label, PLAN_CLASSES);
  // 성벽 둘레 띠를 먼저 비워 둔다(집·나무·소품·물이 앉지 않는다). 길은 이 띠를 덮어쓸 수 있다 — 지나는 곳이 성문·틈이 된다.
  const wallLayout = walls ? townWallLayout(W, H, seed) : null;
  if (wallLayout) for (let y = 0; y < H; y += 1) for (let x = 0; x < W; x += 1) if (wallLayout.inBand(x, y)) occ[idx(x, y)] = WALLB;

  // ---------- 1. 자연 앵커 ----------
  let riverX = -1; // 강 왼쪽 열(다리 자리)
  let riverLeft = false;
  const shoreY: number[] = new Array(W).fill(H);
  // highland(산골): 큰길을 맵 아래쪽으로 내려 그 위에 비탈 세 단이 설 자리를 둔다
  // 높이 먼저(landform): 땅 모양과 마을 단을 물·길보다 먼저 정하고, 큰길 기준 줄을 그 단에서 꺼낸다
  let hf: HeightFirstPlan | null = null;
  let hfFlat = false;
  if (!codeT) {
    let landform: VillageLandform | undefined, settle, tiers, high;
    const flatAsked = options.landform === "flat" || (options.landform === undefined && requestedTerrain === "flat");
    try { landform = options.landform === "flat" ? undefined : parseLandform(options.landform); settle = parseSettle(options.settle); tiers = parseTiers(options.tiers); high = parseHigh(options.high); } catch (e) { throw new ToolError((e as Error).message, { code: "invalid-args" }); }
    // 지형 먼저가 기본 순서다 — landform 을 안 주면 terrain 낱말이나 테마·seed 로 고른다(평지는 flat 을 말했을 때만)
    if (!landform && !flatAsked && !walls) landform = requestedTerrain === "terraces" ? "terraces" : requestedTerrain === "hillside" ? "hill" : requestedTerrain === "highland" ? "slope" : defaultLandform(theme, seed);
    if (landform && walls) { if (options.landform) warnings.push(`성벽 마을은 평지로 지어 landform ${landform} 을 쓰지 않았다.`); }
    else if (landform) {
      // 둑길 마을(남북 강가 띠)은 남북 강을 따라 짓는 형태다 — 높이 먼저의 강은 남쪽 낮은 단에서 동서로 흐르므로 길가 마을로 짓는다
      if (form === "riverbank") { form = "street"; warnings.push(`높이 먼저(landform ${landform})라 둑길 마을 대신 길가 마을로 지었다 — 강은 남쪽 낮은 단에서 동서로 흐른다.`); }
      // 마을이 앉는 단을 안 주면 땅이 정한다: 강가·늪 마을은 물가 단(low)에 내려앉고(강·늪이 마을에 붙는다 — ab9 「맨 아래 강이 마을과 떨어졌다」·「늪 맵의 네모 물」), 그 밖은 가운데 단
      const settle1 = settle ?? (spec.feature === "river" || theme === "swamp" ? "low" : "middle");
      // 맨 윗단 폭·깊이는 이 테마의 가장 작은 높은 곳 건물에 맞춘다
      const tierLandmarks = roofs === "classic" ? CLASSIC_LANDMARKS : (TIER_LANDMARKS[theme] ?? []);
      const lms = have(culturePool(tierLandmarks)).map((id) => K(id)).filter((k) => k.door);
      const need = lms.length ? lms.reduce((a, k) => (k.w * k.h < a.w * a.h ? { w: k.w, h: k.h } : a), { w: lms[0]!.w, h: lms[0]!.h }) : { w: 7, h: 6 };
      hf = planHeightFirst(W, H, seed, theme, landform, settle1, theme === "coast" ? Math.round(H * 0.72) - 3 : undefined, spec.feature === "river", tiers ?? (theme === "swamp" ? 1 : undefined), high, need);
      terrainName = hf.terrainName;
    } else if (flatAsked && spec.feature === "river" && !walls && form !== "riverbank") {
      // 평지 강가 마을도 땅 설계를 따른다: 강은 마을 남쪽 집 띠 바로 아래에서 동서로 흐르고 마을이 그 둑에 앉는다(단·절벽 없음).
      // 예전 평지 경로는 늘 「세로 강+다리+가로 큰길」 한 구도였다(2026-10-29 맵 반복 조사 24장 중 19장, b5 argon 「flat·river」 판).
      const p = planHeightFirst(W, H, seed, theme, "terraces", "low", undefined, true, 1, high);
      p.levels.fill(0);
      hf = { ...p, terrainName: "flat", seamAbove: null, seamBelow: null, aboveSpan: null, cliffEnds: [], plateauTop: null, summitFrom: 99,
        note: `평지 강가 · 마을이 강 둑에 앉는다 · 강은 남쪽에서 동서로` };
      hfFlat = true;
      terrainName = "flat";
    }
  }
  const yMainBase = hf ? hf.mainY(Math.round(W / 2)) : theme === "coast" ? Math.round(H * 0.4) : terrainName === "highland" ? Math.round(H * 0.66) + ri(-1, 1) : Math.round(H * 0.5) + ri(-2, 2);
  if (codeT) {
    // 코드 지형의 물(강·못·바다)을 그대로 — 강은 길이 곧게 건너는 널다리 자리, 못·바다는 건너지 않는다
    for (let c = 0; c < W * H; c += 1) if (codeT.water[c]) occ[c] = WATERC;
  } else if (spec.feature === "river" && hf?.riverY) {
    // 높이 먼저: 강은 남쪽 낮은 단에서 동서로(폭 3) — 단 경계와 나란히 흘러 단을 가르지 않는다. 다리가 필요 없다(riverX = -1, 강 없는 마을과 같은 길망).
    const ry = hf.riverY;
    for (let x = 0; x < W; x += 1) for (let o = 0; o < 3; o += 1) set(x, ry(x) + o, WATERC);
  } else if (spec.feature === "river") {
    // 강은 seed 에 따라 동쪽(0.6) 또는 서쪽(0.36) — 넓은 쪽 둑이 광장·뒷길을 갖는다
    riverLeft = rand() < 0.5;
    // 물가 띠 마을: 강은 늘 서쪽 — 둑길 마을이 넓은 동쪽 둑을 쓰고, 방앗간·물레방아는 좁은 서쪽 둑(바퀴 들보가 왼쪽 방앗간 벽에 닿는다)
    if (form === "riverbank") riverLeft = true;
    riverX = riverLeft ? Math.round(W * (form === "riverbank" ? 0.2 : 0.36)) + ri(-2, 2) : Math.round(W * 0.6) + ri(-3, 3);
    // 굽이는 넓은 둑 쪽으로만(좁은 둑의 뒷길·방앗간 자리를 물이 먹지 않게)
    const sg = riverLeft ? -1 : 1;
    const keys: [number, number][] = [[0, riverX - sg * ri(2, 3)], [Math.round(yMainBase / 2), riverX + sg], [yMainBase - 3, riverX], [yMainBase + 6, riverX], [H - 1, riverX - sg * ri(3, 5)]];
    for (let y = 0; y < H; y += 1) {
      let k = 0; while (k < keys.length - 2 && y > keys[k + 1]![0]) k += 1;
      const [y0, x0] = keys[k]!, [y1, x1] = keys[k + 1]!;
      const x = Math.round(x0 + (x1 - x0) * smooth(y1 === y0 ? 0 : Math.min(1, Math.max(0, (y - y0) / (y1 - y0)))));
      for (let o = 0; o < 4; o += 1) set(x + o, y, WATERC);
    }
  } else if (spec.feature === "coast") {
    const ph = rand() * 6.28, ph2 = rand() * 6.28;
    for (let x = 0; x < W; x += 1) {
      let s = Math.round(H * 0.72 + 1.6 * Math.sin(x / 7 + ph) + 1.0 * Math.sin(x / 3.3 + ph2));
      if (x >= W - 9) s += Math.round(3 * smooth(Math.min(1, (x - (W - 9)) / 5))); // 동쪽 곶
      shoreY[x] = Math.min(H - 4, s);
      for (let y = shoreY[x]!; y < H; y += 1) set(x, y, WATERC);
    }
  }
  /** 광장 구성의 판석 자리(네모·둥근 꼴). 구성이 없으면 쓰지 않는다. */
  // 읍의 광장은 테를 두른 네모다(beodeulTownCore.ts) — 둥근·얼룩 구성도 네모로 깔고, 테 한 줄이 들어가므로 세로는 일곱 줄부터. 시골 마을은 예전 모양 그대로.
  const squareLook = (rx: number, ry: number): PlazaLook | undefined => !ground.pavedCore ? plazaLook
    : { ...(plazaLook ?? { center: [], ring: [], count: 0, lamps: false }), rx: plazaLook?.rx ?? rx, ry: Math.max(plazaLook?.ry ?? ry, 3.9), rect: true, wobble: 0 };
  const plazaShape = (look: PlazaLook, cx: number, cy: number, grow = 0): number[] => {
    if (!look.rect) return blob(cx, cy, look.rx + grow, look.ry, look.wobble);
    const out: number[] = [];
    for (let y = Math.ceil(cy - look.ry); y <= cy + look.ry; y += 1) for (let x = Math.ceil(cx - look.rx - grow); x <= cx + look.rx + grow; x += 1) if (inMap(x, y)) out.push(idx(x, y));
    return out;
  };
  const blob = (cx: number, cy: number, rx: number, ry: number, wob: number): number[] => {
    const out: number[] = []; const ph = rand() * 6.28, f = 2 + Math.floor(rand() * 2);
    for (let y = Math.floor(cy - ry - 2); y <= cy + ry + 2; y += 1) for (let x = Math.floor(cx - rx - 2); x <= cx + rx + 2; x += 1) {
      if (!inMap(x, y)) continue; const a = Math.atan2((y - cy) / ry, (x - cx) / rx);
      const r = 1 + wob * Math.sin(f * a + ph) + wob * 0.5 * Math.sin(5 * a + ph * 2);
      if (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= r * r) out.push(idx(x, y));
    }
    return out;
  };
  // 굽이는 완만하게: 열쇠점 사이 높이 차는 가로 거리의 1/6 이하(계단 칸이 4칸 이상 이어지게 — 2~3칸 토막은 「막다른 길」 혹이 된다).
  function easeKeys(keys: [number, number][], along: 0 | 1): void {
    const o = 1 - along;
    for (let i = 1; i < keys.length; i += 1) {
      const span = Math.abs(keys[i]![along] - keys[i - 1]![along]); const lim = Math.floor(span / 6);
      const d = keys[i]![o] - keys[i - 1]![o]; if (Math.abs(d) > lim) keys[i]![o] = keys[i - 1]![o] + Math.sign(d) * lim;
    }
  }
  // 못·늪은 길을 정한 뒤(길을 피해서) 깐다 — 자리만 먼저 정한다(지형이 못 자리를 알아야 한다)
  const pondSide = rand() < 0.5 ? "w" : "e";
  const pondPlan = spec.feature === "pond" && spec.pond && !codeT
    ? (() => {
      const cx = pondSide === "w" ? Math.round(W * 0.2) : Math.round(W * 0.8);
      // 높이 먼저: 못은 마을 단 북쪽 집 띠 안(위 단 절벽 밑 2줄 ~ 큰길 위 2줄)에 — 단 경계에 걸쳐 우묵한 구덩이가 되지 않게
      // 지형 먼저: 못(오아시스·얼음 못)은 큰길 남쪽 띠 — 마을이 물을 보고 모인다(북쪽 집 띠에 두면 집 자리를 먹고 위 단 절벽에 잘렸다, ab10 사막)
      if (hf?.seamAbove) { const c2 = pondSide === "w" ? Math.round(W * 0.3) : Math.round(W * 0.7); return { cx: c2, cy: hf.mainY(c2) + 6, rx: ri(5, 7), ry: 2 }; }
      return { cx, cy: Math.round(yMainBase - H * 0.22) + ri(-1, 1), rx: ri(6, 8), ry: ri(4, 5) };
    })() : null;

  // 포구 길가 마을(2026-10-11 「광장 마을에서 광장만 뺀 모양」 지적): 왜 여기 생겼나 = 배를 댈 수 있는 물가.
  // 그래서 해안선 모양(입력)에서 일하는 물가 자리를 먼저 고르고 큰길이 그 자리를 따라 굽는다 — 물이 뭍으로 파고든 만(灣)에는 잔교·작은 부두
  // (큰길이 물가로 다가가 부두가 길에서 바로 뻗는다), 뭍이 바다로 나온 모래톱에는 그물 말림터(큰길이 안쪽으로 물러나 말림터 자리를 남긴다).
  // 가운데에 가장 가까운 만이 큰 잔교·생선 시장·모이는 곳. 뒷길은 그 뒤 짧은 고리 하나뿐이고 광장·가운데 십자 길은 없다.
  const coastStreet = theme === "coast" && form === "street" && !codeT;
  type CoastSpot = { x: number; kind: "pier" | "dock" | "nets" };
  const coastSpots: CoastSpot[] = [];
  let coastKeys: [number, number][] = [];
  if (coastStreet) {
    const sm = (x: number) => { let a = 0, n = 0; for (let t = x - 3; t <= x + 3; t += 1) if (t >= 0 && t < W) { a += shoreY[t]!; n += 1; } return a / n; };
    const x0 = 4, x1 = W - 12; // 동쪽 곶 앞에서 멈춘다
    const mean = Array.from({ length: x1 - x0 + 1 }, (_, i) => sm(x0 + i)).reduce((a, b) => a + b, 0) / (x1 - x0 + 1);
    // 큰 잔교 = 가운데 띠(0.38~0.62W)에서 물이 가장 깊이 파고든 만. 그다음 양쪽으로 11~17칸마다 한 자리씩 — 그 구간에서 만이 뚜렷하면 작은 부두, 아니면 가장 넓은 모래톱에 그물 말림터.
    let pierX = Math.round(W * 0.38); for (let x = pierX; x <= Math.round(W * 0.62); x += 1) if (sm(x) < sm(pierX)) pierX = x;
    coastSpots.push({ x: pierX, kind: "pier" });
    for (const dir of [1, -1]) {
      for (let x = pierX; ;) {
        const a = Math.max(x0, Math.min(x + dir * 11, x + dir * 17)), b = Math.min(x1, Math.max(x + dir * 11, x + dir * 17));
        if (b - a < 2) break;
        let bay = a, beach = a; for (let t = a; t <= b; t += 1) { if (sm(t) < sm(bay)) bay = t; if (sm(t) > sm(beach)) beach = t; }
        const sp: CoastSpot = sm(bay) < mean - 0.4 ? { x: bay, kind: "dock" } : { x: beach, kind: "nets" };
        coastSpots.push(sp); x = sp.x;
      }
    }
    coastSpots.sort((p, q) => p.x - q.x);
    // 그물 말림터가 하나도 없으면 가장 넓은 모래톱 하나를 말림터로(포구마다 그물은 말린다)
    if (!coastSpots.some((s) => s.kind === "nets")) { const docks = coastSpots.filter((s) => s.kind === "dock"); if (docks.length) docks.sort((p, q) => sm(q.x) - sm(p.x))[0]!.kind = "nets"; }
    const minShore = (x: number, r: number) => Math.min(...shoreY.slice(Math.max(0, x - r), Math.min(W, x + r + 1)));
    coastKeys = [[0, minShore(0, 6) - 4]];
    for (const sp of coastSpots) coastKeys.push([sp.x, minShore(sp.x, 3) - 3]);
    coastKeys.push([W - 1, minShore(W - 4, 3) - 4]);
    coastKeys.sort((p, q) => p[0] - q[0]);
    // 모래톱(말림터)에서는 큰길이 안쪽으로 물러난다 — 물가에서 6칸, 그리고 이웃 열쇠점보다 2줄 이상 안쪽(폭 2 길이 한 줄씩만 오르내리면 겹친 줄이 곧게 이어진다)
    for (let i = 1; i < coastKeys.length - 1; i += 1) {
      const sp = coastSpots.find((c) => c.x === coastKeys[i]![0]); if (sp?.kind !== "nets") continue;
      coastKeys[i]![1] = Math.min(coastKeys[i]![1] - 3, coastKeys[i - 1]![1] - 2, coastKeys[i + 1]![1] - 2);
    }
    const settle = () => { easeKeys(coastKeys, 0); for (const k of coastKeys) k[1] = Math.min(k[1], minShore(k[0], 3) - 3); }; // 물가에서 3칸 안쪽(폭 2 길 + 물가 한 줄)
    settle();
    // 폭 2 큰길의 한 줄이 40칸 넘게 곧게 이어지면(이웃 열쇠점 높이가 한 줄 차이로 오르내릴 때) 그 가운데 열쇠점을 2줄 안쪽으로 — 결과 길에서 직접 잰다
    const longestRow = (): { len: number; x: number } => {
      const ys: number[] = [];
      for (let x = 0; x < W; x += 1) { let k = 0; while (k < coastKeys.length - 2 && x > coastKeys[k + 1]![0]) k += 1; const [x0, y0] = coastKeys[k]!, [x1, y1] = coastKeys[k + 1]!; ys.push(Math.round(y0 + (y1 - y0) * smooth(x1 === x0 ? 0 : Math.min(1, Math.max(0, (x - x0) / (x1 - x0)))))); }
      let best = { len: 0, x: 0 };
      for (let r = Math.min(...ys); r <= Math.max(...ys) + 1; r += 1) { let run = 0; for (let x = 0; x <= W; x += 1) { if (x < W && (ys[x] === r || ys[x] === r - 1)) run += 1; else { if (run > best.len) best = { len: run, x: x - Math.ceil(run / 2) }; run = 0; } } }
      return best;
    };
    for (let t = 0; t < 6; t += 1) {
      const lr = longestRow(); if (lr.len <= 40) break;
      // 잔교·부두 자리 열쇠점은 물가에 붙어 있어야 하므로 옮기지 않는다 — 그 사이에 열쇠점을 하나 넣어(이웃과 12칸 이상) 안쪽으로 휘거나, 말림터·끝 열쇠점을 옮긴다
      const fixed = (i: number) => coastSpots.some((c) => c.x === coastKeys[i]![0] && c.kind !== "nets");
      const ins = coastKeys.findIndex((k) => k[0] > lr.x);
      const yr = (() => { const [xa, ya] = coastKeys[ins - 1]!, [xb, yb] = coastKeys[ins]!; return Math.round(ya + (yb - ya) * (lr.x - xa) / Math.max(1, xb - xa)); })();
      if (ins > 0 && lr.x - coastKeys[ins - 1]![0] >= 12 && coastKeys[ins]![0] - lr.x >= 12) coastKeys.splice(ins, 0, [lr.x, yr - 2]);
      else {
        let ki = -1; for (let i = 0; i < coastKeys.length; i += 1) if (!fixed(i) && (ki < 0 || Math.abs(coastKeys[i]![0] - lr.x) < Math.abs(coastKeys[ki]![0] - lr.x))) ki = i;
        if (ki < 0) break; coastKeys[ki]![1] -= 2;
      }
      settle();
    }
  }

  // ---------- 0. 지형(2026-10-11 「지형을 먼저 기획하고 그 위에 마을을」) ----------
  // 물 자리(강 곡선·해안선·못)가 정해진 지금 단 높이 격자를 만든다. 아래 모든 단계가 이 지형을 따른다:
  // 길은 단을 건너는 곳에서 매끈한 경사로로 오르고(3b), 집·밭·나무·소품은 한 단 위에만 앉고(fits), 문 앞 길은 경사로로만 단을 오른다(linkToRoad).
  const mainBase = theme === "coast"
    ? (form === "street" ? Math.min(...coastKeys.map((k) => k[1])) : Math.max(10, Math.min(yMainBase, Math.min(...shoreY) - 9))) : yMainBase;
  const terrain = codeT ? { name: (codeT.maxLevel > 0 ? "terraces" : "flat") as typeof terrainName, levels: Uint8Array.from(codeT.levels), northSeam: null, coves: [] as { x0: number; x1: number }[], note: codeT.note }
    : hf ? carveHeightFirstWater(hf, W, H, (x, y) => at(x, y) === WATERC, pondPlan)
    : planVillageTerrain({ W, H, theme, form, seed, water: (x, y) => at(x, y) === WATERC, riverLeft, mainBase, pond: pondPlan }, terrainName);
  const lv = terrain.levels;
  if (codeT) terrainName = terrain.name;
  const hasTerrain = lv.some((v) => v > 0);
  const rampCells = new Set<number>(); // 길 경사로 칸(코드 1~4) — 문 앞·소품 자리로 쓰지 않는다
  const ramps = new Array<number>(W * H).fill(0);
  /**
   * 언덕 뒤에서 주인공(24×32)이 온몸이 가려지는 칸인가: 같은 열 남쪽 k 줄째 칸이 k+1 칸 넘게 높다(두 칸 언덕 바로 뒤 1줄, 세 칸 언덕 뒤 2줄).
   * 윗면은 높이만큼 화면 위로 올라가 그려지므로 그 줄에 선 인물은 `min(32, (높이 차 − k + 1) × 16 + 뒤 비탈 8~12)` 화소가 덮인다 — 높이 차 ≥ k + 1 이면 32 화소 전부.
   * 높이 차 = k 인 줄(한 칸 언덕 바로 뒤, 두 칸 언덕 뒤 둘째 줄)은 머리 4~8px 이 남는다 — main 의 풀 둑 뒤와 같아 걷는 칸으로 둔다.
   * 남쪽 오르막 계단(깎은 계단)이 지나는 열은 계단 그림이 언덕을 파므로 가려지지 않는다.
   * 게임의 절벽 습관으로 만든 땅에만 본다(옛 땅·열쇠 없는 편집은 예전 그대로 — main 은 두 칸 풀 둑 바로 뒤 한 줄이 온몸 가려지는 걷는 칸이다).
   * 2026-11-15 오너 쪽 검토: 「플레이어가 걸어 들어가 안 보이게 되는 칸」 은 플레이 결함 — 길·문 앞은 이 칸을 피하고, 남는 빈 칸은 뒤 비탈 둑으로 올려 막는다(13 끝).
   */
  const hiddenBehind = (c: number): boolean => {
    if (!codeT?.habit || rampCells.has(c)) return false;
    for (let k = 1; k <= 6; k += 1) { const n = c + k * W; if (n >= W * H || rampCells.has(n)) return false; if (lv[n]! - lv[c]! >= k + 1) return true; }
    return false;
  };
  let rel: ReliefData | null = null; // 경사로까지 정한 뒤(3b) 만든다 — 문 앞 길 찾기가 단을 안다
  // 흩어진 마을의 갈래길은 마감에서 마지막 집 문 앞까지 깎인다 — 그 끝 토막과 거기 놓인 경사로를 믿고 자리를 고르지 않는다(울타리 문·대지 이어짐 계산)
  const branch = (c: number) => form === "scatter" && streets.some((st) => st.name === "갈래길" && st.cells.has(c));
  /** 계획 단계에서 믿을 수 있는 한 걸음: 단은 경사로로만, 갈래길 경사로는 믿지 않는다. */
  const trustStep = (x: number, y: number, nx: number, ny: number): boolean => {
    const c = idx(x, y), n = idx(nx, ny);
    if ((rampCells.has(n) || rampCells.has(c)) && (branch(n) || branch(c))) return false;
    return !rel || reliefAllowsStep(rel, x, y, nx, ny);
  };
  let rampCount = 0, cutCells = 0, rampFails = 0;

  planStep("물 자리");
  // ---------- 2. 큰길 ----------
  const streets: Street[] = [];
  const hStreet = (name: string, keys: [number, number][], width: number): Street => {
    keys.sort((a, b) => a[0] - b[0]); easeKeys(keys, 0);
    const cells = new Set<number>(); let prev = -999;
    for (let x = Math.max(0, keys[0]![0]); x <= Math.min(W - 1, keys[keys.length - 1]![0]); x += 1) {
      let k = 0; while (k < keys.length - 2 && x > keys[k + 1]![0]) k += 1;
      const [x0, y0] = keys[k]!, [x1, y1] = keys[k + 1]!;
      const y = Math.round(y0 + (y1 - y0) * smooth(x1 === x0 ? 0 : Math.min(1, Math.max(0, (x - x0) / (x1 - x0)))));
      for (let o = 0; o < width; o += 1) if (inMap(x, y + o)) cells.add(idx(x, y + o));
      if (prev !== -999 && Math.abs(y - prev) >= width) for (let yy = Math.min(y, prev); yy <= Math.max(y, prev); yy += 1) cells.add(idx(x, yy));
      prev = y;
    }
    const s = { name, cells, horizontal: true, width }; streets.push(s); return s;
  };
  const vStreet = (name: string, keys: [number, number][], width: number): Street => {
    keys.sort((a, b) => a[1] - b[1]); easeKeys(keys, 1);
    const cells = new Set<number>(); let prev = -999;
    for (let y = Math.max(0, keys[0]![1]); y <= Math.min(H - 1, keys[keys.length - 1]![1]); y += 1) {
      let k = 0; while (k < keys.length - 2 && y > keys[k + 1]![1]) k += 1;
      const [x0, y0] = keys[k]!, [x1, y1] = keys[k + 1]!;
      const x = Math.round(x0 + (x1 - x0) * smooth(y1 === y0 ? 0 : Math.min(1, Math.max(0, (y - y0) / (y1 - y0)))));
      for (let o = 0; o < width; o += 1) if (inMap(x + o, y)) cells.add(idx(x + o, y));
      if (prev !== -999 && Math.abs(x - prev) >= width) for (let xx = Math.min(x, prev); xx <= Math.max(x, prev); xx += 1) cells.add(idx(xx, y));
      prev = x;
    }
    const s = { name, cells, horizontal: false, width }; streets.push(s); return s;
  };
  /** 함수로 준 줄(yOf)을 따라가는 동서 길 — 등고선과 나란한 뒷길. 계단은 hStreet 와 같이 세로로 잇는다. */
  const hStreetFn = (name: string, x0: number, x1: number, yOf0: (x: number) => number, width: number): Street => {
    const cells = new Set<number>(); let prev = -999;
    // 길 끝 몇 칸 안에서 꺾이면 2~3칸 턱이 막다른 토막처럼 남는다 — 끝 7칸은 그 안에서 가장 북쪽 줄로 곧게(위로만 옮겨 높은 단에 남게)
    const a = Math.max(0, x0), b = Math.min(W - 1, x1);
    const top = (u: number, v: number) => { let m = H; for (let t = u; t <= v; t += 1) m = Math.min(m, yOf0(t)); return m; };
    const yOf = (x: number) => { if (b - a < 14) return yOf0(x); if (x <= a + 6 && a > 0) return top(a, a + 6); if (x >= b - 6 && b < W - 1) return top(b - 6, b); return yOf0(x); };
    for (let x = a; x <= b; x += 1) {
      const y = yOf(x);
      for (let o = 0; o < width; o += 1) if (inMap(x, y + o)) cells.add(idx(x, y + o));
      // 꺾이는 칸은 등고선 안쪽(더 남쪽까지 높은) 열에 — 올라가면 앞 열, 내려가면 이 열(길 전체가 높은 단에 남게)
      if (prev !== -999 && Math.abs(y - prev) >= width) { const cx = y < prev ? x - 1 : x; for (let yy = Math.min(y, prev); yy <= Math.max(y, prev) + width - 1; yy += 1) cells.add(idx(cx, yy)); }
      prev = y;
    }
    const s = { name, cells, horizontal: true, width }; streets.push(s); return s;
  };
  const yAt = (s: Street, x: number): number | null => { for (let y = 0; y < H; y += 1) if (s.cells.has(idx(x, y))) return y; return null; };

  /** x0→x1 구간에 12~16칸마다 열쇠점, 높이는 yBase ± 1~amp 로 번갈아(곧은 길 45칸 넘지 않게). 끝점 높이는 고정할 수 있다. */
  // tight: 고정한 끝(다리 앞뒤처럼 yBase 로 곧은 끝) 바로 옆 열쇠점을 12칸 거리·높이 차 amp 로 둔다 — 폭 2 길은 한 줄만 어긋나면 윗줄·아랫줄이
  // 이어져 곧은 줄로 남고, 열쇠점 차는 easeKeys 가 가로 거리 1/6 로 묶는다. 다리 앞뒤 곧은 길과 이웃 구간이 이어져 45칸 곧은 큰길이 났다(강가 88×56 seed 7).
  // tight 를 안 주면 예전과 같은 난수열·같은 결과.
  const wavy = (x0: number, x1: number, yBase: number, amp: number, yStart?: number, yEnd?: number, tight = false): [number, number][] => {
    const keys: [number, number][] = []; let sg = rand() < 0.5 ? 1 : -1;
    keys.push([x0, yStart ?? yBase + sg * ri(1, amp)]);
    const tS = tight && yStart !== undefined, tE = tight && yEnd !== undefined;
    if (tS && x1 - x0 >= 20) { sg = -sg; keys.push([x0 + 12, yBase + sg * amp]); }
    for (let x = keys[keys.length - 1]![0] + ri(12, 16); x < x1 - (tE ? 20 : 8); x += ri(12, 16)) { sg = -sg; keys.push([x, yBase + sg * ri(1, amp)]); }
    if (tE && x1 - 12 - keys[keys.length - 1]![0] >= 8) { sg = -sg; keys.push([x1 - 12, yBase + sg * amp]); }
    keys.push([x1, yEnd ?? yBase - sg * ri(1, amp)]);
    return keys;
  };

  // ---------- 2'. 코드 지형 위 자리와 길(options.codeTerrain) ----------
  // 조수가 고른 자리(layout)를 놓을 수 있는 가장 가까운 자리로 옮겨 잡고(옮긴 거리를 보고), 모이는 곳에서 맵 가장자리로 큰길(폭 2),
  // 문 앞마다 길망까지 골목(폭 1)을 계단 계약을 지키는 최소 비용 길로 낸다. 길이 지나는 단 경계는 3b 가 계단으로 만든다.
  const RESV = 13, RESV_DOOR = 14, PLAZA_HOLD = 15;
  type CodeSpot = { role: "landmark" | "anchor" | "work" | "house"; k: Kit; x: number; y: number; front: { x: number; y: number }; want: LayoutPoint; moved: number; /** 요청 건물이면 청한 낱말. */ asked?: string };
  // 늪 수상 마을(2026-10-30): 물 위 집 자리·널길 칸 — 물 칸을 널판 마루(땅)로 바꿔 짓는다. 12 단계에서 널판 바닥으로 칠한다.
  const swampDeck = new Set<number>();
  const onBog = (c: number) => theme === "swamp" && !!codeT && occ[c] === WATERC && codeT.water[c] === 2;
  const noFront = new Set(options.noFront ?? []); // 앞 판에서 갇혔던 문 앞 주머니 — 어느 건물도 문 앞 자리로 쓰지 않는다(spotOk · fits)
  const codePlan = codeT ? (() => {
    // 출구만 준 layout(요청의 「서쪽 길 끝 동굴」 → spec.exits)은 자리를 준 것이 아니다 — 자리는 자동, 출구는 그대로(2026-10-30 던전 작업자 dd1030g)
    const given = options.layout && (options.layout.gather || options.layout.houses?.length || options.layout.landmark || options.layout.anchor) ? options.layout : null;
    // 자동 배치(beodeulCodeLayout autoLayout)는 터의 높이(칸)에 값을 매긴다(높은 터일수록 모이는 곳으로 덜 고른다, 한 칸에 40) — 두 칸 단에 맞춘 값이다.
    // 절벽이 한 칸·세 칸인 게임에도 같은 땅이면 같은 터를 고르게, 높이를 두 칸 단 단위로 바꿔 준다(2026-11-15 프로브: 한 칸 절벽 게임이 윗단을 모이는 곳으로 골라
    // 30마을 가운데 6곳에서 못 닿는 윗단 칸·자리 실패가 늘었다). 두 칸 단이면 받은 땅 그대로다.
    const layT = codeT.tierStep === 2 ? codeT : { ...codeT, levels: codeT.levels.map((v) => (v / codeT.tierStep) * 2), areas: codeT.areas.map((a) => ({ ...a, level: (a.level / codeT.tierStep) * 2 })) };
    const auto0 = given ? null : autoLayout(layT, seed, Number.isFinite(houseLimit) ? houseLimit : (() => {
      // 집 수: 이름으로 청한 종류는 급이 정한다. 빌더가 고른 종류는 빌더가 원래 뽑던 수를 그대로 둔다 —
      // 급에 맞춰 집 수를 바꾸자 길이 달라져 좁은 단에서 계단 하나가 서지 못하고(탐침 coast-plaza-terraces-11: 문 앞 못 닿음 0 → 3) 윗단에 닿는 길이 줄었다.
      const n = ri(5, 8);
      return villageKind && options.kind ? kindHouseCount : n;
    })(), theme === "river" || theme === "coast" || !!options.fishing);
    const layout: VillageLayout = given ?? { ...auto0!, ...(options.layout?.exits?.length ? { exits: options.layout.exits } : {}) };
    const report = { auto: !given, moved: [] as string[], failed: [] as string[], roadsFailed: [] as string[], requested: { houses: layout.houses?.length ?? 0 } };
    const spots: CodeSpot[] = [];
    // 장면 터(마을 종류)의 칸 — 집은 여기 앉지 않고 길은 되도록 돌아간다(막지는 않는다: 터가 길을 막자 단을 건너는 계단 자리가 밀려 문 앞이 끊겼다).
    const yardHold = new Set<number>();
    let frontOnYard = false; // 마당 테두리 집을 앉히는 동안만: 문 앞이 비워 둔 마당 칸이어도 된다
    let seatAlso: ((k: Kit, x: number, y: number) => boolean) | null = null; // 마당 배치가 종류의 일터를 앉히는 동안만: 그 자리 곁에 일터 장면 터가 설 수 있어야 한다
    const spotOk = (k: Kit, x: number, y: number): boolean => {
      if (!k.door || x < 1 || y < 1 || x + k.w > W - 1 || y + k.h > H - 2) return false;
      const L0 = lv[idx(x, y)]!;
      for (let j = -1; j <= k.h; j += 1) for (let i = -1; i <= k.w; i += 1) {
        const X = x + i, Y = y + j; if (!inMap(X, Y)) continue; const c = idx(X, Y);
        if (i >= 0 && j >= 0 && i < k.w && j < k.h) { if ((occ[c] !== FREE && !onBog(c)) || lv[c] !== L0 || yardHold.has(c)) return false; }
        else if (occ[c] === RESV) return false; // 이웃 건물과 한 칸 띄운다
      }
      for (let i = 0; i < k.w; i += 1) for (let kk = 1; kk <= 2; kk += 1) { const Y = y + k.h - 1 + kk; if (Y < H && lv[idx(x + i, Y)]! > L0 + kk - 1) return false; }
      const fx = x + k.door.dx, fy = y + k.door.dy + 1; if (!inMap(fx, fy + 1)) return false; const f = idx(fx, fy);
      return (occ[f] === FREE || onBog(f) || (frontOnYard && occ[f] === PLAZA_HOLD)) && !yardHold.has(f) && lv[f] === L0 && lv[f + W]! >= L0 && (occ[f + W] !== WATERC || onBog(f + W)) && !hiddenBehind(f) && !noFront.has(f);
    };
    const place = (role: CodeSpot["role"], ks: Kit[], want: YardWant, maxR = 9): CodeSpot | null => {
      for (let r = 0; r <= maxR; r += 1) {
        const ring: [number, number][] = [];
        for (let dy = -r; dy <= r; dy += 1) for (let dx = -r; dx <= r; dx += 1) if (Math.max(Math.abs(dx), Math.abs(dy)) === r) ring.push([dx, dy]);
        ring.sort((a, b) => Math.hypot(a[0], a[1] * 1.3) - Math.hypot(b[0], b[1] * 1.3));
        for (const [dx, dy] of ring) for (const k of ks) {
          // corner(마당 테두리 줄): (x,y) 는 집 아랫줄의 왼쪽·오른쪽 모서리 — 그 밖에는 집 가운데
          const x = want.corner === "sw" ? want.x + dx : want.corner === "se" ? want.x + dx - k.w + 1 : want.x + dx - Math.floor(k.w / 2), y = want.corner ? want.y + dy - k.h + 1 : want.y + dy - Math.floor(k.h / 2);
          if ((want.maxW && k.w > want.maxW) || !spotOk(k, x, y) || (want.tier !== undefined && lv[idx(x, y)] !== want.tier) || (seatAlso && !seatAlso(k, x, y))) continue;
          // 늪: 물 위 집은 둘레 한 칸까지 널판 마루(말뚝 위 마루) — 집 칸·문 앞도 물이면 마루
          if (theme === "swamp") for (let j = -1; j <= k.h + 1; j += 1) for (let i = -1; i <= k.w; i += 1) { const X = x + i, Y = y + j; if (inMap(X, Y) && onBog(idx(X, Y))) { swampDeck.add(idx(X, Y)); occ[idx(X, Y)] = FREE; } }
          for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) occ[idx(x + i, y + j)] = RESV;
          const front = { x: x + k.door!.dx, y: y + k.door!.dy + 1 }; occ[idx(front.x, front.y)] = RESV_DOOR;
          const sp: CodeSpot = { role, k, x, y, front, want, moved: Math.round(Math.hypot(dx, dy)) };
          if (sp.moved >= 3 && want.maxR === undefined) report.moved.push(`${role}(${want.x},${want.y})→(${x + Math.floor(k.w / 2)},${y + Math.floor(k.h / 2)}) ${sp.moved}칸`);
          spots.push(sp); return sp;
        }
      }
      if (maxR < 9 || want.maxR !== undefined) return null; // 먼저 보는 짧은 고리(요청 크기 무리만)·마당 둘레 자리 — 실패로 적지 않는다
      report.failed.push(`${role}(${want.x},${want.y}) — 9칸 안에 한 단 평지 자리가 없다`);
      return null;
    };
    const snapFree = (p: LayoutPoint): number => {
      let best = -1, bd = Infinity;
      for (let y = 1; y < H - 1; y += 1) for (let x = 1; x < W - 1; x += 1) { const c = idx(x, y); if (occ[c] !== FREE) continue; const d = Math.hypot(x - p.x, y - p.y); if (d < bd) { bd = d; best = c; } }
      return best;
    };
    // 모이는 곳을 먼저 잡고 광장 자리(판석 덩이)를 비워 둔다 — 집이 먼저 들어서면 광장이 0칸이 됐다(2026-10-30 ab12 장터 마을 「광장·우물·노점이 없다」)
    const gWant = layout.gather ?? { x: Math.round(W / 2), y: Math.round(H / 2) };
    let g0 = snapFree(gWant);
    let gx = g0 % W, gy = Math.floor(g0 / W);
    if (Math.hypot(gx - gWant.x, gy - gWant.y) >= 3) report.moved.push(`gather(${gWant.x},${gWant.y})→(${gx},${gy})`);
    const plazaHold: number[] = [];
    {
      // 광장이 없는 모이는 곳(우물·좌판)도 둘레 두 칸은 비워 둔다 — 집이 모이는 곳을 에워싸 큰길·골목이 모두 막혔다(ab r6 강가 마을)
      const big = form === "plaza", shaped = big ? squareLook(5, 3) : undefined;
      const rx = shaped ? shaped.rx + 1 : big ? 5.5 : 2.5, ry = shaped ? shaped.ry + 0.6 : big ? 3.5 : 2.5;
      const gl = lv[g0]!;
      for (let y = gy - Math.ceil(ry - 0.5); y <= gy + Math.ceil(ry - 0.5); y += 1) for (let x = gx - Math.ceil(rx - 0.5); x <= gx + Math.ceil(rx - 0.5); x += 1) {
        if (!inMap(x, y) || (shaped?.rect ? Math.abs(x - gx) > rx || Math.abs(y - gy) > ry : ((x - gx) / rx) ** 2 + ((y - gy) / ry) ** 2 > 1)) continue; const c = idx(x, y);
        if (occ[c] === FREE && lv[c] === gl) { occ[c] = PLAZA_HOLD; plazaHold.push(c); }
      }
    }
    const shuffled = <T,>(xs: readonly T[]): T[] => xs.map((v) => ({ v, r: rand() })).sort((a, b) => a.r - b.r).map((o) => o.v);
    const doorKits = (ids: readonly string[]) => have(ids).filter(doorAtBottom).map(K);
    // 요청 건물(options.buildings · layoutKits): 첫째는 큰 건물(anchor) 자리를 쓴다 — 조수가 anchor 자리를 주었으면 거기, 아니면 모이는 곳 가장자리.
    // 나머지는 그 곁에 줄지어 선다. 자동 배치(마당 먼저)는 마당의 여관 자리(북쪽 줄, 문이 마당을 본다)에 앉힌다 — 아래 seat("anchor").
    const bgenFirst = (ks: readonly Kit[]) => [...shuffled(ks.filter((k) => k.id.includes("-bgen-"))), ...shuffled(ks.filter((k) => !k.id.includes("-bgen-")))];
    const askedFree = (word: string) => bgenFirst(askedPool.get(word) ?? []).filter((k) => !spots.some((sp) => sp.k.id === k.id));
    const isSeated = (word: string) => spots.some((sp) => sp.asked === word);
    const tag = (sp: CodeSpot | null, word: string): CodeSpot | null => { if (sp) sp.asked = word; return sp; };
    /** 모이는 곳 가장자리: 북쪽(문 앞이 광장 윗줄에 닿는다) → 서 → 동, 그래도 없으면 모이는 곳에서 가까운 한 단 평지(14칸까지). bgen 대형 건물을 먼저 시도하고 터가 좁으면 일반 건물로 폴백한다. */
    const seatByGatherPool = (ks: readonly Kit[], word: string, box?: { x0: number; x1: number; y0: number }): CodeSpot | null => {
      if (!ks.length) return null;
      const hold = plazaHold.length ? plazaHold : [g0];
      const bx0 = box?.x0 ?? Math.min(...hold.map((c) => c % W)), bx1 = box?.x1 ?? Math.max(...hold.map((c) => c % W)), by0 = box?.y0 ?? Math.min(...hold.map((c) => Math.floor(c / W)));
      for (const side of ["n", "w", "e"] as const) for (const k of ks) {
        const want: YardWant = side === "n" ? { x: gx - k.door!.dx, y: by0 - 2, corner: "sw", maxR: 4 } : side === "w" ? { x: bx0 - 1 - k.w, y: gy - 1, corner: "sw", maxR: 4 } : { x: bx1 + 2, y: gy - 1, corner: "sw", maxR: 4 };
        const sp = place("anchor", [k], want, 4); if (sp) return tag(sp, word);
      }
      return tag(place("anchor", [...ks], { x: gx, y: by0 - 5, maxR: 14 }, 14), word);
    };
    const seatByGather = (word: string, box?: { x0: number; x1: number; y0: number }): CodeSpot | null => {
      const ks = askedFree(word); if (!ks.length) return null;
      const bgenKs = ks.filter((k) => k.id.includes("-bgen-")), restKs = ks.filter((k) => !k.id.includes("-bgen-"));
      return seatByGatherPool(bgenKs, word, box)
        ?? seatByGatherPool(restKs, word, box)
        ?? tag(place("anchor", ks, { x: gx, y: gy, maxR: Math.max(W, H) }, Math.max(W, H)), word);
    };
    /** 이미 선 요청 건물 곁(동 → 서, 아랫줄을 맞춘다) — 없으면 모이는 곳 가장자리. */
    const seatBeside = (word: string, by: CodeSpot): CodeSpot | null => {
      const ks = askedFree(word); if (!ks.length) return null;
      const foot = by.y + by.k.h - 1;
      for (const k of ks) { const sp = place("anchor", [k], { x: by.x + by.k.w + 1, y: foot, corner: "sw", maxR: 4 }, 4) ?? place("anchor", [k], { x: by.x - 2, y: foot, corner: "se", maxR: 4 }, 4); if (sp) return tag(sp, word); }
      return seatByGather(word);
    };
    /** 큰 건물 자리를 쓰는 요청 건물(조수가 anchor 에 적은 kit 이 먼저, 없으면 청한 첫 건물)과 그 뒤에 설 나머지. */
    const anchorWord = options.layoutKits?.anchor?.trim() && askedPool.get(options.layoutKits.anchor.trim())?.length ? options.layoutKits.anchor.trim() : askedWords.find((w) => askedPool.get(w)?.length);
    const restWords = askedWords.filter((w) => w !== anchorWord && askedPool.get(w)?.length);
    const seatRest = (by: CodeSpot | null): void => { let last = by; for (const w of restWords) { if (isSeated(w)) continue; const sp = last ? seatBeside(w, last) : seatByGather(w); if (sp) last = sp; } };
    if (layout.landmark) {
      const word = options.layoutKits?.landmark?.trim(), mine = word ? askedFree(word) : [];
      const landmarkPool = roofs === "classic" ? CLASSIC_LANDMARKS : (TIER_LANDMARKS[theme] ?? spec.anchors);
      const ks = mine.length ? mine : shuffled(doorKits(culturePool(landmarkPool)));
      if (ks.length) { const sp = place("landmark", ks, layout.landmark) ?? (mine.length ? place("landmark", mine, { ...layout.landmark, maxR: 16 }, 16) : null); if (mine.length) tag(sp, word!); }
    }
    const bgenDefaultAnchors = !gameLook?.houses && roofs !== "log" && (ground.rank === "town" || form === "plaza")
      ? (theme === "coast" ? BGEN_COAST_ANCHORS : theme === "river" ? BGEN_CIVIC_ANCHORS : [])
      : [];
    const classicAnchorIds = theme === "coast" ? CLASSIC_COAST_ANCHORS : CLASSIC_ANCHORS;
    const anchorIds = roofs === "classic" && have(classicAnchorIds).length
      ? classicAnchorIds
      : roofs === "medieval" && have(MEDIEVAL_ANCHORS).length
        ? MEDIEVAL_ANCHORS
        : [...bgenDefaultAnchors, ...culturePool(spec.anchors)];
    if (anchorWord) {
      // 조수가 준 자리에 먼저(9칸 안, bgen 우선), 못 앉으면 모이는 곳 가장자리 — 요청 건물은 큰 건물이라 준 자리 둘레에 한 단 평지가 없을 수 있다
      const af = askedFree(anchorWord);
      const afBgen = af.filter((k) => k.id.includes("-bgen-")), afRest = af.filter((k) => !k.id.includes("-bgen-"));
      const sp = (layout.anchor
        ? tag(
          (afBgen.length ? place("anchor", afBgen, { ...layout.anchor, maxR: 9 }, 9) : null)
          ?? (afRest.length ? place("anchor", afRest, { ...layout.anchor, maxR: 9 }, 9) : null),
          anchorWord,
        )
        : null) ?? seatByGather(anchorWord);
      seatRest(sp);
    } else if (layout.anchor) {
      const ks = bgenFirst(doorKits(anchorIds)).filter((k) => !spots.some((sp) => sp.k.id === k.id));
      const ksBgen = ks.filter((k) => k.id.includes("-bgen-")), ksRest = ks.filter((k) => !k.id.includes("-bgen-"));
      if (ksBgen.length) {
        const failedBefore = report.failed.length;
        const seated = place("anchor", ksBgen, layout.anchor);
        if (!seated && ksRest.length) { report.failed.length = failedBefore; place("anchor", ksRest, layout.anchor); }
      } else if (ksRest.length) place("anchor", ksRest, layout.anchor);
    }
    // 일터 건물은 종류가 정한다(대장간 마을의 대장간·방앗간 마을의 방앗간) — 종류에 일터 건물이 없으면(나루터·빨래터) 세우지 않는다.
    const kindWork = villageKind ? doorKits(villageKind.work) : [];
    // 일터 건물: 씨앗이 고른 차례대로 한 킷씩 가까운 자리(4칸)를 먼저 본다 — 고리 거리마다 모든 킷을 시험하면 늘 같은 킷이 먼저 맞아
    // 포구 마을 여섯 판이 모두 회벽 화물 창고(rv-r2-06)였다(2026-11-16 av2-variety 탐침: ware0 은 한 번도 서지 않았다). 다 안 맞으면 예전처럼 모두 함께. 게임 열쇠가 없으면(옛 저장본·사람 편집) 예전 그대로.
    if (layout.work && !(villageKind && !villageKind.work.length)) {
      // 이미 선 킷(청한 건물)은 다시 세우지 않는다.
      const lowWorkPool = roofs === "classic" ? [...CLASSIC_WORKS, ...(LOW_WORKS[theme] ?? [])] : (LOW_WORKS[theme] ?? []);
      const ks = shuffled(kindWork.length ? kindWork : doorKits(lowWorkPool))
        .filter((k) => !spots.some((sp) => sp.k.id === k.id));
      if (ks.length && !(activeKitLook() && ks.some((k) => !!place("work", [k], layout.work!, 4)))) {
        place("work", ks, layout.work, !given && kindWork.length ? Math.max(W, H) : 9);
      }
    }
    // 장면 터(마을 종류): 일터 문 곁 마당과 모이는 곳 곁 자리를 집·길보다 먼저 비워 둔다 — 뒤에 찾으면 집·길·밭이 그 곁을 다 차지해
    // 종류의 주 장면(대장간 마당·포도 짜는 마당)이 설 자리가 없다(탐침: 일터 장면 38 가운데 10이 자리 없음). 길은 이 터를 돌아간다.
    // 마당 먼저 배치(beodeulYardLayout)가 일터와 집을 다시 앉히면 이 터도 그 일터 곁에 다시 잡는다(workOnly — 모이는 곳 장면은 그 마당 칸에 선다).
    const sceneYards = { work: [] as number[], gather: [] as number[] };
    let yardKeep: ReadonlySet<number> | null = null; // 선 마당의 칸 — 일터 장면 터가 마당을 차지하지 않는다(마당은 집 문 앞이고 모이는 곳 장면의 자리다)
    const sceneKit = (id: string) => kitIndex.get(id);
    const workSceneBox = (() => { const sc = villageKind && options.sceneYards !== false ? villageKind.scenes.find((s0) => s0.at === "work") : undefined; return sc ? sceneFootprint(sc, sceneKit) : null; })();
    // 터가 설 수 있는 네모인가(한 단 빈 땅, 아랫줄 한 줄 더) — 설 수 있으면 그 칸들
    const yardCellsAt = (x0: number, y0: number, w: number, h: number): number[] | null => {
      if (x0 < 2 || y0 < 2 || x0 + w > W - 2 || y0 + h > H - 3) return null;
      const L0 = lv[idx(x0, y0)]!; const cells: number[] = [];
      for (let j = 0; j <= h; j += 1) for (let i = 0; i < w; i += 1) { const c = idx(x0 + i, y0 + j); if (occ[c] !== FREE || lv[c] !== L0 || codeT.water[c] || yardHold.has(c) || yardKeep?.has(c)) return null; if (j < h) cells.push(c); }
      return cells;
    };
    // 일터 장면 터의 후보: 건물 발치 줄 옆(왼쪽·오른쪽)이 먼저, 안 되면 문에서 일곱 칸 안의 가까운 빈 네모 — 문 줄(문 앞에서 남쪽 세 칸)은 덮지 않는다.
    const workYardTries = (ws: { y: number; k: Kit; front: { x: number; y: number } }, wf: { w: number; h: number }): [number, number, number][] => {
      const foot = ws.y + ws.k.h - 1, door = ws.front;
      const tries: [number, number, number][] = [];
      for (let y = door.y - 7 - wf.h; y <= door.y + 7; y += 1) for (let x = door.x - 7 - wf.w; x <= door.x + 7; x += 1) {
        if (x <= door.x && x + wf.w > door.x && y <= door.y + 3 && y + wf.h > ws.y) continue;
        const gx0 = door.x < x ? x - door.x : door.x > x + wf.w - 1 ? door.x - (x + wf.w - 1) : 0, gy0 = door.y < y ? y - door.y : door.y > y + wf.h - 1 ? door.y - (y + wf.h - 1) : 0;
        const g = Math.max(gx0, gy0); if (g < 1 || g > 7) continue;
        tries.push([x, y, g * 2 + Math.abs(y + wf.h - 1 - foot) * 0.7]);
      }
      return tries.sort((p, q) => p[2] - q[2] || p[1] - q[1] || p[0] - q[0]);
    };
    // 마당 배치는 일터를 집 뒤 마을 몸 바깥에 맨 나중에 앉힌다 — 그 곁에 터가 설 빈 네모가 없으면 종류의 주 장면(방앗간 마당·가마 마당)이 서지 못한다
    // (종류 탐침 38판: 일터 장면 일곱이 자리 없음). 건물을 그 자리에 앉혔다 치고 터 후보가 하나라도 서는지 본다.
    const workHasRoom = (k: Kit, x: number, y: number): boolean => {
      if (!workSceneBox) return true;
      const front = { x: x + k.door!.dx, y: y + k.door!.dy + 1 }, was: [number, number][] = [];
      for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) { const c = idx(x + i, y + j); was.push([c, occ[c]!]); occ[c] = RESV; }
      { const c = idx(front.x, front.y); was.push([c, occ[c]!]); occ[c] = RESV_DOOR; }
      const ok = workYardTries({ y, k, front }, workSceneBox).some(([tx, ty]) => !!yardCellsAt(tx, ty, workSceneBox.w, workSceneBox.h));
      for (const [c, v] of was) occ[c] = v;
      return ok;
    };
    const holdSceneYards = (workOnly = false): void => {
      yardHold.clear(); sceneYards.work.length = 0; sceneYards.gather.length = 0;
      if (!villageKind || options.sceneYards === false) return;
    {
      const hold = (into: number[], x0: number, y0: number, w: number, h: number): boolean => {
        const cells = yardCellsAt(x0, y0, w, h); if (!cells) return false;
        for (const c of cells) { yardHold.add(c); into.push(c); }
        return true;
      };
      const kitOf = sceneKit;
      const ws = spots.find((sp) => sp.role === "work"), wf = workSceneBox;
      if (ws && wf) workYardTries(ws, wf).some(([x, y]) => hold(sceneYards.work, x, y, wf.w, wf.h));
      const gScene = workOnly ? undefined : villageKind.scenes.find((sc) => sc.at === "commons" || sc.at === "plaza"), gf = gScene ? sceneFootprint(gScene, kitOf, gScene.at === "plaza") : null;
      if (gf) {
        const far = form === "plaza" ? 7 : 4;
        // 큰길은 모이는 곳에서 출구 쪽으로 곧게 난다 — 그 줄에 걸친 자리는 뒤로 미룬다(터가 큰길 줄을 막으면 길이 돌아 단을 건너는 계단 자리가 밀린다).
        const ew = layout.exits?.length ? layout.exits.some((e) => e === "west" || e === "east") : W >= H;
        const across: [number, number][] = [[gx - Math.floor(gf.w / 2), gy - far - gf.h + 2], [gx - Math.floor(gf.w / 2), gy + far - 1], [gx + far, gy - gf.h - 1], [gx - far - gf.w + 1, gy - gf.h - 1], [gx + far, gy + 3], [gx - far - gf.w + 1, gy + 3]];
        const along: [number, number][] = [[gx + far, gy - Math.floor(gf.h / 2)], [gx - far - gf.w + 1, gy - Math.floor(gf.h / 2)], [gx + far, gy + 1], [gx - far - gf.w + 1, gy + 1], [gx + far, gy - gf.h], [gx - far - gf.w + 1, gy - gf.h]];
        const tries = ew ? [...across, ...along] : [...along, ...across];
        tries.some(([x, y]) => hold(sceneYards.gather, x, y, gf.w, gf.h));
      }
    }
    };
    holdSceneYards();
    const last: string[] = [];
    const houseUse = new Map<string, number>();
    // 조수가 집 자리를 주면 그 수가 정한다(12채까지) — size 의 집 수(3~5)는 자동 배치에만
    // 집 종류(2026-10-30 3판 「같은 작은 집 반복」): 예전엔 직전 두 채만 피해 같은 그림이 서너 번 나왔다. 이제 덜 쓴 그림부터 고르고,
    // 조수가 houses[].kind(small·medium·large)를 주면 그 크기 무리(폭 4 이하·5~6·7 이상)에서 고른다.
    const housePool = [...new Map([...houses, ...accentHouses].map(K).filter((k) => k.w <= 9).map((k) => [k.id, k] as const)).values()].sort((a, b) => a.w * a.h - b.w * b.h);
    // 크기 무리는 넓이 셋으로 나누면 4칸 폭 작은 집이 「보통」까지 차지했다(ab r11 포구: 작은 빨간 지붕 집 넷이 나란히) — 폭으로 나눈다.
    const classOf = (k: Kit): string => (k.w <= 4 ? "small" : k.w <= 6 ? "medium" : "large");
    const kindPool = (kind: string | undefined) => { const p0 = kind ? housePool.filter((k) => classOf(k) === kind) : housePool; if (kind && !p0.length) missingHouseKinds.add(kind); return p0.length ? p0 : housePool; };
    const classUse = new Map<string, number>();
    const seatHouse = (want: YardWant): CodeSpot | null => {
      const pool = kindPool((want as { kind?: string }).kind);
      // 덜 쓴 크기 무리 → 덜 쓴 그림 순(같은 폭 작은 집끼리는 그림이 달라도 비슷해 보인다)
      const order = shuffled(pool).sort((a, b) => (classUse.get(classOf(a)) ?? 0) - (classUse.get(classOf(b)) ?? 0) || (houseUse.get(a.id) ?? 0) - (houseUse.get(b.id) ?? 0));
      const first = order.slice(0, 6);
      // 큰 집(9×9·6×11)만 뽑히면 좁은 단에 하나도 못 앉았다(2026-10-30 다랑이 마을 8채 중 1채) — 가장 작은 집 셋을 뒤에 붙인다
      const small = [...housePool, ...have(spec.houses).filter(doorAtBottom).map(K)].filter((k) => !first.includes(k)).sort((a, b) => (houseUse.get(a.id) ?? 0) - (houseUse.get(b.id) ?? 0) || a.w * a.h - b.w * b.h).slice(0, 3);
      // 고리 거리가 바깥 반복이라 거리 0 에 맞는 작은 대체 집이 거리 1 의 보통 집을 이겼다(2026-10-30 실조수 opus: medium·large 요청 6채가 모두 폭 4) —
      // 요청 크기 무리만으로 4칸 안을 먼저 찾고, 없을 때만 작은 집까지 넣어 9칸까지 찾는다
      // 씨앗이 앞에 세운 집 셋을 한 채씩 먼저 가까운 자리(4칸)에서 본다 — 고리 거리마다 여섯 채를 다 시험하면 가장 작은 4×6 집(h112_0·h119_0)이 늘 먼저 맞아
      // 여섯 게임의 «작은 집» 이 모두 같은 두 채였다(2026-11-16 av2-variety 탐침). 안 맞으면 예전 차례 그대로. 게임 열쇠가 없으면 예전 그대로.
      let sp: CodeSpot | null = null;
      if (activeKitLook()) for (const k of order.slice(0, 3)) { sp = place("house", [k], want, Math.min(4, want.maxR ?? 4)); if (sp) break; }
      sp = sp ?? ((want as { kind?: string }).kind ? place("house", first, want, Math.min(4, want.maxR ?? 4)) : null) ?? place("house", [...first, ...small], want, want.maxR);
      // 집이 먼저다: 장면 터 때문에 집 한 채가 앉을 한 단 평지를 못 찾았으면 터를 풀고 그 집을 다시 앉힌다 — 장면은 뒤에 남은 빈 땅에서 자리를 찾는다
      // (형태 탐침 54판 · 게임 열쇠: 터를 둔 채로는 집 239 → 229).
      // 터를 풀어도 그 집이 못 앉으면(터 탓이 아니다) 터는 그대로 둔다 — 터만 잃고 길·계단 자리가 달라져 문 앞이 끊겼다(형태 탐침 river-plaza-highland-11).
      // 이름으로 청한 종류는 터가 먼저다(그 종류의 장면을 보려고 청한 마을이다 — 터를 풀자 등대 곶의 신호 터·조선소의 밧줄 꼬는 길이 설 자리를 잃었다).
      if (!sp && yardHold.size && !options.kind) {
        const held = [...yardHold], work = [...sceneYards.work], gather = [...sceneYards.gather];
        report.failed.pop(); yardHold.clear(); sceneYards.work.length = 0; sceneYards.gather.length = 0;
        sp = place("house", [...first, ...small], want, want.maxR);
        if (!sp) { for (const c of held) yardHold.add(c); sceneYards.work.push(...work); sceneYards.gather.push(...gather); }
      }
      if (sp) { last.push(sp.k.id); if (last.length > 2) last.shift(); houseUse.set(sp.k.id, (houseUse.get(sp.k.id) ?? 0) + 1); classUse.set(classOf(sp.k), (classUse.get(classOf(sp.k)) ?? 0) + 1); }
      return sp;
    };
    const houseWants = (layout.houses ?? []).slice(0, given ? 12 : Number.isFinite(houseLimit) ? houseLimit : 24);
    for (const want of houseWants) seatHouse(want);
    // 길 — 단은 계단으로만(곧게 3칸 온 뒤 건너고 건넌 뒤 3칸 곧게), 두 단 넘는 낭떠러지는 못 건넌다. 강은 곧게 널다리로.
    const network = new Set<number>();
    const fords: number[] = [];
    // 단을 건너는 걸음은 깎은 계단 조각이 설 자리만(3b placeCut 과 같은 계약): 폭 2 창(side +1 = x·x+1, −1 = x−1·x)의 양옆이 같은 절벽 면이고,
    // 발치 줄(남쪽 오르막은 낮은 쪽 단 차 + 2줄)과 들머리 줄이 그 창에서 낮은 단, 너머 줄이 높은 단이어야 한다. fresh = 넓힐 열은 아직 길이 아니다.
    const cutFits = (c: number, n: number, side: 1 | -1, fresh: boolean): boolean => {
      const hiC = lv[n]! > lv[c]! ? n : c, loC = hiC === n ? c : n, lo = lv[loC]!, hi = lv[hiC]!;
      if (hi - lo > CUT_MAX_RISE) return false;
      const x = loC % W, b0 = (loC - x) / W, up = hiC > loC ? 1 : -1, len = up > 0 ? reverseCutLength(hi - lo) : 1;
      const rows = Array.from({ length: len + 1 }, (_, j) => b0 - j * up);
      if (rows.some((y) => y < 0 || y >= H)) return false;
      const colOk = (X: number, extra: boolean) => X >= 0 && X < W && lv[(b0 + up) * W + X] === hi && rows.every((y) => { const k = y * W + X; return lv[k] === lo && !codeT.water[k] && occ[k] !== RESV && occ[k] !== BLD && occ[k] !== KEEP && !(extra && network.has(k)); });
      const flank = (X: number) => X < 0 || X >= W || !!codeT.water[b0 * W + X] || (lv[b0 * W + X] === lo && lv[(b0 + up) * W + X] === hi)
        // 3b 가 다듬을 수 있는 옆면(두 칸 다 빈 땅) — placeCut trueFlank 와 같다
        || [b0 * W + X, (b0 + up) * W + X].every((k) => occ[k] === FREE && !codeT.water[k] && !network.has(k));
      const a = side > 0 ? x : x - 1;
      return colOk(x, false) && colOk(x + side, fresh) && flank(a - 1) && flank(a + 2);
    };
    const crossOk = (wide: boolean) => (c: number, n: number): boolean => cutFits(c, n, 1, !wide) || (!wide && cutFits(c, n, -1, true));
    let woodsAt: Set<number> | null = null; // 자동 배치가 남긴 숲 몫 칸 — 길이 비켜 간다(길이 숲 몫을 가로지르면 덩이가 설 폭이 안 남는다)
    const grid = (wide: boolean) => ({
      W, H, lv, crossOk: crossOk(wide),
      blocked: (c: number) => occ[c] === RESV || occ[c] === BLD || occ[c] === KEEP || (occ[c] === WATERC && codeT.water[c] !== 1 && !onBog(c)),
      ford: (c: number) => occ[c] === WATERC && codeT.water[c] === 1,
      extra: (c: number) => {
        const x = c % W, y = (c - x) / W; let e = network.has(c) ? -0.55 : 0;
        if (woodsAt?.has(c)) e += 3;
        if (y + 1 < H && lv[c + W]! < lv[c]!) e += 1.2; // 절벽 끝 바로 위
        if (hiddenBehind(c)) e += 6; // 언덕 뒤 가려지는 줄 — 길이 그 줄을 따라가지 않게(건너는 한두 칸은 된다)
        const edge = Math.min(x, y, W - 1 - x, H - 1 - y); if (edge === 0) e += 1.5; else if (edge === 1) e += 0.8; // 맵 테두리를 따라 기는 길
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { const v = at(x + dx, y + dy); if (v === RESV) e += 0.8; else if (v === WATERC && theme !== "swamp") e += 0.4; }
        if (yardHold.has(c)) e += 6; // 장면 터는 돌아가는 편이 싸다 — 다른 길이 없으면 가로지른다
        if (onBog(c)) e += 0.6; // 늪 널길: 물을 건너도 되지만 진흙 섬이 가까우면 섬을 탄다
        return e;
      },
      wide,
    });
    // 한 번에 오르는 단 차 = 절벽 한 단(게임의 절벽 습관에 따라 1~3칸, 예전에는 늘 2). 길 찾기는 단 차(칸)만큼 곧은 구간을 늘리고 오르는 값을 곱한다 —
    // 절벽이 한 칸이든 세 칸이든 「한 단 건너기」 의 곧은 구간(앞뒤 네 걸음)과 값(12)이 두 칸 절벽과 같게 맞춘다(같은 땅이면 절벽 높이와 상관없이 같은 길이 난다).
    const ts = codeT.tierStep;
    const opts = (wide: boolean) => ({ maxStep: ts, before: 5 - ts, after: 5 - ts, turnCost: wide ? 2.2 : 1.4, climbCost: 12 / ts, fordCost: 4, wide, climbNS: true });
    for (const c of plazaHold) if (occ[c] === PLAZA_HOLD) occ[c] = FREE;
    const paths: { name: string; cells: number[]; width: number }[] = [];
    // 출구는 그 가장자리 가운데 쪽(양끝 20% 밖)에 먼저 낸다 — 가장자리 전체를 받으면 북쪽 출구가 서쪽 가장자리 열을 타고 올라가 (0,0) 구석으로 나갔다(4판 출구 시험 셋째 판).
    const edgeOf = (e: string, mid = true) => (c: number) => { const x = c % W, y = (c - x) / W;
      const inX = !mid || (x >= W * 0.2 && x <= W * 0.8), inY = !mid || (y >= H * 0.2 && y <= H * 0.8);
      return e === "west" ? x === 0 && inY : e === "east" ? x === W - 1 && inY : e === "north" ? y === 0 && inX : y === H - 1 && inX; };
    const exits = layout.exits?.length ? layout.exits : (W >= H ? ["west", "east"] as const : ["north", "south"] as const);
    // 자동 배치는 마당 먼저(beodeulYardLayout.ts): 한 단 마른 터에 마당을 잡고 여관·집이 그 테두리에 문을 마당으로 내고 선다. 남는 집은 두세 채 무리.
    // 위에서 앉힌 예전 고리 배치가 기준이다 — 마당 후보마다 앉혀 보고 큰길·문 길·집 수가 기준보다 나빠지지 않을 때만 바꾼다. 조수가 자리를 주었으면(given) 하지 않는다.
    if (!given) {
      const mark = () => { const o = occ.slice(), sp = [...spots], dk = [...swampDeck], mv = [...report.moved], fl = [...report.failed], hu = [...houseUse], cu = [...classUse], yh = [...yardHold], yw = [...sceneYards.work], yg = [...sceneYards.gather];
        return () => { occ.set(o); spots.splice(0, spots.length, ...sp); yardHold.clear(); for (const c of yh) yardHold.add(c); sceneYards.work.splice(0, sceneYards.work.length, ...yw); sceneYards.gather.splice(0, sceneYards.gather.length, ...yg); swampDeck.clear(); for (const c of dk) swampDeck.add(c); report.moved.splice(0, report.moved.length, ...mv); report.failed.splice(0, report.failed.length, ...fl);
          houseUse.clear(); for (const [k, v] of hu) houseUse.set(k, v); classUse.clear(); for (const [k, v] of cu) classUse.set(k, v); }; };
      const kitsOf = (ids: readonly string[]) => shuffled(doorKits(ids)).filter((k) => !spots.some((sp) => sp.k.id === k.id));
      // 떨어진 터: 마른 땅 덩이(강·바다가 가른다)와 단 — 예전 고리 배치가 마당과 다른 덩이·단에 둔 집·일터를 마당 배치가 다 걷어 오지 않게 알려 준다(beodeulYardLayout «떨어진 터»)
      const bank = new Int32Array(W * H).fill(-1); let banks = 0;
      for (let c0 = 0; c0 < W * H; c0 += 1) { if (bank[c0]! >= 0 || codeT.water[c0]) continue; const q = [c0]; bank[c0] = banks;
        for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { if (!inMap(x + dx, y + dy)) continue; const n = idx(x + dx, y + dy); if (bank[n]! < 0 && !codeT.water[n]) { bank[n] = banks; q.push(n); } } }
        banks += 1; }
      const siteOf = (sp: CodeSpot) => ({ x: sp.x + (sp.k.w >> 1), y: sp.y + (sp.k.h >> 1), bank: bank[idx(sp.front.x, sp.front.y)]!, level: lv[idx(sp.front.x, sp.front.y)]! });
      const apart = spots.filter((sp) => sp.role === "house" || sp.role === "work").map((sp) => ({ ...siteOf(sp), role: sp.role as "house" | "work" }));
      const lmSpot = spots.find((sp) => sp.role === "landmark");
      const seatedBefore = [...askedPool.keys()].filter(isSeated), undoYard = mark();
      let yard = layYardVillage({ ...codeT, levels: lv }, { x: gx, y: gy }, lv[g0]!, {
        free: (c) => occ[c] === FREE, built: (c) => occ[c] === RESV || occ[c] === BLD, mark, rand: rng(seed * 977 + 31),
        hold: (cells) => { for (const c of cells) if (occ[c] === FREE) occ[c] = PLAZA_HOLD; },
        clear: () => {
          for (const sp of spots.filter((s0) => s0.role !== "landmark")) { for (let j = 0; j < sp.k.h; j += 1) for (let i = 0; i < sp.k.w; i += 1) occ[idx(sp.x + i, sp.y + j)] = FREE; occ[idx(sp.front.x, sp.front.y)] = FREE; spots.splice(spots.indexOf(sp), 1); }
          for (const list of [report.moved, report.failed]) list.splice(0, list.length, ...list.filter((s0) => !/^(anchor|work|house)\(/.test(s0)));
          houseUse.clear(); classUse.clear();
          yardHold.clear(); sceneYards.work.length = 0; sceneYards.gather.length = 0; // 장면 터는 걷어 낸 일터·모이는 곳 곁에 잡은 것이다 — 마당이 서면 아래에서 다시 잡는다
        },
        reseatLandmark: (p) => {
          const sp = spots.find((s0) => s0.role === "landmark"); if (!sp) return false;
          for (let j = 0; j < sp.k.h; j += 1) for (let i = 0; i < sp.k.w; i += 1) occ[idx(sp.x + i, sp.y + j)] = FREE; occ[idx(sp.front.x, sp.front.y)] = FREE; spots.splice(spots.indexOf(sp), 1);
          return !!place("landmark", [sp.k], { ...p, maxR: 6 });
        },
        seat: (role, want) => { frontOnYard = !!want.corner;
          let sp = role === "house" ? seatHouse(want) : null;
          if (role !== "house") {
            // 요청 건물이 있으면 마당의 여관 자리는 그 건물의 것이다(문이 마당을 본다) — 나머지 요청 건물은 그 곁에
            const fallbackWork = roofs === "classic" ? [...CLASSIC_WORKS, ...(LOW_WORKS[theme] ?? [])] : (LOW_WORKS[theme] ?? []);
            const ks = role === "anchor" && anchorWord ? askedFree(anchorWord) : kitsOf(role === "anchor" ? anchorIds : kindWork.length ? villageKind!.work : fallbackWork);
            if (role === "work" && workSceneBox) { seatAlso = workHasRoom; sp = place(role, ks, want, want.maxR); seatAlso = null; }
            sp ??= place(role, ks, want, want.maxR);
            // 요청 건물은 마당 줄보다 넓을 수 있다(성당 12칸) — 줄에 못 앉으면 마당 둘레 14칸까지 찾는다(집보다 먼저 앉으므로 땅은 아직 비어 있다)
            if (role === "anchor" && anchorWord && !sp && !want.corner) sp = place(role, ks, { ...want, maxR: 14 }, 14);
            if (role === "anchor" && anchorWord && sp) { tag(sp, anchorWord); frontOnYard = false; seatRest(sp); }
          }
          frontOnYard = false; return sp ? { x: sp.x, y: sp.y, w: sp.k.w, h: sp.k.h, front: sp.front } : null; },
        routes: (gc, on) => {
          let ex = 0, hs = 0, ot = 0, climbs = 0, lm = !spots.some((sp) => sp.role === "landmark"); network.clear();
          const walk = (p: number[]) => { for (let i = 0; i < p.length; i += 1) { network.add(p[i]!); if (i && lv[p[i]!] !== lv[p[i - 1]!]) climbs += 1; } };
          for (const e of exits) { const p = routePath(grid(true), [gc], edgeOf(e), opts(true)) ?? routePath(grid(false), [gc], edgeOf(e), opts(false)) ?? routePath(grid(true), [gc], edgeOf(e, false), opts(true)) ?? routePath(grid(false), [gc], edgeOf(e, false), opts(false)); if (p) { ex += 1; walk(p); } }
          network.add(gc);
          for (const sp of [...spots].sort((a, b) => Math.hypot(a.front.x - (gc % W), a.front.y - Math.floor(gc / W)) - Math.hypot(b.front.x - (gc % W), b.front.y - Math.floor(gc / W)))) {
            const f = idx(sp.front.x, sp.front.y), p = network.has(f) || on.has(f) ? [f] : routePath(grid(false), [f], (c) => network.has(c) || (on.has(c) && lv[c] === lv[f]), opts(false));
            if (p) { walk(p); if (sp.role === "house") hs += 1; else if (sp.role === "landmark") lm = true; else ot += 1; }
          }
          network.clear(); return { exits: ex, houses: hs, others: ot, landmark: lm, climbs };
        },
      }, { houses: houseWants.length, anchor: !!layout.anchor || !!anchorWord, work: !!layout.work && !(villageKind && !villageKind.work.length), loose: houseWants, wide: W >= H, wetOk: theme === "swamp", woods: theme === "river" || theme === "coast" || theme === "snow", skip: options.yardTry ?? 0, apart, bankOf: (c) => bank[c]!, ...(lmSpot ? { landmarkOn: (({ bank: b, level }) => ({ bank: b, level }))(siteOf(lmSpot)) } : {}), ...(form === "plaza" ? { plaza: plazaLook ?? { rx: 5, ry: 3 } } : {}) });
      for (let c = 0; c < W * H; c += 1) if (occ[c] === PLAZA_HOLD) occ[c] = FREE;
      // 마당이 섰는데 요청 건물이 마당 줄에 못 앉았으면(마당 폭보다 넓은 건물) 마당 가장자리에서 다시 찾는다 — 마당 칸은 비워 둔 채로
      if (yard && [anchorWord, ...restWords].some((w) => w && !isSeated(w))) {
        const kept = yard.cells.filter((c) => occ[c] === FREE); for (const c of kept) occ[c] = PLAZA_HOLD;
        const box = { x0: yard.x0, x1: yard.x1, y0: yard.y0 }, wasG = [gx, gy, g0] as const;
        gx = yard.gather.x; gy = yard.gather.y; g0 = idx(gx, gy);
        let by: CodeSpot | null = anchorWord ? spots.find((sp) => sp.asked === anchorWord) ?? seatByGather(anchorWord, box) : null;
        for (const w of restWords) { if (isSeated(w)) { by = spots.find((sp) => sp.asked === w) ?? by; continue; } const sp = by ? seatBeside(w, by) : seatByGather(w, box); if (sp) by = sp; }
        for (const c of kept) if (occ[c] === PLAZA_HOLD) occ[c] = FREE;
        [gx, gy, g0] = wasG;
      }
      // 마당을 세우느라 요청 건물을 잃었으면(마당 배치 전에는 서 있었다) 마당 없이 예전 고리 배치로 짓는다 — 청한 건물이 먼저다
      if (yard && seatedBefore.some((w) => !isSeated(w))) { undoYard(); yard = null; for (let c = 0; c < W * H; c += 1) if (occ[c] === PLAZA_HOLD) occ[c] = FREE; }
      if (yard) { gx = yard.gather.x; gy = yard.gather.y; g0 = idx(gx, gy); Object.assign(layout, { gather: { ...layout.gather, x: gx, y: gy }, fields: yard.fields, forests: yard.woods, yard }); woodsAt = new Set(yard.woodCells); yardKeep = new Set(yard.cells); holdSceneYards(true); }

    }
    let entrance: { x: number; y: number } | null = null;
    for (const e of exits) {
      let path = routePath(grid(true), [g0], edgeOf(e), opts(true));
      let width = 2;
      if (!path) { path = routePath(grid(false), [g0], edgeOf(e), opts(false)); width = 1; }
      if (!path) { path = routePath(grid(true), [g0], edgeOf(e, false), opts(true)); width = 2; }
      if (!path) { path = routePath(grid(false), [g0], edgeOf(e, false), opts(false)); width = 1; }
      if (!path) { report.roadsFailed.push(`${e} 가장자리로 가는 큰길`); continue; }
      paths.push({ name: "큰길", cells: path, width }); for (const c of path) network.add(c);
      const end = path[path.length - 1]!; if (!entrance) entrance = { x: end % W, y: Math.floor(end / W) };
    }
    network.add(g0);
    // 마당: 모이는 곳과 잇닿은 마당 덩이는 처음부터 닿은 자리다(문이 마당에 닿은 집은 골목을 내지 않는다) — 떨어진 덩이(길가 앞마당)는 그 덩이의 한 문 앞에서 골목 하나로 잇는다
    const yardNet = new Set<number>(), yardBits = layout.yard ? yardParts(layout.yard.cells, W, g0) : [];
    for (const c of yardBits[0] ?? []) yardNet.add(c);
    const byDist = [...spots].sort((a, b) => Math.hypot(a.front.x - gx, a.front.y - gy) - Math.hypot(b.front.x - gx, b.front.y - gy));
    for (const sp of byDist) {
      const f = idx(sp.front.x, sp.front.y), bit = yardBits.find((cs) => cs.includes(f));
      if (yardNet.has(f) || (network.has(f) && !bit)) continue;
      // 마당 칸은 같은 단의 문에만 닿을 자리다 — 다른 단의 문은 길망으로 가서 이미 난 오름길에 합친다(문마다 따로 오르면 계단이 나란히 서서 서로를 막는다)
      const path = routePath(grid(false), [f], (c) => (network.has(c) && !bit?.includes(c)) || (yardNet.has(c) && lv[c] === lv[f]), opts(false));
      if (!path) {
        report.roadsFailed.push(`${sp.role}(${sp.front.x},${sp.front.y}) 문 앞 길`);
        if (sp.role !== "landmark") { for (let j = 0; j < sp.k.h; j += 1) for (let i = 0; i < sp.k.w; i += 1) occ[idx(sp.x + i, sp.y + j)] = FREE; occ[f] = FREE; spots.splice(spots.indexOf(sp), 1); }
        // 종류의 일터는 늘 선다 — 어느 킷이 서는지만 씨앗이 고른다(2026-11-16 감독, 은행 lay-base-harbor: 씨앗이 먼저 앉힌 창고 문에 길이 닿지 않아
        // 일터가 통째로 빠지고 부두 포석만 빈자리를 둘렀다). 길이 닿는 자리로 다시 앉힌다: 같은 킷 먼저, 그다음 그 종류의 다른 일터 킷, 9칸 안.
        if (sp.role === "work" && kindWork.length) {
          const got: { path: number[] | null } = { path: null };
          seatAlso = (k, x, y) => {
            const fc = idx(x + k.door!.dx, y + k.door!.dy + 1), keep: [number, number][] = [];
            for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) { const c = idx(x + i, y + j); keep.push([c, occ[c]!]); occ[c] = RESV; }
            const p = routePath(grid(false), [fc], (c) => network.has(c) || (yardNet.has(c) && lv[c] === lv[fc]), opts(false));
            for (const [c, v] of keep) occ[c] = v;
            got.path = p; return !!p;
          };
          const pool = [sp.k, ...kindWork.filter((k) => k.id !== sp.k.id)];
          let again: CodeSpot | null = null;
          for (const k of pool) { again = place("work", [k], { ...sp.want, maxR: 9 }, 9); if (again) break; }
          seatAlso = null;
          if (again && got.path) {
            paths.push({ name: "오름길", cells: got.path, width: 1 }); for (const c of got.path) network.add(c);
            report.roadsFailed.pop(); report.moved.push(`work ${sp.k.id}(${sp.x},${sp.y}) → ${again.k.id}(${again.x},${again.y}) — 문 앞에 길이 닿는 자리로`);
          }
        }
        continue;
      }
      paths.push({ name: sp.role === "house" ? "골목" : "오름길", cells: path, width: 1 }); for (const c of path) network.add(c);
      for (const c of bit ?? []) yardNet.add(c);
    }
    // 길이 하나도 닿지 않는 넓은 단(높은 터·건너편 들)에는 들길 하나 — 한가운데에서 길망까지(못 내면 숲이 덮는다)
    {
      const comp = new Int32Array(W * H).fill(-1); const comps: number[][] = [];
      for (let c0 = 0; c0 < W * H; c0 += 1) {
        if (comp[c0]! >= 0 || occ[c0] === WATERC || occ[c0] === RESV) continue;
        const cs = [c0]; comp[c0] = comps.length;
        for (let h = 0; h < cs.length; h += 1) { const c = cs[h]!, x = c % W, y = (c - x) / W;
          for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { if (!inMap(x + dx, y + dy)) continue; const n = idx(x + dx, y + dy); if (comp[n]! < 0 && lv[n] === lv[c0] && occ[n] !== WATERC && occ[n] !== RESV) { comp[n] = comps.length; cs.push(n); } } }
        comps.push(cs);
      }
      let added = 0;
      for (const cs of comps.filter((cs) => cs.length >= 140 && !cs.some((c) => network.has(c))).sort((a, b) => b.length - a.length)) {
        if (added >= 3) break;
        // 덩이 가장자리에서 가장 먼 칸(평평한 한가운데)
        const inC = new Set(cs); const d = new Map<number, number>(); const q: number[] = [];
        for (const c of cs) { const x = c % W, y = (c - x) / W; if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => !inC.has(idx(x + dx!, y + dy!)) || !inMap(x + dx!, y + dy!))) { d.set(c, 0); q.push(c); } }
        for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { const n = idx(x + dx, y + dy); if (inMap(x + dx, y + dy) && inC.has(n) && !d.has(n)) { d.set(n, d.get(c)! + 1); q.push(n); } } }
        let best = cs[0]!, bd = -1; for (const [c, v] of d) if (v > bd) { bd = v; best = c; }
        const path = routePath(grid(false), [best], (c) => network.has(c), opts(false));
        if (!path) continue;
        paths.push({ name: "들길", cells: path, width: 1 }); for (const c of path) network.add(c); added += 1;
        keepRoad.add(best); // 들길 끝(높은 터 한가운데)은 막다른 길 다듬기에서 지킨다
      }
    }
    // 길 칸 → 곧은 토막 Street(3b 가 토막마다 계단을 놓는다). 강 칸은 널다리(KEEP).
    for (const pth of paths) for (const run of pathRuns(pth.cells, W)) {
      const cells = new Set<number>();
      // 단을 오르는 남북 토막은 두 칸 폭(2026-10-30 3판 「계단이 사다리처럼 보인다」: 한 칸 오솔길의 한 칸 계단이 사다리로 읽혔다) —
      // 그 토막 전체를 동쪽 한 칸 넓혀 넓은 돌계단(양끝 마감 열)이 서게 한다. 옆 칸이 빈 같은 높이 땅일 때만.
      const climbs = !run.horizontal && pth.width === 1 && run.cells.some((c) => lv[c] !== lv[run.cells[0]!]);
      // 동쪽이 막히면 서쪽으로(2026-11-04: 절벽을 깎은 계단 조각은 폭 2~3뿐이다 — 한 칸 계단은 그림이 없다). 그 쪽으로 넓혔을 때 토막의 모든 건널목에 조각이 서야 한다.
      const steps: (readonly [number, number])[] = climbs ? run.cells.slice(1).map((c, i) => [run.cells[i]!, c] as const).filter(([a, b]) => lv[a] !== lv[b]) : [];
      const sideOk = (s: 1 | -1): boolean => climbs && steps.every(([a, b]) => cutFits(a, b, s, true)) && run.cells.every((c) => { const x = (c % W) + s; return x >= 1 && x < W - 1 && (occ[c + s] === FREE || occ[c + s] === PLAZA_HOLD) && lv[c + s] === lv[c] && !(codeT.water[c + s]); });
      const twinX: 1 | -1 | 0 = sideOk(1) ? 1 : sideOk(-1) ? -1 : 0;
      const width = twinX ? 2 : pth.width;
      for (const c of run.cells) {
        cells.add(c);
        if (width === 2) { const d: number = twinX || 1, t = run.horizontal ? c + W : c + d; if (t >= 0 && t < W * H && (run.horizontal || ((c % W) + d >= 0 && (c % W) + d < W)) && occ[t] !== RESV && occ[t] !== BLD && !yardHold.has(t)) cells.add(t); }
      }
      for (const c of cells) if (onBog(c)) { occ[c] = FREE; swampDeck.add(c); } else if (occ[c] === WATERC) { occ[c] = KEEP; fords.push(c); }
      const st: Street = { name: pth.name, cells, horizontal: run.horizontal, width };
      streets.push(st);
    }
    for (const c of network) if (occ[c] === RESV_DOOR || occ[c] === FREE) occ[c] = ROAD;
    // 마당에 닿은 문 앞 칸은 골목이 없어 빈 땅으로 풀리는데, 우물 곁들이가 그 칸에 앉아 문을 막았다(설원 마을: 생선 상자가 문 앞에) — 마당 집의 문 앞은 길 칸으로 잡아 둔다
    for (const sp of spots) if (occ[idx(sp.front.x, sp.front.y)] === RESV_DOOR) occ[idx(sp.front.x, sp.front.y)] = yardNet.has(idx(sp.front.x, sp.front.y)) ? ROAD : FREE;
    // 끝내 앉지 못한 요청 건물(자리 없음 · 문 앞 길을 못 냄)은 조용히 넘어가지 않는다 — layout.failed 로 조수에게 간다
    for (const [w, ks] of askedPool) if (ks.length && !isSeated(w)) report.failed.push(`asked building "${w}" (${ks.slice(0, 3).map((k) => `${k.id} ${k.w}×${k.h}`).join(", ")}) — no flat one-level spot with a walkable door front by the gather`);
    return { layout, report, spots, g: { x: gx, y: gy }, entrance, fords, plaza: form === "plaza", sceneYards, paths };
  })() : null;
  // 늪 널판 마루(길이 아닌 칸)는 비워 둔다(CLEAR) — 소품·늪물·물가 고리가 마루를 먹지 않게
  for (const c of swampDeck) if (occ[c] === FREE) occ[c] = CLEAR;
  const lanesWidth = form === "scatter" ? 1 : 2; // 흩어진 마을은 오솔길
  let mainKeys: [number, number][] = [];
  if (form === "riverbank") {
    // 둑길: 강 동쪽 둑을 따라 남북으로(강물에서 물레방아·방앗간·집 한 줄 자리를 비우고)
    let wMax = -1; for (let c = 0; c < W * H; c += 1) if (occ[c] === WATERC) wMax = Math.max(wMax, c % W);
    const rx = Math.min(W - 16, wMax + 1 + ri(9, 11));
    mainKeys = [[rx, 0]];
    for (let y = ri(12, 16), sg = rand() < 0.5 ? 1 : -1; y < H - 8; y += ri(12, 16), sg = -sg) mainKeys.push([rx + sg, y]);
    mainKeys.push([rx, H - 1]);
  } else if (theme === "coast" && form === "street") {
    // 포구 길가 마을: 큰길이 물가를 따라간다(물가 길이 곧 큰길) — 집은 바다를 보고 한 줄로 서고, 뒷길은 그 뒤 짧은 고리 하나.
    // 열쇠점 = 일하는 물가 자리(위 coastSpots): 만은 물가에서 3칸(부두가 길에서 바로 뻗는다), 모래톱은 6칸(그물 말림터 자리).
    mainKeys = coastKeys.map(([x, y]) => [x, y] as [number, number]);
  } else if (theme === "coast") {
    const top = Math.min(...shoreY) - 9;
    const yM = Math.max(10, Math.min(yMainBase, top));
    mainKeys = wavy(0, W - 1, yM, 2);
  } else if (riverX >= 0) {
    // 다리 앞뒤(강 왼쪽 4칸 ~ 오른쪽 7칸)는 곧게
    const yc = yMainBase;
    mainKeys = [...wavy(0, riverX - 4, yc, 2, undefined, yc, true), ...wavy(riverX + 7, W - 1, yc, 2, yc, undefined, true)];
  } else {
    mainKeys = wavy(0, W - 1, yMainBase, 3);
  }
  // 높이 먼저: 큰길은 마을 단의 등고선을 따라간다(단을 건너지 않는다). 강 골 앞뒤 5칸은 곧게 — 골로 내려가는 경사로가 곧은 단면에 놓이게.
  const hfMainY = hf ? (x: number): number => {
    for (const cv of terrain.coves) if (x >= cv.x0 - 6 && x <= cv.x1 + 6) return hf!.mainY(Math.max(0, cv.x0 - 6));
    return hf!.mainY(x);
  } : null;
  const main = codePlan ? ([...streets].filter((st) => st.name === "큰길").sort((a, b) => Number(b.horizontal) - Number(a.horizontal) || b.cells.size - a.cells.size)[0]
      ?? streets[0] ?? hStreet("큰길", [[Math.max(0, codePlan.g.x - 1), codePlan.g.y], [Math.min(W - 1, codePlan.g.x + 1), codePlan.g.y]], 1))
    : form === "riverbank" ? vStreet("둑길", mainKeys, 2)
    : hfMainY && !coastStreet ? hStreetFn(form === "scatter" ? "오솔길" : "큰길", 0, W - 1, hfMainY, lanesWidth)
    : hStreet(form === "scatter" ? "오솔길" : "큰길", mainKeys, lanesWidth);
  // 다리 칸: 큰길이 물을 지나는 곳은 길 대신 다리 키트
  // 다리(2026-10-11): 옛 아치 다리(bd-bridge-arch)는 성 안 운하용 그림이라 아래 두 줄(아치 면)이 물결 위 반투명 아치로 1층에 깔려
  // 「투명한 뭔가」로 보였다(사용자 지적). 들판 강에는 산길 돌다리, 오솔길 마을에는 나무 널다리(5×4: 난간·바닥 두 줄·아래 난간).
  // 바닥 두 줄만 다리 자리(KEEP)로 잡는다 — 난간 줄은 강물 위에 위층으로 얹힌다.
  let bridge: { x: number; y: number; kit: string } | null = null;
  let millBridge: { x: number; y: number; kit: string } | null = null; // 물가 띠 마을 방앗간 널다리(서쪽 둑)
  // 다리 키트(5×4)는 강폭 4보다 한 칸 넓다 — 다리 자리 앞뒤로 강을 다리 폭만큼 넓혀 다리 양 끝이 정확히 양쪽 둑에 얹히게 한다
  // (2026-10-11 사용자 「다리를 강폭 사이에 끼우던가, 강폭을 다리만큼 넓히던가」 — 오른쪽 한 칸이 풀밭 위에 떠 아치 밑이 풀이었다).
  // by = 다리 맨 윗줄(난간). 난간 위 한 줄 ~ 아치 아래 한 줄(by−1 ~ by+4)을 5칸 폭 물로, 바닥 두 줄(by+1, by+2)은 다리 자리(KEEP).
  const widenForBridge = (bx: number, by: number) => {
    for (let y = by - 1; y <= by + 4; y += 1) for (let x = bx; x < bx + 5; x += 1) if (inMap(x, y) && (at(x, y) === FREE || at(x, y) === WATERC)) set(x, y, WATERC);
    for (let x = bx; x < bx + 5; x += 1) for (let y = by + 1; y <= by + 2; y += 1) set(x, y, KEEP);
  };
  if (riverX >= 0 && form !== "riverbank") {
    const yb = yAt(main, riverX)!;
    const kit = form === "scatter" ? "bd-pick-riverside-mill-plank-footbridge" : "bd-pick-mountain-pass-stone-bridge";
    bridge = { x: riverX, y: yb - 1, kit };
    widenForBridge(riverX, yb - 1);
    for (const c of [...main.cells]) if (occ[c] === WATERC || occ[c] === KEEP) main.cells.delete(c);
  }
  const markStreet = (s: Street) => { for (const c of s.cells) if (occ[c] !== WATERC && occ[c] !== KEEP) occ[c] = ROAD; };
  if (codePlan) for (const st of streets) markStreet(st); else markStreet(main);
  const yMainAt = (x: number) => yAt(main, x) ?? yMainBase;

  planStep("큰길");
  // ---------- 3. 뒷길 고리 ----------
  // 강이 있으면 북쪽 뒷길은 강 서쪽, 남쪽 뒷길은 강 동쪽. 바다면 남쪽은 물가 길(산책로).
  // 강둑 경계: 그 줄들에서 물이 가장 멀리 나온 칸 + 3칸
  const bank = (side: -1 | 1): number => {
    let v = side < 0 ? W : -1;
    for (let c = 0; c < W * H; c += 1) if (occ[c] === WATERC || occ[c] === KEEP) { const x = c % W; v = side < 0 ? Math.min(v, x) : Math.max(v, x); }
    return side < 0 ? v - 3 : v + 3;
  };
  const westEnd = riverX >= 0 ? bank(-1) : W - 1;
  const eastStart = riverX >= 0 ? bank(1) : 0;
  const north: { s: Street; x0: number; x1: number } | null = codeT || form === "riverbank" || form === "scatter" ? null : (() => {
    // 큰길 북쪽 띠(집 한 줄, 6~8칸) + 뒷길 북쪽 띠(집 한 줄)가 들어가게: 큰길에서 10~12칸 위, 맵 위에서 7칸 아래
    const yBase = coastStreet ? (yAt(main, Math.round(W / 2)) ?? yMainBase) : yMainBase;
    // 요청한 대형 building-gen 건물(성당 18줄·여관 14줄 등)이 있으면 큰길 북쪽 블록을 가르는 뒷길을 그 위로 올리거나 생략해 통블록 부지를 확보한다
    const askedTopBgenH = Math.max(0, ...[...askedPool.values()].map((ks) => {
      const b = ks.find((k) => k.id.includes("-bgen-"));
      return b ? b.h : 0;
    }));
    const bgenNorthDepth = !terrain.northSeam && askedTopBgenH > 9 ? askedTopBgenH + 2 : 0;
    if (bgenNorthDepth > 0 && yBase - bgenNorthDepth < (walls ? 14 : 8)) return null;
    // 뒷길 북쪽에 집 띠(6~8줄)가 안 들어가는 낮은 맵(포구 큰길 y≈15)이면 뒷길을 더 올려 큰길 북쪽 띠를 앵커 높이(9줄)까지 넓힌다
    const yN0 = bgenNorthDepth > 0 ? Math.min(yBase - 10 - ri(0, 2), yBase - bgenNorthDepth) : yBase - 10 - ri(0, 2);
    const yN = yN0 >= 7 ? yN0 : Math.max(2, Math.min(7, yBase - 12));
    if (!terrain.northSeam && yBase - yN < 9) return null;
    const toWestEdge = riverX >= 0 ? !riverLeft : pondSide === "e";
    // 강이 서쪽이면 뒷길은 동쪽 둑(방앗간 자리 10칸을 비우고 동쪽 끝까지)
    let nx0 = toWestEdge ? 0 : riverLeft ? eastStart + 10 : Math.round(W * 0.3) + ri(-3, 3);
    let nx1 = toWestEdge ? Math.min(westEnd, Math.round(W * (riverX >= 0 ? 0.55 : 0.7)) + ri(-3, 3)) : W - 1;
    if (coastStreet) {
      // 포구 길가 마을: 뒷길은 큰 잔교 뒤 짧은 고리 하나(양 끝 모두 이음길) — 집은 거의 큰길가 한 줄이다.
      // 고리 끝(이음길)이 부두·잔교 자리와 같은 열이면 큰길을 건너 십자 길이 되므로 4칸 넘게 비켜 둔다.
      // 고리는 잔교 한쪽(넓은 쪽)으로 비켜 낸다 — 잔교·앵커를 고리가 둘러싸면 광장 마을처럼 가운데를 감싼 네모가 된다.
      const pier = coastSpots.find((sp) => sp.kind === "pier")!;
      const len = Math.max(18, Math.min(30, Math.round(W * 0.36))) + ri(0, 3);
      const away = (x: number) => coastSpots.every((sp) => Math.abs(sp.x - x) > 4);
      const east = W - 4 - (pier.x + 5) >= pier.x - 5 - 3;
      if (east) { nx0 = pier.x + 5; nx1 = Math.min(W - 4, nx0 + len); } else { nx1 = pier.x - 5; nx0 = Math.max(3, nx1 - len); }
      // 끝을 잔교에서 먼 쪽으로만 민다(가까운 끝은 바깥쪽으로, 먼 끝은 안쪽으로)
      for (let t = 0; t < 6 && !away(nx0); t += 1) nx0 += 1;
      for (let t = 0; t < 6 && !away(nx1); t += 1) nx1 -= 1;
      nx0 = Math.max(3, nx0); nx1 = Math.min(W - 4, nx1);
    }
    const nw = coastStreet ? 1 : theme === "coast" ? 2 : 1 + (rand() < 0.4 ? 1 : 0);
    // 계단식 비탈: 뒷길은 높은 단 위에서 등고선을 따라간다 — 집은 그 북쪽, 문이 아래 마을을 본다.
    // 절벽 끝 바로 위에 길을 깔면 어색하다(2026-10-11 사용자) — 길과 절벽 끝 사이에 풀밭 한 줄(RIM_GAP)을 남긴다.
    const RIM_GAP = 1;
    const seam = terrain.northSeam;
    let [x0, x1] = [nx0, nx1];
    if (seam) {
      // 지형 먼저: 위 단 절벽이 비스듬히 사라지는 끝 너머로는 뒷길을 내지 않는다(곧은 절벽 밑에서만)
      if (hf?.aboveSpan) { x0 = Math.max(x0, hf.aboveSpan.x0 + 2); x1 = Math.min(x1, hf.aboveSpan.x1 - 2); }
      // 골(강·못을 깎은 0단 기둥)을 건너지 않는다 — 골에 걸리면 넓은 쪽만 남긴다
      for (const cv of terrain.coves) {
        if (cv.x1 + 2 < x0 || cv.x0 - 2 > x1) continue;
        const left = cv.x0 - 3 - x0, right = x1 - (cv.x1 + 3);
        if (left >= right) x1 = cv.x0 - 3; else x0 = cv.x1 + 3;
      }
      if (x1 - x0 < 10) return null;
      let lo = H; for (let x = x0; x <= x1; x += 1) lo = Math.min(lo, seam(x) - nw - RIM_GAP); if (lo < 3) return null;
    }
    const s = seam ? hStreetFn("뒷길(북)", x0, x1, (x) => seam(x) - nw - RIM_GAP, nw) : hStreet("뒷길(북)", wavy(x0, x1, yN, 1, yN, yN), nw);
    markStreet(s);
    return { s, x0, x1 };
  })();
  const connectors: Street[] = [];
  /** 이음길. align "r" = x 가 길 끝 칸이고 이음길이 그 왼쪽으로 붙는다(끝에 혹이 남지 않게). */
  const connect = (name: string, xEnd0: number, sTop: Street, sBot: Street, align: "l" | "r" | "m" = "m") => {
    const cw = 1 + (rand() < 0.3 ? 1 : 0);
    // 지형이 있으면 두 길이 곧은 곳(앞뒤 2칸 같은 줄)에서 잇는다 — 길이 한 줄 꺾이는 자리에 붙으면 이음길 경사로 옆구리에 길이 닿아 오르지 못한다
    let xEnd = xEnd0;
    if (hasTerrain) {
      // 끝에 붙는 이음길은 안쪽으로 5칸까지 곧아야 한다(그 사이에서 꺾이면 2~3칸 턱이 남는다)
      const [lo, hi] = align === "l" ? [-2, 5] : align === "r" ? [-5, 2] : [-2, 2];
      const flatAt = (s: Street, x: number) => { const y = yAt(s, x); if (y === null) return false; for (let d = lo; d <= hi; d += 1) if (yAt(s, x + d) !== y && !(x + d < 0 || x + d >= W)) return false; return true; };
      const order = align === "m" ? [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6] : [0, 1, 2, 3, 4, 5, 6, 7, 8].map((d) => (align === "l" ? d : -d));
      const banned = (x: number) => coastStreet && coastSpots.some((sp) => Math.abs(sp.x - x) <= 3); // 포구 길가: 부두와 같은 열이면 큰길을 건너 십자 길
      const hit = order.map((d) => xEnd0 + d).find((x) => x >= 1 && x < W - 1 && flatAt(sTop, x) && flatAt(sBot, x) && !banned(x));
      if (hit !== undefined) xEnd = hit;
    }
    const x = align === "r" ? xEnd - cw + 1 : xEnd;
    // 끝에서 안쪽으로 옮겼으면 그 바깥 토막은 막다른 길이 되므로 걷어 낸다
    if (align !== "m" && xEnd !== xEnd0) for (const s of [sTop, sBot]) {
      if (s === main) continue;
      const xs = [...s.cells].map((c) => c % W); if ((align === "l" ? Math.min(...xs) : Math.max(...xs)) !== xEnd0) continue;
      for (const c of [...s.cells]) { const cx = c % W; if (align === "l" ? cx < x : cx > x + cw - 1) { s.cells.delete(c); if (occ[c] === ROAD) occ[c] = FREE; } }
    }
    const y0 = (yAt(sTop, xEnd) ?? 0) + sTop.width - 1, y1 = yAt(sBot, xEnd) ?? H - 1;
    if (y1 - y0 < 3) return;
    const bend = align === "m" && !hasTerrain ? ri(-2, 2) : 0; // 지형이 있으면 곧게(등고선을 직각으로 건너 경사로가 곧게 놓이게)
    const c = vStreet(name, [[x, y0], [x + bend, Math.round((y0 + y1) / 2)], [x, y1]], cw);
    markStreet(c); connectors.push(c);
  };
  if (north) {
    const cx = north.x0 === 0 ? north.x1 : north.x0;
    connect("이음길", cx, north.s, main, north.x0 === 0 ? "r" : "l");
    // 골에 잘려 양쪽 끝이 다 맵 안이면 다른 끝도 잇는다(막다른 뒷길 금지)
    if (north.x0 > 0 && north.x1 < W - 1) connect("이음길", north.x1, north.s, main, "r");
    // 긴 뒷길이면 가운데에 이음길 하나 더(작은 고리)
    if (Math.abs(north.x1 - north.x0) > 30) connect("이음길", Math.round((north.x0 + north.x1) / 2) + ri(-3, 3), north.s, main);
  }
  let south: Street | null = null;
  const souths: Street[] = [];
  let entryLane: Street | null = null; // 물가 띠 마을의 들길(입구)
  let junctionX = -1; // 흩어진 마을의 갈림길(모이는 곳)
  if (form === "riverbank") {
    // 둑길 동쪽에 뒷길(남북) 하나, 위·아래·가운데 이음길(동서)로 고리. 가운데 이음길은 맵 동쪽 끝까지 — 들길(입구).
    const mx = Math.max(...[...main.cells].map((c) => c % W));
    const bx = Math.min(W - 9, mx + ri(11, 13));
    const yTop = ri(5, 8), yBot = H - 1 - ri(5, 8);
    const back = vStreet("뒷길", [[bx, yTop], [bx, yBot]], 1); markStreet(back);
    for (const [name, y, toEdge] of [["이음길", yTop, false], ["이음길", yBot, false], ["들길", Math.round((yTop + yBot) / 2) + ri(-2, 2), true]] as const) {
      // 들길은 맵 끝까지 길다 — 열쇠점으로 굽혀 45칸 넘는 곧은 길을 만들지 않는다(88×56 에서 52~55칸 곧은 들길이 check_city_form 에 걸렸다)
      const lane = hStreet(name, toEdge ? wavy(mx, W - 1, y, 1, y) : [[mx, y], [bx, y]], toEdge ? 1 + (rand() < 0.5 ? 1 : 0) : 1);
      markStreet(lane); connectors.push(lane); if (toEdge) entryLane = lane;
    }
  } else if (form === "scatter" && !codeT) {
    // 흩어진 마을: 오솔길에서 갈래 오솔길 2~3개가 남북으로 뻗는다. 끝은 마지막 집 문 앞에서 멈춘다(막다른 토막은 마감에서 깎인다).
    const n = ri(2, 3);
    const xs: number[] = [];
    for (let t = 0; t < 60 && xs.length < n; t += 1) {
      const x = ri(5, W - 6);
      if (xs.some((o) => Math.abs(o - x) < 12) || (riverX >= 0 && x > riverX - 7 && x < riverX + 11)) continue;
      xs.push(x);
    }
    xs.sort((a, b) => a - b);
    for (const x of xs) {
      const y0 = yAt(main, x); if (y0 === null) continue;
      let up = theme === "coast" || rand() < 0.5;
      let len = ri(9, 14);
      // 지형 먼저: 갈래길은 마을 단 안에서 멈춘다 — 위 단(두 단 차이 절벽)·낮은 단으로 넘어가면 그 옆 집 자리가 두 단에 걸려 집이 못 앉았다(ab7 흩어진 마을 1~3채)
      if (hf) {
        const room = (u: boolean) => u ? (hf!.seamAbove ? y0 - hf!.seamAbove(x) - 1 : y0 - 2) : (hf!.seamBelow ? hf!.seamBelow(x) - y0 - 3 : hf!.riverY ? hf!.riverY(x) - 4 - y0 : H - 3 - y0);
        if (room(up) < 6 && room(!up) > room(up)) up = !up;
        len = Math.max(4, Math.min(len, room(up)));
      }
      const keys: [number, number][] = up ? [[x, Math.max(2, y0 - len)], [x, y0]] : [[x, y0 + 1], [x, Math.min(H - 3, y0 + len)]];
      const b = vStreet("갈래길", keys, 1); markStreet(b); connectors.push(b);
    }
    junctionX = xs.length ? xs[Math.floor(xs.length / 2)]! : Math.round(W / 2);
  }
  // 흩어진 마을도 지형 먼저 낮은 단이 있으면 아랫길을 낸다 — 갈래길은 마을 단 안에서 멈추므로 낮은 단의 밭이 아무 길에도 안 닿았다(ab10 사막 오아시스 「남쪽 띠에 길·건널 곳이 없다」)
  if (codeT || form === "riverbank" || (form === "scatter" && theme !== "coast" && !hf?.seamBelow)) {
    // 위에서 뼈대를 다 깔았다
  } else if (coastStreet) {
    south = main; // 큰길이 물가 길이다 — 생선 시장·잔교·그물 터는 큰길 아래 물가에
  } else if (theme === "coast") {
    // 물가 길: 해안선 3칸 위를 따라 동서로(곶 앞에서 멈춤)
    const keys: [number, number][] = [];
    // 열쇠점 12칸마다, 물가에서 3~4칸 위로 번갈아(물가를 따라 굽고 45칸 넘게 곧지 않게)
    // 이웃 열쇠점이 같은 높이면(물가가 한 칸 물러난 자리에서 -3/-4 번갈이가 상쇄) 한 칸 더 올린다 — 88×56 seed 11 에서 47~51칸 곧은 물가 길이 났다
    const pushKey = (x: number, y: number) => { const prev = keys[keys.length - 1]; keys.push([x, prev && prev[1] === y ? y - 1 : y]); };
    for (let x = 0, k = 0; x <= W - 12; x += 12, k += 1) pushKey(x, Math.min(...shoreY.slice(Math.max(0, x - 6), x + 7)) - 3 - (k % 2));
    pushKey(W - 10, Math.min(...shoreY.slice(W - 13, W - 7)) - 3);
    south = hStreet("물가 길", keys, lanesWidth); markStreet(south);
    connect("포구 길", Math.round(W * 0.5) + ri(-4, 4), main, south);
    connect("포구 길", ri(4, 8), main, south);
    connect("포구 길", W - 10, main, south, "r"); // 물가 길 동쪽 끝이 막다른 길이 되지 않게
  } else if (hf?.seamBelow) {
    // 높이 먼저: 남쪽 길은 한 단 낮은 땅에서 마을 단 절벽 밑 두 줄 아래를 등고선 따라 — 이음길(남북)만 단을 건너 경사로로 오른다
    const below = hf.seamBelow;
    const spans: [number, number][] = riverX >= 0 ? [[0, riverX - 3], [eastStart, W - 1]] : [[0, W - 1]];
    for (const [x0, x1] of spans) {
      if (x1 - x0 < 12) continue;
      // 낮은 단이 넉넉하면(강 없음) 아랫길을 절벽 밑 일곱 줄 아래로 — 절벽과 길 사이에 헛간·곳간 한 줄이 앉는다(ab9 「아래 단이 빈 땅」)
      let room = H; for (let x = x0; x <= x1; x += 1) room = Math.min(room, H - below(x));
      const deep = !hf.riverY && room >= 11;
      const yOf = (x: number) => (deep ? Math.min(H - 3, below(x) + 7) : Math.min(H - 5, below(x) + 2));
      const st = hStreetFn("아랫길", x0, x1, yOf, 1 + (rand() < 0.4 ? 1 : 0));
      markStreet(st); souths.push(st);
      const ends = [x0 > 0 ? x0 + 4 : -1, x1 < W - 1 ? x1 - 4 : -1].filter((x) => x >= 0);
      if (!ends.length) ends.push(Math.round((x0 + x1) / 2) + ri(-3, 3));
      for (const x of ends) connect("이음길", x, main, st);
      if (x1 - x0 > 30 && ends.length < 2) connect("이음길", Math.round(x0 + (x1 - x0) * 0.25) + ri(-2, 2), main, st);
    }
  } else if (H - yMainBase >= 15) {
    // 남쪽 뒷길 — 강이 있으면 양쪽 둑에 하나씩. 맵 가장자리에 닿지 않은 끝마다 이음길로 큰길과 잇는다(막다른 길 없음).
    const spans: [number, number][] = riverX >= 0 ? [[0, riverX - 3], [eastStart, W - 1]]
      : [[rand() < 0.5 ? 0 : ri(4, 8), rand() < 0.5 ? W - 1 : W - 1 - ri(4, 8)]];
    for (const [x0, x1] of spans) {
      if (x1 - x0 < 12) continue;
      const yS = Math.min(H - 6, yMainBase + ri(11, 13));
      const st = hStreet("뒷길(남)", wavy(x0, x1, yS, 2, yS), 1 + (rand() < 0.4 ? 1 : 0));
      markStreet(st); souths.push(st);
      const ends = [x0 > 0 ? x0 : -1, x1 < W - 1 ? x1 : -1].filter((x) => x >= 0);
      if (!ends.length) ends.push(Math.round((x0 + x1) / 2));
      for (const x of ends) connect("이음길", x, main, st, x === x1 && x1 < W - 1 ? "r" : x === x0 && x0 > 0 ? "l" : "m");
      if (x1 - x0 > 30) connect("이음길", Math.round((x0 + x1) / 2) + ri(-3, 3), main, st);
    }
  }
  if (south && south !== main) souths.push(south);
  // 지형 먼저 강(남쪽 동서): 마을이 강에 붙는다 — 물가 길(마을 단이 강가 단이면 강 둑 두 줄 위, 가운데 단이면 아랫길)에서
  // 남북으로 강을 건너는 나루(널다리 — 번들 어촌 포구 「서쪽 작은 부두」 1칸 폭 널판을 물 위 칸마다)와 매어 둔 나룻배.
  // 건너편 둑으로 나루 길이 이어져 맵 남쪽 끝까지(마을 밖 들·다음 마을로). 동서 다리 키트(5×4)는 돌릴 수 없어 남북 건널목은 부두 널판으로 짓는다.
  let ford: { x: number; bank: Street; top: number; bottom: number } | null = null;
  const pierStones: number[] = []; // 얕은 포구의 널판 잔교 칸(바다 위, 끝은 물) — 나루 널판처럼 깔되 양끝 뭍 검사는 하지 않는다
  const fordStones: { c: number; kit: string }[] = []; // 나루 널다리 칸(물 위) — 12b 뒤에 1층 널판 타일로 직접 깐다
  if (codePlan) for (const c of codePlan.fords) fordStones.push({ c, kit: "bd-pick-fishing-port-jetty-west" });
  // 폭포 곁 널다리(beodeulWater.ts) — 길이 그 근처에서 강을 건너지 않을 때만. 널판은 나루와 같은 방식으로 12b 뒤에 깐다.
  if (codeT?.falls?.length) for (const c of fallBridgeCells({ W, H, falls: codeT.falls, wet: (c) => occ[c] === WATERC, free: (c) => occ[c] === FREE || occ[c] === ROAD, level: (c) => lv[c]!, crossing: (c) => occ[c] === KEEP })) { occ[c] = KEEP; fordStones.push({ c, kit: "bd-pick-fishing-port-jetty-west" }); }
  if (hf?.riverY && riverX < 0) {
    const ry = hf.riverY;
    let bank = souths.find((st) => st.horizontal && [...st.cells].some((c) => { const x = c % W; return Math.floor(c / W) >= ry(x) - 4 && Math.floor(c / W) < ry(x); })) ?? null;
    if (!bank && !hf.seamBelow) {
      const n0 = streets.length;
      const st = hStreetFn("물가 길", 0, W - 1, (x) => ry(x) - 2, 1);
      if ([...st.cells].every((c) => occ[c] === FREE || occ[c] === ROAD)) {
        markStreet(st); souths.push(st); bank = st;
        const ends = [ri(5, 9), W - 1 - ri(5, 9)];
        if (W > 44) ends.push(Math.round(W / 2) + ri(-4, 4));
        for (const x of ends) connect("이음길", x, main, st);
      } else streets.splice(n0);
    }
    if (bank) {
      const by = (x: number) => { const y = yAt(bank!, x); return y === null ? -1 : y + bank!.width - 1; };
      const okX = (x: number) => x >= 4 && x < W - 4 && [-2, -1, 0, 1, 2].every((d) => ry(x + d) === ry(x) && by(x + d) === by(x) && by(x) >= 0)
        && Array.from({ length: H - by(x) - 1 }, (_, j) => idx(x, by(x) + 1 + j)).every((c) => occ[c] === FREE || occ[c] === WATERC);
      // 이음길이 물가 길에 닿는 열(큰길 → 이음길 → 물가 길 → 나루가 한 줄로 이어진다)을 먼저, 없으면 가운데에 가까운 곧은 자리
      const laneXs = connectors.map((c) => Math.min(...[...c.cells].map((i) => i % W)));
      const cands = Array.from({ length: W }, (_, x) => x).filter(okX)
        .sort((a, b) => (laneXs.some((l) => Math.abs(l - a) <= 1) ? 0 : 1) - (laneXs.some((l) => Math.abs(l - b) <= 1) ? 0 : 1) || Math.abs(a - W / 2) - Math.abs(b - W / 2));
      const fx = cands[0];
      const stones = have(["bd-pick-fishing-port-jetty-west"]);
      if (fx !== undefined && stones.length) {
        const lane = vStreet("나루 길", [[fx, by(fx) + 1], [fx, H - 1]], 1);
        for (const c of lane.cells) {
          if (occ[c] === WATERC) { occ[c] = KEEP; const x = c % W, y = Math.floor(c / W); fordStones.push({ c, kit: stones[(x + y) % stones.length]! }); }
          else if (occ[c] === FREE) occ[c] = ROAD;
        }
        connectors.push(lane);
        // 나룻배는 널다리 옆 물에 매어 둔다(물가 둑에 붙여 — 강 한가운데 떠 있지 않게)
        const boat = kitIndex.get("bd-pick-swamp-stilt-rowboat");
        if (boat) for (const bx of [fx + 2, fx - 3]) {
          const y = ry(bx); if (at(bx, y) === WATERC && at(bx + 1, y) === WATERC && !onWater.has(idx(bx, y))) { stamps.push({ kit: boat.id, x: bx, y, record: false }); onWater.add(idx(bx, y)); onWater.add(idx(bx + 1, y)); break; }
        }
        ford = { x: fx, bank, top: ry(fx), bottom: ry(fx) + 2 };
      } else warnings.push("강 건널목(나루 널다리) 자리를 찾지 못했다 — 물가 길이 굽은 곳뿐이었다.");
    }
  }

  // ---------- 3a. 단 위로 오르는 길(2026-10-11) ----------
  // 길이 하나도 닿지 않는 높은 단(큰길 북쪽 뒷길 뒤 2단, 흩어진 마을·낮은 포구의 1단)은 배경으로 남아 거기 생긴 밭 울타리 문까지 못 갔다.
  // 그런 단마다 바로 아랫단의 동서 길에서 곧은 오르막(폭 1, 3b 가 경사로를 놓는다 — 아랫 층계참·경사로 2·윗 층계참)을 북쪽으로 내고,
  // 단 위에서는 등고선을 따라(절벽 끝과 풀밭 한 줄을 띄워) 윗길을 맵 가장자리까지 낸다 — 마을 밖으로 이어지는 밭길·숲길·고갯길.
  // 가장자리에 못 닿으면(양쪽이 골) 오르막을 양 끝에 하나씩 내어 고리로 만든다. 단 위의 쓰임은 마을 설정을 따른다(풀밭 = 밭, 그 밖 = 숲·덤불 덩이, 오르막 머리에 전망 의자).
  interface Climb { level: number; lanes: number[]; path: [number, number]; to: "west" | "east" | "loop"; cells: number[]; rows: Map<number, number>; use: string[]; lookout?: { x: number; y: number }; street?: Street }
  const climbs: Climb[] = [];
  const topStreets: Street[] = []; // 지형 먼저: 고원·언덕 꼭대기 짧은 윗길(오르막 하나)
  // 산골(highland) 맨 윗단(세 단째)은 오를 길 없이 산 숲으로 덮는다(「산골 마을인데 산이 없다」) — 마을 뒤 산비탈
  const summit = new Set<number>();
  let lowered = 0; // 오를 길이 없어 아랫단으로 내린 칸 수
  const trackCells = new Set<number>(); // 풀밭 마을의 윗길·오르막(모랫길로 칠한다)
  if (codePlan && "mat" in spec.road) for (const st of streets) if (st.name === "들길" || scatterWanted) for (const c of st.cells) trackCells.add(c);
  // 내린 단이 다른 단과 합쳐지거나 그 위 단의 아랫단이 사라질 수 있으므로 바뀐 것이 없을 때까지 다시 센다(높이는 내려가기만 하므로 끝난다)
  for (let pass = 0; hasTerrain && !codeT && pass < 4; pass += 1) {
    let changed = false;
    const comp = new Int32Array(W * H).fill(-1); const comps: { level: number; cells: number[] }[] = [];
    for (let c0 = 0; c0 < W * H; c0 += 1) {
      if (lv[c0]! === 0 || comp[c0]! >= 0 || occ[c0] === WATERC || occ[c0] === KEEP) continue;
      const L = lv[c0]!, cells = [c0]; comp[c0] = comps.length;
      for (let h = 0; h < cells.length; h += 1) { const c = cells[h]!, x = c % W, y = (c - x) / W;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { if (!inMap(x + dx, y + dy)) continue; const n = idx(x + dx, y + dy);
          if (comp[n]! < 0 && lv[n] === L && occ[n] !== WATERC && occ[n] !== KEEP) { comp[n] = comps.length; cells.push(n); } } }
      comps.push({ level: L, cells });
    }
    const grassy = "mat" in spec.road;
    for (const ci of comps.map((_, i) => i).sort((a, b) => comps[a]!.level - comps[b]!.level)) {
      const C = comps[ci]!, L = C.level;
      if (terrainName === "highland" && L >= (hf ? hf.summitFrom : 3)) {
        if (!summit.has(C.cells[0]!)) for (const c of C.cells) if (c + W < W * H && lv[c + W] === L && !rampCells.has(c)) { summit.add(c); occ[c] = FOREST; }
        continue;
      }
      const trunk = streets.filter((st) => !(form === "scatter" && st.name === "갈래길"));
      if (C.cells.some((c) => trunk.some((st) => st.cells.has(c)))) continue; // 이미 길이 지나는 단
      const bot = new Int16Array(W).fill(-1), topY = new Int16Array(W).fill(H), cnt = new Int16Array(W);
      for (const c of C.cells) { const x = c % W, y = (c - x) / W; bot[x] = Math.max(bot[x]!, y); topY[x] = Math.min(topY[x]!, y); cnt[x] += 1; }
      // 윗길이 설 수 있는 열: 단이 세로로 이어지고 3줄 이상, 길 줄(절벽 끝 한 줄 위)이 맵 안
      const usable = (x: number) => x >= 0 && x < W && bot[x]! >= 0 && cnt[x] === bot[x]! - topY[x]! + 1 && cnt[x]! >= 3 && bot[x]! - 1 >= 1;
      const nUsable = Array.from({ length: W }, (_, x) => usable(x)).filter(Boolean).length;
      // 오를 길을 낼 수 없는 단(좁은 조각·길에 안 닿는 자리)은 아랫단으로 내린다 — 아무도 못 가는 대지를 남기지 않는다.
      // 아직 길·물 말고는 아무것도 앉지 않았으므로(3a) 키트가 두 단에 걸칠 일이 없다.
      const flatten = () => { for (const c of C.cells) lv[c] = L - 1; lowered += C.cells.length; changed = true; };
      // 작은 대지 조각(160칸 미만)도 내린다 — 동서 끝이 1px 선으로만 보이는 조각 대지가 맵 구석에 남았다(2026-10-22 독립 검수)
      if (nUsable < 12 || C.cells.length < 160) { flatten(); continue; }
      const hStreets = trunk.filter((st) => st.horizontal);
      /** x 열에서 단 아래로 곧게 내려가 아랫단 동서 길에 닿는 오르막 자리 — 길 윗줄(없으면 null). */
      // 아랫단 높이: 보통 한 단 아래, 높이 먼저면 두 단 아래(마을 단 바로 위 단은 두 단 차이 절벽)도 — 3b 가 계단으로 건넌다
      const maxStep = hf ? 2 : 1;
      const lowerAt = (x: number) => { const b = bot[x]! + 1; return b < H ? lv[idx(x, b)]! : -1; };
      // 곧은 폭: 보통 다섯 열(±2). 지형 먼저 언덕·사라지는 단 끝은 곧은 다섯 열이 드물어(ab10 사막 언덕 885칸이 통째로 내려앉음) 못 찾으면 세 열(±1)로 한 번 더 본다.
      let laneR = 2;
      const laneAt = (x: number): { st: Street; y: number } | null => {
        if (!usable(x)) return null;
        for (let d = -laneR; d <= laneR; d += 1) if (!usable(x + d) || bot[x + d] !== bot[x]) return null; // 경사로 단면·절벽 끝이 곧은 자리
        const Ld = lowerAt(x); if (Ld < 0 || Ld >= L || L - Ld > maxStep) return null;
        let y = bot[x]! + 1;
        while (y < H && occ[idx(x, y)] === FREE && lv[idx(x, y)] === Ld) y += 1;
        if (y >= H || occ[idx(x, y)] !== ROAD || y - bot[x]! < 4) return null;
        const st = hStreets.find((h) => h.cells.has(idx(x, y)) && yAt(h, x) === y); if (!st) return null;
        for (let d = -laneR; d <= laneR; d += 1) if (yAt(st, x + d) !== y) return null; // 아랫길도 곧은 자리(오르막이 꺾이는 자리에 붙으면 턱이 남는다)
        for (let yy = bot[x]! - 1; yy < y; yy += 1) for (const sx of [x - 1, x + 1]) if (at(sx, yy) === ROAD || at(sx, yy) === PLAZAC) return null; // 나란한 길 금지
        // 옆 네 열 안에 이미 단을 건너는 남북 길(이음길·다른 오르막)이 있으면 그 길을 쓴다 — 계단 두 개가 붙어 섰다(2026-10-29 b6 terra)
        for (let dx = -4; dx <= 4; dx += 1) { if (Math.abs(dx) < 2) continue; let run = 0; for (let yy = bot[x]! - 1; yy <= bot[x]! + 1; yy += 1) if (at(x + dx, yy) === ROAD || at(x + dx, yy) === PLAZAC) run += 1; if (run >= 3) return null; }
        return { st, y };
      };
      const runOf = (x: number): [number, number] => { let a = x, b = x; while (usable(a - 1)) a -= 1; while (usable(b + 1)) b += 1; return [a, b]; };
      let cands = Array.from({ length: W }, (_, x) => x).filter((x) => laneAt(x));
      if (!cands.length && hf) { laneR = 1; cands = Array.from({ length: W }, (_, x) => x).filter((x) => laneAt(x)); }
      if (!cands.length) { flatten(); continue; }
      type Plan = { lanes: number[]; path: [number, number]; to: Climb["to"]; score: number };
      const plans: Plan[] = [];
      for (const x of cands) {
        const [r0, r1] = runOf(x); const span = r1 - r0;
        const target = Math.max(14, Math.min(36, Math.round(span * 0.5)));
        if (r0 === 0 && x >= 10) plans.push({ lanes: [x], path: [0, x], to: "west", score: Math.abs(x - target) });
        if (r1 === W - 1 && W - 1 - x >= 10) plans.push({ lanes: [x], path: [x, W - 1], to: "east", score: Math.abs(W - 1 - x - target) });
        if (r0 > 0 && r1 < W - 1) for (const x2 of cands) if (x2 - x >= 10 && x2 <= r1) plans.push({ lanes: [x, x2], path: [x, x2], to: "loop", score: 100 + Math.abs(x2 - x - target) });
        // 지형 먼저: 맵 가장자리에 닿지 않는 고원·언덕 꼭대기는 오르막 하나 + 꼭대기 짧은 윗길(막다른 전망길)도 받는다 — 고리를 못 내면 꼭대기가 통째로 내려앉았다(고원 사라짐)
        if (hf && r0 > 0 && r1 < W - 1) plans.push({ lanes: [x], path: [Math.max(r0 + 1, x - 5), Math.min(r1 - 1, x + 5)], to: "loop", score: 200 + Math.abs(x - Math.round((r0 + r1) / 2)) });
      }
      plans.sort((a, b) => a.score - b.score || a.lanes[0]! - b.lanes[0]!);
      let built = false;
      for (const pl of plans.slice(0, 6)) {
        const nBefore = streets.length;
        const up = hStreetFn("윗길", pl.path[0], pl.path[1], (x) => bot[x]! - 1, 1);
        const lanes: Street[] = [];
        // 흩어진 마을의 갈래길이 단 위로 들어와 있으면 윗길이 그 길과 만나도 된다(만난 곳이 갈림목)
        const free = (c: number) => occ[c] === FREE || (form === "scatter" && occ[c] === ROAD && streets.some((st) => st.name === "갈래길" && st.cells.has(c)));
        let ok = [...up.cells].every((c) => free(c) && lv[c] === L && comp[c] === ci);
        // 절벽 끝 한 줄 띄움: 윗길 칸 바로 남쪽은 같은 단(풀밭 한 줄)이어야 한다
        if (ok) ok = [...up.cells].every((c) => c + W < W * H && (up.cells.has(c + W) || lv[c + W] === L));
        for (const x of pl.lanes) {
          if (!ok) break;
          const top = yAt(up, x); const lane = laneAt(x); if (top === null || !lane) { ok = false; break; }
          const v = vStreet("오르막", [[x, top + 1], [x, lane.y - 1]], 1);
          lanes.push(v);
          const Ld = lowerAt(x);
          ok = [...v.cells].every((c) => free(c) && (Math.floor(c / W) <= bot[x]! ? lv[c] === L : lv[c] === Ld));
        }
        if (!ok) { streets.splice(nBefore); continue; }
        for (const st of [up, ...lanes]) { markStreet(st); if (grassy) for (const c of st.cells) trackCells.add(c); }
        const rows = new Map<number, number>(); for (const c of up.cells) { const x = c % W; rows.set(x, Math.max(rows.get(x) ?? -1, Math.floor(c / W))); }
        climbs.push({ level: L, lanes: pl.lanes, path: pl.path, to: pl.to, cells: C.cells, rows, use: [], street: up });
        if (hf && pl.lanes.length === 1 && pl.to === "loop") topStreets.push(up); // 꼭대기 전망길 — 7단계가 그 북쪽에 집 한 채(고원 위 집·망루 자리)를 앉힌다
        built = true; break;
      }
      if (!built) flatten();
    }
    if (!changed) break;
  }

  // ---------- 3b. 길이 단을 건너는 곳 = 절벽을 깎은 계단 ----------
  // 남북 길 단면(줄)을 길을 따라 걸으며 단이 바뀌는 곳마다 절벽을 깎은 계단(코드 5~8, rampArt 통째 조각 — cutPieces.ts)을 놓는다(아래 placeCut).
  // 계단·두 층계참이 곧은 단면이어야 한다. 단면 안에서 단이 섞이면 낮은 쪽으로 깎는다.
  if (hasTerrain) {
    const failWhy = new Map<string, number>(), failAt: string[] = []; // 못 놓은 까닭별 수·자리(경고 글)
    const isRoad = (c: number) => occ[c] === ROAD || occ[c] === PLAZAC;
    const lower = (c: number, to: number) => { if (lv[c]! > to) { lv[c] = to; cutCells += 1; } };
    const rampStreet = (st: Street) => {
      const along = (c: number) => (st.horizontal ? c % W : Math.floor(c / W));
      const across = (c: number) => (st.horizontal ? Math.floor(c / W) : c % W);
      const sec = new Map<number, number[]>();
      for (const c of st.cells) if (isRoad(c)) { const a = along(c); (sec.get(a) ?? sec.set(a, []).get(a)!).push(c); }
      const pos = [...sec.keys()].sort((a, b) => a - b);
      const key = (p: number) => (sec.get(p) ?? []).map(across).sort((a, b) => a - b).join(",");
      const L = (p: number) => Math.min(...(sec.get(p) ?? []).map((c) => lv[c]!));
      // 깎은 동서 길 칸 바로 남쪽이 높으면 그 높은 칸이 길을 가린다 — 한 줄 같이 깎는다
      const lowerSec = (p: number, to: number) => { for (const c of sec.get(p) ?? []) { lower(c, to); if (st.horizontal) { const b = c + W; if (b < W * H && !st.cells.has(b) && lv[b]! > to && !isRoad(b)) lower(b, to); } } };
      for (const p of pos) { const m = L(p); lowerSec(p, m); }
      const straight = (ps: number[]) => ps.every((p) => sec.has(p)) && ps.every((p) => key(p) === key(ps[0]!));
      // 깎은 계단(2026-11-04): 조각이 절벽 면을 통째로 대신하므로 언덕을 깎지 않고 절벽 발치에 놓는다 — 북쪽 오르막(높은 땅이 북쪽) = 발치 낮은 단 한 줄,
      // 남쪽 오르막(역방향, 높은 땅이 남쪽) = 절벽 북쪽 낮은 단 단 차 + 2줄(앞 단 차 줄은 3/4 시점에서 높은 단 뒤에 숨는다). 폭 2~3(한 칸 길은 그 자리만 옆 빈 땅으로 넓힌다),
      // 단 차 1~4, 동서 오르막은 없다(조각이 없다). 양옆은 같은 절벽 면(발치 줄 낮은 단 · 그 너머 높은 단, 물·맵 끝은 된다)이어야 한다 — 절벽이 꺾이는 자리면
      // 조각 옆벽이 풀밭에 선다(scripts/experiments/bbox-village/lay.mts 옆면 규칙). 계단 옆에는 다른 계단이 붙지 않는다(한 덩이로 합쳐져 폭이 넘친다).
      // 옆구리 길(옆에 붙은 다른 길)은 먼저 피하고, 코드 지형은 피할 자리가 없으면 허용한다(relax, 늪 골목이 단에서 끊겼다). 빈 문자열 = 놓았다, 그 밖 = 못 놓은 까닭.
      const freeAt = (x: number, y: number) => { if (x < 0 || x >= W) return false; const n = idx(x, y); return occ[n] === FREE && lv[n] === L(y) && !codeT?.water[n]; };
      const placeCut = (p: number, q: number, lo: number, hi: number, up: number, relax: boolean): string => {
        if (st.horizontal) return "동서 오르막";
        const b0 = up > 0 ? p : q, len = up > 0 ? reverseCutLength(hi - lo) : 1;
        const flight = Array.from({ length: len }, (_, j) => b0 - j * up), ps = [b0 - len * up, ...flight, b0 + up];
        if (!straight(ps) || ps.some((y, j) => L(y) !== (j === len + 1 ? hi : lo))) return "굽은 길";
        const xs = (sec.get(b0) ?? []).map((c) => c % W).sort((a, b) => a - b);
        let x0 = xs[0]!, x1 = xs[xs.length - 1]!;
        if (x1 - x0 + 1 !== xs.length || xs.length > 3) return "폭";
        const flank = (x: number) => x < 0 || x >= W || occ[idx(x, b0)] === WATERC || occ[idx(x, b0)] === KEEP || (lv[idx(x, b0)] === lo && lv[idx(x, b0 + up)] === hi);
        // 다듬을 수 있는 옆면 칸: 빈 땅. 게임의 절벽 습관으로 만든 땅에서는 너머 칸(far)이 이미 높은 단이면 길이어도 된다 — 절벽 끝 길과 만나는 굽은 절벽에서
        // 발치 칸 하나만 낮추면 계단이 선다(2026-11-14: 절벽 줄 굽이가 길 바로 옆에 서면 「옆 절벽」 으로 계단을 못 놓았다).
        // 코드 지형에서는 습관이 없어도 너머 칸이 이미 높은 단인 길이면 된다 — 제 길이 굽어 돌아와 계단 옆 절벽 끝을 지나는 경우(예전에는 그 길 때문에 계단을 못 놓아 길이 단에서 끊겼다)
        const trimmable = (n: number, far: boolean) => !codeT?.water[n] && !rampCells.has(n) && (occ[n] === FREE || (far && lv[n] === hi && ((!!codeT?.habit && occ[n] !== WATERC && occ[n] !== KEEP) || (!!codeT && isRoad(n)))));
        // 옆면이 같은 절벽 면이 아니고 그 두 칸이 빈 땅이면 절벽을 한 칸 곧게 다듬는다(발치 칸 = lo, 그 너머 = hi) — 계단 옆벽이 절벽에 묻힌다
        const trueFlank = (x: number): boolean => {
          if (flank(x)) return true;
          const a = idx(x, b0), b = idx(x, b0 + up);
          if (![a, b].every((n) => trimmable(n, n === b))) return false;
          lv[a] = lo; lv[b] = hi; cutCells += 1;
          return true;
        };
        const side = (x: number) => x < 0 || x >= W || flight.every((y) => { const n = idx(x, y); return !rampCells.has(n) && (relax || !isRoad(n)); });
        const canTrue = (x: number) => x >= 0 && x < W && trimmable(idx(x, b0), false) && trimmable(idx(x, b0 + up), true);
        const fits = (a: number, b: number) => (flank(a - 1) || canTrue(a - 1)) && (flank(b + 1) || canTrue(b + 1)) && side(a - 1) && side(b + 1);
        let add = -1;
        if (xs.length === 1) {
          // 층계참 줄(양 끝)은 이미 다른 길이어도 된다(그 길로 이어진다) — 계단 줄만 빈 땅이어야 한다
          const widen = (x: number) => ps.every((y, j) => freeAt(x, y) || ((j === 0 || j === ps.length - 1) && x >= 0 && x < W && isRoad(idx(x, y)) && lv[idx(x, y)] === L(y)));
          const east = widen(x1 + 1), west = widen(x0 - 1);
          if (east && fits(x0, x1 + 1)) add = ++x1;
          else if (west && fits(x0 - 1, x1)) add = --x0;
          else return east || west ? "옆 절벽" : "폭";
        } else if (!fits(x0, x1)) return "옆 절벽";
        if (!trueFlank(x0 - 1) || !trueFlank(x1 + 1)) return "옆 절벽";
        if (add >= 0) {
          // 넓힌 열은 층계참 너머로 한 줄씩 더(길이 곧게 이어질 때) — 세 줄짜리 혹은 도시 형태 자가 막다른 토막으로 짚는다
          const orig = String(add === x1 ? x0 : x1), track = [...st.cells].some((c) => trackCells.has(c));
          const rows = [...ps, ...[ps[0]! - up, ps[ps.length - 1]! + up].filter((y) => sec.has(y) && key(y) === orig && freeAt(add, y))];
          for (const y of rows) { const n = idx(add, y); if (isRoad(n)) continue; occ[n] = ROAD; st.cells.add(n); sec.get(y)!.push(n); if (track) trackCells.add(n); }
        }
        for (const y of flight) for (const c of sec.get(y)!) { ramps[c] = rampCode(up > 0 ? "s" : "n", true); rampCells.add(c); }
        return "";
      };
      for (let guard = 0; guard < 40; guard += 1) {
        let fixed = false;
        for (let i = 0; i + 1 < pos.length; i += 1) {
          const p = pos[i]!, q = pos[i + 1]!; if (q !== p + 1) continue;
          const lp = L(p), lq = L(q); if (lp === lq) continue;
          if ([...(sec.get(p) ?? []), ...(sec.get(q) ?? [])].some((c) => rampCells.has(c))) continue;
          const up = lq > lp ? 1 : -1; // 높은 쪽 방향(along 축)
          // 조각은 단 차 4(CUT_MAX_RISE)까지 — 더 높으면 높은 쪽을 깎는다(코드 지형 길 찾기는 두 단까지만 건넌다)
          const lo = Math.min(lp, lq), hi = lo + Math.min(CUT_MAX_RISE, Math.abs(lp - lq));
          if (Math.abs(lp - lq) > CUT_MAX_RISE) { lowerSec(up > 0 ? q : p, hi); fixed = true; break; }
          let why = placeCut(p, q, lo, hi, up, false);
          if (why && codeT && !placeCut(p, q, lo, hi, up, true)) why = "";
          // 그 자리에 못 놓으면 높은 쪽으로 k칸 밀어(그만큼 길을 낮은 단으로 깎아) 곧은 절벽 자리를 찾는다 — 길이 언덕을 깎고 오르는 모습(예전 3b 와 같다).
          // 깎은 칸이 더 낮아지면 옆 칸과 절벽 면이 달라지므로 한 칸씩 밀며 본다. 못 놓으면 되돌린다.
          for (let k = 1; why && k <= 6; k += 1) {
            const between = Array.from({ length: k }, (_, j) => (up > 0 ? q : p) + j * up), beyond = (up > 0 ? q : p) + k * up;
            if (!between.every((y) => sec.has(y) && L(y) === hi) || !sec.has(beyond) || L(beyond) !== hi || !straight([...between, beyond])) break;
            const saved = between.flatMap((y) => (sec.get(y) ?? []).map((c) => [c, lv[c]!] as const));
            for (const y of between) lowerSec(y, lo);
            const pp = up > 0 ? between[k - 1]! : beyond, qq = up > 0 ? beyond : between[k - 1]!;
            why = placeCut(pp, qq, lo, hi, up, false);
            if (why && codeT && !placeCut(pp, qq, lo, hi, up, true)) why = "";
            if (why) for (const [c, v] of saved) lv[c] = v;
          }
          if (!why) rampCount += 1;
          else {
            rampFails += 1; failWhy.set(why, (failWhy.get(why) ?? 0) + 1);
            const foot = sec.get(up > 0 ? p : q) ?? []; if (foot.length) failAt.push(`(${Math.min(...foot.map((c) => c % W))},${Math.floor(foot[0]! / W)}) ${why}`);
            for (const c of [...(sec.get(p) ?? []), ...(sec.get(q) ?? [])]) rampCells.add(c);
          }
          fixed = true; break;
        }
        if (!fixed) break;
      }
    };
    // 절벽 끝 바로 위를 지나는 동서 길(둑길 마을 이음길처럼 등고선 줄에 걸린 길)은 그 남쪽 한 줄을 길 높이로 올려 풀밭 한 줄을 둔다
    for (const st of streets) if (st.horizontal) for (const c of st.cells) {
      const b = c + W; if (b >= W * H || !isRoad(c) || isRoad(b) || lv[b]! >= lv[c]!) continue;
      // 그 줄을 남북 길이 건너면(두 칸 안) 올리지 않는다 — 올리면 길 칸만 한 칸 폭 홈으로 남아 깎은 계단(폭 2~3 + 양옆 절벽 면)이 설 자리가 없다
      // (2026-11-14 세 칸 절벽 게임: 오름길이 절벽 끝 길을 만나는 곳마다 「폭」 으로 계단을 못 놓았다). 게임의 절벽 습관으로 만든 땅에만 — 옛 땅은 예전 그대로.
      if (codeT?.habit && [-2, -1, 1, 2].some((d) => { const x = (b % W) + d; return x >= 0 && x < W && isRoad(b + d); })) continue;
      if ([b, b + W].some((n) => n < W * H && (occ[n] === WATERC || occ[n] === KEEP))) continue;
      lv[b] = lv[c]!;
    }
    for (const st of streets) rampStreet(st);
    // 실패한 건널목 표시로 넣었던 칸(경사로 코드 없음)은 빼고, 경사로가 있는 칸만 남긴다
    for (const c of [...rampCells]) if (!ramps[c]) rampCells.delete(c);
    if (rampFails) warnings.push(`길이 단을 건너는 곳 ${rampFails}군데에 깎은 계단을 놓지 못했다(${[...failWhy].map(([k, v]) => `${k} ${v}`).join(" · ")}: ${failAt.slice(0, 6).join(", ")}) — 그 길은 단에서 끊긴다.`);
  }
  // 고른 마당이 계단이나 문 길을 못 냈으면 다음 마당 후보로 처음부터 다시 짓는다(후보가 떨어지면 예전 고리 배치) — 여기까지는 계획뿐이라 맵에 칠한 것이 없다
  if (codePlan?.layout.yard && (rampFails > 0 || codePlan.report.roadsFailed.length > 0)) return buildBeodeulVillage(draft, mapId, theme, seed, formArg, terrainArg, forestType, { ...options, yardTry: (options.yardTry ?? 0) + 1 });
  rel = { width: W, height: H, levels: Array.from(lv), ramps: ramps.slice() };
  invalidateReliefSlopes(rel);
  // 장면 터는 길과 계단을 다 낸 뒤 «비워 둔 걸음 자리» 로 — 뒷길·집 곁 소품·밭이 들어오지 않는다(장면을 놓기 직전에 빈 땅으로 되돌린다).
  // 계단보다 먼저 바꾸면 깎은 계단의 옆면(빈 땅이어야 한다)을 터가 막아 그 길이 단에서 끊겼다(탐침: 광장 마을 문 앞 못 닿음 13 → 22).
  if (codePlan) for (const c of [...codePlan.sceneYards.work, ...codePlan.sceneYards.gather]) if (occ[c] === FREE) occ[c] = CLEAR;

  planStep("뒷길 고리");
  // ---------- 4. 광장(광장 마을만) ----------
  let plazaX = -1, plazaCy = -1, prx = 0, pry = 0;
  let plazaCells: number[] = [];
  const throughPlaza = new Set<number>(); // 코드 지형: 광장을 지나는 길 칸(판석으로 깔되 소품을 얹지 않는다)
  if (codePlan) {
    if (codePlan.plaza) {
      plazaX = codePlan.g.x; plazaCy = codePlan.g.y; prx = ri(4, 5); pry = 3;
      const gl = lv[idx(plazaX, plazaCy)]!;
      const ok = (c: number) => (occ[c] === FREE || occ[c] === ROAD) && lv[c] === gl && !rampCells.has(c);
      // 모이는 곳에서 이어진 칸만(단 너머·건물 뒤로 판석이 번지지 않게)
      const sl = squareLook(prx, pry);
      if (sl) { prx = Math.round(sl.rx); pry = Math.round(sl.ry); }
      const inBlob = new Set((sl ? plazaShape(sl, plazaX, plazaCy) : blob(plazaX, plazaCy, prx, pry, 0.1)).filter(ok));
      const s0 = idx(plazaX, plazaCy); const q = inBlob.has(s0) ? [s0] : []; const seenP = new Set(q);
      for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { if (!inMap(x + dx, y + dy)) continue; const n = idx(x + dx, y + dy); if (inBlob.has(n) && !seenP.has(n)) { seenP.add(n); q.push(n); } } }
      plazaCells = q;
      for (const c of plazaCells) { if (occ[c] === ROAD) throughPlaza.add(c); occ[c] = PLAZAC; }
    }
  } else if (form === "plaza") {
  const plazaX0 = (() => {
    if (riverX >= 0) return riverLeft ? eastStart + Math.round((W - eastStart) * 0.5) + ri(-3, 3) : Math.round(riverX * 0.5) + ri(-3, 3);
    if (spec.feature === "pond") return pondSide === "w" ? Math.round(W * 0.6) + ri(-3, 3) : Math.round(W * 0.4) + ri(-3, 3);
    return Math.round(W * 0.48) + ri(-4, 4);
  })();
  // 광장은 큰길 남쪽으로 부풀린다 — 북쪽 띠는 앵커 건물(광장을 보는 여관·회관)이 쓴다
  prx = ri(5, 6); pry = ri(3, 4);
  const sl = squareLook(prx, pry);
  if (sl) { prx = Math.round(sl.rx); pry = Math.round(sl.ry); }
  // 남쪽으로 내려가는 이음길이 광장을 가르지 않는 자리로 민다(길이 판석을 가르면 결절점이 둘로 쪼개진다)
  const southLaneXs = connectors.filter((c) => [...c.cells].some((i) => Math.floor(i / W) > (yAt(main, i % W) ?? 0))).map((c) => Math.min(...[...c.cells].map((i) => i % W)));
  plazaX = (() => {
    const clear = (x: number) => x - prx - 1 > 0 && x + prx + 1 < W - 1 && southLaneXs.every((lx) => Math.abs(lx - x) > prx + 2)
      && (riverX < 0 || x + prx + 2 < riverX || x - prx - 2 > riverX + 4);
    for (let d = 0; d < W; d += 1) for (const x of [plazaX0 + d, plazaX0 - d]) if (clear(x)) return x;
    return plazaX0;
  })();
  plazaCy = yMainAt(plazaX) + 1.5 + pry;
  // 큰길은 광장 북쪽 가장자리를 그대로 지나간다(길망이 광장에서 끊기지 않게)
  plazaCells = (sl ? plazaShape(sl, plazaX, plazaCy) : blob(plazaX, plazaCy, prx, pry, 0.08)).filter((c) => occ[c] !== WATERC && occ[c] !== KEEP && !main.cells.has(c));
  // 광장은 판석 46칸 안팎 — 소품이 아래층을 덮어도 결절점(24칸)이 남게, 모자라면 가로로 넓힌다
  for (let grow = 1; plazaCells.length < 46 && grow <= 4; grow += 1) {
    for (const c of sl ? plazaShape(sl, plazaX, plazaCy, grow) : blob(plazaX, plazaCy, prx + grow, pry, 0.08)) if (!plazaCells.includes(c) && occ[c] !== WATERC && occ[c] !== KEEP && !main.cells.has(c)) plazaCells.push(c);
  }
  // 광장은 한 단 — 광장 자리 큰길과 같은 단만(단 너머로 판석이 번지지 않게)
  if (hasTerrain) { const pl = lv[idx(plazaX, Math.min(H - 1, yMainAt(plazaX)))]!; plazaCells = plazaCells.filter((c) => lv[c] === pl && !rampCells.has(c)); }
  for (const c of plazaCells) occ[c] = PLAZAC;
  }
  // 읍의 광장(beodeulTownCore.ts): 네모 칸을 따로 기억해 테(길 포석)와 안(그 게임의 광장 돌)을 나눠 깔고, 변 가운데로 길을 들인다
  const squareCells = ground.pavedCore && form === "plaza" ? plazaCells.slice() : [];
  const squareFloor = SQUARE_FLOORS[lookHash(`square|${activeKitLook() ?? ""}|${TS_ID}`) % SQUARE_FLOORS.length]!;
  if (squareCells.length) { const gl = lv[squareCells[0]!];
    for (const c of squareApproaches(W, H, squareBox(W, squareCells)!, (c) => occ[c] === FREE && lv[c] === gl && !rampCells.has(c), (c) => occ[c] === ROAD)) occ[c] = ROAD; }
  const squareEdge = new Set(squareRing(W, H, squareCells).ring); // 광장 테 줄 — 길 포석으로 깔리므로 기물이 서면 길을 끊는다
  const plazaSet = new Set(plazaCells);

  planStep("광장");
  // ---------- 5. 못·늪 (길을 피해) ----------
  const nearStreet = (c: number, d: number) => {
    const x = c % W, y = (c - x) / W;
    for (let dy = -d; dy <= d; dy += 1) for (let dx = -d; dx <= d; dx += 1) { const v = at(x + dx, y + dy); if (v === ROAD || v === PLAZAC || v === KEEP) return true; }
    return false;
  };
  const pondCells: number[] = [];
  const bogRing = new Set<number>(); // 늪 물가 한 줄(이끼 늪, 막힘) — 12b 에서 진흙 둑 덧그림
  if (pondPlan && spec.pond) {
    const { cx, cy, rx, ry } = pondPlan;
    const ring = spec.pond.ring ? blob(cx, cy, rx + 2.5, ry + 2.2, lawnOverlay ? 0.22 : 0.12) : [];
    for (const c of ring) if (occ[c] === FREE && !nearStreet(c, 0)) { occ[c] = POND_RING; surfaceAt.set(c, spec.pond.ring!); }
    for (const c of blob(cx, cy, rx, ry, 0.14)) if ((occ[c] === FREE || occ[c] === POND_RING) && !nearStreet(c, 1)) { occ[c] = WATERC; pondCells.push(c); surfaceAt.set(c, spec.pond.water); }
    if (lawnOverlay) {
      // 풀밭은 2층 덧그림(자연 가장자리)이라 1층은 모래 그대로, 물 칸은 8이웃이 모두 물·풀밭이어야 한다 — 모래에 바로 닿는 물·4칸 미만 물 조각은 풀밭으로
      for (const c of ring) if (occ[c] === POND_RING) surfaceAt.delete(c);
      for (let pass = 0; pass < 4; pass += 1) {
        let changed = 0;
        for (const c of [...pondCells]) {
          const x = c % W, y = (c - x) / W;
          const bare = [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]].some(([dx, dy]) => { const v = at(x + dx!, y + dy!); return v !== WATERC && v !== POND_RING; });
          const nWater = [[0, -1], [0, 1], [-1, 0], [1, 0]].filter(([dx, dy]) => at(x + dx!, y + dy!) === WATERC).length;
          if (bare || nWater <= 1) { occ[c] = POND_RING; surfaceAt.delete(c); pondCells.splice(pondCells.indexOf(c), 1); changed += 1; }
        }
        if (!changed) break;
      }
      if (pondCells.length < 4) for (const c of pondCells.splice(0)) { occ[c] = POND_RING; surfaceAt.delete(c); }
      for (let c = 0; c < W * H; c += 1) if (occ[c] === POND_RING) lawnSet.add(c);
      for (const c of pondCells) lawnSet.add(c);
    }
  }

  if (codeT && spec.pond) {
    // 코드 지형의 못(오아시스·얼음 못·늪 못): 물 칸은 테마 물 표본, 물가 두 칸은 물가 고리(사막은 풀밭 덧그림)
    const pond = spec.pond;
    for (let c = 0; c < W * H; c += 1) if (occ[c] === WATERC && codeT.water[c]) { pondCells.push(c); surfaceAt.set(c, pond.water); }
    for (let c = 0; c < W * H; c += 1) {
      if (occ[c] !== FREE) continue; const x = c % W, y = (c - x) / W; let near = false;
      for (let dy = -2; dy <= 2 && !near; dy += 1) for (let dx = -2; dx <= 2; dx += 1) { if (at(x + dx, y + dy) === WATERC && lv[idx(x + dx, y + dy)] === lv[c] && dx * dx + dy * dy <= 5) { near = true; break; } }
      if (!near || nearStreet(c, 0)) continue;
      occ[c] = POND_RING; if (pond.ring && !lawnOverlay) surfaceAt.set(c, pond.ring);
    }
    if (lawnOverlay) { for (let c = 0; c < W * H; c += 1) if (occ[c] === POND_RING) lawnSet.add(c); for (const c of pondCells) lawnSet.add(c); }
  }
  planStep("못·늪");
  // ---------- 6. 앵커 건물(광장 북쪽) ----------
  /** 지형 위 자리: 발자국 전부 한 단(L), 가림 규칙(남쪽 k줄 칸은 L + k − 1 이하 — 3/4 시점에서 들린 남쪽 칸이 키트 아랫줄을 덮지 않게),
   *  문이 있으면 문 앞 칸도 같은 단이고 경사로가 아니다. 키트 그림은 한 단 위에만 앉는다(반쯤 걸치면 절벽이 그림을 가른다). */
  const LV = (x: number, y: number) => (inMap(x, y) ? lv[idx(x, y)]! : 0);
  const flatOn = (k: Kit, x: number, y: number): boolean => {
    if (!hasTerrain) return true;
    const L = LV(x, y);
    for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) if (LV(x + i, y + j) !== L) return false;
    for (let i = 0; i < k.w; i += 1) for (let kk = 1; kk <= 2; kk += 1) if (inMap(x + i, y + k.h - 1 + kk) && LV(x + i, y + k.h - 1 + kk) > L + kk - 1) return false;
    // 문 앞 칸도 같은 단·경사로 아님, 그리고 절벽 끝이 아니다(바로 남쪽이 낮으면 문 앞 길이 절벽 위에 놓인다)
    if (k.door) { const fx = x + k.door.dx, fy = y + k.door.dy + 1; if (inMap(fx, fy) && (LV(fx, fy) !== L || rampCells.has(idx(fx, fy)) || (inMap(fx, fy + 1) && LV(fx, fy + 1) < L && !rampCells.has(idx(fx, fy + 1))))) return false; }
    return true;
  };
  const fits = (k: Kit, x: number, y: number, margin = 0, allow: (v: number) => boolean = (v) => v === FREE || v === POND_RING) => {
    if (x < 0 || y < 0 || x + k.w > W || y + k.h > H) return false;
    if (noFront.size && k.door && inMap(x + k.door.dx, y + k.door.dy + 1) && noFront.has(idx(x + k.door.dx, y + k.door.dy + 1))) return false; // 다시 짓는 판: 갇혔던 주머니에 문을 내지 않는다(띠 지형 집 · 방앗간 · 등대도)
    for (let j = -margin; j < k.h + margin; j += 1) for (let i = -margin; i < k.w + margin; i += 1) {
      const inside = i >= 0 && j >= 0 && i < k.w && j < k.h;
      const v = at(x + i, y + j);
      if (inside) { if (!allow(v)) return false; } else if (v === BLD) return false;
    }
    return flatOn(k, x, y);
  };
  /** 칸들이 모두 한 단이고 경사로가 아닌가(밭·울타리·문 앞 토막 길). */
  const flatCells = (cells: number[]): boolean => !hasTerrain || (cells.length === 0 || cells.every((c) => lv[c] === lv[cells[0]!] && !rampCells.has(c)));
  /** 새 길 칸이 절벽 끝(바로 남쪽이 낮은 단, 경사로 아님) 위가 아닌가 — 절벽 끝 바로 위의 길은 어색하다(RIM_GAP 규칙). */
  const offRim = (cells: number[]): boolean => !hasTerrain || cells.every((c) => !(c + W < W * H && lv[c + W]! < lv[c]! && !rampCells.has(c + W)));
  const propUses = new Map<string, number>();
  const placedProps: { id: string; x: number; y: number }[] = [];
  /** 이미 많이 놓였거나 반경 10칸 안에 같은 기물이 있으면 후순위로 미뤄 한 맵 안 복붙 현상을 막는다. */
  const pickDiverseProp = (pool: readonly string[], cx: number, cy: number): Kit => {
    let bestId = pool[0]!;
    let bestScore = Infinity;
    for (const id of pool) {
      const used = propUses.get(id) ?? 0;
      const near = placedProps.some((p) => p.id === id && Math.hypot(p.x - cx, p.y - cy) <= 10);
      const s = rand() + used * 2.2 + (near ? 5.0 : 0);
      if (s < bestScore) { bestScore = s; bestId = id; }
    }
    return K(bestId);
  };
  const claim = (k: Kit, x: number, y: number, v: number, record: boolean) => {
    for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) {
      set(x + i, y + j, v);
      const r = k.def.rows[j]; if (r && ((r.tiles[i] ?? -1) >= 0 || (r.upperTiles?.[i] ?? -1) >= 0) && inMap(x + i, y + j)) cover[idx(x + i, y + j)] = 1;
    }
    if (v === PROP && !record) {
      propUses.set(k.id, (propUses.get(k.id) ?? 0) + 1);
      placedProps.push({ id: k.id, x: x + k.w * 0.5, y: y + k.h * 0.5 });
    }
    stamps.push({ kit: k.id, x, y, record, v });
  };
  const anchors: string[] = [];
  /** 물가에 걸치는 키트(물레방아·생선 시장): 계획 칸은 잡되 물이던 칸은 물로 남겨 물로 칠해지게 한다. */
  // 서 있는 소품(생선 시장 좌판)의 발 — 막힌 칸, 없으면 맨 아래 줄의 그림 칸. 발이 물 위면 stamp_object 가 거절한다
  // (작은 포구·포구 길가에서 좌판이 매번 「찍기 실패」로 빠졌다, 2026-10-22). 물에 걸치는 것은 발 밖 칸만.
  const feetOnWater = (k: Kit, x: number, y: number): boolean => {
    const blocks = (t: number) => { if (t < 0) return false; const p = ts.passability?.[t]; return !!p && !p.up && !p.down && !p.left && !p.right; };
    const cells: [number, number][] = [];
    k.def.rows.forEach((row, j) => (row.upperTiles ?? []).forEach((t, i) => { if (blocks(t)) cells.push([i, j]); }));
    if (!cells.length) (k.def.rows[k.h - 1]?.upperTiles ?? []).forEach((t, i) => { if (t >= 0) cells.push([i, k.h - 1]); });
    return cells.some(([i, j]) => at(x + i, y + j) === WATERC);
  };
  const claimKeepingWater = (k: Kit, x: number, y: number, v: number) => {
    const wet: number[] = [];
    for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) if (at(x + i, y + j) === WATERC) wet.push(idx(x + i, y + j));
    claim(k, x, y, v, true);
    for (const c of wet) occ[c] = WATERC;
  };
  /** 문 앞 칸에서 가장 가까운 길·광장까지 빈 땅으로 BFS 해 1칸 폭 문 앞 길을 낸다(건물·물은 피한다). */
  const linkToRoad = (fx: number, fy: number, commit = true): boolean => {
    if (!inMap(fx, fy)) return false;
    const prev = new Int32Array(W * H).fill(-2); const start = idx(fx, fy); prev[start] = -1; const q = [start];
    for (let h = 0; h < q.length; h += 1) {
      const c = q[h]!; const x = c % W, y = (c - x) / W;
      if (c !== start && (occ[c] === ROAD || occ[c] === PLAZAC)) {
        if (!commit) return true;
        for (let t = prev[c]!; t >= 0; t = prev[t]!) if (occ[t] === FREE || occ[t] === POND_RING) occ[t] = ROAD;
        if (occ[start] === FREE || occ[start] === POND_RING) occ[start] = ROAD;
        return true;
      }
      for (const [dx, dy] of [[0, 1], [0, -1], [1, 0], [-1, 0]] as const) {
        const nx = x + dx, ny = y + dy; if (!inMap(nx, ny)) continue; const n = idx(nx, ny);
        if (prev[n] !== -2) continue; const v = occ[n];
        if (rel && !reliefAllowsStep(rel, x, y, nx, ny)) continue; // 단은 경사로로만 오른다
        if (hasTerrain && (v === FREE || v === POND_RING) && ny + 1 < H && lv[n + W]! < lv[n]! && !rampCells.has(n + W)) continue; // 새 길을 절벽 끝 위로 내지 않는다
        if (v === FREE || v === POND_RING || v === ROAD || v === PLAZAC) { prev[n] = c; q.push(n); }
      }
    }
    return false;
  };
  const doorFronts: { x: number; y: number; kit: string; actualY?: number }[] = [];
  // 모이는 곳 — 형태마다 「왜 거기」가 있는 자리. 앵커 건물은 그 길의 북쪽에서 문으로 길을 본다.
  /** 코드 지형: 미리 잡아 둔 건물 자리를 계단·길 정리 뒤 다시 확인하고 앉힌다. */
  const claimCodeSpot = (sp: CodeSpot): boolean => {
    for (let j = 0; j < sp.k.h; j += 1) for (let i = 0; i < sp.k.w; i += 1) { const c = idx(sp.x + i, sp.y + j); if (occ[c] === RESV) occ[c] = FREE; }
    if (!fits(sp.k, sp.x, sp.y)) { codePlan!.report.failed.push(`${sp.role}(${sp.want.x},${sp.want.y}) — 계단·길을 놓은 뒤 문 앞이 계단·절벽 끝이 되어 앉지 못했다`); return false; }
    claim(sp.k, sp.x, sp.y, BLD, true);
    const f = idx(sp.front.x, sp.front.y); if (occ[f] === FREE) occ[f] = ROAD;
    const actualY = sp.y + sp.k.door!.innerDy + 1;
    doorFronts.push({ x: sp.front.x, y: sp.front.y, kit: sp.k.id, ...(actualY !== sp.front.y ? { actualY } : {}) });
    return true;
  };
  const gather: { s: Street; x: number; why: string } = codePlan ? { s: main, x: codePlan.g.x, why: codePlan.report.auto ? "자동 배치(물가 · 큰길 어귀 쪽)" : "조수가 고른 모이는 곳" } : (() => {
    if (form === "plaza") return { s: main, x: plazaX, why: "큰길 위 광장" };
    // 지형 먼저: 모이는 곳(앵커 건물)은 땅이 정한다 — 강을 건너는 나루로 내려가는 길목, 윗단으로 오르는 계단 어귀, (그다음 형태별 자리)
    if (hf && form !== "riverbank" && spec.feature !== "pond") {
      if (ford) return { s: main, x: ford.x + 3, why: "나루(널다리)로 내려가는 길목" };
      const cl = climbs.filter((c) => c.level <= hf!.villageLevel + 2).sort((a, b) => a.level - b.level)[0];
      if (cl && cl.lanes.length) return { s: main, x: cl.lanes[0]! + 3, why: "윗단으로 오르는 계단 어귀" };
    }
    if (form === "riverbank") return { s: entryLane ?? main, x: Math.max(...[...main.cells].map((c) => c % W)) + 4, why: "들길이 둑길과 만나는 어귀" };
    if (form === "scatter") return { s: main, x: junctionX + (junctionX + 4 < W - 2 ? 3 : -3), why: "오솔길 갈림길" };
    if (riverX >= 0) return { s: main, x: riverLeft ? riverX + 9 : riverX - 6, why: "다리 머리" };
    if (coastStreet) { const pier = coastSpots.find((sp) => sp.kind === "pier"); return { s: main, x: pier ? pier.x + 1 : Math.round(W * 0.5) + 2, why: "잔교 앞 물가 큰길" }; }
    if (theme === "coast") { const lane = connectors.find((c) => c.name === "포구 길"); const lx = lane ? Math.min(...[...lane.cells].map((c) => c % W)) : Math.round(W / 2); return { s: main, x: lx + 3, why: "포구 길이 큰길과 만나는 어귀" }; }
    if (spec.feature === "pond") return { s: main, x: pondSide === "w" ? Math.round(W * 0.2) + 10 : Math.round(W * 0.8) - 10, why: theme === "desert" ? "못(오아시스)으로 드는 어귀" : theme === "snow" ? "얼어붙은 못가로 드는 어귀" : "못가로 드는 어귀" };
    return { s: main, x: 7, why: "큰길이 마을로 드는 어귀" };
  })();
  // 모이는 곳은 길이 곧은 자리(앞뒤 4칸 같은 줄)에 — 길이 꺾이는 자리에 앵커·어귀·우물을 두면 폭 2 길의 아랫줄이 2~3칸 턱으로 남는다.
  // 이미 곧으면 그대로(결과 불변).
  if (gather.s.horizontal && form !== "plaza" && !codePlan) { // 광장 마을은 광장 맞은편 그대로
    const straightAt = (x: number) => { const y = yAt(gather.s, x); if (y === null) return false; for (let e = -4; e <= 4; e += 1) if (yAt(gather.s, x + e) !== y) return false; return true; };
    const hit = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6].map((d) => gather.x + d).find((x) => x >= 4 && x < W - 4 && straightAt(x));
    if (hit !== undefined) gather.x = hit;
  }
  let gatherDoor: { x: number; y: number } | null = null;
  if (codePlan) {
    for (const sp of codePlan.spots) if ((sp.role === "landmark" || sp.role === "anchor") && claimCodeSpot(sp)) {
      anchors.push(sp.k.id); if (sp.role === "anchor" && (!gatherDoor || !askedPool.size)) gatherDoor = { ...sp.front }; // 요청 건물이 여럿이면 첫째(큰 건물 자리)의 문 앞이 모이는 곳이다
      if (sp.asked) askedSeats.set(sp.asked, { kit: sp.k.id, x: sp.x, y: sp.y, door: { x: sp.front.x, y: sp.y + sp.k.door!.innerDy + 1 } });
    }
    if (!gatherDoor && !codePlan.plaza) gatherDoor = { x: codePlan.g.x, y: codePlan.g.y - 1 };
  } else {
    // 중세 건물 마을 및 큰 광장·읍 마을은 모이는 곳에 building-gen 공공·앵커 건물을 최우선 배치하고 자리가 좁으면 기본 앵커로 폴백한다
    const bgenStreetAnchors = !gameLook?.houses && roofs !== "log" && (ground.rank === "town" || form === "plaza")
      ? have(theme === "coast" ? BGEN_COAST_ANCHORS : theme === "river" ? BGEN_CIVIC_ANCHORS : [])
      : [];
    const anchorPool = roofs === "classic"
      ? have(theme === "coast" ? CLASSIC_COAST_ANCHORS : CLASSIC_ANCHORS)
      : roofs === "medieval"
        ? have(MEDIEVAL_ANCHORS)
        : [];
    const cand = (anchorPool.length ? anchorPool : [...bgenStreetAnchors, ...have(culturePool(spec.anchors))]).filter((id) => K(id).door);
    const shuf = (xs: readonly string[]) => xs.map((id) => ({ id, r: rand() })).sort((a, b) => a.r - b.r).map((o) => o.id);
    const order = [...shuf(cand.filter((id) => id.includes("-bgen-"))), ...shuf(cand.filter((id) => !id.includes("-bgen-")))];
    // 가까운 자리부터, 안 되면 ±16칸까지(계단식 비탈 물가 띠 88×56 seed 11 은 ±10 안이 다 단 경계였다 — 길가 집 띠가 지형·물에 좁아진 마을에서 앵커를 놓치지 않게 — 앞 자리에서 찾으면 결과는 그대로)
    // 길에 바로 붙일 자리가 없으면 1~2칸 물러앉히고 문 앞을 길로 잇는다(굽은 길이 집 밑으로 파고드는 자리·좁은 집 띠) — 바로 붙는 자리를 다 본 뒤에만
    /** 모이는 곳의 큰길 북쪽에 건물 하나(ids 가운데 먼저 맞는 것)를 앉힌다 — 앉힌 자리, 없으면 null. */
    const seatOnGatherStreetPool = (ids: readonly string[]): { id: string; x: number; y: number; door: { x: number; y: number } } | null => {
      if (!ids.length) return null;
      const candStreets = [gather.s, ...streets.filter((s) => s.horizontal && s !== gather.s)];
      for (const st of candStreets) {
        for (const setback of [0, 1, 2, 3, 4]) {
          for (const off of [0, -2, 2, -4, 4, -6, 6, -8, 8, -10, 10, -13, 13, -16, 16, -20, 20]) {
            for (const id of ids) {
              const k = K(id); const d = k.door!; const fx = gather.x + off;
              let top = yAt(st, fx) ?? -1;
              if (top < 0) continue;
              while (top > 1 && (occ[idx(fx, top - 1)] === PLAZAC || occ[idx(fx, top - 1)] === ROAD)) top -= 1;
              const x = fx - d.dx, y = top - 1 - d.dy - setback;
              const stub = Array.from({ length: setback }, (_, j) => idx(fx, top - 1 - j));
              if (stub.some((c) => occ[c] !== FREE && occ[c] !== PLAZAC) || !flatCells([...stub, idx(fx, top)])) continue;
              if (fits(k, x, y)) {
                claim(k, x, y, BLD, true); for (const c of stub) if (occ[c] === FREE) occ[c] = ROAD;
                const actualY = y + d.innerDy + 1, mouthY = top - setback;
                anchors.push(id); doorFronts.push({ x: fx, y: mouthY, kit: id, ...(actualY !== mouthY ? { actualY } : {}) }); gatherDoor ??= { x: fx, y: top };
                return { id, x, y, door: { x: fx, y: actualY } };
              }
            }
          }
        }
      }
      return null;
    };
    const seatOnGatherStreet = (ids: readonly string[]): { id: string; x: number; y: number; door: { x: number; y: number } } | null =>
      seatOnGatherStreetPool(ids.filter((id) => id.includes("-bgen-")))
      ?? seatOnGatherStreetPool(ids.filter((id) => !id.includes("-bgen-")));
    // 요청 건물(성벽 마을 · 띠 지형 마을)이 먼저 모이는 곳의 큰길가에 선다 — 하나라도 서면 그것이 이 마을의 큰 건물이다(여관을 더 세우지 않는다)
    let done = false;
    for (const [w, ks] of askedPool) {
      if (!ks.length) continue;
      const got = seatOnGatherStreet(ks.map((k) => k.id));
      if (got) { askedSeats.set(w, { kit: got.id, x: got.x, y: got.y, door: got.door }); done = true; }
    }
    if (!done) done = !!seatOnGatherStreet(order);
    if (!done) warnings.push(form === "plaza" ? "광장 맞은편(큰길 북쪽)에 앵커 건물이 들어갈 자리가 없었다." : `모이는 곳(${gather.why})에 앵커 건물이 들어갈 자리가 없었다.`);
  }
  // 길가·물가 띠 마을: 앵커 문 맞은편(길 남쪽)에 작은 판석 어귀 — 광장이 아니라 문 앞 마당 크기
  if (gatherDoor && (form === "street" || form === "riverbank") && !coastStreet && !codePlan) { // 포구 길가는 길 아래가 바로 잔교 머리 물가 — 판석 대신 물가 소품
    const yBelow = gatherDoor.y + gather.s.width;
    const gl = lv[idx(gatherDoor.x, gatherDoor.y)]!;
    const big = roofs === "medieval" || roofs === "classic"; // 중세·클래식 건물 마을: 공공 건물 앞 작은 광장
    const apron = blob(gatherDoor.x, yBelow + (big ? 2 : 1), big ? 4.2 : 2.6, big ? 2.2 : 1.4, 0.05).filter((c) => occ[c] === FREE && lv[c] === gl && !rampCells.has(c));
    for (const c of apron) { occ[c] = PLAZAC; plazaCells.push(c); plazaSet.add(c); }
  }

  // 요청 건물의 결과: 선 것은 킷과 문 앞 칸, 못 선 것은 까닭(맞는 킷 없음 · 자리 없음). 조용히 넘어가지 않는다 — 경고와 data.asked 로 조수에게 간다.
  const askedReport = [...askedPool].map(([w, ks]) => {
    const seat = askedSeats.get(w);
    return seat ? { asked: w, ...seat, ...(askedNear.has(w) ? { nearest: true } : {}) } : { asked: w, failed: ks.length ? "no flat one-level spot with a walkable door front by the gather" : "no building kit of this chipset is close to that id or word — the village's own big building was built instead" };
  });
  for (const a of askedReport) if ("failed" in a) warnings.push(`Asked building "${a.asked}" was not built: ${a.failed}.${askedPool.get(a.asked)!.length ? " Stamp it with stamp_object next to the gather — the tool names a spot where the whole building stands on one level and its door can be walked to." : ""}`);
  planStep("큰 건물 자리");
  // ---------- 8. 일터 소품 덩이 ----------
  const propFits = (k: Kit, x: number, y: number) => fits(k, x, y, 0) && (() => {
    // 길·문 앞 칸 바로 위·옆을 막지 않는다(문 앞 길 칸은 ROAD 라 fits 에서 이미 빠짐)
    for (let i = -1; i <= k.w; i += 1) { const v = at(x + i, y + k.h); if (v === KEEP) return false; }
    return true;
  })();
  const cluster = (ids: readonly string[], cx: number, cy: number, n: number, radius: number, v = PROP): number => {
    const pool = have(ids); if (!pool.length) return 0; let placed = 0;
    for (let t = 0; t < n * 25 && placed < n; t += 1) {
      const k = v === PROP ? pickDiverseProp(pool, cx, cy) : K(choice(pool));
      const x = Math.round(cx + (rand() * 2 - 1) * radius) - Math.floor(k.w / 2), y = Math.round(cy + (rand() * 2 - 1) * radius * 0.7) - k.h + 1;
      if (!propFits(k, x, y)) continue;
      claim(k, x, y, v, false); placed += 1;
    }
    return placed;
  };
  // 광장 아닌 형태: 모이는 곳에 우물(또는 모닥불·좌판) 하나와 곁들이 하나 — 어귀 판석 위, 없으면 앵커 문 옆 빈 땅
  function gatherProps(): number {
    if (!gatherDoor || coastStreet) return 0; // 포구 길가는 일터(잔교)를 먼저 놓고 그 곁 물가에(아래)
    let n = 0;
    const spots = (k: Kit): [number, number][] => {
      const out: [number, number][] = [];
      // 문 줄(dx 0)은 마지막 — 우물이 앵커 문 바로 앞을 막지 않게(2026-10-25 VQA)
      for (let dy = 1; dy <= 4; dy += 1) for (const dx of [-3, 3, -4, 4, -2, 2, -5, 5, 0]) out.push([gatherDoor!.x + dx - Math.floor(k.w / 2), gatherDoor!.y + gather.s.width + dy - k.h]);
      return out;
    };
    const place = (ids: readonly string[]) => {
      const pool = have(ids); if (!pool.length) return false;
      const k = K(pool[0]!);
      for (const [x, y] of spots(k)) {
        if (fits(k, x, y, 0, (v) => v === PLAZAC) || (form === "scatter" && propFits(k, x, y))) { claim(k, x, y, PROP, true); n += 1; return true; }
      }
      return false;
    };
    // 코드 지형의 광장 없는 마을: 우물은 조수가 고른 모이는 곳 자리(비워 둔 둘레 두 칸 안)의 맨땅에 선다 — 판석 어귀가 없어 위의 «판석 위» 조건으로는
    // 우물이 한 번도 서지 않았다(은행 lay-base-village: 우물이 없어 조수가 stamp_object 로 두 번 더 세웠다). 곁들이 하나는 우물 곁 세 칸 안에.
    if (codePlan) {
      const around = (k: Kit, cx: number, cy: number, r: number): [number, number][] => {
        const out: [number, number, number][] = [];
        for (let dy = -r; dy <= r; dy += 1) for (let dx = -r; dx <= r; dx += 1) out.push([cx + dx - Math.floor(k.w / 2), cy + dy - k.h + 1, Math.abs(dx) + Math.abs(dy) * 1.2]);
        return out.sort((p, q) => p[2] - q[2] || p[1] - q[1] || p[0] - q[0]).map(([x, y]) => [x, y]);
      };
      const gl = lv[idx(codePlan.g.x, codePlan.g.y)]!;
      const sameTier = (k: Kit, x: number, y: number) => { for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) if (!inMap(x + i, y + j) || lv[idx(x + i, y + j)] !== gl) return false; return true; };
      const set = (ids: readonly string[], cx: number, cy: number, r: number): { x: number; y: number } | null => {
        const pool = have(ids); if (!pool.length) return null;
        const k = K(pool[0]!);
        for (const [x, y] of around(k, cx, cy, r)) if (sameTier(k, x, y) && propFits(k, x, y)) { claim(k, x, y, PROP, true); n += 1; return { x: x + Math.floor(k.w / 2), y: y + k.h - 1 }; }
        return null;
      };
      const well = set(spec.plazaCenter, codePlan.g.x, codePlan.g.y, 4);
      if (well) set([choice(spec.plazaRing)], well.x, well.y, 3);
      return n;
    }
    place(spec.plazaCenter);
    if (form !== "riverbank") place([choice(spec.plazaRing)]);
    return n;
  }
  // 광장 구성(게임마다): 가운데 기물 → 우물(가운데가 아니면 가장자리) → 둘레 꾸밈(둥글게 · 장터는 두 줄) → 등
  const dressPlaza = (look: PlazaLook): number => {
    let n = 0;
    const onPlaza = (v: number) => v === PLAZAC;
    const offStreet = (k: Kit, x: number, y: number): boolean => { for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) if (main.cells.has(idx(x + i, y + j)) || throughPlaza.has(idx(x + i, y + j))) return false; return true; };
    const sq = squareBox(W, squareCells), sqInner = new Set(squareRing(W, H, squareCells).inner);
    const cy = sq ? Math.round((sq.y0 + sq.y1) / 2) : Math.round(plazaCy);
    let centred = false;
    for (const id of have(look.center)) {
      const k = K(id); const x = plazaX - Math.floor(k.w / 2);
      // 가운데 기물은 원래 우물처럼 광장을 지나는 길 줄 위에도 선다 — 광장 판석이 모두 걷는 칸이라 길은 기물을 돌아 이어진다
      // 읍 광장(테 두른 네모)에서는 기물 네모가 통째로 테 안쪽에 든다 — 키 큰 나무(4×5)의 윗줄이 테 줄에 걸치면 길을 끊는다고 찍기가 거절해 가운데 기물이 빠졌다
      const inside = (y: number): boolean => { if (!sq) return true; for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) if (!sqInner.has(idx(x + i, y + j))) return false; return true; };
      for (const y of [cy - k.h + 2, cy - k.h + 1, cy - k.h + 3]) if (!centred && inside(y) && fits(k, x, y, 0, onPlaza)) { claim(k, x, y, PROP, true); n += 1; centred = true; }
      if (centred) break;
    }
    // 우물은 남긴다(이야기 도구가 우물을 찾는다): 가운데 기물이 섰으면 광장 가장자리 — 가운데에서 먼 판석 자리부터, 길 줄을 피해.
    // 판석 위에 자리가 없으면 광장 곁 빈 땅에, 그래도 없으면 길 줄 위 판석에라도 세운다. 가운데 기물이 못 섰으면 원래대로 가운데에.
    for (const id of have(spec.plazaCenter).slice(0, 1)) {
      const k = K(id); let done = false;
      const tryAt = (x: number, y: number, ok: () => boolean): boolean => { if (done || !ok()) return false; claim(k, x, y, PROP, true); n += 1; done = true; return true; };
      if (!centred) tryAt(plazaX - Math.floor(k.w / 2), cy - Math.floor(k.h / 2) + 1, () => fits(k, plazaX - Math.floor(k.w / 2), cy - Math.floor(k.h / 2) + 1, 0, onPlaza));
      const near: [number, number][] = [];
      for (let y = cy - pry - 3; y <= cy + pry + 2; y += 1) for (let x = plazaX - prx - 3; x <= plazaX + prx + 2; x += 1) near.push([x, y]);
      const far = (p: [number, number]) => Math.abs(p[0] + k.w / 2 - plazaX) + Math.abs(p[1] + k.h / 2 - cy) * 1.5;
      near.sort((p, q) => far(q) - far(p) || p[1] - q[1] || p[0] - q[0]);
      // 읍 광장(테 두른 네모)에 가운데 기물이 섰으면 우물은 광장 밖 곁 빈 땅에 선다 — 한 광장에 물 기물·기념물은 하나(beodeulSquareGuard), 테 줄에는 아무것도 안 선다
      const offSquare = !!sq && centred;
      if (!offSquare) for (const [x, y] of near) tryAt(x, y, () => fits(k, x, y, 0, onPlaza) && offStreet(k, x, y));
      near.reverse(); // 광장 곁 빈 땅은 광장에 가까운 자리부터
      for (const [x, y] of near) tryAt(x, y, () => propFits(k, x, y));
      if (!offSquare) for (const [x, y] of near) tryAt(x, y, () => fits(k, x, y, 0, onPlaza));
    }
    // 읍의 광장은 네 안쪽 모서리에 등 — 좌판 줄보다 먼저 세워 모서리를 차지한다(줄이 먼저 서면 등이 안으로 밀려 한쪽에 몰렸다)
    if (sq) for (const lamp of have(spec.plazaLamps).slice(0, 1)) {
      const k = K(lamp);
      // 발은 테 안쪽 돌 위(테 줄·광장을 지나는 길 줄에 서면 길을 끊는다) — 모서리에서 안으로 세 칸까지 찾는다
      for (const [sx, sy] of [[1, 1], [-1, 1], [1, -1], [-1, -1]] as const) {
        let done = false;
        for (let t = 1; t <= 3 && !done; t += 1) for (const u of [1, 2]) {
          const x = sx > 0 ? sq.x0 + t : sq.x1 - t, foot = sy > 0 ? sq.y0 + 1 + u : sq.y1 - u, c = idx(x, foot);
          if (done || !sqInner.has(c) || throughPlaza.has(c) || main.cells.has(c) || !fits(k, x, foot - k.h + 1, 0, onPlaza)) continue;
          claim(k, x, foot - k.h + 1, PROP, false); n += 1; done = true;
        }
      }
    }
    const ring = have(look.ring);
    // 둘레 기물의 발(아래 두 줄)은 판석 위·길 줄 밖에 — 좌판 차양 같은 막히지 않은 윗줄(사람 위에 그려지는 칸)은 광장 밖 빈 땅이나 길 줄 위로 걸쳐도 된다
    const rowBlocks = (k: Kit, j: number): boolean => {
      const r = k.def.rows[j]; if (!r) return false;
      for (let i = 0; i < k.w; i += 1) for (const t of [r.tiles?.[i] ?? -1, r.upperTiles?.[i] ?? -1]) {
        if (t >= 0) { const p = ts.passability?.[t]; if (p && (!p.up || !p.down || !p.left || !p.right)) return true; }
      }
      return false;
    };
    const standsAt = (k: Kit, x: number, y: number): boolean => {
      const topUnblocked = (j: number) => j < k.h - 1 && !rowBlocks(k, j);
      for (let j = 0; j < k.h; j += 1) {
        if (!inMap(x, y + j) || !inMap(x + k.w - 1, y + j)) return false;
        const unblk = topUnblocked(j);
        for (let i = 0; i < k.w; i += 1) {
          const c = idx(x + i, y + j), v = occ[c];
          if (unblk) {
            if (v !== PLAZAC && v !== FREE && v !== ROAD) return false;
            if ((!sq || sqInner.has(c)) && (main.cells.has(c) || throughPlaza.has(c))) return false;
          } else {
            if (v !== PLAZAC || main.cells.has(c) || throughPlaza.has(c) || (sq && !sqInner.has(c))) return false;
          }
        }
      }
      return fits(k, x, y, 0, (v) => v === PLAZAC || v === FREE || v === ROAD);
    };
    if (sq && look.rows && ring.length) {
      // 읍의 광장: 남쪽 안줄에 좌판을 한 줄로 세우고(가운데 들목은 비운다) 북쪽 안줄에는 낮은 기물 — 테 줄과 가운데는 사람이 다닌다
      const mx = Math.round((sq.x0 + sq.x1) / 2);
      for (const rowY of [sq.y1 - 1, sq.y0 + 1]) for (let x = sq.x0 + 1; x < sq.x1 && n < look.count + 4; ) {
        // 폭 2 이상 좌판·수레를 1×1 상자 폴백보다 먼저 보되, 덜 쓴 좌판부터 골라 색깔 차양 좌판이 다양하게 늘어서게 한다
        const ordered = [...ring].sort((a, b) => ((K(b).w >= 2 ? 1 : 0) - (K(a).w >= 2 ? 1 : 0)) || ((propUses.get(a) ?? 0) - (propUses.get(b) ?? 0)) || (rand() - 0.5));
        const k = ordered.map(K).find((kk) => Math.abs(x + (kk.w - 1) / 2 - mx) >= kk.w / 2 + 1.5 && x + kk.w <= sq.x1 && standsAt(kk, x, rowY - kk.h + 1));
        if (!k) { x += 1; continue; }
        claim(k, x, rowY - k.h + 1, PROP, false); n += 1; x += k.w + 1;
      }
    } else if (look.rows && ring.length) {
      // 장터 거리: 북쪽 줄·남쪽 줄에 좌판을 번갈아 — 가운데 줄은 사람이 다니는 길로 비운다
      for (const rowY of [cy - pry + 1, cy + pry]) for (let x = plazaX - prx; x <= plazaX + prx && n < look.count + 2; ) {
        const k = pickDiverseProp(ring, x, rowY); const y = rowY - k.h + 1;
        if (standsAt(k, x, y)) { claim(k, x, y, PROP, false); n += 1; x += k.w + 1; } else x += 1;
      }
    } else if (ring.length) {
      // 둘레: 가운데에서 타원 둘레만큼 떨어진 판석 자리를 각도 순으로 훑어, 서로 세 칸 넘게 띄워 놓는다
      const spots: { x: number; y: number; a: number; off: number }[] = [];
      for (const c of plazaCells) { const x = c % W, y = (c - x) / W; const r = Math.hypot((x - plazaX) / Math.max(1, prx - 1.2), (y - plazaCy) / Math.max(1, pry - 0.8)); if (r > 0.55) spots.push({ x, y, a: Math.atan2(y - plazaCy, x - plazaX), off: Math.abs(r - 1) }); }
      const phase = rand() * 6.28; const put: { x: number; y: number }[] = [];
      for (let t = 0; t < look.count; t += 1) {
        const want = phase + (t / look.count) * 6.28;
        const near = spots.map((sp) => ({ sp, d: Math.abs(Math.atan2(Math.sin(sp.a - want), Math.cos(sp.a - want))) + sp.off * 0.6 })).sort((p, q) => p.d - q.d).slice(0, 14);
        const cx = near[0]?.sp.x ?? plazaX, cy0 = near[0]?.sp.y ?? plazaCy;
        const k = pickDiverseProp(ring, cx, cy0);
        for (const { sp } of near) {
          const x = sp.x - Math.floor(k.w / 2), y = sp.y - k.h + 1;
          if (put.some((q) => Math.abs(q.x - sp.x) + Math.abs(q.y - sp.y) < 3) || !standsAt(k, x, y)) continue;
          claim(k, x, y, PROP, false); n += 1; put.push({ x: sp.x, y: sp.y }); break;
        }
      }
    }
    // 읍이 아닌 광장의 등은 예전처럼 양옆에(읍의 광장은 위에서 모서리에 세웠다)
    if (!sq && look.lamps) for (const lamp of have(spec.plazaLamps).slice(0, 1)) {
      const k = K(lamp);
      for (const sx of [-1, 1]) { const x = plazaX + sx * (prx + 1), y = cy - k.h + 1; if (fits(k, x, y)) { claim(k, x, y, PROP, false); n += 1; } }
    }
    return n;
  };
  // 광장: 가운데 우물·모닥불, 둘레 좌판·벤치, 가장자리 등
  // 구성을 고르지 않은 읍의 광장도 흩뿌리지 않는다 — 가운데 우물, 좌판은 줄로, 등은 모서리에
  const squareDress: PlazaLook | undefined = plazaLook ?? (squareCells.length ? { rx: prx, ry: pry, rect: true, wobble: 0, center: [], ring: spec.plazaRing, count: 6, rows: true, lamps: true } : undefined);
  let plazaProps = form !== "plaza" ? gatherProps() : squareDress ? dressPlaza(squareDress) : (() => {
    let n = 0;
    const center = have(spec.plazaCenter);
    if (center.length) { const k = K(center[0]!); const x = plazaX - Math.floor(k.w / 2), y = Math.round(plazaCy) - Math.floor(k.h / 2) + 1;
      if (fits(k, x, y, 0, (v) => v === PLAZAC)) { claim(k, x, y, PROP, true); n += 1; } }
    const ring = have(spec.plazaRing);
    for (let t = 0; t < 60 && n < 6 && ring.length; t += 1) {
      const a = rand() * 6.28; const k = K(choice(ring));
      const x = Math.round(plazaX + Math.cos(a) * (prx - 1.5)) - Math.floor(k.w / 2), y = Math.round(plazaCy + Math.sin(a) * (pry - 1)) - k.h + 1;
      // 광장 칸 위에만, 큰길 줄(통행)은 비운다
      if (!fits(k, x, y, 0, (v) => v === PLAZAC)) continue;
      let onMain = false; for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) if (main.cells.has(idx(x + i, y + j)) || throughPlaza.has(idx(x + i, y + j))) onMain = true;
      if (onMain) continue;
      claim(k, x, y, PROP, false); n += 1;
    }
    for (const lamp of have(spec.plazaLamps).slice(0, 1)) {
      const k = K(lamp);
      for (const sx of [-1, 1]) { const x = plazaX + sx * (prx + 1), y = Math.round(plazaCy) - k.h + 1;
        if (fits(k, x, y)) { claim(k, x, y, PROP, false); n += 1; } }
    }
    return n;
  })();
  // 일터 — 테마마다 자리
  let workAt: { x: number; y: number; name: string } | null = null;
  let workDoor: { x: number; y: number } | null = null; // 일터 건물 문 앞 칸(건물이 섰을 때) — 종류의 일터 장면이 그 곁에 선다
  let coastWork: string[] = []; // 포구 길가 마을의 일하는 물가(잔교·작은 부두·그물 말림터)
  if (codePlan) {
    const sp = codePlan.spots.find((s0) => s0.role === "work");
    const built = !!sp && claimCodeSpot(sp);
    if (built) { anchors.push(sp!.k.id); workDoor = { ...sp!.front }; }
    const wp = built ? { x: sp!.front.x + 3, y: sp!.front.y + 1 } : codePlan.layout.work ?? null;
    if (wp) {
      workAt = { x: wp.x, y: wp.y, name: theme === "desert" ? "대상 마당" : theme === "snow" ? "얼음낚시터" : theme === "swamp" ? "고기 말림터" : theme === "coast" ? "그물 말림터" : built ? "헛간 마당" : "타작마당" };
      if (!villageKind) cluster(spec.work, wp.x, wp.y, 4, 4); // 종류가 있으면 일터 곁은 그 종류의 장면이 채운다
    }
    // 코드 지형 포구: 바다로 곧게 뻗는 잔교 하나(낚시 포구 잔교 몸통+머리 키트) — 일터·모이는 곳에 가까운 남향 물가에서, 뭍 끝을 길망에 잇는다.
    // 없으면 포구로 읽히지 않았다(ab14 포구 어촌 두 판 「잔교·부두가 없다」).
    // 포구의 돌 둑(beodeulQuay.ts): 잔교가 설 물가(없으면 일터·모이는 곳에 가장 가까운 남향 물가)를 곧게 펴(두 줄까지 메운다 — 물을 새로 파지 않는다)
    // 세 줄 깊이 판석 띠로 깔고 길망에 잇는다. 잔교는 이 둑에서 뻗고 어구는 둑 뒷줄에 선다. 물 칸의 그림·물가 테·물 위 기물은 그대로다.
    const layQuay = (nears: readonly { x: number; y: number }[], pier: (x: number, y: number) => number): void => {
      // 기준 자리(잔교 자리 · 모이는 곳 · 건물 문 앞)마다 둑을 계획해 보고 앞줄이 가장 긴 것으로 낸다(같으면 앞선 기준). 기준 하나의 가장 가까운 물가만 보면 그 물가가 굽은 만 끝일 때
      // 일곱 칸 남짓한 짧은 둑이 났다(2026-11-15 명세 은행 jrpg-w2 갈대항구: 마당 배치로 일터가 만 서쪽 끝으로 가자 둑이 17칸에서 10칸).
      // 잔교는 둑에서 뻗는다 — 첫 기준(잔교 자리)의 둑에 잔교가 설 수 있으면(pier: 2 키트 잔교 · 1 널판 잔교 · 0 못 선다) 그만큼 설 수 있는 둑만 견준다.
      let q: ReturnType<typeof planQuay> = null, need = -1;
      for (const near of nears) {
        const p = planQuay({ W, H, near, sea: (c) => occ[c] === WATERC && codeT!.water[c] === 3, land: (c) => (occ[c] === FREE || occ[c] === ROAD) && !rampCells.has(c), level: (c) => lv[c]! });
        if (!p) { if (need < 0) need = 0; continue; }
        let can = 0; for (let x = p.front.x0; x < p.front.x1; x += 1) can = Math.max(can, pier(x, p.front.y));
        if (need < 0) need = can;
        if (can >= need && (!q || p.front.x1 - p.front.x0 > q.front.x1 - q.front.x0)) q = p;
      }
      if (!q) return;
      const was = occ.slice();
      // 둑 뒤 빈 땅에서 길망까지 — 둑 칸을 잡기 전에 잇는다(잡은 뒤에는 둑이 길로 보여 바로 «닿았다» 가 된다). 둑에 이미 길이 닿아 있으면 그대로.
      if (!q.cells.some((c) => occ[c] === ROAD) && !q.links.some((p) => linkToRoad(p.x, p.y))) return;
      for (let c = 0; c < W * H; c += 1) if (occ[c] === ROAD && was[c] !== ROAD) keepRoad.add(c);
      for (const c of [...q.cells, ...q.fill]) { if (occ[c] === ROAD || (c >= W && occ[c - W] === ROAD)) quayWalk.add(c); occ[c] = PLAZAC; quaySet.add(c); }
    };
    if (theme === "coast") {
      const stem = kitIndex.get("bd-pick-fishing-port-jetty-stem"), head = kitIndex.get("bd-pick-fishing-port-jetty-head");
      const sea = (x: number, y: number) => inMap(x, y) && codeT!.water[idx(x, y)] === 3 && occ[idx(x, y)] === WATERC;
      const near = workAt ?? codePlan.g;
      // 잔교의 뭍 끝: 빈 땅·길, 둑이 있으면 둑 위가 먼저다
      const pierTop = (x: number, y: number) => { const c = idx(x, y), v = occ[c]; return v === FREE || v === ROAD || quaySet.has(c); };
      const onQuay = (x: number, y: number) => (quaySet.has(idx(x, y)) && quaySet.has(idx(x + 1, y)) ? 1000 : 0);
      let best: { x: number; y: number; len: number; d: number } | null = null;
      if (stem && head) for (let x = 5; x < W - 6; x += 1) for (let y = 2; y < H - 6; y += 1) {
        if (!pierTop(x, y) || !pierTop(x + 1, y) || !sea(x, y + 1) || !sea(x + 1, y + 1)) continue;
        let len = 0; while (len < stem.h && sea(x, y + 1 + len) && sea(x + 1, y + 1 + len)) len += 1;
        if (len < 5) continue;
        const hy = y + len; let headOk = hy + head.h < H;
        for (let j = 0; j < head.h && headOk; j += 1) for (let i = 0; i < head.w; i += 1) if (!sea(x - 4 + i, hy + j)) { headOk = false; break; }
        if (!headOk) continue;
        const d = Math.hypot(x - near.x, y - near.y) - onQuay(x, y); if (!best || d < best.d) best = { x, y, len, d };
      }
      // 둑은 잔교가 설 자리에 — 잔교 자리를 먼저 찾고, 그 물가에 둑을 낸 뒤 둑 위에서 잔교 자리를 다시 찾는다
      if (ground.quay && "mat" in spec.plaza && !quaySet.size) {
        // 둑 앞줄 (x, y) 에서 잔교가 뻗을 수 있는가 — 아래 두 잔교 찾기와 같은 물 조건(둑이 메울 칸 아래는 이미 바다다)
        const pierAt = (x: number, y: number): number => {
          let len = 0; while (len < 10 && sea(x, y + 1 + len) && sea(x + 1, y + 1 + len)) len += 1;
          if (stem && head && len >= 5 && x >= 5 && x < W - 6) { const hy = y + Math.min(len, stem.h); let headOk = hy + head.h < H;
            for (let j = 0; j < head.h && headOk; j += 1) for (let i = 0; i < head.w; i += 1) if (!sea(x - 4 + i, hy + j)) { headOk = false; break; }
            if (headOk) return 2; }
          let short = 0; while (short < 6 && sea(x, y + 1 + short) && sea(x + 1, y + 1 + short) && sea(x - 1, y + 1 + short) && sea(x + 2, y + 1 + short)) short += 1;
          return short >= 3 && sea(x, y + 1 + short) && sea(x + 1, y + 1 + short) ? 1 : 0;
        };
        layQuay([best ? { x: best.x, y: best.y } : near, codePlan.g, ...codePlan.spots.map((sp) => sp.front)], pierAt);
        if (quaySet.size) { best = null;
          if (stem && head) for (let x = 5; x < W - 6; x += 1) for (let y = 2; y < H - 6; y += 1) {
            if (!pierTop(x, y) || !pierTop(x + 1, y) || !sea(x, y + 1) || !sea(x + 1, y + 1)) continue;
            let len = 0; while (len < stem.h && sea(x, y + 1 + len) && sea(x + 1, y + 1 + len)) len += 1;
            if (len < 5) continue;
            const hy = y + len; let headOk = hy + head.h < H;
            for (let j = 0; j < head.h && headOk; j += 1) for (let i = 0; i < head.w; i += 1) if (!sea(x - 4 + i, hy + j)) { headOk = false; break; }
            if (!headOk) continue;
            const d = Math.hypot(x - near.x, y - near.y) - onQuay(x, y); if (!best || d < best.d) best = { x, y, len, d };
          } }
      }
      if (best && stem && head && linkToRoad(best.x, best.y, false)) {
        const { x: jx, y: jy, len } = best;
        stamps.push({ kit: stem.id, x: jx, y: jy, record: false });
        for (let j = 1; j <= Math.max(len, stem.h - 1); j += 1) { set(jx, jy + j, KEEP); set(jx + 1, jy + j, KEEP); }
        const hy = jy + len; stamps.push({ kit: head.id, x: jx - 4, y: hy, record: false });
        for (let j = 0; j < head.h; j += 1) for (let i = 0; i < head.w; i += 1) set(jx - 4 + i, hy + j, KEEP);
        linkToRoad(jx, jy);
        coastWork.push(`잔교(${jx},${jy})`);
      } else if (stem) {
        // 얕은 바다(평지 포구)는 키트 잔교(몸통 10줄+머리 4줄)가 안 들어간다 — 널판 칸을 직접 깐 폭 2 짧은 잔교(3~6칸)로(ab16 포구 「잔교·부두가 없다」)
        const pcs: { x: number; y: number; len: number; d: number }[] = [];
        for (let x = 4; x < W - 5; x += 1) for (let y = 2; y < H - 4; y += 1) {
          if (!pierTop(x, y) || !pierTop(x + 1, y)) continue;
          let len = 0; while (len < 6 && sea(x, y + 1 + len) && sea(x + 1, y + 1 + len) && sea(x - 1, y + 1 + len) && sea(x + 2, y + 1 + len)) len += 1;
          if (len < 3 || !sea(x, y + 1 + len) || !sea(x + 1, y + 1 + len)) continue; // 끝 너머도 물(뭍에 닿는 다리가 아니다)
          pcs.push({ x, y, len, d: Math.hypot(x - near.x, y - near.y) - onQuay(x, y) });
        }
        pcs.sort((a, b) => a.d - b.d);
        const pb = pcs.slice(0, 40).find((p) => linkToRoad(p.x, p.y, false)) ?? null;
        if (pb) {
          for (let j = 1; j <= pb.len; j += 1) for (const i of [0, 1]) { const c = idx(pb.x + i, pb.y + j); occ[c] = KEEP; pierStones.push(c); }
          const post = kitIndex.get("bd-pick-fishing-port-jetty-post");
          if (post) for (const px of [pb.x - 1, pb.x + 2]) { const py = pb.y + pb.len - post.h + 1; if (sea(px, py + post.h - 1)) { stamps.push({ kit: post.id, x: px, y: py, record: false }); onWater.add(idx(px, py + post.h - 1)); } }
          linkToRoad(pb.x, pb.y);
          coastWork.push(`널판 잔교(${pb.x},${pb.y}) ${pb.len}칸`);
        }
      }
    }
    // 어촌 물가(2026-10-30 씬 벤치 「강가 마을」 「어촌 요청인데 부두·그물·오두막 없이 강 낀 들판」, ab15 포구 「잔교·배·건조대·어구」가 이긴 쪽):
    // 모이는 곳·일터에 가까운 물가(물에서 두 칸 안, 같은 단) 몇 자리에 그물 말림대·통발·엎어 둔 배·생선 상자, 물에는 매어 둔 나룻배.
    if (theme === "coast" || (options.fishing && theme === "river")) {
      const wet = (c: number) => occ[c] === WATERC && (codeT!.water[c] === 1 || codeT!.water[c] === 3);
      const near = workAt ?? codePlan.g;
      const cand: { c: number; d: number }[] = [];
      for (let c = 0; c < W * H; c += 1) {
        if (occ[c] !== FREE) continue; const x = c % W, y = (c - x) / W; let ok = false;
        for (let dy = -2; dy <= 2 && !ok; dy += 1) for (let dx = -2; dx <= 2; dx += 1) { if (!inMap(x + dx, y + dy)) continue; const n = idx(x + dx, y + dy); if (wet(n) && lv[n] === lv[c]) { ok = true; break; } }
        if (ok) cand.push({ c, d: Math.hypot(x - near.x, (y - near.y) * 1.2) });
      }
      cand.sort((a, b) => a.d - b.d);
      const FISH = [...pick("fishing-port", "drying-rack-a drying-rack-b lobster-pots upturned-boat"), "bd-prop-net_rack", "bd-prop-fish_crates", "bd-prop-fish_barrel", "bd-prop-mooring_bollard"];
      const boat = kitIndex.get("bd-pick-swamp-stilt-rowboat");
      const picked: number[] = []; let boats = 0;
      // 둑이 있으면 어구는 둑 뒷줄에 먼저 선다(앞줄은 걷는 줄 — 잔교 앞 두 열과 그 옆은 비운다). 발(아랫줄)은 둑 위, 윗줄은 둑 뒤 빈 땅에 걸쳐도 된다.
      if (quaySet.size) {
        const back = (c: number) => quaySet.has(c) && !quayWalk.has(c) && occ[c] === PLAZAC && !quaySet.has(c - W) && quaySet.has(c + W) && occ[c + W] === PLAZAC;
        const pierCol = (x: number) => [...quaySet].some((c) => c % W >= x - 1 && c % W <= x + 1 && c + W < W * H && occ[c + W] === KEEP);
        const ks = have(FISH).map(K);
        for (const c of [...quaySet].filter(back).sort((a, b) => (a % W) - (b % W))) {
          if (picked.length >= 4 || !ks.length) break;
          const x = c % W, y = (c - x) / W;
          if (picked.some((p) => Math.abs((p % W) - x) < 3)) continue;
          const k = ks[lookHash(`quay|${seed}|${x}`) % ks.length]!;
          let ok = fits(k, x, y - k.h + 1, 0, (v) => v === PLAZAC || v === FREE);
          for (let i = 0; i < k.w && ok; i += 1) if (!back(c + i) || pierCol(x + i)) ok = false;
          if (!ok) continue;
          claim(k, x, y - k.h + 1, PROP, false); picked.push(c);
        }
        // 앞줄(물에 닿는 줄)에는 네 칸마다 계선주·통·밧줄 — 잔교 앞 두 열과 그 옆은 비운다. 가운데 줄은 걷는 줄로 남는다.
        const edge = have(["bd-prop-mooring_bollard", "bd-prop-fish_barrel", "bd-obj-rope-coil", "bd-prop-mooring_bollard", "bd-prop-crate_fish", "bd-obj-capstan"]).map(K).filter((k) => k.w === 1 && k.h === 1);
        const frontRow = [...quaySet].filter((c) => occ[c] === PLAZAC && c + W < W * H && occ[c + W] === WATERC && quaySet.has(c - W)).sort((a, b) => (a % W) - (b % W));
        let lastX = -9;
        if (edge.length) for (const c of frontRow) {
          const x = c % W, y = (c - x) / W;
          if (x - lastX < 4 || pierCol(x) || quayWalk.has(c) || lookHash(`quayedge|${seed}|${x}`) % 3 === 0) continue;
          const k = edge[lookHash(`quayedgekit|${seed}|${x}`) % edge.length]!;
          if (fits(k, x, y, 0, (v) => v === PLAZAC)) { claim(k, x, y, PROP, false); lastX = x; }
        }
      }
      for (const { c } of cand) {
        if (picked.length >= 6) break;
        const x = c % W, y = (c - x) / W;
        if (picked.some((p) => Math.max(Math.abs(p % W - x), Math.abs(Math.floor(p / W) - y)) < 4)) continue;
        if (!cluster(FISH, x, y, 1, 0.6)) continue;
        picked.push(c);
        if (boat && boats < 3) {
          let done = false;
          for (let dy = -3; dy <= 3 && !done; dy += 1) for (let dx = -3; dx <= 3; dx += 1) {
            const bx = x + dx, by = y + dy; if (!inMap(bx, by) || !inMap(bx + 1, by)) continue; const a = idx(bx, by), b = idx(bx + 1, by);
            if (!wet(a) || !wet(b) || onWater.has(a) || onWater.has(b)) continue;
            // 배는 물가에 붙여 맨다(물 한가운데 떠 있지 않게) — 배 칸 하나는 뭍과 맞닿는다
            if (![a, b].some((w) => { const wx = w % W, wy = (w - wx) / W; return [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([ex, ey]) => inMap(wx + ex!, wy + ey!) && !wet(idx(wx + ex!, wy + ey!)) && occ[idx(wx + ex!, wy + ey!)] !== KEEP); })) continue;
            stamps.push({ kit: boat.id, x: bx, y: by, record: false }); onWater.add(a); onWater.add(b); boats += 1; done = true; break;
          }
        }
      }
      if (picked.length) coastWork.push(`어촌 물가 ${picked.length}곳·배 ${boats}척`);
    }
  } else if (riverX >= 0) {
    // 나루를 먼저 낸다 — 물가 띠 마을의 방앗간은 서쪽 둑에 서고 나루 건너편 들길로 문 앞 길을 잇는다
    // 물가 띠 마을의 나루(2026-10-11 「나룻배로 건너다니는」): 들길 줄 가까이에서 둑길 → 강 동쪽 둑까지 나루 길, 강물에 나룻배,
    // 둑에 계류 말뚝. 건너편 서쪽 둑에도 나루와 맵 서쪽 끝까지 들길. 나루 길 끝(물가)은 막다른 길로 깎지 않는다.
    if (form === "riverbank" && entryLane) {
      const boat = kitIndex.get("bd-pick-swamp-stilt-rowboat"), post = kitIndex.get("bd-prop-mooring_bollard");
      const ly = yAt(entryLane, W - 1) ?? yMainBase;
      const rowWater = (y: number) => { let a = -1, b = -1; for (let x = 0; x < W; x += 1) if (at(x, y) === WATERC) { if (a < 0) a = x; b = x; } return [a, b] as const; };
      const mainLeft = (y: number) => { for (let x = 0; x < W; x += 1) if (main.cells.has(idx(x, y))) return x; return -1; };
      // 방앗간 널다리(바퀴 바로 아래, 대략 wy0+6 줄)와 10줄 이상 떨어진 줄을 먼저 — 건널목 둘이 붙으면 나루가 쓸모없어 보인다
      const millRow = Math.max(4, Math.round(yMainBase * 0.45)) + 6;
      const dys = [0, 3, -3, 6, -6, 9, -9, 12].sort((a, b) => (Math.abs(ly + a - millRow) >= 10 ? 0 : 1) - (Math.abs(ly + b - millRow) >= 10 ? 0 : 1) || Math.abs(a) - Math.abs(b));
      for (const dy of dys) {
        const fy = ly + dy; if (fy < 3 || fy > H - 4) continue;
        const [wW, wE] = rowWater(fy); const ml = mainLeft(fy); if (wW < 0 || ml < 0) continue;
        const east: number[] = []; for (let x = wE + 1; x < ml; x += 1) east.push(idx(x, fy));
        const west: number[] = []; for (let x = 0; x < wW; x += 1) west.push(idx(x, fy));
        if (!east.length || ![...east, ...west].every((c) => occ[c] === FREE)) continue;
        if (!flatCells([...east, idx(ml, fy)]) || !flatCells(west) || !offRim([...east, ...west])) continue; // 나루 길은 한 단(경사로 없이 닿는다)·절벽 끝 위 아님
        for (const c of [...east, ...west]) occ[c] = ROAD;
        keepRoad.add(idx(wE + 1, fy)); if (wW > 0) keepRoad.add(idx(wW - 1, fy));
        // 나룻배는 동쪽 나루에 붙여 맨다(강 한가운데 떠 있으면 길이 둑에서 끊긴 것처럼 보였다 — 2026-10-25 VQA)
        if (boat && at(wE - 1, fy) === WATERC && at(wE, fy) === WATERC) { stamps.push({ kit: boat.id, x: wE - 1, y: fy, record: false }); onWater.add(idx(wE, fy)); onWater.add(idx(wE - 1, fy)); }
        if (post) for (const [px, py] of [[wE + 1, fy - 1], [wW - 1, fy - 1]] as const) if (px >= 0 && fits(post, px, py - post.h + 1)) claim(post, px, py - post.h + 1, PROP, false);
        ferry = { x: wE + 1, y: fy };
        break;
      }
      if (!ferry) warnings.push("물가 띠 마을에 나루 자리를 찾지 못했다(둑길과 강 사이가 막힘).");
    }
    // 방앗간: 북쪽 강둑. 물레방아 그림은 바퀴 왼쪽 위에 굴대 들보가 왼쪽으로 뻗는다 — 원본(강가 방앗간 변형)처럼 들보가 왼쪽 뭍의
    // 방앗간 벽에 닿아야 한다(2026-10-11 사용자 「옆에 짝이 맞는 건물이 필요」). 그래서 바퀴는 강 **서쪽** 둑에 걸치고
    // (밑 줄: 왼쪽 한 칸 뭍, 오른쪽 둘 강물 — 놓기 규칙 kitPlacementRules), 방앗간 h109 를 바퀴 바로 왼쪽에 붙여 앉힌다.
    // 방앗간 문 앞 길이 길망에 닿지 않으면 바퀴도 놓지 않는다(들보가 허공을 가리키는 물레방아는 두지 않는다).
    const wy = Math.max(4, Math.round(yMainBase * 0.45));
    const firstWater = (y: number) => { for (let x = 0; x < W; x += 1) if (at(x, y) === WATERC) return x; return -1; };
    const wheel = kitIndex.get("bd-pick-riverside-mill-waterwheel");
    const mill = kitIndex.get("bd-house-h109_0") ?? kitIndex.get("bd-house-h109_1");
    if (wheel && mill) for (const dy of [0, 2, -2, 4, -4, 6, -6, 8]) {
      const y = wy + dy, wx = firstWater(y + wheel.h - 1) - 1;
      if (y < 1 || wx < mill.w + 1 || y + wheel.h >= H) continue;
      let ok = true;
      for (let j = 0; j < wheel.h && ok; j += 1) for (let i = 0; i < wheel.w; i += 1) { const v = at(wx + i, y + j); if (v !== FREE && v !== WATERC) { ok = false; break; } }
      const bottom = [0, 1, 2].map((i) => at(wx + i, y + wheel.h - 1));
      if (!ok || bottom[0] !== FREE || !bottom.includes(WATERC)) continue;
      if (!flatOn(wheel, wx, y)) continue;
      // 방앗간 오른쪽 벽이 바퀴 왼쪽 열에 붙고, 밑줄은 물 위 줄(바퀴 셋째 줄) — 들보(바퀴 첫 줄)가 벽 아래쪽에 닿는다
      const mx = wx - mill.w, my = y + 2 - mill.h + 1, d = mill.door;
      if (!d || my < 0 || !fits(mill, mx, my)) continue;
      const front = { x: mx + d.dx, y: my + d.dy + 1 };
      if (at(front.x, front.y) !== FREE || !linkToRoad(front.x, front.y, false)) continue;
      claimKeepingWater(wheel, wx, y, PROP);
      claim(mill, mx, my, BLD, true); anchors.push(mill.id);
      doorFronts.push({ ...front, kit: mill.id }); linkToRoad(front.x, front.y);
      workAt = { x: Math.max(1, mx - 3), y: front.y + 1, name: "방앗간" };
      // 물가 띠 마을은 서쪽 둑이 나루로만 이어진다 — 원본 방앗간처럼 바퀴 곁에 널다리(5×4)를 놓아 걸어서 건너게 한다
      if (form === "riverbank") {
        const plank = kitIndex.get("bd-pick-riverside-mill-plank-footbridge");
        // 나루와 멀리(두 건널목이 붙어 있으면 나루가 쓸모없어 보인다) — 바퀴 위·아래 후보 중 나루 줄에서 먼 것부터
        const cands = [y - 4, y - 5, y - 3, y - 6, y + wheel.h + 1, y + wheel.h + 2, y + wheel.h + 3, y + wheel.h + 5];
        if (ferry) { const fy = ferry.y; cands.sort((a, b) => Math.abs(b + 1 - fy) - Math.abs(a + 1 - fy)); }
        for (const by of cands) {
          if (!plank || by < 1 || by + 3 >= H) continue;
          const bx = firstWater(by + 1); if (bx < 1) continue;
          // 강 4칸이 곧은 줄(by−1 ~ by+4)이고 그 동쪽 한 칸은 빈 뭍 — 그 칸까지 물로 넓혀 다리 폭(5)과 맞춘다
          let ok = true;
          for (let j = -1; j < 5 && ok; j += 1) for (let i = 0; i < 5; i += 1) {
            const v = at(bx + i, by + j), wantWater = i < 4;
            if (wantWater ? v !== WATERC : v !== FREE) { ok = false; break; }
          }
          if (!ok || at(bx - 1, by + 1) !== FREE || at(bx - 1, by + 2) !== FREE || at(bx + 5, by + 1) !== FREE) continue;
          if (!linkToRoad(bx - 1, by + 1, false) || !linkToRoad(bx + 5, by + 1, false)) continue;
          widenForBridge(bx, by);
          linkToRoad(bx - 1, by + 1); linkToRoad(bx + 5, by + 1);
          keepRoad.add(idx(bx - 1, by + 1)); keepRoad.add(idx(bx + 5, by + 1));
          millBridge = { x: bx, y: by, kit: plank.id };
          break;
        }
        if (!millBridge) warnings.push("방앗간 널다리 자리를 찾지 못했다 — 방앗간은 나루로만 건너간다.");
      }
      break;
    }
    if (!workAt && mill) {
      // 서쪽 둑에 자리가 없으면 물레방아 없이 동쪽 둑 방앗간만
      for (const dy of [0, 3, -3, 6]) { const y = wy + dy - mill.h + 3, x = firstWater(wy + dy) + 6;
        if (x < 0 || !fits(mill, x, y) || !mill.door) continue;
        const front = { x: x + mill.door.dx, y: y + mill.door.dy + 1 };
        if (at(front.x, front.y) !== FREE || !linkToRoad(front.x, front.y, false)) continue;
        claim(mill, x, y, BLD, true); anchors.push(mill.id); doorFronts.push({ ...front, kit: mill.id }); linkToRoad(front.x, front.y);
        workAt = { x: x + 2, y: y + mill.h + 1, name: "방앗간" }; break; }
    }
    if (workAt) cluster(spec.work, workAt.x, workAt.y, 4, 4);
  } else if (coastStreet) {
    // 포구 길가 마을: 큰길을 따라 띄엄띄엄 일하는 물가 — 만에는 잔교·작은 부두(배를 대고 말뚝), 모래톱에는 그물 말림터(시렁·그물대·엎은 배·통발).
    const shoreAt = (x: number) => shoreY[Math.max(0, Math.min(W - 1, x))]!;
    const roadBottom = (x: number) => { const y = yAt(main, x); return y === null ? -1 : y + main.width - 1; };
    const stem = kitIndex.get("bd-pick-fishing-port-jetty-stem"), head = kitIndex.get("bd-pick-fishing-port-jetty-head");
    const small = kitIndex.get("bd-pick-fishing-port-jetty-west"), market = kitIndex.get("bd-pick-fishing-port-fish-market");
    const boatK = kitIndex.get("bd-pick-coast-cliff-road-rowboat"), post = kitIndex.get("bd-prop-mooring_bollard");
    const netKits = have(["bd-pick-fishing-port-drying-rack-b", "bd-prop-net_rack", "bd-pick-fishing-port-drying-rack-a", "bd-pick-fishing-port-upturned-boat", "bd-pick-fishing-port-lobster-pots", "bd-prop-fish_crates"]);
    const keepRect = (x: number, y: number, w: number, h: number) => { for (let j = 0; j < h; j += 1) for (let i = 0; i < w; i += 1) if (inMap(x + i, y + j)) set(x + i, y + j, KEEP); };
    /** 부두 몸통(kit)을 x 열 물가에서 바다로 — 몸통 그림이 덮는 줄을 모두 다리 자리(KEEP)로. 길 바로 아래 줄에서 시작한다. */
    const jetty = (k: Kit, x: number): { y: number; len: number } | null => {
      const y0 = roadBottom(x) + 1; if (y0 <= 0) return null;
      for (let i = 0; i < k.w; i += 1) { if (roadBottom(x + i) + 1 !== y0) return null; for (let y = y0; y < shoreAt(x + i); y += 1) if (at(x + i, y) !== FREE) return null; }
      if (y0 + k.h > H - 1) return null;
      let wet = 0; for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) if (at(x + i, y0 + j) === WATERC) wet += 1;
      if (wet < k.w * k.h * 0.62) return null; // 놓기 규칙: 몸통 60% 이상 물
      stamps.push({ kit: k.id, x, y: y0, record: false }); keepRect(x, y0, k.w, k.h);
      return { y: y0, len: k.h };
    };
    const moor = (x: number, y: number) => { // 부두 곁 물에 거룻배 한 척(둘레 1칸도 물)
      if (!boatK) return;
      for (const bx of [x + 2, x - boatK.w - 1]) {
        let ok = true; for (let j = -1; j <= boatK.h && ok; j += 1) for (let i = -1; i <= boatK.w; i += 1) { const v = at(bx + i, y + j); if (v !== WATERC || onWater.has(idx(bx + i, y + j))) { ok = false; break; } }
        if (!ok) continue; stamps.push({ kit: boatK.id, x: bx, y, record: false }); for (let i = 0; i < boatK.w; i += 1) onWater.add(idx(bx + i, y)); return;
      }
    };
    const used: string[] = [];
    for (const sp of coastSpots) {
      if (sp.kind === "pier" && stem && head) {
        let j: { y: number; len: number } | null = null;
        for (const d of [0, 1, -1, 2, -2, 3, -3]) { j = jetty(stem, sp.x + d); if (j) { sp.x += d; break; } }
        if (j) {
          const hy = j.y + j.len - 2; if (hy + head.h < H) { stamps.push({ kit: head.id, x: sp.x - 4, y: hy, record: false }); keepRect(sp.x - 4, hy, head.w, head.h); }
          moor(sp.x, j.y + 4); used.push("잔교");
          // 생선 시장: 잔교 곁, 큰길 바로 아래 물가에 걸쳐(밑 줄에 물)
          const clearOf = (mx: number) => coastSpots.every((o) => o === sp || o.x < mx - 2 || o.x > mx + market!.w + 1); // 다른 부두·말림터 자리를 덮지 않게
          if (market) for (const mx of [sp.x + 3, sp.x - market.w - 1, sp.x + 5, sp.x - market.w - 3].filter(clearOf)) {
            let y = 0; for (let i = 0; i < market.w; i += 1) y = Math.max(y, roadBottom(mx + i) + 1); if (y <= 0) continue;
            const wetBottom = Array.from({ length: market.w }, (_, i) => at(mx + i, y + market.h - 1)).includes(WATERC);
            if (wetBottom && !feetOnWater(market, mx, y) && fits(market, mx, y, 0, (v) => v === FREE || v === WATERC)) { claimKeepingWater(market, mx, y, BLD); anchors.push(market.id); break; }
          }
        }
      } else if (sp.kind === "dock" && small) {
        // 작은 부두 그림(jetty-west)은 맨 윗줄 뒤가 물빛이라 물가 길 아래 풀 위에서 검은 네모로 보였다(2026-10-22 독립 검수) —
        // 길에서 바로 뻗어도 깨끗한 잔교 몸통(stem)을 쓴다. 몸통이 안 맞는 자리에서만 작은 부두
        const j = (stem ? jetty(stem, sp.x) : null) ?? jetty(small, sp.x);
        if (j) { moor(sp.x, j.y + 3 + ri(0, 3)); used.push("작은 부두");
          if (post) for (const px of [sp.x + 1, sp.x - 1]) { const py = j.y; if (fits(post, px, py)) { claim(post, px, py, PROP, false); break; } } }
      } else if (sp.kind === "nets" && netKits.length) {
        // 말림터: 큰길과 물가 사이 모래톱에 시렁·그물대·엎은 배를 한 줄로(밑줄이 물가 바로 위)
        let n = 0;
        for (let x = sp.x - 6; x <= sp.x + 6 && n < 5;) {
          const k = K(netKits[(n + ri(0, 1)) % netKits.length]!);
          let yb = H; for (let i = 0; i < k.w; i += 1) yb = Math.min(yb, shoreAt(x + i) - 1);
          const y = yb - k.h + 1;
          if (y > roadBottom(x) && y > roadBottom(x + k.w - 1) && propFits(k, x, y)) { claim(k, x, y, PROP, false); n += 1; x += k.w + ri(0, 1); } else x += 1;
        }
        if (n) used.push("그물 말림터");
        if (!workAt && n) workAt = { x: sp.x, y: shoreAt(sp.x) - 1, name: "그물 말림터" };
      }
    }
    if (!workAt) workAt = { x: coastSpots[0]?.x ?? 8, y: shoreAt(coastSpots[0]?.x ?? 8) - 1, name: "물가 일터" };
    coastWork = used;
    // 모이는 곳 = 잔교 머리 물가: 판석 어귀 대신 잔교 곁 물가에 생선 상자·통·닻 같은 물가 소품 두셋
    const pier = coastSpots.find((sp) => sp.kind === "pier");
    if (pier) plazaProps += cluster(spec.plazaRing, pier.x + 1, shoreAt(pier.x) - 1, 3, 5);
    const lh = kitIndex.get("bd-pick-fishing-port-lighthouse");
    if (lh) { const x = W - lh.w - 2; const y = Math.min(...shoreY.slice(x, x + lh.w)) - lh.h - 1; if (fits(lh, x, y)) { claim(lh, x, y, BLD, true); anchors.push(lh.id);
      const d = lh.door; if (d) { const fx = x + d.dx, fy = y + d.dy + 1; doorFronts.push({ x: fx, y: fy, kit: lh.id }); linkToRoad(fx, fy); } } }
  } else if (theme === "coast") {
    // 포구: 물가 길 아래 해안에 생선 시장·잔교, 동쪽 곶에 등대, 바다에 배
    const px = Math.round(W * 0.5);
    const market = kitIndex.get("bd-pick-fishing-port-fish-market");
    // 생선 시장: 물가 길 바로 아래, 물가에 걸쳐 앉는다(포구 변형과 같다 — 좌판 앞은 물가 길에서 본다)
    if (market) for (const off of [-9, 9, -13, 13, -5, 5]) {
      const x = px + off - 3; const top = yAt(south!, px + off); if (top === null) continue;
      const y = top + 2;
      const wetBottom = Array.from({ length: market.w }, (_, i) => at(x + i, y + market.h - 1)).includes(WATERC);
      if (feetOnWater(market, x, y)) continue;
      if (wetBottom && fits(market, x, y, 0, (v) => v === FREE || v === WATERC)) { claimKeepingWater(market, x, y, BLD); anchors.push(market.id); break; }
    }
    const stem = kitIndex.get("bd-pick-fishing-port-jetty-stem"), head = kitIndex.get("bd-pick-fishing-port-jetty-head");
    const jx = px + 5; const sy = shoreY[jx]!;
    if (stem && head && sy + 8 < H) {
      const len = Math.min(stem.h, H - sy - head.h - 1);
      if (len >= 4) {
        stamps.push({ kit: stem.id, x: jx, y: sy - 1, record: false });
        // 몸통 키트는 len 보다 길 수 있다(통째로 찍힌다) — 그림이 덮는 줄 전부를 잡아 배·오리가 그 밑에 앉지 않게
        for (let j = -1; j < Math.max(len, stem.h - 1); j += 1) { set(jx, sy + j, KEEP); set(jx + 1, sy + j, KEEP); }
        const hy = sy - 1 + len - 1; if (hy + head.h < H) { stamps.push({ kit: head.id, x: jx - 4, y: hy, record: false }); for (let j = 0; j < head.h; j += 1) for (let i = 0; i < head.w; i += 1) set(jx - 4 + i, hy + j, KEEP); }
        // 물가 길에서 잔교까지 이어진 길
        for (let y = (yAt(south!, jx) ?? sy - 3); y < sy - 1; y += 1) { set(jx, y, ROAD); set(jx + 1, y, ROAD); }
      }
    }
    const lh = kitIndex.get("bd-pick-fishing-port-lighthouse");
    if (lh) { const x = W - lh.w - 2; const y = Math.min(...shoreY.slice(x, x + lh.w)) - lh.h - 1; if (fits(lh, x, y)) { claim(lh, x, y, BLD, true); anchors.push(lh.id);
      const d = lh.door; if (d) { const fx = x + d.dx, fy = y + d.dy + 1; doorFronts.push({ x: fx, y: fy, kit: lh.id });
        linkToRoad(fx, fy); } } }
    workAt = { x: ri(8, 14), y: (yAt(south!, 11) ?? shoreY[11]!) + 1, name: "그물 말리는 자갈밭" };
    cluster(spec.work, workAt.x, workAt.y + 1, 5, 4);
    cluster(spec.work, px + 12, (yAt(south!, px + 12) ?? shoreY[px]!) + 1, 3, 3);
  } else {
    // 사막 대상 마당·설원 얼음낚시·늪 고기 말림: 못 가장자리
    const pc = pondCells.length ? pondCells[Math.floor(pondCells.length / 2)]! : idx(Math.round(W * 0.8), Math.round(H * 0.3));
    const pcx = pc % W, pcy = (pc - pcx) / W;
    workAt = { x: pcx + (pondSide === "w" ? 9 : -9), y: pcy + 2, name: theme === "desert" ? "대상 마당" : theme === "snow" ? "얼음낚시터" : spec.feature === "none" ? "타작마당" : "고기 말림터" };
    cluster(spec.work, workAt.x, workAt.y, 5, 4);
  }
  planStep("일터");
  // ---------- 7. 집: 길의 북쪽 띠, 문이 길을 본다 ----------
  const placedHouses: { id: string; x: number; y: number }[] = [];
  const lastIds: string[] = [];
  const retryShorter = !!palette && roofs !== "red" || houseLimit !== Infinity;
  /** 같은 자리에 들어가는 더 낮은 주색(없으면 둘째) 집 — 키 순. */
  const shorterAlternative = (k0: Kit, maxW: number, ok: (k: Kit) => boolean): Kit | null => {
    // 둘째(돌벽 작은 집)는 대신 들어가도 집의 40% 까지만 — 넘치면 팔레트가 둘째 색으로 뒤집힌다(청회색 마을이 돌집 마을이 됐다)
    const accentRoom = placedHouses.filter((p) => accentHouses.includes(p.id)).length < 0.4 * (placedHouses.length + 1);
    for (const ids of accentRoom ? [houses, accentHouses] : [houses]) {
      const alt = ids.map(K).filter((k) => k.id !== k0.id && k.w <= maxW && k.h < k0.h && k.id !== lastIds[lastIds.length - 1]).sort((a, b) => a.h - b.h || a.w - b.w);
      for (const k of alt) if (ok(k)) return k;
    }
    return null;
  };
  const pickHouse = (maxW: number): Kit | null => {
    if (placedHouses.length >= houseCap) return null;
    const fitting = (ids: readonly string[]) => ids.filter((id) => K(id).w <= maxW && !lastIds.includes(id));
    // 주색 80%·둘째 20% — 둘째(돌벽 작은 집 등)는 다섯 채에 한 채꼴, 주색이 그 폭에 없으면 둘째로
    const accentShare = placedHouses.filter((p) => accentHouses.includes(p.id)).length;
    const wantAccent = accentHouses.length > 0 && accentShare < Math.floor((placedHouses.length + 1) / 5) && rand() < 0.7;
    const main = fitting(houses), accent = fitting(accentHouses);
    // 팔레트 주색 키트가 적다(청회색·통나무 4~5종) — 바로 앞 두 채와 겹쳐 비면 바로 앞 한 채만 피해 주색을 지킨다
    const mainLoose = palette && !main.length ? houses.filter((id) => K(id).w <= maxW && id !== lastIds[lastIds.length - 1]) : main;
    const pool = wantAccent && accent.length ? accent : mainLoose.length ? mainLoose : accent;
    if (!pool.length) return null;
    // 많이 쓴 키트는 덜 고른다
    const uses = (id: string) => placedHouses.filter((p) => p.id === id).length;
    // 중세 건물 마을은 종류가 많다 — 한 바퀴 다 쓰기 전에는 같은 집을 다시 고르지 않는다(2026-10-25 VQA: 오두막·박공 오두막이 다섯 채씩)
    const scored = pool.map((id) => ({ id, s: rand() + uses(id) * (roofs === "medieval" || roofs === "classic" ? 3 : 0.6) })).sort((a, b) => a.s - b.s);
    return K(scored[0]!.id);
  };
  const isPath = (v: number) => v === ROAD || v === PLAZAC;
  const lineStreet = (s: Street, cap = Infinity) => {
    if (!s.horizontal) return;
    const start = placedHouses.length;
    const xs = [...s.cells].map((c) => c % W); const xMin = Math.min(...xs), xMax = Math.max(...xs);
    let x = xMin + ri(0, 2);
    while (x < xMax - 2 && placedHouses.length - start < cap) {
      const k0 = pickHouse(9); if (!k0) break;
      if (!retryShorter && yAt(s, x + k0.door!.dx) === null) { x += 1; continue; } // (난수 순서를 예전 그대로 — 물러앉음은 문 자리 길이 있을 때만 뽑는다)
      const setback = rand() < 0.35 ? 1 : 0;
      const tryKit = (k: Kit): boolean => {
        const d = k.door!;
        const doorX = x + d.dx; const top = yAt(s, doorX);
        if (top === null) return false;
        const y = top - setback - k.h; // 문 칸 = y + d.dy (맨 아래 줄), 문 앞 = y + k.h
        const frontY = y + d.dy + 1;
        let ok = y >= 1 && fits(k, x, y, 0);
        // 이웃 건물과 1칸 띄우기(지붕 겹침 방지) — 옆 칸만 본다
        if (ok) for (let j = 0; j < k.h; j += 1) if (at(x - 1, y + j) === BLD || at(x + k.w, y + j) === BLD) { ok = false; break; }
        // 문 앞 칸은 길이거나(물러앉음 0) 빈 땅이고 그 아래가 길(물러앉음 1)
        if (ok && setback === 1 && !(at(doorX, frontY) === FREE && isPath(at(doorX, frontY + 1)) && flatCells([idx(doorX, frontY), idx(doorX, frontY + 1)]))) ok = false;
        if (ok && setback === 0 && !isPath(at(doorX, frontY))) ok = false;
        return ok;
      };
      // 팔레트 집(허용 건물)은 키가 커서 좁은 띠에 안 들어가는 일이 잦다 — 같은 자리에서 낮은 주색 집을 한 번 더 본다(붉은 기와 기본 마을은 예전 그대로)
      const k = tryKit(k0) ? k0 : retryShorter ? shorterAlternative(k0, 9, tryKit) : null;
      if (!k) { x += 1; continue; }
      const d = k.door!;
      const doorX = x + d.dx; const top = yAt(s, doorX)!;
      const y = top - setback - k.h;
      const frontY = y + d.dy + 1;
      claim(k, x, y, BLD, true);
      if (setback === 1) set(doorX, frontY, ROAD);
      set(doorX, frontY, at(doorX, frontY) === PLAZAC ? PLAZAC : ROAD);
      doorFronts.push({ x: doorX, y: frontY, kit: k.id });
      placedHouses.push({ id: k.id, x, y });
      lastIds.push(k.id); if (lastIds.length > 2) lastIds.shift();
      // 집 옆 살림 소품(45%) — 집 오른쪽 아래 1~2칸 자리
      x += k.w + (form === "scatter" ? ri(4, 8) : rand() < 0.12 ? ri(4, 6) : rand() < 0.6 ? 1 : 2);
    }
  };
  /** 길 북쪽에 문이 길을 보는 큰 건물 하나(높은 곳의 망루·예배당·사원, 낮은 단의 헛간) — 살림집 수에 세지 않고 앵커로 남긴다. 길 가운데에 가까운 자리부터. */
  const lineLandmark = (s: Street, ids: readonly string[]): boolean => {
    if (!s.horizontal || !ids.length) return false;
    const xs = [...s.cells].map((c) => c % W); const xMin = Math.min(...xs), xMax = Math.max(...xs), mid = Math.round((xMin + xMax) / 2);
    const order = ids.map((id) => ({ k: K(id), r: rand() })).sort((a, b) => a.r - b.r).map((o) => o.k);
    const tryXs = Array.from({ length: xMax - xMin + 1 }, (_, i) => xMin + i).sort((a, b) => Math.abs(a - mid) - Math.abs(b - mid));
    for (const k of order) for (const x of tryXs) {
      const d = k.door!; const doorX = x + d.dx; const top = yAt(s, doorX); if (top === null) continue;
      const y = top - 1 - d.dy; // 문 앞 칸 = 길 윗줄
      if (y < 0 || !fits(k, x, y, 0)) continue;
      let ok = true; for (let j = 0; j < k.h && ok; j += 1) if (at(x - 1, y + j) === BLD || at(x + k.w, y + j) === BLD) ok = false;
      if (!ok) continue;
      claim(k, x, y, BLD, true); anchors.push(k.id); doorFronts.push({ x: doorX, y: top, kit: k.id });
      return true;
    }
    return false;
  };
  // 세로 이음길 양옆: 문 앞 칸에서 이음길까지 옆으로 짧은 문 앞 길(같은 줄)
  const lineLane = (s: Street) => {
    const ys = [...s.cells].map((c) => Math.floor(c / W)); const yMin = Math.min(...ys), yMax = Math.max(...ys);
    const laneX = (y: number, side: -1 | 1): number | null => {
      let best: number | null = null;
      for (let x = 0; x < W; x += 1) if (s.cells.has(idx(x, y))) { if (side < 0) return x; best = x; }
      return best;
    };
    for (const side of [-1, 1] as const) {
      let y = yMin + 2;
      while (y < yMax - 2) {
        const k0 = pickHouse(7); if (!k0) break;
        if (!retryShorter && (laneX(y + k0.h, side) === null || y + k0.h >= yMax)) { y += 1; continue; }
        const gap = ri(1, 2);
        let x = 0, doorX = 0, frontY = 0, lx = 0, stub: number[] = [];
        const tryKit = (k: Kit): boolean => {
          const d = k.door!;
          frontY = y + k.h; const l = laneX(frontY, side);
          if (l === null || frontY >= yMax) return false;
          lx = l; x = side < 0 ? lx - gap - k.w : lx + gap + 1;
          doorX = x + d.dx;
          let ok = fits(k, x, y, 0);
          if (ok) for (let j = 0; j < k.h; j += 1) if (at(x - 1, y + j) === BLD || at(x + k.w, y + j) === BLD) { ok = false; break; }
          stub = [];
          if (ok) for (let xx = Math.min(doorX, lx) + (side < 0 ? 0 : 1); xx <= Math.max(doorX, lx) - (side < 0 ? 1 : 0); xx += 1) {
            const v = at(xx, frontY); if (v !== FREE && v !== ROAD) { ok = false; break; } if (v === FREE) stub.push(idx(xx, frontY));
          }
          if (ok && (!flatCells([idx(doorX, frontY), ...stub, idx(lx, frontY)]) || !offRim([idx(doorX, frontY), ...stub]))) ok = false; // 문 앞 토막 길은 한 단(이음길이 경사로인 줄 옆에 붙지 않게)·절벽 끝 위 아님
          return ok;
        };
        const k = tryKit(k0) ? k0 : retryShorter ? shorterAlternative(k0, 7, tryKit) : null;
        if (!k) { y += 1; continue; }
        tryKit(k); // 고른 집의 자리 값(x·문 앞·토막 길)으로 되돌린다
        claim(k, x, y, BLD, true);
        for (const c of stub) occ[c] = ROAD;
        doorFronts.push({ x: doorX, y: frontY, kit: k.id });
        placedHouses.push({ id: k.id, x, y });
        lastIds.push(k.id); if (lastIds.length > 2) lastIds.shift();
        y += k.h + (form === "scatter" ? ri(3, 6) : ri(1, 2));
      }
    }
  };
  if (codePlan) {
    for (const sp of codePlan.spots) if (sp.role === "house" && claimCodeSpot(sp)) { placedHouses.push({ id: sp.k.id, x: sp.x, y: sp.y }); lastIds.push(sp.k.id); if (lastIds.length > 2) lastIds.shift(); }
  } else if (form === "riverbank") {
    // 둑길·뒷길(남북)은 양옆에 문 앞 길을 내고, 이음길·들길(동서)은 북쪽 띠에 집을 앉힌다
    for (const s of streets) if (s.horizontal) lineStreet(s);
    for (const s of streets) if (!s.horizontal) lineLane(s);
  } else {
    // 지형이 정착 모양을 정한다(인류사처럼): 맨 윗단 길에는 높은 곳의 큰 건물(망루 집·예배당·사원·사당) 한 채,
    // 단마다 그 단 길에 집 한 채, 낮은 단 아랫길에는 헛간·곳간 — 그다음 큰길·뒷길·아랫길에 나머지 집(ab9 「위·아래 단이 빈 땅」).
    const tierStreets = climbs.filter((c) => c.street).sort((a, b) => b.level - a.level).map((c) => c.street!);
    for (const st of topStreets) if (!tierStreets.includes(st)) tierStreets.unshift(st);
    if (hf) {
      const highPool = roofs === "classic" ? CLASSIC_LANDMARKS : (TIER_LANDMARKS[theme] ?? []);
      const high = have(culturePool(highPool)).filter((id) => K(id).door && !anchors.includes(id));
      // 높은 곳 건물은 가장 높은 단 길부터 앉을 자리가 있는 단에(없으면 위 단을 따라가는 북쪽 뒷길에) — 맨 위 단에 길만 남지 않게
      let landmarked = false;
      for (const st of tierStreets) if (!landmarked && high.length) landmarked = lineLandmark(st, high);
      if (!landmarked && high.length && north) landmarked = lineLandmark(north.s, high);
      tierStreets.forEach((st) => lineStreet(st, 1));
      const lowPool = roofs === "classic" ? [...CLASSIC_WORKS, ...(LOW_WORKS[theme] ?? [])] : (LOW_WORKS[theme] ?? []);
      const low = have(lowPool).filter((id) => K(id).door && !anchors.includes(id));
      for (const st of souths) if (st.name === "아랫길" && low.length) lineLandmark(st, low);
    } else for (const s of topStreets) lineStreet(s, 1);
    for (const s of [main, ...(north ? [north.s] : []), ...souths]) lineStreet(s);
    for (const c of connectors) lineLane(c);
  }

  planStep("집 자리");
  // 자동 배치의 마당은 살림 소품이 앉지 않게 잠깐 비워 둔다(우물·좌판은 이미 섰다) — 소품 밑만 흙으로 칠해져 마당 귀퉁이에 한 칸 혹이 남았다. 흙 마당을 칠하기 직전에 푼다.
  const yardHeld = (codePlan?.layout.yard?.cells ?? []).filter((c) => occ[c] === FREE);
  for (const c of yardHeld) occ[c] = CLEAR;
  // 숲 몫으로 남긴 빈 땅도 밭·소품이 앉지 않게 비워 둔다 — 숲 덩이를 세우기 직전에 푼다.
  const woodsHeld = (codePlan?.layout.yard?.woodCells ?? []).filter((c) => occ[c] === FREE);
  for (const c of woodsHeld) occ[c] = CLEAR;
  // 숲이 서는 마을의 마을 몸 = 건물과 마당에서 여섯 칸 안. 밭은 그 안에만 서고 바깥 띠는 숲의 몫이다(감독 2026-11-15).
  const bodyNear = codePlan?.layout.yard?.woodsFirst ? nearCells(W, H, [...codePlan.layout.yard.cells, ...Array.from(occ.keys()).filter((c) => occ[c] === BLD)], 6) : null;
  const bodyCells = bodyNear ? Array.from(bodyNear.keys()).filter((c) => bodyNear[c]) : null;
  // 굴 입구 자리(2026-11-15 명세 은행 r3b-fun 버들마을): 마을에 딸린 광산·동굴은 길 곁 갱구(3×4, dungeonLinkTools caveMouthSpotClear)로 이어지는데,
  // 숲·밭·풀포기가 빈 땅을 다 채우면 갱구가 설 바탕 땅이 없어 출입구가 맵 테두리 칸으로 밀려났다. 길 바로 북쪽의 한 단 빈 땅 3×4 를 둘까지 비워 둔다 —
  // 아무것도 앉지 않고 바닥은 바탕 풀 그대로다(갱구가 안 서면 길가 풀밭으로 남는다). 문 칸(오른쪽 아래 바로 밑)과 3×4 의 둘레 한 칸도 걷는 칸으로 비워 둔다.
  const gateNooks: { x: number; y: number }[] = [];
  {
    // 조수가 고른 밭·목초지·과수원 자리는 굴 입구 자리가 차지하지 않는다(흙 몸과 같은 네모 — 명세 은행 lay-main-farm: 밭 자리 (20,32) 위에 굴 자리가 앉아 밭 1 → 0).
    const asked = codePlan && !codePlan.report.auto ? [...(codePlan.layout.fields ?? []).map((p) => ({ p, rx: 5, ry: 3 })), ...(codePlan.layout.pastures ?? []).map((p) => ({ p, rx: 5, ry: 3 })), ...(codePlan.layout.orchards ?? []).map((p) => ({ p, rx: 7, ry: 4 }))] : [];
    const nookOk = (x: number, y: number): boolean => {
      const g = idx(x, y), L = lv[g];
      if (asked.some(({ p, rx, ry }) => x + 1 >= p.x - rx && x - 3 <= p.x + rx && y + 1 >= p.y - ry && y - 5 <= p.y + ry)) return false;
      // 문 칸과 그 아래 칸은 걷는 칸이고, 문 칸 곁(아래 두 줄 · 옆 칸)에 길이 닿아 있다 — pickDungeonGateSpot 의 «길 곁» 과 같은 창
      if (occ[g] !== FREE || (occ[g + W] !== ROAD && occ[g + W] !== FREE) || lv[g + W] !== L || rampCells.has(g) || rampCells.has(g + W)) return false;
      let road = false;
      for (let j = y; j <= y + 2 && !road; j += 1) for (let i = x - 2; i <= x + 1; i += 1) { const c = idx(i, j); if (occ[c] === ROAD && lv[c] === L && !rampCells.has(c)) { road = true; break; } }
      if (!road) return false;
      for (let j = y - 5; j <= y; j += 1) for (let i = x - 3; i <= x + 1; i += 1) {
        const c = idx(i, j), inside = j >= y - 4 && j < y && i >= x - 2 && i <= x;
        // 둘레 한 칸은 걷는 칸이어야 한다(갱구가 서도 그 둘레로 돌아갈 수 있다 — 갱구가 걷던 땅을 끊으면 dungeonLinkTools 가 그 자리를 쓰지 않는다)
        if (lv[c] !== L || rampCells.has(c) || (inside ? occ[c] !== FREE : occ[c] !== FREE && occ[c] !== ROAD && occ[c] !== PLAZAC)) return false;
      }
      return true;
    };
    const far = (x: number, y: number) => Math.hypot(x - plazaX, y - plazaCy);
    // 마을 몸(건물·마당에서 여섯 칸 안) 바깥이 먼저다 — 집 곁 길가는 밭의 자리다(몸 안에 두면 30판의 밭이 64 에서 48 로 줄었다). 굴은 마을 어귀 길가에 난다.
    const inBody = bodyNear ?? nearCells(W, H, [...(codePlan?.layout.yard?.cells ?? []), ...Array.from(occ.keys()).filter((c) => occ[c] === BLD)], 6);
    for (let n = 0; n < 2; n += 1) {
      let best: { x: number; y: number; s: number } | null = null;
      for (let y = 6; y < H - 3; y += 1) for (let x = 4; x < W - 2; x += 1) {
        if (!nookOk(x, y) || gateNooks.some((o) => Math.abs(o.x - x) + Math.abs(o.y - y) < 16)) continue;
        const d = far(x, y), s = (d < 9 ? d - 30 : Math.min(d, 22)) - (inBody[idx(x, y)] ? 14 : 0) + ((x * 7 + y * 13 + seed) % 5) * 0.2;
        if (!best || s > best.s) best = { x, y, s };
      }
      if (!best) break;
      gateNooks.push({ x: best.x, y: best.y });
      for (let j = best.y - 4; j < best.y; j += 1) for (let i = best.x - 2; i <= best.x; i += 1) occ[idx(i, j)] = NOOK;
      for (let j = best.y - 5; j <= best.y + 1; j += 1) for (let i = best.x - 3; i <= best.x + 1; i += 1) { const c = idx(i, j); if (occ[c] === FREE && (j <= best.y || i === best.x)) occ[c] = CLEAR; }
    }
  }
  // 울타리 계획: 사각 테두리 칸마다 조각 종류 — 네 모서리는 모서리 기둥(tl·tr·bl·br), 위·아래 줄은 가로, 옆은 세로.
  // 문 한 칸은 길에 가까운 변(모서리 옆 칸은 피한다)에 비우고, 문 양옆은 난간이 기둥에서 끝나는 끝 조각(endW·endE·endN·endS)이다.
  // (2026-10-11 사용자 「울타리 외곽 마감이 별로, 이어져 있다는 느낌이 안 든다」 — 옛 조각 셋은 위 모서리가 반 칸 삐져나가고 세로와 끊겼다.)
  type FenceKind = "h" | "v" | "tl" | "tr" | "bl" | "br" | "endW" | "endE" | "endN" | "endS";
  /** 계획 격자 위에서 길에서 걸어 닿는 높은 단 칸 수(나무·소품 칸은 나중에 걷어 낼 수 있어 걷는 칸으로 본다). blocked 칸은 막힌 것으로. */
  const upperReach = (blocked: Set<number>): number => {
    const seen = new Uint8Array(W * H); const q: number[] = [];
    const ok = (c: number) => { const v = occ[c]; return !blocked.has(c) && (v === FREE || v === POND_RING || v === CLEAR || v === ROAD || v === PLAZAC || v === KEEP || v === PROP); };
    for (let c = 0; c < W * H; c += 1) if ((occ[c] === ROAD || occ[c] === PLAZAC) && !blocked.has(c) && !branch(c)) { seen[c] = 1; q.push(c); }
    let n = 0;
    for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W; if (lv[c]! > 0) n += 1;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { const nx = x + dx, ny = y + dy; if (!inMap(nx, ny)) continue; const nn = idx(nx, ny);
        if (seen[nn] || !ok(nn) || !trustStep(x, y, nx, ny)) continue; seen[nn] = 1; q.push(nn); } }
    return n;
  };
  const keepsUpperOpen = (rect: Set<number>): boolean => {
    let own = 0; for (const c of rect) if (lv[c]! > 0) own += 1;
    return upperReach(rect) >= upperReach(new Set()) - own;
  };
  const fenceAt = new Map<number, FenceKind>();
  const gateTrack = new Set<number>(); // 울타리 문 → 길 걸음 자리(모랫길로 칠한다)
  const fenceGates: number[] = []; // 울타리 문 칸 — 13단계에서 입구로부터 닿는지 잰다
  const fenceInside = new Set<number>(); // 울타리 안 칸(밭·텃밭) — 문으로 드는 울타리 안이라 「갇힌 빈터」로 세지 않는다
  const planFence = (x0: number, y0: number, x1: number, y1: number, near: (c: number) => number): boolean => {
    if (x0 < 0 || y0 < 0 || x1 >= W || y1 >= H || x1 - x0 < 3 || y1 - y0 < 2) return false;
    const ring: number[] = [];
    for (let x = x0; x <= x1; x += 1) ring.push(idx(x, y0), idx(x, y1));
    for (let y = y0 + 1; y < y1; y += 1) ring.push(idx(x0, y), idx(x1, y));
    if (ring.some((c) => occ[c] !== FREE)) return false;
    if (!flatCells(ring)) return false;
    const nearCorner = (c: number) => { const x = c % W, y = (c - x) / W; return (x - x0 <= 1 || x1 - x <= 1) && (y - y0 <= 1 || y1 - y <= 1); };
    // 문은 길에 가까운 변에서 고르되, 문 바깥 칸에서 길까지 실제로 걸어갈 수 있는 자리만(2026-10-11 — 문 바로 밖에 나무가 앉거나
    // 이웃 밭 울타리 사이 골에 갇히거나 올라갈 길 없는 단 위에 있으면 문까지 못 갔다). 그 걸음 자리는 CLEAR 로 비워 둔다.
    const inside = (x: number, y: number) => x >= x0 && x <= x1 && y >= y0 && y <= y1;
    const outsideOf = (c: number): number => { const x = c % W, y = (c - x) / W; const [ox, oy] = y === y0 ? [x, y - 1] : y === y1 ? [x, y + 1] : x === x0 ? [x - 1, y] : [x + 1, y]; return inMap(ox, oy) ? idx(ox, oy) : -1; };
    const walkTo = (start: number): number[] | null => {
      if (start < 0 || (occ[start] !== FREE && occ[start] !== POND_RING && occ[start] !== CLEAR)) return null;
      const prev = new Int32Array(W * H).fill(-2); prev[start] = -1; const q = [start];
      for (let h = 0; h < q.length; h += 1) {
        const c = q[h]!; const x = c % W, y = (c - x) / W;
        if ((occ[c] === ROAD || occ[c] === PLAZAC) && !branch(c)) { const path: number[] = []; for (let t = prev[c]!; t >= 0; t = prev[t]!) path.push(t); return path; }
        for (const [dx, dy] of [[0, 1], [0, -1], [1, 0], [-1, 0]] as const) {
          const nx = x + dx, ny = y + dy; if (!inMap(nx, ny) || inside(nx, ny)) continue; const n = idx(nx, ny);
          if (prev[n] !== -2) continue; const v = occ[n];
          if (v !== FREE && v !== POND_RING && v !== CLEAR && v !== ROAD && v !== PLAZAC) continue;
          if (!trustStep(x, y, nx, ny)) continue;
          prev[n] = c; q.push(n);
        }
      }
      return null;
    };
    let gate = -1, gatePath: number[] | null = null;
    const order = ring.filter((c) => !nearCorner(c)).sort((a, b) => near(a) - near(b));
    for (const c of order) {
      const o = outsideOf(c); if (o < 0 || (rel && !reliefAllowsStep(rel, c % W, Math.floor(c / W), o % W, Math.floor(o / W)))) continue; // 문에서 바깥 칸으로 단 없이
      const p = walkTo(o); if (p) { gate = c; gatePath = p; break; }
    }
    if (gate < 0 || !gatePath) return false;
    // 높은 단 위 울타리는 그 단의 걸을 수 있는 땅을 둘로 가르지 않아야 한다(절벽 끝 띠·맵 가장자리와 함께 대지 한쪽을 막으면 그 너머가 고립된다)
    if (hasTerrain && rel) {
      const rect: number[] = []; for (let y = y0; y <= y1; y += 1) for (let x = x0; x <= x1; x += 1) rect.push(idx(x, y));
      if (rect.some((c) => lv[c]! > 0) && !keepsUpperOpen(new Set(rect))) return false;
    }
    for (const c of gatePath) if (occ[c] === FREE) occ[c] = CLEAR;
    // 밭 울타리 문 길은 맨 풀밭이면 안 보였다(2026-10-25 VQA 「문·길 없는 밭」) — 모랫길로 칠한다(통행은 그대로 빈 땅)
    if (fenced) { for (const c of gatePath) gateTrack.add(c); gateTrack.add(gate); }
    // 시골 마을: 밭 문 길도 자로 그은 한 칸 줄이 아니라 넓어졌다 좁아지는 밟힌 자리 — 구간마다 한쪽 옆 칸을 더 밟는다
    const widened: number[] = [];
    if (fenced && ground.commons) gatePath.forEach((c, i) => {
      const x = c % W, y = (c - x) / W, nxt = gatePath[Math.min(gatePath.length - 1, i + 1)]!, vert = Math.abs(nxt - c) === W || (i > 0 && Math.abs(gatePath[i - 1]! - c) === W);
      const wv = lookHash(`track|${seed}|${Math.floor((vert ? y : x) / 3)}|${vert ? x : y}`) % 4; if (wv === 3) return;
      const sd = wv === 0 ? -1 : 1, n = vert ? idx(x + sd, y) : idx(x, y + sd);
      if (inMap(vert ? x + sd : x, vert ? y : y + sd) && occ[n] === FREE && lv[n] === lv[c] && !inside(vert ? x + sd : x, vert ? y : y + sd) && !rampCells.has(n)) { occ[n] = CLEAR; gateTrack.add(n); widened.push(n); }
    });
    // 옆 칸이 한 면만 닿으면(막힌 자리에서 끊긴 한 칸) 걷는다 — 막다른 혹이 된다
    for (const n of widened) { const x = n % W, y = (n - x) / W; if ([[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([dx, dy]) => inMap(x + dx!, y + dy!) && (gateTrack.has(idx(x + dx!, y + dy!)) || occ[idx(x + dx!, y + dy!)] === ROAD)).length < 2) { gateTrack.delete(n); occ[n] = FREE; } }
    for (let y = y0 + 1; y < y1; y += 1) for (let x = x0 + 1; x < x1; x += 1) fenceInside.add(idx(x, y));
    const gx = gate % W, gy = (gate - gx) / W;
    for (const c of ring) {
      if (c === gate) { occ[c] = PROP; fenceGates.push(c); continue; } // 문 칸: 비워 두되 나무·소품이 앉지 않게
      const x = c % W, y = (c - x) / W;
      let kind: FenceKind = y === y0 ? (x === x0 ? "tl" : x === x1 ? "tr" : "h") : y === y1 ? (x === x0 ? "bl" : x === x1 ? "br" : "h") : "v";
      if (gate >= 0 && kind === "h" && y === gy && Math.abs(x - gx) === 1) kind = x < gx ? "endE" : "endW";
      if (gate >= 0 && kind === "v" && x === gx && Math.abs(y - gy) === 1) kind = y < gy ? "endS" : "endN";
      fenceAt.set(c, kind); occ[c] = FENCE;
    }
    return true;
  };
  // ---------- 9. 집 옆 살림 소품 ----------
  // 흩어진 마을: 집마다 옆에 마당(풀밭 마을은 울타리 친 텃밭 — 채소 밭두렁·배추 상자)
  if (form === "scatter") for (const h of placedHouses) {
    const k = K(h.id);
    const gw = ri(4, 5), gh = 3;
    const sides = rand() < 0.5 ? [1, -1] : [-1, 1];
    for (const sd of sides) {
      const x0 = sd > 0 ? h.x + k.w + 1 : h.x - gw - 3, y0 = h.y + k.h - gh - 2; // 테두리 포함 (gw+2)×(gh+2)
      if (fenced) {
        if (!planFence(x0, y0, x0 + gw + 1, y0 + gh + 1, (c) => Math.abs(c % W - (h.x + k.door!.dx)) + Math.abs(Math.floor(c / W) - (h.y + k.h)))) continue;
        for (let t = 0; t < 12; t += 1) { const bed = K(choice(have(YARD_BEDS))); const bx = x0 + 1 + ri(0, gw - bed.w), by = y0 + 1 + ri(0, gh - bed.h); if (fits(bed, bx, by)) claim(bed, bx, by, FIELD, false); }
        for (let y = y0 + 1; y <= y0 + gh; y += 1) for (let x = x0 + 1; x <= x0 + gw; x += 1) if (occ[idx(x, y)] === FREE) occ[idx(x, y)] = PROP; // 텃밭 안은 비운 흙 — 나무가 들어오지 않게
      } else cluster(spec.home.filter((id) => !WALL_HUG.test(id)), x0 + Math.floor(gw / 2), y0 + gh, 2, 2); // 화단·화분은 마당 한가운데가 아니라 벽에(아래)
      break;
    }
  }
  for (const h of placedHouses) {
    if (rand() > 0.5) continue;
    const k = K(h.id); const pool = have(spec.home); if (!pool.length) break;
    const p = pickDiverseProp(pool, h.x + k.w * 0.5, h.y + k.h);
    // 화분·화단 상자·장작더미는 벽에 붙인다(틈 0칸) — 한 칸 띄우면 「벽에 붙지 않고 풀밭에 홀로 놓인 화단」으로 읽혔다(2026-10-29 야외 VQA vm1 argon·vm2 flash).
    // 빨래 건조대·그물 걸이처럼 서 있는 것만 한 칸 띄운다. 붙일 자리가 없으면 화단은 놓지 않는다(띄워 놓으면 다시 떠 보인다).
    const gaps = WALL_HUG.test(p.id) ? [0] : [1];
    const sides = rand() < 0.5 ? [1, -1] : [-1, 1];
    let done = false;
    for (const gap of gaps) {
      for (const sd of sides) {
        const x = sd > 0 ? h.x + k.w + gap : h.x - p.w - gap;
        const y = h.y + k.h - p.h;
        if (propFits(p, x, y)) { claim(p, x, y, PROP, false); done = true; break; }
      }
      if (done) break;
    }
  }

  // 시골 마을: 집마다 문 쪽 옆벽에 살림 무더기 둘셋(통·상자·자루·항아리) — 낱개 하나가 아니라 모아 둔 살림으로 읽히게
  if (ground.commons) {
    const pool = have(["bd-obj-barrel-closed", "bd-obj-crate-closed", "bd-obj-crate-sack", "bd-obj-barrel-amphora", "bd-obj-crate-basket", "bd-obj-barrel-tub", "bd-out-woodpile"]);
    // 자리 해시로 고른다 — 시공기의 난수 줄을 쓰지 않아 뒤따르는 밭·나무 자리가 밀리지 않는다
    if (pool.length) for (const h of placedHouses) {
      const k = K(h.id); const side: 1 | -1 = (k.door?.dx ?? 0) >= k.w / 2 ? 1 : -1;
      for (const sd of [side, -side] as const) {
        const spots = doorsideSpots({ x: h.x, y: h.y, w: k.w, h: k.h }, sd as 1 | -1, 2 + (lookHash(`doorside|${seed}|${h.x}|${h.y}`) % 2)); let n = 0;
        for (const sp of spots) { const p = K(pool[lookHash(`doorside|${seed}|${sp.x}|${sp.y}`) % pool.length]!); if (p.w === 1 ? propFits(p, sp.x, sp.y - p.h + 1) : n === 0 && propFits(p, sd > 0 ? sp.x : sp.x - p.w + 1, sp.y)) { claim(p, p.w === 1 ? sp.x : sd > 0 ? sp.x : sp.x - p.w + 1, sp.y - p.h + 1, PROP, false); n += 1; if (p.w > 1) break; } }
        if (n) break;
      }
    }
  }
  planStep("살림 소품");
  // 마을 종류의 장면은 밭·목초지·숲보다 먼저 자리를 잡는다 — 뒤에 잡으면 밭이 일터 곁과 모이는 곳 둘레를 다 차지해 장면이 설 자리가 없다(탐침: 117 장면 가운데 28이 자리 없음).
  const newObjectStamps = new Map<Stamp, string>(); // 새 기물의 찍기 → 쓰임 이름(13 에서 길목에 선 것을 걷어 낼 때 쓴다)
  const heldOpen = new Set<number>(); // 여기서 비워 둔 걸음 칸(이야기 자리·장면 둘레) — 흙 마당·안뜰 판석은 이 칸을 덮어도 된다
  const dressOn = (theme === "river" || theme === "coast") && (!!activeKitLook() || !!villageKind);
  // 들머리: 큰길이 맵으로 드는 칸(13 의 입구와 같은 자리 — 성문은 그때 정해진다).
  const entryCell = codePlan?.entrance ?? (form === "riverbank" && entryLane ? { x: W - 1, y: yAt(entryLane, W - 1) ?? yMainBase } : { x: 0, y: yMainAt(0) });
  const gatherCell = codePlan ? { ...codePlan.g } : form === "plaza" ? { x: plazaX, y: Math.round(plazaCy) } : gatherDoor ? { x: gatherDoor.x, y: Math.min(H - 1, gatherDoor.y + gather.s.width + 1) } : null;
  // 이야기가 사람을 세우는 자리는 비워 둔다(2026-11-14 은행 jrpg-w2·lay-main-harbor: 새 기물이 먼저 앉자 밀려난 헤더 덤불이 시작 칸과 그 곁 오프닝 자리에 섰다):
  // 시작 칸 둘레 네 칸 · 맵 가장자리로 나가는 길 끝의 곁 두 칸 · 문 앞 칸의 아래·옆 · 모이는 곳 둘레 두 칸. 빈 땅만 CLEAR 로 — 나무·덤불·풀꽃·기물·장면이 서지 않는다.
  if (dressOn) {
    const hold = (x: number, y: number, r: number) => { for (let j = -r; j <= r; j += 1) for (let i = -r; i <= r; i += 1) if (at(x + i, y + j) === FREE) { occ[idx(x + i, y + j)] = CLEAR; heldOpen.add(idx(x + i, y + j)); } };
    if (options.startCell) hold(options.startCell.x, options.startCell.y, 4);
    for (let c = 0; c < W * H; c += 1) { if (occ[c] !== ROAD) continue; const x = c % W, y = (c - x) / W; if (x === 0 || y === 0 || x === W - 1 || y === H - 1) hold(x, y, 2); }
    for (const d of doorFronts) for (const [dx, dy] of [[0, 1], [-1, 0], [1, 0], [-1, 1], [1, 1], [0, 2]] as const) if (at(d.x + dx, d.y + dy) === FREE) { occ[idx(d.x + dx, d.y + dy)] = CLEAR; heldOpen.add(idx(d.x + dx, d.y + dy)); }
    if (gatherCell) hold(gatherCell.x, gatherCell.y, 2);
  }
  // 새 기물·장면의 윗줄(사람 위에 그려지는 걸음 칸) — 계획 칸은 소품이지만 걷는 칸이다.
  const overWalk = new Set<number>();
  const footOf = (k: Kit, x: number, y: number): number[] => {
    const blocks = (t: number) => { if (t < 0) return false; const q = ts.passability?.[t]; return !!q && !q.up && !q.down && !q.left && !q.right; };
    const out: number[] = [];
    k.def.rows.forEach((row, j) => { for (let i = 0; i < k.w; i += 1) if (blocks(row.upperTiles?.[i] ?? -1) || blocks(row.tiles?.[i] ?? -1)) out.push(idx(x + i, y + j)); });
    return out;
  };
  // 둑 위: 포구의 돌 둑 칸(beodeulQuay.ts — 걸음 줄은 뺀다)과, 읍이면 물에 맞닿은 포장 칸(readSettlementAreas 의 quay 와 같은 뜻 — 칠하기 전이라 계획 칸으로 센다).
  // 부두 장면이 둑 위나 그 곁에 앉는다.
  const quayCells: number[] = [...quaySet].filter((c) => occ[c] === PLAZAC && !quayWalk.has(c));
  if (ground.pavedCore) for (let c = 0; c < W * H; c += 1) { if ((occ[c] !== ROAD && occ[c] !== PLAZAC) || quaySet.has(c)) continue; const x = c % W, y = (c - x) / W; if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => at(x + dx!, y + dy!) === WATERC)) quayCells.push(c); }
  // 배치가 준 마당 자리(layout.yard — 칸 목록이나 네모): 모이는 곳 장면이 그 가장자리에 앉는다(마당 속은 걷는 자리). 주지 않으면 모이는 곳에서 두세 칸.
  const yardGiven: number[] = (() => {
    const y0 = (codePlan?.layout as { yard?: { cells?: number[]; rect?: { x: number; y: number; w: number; h: number } } } | undefined)?.yard;
    if (y0?.cells?.length) return y0.cells.filter((c) => c >= 0 && c < W * H);
    const out: number[] = []; if (y0?.rect) for (let j = 0; j < y0.rect.h; j += 1) for (let i = 0; i < y0.rect.w; i += 1) if (inMap(y0.rect.x + i, y0.rect.y + j)) out.push(idx(y0.rect.x + i, y0.rect.y + j));
    return out;
  })();
  let newWaterPut = 0; // 물 위에 얹은 새 기물(장면의 부표·수련 포함) — 흩어 놓는 단계가 센 것과 합쳐 보고한다
  const objectHost = {
    W, H, key: activeKitLook(), seed, coast: theme === "coast",
    kit: (id: string) => kitIndex.get(id),
    cell: (x: number, y: number) => { const v = at(x, y); return v === 255 ? "out" as const : v === FREE ? "free" as const : v === ROAD ? "road" as const : v === PLAZAC ? "plaza" as const : v === WATERC ? "water" as const : v === BLD ? "building" as const : "other" as const; },
    level: (x: number, y: number) => LV(x, y),
    // 읍의 포장 중심부와 포구의 돌 둑에서는 판석 위도 «뭍» 이다 — 장면이 돌바닥 위에 선다(광장 테 줄·큰길 줄·둑의 걸음 줄은 비운다).
    fitsLand: (k: { id: string }, x: number, y: number): boolean => propFits(K(k.id), x, y) || ((ground.pavedCore || quaySet.size > 0) && objectHost.fitsPlaza(k, x, y)),
    paved: ground.pavedCore || quaySet.size > 0,
    fitsPlaza: (k: { id: string }, x: number, y: number) => {
      const kk = K(k.id); if (!fits(kk, x, y, 0, (v) => v === PLAZAC || v === FREE)) return false;
      for (let j = Math.max(0, kk.h - 2); j < kk.h; j += 1) for (let i = 0; i < kk.w; i += 1) { const c = idx(x + i, y + j); if (occ[c] !== PLAZAC || main.cells.has(c) || throughPlaza.has(c) || squareEdge.has(c) || quayWalk.has(c)) return false; }
      return true;
    },
    placeLand: (k: { id: string; w: number; h: number }, x: number, y: number, walkOn: boolean, slot: string) => {
      const kk = K(k.id); claim(kk, x, y, walkOn ? FIELD : PROP, false); newObjectStamps.set(stamps[stamps.length - 1]!, slot);
      if (walkOn) for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) decalAt.add(idx(x + i, y + j));
      else { const foot = new Set(footOf(kk, x, y)); for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) if (!foot.has(idx(x + i, y + j))) overWalk.add(idx(x + i, y + j)); }
    },
    placePlaza: (k: { id: string }, x: number, y: number, slot: string) => { claim(K(k.id), x, y, PROP, false); newObjectStamps.set(stamps[stamps.length - 1]!, slot); },
    placeWater: (k: { id: string; w: number; h: number }, x: number, y: number) => { if (k.id.startsWith("bd-obj-")) newWaterPut += 1; stamps.push({ kit: k.id, x, y, record: false }); for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) onWater.add(idx(x + i, y + j)); },
    waterTaken: (x: number, y: number) => inMap(x, y) && onWater.has(idx(x, y)),
    houses: placedHouses.map((h) => ({ x: h.x, y: h.y, w: K(h.id).w, h: K(h.id).h })),
    plazaCells, work: workAt,
    route: {
      entrance: entryCell, gather: gatherCell, stops: doorFronts.map((d) => ({ x: d.x, y: d.y })),
      walkable: (x: number, y: number) => { const v = at(x, y); return v === FREE || v === ROAD || v === PLAZAC || v === CLEAR || v === POND_RING || v === KEEP || v === FIELD || (v === PROP && overWalk.has(idx(x, y))); },
      canStep: (x: number, y: number, nx: number, ny: number) => { const a2 = idx(x, y), b2 = idx(nx, ny); return lv[a2] === lv[b2] || !!ramps[a2] || !!ramps[b2] || rampCells.has(a2) || rampCells.has(b2); },
    },
    ...(villageKind ? { kindPools: { home: villageKind.home, water: villageKind.water, wild: villageKind.wild, signs: villageKind.signs, lamps: villageKind.lamps } } : {}),
    gather: gatherCell, entrance: entryCell, workDoor,
    // 장면이 앉을 바닥 구역: 미리 비워 둔 터(코드 지형) · 흙 마당 칸(급이 흙 바닥일 때 — readSettlementAreas 의 earth 와 같은 칸, 장면은 그 가장자리에 앉고 속은 걷는 자리로 남는다).
    areas: { ...(codePlan ? { workYard: codePlan.sceneYards.work, gatherYard: codePlan.sceneYards.gather } : {}), ...(yardGiven.length ? { commons: yardGiven } : {}), ...(quayCells.length >= 8 ? { quay: quayCells } : {}) },
    footCells: (k: { id: string }, x: number, y: number) => footOf(K(k.id), x, y),
    // 읍의 중심부에서는 비워 두지 않는다 — 비워 둔 칸은 판석이 덮지 않아 장면 둘레에 풀 띠가 남는다(돌바닥이라 나무·밭이 들어오지 않는다).
    reserve: (x: number, y: number) => { if (!ground.pavedCore && at(x, y) === FREE) { occ[idx(x, y)] = CLEAR; heldOpen.add(idx(x, y)); } },
  };
  if (codePlan) for (const c of [...codePlan.sceneYards.work, ...codePlan.sceneYards.gather]) if (occ[c] === CLEAR) occ[c] = FREE;
  const routeGuard = beodeulRouteGuard(W, H, dressOn ? objectHost.route : undefined);
  // 마을 종류의 장면(beodeulVillageScenes.ts): 통째로, 다 들어갈 자리가 있을 때만. 흩어 놓는 물건보다 먼저 — 넓은 자리를 먼저 잡는다.
  const sceneReport: SceneReport = villageKind ? placeVillageScenes(objectHost, villageKind.scenes, activeKitLook() ?? villageKind.id, WALK_ON, routeGuard) : { placed: [], skipped: [] };
  if (villageKind && workAt) { const ws = sceneReport.placed.find((sc) => sc && sc.at === "work"); if (ws) workAt = { ...workAt, name: ws.ko }; }
  // 흙 마당은 장면 뒤에 깐다 — 흙이 먼저 깔리면 일터 문 곁과 모이는 곳 둘레가 모두 흙(길)이 되어 장면이 설 풀밭이 없다(탐침: 외딴 마을 일터 장면 18 가운데 6이 자리 없음).
  // 흙은 장면 둘레의 비워 둔 칸까지 번지고 장면 밑으로도 깔린다 — 장면이 흙 마당 가장자리에 앉은 모양이 된다. 마당 한가운데(모이는 곳 둘레 두 칸)는 장면이 서지 않는 걷는 자리다.
  // 흙 마당(beodeulCommons.ts): 모이는 곳을 품은 다진 흙 한 덩이 · 넓어졌다 좁아지는 길 곁 · 문 앞 닳은 자리 — 밭·숲이 자리를 잡기 전에 흙으로 잡는다.
  for (const c of yardHeld) if (occ[c] === CLEAR) occ[c] = FREE;
  const earthUnder: number[] = [];
  if (ground.commons) {
    const gpt = codePlan ? codePlan.g : gatherDoor ? { x: gatherDoor.x, y: gatherDoor.y + gather.s.width + 1 } : null;
    // 조수가 고른 밭·목초지·과수원 자리는 흙이 차지하지 않는다 — 흙 몸이 먼저 앉아 청한 밭이 서지 못했다(2026-11-15 명세 은행 lay-main-farm 밭 1 → 0). 자동 배치의 밭 자리는 붙들지 않는다(마당이 줄어든다).
    const askedLayout = codePlan && !codePlan.report.auto ? codePlan.layout : undefined;
    const askedPlots = [...(askedLayout?.fields ?? []).map((p) => ({ p, rx: 5, ry: 3 })), ...(askedLayout?.pastures ?? []).map((p) => ({ p, rx: 5, ry: 3 })), ...(askedLayout?.orchards ?? []).map((p) => ({ p, rx: 7, ry: 4 }))];
    const openEarth = (c: number): boolean => {
      if ((occ[c] !== FREE && !heldOpen.has(c)) || rampCells.has(c)) return false;
      const x = c % W, y = (c - x) / W;
      if (askedPlots.some(({ p, rx, ry }) => Math.abs(x - p.x) <= rx && Math.abs(y - p.y) <= ry)) return false;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        if (!inMap(x + dx, y + dy)) continue; const n = idx(x + dx, y + dy);
        if (lv[n] !== lv[c] || occ[n] === WATERC || occ[n] === KEEP || rampCells.has(n)) return false; // 절벽 끝·발치, 물가, 계단 옆구리는 풀로 남긴다
      }
      return y < 2 || lv[c - 2 * W] === lv[c];
    };
    if (gpt) {
      // 계단·다리·나루·울타리 문 곁 뼈대는 제자리(흙이 떠나지 않는다)
      const pinned = (c: number): boolean => {
        const x = c % W, y = (c - x) / W;
        for (let dy = -2; dy <= 2; dy += 1) for (let dx = -2; dx <= 2; dx += 1) { if (!inMap(x + dx, y + dy)) continue; const n = idx(x + dx, y + dy); if (rampCells.has(n) || occ[n] === KEEP || lv[n] !== lv[c] || keepRoad.has(n)) return true; }
        return false;
      };
      const plan = planCommons({ W, H, seed, g: gpt, free: openEarth, road: (c) => occ[c] === ROAD || occ[c] === PLAZAC, prop: (c) => occ[c] === PROP, level: (c) => lv[c]!,
        doors: doorFronts, work: workAt, houses: placedHouses.length, small: ground.rank === "hamlet", pinned, freeRoad: (c) => occ[c] === ROAD && !rampCells.has(c) && !keepRoad.has(c),
        // 배치가 마당 자리를 주면(layout.yard — 칸 목록이나 네모) 그 자리를 칠한다. 주지 않으면 흙 몸이 스스로 잡는다.
        yard: (codePlan?.layout as { yard?: { cells?: number[]; rect?: { x: number; y: number; w: number; h: number } } } | undefined)?.yard ?? null,
        ...(codePlan ? { paths: codePlan.paths.map((pth) => ({ cells: pth.cells, width: pth.width })) } : {}) });
      for (const c of plan.earth) occ[c] = ROAD;
      // 흙이 굽이쳐 떠난 길 자리는 풀밭으로 돌아가되 걸음 자리로 비워 둔다 — 나무·숲·밭이 앉으면 그 길로만 닿던 윗단 조각이 갇힌다
      for (const c of plan.bare) if (occ[c] === ROAD) occ[c] = CLEAR;
      earthUnder.push(...plan.under);
    }
  }
  // 읍의 장면은 안뜰 판석을 깔기 전에 자리를 잡는다 — 뒤에 잡으면 화단·좌판·화분이 안뜰을 다 차지한다. 판석은 장면 둘레와 밑으로 깔린다.
  // 읍의 포장 중심부(beodeulTownCore.ts): 성벽 안 전부(성벽이 없으면 광장 둘레 구획)를 안뜰 판석으로 덮고, 풀은 네모 화단으로만 남긴다 — 밭·숲이 자리를 잡기 전에.
  const courtUnder: number[] = [];
  if (ground.pavedCore && "mat" in spec.plaza) {
    const sq = squareBox(W, squareCells);
    const gl = sq ? lv[idx(sq.x0, sq.y0)]! : 0;
    const precinct = !wallLayout && sq ? townPrecinct(W, H, sq, squareCells, (c) => occ[c] === ROAD && lv[c] === gl, doorFronts) : null;
    const inside = (c: number): boolean => (wallLayout ? !wallLayout.inBand(c % W, Math.floor(c / W)) : !!precinct && lv[c] === gl && precinct.has(c));
    const openCourt = (c: number): boolean => {
      // 비워 둔 걸음 자리(문 앞 곁·시작 칸 둘레·장면 터)도 돌바닥으로 덮는다 — 안 덮으면 안뜰에 맨흙 네모가 남는다
      if ((occ[c] !== FREE && !heldOpen.has(c)) || rampCells.has(c)) return false;
      const x = c % W, y = (c - x) / W;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { if (!inMap(x + dx, y + dy)) return false; const n = idx(x + dx, y + dy); if (lv[n] !== lv[c] || occ[n] === WATERC || occ[n] === KEEP || occ[n] === POND_RING || rampCells.has(n)) return false; }
      return true;
    };
    const core = planTownCore({ W, H, seed, inside, open: openCourt, road: (c) => occ[c] === ROAD || occ[c] === PLAZAC, building: (c) => occ[c] === BLD, doors: doorFronts });
    for (const c of core.court) { occ[c] = PLAZAC; plazaCells.push(c); plazaSet.add(c); }
    // 중심부 안 건물·살림 소품 밑도 판석(지붕 귀퉁이 뒤로 풀이 비치지 않게) — 찍기 전에 깐다
    const courtSet = new Set(core.court);
    for (let c = 0; c < W * H; c += 1) if ((occ[c] === BLD || occ[c] === PROP) && !plazaSet.has(c) && [c - 1, c + 1, c - W, c + W, c + 2 * W, c - 2 * W].some((n) => courtSet.has(n) || courtUnder.includes(n))) courtUnder.push(c);
    for (let pass = 0; pass < 12; pass += 1) { const seenU = new Set(courtUnder); let grew = 0;
      for (let c = 0; c < W * H; c += 1) if ((occ[c] === BLD || occ[c] === PROP) && !plazaSet.has(c) && !seenU.has(c) && inside(c) && [c - 1, c + 1, c - W, c + W].some((n) => seenU.has(n))) { courtUnder.push(c); grew += 1; }
      if (!grew) break; }
    // 화단: 큰 자리에는 나무 한 그루, 작은 자리에는 덤불 — 남은 칸은 풀꽃
    const flowers = have(spec.decals).map(K).filter((k) => k.h === 1);
    for (const b of core.beds) {
      const pick = (ids: readonly string[]) => { const ks = have(ids).map(K).filter((k) => k.w <= b.w && k.h <= b.h); const top = Math.max(0, ...ks.map((k) => k.w * k.h)); return ks.filter((k) => k.w * k.h === top); };
      const pool = pick(spec.trees).length ? pick(spec.trees) : pick(spec.shrubs);
      if (pool.length) { const k = pool[lookHash(`bed|${seed}|${b.x}|${b.y}`) % pool.length]!; const x = b.x + ((b.w - k.w) >> 1), y = b.y + b.h - k.h; if (fits(k, x, y)) claim(k, x, y, PROP, false); }
      for (let j = 0; j < b.h; j += 1) for (let i = 0; i < b.w; i += 1) {
        if (!flowers.length || lookHash(`bedflower|${seed}|${b.x + i}|${b.y + j}`) % 5 > 1) continue;
        const k = flowers[lookHash(`bedkit|${seed}|${b.x + i}|${b.y + j}`) % flowers.length]!;
        if (i + k.w <= b.w && fits(k, b.x + i, b.y + j)) { claim(k, b.x + i, b.y + j, FIELD, false); for (let d = 0; d < k.w; d += 1) decalAt.add(idx(b.x + i + d, b.y + j)); }
      }
    }
    const onCourt = (v: number) => v === PLAZAC;
    for (const lamp of have(spec.plazaLamps).slice(0, 1)) { const k = K(lamp); for (const p of core.lamps) if (fits(k, p.x, p.y - k.h + 1, 0, onCourt)) claim(k, p.x, p.y - k.h + 1, PROP, false); }
    const pots = have(["bd-prop-planter_round", "bd-obj-barrel-closed", "bd-prop-door_pots", "bd-obj-crate-closed", "bd-prop-bench_wood", "bd-prop-flowerbox_long", "bd-obj-crate-sack"]).map(K);
    // 안뜰 살림: 넓은 안뜰에 좌판·수레·짐 더미 — 빈 돌바닥이 화면을 채우지 않게
    const wares = have([...spec.plazaRing, "bd-prop-goods_pile", "bd-prop-parasol_table", "bd-prop-table_mugs", "bd-prop-cloth_stand"]).map(K).filter((k) => k.w <= 3);
    if (wares.length) for (const p of core.goods) { const k = wares[lookHash(`ware|${seed}|${p.x}|${p.y}`) % wares.length]!; if (fits(k, p.x, p.y - k.h + 1, 0, onCourt)) claim(k, p.x, p.y - k.h + 1, PROP, false); }
    if (pots.length) for (const p of core.planters) { const k = pots[lookHash(`pot|${seed}|${p.x}|${p.y}`) % pots.length]!; if (fits(k, p.x, p.y - k.h + 1, 0, onCourt)) claim(k, p.x, p.y - k.h + 1, PROP, false); }
  }
  planStep("흙 마당");
  // ---------- 10. 바깥: 밭 → 숲 덩이 → 덤불·풀꽃 ----------
  // 늪: 마을이 선 땅(길·집·소품에서 2~4칸)만 진흙 섬으로 남기고 나머지는 물. 물가 한 줄은 이끼 늪(막힘).
  if (spec.feature === "bog" && spec.pond) {
    const dist = new Int16Array(W * H).fill(99); const q: number[] = [];
    for (let c = 0; c < W * H; c += 1) if (occ[c] !== FREE && occ[c] !== POND_RING) { dist[c] = 0; q.push(c); }
    for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]] as const) { if (!inMap(x + dx, y + dy)) continue; const n = idx(x + dx, y + dy); if (dist[n]! > dist[c]! + 1) { dist[n] = dist[c]! + 1; q.push(n); } } }
    const ph = rand() * 6.28, ph2 = rand() * 6.28;
    // 부드러운 값 잡음(5칸 격자 이중선형) — 길에서 같은 거리로만 물가를 그으면 곧은 길을 따라 곧은 물가·네모 물이 됐다(ab10 늪 「물이 네모」).
    // 물가가 들쭉날쭉 들어오고 나가며, 넓은 물 안에는 진흙 둔덕 섬이 선다.
    const gs = 5, gw = Math.ceil(W / gs) + 2, gh = Math.ceil(H / gs) + 2;
    const grid = (): Float32Array => { const g = new Float32Array(gw * gh); for (let i = 0; i < g.length; i += 1) g[i] = rand() * 2 - 1; return g; };
    const g1 = grid(), g2 = grid();
    const noise = (g: Float32Array, x: number, y: number) => { const fx = x / gs, fy = y / gs, ix = Math.floor(fx), iy = Math.floor(fy), tx = fx - ix, ty = fy - iy;
      const v = (i: number, j: number) => g[j * gw + i]!; const sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty);
      return (v(ix, iy) * (1 - sx) + v(ix + 1, iy) * sx) * (1 - sy) + (v(ix, iy + 1) * (1 - sx) + v(ix + 1, iy + 1) * sx) * sy; };
    for (let c = 0; c < W * H; c += 1) {
      if (occ[c] !== FREE || lv[c]! > 0) continue; const x = c % W, y = (c - x) / W; // 마른 둔덕(높은 단)은 늪물이 되지 않는다
      // 넓은 물 가운데의 진흙 둔덕 섬(길에서 7칸 넘게 떨어진 곳만 — 마을 땅과 붙지 않게)
      if (dist[c]! > 7 && noise(g2, x, y) > 0.42) continue;
      const reach = 3 + 1.0 * Math.sin(x / 4.3 + ph) * Math.cos(y / 3.7 + ph2) + 2.6 * noise(g1, x, y);
      if (dist[c]! > reach + 0.8) { occ[c] = WATERC; pondCells.push(c); surfaceAt.set(c, spec.pond.water); }
      else if (dist[c]! > reach - 0.4) { occ[c] = WATERC; surfaceAt.set(c, spec.pond.ring!); bogRing.add(c); }
    }
  }
  const distRoad = new Int16Array(W * H).fill(99);
  { const q: number[] = []; for (let c = 0; c < W * H; c += 1) if (occ[c] !== FREE && occ[c] !== POND_RING && occ[c] !== FIELD && occ[c] !== CLEAR) { distRoad[c] = 0; q.push(c); }
    for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { const n = idx(x + dx, y + dy); if (inMap(x + dx, y + dy) && distRoad[n]! > distRoad[c]! + 1) { distRoad[n] = distRoad[c]! + 1; q.push(n); } } } }
  // 물 위 소품(배·얼음 구멍·오리)
  if (spec.workOnWater?.length) {
    const pool = have(spec.workOnWater); let n = 0;
    for (let t = 0; t < 200 && n < (theme === "coast" ? 6 : 4) && pool.length; t += 1) {
      const k = K(choice(pool)); const x = ri(1, W - k.w - 1), y = ri(1, H - k.h - 1);
      let ok = true;
      // 물 칸 위에만, 둘레 1칸도 물(물가에 붙지 않게)
      for (let j = -1; j <= k.h && ok; j += 1) for (let i = -1; i <= k.w; i += 1) { const v = at(x + i, y + j); if ((v !== WATERC && v !== 255) || onWater.has(idx(x + i, y + j))) { ok = false; break; } }
      if (!ok) continue;
      // 물 위 소품 칸은 물로 남긴다(소품 칸으로 덮으면 1층이 풀밭으로 칠해지고 둘레에 물가 둑이 생겼다) — 겹침은 onWater 로 막는다
      stamps.push({ kit: k.id, x, y, record: false }); for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) onWater.add(idx(x + i, y + j)); n += 1;
    }
    // 마당 먼저 배치의 늪 마을: 집이 한 섬에 모여 물뿐인 화면(20×15 창)이 남는다(탐침 늪 두 판: 빈 창 6 → 26) — 그런 창마다 물 위 소품 하나.
    if (codePlan?.layout.yard && theme === "swamp" && pool.length) {
      const seen = (c: number) => occ[c] === BLD || occ[c] === PROP || onWater.has(c);
      for (const e of emptyWindows({ W, H, used: seen })) {
        let filled = false; for (let j = 0; j < 15 && !filled; j += 1) for (let i = 0; i < 20; i += 1) if (seen(idx(e.x + i, e.y + j))) { filled = true; break; }
        for (let t = 0; t < 40 && !filled; t += 1) {
          const k = K(choice(pool)); const x = e.x + ri(1, 19 - k.w), y = e.y + ri(1, 14 - k.h);
          let ok = true;
          for (let j = -1; j <= k.h && ok; j += 1) for (let i = -1; i <= k.w; i += 1) { const v = at(x + i, y + j); if ((v !== WATERC && v !== 255) || onWater.has(idx(x + i, y + j))) { ok = false; break; } }
          if (!ok) continue;
          stamps.push({ kit: k.id, x, y, record: false }); for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) onWater.add(idx(x + i, y + j)); filled = true;
        }
      }
    }
  }

  // 쓰임 덩이 마당 자리(options.yard): 밭·숲보다 먼저. 한 단 FREE 사각형이고, 테두리 바깥 한 칸이 길에 닿을수록·가운데에 가까울수록 좋다.
  if (options.yard) {
    // 큰 자리부터, 없으면 dress_village_quarter 의 줄인 마당 크기(가로 −3·세로 −2, −6·−3)에 맞춰 줄여 찾는다.
    for (const [dw, dh] of [[0, 0], [3, 2], [6, 3]] as const) {
      const yw = Math.min(W - 2, options.yard.w - dw), yh = Math.min(H - 2, options.yard.h - dh);
      let best: { x: number; y: number; s: number } | null = null;
      for (let y = 1; y + yh < H - 1; y += 1) for (let x = 1; x + yw < W - 1; x += 1) {
        const l0 = lv[idx(x, y)] ?? 0; let ok = true;
        for (let j = 0; j < yh && ok; j += 1) for (let i = 0; i < yw; i += 1) { const c = idx(x + i, y + j); if (occ[c] !== FREE || (lv[c] ?? 0) !== l0) { ok = false; break; } }
        if (!ok) continue;
        let road = 0;
        for (let i = 0; i < yw; i += 1) { if (occ[idx(x + i, y - 1)] === ROAD) road += 1; if (occ[idx(x + i, y + yh)] === ROAD) road += 1; }
        for (let j = 0; j < yh; j += 1) { if (occ[idx(x - 1, y + j)] === ROAD) road += 1; if (occ[idx(x + yw, y + j)] === ROAD) road += 1; }
        const sc = Math.min(road, 12) * 4 - Math.hypot(x + yw / 2 - W / 2, y + yh / 2 - H / 2) * 0.4 + rand();
        if (!best || sc > best.s) best = { x, y, s: sc };
      }
      if (!best) continue;
      for (let j = 0; j < yh; j += 1) for (let i = 0; i < yw; i += 1) occ[idx(best.x + i, best.y + j)] = CLEAR;
      break;
    }
  }
  // 자동 배치의 마당·길가 앞마당은 밭·숲·덤불이 앉지 않는 빈 터로 남긴다(바닥을 칠하는 쪽은 codePlan.layout.yard 를 읽는다)
  if (codePlan?.layout.yard) for (const c of codePlan.layout.yard.cells) if (occ[c] === FREE) occ[c] = CLEAR;
  // 한 귀퉁이가 설 땅(beodeulObjectSets 5번 «한 귀퉁이» 의 자: 8×6 창에 빈 칸이 마흔넷 이상이고 그 안에 길·광장에 맞닿은 빈 칸이 있다)의 창 목록.
  // gone = 곧 막힐 칸. 숲이 먼저인 마을에서 숲 덩이와 «남은 땅의 쓰임» 밭이 그런 창을 하나는 남기게 하는 데 쓴다(아래 keepCorner).
  const cornerRooms = (gone?: (c: number) => boolean, first = false): number[] => {
    const S = W + 1, free = new Int32Array(S * (H + 1)), road = new Int32Array(S * (H + 1));
    for (let y = 0; y < H; y += 1) for (let x = 0; x < W; x += 1) {
      const c = idx(x, y), f = occ[c] === FREE && !rampCells.has(c) && !gone?.(c);
      const r = f && [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => { const v = at(x + dx!, y + dy!); return v === ROAD || v === PLAZAC; });
      free[(y + 1) * S + x + 1] = (f ? 1 : 0) + free[y * S + x + 1]! + free[(y + 1) * S + x]! - free[y * S + x]!;
      road[(y + 1) * S + x + 1] = (r ? 1 : 0) + road[y * S + x + 1]! + road[(y + 1) * S + x]! - road[y * S + x]!;
    }
    const sum = (a: Int32Array, x: number, y: number) => a[(y + 6) * S + x + 8]! - a[y * S + x + 8]! - a[(y + 6) * S + x]! + a[y * S + x]!;
    const out: number[] = [];
    for (let y = 2; y + 6 < H - 2; y += 1) for (let x = 2; x + 8 < W - 2; x += 1) if (sum(free, x, y) >= 44 && sum(road, x, y) >= 1) { out.push(idx(x, y)); if (first) return out; }
    return out;
  };
  let keepCorner = false;
  let fields = 0;
  let lateFields = 0; // 숲이 선 뒤 남은 땅에 더 놓은 밭(아래 «남은 땅의 쓰임»)
  // 훑어 놓는 밭(숲이 먼저인 마을): 집을 마당가로 모으면 남는 빈 땅이 길·기물·굴 자리 사이로 잘게 갈려, 난수로 찍은 네모는 거의 맞지 않는다
  // (장터 마을 씨앗 43: 맵 어디든 137번 찍어 0번). 빈 평평한 네모를 모두 훑어 가장 좋은 자리에 울타리 밭을 놓는다 — 건물만 홀로 선 단(탑집 하나에 맨 잔디인 윗단)이 먼저,
  // 그다음 다른 밭에서 멀고 길에서 가까운 자리. 울타리 문에서 길까지 걸어갈 수 있는 자리에만 선다(planFence). 난수 줄을 쓰지 않는다.
  const scanField = (win?: { x: number; y: number }, byHouse = false): boolean => { // win = 볼 것 없는 화면(20×15 창)의 왼쪽 위 — 그 창 안에만 놓는다 · byHouse = 숲 앞에 놓는 한 뙈기(작게, 집 가까이)
    if (!spec.field || !fenced) return false;
    const side4 = [[1, 0], [-1, 0], [0, 1], [0, -1]] as const;
    const dF = new Int16Array(W * H).fill(99), dB = new Int16Array(W * H).fill(99); const qF: number[] = [], qB: number[] = [];
    const withField = new Set<number>(), withBld = new Set<number>();
    for (let c = 0; c < W * H; c += 1) { const v = occ[c]!; if (v === FIELD || v === FENCE) { dF[c] = 0; qF.push(c); withField.add(lv[c]!); } else if (v === BLD) { dB[c] = 0; qB.push(c); withBld.add(lv[c]!); } }
    for (const [d, q] of [[dF, qF], [dB, qB]] as const) for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W; if (d[c]! >= 20) continue;
      for (const [dx, dy] of side4) { const n = idx(x + dx, y + dy); if (inMap(x + dx, y + dy) && d[n]! > d[c]! + 1) { d[n] = d[c]! + 1; q.push(n); } } }
    const cands: { x: number; y: number; w: number; h: number; s: number }[] = [];
    // 볼 것 없는 화면을 채울 때는 세 칸 텃밭까지 본다(굴 입구 자리와 길 사이 다섯 칸 폭 땅)
    for (const [w, h] of (win ? [[7, 4], [6, 4], [5, 3], [4, 3], [3, 3]] : byHouse ? [[5, 3], [4, 3]] : [[7, 4], [6, 4], [5, 3], [4, 3]]) as readonly (readonly [number, number])[]) {
      for (let y = 1; y + h < H - 1; y += 1) for (let x = 1; x + w < W - 1; x += 1) {
        const m = idx(x + (w >> 1), y + (h >> 1)), L = lv[m]!;
        if (dF[m]! < (win ? 4 : 6)) continue;
        if (win && (x < win.x || y < win.y || x + w > win.x + 20 || y + h > win.y + 15)) continue;
        let ok = true;
        for (let j = -1; j <= h && ok; j += 1) for (let i = -1; i <= w; i += 1) { const c = idx(x + i, y + j); if (occ[c] !== FREE || lv[c] !== L || rampCells.has(c)) { ok = false; break; } }
        if (!ok) continue;
        const lonely = withBld.has(L) && !withField.has(L) && dB[m]! <= 14;
        cands.push({ x, y, w, h, s: byHouse ? -dB[m]! - Math.min(distRoad[m]!, 20) * 0.4 + w * h * 0.15 : Math.min(dF[m]!, 16) + (lonely ? 12 : 0) - Math.min(distRoad[m]!, 20) * 0.4 + w * h * 0.15 });
      }
    }
    cands.sort((a, b) => b.s - a.s || a.y - b.y || a.x - b.x);
    const crops = have(spec.field.decals ?? []);
    // 밭 울타리가 걷던 땅을 끊으면 안 된다(탐침 언덕 씨앗 11: 훑어 놓은 밭이 단의 목을 막아 못 닿는 윗단 칸이 20 에서 161 이 됐다) —
    // 길에서 걸어 닿던 칸(빈 땅·비워 둔 땅·길, 단은 오르막으로만) 가운데 그 네모를 막은 뒤 못 닿게 되는 칸이 열둘을 넘는 자리는 건너뛴다.
    const walkable = (c: number) => { const v = occ[c]!; return v === FREE || v === CLEAR || v === ROAD || v === PLAZAC || v === POND_RING || v === NOOK; };
    const reach = (bx0: number, by0: number, bx1: number, by1: number): Uint8Array => {
      const seen = new Uint8Array(W * H), q: number[] = [];
      for (let c = 0; c < W * H; c += 1) if (occ[c] === ROAD) { seen[c] = 1; q.push(c); }
      for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W;
        for (const [dx, dy] of side4) { const nx = x + dx, ny = y + dy; if (!inMap(nx, ny) || (nx >= bx0 && nx <= bx1 && ny >= by0 && ny <= by1)) continue; const n = idx(nx, ny);
          if (seen[n] || !walkable(n) || !trustStep(x, y, nx, ny)) continue; seen[n] = 1; q.push(n); } }
      return seen;
    };
    const open0 = reach(-1, -1, -1, -1);
    const rooms = keepCorner ? cornerRooms() : [];
    // 그 네모(울타리까지)가 막아도 한 귀퉁이 창이 남는가 — 네모와 안 겹치는 창이 있으면 바로 참, 없으면 다시 센다
    const leavesCorner = (p: { x: number; y: number; w: number; h: number }): boolean => !rooms.length
      || rooms.some((r) => { const rx = r % W, ry = (r - rx) / W; return rx > p.x + p.w || rx + 7 < p.x - 1 || ry > p.y + p.h || ry + 5 < p.y - 1; })
      || cornerRooms((c) => { const x = c % W, y = (c - x) / W; return x >= p.x - 1 && x <= p.x + p.w && y >= p.y - 1 && y <= p.y + p.h; }, true).length > 0;
    for (const p of cands.slice(0, 600)) {
      const after = reach(p.x - 1, p.y - 1, p.x + p.w, p.y + p.h); let lost = 0;
      for (let c = 0; c < W * H && lost <= 12; c += 1) if (open0[c] && !after[c]) { const x = c % W, y = (c - x) / W; if (x < p.x - 1 || x > p.x + p.w || y < p.y - 1 || y > p.y + p.h) lost += 1; }
      if (lost > 12 || !leavesCorner(p)) continue; // 울타리 문이 길에 닿는 첫 자리 — 앞 스물넷만 보면 탑집 곁 후보가 모두 문을 못 내 남은 땅이 비었다(산골 씨앗 25)
      if (!planFence(p.x - 1, p.y - 1, p.x + p.w, p.y + p.h, (c) => distRoad[c]!)) continue;
      const crop = crops.length ? crops[lookHash(`plot|${seed}|${p.x}|${p.y}`) % crops.length]! : null;
      for (let j = 0; j < p.h; j += 1) for (let i = 0; i < p.w; i += 1) {
        if ((i === 0 || i === p.w - 1) && (j === 0 || j === p.h - 1)) continue; // 네 귀퉁이는 풀(둥근 울타리 모서리)
        const c = idx(p.x + i, p.y + j); occ[c] = FIELD;
        if (spec.field.sample) surfaceAt.set(c, spec.field.sample);
        if (crop) { stamps.push({ kit: crop, x: p.x + i, y: p.y + j, record: false }); decalAt.add(c); }
      }
      fields += 1; return true;
    }
    return false;
  };
  if (spec.field) {
    // 풀밭 마을의 높은 단(오르막·윗길을 낸 곳)은 밭 자리 — 그 단 안에서 먼저 두 번까지 고른다(단 위의 쓰임). 나머지는 예전처럼 맵 전체에서.
    const upperTries: { cells: number[]; climb: Climb }[] = fenced ? climbs.map((cl) => ({ cells: cl.cells, climb: cl })) : [];
    let upperLeft = upperTries.length ? 40 * upperTries.length : 0;
    // 숲속 빈터 마을은 밭을 둘까지 — 나머지 땅은 숲이 맡는다
    const fieldCap = denseWoods ? 2 : bodyNear ? 6 : 5;
    const fieldPts = (codePlan?.layout.fields ?? []).flatMap((p) => [p, { x: p.x + ri(-3, 3), y: p.y + ri(-2, 2) }, { x: p.x + ri(-4, 4), y: p.y + ri(-3, 3) }]);
    let fieldFromLayout = 0;
    // 숲이 먼저인 마을(bodyNear): 집 곁(마을 몸 안)에 작은 밭을 먼저 놓고, 그래도 다섯에 못 미치면 고리 뒤에서 맵의 남은 빈 땅을 훑어 채운다(scanField) —
    // 몸 안에서만 고르자 30판의 밭이 85 에서 52 로 줄고 윗단은 탑집 하나에 맨 잔디였다(2026-11-15 감독). 울타리가 없는 마을은 예전처럼 맵 어디든 난수로 찍는다.
    let bodyLeft = bodyNear ? 400 : 0;
    for (let t = 0; t < (bodyNear ? 400 : 0) + 140 + upperLeft + fieldPts.length && fields < fieldCap + upperTries.length; t += 1) {
      const ut = upperLeft > 0 ? upperTries[upperLeft % upperTries.length]! : null;
      const fp = bodyNear && ut ? undefined : fieldFromLayout < (codePlan?.layout.fields?.length ?? 0) ? fieldPts.shift() : undefined;
      const small = !!bodyNear && !ut && (!!fp || bodyLeft > 0); // 마을 몸 안의 밭은 작게 여럿
      const fw = small ? ri(4, 6) : ri(5, 9), fh = small ? ri(3, 4) : ri(3, 5);
      if (ut && ut.climb.use.filter((u) => u === "밭").length >= 2) { upperLeft -= 1; continue; }
      let x: number, y: number;
      if (ut) { upperLeft -= 1; const c = ut.cells[Math.floor(rand() * ut.cells.length)]!; x = (c % W) - Math.floor(fw / 2); y = Math.floor(c / W) - Math.floor(fh / 2); if (x < 1 || y < 1 || x + fw >= W || y + fh >= H) continue; }
      else if (fp) { x = fp.x - Math.floor(fw / 2); y = fp.y - Math.floor(fh / 2); if (x < 1 || y < 1 || x + fw >= W || y + fh >= H) continue; }
      else if (bodyCells && bodyLeft > 0) { bodyLeft -= 1; if (fields >= fieldCap || !bodyCells.length) { bodyLeft = 0; continue; } const c = bodyCells[ri(0, bodyCells.length - 1)]!; x = (c % W) - (fw >> 1); y = Math.floor(c / W) - (fh >> 1); if (x < 1 || y < 1 || x + fw >= W || y + fh >= H) continue; }
      else { if (fields >= fieldCap || (bodyNear && fenced) || (codePlan && !codePlan.report.auto)) break; x = ri(1, W - fw - 1); y = ri(1, H - fh - 1); }
      if (small && !bodyNear![idx(x + (fw >> 1), y + (fh >> 1))]) continue;
      let ok = true;
      for (let j = -1; j <= fh && ok; j += 1) for (let i = -1; i <= fw; i += 1) { const v = at(x + i, y + j); if (v !== FREE && v !== 255) { ok = false; break; } }
      if (ok && hasTerrain) { const fl: number[] = []; for (let j = -1; j <= fh; j += 1) for (let i = -1; i <= fw; i += 1) if (inMap(x + i, y + j)) fl.push(idx(x + i, y + j)); ok = flatCells(fl); }
      if (!ok) continue;
      // 모서리 한두 칸을 깎아 네모 판을 피한다(울타리를 두르는 밭은 아래에서 네 귀퉁이만 — 둥근 울타리 모서리에 맞춘다)
      const cut = new Set<number>(); for (const [cx, cy] of [[x, y], [x + fw - 1, y], [x, y + fh - 1], [x + fw - 1, y + fh - 1]] as const) if (rand() < 0.5) cut.add(idx(cx, cy));
      // 풀밭 마을의 밭은 울타리를 두르고 문까지 걸어갈 수 있어야 한다 — 문 자리를 못 찾으면(오를 길 없는 단·갇힌 골) 밭을 두지 않는다
      // 울타리는 모서리가 둥글다(2026-10-11) — 밭도 네 귀퉁이 칸을 풀로 남겨 네모 귀퉁이가 둥근 울타리 곡선 밖으로 비어져 보이지 않게
      if (fenced) { if (!planFence(x - 1, y - 1, x + fw, y + fh, (c) => distRoad[c]!)) continue; cut.clear(); for (const [cx, cy] of [[x, y], [x + fw - 1, y], [x, y + fh - 1], [x + fw - 1, y + fh - 1]] as const) cut.add(idx(cx, cy)); }
      // 포도밭 키트는 제 울타리(위층)를 가진 작은 밭이라 울타리 두른 밭 안에 넣으면 울타리가 겹치고 안이 ㄱ자로 빈다 — 울타리 밭에는 쓰지 않는다
      if (!fenced && spec.field.kit && kitIndex.has(spec.field.kit) && fw >= K(spec.field.kit).w && fh >= K(spec.field.kit).h && rand() < 0.5) {
        const k = K(spec.field.kit); claim(k, x, y, FIELD, false);
      } else {
        for (let j = 0; j < fh; j += 1) for (let i = 0; i < fw; i += 1) {
          const c = idx(x + i, y + j); if (cut.has(c)) continue; occ[c] = FIELD;
          if (spec.field.sample) surfaceAt.set(c, spec.field.sample);
        }
        if (spec.field.decals?.length) { const d = choice(have(spec.field.decals)); for (let j = 0; j < fh; j += 1) for (let i = 0; i < fw; i += 1) if (!cut.has(idx(x + i, y + j))) { stamps.push({ kit: d, x: x + i, y: y + j, record: false }); decalAt.add(idx(x + i, y + j)); } }
      }
      fields += 1; if (ut) ut.climb.use.push("밭");
      if (fp) { fieldFromLayout += 1; const want = codePlan!.layout.fields!; const k = want.findIndex((w) => Math.abs(w.x - fp.x) <= 4 && Math.abs(w.y - fp.y) <= 3); if (k >= 0) for (let i = fieldPts.length - 1; i >= 0; i -= 1) if (Math.abs(fieldPts[i]!.x - want[k]!.x) <= 4 && Math.abs(fieldPts[i]!.y - want[k]!.y) <= 3) fieldPts.splice(i, 1); }
      cluster(spec.field.edge, x + fw + 1, y + fh - 1, 1, 1);
    }
    // 집 곁에 밭이 하나도 안 섰으면 숲이 서기 전에 맵의 남은 빈 땅을 훑어 작은 밭 한 뙈기를 건물 가장 가까이에 놓는다 — 숲이 땅을 다 쓰고 나면 밭이 하나도 없는 마을이 남았다(강가 씨앗 8 · 산골 씨앗 23).
    // 나머지는 숲이 선 뒤에 놓는다(아래 «남은 땅의 쓰임») — 숲보다 먼저 다섯까지 채우면 탐침 30판의 숲이 4,492 에서 4,061칸, 둘까지면 4,310칸으로 준다(기준 4,443).
    if (bodyNear && !denseWoods && !fields) scanField(undefined, true);
  }
  // 목초지(2026-10-30 「빈 단에 쓰임을 — 코드가 아니라 조수가 고른 자리로」): 울타리 두른 풀밭에 양 몇 마리·짚가리. 풀밭 마을만(울타리 조각).
  let pastureCount = 0;
  let orchardCount = 0, roadPropCount = 0;
  const houseRepeatNote = (): string => {
    const cnt = new Map<string, number>(); for (const h of placedHouses) cnt.set(h.id, (cnt.get(h.id) ?? 0) + 1);
    const rep = [...cnt].filter(([, n]) => n >= 2).sort((a, b) => b[1] - a[1]);
    const byW = new Map<string, number>(); for (const h of placedHouses) { const w = kitIndex.get(h.id)?.w ?? 0; const k = w <= 4 ? "small" : w <= 6 ? "medium" : "large"; byW.set(k, (byW.get(k) ?? 0) + 1); }
    const top = [...byW].sort((a, b) => b[1] - a[1])[0];
    // kind 를 섞어 달라 했는데 지붕 무리(roofs)에 그 크기 그림이 없으면 「kind 를 섞어라」는 틀린 조언이다(2026-10-30 실조수 opus: 청회색 지붕 무리는 폭 4 집뿐, medium·large 요청이 작은 집으로)
    const missing = missingHouseKinds.size ? ` · 요청한 집 크기 ${[...missingHouseKinds].join("·")} 그림이 이 지붕 무리에 없어 작은 집으로 대신했다 — 큰 집이 필요하면 hints.roofs 를 비우거나 바꿔 다시 부른다` : "";
    const same = missing || (top && placedHouses.length >= 4 && top[1] >= placedHouses.length * 0.7 ? ` · 집 ${placedHouses.length}채 중 ${top[1]}채가 ${top[0]} 크기 — 비슷한 집이 늘어서 보인다, layout.houses[].kind 를 섞는다` : "");
    if ((!rep.length || placedHouses.length < 3)) return same;
    return same + ` · 같은 집 그림 반복 ${rep.slice(0, 3).map(([id, n]) => `${id.replace(/^bd-(house-)?/, "")}×${n}`).join(", ")}(그림 ${cnt.size}종) — 다르게 하려면 layout.houses[].kind 를 small·medium·large 로 섞어 다시 부른다`;
  };
  if (fenced && codePlan?.layout.pastures?.length) {
    const sheep = have(["bd-pick-coast-cliff-road-sheep-a", "bd-pick-coast-cliff-road-sheep-b"]), hay = have(["bd-pick-coast-cliff-road-haystack", "bd-pick-riverside-mill-haystack"]);
    for (const p of codePlan.layout.pastures) for (let t = 0; t < 14; t += 1) {
      const pw = ri(7, 9), ph = ri(4, 5);
      const x = p.x - Math.floor(pw / 2) + (t ? ri(-3, 3) : 0), y = p.y - Math.floor(ph / 2) + (t ? ri(-2, 2) : 0);
      if (x < 2 || y < 2 || x + pw >= W - 2 || y + ph >= H - 2) continue;
      const cells: number[] = []; let ok = true;
      for (let j = -1; j <= ph && ok; j += 1) for (let i = -1; i <= pw; i += 1) { const c = idx(x + i, y + j); if (occ[c] !== FREE) { ok = false; break; } cells.push(c); }
      if (!ok || !flatCells(cells)) continue;
      if (!planFence(x - 1, y - 1, x + pw, y + ph, (c) => distRoad[c]!)) continue;
      if (sheep.length) cluster(sheep, x + pw / 2, y + ph / 2 + 0.5, ri(2, 4), Math.max(1, (pw - 3) / 2));
      if (hay.length) cluster(hay, x + 1.5, y + ph - 1, 1, 0.5);
      for (let j = 0; j < ph; j += 1) for (let i = 0; i < pw; i += 1) { const c = idx(x + i, y + j); if (occ[c] === FREE) occ[c] = CLEAR; }
      pastureCount += 1; break;
    }
  }
  // 과수원·길가 소품(2026-10-30 3판 「들판의 빈 풀밭」): 조수가 고른 자리에 과수원(둥근 나무 3×3 를 4칸 간격 3열×2줄, 길까지 걸어갈 수 있으면 울타리)과
  // 가까운 길 옆 소품 무더기(수레·상자·건초·장작·이정표·벤치). 코드가 빈 땅을 골라 채우지 않는다 — 자리는 조수가 준다.
  if (codePlan?.layout.orchards?.length) {
    // 3×3 둥근 나무를 4칸 간격으로(2×2 나무는 덤불로 읽혔다 — r12 들판)
    const trees = have(["bd-tree-03a8f7", "bd-tree-3e8732", "bd-tree-a80c85", "bd-tree-7ecdb8"]);
    // 크기는 3열×2줄(12×7)부터 2열×1줄(8×3)까지 줄여 가며, 자리는 조수가 준 곳에서 점점 넓게 찾는다(좁은 단·띠 경계를 걸치면 안 된다)
    const SIZES: [number, number, number, number][] = [[12, 7, 3, 2], [8, 7, 2, 2], [12, 3, 3, 1], [8, 3, 2, 1]];
    const RING: [number, number][] = []; for (let dy = -8; dy <= 8; dy += 1) for (let dx = -8; dx <= 8; dx += 1) RING.push([dx, dy]);
    RING.sort((a, b) => Math.hypot(a[0], a[1] * 1.3) - Math.hypot(b[0], b[1] * 1.3));
    if (trees.length) for (const p of codePlan.layout.orchards) for (let t = 0; t < SIZES.length * RING.length; t += 1) {
      const [pw, ph, cols, rowsN] = SIZES[Math.floor(t / RING.length)]!, [ox, oy] = RING[t % RING.length]!;
      const x = p.x - Math.floor(pw / 2) + ox, y = p.y - Math.floor(ph / 2) + oy;
      if (x < 2 || y < 2 || x + pw >= W - 2 || y + ph >= H - 2) continue;
      const cells: number[] = []; let ok = true;
      for (let j = -1; j <= ph && ok; j += 1) for (let i = -1; i <= pw; i += 1) { const c = idx(x + i, y + j); if (occ[c] !== FREE) { ok = false; break; } cells.push(c); }
      if (!ok || !flatCells(cells)) continue;
      // 울타리는 두르지 않는다(4판 ab23 판정 「울타리 안에 나무만 있어 쓸모없음」 — 울타리가 나무를 가둔 빈 우리로 읽혔다). 줄지은 나무 사이에 사과 상자를 둬 과수원으로 읽히게 한다.
      const tk = K(choice(trees)); let n = 0;
      for (let j = 0; j < rowsN; j += 1) for (let i = 0; i < cols; i += 1) { const tx = x + 1 + i * 4, ty = y + j * 4; if (fits(tk, tx, ty, 0)) { claim(tk, tx, ty, PROP, false); n += 1; } }
      const crates = have(["bd-prop-crate_apple"]);
      if (n && crates.length) { const ck = K(crates[0]!); let put = 0;
        for (let j = ph - 1; j >= 0 && put < Math.min(2, cols - 1); j -= 1) for (let i = 0; i < pw && put < Math.min(2, cols - 1); i += 1) { const cxx = x + i, cyy = y + j; if ((i % 4) === 0 && fits(ck, cxx, cyy, 0)) { claim(ck, cxx, cyy, PROP, false); put += 1; i += 4; } } }
      for (let j = 0; j < ph; j += 1) for (let i = 0; i < pw; i += 1) { const c = idx(x + i, y + j); if (occ[c] === FREE) occ[c] = CLEAR; }
      if (n) orchardCount += 1; break;
    }
  }
  // 빈 땅의 쓰임(beodeulLandUse.ts): 건물도 기물도 밭도 울타리도 없는 화면(20×15 창)에 울타리 두른 밭을 하나씩 — 바닥과 울타리만, 기물은 놓지 않는다.
  // 시골 마을(흙 몸을 깐 마을)만, 자리를 스스로 잡는 배치만(조수가 자리를 준 마을에는 코드가 빈 땅을 골라 채우지 않는다). 숲속 빈터 마을은 숲이 맡는다.
  // 울타리 문에서 길까지 걸어갈 수 있는 자리에만 선다(planFence) — 길이 안 닿는 귀퉁이는 숲이 덮는다. 난수 줄을 쓰지 않는다(뒤따르는 숲·덤불 자리가 밀리지 않게).
  let landPlots = 0;
  if (fenced && ground.commons && spec.field && !denseWoods && (!codePlan || codePlan.report.auto)) {
    const usedCell = (c: number) => { const v = occ[c]!; return v === BLD || v === PROP || v === FENCE || (v === FIELD && !decalAt.has(c)); };
    const crops = have(spec.field.decals ?? []);
    for (let round = 0; round < 6; round += 1) {
      const plots = planLandPlots({ W, H, seed: seed + round, used: usedCell, free: (c) => occ[c] === FREE && !rampCells.has(c) });
      let laid = false;
      for (const p of plots) {
        const cells: number[] = []; for (let j = -1; j <= p.h; j += 1) for (let i = -1; i <= p.w; i += 1) cells.push(idx(p.x + i, p.y + j));
        if (!flatCells(cells) || !planFence(p.x - 1, p.y - 1, p.x + p.w, p.y + p.h, (c) => distRoad[c]!)) continue;
        const crop = crops.length ? crops[lookHash(`plot|${seed}|${p.x}|${p.y}`) % crops.length]! : null;
        for (let j = 0; j < p.h; j += 1) for (let i = 0; i < p.w; i += 1) {
          if ((i === 0 || i === p.w - 1) && (j === 0 || j === p.h - 1)) continue; // 네 귀퉁이는 풀(둥근 울타리 모서리)
          const c = idx(p.x + i, p.y + j); occ[c] = FIELD;
          if (spec.field.sample) surfaceAt.set(c, spec.field.sample);
          if (crop) { stamps.push({ kit: crop, x: p.x + i, y: p.y + j, record: false }); decalAt.add(c); }
        }
        landPlots += 1; fields += 1; laid = true; break;
      }
      if (!laid) break;
    }
  }
  if (codePlan?.layout.props?.length) {
    const pool = theme === "snow" ? ["bd-pick-snowfield-fishcrates", "bd-pick-snowfield-bench", "bd-out-woodpile", "bd-out-signpost", "bd-pick-snowfield-lamp"]
      : theme === "desert" ? ["bd-prop-crate_apple", "bd-prop-veg_cart", "bd-out-signpost", "bd-pick-walled-market-hay-bales"]
      : ["bd-prop-veg_cart", "bd-prop-flower_cart", "bd-out-hay-barrels", "bd-out-woodpile", "bd-out-signpost", "bd-prop-bench_wood", "bd-prop-crate_apple", "bd-prop-crate_cabbage", "bd-pick-riverside-mill-flour-cart"];
    for (const p of codePlan.layout.props) {
      let best = -1, bd = Infinity;
      for (let y = Math.max(1, p.y - 8); y <= Math.min(H - 2, p.y + 8); y += 1) for (let x = Math.max(1, p.x - 8); x <= Math.min(W - 2, p.x + 8); x += 1) {
        const c = idx(x, y); if (occ[c] !== FREE) continue;
        if (![[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => at(x + dx!, y + dy!) === ROAD)) continue;
        const d = Math.hypot(x - p.x, y - p.y); if (d < bd) { bd = d; best = c; }
      }
      if (best < 0) continue;
      if (cluster(pool, best % W, Math.floor(best / W), ri(2, 3), 1.4) > 0) roadPropCount += 1;
    }
  }
  // 새 종류 기물(2026-11-14, beodeulObjectSets.ts): 풀밭 마을(강가·포구)에 그 게임의 살림·장터·일터·물가·물 위·들·바위·한 귀퉁이 물건을 놓는다.
  // 집·밭·길가 소품이 앉은 뒤, 숲이 서기 전 — 자리 검사는 위의 것 그대로(빈 땅·한 단·문 앞). 게임 열쇠가 없으면 아무것도 놓지 않는다.
  // 숲이 먼저인 마을(keyedLast)은 숲과 «남은 땅의 쓰임» 밭이 선 뒤에 놓는다: 그 밭은 숲이 남긴 땅에 놓이는데 숲 자리는 먼저 앉은 기물을 비켜 서므로,
  // 열쇠가 고르는 기물이 숲보다 먼저 앉으면 밭과 울타리 문 앞 골목(1층 바닥)이 게임 열쇠마다 달라진다(열쇠 없는 판과 1층이 아홉 칸 달랐다, test/tilesetLook).
  // 바닥을 바꾸는 것은 열쇠가 고르는 것보다 앞에 다 정한다 — 기물은 길·집·물가 곁에 서는 것이라 숲 뒤에도 자리가 남는다.
  // 마을 종류가 있으면 집 곁·물 위·들 물건은 그 종류의 것이고, 광장·일터·한 귀퉁이는 9 뒤에서 놓은 장면이 맡는다.
  let newObjects: Record<string, number> = {};
  let waterLife = null as ReturnType<typeof dressBeodeulWaterLife> | null;
  const keyedLast = !!bodyNear && !denseWoods;
  const dressKeyed = (): void => {
  // 장면이 이미 얹은 물 위 기물 수는 흩어 놓기 직전에 읽는다 — 숲이 먼저인 마을에서는 이 흩어 놓기가 숲과 밭 뒤로 밀린다
  const sceneWater = newWaterPut;
  newObjects = !dressOn ? {} : dressBeodeulObjects(objectHost, routeGuard);
  if (sceneWater) newObjects.water = (newObjects.water ?? 0) + sceneWater;
  // 고인 물의 수련 무리와 그 곁 둑의 갈대(beodeulWater.ts) — 강·못에만(바다에는 띄우지 않는다), 건널 자리 둘레는 비운다.
  waterLife = naturalWater && theme !== "coast" ? dressBeodeulWaterLife({ W, H, seed, newKits: !!activeKitLook(), pools: codeT?.pools ?? [],
    // 폭포 위아래 두 줄은 고인 물이 아니다 — 수련을 띄우지 않는다
    wet: (x, y) => at(x, y) === WATERC, crossing: (x, y) => at(x, y) === KEEP || (codeT?.falls ?? []).some((f) => x >= f.x0 - 1 && x <= f.x1 + 1 && y >= f.y - 2 && y <= f.y + 3), taken: (x, y) => inMap(x, y) && onWater.has(idx(x, y)), kit: (id) => kitIndex.get(id),
    placeWater: (k, x, y) => { stamps.push({ kit: k.id, x, y, record: false }); for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) onWater.add(idx(x + i, y + j)); },
    fitsLand: (k, x, y) => propFits(K(k.id), x, y), placeLand: (k, x, y) => { claim(K(k.id), x, y, PROP, false); } }) : null;
  };
  if (!keyedLast) dressKeyed();
  // 한 귀퉁이 자리: 기물이 숲·밭 뒤에 놓이면 게임마다 하나인 «한 귀퉁이»(묘지·옛 터·야영 — 길에서 닿는 빈 8×6)가 설 땅을 숲과 밭이 먼저 써 버린다
  // (게임 열쇠 여섯 마을에서 세 마을에 서던 것이 한 마을에도 안 섰다). 그런 창이 지금 있으면 숲 덩이와 남은 땅의 밭은 마지막 하나를 막지 않는다 —
  // 자리를 미리 찍어 비워 두는 것은 해 보고 버렸다(가장 넓은 빈 땅이 잡혀 탐침 30판의 밭이 89 에서 85, 숲이 4,399 에서 4,268칸). 열쇠와 무관하게 정해진다.
  keepCorner = keyedLast && (theme === "river" || theme === "coast") && cornerRooms(undefined, true).length > 0;
  // 숲 덩이(2026-10-18 사용자 반려 「버들 마을은 풀이 뭉쳐진 .. '숲' 을 구현하질 못함」): 나무 키트를 3~7그루씩 흩어 심으면
  // 수관 사이로 잔디가 보이는 덤불 뭉치가 된다. 풀밭·설원 마을은 길에서 떨어진 빈 땅에 둥근 숲 덩이(FOREST, 막힘)를 잡고
  // 12b 에서 이어진 수관 오토타일(BEODEUL_NATURE.forestCanopy)로 한 장에 덮는다. 낱 나무 덩이는 숲 가장자리 몇 그루로만 남긴다.
  for (const c of woodsHeld) if (occ[c] === CLEAR) occ[c] = FREE;
  const canopyStyle: "leaf" | "snow" | null = theme === "snow" ? "snow" : theme === "river" || theme === "coast" ? "leaf" : null;
  const forestSet = new Set<number>();
  if (canopyStyle) {
    const N4 = [[1, 0], [-1, 0], [0, 1], [0, -1]] as const;
    // 숲 칸은 한 단 위에만(남쪽 칸도 같은 단 — 절벽 끝에 수관이 걸치지 않게), 길·집에서 한 칸(그늘 줄)을 띄운다
    // 길에서 띄우는 거리는 2~4칸으로 물결친다(3칸 격자 값 잡음) — 늘 2칸이면 곧은 길 옆 숲이 자로 그은 벽이 된다(VQA r1 「곧은 숲 벽」)
    const hv = (gx: number, gy: number) => { let h = Math.imul(gx * 73856093 ^ gy * 19349663 ^ seed * 83492791, 0x27d4eb2d); h ^= h >>> 15; return (h >>> 0) / 4294967296; };
    const vnoise = (c: number, grid: number, salt: number) => {
      const x = (c % W) / grid, y = Math.floor(c / W) / grid + salt, x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0;
      return hv(x0, y0) * (1 - fx) * (1 - fy) + hv(x0 + 1, y0) * fx * (1 - fy) + hv(x0, y0 + 1) * (1 - fx) * fy + hv(x0 + 1, y0 + 1) * fx * fy;
    };
    const roadGap = (c: number) => 2 + Math.floor(vnoise(c, denseWoods || highWoods ? 3 : 4, 0) * (denseWoods || highWoods ? 3.99 : 2.99)); // 3칸 격자 — 4칸 격자·숲속 빈터 2~3칸은 곧은 길 옆 숲 벽이 남았다(VQA r6 산골 남쪽 빈터)
    const okCell = (c: number, L: number) => occ[c] === FREE && distRoad[c]! >= roadGap(c) && lv[c] === L && !rampCells.has(c) && (c + W >= W * H || lv[c + W] === L);
    // 침엽·혼효 마을은 숲 덩이를 크게·넓게(독립 검수 D10 「덩어리 없이 듬성듬성」) — 활엽 마을은 그대로
    const bigGroves = canopyStyle === "leaf" && forestType !== "broadleaf";
    // 숲속 빈터(woods dense): 빈 땅의 절반 가까이를 숲으로 — 씨앗은 길에서 3칸, 덩이는 더 크게, 더 여러 번
    // 산골(highland): 윗단 비탈은 숲이 덮는다(「산골인데 산이 없다」) — 씨앗을 2단 이상에서 주로 뽑는다
    const highWoods = terrainName === "highland";
    const woodsStyle = canopyStyle === "leaf" && !highWoods ? woodsLook : undefined;
    // 4차(2026-11-13) 생김새: deep 한쪽을 덮은 깊은 숲 · groves 나무 덩이(수관 숲은 조금) · riverside 물가를 따라 · orchards 과수원 · windbreaks 밭가 방풍림.
    const goal = Math.round(W * H * (woodsStyle === "wall" ? 0.26 : woodsStyle === "clumps" ? 0.16 : woodsStyle === "rows" ? 0.05
      : woodsStyle === "deep" ? 0.24 : woodsStyle === "riverside" ? 0.14 : woodsStyle === "groves" ? 0.05 : woodsStyle === "orchards" || woodsStyle === "windbreaks" ? 0.07
      : denseWoods ? 0.5 : highWoods ? 0.3 : canopyStyle === "snow" ? 0.1 : bigGroves ? 0.2 : 0.14));
    // 작은 덩이와 빈터(clumps): 이미 선 숲에서 다섯 칸 안에는 새 덩이를 세우지 않는다 — 덩이 사이에 빈터가 남는다.
    // 길·광장에서 걸어 닿는 칸(같은 단이거나 오르막을 지나서). blockedA·blockedB = 숲이 될 칸.
    const openFromRoad = (blockedA: ReadonlySet<number>, blockedB?: ReadonlySet<number>): Uint8Array => {
      const open = new Uint8Array(W * H); const q: number[] = [];
      for (let c = 0; c < W * H; c += 1) if (occ[c] === ROAD || occ[c] === PLAZAC) { open[c] = 1; q.push(c); }
      for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W;
        for (const [dx, dy] of N4) { const nx = x + dx, ny = y + dy; if (!inMap(nx, ny)) continue; const n = idx(nx, ny); const v = occ[n];
          if (open[n] || (v !== FREE && v !== ROAD && v !== PLAZAC && v !== POND_RING && v !== CLEAR && v !== KEEP) || blockedA.has(n) || blockedB?.has(n)) continue;
          if (lv[n] !== lv[c] && !ramps[n] && !ramps[c] && !rampCells.has(n) && !rampCells.has(c)) continue;
          open[n] = 1; q.push(n); } }
      return open;
    };
    /** 이 칸들이 숲이 되면 새로 길에서 끊기는 빈 땅 칸. */
    const cutOff = (forest: ReadonlySet<number>, extra: ReadonlySet<number>): number[] => {
      const before = openFromRoad(forest), after = openFromRoad(forest, extra); const out: number[] = [];
      for (let c = 0; c < W * H; c += 1) if (before[c] && !after[c] && occ[c] === FREE && !extra.has(c)) out.push(c);
      return out;
    };
    const forestNear = (s: number, d: number) => { const x0 = s % W, y0 = (s - x0) / W; for (let y = Math.max(0, y0 - d); y <= Math.min(H - 1, y0 + d); y += 1) for (let x = Math.max(0, x0 - d); x <= Math.min(W - 1, x0 + d); x += 1) if (forestSet.has(idx(x, y))) return true; return false; };
    // 지형 먼저: 절벽 띠가 비스듬히 사라지는 끝은 숲 덩이가 덮는다(「끝이 숲·바위로 사라진다」) — 끝의 위·아래 단에 씨앗을 먼저 둔다
    const endSeeds: [number, number][] = [];
    for (const e of hf?.cliffEnds ?? []) for (const [dx, dy] of [[0, -3], [0, 3], [-3, 1], [3, 1]] as const) endSeeds.push([e.x + dx, e.y + dy]);
    // 코드 지형: 긴 남향 절벽 띠의 끊을 자리 — 절벽 위(수관이 절벽면 위로 드리운다)와 아래에 숲 덩이(ab15 「맵을 가로지르는 긴 절벽 띠」)
    for (const e of codeT?.cliffBreaks ?? []) for (const [dx, dy] of [[0, -2], [0, 4]] as const) endSeeds.push([e.x + dx, e.y + dy]);
    // 조수가 고른 숲 자리(빈 단의 쓰임)
    for (const p of codePlan?.layout.forests ?? []) for (const [dx, dy] of [[0, 0], [-4, 0], [4, 0]] as const) endSeeds.push([p.x + dx, p.y + dy]);
    // 자동 배치(마당 먼저)가 남긴 숲 자리의 씨앗(맨 뒤 셋) — 조수가 고른 자리와 달리, 덩이가 길에서 걸어가던 빈 땅을 끊으면 세우지 않는다
    let yardSeeds = codePlan?.layout.yard ? 3 * (codePlan.layout.forests?.length ?? 0) : 0;
    // 둘레 숲 벽(wall): 씨앗을 맵 가장자리 다섯 칸 띠에서만 뽑아 마을을 숲이 두른다(길이 나가는 자리는 길 간격이 틈을 남긴다).
    const edgeSeed = (): [number, number] => { const side = ri(0, 3), depth = ri(0, 5), along = side < 2 ? ri(0, W - 1) : ri(0, H - 1); return side === 0 ? [along, depth] : side === 1 ? [along, H - 1 - depth] : side === 2 ? [depth, along] : [W - 1 - depth, along]; };
    // 깊은 숲(deep): 씨앗을 맵의 한쪽 변(씨앗으로 고른다) 열두 칸 띠에서만. 물가 숲(riverside): 물에서 여섯 칸 안에서만.
    // 변은 그 띠에 빈 땅이 가장 많은 쪽 — 씨앗으로만 고르면 밭·집이 찬 쪽이 걸려 숲이 서지 못한다.
    const deepSide = woodsStyle === "deep" ? (() => { const free = [0, 0, 0, 0];
      for (let c = 0; c < W * H; c += 1) { if (occ[c] !== FREE) continue; const x = c % W, y = (c - x) / W; if (y < 12) free[0]! += 1; if (y >= H - 12) free[1]! += 1; if (x < 12) free[2]! += 1; if (x >= W - 12) free[3]! += 1; }
      let best = seed % 4; for (let k = 0; k < 4; k += 1) if (free[k]! > free[best]! * 1.15) best = k; return best; })() : 0;
    const deepSeed = (): [number, number] => { const depth = ri(0, 11), along = deepSide < 2 ? ri(0, W - 1) : ri(0, H - 1); return deepSide === 0 ? [along, depth] : deepSide === 1 ? [along, H - 1 - depth] : deepSide === 2 ? [depth, along] : [W - 1 - depth, along]; };
    const waterNear = woodsStyle === "riverside" ? (() => { const d = new Int16Array(W * H).fill(99); const q: number[] = [];
      for (let c = 0; c < W * H; c += 1) if (occ[c] === WATERC || occ[c] === KEEP) { d[c] = 0; q.push(c); }
      for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W; if (d[c]! >= 6) continue;
        for (const [dx, dy] of N4) { const n = idx(x + dx, y + dy); if (inMap(x + dx, y + dy) && d[n]! > d[c]! + 1) { d[n] = d[c]! + 1; q.push(n); } } }
      return q.length ? d : null; })() : null;
    const smallWoods = woodsStyle === "clumps" || woodsStyle === "groves" || woodsStyle === "orchards" || woodsStyle === "windbreaks";
    // 둘째 돌기(숲이 먼저인 마을, 감독 2026-11-15 «바깥 띠는 숲의 자리 · 빈 창을 숲이 채우면 그것도 통과»): 첫 돌기 뒤에도 볼 것 없는 화면(20×15 창)이 남으면
    // 밭 대신 숲 덩이를 세운다 — 그 창 안에서 길·건물에서 가장 먼 빈 칸을 씨앗으로 한 번 더 돈다(끊김 검사는 숲 몫 씨앗과 같다).
    // 둘째 돌기는 다듬기 뒤에 돈다: 먼저 돌면 맵 끝의 가는 숲 띠와 한 덩이가 되어 «얇은 덩이» 로 같이 지워졌다.
    const seedWoods = (late: boolean): void => {
    if (late) {
      if (!bodyNear) return;
      const seen = (c: number) => { const v = occ[c]!; return v === BLD || v === PROP || v === FENCE || v === FIELD || forestSet.has(c) || onWater.has(c); };
      endSeeds.length = 0;
      for (const e of emptyWindows({ W, H, used: seen })) {
        // 씨앗은 빈 땅의 속(길·건물과 맵 끝에서 모두 먼 칸) — 맵 구석에 놓으면 덩이가 사분원으로 잘려 너무 작다
        const deep = (c: number) => { const x = c % W, y = (c - x) / W; return Math.min(distRoad[c]!, x + 2, y + 2, W + 1 - x, H + 1 - y); };
        let best = -1;
        for (let j = 0; j < 15; j += 1) for (let i = 0; i < 20; i += 1) { const c = idx(e.x + i, e.y + j); if (occ[c] === FREE && (best < 0 || deep(c) > deep(best))) best = c; }
        if (best >= 0 && distRoad[best]! >= 3) endSeeds.push([best % W, Math.floor(best / W)]);
      }
      yardSeeds = endSeeds.length;
      if (!endSeeds.length) return;
    }
    for (let t = 0; t < endSeeds.length + (late ? 0 : woodsStyle === "wall" ? 480 : woodsStyle && woodsStyle !== "clumps" && woodsStyle !== "rows" ? 420 : woodsStyle === "clumps" ? 420 : denseWoods || highWoods ? 400 : codeT ? (bodyNear ? 640 : 320) : 90) && (late || forestSet.size < goal + endSeeds.length * 12); t += 1) { // 숲이 먼저인 마을은 씨앗을 곱절로 던진다 — 집이 모여 빈 땅이 잘게 갈리면 320번으로는 숲 몫을 못 채웠다(탐침 30판 4,251칸 · 곱절이면 4,521칸 · 기준 4,443)
      const fromEnd = t < endSeeds.length;
      if (!fromEnd && forestSet.size >= goal) break;
      const [sx, sy] = fromEnd ? endSeeds[t]! : woodsStyle === "wall" ? edgeSeed() : woodsStyle === "deep" ? deepSeed() : [ri(0, W - 1), ri(0, H - 1)];
      if (!inMap(sx, sy)) continue;
      const s = idx(sx, sy);
      if (occ[s] !== FREE || distRoad[s]! < (fromEnd ? 3 : denseWoods ? 3 : 4) || forestSet.has(s)) continue;
      if (smallWoods && !fromEnd && forestNear(s, 4)) continue;
      if (waterNear && !fromEnd && waterNear[s]! > 6) continue;
      if (codeT && !fromEnd && !woodsStyle && rand() > codeT.forest[s]! * 1.3) continue; // 코드 지형의 숲 어울림(물기·비탈·높이)이 높은 곳에 덩이를 세운다
      const L = lv[s]!, rx = fromEnd ? ri(5, 8) : woodsStyle === "wall" ? ri(6, 11) : woodsStyle === "deep" ? ri(8, 13) : woodsStyle === "riverside" ? ri(4, 7) : smallWoods ? ri(3, 5) : denseWoods ? ri(7, 14) : bigGroves ? ri(5, 9) : ri(3, 8),
        ry = fromEnd ? ri(3, 5) : woodsStyle === "wall" ? ri(4, 7) : woodsStyle === "deep" ? ri(5, 8) : woodsStyle === "riverside" ? ri(3, 5) : smallWoods ? ri(3, 4) : denseWoods ? ri(5, 9) : bigGroves ? ri(3, 6) : ri(2, 5), wob = rand() * 6.28;
      const blob = new Set<number>([s]); const q = [s];
      for (let h = 0; h < q.length; h += 1) {
        const c = q[h]!, x = c % W, y = (c - x) / W;
        for (const [dx, dy] of N4) {
          const nx = x + dx, ny = y + dy; if (!inMap(nx, ny)) continue; const n = idx(nx, ny);
          if (blob.has(n) || !okCell(n, L)) continue;
          const ex = (nx - sx) / rx, ey = (ny - sy) / ry;
          if (ex * ex + ey * ey > 1 + 0.35 * Math.sin(Math.atan2(ey, ex) * 3 + wob)) continue;
          blob.add(n); q.push(n);
        }
      }
      if (blob.size < (bigGroves && !late ? 24 : 10)) continue;
      // 겉모습 숲(wall·clumps·rows)은 숲 어울림 대신 자리를 스스로 고르므로, 덩이가 길에서 걸어가던 빈 땅을 끊으면 세우지 않는다(작은 자투리는 덩이에 넣는다).
      // 시골 마을(흙 바닥)도 같다 — 흙 몸이 굽이쳐 길 자리가 달라지면 숲 덩이가 윗단 조각의 하나뿐인 들머리를 막았다(탐침 30장: 못 닿는 윗단 칸 1069 → 1180)
      const yardSeed = fromEnd && t >= endSeeds.length - yardSeeds;
      if (((woodsStyle || ground.commons || ground.pavedCore) && !fromEnd) || yardSeed) {
        // 숲 몫 씨앗은 덩이 둘레 한 칸까지 막힌 것으로 보고 끊기는 땅을 센다 — 다듬기가 한 칸 목을 메워 윗단 조각이 갇혔다(탐침 포구 씨앗 6: 못 닿는 윗단 칸 17 → 139)
        const wall = yardSeed ? new Set([...blob].flatMap((c) => [c, c - W, c + W, c % W ? c - 1 : c, c % W < W - 1 ? c + 1 : c]).filter((c) => c >= 0 && c < W * H)) : blob;
        const cut = cutOff(forestSet, wall);
        // 둘째 돌기의 덩이는 맨 아랫단에서 숲이 못 서는 자투리(길·물 곁 여덟 칸까지)를 가둬도 된다 — 강가 자투리 땅 하나 때문에 화면 하나가 통째로 비었다
        if (cut.length > (woodsStyle === "deep" ? 48 : 8) || cut.some((c) => !okCell(c, lv[c]!) && !(late && lv[c] === 0))) continue; // 깊은 숲은 그쪽 빈 땅을 통째로 삼킨다
        for (const c of cut) if (okCell(c, lv[c]!)) blob.add(c);
      }
      if (keepCorner && !cornerRooms((c) => forestSet.has(c) || blob.has(c), true).length) continue; // 한 귀퉁이가 설 마지막 창은 남긴다
      for (const c of blob) forestSet.add(c);
    }
    };
    seedWoods(false);
    // 겉모습 숲: 덩이를 다 세운 뒤에도 길에서 걸어 못 가는 빈 땅(원래 숲이 덮던 단 조각 등)은 숲으로 덮는다 — 들어갈 수 없는 빈터를 남기지 않는다.
    if (woodsStyle || ground.commons || ground.pavedCore) { const open = openFromRoad(forestSet); for (let c = 0; c < W * H; c += 1) if (!open[c] && okCell(c, lv[c]!)) forestSet.add(c); }
    for (const c of summit) forestSet.add(c);
    // 마을 종류가 있는 마을: 아래 다듬기가 덧붙이는 숲 칸이 길에서 걸어가던 빈 땅을 가두지 않게, 다듬기 전의 숲과 닿는 칸을 적어 둔다(끝에서 견준다).
    const beforeTrim = villageKind ? { forest: new Set(forestSet), open: openFromRoad(forestSet) } : null;
    // (단 동서 끝 1px 선을 숲으로 둘러 덮던 단계는 걷었다 — 수관 오토타일은 단 너머로 잇지 못해 선 따라 곧게 썰린 숲 벽만 남았다, VQA r1·r2)
    // 다듬기: 이웃 숲이 하나 이하인 혹은 지우고, 셋 이상 숲에 둘러싸인 빈 칸(같은 단)은 메운다 — 가는 가지·바늘구멍 수관이 생기지 않게
    const n4 = (c: number) => { const x = c % W, y = (c - x) / W; let k = 0; for (const [dx, dy] of N4) if (!inMap(x + dx, y + dy) || forestSet.has(idx(x + dx, y + dy))) k += 1; return k; };
    for (let pass = 0; pass < 2; pass += 1) {
      for (const c of [...forestSet]) if (n4(c) <= 1) forestSet.delete(c);
      for (let c = 0; c < W * H; c += 1) if (!forestSet.has(c) && n4(c) >= 3 && okCell(c, lv[c]!) && (!hasTerrain || N4.every(([dx, dy]) => { const x = (c % W) + dx, y = Math.floor(c / W) + dy; return !inMap(x, y) || lv[idx(x, y)] === lv[c]; }))) forestSet.add(c);
    }
    // 수관은 2×2 숲 덩이에만 선다 — 어떤 2×2 에도 못 드는 칸(한 칸 띠·뾰족한 끝)은 수관 없는 덤불 낱칸·칸 계단으로 보이니 지운다
    const sameLv = (a: number, b: number) => lv[a] === lv[b];
    // 깎은 칸(잡음 깎기·곧은 변 홈) — 뒤 다듬기의 「이웃 셋 메우기」가 도로 메우면 깎기 전 곧은 변으로 돌아간다(VQA r6~r8 산골 빈터 벽)
    const carved = new Set<number>();
    // 가장자리 물결(VQA r3 「길·단을 따라 자로 그은 사각 숲」): 숲 밖(맵 안 빈 땅·길·다른 단)까지 거리가 잡음 깊이(0~2칸) 이하인 칸을 깎는다 —
    // 길 간격·단 경계·덩이 합집합이 남긴 곧은 변이 들쭉날쭉한 숲 끝이 된다. 맵 가장자리는 숲 밖으로 보지 않는다(맵 밖으로 이어지는 숲은 깔끔히 잘린다).
    {
      const dist = new Int16Array(W * H).fill(-1); const q: number[] = [];
      for (const c of forestSet) {
        const x = c % W, y = (c - x) / W;
        if (N4.some(([dx, dy]) => inMap(x + dx, y + dy) && (!forestSet.has(idx(x + dx, y + dy)) || !sameLv(c, idx(x + dx, y + dy))))) { dist[c] = 0; q.push(c); }
      }
      for (let h = 0; h < q.length; h += 1) {
        const c = q[h]!, x = c % W, y = (c - x) / W;
        for (const [dx, dy] of N4) { const n = idx(x + dx, y + dy); if (inMap(x + dx, y + dy) && forestSet.has(n) && dist[n] < 0) { dist[n] = dist[c]! + 1; q.push(n); } }
      }
      // 잡음 칸 4 — 3칸 격자 한 칸 물림은 다듬기(이웃 셋 메우기)가 도로 메워 곧은 변이 남았다(VQA r6 산골 숲 빈터 벽)
      const erode = (c: number) => Math.floor(vnoise(c, 3, 977) * (highWoods ? 3 : 0)) - 1; // -1 깎지 않음 · 빈터·산골만 0~2(작은 숲 덩이는 홈만 — 깎으면 작은 덩이가 사라졌다) 가장자리에서 그 깊이까지
      for (const c of [...forestSet]) if (dist[c]! >= 0 && dist[c]! <= erode(c)) { forestSet.delete(c); carved.add(c); }
    }
    // 숲 속 구멍(길 간격 잡음·깎기가 남긴 4칸 이하 빈 땅, 사방이 같은 단 숲)은 메운다 — 수관 속 검은 구멍으로 보였다(VQA r4)
    {
      const seen = new Set<number>();
      for (let c0 = 0; c0 < W * H; c0 += 1) {
        if (forestSet.has(c0) || seen.has(c0) || occ[c0] !== FREE || rampCells.has(c0)) continue;
        const comp = [c0]; seen.add(c0); let open = false;
        for (let h = 0; h < comp.length && comp.length <= 4; h += 1) {
          const c = comp[h]!, x = c % W, y = (c - x) / W;
          for (const [dx, dy] of N4) {
            if (!inMap(x + dx, y + dy)) { open = true; continue; }
            const n = idx(x + dx, y + dy);
            if (forestSet.has(n) && lv[n] === lv[c0]) continue;
            if (occ[n] !== FREE || lv[n] !== lv[c0] || rampCells.has(n)) { open = true; continue; }
            if (!seen.has(n)) { seen.add(n); comp.push(n); }
          }
        }
        if (!open && comp.length <= 4) for (const c of comp) forestSet.add(c);
      }
    }
    shapeBeodeulCanopyMask(W, H, forestSet, { canFill: (c) => okCell(c, lv[c]!) && !carved.has(c), joins: sameLv, minComponent: canopyStyle === "snow" ? 12 : 16, minExtent: canopyStyle === "snow" ? 3 : 4, minInterior: 0.15, block: 2 });
    // 곧은 변 끊기(VQA r6·r7 「자로 그은 숲 벽·평평한 윗변」): 잡음 깎기가 못 끊은 5칸 이상 곧은 숲 변에 5~8칸마다 너비 2~3·깊이 1~2칸 홈을 판다.
    // 3칸 미만 홈은 다듬기(이웃 셋 메우기)가 도로 메우므로 다듬기 뒤에 파고 너비 2 이상·깊이 방향 셀까지 함께 판다.
    {
      const edgeIn = (c: number, dx: number, dy: number) => {
        const x = c % W, y = (c - x) / W, nx = x + dx, ny = y + dy;
        return forestSet.has(c) && inMap(nx, ny) && (!forestSet.has(idx(nx, ny)) || !sameLv(c, idx(nx, ny)));
      };
      const cut: number[] = [];
      // 작은 숲 덩이(48칸 미만)는 홈을 파지 않는다 — 파면 낱 나무 몇 그루·검은 판 조각으로 흩어졌다(VQA r13 어촌·강가 장터)
      const compSize = new Map<number, number>();
      for (const c0 of forestSet) {
        if (compSize.has(c0)) continue;
        const comp = [c0]; compSize.set(c0, 0);
        for (let h = 0; h < comp.length; h += 1) {
          const c = comp[h]!, x = c % W, y = (c - x) / W;
          for (const [ddx, ddy] of N4) { const nx = x + ddx, ny = y + ddy; if (!inMap(nx, ny)) continue; const nb = idx(nx, ny); if (forestSet.has(nb) && !compSize.has(nb) && sameLv(c, nb)) { compSize.set(nb, 0); comp.push(nb); } }
        }
        for (const c of comp) compSize.set(c, comp.length);
      }
      for (const [dx, dy] of N4) {
        const ax = dy === 0 ? 0 : 1, ay = dy === 0 ? 1 : 0; // 변을 따라가는 축
        const done = new Set<number>();
        for (let c0 = 0; c0 < W * H; c0 += 1) {
          if (done.has(c0) || !edgeIn(c0, dx, dy)) continue;
          // 한 칸 어긋남(계단)은 같은 변으로 잇는다 — 1칸 계단으로 끊긴 짧은 조각들이 1배에서는 곧은 벽으로 읽혔다(실제 입력창 VQA 강가 장터)
          const run: number[] = [];
          for (let x = c0 % W, y = Math.floor(c0 / W); ;) {
            run.push(idx(x, y));
            const nx = x + ax, ny = y + ay;
            const next = [[nx, ny], [nx + dx, ny + dy], [nx - dx, ny - dy]].find(([px, py]) => inMap(px!, py!) && !done.has(idx(px!, py!)) && !run.includes(idx(px!, py!)) && edgeIn(idx(px!, py!), dx, dy));
            if (!next) break;
            x = next[0]!; y = next[1]!;
          }
          for (const c of run) done.add(c);
          if (run.length < 5 || (compSize.get(run[0]!) ?? 0) < 48) continue;
          // 짧은 변은 가운데 근처에(끝 쪽 홈은 모서리 깎기로만 읽혀 곧은 변이 그대로 남았다 — 실제 입력창 VQA), 7칸 이상 변은 깊이 2
          let i = run.length < 10 ? Math.max(1, Math.floor((run.length - 3) / 2) + Math.floor(hv(run[0]!, dx * 3 + dy + 11) * 2) - 1) : 1 + Math.floor(hv(run[0]!, dx * 3 + dy + 11) * 3);
          while (i + 2 <= run.length - 1) {
            const len = 2 + Math.floor(hv(run[i]!, 5) * 2), dep = run.length >= 7 ? 2 : 1 + Math.floor(hv(run[i]!, 9) * 2);
            for (let k = 0; k < len && i + k < run.length - 1; k += 1) {
              const c = run[i + k]!, x = c % W, y = (c - x) / W;
              for (let d = 0; d < dep; d += 1) { const xx = x - dx * d, yy = y - dy * d; if (inMap(xx, yy)) cut.push(idx(xx, yy)); }
            }
            i += len + 3 + Math.floor(hv(run[i]!, 13) * 3);
          }
        }
      }
      for (const c of cut) { forestSet.delete(c); carved.add(c); }
    }
    seedWoods(true);
    // 숲이 먼저인 마을: 다듬기까지 끝난 숲이 윗단의 걷는 칸을 가두면 숲을 가로질러 세 칸 폭 길을 튼다 — 씨앗 때의 끊김 검사는 다듬기가 메운 한 칸 목을 못 보고,
    // 흙 몸이 없는 마을(설원)의 덩이는 끊김 검사를 아예 받지 않는다. 바깥 띠를 숲에 내주자 단과 단을 잇는 목에 덩이가 섰다(탐침: 못 닿는 윗단 칸 734 → 802).
    // 덩이를 통째로 걷으면 숲이 너무 준다(30판 5,208 → 4,183칸, 숲 없는 판 7 → 9) — 열린 칸에서 갇힌 칸까지 숲 속 가장 짧은 길(같은 단)만 걷는다.
    if (bodyNear) {
      const open0 = openFromRoad(new Set());
      const near4 = (c: number): number[] => { const x = c % W, y = (c - x) / W; return N4.filter(([dx, dy]) => inMap(x + dx, y + dy)).map(([dx, dy]) => idx(x + dx, y + dy)); };
      for (let round = 0; round < 12; round += 1) {
        const o = openFromRoad(forestSet); const lost = new Uint8Array(W * H); let n = 0;
        for (let c = 0; c < W * H; c += 1) if (lv[c]! > 0 && occ[c] === FREE && !forestSet.has(c) && open0[c] && !o[c]) { lost[c] = 1; n += 1; }
        if (!n) break;
        const prev = new Int32Array(W * H).fill(-2); const q: number[] = []; let end = -1;
        for (const c of forestSet) if (!summit.has(c) && near4(c).some((m) => o[m] && !forestSet.has(m) && lv[m] === lv[c])) { prev[c] = -1; q.push(c); }
        for (let h = 0; h < q.length && end < 0; h += 1) {
          const c = q[h]!;
          if (near4(c).some((m) => lost[m] && lv[m] === lv[c])) { end = c; break; }
          for (const m of near4(c)) if (forestSet.has(m) && !summit.has(m) && prev[m] === -2 && lv[m] === lv[c]) { prev[m] = c; q.push(m); }
        }
        if (end < 0) break;
        for (let c = end; c >= 0; c = prev[c]!) { const x = c % W, y = (c - x) / W;
          for (let dy = -1; dy <= 1; dy += 1) for (let dx = -1; dx <= 1; dx += 1) { const m = idx(x + dx, y + dy); if (inMap(x + dx, y + dy) && forestSet.has(m) && !summit.has(m)) { forestSet.delete(m); carved.add(m); } } }
      }
    }
    // 남쪽 끝 줄(2층) 수관은 단 동서 끝 1px 선(relief over 띠)보다 먼저 그려져 그 선에 썰린다(VQA r14 작은 마을 B) — 동·서 이웃이 다른 단인 남쪽 끝 칸은 뺀다
    for (let pass = 0; pass < 3; pass += 1) {
      const drop = [...forestSet].filter((c) => { const x = c % W; return (c + W >= W * H || !forestSet.has(c + W)) && ((x > 0 && lv[c - 1] !== lv[c]) || (x < W - 1 && lv[c + 1] !== lv[c])); });
      if (!drop.length) break;
      for (const c of drop) forestSet.delete(c);
    }
    shapeBeodeulCanopyMask(W, H, forestSet, { canFill: () => false, joins: sameLv, minComponent: canopyStyle === "snow" ? 12 : 16, minExtent: canopyStyle === "snow" ? 3 : 4, minInterior: 0.15, block: 2 }); // 홈이 남긴 가는 끝만 걷는다(메우지 않음)
    // 다듬기(이웃 셋 메우기 · 수관 모양 메우기)가 덧붙인 숲 칸이 길에서 걸어가던 빈 땅을 가두면 그 칸은 도로 뺀다. 장면이 먼저 자리를 잡으면
    // 숲 덩이가 장면과 단 끝 사이 좁은 틈에 서고, 다듬기가 그 틈의 하나뿐인 들머리를 메웠다(탐침 thornkeep 흩어진 마을 15판: 못 닿는 윗단 칸 238 → 477).
    // 종류가 없는 마을은 건드리지 않는다(전과 같은 그림).
    if (beforeTrim) for (let pass = 0; pass < 8; pass += 1) {
      const open = openFromRoad(forestSet);
      const shut = new Set<number>(); for (let c = 0; c < W * H; c += 1) if (beforeTrim.open[c] && !open[c] && occ[c] === FREE && !forestSet.has(c)) shut.add(c);
      if (!shut.size) break;
      const drop = [...forestSet].filter((c) => !beforeTrim.forest.has(c) && N4.some(([dx, dy]) => { const x = (c % W) + dx, y = Math.floor(c / W) + dy; return inMap(x, y) && shut.has(idx(x, y)); }));
      if (!drop.length) break;
      for (const c of drop) forestSet.delete(c);
      // 뺀 자리 곁에 남은 가는 끝(2×2 에 못 드는 칸)은 걷는다 — 메우지 않으니 다시 가두지 않는다
      shapeBeodeulCanopyMask(W, H, forestSet, { canFill: () => false, joins: sameLv, minComponent: 16, minExtent: 4, minInterior: 0.15, block: 2 });
    }
    // 가장자리 깎기가 숲과 단 끝 사이에 남긴 띠(숲이던 칸이 빈 땅이 됐는데 길에서 걸어 못 간다)는 도로 숲이다 — 들어갈 수 없는 빈터로 남기지 않는다.
    if (beforeTrim) { const open = openFromRoad(forestSet); for (let c = 0; c < W * H; c += 1) if (!open[c] && occ[c] === FREE && !forestSet.has(c) && beforeTrim.forest.has(c)) forestSet.add(c); }
    for (let c = 0; c < W * H; c += 1) if (occ[c] === FOREST && !forestSet.has(c)) occ[c] = FREE; // 다듬기로 빠진 산마루(summit) 칸은 풀밭으로
    for (const c of forestSet) occ[c] = FOREST;
  }
  // 남은 땅의 쓰임(2026-11-15 감독 «집을 마당가로 모았다고 나머지 땅이 비면 안 된다»): 숲까지 선 뒤 남은 빈 땅을 훑어 밭을 여덟까지 놓는다 — 숲 뒤라 숲 자리를 먹지 않는다.
  // 그러고도 볼 것 없는 화면(20×15 창)이 남으면 그 창 안에 한 뙈기를 더 놓는다(수와 상관없이).
  if (bodyNear && !denseWoods) {
    while (fields < 8 && scanField()) lateFields += 1;
    const seen = (c: number) => { const v = occ[c]!; return v === BLD || v === PROP || v === FENCE || v === FIELD || v === FOREST || onWater.has(c); };
    for (let round = 0; round < 4; round += 1) { const e = emptyWindows({ W, H, used: seen }); if (!e.length || !e.some((w0) => scanField(w0))) break; lateFields += 1; }
  }
  if (keyedLast) dressKeyed();
  // 볼 것 없는 화면(20×15 창) 수 — 건물·기물·밭·울타리·숲 덩이·물 위 소품이 하나도 안 걸리는 창. 낱 나무를 심기 전에 센다.
  const emptyScreens = emptyWindows({ W, H, used: (c) => { const v = occ[c]!; return v === BLD || v === PROP || v === FENCE || v === FIELD || v === FOREST || onWater.has(c); } }).length;
  // 낱 나무 덩이: 길에서 3칸 이상 떨어진 빈 땅에 덩이 중심, 덩이마다 3~7그루(숲 덩이가 있으면 몇 덩이만)
  const trees = have(spec.trees), shrubs = have(spec.shrubs);
  // 나무·덤불 킷 고르기. 마을 종류가 선 마을(숲 구성을 고른 게임)에서는 덤불을 덜 심긴 킷부터 고른다 — 장면과 그 둘레·시작 칸 둘레의 비워 둔 자리가
  // 덤불 자리를 줄여(잰 것: 강가 50×40 에서 빈 땅 456 칸이 349 칸, 덤불 다섯 그루가 세 그루) 무작위로 고르면 한 가지 덤불만 남았다. 몇 그루뿐이어도 수종이 갈리게 한다.
  // 종류가 없는 마을은 전과 같다(난수 한 번 — 같은 킷).
  const plantPick = (xs: readonly string[]): string => {
    const r = rand();
    if (xs !== shrubs || !villageKind || !stand || xs.length < 2) return xs[Math.floor(r * xs.length)]!;
    const used = new Map<string, number>(); for (const st of stamps) if (xs.includes(st.kit)) used.set(st.kit, (used.get(st.kit) ?? 0) + 1);
    const least = Math.min(...xs.map((id) => used.get(id) ?? 0));
    const pool = xs.filter((id) => (used.get(id) ?? 0) === least);
    return pool[Math.floor(r * pool.length)]!;
  };
  let treeCount = 0;
  const treeFits = (k: Kit, x: number, y: number, gap: number) => {
    if (!fits(k, x, y, 0, (v) => v === FREE || v === POND_RING)) return false;
    for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) if (distRoad[idx(x + i, y + j)]! < gap) return false;
    // 나무 한 그루는 한 단 위에만 — 단 동서 끝 너머로 걸치면 두 단이 다른 높이로 그려져 수관이 선을 따라 썰린다(VQA r4)
    const base = lv[idx(x, y + k.h - 1)]; for (let j = 0; j < k.h; j += 1) for (let i = -1; i <= k.w; i += 1) if (inMap(x + i, y + j) && lv[idx(x + i, y + j)] !== base) return false; // 옆 한 칸도 같은 단 — 단 끝 선에 수관이 붙으면 선이 수관 가장자리를 긋는다
    return true;
  };
  // 숲 둘레 나무(침엽·혼효 마을): 수관 오토타일은 활엽·전나무가 섞인 한 장이라 침엽 마을 숲도 활엽으로 읽혔다(VQA r1) —
  // 숲 덩이 남·동·서 바로 바깥 풀밭에 그 마을 나무(전나무·측백)를 띄엄띄엄 세워 숲 가장자리가 침엽 숲으로 읽히게 한다.
  if ((forestType !== "broadleaf" || stand) && forestSet.size && trees.length) {
    const rim = [...forestSet].filter((c) => { const x = c % W, y = (c - x) / W; return [[0, 1], [1, 0], [-1, 0]].some(([dx, dy]) => inMap(x + dx!, y + dy!) && occ[idx(x + dx!, y + dy!)] === FREE); });
    rim.sort((a, b) => ((Math.imul(a, 2654435761) ^ seed) >>> 0) - ((Math.imul(b, 2654435761) ^ seed) >>> 0));
    let budget = Math.ceil(rim.length / (stand ? 7 : 5));
    for (const c of rim) {
      if (budget <= 0) break;
      const x = c % W, y = (c - x) / W; const k = K(choice(trees));
      for (const [tx, ty] of [[x - Math.floor(k.w / 2), y + 1], [x + 1, y - k.h + 1], [x - k.w, y - k.h + 1]] as const) {
        if (treeFits(k, tx, ty, 2) && LV(tx, ty + k.h - 1) === lv[c]) { claim(k, tx, ty, PROP, false); treeCount += 1; budget -= 1; break; }
      }
    }
  }
  if (spec.pond?.ringTrees.length && pondCells.length) {
    const ringIds = have(spec.pond.ringTrees);
    for (let t = 0; t < 120 && ringIds.length; t += 1) {
      const c = pondCells[Math.floor(rand() * pondCells.length)]!; const k = K(choice(ringIds));
      const x = (c % W) + ri(-3, 3), y = Math.floor(c / W) + ri(-3, 3);
      if (treeFits(k, x, y, 1)) { claim(k, x, y, PROP, false); treeCount += 1; }
    }
  }
  // 골 가장자리 덤불 띠: 강·못을 깎은 골의 남북 가장자리는 3/4 렌더가 옆 절벽 면을 그리지 않아(사용자 결정 r3 「동·서 옆면은 없는 게 낫다」)
  // 땅이 어긋난 가는 선으로만 보인다 — 높은 단 쪽 가장자리 칸을 따라 덤불·나무를 이어 심어 비탈 숲처럼 덮는다.
  // 낮은 골 쪽 가장자리 칸에도 띄엄띄엄 심어 선이 덤불 사이로 지나가게 한다(키트는 한 단 위에만 — 선 위에 걸쳐 심을 수는 없다).
  if (hasTerrain && (shrubs.length || trees.length)) for (const cv of terrain.coves) for (const [ex, side, high] of [[cv.x0 - 1, -1, true], [cv.x1 + 1, 1, true], [cv.x0, 1, false], [cv.x1, -1, false]] as const) {
    if (ex < 0 || ex >= W) continue;
    for (let y = 1; y < H; y += 1) {
      const nb = ex - side; // 선 건너 칸 — 높은 단 쪽이면 골, 골 쪽이면 높은 단
      if (at(ex, y) !== FREE || (high ? lv[idx(ex, y)] === 0 : !inMap(nb, y) || lv[idx(nb, y)] === 0) || (!high && rand() < 0.45)) continue;
      const k = K(plantPick(shrubs.length && (rand() < 0.65 || !trees.length) ? shrubs : trees));
      const x = side < 0 ? ex - k.w + 1 : ex, yy = y + k.h - 1 < H ? y : H - k.h;
      if (treeFits(k, x, yy, 1)) { claim(k, x, yy, PROP, false); treeCount += 1; y += k.h - 1; }
    }
  }
  // 단 위의 쓰임(풀밭 마을이 아니면): 윗길 양옆 높은 단에 숲·덤불 덩이 두셋 — 숲길·고갯길. 오르막 머리 절벽 끝에 전망 의자(있는 theme 만).
  for (const cl of climbs) {
    if (!fenced && trees.length) {
      let groves = 0;
      for (let t = 0; t < 40 && groves < 3; t += 1) {
        const c = cl.cells[Math.floor(rand() * cl.cells.length)]!; const cx = c % W, cy = (c - cx) / W;
        if (at(cx, cy) !== FREE || distRoad[c]! < 3) continue;
        let n = 0;
        for (let m = 0; m < 12 && n < 4; m += 1) { const k = K(plantPick(rand() < 0.7 ? trees : shrubs.length ? shrubs : trees)); const x = cx + ri(-3, 3) - Math.floor(k.w / 2), y = cy + ri(-2, 2) - k.h + 1;
          if (treeFits(k, x, y, 2)) { claim(k, x, y, PROP, false); treeCount += 1; n += 1; } }
        if (n) groves += 1;
      }
      if (groves) cl.use.push(theme === "desert" ? "덤불 언덕" : "숲길");
    }
    const bench = have(theme === "snow" ? ["bd-pick-snowfield-bench"] : fenced ? ["bd-prop-bench_wood"] : [])[0];
    if (bench) {
      const k = K(bench); const lx = cl.lanes[0]!;
      let rim = -1; for (let y = 0; y < H; y += 1) if (rampCells.has(idx(lx, y)) || ramps[idx(lx, y)]) { rim = y - 1; break; }
      if (rim > 0) for (const x of [lx + 2, lx - k.w - 1]) if (fits(k, x, rim)) { claim(k, x, rim, PROP, true); cl.lookout = { x, y: rim }; cl.use.push("전망 의자"); break; }
    }
  }
  // 가로수 줄(겉모습 woods rows): 숲 덩이는 적게 두고, 길과 밭 울타리 곁에 나무를 줄지어 심는다(양쪽·가로세로 모두).
  // 나무와 길 사이에 한 칸, 나무와 나무 사이에 두 칸을 비운다 — 그 틈으로 사람이 지나가고 집 앞(KEEP·CLEAR)은 treeFits 가 지킨다.
  // 방풍림(4차 windbreaks, 또는 숲 구성을 고른 게임의 셋에 하나): 길은 두고 밭 울타리 곁에만 — 줄 나무(사이프러스·포플러·자작·전나무)가 있으면 그 킷으로.
  const windbreak = woodsLook === "windbreaks" || (!!stand && woodsLook !== "rows" && seed % 3 === 1);
  if ((woodsLook === "rows" || windbreak) && trees.length && (theme === "river" || theme === "coast")) {
    const rowIds = windbreak && stand ? have(stand.kits.row ?? []) : [];
    const tall = (rowIds.length ? rowIds : trees).map(K).filter((k, i, all) => all.indexOf(k) === i && k.w <= 3 && k.h >= 3 && k.h <= 4); // 키 큰 나무만 — 두 칸 덤불은 줄로 읽히지 않는다
    const rowKits = tall.length ? tall : trees.map(K).filter((k) => k.w <= 3 && k.h <= 4);
    const lineD = new Int16Array(W * H).fill(99);
    { const q: number[] = []; for (let c = 0; c < W * H; c += 1) if ((occ[c] === ROAD && !windbreak) || occ[c] === FENCE || occ[c] === FIELD) { lineD[c] = 0; q.push(c); }
      for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W; if (lineD[c]! >= 3) continue;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { const n = idx(x + dx, y + dy); if (inMap(x + dx, y + dy) && lineD[n]! > lineD[c]! + 1) { lineD[n] = lineD[c]! + 1; q.push(n); } } } }
    const rowTrees: { x: number; y: number; w: number; h: number }[] = [];
    const crowded = (x: number, y: number, k: Kit) => rowTrees.some((t) => x < t.x + t.w + 2 && t.x < x + k.w + 2 && y < t.y + t.h + 2 && t.y < y + k.h + 2);
    const budget = Math.round((W * H) / (windbreak ? 110 : 60));
    for (let c = 0; c < W * H && rowKits.length && rowTrees.length < budget; c += 1) {
      const x = c % W, y = (c - x) / W;
      if (occ[c] !== FREE || lineD[c]! > 5) continue;
      const first = ((Math.imul(c, 2654435761) ^ seed) >>> 0) % rowKits.length;
      for (let n = 0; n < rowKits.length; n += 1) {
        const k = rowKits[(first + n) % rowKits.length]!;
        if (x + k.w > W || y + k.h > H) continue;
        // 킷에서 길·울타리까지 가장 가까운 칸이 꼭 두 칸(사이에 빈 칸 하나)
        let near = 99; for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) near = Math.min(near, lineD[idx(x + i, y + j)]!);
        if (near !== 2 || crowded(x, y, k) || !treeFits(k, x, y, 1)) continue;
        claim(k, x, y, PROP, false); treeCount += 1; rowTrees.push({ x, y, w: k.w, h: k.h }); break;
      }
    }
  }
  // 밀도(2026-10-11 사용자 지적 「오브젝트 밀도가 너무 높다」 두 번): 덩이 시도·크기를 줄이고 빈 땅을 더 남긴다.
  // 화면당 빈 바닥 상한도 46%→58%(모래·눈 62%→74%) — 그림자가 생겨 덜 채워도 땅이 평평해 보이지 않는다.
  // 과수원(4차 orchards — 세 뙈기, 또는 숲 구성을 고른 게임의 셋에 하나 — 한 뙈기): 같은 과일나무를 네 칸 간격 줄로 심는다(줄 사이 한 칸은 걸어 다닌다).
  // 줄 맞춘 과수원은 숲 구성이 과일나무 숲일 때만(올리브·오렌지·사과·아몬드 …) — 참나무·전나무 숲 게임에 과일나무 격자가 서지 않게. 숲 구성이 없는 게임은 3차까지의 규칙 그대로.
  const orchardBlocks = stand ? (stand.orchard ? (woodsLook === "orchards" ? 3 : seed % 3 === 0 ? 1 : 0) : 0) : woodsLook === "orchards" ? 3 : 0;
  if (orchardBlocks && trees.length && (theme === "river" || theme === "coast")) {
    const fruit = (stand ? have(stand.kits.fruit ?? []) : []).map(K).filter((k) => k.w === 3 && k.h <= 4);
    const any = trees.map(K).filter((k, i, all) => all.indexOf(k) === i && k.w === 3 && k.h === 3);
    const pool = fruit.length ? fruit : any;
    let done = 0;
    for (let t = 0; t < 260 && done < orchardBlocks && pool.length; t += 1) {
      const k = choice(pool), cols = ri(3, 4), rows = ri(2, 3);
      const x0 = ri(1, W - cols * 4 - 1), y0 = ri(1, H - rows * (k.h + 1) - 1);
      const slots: [number, number][] = [];
      for (let j = 0; j < rows; j += 1) for (let i = 0; i < cols; i += 1) { const x = x0 + i * 4, y = y0 + j * (k.h + 1); if (treeFits(k, x, y, 2)) slots.push([x, y]); }
      if (slots.length < Math.max(4, Math.ceil(cols * rows * 0.75))) continue;
      for (const [x, y] of slots) { claim(k, x, y, PROP, false); treeCount += 1; }
      done += 1;
    }
  }
  // 물가 나무와 갈대(숲 구성): 물에서 두 칸 떨어진 빈 땅에 물가 나무(버들·포플러)를 띄엄띄엄, 물 바로 곁에 갈대 덩이.
  if (stand) {
    const d = new Int16Array(W * H).fill(99); const q: number[] = [];
    for (let c = 0; c < W * H; c += 1) if (occ[c] === WATERC || occ[c] === KEEP) { d[c] = 0; q.push(c); }
    for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W; if (d[c]! >= 3) continue;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { const n = idx(x + dx, y + dy); if (inMap(x + dx, y + dy) && d[n]! > d[c]! + 1) { d[n] = d[c]! + 1; q.push(n); } } }
    const waterKits = have(stand.kits.water ?? []).map(K);
    const reedKit = have([tilesetStandTableFor(TS_ID)?.reed ?? ""]).map(K)[0];
    const banks: { x: number; y: number }[] = [];
    if (q.length) for (let c = 0; c < W * H; c += 1) {
      if (occ[c] !== FREE) continue;
      const x = c % W, y = (c - x) / W, r = rand();
      if (d[c] === 2 && waterKits.length && r < (woodsLook === "riverside" ? 0.3 : 0.14)) {
        const k = choice(waterKits), tx = x - Math.floor(k.w / 2), ty = y - k.h + 1;
        if (!banks.some((b) => Math.abs(b.x - x) < 5 && Math.abs(b.y - y) < 4) && treeFits(k, tx, ty, 2)) { claim(k, tx, ty, PROP, false); treeCount += 1; banks.push({ x, y }); }
      } else if (d[c] === 1 && reedKit && r < 0.09 && treeFits(reedKit, x, y - reedKit.h + 1, 2)) claim(reedKit, x, y - reedKit.h + 1, PROP, false);
    }
  }
  // 둘째 문 잇기: 문이 둘 이상 그려진 건물(ㄱ자 공공 건물·연립)은 등록된 문 하나만 길에 이어져, 다른 문은 풀밭에 바로 붙었다
  // (2026-10-29 야외 VQA vm2 argon jrpg 「돌벽 집 문 앞에는 길이 없어 문까지 갈 수 없어 보인다」). 그림에 문이 있는 칸마다
  // 문 앞 칸에서 가장 가까운 길·광장까지 6걸음 안이면 1칸 폭 문 앞 길을 낸다(밭·건물·물은 피한다 — 못 이으면 그대로 둔다).
  // 숲 구성을 고른 게임은 큰 나무를 세우기 **전에도** 한 번 잇는다(아래) — 큰 나무가 빈 땅을 다 훑어 서면 문에서 길까지의 빈 땅이 막혀 문 앞 길이 빠졌다
  // (2026-11-13 숲 구성만 고른 게임 한 판: 열쇠 없는 판에 있던 문 앞 길 다섯 칸이 없고 그 자리에 나무가 섰다). 이미 이은 문은 다시 잇지 않는다.
  const linkPictureDoors = (): void => {
    const meta = (ts.tileMeta ?? []) as unknown as ({ label?: string } | undefined)[];
    const doorTile = (t: number | undefined) => { if (t === undefined || t < 0) return false; const l = (meta[t]?.label ?? "").replace(/\s*\([^)]*\)/gu, "").replace(/^.*·\s*/u, "").trim(); return /(?:문|문 ?통로|문칸|door|gate)$/iu.test(l) && !/금고|창문|창틀|문양|문장|포문|뚜껑문|수문|천문|window|safe|hatch/iu.test(l); }; // eventReach isDoorArtLabel 과 같은 판정
    const fronts = new Set(doorFronts.map((d) => idx(d.x, d.y)));
    for (const st of stamps) {
      if (st.v !== BLD) continue;
      const k = kitIndex.get(st.kit); if (!k) continue;
      for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) {
        const row = k.def.rows[j]; if (!row) continue;
        if (!doorTile(row.upperTiles?.[i]) && !doorTile(row.tiles[i])) continue;
        // 문 그림의 맨 아래 칸만(위아래 두 칸 문은 아랫칸), 바로 아래가 건물 밖
        const below = k.def.rows[j + 1];
        if (below && (doorTile(below.upperTiles?.[i]) || doorTile(below.tiles[i]))) continue;
        // 문 아래 칸이 키트 밖이거나 키트 안 투명 칸(ㄱ자 건물의 들어간 쪽)이어야 사람이 선다
        // (아래층 tiles 는 키트가 깐 바탕 땅일 수 있어 윗층만 본다)
        if (below && (below.upperTiles?.[i] ?? -1) >= 0) continue;
        const fx = st.x + i, fy = st.y + j + 1;
        if (!inMap(fx, fy) || fronts.has(idx(fx, fy))) continue;
        // 키트 상자 안 투명 칸(ㄱ자 건물의 들어간 마당)은 계획상 건물 칸이다 — 길 찾기에서는 빈 땅으로 본다
        const hollow = new Set<number>();
        for (let jj = 0; jj < k.h; jj += 1) for (let ii = 0; ii < k.w; ii += 1) if ((k.def.rows[jj]?.upperTiles?.[ii] ?? -1) < 0 && at(st.x + ii, st.y + jj) === BLD) hollow.add(idx(st.x + ii, st.y + jj));
        const open = (n: number) => occ[n] === FREE || hollow.has(n);
        if (hollow.has(idx(fx, fy))) set(fx, fy, FREE);
        const v0 = at(fx, fy);
        if (v0 === ROAD || v0 === PLAZAC) { fronts.add(idx(fx, fy)); doorFronts.push({ x: fx, y: fy, kit: k.id }); continue; }
        if (v0 !== FREE) continue;
        // 6걸음 BFS(빈 땅만)
        const prev = new Map<number, number>([[idx(fx, fy), -1]]); const q = [idx(fx, fy)]; let hit = -1;
        for (let h = 0; h < q.length && hit < 0; h += 1) {
          const c = q[h]!, x = c % W, y = (c - x) / W;
          let depth = 0; for (let t = c; prev.get(t)! >= 0; t = prev.get(t)!) depth += 1;
          if (depth >= 6) continue;
          for (const [dx, dy] of [[0, 1], [-1, 0], [1, 0], [0, -1]] as const) {
            const nx = x + dx, ny = y + dy; if (!inMap(nx, ny)) continue; const n = idx(nx, ny);
            if (prev.has(n)) continue;
            if (rel && !reliefAllowsStep(rel, x, y, nx, ny)) continue;
            const v = occ[n];
            if (v === ROAD || v === PLAZAC) { prev.set(n, c); hit = n; break; }
            if (open(n)) { prev.set(n, c); q.push(n); }
          }
        }
        if (hit < 0) continue;
        for (let t = prev.get(hit)!; t >= 0; t = prev.get(t)!) occ[t] = ROAD;
        fronts.add(idx(fx, fy)); doorFronts.push({ x: fx, y: fy, kit: k.id });
      }
    }
  };
  if (stand) linkPictureDoors();
  // 숲 구성(stand)을 고른 게임: 덩이를 더 여러 번·더 크게(큰 나무 4~7그루) — 숲은 덤불 줄이 아니라 섞인 나무 덩이다.
  const groveMembers: number[] = [];
  // 큰 나무 자리 찾기(숲 구성): 마을의 빈 땅은 길·밭·집 사이 좁은 띠라 아무 칸이나 찍어서는 세 칸 넘는 나무가 거의 서지 못했다
  // (실측: 2,000칸 마을에 3×3 나무가 설 자리 25~70곳 — 아무 칸 149번 시도에 0그루). 빈 칸을 모두 훑어(순서는 칸·씨앗 해시) 큰 나무가 서는 자리에 세우고,
  // 선 나무 곁에 한두 그루를 붙여 덩이로 키운다. 길에서는 한 칸만 띄운다(나무와 길 사이로 사람이 지난다).
  if (stand && trees.length) {
    const bigPool = trees.map(K).filter((k) => k.w >= 3);
    const cellsFree: number[] = []; for (let c = 0; c < W * H; c += 1) if (occ[c] === FREE) cellsFree.push(c);
    cellsFree.sort((a, b) => ((Math.imul(a, 2654435761) ^ (seed * 40503)) >>> 0) - ((Math.imul(b, 2654435761) ^ (seed * 40503)) >>> 0));
    let budget = Math.max(6, Math.round((W * H) / (woodsLook === "groves" ? 110 : 160)));
    for (const c of cellsFree) {
      if (budget <= 0 || !bigPool.length) break;
      if (occ[c] !== FREE) continue;
      const k = choice(bigPool), x = (c % W) - Math.floor(k.w / 2), y = Math.floor(c / W) - k.h + 1;
      if (!treeFits(k, x, y, 1)) continue;
      claim(k, x, y, PROP, false); treeCount += 1; budget -= 1;
      const members = [{ x, y, w: k.w, h: k.h }];
      const more = ri(1, 3);
      for (let m = 0; m < more * 6 && members.length <= more; m += 1) {
        const k2 = K(plantPick(rand() < 0.7 || !shrubs.length ? trees : shrubs)), p = members[Math.floor(rand() * members.length)]!;
        const [x2, y2] = clumpNext(p, k2);
        if (treeFits(k2, x2, y2, 1)) { claim(k2, x2, y2, PROP, false); treeCount += 1; members.push({ x: x2, y: y2, w: k2.w, h: k2.h }); if (k2.w >= 3) budget -= 1; }
      }
      for (const m of members) groveMembers.push(idx(m.x + Math.floor(m.w / 2), m.y + m.h - 1));
    }
  }
  // 숲이 먼저인 마을(bodyNear)은 나무 무리를 더 세운다 — 마을 몸 바깥 띠는 숲과 나무 무리의 자리다(감독 2026-11-15).
  for (let t = 0; t < (stand ? (woodsLook === "groves" ? 44 : forestSet.size ? (bodyNear ? 40 : 18) : 36) : woodsLook === "groves" ? 30 : forestSet.size ? (bodyNear ? 20 : 8) : openLand ? 32 : 30) && trees.length; t += 1) {
    const cx = ri(1, W - 2), cy = ri(1, H - 2);
    if (at(cx, cy) !== FREE || distRoad[idx(cx, cy)]! < 3) continue;
    const n = stand ? ri(4, 7) : openLand ? ri(2, 3) : ri(3, 5);
    // 덩이는 붙여 키운다(2026-10-28 생활 마을 「흩뿌린 덤불」): 둘째 그루부터는 이미 선 그루 바로 곁(옆 한 키트 폭·위아래 한 칸)에만 —
    // 가운데서 ±3칸 아무 데나 두면 덤불이 1~2칸씩 떨어진 낱개로 고르게 흩어져 점박이·격자로 읽혔다.
    const members: { x: number; y: number; w: number; h: number }[] = []; let placed = 0;
    for (let m = 0; m < n * 8 && placed < n; m += 1) {
      const k = K(plantPick(rand() < (stand ? 0.85 : 0.75) ? trees : shrubs.length ? shrubs : trees));
      const p = members.length ? members[Math.floor(rand() * members.length)]! : undefined;
      const [x, y] = p ? clumpNext(p, k) : [cx - Math.floor(k.w / 2), cy - k.h + 1];
      if (treeFits(k, x, y, 2)) { claim(k, x, y, PROP, false); treeCount += 1; placed += 1; members.push({ x, y, w: k.w, h: k.h }); }
    }
    if (stand) for (const m of members) groveMembers.push(idx(m.x + Math.floor(m.w / 2), m.y + m.h - 1));
  }
  // 밑풀(숲 구성): 숲 덩이 가장자리와 나무 덩이 곁 빈 땅에 그 숲 바닥에 맞는 밑풀(고사리·버섯·그루터기·통나무·바위·들꽃)을 둔다 — 대여섯 칸에 하나.
  // 걷는 밑풀(고사리·버섯·돌·들꽃)은 바닥 소품, 막힌 밑풀(그루터기·통나무·바위)은 나무처럼 놓는다(길에서 두 칸 — treeFits).
  if (stand) {
    const under = have(stand.under).map(K);
    const spots: number[] = []; const mark = new Uint8Array(W * H);
    const add = (x: number, y: number) => { if (inMap(x, y) && occ[idx(x, y)] === FREE && !mark[idx(x, y)]) { mark[idx(x, y)] = 1; spots.push(idx(x, y)); } };
    for (const c of forestSet) { const x = c % W, y = (c - x) / W; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, 2], [1, 1], [-1, 1]] as const) add(x + dx, y + dy); }
    for (const c of groveMembers) { const x = c % W, y = (c - x) / W; for (let dy = -1; dy <= 1; dy += 1) for (let dx = -3; dx <= 3; dx += 1) add(x + dx, y + dy); }
    spots.sort((a, b) => ((Math.imul(a, 2654435761) ^ seed) >>> 0) - ((Math.imul(b, 2654435761) ^ seed) >>> 0));
    let budget = Math.ceil(spots.length / 5);
    for (const c of spots) {
      if (budget <= 0 || !under.length) break;
      const k = choice(under), x = c % W, y = Math.floor(c / W) - k.h + 1;
      if (!treeFits(k, x, y, 2)) continue;
      const walkOn = k.def.rows.every((row) => [...row.tiles, ...(row.upperTiles ?? [])].every((t) => t < 0 || ts.passability[t]?.down !== false));
      claim(k, x, y, walkOn ? FIELD : PROP, false);
      if (walkOn) for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) decalAt.add(idx(x + i, y + j));
      budget -= 1;
    }
  }
  // 남은 빈 땅: 큰 빈 덩이에만 작은 덩이(덤불 1~3 + 풀꽃 2~4)를 씨앗처럼 — 고르게 흩지 않는다(점박이 금지).
  // 풀밭 마을은 덩이 8칸까지, 모래·눈 마을은 트인 땅이 자연이라 30칸까지 둔다. 그다음 20×15 화면마다 빈 바닥 38% 이하로.
  const decals = have(spec.decals);
  // 시골 마을은 채우기도 덩이로 드문드문 — 낱 덤불을 고르게 흩지 않고 나무·덤불 무더기 몇과 정말 빈 풀밭을 남긴다
  const blobLimit = openLand ? 90 : ground.commons ? 40 : 14;
  let filler = 0;
  const bareBlobs = (limit: number): number[][] => {
    const seen = new Uint8Array(W * H); const out: number[][] = [];
    for (let c = 0; c < W * H; c += 1) {
      if (seen[c] || (occ[c] !== FREE && occ[c] !== POND_RING)) continue;
      const q = [c]; seen[c] = 1;
      for (let h = 0; h < q.length; h += 1) { const a = q[h]!, x = a % W, y = (a - x) / W;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { if (!inMap(x + dx, y + dy)) continue; const n = idx(x + dx, y + dy);
          if (!seen[n] && (occ[n] === FREE || occ[n] === POND_RING)) { seen[n] = 1; q.push(n); } } }
      if (q.length > limit) out.push(q);
    }
    return out;
  };
  const tuft = (cx: number, cy: number, grove = false): number => {
    let n = 0;
    // 숲 구성(stand)을 고른 게임은 채우기도 덩이로(나무·덤불 3~6) — 낱 덤불을 고르게 흩으면 «같은 간격의 점» 으로 읽힌다. 덩이가 크면 덩이 수가 줄어 빈터가 남는다.
    const items = grove || stand ? ri(3, 6) : ri(2, 3);
    const members: { x: number; y: number; w: number; h: number }[] = [];
    for (let m = 0; m < items * 4 && members.length < items && shrubs.length; m += 1) {
      const k = K(plantPick((stand ? trees.length && rand() < 0.5 : grove && trees.length && rand() < 0.6) ? trees : shrubs));
      const p = members.length ? members[Math.floor(rand() * members.length)]! : undefined; // 덩이로 붙여 키운다(위 낱 나무 덩이와 같은 규칙)
      const [x, y] = p ? clumpNext(p, k) : [cx, cy - k.h + 1];
      if (treeFits(k, x, y, 1)) { claim(k, x, y, PROP, false); n += 1; members.push({ x, y, w: k.w, h: k.h }); } }
    // 풀꽃 키트는 2×1 도 있다 — 키트 전체 칸이 빈 땅일 때만(길 위로 삐져나오지 않게)
    for (let m = 0; m < (openLand ? ri(0, 1) : ri(1, 2)) && decals.length; m += 1) {
      const k = K(choice(decals)); const x = cx + ri(-2, 2), y = cy + ri(-1, 1);
      if (!treeFits(k, x, y, 1)) continue;
      claim(k, x, y, FIELD, false); for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) decalAt.add(idx(x + i, y + j)); n += 1;
    }
    return n;
  };
  for (let pass = 0; pass < 8; pass += 1) {
    const blobs = bareBlobs(blobLimit); if (!blobs.length) break;
    for (const b of blobs) for (let t = 0; t < Math.max(1, Math.round(b.length / (blobLimit * 2.5))); t += 1) {
      const c = b[Math.floor(rand() * b.length)]!; filler += tuft(c % W, Math.floor(c / W), ground.commons);
    }
  }
  // 성벽 띠(WALLB) 칸은 화면 몫에서 뺀다 — 세면 성벽 앞 화면이 늘 「덜 비었다」로 나와 성벽 안쪽 아래 줄이 빈 모래 띠로 남았다(2026-10-22 VQA r7, 사막 성벽 마을)
  const openShare = (x0: number, y0: number) => { let n = 0, o = 0;
    for (let y = y0; y < Math.min(H, y0 + 15); y += 1) for (let x = x0; x < Math.min(W, x0 + 20); x += 1) {
      const c = idx(x, y), v = occ[c]!; if (v === WALLB) continue; n += 1;
      if (!cover[c] && (v === FREE || v === POND_RING || v === CLEAR || v === PROP || v === BLD || (v === FIELD && !decalAt.has(c)))) o += 1; }
    return n ? o / n : 0; };
  // 화면 창은 늘 20×15 온 창으로 잰다(2026-10-28 조선·생활 마을): 맵 끝 화면(아래 4줄·오른쪽 2열 같은 자투리 띠)을 따로 재면
  // 그 좁은 띠만 58% 로 채우느라 덤불·측백이 맵 가장자리를 따라 한 줄로 늘어섰다.
  // 채울 자리는 이미 있는 덩이(나무·덤불·소품·숲·집) 곁을 먼저 고른다 — 빈 땅 한가운데 낱개로 흩뿌리면 점박이로 읽혔다(덩이로 자라게).
  const nearClump = (x: number, y: number) => {
    for (let dy = -3; dy <= 3; dy += 1) for (let dx = -3; dx <= 3; dx += 1) {
      if (!inMap(x + dx, y + dy) || (dx === 0 && dy === 0)) continue; const v = occ[idx(x + dx, y + dy)];
      if (v === PROP || v === FOREST || v === BLD) return true;
    }
    return false;
  };
  const screens: [number, number][] = [];
  for (let y0 = 0; y0 < H; y0 += 15) for (let x0 = 0; x0 < W; x0 += 20) screens.push([Math.max(0, Math.min(x0, W - 20)), Math.max(0, Math.min(y0, H - 15))]);
  for (const [x0, y0] of screens) {
    for (let t = 0; t < 200 && openShare(x0, y0) > (openLand ? 0.74 : ground.commons ? 0.62 : 0.58); t += 1) {
      const x = x0 + ri(0, Math.min(19, W - 1 - x0)), y = y0 + ri(0, Math.min(14, H - 1 - y0));
      if (occ[idx(x, y)] !== FREE || distRoad[idx(x, y)]! < 2) continue;
      if (t < 150 && !nearClump(x, y)) continue;
      filler += tuft(x, y, openLand || ground.commons);
    }
  }
  // 시골 마을의 가장자리 띠(beodeulEarthDressing.ts): 흙 가장자리·물가를 따라 풀꽃·고사리·잔돌이 구간으로 번진다 — 걸어 넘는 한 칸 덧그림이다.
  if (ground.commons) {
    const dk = (re: RegExp) => decals.filter((id) => re.test(id) && K(id).w === 1 && K(id).h === 1);
    // 물 바로 옆 칸은 뺀다 — 물가 둑 덧그림이 그 칸을 덮고, 바다 쪽은 찍기가 «물 위» 로 거절한다
    const dry = (c: number) => { const x = c % W, y = (c - x) / W; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]] as const) { const v = at(x + dx, y + dy); if (v === WATERC || v === KEEP || v === 255) return false; } return true; };
    const drifts = planEdgeDrifts({ W, H, seed, free: (c) => occ[c] === FREE && !rampCells.has(c) && dry(c), earth: (c) => occ[c] === ROAD, water: (c) => occ[c] === WATERC, level: (c) => lv[c]!,
      flowers: dk(/wild-/), ferns: dk(/fern-|heath-/), stones: dk(/stones-/) });
    for (const d of drifts) { const k = K(d.kit), x = d.cell % W, y = (d.cell - x) / W; if (occ[d.cell] !== FREE) continue; claim(k, x, y, FIELD, false); decalAt.add(d.cell); filler += 1; }
  }

  // 성벽 마을의 성벽 안쪽 발치: 모래·눈 마을은 트인 땅이라 큰 빈 덩이 채우기가 성벽 앞 몇 줄에 거의 닿지 않아 빈 띠로 남았다
  // (2026-10-22 VQA r7, 사막 성벽 마을 아래쪽). 남·북 성벽 앞 두세 줄(성벽 발치 한 줄은 비움)에 4~8칸마다 작은 덩이(덤불·돌·풀꽃)를 둔다.
  if (wallLayout && openLand) {
    const WL = wallLayout;
    for (const [ya, yb] of [[WL.y1 - 5, WL.y1 - 3], [WL.y0 + 8, WL.y0 + 10]] as const)
      for (let x = WL.x0 + 4 + ri(0, 3); x < WL.x1 - 3; x += ri(4, 8)) {
        const y = ri(ya, yb); if (!inMap(x, y) || occ[idx(x, y)] !== FREE || distRoad[idx(x, y)]! < 2) continue;
        filler += tuft(x, y);
      }
  }

  planStep("밭·숲·덤불");
  linkPictureDoors();
  // 막다른 토막 다듬기: 이웃 포장 칸이 1개 이하인 길 칸(문 앞·맵 가장자리 제외)을 지운다 — 이음길 끝의 혹이 남지 않게
  {
    const front = new Set([...doorFronts.map((d) => idx(d.x, d.y)), ...keepRoad]);
    const paved = (x: number, y: number) => { const v = at(x, y); return v === ROAD || v === PLAZAC || v === KEEP; };
    // 흩어진 마을의 갈래길은 마지막 집 문 앞까지 깎여야 한다 — 끝까지 반복
    for (let pass = 0; pass < (form === "plaza" ? 6 : W + H); pass += 1) {
      let removed = 0;
      for (let y = 1; y < H - 1; y += 1) for (let x = 1; x < W - 1; x += 1) {
        if (at(x, y) !== ROAD || front.has(idx(x, y))) continue;
        const n = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([dx, dy]) => paved(x + dx!, y + dy!)).length;
        if (n <= 1) { occ[idx(x, y)] = FREE; removed += 1; }
      }
      if (!removed) break;
    }
  }

  // 판석 조각 거두기: 앵커 문 맞은편 어귀 판석을 나중에 낸 갈래길이 가로질러 2~6칸 조각으로 쪼개면, 길과 따로 노는 돌바닥 조각 위에
  // 사과 상자 하나만 남았다(2026-10-29 야외 VQA vm2 flash jrpg 「돌바닥 조각 두 개가 잔디 위에 떠 있다」). 광장 형태가 아니면
  // 8칸 미만 판석 조각은 풀밭으로 되돌리고 그 위에만 선 소품도 거둔다.
  if (form !== "plaza") {
    const isPl = (c: number) => occ[c] === PLAZAC || (plazaSet.has(c) && occ[c] === PROP);
    const seenPl = new Uint8Array(W * H);
    for (let s0 = 0; s0 < W * H; s0 += 1) {
      if (seenPl[s0] || !isPl(s0)) continue;
      const comp: number[] = [s0]; seenPl[s0] = 1;
      for (let h = 0; h < comp.length; h += 1) { const c = comp[h]!, x = c % W;
        for (const n of [c - 1, c + 1, c - W, c + W]) if (n >= 0 && n < W * H && Math.abs((n % W) - x) <= 1 && !seenPl[n] && isPl(n)) { seenPl[n] = 1; comp.push(n); } }
      if (comp.length >= 8) continue;
      const inComp = new Set(comp);
      for (let k = stamps.length - 1; k >= 0; k -= 1) {
        const st = stamps[k]!; if (st.v !== PROP) continue;
        const kk = kitIndex.get(st.kit); if (!kk) continue;
        const cells: number[] = [];
        for (let j = 0; j < kk.h; j += 1) for (let i = 0; i < kk.w; i += 1) if (inMap(st.x + i, st.y + j)) cells.push(idx(st.x + i, st.y + j));
        if (!cells.length || !cells.some((c) => inComp.has(c))) continue;
        stamps.splice(k, 1); if ([...spec.trees, ...spec.shrubs, ...(spec.pond?.ringTrees ?? [])].includes(st.kit)) treeCount -= 1;
        for (const c of cells) { if (occ[c] === PROP) occ[c] = FREE; cover[c] = 0; plazaSet.delete(c); }
      }
      for (const c of comp) { if (occ[c] === PLAZAC) occ[c] = FREE; plazaSet.delete(c); }
    }
  }

  planStep("막다른 길 다듬기");
  // ---------- 11. 칠하기 ----------
  const map = draft.maps[mapId]!;
  const tileOf = (surf: Surface, x: number, y: number): number => {
    if ("kit" in surf) { const k = kitIndex.get(surf.kit); if (!k) return map.lowerTiles[idx(x, y)]!; const r = k.def.rows[y % k.h]!; const t = r.tiles[x % k.w]!; return t >= 0 ? t : k.def.rows[0]!.tiles[0]!; }
    return -1;
  };
  const fill = (rect: { x: number; y: number; w: number; h: number }, material: string, clearUpper?: boolean, exact?: boolean) => {
    try { fillRegionTool.run(draft, { mapId, rect, material, ...(clearUpper !== undefined ? { clearUpper } : {}), ...(exact ? { _exactCells: true } : {}) }); return true; } catch (e) { warnings.push(`칠하기 실패(${material}): ${(e as Error).message.slice(0, 80)}`); return false; }
  };
  const paintCells = (cells: Iterable<number>, surf: Surface, exact?: boolean) => {
    if ("kit" in surf) { for (const c of cells) { const x = c % W, y = (c - x) / W; map.lowerTiles[c] = tileOf(surf, x, y); map.upperTiles[c] = -1; } return; }
    // 재료: 행마다 연속 구간을 사각형으로
    const rows = new Map<number, number[]>(); for (const c of cells) { const y = Math.floor(c / W); const l = rows.get(y); if (l) l.push(c % W); else rows.set(y, [c % W]); }
    for (const [y, xs] of rows) { xs.sort((a, b) => a - b); let s = xs[0]!, p = s;
      for (let i = 1; i <= xs.length; i += 1) { const v = xs[i]; if (v === p + 1) { p = v; continue; } fill({ x: s, y, w: p - s + 1, h: 1 }, surf.mat, undefined, exact); if (v !== undefined) { s = v; p = v; } } }
  };
  beginConstructionTiles(draft.maps[mapId]!);
  const paintStep = (label: string, realizes: number[]) => logConstructionTiles(draft.maps[mapId]!, "paint", label, { realizes });
  // 바탕
  map.lowerTiles = new Array<number>(W * H).fill(737);
  map.upperTiles = new Array<number>(W * H).fill(-1);
  delete map.lowerOverlayTiles;
  delete map.upperOverlayTiles;
  delete map.lowerTileStacks;
  delete map.upperTileStacks;
  delete map.shadowBits;
  delete map.relief;
  if ("mat" in spec.base) fill({ x: 0, y: 0, w: W, h: H }, spec.base.mat, true);
  else { const all: number[] = []; for (let c = 0; c < W * H; c += 1) all.push(c); paintCells(all, spec.base); }
  paintStep("바탕 깔기", [FREE]);
  // 물(강·바다 = 버들항 물 오토타일, 못·늪 = 표본)
  const waterMat: number[] = [], roadCells: number[] = [], plazaPaint: number[] = [];
  for (let c = 0; c < W * H; c += 1) {
    const v = occ[c]!;
    if (v === WATERC && !surfaceAt.has(c)) waterMat.push(c);
    else if (v === ROAD) roadCells.push(c);
    else if (v === PLAZAC || (plazaSet.has(c) && v === PROP)) plazaPaint.push(c); // 광장 소품 밑도 판석
  }
  // 다리·잔교 자리(KEEP)도 물이다 — 키트가 위에 앉는다
  for (let c = 0; c < W * H; c += 1) if (occ[c] === KEEP && (spec.feature === "river" || spec.feature === "coast" || codeT)) waterMat.push(c);
  // 물·길 사이 아래 띠: 돌·잔교가 놓일 물을 먼저
  const bySurface = new Map<Surface, number[]>();
  for (const [c, s] of surfaceAt) { if (occ[c] === WATERC || occ[c] === POND_RING || occ[c] === FIELD || occ[c] === PROP) { const l = bySurface.get(s); if (l) l.push(c); else bySurface.set(s, [c]); } }
  for (const [s, cells] of bySurface) paintCells(cells, s);
  paintStep("물가·밭 바닥", spec.field?.sample ? [POND_RING, FIELD] : [POND_RING]);
  // 길 → 광장 → 물 순서: fill_region 은 「벽」과 1칸 틈을 메우므로 물이 먼저 있으면 물가 1칸 틈이 길로 메워져 혹이 생긴다
  // 읍의 광장: 테 한 줄은 길 포석(연석이 된다), 안은 그 게임의 광장 돌 한 가지 — 길과 한 번에 깔아 테가 들어오는 길과 이어진다
  const square = squareRing(W, H, squareCells);
  // 물가에 깎여 안이 조각난 광장은 테와 안을 나누지 않는다 — 통째로 길 포석(beodeulTownCore.squareInnerWhole)
  const squareWhole = squareInnerWhole(W, square.inner);
  const squareRingSet = new Set((squareWhole ? square.ring : squareCells).filter((c) => plazaPaint.includes(c)));
  paintCells([...roadCells.filter((c) => !trackCells.has(c) && !swampDeck.has(c)), ...squareRingSet], spec.road);
  // 단 위 윗길·오르막(풀밭 마을)은 모랫길 — 큰길 포석과 다른 밭길·고갯길
  paintCells(roadCells.filter((c) => trackCells.has(c)), { mat: SAND_PATH });
  paintCells([...gateTrack].filter((c) => occ[c] === CLEAR || fenceGates.includes(c)), { mat: SAND_PATH });
  paintStep("길 깔기", [ROAD]);
  {
    const inner = new Set(squareWhole && squareFloor.kit && kitIndex.has(squareFloor.kit) ? square.inner.filter((c) => plazaPaint.includes(c)) : []);
    paintCells([...plazaPaint.filter((c) => !squareRingSet.has(c) && !inner.has(c) && !quaySet.has(c)), ...courtUnder.filter((c) => occ[c] === BLD || occ[c] === PROP)], spec.plaza);
    // 포구의 돌 둑: 시골 포구는 광장 재료가 흙이므로 둑은 판석 재료로 따로 깐다(어구 밑도)
    if (quaySet.size) paintCells([...quaySet].filter((c) => occ[c] === PLAZAC || occ[c] === PROP), { mat: PLAZA });
    if (inner.size) paintCells(inner, { kit: squareFloor.kit! });
  }
  paintStep("광장 판석", [PLAZAC]);
  // 늪 수상 마을: 물 위 집 마루·널길 — 널판 바닥 표본(광장과 같은 deck)
  if (swampDeck.size) { paintCells([...swampDeck].filter((c) => occ[c] !== WATERC), spec.plaza); paintStep("늪 널판 마루·널길", [CLEAR]); }
  // 자연 물은 정한 칸만 칠한다 — 틈 메우기가 물가의 한 칸 뭍(계획은 빈 땅)을 물 오토타일로 메우면 둑도 물결도 없는 네모 물판이 뭍에 남았다(포구 곶).
  if (waterMat.length) paintCells(waterMat, { mat: WATER }, naturalWater);
  // 자연 물: 운하 오토타일의 돌 둑 가장자리 대신 몸통 물 한 가지만 1층에 두고, 둑은 2층 덧그림이 그린다(아래 12b).
  const canal = ts.autotileGroups?.find((g) => g.id === "beodeul_canal_lake_47");
  const canalMembers = new Set(canal?.memberTileIds ?? []);
  const fullWater = canal?.variantMap?.["255"] ?? -1;
  const flattenWater = () => {
    if (!naturalWater || fullWater < 0) return;
    const m = draft.maps[mapId]!;
    for (let c = 0; c < W * H; c += 1) if ((occ[c] === WATERC || occ[c] === KEEP) && canalMembers.has(m.lowerTiles[c]!)) m.lowerTiles[c] = fullWater;
  };
  flattenWater();
  paintStep("물 넣기", [WATERC, KEEP]);

  // ---------- 12. 찍기 ----------
  let stamped = 0, failed = 0, flooded = 0;
  let natureStats = { overlay: 0, shadowCells: 0, forestCells: 0 };
  const treeKits = new Set([...spec.trees, ...spec.shrubs, ...(spec.pond?.ringTrees ?? [])]);
  const stampKind = (s: Stamp): string => s.v === BLD ? (anchors.includes(s.kit) ? "큰 건물" : "집")
    : treeKits.has(s.kit) ? "나무·덤불" : s.v === FIELD || decalAt.has(idx(s.x, s.y)) ? "풀꽃·밭" : "소품";
  const kindTotal = new Map<string, number>(), kindSeen = new Map<string, number>();
  for (const s of stamps) { const kind = stampKind(s); kindTotal.set(kind, (kindTotal.get(kind) ?? 0) + 1); }
  // 나중에 걷어 낼 수 있는 찍기(나무·덤불·풀꽃·소품 — 기록하지 않는 것)는 찍기 전 네 층을 남긴다(13 앞에서 갇힌 빈터를 여는 데 쓴다)
  const undo = new Map<Stamp, { w: number; h: number; layers: number[][]; placementId?: string }>();
  const shadowOwner = new Map<number, Stamp>();
  const failedStamps = new Set<Stamp>(); // 찍기가 거절된 것 — 장면의 조각이면 그 장면은 깨진 것이다
  const reviewedStamps: Stamp[] = [];
  // 숲 구성의 «다른 개체» 그림: 같은 킷의 나무가 가까이(일곱 칸 안) 서면 서로 다른 그림 번호를 준다 — 같은 도장이 나란히 서지 않게.
  const treePicks = new Map<Stamp, number>();
  if (stand) {
    const done: { s: Stamp; pick: number }[] = [];
    for (const s of stamps) {
      const pictures = standKitPictures(TS_ID, gameLook?.stand, s.kit);
      if (pictures < 2) continue;
      let pick = lookHash(`tree|${seed}|${s.kit}|${s.x}|${s.y}`) % pictures;
      const near = new Set(done.filter((d) => d.s.kit === s.kit && Math.abs(d.s.x - s.x) <= 7 && Math.abs(d.s.y - s.y) <= 7).map((d) => d.pick));
      for (let tries = 0; tries < pictures && near.has(pick); tries += 1) pick = (pick + 1) % pictures;
      treePicks.set(s, pick); done.push({ s, pick });
    }
  }
  for (const s of stamps) {
    const k = kitIndex.get(s.kit); if (!k) { failed += 1; warnings.push(`키트 없음: ${s.kit}`); continue; }
    const rect = { x: s.x, y: s.y, w: k.w, h: k.h };
    const before = s.record ? captureStructureTiles(draft.maps[mapId]!, rect) : null;
    if (!s.record && (s.v === PROP || s.v === FIELD)) {
      const mm = draft.maps[mapId]!; const layers: number[][] = [[], [], [], []];
      for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) { const c = inMap(s.x + i, s.y + j) ? idx(s.x + i, s.y + j) : -1; for (const L of [1, 2, 3, 4] as const) layers[L - 1]!.push(c < 0 ? -1 : layerTileAt(mm, L, c)); }
      undo.set(s, { w: k.w, h: k.h, layers });
    }
    const prevPlacementCount = draft.maps[mapId]!.structurePlacements?.length ?? 0;
    const hasMapStandOverride = Boolean(draft.maps[mapId]?.tilesetLook?.stand && treeKits.has(s.kit));
    const propFallbackKey = !activeKitLook() && (!s.record || hasMapStandOverride) ? `town|${mapId}|${seed}` : undefined;
    try {
      const put = () => withoutAutoShadow(() => withTreePick(treePicks.get(s), () => stampObjectTool.run(draft, { objectId: `kit:${TS_ID}/${s.kit}`, mapId, x: s.x, y: s.y })));
      const runPut = () => (roofsAsked ? withoutHouseSet(put) : put());
      if (propFallbackKey) withKitLook(propFallbackKey, () => withoutHouseSet(put)); else runPut();
      stamped += 1;
    }
    catch (e) {
      failedStamps.add(s);
      // 물 칠하기의 한 칸 틈 메우기가 물로 바꾼 뭍 칸(계획은 뭍)에 선 소품: 발이 물 위라 놓이지 않는다. 계획이 틀린 것이 아니라 칠하기가 물가를 편 것이라
      // 찍기 실패로 세지 않고 따로 센다(data.stampFlooded) — 그 소품이 장면의 조각이면 장면은 깨진 것으로 걷힌다(failedStamps).
      // 종류가 있는 마을만(열쇠도 이름도 없는 마을의 결과 글은 전과 같다).
      if (villageKind && !s.record && [...Array(k.w * k.h).keys()].some((n) => { const x = s.x + (n % k.w), y = s.y + Math.floor(n / k.w); if (!inMap(x, y)) return false; const c = idx(x, y); return occ[c] !== WATERC && occ[c] !== KEEP && canalMembers.has(draft.maps[mapId]!.lowerTiles[c]!); })) { flooded += 1; continue; }
      failed += 1; if (failed <= 3) warnings.push(`찍기 실패 ${s.kit}@(${s.x},${s.y}): ${(e as Error).message.slice(0, 200)}`); continue; }
    if (reviewedPrefix(s.kit)) reviewedStamps.push(s);
    const existing = draft.maps[mapId]!.structurePlacements;
    const added = existing && existing.length > prevPlacementCount ? existing[existing.length - 1] : undefined;
    if (before) {
      if (added && added.x === rect.x && added.y === rect.y) {
        delete added.source;
      } else {
        appendStructurePlacement(draft.maps[mapId]!, { kitId: s.kit, rect, before });
      }
    } else if (added) {
      const u = undo.get(s);
      if (u) u.placementId = added.id;
    }
    // 물레방아 맨 아래 줄은 운하 돌 둑에 맞춘 물보라 기둥(반투명 파란 막대)이라 들판 물에서는 떠 보인다 — 바퀴가 물에 잠긴 모습으로 둔다
    if (s.kit === "bd-pick-riverside-mill-waterwheel" && naturalWater) for (let i = 0; i < k.w; i += 1) if (inMap(s.x + i, s.y + k.h - 1)) draft.maps[mapId]!.upperTiles[idx(s.x + i, s.y + k.h - 1)] = -1;
    const kind = stampKind(s); const n = (kindSeen.get(kind) ?? 0) + 1; kindSeen.set(kind, n);
    logConstructionTiles(draft.maps[mapId]!, "stamp", `${kind} ${n}/${kindTotal.get(kind)}`, { rect, major: s.v === BLD });
  }
  // 흙 마당 안 우물·소품 밑도 흙 — 찍은 뒤에 칠한다(먼저 칠하면 그 칸이 길이라 «길을 막는다» 고 찍기가 거절된다)
  if (earthUnder.length) paintCells(earthUnder.filter((c) => occ[c] === PROP), spec.road, true);
  // 허용 건물의 그림자·기초는 모든 키트를 찍은 뒤 빈 칸에만 — 한 칸 넓은 그림자가 이웃 나무·소품 자리를 미리 막지 않게
  for (const s of reviewedStamps) stampReviewedCompanions(draft.maps[mapId]!, ts, s.kit, s.x, s.y);
  for (const b of [bridge, millBridge]) {
    if (!b) continue; const bridge = b;
    const br = kitIndex.get(bridge.kit);
    if (br) { try { withoutAutoShadow(() => stampObjectTool.run(draft, { objectId: `kit:${TS_ID}/${bridge.kit}`, mapId, x: bridge.x, y: bridge.y })); stamped += 1; } catch (e) { failed += 1; warnings.push(`다리: ${(e as Error).message.slice(0, 160)}`); } }
    if (br) logConstructionTiles(draft.maps[mapId]!, "stamp", "다리", { rect: { x: bridge.x, y: bridge.y, w: br.w, h: br.h }, major: true });
    // 돌다리 상판(가운데 두 줄)은 큰 마름돌 벽면 그림이라 길이 벽에 막힌 것처럼 보였다(2026-10-28 장부 120 「다리가 벽처럼 보임」).
    // 상판 두 줄과 양 끝 길 마감 칸을 그 줄의 큰길 포석으로 바꿔 길이 다리 위로 이어지게 한다 — 뒷난간·앞난간·아치 줄은 그대로.
    if (br && bridge.kit === "bd-pick-mountain-pass-stone-bridge") {
      const m = draft.maps[mapId]!;
      for (const y of [bridge.y + 1, bridge.y + 2]) {
        const src: number[] = [];
        for (let x = bridge.x - 2; x >= Math.max(0, bridge.x - 6); x -= 1) if (occ[idx(x, y)] === ROAD) src.push(m.lowerTiles[idx(x, y)]!);
        for (let x = bridge.x + br.w + 1; x <= Math.min(W - 1, bridge.x + br.w + 5); x += 1) if (occ[idx(x, y)] === ROAD) src.push(m.lowerTiles[idx(x, y)]!);
        if (!src.length) continue;
        const cells: number[] = [];
        for (let x = bridge.x; x < bridge.x + br.w; x += 1) cells.push(x);
        for (const x of [bridge.x - 1, bridge.x + br.w]) if (inMap(x, y) && occ[idx(x, y)] === ROAD) cells.push(x);
        cells.forEach((x, i) => { m.lowerTiles[idx(x, y)] = src[i % src.length]!; });
      }
    }
  }

  // 울타리: 공용 기초 칩셋(beodeul_ground)의 숲 울타리 조각을 이 타일셋에 옮겨 층 3에 잇는다
  if (fenceAt.size) {
    // 조각 그림은 자연 덧그림 팩(beodeul_nature)의 울타리 조각 — 통행·우선순위는 공용 기초 칩셋의 숲 울타리 가로 조각을 따른다(막힘, 3층)
    const common = draft.tilesets.beodeul_ground ??= createBeodeulGroundTileset(); ensureBeodeulGroundReferences(common);
    const srcH = groundCatalog.recipes.find((r) => r.id === "bdg-woodland-fence-horizontal")!.rows[0]![0]!;
    const nat = natureTileset();
    const pieces = BEODEUL_NATURE.fence;
    const tr = translateTiles(nat, ts, new Set([...fenceAt.values()].map((k) => pieces[k])));
    for (const to of tr.map.values()) { ts.priority[to] = common.priority[srcH]!; ts.passability[to] = structuredClone(common.passability[srcH]!); }
    for (const [c, kind] of fenceAt) setLayerTileAt(draft.maps[mapId]!, 3, c, tr.map.get(pieces[kind])!);
    logConstructionTiles(draft.maps[mapId]!, "stamp", "울타리", { major: false });
  }

  // ---------- 12b. 자연 덧그림(2층): 물가 둑 → 풀밭 가장자리 → 그림자 ----------
  {
    const m = draft.maps[mapId]!;
    flattenWater();
    const want = new Map<number, number>(); // 칸 → beodeul_nature 칸 번호
    const N8 = [[-1, -1], [0, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [0, 1], [1, 1]] as const;
    const maskOf = (c: number, same: (n: number) => boolean) => {
      const x = c % W, y = (c - x) / W; let mask = 0;
      N8.forEach(([dx, dy], b) => { const nx = x + dx, ny = y + dy; if (!inMap(nx, ny) || same(idx(nx, ny))) mask |= 1 << b; });
      return mask;
    };
    // 자연 물(강·바다): 물가 둑과 깊이 띠 — 2층 덧그림이라 1층 물의 물결이 비치고 통행·«물인가» 검사는 그대로다(beodeulWater.ts)
    if (naturalWater) layBeodeulWaterSurface(m, lookTs, { seed, wet: (n) => occ[n] === WATERC || occ[n] === KEEP, open: (c) => (occ[c] === WATERC || occ[c] === KEEP) && m.lowerTiles[c] === fullWater && layerTileAt(m, 2, c) < 0 });
    // 설원 얼음 못: 눈 둑 / 늪: 물은 이끼 둑, 이끼 늪 칸은 진흙 둑 — 칸 모양 네모 가장자리를 둥글게
    if (theme === "snow" && pondCells.length) {
      const pond = new Set(pondCells);
      for (const c of pond) { const t = BEODEUL_NATURE.bankSnow[maskOf(c, (n) => pond.has(n))]!; if (t >= 0) want.set(c, t); }
    }
    if (spec.feature === "bog") {
      const water = new Set(pondCells);
      // 널판 마루·널길 곁 물은 둑 없이 물 그대로(마루가 물 위에 바로 선다)
      for (const c of water) { const t = BEODEUL_NATURE.bankBog[maskOf(c, (n) => water.has(n) || onWater.has(n) || swampDeck.has(n))]!; if (t >= 0 && layerTileAt(m, 2, c) < 0) want.set(c, t); }
      for (const c of bogRing) { const t = BEODEUL_NATURE.bankMud[maskOf(c, (n) => bogRing.has(n) || water.has(n))]!; if (t >= 0 && layerTileAt(m, 2, c) < 0) want.set(c, t); }
    }
    if (lawnOverlay && lawnSet.size) {
      const pond = new Set(pondCells);
      for (const c of lawnSet) {
        const t = pond.has(c) ? BEODEUL_NATURE.bankLawn[maskOf(c, (n) => pond.has(n))]! : BEODEUL_NATURE.edgeLawn[maskOf(c, (n) => lawnSet.has(n))]!;
        if (t >= 0) want.set(c, t);
      }
    }
    // 숲 수관: 숲 칸마다 이웃 비트·P×P 위상으로 고른 수관 칸(막힘 ×), 숲 바로 남쪽 빈 칸에는 물결치는 그늘(★)
    const canopyAt = new Map<number, number>();
    // 숲 수관(2026-10-22 「숲 오토타일을 제대로」): 풀밭·설원 숲 덩이 모두 이어진 수관 오토타일 한 장 — 숲 칸마다 이웃 비트·P×P 위상 수관(막힘 ×),
    // 숲 남쪽 바로 아래 빈 칸에는 물결치는 숲 그늘·이끼 치마(★). 짙은 풀 위 낱 나무(composer, 10-20)는 듬성듬성한 과수원·네모 짙은 풀 판으로 읽혀 걷었다.
    if (canopyStyle && forestSet.size) {
      const plan = planBeodeulCanopy(W, H, canopyStyle, forestSet, (s) => occ[s] !== WATERC && occ[s] !== KEEP && occ[s] !== FOREST && layerTileAt(m, 2, s) < 0 && !want.has(s) && !rampCells.has(s) && lv[s] === lv[s - W], (a, b) => lv[a] === lv[b]);
      for (const [c, t] of plan.canopy) canopyAt.set(c, t);
      for (const [c, t] of plan.shade) want.set(c, t);
    }
    // 그림자: 찍힌 키트마다 그 그림 모양으로 잰 그림자(나무·야자·선인장 = 밑동 타원, 집·소품·바위 = 오른쪽 아래로 비낀 그림자)
    // 2층 덧그림은 ★(통행 + 상위) — 통행은 위층부터 ★·빈칸을 건너뛰고 처음 만난 타일이 정하므로 ○ 로 두면 물·이끼 늪의 × 를 덮어
    // 물 위를 걷게 된다(openwiki/editor-ai-tools.md 「나무 밑 그림자」 같은 함정). 2층은 캐릭터 밑 묶음이라 상위여도 인물 아래에 그린다.
    // 길·광장 칸은 2층이 길 가장자리 그림이라 차 있어 그림자를 두지 않는다(4층은 상위면 인물 위에 그려지므로 쓰지 않는다).
    let shadowCells = 0;
    const kitDefById = new Map((ts.structureKits ?? []).map((kit) => [kit.id, kit] as const));
    const wantTreeShadow = new Map<number, number>();
    for (const st of stamps) {
      if (st.v === FIELD) continue;
      const kitDef = kitDefById.get(st.kit);
      const kitDim = kitIndex.get(st.kit);
      const treeSh = resolveBeodeulTreeShadow(kitDef, kitDim?.w ?? kitDef?.width ?? 1, kitDim?.h ?? kitDef?.height ?? 1);
      if (treeSh) {
        treeSh.rows.forEach((row, j) => row.forEach((t, i) => {
          if (t < 0) return; const x = st.x + treeSh.dx + i, y = st.y + treeSh.dy + j; if (!inMap(x, y)) return;
          const c = idx(x, y); if (occ[c] === WATERC || occ[c] === KEEP || occ[c] === FOREST || want.has(c) || wantTreeShadow.has(c) || layerTileAt(m, 2, c) >= 0) return;
          if (hasTerrain && (lv[c] !== LV(st.x, st.y + (kitDim?.h ?? 1) - 1) || rampCells.has(c))) return;
          wantTreeShadow.set(c, t); shadowCells += 1; shadowOwner.set(c, st);
        }));
        continue;
      }
      const sh = BEODEUL_NATURE.shadows[st.kit]; if (!sh) continue;
      sh.rows.forEach((row, j) => row.forEach((t, i) => {
        if (t < 0) return; const x = st.x + sh.dx + i, y = st.y + sh.dy + j; if (!inMap(x, y)) return;
        const c = idx(x, y); if (occ[c] === WATERC || occ[c] === KEEP || occ[c] === FOREST || want.has(c) || wantTreeShadow.has(c) || layerTileAt(m, 2, c) >= 0) return;
        if (hasTerrain && (lv[c] !== LV(st.x, st.y + (kitDim?.h ?? 1) - 1) || rampCells.has(c))) return; // 단 너머·경사로에는 그림자를 두지 않는다
        want.set(c, t); shadowCells += 1; shadowOwner.set(c, st);
      }));
    }
    if (want.size || canopyAt.size || wantTreeShadow.size) {
      if (want.size || canopyAt.size) {
        const nat = natureTileset();
        const tr = translateTiles(nat, ts, new Set([...want.values(), ...canopyAt.values()]));
        const blocked = new Set(canopyAt.values());
        for (const [from, to] of tr.map) {
          ts.priority[to] = "upper";
          ts.passability[to] = blocked.has(from) ? { up: false, down: false, left: false, right: false } : { up: true, down: true, left: true, right: true };
        }
        for (const [c, t] of want) setLayerTileAt(m, 2, c, tr.map.get(t)!);
        // 남쪽도 숲인 수관 칸은 3층 — 2층은 높이 지형 동서 끝 1px 선보다 먼저 그려져 그 선이 숲을 갈랐다(writeBeodeulCanopy 와 같은 규칙)
        for (const [c, t] of canopyAt) setLayerTileAt(m, c + W < W * H && canopyAt.has(c + W) ? 3 : 2, c, tr.map.get(t)!);
        // 숲 구성을 고른 게임: 수관 위로 솟은 나무 머리(4층) — 수관 오토타일의 여섯 칸 주기를 자리 해시로 깬다
        if (stand && canopyAt.size) raiseBeodeulCrowns(m, lookTs, new Set(canopyAt.keys()), seed);
      }
      if (wantTreeShadow.size) {
        const trTree = translateTiles(beodeulTreeShadowSource(), ts, new Set(wantTreeShadow.values()));
        for (const [, to] of trTree.map) {
          ts.priority[to] = "upper";
          ts.passability[to] = { up: true, down: true, left: true, right: true };
        }
        for (const [c, t] of wantTreeShadow) setLayerTileAt(m, 2, c, trTree.map.get(t)!);
      }
      logConstructionTiles(m, "stamp", canopyAt.size ? "물가·숲 수관·그림자" : "물가·그림자", { major: false });
    }
    natureStats = { overlay: want.size + wantTreeShadow.size + canopyAt.size, shadowCells, forestCells: canopyAt.size };
  }

  // 마감 점검: 도시 형태 자(check_city_form 과 같은 계산)가 짚는 막다른 토막을 바탕으로 되돌린다(문 앞 칸은 두고)
  {
    const front = new Set([...doorFronts.map((d) => idx(d.x, d.y)), ...keepRoad]);
    for (let pass = 0; pass < 3; pass += 1) {
      const report = analyzeCityForm(draft, draft.maps[mapId]!);
      const cells: number[] = [];
      for (const d of report.deadEnds) {
        const [x, y] = d.at;
        // 한 칸 혹만 지운다 — 폭 2~3 토막은 방향을 모르는 채 지우면 이음길을 갉아먹는다(실측: 사막 seed 11 이음길 소실)
        if (d.kind === "cell") cells.push(idx(x, y));
      }
      const drop = [...new Set(cells)].filter((c) => !front.has(c) && occ[c] === ROAD);
      if (!drop.length) break;
      for (const c of drop) occ[c] = FREE;
      if ("mat" in spec.base) for (const c of drop) fill({ x: c % W, y: Math.floor(c / W), w: 1, h: 1 }, spec.base.mat);
      else paintCells(drop, spec.base);
    }
  }

  logConstructionTiles(draft.maps[mapId]!, "tidy", "막다른 길 정리");
  // 막다른 길을 깎아 아무 데도 안 오르게 된 경사로(갈래길 끝이 언덕 앞에서 깎인 것)는 경사로 표시를 지운다 —
  // 경사로 칸이 길이 아니거나, 오르막 끝·내리막 끝 칸이 길도 경사로도 아니면 지우고, 줄 전체가 지워질 때까지 되풀이
  if (rampCells.size) {
    const DV: Record<number, [number, number]> = { 1: [0, -1], 2: [0, 1], 3: [1, 0], 4: [-1, 0] };
    const pathy = (c: number) => occ[c] === ROAD || occ[c] === PLAZAC || occ[c] === KEEP;
    for (let changed = true; changed;) {
      changed = false;
      for (const c of [...rampCells]) {
        const [dx, dy] = DV[((ramps[c]! - 1) % 4) + 1]!; /* 5~8 = 같은 방향 계단 */ const x = c % W, y = (c - x) / W;
        const ends = [[x + dx, y + dy], [x - dx, y - dy]].map(([X, Y]) => (inMap(X!, Y!) ? idx(X!, Y!) : -1));
        if (!pathy(c) || ends.some((n) => n < 0 || !(pathy(n) || ramps[n] === ramps[c]))) { ramps[c] = 0; rampCells.delete(c); changed = true; }
      }
    }
    rampCount = 0; { const seen = new Set<number>(); for (const c of rampCells) { if (seen.has(c)) continue; rampCount += 1; const q = [c]; seen.add(c);
      for (let h = 0; h < q.length; h += 1) { const a = q[h]!, x = a % W, y = (a - x) / W; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { if (!inMap(x + dx, y + dy)) continue; const n = idx(x + dx, y + dy); if (rampCells.has(n) && !seen.has(n)) { seen.add(n); q.push(n); } } } } }
  }

  // 나루 널다리: 물 위 칸마다 어촌 포구 「서쪽 작은 부두」(1칸 폭 널판, 1층 땅 타일 — 걸음) 가운데 줄을 깐다. 물가 덧그림(12b)이 끝난 뒤라 둑 덧칠이 널판을 덮지 않는다.
  // (징검돌 1×1 은 위층 장식(decal)이라 게임 화면에서 그려지지 않았고 정적 그림에서도 점 몇 개로만 보였다 — 2026-10-29 게임 캡처.)
  if (fordStones.length || pierStones.length) {
    const plank = kitIndex.get("bd-pick-fishing-port-jetty-west");
    const mids = (plank?.def.rows ?? []).map((r) => r.tiles?.[0] ?? -1).filter((t) => t >= 0);
    const m = draft.maps[mapId]!;
    if (mids.length) for (const [i, f] of [...fordStones, ...pierStones.map((c) => ({ c, kit: "" }))].entries()) {
      m.lowerTiles[f.c] = mids[1 + (i % Math.max(1, mids.length - 1))] ?? mids[0]!;
      for (const L of [2, 3, 4] as const) setLayerTileAt(m, L, f.c, -1);
      stamped += 1;
    }
  }
  // ---------- 12c. 지형을 맵에 싣는다 ----------
  // 0단계 지형 + 3b 경사로를 map.relief 로. 칠하기·찍기 도구는 높이를 모르므로 찍기가 끝난 뒤에 넣는다(마을이 이미 지형을 따라 앉았다).
  let stairTiles = 0;
  let reliefInfo: { terrain: string; note: string; levels: Record<string, number>; ramps: number; cuts: number; fails: number; straddle: number; rampsOffRoad: number; roadOnRim?: number; lowered?: number; climbs?: number; stairTiles?: number } | null = null;
  {
    const m0 = draft.maps[mapId]!;
    if (hasTerrain && rel && lv.some((v) => v > 0)) {
      m0.relief = { ...rel, levels: Array.from(lv), ramps: ramps.slice(), style: tilesetLookReliefStyle(TS_ID, gameLook, RELIEF_STYLE[theme]) };
      invalidateReliefSlopes(m0.relief);
      // 강이 단을 넘는 자리의 폭포(절벽면 그림 + 물마루·용소) — beodeulWater.ts
      if (naturalWater) hangBeodeulWaterfalls(m0, lookTs, (c) => occ[c] === WATERC || occ[c] === KEEP);
      // 계단 칸 그림(2026-10-30 「경사로를 전부 계단으로 — 버들항 칩셋 계단 조각」): 남북으로 오르는 계단 칸의 1층을 칩셋 돌계단 조각 화소 그대로 —
      // 폭 1·2 계단은 왕도 선착 계단 윗칸(bd-capital-quay-steps-w/-e 0줄, 양옆 볼돌 — 아랫칸은 물이 비쳐 안 쓴다)을 세로로 되풀이(폭 2 = 서·동 한 줄씩),
      // 폭 3 이상은 bd-mpart-stairs 가운데 세 열(왼끝 1열·가운데 2열·오른끝 3열), 아래부터 조각 아랫줄·윗줄을 번갈아(단 1 = 두 칸, 단 2 = 세 칸). *-steps 양식은 계단을 비탈 높이로 잇고 그 칸의 1층 타일을 그대로 그린다.
      // 동서로 오르는 계단 조각은 칩셋에 없다 — 코드 지형의 길 찾기는 단을 남북으로만 건넌다(beodeulCodeLayout climbNS).
      {
        const quay = kitIndex.get("bd-capital-quay-steps-w"), quayE = kitIndex.get("bd-capital-quay-steps-e") ?? quay, mp = kitIndex.get("bd-mpart-stairs");
        const tileAt = (k: Kit | undefined, col: number, row: number) => k?.def.rows[row]?.tiles?.[col] ?? -1;
        const ns = (c: number) => { const v = ramps[c]!; return v > 0 && ((v - 1) % 4 === 0 || (v - 1) % 4 === 1); };
        const seenS = new Uint8Array(W * H);
        for (let c0 = 0; c0 < W * H; c0 += 1) {
          if (seenS[c0] || !ns(c0)) continue;
          const fl = [c0]; seenS[c0] = 1;
          for (let h = 0; h < fl.length; h += 1) { const c = fl[h]!, x = c % W, y = (c - x) / W;
            for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { if (!inMap(x + dx, y + dy)) continue; const n = idx(x + dx, y + dy); if (!seenS[n] && ns(n)) { seenS[n] = 1; fl.push(n); } } }
          const xs = fl.map((c) => c % W), ys = fl.map((c) => Math.floor(c / W));
          const x0 = Math.min(...xs), x1 = Math.max(...xs), y1 = Math.max(...ys);
          for (const c of fl) {
            const x = c % W, y = Math.floor(c / W), row = (y1 - y) % 2 === 0 ? 1 : 0;
            // 3판(2026-10-30 ab20 「계단이 사다리·철로처럼 보인다」): 선착 계단 윗칸(양옆 볼돌 기둥)을 세로로 되풀이하면 사다리로 읽혔다 —
            // 폭과 상관없이 넓은 돌계단 bd-mpart-stairs 로(0·4열은 빈 칸): 폭 1 = 가운데 2열, 폭 2 이상 = 왼끝 1열·오른끝 3열 + 가운데 2열 되풀이.
            const wS = x1 - x0 + 1;
            const t = mp ? tileAt(mp, wS === 1 ? 2 : x === x0 ? 1 : x === x1 ? 3 : 2, row) : tileAt(x === x0 ? quay : quayE, 0, 0);
            if (t < 0) continue;
            m0.lowerTiles[c] = t; for (const L of [2, 3, 4] as const) setLayerTileAt(m0, L, c, -1);
            stairTiles += 1;
          }
        }
      }
      const counts: Record<string, number> = {}; for (const v of lv) counts[v] = (counts[v] ?? 0) + 1;
      // 자가 점검: 두 단에 걸친 찍기(다리·물 위 소품은 0단 물 위라 제외 대상이 아니다 — 물과 둑은 0단), 길이 아닌 경사로 칸
      let straddle = 0;
      for (const st of stamps) { const k = kitIndex.get(st.kit); if (!k) continue; const set = new Set<number>();
        for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) if (inMap(st.x + i, st.y + j)) set.add(lv[idx(st.x + i, st.y + j)]!);
        if (set.size > 1) { straddle += 1; if (straddle <= 3) warnings.push(`두 단에 걸친 키트 ${st.kit}@(${st.x},${st.y})`); } }
      const rampsOffRoad = [...rampCells].filter((c) => occ[c] !== ROAD && occ[c] !== PLAZAC).length;
      // 절벽 끝 위의 길 칸(바로 남쪽이 낮은 단이고 경사로가 아닌 칸) — 경사로 윗 층계참은 뺀다
      let roadOnRim = 0;
      for (let c = 0; c < W * H - W; c += 1) if ((occ[c] === ROAD || occ[c] === PLAZAC) && lv[c + W]! < lv[c]! && !rampCells.has(c + W)) roadOnRim += 1;
      reliefInfo = { terrain: terrain.name, note: terrain.note, levels: counts, ramps: rampCount, cuts: cutCells, fails: rampFails, straddle, rampsOffRoad, roadOnRim, lowered, climbs: climbs.length, stairTiles };
      logConstructionTiles(m0, "stamp", "지형 높이", { major: false });
    } else {
      delete m0.relief;
      reliefInfo = { terrain: terrain.name, note: terrain.note, levels: { 0: W * H }, ramps: 0, cuts: 0, fails: 0, straddle: 0, rampsOffRoad: 0 };
    }
  }

  // ---------- 12d. 성벽 둘레(walls) ----------
  // 비워 둔 띠에 성벽을 싣는다. 길이 가로 성벽(북·남)을 지나는 곳은 4×8 성문루(가운데 두 열 통로), 세로 성벽(서·동)을 지나는 곳은 쪽문 문루(성벽 위로 솟은 네모 문루 ★ + 터널 입 그늘).
  // 망루는 성문과 겹치지 않는 후보 자리에, 계단은 북쪽 성벽 안쪽 앞면에서 아래 땅이 걸을 수 있는 자리 둘.
  let wallInfo: { gates: WallGate[]; gaps: WallGap[]; towers: WallTower[]; stairs: number[]; blockedRoads: number; southGateRoad?: { x: number; from: number } } | null = null;
  if (wallLayout) {
    const L = wallLayout, mw = draft.maps[mapId]!;
    const roadAt = (x: number, y: number) => inMap(x, y) && (occ[idx(x, y)] === ROAD || occ[idx(x, y)] === PLAZAC);
    const runs = (n: number, hit: (i: number) => boolean, lo: number, hi: number): [number, number][] => {
      const out: [number, number][] = []; let a = -1;
      for (let i = lo; i <= hi + 1; i += 1) { const h = i <= hi && i < n && hit(i); if (h && a < 0) a = i; if (!h && a >= 0) { out.push([a, i - 1]); a = -1; } }
      return out;
    };
    let blockedRoads = 0;
    const gates: WallGate[] = [], gaps: WallGap[] = [];
    // 2026-10-22 조수 시험(「남쪽에 성문 하나」): 길이 성벽을 지나는 곳마다 문을 내니 동서에 틈 셋, 남문은 남동 모서리 곁에 섰다.
    // 이제 성문 쪽(wallGate)마다 가운데에 가장 가까운 길 하나만 성문루가 되고, 나머지 성벽을 지나는 길은 성벽 안에서 끊는다(풀밭으로 되돌림).
    // 서·동 틈은 wallSideGaps 일 때만. 성문 쪽에 지나는 길이 없으면 큰길에서 맵 끝까지 두 칸 길을 낸다(걷어 낼 수 있는 덤불·소품만 치움).
    const wg = options.wallGate ?? "S";
    const gateSides: ("N" | "S")[] = wg === "N" || wg === "NE" || wg === "NW" ? ["N"] : wg === "NS" ? ["S", "N"] : ["S"];
    const bandRows = (side: "N" | "S") => [0, 1, 2, 3, 4, 5].map((i) => (side === "N" ? L.y0 : L.y1) + i); // 윗면 두 줄 + 앞면 네 줄
    const gxMin = L.x0 + 4, gxMax = L.x1 - 4;
    const gateTargetX = wg === "NE" || wg === "SE" ? Math.max(gxMin, gxMax - 2) : wg === "NW" || wg === "SW" ? Math.min(gxMax, gxMin + 2) : W / 2;
    const owner = new Map<number, Stamp>();
    for (const [st, u] of undo) if (st.v === PROP) for (let j = 0; j < u.h; j += 1) for (let i = 0; i < u.w; i += 1) if (inMap(st.x + i, st.y + j)) owner.set(idx(st.x + i, st.y + j), st);
    const open = (c: number) => occ[c] === FREE || occ[c] === CLEAR || occ[c] === WALLB || occ[c] === ROAD || occ[c] === PLAZAC || (occ[c] === PROP && owner.has(c));
    const doorFrontsSet = new Set(doorFronts.map((d) => idx(d.x, d.y)));
    // 읍의 포장 중심부: 풀로 되돌린 칸(끊은 길·걷어 낸 소품 자리)이 성벽 안이면 안뜰 판석으로 다시 깐다 — 돌바닥에 풀 조각이 남지 않게
    const recourt = (cells: readonly number[]) => { if (ground.pavedCore && "mat" in spec.plaza) paintCells(cells.filter((c) => !L.inBand(c % W, Math.floor(c / W))), spec.plaza, true); };
    const dropProps = (cells: number[]) => {
      const drop = new Set<Stamp>();
      for (const c of cells) { const o = owner.get(c); if (o) drop.add(o); }
      const asked = new Set(cells), stray: number[] = [];
      for (const st of drop) {
        const u = undo.get(st)!;
        for (let j = 0; j < u.h; j += 1) for (let i = 0; i < u.w; i += 1) { const x = st.x + i, y = st.y + j; if (!inMap(x, y)) continue; const c = idx(x, y);
          for (const Lr of [1, 2, 3, 4] as const) setLayerTileAt(mw, Lr, c, u.layers[Lr - 1]![j * u.w + i]!);
          if (occ[c] === PROP) { occ[c] = FREE; if (!asked.has(c)) stray.push(c); } owner.delete(c); }
        for (const [c, ow] of shadowOwner) if (ow === st) { setLayerTileAt(mw, 2, c, -1); shadowOwner.delete(c); }
        if (u.placementId && mw.structurePlacements) mw.structurePlacements = mw.structurePlacements.filter((p) => p.id !== u.placementId);
        undo.delete(st); stamps.splice(stamps.indexOf(st), 1); if (treeKits.has(st.kit)) treeCount -= 1;
      }
      // 걷어 낸 소품이 길 밖으로 걸친 칸: 찍기 전 1층을 되돌리면 그 사이 바뀐 땅(지운 옛 길의 가장자리)이 되살아난다
      // (2026-10-22 VQA r7: 남문 새 길 옆 열에 길 가장자리가 번지고 그 위에 들꽃) — 바닥 재료로 다시 칠한다
      if (stray.length) { if ("mat" in spec.base) for (const c of stray) fill({ x: c % W, y: Math.floor(c / W), w: 1, h: 1 }, spec.base.mat); else paintCells(stray, spec.base); recourt(stray); }
    };
    // 길 재료로 칠한다(가장자리 오토타일이 이어진다) — 길 칸 하나를 복사하면 네모 판석이 줄지어 보였다(r4)
    const paveCells = (cells: number[]) => {
      const fresh = cells.filter((c) => occ[c] !== ROAD && occ[c] !== PLAZAC);
      if (!fresh.length) return;
      for (const c of fresh) { for (const Lr of [2, 3, 4] as const) setLayerTileAt(mw, Lr, c, -1); occ[c] = ROAD; }
      // 정확한 칸만(틈 메우기 끔) — 틈 메우기가 새 길 옆 길 아닌 칸에 길 가장자리를 번지게 했고 그 위에 들꽃이 남았다(2026-10-22 VQA r7, 남문 새 길)
      paintCells(fresh, spec.road, true);
    };
    let southSpur: { x: number; from: number } | null = null;
    for (const side of gateSides) {
      const rows = bandRows(side);
      const cand = runs(W, (x) => rows.some((y) => roadAt(x, y)), L.x0 + 1, L.x1 - 1)
        .map(([a, b]) => ({ gx: Math.max(gxMin, Math.min(gxMax, b - a + 1 >= 2 ? a + Math.floor((b - a - 1) / 2) : a)), a, b }))
        .filter((r) => r.gx <= r.b && r.gx + 1 >= r.a) // 성문 통로가 그 길에 걸쳐야 한다(모서리에 붙은 길은 성문이 못 된다)
        .sort((p, q) => Math.abs(p.gx + 1 - gateTargetX) - Math.abs(q.gx + 1 - gateTargetX));
      // 목표 위치(가운데 또는 동/서 편향)에서 폭의 12% 안에 지나는 길이 있으면 그 길이 성문. 아니면 목표 쪽으로 새 길을 먼저 내 보고, 못 내면 그 길을 쓴다.
      if (cand[0] && Math.abs(cand[0].gx + 1 - gateTargetX) <= W * 0.12) { gates.push({ side, x: cand[0].gx }); continue; }
      // 목표 위치에서 가까운 두 열 중 안쪽 길에서 맵 끝까지 빈 곳에 길을 낸다
      const cols = [...Array(W).keys()].filter((x) => x >= gxMin && x <= gxMax && (!cand[0] || Math.abs(x + 1 - gateTargetX) <= W * 0.18)).sort((p, q) => Math.abs(p + 1 - gateTargetX) - Math.abs(q + 1 - gateTargetX));
      let made = false;
      for (const cx of cols) {
        let top = -1;
        // 한 칸 폭 오솔길(설원·사막)도 잇는다 — 두 칸 모두 길이어야 하면 설원 마을 남문이 남동 모서리 곁으로 밀렸다(2026-10-22 r8)
        if (side === "S") { for (let y = L.y1 - 3; y > L.y0 + 6; y -= 1) if (roadAt(cx, y) || roadAt(cx + 1, y)) { top = y; break; } }
        else for (let y = L.y0 + 7; y < L.y1 - 2; y += 1) if (roadAt(cx, y) || roadAt(cx + 1, y)) { top = y; break; }
        if (top < 0) continue;
        const cells: number[] = [];
        const ys = side === "S" ? [...Array(H - top - 1).keys()].map((i) => top + 1 + i) : [...Array(top).keys()];
        let ok = true;
        for (const y of ys) for (const x of [cx, cx + 1]) { const c = idx(x, y); if (!open(c) || (lv[c] ?? 0) !== 0) ok = false; cells.push(c); }
        if (!ok) continue;
        dropProps(cells); paveCells(cells);
        if (side === "S") southSpur = { x: cx, from: top + 1 };
        gates.push({ side, x: cx }); made = true; break;
      }
      if (!made && cand[0]) { gates.push({ side, x: cand[0].gx }); made = true; }
      if (!made) warnings.push(`${side === "S" ? "남" : "북"}쪽 성문루 자리를 못 찾았다 — 안쪽 길에서 맵 끝까지 빈 두 칸 줄이 없다.`);
    }
    if (options.wallSideGaps === true) for (const side of ["W", "E"] as const) {
      const x = side === "W" ? L.x0 : L.x1;
      for (const [a, b] of runs(H, (y) => roadAt(x, y), L.y0 + 2, L.y1 - 1)) {
        // 쪽문 문루(윗면이 길 위 두세 줄까지 올라간다)가 모서리 망루(북 y0−2..y0+6, 남 y1−2..)와 겹치지 않게 — 모서리에 붙은 길은 성벽이 막는다(r18)
        if (a < L.y0 + 10 || b > L.y1 - 4) continue;   // r19: 남쪽 모서리 망루(y1−2 부터)와 한 줄 이상 띄운다
        if (gaps.some((g) => g.side === side && a - 4 <= g.y + g.rows)) continue;
        gaps.push({ side, y: a, rows: b - a + 1 });
      }
    }
    // 남기는 길: 성문 통로 두 열(성문 머리 한 줄 위부터 맵 끝까지), 틈 줄(성벽 열부터 맵 끝까지). 그 밖에 성벽 띠·성벽 밖의 길은 풀밭으로.
    const keep = new Set<number>();
    for (const g of gates) {
      const yw = g.side === "S" ? L.y1 : L.y0;
      const ys = g.side === "S" ? [...Array(H - (yw - 2)).keys()].map((i) => yw - 2 + i) : [...Array(yw + 8).keys()];
      const cells = ys.filter((y) => inMap(0, y)).flatMap((y) => [idx(g.x, y), idx(g.x + 1, y)]);
      dropProps(cells); paveCells(cells); for (const c of cells) keep.add(c);
    }
    for (const g of gaps) for (let y = g.y; y < g.y + g.rows; y += 1) for (let x = 0; x < W; x += 1) if (g.side === "W" ? x <= L.x0 + 1 : x >= L.x1 - 1) keep.add(idx(x, y));
    const cut: number[] = [];
    for (let c = 0; c < W * H; c += 1) {
      if (occ[c] !== ROAD && occ[c] !== PLAZAC) continue;
      const x = c % W, y = (c - x) / W;
      if (keep.has(c) || !(x <= L.x0 + 1 || x >= L.x1 - 1 || y <= L.y0 + 5 || y >= L.y1)) continue;
      cut.push(c);
    }
    if (cut.length) {
      // 끊긴 길 수: 성벽 띠를 지나던 길 줄기
      const seen = new Set<number>();
      for (const c of cut) { if (seen.has(c)) continue; blockedRoads += 1; const q = [c]; seen.add(c);
        for (let h = 0; h < q.length; h += 1) { const d = q[h]!, x = d % W; for (const n of [d - 1, d + 1, d - W, d + W]) if (n >= 0 && n < W * H && Math.abs((n % W) - x) <= 1 && !seen.has(n) && cut.includes(n)) { seen.add(n); q.push(n); } } }
      for (const c of cut) occ[c] = WALLB;
      // 끊긴 길이 성벽 앞에서 토막으로 끝나지 않게(2026-10-22 조수 시험 판정 「길이 성벽에 막혀 갈 곳을 잃는다」):
      // 성벽 띠에 닿은 끊긴 줄기를 안쪽으로 따라가며, 옆으로 갈라지는 길·문 앞·광장이 나올 때까지 지운다.
      const doorFront = new Set(doorFronts.map((d) => idx(d.x, d.y)));
      const isRoad = (x: number, y: number) => inMap(x, y) && occ[idx(x, y)] === ROAD;
      const trimmed: number[] = [];
      const trimRun = (cells: (k: number) => [number, number][], side: (k: number) => [number, number][], k0: number, step: number, kEnd: number) => {
        for (let k = k0; k !== kEnd; k += step) {
          const line = cells(k);
          if (!line.every(([x, y]) => isRoad(x, y) && !doorFront.has(idx(x, y)) && !keep.has(idx(x, y)))) return;
          if (side(k).some(([x, y]) => inMap(x, y) && (occ[idx(x, y)] === ROAD || occ[idx(x, y)] === PLAZAC))) return; // 갈림목
          const next = cells(k + step);
          if (!next.some(([x, y]) => isRoad(x, y) || (inMap(x, y) && occ[idx(x, y)] === PLAZAC))) return; // 안쪽이 끊겼으면 손대지 않는다
          for (const [x, y] of line) { occ[idx(x, y)] = WALLB; trimmed.push(idx(x, y)); }
        }
      };
      const cutSet = new Set(cut);
      const spans = (hit: (i: number) => boolean, lo: number, hi: number) => runs(hi + 1, hit, lo, hi);
      for (const [a, b] of spans((y) => cutSet.has(idx(L.x0 + 1, y)), L.y0 + 2, L.y1 - 1))
        trimRun((x) => [...Array(b - a + 1).keys()].map((i) => [x, a + i]), (x) => [[x, a - 1], [x, b + 1]], L.x0 + 2, 1, L.x1 - 2);
      for (const [a, b] of spans((y) => cutSet.has(idx(L.x1 - 1, y)), L.y0 + 2, L.y1 - 1))
        trimRun((x) => [...Array(b - a + 1).keys()].map((i) => [x, a + i]), (x) => [[x, a - 1], [x, b + 1]], L.x1 - 2, -1, L.x0 + 2);
      for (const [a, b] of spans((x) => cutSet.has(idx(x, L.y0 + 5)), L.x0 + 2, L.x1 - 2))
        trimRun((y) => [...Array(b - a + 1).keys()].map((i) => [a + i, y]), (y) => [[a - 1, y], [b + 1, y]], L.y0 + 6, 1, L.y1 - 1);
      for (const [a, b] of spans((x) => cutSet.has(idx(x, L.y1)), L.x0 + 2, L.x1 - 2))
        trimRun((y) => [...Array(b - a + 1).keys()].map((i) => [a + i, y]), (y) => [[a - 1, y], [b + 1, y]], L.y1 - 1, -1, L.y0 + 6);
      const repaint = [...cut, ...trimmed];
      if ("mat" in spec.base) for (const c of repaint) fill({ x: c % W, y: Math.floor(c / W), w: 1, h: 1 }, spec.base.mat);
      else paintCells(repaint, spec.base);
      recourt(repaint);
    }
    // 성문 길이 마을 길망에 닿게(2026-10-22 r3: 끊긴 길을 줄기째 지우자 성문 안쪽 두 칸 길만 섬처럼 남았다):
    // 성문 머리 위 칸에서 성벽 안쪽 길·광장까지 빈 땅으로 가장 짧은 길을 찾아 두 칸 폭으로 깐다(걷어 낼 수 있는 소품만 치움).
    for (const g of gates) {
      const inner = g.side === "S" ? L.y1 - 2 : L.y0 + 7, dir = g.side === "S" ? -1 : 1;
      const target = (c: number) => (occ[c] === ROAD || occ[c] === PLAZAC) && !keep.has(c);
      const inside = (x: number, y: number) => x > L.x0 + 1 && x < L.x1 - 2 && y > L.y0 + 6 && y < L.y1 - 1;
      const starts = [idx(g.x, inner), idx(g.x + 1, inner)];
      if ([g.x - 1, g.x, g.x + 1, g.x + 2].some((x) => inMap(x, inner + dir) && target(idx(x, inner + dir))) || [g.x - 1, g.x + 2].some((x) => target(idx(x, inner)))) continue;
      const prev = new Map<number, number>(); const q = [...starts]; for (const c of starts) prev.set(c, -1);
      let hit = -1;
      for (let h = 0; h < q.length && hit < 0; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W;
        for (const [dx, dy] of [[0, dir], [-1, 0], [1, 0], [0, -dir]] as const) { const nx = x + dx, ny = y + dy; if (!inside(nx, ny) || !inside(nx + 1, ny)) continue;
          const n = idx(nx, ny); if (prev.has(n)) continue;
          if (target(n) || target(idx(nx + 1, ny))) { prev.set(n, c); hit = n; break; }
          if (!open(n) || !open(idx(nx + 1, ny)) || (lv[n] ?? 0) !== 0 || (lv[idx(nx + 1, ny)] ?? 0) !== 0 || doorFrontsSet.has(n)) continue;
          prev.set(n, c); q.push(n); } }
      if (hit < 0) { warnings.push(`${g.side === "S" ? "남" : "북"}문 안쪽 길을 마을 길에 잇지 못했다(빈 땅이 막혔다).`); continue; }
      const path: number[] = [];
      for (let c = prev.get(hit)!; c >= 0; c = prev.get(c)!) { path.push(c, c + 1); }
      dropProps(path); paveCells(path);
    }
    // 성벽이 끊은 길이 성벽 안에서 토막으로 남는다(2026-10-22 r3 판정 「길 끝이 목적지 없이 끊기는 토막」 — 굽은 큰길은 옆 칸이 길이라
    // 위 줄기 깎기가 갈림목으로 보고 멈췄다). 성벽 없는 같은 마을은 막다른 길이 0 이므로, 성벽 마을의 막다른 길은 성벽이 만든 것이다.
    // 도시 형태 자가 짚는 끝 줄을 한 줄씩 걷어 갈림목·문 앞·광장에 닿을 때까지 되풀이한다(성문 길·문 앞은 두고).
    {
      const front = new Set([...doorFrontsSet, ...keepRoad, ...keep]);
      // 집 문으로 가는 길은 막다른 길이어도 남긴다 — 성문 길에서 길을 따라 각 문 앞(과 그 옆 길 칸)까지 가장 짧은 줄기를 지킨다
      {
        const pathy = (c: number) => occ[c] === ROAD || occ[c] === PLAZAC;
        const prev = new Int32Array(W * H).fill(-2); const q: number[] = [];
        for (const c of keep) if (pathy(c)) { prev[c] = -1; q.push(c); }
        for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W;
          for (const n of [c - 1, c + 1, c - W, c + W]) if (n >= 0 && n < W * H && Math.abs((n % W) - x) <= 1 && prev[n] === -2 && pathy(n)) { prev[n] = c; q.push(n); } }
        for (const d of doorFronts) { const dc = idx(d.x, d.y);
          const ends = [dc, dc - 1, dc + 1, dc + W].filter((n) => n >= 0 && n < W * H && prev[n] !== -2);
          const end = ends[0]; if (end === undefined) continue;
          for (let c = end; c >= 0; c = prev[c]!) front.add(c); }
        // 길은 두 칸 폭으로 그려진다 — 지킨 줄기 옆 길 칸도 지켜야 한 칸 폭으로 깎여 풀밭처럼 그려지지 않는다(2026-10-22 VQA: 북쪽 집 문 앞이 풀로 보였다)
        // 지킨 칸과 2×2 길 덩이를 이루는 칸만 더한다 — 한 칸 폭 오솔길(설원·사막)의 곁가지·한 칸 혹은 지키지 않는다
        const sq = (x: number, y: number) => x >= 0 && y >= 0 && x + 1 < W && y + 1 < H && [idx(x, y), idx(x + 1, y), idx(x, y + 1), idx(x + 1, y + 1)].every(pathy);
        for (const c of [...front]) { const x = c % W, y = (c - x) / W;
          for (const [ox, oy] of [[-1, -1], [0, -1], [-1, 0], [0, 0]] as const) if (sq(x + ox, y + oy))
            for (const n of [idx(x + ox, y + oy), idx(x + ox + 1, y + oy), idx(x + ox, y + oy + 1), idx(x + ox + 1, y + oy + 1)]) front.add(n); }
      }
      const peeled: number[] = [];
      for (let pass = 0; pass < 48; pass += 1) {
        const report = analyzeCityForm(draft, mw);
        const drop = new Set<number>();
        for (const d of report.deadEnds) { const cap = (d.cells ?? [d.at]).map(([x, y]) => idx(x, y));
          if (cap.some((c) => front.has(c))) continue;
          for (const c of cap) if (occ[c] === ROAD) drop.add(c); }
        if (!drop.size) break;
        for (const c of drop) { occ[c] = FREE; peeled.push(c); }
        if ("mat" in spec.base) for (const c of drop) fill({ x: c % W, y: Math.floor(c / W), w: 1, h: 1 }, spec.base.mat);
        else paintCells([...drop], spec.base);
        recourt([...drop]);
      }
      if (peeled.length) logConstructionTiles(mw, "tidy", "성벽이 끊은 길 토막 정리");
    }
    const used = (side: "N" | "S", x0: number, x1: number) => gates.some((g) => g.side === side && x1 >= g.x - 2 && x0 <= g.x + 3);
    const towers = L.towers.filter((t) => (t.corner === true || (t.x >= L.x0 + 3 && t.x + 2 <= L.x1 - 3)) && !used(t.side, t.x - 1, t.x + 3)
      && [0, 1, 2].every((i) => [...Array(9).keys()].every((j) => { const y = (t.side === "S" ? L.y1 : L.y0) - 2 + j; return !roadAt(t.x + i, y) && (!inMap(t.x + i, y) || occ[idx(t.x + i, y)] === WALLB); })));
    const stairs: number[] = [];
    // 옆 계단 3×4(x..x+2, 북쪽 앞면 네 줄): 왼쪽 아래(x, y0+5)에서 땅(x, y0+6 → y0+7)으로 내려선다
    const stairOk = (x: number) => x > L.x0 + 2 && x + 2 < L.x1 - 2 && !used("N", x - 1, x + 3) && !towers.some((t) => t.side === "N" && x <= t.x + 3 && x + 2 >= t.x - 1)
      && !stairs.some((s) => Math.abs(s - x) < 6) && [FREE, ROAD, PLAZAC, CLEAR].includes(occ[idx(x, L.y0 + 7)]!) && (lv[idx(x, L.y0 + 7)] ?? 0) === 0;
    // 계단 자리도 seed 로(늘 양 끝 대칭 둘이면 마을마다 같은 틀로 보였다, r8)
    const sh = (k: number) => (Math.imul((seed | 0) + k * 7919, 2654435761) >>> 0);
    const STAIR_SETS = [[0.1 + (sh(1) % 34) / 100, 0.56 + (sh(2) % 34) / 100], [0.1 + (sh(3) % 70) / 100]];
    for (const want of STAIR_SETS[sh(4) % 3 === 0 ? 1 : 0]!.map((f) => Math.round(W * f) - (f > 0.5 ? 2 : 0))) for (let d = 0; d <= 6; d += 1) { const x = want + (d % 2 ? -1 : 1) * Math.ceil(d / 2); if (stairOk(x)) { stairs.push(x); break; } }
    // 원하는 자리가 다 막혔으면 가운데에서 바깥으로 훑어 하나는 둔다(성벽 위로 오를 길이 없으면 망루가 장식이 된다)
    if (!stairs.length) for (let d = 0; d < W; d += 1) { const x = (W >> 1) + (d % 2 ? -1 : 1) * Math.ceil(d / 2); if (stairOk(x)) { stairs.push(x); break; } }
    const plan: TownWallPlan = { x0: L.x0, y0: L.y0, x1: L.x1, y1: L.y1, gates, gaps, towers, stairs };
    // 성문 통로 두 칸의 바닥은 길로(폭 1 길이면 옆 칸도), 성문 앞뒤 한 칸도 길에 잇는다
    const roadTile = (() => { for (let c = 0; c < W * H; c += 1) if (occ[c] === ROAD) return mw.lowerTiles[c]!; return -1; })();
    for (const g of gates) {
      const yw = g.side === "S" ? L.y1 : L.y0;
      for (let cy = -2; cy <= 7; cy += 1) for (const cx of [g.x, g.x + 1]) {
        const y = yw + cy; if (!inMap(cx, y)) continue; const c = idx(cx, y);
        if (occ[c] !== ROAD && occ[c] !== PLAZAC && roadTile >= 0) { mw.lowerTiles[c] = roadTile; setLayerTileAt(mw, 2, c, -1); setLayerTileAt(mw, 3, c, -1); setLayerTileAt(mw, 4, c, -1); occ[c] = ROAD; }
      }
    }
    stampTownWall(mw, plan, theme === "snow" ? "snow" : theme === "desert" ? "desert" : null);
    logConstructionTiles(mw, "stamp", "성벽 둘레", { major: true });
    if (blockedRoads) warnings.push(`성벽이 길 ${blockedRoads}곳을 막았다(모서리·성문 곁에 붙은 길).`);
    // 읍의 포장 중심부: 성벽 띠 안쪽에 풀로 남은 칸(성벽 조각이 얹히지 않은 띠 칸)도 안뜰 판석으로 — 성벽 발치까지 돌바닥이다
    if (ground.pavedCore && "mat" in spec.plaza) {
      const grassTile = (c: number) => ((ts.tileMeta?.[mw.lowerTiles[c]!]?.tags ?? []) as readonly string[]).includes("grass");
      const bare: number[] = [];
      for (let y = L.y0; y <= L.y1 + 1; y += 1) for (let x = L.x0; x <= L.x1; x += 1) { const c = idx(x, y);
        if (inMap(x, y) && occ[c] === WALLB && grassTile(c) && layerTileAt(mw, 3, c) < 0 && layerTileAt(mw, 4, c) < 0) bare.push(c); }
      paintCells(bare, spec.plaza, true);
    }
    wallInfo = { gates, gaps, towers, stairs, blockedRoads, ...(southSpur ? { southGateRoad: southSpur } : {}) };
  }

  // ---------- 13. 문 앞 도달(입구 = 큰길 서쪽 끝) ----------
  const m = draft.maps[mapId]!;
  const pass = (t: number) => { if (t < 0) return true; const p = ts.passability?.[t]; return !p || p.up || p.down || p.left || p.right; };
  // 네 층을 다 본다 — 2층(숲 수관 밑동 줄·물가 둑)·4층을 빼고 보면 숲 덩이의 남쪽 줄을 «걸어 지나간다» 고 세어, 숲과 덤불에 갇힌 빈터를 닿는 곳으로 알았다
  // (2026-11-12 실측: 강가 50×40 에서 엔진은 113칸을 못 닿는데 시공기는 «갇힌 칸 0»).
  const walk = (x: number, y: number) => { if (!inMap(x, y)) return false; const c = idx(x, y); return pass(m.lowerTiles[c]!) && pass(m.upperTiles[c]!) && pass(layerTileAt(m, 2, c)) && pass(layerTileAt(m, 4, c)); };
  // 널다리 양끝(2026-10-30 씬 벤치 terra 「다리 판자가 물가에서 한 칸 떨어져 건널 수 없다」): 널판 줄마다 진행 방향 양끝 바깥 칸을 걸어 보고,
  // 걸을 수 없는 물 칸이면 널판을 한 칸씩 이어 깔고(4칸까지), 둑 덧그림 같은 위층이 막으면 위층을 걷는다. 그래도 못 닿으면 보고한다.
  let fordFixed = 0;
  if (fordStones.length) {
    const plank = kitIndex.get("bd-pick-fishing-port-jetty-west");
    const mids = (plank?.def.rows ?? []).map((r) => r.tiles?.[0] ?? -1).filter((t) => t >= 0);
    const fs = new Set(fordStones.map((f) => f.c));
    const bad: string[] = [];
    // 줄 방향은 이어진 널판 덩이의 긴 쪽 — 폭 2 길의 쌍둥이 칸은 옆에 붙어 있어 칸 하나만 보면 방향을 잘못 읽었다(강을 따라 널판을 깔았다, ab18 강가 시골)
    const dirOf = new Map<number, boolean>();
    for (const f of fordStones) {
      if (dirOf.has(f.c)) continue; const comp = [f.c]; dirOf.set(f.c, true);
      for (let i = 0; i < comp.length; i += 1) { const c = comp[i]!, cx = c % W, cy = (c - cx) / W; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { const n = idx(cx + dx, cy + dy); if (inMap(cx + dx, cy + dy) && fs.has(n) && !dirOf.has(n)) { dirOf.set(n, true); comp.push(n); } } }
      const xs = comp.map((c) => c % W), ys = comp.map((c) => Math.floor(c / W));
      // 가로세로가 같은 널판(두 칸 폭 강 × 두 칸 폭 길)은 위아래가 물이면 동서 다리다 — 남북 다리로 읽으면 끝 잇기가 널판을 강을 따라 길게 늘인다
      const spanY = Math.max(...ys) - Math.min(...ys), spanX = Math.max(...xs) - Math.min(...xs);
      const vert = spanY !== spanX ? spanY > spanX : !comp.some((c) => occ[c - W] === WATERC || occ[c + W] === WATERC);
      for (const c of comp) dirOf.set(c, vert);
    }
    for (const f of fordStones) {
      const x = f.c % W, y = (f.c - x) / W;
      const vert = dirOf.get(f.c)!;
      for (const sgn of [-1, 1]) {
        const [dx, dy] = vert ? [0, sgn] : [sgn, 0];
        if (fs.has(idx(x + dx, y + dy)) || !inMap(x + dx, y + dy)) continue; // 줄 안쪽이거나 맵 끝
        let k = 1, ok = false;
        for (; k <= 4; k += 1) {
          const nx = x + dx * k, ny = y + dy * k; if (!inMap(nx, ny)) { ok = true; break; }
          const n = idx(nx, ny);
          if (walk(nx, ny) && occ[n] !== WATERC) { ok = true; break; }
          if (occ[n] === WATERC && mids.length) { m.lowerTiles[n] = mids[1 % mids.length]!; for (const L of [2, 3, 4] as const) setLayerTileAt(m, L, n, -1); occ[n] = KEEP; fordFixed += 1; continue; }
          // 둑 덧그림·그림자 같은 위층만 막는 빈 땅(찍힌 건물·소품이 아닌 칸)이면 위층을 걷는다
          if (!walk(nx, ny) && (occ[n] === ROAD || occ[n] === FREE || occ[n] === CLEAR || occ[n] === POND_RING || occ[n] === KEEP)) { for (const L of [2, 3, 4] as const) setLayerTileAt(m, L, n, -1); if (walk(nx, ny)) { fordFixed += 1; ok = true; break; } }
          break;
        }
        if (!ok) bad.push(`(${x},${y})${vert ? (sgn < 0 ? "북" : "남") : (sgn < 0 ? "서" : "동")}`);
      }
    }
    if (fordFixed) warnings.push(`널다리 끝 ${fordFixed}칸을 물가까지 이었다.`);
    if (bad.length) warnings.push(`널다리 끝이 뭍에 닿지 않는다: ${bad.slice(0, 4).join(", ")}`);
  }
  // 입구: 큰길 서쪽 끝(물가 띠 마을은 들길 동쪽 끝)
  // 성벽 마을의 입구는 첫 성문루 바깥 끝(남문이면 맵 아래 끝, 북문이면 위 끝) — 다른 길은 성벽이 끊었다
  const gate0 = wallInfo?.gates[0];
  const entrance = gate0 ? { x: gate0.x, y: gate0.side === "S" ? H - 1 : 0 }
    : codePlan?.entrance ? codePlan.entrance
    : form === "riverbank" && entryLane ? { x: W - 1, y: yAt(entryLane, W - 1) ?? yMainBase } : { x: 0, y: yMainAt(0) };
  const startY = entrance.y;
  const reachMap = (): Uint8Array => {
    const seen = new Uint8Array(W * H); const q: number[] = [];
    for (let o = 0; o < 2; o += 1) if (walk(entrance.x, startY + o)) { seen[idx(entrance.x, startY + o)] = 1; q.push(idx(entrance.x, startY + o)); }
    for (let h = 0; h < q.length; h += 1) { const c = q[h]!, x = c % W, y = (c - x) / W;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { const nx = x + dx, ny = y + dy;
        if (walk(nx, ny) && !seen[idx(nx, ny)] && reliefAllowsStep(m.relief, x, y, nx, ny)) { seen[idx(nx, ny)] = 1; q.push(idx(nx, ny)); } } }
    return seen;
  };
  // 갇힌 빈터 열기(2026-10-11 「고립을 방지하라」): 높은 단 위 걸을 수 있는 칸이 집 뒤·나무 사이에 갇혀 입구에서 못 닿으면,
  // 그 빈터와 닿는 쪽 사이를 막은 나무·덤불·소품(기록하지 않은 찍기) 중 가장 작은 것을 걷어 낸다(찍기 전 네 층과 그 그림자를 되돌린다). 없어질 때까지.
  // 집·큰 건물 키트 사각형 안의 투명 귀퉁이 칸(박공 지붕 위 모서리)은 지붕 그림에 속한다 — 단 위 땅으로 세지 않는다
  // (실측: 포구 길가 88×56 seed 11 — 오르막 바로 옆 집 지붕 귀퉁이 한 칸이 절벽·경사로 옆구리·지붕에 둘러싸여 「못 닿는 단 위 칸」으로 셌다)
  const bldRect = new Set<number>();
  for (const st of stamps) if (st.v === BLD) { const k = kitIndex.get(st.kit); if (k) for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) if (inMap(st.x + i, st.y + j)) bldRect.add(idx(st.x + i, st.y + j)); }
  let opened = 0;
  // 평지 마을도 같다(2026-10-28 jrpg 버들마을: 밀밭 울타리·허수아비·나무가 북쪽 초원의 유일한 입구를 막아 초원 한 덩이가 통째로 갇혔다).
  // 높은 단이 아니면 여섯 칸 이상 덩이만 연다 — 숲 가장자리 나무 틈 한두 칸 때문에 숲을 갉지 않게.
  const frontCells = new Set(doorFronts.map((d) => idx(d.x, d.y)));
  const lostOf = (seen: Uint8Array): Set<number> => {
    const cand = new Set<number>();
    for (let c = 0; c < W * H; c += 1) if (!seen[c] && !fenceInside.has(c) && !bldRect.has(c) && occ[c] !== WATERC && walk(c % W, Math.floor(c / W))) cand.add(c);
    const out = new Set<number>(); const done = new Set<number>();
    for (const c0 of cand) {
      if (done.has(c0)) continue;
      const comp = [c0]; done.add(c0);
      for (let h = 0; h < comp.length; h += 1) { const c = comp[h]!, x = c % W, y = (c - x) / W;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { const nx = x + dx, ny = y + dy; if (!inMap(nx, ny)) continue; const n = idx(nx, ny); if (cand.has(n) && !done.has(n)) { done.add(n); comp.push(n); } } }
      if (comp.length >= 6 || comp.some((c) => lv[c]! > 0 || frontCells.has(c))) for (const c of comp) out.add(c); // 문 앞 칸이 든 덩이는 크기와 상관없이 연다
    }
    return out;
  };
  /** 걷어 낼 수 있는 찍기 하나를 되돌린다(찍기 전 네 층과 그 그림자). */
  const liftStamp = (best: Stamp): void => {
    const u = undo.get(best)!;
    for (let j = 0; j < u.h; j += 1) for (let i = 0; i < u.w; i += 1) { const x = best.x + i, y = best.y + j; if (!inMap(x, y)) continue; const c = idx(x, y);
      for (const L of [1, 2, 3, 4] as const) setLayerTileAt(m, L, c, u.layers[L - 1]![j * u.w + i]!);
      if (occ[c] === PROP || occ[c] === FIELD) occ[c] = FREE; }
    for (const [c, ow] of shadowOwner) if (ow === best) { setLayerTileAt(m, 2, c, -1); shadowOwner.delete(c); }
    if (u.placementId && m.structurePlacements) m.structurePlacements = m.structurePlacements.filter((p) => p.id !== u.placementId);
    undo.delete(best); stamps.splice(stamps.indexOf(best), 1); if (treeKits.has(best.kit)) treeCount -= 1;
    const slot = newObjectStamps.get(best); if (slot && newObjects[slot]) newObjects[slot] -= 1;
  };
  for (let it = 0; it < 60; it += 1) {
    const seen = reachMap();
    const lost = lostOf(seen);
    if (!lost.size) break;
    // 닿는 칸에서 갇힌 칸까지, 걷어 낼 찍기를 가장 적게 지나는 길(0-1 BFS: 빈 땅 0, 걷어 낼 찍기에 들어갈 때 1)
    const owner = new Map<number, Stamp>();
    for (const [st, u] of undo) for (let j = 0; j < u.h; j += 1) for (let i = 0; i < u.w; i += 1) if (inMap(st.x + i, st.y + j)) owner.set(idx(st.x + i, st.y + j), st);
    const dist = new Int32Array(W * H).fill(1 << 30), prev = new Int32Array(W * H).fill(-1); const dq: number[] = []; let head = 0;
    const deque: number[] = []; // 다음 비용 단계(걷어 낼 찍기를 하나 더 지나는 칸)
    for (let c = 0; c < W * H; c += 1) if (seen[c]) { dist[c] = 0; dq.push(c); }
    let hit = -1;
    for (let round = 0; round < 8 && hit < 0; round += 1) {
      while (head < dq.length && hit < 0) {
        const c = dq[head++]!; const x = c % W, y = (c - x) / W;
        if (lost.has(c)) { hit = c; break; }
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
          const nx = x + dx, ny = y + dy; if (!inMap(nx, ny)) continue; const n = idx(nx, ny);
          const on = owner.get(n);
          if (!on && !walk(nx, ny)) continue;
          if (!reliefAllowsStep(m.relief, x, y, nx, ny)) continue;
          const cost = on && on !== owner.get(c) ? 1 : 0;
          const nd = dist[c]! + cost; if (nd >= dist[n]!) continue;
          dist[n] = nd; prev[n] = c; (cost ? deque : dq).push(n);
        }
      }
      if (hit >= 0) break;
      dq.push(...deque.splice(0)); // 다음 비용 단계
    }
    if (hit < 0) break;
    const drop = new Set<Stamp>(); for (let t = hit; t >= 0; t = prev[t]!) { const on = owner.get(t); if (on) drop.add(on); }
    if (!drop.size) break;
    for (const best of drop) { liftStamp(best); opened += 1; }
  }
  // 새 종류 기물이 길목에 섰으면 걷어 낸다(beodeulObjectSets.ts): 위의 열기는 여섯 칸 넘는 덩이만 보고, 입구에서 못 닿는 쪽만 본다 —
  // 기물 하나가 풀밭 두 덩이 사이를 막고 있으면(하나를 걷으면 서로 닿는다) 덩이 크기와 상관없이 그 기물을 뺀다. 전에 없던 갇힌 칸을 새 기물이 만들지 않게.
  if (newObjectStamps.size) {
    const live = [...newObjectStamps.keys()].filter((st) => undo.has(st));
    const cut = beodeulObjectsCuttingWays(W, H, live.map((st) => ({ x: st.x, y: st.y, w: undo.get(st)!.w, h: undo.get(st)!.h })), walk, (x, y, nx, ny) => reliefAllowsStep(m.relief, x, y, nx, ny));
    for (const at of cut) liftStamp(live[at]!);
    // 장면은 통째로다: 위의 열기·길목 검사·찍기 거절로 조각이 빠져 깨진 장면(필수 조각이 없거나 남은 것이 모자람)은 남은 조각도 걷는다.
    for (let round = 0; round < 3; round += 1) {
      const alive = [...newObjectStamps].filter(([st]) => undo.has(st) && !failedStamps.has(st));
      const broken = brokenVillageScenes(sceneReport.placed, alive.map(([, slot]) => slot));
      if (!broken.length) break;
      for (const n of broken) { sceneReport.placed[n]!.lifted = true; for (const [st, slot] of alive) if (slot.startsWith(`scene:${n}:`) && undo.has(st)) liftStamp(st); }
    }
  }
  const scenesUp = sceneReport.placed.filter((sc) => sc && !sc.lifted);
  // 절벽 줄 굽이(게임의 절벽 습관 straight — 2026-11-14 오너 참고 그림: 절벽 줄이 서너 칸마다 불룩 나오고 들어간다). 다 지은 뒤에 넣는다:
  // 땅을 만들 때 넣으면 굽이가 길 찾기·계단 자리·숲 덩이를 흔들어 윗단에 못 닿는 칸이 늘었다(프로브 30마을 896 → 1095칸). 그래서 빈 땅의 절벽 줄만 밀고
  // (길·광장·집 둘레 한 칸, 계단과 그 양옆 한 열·위아래 두 줄, 찍기가 놓인 칸, 울타리 안, 산 숲은 잠근다), 굽이 하나마다 입구에서 다시 걸어 본다 —
  // 닿던 칸이 하나라도 안 닿거나 못 닿는 윗단 칸이 늘면 그 굽이를 되돌린다. 습관이 없는 게임·그림 도안 땅은 cliffStraight 가 0 이라 들어오지 않는다.
  let bends = 0;
  if (codeT?.cliffStraight && m.relief) {
    const R = m.relief, lock = new Uint8Array(W * H);
    const box = (c: number, rx: number, ry: number) => { const x = c % W, y = (c - x) / W; for (let dy = -ry; dy <= ry; dy += 1) for (let dx = -rx; dx <= rx; dx += 1) if (inMap(x + dx, y + dy)) lock[idx(x + dx, y + dy)] = 1; };
    for (let c = 0; c < W * H; c += 1) {
      if (ramps[c] || rampCells.has(c)) box(c, 1, 2);   // 계단과 그 양옆 절벽 면(조각의 옆벽이 묻히는 열)
      else if (occ[c] === ROAD || occ[c] === PLAZAC || occ[c] === BLD || bldRect.has(c)) box(c, 1, 1);
      else if (occ[c] !== FREE || fenceInside.has(c) || summit.has(c) || !walk(c % W, Math.floor(c / W)) || [2, 3, 4].some((L) => layerTileAt(m, L as 2 | 3 | 4, c) >= 0)) lock[c] = 1;
    }
    for (const d of doorFronts) box(idx(d.x, d.y), 1, 1);
    const score = () => { const seen = reachMap(); let lost = 0;
      for (let c = 0; c < W * H; c += 1) if (lv[c]! > 0 && !seen[c] && !fenceInside.has(c) && !bldRect.has(c) && occ[c] !== FOREST && !summit.has(c) && walk(c % W, Math.floor(c / W))) lost += 1;
      return { seen, lost }; };
    let cur = score();
    bends = scallopTierEdges(lv, occ.map((v) => (v === WATERC || v === KEEP ? 1 : 0)), W, H, codeT.cliffStraight, rng(seed * 40503 + 911), (c) => !!lock[c], (cells, was) => {
      for (const c of cells) R.levels[c] = lv[c]!;
      invalidateReliefSlopes(R);
      const next = score();
      let ok = next.lost <= cur.lost;
      for (let c = 0; ok && c < W * H; c += 1) if (cur.seen[c] && !next.seen[c]) ok = false;
      if (ok) { cur = next; return true; }
      cells.forEach((c, k) => { R.levels[c] = was[k]!; });
      invalidateReliefSlopes(R);
      return false;
    });
    if (bends && reliefInfo) { const counts: Record<string, number> = {}; for (const v of lv) counts[v] = (counts[v] ?? 0) + 1; reliefInfo.levels = counts; }
  }
  // 언덕 뒤 가려지는 칸 막기(hiddenBehind): 걸어 들어가면 주인공이 안 보이는 빈 칸을 «뒤 비탈 둑» 으로 올린다 — 언덕 뒤를 한 줄에 한 칸씩 내려오는 층층 둑으로 만들어
  // (두 칸 언덕 뒤 1줄은 한 칸 둑, 세 칸 언덕 뒤 2줄은 두 칸·한 칸 둑) 계단 없이는 오를 수 없게 한다. 인물은 둑 북쪽 끝에서 멈춘다(그 줄은 한 칸 둑 뒤라 머리가 보인다).
  // 그 줄에 나무·덤불을 세워 막지 않는다 — 맵 기물은 언덕 윗면보다 위에 그려져 언덕 위에 서 있는 것처럼 보이고(찍기의 높이 규칙이 그 줄의 기물을 거절하는 까닭), 언덕 위를 걷는 인물이 그 그림을 지나간다.
  // 길·광장·문 앞·집·울타리 안·물은 두고(길은 길 찾기가 이미 피했다), 올렸더니 입구에서 닿던 다른 칸이 안 닿게 되면 그 칸은 되돌린다(걷는 칸으로 남는다 — 수를 보고한다).
  const hillBehind = { raised: 0, open: 0, road: 0, sample: [] as { x: number; y: number }[] };
  const backBank = new Set<number>();                                   // 뒤 비탈 둑 칸 — 오를 길을 일부러 두지 않는다(못 닿는 윗단 칸으로 세지 않는다)
  if (codeT?.habit && m.relief) {
    const R = m.relief, frontSet = new Set(doorFronts.map((d) => idx(d.x, d.y)));
    const setLv = (c: number, v: number) => { lv[c] = v; R.levels[c] = v; };
    let cur = reachMap();
    // 남쪽 줄부터 — 아래 줄을 올리면 그 윗줄이 새로 가려질 수 있다(세 칸 언덕의 둘째 줄)
    for (let y = H - 2; y >= 0; y -= 1) for (let x = 0; x < W; x += 1) {
      const c = idx(x, y);
      if (!hiddenBehind(c) || !walk(x, y)) continue;
      if (occ[c] === ROAD || occ[c] === PLAZAC || frontSet.has(c) || occ[c] === WATERC || occ[c] === KEEP || occ[c] === BLD || bldRect.has(c) || fenceInside.has(c)) continue;
      const was = lv[c]!;
      let to = was; for (let k = 1; k <= 6 && c + k * W < W * H; k += 1) to = Math.max(to, lv[c + k * W]! - k);
      setLv(c, to); invalidateReliefSlopes(R);
      const next = reachMap();
      let ok = true; for (let n = 0; ok && n < W * H; n += 1) if (cur[n] && !next[n] && n !== c && !hiddenBehind(n) && !backBank.has(n)) ok = false;
      if (!ok) { setLv(c, was); invalidateReliefSlopes(R); continue; }
      cur = next; backBank.add(c); hillBehind.raised += 1;
      if (hillBehind.sample.length < 12) hillBehind.sample.push({ x, y });
    }
    // 남은 것: 입구에서 닿는데 여전히 걷는 가려지는 칸(길·문 앞 / 그 밖)
    for (let c = 0; c < W * H; c += 1) if (cur[c] && hiddenBehind(c) && walk(c % W, Math.floor(c / W))) { if (occ[c] === ROAD || occ[c] === PLAZAC || frontSet.has(c)) hillBehind.road += 1; else hillBehind.open += 1; }
    if (hillBehind.raised && reliefInfo) { const counts: Record<string, number> = {}; for (const v of lv) counts[v] = (counts[v] ?? 0) + 1; reliefInfo.levels = counts; }
    if (hillBehind.open + hillBehind.road) warnings.push(`언덕 뒤에서 주인공이 가려지는 칸 ${hillBehind.open + hillBehind.road}곳이 걷는 칸으로 남았다(길·문 앞 ${hillBehind.road} · 막으면 다른 칸이 끊기는 곳 ${hillBehind.open}).`);
  }
  // 숲 구성 채우기(2026-11-15 감독 «숲 구성을 빌더가 보장하게»): 숲 구성(stand)을 고른 마을은 다 지은 뒤 «주 수종 1 · 곁 수종 1 · 덤불 킷 2 · 나무 크기 3» 을 센다.
  // 나무가 몇 그루뿐인 마을(종류의 장면이 빈 땅을 먼저 쓴 마을, 갇힌 빈터를 열며 작은 덤불부터 걷힌 마을)은 같은 수종·같은 크기만 남았다
  // (신기루 VM, 여덟 씨앗 × 강가·포구 열여섯 판: 채우는 판이 종류 없는 main 열다섯, 종류가 서면 열둘).
  // 세는 법은 맵 그대로다 — 킷 첫 줄의 칸이 3층에 서 있어야 그 킷이 선 것이다(다른 수관에 가려 4층으로 간 나무는 세지 않는다).
  // 모자라면 (1) 이미 선 나무·덤불 하나를 모자란 킷으로 바꿔 심는다 — 그 발치 네모 안에 들면 막힌 칸이 늘지 않고(작은 킷이면 걷는 칸이 는다),
  // 더 큰 킷이면 그 발치와 겹치는 자리 가운데 넘치는 칸이 빈 땅인 곳에만 심는다(3×3 만 선 마을에 3×4 가 없어 크기가 둘뿐이던 판 — 씨앗 250122 포구).
  // 새 땅에 서는 나무의 발치에 걸어 지나는 한 칸 풀꽃(바닥 그림)이 있으면 그 풀꽃은 걷는다(data.standMix.tuftsCleared) — 풀꽃 한 포기가 나무 자리를 막지 않게.
  // (2) 그래도 모자라면 선 나무나 숲 덩이 곁의 빈 땅에 더 심는다 — 나무 심기와 같은 자리 규칙(treeFits: 길에서 한 칸, 한 단)에, 문 앞·장면 네모와 그 둘레는 비키고,
  // 심은 뒤 입구에서 닿던 칸이 하나라도 안 닿으면 되돌린다. 숲 덩이(수관 오토타일)의 칸은 건드리지 않는다. 끝내 못 채운 것은 경고와 data.standMix.short 에 적는다.
  let standMix: { dominant: number; companion: number; shrub: number; sizes: number; swapped: number; added: number; tuftsCleared?: number; short: string[]; tried?: { swaps: number; plantings: number; freeCellsBesideTrees: number } } | null = null;
  if (stand) {
    type Role = "dominant" | "companion" | "shrub";
    const roleIds = (role: Role): string[] => have(stand.kits[role] ?? []);
    const sizeOf = (id: string) => `${K(id).w}x${K(id).h}`;
    const count = () => {
      const base = kitBaseTile(draft.tilesets[TS_ID]); const on3 = new Set<number>();
      for (let c = 0; c < W * H; c += 1) { const t = layerTileAt(m, 3, c); if (t >= 0) on3.add(base(t)); }
      const used = (role: Role) => roleIds(role).filter((id) => (K(id).def.rows[0]?.upperTiles ?? []).some((t) => on3.has(t)));
      const u = { dominant: used("dominant"), companion: used("companion"), shrub: used("shrub") };
      const sizes = new Set([...u.dominant, ...u.companion, ...u.shrub].map(sizeOf));
      return { u, sizes, short: Math.max(0, 1 - u.dominant.length) + Math.max(0, 1 - u.companion.length) + Math.max(0, 2 - u.shrub.length) + Math.max(0, 3 - sizes.size) };
    };
    /** 나무 킷 하나를 찍는다(걷어 낼 수 있게 찍기 전 네 층을 남긴다). 찍기가 거절하면 null. 그림 번호는 가까운 같은 킷과 다르게(되심을 때는 전의 번호 그대로). */
    const put = (kit: string, x: number, y: number, keepPick?: number): Stamp | null => {
      const k = K(kit), st: Stamp = { kit, x, y, record: false, v: PROP };
      const layers: number[][] = [[], [], [], []];
      for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) { const c = inMap(x + i, y + j) ? idx(x + i, y + j) : -1; for (const L of [1, 2, 3, 4] as const) layers[L - 1]!.push(c < 0 ? -1 : layerTileAt(m, L, c)); }
      const pictures = standKitPictures(TS_ID, gameLook?.stand, kit);
      if (keepPick !== undefined) treePicks.set(st, keepPick);
      else if (pictures >= 2) {
        let pick = lookHash(`tree|${seed}|${kit}|${x}|${y}`) % pictures;
        const near = new Set(stamps.filter((o) => o.kit === kit && Math.abs(o.x - x) <= 7 && Math.abs(o.y - y) <= 7 && treePicks.has(o)).map((o) => treePicks.get(o)!));
        for (let tries = 0; tries < pictures && near.has(pick); tries += 1) pick = (pick + 1) % pictures;
        treePicks.set(st, pick);
      }
      const prevPls = m.structurePlacements?.length ?? 0;
      const replFallbackKey = !activeKitLook() && m.tilesetLook?.stand ? `town|${mapId}|${seed}` : undefined;
      try {
        const doStamp = () => withoutAutoShadow(() => withTreePick(treePicks.get(st), () => stampObjectTool.run(draft, { objectId: `kit:${TS_ID}/${kit}`, mapId, x, y })));
        if (replFallbackKey) withKitLook(replFallbackKey, () => withoutHouseSet(doStamp));
        else doStamp();
      } catch { treePicks.delete(st); return null; }
      const addedPl = m.structurePlacements && m.structurePlacements.length > prevPls ? m.structurePlacements[m.structurePlacements.length - 1] : undefined;
      undo.set(st, { w: k.w, h: k.h, layers, ...(addedPl ? { placementId: addedPl.id } : {}) }); stamps.push(st); treeCount += 1;
      for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) if (inMap(x + i, y + j) && occ[idx(x + i, y + j)] === FREE) occ[idx(x + i, y + j)] = PROP;
      return st;
    };
    const liveTrees = (): Stamp[] => [...undo.keys()].filter((st) => treeKits.has(st.kit) && !failedStamps.has(st) && !newObjectStamps.has(st) && st.v === PROP);
    // 문 앞과 그 이웃, 장면 네모와 그 둘레 한 칸, 장면의 설 칸에는 더 심지 않는다
    const keepOut = new Uint8Array(W * H);
    for (const c of frontCells) { const x = c % W, y = (c - x) / W; for (let dy = -1; dy <= 1; dy += 1) for (let dx = -1; dx <= 1; dx += 1) if (inMap(x + dx, y + dy)) keepOut[idx(x + dx, y + dy)] = 1; }
    for (const sc of scenesUp) { for (let y = sc.y - 1; y <= sc.y + sc.h; y += 1) for (let x = sc.x - 1; x <= sc.x + sc.w; x += 1) if (inMap(x, y)) keepOut[idx(x, y)] = 1; if (inMap(sc.stand.x, sc.stand.y)) keepOut[idx(sc.stand.x, sc.stand.y)] = 1; }
    /** 걸어 지나는 한 칸 풀꽃(바닥 그림 — 걷어 낼 수 있는 것)의 칸. 나무가 설 자리에 있으면 나무에 자리를 내준다. */
    const tuftCells = (): Map<number, Stamp> => {
      const shade = new Set(shadowOwner.values()); const out = new Map<number, Stamp>();
      for (const [st, u] of undo) { if (st.v !== FIELD || u.w !== 1 || u.h !== 1 || failedStamps.has(st) || shade.has(st) || !inMap(st.x, st.y)) continue; const c = idx(st.x, st.y); if (decalAt.has(c) && occ[c] === FIELD) out.set(c, st); }
      return out;
    };
    /** 새 땅을 쓰는 자리인가 — 나무 심기와 같은 자리 규칙(빈 땅 · 길에서 한 칸 · 한 단)에 문 앞·장면 둘레를 비킨다. 설 수 있으면 그 발치의 풀꽃들(없으면 빈 목록), 못 서면 null. */
    const openSpot = (kw: Kit, x: number, y: number): Stamp[] | null => {
      if (x < 0 || y < 0 || x + kw.w > W || y + kw.h > H) return null;
      const tufts = tuftCells(); const under: Stamp[] = [];
      for (let j = 0; j < kw.h; j += 1) for (let i = 0; i < kw.w; i += 1) { const c = idx(x + i, y + j); if (keepOut[c]) return null; const t = tufts.get(c); if (t) under.push(t); }
      for (const t of under) occ[idx(t.x, t.y)] = FREE;
      const ok = treeFits(kw, x, y, 1);
      for (const t of under) occ[idx(t.x, t.y)] = FIELD;
      return ok ? under : null;
    };
    type TuftBack = { st: Stamp; u: { w: number; h: number; layers: number[][]; placementId?: string }; tiles: number[]; slot: string | undefined; placement?: NonNullable<(typeof m)["structurePlacements"]>[number] };
    /** 풀꽃들을 걷는다 — 나무를 되돌릴 때 그대로 돌려놓을 수 있게 그 칸의 네 층을 적어 둔다. */
    const takeTufts = (under: Stamp[]): TuftBack[] => under.map((st) => {
      const c = idx(st.x, st.y); const u = undo.get(st)!;
      const placement = u.placementId ? m.structurePlacements?.find((p) => p.id === u.placementId) : undefined;
      const back: TuftBack = { st, u, tiles: ([1, 2, 3, 4] as const).map((L) => layerTileAt(m, L, c)), slot: newObjectStamps.get(st), ...(placement ? { placement } : {}) };
      liftStamp(st); return back;
    });
    const giveBack = (backs: TuftBack[]): void => { for (const b of backs) {
      const c = idx(b.st.x, b.st.y); for (const L of [1, 2, 3, 4] as const) setLayerTileAt(m, L, c, b.tiles[L - 1]!);
      if (b.placement) (m.structurePlacements ??= []).push(b.placement);
      undo.set(b.st, b.u); stamps.push(b.st); occ[c] = FIELD; if (b.slot && newObjects[b.slot] !== undefined) newObjects[b.slot]! += 1;
    } };
    /** 심은 뒤에도 입구에서 닿던 칸이 (새 나무의 발치 말고는) 다 닿는가. */
    const stillReached = (before: Uint8Array, kw: Kit, x: number, y: number): boolean => {
      const after = reachMap();
      for (let n = 0; n < W * H; n += 1) if (before[n] && !after[n] && !(n % W >= x && n % W < x + kw.w && Math.floor(n / W) >= y && Math.floor(n / W) < y + kw.h)) return false;
      return true;
    };
    let swapped = 0, added = 0, swapTries = 0, addTries = 0, spotsSeen = 0, tufts = 0;
    const tried = new Set<string>();
    for (let round = 0; round < 12; round += 1) {
      const now = count(); if (!now.short) break;
      const usedAll = new Set([...now.u.dominant, ...now.u.companion, ...now.u.shrub]);
      const fresh = (ids: string[]) => ids.filter((id) => !usedAll.has(id));
      const lacking: string[] = [];
      if (now.u.shrub.length < 2) lacking.push(...fresh(roleIds("shrub")));
      if (!now.u.dominant.length) lacking.push(...fresh(roleIds("dominant")));
      if (!now.u.companion.length) lacking.push(...fresh(roleIds("companion")));
      if (now.sizes.size < 3) lacking.push(...fresh([...roleIds("shrub"), ...roleIds("companion"), ...roleIds("dominant")]).filter((id) => !now.sizes.has(sizeOf(id))));
      // 새 크기를 주는 킷 먼저, 그다음 작은 킷(자리를 덜 가린다)
      const wants = [...new Set(lacking)].sort((a, b) => (now.sizes.has(sizeOf(a)) ? 1 : 0) - (now.sizes.has(sizeOf(b)) ? 1 : 0) || K(a).w * K(a).h - K(b).w * K(b).h || (a < b ? -1 : 1));
      const reachBefore = reachMap();
      let done = false;
      // (1) 바꿔 심기: 같은 킷이 여럿 선 것부터(하나를 바꿔도 그 킷은 남는다), 그다음 작은 것부터. 모자란 킷이 선 나무보다 작으면 그 발치 안에(막힌 칸이 늘지 않는다),
      // 크면 발치와 겹치게 놓되 넘치는 칸이 빈 땅일 때만 — 넘친 칸이 닿던 길을 끊으면 되돌린다.
      for (const want of wants) { const kw = K(want);
        const live = liveTrees(); const many = new Map<string, number>(); for (const st of live) many.set(st.kit, (many.get(st.kit) ?? 0) + 1);
        const order = live.filter((st) => st.kit !== want).sort((a, b) => (many.get(b.kit)! > 1 ? 1 : 0) - (many.get(a.kit)! > 1 ? 1 : 0) || K(a.kit).w * K(a.kit).h - K(b.kit).w * K(b.kit).h || a.y - b.y || a.x - b.x);
        for (const v of order) {
          if (swapTries >= 160) break;
          const key = `${want}@${v.x},${v.y}`; if (tried.has(key)) continue;
          tried.add(key); swapTries += 1;
          const kv = K(v.kit), old = { kit: v.kit, x: v.x, y: v.y, pick: treePicks.get(v) };
          // 놓아 볼 자리: 선 나무의 발치와 겹치는 모든 자리 — 많이 겹치는 것부터(새 땅을 덜 쓴다), 같으면 밑동 줄이 맞는 것, 가운데 것부터
          const at2: { x: number; y: number; over: number; inside: boolean }[] = [];
          for (let y = old.y - kw.h + 1; y < old.y + kv.h; y += 1) for (let x = old.x - kw.w + 1; x < old.x + kv.w; x += 1) {
            const over = (Math.min(x + kw.w, old.x + kv.w) - Math.max(x, old.x)) * (Math.min(y + kw.h, old.y + kv.h) - Math.max(y, old.y));
            at2.push({ x, y, over, inside: over === kw.w * kw.h });
          }
          const cx = old.x + (kv.w - kw.w) / 2, by = old.y + kv.h - kw.h;
          at2.sort((p, q) => q.over - p.over || Math.abs(p.y - by) - Math.abs(q.y - by) || Math.abs(p.x - cx) - Math.abs(q.x - cx) || p.x - q.x);
          liftStamp(v);
          let puts = 0;
          for (const { x, y, inside } of at2) {
            if (puts >= 6) break;
            const under = inside ? [] : openSpot(kw, x, y); if (!under) continue;
            const back = takeTufts(under);
            const s2 = put(want, x, y);
            if (s2) { puts += 1;
              if (count().short < now.short && (inside || stillReached(reachBefore, kw, x, y))) { swapped += 1; tufts += back.length; done = true; break; }
              liftStamp(s2); }
            giveBack(back);
          }
          if (done) break;
          put(old.kit, old.x, old.y, old.pick);
        }
        if (done) break;
      }
      if (done) continue;
      // (2) 더 심기: 선 나무·숲 덩이 곁(두 칸 안)의 빈 땅 — 그 칸이 새 나무의 밑동 줄 가운데·왼쪽·오른쪽에 오게 놓아 본다
      const spots: number[] = []; const mark = new Uint8Array(W * H);
      const near = (x: number, y: number) => { for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [2, 0], [-2, 0], [0, 2], [0, -2], [1, 1], [-1, 1], [1, -1], [-1, -1]] as const) { const X = x + dx, Y = y + dy; if (inMap(X, Y) && occ[idx(X, Y)] === FREE && !keepOut[idx(X, Y)] && !mark[idx(X, Y)]) { mark[idx(X, Y)] = 1; spots.push(idx(X, Y)); } } };
      for (const st of liveTrees()) { const k = K(st.kit); for (let j = 0; j < k.h; j += 1) for (let i = 0; i < k.w; i += 1) near(st.x + i, st.y + j); }
      for (const c of forestSet) near(c % W, Math.floor(c / W));
      spots.sort((a, b) => ((Math.imul(a, 2654435761) ^ seed) >>> 0) - ((Math.imul(b, 2654435761) ^ seed) >>> 0));
      spotsSeen = Math.max(spotsSeen, spots.length);
      for (const want of wants) { const kw = K(want);
        for (const c of spots) {
          if (addTries >= 160) break;
          const cx = c % W, y = Math.floor(c / W) - kw.h + 1;
          for (const x of [...new Set([cx - Math.floor(kw.w / 2), cx, cx - kw.w + 1])]) {
            if (tried.has(`+${want}@${x},${y}`)) continue;
            const under = openSpot(kw, x, y); if (!under) continue;
            tried.add(`+${want}@${x},${y}`); addTries += 1;
            const back = takeTufts(under);
            const s2 = put(want, x, y);
            if (s2) {
              if (count().short < now.short && stillReached(reachBefore, kw, x, y)) { added += 1; tufts += back.length; done = true; break; }
              liftStamp(s2); }
            giveBack(back);
          }
          if (done) break;
        }
        if (done) break;
      }
      if (!done) break;
    }
    const end = count(); const short: string[] = [];
    if (!end.u.dominant.length) short.push("dominant tree kits 0/1");
    if (!end.u.companion.length) short.push("companion tree kits 0/1");
    if (end.u.shrub.length < 2) short.push(`shrub kits ${end.u.shrub.length}/2`);
    if (end.sizes.size < 3) short.push(`tree sizes ${end.sizes.size}/3`);
    standMix = { dominant: end.u.dominant.length, companion: end.u.companion.length, shrub: end.u.shrub.length, sizes: end.sizes.size, swapped, added, ...(tufts ? { tuftsCleared: tufts } : {}), short, ...(short.length ? { tried: { swaps: swapTries, plantings: addTries, freeCellsBesideTrees: spotsSeen } } : {}) };
    if (short.length) warnings.push(`The stand "${gameLook?.stand}" could not be fully planted on this map (${short.join(", ")}): ${liveTrees().length} tree or shrub kit(s) stand; ${swapTries} replanting(s) and ${addTries} new planting(s) on ${spotsSeen} free cell(s) beside them or the woods were tried, and none takes a missing kit without closing a walkable way.`);
  }
  const seen = reachMap();
  // 설 칸은 다 지은 뒤에 다시 고른다 — 놓을 때 빈 땅이던 칸에 뒤에 나무·덤불이 서면 조수가 그 칸에 사람을 세우지 못한다.
  // 입구에서 걸어 닿는 칸 가운데 장면 네모에서 세 칸 안, 원래 설 칸에 가장 가까운 것(아랫줄 쪽을 먼저).
  for (const sc of scenesUp) {
    if (seen[idx(sc.stand.x, sc.stand.y)]) continue;
    let best: { x: number; y: number; d: number } | null = null;
    for (let y = sc.y - 3; y <= sc.y + sc.h + 2; y += 1) for (let x = sc.x - 3; x <= sc.x + sc.w + 2; x += 1) {
      if (!inMap(x, y) || !seen[idx(x, y)] || (x >= sc.x && x < sc.x + sc.w && y >= sc.y && y < sc.y + sc.h)) continue;
      const d = Math.hypot(x - sc.stand.x, y - sc.stand.y) + (y < sc.y ? 1.5 : 0);
      if (!best || d < best.d) best = { x, y, d };
    }
    if (best) sc.stand = { x: best.x, y: best.y };
  }
  if (villageKind) recordVillageKind(m, villageKind, seed, scenesUp);
  const unreached = doorFronts.filter((d) => !seen[idx(d.x, d.y)]);
  // 그래도 못 닿는 문(절벽 끝과 제 건물에 갇힌 턱 · 걷어 낼 수 없는 것에 막힌 자리): 그 문 앞 주머니를 돌려준다 — 부르는 쪽이 그 칸들을 문 앞 자리로 쓰지 않게 하고 다시 짓는다.
  // (2026-11-15 실모델 확인 빌드 r5: 언덕 위 탑집의 문 앞 19칸이 절벽 끝·덤불 줄·제 건물에 갇혀 아무도 그 문에 갈 수 없었다.)
  const doorPockets: number[] = [];
  for (const d of unreached) {
    const pocket = [idx(d.x, d.y)]; const inPocket = new Set(pocket);
    for (let h = 0; h < pocket.length && pocket.length < 600; h += 1) { const c = pocket[h]!, x = c % W, y = (c - x) / W; if (!walk(x, y)) continue;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) { const nx = x + dx, ny = y + dy; if (!walk(nx, ny)) continue; const n = idx(nx, ny); if (seen[n] || inPocket.has(n) || !reliefAllowsStep(m.relief, x, y, nx, ny)) continue; inPocket.add(n); pocket.push(n); } }
    doorPockets.push(...pocket);
  }
  if (unreached.length) warnings.push(`입구에서 닿지 않는 문 앞 ${unreached.length}곳: ${unreached.slice(0, 5).map((d) => `${d.kit}@(${d.x},${d.y})`).join(", ")}`);
  // 울타리 문·단마다 걸을 수 있는 칸 중 입구에서 닿는 몫(단 위의 밭·쓰임이 배경으로 남지 않았는지)
  const gateInfo = fenceGates.map((c) => ({ x: c % W, y: Math.floor(c / W), level: lv[c]!, reached: !!seen[c] }));
  const gatesUnreached = gateInfo.filter((g) => !g.reached);
  if (gatesUnreached.length) warnings.push(`입구에서 닿지 않는 울타리 문 ${gatesUnreached.length}곳: ${gatesUnreached.slice(0, 4).map((g) => `(${g.x},${g.y}) ${g.level}단`).join(", ")}`);
  // wild = 일부러 오를 길 없이 둔 산 숲·숲 덩이 칸(산비탈 맨 윗단 등) — 못 닿는 칸으로 세지 않고 따로 센다(「숲이면 의도 표시」)
  const levelReach: Record<string, { walk: number; reached: number; wild: number }> = {};
  const upperLost: { x: number; y: number; level: number }[] = []; // 못 닿는 높은 단 칸(앞 8개) — 프로브가 자리를 짚는다
  if (hasTerrain) for (let c = 0; c < W * H; c += 1) {
    const L = lv[c]!; if (L === 0 || fenceInside.has(c) || bldRect.has(c) || !walk(c % W, Math.floor(c / W))) continue;
    const e = (levelReach[L] ??= { walk: 0, reached: 0, wild: 0 });
    if (!seen[c] && (summit.has(c) || occ[c] === FOREST || backBank.has(c) || hiddenBehind(c))) { e.wild += 1; continue; }   // 뒤 비탈 둑과 그 둑에 끊긴 가려지는 칸은 일부러 막은 자리다
    e.walk += 1; if (seen[c]) e.reached += 1;
    else if (upperLost.length < 8) upperLost.push({ x: c % W, y: Math.floor(c / W), level: L });
  }

  // 바닥 덧그림(겉모습 stand·meadow): 숲 바닥 · 풀밭 얼룩 · 문 앞 닳은 땅 · 길가·물가 띠. 2층 투명 덧그림이라 걷는 칸은 그대로다 — 다 지은 뒤에 깐다.
  layBeodeulGroundCover(draft, draft.maps[mapId]!, gameLook, {
    seed, worn: doorFronts.map((d) => idx(d.x, d.y)), road: (c) => occ[c] === ROAD || occ[c] === PLAZAC, water: (c) => occ[c] === WATERC || occ[c] === KEEP,
    grain: false, // 풀 결은 땅 꾸미기(기초·밑동·풀포기)까지 끝난 뒤에 깐다(authorBeodeulTown) — 꾸미기의 자리 고르기가 결 없는 판과 같게
  });
  const distinct = new Set(placedHouses.map((h) => h.id)).size;
  function skeletonText(): string {
    const side = streets.length - 1;
    if (codePlan) return `코드 지형 위 ${codePlan.report.auto ? "자동 배치" : "조수 배치"} — 큰길 ${streets.filter((s0) => s0.name === "큰길").length}토막·골목 ${streets.filter((s0) => s0.name !== "큰길").length}토막${form === "plaza" ? `, 광장(${plazaX},${Math.round(plazaCy)})` : ""}${fordStones.length ? `, 널다리 ${fordStones.length}칸` : ""}`;
    if (form === "riverbank") return `강 동쪽 둑을 따라 남북 둑길(폭 2)·뒷길 고리·동쪽 들길(입구)${ferry ? `, 나루(${ferry.x},${ferry.y})와 나룻배·건너편 들길` : ""}`;
    if (form === "scatter") return `${"mat" in spec.road ? "모랫길 " : ""}오솔길(폭 1)·갈래길 ${side}개, 집 사이 4~8칸`;
    return `큰길 하나(굽은 폭 2)·${side}개 갈래길${form === "plaza" ? `, 광장(${plazaX},${Math.round(plazaCy)})` : ", 광장 없음"}`;
  }
  const streetNames = streets.map((s) => s.name);
  // 읍 광장을 맵에 적어 둔다 — 그 뒤에 찍는 기물(조수의 stamp_object)이 광장 규칙을 따른다(beodeulSquareGuard). 시공기 자신의 기물은 이미 다 섰다.
  { const b = squareBox(W, squareCells); if (b) addMapLocation(map, { name: "광장", x: b.x0, y: b.y0, w: b.x1 - b.x0 + 1, h: b.y1 - b.y0 + 1, tags: [TOWN_SQUARE_TAG] }); }
  // 한 칸 폭 들길 나루는 널판 대신 물 징검돌로(새 기물 킷이 있는 사본만) — 물결과 깊이 띠가 돌 사이로 보인다. 도달 검사가 끝난 뒤에 바꾼다:
  // 이 시공기의 걷기 검사는 네 층이 모두 걷는 칸이어야 걷는다고 보지만, 게임은 맨 위 그림(징검돌 — 걷는 칸)이 정한다.
  if (naturalWater && fordStones.length) stoneBeodeulFords(draft.maps[mapId]!, ts, { fords: fordStones.map((f) => f.c), water: fullWater, seed, newKits: !!activeKitLook(), wet: (c) => occ[c] === WATERC || occ[c] === KEEP });
  return {
    summary: `${terrainSwapped ? `${terrainNote} ` : ""}버들항 ${spec.label} · ${FORM_LABEL[form]}(form ${form}) · 지형 ${TERRAIN_LABEL[terrain.name]}(terrain ${terrain.name}${terrain.name !== terrainName ? `, 요청 ${terrainName} → ${terrain.note}` : hasTerrain ? `, ${terrain.note}, 길 경사로 ${rampCount}곳` : ""}) ${W}×${H} (맵 ${mapId}, seed ${seed}): ${skeletonText()}, 모이는 곳 = ${gather.why}${gatherDoor ? `(${gatherDoor.x},${gatherDoor.y})` : "(자리 없음)"}, ` +
      `집 ${placedHouses.length}채(${distinct}종${roofs ? `, 지붕 ${houseSetLabel ?? ROOF_PALETTE_LABEL[roofs]}(roofs ${roofs})` : ""})${anchors.length ? `, 앵커 ${anchors.map((a) => a.replace(/^bd-(pick-|house-)/, "")).join("·")}` : ""}` +
      `${workAt ? `, 일터 「${workAt.name}」` : ""}, 밭 ${fields}${fenceAt.size ? `(울타리 ${fenceAt.size}칸)` : ""}, 나무 ${treeCount}, ${form === "plaza" ? "광장" : "모이는 곳"} 소품 ${plazaProps}. 문 앞 ${doorFronts.length - unreached.length}/${doorFronts.length} 도달. ` +
      (askedReport.some((a) => !("failed" in a)) ? `Asked buildings: ${askedReport.filter((a) => !("failed" in a)).map((a) => { const g = a as { asked: string; kit: string; door: { x: number; y: number } }; return `${g.asked} = ${g.kit}, door front (${g.door.x},${g.door.y})`; }).join(" · ")}. ` : "") +
      (villageKind ? `Kind ${villageKind.id} (${villageKind.en}); scenes: ${scenesUp.map((sc) => `${sc.en} (${sc.stand.x},${sc.stand.y})`).join(", ") || "none"}. ` : "") +
      (wallInfo ? `성벽 둘레: 성문루 ${wallInfo.gates.length}·틈 ${wallInfo.gaps.length}·망루 ${wallInfo.towers.length}·계단 ${wallInfo.stairs.length}(data.walls). ` : "") +
      (codePlan ? `배치 검사: 집 ${placedHouses.length}/${codePlan.report.requested.houses}채 앉음${houseRepeatNote()}${orchardCount ? ` · 과수원 ${orchardCount}` : ""}${roadPropCount ? ` · 길가 소품 ${roadPropCount}무더기` : ""}${codePlan.report.moved.length ? ` · 옮김 ${codePlan.report.moved.length}(${codePlan.report.moved.slice(0, 4).join(", ")})` : ""}${codePlan.report.failed.length ? ` · 못 놓음 ${codePlan.report.failed.length}(${codePlan.report.failed.slice(0, 4).join("; ")})` : ""}${codePlan.report.roadsFailed.length ? ` · 길 못 냄 ${codePlan.report.roadsFailed.length}(${codePlan.report.roadsFailed.slice(0, 3).join(", ")})` : ""}. ` : "") +
      "다음: check_city_form·check_reachability 로 점검하고, NPC·출입구 이벤트는 문 앞 칸(data.doors)에 얹는다.",
    data: {
      mapId, width: W, height: H, seed, theme, form, rank: ground.rank, ...(roofs ? { roofs } : {}), ...(water ? { water } : {}), ...(denseWoods ? { woods: "dense" } : {}), tilesetId: TS_ID,
      streets: streetNames, ...(form === "plaza" ? { plaza: { x: plazaX, y: Math.round(plazaCy), rx: prx, ry: pry } } : {}),
      // 읍의 광장 네모(테 포함)와 안 돌 — 다른 도구가 광장 가장자리·모서리를 찾을 때 읽는다
      ...(squareCells.length ? { square: { ...squareBox(W, squareCells)!, floor: squareFloor.id } } : {}),
      ...(landPlots ? { landPlots } : {}), ...(lateFields ? { lateFields } : {}), emptyScreens, ...(gateNooks.length ? { gateNooks } : {}),
      ...(quaySet.size ? { quay: (() => { const b = squareBox(W, [...quaySet])!; return { ...b, cells: quaySet.size }; })() } : {}),
      ...(waterLife && waterLife.clusters ? { waterLife } : {}),
      gathering: { why: gather.why, ...(gatherDoor ? { door: gatherDoor } : {}) }, fenceCells: fenceAt.size, ...(ferry ? { ferry } : {}), ...(ford ? { ford: { x: ford.x, y: ford.top, stones: fordStones.length } } : {}),
      anchors, work: workAt, ...(coastWork.length ? { coastWork } : {}), houses: placedHouses.length, distinctHouses: distinct,
      doors: doorFronts.map((d) => { const y = d.actualY ?? d.y; return { kit: d.kit, x: d.x, y, reached: !!seen[idx(d.x, d.y)] && !!seen[idx(d.x, y)] }; }),
      fenceGates: gateInfo, levelReach, ...(upperLost.length ? { upperLost } : {}), opened, ...(codeT?.habit ? { hillBehind } : {}),
      ...(bridge ? { bridge } : {}), ...(millBridge ? { millBridge } : {}), fields, trees: treeCount, filler, stamped, stampFailed: failed, ...(flooded ? { stampFlooded: flooded } : {}), nature: natureStats, ...(standMix ? { standMix } : {}), ...(askedReport.length ? { asked: askedReport } : {}),
      terrain: terrain.name, ...(hf && !hfFlat ? { landform: hf.landform, settle: hf.settle, tiers: hf.tiers, high: hf.high } : { landform: "flat", ...(hfFlat ? { settle: "low" } : {}) }), ...(requestedTerrain !== null ? { requestedTerrain, terrainSwapped } : {}), ...(reliefInfo ? { relief: reliefInfo } : {}),
      upper: climbs.map((cl) => ({ level: cl.level, lanes: cl.lanes, path: cl.path, to: cl.to, use: cl.use, ...(cl.lookout ? { lookout: cl.lookout } : {}),
        reach: levelReach[cl.level] ? Math.round((levelReach[cl.level]!.reached / Math.max(1, levelReach[cl.level]!.walk)) * 100) : 0 })),
      entrance, ...(wallInfo ? { walls: wallInfo } : {}), ...(Object.values(newObjects).some((n) => n > 0) ? { newObjects } : {}),
      ...(villageKind ? { villageKind: { id: villageKind.id, ko: villageKind.ko, en: villageKind.en, rank: villageKind.rank, gather: villageKind.gather },
        scenes: scenesUp.map((sc) => ({ id: sc.id, ko: sc.ko, en: sc.en, at: sc.at, x: sc.x, y: sc.y, w: sc.w, h: sc.h, stand: sc.stand, pieces: sc.pieces })),
        sceneCount: { asked: villageKind.scenes.length, placed: scenesUp.length, lifted: sceneReport.placed.filter((sc) => sc?.lifted).length,
          skipped: sceneReport.skipped.map((k) => `${k.id}:${k.why}`), tried: sceneReport.skipped.filter((k) => k.tried).map((k) => ({ id: k.id, ...k.tried })) }, routeAdded: routeGuard.added() } : {}),
      ...(codePlan && codeT ? { codeTerrain: { character: codeT.character, high: codeT.high, maxLevel: codeT.maxLevel, note: codeT.note }, layout: { ...codePlan.layout, ...(codePlan.layout.yard ? { yard: (({ cells: _c, stubs: _s, fields: _f, gather: _g, woodCells: _w, ...y }) => y)(codePlan.layout.yard) } : {}), auto: codePlan.report.auto, gather: codePlan.g, moved: codePlan.report.moved, failed: codePlan.report.failed, roadsFailed: codePlan.report.roadsFailed, placedHouses: placedHouses.length, requestedHouses: codePlan.report.requested.houses } } : {}),
    },
    warnings,
    ...(doorPockets.length ? { doorPockets } : {}),
  };
}

/** 허용·검수 통과 건물 묶음(beodeulReviewed bd-house-rv-* · beodeulMassing bd-house-mk-*): 본체 id 머리 → 그림자·기초 id 머리. */
const REVIEWED_SETS = [
  { house: "bd-house-rv-", shadow: "bd-rv-shadow-", foundation: "bd-rv-foundation-" },
  { house: "bd-house-mk-", shadow: "bd-mk-shadow-", foundation: "bd-mk-foundation-" },
] as const;
function reviewedPrefix(kitId: string): (typeof REVIEWED_SETS)[number] | undefined { return REVIEWED_SETS.find((r) => kitId.startsWith(r.house)); }
/** 허용 건물은 본체(3층)와 같은 원점에 바닥 그림자(2층 *-shadow-*)·기초(4층 *-foundation-*)를 함께 놓는다(beodeulReviewed 배치 규칙). */
function stampReviewedCompanions(map: import("@/project/types").GameMap, ts: TilesetDef, kitId: string, x0: number, y0: number): void {
  const set = reviewedPrefix(kitId);
  if (!set) return;
  const id = kitId.slice(set.house.length);
  for (const [prefix, layer] of [[set.shadow, 2], [set.foundation, 4]] as const) {
    const kit = (ts.structureKits ?? []).find((k) => k.id === prefix + id);
    if (!kit) continue;
    kit.rows.forEach((row, j) => (row.upperTiles ?? []).forEach((t, i) => {
      const x = x0 + i, y = y0 + j;
      if (t >= 0 && x >= 0 && y >= 0 && x < map.width && y < map.height && layerTileAt(map, layer, y * map.width + x) < 0) setLayerTileAt(map, layer, y * map.width + x, t);
    }));
  }
}
