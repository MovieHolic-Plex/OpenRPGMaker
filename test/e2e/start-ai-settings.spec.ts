import { expect, test } from "@playwright/test";

test("the launcher chip and menu open the simplified 2-tab shared AI form", async ({ page }) => {
  await page.addInitScript(() => {
    localStorage.setItem("oprn:ai-config", JSON.stringify({ providerId: "openai-codex", model: "gpt-6.2-sol" }));
    Object.defineProperty(window, "oprn", { configurable: true, value: { start: { recentProjects: async () => [] } } });
  });
  await page.route("**/auth/**", route => {
    const url = new URL(route.request().url());
    const connected = url.pathname === "/auth/status" && url.searchParams.get("provider") === "openai-codex";
    return route.fulfill({ json: { connected, accountEmail: connected ? "builder@example.invalid" : undefined, endpoints: [] } });
  });
  await page.route("**/v1/local-agents*", route => route.fulfill({
    json: { clis: ["claude", "codex", "gemini"].map(id => ({ id, state: "not-installed", install: { url: "" } })) },
  }));
  await page.goto("/start-screen.html?lang=en");

  const chip = page.getByTestId("first-run-ai-status");
  const settings = page.getByTestId("start-settings");
  await chip.click();
  await expect(settings.getByTestId("ai-three-providers")).toBeVisible();
  await expect(settings.getByTestId("ai-provider-detail")).toContainText("builder@example.invalid");
  await expect(settings.getByTestId("ai-quick-connect")).toBeHidden();
  await settings.getByTestId("ai-settings-add-account-toggle").click();
  await expect(settings.getByTestId("ai-quick-connect")).toBeVisible();

  await settings.getByTestId("ai-settings-tab-work").click();
  await expect(settings.getByTestId("ai-settings-pane-work")).toBeVisible();
  await expect(settings.getByTestId("ai-font-size")).toBeVisible();

  const aiTab = settings.getByTestId("start-settings-tab-ai");
  await aiTab.press("ArrowRight");
  await expect(settings.getByTestId("start-locale-select")).toBeVisible();
  await expect(settings.getByTestId("start-settings-tab-general")).toBeFocused();
  await page.keyboard.press("ArrowRight");
  await expect(settings.getByTestId("start-settings-tab-about")).toHaveAttribute("aria-selected", "true");
  await expect(settings.getByText("Credits", { exact: true })).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(chip).toBeFocused();

  await page.getByTestId("first-run-more").click();
  await page.getByTestId("first-run-more-settings").click();
  await expect(aiTab).toHaveAttribute("aria-selected", "true");
  await expect(settings.getByTestId("ai-three-providers")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.getByTestId("first-run-more")).toBeFocused();
});
