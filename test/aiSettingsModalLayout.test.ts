/** @vitest-environment happy-dom */
import { afterEach, beforeAll, beforeEach, describe, expect, it, vi } from "vitest";
import { modalStackDepthForTest, resetModalStackForTest } from "@/editor/ui/modalStack";
import { findByTestId, installFakeDom, type FakeElement } from "./fakeDom";
import { clearCachedAuthStatus } from "@/ai/authStatusCache";

const fetchChatGptAuthStatus = vi.fn();
vi.mock("@/ai/chatgptOAuthClient", async () => {
  const actual = await import("@/ai/chatgptOAuthClient");
  return {
    ...actual,
    fetchChatGptAuthStatus: (...args: unknown[]) => fetchChatGptAuthStatus(...args),
  };
});

const REQUIRED_TEST_IDS = [
  "ai-settings-modal",
  "ai-settings-close",
  "ai-settings-body",
  "ai-settings-rail",
  "ai-settings-tab-account",
  "ai-settings-tab-work",
  "ai-settings-pane-account",
  "ai-settings-pane-work",
  "ai-three-providers",
  "ai-settings-add-account",
  "ai-quick-connect",
  "ai-config",
  "ai-config-apply-immediately",
  "ai-config-dialogue-polish",
  "ai-config-image-plan",
  "ai-config-store-auto-search",
  "ai-font-size",
  "ai-config-saved-hint",
] as const;

let restoreDom: (() => void) | null = null;
let storage: Map<string, string>;

beforeAll(async () => { await import("@/editor/panels/aiSettingsModal"); });

beforeEach(() => {
  vi.clearAllMocks();
  clearCachedAuthStatus();
  fetchChatGptAuthStatus.mockResolvedValue({ connected: false });
  restoreDom = installFakeDom();
  resetModalStackForTest();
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
});

afterEach(async () => {
  const { closeAiSettingsModal } = await import("@/editor/panels/aiSettingsModal");
  closeAiSettingsModal();
  resetModalStackForTest();
  restoreDom?.();
  restoreDom = null;
  Reflect.deleteProperty(globalThis, "localStorage");
  vi.unstubAllGlobals();
});

async function openModal(): Promise<FakeElement> {
  const { openAiSettingsModal } = await import("@/editor/panels/aiSettingsModal");
  openAiSettingsModal();
  const modal = findByTestId(document.body as unknown as FakeElement, "ai-settings-modal");
  if (!modal) throw new Error("ai-settings-modal missing");
  return modal;
}

describe("AI 설정 모달 2탭 레이아웃", () => {
  it("왼쪽 메뉴 둘(AI 연결 · 작업/표시)만 두고 레거시 중복 섹션을 제거한다", async () => {
    const modal = await openModal();
    const rail = findByTestId(modal, "ai-settings-rail");
    expect(rail?.querySelectorAll("button").map(button => button.dataset.testid)).toEqual([
      "ai-settings-tab-account",
      "ai-settings-tab-work",
    ]);

    expect(findByTestId(modal, "ai-settings-tab-account")?.getAttribute("aria-current")).toBe("page");
    const account = findByTestId(modal, "ai-settings-pane-account")!;
    expect(account.hidden).toBe(false);
    expect(findByTestId(account, "ai-three-providers")).not.toBeNull();
    // API 키 · 커스텀 서버 접힘은 기본 접힌 상태로 1개만 남는다.
    expect(findByTestId(account, "ai-settings-add-account")?.getAttribute("open")).toBeNull();
    expect(findByTestId(account, "ai-quick-connect")).not.toBeNull();

    // 제거된 중복·레거시 탭 및 섹션은 렌더하지 않는다.
    for (const removed of [
      "ai-settings-tab-model",
      "ai-settings-tab-display",
      "ai-settings-tab-usage",
      "ai-settings-other-ways",
      "ai-settings-local-programs",
      "ai-settings-direct-advanced",
      "ai-settings-chatgpt-hero",
      "ai-settings-chatgpt-account",
      "ai-model-presets",
      "ai-role-matrix",
      "ai-config-maxtokens",
      "ai-config-autonomy",
      "ai-config-reasoning",
      "ai-config-agentmode",
      "ai-config-pi-team",
      "ai-config-image-plan-count",
      "ai-background-opacity",
      "ai-render-weight",
      "ai-tool-usage",
    ]) {
      expect(findByTestId(modal, removed), removed).toBeNull();
    }

    const work = findByTestId(modal, "ai-settings-pane-work")!;
    expect(work.hidden).toBe(true);
    findByTestId(modal, "ai-settings-tab-work")?.click();
    expect(work.hidden).toBe(false);
    expect(account.hidden).toBe(true);
    expect(findByTestId(work, "ai-settings-section-behavior")).not.toBeNull();
    expect(findByTestId(work, "ai-settings-section-display")).not.toBeNull();
    expect(findByTestId(work, "ai-config-apply-immediately")).not.toBeNull();
    expect(findByTestId(work, "ai-font-size")).not.toBeNull();
  });

  it("동작 스위치는 기존 키를 자동 저장하고 단계 적용 모드를 보존한다", async () => {
    storage.set("oprn:ai-config", JSON.stringify({ piApply: "step", piApplyPolicyVersion: 1 }));
    const modal = await openModal();
    findByTestId(modal, "ai-settings-tab-work")?.click();
    const apply = findByTestId(modal, "ai-config-apply-immediately");
    const polish = findByTestId(modal, "ai-config-dialogue-polish");
    const image = findByTestId(modal, "ai-config-image-plan");
    const hint = findByTestId(modal, "ai-config-saved-hint");

    expect(findByTestId(modal, "ai-config-save")).toBeNull();
    expect(hint?.textContent).toBe("자동 저장");
    for (const control of [apply, polish, image]) expect(control?.getAttribute("role")).toBe("switch");
    expect(apply?.getAttribute("aria-checked")).toBe("false");

    apply?.click();
    expect(JSON.parse(storage.get("oprn:ai-config") ?? "{}").piApply).toBe("default");
    expect(hint?.textContent).toMatch(/^자동 저장됨 · .+\d{1,2}:\d{2}/u);

    apply?.click();
    polish?.click();
    image?.click();
    expect(JSON.parse(storage.get("oprn:ai-config") ?? "{}")).toMatchObject({
      piApply: "step", dialoguePolishAfterBuild: false, imagePlanBuild: false,
    });

    // 스토어 에셋 자동 검색은 기본 On(true)이며, 끄고 켤 수 있다.
    const storeAutoSearch = findByTestId(modal, "ai-config-store-auto-search");
    expect(storeAutoSearch?.getAttribute("role")).toBe("switch");
    expect(storeAutoSearch?.getAttribute("aria-checked")).toBe("true");
    storeAutoSearch?.click();
    expect(storeAutoSearch?.getAttribute("aria-checked")).toBe("false");
    expect(storage.get("oprn:store-auto-search")).toBe("0");
    storeAutoSearch?.click();
    expect(storeAutoSearch?.getAttribute("aria-checked")).toBe("true");
    expect(storage.get("oprn:store-auto-search")).toBe("1");
  });

  it("글자 크기 설명을 화면 텍스트로 제공하고 변경 시 즉시 저장한다", async () => {
    const modal = await openModal();
    findByTestId(modal, "ai-settings-tab-work")?.click();
    expect(modal.textContent).toContain("채팅 로그, 제안 카드, 도구 로그의 글자 크기입니다.");
    const fontSelect = findByTestId(modal, "ai-font-size");
    if (!fontSelect) throw new Error("font size select missing");
    fontSelect.value = "large";
    fontSelect.dispatchEvent(new Event("change"));
    expect(storage.get("oprn:ai-font-size")).toBe("large");
  });

  it("필수 testid를 유지하고 modalStack 한 계층으로 등록한다", async () => {
    const modal = await openModal();
    for (const testId of REQUIRED_TEST_IDS) {
      expect(findByTestId(document.body as unknown as FakeElement, testId), testId).not.toBeNull();
    }
    expect(modalStackDepthForTest()).toBe(1);

    findByTestId(modal, "ai-settings-close")?.click();
    expect(modalStackDepthForTest()).toBe(0);
  });
});
