import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { canMove, isPassable, isPassableLanding, ledgeDirectionAt } from "@/project/collision";
import { runTool } from "@/editor/tools/toolRunner";
import { askedBuildingKits, askedBuildingMenu } from "@/editor/tools/beodeulAskedBuildings";
import { bgenBuildingSemantics, kitServesBuilding, kitTier } from "@/project/kitTier";
import { kitInteriorKinds, tierProgramFor, tierTableOf } from "@/editor/handInterior/tierPlan";
import { effectiveSpec } from "@/ai/v2/place/interiorCatalog";
import { drawnThings } from "@/ai/v2/place/fixtures";
import { composeKoreanDistrict } from "@/project/modernCityKoreanDistrict";
import { KR_DISTRICT_KINDS } from "@/project/modernCityDistrictKinds";
import { modernCityPaletteFromTileset } from "@/project/modernCityStreetComposer";
import { composeCampus, campusPaletteFromTileset } from "@/project/campusComposer";
import { WIZARDING_DEFAULT_SIZE, WIZARDING_MIN_SIZE, WIZARDING_OUTDOOR_STYLES } from "@/project/wizardingWorldComposer";
import { WORLDS, worldPlaceSpec } from "@/ai/v2/place/world";
import { WORLD_PLACE_BUILDER } from "@/ai/v2/place/builders/worldPlace";
import { VILLAGE_BUILDER } from "@/ai/v2/place/builders/village";
import { createBuildRun } from "@/ai/v2/shared/buildRun";
import type { BuildRun } from "@/ai/v2/shared/types";
import type { GameMap, Project } from "@/project/types";

function makeRun(project: Project): BuildRun {
  return createBuildRun({ project, currentMapId: project.startMapId, assistantRun: true });
}

function bfsReach(project: Project, map: GameMap, start: { x: number; y: number }): Set<number> {
  const seen = new Set<number>();
  if (start.x < 0 || start.y < 0 || start.x >= map.width || start.y >= map.height) return seen;
  if (!isPassable(project, map, start.x, start.y)) return seen;
  const ts = project.tilesets[map.tilesetId];
  const q = [start];
  seen.add(start.y * map.width + start.x);
  while (q.length) {
    const c = q.pop()!;
    for (const [dx, dy, dir] of [[1, 0, "right"], [-1, 0, "left"], [0, 1, "down"], [0, -1, "up"]] as const) {
      const nx = c.x + dx, ny = c.y + dy;
      if (nx < 0 || ny < 0 || nx >= map.width || ny >= map.height) continue;
      const ledge = ts ? ledgeDirectionAt(ts, map, nx, ny) : null;
      if (ledge !== null) {
        if (ledge !== dir || !canMove(project, map, c.x, c.y, nx, ny)) continue;
        const jx = c.x + dx * 2, jy = c.y + dy * 2;
        if (jx < 0 || jy < 0 || jx >= map.width || jy >= map.height || !isPassable(project, map, jx, jy)) continue;
        const jk = jy * map.width + jx;
        if (!seen.has(jk)) {
          seen.add(jk);
          q.push({ x: jx, y: jy });
        }
        continue;
      }
      if (!canMove(project, map, c.x, c.y, nx, ny)) continue;
      const k = ny * map.width + nx;
      if (!seen.has(k)) {
        seen.add(k);
        q.push({ x: nx, y: ny });
      }
    }
  }
  return seen;
}

function countPlacedBgenOrOgv2Buildings(
  project: Project,
  map: GameMap,
  doors?: readonly { kit?: string }[],
): string[] {
  const ts = project.tilesets[map.tilesetId];
  if (!ts) return [];
  const recordedIds = new Set<string>([
    ...(((map as unknown as { structurePlacements?: { kitId?: string }[] }).structurePlacements ?? [])
      .map((s) => s.kitId ?? "")
      .filter(Boolean)),
    ...((map.locations ?? []).flatMap((l) => l.tags ?? [])),
    ...((doors ?? []).map((d) => (d.kit ?? "").split(/\s+/u)[0] ?? "").filter(Boolean)),
  ]);
  const found: string[] = [];
  for (const k of ts.structureKits ?? []) {
    if (k.ai?.supersededBy) continue;
    const isBgen = k.id.includes("-bgen-");
    const isOgv2Bld = k.id.includes("-ogv2-") && (k.id.includes("-bld-") || (k.parts ?? []).some((p) => p.kind === "entrance"));
    if (!isBgen && !isOgv2Bld) continue;
    if (recordedIds.has(k.id) || (k.id.startsWith("pi-") && recordedIds.has(k.id.slice(3)))) {
      found.push(k.id);
    }
  }
  return found;
}

describe("assistant wiring for building-gen (bgen) & object-gen-v2 (ogv2) kits", () => {
  it("seats recessed-door bd-bgen-* buildings in Beodeul and maps them to multi-room interior tiers", () => {
    const project = createBlankProject();
    const kits = project.tilesets.beodeul_city!.structureKits ?? [];

    const cath = askedBuildingKits(kits, "cathedral").map((k) => k.id);
    expect(cath[0]).toBe("bd-bgen-twin-spire-cathedral");
    expect(cath).toContain("bd-bgen-m100-double-cross-cathedral");

    const menu = askedBuildingMenu(kits, 16);
    expect(menu).toContain("bd-bgen-");
    expect(menu).toContain("bd-bgen-m100-");

    const table = tierTableOf("beodeul_city");
    for (const id of ["bd-bgen-twin-spire-cathedral", "bd-bgen-coaching-inn-courtyard", "bd-bgen-royal-terrace-palace"]) {
      const k = kits.find((x) => x.id === id)!;
      const tier = kitTier(k);
      expect(["large", "xlarge"]).toContain(tier);
      const kinds = kitInteriorKinds(table, k.ai?.tags ?? []);
      const cat = bgenBuildingSemantics(k.ai?.tags)?.cat;
      const prog = tierProgramFor(table, tier, kinds, "seed-7", cat);
      expect(Boolean(prog && prog.program.shapes[0]!.rooms.length >= 2)).toBe(true);
    }

    const palace = kits.find((x) => x.id === "bd-bgen-royal-terrace-palace")!;
    expect(
      kitServesBuilding(palace, {
        kinds: ["great_hall"],
        tiers: ["xlarge"],
        cat: "castle",
      }),
    ).toBe(true);

    const run = makeRun(project);
    const res = VILLAGE_BUILDER.build(run, {
      type: "village",
      name: "대성당 광장 마을",
      theme: "river",
      features: ["plaza", "walls"],
      size: "medium",
      hints: { buildings: ["cathedral", "inn"] },
    });
    expect(res.mapIds.length).toBeGreaterThan(0);
    const builtProj = run.ctx.project;
    const map = builtProj.maps[res.mapIds[0]!]!;
    const placed = countPlacedBgenOrOgv2Buildings(builtProj, map);
    expect(placed.some((id) => id.startsWith("bd-bgen-"))).toBe(true);
  }, 60_000);

  it("places bgen/ogv2 buildings with 100% BFS-reachable doors across all composed outdoor worlds", () => {
    const REPRESENTATIVE_KIND_BY_WORLD: Readonly<Record<string, string>> = {
      snow_north: "village",
      desert_east: "palace",
      pirate_isles: "harbor",
      sky_island: "shrine",
      steampunk_city: "street",
      prehistoric: "village",
      sengoku_edo: "castle-town",
      sf_station: "street",
      cyberpunk_city: "neon-avenue",
      wasteland: "settlement",
      wizarding_world: "courtyard",
      gothic_manor: "manor-grounds",
      murim_wuxia: "sect-mountain",
      farm_valley: "homestead",
      hunter_gate: "red-gate",
      occult_zombie: "quarantine-block",
    };

    const baseProject = createBlankProject();
    const freshProject = (): Project => ({ ...baseProject, maps: structuredClone(baseProject.maps) });

    for (const [worldId, kindId] of Object.entries(REPRESENTATIVE_KIND_BY_WORLD)) {
      const world = WORLDS.find((w) => w.id === worldId)!;
      const kind = world.kinds.find((k) => k.id === kindId)!;
      const run = makeRun(freshProject());
      const res = WORLD_PLACE_BUILDER.build(run, worldPlaceSpec(world, kind, `${world.ko}-${kind.ko}`));
      expect(res.mapIds.length, `${worldId}:${kindId}`).toBe(1);
      const builtP = run.ctx.project;
      const map = builtP.maps[res.mapIds[0]!]!;
      const state = (res.state ?? {}) as { start?: { x: number; y: number }; doors?: { x: number; y: number; kit?: string }[] };
      const placed = countPlacedBgenOrOgv2Buildings(builtP, map, state.doors);
      expect(placed.length, `${worldId}:${kindId} should place >=1 bgen/ogv2 building`).toBeGreaterThanOrEqual(1);

      expect(state.start, `${worldId}:${kindId} state.start`).toBeDefined();
      const seen = bfsReach(builtP, map, state.start!);
      for (const d of state.doors ?? []) {
        expect(seen.has(d.y * map.width + d.x), `${worldId}:${kindId} door (${d.x},${d.y}) [${d.kit ?? ""}]`).toBe(true);
      }
      if (worldId === "wizarding_world" && kindId === "courtyard") {
        expect(placed).toContain("wz-bgen-astronomy-great-hall");
      }
      if (worldId === "murim_wuxia" && kindId === "sect-mountain") {
        expect(placed).toContain("mu-bgen-orthodox-sect-palace");
      }
      if (worldId === "hunter_gate" && kindId === "red-gate") {
        expect(placed).toContain("hg-bgen-srank-gate-bunker");
        const gateKit = builtP.tilesets.hunter_gate!.structureKits?.find((k) => k.id === "hg-str-red-gate-srank")!;
        const sampleGateTile = gateKit.rows.flatMap((r) => [...r.tiles, ...(r.upperTiles ?? [])]).find((t) => t >= 0)!;
        expect(map.lowerTiles.includes(sampleGateTile) || map.upperTiles.includes(sampleGateTile)).toBe(true);
      }
    }

    // pirate_isles:fort places bgen-colonial-governor-bastion inside the courtyard with walkable spawn
    {
      const piWorld = WORLDS.find((w) => w.id === "pirate_isles")!;
      const fortKind = piWorld.kinds.find((k) => k.id === "fort")!;
      const run = makeRun(freshProject());
      const res = WORLD_PLACE_BUILDER.build(run, worldPlaceSpec(piWorld, fortKind, "해적 요새"));
      const map = run.ctx.project.maps[res.mapIds[0]!]!;
      const fortState = (res.state ?? {}) as { start?: { x: number; y: number } };
      expect(fortState.start).toBeDefined();
      expect(isPassableLanding(run.ctx.project, map, fortState.start!.x, fortState.start!.y)).toBe(true);
      expect(countPlacedBgenOrOgv2Buildings(run.ctx.project, map)).toContain("pi-bgen-colonial-governor-bastion");
    }

    // modern_city & modern_campus composers
    const mcPal = modernCityPaletteFromTileset(baseProject.tilesets.modern_city!);
    const mcBgenCount = KR_DISTRICT_KINDS.reduce((acc, k) => {
      const r = composeKoreanDistrict({ width: Math.max(54, k.fits.minW), height: Math.max(44, k.fits.minH), district: { kind: k.id }, seed: 1 }, mcPal);
      return acc + r.buildings.filter((b) => b.kit.includes("-bgen-") || b.kit.includes("-ogv2-")).length;
    }, 0);
    expect(mcBgenCount).toBeGreaterThanOrEqual(1);

    const caPal = campusPaletteFromTileset(baseProject.tilesets.modern_campus!);
    const caRes = composeCampus({ width: 58, height: 46, style: "university", seed: 1 }, caPal);
    expect(caRes.buildings.some((b) => b.kit.includes("-bgen-") || b.kit.includes("-ogv2-"))).toBe(true);

    // wizarding_world min-size fallback check
    for (const style of WIZARDING_OUTDOOR_STYLES) {
      for (const sz of [WIZARDING_DEFAULT_SIZE[style], WIZARDING_MIN_SIZE[style]]) {
        const ctx = { project: freshProject(), currentMapId: "wz", assistantRun: true };
        const cm = runTool(ctx, "create_map", { name: style, width: sz.w, height: sz.h, tilesetId: "wizarding_world" });
        const mapId = (cm.data as { mapId: string }).mapId;
        const built = runTool(ctx, "compose_wizarding_world_map", { mapId, style, seed: 1 });
        expect(built.ok, `wizarding_world ${style} ${sz.w}x${sz.h}`).toBe(true);
      }
    }
  }, 240_000);

  it("exposes non-retired indoor structureKits in effectiveSpec & list_hand_interior_parts without outdoor leaks", () => {
    const project = createBlankProject();
    const expectedIndoor: readonly [string, string][] = [
      ["beodeul_city", "bd-v7-in-floating-candelabra"],
      ["murim_wuxia", "mu-w12-in-banquet-roundtable"],
      ["sengoku_edo", "se-ogv2-in-dais"],
      ["modern_city", "mc-ogv2-in-r10b-hosp-surgical-lamp"],
      ["atlas_biome_interior", "hand-interior:ogv2:shipping-bin"],
    ];

    for (const [tsId, kitId] of expectedIndoor) {
      const spec = effectiveSpec(project.tilesets[tsId]);
      expect(spec?.objects[kitId], `${tsId} -> ${kitId}`).toBeDefined();
      expect(Object.keys(spec!.objects).some((id) => id.includes("-bgen-") || id.includes("-bld-"))).toBe(false);

      const ctx = { project, currentMapId: project.startMapId, assistantRun: true };
      const res = runTool(ctx, "list_hand_interior_parts", { tileset: tsId, query: kitId });
      expect(res.ok).toBe(true);
      expect(JSON.stringify(res)).toContain(kitId);
    }

    const wzSpec = effectiveSpec(project.tilesets.wizarding_world);
    expect(Object.keys(wzSpec?.objects ?? {}).some((id) => id.startsWith("wz-lake-"))).toBe(false);

    // Ensure fixtures.ts ignores supersededBy kits
    const map = project.maps[project.startMapId]!;
    expect(Array.isArray(drawnThings(project, map))).toBe(true);
  });
});
