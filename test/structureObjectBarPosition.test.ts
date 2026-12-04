import { describe, expect, it } from "vitest";
import { maskedCellsOf, polygonOuterCorners, structureBarPosition, structureCompositionText, structureShortName } from "@/editor/structureObjectOverlay";
import type { StructurePlacement } from "@/project/types";

type Rect = { left: number; top: number; width: number; height: number };
const overlap = (a: Rect, b: Rect): number => {
  const w = Math.min(a.left + a.width, b.left + b.width) - Math.max(a.left, b.left);
  const h = Math.min(a.top + a.height, b.top + b.height) - Math.max(a.top, b.top);
  return w > 0 && h > 0 ? w * h : 0;
};

describe("structureBarPosition", () => {
  const canvas = { left: 0, top: 0, width: 1000, height: 700 };
  const bar = { width: 220, height: 34 };

  it("sits above the centre when nothing is in the way", () => {
    const anchor = { left: 400, top: 300, width: 100, height: 60 };
    expect(structureBarPosition(bar, anchor, canvas, [])).toEqual({ left: 340, top: 258 });
  });

  it("slides sideways instead of covering a neighbouring object above", () => {
    const anchor = { left: 400, top: 300, width: 100, height: 60 };
    const tree = { left: 200, top: 120, width: 220, height: 200 };
    const pos = structureBarPosition(bar, anchor, canvas, [tree]);
    const rect = { ...pos, ...bar };
    expect(overlap(rect, tree)).toBe(0);
    expect(overlap(rect, anchor)).toBe(0);
  });

  it("falls back to the least overlap when every spot is covered", () => {
    const anchor = { left: 400, top: 300, width: 100, height: 60 };
    const everywhere = { left: 0, top: 0, width: 1000, height: 700 };
    const pos = structureBarPosition(bar, anchor, canvas, [everywhere]);
    expect(overlap({ ...pos, ...bar }, anchor)).toBe(0);
  });

  it("never covers a floating HUD pill (zoom bar) when anchor is near bottom-right", () => {
    const anchor = { left: 760, top: 480, width: 280, height: 240 };
    const zoomPill = { left: 820, top: 648, width: 170, height: 46 };
    const aiBar = { left: 260, top: 648, width: 480, height: 46 };
    const pos = structureBarPosition(bar, anchor, canvas, [], [zoomPill, aiBar]);
    const rect = { ...pos, ...bar };
    expect(overlap(rect, zoomPill)).toBe(0);
    expect(overlap(rect, aiBar)).toBe(0);
  });
});

describe("maskedCellsOf & polygonOuterCorners", () => {
  it("extracts exact L-shaped masked cells and 5 outer corners (no corner in empty courtyard)", () => {
    // 2x2 L-shape: (0,0), (1,0), (0,1) filled; (1,1) empty
    const placement: StructurePlacement = {
      id: "sp_l",
      kitId: "assembled:l-mansion",
      x: 10,
      y: 20,
      w: 2,
      h: 2,
      before: { lower: [0, 0, 0, 0], upper: [-1, -1, -1, -1] },
      tiles: { lower: [1, 2, 3, -1], upper: [-1, -1, -1, -1], mask: [1, 1, 1, 0] },
    };
    const cells = maskedCellsOf(placement);
    expect(cells).toEqual([
      { x: 10, y: 20 },
      { x: 11, y: 20 },
      { x: 10, y: 21 },
    ]);
    const corners = polygonOuterCorners(cells!);
    expect(corners).toHaveLength(5);
    // Empty courtyard corner (12, 22) must NOT be in outer corners
    expect(corners).not.toContainEqual({ vx: 12, vy: 22 });
  });
});

describe("structureCompositionText", () => {
  it("names only the layers the object uses", () => {
    expect(structureCompositionText(6, 14)).toBe("바닥 6칸 · 상위 14칸");
    expect(structureCompositionText(0, 32)).toBe("상위 32칸");
  });
});

describe("structureShortName", () => {
  it("drops a trailing parenthetical description", () => {
    expect(structureShortName("정원 정문 (돌기둥·열린 쇠문)")).toBe("정원 정문");
    expect(structureShortName("큰 참나무")).toBe("큰 참나무");
    expect(structureShortName("(무명)")).toBe("(무명)");
  });
});
