// @vitest-environment happy-dom
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { clearConversations } from "@/ai/conversationStore";
import { closeAiSettingsModal, openAiSettingsModal } from "@/editor/panels/aiSettingsModal";
import { modalStackEntryCountForTest, registerModal } from "@/editor/ui/modalStack";

vi.mock("@/ai/chatgptOAuthClient", async (original) => ({
  ...await original<typeof import("@/ai/chatgptOAuthClient")>(),
  fetchChatGptAuthStatus: vi.fn().mockResolvedValue({ connected: false }),
}));

function control<T extends HTMLElement = HTMLElement>(id: string): T {
  const node = document.querySelector<T>(`[data-testid="${id}"]`);
  if (!node) throw new Error(`Missing control ${id}`);
  return node;
}

function key(target: HTMLElement, value: string, shiftKey = false): KeyboardEvent {
  const event = new KeyboardEvent("keydown", { key: value, shiftKey, bubbles: true, cancelable: true });
  target.dispatchEvent(event);
  return event;
}

let opener: HTMLButtonElement;
beforeEach(async () => {
  localStorage.clear();
  await clearConversations();
  opener = document.createElement("button");
  document.body.append(opener);
  opener.focus();
});
afterEach(async () => {
  closeAiSettingsModal();
  document.body.replaceChildren();
  await clearConversations();
});

describe("settings modal focus", () => {
  it("wraps both Tab boundaries when the first or last control is focused", () => {
    const modal = openAiSettingsModal();
    const last = document.createElement("button");
    modal.querySelector('[role="dialog"]')?.append(last);
    const first = control("ai-settings-close");
    first.focus();
    expect(key(first, "Tab", true).defaultPrevented).toBe(true);
    expect(document.activeElement).toBe(last);
    expect(key(last, "Tab").defaultPrevented).toBe(true);
    expect(document.activeElement).toBe(first);
  });

  it.each(["button", "backdrop", "escape", "api"] as const)("restores the opener when closed by %s", (path) => {
    const modal = openAiSettingsModal();
    control("ai-settings-close").focus();
    if (path === "button") control("ai-settings-close").click();
    else if (path === "backdrop") modal.dispatchEvent(new MouseEvent("mousedown", { bubbles: true }));
    else if (path === "escape") key(control("ai-settings-close"), "Escape");
    else closeAiSettingsModal();
    expect(modal.isConnected).toBe(false);
    expect(document.activeElement).toBe(opener);
    expect(modalStackEntryCountForTest()).toBe(0);
  });

  it("yields Tab and outside dismissal to a newer modal", () => {
    const modal = openAiSettingsModal();
    const child = document.createElement("div");
    const childButton = document.createElement("button");
    child.append(childButton);
    document.body.append(child);
    const closeChild = registerModal(child, () => child.remove());
    childButton.focus();
    try {
      expect(key(control("ai-settings-close"), "Tab", true).defaultPrevented).toBe(false);
      modal.dispatchEvent(new MouseEvent("mousedown", { bubbles: true }));
      expect(modal.isConnected).toBe(true);
      expect(document.activeElement).toBe(childButton);
    } finally { closeChild(); }
  });

  it("does not steal newer modal focus when programmatically disposed", () => {
    const modal = openAiSettingsModal();
    const child = document.createElement("div");
    const childButton = document.createElement("button");
    child.append(childButton);
    document.body.append(child);
    const closeChild = registerModal(child, () => child.remove());
    childButton.focus();
    try {
      closeAiSettingsModal();
      expect(modal.isConnected).toBe(false);
      expect(document.activeElement).toBe(childButton);
    } finally { closeChild(); }
  });
});

it("excludes hidden, inert, disabled and negative-tabindex controls from settings boundaries", () => {
  const tail = document.createElement("div");
  tail.innerHTML = '<button data-testid="last-enabled">Tail</button><button disabled>Disabled</button><div hidden><button>Hidden</button></div><div inert><button>Inert</button></div><button tabindex="-1">Skipped</button><div style="display:none"><button>CSS hidden</button></div><details><summary tabindex="0">Summary</summary><button>Closed details</button></details>';
  const modal = openAiSettingsModal();
  modal.querySelector('[role="dialog"]')?.append(tail);
  const first = control("ai-settings-close");
  first.focus();
  key(first, "Tab", true);
  expect(document.activeElement).toBe(tail.querySelector("summary"));
});

it("escapes the select, then settings and restores each opener", () => {
  const modal = openAiSettingsModal();
  control("ai-settings-tab-display").click();
  const trigger = modal.querySelector<HTMLButtonElement>('[data-custom-select-for="ai-font-size"]');
  if (!trigger) throw new Error("Missing font select trigger");
  trigger.click();
  key(trigger, "Escape");
  expect(modal.isConnected).toBe(true);
  expect(trigger.getAttribute("aria-expanded")).toBe("false");
  expect(document.activeElement).toBe(trigger);
  key(trigger, "Escape");
  expect(modal.isConnected).toBe(false);
  expect(document.activeElement).toBe(opener);
});

it("restores the replacement topbar settings button after the toolbar rerenders", () => {
  opener.dataset.testid = "topbar-ai-settings";
  openAiSettingsModal();
  const replacement = document.createElement("button");
  replacement.dataset.testid = "topbar-ai-settings";
  opener.replaceWith(replacement);

  control("ai-settings-close").click();

  expect(document.activeElement).toBe(replacement);
});
