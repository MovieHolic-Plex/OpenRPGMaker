// 요청 글 다듬기 — 사용자 글만 남기기, 한 글자 낱말을 낱말로만 맞추기(장르·세계 표가 쓴다 — 다음 PR 에서 선언으로 옮긴다).
import { withoutIntentNote } from "@/ai/piAgent/monsterGameRequest";

/** 사용자가 쓴 글(실행기가 뒤에 붙인 의도 메모는 뗀다). */
export const userText = (raw: string): string => withoutIntentNote(String(raw ?? ""));

const PARTICLE = "(?:을|를|이|가|은|는|에|에서|에게|의|으로|로|과|와|도|만|이나|나|이랑|랑|까지|부터|처럼|보다|들|이라|이면|이고|인)";
/**
 * 한 글자(또는 짧은) 낱말을 «낱말»로만 맞추는 정규식 조각 — 앞이 한글이 아니고, 뒤가 조사(두 개까지)이거나 한글이 아니다.
 * 「독」이 독서실을, 「썸」이 썸네일을, 「방」이 방법을 잡지 않게 한다. tails 는 붙여 쓰는 말(숲속·숲길).
 */
export const kw = (word: string, tails = ""): string =>
  `(?<![가-힣])(?:${word})(?=(?:${tails ? `${tails}|` : ""}${PARTICLE}{0,2})(?![가-힣]))`;

const HOSTILE_UNAMBIGUOUS =
  /몬스터|언데드|해골|스켈레톤|좀비|감염자|구울|강시|망령|밴시|드라우그|유령|악마|뱀파이어|오크|고블린|슬라임|마물|골렘|(?:고위 ?|아크 ?|대)?리치(?=$|[\s·,/()（）]|대군주|군주|마왕|보스|왕|술사)|사령(?![관부실대원])|네크로맨서|데스 ?나이트|죽음의 ?기사|기마왕|골룡|(?:해골|뼈|본|스켈레톤|언데드) ?(?:드래곤|용|와이엄)|시체 ?(?:누더기 ?)?(?:괴수|거인)|누더기 ?(?:시체 ?)?괴수|어보미네이션|봉합 ?(?:시체 ?)?(?:괴수|거인)|살덩이 ?(?:괴수|거인)|monster|undead|skeleton|zombie|infected|ghoul|mummy|jiangshi|wraith|banshee|draugr|ghost|demon|vampire|orc|goblin|slime|golem|\b(?:arch ?-? ?)?lich\b|necromancer|death ?-? ?knight|death ?-? ?lord|dracolich|(?:bone|skeleton|undead) ?-? ?dragon\b|\babomination\b|corpse ?-? ?giant\b/iu;
// 「미라」는 한국어 여자 이름(«여관 주인 미라»)과 겹친다 — 사막·붕대·유적 꾸밈말이 없으면서 사람 직함·성별 낱말이 함께 오면 사람 이름이다.
const MUMMY_QUALIFIER = /고대|사막|붕대|유적|무덤|묘실|피라미드|저주|파라오/u;
const MIRA_HUMAN_ROLE =
  /여관|찻집|주막|바텐더|술집|주점|상인|장사|점원|가게|행상|주민|마을|촌장|이장|장로|할머니|노파|할아버지|노인|소녀|소년|청년|아이|어린이|꼬마|아줌마|아주머니|부인|여성|남성|아저씨|농부|어부|선원|대장장이|목수|요리사|의사|약초|꽃집|선생|교사|교수|사서|학생|수녀|사제|신부|성직자|마법사|마녀|기사|경비|문지기|병사|왕비|여왕|공주|시녀|하녀|메이드|주모|안주인|여주인|손님|단골|행인|직장인|회사원|innkeeper|merchant|villager|woman|girl|lady|maid|nun|priest|nurse|student|teacher/iu;

/** 인물 역할·외형 설명에서 몬스터·언데드 외형을 요청했는지 판별하는 정본(`place/people.ts`). */
export const HOSTILE_PERSON_TOKEN = new RegExp(`${HOSTILE_UNAMBIGUOUS.source}|미라`, "iu");

export function isHostilePersonRequest(asked: string): boolean {
  if (HOSTILE_UNAMBIGUOUS.test(asked)) return true;
  return /미라/u.test(asked) && (MUMMY_QUALIFIER.test(asked) || !MIRA_HUMAN_ROLE.test(asked));
}
