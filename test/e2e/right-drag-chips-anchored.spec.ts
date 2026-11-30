import { expect, test } from "@playwright/test";

// 우클릭 드래그 → 선택 바가 선택 영역을 가리지 않고 그 옆에 뜨는지 (우하단 고정 아님) 검증.
// 기존: fixedSelectionChipsPosition → 캔버스 우하단 고정.
// 변경: anchoredSelectionChipsPosition → 영역 아래(자리 없으면 위·옆), 영역과 겹치지 않음.
//
// 이 파일은 한동안 `_verify_` 접두어를 달고 방치돼 있었다 — 우클릭 드래그가 영역 작업 창을
// 바로 열던 시기에는 창이 칩 바를 가려(창이 열려 있는 동안 오버레이는 숨는다) 여기 단정이
// 구조적으로 성립할 수 없었다. 제스처가 다시 "영역을 잡는 동작"이 되면서 정식 스펙으로 돌아왔다.

test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => {
    localStorage.setItem("oprn:editor-ui-mode", "expert");
  });
});

test("우클릭 드래그 놓은 자리에 선택 칩이 뜬다 (우하단 고정 아님)", async ({ page }) => {
  await page.goto("/?freshProject=1");
  await expect(page.getByTestId("edit-canvas")).toBeVisible({ timeout: 20000 });
  const canvas = page.getByTestId("edit-canvas").locator("canvas");

  // 캔버스 크기 확보 (Locator 에는 waitForElementState 가 없다 — ElementHandle 전용 API 였다)
  await expect(canvas).toBeVisible({ timeout: 20000 });
  const box = await canvas.boundingBox();
  if (!box) throw new Error("canvas bounding box missing");

  // 캔버스 중앙 근처에서 우클릭 드래그: (cx-60, cy-40) → (cx+60, cy+40)
  const cx = box.x + box.width / 2;
  const cy = box.y + box.height / 2;
  const x0 = cx - 60, y0 = cy - 40, x1 = cx + 60, y1 = cy + 40;

  await page.mouse.move(x0, y0);
  await page.mouse.down({ button: "right" });
  // 드래그 중 이동 (moved=true 유도)
  for (let i = 1; i <= 6; i++) {
    await page.mouse.move(x0 + (x1 - x0) * (i / 6), y0 + (y1 - y0) * (i / 6));
    await page.waitForTimeout(20);
  }
  await page.mouse.up({ button: "right" });

  // 선택 칩 바가 뜬다
  const chips = page.getByTestId("selection-action-chips");
  await expect(chips).toBeVisible({ timeout: 5000 });

  const chipBox = await chips.boundingBox();
  if (!chipBox) throw new Error("chips bounding box missing");
  // 드래그로 잡은 영역(타일 스냅 여유 8px)과 바가 겹치지 않는다.
  const sel = {
    left: Math.min(x0, x1) - 8,
    top: Math.min(y0, y1) - 8,
    right: Math.max(x0, x1) + 8,
    bottom: Math.max(y0, y1) + 8,
  };
  const overlaps =
    chipBox.x < sel.right &&
    chipBox.x + chipBox.width > sel.left &&
    chipBox.y < sel.bottom &&
    chipBox.y + chipBox.height > sel.top;
  expect(overlaps).toBe(false);
  // 우하단 고정이 아니다 — 바는 선택 근처(중앙)에 있다.
  const chipCenterY = chipBox.y + chipBox.height / 2;
  const canvasBottom = box.y + box.height;
  expect(Math.abs(chipCenterY - canvasBottom)).toBeGreaterThan(80);
  // 영역 드래그 안내 토스트는 띄우지 않는다.
  await expect(page.getByText("영역을 잡았어요")).toHaveCount(0);

  // 입력창이 먼저 보이고, 더보기 팝오버 안의 복사 버튼도 확인
  await expect(page.getByTestId("selection-chip-prompt")).toBeVisible();
  await expect(page.getByTestId("selection-chip-prompt")).toBeFocused();
  await expect(page.getByTestId("selection-chip-more")).toBeVisible();
  await page.getByTestId("selection-chip-more").click();
  await expect(page.getByTestId("selection-chip-copy")).toBeVisible();

  // 스크린샷 증거
  await page.screenshot({ path: "output/evidence/right-drag-chips-anchored.png", fullPage: false });
});
