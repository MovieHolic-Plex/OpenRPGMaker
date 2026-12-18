// project/modernCityRoadAutotiles.ts
// 키워드 기반 16종 8방 47-블롭 길·도로 오토타일 카탈로그(노면파손·아포칼립스·좀비랜드·배드랜드·중세·유적·사이버펑크·눈길·비·화산 등)
// 및 compose_modern_city_street({ condition }) 거리 노면 상태/테마 오버레이 해석기.

export const MODERN_ROAD_AUTOTILE_SLUGS = [
  "urban-asphalt",
  "damaged",
  "apocalypse",
  "zombieland",
  "badlands",
  "snow",
  "wet-neon",
  "medieval-cobble",
  "medieval-dirt",
  "ancient-ruin",
  "east-asian",
  "desert-sand",
  "cyber-metal",
  "boardwalk",
  "gravel",
  "lava-ash",
] as const;

export type ModernRoadAutotileSlug = (typeof MODERN_ROAD_AUTOTILE_SLUGS)[number];

export interface ModernRoadAutotileDef {
  readonly slug: ModernRoadAutotileSlug;
  readonly autotileId: `mc-at-road-${ModernRoadAutotileSlug}`;
  readonly tileGroupId: `mc:at-road-${ModernRoadAutotileSlug}`;
  readonly outerGroupId: `mc:at-road-outer-${ModernRoadAutotileSlug}`;
  readonly ko: string;
  readonly en: string;
  /** 거리 구성기(compose_modern_city_street)에 적용할 때 차도 치환 강도(0..1). */
  readonly roadReplaceRatio: number;
  /** 교차로 횡단보도/정지선을 살릴지 여부(현대 파손·기후·배드랜드·네온은 유지, 중세·유적·아포칼립스 등은 전면 교체). */
  readonly keepCrosswalks: boolean;
  /** 기본 차량 통행 끄기 여부(아포칼립스·좀비랜드·중세·유적·화산 등 현대 차량이 어색한 조건). */
  readonly defaultNoTraffic: boolean;
  /** 공원·여백 지표를 해당 조건의 바탕 지표(사막/황무지/눈/폐허 등)로 덮을지 여부. */
  readonly overrideVerge: boolean;
  readonly aliases: readonly string[];
}

export const MODERN_ROAD_AUTOTILES: readonly ModernRoadAutotileDef[] = [
  {
    slug: "urban-asphalt",
    autotileId: "mc-at-road-urban-asphalt",
    tileGroupId: "mc:at-road-urban-asphalt",
    outerGroupId: "mc:at-road-outer-urban-asphalt",
    ko: "현대 아스팔트 자유도로",
    en: "Urban Asphalt Road",
    roadReplaceRatio: 0.35,
    keepCrosswalks: true,
    defaultNoTraffic: false,
    overrideVerge: false,
    aliases: ["urban-asphalt", "asphalt", "urban", "modern-road", "freeform", "아스팔트", "현대도로", "자유도로", "포장도로"],
  },
  {
    slug: "damaged",
    autotileId: "mc-at-road-damaged",
    tileGroupId: "mc:at-road-damaged",
    outerGroupId: "mc:at-road-outer-damaged",
    ko: "파손된 아스팔트 도로",
    en: "Damaged Cracked Road",
    roadReplaceRatio: 0.45,
    keepCrosswalks: true,
    defaultNoTraffic: false,
    overrideVerge: false,
    aliases: ["damaged", "cracked", "pothole", "broken-road", "weathered", "노면파손", "파손", "파손도로", "금간도로", "포트홀", "노후도로", "균열"],
  },
  {
    slug: "apocalypse",
    autotileId: "mc-at-road-apocalypse",
    tileGroupId: "mc:at-road-apocalypse",
    outerGroupId: "mc:at-road-outer-apocalypse",
    ko: "아포칼립스 폐허 도로",
    en: "Apocalypse Ruined Road",
    roadReplaceRatio: 1.0,
    keepCrosswalks: false,
    defaultNoTraffic: true,
    overrideVerge: true,
    aliases: ["apocalypse", "post-apocalyptic", "fallout", "ruined-city", "overgrown-road", "아포칼립스", "폐허", "종말", "멸망", "붕괴", "붕괴도로"],
  },
  {
    slug: "zombieland",
    autotileId: "mc-at-road-zombieland",
    tileGroupId: "mc:at-road-zombieland",
    outerGroupId: "mc:at-road-outer-zombieland",
    ko: "좀비랜드 방치·감염 도로",
    en: "Zombieland Outbreak Road",
    roadReplaceRatio: 1.0,
    keepCrosswalks: false,
    defaultNoTraffic: true,
    overrideVerge: true,
    aliases: ["zombieland", "zombie", "outbreak", "infected", "undead", "좀비랜드", "좀비", "감염", "감염지대", "방치도로"],
  },
  {
    slug: "badlands",
    autotileId: "mc-at-road-badlands",
    tileGroupId: "mc:at-road-badlands",
    outerGroupId: "mc:at-road-outer-badlands",
    ko: "배드랜드 황무지 도로",
    en: "Badlands Wasteland Road",
    roadReplaceRatio: 1.0,
    keepCrosswalks: false,
    defaultNoTraffic: true,
    overrideVerge: true,
    aliases: ["badlands", "wasteland", "madmax", "outback", "dusty", "배드랜드", "황무지", "황야", "매드맥스", "사막폐허"],
  },
  {
    slug: "snow",
    autotileId: "mc-at-road-snow",
    tileGroupId: "mc:at-road-snow",
    outerGroupId: "mc:at-road-outer-snow",
    ko: "눈길·빙판 겨울 도로",
    en: "Snowy Winter Road",
    roadReplaceRatio: 1.0,
    keepCrosswalks: true,
    defaultNoTraffic: false,
    overrideVerge: true,
    aliases: ["snow", "winter", "icy", "frost", "blizzard", "눈길", "겨울", "빙판", "설원", "눈쌓인도로"],
  },
  {
    slug: "wet-neon",
    autotileId: "mc-at-road-wet-neon",
    tileGroupId: "mc:at-road-wet-neon",
    outerGroupId: "mc:at-road-outer-wet-neon",
    ko: "비 젖은 네온 야간 도로",
    en: "Rain-Slicked Neon Road",
    roadReplaceRatio: 1.0,
    keepCrosswalks: true,
    defaultNoTraffic: false,
    overrideVerge: false,
    aliases: ["wet-neon", "rain", "wet", "neon", "noir", "비", "비오는날", "젖은도로", "네온", "야간도로", "비오는밤"],
  },
  {
    slug: "medieval-cobble",
    autotileId: "mc-at-road-medieval-cobble",
    tileGroupId: "mc:at-road-medieval-cobble",
    outerGroupId: "mc:at-road-outer-medieval-cobble",
    ko: "중세 자갈길·코블스톤",
    en: "Medieval Cobblestone Road",
    roadReplaceRatio: 1.0,
    keepCrosswalks: false,
    defaultNoTraffic: true,
    overrideVerge: false,
    aliases: ["medieval-cobble", "medieval", "cobble", "cobblestone", "fantasy", "중세", "중세시대", "중세길", "자갈길", "코블스톤", "판타지", "성채길"],
  },
  {
    slug: "medieval-dirt",
    autotileId: "mc-at-road-medieval-dirt",
    tileGroupId: "mc:at-road-medieval-dirt",
    outerGroupId: "mc:at-road-outer-medieval-dirt",
    ko: "중세 마차 흙길",
    en: "Medieval Wagon Dirt Road",
    roadReplaceRatio: 1.0,
    keepCrosswalks: false,
    defaultNoTraffic: true,
    overrideVerge: false,
    aliases: ["medieval-dirt", "wagon", "dirt-road", "unpaved", "마차길", "중세흙길", "비포장길", "시골흙길"],
  },
  {
    slug: "ancient-ruin",
    autotileId: "mc-at-road-ancient-ruin",
    tileGroupId: "mc:at-road-ancient-ruin",
    outerGroupId: "mc:at-road-outer-ancient-ruin",
    ko: "고대 유적 이끼 석판길",
    en: "Ancient Ruin Flagstone Path",
    roadReplaceRatio: 1.0,
    keepCrosswalks: false,
    defaultNoTraffic: true,
    overrideVerge: true,
    aliases: ["ancient-ruin", "ruins", "ancient", "temple", "dungeon-road", "고대유적", "유적", "유적지", "이끼돌길", "신전길", "석판길", "던전길"],
  },
  {
    slug: "east-asian",
    autotileId: "mc-at-road-east-asian",
    tileGroupId: "mc:at-road-east-asian",
    outerGroupId: "mc:at-road-outer-east-asian",
    ko: "동양·조선·무림 박석길",
    en: "East Asian Stone Palace Road",
    roadReplaceRatio: 1.0,
    keepCrosswalks: false,
    defaultNoTraffic: true,
    overrideVerge: false,
    aliases: ["east-asian", "joseon", "murim", "oriental", "hanok", "조선", "무림", "사극", "박석길", "한옥길", "동양길"],
  },
  {
    slug: "desert-sand",
    autotileId: "mc-at-road-desert-sand",
    tileGroupId: "mc:at-road-desert-sand",
    outerGroupId: "mc:at-road-outer-desert-sand",
    ko: "사막·오아시스 사암길",
    en: "Desert Sandstone Trail",
    roadReplaceRatio: 1.0,
    keepCrosswalks: false,
    defaultNoTraffic: true,
    overrideVerge: true,
    aliases: ["desert-sand", "desert", "oasis", "dune", "sand-road", "사막", "사막길", "모래길", "오아시스", "사암길"],
  },
  {
    slug: "cyber-metal",
    autotileId: "mc-at-road-cyber-metal",
    tileGroupId: "mc:at-road-cyber-metal",
    outerGroupId: "mc:at-road-outer-cyber-metal",
    ko: "SF·사이버펑크 금속 도로",
    en: "Sci-Fi Cyber Metal Deck Road",
    roadReplaceRatio: 1.0,
    keepCrosswalks: true,
    defaultNoTraffic: false,
    overrideVerge: true,
    aliases: ["cyber-metal", "cyberpunk", "scifi", "cyber", "futuristic", "metal-road", "사이버펑크", "SF", "미래도시", "금속도로", "우주정거장"],
  },
  {
    slug: "boardwalk",
    autotileId: "mc-at-road-boardwalk",
    tileGroupId: "mc:at-road-boardwalk",
    outerGroupId: "mc:at-road-outer-boardwalk",
    ko: "목재 판자길·부두 보드워크",
    en: "Timber Plank Boardwalk",
    roadReplaceRatio: 1.0,
    keepCrosswalks: false,
    defaultNoTraffic: true,
    overrideVerge: true,
    aliases: ["boardwalk", "plank", "pier", "swamp", "dock", "판자길", "나무길", "부두", "보드워크", "습지", "늪지"],
  },
  {
    slug: "gravel",
    autotileId: "mc-at-road-gravel",
    tileGroupId: "mc:at-road-gravel",
    outerGroupId: "mc:at-road-outer-gravel",
    ko: "시골 자갈길·농로",
    en: "Country Gravel Lane",
    roadReplaceRatio: 1.0,
    keepCrosswalks: false,
    defaultNoTraffic: false,
    overrideVerge: false,
    aliases: ["gravel", "rural", "country", "trail", "농로", "시골길", "자갈오솔길", "등산로", "산책로"],
  },
  {
    slug: "lava-ash",
    autotileId: "mc-at-road-lava-ash",
    tileGroupId: "mc:at-road-lava-ash",
    outerGroupId: "mc:at-road-outer-lava-ash",
    ko: "화산·마왕성 흑요석 길",
    en: "Volcanic Obsidian Road",
    roadReplaceRatio: 1.0,
    keepCrosswalks: false,
    defaultNoTraffic: true,
    overrideVerge: true,
    aliases: ["lava-ash", "volcano", "lava", "obsidian", "demon", "hell", "화산", "용암", "용암길", "마왕성", "흑요석", "지옥"],
  },
] as const;

function normToken(raw: string): string {
  return raw
    .trim()
    .toLowerCase()
    .replace(/^mc[-:]at[-:]road[-:]?/, "")
    .replace(/[\s_·/-]+/g, "");
}

const BY_SLUG: ReadonlyMap<string, ModernRoadAutotileDef> = new Map(MODERN_ROAD_AUTOTILES.map((d) => [d.slug, d]));
const BY_ALIAS: ReadonlyMap<string, ModernRoadAutotileDef> = (() => {
  const m = new Map<string, ModernRoadAutotileDef>();
  for (const d of MODERN_ROAD_AUTOTILES) {
    for (const a of [d.slug, d.autotileId, d.tileGroupId, d.ko, d.en, ...d.aliases]) {
      const k = normToken(a);
      if (k) m.set(k, d);
    }
  }
  return m;
})();

/** 한국어·영어 키워드(예: "아포칼립스", "좀비랜드", "배드랜드", "노면 파손", "중세")로 16종 길 오토타일 정의를 해석한다. */
export function resolveModernRoadCondition(input: string | undefined | null): ModernRoadAutotileDef | undefined {
  if (typeof input !== "string" || !input.trim()) return undefined;
  const trimmed = input.trim().toLowerCase();
  const exact = BY_SLUG.get(trimmed) ?? BY_ALIAS.get(normToken(input));
  if (exact) return exact;
  // Substring match for natural-language phrases like "파손된 좀비랜드 거리" or "중세시대 자갈길"
  const norm = normToken(input);
  for (const d of MODERN_ROAD_AUTOTILES) {
    for (const a of d.aliases) {
      const ak = normToken(a);
      if (ak.length >= 2 && norm.includes(ak)) return d;
    }
  }
  return undefined;
}
