import { beforeAll, describe, expect, it } from "vitest";
import { chipsetCatalog, effectiveSpec, resolveInteriorSpec } from "@/ai/v2/place/interiorCatalog";
import { tableParts } from "@/ai/v2/place/roomParts";
import { propsForTileset } from "@/editor/propRecommendations";
import { albumEntries, albumEntryId } from "@/editor/panels/structureKitDbSources";
import { LIST_HAND_INTERIOR_PARTS_TOOL } from "@/editor/tools/handInteriorTools";
import { existingMatches } from "@/editor/tools/objectGenTool";
import { createBlankProject } from "@/project/defaults/blankProject";
import { ensureBundledTilesets } from "@/project/defaults/defaultAssets";
import { isRetiredObject, retiredObjectIds } from "@/project/retiredObjects";
import type { Project, TilesetDef } from "@/project/types";

function bundledProject(): Project {
  const project = createBlankProject();
  ensureBundledTilesets(project);
  return project;
}

describe("retired objects", () => {
  let project: Project;
  let tilesets: Record<string, TilesetDef>;
  beforeAll(() => {
    project = bundledProject();
    tilesets = project.tilesets;
  });

  it("names only objects that still exist in their bundled tileset", () => {
    const stale: string[] = [];
    for (const [tilesetId, ids] of retiredObjectIds()) {
      const kits = new Set((tilesets[tilesetId]?.structureKits ?? []).map((kit) => kit.id));
      for (const id of ids) if (!kits.has(id)) stale.push(`${tilesetId}:${id}`);
    }
    expect(stale).toEqual([]);
  });

  it("drops a retired kit from the object search, album and assistant dictionary but keeps its definition", () => {
    const gyms = tilesets["monster_gyms"]!;
    const leaderMat = "mk-monster-gyms-g_leader_mat";
    expect(isRetiredObject(gyms.id, leaderMat)).toBe(true);
    expect(gyms.structureKits?.some((kit) => kit.id === leaderMat)).toBe(true);
    expect(propsForTileset(gyms).map((choice) => choice.id)).not.toContain(leaderMat);
    expect(albumEntries(gyms).map(albumEntryId)).not.toContain(leaderMat);
    expect(propsForTileset(gyms).map((choice) => choice.id)).toContain("mk-monster-gyms-g_bigrock");

    const unlisted: TilesetDef = { ...gyms, id: "unlisted_copy_of_monster_gyms" };
    expect(propsForTileset(unlisted).map((choice) => choice.id)).toContain(leaderMat);
    expect(albumEntries(unlisted).map(albumEntryId)).toContain(leaderMat);
  });

  it("blocks retired interior parts from handInterior discovery while keeping upgraded pieces and build specs", () => {
    const jp = tilesets["jp_city"]!;
    expect(isRetiredObject("jp_city", "jp-in-fd-beer-crates")).toBe(true);

    // Explicit build spec retains retired entries for existing saves/templates.
    expect(effectiveSpec(jp)?.objects["fd-beer-crates"]).toBeDefined();

    // Discovery/recommendation surfaces drop retired-only legacy pieces (fd-beer-crates)
    // while surfacing their baked Carbon Medium gold-v2 replacement (jp-ogv2-in-fd-beer-crates)
    // and preserving in-place Carbon/ogv2-upgraded pieces (am-crane).
    const listedBeer = LIST_HAND_INTERIOR_PARTS_TOOL.run(project, { tileset: "jp_city", query: "fd-beer-crates" });
    const listedBeerIds = ((listedBeer.data as { objects?: { id: string }[] }).objects ?? []).map((o) => o.id);
    expect(listedBeerIds).not.toContain("fd-beer-crates");
    expect(listedBeerIds).toContain("jp-ogv2-in-fd-beer-crates");

    const listedCrane = LIST_HAND_INTERIOR_PARTS_TOOL.run(project, { tileset: "jp_city", query: "am-crane" });
    expect(((listedCrane.data as { objects?: { id: string }[] }).objects ?? []).map((o) => o.id)).toContain("am-crane");

    const resolved = resolveInteriorSpec(project, { tileset: "jp_city" });
    expect(resolved?.spec.objects["fd-beer-crates"]).toBeUndefined();
    expect(resolved?.spec.objects["jp-ogv2-in-fd-beer-crates"]).toBeDefined();
    expect(resolved?.spec.objects["am-crane"]).toBeDefined();

    const card = chipsetCatalog(jp, "이자카야") ?? "";
    expect(card).not.toMatch(/(?:^|[^a-z0-9-])fd-beer-crates\b/);
    expect(card).toContain("jp-ogv2-in-fd-beer-crates");
    expect(card).toContain("am-crane");

    const tParts = tableParts(jp, effectiveSpec(jp)!, "이자카야", "맥주 상자");
    expect((tParts.items as string[]).some((line) => line.startsWith("fd-beer-crates |"))).toBe(false);
    expect((tParts.items as string[]).some((line) => line.startsWith("jp-ogv2-in-fd-beer-crates |"))).toBe(true);

    const beerMatches = existingMatches(project, jp, "맥주 상자").map((m) => m.id);
    expect(beerMatches).not.toContain("jp-in-fd-beer-crates");
    expect(beerMatches).toContain("jp-ogv2-in-fd-beer-crates");
  });

  it("does not retire the same id in a tileset that is not listed", () => {
    expect(isRetiredObject("monster_climate", "mk-monster-gyms-g_leader_mat")).toBe(false);
    expect(isRetiredObject(undefined, "mk-monster-gyms-g_leader_mat")).toBe(false);
  });
});
