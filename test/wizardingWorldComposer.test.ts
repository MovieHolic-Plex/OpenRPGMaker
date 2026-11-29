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

  it("preserves shared-prefix sibling interiors on replace and skips interior entry cells with playerTouch transfers", () => {
    const project = createBlankProject();
    const createMap = getTool("create_map")!;

    const cmOut = createMap.run(project, { name: "호그스미드 거리", width: 56, height: 42, tilesetId: "wizarding_world" });
    const outId = (cmOut.data as { mapId: string }).mapId;
    const outRes = COMPOSE_WIZARDING_WORLD_MAP_TOOL.run(project, { mapId: outId, style: "hogsmeade_village", seed: 3 });
    const buildings = (outRes.data as { buildings: { kit: string; doors: { x: number; y: number }[] }[] }).buildings;
    const door1 = buildings[0]!.doors[0]!;
    const door2 = buildings[1]!.doors[0]!;
    const door3 = buildings[2]!.doors[0]!;

    const r1 = BUILD_HAND_INTERIOR_ROOM_TOOL.run(project, {
      tileset: "wizarding_world",
      name: "본관 홀",
      rooms: [{ id: "hall", x0: 1, y0: 1, x1: 8, y1: 6, floor: "wz-v2-in-floor-limestone", wall: "wz-v2-in-wall-castle-arch" }],
      exit: { room: "hall", width: 2 },
      exitWidth: 2,
    });
    const baseRawId = (r1.data as { mapId: string }).mapId;
    const hallId = "map_hall";
    project.maps[hallId] = { ...project.maps[baseRawId]!, id: hallId };
    delete project.maps[baseRawId];

    const r2 = BUILD_HAND_INTERIOR_ROOM_TOOL.run(project, {
      tileset: "wizarding_world",
      name: "별관 홀",
      layout: { program: "wz-honeydukes", seed: 1 },
    });
    const annexRawId = (r2.data as { mapId: string }).mapId;
    const annexId = "map_hall_annex";
    project.maps[annexId] = { ...project.maps[annexRawId]!, id: annexId };
    delete project.maps[annexRawId];

    // Authored portal with matching suffix length (e.g. ev_custom_portals_2) must NOT be misclassified as generated!
    project.maps[outId]!.events.push({
      id: "ev_custom_portals_2",
      name: "작성자 포탈",
      x: 1,
      y: 1,
      pages: [{
        id: "p1",
        conditions: {},
        graphic: { kind: "none" },
        moveType: "fixed",
        moveSpeed: 3,
        moveFrequency: 3,
        options: { walkAnime: false, stepAnime: false, directionFix: true, through: false },
        priority: "belowCharacters",
        trigger: { kind: "actionButton" },
        commands: [{ id: "c1", kind: "transfer", mode: "direct", mapId: hallId, x: 2, y: 2, direction: "retain", fade: "black" }],
      }],
    } as never);

    const firstHallLink = LINK_WIZARDING_WORLD_INTERIOR_TOOL.run(project, {
      mapId: outId,
      door: door1,
      interiorMapId: hallId,
    });
    const firstEnterTo = (firstHallLink.data as { enterTo: { x: number; y: number }; exitCells: { x: number; y: number }[] });
    expect(firstEnterTo.exitCells).toHaveLength(2);

    LINK_WIZARDING_WORLD_INTERIOR_TOOL.run(project, {
      mapId: outId,
      door: door2,
      interiorMapId: annexId,
    });

    // Place a playerTouch transfer on the first enterTo cell of map_hall so relink must pick the available second lane
    project.maps[hallId]!.events.push({
      id: "ev_custom_stair",
      name: "계단 이동",
      x: firstEnterTo.enterTo.x,
      y: firstEnterTo.enterTo.y,
      pages: [{
        id: "p1",
        conditions: {},
        graphic: { kind: "none" },
        moveType: "fixed",
        moveSpeed: 3,
        moveFrequency: 3,
        options: { walkAnime: false, stepAnime: false, directionFix: true, through: false },
        priority: "belowCharacters",
        trigger: { kind: "playerTouch" },
        commands: [{ id: "c1", kind: "transfer", mode: "direct", mapId: annexId, x: 2, y: 2, direction: "retain", fade: "black" }],
      }],
    } as never);

    const relinkHall = LINK_WIZARDING_WORLD_INTERIOR_TOOL.run(project, {
      mapId: outId,
      door: door3,
      interiorMapId: hallId,
      replace: true,
    });
    const relinkData = relinkHall.data as { enterTo: { x: number; y: number } };
    expect(relinkData.enterTo).not.toEqual(firstEnterTo.enterTo);
    // Annex entrance and authored portal on outdoor map must still exist!
    expect((project.maps[outId]!.events ?? []).some((e) => e.id === `ev_wz_in_${annexId}`)).toBe(true);
    expect((project.maps[outId]!.events ?? []).some((e) => e.id === "ev_custom_portals_2")).toBe(true);

    // Blocking every remaining candidate enterTo cell with a playerTouch transfer rejects with interior-entry-blocked
    for (const ec of firstEnterTo.exitCells) {
      project.maps[hallId]!.events.push({
        id: `ev_touch_block_${ec.x}`,
        name: "이동 발판",
        x: ec.x,
        y: ec.y - 1,
        pages: [{
          id: "p1",
          conditions: {},
          graphic: { kind: "none" },
          moveType: "fixed",
          moveSpeed: 3,
          moveFrequency: 3,
          options: { walkAnime: false, stepAnime: false, directionFix: true, through: false },
          priority: "belowCharacters",
          trigger: { kind: "playerTouch" },
          commands: [{ id: "c1", kind: "transfer", mode: "direct", mapId: annexId, x: 2, y: 2, direction: "retain", fade: "black" }],
        }],
      } as never);
    }
    expect(() =>
      LINK_WIZARDING_WORLD_INTERIOR_TOOL.run(project, {
        mapId: outId,
        door: door1,
        interiorMapId: hallId,
        replace: true,
      })).toThrow(/실내 출입구 바로 위 칸이 막혀 있다/);
  });
});
