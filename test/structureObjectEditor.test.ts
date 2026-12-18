import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { editorState } from "@/editor/editorState";
import { resetMapEditHistory } from "@/editor/mapEditHistory";
import { openStructureObjectEditor } from "@/editor/panels/structureObjectEditorDialog";
import { structurePlacementMenuItems } from "@/editor/panels/structurePlacementContextMenu";
import { eventLayerContextMenuShownItems } from "@/editor/panels/eventLayerContextMenu";
import {
  computePresetPassageTargets,
  countTileUsageInOtherKits,
  inspectObjectCell,
  resolvePlacementEventAnchor,
  safeLayerOverrideTiles,
  setKitAllCellsLayer,
  setKitCellLayer,
  structurePlacementNeedsRestamp,
  toggleObjectPoint,
} from "@/editor/structureObjectEditorModel";
import { structureKitUnitCells } from "@/editor/harnessSuggestion/structureKitModel";
import { paintTilesBulk } from "@/editor/tileActions";
import { isCounterTile } from "@/project/counterTiles";
import { createBlankProject } from "@/project/defaults";
import { store } from "@/project/store";
import {
  captureStructureTiles,
  makeStructurePlacement,
  pushStructurePlacement,
} from "@/project/structurePlacements";
import { passageMarkForTile } from "@/project/tilesetPassage";
import type { MapId, SectionStructureKitDef, StructurePlacement } from "@/project/types";
import { FakeElement, installFakeDom } from "./fakeDom";

const BREAD_RACK: SectionStructureKitDef = {
  id: "kit_bread_rack",
  kind: "section",
  name: "빵집 진열 선반",
  width: 2,
  height: 2,
  rows: [
    { tiles: [-1, -1], upperTiles: [401, 402] },
    { tiles: [-1, -1], upperTiles: [411, 412] },
  ],
  learnedFrom: "db-authored",
};

const WOODEN_TABLE: SectionStructureKitDef = {
  id: "kit_wooden_table",
  kind: "section",
  name: "원목 테이블",
  width: 2,
  height: 2,
  rows: [
    { tiles: [-1, -1], upperTiles: [421, 422] },
    { tiles: [-1, -1], upperTiles: [431, 432] },
  ],
  learnedFrom: "db-authored",
};

let restoreDom: (() => void) | undefined;
let mapId: MapId;
let tilesetId: string;

function stampKit(kit: SectionStructureKitDef, x: number, y: number): StructurePlacement {
  const map = store.getCurrent().maps[mapId]!;
  const rect = { x, y, w: kit.width, h: kit.height };
  const before = captureStructureTiles(map, rect);
  paintTilesBulk(
    mapId,
    structureKitUnitCells(kit).map((cell) => ({ layer: cell.layer, x: x + cell.dx, y: y + cell.dy, tile: cell.tile })),
    { autoConnect: false, clusterExpand: false },
  );
  const stamped = store.getCurrent().maps[mapId]!;
  const placement = makeStructurePlacement(stamped, { kitId: kit.id, rect, before });
  store.updateMap(mapId, (draft) => pushStructurePlacement(draft, placement));
  return placement;
}

beforeEach(() => {
  restoreDom = installFakeDom();
  store.replace(createBlankProject());
  resetMapEditHistory();
  mapId = store.getCurrent().startMapId;
  tilesetId = store.getCurrent().maps[mapId]!.tilesetId;
  store.update((project) => {
    const ts = project.tilesets[tilesetId]!;
    ts.structureKits = [structuredClone(BREAD_RACK), structuredClone(WOODEN_TABLE)];
    if (ts.tileMeta) {
      for (const tid of [421, 422, 431, 432]) {
        ts.tileMeta[tid] = { ...(ts.tileMeta[tid] ?? {}), role: "furniture", label: "원목 테이블" };
      }
    }
  });
  editorState.set({
    currentMapId: mapId,
    layer: "lower",
    upperEditUnit: "tile",
    selectedStructureId: null,
  });
});

afterEach(() => {
  restoreDom?.();
  restoreDom = undefined;
});

describe("structureObjectEditorModel", () => {
  it("computes 3/4 furniture passage preset (top ★, bottom ✕) and toggles layers/points", () => {
    const preset = computePresetPassageTargets(BREAD_RACK, "top-star-bottom-blocked");
    expect(preset).toEqual([
      { tile: 401, mark: "star" },
      { tile: 402, mark: "star" },
      { tile: 411, mark: "x" },
      { tile: 412, mark: "x" },
    ]);

    const lowered = setKitCellLayer(BREAD_RACK, 0, 1, "lower");
    expect(lowered.rows[1]!.tiles[0]).toBe(411);
    expect(lowered.rows[1]!.upperTiles?.[0]).toBe(-1);

    const allLower = setKitAllCellsLayer(BREAD_RACK, "lower");
    expect(allLower.rows[0]!.tiles).toEqual([401, 402]);
    expect(allLower.rows[0]!.upperTiles).toBeUndefined();

    // 바닥·상위 두 층이 모두 있는 칸은 층 이동 시 한쪽 타일을 버리지 않고 보존한다.
    const twoLayerKit: SectionStructureKitDef = {
      ...structuredClone(BREAD_RACK),
      id: "kit_two_layer",
      rows: [
        { tiles: [10, -1], upperTiles: [20, 402] },
        { tiles: [-1, -1], upperTiles: [411, 412] },
      ],
    };
    const preservedCell = setKitCellLayer(twoLayerKit, 0, 0, "upper");
    expect(preservedCell.rows[0]!.tiles[0]).toBe(10);
    expect(preservedCell.rows[0]!.upperTiles?.[0]).toBe(20);
    const preservedAll = setKitAllCellsLayer(twoLayerKit, "lower");
    expect(preservedAll.rows[0]!.tiles[0]).toBe(10);
    expect(preservedAll.rows[0]!.upperTiles?.[0]).toBe(20);
    expect(preservedAll.rows[0]!.tiles[1]).toBe(402);

    // 같은 타일이 보존된 2층 칸의 반대 층에도 쓰이고 있으면 전역 레이어 오버라이드 대상에서 제외한다.
    const mixedSharedKit: SectionStructureKitDef = {
      ...structuredClone(BREAD_RACK),
      id: "kit_mixed_shared",
      rows: [
        { tiles: [10, -1], upperTiles: [20, 10] },
        { tiles: [-1, -1], upperTiles: [411, 412] },
      ],
    };
    const { safe, skippedOpposite } = safeLayerOverrideTiles(mixedSharedKit, [10, 411, 412], "upper");
    expect(safe).toEqual([411, 412]);
    expect(skippedOpposite).toEqual([10]);

    const withPoint = toggleObjectPoint(BREAD_RACK, 1, 1, "interact", "pt_1");
    expect(withPoint.parts).toEqual([{ id: "pt_1", kind: "interact", dx: 1, dy: 1, w: 1, h: 1 }]);
    const withoutPoint = toggleObjectPoint(withPoint, 1, 1, "interact", "pt_2");
    expect(withoutPoint.parts).toBeUndefined();
  });

  it("counts tiles shared with other kits and resolves placement event anchor", () => {
    store.update((project) => {
      project.tilesets[tilesetId]!.structureKits!.push({
        ...structuredClone(BREAD_RACK),
        id: "kit_other",
        name: "다른 선반",
      });
    });
    const tileset = store.getCurrent().tilesets[tilesetId]!;
    const usage = countTileUsageInOtherKits(tileset, BREAD_RACK.id);
    expect(inspectObjectCell(tileset, BREAD_RACK, 0, 0, usage).sharedWithOtherKits).toBe(1);

    const placement = stampKit(BREAD_RACK, 3, 3);
    const map = store.getCurrent().maps[mapId]!;
    expect(structurePlacementNeedsRestamp(map, placement, BREAD_RACK)).toBe(false);

    const anchorEmpty = resolvePlacementEventAnchor(map, placement, BREAD_RACK, { x: 4, y: 4 });
    expect(anchorEmpty.existingEvent).toBeUndefined();
    expect(anchorEmpty).toMatchObject({ x: 4, y: 4 });

    store.updateMap(mapId, (draft) => {
      draft.events.push({
        id: "ev_rack",
        x: 3,
        y: 4,
        trigger: { kind: "action" },
        commands: [],
      });
    });
    const anchorFound = resolvePlacementEventAnchor(store.getCurrent().maps[mapId]!, placement, BREAD_RACK, { x: 3, y: 3 });
    expect(anchorFound.existingEvent?.id).toBe("ev_rack");
  });
});

describe("structurePlacementContextMenu & eventLayerContextMenu integration", () => {
  it("exposes modern object controls, AI variant, event attach, and hides restamp until overpainted", () => {
    const placement = stampKit(BREAD_RACK, 4, 4);
    const items = structurePlacementMenuItems(
      { mapId, x: 4, y: 4, point: { x: 100, y: 100 }, onPickTile: () => {} },
      placement,
    );
    const ids = items.map((item) => item.id);
    expect(ids).toEqual([
      "structure-select",
      "structure-duplicate",
      "structure-unpack",
      "structure-edit-kit",
      "structure-event",
      "structure-erase",
      "structure-pick-tile",
    ]);
    expect(items.find((item) => item.id === "structure-edit-kit")?.label).toBe("기물 편집 — 빵집 진열 선반");

    // 덧칠되면 「원래 모습으로 복원」이 나타난다.
    store.updateMap(mapId, (draft) => {
      draft.upperTiles[4 * draft.width + 4] = 99;
    });
    const dirtyItems = structurePlacementMenuItems(
      { mapId, x: 4, y: 4, point: { x: 100, y: 100 }, onPickTile: () => {} },
      placement,
    );
    expect(dirtyItems.some((item) => item.id === "structure-restamp")).toBe(true);

    // 이벤트 레이어에서도 기물 위 우클릭 시 「기물 편집 — 빵집 진열 선반」을 함께 노출한다.
    const eventShown = eventLayerContextMenuShownItems({ mapId, x: 4, y: 4 });
    expect(eventShown.primary.some((item) => item.id === "edit-placed-object")).toBe(true);
  });
});

describe("structureObjectEditorDialog", () => {
  it("edits passage preset, counter, points, and supports session undo", () => {
    const placement = stampKit(BREAD_RACK, 2, 2);
    openStructureObjectEditor({
      tilesetId,
      kitId: BREAD_RACK.id,
      mapId,
      placementId: placement.id,
      clickedCell: { x: 2, y: 2 },
    });

    expect(document.querySelector("[data-testid='structure-object-editor']")).not.toBeNull();
    expect(document.querySelector("[data-testid='structure-object-editor-legacy']")).not.toBeNull();

    // 입체 가구 프리셋(위 ★ · 아래 ✕) 적용
    (document.querySelector("[data-testid='structure-object-editor-preset-furniture']") as unknown as FakeElement).click();
    const tileset = store.getCurrent().tilesets[tilesetId]!;
    expect(passageMarkForTile(tileset, 401)).toBe("star");
    expect(passageMarkForTile(tileset, 411)).toBe("x");

    // 층 · 카운터 탭 → 비-테이블 기물(빵집 진열 선반)은 너머 대화 토글이 비활성화되고 켜지지 않는다.
    (document.querySelector("[data-testid='structure-object-editor-tab-layer']") as unknown as FakeElement).click();
    (document.querySelector("[data-testid='structure-object-editor-cell-0-1']") as unknown as FakeElement).click();
    const rackCounterBox = document.querySelector("[data-testid='structure-object-editor-counter']") as unknown as FakeElement;
    expect(rackCounterBox.getAttribute("disabled")).toBe("");
    rackCounterBox.checked = true;
    rackCounterBox.dispatchEvent({ type: "change" });
    expect(isCounterTile(store.getCurrent().tilesets[tilesetId]!, 411)).toBe(false);

    // 기능 지점 탭 → 조사 지점 1클릭 토글
    (document.querySelector("[data-testid='structure-object-editor-tab-points']") as unknown as FakeElement).click();
    (document.querySelector("[data-testid='structure-object-editor-cell-1-1']") as unknown as FakeElement).click();
    const kit = store.getCurrent().tilesets[tilesetId]!.structureKits!.find((k) => k.id === BREAD_RACK.id)!;
    expect(kit.parts?.some((p) => p.kind === "interact" && p.dx === 1 && p.dy === 1)).toBe(true);

    // 되돌리기
    (document.querySelector("[data-testid='structure-object-editor-undo']") as unknown as FakeElement).click();
    const undoneKit = store.getCurrent().tilesets[tilesetId]!.structureKits!.find((k) => k.id === BREAD_RACK.id)!;
    expect(undoneKit.parts ?? []).toHaveLength(0);

    // 닫기
    (document.querySelector("[data-testid='structure-object-editor-close']") as unknown as FakeElement).click();
    expect(document.querySelector("[data-testid='structure-object-editor']")).toBeNull();

    // 테이블·탁자·책상 기물(원목 테이블)에서는 너머 대화 토글이 활성화되고 정상 반영된다.
    const tablePlacement = stampKit(WOODEN_TABLE, 5, 2);
    openStructureObjectEditor({
      tilesetId,
      kitId: WOODEN_TABLE.id,
      mapId,
      placementId: tablePlacement.id,
      clickedCell: { x: 5, y: 2 },
    });
    (document.querySelector("[data-testid='structure-object-editor-tab-layer']") as unknown as FakeElement).click();
    (document.querySelector("[data-testid='structure-object-editor-cell-0-1']") as unknown as FakeElement).click();
    const tableCounterBox = document.querySelector("[data-testid='structure-object-editor-counter']") as unknown as FakeElement;
    expect(tableCounterBox.getAttribute("disabled")).toBeNull();
    tableCounterBox.checked = true;
    tableCounterBox.dispatchEvent({ type: "change" });
    expect(isCounterTile(store.getCurrent().tilesets[tilesetId]!, 431)).toBe(true);
    (document.querySelector("[data-testid='structure-object-editor-close']") as unknown as FakeElement).click();
  });

  it("tracks map layer sync in undo history and restores pending sync button on undo", async () => {
    const placement = stampKit(BREAD_RACK, 2, 2);
    openStructureObjectEditor({
      tilesetId,
      kitId: BREAD_RACK.id,
      mapId,
      placementId: placement.id,
      clickedCell: { x: 2, y: 2 },
    });

    (document.querySelector("[data-testid='structure-object-editor-tab-layer']") as unknown as FakeElement).click();
    (document.querySelector("[data-testid='structure-object-editor-layer-all-lower']") as unknown as FakeElement).click();
    expect(document.querySelector("[data-testid='structure-object-editor-sync-map']")).not.toBeNull();

    // 맵 배치 반영 (pristine placement — 확인 창 없이 반영됨)
    (document.querySelector("[data-testid='structure-object-editor-sync-map']") as unknown as FakeElement).click();
    await new Promise((resolve) => setTimeout(resolve, 0));
    expect(document.querySelector("[data-testid='structure-object-editor-sync-map']")).toBeNull();

    // 되돌리기 1회: 맵 배치 반영을 되돌리며, 미반영 버튼이 다시 살아나고 되돌리기도 여전히 활성 상태
    const undoBtn = document.querySelector("[data-testid='structure-object-editor-undo']") as unknown as FakeElement;
    expect(undoBtn.getAttribute("disabled")).toBeNull();
    undoBtn.click();
    expect(document.querySelector("[data-testid='structure-object-editor-sync-map']")).not.toBeNull();
    const undoBtnAfterFirst = document.querySelector("[data-testid='structure-object-editor-undo']") as unknown as FakeElement;
    expect(undoBtnAfterFirst.getAttribute("disabled")).toBeNull();

    // 되돌리기 2회: 킷 층 변경까지 원복
    undoBtnAfterFirst.click();
    expect(document.querySelector("[data-testid='structure-object-editor-sync-map']")).toBeNull();
    (document.querySelector("[data-testid='structure-object-editor-close']") as unknown as FakeElement).click();
  });
});
