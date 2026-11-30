// AI 어시스턴트 채팅 패널 — 접기 토글 + 설정 자동 저장 + 세션 설정 반영.
// 사용자 불만 회귀 테스트: (1) 패널을 접을 수 없었다, (2) API 키/설정이 저장되지 않는 것처럼
// 보였다(세션이 생성 시점 설정을 캐시), (3) 감독/실행 모델 기본값이 DEFAULT_MODEL 과 일치한다.
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { renderAiChatPanel, teardownAiChatPanel } from "@/editor/panels/aiChatPanel";
import { closeAiSettingsModal, openAiSettingsModal } from "@/editor/panels/aiSettingsModal";
import { AssistantSession } from "@/ai/assistantSession";
import { AI_CONFIG_STORAGE_KEY, DEFAULT_LITE_MODEL, DEFAULT_MODEL, defaultAiConfig, loadAiConfig } from "@/ai/llmClient";
import { isModelValidForAuthMode } from "@/ai/modelCatalog";
import { OH_MY_PI_PROVIDERS, ohMyPiAuthKind } from "@/ai/ohMyPiProviders";
import { providersForKind } from "@/ai/aiConnectionKind";
import { createBlankProject } from "@/project/defaults";
import { store } from "@/project/store";
import { FakeElement, findByTestId, installFakeDom, renderWithFakeDom } from "./fakeDom";
import { chatgptFixtureConfig } from "./helpers/chatgptFixtureConfig";

// Tests here build the ~63MB blank project (createBlankProject) and drive assistant sessions or editor
// panels over it, fingerprinting/copying it per session. Under ci-full load (8 workers on 4-core runners)
// single tests measured 10-50s, past vitest's 15s default, so the budget is raised for this file only.
vi.setConfig({ testTimeout: 120_000 });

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

beforeEach(() => {
  // .env 의 VITE_LLM_API_URL 이 테스트 환경까지 로드되어 defaultAiConfig 가 apiKey 모드로
  // 바뀌는 것을 막고, 이 파일의 "chatgpt 기본" 전제를 deterministic 하게 유지한다.
  vi.stubEnv("VITE_LLM_API_URL", "");
  vi.stubEnv("VITE_LLM_API_KEY", "");
  store.replace(createBlankProject());
  restoreDom = installFakeDom({ window: true });
  installFakeLocalStorage();
});

afterEach(() => {
  // 문서를 걷기 전에 패널·설정 모달을 닫는다 — 열린 채로 두면 뒤늦게 온 연결·경로 조회 응답이 걷힌 문서에 그리려다
  // «document/HTMLElement is not defined» 미처리 거절을 낸다(run 45943948659: aiLockScrim·aiRoleMatrixSettings 37건).
  teardownAiChatPanel();
  closeAiSettingsModal();
  restoreDom?.();
  restoreDom = null;
  Reflect.deleteProperty(globalThis, "localStorage");
  vi.unstubAllEnvs();
});

// 칩 접힘(`is-collapsed`)은 side·float 축이다 — glass 는 입력줄을 남기는 fold 로 갈라졌다
// (test/aiGlassFold.test.ts).
function renderPanel(dock: "glass" | "side" | "float" = "side"): FakeElement {
  return renderWithFakeDom(() => renderAiChatPanel({ getChatDock: () => dock }));
}

describe("패널 접기", () => {
  // 현재 UI: 패널은 접힌 채 부팅하고(loadPanelCollapsed(true)), 접기 단추는 사이드바 도구 전환이 아니라
  // 패널 자체를 여닫으며 그 선택을 oprn:ai-panel-collapsed 에 저장한다.
  it("접힌 채 부팅하고, 펼치기·접기가 패널을 여닫으며 선택을 저장한다", () => {
    const panel = renderPanel();
    expect(panel.classList.contains("is-collapsed")).toBe(true);
    findByTestId(panel, "ai-collapsed-restore")?.click();
    expect(panel.classList.contains("is-collapsed")).toBe(false);
    expect(storage.get("oprn:ai-panel-collapsed")).toBe("0");
    findByTestId(panel, "ai-collapse")?.click();
    expect(panel.classList.contains("is-collapsed")).toBe(true);
    expect(storage.get("oprn:ai-panel-collapsed")).toBe("1");
  });

  it("저장된 펼침 선택은 다음 부팅에도 지킨다", () => {
    storage.set("oprn:ai-panel-collapsed", "0");
    const panel = renderPanel();
    expect(panel.classList.contains("is-collapsed")).toBe(false);
    expect(panel.classList.contains("is-left-sidebar")).toBe(true);
  });
});

function openSettingsSurface(panel: FakeElement): FakeElement {
  expect(findByTestId(panel, "ai-settings-command-bar")).toBeNull();
  expect(findByTestId(panel, "ai-settings-toggle")).toBeNull();
  openAiSettingsModal();
  const modal = findByTestId(document.body as unknown as FakeElement, "ai-settings-modal");
  if (!modal) throw new Error("ai-settings-modal missing");
  return modal;
}

describe("설정 자동 저장", () => {
  it("AI 패널 밖의 전용 설정 모달이 2탭(AI 연결 · 작업/표시)과 핵심 컨트롤만 제공한다", () => {
    const panel = renderPanel();
    const modal = openSettingsSurface(panel);
    // 브라우저 보관 키·엔드포인트 입력은 제거됐다 — 평문 키가 localStorage 에 남던 근원이다.
    expect(findByTestId(modal, "ai-config-baseurl")).toBeNull();
    expect(findByTestId(modal, "ai-config-apikey")).toBeNull();
    expect(findByTestId(modal, "ai-three-providers")).not.toBeNull();
    expect(findByTestId(modal, "ai-settings-add-account")).not.toBeNull();
    expect(findByTestId(modal, "ai-settings-tab-model")).toBeNull();
    expect(findByTestId(modal, "ai-settings-tab-display")).toBeNull();
    expect(findByTestId(modal, "ai-settings-tab-usage")).toBeNull();

    const workPane = findByTestId(modal, "ai-settings-pane-work");
    findByTestId(modal, "ai-settings-tab-work")?.click();
    expect(workPane?.hidden).toBe(false);
    expect(findByTestId(workPane!, "ai-config-apply-immediately")).not.toBeNull();
    expect(findByTestId(workPane!, "ai-font-size")).not.toBeNull();
  });

  it("키 입력칸이 아예 없고 저장된 blob 의 apiKey·baseUrl 은 빈 문자열이다", () => {
    const panel = renderPanel();
    const modal = openSettingsSurface(panel);

    expect(findByTestId(modal, "ai-config-apikey")).toBeNull();
    expect(findByTestId(modal, "ai-companion-api-key")).toBeNull();
    expect(findByTestId(modal, "ai-companion-save-key")).toBeNull();

    findByTestId(modal, "ai-settings-tab-work")?.click();
    findByTestId(modal, "ai-config-dialogue-polish")?.click();

    const raw = storage.get(AI_CONFIG_STORAGE_KEY) ?? "";
    const stored = JSON.parse(raw || "{}");
    expect(stored.apiKey).toBe("");
    expect(stored.baseUrl).toBe("");
    expect(raw).not.toContain("sk-");
  });

  it("제공자 레지스트리 계약과 기본 모델 상수·명시적 모델 보존을 유지한다", () => {
    expect(OH_MY_PI_PROVIDERS.map((p) => p.id).slice(0, 3)).toEqual(["openai-codex", "anthropic", "google-antigravity"]);
    expect(providersForKind("oauth")).toEqual(providersForKind("apiKey"));
    expect(ohMyPiAuthKind("openai-codex")).toBe("oauth");
    expect(isModelValidForAuthMode("chatgpt", "gpt-6.2-sol", "openai-codex")).toBe(true);
    expect(DEFAULT_MODEL).toBe("gemini-4-argon");
    expect(DEFAULT_LITE_MODEL).toBe("gemini-4-argon");

    storage.set(AI_CONFIG_STORAGE_KEY, JSON.stringify({
      ...chatgptFixtureConfig(),
      model: "claude-opus-4-8",
      liteModel: "grok-4.6",
    }));
    const corrected = loadAiConfig();
    expect(corrected.providerId).toBe("openai-codex");
    expect(corrected.model).toBe("claude-opus-4-8");
    expect(corrected.liteModel).toBe("grok-4.6");
  });

  it("수동 저장 버튼은 없고 변경 이벤트가 자동 저장한다", () => {
    const panel = renderPanel();
    const modal = openSettingsSurface(panel);
    expect(findByTestId(modal, "ai-config-save")).toBeNull();
    expect(findByTestId(modal, "ai-config-saved-hint")).not.toBeNull();

    findByTestId(modal, "ai-settings-tab-work")?.click();
    const imagePlan = findByTestId(modal, "ai-config-image-plan");
    if (!imagePlan) throw new Error("image plan switch missing");
    imagePlan.click();

    const stored = JSON.parse(storage.get(AI_CONFIG_STORAGE_KEY) ?? "{}");
    expect(stored.imagePlanBuild).toBe(false);
    expect(stored.baseUrl).toBe("");
  });
});

describe("agentMode 설정", () => {
  it("agentMode 키가 없는 옛 설정 blob은 로드 시 'auto'로 백필된다", () => {
    storage.set(AI_CONFIG_STORAGE_KEY, JSON.stringify({ ...defaultAiConfig(), agentMode: undefined }));
    const loaded = loadAiConfig();
    expect(loaded.agentMode).toBe("auto");
  });

  it("agentMode가 이상한 값이면 'auto'로 정규화된다", () => {
    storage.set(AI_CONFIG_STORAGE_KEY, JSON.stringify({ ...defaultAiConfig(), agentMode: "weird" }));
    expect(loadAiConfig().agentMode).toBe("auto");
  });

  it("단순화된 모달에는 충돌하는 agentMode 셀렉트를 노출하지 않는다", () => {
    const panel = renderPanel();
    const modal = openSettingsSurface(panel);
    expect(findByTestId(modal, "ai-config-agentmode")).toBeNull();
  });
});

describe("감사 로그 내보내기", () => {
  function fakeChatSession(): AssistantSession {
    return new AssistantSession(createBlankProject(), {
      config: defaultAiConfig(),
      chat: async () => ({
        message: { role: "assistant" as const, content: "완료했습니다." },
        finishReason: "stop",
      }),
    });
  }

  it("대화가 없으면 null(내보낼 것 없음)을 반환한다", async () => {
    const { combineAuditJson } = await import("@/editor/panels/aiChatPanel");
    expect(combineAuditJson([], null, "m")).toBeNull();
  });

  it("세션 폐기 후에도 누적 히스토리로 내보내기가 가능하다", async () => {
    const { combineAuditJson } = await import("@/editor/panels/aiChatPanel");
    const session = fakeChatSession();
    await session.sendUserMessage("npc 넣어줘", () => {});
    expect(session.getAuditEntries().length).toBeGreaterThanOrEqual(2); // user + assistant

    // 패널의 dropSession과 동일한 흐름: 세션 폐기 전 항목을 히스토리로 회수.
    const history = [...session.getAuditEntries()];
    const json = combineAuditJson(history, null, "custom/free-form-model");
    expect(json).not.toBeNull();
    const parsed = JSON.parse(json ?? "{}");
    expect(parsed.model).toBe("custom/free-form-model");
    expect(parsed.entries.length).toBe(history.length);
    // at(ISO 타임스탬프)는 결함 ⑬(구조화 세션 로그)에서 추가 — 내용 필드만 고정 검증.
    expect(parsed.entries[0]).toMatchObject({ kind: "user", text: "npc 넣어줘" });
  });

  it("현재 세션과 히스토리를 합쳐 내보낸다", async () => {
    const { combineAuditJson } = await import("@/editor/panels/aiChatPanel");
    const previous = fakeChatSession();
    await previous.sendUserMessage("첫 대화", () => {});
    const current = fakeChatSession();
    await current.sendUserMessage("둘째 대화", () => {});

    const json = combineAuditJson([...previous.getAuditEntries()], current, "m");
    const parsed = JSON.parse(json ?? "{}");
    expect(parsed.entries.length).toBe(previous.getAuditEntries().length + current.getAuditEntries().length);
  });
});

describe("세션 설정 반영", () => {
  it("updateConfig가 진행 중인 세션의 설정을 교체한다", () => {
    // 역할별 모델(roleModels)이 있으면 세션의 감독 모델은 ultrabrain 칸이다(configForLegacySupervisor).
    const session = new AssistantSession(createBlankProject(), {
      config: { ...defaultAiConfig(), apiKey: "", ultrabrainModel: "old-model" },
    });
    expect(JSON.parse(session.exportAudit()).model).toBe("old-model");

    session.updateConfig({ ...defaultAiConfig(), apiKey: "sk-or-new", ultrabrainModel: "custom/free-form-model" });
    expect(JSON.parse(session.exportAudit()).model).toBe("custom/free-form-model");
  });
});

describe("대기 화면 설정은 없다", () => {
  it("☰ → 설정 모달과 메뉴 어디에도 대기 화면 라디오가 없다", () => {
    const panel = renderPanel();
    const menu = findByTestId(panel, "ai-command-menu")!;
    expect(findByTestId(menu, "ai-command-temperature-quiet-gold")).toBeNull();
    findByTestId(menu, "ai-command-menu-settings")!.click();
    findByTestId(panel, "ai-assistant-settings-model")!.click();
    const modal = document.querySelector("[data-testid='ai-settings-modal']") as unknown as FakeElement | null;
    expect(modal).not.toBeNull();
    expect(findByTestId(modal!, "ai-settings-section-temperature")).toBeNull();
    expect(findByTestId(modal!, "ai-settings-tab-extra-temperature")).toBeNull();
    expect(findByTestId(modal!, "ai-command-temperature-map-first")).toBeNull();
  });
});
