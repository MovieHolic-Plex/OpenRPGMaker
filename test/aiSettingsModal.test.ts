// @vitest-environment happy-dom

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { applyAiBackgroundOpacity, clampAiBackgroundOpacity, loadAiBackgroundOpacity, saveAiBackgroundOpacity } from "@/editor/panels/aiPanelLayout";
import { closeAiSettingsModal, openAiSettingsModal, renderAiSettingsForm } from "@/editor/panels/aiSettingsModal";
import { findByTestId, installFakeDom, type FakeElement } from "./fakeDom";
import { AI_CONFIG_STORAGE_KEY, defaultAiConfig, loadAiConfig, saveAiConfig } from "@/ai/llmClient";
import { generateAiImage } from "@/ai/imageGenerationClient";
import { isolateTimers } from "./mergedTeardown";

vi.mock("@/editor/panels/aiRoleMatrixSettings", async (importOriginal) => ({ ...(await importOriginal<typeof import("@/editor/panels/aiRoleMatrixSettings")>()), fetchConnectedRoutes: () => new Promise<never>(() => undefined), }));
vi.mock("@/editor/panels/aiToolUsagePanel", () => ({ renderAiToolUsagePanel: () => document.createElement("div"), }));
vi.mock("@/ai/chatgptOAuthClient", async (importOriginal) => ({ ...await importOriginal<typeof import("@/ai/chatgptOAuthClient")>(), fetchChatGptAuthStatus: vi.fn().mockResolvedValue({ connected: false }), }));

describe("aiBackgroundOpacity", () => {
  isolateTimers();
  const KEY = "oprn:ai-background-opacity";
  let restore: () => void;
  let storage: Map<string, string>;
  beforeEach(() => {
    restore = installFakeDom();
    storage = new Map();
    vi.stubGlobal("localStorage", {
      getItem: (key: string) => storage.get(key) ?? null,
      setItem: (key: string, value: string) => storage.set(key, String(value)),
      removeItem: (key: string) => storage.delete(key),
    });
  });
  afterEach(() => { closeAiSettingsModal(); restore(); vi.unstubAllGlobals(); });
  describe("assistant background opacity preference", () => {
    it("defaults without writing storage", () => {
      expect(loadAiBackgroundOpacity()).toBe(82);
      expect(storage.has(KEY)).toBe(false);
    });
    it.each([[0, 78], [77, 78], [78, 78], [82.6, 83], [100, 100], [101, 100], [NaN, 82], [Infinity, 82]])("clamps %s to %s", (value, expected) => {
      expect(clampAiBackgroundOpacity(value)).toBe(expected);
      saveAiBackgroundOpacity(value);
      expect(loadAiBackgroundOpacity()).toBe(expected);
      expect(storage.get(KEY)).toBe(String(expected));
    });
    it.each(["", " ", "oops", "NaN", "Infinity", "82%", "{}", "null"])('defaults malformed storage "%s"', (raw) => {
      storage.set(KEY, raw);
      expect(loadAiBackgroundOpacity()).toBe(82);
    });
    it.each([["12", 78], ["150", 100], ["91", 91]])("normalizes stored %s", (raw, expected) => {
      storage.set(KEY, raw);
      expect(loadAiBackgroundOpacity()).toBe(expected);
    });
    it("supports environments without storage", () => {
      vi.stubGlobal("localStorage", undefined);
      expect(loadAiBackgroundOpacity()).toBe(82);
      expect(() => saveAiBackgroundOpacity(90)).not.toThrow();
    });
    it("applies background token only", () => {
      const panel = document.createElement("aside");
      applyAiBackgroundOpacity(panel, 90);
      expect(panel.style.getPropertyValue("--ai-background-opacity")).toBe("90%");
      expect(panel.style.opacity || "").toBe("");
    });
  });
  describe("settings display section", () => {
    it("keeps font size in the simplified work/display tab and omits retired opacity/disabled image controls", () => {
      const modal = openAiSettingsModal() as unknown as FakeElement;
      findByTestId(modal, "ai-settings-tab-work")?.click();
      const display = findByTestId(modal, "ai-settings-section-display")!;
      expect(findByTestId(display, "ai-font-size")).not.toBeNull();
      expect(findByTestId(display, "ai-background-opacity")).toBeNull();
      expect(findByTestId(display, "ai-render-weight")).toBeNull();
    });
  });
});

describe("aiImageSettings", () => {
  isolateTimers();
  let restoreDom: () => void;
  let dispose: (() => void) | undefined;
  beforeEach(() => {
    restoreDom = installFakeDom();
    const storage = new Map<string, string>();
    vi.stubGlobal("localStorage", {
      getItem: (key: string) => storage.get(key) ?? null,
      setItem: (key: string, value: string) => storage.set(key, value),
    });
  });
  afterEach(() => { dispose?.(); dispose = undefined; restoreDom(); vi.unstubAllGlobals(); });
  describe("ChatGPT image settings", () => {
    it.each([
      ["google-antigravity", "gemini-3.1-flash-image"],
      ["openai-codex", "gpt-image-1"],
      ["unknown-provider", "unknown-image"],
      [undefined, undefined],
    ])("옛 그림 설정(%s / %s)을 읽을 때 ChatGPT 로 맞춘다", (imageProviderId, imageModel) => {
      const before = { ...defaultAiConfig(), providerId: "google-antigravity", model: "gemini-4-argon", imageProviderId, imageModel };
      localStorage.setItem(AI_CONFIG_STORAGE_KEY, JSON.stringify(before));
      const migrated = loadAiConfig();
      expect(migrated).toMatchObject({
        providerId: before.providerId, model: before.model,
        imageProviderId: "openai-codex", imageModel: "codex-image-default",
      });
      expect(loadAiConfig()).toEqual(migrated);
      saveAiConfig(migrated);
      expect(JSON.parse(localStorage.getItem(AI_CONFIG_STORAGE_KEY)!)).toMatchObject({
        imageProviderId: "openai-codex", imageModel: "codex-image-default",
      });
      expect(loadAiConfig()).toMatchObject({
        providerId: before.providerId, model: before.model,
        imageProviderId: "openai-codex", imageModel: "codex-image-default",
      });
    });

    it("단순화 모달은 수정 불가(disabled) 이미지 제공자·모델 행을 노출하지 않는다", () => {
      localStorage.setItem(AI_CONFIG_STORAGE_KEY, JSON.stringify({ ...defaultAiConfig(), imageProviderId: "google-antigravity", imageModel: "gemini-3.1-flash-image" }));
      const view = renderAiSettingsForm({});
      dispose = view.dispose;
      const root = view.element as unknown as FakeElement;
      expect(findByTestId(root, "ai-config-image-provider")).toBeNull();
      expect(findByTestId(root, "ai-config-image-model")).toBeNull();
    });

    it("ChatGPT 요청에 참조 그림과 취소를 전달하고 실제 응답 모델을 기록한다", async () => {
      const controller = new AbortController();
      const referenceImages = [{ data: "AAAA", mimeType: "image/png" as const }];
      const fetch = vi.fn(async (_url: unknown, _init?: RequestInit) =>
        new Response(JSON.stringify({ image: { dataUrl: "data:image/png;base64,AAAA", model: "gpt-image-2-codex" } })));
      const result = await generateAiImage({ prompt: "test", referenceImages, signal: controller.signal }, { fetch });
      const init = fetch.mock.calls[0]![1]!;
      expect(new Headers(init.headers).get("X-Oprn-Provider")).toBe("openai-codex");
      expect(JSON.parse(String(init.body))).toMatchObject({ model: "codex-image-default", referenceImages });
      expect(result).toMatchObject({ provider: "openai-codex", model: "gpt-image-2-codex" });
      controller.abort();
      expect(init.signal?.aborted).toBe(true);
    });
  });
});
