import { describe, expect, it } from "vitest";
import atlasBiomeInteriorTileset from "../src/assets/atlasBiomeInteriorTileset.json";
import beodeulCityTileset from "../src/assets/beodeulCityTileset.json";
import cyberpunkCityTileset from "../src/assets/cyberpunkCityTileset.json";
import desertEastTileset from "../src/assets/desertEastTileset.json";
import farmValleyTileset from "../src/assets/farmValleyTileset.json";
import gothicManorTileset from "../src/assets/gothicManorTileset.json";
import hunterGateTileset from "../src/assets/hunterGateTileset.json";
import modernCampusTileset from "../src/assets/modernCampusTileset.json";
import murimWuxiaTileset from "../src/assets/murimWuxiaTileset.json";
import occultZombieTileset from "../src/assets/occultZombieTileset.json";
import pirateIslesTileset from "../src/assets/pirateIslesTileset.json";
import prehistoricTileset from "../src/assets/prehistoricTileset.json";
import sengokuEdoTileset from "../src/assets/sengokuEdoTileset.json";
import sfStationTileset from "../src/assets/sfStationTileset.json";
import skyIslandTileset from "../src/assets/skyIslandTileset.json";
import snowNorthTileset from "../src/assets/snowNorthTileset.json";
import steampunkCityTileset from "../src/assets/steampunkCityTileset.json";
import wastelandRuinsTileset from "../src/assets/wastelandRuinsTileset.json";
import wizardingWorldTileset from "../src/assets/wizardingWorldTileset.json";
import {
  autotileGroupLayer,
  autotileGroupLayerNo,
  autotileGroupLayerView,
  shapeAllAutotileGroupsAround,
} from "../src/project/defaults/autotileEngine";
import { tilesetSurface } from "../src/project/tilesetSurface";
import type { TilesetDef } from "../src/project/types";
import {
  type ExpandedTerrainWorldSlug,
  EXPANDED_TERRAIN_WORLD_SLUGS,
  WORLD_BIOME_AUTOTILES,
  WORLD_BRIDGE_SETS,
  WORLD_CLIFF_SETS,
  WORLD_FENCE_AUTOTILES,
  WORLD_PILLAR_SETS,
  WORLD_PORTAL_SETS,
  WORLD_ROAD_AUTOTILES,
  WORLD_TRACK_AUTOTILES,
  WORLD_WALL_BAY_SETS,
  WORLD_WALL_OVERLAY_SETS,
  WORLD_WATER_AUTOTILES,
  WORLD_WATERFALL_SETS,
  buildVariedWallRun,
  composeWallLayerPair,
  getCombinatorialWallStats,
  preferredWorldCliffFacadeKitId,
  preferredWorldPillarKitId,
  resolveWorldBiomeAutotile,
  resolveWorldBridgeSet,
  resolveWorldCliffSet,
  resolveWorldFenceAutotile,
  resolveWorldPillarSet,
  resolveWorldPortalSet,
  resolveWorldRoadAutotile,
  resolveWorldTrackAutotile,
  resolveWorldWallBaySet,
  resolveWorldWallOverlaySet,
  resolveWorldWaterAutotile,
  resolveWorldWaterfallSet,
  wallBaysForWall,
  wallOverlaysByKind,
} from "../src/project/worldTerrainPacks";

const TILESETS: Record<ExpandedTerrainWorldSlug, TilesetDef> = {
  "beodeul-city": beodeulCityTileset as unknown as TilesetDef,
  "atlas-biome-interior": atlasBiomeInteriorTileset as unknown as TilesetDef,
  "murim-wuxia": murimWuxiaTileset as unknown as TilesetDef,
  "desert-east": desertEastTileset as unknown as TilesetDef,
  "sengoku-edo": sengokuEdoTileset as unknown as TilesetDef,
  "cyberpunk-city": cyberpunkCityTileset as unknown as TilesetDef,
  "steampunk-city": steampunkCityTileset as unknown as TilesetDef,
  "snow-north": snowNorthTileset as unknown as TilesetDef,
  "gothic-manor": gothicManorTileset as unknown as TilesetDef,
  "sky-island": skyIslandTileset as unknown as TilesetDef,
  "pirate-isles": pirateIslesTileset as unknown as TilesetDef,
  "wasteland-ruins": wastelandRuinsTileset as unknown as TilesetDef,
  "wizarding-world": wizardingWorldTileset as unknown as TilesetDef,
  "farm-valley": farmValleyTileset as unknown as TilesetDef,
  prehistoric: prehistoricTileset as unknown as TilesetDef,
  "sf-station": sfStationTileset as unknown as TilesetDef,
  "occult-zombie": occultZombieTileset as unknown as TilesetDef,
  "hunter-gate": hunterGateTileset as unknown as TilesetDef,
  "modern-campus": modernCampusTileset as unknown as TilesetDef,
};

describe("object-gen-v5 all-19-world + RPG 128-pack Astra v3 terrain expansion", () => {
  it("bakes all 46 non-repeating 48x32 3-variant cliff/dungeon/interior-wall sets across 19 worlds with 5x2 wide facade & walkable stairs", () => {
    expect(WORLD_CLIFF_SETS).toHaveLength(26 + 20);
    for (const def of WORLD_CLIFF_SETS) {
      const ts = TILESETS[def.world];
      const surface = tilesetSurface(ts);
      const groupsById = new Map((ts.tileGroups ?? []).map((g) => [g.id, g]));
      const kitsById = new Map((ts.structureKits ?? []).map((k) => [k.id, k]));

      const cg = groupsById.get(def.cliffGroupId);
      const vg = groupsById.get(def.variantGroupId);
      const sg = groupsById.get(def.stairGroupId);
      const fk = kitsById.get(def.facadeKitId);
      const wfk = kitsById.get(def.wideFacadeKitId);
      const sk = kitsById.get(def.stairKitId);

      expect(cg, `${def.world}: missing ${def.cliffGroupId}`).toBeDefined();
      expect(cg!.tileIds).toHaveLength(14);
      expect(vg, `${def.world}: missing ${def.variantGroupId}`).toBeDefined();
      expect(vg!.tileIds).toHaveLength(6);
      expect(sg, `${def.world}: missing ${def.stairGroupId}`).toBeDefined();
      expect(sg!.tileIds).toHaveLength(2);

      expect(fk, `${def.world}: missing ${def.facadeKitId}`).toBeDefined();
      expect(fk!.width).toBe(3);
      expect(fk!.height).toBe(2);
      expect(wfk, `${def.world}: missing ${def.wideFacadeKitId}`).toBeDefined();
      expect(wfk!.width).toBe(5);
      expect(wfk!.height).toBe(2);
      expect(sk, `${def.world}: missing ${def.stairKitId}`).toBeDefined();
      expect(sk!.width).toBe(1);
      expect(sk!.height).toBe(2);

      expect(preferredWorldCliffFacadeKitId(def, 5)).toBe(def.wideFacadeKitId);
      expect(preferredWorldCliffFacadeKitId(def, 3)).toBe(def.facadeKitId);

      for (const row of wfk!.rows) {
        expect(row.tiles).toHaveLength(5);
        expect(new Set([row.tiles[1], row.tiles[2], row.tiles[3]]).size).toBe(3);
        for (const tid of row.tiles) {
          expect(ts.passability[tid]).toEqual({ up: false, down: false, left: false, right: false });
          expect(surface.stairs.has(tid)).toBe(false);
        }
      }
      for (const tid of sg!.tileIds) {
        expect(ts.passability[tid]).toEqual({ up: true, down: true, left: true, right: true });
        expect(surface.stairs.has(tid)).toBe(true);
      }
    }
  });

  it("bakes all 29 4-way 16-mask upper-layer fences & interior partitions across 19 worlds", () => {
    expect(WORLD_FENCE_AUTOTILES).toHaveLength(21 + 8);
    for (const def of WORLD_FENCE_AUTOTILES) {
      const ts = TILESETS[def.world];
      const autotilesById = new Map((ts.autotileGroups ?? []).map((g) => [g.id, g]));
      const groupsById = new Map((ts.tileGroups ?? []).map((g) => [g.id, g]));

      const at = autotilesById.get(def.autotileId);
      expect(at, `${def.world}: missing ${def.autotileId}`).toBeDefined();
      expect(at!.neighborhood).toBe(4);
      expect(at!.layer).toBe("upper");
      expect(Object.keys(at!.variantMap)).toHaveLength(16);

      const tg = groupsById.get(def.tileGroupId);
      expect(tg, `${def.world}: missing ${def.tileGroupId}`).toBeDefined();
      expect(tg!.tileIds).toHaveLength(16);
      for (const tid of at!.memberTileIds) {
        expect(ts.passability[tid]).toEqual({ up: false, down: false, left: false, right: false });
      }
    }
  });

  it("bakes all 181 8-way 47-blob water/chasm/forest/road/biome/interior/alpha-edge autotiles with 4x4 interior variants", () => {
    expect(WORLD_WATER_AUTOTILES).toHaveLength(17 + 24);
    expect(WORLD_ROAD_AUTOTILES).toHaveLength(17 + 20);
    expect(WORLD_BIOME_AUTOTILES).toHaveLength(17 + 86);
    for (const def of [...WORLD_WATER_AUTOTILES, ...WORLD_ROAD_AUTOTILES, ...WORLD_BIOME_AUTOTILES]) {
      const ts = TILESETS[def.world];
      const autotilesById = new Map((ts.autotileGroups ?? []).map((g) => [g.id, g]));
      const groupsById = new Map((ts.tileGroups ?? []).map((g) => [g.id, g]));

      const at = autotilesById.get(def.autotileId);
      expect(at, `${def.world}: missing ${def.autotileId}`).toBeDefined();
      expect(at!.neighborhood).toBe(8);
      expect(at!.layer).toBe(def.alphaEdge ? "lowerOverlay" : "lower");
      if (def.alphaEdge) {
        expect(at!.alphaEdge).toBe(true);
        expect(at!.terrainPriority).toBeTypeOf("number");
      }
      expect(Object.keys(at!.variantMap)).toHaveLength(256);
      expect(at!.interiorVariants?.[0]).toHaveLength(16);

      expect(groupsById.get(def.tileGroupId)?.tileIds.length).toBeGreaterThanOrEqual(51);
      expect(groupsById.get(def.outerGroupId)?.tileIds).toHaveLength(1);

      const sampleTid = at!.variantMap["255"];
      expect(ts.passability[sampleTid]).toEqual({
        up: def.passable,
        down: def.passable,
        left: def.passable,
        right: def.passable,
      });
    }
  });

  it("supports lowerOverlay alpha-edge 47-blob shaping across all 60 transparent floor packs without clobbering layer 1", () => {
    const allBlobDefs = [...WORLD_WATER_AUTOTILES, ...WORLD_ROAD_AUTOTILES, ...WORLD_BIOME_AUTOTILES];
    const alphaDefs = allBlobDefs.filter((d) => d.alphaEdge === true);
    expect(alphaDefs).toHaveLength(60);

    // Korean alias checks across all 4 Option-A categories
    expect(resolveWorldBiomeAutotile("깊은눈밭")?.slug).toBe("ae-deep-snow");
    expect(resolveWorldBiomeAutotile("벚꽃잔디")?.slug).toBe("ae-sakura-petal-grass");
    expect(resolveWorldBiomeAutotile("연금술바닥")?.slug).toBe("ae-alchemy-rune-tile");
    expect(resolveWorldBiomeAutotile("구름바닥")?.slug).toBe("ae-sky-cloud-floor");
    expect(resolveWorldWaterAutotile("피의강")?.slug).toBe("ae-crimson-blood-river");
    expect(resolveWorldWaterAutotile("별빛공허")?.slug).toBe("ae-starfield-space-void");
    expect(resolveWorldRoadAutotile("횡단보도")?.slug).toBe("ae-crosswalk-stripe");
    expect(resolveWorldRoadAutotile("LED보도")?.slug).toBe("ae-cyber-led-sidewalk");

    // Engine routing: lowerOverlay shapes layer 2 while preserving 1st-layer ground untouched
    const ts = TILESETS["atlas-biome-interior"];
    const snowDef = resolveWorldBiomeAutotile("깊은눈밭")!;
    const snowGroup = (ts.autotileGroups ?? []).find((g) => g.id === snowDef.autotileId)!;
    expect(snowGroup.layer).toBe("lowerOverlay");
    expect(snowGroup.alphaEdge).toBe(true);
    expect(autotileGroupLayer(snowGroup)).toBe("lower");
    expect(autotileGroupLayerNo(snowGroup)).toBe(2);

    const baseGround = 7;
    const map = {
      width: 5,
      height: 5,
      lowerTiles: new Array<number>(25).fill(baseGround),
      lowerOverlayTiles: new Array<number>(25).fill(-1),
      upperTiles: new Array<number>(25).fill(-1),
    };
    const fillTile = snowGroup.variantMap["255"]!;
    // Paint a 3x3 snow patch onto layer 2
    const painted: Array<{ x: number; y: number }> = [];
    for (let y = 1; y <= 3; y++) {
      for (let x = 1; x <= 3; x++) {
        map.lowerOverlayTiles[y * 5 + x] = fillTile;
        painted.push({ x, y });
      }
    }
    const view = autotileGroupLayerView(map, snowGroup);
    expect(view.lowerTiles).toBe(map.lowerOverlayTiles);
    shapeAllAutotileGroupsAround(map, [snowGroup], painted);

    // Layer 1 ground must remain 100% intact
    expect(map.lowerTiles.every((t) => t === baseGround)).toBe(true);
    // Corner (1,1) connects E(2)+S(4)+SE(32) => mask 38, distinct from center (2,2) interior
    expect(map.lowerOverlayTiles[1 * 5 + 1]).toBe(snowGroup.variantMap["38"]);
    expect(map.lowerOverlayTiles[2 * 5 + 2]).not.toBe(snowGroup.variantMap["38"]);
    expect(map.lowerOverlayTiles[0]).toBe(-1);
  });

  it("resolves Korean and English aliases across all 18 expanded worlds", () => {
    expect(resolveWorldCliffSet("초원절벽", "beodeul-city")?.slug).toBe("meadow-limestone");
    expect(resolveWorldCliffSet("문파석축", "murim-wuxia")?.slug).toBe("sect-stone-terrace");
    expect(resolveWorldCliffSet("이시가키")?.slug).toBe("ishigaki-rampart");
    expect(resolveWorldCliffSet("언더시티벽")?.slug).toBe("undercity-pipe-wall");
    expect(resolveWorldCliffSet("황동옹벽")?.slug).toBe("brass-brick-viaduct");
    expect(resolveWorldCliffSet("빙하절벽")?.slug).toBe("glacier-ice-cliff");
    expect(resolveWorldCliffSet("고딕석축")?.slug).toBe("crypt-stone-terrace");
    expect(resolveWorldCliffSet("천공절벽")?.slug).toBe("cloud-marble-cliff");
    expect(resolveWorldCliffSet("산호절벽")?.slug).toBe("coral-sea-cliff");
    expect(resolveWorldCliffSet("철근제방")?.slug).toBe("rusted-rebar-cliff");
    expect(resolveWorldCliffSet("마법성절벽")?.slug).toBe("arcane-castle-cliff");
    expect(resolveWorldCliffSet("흙언덕")?.slug).toBe("meadow-earth-bank");
    expect(resolveWorldCliffSet("원시절벽")?.slug).toBe("volcanic-basalt-cliff");
    expect(resolveWorldCliffSet("격벽단차")?.slug).toBe("bulkhead-deck-cliff");
    expect(resolveWorldCliffSet("사당석축")?.slug).toBe("talisman-stone-wall");
    expect(resolveWorldCliffSet("마석절벽")?.slug).toBe("mana-crystal-cliff");
    expect(resolveWorldCliffSet("캠퍼스단차")?.slug).toBe("campus-brick-terrace");
    expect(resolveWorldFenceAutotile("이끼돌담")?.slug).toBe("meadow-stone-wall");
    expect(resolveWorldFenceAutotile("회벽담장")?.slug).toBe("plaster-tile-wall");
    expect(resolveWorldFenceAutotile("홀로그램방벽")?.slug).toBe("holo-security-barrier");
    expect(resolveWorldFenceAutotile("하얀울타리")?.slug).toBe("white-picket-fence");
    expect(resolveWorldWaterAutotile("증기운하")?.slug).toBe("steam-canal");
    expect(resolveWorldWaterAutotile("설원온천")?.slug).toBe("hot-spring");
    expect(resolveWorldWaterAutotile("달빛해자")?.slug).toBe("moonlit-moat");
    expect(resolveWorldWaterAutotile("에테르연못")?.slug).toBe("aether-pool");
    expect(resolveWorldWaterAutotile("열대라군")?.slug).toBe("tropical-lagoon");
    expect(resolveWorldWaterAutotile("마력연못")?.slug).toBe("mana-rift-pool");
    expect(resolveWorldWaterAutotile("캠퍼스연못")?.slug).toBe("campus-koi-pond");
    expect(resolveWorldRoadAutotile("청석길")?.slug).toBe("blue-stone-road");
    expect(resolveWorldRoadAutotile("에도가도")?.slug).toBe("kaido-cobble-road");
    expect(resolveWorldRoadAutotile("네온도로")?.slug).toBe("rain-neon-asphalt");
    expect(resolveWorldRoadAutotile("룬통로")?.slug).toBe("obsidian-rune-path");
    expect(resolveWorldBiomeAutotile("가레산스이")?.slug).toBe("zen-raked-gravel");
    expect(resolveWorldBiomeAutotile("보일러데크")?.slug).toBe("brass-boiler-deck");
    expect(resolveWorldBiomeAutotile("대연회장바닥")?.slug).toBe("great-hall-flagstone");
    expect(resolveWorldBiomeAutotile("밭흙")?.slug).toBe("plowed-crop-soil");
    expect(resolveWorldBridgeSet("석조다리", "beodeul-city")?.slug).toBe("stone-arch-bridge");
    expect(resolveWorldBridgeSet("주칠목교", "murim-wuxia")?.slug).toBe("jade-pavilion-bridge");
    expect(resolveWorldBridgeSet("타이코바시", "sengoku-edo")?.slug).toBe("vermilion-taiko-bridge");
    expect(resolveWorldBridgeSet("네온보도교", "cyberpunk-city")?.slug).toBe("neon-steel-bridge");
    expect(resolveWorldBridgeSet("황동철교", "steampunk-city")?.slug).toBe("brass-rivet-bridge");
  });

  it("bakes all 18 multi-genre walkable upper-layer water bridge kits (3x1 H & 1x3 V, priority='lower')", () => {
    expect(WORLD_BRIDGE_SETS).toHaveLength(6 + 12);
    for (const def of WORLD_BRIDGE_SETS) {
      const ts = TILESETS[def.world];
      const groupsById = new Map((ts.tileGroups ?? []).map((g) => [g.id, g]));
      const kitsById = new Map((ts.structureKits ?? []).map((k) => [k.id, k]));

      const tg = groupsById.get(def.tileGroupId);
      const hk = kitsById.get(def.horizontalKitId);
      const vk = kitsById.get(def.verticalKitId);
      expect(tg, `${def.world}: missing ${def.tileGroupId}`).toBeDefined();
      expect(tg!.tileIds).toHaveLength(6);
      expect(hk, `${def.world}: missing ${def.horizontalKitId}`).toBeDefined();
      expect(hk!.width).toBe(3);
      expect(hk!.height).toBe(1);
      expect(vk, `${def.world}: missing ${def.verticalKitId}`).toBeDefined();
      expect(vk!.width).toBe(1);
      expect(vk!.height).toBe(3);

      for (const tid of tg!.tileIds) {
        expect(ts.passability[tid]).toEqual({ up: true, down: true, left: true, right: true });
        expect(ts.priority[tid]).toBe("lower");
        expect(ts.tileMeta?.[tid]?.defaultLayer).toBe("upper");
      }
    }
  });

  it("bakes all 5 walkable 16-mask tracks, 4 3x3 waterfalls, and 9 3x2 cliff/dungeon entrance portals", () => {
    expect(WORLD_TRACK_AUTOTILES).toHaveLength(5);
    for (const def of WORLD_TRACK_AUTOTILES) {
      const ts = TILESETS[def.world];
      const at = (ts.autotileGroups ?? []).find((g) => g.id === def.autotileId);
      expect(at, `${def.world}: missing ${def.autotileId}`).toBeDefined();
      expect(at!.neighborhood).toBe(4);
      expect(at!.layer).toBe("upper");
      expect(Object.keys(at!.variantMap)).toHaveLength(16);
      for (const tid of at!.memberTileIds) {
        expect(ts.passability[tid]).toEqual({ up: true, down: true, left: true, right: true });
        expect(ts.priority[tid]).toBe("lower");
      }
    }

    expect(WORLD_WATERFALL_SETS).toHaveLength(4);
    for (const def of WORLD_WATERFALL_SETS) {
      const ts = TILESETS[def.world];
      const kitsById = new Map((ts.structureKits ?? []).map((k) => [k.id, k]));
      expect(kitsById.get(def.cascadeKitId)?.width).toBe(3);
      expect(kitsById.get(def.cascadeKitId)?.height).toBe(3);
      expect(kitsById.get(def.midStripKitId)?.width).toBe(3);
      expect(kitsById.get(def.midStripKitId)?.height).toBe(1);
    }

    expect(WORLD_PORTAL_SETS).toHaveLength(9);
    for (const def of WORLD_PORTAL_SETS) {
      const ts = TILESETS[def.world];
      const kit = (ts.structureKits ?? []).find((k) => k.id === def.portalKitId);
      expect(kit?.width).toBe(3);
      expect(kit?.height).toBe(2);
      const entTid = kit!.rows[1]!.upperTiles![1]!;
      expect(ts.passability[entTid]).toEqual({ up: true, down: true, left: true, right: true });
      expect(ts.tileMeta?.[entTid]?.tags).toContain("입구");
    }

    expect(resolveWorldTrackAutotile("광차레일")?.slug).toBe("track-minecart-rail");
    expect(resolveWorldWaterfallSet("계곡폭포")?.slug).toBe("waterfall-clear-valley");
    expect(resolveWorldPortalSet("동굴입구")?.slug).toBe("cliff-cave-portals");
    expect(resolveWorldPortalSet("얼음동굴입구")?.slug).toBe("portal-ice-cavern");
    expect(resolveWorldPortalSet("피라미드입구")?.slug).toBe("portal-pyramid-tomb");
    expect(resolveWorldPortalSet("차원문")?.slug).toBe("portal-arcane-gate");
    expect(resolveWorldCliffSet("여관벽")?.slug).toBe("int-inn-timber-wall");
    expect(resolveWorldCliffSet("왕궁벽")?.slug).toBe("int-palace-marble-wall");
    expect(resolveWorldFenceAutotile("감옥철창")?.slug).toBe("int-prison-bars");
    expect(resolveWorldFenceAutotile("선술집카운터")?.slug).toBe("int-tavern-counter");
    expect(resolveWorldRoadAutotile("판석대로")?.slug).toBe("road-royal-flagstone");
    expect(resolveWorldRoadAutotile("레드카펫")?.slug).toBe("road-royal-red-walk");
    expect(resolveWorldWaterAutotile("활엽수림")?.slug).toBe("forest-oak-thicket");
    expect(resolveWorldWaterAutotile("심연구멍")?.slug).toBe("dungeon-abyss-chasm");
    expect(resolveWorldBiomeAutotile("다다미")?.slug).toBe("int-tatami-mat");
    expect(resolveWorldBiomeAutotile("마왕성바닥")?.slug).toBe("boss-obsidian-rift");
  });

  it("bakes 20 variable-height (3-tile & 4-tile) cliffs/walls and 12 freestanding walk-behind pillars", () => {
    const extCliffs = WORLD_CLIFF_SETS.filter((c) => c.extensibleHeight);
    expect(extCliffs).toHaveLength(20);
    for (const def of extCliffs) {
      const ts = TILESETS[def.world];
      const groupsById = new Map((ts.tileGroups ?? []).map((g) => [g.id, g]));
      const kitsById = new Map((ts.structureKits ?? []).map((k) => [k.id, k]));
      expect(groupsById.get(def.midGroupId!)?.tileIds).toHaveLength(6);
      expect(kitsById.get(def.tall3WideFacadeKitId!)?.height).toBe(3);
      expect(kitsById.get(def.tall4WideFacadeKitId!)?.height).toBe(4);
      expect(kitsById.get(def.tall3StairKitId!)?.height).toBe(3);
      expect(kitsById.get(def.tall4StairKitId!)?.height).toBe(4);
      expect(preferredWorldCliffFacadeKitId(def, 5, 3)).toBe(def.tall3WideFacadeKitId);
      expect(preferredWorldCliffFacadeKitId(def, 5, 4)).toBe(def.tall4WideFacadeKitId);
    }

    expect(WORLD_PILLAR_SETS).toHaveLength(12);
    for (const def of WORLD_PILLAR_SETS) {
      const ts = TILESETS[def.world];
      const kitsById = new Map((ts.structureKits ?? []).map((k) => [k.id, k]));
      const h3 = kitsById.get(def.h3KitId);
      const h4 = kitsById.get(def.h4KitId);
      const broken = kitsById.get(def.brokenKitId);
      expect(h3?.width).toBe(def.width);
      expect(h3?.height).toBe(3);
      expect(h4?.height).toBe(4);
      expect(broken?.height).toBe(2);
      expect(preferredWorldPillarKitId(def, 4)).toBe(def.h4KitId);
      // Base blocks feet (priority=lower), upper shaft & cap allow walk-behind (priority=upper)
      for (const tid of h3!.rows[2]!.upperTiles!) {
        expect(ts.passability[tid]).toEqual({ up: false, down: false, left: false, right: false });
        expect(ts.priority[tid]).toBe("lower");
      }
      for (const tid of [...h3!.rows[0]!.upperTiles!, ...h3!.rows[1]!.upperTiles!]) {
        expect(ts.passability[tid]).toEqual({ up: true, down: true, left: true, right: true });
        expect(ts.priority[tid]).toBe("upper");
      }
    }
    expect(resolveWorldPillarSet("대리석기둥")?.slug).toBe("pillar-palace-marble");
    expect(resolveWorldPillarSet("거대기둥")?.slug).toBe("pillar-grand-temple-2w");
  });

  it("bakes 308 modular drop-in wall feature bays across all 19 worlds (138 H=3 + 170 H=2) with spacious >=2-tile doors", () => {
    expect(WORLD_WALL_BAY_SETS).toHaveLength(308);
    const h3Bays = WORLD_WALL_BAY_SETS.filter((b) => b.height === 3);
    const h2Bays = WORLD_WALL_BAY_SETS.filter((b) => b.height === 2);
    expect(h3Bays).toHaveLength(138);
    expect(h2Bays).toHaveLength(170);

    const extCliffSlugs = new Set(WORLD_CLIFF_SETS.filter((c) => c.extensibleHeight).map((c) => c.slug));
    const coveredWalls = new Set(WORLD_WALL_BAY_SETS.map((b) => b.parentWall));
    const coveredWorlds = new Set(WORLD_WALL_BAY_SETS.map((b) => b.world));
    // Every single one of the 20 extensible H=3 cliffs/walls AND all 19 worlds have dedicated drop-in bays
    for (const slug of extCliffSlugs) {
      expect(coveredWalls.has(slug), `H=3 wall missing feature bays: ${slug}`).toBe(true);
    }
    for (const world of EXPANDED_TERRAIN_WORLD_SLUGS) {
      expect(coveredWorlds.has(world), `World missing native wall bays: ${world}`).toBe(true);
    }

    for (const def of WORLD_WALL_BAY_SETS) {
      const ts = TILESETS[def.world];
      const groupsById = new Map((ts.tileGroups ?? []).map((g) => [g.id, g]));
      const kitsById = new Map((ts.structureKits ?? []).map((k) => [k.id, k]));

      const tg = groupsById.get(def.tileGroupId);
      const kit = kitsById.get(def.bayKitId);
      expect(tg, `${def.world}: missing ${def.tileGroupId}`).toBeDefined();
      expect(tg!.tileIds).toHaveLength(def.width * def.height);
      expect(kit, `${def.world}: missing ${def.bayKitId}`).toBeDefined();
      expect(kit!.width).toBe(def.width);
      expect(kit!.height).toBe(def.height);

      // Every door bay must be at least 2 tiles wide (spacious for 24x32 RPG characters)
      if (def.bayKind === "door") {
        expect(def.width).toBeGreaterThanOrEqual(2);
      }
      for (const row of kit!.rows) {
        expect(row.tiles).toHaveLength(def.width);
        for (const tid of row.tiles) {
          expect(ts.passability[tid]).toEqual({ up: false, down: false, left: false, right: false });
          expect(ts.priority[tid]).toBe("lower");
        }
      }
    }

    expect(wallBaysForWall("int-inn-timber-wall")).toHaveLength(10);
    expect(wallBaysForWall("int-palace-marble-wall")).toHaveLength(8);
    expect(wallBaysForWall("int-cathedral-stone-wall")).toHaveLength(8);
    expect(wallBaysForWall("dungeon-stone-wall")).toHaveLength(11);
    expect(wallBaysForWall("cave-limestone-wall")).toHaveLength(9);
    expect(wallBaysForWall("int-manor-wallpaper-wall")).toHaveLength(6);
    expect(wallBaysForWall("int-gothic-wainscot-wall")).toHaveLength(6);
    expect(wallBaysForWall("int-library-wood-wall")).toHaveLength(6);
    expect(wallBaysForWall("int-modern-clinic-wall")).toHaveLength(6);
    expect(wallBaysForWall("meadow-limestone")).toHaveLength(5);
    expect(wallBaysForWall("castle-rampart")).toHaveLength(5);
    expect(wallBaysForWall("alpine-frost-cliff")).toHaveLength(5);
    expect(wallBaysForWall("jade-mountain-cliff")).toHaveLength(10);
    expect(wallBaysForWall("ishigaki-rampart")).toHaveLength(10);
    expect(wallBaysForWall("neon-megawall-cliff")).toHaveLength(10);
    expect(wallBaysForWall("mana-crystal-cliff")).toHaveLength(10);
    expect(wallBaysForWall("campus-brick-terrace")).toHaveLength(10);

    expect(resolveWorldWallBaySet("왕궁대문")?.slug).toBe("bay-palace-grand-door");
    expect(resolveWorldWallBaySet("왕좌캐노피")?.width).toBe(4);
    expect(resolveWorldWallBaySet("파이프오르간")?.width).toBe(4);
    expect(resolveWorldWallBaySet("네온전광판")?.width).toBe(4);
    expect(resolveWorldWallBaySet("함교스크린")?.width).toBe(4);
    expect(resolveWorldWallBaySet("보스방문")?.slug).toBe("bay-dungeon-boss-gate");
    expect(resolveWorldWallBaySet("황금병풍")?.slug).toBe("bay-eastern-shogun-screen");
    expect(resolveWorldWallBaySet("성문")?.slug).toBe("bay-castle-portcullis");
    expect(resolveWorldWallBaySet("교실칠판")?.slug).toBe("bay-clinic-chalkboard");
    expect(resolveWorldWallBaySet("대형책장")?.slug).toBe("bay-library-mega-bookcase");
    expect(resolveWorldWallBaySet("여관문")?.width).toBe(2);
    expect(resolveWorldWallBaySet("장지문")?.slug).toBe("bay-eastern-shoji-door");
    expect(resolveWorldWallBaySet("방폭문")?.slug).toBe("bay-sf-blast-door");
    expect(resolveWorldWallBaySet("동굴폭포")?.slug).toBe("bay-cave-waterfall-seep");
    expect(resolveWorldWallBaySet("무림산문")?.slug).toBe("bay-mu-sect-gate");
    expect(resolveWorldWallBaySet("오테몬")?.slug).toBe("bay-se-castle-gate");
    expect(resolveWorldWallBaySet("레이드게이트")?.slug).toBe("bay-hg-raid-portal");
    expect(resolveWorldWallBaySet("캠퍼스정문")?.slug).toBe("bay-mcmp-club-entrance");
  });

  it("bakes 120 transparent upper-layer wall overlays and exposes combinatorial wall composer APIs (4,700+ wall designs)", () => {
    expect(WORLD_WALL_OVERLAY_SETS).toHaveLength(120);
    const climbOverlays = WORLD_WALL_OVERLAY_SETS.filter((o) => o.climbable);
    expect(climbOverlays).toHaveLength(4);
    expect(wallOverlaysByKind("door").length).toBeGreaterThanOrEqual(18);
    expect(wallOverlaysByKind("window").length).toBeGreaterThanOrEqual(18);

    for (const def of WORLD_WALL_OVERLAY_SETS) {
      const ts = TILESETS[def.world];
      const surface = tilesetSurface(ts);
      const groupsById = new Map((ts.tileGroups ?? []).map((g) => [g.id, g]));
      const kitsById = new Map((ts.structureKits ?? []).map((k) => [k.id, k]));

      const tg = groupsById.get(def.tileGroupId);
      const kit = kitsById.get(def.overlayKitId);
      expect(tg, `${def.world}: missing ${def.tileGroupId}`).toBeDefined();
      expect(tg!.tileIds).toHaveLength(def.width * def.height);
      expect(tg!.defaultLayer).toBe("upper");
      expect(kit, `${def.world}: missing ${def.overlayKitId}`).toBeDefined();
      expect(kit!.width).toBe(def.width);
      expect(kit!.height).toBe(def.height);

      if (def.overlayKind === "door") {
        expect(def.width).toBeGreaterThanOrEqual(2);
      }
      for (const row of kit!.rows) {
        expect(row.upperTiles).toHaveLength(def.width);
        for (const tid of row.upperTiles!) {
          expect(ts.priority[tid]).toBe("lower");
          expect(ts.tileMeta?.[tid]?.defaultLayer).toBe("upper");
          if (def.climbable) {
            expect(ts.passability[tid]).toEqual({ up: true, down: true, left: true, right: true });
            expect(surface.stairs.has(tid)).toBe(true);
          } else {
            expect(ts.passability[tid]).toEqual({ up: false, down: false, left: false, right: false });
          }
        }
      }
    }

    // Combinatorial layer-pair composition & varied wall-run planner
    const pair = composeWallLayerPair("왕궁벽", "장미창");
    expect(pair).not.toBeNull();
    expect(pair!.lowerWall.slug).toBe("int-palace-marble-wall");
    expect(pair!.upperOverlay.overlayKind).toBe("window");

    const run = buildVariedWallRun("int-palace-marble-wall", 16, {
      heightTiles: 3,
      includeDoor: true,
      includeOverlays: true,
      seed: 3,
    });
    expect(run.some((s) => s.kind === "native-bay")).toBe(true);
    expect(run.some((s) => s.kind === "overlay" && s.layer === "upper")).toBe(true);
    expect(run.some((s) => s.kind === "plain")).toBe(true);

    const stats = getCombinatorialWallStats();
    expect(stats.nativeWallBayCount).toBe(308);
    expect(stats.nativeH3BayCount).toBe(138);
    expect(stats.nativeH2BayCount).toBe(170);
    expect(stats.transparentOverlayCount).toBe(120);
    expect(stats.effectiveTotalWallDesigns).toBeGreaterThanOrEqual(4000);

    // Tileset-scoped road alias disambiguation (PR #6014 review fix)
    expect(
      resolveWorldRoadAutotile("오솔길", undefined, new Set(["ph:at-road-red-clay-trail"]))?.slug,
    ).toBe("red-clay-trail");
    expect(
      resolveWorldRoadAutotile("오솔길", undefined, new Set(["bd:at-road-road-forest-trail"]))?.slug,
    ).toBe("road-forest-trail");
    expect(resolveWorldWallOverlaySet("나무사다리")?.climbable).toBe(true);

    // PR #6015 review fixes: WallOverlayKind completeness + incompatible wall/overlay height rejection
    expect(wallOverlaysByKind("art").length).toBeGreaterThan(0);
    expect(wallOverlaysByKind("hearth").length).toBeGreaterThan(0);
    expect(wallOverlaysByKind("shelf").length).toBeGreaterThan(0);
    expect(wallOverlaysByKind("tech").length).toBeGreaterThan(0);
    expect(composeWallLayerPair("harbor-seawall", "ov-door-oak-arch")).toBeNull();
    expect(composeWallLayerPair("harbor-seawall", "ov-art-clock-round")?.wallHeight).toBe(2);
    expect(buildVariedWallRun("harbor-seawall", 8, { heightTiles: 3, includeOverlays: true })).toEqual([]);
  });
});
