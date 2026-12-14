// 자율 실행 드라이버 — 예산 재가동(48단계 × 2라운드, ci 약 480초) 한 건만 따로 둔다(2026-12-14, 샤드 균형).
import { cooperativeNodeYield } from "./cooperativeNodeYield";
import { afterEach, describe, expect, it, vi } from "vitest";
import { type ChatRequest, type ChatResult, ORCH_AUTO, ORCH_GOAL, RESUME_JSON, finalResult, load, statusTexts, titleWrite, toolCallResult } from "./support/aiAssistantSessionHarness";

// Tests here build the ~63MB blank project (createBlankProject) and drive assistant sessions or editor
// panels over it, fingerprinting/copying it per session. Under ci-full load (8 workers on 4-core runners)
// single tests measured 10-50s, past vitest's 15s default, so the budget is raised for this file only.
vi.setConfig({ testTimeout: 120_000 });

afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
});

describe("자율 실행 드라이버", () => {
  it("예산 소진 후 사용자 계속 메시지는 예산을 재가동(re-arm)한다", async () => {
    const { AssistantSession, createBlankProject, AGENT_RUN_MAX_TOTAL_STEPS } = await load();
    const NEVER_PLAN = { goal: "끝나지 않는 목표", layers: [{ title: "L", items: [{ title: "무한", instruction: "완료 불가" }] }] };
    let bodyTurns = 0;
    const chat = async (_config: unknown, req: ChatRequest): Promise<ChatResult> => {
      if (!req.tools || req.tools.length === 0) return finalResult(RESUME_JSON);
      if (bodyTurns === 0) {
        bodyTurns += 1;
        return toolCallResult("set_work_plan", NEVER_PLAN, "c_plan");
      }
      bodyTurns += 1;
      // 턴마다 쓰기가 한 번 성공한다 — 진행은 있고 완료 조건만 영원히 미충족인 상태.
      if (bodyTurns % 4 === 1) return titleWrite(`c_r${bodyTurns}`, `재가동 ${bodyTurns}`);
      return finalResult(`이어서 진행합니다(${bodyTurns}).`);
    };
    const session = new AssistantSession(createBlankProject(), { yieldToUi: cooperativeNodeYield, config: ORCH_AUTO, chat });

    await session.sendUserMessage(`${ORCH_GOAL}끝나지 않는 목표를 처리해줘`, () => {}, undefined, { autonomous: true });
    let statuses = statusTexts(session);
    expect(statuses.filter((t) => t.includes("agent_run:auto-continue")).length).toBe(AGENT_RUN_MAX_TOTAL_STEPS);

    // "계속" — 수동 경로 그대로 재개하고 예산 카운터는 리셋(다시 최대치만큼 계속 가능).
    await session.sendUserMessage("계속", () => {}, undefined, { autonomous: true });
    statuses = statusTexts(session);
    expect(statuses.filter((t) => t.includes("agent_run:auto-continue")).length).toBe(AGENT_RUN_MAX_TOTAL_STEPS * 2);
    expect(statuses.filter((t) => t.includes("agent_run_budget_exhausted")).length).toBe(2);
  }, 1_200_000); // 48 단계 × 2 라운드 — 형제 (b)(48 단계)가 ci 에서 286초라 96 단계는 600초 상한을 넘는다(42446009926: 605s 에서 시간 초과).
});
