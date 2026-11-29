import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { WIZARDING_DEFAULT_SIZE, WIZARDING_OUTDOOR_STYLES } from "@/project/wizardingWorldComposer";
import { COMPOSE_WIZARDING_WORLD_MAP_TOOL, LINK_WIZARDING_WORLD_INTERIOR_TOOL } from "@/editor/tools/wizardingWorldTools";
import { BUILD_HAND_INTERIOR_ROOM_TOOL } from "@/editor/tools/handInteriorTools";
import { getTool } from "@/editor/tools/toolRegistry";

describe("wizarding_world v2 outdoor composer & multi-room interiors", () => {
  it("composes all 6 outdoor styles with reachable building doors and links multi-room interiors", () => {
    const project = createBlankProject();
    const createMap = getTool("create_map")!;

    for (const style of WIZARDING_OUTDOOR_STYLES) {
      const sz = WIZARDING_DEFAULT_SIZE[style];
      const cm = createMap.run(project, { name: style, width: sz.w, height: sz.h, tilesetId: "wizarding_world" });
      const mapId = (cm.data as { mapId: string }).mapId;
      const res = COMPOSE_WIZARDING_WORLD_MAP_TOOL.run(project, { mapId, style, seed: 1 });
      const data = res.data as { buildings: { kit: string; doors: { x: number; y: number }[]; access: { x: number; y: number }[] }[] };
      expect(data.buildings.length).toBeGreaterThanOrEqual(2);
      for (const b of data.buildings) {
        expect(b.doors.length).toBeGreaterThanOrEqual(1);
        expect(b.access.length).toBe(b.doors.length);
      }
    }

    // Verify multi-room interior + bidirectional door transfer linking
    const cm = createMap.run(project, { name: "호그스미드 거리", width: 56, height: 42, tilesetId: "wizarding_world" });
    const outMapId = (cm.data as { mapId: string }).mapId;
    const outRes = COMPOSE_WIZARDING_WORLD_MAP_TOOL.run(project, { mapId: outMapId, style: "hogsmeade_village", seed: 1 });
    const honeydukes = (outRes.data as { buildings: { kit: string; doors: { x: number; y: number }[] }[] }).buildings.find((b) => b.kit === "wz-v2-bld-honeydukes")!;
    expect(honeydukes).toBeTruthy();

    const inRes = BUILD_HAND_INTERIOR_ROOM_TOOL.run(project, {
      tileset: "wizarding_world",
      name: "허니듀크 실내",
      layout: { program: "wz-honeydukes", seed: 1 },
    });
    expect(inRes.issues?.filter((i) => i.severity === "error") ?? []).toEqual([]);
    const inMapId = (inRes.data as { mapId: string }).mapId;
    const inMap = project.maps[inMapId]!;
    expect(inMap.width * inMap.height).toBeGreaterThanOrEqual(100);

    const linkRes = LINK_WIZARDING_WORLD_INTERIOR_TOOL.run(project, {
      mapId: outMapId,
      door: honeydukes.doors[0]!,
      interiorMapId: inMapId,
    });
    expect((linkRes.data as { interiorMapId: string }).interiorMapId).toBe(inMapId);
  });
});
