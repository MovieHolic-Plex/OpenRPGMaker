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
  readonly stairGroupId: string;
  readonly facadeKitId: `mc-cliff-${ModernCliffSetSlug}-facade`;
  readonly stairKitId: `mc-stair-${ModernCliffSetSlug}-section`;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

export const MODERN_CLIFF_SETS: readonly ModernCliffSetDef[] = [
  { slug: "urban-retaining", cliffGroupId: "mc:cliff-urban-retaining", stairGroupId: "mc:stair-urban-retaining", facadeKitId: "mc-cliff-urban-retaining-facade", stairKitId: "mc-stair-urban-retaining-section", ko: "도심 콘크리트 옹벽·계단", en: "Urban Concrete Retaining Wall & Stairs", aliases: ["urban-retaining", "retaining-wall", "terrace", "옹벽", "도심옹벽", "콘크리트옹벽", "단차"] },
  { slug: "overpass-embankment", cliffGroupId: "mc:cliff-overpass", stairGroupId: "mc:stair-overpass", facadeKitId: "mc-cliff-overpass-embankment-facade", stairKitId: "mc-stair-overpass-embankment-section", ko: "지하철·고가 철근 제방·계단", en: "Overpass & Rail Embankment", aliases: ["overpass-embankment", "overpass", "embankment", "제방", "고가제방", "고가도로", "철도제방"] },
  { slug: "grass-cliff", cliffGroupId: "mc:cliff-grass", stairGroupId: "mc:stair-grass", facadeKitId: "mc-cliff-grass-cliff-facade", stairKitId: "mc-stair-grass-cliff-section", ko: "자연 초원 바위절벽·돌계단", en: "Natural Grass & Rock Cliff", aliases: ["grass-cliff", "cliff", "hill", "plateau", "절벽", "바위절벽", "언덕", "고지대"] },
  { slug: "badlands-mesa", cliffGroupId: "mc:cliff-badlands", stairGroupId: "mc:stair-badlands", facadeKitId: "mc-cliff-badlands-mesa-facade", stairKitId: "mc-stair-badlands-mesa-section", ko: "배드랜드 적토 협곡·경사로", en: "Badlands Red Canyon Mesa", aliases: ["badlands-mesa", "canyon", "mesa", "badlands-cliff", "협곡", "배드랜드절벽", "메사", "적토절벽"] },
  { slug: "snow-cliff", cliffGroupId: "mc:cliff-snow", stairGroupId: "mc:stair-snow", facadeKitId: "mc-cliff-snow-cliff-facade", stairKitId: "mc-stair-snow-cliff-section", ko: "설원 빙벽·눈계단", en: "Snowy Alpine Cliff & Ice Wall", aliases: ["snow-cliff", "ice-wall", "빙벽", "눈절벽", "설원절벽", "겨울단차"] },
  { slug: "volcanic-cliff", cliffGroupId: "mc:cliff-volcanic", stairGroupId: "mc:stair-volcanic", facadeKitId: "mc-cliff-volcanic-cliff-facade", stairKitId: "mc-stair-volcanic-cliff-section", ko: "화산 현무암 단애·계단", en: "Volcanic Basalt Cliff", aliases: ["volcanic-cliff", "basalt-cliff", "화산절벽", "현무암단애", "마왕성절벽"] },
  { slug: "castle-rampart", cliffGroupId: "mc:cliff-castle", stairGroupId: "mc:stair-castle", facadeKitId: "mc-cliff-castle-rampart-facade", stairKitId: "mc-stair-castle-rampart-section", ko: "중세 석축 성벽 단차·계단", en: "Medieval Stone Rampart & Stairs", aliases: ["castle-rampart", "rampart", "bastion", "석축", "성채단차", "중세석축", "성벽계단"] },
  { slug: "seawall-quay", cliffGroupId: "mc:cliff-seawall", stairGroupId: "mc:stair-seawall", facadeKitId: "mc-cliff-seawall-quay-facade", stairKitId: "mc-stair-seawall-quay-section", ko: "해안·항구 콘크리트 방파제", en: "Harbor Concrete Seawall & Quay", aliases: ["seawall-quay", "seawall", "quay", "pier-wall", "방파제", "항구옹벽", "부두단차", "선착장계단"] },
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

export const resolveModernWaterAutotile = (query: string | undefined): ModernWaterAutotileDef | null =>
  resolveByAlias(MODERN_WATER_AUTOTILES, query);

export const resolveModernFenceAutotile = (query: string | undefined): ModernFenceAutotileDef | null =>
  resolveByAlias(MODERN_FENCE_AUTOTILES, query);

export const resolveModernCliffSet = (query: string | undefined): ModernCliffSetDef | null =>
  resolveByAlias(MODERN_CLIFF_SETS, query);

export const resolveModernTrackAutotile = (query: string | undefined): ModernTrackAutotileDef | null =>
  resolveByAlias(MODERN_TRACK_AUTOTILES, query);
