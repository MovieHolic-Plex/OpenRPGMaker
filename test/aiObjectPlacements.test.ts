import { beforeEach, describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { ensureBundledTilesets } from "@/project/defaults/defaultAssets";
import { createModernCityTileset } from "@/project/defaults/modernCity";
import { collectProjectReferenceIssues } from "@/project/io/references";
import { layerTileAt } from "@/project/mapLayers";
import {
  appendAssembledStructurePlacement,
  captureStructureTiles,
  structurePlacementAt,
  structurePlacementBeforeIsWellFormed,
  structurePlacementsOf,
} from "@/project/structurePlacements";
import { store } from "@/project/store";
import { editorState } from "@/editor/editorState";
import { footprintHouseBounds, stampFootprintHouseKit } from "@/editor/houseKit";
import { resetMapEditHistory } from "@/editor/mapEditHistory";
import {
  deleteStructureObject,
  duplicateStructureObject,
  groupRegionAsStructureObject,
  moveStructureObject,
  unpackStructureObject,
} from "@/editor/structureObjectActions";
import { getTool } from "@/editor/tools";
import { BUILD_HAND_INTERIOR_ROOM_TOOL } from "@/editor/tools/handInteriorTools";
import { COMPOSE_MODERN_CITY_STREET_TOOL } from "@/editor/tools/modernCityTools";
import { SHARED_OBJECT_TOOLS } from "@/editor/tools/sharedObjectTools";
import { TILESET_OBJECT_TOOLS } from "@/editor/tools/tilesetObjectTools";
import { runToolDefinition } from "@/editor/tools/toolRunner";
import { resolveKind } from "@/ai/v2/place/builders/interiorKind";
import { purposeOf } from "@/ai/v2/place/roomPurpose";

const stampTilesetObjectTool = TILESET_OBJECT_TOOLS.find((t) => t.name === "stamp_tileset_object")!;
const stampObjectTool = SHARED_OBJECT_TOOLS.find((t) => t.name === "stamp_object")!;

function makeModernCityProject() {
  const project = createBlankProject();
  const modernTs = createModernCityTileset();
  project.tilesets[modernTs.id] = modernTs;
  return project;
}

describe("AI object placement recording (structurePlacements)", () => {
  beforeEach(() => {
    resetMapEditHistory();
  });

  it("records furniture structurePlacements in build_hand_interior_room (bank) and supports editor move/delete and AI rebuild", () => {
    const project = makeModernCityProject();
    const ctx = { project };
    const first = runToolDefinition(ctx, BUILD_HAND_INTERIOR_ROOM_TOOL, {
      tileset: "modern_city",
      name: "한솔은행 지점",
      layout: { program: "mc_bank_hall", seed: 1 },
    });
    expect(first.ok, first.summary).toBe(true);
    const mapId = String((first.data as { mapId: string }).mapId);
    const builtMap = ctx.project.maps[mapId]!;
    const placements = structurePlacementsOf(builtMap);

    expect(placements.length).toBeGreaterThanOrEqual(15);
    expect(placements.every((p) => p.source === "ai")).toBe(true);
    expect(placements.every(structurePlacementBeforeIsWellFormed)).toBe(true);
    expect(placements.some((p) => p.kitId === "mc-in-mci-teller")).toBe(true);
    expect(placements.some((p) => p.kitId === "mc-in-r11-pub-atm")).toBe(true);
    expect(placements.some((p) => p.kitId === "mc-in-r11-pub-vault-door")).toBe(true);
    expect(collectProjectReferenceIssues(ctx.project).filter((i) => i.includes("structurePlacements"))).toEqual([]);

    // 에디터 기물 모드에서 ATM 옮기기·삭제 검증
    store.replace(ctx.project);
    editorState.set({ currentMapId: mapId });
    const atm = placements.find((p) => p.kitId === "mc-in-r11-pub-atm")!;
    const moved = moveStructureObject(mapId, atm.id, 0, 1);
    expect(moved.ok, moved.message).toBe(true);
    const afterMove = structurePlacementsOf(store.getCurrent().maps[mapId]!).find((p) => p.id === atm.id)!;
    expect(afterMove.y).toBe(atm.y + 1);
    expect(afterMove.source).toBe("ai");

    const deleted = deleteStructureObject(mapId, atm.id);
    expect(deleted.ok, deleted.message).toBe(true);
    const mapAfterDelete = store.getCurrent().maps[mapId]!;
    expect(structurePlacementsOf(mapAfterDelete).some((p) => p.id === atm.id)).toBe(false);
    // 삭제된 자리의 3·4층에 잔상이 남지 않고 원래 상태로 복원됨
    const footIdx = (afterMove.y + afterMove.h - 1) * mapAfterDelete.width + afterMove.x;
    expect(mapAfterDelete.upperTiles[footIdx]).toBe(-1);
    expect(layerTileAt(mapAfterDelete, 4, footIdx)).toBe(-1);

    // AI가 같은 맵을 replace:true 로 다시 지어도 houseProtection 에 막히지 않는다
    const rebuildCtx = { project: store.getCurrent() };
    const rebuilt = runToolDefinition(rebuildCtx, BUILD_HAND_INTERIOR_ROOM_TOOL, {
      mapId,
      replace: true,
      tileset: "modern_city",
      name: "한솔은행 지점",
      layout: { program: "mc_bank_hall", seed: 2 },
    });
    expect(rebuilt.ok, rebuilt.summary).toBe(true);
    expect(structurePlacementsOf(rebuildCtx.project.maps[mapId]!).length).toBeGreaterThanOrEqual(15);
  });

  it("records building and prop structurePlacements in compose_modern_city_street", () => {
    const project = makeModernCityProject();
    const mapId = project.startMapId;
    const base = project.maps[mapId]!;
    const W = 48, H = 36;
    project.maps[mapId] = {
      ...base,
      width: W,
      height: H,
      tilesetId: "modern_city",
      lowerTiles: new Array(W * H).fill(17),
      upperTiles: new Array(W * H).fill(-1),
    };
    const ctx = { project };
    const built = runToolDefinition(ctx, COMPOSE_MODERN_CITY_STREET_TOOL, {
      mapId,
      seed: 1,
      korean: true,
      district: "office",
      shops: ["은행"],
      replace: true,
    });
    expect(built.ok, built.summary).toBe(true);
    const placements = structurePlacementsOf(ctx.project.maps[mapId]!);
    expect(placements.length).toBeGreaterThan(10);
    expect(placements.every((p) => p.source === "ai")).toBe(true);
    expect(placements.every(structurePlacementBeforeIsWellFormed)).toBe(true);
    expect(placements.some((p) => p.kitId.startsWith("mc-bld-"))).toBe(true);

    // replace:true 재시공도 houseProtection 에 걸리지 않는다
    const rebuilt = runToolDefinition(ctx, COMPOSE_MODERN_CITY_STREET_TOOL, {
      mapId,
      seed: 2,
      korean: true,
      district: "office",
      shops: ["은행"],
      replace: true,
    });
    expect(rebuilt.ok, rebuilt.summary).toBe(true);
  });

  it("records structurePlacements in stamp_tileset_object and stamp_object", () => {
    const project = makeModernCityProject();
    const mapId = project.startMapId;
    const base = project.maps[mapId]!;
    const W = 24, H = 20;
    const sidewalk = project.tilesets["modern_city"]!.tileGroups?.find((g) => g.id === "mc:sidewalk")?.tileIds[0] ?? 17;
    project.maps[mapId] = {
      ...base,
      width: W,
      height: H,
      tilesetId: "modern_city",
      lowerTiles: new Array(W * H).fill(sidewalk),
      upperTiles: new Array(W * H).fill(-1),
    };
    const ctx = { project };
    const stamped1 = runToolDefinition(ctx, stampTilesetObjectTool, {
      mapId,
      objectId: "mc-in-r11-pub-atm",
      at: { x: 4, y: 4 },
    });
    expect(stamped1.ok, stamped1.summary).toBe(true);
    const stamped2 = runToolDefinition(ctx, stampObjectTool, {
      mapId,
      objectId: "kit:modern_city/mc-bld-kr-bank",
      x: 10,
      y: 2,
    });
    expect(stamped2.ok, stamped2.summary).toBe(true);

    const placements = structurePlacementsOf(ctx.project.maps[mapId]!);
    expect(placements.map((p) => p.kitId)).toEqual(["mc-in-r11-pub-atm", "mc-bld-kr-bank"]);
    expect(placements.every((p) => p.source === "ai")).toBe(true);
    expect(placements.every(structurePlacementBeforeIsWellFormed)).toBe(true);
  });

  it("resolves explicit bank purpose and room kind IDs without free-text keyword guessing", () => {
    expect(purposeOf("bank")?.id).toBe("bank");
    expect(purposeOf("은행")?.id).toBe("bank");
    expect(purposeOf("bk-hall")?.id).toBe("bank");
    expect(purposeOf("한솔은행 지점")).toBeUndefined();
    const notes: string[] = [];
    expect(resolveKind("modern_city", { kind: "bk-hall" }, notes)).toBe("bk-hall");
    expect(resolveKind("modern_city", { kind: "bk_hall" }, notes)).toBe("bk-hall");
    expect(notes).toEqual([]);
  });

  it("records editable AI structurePlacements across all outdoor and room theme composers", () => {
    const baseProj = createBlankProject();
    ensureBundledTilesets(baseProj);
    const themes: { tool: string; ts: string; w: number; h: number; args: Record<string, unknown> }[] = [
      { tool: "compose_jp_city_street", ts: "jp_city", w: 44, h: 32, args: { seed: 1, style: "downtown", replace: true } },
      { tool: "compose_jp_region", ts: "jp_city", w: 52, h: 40, args: { region: "onsen_ryokan_town", seed: 1, replace: true } },
      { tool: "compose_steampunk_city_map", ts: "steampunk_city", w: 48, h: 36, args: { style: "street", seed: 1, replace: true } },
      { tool: "compose_cyberpunk_city_map", ts: "cyberpunk_city", w: 56, h: 42, args: { style: "neon_avenue", seed: 1, replace: true } },
      { tool: "compose_wizarding_world_map", ts: "wizarding_world", w: 54, h: 44, args: { style: "castle_courtyard", seed: 1, replace: true } },
      { tool: "compose_campus_grounds", ts: "modern_campus", w: 48, h: 36, args: { style: "school", seed: 1, replace: true } },
      { tool: "compose_desert_east_map", ts: "desert_east", w: 44, h: 34, args: { kind: "oasis", seed: 1, replace: true } },
      { tool: "compose_desert_east_room", ts: "desert_east", w: 14, h: 11, args: { kind: "teahouse", seed: 1, replace: true } },
      { tool: "compose_snow_north_map", ts: "snow_north", w: 46, h: 36, args: { style: "village", seed: 1, replace: true } },
      { tool: "compose_sengoku_edo_map", ts: "sengoku_edo", w: 52, h: 48, args: { style: "castle_town", seed: 1, replace: true } },
      { tool: "compose_murim_wuxia_map", ts: "murim_wuxia", w: 52, h: 42, args: { style: "sect_mountain", seed: 1, replace: true } },
      { tool: "compose_sky_island_map", ts: "sky_island", w: 50, h: 34, args: { style: "village", seed: 1, replace: true } },
      { tool: "compose_prehistoric_map", ts: "prehistoric", w: 48, h: 36, args: { style: "village", seed: 1, replace: true } },
      { tool: "compose_pirate_isles_map", ts: "pirate_isles", w: 52, h: 38, args: { kind: "harbor", seed: 1, replace: true } },
      { tool: "compose_sf_station_map", ts: "sf_station", w: 48, h: 30, args: { kind: "street", seed: 1, replace: true } },
      { tool: "compose_wasteland_map", ts: "wasteland_ruins", w: 48, h: 36, args: { kind: "settlement", seed: 1, replace: true } },
    ];

    for (const t of themes) {
      resetMapEditHistory();
      const project = structuredClone(baseProj);
      const mapId = project.startMapId;
      const base = project.maps[mapId]!;
      project.maps[mapId] = {
        ...base,
        width: t.w,
        height: t.h,
        tilesetId: t.ts,
        lowerTiles: new Array(t.w * t.h).fill(0),
        upperTiles: new Array(t.w * t.h).fill(-1),
      };
      const tool = getTool(t.tool)!;
      const ctx = { project };
      const built = runToolDefinition(ctx, tool, { mapId, ...t.args });
      expect(built.ok, `${t.tool}: ${built.summary}`).toBe(true);

      const builtMap = ctx.project.maps[mapId]!;
      const pls = structurePlacementsOf(builtMap);
      expect(pls.length, `${t.tool} placements`).toBeGreaterThan(0);
      expect(pls.every((p) => p.source === "ai"), `${t.tool} source=ai`).toBe(true);
      expect(pls.every(structurePlacementBeforeIsWellFormed), `${t.tool} wellFormed`).toBe(true);
      expect(
        collectProjectReferenceIssues(ctx.project).filter((i) => i.includes("structurePlacements")),
        `${t.tool} refIssues`,
      ).toEqual([]);

      store.replace(ctx.project);
      editorState.set({ currentMapId: mapId });
      const deleted = deleteStructureObject(mapId, pls[pls.length - 1]!.id);
      expect(deleted.ok, `${t.tool} delete: ${deleted.message}`).toBe(true);
    }
  }, 180_000);

  it("supports inline assembled StructurePlacement for large tile-assembled houses (rect & L-shaped) and custom region grouping", () => {
    const project = createBlankProject();
    ensureBundledTilesets(project);
    const mapId = project.startMapId;
    const base = project.maps[mapId]!;
    const W = 40, H = 30;
    const grassTile = base.lowerTiles[0] ?? 0;
    project.startPos = { x: 1, y: 1 };
    project.maps[mapId] = {
      ...base,
      width: W,
      height: H,
      lowerTiles: new Array(W * H).fill(grassTile),
      upperTiles: new Array(W * H).fill(-1),
    };

    // 1. build_house 대형 직사각 조립 건물 (12×9)
    const buildHouseTool = getTool("build_house")!;
    const ctx = { project };
    const built = runToolDefinition(ctx, buildHouseTool, {
      mapId,
      origin: { x: 4, y: 4 },
      width: 12,
      height: 9,
      material: "stone",
      naturalness: 0,
    });
    expect(built.ok, built.summary).toBe(true);
    const rectHouse = structurePlacementsOf(ctx.project.maps[mapId]!)[0]!;
    expect(rectHouse.tiles).toBeDefined();
    expect(rectHouse.label).toContain("12×9");
    expect(rectHouse.source).toBe("ai");
    expect(structurePlacementBeforeIsWellFormed(rectHouse)).toBe(true);
    expect(collectProjectReferenceIssues(ctx.project).filter((i) => i.includes("structurePlacements"))).toEqual([]);

    // 에디터에서 이동 → 복제 → 타일로 풀기 → 삭제 검증
    store.replace(ctx.project);
    editorState.set({ currentMapId: mapId });
    const moved = moveStructureObject(mapId, rectHouse.id, 3, 2);
    expect(moved.ok, moved.message).toBe(true);
    const mapAfterMove = store.getCurrent().maps[mapId]!;
    // 원래 좌상단 (4,4) 는 잔디로 복원되고 새 위치 (7,6) 로 옮겨짐
    expect(mapAfterMove.lowerTiles[4 * W + 4]).toBe(grassTile);
    const movedPl = structurePlacementsOf(mapAfterMove).find((p) => p.id === rectHouse.id)!;
    expect(movedPl.x).toBe(7);
    expect(movedPl.y).toBe(6);

    const dup = duplicateStructureObject(mapId, rectHouse.id);
    expect(dup.ok, dup.message).toBe(true);
    expect(structurePlacementsOf(store.getCurrent().maps[mapId]!).length).toBe(2);

    const unpacked = unpackStructureObject(mapId, dup.placementId!);
    expect(unpacked.ok, unpacked.message).toBe(true);
    expect(structurePlacementsOf(store.getCurrent().maps[mapId]!).length).toBe(1);

    const delRect = deleteStructureObject(mapId, rectHouse.id);
    expect(delRect.ok, delRect.message).toBe(true);
    expect(store.getCurrent().maps[mapId]!.lowerTiles[6 * W + 7]).toBe(grassTile);

    // 2. ㄱ/ㄴ자 비정형 대형 조립 저택 (stampFootprintHouseKit + sparse mask)
    const lProj = structuredClone(store.getCurrent());
    const lMap = lProj.maps[mapId]!;
    lMap.lowerTiles.fill(grassTile);
    lMap.upperTiles.fill(-1);
    delete lMap.structurePlacements;
    const wings = [
      { x: 4, y: 4, w: 14, h: 8, stories: 2 as const },
      { x: 4, y: 12, w: 6, h: 6, stories: 1 as const },
    ];
    const bounds = footprintHouseBounds(wings)!;
    const beforeL = captureStructureTiles(lMap, bounds);
    const stampedL = stampFootprintHouseKit(lMap, { kitId: "blue-stone", wings, stories: 2 });
    expect(stampedL.ok, stampedL.reason).toBe(true);
    const lPl = appendAssembledStructurePlacement(lMap, {
      kitId: "assembled:footprint:blue-stone",
      label: "파랑 지붕 ㄱ자 저택 (14×14)",
      rect: bounds,
      before: beforeL,
      source: "ai",
    })!;
    expect(lPl.tiles?.mask).toBeDefined();
    // 빈 모서리(우하단 x=15, y=15)는 mask=0 이므로 클릭 히트 제외
    expect(structurePlacementAt(lMap, 15, 15)).toBeUndefined();
    expect(structurePlacementAt(lMap, 6, 8)?.id).toBe(lPl.id);

    // 이동 시 빈 모서리에 있는 마커 타일을 덮어쓰지 않고 L자만 이동
    const markerTile = grassTile + 1;
    lMap.lowerTiles[17 * W + 18] = markerTile; // 이동 후 빈 모서리 자리 (15+3, 15+2) = (18, 17)
    store.replace(lProj);
    const movedL = moveStructureObject(mapId, lPl.id, 3, 2);
    expect(movedL.ok, movedL.message).toBe(true);
    expect(store.getCurrent().maps[mapId]!.lowerTiles[17 * W + 18]).toBe(markerTile);

    // 3. 손으로 조립한 영역을 기물로 묶기 (groupRegionAsStructureObject)
    const grouped = groupRegionAsStructureObject(mapId, { x: 7, y: 6, w: 14, h: 14 }, { label: "사용자 묶음 저택", backgroundLower: grassTile });
    expect(grouped.ok, grouped.message).toBe(true);
  });
});
