// 이 요청의 묶음 밖 v2 도구를 턴 중간에 싣는다 — 동사 결과·관문 글이 이름으로 이른 도구를 모델이 부를 수 있어야 한다.
// 2026-11-12 Haiku 깔기 24(harbor · village-chief-house): 장소만 까는 요청에는 create_transfer_pair 가 없는데 make_place 결과와 관문이 그 도구를 일렀다 —
// 모델이 이름으로 부르자 «there is no tool named» 가 돌아왔고, 방을 마을과 잇지 못한 채 할 일 다섯이 막혔다.
import type { PiToolShape } from "@/ai/piAgent/toolAdapter";
import { englishToolCopy } from "../tools/toolExposure";
import type { TurnContext } from "./context";
import { emitV2Flow } from "./flowLog";

// 2026-11-16 db-review B #2: 전에는 «쓰기 요청» 판정(요청 낱말 정규식)일 때만 지었다 — 「안 쓰는 스킬 정리해서 지워 줘」가 질문으로 갈려
// 이름으로 부른 delete·prune 도구가 «없다» 가 됐다. 이제 요청이 읽기 전용(readOnly — 사용자가 고른 모드)일 때만 막는다. 낱말 짐작이 빗나가도 쓰기 도구는 닿는다.
export function turnLateTools(turn: Pick<TurnContext, "session" | "state" | "toolNames" | "request"> & Partial<Pick<TurnContext, "options">>) {
  const { session, state, toolNames, request, options } = turn;
  const canWrite = !request.readOnly;
  /** 필요할 때 싣는 표에 있으면 그 사본, 없으면(읽기 전용이 아닌 요청) v2 도구 묶음에서 같은 감싸개로 하나 지어 표에 올린다. 처음부터 실린 도구·v2 에 없는 이름은 undefined. */
  const lateTool = (name: string): PiToolShape | undefined => {
    const emit = state.liveEnv?.emit ?? options?.onEvent;
    const exposure = state.exposure;
    if (!exposure) return undefined;
    const have = exposure.lazy.get(name);
    if (have) {
      emitV2Flow(emit, {
        stage: "late_tool",
        where: "src/ai/v2/turn/lateTools.ts#lateTool",
        decision: "hit_lazy_pool",
        summary: `지연 도구 조회 적중 · ${name}`,
        inputs: { name, canWrite },
      });
      return have;
    }
    if (!canWrite || exposure.tools.some((t) => t.name === name)) {
      if (!canWrite) {
        emitV2Flow(emit, {
          stage: "late_tool",
          where: "src/ai/v2/turn/lateTools.ts#lateTool",
          decision: "blocked_readonly",
          summary: `지연 도구 생성 차단(읽기 전용) · ${name}`,
          why: "request.readOnly=true",
          inputs: { name, canWrite },
          ok: false,
        });
      }
      return undefined;
    }
    const made = session.repairTool?.(name);
    if (!made || !session.loop.wrapLate) {
      emitV2Flow(emit, {
        stage: "late_tool",
        where: "src/ai/v2/turn/lateTools.ts#lateTool",
        decision: "not_found_in_v2",
        summary: `지연 도구 없음 · ${name}`,
        inputs: { name, hasMade: Boolean(made), hasWrapLate: Boolean(session.loop.wrapLate) },
        ok: false,
      });
      return undefined;
    }
    const tool = englishToolCopy(session.loop.wrapLate(made), false);
    toolNames.add(name);
    exposure.lazy.set(name, tool);
    emitV2Flow(emit, {
      stage: "late_tool",
      where: "src/ai/v2/turn/lateTools.ts#lateTool",
      decision: "created_on_demand",
      summary: `묶음 밖 v2 도구 즉석 생성 · ${name}`,
      why: "초기 노출·lazy 표에 없던 도구를 이름 호출/복구로 즉석 등록",
      inputs: { name, canWrite },
    });
    return tool;
  };
  return { lateTool };
}
