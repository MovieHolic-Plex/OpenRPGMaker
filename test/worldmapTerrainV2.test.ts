import { describe, expect, it } from "vitest";
import bundledSheetCounts from "../src/assets/bundledSheetCounts.json";
import worldmapAuthoringSheet from "../src/assets/worldmapAuthoringSheet.json";
import { createWorldmapAuthoringTileset } from "../src/project/defaults/worldmapAuthoring";
import { worldmapMaterialGroup } from "../src/project/worldmapAutoBrush";
import {
  WORLDMAP_TERRAIN_V2_BRUSHES,
  WORLDMAP_V2_BRIDGES,
  WORLDMAP_V2_LANDMARKS,
  WORLDMAP_V2_PROPS,
  resolveWorldmapTerrainV2,
  resolveWorldmapV2Bridge,
  resolveWorldmapV2Landmark,
  resolveWorldmapV2Prop,
  worldmapV2BrushesForTheme,
} from "../src/project/worldmapTerrainV2";

describe("worldmap-terrain-v2 full overhaul (29 brushes, 6 bridges, 24 landmarks, 6 props)", () => {
  it("appends all 29 overworld brushes to worldmapAuthoringSheet while preserving legacy 0..3822 slot indices", () => {
    expect(WORLDMAP_TERRAIN_V2_BRUSHES).toHaveLength(29);
    expect(worldmapAuthoringSheet.count).toBe(bundledSheetCounts.tex_worldmap_authoring.count);
    expect(worldmapAuthoringSheet.count).toBeGreaterThanOrEqual(3823 + 1200);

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

  it("wires all 29 v2 brushes into createWorldmapAuthoringTileset with cross-biome land blending", () => {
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

    // Verify v2 land biomes connect cleanly to each other (no fake sand shore between plains & dunes!)
    const plainsAt = ats.get("worldmap-brush-wm_v2_emerald_plains-any")!;
    const dunesSample = ats.get("worldmap-brush-wm_v2_golden_dunes-any")!.variantMap["255"]!;
    const tundraSample = ats.get("worldmap-brush-wm_v2_frost_tundra-any")!.variantMap["255"]!;
    expect(plainsAt.connectTileIds).toContain(dunesSample);
    expect(plainsAt.connectTileIds).toContain(tundraSample);
  });

  it("resolves Korean and English overworld aliases across all 29 brushes", () => {
    expect(resolveWorldmapTerrainV2("구름바다")?.slug).toBe("wm-v2-cloud-sea");
    expect(resolveWorldmapTerrainV2("기암산맥")?.slug).toBe("wm-v2-karst-peaks");
    expect(resolveWorldmapTerrainV2("고속도로")?.slug).toBe("wm-v2-highway-network");
    expect(resolveWorldmapTerrainV2("청류강")?.slug).toBe("wm-v2-azure-river");
    expect(resolveWorldmapTerrainV2("용암바다")?.slug).toBe("wm-v2-volcanic-lava");
    expect(resolveWorldmapTerrainV2("만년설원")?.slug).toBe("wm-v2-frost-tundra");
    expect(resolveWorldmapTerrainV2("열대우림")?.slug).toBe("wm-v2-jungle-canopy");
    expect(resolveWorldmapTerrainV2("화산산맥")?.slug).toBe("wm-v2-volcano-peaks");
    expect(resolveWorldmapTerrainV2("왕도")?.slug).toBe("wm-v2-royal-cobble-road");
    expect(resolveWorldmapTerrainV2("증기철도")?.slug).toBe("wm-v2-steam-railway");
    expect(resolveWorldmapTerrainV2("타이가")?.slug).toBe("wm-v2-pine-taiga");
    expect(worldmapV2BrushesForTheme("modern-sf").some((b) => b.slug === "wm-v2-steam-railway")).toBe(true);
    expect(worldmapV2BrushesForTheme("joseon").some((b) => b.slug === "wm-v2-karst-peaks")).toBe(true);

    const ts = createWorldmapAuthoringTileset();
    expect(worldmapMaterialGroup(ts, "벚꽃숲")?.id).toBe("worldmap-brush-wm_v2_sakura_grove-any");
    expect(worldmapMaterialGroup(ts, "청류강")?.id).toBe("worldmap-brush-wm_v2_azure_river-any");
    expect(worldmapMaterialGroup(ts, "증기철도")?.id).toBe("worldmap-brush-wm_v2_steam_railway-any");
    expect(worldmapMaterialGroup(ts, "왕도")?.id).toBe("worldmap-brush-wm_v2_royal_cobble_road-any");
    expect(worldmapMaterialGroup(ts, "고속도로 없는 초원")).toBeUndefined();
    const deepOceanTid = ts.autotileGroups!.find((g) => g.id === "worldmap-brush-wm_v2_deep_ocean-any")!.variantMap["255"]!;
    expect(ts.tileMeta?.[deepOceanTid]?.tags).toContain("water");
    expect(ts.autotileGroups!.find((g) => g.id === "worldmap-brush-wm_v2_highway_network-any")?.layer).toBe("upper");
    expect(ts.autotileGroups!.find((g) => g.id === "worldmap-brush-wm_v2_dirt_trail-any")?.layer).toBe("upper");
  });

  it("bakes and attaches all 164 landmarks (3x3, 2x3 & 2x2), 6 walkable bridges, and 66 1x1 props (236 pure-v2 kits)", () => {
    expect(WORLDMAP_V2_LANDMARKS).toHaveLength(24 + 140);
    expect(WORLDMAP_V2_BRIDGES).toHaveLength(6);
    expect(WORLDMAP_V2_PROPS).toHaveLength(6 + 60);

    const ts = createWorldmapAuthoringTileset();
    const kitsById = new Map((ts.structureKits ?? []).map((k) => [k.id, k]));
    expect((ts.structureKits ?? []).every((k) => k.id.startsWith("wmi-v2-"))).toBe(true);
    expect(ts.structureKits).toHaveLength(24 + 6 + 6 + 200);
    expect(ts.structureKits!.filter((k) => k.width === 3 && k.height === 3)).toHaveLength(31);
    expect(ts.structureKits!.filter((k) => k.width === 2 && k.height === 3)).toHaveLength(30);
    expect(ts.structureKits!.filter((k) => k.width === 2 && k.height === 2)).toHaveLength(103);
    expect(ts.structureKits!.filter((k) => k.width === 1 && k.height === 1)).toHaveLength(72);

    for (const lm of WORLDMAP_V2_LANDMARKS) {
      const kit = kitsById.get(lm.kitId);
      expect(kit, `missing landmark kit ${lm.kitId}`).toBeDefined();
      expect(kit!.width).toBe(lm.width);
      expect(kit!.height).toBe(lm.height);
      const topRow = kit!.rows[0]!.upperTiles!;
      const botRow = kit!.rows[lm.height - 1]!.upperTiles!;
      const entCol = Math.floor(lm.width / 2);
      expect(ts.tileMeta?.[topRow[0]!]?.passage).toBe("star");
      expect(ts.tileMeta?.[botRow[entCol]!]?.passage).toBe("passable");
      expect(ts.tileMeta?.[botRow[entCol]!]?.tags).toContain("입구");
      expect(ts.tileMeta?.[botRow[0]!]?.passage).toBe("solid");
    }

    for (const br of WORLDMAP_V2_BRIDGES) {
      const kit = kitsById.get(br.kitId);
      expect(kit, `missing bridge kit ${br.kitId}`).toBeDefined();
      const tid = kit!.rows[0]!.upperTiles![0]!;
      expect(ts.passability[tid]).toEqual({ up: true, down: true, left: true, right: true });
      expect(ts.priority[tid]).toBe("lower");
      expect(ts.tileMeta?.[tid]?.defaultLayer).toBe("upper");
    }

    for (const pr of WORLDMAP_V2_PROPS) {
      const kit = kitsById.get(pr.kitId);
      expect(kit, `missing prop kit ${pr.kitId}`).toBeDefined();
    }

    expect(resolveWorldmapV2Landmark("왕국성")?.kitId).toBe("wmi-v2-v2-royal-castle");
    expect(resolveWorldmapV2Landmark("천수각")?.kitId).toBe("wmi-v2-v2-edo-tenshu");
    expect(resolveWorldmapV2Landmark("우주항")?.kitId).toBe("wmi-v2-v2-spaceport");
    expect(resolveWorldmapV2Bridge("석조다리 가로")?.kitId).toBe("wmi-v2-v2-bridge-stone-h");
    expect(resolveWorldmapV2Prop("비공정")?.kitId).toBe("wmi-v2-v2-prop-sky-airship");
  });
});
