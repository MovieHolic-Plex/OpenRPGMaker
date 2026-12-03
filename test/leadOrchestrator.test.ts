import { describe, expect, it } from "vitest";
import {
  buildLeadSystemPrompt,
  createLeadOrchestratorTools,
  formatLeadWorkerSettlementSummary,
  LEAD_ORCHESTRATOR_TOOL_NAMES,
  LEAD_READ_TOOL_NAMES,
  type LeadActionEvent,
  type LeadWorkerSummary,
} from "@/ai/piAgent/leadOrchestrator";
import { createMapRunLocks, mapRunScope } from "@/ai/piAgent/mapRunLocks.mjs";
import { encodePiAgentEvent, parsePiAgentEventLine, type PiAgentEvent } from "@/ai/piAgent/protocol";
import type { GameMap, Project } from "@/project/types";

function makeMap(id: string, name: string, width: number, height: number, note?: string): GameMap {
  return {
    id,
    name,
    width,
    height,
    tilesetId: "beodeul_city",
    tileSize: 16,
    lowerTiles: new Array<number>(width * height).fill(0),
    upperTiles: new Array<number>(width * height).fill(-1),
    events: [],
    ...(note ? { note } : {}),
  };
}

function makeProject(): Project {
  const root = makeMap("map_town", "버들항 마을", 30, 20, "항구 중심 광장");
  const east = makeMap("map_east", "동쪽 숲", 24, 18);
  const eastInn = makeMap("map_east_inn", "숲 오두막", 12, 10);
  const west = makeMap("map_west", "서쪽 해변", 20, 15);
  return {
    schemaVersion: 1,
    meta: { title: "테스트 연대기", version: "0.1.0", author: "tester" },
    startMapId: "map_town",
    startX: 5,
    startY: 5,
    maps: {
      map_town: root,
      map_east: east,
      map_east_inn: eastInn,
      map_west: west,
    },
    mapTree: {
      mapId: "map_town",
      children: [
        { mapId: "map_east", children: [{ mapId: "map_east_inn", children: [] }] },
        { mapId: "map_west", children: [] },
      ],
    },
    tilesets: {},
    database: {
      actors: [],
      classes: [],
      skills: [],
      items: [],
      equipment: [],
      enemies: [],
      troops: [],
      states: [],
      elements: [],
      terrains: [],
      battleAnimations: [],
      skillChoreographies: [],
      battleCommands: [],
      equipmentSlots: [],
      characterAppearances: [],
    },
    switches: [],
    variables: [],
    commonEvents: [],
    quests: [],
    assets: { sprites: {}, uploaded: {} },
    system: {},
  } as unknown as Project;
}

function parseToolJson(result: { content: readonly { type: string; text?: string }[] }): Record<string, unknown> {
  const first = result.content.find((part) => part.type === "text");
  if (!first?.text) throw new Error("Expected text content from tool result");
  return JSON.parse(first.text) as Record<string, unknown>;
}

describe("leadOrchestrator", () => {
  it("exposes expected read and orchestrator tool names and provider-safe JSON schemas", () => {
    expect([...LEAD_READ_TOOL_NAMES]).toEqual([
      "get_project_summary",
      "get_map_region",
      "get_database_records",
      "get_event",
      "tile_query",
      "run_lint",
    ]);
    expect([...LEAD_ORCHESTRATOR_TOOL_NAMES]).toEqual([
      "delegate_worker",
      "list_workers",
      "inspect_worker",
      "cancel_worker",
    ]);

    const tools = createLeadOrchestratorTools(makeProject(), [], () => {});
    expect(tools.map((tool) => tool.name)).toEqual([...LEAD_ORCHESTRATOR_TOOL_NAMES]);

    type SchemaNode = {
      type?: unknown;
      oneOf?: unknown;
      anyOf?: unknown;
      enum?: unknown[];
      properties?: Record<string, SchemaNode>;
      items?: SchemaNode;
    };
    const checkSchema = (node: SchemaNode, isRoot: boolean): void => {
      expect(node.oneOf).toBeUndefined();
      expect(node.anyOf).toBeUndefined();
      if (node.type !== undefined) expect(typeof node.type).toBe("string");
      if (node.enum !== undefined) {
        expect(node.enum.length).toBeGreaterThan(0);
        expect(node.enum).not.toContain("");
      }
      if (!isRoot && node.type === "object") {
        expect(Object.keys(node.properties ?? {}).length).toBeGreaterThan(0);
      }
      for (const child of Object.values(node.properties ?? {})) checkSchema(child, false);
      if (node.items) checkSchema(node.items, false);
    };
    for (const tool of tools) checkSchema(tool.parameters as SchemaNode, true);
  });

  it("buildLeadSystemPrompt includes role rules, maps, currentMapId, selection, and workers snapshot", () => {
    const project = makeProject();
    const workers: LeadWorkerSummary[] = [
      {
        workerId: "w_run_1",
        ticketId: 7,
        title: "동쪽 숲 나무 배치",
        task: "동쪽 숲 외곽에 침엽수 배치",
        mapId: "map_east",
        mapName: "동쪽 숲",
        region: { x: 2, y: 3, width: 8, height: 6 },
        status: "running",
        action: "place_props 실행 중",
      },
      {
        workerId: "w_done_1",
        title: "서쪽 해변 NPC",
        task: "낚시꾼 배치",
        mapId: "map_west",
        mapName: "서쪽 해변",
        status: "done",
        summary: "낚시꾼 1명 배치 완료",
      },
    ];

    const parts = buildLeadSystemPrompt(project, {
      currentMapId: "map_east",
      selection: { mapId: "map_east", x: 4, y: 5, width: 6, height: 4 },
      workers,
    });
    const joined = parts.join("\n\n");

    expect(parts.length).toBeGreaterThanOrEqual(3);
    expect(joined).toContain("리드 오케스트레이터");
    expect(joined).toContain("delegate_worker");
    expect(joined).toContain("list_workers");
    expect(joined).toContain("inspect_worker");
    expect(joined).toContain("cancel_worker");
    expect(joined).toContain("테스트 연대기");
    expect(joined).toContain("map_town \"버들항 마을\" (30×20");
    expect(joined).toContain("[시작 맵]");
    expect(joined).toContain("[현재 보는 맵]");
    expect(joined).toContain("항구 중심 광장");
    expect(joined).toContain("x=4, y=5, width=6, height=4");
    expect(joined).toContain("w_run_1 #7");
    expect(joined).toContain("place_props 실행 중");
    expect(joined).toContain("w_done_1");
    expect(joined).toContain("낚시꾼 1명 배치 완료");
  });

  it("delegate_worker validates inputs, clamps region bounds, emits actions, and updates in-turn state", async () => {
    const project = makeProject();
    const initialWorkers: LeadWorkerSummary[] = [
      {
        workerId: "w_existing_done",
        title: "이전 작업",
        task: "완료된 작업",
        mapId: "map_west",
        mapName: "서쪽 해변",
        status: "done",
        summary: "끝남",
      },
    ];
    const emitted: LeadActionEvent[] = [];
    const tools = createLeadOrchestratorTools(project, initialWorkers, (action) => emitted.push(action));
    const byName = Object.fromEntries(tools.map((tool) => [tool.name, tool]));

    // Validation failures
    await expect(byName.delegate_worker!.execute("c1", { task: "   " })).rejects.toThrow(/task/u);
    await expect(byName.delegate_worker!.execute("c2", { task: "수정", mapId: "map_missing" })).rejects.toThrow(/map_town/u);
    await expect(byName.delegate_worker!.execute("c3", { task: "수정", region: { x: 0, y: 0, width: 4, height: 4 } })).rejects.toThrow(/mapId/u);
    await expect(byName.delegate_worker!.execute("c4", { task: "수정", mapId: "map_east", region: { x: -1, y: 0, width: 4, height: 4 } })).rejects.toThrow(/범위/u);
    await expect(byName.delegate_worker!.execute("c5", { task: "수정", mapId: "map_east", region: { x: 24, y: 0, width: 4, height: 4 } })).rejects.toThrow(/범위/u);
    await expect(byName.delegate_worker!.execute("c6", { task: "수정", mapId: "map_east", region: { x: 1, y: 1, width: 0, height: 4 } })).rejects.toThrow(/양의 정수/u);
    await expect(byName.delegate_worker!.execute("c7", { task: "수정", mapId: "map_east", region: { x: 1.5, y: 1, width: 2, height: 2 } })).rejects.toThrow(/정수/u);
    await expect(byName.delegate_worker!.execute("c8", { task: "수정", role: "admin" })).rejects.toThrow(/role/u);
    expect(emitted).toHaveLength(0);

    // Map + region with right/bottom clamping (map_east is 24x18)
    const res1 = parseToolJson(
      await byName.delegate_worker!.execute("c9", {
        task: "동쪽 숲 남동쪽 구석에 버섯 군락을 배치한다",
        title: "버섯 군락 배치",
        mapId: "map_east",
        region: { x: 20, y: 15, width: 10, height: 10 },
        role: "builder",
      }),
    );
    expect(res1.ok).toBe(true);
    expect(res1.status).toBe("dispatched");
    expect(res1.mapId).toBe("map_east");
    expect(res1.mapName).toBe("동쪽 숲");
    expect(res1.title).toBe("버섯 군락 배치");
    expect(res1.region).toEqual({ x: 20, y: 15, width: 4, height: 3 });

    // Project-wide reviewer with omitted mapId & omitted title
    const res2 = parseToolJson(
      await byName.delegate_worker!.execute("c10", {
        task: "전체 퀘스트와 전이 연결 상태를 점검한다",
        mapId: null,
        role: "reviewer",
      }),
    );
    expect(res2.ok).toBe(true);
    expect(res2.mapId).toBeNull();
    expect(res2.mapName).toBeNull();
    expect(res2.workerId).not.toBe(res1.workerId);
    expect(typeof res2.title).toBe("string");

    expect(emitted).toHaveLength(2);
    expect(emitted[0]).toEqual({
      kind: "delegate",
      workerId: res1.workerId,
      mapId: "map_east",
      region: { x: 20, y: 15, width: 4, height: 3 },
      title: "버섯 군락 배치",
      task: "동쪽 숲 남동쪽 구석에 버섯 군락을 배치한다",
      role: "builder",
    });
    expect(emitted[1]).toEqual({
      kind: "delegate",
      workerId: res2.workerId,
      mapId: null,
      title: "전체 퀘스트와 전이 연결 상태를 점검한다",
      task: "전체 퀘스트와 전이 연결 상태를 점검한다",
      role: "reviewer",
    });

    // Does not mutate caller's initialWorkers
    expect(initialWorkers).toHaveLength(1);

    // list_workers reflects in-turn delegations (active only by default)
    const activeList = parseToolJson(await byName.list_workers!.execute("c11", {}));
    expect(activeList.count).toBe(2);
    expect(activeList.total).toBe(3);

    const allList = parseToolJson(await byName.list_workers!.execute("c12", { includeFinished: true }));
    expect(allList.count).toBe(3);

    // inspect_worker finds newly delegated worker and errors on unknown ID
    const inspected = parseToolJson(await byName.inspect_worker!.execute("c13", { workerId: res1.workerId }));
    expect((inspected.worker as LeadWorkerSummary).task).toBe("동쪽 숲 남동쪽 구석에 버섯 군락을 배치한다");
    await expect(byName.inspect_worker!.execute("c14", { workerId: "w_nope" })).rejects.toThrow(/찾을 수 없습니다/u);
  });

  it("cancel_worker cancels waiting/running workers and rejects finished or review workers", async () => {
    const project = makeProject();
    const initialWorkers: LeadWorkerSummary[] = [
      { workerId: "w_running", title: "실행 중", task: "작업", mapId: "map_town", mapName: "버들항 마을", status: "running" },
      { workerId: "w_review", title: "검토 중", task: "작업", mapId: "map_town", mapName: "버들항 마을", status: "review" },
      { workerId: "w_done", title: "끝남", task: "작업", mapId: "map_town", mapName: "버들항 마을", status: "done" },
    ];
    const emitted: LeadActionEvent[] = [];
    const tools = createLeadOrchestratorTools(project, initialWorkers, (action) => emitted.push(action));
    const byName = Object.fromEntries(tools.map((tool) => [tool.name, tool]));

    await expect(byName.cancel_worker!.execute("c1", { workerId: "w_missing" })).rejects.toThrow(/찾을 수 없습니다/u);
    await expect(byName.cancel_worker!.execute("c2", { workerId: "w_done" })).rejects.toThrow(/취소할 수 없습니다/u);
    await expect(byName.cancel_worker!.execute("c3", { workerId: "w_review" })).rejects.toThrow(/취소할 수 없습니다/u);
    expect(emitted).toHaveLength(0);

    const cancelRes = parseToolJson(
      await byName.cancel_worker!.execute("c4", { workerId: "w_running", reason: "범위 재지정" }),
    );
    expect(cancelRes).toEqual({
      ok: true,
      workerId: "w_running",
      status: "cancelling",
      reason: "범위 재지정",
    });
    expect(emitted).toEqual([{ kind: "cancel", workerId: "w_running", reason: "범위 재지정" }]);

    // Subsequent in-turn list/inspect sees cancelled state, and cancelling again fails
    const inspected = parseToolJson(await byName.inspect_worker!.execute("c5", { workerId: "w_running" }));
    expect((inspected.worker as LeadWorkerSummary).status).toBe("cancelled");
    await expect(byName.cancel_worker!.execute("c6", { workerId: "w_running" })).rejects.toThrow(/취소할 수 없습니다/u);

    // Caller array stays untouched
    expect(initialWorkers[0]!.status).toBe("running");
  });

  it("formatLeadWorkerSettlementSummary formats concise single-line Korean summaries", () => {
    const doneLine = formatLeadWorkerSettlementSummary({
      workerId: "w_1",
      title: "북쪽 여관 배치",
      mapName: "버들항 마을",
      status: "done",
      summary: "여관 건물과\nNPC 2명 배치 완료",
    });
    expect(doneLine).toBe("[완료] 북쪽 여관 배치 (버들항 마을) (w_1) — 여관 건물과 NPC 2명 배치 완료");
    expect(doneLine).not.toContain("\n");

    const failedLine = formatLeadWorkerSettlementSummary({
      workerId: "w_2",
      title: "보스전 설정",
      mapName: null,
      status: "failed",
      error: "트룹 ID가 없습니다",
    });
    expect(failedLine).toBe("[실패] 보스전 설정 (w_2) — 트룹 ID가 없습니다");

    const cancelledLine = formatLeadWorkerSettlementSummary({
      workerId: "w_3",
      title: "숲 장식",
      mapName: "동쪽 숲",
      status: "cancelled",
    });
    expect(cancelledLine).toBe("[취소됨] 숲 장식 (동쪽 숲) (w_3)");
  });

  it("protocol encodes and decodes lead_action events cleanly", () => {
    const event: PiAgentEvent = {
      type: "lead_action",
      action: {
        kind: "delegate",
        workerId: "w_proto_1",
        mapId: "map_east",
        region: { x: 1, y: 2, width: 5, height: 6 },
        title: "숲길 정비",
        task: "중앙 오솔길을 정리한다",
        role: "builder",
      },
      at: 123456,
    };
    const decoded = parsePiAgentEventLine(encodePiAgentEvent(event));
    expect(decoded).toEqual(event);
  });
});

describe("mapRunScope (leadOrchestrator & independentMapIds)", () => {
  it("returns lockless [] for leadOrchestrator requests and never blocks or gets blocked by workers", () => {
    const project = makeProject();
    expect(mapRunScope({ leadOrchestrator: true, project, mapIds: [] })).toEqual([]);
    expect(mapRunScope({ leadOrchestrator: true, mode: "team", project, mapIds: ["map_town"] })).toEqual([]);
    expect(mapRunScope({
      leadOrchestrator: true,
      project,
      mapIds: ["map_town"],
      region: { mapId: "map_town", x: 0, y: 0, width: 4, height: 4 },
    })).toEqual([]);

    const locks = createMapRunLocks();
    const projectWorker = locks.acquire("proj-1", null, "worker-project");
    expect(projectWorker.ok).toBe(true);

    // Lead acquires lockless scope even while a project-wide worker is running
    const leadClaim = locks.acquire("proj-1", mapRunScope({ leadOrchestrator: true, project, mapIds: [] }), "lead-1");
    expect(leadClaim.ok).toBe(true);
    if (projectWorker.ok) projectWorker.release();

    // While Lead is active, both map workers and project-wide workers can acquire freely
    const mapWorker = locks.acquire("proj-1", mapRunScope({ project, mapIds: ["map_east"] }), "worker-east");
    expect(mapWorker.ok).toBe(true);
    if (mapWorker.ok) mapWorker.release();

    const anotherProjectWorker = locks.acquire("proj-1", null, "worker-project-2");
    expect(anotherProjectWorker.ok).toBe(true);
    if (anotherProjectWorker.ok) anotherProjectWorker.release();
    if (leadClaim.ok) leadClaim.release();
  });

  it("preserves locking for ordinary readOnly requests without leadOrchestrator", () => {
    const project = makeProject();
    const scope = mapRunScope({
      project,
      mapIds: ["map_east"],
      readOnly: true,
    } as Parameters<typeof mapRunScope>[0]);
    expect(scope?.slice().sort()).toEqual(["map_east", "map_east_inn"]);

    const locks = createMapRunLocks();
    const readLock = locks.acquire("proj-1", scope, "readonly-run");
    expect(readLock.ok).toBe(true);
    expect(locks.acquire("proj-1", ["map_east"], "writer-run").ok).toBe(false);
    if (readLock.ok) readLock.release();
  });

  it("passes independentMapIds through mapRunScope so independent subtrees can run concurrently", () => {
    const project = makeProject();
    const fullRoot = mapRunScope({ project, mapIds: ["map_town"] });
    expect(fullRoot?.slice().sort()).toEqual(["map_east", "map_east_inn", "map_town", "map_west"]);

    const scopedRoot = mapRunScope({
      project,
      mapIds: ["map_town"],
      independentMapIds: ["map_east"],
    });
    expect(scopedRoot?.slice().sort()).toEqual(["map_town", "map_west"]);

    const locks = createMapRunLocks();
    const townClaim = locks.acquire("proj-1", scopedRoot, "worker-town", ["map_east"]);
    expect(townClaim.ok).toBe(true);
    const eastClaim = locks.acquire("proj-1", mapRunScope({ project, mapIds: ["map_east"] }), "worker-east");
    expect(eastClaim.ok).toBe(true);
    if (townClaim.ok) townClaim.release();
    if (eastClaim.ok) eastClaim.release();
  });

  it("buildLeadSystemPrompt forbids inter-worker waiting instructions and delegate_worker reports queuedBehind on conflicting active scopes", async () => {
    const project = makeProject();
    const initialWorkers: LeadWorkerSummary[] = [
      {
        workerId: "w_forest_active",
        title: "동쪽 숲 몬스터 배치",
        task: "동쪽 숲에 몬스터를 배치한다",
        mapId: "map_east",
        mapName: "동쪽 숲",
        region: { x: 0, y: 0, width: 10, height: 10 },
        status: "running",
      },
      {
        workerId: "w_west_done",
        title: "서쪽 해변 완료",
        task: "완료된 작업",
        mapId: "map_west",
        mapName: "서쪽 해변",
        status: "done",
      },
      {
        workerId: "w_west_review",
        title: "서쪽 해변 초안",
        task: "검토 대기 작업",
        mapId: "map_west",
        mapName: "서쪽 해변",
        status: "review",
      },
    ];

    const promptText = buildLeadSystemPrompt(project, { currentMapId: "map_east", workers: initialWorkers }).join("\n");
    expect(promptText).toContain("자동 직렬화");
    expect(promptText).toContain("워커 간 조율·대기 지시 금지");

    const tools = createLeadOrchestratorTools(project, initialWorkers, () => {});
    const delegate = tools.find((tool) => tool.name === "delegate_worker")!;

    // Non-overlapping region on the same map → runs in parallel, no queuedBehind
    const disjoint = parseToolJson(await delegate.execute("q1", {
      task: "동쪽 숲 우측 영역에 꽃밭 배치",
      mapId: "map_east",
      region: { x: 12, y: 0, width: 8, height: 8 },
    }));
    expect(disjoint.queuedBehind).toBeUndefined();

    // Overlapping whole-map worker on map_east → reports queuedBehind with active conflicting workers
    const sameMap = parseToolJson(await delegate.execute("q2", {
      task: "동쪽 숲 길가에 성인 조난자 이벤트 추가",
      mapId: "map_east",
    }));
    expect(Array.isArray(sameMap.queuedBehind)).toBe(true);
    expect((sameMap.queuedBehind as Array<{ workerId: string }>).map((w) => w.workerId)).toContain("w_forest_active");
    expect(typeof sameMap.schedulingNote).toBe("string");

    // Different map with finished + review worker → no queuedBehind, but reports pendingReview notice
    const independent = parseToolJson(await delegate.execute("q3", {
      task: "서쪽 해변에 등대 추가",
      mapId: "map_west",
    }));
    expect(independent.queuedBehind).toBeUndefined();
    expect((independent.pendingReview as Array<{ workerId: string }>).map((w) => w.workerId)).toEqual(["w_west_review"]);
    expect(typeof independent.reviewNotice).toBe("string");
  });
});
