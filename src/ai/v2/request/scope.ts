// 요청 범위 판정 — 프로젝트 상태와 declare_turn 선언만 읽는다(키워드 정규식 제거).
import type { Project } from "@/project/types";
import type { GameBlueprint } from "@/project/gameBlueprint";
import { declaredTurn } from "./declaration";

/** 방 하나짜리 게임 선언 여부(declare_turn.oneRoom). */
export const ONE_ROOM_GAME = {
  test: (task: string): boolean => !!declaredTurn(task)?.oneRoom,
} as const;

/** 청사진의 명시 선언(oneRoom)으로 갇힌 방 게임인지 판정한다. */
export function isEscapeBlueprint(bp: GameBlueprint): boolean {
  return !!declaredTurn(bp.request)?.oneRoom;
}

/** 빈 프로젝트(이벤트·엔딩 없음)인가 — 첫 장소를 짓는 요청을 게임 시작으로 본다. */
export function isFreshProject(project: Project): boolean {
  return (project.endings ?? []).length === 0 && Object.values(project.maps).every((map) => (map.events ?? []).length === 0);
}

/** 앞 실행 이어 하기 선언 여부(declare_turn.scope === "continue"). */
export function asksToContinue(text: string): boolean {
  return declaredTurn(text)?.scope === "continue";
}
