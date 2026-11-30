/** @vitest-environment happy-dom */
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { editorState } from "@/editor/editorState";
import { publishEditorCameraViewport } from "@/editor/editorCameraViewport";
import {
  CANVAS_PORTAL_BADGES_SHOWN_KEY,
  isCanvasPortalBadgesShown,
  mountCanvasPortalBadges,
  setCanvasPortalBadgesShown,
  toggleCanvasPortalBadges,
} from "@/editor/panels/canvasPortalBadges";
import { listEditorCommands } from "@/editor/commandRegistry";
import { createBlankProject } from "@/project/defaults";
import { store } from "@/project/store";
import type { GameMap, MapId } from "@/project/types";

function seedTwoMaps(): { readonly mapId: MapId; readonly destId: MapId } {
  const project = createBlankProject();
  const mapId = project.startMapId;
  const destId = "map-house" as MapId;
  const startMap = project.maps[mapId]!;
  const destMap: GameMap = {
    ...structuredClone(startMap),
    id: destId,
    name: "버들마을 민가",
    events: [],
  };
  startMap.width = 20;
  startMap.height = 15;
  startMap.events = [
    {
      id: "ev-door",
      name: "민가 문",
      x: 5,
      y: 4,
      commands: [{ kind: "transfer", mapId: destId, x: 3, y: 8 }],
    } as unknown as GameMap["events"][number],
  ];
  project.maps[destId] = destMap;
  store.replace(project);
  editorState.set({ currentMapId: mapId, layer: "event", tool: "event", showPortalBadges: true });
  return { mapId, destId };
}

function mockRect(el: HTMLElement, rect: { left: number; top: number; width: number; height: number }): void {
  el.getBoundingClientRect = () => ({
    x: rect.left,
    y: rect.top,
    left: rect.left,
    top: rect.top,
    right: rect.left + rect.width,
    bottom: rect.top + rect.height,
    width: rect.width,
    height: rect.height,
    toJSON: () => ({}),
  });
}

describe("canvasPortalBadges — frame-locked positioning & visibility toggle", () => {
  let canvasArea: HTMLElement;
  let phaserHost: HTMLElement;
  let dispose: (() => void) | null = null;

  beforeEach(() => {
    localStorage.removeItem(CANVAS_PORTAL_BADGES_SHOWN_KEY);
    canvasArea = document.createElement("div");
    phaserHost = document.createElement("div");
    mockRect(canvasArea, { left: 100, top: 50, width: 800, height: 600 });
    mockRect(phaserHost, { left: 100, top: 50, width: 800, height: 600 });
    canvasArea.append(phaserHost);
    document.body.append(canvasArea);
  });

  afterEach(() => {
    dispose?.();
    dispose = null;
    canvasArea.remove();
    localStorage.removeItem(CANVAS_PORTAL_BADGES_SHOWN_KEY);
    editorState.set({ showPortalBadges: true });
  });

  it("updates badge transform synchronously on camera pan without recreating DOM nodes", () => {
    const { mapId } = seedTwoMaps();
    publishEditorCameraViewport({
      mapId,
      mapWidthPx: 320,
      mapHeightPx: 240,
      viewX: 0,
      viewY: 0,
      viewWidthPx: 400,
      viewHeightPx: 300,
      zoom: 2,
      worldViewX: 0,
      worldViewY: 0,
      canvasX: 100,
      canvasY: 50,
    });

    dispose = mountCanvasPortalBadges(canvasArea, phaserHost);
    const badge = canvasArea.querySelector<HTMLButtonElement>('[data-testid="canvas-portal-badge-ev-door"]');
    expect(badge).not.toBeNull();
    // eventX=5, tileW=16 -> worldCenterX=88, zoom=2 -> sx=176; eventY=4, worldTopY=64 -> sy=128-6=122
    expect(badge?.style.transform).toBe("translate3d(176px, 122px, 0) translate(-50%, -100%)");
    expect(badge?.hidden).toBe(false);

    // Sub-world-pixel pan (0.25 world px = 0.5 screen px at zoom 2) updates synchronously in same tick
    publishEditorCameraViewport({
      mapId,
      mapWidthPx: 320,
      mapHeightPx: 240,
      viewX: 0.25,
      viewY: 1.5,
      viewWidthPx: 400,
      viewHeightPx: 300,
      zoom: 2,
      worldViewX: 0.25,
      worldViewY: 1.5,
      canvasX: 100,
      canvasY: 50,
    });

    const badgeAfter = canvasArea.querySelector<HTMLButtonElement>('[data-testid="canvas-portal-badge-ev-door"]');
    expect(badgeAfter).toBe(badge);
    expect(badgeAfter?.style.transform).toBe("translate3d(175.5px, 119px, 0) translate(-50%, -100%)");
  });

  it("keeps badges visible near canvas edges instead of popping out early, and hides far offscreen badges", () => {
    const { mapId } = seedTwoMaps();
    publishEditorCameraViewport({
      mapId,
      mapWidthPx: 320,
      mapHeightPx: 240,
      viewX: 80,
      viewY: 54,
      viewWidthPx: 400,
      viewHeightPx: 300,
      zoom: 2,
      worldViewX: 80,
      worldViewY: 54,
      canvasX: 100,
      canvasY: 50,
    });

    dispose = mountCanvasPortalBadges(canvasArea, phaserHost);
    const badge = canvasArea.querySelector<HTMLButtonElement>('[data-testid="canvas-portal-badge-ev-door"]')!;
    // sx = (88 - 80) * 2 = 16px, sy = (64 - 54) * 2 - 6 = 14px — previously culled at <40/<52!
    expect(badge.hidden).toBe(false);

    publishEditorCameraViewport({
      mapId,
      mapWidthPx: 320,
      mapHeightPx: 240,
      viewX: 300,
      viewY: 54,
      viewWidthPx: 400,
      viewHeightPx: 300,
      zoom: 2,
      worldViewX: 300,
      worldViewY: 54,
      canvasX: 100,
      canvasY: 50,
    });
    expect(badge.hidden).toBe(true);
  });

  it("toggles portal badge visibility, persists to localStorage, and exposes the command palette action", () => {
    const { mapId } = seedTwoMaps();
    publishEditorCameraViewport({
      mapId,
      mapWidthPx: 320,
      mapHeightPx: 240,
      viewX: 0,
      viewY: 0,
      viewWidthPx: 400,
      viewHeightPx: 300,
      zoom: 2,
      worldViewX: 0,
      worldViewY: 0,
      canvasX: 100,
      canvasY: 50,
    });

    dispose = mountCanvasPortalBadges(canvasArea, phaserHost);
    const overlay = canvasArea.querySelector<HTMLElement>('[data-testid="canvas-portal-overlay"]')!;
    expect(isCanvasPortalBadgesShown()).toBe(true);
    expect(overlay.hidden).toBe(false);
    expect(overlay.querySelector('[data-testid="canvas-portal-badge-ev-door"]')).not.toBeNull();

    toggleCanvasPortalBadges();
    expect(isCanvasPortalBadgesShown()).toBe(false);
    expect(localStorage.getItem(CANVAS_PORTAL_BADGES_SHOWN_KEY)).toBe("0");
    expect(overlay.hidden).toBe(true);
    expect(overlay.querySelector('[data-testid="canvas-portal-badge-ev-door"]')).toBeNull();

    const cmd = listEditorCommands().find((entry) => entry.id === "canvas-portal-badges-toggle");
    expect(cmd).toBeDefined();
    cmd!.run();
    expect(isCanvasPortalBadgesShown()).toBe(true);
    expect(localStorage.getItem(CANVAS_PORTAL_BADGES_SHOWN_KEY)).toBe("1");
    expect(overlay.hidden).toBe(false);
    expect(overlay.querySelector('[data-testid="canvas-portal-badge-ev-door"]')).not.toBeNull();

    // Respects stored hidden preference on fresh mount
    setCanvasPortalBadgesShown(false);
    dispose();
    editorState.set({ showPortalBadges: true });
    dispose = mountCanvasPortalBadges(canvasArea, phaserHost);
    expect(isCanvasPortalBadgesShown()).toBe(false);
    expect(canvasArea.querySelector<HTMLElement>('[data-testid="canvas-portal-overlay"]')?.hidden).toBe(true);
  });
});
