import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { runTool } from "@/editor/tools/toolRunner";
import { resolveFlatCliffSpec } from "@/editor/flatGridTerrain";
import { autotileGroupsForTileset } from "@/project/defaults/autotileGroups";
import { setLayerTileAt, layerTileAt } from "@/project/mapLayers";
import { v2ToolPool, declaredToolGroups } from "@/ai/v2/request/toolGroups";
import { runMachineChecks } from "@/ai/v2/judge/machineChecks";
import { vqaFixCall } from "@/ai/v2/judge/vqa";
import { isolateTimers } from "./mergedTeardown";

let cachedBlankProject: ReturnType<typeof createBlankProject> | null = null;

function makeOutdoorProject(width = 30, height = 22) {
  const base = (cachedBlankProject ??= createBlankProject());
  const project: ReturnType<typeof createBlankProject> = {
    ...base,
    maps: structuredClone(base.maps),
    tilesets: { ...base.tilesets },
    startPos: { x: 2, y: height - 3 },
  };
  const mapId = project.startMapId;
  const map = project.maps[mapId]!;
  map.width = width;
  map.height = height;
  map.lowerTiles = new Array<number>(width * height).fill(737);
  map.upperTiles = new Array<number>(width * height).fill(-1);
  delete map.lowerOverlayTiles;
  delete map.upperOverlayTiles;
  delete map.relief;
  delete map.structurePlacements;
  delete map.terrainDesign;
  map.events = [];
  return { project, mapId };
}

describe("AI 기존 엉망 지형 감사·복구·오토타일 다듬기 (audit_terrain / repair_terrain / polish_terrain)", () => {
  isolateTimers();

  it("깨진 절벽·평지 투명벽(557)·직각 호수·물/절벽 위 나무·고립 고원을 audit_terrain 으로 탐지하고 repair_terrain 으로 집터를 보존하며 0결함으로 복구한다", () => {
    const { project, mapId } = makeOutdoorProject(32, 24);
    const ctx = { project };
    const map = () => ctx.project.maps[mapId]!;
    const ts = () => ctx.project.tilesets[map().tilesetId]!;

    // 1. 정상 1단 언덕 2개(좌: 집 + 파손 대상, 우: 완전 봉쇄된 고립 고원) + 집 배치
    expect(runTool(ctx, "sculpt_relief", {
      mapId,
      ops: [
        { op: "rect", rect: [5, 3, 21, 13], h: 1 },
        { op: "rect", rect: [24, 2, 30, 9], h: 1 },
      ],
    }, { dryRun: false }).ok).toBe(true);

    const inspected = runTool(ctx, "inspect_terrain", { mapId }, { dryRun: false });
    const kitId = (inspected.data as { houseKits?: { id: string }[] }).houseKits?.[0]?.id;
    expect(kitId).toBeTruthy();

    const house = runTool(ctx, "place_terrain_house", {
      mapId,
      kitId,
      anchor: { x: 13, y: 9 },
    }, { dryRun: false });
    expect(house.ok, house.summary).toBe(true);
    const doorFront = (house.data as { doorFront: { x: number; y: number } }).doorFront;

    // 2. 의도적으로 지형을 망가뜨린다:
    const m = map();
    const w = m.width;
    // (a) 평지에 고아 절벽 조각 + 공중 계단 + 보이지 않는 충돌 벽(557)
    setLayerTileAt(m, 1, 18 * w + 5, 572); // rimNW
    setLayerTileAt(m, 1, 18 * w + 6, 4631); // southUpper only (잘린 절벽)
    setLayerTileAt(m, 1, 18 * w + 7, 5256); // 공중 계단
    setLayerTileAt(m, 2, 19 * w + 4, 557); // 평지 잔류 투명벽
    setLayerTileAt(m, 2, 19 * w + 5, 557);
    // (b) 언덕 북쪽 테두리 1칸 지우기(구멍) + 테두리 오버레이 누락
    setLayerTileAt(m, 1, 3 * w + 9, 737);
    setLayerTileAt(m, 2, 3 * w + 10, -1);
    // (c) 직각 물(오토타일 미계산) + 1칸 톱니 물가 + 물 위 나무 수관 + 마른 땅 고아 다리
    const lakeshore = autotileGroupsForTileset(ts()).find((g) => g.id === "beodeul_lakeshore_grass");
    const rawWater = lakeshore?.variantMap["255"] ?? 34048;
    for (let y = 16; y <= 19; y += 1) {
      for (let x = 23; x <= 27; x += 1) {
        setLayerTileAt(m, 1, y * w + x, rawWater);
      }
    }
    setLayerTileAt(m, 1, 17 * w + 28, rawWater); // 1칸 톱니 물가
    setLayerTileAt(m, 3, 17 * w + 25, 260); // 물 위 상층 소품
    setLayerTileAt(m, 1, 20 * w + 15, 24121); // 마른 땅 고아 다리(2칸 덩어리)
    setLayerTileAt(m, 1, 20 * w + 16, 24122);
    // (d) 절벽 벽면 위 떠 있는 상층 소품
    setLayerTileAt(m, 3, 13 * w + 8, 260);

    // 3. audit_terrain 이 모든 결함을 잡는다
    const beforeAudit = runTool(ctx, "audit_terrain", { mapId }, { dryRun: false });
    expect(beforeAudit.ok, beforeAudit.summary).toBe(true);
    const beforeData = beforeAudit.data as { healthy: boolean; defects: { kind: string }[] };
    expect(beforeData.healthy).toBe(false);
    const kinds = new Set(beforeData.defects.map((d) => d.kind));
    expect(kinds.has("stray-solid-overlay")).toBe(true);
    expect(kinds.has("missing-rim-overlay")).toBe(true);
    expect(kinds.has("broken-cliff")).toBe(true);
    expect(kinds.has("autotile-seam")).toBe(true);
    expect(kinds.has("water-prop-conflict")).toBe(true);
    expect(kinds.has("cliff-prop-conflict")).toBe(true);
    expect(kinds.has("jagged-water-spur")).toBe(true);
    expect(kinds.has("orphan-bridge")).toBe(true);
    expect(kinds.has("unreachable-plateau")).toBe(true);

    // v2 machineChecks 도 terrain-health 실패를 보고한다
    const checksBefore = runMachineChecks(ctx.project, [mapId]);
    expect(checksBefore.some((c) => c.id === "terrain-health" && !c.ok)).toBe(true);

    // 4. repair_terrain 한 번으로 자동 복구
    const repaired = runTool(ctx, "repair_terrain", { mapId }, { dryRun: false });
    expect(repaired.ok, repaired.summary).toBe(true);
    const repData = repaired.data as { healthy: boolean; afterDefects: number; stats: { stairsAdded: number; cliffsHealed: number; strayOverlaysFixed: number; autotilesPolished: number } };
    expect(repData.healthy).toBe(true);
    expect(repData.afterDefects).toBe(0);
    expect(repData.stats.stairsAdded).toBeGreaterThanOrEqual(1);
    expect(repData.stats.cliffsHealed + repData.stats.strayOverlaysFixed).toBeGreaterThanOrEqual(2);
    expect(repData.stats.autotilesPolished).toBeGreaterThan(0);

    // 평지 투명벽(557)·고아 절벽·고아 다리(2칸 덩어리)가 깨끗이 사라졌다
    expect(layerTileAt(map(), 2, 19 * w + 4)).toBe(-1);
    expect(layerTileAt(map(), 1, 18 * w + 5)).toBe(737);
    expect(layerTileAt(map(), 1, 20 * w + 15)).toBe(737);
    expect(layerTileAt(map(), 1, 20 * w + 16)).toBe(737);

    // 기존 집이 보존됐고 출발점에서 문 앞까지 실제 걸어 닿는다
    expect(map().structurePlacements?.length).toBe(1);
    const access = runTool(ctx, "check_terrain_access", {
      mapId,
      from: ctx.project.startPos,
      targets: [doorFront],
    }, { dryRun: false });
    expect(access.ok, access.summary).toBe(true);
    expect((access.data as { reachable: boolean }).reachable).toBe(true);

    const checksAfter = runMachineChecks(ctx.project, [mapId]);
    expect(checksAfter.some((c) => c.id === "terrain-health" && !c.ok)).toBe(false);
  });

  it("polish_terrain 은 직각 오토타일만 다듬고 상층 소품·잠긴 칸 밖은 보존한다", () => {
    const { project, mapId } = makeOutdoorProject(20, 16);
    const ctx = { project };
    const m = ctx.project.maps[mapId]!;
    const ts = ctx.project.tilesets[m.tilesetId]!;
    const lakeshore = autotileGroupsForTileset(ts).find((g) => g.id === "beodeul_lakeshore_grass");
    const rawWater = lakeshore?.variantMap["255"] ?? 34048;

    for (let y = 5; y <= 9; y += 1) {
      for (let x = 6; x <= 11; x += 1) {
        setLayerTileAt(m, 1, y * m.width + x, rawWater);
      }
    }
    setLayerTileAt(m, 3, 2 * m.width + 2, 260); // unrelated upper tile

    const res = runTool(ctx, "polish_terrain", { mapId }, { dryRun: false });
    expect(res.ok, res.summary).toBe(true);
    expect((res.data as { changed: number }).changed).toBeGreaterThan(0);
    expect(layerTileAt(ctx.project.maps[mapId]!, 3, 2 * m.width + 2)).toBe(260);

    // 두 번째 호출은 멱등(0칸 변경)
    const second = runTool(ctx, "polish_terrain", { mapId }, { dryRun: false });
    expect((second.data as { changed: number }).changed).toBe(0);
  });

  it("repair_terrain(migrateLegacyRelief:true) 는 구 map.relief 언덕을 1:1 격자로 안전 전환하고 돌계단을 잇는다", () => {
    const { project, mapId } = makeOutdoorProject(26, 20);
    const map = project.maps[mapId]!;
    map.relief = { width: map.width, height: map.height, levels: new Array<number>(map.width * map.height).fill(0) };
    for (let y = 3; y <= 10; y += 1) {
      for (let x = 6; x <= 18; x += 1) {
        map.relief.levels[y * map.width + x] = 1;
      }
    }

    const ctx = { project };
    const repaired = runTool(ctx, "repair_terrain", { mapId, migrateLegacyRelief: true }, { dryRun: false });
    expect(repaired.ok, repaired.summary).toBe(true);
    expect(ctx.project.maps[mapId]!.relief).toBeUndefined();
    expect((repaired.data as { healthy: boolean; stats: { legacyMigrated: boolean; stairsAdded: number } }).healthy).toBe(true);
    expect((repaired.data as { stats: { legacyMigrated: boolean } }).stats.legacyMigrated).toBe(true);
    expect((repaired.data as { stats: { stairsAdded: number } }).stats.stairsAdded).toBeGreaterThanOrEqual(1);
  });

  it("v2 조수 풀·terrain kit·VQA fix 라우팅에 새 지형 감사/복구 도구가 모두 노출된다", () => {
    const pool = new Set(v2ToolPool());
    for (const name of [
      "audit_terrain", "repair_terrain", "polish_terrain",
      "read_relief", "sculpt_relief", "check_relief",
      "inspect_terrain", "design_terrain", "lay_terrain_road", "place_terrain_ramp", "check_terrain_access",
    ]) {
      expect(pool.has(name), `${name} missing from v2ToolPool`).toBe(true);
    }
    const groups = declaredToolGroups({
      wholeGame: false,
      editsBuilt: true,
      audio: { music: false, sound: false, musicAsked: false, musicOnly: false, soundOnly: false, only: false },
      combat: { mentioned: false, randomEncounters: false, grinding: false, encounters: false, foes: false, boss: false },
      kits: ["terrain"],
      topics: [],
    });
    expect(groups.terrain).toBe(true);
    expect(groups.extra).toContain("audit_terrain");
    expect(groups.extra).toContain("repair_terrain");
    expect(groups.extra).toContain("polish_terrain");
    expect(groups.extra).toContain("sculpt_relief");

    const fixHint = vqaFixCall({
      where: "맵 «버들항 외곽»",
      what: "남쪽 절벽이 깨져 있고 물 위에 나무가 떠 있으며 직각 물가 이음매가 보입니다",
      severity: "blocker",
      category: "terrain",
      target: { kind: "map", ref: "map_1" },
    });
    expect(fixHint).toContain("audit_terrain");
    expect(fixHint).toContain("repair_terrain");
  });

  it("적대적 엣지 케이스 A: 4칸 물 촉수·유령 waterDepth·frameLock·rect 격리·공중 계단을 통과한다", () => {
    // 1. 4칸 물 촉수 + 유령 waterDepth
    const p1 = makeOutdoorProject(26, 18);
    const ctx1 = { project: p1.project };
    const m1 = ctx1.project.maps[p1.mapId]!;
    const rawWater = autotileGroupsForTileset(ctx1.project.tilesets[m1.tilesetId]!).find((g) => g.id === "beodeul_lakeshore_grass")?.variantMap["255"] ?? 34048;
    for (let y = 5; y <= 11; y += 1) for (let x = 5; x <= 12; x += 1) setLayerTileAt(m1, 1, y * m1.width + x, rawWater);
    for (let x = 13; x <= 16; x += 1) setLayerTileAt(m1, 1, 8 * m1.width + x, rawWater); // 4-cell tentacle
    const staleDepth = new Array<number>(m1.width * m1.height).fill(0);
    staleDepth[2 * m1.width + 2] = 3; // dry grass stale waterDepth
    m1.terrainDesign = { waterDepth: staleDepth };

    const a1Before = runTool(ctx1, "audit_terrain", { mapId: p1.mapId }, { dryRun: false }).data as { defects: { kind: string }[] };
    expect(a1Before.defects.some((d) => d.kind === "stale-water-depth")).toBe(true);
    const r1 = runTool(ctx1, "repair_terrain", { mapId: p1.mapId }, { dryRun: false });
    expect(r1.ok, r1.summary).toBe(true);
    expect((r1.data as { healthy: boolean }).healthy).toBe(true);
    expect(layerTileAt(ctx1.project.maps[p1.mapId]!, 1, 8 * m1.width + 13)).toBe(737);
    expect(ctx1.project.maps[p1.mapId]!.terrainDesign?.waterDepth?.[2 * m1.width + 2] ?? 0).toBe(0);

    // 2. frameLock:true 는 수역 윤곽을 보존하면서 물 위 상층 소품만 안전하게 청소한다
    const p2 = makeOutdoorProject(20, 14);
    const ctx2 = { project: p2.project };
    const m2 = ctx2.project.maps[p2.mapId]!;
    for (let y = 4; y <= 8; y += 1) for (let x = 4; x <= 8; x += 1) setLayerTileAt(m2, 1, y * m2.width + x, rawWater);
    setLayerTileAt(m2, 1, 6 * m2.width + 9, rawWater);
    setLayerTileAt(m2, 3, 6 * m2.width + 6, 260);
    m2.terrainDesign = { frameLock: true };
    const r2 = runTool(ctx2, "repair_terrain", { mapId: p2.mapId }, { dryRun: false });
    expect(r2.ok, r2.summary).toBe(true);
    expect(layerTileAt(ctx2.project.maps[p2.mapId]!, 1, 6 * m2.width + 9)).toBe(rawWater);
    expect(layerTileAt(ctx2.project.maps[p2.mapId]!, 3, 6 * m2.width + 6)).toBe(-1);

    // 3. 부분 rect 격리 복구: rect 바깥의 고아 절벽·557 은 절대 건드리지 않는다
    const p3 = makeOutdoorProject(26, 16);
    const ctx3 = { project: p3.project };
    const m3 = ctx3.project.maps[p3.mapId]!;
    setLayerTileAt(m3, 1, 4 * m3.width + 4, 572);
    setLayerTileAt(m3, 2, 4 * m3.width + 5, 557);
    setLayerTileAt(m3, 1, 4 * m3.width + 20, 572);
    setLayerTileAt(m3, 2, 4 * m3.width + 21, 557);
    const r3 = runTool(ctx3, "repair_terrain", { mapId: p3.mapId, rect: { x: 0, y: 0, w: 10, h: 10 } }, { dryRun: false });
    expect(r3.ok, r3.summary).toBe(true);
    expect(layerTileAt(ctx3.project.maps[p3.mapId]!, 1, 4 * m3.width + 4)).toBe(737);
    expect(layerTileAt(ctx3.project.maps[p3.mapId]!, 2, 4 * m3.width + 5)).toBe(-1);
    expect(layerTileAt(ctx3.project.maps[p3.mapId]!, 1, 4 * m3.width + 20)).toBe(572);
    expect(layerTileAt(ctx3.project.maps[p3.mapId]!, 2, 4 * m3.width + 21)).toBe(557);

    // 4. 2×2 공중 계단 덩어리 탐지 및 완전 제거
    const p4 = makeOutdoorProject(20, 14);
    const ctx4 = { project: p4.project };
    const m4 = ctx4.project.maps[p4.mapId]!;
    setLayerTileAt(m4, 1, 5 * m4.width + 8, 1858);
    setLayerTileAt(m4, 1, 5 * m4.width + 9, 1862);
    setLayerTileAt(m4, 1, 6 * m4.width + 8, 2019);
    setLayerTileAt(m4, 1, 6 * m4.width + 9, 2022);
    const a4 = runTool(ctx4, "audit_terrain", { mapId: p4.mapId }, { dryRun: false }).data as { defects: { kind: string; count: number }[] };
    expect(a4.defects.some((d) => d.kind === "broken-cliff" && d.count === 4)).toBe(true);
    const r4 = runTool(ctx4, "repair_terrain", { mapId: p4.mapId }, { dryRun: false });
    expect(r4.ok && (r4.data as { healthy: boolean }).healthy).toBe(true);
    expect(layerTileAt(ctx4.project.maps[p4.mapId]!, 1, 5 * m4.width + 8)).toBe(737);
  });

  it("적대적 엣지 케이스 B: NPC 회피 계단·해자 우회 계단·던전 바닥 인식·집 문앞 구멍 복구를 통과한다", () => {
    // 5. 남쪽 절벽 중앙이 NPC 에 막혀도 우회 열에 돌계단 배치
    const p5 = makeOutdoorProject(28, 20);
    const ctx5 = { project: p5.project };
    const rawWater = autotileGroupsForTileset(ctx5.project.tilesets[ctx5.project.maps[p5.mapId]!.tilesetId]!).find((g) => g.id === "beodeul_lakeshore_grass")?.variantMap["255"] ?? 34048;
    expect(runTool(ctx5, "sculpt_relief", { mapId: p5.mapId, ops: [{ op: "rect", rect: [6, 3, 20, 12], h: 1 }] }, { dryRun: false }).ok).toBe(true);
    ctx5.project.maps[p5.mapId]!.events = [
      { id: "ev_g1", name: "경비1", x: 13, y: 12, trigger: { kind: "action" }, graphic: { kind: "none" }, priority: "same", commands: [], pages: [{ id: "p0", conditions: [], graphic: { kind: "none" }, trigger: { kind: "action" }, priority: "same", movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [] }] },
      { id: "ev_g2", name: "경비2", x: 14, y: 12, trigger: { kind: "action" }, graphic: { kind: "none" }, priority: "same", commands: [], pages: [{ id: "p0", conditions: [], graphic: { kind: "none" }, trigger: { kind: "action" }, priority: "same", movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [] }] },
    ];
    const r5 = runTool(ctx5, "repair_terrain", { mapId: p5.mapId }, { dryRun: false });
    expect(r5.ok && (r5.data as { healthy: boolean }).healthy).toBe(true);
    const acc5 = runTool(ctx5, "check_terrain_access", { mapId: p5.mapId, from: ctx5.project.startPos, targets: [{ x: 13, y: 7 }] }, { dryRun: false });
    expect((acc5.data as { reachable: boolean }).reachable).toBe(true);

    // 6. 남쪽 절벽 바로 아래가 호수 해자로 막혀 있으면 동/서/북 테두리 우회 디딤돌로 연결하고 오탐 없이 통과한다
    const p6 = makeOutdoorProject(26, 20);
    const ctx6 = { project: p6.project };
    expect(runTool(ctx6, "sculpt_relief", { mapId: p6.mapId, ops: [{ op: "rect", rect: [6, 4, 18, 12], h: 1 }] }, { dryRun: false }).ok).toBe(true);
    const m6 = ctx6.project.maps[p6.mapId]!;
    for (let y = 13; y <= 14; y += 1) for (let x = 5; x <= 19; x += 1) setLayerTileAt(m6, 1, y * m6.width + x, rawWater);
    const r6 = runTool(ctx6, "repair_terrain", { mapId: p6.mapId }, { dryRun: false });
    expect(r6.ok && (r6.data as { healthy: boolean }).healthy).toBe(true);
    const acc6 = runTool(ctx6, "check_terrain_access", { mapId: p6.mapId, from: ctx6.project.startPos, targets: [{ x: 12, y: 7 }] }, { dryRun: false });
    expect((acc6.data as { reachable: boolean }).reachable).toBe(true);

    // 7. 버들항 던전 모드(mining-valley-ground-cliff) 바닥 인식 및 고아 절벽 정리
    const p7 = makeOutdoorProject(26, 18);
    const m7 = p7.project.maps[p7.mapId]!;
    m7.name = "폐광 던전 1층";
    const dSpec = resolveFlatCliffSpec(p7.project.tilesets[m7.tilesetId]!, "dungeon")!;
    m7.lowerTiles.fill(dSpec.groundTile);
    const ctx7 = { project: p7.project };
    expect(runTool(ctx7, "sculpt_relief", { mapId: p7.mapId, ops: [{ op: "rect", rect: [5, 3, 18, 11], h: 1 }] }, { dryRun: false }).ok).toBe(true);
    setLayerTileAt(ctx7.project.maps[p7.mapId]!, 1, 14 * m7.width + 6, dSpec.rimNW);
    const a7Before = runTool(ctx7, "audit_terrain", { mapId: p7.mapId }, { dryRun: false }).data as { defects: { kind: string }[] };
    expect(a7Before.defects.some((d) => d.kind === "broken-cliff")).toBe(true);
    const r7 = runTool(ctx7, "repair_terrain", { mapId: p7.mapId }, { dryRun: false });
    expect(r7.ok && (r7.data as { healthy: boolean }).healthy).toBe(true);
    expect(dSpec.borderAndStairSet.has(layerTileAt(ctx7.project.maps[p7.mapId]!, 1, 14 * m7.width + 6))).toBe(false);

    // 8. 2단 고원 위 집 문앞(doorFront)에 뚫린 1칸 평지 구멍(737)을 집 보호 영역을 건드리지 않고 자동 복구한다
    const p8 = makeOutdoorProject(32, 22);
    const ctx8 = { project: p8.project };
    expect(runTool(ctx8, "sculpt_relief", { mapId: p8.mapId, ops: [{ op: "rect", rect: [2, 1, 24, 16], h: 1 }, { op: "rect", rect: [6, 3, 20, 12], h: 2 }] }, { dryRun: false }).ok).toBe(true);
    const kits8 = (runTool(ctx8, "inspect_terrain", { mapId: p8.mapId }, { dryRun: false }).data as { houseKits: { id: string }[] }).houseKits;
    const h8 = runTool(ctx8, "place_terrain_house", { mapId: p8.mapId, kitId: kits8[0]!.id, anchor: { x: 13, y: 9 } }, { dryRun: false });
    expect(h8.ok).toBe(true);
    const front8 = (h8.data as { doorFront: { x: number; y: number } }).doorFront;
    const m8 = ctx8.project.maps[p8.mapId]!;
    setLayerTileAt(m8, 1, front8.y * m8.width + front8.x, 737);
    const r8 = runTool(ctx8, "repair_terrain", { mapId: p8.mapId }, { dryRun: false });
    expect(r8.ok && (r8.data as { healthy: boolean }).healthy).toBe(true);
    expect(ctx8.project.maps[p8.mapId]!.structurePlacements?.length).toBe(1);
  });
});
