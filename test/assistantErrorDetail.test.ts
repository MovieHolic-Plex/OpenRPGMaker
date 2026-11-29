import { afterEach, describe, expect, it } from "vitest";
import { assistantErrorLead, mountAssistantErrorDetail } from "@/editor/panels/assistantErrorDetail";
import { el } from "@/util/dom";
import { installFakeDom } from "./fakeDom";

const RAW = "명령 초안을 만들지 못했어요. 추가하거나 바꿀 명령을 구체적으로 적고 다시 시도해 주세요. — 이 요청은 기존 명령을 지우라는 말이 없는데 결과에서 기존 명령 1개가 사라져 적용하지 않았습니다. 새로 넣을 것만 mode:'append' 로 다시 요청하세요(기존 명령은 그대로 남습니다).";

describe("assistant error card", () => {
  let restore: (() => void) | undefined;
  afterEach(() => restore?.());

  it("keeps the lead to one sentence and leaves mode instructions in the detail", () => {
    expect(assistantErrorLead(RAW)).toBe("명령 초안을 만들지 못했어요.");
    expect(assistantErrorLead(RAW)).not.toContain("mode:");
    expect(assistantErrorLead("")).toBe("다시 시도해 주세요.");
  });

  it("shows the error once, with one primary action", () => {
    restore = installFakeDom();
    const log = el("div", { class: "ai-chat-log" });
    const echo = el("div", {
      class: "ai-command-row",
      dataset: { role: "assistant" },
      children: [el("div", { class: "ai-command-row-body", text: RAW })],
    });
    const bubble = el("div", { class: "ai-command-row-body" });
    const row = el("div", {
      class: "ai-command-row",
      dataset: { role: "system" },
      children: [bubble],
    });
    log.append(echo, row);
    document.body.append(log);

    let retried = 0;
    mountAssistantErrorDetail(bubble, { message: RAW, onRetry: () => { retried += 1; }, onOpenSettings: () => {} });

    expect(echo.classList.contains("ai-assistant-error-echo")).toBe(true);
    expect(bubble.querySelector(".ai-assistant-error-card-text")?.textContent).toBe("명령 초안을 만들지 못했어요.");
    expect(bubble.querySelectorAll(".ai-assistant-error-card-text")).toHaveLength(1);
    expect(bubble.querySelector(".ai-assistant-error-card-text")?.textContent).not.toContain("mode:");
    expect(bubble.querySelector("[data-testid='ai-error-detail']")?.textContent).toContain("mode:'append'");
    const primary = bubble.querySelector("[data-testid='ai-retry-turn']");
    expect(primary?.className).toContain("is-primary");
    expect(primary?.textContent).toBe("다시");
    (primary as HTMLButtonElement).click();
    expect(retried).toBe(1);
    expect(bubble.querySelector("[data-testid='ai-error-open-settings']")).not.toBeNull();
    expect(bubble.querySelector("[data-testid='ai-retry-turn']")).not.toBeNull();
  });

  it("does not hide an earlier turn that happens to share the error text", () => {
    restore = installFakeDom();
    const log = el("div", { class: "ai-chat-log" });
    const older = el("div", {
      class: "ai-command-row",
      dataset: { role: "assistant" },
      children: [el("div", { class: "ai-command-row-body", text: RAW })],
    });
    const user = el("div", {
      class: "ai-command-row",
      dataset: { role: "user" },
      children: [el("div", { text: "다시" })],
    });
    const recap = el("div", {
      class: "ai-command-row",
      dataset: { role: "system" },
      children: [el("div", { class: "ai-run-recap", text: "토큰 미보고 · LLM 2회 · 9초" })],
    });
    const bubble = el("div", { class: "ai-command-row-body" });
    const row = el("div", { class: "ai-command-row", dataset: { role: "system" }, children: [bubble] });
    log.append(older, user, recap, row);
    document.body.append(log);
    mountAssistantErrorDetail(bubble, { message: RAW, recap: "토큰 미보고 · LLM 2회 · 9초", onRetry: () => {} });
    expect(older.classList.contains("ai-assistant-error-echo")).toBe(false);
    expect(bubble.querySelector("[data-testid='ai-error-detail']")?.textContent).toContain("LLM 2회");
  });

  it("only reports the failed turn's own recap", () => {
    restore = installFakeDom();
    const log = el("div", { class: "ai-chat-log" });
    const earlierRecap = el("div", {
      class: "ai-command-row",
      dataset: { role: "system" },
      children: [el("div", { class: "ai-run-recap", text: "토큰 120 · LLM 5회 · 31초" })],
    });
    const bubble = el("div", { class: "ai-command-row-body" });
    const row = el("div", { class: "ai-command-row", dataset: { role: "system" }, children: [bubble] });
    log.append(earlierRecap, row);
    document.body.append(log);
    mountAssistantErrorDetail(bubble, { message: RAW, onRetry: () => {} });
    const detail = bubble.querySelector("[data-testid='ai-error-detail']")?.textContent ?? "";
    expect(detail).not.toContain("LLM 5회");
    expect(detail).not.toContain("## 실행 정보");
  });
});
