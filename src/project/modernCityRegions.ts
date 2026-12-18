// project/modernCityRegions.ts
// 전 세계 10권역 현대 건축 2,000종 카탈로그(mc-bgen-g2000-*) 메타데이터·별칭 해석·실내 program/종류 매핑·권역별 거리 풍경 키트 해석.
// compose_modern_city_street({ region }) 와 조수 v2 빌더가 공용으로 읽는다.
import type { MCKit, MCPalette } from "./modernCityBoard";

export interface ModernCityStreetscape {
  readonly region: ModernCityRegionId;
  readonly sidewalkGroup: string;
  readonly plazaGroup: string;
  readonly vergeGroup?: string;
  readonly streetEw: string;
  readonly streetNs: string;
  readonly intersection: string;
  readonly trees: readonly string[];
  readonly shrub?: string;
  readonly hedge?: string;
  readonly lamp: string;
  readonly parklamp: string;
  readonly fountain: string;
  readonly bench: string;
  readonly smallProps: readonly string[];
  readonly kiosk?: string;
  readonly terrace?: string;
}

export const MODERN_CITY_REGION_IDS = [
  "jp",
  "kr",
  "cn",
  "us",
  "eu",
  "sea",
  "kp",
  "af",
  "latam",
  "global",
] as const;

export type ModernCityRegionId = (typeof MODERN_CITY_REGION_IDS)[number];

export interface ModernCityRegionDef {
  readonly id: ModernCityRegionId;
  readonly ko: string;
  readonly en: string;
  /** 차량 통행 방향(좌측통행: 일본·동남아, 우측통행: 그 외). */
  readonly drive: "left" | "right";
  /** 권역 기본 대표 범주(한 맵에 골고루 섞이도록 우선 순환). */
  readonly mix: readonly string[];
  /** 별칭(소문자·공백/하이픈/언더스코어 정규화 후 매칭). */
  readonly aliases: readonly string[];
}

export const MODERN_CITY_REGIONS: readonly ModernCityRegionDef[] = [
  {
    id: "jp",
    ko: "일본",
    en: "Japan",
    drive: "left",
    mix: ["commercial", "cafe", "residential", "office", "civic", "transit"],
    aliases: ["jp", "japan", "japanese", "tokyo", "osaka", "kyoto", "shibuya", "shinjuku", "일본", "도쿄", "오사카", "교토", "시부야", "신주쿠"],
  },
  {
    id: "kr",
    ko: "한국",
    en: "Korea",
    drive: "right",
    mix: ["commercial", "cafe", "residential", "office", "civic", "culture"],
    aliases: ["kr", "korea", "korean", "seoul", "busan", "gangnam", "seongsu", "한국", "서울", "부산", "강남", "성수", "명동", "홍대"],
  },
  {
    id: "cn",
    ko: "중국",
    en: "China",
    drive: "right",
    mix: ["commercial", "residential", "office", "culture", "civic", "hotel"],
    aliases: ["cn", "china", "chinese", "beijing", "shanghai", "hongkong", "hk", "중국", "베이징", "상하이", "홍콩", "차이나타운", "후통"],
  },
  {
    id: "us",
    ko: "미국",
    en: "USA",
    drive: "right",
    mix: ["commercial", "residential", "office", "civic", "industrial", "hotel"],
    aliases: ["us", "usa", "america", "american", "newyork", "nyc", "brooklyn", "chicago", "losangeles", "la", "미국", "뉴욕", "브루클린", "시카고", "로스앤젤레스", "맨해튼"],
  },
  {
    id: "eu",
    ko: "유럽",
    en: "Europe",
    drive: "right",
    mix: ["commercial", "residential", "cafe", "culture", "civic", "hotel"],
    aliases: ["eu", "europe", "european", "paris", "london", "amsterdam", "berlin", "rome", "barcelona", "santorini", "nordic", "유럽", "파리", "런던", "암스테르담", "베를린", "로마", "바르셀로나", "산토리니", "북유럽"],
  },
  {
    id: "sea",
    ko: "동남아",
    en: "Southeast Asia",
    drive: "left",
    mix: ["commercial", "residential", "culture", "hotel", "office", "transit"],
    aliases: ["sea", "southeastasia", "bangkok", "singapore", "hanoi", "saigon", "hochiminh", "manila", "kualalumpur", "kl", "동남아", "동남아시아", "방콕", "싱가포르", "하노이", "호치민", "마닐라", "쿠알라룸푸르", "베트남", "태국"],
  },
  {
    id: "kp",
    ko: "북한",
    en: "North Korea",
    drive: "right",
    mix: ["residential", "civic", "culture", "commercial", "transit", "industrial"],
    aliases: ["kp", "dprk", "northkorea", "pyongyang", "북한", "평양", "여명거리", "미래과학자거리", "개성"],
  },
  {
    id: "af",
    ko: "아프리카",
    en: "Africa",
    drive: "right",
    mix: ["commercial", "residential", "office", "hotel", "civic", "industrial"],
    aliases: ["af", "africa", "african", "cairo", "marrakech", "casablanca", "nairobi", "capetown", "lagos", "zanzibar", "아프리카", "카이로", "마라케시", "나이로비", "케이프타운", "라고스", "잔지바르", "모로코", "이집트"],
  },
  {
    id: "latam",
    ko: "중남미",
    en: "Latin America",
    drive: "right",
    mix: ["residential", "commercial", "culture", "office", "civic", "industrial"],
    aliases: ["latam", "latinamerica", "southamerica", "brazil", "rio", "saopaulo", "mexico", "buenosaires", "argentina", "lima", "peru", "havana", "cartagena", "중남미", "남미", "라틴아메리카", "리우", "상파울루", "브라질", "멕시코", "부에노스아이레스", "아르헨티나", "페루", "쿠바", "콜롬비아"],
  },
  {
    id: "global",
    ko: "중동·글로벌",
    en: "MENA & Global",
    drive: "right",
    mix: ["commercial", "office", "hotel", "civic", "transit", "landmark"],
    aliases: ["global", "mena", "middleeast", "dubai", "istanbul", "doha", "riyadh", "world", "international", "중동", "글로벌", "두바이", "이스탄불", "도하", "리야드", "터키", "튀르키예", "동유럽"],
  },
] as const;

const REGION_BY_ID: ReadonlyMap<string, ModernCityRegionDef> = new Map(MODERN_CITY_REGIONS.map((r) => [r.id, r]));
const REGION_BY_ALIAS: ReadonlyMap<string, ModernCityRegionDef> = (() => {
  const m = new Map<string, ModernCityRegionDef>();
  for (const r of MODERN_CITY_REGIONS) {
    for (const a of [r.id, r.ko, r.en, ...r.aliases]) {
      const k = normalizeRegionToken(a);
      if (k) m.set(k, r);
    }
  }
  return m;
})();

function normalizeRegionToken(raw: string): string {
  return raw
    .trim()
    .toLowerCase()
    .replace(/^region:/, "")
    .replace(/[\s_·/-]+/g, "");
}

/** 권역 id("jp"·"eu"·"region:latam"…) 또는 한국어/영어 도시·권역 별칭을 정규 권역 정의로 해석한다. */
export function resolveModernCityRegion(input: string | undefined | null): ModernCityRegionDef | undefined {
  if (typeof input !== "string" || !input.trim()) return undefined;
  const trimmed = input.trim().toLowerCase().replace(/^region:/, "");
  return REGION_BY_ID.get(trimmed) ?? REGION_BY_ALIAS.get(normalizeRegionToken(input));
}

export function modernCityRegionById(id: ModernCityRegionId): ModernCityRegionDef {
  return REGION_BY_ID.get(id)!;
}

/** 키트 이름에서 끝의 크기 꼬리표(" 6×6")와 중복 접두("중국 중국 …")를 떼어 깔끔한 건물 이름을 만든다. */
export function cleanRegionalBuildingName(kit: Pick<MCKit, "id" | "name">): string {
  const raw = (kit.name ?? kit.id).trim();
  const stripped = raw.replace(/\s+\d+[×x]\d+$/u, "").replace(/^(\S+)\s+\1(?=\s)/u, "$1").trim();
  return stripped || kit.id;
}

/** `mc-bgen-g2000-*` 키트의 태그·id 에서 정규 범주(commercial·residential·office·civic·culture·hotel·transit·industrial·cafe·landmark)를 읽는다. */
export function regionalBuildingCategory(kit: Pick<MCKit, "id" | "tags">): string {
  const tags = kit.tags ?? [];
  const cat = tags.find((t) => t.startsWith("cat:"))?.slice(4).toLowerCase();
  if (cat) {
    if (cat === "dining" || cat === "restaurant") return "cafe";
    if (cat === "cultural" || cat === "education") return "culture";
    if (cat === "hospitality" || cat === "lodging") return "hotel";
    if (cat === "medical") return "civic";
    if (cat === "mixed" || cat === "mixed_use" || cat === "service") return "commercial";
    return cat;
  }
  const hay = `${kit.id} ${tags.join(" ")}`.toLowerCase();
  if (/hotel|resort|lodge|riad|inn|motel/.test(hay)) return "hotel";
  if (/hospital|clinic|school|campus|police|fire|civic|hall|court|embassy|post/.test(hay)) return "civic";
  if (/station|airport|terminal|metro|transit|depot/.test(hay)) return "transit";
  if (/factory|warehouse|port|silo|plant|industrial|power|datacenter/.test(hay)) return "industrial";
  if (/tower|skyscraper|office|bank|cbd/.test(hay)) return "office";
  if (/apt|apartment|villa|house|home|hanok|machiya|hutong|favela|brownstone|chalet|panelka|residential/.test(hay)) return "residential";
  if (/cafe|coffee|bakery|ramen|diner|bar|tea|bistro|izakaya|taqueria/.test(hay)) return "cafe";
  if (/museum|temple|shrine|church|cathedral|mosque|theater|opera|library|palace|stadium/.test(hay)) return "culture";
  return "commercial";
}

/** `mc-bgen-g2000-*` 키트를 기존 compose_modern_city_street 의 건물 종류(kind)로 정규화한다. */
export function regionalBuildingKind(kit: Pick<MCKit, "id" | "name" | "tags">): string {
  const hay = `${kit.id} ${kit.name ?? ""} ${(kit.tags ?? []).join(" ")}`.toLowerCase();
  if (/konbini|편의점|mart|슈퍼|supermarket|hypermarket|gastronom/.test(hay)) return "conv";
  if (/hospital|병원|clinic|의원|응급|trauma|pharmacy|약국/.test(hay)) return "hospital";
  if (/bank|은행|stock_exchange|금융/.test(hay)) return "bank";
  if (/hotel|호텔|resort|리조트|riad|lodge|motel|inn|여관|posada/.test(hay)) return "hotel";
  if (/dept|department|백화점|mall|쇼핑몰|arcade|mercado|시장|souq|bazaar|시장홀/.test(hay)) return "dept";
  if (/cafe|카페|coffee|커피|tea|찻집|차이|다방/.test(hay)) return "cafe";
  if (/bakery|빵집|베이커리|panaderia|patisserie|baklava/.test(hay)) return "bakery";
  if (/izakaya|이자카야|ramen|라멘|diner|다이너|bistro|restaurant|식당|타케리아|parrilla|cantina|bar|포차|고깃집|국밥/.test(hay)) return "izakaya";
  if (/police|경찰|파출소/.test(hay)) return "police";
  if (/fire|소방/.test(hay)) return "fire";
  if (/post|우체국/.test(hay)) return "post";
  if (/school|학교|university|대학|campus|캠퍼스|library|도서관/.test(hay)) return "school";
  if (/station|역|airport|공항|terminal|터미널|metro|지하철|transit/.test(hay)) return "terminal";
  if (/warehouse|창고|factory|공장|port|항만|industrial|plant|silo|datacenter|정비소/.test(hay)) return "warehouse";
  if (/skyscraper|supertall|마천루|tower|타워|cbd/.test(hay)) return "tower10";
  if (/office|오피스|사무|청사|시청|법원|대사관|hq/.test(hay)) return "office";
  if (/apartment|아파트|mansion|맨션|slab|panelka|condo|빌라|villa|주상복합|연립/.test(hay)) return "apartment";
  if (/house|주택|민가|한옥|hanok|machiya|마치야|hutong|후통|favela|파벨라|brownstone|브라운스톤|chalet|샬레|bungalow|townhouse|cottage/.test(hay)) return "house";
  if (/museum|박물관|미술관|theater|극장|opera|오페라|stadium|스타디움|arena|아레나|palace|궁전|church|성당|cathedral|temple|사원|shrine|신사|mosque|모스크/.test(hay)) return "landmark";
  return "shop";
}

/** `mc-bgen-g2000-*` 키트에 맞는 `modern_city` 실내 방 구성(build_hand_interior_room layout.program)을 고른다. */
export function regionalBuildingProgram(kit: Pick<MCKit, "id" | "name" | "tags">): string {
  const tags = kit.tags ?? [];
  const interior = tags.find((t) => t.startsWith("interior:"))?.slice(9).toLowerCase() ?? "";
  const kind = regionalBuildingKind(kit);
  const hay = `${interior} ${kit.id} ${kit.name ?? ""} ${tags.join(" ")}`.toLowerCase();

  if (kind === "conv") return "konbini";
  if (kind === "hospital") return /clinic|의원|약국/.test(hay) ? "clinic" : "hospital-ward";
  if (kind === "bank") return "bank";
  if (kind === "cafe" || kind === "bakery") return "cafe";
  if (kind === "izakaya") return "restaurant-bar";
  if (kind === "dept") return /mall|백화점|department/.test(hay) ? "department-store" : "supermarket-mart";
  if (kind === "terminal") return /metro|subway|지하철/.test(hay) ? "subway-station" : "concourse";
  if (kind === "warehouse") return "warehouse";
  if (kind === "apartment" || kind === "house") return "apartment";
  if (/museum|gallery|미술관|박물관/.test(hay)) return "museum-gallery";
  if (/library|도서관/.test(hay)) return "library";
  if (/cinema|theater|극장|arcade|아레나|stadium|오페라/.test(hay)) return "cinema-arcade";
  if (/city.?hall|시청|청사|법원|대사관|궁전/.test(hay)) return "city-hall";
  if (kind === "office") return "office-floor";
  if (kind === "hotel" || kind === "tower10" || kind === "landmark") return "lobby";
  if (kind === "school") return "office-floor";
  if (kind === "police" || kind === "fire" || kind === "post") return "city-hall";
  return "supermarket-mart";
}

/** 요청한 `shops` 항목(표준 kind 또는 한국어/영어 키워드)이 권역 건물 키트와 맞는지 확인한다. */
export function regionalShopMatches(kit: Pick<MCKit, "id" | "name" | "tags">, wish: string): boolean {
  const w = wish.trim().toLowerCase();
  if (!w) return false;
  const kind = regionalBuildingKind(kit);
  if (kind === w) return true;
  if (w === "office-wide" && (kind === "office" || kind === "tower10")) return true;
  if ((w === "mid4" || w === "mid6") && (kind === "office" || kind === "shop" || kind === "apartment")) return true;
  if (w === "tower10b" && (kind === "apartment" || kind === "tower10")) return true;
  const cat = regionalBuildingCategory(kit);
  if (cat === w) return true;
  const hay = `${kit.id} ${kit.name ?? ""} ${(kit.tags ?? []).join(" ")}`.toLowerCase();
  return hay.includes(w);
}

/** 권역 랜드마크 후보인지 판정한다(landmark 인자가 있으면 해당 종류, 없으면 큰·대표 건물 우선). */
export function regionalLandmarkMatches(kit: MCKit, landmark?: string): boolean {
  if (landmark) {
    if (regionalShopMatches(kit, landmark)) return true;
    const w = landmark.trim().toLowerCase();
    if ((w === "tower10" || w === "tower" || w === "skyscraper") && kit.height >= 10) return true;
    return false;
  }
  const cat = regionalBuildingCategory(kit);
  return cat === "landmark" || cat === "culture" || cat === "hotel" || kit.height >= 11 || kit.width >= 12;
}

/** 권역 전용 도로·보도·지표·가로수·가로등·분수·거리 소품 키트(`mc-reg-<id>-*`)를 사전에서 해석한다. 칩셋에 없으면 기본 도쿄 키트로 안전하게 폴백한다. */
export function regionalStreetscape(region: ModernCityRegionId, pal: MCPalette): ModernCityStreetscape {
  const pfx = `mc-reg-${region}`;
  const gPfx = `mc:reg-${region}`;
  const hasKit = (id: string) => Boolean(pal.kit(id));
  const pickKit = (id: string, fallback: string) => (hasKit(id) ? id : fallback);
  const trees = [`${pfx}-tree-a`, `${pfx}-tree-b`].filter(hasKit);
  const smallProps = [`${pfx}-small-a`, `${pfx}-small-b`].filter(hasKit);
  return {
    region,
    sidewalkGroup: pal.group(`${gPfx}:sidewalk`).length ? `${gPfx}:sidewalk` : "mc:sidewalk",
    plazaGroup: pal.group(`${gPfx}:plaza`).length ? `${gPfx}:plaza` : "mc:plaza",
    ...(pal.group(`${gPfx}:verge`).length ? { vergeGroup: `${gPfx}:verge` } : {}),
    streetEw: pickKit(`${pfx}-street-ew`, "mc-street-ew-section"),
    streetNs: pickKit(`${pfx}-street-ns`, "mc-street-ns-section"),
    intersection: pickKit(`${pfx}-intersection`, "mc-intersection-12x12"),
    trees,
    ...(hasKit(`${pfx}-shrub`) ? { shrub: `${pfx}-shrub` } : {}),
    ...(hasKit(`${pfx}-hedge`) ? { hedge: `${pfx}-hedge` } : {}),
    lamp: pickKit(`${pfx}-lamp`, "mc-prop-lamp-a"),
    parklamp: pickKit(`${pfx}-parklamp`, "mc-prop-park-lamp-a"),
    fountain: pickKit(`${pfx}-fountain`, "mc-prop-fountain-a"),
    bench: pickKit(`${pfx}-bench`, "mc-prop-bench-a"),
    smallProps,
    ...(hasKit(`${pfx}-kiosk`) ? { kiosk: `${pfx}-kiosk` } : {}),
    ...(hasKit(`${pfx}-terrace`) ? { terrace: `${pfx}-terrace` } : {}),
  };
}
