// test/structureObjectEdit.test.ts
// 「기물」 단위 편집 — 찍힌 배치(map.structurePlacements)를 통째로 옮기기·복제·앞뒤·타일로 풀기·삭제,
// 그리고 레이어 전환 「바닥 / 기물 / 이벤트」의 기물 칸 판정.
//
// 핵심 계약:
//  1. 옮기기는 기물이 칠한 칸만 되돌리고 새 자리에 다시 찍는다 — 둘레 바닥 작업은 지우지 않는다.
//  2. 앞/뒤는 겹친 기물이 있을 때만 순서를 바꾸고, 바꾼 순서대로 그림이 다시 쌓인다.
//  3. 타일로 풀기는 기록만 떼고 그림은 남긴다. 삭제는 찍기 전 타일로 되돌린다.
//  4. 바닥 레이어는 기물 모드가 아니다 — 바닥 칠하기는 그대로다.

import { beforeEach, describe, expect, it } from "vitest";
import { editorState } from "@/editor/editorState";
import { resetMapEditHistory, undoMapEdit } from "@/editor/mapEditHistory";
import { editSurfaceOf, editSurfacePatch, isObjectEditMode, objectModePointerIntent, objectPlacementArmed } from "@/editor/objectEditMode";
import { paintTargetLayer, paintTilesBulk } from "@/editor/tileActions";
import { structureKitUnitCells } from "@/editor/harnessSuggestion/structureKitModel";
import {
  deleteStructureObject,
  duplicateStructureObject,
  moveStructureObject,
  reorderStructureObject,
  unpackStructureObject,
} from "@/editor/structureObjectActions";
import { createBlankProject } from "@/project/defaults";
import {
  blockedCellsInRect,
  duplicateStructureOrigin,
  firstOrderDifference,
  movedStructureRect,
  orderStructurePlacements,
  restoreStructureCells,
  structureRectsOverlap,
  structureReorderPlan,
} from "@/project/structureObjectEdit";
import {
  captureStructureTiles,
  makeStructurePlacement,
  pushStructurePlacement,
  structurePlacementsOf,
} from "@/project/structurePlacements";
import { store } from "@/project/store";
import type { GameMap, MapId, SectionStructureKitDef, StructurePlacement } from "@/project/types";

/** 2×2 기물: 위 줄은 upper(수관), 아래 줄 가운데는 lower(밑동 바닥). 왼쪽 아래 칸은 비어 있다. */
const TREE_KIT: SectionStructureKitDef = {
  id: "kit_tree_test",
  kind: "section",
  name: "시험 나무",
  width: 2,
  height: 2,
  rows: [
    { tiles: [-1, -1], upperTiles: [401, 402] },
    { tiles: [-1, 49], upperTiles: [-1, -1] },
  ],
  learnedFrom: "user-paint",
};

function seed(): MapId {
  store.replace(createBlankProject());
  resetMapEditHistory();
  const mapId = store.getCurrent().startMapId;
  const tilesetId = store.getCurrent().maps[mapId]!.tilesetId;
  store.update((project) => {
    project.tilesets[tilesetId]!.structureKits = [structuredClone(TREE_KIT)];
  });
  editorState.set({ currentMapId: mapId });
  return mapId;
}

function map(mapId: MapId): GameMap {
  return store.getCurrent().maps[mapId]!;
}

function tile(mapId: MapId, layer: "lower" | "upper", x: number, y: number): number {
  const m = map(mapId);
  const index = y * m.width + x;
  return (layer === "lower" ? m.lowerTiles[index] : m.upperTiles[index])!;
}

/** 킷 칸 (dx, dy) 이 칠하기 경로에서 실제로 가는 층과 타일. 칩셋 홈 레이어 판정을 그대로 따른다. */
function kitCell(mapId: MapId, dx: number, dy: number): { layer: "lower" | "upper"; tile: number } {
  const tileset = store.getCurrent().tilesets[map(mapId).tilesetId];
  const cell = structureKitUnitCells(TREE_KIT).find((entry) => entry.dx === dx && entry.dy === dy)!;
  return { layer: paintTargetLayer(tileset, cell.layer as "lower" | "upper", cell.tile) as "lower" | "upper", tile: cell.tile };
}

function at(mapId: MapId, cell: { layer: "lower" | "upper" }, x: number, y: number): number {
  return tile(mapId, cell.layer, x, y);
}

/** 사람 스탬프와 같은 순서: 찍기 전을 뜨고 → 페인트 경로로 찍고 → 찍은 뒤 맵으로 기록. */
function stamp(mapId: MapId, x: number, y: number): StructurePlacement {
  const rect = { x, y, w: TREE_KIT.width, h: TREE_KIT.height };
  const before = captureStructureTiles(map(mapId), rect);
  paintTilesBulk(
    mapId,
    structureKitUnitCells(TREE_KIT).map((cell) => ({ layer: cell.layer, x: x + cell.dx, y: y + cell.dy, tile: cell.tile })),
    { autoConnect: false, clusterExpand: false },
  );
  const placement = makeStructurePlacement(map(mapId), { kitId: TREE_KIT.id, rect, before });
  store.updateMap(mapId, (draft) => pushStructurePlacement(draft, placement));
  return placement;
}

function placement(partial: Partial<StructurePlacement> & { id: string }): StructurePlacement {
  return {
    kitId: "k",
    x: 0,
    y: 0,
    w: 2,
    h: 2,
    before: { lower: [0, 0, 0, 0], upper: [-1, -1, -1, -1] },
    afterHash: "",
    ...partial,
  };
}

beforeEach(() => {
  editorState.set({ layer: "lower", upperEditUnit: "object", tool: "paint", activePaletteStamp: null, activeInteractivePropId: null, selectedStructureId: null });
});

describe("레이어 전환의 기물 칸 판정", () => {
  it("기물 칸(upper)의 기본은 기물 단위이고, 바닥·이벤트는 기물 모드가 아니다", () => {
    expect(isObjectEditMode({ layer: "upper", upperEditUnit: "object", tool: "paint" })).toBe(true);
    expect(isObjectEditMode({ layer: "lower", upperEditUnit: "object", tool: "paint" })).toBe(false);
    expect(isObjectEditMode({ layer: "event", upperEditUnit: "object", tool: "event" })).toBe(false);
  });

  it("「타일 · 고급」(tile)과 지형 붓은 기물 단위를 끈다", () => {
    expect(isObjectEditMode({ layer: "upper", upperEditUnit: "tile", tool: "paint" })).toBe(false);
    expect(isObjectEditMode({ layer: "upper", upperEditUnit: "object", tool: "relief" })).toBe(false);
    // 스포이트는 기물 모드에서도 칸을 집는다 — 고르기로 가로채지 않는다.
    expect(isObjectEditMode({ layer: "upper", upperEditUnit: "object", tool: "eyedropper" })).toBe(false);
  });

  it("놓을 기물을 골라 두면 클릭은 놓기, 아니면 고르기다", () => {
    const base = { layer: "upper" as const, upperEditUnit: "object" as const, tool: "paint" as const, activeInteractivePropId: null };
    expect(objectModePointerIntent({ ...base, activePaletteStamp: null })).toBe("select");
    const stampState = { ...base, activePaletteStamp: { cells: [], width: 1, height: 1 } as never };
    expect(objectPlacementArmed(stampState)).toBe(true);
    expect(objectModePointerIntent(stampState)).toBe("place");
    expect(objectModePointerIntent({ ...base, layer: "lower", activePaletteStamp: null })).toBe("none");
  });

  it("전환 줄 「바닥 | 상위 | 기물 | 이벤트」 — 상위는 칸 단위, 기물은 같은 upper 층의 기물 단위", () => {
    expect(editSurfaceOf({ layer: "upper", upperEditUnit: "tile" })).toBe("upper");
    expect(editSurfaceOf({ layer: "upper", upperEditUnit: "object" })).toBe("objects");
    expect(editSurfaceOf({ layer: "lower", upperEditUnit: "object" })).toBe("lower");
    expect(editSurfacePatch("objects")).toMatchObject({ layer: "upper", upperEditUnit: "object" });
    expect(editSurfacePatch("upper")).toMatchObject({ layer: "upper", upperEditUnit: "tile", selectedStructureId: null });
    expect(isObjectEditMode({ ...editSurfacePatch("upper"), tool: "paint" } as never)).toBe(false);
  });

  it("바닥 레이어에서는 기물 단위 판정이 끼어들지 않는다", () => {
    editorState.set({ layer: "lower" });
    expect(objectModePointerIntent(editorState.get())).toBe("none");
  });
});

describe("순수 계산", () => {
  it("겹침·이동 사각형·막힌 칸", () => {
    expect(structureRectsOverlap({ x: 0, y: 0, w: 2, h: 2 }, { x: 1, y: 1, w: 2, h: 2 })).toBe(true);
    expect(structureRectsOverlap({ x: 0, y: 0, w: 2, h: 2 }, { x: 2, y: 0, w: 2, h: 2 })).toBe(false);
    expect(movedStructureRect({ width: 5, height: 5 }, { x: 1, y: 1, w: 2, h: 2 }, 2, 2)).toEqual({ x: 3, y: 3, w: 2, h: 2 });
    expect(movedStructureRect({ width: 5, height: 5 }, { x: 1, y: 1, w: 2, h: 2 }, 3, 0)).toBeNull();
    expect(blockedCellsInRect({ x: 1, y: 1, w: 2, h: 2 }, (x, y) => x === 2 && y === 2)).toEqual([{ x: 2, y: 2 }]);
  });

  it("앞/뒤 계획은 겹친 기물이 있을 때만 순서를 바꾼다", () => {
    const a = placement({ id: "a", x: 0, y: 0 });
    const b = placement({ id: "b", x: 1, y: 1 });
    const c = placement({ id: "c", x: 8, y: 8 });
    expect(structureReorderPlan([a, b, c], "a", "front")).toEqual(["b", "c", "a"]);
    expect(structureReorderPlan([a, b, c], "b", "front")).toBeNull();
    expect(structureReorderPlan([a, b, c], "b", "back")).toEqual(["b", "a", "c"]);
    expect(structureReorderPlan([a, b, c], "c", "back")).toBeNull();
    expect(firstOrderDifference(["a", "b", "c"], ["b", "a", "c"])).toBe(0);
    expect(orderStructurePlacements([a, b, c], ["c", "a"]).map((p) => p.id)).toEqual(["c", "a", "b"]);
  });

  it("복제 자리: 오른쪽 → 아래 순서로 빈 곳", () => {
    const m = { width: 6, height: 6, structurePlacements: [placement({ id: "a", x: 0, y: 0 }), placement({ id: "b", x: 2, y: 0 })] } as unknown as GameMap;
    expect(duplicateStructureOrigin(m, m.structurePlacements![0]!)).toEqual({ x: 0, y: 2 });
  });

  it("칠한 칸만 되돌리고 나머지 칸은 건드리지 않는다", () => {
    const m = { width: 3, height: 3, lowerTiles: Array(9).fill(7), upperTiles: Array(9).fill(9) } as unknown as GameMap;
    const p = placement({ id: "p", x: 0, y: 0, before: { lower: [1, 2, 3, 4], upper: [-1, -1, -1, -1] } });
    restoreStructureCells(m, p, [{ dx: 1, dy: 0, layer: "upper" }]);
    expect(m.upperTiles[1]).toBe(-1);
    expect(m.lowerTiles[1]).toBe(7);
    expect(m.upperTiles[0]).toBe(9);
  });
});

describe("기물 동작(스토어)", () => {
  it("옮기기: 원래 자리는 비고 새 자리에 같은 기물이 서며, 기록 id 는 그대로다", () => {
    const mapId = seed();
    const placed = stamp(mapId, 1, 1);
    const left = kitCell(mapId, 0, 0);
    const right = kitCell(mapId, 1, 0);
    expect(at(mapId, left, 1, 1)).toBe(left.tile);
    const result = moveStructureObject(mapId, placed.id, 3, 2);
    expect(result.ok).toBe(true);
    expect(at(mapId, left, 1, 1)).toBe(left.layer === "lower" ? placed.before.lower[0] : placed.before.upper[0]);
    expect(at(mapId, left, 4, 3)).toBe(left.tile);
    expect(at(mapId, right, 5, 3)).toBe(right.tile);
    const after = structurePlacementsOf(map(mapId));
    expect(after).toHaveLength(1);
    expect(after[0]).toMatchObject({ id: placed.id, x: 4, y: 3 });
  });

  it("옮겨도 기물 둘레에 나중에 칠한 바닥은 지워지지 않는다", () => {
    const mapId = seed();
    const placed = stamp(mapId, 1, 1);
    // 기물 사각형 안이지만 기물이 칠하지 않은 칸(왼쪽 아래)에 바닥을 새로 칠한다.
    paintTilesBulk(mapId, [{ layer: "lower", x: 1, y: 2, tile: 77 }], { autoConnect: false, clusterExpand: false });
    expect(moveStructureObject(mapId, placed.id, 4, 0).ok).toBe(true);
    expect(tile(mapId, "lower", 1, 2)).toBe(77);
  });

  it("맵 밖으로는 옮기지 않는다", () => {
    const mapId = seed();
    const placed = stamp(mapId, 0, 0);
    const result = moveStructureObject(mapId, placed.id, -1, 0);
    expect(result.ok).toBe(false);
    expect(structurePlacementsOf(map(mapId))[0]).toMatchObject({ x: 0, y: 0 });
  });

  it("옮기기는 되돌리기 한 번에 원래대로 돌아간다", () => {
    const mapId = seed();
    const placed = stamp(mapId, 1, 1);
    moveStructureObject(mapId, placed.id, 3, 0);
    undoMapEdit();
    expect(structurePlacementsOf(map(mapId))[0]).toMatchObject({ x: 1, y: 1 });
    const left = kitCell(mapId, 0, 0);
    expect(at(mapId, left, 1, 1)).toBe(left.tile);
  });

  it("복제: 바로 옆 빈 자리에 새 기록이 하나 더 생긴다", () => {
    const mapId = seed();
    const placed = stamp(mapId, 1, 1);
    const result = duplicateStructureObject(mapId, placed.id);
    expect(result.ok).toBe(true);
    const all = structurePlacementsOf(map(mapId));
    expect(all).toHaveLength(2);
    expect(all[1]).toMatchObject({ kitId: TREE_KIT.id, x: 3, y: 1 });
    expect(result.ok && result.placementId).toBe(all[1]!.id);
    const left = kitCell(mapId, 0, 0);
    expect(at(mapId, left, 3, 1)).toBe(left.tile);
  });

  it("앞으로: 겹친 기물 위로 올라오고 배열 끝이 된다", () => {
    const mapId = seed();
    const first = stamp(mapId, 1, 1);
    const second = stamp(mapId, 2, 1);
    const left = kitCell(mapId, 0, 0);
    const right = kitCell(mapId, 1, 0);
    // (2,1) 칸은 둘째 기물의 왼쪽 칸이 덮었다.
    expect(at(mapId, left, 2, 1)).toBe(left.tile);
    const result = reorderStructureObject(mapId, first.id, "front");
    expect(result.ok).toBe(true);
    expect(structurePlacementsOf(map(mapId)).map((p) => p.id)).toEqual([second.id, first.id]);
    // 첫째가 위로 올라와 (2,1) 은 첫째의 오른쪽 칸이다.
    expect(at(mapId, right, 2, 1)).toBe(right.tile);
    expect(reorderStructureObject(mapId, first.id, "front").ok).toBe(false);
  });

  it("타일로 풀기: 기록만 사라지고 그림은 남는다", () => {
    const mapId = seed();
    const placed = stamp(mapId, 1, 1);
    expect(unpackStructureObject(mapId, placed.id).ok).toBe(true);
    expect(structurePlacementsOf(map(mapId))).toHaveLength(0);
    const left = kitCell(mapId, 0, 0);
    expect(at(mapId, left, 1, 1)).toBe(left.tile);
  });

  it("삭제: 찍기 전 타일로 되돌아간다", () => {
    const mapId = seed();
    const placed = stamp(mapId, 1, 1);
    expect(deleteStructureObject(mapId, placed.id).ok).toBe(true);
    expect(structurePlacementsOf(map(mapId))).toHaveLength(0);
    expect(tile(mapId, "upper", 1, 1)).toBe(placed.before.upper[0]);
    expect(tile(mapId, "lower", 2, 2)).toBe(placed.before.lower[3]);
  });

  it("원본 정의가 없는 기물은 옮기기·복제를 막고 이유를 알린다", () => {
    const mapId = seed();
    const placed = stamp(mapId, 1, 1);
    store.update((project) => {
      project.tilesets[map(mapId).tilesetId]!.structureKits = [];
    });
    const moved = moveStructureObject(mapId, placed.id, 1, 0);
    expect(moved.ok).toBe(false);
    expect(!moved.ok && moved.message).toContain("원본 기물 정의");
    expect(duplicateStructureObject(mapId, placed.id).ok).toBe(false);
  });
});
