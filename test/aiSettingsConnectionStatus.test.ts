/** @vitest-environment happy-dom */
import { afterEach, beforeAll, beforeEach, describe, expect, it, vi } from "vitest";
import { findByTestId, installFakeDom, type FakeElement } from "./fakeDom";

let start: typeof import("@/start/settings/settingsDialog");
let editor: typeof import("@/editor/panels/aiSettingsModal");
let connection: typeof import("@/editor/panels/aiConnectionStatus");
let closeStart: (() => void) | undefined;
let restoreDom: () => void;

beforeAll(async () => {
  [start, editor, connection] = await Promise.all([
    import("@/start/settings/settingsDialog"),
    import("@/editor/panels/aiSettingsModal"),
    import("@/editor/panels/aiConnectionStatus"),
  ]);
});

beforeEach(() => {
  vi.useFakeTimers();
  restoreDom = installFakeDom();
  const storage = new Map<string, string>([
    ["oprn:ai-config", JSON.stringify({ providerId: "openai-codex", model: "gpt-6.2-sol" })],
  ]);
  vi.stubGlobal("localStorage", {
    getItem: (key: string) => storage.get(key) ?? null,
    setItem: (key: string, value: string) => storage.set(key, value),
    removeItem: (key: string) => storage.delete(key),
  });
  vi.stubGlobal("fetch", fetchResponse);
  authResponse = () => Response.json(account);
  cliResponse = () => Response.json(noClis);
});

afterEach(() => {
  editor.closeAiSettingsModal();
  closeStart?.();
  closeStart = undefined;
  connection.resetAiConnectionStatusCache();
  restoreDom();
  vi.unstubAllGlobals();
  vi.useRealTimers();
});

const account = { connected: true, authKind: "oauth", accountEmail: "player@example.invalid" };
const noClis = {
  clis: [
    { id: "claude", label: "Claude Code" },
    { id: "codex", label: "Codex (ChatGPT)" },
    { id: "gemini", label: "Gemini CLI" },
  ].map((row) => ({
    ...row, state: "not-installed", stateLabel: "설치 필요", found: false,
    install: { command: "", help: "", url: "" }, login: { command: "", help: "" },
    models: [], defaults: { routine: "", deep: "" }, billing: "unknown",
  })),
};
let authResponse: () => Response | Promise<Response>;
let cliResponse: () => Response | Promise<Response>;

async function fetchResponse(input: string): Promise<Response> {
  const url = new URL(input, "http://oprn.invalid");
  if (url.pathname === "/auth/status" && url.searchParams.get("provider") === "openai-codex") {
    return authResponse();
  }
  if (url.pathname === "/v1/local-agents") {
    return cliResponse();
  }
  if (url.pathname === "/auth/openai-compat") return Response.json({ endpoints: [] });
  return Response.json({ connected: false });
}

function byId(id: string): FakeElement {
  const element = findByTestId(document.body as unknown as FakeElement, id);
  if (!element) throw new Error(`Missing ${id}`);
  return element;
}

describe("AI settings connection status", () => {
  it("shares the ChatGPT sign-in across both start and editor dialogs via the 3-provider card", async () => {
    await connection.refreshAiConnectionStatus();
    expect(connection.getAiConnectionStatus()).toMatchObject({ kind: "ready", providerId: "openai-codex" });

    closeStart = start.openSettingsDialog().close;
    const detail = byId("ai-provider-detail");
    expect(detail.textContent).toContain(account.accountEmail);
    expect(findByTestId(document.body as unknown as FakeElement, "ai-settings-other-ways")).toBeNull();
    expect(findByTestId(document.body as unknown as FakeElement, "ai-settings-local-programs")).toBeNull();

    byId("start-settings-tab-general").click();
    byId("start-settings-tab-ai").click();
    expect(byId("ai-provider-detail").textContent).toContain(account.accountEmail);
    closeStart();

    editor.openAiSettingsModal({ nativeSelects: true });
    expect(byId("ai-provider-detail").textContent).toContain(account.accountEmail);
    expect(byId("ai-settings-add-account").getAttribute("open")).toBeNull();
  });
});
