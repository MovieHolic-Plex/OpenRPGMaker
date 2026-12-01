// 좌측 도크 구성 계약 — `▤` 패널 메뉴와 Ctrl+K 명령이 실제로 DOM 을 바꾸는지.
//
// 실측 배경(.omo/plans/sidebar-ux.md §1-1 B-1/B-2, §1-3 W-1/W-2):
//  · `leftDockPanels()` 가 `docks.left` 를 읽고 나서 멤버십을 버렸다
//    (`return ["tiles", "maps", ...extras];`) — 토글은 저장값과 `aria-checked` 만 뒤집었다.
//  · 그래서 「이벤트 중심」·「데이터 중심」 프리셋도 약속한 좌측 구성을 지키지 못했다.
//  · 동시에 `.left-panel` 이 비지 않는다는 2026-08-26 불변식은 지켜야 한다 —
//    구성이 비면 레지스트리 선호 기본값으로 되돌린다.
//  · 초보/표준/전문가 편집 모드는 2026-09-27 에 없앴다 — 초보 레일 계약도 함께 사라졌다.
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { store } from "@/project/store";
import { FakeElement, findByTestId, installFakeDom } from "./fakeDom";

const EDITOR_LAYOUT_KEY = "oprn:editor-layout:v4";
const LAYOUT_VERSION_KEY = "oprn:editor-layout-version";
const LAYOUT_VERSION = "2026-07-24-maptree-300";
const WORKSPACE_KEY = "oprn:workspace:v1";

class MemoryStorage implements Storage {
  private readonly values = new Map<string, string>();
  get length(): number { return this.values.size; }
  clear(): void { this.values.clear(); }
  getItem(key: string): string | null { return this.values.get(key) ?? null; }
  key(index: number): string | null { return Array.from(this.values.keys())[index] ?? null; }
  removeItem(key: string): void { this.values.delete(key); }
  setItem(key: string, value: string): void { this.values.set(key, value); }
}

let restoreDom: (() => void) | null = null;
let storage: MemoryStorage;

function fake(node: HTMLElement): FakeElement {
  if (node instanceof FakeElement) return node;
  throw new Error("expected FakeElement");
}

function installStorage(): void {
  storage = new MemoryStorage();
  storage.setItem(LAYOUT_VERSION_KEY, LAYOUT_VERSION);
  storage.setItem(EDITOR_LAYOUT_KEY, JSON.stringify({ leftWidth: 526, mapTreeHeight: 300 }));
  Object.defineProperty(globalThis, "localStorage", { configurable: true, writable: true, value: storage });
}

function installBrowserGlobals(): void {
  Object.defineProperty(globalThis, "window", {
    configurable: true,
    writable: true,
    value: {
      confirm: vi.fn(() => true),
      innerWidth: 1440,
      // 조수 상태 띠(aiStatusBar)의 1초 시계 — 이 테스트는 시계를 보지 않으니 멈춘 타이머로 둔다.
      setInterval: vi.fn(() => 0),
      clearInterval: vi.fn(),
      innerHeight: 900,
      localStorage: storage,
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
      getComputedStyle: () => ({ getPropertyValue: () => "" }),
    },
  });
  Object.defineProperty(document, "addEventListener", { configurable: true, value: vi.fn() });
  Object.defineProperty(document, "removeEventListener", { configurable: true, value: vi.fn() });
  Object.defineProperty(document, "documentElement", { configurable: true, value: document.createElement("html") });
}

/** 좌측 도크 조립만 보려는 테스트다 — Phaser·AI·모달은 흉내만 낸다. */
function mockEditorDependencies(): void {
  vi.doMock("@/app/mode", () => ({
    destroyGame: vi.fn(),
    getGame: vi.fn(() => null),
    startEditGame: vi.fn(async () => ({ scale: { resize: vi.fn() } })),
  }));
  vi.doMock("@/editor/editorToolHook", () => ({
    installEditorToolHook: vi.fn(),
    cleanupProjectE2EBridge: vi.fn(),
  }));
  vi.doMock("@/editor/mapEditLocks", () => ({
    ensureCurrentMapLock: vi.fn(),
    getMapEditLockStatus: () => ({ kind: "idle" }),
    isMapEditLockTakeoverImmediate: () => false,
    lockOwnerPhrase: (ownerLabel: string) => ownerLabel,
    mapEditLockLastActivityText: () => "",
    subscribeMapEditLocks: vi.fn(() => () => undefined),
    takeoverMapLock: vi.fn(async () => {}),
  }));
  vi.doMock("@/editor/panels/aiChatPanel", () => ({
    renderAiChatPanel: () => {
      const panel = document.createElement("aside");
      panel.dataset.testid = "ai-panel";
      return panel;
    },
    teardownAiChatPanel: vi.fn(),
  }));
  vi.doMock("@/editor/panels/editorZoomToolbar", () => ({
    renderCanvasToolbar: (node: HTMLElement) => {
      node.textContent = "zoom";
    },
    registerCanvasToolbarNode: () => {},
    mountCanvasToolbarSlot: () => {},
    resyncCanvasToolbarMount: () => {},
    setCanvasZoomPillHost: () => {},
  }));
  vi.doMock("@/editor/panels/testPlayModal", () => ({
    closeTestPlayModal: vi.fn(),
    openRandomTroopBattleTestModal: vi.fn(),
    openSelectedEventTestModal: vi.fn(),
    openTestPlayModal: vi.fn(),
    openTroopBattleTestModal: vi.fn(),
  }));
  vi.doMock("@/editor/panels/mapList", () => ({
    renderMapList: (node: HTMLElement) => {
      node.textContent = "maps";
    },
    getMapFilterQuery: () => "",
    setMapFilterQuery: () => {},
    setMapListLead: () => {},
    LEFT_MAP_SEARCH_TOGGLE_EVENT: "oprn:left-map-search-toggle",
  }));
  vi.doMock("@/editor/panels/tilePalette", () => ({
    renderTilePalette: (node: HTMLElement) => {
      node.textContent = "tiles";
    },
    // 패널 등록부(panelRegistry)는 이제 refreshTilePalette 로 타일 패널을 짓는다(입력이 같으면 다시 안 짓는 머리말).
    refreshTilePalette: (node: HTMLElement) => {
      node.textContent = "tiles";
    },
  }));
}

function setWorkspaceDocks(left: readonly string[]): void {
  storage.setItem(WORKSPACE_KEY, JSON.stringify({
    presetId: "map",
    docks: { left, right: ["assistant"], bottom: [] },
  }));
}

async function mountEditor(): Promise<FakeElement> {
  const { renderEditor } = await import("@/editor/panels/editor");
  const main = document.createElement("main");
  renderEditor(main);
  return fake(main);
}

function dockHosts(root: FakeElement): FakeElement[] {
  return root.querySelectorAll(".left-panel-stack");
}

beforeEach(() => {
  vi.resetModules();
  store.replace(createBlankProject());
  restoreDom = installFakeDom();
  installStorage();
  installBrowserGlobals();
  mockEditorDependencies();
});

afterEach(() => {
  restoreDom?.();
  restoreDom = null;
  Reflect.deleteProperty(globalThis, "localStorage");
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  vi.resetModules();
});

describe("좌측 도크 구성은 워크스페이스 레이아웃을 따른다", () => {
  it("mounts the task host without changing a saved maps-only layout", async () => {
    setWorkspaceDocks(['maps']);
    const root = await mountEditor();
    expect(findByTestId(root, 'left-palette-root')).not.toBeNull();
    expect(findByTestId(root, 'left-map-root')).not.toBeNull();
    expect(JSON.parse(storage.getItem(WORKSPACE_KEY) ?? '{}').docks.left).toEqual(['maps']);
  }, 120_000);
  it("맵 패널을 닫으면 맵 호스트가 좌측 도크에서 사라진다", async () => {
    setWorkspaceDocks(["tiles"]);

    const root = await mountEditor();

    expect(findByTestId(root, "left-palette-root")).not.toBeNull();
    expect(findByTestId(root, "left-map-root")).toBeNull();
  }, 120_000);

  it("좌측 도크가 비어도 호스트가 최소 하나는 남는다 (.left-panel 은 비지 않는다)", async () => {
    setWorkspaceDocks([]);

    const root = await mountEditor();

    expect(dockHosts(root).length).toBeGreaterThanOrEqual(1);
    expect(root.querySelector(".left-panel")?.style.display).not.toBe("none");
  }, 120_000);

});

describe("패널 메뉴는 왼쪽 열의 패널 단추를 그대로 비춘다", () => {
  // 감사 02-leftdock-02·03·09: 예전 절은 도크 멤버십(타일·맵)을 토글해서 체크를 꺼도 화면이 그대로였고,
  // 접힌 도크도 「열림」으로 보였다. 이제 체크 = 왼쪽 열에서 지금 펼쳐진 것(열 자체·진행·기물), 누르면 그 단추를 누른다.
  function mountActivityBar(pressed: string | null): { readonly clicks: string[] } {
    const clicks: string[] = [];
    const bar = document.createElement("aside");
    bar.dataset.testid = "editor-ai-sidebar";
    for (const [id, label] of [["tools", "왼쪽 열"], ["maps", "진행"]] as const) {
      const button = document.createElement("button");
      button.dataset.leftPane = id;
      button.dataset.testid = `sidebar-${id}`;
      button.setAttribute("aria-label", label);
      button.setAttribute("aria-pressed", String(pressed === id));
      button.addEventListener("click", () => clicks.push(id));
      bar.append(button);
    }
    const inspect = document.createElement("button");
    inspect.dataset.testid = "sidebar-inspect";
    inspect.setAttribute("aria-label", "검사");
    bar.append(inspect);
    document.body.append(bar);
    return { clicks };
  }

  async function openPanelsMenu(): Promise<FakeElement> {
    const { renderWorkspaceBar } = await import("@/editor/panels/workspaceBar");
    for (const node of renderWorkspaceBar()) document.body.append(node);
    const bodyRoot = fake(document.body as unknown as HTMLElement);
    findByTestId(bodyRoot, "workspace-panels-button")?.click();
    return bodyRoot;
  }

  it("펼쳐진 패널만 체크하고, 항목을 누르면 막대 단추를 누른다", async () => {
    const { clicks } = mountActivityBar("tools");

    const bodyRoot = await openPanelsMenu();

    expect(findByTestId(bodyRoot, "workspace-panels-button")?.getAttribute("aria-label")).toBe("보기 — 패널과 언어");
    expect(findByTestId(bodyRoot, "workspace-panels-button")?.textContent).toContain("보기");
    expect(findByTestId(bodyRoot, "workspace-panel-toggle-tools")?.getAttribute("aria-checked")).toBe("true");
    expect(findByTestId(bodyRoot, "workspace-panel-toggle-maps")?.getAttribute("aria-checked")).toBe("false");
    // 「검사」는 패널이 아니라 명령이다.
    expect(findByTestId(bodyRoot, "workspace-panel-toggle-inspect")).toBeNull();
    findByTestId(bodyRoot, "workspace-panel-toggle-maps")?.click();
    expect(clicks).toEqual(["maps"]);
  }, 120_000);

  it("도크가 접혀 있으면 어느 패널도 체크하지 않는다", async () => {
    mountActivityBar(null);

    const bodyRoot = await openPanelsMenu();

    expect(findByTestId(bodyRoot, "workspace-panel-toggle-tools")?.getAttribute("aria-checked")).toBe("false");
    expect(findByTestId(bodyRoot, "workspace-panel-toggle-maps")?.getAttribute("aria-checked")).toBe("false");
  }, 120_000);
});

describe("왼쪽 열 조수 스레드 목록", () => {
  type ThreadRow = import("@/editor/aiThreadList").ThreadRow;
  async function setupSidebarWithThreads(
    rowsOrFactory: readonly ThreadRow[] | ((ids: { mapA: string; mapB: string }) => readonly ThreadRow[]),
    options?: {
      echoes?: ReadonlyMap<string, readonly ThreadRow[]>;
    },
  ): Promise<{
    readonly root: FakeElement;
    readonly workspace: { root: HTMLElement; isCollapsed(): boolean; dispose(): void };
    readonly openThreadSpy: ReturnType<typeof vi.fn>;
    readonly startThreadSpy: ReturnType<typeof vi.fn>;
    readonly setFilterQuery: (q: string) => void;
    readonly mapA: string;
    readonly mapB: string;
  }> {
    vi.doUnmock("@/editor/panels/mapList");
    const project = createBlankProject();
    const mapA = project.startMapId;
    const src = project.maps[mapA]!;
    src.name = "시장 마을";
    const mapB = "map_b";
    project.maps[mapB] = { ...structuredClone(src), id: mapB, name: "달빛 숲" };
    project.mapTree = { mapId: mapA, children: [{ mapId: mapB, children: [] }] };
    store.replace(project);
    const rows = typeof rowsOrFactory === "function" ? rowsOrFactory({ mapA, mapB }) : rowsOrFactory;

    const { editorState } = await import("@/editor/editorState");
    editorState.set({ currentMapId: mapA, selection: null });

    const { registerAiAssistantBridge } = await import("@/editor/aiAssistantBridge");
    const openThreadSpy = vi.fn();
    const startThreadSpy = vi.fn();
    registerAiAssistantBridge({
      send: async () => ({
        ok: true,
        status: { ready: true, turnBusy: false, configReady: true, lastStatus: "대기", bridgeConnected: false, panelMounted: true },
        audit: [],
        harness: null,
      }),
      getStatus: () => ({ ready: true, turnBusy: false, configReady: true, lastStatus: "대기", bridgeConnected: false, panelMounted: true }),
      getAudit: () => [],
      getHarness: () => null,
      abort: () => {},
      openPanel: () => {},
      openThread: openThreadSpy,
      startThread: startThreadSpy,
    });

    const { aiThreadList } = await import("@/editor/aiThreadList");
    const gameWide = rows.filter((r) => r.homeMapId === null);
    const byMap = new Map<string, import("@/editor/aiThreadList").ThreadRow[]>();
    for (const row of rows) {
      if (row.homeMapId !== null) {
        const list = byMap.get(row.homeMapId) ?? [];
        list.push(row);
        byMap.set(row.homeMapId, list);
      }
    }
    const snapshot: import("@/editor/aiThreadList").ThreadListSnapshot = {
      gameWide,
      byMap,
      echoes: options?.echoes ?? new Map(),
    };
    vi.spyOn(aiThreadList(), "snapshot").mockReturnValue(snapshot);

    const { resetMapListUiStateForTests, setMapFilterQuery } = await import("@/editor/panels/mapList");
    resetMapListUiStateForTests();
    const { createAiSidebarWorkspace } = await import("@/editor/panels/aiSidebarWorkspace");
    const tools = document.createElement("div");
    tools.dataset.testid = "left-palette-root";
    const workspace = createAiSidebarWorkspace(tools);
    document.body.append(workspace.root);
    return {
      root: fake(workspace.root),
      workspace,
      openThreadSpy,
      startThreadSpy,
      setFilterQuery: setMapFilterQuery,
      mapA,
      mapB,
    };
  }

  it("keeps map tree pure and opens game-wide and map thread popovers from count triggers", async () => {
    const { root, workspace, mapA } = await setupSidebarWithThreads(({ mapA: startId }) => [
      { id: "gw_1", title: "전체 능력치 조정", savedAt: 200, homeMapId: null, state: "working" },
      { id: "ma_1", title: "광장에 분수 놓기", savedAt: 100, homeMapId: startId, state: "needs-answer" },
    ]);
    try {
      const gamewide = findByTestId(root, "ai-thread-gamewide");
      expect(gamewide).not.toBeNull();
      // 방향 B: 평소에는 트리를 순수하게 유지하고, 숫자 배지 클릭으로 팝오버를 연다.
      expect(findByTestId(gamewide!, "ai-thread-row-gw_1")).toBeNull();
      expect(findByTestId(root, `ai-thread-group-${mapA}`)).toBeNull();
      expect(findByTestId(gamewide!, "ai-thread-gamewide-count")?.textContent).toBe("1");
      expect(findByTestId(root, `map-thread-count-${mapA}`)?.textContent).toBe("1");
      expect(findByTestId(root, `ai-thread-map-badge-${mapA}`)?.textContent).toBe("확인 필요");
      expect(findByTestId(root, "ai-thread-new")?.textContent).toBe("＋ 새로 시키기");

      findByTestId(gamewide!, "ai-thread-gamewide-count")!.click();
      const gwPopover = findByTestId(fake(document.body), "ai-thread-popover");
      expect(gwPopover).not.toBeNull();
      expect(findByTestId(gwPopover!, "ai-thread-row-gw_1")?.textContent).toContain("전체 능력치 조정");
      expect(findByTestId(gwPopover!, "ai-thread-badge-gw_1")?.textContent).toBe("작업 중");

      findByTestId(root, `map-thread-count-${mapA}`)!.click();
      const mapPopover = findByTestId(fake(document.body), "ai-thread-popover");
      expect(mapPopover).not.toBeNull();
      expect(findByTestId(mapPopover!, "ai-thread-row-ma_1")?.textContent).toContain("광장에 분수 놓기");
    } finally {
      workspace.dispose();
    }
  });

  it("thread popover filters active threads, searches 5+ threads, and starts new work", async () => {
    const { root, workspace, startThreadSpy } = await setupSidebarWithThreads([
      { id: "gw_1", title: "스레드 1", savedAt: 500, homeMapId: null, state: "working" },
      { id: "gw_2", title: "스레드 2", savedAt: 400, homeMapId: null },
      { id: "gw_3", title: "스레드 3", savedAt: 300, homeMapId: null },
      { id: "gw_4", title: "보스 밸런스", savedAt: 200, homeMapId: null },
      { id: "gw_5", title: "스레드 5", savedAt: 100, homeMapId: null },
    ]);
    try {
      const gamewide = findByTestId(root, "ai-thread-gamewide")!;
      findByTestId(gamewide, "ai-thread-gamewide-count")!.click();
      const popover = findByTestId(fake(document.body), "ai-thread-popover")!;
      expect(popover.querySelectorAll(".ai-thread-row")).toHaveLength(5);
      expect(findByTestId(popover, "ai-thread-popover-filter-all")?.textContent).toBe("전체 5");
      expect(findByTestId(popover, "ai-thread-popover-filter-active")?.textContent).toBe("진행 1");

      findByTestId(popover, "ai-thread-popover-filter-active")!.click();
      expect(popover.querySelectorAll(".ai-thread-row")).toHaveLength(1);
      expect(findByTestId(popover, "ai-thread-row-gw_1")).not.toBeNull();

      findByTestId(popover, "ai-thread-popover-filter-all")!.click();
      const search = findByTestId(popover, "ai-thread-popover-search") as unknown as HTMLInputElement;
      expect(search).not.toBeNull();
      search.value = "보스";
      search.dispatchEvent(new Event("input", { bubbles: true }));
      expect(popover.querySelectorAll(".ai-thread-row")).toHaveLength(1);
      expect(findByTestId(popover, "ai-thread-row-gw_4")).not.toBeNull();

      findByTestId(popover, "ai-thread-popover-new")!.click();
      expect(startThreadSpy).toHaveBeenCalledWith(null);
      expect(findByTestId(fake(document.body), "ai-thread-popover")).toBeNull();
    } finally {
      workspace.dispose();
    }
  });

  it("separates in-progress and completed threads in popover and excludes unread completed threads from 진행", async () => {
    const { root, workspace } = await setupSidebarWithThreads([
      { id: "t_done", title: "열람 완료 대화", savedAt: 600, homeMapId: null },
      { id: "t_new", title: "미열람 새 결과", savedAt: 550, homeMapId: null, freshness: "new" },
      { id: "t_changed", title: "미열람 바뀜 결과", savedAt: 520, homeMapId: null, freshness: "changed" },
      { id: "t_waiting", title: "차례 대기 작업", savedAt: 500, homeMapId: null, state: "waiting" },
      { id: "t_needs", title: "확인 기다리는 작업", savedAt: 400, homeMapId: null, state: "needs-answer" },
      { id: "t_working", title: "지금 도는 작업", savedAt: 300, homeMapId: null, state: "working" },
    ]);
    try {
      const gamewide = findByTestId(root, "ai-thread-gamewide")!;
      findByTestId(gamewide, "ai-thread-gamewide-count")!.click();
      const popover = findByTestId(fake(document.body), "ai-thread-popover")!;

      expect(findByTestId(popover, "ai-thread-popover-filter-all")?.textContent).toBe("전체 6");
      expect(findByTestId(popover, "ai-thread-popover-filter-active")?.textContent).toBe("진행 3");
      expect(findByTestId(popover, "ai-thread-popover-section-active")?.textContent).toBe("진행 중 (3)");
      expect(findByTestId(popover, "ai-thread-popover-section-completed")?.textContent).toBe("완료 (3)");

      const orderedIds = Array.from(popover.querySelectorAll(".ai-thread-row"))
        .map((node) => (node as unknown as HTMLElement).dataset.threadId);
      expect(orderedIds).toEqual(["t_working", "t_needs", "t_waiting", "t_done", "t_new", "t_changed"]);

      findByTestId(popover, "ai-thread-popover-filter-active")!.click();
      const activeIds = Array.from(popover.querySelectorAll(".ai-thread-row"))
        .map((node) => (node as unknown as HTMLElement).dataset.threadId);
      expect(activeIds).toEqual(["t_working", "t_needs", "t_waiting"]);
      expect(findByTestId(popover, "ai-thread-popover-section-completed")).toBeNull();
    } finally {
      workspace.dispose();
    }
  });

  it("echo row appears inside the map thread popover and opens the original thread", async () => {
    const project = createBlankProject();
    const mapA = project.startMapId;
    const origRow: import("@/editor/aiThreadList").ThreadRow = {
      id: "orig_1",
      title: "마을과 숲 잇기",
      savedAt: 300,
      homeMapId: mapA,
    };
    const echoes = new Map([["map_b", [origRow]]]);
    const { root, workspace, openThreadSpy } = await setupSidebarWithThreads([origRow], { echoes });
    try {
      expect(findByTestId(root, "ai-thread-group-map_b")).toBeNull();
      expect(findByTestId(root, "map-thread-count-map_b")?.textContent).toBe("1");
      findByTestId(root, "map-thread-count-map_b")!.click();
      const popover = findByTestId(fake(document.body), "ai-thread-popover");
      expect(popover).not.toBeNull();
      const echo = findByTestId(popover!, "ai-thread-echo-orig_1");
      expect(echo).not.toBeNull();
      expect(echo?.textContent).toContain("↗ 마을과 숲 잇기");
      echo!.click();
      expect(openThreadSpy).toHaveBeenCalledWith("orig_1");
      expect(findByTestId(fake(document.body), "ai-thread-popover")).toBeNull();
    } finally {
      workspace.dispose();
    }
  });

  it("thread rows do not break map row selectors", async () => {
    const { root, workspace, mapA } = await setupSidebarWithThreads(({ mapA: startId }) => [
      { id: "gw_1", title: "세계관 다듬기", savedAt: 300, homeMapId: null },
      { id: "ma_1", title: "분수 시공", savedAt: 200, homeMapId: startId },
      { id: "mb_1", title: "표지판 시공", savedAt: 100, homeMapId: "map_b" },
    ]);
    try {
      const { mapRunQueue } = await import("@/editor/aiMapRunQueue");
      let release!: () => void;
      mapRunQueue().enqueue({ mapKey: mapA, label: "run", start: () => new Promise<void>((r) => { release = r; }) });
      expect(root.querySelectorAll(".map-item")).toHaveLength(2);
      expect(root.querySelectorAll("[data-testid^='map-tree-node-']")).toHaveLength(2);
      release();
    } finally {
      workspace.dispose();
    }
  });

  it("search box also filters thread rows by title", async () => {
    const { root, workspace, setFilterQuery } = await setupSidebarWithThreads([
      { id: "gw_1", title: "전투 공식 다듬기", savedAt: 300, homeMapId: null },
      { id: "mb_1", title: "숲속 우물 파기", savedAt: 200, homeMapId: "map_b" },
      { id: "mb_2", title: "숲속 가로등 놓기", savedAt: 100, homeMapId: "map_b" },
    ]);
    try {
      // 지금 맵이 아닌 map_b 의 대화는 접혀 있다(방향 C) — 검색하면 스레드 제목 일치로 펼쳐져야 한다.
      expect(findByTestId(root, "ai-thread-group-map_b")).toBeNull();
      expect(findByTestId(root, "map-thread-count-map_b")?.textContent).toBe("2");

      setFilterQuery("우물");
      const rows = root.querySelectorAll(".ai-thread-row");
      expect(rows).toHaveLength(1);
      expect(rows[0]?.textContent).toContain("숲속 우물 파기");
      expect(findByTestId(root, "map-tree-node-map_b")?.getAttribute("aria-expanded")).toBe("true");
    } finally {
      workspace.dispose();
    }
  });

  it("left column starts expanded on first run with the new key", async () => {
    storage.removeItem("oprn:left-column-collapsed:v2");
    storage.setItem("oprn:left-column-collapsed", "1");
    const { workspace } = await setupSidebarWithThreads([]);
    try {
      expect(workspace.isCollapsed()).toBe(false);
    } finally {
      workspace.dispose();
    }
  });

  it("layout has no right inspector", async () => {
    const root = await mountEditor();
    expect(findByTestId(root, "right-inspector")).toBeNull();
    expect(root.querySelector(".right-inspector")).toBeNull();
  });

  it("narrow layout collapses the left column before the assistant", async () => {
    storage.removeItem("oprn:left-column-collapsed:v2");
    (window as { innerWidth: number }).innerWidth = 1366;
    const root = await mountEditor();
    const sidebar = findByTestId(root, "editor-ai-sidebar");
    const aiPanel = findByTestId(root, "ai-panel");
    expect(sidebar?.classList.contains("is-collapsed")).toBe(false);
    expect(sidebar?.style.width).not.toBe("12px");
    expect(aiPanel?.classList.contains("is-collapsed")).toBe(false);

    const resizeHandlers = vi.mocked(window.addEventListener).mock.calls
      .filter(([type]) => type === "resize")
      .map(([, fn]) => fn as () => void);
    expect(resizeHandlers.length).toBeGreaterThan(0);

    (window as { innerWidth: number }).innerWidth = 1100;
    for (const fn of resizeHandlers) fn();

    expect(sidebar?.classList.contains("is-collapsed")).toBe(true);
    expect(sidebar?.style.width).toBe("12px");
    expect(aiPanel?.classList.contains("is-collapsed")).toBe(false);
    expect(storage.getItem("oprn:left-column-collapsed:v2")).toBeNull();

    (window as { innerWidth: number }).innerWidth = 1366;
    for (const fn of resizeHandlers) fn();

    expect(sidebar?.classList.contains("is-collapsed")).toBe(false);
    expect(sidebar?.style.width).not.toBe("12px");
  });

  it("renders 새로 and 바뀜 badges on thread and map rows with priority working > needs-answer > changed > new", async () => {
    const { root, workspace, mapA, mapB } = await setupSidebarWithThreads(({ mapA: startId, mapB: secondId }) => [
      { id: "gw_new", title: "새 캐릭터 초기 능력치", savedAt: 400, homeMapId: null, freshness: "new" },
      { id: "ma_changed", title: "광장 분수 보강", savedAt: 300, homeMapId: startId, freshness: "changed" },
      { id: "ma_new", title: "광장 가로등 추가", savedAt: 200, homeMapId: startId, freshness: "new" },
      { id: "mb_new", title: "달빛 숲 초안", savedAt: 100, homeMapId: secondId, freshness: "new" },
    ]);
    try {
      findByTestId(root, "ai-thread-gamewide-count")!.click();
      const gwPopover = findByTestId(fake(document.body), "ai-thread-popover")!;
      expect(findByTestId(gwPopover, "ai-thread-badge-gw_new")?.textContent).toBe("새로");
      findByTestId(root, `map-thread-count-${mapA}`)!.click();
      const mapPopover = findByTestId(fake(document.body), "ai-thread-popover")!;
      expect(findByTestId(mapPopover, "ai-thread-badge-ma_changed")?.textContent).toBe("바뀜");
      expect(findByTestId(mapPopover, "ai-thread-badge-ma_new")?.textContent).toBe("새로");
      // 같은 맵에 바뀜과 새로가 함께 있으면 맵 줄 배지는 바뀜이 이긴다(작업 중 > 확인 필요 > 바뀜 > 새로).
      expect(findByTestId(root, `ai-thread-map-badge-${mapA}`)?.textContent).toBe("바뀜");
      expect(findByTestId(root, `ai-thread-map-badge-${mapB}`)?.textContent).toBe("새로");
    } finally {
      workspace.dispose();
    }
  });

  it("thread row context menu exposes 이름 바꾸기 and 삭제 actions", async () => {
    const { closeMapContextMenu } = await import("@/editor/panels/mapContextMenu");
    const { root, workspace } = await setupSidebarWithThreads([
      { id: "gw_ctx", title: "전투 밸런스 조정", savedAt: 400, homeMapId: null },
    ]);
    try {
      findByTestId(root, "ai-thread-gamewide-count")!.click();
      const popover = findByTestId(fake(document.body), "ai-thread-popover")!;
      const row = findByTestId(popover, "ai-thread-row-gw_ctx");
      expect(row).not.toBeNull();
      row!.dispatchEvent(new Event("contextmenu", { bubbles: true, cancelable: true }));
      const menu = findByTestId(fake(document.body), "map-context-menu-thread-gw_ctx");
      expect(menu).not.toBeNull();
      expect(findByTestId(menu!, "ai-thread-menu-rename-gw_ctx")?.textContent).toContain("이름 바꾸기");
      expect(findByTestId(menu!, "ai-thread-menu-delete-gw_ctx")?.textContent).toContain("삭제");
    } finally {
      closeMapContextMenu();
      workspace.dispose();
    }
  });

  it("renders numeric LLM icon to the left of the map name without duplicating 작업 중 on in-place refresh", async () => {
    const { mapRunQueue, resetMapRunQueueForTests } = await import("@/editor/aiMapRunQueue");
    resetMapRunQueueForTests();
    const { root, workspace, mapA, mapB } = await setupSidebarWithThreads(({ mapA: startId, mapB: secondId }) => [
      { id: "ma_1", title: "꽃밭 만들기", savedAt: 300, homeMapId: startId, state: "working" },
      { id: "ma_2", title: "연못 만들기", savedAt: 200, homeMapId: startId, state: "working" },
      { id: "mb_1", title: "달빛 숲 초안", savedAt: 100, homeMapId: secondId, freshness: "changed" },
    ]);
    const releases: Array<() => void> = [];
    try {
      mapRunQueue().enqueue({
        mapKey: mapA,
        label: "꽃밭 만들기",
        threadId: "ma_1",
        region: { x: 1, y: 1, width: 4, height: 4 },
        start: () => new Promise<void>((r) => { releases.push(r); }),
      });
      mapRunQueue().enqueue({
        mapKey: mapA,
        label: "연못 만들기",
        threadId: "ma_2",
        region: { x: 8, y: 1, width: 4, height: 4 },
        start: () => new Promise<void>((r) => { releases.push(r); }),
      });

      const nodeA = findByTestId(root, `map-tree-node-${mapA}`)!;
      const lineA = nodeA.querySelector(".map-tree-name-line")!;
      const badgeA = findByTestId(nodeA, `map-tree-ai-badge-${mapA}`);
      const nameA = lineA.querySelector(".map-tree-name");
      expect(badgeA?.textContent).toBe("2");
      expect(badgeA?.dataset.count).toBe("2");
      expect(badgeA?.dataset.kind).toBe("working");
      expect(Array.from(lineA.children).indexOf(badgeA!)).toBeLessThan(Array.from(lineA.children).indexOf(nameA!));
      // 왼쪽 숫자 아이콘이 실행 중 상태를 표시하므로 오른쪽에 중복 "작업 중" 배지를 붙이지 않는다.
      expect(findByTestId(nodeA, `ai-thread-map-badge-${mapA}`)).toBeNull();
      // 방향 B: 평소에는 인라인 스레드 묶음을 끼워 넣지 않고, 숫자 배지가 작업 중 강조를 받는다.
      expect(findByTestId(root, `ai-thread-group-${mapA}`)).toBeNull();
      const countA = findByTestId(nodeA, `map-thread-count-${mapA}`);
      expect(countA?.textContent).toBe("2");
      expect(countA?.classList.contains("has-working")).toBe(true);
      expect(findByTestId(root, `map-tree-node-${mapB}`)).not.toBeNull();
      // 다른 맵의 신선도 배지("바뀜")는 제자리 갱신 뒤에도 유지된다.
      expect(findByTestId(root, `ai-thread-map-badge-${mapB}`)?.textContent).toBe("바뀜");
    } finally {
      for (const release of releases) release();
      resetMapRunQueueForTests();
      workspace.dispose();
    }
  });
});
