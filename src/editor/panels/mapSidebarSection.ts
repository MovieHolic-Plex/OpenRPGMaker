import { conversationScopeKey } from "@/ai/conversationStore";
import { subscribeViewedAiThread } from "@/editor/aiAssistantBridge";
import { aiThreadList } from "@/editor/aiThreadList";
import { markMapSeen, subscribeThreadSeen } from "@/editor/aiThreadSeen";
import { el } from "@/util/dom";
import { editorState } from "@/editor/editorState";
import { isMapGestureActive, subscribeMapGesture } from "@/editor/mapGestureState";
import { isAiBackgroundActivityActive, onAiBackgroundActivityIdle } from "@/project/projectCommitLog";
import { isEventOnlyMapChange, isTileCellChange, store } from "@/project/store";
import { getMapFilterQuery, renderMapList, setMapListLead, syncMountedMapListActiveSelection, syncMountedMapRowMeta } from "./mapList";

/** Painting emits per pointer sample; the tree only needs the settled stroke (thumbnails). */
const TILE_PAINT_SETTLE_MS = 500;

/**
 * 왼쪽 열의 「맵」 섹션 — 어느 맵을 고칠지 고르는 트리 하나. 이름 검색칸은 열 맨 위(`search`)가 갖는다.
 * 맵 속성은 행을 두 번 누르거나 행 메뉴의 「맵 설정」으로 연다(mapPropertiesDialog).
 */
export function createMapSidebarSection(search: HTMLInputElement | null = null): { root: HTMLElement; show(): void; setLead(node: HTMLElement | null): void; dispose(): void } {
  let mapId = editorState.get().currentMapId;
  let settleTimer: ReturnType<typeof setTimeout> | null = null;
  let coalesceTimer: ReturnType<typeof setTimeout> | null = null;
  let coalesceFrame = 0;
  let lastRefreshAt = 0;
  let aiIdleHooked = false;
  let gestureUnsub: (() => void) | null = null;
  let pendingRefresh = false;
  const list = el("div", { class: "map-sidebar-list", dataset: { testid: "map-sidebar-list" } });
  const root = el("section", { class: "map-sidebar-section", attrs: { "aria-label": "맵" }, dataset: { testid: "map-sidebar-section" }, children: [list] });
  const isRenamingInside = (): boolean => {
    if (typeof document === "undefined") return false;
    if (document.querySelector(".map-context-menu")) return true;
    const active = document.activeElement;
    return Boolean(active && active.tagName === "INPUT" && root.contains(active));
  };
  const clearCoalesced = (): void => {
    if (coalesceTimer !== null) { clearTimeout(coalesceTimer); coalesceTimer = null; }
    if (coalesceFrame && typeof cancelAnimationFrame === "function") { cancelAnimationFrame(coalesceFrame); coalesceFrame = 0; }
  };
  function refresh(): void {
    pendingRefresh = false;
    clearCoalesced();
    if (settleTimer !== null) { clearTimeout(settleTimer); settleTimer = null; }
    if (root.hidden) return;
    lastRefreshAt = typeof performance !== "undefined" ? performance.now() : Date.now();
    const active = typeof document !== "undefined" ? document.activeElement : null;
    const focusedTestId = active instanceof HTMLElement && list.contains(active)
      ? active.dataset.testid ?? null
      : null;
    renderMapList(list, { externalFilter: search !== null });
    if (focusedTestId) {
      const replacement = list.querySelector<HTMLElement>(`[data-testid="${focusedTestId}"]`);
      try {
        replacement?.focus({ preventScroll: true });
      } catch {
        // headless DOM may not support focus options
      }
    }
    // 맵 보이기(revealMapInDock)는 필터를 지운다 — 검색칸 글자도 그 상태를 따라간다.
    if (search && document.activeElement !== search && search.value !== getMapFilterQuery()) search.value = getMapFilterQuery();
    // 맵이 하나뿐이면 거를 것이 없다 — 검색칸을 걷는다(버튼 줄이기 2회차). 글자가 남아 있으면 지울 수 있게 둔다.
    const searchBox = search?.parentElement;
    if (searchBox) {
      const threads = aiThreadList().snapshot();
      const hasThreads = threads.gameWide.length > 0 || threads.byMap.size > 0 || threads.echoes.size > 0;
      searchBox.hidden = Object.keys(store.getCurrent().maps).length <= 1 && !hasThreads && !search.value;
    }
  }
  const scheduleCoalescedRefresh = (): void => {
    if (root.hidden) return;
    if (isRenamingInside()) {
      pendingRefresh = true;
      return;
    }
    if (deferUntilGestureIdle()) return;
    if (!root.isConnected || typeof requestAnimationFrame !== "function") {
      refresh();
      return;
    }
    if (coalesceFrame || coalesceTimer !== null) return;
    const aiBusy = isAiBackgroundActivityActive();
    if (aiBusy && !aiIdleHooked) {
      aiIdleHooked = true;
      onAiBackgroundActivityIdle(() => {
        aiIdleHooked = false;
        if (!root.isConnected || root.hidden || isRenamingInside()) return;
        if (deferUntilGestureIdle()) return;
        refresh();
      });
    }
    const now = typeof performance !== "undefined" ? performance.now() : Date.now();
    const minGap = aiBusy ? 300 : 0;
    const wait = minGap > 0 && lastRefreshAt > 0 ? Math.max(0, minGap - (now - lastRefreshAt)) : 0;
    const queueFrame = (): void => {
      if (coalesceFrame) return;
      coalesceFrame = requestAnimationFrame(() => {
        coalesceFrame = 0;
        if (root.hidden) return;
        if (isRenamingInside()) { pendingRefresh = true; return; }
        if (deferUntilGestureIdle()) return;
        refresh();
      });
    };
    if (wait > 16) {
      coalesceTimer = setTimeout(() => {
        coalesceTimer = null;
        queueFrame();
      }, wait);
    } else {
      queueFrame();
    }
  };
  const deferUntilGestureIdle = (): boolean => {
    if (!root.isConnected || !isMapGestureActive()) return false;
    pendingRefresh = true;
    if (!gestureUnsub) {
      gestureUnsub = subscribeMapGesture((on) => {
        if (on) return;
        gestureUnsub?.();
        gestureUnsub = null;
        if (pendingRefresh && !root.hidden && !isRenamingInside()) refresh();
      });
    }
    return true;
  };
  const refreshUnlessRenaming = (): void => {
    scheduleCoalescedRefresh();
  };
  const onFocusOut = (): void => {
    if (!pendingRefresh) return;
    queueMicrotask(() => {
      if (pendingRefresh && !root.hidden && !isRenamingInside()) refresh();
    });
  };
  const markCurrentMapSeen = (id: string | null | undefined): void => {
    const project = store.getCurrent();
    if (!id || !project.maps[id]) return;
    void markMapSeen(conversationScopeKey(store.getProjectIdentity(), project), id);
  };
  markCurrentMapSeen(mapId);
  if (typeof document !== "undefined") document.addEventListener("focusout", onFocusOut);
  const unsubscribeThreads = aiThreadList().subscribe(refreshUnlessRenaming);
  const unsubscribeViewed = subscribeViewedAiThread(refreshUnlessRenaming);
  const unsubscribeSeen = subscribeThreadSeen(refreshUnlessRenaming);
  const unsubscribeEditor = editorState.subscribe(() => {
    const next = editorState.get().currentMapId;
    if (next !== mapId) {
      mapId = next;
      markCurrentMapSeen(next);
      if (!syncMountedMapListActiveSelection(list)) refresh();
    }
  });
  const unsubscribeStore = store.subscribe((_project, change) => {
    if (root.hidden) return;
    // 이름 바꾸기 중에는 다시 그리지 않는다. 포커스가 나가면 보류된 갱신을 적용한다.
    if (isRenamingInside()) {
      pendingRefresh = true;
      return;
    }
    if (isTileCellChange(change)) {
      if (settleTimer !== null) clearTimeout(settleTimer);
      settleTimer = setTimeout(() => {
        settleTimer = null;
        if (isRenamingInside()) pendingRefresh = true;
        else if (!deferUntilGestureIdle()) refresh();
      }, TILE_PAINT_SETTLE_MS);
      return;
    }
    if (isEventOnlyMapChange(change) && change.scope === "map") {
      if (syncMountedMapRowMeta(change.mapId, list)) return;
    }
    if (deferUntilGestureIdle()) return;
    scheduleCoalescedRefresh();
  });
  return {
    root,
    show: refresh,
    // 트리 맨 위(머리 바로 아래)에 끼울 줄 — 왼쪽 열의 「게임 전체」(방향 C).
    setLead: (node) => setMapListLead(list, node),
    dispose: () => {
      clearCoalesced();
      if (settleTimer !== null) clearTimeout(settleTimer);
      gestureUnsub?.();
      gestureUnsub = null;
      if (typeof document !== "undefined") document.removeEventListener("focusout", onFocusOut);
      unsubscribeThreads();
      unsubscribeViewed();
      unsubscribeSeen();
      unsubscribeEditor();
      unsubscribeStore();
    },
  };
}
