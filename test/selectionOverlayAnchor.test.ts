import { describe, expect, it } from "vitest";
import { anchoredSelectionChipsPosition } from "@/editor/selectionOverlayAnchor";

const canvas = { width: 1000, height: 800 };
const popup = { width: 360, height: 88 };
const gap = 8;
const padding = 8;

function popupRect(pos: { x: number; y: number }) {
  return { x: pos.x, y: pos.y, width: popup.width, height: popup.height };
}

function overlaps(
  a: { x: number; y: number; width: number; height: number },
  b: { x: number; y: number; width: number; height: number },
): boolean {
  return a.x < b.x + b.width && a.x + a.width > b.x && a.y < b.y + b.height && a.y + a.height > b.y;
}

describe("anchoredSelectionChipsPosition — 선택 영역을 가리지 않는다", () => {
  it("가운데 영역은 바로 아래에 붙고 겹치지 않는다", () => {
    const selectionRect = { x: 400, y: 300, width: 192, height: 160 };
    const pos = anchoredSelectionChipsPosition({ selectionRect, popupSize: popup, canvasSize: canvas });
    expect(pos.y).toBe(selectionRect.y + selectionRect.height + gap);
    expect(overlaps(popupRect(pos), selectionRect)).toBe(false);
    expect(pos.x).toBeGreaterThanOrEqual(padding);
    expect(pos.x + popup.width).toBeLessThanOrEqual(canvas.width - padding);
  });

  it("포인터가 영역 오른쪽 아래에 있어도 영역 위로 올리지 않는다", () => {
    const selectionRect = { x: 400, y: 300, width: 192, height: 160 };
    const pointer = {
      x: selectionRect.x + selectionRect.width - 4,
      y: selectionRect.y + selectionRect.height - 4,
    };
    const pos = anchoredSelectionChipsPosition({
      selectionRect,
      popupSize: popup,
      canvasSize: canvas,
      pointer,
    });
    expect(overlaps(popupRect(pos), selectionRect)).toBe(false);
    expect(pos.y).toBe(selectionRect.y + selectionRect.height + gap);
  });

  it("아래 자리가 없으면 위에 붙인다", () => {
    const selectionRect = { x: 400, y: 700, width: 192, height: 80 };
    const pos = anchoredSelectionChipsPosition({ selectionRect, popupSize: popup, canvasSize: canvas });
    expect(pos.y).toBe(selectionRect.y - popup.height - gap);
    expect(overlaps(popupRect(pos), selectionRect)).toBe(false);
  });

  it("위아래가 없으면 옆에 붙인다", () => {
    const selectionRect = { x: 80, y: 20, width: 200, height: 760 };
    const pos = anchoredSelectionChipsPosition({ selectionRect, popupSize: popup, canvasSize: canvas });
    expect(pos.x).toBe(selectionRect.x + selectionRect.width + gap);
    expect(overlaps(popupRect(pos), selectionRect)).toBe(false);
  });
});
