// 장르·세계 판정 — declare_turn 선언만 읽는다(키워드 정규식 제거).
import { declaredTurn } from "./declaration";

export const MONSTER_WORDS = {
  test: (task: string): boolean => {
    const d = declaredTurn(task);
    return d?.genre === "monster" || !!d?.topics?.includes("monsters");
  },
} as const;

export const WASTELAND_WORDS = {
  test: (task: string): boolean => declaredTurn(task)?.world === "wasteland",
} as const;

export const BEODEUL_WORDS = {
  test: (task: string): boolean => declaredTurn(task)?.world === "beodeul",
} as const;

export const JOSEON_WORLD_WORDS = {
  test: (task: string): boolean => declaredTurn(task)?.world === "joseon_baram",
} as const;

export const FANTASY_WORDS = {
  test: (task: string): boolean => declaredTurn(task)?.genre === "adventure",
} as const;

/** declare_turn.world 를 비워 둔 열린 전체 게임 또는 모험 장르 선언일 때만 임의 세계 허용. */
export function fitsAnyWorld(request: string): boolean {
  const d = declaredTurn(request);
  if (!d || d.world || d.oneRoom) return false;
  if (d.genre && d.genre !== "adventure") return false;
  return d.scope === "wholeGame" || d.genre === "adventure";
}
