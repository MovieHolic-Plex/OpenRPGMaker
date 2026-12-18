// 전 세계 10권역 현대 건축 2,000종 카탈로그(mc-bgen-g2000-*) 거리 구성기·도구·조수 v2 빌더 검증.
import { describe, expect, it } from "vitest";
import { createBuildRun } from "@/ai/v2/shared/buildRun";
import { builderFor } from "@/ai/v2/place/builders";
import { MODERN_KR_BUILDER } from "@/ai/v2/place/builders/modernCity";
import type { PlaceSpec } from "@/ai/v2/shared/types";
import { runTool } from "@/editor/tools";
import type { ToolContext } from "@/editor/tools/types";
import { isPassable } from "@/project/collision";
import { MODERN_CITY_ID, createModernCityTileset } from "@/project/defaults/modernCity";
import { MODERN_CITY_REGIONS, resolveModernCityRegion } from "@/project/modernCityRegions";
import type { GameMap, Project } from "@/project/types";
import { freshBlankProject as createBlankProject } from "./support/blankProject";

const ts = createModernCityTileset();
const kitsById = new Map((ts.structureKits ?? []).map((k) => [k.id, k]));
const baseProject = createBlankProject() as Project;

function freshModernProject(mapId: string, width = 60, height = 48): Project {
  const map: GameMap = {
    id: mapId as GameMap["id"],
    name: mapId,
    width,
    height,
    tileSize: 16,
    tilesetId: MODERN_CITY_ID,
    lowerTiles: Array(width * height).fill(0),
    upperTiles: Array(width * height).fill(-1),
    events: [],
    locations: [],
  };
  return { ...baseProject, maps: { ...baseProject.maps, [mapId]: map } };
}

describe("modernCityRegions resolver", () => {
  it("resolves all 10 region ids, region:* prefixes, and city/country aliases", () => {
    expect(MODERN_CITY_REGIONS).toHaveLength(10);
    for (const def of MODERN_CITY_REGIONS) {
      expect(resolveModernCityRegion(def.id)?.id).toBe(def.id);
      expect(resolveModernCityRegion(`region:${def.id}`)?.id).toBe(def.id);
      expect(resolveModernCityRegion(` ${def.id.toUpperCase()} `)?.id).toBe(def.id);
    }
    const aliases: readonly [string, string][] = [
      ["도쿄", "jp"],
      ["서울", "kr"],
      ["홍콩", "cn"],
      ["뉴욕", "us"],
      ["파리", "eu"],
      ["방콕", "sea"],
      ["평양", "kp"],
      ["카이로", "af"],
      ["리우", "latam"],
      ["두바이", "global"],
    ];
    for (const [alias, id] of aliases) {
      expect(resolveModernCityRegion(alias)?.id, alias).toBe(id);
    }
    expect(resolveModernCityRegion("")).toBeUndefined();
    expect(resolveModernCityRegion("atlantis")).toBeUndefined();
  });
});

describe("compose_modern_city_street regional catalog mode", () => {
  it("ships all 2,000 global modern kits with 2-tile tall ground floors (6..15 tiles tall)", () => {
    const g2000 = (ts.structureKits ?? []).filter((k) => k.id.startsWith("mc-bgen-g2000-"));
    expect(g2000).toHaveLength(2000);
    for (const k of g2000) {
      expect(k.height, k.id).toBeGreaterThanOrEqual(6);
      expect(k.height, k.id).toBeLessThanOrEqual(15);
      const ents = (k.parts ?? []).filter((p) => p.kind === "entrance");
      expect(ents.length, k.id).toBeGreaterThan(0);
      for (const e of ents) {
        // Upper half of the 2-tile tall entrance at row h-2 must carry non-empty tile art
        const rowAbove = k.rows[k.height - 2];
        expect(rowAbove, k.id).toBeDefined();
        const hasUpperDoor = (rowAbove!.upperTiles?.[e.dx] ?? -1) >= 0 || (rowAbove!.tiles?.[e.dx] ?? -1) >= 0;
        expect(hasUpperDoor, `${k.id} missing 2-tile door art at (${e.dx},${k.height - 2})`).toBe(true);
      }
    }
  });

  it("composes reachable, deduplicated regional streets for all 10 global regions", () => {
    for (const reg of MODERN_CITY_REGIONS) {
      const mapId = `reg_${reg.id}`;
      const project = freshModernProject(mapId, 60, 48);
      const ctx: ToolContext = { project, currentMapId: mapId };
      const res = runTool(ctx, "compose_modern_city_street", { mapId, region: reg.id, seed: 7, replace: true });
      expect(res.ok, `${reg.id}: ${res.summary}`).toBe(true);
      const data = res.data as {
        region: { id: string; ko: string; en: string } | null;
        buildings: { name: string; kind: string; kit: string; doors: { x: number; y: number }[]; access: { x: number; y: number }[]; program: string | null }[];
        transitRoutes: number;
      };
      expect(data.region?.id).toBe(reg.id);
      expect(data.buildings.length).toBeGreaterThanOrEqual(4);
      expect(data.transitRoutes).toBeGreaterThan(0);

      const seenKits = new Set<string>();
      const builtMap = ctx.project.maps[mapId]!;
      for (const b of data.buildings) {
        expect(b.kit, reg.id).toMatch(/^mc-bgen-g2000-/);
        const kitDef = kitsById.get(b.kit) as { ai?: { tags?: string[] } } | undefined;
        expect(kitDef?.ai?.tags, b.kit).toContain(`region:${reg.id}`);
        expect(seenKits.has(b.kit), `${reg.id} duplicate ${b.kit}`).toBe(false);
        seenKits.add(b.kit);
        expect(b.doors.length).toBeGreaterThan(0);
        expect(b.access.length).toBeGreaterThan(0);
        for (const d of b.doors) expect(isPassable(ctx.project, builtMap, d.x, d.y), `${b.kit} door`).toBe(false);
        for (const a of b.access) expect(isPassable(ctx.project, builtMap, a.x, a.y), `${b.kit} access`).toBe(true);
      }

      const tagged = (builtMap.locations ?? []).filter((l) => l.tags?.includes(`mc-region:${reg.id}`));
      expect(tagged).toHaveLength(data.buildings.length);

      // Regional streetscape kits & ground tiles must actually be used on the composed map
      const swGroup = new Set((ts.tileGroups ?? []).find((g) => g.id === `mc:reg-${reg.id}:sidewalk`)?.tileIds ?? []);
      expect(swGroup.size, `${reg.id} sidewalk group`).toBeGreaterThanOrEqual(2);
      expect(builtMap.lowerTiles.some((t) => swGroup.has(t)), `${reg.id} map uses regional sidewalk`).toBe(true);

      const regRoadKit = kitsById.get(`mc-reg-${reg.id}-street-ew`);
      expect(regRoadKit, `${reg.id} street-ew kit`).toBeDefined();
      const regRoadTile = regRoadKit!.rows[3]!.tiles[0]!;
      expect(builtMap.lowerTiles.includes(regRoadTile), `${reg.id} map uses regional road tile`).toBe(true);
      const roadTags = ts.tileMeta?.[regRoadTile]?.tags ?? [];
      expect(roadTags, `${reg.id} road tile tags`).toContain("road");
      expect(roadTags, `${reg.id} road tile not walk`).not.toContain("walk");

      const regPlacements = (builtMap.structurePlacements ?? []).filter((p) => p.kitId.startsWith(`mc-reg-${reg.id}-`));
      expect(regPlacements.length, `${reg.id} placed regional streetscape props`).toBeGreaterThanOrEqual(8);
    }
  }, 60_000);

  it("ships complete distinct regional streetscape kits and groups for all 10 regions", () => {
    const expectedSlugs = [
      "street-ew", "street-ns", "intersection",
      "tree-a", "tree-b", "shrub", "hedge",
      "lamp", "parklamp", "fountain", "bench",
      "small-a", "small-b", "kiosk", "terrace",
    ];
    const seenRoadTiles = new Set<number>();
    for (const reg of MODERN_CITY_REGIONS) {
      for (const slug of expectedSlugs) {
        expect(kitsById.has(`mc-reg-${reg.id}-${slug}`), `missing mc-reg-${reg.id}-${slug}`).toBe(true);
      }
      for (const g of ["sidewalk", "plaza", "verge"]) {
        const grp = (ts.tileGroups ?? []).find((x) => x.id === `mc:reg-${reg.id}:${g}`);
        expect(grp?.tileIds.length ?? 0, `missing tileGroup mc:reg-${reg.id}:${g}`).toBeGreaterThanOrEqual(2);
      }
      const roadTile = kitsById.get(`mc-reg-${reg.id}-street-ew`)!.rows[3]!.tiles[0]!;
      expect(seenRoadTiles.has(roadTile), `duplicate road tile across regions for ${reg.id}`).toBe(false);
      seenRoadTiles.add(roadTile);
    }
  });

  it("accepts city aliases, regional shop keywords, landmarks, and rejects unknown regions", () => {
    const mapId = "paris_street";
    const project = freshModernProject(mapId, 60, 52);
    const ctx: ToolContext = { project, currentMapId: mapId };
    const res = runTool(ctx, "compose_modern_city_street", {
      mapId,
      region: "파리",
      shops: ["카페", "호텔"],
      landmark: "성당",
      seed: 3,
      replace: true,
    });
    expect(res.ok, res.summary).toBe(true);
    const data = res.data as { region: { id: string } | null; buildings: { kit: string }[] };
    expect(data.region?.id).toBe("eu");
    expect(data.buildings.every((b) => b.kit.startsWith("mc-bgen-g2000-"))).toBe(true);

    const bad = runTool(ctx, "compose_modern_city_street", { mapId, region: "atlantis", replace: true });
    expect(bad.ok).toBe(false);
  });

  it("preserves classic Tokyo street when region and district are omitted", () => {
    const mapId = "tokyo_legacy";
    const project = freshModernProject(mapId, 60, 48);
    const ctx: ToolContext = { project, currentMapId: mapId };
    const res = runTool(ctx, "compose_modern_city_street", { mapId, seed: 2, replace: true });
    expect(res.ok, res.summary).toBe(true);
    const data = res.data as { region: unknown; district: unknown; buildings: { kit: string }[] };
    expect(data.region).toBeNull();
    expect(data.district).toBeNull();
    expect(data.buildings.some((b) => b.kit.startsWith("mc-bgen-g2000-"))).toBe(false);
  });

  it("routes style:modern street with regional preset through MODERN_KR_BUILDER without breaking kr-modern", () => {
    const euSpec = { type: "street", name: "파리 마레 지구", style: "modern", preset: "eu", hints: { seed: 5 } } as unknown as PlaceSpec;
    expect(builderFor(euSpec)?.id).toBe(MODERN_KR_BUILDER.id);
    const project = createBlankProject();
    const built = MODERN_KR_BUILDER.build(createBuildRun({ project, currentMapId: project.startMapId }), euSpec);
    expect(built.ok, built.summary).toBe(true);
    expect(built.state).toMatchObject({ region: "eu" });
    const callArgs = built.calls.find((c) => c.tool === "compose_modern_city_street")?.args as { region?: string; district?: string } | undefined;
    expect(callArgs?.region).toBe("eu");
    expect(callArgs?.district).toBeUndefined();
  }, 60_000);
});
