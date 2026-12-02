// 패널 배선: 자율성 다이얼 하나가 Pi 실행 옵션(쓰기 금지·계획만·턴 상한·추론)을 유도한다.
// 예전의 모드 3칩(지시/질문/계획)은 없다 — 「질문」은 다이얼 readonly, 「계획」은 confirm(planOnly).
// 여기서는 `runPiCommand` 를 가로채 **패널이 넘기는 값**만 본다(명령 내부는 piAgentCommandLoop 테스트가 본다).
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { clearConversations, conversationScopeKey, listConversations, loadConversation, saveConversation, type ConversationRecord } from "@/ai/conversationStore";
import type { AuditEntry } from "@/ai/assistantSession";
import { mapRunQueue, resetMapRunQueueForTests } from "@/editor/aiMapRunQueue";
import { PI_RUN_IN_FLIGHT } from "@/ai/piAgent/runResume";
import { AssistantSession } from "@/ai/assistantSession";
import { AI_CONFIG_STORAGE_KEY, defaultAiConfig, loadAiConfig, saveAiConfig } from "@/ai/llmClient";
import { openAiThread } from "@/editor/aiAssistantBridge";
import { requestAiRegionHandoff } from "@/editor/aiRegionHandoff";
import { editorState } from "@/editor/editorState";
import { openAssistantDecisions, requestAssistantDecision } from "@/editor/panels/aiDecisionPrompt";
import { deleteThread, openLead, openThread, renameThread, renderAiChatPanel, startThreadFor, teardownAiChatPanel, whenAiChatPanelSettled } from "@/editor/panels/aiChatPanel";
import { renderEventAiAssist } from "@/editor/panels/eventEditor/aiAssist";
import { activeTools } from "@/editor/tools";
import type { IntentDeclaration } from "@/ai/intentDeclaration";
import { runPiCommand } from "@/editor/panels/aiPiAgentCommand";
import { createBlankProject } from "@/project/defaults";
import { store } from "@/project/store";
import type { EventPage } from "@/project/types";
import { findByTestId, installFakeDom, type FakeElement } from "./fakeDom";

vi.mock("@/editor/panels/aiPiAgentCommand", async (importOriginal) => ({
  ...(await importOriginal<typeof import("@/editor/panels/aiPiAgentCommand")>()),
  runPiCommand: vi.fn(async () => true),
}));

// 의도 선언의 판정만 고정한다 — 나머지(buildIntentFacts·createLlmIntentDeclarer)는 실물을 쓴다.
// 의도 선언의 판정만 고정한다 — 나머지(buildIntentFacts·createLlmIntentDeclarer)는 실물을 쓴다.
// wait 는 «분류 창을 붙잡아 두는» 게이트다 — 그 구간의 패널 상태를 관측하려면 분류가 끝나면 안 된다.
const intentDecl = vi.hoisted(() => ({
  mode: "other" as string, source: "llm", needsPlan: false, clarify: null as string | null,
  error: undefined as string | undefined, calls: 0, wait: null as Promise<void> | null,
  tools: [] as string[], adventure: undefined as IntentDeclaration["adventure"],
}));
vi.mock("@/ai/intentDeclarationClient", async (importOriginal) => ({
  ...(await importOriginal<typeof import("@/ai/intentDeclarationClient")>()),
  declareIntentCached: vi.fn(async () => {
    intentDecl.calls += 1;
    if (intentDecl.wait) await intentDecl.wait;
    return {
      intent: { mode: intentDecl.mode, source: intentDecl.source, needsPlan: intentDecl.needsPlan, clarify: intentDecl.clarify, tools: intentDecl.tools, adventure: intentDecl.adventure },
      error: intentDecl.error, elapsedMs: 1,
    } as never;
  }),
}));

let restoreDom: (() => void) | null = null;
let restoreWindow: (() => void) | null = null;

/**
 * 패널 렌더 경로는 window 를 요구한다 — createAiLockScrim(aiLockScrim.ts:97) 이 설정 모달 닫힘
 * 이벤트를 bare `window.addEventListener` 로 구독한다. node 환경에서 이 스텁이 없으면
 * renderAiChatPanel 자체가 ReferenceError 로 죽는다(선례: aiAutonomyRunSurface·aiClusterAssist).
 * 브리지는 aiBridge=0 으로 끈다 — 이 파일은 패널이 Pi 에 넘기는 값만 본다.
 */
function installFakeWindow(): () => void {
  const previous = globalThis.window;
  const listeners = new Map<string, Set<EventListener>>();
  Object.defineProperty(globalThis, "window", {
    configurable: true,
    writable: true,
    value: {
      location: { search: "aiBridge=0" },
      addEventListener: (type: string, listener: EventListener) => {
        const bucket = listeners.get(type) ?? new Set<EventListener>();
        bucket.add(listener);
        listeners.set(type, bucket);
      },
      removeEventListener: (type: string, listener: EventListener) => {
        listeners.get(type)?.delete(listener);
      },
      dispatchEvent: (event: Event): boolean => {
        for (const listener of listeners.get(event.type) ?? []) listener(event);
        return true;
      },
      setTimeout: (...args: Parameters<typeof setTimeout>) => globalThis.setTimeout(...args),
      clearTimeout: (...args: Parameters<typeof clearTimeout>) => globalThis.clearTimeout(...args),
      setInterval: (...args: Parameters<typeof setInterval>) => globalThis.setInterval(...args),
      clearInterval: (...args: Parameters<typeof clearInterval>) => globalThis.clearInterval(...args),
    },
  });
  return () => {
    if (previous === undefined) {
      Reflect.deleteProperty(globalThis, "window");
      return;
    }
    Object.defineProperty(globalThis, "window", { configurable: true, writable: true, value: previous });
  };
}

function installFakeLocalStorage(): void {
  const storage = new Map<string, string>();
  Object.defineProperty(globalThis, "localStorage", {
    configurable: true,
    writable: true,
    value: {
      getItem: (key: string) => storage.get(key) ?? null,
      setItem: (key: string, value: string) => void storage.set(key, String(value)),
      removeItem: (key: string) => void storage.delete(key),
      clear: () => storage.clear(),
    },
  });
}

/** 다이얼을 고른다 — 패널이 저장까지 하는 실제 경로를 그대로 탄다. */
function selectAutonomy(panel: FakeElement, level: string): void {
  const dial = findByTestId(panel, "ai-composer-autonomy");
  if (!dial) throw new Error("ai-composer-autonomy missing");
  dial.value = level;
  dial.dispatchEvent(new Event("change"));
}

/** 전송 한 번 — 호출이 «새로» 일어난 것과 턴이 정산된 것(중단 버튼이 숨은 것)을 둘 다 기다린다. */
async function send(panel: FakeElement, text: string): Promise<void> {
  const before = vi.mocked(runPiCommand).mock.calls.length;
  const input = findByTestId(panel, "ai-input") as unknown as HTMLTextAreaElement;
  input.value = text;
  findByTestId(panel, "ai-send")?.click();
  await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBeGreaterThan(before), { timeout: 2_000, interval: 5 });
  await vi.waitFor(() => expect((findByTestId(panel, "ai-abort") as unknown as { hidden?: boolean } | null)?.hidden).toBe(true));
}

const lastCommand = () => vi.mocked(runPiCommand).mock.calls.at(-1)?.[0];
const lastPlan = () => vi.mocked(runPiCommand).mock.calls.at(-1)?.[2];

/** 초기 패널은 프로젝트 상주 리드 스레드에서 시작하므로, 워커 직행(다이얼·분류·종료 4축 등)을 검증하는 테스트는 워커 스레드를 연다. */
function renderWorkerPanel(clock = () => 37_000): FakeElement {
  const panel = renderAiChatPanel({ clock }) as unknown as FakeElement;
  startThreadFor(editorState.get().currentMapId ?? null);
  return panel;
}

beforeEach(() => {
  vi.stubEnv("VITE_LLM_API_URL", "");
  vi.stubEnv("VITE_LLM_API_KEY", "");
  vi.mocked(runPiCommand).mockClear();
  intentDecl.mode = "other";
  intentDecl.tools = []; intentDecl.adventure = undefined;
  intentDecl.calls = 0;
  intentDecl.error = undefined; intentDecl.source = "llm"; intentDecl.needsPlan = false; intentDecl.clarify = null;
  intentDecl.wait = null;
  store.replace(createBlankProject());
  editorState.set({ currentMapId: null, selection: null });
  restoreDom = installFakeDom();
  // applyAiRenderWeight(aiPanelLayout.ts:220) 가 documentElement.dataset 에 쓴다 — 없으면
  // renderAiChatPanel 이 중단되고 정리 등록까지 못 해 제얰 타이머가 누다(선례: aiTilesetChangeCard).
  Object.defineProperty(document, "documentElement", { configurable: true, value: document.createElement("html") });
  restoreWindow = installFakeWindow();
  installFakeLocalStorage();
  localStorage.setItem(AI_CONFIG_STORAGE_KEY, JSON.stringify(defaultAiConfig()));
});

afterEach(async () => {
  teardownAiChatPanel();
  await clearConversations();
  restoreDom?.();
  restoreDom = null;
  restoreWindow?.();
  restoreWindow = null;
  Reflect.deleteProperty(globalThis, "localStorage");
  vi.restoreAllMocks();
  vi.unstubAllEnvs();
});

it("shows only the raw event dock prompt in the shared chat's user bubble", async () => {
  const config = { ...defaultAiConfig(), authMode: "apiKey" as const, apiKey: "sk-test",
    baseUrl: "https://example.invalid/v1", model: "stub-model" };
  saveAiConfig(config);
  const sendUserMessage = vi.spyOn(AssistantSession.prototype, "sendUserMessage")
    .mockResolvedValue({ assistantText: "초안 없음", proposedCalls: [], stoppedReason: "final" });
  const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
  const mapId = store.getCurrent().startMapId;
  const page: EventPage = {
    id: "dock-page", name: "인사", conditions: [], graphic: {}, trigger: { kind: "action" }, priority: "same",
    movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [],
  };
  const dock = renderEventAiAssist({
    mapId, eventId: "dock-event", page,
    cmdList: document.createElement("div"), stagedHost: document.createElement("div"),
    refreshListVisibility: () => {}, replaceAll: () => {}, loadConfig: () => config,
  }) as unknown as FakeElement;

  const prompt = "인사말을 추가해 줘.\n마을 이름은 여울이야.";
  findByTestId(dock, "ai-event-input")!.value = prompt;
  const generate = findByTestId(dock, "ai-event-generate")!;
  generate.click();

  await vi.waitFor(() => expect(sendUserMessage).toHaveBeenCalledTimes(1));
  expect(findByTestId(panel, "ai-command-row-user")?.firstChild?.textContent).toBe(prompt);
  expect(sendUserMessage.mock.calls[0]?.[0]).toBe(prompt);
  expect(sendUserMessage.mock.calls[0]?.[3]?.eventCommandScope).toMatchObject({ mapId, eventId: "dock-event", pageId: page.id });
  await vi.waitFor(() => expect(generate.disabled).toBe(false));
});

describe("자율성 다이얼 → Pi 실행 계획", () => {
  it("모드 3칩은 더 이상 존재하지 않는다", () => {
    // Break: 칩이 남아 있으면 같은 노브를 두 컨트롤이 만지고, 둘이 어긋날 때 어느 쪽이
    // 이기는지 사용자가 알 수 없다.
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    expect(findByTestId(panel, "ai-composer-mode")).toBeNull();
    for (const key of ["do", "ask", "plan"]) {
      expect(findByTestId(panel, `ai-composer-mode-${key}`)).toBeNull();
    }
  });

  it("추론 강도 셀렉트도 없다 — 자율성 레벨이 추론을 정한다", () => {
    // Break: 수동 추론 override 가 남아 있으면 다이얼이 저장한 프리셋 값과 갈라진다.
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    expect(findByTestId(panel, "ai-composer-reasoning")).toBeNull();
  });

  it("경로 셀렉트는 없다 — 루프는 Pi 하나다", () => {
    // Break: 셀렉트가 남으면 «조수» 라는 두 번째 루프가 UI 에 살아 있는 것처럼 보인다(세션 deprecated).
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    expect(findByTestId(panel, "ai-composer-route")).toBeNull();
  });

  it("다이얼의 읽기 전용·계획이 Pi 노브로 실린다", async () => {
    const panel = renderWorkerPanel();
    selectAutonomy(panel, "readonly");
    await send(panel, "이벤트가 몇 개지?");
    // maxTurns 는 budgetCap(도구 호출 예산)이 아니라 piMaxTurns(턴 예산)에서 온다 — 둘을
    // 같은 수로 취급하던 배선이 「균형」을 다이얼 미지정보다 나쁘게 만들었다(2026-09-17).
    expect(lastPlan()).toMatchObject({ readOnly: true, planOnly: false, maxTurns: 50 });
    // 확인(계획만)은 쓰기까지 막는다 — 계획을 세우면서 실행하면 그건 계획이 아니다.
    selectAutonomy(panel, "confirm");
    await send(panel, "마을 계획을 세워줘");
    expect(lastPlan()).toMatchObject({ readOnly: true, planOnly: true, maxTurns: 50 });
    expect(lastCommand()?.mode).toBe("single");
  });

  it("팀 비트가 실행 모드를 정하고, 조회 턴은 단독으로 돈다", async () => {
    const panel = renderWorkerPanel();
    saveAiConfig({ ...loadAiConfig(), piTeam: true });
    await send(panel, "집 한 채 지어줘");
    expect(lastCommand()?.mode).toBe("team");
    // 읽기 전용이면 팀을 켜 둬도 단독이다 — 시공·검수 팀원이 아무것도 못 하는 채로 예산만 탄다.
    selectAutonomy(panel, "readonly");
    await send(panel, "이 맵에 뭐가 있지?");
    expect(lastCommand()?.mode).toBe("single");
  });

  it("명시 /pi 는 다이얼보다 세다", async () => {
    const panel = renderWorkerPanel();
    selectAutonomy(panel, "readonly");
    await send(panel, "/pi 집 한 채 지어줘");
    // 사용자가 직접 쓴 명령이다 — 읽기 전용으로 강등하면 아무 일도 일어나지 않는다.
    expect(lastPlan()).toEqual({});
    expect(lastCommand()?.task).toBe("집 한 채 지어줘");
  });


  it("do 레벨의 질문 발화는 읽기 전용으로 승격하고 사용자에게 알린다", async () => {
    // Break: 「균형」에서 "편집하지 마" 질문에 쓰기 툴이 달려 가면 툴 미사용이 모델 선의일 뿐이다.
    intentDecl.mode = "question";
    const panel = renderWorkerPanel();
    await send(panel, "이 맵의 이름과 크기만 알려줘. 편집하지 마.");
    expect(lastPlan()).toMatchObject({ readOnly: true });
    expect(intentDecl.calls).toBeGreaterThan(0);
    // 사용자가 읽기 전용 강등을 모르면 "왜 편집이 안 되지" 가 된다 — 시스템 줄로 알린다.
    expect(findByTestId(panel, "ai-chat-log")?.textContent ?? "").toContain("프로젝트를 바꾸지 않고");
  });

  it("do 레벨의 수정 발화는 승격하지 않는다 — 오판 역방향 사고 방지", async () => {
    // Break: "편집해줘"가 읽기 전용으로 돌면 아무 일도 안 하는 런이 된다.
    intentDecl.mode = "modify";
    const panel = renderWorkerPanel();
    await send(panel, "집 한 채 지어줘");
    expect(lastPlan()).toMatchObject({ readOnly: false, planOnly: false });
  });

  it.each([
    ["modify", "llm", false, null, true],
    ["modify", "llm", true, null, false],
    ["modify", "fallback", false, null, false],
    ["create", "llm", false, null, true],
    ["create", "llm", true, null, false],
    ["create", "fallback", false, null, false],
    ["create", "llm", false, "어느 집인가요?", false],
    ["question", "llm", false, null, false],
    ["other", "llm", false, null, false],
    ["modify", "llm", false, "어느 집인가요?", false],
  ] as const)("기존 의도 판정을 재사용한다: %s/%s/plan=%s/clarify=%s", async (mode, source, needsPlan, clarify, routineEdit) => {
    Object.assign(intentDecl, { mode, source, needsPlan, clarify });
    const panel = renderWorkerPanel();
    await send(panel, "맵 이름을 숲길로 바꿔줘");
    expect(lastPlan()).toMatchObject({ routineEdit });
    expect(intentDecl.calls).toBe(1);
  });

  it.each(["create", "modify"])("%s 분류·감사 오류가 있으면 기존 절차를 유지한다", async mode => {
    intentDecl.mode = mode;
    intentDecl.error = "Request coverage extraction failed";
    const panel = renderWorkerPanel();
    await send(panel, "맵 이름을 숲길로 바꿔줘");
    expect(lastPlan()).toMatchObject({ routineEdit: false });
  });

  it.each(["create", "modify"])("집 한 채 요청은 %s 판정과 무관하게 현재 맵에서 바로 실행한다", async mode => {
    intentDecl.mode = mode;
    intentDecl.tools = ["author_house"];
    const mapId = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapId });
    const panel = renderWorkerPanel();
    await send(panel, "이 맵에 집을 만들어라");
    expect(lastCommand()).toMatchObject({ mode: "single", mapIds: [mapId], task: "이 맵에 집을 만들어라" });
    expect(lastPlan()).toMatchObject({ routineEdit: true, readOnly: false, planOnly: false });
    expect(intentDecl.calls).toBe(1);
  });

  it("실제 입력창이 선언한 툴 이름을 Pi 초기 후보로 보낸다", async () => {
    intentDecl.mode = "modify";
    intentDecl.tools = ["place_npc"];
    const panel = renderWorkerPanel();
    await send(panel, "NPC 하나 놓아줘");
    expect(lastPlan()?.initialToolNames).toEqual(expect.arrayContaining(["find_tools", "place_npc", "get_database_records"]));
    expect(lastPlan()?.initialToolNames?.length).toBeLessThan(80);
    expect(lastPlan()?.toolDomains).toBeUndefined();
  });

  it("RPG 첫 프롬프트의 세계관·인물·파티 계약이 Pi 후보에 도달한다", async () => {
    intentDecl.mode = "create";
    intentDecl.needsPlan = true;
    intentDecl.adventure = { village: true, dungeon: true, party: true, battle: true, world: true, characters: true, appearance: true };
    const panel = renderWorkerPanel();
    await send(panel, "중세 게임 RPG 만들어줘");
    expect(lastPlan()?.initialToolNames).toEqual(expect.arrayContaining(["set_world_canon", "upsert_character_profile", "upsert_actor", "set_party", "set_session_start"]));
    expect(lastPlan()?.initialToolNames?.length).toBeLessThan(80);
  });

  it("분류 실패는 전체 후보로 복귀한다", async () => {
    intentDecl.source = "fallback";
    const panel = renderWorkerPanel();
    await send(panel, "이것저것 해줘");
    expect(new Set(lastPlan()?.initialToolNames)).toEqual(new Set(activeTools().map(tool => tool.name)));
  });

  it("질문 승격 턴은 도메인을 좁히지 않는다 — 읽기는 넓어야 답한다", async () => {
    intentDecl.mode = "question";
    intentDecl.tools = ["place_npc"];
    const panel = renderWorkerPanel();
    await send(panel, "뭐가 있지?");
    expect(lastPlan()).toMatchObject({ readOnly: true });
    expect(lastPlan()?.initialToolNames).toBeUndefined();
  });

  it("읽기 전용 다이얼은 분류 호출 자체를 건너뛴다", async () => {
    // Break: 질문 레벨에서도 선언 LLM 을 부르면 발화당 지연·비용이 이중으로 든다.
    const panel = renderWorkerPanel();
    selectAutonomy(panel, "readonly");
    intentDecl.calls = 0;
    await send(panel, "뭐가 있지?");
    expect(intentDecl.calls).toBe(0);
    expect(lastPlan()).toMatchObject({ readOnly: true });
  });

  it("중단처럼 자격과 무관한 실패에는 설정 열기를 붙이지 않는다", async () => {
    vi.mocked(runPiCommand).mockImplementationOnce(async (_command, surface) => {
      surface.appendBubble("system", "Pi 에이전트를 중단했습니다. 적용된 변경은 없습니다.");
      return false;
    });
    const panel = renderWorkerPanel();
    await send(panel, "집 한 채 지어줘");

    expect(findByTestId(panel, "ai-error-open-settings")).toBeNull();
  });
});

// 2026-09-16 실측 회귀: 의도 분류(plainPiTurn, 최대 6s)가 끝난 뒤에야 turnBusy 가 서서, 그 구간에
// 브리지는 turnBusy=false·전송 버튼은 활성으로 보였고(실측 1.2s~7.5s) 그 창에서 들어온 두 번째 전송은
// input.value="" 를 지난 뒤 가드에 걸려 «입력만 비워진 채» 거부됐다 — 지시가 사라졌다.
describe("의도 분류 구간의 턴 상태와 입력 보존", () => {
  it("분류 중에도 입력은 열리고, 이어서 보낸 지시는 앞 턴 뒤에 실행된다", async () => {
    const panel = renderWorkerPanel();
    const input = findByTestId(panel, "ai-input") as unknown as HTMLTextAreaElement;
    const sendButton = findByTestId(panel, "ai-send") as unknown as { disabled?: boolean; click: () => void };
    const abort = findByTestId(panel, "ai-abort") as unknown as { hidden?: boolean };

    let release!: () => void;
    intentDecl.wait = new Promise<void>((resolve) => { release = resolve; });

    input.value = "집 한 채 지어줘";
    sendButton.click();
    await vi.waitFor(() => expect(intentDecl.calls).toBe(1), { timeout: 2_000, interval: 5 });

    // 도는 턴은 멈추기로 보이고, 입력·전송은 잠그지 않는다. 잠그면 이유 없이 못 치는 창이 된다.
    expect(abort.hidden).toBe(false);
    expect(sendButton.disabled).toBe(false);
    expect(input.disabled).toBeFalsy();

    input.value = "그리고 우물도 파줘";
    sendButton.click();
    expect(vi.mocked(runPiCommand).mock.calls.length).toBe(0);

    release();
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2), { timeout: 2_000, interval: 5 });
    await vi.waitFor(() => expect(abort.hidden).toBe(true), { timeout: 2_000, interval: 5 });
    expect(sendButton.disabled).toBe(false);
  });

  it("실행이 거절돼도 컴포저는 다시 열린다", async () => {
    vi.mocked(runPiCommand).mockRejectedValueOnce(new Error("명령 초안을 만들지 못했어요"));
    const panel = renderWorkerPanel();
    await send(panel, "집 한 채 지어줘");
    const abort = findByTestId(panel, "ai-abort") as unknown as { hidden?: boolean };
    const sendButton = findByTestId(panel, "ai-send") as unknown as { disabled?: boolean };
    expect(abort.hidden).toBe(true);
    expect(sendButton.disabled).toBe(false);
    await send(panel, "우물도 파줘");
    expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2);
  });

  it("중단된 요청이 끝나지 않아도 멈추기를 다시 누르면 입력이 열린다", async () => {
    vi.mocked(runPiCommand).mockImplementationOnce(() => new Promise(() => {}));
    const panel = renderWorkerPanel();
    const input = findByTestId(panel, "ai-input") as unknown as HTMLTextAreaElement;
    const sendButton = findByTestId(panel, "ai-send") as unknown as { disabled?: boolean; click: () => void };
    input.value = "집 한 채 지어줘";
    sendButton.click();
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), { timeout: 2_000, interval: 5 });
    const abort = findByTestId(panel, "ai-abort") as unknown as { hidden?: boolean; disabled?: boolean; click: () => void };
    expect(abort.hidden).toBe(false);
    abort.click();
    await vi.waitFor(() => expect(abort.disabled).toBe(false), { timeout: 2_000, interval: 5 });
    abort.click();
    await vi.waitFor(() => expect(abort.hidden).toBe(true), { timeout: 2_000, interval: 5 });
    expect(sendButton.disabled).toBe(false);
    expect(input.disabled).toBeFalsy();
    vi.mocked(runPiCommand).mockResolvedValueOnce(true);
    input.value = "이어서 우물을 파줘";
    sendButton.click();
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2), { timeout: 2_000, interval: 5 });
  });

  it("다른 스레드가 도는 동안 지금 보는 빈 스레드의 입력은 열려 있다", async () => {
    vi.mocked(runPiCommand).mockImplementationOnce(() => new Promise(() => {}));
    const panel = renderWorkerPanel();
    const input = findByTestId(panel, "ai-input") as unknown as HTMLTextAreaElement;
    const sendButton = findByTestId(panel, "ai-send") as unknown as { disabled?: boolean; click: () => void };
    input.value = "집 한 채 지어줘";
    sendButton.click();
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), { timeout: 2_000, interval: 5 });
    findByTestId(panel, "ai-new-chat")!.click();
    const abort = findByTestId(panel, "ai-abort") as unknown as { hidden?: boolean };
    expect(abort.hidden).toBe(true);
    expect(sendButton.disabled).toBe(false);
    expect(input.disabled).toBeFalsy();
    input.value = "이 스레드에는 따로 시킬 수 있다";
    expect(input.value).toBe("이 스레드에는 따로 시킬 수 있다");
  });

  it("분류가 실패해도 턴 슬롯은 풀린다 (패널이 영구히 잠기지 않는다)", async () => {
    const panel = renderWorkerPanel();
    intentDecl.wait = Promise.reject(new Error("분류 실패"));
    intentDecl.wait.catch(() => {});
    const input = findByTestId(panel, "ai-input") as unknown as HTMLTextAreaElement;
    const sendButton = findByTestId(panel, "ai-send") as unknown as { disabled?: boolean; click: () => void };

    input.value = "집 한 채 지어줘";
    sendButton.click();

    await vi.waitFor(() => expect(sendButton.disabled).toBe(false), { timeout: 2_000, interval: 5 });
  });
});

// UI-022 회귀: Pi 경로의 종료 4축은 게시한 턴의 것이다. finally 의 `piRunOutcome = null` 은
// 다시 렌더하지 않아 지난 턴의 「진행 막힘 · 적용됨」 DOM 이 다음 턴 내내 살아 있었다
// (docs/qa/saesol-three-hour-ai-authoring.md UI-022). 세션 경로 beginWorkPlanTurn 과 같은 수명이어야 한다.
describe("Pi 턴의 종료 4축 수명", () => {
  it("다음 턴이 시작되면 지난 턴의 종료 4축은 사라진다", async () => {
    const panel = renderWorkerPanel();
    vi.mocked(runPiCommand).mockImplementationOnce(async (_command, surface) => {
      surface.setRunOutcome?.({ execution: "blocked", goal: "unassessed", delivery: "applied", imageAttached: false });
      return true;
    });
    // 문구는 생성 제목(creationSubject)을 피해 그리프 선택 게이트로 샘지 않게 한다 — 여기서 보는 것은 종료 4축의 수명만이다.
    await send(panel, "맵 이름을 숨길로 바꿔줘");
    // 끝난 턴의 결과는 남아 있어야 한다 — 이 턴의 보고를 지우는 것이 목적이 아니다.
    expect(findByTestId(panel, "ai-run-outcome")).not.toBeNull();

    // 두 번째 턴은 실행 중에 붙잡아 둔다 — 그 구간이 관측 대상이다.
    let release!: () => void;
    vi.mocked(runPiCommand).mockImplementationOnce(async () => {
      await new Promise<void>((resolve) => { release = resolve; });
      return true;
    });
    const input = findByTestId(panel, "ai-input") as unknown as HTMLTextAreaElement;
    input.value = "묘사도 다듬어 줘";
    findByTestId(panel, "ai-send")?.click();
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2), { timeout: 2_000, interval: 5 });

    // Break: 여기서 노드가 남으면 사용자는 새 턴이 도는 내내 지난 턴의 «적용됨» 을 현재 상태로 읽는다.
    expect(findByTestId(panel, "ai-run-outcome")).toBeNull();

    release();
    await vi.waitFor(() => expect((findByTestId(panel, "ai-abort") as unknown as { hidden?: boolean } | null)?.hidden).toBe(true), { timeout: 2_000, interval: 5 });
  });
});

// 맵별 스레드(2026-11-28): Pi 사용자 말은 보낸 맵을 문맥으로 남기고, 실행 결과는 «끝날 때 열린» 대화가 아니라
// 보낸 대화에 붙는다. 예전에는 대기열(배경) 실행이 끝나기 전에 대화를 바꾸면 결과가 새 대화로 샜고 보낸 대화에서는 빠졌다.
describe("Pi 실행 결과는 보낸 대화에 붙는다", () => {
  const SEND_WAIT = { timeout: 2_000, interval: 5 } as const;
  const hasStatus = (entries: readonly AuditEntry[] | undefined, text: string): boolean =>
    (entries ?? []).some((entry) => entry.kind === "status" && entry.text === text);
  const userEntries = (entries: readonly AuditEntry[] | undefined) =>
    (entries ?? []).flatMap((entry) => (entry.kind === "user" ? [entry] : []));
  const typeAndSend = (panel: FakeElement, text: string): void => {
    (findByTestId(panel, "ai-input") as unknown as HTMLTextAreaElement).value = text;
    findByTestId(panel, "ai-send")?.click();
  };
  const queuedTicket = (label?: string) => mapRunQueue().tickets().find((ticket) => !ticket.foreground && (label === undefined || ticket.label === label));
  /** 시작 맵 옆에 둘째 맵을 둔다 — 다른 맵의 요청은 대기열에서 앞 턴과 같이 돈다. */
  const addSecondMap = (): string => {
    const project = createBlankProject();
    const other = structuredClone(project.maps[project.startMapId]!);
    other.id = "thread_map_b";
    other.name = "둘째 맵";
    project.maps[other.id] = other;
    store.replace(project);
    return other.id;
  };

  beforeEach(() => {
    // 대기열은 편집기 전체에 하나다 — 앞 테스트의 표가 이 테스트의 줄 세우기에 끼지 않게 갈아 끼운다.
    resetMapRunQueueForTests();
  });

  it("Pi turn saves the user entry with context.mapId of the map it was sent from", async () => {
    const mapId = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapId });
    // 실제 실행 기록처럼 문맥 없는 사용자 줄과 끝 상태 줄을 돌려준다 — 그 뒤에도 첫 사용자 항목은 맵 문맥을 지켜야 한다.
    vi.mocked(runPiCommand).mockImplementationOnce(async (command, surface) => {
      surface.onRunAudit?.([{ kind: "user", text: command.task }, { kind: "status", text: "context-run-marker" }]);
      return true;
    });
    const panel = renderWorkerPanel();
    await send(panel, "맵 이름을 숲길로 바꿔줘");
    const threadId = vi.mocked(runPiCommand).mock.calls[0]?.[1].threadId;
    expect(threadId).toBeTruthy();
    await whenAiChatPanelSettled();
    await vi.waitFor(async () => {
      const record = await loadConversation(threadId!);
      expect(hasStatus(record?.entries, "context-run-marker")).toBe(true);
      // Break: 문맥이 없으면 대화의 집 맵(threadHomeMapId)을 못 정해 이 대화가 맵 스레드 목록에서 빠진다.
      expect(userEntries(record?.entries)[0]?.context).toMatchObject({ mapId, mapName: store.getCurrent().maps[mapId]?.name ?? null });
    }, SEND_WAIT);
  });

  it("a queued run's audit rows land in the conversation that sent it", async () => {
    const mapId = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapId });
    // 앞 스레드는 풀어 줄 때까지 붙잡는다 — 그동안 같은 맵에서 새 스레드로 보낸 둘째 요청은 대기열에 서고, 앞 스레드가 끝난 뒤에야 시작한다.
    let releaseForeground!: () => void;
    vi.mocked(runPiCommand).mockImplementationOnce(async () => {
      await new Promise<void>((resolve) => { releaseForeground = resolve; });
      return true;
    });
    vi.mocked(runPiCommand).mockImplementationOnce(async (command, surface) => {
      surface.onRunAudit?.([{ kind: "user", text: command.task }, { kind: "status", text: "queued-run-marker" }]);
      return true;
    });
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    startThreadFor(mapId);
    typeAndSend(panel, "맵 이름을 숲길로 바꿔줘");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), SEND_WAIT);
    const sender = startThreadFor(mapId)!;
    expect(sender).toBeTruthy();
    const senderId = sender.id;
    typeAndSend(panel, "우물도 파줘");
    await vi.waitFor(() => expect(queuedTicket()?.status).toBe("waiting"), SEND_WAIT);
    expect(queuedTicket()?.threadId).toBe(senderId);

    // 제3의 새 대화로 옮긴다 — 대기하던 실행이 다른 대화가 보이는 채로 시작해 끝난다.
    findByTestId(panel, "ai-new-chat")!.click();
    releaseForeground();
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2), SEND_WAIT);
    expect(vi.mocked(runPiCommand).mock.calls[1]?.[1]).toMatchObject({ background: true, threadId: senderId });
    await vi.waitFor(() => expect(queuedTicket()?.status).toBe("done"), SEND_WAIT);
    await whenAiChatPanelSettled();

    // Break: 예전에는 감사 행이 그때 열린 새 대화의 기록에 붙어 보낸 대화에는 남지 않았다.
    await vi.waitFor(async () => {
      expect(hasStatus((await loadConversation(senderId))?.entries, "queued-run-marker")).toBe(true);
    }, SEND_WAIT);
    // 새 대화를 한 번 더 열어 지금 열린 대화를 저장시킨다 — 감사 행이 거기로 샜으면 그 기록에 남는다.
    findByTestId(panel, "ai-new-chat")!.click();
    await whenAiChatPanelSettled();
    const others = (await listConversations()).filter((summary) => summary.id !== senderId);
    for (const summary of others) {
      expect(hasStatus((await loadConversation(summary.id))?.entries, "queued-run-marker"), summary.id).toBe(false);
    }
  });

  it("a queued run persists its own user entry", async () => {
    const mapId = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapId });
    let release!: () => void;
    vi.mocked(runPiCommand).mockImplementationOnce(async () => {
      await new Promise<void>((resolve) => { release = resolve; });
      return true;
    });
    // 대기열 실행은 실행 기록을 돌려주지 않는다 — 사용자 말은 패널이 스스로 남겨야 한다.
    vi.mocked(runPiCommand).mockImplementationOnce(async () => true);
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    startThreadFor(mapId);
    typeAndSend(panel, "맵 이름을 숲길로 바꿔줘");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), SEND_WAIT);
    const sender = startThreadFor(mapId)!;
    const senderId = sender.id;
    typeAndSend(panel, "우물도 파줘");
    await vi.waitFor(() => expect(queuedTicket()?.status).toBe("waiting"), SEND_WAIT);

    release();
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2), SEND_WAIT);
    await vi.waitFor(() => expect(queuedTicket()?.status).toBe("done"), SEND_WAIT);
    await whenAiChatPanelSettled();

    // Break: 예전에는 배경 실행의 사용자 말이 어떤 대화 기록에도 저장되지 않아, 다시 열면 요청이 사라져 있었다.
    await vi.waitFor(async () => {
      const queuedUser = userEntries((await loadConversation(senderId))?.entries).find((entry) => entry.text === "우물도 파줘");
      expect(queuedUser?.context).toMatchObject({ mapId });
    }, SEND_WAIT);
  });

  it("a background save keeps a concurrent foreground run's user entry and in-flight marker", async () => {
    const mapB = addSecondMap();
    const mapA = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapA });
    // 앞 스레드(맵 A)는 붙잡아 둔다 — 그 사이 맵 B 스레드가 배경으로 같이 돌고 먼저 끝난다.
    let releaseForeground!: () => void;
    vi.mocked(runPiCommand).mockImplementationOnce(async () => {
      await new Promise<void>((resolve) => { releaseForeground = resolve; });
      return true;
    });
    vi.mocked(runPiCommand).mockImplementationOnce(async (command, surface) => {
      surface.onRunAudit?.([{ kind: "user", text: command.task }, { kind: "status", text: "side-run-marker" }]);
      return true;
    });
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    startThreadFor(mapA);
    typeAndSend(panel, "맵 이름을 숲길로 바꿔줘");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), SEND_WAIT);
    const foregroundId = vi.mocked(runPiCommand).mock.calls[0]?.[1].threadId;
    expect(foregroundId).toBeTruthy();
    const sideThread = startThreadFor(mapB)!;
    typeAndSend(panel, "우물도 파줘");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2), SEND_WAIT);
    expect(vi.mocked(runPiCommand).mock.calls[1]?.[1]).toMatchObject({ background: true, threadId: sideThread.id });
    await vi.waitFor(() => expect(queuedTicket("우물도 파줘")?.status).toBe("done"), SEND_WAIT);
    await whenAiChatPanelSettled();

    // Break: 스레드 전환·배경 실행의 저장이 앞 스레드의 사용자 말과 «실행 중» 표지를 지우면, 앞 스레드가 끝나기 전 앱이 꺼졌을 때
    // 그 요청과 이어 하기 표지가 사라진다(#5188-4).
    await vi.waitFor(async () => {
      const sideEntries = (await loadConversation(sideThread.id))?.entries;
      expect(hasStatus(sideEntries, "side-run-marker")).toBe(true);
      const entries = (await loadConversation(foregroundId!))?.entries;
      expect(userEntries(entries).some((entry) => entry.text === "맵 이름을 숲길로 바꿔줘")).toBe(true);
      expect((entries ?? []).some((entry) => entry.kind === "status" && entry.text.startsWith(PI_RUN_IN_FLIGHT))).toBe(true);
    }, SEND_WAIT);

    releaseForeground();
    await whenAiChatPanelSettled();
  });

  it("a queued run's earlier-requests note comes from the conversation that sent it", async () => {
    const mapB = addSecondMap();
    const mapA = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapA });
    // 앞 두 턴은 실제 실행 기록처럼 사용자 줄을 남긴다 — 앞선 요청 메모가 읽는 자리다.
    const recordUser = async (command: Parameters<typeof runPiCommand>[0], surface: Parameters<typeof runPiCommand>[1]): Promise<boolean> => {
      surface.onRunAudit?.([{ kind: "user", text: command.task }]);
      return true;
    };
    vi.mocked(runPiCommand).mockImplementationOnce(recordUser).mockImplementationOnce(recordUser);
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    startThreadFor(mapA);
    await send(panel, "보낸 대화의 앞 요청 — 등대를 세워줘");
    const senderId = vi.mocked(runPiCommand).mock.calls[0]?.[1].threadId;
    expect(senderId).toBeTruthy();

    // 집 맵(mapA) 줄을 붙잡아 둔다 — 그동안 같은 스레드에서 보낸 요청은 대기하고, 사용자는 새 대화(mapB)에서 다른 요청을 끝낸다.
    let releaseBlocker!: () => void;
    const blocker = new Promise<void>((resolve) => { releaseBlocker = resolve; });
    mapRunQueue().enqueue({ mapKey: mapA, label: "blocker", start: () => blocker });
    typeAndSend(panel, "우물도 파줘");
    await vi.waitFor(() => expect(queuedTicket("우물도 파줘")?.status).toBe("waiting"), SEND_WAIT);
    startThreadFor(mapB);
    await send(panel, "다른 대화의 요청 — 성벽을 쌓아줘");

    releaseBlocker();
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(3), SEND_WAIT);
    const queued = vi.mocked(runPiCommand).mock.calls[2];
    expect(queued?.[1]).toMatchObject({ background: true, threadId: senderId });
    const note = String(queued?.[2]?.intentNote ?? "");
    // 보낸 대화의 앞 요청은 실린다(메모 경로가 실제로 돌았다는 증거).
    expect(note).toContain("등대를 세워줘");
    // Break: 예전에는 대기 뒤 시작할 때 열린 대화의 기록을 읽어 남의 대화 요청이 메모로 실렸다.
    expect(note).not.toContain("성벽을 쌓아줘");
    await vi.waitFor(() => expect(queuedTicket("우물도 파줘")?.status).toBe("done"), SEND_WAIT);
  });

  // 스레드(2026-11-28): 조수 창은 대화 여러 개를 함께 들고 하나를 보여 준다. 새 대화·이전 대화 열기는 보여 주기만 바꾸고,
  // 돌던 턴은 계속 돈다 — 그 말풍선은 보낸 스레드의 (떨어져 있는) 로그에 쌓이고, 다시 보면 보인다.
  const HELD_RESULT = "숨은 동안 끝난 결과";
  /** 첫 Pi 실행을 풀어 줄 때까지 붙잡는다. 풀리면 결과 말풍선과 실행 기록을 남긴다. */
  const holdFirstRun = (): (() => void) => {
    let release!: () => void;
    const gate = new Promise<void>((resolve) => { release = resolve; });
    vi.mocked(runPiCommand).mockImplementationOnce(async (command, surface) => {
      await gate;
      surface.appendBubble("assistant", HELD_RESULT);
      surface.onRunAudit?.([{ kind: "user", text: command.task }, { kind: "status", text: "held-run-marker" }]);
      return true;
    });
    return () => release();
  };
  const openConversation = async (_panel: FakeElement, id: string): Promise<void> => {
    const record = await loadConversation(id);
    expect(record, id).toBeTruthy();
    await openThread(id);
  };
  const waitForSenderResult = async (senderId: string): Promise<void> => {
    await vi.waitFor(async () => {
      expect(hasStatus((await loadConversation(senderId))?.entries, "held-run-marker")).toBe(true);
    }, SEND_WAIT);
    await whenAiChatPanelSettled();
  };

  it("starting a new conversation does not abort the running turn", async () => {
    editorState.set({ currentMapId: store.getCurrent().startMapId });
    const phaserHost = document.createElement("div");
    phaserHost.className = "phaser-container";
    document.body.append(phaserHost);
    let heldSurface: Parameters<typeof runPiCommand>[1] | null = null;
    let release!: () => void;
    const gate = new Promise<void>((resolve) => { release = resolve; });
    vi.mocked(runPiCommand).mockImplementationOnce(async (command, surface) => {
      heldSurface = surface;
      surface.setStatus("열심히 시공 중");
      await gate;
      surface.appendBubble("assistant", HELD_RESULT);
      surface.onRunAudit?.([{ kind: "user", text: command.task }, { kind: "status", text: "held-run-marker" }]);
      return true;
    });
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    startThreadFor(store.getCurrent().startMapId);
    typeAndSend(panel, "맵 이름을 숲길로 바꿔줘");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), SEND_WAIT);
    const held = heldSurface!;
    const senderId = held.threadId!;
    expect(senderId).toBeTruthy();
    expect(findByTestId(phaserHost as unknown as FakeElement, "ai-canvas-progress")).toBeNull();
    expect((findByTestId(panel, "ai-abort") as unknown as { hidden?: boolean } | null)?.hidden).toBe(false);
    expect(findByTestId(panel, "ai-status")?.textContent).toBe("열심히 시공 중");

    findByTestId(panel, "ai-new-chat")!.click();
    // Break: 예전에는 새 대화가 돌던 턴을 중단했다(retireConversationTurn) — 시킨 일이 말없이 멈췄다.
    expect(held.signal?.aborted).toBe(false);
    expect(panel.dataset.aiConversationId).not.toBe(senderId);
    // 공용 겉모양(중단 단추·상태 글)은 보이는 스레드의 것만 비춘다. 캔버스 진행 배너는 띄우지 않는다.
    expect(findByTestId(phaserHost as unknown as FakeElement, "ai-canvas-progress")).toBeNull();
    expect((findByTestId(panel, "ai-abort") as unknown as { hidden?: boolean } | null)?.hidden).toBe(true);

    // 도는 중에 다시 보낸 스레드를 열면 「이전 대화」로 덮지 않고 실행 중 상태·중단 단추를 그대로 되살린다.
    await whenAiChatPanelSettled();
    await openConversation(panel, senderId);
    expect(findByTestId(panel, "ai-status")?.textContent).toBe("열심히 시공 중");
    expect((findByTestId(panel, "ai-abort") as unknown as { hidden?: boolean } | null)?.hidden).toBe(false);
    expect(findByTestId(phaserHost as unknown as FakeElement, "ai-canvas-progress")).toBeNull();

    // 다시 새 대화로 옮긴 뒤 숨은 상태에서 끝낸다.
    findByTestId(panel, "ai-new-chat")!.click();
    const finalNewLog = findByTestId(panel, "ai-chat-log")!;

    release();
    // 결과는 보낸 대화 기록에 저장된다.
    await waitForSenderResult(senderId);
    expect(held.signal?.aborted).toBe(false);
    // 결과 말풍선은 보낸 스레드 로그로 갔다 — 지금 보이는 새 대화 로그에는 없다.
    expect(findByTestId(panel, "ai-chat-log")).toBe(finalNewLog);
    expect(finalNewLog.textContent ?? "").not.toContain(HELD_RESULT);
    phaserHost.remove();
  });

  it("opening a previous conversation while a turn runs keeps that turn running", async () => {
    editorState.set({ currentMapId: store.getCurrent().startMapId });
    const release = holdFirstRun();
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    // 부팅 복원이 끝난 뒤에 앞 대화를 남긴다 — 그래야 부팅이 그 대화를 열지 않고 빈 대화로 시작한다.
    await whenAiChatPanelSettled();
    const at = new Date().toISOString();
    const previous: ConversationRecord = {
      id: "conv_thread_previous", title: "앞 대화", model: "stub-model", savedAt: Date.now(),
      entries: [{ kind: "user", text: "예전에 시킨 일", at }, { kind: "assistant", text: "예전 답", at }],
      projectContextKey: conversationScopeKey(store.getProjectIdentity(), store.getCurrent()),
    };
    await saveConversation(previous);
    startThreadFor(store.getCurrent().startMapId);
    typeAndSend(panel, "맵 이름을 숲길로 바꿔줘");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), SEND_WAIT);
    const held = vi.mocked(runPiCommand).mock.calls[0]![1];
    const senderId = held.threadId!;
    expect(senderId).toBeTruthy();

    await openConversation(panel, previous.id);
    // Break: 예전에는 이전 대화를 열면 돌던 턴이 중단됐다.
    expect(held.signal?.aborted).toBe(false);
    expect(panel.dataset.aiConversationId).toBe(previous.id);
    const previousLog = findByTestId(panel, "ai-chat-log")!;
    expect(previousLog.textContent ?? "").toContain("예전에 시킨 일");

    release();
    await waitForSenderResult(senderId);
    expect(held.signal?.aborted).toBe(false);
    // 결과는 보낸 대화에 붙는다 — 지금 보이는 앞 대화의 로그·기록으로 새지 않는다.
    expect(findByTestId(panel, "ai-chat-log")).toBe(previousLog);
    expect(previousLog.textContent ?? "").not.toContain(HELD_RESULT);
    expect(hasStatus((await loadConversation(previous.id))?.entries, "held-run-marker")).toBe(false);
  });

  it("switching back shows the finished thread's bubbles", async () => {
    editorState.set({ currentMapId: store.getCurrent().startMapId });
    const release = holdFirstRun();
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    startThreadFor(store.getCurrent().startMapId);
    typeAndSend(panel, "맵 이름을 숲길로 바꿔줘");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), SEND_WAIT);
    const senderId = vi.mocked(runPiCommand).mock.calls[0]![1].threadId!;
    expect(senderId).toBeTruthy();
    const senderLog = findByTestId(panel, "ai-chat-log")!;

    findByTestId(panel, "ai-new-chat")!.click();
    expect(findByTestId(panel, "ai-chat-log")).not.toBe(senderLog);
    release();
    await waitForSenderResult(senderId);
    // 숨은 동안 끝났다 — 결과 말풍선은 떨어져 있는 보낸 스레드 로그에 쌓였다.
    expect(senderLog.textContent ?? "").toContain(HELD_RESULT);

    await openConversation(panel, senderId);
    expect(panel.dataset.aiConversationId).toBe(senderId);
    // Break: 다시 열 때 기록에서 새로 그리면 숨은 동안 쌓인 말풍선(기록에 없는 것)이 사라진다 — 같은 스레드 로그를 다시 붙인다.
    expect(findByTestId(panel, "ai-chat-log")).toBe(senderLog);
    expect(findByTestId(panel, "ai-chat-log")?.textContent ?? "").toContain(HELD_RESULT);
  });

  it("two threads on different maps run at the same time", async () => {
    const mapB = addSecondMap();
    const mapA = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapA });
    let releaseA!: () => void;
    let releaseB!: () => void;
    const gateA = new Promise<void>((resolve) => { releaseA = resolve; });
    const gateB = new Promise<void>((resolve) => { releaseB = resolve; });
    vi.mocked(runPiCommand).mockImplementationOnce(async () => { await gateA; return true; });
    vi.mocked(runPiCommand).mockImplementationOnce(async () => { await gateB; return true; });

    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    const threadA = startThreadFor(mapA)!;
    typeAndSend(panel, "광장에 분수 놓기");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), SEND_WAIT);

    const threadB = startThreadFor(mapB)!;
    typeAndSend(panel, "숲길에 표지판 세우기");
    // 앞 스레드가 아직 붙잡혀 있는 동안 둘째 스레드도 바로 실행된다(다른 맵이므로 동시에 돈다).
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2), SEND_WAIT);
    expect(vi.mocked(runPiCommand).mock.calls[0]?.[0].mapIds).toEqual([mapA]);
    expect(vi.mocked(runPiCommand).mock.calls[1]?.[0].mapIds).toEqual([mapB]);
    expect(vi.mocked(runPiCommand).mock.calls[0]?.[1].threadId).toBe(threadA.id);
    expect(vi.mocked(runPiCommand).mock.calls[1]?.[1].threadId).toBe(threadB.id);
    expect(mapRunQueue().running().map((ticket) => ticket.mapKey).sort()).toEqual([mapA, mapB].sort());

    releaseA();
    releaseB();
    await vi.waitFor(() => expect(mapRunQueue().running()).toHaveLength(0), SEND_WAIT);
    await whenAiChatPanelSettled();
  });

  it("same-home threads queue and keep their own results", async () => {
    const mapA = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapA });
    let releaseA!: () => void;
    let releaseB!: () => void;
    const gateA = new Promise<void>((resolve) => { releaseA = resolve; });
    const gateB = new Promise<void>((resolve) => { releaseB = resolve; });
    vi.mocked(runPiCommand).mockImplementationOnce(async (command, surface) => {
      await gateA;
      surface.appendBubble("assistant", "A 스레드 완료");
      surface.onRunAudit?.([{ kind: "user", text: command.task }, { kind: "status", text: "marker-same-map-a" }]);
      return true;
    });
    vi.mocked(runPiCommand).mockImplementationOnce(async (command, surface) => {
      await gateB;
      surface.appendBubble("assistant", "B 스레드 완료");
      surface.onRunAudit?.([{ kind: "user", text: command.task }, { kind: "status", text: "marker-same-map-b" }]);
      return true;
    });

    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    const threadA = startThreadFor(mapA)!;
    typeAndSend(panel, "광장 분수 시공");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), SEND_WAIT);

    const threadB = startThreadFor(mapA)!;
    typeAndSend(panel, "광장 가로등 시공");
    await vi.waitFor(() => {
      const ticketB = mapRunQueue().tickets().find((ticket) => ticket.threadId === threadB.id);
      expect(ticketB).toMatchObject({ status: "waiting", wait: "same-map", mapKey: mapA });
    }, SEND_WAIT);
    expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1);

    releaseA();
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2), SEND_WAIT);
    releaseB();
    await vi.waitFor(() => expect(mapRunQueue().running()).toHaveLength(0), SEND_WAIT);
    await whenAiChatPanelSettled();

    await vi.waitFor(async () => {
      const entriesA = (await loadConversation(threadA.id))?.entries;
      const entriesB = (await loadConversation(threadB.id))?.entries;
      expect(hasStatus(entriesA, "marker-same-map-a")).toBe(true);
      expect(hasStatus(entriesA, "marker-same-map-b")).toBe(false);
      expect(hasStatus(entriesB, "marker-same-map-b")).toBe(true);
      expect(hasStatus(entriesB, "marker-same-map-a")).toBe(false);
    }, SEND_WAIT);
  });

  it("send in a thread uses the thread home, not the viewed map", async () => {
    const mapB = addSecondMap();
    const mapA = store.getCurrent().startMapId;
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    const threadA = startThreadFor(mapA)!;
    // 스레드는 mapA 를 집으로 삼은 채, 가운데 지도만 mapB 로 옮긴다.
    editorState.set({ currentMapId: mapB });
    await send(panel, "이 스레드의 집 맵 다듬기");

    const ticket = mapRunQueue().tickets().find((item) => item.threadId === threadA.id);
    expect(ticket?.mapKey).toBe(mapA);
    expect(lastCommand()?.mapIds).toEqual([mapA]);
    await whenAiChatPanelSettled();
    const saved = await loadConversation(threadA.id);
    expect(userEntries(saved?.entries)[0]?.context?.mapId).toBe(mapA);
  });

  it("send in a thread whose home map is gone uses __project__", async () => {
    const mapB = addSecondMap();
    const mapA = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapB });
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    const orphanThread = startThreadFor(mapB)!;
    // 같은 프로젝트 안에서 집 맵을 지운다(프로젝트 정체성은 그대로).
    store.update((draft) => {
      delete draft.maps[mapB];
      draft.mapTree.children = (draft.mapTree.children ?? []).filter((child) => child.mapId !== mapB);
    }, { scope: "project", label: "둘째 맵 삭제" });
    editorState.set({ currentMapId: mapA });

    await send(panel, "사라진 맵 스레드에서 전체 손보기");
    const ticket = mapRunQueue().tickets().find((item) => item.threadId === orphanThread.id);
    expect(ticket?.mapKey).toBe("__project__");
    expect(lastCommand()?.mapIds).toEqual([]);
  });

  it("same thread send while busy waits inside the thread", async () => {
    const mapA = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapA });
    let releaseFirst!: () => void;
    const gate = new Promise<void>((resolve) => { releaseFirst = resolve; });
    vi.mocked(runPiCommand).mockImplementationOnce(async () => { await gate; return true; });
    vi.mocked(runPiCommand).mockImplementationOnce(async () => true);

    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    const threadA = startThreadFor(mapA)!;
    typeAndSend(panel, "첫 번째 요청");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), SEND_WAIT);

    typeAndSend(panel, "두 번째 요청");
    expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1);
    expect(findByTestId(panel, "ai-pending-queue")?.textContent ?? "").toContain("기다리는 메시지 1개");

    releaseFirst();
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2), SEND_WAIT);
    expect(vi.mocked(runPiCommand).mock.calls[1]?.[0].task).toBe("두 번째 요청");
    expect(vi.mocked(runPiCommand).mock.calls[1]?.[1].threadId).toBe(threadA.id);
    await vi.waitFor(() => expect((findByTestId(panel, "ai-abort") as unknown as { hidden?: boolean } | null)?.hidden).toBe(true), SEND_WAIT);
  });

  it("typed answer in another thread leaves the card open", async () => {
    const mapB = addSecondMap();
    const mapA = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapA });
    let decisionAnswer: boolean | null = null;
    vi.mocked(runPiCommand).mockImplementationOnce(async (_command, surface) => {
      decisionAnswer = await requestAssistantDecision(surface, { title: "맵 비우기", message: "정말 비울까요?" });
      return true;
    });
    vi.mocked(runPiCommand).mockImplementationOnce(async () => true);

    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    const threadA = startThreadFor(mapA)!;
    typeAndSend(panel, "광장 비워줘");
    await vi.waitFor(() => expect(openAssistantDecisions()).toHaveLength(1), SEND_WAIT);
    expect(openAssistantDecisions()[0]).toMatchObject({ title: "맵 비우기", runKey: mapA, threadId: threadA.id });

    // 다른 맵 스레드 B 에서 「예」를 보내면 A 의 카드는 그대로 열려 있고 B 는 새 실행으로 돈다.
    const threadB = startThreadFor(mapB)!;
    await send(panel, "예");
    expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2);
    expect(vi.mocked(runPiCommand).mock.calls[1]?.[0].task).toBe("예");
    expect(vi.mocked(runPiCommand).mock.calls[1]?.[1].threadId).toBe(threadB.id);
    expect(openAssistantDecisions()).toHaveLength(1);
    expect(decisionAnswer).toBeNull();

    // 다시 스레드 A 로 돌아와 「예」를 보내면 그때 A 의 카드가 닫힌다.
    await openThread(threadA.id);
    typeAndSend(panel, "예");
    await vi.waitFor(() => expect(decisionAnswer).toBe(true), SEND_WAIT);
    expect(openAssistantDecisions()).toHaveLength(0);
    await whenAiChatPanelSettled();
  });

  it("project switch aborts every running thread", async () => {
    const mapB = addSecondMap();
    const mapA = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapA });
    let signalA: AbortSignal | undefined;
    let signalB: AbortSignal | undefined;
    vi.mocked(runPiCommand).mockImplementationOnce(async (_command, surface) => {
      signalA = surface.signal;
      await new Promise<void>((resolve) => { surface.signal?.addEventListener("abort", () => resolve(), { once: true }); });
      return false;
    });
    vi.mocked(runPiCommand).mockImplementationOnce(async (_command, surface) => {
      signalB = surface.signal;
      await new Promise<void>((resolve) => { surface.signal?.addEventListener("abort", () => resolve(), { once: true }); });
      return false;
    });

    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    const threadA = startThreadFor(mapA)!;
    typeAndSend(panel, "광장 다듬기");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), SEND_WAIT);
    const threadB = startThreadFor(mapB)!;
    typeAndSend(panel, "숲길 다듬기");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2), SEND_WAIT);

    expect(signalA?.aborted).toBe(false);
    expect(signalB?.aborted).toBe(false);

    store.replaceProject(createBlankProject());
    expect(signalA?.aborted).toBe(true);
    expect(signalB?.aborted).toBe(true);
    await vi.waitFor(() => {
      const ticketA = mapRunQueue().tickets().find((item) => item.threadId === threadA.id);
      const ticketB = mapRunQueue().tickets().find((item) => item.threadId === threadB.id);
      expect(ticketA?.status).toBe("cancelled");
      expect(ticketB?.status).toBe("cancelled");
    }, SEND_WAIT);
    await whenAiChatPanelSettled();
  });

  it("each running thread persists its own in-flight marker", async () => {
    const mapB = addSecondMap();
    const mapA = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapA });
    let releaseA!: () => void;
    let releaseB!: () => void;
    const gateA = new Promise<void>((resolve) => { releaseA = resolve; });
    const gateB = new Promise<void>((resolve) => { releaseB = resolve; });
    vi.mocked(runPiCommand).mockImplementationOnce(async () => { await gateA; return true; });
    vi.mocked(runPiCommand).mockImplementationOnce(async () => { await gateB; return true; });

    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    const threadA = startThreadFor(mapA)!;
    typeAndSend(panel, "광장 꾸미기");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), SEND_WAIT);

    const threadB = startThreadFor(mapB)!;
    typeAndSend(panel, "숲길 꾸미기");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2), SEND_WAIT);
    await whenAiChatPanelSettled();

    await vi.waitFor(async () => {
      const entriesA = (await loadConversation(threadA.id))?.entries ?? [];
      const entriesB = (await loadConversation(threadB.id))?.entries ?? [];
      expect(userEntries(entriesA).some((entry) => entry.text === "광장 꾸미기" && entry.context?.mapId === mapA)).toBe(true);
      expect(entriesA.some((entry) => entry.kind === "status" && entry.text.startsWith(PI_RUN_IN_FLIGHT))).toBe(true);
      expect(userEntries(entriesB).some((entry) => entry.text === "숲길 꾸미기" && entry.context?.mapId === mapB)).toBe(true);
      expect(entriesB.some((entry) => entry.kind === "status" && entry.text.startsWith(PI_RUN_IN_FLIGHT))).toBe(true);
    }, SEND_WAIT);

    releaseA();
    releaseB();
    await vi.waitFor(() => expect(mapRunQueue().running()).toHaveLength(0), SEND_WAIT);
    await whenAiChatPanelSettled();
  });

  it("openAiThread switches the viewed thread", async () => {
    const mapB = addSecondMap();
    const mapA = store.getCurrent().startMapId;
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    const threadA = startThreadFor(mapA)!;
    await send(panel, "광장 분수 놓기");
    const threadB = startThreadFor(mapB)!;
    expect(panel.dataset.aiConversationId).toBe(threadB.id);

    expect(openAiThread(threadA.id)).toBe(true);
    expect(panel.dataset.aiConversationId).toBe(threadA.id);
    expect(editorState.get().currentMapId).toBe(mapA);
  });

  it("head shows title and home", async () => {
    const project = createBlankProject();
    const mapA = project.startMapId;
    project.maps[mapA]!.name = "광장";
    store.replace(project);
    editorState.set({ currentMapId: mapA });

    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    startThreadFor(mapA);
    expect(findByTestId(panel, "ai-thread-head")?.textContent).toBe("새 스레드 · 광장");
    expect(findByTestId(panel, "ai-input")?.getAttribute("placeholder")).toBe("광장에 시키기…");

    await send(panel, "광장에 우물");
    expect(findByTestId(panel, "ai-thread-head")?.textContent).toBe("광장에 우물 · 광장");
    expect(findByTestId(panel, "ai-input")?.getAttribute("placeholder")).toBe("이 스레드에 이어서 시키기…");
  });

  it("elsewhere strip appears only when viewing another map", async () => {
    const mapB = addSecondMap();
    const project = store.getCurrent();
    const mapA = project.startMapId;
    project.maps[mapA]!.name = "광장";
    project.maps[mapB]!.name = "숲길";
    store.replace(project);
    editorState.set({ currentMapId: mapA });

    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    startThreadFor(mapA);
    await send(panel, "광장에 우물");
    expect(findByTestId(panel, "ai-thread-elsewhere")).toBeNull();

    editorState.set({ currentMapId: mapB });
    const strip = findByTestId(panel, "ai-thread-elsewhere");
    expect(strip).not.toBeNull();
    expect(strip?.textContent).toContain("광장 스레드에 보냄 · 지금 보는 곳: 숲길");
    const newBtn = findByTestId(panel, "ai-thread-elsewhere-new");
    expect(newBtn?.textContent).toBe("숲길에서 새로 시키기");

    editorState.set({ currentMapId: mapA });
    expect(findByTestId(panel, "ai-thread-elsewhere")).toBeNull();

    editorState.set({ currentMapId: mapB });
    findByTestId(panel, "ai-thread-elsewhere-new")?.click();
    expect(findByTestId(panel, "ai-thread-elsewhere")).toBeNull();
    expect(findByTestId(panel, "ai-thread-head")?.textContent).toBe("새 스레드 · 숲길");
    expect(findByTestId(panel, "ai-input")?.getAttribute("placeholder")).toBe("숲길에 시키기…");
  });

  it("placeholder for an empty game-wide thread", async () => {
    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    startThreadFor(null);
    expect(findByTestId(panel, "ai-thread-head")?.textContent).toBe("새 스레드 · 게임 전체");
    expect(findByTestId(panel, "ai-input")?.getAttribute("placeholder")).toBe("게임 전체에 시키기…");
  });

  it("opening a map thread highlights its changed region and never guesses when provenance is absent", async () => {
    const { subscribeAgentFocusHighlight } = await import("@/editor/agentFocus");
    const mapB = addSecondMap();
    const project = store.getCurrent();
    const mapA = project.startMapId;
    project.maps[mapA]!.name = "광장";
    project.maps[mapB]!.name = "숲길";
    store.replace(project);
    editorState.set({ currentMapId: mapA });

    const highlights: Array<{ mapId: string; bounds: { x: number; y: number; width: number; height: number } }> = [];
    const unsubscribeFocus = subscribeAgentFocusHighlight((target) => {
      if (target?.bounds) {
        highlights.push({ mapId: target.mapId, bounds: { ...target.bounds } });
      }
    });

    try {
      let threadWithDiffId = "";
      vi.mocked(runPiCommand).mockImplementationOnce(async (command, surface) => {
        threadWithDiffId = surface.threadId ?? "";
        const before = structuredClone(store.getCurrent());
        const after = structuredClone(before);
        const map = after.maps[mapA]!;
        // (5, 4) 주변 2×2 칸 변경
        map.lowerTiles[4 * map.width + 5] = (map.lowerTiles[4 * map.width + 5] ?? 0) + 1;
        map.lowerTiles[5 * map.width + 6] = (map.lowerTiles[5 * map.width + 6] ?? 0) + 1;
        store.replace(after);
        surface.showChangeReceipt?.({
          before,
          after,
          mapId: mapA,
          title: "분수 설치",
          detail: "광장 중앙 분수",
          chips: [],
          toolNames: ["paint_tiles"],
        });
        surface.appendBubble("assistant", "분수를 놓았습니다.");
        surface.onRunAudit?.([{ kind: "user", text: command.task }, { kind: "assistant", text: "분수를 놓았습니다." }]);
        return true;
      });

      const panel = renderAiChatPanel({ clock: () => 40_000 }) as unknown as FakeElement;
      await whenAiChatPanelSettled();
      startThreadFor(mapA);
      await send(panel, "광장에 분수 놓기");
      expect(threadWithDiffId).toBeTruthy();

      // 바꾼 자리 근거가 없는 질문 스레드(숲길)
      let threadWithoutDiffId = "";
      vi.mocked(runPiCommand).mockImplementationOnce(async (command, surface) => {
        threadWithoutDiffId = surface.threadId ?? "";
        surface.appendBubble("assistant", "숲길에는 이벤트가 없습니다.");
        surface.onRunAudit?.([{ kind: "user", text: command.task }, { kind: "assistant", text: "숲길에는 이벤트가 없습니다." }]);
        return true;
      });
      editorState.set({ currentMapId: mapB });
      startThreadFor(mapB);
      await send(panel, "숲길 상태 알려줘");
      expect(threadWithoutDiffId).toBeTruthy();

      highlights.length = 0;
      await openThread(threadWithDiffId);
      expect(editorState.get().currentMapId).toBe(mapA);
      expect(highlights).toHaveLength(1);
      expect(highlights[0]?.mapId).toBe(mapA);
      expect(highlights[0]?.bounds).toEqual({ x: 4, y: 3, width: 4, height: 4 });

      // 근거 없는 스레드를 열면 집 맵으로만 이동하고 임의 사각형은 절대 그리지 않는다.
      highlights.length = 0;
      await openThread(threadWithoutDiffId);
      expect(editorState.get().currentMapId).toBe(mapB);
      expect(highlights).toHaveLength(0);
    } finally {
      unsubscribeFocus();
    }
  });

  it("opening a game-wide thread reveals the modified database item in the center", async () => {
    const { selectedRecordIdForSession } = await import("@/editor/panels/databaseRecordViewSession");
    let gameWideThreadId = "";
    vi.mocked(runPiCommand).mockImplementationOnce(async (command, surface) => {
      gameWideThreadId = surface.threadId ?? "";
      const before = structuredClone(store.getCurrent());
      const after = structuredClone(before);
      const baseItem = after.database.items[0];
      const addedItem = baseItem
        ? { ...structuredClone(baseItem), id: "item_elixir_star", name: "별빛 비약" }
        : ({ id: "item_elixir_star", name: "별빛 비약" } as ProjectItem);
      after.database.items = [...after.database.items, addedItem as typeof after.database.items[number]];
      store.replace(after);
      surface.showChangeReceipt?.({
        before,
        after,
        mapId: "",
        title: "별빛 비약 추가",
        detail: "아이템 1개 추가",
        chips: [],
        toolNames: ["create_item"],
      });
      surface.appendBubble("assistant", "별빛 비약을 추가했습니다.");
      surface.onRunAudit?.([{ kind: "user", text: command.task }, { kind: "assistant", text: "별빛 비약을 추가했습니다." }]);
      return true;
    });
    type ProjectItem = ReturnType<typeof store.getCurrent>["database"]["items"][number];

    const mapA = store.getCurrent().startMapId;
    const panel = renderAiChatPanel({ clock: () => 50_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    startThreadFor(null);
    await send(panel, "별빛 비약 아이템 만들어줘");
    expect(gameWideThreadId).toBeTruthy();

    startThreadFor(mapA);
    await openThread(gameWideThreadId);
    expect(selectedRecordIdForSession("items")).toBe("item_elixir_star");
    const dbOpeningOrModal =
      document.body.querySelector("[data-testid='database-modal']")
      ?? document.body.querySelector("[data-testid='database-modal-opening']");
    expect(dbOpeningOrModal).not.toBeNull();
  });

  it("renaming a thread updates ai-thread-head and preserves customTitle across later saves, and deleting resets viewed thread", async () => {
    const project = store.getCurrent();
    const mapA = project.startMapId;
    project.maps[mapA]!.name = "광장";
    store.replace(project);
    editorState.set({ currentMapId: mapA });

    const panel = renderAiChatPanel({ clock: () => 60_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    const created = startThreadFor(mapA)!;
    await send(panel, "첫 요청 문장");
    expect(findByTestId(panel, "ai-thread-head")?.textContent).toBe("첫 요청 문장 · 광장");

    await renameThread(created.id, "광장 분수 설계안");
    await whenAiChatPanelSettled();
    expect(findByTestId(panel, "ai-thread-head")?.textContent).toBe("광장 분수 설계안 · 광장");
    expect((await loadConversation(created.id))?.title).toBe("광장 분수 설계안");

    // 이어서 대화를 보내도 사용자가 지정한 이름이 deriveTitle 로 덮어써지지 않는다.
    await send(panel, "가로등도 추가해줘");
    expect(findByTestId(panel, "ai-thread-head")?.textContent).toBe("광장 분수 설계안 · 광장");
    expect((await loadConversation(created.id))?.title).toBe("광장 분수 설계안");

    // 현재 보고 있는 스레드를 지우면 저장소에서 사라지고 새 빈 스레드로 바뀐다.
    await deleteThread(created.id);
    await whenAiChatPanelSettled();
    expect(await loadConversation(created.id)).toBeNull();
    expect(panel.dataset.aiConversationId).not.toBe(created.id);
    expect(findByTestId(panel, "ai-thread-head")?.textContent).toBe("새 스레드 · 광장");
  });

  it("⋯ 고급 메뉴의 서버에서 대화 기록 가져오기가 hydrateConversationArchive 를 호출한다", async () => {
    const conversationsMod = await import("@/ai/conversationStore");
    const hydrateSpy = vi.spyOn(conversationsMod, "hydrateConversationArchive").mockResolvedValueOnce({
      imported: 2,
      skipped: 1,
      rejected: 0,
      durable: true,
    });
    const panel = renderAiChatPanel({ clock: () => 70_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();
    const recoverBtn = findByTestId(panel, "ai-command-menu-recover-conversations");
    expect(recoverBtn).not.toBeNull();
    recoverBtn!.click();
    await whenAiChatPanelSettled();
    expect(hydrateSpy).toHaveBeenCalledTimes(1);
    expect(hydrateSpy).toHaveBeenCalledWith(expect.objectContaining({
      projectContextKey: conversationScopeKey(store.getProjectIdentity(), store.getCurrent()),
    }));
  });

  it("same-map drag-region handoffs spawn separate threads that run concurrently when disjoint and wait when overlapping", async () => {
    const mapA = store.getCurrent().startMapId;
    editorState.set({ currentMapId: mapA });
    const gates: Array<() => void> = [];
    vi.mocked(runPiCommand).mockImplementation(async () => {
      await new Promise<void>((resolve) => { gates.push(resolve); });
      return true;
    });

    renderAiChatPanel({ clock: () => 80_000 });
    await whenAiChatPanelSettled();

    // 1) 첫 번째 영역 드래그 지시
    requestAiRegionHandoff({
      mapId: mapA,
      region: { x: 1, y: 1, width: 4, height: 4 },
      instruction: "꽃밭 만들어 줘",
      autoRun: true,
    });
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(1), SEND_WAIT);

    // 2) 같은 맵의 겹치지 않는 두 번째 영역 드래그 지시 → 새 스레드로 분기되어 즉시 동시 실행된다.
    requestAiRegionHandoff({
      mapId: mapA,
      region: { x: 10, y: 1, width: 4, height: 4 },
      instruction: "연못 만들어 줘",
      autoRun: true,
    });
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(2), SEND_WAIT);

    const call1 = vi.mocked(runPiCommand).mock.calls[0]!;
    const call2 = vi.mocked(runPiCommand).mock.calls[1]!;
    expect(call1[1].threadId).toBeTruthy();
    expect(call2[1].threadId).toBeTruthy();
    expect(call2[1].threadId).not.toBe(call1[1].threadId);
    expect(call1[0].region).toEqual({ mapId: mapA, x: 1, y: 1, width: 4, height: 4 });
    expect(call2[0].region).toEqual({ mapId: mapA, x: 10, y: 1, width: 4, height: 4 });

    // 3) 첫 번째 영역과 겹치는 세 번째 영역 드래그 지시 → 세 번째 스레드가 생기고 대기열에서 기다린다.
    requestAiRegionHandoff({
      mapId: mapA,
      region: { x: 2, y: 2, width: 4, height: 4 },
      instruction: "울타리 둘러 줘",
      autoRun: true,
    });
    await vi.waitFor(() => expect(mapRunQueue().tickets().filter((t) => t.mapKey === mapA)).toHaveLength(3), SEND_WAIT);
    const mapTickets = mapRunQueue().tickets().filter((t) => t.mapKey === mapA);
    expect(mapTickets.filter((t) => t.status === "running")).toHaveLength(2);
    expect(mapTickets.filter((t) => t.status === "waiting")).toHaveLength(1);
    expect(new Set(mapTickets.map((t) => t.threadId)).size).toBe(3);

    // 1번이 끝나면 겹쳐서 기다리던 3번이 이어서 시작한다.
    gates[0]!();
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(3), SEND_WAIT);
    gates[1]!();
    gates[2]!();
    await vi.waitFor(() => expect(mapRunQueue().running()).toHaveLength(0), SEND_WAIT);
  });

  it("starts in persistent Lead orchestrator mode, stays across map switches, delegates parallel workers non-blockingly, and auto-reports settlement", async () => {
    const mapB = addSecondMap();
    const project = store.getCurrent();
    const mapA = project.startMapId;
    project.maps[mapA]!.name = "광장";
    project.maps[mapB]!.name = "숲길";
    store.replace(project);
    editorState.set({ currentMapId: mapA });

    const workerReleases: Array<() => void> = [];
    vi.mocked(runPiCommand)
      .mockImplementationOnce(async (_cmd, surface, options) => {
        expect(options?.leadOrchestrator).toBe(true);
        expect(surface.background).toBe(true);
        // 리드가 두 맵에 워커를 병렬 위임한다.
        surface.onEvent?.({
          type: "lead_action",
          action: { kind: "delegate", workerId: "w_plaza", mapId: mapA, title: "광장 분수 시공", task: "광장 중앙에 분수를 놓아 줘" },
        });
        surface.onEvent?.({
          type: "lead_action",
          action: { kind: "delegate", workerId: "w_forest", mapId: mapB, title: "숲길 오두막 시공", task: "숲길 북쪽에 오두막을 지어 줘" },
        });
        surface.appendBubble("assistant", "광장과 숲길 워커를 동시에 배정했습니다.");
        return true;
      })
      .mockImplementationOnce(async (_cmd, surface, options) => {
        expect(options?.leadOrchestrator).toBeUndefined();
        expect(surface.background).toBe(true);
        expect(options?.independentMapIds).toContain(mapB);
        await new Promise<void>((resolve) => { workerReleases.push(resolve); });
        surface.onEvent?.({ type: "assistant", text: "광장 분수 배치를 마쳤습니다." });
        return true;
      })
      .mockImplementationOnce(async (_cmd, surface, options) => {
        expect(options?.leadOrchestrator).toBeUndefined();
        expect(surface.background).toBe(true);
        expect(options?.independentMapIds).toContain(mapA);
        await new Promise<void>((resolve) => { workerReleases.push(resolve); });
        surface.onEvent?.({ type: "assistant", text: "숲길 오두막 배치를 마쳤습니다." });
        return true;
      });

    const panel = renderAiChatPanel({ clock: () => 37_000 }) as unknown as FakeElement;
    await whenAiChatPanelSettled();

    // 1) 초기 상태는 프로젝트 상주 리드이며, 맵을 전환해도 리드 세션이 유지되고 elsewhere 띠가 뜨지 않는다.
    const leadId = panel.dataset.aiConversationId;
    expect(findByTestId(panel, "ai-thread-head")?.textContent).toBe("리드 · 오케스트레이션");
    expect(findByTestId(panel, "ai-input")?.getAttribute("placeholder")).toBe("리드에게 시키기 (현재: 광장)…");
    editorState.set({ currentMapId: mapB });
    expect(panel.dataset.aiConversationId).toBe(leadId);
    expect(findByTestId(panel, "ai-thread-elsewhere")).toBeNull();
    expect(findByTestId(panel, "ai-input")?.getAttribute("placeholder")).toBe("리드에게 시키기 (현재: 숲길)…");

    // 2) 리드에게 지시하면 리드는 잠금 없이 두 워커를 비동기 위임하고, 화면은 리드에 머문다.
    //    리드 턴은 하단 작업 스트림·인라인 작업 카드를 쌓지 않고 위임 워커 행과 말풍선만 깔끔하게 보여 준다.
    await send(panel, "광장에 분수, 숲길에 오두막을 동시에 지어 줘");
    await vi.waitFor(() => expect(vi.mocked(runPiCommand).mock.calls.length).toBe(3), SEND_WAIT);
    expect(panel.dataset.aiConversationId).toBe(leadId);
    expect(panel.querySelectorAll('[data-testid="ai-lead-worker-card"]').length).toBe(2);
    expect(panel.querySelectorAll('[data-testid="ai-run-stream"]').length).toBe(0);
    expect(panel.querySelectorAll('[data-testid="ai-work-card"]').length).toBe(0);
    expect(panel.querySelectorAll('[data-testid="ai-lead-thinking"]').length).toBe(0);
    expect(mapRunQueue().running().length).toBe(2);

    // 3) 워커 스레드 열람 시 「← 리드로 돌아가기」 띠가 나타나고, 클릭하면 리드로 복귀한다.
    findByTestId(panel, "ai-lead-worker-open")?.click();
    expect(panel.dataset.aiConversationId).not.toBe(leadId);
    expect((findByTestId(panel, "ai-back-to-lead-bar") as unknown as { hidden?: boolean })?.hidden).toBe(false);
    findByTestId(panel, "ai-back-to-lead")?.click();
    expect(panel.dataset.aiConversationId).toBe(leadId);
    expect((findByTestId(panel, "ai-back-to-lead-bar") as unknown as { hidden?: boolean })?.hidden).toBe(true);

    // 4) 워커 완료 시 별도 중복 보고 카드를 쌓지 않고 기존 1줄 위임 카드가 제자리에서 완료 상태로 갱신된다.
    for (const release of workerReleases) release();
    await vi.waitFor(() => {
      const cards = [...panel.querySelectorAll('[data-testid="ai-lead-worker-card"]')] as unknown as FakeElement[];
      expect(cards.length).toBe(2);
      expect(cards.every((card) => card.dataset.state === "done")).toBe(true);
    }, SEND_WAIT);
    expect(panel.querySelectorAll('[data-testid="ai-lead-worker-report"]').length).toBe(0);
    expect(openLead()?.id).toBe(leadId);
  });
});
