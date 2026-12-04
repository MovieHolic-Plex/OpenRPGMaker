// src/ai/characterFit.ts
/**
 * 이름 붙은 인물의 걷기 칩이 그 역할에 맞는가 — 기계 판정(2026-11-05 오너: 「AI 조수는 왜 있는 거로만 쓸라고 하는 걸까?」).
 * 모델은 list_npc_graphics 가 무엇이든 돌려주면 그것을 「맞는 것」으로 쳤다: 「무기점 주인」 → 여관 주인·흰 앞치마, 「방어구점 주인」 → 0건이라
 * 가장 가까운 상인. 역할 낱말(무기점·꽃집·음유시인·어부·은퇴한 기사…)이 요구하는 생김새 낱말이 칩 설명(라벨·꼬리표·외형 글)에 하나도 없으면
 * 맞지 않는다. 역할 낱말이 없는 이름(「미라」, 「주민 1」)은 판정하지 않는다(맞는 것으로 친다) — 막연한 사람은 번들 칩으로 둔다.
 * 업로드·생성 칩(카탈로그에 없는 칩)은 판정하지 않는다.
 */
import { CHARSET_SEMANTICS, type CharsetSemanticEntry } from "@/assets/charsetSemantics";
import { sharedCharacterSemantics } from "@/project/sharedCharacters";

interface RoleRule {
  readonly tokens: readonly string[];
  readonly wordTokens?: readonly string[];
  readonly label: string;
  readonly looks: readonly string[];
  readonly brief: string;
}

function isWordChar(ch: string | undefined): boolean {
  if (!ch) return false;
  const code = ch.charCodeAt(0);
  return (code >= 48 && code <= 57) || (code >= 65 && code <= 90) || (code >= 97 && code <= 122) || ch === "_";
}

function hasWord(lower: string, word: string, requireStart: boolean, requireEnd: boolean): boolean {
  let from = 0;
  while (from <= lower.length - word.length) {
    const at = lower.indexOf(word, from);
    if (at < 0) return false;
    const okStart = !requireStart || !isWordChar(at > 0 ? lower[at - 1] : undefined);
    const okEnd = !requireEnd || !isWordChar(lower[at + word.length]);
    if (okStart && okEnd) return true;
    from = at + 1;
  }
  return false;
}

function matchesTerms(text: string, tokens: readonly string[], wordTokens?: readonly string[]): boolean {
  const lower = text.toLowerCase();
  const compact = lower.split(" ").join("");
  for (const tok of tokens) {
    if (lower.includes(tok) || compact.includes(tok)) return true;
  }
  if (wordTokens) {
    for (const w of wordTokens) {
      const requireStart = w.startsWith("|");
      const requireEnd = w.endsWith("|");
      const clean = w.slice(requireStart ? 1 : 0, requireEnd ? -1 : undefined);
      if (hasWord(lower, clean, requireStart, requireEnd)) return true;
    }
  }
  return false;
}

// 순서가 뜻이 있다: 더 구체적인 가게(무기점·방어구점)가 일반 「상인」보다 먼저다.
const ROLE_RULES: readonly RoleRule[] = [
  { tokens: ["무기점", "무기상", "무기가게", "무기상점", "weaponshop", "weaponsmith", "weaponseller", "weaponmerchant"], label: "무기점", looks: ["무기", "검", "칼", "도끼", "창", "대장장이", "weapon", "sword", "axe"], brief: "weapon-shop owner with a sword on the back or belt, sturdy leather apron, rolled-up sleeves" },
  { tokens: ["대장장이", "대장간", "blacksmith"], wordTokens: ["smith|"], label: "대장장이", looks: ["대장장이", "망치", "모루", "가죽 앞치마", "blacksmith", "hammer"], brief: "blacksmith with a heavy hammer, soot-stained leather apron, bare muscular arms" },
  { tokens: ["방어구", "갑옷점", "갑옷가게", "갑옷상", "armorshop", "armourshop", "armorsmith", "armoursmith", "armorseller", "armourseller"], label: "방어구점", looks: ["갑옷", "방패", "투구", "armor", "armour", "shield"], brief: "armor-shop owner wearing a breastplate, a round shield on the back" },
  { tokens: ["도구점", "도구가게", "도구상점", "잡화", "만물", "itemshop", "generalstore", "toolshop"], label: "도구점", looks: ["잡화", "행상", "가방", "배낭", "상인", "앞치마", "merchant", "peddler", "bag"], brief: "general-goods shopkeeper with a big satchel and a green apron, pouches on the belt" },
  { tokens: ["약초", "약방", "약국", "약사", "약점", "약상", "포션", "물약", "herb", "apothecar", "potion", "alchemist", "연금술"], label: "약초상", looks: ["약초", "약사", "드루이드", "연금술", "포션", "herb", "druid", "alchemist"], brief: "herbalist in a green robe with dried herbs hanging from the belt and a potion bottle" },
  { tokens: ["꽃집", "꽃가게", "꽃장수", "꽃파는", "플로리스트", "florist", "flowergirl", "flowershop", "flowerseller"], label: "꽃집", looks: ["꽃", "flower"], brief: "flower seller holding a basket of colorful flowers, flower in the hair, light dress and apron" },
  { tokens: ["음유시인", "악사", "가수", "bard", "minstrel", "musician", "troubadour"], label: "음유시인", looks: ["음유시인", "악사", "류트", "하프", "bard", "minstrel", "lute"], brief: "wandering bard with a feathered hat, a lute on the back, colorful traveling tunic" },
  { tokens: ["어부", "낚시", "뱃사람", "선원", "fisher", "sailor"], label: "어부", looks: ["어부", "낚시", "선원", "뱃사람", "fisher", "sailor"], brief: "fisherman in a straw hat and rolled trousers holding a fishing rod" },
  { tokens: ["기사", "knight", "paladin"], label: "기사", looks: ["기사", "갑옷", "knight", "armor"], brief: "knight in plate armor with a sword at the hip and a cape" },
  { tokens: ["수상한", "정체불명", "밀수", "암상인", "도둑", "shady", "suspicious", "smuggler", "thief", "rogue"], label: "수상한 인물", looks: ["후드", "두건", "망토", "복면", "가면", "도적", "hood", "cloak", "mask", "thief"], brief: "shady figure in a dark hooded cloak with the face half hidden, pouches of goods" },
  { tokens: ["여관", "주점", "술집", "바텐더", "innkeeper", "tavern", "bartender"], label: "여관 주인", looks: ["여관", "주점", "앞치마", "요리사", "innkeeper", "apron"], brief: "innkeeper with a white apron and a towel over the shoulder" },
  { tokens: ["사제", "신부", "수녀", "성직자", "priest", "cleric", "nun"], label: "사제", looks: ["사제", "신부", "수녀", "성직자", "priest", "nun"], brief: "priest in white and gold robes with a holy symbol" },
  { tokens: ["마법사", "마녀", "마도사", "wizard", "mage", "witch"], label: "마법사", looks: ["마법사", "마녀", "로브", "wizard", "witch", "mage"], brief: "wizard in a long robe and pointed hat holding a staff" },
  { tokens: ["경비", "문지기", "병사", "위병", "guard", "soldier"], label: "경비병", looks: ["병사", "경비", "갑옷", "창", "guard", "soldier"], brief: "town guard in a helmet and chain mail holding a spear" },
  { tokens: ["상인", "장사꾼", "행상", "가게주인", "상점주인", "merchant", "shopkeeper", "peddler", "vendor"], label: "상인", looks: ["상인", "행상", "장사", "점원", "가게", "merchant", "peddler", "shop"], brief: "merchant with a coin purse and a vest, friendly shopkeeper look" },
];

const ELDER_TOKENS = ["할아버지", "할머니", "노인", "노파", "영감", "은퇴", "늙은", "백발", "old man", "old woman", "elder", "retired", "grandpa", "grandma"] as const;
const CHILD_TOKENS = ["소녀", "소년", "아이", "어린이", "꼬마", "girl", "boy", "kid", "child"] as const;
const FEMALE_TOKENS = ["소녀", "할머니", "노파", "아주머니", "아줌마", "여자", "여성", "아가씨", "부인", "마녀", "수녀", "girl", "woman", "lady", "witch", "nun"] as const;
const MALE_TOKENS = ["소년", "할아버지", "영감", "아저씨", "남자", "남성", "신부", "boy", "old man", "grandpa"] as const;
const MALE_WORD_TOKENS = ["|man|"] as const;

export interface CharacterRole {
  readonly rule: RoleRule;
  readonly elder: boolean;
  readonly child: boolean;
  readonly gender?: "male" | "female";
}

/**
 * 역할은 role 인자(`told`)와 이름에서만 읽는다 — 대사에서 읽으면 「여관에 가 봐」 하는 미라가 여관 주인이 된다.
 * 명시한 role 이 있으면 그것이 이긴다: 이름과 이어 붙여 첫 규칙을 고르면 role 「행상인」인 「들꽃 장수」가 꽃집이 됐다(2026-11-30).
 * role 이 있는데 아는 역할이 아니면 판정하지 않는다. 나이·성별은 role·이름에 없을 때만 대사까지 본다.
 */
export function characterRoleOf(text: string, name = text, told = ""): CharacterRole | undefined {
  const said = told.trim();
  const target = said || name;
  const rule = ROLE_RULES.find((entry) => matchesTerms(target, entry.tokens, entry.wordTokens));
  if (!rule) return undefined;
  const named = `${said} ${name}`;
  const hasFemale = (s: string) => matchesTerms(s, FEMALE_TOKENS);
  const hasMale = (s: string) => matchesTerms(s, MALE_TOKENS, MALE_WORD_TOKENS);
  const look = (tokens: readonly string[]) => matchesTerms(named, tokens) || matchesTerms(text, tokens);
  const gender = hasFemale(named) ? "female" : hasMale(named) ? "male" : hasFemale(text) ? "female" : hasMale(text) ? "male" : undefined;
  return { rule, elder: look(ELDER_TOKENS), child: look(CHILD_TOKENS), ...(gender ? { gender } : {}) };
}

function entryText(entry: CharsetSemanticEntry): string {
  return `${entry.label} ${entry.tags.join(" ")} ${entry.appearance ?? ""}`.toLowerCase();
}

export interface ChipFit {
  readonly fits: boolean;
  readonly why?: string;
  readonly role?: CharacterRole;
}

/** 칩 설명이 역할을 보여 주는가. 역할 낱말이 없는 이름이나 카탈로그 밖 칩은 맞는 것으로 친다. */
export function chipFitsRole(entry: CharsetSemanticEntry | undefined, text: string, name = text, told = ""): ChipFit {
  const role = characterRoleOf(text, name, told);
  if (!role || !entry) return { fits: true };
  const look = entryText(entry);
  if (!role.rule.looks.some((word) => look.includes(word.toLowerCase()))) {
    return { fits: false, role, why: `「${entry.label}」 칩에 ${role.rule.label} 다운 것(${role.rule.looks.slice(0, 3).join("·")})이 없다` };
  }
  if (role.elder && entry.age && entry.age !== "elder") return { fits: false, role, why: `「${entry.label}」 칩은 노인이 아니다` };
  if (role.child && entry.age && entry.age !== "child" && entry.age !== "youth") return { fits: false, role, why: `「${entry.label}」 칩은 아이가 아니다` };
  if (!role.child && entry.age === "child") return { fits: false, role, why: `「${entry.label}」 칩은 어린이여서 어른 ${role.rule.label} 역할과 맞지 않는다` };
  if (role.gender && entry.gender && entry.gender !== "none" && entry.gender !== role.gender) return { fits: false, role, why: `「${entry.label}」 칩은 ${role.gender === "female" ? "여성" : "남성"}이 아니다` };
  return { fits: true, role };
}

export function charsetEntryOf(textureKey: string | undefined, characterIndex: number): CharsetSemanticEntry | undefined {
  if (!textureKey) return undefined;
  const key = textureKey.startsWith("tex_") ? textureKey : `tex_${textureKey}`;
  return [...CHARSET_SEMANTICS, ...sharedCharacterSemantics()].find((entry) => entry.textureKey === key && entry.characterIndex === characterIndex);
}

/** 걷기 칩 생성(char-gen 「글로」)에 줄 영어 설명 — 역할 생김새 + 나이·성별. */
export function setCharacterRole(project: { meta: { oprnCharacterRoles?: Record<string, string> } }, mapId: string, eventId: string, role: string): void {
  (project.meta.oprnCharacterRoles ??= {})[`${mapId}/${eventId}`] = role.trim().slice(0, 80);
}

export function characterRoleText(project: { readonly meta: { readonly oprnCharacterRoles?: Readonly<Record<string, string>> } }, mapId: string, eventId: string): string {
  return project.meta.oprnCharacterRoles?.[`${mapId}/${eventId}`] ?? "";
}

export function eventRoleText(event: { readonly name?: string; readonly pages?: readonly { readonly commands?: readonly unknown[] }[] }): string {
  const lines = (event.pages ?? []).flatMap((page) => (page.commands ?? []).flatMap((command) => {
    const c = command as { kind?: string; body?: unknown; text?: unknown; speaker?: unknown };
    return c.kind === "text" ? [String(c.speaker ?? ""), String(c.body ?? c.text ?? "")] : [];
  }));
  return [event.name ?? "", ...lines].join(" ").slice(0, 600);
}

export function characterBrief(name: string, role: CharacterRole): string {
  const who = role.child ? (role.gender === "female" ? "young girl" : role.gender === "male" ? "young boy" : "child")
    : role.elder ? (role.gender === "female" ? "elderly woman with grey hair" : "elderly man with a white beard")
    : role.gender === "female" ? "middle-aged woman" : role.gender === "male" ? "middle-aged man" : "middle-aged adult (not a child or teenager)";
  return `${who}, ${role.rule.brief}. Name: ${name}.`.slice(0, 600);
}
