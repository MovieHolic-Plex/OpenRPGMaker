// 개발 에이전트 디버깅용 이벤트 흐름 로그(Event Flow Trace) 헬퍼.
//
// 원칙:
// 1. 조금 중복되더라도 각 결정 지점(stage)마다 「어느 파일/함수(where)에서, 어떤 입력(inputs)으로,
//    무슨 분기(decision)를 왜(why) 택했고, 그 결과(effect)가 무엇인지」를 자급자족으로 남긴다.
// 2. 전송은 기존 PiAgentEvent(execution_status, name = "v2.flow.<stage>") 를 그대로 쓴다 —
//    스트림 규약을 깨지 않고 ActivityTrace 로 수렴되며, activityTrace.ts 가 kind:"flow" 로 분류해
//    일반 사용자 UI(간단히/자세히 보기)는 오염시키지 않으면서 원클릭 복사 로그에는 전문이 담긴다.
import type { PiAgentEvent } from "../../piAgent/protocol";

export interface FlowLogEntry {
  /** 흐름 단계 이름 — 이벤트 이름은 `v2.flow.${stage}` 가 된다. */
  readonly stage: string;
  /** 개발 에이전트가 바로 열 수 있는 소스 좌표 (예: `src/ai/v2/turn/afterMain.ts#afterMain`). */
  readonly where: string;
  /** 내린 결정/분기 식별자 (예: `require_declare_turn`, `direct_clean_exit`). */
  readonly decision: string;
  /** 한 줄 요약 (한국어/키워드 혼합 가능). */
  readonly summary: string;
  /** 그 분기를 탄 구체적 사유. */
  readonly why?: string;
  /** 사용자 프롬프트 미리보기(중복 허용 — 앞뒤 문맥 없이도 이 이벤트만으로 요청 파악). */
  readonly prompt?: string;
  /** 분기 판정에 사용한 입력 상태들. */
  readonly inputs?: unknown;
  /** 결정이 만든 효과(열린/숨긴 도구, 추가 카드, 바뀐 상태, 보낸 지시 등). */
  readonly effect?: unknown;
  /** 실패/차단/재시도성 분기면 false. 기본 true. */
  readonly ok?: boolean;
}

export const FLOW_EVENT_PREFIX = "v2.flow.";
export const CLIENT_FLOW_EVENT_PREFIX = "flow.";

export function isFlowStatusName(name: string): boolean {
  return name.startsWith(FLOW_EVENT_PREFIX) || name.startsWith(CLIENT_FLOW_EVENT_PREFIX);
}

export function promptSnippet(task: unknown, max = 280): string | undefined {
  if (typeof task !== "string") return undefined;
  const clean = task.replace(/\s+/gu, " ").trim();
  if (!clean) return undefined;
  return clean.length > max ? `${clean.slice(0, max)}…` : clean;
}

export function cardHeadings(cards: readonly string[]): string[] {
  return cards.map((card, idx) => {
    const first = card.split("\n").map((line) => line.trim()).find(Boolean) ?? `(card #${idx + 1})`;
    return first.length > 100 ? `${first.slice(0, 100)}…` : first;
  });
}

export function buildFlowEvent(entry: FlowLogEntry, prefix: string = FLOW_EVENT_PREFIX): PiAgentEvent {
  const prompt = promptSnippet(entry.prompt);
  return {
    type: "execution_status",
    name: `${prefix}${entry.stage}`,
    ok: entry.ok ?? true,
    at: Date.now(),
    summary: `[${entry.stage}] ${entry.decision} — ${entry.summary}`.slice(0, 500),
    data: {
      stage: entry.stage,
      where: entry.where,
      decision: entry.decision,
      ...(entry.why ? { why: entry.why } : {}),
      ...(prompt ? { prompt } : {}),
      ...(entry.inputs !== undefined ? { inputs: entry.inputs } : {}),
      ...(entry.effect !== undefined ? { effect: entry.effect } : {}),
    },
  };
}

export function emitV2Flow(emit: ((event: PiAgentEvent) => void) | undefined, entry: FlowLogEntry): void {
  if (!emit) return;
  try {
    emit(buildFlowEvent(entry, FLOW_EVENT_PREFIX));
  } catch {
    // 흐름 로그 발행 실패는 실행을 막지 않는다.
  }
}
