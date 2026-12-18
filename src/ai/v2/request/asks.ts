// 요청이 이름 댄 것 — declare_turn 선언만 읽는다(요청 글 낱말 정규식은 제거).
import { declaredTurn } from "./declaration";

const hasTopic = (task: string, topics: readonly string[]): boolean => {
  const t = declaredTurn(task)?.topics;
  return !!t && topics.some((x) => t.includes(x as never));
};

export const HIDDEN_WORDS = {
  test: (task: string): boolean => {
    const d = declaredTurn(task);
    return !!d?.kits?.includes("examine_hotspots") || hasTopic(task, ["hidePush", "examine", "search"]);
  },
} as const;

/** 요청이 장면(컷신·연출)을 시켰나. */
export const SCENE_WORDS = {
  test: (task: string): boolean => {
    const d = declaredTurn(task);
    return !!d?.kits?.includes("opening") || hasTopic(task, ["scene", "opening", "ending", "flashback"]);
  },
} as const;

/** 요청이 주고받는 대화를 시켰나. */
export const TALK_WORDS = {
  test: (task: string): boolean => {
    const d = declaredTurn(task);
    return !!d?.kits?.includes("dialogue_polish") || hasTopic(task, ["feelings", "affection"]);
  },
} as const;
