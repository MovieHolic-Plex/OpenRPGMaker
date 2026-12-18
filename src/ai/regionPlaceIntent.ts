// ai/regionPlaceIntent.ts
// 영역 지시 문장 → 장소 레시피 종류(build_region_place 의 kind). 정규식 없이 명시적 토큰 테이블로 판정한다.
export type RegionPlaceKind =
  | "shop" | "weapon_shop" | "smithy" | "inn" | "tavern" | "house" | "chapel" | "bakery" | "pharmacy"
  | "warehouse" | "stable" | "school" | "guard_post" | "windmill" | "lighthouse"
  | "bridge" | "gate" | "farm" | "market" | "forest"
  | "dungeon_entrance" | "cave_entrance";

interface PlaceRule {
  readonly kind: RegionPlaceKind;
  readonly tokens: readonly string[];
  readonly guarded?: { readonly token: string; readonly disallowPrev: readonly string[] };
}

const RULES: readonly PlaceRule[] = [
  { kind: "dungeon_entrance", tokens: ["던전", "지하묘지", "카타콤", "미궁입구", "지하감옥"] },
  { kind: "cave_entrance", tokens: ["동굴", "광산입구", "굴입구"] },
  { kind: "weapon_shop", tokens: ["무기점", "무기상", "방어구점", "갑옷가게"] },
  { kind: "smithy", tokens: ["대장간", "대장장이"] },
  { kind: "inn", tokens: ["여관", "숙소", "여인숙", "객잔", "민박"] },
  { kind: "tavern", tokens: ["주점", "술집", "선술집", "주막"] },
  { kind: "chapel", tokens: ["교회", "성당", "예배당", "신전"] },
  { kind: "bakery", tokens: ["빵집", "제과점", "베이커리"] },
  { kind: "pharmacy", tokens: ["약방", "약국", "약초상", "약재상"] },
  { kind: "warehouse", tokens: ["창고", "곡간", "헛간"] },
  { kind: "stable", tokens: ["마구간", "외양간", "마차고"] },
  { kind: "school", tokens: ["학교", "서당", "학당", "교실", "학원"] },
  { kind: "guard_post", tokens: ["초소", "경비소", "초막", "병영", "검문소"] },
  { kind: "windmill", tokens: ["풍차", "방앗간"] },
  { kind: "lighthouse", tokens: ["등대"] },
  { kind: "gate", tokens: ["성문", "성문루", "관문", "성벽"] },
  // 「사다리」는 다리가 아니다. 「텃밭·꽃밭 놓아 줘」는 소품 하나라 농장 통짜 레시피로 보내지 않는다.
  { kind: "bridge", tokens: ["교량"], guarded: { token: "다리", disallowPrev: ["사"] } },
  { kind: "farm", tokens: ["농장", "포도원", "과수원", "농사"], guarded: { token: "밭", disallowPrev: ["꽃", "텃"] } },
  { kind: "market", tokens: ["시장", "장터", "장마당"] },
  // 「나무 심어 줘」는 나무 한두 그루라 장소가 아니다 — 숲·수풀·삼림만 숲 레시피로.
  { kind: "forest", tokens: ["숲", "수풀", "삼림"] },
  { kind: "shop", tokens: ["상점", "가게", "도구점", "잡화점", "만물상", "상회", "매점"] },
  { kind: "house", tokens: ["주택", "민가", "오두막", "살림집"], guarded: { token: "집", disallowPrev: ["빵", "모"] } },
];

/** 결과 카드 「고치기」 가 보내는 지시의 머리 — 경고 글에 장소 낱말·짓는 말이 있어도 장소를 다시 짓는 지시가 아니다. */
export const REGION_FIX_PREFIX = "[고치기]";

const BUILD_VERBS = ["만들", "지어", "짓", "세워", "세우", "깔아", "깔", "놓아", "놔", "넣어", "두어", "둬", "채워", "배치", "조성", "추가", "생기게", "하나"] as const;
const MODIFY_OR_REPLACE_VERBS = ["바꿔", "바꾸", "교체", "변경", "갈아", "대체", "대신", "고쳐", "고치", "수정", "리모델", "다듬", "꾸며", "꾸미", "가꿔", "가꾸", "철거", "지워", "없애", "치워", "밀고", "헐고"] as const;
const SPECIFIC_HOUSE_STYLES = ["초가", "기와", "한옥", "목조", "통나무", "오두막", "산장", "텐트", "천막", "유리", "벽돌", "현대", "일본", "무림", "고딕", "스팀펑크", "사이버", "초암", "농가"] as const;
const LOCATIVE_BASES = ["건너편", "맞은편", "근처", "주변", "주위", "둘레", "마당", "앞", "뒤", "옆"] as const;
const LOCATIVE_PARTICLES = ["에서", "으로", "에", "로", "을", "를", "도", "의", "쪽", ""] as const;

function stripSpaces(text: string): string {
  let out = "";
  for (const ch of text) {
    if (ch > " " && ch !== "\u00a0" && ch !== "\u3000") out += ch;
  }
  return out;
}

function splitWhitespace(text: string): string[] {
  const words: string[] = [];
  let cur = "";
  for (const ch of text) {
    if (ch <= " " || ch === "\u00a0" || ch === "\u3000") {
      if (cur) { words.push(cur); cur = ""; }
    } else {
      cur += ch;
    }
  }
  if (cur) words.push(cur);
  return words;
}

function isPureLocativeWord(word: string): boolean {
  for (const base of LOCATIVE_BASES) {
    if (!word.startsWith(base)) continue;
    const tail = word.slice(base.length);
    if ((LOCATIVE_PARTICLES as readonly string[]).includes(tail)) return true;
  }
  return false;
}

function endsWithLocativeSuffix(word: string): boolean {
  for (const base of LOCATIVE_BASES) {
    for (const particle of LOCATIVE_PARTICLES) {
      const suffix = base + particle;
      if (word.length > suffix.length && word.endsWith(suffix)) return true;
    }
  }
  return false;
}

/** 위치 기준점으로만 쓰인 장소 구절(「상점 앞에」「여관 옆에」「집 주변을」)을 제거한다. */
function stripLandmarkLocatives(text: string): string {
  const words = splitWhitespace(text);
  const kept: string[] = [];
  for (let i = 0; i < words.length; i += 1) {
    const w = words[i]!;
    if (i + 1 < words.length && isPureLocativeWord(words[i + 1]!)) {
      i += 1;
      continue;
    }
    if (endsWithLocativeSuffix(w)) continue;
    kept.push(w);
  }
  return kept.join(" ");
}

function hasGuardedToken(flat: string, token: string, disallowPrev: readonly string[]): boolean {
  let from = 0;
  while (from <= flat.length - token.length) {
    const at = flat.indexOf(token, from);
    if (at < 0) return false;
    const prev = at > 0 ? flat[at - 1]! : "";
    if (!disallowPrev.includes(prev)) return true;
    from = at + 1;
  }
  return false;
}

/** 문장에 나온 장소 종류. 맞는 것이 없으면 null. */
export function regionPlaceKindFromText(text: string): RegionPlaceKind | null {
  const flat = stripSpaces(text);
  for (const rule of RULES) {
    if (rule.tokens.some((tok) => flat.includes(tok))) return rule.kind;
    if (rule.guarded && hasGuardedToken(flat, rule.guarded.token, rule.guarded.disallowPrev)) return rule.kind;
  }
  return null;
}

/** 「여기 상점 만들어 줘」처럼 장소를 짓는 지시면 그 종류. 교체/수정/주변 꾸미기/특정 양식 지정이면 null. */
export function regionPlaceRequest(text: string): RegionPlaceKind | null {
  const trimmed = text.trimStart();
  if (trimmed.startsWith(REGION_FIX_PREFIX) || trimmed.startsWith("[대상 구역]")) return null;
  if (MODIFY_OR_REPLACE_VERBS.some((v) => trimmed.includes(v))) return null;
  const withoutLandmark = stripLandmarkLocatives(trimmed);
  const kind = regionPlaceKindFromText(withoutLandmark);
  if (kind === "house" && SPECIFIC_HOUSE_STYLES.some((s) => withoutLandmark.includes(s))) return null;
  const flat = stripSpaces(withoutLandmark);
  return kind && BUILD_VERBS.some((v) => flat.includes(v)) ? kind : null;
}
