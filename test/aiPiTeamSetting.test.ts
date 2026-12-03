// @vitest-environment happy-dom

import { afterEach, beforeAll, beforeEach, describe, expect, it } from "vitest";
import { AI_CONFIG_STORAGE_KEY, defaultAiConfig, loadAiConfig } from "@/ai/llmClient";
import { resetModalStackForTest } from "@/editor/ui/modalStack";
import { findByTestId, installFakeDom, type FakeElement } from "./fakeDom";
import { isolateTimers } from "./mergedTeardown";

describe("aiPiTeamSetting & retired work controls", () => {
  isolateTimers();
  let restoreDom: (() => void) | null = null;
  let storage: Map<string, string>;

  beforeAll(async () => { await import("@/editor/panels/aiSettingsModal"); });
  beforeEach(() => {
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
  });

  async function openModal(): Promise<FakeElement> {
    const { openAiSettingsModal } = await import("@/editor/panels/aiSettingsModal");
    openAiSettingsModal();
    const modal = findByTestId(document.body as unknown as FakeElement, "ai-settings-modal");
    if (!modal) throw new Error("ai-settings-modal missing");
    findByTestId(modal, "ai-settings-tab-work")?.click();
    return modal;
  }

  it("단순화된 작업 탭에서는 충돌·실험용 레거시 옵션을 숨긴다", async () => {
    storage.set(AI_CONFIG_STORAGE_KEY, JSON.stringify({ ...defaultAiConfig(), piTeam: true }));
    const modal = await openModal();
    expect(findByTestId(modal, "ai-config-route")).toBeNull();
    expect(findByTestId(modal, "ai-config-pi-team")).toBeNull();
    expect(findByTestId(modal, "ai-config-autonomy")).toBeNull();
    expect(findByTestId(modal, "ai-config-reasoning")).toBeNull();
    expect(findByTestId(modal, "ai-config-agentmode")).toBeNull();
    expect(findByTestId(modal, "ai-config-image-plan-count")).toBeNull();
  });

  it("기존 팀 비트·자율성 설정은 실행 호환성을 위해 읽을 수 있다", () => {
    storage.set(AI_CONFIG_STORAGE_KEY, JSON.stringify({ piTeam: true, autonomyLevel: "max" }));
    expect(loadAiConfig().piTeam).toBe(true);
    expect(loadAiConfig().autonomyLevel).toBe("max");
  });
});
