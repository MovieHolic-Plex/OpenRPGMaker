import { expect, type Page } from "@playwright/test";

/**
 * 메타데이터가 있는 타일셋은 지형 카드가 기본이다.
 * 격자·분류·칸 클릭을 보는 검수는 개별 타일 탭을 연 뒤 이어서 간다.
 */
export async function showIndividualTiles(page: Page): Promise<void> {
  const palette = page.getByTestId("tile-palette");
  const more = page.getByTestId("palette-more");
  await expect(more.or(palette).first()).toBeVisible({ timeout: 20_000 });
  if (await more.count()) {
    const tab = page.getByTestId("palette-tab-tiles");
    if ((await tab.getAttribute("aria-selected")) !== "true") {
      await more.click();
      await tab.click();
    }
  }
  // 낱장 탭은 이름 있는 묶음이 기본이고 칸 격자는 접혀 있다. 격자 검수는 그 격자를 연다.
  const raw = page.getByTestId("palette-raw-sheet-toggle");
  if (await raw.count()) await raw.click();
  await expect(palette).toBeVisible();
}
