import {
  applyCharsetLabelOverrides,
  CHARSET_SEMANTICS,
  type CharsetAge,
  type CharsetGender,
  type CharsetSemanticEntry,
} from "@/assets/charsetSemantics";
import type { CharsetLabelOverride } from "@/project/types";
import { sharedCharacterSemantics } from '@/project/sharedCharacters';
import { GIANT_BOSS_CHARSET_SEMANTICS } from "@/assets/giantBossCharsets";
import { GIANT_AIRSHIP_CHARSET_SEMANTICS } from "@/assets/giantAirshipCharsets";

type CharsetCategory = "actor" | "animal" | "monster" | "object" | "people" | "vehicle" | "pose";

interface QueryIntent {
  readonly genders: ReadonlySet<Exclude<CharsetGender, "none">>;
  readonly ages: ReadonlySet<CharsetAge>;
  readonly tags: ReadonlySet<string>;
  readonly categories: ReadonlySet<CharsetCategory>;
}

export interface NpcGraphicMatch {
  readonly entry: CharsetSemanticEntry;
  readonly score: number;
}

const LEGACY_CATEGORY_ALIASES: ReadonlyMap<string, CharsetCategory> = new Map([
  ["actor", "actor"],
  ["hero", "actor"],
  ["영웅", "actor"],
  ["주인공", "actor"],
  ["animal", "animal"],
  ["동물", "animal"],
  ["monster", "monster"],
  ["enemy", "monster"],
  ["몬스터", "monster"],
  ["적", "monster"],
  ["object", "object"],
  ["오브젝트", "object"],
  ["사물", "object"],
  ["people", "people"],
  ["npc", "people"],
  ["human", "people"],
  ["villager", "people"],
  ["사람", "people"],
  ["주민", "people"],
  ["마을 사람", "people"],
  ["vehicle", "vehicle"],
  ["vehicles", "vehicle"],
  ["탈것", "vehicle"],
]);

const SYNONYMS: readonly {
  readonly terms: readonly string[];
  readonly gender?: Exclude<CharsetGender, "none">;
  readonly age?: CharsetAge;
  readonly tags?: readonly string[];
  readonly category?: CharsetCategory;
}[] = [
  // 할멈·할매·할미·할배: 이름에 붙는 흔한 부름말(«오르텐 할멈») — 모르면 질의가 0건이라 고르는 쪽이 아무 사람이나 세웠다(2026-11-12 r1s-fun: 할멈이 왕 칩).
  { terms: ["old woman", "elder woman", "할머니", "노파", "할멈", "할매", "할미"], gender: "female", age: "elder", tags: ["할머니", "노인", "여성"] },
  { terms: ["old man", "elder man", "할아버지", "노인 남성", "할배"], gender: "male", age: "elder", tags: ["노인", "남성"] },
  { terms: ["아줌마", "아주머니", "주부", "housewife"], gender: "female", age: "middle", tags: ["여성", "중년"] },
  { terms: ["아저씨"], gender: "male", age: "middle", tags: ["남성", "중년"] },
  { terms: ["소녀", "girl"], gender: "female", age: "child", tags: ["소녀", "아이", "어린이"] },
  { terms: ["소년", "boy"], gender: "male", age: "child", tags: ["소년", "아이", "어린이"] },
  { terms: ["여자", "여성", "woman", "female"], gender: "female", tags: ["여성"] },
  { terms: ["남자", "남성", "man", "male"], gender: "male", tags: ["남성"] },
  { terms: ["아이", "어린이", "kid", "child"], age: "child", tags: ["아이", "어린이"] },
  { terms: ["청년", "젊은", "youth", "young"], age: "youth", tags: ["청년"] },
  { terms: ["중년", "middle aged", "middle-aged"], age: "middle", tags: ["중년"] },
  { terms: ["노인", "늙은", "elder", "old", "aged"], age: "elder", tags: ["노인"] },
  { terms: ["merchant", "shopkeeper", "vendor", "peddler", "상인", "행상인", "여관 주인", "여관주인"], tags: ["상인", "행상인", "여관", "여관주인"] },
  { terms: ["herbalist", "약초상", "약초사", "약초꾼"], tags: ["약초", "약초사", "약초꾼"] },
  { terms: ["apothecary", "약사", "약제사"], tags: ["약제사", "약초"] },
  { terms: ["alchemist", "연금술사", "연금사"], tags: ["연금술사", "연금술", "연금사"] },
  { terms: ["item shop", "general store", "도구상", "도구점", "만물상"], tags: ["도구점", "만물상"] },
  { terms: ["weapon shop", "weaponsmith", "무기상", "무기점"], tags: ["무기점", "대장장이"] },
  { terms: ["armor shop", "armorsmith", "방어구상", "방어구점", "갑옷상", "갑옷점"], tags: ["방어구", "방어구점", "갑옷", "방패", "대장장이"] },
  { terms: ["blacksmith", "smith", "대장장이", "대장간"], tags: ["대장장이", "모루", "망치"] },
  { terms: ["florist", "flower seller", "꽃집", "꽃장수", "꽃가게", "플로리스트"], tags: ["꽃집", "꽃바구니", "꽃장수", "정원사"] },
  { terms: ["fisherman", "fisher", "sailor", "어부", "낚시꾼", "뱃사람", "선원"], tags: ["어부", "선원", "항구", "포구", "낚시"] },
  { terms: ["bard", "minstrel", "musician", "음유시인", "악사", "가수"], tags: ["음유시인", "악사", "류트", "하프", "가수"] },
  { terms: ["soldier", "guard", "sentry", "gatekeeper", "병사", "경비", "경비병", "문지기"], tags: ["병사", "경비병", "근위대장", "보초"] },
  { terms: ["knight", "paladin", "templar", "기사", "성기사", "여기사", "성전사"], tags: ["기사", "성기사", "여기사", "성전사"] },
  { terms: ["priest", "cleric", "priestess", "bishop", "사제", "성직자", "성녀", "클레릭", "대주교"], tags: ["사제", "성직자", "성녀", "클레릭", "대주교", "수녀"] },
  { terms: ["nun", "수녀"], tags: ["수녀", "수도원", "성녀"] },
  { terms: ["monk", "martial artist", "승려", "수도승", "무도가", "권법가"], tags: ["승려", "수도승", "무도가", "권법가"] },
  { terms: ["wizard", "mage", "sorcerer", "sorceress", "마법사", "마도사"], tags: ["마법사", "마도사", "마녀"] },
  { terms: ["witch", "마녀"], tags: ["마녀", "마법사"] },
  { terms: ["king", "국왕"], tags: ["왕", "국왕"] },
  { terms: ["queen", "여왕", "왕비"], tags: ["여왕", "왕비"] },
  { terms: ["prince", "왕자", "왕세자"], tags: ["왕자", "왕세자"] },
  { terms: ["princess", "공주", "왕녀"], tags: ["공주", "왕녀"] },
  { terms: ["mayor", "chief", "headman", "촌장", "이장", "장로"], tags: ["촌장", "장로", "원로", "이장"] },
  { terms: ["chef", "cook", "요리사", "주방장", "셰프"], tags: ["요리사", "주방장", "셰프"] },
  { terms: ["baker", "빵집", "제빵사"], tags: ["빵집", "제빵사"] },
  { terms: ["receptionist", "접수원", "길드 접수원"], tags: ["접수원", "길드"] },
  { terms: ["waitress", "barmaid", "bartender", "웨이트리스", "바텐더", "주점"], tags: ["웨이트리스", "주점", "여관", "여관주인"] },
  { terms: ["librarian", "사서"], tags: ["사서", "도서관"] },
  { terms: ["professor", "scholar", "researcher", "교수", "박사", "학자", "연구원"], tags: ["교수", "박사", "학자", "연구원", "노학자"] },
  { terms: ["teacher", "tutor", "선생", "선생님", "교사"], tags: ["선생", "교사", "교수"] },
  { terms: ["student", "pupil", "학생", "여학생", "남학생"], tags: ["학생", "여학생", "남학생", "우등생"] },
  { terms: ["doctor", "healer", "nurse", "medic", "의사", "치료사", "간호사"], tags: ["의사", "치료사", "간호사", "약제사"] },
  { terms: ["pirate", "corsair", "해적", "선장", "함장", "제독"], tags: ["해적", "선장", "함장", "제독"] },
  { terms: ["butler", "집사"], tags: ["집사"] },
  { terms: ["maid", "메이드", "하녀"], tags: ["메이드", "하녀"] },
  { terms: ["thief", "rogue", "assassin", "도적", "암살자", "자객", "의적"], tags: ["도적", "암살", "자객", "의적"] },
  { terms: ["archer", "ranger", "hunter", "궁수", "레인저", "사냥꾼"], tags: ["궁수", "레인저", "사냥꾼"] },
  { terms: ["necromancer", "사령술사", "네크로맨서"], tags: ["사령술사", "강령술사"] },
  { terms: ["miner", "광부"], tags: ["광부", "탄광"] },
  { terms: ["farmer", "농부", "농사"], tags: ["농부", "농사"] },
  { terms: ["carpenter", "shipwright", "목수"], tags: ["목수", "조선소"] },
  { terms: ["dancer", "무희", "댄서"], tags: ["무희", "댄서"] },
  { terms: ["druid", "드루이드"], tags: ["드루이드"] },
  { terms: ["jester", "clown", "광대"], tags: ["광대"] },
  { terms: ["detective", "sleuth", "탐정", "명탐정"], tags: ["탐정", "명탐정"] },
  { terms: ["astrologer", "점성술사", "점쟁이"], tags: ["점성술사", "점쟁이"] },
  { terms: ["summoner", "소환사"], tags: ["소환사"] },
  { terms: ["noble", "aristocrat", "lord", "vizier", "귀족", "영주", "재상"], tags: ["귀족", "재상", "영주", "신사"] },
  { terms: ["trainer", "트레이너", "관장"], tags: ["트레이너", "관장"] },
  { terms: ["zombie", "좀비", "감염자"], tags: ["좀비", "감염자"] },
  { terms: ["skeleton", "해골", "스켈레톤"], tags: ["해골", "스켈레톤"] },
  { terms: ["vampire", "뱀파이어"], tags: ["뱀파이어"] },
  { terms: ["golem", "골렘"], tags: ["골렘"] },
  { terms: ["warrior", "fighter", "전사"], tags: ["전사"] },
  { terms: ["villager", "resident", "주민"], category: "people", tags: ["주민"] },
  // 현대 역할 낱말(2026-10-30 asst-parity 마왕 편의점): 「회사원」「행인」이 0건이라 조수가 행인 칩을 세 번 고쳐 불렀다(opus·terra 둘 다).
  // 현대 칩 태그(직장인·정장·점원·앞치마)를 가리키게 한다. 판타지 칩에는 이 태그가 없어 판타지 결과를 바꾸지 않는다.
  { terms: ["회사원", "직장인", "샐러리맨", "office worker", "businessman", "salaryman"], tags: ["직장인", "정장", "회사"] },
  { terms: ["점원", "알바", "아르바이트", "계산원", "clerk", "cashier"], tags: ["점원", "직원", "앞치마"] },
  { terms: ["행인", "passerby", "pedestrian", "지나가는 사람"], category: "people", tags: ["행인"] },
  { terms: ["actor", "hero", "영웅", "주인공"], category: "actor" },
  { terms: ["animal", "동물"], category: "animal" },
  { terms: ["monster", "enemy", "몬스터", "적"], category: "monster" },
  { terms: ["undead", "언데드", "망자"], tags: ["언데드", "좀비", "해골", "미라", "강시", "밴시", "구울"] },
  { terms: ["giant boss", "undead boss", "거대 보스", "언데드 보스", "대보스", "3x3 보스"], tags: ["거대보스", "3x3보스"] },
  { terms: ["archlich", "lich", "리치", "대군주", "리치 대군주"], tags: ["리치", "대군주", "사령술사"] },
  { terms: ["bone dragon", "skeletal dragon", "해골 드래곤", "본 드래곤", "골룡"], tags: ["해골드래곤", "골룡", "해골 용"] },
  { terms: ["abomination", "누더기 괴수", "시체 괴수", "어보미네이션"], tags: ["시체괴수", "누더기괴수", "어보미네이션"] },
  { terms: ["death knight", "deathlord", "데스나이트", "죽음의 기사", "사령 기마왕", "기마왕"], tags: ["기마왕", "데스나이트", "죽음의기사"] },
];

const DEFAULT_CATEGORY_ORDER: readonly CharsetCategory[] = ["people", "actor", "animal", "monster", "object", "vehicle", "pose"];

/** 포즈 전용 시트(ActorPoses1~40, 320슬롯)는 일반 걷기 캐릭터 검색에 섞이지 않고, 포즈·동작을 찾을 때만 노출한다. */
const POSE_QUERY_RE = /포즈|pose|actor[-_ ]?poses|잠자는|수면|누워|앉기|앉아|착석|수영|헤엄|낚시|채광|벌목|사다리|등반|무릎|만세|기도|독서|팔짱|들기|운반|밀기|춤|류트|베기|찌르기|점프|웅크|은신|잠입|껴안|포옹|손잡|기절|부상|쓰러|채집|호미|물주기|망치질|sleep|sit|swim|fish|mine|chop|climb|emote|hurt|gather/iu;

function normalizeQuery(query: string): string {
  return query.trim().toLowerCase().replace(/\s+/g, " ");
}

function englishTokens(normalized: string): ReadonlySet<string> {
  return new Set(normalized.match(/[a-z0-9]+/g) ?? []);
}

function hasTerm(normalized: string, tokens: ReadonlySet<string>, term: string): boolean {
  const normalizedTerm = normalizeQuery(term);
  if (!normalizedTerm) return false;
  if (/^[a-z0-9-]+(?: [a-z0-9-]+)*$/.test(normalizedTerm)) {
    const words = normalizedTerm.split(" ");
    if (words.length === 1) return tokens.has(words[0] as string);
    return normalized.includes(normalizedTerm);
  }
  return normalized.includes(normalizedTerm);
}

function textureShortKey(textureKey: string): string {
  return textureKey.replace(/^tex_easyrpg_charset_/, "");
}

/** CT·FF6풍 영웅 칩(Heroes1~) — 주인공·동료 후보로 먼저 보여 준다. */
function isHeroesEntry(entry: CharsetSemanticEntry): boolean {
  return entry.textureKey.startsWith("tex_oprn_charset_heroes");
}

/** 영웅·주인공 질의에서 Heroes 칩이 RTP Actor 칩보다 앞에 오게 하는 가산점(순위 점수 1 미만의 index 보정보다 훨씬 크다). */
const HEROES_FIRST_BONUS = 150;

function categoryOf(entry: CharsetSemanticEntry): CharsetCategory {
  if (entry.spriteType === 'uploaded') return entry.tags.includes('몬스터') ? 'monster' : entry.tags.includes('동물') ? 'animal' : 'people';
  if (entry.textureKey.startsWith('tex_oprn_charset_actor_poses')) return 'pose';
  if (entry.textureKey.startsWith('tex_scarloxy_charset_people') || entry.textureKey.startsWith('tex_oprn_charset_scarloxy_people')) return 'people';
  // 현대 연애 칩(Modern1~3)은 전부 사람이다. 이게 빠지면 "villager"/"npc" 같은 일반 질의가 0건이 된다.
  if (entry.textureKey.startsWith('tex_oprn_charset_modern')) return 'people';
  // 판타지 직업·마을 인물 칩(FantasyPeople1~, 200종)도 전부 사람이다 — 빠지면 「object」로 떨어져 일반 주민(villager) 질의에 나오지 않는다.
  if (entry.textureKey.startsWith('tex_oprn_charset_fantasy_people')) return 'people';
  // 마법 학교 칩(Wizarding1~5): 사람 30종은 people, 마법 생물 5종(부엉이·맨드레이크·개구리)은 animal.
  if (entry.textureKey.startsWith('tex_oprn_charset_wizarding')) return entry.gender === 'none' ? 'animal' : 'people';
  // CT·FF6풍 영웅 칩(Heroes1)은 주인공·동료 칩이다 — "hero"/"actor"/"주인공" 같은 일반 질의에 RTP Actor 와 같은 분류로 나와야 한다.
  // 전엔 아래에서 「object」로 떨어져 한 번도 검색되지 않았다(jrpg-real-1 J02).
  if (isHeroesEntry(entry)) return 'actor';
  if (entry.textureKey.startsWith('tex_farming_charset_')) return 'animal';
  if (entry.textureKey.startsWith('tex_oprn_charset_undead') || entry.textureKey.startsWith('tex_oprn_boss_charset_')) return 'monster';
  if (entry.textureKey.startsWith('tex_oprn_giant_airship')) return 'vehicle';
  const shortKey = textureShortKey(entry.textureKey);
  const base = shortKey.replace(/\d+$/, "");
  if (base === "vehicles") return "vehicle";
  if (base === "vehicle") return "vehicle";
  if (base === "actor" || base === "animal" || base === "monster" || base === "object" || base === "people") return base;
  return "object";
}

function directPackMatches(normalized: string, catalog: readonly CharsetSemanticEntry[]): NpcGraphicMatch[] | null {
  const packRules: readonly [RegExp, string][] = [
    [/^heroes(\d*)$/u, "tex_oprn_charset_heroes"],
    [/^fantasy[-_ ]?people(\d*)$/u, "tex_oprn_charset_fantasy_people"],
    [/^scarloxy(?:[-_ ]?people)?(\d*)$/u, "tex_oprn_charset_scarloxy_people"],
    [/^wizarding(\d*)$/u, "tex_oprn_charset_wizarding"],
    [/^modern(\d*)$/u, "tex_oprn_charset_modern"],
    [/^undead[-_ ]?boss(\d*)$/u, "tex_oprn_boss_charset_undead"],
    [/^undead(\d*)$/u, "tex_oprn_charset_undead"],
    [/^actor[-_ ]?poses(\d*)$/u, "tex_oprn_charset_actor_poses"],
  ];
  for (const [re, prefix] of packRules) {
    const m = re.exec(normalized);
    if (!m) continue;
    const num = m[1];
    const hits = num
      ? catalog.filter((entry) => entry.textureKey === `${prefix}${num}`)
      : catalog.filter((entry) => entry.textureKey.startsWith(prefix));
    if (hits.length > 0) return hits.map((entry, index) => ({ entry, score: 1000 - index / 1000 }));
  }
  return null;
}

function directTextureAlias(normalized: string, catalog: readonly CharsetSemanticEntry[]): string | null {
  for (const entry of catalog) {
    const shortKey = textureShortKey(entry.textureKey).toLowerCase();
    if (normalized === entry.textureKey.toLowerCase()) return entry.textureKey;
    // "animal" is the whole category, not just the RTP Animal.png sheet.
    if (!LEGACY_CATEGORY_ALIASES.has(normalized) && normalized === shortKey) return entry.textureKey;
  }
  return null;
}

function intentFromQuery(normalized: string): QueryIntent {
  const tokens = englishTokens(normalized);
  const genders = new Set<Exclude<CharsetGender, "none">>();
  const ages = new Set<CharsetAge>();
  const tags = new Set<string>();
  const categories = new Set<CharsetCategory>();
  for (const synonym of SYNONYMS) {
    if (!synonym.terms.some((term) => hasTerm(normalized, tokens, term))) continue;
    if (synonym.gender) genders.add(synonym.gender);
    if (synonym.age) ages.add(synonym.age);
    if (synonym.category) categories.add(synonym.category);
    for (const tag of synonym.tags ?? []) tags.add(tag);
  }
  return { genders, ages, tags, categories };
}

/**
 * 글(역할·이름·외형 낱말)에서 읽힌 성별·나이 — 하나로만 읽힐 때(«남자아이» 처럼 둘이 겹치지 않을 때). 칩을 고르는 쪽이 «그 사람에게 맞는 칩»을 가릴 때 쓴다.
 * 검색(queryNpcGraphics)과 같은 낱말 표를 본다 — 고르는 쪽이 낱말 표를 따로 갖지 않는다.
 */
export function npcGraphicIntent(text: string): { readonly gender?: Exclude<CharsetGender, "none">; readonly age?: CharsetAge } {
  const intent = intentFromQuery(normalizeQuery(text));
  return { ...(intent.genders.size === 1 ? { gender: [...intent.genders][0]! } : {}), ...(intent.ages.size === 1 ? { age: [...intent.ages][0]! } : {}) };
}

/**
 * 글에서 성별·나이로 읽힌 낱말만 추린 질의(«오르텐 할멈» → «할멈»). 이름이 섞인 글은 통째로 물으면 0건이다 — 고르는 쪽이 이것으로 한 번 더 묻는다.
 * 읽힌 낱말이 없으면 undefined.
 */
export function npcGraphicPersonQuery(text: string): string | undefined {
  const normalized = normalizeQuery(text), tokens = englishTokens(normalized);
  const words: string[] = [];
  for (const synonym of SYNONYMS) {
    if (!synonym.gender && !synonym.age) continue;
    const term = synonym.terms.find((t) => hasTerm(normalized, tokens, t));
    if (term && !words.includes(term)) words.push(term);
  }
  return words.length ? words.join(" ") : undefined;
}

/**
 * 글에서 성별·나이로 읽힌 낱말을 덜어 낸 나머지 질의(«female zombie» → «zombie», «늙은 해골 병사» → «해골 병사»).
 * 몬스터·언데드 칩은 성별이 `none` 이고 나이가 없어 성별·나이 낱말이 섞인 질의로는 `satisfiesIntent` 에서 걸러진다 — 적을 고르는 쪽이 본체 낱말만으로 다시 물을 때 쓴다.
 */
export function npcGraphicWithoutPersonTerms(text: string): string | undefined {
  const base = normalizeQuery(text);
  let out = ` ${base} `;
  const terms = SYNONYMS
    .filter((s) => s.gender || s.age)
    .flatMap((s) => s.terms.map((t) => normalizeQuery(t)))
    .sort((a, b) => b.length - a.length);
  for (const term of terms) {
    if (!term) continue;
    if (/^[a-z0-9-]+(?: [a-z0-9-]+)*$/.test(term)) {
      out = out.replace(new RegExp(`(?<![a-z0-9-])${term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?![a-z0-9-])`, "g"), " ");
    } else {
      out = out.split(term).join(" ");
    }
  }
  const trimmed = out.trim().replace(/\s+/g, " ");
  return trimmed && trimmed !== base ? trimmed : undefined;
}

/** 성별·나이만 가리키는 낱말(낱말 표의 성별·나이 줄의 낱말·꼬리표)과 «주민», 시트 갈래 낱말(«주인공») — 칩의 차림을 가리키지 않는다. */
const PERSON_ONLY_WORDS: ReadonlySet<string> = new Set(["주민", ...SYNONYMS.filter((s) => s.gender || s.age || s.category === "actor").flatMap((s) => [...s.terms, ...(s.tags ?? [])]).map((t) => normalizeQuery(t))]);
/** 머리 꼬리표(«금발» · «파란머리») — 몸의 생김새이지 차림이 아니다. */
const HAIR_TAG = /머리$|^(금|흑|백|은)발$/u;

/** 칩의 «차림» 꼬리표 — 성별·나이 낱말과 «주민», 칩 이름을 옮긴 첫 칸을 뺀 것(왕관·메이드·기사·토끼·상인…). */
function costumeTags(entry: CharsetSemanticEntry): string[] {
  // 꼬리표 첫 칸은 칩 이름을 그대로 옮긴 것이다(«청년 남성» · «어린 소녀») — 그 한 칸만 뺀다. 이름이 곧 차림인 칩(왕·수녀·하녀)은 같은 낱말이 뒤에 한 번 더 있다.
  const label = normalizeQuery(entry.label);
  return entry.tags.map((t) => normalizeQuery(t)).filter((t, i) => t && !(i === 0 && t === label) && !PERSON_ONLY_WORDS.has(t) && !HAIR_TAG.test(t));
}

/** 그냥 사람 칩인가 — «주민» 꼬리표가 붙었거나 차림 꼬리표가 하나도 없다(노파 = 노인·여성·할머니뿐). */
export function npcGraphicIsPlain(entry: CharsetSemanticEntry): boolean {
  return entry.tags.includes("주민") || costumeTags(entry).length === 0;
}

/** 글에서 성별·나이 낱말을 뺀 낱말 — 그 사람의 일·차림을 말하는 낱말(«젊은 어부» → 어부). */
function describingTerms(text: string): string[] {
  return normalizeQuery(text).split(" ").filter((term) => !!term && !PERSON_ONLY_WORDS.has(term));
}

/**
 * 글이 이 칩을 이름으로 불렀는가 — 일·차림을 말하는 낱말이 모두 칩 이름에 있다(«젊은 어부» ↔ «어부 · 파란 줄무늬», «경찰관 제복» ↔ «경찰관 · 남색 제복»).
 * 꼬리표로만 걸린 칩(«점원» ↔ «상인 · 분홍 앞치마»)은 이름으로 부른 것이 아니다. 고르는 쪽은 이름으로 부른 칩을 다른 화풍이어도 그대로 쓴다.
 */
export function npcGraphicLabelNamedBy(text: string, entry: CharsetSemanticEntry): boolean {
  const terms = describingTerms(text), label = normalizeQuery(entry.label);
  return terms.length > 0 && terms.every((term) => label.includes(term));
}

/**
 * 이 글이 가리키는 사람의 모습 — 지금 걸린 잠금(장르·사람 칩 계열)과 상관없이 표 전체에서 읽는다. 이 게임이 그 칩을 못 써도 «어떤 사람인가» 는 표가 안다
 * («순경» = 남자 경찰관 칩, «어부» = 남자). label = 글의 낱말을 모두 가진 칩이 있을 때 그 칩의 이름. 성별·나이는 앞선 칩 다섯이 한목소리일 때만.
 * 일·차림 낱말이 없는 글(«노인»)은 undefined — 성별·나이는 글이 이미 말했다.
 */
type WantedLook = { readonly label?: string; readonly chips?: readonly CharsetSemanticEntry[]; readonly gender?: Exclude<CharsetGender, "none">; readonly age?: CharsetAge };
/** 표 전체를 두 번 훑는 값이라(낱말 하나에 수십 ms) 같은 글은 다시 재지 않는다 — 덮어쓴 이름표가 없을 때만. */
const wantedLookMemo = new Map<string, WantedLook | undefined>();
export function npcGraphicWantedLook(text: string, overrides?: readonly CharsetLabelOverride[]): WantedLook | undefined {
  if (!describingTerms(text).length) return undefined;
  if (!overrides?.length && wantedLookMemo.has(text)) return wantedLookMemo.get(text);
  const look = readWantedLook(text, overrides);
  if (!overrides?.length) { if (wantedLookMemo.size > 500) wantedLookMemo.clear(); wantedLookMemo.set(text, look); }
  return look;
}
function readWantedLook(text: string, overrides?: readonly CharsetLabelOverride[]): WantedLook | undefined {
  return withNpcGraphicCatalogFilter(undefined, () => {
    const whole = findNpcGraphicMatches(text, overrides, true).filter((m) => { const c = categoryOf(m.entry); return c === "people" || c === "actor"; });
    const near = (whole.length ? whole : findNpcGraphicMatches(text, overrides).filter((m) => { const c = categoryOf(m.entry); return c === "people" || c === "actor"; })).slice(0, 5);
    if (!near.length) return undefined;
    const same = <T,>(values: readonly (T | undefined)[]): T | undefined => (values.every((v) => v !== undefined && v === values[0]) ? values[0] : undefined);
    const gender = same(near.map((m) => (m.entry.gender === "none" ? undefined : m.entry.gender)));
    const age = same(near.map((m) => m.entry.age));
    return { ...(whole.length ? { label: whole[0]!.entry.label, chips: whole.slice(0, 12).map((m) => m.entry) } : {}), ...(gender ? { gender } : {}), ...(age ? { age } : {}) };
  });
}

/**
 * 글이 이 칩의 차림을 짚었는가 — 낱말 표의 역할 줄(«사제» → 성직자)로 읽혔거나, 성별·나이 낱말이 아닌 낱말이 차림 꼬리표에 걸린다.
 * «상인 여자» 는 토끼 귀 여성을 짚지 않는다(«여자» 는 성별일 뿐) — 고르는 쪽이 말하지 않은 차림의 칩을 뒤로 미는 데 쓴다. 한 글자 낱말은 꼬리표와 같을 때만(«왕» ≠ «여왕»).
 */
export function npcGraphicNamedBy(text: string, entry: CharsetSemanticEntry): boolean {
  const traits = costumeTags(entry);
  const normalized = normalizeQuery(text);
  const intent = intentFromQuery(normalized);
  if (traits.some((t) => intent.tags.has(t))) return true;
  return normalized.split(" ").some((term) => !!term && !PERSON_ONLY_WORDS.has(term)
    && traits.some((t) => t === term || (term.length >= 2 && t.includes(term)) || (t.length >= 2 && term.includes(t))));
}

/** 부분 문자열 우연 일치 제외 쌍(예: 「석상」이 보석 상인 「보석상」에 걸리지 않게). */
const FALSE_PARTIAL_COMPOUNDS: ReadonlyMap<string, readonly string[]> = new Map([
  ["석상", ["보석상"]],
]);

function partialIncludes(haystack: string, needle: string): boolean {
  if (!haystack.includes(needle)) return false;
  const masked = FALSE_PARTIAL_COMPOUNDS.get(needle);
  if (!masked) return true;
  let cleaned = haystack;
  for (const compound of masked) cleaned = cleaned.split(compound).join(" ");
  return cleaned.includes(needle);
}

function textMatchScore(term: string, entry: CharsetSemanticEntry): number {
  const normalized = normalizeQuery(term);
  if (!normalized) return 0;
  const label = entry.label.toLowerCase();
  // 한 글자 낱말은 부분 일치를 주지 않는다 — 「용」이 「청년 용사」를, 「돌」이 「떠돌이 검객」을, 「왕」이 「여왕」을
  // 고르던 원인이다(2026-09-27 전수 조사). 한 글자는 라벨 낱말·태그와 정확히 같을 때만 맞는다.
  const partial = normalized.length >= 2;
  const labelWords = label.split(/[\s()（）·,/]+/u).filter(Boolean);
  let score = 0;
  if (label === normalized) score += 120;
  else if (labelWords.includes(normalized) || (partial && partialIncludes(label, normalized))) score += 55;
  for (const tag of entry.tags) {
    const tagLower = tag.toLowerCase();
    if (tagLower === normalized) score += 45;
    else if (partial && partialIncludes(tagLower, normalized)) score += 20;
  }
  if (entry.appearance && appearanceHits(normalized, entry.appearance)) score += 12;
  return score;
}

/**
 * 외형 문장(그림을 보고 적은 머리·옷·색)에서 찾는다. 색 낱말은 한 글자(흰·검은)거나 말이 달라(하얀·새하얀·백색) 그대로는 안 맞는다 —
 * 「하얀 드레스」 질의가 0건이라 조수가 이름 비슷한 분홍 드레스 공주를 골랐다(2026-10-25 심사 J41). 색은 같은 무리 낱말이면 맞는다.
 */
const COLOUR_GROUPS: readonly (readonly string[])[] = [
  ["흰", "하얀", "새하얀", "흰색", "하양", "백색", "white"],
  ["검은", "까만", "새까만", "검정", "흑색", "black"],
  ["빨간", "붉은", "빨강", "적색", "red"],
  ["파란", "푸른", "파랑", "청색", "blue"],
  ["노란", "노랑", "황색", "yellow"],
  ["초록", "녹색", "연두", "green"],
  ["분홍", "핑크", "pink"],
  ["보라", "자주", "자줏빛", "purple"],
  ["갈색", "밤색", "brown"],
  ["회색", "잿빛", "grey", "gray"],
  ["금발", "노란 머리", "blonde"],
];
export function colourGroupOf(word: string): readonly string[] | undefined {
  const w = word.toLowerCase();
  return COLOUR_GROUPS.find((group) => group.includes(w));
}
function appearanceHits(term: string, appearance: string): boolean {
  const text = appearance.toLowerCase();
  const words = text.split(/[\s,.·()/]+/u).filter(Boolean);
  const group = colourGroupOf(term);
  if (group) return group.some((colour) => colour.length >= 2 ? text.includes(colour) : words.some((word) => word === colour || word.startsWith(colour)));
  return term.length >= 2 ? partialIncludes(text, term) : words.includes(term);
}

/** 질의에서 성별·나이·분류 의도로 읽힌 낱말 — satisfiesIntent 가 직접 거르므로 라벨에 없어도 맞은 것으로 친다.
 * 태그만 있는 역할 동의어(약초상·상인·연금술사 등)는 satisfiesIntent 가 거르지 않으므로 여기에 넣지 않는다. */
function intentWords(normalized: string): ReadonlySet<string> {
  const tokens = englishTokens(normalized);
  const words = new Set<string>();
  for (const synonym of SYNONYMS) {
    if (!synonym.gender && !synonym.age && !synonym.category) continue;
    for (const term of synonym.terms) {
      if (hasTerm(normalized, tokens, term)) normalizeQuery(term).split(" ").forEach((word) => words.add(word));
    }
  }
  return words;
}

/** 역할 동의어(태그만 있는 항목)로 읽힌 낱말 → 그 낱말이 가리키는 태그 목록. */
function roleSynonymTagsForTerm(normalized: string): ReadonlyMap<string, readonly string[]> {
  const tokens = englishTokens(normalized);
  const map = new Map<string, string[]>();
  for (const synonym of SYNONYMS) {
    if (synonym.gender || synonym.age || synonym.category || !synonym.tags?.length) continue;
    for (const term of synonym.terms) {
      if (!hasTerm(normalized, tokens, term)) continue;
      for (const word of normalizeQuery(term).split(" ")) {
        const list = map.get(word) ?? [];
        for (const tag of synonym.tags) if (!list.includes(tag)) list.push(tag);
        map.set(word, list);
      }
    }
  }
  return map;
}

function termScoreForEntry(term: string, entry: CharsetSemanticEntry, roleTags: ReadonlyMap<string, readonly string[]>): number {
  const direct = textMatchScore(term, entry);
  if (direct > 0) return direct;
  const tags = roleTags.get(term);
  if (!tags) return 0;
  let best = 0;
  for (const tag of tags) best = Math.max(best, textMatchScore(tag, entry));
  return best;
}

function tagScore(tags: ReadonlySet<string>, entry: CharsetSemanticEntry): number {
  let score = 0;
  for (const tag of tags) {
    score += textMatchScore(tag, entry);
  }
  return score;
}

function satisfiesIntent(entry: CharsetSemanticEntry, intent: QueryIntent): boolean {
  if (intent.genders.size > 0) {
    if (entry.gender === undefined || entry.gender === "none" || !intent.genders.has(entry.gender)) return false;
  }
  if (intent.ages.size > 0) {
    if (entry.age === undefined || !intent.ages.has(entry.age)) return false;
  }
  if (intent.categories.size > 0 && !intent.categories.has(categoryOf(entry))) return false;
  return true;
}

function intentScore(entry: CharsetSemanticEntry, intent: QueryIntent): number {
  let score = 0;
  if (entry.gender && entry.gender !== "none" && intent.genders.has(entry.gender)) score += 90;
  if (entry.age && intent.ages.has(entry.age)) score += 90;
  if (intent.categories.has(categoryOf(entry))) score += 45;
  if (intent.categories.has("actor") && isHeroesEntry(entry)) score += HEROES_FIRST_BONUS;
  score += tagScore(intent.tags, entry);
  return score;
}

/**
 * 장르 잠금(캐릭터 칩) 중 조수 도구 실행이 걷는 동안만 켜지는 카탈로그 필터. 켜져 있으면 허용 칩만 검색·기본 선택에 나온다.
 * 동기 실행 구간에서만 쓴다(try/finally 로 되돌린다) — 중간에 await 하는 비동기 도구에는 걸지 않는다.
 */
let activeCatalogFilter: ((entry: CharsetSemanticEntry) => boolean) | undefined;

export function withNpcGraphicCatalogFilter<T>(filter: ((entry: CharsetSemanticEntry) => boolean) | undefined, run: () => T): T {
  const previous = activeCatalogFilter;
  activeCatalogFilter = filter;
  try { return run(); } finally { activeCatalogFilter = previous; }
}

/** 지금 장르 잠금이 그림 검색을 허용 칩으로 좁히고 있는가(검색 실패 안내 문구가 갈린다). */
export function npcGraphicCatalogIsFiltered(): boolean {
  return activeCatalogFilter !== undefined;
}

function catalogFor(overrides?: readonly CharsetLabelOverride[]): readonly CharsetSemanticEntry[] {
  const all = applyCharsetLabelOverrides([...CHARSET_SEMANTICS, ...GIANT_BOSS_CHARSET_SEMANTICS, ...GIANT_AIRSHIP_CHARSET_SEMANTICS, ...sharedCharacterSemantics()], overrides);
  return activeCatalogFilter ? all.filter(activeCatalogFilter) : all;
}

/**
 * 역할·성별·나이 동의어 확장(한/영 공통) — 얼굴·초상 검색(searchFacesets)도 같은 낱말 표를 써서
 * 영어 질의("blacksmith", "merchant", "knight", "old woman")나 역할 별칭이 한국어 라벨 초상을 빠뜨리지 않게 한다.
 */
export function expandCharsetQuerySynonyms(term: string): readonly string[] {
  const normalized = normalizeQuery(term);
  if (!normalized) return [];
  const tokens = englishTokens(normalized);
  const out = new Set<string>([normalized]);
  for (const synonym of SYNONYMS) {
    if (!synonym.terms.some((candidate) => hasTerm(normalized, tokens, candidate))) continue;
    for (const tag of synonym.tags ?? []) out.add(normalizeQuery(tag));
  }
  return [...out];
}

function exactAliasMatches(normalized: string, catalog: readonly CharsetSemanticEntry[]): NpcGraphicMatch[] | null {
  const pack = directPackMatches(normalized, catalog);
  if (pack) return pack;
  const textureKey = directTextureAlias(normalized, catalog);
  if (textureKey) {
    return catalog
      .filter((entry) => entry.textureKey === textureKey)
      .map((entry, index) => ({ entry, score: 1000 - index / 1000 }));
  }
  const category = LEGACY_CATEGORY_ALIASES.get(normalized);
  if (!category) return null;
  const intent = intentFromQuery(normalized);
  return catalog
    .filter((entry) => categoryOf(entry) === category)
    .map((entry, index) => ({ entry, score: 700 + intentScore(entry, intent) - index / 10000 + (category === "actor" && isHeroesEntry(entry) ? HEROES_FIRST_BONUS : 0) }))
    .sort((a, b) => b.score - a.score);
}

function defaultNpcGraphics(catalog: readonly CharsetSemanticEntry[] = CHARSET_SEMANTICS): NpcGraphicMatch[] {
  // 포즈 전용 시트(ActorPoses 320슬롯)는 기본 인물 목록에 섞지 않는다(포즈 질의 시에만 노출).
  const walkable = catalog.filter((entry) => categoryOf(entry) !== "pose");
  const byCategory = new Map(DEFAULT_CATEGORY_ORDER.map((category, index) => [category, index]));
  // 기본 브라우징(query:"" / "*")에서 구 RTP people1~3 만 상위 20칸을 채우지 않도록 FantasyPeople 과 RTP 주민을 교차 배치한다.
  // 사용자가 프로젝트에 넣은 char-gen-v2 · 스토어 · 업로드 캐릭터(spriteType:"uploaded")는 번들보다 맨 앞에 둔다.
  const fpOrder = new Map<string, number>();
  const rtpPeopleOrder = new Map<string, number>();
  let fpCount = 0;
  let rtpCount = 0;
  for (const entry of walkable) {
    const k = `${entry.textureKey}#${entry.characterIndex}`;
    if (entry.spriteType === "uploaded") continue;
    if (entry.textureKey.startsWith("tex_oprn_charset_fantasy_people")) fpOrder.set(k, fpCount++);
    else if (entry.textureKey.startsWith("tex_easyrpg_charset_people")) rtpPeopleOrder.set(k, rtpCount++);
  }
  return walkable
    .map((entry, index) => {
      if (entry.spriteType === "uploaded") {
        return {
          entry,
          score: 120 - index / 100000,
        };
      }
      const cat = categoryOf(entry);
      const k = `${entry.textureKey}#${entry.characterIndex}`;
      let order = index;
      if (cat === "people") {
        const fpIdx = fpOrder.get(k);
        const rtpIdx = rtpPeopleOrder.get(k);
        if (fpIdx !== undefined) order = fpIdx * 2;
        else if (rtpIdx !== undefined) order = rtpIdx * 2 + 1;
        else order = 1000 + index;
      }
      return {
        entry,
        score: 100 - (byCategory.get(cat) ?? 99) * 10 - order / 100000,
      };
    })
    .sort((a, b) => b.score - a.score);
}

/**
 * Complete semantic matches; resource pagination must not lose entries after 100.
 * whole: 모든 낱말이 맞는 칸만(고르기). 목록·검색은 끄고 부른다 — 그때는 다 맞는 칸이 없으면 가장 가까운 칸을 준다(아래).
 */
export function findNpcGraphicMatches(
  query: string | undefined,
  overrides?: readonly CharsetLabelOverride[],
  whole = false,
): NpcGraphicMatch[] {
  const fullCatalog = catalogFor(overrides);
  const normalized = normalizeQuery(query ?? "");
  if (!normalized || normalized === "*" || normalized === "all" || normalized === "전체") {
    return defaultNpcGraphics(fullCatalog);
  }
  const exactAlias = exactAliasMatches(normalized, fullCatalog);
  if (exactAlias) return exactAlias;

  // 포즈 전용 시트(ActorPoses1~40, 320슬롯)는 포즈·동작 낱말이 있거나 라벨이 정확히 일치할 때(사용자 라벨 덮어쓰기 등)만 포함한다 —
  // 일반 역할 검색("대장장이", "기사", "어부", "연금술사")의 상위 20칸 중 8칸을 포즈 시트가 차지하던 결함 방지.
  const catalog = POSE_QUERY_RE.test(normalized)
    ? fullCatalog
    : fullCatalog.filter((entry) => categoryOf(entry) !== "pose" || entry.label.toLowerCase() === normalized);

  // 라벨과 글자 그대로 같은 칸은 최우선(2000점)으로 올리되, 같은 낱말에 맞는 다른 팩 후보(FantasyPeople·Undead·Scarloxy·Wizarding)를
  // 버리지 않고 뒤에 이어 붙인다 — 이전에는 "좀비"→1건(Undead 16종 숨김), "왕"/"수녀"/"집사"/"교수"→1건으로 잘렸다.
  const exactLabel = catalog.filter((entry) => entry.label.toLowerCase() === normalized);
  const exactKeys = new Set(exactLabel.map((entry) => `${entry.textureKey}#${entry.characterIndex}`));
  const exactMatches: NpcGraphicMatch[] = exactLabel
    .map((entry, index) => ({ entry, score: 2000 + (entry.spriteType === "uploaded" ? 50 : 0) - index / 1000 }))
    .sort((a, b) => b.score - a.score);

  const intent = intentFromQuery(normalized);
  const queryTerms = normalized.split(/\s+/).filter((term) => term.length > 0);
  const intentTerms = intentWords(normalized);
  const roleTags = roleSynonymTagsForTerm(normalized);
  const termHitsEntry = (term: string, entry: CharsetSemanticEntry): boolean =>
    intentTerms.has(term) || termScoreForEntry(term, entry, roleTags) > 0;
  const strict = catalog
    .filter((entry) => !exactKeys.has(`${entry.textureKey}#${entry.characterIndex}`))
    .map((entry) => {
      if (!satisfiesIntent(entry, intent)) return { entry, score: 0 };
      // 여러 낱말 질의는 낱말마다 이 칸을 가리켜야 한다. 하나만 맞아도 채택하면 「고양이 석상」이 살아 있는
      // 고양이가, 「강철 문」이 나무 문이 된다(2026-09-27 전수 조사). 성별·나이 같은 의도 낱말은 위에서 걸렀다.
      if (queryTerms.length > 1 && !queryTerms.every((term) => termHitsEntry(term, entry))) return { entry, score: 0 };
      const wholeTextScore = textMatchScore(normalized, entry);
      const splitTextScore = wholeTextScore > 0 ? 0 : queryTerms.reduce((sum, term) => sum + textMatchScore(term, entry), 0);
      const baseScore = intentScore(entry, intent) + wholeTextScore + splitTextScore;
      // 프로젝트에 직접 넣은 char-gen-v2·스토어·업로드 캐릭터가 조건에 맞으면 일반 번들 기본값보다 앞에 세운다.
      return { entry, score: baseScore > 0 ? baseScore + (entry.spriteType === "uploaded" ? 60 : 0) : 0 };
    })
    .filter((match) => match.score > 0)
    .sort((a, b) => b.score - a.score);
  const combined = [...exactMatches, ...strict];
  if (combined.length > 0 || queryTerms.length < 2 || whole) return combined;
  // 모든 낱말을 가진 칸이 없으면 «가장 많은 낱말이 맞는 칸»을 준다(성별·나이 의도는 그대로 지킨다) — 목록·검색에만. 보는 쪽이 안 맞은 낱말(unmatchedNpcGraphicTerms)을 읽고 고른다.
  // 왜(2026-10-25 심사 J66): 「하얀 드레스 여자 유령」이 0건이라 조수가 「유령」 한 낱말로 다시 찾아 만화풍 흰 시트 유령을
  // 하얀 드레스 여자 자리에 놓았다 — 판정자 눈에 고무 오리였다. 의도 낱말이 아닌 낱말이 하나는 맞아야 한다.
  // 고르기(pickNpcGraphic · resolveNpcGraphic)는 이 칸들을 받지 않는다: 같은 함수를 타던 동안 graphic:{query:"고양이 석상"} 이 살아 있는 고양이로,
  // 「나무 통」 이 나무 보물상자로 조용히 섰다(2026-11-15 — 2026-09-27 전수 조사의 못 placementMatchingAudit 이 그때부터 빨갰다).
  const nonSynonymTerms = queryTerms.filter((term) => !intentTerms.has(term) && !roleTags.has(term));
  const described = nonSynonymTerms.length > 0 ? nonSynonymTerms : queryTerms.filter((term) => !intentTerms.has(term));
  return catalog
    .map((entry) => {
      if (!satisfiesIntent(entry, intent)) return { entry, score: 0 };
      const hits = described.filter((term) => termScoreForEntry(term, entry, roleTags) > 0);
      if (hits.length === 0) return { entry, score: 0 };
      return { entry, score: hits.length * 100 + intentScore(entry, intent) + hits.reduce((sum, term) => sum + termScoreForEntry(term, entry, roleTags), 0) + (entry.spriteType === "uploaded" ? 60 : 0) };
    })
    .filter((match) => match.score > 0)
    .sort((a, b) => b.score - a.score);
}

/** 질의 낱말 중 이 칸이 가리키지 않는 것(부분 일치로 고른 칸이면 비어 있지 않다). 성별·나이 의도 낱말은 맞은 것으로 친다. */
export function unmatchedNpcGraphicTerms(query: string, entry: CharsetSemanticEntry): string[] {
  const normalized = normalizeQuery(query);
  const intentTerms = intentWords(normalized);
  const roleTags = roleSynonymTagsForTerm(normalized);
  return normalized.split(/\s+/).filter((term) => term && !intentTerms.has(term) && termScoreForEntry(term, entry, roleTags) <= 0);
}

/**
 * 고르기가 거절한 질의에 가장 가까운 칸과 그 칸에 없는 낱말 — 거절 글에 붙여 모델이 어느 낱말이 안 맞았는지 읽게 한다(모델이 읽는 글이라 영어).
 * 가까운 칸도 없으면 빈 글.
 */
export function npcGraphicMissNote(query: string, overrides?: readonly CharsetLabelOverride[]): string {
  const near = findNpcGraphicMatches(query, overrides)[0]?.entry;
  const missing = near ? unmatchedNpcGraphicTerms(query, near) : [];
  return near && missing.length ? ` No chip has every word: the closest, "${near.label}", lacks "${missing.join('", "')}".` : "";
}

/** 사람(여자·소녀·부인…)이 유령인 인물 — 사람 칩에 반투명 빛(blendMode add)으로 그린다. 시트 유령 몬스터 칩이 아니다. */
export const GHOST_WORDS = /유령|귀신|원령|망령|혼령|ghost|phantom|spirit/iu;
export const PERSON_WORDS = /여자|여성|남자|남성|소녀|소년|아이|아가씨|부인|아주머니|할머니|할아버지|노인|신부|하녀|메이드|언니|누나|엄마|어머니|아버지|사람|woman|girl|boy|man|lady|bride|maid/iu;

export function queryNpcGraphics(query: string | undefined, limit = 20, overrides?: readonly CharsetLabelOverride[]): NpcGraphicMatch[] {
  const cappedLimit = Math.max(1, Math.min(100, Math.floor(limit)));
  return findNpcGraphicMatches(query, overrides).slice(0, cappedLimit);
}

export function resolveNpcGraphic(
  query: string,
  overrides?: readonly CharsetLabelOverride[],
): CharsetSemanticEntry | null {
  // 모든 낱말이 맞는 칸만 — 없는 그림을 가장 가까운 칸으로 바꾸지 않는다(findNpcGraphicMatches 의 whole).
  return findNpcGraphicMatches(query, overrides, true)[0]?.entry ?? null;
}

export type NpcGraphicPickOptions = {
  /** 맵에 이미 쓴 textureKey#characterIndex — 가능하면 피한다. */
  readonly avoidKeys?: ReadonlySet<string>;
  /** 안정 샘플링용 시드 (이름+좌표 등). 없으면 1등 고정. */
  readonly seed?: string;
  /** 시드 샘플 시 top-K 후보 (기본 8). */
  readonly sampleTopK?: number;
  readonly overrides?: readonly CharsetLabelOverride[];
};

export function charsetGraphicKey(entry: Pick<CharsetSemanticEntry, "textureKey" | "characterIndex">): string {
  return `${entry.textureKey}#${entry.characterIndex}`;
}

function hashSeed(seed: string): number {
  let h = 2166136261;
  for (let i = 0; i < seed.length; i += 1) {
    h ^= seed.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

/** 일반 주민 별칭 — 1등 고정이면 전부 people1#0으로 몰린다. */
export function isGenericNpcGraphicQuery(query: string): boolean {
  const n = normalizeQuery(query);
  return n === "villager" || n === "npc" || n === "human" || n === "people"
    || n === "사람" || n === "주민" || n === "마을 사람";
}

/**
 * 맵 내 중복을 피하고, 일반 query(+seed)면 top-K에서 안정 샘플한다.
 * 구체 역할(상인/기사…)은 1등 유지 + avoid만 적용.
 */
export function pickNpcGraphic(query: string, options: NpcGraphicPickOptions = {}): CharsetSemanticEntry | null {
  const topK = Math.max(1, Math.min(24, options.sampleTopK ?? 8));
  const poolLimit = Math.max(topK, 16);
  // 모든 낱말이 맞는 칸만 — 없으면 null 이고 부르는 쪽이 거절하거나 제 기본 그림으로 선다(가까운 칸은 목록·검색이 안 맞은 낱말과 함께 보인다).
  let matches = findNpcGraphicMatches(query, options.overrides, true).slice(0, poolLimit);
  if (matches.length === 0) return null;

  const avoid = options.avoidKeys;
  if (avoid && avoid.size > 0) {
    // 라벨이 질의와 정확히 같은 칸이 있으면 그 칸들 안에서만 피한다 — 맵에 왕이 이미 있다고 「왕」 요청에
    // 여왕을 주면 안 된다(2026-09-27 전수 조사). 같은 그림을 두 번 쓰는 편이 다른 인물로 바꾸는 것보다 낫다.
    const wanted = normalizeQuery(query);
    const exact = matches.filter((m) => m.entry.label.toLowerCase() === wanted);
    const pool = exact.length > 0 ? exact : matches;
    const filtered = pool.filter((m) => !avoid.has(charsetGraphicKey(m.entry)));
    if (filtered.length > 0) matches = filtered;
    else if (exact.length > 0) matches = exact;
  }

  const generic = isGenericNpcGraphicQuery(query);
  if (!generic || !options.seed) return matches[0]!.entry;

  const pool = matches.slice(0, Math.min(topK, matches.length));
  const idx = hashSeed(options.seed) % pool.length;
  return pool[idx]!.entry;
}

export function npcGraphicExampleLabels(limit = 12): string[] {
  return (activeCatalogFilter ? defaultNpcGraphics(catalogFor()) : defaultNpcGraphics()).slice(0, limit).map((match) => match.entry.label);
}

/**
 * CT·FF6·클래식 JRPG 조수 안내 — 영웅 칩(Heroes1)이 지금 카탈로그에 보일 때만 한 줄을 돌려준다.
 * 장르 잠금(몬스터·연애)이 카탈로그를 좁혀 영웅 칩이 안 보이면 null — 잠긴 장르에는 권하지 않는다.
 * list_resources(charset)·list_npc_graphics 가 응답에 싣는다(jrpg-real-1 J02: RTP Actor 만 고르고 Heroes1 을 한 번도 안 썼다).
 */
export function jrpgHeroesCharsetHint(overrides?: readonly CharsetLabelOverride[], query?: string): string | null {
  // 특정 인물을 찾는 질의(할머니·골렘…)에는 군더더기다 — 기본 목록·주인공·영웅·동료·JRPG 질의에만 싣는다.
  const q = normalizeQuery(query ?? "");
  if (q && q !== "*" && q !== "all" && q !== "전체" && !/hero|actor|주인공|영웅|용사|동료|party|파티|companion|jrpg|시간여행|crono|chrono|ff6|크로노/u.test(q)) return null;
  const heroes = catalogFor(overrides).filter(isHeroesEntry);
  if (heroes.length === 0) return null;
  const list = heroes.map((entry) => `${entry.characterIndex}=${entry.label}`).join(", ");
  return `JRPG(크로노 트리거·FF6·클래식)를 만드는 중이면 주인공·동료·주요 NPC 칩은 RTP Actor 보다 CT·FF6풍 영웅 칩 Heroes1(8종) 또는 FantasyPeople(200종)을 먼저 고른다 — `
    + `textureKey ${heroes[0]!.textureKey}, characterIndex ${list}. query:"heroes" 또는 query:"fantasypeople" 로 전체를 본다. `
    + `Heroes1·FantasyPeople 모두 1:1 짝 얼굴·흉상·전신 초상이 연결되어 있어 faceResourceId 를 생략하거나 list_npc_graphics 의 face/portraitOptions 를 바로 쓸 수 있다. 현대·연애·몬스터 수집 게임에는 해당 없다.`;
}

const HOSTILE_UNAMBIGUOUS =
  /몬스터|언데드|해골|스켈레톤|좀비|감염자|구울|강시|망령|밴시|드라우그|유령|악마|뱀파이어|오크|고블린|슬라임|마물|골렘|(?:고위 ?|아크 ?|대)?리치(?=(?:을|를|이|가|은|는|에|에서|에게|의|으로|로|과|와|도|만|이나|나|이랑|랑|까지|부터|처럼|보다|들|이라|이면|이고|인){0,2}(?:$|[\s·,/()（）]|대군주|군주|마왕|보스|왕|술사))|사령(?![관부실대원])|네크로맨서|데스 ?나이트|죽음의 ?기사|기마왕|골룡|(?:해골|뼈|본|스켈레톤|언데드) ?(?:드래곤|용|와이엄)|시체 ?(?:누더기 ?)?(?:괴수|거인)|누더기 ?(?:시체 ?)?괴수|어보미네이션|봉합 ?(?:시체 ?)?(?:괴수|거인)|살덩이 ?(?:괴수|거인)|monster|undead|skeleton|zombie|infected|ghoul|mummy|jiangshi|wraith|banshee|draugr|ghost|demon|vampire|orc|goblin|slime|golem|\b(?:arch ?-? ?)?lich\b|\bnecromancer\b|\bdeath ?-? ?knight\b|\bdeath ?-? ?lord\b|\bdracolich\b|\b(?:bone|skeleton|undead) ?-? ?dragon\b|\babomination\b|\bcorpse ?-? ?giant\b/iu;
const MUMMY_QUALIFIER = /고대|사막|붕대|유적|무덤|묘실|피라미드|저주|파라오/u;
const MIRA_HUMAN_ROLE =
  /여관|찻집|주막|바텐더|술집|주점|상인|장사|점원|가게|행상|주민|마을|촌장|이장|장로|할머니|노파|할아버지|노인|소녀|소년|청년|아이|어린이|꼬마|아줌마|아주머니|부인|여성|남성|아저씨|농부|어부|선원|대장장이|목수|요리사|의사|약초|꽃집|선생|교사|교수|사서|학생|수녀|사제|신부|성직자|마법사|마녀|기사|경비|문지기|병사|왕비|여왕|공주|시녀|하녀|메이드|주모|안주인|여주인|손님|단골|행인|직장인|회사원|innkeeper|merchant|villager|woman|girl|lady|maid|nun|priest|nurse|student|teacher/iu;

/** 인물 역할·외형 설명에서 몬스터·언데드 외형을 요청했는지 판별하는 정본(`place/people.ts`). */
export const HOSTILE_PERSON_TOKEN = new RegExp(`${HOSTILE_UNAMBIGUOUS.source}|미라`, "iu");

export function isHostilePersonRequest(asked: string): boolean {
  if (HOSTILE_UNAMBIGUOUS.test(asked)) return true;
  return /미라/u.test(asked) && (MUMMY_QUALIFIER.test(asked) || !MIRA_HUMAN_ROLE.test(asked));
}
