// project/worldmapTerrainV2.ts
// `worldmap-terrain-v2` (object-gen-v5 Astra 6.3 Medium v3 전면 리메이크 오버월드 카탈로그 & 해석기).
// 29종 오버월드 연결 붓 + 6종 수상 통행 오버월드 교량 + 164종 장르 거점·탑 랜드마크(3x3·2x3·2x2) + 66종 1x1 해양·대륙 소품을 통합 제공한다.
import objectsCatalog from "../assets/worldmapV2ObjectsCatalog.json";

export type WorldmapTerrainFamily = "fantasy" | "eastern" | "desert" | "modern-sf" | "arcane";
export type WorldmapBrushCategory = "water" | "land" | "cover" | "route";

export interface WorldmapTerrainV2Def {
  readonly slug: string;
  readonly kind: string;
  readonly brushId: `worldmap-brush-${string}-any`;
  readonly family: WorldmapTerrainFamily;
  readonly category: WorldmapBrushCategory;
  readonly layer: "lower" | "upper";
  readonly neighborhood: 4 | 8;
  readonly walkable: boolean;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

function wmDef(
  slug: string,
  kind: string,
  family: WorldmapTerrainFamily,
  category: WorldmapBrushCategory,
  layer: "lower" | "upper",
  neighborhood: 4 | 8,
  walkable: boolean,
  ko: string,
  en: string,
  aliases: readonly string[],
): WorldmapTerrainV2Def {
  return {
    slug,
    kind,
    brushId: `worldmap-brush-${kind}-any`,
    family,
    category,
    layer,
    neighborhood,
    walkable,
    ko,
    en,
    aliases,
  };
}

export const WORLDMAP_TERRAIN_V2_BRUSHES: readonly WorldmapTerrainV2Def[] = [
  // Fantasy / Coastal (4)
  wmDef("wm-v2-deep-ocean", "wm_v2_deep_ocean", "fantasy", "water", "lower", 8, false, "v2 심해·대양 수역", "Overworld Deep Sapphire Ocean", ["deep-ocean", "심해", "대양", "v2바다"]),
  wmDef("wm-v2-emerald-plains", "wm_v2_emerald_plains", "fantasy", "land", "lower", 8, true, "v2 에메랄드 대륙 평원", "Overworld Emerald Continent Plains", ["emerald-plains", "대륙평원", "에메랄드초원", "v2초원"]),
  wmDef("wm-v2-highland-forest", "wm_v2_highland_forest", "fantasy", "cover", "upper", 8, true, "v2 고원 울창한 숲", "Overworld Highland Dense Forest", ["highland-forest", "고원숲", "울창한숲", "v2숲"]),
  wmDef("wm-v2-alpine-peaks", "wm_v2_alpine_peaks", "fantasy", "cover", "upper", 8, false, "v2 만년설 알파인 산맥", "Overworld Snow-Capped Alpine Peaks", ["alpine-peaks", "만년설산맥", "알파인산맥", "v2설산"]),
  // Eastern / Murim & Edo (3)
  wmDef("wm-v2-sakura-grove", "wm_v2_sakura_grove", "eastern", "cover", "upper", 8, true, "v2 동양 벚꽃·대나무 산림", "Overworld Sakura & Bamboo Grove", ["sakura-grove", "벚꽃산림", "대나무산림", "동양숲"]),
  wmDef("wm-v2-karst-peaks", "wm_v2_karst_peaks", "eastern", "cover", "upper", 8, false, "v2 무림 기암·계림 산맥", "Overworld Murim Karst Peaks", ["karst-peaks", "기암산맥", "계림산맥", "무림산맥"]),
  wmDef("wm-v2-terraced-fields", "wm_v2_terraced_fields", "eastern", "land", "lower", 8, true, "v2 동양 계단식 논밭 평야", "Overworld Terraced Rice Plains", ["terraced-fields", "계단식논", "논밭평야", "동양평야"]),
  // Desert & Tropical Isles (3)
  wmDef("wm-v2-golden-dunes", "wm_v2_golden_dunes", "desert", "land", "lower", 8, true, "v2 사막 황금 모래언덕", "Overworld Golden Sand Dunes", ["golden-dunes", "황금모래언덕", "사막대륙", "v2사막"]),
  wmDef("wm-v2-coral-atoll", "wm_v2_coral_atoll", "desert", "water", "lower", 8, false, "v2 열대 산호초 해역", "Overworld Tropical Coral Atoll Sea", ["coral-atoll", "산호초해역", "열대바다", "군도해역"]),
  wmDef("wm-v2-red-canyon-peaks", "wm_v2_red_canyon_peaks", "desert", "cover", "upper", 8, false, "v2 붉은 사암 메사 산맥", "Overworld Red Sandstone Mesa Range", ["red-canyon-peaks", "사암산맥", "메사산맥", "협곡산맥"]),
  // Modern / Cyberpunk / SF (3)
  wmDef("wm-v2-megacity-sprawl", "wm_v2_megacity_sprawl", "modern-sf", "cover", "upper", 8, true, "v2 현대·사이버 메가시티 구역", "Overworld Megacity Urban Sprawl", ["megacity-sprawl", "메가시티", "도심구획", "현대도시구역"]),
  wmDef("wm-v2-highway-network", "wm_v2_highway_network", "modern-sf", "route", "upper", 4, true, "v2 광역 고속도로·간선망", "Overworld Continental Highway Network", ["highway-network", "고속도로", "간선도로", "광역도로"]),
  wmDef("wm-v2-wasteland-crater", "wm_v2_wasteland_crater", "modern-sf", "land", "lower", 8, true, "v2 황무지·분화구 대지", "Overworld Wasteland Ash & Crater", ["wasteland-crater", "황무지대지", "분화구대지", "화산재대지"]),
  // Gothic / Sky-Island / Arcane (3)
  wmDef("wm-v2-cloud-sea", "wm_v2_cloud_sea", "arcane", "water", "lower", 8, false, "v2 하늘섬 뭉게구름 바다", "Overworld Celestial Cloud Sea", ["cloud-sea", "구름바다", "뭉게구름바다", "운해"]),
  wmDef("wm-v2-crystal-peaks", "wm_v2_crystal_peaks", "arcane", "cover", "upper", 8, false, "v2 마력·에테르 수정 산맥", "Overworld Arcane Crystal Spires", ["crystal-peaks", "수정산맥", "마력산맥", "에테르산맥"]),
  wmDef("wm-v2-blighted-mire", "wm_v2_blighted_mire", "arcane", "cover", "upper", 8, true, "v2 고딕 저주받은 가시숲", "Overworld Gothic Blighted Briarwood", ["blighted-mire", "가시숲", "저주받은숲", "고딕숲"]),
  // WM-Phase 1 & 2 Core Remaster Expansion (13)
  wmDef("wm-v2-azure-river", "wm_v2_azure_river", "fantasy", "water", "upper", 4, false, "v2 대륙 청류 강·하천", "Overworld Azure Continental River", ["azure-river", "청류강", "v2강", "대륙강", "하천망"]),
  wmDef("wm-v2-volcanic-lava", "wm_v2_volcanic_lava", "arcane", "water", "lower", 8, false, "v2 화산 용암·마그마 수역", "Overworld Volcanic Magma Sea", ["volcanic-lava", "용암바다", "마그마호수", "v2용암"]),
  wmDef("wm-v2-toxic-bog", "wm_v2_toxic_bog", "arcane", "water", "lower", 8, false, "v2 독늪·부패 습지 수역", "Overworld Cursed Toxic Bog", ["toxic-bog", "독늪", "부패늪", "v2독수"]),
  wmDef("wm-v2-frozen-sea", "wm_v2_frozen_sea", "fantasy", "water", "lower", 8, false, "v2 극지 빙해·유빙 해역", "Overworld Arctic Frozen Sea", ["frozen-sea", "빙해", "유빙바다", "북극해"]),
  wmDef("wm-v2-frost-tundra", "wm_v2_frost_tundra", "fantasy", "land", "lower", 8, true, "v2 만년설원·빙하 평원", "Overworld Frost Tundra & Snowfields", ["frost-tundra", "만년설원", "v2설원", "툰드라평원"]),
  wmDef("wm-v2-jungle-canopy", "wm_v2_jungle_canopy", "desert", "cover", "upper", 8, true, "v2 열대우림·정글 밀림", "Overworld Tropical Jungle Canopy", ["jungle-canopy", "열대우림", "정글숲", "밀림"]),
  wmDef("wm-v2-volcano-peaks", "wm_v2_volcano_peaks", "arcane", "cover", "upper", 8, false, "v2 화산·분화구 산맥", "Overworld Volcanic Caldera Peaks", ["volcano-peaks", "화산산맥", "분화구산", "화산지대"]),
  wmDef("wm-v2-golden-farmland", "wm_v2_golden_farmland", "fantasy", "land", "lower", 8, true, "v2 풍요로운 밀밭·농경지", "Overworld Golden Wheat Farmland", ["golden-farmland", "밀밭", "농경지", "황금들판"]),
  wmDef("wm-v2-dirt-trail", "wm_v2_dirt_trail", "fantasy", "route", "upper", 4, true, "v2 판타지 대륙 흙길·마차로", "Overworld Fantasy Dirt Trail", ["dirt-trail", "v2흙길", "대륙흙길", "마차길"]),
  wmDef("wm-v2-royal-cobble-road", "wm_v2_royal_cobble_road", "fantasy", "route", "upper", 4, true, "v2 왕도 석판 대도", "Overworld Royal Paved Highway", ["royal-cobble-road", "왕도", "석판대도", "제국도로"]),
  wmDef("wm-v2-steam-railway", "wm_v2_steam_railway", "modern-sf", "route", "upper", 4, true, "v2 대륙 횡단 증기 철도", "Overworld Continental Steam Railway", ["steam-railway", "철도", "증기철도", "기찻길"]),
  wmDef("wm-v2-pine-taiga", "wm_v2_pine_taiga", "fantasy", "cover", "upper", 8, true, "v2 북방 침엽수·설원 숲", "Overworld Northern Pine Taiga", ["pine-taiga", "타이가", "침엽수림", "v2눈숲"]),
  wmDef("wm-v2-badlands-mesa", "wm_v2_badlands_mesa", "desert", "land", "lower", 8, true, "v2 사바나·붉은 황야 대지", "Overworld Red-Earth Badlands & Savanna", ["badlands-mesa", "붉은황야", "사바나대지", "황토평원"]),
];

export interface WorldmapV2BridgeDef {
  readonly id: string;
  readonly kitId: `wmi-v2-${string}`;
  readonly axis: "horizontal" | "vertical";
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

function wmBridge(
  id: string,
  axis: "horizontal" | "vertical",
  ko: string,
  en: string,
  aliases: readonly string[],
): WorldmapV2BridgeDef {
  return { id, kitId: `wmi-v2-${id}`, axis, ko, en, aliases };
}

export const WORLDMAP_V2_BRIDGES: readonly WorldmapV2BridgeDef[] = [
  wmBridge("v2-bridge-wood-h", "horizontal", "v2 나무 다리 · 가로", "Overworld Timber Bridge (H)", ["나무다리 가로", "목교 가로", "wood-bridge-h"]),
  wmBridge("v2-bridge-wood-v", "vertical", "v2 나무 다리 · 세로", "Overworld Timber Bridge (V)", ["나무다리 세로", "목교 세로", "wood-bridge-v"]),
  wmBridge("v2-bridge-stone-h", "horizontal", "v2 석조 아치교 · 가로", "Overworld Stone Arch Bridge (H)", ["석조다리 가로", "아치교 가로", "stone-bridge-h"]),
  wmBridge("v2-bridge-stone-v", "vertical", "v2 석조 아치교 · 세로", "Overworld Stone Arch Bridge (V)", ["석조다리 세로", "아치교 세로", "stone-bridge-v"]),
  wmBridge("v2-bridge-steel-h", "horizontal", "v2 철도·강철 교량 · 가로", "Overworld Steel Truss Bridge (H)", ["철교 가로", "강철다리 가로", "steel-bridge-h"]),
  wmBridge("v2-bridge-steel-v", "vertical", "v2 철도·강철 교량 · 세로", "Overworld Steel Truss Bridge (V)", ["철교 세로", "강철다리 세로", "steel-bridge-v"]),
];

export interface WorldmapV2LandmarkDef {
  readonly id: string;
  readonly kitId: `wmi-v2-${string}`;
  readonly slug: string;
  readonly family: WorldmapTerrainFamily;
  readonly width: number;
  readonly height: number;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

function wmLandmark(
  id: string,
  slug: string,
  family: WorldmapTerrainFamily,
  width: number,
  height: number,
  ko: string,
  en: string,
  aliases: readonly string[],
): WorldmapV2LandmarkDef {
  return { id, kitId: `wmi-v2-${id}`, slug, family, width, height, ko, en, aliases };
}

export const WORLDMAP_V2_LANDMARKS: readonly WorldmapV2LandmarkDef[] = [
  // Existing 6
  wmLandmark("v2-pagoda-citadel", "wm-v2-landmark-pagoda", "eastern", 2, 2, "동양 오층탑 · 무림 본산", "Eastern Pagoda Citadel", ["pagoda", "오층탑", "무림본산", "동양성채"]),
  wmLandmark("v2-oasis-citadel", "wm-v2-landmark-oasis-citadel", "desert", 2, 2, "사막 오아시스 성채 도시", "Desert Oasis Citadel", ["oasis-citadel", "오아시스성채", "사막도시", "사막성채"]),
  wmLandmark("v2-cyber-spire", "wm-v2-landmark-cyber-spire", "modern-sf", 2, 2, "사이버 메가코프 첨탑 본부", "Cyber Megacorp Spire", ["cyber-spire", "메가코프", "사이버첨탑", "사이버도시"]),
  wmLandmark("v2-steam-clocktower", "wm-v2-landmark-steam-clocktower", "modern-sf", 2, 2, "스팀펑크 시계탑 공업도시", "Steampunk Clocktower City", ["steam-clocktower", "시계탑도시", "스팀펑크도시", "공업도시"]),
  wmLandmark("v2-sky-sanctuary", "wm-v2-landmark-sky-sanctuary", "arcane", 2, 2, "하늘섬 천공 백대리석 신전", "Sky Marble Sanctuary", ["sky-sanctuary", "하늘섬신전", "천공신전", "백대리석신전"]),
  wmLandmark("v2-gothic-castle", "wm-v2-landmark-gothic-castle", "arcane", 2, 2, "고딕 첨탑 암흑 성채", "Gothic Spire Castle", ["gothic-castle", "고딕성채", "암흑성채", "흡혈귀성"]),
  // WM-Phase 3: 18 New Multi-Genre Landmarks
  wmLandmark("v2-royal-castle", "wm-v2-landmark-royal-castle", "fantasy", 3, 3, "왕국 대성채 · 수도 성", "Grand Kingdom Capital Citadel", ["royal-castle", "왕국성", "수도성", "대성채"]),
  wmLandmark("v2-meadow-village", "wm-v2-landmark-meadow-village", "fantasy", 2, 2, "초원 평화 마을", "Fantasy Meadow Village", ["meadow-village", "초원마을", "평화마을", "시작마을"]),
  wmLandmark("v2-harbor-port", "wm-v2-landmark-harbor-port", "fantasy", 2, 2, "해안 무역 항구도시", "Coastal Harbor Trade Port", ["harbor-port", "항구도시", "무역항", "항구마을"]),
  wmLandmark("v2-dungeon-cave", "wm-v2-landmark-dungeon-cave", "fantasy", 2, 2, "고대 던전 동굴 입구", "Ancient Dungeon Cave Entrance", ["dungeon-cave", "던전동굴", "동굴입구", "고대동굴"]),
  wmLandmark("v2-wizard-tower", "wm-v2-landmark-wizard-tower", "arcane", 2, 2, "비전 마법사 대탑", "Arcane Wizard Great Tower", ["wizard-tower", "마법사탑", "마탑", "비전대탑"]),
  wmLandmark("v2-edo-tenshu", "wm-v2-landmark-edo-tenshu", "eastern", 2, 2, "에도 천수각 성곽", "Sengoku Edo Tenshukaku Castle", ["edo-tenshu", "천수각", "에도성", "전국성"]),
  wmLandmark("v2-mountain-shrine", "wm-v2-landmark-mountain-shrine", "eastern", 2, 2, "동양 도리이 산사·신사", "Eastern Mountain Shrine & Torii", ["mountain-shrine", "산사", "도리이신사", "동양신사"]),
  wmLandmark("v2-river-ferry", "wm-v2-landmark-river-ferry", "eastern", 2, 2, "강변 나루터 객잔 마을", "Murim Riverside Ferry Village", ["river-ferry", "나루터마을", "객잔마을", "강변마을"]),
  wmLandmark("v2-pyramid-ruins", "wm-v2-landmark-pyramid-ruins", "desert", 2, 2, "사막 고대 피라미드 유적", "Ancient Desert Pyramid Ruins", ["pyramid-ruins", "피라미드", "사막유적", "고대피라미드"]),
  wmLandmark("v2-pirate-cove", "wm-v2-landmark-pirate-cove", "desert", 2, 2, "해적 만 해골 요새 항구", "Pirate Cove Fortress Harbor", ["pirate-cove", "해적항구", "해적요새", "해골섬"]),
  wmLandmark("v2-coral-lighthouse", "wm-v2-landmark-coral-lighthouse", "desert", 2, 2, "산호초 해안 대등대", "Coral Atoll Grand Lighthouse", ["coral-lighthouse", "해안등대", "대등대", "산호등대"]),
  wmLandmark("v2-spaceport", "wm-v2-landmark-spaceport", "modern-sf", 2, 2, "궤도 우주항·발사 기지", "Orbital Spaceport Complex", ["spaceport", "우주항", "로켓기지", "우주발사기지"]),
  wmLandmark("v2-wasteland-bunker", "wm-v2-landmark-wasteland-bunker", "modern-sf", 2, 2, "황무지 볼트 벙커 기지", "Wasteland Vault Bunker Base", ["wasteland-bunker", "볼트벙커", "황무지벙커", "폐허기지"]),
  wmLandmark("v2-grand-station", "wm-v2-landmark-grand-station", "modern-sf", 2, 2, "증기 철도 중앙 대역사", "Steampunk Grand Railway Terminal", ["grand-station", "중앙역", "철도역", "기차역"]),
  wmLandmark("v2-nordic-fort", "wm-v2-landmark-nordic-fort", "fantasy", 2, 2, "북방 설원 바이킹 요새", "Northern Frost Viking Holdfast", ["nordic-fort", "바이킹요새", "북방요새", "설원성채"]),
  wmLandmark("v2-volcano-citadel", "wm-v2-landmark-volcano-citadel", "arcane", 2, 2, "화산 분화구 마왕성", "Volcanic Demon Lord Citadel", ["volcano-citadel", "마왕성", "화산성채", "용암요새"]),
  wmLandmark("v2-swamp-ruins", "wm-v2-landmark-swamp-ruins", "arcane", 2, 2, "저주받은 늪지 고대 폐허", "Cursed Bog Sunken Ruins", ["swamp-ruins", "늪지폐허", "저주폐허", "수몰유적"]),
  wmLandmark("v2-megalith-altar", "wm-v2-landmark-megalith-altar", "desert", 2, 2, "선사 거석 환상열석 제단", "Prehistoric Megalith Stone Circle", ["megalith-altar", "거석제단", "환상열석", "선사유적"]),
  // WM-200 Expansion: 140 additional 3x3 / 2x3 / 2x2 overworld capitals, towers & landmarks
  ...objectsCatalog.landmarks.map((o) =>
    wmLandmark(
      o.id,
      o.slug,
      o.family as WorldmapTerrainFamily,
      o.width,
      o.height,
      o.ko,
      o.en,
      [o.slug, o.ko.replace(/\s+/g, ""), o.en.toLowerCase()],
    ),
  ),
];

export interface WorldmapV2PropDef {
  readonly id: string;
  readonly kitId: `wmi-v2-${string}`;
  readonly family: WorldmapTerrainFamily;
  readonly walkable: boolean;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

function wmProp(
  id: string,
  family: WorldmapTerrainFamily,
  walkable: boolean,
  ko: string,
  en: string,
  aliases: readonly string[],
): WorldmapV2PropDef {
  return { id, kitId: `wmi-v2-${id}`, family, walkable, ko, en, aliases };
}

export const WORLDMAP_V2_PROPS: readonly WorldmapV2PropDef[] = [
  wmProp("v2-prop-galleon-ship", "fantasy", true, "대양 범선", "Sailing Galleon Ship", ["범선", "해상범선", "galleon"]),
  wmProp("v2-prop-sky-airship", "modern-sf", true, "천공 비공정", "Sky Airship", ["비공정", "비행선", "airship"]),
  wmProp("v2-prop-sea-whirlpool", "fantasy", false, "대양 소용돌이", "Ocean Whirlpool Hazard", ["소용돌이", "해상소용돌이", "whirlpool"]),
  wmProp("v2-prop-sea-reefs", "desert", false, "해안 암초 군락", "Coastal Sea Reefs", ["암초", "해안암초", "reefs"]),
  wmProp("v2-prop-wooden-pier", "fantasy", true, "항구 목조 부두", "Coastal Timber Pier", ["목조부두", "선착장", "pier"]),
  wmProp("v2-prop-ancient-obelisk", "arcane", false, "고대 웨이포인트 오벨리스크", "Ancient Waypoint Obelisk", ["오벨리스크", "웨이포인트", "obelisk"]),
  // WM-200 Expansion: 60 additional 1x1 miniature camps, ships, vehicles, shrines & waypoints
  ...objectsCatalog.props.map((o) =>
    wmProp(
      o.id,
      o.family as WorldmapTerrainFamily,
      o.walkable,
      o.ko,
      o.en,
      [o.id.replace(/^v2-obj-/, ""), o.ko.replace(/\s+/g, ""), o.en.toLowerCase()],
    ),
  ),
];

const THEME_FAMILY_MAP: Record<string, readonly WorldmapTerrainFamily[]> = {
  fantasy: ["fantasy", "arcane"],
  "fantasy-dungeons": ["fantasy", "arcane"],
  classical: ["fantasy", "desert"],
  monster: ["fantasy", "desert"],
  joseon: ["eastern", "fantasy"],
  eastern: ["eastern", "fantasy"],
  "desert-east": ["desert", "eastern"],
  desert: ["desert", "fantasy"],
  "sea-isles": ["desert", "fantasy"],
  "modern-town": ["modern-sf", "fantasy"],
  "modern-sf": ["modern-sf", "arcane"],
  "dark-gothic": ["arcane", "fantasy"],
  arcane: ["arcane", "fantasy"],
  alien: ["arcane", "modern-sf"],
  prehistoric: ["desert", "fantasy"],
  steampunk: ["modern-sf", "fantasy"],
};

export function worldmapV2BrushesForTheme(themeId: string | undefined): readonly WorldmapTerrainV2Def[] {
  const fams = (themeId && THEME_FAMILY_MAP[themeId]) || ["fantasy"];
  return WORLDMAP_TERRAIN_V2_BRUSHES.filter((b) => fams.includes(b.family));
}

export function resolveWorldmapTerrainV2Exact(query: string | undefined): WorldmapTerrainV2Def | null {
  if (!query) return null;
  const raw = query.trim().toLowerCase();
  const norm = raw.replace(/[\s_]+/g, "-");
  if (!norm) return null;
  for (const item of WORLDMAP_TERRAIN_V2_BRUSHES) {
    if (
      item.slug === norm ||
      item.kind === raw ||
      item.ko.toLowerCase() === raw ||
      item.en.toLowerCase() === raw ||
      item.aliases.some((a) => a.toLowerCase() === raw || a.toLowerCase().replace(/[\s_]+/g, "-") === norm)
    ) {
      return item;
    }
  }
  return null;
}

export function resolveWorldmapTerrainV2(query: string | undefined): WorldmapTerrainV2Def | null {
  const exact = resolveWorldmapTerrainV2Exact(query);
  if (exact) return exact;
  if (!query) return null;
  const raw = query.trim().toLowerCase();
  if (!raw) return null;
  let best: { item: WorldmapTerrainV2Def; score: number } | null = null;
  for (const item of WORLDMAP_TERRAIN_V2_BRUSHES) {
    for (const cand of [item.slug, item.ko.toLowerCase(), item.en.toLowerCase(), ...item.aliases.map((a) => a.toLowerCase())]) {
      if (raw.includes(cand) || cand.includes(raw)) {
        const score = raw.includes(cand) ? cand.length : raw.length;
        if (!best || score > best.score) best = { item, score };
      }
    }
  }
  return best?.item ?? null;
}

export function resolveWorldmapV2Landmark(query: string | undefined): WorldmapV2LandmarkDef | null {
  if (!query) return null;
  const raw = query.trim().toLowerCase();
  const norm = raw.replace(/[\s_]+/g, "-");
  if (!norm) return null;
  for (const lm of WORLDMAP_V2_LANDMARKS) {
    if (
      lm.id === norm ||
      lm.kitId === norm ||
      lm.slug === norm ||
      lm.ko.toLowerCase() === raw ||
      lm.en.toLowerCase() === raw ||
      lm.aliases.some((a) => a.toLowerCase() === raw || a.toLowerCase().replace(/[\s_]+/g, "-") === norm)
    ) {
      return lm;
    }
  }
  return null;
}

export function resolveWorldmapV2Bridge(query: string | undefined): WorldmapV2BridgeDef | null {
  if (!query) return null;
  const raw = query.trim().toLowerCase();
  const norm = raw.replace(/[\s_]+/g, "-");
  if (!norm) return null;
  for (const br of WORLDMAP_V2_BRIDGES) {
    if (
      br.id === norm ||
      br.kitId === norm ||
      br.ko.toLowerCase() === raw ||
      br.en.toLowerCase() === raw ||
      br.aliases.some((a) => a.toLowerCase() === raw || a.toLowerCase().replace(/[\s_]+/g, "-") === norm)
    ) {
      return br;
    }
  }
  return null;
}

export function resolveWorldmapV2Prop(query: string | undefined): WorldmapV2PropDef | null {
  if (!query) return null;
  const raw = query.trim().toLowerCase();
  const norm = raw.replace(/[\s_]+/g, "-");
  if (!norm) return null;
  for (const pr of WORLDMAP_V2_PROPS) {
    if (
      pr.id === norm ||
      pr.kitId === norm ||
      pr.ko.toLowerCase() === raw ||
      pr.en.toLowerCase() === raw ||
      pr.aliases.some((a) => a.toLowerCase() === raw || a.toLowerCase().replace(/[\s_]+/g, "-") === norm)
    ) {
      return pr;
    }
  }
  return null;
}
