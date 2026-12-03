// 전투 요청 규칙 — declare_turn 선언만 읽는다(키워드 정규식 제거).
import { declaredTurn } from "./declaration";

/** 전투를 선언한 요청인가(declare_turn 기반). */
export const BATTLE_WORDS = {
  test: (task: string): boolean => {
    const d = declaredTurn(task);
    return !!(d?.encounters || d?.foes || d?.boss || d?.topics?.includes("battle") || d?.topics?.includes("boss") || d?.topics?.includes("fieldEnemy"));
  },
} as const;
/** 약한 적 키워드 추측 제거 — 적 난이도 스탯은 LLM이 직접 설계한다. */
export const WEAK_FOE_ASK = { test: (_task: string): boolean => false } as const;

export interface CombatAsk {
  /** 전투가 있는 게임·요청이다. */ readonly mentioned: boolean;
  /** 무작위 조우를 이름 댔다(「랜덤 인카운터」「풀숲에서 마주치는」) — 조우표가 바뀌어야 한다. */ readonly randomEncounters: boolean;
  /** 조우가 있어야 되는 일을 바랐다(사냥·경험치·레벨 올리기). */ readonly grinding: boolean;
  /** 조우를 켜도 된다(randomEncounters 또는 grinding). */ readonly encounters: boolean;
  /** 싸울 적·몬스터를 바랐다. */ readonly foes: boolean;
  /** 보스전을 바랐다. */ readonly boss: boolean;
}