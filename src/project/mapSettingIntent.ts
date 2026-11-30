// 맵별 시대·분위기 그룹 및 처음 기획 의도(map.note) 해석.
//
// 원칙:
//  - 구형 약한 모델용 하드 차단은 두지 않는다 — 사용자가 명시한 이종 건물·소품(예: 현대 거리에 한옥 기와집·버들항 카페)은 언제든 자유롭게 놓을 수 있다.
//  - 대신 각 맵의 기본 칩셋 시대와 처음 기획 메모(map.note)를 프롬프트와 카탈로그 정렬의 **기본 나침반**으로 삼아,
//    사용자가 순수 현대 맵을 기획한 뒤 「벤치랑 가로등 놓아 줘」처럼 일반 명사만 말했을 때 중세/판타지 소품으로 빗나가지 않게 유도한다.
import type { TilesetDef } from "./types";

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

const SCIFI_ID_RE = /^(?:sf_station|steampunk_city|wasteland_ruins)(?:$|[_-])/iu;
const SCIFI_FAMILY_RE = /^oprn-(?:scifi|steampunk|wasteland)$/iu;

const MONSTER_ID_RE = /^(?:emerald_)?monster_(?:overworld|town|interior|cave|forest|mountain|gym|center|mart|harbor|ruins|desert|snow|safari|league|lab|ship)(?:$|[_-])/iu;
const MONSTER_FAMILY_RE = /^oprn-monster/iu;

const EXCLUDED_ID_RE = /^worldmap_|^world_structures_|^easyrpg_chipset_(?:world|ship)|_snapshot$/iu;
const EXCLUDED_FAMILY_RE = /^worldmap|^reference-snapshot/iu;

export function tilesetEraGroup(
  tilesetOrId: Pick<TilesetDef, "id" | "family" | "tileSize"> | string | null | undefined,
  explicitFamily?: string,
): MapEraGroupId | undefined {
  if (!tilesetOrId) return undefined;
  const id = typeof tilesetOrId === "string" ? tilesetOrId : tilesetOrId.id;
  const family = explicitFamily ?? (typeof tilesetOrId === "string" ? "" : (tilesetOrId.family ?? ""));
  const tileSize = typeof tilesetOrId === "string" ? 16 : tilesetOrId.tileSize;
  if (!id || tileSize !== 16) return undefined;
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
