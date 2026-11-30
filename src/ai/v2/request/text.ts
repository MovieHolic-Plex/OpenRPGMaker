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
