// editor/panels/threadPopover.ts
// 방향 B(2026-11-30): 맵 트리를 순수하게 유지하고, 맵·게임 전체의 대화 목록은
// 숫자 배지 클릭으로 여는 전용 팝오버(전체/진행 필터 · 검색 · ＋ 새 작업)에서 고른다.

import { startAiThread, subscribeViewedAiThread, viewedAiThreadState } from "@/editor/aiAssistantBridge";
import { aiThreadList, type ThreadRow, type ThreadState } from "@/editor/aiThreadList";
import { subscribeThreadSeen } from "@/editor/aiThreadSeen";
import { clearMapDissolveVeil } from "@/editor/mapDissolveVeil";
import { selectEditorMap } from "@/editor/mapSelection";
import { closeMapContextMenu } from "@/editor/panels/mapContextMenu";
import { SIDEBAR_SURFACE_OPEN } from "@/editor/panels/sidebarSurface";
import { renderThreadRow, threadTitleMatches } from "@/editor/panels/threadRows";
import { registerModal, unregisterModal } from "@/editor/ui/modalStack";
import { store } from "@/project/store";
import type { MapId } from "@/project/types";
import { el } from "@/util/dom";

export type ThreadPopoverScope =
  | { readonly kind: "gamewide" }
  | { readonly kind: "map"; readonly mapId: MapId; readonly label: string };

export type ThreadPopoverRequest = ThreadPopoverScope & {
  readonly anchor: HTMLElement;
  readonly onSelectScope?: () => void;
};

type ThreadFilterMode = "all" | "active";

const SEARCH_THRESHOLD = 5;

let activeState: {
  readonly scope: ThreadPopoverScope;
  readonly scopeKey: string;
  anchor: HTMLElement;
  readonly onSelectScope?: () => void;
  readonly panel: HTMLElement;
  readonly titleEl: HTMLElement;
  readonly filterAllBtn: HTMLButtonElement;
  readonly filterActiveBtn: HTMLButtonElement;
  readonly searchWrap: HTMLElement;
  readonly searchInput: HTMLInputElement;
  readonly listEl: HTMLElement;
  filter: ThreadFilterMode;
  query: string;
  readonly cleanup: () => void;
} | null = null;

const changeListeners = new Set<() => void>();

function scopeKeyOf(scope: ThreadPopoverScope): string {
  return scope.kind === "gamewide" ? "gamewide" : `map:${scope.mapId}`;
}

function notifyChange(): void {
  for (const listener of [...changeListeners]) listener();
}

export function subscribeThreadPopoverChange(listener: () => void): () => void {
  changeListeners.add(listener);
  return () => {
    changeListeners.delete(listener);
  };
}

export function isThreadPopoverOpenFor(scope: ThreadPopoverScope): boolean {
  return activeState !== null && activeState.scopeKey === scopeKeyOf(scope);
}

export function toggleThreadPopover(request: ThreadPopoverRequest): boolean {
  const key = scopeKeyOf(request);
  if (activeState && activeState.scopeKey === key) {
    closeThreadPopover(true);
    return false;
  }
  openThreadPopover(request);
  return true;
}

const IN_PROGRESS_ORDER: Readonly<Record<ThreadState, number>> = {
  working: 0,
  "needs-answer": 1,
  waiting: 2,
};

function isInProgressThread(row: ThreadRow): boolean {
  return row.state !== undefined;
}

function compareInProgress(a: ThreadRow, b: ThreadRow): number {
  const rankA = a.state ? IN_PROGRESS_ORDER[a.state] : 99;
  const rankB = b.state ? IN_PROGRESS_ORDER[b.state] : 99;
  return rankA - rankB || b.savedAt - a.savedAt || a.id.localeCompare(b.id);
}

function resolveScopeData(scope: ThreadPopoverScope): {
  readonly title: string;
  readonly threads: readonly ThreadRow[];
  readonly echoes: readonly ThreadRow[];
  readonly homeMapId: MapId | null;
} {
  const snapshot = aiThreadList().snapshot();
  if (scope.kind === "gamewide") {
    return {
      title: "게임 전체 대화",
      threads: snapshot.gameWide,
      echoes: [],
      homeMapId: null,
    };
  }
  const mapName = store.getCurrent().maps[scope.mapId]?.name?.trim() || scope.label;
  return {
    title: `${mapName} 대화`,
    threads: snapshot.byMap.get(scope.mapId) ?? [],
    echoes: snapshot.echoes.get(scope.mapId) ?? [],
    homeMapId: scope.mapId,
  };
}

function positionPopover(panel: HTMLElement, anchor: HTMLElement): void {
  if (typeof window === "undefined") return;
  const margin = 8;
  const topBarBottom = document.querySelector(".topbar")?.getBoundingClientRect().bottom ?? 0;
  const topInset = Math.max(margin, topBarBottom + 4);
  const statusBar = document.querySelector<HTMLElement>('[data-testid="editor-statusbar"]');
  const bottomEdge = Math.min(window.innerHeight - margin, (statusBar?.getBoundingClientRect().top ?? window.innerHeight) - 6);
  const availableHeight = Math.max(180, Math.floor(bottomEdge - topInset));
  panel.style.maxHeight = `${Math.min(460, availableHeight)}px`;

  const anchorRect = anchor.getBoundingClientRect();
  const sidebarRect = anchor.closest<HTMLElement>('[data-testid="editor-ai-sidebar"]')?.getBoundingClientRect() ?? null;
  const panelWidth = Math.max(260, Math.min(312, panel.offsetWidth || 288));
  const preferredLeft = (sidebarRect ? sidebarRect.right : anchorRect.right) + 8;

  let left: number;
  if (preferredLeft + panelWidth + margin <= window.innerWidth) {
    left = preferredLeft;
  } else {
    left = Math.max(margin, window.innerWidth - panelWidth - margin);
  }

  const measuredHeight = panel.offsetHeight || Math.min(360, availableHeight);
  const preferredTop = anchorRect.top - 8;
  const maxTop = Math.max(topInset, bottomEdge - measuredHeight);
  const top = Math.max(topInset, Math.min(preferredTop, maxTop));

  panel.style.left = `${Math.round(left)}px`;
  panel.style.top = `${Math.round(top)}px`;
}

function renderActivePopover(): void {
  if (!activeState) return;
  const state = activeState;
  const { title, threads, echoes } = resolveScopeData(state.scope);
  state.titleEl.textContent = title;

  const totalCount = threads.length + echoes.length;
  const activeCount = threads.filter(isInProgressThread).length;

  state.filterAllBtn.textContent = `전체 ${totalCount}`;
  state.filterAllBtn.classList.toggle("is-active", state.filter === "all");
  state.filterAllBtn.setAttribute("aria-pressed", String(state.filter === "all"));

  state.filterActiveBtn.textContent = `진행 ${activeCount}`;
  state.filterActiveBtn.classList.toggle("is-active", state.filter === "active");
  state.filterActiveBtn.setAttribute("aria-pressed", String(state.filter === "active"));

  const showSearch = totalCount >= SEARCH_THRESHOLD || state.query.length > 0;
  state.searchWrap.hidden = !showSearch;

  const query = state.query.trim();
  const matchesFilter = (row: ThreadRow): boolean => {
    if (state.filter === "active" && !isInProgressThread(row)) return false;
    if (query && !threadTitleMatches(row.title, query)) return false;
    return true;
  };

  const filteredThreads = threads.filter(matchesFilter);
  const inProgressThreads = filteredThreads.filter(isInProgressThread).sort(compareInProgress);
  const completedThreads = state.filter === "active"
    ? []
    : filteredThreads.filter((row) => !isInProgressThread(row));
  const filteredEchoes = state.filter === "active"
    ? []
    : echoes.filter((row) => !query || threadTitleMatches(row.title, query));

  const viewedId = viewedAiThreadState().id;
  const prevScrollTop = state.listEl.scrollTop;
  const activeEl = typeof document !== "undefined" ? document.activeElement : null;
  const focusedTestId = activeEl instanceof HTMLElement && state.listEl.contains(activeEl)
    ? activeEl.dataset.testid ?? null
    : null;

  const nodes: HTMLElement[] = [];
  const appendRow = (row: ThreadRow): void => {
    nodes.push(
      renderThreadRow(row, {
        selected: viewedId === row.id,
        onSelect: () => {
          state.onSelectScope?.();
          closeThreadPopover(false);
        },
      }),
    );
  };
  if (state.filter === "active") {
    for (const row of inProgressThreads) appendRow(row);
  } else if (inProgressThreads.length > 0) {
    nodes.push(
      el("div", {
        class: "ai-thread-popover-section-label is-in-progress",
        text: `진행 중 (${inProgressThreads.length})`,
        dataset: { testid: "ai-thread-popover-section-active" },
      }),
    );
    for (const row of inProgressThreads) appendRow(row);
    if (completedThreads.length > 0) {
      nodes.push(
        el("div", {
          class: "ai-thread-popover-section-label is-completed",
          text: `완료 (${completedThreads.length})`,
          dataset: { testid: "ai-thread-popover-section-completed" },
        }),
      );
      for (const row of completedThreads) appendRow(row);
    }
  } else {
    for (const row of completedThreads) appendRow(row);
  }
  if (filteredEchoes.length > 0) {
    nodes.push(
      el("div", {
        class: "ai-thread-popover-section-label",
        text: "다른 맵에서 수정",
      }),
    );
    for (const echo of filteredEchoes) {
      nodes.push(
        renderThreadRow(echo, {
          echo: true,
          selected: viewedId === echo.id,
          onSelect: () => {
            closeThreadPopover(false);
          },
        }),
      );
    }
  }
  if (nodes.length === 0) {
    const emptyText = query
      ? "일치하는 대화가 없습니다"
      : state.filter === "active"
        ? "진행 중이거나 확인이 필요한 대화가 없습니다"
        : "이곳의 대화가 아직 없습니다";
    nodes.push(
      el("div", {
        class: "ai-thread-popover-empty",
        text: emptyText,
        dataset: { testid: "ai-thread-popover-empty" },
      }),
    );
  }

  state.listEl.replaceChildren(...nodes);
  state.listEl.scrollTop = prevScrollTop;

  if (focusedTestId) {
    const replacement = state.listEl.querySelector<HTMLElement>(`[data-testid="${focusedTestId}"]`);
    try {
      replacement?.focus({ preventScroll: true });
    } catch {
      // headless DOM may not support focus options
    }
  }

  if (state.anchor.isConnected) {
    positionPopover(state.panel, state.anchor);
  }
}

export function openThreadPopover(request: ThreadPopoverRequest): void {
  closeThreadPopover(false);
  closeMapContextMenu();

  const scope: ThreadPopoverScope = request.kind === "gamewide"
    ? { kind: "gamewide" }
    : { kind: "map", mapId: request.mapId, label: request.label };
  const scopeKey = scopeKeyOf(scope);

  const titleEl = el("h4", {
    class: "ai-thread-popover-title",
    dataset: { testid: "ai-thread-popover-title" },
  });

  const newButton = el("button", {
    class: "ai-thread-popover-new",
    text: "＋ 새 작업",
    attrs: { type: "button", title: "이 범위에서 새 대화 시작" },
    dataset: { testid: "ai-thread-popover-new" },
    on: {
      click: (event) => {
        event.stopPropagation();
        const { homeMapId } = resolveScopeData(scope);
        request.onSelectScope?.();
        closeThreadPopover(false);
        if (homeMapId && store.getCurrent().maps[homeMapId]) {
          clearMapDissolveVeil();
          selectEditorMap(homeMapId);
        }
        startAiThread(homeMapId);
      },
    },
  });

  const header = el("div", {
    class: "ai-thread-popover-head",
    children: [titleEl, newButton],
  });

  const filterAllBtn = el("button", {
    class: "ai-thread-popover-filter is-active",
    attrs: { type: "button", "aria-pressed": "true" },
    dataset: { testid: "ai-thread-popover-filter-all" },
    on: {
      click: (event) => {
        event.stopPropagation();
        if (!activeState || activeState.filter === "all") return;
        activeState.filter = "all";
        renderActivePopover();
      },
    },
  }) as HTMLButtonElement;

  const filterActiveBtn = el("button", {
    class: "ai-thread-popover-filter",
    attrs: { type: "button", "aria-pressed": "false" },
    dataset: { testid: "ai-thread-popover-filter-active" },
    on: {
      click: (event) => {
        event.stopPropagation();
        if (!activeState || activeState.filter === "active") return;
        activeState.filter = "active";
        renderActivePopover();
      },
    },
  }) as HTMLButtonElement;

  const filterBar = el("div", {
    class: "ai-thread-popover-filters",
    attrs: { role: "group", "aria-label": "대화 필터" },
    children: [filterAllBtn, filterActiveBtn],
  });

  const searchInput = el("input", {
    class: "ai-thread-popover-search-input",
    attrs: {
      type: "search",
      placeholder: "대화 찾기",
      "aria-label": "대화 제목 찾기",
      autocomplete: "off",
      spellcheck: "false",
    },
    dataset: { testid: "ai-thread-popover-search" },
  }) as HTMLInputElement;

  let composing = false;
  searchInput.addEventListener("compositionstart", () => { composing = true; });
  searchInput.addEventListener("compositionend", () => {
    composing = false;
    if (!activeState) return;
    activeState.query = searchInput.value;
    renderActivePopover();
  });
  searchInput.addEventListener("input", () => {
    if (composing || !activeState) return;
    activeState.query = searchInput.value;
    renderActivePopover();
  });
  searchInput.addEventListener("keydown", (event) => {
    if (event.isComposing) return;
    if (event.key === "Escape" && searchInput.value) {
      event.preventDefault();
      event.stopPropagation();
      searchInput.value = "";
      if (activeState) {
        activeState.query = "";
        renderActivePopover();
      }
    } else if (event.key === "ArrowDown" && activeState) {
      const firstRow = activeState.listEl.querySelector<HTMLButtonElement>(".ai-thread-row");
      if (firstRow) {
        event.preventDefault();
        firstRow.focus();
      }
    }
  });

  const searchWrap = el("div", {
    class: "ai-thread-popover-search",
    children: [searchInput],
  });

  const listEl = el("div", {
    class: "ai-thread-popover-list",
    attrs: { role: "list" },
    dataset: { testid: "ai-thread-popover-list" },
  });

  const panel = el("section", {
    class: "ai-thread-popover",
    attrs: {
      id: "ai-thread-popover",
      role: "dialog",
      "aria-modal": "false",
      "aria-label": scope.kind === "gamewide" ? "게임 전체 대화 목록" : `${scope.label} 대화 목록`,
      tabindex: "-1",
    },
    dataset: {
      testid: "ai-thread-popover",
      scope: scopeKey,
    },
    children: [header, filterBar, searchWrap, listEl],
  });

  const onListKeyDown = (event: KeyboardEvent): void => {
    if (!(event.target instanceof HTMLButtonElement) || !event.target.classList.contains("ai-thread-row")) return;
    if (!["ArrowDown", "ArrowUp", "Home", "End"].includes(event.key)) return;
    const rows = Array.from(listEl.querySelectorAll<HTMLButtonElement>(".ai-thread-row"));
    if (rows.length === 0) return;
    const index = rows.indexOf(event.target);
    const next = event.key === "Home"
      ? 0
      : event.key === "End"
        ? rows.length - 1
        : (index + (event.key === "ArrowDown" ? 1 : -1) + rows.length) % rows.length;
    event.preventDefault();
    event.stopPropagation();
    rows[next]?.focus();
  };
  listEl.addEventListener("keydown", onListKeyDown);

  const onPointerDown = (event: Event): void => {
    if (!activeState || !(event.target instanceof Node)) return;
    if (activeState.panel.contains(event.target)) return;
    if (activeState.anchor.contains(event.target)) return;
    if (event.target instanceof Element) {
      // 팝오버 안 스레드 우클릭 메뉴·이름 바꾸기/삭제 확인 모달을 누를 때는 팝오버를 유지한다.
      if (event.target.closest(".map-context-menu, [aria-modal='true'], .app-modal, .oprn-modal-backdrop")) return;
    }
    closeThreadPopover(false);
  };
  const onSurfaceOpen = (): void => {
    closeThreadPopover(false);
  };
  const onResize = (): void => {
    if (activeState && activeState.anchor.isConnected) {
      positionPopover(activeState.panel, activeState.anchor);
    }
  };

  const unsubscribeThreads = aiThreadList().subscribe(renderActivePopover);
  const unsubscribeViewed = subscribeViewedAiThread(renderActivePopover);
  const unsubscribeSeen = subscribeThreadSeen(renderActivePopover);

  document.body.append(panel);
  registerModal(panel, () => closeThreadPopover(true));
  document.addEventListener("pointerdown", onPointerDown, true);
  document.addEventListener(SIDEBAR_SURFACE_OPEN, onSurfaceOpen);
  if (typeof window !== "undefined") window.addEventListener("resize", onResize);

  const cleanup = (): void => {
    unsubscribeThreads();
    unsubscribeViewed();
    unsubscribeSeen();
    listEl.removeEventListener("keydown", onListKeyDown);
    document.removeEventListener("pointerdown", onPointerDown, true);
    document.removeEventListener(SIDEBAR_SURFACE_OPEN, onSurfaceOpen);
    if (typeof window !== "undefined") window.removeEventListener("resize", onResize);
  };

  activeState = {
    scope,
    scopeKey,
    anchor: request.anchor,
    onSelectScope: request.onSelectScope,
    panel,
    titleEl,
    filterAllBtn,
    filterActiveBtn,
    searchWrap,
    searchInput,
    listEl,
    filter: "all",
    query: "",
    cleanup,
  };

  renderActivePopover();
  positionPopover(panel, request.anchor);
  notifyChange();

  const initialFocus = (!searchWrap.hidden ? searchInput : listEl.querySelector<HTMLElement>(".ai-thread-row")) ?? newButton;
  try {
    initialFocus.focus({ preventScroll: true });
  } catch {
    // headless DOM may not support focus options
  }
}

export function closeThreadPopover(restoreFocus = false): void {
  const prev = activeState;
  if (!prev) return;
  activeState = null;
  prev.cleanup();
  unregisterModal(prev.panel);
  prev.panel.remove();
  notifyChange();
  if (restoreFocus && prev.anchor.isConnected) {
    try {
      prev.anchor.focus({ preventScroll: true });
    } catch {
      // headless DOM may not support focus options
    }
  }
}

export function rebindThreadPopoverAnchor(scope: ThreadPopoverScope, anchor: HTMLElement): void {
  if (!activeState || activeState.scopeKey !== scopeKeyOf(scope)) return;
  activeState.anchor = anchor;
  if (anchor.isConnected) positionPopover(activeState.panel, anchor);
}

export function resetThreadPopoverForTests(): void {
  closeThreadPopover(false);
  changeListeners.clear();
}
