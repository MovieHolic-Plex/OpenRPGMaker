// test/aiAssistantSession*.test.ts 세 파일이 함께 쓰는 도우미다(2026-12-14, 한 파일 22분을 샤드 균형을 위해 나눴다).
import { approvedReviewResponse, imageDeliveryForRequest } from "../independentReviewFixture";
import { vi } from "vitest";
import { resetMapEditHistory } from "@/editor/mapEditHistory";
import { store } from "@/project/store";
import type { Project } from "@/project/types";
import type { ToolImageRenderer } from "@/ai/assistantSession";
import { createSharedTilesetBlankProject } from "./sharedBlankProject";

export const MILESTONE_TEST_ENV = {
  VITE_LEGACY_DB_ANON_KEY: "test-anon-key",
  VITE_LEGACY_DB_PROJECT_ID: "rpg-zzu-test-project",
  VITE_LEGACY_DB_URL: "http://dbserver:8100",
} as const;

export function stubLegacyDbEnv(): void {
  vi.stubEnv("VITE_LEGACY_DB_ANON_KEY", MILESTONE_TEST_ENV.VITE_LEGACY_DB_ANON_KEY);
  vi.stubEnv("VITE_LEGACY_DB_PROJECT_ID", MILESTONE_TEST_ENV.VITE_LEGACY_DB_PROJECT_ID);
  vi.stubEnv("VITE_LEGACY_DB_URL", MILESTONE_TEST_ENV.VITE_LEGACY_DB_URL);
}

/**
 * 마일스톤 자동 적용이 실제 LegacyDb를 건드리지 않도록 헤르메틱 환경을 설치한다.
 * 자율 런 테스트는 독립 검수 후 배치 자동 적용 경로를 타므로 필수다.
 */
export function installMilestoneHermeticEnv(project: Project): void {
  stubLegacyDbEnv();
  vi.stubGlobal("fetch", (async () => new Response(null, { status: 201 })) satisfies typeof fetch);
  store._setPersistenceStateForTest({ loaded: false, remotePersistenceEnabled: false, disabledReason: null });
  store.replace(project);
  resetMapEditHistory();
}

/** 마일스톤 스토어 초기화만(적용 없는 테스트용 — env/fetch 스텁 불필요). */
export function initMilestoneStore(project: Project): void {
  store._setPersistenceStateForTest({ loaded: false, remotePersistenceEnabled: false, disabledReason: null });
  store.replace(project);
  resetMapEditHistory();
}


export const MILESTONE_PLAN_SHAPE = {
  goal: "타이틀 3단계 개선",
  layers: [
    {
      title: "타이틀",
      items: [
        { title: "1차 제목", instruction: "set_title_screen {title:'t1'}", successTools: ["set_title_screen"] },
        { title: "2차 제목", instruction: "set_title_screen {title:'t2'}", successTools: ["set_title_screen"] },
        { title: "3차 제목", instruction: "set_title_screen {title:'t3'}", successTools: ["set_title_screen"] },
      ],
    },
  ],
};

export async function load() {
  const [assistantSession, llm] = await Promise.all([
    import("@/ai/assistantSession"),
    import("@/ai/llmClient"),
  ]);
  return {
    AssistantSession: assistantSession.AssistantSession,
    hasRawToolCallMarkup: assistantSession.hasRawToolCallMarkup,
    sanitizeAssistantText: assistantSession.sanitizeAssistantText,
    truncatedTurnText: assistantSession.truncatedTurnText,
    AGENT_RUN_MAX_TOTAL_STEPS: assistantSession.AGENT_RUN_MAX_TOTAL_STEPS,
    TOKEN_BUDGET_STATUS_TEXT: assistantSession.TOKEN_BUDGET_STATUS_TEXT,
    createBlankProject: createSharedTilesetBlankProject,
    llm,
  };
}

export type ChatResult = import("@/ai/llmClient").ChatResult;
export type ChatRequest = import("@/ai/llmClient").ChatRequest;

// Writer scripts and the independent zero-tool transport are separate conversations.
export function scriptedChat(steps: readonly ChatResult[]) {
  let i = 0;
  return async (_config: unknown, request: ChatRequest): Promise<ChatResult> => {
    const approval = approvedReviewResponse(request);
    if (approval) return approval;
    if (i >= steps.length) throw new Error("scripted chat exhausted");
    return { ...steps[i++]!, imageDelivery: imageDeliveryForRequest(request) };
  };
}

// Lifecycle double only: real show_map_region capture, delivery and revision gates
// still run. This one-pixel PNG makes no assertion about rendered map quality.
export const lifecycleImage = { label: "Lifecycle map capture", dataUrl: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=" };
export const renderLifecycleImages: ToolImageRenderer = async () => [lifecycleImage];
export const inspectMap = (mapId: string, w: number, h: number): ChatResult =>
  assistantToolCall("show_map_region", { mapId, x: 0, y: 0, w, h });

export function assistantToolCall(name: string, args: unknown, id = `c_${name}`, content: string | null = null): ChatResult {
  return {
    message: { role: "assistant", content, tool_calls: [{ id, type: "function", function: { name, arguments: JSON.stringify(args) } }] },
    finishReason: "tool_calls",
  } as ChatResult;
}

export function assistantFinal(text: string): ChatResult {
  return { message: { role: "assistant", content: text, tool_calls: undefined }, finishReason: "stop" } as ChatResult;
}

export const CONFIG = { authMode: "apiKey" as const, baseUrl: "x", model: "stub-model", liteModel: "stub-model", apiKey: "sk", maxToolCalls: 8, maxTokens: 512, agentMode: "chat" as const };
// Multi-map reviews carry complete before/after originals. Use a catalogued
// million-token reviewer rather than the unknown stub model's 128K fallback.
export const LARGE_REVIEW_CONFIG = { ...CONFIG, model: "gemini-2.5-flash" };
export const AUTO_SINGLE_CONFIG = { ...CONFIG, agentMode: "auto" as const };
export const ORCH_CONFIG = { ...CONFIG, model: "supervisor-model", liteModel: "executor-model", maxToolCalls: 12, agentMode: "auto" as const };
/** 짧은 한 줄은 plannerSkip 이 본문으로 직행하므로, 플래너 계약을 재는 테스트는 다단계 표지를 붙인다. */
export const ORCH_GOAL = "이 작업을 단계로 진행해줘. ";
// 플래너 라운드(오케스트레이션 게이트 통과 시 항상 선행)가 소비하는 1스텝 — direct 로 통과시킨다.
export const PLANNER_DIRECT = assistantFinal('{"action":"direct","reason":"한 턴으로 충분"}');
// 공급자 고유 센티넬(예전엔 특정 공급자의 raw 구분자를 함께 넣었다)은 뺐다 — 감지는 공급자를
// 가리지 않는 `<tool_call>` / `<invoke name=` 두 형태로만 이뤄진다.
export const RAW_TOOL_MARKUP_FIXTURE = `적용됨이어서 길을 깐 뒤 NPC 5명을 배치하겠습니다...<tool_call><invoke name="proposetilevocabulary">...`;


// ── 자율 실행 드라이버 묶음이 쓰는 스크립트 조각 ──
export function toolCallResult(name: string, args: unknown, id: string): ChatResult {
  return {
    message: {
      role: "assistant",
      content: null,
      tool_calls: [{ id, type: "function", function: { name, arguments: JSON.stringify(args) } }],
    },
    finishReason: "tool_calls",
  } as ChatResult;
}

export function finalResult(text: string): ChatResult {
  return { message: { role: "assistant" as const, content: text }, finishReason: "stop" } as ChatResult;
}

/** 3항목 계획 — 각 항목은 set_title_screen 쓰기 성공으로 자동 완료(successTools)된다. */
export const THREE_ITEM_PLAN = {
  goal: "타이틀 3단계 개선",
  layers: [
    {
      title: "타이틀",
      items: [
        { title: "1차 제목", instruction: "set_title_screen {title:'t1'}", successTools: ["set_title_screen"] },
        { title: "2차 제목", instruction: "set_title_screen {title:'t2'}", successTools: ["set_title_screen"] },
        { title: "3차 제목", instruction: "set_title_screen {title:'t3'}", successTools: ["set_title_screen"] },
      ],
    },
  ],
};
export const THREE_ITEM_PLAN_JSON = JSON.stringify({ action: "new_plan", ...THREE_ITEM_PLAN });
export const RESUME_JSON = JSON.stringify({ action: "resume", reason: "같은 목표 계속" });
export const titleWrite = (id: string, title: string): ChatResult => toolCallResult("set_title_screen", { title }, id);
export const statusTexts = (session: { getAuditEntries(): readonly { kind: string; text?: string }[] }): string[] =>
  session.getAuditEntries().filter((e) => e.kind === "status").map((e) => String(e.text));
export const ORCH_AUTO = { ...ORCH_CONFIG, maxToolCalls: 4 };

/** 스크립트 소진 시 영구 오류로 던진다 — 일시 오류 재시도(백오프)로 늘어지지 않게 즉시 실패.
 *  name:"LlmError" + status 없음은 isRetryableLlmError 기준 재시도 대상이라, 여기선 401 성격의
 *  영구 오류로 만들기 위해 status 필드를 함께 심는다. */
export const exhausted = (): never => {
  throw new (class extends Error {
    readonly status = 401;
    constructor() {
      super("scripted chat exhausted");
      this.name = "LlmError";
    }
  })();
};
