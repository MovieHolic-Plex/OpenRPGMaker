// 실행기 이벤트를 옆에서 모은다 — 검토자의 재료(도구 기록)와 마지막 보고 초안. 제공자 오류 문장은 보고로 받지 않는다. 2026-11-11 리팩토링 R3: runAssistantV2 에서 옮겼다.
import type { PiAgentEvent } from "../../piAgent/protocol";
import { assembledReport, isProviderErrorReply } from "../judge/finalReport";
import type { TurnContext } from "./context";
import { emitV2Flow } from "./flowLog";

/** onEvent = 실행기가 내는 이벤트를 받아 도구 기록·보고 초안을 적고 사용자 화면으로 흘려보낸다. */
export function turnEvents(turn: TurnContext) {
  const { request, options, state, calls, argsById, store } = turn;
  const onEvent = (event: PiAgentEvent) => {
    if (event.type === "tool_start") argsById.set(event.id, event.args);
    else if (event.type === "tool_end") {
      const args = argsById.get(event.id);
      calls.push({ name: event.name, ok: event.ok, args, summary: event.summary });
      argsById.delete(event.id);
      if (!event.ok) {
        emitV2Flow(options.onEvent, {
          stage: "tool.failed",
          where: "src/ai/v2/turn/events.ts#onEvent",
          decision: `tool_error:${event.name}`,
          summary: `도구 실패 · ${event.name} — ${event.summary.slice(0, 180)}`,
          prompt: request.task,
          inputs: {
            tool: event.name,
            args,
            declared: state.declared,
            reinjections: state.reinjections,
            todoCounts: store.counts(),
            callIndex: calls.length,
          },
          effect: { summary: event.summary, durationMs: event.durationMs ?? null },
          ok: false,
        });
      }
    } else if (event.type === "assistant") {
      // 제공자 일반 오류 문장(«Sorry, something went wrong» 등)은 보고가 아니다 — 대화창에 보내지 않는다. 그러면 앞의 정직한 보고가 마지막 답으로 남는다.
      // 앞에 보고가 하나도 없으면 실제 프로젝트 상태로 조립한 보고를 대신 보낸다(2026-10-28 mt3 flash·mt2 argon escape).
      if (isProviderErrorReply(event.text)) {
        options.onEvent?.({ type: "execution_status", name: "v2.answer.provider_error", ok: false, at: Date.now(), summary: `모델이 보고 대신 제공자 오류 문장을 돌려줌 — 최종 답으로 쓰지 않음: ${JSON.stringify(event.text.trim().slice(0, 120))}` });
        emitV2Flow(options.onEvent, {
          stage: "answer.draft",
          where: "src/ai/v2/turn/events.ts#onEvent",
          decision: "provider_error_filtered",
          summary: `제공자 오류 문장 걸러냄 · 대체 보고=${!state.draft}`,
          inputs: { rawPreview: event.text.trim().slice(0, 200), hadPriorDraft: Boolean(state.draft), callsCount: calls.length },
          ok: false,
        });
        if (!state.draft) { state.draft = assembledReport(lastProject()); options.onEvent?.({ type: "assistant", text: state.draft }); }
        return;
      }
      state.draft = event.text;
      emitV2Flow(options.onEvent, {
        stage: "answer.draft",
        where: "src/ai/v2/turn/events.ts#onEvent",
        decision: "draft_accepted",
        summary: `모델 응답 수신 · ${event.text.length}자 · 도구 호출 누적 ${calls.length}회 · 열린 할 일 ${store.openCount()}`,
        inputs: { declared: state.declared, callsCount: calls.length, openTodos: store.openCount(), reinjections: state.reinjections },
        effect: { chars: event.text.length, preview: event.text.trim().slice(0, 320) },
      });
    }
    options.onEvent?.(event);
  };
  const lastProject = () => state.liveEnv?.ctx.project ?? request.project;
  return { onEvent };
}
