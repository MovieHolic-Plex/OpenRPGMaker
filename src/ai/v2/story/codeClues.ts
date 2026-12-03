// 번호 자물쇠 구조 조회 및 단서 확인 유틸리티 — 대사 자연어 정규식 변형 없이 구조화된 inputNumber/fork 를 단일 정본으로 취급한다.
import { codeReadable } from "@/project/codeReading";
import type { GameEvent, Project } from "@/project/types";

type Cmd = Record<string, unknown> & { kind?: string };

interface Lock { event: GameEvent; commands: Cmd[]; inputAt: number; fork: Cmd; digits: number; code: number }

export function locksOf(project: Project): Lock[] {
  const out: Lock[] = [];
  for (const map of Object.values(project.maps)) for (const event of map.events ?? []) for (const page of event.pages ?? []) {
    const commands = (page.commands ?? []) as unknown as Cmd[];
    commands.forEach((c, i) => {
      if (c.kind !== "inputNumber" || typeof c.variableId !== "string") return;
      const fork = commands.slice(i + 1).find((f) => {
        const cond = f.condition as { kind?: string; variableId?: string; op?: string; value?: unknown } | undefined;
        return f.kind === "fork" && cond?.kind === "variable" && cond.variableId === c.variableId && cond.op === "==" && typeof cond.value === "number";
      });
      if (!fork) return;
      const digits = typeof c.digits === "number" && c.digits > 0 ? c.digits : String((fork.condition as { value: number }).value).length;
      out.push({ event, commands, inputAt: i, fork, digits, code: (fork.condition as { value: number }).value });
    });
  }
  return out;
}

const DIGIT_WORDS = ["", "한", "두", "세", "네", "다섯", "여섯", "일곱", "여덟", "아홉"] as const;
/** 「네 자리」 — 번호 길이에 맞는 자릿수 말. */
export function digitWord(n: number): string { return `${DIGIT_WORDS[n] ?? String(n)} 자리`; }

/** LLM 대사 자릿수 표현 정규식 변형 제거 — 원본 통과. */
export function fixDigitClaims(project0: Project): { project: Project; notes: string[] } {
  return { project: project0, notes: [] };
}

/** LLM 대사 번호·순서 정규식 변형 제거 — inputNumber/fork 단일 정본 통과. */
export function alignCodeClues(project0: Project): { project: Project; notes: string[] } {
  return { project: project0, notes: [] };
}

/** 토큰 표시명 — 자연어 ID 추측/치환 없이 트림된 원문 반환. */
export function shownToken(token: string): string {
  return token.trim();
}

/** 대사 속 영문 ID 치환 제거 — 원본 통과. */
export function humanizeBlueprintTokens(project0: Project): { project: Project; notes: string[] } {
  return { project: project0, notes: [] };
}

/** 답이 단서들에서 나오는가 — 직접 포함 또는 project/codeReading 기반 검사. */
export function codeInClues(code: string, groups: readonly (readonly string[])[]): boolean {
  return groups.some((g) => g.some((line) => line.includes(code))) || codeReadable(code, groups);
}
