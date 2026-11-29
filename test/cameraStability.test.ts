import { describe, expect, it } from "vitest";
import { screenStableScrollDelta } from "@/editor/cameraStability";

/** Phaser zoom orbits the camera center: screen x of a world point. */
function screenX(left: number, width: number, scroll: number, world: number, zoom: number): number {
  return left + (world - scroll) * zoom - (width / 2) * (zoom - 1);
}

describe("screenStableScrollDelta", () => {
  it("keeps a world point on the same screen pixel when a side panel changes the canvas box at 200%", () => {
    const zoom = 2;
    const before = { x: 266, y: 116, width: 758, height: 652 };
    const after = { x: 12, y: 116, width: 1012, height: 652 };
    const delta = screenStableScrollDelta({
      previousX: before.x, previousY: before.y, previousWidth: before.width, previousHeight: before.height,
      nextX: after.x, nextY: after.y, nextWidth: after.width, nextHeight: after.height,
      zoom,
    });
    const world = 160;
    const scroll = -219;
    expect(screenX(after.x, after.width, scroll + delta.dx, world, zoom))
      .toBeCloseTo(screenX(before.x, before.width, scroll, world, zoom), 6);
    expect(delta.dy).toBe(0);
  });

  it("at 100% zoom only follows the canvas origin", () => {
    const delta = screenStableScrollDelta({
      previousX: 12, previousY: 116, previousWidth: 1012, previousHeight: 652,
      nextX: 266, nextY: 140, nextWidth: 758, nextHeight: 620,
      zoom: 1,
    });
    expect(delta).toEqual({ dx: 254, dy: 24 });
  });

  it("treats a bad zoom as 1", () => {
    expect(screenStableScrollDelta({
      previousX: 0, previousY: 0, previousWidth: 100, previousHeight: 80,
      nextX: 10, nextY: -4, nextWidth: 120, nextHeight: 80,
      zoom: 0,
    })).toEqual({ dx: 10, dy: -4 });
  });
});
