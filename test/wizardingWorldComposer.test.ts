import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { WIZARDING_DEFAULT_SIZE, WIZARDING_MIN_SIZE, WIZARDING_OUTDOOR_STYLES } from "@/project/wizardingWorldComposer";
import { COMPOSE_WIZARDING_WORLD_MAP_TOOL, LINK_WIZARDING_WORLD_INTERIOR_TOOL } from "@/editor/tools/wizardingWorldTools";
import { BUILD_HAND_INTERIOR_ROOM_TOOL } from "@/editor/tools/handInteriorTools";
import { getTool } from "@/editor/tools/toolRegistry";

describe("wizarding_world v2 outdoor composer & multi-room interiors", () => {
  it("composes all 6 outdoor styles at default and minimum sizes, including Hogsmeade tome & joke shops", () => {
    const project = createBlankProject();
    const createMap = getTool("create_map")!;

    for (const style of WIZARDING_OUTDOOR_STYLES) {
      for (const sz of [WIZARDING_DEFAULT_SIZE[style], WIZARDING_MIN_SIZE[style]]) {
        const cm = createMap.run(project, { name: `${style}_${sz.w}x${sz.h}`, width: sz.w, height: sz.h, tilesetId: "wizarding_world" });
        const mapId = (cm.data as { mapId: string }).mapId;
        const res = COMPOSE_WIZARDING_WORLD_MAP_TOOL.run(project, { mapId, style, seed: 1 });
        const data = res.data as { buildings: { kit: string; doors: { x: number; y: number }[]; access: { x: number; y: number }[] }[] };
        expect(data.buildings.length).toBeGreaterThanOrEqual(2);
        if (style === "hogsmeade_village") {
          const kits = data.buildings.map((b) => b.kit);
          expect(kits).toContain("wz-v2-bld-tome-scroll-shop");
          expect(kits).toContain("wz-v2-bld-joke-shop");
        }
      }
    }
  });

  it("wires bidirectional interior doors without retriggering and retires old entrances on relink", () => {
    const project = createBlankProject();
    const createMap = getTool("create_map")!;

    const cmA = createMap.run(project, { name: "호그스미드 거리 A", width: 56, height: 42, tilesetId: "wizarding_world" });
    const outA = (cmA.data as { mapId: string }).mapId;
    const outResA = COMPOSE_WIZARDING_WORLD_MAP_TOOL.run(project, { mapId: outA, style: "hogsmeade_village", seed: 1 });
    const hdA = (outResA.data as { buildings: { kit: string; doors: { x: number; y: number }[] }[] }).buildings.find((b) => b.kit === "wz-v2-bld-honeydukes")!;

    const cmB = createMap.run(project, { name: "호그스미드 거리 B", width: 56, height: 42, tilesetId: "wizarding_world" });
    const outB = (cmB.data as { mapId: string }).mapId;
    const outResB = COMPOSE_WIZARDING_WORLD_MAP_TOOL.run(project, { mapId: outB, style: "hogsmeade_village", seed: 2 });
    const hdB = (outResB.data as { buildings: { kit: string; doors: { x: number; y: number }[] }[] }).buildings.find((b) => b.kit === "wz-v2-bld-honeydukes")!;

    const inRes = BUILD_HAND_INTERIOR_ROOM_TOOL.run(project, {
      tileset: "wizarding_world",
      name: "허니듀크 실내",
      layout: { program: "wz-honeydukes", seed: 1 },
    });
    expect(inRes.issues?.filter((i) => i.severity === "error") ?? []).toEqual([]);
    const inMapId = (inRes.data as { mapId: string }).mapId;

    const linkA = LINK_WIZARDING_WORLD_INTERIOR_TOOL.run(project, {
      mapId: outA,
      door: hdA.doors[0]!,
      interiorMapId: inMapId,
    });
    const linkAData = linkA.data as { access: { x: number; y: number }[]; leaveTo: { x: number; y: number } };
    expect(linkAData.access.some((a) => a.x === linkAData.leaveTo.x && a.y === linkAData.leaveTo.y)).toBe(false);

    // Relink to exterior B with replace:true -> retires old entrance on A!
    LINK_WIZARDING_WORLD_INTERIOR_TOOL.run(project, {
      mapId: outB,
      door: hdB.doors[0]!,
      interiorMapId: inMapId,
      replace: true,
    });
    expect((project.maps[outA]!.events ?? []).some((e) => e.id.startsWith(`ev_wz_in_${inMapId}`))).toBe(false);
    expect((project.maps[outB]!.events ?? []).some((e) => e.id.startsWith(`ev_wz_in_${inMapId}`))).toBe(true);
  });
});
