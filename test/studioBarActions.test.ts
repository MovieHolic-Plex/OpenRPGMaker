// 스튜디오 바(2026-09-03) — 톱바 한 줄의 집 계약.
//
// 배경: 그 전 톱바는 메뉴 4개 + 작업 칩 4개 + 보기 + Ctrl K + 오른쪽 8개가 한 줄에 놓이고, 전문가는
// 아래에 67px 클래식 툴바 행(15개, 그중 14개가 메뉴 항목의 복제)이 하나 더 있었다. 테스트 실행의 집이
// 넷(작업 칩·▶ 버튼·게임 메뉴·클래식 툴바)까지 갔다. 이 파일은 남은 집이 하나씩인지, 없어진 표면이
// 되살아나지 않는지, 도구 자리가 규칙대로인지 본다. 편집 모드(초보/표준/전문가)는 2026-09-27 에 없앴다.
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { editorState } from "@/editor/editorState";
import { createBlankProject } from "@/project/defaults";
import { store, type AutoSaveState } from "@/project/store";
import type { Project } from "@/project/types";
import { renderHostConnectionIndicator } from "@/editor/teamSession";
import { registerModal } from "@/editor/ui/modalStack";
import { FakeElement, findByTestId, installFakeDom } from "./fakeDom";

const mocks = vi.hoisted(() => ({
  openDatabaseModal: vi.fn(),
  openResourceModal: vi.fn(),
  openWorldPanel: vi.fn(),
  openAudioTestDialog: vi.fn(),
  openMapEventSearchModal: vi.fn(),
  openAiSettingsModal: vi.fn(),
  openAiAssistantPanel: vi.fn((): boolean => true),
  saveProjectNow: vi.fn(async () => true),
  createProjectFolderWithSeed: vi.fn(async (_title: string, _seed: Project) => true),
  openConceptFeedOverlay: vi.fn(async (_mode: "menu" | "welcome") => "closed" as const),
  sendAiBootIntent: vi.fn((_text: string): boolean => true),
  setPendingAiBootIntent: vi.fn((_text: string, _options?: { readonly autoSend?: boolean }): void => {}),
  applyPendingAiBootIntent: vi.fn((): boolean => true),
}));

vi.mock("@/editor/projectFolderActions", () => ({ createProjectFolderWithSeed: mocks.createProjectFolderWithSeed }));
vi.mock("@/editor/panels/databaseModal", () => ({ openDatabaseModal: mocks.openDatabaseModal }));
vi.mock("@/editor/panels/resourceModal", () => ({ openResourceModal: mocks.openResourceModal }));
vi.mock("@/editor/panels/worldEntries", () => ({ openWorldPanel: mocks.openWorldPanel }));
vi.mock("@/editor/panels/audioTestDialog", () => ({ openAudioTestDialog: mocks.openAudioTestDialog }));
vi.mock("@/editor/panels/mapEventSearchModal", () => ({ openMapEventSearchModal: mocks.openMapEventSearchModal }));
vi.mock("@/editor/panels/aiSettingsModal", () => ({ openAiSettingsModal: mocks.openAiSettingsModal }));
vi.mock("@/editor/aiAssistantBridge", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/editor/aiAssistantBridge")>();
  return { ...actual, openAiAssistantPanel: mocks.openAiAssistantPanel };
});
vi.mock("@/editor/saveActions", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/editor/saveActions")>();
  return { ...actual, saveProjectNow: mocks.saveProjectNow };
});
vi.mock("@/editor/aiBootIntent", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/editor/aiBootIntent")>();
  return {
    ...actual,
    sendAiBootIntent: mocks.sendAiBootIntent,
    setPendingAiBootIntent: mocks.setPendingAiBootIntent,
    applyPendingAiBootIntent: mocks.applyPendingAiBootIntent,
  };
});
vi.mock("@/editor/conceptFeedOverlay", () => ({ openConceptFeedOverlay: mocks.openConceptFeedOverlay }));

const { renderTopbar, autosaveStatusText, projectMenuLabel, projectCrumbLabel } = await import("@/editor/panels/menu");
const { listEditorCommands } = await import("@/editor/commandRegistry");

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
let previousWindow: unknown;
let pendingTimers: ReturnType<typeof globalThis.setTimeout>[] = [];

function fake(node: HTMLElement): FakeElement {
  if (node instanceof FakeElement) return node;
  throw new Error("expected FakeElement");
}

function installBrowserGlobals(): void {
  const storage = new MemoryStorage();
  Object.defineProperty(globalThis, "localStorage", { configurable: true, writable: true, value: storage });
  Object.defineProperty(globalThis, "window", {
    configurable: true,
    writable: true,
    value: {
      localStorage: storage,
      innerWidth: 1440,
      innerHeight: 900,
      setTimeout: ((handler: TimerHandler, timeout?: number) => {
        const handle = globalThis.setTimeout(handler as () => void, timeout);
        pendingTimers.push(handle);
        return handle;
      }) as typeof globalThis.setTimeout,
      clearTimeout: globalThis.clearTimeout.bind(globalThis),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    },
  });
  Object.defineProperty(document, "documentElement", { configurable: true, value: document.createElement("html") });
  Object.defineProperty(document, "fullscreenElement", { configurable: true, writable: true, value: null });
}

function render(): FakeElement {
  const topbar = document.createElement("div");
  renderTopbar(topbar);
  return fake(topbar);
}

/** 톱바 + 열린 팝업(document.body)에 있는 모든 testid — 집이 하나인지 셀 때 쓴다. */
function allTestIds(topbar: FakeElement): string[] {
  const ids: string[] = [];
  const walk = (node: FakeElement): void => {
    if (node.dataset.testid) ids.push(node.dataset.testid);
    for (const child of node.children) walk(child);
  };
  walk(topbar);
  for (const child of fake(document.body as unknown as HTMLElement).children) walk(child);
  return ids;
}

function openMenu(topbar: FakeElement, menuId: string): FakeElement | null {
  const popupId = `menu-popup-${menuId.replace(/^menu-/, "")}`;
  const body = fake(document.body as unknown as HTMLElement);
  const trigger = findByTestId(topbar, menuId);
  trigger?.click();
  if (!findByTestId(body, popupId)) trigger?.click();
  return findByTestId(body, popupId);
}

beforeEach(() => {
  previousWindow = globalThis.window;
  restoreDom = installFakeDom();
  installBrowserGlobals();
  store.replace(createBlankProject());
  editorState.set({ currentMapId: store.getCurrent().startMapId, layer: "lower", tool: "paint", selectedEventId: null });
  for (const mock of Object.values(mocks)) mock.mockClear();
});

afterEach(async () => {
  await new Promise<void>((resolve) => { globalThis.setTimeout(resolve, 0); });
  for (const handle of pendingTimers) globalThis.clearTimeout(handle);
  pendingTimers = [];
  restoreDom?.();
  restoreDom = null;
  Reflect.deleteProperty(globalThis, "localStorage");
  Object.defineProperty(globalThis, "window", { configurable: true, writable: true, value: previousWindow });
  vi.restoreAllMocks();
});

describe("스튜디오 바 — 한 줄, 집 하나", () => {
  it("keeps the first top-bar click after modal close through a queued rebuild", async () => {
    const topbar = render();
    const overlay = document.createElement("div");
    document.body.append(overlay);
    const closeModal = registerModal(overlay, () => overlay.remove());
    const dispatch = (type: string): void => {
      const listener = vi.mocked(window.addEventListener).mock.calls.find(([eventType]) => eventType === type)?.[1];
      if (typeof listener !== "function") throw new Error(`Missing ${type} listener`);
      listener(new Event(type));
    };

    dispatch("pointerdown");
    closeModal();
    renderTopbar(topbar as unknown as HTMLElement);
    dispatch("pointerup");

    const resource = findByTestId(topbar, "toolbar-resource-manager")!;
    dispatch("pointerdown");
    await new Promise((resolve) => setTimeout(resolve, 0));
    expect(findByTestId(topbar, "toolbar-resource-manager")).toBe(resource);
    dispatch("pointerup");
    resource.click();
    expect(mocks.openResourceModal).toHaveBeenCalledOnce();

    const upper = findByTestId(topbar, "layer-upper")!;
    dispatch("pointerdown");
    await new Promise((resolve) => setTimeout(resolve, 0));
    expect(findByTestId(topbar, "layer-upper")).toBe(upper);
    dispatch("pointerup");
    upper.click();
    expect(editorState.get().layer).toBe("upper");
    await new Promise((resolve) => setTimeout(resolve, 0));
    expect(findByTestId(topbar, "layer-upper")).not.toBe(upper);
  });

  it("explains the disconnected host when its status button is activated", () => {
    vi.useFakeTimers();
    try {
      const topbar = render();
      const indicator = renderHostConnectionIndicator();
      expect(indicator.tagName).toBe("BUTTON");
      expect(indicator.hidden).toBe(true);
      expect(fake(indicator).parentElement?.parentElement?.parentElement).toBe(topbar);
      indicator.hidden = false;
      indicator.click();
      expect(findByTestId(fake(document.body), "toast")?.textContent)
        .toContain("편집을 계속할 수 있고 다시 연결되면 자동으로 저장해요");
      vi.runOnlyPendingTimers();
    } finally {
      vi.useRealTimers();
    }
  });

  it("클래식 툴바 행·게임 메뉴·작업 칩·툴바 접기·도구 메뉴·편집 모드 선택이 없다", () => {
    // Break: 복제 표면이 되살아난다.
    const topbar = render();
    for (const gone of [
      "oprn-toolbar", "oprn-toolbar-row-edit", "toolbar-new", "toolbar-map-copy", "toolbar-event-test",
      "toolbar-battle-test", "toolbar-reload-db", "toolbar-load", "toolbar-import", "toolbar-help", "toolbar-overflow-toggle",
      "menu-game", "authoring-task-launcher", "authoring-task-map", "authoring-task-event", "authoring-task-data", "authoring-task-test",
      "window-toolbar-collapse", "menu-tools", "workspace-ui-mode-beginner", "workspace-ui-mode-standard", "workspace-ui-mode-expert",
    ]) {
      expect(findByTestId(topbar, gone), gone).toBeNull();
    }
  });

  it("동작마다 testid 는 톱바+팝업 전체에서 한 번씩만 나온다", () => {
    // Break: 같은 동작이 두 자리에 놓여 testid 가 겹친다(예: 테스트 실행 네 자리).
    const topbar = render();
    for (const menuId of ["menu-project"]) {
      if (findByTestId(topbar, menuId)) openMenu(topbar, menuId);
    }
    const ids = allTestIds(topbar).filter((id) => !id.startsWith("menu-popup-"));
    const dupes = ids.filter((id, index) => ids.indexOf(id) !== index);
    expect(dupes, `중복 testid: ${dupes.join(", ")}`).toEqual([]);
  });

  it("프로젝트 메뉴의 얼굴은 프로젝트 이름이고, 이름이 없으면 「제목 없는 프로젝트」다", () => {
    // Break: 톱바가 다시 「프로젝트」라는 메뉴 이름만 보여 어느 프로젝트인지 말하지 않는다.
    const project = store.getCurrent();
    store.replace({ ...project, meta: { ...project.meta, title: "달빛 항구" } });
    let topbar = render();
    const button = findByTestId(topbar, "menu-project");
    expect(button?.textContent).toContain("달빛 항구");
    expect(button?.getAttribute("title")).toBe("프로젝트 메뉴 — 달빛 항구");

    store.replace({ ...project, meta: { ...project.meta, title: "   " } });
    expect(projectMenuLabel()).toBe("제목 없는 프로젝트");
    expect(projectCrumbLabel("아스트라 호라이즌: 다우닝 시티와 여명의 날개")).toBe("아스트라 호라이즌");
    expect(projectCrumbLabel("별빛 마을 — 1장")).toBe("별빛 마을");
    expect(projectCrumbLabel("제목 없는 프로젝트")).toBe("제목 없는 프로젝트");
    topbar = render();
    expect(findByTestId(topbar, "menu-project")?.textContent).toContain("제목 없는 프로젝트");
  });

  it("프로젝트 메뉴는 저장 단축키를 표시하고, 내보내기·배포는 하위 메뉴에 모은다", () => {
    const topbar = render();
    const popup = openMenu(topbar, "menu-project")!;
    const ids = popup.children.map((child) => child.dataset.testid).filter(Boolean);
    expect(ids).toEqual([
      "menu-project-new", "menu-project-load", "menu-project-save", "menu-project-reload-db",
      // 버튼 줄이기 2회차: 톱바에서 내린 창 입구(자료집·소재)와 예전 ⋯ 항목(도움말·언어·AI 설정)이 이 메뉴에 모인다.
      "menu-more-database", "menu-more-combat-studio", "menu-more-resources",
      // 왼쪽 열 아래 「진행」·「기물」 서랍 입구도 이 메뉴로 내렸다.
      "menu-more-progress", "menu-more-props",
      "menu-project-samples",
      "menu-project-import", "menu-project-backup", "menu-project-restore-backup", "menu-project-export-group",
      "menu-help", "menu-language", "topbar-ai-settings",
    ]);
    expect(findByTestId(popup, "menu-project-save")?.querySelector("kbd")?.textContent).toBe("Ctrl+S");

    findByTestId(popup, "menu-project-export-group")?.click();
    const exportPopup = findByTestId(fake(document.body), "menu-popup-project-export");
    expect(exportPopup?.children.map((child) => child.dataset.testid)).toEqual([
      "menu-project-export", "menu-project-export-web", "menu-project-publication", "menu-project-export-standalone",
    ]);
  });

  it("새 프로젝트는 런처와 같은 컨셉 피드 창을 연다 — 닫으면 폴더도 AI 요청도 만들지 않는다", async () => {
    const topbar = render();
    openMenu(topbar, "menu-project");
    findByTestId(fake(document.body as unknown as HTMLElement), "menu-project-new")?.click();
    expect(document.querySelector(".app-modal-overlay")).not.toBeNull();
    expect(mocks.openConceptFeedOverlay).not.toHaveBeenCalled();
    await vi.waitFor(() => expect(mocks.openConceptFeedOverlay).toHaveBeenCalledWith("menu"));
    expect(mocks.createProjectFolderWithSeed).not.toHaveBeenCalled();
    expect(mocks.sendAiBootIntent).not.toHaveBeenCalled();
    expect(mocks.setPendingAiBootIntent).not.toHaveBeenCalled();
  });

  it("저장 글자 단추: title 은 정확히 「프로젝트 저장 (Ctrl+S)」, 누르면 saveProjectNow, 글자는 autosave 상태를 말한다", () => {
    // Break: e2e 계약(title)이 깨지거나, 글자가 상태를 안 따라가 늘 「변경 없음」으로 남거나, 실패가 위험색이 아니다.
    let listener: ((state: AutoSaveState) => void) | null = null;
    vi.spyOn(store, "getAutoSaveState").mockReturnValue({ kind: "idle" });
    vi.spyOn(store, "subscribeAutoSave").mockImplementation((fn) => { listener = fn; return () => { listener = null; }; });
    const topbar = render();
    const save = findByTestId(topbar, "toolbar-save");
    expect(save).not.toBeNull();
    expect(save?.getAttribute("title")).toBe("프로젝트 저장 (Ctrl+S)");
    expect(save?.getAttribute("aria-keyshortcuts")).toBe("Control+S");
    expect(save?.dataset.autosaveKind).toBe("idle");
    // 방향 C(2026-11-30): 저장 글자는 왼쪽 경로 바로 뒤의 옅은 글자다(맥의 「— 편집됨」 자리).
    expect(findByTestId(findByTestId(topbar, "studio-bar-lead") as FakeElement, "toolbar-save")).not.toBeNull();
    expect(findByTestId(findByTestId(topbar, "editor-topbar-trailing") as FakeElement, "toolbar-save")).toBeNull();

    save?.click();
    expect(mocks.saveProjectNow).toHaveBeenCalledTimes(1);

    listener?.({ kind: "saving" });
    expect(save?.dataset.autosaveKind).toBe("saving");
    expect(save?.textContent).toBe("저장 중");
    listener?.({ kind: "saved", at: new Date(2026, 8, 3, 9, 7).getTime() });
    expect(save?.dataset.autosaveKind).toBe("saved");
    // 방향 C: 평소에는 옅은 「저장됨」 한 낱말, 시각은 title 에만.
    expect(save?.textContent).toBe("저장됨");
    expect(save?.getAttribute("title")).toBe("저장됨 09:07 — 프로젝트 저장 (Ctrl+S)");
    expect(findByTestId(topbar, "toolbar-save-autosave")?.textContent).toBe("자동 저장됨 09:07");
    listener?.({ kind: "error", message: "network", retryCount: 1 });
    expect(save?.dataset.autosaveKind).toBe("error");
    expect(save?.textContent).toBe("저장 실패");
    expect(save?.className).toContain("is-failing");
    listener?.({ kind: "error", message: "임시", code: "session-not-persisted" });
    expect(save?.dataset.autosaveKind).toBe("unsaved-session");
    expect(save?.textContent).toBe("저장 안 됨 · 이 탭만");
    expect(findByTestId(topbar, "toolbar-save-autosave")?.textContent).toBe("저장 안 됨 · 이 탭에만 있어요");
    expect(save?.className).not.toContain("is-failing");
    expect(autosaveStatusText({ kind: "pending" })).toBe("저장 중");
  });

  it("자료집·소재 버튼이 모달을 연다", async () => {
    // Break: 자료집 버튼이 사라져 메뉴 두 번 클릭만 남는다.
    const topbar = render();
    findByTestId(topbar, "toolbar-database")?.click();
    findByTestId(topbar, "toolbar-resource-manager")?.click();
    await vi.waitFor(() => expect(mocks.openDatabaseModal).toHaveBeenCalledTimes(1));
    expect(mocks.openResourceModal).toHaveBeenCalledTimes(1);
  });

  it("조수 단추(DOM 에만 — 방향 C 입구는 아래 바 ✦)가 여전히 조수 도크를 펼친다", () => {
    // Break: 숨긴 「조수」 단추가 장식으로만 남는다(⌘K·테스트 경로가 눌러도 아무 일 없음).
    const topbar = render();
    const assistant = findByTestId(topbar, "topbar-assistant");
    expect(assistant?.textContent).toContain("조수");
    expect(assistant?.getAttribute("aria-hidden")).toBe("true");
    assistant?.click();
    expect(mocks.openAiAssistantPanel).toHaveBeenCalledTimes(1);
  });

  it("왼쪽 묶음은 시안 순서다 — ◧ 왼쪽 열 · 프로젝트 / 맵 ⌄ · 저장됨 (상품 점은 DOM 에만)", () => {
    // Break: 방향 C 톱바가 예전 「O OPRN Studio」 점 + 오른쪽 저장 글자로 돌아간다.
    const topbar = render();
    const lead = findByTestId(topbar, "studio-bar-lead") as FakeElement;
    const order: string[] = [];
    const walk = (node: FakeElement): void => {
      if (node.dataset.testid) order.push(node.dataset.testid);
      for (const child of node.children) walk(child);
    };
    walk(lead);
    const shown = ["topbar-sidebar-toggle", "menu-project", "menu-map-crumb", "toolbar-save"];
    expect(order.filter((id) => shown.includes(id))).toEqual(shown);
    expect(findByTestId(topbar, "editor-product-brand")?.getAttribute("aria-hidden")).toBe("true");
  });

  it("맵 이름 메뉴가 맵 설정 · 분위기 · 월드 보드 · 맵 바꾸기 · 미니맵을 든다(예전 미니맵 머리 단추들)", () => {
    // Break: 미니맵을 숨기면서 그 머리의 ⚙ · ☀ · ◈ 입구가 화면에서 사라진다.
    const topbar = render();
    const popup = openMenu(topbar, "menu-map-crumb");
    expect(popup).not.toBeNull();
    for (const id of ["menu-map-settings", "menu-map-mood", "menu-map-world-board", "menu-map-switch", "menu-map-minimap", "menu-map-portal-badges"]) {
      expect(findByTestId(popup as FakeElement, id), id).not.toBeNull();
    }
  });

  it("오른쪽 묶음은 아이콘 미니멀 순서다 — 자료집 · 소재 · ⌘K · AI 설정 · 업데이트 확인 · ▷ 테스트 실행", () => {
    // Break: 세션·디버그 단추가 다시 톱바에 늘어서 초보자의 첫 화면을 채운다.
    const topbar = render();
    const trailing = findByTestId(topbar, "editor-topbar-trailing") as FakeElement;
    const order: string[] = [];
    const walk = (node: FakeElement): void => {
      if (node.dataset.testid) order.push(node.dataset.testid);
      for (const child of node.children) walk(child);
    };
    walk(trailing);
    const shown = [
      "toolbar-database",
      "toolbar-resource-manager",
      "workspace-command-palette-button",
      "studio-ai-settings",
      "topbar-assistant",
      "topbar-update-check",
      "topbar-test-play",
      "menu-more-tools",
    ];
    expect(order.filter((id) => shown.includes(id))).toEqual(shown);
    // 조수·⋯ 는 DOM 에만 남고 보이지 않는다 — 조수는 아래 입력 바, ⋯ 는 왼쪽 프로젝트 메뉴가 맡는다.
    for (const moved of ["topbar-assistant", "menu-more-tools"]) expect(findByTestId(topbar, moved)?.getAttribute("aria-hidden"), moved).toBe("true");
    for (const kept of ["toolbar-database", "toolbar-resource-manager", "workspace-command-palette-button", "studio-ai-settings", "topbar-update-check", "topbar-test-play"]) {
      expect(findByTestId(topbar, kept)?.getAttribute("aria-hidden"), kept).not.toBe("true");
    }
    // ⌘K 로만 닿는 것 — 톱바 어디에도 단추가 없다.
    for (const gone of [
      "toolbar-world", "toolbar-sound-test", "toolbar-search", "topbar-battle-test", "topbar-ai-studio",
      "workspace-panels-button", "commit-history-toggle", "topbar-identity",
      "window-fullscreen", "topbar-save-status", "studio-status-strip", "ai-connection-chip", "studio-run-group",
    ]) {
      expect(findByTestId(topbar, gone), gone).toBeNull();
    }
  });

  it("⋯ 도움말 · 설정이 톱바 끝에 보이고, ⌘K 에도 AI 설정 · 언어 · 도움말 명령이 있다", async () => {
    // Break: 도움말·언어·AI 설정의 화면 입구가 다시 사라져 ⌘K 를 모르는 초보가 닿지 못한다.
    const topbar = render();
    const more = findByTestId(topbar, "menu-more-tools") as FakeElement;
    expect(more).not.toBeNull();
    expect(more.getAttribute("aria-label")).toBe("도움말 · 설정");
    const commands = listEditorCommands();
    const ids = commands.map((command) => command.id);
    for (const id of ["topbar-ai-settings", "menu-help-guide", "help-shortcuts", "menu-language-ko", "menu-language-en"]) expect(ids, id).toContain(id);
    commands.find((command) => command.id === "topbar-ai-settings")?.run();
    await vi.waitFor(() => expect(mocks.openAiSettingsModal).toHaveBeenCalledTimes(1));
  });

  it("가운데 칸은 편집 칸 한 분절이다 — 지형 · 바닥 · 상위 · 기물 · 이벤트", () => {
    const topbar = render();
    const center = findByTestId(topbar, "studio-bar-center") as FakeElement;
    const segment = findByTestId(center, "studio-layer-segment") as FakeElement;
    expect(segment).not.toBeNull();
    const ids: string[] = [];
    const walk = (node: FakeElement): void => {
      if (node.dataset.testid?.startsWith("layer-")) ids.push(node.dataset.testid);
      for (const child of node.children) walk(child);
    };
    walk(segment);
    expect(ids).toEqual(["layer-relief", "layer-lower", "layer-upper", "layer-objects", "layer-event"]);
  });
});
