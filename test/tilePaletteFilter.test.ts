import { describe, expect, it } from "vitest";
import { filterTileIndexes, tileSearchHaystack } from "@/editor/panels/tilePaletteFilter";
import type { TilesetDef } from "@/project/types";

const tileset = {
  id: "custom",
  name: "custom",
  image: { type: "uploaded", id: "sheet" },
  count: 3,
  tileSize: 16,
  tilesPerRow: 2,
  priority: ["lower", "lower", "lower"],
  tileMeta: [
    { label: "포석 길", description: "항구 바닥", tags: ["road"] },
    { label: "풀", description: "잔디", tags: ["grass"] },
    undefined,
  ],
} as unknown as TilesetDef;

describe("tilePaletteFilter", () => {
  it("matches labels from a haystack cached on the tileset object", () => {
    expect(filterTileIndexes(tileset, { category: "all", query: "포석", recent: [] })).toEqual([0]);
    expect(filterTileIndexes(tileset, { category: "all", query: "잔디", recent: [] })).toEqual([1]);
    expect(tileSearchHaystack(tileset)).toBe(tileSearchHaystack(tileset));
  });
});
