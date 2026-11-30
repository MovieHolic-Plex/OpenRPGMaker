/** @vitest-environment happy-dom */
// 설정 모달에 브라우저 보관 키·엔드포인트 입력이 없다는 것을 고정한다.
import { afterEach, beforeAll, beforeEach, describe, expect, it, vi } from "vitest";
import { findByTestId, installFakeDom, renderWithFakeDom, type FakeElement } from "./fakeDom";

const fetchChatGptAuthStatus = vi.fn();
const connectOpenAiCompatEndpoint = vi.fn();
vi.mock("@/ai/chatgptOAuthClient", async () => {
  const actual = await import("@/ai/chatgptOAuthClient");
  return {
    ...actual,
    fetchChatGptAuthStatus: (...args: unknown[]) => fetchChatGptAuthStatus(...args),
    connectOpenAiCompatEndpoint: (...args: unknown[]) => connectOpenAiCompatEndpoint(...args),
    startChatGptLogin: vi.fn(),
    saveCompanionApiKey: vi.fn(),
    refreshCompanionAuth: vi.fn(),
  };
});

const AI_CONFIG_KEY = "oprn:ai-config";
let restoreDom: (() => void) | null = null;
let storage: Map<string, string>;

function installFakeLocalStorage(): void {
  storage = new Map();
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

beforeAll(async () => { await import("@/editor/panels/aiSettingsModal"); });

beforeEach(() => {
  vi.clearAllMocks();
  fetchChatGptAuthStatus.mockResolvedValue({ connected: false });
  restoreDom = installFakeDom();
  installFakeLocalStorage();
});

afterEach(() => {
  restoreDom?.();
  restoreDom = null;
  Reflect.deleteProperty(globalThis, "localStorage");
  vi.unstubAllGlobals();
});

async function renderForm(): Promise<{ root: FakeElement; dispose: () => void }> {
  const { renderAiSettingsForm } = await import("@/editor/panels/aiSettingsModal");
  let view!: ReturnType<typeof renderAiSettingsForm>;
  const root = renderWithFakeDom(() => {
    view = renderAiSettingsForm({});
    return view.element;
  });
  return { root, dispose: () => view.dispose() };
}

describe("저장되는 blob 에 비밀이 남지 않는다", () => {
  it("자동 저장 결과의 apiKey·baseUrl 이 빈 문자열이다", async () => {
    const { root, dispose } = await renderForm();
    findByTestId(root, "ai-settings-tab-work")?.click();
    const polish = findByTestId(root, "ai-config-dialogue-polish");
    if (!polish) throw new Error("dialogue polish switch missing");

    polish.click();

    const stored = JSON.parse(storage.get(AI_CONFIG_KEY) ?? "{}");
    expect(stored.dialoguePolishAfterBuild).toBe(false);
    expect(stored.apiKey).toBe("");
    expect(stored.baseUrl).toBe("");
    expect(stored.authMode).toBe("chatgpt");
    dispose();
  });

  it("API 키·커스텀 서버 연결은 저장된 로컬 CLI 엔진을 끄고 그 엔드포인트를 남긴다", async () => {
    storage.set("oprn:assistant-engine", JSON.stringify({
      kind: "local-cli", cli: "claude", routineModel: "claude-opus-5-5", deepModel: "claude-opus-5-5", effort: "medium", policyVersion: 2,
    }));
    connectOpenAiCompatEndpoint.mockResolvedValueOnce({
      ok: true, code: "ok", message: "연결됐어요", model: "deepseek/deepseek-v4.1-flash",
      endpoint: {
        id: "openai-compat:openrouter", name: "OpenRouter", baseUrl: "https://openrouter.ai/api/v1",
        hasKey: true, headerNames: [], reasoningMode: "none", allowModels: [], blockModels: [],
        supportsImages: false, maxOutputTokens: 16384, contextWindow: 128000, firstTokenTimeoutSec: 180,
        allowInsecurePublic: false, models: ["deepseek/deepseek-v4.1-flash"], defaultModel: "deepseek/deepseek-v4.1-flash",
      },
    });
    const { root, dispose } = await renderForm();
    const form = findByTestId(root, "ai-quick-connect");
    const key = findByTestId(root, "ai-quick-connect-key");
    if (!form || !key) throw new Error("빠른 연결 칸이 없다");
    key.value = "sk-test-secret-123";
    form.dispatchEvent(new Event("submit"));
    for (let i = 0; i < 12; i += 1) await Promise.resolve();
    expect(storage.has("oprn:assistant-engine")).toBe(false);
    const stored = JSON.parse(storage.get(AI_CONFIG_KEY) ?? "{}");
    expect(stored.providerId).toBe("openai-compat:openrouter");
    expect(stored.model).toBe("deepseek/deepseek-v4.1-flash");
    expect(stored.apiKey).toBe("");
    expect(JSON.stringify(stored)).not.toContain("sk-test-secret-123");
    dispose();
  });

  it("옛 blob 에 평문 키가 있어도 저장 한 번으로 지워진다", async () => {
    storage.set(AI_CONFIG_KEY, JSON.stringify({
      authMode: "apiKey",
      apiKey: "sk-legacy-LEAK",
      baseUrl: "/api/cliproxy",
      model: "gpt-5.6-sol",
    }));
    const { root, dispose } = await renderForm();
    findByTestId(root, "ai-settings-tab-work")?.click();
    findByTestId(root, "ai-config-image-plan")?.click();

    const raw = storage.get(AI_CONFIG_KEY) ?? "";
    expect(raw).not.toContain("sk-legacy-LEAK");
    expect(raw).not.toContain("/api/cliproxy");
    dispose();
  });
});
