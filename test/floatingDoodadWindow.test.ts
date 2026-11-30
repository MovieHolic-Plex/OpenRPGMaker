// @vitest-environment jsdom
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { editorState, editorStateChangedOnlyPaintPick } from "@/editor/editorState";
import { mountFloatingDoodadWindow } from "@/editor/panels/floatingDoodadWindow";
import { createLeftPropsPane } from "@/editor/panels/leftPropsPane";
import { renderTilePalette } from "@/editor/panels/tilePalette";
import { resetSmartPaletteForTests } from "@/editor/panels/tilePaletteSmart";
import { TilePaintEngine } from "@/editor/TilePaintEngine";
import { createBlankProject } from "@/project/defaults";
import { store } from "@/project/store";
import type { MapId, SectionStructureKitDef, TilesetDef } from "@/project/types";

const TREE_2X2_KIT: SectionStructureKitDef = {
  id: "bd-tree-f4f319",
  kind: "section",
  name: "버들항 나무 2×2",
  width: 2,
  height: 2,
  tileSize: 16,
  rows: [
    { tiles: [-1, -1], upperTiles: [10, 11] },
    { tiles: [-1, -1], upperTiles: [12, 13] },
  ],
  ai: {
    description: "2×2 나무",
    tags: ["버들항", "tree"],
    role: "prop",
  },
};

function seedProjectWithTreeKit(): { mapId: MapId; tileset: TilesetDef } {
  const project = createBlankProject();
  const mapId = project.startMapId;
  const map = project.maps[mapId]!;
  map.width = 20;
  map.height = 15;
  map.tileSize = 16;
  map.lowerTiles = new Array(20 * 15).fill(0);
  map.upperTiles = new Array(20 * 15).fill(-1);
  map.events = [];

  const tileset: TilesetDef = {
    id: "beodeul_test_tileset",
    name: "버들항 테스트",
    kind: "custom",
    image: { type: "bundled", id: "beodeul_test_tileset" },
    tileSize: 16,
    tilesPerRow: 8,
    count: 32,
    priority: new Array<"lower" | "upper">(32).fill("lower"),
    terrain: new Array(32).fill(0),
    passability: Array.from({ length: 32 }, () => ({ up: true, down: true, left: true, right: true })),
    structureKits: [structuredClone(TREE_2X2_KIT)],
  };
  project.tilesets[tileset.id] = tileset;
  map.tilesetId = tileset.id;

  store.replace(project);
  editorState.set({
    currentMapId: mapId,
    tool: "paint",
    layer: "lower",
    paintShape: "pen",
    activePaletteStamp: null,
    activeInteractivePropId: null,
    reliefDoodad: null,
    reliefClusterEnabled: true,
    terrainBrush: "road",
  });
  return { mapId, tileset: store.getCurrent().tilesets[tileset.id]! };
}

function createPaintEngine(mapId: MapId, tileset: TilesetDef): TilePaintEngine {
  let isPainting = true;
  let lastPaintKey = "";
  return new TilePaintEngine({
    mapId: () => mapId,
    pointerToTile: (ptr) => {
      const point = ptr as unknown as { x: number; y: number };
      return { x: point.x, y: point.y };
    },
    updatePointerStatus: () => {},
    eventLayerClickCount: () => 1,
    pointerClickCount: () => 1,
    offerEventLayerSwitchAt: () => false,
    showEventLayerClickFeedback: () => {},
    openExistingEventAt: () => false,
    handleEventClick: () => {},
    tilesetForMap: () => tileset,
    setLastPointerTile: () => {},
    getPaintState: () => ({ isPainting, lastPaintKey }),
    setPaintState: (next) => {
      if (next.isPainting !== undefined) isPainting = next.isPainting;
      if (next.lastPaintKey !== undefined) lastPaintKey = next.lastPaintKey;
    },
  });
}

describe("floatingDoodadWindow — 2×2 tree single placement", () => {
  let host: HTMLElement;
  let dispose: (() => void) | null = null;

  beforeEach(() => {
    localStorage.clear();
    host = document.createElement("div");
    document.body.append(host);
  });

  afterEach(() => {
    dispose?.();
    dispose = null;
    host.remove();
  });

  it("does not expose relief cluster duplicates for tree/rock props and places exactly one 2×2 tree per click", () => {
    const { mapId, tileset } = seedProjectWithTreeKit();
    const mount = mountFloatingDoodadWindow(host);
    dispose = mount.dispose;
    mount.setOpen(true);

    // Tree props must not be duplicated into relief (which triggers cluster scattering).
    const reliefTreeBtn = host.querySelector(`[data-testid="floating-doodad-item-relief:tree:${TREE_2X2_KIT.id}"]`);
    expect(reliefTreeBtn).toBeNull();

    // Selecting the tree from the Object Palette activates a single 2×2 stamp, not relief cluster mode.
    const stampBtn = host.querySelector<HTMLButtonElement>(`[data-testid="floating-doodad-item-stamp:${TREE_2X2_KIT.id}"]`);
    expect(stampBtn).not.toBeNull();
    stampBtn!.click();

    const state = editorState.get();
    expect(state.tool).toBe("paint");
    expect(state.reliefDoodad).toBeNull();
    expect(state.activePaletteStamp).toMatchObject({
      kitId: TREE_2X2_KIT.id,
      width: 2,
      height: 2,
    });

    // Clicking once on the map stamps exactly 4 upper tiles (one 2×2 tree), never a multi-tree cluster.
    const engine = createPaintEngine(mapId, tileset);
    engine.applyAtPointer({ x: 8, y: 6 } as never);
    engine.endStroke();

    const mapAfter = store.getCurrent().maps[mapId]!;
    const paintedUpperCount = mapAfter.upperTiles.filter((tile) => tile >= 0).length;
    expect(paintedUpperCount).toBe(4);
    expect(mapAfter.upperTiles[6 * 20 + 8]).toBe(10);
    expect(mapAfter.upperTiles[6 * 20 + 9]).toBe(11);
    expect(mapAfter.upperTiles[7 * 20 + 8]).toBe(12);
    expect(mapAfter.upperTiles[7 * 20 + 9]).toBe(13);
    expect(mapAfter.doodadGroups).toBeUndefined();
  });

  it("resets terrainBrush and disables reliefClusterEnabled when selecting a relief ramp from the Object Palette", () => {
    seedProjectWithTreeKit();
    const mount = mountFloatingDoodadWindow(host);
    dispose = mount.dispose;
    mount.setOpen(true);

    const rampBtn = host.querySelector<HTMLButtonElement>('[data-testid="floating-doodad-item-relief:ramp:slope"]');
    expect(rampBtn).not.toBeNull();
    rampBtn!.click();

    expect(editorState.get()).toMatchObject({
      tool: "relief",
      terrainBrush: "height",
      reliefDoodad: "ramp:slope",
      reliefClusterEnabled: false,
    });
  });

  it("preserves scroll and DOM nodes when selecting props, placing interactive props, and loading more pages", () => {
    const { mapId, tileset } = seedProjectWithTreeKit();
    // Seed 50 kits so pagination (+ N개 더 보기) and scrolling are exercised.
    const extraKits: SectionStructureKitDef[] = Array.from({ length: 50 }, (_, idx) => ({
      ...structuredClone(TREE_2X2_KIT),
      id: `bd-prop-${idx}`,
      name: `테스트 기물 ${idx}`,
    }));
    store.update((draft) => {
      draft.tilesets[tileset.id]!.structureKits = extraKits;
    });

    const intervalSpy = vi.spyOn(window, "setInterval");
    const mount = mountFloatingDoodadWindow(host);
    dispose = mount.dispose;
    mount.setOpen(true);

    const body = host.querySelector<HTMLElement>('[data-testid="floating-doodad-body"]')!;
    const firstCard = host.querySelector<HTMLButtonElement>('[data-testid="floating-doodad-item-stamp:bd-prop-0"]')!;
    body.scrollTop = 240;

    // 1) Selecting a prop keeps the existing DOM node and scroll position intact.
    firstCard.click();
    expect(host.querySelector('[data-testid="floating-doodad-item-stamp:bd-prop-0"]')).toBe(firstCard);
    expect(body.scrollTop).toBe(240);

    // 2) Clicking "+ N개 더 보기" appends incrementally without replacing existing cards or resetting scrollTop.
    const moreBtn = host.querySelector<HTMLButtonElement>(".fdw-more-btn")!;
    expect(moreBtn).not.toBeNull();
    moreBtn.click();
    expect(host.querySelector('[data-testid="floating-doodad-item-stamp:bd-prop-0"]')).toBe(firstCard);
    expect(host.querySelector('[data-testid="floating-doodad-item-stamp:bd-prop-49"]')).not.toBeNull();
    expect(body.scrollTop).toBe(240);

    // 3) Switching to split view and clicking a row keeps the split list DOM & scrollTop intact.
    host.querySelector<HTMLButtonElement>('[data-testid="floating-doodad-view-toggle"]')!.click();
    const splitList = host.querySelector<HTMLElement>(".fdw-split-list")!;
    const splitRow = host.querySelector<HTMLButtonElement>('[data-testid="floating-doodad-item-stamp:bd-prop-10"]')!;
    splitList.scrollTop = 180;
    splitRow.click();
    expect(host.querySelector(".fdw-split-list")).toBe(splitList);
    expect(host.querySelector('[data-testid="floating-doodad-item-stamp:bd-prop-10"]')).toBe(splitRow);
    expect(splitList.scrollTop).toBe(180);

    // 4) Interactive tab grid cards must not spawn per-card setInterval animation timers,
    // and placing an interactive prop via store.update must not wipe the body or reset scrollTop.
    host.querySelector<HTMLButtonElement>('[data-testid="floating-doodad-view-toggle"]')!.click();
    intervalSpy.mockClear();
    host.querySelector<HTMLButtonElement>('[data-testid="floating-doodad-tab-interactive"]')!.click();
    expect(intervalSpy).not.toHaveBeenCalled();

    const firstInteractive = host.querySelector<HTMLButtonElement>('[data-testid^="floating-doodad-item-interactive:"]')!;
    expect(firstInteractive).not.toBeNull();
    body.scrollTop = 300;
    firstInteractive.click();
    const engine = createPaintEngine(mapId, store.getCurrent().tilesets[tileset.id]!);
    engine.applyAtPointer({ x: 5, y: 5 } as never);
    engine.endStroke();
    expect(host.querySelector<HTMLButtonElement>('[data-testid^="floating-doodad-item-interactive:"]')).toBe(firstInteractive);
    expect(body.scrollTop).toBe(300);
    intervalSpy.mockRestore();
  });

  it("keeps leftPropsPane cards and object palette scrollTop intact across prop clicks and pagination", () => {
    const { mapId, tileset } = seedProjectWithTreeKit();
    const extraKits: SectionStructureKitDef[] = Array.from({ length: 24 }, (_, idx) => ({
      ...structuredClone(TREE_2X2_KIT),
      id: `left-prop-${idx}`,
      name: `사이드 기물 ${idx}`,
    }));
    store.update((draft) => {
      draft.tilesets[tileset.id]!.structureKits = extraKits;
    });
    editorState.set({ currentMapId: mapId, layer: "upper", upperEditUnit: "object", tool: "paint" });

    const paletteHost = document.createElement("div");
    paletteHost.dataset.testid = "left-palette-root";
    host.append(paletteHost);
    renderTilePalette(paletteHost);

    const pane = paletteHost.querySelector<HTMLElement>('[data-testid="left-props-pane"]')!;
    expect(pane).not.toBeNull();
    const firstCard = pane.querySelector<HTMLButtonElement>('[data-prop-id="left-prop-0"]')!;
    expect(firstCard).not.toBeNull();
    pane.scrollTop = 210;

    // Clicking "다른 기물 더 보기" appends incrementally without replacing existing cards.
    const moreBtn = pane.querySelector<HTMLButtonElement>('[data-testid="left-props-more"]')!;
    moreBtn.click();
    expect(pane.querySelector<HTMLButtonElement>('[data-prop-id="left-prop-0"]')).toBe(firstCard);
    expect(pane.scrollTop).toBe(210);

    // Re-rendering object palette in place preserves pane attachment and scrollTop.
    renderTilePalette(paletteHost);
    expect(paletteHost.querySelector<HTMLElement>('[data-testid="left-props-pane"]')).toBe(pane);
    expect(pane.scrollTop).toBe(210);

    // Selecting an interactive prop counts as a paint-pick so AI context panels skip heavy rebuilds.
    const before = editorState.get();
    editorState.set({ activeInteractivePropId: "fantasy_chest_wood", activePaletteStamp: null });
    expect(editorStateChangedOnlyPaintPick(before, editorState.get())).toBe(true);

    // Standalone createLeftPropsPane also appends incrementally without replacing cards.
    const standalone = createLeftPropsPane();
    host.append(standalone.root);
    standalone.show();
    const standaloneFirst = standalone.root.querySelector<HTMLButtonElement>('[data-prop-id="left-prop-0"]')!;
    standalone.root.querySelector<HTMLButtonElement>('[data-testid="left-props-more"]')!.click();
    expect(standalone.root.querySelector<HTMLButtonElement>('[data-prop-id="left-prop-0"]')).toBe(standaloneFirst);
    standalone.dispose();
  });

  it("synchronizes tabIndex and recent tiles in place when clicking brush cards in palette-card-window", () => {
    resetSmartPaletteForTests();
    try {
      const { mapId, tileset } = seedProjectWithTreeKit();
      const kitA: SectionStructureKitDef = {
        ...structuredClone(TREE_2X2_KIT),
        id: "brush-kit-a",
        name: "나무 A",
        rows: [
          { tiles: [-1, -1], upperTiles: [10, 11] },
          { tiles: [-1, -1], upperTiles: [12, 13] },
        ],
      };
      const kitB: SectionStructureKitDef = {
        ...structuredClone(TREE_2X2_KIT),
        id: "brush-kit-b",
        name: "나무 B",
        rows: [
          { tiles: [-1, -1], upperTiles: [14, 15] },
          { tiles: [-1, -1], upperTiles: [16, 17] },
        ],
      };
      store.update((draft) => {
        draft.tilesets[tileset.id]!.structureKits = [kitA, kitB];
      });
      editorState.set({
        currentMapId: mapId,
        layer: "lower",
        tool: "paint",
        paintShape: "pen",
        activePaletteStamp: null,
        activeInteractivePropId: null,
      });

      const paletteHost = document.createElement("div");
      paletteHost.dataset.testid = "smart-palette-root";
      host.append(paletteHost);
      renderTilePalette(paletteHost);

      const cardWindow = paletteHost.querySelector<HTMLElement>(".palette-card-window")!;
      expect(cardWindow).not.toBeNull();
      const cards = Array.from(cardWindow.querySelectorAll<HTMLButtonElement>(".palette-brush-card"));
      expect(cards.length).toBeGreaterThanOrEqual(2);
      const [cardA, cardB] = cards as [HTMLButtonElement, HTMLButtonElement];
      expect(cardA.tabIndex).toBe(0);
      expect(cardB.tabIndex).toBe(-1);

      // Focus card A, then click card B: DOM stays mounted, the single roving tab stop moves to B,
      // and the recent-tiles row updates in place without rebuilding the palette.
      cardA.focus();
      cardB.click();
      expect(paletteHost.querySelector(".palette-card-window")).toBe(cardWindow);
      expect(cardB.getAttribute("aria-selected")).toBe("true");
      expect(cardB.tabIndex).toBe(0);
      expect(cardA.getAttribute("aria-selected")).toBe("false");
      expect(cardA.tabIndex).toBe(-1);
      expect(Array.from(cardWindow.querySelectorAll<HTMLElement>('[tabindex="0"]'))).toEqual([cardB]);
      const tileB = cardB.dataset.paletteTile;
      expect(paletteHost.querySelector(`[data-testid="palette-recent-${tileB}"]`)).not.toBeNull();
    } finally {
      resetSmartPaletteForTests();
    }
  });
});
