// project/worldTerrainPacks.ts
// `object-gen-v5` (`object-gen-v2 terrain`) 전 세계관 + 실내·던전·숲·폭포·기믹·보스 지형 확장 카탈로그 & 자연어 해석기.
import rpgTerrainCatalog from "../assets/rpgTerrainV3Catalog.json";

export const EXPANDED_TERRAIN_WORLD_SLUGS = [
  "beodeul-city",
  "atlas-biome-interior",
  "murim-wuxia",
  "desert-east",
  "sengoku-edo",
  "cyberpunk-city",
  "steampunk-city",
  "snow-north",
  "gothic-manor",
  "sky-island",
  "pirate-isles",
  "wasteland-ruins",
  "wizarding-world",
  "farm-valley",
  "prehistoric",
  "sf-station",
  "occult-zombie",
  "hunter-gate",
  "modern-campus",
] as const;

export type ExpandedTerrainWorldSlug = (typeof EXPANDED_TERRAIN_WORLD_SLUGS)[number];

export interface WorldCliffSetDef {
  readonly world: ExpandedTerrainWorldSlug;
  readonly slug: string;
  readonly cliffGroupId: string;
  readonly variantGroupId: `${string}-variants`;
  readonly stairGroupId: string;
  readonly facadeKitId: `${string}-facade`;
  readonly wideFacadeKitId: `${string}-facade-wide`;
  readonly stairKitId: `${string}-section`;
  readonly extensibleHeight?: boolean;
  readonly midGroupId?: `${string}-mid`;
  readonly tall3FacadeKitId?: `${string}-facade-tall3`;
  readonly tall3WideFacadeKitId?: `${string}-facade-wide-tall3`;
  readonly tall3StairKitId?: `${string}-tall3`;
  readonly tall4FacadeKitId?: `${string}-facade-tall4`;
  readonly tall4WideFacadeKitId?: `${string}-facade-wide-tall4`;
  readonly tall4StairKitId?: `${string}-tall4`;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export interface WorldFenceAutotileDef {
  readonly world: ExpandedTerrainWorldSlug;
  readonly slug: string;
  readonly autotileId: string;
  readonly tileGroupId: string;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export interface WorldWaterAutotileDef {
  readonly world: ExpandedTerrainWorldSlug;
  readonly slug: string;
  readonly autotileId: string;
  readonly tileGroupId: string;
  readonly outerGroupId: string;
  readonly passable: boolean;
  readonly alphaEdge?: boolean;
  readonly terrainPriority?: number;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export interface WorldRoadAutotileDef {
  readonly world: ExpandedTerrainWorldSlug;
  readonly slug: string;
  readonly autotileId: string;
  readonly tileGroupId: string;
  readonly outerGroupId: string;
  readonly passable: boolean;
  readonly alphaEdge?: boolean;
  readonly terrainPriority?: number;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export interface WorldBiomeAutotileDef {
  readonly world: ExpandedTerrainWorldSlug;
  readonly slug: string;
  readonly autotileId: string;
  readonly tileGroupId: string;
  readonly outerGroupId: string;
  readonly passable: boolean;
  readonly alphaEdge?: boolean;
  readonly terrainPriority?: number;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export interface WorldBridgeSetDef {
  readonly world: ExpandedTerrainWorldSlug;
  readonly slug: string;
  readonly tileGroupId: string;
  readonly horizontalKitId: `${string}-h`;
  readonly verticalKitId: `${string}-v`;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export interface WorldTrackAutotileDef {
  readonly world: ExpandedTerrainWorldSlug;
  readonly slug: string;
  readonly autotileId: string;
  readonly tileGroupId: string;
  readonly passable: boolean;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export interface WorldWaterfallSetDef {
  readonly world: ExpandedTerrainWorldSlug;
  readonly slug: string;
  readonly tileGroupId: string;
  readonly cascadeKitId: string;
  readonly midStripKitId: string;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export interface WorldPortalSetDef {
  readonly world: ExpandedTerrainWorldSlug;
  readonly slug: string;
  readonly tileGroupId: string;
  readonly portalKitId: string;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export interface WorldPillarSetDef {
  readonly world: ExpandedTerrainWorldSlug;
  readonly slug: string;
  readonly width: 1 | 2;
  readonly tileGroupId: string;
  readonly h2KitId: `${string}-h2`;
  readonly h3KitId: `${string}-h3`;
  readonly h4KitId: `${string}-h4`;
  readonly brokenKitId: `${string}-broken`;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export type WallBayKind = "plain" | "door" | "window" | "feature";

export interface WorldWallBaySetDef {
  readonly world: ExpandedTerrainWorldSlug;
  readonly slug: string;
  readonly width: 1 | 2 | 3 | 4;
  readonly height: 2 | 3;
  readonly parentWall: string;
  readonly bayKind: WallBayKind;
  readonly tileGroupId: string;
  readonly bayKitId: string;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export type WallOverlayKind =
  | "art"
  | "climb"
  | "damage"
  | "decor"
  | "door"
  | "elemental"
  | "gimmick"
  | "hearth"
  | "light"
  | "nature"
  | "pipe"
  | "shelf"
  | "sign"
  | "tech"
  | "unit"
  | "window";

export interface WorldWallOverlaySetDef {
  readonly world: ExpandedTerrainWorldSlug;
  readonly slug: string;
  readonly width: 1 | 2 | 3;
  readonly height: 2 | 3;
  readonly overlayKind: WallOverlayKind;
  readonly climbable: boolean;
  readonly tileGroupId: string;
  readonly overlayKitId: string;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export interface CombinatorialWallPair {
  readonly lowerWall: WorldCliffSetDef;
  readonly upperOverlay: WorldWallOverlaySetDef;
  readonly wallHeight: 2 | 3;
  readonly lowerFacadeKitId: string;
  readonly upperOverlayKitId: string;
  readonly overlayWidth: 1 | 2 | 3;
  readonly overlayHeight: 2 | 3;
  readonly climbable: boolean;
}

export interface VariedWallRunSlot {
  readonly xOffset: number;
  readonly width: number;
  readonly kind: "plain" | "native-bay" | "overlay";
  readonly kitId: string;
  readonly layer: "lower" | "upper";
  readonly slug: string;
  readonly ko: string;
}

export interface CombinatorialWallStats {
  readonly wallCount: number;
  readonly h3WallCount: number;
  readonly h2WallCount: number;
  readonly nativeWallBayCount: number;
  readonly nativeH3BayCount: number;
  readonly nativeH2BayCount: number;
  readonly transparentOverlayCount: number;
  readonly liveCombinatorialPairs: number;
  readonly effectiveTotalWallDesigns: number;
}

function cliffDef(
  world: ExpandedTerrainWorldSlug,
  pfx: string,
  slug: string,
  ko: string,
  en: string,
  aliases: readonly string[],
  extensibleHeight = false,
): WorldCliffSetDef {
  return {
    world,
    slug,
    cliffGroupId: `${pfx}:cliff-${slug}`,
    variantGroupId: `${pfx}:cliff-${slug}-variants`,
    stairGroupId: `${pfx}:stair-${slug}`,
    facadeKitId: `${pfx}-cliff-${slug}-facade`,
    wideFacadeKitId: `${pfx}-cliff-${slug}-facade-wide`,
    stairKitId: `${pfx}-stair-${slug}-section`,
    ...(extensibleHeight
      ? {
          extensibleHeight: true,
          midGroupId: `${pfx}:cliff-${slug}-mid` as const,
          tall3FacadeKitId: `${pfx}-cliff-${slug}-facade-tall3` as const,
          tall3WideFacadeKitId: `${pfx}-cliff-${slug}-facade-wide-tall3` as const,
          tall3StairKitId: `${pfx}-stair-${slug}-tall3` as const,
          tall4FacadeKitId: `${pfx}-cliff-${slug}-facade-tall4` as const,
          tall4WideFacadeKitId: `${pfx}-cliff-${slug}-facade-wide-tall4` as const,
          tall4StairKitId: `${pfx}-stair-${slug}-tall4` as const,
        }
      : {}),
    ko,
    en,
    aliases,
  };
}

function fenceDef(
  world: ExpandedTerrainWorldSlug,
  pfx: string,
  slug: string,
  ko: string,
  en: string,
  aliases: readonly string[],
): WorldFenceAutotileDef {
  return {
    world,
    slug,
    autotileId: `${pfx}-at-fence-${slug}`,
    tileGroupId: `${pfx}:at-fence-${slug}`,
    ko,
    en,
    aliases,
  };
}

function waterDef(
  world: ExpandedTerrainWorldSlug,
  pfx: string,
  slug: string,
  ko: string,
  en: string,
  aliases: readonly string[],
  passable = false,
  alphaEdge = false,
  terrainPriority?: number,
): WorldWaterAutotileDef {
  return {
    world,
    slug,
    autotileId: `${pfx}-at-water-${slug}`,
    tileGroupId: `${pfx}:at-water-${slug}`,
    outerGroupId: `${pfx}:at-water-outer-${slug}`,
    passable,
    ...(alphaEdge ? { alphaEdge: true } : {}),
    ...(terrainPriority !== undefined ? { terrainPriority } : {}),
    ko,
    en,
    aliases,
  };
}

function roadDef(
  world: ExpandedTerrainWorldSlug,
  pfx: string,
  slug: string,
  ko: string,
  en: string,
  aliases: readonly string[],
  passable = true,
  alphaEdge = false,
  terrainPriority?: number,
): WorldRoadAutotileDef {
  return {
    world,
    slug,
    autotileId: `${pfx}-at-road-${slug}`,
    tileGroupId: `${pfx}:at-road-${slug}`,
    outerGroupId: `${pfx}:at-road-outer-${slug}`,
    passable,
    ...(alphaEdge ? { alphaEdge: true } : {}),
    ...(terrainPriority !== undefined ? { terrainPriority } : {}),
    ko,
    en,
    aliases,
  };
}

function biomeDef(
  world: ExpandedTerrainWorldSlug,
  pfx: string,
  slug: string,
  ko: string,
  en: string,
  aliases: readonly string[],
  passable = true,
  alphaEdge = false,
  terrainPriority?: number,
): WorldBiomeAutotileDef {
  return {
    world,
    slug,
    autotileId: `${pfx}-at-biome-${slug}`,
    tileGroupId: `${pfx}:at-biome-${slug}`,
    outerGroupId: `${pfx}:at-biome-outer-${slug}`,
    passable,
    ...(alphaEdge ? { alphaEdge: true } : {}),
    ...(terrainPriority !== undefined ? { terrainPriority } : {}),
    ko,
    en,
    aliases,
  };
}

function bridgeDef(
  world: ExpandedTerrainWorldSlug,
  pfx: string,
  slug: string,
  ko: string,
  en: string,
  aliases: readonly string[],
): WorldBridgeSetDef {
  return {
    world,
    slug,
    tileGroupId: `${pfx}:bridge-${slug}`,
    horizontalKitId: `${pfx}-bridge-${slug}-h`,
    verticalKitId: `${pfx}-bridge-${slug}-v`,
    ko,
    en,
    aliases,
  };
}

export const WORLD_CLIFF_SETS: readonly WorldCliffSetDef[] = [
  // Beodeul City (4; 3 flagship outdoor cliffs support variable N-tile height)
  cliffDef("beodeul-city", "bd", "meadow-limestone", "버들항 초원 석회암 절벽", "Beodeul Meadow Limestone Cliff", ["meadow-limestone", "beodeul-cliff", "초원절벽", "석회암절벽", "버들항절벽", "언덕단차"], true),
  cliffDef("beodeul-city", "bd", "harbor-seawall", "버들항 석축 항구 방파제", "Beodeul Stone Harbor Seawall", ["harbor-seawall", "stone-quay", "항구방파제", "돌부두", "선착장단차", "항구석축"]),
  cliffDef("beodeul-city", "bd", "castle-rampart", "왕국 성채 석조 단차", "Medieval Kingdom Stone Rampart", ["castle-rampart", "kingdom-rampart", "성채석축", "왕국성벽", "성곽단차"], true),
  cliffDef("beodeul-city", "bd", "alpine-frost-cliff", "북방 설산 빙벽 절벽", "Northern Alpine Frost Cliff", ["alpine-frost-cliff", "frost-cliff", "설산절벽", "빙벽", "눈절벽"], true),
  // Tier-1 Flagship Genre Worlds (2 cliffs each = 10)
  cliffDef("murim-wuxia", "mu", "jade-mountain-cliff", "무림 기암괴석 산악 절벽", "Murim Jade Mountain Cliff", ["jade-mountain-cliff", "murim-cliff", "무림절벽", "기암절벽", "기암괴석", "산악단차"]),
  cliffDef("murim-wuxia", "mu", "sect-stone-terrace", "무림 문파 석축 테라스", "Murim Sect Carved Stone Terrace", ["sect-stone-terrace", "문파석축", "석축테라스", "도장단차"]),
  cliffDef("desert-east", "de", "sandstone-mesa-cliff", "사막 사암 협곡 절벽", "Desert Sandstone Mesa Cliff", ["sandstone-mesa-cliff", "desert-cliff", "사막절벽", "사암협곡", "사암절벽"]),
  cliffDef("desert-east", "de", "bazaar-adobe-terrace", "바자르 흙벽돌 단차", "Desert Bazaar Adobe Terrace", ["bazaar-adobe-terrace", "바자르단차", "흙벽돌단차", "사막테라스"]),
  cliffDef("sengoku-edo", "se", "ishigaki-rampart", "에도 성곽 이시가키 석축", "Sengoku Ishigaki Castle Stone Wall", ["ishigaki-rampart", "ishigaki", "이시가키", "성곽석축", "에도단차", "천수각석축"]),
  cliffDef("sengoku-edo", "se", "cedar-mountain-cliff", "삼나무 산길 암반 절벽", "Sengoku Cedar Mountain Rock Cliff", ["cedar-mountain-cliff", "삼나무절벽", "산길암반", "에도절벽"]),
  cliffDef("cyberpunk-city", "cp", "neon-megawall-cliff", "사이버 메가스트럭처 단차 옹벽", "Cyberpunk Megastructure Retaining Cliff", ["neon-megawall-cliff", "cyber-cliff", "사이버옹벽", "메가스트럭처", "네온단차"]),
  cliffDef("cyberpunk-city", "cp", "undercity-pipe-wall", "언더시티 배관 단차벽", "Cyberpunk Undercity Pipe Retaining Wall", ["undercity-pipe-wall", "언더시티벽", "배관옹벽", "하층도시벽"]),
  cliffDef("steampunk-city", "sp", "brass-brick-viaduct", "스팀펑크 벽돌·황동 고가 옹벽", "Steampunk Brass & Brick Viaduct Cliff", ["brass-brick-viaduct", "steampunk-cliff", "스팀펑크옹벽", "황동옹벽", "벽돌고가"]),
  cliffDef("steampunk-city", "sp", "soot-stone-embankment", "그을음 석축 운하 제방", "Steampunk Soot-Stained Stone Embankment", ["soot-stone-embankment", "운하제방", "그을음석축", "공업석벽"]),
  // Tier-2 Genre Worlds (1 signature cliff each = 12)
  cliffDef("snow-north", "sn", "glacier-ice-cliff", "북방 빙하 얼음 절벽", "Northern Glacier Ice Cliff", ["glacier-ice-cliff", "glacier-cliff", "빙하절벽", "얼음절벽", "북방단차"]),
  cliffDef("gothic-manor", "gm", "crypt-stone-terrace", "고딕 석조 지하묘지 단차", "Gothic Crypt Stone Retaining Terrace", ["crypt-stone-terrace", "gothic-cliff", "고딕단차", "고딕석축", "저택석축"]),
  cliffDef("sky-island", "si", "cloud-marble-cliff", "하늘섬 백대리석 부유 절벽", "Sky Island Cloud Marble Cliff", ["cloud-marble-cliff", "sky-cliff", "하늘섬절벽", "천공절벽", "백대리석단차"]),
  cliffDef("pirate-isles", "pi", "coral-sea-cliff", "해적 군도 산호 해안 절벽", "Pirate Isles Coral Sea Cliff", ["coral-sea-cliff", "pirate-cliff", "산호절벽", "해안절벽", "섬단차"]),
  cliffDef("wasteland-ruins", "wl", "rusted-rebar-cliff", "폐허 철근 붕괴 제방 절벽", "Wasteland Rusted Rebar Embankment", ["rusted-rebar-cliff", "wasteland-cliff", "폐허절벽", "철근제방", "황무지옹벽"]),
  cliffDef("wizarding-world", "wz", "arcane-castle-cliff", "마법성 하이랜드 암반 석축", "Arcane Highland Castle Cliff", ["arcane-castle-cliff", "wizarding-cliff", "마법성절벽", "하이랜드절벽", "성채암반"]),
  cliffDef("farm-valley", "fm", "meadow-earth-bank", "농장 계곡 초원 흙언덕 단차", "Farm Valley Sunlit Earth Bank", ["meadow-earth-bank", "farm-cliff", "농장언덕", "흙언덕", "목장단차"]),
  cliffDef("prehistoric", "ph", "volcanic-basalt-cliff", "선사 정글 현무암 원시 절벽", "Prehistoric Jungle Basalt Cliff", ["volcanic-basalt-cliff", "prehistoric-cliff", "원시절벽", "정글절벽", "선사단차"]),
  cliffDef("sf-station", "sf", "bulkhead-deck-cliff", "우주정거장 티타늄 격벽 단차", "SF Station Titanium Bulkhead Deck", ["bulkhead-deck-cliff", "sf-cliff", "격벽단차", "우주선갑판", "정거장단차"]),
  cliffDef("occult-zombie", "oz", "talisman-stone-wall", "오컬트 낡은 사당 석축 옹벽", "Occult Weathered Shrine Retaining Wall", ["talisman-stone-wall", "occult-cliff", "사당석축", "오컬트옹벽", "부적석축"]),
  cliffDef("hunter-gate", "hg", "mana-crystal-cliff", "게이트 던전 마석 암반 절벽", "Hunter Gate Mana Crystal Cliff", ["mana-crystal-cliff", "hunter-cliff", "마석절벽", "게이트절벽", "던전암반"]),
  cliffDef("modern-campus", "mcmp", "campus-brick-terrace", "대학 캠퍼스 적벽돌 광장 단차", "University Campus Red-Brick Terrace", ["campus-brick-terrace", "campus-cliff", "캠퍼스단차", "적벽돌옹벽", "학교계단"]),
  ...rpgTerrainCatalog.cliffs.map((c) =>
    cliffDef(c.world as ExpandedTerrainWorldSlug, c.pfx, c.slug, c.ko, c.en, c.aliases, Boolean((c as { extensibleHeight?: boolean }).extensibleHeight)),
  ),
];

export const WORLD_FENCE_AUTOTILES: readonly WorldFenceAutotileDef[] = [
  // Beodeul City (4)
  fenceDef("beodeul-city", "bd", "meadow-stone-wall", "버들항 이끼 돌담", "Beodeul Mossy Dry-Stone Wall", ["meadow-stone-wall", "stone-wall", "돌담", "시골돌담", "이끼돌담"]),
  fenceDef("beodeul-city", "bd", "timber-palisade", "마을 원목 목책 울타리", "Village Hewn Timber Palisade", ["timber-palisade", "palisade", "목책", "나무울타리", "통나무울타리"]),
  fenceDef("beodeul-city", "bd", "manor-iron-fence", "귀족 저택 철제 펜스", "Noble Manor Wrought-Iron Fence", ["manor-iron-fence", "iron-fence", "철제펜스", "저택울타리", "귀족펜스"]),
  fenceDef("beodeul-city", "bd", "garden-hedge", "장미 정원 생울타리", "Rose Garden Trimmed Hedge", ["garden-hedge", "rose-hedge", "생울타리", "정원생울타리", "장미울타리"]),
  // 17 Genre Worlds (1 signature fence each = 17)
  fenceDef("murim-wuxia", "mu", "tiled-sect-wall", "무림 기와 담장", "Murim Whitewashed Tiled Sect Wall", ["tiled-sect-wall", "기와담장", "문파담장", "무림울타리"]),
  fenceDef("desert-east", "de", "adobe-parapet-wall", "사막 흙벽돌 난간 담장", "Desert Sun-Baked Adobe Parapet Wall", ["adobe-parapet-wall", "흙벽돌담장", "사막담장", "바자르난간"]),
  fenceDef("sengoku-edo", "se", "plaster-tile-wall", "에도 회벽 기와 담장", "Edo White-Plaster Tiled Wall", ["plaster-tile-wall", "shirokabe", "회벽담장", "에도담장", "에도기와담"]),
  fenceDef("cyberpunk-city", "cp", "holo-security-barrier", "홀로그램 보안 방벽", "Cyberpunk Hologram Security Barrier", ["holo-security-barrier", "홀로그램방벽", "보안방벽", "사이버펜스"]),
  fenceDef("steampunk-city", "sp", "wrought-brass-rail", "주철·황동 난간 펜스", "Steampunk Wrought-Iron & Brass Railing", ["wrought-brass-rail", "황동난간", "주철펜스", "증기울타리"]),
  fenceDef("snow-north", "sn", "frost-pine-palisade", "북방 서리 소나무 목책", "Northern Frost-Capped Pine Palisade", ["frost-pine-palisade", "서리목책", "설원울타리", "북방목책"]),
  fenceDef("gothic-manor", "gm", "gothic-spear-fence", "고딕 첨탑 창살 철제 펜스", "Gothic Spear-Tipped Wrought Iron Fence", ["gothic-spear-fence", "고딕펜스", "창살울타리", "고딕철책"]),
  fenceDef("sky-island", "si", "marble-balustrade", "하늘섬 백대리석 발코니 난간", "Celestial White Marble Balustrade", ["marble-balustrade", "대리석난간", "천공난간", "하늘섬울타리"]),
  fenceDef("pirate-isles", "pi", "rope-bollard-fence", "부두 밧줄·계선주 난간", "Harbor Pier Rope & Bollard Fence", ["rope-bollard-fence", "밧줄난간", "부두울타리", "계선주난간"]),
  fenceDef("wasteland-ruins", "wl", "scrap-barbed-fence", "폐철판·철조망 바리케이드", "Wasteland Scrap-Metal Barbed Barricade", ["scrap-barbed-fence", "철조망울타리", "고철바리케이드", "폐허담장"]),
  fenceDef("wizarding-world", "wz", "wrought-lantern-wall", "마법성 주철 랜턴 석조 담장", "Wizarding Stone & Wrought-Iron Wall", ["wrought-lantern-wall", "마법성담장", "랜턴석조담", "마법성울타리"]),
  fenceDef("farm-valley", "fm", "white-picket-fence", "목장 하얀 말뚝 울타리", "Countryside White Picket Fence", ["white-picket-fence", "하얀울타리", "목장울타리", "말뚝울타리"]),
  fenceDef("prehistoric", "ph", "bone-log-palisade", "원시 뼈·통나무 부족 목책", "Prehistoric Tribal Bone & Log Palisade", ["bone-log-palisade", "부족목책", "뼈울타리", "원시목책"]),
  fenceDef("sf-station", "sf", "energy-glass-rail", "정거장 강화유리 에너지 난간", "Orbital Energy-Glass Safety Railing", ["energy-glass-rail", "에너지난간", "강화유리난간", "정거장펜스"]),
  fenceDef("occult-zombie", "oz", "rusted-corrugated-wall", "녹슨 함석판 골목 가림막", "Rusted Corrugated-Tin Alley Fence", ["rusted-corrugated-wall", "함석담장", "녹슨가림막", "폐골목펜스"]),
  fenceDef("hunter-gate", "hg", "mana-pylon-barrier", "마석 파일런 결계 울타리", "Mana Pylon Arcane Barrier Fence", ["mana-pylon-barrier", "결계울타리", "마석파일런", "게이트방벽"]),
  fenceDef("modern-campus", "mcmp", "campus-hedge-rail", "캠퍼스 화단 관목·철제 난간", "Campus Trimmed Hedge & Iron Railing", ["campus-hedge-rail", "캠퍼스난간", "학교울타리", "교정울타리"]),
  ...rpgTerrainCatalog.fences.map((f) => fenceDef(f.world as ExpandedTerrainWorldSlug, f.pfx, f.slug, f.ko, f.en, f.aliases)),
];

export const WORLD_WATER_AUTOTILES: readonly WorldWaterAutotileDef[] = [
  waterDef("murim-wuxia", "mu", "lotus-pond", "무림 비취 연꽃 연못", "Murim Jade Lotus Pond", ["lotus-pond", "jade-pond", "연못", "연꽃연못", "비취호수"]),
  waterDef("desert-east", "de", "oasis-spring", "사막 에메랄드 오아시스 수계", "Desert Emerald Oasis Spring", ["oasis-spring", "oasis", "오아시스", "사막호수", "샘물"]),
  waterDef("sengoku-edo", "se", "koi-moat", "성곽 해자 · 잉어 수로", "Castle Stone Moat & Koi Canal", ["koi-moat", "castle-moat", "해자", "성곽수로", "잉어연못"]),
  waterDef("cyberpunk-city", "cp", "rain-neon-canal", "네온 반사 도심 빗물 운하", "Neon-Lit Urban Rain Canal", ["rain-neon-canal", "neon-canal", "네온운하", "사이버수로", "빗물운하"]),
  waterDef("steampunk-city", "sp", "steam-canal", "스팀펑크 증기 운하", "Steampunk Industrial Steam Canal", ["steam-canal", "증기운하", "스팀수로", "공업운하"]),
  waterDef("snow-north", "sn", "hot-spring", "설원 노천 온천 수계", "Alpine Geothermal Hot Spring", ["hot-spring", "onsen", "설원온천", "노천온천", "온천"]),
  waterDef("gothic-manor", "gm", "moonlit-moat", "달빛 고딕 저택 해자", "Moonlit Gothic Manor Moat", ["moonlit-moat", "gothic-moat", "달빛해자", "고딕연못"]),
  waterDef("sky-island", "si", "aether-pool", "하늘섬 에테르 성수 연못", "Celestial Aether Spring Pool", ["aether-pool", "sky-pool", "에테르연못", "에테르샘", "성수샘"]),
  waterDef("pirate-isles", "pi", "tropical-lagoon", "열대 산호초 에메랄드 라군", "Tropical Turquoise Coral Lagoon", ["tropical-lagoon", "lagoon", "열대라군", "라군", "산호바다"]),
  waterDef("wasteland-ruins", "wl", "toxic-sump", "황무지 오염 화학 폐수웅덩이", "Wasteland Irradiated Chemical Sump", ["toxic-sump", "chemical-sump", "화학폐수", "오염웅덩이"]),
  waterDef("wizarding-world", "wz", "enchanted-lake", "마법성 신비의 검은 호수", "Enchanted Highland Castle Loch", ["enchanted-lake", "black-loch", "마법호수", "검은호수"]),
  waterDef("farm-valley", "fm", "creek-brook", "농장 계곡 맑은 시냇물", "Sunlit Countryside Farm Brook", ["creek-brook", "farm-brook", "시냇물", "농장개울", "계곡물"]),
  waterDef("prehistoric", "ph", "tar-pit-pool", "선사 원시 지열 타르 늪", "Primordial Geothermal Tar Pool", ["tar-pit-pool", "tar-pit", "타르늪", "원시늪"]),
  waterDef("sf-station", "sf", "hydroponic-basin", "우주정거장 수경재배 냉각수조", "Orbital Hydroponic Coolant Basin", ["hydroponic-basin", "sf-basin", "수경수조", "정거장냉각수"]),
  waterDef("occult-zombie", "oz", "blood-mist-stream", "오컬트 핏빛 안개 하천", "Occult Crimson-Mist Drainage Stream", ["blood-mist-stream", "occult-stream", "핏빛하천", "안개수로"]),
  waterDef("hunter-gate", "hg", "mana-rift-pool", "게이트 던전 마력 균열 수계", "Dungeon Mana Rift Spring Pool", ["mana-rift-pool", "mana-pool", "마력수조", "마력연못", "균열샘"]),
  waterDef("modern-campus", "mcmp", "campus-koi-pond", "캠퍼스 식물원 연못 수계", "Campus Botanical Reflection Pond", ["campus-koi-pond", "campus-pond", "캠퍼스연못", "식물원연못"]),
  ...rpgTerrainCatalog.waters.map((w) => {
    const ext = w as { alphaEdge?: boolean; terrainPriority?: number };
    return waterDef(w.world as ExpandedTerrainWorldSlug, w.pfx, w.slug, w.ko, w.en, w.aliases, false, Boolean(ext.alphaEdge), ext.terrainPriority);
  }),
];

export const WORLD_ROAD_AUTOTILES: readonly WorldRoadAutotileDef[] = [
  roadDef("murim-wuxia", "mu", "blue-stone-road", "무림 청석판 대도", "Murim Blue-Stone Flagstone Road", ["blue-stone-road", "청석길", "청석판길", "무림도로"]),
  roadDef("desert-east", "de", "caravan-sandstone-road", "사막 사암 대상로", "Desert Caravan Sandstone Road", ["caravan-sandstone-road", "대상로", "사암도로", "사막길"]),
  roadDef("sengoku-edo", "se", "kaido-cobble-road", "에도 가도 석판길", "Edo Kaido Cobble Highway", ["kaido-cobble-road", "에도가도", "에도도로", "석판길"]),
  roadDef("cyberpunk-city", "cp", "rain-neon-asphalt", "빗물 네온 아스팔트 도로", "Rain-Slick Neon Asphalt Road", ["rain-neon-asphalt", "네온도로", "빗물아스팔트", "사이버도로"]),
  roadDef("steampunk-city", "sp", "victorian-cobble-road", "빅토리아 조약돌 마차로", "Victorian Cobblestone Carriage Road", ["victorian-cobble-road", "빅토리아도로", "조약돌길", "마차로"]),
  roadDef("snow-north", "sn", "packed-snow-trail", "다져진 설원 썰매길", "Packed Snow Sled Trail", ["packed-snow-trail", "눈길", "설원도로", "썰매길"]),
  roadDef("gothic-manor", "gm", "moonlit-cobble-path", "달빛 고딕 석판 진입로", "Moonlit Gothic Flagstone Path", ["moonlit-cobble-path", "고딕도로", "달빛석판길", "저택진입로"]),
  roadDef("sky-island", "si", "gilded-marble-walk", "금장 백대리석 천공 산책로", "Gilded White-Marble Sky Walkway", ["gilded-marble-walk", "대리석도로", "천공산책로", "하늘섬길"]),
  roadDef("pirate-isles", "pi", "driftwood-boardwalk", "해변 유목 나무 판자길", "Coastal Driftwood Plank Boardwalk", ["driftwood-boardwalk", "판자길", "부두산책로", "해변목도"]),
  roadDef("wasteland-ruins", "wl", "cracked-highway", "균열 폐허 아스팔트 도로", "Cracked Wasteland Ruined Highway", ["cracked-highway", "폐허도로", "균열고속도로", "황무지도로"]),
  roadDef("wizarding-world", "wz", "cobble-alley-road", "마법 상점가 자갈 골목길", "Wizarding Cobblestone Market Alley", ["cobble-alley-road", "마법골목길", "상점가도로", "자갈길"]),
  roadDef("farm-valley", "fm", "country-dirt-lane", "시골 농장 다짐 흙길", "Sunlit Countryside Dirt Lane", ["country-dirt-lane", "시골흙길", "농장길", "목장도로"]),
  roadDef("prehistoric", "ph", "red-clay-trail", "선사 붉은 황토 오솔길", "Prehistoric Red Clay Jungle Trail", ["red-clay-trail", "황토길", "원시오솔길", "정글길"]),
  roadDef("sf-station", "sf", "corridor-deck-lane", "우주정거장 중앙 통로 유도선", "Orbital Station Guided Corridor Lane", ["corridor-deck-lane", "정거장통로", "유도선복도", "SF통로"]),
  roadDef("occult-zombie", "oz", "damp-alley-asphalt", "습기 찬 밤골목 아스팔트", "Damp Night-Alley Asphalt Road", ["damp-alley-asphalt", "밤골목도로", "젖은아스팔트", "폐골목길"]),
  roadDef("hunter-gate", "hg", "obsidian-rune-path", "흑요석 룬 던전 통로", "Obsidian Rune-Inlaid Dungeon Path", ["obsidian-rune-path", "룬통로", "흑요석도로", "던전길"]),
  roadDef("modern-campus", "mcmp", "campus-brick-walk", "대학 교정 적벽돌 보도블록", "University Campus Red-Brick Walkway", ["campus-brick-walk", "교정보도블록", "캠퍼스산책로", "적벽돌길"]),
  ...rpgTerrainCatalog.roads.map((r) => {
    const ext = r as { alphaEdge?: boolean; terrainPriority?: number };
    return roadDef(r.world as ExpandedTerrainWorldSlug, r.pfx, r.slug, r.ko, r.en, r.aliases, true, Boolean(ext.alphaEdge), ext.terrainPriority);
  }),
];

export const WORLD_BIOME_AUTOTILES: readonly WorldBiomeAutotileDef[] = [
  biomeDef("murim-wuxia", "mu", "bamboo-courtyard", "대숲 이끼 정원 바닥", "Bamboo Courtyard Mossy Ground", ["bamboo-courtyard", "대숲정원", "이끼안뜰", "무림마당"]),
  biomeDef("desert-east", "de", "mosaic-courtyard", "오아시스 모자이크 안뜰", "Desert Mosaic Tile Courtyard", ["mosaic-courtyard", "모자이크안뜰", "사막광장", "궁전바닥"]),
  biomeDef("sengoku-edo", "se", "zen-raked-gravel", "선종 가레산스이 자갈 정원", "Zen Raked Gravel Temple Garden", ["zen-raked-gravel", "자갈정원", "가레산스이", "사찰정원"]),
  biomeDef("cyberpunk-city", "cp", "grated-catwalk-deck", "공업 스틸 그레이팅 데크", "Industrial Steel Grated Catwalk Deck", ["grated-catwalk-deck", "그레이팅데크", "철망바닥", "공업데크"]),
  biomeDef("steampunk-city", "sp", "brass-boiler-deck", "황동 리벳 보일러실 데크", "Brass Riveted Boiler-Room Deck", ["brass-boiler-deck", "보일러데크", "황동바닥", "기관실바닥"]),
  biomeDef("snow-north", "sn", "nordic-timber-floor", "노르딕 원목 대청 마루", "Nordic Warm Timber Hall Floor", ["nordic-timber-floor", "노르딕마루", "산장바닥", "북방목재바닥"]),
  biomeDef("gothic-manor", "gm", "velvet-checker-hall", "고딕 벨벳·대리석 체커 홀", "Gothic Velvet & Marble Checker Hall", ["velvet-checker-hall", "체커대리석", "고딕홀바닥", "저택실내"]),
  biomeDef("sky-island", "si", "sunlit-sky-meadow", "햇살 하늘섬 초원 화단", "Sunlit Sky-Island Meadow Turf", ["sunlit-sky-meadow", "하늘초원", "부유섬잔디", "천공화단"]),
  biomeDef("pirate-isles", "pi", "ship-plank-deck", "범선 갑판 목재 바닥", "Galleon Wooden Ship Plank Deck", ["ship-plank-deck", "갑판바닥", "범선갑판", "선박바닥"]),
  biomeDef("wasteland-ruins", "wl", "scrap-metal-floor", "녹슨 고철판 거점 바닥", "Rusted Welded Scrap-Metal Floor", ["scrap-metal-floor", "고철바닥", "폐철판바닥", "거점바닥"]),
  biomeDef("wizarding-world", "wz", "great-hall-flagstone", "마법 학교 대연회장 판석 바닥", "Great Hall Polished Flagstone Floor", ["great-hall-flagstone", "대연회장바닥", "성채판석", "마법학교바닥"]),
  biomeDef("farm-valley", "fm", "plowed-crop-soil", "농장 이랑 밭흙 경작지", "Plowed Furrowed Crop Field Soil", ["plowed-crop-soil", "밭흙", "경작지", "농장이랑"]),
  biomeDef("prehistoric", "ph", "fern-jungle-floor", "고대 양치류 정글 숲바닥", "Ancient Fern Jungle Floor", ["fern-jungle-floor", "양치류정글", "원시숲바닥", "선사초원"]),
  biomeDef("sf-station", "sf", "titanium-hex-floor", "티타늄 육각 모듈 갑판 바닥", "Titanium Hex-Grid Station Floor", ["titanium-hex-floor", "티타늄바닥", "육각갑판", "정거장바닥"]),
  biomeDef("occult-zombie", "oz", "worn-linoleum-floor", "낡은 폐건물 리놀륨 바닥", "Worn Abandoned Hospital Linoleum Floor", ["worn-linoleum-floor", "리놀륨바닥", "폐병원바닥", "폐건물실내"]),
  biomeDef("hunter-gate", "hg", "crystal-cavern-floor", "수정 동굴 마석 암반 바닥", "Mana-Crystal Cavern Stone Floor", ["crystal-cavern-floor", "수정동굴바닥", "마석암반", "던전바닥"]),
  biomeDef("modern-campus", "mcmp", "lecture-wood-floor", "강의동 원목 마루 바닥", "University Lecture-Hall Wood Floor", ["lecture-wood-floor", "강의실바닥", "교실마루", "원목복도"]),
  ...rpgTerrainCatalog.biomes.map((b) => {
    const ext = b as { alphaEdge?: boolean; terrainPriority?: number };
    return biomeDef(b.world as ExpandedTerrainWorldSlug, b.pfx, b.slug, b.ko, b.en, b.aliases, true, Boolean(ext.alphaEdge), ext.terrainPriority);
  }),
];

export const WORLD_BRIDGE_SETS: readonly WorldBridgeSetDef[] = [
  bridgeDef("beodeul-city", "bd", "stone-arch-bridge", "버들항 석조 아치 다리", "Beodeul Stone Arch Water Bridge", ["stone-arch-bridge", "beodeul-bridge", "석조다리", "아치교", "강다리"]),
  bridgeDef("murim-wuxia", "mu", "jade-pavilion-bridge", "무림 비취·주칠 목교", "Murim Jade & Lacquer Pavilion Bridge", ["jade-pavilion-bridge", "murim-bridge", "무림다리", "주칠목교", "연못다리"]),
  bridgeDef("desert-east", "de", "sandstone-canal-bridge", "사막 사암 아치 운하교", "Desert Sandstone Canal Arch Bridge", ["sandstone-canal-bridge", "desert-bridge", "사암다리", "오아시스다리", "사막운하교"]),
  bridgeDef("sengoku-edo", "se", "vermilion-taiko-bridge", "에도 주홍 타이코바시 목교", "Edo Vermilion Taiko-Bashi Bridge", ["vermilion-taiko-bridge", "taiko-bridge", "타이코바시", "에도다리", "해자다리"]),
  bridgeDef("cyberpunk-city", "cp", "neon-steel-bridge", "사이버 네온 강철 보도교", "Cyberpunk Neon Steel Footbridge", ["neon-steel-bridge", "cyber-bridge", "네온보도교", "사이버다리", "운하철교"]),
  bridgeDef("steampunk-city", "sp", "brass-rivet-bridge", "스팀펑크 황동 리벳 철교", "Steampunk Brass Riveted Canal Bridge", ["brass-rivet-bridge", "steampunk-bridge", "황동철교", "리벳다리", "증기운하교"]),
  ...rpgTerrainCatalog.bridges.map((b) => bridgeDef(b.world as ExpandedTerrainWorldSlug, b.pfx, b.slug, b.ko, b.en, b.aliases)),
];

export const WORLD_TRACK_AUTOTILES: readonly WorldTrackAutotileDef[] = rpgTerrainCatalog.tracks.map((t) => ({
  world: t.world as ExpandedTerrainWorldSlug,
  slug: t.slug,
  autotileId: `${t.pfx}-at-track-${t.slug}`,
  tileGroupId: `${t.pfx}:at-track-${t.slug}`,
  passable: t.passable,
  ko: t.ko,
  en: t.en,
  aliases: t.aliases,
}));

export const WORLD_WATERFALL_SETS: readonly WorldWaterfallSetDef[] = rpgTerrainCatalog.waterfalls.map((w) => ({
  world: w.world as ExpandedTerrainWorldSlug,
  slug: w.slug,
  tileGroupId: `${w.pfx}:waterfall-${w.slug}`,
  cascadeKitId: `${w.pfx}-waterfall-${w.slug}`,
  midStripKitId: `${w.pfx}-waterfall-${w.slug}-mid`,
  ko: w.ko,
  en: w.en,
  aliases: w.aliases,
}));

export const WORLD_PORTAL_SETS: readonly WorldPortalSetDef[] = rpgTerrainCatalog.portals.map((p) => ({
  world: p.world as ExpandedTerrainWorldSlug,
  slug: p.slug,
  tileGroupId: `${p.pfx}:portal-${p.slug}`,
  portalKitId: `${p.pfx}-portal-${p.slug}`,
  ko: p.ko,
  en: p.en,
  aliases: p.aliases,
}));

export const WORLD_PILLAR_SETS: readonly WorldPillarSetDef[] = rpgTerrainCatalog.pillars.map((p) => ({
  world: p.world as ExpandedTerrainWorldSlug,
  slug: p.slug,
  width: (p.width === 2 ? 2 : 1) as 1 | 2,
  tileGroupId: `${p.pfx}:pillar-${p.slug}`,
  h2KitId: `${p.pfx}-pillar-${p.slug}-h2`,
  h3KitId: `${p.pfx}-pillar-${p.slug}-h3`,
  h4KitId: `${p.pfx}-pillar-${p.slug}-h4`,
  brokenKitId: `${p.pfx}-pillar-${p.slug}-broken`,
  ko: p.ko,
  en: p.en,
  aliases: p.aliases,
}));

export const WORLD_WALL_BAY_SETS: readonly WorldWallBaySetDef[] = rpgTerrainCatalog.wallBays.map((b) => ({
  world: b.world as ExpandedTerrainWorldSlug,
  slug: b.slug,
  width: (b.width === 4 ? 4 : b.width === 3 ? 3 : b.width === 2 ? 2 : 1) as 1 | 2 | 3 | 4,
  height: (b.height === 2 ? 2 : 3) as 2 | 3,
  parentWall: b.parentWall,
  bayKind: b.bayKind as WallBayKind,
  tileGroupId: `${b.pfx}:wall-bay-${b.slug}`,
  bayKitId: `${b.pfx}-wall-bay-${b.slug}`,
  ko: b.ko,
  en: b.en,
  aliases: b.aliases,
}));

export const WORLD_WALL_OVERLAY_SETS: readonly WorldWallOverlaySetDef[] = (
  rpgTerrainCatalog.wallOverlays ?? []
).map((o) => ({
  world: o.world as ExpandedTerrainWorldSlug,
  slug: o.slug,
  width: (o.width === 3 ? 3 : o.width === 2 ? 2 : 1) as 1 | 2 | 3,
  height: (o.height === 3 ? 3 : 2) as 2 | 3,
  overlayKind: o.overlayKind as WallOverlayKind,
  climbable: Boolean(o.climbable),
  tileGroupId: `${o.pfx}:wall-overlay-${o.slug}`,
  overlayKitId: `${o.pfx}-wall-overlay-${o.slug}`,
  ko: o.ko,
  en: o.en,
  aliases: o.aliases,
}));

function resolveWorldItem<
  T extends { readonly world: ExpandedTerrainWorldSlug; readonly slug: string; readonly aliases: readonly string[]; readonly ko: string; readonly en: string; readonly tileGroupId?: string },
>(
  items: readonly T[],
  query: string | undefined,
  world?: ExpandedTerrainWorldSlug,
  allowedTileGroupIds?: ReadonlySet<string>,
): T | null {
  if (!query) return null;
  let pool = world ? items.filter((i) => i.world === world) : items;
  if (allowedTileGroupIds) {
    pool = pool.filter((i) => i.tileGroupId !== undefined && allowedTileGroupIds.has(i.tileGroupId));
  }
  const rawLower = query.trim().toLowerCase();
  const norm = rawLower.replace(/[\s_]+/g, "-");
  if (!norm) return null;

  for (const item of pool) {
    if (
      item.slug === norm ||
      item.ko.toLowerCase() === rawLower ||
      item.en.toLowerCase() === rawLower ||
      item.aliases.some((a) => a.toLowerCase() === rawLower || a.toLowerCase().replace(/[\s_]+/g, "-") === norm)
    ) {
      return item;
    }
  }
  let best: { item: T; score: number } | null = null;
  for (const item of pool) {
    for (const cand of [item.slug, item.ko.toLowerCase(), item.en.toLowerCase(), ...item.aliases.map((a) => a.toLowerCase())]) {
      if (!cand) continue;
      if (rawLower.includes(cand) || cand.includes(rawLower)) {
        const score = rawLower.includes(cand) ? cand.length : rawLower.length;
        if (!best || score > best.score) best = { item, score };
      }
    }
  }
  return best?.item ?? null;
}

export const resolveWorldCliffSet = (
  query: string | undefined,
  world?: ExpandedTerrainWorldSlug,
): WorldCliffSetDef | null => resolveWorldItem(WORLD_CLIFF_SETS, query, world);

/** Prefer the 5×H non-repeating cliff facade kit when span >= 5 (default), supporting heightTiles 2, 3, or 4 when extensible. */
export const preferredWorldCliffFacadeKitId = (
  def: WorldCliffSetDef,
  spanTiles = 5,
  heightTiles: 2 | 3 | 4 = 2,
): string => {
  if (heightTiles === 4 && def.extensibleHeight) {
    return spanTiles >= 5 ? def.tall4WideFacadeKitId! : def.tall4FacadeKitId!;
  }
  if (heightTiles === 3 && def.extensibleHeight) {
    return spanTiles >= 5 ? def.tall3WideFacadeKitId! : def.tall3FacadeKitId!;
  }
  return spanTiles >= 5 ? def.wideFacadeKitId : def.facadeKitId;
};

export const resolveWorldFenceAutotile = (
  query: string | undefined,
  world?: ExpandedTerrainWorldSlug,
  allowedTileGroupIds?: ReadonlySet<string>,
): WorldFenceAutotileDef | null => resolveWorldItem(WORLD_FENCE_AUTOTILES, query, world, allowedTileGroupIds);

export const resolveWorldWaterAutotile = (
  query: string | undefined,
  world?: ExpandedTerrainWorldSlug,
  allowedTileGroupIds?: ReadonlySet<string>,
): WorldWaterAutotileDef | null => resolveWorldItem(WORLD_WATER_AUTOTILES, query, world, allowedTileGroupIds);

export const resolveWorldRoadAutotile = (
  query: string | undefined,
  world?: ExpandedTerrainWorldSlug,
  allowedTileGroupIds?: ReadonlySet<string>,
): WorldRoadAutotileDef | null => resolveWorldItem(WORLD_ROAD_AUTOTILES, query, world, allowedTileGroupIds);

export const resolveWorldBiomeAutotile = (
  query: string | undefined,
  world?: ExpandedTerrainWorldSlug,
  allowedTileGroupIds?: ReadonlySet<string>,
): WorldBiomeAutotileDef | null => resolveWorldItem(WORLD_BIOME_AUTOTILES, query, world, allowedTileGroupIds);

export const resolveWorldBridgeSet = (
  query: string | undefined,
  world?: ExpandedTerrainWorldSlug,
): WorldBridgeSetDef | null => resolveWorldItem(WORLD_BRIDGE_SETS, query, world);

export const resolveWorldTrackAutotile = (
  query: string | undefined,
  world?: ExpandedTerrainWorldSlug,
  allowedTileGroupIds?: ReadonlySet<string>,
): WorldTrackAutotileDef | null => resolveWorldItem(WORLD_TRACK_AUTOTILES, query, world, allowedTileGroupIds);

export const resolveWorldWaterfallSet = (
  query: string | undefined,
  world?: ExpandedTerrainWorldSlug,
): WorldWaterfallSetDef | null => resolveWorldItem(WORLD_WATERFALL_SETS, query, world);

export const resolveWorldPortalSet = (
  query: string | undefined,
  world?: ExpandedTerrainWorldSlug,
): WorldPortalSetDef | null => resolveWorldItem(WORLD_PORTAL_SETS, query, world);

export const resolveWorldPillarSet = (
  query: string | undefined,
  world?: ExpandedTerrainWorldSlug,
): WorldPillarSetDef | null => resolveWorldItem(WORLD_PILLAR_SETS, query, world);

export const preferredWorldPillarKitId = (
  def: WorldPillarSetDef,
  heightTiles: 2 | 3 | 4 = 3,
): string => (heightTiles === 4 ? def.h4KitId : heightTiles === 2 ? def.h2KitId : def.h3KitId);

export const resolveWorldWallBaySet = (
  query: string | undefined,
  world?: ExpandedTerrainWorldSlug,
): WorldWallBaySetDef | null => resolveWorldItem(WORLD_WALL_BAY_SETS, query, world);

export const wallBaysForWall = (parentWallSlug: string): readonly WorldWallBaySetDef[] =>
  WORLD_WALL_BAY_SETS.filter((b) => b.parentWall === parentWallSlug);

export const resolveWorldWallOverlaySet = (
  query: string | undefined,
  world?: ExpandedTerrainWorldSlug,
): WorldWallOverlaySetDef | null => resolveWorldItem(WORLD_WALL_OVERLAY_SETS, query, world);

export const wallOverlaysByKind = (
  kind?: WallOverlayKind,
): readonly WorldWallOverlaySetDef[] =>
  kind ? WORLD_WALL_OVERLAY_SETS.filter((o) => o.overlayKind === kind) : WORLD_WALL_OVERLAY_SETS;

/**
 * Resolve a combinatorial 2-layer wall pair:
 * - `lower` layer: any world's H=2 or H=3 wall/cliff facade
 * - `upper` layer: any of the 120 transparent binary-alpha wall overlays (doors, windows, decor, ladders, units)
 * Automatically picks an H=3 facade when an H=3 overlay is placed on an extensible wall.
 */
export const composeWallLayerPair = (
  wallQuery: string,
  overlayQuery: string,
  opts?: { readonly world?: ExpandedTerrainWorldSlug; readonly spanTiles?: number },
): CombinatorialWallPair | null => {
  const lowerWall = resolveWorldCliffSet(wallQuery, opts?.world);
  const upperOverlay = resolveWorldWallOverlaySet(overlayQuery);
  if (!lowerWall || !upperOverlay) return null;
  const maxWallHeight: 2 | 3 = lowerWall.extensibleHeight ? 3 : 2;
  if (upperOverlay.height > maxWallHeight) return null;
  const wallHeight: 2 | 3 = upperOverlay.height === 3 ? 3 : 2;
  const lowerFacadeKitId = preferredWorldCliffFacadeKitId(
    lowerWall,
    opts?.spanTiles ?? Math.max(upperOverlay.width, 3),
    wallHeight,
  );
  return {
    lowerWall,
    upperOverlay,
    wallHeight,
    lowerFacadeKitId,
    upperOverlayKitId: upperOverlay.overlayKitId,
    overlayWidth: upperOverlay.width,
    overlayHeight: upperOverlay.height,
    climbable: upperOverlay.climbable,
  };
};

/**
 * Plan a varied horizontal wall run that alternates calm plain wall stretches (60-70%)
 * with native H=2/H=3 drop-in feature bays and/or transparent upper-layer overlays so
 * long walls never look like monotonous repeated stamps.
 */
export const buildVariedWallRun = (
  wallQuery: string,
  spanTiles: number,
  opts?: {
    readonly world?: ExpandedTerrainWorldSlug;
    readonly heightTiles?: 2 | 3;
    readonly includeDoor?: boolean;
    readonly includeOverlays?: boolean;
    readonly overlayKinds?: readonly WallOverlayKind[];
    readonly seed?: number;
  },
): readonly VariedWallRunSlot[] => {
  const wall = resolveWorldCliffSet(wallQuery, opts?.world);
  if (!wall || spanTiles <= 0) return [];
  if (opts?.heightTiles === 3 && !wall.extensibleHeight) return [];
  const height: 2 | 3 = opts?.heightTiles ?? (wall.extensibleHeight ? 3 : 2);
  const nativeBays = wallBaysForWall(wall.slug).filter((b) => b.height === height);
  const doorBays = nativeBays.filter((b) => b.bayKind === "door");
  const accentBays = nativeBays.filter((b) => b.bayKind !== "plain" && b.bayKind !== "door");
  const candidateOverlays = (
    opts?.overlayKinds?.length
      ? WORLD_WALL_OVERLAY_SETS.filter((o) => opts.overlayKinds!.includes(o.overlayKind))
      : WORLD_WALL_OVERLAY_SETS
  ).filter((o) => o.height <= height);

  const slots: VariedWallRunSlot[] = [];
  const seed = Math.abs(Math.floor(opts?.seed ?? 7));
  const plainKitId = preferredWorldCliffFacadeKitId(wall, Math.min(spanTiles, 5), height);

  // Place a centered spacious entrance door if requested and span allows
  let doorStart = -1;
  let doorWidth = 0;
  if (opts?.includeDoor && spanTiles >= 6) {
    const pickedDoor = doorBays[seed % Math.max(doorBays.length, 1)];
    if (pickedDoor && pickedDoor.width <= spanTiles - 2) {
      doorWidth = pickedDoor.width;
      doorStart = Math.floor((spanTiles - doorWidth) / 2);
      slots.push({
        xOffset: doorStart,
        width: doorWidth,
        kind: "native-bay",
        kitId: pickedDoor.bayKitId,
        layer: "lower",
        slug: pickedDoor.slug,
        ko: pickedDoor.ko,
      });
    }
  }

  // Walk left-to-right leaving breathing room (>= 2 plain tiles between accents)
  let x = 0;
  let accentIdx = seed;
  while (x < spanTiles) {
    if (doorStart >= 0 && x >= doorStart && x < doorStart + doorWidth) {
      x = doorStart + doorWidth;
      continue;
    }
    const nextBlocked = doorStart >= 0 && x < doorStart ? doorStart : spanTiles;
    const avail = nextBlocked - x;
    const shouldPlaceAccent =
      x > 0 &&
      avail >= 3 &&
      (accentBays.length > 0 || (opts?.includeOverlays && candidateOverlays.length > 0));

    if (shouldPlaceAccent) {
      const useOverlay =
        Boolean(opts?.includeOverlays) &&
        candidateOverlays.length > 0 &&
        (accentBays.length === 0 || accentIdx % 2 === 1);
      if (useOverlay) {
        const ov = candidateOverlays[accentIdx % candidateOverlays.length]!;
        if (ov.width <= avail - 1) {
          slots.push({
            xOffset: x,
            width: ov.width,
            kind: "plain",
            kitId: plainKitId,
            layer: "lower",
            slug: wall.slug,
            ko: wall.ko,
          });
          slots.push({
            xOffset: x,
            width: ov.width,
            kind: "overlay",
            kitId: ov.overlayKitId,
            layer: "upper",
            slug: ov.slug,
            ko: ov.ko,
          });
          x += ov.width;
          accentIdx += 1;
          // Insert calm plain spacer after accent
          const spacer = Math.min(2, nextBlocked - x);
          if (spacer > 0) {
            slots.push({
              xOffset: x,
              width: spacer,
              kind: "plain",
              kitId: plainKitId,
              layer: "lower",
              slug: wall.slug,
              ko: wall.ko,
            });
            x += spacer;
          }
          continue;
        }
      } else if (accentBays.length > 0) {
        const bay = accentBays[accentIdx % accentBays.length]!;
        if (bay.width <= avail - 1) {
          slots.push({
            xOffset: x,
            width: bay.width,
            kind: "native-bay",
            kitId: bay.bayKitId,
            layer: "lower",
            slug: bay.slug,
            ko: bay.ko,
          });
          x += bay.width;
          accentIdx += 1;
          const spacer = Math.min(2, nextBlocked - x);
          if (spacer > 0) {
            slots.push({
              xOffset: x,
              width: spacer,
              kind: "plain",
              kitId: plainKitId,
              layer: "lower",
              slug: wall.slug,
              ko: wall.ko,
            });
            x += spacer;
          }
          continue;
        }
      }
    }

    const plainSpan = Math.min(2, avail);
    slots.push({
      xOffset: x,
      width: plainSpan,
      kind: "plain",
      kitId: plainKitId,
      layer: "lower",
      slug: wall.slug,
      ko: wall.ko,
    });
    x += plainSpan;
  }

  return slots.sort((a, b) => a.xOffset - b.xOffset || (a.layer === "lower" ? -1 : 1));
};

export const getCombinatorialWallStats = (): CombinatorialWallStats => {
  const h3WallCount = WORLD_CLIFF_SETS.filter((w) => w.extensibleHeight).length;
  const h2WallCount = WORLD_CLIFF_SETS.length - h3WallCount;
  const nativeH3BayCount = WORLD_WALL_BAY_SETS.filter((b) => b.height === 3).length;
  const nativeH2BayCount = WORLD_WALL_BAY_SETS.filter((b) => b.height === 2).length;
  const transparentOverlayCount = WORLD_WALL_OVERLAY_SETS.length;
  const h2CompatibleOverlays = WORLD_WALL_OVERLAY_SETS.filter((o) => o.height === 2).length;
  // Every H=3 wall accepts all 120 overlays; every H=2 wall accepts all H=2 overlays (or all 120 when composed at H=2/cropped)
  const liveCombinatorialPairs =
    h3WallCount * transparentOverlayCount + h2WallCount * h2CompatibleOverlays;
  return {
    wallCount: WORLD_CLIFF_SETS.length,
    h3WallCount,
    h2WallCount,
    nativeWallBayCount: WORLD_WALL_BAY_SETS.length,
    nativeH3BayCount,
    nativeH2BayCount,
    transparentOverlayCount,
    liveCombinatorialPairs,
    effectiveTotalWallDesigns: WORLD_WALL_BAY_SETS.length + liveCombinatorialPairs,
  };
};
