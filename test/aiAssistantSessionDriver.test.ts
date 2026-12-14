// 자율 실행 드라이버(todo 2) — aiAssistantSession.test.ts 에서 나눴다(2026-12-14, 샤드 균형). 도우미는 support/aiAssistantSessionHarness.
import { cooperativeNodeYield } from "./cooperativeNodeYield";
import { approvedReviewResponse, independentReviewPayload } from "./independentReviewFixture";
import { afterEach, describe, expect, it, vi } from "vitest";
import { store } from "@/project/store";
import { type ChatRequest, type ChatResult, ORCH_AUTO, ORCH_GOAL, RESUME_JSON, THREE_ITEM_PLAN, THREE_ITEM_PLAN_JSON, exhausted, finalResult, installMilestoneHermeticEnv, load, statusTexts, titleWrite, toolCallResult } from "./support/aiAssistantSessionHarness";

// Tests here build the ~63MB blank project (createBlankProject) and drive assistant sessions or editor
// panels over it, fingerprinting/copying it per session. Under ci-full load (8 workers on 4-core runners)
// single tests measured 10-50s, past vitest's 15s default, so the budget is raised for this file only.
vi.setConfig({ testTimeout: 120_000 });

afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
});


// ── 자율 실행 드라이버(todo 2: 턴 간 자동 계속 + 48단계 예산) ─────────────────────
// 계약: sendUserMessage(..., { autonomous }) 로 진입한 런은 턴이 끝난 뒤
// (계획 미완료 && 예산 잔여 && 대기 사용자 메시지 없음 && 중단 아님)인 동안
// 하니스가 스스로 다음 턴을 송신한다. 사용자 우선: peekPendingUserMessage 훅이
// 문자열을 반환하면 드라이버는 송신하지 않고 패널의 기존 드레인 루프가 전달한다.
// 패널 배선 계약의 세션 레벨 검증(원래 DOM 테스트는 llmClient 실경로와 충돌해 제거 —
// 이 블록이 (e)peek→일시정지, (e-2)비문자→null 취급, (f-2)chat 모드 미가동을 검증한다).
describe("자율 실행 드라이버", () => {
  it("(a) 3항목 계획이 자동 계속 턴으로 완료된다 — 수동 송신 0건", async () => {
    const { AssistantSession, createBlankProject } = await load();
    // maxToolCalls=4 로 한 턴이 결정적으로 상한 도달로 끝난다(라운드: planner는 라운드 카운트 밖).
    // 드라이버의 합성 「계속」 턴은 플래너 왕복을 태우지 않는다(2026-09-03) — 그래서 resume 응답이 없다.
    // 턴1: new_plan(set_work_plan + t1 완료) → 라운드 상한. 턴2: t2 → 상한. 턴3: t3 → 완료 보고.
    const steps: ChatResult[] = [
      finalResult(THREE_ITEM_PLAN_JSON),
      toolCallResult("set_work_plan", THREE_ITEM_PLAN, "c_plan"),
      titleWrite("c_t1", "t1"),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
      titleWrite("c_t2", "t2"),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
      titleWrite("c_t3", "t3"),
      finalResult("모든 항목을 완료했습니다."),
    ];
    let index = 0;
    const chat = async (_config: unknown, request: ChatRequest): Promise<ChatResult> => {
      const approval = approvedReviewResponse(request);
      if (approval) return approval;
      if (index >= steps.length) exhausted();
      return steps[index++]!;
    };
    // 검수된 자율 배치만 적용되며 실제 LegacyDb 대신 세션·store를 같은 fixture로 초기화한다.
    const project = createBlankProject();
    installMilestoneHermeticEnv(project);
    const session = new AssistantSession(project, { yieldToUi: cooperativeNodeYield, config: ORCH_AUTO, chat });

    const result = await session.sendUserMessage("타이틀을 3단계로 개선해줘", () => {}, undefined, { autonomous: true });

    const items = session.getWorkPlan()!.layers.flatMap((l) => l.items);
    expect(items.map((i) => i.status)).toEqual(["done", "done", "done"]);
    const statuses = statusTexts(session);
    expect(statuses.some((t) => t.includes("agent_run:auto-continue"))).toBe(true);
    expect(result.stoppedReason, result.error).toBe("final");
    expect(result.review?.status).toBe("approved");
    // 모델의 마지막 말이 본문이고 결정적 검사 결과가 뒤에 한 줄로 붙는다.
    expect(result.assistantText).toContain(result.review!.summary);
    expect(result.appliedCalls?.map(call => call.args.title)).toEqual(["t1", "t2", "t3"]);
    // Planner + writer: 11 calls across three turns. 검수 모델 호출은 없다 — 예산(라운드 상한)으로 끝난 두 턴과
    // 마지막 final 턴이 각각 결정적 검사를 한 번씩 받는다.
    expect(index).toBe(11);
    expect(statuses.filter(text => text.startsWith("deterministic-review "))).toHaveLength(3);
    expect(statuses.filter(text => text.startsWith("예산 소진 초안 적용 — "))).toHaveLength(2);
    expect(statuses.filter((t) => t.startsWith("planner:start")).length).toBe(1);
    expect(statuses.filter((t) => t.includes("planner:skip driver-continue")).length).toBe(2);
    // 진행이 있는 항목은 막지 않는다 — 쓰기가 성공할 때마다 항목별 시도 수가 0으로 돌아간다.
    expect(statuses.some((t) => t.startsWith("ralph:stalled"))).toBe(false);
  }, 120000);

  it("(b) 총 예산 48 소진 시 agent_run_budget_exhausted 감사를 남기고 멈춘다", async () => {
    const { AssistantSession, createBlankProject, AGENT_RUN_MAX_TOTAL_STEPS } = await load();
    expect(AGENT_RUN_MAX_TOTAL_STEPS).toBe(48);
    const NEVER_PLAN = { goal: "끝나지 않는 목표", layers: [{ title: "L", items: [{ title: "무한", instruction: "완료 불가" }] }] };
    const steps: ChatResult[] = [
      finalResult(JSON.stringify({ action: "new_plan", ...NEVER_PLAN })),
      toolCallResult("set_work_plan", NEVER_PLAN, "c_plan"),
    ];
    let bodyTurns = 0;
    // 라운드 상한 4 = 드라이버 턴마다 본문 콜 4회. 각 턴의 첫 콜은 실제 쓰기다 — 저작은 진행되지만
    // 항목의 완료 조건은 영원히 충족되지 않는 상태(2026-09-03 교착 차단은 **무진행**만 막는다).
    const chat = async (_config: unknown, req: ChatRequest): Promise<ChatResult> => {
      if (!req.tools || req.tools.length === 0) return finalResult(RESUME_JSON);
      if (steps.length > 0) return steps.shift()!;
      bodyTurns += 1;
      if (bodyTurns % 4 === 1) return titleWrite(`c_b${bodyTurns}`, `진행 ${bodyTurns}`);
      return finalResult(`아직 진행 중입니다(턴 ${bodyTurns}). 계속 진행이 필요합니다.`);
    };
    const session = new AssistantSession(createBlankProject(), { yieldToUi: cooperativeNodeYield, config: ORCH_AUTO, chat });

    await session.sendUserMessage(`${ORCH_GOAL}끝나지 않는 목표를 처리해줘`, () => {}, undefined, { autonomous: true });

    const statuses = statusTexts(session);
    expect(statuses.some((t) => t.includes("agent_run_budget_exhausted"))).toBe(true);
    // 48회까지 자동 계속하고 49번째는 송신하지 않는다 — 본문 턴 = 초기 1 + 자동 48.
    expect(statuses.filter((t) => t.includes("agent_run:auto-continue")).length).toBe(48);
    // 진행이 계속되는 동안은 교착으로 판정하지 않는다.
    expect(statuses.some((t) => t.startsWith("ralph:stalled"))).toBe(false);
  }, 300000);

  it("(c) 턴이 사용자 질문으로 끝나면 드라이버는 자동 송신하지 않고 일시정지한다", async () => {
    const { AssistantSession, createBlankProject } = await load();
    const steps: ChatResult[] = [
      finalResult(THREE_ITEM_PLAN_JSON),
      toolCallResult("set_work_plan", THREE_ITEM_PLAN, "c_plan"),
      titleWrite("c_t1", "t1"),
      finalResult("어떤 분위기로 바꿀까요?\n[선택지] 밝은 | 어두운"),
    ];
    let index = 0;
    const chat = async (_config: unknown, request: ChatRequest): Promise<ChatResult> => {
      const review = independentReviewPayload(request);
      if (review) return finalResult(JSON.stringify({ revision: review.revision, verdict: "approved",
        summary: "1차 제목은 검수했습니다. 어떤 분위기로 바꿀까요?\n[선택지] 밝은 | 어두운", findings: [] }));
      if (index >= steps.length) exhausted();
      return steps[index++]!;
    };
    // 질문으로 멈추기 전 검수된 t1만 적용할 수 있도록 헤르메틱 env 설치.
    const project = createBlankProject();
    installMilestoneHermeticEnv(project);
    const session = new AssistantSession(project, { yieldToUi: cooperativeNodeYield, config: ORCH_AUTO, chat });

    const result = await session.sendUserMessage("타이틀을 3단계로 개선해줘", () => {}, undefined, { autonomous: true });

    expect(result.stoppedReason, result.error).toBe("final");
    expect(result.review?.status).toBe("approved");
    expect(result.assistantText).toContain("[선택지]");
    expect(result.appliedCalls?.map(call => call.args.title)).toEqual(["t1"]);
    expect(session.getWorkPlan()!.layers.flatMap(layer => layer.items).filter(item => item.status === "done")).toHaveLength(1);
    expect(index).toBe(4); // 스크립트 소진 = 자동 송신 0건.
    expect(statusTexts(session).some((t) => t.includes("agent_run:auto-continue"))).toBe(false);
  }, 120000);

  it("(d) 런 중 중단이면 드라이버는 즉시 멈추고 추가 송신이 없다", async () => {
    const { AssistantSession, createBlankProject } = await load();
    const controller = new AbortController();
    const steps: ChatResult[] = [
      finalResult(THREE_ITEM_PLAN_JSON),
      toolCallResult("set_work_plan", THREE_ITEM_PLAN, "c_plan"),
      titleWrite("c_t1", "t1"),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
      finalResult(RESUME_JSON),
      titleWrite("c_t2", "t2"),
    ];
    let index = 0;
    const chat = async (_config: unknown, request: ChatRequest): Promise<ChatResult> => {
      const approval = approvedReviewResponse(request);
      if (approval) return approval;
      if (index >= steps.length) exhausted();
      return steps[index++]!;
    };
    const project = createBlankProject();
    installMilestoneHermeticEnv(project);
    const session = new AssistantSession(project, { yieldToUi: cooperativeNodeYield, config: ORCH_AUTO, chat });
    let autoContinued = false;

    const promise = session.sendUserMessage(
      "타이틀을 3단계로 개선해줘",
      (event) => {
        if (event.type === "status" && event.text.includes("agent_run:auto-continue")) autoContinued = true;
      },
      controller.signal,
      { autonomous: true }
    );
    controller.abort();
    await promise;

    expect(autoContinued).toBe(false);
    expect(statusTexts(session).some((t) => t.includes("agent_run:auto-continue"))).toBe(false);
  }, 120000);

  it("(e) peekPendingUserMessage 가 문자열을 반환하면 드라이버가 멈추고 다음 턴에 계획 완료까지 재개한다", async () => {
    const { AssistantSession, createBlankProject } = await load();
    let pending: string | null = null;
    const firstSteps: ChatResult[] = [
      finalResult(THREE_ITEM_PLAN_JSON),
      toolCallResult("set_work_plan", THREE_ITEM_PLAN, "c_plan"),
      titleWrite("c_t1", "t1"),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
    ];
    let steps = firstSteps;
    let index = 0;
    const chat = async (_config: unknown, request: ChatRequest): Promise<ChatResult> => {
      const approval = approvedReviewResponse(request);
      if (approval) return approval;
      if (index >= steps.length) exhausted();
      return steps[index++]!;
    };
    // 훅 주입(생성자 옵션) — peek 만 하고 dequeue 하지 않는다.
    const project = createBlankProject();
    installMilestoneHermeticEnv(project);
    const session = new AssistantSession(project, { yieldToUi: cooperativeNodeYield,
      config: ORCH_AUTO,
      peekPendingUserMessage: () => pending,
      chat,
    });

    // 턴1 종료 시점에 큐에 사용자 메시지가 있다 — 드라이버는 peek 로 보고 송신을 쉰다.
    pending = "중간 지시";
    await session.sendUserMessage("타이틀을 3단계로 개선해줘", () => {}, undefined, { autonomous: true });

    expect(index).toBe(5); // 스크립트 소진 = 턴1 이후 LLM 호출 0건(플래너1+본문4).
    const statuses1 = statusTexts(session);
    expect(statuses1.some((t) => t.includes("agent_run:paused-user-message"))).toBe(true);
    expect(statuses1.some((t) => t.includes("agent_run:auto-continue"))).toBe(false);

    // 패널의 기존 드레인 루프가 큐의 메시지를 전달한 뒤(여기선 계속), 계획이 여전히 미완료면 런 재개.
    pending = null;
    // 사용자가 직접 친 「계속」은 사용자 턴이므로 플래너가 한 번 돈다(resume). 그 뒤 드라이버 턴은 왕복 없음.
    steps = [
      finalResult(RESUME_JSON),
      titleWrite("c_t2", "t2"),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
      titleWrite("c_t3", "t3"),
      finalResult("모든 항목을 완료했습니다."),
    ];
    index = 0;
    const result = await session.sendUserMessage("계속", () => {}, undefined, { autonomous: true });

    expect(result.stoppedReason, result.error).toBe("final");
    expect(result.review?.status).toBe("approved");
    expect(store.getCurrent().meta.title).toBe("t3");
    const items = session.getWorkPlan()!.layers.flatMap((l) => l.items);
    expect(items.map((i) => i.status)).toEqual(["done", "done", "done"]);
  }, 120000);

  it("(e-2) peek 훅이 비문자(가비지)를 반환하면 null 로 취급해 실행을 계속한다", async () => {
    const { AssistantSession, createBlankProject } = await load();
    const garbage = ["", "   ", null, undefined, 42, {}, []] as unknown[];
    let gi = 0;
    const steps: ChatResult[] = [
      finalResult(THREE_ITEM_PLAN_JSON),
      toolCallResult("set_work_plan", THREE_ITEM_PLAN, "c_plan"),
      titleWrite("c_t1", "t1"),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
      titleWrite("c_t2", "t2"),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
      titleWrite("c_t3", "t3"),
      finalResult("모든 항목을 완료했습니다."),
    ];
    let index = 0;
    const chat = async (_config: unknown, request: ChatRequest): Promise<ChatResult> => {
      const approval = approvedReviewResponse(request);
      if (approval) return approval;
      if (index >= steps.length) exhausted();
      return steps[index++]!;
    };
    const project = createBlankProject();
    installMilestoneHermeticEnv(project);
    const session = new AssistantSession(project, { yieldToUi: cooperativeNodeYield,
      config: ORCH_AUTO,
      peekPendingUserMessage: () => (gi < garbage.length ? (garbage[gi++] as string) : null),
      chat,
    });

    await session.sendUserMessage("타이틀을 3단계로 개선해줘", () => {}, undefined, { autonomous: true });

    const statuses = statusTexts(session);
    expect(statuses.some((t) => t.includes("agent_run:auto-continue"))).toBe(true);
    expect(statuses.some((t) => t.includes("agent_run:paused-user-message"))).toBe(false);
    const items = session.getWorkPlan()!.layers.flatMap((l) => l.items);
    expect(items.map((i) => i.status)).toEqual(["done", "done", "done"]);
  }, 120000);

  it("(f) autonomous:false 로 명시적으로 끄면 드라이버 없이 종전대로 턴 1개로 끝난다", async () => {
    const { AssistantSession, createBlankProject } = await load();
    const steps: ChatResult[] = [
      finalResult(THREE_ITEM_PLAN_JSON),
      toolCallResult("set_work_plan", THREE_ITEM_PLAN, "c_plan"),
      titleWrite("c_t1", "t1"),
      finalResult("진행합니다."),
    ];
    let index = 0;
    const chat = async (_config: unknown, request: ChatRequest): Promise<ChatResult> => {
      const approval = approvedReviewResponse(request);
      if (approval) return approval;
      if (index >= steps.length) exhausted();
      return steps[index++]!;
    };
    const session = new AssistantSession(createBlankProject(), { yieldToUi: cooperativeNodeYield, config: ORCH_AUTO, chat });

    // 플래그 미지정(기존 호출처)도 종전대로 턴 1개 — 자율 드라이버는 명시 진입만 켠다.
    await session.sendUserMessage("타이틀을 3단계로 개선해줘", () => {});

    expect(index).toBe(4);
    expect(statusTexts(session).some((t) => t.includes("agent_run:"))).toBe(false);
  }, 120000);

  it("(f-2) agentMode chat + 플래그 미지정이면 드라이버가 켜지지 않는다(레거시 수동 계속)", async () => {
    const { AssistantSession, createBlankProject } = await load();
    const steps: ChatResult[] = [
      finalResult(THREE_ITEM_PLAN_JSON),
      toolCallResult("set_work_plan", THREE_ITEM_PLAN, "c_plan"),
      titleWrite("c_t1", "t1"),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
      finalResult("이어서 진행합니다."),
    ];
    let index = 0;
    const chat = async (_config: unknown, request: ChatRequest): Promise<ChatResult> => {
      const approval = approvedReviewResponse(request);
      if (approval) return approval;
      if (index >= steps.length) exhausted();
      return steps[index++]!;
    };
    // agentMode "chat" — 패널은 autonomous:false 를 주므로(설정 기준) 같은 계약을 세션에서 직접 고정한다.
    const session = new AssistantSession(createBlankProject(), { yieldToUi: cooperativeNodeYield,
      config: { ...ORCH_AUTO, agentMode: "chat" as const },
      chat,
    });

    await session.sendUserMessage("타이틀을 3단계로 개선해줘", () => {});

    // 계획이 미완료로 남아도 턴 1개(본문 4라운드)로 끝난다 — 자동 계속 없음.
    expect(index).toBe(5);
    const items = session.getWorkPlan()!.layers.flatMap((l) => l.items);
    expect(items.filter((i) => i.status === "done").length).toBe(1);
    expect(statusTexts(session).some((t) => t.includes("agent_run:"))).toBe(false);
  }, 120000);
});
