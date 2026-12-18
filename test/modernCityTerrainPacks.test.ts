import { describe, expect, it } from "vitest";
import modernCityTileset from "../src/assets/modernCityTileset.json";
import {
  MODERN_BIOME_AUTOTILES,
  MODERN_CLIFF_SETS,
  MODERN_CONDITION_PROPS,
  MODERN_FENCE_AUTOTILES,
  MODERN_TRACK_AUTOTILES,
  MODERN_WATER_AUTOTILES,
  conditionPropsForRoadSlug,
  preferredModernCliffFacadeKitId,
  resolveModernBiomeAutotile,
  resolveModernCliffSet,
  resolveModernConditionProp,
  resolveModernFenceAutotile,
  resolveModernTrackAutotile,
  resolveModernWaterAutotile,
} from "../src/project/modernCityTerrainPacks";
import { composeModernCityStreet, modernCityPaletteFromTileset } from "../src/project/modernCityStreetComposer";
import { tilesetSurface } from "../src/project/tilesetSurface";
import type { TilesetDef } from "../src/project/types";

const ts = modernCityTileset as unknown as TilesetDef;
const autotilesById = new Map((ts.autotileGroups ?? []).map((g) => [g.id, g]));
const groupsById = new Map((ts.tileGroups ?? []).map((g) => [g.id, g]));
const kitsById = new Map((ts.structureKits ?? []).map((k) => [k.id, k]));

describe("modern_city object-gen-v2 terrain expansion packs A-D", () => {
  it("bakes all 10 Pack A water 8-way 47-blob autotiles with passability & outer banks", () => {
    expect(MODERN_WATER_AUTOTILES).toHaveLength(10);
    for (const def of MODERN_WATER_AUTOTILES) {
      const at = autotilesById.get(def.autotileId);
      expect(at, `missing autotile ${def.autotileId}`).toBeDefined();
      expect(at!.neighborhood).toBe(8);
      expect(at!.layer).toBe("lower");
      expect(Object.keys(at!.variantMap)).toHaveLength(256);
      expect(at!.interiorVariants?.[0]).toHaveLength(16);

      const tg = groupsById.get(def.tileGroupId);
      expect(tg, `missing tileGroup ${def.tileGroupId}`).toBeDefined();
      expect(tg!.tileIds.length).toBeGreaterThanOrEqual(51);

      const outerTg = groupsById.get(def.outerGroupId);
      expect(outerTg, `missing outerGroup ${def.outerGroupId}`).toBeDefined();
      expect(outerTg!.tileIds).toHaveLength(1);

      const sampleTid = at!.variantMap["255"];
      const pf = ts.passability[sampleTid];
      expect(pf.up).toBe(def.passable);
      expect(pf.down).toBe(def.passable);
      expect(pf.left).toBe(def.passable);
      expect(pf.right).toBe(def.passable);
    }
  });

  it("bakes all 12 Pack B fence & barricade 4-way 16-mask upper-layer solid autotiles", () => {
    expect(MODERN_FENCE_AUTOTILES).toHaveLength(12);
    for (const def of MODERN_FENCE_AUTOTILES) {
      const at = autotilesById.get(def.autotileId);
      expect(at, `missing fence autotile ${def.autotileId}`).toBeDefined();
      expect(at!.neighborhood).toBe(4);
      expect(at!.layer).toBe("upper");
      expect(Object.keys(at!.variantMap)).toHaveLength(16);

      const tg = groupsById.get(def.tileGroupId);
      expect(tg, `missing fence tileGroup ${def.tileGroupId}`).toBeDefined();
      expect(tg!.defaultLayer).toBe("upper");
      expect(tg!.tileIds).toHaveLength(16);

      for (const tid of at!.memberTileIds) {
        const pf = ts.passability[tid];
        expect(pf.up || pf.down || pf.left || pf.right).toBe(false);
        expect(ts.priority[tid]).toBe("lower");
      }
    }
  });

  it("bakes all 8 Pack C cliff, retaining wall & walkable stair sets with section kits", () => {
    expect(MODERN_CLIFF_SETS).toHaveLength(8);
    const surface = tilesetSurface(ts);
    for (const def of MODERN_CLIFF_SETS) {
      const cg = groupsById.get(def.cliffGroupId);
      const vg = groupsById.get(def.variantGroupId);
      const sg = groupsById.get(def.stairGroupId);
      const fk = kitsById.get(def.facadeKitId);
      const wfk = kitsById.get(def.wideFacadeKitId);
      const sk = kitsById.get(def.stairKitId);

      expect(cg, `missing cliff group ${def.cliffGroupId}`).toBeDefined();
      expect(cg!.tileIds).toHaveLength(14);
      expect(vg, `missing cliff variant group ${def.variantGroupId}`).toBeDefined();
      expect(vg!.tileIds).toHaveLength(6);
      expect(sg, `missing stair group ${def.stairGroupId}`).toBeDefined();
      expect(sg!.tileIds).toHaveLength(2);

      expect(fk, `missing facade kit ${def.facadeKitId}`).toBeDefined();
      expect(fk!.width).toBe(3);
      expect(fk!.height).toBe(2);
      expect(wfk, `missing wide 5x2 facade kit ${def.wideFacadeKitId}`).toBeDefined();
      expect(wfk!.width).toBe(5);
      expect(wfk!.height).toBe(2);
      expect(preferredModernCliffFacadeKitId(def, 5)).toBe(def.wideFacadeKitId);
      expect(preferredModernCliffFacadeKitId(def, 3)).toBe(def.facadeKitId);
      expect(sk, `missing stair kit ${def.stairKitId}`).toBeDefined();
      expect(sk!.width).toBe(1);
      expect(sk!.height).toBe(2);

      // 5x2 wide facade must use 3 distinct middle columns (48x32 non-repeating face)
      for (const row of wfk!.rows) {
        expect(row.tiles).toHaveLength(5);
        expect(new Set([row.tiles[1], row.tiles[2], row.tiles[3]]).size).toBe(3);
        for (const tid of row.tiles) {
          expect(ts.passability[tid]).toEqual({ up: false, down: false, left: false, right: false });
          expect(surface.stairs.has(tid)).toBe(false);
        }
      }

      // Walkable stairs must be passable & detected by tilesetSurface.stairs
      for (const tid of sg!.tileIds) {
        const pf = ts.passability[tid];
        expect(pf).toEqual({ up: true, down: true, left: true, right: true });
        expect(surface.stairs.has(tid)).toBe(true);
      }
      // Solid cliff faces must block movement and NOT be misclassified as stairs
      for (const row of fk!.rows) {
        for (const tid of row.tiles) {
          expect(ts.passability[tid]).toEqual({ up: false, down: false, left: false, right: false });
          expect(surface.stairs.has(tid)).toBe(false);
        }
      }
      // Top-rim tiles must allow stepping south onto adjacent walkable stairs
      const faceSet = new Set(fk!.rows.flatMap((r) => r.tiles));
      for (const tid of cg!.tileIds) {
        if (!faceSet.has(tid)) {
          expect(ts.passability[tid].down).toBe(true);
        }
      }
    }
  });

  it("bakes all 6 Pack D rail, drain & conduit 4-way 16-mask upper-layer walkable autotiles", () => {
    expect(MODERN_TRACK_AUTOTILES).toHaveLength(6);
    for (const def of MODERN_TRACK_AUTOTILES) {
      const at = autotilesById.get(def.autotileId);
      expect(at, `missing track autotile ${def.autotileId}`).toBeDefined();
      expect(at!.neighborhood).toBe(4);
      expect(at!.layer).toBe("upper");
      expect(Object.keys(at!.variantMap)).toHaveLength(16);

      const tg = groupsById.get(def.tileGroupId);
      expect(tg, `missing track tileGroup ${def.tileGroupId}`).toBeDefined();
      expect(tg!.defaultLayer).toBe("upper");
      expect(tg!.tileIds).toHaveLength(16);

      for (const tid of at!.memberTileIds) {
        expect(ts.passability[tid]).toEqual({ up: true, down: true, left: true, right: true });
        expect(ts.priority[tid]).toBe("lower");
      }
    }
  });

  it("resolves Korean and English natural-language aliases across Packs A-D", () => {
    expect(resolveModernWaterAutotile("용암")?.slug).toBe("molten-lava");
    expect(resolveModernWaterAutotile("독늪")?.slug).toBe("toxic-sludge");
    expect(resolveModernWaterAutotile("빙판")?.passable).toBe(true);
    expect(resolveModernWaterAutotile("Frozen Ice Lake")?.slug).toBe("frozen-lake");
    expect(resolveModernWaterAutotile("Frozen Ice Lake")?.passable).toBe(true);
    expect(resolveModernFenceAutotile("모래주머니")?.slug).toBe("sandbag-barricade");
    expect(resolveModernFenceAutotile("한옥담")?.slug).toBe("hanok-wall");
    expect(resolveModernCliffSet("바위절벽")?.slug).toBe("grass-cliff");
    expect(resolveModernCliffSet("방파제")?.slug).toBe("seawall-quay");
    expect(resolveModernTrackAutotile("폐선로")?.slug).toBe("rail-rusted");
    expect(resolveModernTrackAutotile("녹슨 폐선로")?.slug).toBe("rail-rusted");
    expect(resolveModernTrackAutotile("그레이팅")?.slug).toBe("drain-grate");
    expect(resolveModernBiomeAutotile("다다미")?.slug).toBe("tatami-mat");
    expect(resolveModernBiomeAutotile("레드카펫")?.slug).toBe("red-carpet");
    expect(resolveModernConditionProp("폐차")?.slug).toBe("wreck-sedan-ew");
    expect(resolveModernConditionProp("눈사람")?.slug).toBe("snowman");
  });

  it("bakes all 12 Pack E biome & indoor 8-way 47-blob autotiles", () => {
    expect(MODERN_BIOME_AUTOTILES).toHaveLength(12);
    for (const def of MODERN_BIOME_AUTOTILES) {
      const at = autotilesById.get(def.autotileId);
      expect(at, `missing biome autotile ${def.autotileId}`).toBeDefined();
      expect(at!.neighborhood).toBe(8);
      expect(at!.layer).toBe("lower");
      expect(Object.keys(at!.variantMap)).toHaveLength(256);
      expect(at!.interiorVariants?.[0]).toHaveLength(16);

      const tg = groupsById.get(def.tileGroupId);
      const outerTg = groupsById.get(def.outerGroupId);
      expect(tg, `missing biome group ${def.tileGroupId}`).toBeDefined();
      expect(outerTg, `missing biome outer ${def.outerGroupId}`).toBeDefined();
      expect(ts.passability[at!.variantMap["255"]]).toEqual({ up: true, down: true, left: true, right: true });
    }
  });

  it("bakes all 40 Pack F multi-tile 3/4 condition prop kits with solid footprint & overhang priority", () => {
    expect(MODERN_CONDITION_PROPS).toHaveLength(40);
    for (const def of MODERN_CONDITION_PROPS) {
      const kit = kitsById.get(def.kitId);
      expect(kit, `missing condition prop kit ${def.kitId}`).toBeDefined();
      expect(kit!.width).toBe(def.w);
      expect(kit!.height).toBe(def.h);
      expect(kit!.rows).toHaveLength(def.h);
      for (let r = 0; r < def.h; r++) {
        const isSolid = def.solidRows > 0 && r >= def.h - def.solidRows;
        for (const tid of kit!.rows[r]!.upperTiles ?? []) {
          if (tid < 0) continue;
          if (isSolid) {
            expect(ts.passability[tid]).toEqual({ up: false, down: false, left: false, right: false });
            expect(ts.priority[tid]).toBe("lower");
          } else {
            expect(ts.passability[tid]).toEqual({ up: true, down: true, left: true, right: true });
            expect(ts.priority[tid]).toBe(def.solidRows === 0 ? "lower" : "upper");
          }
        }
      }
    }
    for (const theme of ["apocalypse", "badlands", "snow", "wet-neon", "medieval"]) {
      expect(groupsById.get(`mc:prop-cond-${theme}`), `missing theme group ${theme}`).toBeDefined();
    }
  });

  it("places Pack F condition streetscape props automatically in composeModernCityStreet({ condition })", () => {
    const pal = modernCityPaletteFromTileset(ts);
    for (const cond of ["zombieland", "badlands", "snow", "wet-neon"] as const) {
      const out = composeModernCityStreet({ width: 60, height: 48, seed: 7, condition: cond }, pal);
      const validIds = new Set(conditionPropsForRoadSlug(cond).map((p) => p.kitId));
      expect(out.placements, `placements missing for condition=${cond}`).toBeDefined();
      const condPlacements = (out.placements ?? []).filter((p) => validIds.has(p.kitId as `mc-prop-cond-${string}`));
      expect(condPlacements.length, `expected Pack F props placed for condition=${cond}`).toBeGreaterThanOrEqual(4);
    }
  });
});
