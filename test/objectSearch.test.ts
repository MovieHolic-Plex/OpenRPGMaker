import { describe, expect, it } from "vitest";
import { collapseVariants, variantFoldCatalog } from "@/editor/tools/objectSearch";

describe("collapseVariants", () => {
  it("folds suffix A/B/C and 1/2 on the same tileset, and leaves other names alone", () => {
    const rows = collapseVariants([
      { id: "shop-a", name: "편의점 A", tilesetId: "city" },
      { id: "shop-b", name: "편의점 B", tilesetId: "city" },
      { id: "shop-c", name: "편의점 C", tilesetId: "city" },
      { id: "pump-1", name: "주유소 1", tilesetId: "city" },
      { id: "pump-2", name: "주유소 2", tilesetId: "city" },
      { id: "bin", name: "쓰레기통", tilesetId: "city" },
    ]);
    expect(rows.map((row) => ({ id: row.id, variantIds: row.variantIds }))).toEqual([
      { id: "shop-a", variantIds: ["shop-b", "shop-c"] },
      { id: "pump-1", variantIds: ["pump-2"] },
      { id: "bin", variantIds: undefined },
    ]);
  });

  it("folds kits that share an exact display name on the same tileset, including left/right flips as their own groups", () => {
    const rows = collapseVariants([
      { id: "veh-truck-a", name: "트럭 · 오른쪽 향함", tilesetId: "modern_city" },
      { id: "veh-truck-a-l", name: "트럭 · 왼쪽 향함", tilesetId: "modern_city" },
      { id: "veh-truck-b", name: "트럭 · 오른쪽 향함", tilesetId: "modern_city" },
      { id: "veh-truck-b-l", name: "트럭 · 왼쪽 향함", tilesetId: "modern_city" },
      { id: "veh-truck-c", name: "트럭 · 오른쪽 향함", tilesetId: "modern_city" },
      { id: "other-truck", name: "트럭 · 오른쪽 향함", tilesetId: "jp_city" },
      { id: "porter", name: "한국 1톤 파란 용달 화물트럭(오른쪽 향함)", tilesetId: "modern_city" },
    ]);
    expect(rows.map((row) => ({ id: row.id, variantIds: row.variantIds }))).toEqual([
      { id: "veh-truck-a", variantIds: ["veh-truck-b", "veh-truck-c"] },
      { id: "veh-truck-a-l", variantIds: ["veh-truck-b-l"] },
      { id: "other-truck", variantIds: undefined },
      { id: "porter", variantIds: undefined },
    ]);
  });

  it("does not fold the same name across different tilesets", () => {
    const rows = collapseVariants([
      { id: "well-a", name: "우물", tilesetId: "one" },
      { id: "well-b", name: "우물", tilesetId: "two" },
    ]);
    expect(rows).toHaveLength(2);
    expect(rows.every((row) => row.variantIds === undefined)).toBe(true);
  });

  it("does not fold the same display name when catalog text differs", () => {
    const rows = collapseVariants([
      { id: "house-a", name: "살림집 6×6", tilesetId: "city", foldCatalog: variantFoldCatalog("원본 75,39", ["house"]) },
      { id: "house-b", name: "살림집 6×6", tilesetId: "city", foldCatalog: variantFoldCatalog("원본 30,54", ["house"]) },
    ]);
    expect(rows.map((row) => row.id)).toEqual(["house-a", "house-b"]);
    expect(rows.every((row) => row.variantIds === undefined && !("foldCatalog" in row))).toBe(true);
  });

  it("does not fold kits that already belong to a house-set look family", () => {
    const catalog = variantFoldCatalog("같은 설명", ["house", "home"]);
    const rows = collapseVariants([
      { id: "bd-house-h101_0", name: "버들항 살림집 7×6", tilesetId: "beodeul_city", foldCatalog: catalog },
      { id: "bd-house-h102_0", name: "버들항 살림집 7×6", tilesetId: "beodeul_city", foldCatalog: catalog },
    ]);
    expect(rows.map((row) => row.id)).toEqual(["bd-house-h101_0", "bd-house-h102_0"]);
    expect(rows.every((row) => row.variantIds === undefined)).toBe(true);
  });
});
