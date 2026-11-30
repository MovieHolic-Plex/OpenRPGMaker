// 시험용 — 모델의 declare_turn 을 대신 적는다(하네스 걷기 §10 1번: 범위·소리·도구 묶음은 낱말이 아니라 선언으로 정한다).
// 선언은 요청 글을 열쇠로 두므로, 같은 글을 넘기는 판정(readers·classifyRequest·검사)이 이 선언을 읽는다. 글을 그대로 돌려준다.
import { declareTurn, type TurnDeclaration } from "@/ai/v2/request/declaration";

export function declared<T extends string>(task: T, turn: TurnDeclaration): T {
  declareTurn(task, turn);
  return task;
}

/** 게임 하나를 만들라는 선언. */
export const wholeGame = <T extends string>(task: T, more: Omit<TurnDeclaration, "scope"> = {}): T => declared(task, { scope: "wholeGame", ...more });
