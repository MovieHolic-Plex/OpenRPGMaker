// 장소 요청 낱말 — 장소를 짓는 말, 실내, 덧그릴 지형, 작은 방, 들어가는 장소(동굴·던전).
import type { PlaceSpec } from "../shared/types";
import type { Side } from "../shared/types";

/** 외관만·장식용으로 실내 없이 짓겠다고 명시한 말. */
export const EXTERIOR_ONLY_WORDS = /외관\s*만|겉\s*만|겉모습\s*만|실내\s*(?:없이|빼고|말고|안\s*만들)|장식\s*용|exterior\s*only|outside\s*only|no\s*interior/iu;

const HOUSE_PARTICLE = "(?:을|를|이|가|은|는|에|에서|에게|의|으로|로|과|와|도|만|이나|나|이랑|랑|까지|부터|처럼|보다|들|이라|이면|이고|인)";
const HOUSE_WORD_JIP = `(?<![가-힣])집(?=(?:안|${HOUSE_PARTICLE}{0,2})(?![가-힣]))`;
const HOUSE_NOUNS = String.raw`${HOUSE_WORD_JIP}|빵집|찻집|술집|꽃집|옷집|빈집|옛집|시골집|초가집|기와집|살림집|오두막|주택|민가|저택|상점|가게(?!\s*(?:해|할\s*수|하게|하도록|돼|되[게면어도]|이어))|여관|주점|대장간|교회|성당|약방|창고|건물|\b(?:house|cottage|cabin|hut|shop|inn|tavern|bakery|smithy|chapel|building)\b`;
const NOT_THE_HOUSE = String.raw`(?!\s*(?:의\s*)?(?:이름|제목|명칭|음악|배경\s*음|브금|bgm|곡|npc|주인|점원|상인|직원|손님|사람|주민|간판|대사))(?!에\s*(?:뒷문|쪽문|옆문|문(?![가-힣])|출입구|입구|출구|창문))`;
const HOUSE_BUILD_VERBS = "만들|지어|짓|그려|그리|깔아|깔|넓혀|넓히|키워|늘려|추가|하나 더|고쳐|바꿔|꾸며|꾸미|배치|놓아|놔|세워|세우|두어|둬|올려|build|make|add|create|expand|redesign|rebuild|draw";
const EN_HOUSE_BUILD_VERBS = String.raw`\b(?:build|make|add|create|place|put|construct)\b`;
/** 집·건물 한 채를 짓거나 놓는 요청(NPC·마을 전체 제외) — 단일 집 실내 누락 마감 검사(gameAskedChecks.ts)가 읽는다. */
export const HOUSE_BUILD_WORDS = new RegExp(`(?:${HOUSE_NOUNS})${NOT_THE_HOUSE}[^.!?\\n]{0,16}(?:${HOUSE_BUILD_VERBS})|(?:새|새로운|new)\\s*(?:${HOUSE_NOUNS})|${EN_HOUSE_BUILD_VERBS}[^.!?\\n]{0,20}(?:${HOUSE_NOUNS})${NOT_THE_HOUSE}`, "iu");

const KO_LOC_QUALIFIER = String.raw`(?:안|밖|한쪽|중앙|가운데|한가운데|중심|입구|어귀|초입|끝|모퉁이|구석|근처|주변|옆|앞|뒤|위|아래|외곽|광장|빈터|공터|빈\s*땅|길가|길\s*옆|(?:북동|북서|남동|남서|동|서|남|북)쪽)`;
const SETTLEMENT_LOCATION_RE = new RegExp(
  String.raw`(?:마을|도시|거리|골목)(?:\s*의)?(?:\s*${KO_LOC_QUALIFIER}){0,2}\s*(?:에서|에다|에)(?=\s|$)|(?:마을|도시|거리|골목)\s*의(?=\s|$)|\b(?:in|at|on|near|by|around|inside|outside)\s+(?:the\s+|this\s+|that\s+|a\s+)?(?:village|town|city|street)\b`,
  "giu",
);
const WHOLE_SETTLEMENT_RE = /마을|도시|거리|골목|성채|왕국|\b(?:village|town|city|street)\b/iu;

/** 단일 집·건물 시공 요청(외관만·마을 전체 제외)인지 판정한다. */
export function asksSingleHouseBuild(topic: string): boolean {
  if (!HOUSE_BUILD_WORDS.test(topic) || EXTERIOR_ONLY_WORDS.test(topic)) return false;
  return !WHOLE_SETTLEMENT_RE.test(topic.replace(SETTLEMENT_LOCATION_RE, " "));
}
/** 이미 있는 맵에 물길·다리·작은 물건을 덧그리는 요청(맵을 새로 짓지 않는다) — v1 결정론 덧그리기 도구 셋. */
export const TERRAIN_WORDS = /다리\s*(를|가|위|에|앞|옆|건너|밑|아래|목)|돌다리|나무다리|(?<![가-힣])강(?:을|이|물)|강 상류|강 하류|개울|냇물|시냇|연못을|물길|폭포|레버|팻말|표지판|간판|bridge|lever|signpost/iu;

/** 요청이 정말 작은 방인가(한 구역을 허락) — designAreas.wantsSmallRoom 과 같은 낱말. */
export const SMALL_ROOM_WORDS = /작은\s*방|좁은|조그만|자그마한|단칸|한\s*칸|골방|cramped|tiny|small room/iu;

/** 요청이 정말 작은 방인가(한 구역을 허락) — loop/roomZones.ts 의 SMALL_ROOM_WORDS 와 같은 낱말. */
export function wantsSmallRoom(spec: PlaceSpec, task: string): boolean {
  return spec.size === "small" || /작은\s*방|좁은|조그만|자그마한|단칸|한\s*칸|골방|창고\s*하나|cramped|tiny|small room/iu.test(task);
}

/** 요청 글에서 들어가는 장소(동굴·던전·광산…) 낱말 — 그림 한 장(draw_object)이 아니라 make_place 로 지을 장소다. */
export const DUNGEON_PLACE_WORD = /동굴|동혈|굴\s*입구|던전|광산|갱도|미궁|지하\s*(?:묘지|감옥|수로)|cave|cavern|dungeon|\bmine\b/i;

const KO_SIDE: Record<string, Side> = { 동: "east", 서: "west", 남: "south", 북: "north" };

/** 「마을 서쪽 길 끝에 동굴」처럼 요청이 그 장소의 세계 방향을 말하면 그 쪽. 없으면 undefined(설계 입구 쪽을 쓴다). */
export function requestedDungeonSide(task: string): Side | undefined {
  const a = task.match(/(동|서|남|북)\s*쪽[^.!?\n]{0,16}?(?:동굴|동혈|굴|던전|광산|갱도|미궁)/);
  if (a) return KO_SIDE[a[1]!];
  const b = task.match(/(?:동굴|동혈|던전|광산|갱도|미궁)[^.!?\n]{0,8}?(동|서|남|북)\s*쪽/);
  if (b) return KO_SIDE[b[1]!];
  const c = task.match(/\b(north|south|east|west)(?:ern)?\b[^.!?\n]{0,24}?\b(?:cave|cavern|dungeon|mine)\b/i);
  return c ? (c[1]!.toLowerCase() as Side) : undefined;
}
