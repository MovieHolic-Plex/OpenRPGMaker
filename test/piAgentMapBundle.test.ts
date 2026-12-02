import { describe, expect, it, vi } from "vitest";
import { mapBundleIds, mapBundleSpill, mergeMapBundles, worldNodeMapIds } from "@/ai/piAgent/mapBundle";

vi.setConfig({ testTimeout: 60_000 });
import { acquireWhenFree, createMapRunLocks, mapRunBundleIds } from "@/ai/piAgent/mapRunLocks.mjs";
import { findRegionWriteViolation } from "@/ai/piAgent/regionWriteGuard";
import { changedProjectKeys, createPiAgentLineDecoder, encodePiAgentEvent } from "@/ai/piAgent/protocol";
import { repairWorldTransfers } from "@/project/world/transferRepair";
import { commitChangeset } from "@/editor/tools";
import { runTool } from "@/editor/tools";
import { createBlankProject, createStarterBlankProject } from "@/project/defaults";
import { gateProblems, v2BaselineGameKeys } from "@/ai/v2/judge/finishGate";
import { gameContentProblems } from "@/ai/v2/judge/gameChecks";
import { copyTilesetDictionaryPreservingLazy, pendingDefaultTilesetBuilder, registerLazyDefaultTileset } from "@/project/defaults/lazyDefaultTilesets";
import type { Project } from "@/project/types";

function clone<T>(value: T): T {
  return JSON.parse(JSON.stringify(value)) as T;
}


function seed(): Project {
  const ctx = { project: createBlankProject() };
  for (const [id, name] of [["map_east", "동쪽"], ["map_west", "서쪽"]] as const) {
    const result = runTool(ctx, "create_map", { id, name, width: 20, height: 16 });
    if (!result.ok) throw new Error(result.summary);
  }
  return ctx.project;
}


describe("piAgent mapBundle", () => {
  it("묶음은 맵 + mapTree 아래 파생 맵이다", () => {
    const base = seed();
    const result = clone(base);
    result.maps.map_east_inner = { ...clone(result.maps.map_east!), id: "map_east_inner", name: "실내" };
    const eastNode = result.mapTree.children.find((node) => node.mapId === "map_east")!;
    eastNode.children.push({ mapId: "map_east_inner", children: [] });
    expect(mapBundleIds(result, "map_east").sort()).toEqual(["map_east", "map_east_inner"]);
    expect(mapBundleIds(result, "map_west")).toEqual(["map_west"]);
    expect(mapBundleIds(result, "nope")).toEqual(["nope"]);
  });

  it("실내 맵과 mapTree 항목까지 함께 옮기고, 다른 결과와 합쳐도 게이트를 통과한다", () => {
    const base = seed();
    const a = clone(base);
    a.maps.map_east!.name = "동쪽 (A)";
    a.maps.map_east_inner = { ...clone(a.maps.map_east!), id: "map_east_inner", name: "동쪽 실내" };
    a.mapTree.children.find((node) => node.mapId === "map_east")!.children.push({ mapId: "map_east_inner", children: [] });
    const b = clone(base);
    b.maps.map_west!.name = "서쪽 (B)";

    const merged = mergeMapBundles(base, [
      { mapIds: ["map_east"], project: a },
      { mapIds: ["map_west"], project: b },
    ]);
    expect(merged.spills).toEqual([]);
    expect(merged.conflicts).toEqual([]);
    expect(merged.project.maps.map_east!.name).toBe("동쪽 (A)");
    expect(merged.project.maps.map_west!.name).toBe("서쪽 (B)");
    expect(merged.project.maps.map_east_inner?.name).toBe("동쪽 실내");
    expect(mapBundleIds(merged.project, "map_east").sort()).toEqual(["map_east", "map_east_inner"]);
    expect(changedProjectKeys(base, merged.project).sort()).toEqual(["mapTree", "maps.map_east", "maps.map_east_inner", "maps.map_west"]);
    const gate = commitChangeset(merged.project, base);
    expect(gate.ok).toBe(true);
  });

  it("영역 턴이 단 돌아오는 문(다른 맵)과 묶음 안 탈것은 옮기고, 다른 맵 타일은 여전히 버린다", () => {
    const base = seed();
    // runTool 은 결과 프로젝트를 ctx.project 에 새로 단다(제자리 수정이 아니다) — 같은 ctx 를 이어 쓰고 그 project 를 병합한다.
    const linked = { project: clone(base) };
    const pair = runTool(linked, "create_transfer_pair", { a: { mapId: "map_east", x: 5, y: 5 }, b: { mapId: "map_west", x: 6, y: 6 } });
    expect(pair.ok, pair.summary).toBe(true);
    const boat = runTool(linked, "place_vehicle", { vehicle: "cart", mapId: "map_east", x: 3, y: 3 });
    expect(boat.ok, boat.summary).toBe(true);
    const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project: linked.project }]);
    expect(merged.spills).toEqual([]);
    expect(merged.project.maps.map_west!.events.length).toBe(base.maps.map_west!.events.length + 1);
    expect(merged.project.system.vehicles?.map((entry) => entry.mapId)).toEqual(["map_east"]);

    const painted = clone(base);
    painted.maps.map_west!.lowerTiles[0] = 99;
    expect(mergeMapBundles(base, [{ mapIds: ["map_east"], project: painted }]).spills.flatMap((spill) => spill.keys)).toEqual(["maps.map_west"]);
  });

  it("묶음 밖 변경은 버리고 spill 로 보고한다", () => {
    const base = seed();
    const a = clone(base);
    a.maps.map_east!.name = "동쪽 (A)";
    a.maps.map_west!.name = "남의 맵";
    (a as { startMapId?: string }).startMapId = "map_west";
    const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project: a }]);
    expect(merged.spills).toEqual([{ mapIds: ["map_east"], keys: ["maps.map_west", "startMapId"] }]);
    expect(merged.project.maps.map_west!.name).toBe(base.maps.map_west!.name);
    expect(merged.project.startMapId).toBe(base.startMapId);
    expect(mapBundleSpill(base, a, ["map_east", "map_west"])).toEqual(["startMapId"]);
  });

  // 실측(2026-09-17 조수 로그 [33][37][59][61]): 「집 2개만들어」 처럼 **시작 맵** 하나만 범위로
  // 받은 빌더가 집 실내 맵을 새로 달면, 옮기기는 제대로 되는데 팀 보드에는 「범위 밖 변경 버림
  // (시공): mapTree」 가 떴다. 시작 맵은 mapTree 의 **루트**라서(blankProject: mapTree.mapId =
  // startMapId) 감사용 pruneSubtrees 가 루트 자신은 잘라내지 못하고, 루트 밑에 새로 달린 실내
  // 노드가 그대로 남아 base 와 달라 보인 것이다. 버려진 것이 없는데 버렸다고 말하는 거짓 보고다.
  it("시작 맵(트리 루트)에 실내 맵을 새로 달아도 spill 로 보고하지 않는다", () => {
    const base = createBlankProject();
    const rootId = base.mapTree.mapId;
    const a = clone(base);
    for (const [id, name] of [["map_house_a_inner", "엘런의 집"], ["map_house_b_inner", "바르톨의 집"]] as const) {
      a.maps[id] = { ...clone(a.maps[rootId]!), id, name };
      a.mapTree.children.push({ mapId: id, children: [] });
    }

    const merged = mergeMapBundles(base, [{ mapIds: [rootId], project: a }]);

    expect(merged.spills).toEqual([]);
    expect(merged.project.maps.map_house_a_inner?.name).toBe("엘런의 집");
    expect(merged.project.maps.map_house_b_inner?.name).toBe("바르톨의 집");
    expect(mapBundleIds(merged.project, rootId)).toEqual(expect.arrayContaining(["map_house_a_inner", "map_house_b_inner"]));
    expect(commitChangeset(merged.project, base).ok).toBe(true);
  });

  // 경계 고정: 부분 트리를 비우는 것은 **묶음 루트 아래**에만 적용된다. 묶음 밖 맵을 트리에서
  // 떼는 것은 여전히 범위 밖 편집이라 버리고 보고해야 한다 — 아니면 감사가 트리 전체에 눈을 감는다.
  it("묶음 밖 맵을 트리에서 뗀 것은 옮기지 않고 spill 로 보고한다", () => {
    const base = seed();
    const a = clone(base);
    a.mapTree.children = a.mapTree.children.filter((node) => node.mapId !== "map_west");

    const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project: a }]);

    expect(merged.spills).toEqual([{ mapIds: ["map_east"], keys: ["mapTree"] }]);
    expect(merged.project.mapTree.children.some((node) => node.mapId === "map_west")).toBe(true);
  });

  it("같은 맵을 두 결과가 주장하면 뒤의 것이 이기고 conflicts 로 보고한다", () => {
    const base = seed();
    const a = clone(base); a.maps.map_east!.name = "A";
    const b = clone(base); b.maps.map_east!.name = "B";
    const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project: a }, { mapIds: ["map_east"], project: b }]);
    expect(merged.conflicts).toEqual(["map_east"]);
    expect(merged.project.maps.map_east!.name).toBe("B");
  });

  // 깨질 것(2026-09-28 재현): 시작 맵은 트리 루트라 그 묶음이 곧 모든 맵이다. 팀 초기 생성에서 시작 맵 담당이
  // 늦게 끝나면, 묶음의 모든 행과 부분 트리를 출발 사본으로 갈아 끼워 그 사이 병합된 들판 담당의 결과와
  // 들판 아래 새 실내 노드를 지웠다. 충돌 보고도 없었다.
  it("트리 루트 묶음이 늦게 병합돼도 그 사이 병합된 다른 맵과 트리 노드를 지우지 않는다", () => {
    const base = seed();
    const rootId = base.mapTree.mapId;
    const field = clone(base);
    field.maps.map_west!.name = "서쪽 (들판 담당)";
    field.maps.map_west_inner = { ...clone(field.maps.map_west!), id: "map_west_inner", name: "동굴" };
    field.mapTree.children.find((node) => node.mapId === "map_west")!.children.push({ mapId: "map_west_inner", children: [] });
    const afterField = mergeMapBundles(base, [{ mapIds: ["map_west"], project: field, base }]).project;

    const root = clone(base);
    root.maps[rootId]!.name = "시작 마을";
    root.maps.map_root_inner = { ...clone(root.maps[rootId]!), id: "map_root_inner", name: "여관" };
    root.mapTree.children.push({ mapId: "map_root_inner", children: [] });
    const merged = mergeMapBundles(afterField, [{ mapIds: [rootId], project: root, base }]);

    expect(merged.project.maps.map_west!.name).toBe("서쪽 (들판 담당)");
    expect(merged.project.maps.map_west_inner?.name).toBe("동굴");
    expect(merged.project.maps[rootId]!.name).toBe("시작 마을");
    expect(merged.project.maps.map_root_inner?.name).toBe("여관");
    expect(mapBundleIds(merged.project, "map_west")).toEqual(["map_west", "map_west_inner"]);
    expect(mapBundleIds(merged.project, rootId)).toEqual(expect.arrayContaining(["map_root_inner", "map_west_inner"]));
    expect(merged.conflicts).toEqual([]);
  });

  // 짝: 루트 담당이 남의 맵을 **실제로** 바꿨고 그 맵이 그 사이 병합됐으면 뒤의 것이 이기되 조용히 넘어가지 않는다.
  it("트리 루트 묶음이 이미 병합된 남의 맵을 실제로 바꿨으면 conflicts 로 보고한다", () => {
    const base = seed();
    const rootId = base.mapTree.mapId;
    const field = clone(base);
    field.maps.map_west!.name = "들판 담당";
    const afterField = mergeMapBundles(base, [{ mapIds: ["map_west"], project: field, base }]).project;
    const root = clone(base);
    root.maps.map_west!.name = "루트 담당";
    const merged = mergeMapBundles(afterField, [{ mapIds: [rootId], project: root, base }]);
    expect(merged.conflicts).toEqual(["map_west"]);
    expect(merged.project.maps.map_west!.name).toBe("루트 담당");
  });

  // 깨질 것: 비동기 배정에서 에이전트는 자기가 출발한 사본을 기준으로 판정해야 한다. 병합 시점의
  // working 을 기준으로 삼으면, 그 사이 다른 에이전트가 남의 맵을 병합했다는 이유만으로 멀쩡한
  // 결과가 "범위 밖 변경"으로 보고된다(팀 보드에 없는 경고가 뜬다).
  it("결과의 출발 사본을 주면 그 사이 남이 바꾼 맵을 spill 로 오인하지 않는다", () => {
    const base = seed();
    const snapshot = clone(base);
    const east = clone(snapshot);
    east.maps.map_east!.name = "동쪽 (A)";

    // A 가 도는 동안 B 가 map_west 를 이미 병합해 working 이 앞서 나갔다.
    const working = clone(base);
    working.maps.map_west!.name = "서쪽 (B)";

    const withoutBase = mergeMapBundles(working, [{ mapIds: ["map_east"], project: east }]);
    expect(withoutBase.spills).toEqual([{ mapIds: ["map_east"], keys: ["maps.map_west"] }]);

    const merged = mergeMapBundles(working, [{ mapIds: ["map_east"], project: east, base: snapshot }]);
    expect(merged.spills).toEqual([]);
    expect(merged.project.maps.map_east!.name).toBe("동쪽 (A)");
    expect(merged.project.maps.map_west!.name).toBe("서쪽 (B)");
  });

  // 실측(2026-09-14): 묶음이 맵만 옮기고 **그 맵이 만든 스위치 정의를 버리면**, 병합본은
  // 자기 이벤트가 가리키는 스위치가 없는 프로젝트가 된다. 커밋 게이트가 serialize 왕복에서
  // 그걸 잡아 `/pi` 는 "적용 실패(commit-rejected): 직렬화 왕복 실패: setSwitch: switchId가
  // 존재하지 않습니다: …" 로 **에이전트가 한 일 전부를 거부**했다.
  it("묶음이 만든 스위치 정의는 함께 옮겨 커밋 게이트를 통과한다", () => {
    const base = seed();
    const ctx = { project: clone(base) };
    const blocked = runTool(ctx, "place_battle_blocker", {
      mapId: "map_east",
      x: 4,
      y: 4,
      troopId: ctx.project.database.troops[0]!.id,
    });
    expect(blocked.ok).toBe(true);
    const { eventId, clearSwitchId } = (blocked.data ?? {}) as { eventId: string; clearSwitchId: string };
    expect(ctx.project.switches.some((entry) => entry.id === clearSwitchId)).toBe(true);

    const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project: ctx.project }]);

    expect(merged.project.maps.map_east!.events.some((event) => event.id === eventId)).toBe(true);
    expect(merged.project.switches.some((entry) => entry.id === clearSwitchId)).toBe(true);
    expect(merged.spills).toEqual([]);
    expect(commitChangeset(merged.project, base).ok).toBe(true);
  });

  // 경계 고정: 옮기는 것은 «만든 것» 뿐이다. 기존 정의를 고치는 것은 묶음 밖 편집이라
  // 지금처럼 버리고 spill 로 보고해야 한다 — 아니면 범위 계약이 스위치 탭까지 새어 나간다.
  it("묶음 밖에서 기존 스위치를 고친 것은 옮기지 않고 spill 로 보고한다", () => {
    const base = seed();
    const seeded = base.switches[0] ?? { id: "sw_scope_probe", name: "범위 탐침" };
    if (base.switches.length === 0) base.switches.push(seeded);
    const a = clone(base);
    a.switches.find((entry) => entry.id === seeded.id)!.name = "남의 스위치";

    const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project: a }]);

    expect(merged.project.switches.find((entry) => entry.id === seeded.id)!.name).toBe(seeded.name);
    expect(merged.spills).toEqual([{ mapIds: ["map_east"], keys: ["switches"] }]);
  });

  // 실측(2026-09-18): 집·여관 시공은 기존 타일셋에 이식을 민다(`village/builder.ts` 의
  // `ensureInnSignGraft` — combined_town 에 없는 여관 간판을 슬롯 443 에 이식). `createdByKey` 는
  // «새 타일셋» 만 옮기므로 그 이식이 통째로 버려졌는데 **커밋 게이트는 통과**했다. 맵은 443 을
  // 깔았지만 이식이 없어 엉뚱한 타일이 그려진 채 저장된다.
  it("묶음이 기존 타일셋에 덧댄 이식은 함께 옮긴다", () => {
    const base = seed();
    const tilesetId = base.maps.map_east!.tilesetId;
    // 기본 타일셋이 이미 443 에 이식을 싣고 온다 — 비어 있는 슬롯을 고른다.
    const taken = new Set((base.tilesets[tilesetId]!.tileGrafts ?? []).map((entry) => entry.targetTile));
    const free = [...Array(base.tilesets[tilesetId]!.count).keys()].reverse().find((tile) => !taken.has(tile))!;
    const graft = { targetTile: free, sourceChipset: "tex_easyrpg_chipset_retro_house", sourceTile: 443 };
    const a = clone(base);
    const tileset = a.tilesets[tilesetId]!;
    tileset.tileGrafts = [...(tileset.tileGrafts ?? []), graft];

    const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project: a }]);

    expect(merged.project.tilesets[tilesetId]?.tileGrafts).toContainEqual(graft);
    expect(merged.spills).toEqual([]);
    expect(commitChangeset(merged.project, base).ok).toBe(true);
  });

  // 실측(2026-09-23 추리 도그푸딩): author_village 가 기존 타일셋 끝을 넘는 슬롯에 이식하며
  // count·타일별 배열을 늘렸는데, 병합이 이식만 옮겨 게이트가 `targetTile out of range (count 확장 누락)` 로
  // 에이전트 작업 전체를 거부했다.
  it("이식이 기존 타일셋을 늘렸으면 늘린 꼬리까지 함께 옮긴다", () => {
    const base = seed();
    const tilesetId = base.maps.map_east!.tilesetId;
    const a = clone(base);
    const tileset = a.tilesets[tilesetId]!;
    const oldCount = tileset.count;
    const newCount = oldCount + tileset.tilesPerRow;
    while (tileset.passability.length < newCount) tileset.passability.push({ up: false, down: false, left: false, right: false });
    while (tileset.priority.length < newCount) tileset.priority.push("upper");
    while (tileset.terrain.length < newCount) tileset.terrain.push(0);
    if (tileset.tileMeta) while (tileset.tileMeta.length < newCount) tileset.tileMeta.push({ label: "이식", description: "", source: "unknown" });
    tileset.count = newCount;
    const graft = { targetTile: oldCount + 2, sourceChipset: "tex_easyrpg_chipset_retro_house", sourceTile: 12 };
    tileset.tileGrafts = [...(tileset.tileGrafts ?? []), graft];

    const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project: a }]);

    expect(merged.project.tilesets[tilesetId]).toEqual(tileset);
    expect(merged.spills).toEqual([]);
    expect(commitChangeset(merged.project, base).ok).toBe(true);
  });

  it("묶음 안 맵으로 옮긴 시작 위치는 함께 옮기고, 묶음 밖 맵이면 버린다", () => {
    const base = seed();
    const inside = clone(base);
    inside.startMapId = "map_east";
    inside.startPos = { x: 3, y: 4 };
    const kept = mergeMapBundles(base, [{ mapIds: ["map_east"], project: inside }]);
    expect([kept.project.startMapId, kept.project.startPos]).toEqual(["map_east", { x: 3, y: 4 }]);
    expect(kept.spills).toEqual([]);

    const outside = clone(base);
    outside.startMapId = "map_west";
    outside.startPos = { x: 1, y: 1 };
    const dropped = mergeMapBundles(base, [{ mapIds: ["map_east"], project: outside }]);
    expect([dropped.project.startMapId, dropped.project.startPos]).toEqual([base.startMapId, base.startPos]);
    expect(dropped.spills[0]?.keys).toEqual(expect.arrayContaining(["startMapId", "startPos"]));
  });

  // 경계 고정: 옮기는 것은 «덧댄 것» 뿐이다. 기존 이식을 갈아치우거나 타일셋의 다른 데이터를
  // 고치는 것은 범위 밖 편집이라 버리고 보고해야 한다 — 저작 범위 규칙과 같은 모양이다
  // (`authorVillageScope.allowedTargetTilesetChange`).
  // 두 변형을 한 테스트에서 돌리면 빈 프로젝트(타일셋 포함 수십 MB) 복제·병합이 두 번이라 CI 에서 12~16초가 걸려 15초 상한에
  // 걸렸다(ci-full 42454195330 shard 9). 변형마다 따로 돌려 한 테스트가 한 번만 병합한다 — 단언은 그대로다.
  it.each(["교체", "이름변경"] as const)("기존 이식 교체와 타일셋의 다른 변경은 옮기지 않고 spill 로 보고한다 (%s)", (variant) => {
    const base = seed();
    const tilesetId = base.maps.map_east!.tilesetId;
    base.tilesets[tilesetId]!.tileGrafts = [{ targetTile: 443, sourceChipset: "tex_a", sourceTile: 443 }];

    const project = clone(base);
    if (variant === "교체") project.tilesets[tilesetId]!.tileGrafts = [{ targetTile: 443, sourceChipset: "tex_다른것", sourceTile: 7 }];
    else project.tilesets[tilesetId]!.name = "남의 타일셋";

    const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project }]);
    expect(merged.spills).toEqual([{ mapIds: ["map_east"], keys: ["tilesets"] }]);
    expect(merged.project.tilesets[tilesetId]).toEqual(base.tilesets[tilesetId]);
  });

  // 불변식. 이 한 줄이 있었으면 mapTree 거짓 보고는 애초에 못 나왔다 — 「버렸다」고 말한 키는
  // 병합본에 반영되어 있으면 안 된다. 시나리오를 늘릴 때마다 여기에 태운다.
  it("보고한 spill 키는 병합본에 반영되어 있지 않다", () => {
    const read = (project: Project, key: string): string => {
      if (key.startsWith("maps.")) return JSON.stringify(project.maps?.[key.slice("maps.".length)]);
      return JSON.stringify((project as unknown as Record<string, unknown>)[key]);
    };
    const base = seed();
    const rootId = base.mapTree.mapId;

    const 실내추가 = clone(base);
    실내추가.maps.map_root_inner = { ...clone(실내추가.maps[rootId]!), id: "map_root_inner", name: "루트 실내" };
    실내추가.mapTree.children.push({ mapId: "map_root_inner", children: [] });

    const 남의맵 = clone(base);
    남의맵.maps.map_west!.name = "남의 맵";
    (남의맵 as { startMapId?: string }).startMapId = "map_west";

    const 트리뗌 = clone(base);
    트리뗌.mapTree.children = 트리뗌.mapTree.children.filter((node) => node.mapId !== "map_west");

    const 전체설정 = { project: clone(base) };
    runTool(전체설정, "configure_time_system", { enabled: true });
    runTool(전체설정, "set_project_genre", { genre: "story-cutscene" });
    runTool(전체설정, "set_world_canon", { canon: { name: "안개골" } });

    for (const [이름, mapIds, project] of [
      ["루트에 실내 추가", [rootId], 실내추가],
      ["시간 시스템과 게임 전체 설정", ["map_east"], 전체설정.project],
      ["남의 맵 편집", ["map_east"], 남의맵],
      ["묶음 밖 트리 뗌", ["map_east"], 트리뗌],
    ] as const) {
      const merged = mergeMapBundles(base, [{ mapIds, project }]);
      for (const spill of merged.spills) {
        for (const key of spill.keys) {
          expect(read(merged.project, key), `${이름}: ${key} 는 병합본에 없어야 보고가 참이다`)
            .not.toBe(read(project, key));
        }
      }
    }
  });

  // 비동기 배정에서 A 가 먼저 병합되면 병합본은 B 의 사본보다 앞서 나간다. 그 차이를 B 의
  // 「버림」으로 보고하면 팀 보드에 없는 경고가 뜬다 — 보고 기준은 각자의 출발 사본이다.
  it("여러 결과가 각자 실내 맵을 달아도 서로를 spill 로 보고하지 않는다", () => {
    const base = seed();
    const snapshot = clone(base);
    const mk = (mapId: string, innerId: string, name: string): Project => {
      const next = clone(snapshot);
      next.maps[innerId] = { ...clone(next.maps[mapId]!), id: innerId, name };
      next.mapTree.children.find((node) => node.mapId === mapId)!.children.push({ mapId: innerId, children: [] });
      return next;
    };

    const merged = mergeMapBundles(base, [
      { mapIds: ["map_east"], project: mk("map_east", "map_east_inner", "동쪽 실내"), base: snapshot },
      { mapIds: ["map_west"], project: mk("map_west", "map_west_inner", "서쪽 실내"), base: snapshot },
    ]);

    expect(merged.spills).toEqual([]);
    expect(merged.project.maps.map_east_inner?.name).toBe("동쪽 실내");
    expect(merged.project.maps.map_west_inner?.name).toBe("서쪽 실내");
    expect(commitChangeset(merged.project, base).ok).toBe(true);
  });

  // 실측(2026-09-23 추리 도그푸딩, `--maps town`): 마을 룩 게이트가 시간표 주민을 요구해 에이전트가
  // configure_time_system 으로 시간 시스템을 켰는데, 병합이 system 을 통째로 spill 로 버려 병합본에선
  // 꺼져 있었다 — 맵 NPC 의 시간표가 죽은 데이터가 된다. «새로 켠 것» 은 묶음 저작에 딸려 온다.
  it("묶음이 새로 켠 시간 시스템은 함께 옮긴다", () => {
    const base = seed();
    const ctx = { project: clone(base) };
    expect(runTool(ctx, "configure_time_system", { enabled: true }).ok).toBe(true);

    const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project: ctx.project }]);

    expect(merged.project.system.timeSystem).toEqual(ctx.project.system.timeSystem);
    expect(merged.spills).toEqual([]);
    expect(commitChangeset(merged.project, base).ok).toBe(true);
  });

  // 경계 고정: 이미 켜져 있던 시간 시스템을 바꾸거나 끄는 것은 기존 설정의 수정·삭제다 — 버리고 보고한다.
  it("이미 켜진 시간 시스템을 바꾸거나 끈 것은 옮기지 않고 spill 로 보고한다", () => {
    const seeded = { project: seed() };
    expect(runTool(seeded, "configure_time_system", { enabled: true }).ok).toBe(true);
    const base = seeded.project;
    const 변경 = { project: clone(base) };
    runTool(변경, "configure_time_system", { enabled: true, dayStartHour: 8 });
    const 끔 = { project: clone(base) };
    runTool(끔, "configure_time_system", { enabled: false });

    for (const ctx of [변경, 끔]) {
      const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project: ctx.project }]);
      expect(merged.project.system.timeSystem).toEqual(base.system.timeSystem);
      expect(merged.spills).toEqual([{ mapIds: ["map_east"], keys: ["system"] }]);
    }
  });

  // 같은 맵을 두 결과가 주장할 때와 같은 규칙: 뒤의 것이 이기고 conflicts 로 알린다.
  it("두 결과가 시간 시스템을 서로 다르게 새로 켜면 뒤의 것이 이기고 conflicts 로 보고한다", () => {
    const base = seed();
    const a = { project: clone(base) };
    runTool(a, "configure_time_system", { enabled: true, dayStartHour: 6 });
    const b = { project: clone(base) };
    runTool(b, "configure_time_system", { enabled: true, dayStartHour: 9 });
    const same = { project: clone(base) };
    runTool(same, "configure_time_system", { enabled: true, dayStartHour: 6 });

    const merged = mergeMapBundles(base, [
      { mapIds: ["map_east"], project: a.project },
      { mapIds: ["map_west"], project: b.project },
    ]);
    expect(merged.project.system.timeSystem).toEqual(b.project.system.timeSystem);
    expect(merged.conflicts).toEqual(["system.timeSystem"]);
    expect(merged.spills).toEqual([]);

    // 같은 설정을 둘 다 켰으면 충돌이 아니다.
    const agreed = mergeMapBundles(base, [
      { mapIds: ["map_east"], project: a.project },
      { mapIds: ["map_west"], project: same.project },
    ]);
    expect(agreed.conflicts).toEqual([]);
    expect(agreed.spills).toEqual([]);
  });

  it("기존 오토타일 그룹의 수정은 옮기지 않고 spill 로 보고한다", () => {
    const base = seed();
    const tilesetId = base.maps.map_east!.tilesetId;
    const a = clone(base);
    const groups = a.tilesets[tilesetId]!.autotileGroups!;
    groups[0] = { ...groups[0]!, name: "남의 그룹" };

    const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project: a }]);

    expect(merged.project.tilesets[tilesetId]).toEqual(base.tilesets[tilesetId]);
    expect(merged.spills).toEqual([{ mapIds: ["map_east"], keys: ["tilesets"] }]);
  });

  // 실측(2026-09-23 같은 실행): author_npc_cast 가 맵 NPC 를 세계관(world) 의 character 개체와
  // locatedIn 관계로 등록했는데 병합이 world 를 버렸다. 개체가 맵 이벤트를 refs 로 가리키는 정의다.
  it("묶음이 세계관에 새로 등록한 개체·관계는 함께 옮기고, 기존 개체 수정은 버린다", () => {
    const base = seed();
    const ctx = { project: clone(base) };
    expect(runTool(ctx, "place_npc", { mapId: "map_east", id: "npc_a", x: 5, y: 5, name: "민우", pages: [{ lines: ["..."] }] }).ok).toBe(true);
    const npc = ctx.project.maps.map_east?.events.find((event) => event.id === "npc_a");
    const pageId = npc?.pages?.[0]?.id;
    expect(pageId).toBeTruthy();
    const cast = runTool(ctx, "author_npc_cast", { mapId: "map_east", residents: [{ eventId: "npc_a", name: "민우", role: "주민", summary: "마을 사람", pages: [{ pageId, lines: ["안녕"] }] }] });
    expect(cast.ok, cast.summary).toBe(true);
    expect(ctx.project.world?.entities.length).toBeGreaterThan(0);

    const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project: ctx.project }]);
    expect(merged.project.world).toEqual(ctx.project.world);
    expect(merged.spills).toEqual([]);
    expect(commitChangeset(merged.project, base).ok).toBe(true);

    // 이미 있던 개체를 고친 것은 범위 밖 편집이다.
    const edited = clone(merged.project);
    edited.world = { ...edited.world!, entities: edited.world!.entities.map((entity, index) => (index === 0 ? { ...entity, summary: "남이 고친 요약" } : entity)) };
    const again = mergeMapBundles(merged.project, [{ mapIds: ["map_east"], project: edited }]);
    expect(again.project.world).toEqual(merged.project.world);
    expect(again.spills).toEqual([{ mapIds: ["map_east"], keys: ["world"] }]);
  });

  // 경계 고정(2026-09-23 같은 실행의 나머지 spill): 제목·저자·장르·해상도·세계관 정본은 맵이 가리키지 않는
  // 게임 전체 설정이다. 비어 있던 것을 채웠어도 «묶음이 만든 정의» 가 아니다 — 버리고 보고한다.
  it("게임 전체 설정(제목·장르·해상도·세계관 정본)은 옮기지 않고 spill 로 보고한다", () => {
    const base = seed();
    const ctx = { project: clone(base) };
    expect(runTool(ctx, "set_world_canon", { canon: { name: "안개골 살인사건", premise: "안개 낀 마을의 살인" } }).ok).toBe(true);
    expect(runTool(ctx, "set_project_genre", { genre: "story-cutscene" }).ok).toBe(true);
    expect(runTool(ctx, "set_project_settings", { title: "안개골 살인사건", author: "AI", playResolution: { width: 640, height: 480 } }).ok).toBe(true);
    expect(runTool(ctx, "configure_time_system", { enabled: true }).ok).toBe(true);

    const merged = mergeMapBundles(base, [{ mapIds: ["map_east"], project: ctx.project }]);

    expect(merged.spills).toEqual([{ mapIds: ["map_east"], keys: ["meta", "system", "worldCanon"] }]);
    expect(merged.project.meta).toEqual(base.meta);
    expect(merged.project.worldCanon).toEqual(base.worldCanon);
    expect(merged.project.system).toEqual({ ...base.system, timeSystem: ctx.project.system.timeSystem });
  });

  // team-mvp-revive: 빈 프로젝트의 시작 맵은 트리 뿌리라 build_world 의 장소 맵이 그 자식이 된다. 팀은 장소 맵을 따로 맡긴다.
  it("세계 노드는 따로 맡은 맵이라 시작 맵(트리 뿌리) 묶음·자물쇠에서 빠지고, 실내는 남는다", () => {
    const base = seed();
    base.worldGraph = { nodes: [{ mapId: base.startMapId, role: "town" }, { mapId: "map_east", role: "dungeon" }], edges: [] } as unknown as Project["worldGraph"];
    base.maps.map_east_inner = { ...clone(base.maps.map_east!), id: "map_east_inner", name: "동쪽 실내" };
    base.mapTree.children.find((node) => node.mapId === "map_east")!.children.push({ mapId: "map_east_inner", children: [] });
    const root = base.mapTree.mapId;
    expect(worldNodeMapIds(base).sort()).toEqual([base.startMapId, "map_east"].sort());
    const independent = worldNodeMapIds(base).filter((id) => id !== root);
    expect(mapBundleIds(base, root).sort()).toEqual([root, "map_east", "map_east_inner", "map_west"].sort());
    expect(mapBundleIds(base, root, independent).sort()).toEqual([root, "map_west"].sort());
    expect(mapRunBundleIds(base, [root], independent).sort()).toEqual([root, "map_west"].sort());
    expect(mapRunBundleIds(base, ["map_east_inner"], [root, "map_east"]).sort()).toEqual(["map_east_inner"]);

    const locks = createMapRunLocks();
    const town = locks.acquire("p", mapRunBundleIds(base, [root], independent), "town", independent);
    expect(town.ok).toBe(true);
    locks.refreshBundles("p", base);
    expect(locks.acquire("p", mapRunBundleIds(base, ["map_east"]), "east").ok).toBe(true);
    // 독립 목록 없이 잡은 시작 맵은 예전처럼 모든 맵을 잠근다.
    const legacy = createMapRunLocks();
    expect(legacy.acquire("p", mapRunBundleIds(base, [root]), "town").ok).toBe(true);
    expect(legacy.acquire("p", mapRunBundleIds(base, ["map_east"]), "east").ok).toBe(false);
  });

  it("같은 맵이라도 겹치지 않는 드래그 영역끼리는 동시에 잠그고, 겹치거나 맵 전체 요청과는 충돌한다", () => {
    const base = seed();
    const root = base.mapTree.mapId;
    const locks = createMapRunLocks();
    const left = locks.acquire("p", [root], "left", [], { mapId: root, x: 0, y: 0, width: 4, height: 4 });
    expect(left.ok).toBe(true);
    // 경계가 맞닿은 인접 영역은 겹치지 않으므로 동시 허용.
    const right = locks.acquire("p", [root], "right", [], { mapId: root, x: 4, y: 0, width: 4, height: 4 });
    expect(right.ok).toBe(true);
    // refreshBundles 가 영역 락을 하위 맵까지 확장하지 않는다.
    locks.refreshBundles("p", base);
    const child = locks.acquire("p", ["map_east"], "east");
    expect(child.ok).toBe(true);
    // 겹치는 영역과 맵 전체 요청은 거절된다.
    expect(locks.acquire("p", [root], "overlap", [], { mapId: root, x: 3, y: 2, width: 3, height: 3 }).ok).toBe(false);
    expect(locks.acquire("p", [root], "whole").ok).toBe(false);
    if (left.ok) left.release();
    if (right.ok) right.release();
    if (child.ok) child.release();
    expect(locks.acquire("p", [root], "whole-after").ok).toBe(true);
  });

  it("releaseSignal 은 그 신호에 묶인 청구만 풀고, 늦게 푼 옛 청구는 새 청구를 지우지 않는다", () => {
    const locks = createMapRunLocks();
    const signal = new AbortController().signal;
    const first = locks.acquire("p", ["map-a"], "old");
    expect(first.ok).toBe(true);
    if (first.ok) locks.bindSignal(signal, first.release);
    locks.releaseSignal(signal);
    const next = locks.acquire("p", ["map-a"], "new");
    expect(next.ok).toBe(true);
    if (first.ok) first.release();
    expect(locks.acquire("p", ["map-a"], "third").ok).toBe(false);
    if (next.ok) next.release();
  });

  it("시작 맵 작업이 도는 동안 새 맵 요청은 0초 거절 대신 잠금이 풀릴 때까지 기다린다(2026-11-30)", async () => {
    // 시작 맵은 맵 트리의 뿌리라 그 묶음이 새로 만든 맵까지 품는다. 채팅 대기열은 맵 id 하나로만 줄 세우므로
    // 새 맵 스레드는 대기열을 바로 통과하고, 예전에는 여기서 「같은 맵의 조수 작업이 이미 진행 중」으로 버려졌다.
    const ctx = { project: seed() };
    const root = ctx.project.mapTree.mapId;
    const locks = createMapRunLocks();
    const start = locks.acquire("p", mapRunBundleIds(ctx.project, [root]), "start-map");
    expect(start.ok).toBe(true);
    const created = runTool(ctx, "create_map", { id: "map_new", name: "새 맵", width: 60, height: 48 });
    expect(created.ok).toBe(true);
    const attempt = () => {
      locks.refreshBundles("p", ctx.project);
      return locks.acquire("p", mapRunBundleIds(ctx.project, ["map_new"]), "new-map");
    };
    expect(attempt().ok).toBe(false);
    const onWait = vi.fn();
    let settled: unknown = "pending";
    const waiting = acquireWhenFree(locks, attempt, null, onWait).then((claim) => { settled = claim; return claim; });
    await Promise.resolve();
    await Promise.resolve();
    expect(onWait).toHaveBeenCalledTimes(1);
    expect(settled).toBe("pending");
    if (start.ok) start.release();
    const claim = await waiting;
    expect(claim?.ok).toBe(true);
    // 기다리다 끊긴 요청은 잠금을 잡지 않고 null 로 끝난다.
    const aborted = new AbortController();
    const cancelled = acquireWhenFree(locks, () => locks.acquire("p", ["map_new"], "late"), aborted.signal);
    aborted.abort();
    expect(await cancelled).toBeNull();
    // 이미 끊긴 신호는 비어 있는 맵도 잡지 않고, onWait 안에서 끊겨도 잡지 않는다.
    expect(await acquireWhenFree(locks, () => locks.acquire("p", ["map_east"], "dead"), aborted.signal)).toBeNull();
    const midWait = new AbortController();
    expect(await acquireWhenFree(locks, () => locks.acquire("p", ["map_new"], "mid"), midWait.signal, () => midWait.abort())).toBeNull();
    claim?.release();
    expect(locks.acquire("p", [root], "after").ok).toBe(true);
  });

  it("드래그 영역 쓰기 가드는 영역 안 타일·이벤트 변경만 허용하고 영역 밖·다른 맵 변경을 거부한다", () => {
    const base = seed();
    const root = base.mapTree.mapId;
    const region = { mapId: root, x: 1, y: 1, width: 3, height: 3 };
    const mapWidth = base.maps[root]!.width;

    // 영역 안 타일과 이벤트 추가는 허용.
    const inside = clone(base);
    inside.maps[root]!.lowerTiles[2 * mapWidth + 2] = 7;
    inside.maps[root]!.events = [...inside.maps[root]!.events, {
      id: "ev_in", name: "안쪽", x: 3, y: 3, trigger: { kind: "action" }, commands: [],
    } as unknown as Project["maps"][string]["events"][number]];
    expect(findRegionWriteViolation(base, inside, region, "paint_tiles")).toBeNull();

    // 영역 밖 타일 변경은 거부.
    const outsideTile = clone(base);
    outsideTile.maps[root]!.lowerTiles[0] = 9;
    expect(findRegionWriteViolation(base, outsideTile, region, "paint_tiles")?.ok).toBe(false);

    // 영역 밖 이벤트 배치는 거부.
    const outsideEvent = clone(base);
    outsideEvent.maps[root]!.events = [...outsideEvent.maps[root]!.events, {
      id: "ev_out", name: "바깥", x: 4, y: 1, trigger: { kind: "action" }, commands: [],
    } as unknown as Project["maps"][string]["events"][number]];
    expect(findRegionWriteViolation(base, outsideEvent, region, "create_event")?.ok).toBe(false);

    // 다른 맵 수정 및 대상 맵 타일셋 변경도 거부.
    const otherMap = clone(base);
    otherMap.maps.map_east!.name = "바뀐 동쪽";
    expect(findRegionWriteViolation(base, otherMap, region, "rename_map")?.ok).toBe(false);

    const changedTileset = clone(base);
    changedTileset.maps[root]!.tilesetId = "other_tileset";
    expect(findRegionWriteViolation(base, changedTileset, region, "set_map_tileset")?.ok).toBe(false);

    const changedTileSize = clone(base);
    changedTileSize.maps[root]!.tileSize = (base.maps[root]!.tileSize ?? 16) + 16;
    expect(findRegionWriteViolation(base, changedTileSize, region, "resize_tile")?.ok).toBe(false);

    const sharedTilesetId = base.maps[root]!.tilesetId;
    if (base.tilesets[sharedTilesetId]) {
      const modifiedSharedTileset = clone(base);
      modifiedSharedTileset.tilesets[sharedTilesetId] = { ...modifiedSharedTileset.tilesets[sharedTilesetId]!, tileSize: 32 };
      expect(findRegionWriteViolation(base, modifiedSharedTileset, region, "edit_tileset")?.ok).toBe(false);

      // 빈 맵 첫 저작 때 settleProjectLook 이 최초 1회 부여하는 look 은 허용하고, 기존 look 변경·삭제만 차단한다.
      const baseNoLook = clone(base);
      delete baseNoLook.tilesets[sharedTilesetId]!.look;
      const firstLookAssigned = clone(baseNoLook);
      firstLookAssigned.tilesets[sharedTilesetId] = {
        ...firstLookAssigned.tilesets[sharedTilesetId]!,
        look: { textureKey: "beodeul_city_looks", surface: "meadow" },
      };
      firstLookAssigned.maps[root]!.events = [...firstLookAssigned.maps[root]!.events, {
        id: "ev_first_npc", name: "주민", x: 2, y: 2, trigger: { kind: "action" }, commands: [],
      } as unknown as Project["maps"][string]["events"][number]];
      expect(findRegionWriteViolation(baseNoLook, firstLookAssigned, region, "add_people")).toBeNull();

      const mutatedExistingLook = clone(firstLookAssigned);
      mutatedExistingLook.tilesets[sharedTilesetId] = {
        ...mutatedExistingLook.tilesets[sharedTilesetId]!,
        look: { textureKey: "beodeul_city_looks", surface: "autumn" },
      };
      expect(findRegionWriteViolation(firstLookAssigned, mutatedExistingLook, region, "edit_tileset")?.ok).toBe(false);
    }
  });

  it("시작 맵 담당이 따로 맡은 세계 노드를 바꾼 것은 옮기지 않고, 그 맵 담당의 결과를 남긴다", () => {
    const base = seed();
    base.worldGraph = { nodes: [{ mapId: base.startMapId, role: "town" }, { mapId: "map_east", role: "dungeon" }], edges: [] } as unknown as Project["worldGraph"];
    const root = base.mapTree.mapId;
    const east = clone(base);
    east.maps.map_east!.name = "동쪽 (담당)";
    const town = clone(base);
    town.maps[root]!.name = "마을 (담당)";
    town.maps.map_east!.name = "동쪽 (마을 담당이 건드림)";
    const merged = mergeMapBundles(base, [
      { mapIds: ["map_east"], project: east, independentMapIds: [root] },
      { mapIds: [root], project: town, independentMapIds: ["map_east"] },
    ]);
    expect(merged.project.maps.map_east!.name).toBe("동쪽 (담당)");
    expect(merged.project.maps[root]!.name).toBe("마을 (담당)");
    expect(merged.conflicts).toEqual([]);
    expect(merged.spills.flatMap((spill) => spill.keys)).toContain("maps.map_east");
  });

  // team-mvp-revive: 담당이 자기 맵을 생성기로 다시 지으면 다른 맵 문의 도착 칸이 벽·맵 밖이 된다. 팀 finish 가 돌아오는 문 옆으로 한 번 맞춘다.
  it("세계 문 도착 칸을 목적지 맵의 돌아오는 문 옆 걸을 수 있는 칸으로 옮기고, 맞는 문은 두지 않는다", () => {
    const base = seed();
    const start = base.startMapId!;
    base.worldGraph = { nodes: [{ mapId: start, role: "town" }, { mapId: "map_east", role: "dungeon" }], edges: [] } as unknown as Project["worldGraph"];
    const gate = (id: string, x: number, y: number, mapId: string, tx: number, ty: number) => ({ id, name: id, x, y, trigger: { kind: "playerTouch" }, commands: [],
      pages: [{ id: `${id}_p0`, name: id, conditions: [], graphic: { transparent: true }, trigger: { kind: "playerTouch" }, priority: "below",
        movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [{ kind: "transfer", mapId, x: tx, y: ty }] }] }) as unknown as Project["maps"][string]["events"][number];
    base.maps[start]!.events = [gate("ev_world_gate_1", 3, 3, "map_east", 19, 15)];
    base.maps.map_east!.events = [gate("ev_world_gate_2", 5, 5, start, 3, 4)];
    expect(repairWorldTransfers(base)).toHaveLength(1);
    const fixed = base.maps[start]!.events[0]!.pages![0]!.commands[0] as { x: number; y: number };
    expect(Math.max(Math.abs(fixed.x - 5), Math.abs(fixed.y - 5))).toBe(1);
    expect(repairWorldTransfers(base)).toEqual([]);
    // 페이지 없이 commands 만 가진 문도 같은 셈이다.
    base.maps[start]!.events = [{ ...gate("ev_world_gate_3", 3, 3, "map_east", 19, 15), pages: undefined, commands: [{ kind: "transfer", mapId: "map_east", x: 19, y: 15 }] } as unknown as Project["maps"][string]["events"][number]];
    expect(repairWorldTransfers(base)).toHaveLength(1);
    // 선택지 분기 안의 transfer 도 같은 셈이다.
    base.maps[start]!.events = [{ ...gate("ev_world_gate_4", 3, 3, "map_east", 0, 0), pages: [{ id: "p", name: "p", conditions: [], trigger: { kind: "playerTouch" }, commands: [{ kind: "choices", options: [{ label: "간다", branch: [{ kind: "transfer", mapId: "map_east", x: 19, y: 15 }] }] }] }] } as unknown as Project["maps"][string]["events"][number]];
    expect(repairWorldTransfers(base)).toHaveLength(1);
  });

  it("NDJSON 디코더는 조각 경계와 깨진 줄을 견딘다", () => {
    const events: string[] = [];
    const decoder = createPiAgentLineDecoder((event) => events.push(event.type));
    const wire = encodePiAgentEvent({ type: "turn", index: 1 }) + encodePiAgentEvent({ type: "assistant", text: "안녕" });
    decoder.push(wire.slice(0, 7));
    decoder.push(wire.slice(7));
    decoder.push("{not json\n");
    decoder.push('{"type":"error","message":"x"}');
    decoder.flush();
    expect(events).toEqual(["turn", "assistant", "error"]);
  });

  it("mergeMapBundles 는 건드리지 않은 지연 번들 타일셋 getter 를 깨우지 않는다", () => {
    const base = createBlankProject();
    let lazyWoke = 0;
    registerLazyDefaultTileset(base.tilesets, "__lazy_probe__", () => {
      lazyWoke += 1;
      return base.tilesets.beodeul_city!;
    });
    const nextMap = { ...base.maps[base.startMapId!]!, lowerTiles: base.maps[base.startMapId!]!.lowerTiles.slice() };
    nextMap.lowerTiles[0] = 7;
    const edited: Project = {
      ...base,
      tilesets: copyTilesetDictionaryPreservingLazy(base.tilesets),
      maps: { ...base.maps, [base.startMapId!]: nextMap },
    };
    const merged = mergeMapBundles(base, [{ mapIds: [base.startMapId!], project: edited }]);
    expect(lazyWoke).toBe(0);
    expect(merged.spills).toEqual([]);
    expect(merged.project.maps[base.startMapId!]!.lowerTiles[0]).toBe(7);
    expect(pendingDefaultTilesetBuilder(merged.project.tilesets, "__lazy_probe__")).toBeTypeOf("function");
  });

  it("드래그 영역 쓰기 가드는 이번 턴 자식 맵 생성·후속 편집·왕복 복귀 문을 허용한다", () => {
    const base = createStarterBlankProject({ tilesetId: "beodeul_city" });
    const startId = base.startMapId;
    const region = { mapId: startId, x: 2, y: 2, width: 10, height: 9 };
    const turnStartMapIds = new Set(Object.keys(base.maps));
    const ctx = { project: clone(base), currentMapId: startId, lockRegion: region, assistantRun: true };

    const built = runTool(ctx, "build_region_place", {
      mapId: startId,
      region: { x: region.x, y: region.y, width: region.width, height: region.height },
      kind: "weapon_shop",
      name: "강철 무기점",
    });
    expect(built.ok, built.summary).toBe(true);
    expect(findRegionWriteViolation(base, ctx.project, region, "build_region_place", turnStartMapIds)).toBeNull();

    const childMapId = (built.data as { interiorMapId: string }).interiorMapId;
    expect(childMapId).toBeTruthy();

    // 같은 드래그 턴 안의 후속 호출이 방금 만든 자식 실내 맵을 편집해도 turnStartMapIds 기준으로 허용된다.
    const afterBuild = clone(ctx.project);
    const chestRes = runTool(ctx, "place_chest", {
      mapId: childMapId,
      x: 3,
      y: 4,
      contents: { gold: 50 },
    });
    expect(chestRes.ok, chestRes.summary).toBe(true);
    expect(findRegionWriteViolation(afterBuild, ctx.project, region, "place_chest", turnStartMapIds)).toBeNull();

    // 타일셋 기존 슬롯(< prevTs.count)에 새 tileGraft 를 덮어쓰는 것은 다른 맵 타일을 깨뜨리므로 거부하고, 끝 슬롯(>= prevTs.count) 이식만 허용한다.
    const tsId = base.maps[startId]!.tilesetId;
    const prevCount = base.tilesets[tsId]!.count;
    const overwriteExistingSlot = clone(base);
    overwriteExistingSlot.tilesets[tsId] = {
      ...overwriteExistingSlot.tilesets[tsId]!,
      tileGrafts: [...(overwriteExistingSlot.tilesets[tsId]!.tileGrafts ?? []), {
        targetTile: Math.max(0, prevCount - 1),
        sourceTilesetId: "beodeul_city",
        sourceTile: 0,
      } as NonNullable<Project["tilesets"][string]["tileGrafts"]>[number]],
    };
    expect(findRegionWriteViolation(base, overwriteExistingSlot, region, "graft_tileset")?.ok).toBe(false);

    // 드래그 영역 잠금(ctx.lockRegion) 도구 실행은 공유 타일셋 전체 겉모습(look)을 즉흥 확정하지 않으며(toolRunner 가 settleProjectLook 을 건너뛴다),
    // 기존에 확정된 look 을 바꾸는 호출은 regionWriteGuard 가 차단한다.
    const lockedCtx = { project: clone(base), currentMapId: startId, assistantRun: true, lockRegion: region, lookKey: "test-game-key" };
    const lockedRes = runTool(lockedCtx, "fill_region", { mapId: startId, rect: { x: region.x, y: region.y, w: 3, h: 3 }, material: "길", layer: "lower" });
    expect(lockedRes.ok, lockedRes.summary).toBe(true);
    expect(lockedCtx.project.tilesets[tsId]!.look).toBeUndefined();
    expect(findRegionWriteViolation(base, lockedCtx.project, region, "fill_region")).toBeNull();
  });

  it("allowRegionGlobals 옵션은 드래그 영역의 퀘스트·서사 플래그·엔딩·세션·타이틀·DB 수정을 spill 없이 병합하고 3-way base 로 보존한다", () => {
    const base = createStarterBlankProject({ tilesetId: "beodeul_city" });
    const mapId = base.startMapId;
    const ctx = { project: clone(base), currentMapId: mapId, assistantRun: true };

    expect(runTool(ctx, "set_session_start", { gold: 200, inventory: { item_potion: 3 } }).ok).toBe(true);
    expect(runTool(ctx, "upsert_item", { item: { id: "item_potion", name: "회복 포션", price: 25 } }).ok).toBe(true);
    expect(runTool(ctx, "declare_story_flag", { id: "sw_peace_won", name: "평화 되찾음" }).ok).toBe(true);
    expect(runTool(ctx, "define_ending", {
      id: "ending_peace",
      name: "평화 엔딩",
      epilogue: [{ kind: "say", speaker: "촌장", text: "평화가 찾아왔네!" }],
    }).ok).toBe(true);
    expect(runTool(ctx, "set_title_screen", { title: "드래그 연대기", subtitle: "왕도 모험" }).ok).toBe(true);

    const merged = mergeMapBundles(base, [{ mapIds: [mapId], project: ctx.project, base }], { allowRegionGlobals: true });
    expect(merged.spills).toEqual([]);
    expect(merged.project.session.gold).toBe(200);
    expect(merged.project.database.items.find((i) => i.id === "item_potion")?.price).toBe(25);
    expect(merged.project.storyFlags?.some((f) => f.id === "sw-peace-won")).toBe(true);
    expect(merged.project.endings?.some((e) => e.id === "ending_peace")).toBe(true);
    expect(merged.project.system.titleScreen?.logoSubtitle).toBe("왕도 모험");

    // 다른 병렬 워커가 초기 base(session.gold=0) 에서 맵만 수정한 결과를 이미 반영된 publication(merged.project) 위에 얹어도 앞서 발행된 전역 변경이 되돌려지지 않는다.
    const secondWorker = clone(base);
    secondWorker.maps[mapId]!.lowerTiles[0] = 9;
    const afterSecond = mergeMapBundles(
      merged.project,
      [{ mapIds: [mapId], project: secondWorker, base }],
      { allowRegionGlobals: true },
    );
    expect(afterSecond.project.session.gold).toBe(200);
    expect(afterSecond.project.endings?.some((e) => e.id === "ending_peace")).toBe(true);
    expect(afterSecond.project.maps[mapId]!.lowerTiles[0]).toBe(9);
  });

  it("lockRegion 컨텍스트는 fill_region 벽 틈 확장을 클리핑하고 v2BaselineGameKeys 는 이번 요청 미충족을 면제하지 않는다", () => {
    const base = createStarterBlankProject({ tilesetId: "beodeul_city" });
    const mapId = base.startMapId;
    const ctxSetup = { project: clone(base), currentMapId: mapId, assistantRun: true };
    expect(runTool(ctxSetup, "build_region_place", {
      mapId,
      region: { x: 2, y: 1, width: 10, height: 9 },
      kind: "house",
      name: "집",
    }).ok).toBe(true);

    const beforeRoad = clone(ctxSetup.project);
    const roadRegion = { mapId, x: 2, y: 10, width: 12, height: 2 };
    const ctxRoad = { project: clone(beforeRoad), currentMapId: mapId, lockRegion: roadRegion, assistantRun: true };
    const roadRes = runTool(ctxRoad, "fill_region", {
      mapId,
      rect: { x: roadRegion.x, y: roadRegion.y, w: roadRegion.width, h: roadRegion.height },
      material: "길",
      layer: "lower",
    });
    expect(roadRes.ok, roadRes.summary).toBe(true);
    expect(findRegionWriteViolation(beforeRoad, ctxRoad.project, roadRegion, "fill_region")).toBeNull();
    const roadW = ctxRoad.project.maps[mapId]!.width;
    const changedInside = Array.from({ length: roadRegion.width * roadRegion.height }, (_, idx) => {
      const rx = roadRegion.x + (idx % roadRegion.width);
      const ry = roadRegion.y + Math.floor(idx / roadRegion.width);
      const cell = ry * roadW + rx;
      return ctxRoad.project.maps[mapId]!.lowerTiles[cell] !== beforeRoad.maps[mapId]!.lowerTiles[cell];
    }).some(Boolean);
    expect(changedInside).toBe(true);

    const task = "여기 보스전과 엔딩 만들어 줘";
    const missingEndingProblems = gateProblems(gameContentProblems(base, base, task, new Set(["ending"] as const)).filter((f) => f.id === "엔딩"));
    expect(missingEndingProblems.length).toBeGreaterThan(0);
    const baselineKeys = v2BaselineGameKeys(base, task);
    for (const p of missingEndingProblems) {
      expect(baselineKeys.has(p.key)).toBe(false);
      if (p.textKey) expect(baselineKeys.has(p.textKey)).toBe(false);
    }
  });

  it("조수 내부 장부(assistantTodo) 변경은 mapBundleSpill·mergeMapBundles 에서 범위 밖 spill 로 보고하지 않는다", () => {
    const base = seed();
    const withTodoOnly = clone(base);
    (withTodoOnly as Project & { assistantTodo?: unknown }).assistantTodo = {
      version: 1,
      task: "조난자 이벤트",
      at: 1,
      items: [],
      memory: { resume: { key: "run-1", task: "조난자 이벤트", applied: [] } },
    };
    expect(mapBundleSpill(base, withTodoOnly, ["map_east"])).toEqual([]);
    const mergedNoOp = mergeMapBundles(base, [{ mapIds: ["map_east"], project: withTodoOnly, base }]);
    expect(mergedNoOp.spills).toEqual([]);
    expect(changedProjectKeys(base, mergedNoOp.project)).toEqual([]);

    // 실제 범위 밖 편집(map_west)은 여전히 spill 로 잡되 assistantTodo 는 끼워 넣지 않는다.
    const withSpillAndTodo = clone(withTodoOnly);
    withSpillAndTodo.maps.map_west!.name = "범위 밖 수정";
    const mergedWithSpill = mergeMapBundles(base, [{ mapIds: ["map_east"], project: withSpillAndTodo, base }]);
    expect(mergedWithSpill.spills).toEqual([{ mapIds: ["map_east"], keys: ["maps.map_west"] }]);
  });
});
