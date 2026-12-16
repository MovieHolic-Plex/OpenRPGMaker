import { describe, expect, it } from "vitest";
import bundledSheetCounts from "../src/assets/bundledSheetCounts.json";
import worldmapAuthoringSheet from "../src/assets/worldmapAuthoringSheet.json";
import { createWorldmapAuthoringTileset } from "../src/project/defaults/worldmapAuthoring";
import { worldmapMaterialGroup } from "../src/project/worldmapAutoBrush";
import {
  WORLDMAP_TERRAIN_V2_BRUSHES,
  WORLDMAP_V2_LANDMARKS,
  resolveWorldmapTerrainV2,
  resolveWorldmapV2Landmark,
  worldmapV2BrushesForTheme,
} from "../src/project/worldmapTerrainV2";

describe("worldmap-terrain-v2 Astra v3 overworld brushes", () => {
  it("appends all 16 overworld brushes to worldmapAuthoringSheet while preserving legacy 0..3822 slots", () => {
    expect(WORLDMAP_TERRAIN_V2_BRUSHES).toHaveLength(16);
    expect(worldmapAuthoringSheet.count).toBe(bundledSheetCounts.tex_worldmap_authoring.count);
    expect(worldmapAuthoringSheet.count).toBeGreaterThanOrEqual(3823 + 721);

    const brushesById = new Map(worldmapAuthoringSheet.brushes.map((b) => [b.id, b]));
    for (const def of WORLDMAP_TERRAIN_V2_BRUSHES) {
      const brush = brushesById.get(def.brushId);
      expect(brush, `missing worldmap brush ${def.brushId}`).toBeDefined();
      expect(brush!.layer).toBe(def.layer);
      expect(brush!.neighborhood).toBe(def.neighborhood);
      expect(Object.keys(brush!.variantMap ?? {})).toHaveLength(def.neighborhood === 8 ? 256 : 16);
      expect(brush!.tiles.every((t) => t >= 3823)).toBe(true);
    }
  });

  it("wires all 16 v2 brushes into createWorldmapAuthoringTileset autotileGroups and tileGroups", () => {
    const ts = createWorldmapAuthoringTileset();
    const ats = new Map((ts.autotileGroups ?? []).map((g) => [g.id, g]));
    const tgs = new Map((ts.tileGroups ?? []).map((g) => [g.id, g]));

    for (const def of WORLDMAP_TERRAIN_V2_BRUSHES) {
      const at = ats.get(def.brushId);
      const tg = tgs.get(def.brushId);
      expect(at, `missing autotile ${def.brushId}`).toBeDefined();
      expect(tg, `missing tileGroup ${def.brushId}`).toBeDefined();
      expect(at!.layer).toBe(def.layer);
      expect(at!.neighborhood).toBe(def.neighborhood);
      const sampleTid = at!.variantMap["0"]!;
      expect(ts.passability[sampleTid]).toEqual({
        up: def.walkable,
        down: def.walkable,
        left: def.walkable,
        right: def.walkable,
      });
    }
  });

  it("resolves Korean and English overworld aliases and maps themes to families", () => {
    expect(resolveWorldmapTerrainV2("구름바다")?.slug).toBe("wm-v2-cloud-sea");
    expect(resolveWorldmapTerrainV2("기암산맥")?.slug).toBe("wm-v2-karst-peaks");
    expect(resolveWorldmapTerrainV2("고속도로")?.slug).toBe("wm-v2-highway-network");
    expect(resolveWorldmapTerrainV2("메가시티")?.slug).toBe("wm-v2-megacity-sprawl");
    expect(resolveWorldmapTerrainV2("산호초해역")?.slug).toBe("wm-v2-coral-atoll");
    expect(worldmapV2BrushesForTheme("modern-sf").some((b) => b.slug === "wm-v2-megacity-sprawl")).toBe(true);
    expect(worldmapV2BrushesForTheme("joseon").some((b) => b.slug === "wm-v2-karst-peaks")).toBe(true);

    const ts = createWorldmapAuthoringTileset();
    expect(worldmapMaterialGroup(ts, "벚꽃숲")?.id).toBe("worldmap-brush-wm_v2_sakura_grove-any");
    expect(worldmapMaterialGroup(ts, "고속도로망")?.id).toBe("worldmap-brush-wm_v2_highway_network-any");
    expect(worldmapMaterialGroup(ts, "운해")?.id).toBe("worldmap-brush-wm_v2_cloud_sea-any");
    expect(worldmapMaterialGroup(ts, "메가시티")?.id).toBe("worldmap-brush-wm_v2_megacity_sprawl-any");
    expect(worldmapMaterialGroup(ts, "alpine-peaks")?.id).toBe("worldmap-brush-wm_v2_alpine_peaks-any");
    const deepOceanTid = ts.autotileGroups!.find((g) => g.id === "worldmap-brush-wm_v2_deep_ocean-any")!.variantMap["255"]!;
    expect(ts.tileMeta?.[deepOceanTid]?.tags).toContain("water");
    const highwayAt = ts.autotileGroups!.find((g) => g.id === "worldmap-brush-wm_v2_highway_network-any");
    expect(highwayAt?.layer).toBe("upper");
  });

  it("bakes and attaches all 6 worldmap-v2 32x32 (2x2) genre landmarks into createWorldmapAuthoringTileset", () => {
    expect(WORLDMAP_V2_LANDMARKS).toHaveLength(6);
    const ts = createWorldmapAuthoringTileset();
    const kitsById = new Map((ts.structureKits ?? []).map((k) => [k.id, k]));

    for (const lm of WORLDMAP_V2_LANDMARKS) {
      const kit = kitsById.get(lm.kitId);
      expect(kit, `missing landmark kit ${lm.kitId}`).toBeDefined();
      expect(kit!.width).toBe(2);
      expect(kit!.height).toBe(2);
      expect(kit!.rows).toHaveLength(2);
      const topRow = kit!.rows[0]!.upperTiles!;
      const botRow = kit!.rows[1]!.upperTiles!;
      expect(ts.tileMeta?.[topRow[0]!]?.passage).toBe("star");
      expect(ts.tileMeta?.[topRow[1]!]?.passage).toBe("star");
      expect(ts.tileMeta?.[botRow[0]!]?.passage).toBe("solid");
      expect(ts.tileMeta?.[botRow[1]!]?.passage).toBe("passable");
      expect(ts.tileMeta?.[botRow[1]!]?.tags).toContain("입구");
    }

    expect(resolveWorldmapV2Landmark("오층탑")?.kitId).toBe("wmi-v2-v2-pagoda-citadel");
    expect(resolveWorldmapV2Landmark("메가코프")?.kitId).toBe("wmi-v2-v2-cyber-spire");
    expect(resolveWorldmapV2Landmark("고딕성채")?.kitId).toBe("wmi-v2-v2-gothic-castle");
  });
});
