// project/modernCityTerrainPacks.ts
// `object-gen-v2 terrain` 확장팩 A–D(물/수계 10종 · 울타리/바리케이드 12종 · 3/4 절벽/옹벽/계단 8종 · 선로/배수로/배관 6종)
// 카탈로그 및 한국어·영어 자연어 키워드 해석기.

export const MODERN_WATER_AUTOTILE_SLUGS = [
  "canal-water",
  "clear-river",
  "ocean-surf",
  "swamp-murk",
  "toxic-sludge",
  "molten-lava",
  "frozen-lake",
  "flood-puddle",
  "sewer-runoff",
  "cyber-coolant",
] as const;

export type ModernWaterAutotileSlug = (typeof MODERN_WATER_AUTOTILE_SLUGS)[number];

export interface ModernWaterAutotileDef {
  readonly slug: ModernWaterAutotileSlug;
  readonly autotileId: string;
  readonly tileGroupId: string;
  readonly outerGroupId: `mc:at-water-outer-${ModernWaterAutotileSlug}`;
  readonly ko: string;
  readonly en: string;
  readonly passable: boolean;
  readonly aliases: readonly string[];
}

export const MODERN_WATER_AUTOTILES: readonly ModernWaterAutotileDef[] = [
  {
    slug: "canal-water",
    autotileId: "mc-at-water-canal",
    tileGroupId: "mc:at-water-canal",
    outerGroupId: "mc:at-water-outer-canal-water",
    ko: "도심 운하·하천 (콘크리트 제방)",
    en: "Urban Concrete Canal Water",
    passable: false,
    aliases: ["canal-water", "canal", "urban-river", "운하", "도심하천", "청계천", "수로", "콘크리트하천"],
  },
  {
    slug: "clear-river",
    autotileId: "mc-at-water-river",
    tileGroupId: "mc:at-water-river",
    outerGroupId: "mc:at-water-outer-clear-river",
    ko: "맑은 강·호수 (자연 풀둑)",
    en: "Clear Natural River & Lake",
    passable: false,
    aliases: ["clear-river", "river", "lake", "pond", "stream", "강", "호수", "연못", "시냇물", "자연하천"],
  },
  {
    slug: "ocean-surf",
    autotileId: "mc-at-water-ocean",
    tileGroupId: "mc:at-water-ocean",
    outerGroupId: "mc:at-water-outer-ocean-surf",
    ko: "바다·해변 파도 (모래 해안)",
    en: "Ocean Surf & Sandy Beach",
    passable: false,
    aliases: ["ocean-surf", "ocean", "sea", "beach", "coast", "바다", "해변", "해안", "파도", "바닷가"],
  },
  {
    slug: "swamp-murk",
    autotileId: "mc-at-water-swamp",
    tileGroupId: "mc:at-water-swamp",
    outerGroupId: "mc:at-water-outer-swamp-murk",
    ko: "어두운 늪지·습지",
    en: "Murky Swamp & Marsh",
    passable: false,
    aliases: ["swamp-murk", "swamp", "marsh", "bog", "wetland", "늪", "늪지", "습지", "탁한물"],
  },
  {
    slug: "toxic-sludge",
    autotileId: "mc-at-water-toxic",
    tileGroupId: "mc:at-water-toxic",
    outerGroupId: "mc:at-water-outer-toxic-sludge",
    ko: "방사능·독성 폐수 (아포칼립스·좀비)",
    en: "Toxic Radioactive Sludge",
    passable: false,
    aliases: ["toxic-sludge", "toxic", "acid", "sludge", "radioactive", "독늪", "폐수", "오염수", "방사능", "산성물"],
  },
  {
    slug: "molten-lava",
    autotileId: "mc-at-water-lava",
    tileGroupId: "mc:at-water-lava",
    outerGroupId: "mc:at-water-outer-molten-lava",
    ko: "화산 용암·마그마 (현무암 절벽)",
    en: "Molten Volcanic Lava",
    passable: false,
    aliases: ["molten-lava", "lava", "magma", "volcano", "용암", "마그마", "화산", "불바다"],
  },
  {
    slug: "frozen-lake",
    autotileId: "mc-at-water-frozen",
    tileGroupId: "mc:at-water-frozen",
    outerGroupId: "mc:at-water-outer-frozen-lake",
    ko: "얼어붙은 빙판 호수 (통행 가능)",
    en: "Frozen Ice Lake",
    passable: true,
    aliases: ["frozen-lake", "ice-lake", "frozen", "glacier", "얼음호수", "빙판", "언강", "겨울호수"],
  },
  {
    slug: "flood-puddle",
    autotileId: "mc-at-water-flood",
    tileGroupId: "mc:at-water-flood",
    outerGroupId: "mc:at-water-outer-flood-puddle",
    ko: "침수 도로·빗물 웅덩이 (통행 가능)",
    en: "Flooded Street Puddle",
    passable: true,
    aliases: ["flood-puddle", "flood", "puddle", "rainwater", "침수", "물웅덩이", "빗물", "홍수"],
  },
  {
    slug: "sewer-runoff",
    autotileId: "mc-at-water-sewer",
    tileGroupId: "mc:at-water-sewer",
    outerGroupId: "mc:at-water-outer-sewer-runoff",
    ko: "하수도·지하 수로",
    en: "Underground Sewer Runoff",
    passable: false,
    aliases: ["sewer-runoff", "sewer", "drainage", "하수도", "지하수로", "배수구", "하수"],
  },
  {
    slug: "cyber-coolant",
    autotileId: "mc-at-water-cyber",
    tileGroupId: "mc:at-water-cyber",
    outerGroupId: "mc:at-water-outer-cyber-coolant",
    ko: "SF·사이버 냉각수조",
    en: "Sci-Fi Cyber Coolant Basin",
    passable: false,
    aliases: ["cyber-coolant", "coolant", "cyber-water", "냉각수", "사이버수로", "원자로수조", "SF수조"],
  },
];

export const MODERN_FENCE_AUTOTILE_SLUGS = [
  "chainlink",
  "sandbag-barricade",
  "jersey-barrier",
  "iron-park-fence",
  "brick-wall",
  "hanok-wall",
  "castle-wall",
  "wood-ranch",
  "hedge-row",
  "bamboo-fence",
  "cyber-laser",
  "guardrail",
] as const;

export type ModernFenceAutotileSlug = (typeof MODERN_FENCE_AUTOTILE_SLUGS)[number];

export interface ModernFenceAutotileDef {
  readonly slug: ModernFenceAutotileSlug;
  readonly autotileId: string;
  readonly tileGroupId: string;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export const MODERN_FENCE_AUTOTILES: readonly ModernFenceAutotileDef[] = [
  { slug: "chainlink", autotileId: "mc-at-fence-chainlink", tileGroupId: "mc:at-fence-chainlink", ko: "체인링크 철조망 펜스", en: "Chainlink Wire Fence", aliases: ["chainlink", "wire-fence", "철조망", "체인링크", "철망", "보안펜스"] },
  { slug: "sandbag-barricade", autotileId: "mc-at-fence-sandbag", tileGroupId: "mc:at-fence-sandbag", ko: "군용 모래주머니·바리케이드", en: "Military Sandbag Barricade", aliases: ["sandbag-barricade", "sandbag", "barricade", "checkpoint", "바리케이드", "모래주머니", "봉쇄선", "검문소"] },
  { slug: "jersey-barrier", autotileId: "mc-at-fence-jersey", tileGroupId: "mc:at-fence-jersey", ko: "콘크리트 도로 방호벽", en: "Concrete Jersey Barrier", aliases: ["jersey-barrier", "jersey", "roadblock", "방호벽", "도로차단벽", "공사장벽", "콘크리트방호벽"] },
  { slug: "iron-park-fence", autotileId: "mc-at-fence-iron", tileGroupId: "mc:at-fence-iron", ko: "공원 철제 펜스", en: "Wrought-Iron Park Fence", aliases: ["iron-park-fence", "iron-fence", "park-fence", "철제펜스", "철제울타리", "공원펜스"] },
  { slug: "brick-wall", autotileId: "mc-at-fence-brick", tileGroupId: "mc:at-fence-brick", ko: "붉은 벽돌 담장", en: "Red Brick Courtyard Wall", aliases: ["brick-wall", "courtyard-wall", "벽돌담", "벽돌담장", "담장"] },
  { slug: "hanok-wall", autotileId: "mc-at-fence-hanok", tileGroupId: "mc:at-fence-hanok", ko: "한옥·기와 돌담", en: "Korean Hanok Tiled Stone Wall", aliases: ["hanok-wall", "joseon-wall", "한옥담", "기와담", "돌담", "궁궐담"] },
  { slug: "castle-wall", autotileId: "mc-at-fence-castle", tileGroupId: "mc:at-fence-castle", ko: "중세 석조 성벽", en: "Medieval Stone Castle Wall", aliases: ["castle-wall", "battlement", "fortress-wall", "성벽", "중세성벽", "석조성벽", "성곽"] },
  { slug: "wood-ranch", autotileId: "mc-at-fence-wood", tileGroupId: "mc:at-fence-wood", ko: "목재 농장 울타리", en: "Wooden Ranch Rail Fence", aliases: ["wood-ranch", "wood-fence", "ranch-fence", "나무울타리", "목재울타리", "농장울타리", "목책"] },
  { slug: "hedge-row", autotileId: "mc-at-fence-hedge", tileGroupId: "mc:at-fence-hedge", ko: "생울타리·정원 관목", en: "Trimmed Garden Hedge Row", aliases: ["hedge-row", "hedge", "bush-fence", "생울타리", "정원관목", "관목줄"] },
  { slug: "bamboo-fence", autotileId: "mc-at-fence-bamboo", tileGroupId: "mc:at-fence-bamboo", ko: "대나무 울타리", en: "East Asian Bamboo Fence", aliases: ["bamboo-fence", "oriental-fence", "대나무울타리", "대나무담", "죽책"] },
  { slug: "cyber-laser", autotileId: "mc-at-fence-cyber", tileGroupId: "mc:at-fence-cyber", ko: "SF·사이버 에너지 방벽", en: "Sci-Fi Energy Laser Barrier", aliases: ["cyber-laser", "laser-fence", "energy-barrier", "레이저방벽", "에너지방벽", "사이버방벽"] },
  { slug: "guardrail", autotileId: "mc-at-fence-guardrail", tileGroupId: "mc:at-fence-guardrail", ko: "도로·다리 안전 가드레일", en: "Steel Highway Guardrail", aliases: ["guardrail", "highway-rail", "가드레일", "안전난간", "도로난간", "방호난간"] },
];

export const MODERN_CLIFF_SET_SLUGS = [
  "urban-retaining",
  "overpass-embankment",
  "grass-cliff",
  "badlands-mesa",
  "snow-cliff",
  "volcanic-cliff",
  "castle-rampart",
  "seawall-quay",
] as const;

export type ModernCliffSetSlug = (typeof MODERN_CLIFF_SET_SLUGS)[number];

export interface ModernCliffSetDef {
  readonly slug: ModernCliffSetSlug;
  readonly cliffGroupId: string;
  readonly variantGroupId: `${string}-variants`;
  readonly stairGroupId: string;
  readonly facadeKitId: `mc-cliff-${ModernCliffSetSlug}-facade`;
  readonly wideFacadeKitId: `mc-cliff-${ModernCliffSetSlug}-facade-wide`;
  readonly stairKitId: `mc-stair-${ModernCliffSetSlug}-section`;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export const MODERN_CLIFF_SETS: readonly ModernCliffSetDef[] = [
  { slug: "urban-retaining", cliffGroupId: "mc:cliff-urban-retaining", variantGroupId: "mc:cliff-urban-retaining-variants", stairGroupId: "mc:stair-urban-retaining", facadeKitId: "mc-cliff-urban-retaining-facade", wideFacadeKitId: "mc-cliff-urban-retaining-facade-wide", stairKitId: "mc-stair-urban-retaining-section", ko: "도심 콘크리트 옹벽·계단", en: "Urban Concrete Retaining Wall & Stairs", aliases: ["urban-retaining", "retaining-wall", "terrace", "옹벽", "도심옹벽", "콘크리트옹벽", "단차"] },
  { slug: "overpass-embankment", cliffGroupId: "mc:cliff-overpass", variantGroupId: "mc:cliff-overpass-variants", stairGroupId: "mc:stair-overpass", facadeKitId: "mc-cliff-overpass-embankment-facade", wideFacadeKitId: "mc-cliff-overpass-embankment-facade-wide", stairKitId: "mc-stair-overpass-embankment-section", ko: "지하철·고가 철근 제방·계단", en: "Overpass & Rail Embankment", aliases: ["overpass-embankment", "overpass", "embankment", "제방", "고가제방", "고가도로", "철도제방"] },
  { slug: "grass-cliff", cliffGroupId: "mc:cliff-grass", variantGroupId: "mc:cliff-grass-variants", stairGroupId: "mc:stair-grass", facadeKitId: "mc-cliff-grass-cliff-facade", wideFacadeKitId: "mc-cliff-grass-cliff-facade-wide", stairKitId: "mc-stair-grass-cliff-section", ko: "자연 초원 바위절벽·돌계단", en: "Natural Grass & Rock Cliff", aliases: ["grass-cliff", "cliff", "hill", "plateau", "절벽", "바위절벽", "언덕", "고지대"] },
  { slug: "badlands-mesa", cliffGroupId: "mc:cliff-badlands", variantGroupId: "mc:cliff-badlands-variants", stairGroupId: "mc:stair-badlands", facadeKitId: "mc-cliff-badlands-mesa-facade", wideFacadeKitId: "mc-cliff-badlands-mesa-facade-wide", stairKitId: "mc-stair-badlands-mesa-section", ko: "배드랜드 적토 협곡·경사로", en: "Badlands Red Canyon Mesa", aliases: ["badlands-mesa", "canyon", "mesa", "badlands-cliff", "협곡", "배드랜드절벽", "메사", "적토절벽"] },
  { slug: "snow-cliff", cliffGroupId: "mc:cliff-snow", variantGroupId: "mc:cliff-snow-variants", stairGroupId: "mc:stair-snow", facadeKitId: "mc-cliff-snow-cliff-facade", wideFacadeKitId: "mc-cliff-snow-cliff-facade-wide", stairKitId: "mc-stair-snow-cliff-section", ko: "설원 빙벽·눈계단", en: "Snowy Alpine Cliff & Ice Wall", aliases: ["snow-cliff", "ice-wall", "빙벽", "눈절벽", "설원절벽", "겨울단차"] },
  { slug: "volcanic-cliff", cliffGroupId: "mc:cliff-volcanic", variantGroupId: "mc:cliff-volcanic-variants", stairGroupId: "mc:stair-volcanic", facadeKitId: "mc-cliff-volcanic-cliff-facade", wideFacadeKitId: "mc-cliff-volcanic-cliff-facade-wide", stairKitId: "mc-stair-volcanic-cliff-section", ko: "화산 현무암 단애·계단", en: "Volcanic Basalt Cliff", aliases: ["volcanic-cliff", "basalt-cliff", "화산절벽", "현무암단애", "마왕성절벽"] },
  { slug: "castle-rampart", cliffGroupId: "mc:cliff-castle", variantGroupId: "mc:cliff-castle-variants", stairGroupId: "mc:stair-castle", facadeKitId: "mc-cliff-castle-rampart-facade", wideFacadeKitId: "mc-cliff-castle-rampart-facade-wide", stairKitId: "mc-stair-castle-rampart-section", ko: "중세 석축 성벽 단차·계단", en: "Medieval Stone Rampart & Stairs", aliases: ["castle-rampart", "rampart", "bastion", "석축", "성채단차", "중세석축", "성벽계단"] },
  { slug: "seawall-quay", cliffGroupId: "mc:cliff-seawall", variantGroupId: "mc:cliff-seawall-variants", stairGroupId: "mc:stair-seawall", facadeKitId: "mc-cliff-seawall-quay-facade", wideFacadeKitId: "mc-cliff-seawall-quay-facade-wide", stairKitId: "mc-stair-seawall-quay-section", ko: "해안·항구 콘크리트 방파제", en: "Harbor Concrete Seawall & Quay", aliases: ["seawall-quay", "seawall", "quay", "pier-wall", "방파제", "항구옹벽", "부두단차", "선착장계단"] },
];

export const MODERN_TRACK_AUTOTILE_SLUGS = [
  "rail-modern",
  "rail-rusted",
  "rail-mine",
  "drain-grate",
  "cyber-conduit",
  "wood-flume",
] as const;

export type ModernTrackAutotileSlug = (typeof MODERN_TRACK_AUTOTILE_SLUGS)[number];

export interface ModernTrackAutotileDef {
  readonly slug: ModernTrackAutotileSlug;
  readonly autotileId: string;
  readonly tileGroupId: string;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export const MODERN_TRACK_AUTOTILES: readonly ModernTrackAutotileDef[] = [
  { slug: "rail-modern", autotileId: "mc-at-track-rail-modern", tileGroupId: "mc:at-track-rail-modern", ko: "현대 기차·트램 선로", en: "Modern Railway & Tram Track", aliases: ["rail-modern", "railway", "rail", "tram-track", "선로", "철로", "기차길", "트램선로"] },
  { slug: "rail-rusted", autotileId: "mc-at-track-rail-rusted", tileGroupId: "mc:at-track-rail-rusted", ko: "녹슨 폐선로", en: "Rusted Abandoned Railway", aliases: ["rail-rusted", "rusted-rail", "abandoned-track", "폐선로", "녹슨선로", "폐철로"] },
  { slug: "rail-mine", autotileId: "mc-at-track-rail-mine", tileGroupId: "mc:at-track-rail-mine", ko: "광산 탄차 레일", en: "Minecart Timber Rail", aliases: ["rail-mine", "mine-rail", "minecart-track", "광산레일", "탄차레일", "탄차길"] },
  { slug: "drain-grate", autotileId: "mc-at-track-drain", tileGroupId: "mc:at-track-drain", ko: "도시 우수 배수로 그레이팅", en: "Urban Storm Drain Grating", aliases: ["drain-grate", "storm-drain", "배수로", "그레이팅", "빗물받이"] },
  { slug: "cyber-conduit", autotileId: "mc-at-track-conduit", tileGroupId: "mc:at-track-conduit", ko: "SF·사이버 바닥 배관·케이블", en: "Sci-Fi Floor Conduit & Power Cable", aliases: ["cyber-conduit", "conduit", "power-cable", "tech-pipe", "바닥배관", "전력케이블", "사이버배관"] },
  { slug: "wood-flume", autotileId: "mc-at-track-flume", tileGroupId: "mc:at-track-flume", ko: "농촌 목재 관개 수로", en: "Rural Wooden Irrigation Flume", aliases: ["wood-flume", "irrigation", "관개수로", "목재수로", "농수로", "물도랑"] },
];

function resolveByAlias<T extends { readonly slug: string; readonly aliases: readonly string[]; readonly ko: string; readonly en: string }>(
  items: readonly T[],
  query: string | undefined,
): T | null {
  if (!query) return null;
  const rawLower = query.trim().toLowerCase();
  const norm = rawLower.replace(/[\s_]+/g, "-");
  if (!norm) return null;

  // Pass 1: exact match against slug, normalized/raw ko/en labels, or aliases
  for (const item of items) {
    if (
      item.slug === norm ||
      item.ko.toLowerCase() === rawLower ||
      item.en.toLowerCase() === rawLower ||
      item.ko.toLowerCase().replace(/[\s_]+/g, "-") === norm ||
      item.en.toLowerCase().replace(/[\s_]+/g, "-") === norm
    ) {
      return item;
    }
    for (const a of item.aliases) {
      if (a.toLowerCase() === rawLower || a.toLowerCase().replace(/[\s_]+/g, "-") === norm) {
        return item;
      }
    }
  }

  // Pass 2: most specific (longest) substring match across aliases and labels
  let best: { item: T; score: number } | null = null;
  for (const item of items) {
    const candidates = [item.slug, item.ko.toLowerCase(), item.en.toLowerCase(), ...item.aliases.map((a) => a.toLowerCase())];
    for (const cand of candidates) {
      if (!cand) continue;
      if (rawLower.includes(cand) || cand.includes(rawLower)) {
        const score = rawLower.includes(cand) ? cand.length : rawLower.length;
        if (!best || score > best.score) {
          best = { item, score };
        }
      }
    }
  }
  return best?.item ?? null;
}

export const MODERN_BIOME_AUTOTILE_SLUGS = [
  "autumn-leaves",
  "forest-moss",
  "farmland-soil",
  "beach-sand",
  "volcanic-crater",
  "snow-turf",
  "wood-parquet",
  "tatami-mat",
  "marble-floor",
  "checker-tile",
  "red-carpet",
  "factory-concrete",
] as const;

export type ModernBiomeAutotileSlug = (typeof MODERN_BIOME_AUTOTILE_SLUGS)[number];

export interface ModernBiomeAutotileDef {
  readonly slug: ModernBiomeAutotileSlug;
  readonly autotileId: `mc-at-biome-${ModernBiomeAutotileSlug}`;
  readonly tileGroupId: `mc:at-biome-${ModernBiomeAutotileSlug}`;
  readonly outerGroupId: `mc:at-biome-outer-${ModernBiomeAutotileSlug}`;
  readonly category: "outdoor" | "indoor";
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export const MODERN_BIOME_AUTOTILES: readonly ModernBiomeAutotileDef[] = [
  { slug: "autumn-leaves", autotileId: "mc-at-biome-autumn-leaves", tileGroupId: "mc:at-biome-autumn-leaves", outerGroupId: "mc:at-biome-outer-autumn-leaves", category: "outdoor", ko: "단풍 낙엽 숲 바닥", en: "Autumn Fallen Leaves Floor", aliases: ["autumn-leaves", "autumn", "fall-leaves", "단풍", "낙엽", "가을숲", "가을바닥"] },
  { slug: "forest-moss", autotileId: "mc-at-biome-forest-moss", tileGroupId: "mc:at-biome-forest-moss", outerGroupId: "mc:at-biome-outer-forest-moss", category: "outdoor", ko: "깊은 숲 이끼 바닥", en: "Deep Forest Moss Carpet", aliases: ["forest-moss", "moss", "woodland", "이끼", "숲이끼", "깊은숲", "이끼바닥"] },
  { slug: "farmland-soil", autotileId: "mc-at-biome-farmland-soil", tileGroupId: "mc:at-biome-farmland-soil", outerGroupId: "mc:at-biome-outer-farmland-soil", category: "outdoor", ko: "경작지 밭고랑 흙", en: "Plowed Farmland Soil Furrows", aliases: ["farmland-soil", "farmland", "plowed-soil", "crop-field", "밭", "밭고랑", "경작지", "농장흙"] },
  { slug: "beach-sand", autotileId: "mc-at-biome-beach-sand", tileGroupId: "mc:at-biome-beach-sand", outerGroupId: "mc:at-biome-outer-beach-sand", category: "outdoor", ko: "해변 백사장 모래", en: "Warm Coastal Beach Sand", aliases: ["beach-sand", "coastal-sand", "백사장", "해변모래", "모래사장", "해안모래"] },
  { slug: "volcanic-crater", autotileId: "mc-at-biome-volcanic-crater", tileGroupId: "mc:at-biome-volcanic-crater", outerGroupId: "mc:at-biome-outer-volcanic-crater", category: "outdoor", ko: "화산 분화구 현무암 바닥", en: "Volcanic Basalt Crater Floor", aliases: ["volcanic-crater", "basalt-floor", "분화구", "화산바닥", "현무암바닥", "화산지대"] },
  { slug: "snow-turf", autotileId: "mc-at-biome-snow-turf", tileGroupId: "mc:at-biome-snow-turf", outerGroupId: "mc:at-biome-outer-snow-turf", category: "outdoor", ko: "겨울 설원 눈밭", en: "Winter Snowdrift Turf", aliases: ["snow-turf", "snowfield", "winter-ground", "설원", "눈밭", "눈바닥", "겨울들판"] },
  { slug: "wood-parquet", autotileId: "mc-at-biome-wood-parquet", tileGroupId: "mc:at-biome-wood-parquet", outerGroupId: "mc:at-biome-outer-wood-parquet", category: "indoor", ko: "실내 원목 마루 바닥", en: "Indoor Oak Wood Parquet", aliases: ["wood-parquet", "hardwood", "wood-floor", "원목마루", "나무마루", "나무바닥", "마루바닥"] },
  { slug: "tatami-mat", autotileId: "mc-at-biome-tatami-mat", tileGroupId: "mc:at-biome-tatami-mat", outerGroupId: "mc:at-biome-outer-tatami-mat", category: "indoor", ko: "실내 다다미 방 바닥", en: "Japanese Tatami Mat Floor", aliases: ["tatami-mat", "tatami", "다다미", "다다미방", "화실바닥", "도장바닥"] },
  { slug: "marble-floor", autotileId: "mc-at-biome-marble-floor", tileGroupId: "mc:at-biome-marble-floor", outerGroupId: "mc:at-biome-outer-marble-floor", category: "indoor", ko: "실내 대리석 로비 바닥", en: "Polished Marble Lobby Floor", aliases: ["marble-floor", "marble", "lobby-floor", "대리석", "대리석바닥", "로비바닥", "호텔로비"] },
  { slug: "checker-tile", autotileId: "mc-at-biome-checker-tile", tileGroupId: "mc:at-biome-checker-tile", outerGroupId: "mc:at-biome-outer-checker-tile", category: "indoor", ko: "실내 클래식 체크 타일 바닥", en: "Classic Muted Checker Tile Floor", aliases: ["checker-tile", "checkerboard", "diner-floor", "체크타일", "체크바닥", "카페바닥", "식당바닥"] },
  { slug: "red-carpet", autotileId: "mc-at-biome-red-carpet", tileGroupId: "mc:at-biome-red-carpet", outerGroupId: "mc:at-biome-outer-red-carpet", category: "indoor", ko: "실내 호텔·궁전 레드카펫", en: "Plush Crimson Carpet Floor", aliases: ["red-carpet", "crimson-carpet", "carpet", "레드카펫", "카펫", "융단", "붉은카펫"] },
  { slug: "factory-concrete", autotileId: "mc-at-biome-factory-concrete", tileGroupId: "mc:at-biome-factory-concrete", outerGroupId: "mc:at-biome-outer-factory-concrete", category: "indoor", ko: "실내 공장·창고 콘크리트 바닥", en: "Industrial Factory Concrete Floor", aliases: ["factory-concrete", "warehouse-floor", "industrial-floor", "공장바닥", "창고바닥", "지하주차장", "에폭시바닥"] },
];

export type ModernConditionPropTheme = "apocalypse" | "badlands" | "snow" | "wet-neon" | "medieval";

export interface ModernConditionPropDef {
  readonly slug: string;
  readonly kitId: `mc-prop-cond-${string}`;
  readonly theme: ModernConditionPropTheme;
  readonly w: number;
  readonly h: number;
  readonly solidRows: number;
  readonly placement: "road" | "sidewalk" | "park";
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export const MODERN_CONDITION_PROPS: readonly ModernConditionPropDef[] = [
  // Apocalypse / Zombieland (12)
  { slug: "wreck-sedan-ew", kitId: "mc-prop-cond-wreck-sedan-ew", theme: "apocalypse", w: 4, h: 2, solidRows: 2, placement: "road", ko: "불탄 폐차 세단 (가로 4×2)", en: "Burned Wrecked Sedan (EW)", aliases: ["wreck-sedan-ew", "폐차", "불탄차", "wreck"] },
  { slug: "wreck-sedan-ns", kitId: "mc-prop-cond-wreck-sedan-ns", theme: "apocalypse", w: 2, h: 3, solidRows: 2, placement: "road", ko: "방치된 폐차 세단 (세로 2×3)", en: "Abandoned Wrecked Sedan (NS)", aliases: ["wreck-sedan-ns", "세로폐차", "방치차량"] },
  { slug: "sandbag-checkpoint", kitId: "mc-prop-cond-sandbag-checkpoint", theme: "apocalypse", w: 3, h: 2, solidRows: 1, placement: "road", ko: "군용 모래주머니 검문소 (3×2)", en: "Military Sandbag Checkpoint", aliases: ["sandbag-checkpoint", "검문소", "군용검문소", "checkpoint"] },
  { slug: "quarantine-tent", kitId: "mc-prop-cond-quarantine-tent", theme: "apocalypse", w: 3, h: 3, solidRows: 2, placement: "park", ko: "격리·구호 야전 텐트 (3×3)", en: "Quarantine Relief Tent", aliases: ["quarantine-tent", "격리텐트", "구호텐트", "tent"] },
  { slug: "burn-barrel", kitId: "mc-prop-cond-burn-barrel", theme: "apocalypse", w: 1, h: 2, solidRows: 1, placement: "sidewalk", ko: "타오르는 드럼통 화로 (1×2)", en: "Burning Oil Drum Barrel", aliases: ["burn-barrel", "드럼통화로", "불타는드럼통"] },
  { slug: "rubble-pile-sm", kitId: "mc-prop-cond-rubble-pile-sm", theme: "apocalypse", w: 2, h: 1, solidRows: 1, placement: "sidewalk", ko: "무너진 콘크리트 잔해 소형 (2×1)", en: "Small Concrete Rubble Pile", aliases: ["rubble-pile-sm", "콘크리트잔해", "잔해소형"] },
  { slug: "rubble-pile-lg", kitId: "mc-prop-cond-rubble-pile-lg", theme: "apocalypse", w: 2, h: 2, solidRows: 1, placement: "park", ko: "붕괴된 벽돌·콘크리트 더미 (2×2)", en: "Large Collapsed Rubble Mound", aliases: ["rubble-pile-lg", "잔해더미", "폐허더미"] },
  { slug: "toppled-barrier", kitId: "mc-prop-cond-toppled-barrier", theme: "apocalypse", w: 2, h: 1, solidRows: 1, placement: "road", ko: "쓰러진 콘크리트 방호벽 (2×1)", en: "Toppled Jersey Roadblock", aliases: ["toppled-barrier", "쓰러진방호벽", "도로방호벽"] },
  { slug: "biohazard-sign", kitId: "mc-prop-cond-biohazard-sign", theme: "apocalypse", w: 1, h: 2, solidRows: 1, placement: "sidewalk", ko: "감염 통제 경고 표지판 (1×2)", en: "Quarantine Biohazard Sign", aliases: ["biohazard-sign", "감염경고판", "통제표지판", "biohazard"] },
  { slug: "supply-crates", kitId: "mc-prop-cond-supply-crates", theme: "apocalypse", w: 2, h: 2, solidRows: 1, placement: "park", ko: "군용 보급 상자 더미 (2×2)", en: "Military Supply Crates", aliases: ["supply-crates", "군용보급상자", "보급품"] },
  { slug: "bent-streetlamp", kitId: "mc-prop-cond-bent-streetlamp", theme: "apocalypse", w: 1, h: 3, solidRows: 1, placement: "sidewalk", ko: "휘어진 파손 가로등 (1×3)", en: "Bent Broken Streetlamp", aliases: ["bent-streetlamp", "파손가로등", "휘어진가로등"] },
  { slug: "rebar-debris", kitId: "mc-prop-cond-rebar-debris", theme: "apocalypse", w: 2, h: 1, solidRows: 1, placement: "sidewalk", ko: "휘어진 철근·아스팔트 파편 (2×1)", en: "Twisted Rebar & Asphalt Debris", aliases: ["rebar-debris", "철근파편", "아스팔트파편"] },

  // Badlands (8)
  { slug: "rusted-container", kitId: "mc-prop-cond-rusted-container", theme: "badlands", w: 4, h: 2, solidRows: 2, placement: "park", ko: "녹슨 화물 컨테이너 (4×2)", en: "Rusted Shipping Container", aliases: ["rusted-container", "녹슨컨테이너", "화물컨테이너"] },
  { slug: "scrap-signpost", kitId: "mc-prop-cond-scrap-signpost", theme: "badlands", w: 1, h: 3, solidRows: 1, placement: "sidewalk", ko: "황무지 고철 이정표 (1×3)", en: "Wasteland Scrap Signpost", aliases: ["scrap-signpost", "고철이정표", "황무지이정표"] },
  { slug: "saguaro-cactus", kitId: "mc-prop-cond-saguaro-cactus", theme: "badlands", w: 1, h: 2, solidRows: 1, placement: "park", ko: "사막 대형 선인장 (1×2)", en: "Desert Saguaro Cactus", aliases: ["saguaro-cactus", "선인장", "사막선인장", "cactus"] },
  { slug: "desert-rocks", kitId: "mc-prop-cond-desert-rocks", theme: "badlands", w: 2, h: 1, solidRows: 1, placement: "sidewalk", ko: "황무지 적토 바위 무더기 (2×1)", en: "Badlands Red Sandstone Rocks", aliases: ["desert-rocks", "사막바위", "적토바위"] },
  { slug: "rusty-water-tank", kitId: "mc-prop-cond-rusty-water-tank", theme: "badlands", w: 2, h: 3, solidRows: 1, placement: "park", ko: "녹슨 철제 물탱크 타워 (2×3)", en: "Rusty Sheet-Metal Water Tank", aliases: ["rusty-water-tank", "물탱크", "급수탑"] },
  { slug: "tire-stack", kitId: "mc-prop-cond-tire-stack", theme: "badlands", w: 2, h: 2, solidRows: 1, placement: "sidewalk", ko: "폐타이어·고철 더미 (2×2)", en: "Wasteland Tire Stack", aliases: ["tire-stack", "폐타이어", "타이어더미"] },
  { slug: "scrap-leanto", kitId: "mc-prop-cond-scrap-leanto", theme: "badlands", w: 3, h: 2, solidRows: 1, placement: "park", ko: "양철 그늘막 간이 천막 (3×2)", en: "Corrugated Scrap Lean-To", aliases: ["scrap-leanto", "양철천막", "간이그늘막"] },
  { slug: "oil-drums", kitId: "mc-prop-cond-oil-drums", theme: "badlands", w: 2, h: 1, solidRows: 1, placement: "sidewalk", ko: "녹슨 연료 드럼통 한 쌍 (2×1)", en: "Rusted Fuel Oil Drums", aliases: ["oil-drums", "연료드럼통", "녹슨드럼통"] },

  // Snow (6)
  { slug: "snowbank-sm", kitId: "mc-prop-cond-snowbank-sm", theme: "snow", w: 2, h: 1, solidRows: 1, placement: "sidewalk", ko: "길가 제설 눈더미 소형 (2×1)", en: "Roadside Plowed Snowbank (S)", aliases: ["snowbank-sm", "눈더미", "제설눈더미"] },
  { slug: "snowbank-lg", kitId: "mc-prop-cond-snowbank-lg", theme: "snow", w: 3, h: 1, solidRows: 1, placement: "park", ko: "보도 대형 눈더미 (3×1)", en: "Wide Sidewalk Snowbank (L)", aliases: ["snowbank-lg", "대형눈더미", "눈언덕"] },
  { slug: "snowman", kitId: "mc-prop-cond-snowman", theme: "snow", w: 1, h: 2, solidRows: 1, placement: "sidewalk", ko: "빨간 목도리 눈사람 (1×2)", en: "Cozy Winter Snowman", aliases: ["snowman", "눈사람"] },
  { slug: "frosted-pine", kitId: "mc-prop-cond-frosted-pine", theme: "snow", w: 2, h: 3, solidRows: 1, placement: "park", ko: "눈 쌓인 겨울 소나무 (2×3)", en: "Snow-Laden Frosted Pine", aliases: ["frosted-pine", "눈소나무", "겨울나무"] },
  { slug: "salt-grit-bin", kitId: "mc-prop-cond-salt-grit-bin", theme: "snow", w: 2, h: 1, solidRows: 1, placement: "sidewalk", ko: "노란 제설함·모래함 (2×1)", en: "Winter Road-Salt Grit Bin", aliases: ["salt-grit-bin", "제설함", "염화칼슘함"] },
  { slug: "icicle-lamp", kitId: "mc-prop-cond-icicle-lamp", theme: "snow", w: 1, h: 3, solidRows: 1, placement: "sidewalk", ko: "고드름 달린 겨울 가로등 (1×3)", en: "Frosted Icicle Streetlamp", aliases: ["icicle-lamp", "겨울가로등", "고드름가로등"] },

  // Wet-Neon (6)
  { slug: "neon-sign-cyan", kitId: "mc-prop-cond-neon-sign-cyan", theme: "wet-neon", w: 1, h: 3, solidRows: 1, placement: "sidewalk", ko: "시안 네온 세로 간판 (1×3)", en: "Vertical Cyan Neon Sign", aliases: ["neon-sign-cyan", "시안네온간판", "네온간판"] },
  { slug: "neon-sign-magenta", kitId: "mc-prop-cond-neon-sign-magenta", theme: "wet-neon", w: 1, h: 3, solidRows: 1, placement: "sidewalk", ko: "레드·마젠타 네온 간판 (1×3)", en: "Vertical Crimson Neon Sign", aliases: ["neon-sign-magenta", "마젠타네온간판", "붉은네온"] },
  { slug: "neon-sign-amber", kitId: "mc-prop-cond-neon-sign-amber", theme: "wet-neon", w: 1, h: 3, solidRows: 1, placement: "sidewalk", ko: "앰버 이자카야 네온 간판 (1×3)", en: "Vertical Amber Neon Sign", aliases: ["neon-sign-amber", "앰버네온간판", "이자카야네온"] },
  { slug: "steam-vent", kitId: "mc-prop-cond-steam-vent", theme: "wet-neon", w: 1, h: 1, solidRows: 0, placement: "sidewalk", ko: "증기 뿜는 지하철 환풍구 (1×1)", en: "Steaming Subway Sidewalk Vent", aliases: ["steam-vent", "증기환풍구", "지하철환풍구"] },
  { slug: "neon-vending", kitId: "mc-prop-cond-neon-vending", theme: "wet-neon", w: 2, h: 2, solidRows: 1, placement: "sidewalk", ko: "야간 발광 자판기 키오스크 (2×2)", en: "Glowing Night Vending Kiosk", aliases: ["neon-vending", "네온자판기", "야간자판기"] },
  { slug: "neon-lantern-stand", kitId: "mc-prop-cond-neon-lantern-stand", theme: "wet-neon", w: 2, h: 2, solidRows: 1, placement: "park", ko: "야간 네온 라멘 포장마차 (2×2)", en: "Neon Ramen Lantern Stall", aliases: ["neon-lantern-stand", "라멘포장마차", "네온포장마차"] },

  // Medieval / Ancient (8)
  { slug: "merchant-cart", kitId: "mc-prop-cond-merchant-cart", theme: "medieval", w: 3, h: 2, solidRows: 1, placement: "road", ko: "중세 목재 상인 수레 (3×2)", en: "Medieval Wooden Merchant Cart", aliases: ["merchant-cart", "상인수레", "목재마차", "cart"] },
  { slug: "stone-well", kitId: "mc-prop-cond-stone-well", theme: "medieval", w: 2, h: 2, solidRows: 1, placement: "park", ko: "이끼 낀 마을 석조 우물 (2×2)", en: "Mossy Stone Town Well", aliases: ["stone-well", "석조우물", "마을우물", "well"] },
  { slug: "iron-brazier", kitId: "mc-prop-cond-iron-brazier", theme: "medieval", w: 1, h: 2, solidRows: 1, placement: "sidewalk", ko: "중세 철제 횃불 화로 (1×2)", en: "Wrought-Iron Fire Brazier", aliases: ["iron-brazier", "철제화로", "횃불화로", "brazier"] },
  { slug: "barrel-crate-set", kitId: "mc-prop-cond-barrel-crate-set", theme: "medieval", w: 2, h: 2, solidRows: 1, placement: "sidewalk", ko: "오크통·나무상자 묶음 (2×2)", en: "Oak Barrels & Crates Cluster", aliases: ["barrel-crate-set", "오크통묶음", "나무상자묶음"] },
  { slug: "market-stall", kitId: "mc-prop-cond-market-stall", theme: "medieval", w: 3, h: 2, solidRows: 1, placement: "park", ko: "중세 줄무늬 천막 노점 (3×2)", en: "Striped Canvas Market Stall", aliases: ["market-stall", "시장노점", "천막노점"] },
  { slug: "mossy-obelisk", kitId: "mc-prop-cond-mossy-obelisk", theme: "medieval", w: 1, h: 3, solidRows: 1, placement: "park", ko: "고대 이끼 룬 오벨리스크 (1×3)", en: "Mossy Ancient Rune Obelisk", aliases: ["mossy-obelisk", "룬오벨리스크", "유적비석", "obelisk"] },
  { slug: "ruined-pillar", kitId: "mc-prop-cond-ruined-pillar", theme: "medieval", w: 1, h: 2, solidRows: 1, placement: "sidewalk", ko: "부러진 고대 석조 기둥 (1×2)", en: "Broken Ancient Stone Pillar", aliases: ["ruined-pillar", "폐허기둥", "부러진석주"] },
  { slug: "wood-signpost", kitId: "mc-prop-cond-wood-signpost", theme: "medieval", w: 1, h: 2, solidRows: 1, placement: "sidewalk", ko: "중세 목재 갈림길 이정표 (1×2)", en: "Carved Wooden Crossroads Sign", aliases: ["wood-signpost", "목재이정표", "갈림길이정표"] },
];

export const resolveModernBiomeAutotile = (query: string | undefined): ModernBiomeAutotileDef | null =>
  resolveByAlias(MODERN_BIOME_AUTOTILES, query);

export const resolveModernConditionProp = (query: string | undefined): ModernConditionPropDef | null =>
  resolveByAlias(MODERN_CONDITION_PROPS, query);

/** Map a road condition slug to its matching Pack F condition streetscape prop pool. */
export function conditionPropsForRoadSlug(slug: string): readonly ModernConditionPropDef[] {
  if (slug === "apocalypse" || slug === "zombieland") {
    return MODERN_CONDITION_PROPS.filter((p) => p.theme === "apocalypse");
  }
  if (slug === "damaged") {
    return MODERN_CONDITION_PROPS.filter((p) =>
      p.slug === "toppled-barrier" || p.slug === "rubble-pile-sm" || p.slug === "rebar-debris",
    );
  }
  if (slug === "badlands" || slug === "desert-sand") {
    return MODERN_CONDITION_PROPS.filter((p) => p.theme === "badlands");
  }
  if (slug === "snow") {
    return MODERN_CONDITION_PROPS.filter((p) => p.theme === "snow");
  }
  if (slug === "wet-neon" || slug === "cyber-metal") {
    return MODERN_CONDITION_PROPS.filter((p) => p.theme === "wet-neon");
  }
  if (slug === "medieval-cobble" || slug === "medieval-dirt" || slug === "ancient-ruin" || slug === "east-asian") {
    return MODERN_CONDITION_PROPS.filter((p) => p.theme === "medieval");
  }
  return [];
}

export const resolveModernWaterAutotile = (query: string | undefined): ModernWaterAutotileDef | null =>
  resolveByAlias(MODERN_WATER_AUTOTILES, query);

export const resolveModernFenceAutotile = (query: string | undefined): ModernFenceAutotileDef | null =>
  resolveByAlias(MODERN_FENCE_AUTOTILES, query);

export const resolveModernCliffSet = (query: string | undefined): ModernCliffSetDef | null =>
  resolveByAlias(MODERN_CLIFF_SETS, query);

/** Prefer the 5×2 non-repeating 48×32 cliff facade kit when width >= 5 (default), or fall back to 3×2 compact facade. */
export const preferredModernCliffFacadeKitId = (
  def: ModernCliffSetDef,
  spanTiles = 5,
): ModernCliffSetDef["wideFacadeKitId"] | ModernCliffSetDef["facadeKitId"] =>
  spanTiles >= 5 ? def.wideFacadeKitId : def.facadeKitId;

export const resolveModernTrackAutotile = (query: string | undefined): ModernTrackAutotileDef | null =>
  resolveByAlias(MODERN_TRACK_AUTOTILES, query);
