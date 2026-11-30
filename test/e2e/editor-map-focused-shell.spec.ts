import { expect, test } from "@playwright/test";
import { AI_CONFIG_STORAGE_KEY, AI_CONFIG_VERSION } from "@/ai/llmClient";
import { chatgptFixtureConfig } from "../helpers/chatgptFixtureConfig";
import { openAdvancedAiSettings, openTopbarAiSettings } from "./topbarNavigation";

test("edit mode restores existing chrome, removes the bottom bar, and exposes scrollable AI settings", async ({ page }) => {
  await page.addInitScript(() => localStorage.setItem("oprn:editor-ui-mode", "expert"));
  await page.setViewportSize({ width: 1024, height: 768 });
  await page.goto("/?freshProject=1");

  await expect(page.getByTestId("edit-canvas")).toBeVisible({ timeout: 15_000 });
  // 맵 메뉴(2026-08-26)·게임 메뉴·클래식 툴바 행·작업 칩(2026-09-03)은 없다.
  // 2026-11 톱바 개편: 세계관·보기·명령 팔레트 칩·랜덤 전투는 ⌘K 로, 도움말·AI 설정은 ⋯ 안으로 옮겼다.
  for (const testId of [
    "menu-project",
    "toolbar-save",
    "toolbar-database",
    "canvas-command-open-assistant",
    "topbar-test-play",
  ]) {
    await expect(page.getByTestId(testId)).toBeVisible();
  }
  // 버튼 줄이기 2회차: 소재·⋯ 는 프로젝트 메뉴 안으로 옮겼다(DOM 에는 숨긴 채 남는다).
  for (const moved of ["toolbar-resource-manager", "menu-more-tools"]) await expect(page.getByTestId(moved)).toBeHidden();
  for (const moved of ["toolbar-world", "workspace-panels-button", "workspace-command-palette-button", "topbar-battle-test"]) {
    await expect(page.getByTestId(moved)).toHaveCount(0);
  }

  for (const testId of [
    "editor-statusbar",
    "db-connection-status",
    "ai-connection-chip",
    "toggle-layout-bboxes",
    "ai-connection-status",
    "ai-settings-toggle",
    "ai-settings-command-bar",
  ]) {
    await expect(page.getByTestId(testId)).toHaveCount(0);
  }

  await openTopbarAiSettings(page);
  await expect(page.getByTestId("ai-settings-modal")).toBeVisible();
  await expect(page.getByTestId("ai-settings-modal")).toHaveCSS("position", "fixed");
  await expect(page.getByTestId("ai-settings-modal")).toHaveCSS("display", "grid");
  await expect(page.locator(".ai-settings-window")).toHaveCSS("display", "grid");
  // 왼쪽 메뉴 둘(AI 연결 · 작업/표시), 겹쳐 뜨는 고급 시트는 없다.
  await expect(page.getByTestId("ai-settings-rail").getByRole("button")).toHaveCount(2);
  await expect(page.getByTestId("ai-settings-advanced")).toHaveCount(0);
  await openAdvancedAiSettings(page);

  // The work/display controls must fit cleanly on a narrow window.
  await page.setViewportSize({ width: 490, height: 720 });
  const content = page.locator(".ai-settings-content");
  const paneRight = await content.evaluate(element => element.getBoundingClientRect().left + element.clientWidth);
  const fontTrigger = page.locator('[data-custom-select-for="ai-font-size"]');
  await expect(fontTrigger).toBeVisible();
  const box = await fontTrigger.boundingBox();
  expect(box).not.toBeNull();
  expect((box?.x ?? 0) + (box?.width ?? 0)).toBeLessThanOrEqual(paneRight + 0.5);

  await expect(page.getByTestId("ai-settings-body")).toHaveCSS("overflow-y", "hidden");
  await expect(content).toHaveCSS("overflow-y", "auto");
  expect(scroll.top).toBeGreaterThan(0);
  // 수동 「지금 저장」은 없다 — 본문 끝은 자동 저장 상태만 보여 준다.
  await expect(page.getByTestId("ai-config-saved-hint")).toBeVisible();

  // The assistant is mounted during editor bootstrap, before database.css is
  // lazy-loaded. Its first paint still needs a real flex workspace instead of
  // a block-flow panel below the canvas.
  await page.getByTestId("ai-settings-close").click();
  await page.setViewportSize({ width: 1024, height: 768 });
  const aiPanel = page.locator(".ai-chat-panel").first();
  await expect(aiPanel).toHaveCSS("display", "flex");
  await expect(aiPanel).toHaveCSS("position", "relative");
  const aiPanelBox = await aiPanel.boundingBox();
  expect(aiPanelBox).not.toBeNull();
  expect(aiPanelBox?.width ?? 0).toBeGreaterThan(0);
  expect(aiPanelBox?.height ?? 0).toBeGreaterThan(0);
});

test("ChatGPT sign-in and quality share the settings connection and role controls", async ({ page }) => {
  let signedIn = false;
  const actions: string[] = [];
  await page.route("**/auth/**", async route => {
    const request = route.request();
    const url = new URL(request.url());
    const provider = url.searchParams.get("provider");
    if (provider === "openai-codex" && request.method() === "POST") {
      if (url.pathname === "/auth/login") { signedIn = true; actions.push("login"); }
      if (url.pathname === "/auth/logout") { signedIn = false; actions.push("logout"); }
    }
    const connected = provider === "openai-codex" && signedIn;
    await route.fulfill({ json: { connected, accountEmail: connected ? "you@example.com" : undefined, endpoints: [] } });
  });
  await page.route("**/v1/local-agents*", route => route.fulfill({ json: { clis: [] } }));
  // 공장 기본이 Claude Sonnet 5.5 · high 로 바뀐 뒤(#4939) 이 시험은 ChatGPT 길을 본다 — 공장 기본에 기대지 않고 ChatGPT 고정물로 시작한다.
  const seeded = JSON.stringify({ ...chatgptFixtureConfig(), configVersion: AI_CONFIG_VERSION });
  await page.addInitScript(({ key, value }) => {
    if (!localStorage.getItem(key)) localStorage.setItem(key, value);
  }, { key: AI_CONFIG_STORAGE_KEY, value: seeded });
  await page.goto("/?freshProject=1&lang=en");
  await expect(page.getByTestId("edit-canvas")).toBeVisible({ timeout: 15_000 });
  await page.locator("body").press("Control+K");
  const search = page.getByTestId("command-palette-search");
  await search.fill("AI settings");
  await page.getByTestId("command-palette-item-command-topbar-ai-settings").click();
  const modal = page.getByTestId("ai-settings-modal");
  await expect(modal.getByTestId("ai-three-providers")).toBeVisible();
  await modal.getByRole("button", { name: "Sign in with ChatGPT" }).click();
  await expect(modal.getByTestId("ai-provider-detail")).toContainText("you@example.com");

  await modal.getByTestId("ai-settings-tab-work").click();
  const polish = modal.getByRole("switch", { name: "Polish dialogue after building" });
  await polish.press("Space");
  await expect(polish).not.toBeChecked();
  await polish.press("Space");
  await expect(polish).toBeChecked();

  await modal.getByTestId("ai-settings-tab-account").click();
  await modal.getByTestId("ai-provider-disconnect-gpt").click();
  await expect(modal.getByRole("button", { name: "Sign in with ChatGPT" })).toBeVisible();
  expect(actions).toEqual(["login", "logout"]);
});
