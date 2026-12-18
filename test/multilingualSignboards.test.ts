import { describe, expect, it } from "vitest";
import { SUPPORTED_LOCALES } from "@/i18n/locale";
import { bundledTilesetById } from "@/project/defaults/defaultAssets";
import {
  allMultilingualSignboardEntries,
  detectMapSignboardPlacements,
  multilingualSignboardForKit,
} from "@/project/multilingualSignboards";
import type { GameEvent, GameMap, SectionStructureKitDef, TilesetDef } from "@/project/types";

function stampKitOntoBlankMap(tileset: TilesetDef, kit: SectionStructureKitDef, ox: number, oy: number): GameMap {
  const width = ox + kit.width + 4;
  const height = oy + kit.height + 4;
  const lowerTiles = new Array<number>(width * height).fill(0);
  const upperTiles = new Array<number>(width * height).fill(-1);
  for (let ry = 0; ry < kit.height; ry += 1) {
    const row = kit.rows[ry];
    for (let rx = 0; rx < kit.width; rx += 1) {
      const idx = (oy + ry) * width + (ox + rx);
      const lo = row?.tiles?.[rx] ?? -1;
      const up = row?.upperTiles?.[rx] ?? -1;
      if (lo >= 0) lowerTiles[idx] = lo;
      if (up >= 0) upperTiles[idx] = up;
    }
  }
  return {
    id: "map_sign_test",
    name: "간판 테스트 맵",
    tilesetId: tileset.id,
    width,
    height,
    lowerTiles,
    upperTiles,
    encounters: [],
    events: [],
  } as unknown as GameMap;
}

describe("multilingualSignboards", () => {
  it("covers all 17 genre worlds with non-empty ko/en/ja/zh labels", () => {
    const entries = allMultilingualSignboardEntries();
    expect(entries.length).toBeGreaterThanOrEqual(165);
    const worlds = new Set(entries.map((e) => e.tilesetId));
    expect(worlds.size).toBe(17);

    for (const entry of entries) {
      expect(entry.w).toBeGreaterThanOrEqual(1);
      expect(entry.h).toBeGreaterThanOrEqual(1);
      for (const loc of SUPPORTED_LOCALES) {
        expect(entry.labels[loc]?.trim().length, `${entry.kitId} missing ${loc}`).toBeGreaterThan(0);
      }
    }
  });

  it("detects stamped buildings and resolves ko/en/ja/zh labels + overlayKits", () => {
    const tileset = bundledTilesetById("hunter_gate");
    expect(tileset).toBeDefined();
    const kit = tileset!.structureKits?.find((k) => k.id === "hg-bld-hunter-assoc-hq");
    expect(kit).toBeDefined();

    const map = stampKitOntoBlankMap(tileset!, kit!, 3, 2);
    const entry = multilingualSignboardForKit("hg-bld-hunter-assoc-hq")!;

    const koHits = detectMapSignboardPlacements(map, tileset, "ko");
    expect(koHits).toHaveLength(1);
    expect(koHits[0]!.x).toBe(3 + entry.dx);
    expect(koHits[0]!.y).toBe(2 + entry.dy);
    expect(koHits[0]!.label).toBe("대한헌터협회");
    expect(koHits[0]!.overlayTileGrid).toBeDefined();

    const enHits = detectMapSignboardPlacements(map, tileset, "en");
    expect(enHits).toHaveLength(1);
    expect(enHits[0]!.label).toBe("HUNTER HQ");
    expect(enHits[0]!.overlayTileGrid).toBeUndefined();

    const jaHits = detectMapSignboardPlacements(map, tileset, "ja");
    expect(jaHits[0]!.label).toBe("ハンター協会");

    const zhHits = detectMapSignboardPlacements(map, tileset, "zh");
    expect(zhHits[0]!.label).toBe("猎人协会");
  });

  it("honors custom @sign and @sign.<locale> overrides on nearby building events", () => {
    const tileset = bundledTilesetById("wizarding_world")!;
    const kit = tileset.structureKits?.find((k) => k.id === "wz-v2-bld-three-broomsticks")!;
    const map = stampKitOntoBlankMap(tileset, kit, 4, 3);
    map.events = [
      {
        id: "ev_shop",
        name: "주점 입구 @sign:호그스미드 맥주집 @sign.en:HOGSMEADE PUB",
        x: 6,
        y: 3 + kit.height,
        pages: [],
      } as unknown as GameEvent,
    ];

    expect(detectMapSignboardPlacements(map, tileset, "ko")[0]?.label).toBe("호그스미드 맥주집");
    expect(detectMapSignboardPlacements(map, tileset, "en")[0]?.label).toBe("HOGSMEADE PUB");
    // ja falls back to the un-suffixed @sign override
    expect(detectMapSignboardPlacements(map, tileset, "ja")[0]?.label).toBe("호그스미드 맥주집");
  });
});
