// 요청 범위 낱말과 규칙 — 게임 하나를 만들라는 말인가, 이어 하라는 말인가, 한 곳짜리 게임인가, 무엇을 바꾸라는 말인가.
// 여기 규칙은 글 한 줄을 보고 참·거짓만 낸다. 한 요청의 결정은 intent.ts 가 한 번 모으고, 다른 파일은 readers.ts 로 읽는다.
import type { Project } from "@/project/types";
import { type GameBlueprint } from "@/project/gameBlueprint";

/** 방 하나짜리 게임 낱말 — 한 표. sealed(갇힌 방: 출구를 잠근다)는 single(맵 한 장으로 충분하다)에 든다. */
const ROOM_GAME = {
  sealed: String.raw`방\s*탈출|밀실|잠긴\s*방|escape\s*room|locked\s*room`,
  single: String.raw`(?<![가-힣])방\s*하나|(?<![가-힣])한\s*방\s*(?:짜리|안에서|에서만|만으로|뿐)|방\s*한\s*(?:칸|개)|one[-\s]room`,
} as const;
const SEALED_ROOM = new RegExp(ROOM_GAME.sealed, "iu");
/** 방 하나짜리 게임 요청 — 방탈출·밀실·잠긴 방·방 하나. */
export const ONE_ROOM_GAME = new RegExp(`${ROOM_GAME.sealed}|${ROOM_GAME.single}`, "iu");

// 단독 «탈출» 은 «숲에서 탈출»·«성에서 탈출» 같은 열린 맵 게임도 잡는다 — 갇힌 곳 낱말과 함께일 때만 센다.
const ENCLOSURES = "방|교실|감옥|지하실|저택|별장|병실|창고|엘리베이터";
const ENCLOSURE_NOUN = new RegExp(String.raw`(?:^|[^가-힣])(?:${ENCLOSURES}|갇힌|갇혀)(?![가-힣]*[법향식])(?=[을를이가은는에서의으로와과\s]|$)`, "u");
// «갇힌 저택»·«갇힌 방» — 갇힌 이 닫힌 곳을 바로 꾸미면 그 자체로 갇힌 곳이다(«탈출» 없이 «나가자» 여도). «마왕성에 갇힌 공주» 처럼 사람을
// 꾸미는 갇힌 은 여기 들지 않는다. 한 방 판정(ONE_ROOM_GAME)에는 넣지 않는다 — 갇힌 저택은 방이 여럿일 수 있다.
const TRAPPED_IN = new RegExp(String.raw`(?:^|[^가-힣])갇힌\s*(?:${ENCLOSURES})(?![가-힣]*[법향식])(?=[을를이가은는에서의으로와과\s]|$)`, "u");
/** 청사진이 갇힌 방을 빠져나가는 게임인가(엔딩 = 잠긴 문 열기). */
export function isEscapeBlueprint(bp: GameBlueprint): boolean {
  const text = [bp.playerGoal, bp.ending.name, bp.ending.how, bp.request ?? ""].join(" ");
  return SEALED_ROOM.test(text) || TRAPPED_IN.test(text) || (/탈출|escape/iu.test(text) && ENCLOSURE_NOUN.test(text));
}

/** 빈 프로젝트(이벤트·엔딩 없음)인가 — 첫 장소를 짓는 요청을 게임 시작으로 본다. */
export function isFreshProject(project: Project): boolean {
  return (project.endings ?? []).length === 0 && Object.values(project.maps).every((map) => (map.events ?? []).length === 0);
}

const CONTINUE_REFERENCE = /처음에\s*(?:부탁|말|요청|얘기)한\s*(?:대로|것|거|게임)|아까\s*(?:부탁|말|요청|얘기)한|(?:앞|위|이전|지난번)에(?:서)?\s*(?:부탁|말|요청|얘기)한|하던\s*(?:거|것|일|작업)\s*(?:계속|마저|이어)/u;
const CONTINUE_CORE = /계속|이어서|이어\s*(?:해|가|만들|짓|지어)|마저|남은\s*(?:거|것|일|항목|부분|작업)|끝까지|다시\s*(?:해|시도)|\bcontinue\b|\bgo on\b|keep going|carry on|finish (?:it|the rest)/iu;
const CONTINUE_FILLER = /계속|이어서|이어|마저|남은|항목|부분|작업|끝까지|다시|시도|해\s*주세요|해\s*줘|진행|만들어|지어|완성|마무리|끝내|그럼|전부|주세요|continue|go on|keep going|carry on|finish|rest|please|[거것일해줘좀응네다도을를이가은는]|\b(?:it|the)\b/giu;
/**
 * 앞 실행을 이어 하라는 글인가 — 「계속」「남은 거 마저 해 줘」「끝까지 만들어 줘」처럼 이어 하라는 말뿐인 문장이 있거나, 「처음에 부탁한 대로」로 앞 요청을 가리킨다.
 * 「이 대사 계속 나오게 해 줘」「처음부터 끝까지 맞춤법 검토해 줘」는 다른 일을 시키는 말이라 아니다.
 */
export function asksToContinue(text: string): boolean {
  if (CONTINUE_REFERENCE.test(text)) return true;
  return text.split(/[.!?\n]+/u).some((sentence) => CONTINUE_CORE.test(sentence) && !sentence.replace(CONTINUE_FILLER, " ").replace(/[^\p{L}\p{N}]+/gu, ""));
}
