import { describe, expect, it } from "vitest";
import {
  GROUND_DECAL_ATLAS_HEIGHT,
  GROUND_DECAL_ATLAS_WIDTH,
  GROUND_DECAL_CATALOG,
  groundDecalsByCategory,
  resolveGroundDecal,
} from "../src/project/groundDecalCatalog";
import {
  cloneGroundDecals,
  groundDecalsSignature,
  normalizeGroundDecals,
  remapGroundDecals,
  scatterGroundDecals,
} from "../src/project/groundDecals";
import {
  GROUND_TINT_PRESETS,
  cloneGroundTintZones,
  generateGroundTintZones,
  groundTintZonesSignature,
  normalizeGroundTintZones,
  rasterizeGroundTintZones,
  remapGroundTintZones,
} from "../src/project/groundTintZones";
import {
  GROUND_PATCH_SURFACE_ATLAS_HEIGHT,
  GROUND_PATCH_SURFACE_ATLAS_WIDTH,
  GROUND_PATCH_SURFACE_CATALOG,
  cloneGroundPatches,
  groundPatchesSignature,
  normalizeGroundPatches,
  rasterizeGroundPatches,
  remapGroundPatches,
  resolveGroundPatchSurface,
  type GroundPatch,
} from "../src/project/groundPatches";
import { autotileVariantForMask } from "../src/project/defaults/autotileEngine";
import atlasBiomeInteriorTilesetJson from "../src/assets/atlasBiomeInteriorTileset.json";
import type { AutotileGroup } from "../src/project/types";

describe("B-Option Hybrid Free-Pixel Ground Decals & Aperiodic Interior Hash", () => {
  it("ships 300 valid ground decals across 8 categories inside the atlas bounds with Korean/English aliases", () => {
    expect(GROUND_DECAL_CATALOG).toHaveLength(300);
    expect(groundDecalsByCategory("meadow")).toHaveLength(38);
    expect(groundDecalsByCategory("road")).toHaveLength(38);
    expect(groundDecalsByCategory("dungeon")).toHaveLength(40);
    expect(groundDecalsByCategory("interior")).toHaveLength(40);
    expect(groundDecalsByCategory("eastern")).toHaveLength(36);
    expect(groundDecalsByCategory("wilderness")).toHaveLength(38);
    expect(groundDecalsByCategory("modern")).toHaveLength(35);
    expect(groundDecalsByCategory("scifi")).toHaveLength(35);

    const ids = new Set<string>();
    for (const d of GROUND_DECAL_CATALOG) {
      expect(ids.has(d.id)).toBe(false);
      ids.add(d.id);
      expect(d.x).toBeGreaterThanOrEqual(0);
      expect(d.y).toBeGreaterThanOrEqual(0);
      expect(d.w).toBeGreaterThanOrEqual(16);
      expect(d.h).toBeGreaterThanOrEqual(16);
      expect(d.x + d.w).toBeLessThanOrEqual(GROUND_DECAL_ATLAS_WIDTH);
      expect(d.y + d.h).toBeLessThanOrEqual(GROUND_DECAL_ATLAS_HEIGHT);
    }

    expect(resolveGroundDecal("고대석판")?.id).toBe("decal-ancient-slabs");
    expect(resolveGroundDecal("배수구")?.id).toBe("decal-floor-grate");
    expect(resolveGroundDecal("맨홀뚜껑")?.id).toBe("decal-manhole-cover");
    expect(resolveGroundDecal("빗물웅덩이")?.id).toBe("decal-rain-puddle");
    expect(resolveGroundDecal("모래물결")?.id).toBe("decal-sand-ripples");
    expect(resolveGroundDecal("와인자국")?.id).toBe("decal-spilled-wine");
    expect(resolveGroundDecal("가레산스이")?.id).toBe("decal-zen-sand-waves");
    expect(resolveGroundDecal("황동톱니")?.id).toBe("decal-steampunk-gear-inlay");
  });

  it("normalizes, clones, signs, and preserves sub-tile pixel offsets across map crop/remap", () => {
    const normalized = normalizeGroundDecals(
      [
        { id: "d1", decalId: "decal-ancient-slabs", x: 37.4, y: 53.6, flipX: true, alpha: 0.85 },
        { id: "d1", decalId: "decal-floor-grate", x: 10, y: 10 }, // duplicate id dropped
        { id: "bad", decalId: "decal-floor-grate", x: 9999, y: 10 }, // out of bounds dropped
      ],
      20,
      15,
      16,
    );
    expect(normalized).toHaveLength(1);
    expect(normalized![0]).toEqual({
      id: "d1",
      decalId: "decal-ancient-slabs",
      x: 37,
      y: 54,
      flipX: true,
      alpha: 0.85,
    });

    const cloned = cloneGroundDecals(normalized!);
    expect(cloned).toEqual(normalized);
    expect(groundDecalsSignature(cloned)).toBe(groundDecalsSignature(normalized));

    // Crop map starting at cell (1, 2): cell (2, 3) + offset (5, 6) -> cell (1, 1) + offset (5, 6) = (21, 22)
    const remapped = remapGroundDecals(
      normalized!,
      20,
      10,
      10,
      (target) => {
        const sx = 1 + (target % 10);
        const sy = 2 + Math.floor(target / 10);
        return sy * 20 + sx;
      },
      16,
    );
    expect(remapped).toHaveLength(1);
    expect(remapped[0]!.x).toBe(37 - 16);
    expect(remapped[0]!.y).toBe(54 - 32);
  });

  it("scatters free-pixel decals with blue-noise breathing room while avoiding blocked cells and overlaps", () => {
    const meadow = groundDecalsByCategory("meadow");
    // Block a pond on x in [12..19], y in [2..8]
    const isEligible = (cx: number, cy: number): boolean => !(cx >= 12 && cx <= 19 && cy >= 2 && cy <= 8);
    const placed = scatterGroundDecals({
      candidates: meadow,
      x0: 0,
      y0: 0,
      x1: 20,
      y1: 12,
      isEligibleCell: isEligible,
      minSpacingPx: 44,
      seed: 42,
    });
    expect(placed.length).toBeGreaterThanOrEqual(4);
    // Must use free pixel coordinates (not all locked to multiples of 16)
    expect(placed.some((d) => d.x % 16 !== 0 || d.y % 16 !== 0)).toBe(true);
    // No decal may touch the blocked pond
    for (const d of placed) {
      const def = resolveGroundDecal(d.decalId)!;
      const c0 = Math.floor(d.x / 16);
      const r0 = Math.floor(d.y / 16);
      const c1 = Math.floor((d.x + def.w - 1) / 16);
      const r1 = Math.floor((d.y + def.h - 1) / 16);
      for (let cy = r0; cy <= r1; cy += 1) {
        for (let cx = c0; cx <= c1; cx += 1) {
          expect(isEligible(cx, cy)).toBe(true);
        }
      }
    }
  });

  it("supports aperiodic interiorMode='hash' on AutotileGroup to break 4x4 periodic wallpaper repetition", () => {
    const intPool = Array.from({ length: 16 }, (_, i) => 100 + i);
    const makeGroup = (mode: "grid" | "hash"): AutotileGroup => ({
      id: `test-${mode}`,
      name: `test-${mode}`,
      neighborhood: 8,
      memberTileIds: intPool,
      variantMap: { "255": 100 },
      interiorVariants: [intPool],
      interiorMode: mode,
    });
    const gridG = makeGroup("grid");
    const hashG = makeGroup("hash");

    // Grid mode repeats strictly every 4 cells: (x, y) === (x+4, y)
    expect(autotileVariantForMask(gridG, 255, 1, 2)).toBe(autotileVariantForMask(gridG, 255, 5, 2));
    // Hash mode is deterministic per cell, yet breaks 4-cell periodicity across a row
    expect(autotileVariantForMask(hashG, 255, 1, 2)).toBe(autotileVariantForMask(hashG, 255, 1, 2));
    const diffs = [0, 1, 2, 3, 4, 5].filter(
      (x) => autotileVariantForMask(hashG, 255, x, 2) !== autotileVariantForMask(hashG, 255, x + 4, 2),
    );
    expect(diffs.length).toBeGreaterThanOrEqual(4);
  });

  it("generates, normalizes, remaps, and rasterizes Track A macro groundTintZones deterministically", () => {
    expect(Object.keys(GROUND_TINT_PRESETS)).toHaveLength(10);
    const generated = generateGroundTintZones({
      biome: "dungeon",
      mapWidthCells: 20,
      mapHeightCells: 12,
      seed: 17,
    });
    expect(generated.length).toBeGreaterThanOrEqual(4);
    const normalized = normalizeGroundTintZones(generated, 20, 12, 16);
    expect(normalized).toHaveLength(generated.length);
    expect(groundTintZonesSignature(cloneGroundTintZones(normalized!))).toBe(groundTintZonesSignature(normalized));

    // Crop map by shifting origin (1, 1) -> every zone shifts by (-16, -16)
    const remapped = remapGroundTintZones(
      normalized!,
      20,
      18,
      10,
      (target) => {
        const sx = 1 + (target % 18);
        const sy = 1 + Math.floor(target / 18);
        return sy * 20 + sx;
      },
      16,
    );
    expect(remapped.length).toBeGreaterThanOrEqual(1);
    expect(remapped[0]!.x).toBe(normalized![0]!.x - 16);
    expect(remapped[0]!.y).toBe(normalized![0]!.y - 16);

    // Rasterize into pixel buffer and verify non-empty smooth alpha modulation
    const buf = rasterizeGroundTintZones(normalized!, 320, 192, 2);
    expect(buf.width).toBe(160);
    expect(buf.height).toBe(96);
    let nonZero = 0;
    let maxAlpha = 0;
    for (let i = 3; i < buf.data.length; i += 4) {
      const a = buf.data[i]!;
      if (a > 0) nonZero += 1;
      if (a > maxAlpha) maxAlpha = a;
    }
    expect(nonZero).toBeGreaterThan(500);
    expect(maxAlpha).toBeLessThanOrEqual(160);
  });

  it("normalizes, remaps, and rasterizes Track B organic groundPatches (paths + blobs) with 12 seamless surfaces", () => {
    expect(GROUND_PATCH_SURFACE_CATALOG).toHaveLength(12);
    expect(GROUND_PATCH_SURFACE_ATLAS_WIDTH).toBe(256);
    expect(GROUND_PATCH_SURFACE_ATLAS_HEIGHT).toBe(192);
    expect(resolveGroundPatchSurface("흙길")?.id).toBe("dirt-road");
    expect(resolveGroundPatchSurface("석판길")?.id).toBe("worn-stone");
    expect(resolveGroundPatchSurface("아스팔트")?.id).toBe("asphalt-patch");

    const raw: GroundPatch[] = [
      {
        kind: "path",
        id: "trail_1",
        surfaceId: "dirt-road",
        points: [{ x: 112, y: 0 }, { x: 118, y: 64 }, { x: 96, y: 144 }],
        width: 20,
        seed: 3,
      },
      {
        kind: "blob",
        id: "plaza_1",
        surfaceId: "cobble-walk",
        x: 64,
        y: 80,
        rx: 34,
        ry: 24,
        seed: 9,
      },
    ];
    const norm = normalizeGroundPatches(raw, 15, 9, 16)!;
    expect(norm).toHaveLength(2);
    expect(groundPatchesSignature(cloneGroundPatches(norm))).toBe(groundPatchesSignature(norm));

    const remapped = remapGroundPatches(
      norm,
      15,
      13,
      7,
      (t) => (1 + Math.floor(t / 13)) * 15 + (1 + (t % 13)),
      16,
    );
    expect(remapped).toHaveLength(2);
    expect(remapped[1]!.kind).toBe("blob");
    if (remapped[1]!.kind === "blob") {
      expect(remapped[1]!.x).toBe(64 - 16);
      expect(remapped[1]!.y).toBe(80 - 16);
    }

    // Synthetic atlas buffer verifies non-empty 1:1 rasterization
    const fakeAtlas = new Uint8ClampedArray(256 * 192 * 4).fill(200);
    const out = rasterizeGroundPatches(norm, 240, 144, fakeAtlas, 256, 192);
    expect(out.width).toBe(240);
    expect(out.height).toBe(144);
    let opaque = 0;
    for (let i = 3; i < out.data.length; i += 4) {
      if (out.data[i] === 255) opaque += 1;
    }
    expect(opaque).toBeGreaterThan(2500);
  });

  it("enables Track C interiorMode='hash' across 100+ edge-verified autotile pools in atlasBiomeInteriorTileset", () => {
    const groups = (atlasBiomeInteriorTilesetJson.autotileGroups ?? []) as unknown as AutotileGroup[];
    const hashed = groups.filter((g) => g.interiorMode === "hash");
    expect(hashed.length).toBeGreaterThanOrEqual(100);
    const sample = hashed.find((g) => g.id === "ai-at-biome-dungeon-stone-floor") ?? hashed[0]!;
    // Verify real baked group breaks strict 4-cell horizontal wallpaper repetition
    const diffs = [0, 1, 2, 3, 4, 5, 6, 7].filter(
      (x) => autotileVariantForMask(sample, 255, x, 3) !== autotileVariantForMask(sample, 255, x + 4, 3),
    );
    expect(diffs.length).toBeGreaterThanOrEqual(3);
  });
});
