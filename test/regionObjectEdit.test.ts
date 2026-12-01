import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { TILE } from "@/project/defaults/constants";
import type { GameEvent, GameMap, Project } from "@/project/types";
import { formatV2RegionNote } from "@/ai/intentDeclaration";
import { regionPlaceRequest } from "@/ai/regionPlaceIntent";
import { resolveEffectiveRegionScope } from "@/ai/regionScopePolicy";
import { findRegionWriteViolation } from "@/ai/piAgent/regionWriteGuard";
import { preCheck } from "@/ai/v2/loop/argGuard";
import {
  describeEraDriftWarning,
  describeObjectEraDriftWarning,
  formatEraGuidanceLine,
} from "@/project/mapSettingIntent";
import { runTool } from "@/editor/tools";
import { assertHouseProtection, captureHouseProtection } from "@/editor/tools/houseProtection";
import { withActiveToolLockRegion } from "@/editor/tools/types";

function makeHouseTestProject(): { project: Project; mapId: string; interiorId: string } {
  const project = createBlankProject("영역 수정 테스트");
  const mapId = project.startMapId;
  const map = project.maps[mapId]!;
  const baseGrass = map.lowerTiles[0] ?? TILE.GRASS;
  map.width = 24;
  map.height = 20;
  map.lowerTiles = new Array(24 * 20).fill(baseGrass);
  map.upperTiles = new Array(24 * 20).fill(TILE.EMPTY);
  map.events = [];

  // (8,6) 5x4 집 + 북쪽 용마루 y=5
  for (let y = 5; y <= 9; y += 1) {
    for (let x = 8; x <= 12; x += 1) {
      map.upperTiles[y * map.width + x] = 200;
    }
  }
  // 이웃 집 (18,6) 4x4 — 절대 건드리면 안 됨
  for (let y = 5; y <= 9; y += 1) {
    for (let x = 18; x <= 21; x += 1) {
      map.upperTiles[y * map.width + x] = 200;
    }
  }
  map.layoutPlan = {
    version: 1,
    kind: "houses",
    regions: [
      { id: "house_main", role: "house", label: "기존 목조 집", x: 8, y: 6, w: 5, h: 4, doorAt: { x: 10, y: 9 } },
      { id: "house_neighbor", role: "house", label: "이웃 집", x: 18, y: 6, w: 4, h: 4, doorAt: { x: 19, y: 9 } },
    ],
  };

  // 기존 실내 맵 + 양방향 문 이동 이벤트
  const interiorId = "map_interior_1";
  const interior: GameMap = {
    id: interiorId,
    name: "기존 집 내부",
    width: 10,
    height: 8,
    tileSize: map.tileSize,
    tilesetId: map.tilesetId,
    lowerTiles: new Array(80).fill(TILE.GRASS),
    upperTiles: new Array(80).fill(TILE.EMPTY),
    events: [
      {
        id: "ev_exit_1",
        name: "출구",
        x: 5,
        y: 7,
        trigger: { kind: "touch" },
        commands: [{ kind: "transfer", mapId, x: 10, y: 10 }],
      } as unknown as GameEvent,
    ],
  };
  project.maps[interiorId] = interior;
  map.events.push({
    id: "ev_door_1",
    name: "현관문",
    x: 10,
    y: 9,
    trigger: { kind: "touch" },
    commands: [{ kind: "transfer", mapId: interiorId, x: 5, y: 6 }],
  } as unknown as GameEvent);

  return { project, mapId, interiorId };
}

describe("선택 영역 오브젝트 수정·교체·주변 꾸미기", () => {
  it("regionPlaceRequest 는 교체·수정·주변 꾸미기·초가집 요청을 고정 기본 집 레시피로 가로채지 않는다", () => {
    expect(regionPlaceRequest("이 집을 초가집으로 바꿔 줘")).toBeNull();
    expect(regionPlaceRequest("이 집을 초가집으로 만들어 줘")).toBeNull();
    expect(regionPlaceRequest("집 주변을 수정해서 잘 꾸며 줘")).toBeNull();
    expect(regionPlaceRequest("집 주변을 예쁘게 만들어 줘")).toBeNull();
    expect(regionPlaceRequest("여기에 초가집 지어 줘")).toBeNull();
    // 기존 신규 장소 건설 레시피는 유지
    expect(regionPlaceRequest("여기 상점 만들어 줘")).toBe("shop");
    expect(regionPlaceRequest("여기에 집 하나 지어 줘")).toBe("house");
  });

  it("resolveEffectiveRegionScope 는 자연어 정규식 없이 순수 기하로 용마루·문앞·안전 여유(+4칸)를 계산하고 기존 집·실내 연결 팩트를 제공한다", () => {
    const { project, mapId, interiorId } = makeHouseTestProject();
    // 사용자가 집 몸체만 타이트하게 드래그(8,6 5x4) — 문구와 무관하게 동일한 순수 기하 여유가 계산된다.
    const scope = resolveEffectiveRegionScope(project, mapId, { x: 8, y: 6, width: 5, height: 4 });
    expect(scope.expanded).toBe(true);
    // house footprint (8,5 5x5) + doorFront(y=10) = (8,5 5x6) -> +4칸 = (4,1)~(17,15), 이웃 집(18,5 4x5) 미침범
    expect(scope.effective.x).toBe(4);
    expect(scope.effective.y).toBe(1);
    expect(scope.effective.x + scope.effective.width).toBe(17);
    expect(scope.effective.y + scope.effective.height).toBe(15);
    expect(scope.overlappingHouses.map((h) => h.id)).toEqual(["house_main"]);
    expect(scope.doorTransfers).toHaveLength(1);
    expect(scope.doorTransfers[0]!.targetMapId).toBe(interiorId);
    expect(scope.doorTransfers[0]!.returnEvents[0]!.eventId).toBe("ev_exit_1");

    const note = formatV2RegionNote({ mapId, region: scope.selected }, "좀 더 아늑하게 손봐 줘", project.maps[mapId]!.tilesetId, scope);
    expect(note).toContain("기존 집이 있다");
    expect(note).toContain("includeHouses:true");
    expect(note).toContain("기존 집 본체는 건드리지 말고");
    expect(note).toContain("기존 실내 연결");
    expect(note).toContain(interiorId);
  });

  it("resolveEffectiveRegionScope 는 인접한 이웃 집이 가까울 때 확장 여유가 이웃 집을 침범하지 않도록 기하적으로 자른다", () => {
    const { project, mapId } = makeHouseTestProject();
    // 이웃 집을 바로 오른쪽 2칸 옆(x=14..17, y=6..9, 용마루 y=5)으로 가까이 이동
    project.maps[mapId]!.layoutPlan!.regions[1] = {
      id: "house_neighbor",
      role: "house",
      label: "가까운 이웃 집",
      x: 14,
      y: 6,
      w: 4,
      h: 4,
      doorAt: { x: 15, y: 9 },
    };
    const scope = resolveEffectiveRegionScope(project, mapId, { x: 8, y: 6, width: 5, height: 4 });
    expect(scope.overlappingHouses.map((h) => h.id)).toEqual(["house_main"]);
    // 오른쪽 확장은 이웃 집 x=14 에서 멈춰 침범하지 않는다(17이 아니라 14)
    expect(scope.effective.x + scope.effective.width).toBe(14);
    // 왼쪽·위·아래는 그대로 +4칸 여유 유지
    expect(scope.effective.x).toBe(4);
    expect(scope.effective.y).toBe(1);
    expect(scope.effective.y + scope.effective.height).toBe(15);

    // 모서리 1칸만 스친 이웃 집(8,5 5x5 vs 선택 7,4 2x2)은 그 방향으로 확장해 집 전체를 삼키지 않는다
    const grazed = resolveEffectiveRegionScope(project, mapId, { x: 7, y: 4, width: 2, height: 2 });
    expect(grazed.overlappingHouses).toHaveLength(0);
    expect(grazed.effective.x + grazed.effective.width).toBe(9);
    expect(grazed.effective.y + grazed.effective.height).toBe(6);
  });

  it("tile_erase(includeHouses:true) 는 드래그 영역 안의 기존 집만 철거하고, 영역 밖·일반 호출의 집 보호는 유지한다", () => {
    const { project, mapId, interiorId } = makeHouseTestProject();
    const beforeHouses = captureHouseProtection(project);

    // 1) lockRegion 없는 일반 호출은 거부
    const noLockCtx = { project: structuredClone(project) };
    const refusedNoLock = runTool(noLockCtx, "tile_erase", { mapId, rect: { x: 8, y: 5, w: 5, h: 5 }, includeHouses: true });
    expect(refusedNoLock.ok).toBe(false);
    expect(refusedNoLock.issues?.map((i) => i.code)).toContain("protected-house-write");

    // 2) lockRegion 있어도 includeHouses 없는 실수 호출은 여전히 보호
    const lockRegion = { mapId, x: 6, y: 3, width: 9, height: 10 };
    const accidentalCtx = { project: structuredClone(project), lockRegion };
    const refusedAccidental = runTool(accidentalCtx, "tile_erase", { mapId, rect: { x: 8, y: 5, w: 5, h: 5 } });
    expect(refusedAccidental.ok).toBe(false);
    expect(refusedAccidental.issues?.map((i) => i.code)).toContain("protected-house-write");

    // 2b) lockRegion + includeHouses:true 라도 layer:"upper" 부분 철거는 차단
    const partialLayerCtx = { project: structuredClone(project), lockRegion };
    const refusedPartialLayer = runTool(partialLayerCtx, "tile_erase", { mapId, rect: { x: 8, y: 6, w: 5, h: 4 }, layer: "upper", includeHouses: true });
    expect(refusedPartialLayer.ok).toBe(false);
    expect(refusedPartialLayer.issues?.map((i) => i.code)).toContain("protected-house-write");

    // 3) lockRegion + includeHouses:true 는 선택 집을 용마루까지 깔끔히 철거하고 기존 실내 연결 반환
    const demolishCtx = { project: structuredClone(project), lockRegion };
    const ok = runTool(demolishCtx, "tile_erase", { mapId, rect: { x: 8, y: 6, w: 5, h: 4 }, includeHouses: true });
    expect(ok.ok, ok.summary).toBe(true);
    const remainingIds = (demolishCtx.project.maps[mapId]!.layoutPlan?.regions ?? []).map((r) => r.id);
    expect(remainingIds).toEqual(["house_neighbor"]);
    // 북쪽 용마루(y=5) 포함 정리 확인
    expect(demolishCtx.project.maps[mapId]!.upperTiles[5 * 24 + 8]).toBe(TILE.EMPTY);
    // 기존 실내 연결 정보 보존 확인
    const data = ok.data as { preservedDoorTransfers?: { targetMapId: string; eventId: string }[] };
    expect(data.preservedDoorTransfers?.[0]?.targetMapId).toBe(interiorId);
    // 적용 단계 assertHouseProtection 도 lockRegion 예외로 통과 (단, 이웃 집은 여전히 보호)
    expect(() => assertHouseProtection(beforeHouses, demolishCtx.project, [], undefined, { allowedDemolishRegion: lockRegion })).not.toThrow();
    // lockRegion 밖의 이웃 집을 건드리면 여전히 차단
    const brokeNeighbor = structuredClone(demolishCtx.project);
    brokeNeighbor.maps[mapId]!.upperTiles[6 * 24 + 18] = TILE.EMPTY;
    expect(() => assertHouseProtection(beforeHouses, brokeNeighbor, [], undefined, { allowedDemolishRegion: lockRegion })).toThrow();
  });

  it("regionWriteGuard 는 기존 실내 맵의 복귀 문 이벤트 좌표 갱신은 허용하고 타일/무관 이벤트 수정은 차단한다", () => {
    const { project, mapId, interiorId } = makeHouseTestProject();
    const lockRegion = { mapId, x: 6, y: 3, width: 9, height: 10 };
    const turnStartMapIds = new Set(Object.keys(project.maps));

    // 기존 실내 맵 출구의 복귀 좌표만 (10,10) → (11,10) 으로 갱신
    const updatedDoor = structuredClone(project);
    const exitEv = updatedDoor.maps[interiorId]!.events[0]!;
    exitEv.commands = [{ kind: "transfer", mapId, x: 11, y: 10 }];
    expect(findRegionWriteViolation(project, updatedDoor, lockRegion, "upsert_event", turnStartMapIds)).toBeNull();

    // 기존 실내 맵의 타일 변경은 여전히 차단
    const editedTile = structuredClone(project);
    editedTile.maps[interiorId]!.lowerTiles[0] = 99;
    expect(findRegionWriteViolation(project, editedTile, lockRegion, "paint_tiles", turnStartMapIds)?.ok).toBe(false);
  });

  it("argGuard 는 lockRegion 안에서 onOverlap:'replace' 호출을 밀어내지 않고 통과시킨다", () => {
    const { project, mapId } = makeHouseTestProject();
    const ts = project.tilesets[project.maps[mapId]!.tilesetId]!;
    ts.structureKits = [
      ...(ts.structureKits ?? []),
      {
        id: "test_thatch_hut",
        name: "초가집 4칸",
        kind: "section",
        width: 4,
        height: 4,
        rows: Array.from({ length: 4 }, () => ({ tiles: [-1, -1, -1, -1], upperTiles: [10, 10, 10, 10] })),
      },
    ];
    const lockRegion = { mapId, x: 6, y: 3, width: 9, height: 10 };
    const checked = withActiveToolLockRegion(project, lockRegion, () =>
      preCheck(
        "stamp_object",
        {},
        { objectId: `kit:${ts.id}/test_thatch_hut`, mapId, x: 8, y: 6, onOverlap: "replace" },
        project,
      ),
    );
    expect(checked.kind).toBe("ok");
  });

  it("시대·화풍 안내는 자연어 정규식 없이 메타데이터 사실만 전달하고 비차단 소프트 경고는 커스텀 칩셋에 간섭하지 않는다", () => {
    const { project, mapId } = makeHouseTestProject();
    // 1) 초가집(조선 킷) 기준 메타데이터 안내: 기본 시대 + 사용자 명시 우선 원칙을 LLM에 전달
    const lineJoseon = formatEraGuidanceLine(project, mapId, ["jb-thatch_house_6"]);
    expect(lineJoseon).toContain("전통 조선");
    expect(lineJoseon).toContain("sengoku_edo");
    expect(lineJoseon).toContain("사용자가 다른 시대·문화권 스타일을 직접 명시했다면");

    // 2) 비차단 소프트 경고: 초가집 ↔ modern_city / sengoku_edo 는 참고 메모, atlas_biome_interior 는 null
    expect(describeEraDriftWarning(project, "beodeul_city", "modern_city", "jb-thatch_house_6")).toContain("시대 참고");
    expect(describeEraDriftWarning(project, "beodeul_city", "sengoku_edo", "jb-thatch_house_6")).toContain("시대 참고");
    expect(describeEraDriftWarning(project, "beodeul_city", "atlas_biome_interior", "jb-thatch_house_6")).toBeNull();

    // 3) 커스텀 업로드 칩셋은 절대 간섭·경고하지 않는다
    project.tilesets.custom_uploaded = {
      ...project.tilesets[project.maps[mapId]!.tilesetId]!,
      id: "custom_uploaded",
      family: undefined,
      image: { type: "uploaded", src: "data:image/png;base64,AA==" },
    };
    project.maps[mapId]!.tilesetId = "custom_uploaded";
    expect(formatEraGuidanceLine(project, mapId, ["jb-thatch_house_6"])).toBeNull();
    expect(describeEraDriftWarning(project, "custom_uploaded", "modern_city")).toBeNull();
    expect(describeEraDriftWarning(project, "custom_uploaded", "modern_city", "jb-thatch_house_6")).toBeNull();
    expect(describeObjectEraDriftWarning(project, "custom_uploaded", "modern_city", "자판기")).toBeNull();
    // 중세 맵에 현대 오브젝트는 소프트 경고
    expect(describeObjectEraDriftWarning(project, "beodeul_city", "modern_city", "자판기")).toContain("시대 참고");
  });
});
