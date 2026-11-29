import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { createMapFromSpec, resizeMap } from "@/editor/actions";
import { addEvent } from "@/editor/eventActions";
import { HAND_INTERIOR_SPEC, handInteriorStructure } from "@/editor/handInterior/builder";
import { resetMapEditHistory } from "@/editor/mapEditHistory";
import { TILE } from "@/project/defaults/constants";
import { INTERIOR_TILESET_ID } from "@/project/mapCreateSpec";
import {
  extendedLowerTiles, edgeFillHints, reshapeBakedCeilingEdge, type EdgeFillHints,
} from "@/project/mapGroundFill";
import { store } from "@/project/store";
import type { TileAiMetadata } from "@/project/types";
import { installFakeDom } from "./fakeDom";
import { createSharedTilesetBlankProject as createBlankProject } from "./support/sharedBlankProject";

const S = HAND_INTERIOR_SPEC;

function specMeta(): TileAiMetadata[] {
  let max = S.void;
  const touch = (tile: number) => { if (tile > max) max = tile; };
  for (const row of Object.values(S.ceilings)) for (const tile of row) touch(tile);
  for (const wall of Object.values(S.walls)) for (const tile of wall.tiles) touch(tile);
  for (const floor of Object.values(S.floors)) for (const tile of floor.tiles) touch(tile);
  const meta: TileAiMetadata[] = Array.from({ length: max + 1 }, () => ({ label: "", description: "" }));
  meta[S.void] = { label: "공허(벽 속)", description: "", role: "wall", tags: ["천장", "벽"] };
  for (const [name, row] of Object.entries(S.ceilings)) {
    row.forEach((tile, bit) => {
      meta[tile] = { label: `천장(${name}) 이웃${String(bit).padStart(2, "0")}`, description: "", role: "wall", tags: ["천장"] };
    });
  }
  for (const wall of Object.values(S.walls)) {
    for (const tile of wall.tiles) {
      if (!meta[tile]?.label) meta[tile] = { label: "벽면", description: "", role: "wall", tags: ["벽"] };
    }
  }
  for (const floor of Object.values(S.floors)) {
    for (const tile of floor.tiles) meta[tile] = { label: "바닥", description: "", role: "floor", tags: ["바닥"] };
  }
  return meta;
}

const hints = (): EdgeFillHints => edgeFillHints({ tileMeta: specMeta() });

function growDown(lower: number[], width: number, height: number, add: number, fill: EdgeFillHints = hints()): number[] {
  return extendedLowerTiles({ lowerTiles: lower, width, height }, width, height + add, () => false, 0, 0, fill);
}

describe("맵을 넓힐 때 출입구", () => {
  it("힌트가 없으면 가장자리 칸을 그대로 잇고, 길·빈칸만 바탕으로 바꾼다", () => {
    const width = 4;
    const height = 3;
    const lower = new Array<number>(width * height).fill(3);
    lower[2 * width + 1] = 9;
    lower[2 * width + 2] = TILE.EMPTY;
    const copied = extendedLowerTiles({ lowerTiles: lower, width, height }, width, height + 1, (tile) => tile === 9);
    expect(copied.slice(height * width)).toEqual([3, 3, 3, 3]);
    const hinted = extendedLowerTiles(
      { lowerTiles: lower, width, height }, width, height + 1, (tile) => tile === 9, 0, 0,
      edgeFillHints({ tileMeta: [] as TileAiMetadata[] }),
    );
    expect(hinted.slice(height * width)).toEqual([3, 3, 3, 3]);
    const legacy = extendedLowerTiles({ lowerTiles: lower, width, height }, width, height + 1, () => false);
    expect(legacy[height * width + 1]).toBe(9);
  });

  it("잔디처럼 이어지는 바탕은 그대로 넓힌다", () => {
    const width = 5;
    const height = 4;
    const grass = 7;
    const meta: TileAiMetadata[] = [{ label: "", description: "" }, { label: "잔디", description: "", role: "terrain" }];
    const lower = new Array<number>(width * height).fill(grass);
    const next = extendedLowerTiles(
      { lowerTiles: lower, width, height }, width + 2, height, () => false, 0, 0,
      edgeFillHints({ tileMeta: meta }),
    );
    expect(next[0]).toBe(grass);
    expect(next[width]).toBe(grass);
    expect(next[width + 1]).toBe(grass);
  });

  it("두 칸 출입구와 옆 천장 테두리는 아래로 복사하지 않고 공허로 끝낸다", () => {
    const plan = [
      "####################",
      "##........##......##",
      "##........##......##",
      "##........##......##",
      "##........##......##",
      "##........##......##",
      "##........##......##",
      "##........##......##",
      "##........##......##",
      "######..############",
    ];
    const built = handInteriorStructure({ plan, floor: "boards", wall: "plaster", ceiling: "wood" });
    const { W, H, lower } = built;
    const door = lower.slice((H - 1) * W).filter((tile) => specMeta()[tile]?.role === "floor");
    expect(door.length).toBeGreaterThan(0);
    expect(door.length).toBeLessThanOrEqual(4);
    const grown = growDown(lower, W, H, 5);
    const fresh = grown.slice(H * W);
    expect(fresh.every((tile) => tile === S.void)).toBe(true);
    expect(grown.slice(0, H * W)).toEqual(lower);
    const map = { width: W, height: H + 5, lowerTiles: grown.slice() };
    const changed = reshapeBakedCeilingEdge(map, { tileMeta: specMeta() }, (_x, y) => y >= H);
    expect(changed).toBe(0);
    expect(map.lowerTiles.slice(0, H * W)).toEqual(lower);
  });

  it("변 전체를 차지하는 바닥은 출입구가 아니라 이어 붙인다", () => {
    const width = 8;
    const height = 3;
    const floor = S.floors.boards!.tiles[0]!;
    const lower = new Array<number>(width * height).fill(S.void);
    for (let y = 0; y < height; y += 1) for (let x = 0; x < width; x += 1) lower[y * width + x] = floor;
    const grown = growDown(lower, width, height, 2);
    expect(grown.slice(height * width)).toEqual(new Array<number>(width * 2).fill(floor));
  });

  it("방 껍데기의 한 칸 출입구는 맵을 키워도 그 칸에 남고 새 줄은 공허다", () => {
    const width = 14;
    const height = 8;
    const doorX = Math.floor(width / 2);
    const wall = "#".repeat(width);
    const plan = [
      wall,
      ...Array.from({ length: height - 2 }, () => `#${".".repeat(width - 2)}#`),
      `${"#".repeat(doorX)}.${"#".repeat(width - doorX - 1)}`,
    ];
    const { W, H, lower } = handInteriorStructure({ plan, floor: "boards", wall: "plaster", ceiling: "wood" });
    const door = lower[(H - 1) * W + doorX]!;
    expect(specMeta()[door]?.role).toBe("floor");
    const grown = growDown(lower, W, H, 4);
    expect(grown[(H - 1) * W + doorX]).toBe(door);
    for (let y = H; y < H + 4; y += 1) {
      for (let x = 0; x < W; x += 1) expect(grown[y * W + x]).toBe(S.void);
    }
  });
});

describe("에디터에서 실내 맵을 키우면 출입 이벤트가 그 자리에 남는다", () => {
  let restoreDom: (() => void) | undefined;
  beforeEach(() => {
    restoreDom = installFakeDom();
    store.replace(createBlankProject());
    resetMapEditHistory();
  });
  afterEach(() => {
    restoreDom?.();
  });

  it("남쪽 출입구 칸의 타일과 이벤트 좌표는 그대로고, 늘어난 줄은 공허다", () => {
    const project = store.getCurrent();
    expect(project.tilesets[INTERIOR_TILESET_ID], "손 도트 실내 칩셋").toBeTruthy();
    const mapId = createMapFromSpec({
      name: "가게",
      width: 18,
      height: 12,
      tilesetId: INTERIOR_TILESET_ID,
      parentId: "",
      preset: "interior",
    });
    const before = store.getCurrent().maps[mapId]!;
    const tileset = store.getCurrent().tilesets[before.tilesetId]!;
    const isFloor = (tile: number) => tileset.tileMeta?.[tile]?.role === "floor" || tileset.tileMeta?.[tile]?.tags?.includes("바닥");
    const isVoid = (tile: number) => (tileset.tileMeta?.[tile]?.label ?? "").includes("공허");
    let doorX = -1;
    for (let x = 0; x < before.width; x += 1) {
      if (isFloor(before.lowerTiles[(before.height - 1) * before.width + x]!)) doorX = x;
    }
    expect(doorX).toBeGreaterThan(0);
    const doorTile = before.lowerTiles[(before.height - 1) * before.width + doorX]!;
    const eventId = addEvent(mapId, doorX, before.height - 1);
    expect(eventId).not.toBe("");
    const oldH = before.height;
    const snapshot = before.lowerTiles.slice();

    resizeMap(mapId, before.width, oldH + 6);

    const after = store.getCurrent().maps[mapId]!;
    expect(after.height).toBe(oldH + 6);
    expect(after.lowerTiles[(oldH - 1) * after.width + doorX]).toBe(doorTile);
    expect(after.lowerTiles.slice(0, oldH * after.width)).toEqual(snapshot);
    for (let y = oldH; y < after.height; y += 1) {
      for (let x = 0; x < after.width; x += 1) expect(isVoid(after.lowerTiles[y * after.width + x]!)).toBe(true);
    }
    expect(after.events.find((event) => event.id === eventId)).toMatchObject({ x: doorX, y: oldH - 1 });
  });
});
