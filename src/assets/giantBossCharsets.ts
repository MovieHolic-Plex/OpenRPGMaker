// 3×3 거대 보스 걷기 시트 UndeadBoss1(2026-11-30).
// 셀 한 칸이 48×48px(= 16px 타일 3×3칸 1:1 도트 밀도)이며, RM2K3/EasyRPG CharSet 과 동일한 4열×2행 슬롯 × 3패턴 × 4방향(행 0 위 · 1 오른쪽 · 2 아래 · 3 왼쪽, 총 576×384px) 구조를 따른다.
// 기존 24×32 칩을 3배 확대한 믹셀(mixel)과 달리 1px 윤곽·세부 묘사를 그대로 유지하며, 몸 사각(footprint 3×3, 통행 차단 하단 2행)과 배율 1(tileSize / 16)로 동작한다.
import {
  CHARSET_SHEET_COLUMNS,
  charsetFrameIndex,
  type CharsetFrameSelection,
  type CharsetFrameSource,
  type EasyRpgCharsetAsset,
} from "@/assets/easyrpgRtp";
import type { CharsetSemanticEntry } from "@/assets/charsetSemantics";
import catalog from "@/assets/giantBossCharsets.json" with { type: "json" };

export const GIANT_BOSS_CELL_WIDTH = 48;
export const GIANT_BOSS_CELL_HEIGHT = 48;
export const GIANT_BOSS_FOOTPRINT = { width: 3, height: 3 } as const;
export const GIANT_BOSS_PASS_ROWS = 2 as const;

export interface GiantBossCharsetAsset extends EasyRpgCharsetAsset {
  readonly cellWidth: number;
  readonly cellHeight: number;
  readonly footprint: { readonly width: number; readonly height: number };
  readonly passRows: number;
  readonly occupiedSlots: readonly number[];
}

interface GiantBossSheetRecord {
  readonly sheet: number;
  readonly id: string;
  readonly textureKey: string;
  readonly fileName: string;
  readonly path: string;
  readonly cellWidth: number;
  readonly cellHeight: number;
  readonly footprint: { readonly width: number; readonly height: number };
  readonly passRows: number;
  readonly occupiedSlots: readonly number[];
}

interface GiantBossCharacterRecord {
  readonly id: string;
  readonly name: string;
  readonly desc: string;
  readonly genre: string;
  readonly role: string;
  readonly tags: readonly string[];
  readonly sheet: number;
  readonly index: number;
}

const SHEETS = (catalog as { readonly sheets: readonly GiantBossSheetRecord[] }).sheets;
const CHARACTERS = (catalog as { readonly characters: readonly GiantBossCharacterRecord[] }).characters;

export const GIANT_BOSS_CHARSET_ASSETS: readonly GiantBossCharsetAsset[] = SHEETS.map((s) => ({
  category: "charset",
  id: s.id,
  name: `${s.fileName.replace(/\.png$/u, "")} · 거대 언데드 보스(3×3) · OPRN`,
  sourcePath: "oprn/boss-charsets/undead-boss-3x3",
  path: s.path,
  fileName: s.fileName,
  textureKey: s.textureKey,
  group: "GiantBoss",
  cellWidth: s.cellWidth,
  cellHeight: s.cellHeight,
  footprint: s.footprint,
  passRows: s.passRows,
  occupiedSlots: s.occupiedSlots,
}));

export const GIANT_BOSS_CHARSET_RESOURCE_IDS: readonly string[] = GIANT_BOSS_CHARSET_ASSETS.flatMap((asset) => [
  asset.id,
  asset.textureKey,
]);

export function findGiantBossCharsetAsset(idOrTextureKey: string | undefined): GiantBossCharsetAsset | undefined {
  if (!idOrTextureKey) return undefined;
  return GIANT_BOSS_CHARSET_ASSETS.find(
    (entry) => entry.id === idOrTextureKey || entry.textureKey === idOrTextureKey,
  );
}

export function isGiantBossCharsetTextureKey(idOrTextureKey: string | undefined): boolean {
  return findGiantBossCharsetAsset(idOrTextureKey) !== undefined;
}

export function resolveGiantBossCharsetUrl(resourceId: string): string | null {
  const asset = findGiantBossCharsetAsset(resourceId);
  return asset ? `/${asset.path}` : null;
}

export function giantBossOccupiedSlots(idOrTextureKey: string): readonly number[] | undefined {
  return findGiantBossCharsetAsset(idOrTextureKey)?.occupiedSlots;
}

export function giantBossFrameSource(
  selection: CharsetFrameSelection,
  cellWidth = GIANT_BOSS_CELL_WIDTH,
  cellHeight = GIANT_BOSS_CELL_HEIGHT,
): CharsetFrameSource {
  const frameIndex = charsetFrameIndex(selection);
  const column = frameIndex % CHARSET_SHEET_COLUMNS;
  const row = Math.floor(frameIndex / CHARSET_SHEET_COLUMNS);
  return {
    x: column * cellWidth,
    y: row * cellHeight,
    width: cellWidth,
    height: cellHeight,
  };
}

/**
 * 3×3 거대 보스 시맨틱 엔트리.
 * CHARSET_SEMANTICS(288×256 전용 전수 커버리지 게이트 대상)와 분리하여 charsetQuery·피커 라벨에서 합산한다.
 */
export const GIANT_BOSS_CHARSET_SEMANTICS: readonly CharsetSemanticEntry[] = CHARACTERS.map((c) => {
  const sheet = SHEETS.find((s) => s.sheet === c.sheet) ?? SHEETS[0]!;
  return {
    textureKey: sheet.textureKey,
    characterIndex: c.index,
    label: c.name,
    gender: "none",
    tags: [...new Set([c.name, c.genre, c.role, c.id, ...c.tags])],
    appearance: c.desc,
  };
});

export function findGiantBossCharsetSemantic(
  textureKey: string,
  characterIndex: number,
): CharsetSemanticEntry | undefined {
  return GIANT_BOSS_CHARSET_SEMANTICS.find(
    (entry) => entry.textureKey === textureKey && entry.characterIndex === characterIndex,
  );
}

/** 3×3 거대 보스 슬롯 → 대응 가능한 전투 적 도트 슬러그(`generated-enemy-<slug>`). */
export const GIANT_BOSS_BATTLE_SLUGS: Readonly<Record<number, readonly string[]>> = {
  0: ["lich-frost", "wraith-dark", "mage-rogue"],
  1: ["dragon-bone", "dragon-blue", "dragon-whelp", "dragon-red"],
  2: ["behemoth-horn", "golem-stone", "gargoyle-stone", "zombie-rot", "ghoul-grave", "golem-iron", "ghost-pale"],
  3: ["skeleton-knight", "knight-fallen", "golem-iron", "wraith-dark", "armor-living"],
};

export interface GiantBossMatch {
  readonly asset: GiantBossCharsetAsset;
  readonly semantic: CharsetSemanticEntry;
  readonly characterIndex: number;
}

const BONE_DRAGON_RE =
  /고대\s*해골\s*(?:드래곤|용)|(?:해골|뼈|본|스켈레톤|언데드|사령)\s*(?:드래곤|용|와이엄)|골룡|드라코리치|\b(?:bone|skeleton|undead)\s*-?\s*dragon\b|\bdracolich\b/iu;
const ABOMINATION_RE =
  /시체\s*(?:누더기\s*)?(?:괴수|거인)|누더기\s*(?:시체\s*)?괴수|어보미네이션|봉합\s*(?:시체\s*)?(?:괴수|거인)|살덩이\s*(?:괴수|거인)|좀비\s*(?:보스|군주|거인)|\bflesh\s*-?\s*abomination\b|\babomination\b|\bcorpse\s*-?\s*giant\b|\bstitched\s*(?:giant|behemoth|horror)\b/iu;
const DEATHLORD_RE =
  /(?:심연\s*)?(?:사령|망자|해골|언데드|죽음의)\s*기마(?:왕|병|군주)|기마왕|데스\s*나이트|죽음의\s*(?:기사|기마\s*군주|군주)|해골\s*기병\s*(?:왕|보스|군주)|\bdeath\s*-?\s*knight\b|\bdeath\s*-?\s*lord\b|\bdread\s*(?:death)?lord\b/iu;
const ARCHLICH_EXPLICIT_RE =
  /리치\s*(?:대군주|군주|마왕|보스|왕)|고위\s*리치|아크\s*리치|대리치|사령\s*대마도사|\barch\s*-?\s*lich\b|\blich\s*(?:over)?lord\b|\blich\s*king\b/iu;
const ARCHLICH_BOSS_CONTEXT_RE =
  /리치(?=(?:을|를|이|가|은|는|에|에서|에게|의|으로|로|과|와|도|만|이나|나|이랑|랑|까지|부터|처럼|보다|들|이라|이면|이고|인){0,2}(?:$|[\s·,/()（）]|대군주|군주|마왕|보스|왕|술사))|\blich\b|네크로맨서\s*(?:군주|마왕|보스)|사령술사\s*(?:군주|마왕|보스)|\bnecromancer\s*(?:lord|boss)\b/iu;

/** 던전 보스 매핑(`BOSS_WORDS`)과 1:1 공유하는 [정규식, 적 ID, 대표 보스명] 정본 (`matchGiantBossCharset` 우선순위와 동일). */
export const GIANT_BOSS_FOE_PATTERNS: readonly [RegExp, string, string][] = [
  [BONE_DRAGON_RE, "enemy_dragon_bone", "고대 해골 드래곤"],
  [ABOMINATION_RE, "enemy_behemoth_horn", "거대 시체 누더기 괴수"],
  [DEATHLORD_RE, "enemy_skeleton_knight", "심연 사령 기마왕"],
  [ARCHLICH_EXPLICIT_RE, "enemy_lich_frost", "리치 대군주"],
];

export function giantBossMatchesEnemy(
  characterIndex: number,
  enemy: { readonly id?: string; readonly monsterResourceId?: string } | undefined,
): boolean {
  const slugs = GIANT_BOSS_BATTLE_SLUGS[characterIndex];
  if (!slugs || !enemy) return false;
  const res = enemy.monsterResourceId?.trim();
  if (res) {
    return slugs.some((slug) => res === `generated-enemy-${slug}`);
  }
  const enemyTail = (enemy.id ?? "").replace(/^enemy_(?:v2_(?:boss|midBoss|field)_|path_[^_]+_)?/u, "").replace(/_/gu, "-");
  return slugs.some((slug) => enemyTail === slug);
}

/**
 * 자연어 이름·역할·외형 문자열에서 3×3 거대 보스 시트 슬롯을 찾는다.
 * `bossContext: true`(보스전·던전 보스)일 때는 단독 `리치`/`lich` 요청도 리치 대군주(슬롯 0)로 매칭한다.
 */
export function matchGiantBossCharset(
  text: string | undefined,
  opts?: { readonly bossContext?: boolean },
): GiantBossMatch | undefined {
  const s = (text ?? "").trim();
  if (!s) return undefined;
  let slot: number | undefined;
  if (BONE_DRAGON_RE.test(s)) slot = 1;
  else if (ABOMINATION_RE.test(s)) slot = 2;
  else if (DEATHLORD_RE.test(s)) slot = 3;
  else if (ARCHLICH_EXPLICIT_RE.test(s) || (opts?.bossContext && ARCHLICH_BOSS_CONTEXT_RE.test(s))) slot = 0;
  if (slot === undefined) return undefined;
  const asset = GIANT_BOSS_CHARSET_ASSETS[0];
  const semantic = asset ? findGiantBossCharsetSemantic(asset.textureKey, slot) : undefined;
  if (!asset || !semantic) return undefined;
  return { asset, semantic, characterIndex: slot };
}

export function giantBossPageGraphic(
  characterIndex: number,
  direction: "down" | "left" | "right" | "up" = "down",
  textureKey = GIANT_BOSS_CHARSET_ASSETS[0]?.textureKey ?? "tex_oprn_boss_charset_undead1",
): {
  readonly sprite: { readonly type: "bundled"; readonly id: string };
  readonly direction: "down" | "left" | "right" | "up";
  readonly pattern: number;
  readonly scale: 1;
  readonly scaleMode: "auto";
} {
  return {
    sprite: { type: "bundled", id: textureKey },
    direction,
    pattern: charsetFrameIndex({ characterIndex, direction, pattern: 1 }),
    scale: 1,
    scaleMode: "auto",
  };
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
