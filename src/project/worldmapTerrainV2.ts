// project/worldmapTerrainV2.ts
// `worldmap-terrain-v2` (object-gen-v5 Astra 6.3 Medium v3 오버월드 전용 16종 연결 붓) 카탈로그 & 테마 추천기.
// 5대 세계관 계열(판타지 · 동양/무림/에도 · 사막/군도 · 현대/사이버/SF · 고딕/하늘섬/마력)의
// 오버월드 스케일(1칸 = 수 km) 지면·해역·산맥·숲·고속도로 붓을 제공한다.

export type WorldmapTerrainFamily = "fantasy" | "eastern" | "desert" | "modern-sf" | "arcane";

export interface WorldmapTerrainV2Def {
  readonly slug: string;
  readonly kind: string;
  readonly brushId: `worldmap-brush-${string}-any`;
  readonly family: WorldmapTerrainFamily;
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
  wmDef("wm-v2-deep-ocean", "wm_v2_deep_ocean", "fantasy", "lower", 8, false, "v2 심해·대양 수역", "Overworld Deep Sapphire Ocean", ["deep-ocean", "심해", "대양", "v2바다"]),
  wmDef("wm-v2-emerald-plains", "wm_v2_emerald_plains", "fantasy", "lower", 8, true, "v2 에메랄드 대륙 평원", "Overworld Emerald Continent Plains", ["emerald-plains", "대륙평원", "에메랄드초원", "v2초원"]),
  wmDef("wm-v2-highland-forest", "wm_v2_highland_forest", "fantasy", "upper", 8, true, "v2 고원 울창한 숲", "Overworld Highland Dense Forest", ["highland-forest", "고원숲", "울창한숲", "v2숲"]),
  wmDef("wm-v2-alpine-peaks", "wm_v2_alpine_peaks", "fantasy", "upper", 8, false, "v2 만년설 알파인 산맥", "Overworld Snow-Capped Alpine Peaks", ["alpine-peaks", "만년설산맥", "알파인산맥", "v2설산"]),
  // Eastern / Murim & Edo (3)
  wmDef("wm-v2-sakura-grove", "wm_v2_sakura_grove", "eastern", "upper", 8, true, "v2 동양 벚꽃·대나무 산림", "Overworld Sakura & Bamboo Grove", ["sakura-grove", "벚꽃산림", "대나무산림", "동양숲"]),
  wmDef("wm-v2-karst-peaks", "wm_v2_karst_peaks", "eastern", "upper", 8, false, "v2 무림 기암·계림 산맥", "Overworld Murim Karst Peaks", ["karst-peaks", "기암산맥", "계림산맥", "무림산맥"]),
  wmDef("wm-v2-terraced-fields", "wm_v2_terraced_fields", "eastern", "lower", 8, true, "v2 동양 계단식 논밭 평야", "Overworld Terraced Rice Plains", ["terraced-fields", "계단식논", "논밭평야", "동양평야"]),
  // Desert & Tropical Isles (3)
  wmDef("wm-v2-golden-dunes", "wm_v2_golden_dunes", "desert", "lower", 8, true, "v2 사막 황금 모래언덕", "Overworld Golden Sand Dunes", ["golden-dunes", "황금모래언덕", "사막대륙", "v2사막"]),
  wmDef("wm-v2-coral-atoll", "wm_v2_coral_atoll", "desert", "lower", 8, false, "v2 열대 산호초 해역", "Overworld Tropical Coral Atoll Sea", ["coral-atoll", "산호초해역", "열대바다", "군도해역"]),
  wmDef("wm-v2-red-canyon-peaks", "wm_v2_red_canyon_peaks", "desert", "upper", 8, false, "v2 붉은 사암 메사 산맥", "Overworld Red Sandstone Mesa Range", ["red-canyon-peaks", "사암산맥", "메사산맥", "협곡산맥"]),
  // Modern / Cyberpunk / SF (3)
  wmDef("wm-v2-megacity-sprawl", "wm_v2_megacity_sprawl", "modern-sf", "upper", 8, true, "v2 현대·사이버 메가시티 구역", "Overworld Megacity Urban Sprawl", ["megacity-sprawl", "메가시티", "도심구획", "현대도시구역"]),
  wmDef("wm-v2-highway-network", "wm_v2_highway_network", "modern-sf", "upper", 4, true, "v2 광역 고속도로·간선망", "Overworld Continental Highway Network", ["highway-network", "고속도로", "간선도로", "광역도로"]),
  wmDef("wm-v2-wasteland-crater", "wm_v2_wasteland_crater", "modern-sf", "lower", 8, true, "v2 황무지·분화구 대지", "Overworld Wasteland Ash & Crater", ["wasteland-crater", "황무지대지", "분화구대지", "화산재대지"]),
  // Gothic / Sky-Island / Arcane (3)
  wmDef("wm-v2-cloud-sea", "wm_v2_cloud_sea", "arcane", "lower", 8, false, "v2 하늘섬 뭉게구름 바다", "Overworld Celestial Cloud Sea", ["cloud-sea", "구름바다", "뭉게구름바다", "운해"]),
  wmDef("wm-v2-crystal-peaks", "wm_v2_crystal_peaks", "arcane", "upper", 8, false, "v2 마력·에테르 수정 산맥", "Overworld Arcane Crystal Spires", ["crystal-peaks", "수정산맥", "마력산맥", "에테르산맥"]),
  wmDef("wm-v2-blighted-mire", "wm_v2_blighted_mire", "arcane", "upper", 8, true, "v2 고딕 저주받은 가시숲", "Overworld Gothic Blighted Briarwood", ["blighted-mire", "가시숲", "저주받은숲", "고딕숲"]),
];

export interface WorldmapV2LandmarkDef {
  readonly id: string;
  readonly kitId: `wmi-v2-${string}`;
  readonly slug: string;
  readonly family: WorldmapTerrainFamily;
  readonly ko: string;
  readonly en: string;
  readonly aliases: readonly string[];
}

function wmLandmark(
  id: string,
  slug: string,
  family: WorldmapTerrainFamily,
  ko: string,
  en: string,
  aliases: readonly string[],
): WorldmapV2LandmarkDef {
  return { id, kitId: `wmi-v2-${id}`, slug, family, ko, en, aliases };
}

export const WORLDMAP_V2_LANDMARKS: readonly WorldmapV2LandmarkDef[] = [
  wmLandmark("v2-pagoda-citadel", "wm-v2-landmark-pagoda", "eastern", "동양 오층탑 · 무림 본산", "Eastern Pagoda Citadel", ["pagoda", "오층탑", "무림본산", "동양성채"]),
  wmLandmark("v2-oasis-citadel", "wm-v2-landmark-oasis-citadel", "desert", "사막 오아시스 성채 도시", "Desert Oasis Citadel", ["oasis-citadel", "오아시스성채", "사막도시", "사막성채"]),
  wmLandmark("v2-cyber-spire", "wm-v2-landmark-cyber-spire", "modern-sf", "사이버 메가코프 첨탑 본부", "Cyber Megacorp Spire", ["cyber-spire", "메가코프", "사이버첨탑", "사이버도시"]),
  wmLandmark("v2-steam-clocktower", "wm-v2-landmark-steam-clocktower", "modern-sf", "스팀펑크 시계탑 공업도시", "Steampunk Clocktower City", ["steam-clocktower", "시계탑도시", "스팀펑크도시", "공업도시"]),
  wmLandmark("v2-sky-sanctuary", "wm-v2-landmark-sky-sanctuary", "arcane", "하늘섬 천공 백대리석 신전", "Sky Marble Sanctuary", ["sky-sanctuary", "하늘섬신전", "천공신전", "백대리석신전"]),
  wmLandmark("v2-gothic-castle", "wm-v2-landmark-gothic-castle", "arcane", "고딕 첨탑 암흑 성채", "Gothic Spire Castle", ["gothic-castle", "고딕성채", "암흑성채", "흡혈귀성"]),
];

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

const THEME_FAMILY_MAP: Record<string, readonly WorldmapTerrainFamily[]> = {
  fantasy: ["fantasy", "arcane"],
  "fantasy-dungeons": ["fantasy", "arcane"],
  classical: ["fantasy", "desert"],
  monster: ["fantasy", "desert"],
  joseon: ["eastern", "fantasy"],
  "desert-east": ["desert", "eastern"],
  "sea-isles": ["desert", "fantasy"],
  "modern-town": ["modern-sf", "fantasy"],
  "modern-sf": ["modern-sf", "arcane"],
  "dark-gothic": ["arcane", "fantasy"],
  alien: ["arcane", "modern-sf"],
  prehistoric: ["desert", "fantasy"],
  steampunk: ["modern-sf", "fantasy"],
};

export function worldmapV2BrushesForTheme(themeId: string | undefined): readonly WorldmapTerrainV2Def[] {
  const fams = (themeId && THEME_FAMILY_MAP[themeId]) || ["fantasy"];
  return WORLDMAP_TERRAIN_V2_BRUSHES.filter((b) => fams.includes(b.family));
}

export function resolveWorldmapTerrainV2(query: string | undefined): WorldmapTerrainV2Def | null {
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
