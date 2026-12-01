// 맵별 시대·분위기 그룹 및 처음 기획 의도(map.note) 해석.
//
// 원칙:
//  - 구형 약한 모델용 하드 차단은 두지 않는다 — 사용자가 명시한 이종 건물·소품(예: 현대 거리에 한옥 기와집·버들항 카페)은 언제든 자유롭게 놓을 수 있다.
//  - 대신 각 맵의 기본 칩셋 시대와 처음 기획 메모(map.note)를 프롬프트와 카탈로그 정렬의 **기본 나침반**으로 삼아,
//    사용자가 순수 현대 맵을 기획한 뒤 「벤치랑 가로등 놓아 줘」처럼 일반 명사만 말했을 때 중세/판타지 소품으로 빗나가지 않게 유도한다.
import type { Project, TilesetDef } from "./types";
import { readMap, readTileset } from "./lazyTilesetRead";

export type MapEraGroupId =
  | "modern"
  | "east-asia-trad"
  | "scifi-steam"
  | "monster"
  | "medieval-fantasy";

export const MAX_MAP_NOTE_CHARS = 240;

const MODERN_ID_RE = /^(?:modern_city|jp_city|modern_campus)(?:$|[_-])/iu;
const MODERN_FAMILY_RE = /^oprn-(?:modern|jp|campus)$/iu;

const EAST_ASIA_ID_RE = /^(?:joseon_baram|murim_wuxia|sengoku_edo)(?:$|[_-])/iu;
const EAST_ASIA_FAMILY_RE = /^oprn-(?:joseon|murim|sengoku)$/iu;

const SCIFI_ID_RE = /^(?:sf_station|steampunk_city|cyberpunk_city|wasteland_ruins)(?:$|[_-])/iu;
const SCIFI_FAMILY_RE = /^oprn-(?:scifi|steampunk|cyberpunk|wasteland)$/iu;

const MONSTER_ID_RE = /^(?:emerald_)?monster_(?:overworld|town|interior|cave|forest|mountain|gym|center|mart|harbor|ruins|desert|snow|safari|league|lab|ship)(?:$|[_-])/iu;
const MONSTER_FAMILY_RE = /^oprn-monster/iu;

const EXCLUDED_ID_RE = /^worldmap_|^world_structures_|^easyrpg_chipset_(?:world|ship)|_snapshot$/iu;
const EXCLUDED_FAMILY_RE = /^worldmap|^reference-snapshot|^uploaded:|^unknown:/iu;

export function tilesetEraGroup(
  tilesetOrId: Pick<TilesetDef, "id" | "family" | "tileSize"> & { readonly image?: { readonly type?: string } } | string | null | undefined,
  explicitFamily?: string,
): MapEraGroupId | undefined {
  if (!tilesetOrId) return undefined;
  const id = typeof tilesetOrId === "string" ? tilesetOrId : tilesetOrId.id;
  const family = explicitFamily ?? (typeof tilesetOrId === "string" ? "" : (tilesetOrId.family ?? ""));
  const tileSize = typeof tilesetOrId === "string" ? 16 : tilesetOrId.tileSize;
  const imageType = typeof tilesetOrId === "string" ? undefined : tilesetOrId.image?.type;
  if (!id || tileSize !== 16) return undefined;
  // 사용자가 직접 업로드한 커스텀 타일셋(family 미지정)은 시대 추론·경고 대상에서 제외한다.
  if (imageType === "uploaded" && !family) return undefined;
  if (EXCLUDED_ID_RE.test(id) || (family && EXCLUDED_FAMILY_RE.test(family))) return undefined;
  if (MONSTER_ID_RE.test(id) || (family && MONSTER_FAMILY_RE.test(family))) return "monster";
  if (MODERN_ID_RE.test(id) || (family && MODERN_FAMILY_RE.test(family))) return "modern";
  if (EAST_ASIA_ID_RE.test(id) || (family && EAST_ASIA_FAMILY_RE.test(family))) return "east-asia-trad";
  if (SCIFI_ID_RE.test(id) || (family && SCIFI_FAMILY_RE.test(family))) return "scifi-steam";
  return "medieval-fantasy";
}

const ERA_EN_LABEL: Readonly<Record<MapEraGroupId, string>> = {
  modern: "modern city/campus",
  "east-asia-trad": "East Asian traditional (Joseon/wuxia/Edo)",
  "scifi-steam": "sci-fi/steampunk/wasteland",
  monster: "monster-collecting town/route",
  "medieval-fantasy": "medieval/fantasy",
};

const ERA_KO_LABEL: Readonly<Record<MapEraGroupId, string>> = {
  modern: "현대 도시·캠퍼스",
  "east-asia-trad": "동양 전통(조선·무림·전국)",
  "scifi-steam": "SF·스팀펑크·폐허",
  monster: "몬스터 수집",
  "medieval-fantasy": "중세·판타지",
};

export function tilesetEraEnglishLabel(era: MapEraGroupId | undefined): string | undefined {
  return era ? ERA_EN_LABEL[era] : undefined;
}

export function tilesetEraKoreanLabel(era: MapEraGroupId | undefined): string | undefined {
  return era ? ERA_KO_LABEL[era] : undefined;
}

/** 사용자·도구가 적은 맵 메모 정규화(제어문자·줄바꿈 정리, 빈 글은 undefined). */
export function normalizeMapNote(raw: unknown): string | undefined {
  if (typeof raw !== "string") return undefined;
  const cleaned = raw
    .replace(/[\r\n\t]+/gu, " · ")
    .replace(/\s{2,}/gu, " ")
    .trim()
    .slice(0, MAX_MAP_NOTE_CHARS);
  return cleaned.length > 0 ? cleaned : undefined;
}

/**
 * 조수가 새 장소를 처음 시공할 때 사용자 원문에서 뽑아 `map.note`에 남기는 한 줄 기획 의도.
 * 내부 시스템 표지(`[의도 메모 …]`, `[붙인 그림]`, `[선택 영역 …]`, `[되묻기 답]`)는 걷어낸다.
 */
export function extractInitialMapIntentNote(rawTask: string | undefined): string | undefined {
  if (!rawTask) return undefined;
  const userLines: string[] = [];
  for (const rawLine of rawTask.split(/\r?\n/u)) {
    const line = rawLine.trim();
    if (!line) continue;
    if (/^\[(?:의도 메모|붙인 그림|선택 영역|선택한 이벤트|되묻기 답|장르 잠금|장르 표지|이 게임의 변주|몬스터 수집 의도)/u.test(line)) break;
    if (/^##\s*사용자가 확정한/u.test(line)) continue;
    userLines.push(line.replace(/^\/(?:goal|pi)\s+/iu, "").trim());
    if (userLines.join(" · ").length >= 180) break;
  }
  return normalizeMapNote(userLines.join(" · ").slice(0, 180));
}

const ERA_MENTION_PATTERNS: readonly [MapEraGroupId, RegExp][] = [
  ["modern", /현대|도심|오피스|빌딩|편의점|아스팔트|신호등|횡단보도|지하철|자판기|캠퍼스|학교\s*교실|아파트|맨션|치킨호프|공인중개사|\bmodern\b|konbini|subway|asphalt|vending/iu],
  ["east-asia-trad", /조선|한옥|기와집|초가집|주막|관아|장독대|홍살문|무림|무협|객잔|문파|비무대|전국\s*시대|에도\s*시대|천수각|토리이|\bjoseon\b|\bhanok\b|\bgiwa\b|\bwuxia\b|\bmurim\b|\bsengoku\b|\bedo\b/iu],
  ["scifi-steam", /\bsf\b|우주\s*정거장|사이버펑크|네온\s*거리|홀로그램|에어락|스팀펑크|태엽\s*도시|황무지|포스트\s*아포칼립스|scifi|sci-fi|cyberpunk|steampunk|wasteland/iu],
  ["monster", /포켓몬|몬스터\s*수집|몬스터\s*센터|체육관\s*관장|프렌들리숍|monster[- ]collect/iu],
  ["medieval-fantasy", /버들항|포룸\s*카페|포룸|중세|판타지|대성당|예배당|성채|마법\s*학교|고딕|해적|하늘섬|사막\s*오아시스|선사\s*시대|beodeul|medieval|fantasy|cathedral|gothic|wizarding|pirate/iu],
];

/** 문장(기획 메모 또는 검색 질의)이 명시적으로 언급한 시대 그룹 집합. */
export function mentionedEraGroups(text: string | undefined): Set<MapEraGroupId> {
  const out = new Set<MapEraGroupId>();
  if (!text || !text.trim()) return out;
  for (const [era, re] of ERA_MENTION_PATTERNS) {
    if (re.test(text)) out.add(era);
  }
  return out;
}

/**
 * 대상 맵 맥락에서 후보 오브젝트의 시대·의도 적합도(0~4, 클수록 우선).
 * - 질의 자체가 특정 시대를 명시했으면(예: "기와집", "버들항 포룸 카페") 그 시대가 4점(최우선).
 * - 일반 명사 질의(예: "의자", "벤치", "가로등", "나무")면 현재 맵 칩셋/계열(3) → 같은 시대 그룹 또는 map.note에 적힌 혼합 시대(2) → 다른 시대(0).
 */
export function eraAffinityRank(params: {
  readonly mapTilesetId?: string | undefined;
  readonly mapFamily?: string | undefined;
  readonly mapEra?: MapEraGroupId | undefined;
  readonly mapNote?: string | undefined;
  readonly entryTilesetId?: string | null | undefined;
  readonly entryFamily?: string | undefined;
  readonly query?: string | undefined;
}): number {
  const entryEra = tilesetEraGroup(params.entryTilesetId ?? undefined, params.entryFamily);
  const queryEras = mentionedEraGroups(params.query);
  if (queryEras.size > 0) {
    if (entryEra && queryEras.has(entryEra)) return 4;
  }
  if (params.mapTilesetId && params.entryTilesetId === params.mapTilesetId) return 3;
  if (params.mapFamily && params.entryFamily && params.entryFamily === params.mapFamily) return 3;
  if (params.mapEra && entryEra === params.mapEra) return 2;
  const noteEras = mentionedEraGroups(params.mapNote);
  if (entryEra && noteEras.has(entryEra)) return 2;
  return 0;
}

// ---------------------------------------------------------------------------
// 비차단(에러 없음) 시대상·문화권 기본값 및 소프트 참고 유틸리티
// ---------------------------------------------------------------------------

export type InteriorStyleBucket =
  | "medieval-wood"
  | "joseon-trad"
  | "sengoku-jp"
  | "murim-cn"
  | "modern-city"
  | "jp-modern"
  | "modern-campus"
  | "wizarding"
  | "steampunk"
  | "cyberpunk";

const KIT_PREFIX_TO_TILESET: readonly [RegExp, string][] = [
  [/^(?:kit:joseon_baram\/|jb[-_])/iu, "joseon_baram"],
  [/^(?:kit:beodeul_city\/|bd[-_])/iu, "beodeul_city"],
  [/^(?:kit:modern_city\/|mc[-_])/iu, "modern_city"],
  [/^(?:kit:jp_city\/|jp[-_])/iu, "jp_city"],
  [/^(?:kit:modern_campus\/|campus[-_])/iu, "modern_campus"],
  [/^(?:kit:sengoku_edo\/|sg[-_]|se[-_])/iu, "sengoku_edo"],
  [/^(?:kit:murim_wuxia\/|mr[-_]|mw[-_])/iu, "murim_wuxia"],
  [/^(?:kit:wizarding_world\/|wz[-_])/iu, "wizarding_world"],
  [/^(?:kit:steampunk_city\/|sp[-_])/iu, "steampunk_city"],
  [/^(?:kit:cyberpunk_city\/|cp[-_])/iu, "cyberpunk_city"],
];

/** 건물/오브젝트 kitId(또는 objectId)에서 원래 소속 칩셋 ID를 추론한다. */
export function inferKitOriginTilesetId(kitId?: string | null): string | undefined {
  if (!kitId || !kitId.trim()) return undefined;
  const trimmed = kitId.trim();
  const kitMatch = /^kit:([^/]+)\//u.exec(trimmed);
  if (kitMatch?.[1]) return kitMatch[1];
  for (const [re, tsId] of KIT_PREFIX_TO_TILESET) {
    if (re.test(trimmed)) return tsId;
  }
  return undefined;
}

/** 타일셋 ID 또는 킷 원본 ID → 세부 실내/시대 버킷. 커스텀·업로드 타일셋은 undefined. */
export function interiorStyleBucketOf(
  project: Pick<Project, "tilesets">,
  tilesetId?: string | null,
): InteriorStyleBucket | undefined {
  if (!tilesetId) return undefined;
  // 읽기 전용 메타 확인 — draft.tilesets 직접 인덱싱은 매 stamp_object 호출마다
  // 지연 타일셋 전체를 structuredClone + 커밋 시 jsonEqual 시키므로 readTileset 으로 읽는다.
  const ts = readTileset(project.tilesets, tilesetId);
  if (ts?.image?.type === "uploaded" && !ts.family) return undefined;
  if (/^joseon_baram/iu.test(tilesetId) || ts?.family === "oprn-joseon") return "joseon-trad";
  if (/^sengoku_edo/iu.test(tilesetId) || ts?.family === "oprn-sengoku") return "sengoku-jp";
  if (/^murim_wuxia/iu.test(tilesetId) || ts?.family === "oprn-murim") return "murim-cn";
  if (/^jp_city/iu.test(tilesetId) || ts?.family === "oprn-jp") return "jp-modern";
  if (/^modern_campus/iu.test(tilesetId) || ts?.family === "oprn-campus") return "modern-campus";
  if (/^modern_city/iu.test(tilesetId) || ts?.family === "oprn-modern") return "modern-city";
  if (/^wizarding_world/iu.test(tilesetId) || ts?.family === "oprn-wizard") return "wizarding";
  if (/^steampunk_city/iu.test(tilesetId) || ts?.family === "oprn-steampunk") return "steampunk";
  if (/^(?:cyberpunk_city|sf_station)/iu.test(tilesetId) || ts?.family === "oprn-cyberpunk" || ts?.family === "oprn-scifi") return "cyberpunk";
  const era = tilesetEraGroup(ts ?? tilesetId);
  if (era === "medieval-fantasy") return "medieval-wood";
  return undefined;
}

export interface RecommendedInteriorGuide {
  readonly bucket: InteriorStyleBucket;
  readonly label: string;
  readonly defaultHandTileset: string;
  readonly allowedBuckets: readonly InteriorStyleBucket[];
  readonly avoidSummary: string;
  readonly toolHint: string;
}

const INTERIOR_GUIDES: Readonly<Record<InteriorStyleBucket, RecommendedInteriorGuide>> = {
  "medieval-wood": {
    bucket: "medieval-wood",
    label: "중세·판타지",
    defaultHandTileset: "atlas_biome_interior",
    allowedBuckets: ["medieval-wood", "wizarding"],
    avoidSummary: "현대(modern_city·jp_city)·일본 다다미(sengoku_edo)·SF",
    toolHint: "build_hand_interior_room(tileset:\"atlas_biome_interior\") 또는 make_place(type:\"interior\")",
  },
  "joseon-trad": {
    bucket: "joseon-trad",
    label: "전통 조선(초가·한옥)",
    defaultHandTileset: "atlas_biome_interior",
    allowedBuckets: ["joseon-trad", "medieval-wood"],
    avoidSummary: "현대(modern_city·jp_city)·일본 다다미/쇼지(sengoku_edo)·SF",
    toolHint: "조선 맵이면 link_joseon_interior(또는 소박한 목조 atlas_biome_interior) — 일본 다다미(sengoku_edo)나 현대 실내(modern_city)는 쓰지 않는다",
  },
  "sengoku-jp": {
    bucket: "sengoku-jp",
    label: "전국·에도 일본",
    defaultHandTileset: "sengoku_edo",
    allowedBuckets: ["sengoku-jp"],
    avoidSummary: "현대 도시(modern_city)·서양 중세·SF",
    toolHint: "build_hand_interior_room(tileset:\"sengoku_edo\")",
  },
  "murim-cn": {
    bucket: "murim-cn",
    label: "무림 강호",
    defaultHandTileset: "murim_wuxia",
    allowedBuckets: ["murim-cn", "medieval-wood"],
    avoidSummary: "현대(modern_city·jp_city)·SF",
    toolHint: "build_hand_interior_room(tileset:\"murim_wuxia\")",
  },
  "modern-city": {
    bucket: "modern-city",
    label: "현대 도시",
    defaultHandTileset: "modern_city",
    allowedBuckets: ["modern-city", "jp-modern", "modern-campus"],
    avoidSummary: "중세 목조(atlas_biome_interior)·초가집·전국 다다미",
    toolHint: "build_hand_interior_room(tileset:\"modern_city\")",
  },
  "jp-modern": {
    bucket: "jp-modern",
    label: "일본 현대 주택·거리",
    defaultHandTileset: "jp_city",
    allowedBuckets: ["jp-modern", "modern-city", "modern-campus"],
    avoidSummary: "서양 중세(atlas_biome_interior)·SF",
    toolHint: "build_hand_interior_room(tileset:\"jp_city\")",
  },
  "modern-campus": {
    bucket: "modern-campus",
    label: "현대 학교·캠퍼스",
    defaultHandTileset: "modern_campus",
    allowedBuckets: ["modern-campus", "modern-city", "jp-modern"],
    avoidSummary: "중세 목조·초가집·SF",
    toolHint: "build_hand_interior_room(tileset:\"modern_campus\")",
  },
  wizarding: {
    bucket: "wizarding",
    label: "마법 학교",
    defaultHandTileset: "wizarding_world",
    allowedBuckets: ["wizarding", "medieval-wood"],
    avoidSummary: "현대 오피스(modern_city)·SF",
    toolHint: "build_hand_interior_room(tileset:\"wizarding_world\")",
  },
  steampunk: {
    bucket: "steampunk",
    label: "스팀펑크",
    defaultHandTileset: "steampunk_city",
    allowedBuckets: ["steampunk", "medieval-wood"],
    avoidSummary: "현대 편의점·일본 다다미",
    toolHint: "build_hand_interior_room(tileset:\"steampunk_city\")",
  },
  cyberpunk: {
    bucket: "cyberpunk",
    label: "사이버펑크·SF",
    defaultHandTileset: "cyberpunk_city",
    allowedBuckets: ["cyberpunk", "modern-city"],
    avoidSummary: "중세 목조·초가집·전통 한옥",
    toolHint: "build_hand_interior_room(tileset:\"cyberpunk_city\")",
  },
};

const EXPLICIT_STYLE_OVERRIDE_PATTERNS: readonly [InteriorStyleBucket, RegExp, string][] = [
  ["cyberpunk", /사이버펑크|최첨단|미래\s*도시|SF|우주\s*정거장|네온\s*연구소|cyberpunk|sci-fi/iu, "사이버펑크·SF(cyberpunk_city)"],
  ["steampunk", /스팀펑크|태엽|증기\s*기관|steampunk/iu, "스팀펑크(steampunk_city)"],
  ["modern-campus", /현대\s*학교|대학교|캠퍼스|고등학교\s*교실|중학교\s*교실|modern_campus/iu, "현대 학교(modern_campus)"],
  ["jp-modern", /일본\s*현대|도쿄|일본\s*단독주택|일본\s*아파트|일본풍\s*상점|jp_city/iu, "일본 현대(jp_city)"],
  ["modern-city", /현대식|현대적|현대\s*도시|현대\s*연구실|연구실|오피스|사무실|편의점|백화점|현대\s*카페|병원|클리닉|modern_city/iu, "현대 도시(modern_city)"],
  ["sengoku-jp", /전국\s*시대|에도\s*시대|일본\s*전통|다다미|화실|료칸|천수각|sengoku_edo/iu, "전국·에도 일본(sengoku_edo)"],
  ["murim-cn", /무림|무협|객잔|문파|강호|murim_wuxia/iu, "무림 강호(murim_wuxia)"],
  ["joseon-trad", /조선|한옥|기와집|초가집|주막|관아|장독대|joseon_baram/iu, "전통 조선(joseon_baram / 소박한 목조 실내)"],
  ["wizarding", /마법\s*학교|호그와트|wizarding_world/iu, "마법 학교(wizarding_world)"],
];

const NEGATION_AFTER_RE = /^(?:풍|식|적)?(?:\s*(?:스타일|양식|분위기|느낌|실내|내부|오브젝트|소품|가구|칩셋))?(?:이|가|은|는|을|를|으로|로)?\s*(?:아니|아닌|아님|않|말고|제외|금지|빼고|쓰지|넣지|없이|대신|피해)/u;
const NEGATION_BEFORE_RE = /(?:no|not|without|avoid|instead\s+of)\s+$/iu;

function hasPositiveStyleMention(instruction: string, re: RegExp): boolean {
  const flags = re.flags.includes("g") ? re.flags : `${re.flags}g`;
  const globalRe = new RegExp(re.source, flags);
  let match: RegExpExecArray | null;
  while ((match = globalRe.exec(instruction)) !== null) {
    const start = match.index;
    const end = start + match[0].length;
    const before = instruction.slice(Math.max(0, start - 20), start);
    const after = instruction.slice(end, end + 18);
    if (NEGATION_BEFORE_RE.test(before) || NEGATION_AFTER_RE.test(after)) continue;
    return true;
  }
  return false;
}

/** 사용자 지시문에 명시된 타 시대/문화권 오버라이드 버킷을 감지한다. 부정 표현("현대식이 아닌 …")은 제외한다. */
export function detectExplicitInteriorOverrides(instruction?: string | null): { bucket: InteriorStyleBucket; label: string }[] {
  if (!instruction || !instruction.trim()) return [];
  const found: { bucket: InteriorStyleBucket; label: string }[] = [];
  for (const [bucket, re, label] of EXPLICIT_STYLE_OVERRIDE_PATTERNS) {
    if (hasPositiveStyleMention(instruction, re) && !found.some((f) => f.bucket === bucket)) {
      found.push({ bucket, label });
    }
  }
  return found;
}

/** 외부 맵 + 선택된 건물 킷 기준으로 가장 자연스러운 시대·실내 가이드를 계산한다. */
export function resolveRecommendedInteriorGuide(
  project: Pick<Project, "tilesets">,
  exteriorTilesetId?: string | null,
  houseKitIds: readonly (string | null | undefined)[] = [],
): RecommendedInteriorGuide | undefined {
  if (exteriorTilesetId) {
    const extTs = readTileset(project.tilesets, exteriorTilesetId);
    if (extTs?.image?.type === "uploaded" && !extTs.family) return undefined;
  }
  for (const kid of houseKitIds) {
    const originTs = inferKitOriginTilesetId(kid);
    const houseBucket = interiorStyleBucketOf(project, originTs);
    if (houseBucket) return INTERIOR_GUIDES[houseBucket];
  }
  const mapBucket = interiorStyleBucketOf(project, exteriorTilesetId);
  return mapBucket ? INTERIOR_GUIDES[mapBucket] : undefined;
}

/**
 * 선택 영역 스냅샷에 넣을 1줄 시대·화풍 기준 안내를 만든다.
 * 하드 차단이 아니라 첫 턴 나침반 역할이며, 커스텀/업로드 타일셋에는 간섭하지 않는다.
 */
export function formatEraGuidanceLine(
  project: Pick<Project, "tilesets" | "maps">,
  mapId: string,
  houseKitIds: readonly (string | null | undefined)[],
  instruction: string,
): string | null {
  const map = readMap(project.maps, mapId);
  if (!map) return null;
  const guide = resolveRecommendedInteriorGuide(project, map.tilesetId, houseKitIds);
  if (!guide) return null;

  const overrides = detectExplicitInteriorOverrides(instruction);
  const crossOverrides = overrides.filter((o) => !guide.allowedBuckets.includes(o.bucket));

  // 사용자가 명시적으로 다른 시대를 지시한 경우(예: 초가집 안을 최첨단 현대 연구실로)
  if (crossOverrides.length > 0) {
    const wanted = crossOverrides.map((o) => o.label).join(", ");
    return `- 시대·화풍 예외(사용자 명시): 기본 배경은 ${guide.label}(${map.tilesetId})이지만 사용자가 명시적으로 ${wanted} 스타일을 요청했으므로 요청한 시대 칩셋·소품을 그대로 사용한다.`;
  }

  // 사용자가 "초가집"을 요청한 중세 맵(beodeul_city)이라면 일본 다다미(sengoku_edo)나 현대 실내로 새지 않게 명확히 안내
  const asksThatch = /초가집|초가/u.test(instruction);
  if (asksThatch && guide.bucket === "medieval-wood") {
    return `- 시대·화풍 기준: 이 맵은 ${guide.label}(${map.tilesetId})이며 초가집은 전통 농가 양식이다 — 소품은 같은 시대(${map.tilesetId}/전통 목조)를 우선 고르고, 실내를 만들 때는 소박한 목조 실내(build_hand_interior_room(tileset:"atlas_biome_interior") 또는 make_place(type:"interior"))를 사용한다(현대 modern_city·jp_city 및 일본 다다미 sengoku_edo 혼용 지양).`;
  }

  const mapBucket = interiorStyleBucketOf(project, map.tilesetId);
  const houseNote = mapBucket && mapBucket !== guide.bucket ? `(선택 건물 기준: ${guide.label})` : "";
  return `- 시대·화풍 기준: 이 맵은 ${guide.label}(${map.tilesetId})${houseNote} — 사용자가 다른 시대를 지정하지 않았으므로 소품·건물은 같은 시대를 우선 고르고, 실내를 새로 만들 때는 ${guide.toolHint} 를 사용한다(${guide.avoidSummary} 혼용 지양).`;
}

/**
 * 비차단(절대 throw 안 함) 실내-외부 시대 불일치 소프트 참고 메모.
 * 커스텀 타일셋이거나 시대가 어울리면 null 을 반환한다.
 */
export function describeEraDriftWarning(
  project: Pick<Project, "tilesets">,
  exteriorTilesetId: string | null | undefined,
  interiorTilesetId: string | null | undefined,
  houseKitId?: string | null,
  explicitHintText?: string | null,
): string | null {
  const guide = resolveRecommendedInteriorGuide(project, exteriorTilesetId, houseKitId ? [houseKitId] : []);
  const intBucket = interiorStyleBucketOf(project, interiorTilesetId);
  if (!guide || !intBucket) return null;
  if (guide.allowedBuckets.includes(intBucket)) return null;
  // 실내 이름/메모 자체에 해당 시대가 명시되어 있으면 의도된 크로스오버로 보고 경고하지 않는다.
  if (explicitHintText) {
    const overrides = detectExplicitInteriorOverrides(explicitHintText);
    if (overrides.some((o) => o.bucket === intBucket || INTERIOR_GUIDES[o.bucket].allowedBuckets.includes(intBucket))) {
      return null;
    }
  }
  const intLabel = INTERIOR_GUIDES[intBucket].label;
  return `⚠ 시대 참고: 바깥 건물/맵은 ${guide.label}(${houseKitId || exteriorTilesetId})인데 실내 칩셋은 ${intLabel}(${interiorTilesetId})입니다. 사용자가 의도한 이종 스타일이 아니라면 ${guide.toolHint} 로 시대를 맞추세요.`;
}

/**
 * 비차단(절대 throw 안 함) 맵-오브젝트 시대 불일치 소프트 참고 메모.
 */
export function describeObjectEraDriftWarning(
  project: Pick<Project, "tilesets">,
  mapTilesetId: string | null | undefined,
  objectTilesetId: string | null | undefined,
  objectName: string,
): string | null {
  const mapBucket = interiorStyleBucketOf(project, mapTilesetId);
  const objBucket = interiorStyleBucketOf(project, objectTilesetId);
  if (!mapBucket || !objBucket) return null;
  const mapGuide = INTERIOR_GUIDES[mapBucket];
  if (mapGuide.allowedBuckets.includes(objBucket)) return null;
  // 전통 초가/한옥을 중세 판타지 마을에 놓는 경우는 흔한 자연 교체라 과도한 경고를 피한다(현대·SF·일본 다다미 혼용만 짚는다).
  if (mapBucket === "medieval-wood" && objBucket === "joseon-trad") return null;
  const objLabel = INTERIOR_GUIDES[objBucket].label;
  return `⚠ 시대 참고: 이 맵은 ${mapGuide.label}(${mapTilesetId})인데 배치한 「${objectName}」은(는) ${objLabel}(${objectTilesetId}) 계열입니다. 사용자가 명시한 타 시대 연출이 아니라면 같은 시대 오브젝트로 교체를 권장합니다.`;
}
