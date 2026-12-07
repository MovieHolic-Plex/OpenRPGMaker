// 키워드 기반 16종 8방 47-블롭 길·도로 오토타일 + lay_path + compose_modern_city_street({ condition }) 검증.
import { describe, expect, it } from "vitest";
import { runTool } from "@/editor/tools";
import type { ToolContext } from "@/editor/tools/types";
import { isPassable } from "@/project/collision";
import { MODERN_CITY_ID, createModernCityTileset } from "@/project/defaults/modernCity";
import { MODERN_ROAD_AUTOTILES, resolveModernRoadCondition } from "@/project/modernCityRoadAutotiles";
import { tilesetSurface } from "@/project/tilesetSurface";
import type { GameMap, Project } from "@/project/types";
import { freshBlankProject as createBlankProject } from "./support/blankProject";

const ts = createModernCityTileset();
const baseProject = createBlankProject() as Project;

function freshModernProject(mapId: string, width = 60, height = 48, fillTile = 0): Project {
  const map: GameMap = {
    id: mapId as GameMap["id"],
    name: mapId,
    width,
    height,
    tileSize: 16,
    tilesetId: MODERN_CITY_ID,
    lowerTiles: Array(width * height).fill(fillTile),
    upperTiles: Array(width * height).fill(-1),
    events: [],
    locations: [],
  };
  return { ...baseProject, maps: { ...baseProject.maps, [mapId]: map } };
}

describe("modernCityRoadAutotiles catalog & resolver", () => {
  it("resolves all 16 road autotile slugs and Korean/English genre & damage keywords", () => {
    expect(MODERN_ROAD_AUTOTILES).toHaveLength(16);
    for (const def of MODERN_ROAD_AUTOTILES) {
      expect(resolveModernRoadCondition(def.slug)?.slug).toBe(def.slug);
      expect(resolveModernRoadCondition(def.autotileId)?.slug).toBe(def.slug);
      expect(resolveModernRoadCondition(def.ko)?.slug).toBe(def.slug);
    }
    const cases: readonly [string, string][] = [
      ["노면 파손", "damaged"],
      ["포트홀", "damaged"],
      ["아포칼립스", "apocalypse"],
      ["좀비랜드", "zombieland"],
      ["배드랜드", "badlands"],
      ["중세시대", "medieval-cobble"],
      ["마차길", "medieval-dirt"],
      ["고대 유적", "ancient-ruin"],
      ["조선 박석길", "east-asian"],
      ["사막길", "desert-sand"],
      ["사이버펑크", "cyber-metal"],
      ["비오는 밤", "wet-neon"],
      ["눈길", "snow"],
      ["판자길", "boardwalk"],
      ["농로", "gravel"],
      ["화산 용암길", "lava-ash"],
      ["자유도로", "urban-asphalt"],
    ];
    for (const [kw, expected] of cases) {
      expect(resolveModernRoadCondition(kw)?.slug, kw).toBe(expected);
    }
    expect(resolveModernRoadCondition("unknown_space_cheese")).toBeUndefined();
  });

  it("ships all 16 8-way 47-blob road autotiles with 4x4 interiorVariants and tilesetSurface entries", () => {
    const atById = new Map((ts.autotileGroups ?? []).map((a) => [a.id, a]));
    const tgById = new Map((ts.tileGroups ?? []).map((g) => [g.id, g]));
    const layMaterials = tilesetSurface(ts).lay;

    for (const def of MODERN_ROAD_AUTOTILES) {
      const at = atById.get(def.autotileId);
      expect(at, `missing autotileGroup ${def.autotileId}`).toBeDefined();
      expect(at!.neighborhood).toBe(8);
      expect(Object.keys(at!.variantMap)).toHaveLength(256);
      expect(at!.interiorVariants?.[0]).toHaveLength(16);
      expect(at!.memberTileIds.length).toBeGreaterThanOrEqual(51);

      const tg = tgById.get(def.tileGroupId);
      expect(tg, `missing tileGroup ${def.tileGroupId}`).toBeDefined();
      expect(tg!.role).toBe("terrain");

      const outer = tgById.get(def.outerGroupId);
      expect(outer?.tileIds.length ?? 0, `missing outer tileGroup ${def.outerGroupId}`).toBeGreaterThanOrEqual(1);

      expect(
        layMaterials.some((entry) => entry.material.includes(def.ko) && entry.tiles.has(at!.variantMap["255"]!)),
        `tilesetSurface missing ${def.autotileId}`,
      ).toBe(true);
    }
  });
});

describe("lay_path & compose_modern_city_street road conditions", () => {
  it("paints winding 8-way 47-blob paths via lay_path for damaged, apocalypse, zombieland, badlands, and medieval keywords", () => {
    const samples: readonly [string, string][] = [
      ["노면 파손", "mc-at-road-damaged"],
      ["아포칼립스", "mc-at-road-apocalypse"],
      ["좀비랜드", "mc-at-road-zombieland"],
      ["배드랜드", "mc-at-road-badlands"],
      ["중세시대", "mc-at-road-medieval-cobble"],
      ["중세 마차 흙길", "mc-at-road-medieval-dirt"],
      ["사이버펑크", "mc-at-road-cyber-metal"],
      ["화산 용암길", "mc-at-road-lava-ash"],
    ];
    for (const [material, expectedAtId] of samples) {
      const mapId = `path_${expectedAtId}`;
      const def = MODERN_ROAD_AUTOTILES.find((d) => d.autotileId === expectedAtId)!;
      const outerTid = (ts.tileGroups ?? []).find((g) => g.id === def.outerGroupId)?.tileIds[0] ?? 0;
      const project = freshModernProject(mapId, 32, 24, outerTid);
      const ctx: ToolContext = { project, currentMapId: mapId };
      const res = runTool(ctx, "lay_path", {
        mapId,
        material,
        points: [{ x: 3, y: 5 }, { x: 16, y: 5 }, { x: 16, y: 17 }, { x: 27, y: 17 }],
        naturalness: 0.4,
        seed: 7,
      });
      expect(res.ok, `${material}: ${res.summary}`).toBe(true);
      const data = res.data as { pathCells: number; reshaped: number };
      expect(data.pathCells).toBeGreaterThan(20);
      expect(data.reshaped).toBeGreaterThan(10);

      const at = (ts.autotileGroups ?? []).find((a) => a.id === expectedAtId)!;
      const memberSet = new Set(at.memberTileIds);
      const builtMap = ctx.project.maps[mapId]!;
      expect(builtMap.lowerTiles.some((t) => memberSet.has(t)), `${material} tiles painted`).toBe(true);
    }
  });

  it("composes regional modern streets with damaged/apocalypse/zombieland/badlands/snow conditions cleanly", () => {
    const combos: readonly { region: string; condition: string; slug: string; noTraffic: boolean }[] = [
      { region: "us", condition: "좀비랜드", slug: "zombieland", noTraffic: true },
      { region: "eu", condition: "아포칼립스", slug: "apocalypse", noTraffic: true },
      { region: "kr", condition: "노면 파손", slug: "damaged", noTraffic: false },
      { region: "af", condition: "배드랜드", slug: "badlands", noTraffic: true },
      { region: "jp", condition: "눈길", slug: "snow", noTraffic: false },
    ];
    for (const c of combos) {
      const mapId = `cond_${c.region}_${c.slug}`;
      const project = freshModernProject(mapId, 60, 48);
      const ctx: ToolContext = { project, currentMapId: mapId };
      const res = runTool(ctx, "compose_modern_city_street", {
        mapId,
        region: c.region,
        condition: c.condition,
        seed: 5,
        replace: true,
      });
      expect(res.ok, `${c.region}/${c.condition}: ${res.summary}`).toBe(true);
      const data = res.data as {
        region: { id: string } | null;
        condition: { id: string } | null;
        transitRoutes: number;
        buildings: { doors: { x: number; y: number }[]; access: { x: number; y: number }[] }[];
      };
      expect(data.region?.id).toBe(c.region);
      expect(data.condition?.id).toBe(c.slug);
      if (c.noTraffic) expect(data.transitRoutes).toBe(0);
      else expect(data.transitRoutes).toBeGreaterThan(0);

      const builtMap = ctx.project.maps[mapId]!;
      const at = (ts.autotileGroups ?? []).find((a) => a.id === `mc-at-road-${c.slug}`)!;
      const memberSet = new Set(at.memberTileIds);
      expect(builtMap.lowerTiles.some((t) => memberSet.has(t)), `${c.slug} road tiles applied`).toBe(true);
      for (const b of data.buildings) {
        for (const d of b.doors) expect(isPassable(ctx.project, builtMap, d.x, d.y)).toBe(false);
        for (const a of b.access) expect(isPassable(ctx.project, builtMap, a.x, a.y)).toBe(true);
      }
    }

    // Rejects unknown condition cleanly
    const badProj = freshModernProject("bad_cond", 60, 48);
    const bad = runTool({ project: badProj, currentMapId: "bad_cond" }, "compose_modern_city_street", {
      mapId: "bad_cond",
      condition: "unknown_banana_road",
      replace: true,
    });
    expect(bad.ok).toBe(false);
  }, 60_000);
});
