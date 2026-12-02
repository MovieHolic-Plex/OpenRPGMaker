import { el } from "@/util/dom";
import { startAiThread, subscribeViewedAiThread, viewedAiThreadState } from "@/editor/aiAssistantBridge";
import { AI_STUDIO_CHANGE_EVENT, readStudioMode, requestAiStudioToggle } from "@/editor/aiStudioMode";
import { aiThreadList } from "@/editor/aiThreadList";
import { closeAssetStore, isAssetStoreOpen } from "@/editor/assetStore/storeWorkspace";
import { closeWorkshop, isWorkshopOpen } from "@/editor/workshop/workshopWorkspace";
import { deckIcon, type DeckIconName } from "./aiDeckIcons";
import { installDelayedTooltips } from "@/editor/delayedTooltipRollout";
import { editorState } from "@/editor/editorState";
import { COMMAND_PALETTE_OPEN_EVENT } from "@/editor/panels/commandPalette";
import { selectSidebarLayer } from "@/editor/panels/leftLayerSwitcher";
import { isLeftDrawerId, LEFT_COLUMN_TOGGLE_EVENT, LEFT_DRAWER_EVENT, LEFT_INSPECT_EVENT, type LeftDrawerId } from "@/editor/panels/leftColumnDrawer";
import { getMapFilterQuery, LEFT_MAP_SEARCH_TOGGLE_EVENT, setMapFilterQuery } from "@/editor/panels/mapList";
import { openMapEventSearchModal } from "@/editor/panels/mapEventSearchModal";
import { ruleAuditViolationCountCached, RULE_AUDIT_UPDATED_EVENT } from "@/editor/panels/ruleAuditPanel";
import { closeSidebarSurface } from "@/editor/panels/sidebarSurface";
import { renderTilePalette } from "@/editor/panels/tilePalette";
import { closeSidebarInspectionMenus, openSidebarInspection } from "@/editor/panels/tileToolbarMenus";
import { store } from "@/project/store";

import { createLeftPropsPane } from "./leftPropsPane";
import { createLeftLinksPane } from "./leftLinksPane";
import { createLeftProgressPane } from "./leftProgressPane";
import { createLeftStorePane } from "./leftStorePane";
import { createLeftWorkshopPane } from "./leftWorkshopPane";
import { createMapSidebarSection } from "./mapSidebarSection";
import {
  closeThreadPopover,
  isThreadPopoverOpenFor,
  rebindThreadPopoverAnchor,
  subscribeThreadPopoverChange,
  toggleThreadPopover,
} from "./threadPopover";
import { highestMapThreadBadge, renderThreadRow, subscribeThreadSearchChange, THREAD_STATE_BADGE_TEXT, threadTitleMatches } from "./threadRows";

const COLLAPSED_KEY = "oprn:left-column-collapsed:v2";
const PALETTE_SHARE_KEY = "oprn:left-palette-share";
const PALETTE_SHARE_MIN = 28;
const PALETTE_SHARE_MAX = 78;
const NARROW_START_WIDTH = 700;

type PaletteShare = number | "auto";

function clampPaletteShare(value: number): number {
  return Math.min(PALETTE_SHARE_MAX, Math.max(PALETTE_SHARE_MIN, Math.round(value)));
}

function readPaletteShare(): PaletteShare {
  try {
    const saved = localStorage.getItem(PALETTE_SHARE_KEY);
    if (saved === null || saved === "auto") return "auto";
    const value = Number(saved);
    if (Number.isFinite(value)) return clampPaletteShare(value);
  } catch { /* restricted storage */ }
  return "auto";
}
type PaneSurface = { readonly root: HTMLElement; show(): void; dispose(): void };

const journeyScope = (): string => {
  const identity = store.getProjectIdentity();
  return `${identity.kind}:${identity.id}`;
};

const isMacPlatform = (): boolean => typeof navigator !== "undefined" && /Mac|iPhone|iPad/u.test(navigator.platform ?? "");

/**
 * 왼쪽 한 칸(목업 2026-11-03): 위에서부터 「맵·이벤트 찾기」 검색칸 → 「맵」 트리 → 「타일」 팔레트 → 아래 링크 「진행」·「기물」.
 * 세로 아이콘 막대는 없다. 진행·기물은 서랍으로 맵·타일 자리를 잠시 덮고(뒤로 단추로 돌아온다),
 * 맵 연결·공방·에셋 스토어는 ⌘K 명령이 같은 서랍을 연다(leftColumnDrawer.ts). 「검사」는 위반이 있을 때만
 * 검색칸 옆 경고 칩으로 보이고, 늘 ⌘K 「검사: 규칙 위반 보기」로 열 수 있다.
 * 접으면 12px 손잡이만 남는다. 서랍은 열릴 때만 그린다(show).
 */
export type AiSidebarWorkspaceOptions = {
  /**
   * Phase 1 풀-블리드 캔버스: 왼쪽 열을 기본 접힘으로 시작한다.
   * 이전 버전이 남긴 `oprn:left-column-collapsed="0"` 이나 일회성 원본 시트 열기가
   * 다음 실행에서 왼쪽 타일셋 열을 다시 기본 노출하지 않도록 저장 복원/기록을 끈다.
   */
  readonly defaultCollapsed?: boolean;
};

export function createAiSidebarWorkspace(
  tools: HTMLElement,
  _host: HTMLElement | null = null,
  onResize: () => void = () => {},
  options: AiSidebarWorkspaceOptions = {},
): { root: HTMLElement; isCollapsed(): boolean; setAutoCollapsed(narrow: boolean): void; dispose(): void } {
  const persistCollapse = !options.defaultCollapsed;
  let userCollapsed = options.defaultCollapsed ?? false;
  let drawer: LeftDrawerId | null = null;
  if (persistCollapse) {
    try {
      const saved = localStorage.getItem(COLLAPSED_KEY);
      if (saved === "1") userCollapsed = true;
      else if (saved === "0") userCollapsed = false;
    } catch { /* restricted storage */ }
  }
  // 폰 폭(390)이나 좁은 창에서 왼쪽 열 최소 220px 가 캔버스를 누르지 않게 자동 접힘 축을 따로 둔다.
  // 저장된 사용자 선호(userCollapsed)는 덮지 않으므로 넓은 창으로 돌아오면 원래 상태로 펴진다.
  let autoCollapsed = typeof window !== "undefined" && window.innerWidth > 0 && window.innerWidth < NARROW_START_WIDTH;
  let manualExpandOverride = false;
  const isEffectiveCollapsed = (): boolean => userCollapsed || (autoCollapsed && !manualExpandOverride);

  const search = el("input", {
    class: "left-column-search-input",
    attrs: { type: "search", placeholder: "맵·이벤트 찾기", "aria-label": "맵 이름 필터", autocomplete: "off", spellcheck: "false" },
    dataset: { testid: "map-tree-filter" },
  }) as HTMLInputElement;
  const maps = createMapSidebarSection(search);
  const drawers: Record<LeftDrawerId, PaneSurface> = {
    props: createLeftPropsPane(),
    progress: createLeftProgressPane(journeyScope),
    links: createLeftLinksPane(),
    workshop: createLeftWorkshopPane(),
    store: createLeftStorePane(),
  };
  tools.classList.add("ai-chat-sidebar-tools");

  const commitSearch = (): void => {
    if (search.dataset.composing === "1") return;
    setMapFilterQuery(search.value);
    renderGameWide();
  };
  search.addEventListener("compositionstart", () => { search.dataset.composing = "1"; });
  search.addEventListener("compositionend", () => { delete search.dataset.composing; commitSearch(); });
  search.addEventListener("input", commitSearch);
  search.addEventListener("keydown", (event) => {
    if (event.isComposing) return;
    if (event.key === "Enter") {
      event.preventDefault();
      const query = search.value.trim();
      openMapEventSearchModal(query ? { initialQuery: query } : {});
    } else if (event.key === "Escape" && !search.value && searchOpen) {
      event.preventDefault();
      event.stopPropagation();
      searchOpen = false;
      sync();
    } else if (event.key === "Escape" && search.value) {
      event.preventDefault();
      event.stopPropagation();
      search.value = "";
      setMapFilterQuery("");
      renderGameWide();
    }
  });
  const shortcut = el("button", {
    class: "left-column-search-shortcut",
    text: isMacPlatform() ? "⌘K" : "Ctrl K",
    attrs: { type: "button", title: "명령 팔레트 — 명령 실행 · 맵 이동", "aria-label": "명령 팔레트 열기" },
    dataset: { testid: "left-column-command-palette" },
    on: { click: () => window.dispatchEvent(new Event(COMMAND_PALETTE_OPEN_EVENT)) },
  });
  // 버튼 줄이기 2회차: 「Ctrl K」 글자 단추는 걷는다 — 단축키 자체가 입구다. DOM·testid 는 남긴다.
  shortcut.hidden = true;
  const badge = el("span", { class: "left-column-inspect-count", dataset: { testid: "sidebar-inspect-badge" } });
  const inspectChip = el("button", {
    class: "left-column-inspect",
    attrs: { type: "button", title: "검사: 규칙 위반 보기" },
    dataset: { testid: "sidebar-inspect" },
    children: [deckIcon("alert"), badge],
    on: { click: () => openInspection() },
  }) as HTMLButtonElement;
  inspectChip.hidden = true;
  const head = el("div", {
    class: "left-column-head",
    children: [
      el("label", {
        class: "left-column-search",
        // 「Ctrl K」 는 검색칸 안 끝에 흐름으로 둔다 — 절대 위치일 때는 입력칸 위를 덮어 긴 검색어가 그 밑으로 숨었다(vm-qa15 묶음 2).
        children: [el("span", { class: "left-column-search-icon", attrs: { "aria-hidden": "true" }, children: [deckIcon("search")] }), search, shortcut],
      }),
      inspectChip,
    ],
  });

  let selectedScope: "map" | "gamewide" = "map";
  let searchOpen = false;
  let lastCurrentMapId = editorState.get().currentMapId;

  const newThreadButton = el("button", {
    class: "ai-thread-new",
    text: "＋ 새로 시키기",
    attrs: { type: "button" },
    dataset: { testid: "ai-thread-new" },
    on: {
      click: () => {
        const currentMapId = editorState.get().currentMapId;
        const target = selectedScope === "gamewide" || !currentMapId || !store.getCurrent().maps[currentMapId]
          ? null
          : currentMapId;
        startAiThread(target);
      },
    },
  });

  const gameWideList = el("div", { class: "ai-thread-gamewide-list", attrs: { role: "group" } });
  const gameWideToggleIcon = el("span", { class: "ai-thread-gamewide-chevron", attrs: { "aria-hidden": "true" } });
  const openGameWidePopover = (): void => {
    toggleThreadPopover({
      kind: "gamewide",
      anchor: gameWideCount,
      onSelectScope: () => {
        selectedScope = "gamewide";
        renderGameWide();
      },
    });
  };
  const gameWideToggle = el("button", {
    class: "map-tree-toggle ai-thread-gamewide-toggle",
    attrs: { type: "button", "aria-expanded": "false", "aria-label": "게임 전체 대화 열기", title: "게임 전체 대화 열기" },
    dataset: { testid: "ai-thread-gamewide-toggle" },
    children: [gameWideToggleIcon],
    on: {
      click: (event) => {
        event.stopPropagation();
        openGameWidePopover();
      },
    },
  });
  // 방향 B: 평소에는 갈매기 대신 오른쪽 숫자 배지가 팝오버를 연다(DOM 자리는 들여쓰기 정렬용으로 유지).
  gameWideToggle.hidden = true;
  const gameWideBadge = el("span", {
    class: "ai-thread-map-badge",
    dataset: { testid: "ai-thread-gamewide-badge" },
  });
  gameWideBadge.hidden = true;
  const gameWideCount = el("button", {
    class: "map-tree-thread-count",
    attrs: {
      type: "button",
      "aria-haspopup": "dialog",
      "aria-expanded": "false",
      "aria-controls": "ai-thread-popover",
    },
    dataset: { testid: "ai-thread-gamewide-count" },
    on: {
      click: (event) => {
        event.stopPropagation();
        openGameWidePopover();
      },
    },
  }) as HTMLButtonElement;
  const gameWideHead = el("button", {
    class: "ai-thread-gamewide-head",
    text: "게임 전체",
    attrs: { type: "button" },
    dataset: { testid: "ai-thread-gamewide-head" },
    on: {
      click: () => {
        selectedScope = "gamewide";
        const viewed = viewedAiThreadState();
        if (!(viewed.empty && viewed.homeDecided && viewed.homeMapId === null)) {
          startAiThread(null);
        }
        renderGameWide();
      },
    },
  });
  const gameWideRow = el("div", {
    class: "ai-thread-gamewide-row",
    children: [gameWideToggle, gameWideHead, gameWideBadge, gameWideCount],
  });
  const gameWideSection = el("section", {
    class: "ai-thread-gamewide",
    attrs: { "aria-label": "게임 전체" },
    dataset: { testid: "ai-thread-gamewide" },
    children: [gameWideRow, gameWideList],
  });

  function currentFilterQuery(): string {
    return (typeof getMapFilterQuery === "function" ? getMapFilterQuery() : search.value).trim();
  }

  let lastGameWideRowsKey = "";
  function renderGameWide(): void {
    const query = currentFilterQuery();
    const allRows = aiThreadList().snapshot().gameWide;
    const filtered = query ? allRows.filter((row) => threadTitleMatches(row.title, query)) : [];
    const popoverOpen = isThreadPopoverOpenFor({ kind: "gamewide" });
    const topBadge = highestMapThreadBadge(allRows);
    const hasWorking = allRows.some((row) => row.state === "working");
    const hasNeedsAnswer = allRows.some((row) => row.state === "needs-answer");

    const nextCountText = allRows.length > 0 ? String(allRows.length) : "";
    if (gameWideCount.textContent !== nextCountText) gameWideCount.textContent = nextCountText;
    const nextCountHidden = allRows.length === 0;
    if (gameWideCount.hidden !== nextCountHidden) gameWideCount.hidden = nextCountHidden;
    const nextCountTitle = `게임 전체 대화 ${allRows.length}개 보기`;
    if (gameWideCount.title !== nextCountTitle) gameWideCount.title = nextCountTitle;
    if (gameWideCount.getAttribute("aria-label") !== nextCountTitle) gameWideCount.setAttribute("aria-label", nextCountTitle);
    const expandedStr = String(popoverOpen);
    if (gameWideCount.getAttribute("aria-expanded") !== expandedStr) gameWideCount.setAttribute("aria-expanded", expandedStr);
    gameWideCount.classList.toggle("is-open", popoverOpen);
    gameWideCount.classList.toggle("has-working", hasWorking);
    gameWideCount.classList.toggle("has-needs-answer", hasNeedsAnswer);
    if (popoverOpen) rebindThreadPopoverAnchor({ kind: "gamewide" }, gameWideCount);

    if (gameWideToggle.getAttribute("aria-expanded") !== expandedStr) gameWideToggle.setAttribute("aria-expanded", expandedStr);
    if (topBadge) {
      if (gameWideBadge.hidden) gameWideBadge.hidden = false;
      const nextBadgeClass = `ai-thread-map-badge is-${topBadge}`;
      if (gameWideBadge.className !== nextBadgeClass) gameWideBadge.className = nextBadgeClass;
      const nextBadgeText = THREAD_STATE_BADGE_TEXT[topBadge];
      if (gameWideBadge.textContent !== nextBadgeText) gameWideBadge.textContent = nextBadgeText;
      if (gameWideBadge.dataset.state !== topBadge) gameWideBadge.dataset.state = topBadge;
    } else {
      if (!gameWideBadge.hidden) gameWideBadge.hidden = true;
      if (gameWideBadge.textContent !== "") gameWideBadge.textContent = "";
      if (gameWideBadge.dataset.state !== undefined) delete gameWideBadge.dataset.state;
    }

    // 방향 B: 평소에는 트리를 순수하게 유지하고, 검색어가 있을 때만 일치한 스레드를 아래에 보여 준다.
    const showInlineSearch = Boolean(query) && filtered.length > 0;
    if (gameWideList.hidden !== !showInlineSearch) gameWideList.hidden = !showInlineSearch;
    const viewedId = viewedAiThreadState().id;
    const rowsKey = showInlineSearch
      ? `${viewedId ?? ""}|${filtered.map((row) => `${row.id}:${row.title}:${row.state}:${row.savedAt}:${row.freshness ?? ""}`).join("|")}`
      : "";
    if (rowsKey !== lastGameWideRowsKey) {
      lastGameWideRowsKey = rowsKey;
      const nodes: HTMLElement[] = showInlineSearch
        ? filtered.map((row) =>
          renderThreadRow(row, {
            selected: viewedId === row.id,
            onSelect: () => { selectedScope = "gamewide"; },
          }),
        )
        : [];
      const active = typeof document !== "undefined" ? document.activeElement : null;
      const focusedTestId = active instanceof HTMLElement && gameWideList.contains(active)
        ? active.dataset.testid ?? null
        : null;
      gameWideList.replaceChildren(...nodes);
      if (focusedTestId) {
        const replacement = gameWideList.querySelector<HTMLElement>(`[data-testid="${focusedTestId}"]`);
        try {
          replacement?.focus({ preventScroll: true });
        } catch {
          // headless DOM may not support focus options
        }
      }
    }
    const gameWideActive = selectedScope === "gamewide";
    gameWideHead.classList.toggle("is-active", gameWideActive);
    gameWideRow.classList.toggle("is-active", gameWideActive);
  }

  const back = el("button", {
    class: "left-column-drawer-back",
    attrs: { type: "button", title: "맵·타일로 돌아가기" },
    dataset: { testid: "left-drawer-back" },
    children: [el("span", { attrs: { "aria-hidden": "true" }, text: "←" }), el("span", { text: "맵·타일" })],
    on: { click: () => closeDrawer() },
  });
  const drawerShell = el("section", {
    class: "left-column-drawer",
    dataset: { testid: "left-column-drawer" },
    children: [el("div", { class: "left-column-drawer-head", children: [back] }), ...Object.values(drawers).map((surface) => surface.root)],
  });
  let paletteShare = readPaletteShare();
  const splitter = el("div", {
    class: "left-column-split",
    attrs: {
      role: "separator",
      "aria-orientation": "horizontal",
      "aria-label": "맵 목록과 타일 팔레트 경계",
      "aria-valuemin": String(PALETTE_SHARE_MIN),
      "aria-valuemax": String(PALETTE_SHARE_MAX),
      "aria-valuenow": "36",
      tabindex: "0",
      title: "드래그로 팔레트 높이 조절 · 더블클릭하면 기본",
    },
    dataset: { testid: "left-palette-split" },
  });
  const content = el("div", {
    class: "ai-chat-sidebar-content left-column-body",
    attrs: { id: "ai-sidebar-content" },
    children: [gameWideSection, maps.root, splitter, tools, drawerShell],
  });
  const sharePercent = (): number => {
    if (paletteShare !== "auto") return paletteShare;
    const height = Math.max(1, content.getBoundingClientRect().height);
    return clampPaletteShare((tools.getBoundingClientRect().height / height) * 100);
  };
  const applyPaletteShare = (): void => {
    content.style.setProperty("--left-palette-share", paletteShare === "auto" ? "auto" : `${paletteShare}%`);
    splitter.setAttribute("aria-valuenow", String(sharePercent()));
    splitter.dataset.share = paletteShare === "auto" ? "auto" : "fixed";
    content.classList.toggle("has-fixed-split", paletteShare !== "auto");
  };
  const storePaletteShare = (): void => {
    try { localStorage.setItem(PALETTE_SHARE_KEY, paletteShare === "auto" ? "auto" : String(paletteShare)); } catch { /* restricted storage */ }
  };
  applyPaletteShare();
  splitter.addEventListener("pointerdown", (event) => {
    if (event.button !== 0) return;
    event.preventDefault();
    const height = Math.max(1, content.getBoundingClientRect().height);
    const startY = event.clientY;
    const startShare = sharePercent();
    const move = (next: PointerEvent): void => {
      paletteShare = clampPaletteShare(startShare + ((startY - next.clientY) / height) * 100);
      applyPaletteShare();
    };
    const end = (): void => {
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", end);
      window.removeEventListener("pointercancel", end);
      storePaletteShare();
    };
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", end);
    window.addEventListener("pointercancel", end);
  });
  splitter.addEventListener("dblclick", () => {
    paletteShare = "auto";
    applyPaletteShare();
    storePaletteShare();
  });
  splitter.addEventListener("keydown", (event) => {
    if (event.key !== "ArrowUp" && event.key !== "ArrowDown") return;
    event.preventDefault();
    paletteShare = clampPaletteShare(sharePercent() + (event.key === "ArrowUp" ? 4 : -4));
    applyPaletteShare();
    storePaletteShare();
  });

  const link = (id: "progress" | "props", icon: DeckIconName, label: string): HTMLButtonElement => el("button", {
    class: "left-column-link",
    attrs: { type: "button", "aria-label": label },
    dataset: { testid: `sidebar-${id}`, leftPane: id },
    children: [deckIcon(icon), el("span", { text: label })],
    on: { click: () => (drawer === id ? closeDrawer() : openDrawer(id)) },
  }) as HTMLButtonElement;
  const links = { progress: link("progress", "flag", "진행"), props: link("props", "box", "기물") };
  // 버튼 줄이기 2회차: 「진행」·「기물」 서랍 입구는 톱바 프로젝트 메뉴로 옮겼다(openLeftDrawer). 단추는 DOM 에만 남긴다.
  links.progress.hidden = true;
  links.props.hidden = true;
  const collapseButton = el("button", {
    class: "left-column-collapse",
    attrs: { type: "button", "aria-label": "왼쪽 열", title: "왼쪽 열 접기" },
    dataset: { testid: "left-column-collapse", leftPane: "column" },
    children: [deckIcon("sidebar")],
    on: { click: () => setCollapsed(!isEffectiveCollapsed()) },
  });
  const nav = el("nav", {
    class: "left-column-links",
    attrs: { "aria-label": "왼쪽 열 링크" },
    children: [links.progress, links.props, collapseButton],
  });
  const restore = el("button", {
    class: "left-column-restore",
    attrs: { type: "button", "aria-label": "왼쪽 열 펴기", title: "왼쪽 열 펴기" },
    dataset: { testid: "left-column-restore" },
    on: { click: () => setCollapsed(false) },
  });
  const root = el("aside", {
    class: "ai-chat-sidebar left-column",
    attrs: { "aria-label": "왼쪽 열" },
    dataset: { testid: "editor-ai-sidebar" },
    children: [newThreadButton, head, content, nav, restore],
  });

  function closeAuxiliaryOverlays(except?: LeftDrawerId): void {
    if (except !== "workshop" && isWorkshopOpen()) closeWorkshop();
    if (except !== "store" && isAssetStoreOpen()) closeAssetStore();
    if (readStudioMode()) requestAiStudioToggle();
  }
  function openInspection(): void {
    closeAuxiliaryOverlays();
    const state = editorState.get();
    if (state.layer === "event" || state.tool === "relief") {
      selectSidebarLayer("lower");
      const paletteRoot = tools.dataset.testid === "left-palette-root"
        ? tools
        : tools.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
      if (paletteRoot) renderTilePalette(paletteRoot);
    }
    closeDrawer();
    openSidebarInspection("ruleAudit");
  }
  function syncBadge(): void {
    const count = ruleAuditViolationCountCached();
    badge.textContent = count > 99 ? "99+" : String(count);
    inspectChip.hidden = count === 0;
    inspectChip.setAttribute("aria-label", count > 0 ? `검사 — 규칙 위반 ${count}건` : "검사");
    inspectChip.dataset.count = String(count);
  }
  function sync(): void {
    const collapsed = isEffectiveCollapsed();
    root.classList.toggle("is-collapsed", collapsed);
    root.closest(".editor-layout")?.classList.toggle("has-open-left-sidebar", !collapsed);
    root.classList.toggle("has-drawer", drawer !== null);
    if (head.hidden !== (collapsed || (!searchOpen && !search.value.trim()))) head.hidden = collapsed || (!searchOpen && !search.value.trim());
    if (content.hidden !== collapsed) content.hidden = collapsed;
    if (nav.hidden !== collapsed) nav.hidden = collapsed;
    if (restore.hidden !== !collapsed) restore.hidden = !collapsed;
    const hideMain = collapsed || drawer !== null;
    if (hideMain) {
      closeSidebarSurface();
      closeSidebarInspectionMenus();
      closeThreadPopover();
    }
    // 방향 C: 「＋ 새로 시키기」 는 DOM 에만 — 새 대화는 ⌘K 「조수: 이 맵에 새로 시키기」 · 조수 도크 · 아래 바가 맡는다.
    if (!newThreadButton.hidden) newThreadButton.hidden = true;
    if (gameWideSection.hidden !== hideMain) gameWideSection.hidden = hideMain;
    if (splitter.hidden !== hideMain) splitter.hidden = hideMain;
    if (tools.hidden !== hideMain) tools.hidden = hideMain;
    if (maps.root.hidden !== hideMain) maps.root.hidden = hideMain;
    const hideDrawer = collapsed || drawer === null;
    if (drawerShell.hidden !== hideDrawer) drawerShell.hidden = hideDrawer;
    for (const [id, surface] of Object.entries(drawers)) {
      const nextHidden = collapsed || drawer !== id;
      if (surface.root.hidden !== nextHidden) surface.root.hidden = nextHidden;
    }
    const nextPane = drawer ?? "main";
    if (root.dataset.pane !== nextPane) root.dataset.pane = nextPane;
    for (const [id, button] of Object.entries(links)) {
      const open = !collapsed && drawer === id;
      button.setAttribute("aria-pressed", String(open));
      button.setAttribute("aria-expanded", String(open));
    }
    collapseButton.setAttribute("aria-expanded", String(!collapsed));
    // 「보기」 메뉴가 이 단추를 「왼쪽 열」 패널 항목으로 비춘다(workspaceBar.syncPanelItems).
    collapseButton.setAttribute("aria-pressed", String(!collapsed));
  }
  function reveal(): void {
    if (isEffectiveCollapsed()) return;
    if (drawer) drawers[drawer].show();
    else {
      renderGameWide();
      maps.show();
    }
  }
  function persist(): void {
    if (!persistCollapse) return;
    try { localStorage.setItem(COLLAPSED_KEY, userCollapsed ? "1" : "0"); } catch { /* restricted storage */ }
  }
  function setCollapsed(next: boolean): void {
    const wasCollapsed = isEffectiveCollapsed();
    userCollapsed = next;
    manualExpandOverride = !next && autoCollapsed;
    persist();
    if (isEffectiveCollapsed() === wasCollapsed) return;
    sync();
    reveal();
    onResize();
  }
  function setAutoCollapsed(narrow: boolean): void {
    const wasCollapsed = isEffectiveCollapsed();
    autoCollapsed = narrow;
    if (!narrow) manualExpandOverride = false;
    if (isEffectiveCollapsed() === wasCollapsed) return;
    sync();
    reveal();
  }
  function openDrawer(next: LeftDrawerId): void {
    closeAuxiliaryOverlays(next);
    drawer = next;
    const wasCollapsed = isEffectiveCollapsed();
    userCollapsed = false;
    if (autoCollapsed) manualExpandOverride = true;
    sync();
    persist();
    reveal();
    if (wasCollapsed) onResize();
  }
  function closeDrawer(): void {
    const wasCollapsed = isEffectiveCollapsed();
    if (drawer === null && !wasCollapsed) return;
    if (drawer === "workshop" && isWorkshopOpen()) closeWorkshop();
    if (drawer === "store" && isAssetStoreOpen()) closeAssetStore();
    drawer = null;
    userCollapsed = false;
    if (autoCollapsed) manualExpandOverride = true;
    sync();
    persist();
    reveal();
    if (wasCollapsed) onResize();
  }
  // 레이어 전환(바닥/상위/이벤트/지형)·맵 보기 신호는 이미 펼쳐진 왼쪽 열의 서랍만 닫고
  // 메인으로 돌린다. 접힌 왼쪽 열을 자동으로 펼치지 않는다.
  const showMain = (): void => {
    if (isEffectiveCollapsed()) return;
    closeDrawer();
  };
  const onDrawerRequest = (event: Event): void => {
    const id = event instanceof CustomEvent ? event.detail : null;
    if (isLeftDrawerId(id)) openDrawer(id);
  };
  const onToggle = (): void => setCollapsed(!isEffectiveCollapsed());
  const onStudioChange = (event: Event): void => {
    if (event instanceof CustomEvent && event.detail?.open) {
      closeSidebarSurface();
      closeSidebarInspectionMenus();
      closeThreadPopover();
    }
  };
  const unsubscribeThreads = aiThreadList().subscribe(() => {
    if (!isEffectiveCollapsed() && drawer === null) renderGameWide();
  });
  const unsubscribeThreadPopover = subscribeThreadPopoverChange(() => {
    if (!isEffectiveCollapsed() && drawer === null) renderGameWide();
  });
  const unsubscribeThreadSearch = subscribeThreadSearchChange(() => {
    if (!isEffectiveCollapsed() && drawer === null) renderGameWide();
  });
  const unsubscribeViewedThread = subscribeViewedAiThread(() => {
    const viewed = viewedAiThreadState();
    if (viewed.homeDecided) {
      selectedScope = viewed.homeMapId === null ? "gamewide" : "map";
    }
    if (!isEffectiveCollapsed() && drawer === null) renderGameWide();
  });
  const unsubscribeEditorScope = editorState.subscribe(() => {
    const nextMapId = editorState.get().currentMapId;
    if (nextMapId !== lastCurrentMapId) {
      lastCurrentMapId = nextMapId;
      if (nextMapId) selectedScope = "map";
      if (!isEffectiveCollapsed() && drawer === null) renderGameWide();
    }
  });
  window.addEventListener("oprn:ai-sidebar-tools", showMain);
  window.addEventListener("oprn:ai-sidebar-maps", showMain);
  window.addEventListener(LEFT_DRAWER_EVENT, onDrawerRequest);
  const onSearchToggle = (): void => {
    searchOpen = !(searchOpen || search.value.trim().length > 0);
    if (!searchOpen && search.value) {
      search.value = "";
      setMapFilterQuery("");
      renderGameWide();
    }
    sync();
    if (searchOpen) {
      try { search.focus({ preventScroll: true }); } catch { /* headless DOM */ }
    }
  };
  window.addEventListener(LEFT_MAP_SEARCH_TOGGLE_EVENT, onSearchToggle);
  // 「게임 전체」 줄은 맵 트리 맨 위(「맵」 머리 바로 아래)에 놓인다 — 시안 mock-C.
  maps.setLead(gameWideSection);
  window.addEventListener(LEFT_COLUMN_TOGGLE_EVENT, onToggle);
  window.addEventListener(LEFT_INSPECT_EVENT, openInspection);
  window.addEventListener(AI_STUDIO_CHANGE_EVENT, onStudioChange);
  window.addEventListener(RULE_AUDIT_UPDATED_EVENT, syncBadge);
  sync();
  // 칩은 규칙 감사가 끝났다고 알릴 때(RULE_AUDIT_UPDATED_EVENT) 채운다. 올리면서 직접 세지 않는다 —
  // 도구줄 ⋯ 배지가 같은 캐시를 데우고 그 알림을 낸다.
  reveal();
  installDelayedTooltips(root);
  return { root, isCollapsed: isEffectiveCollapsed, setAutoCollapsed, dispose: () => {
    closeThreadPopover();
    unsubscribeThreads();
    unsubscribeThreadPopover();
    unsubscribeThreadSearch();
    unsubscribeViewedThread();
    unsubscribeEditorScope();
    maps.dispose();
    for (const surface of Object.values(drawers)) surface.dispose();
    window.removeEventListener("oprn:ai-sidebar-tools", showMain);
    window.removeEventListener("oprn:ai-sidebar-maps", showMain);
    window.removeEventListener(LEFT_DRAWER_EVENT, onDrawerRequest);
    window.removeEventListener(LEFT_MAP_SEARCH_TOGGLE_EVENT, onSearchToggle);
    window.removeEventListener(LEFT_COLUMN_TOGGLE_EVENT, onToggle);
    window.removeEventListener(LEFT_INSPECT_EVENT, openInspection);
    window.removeEventListener(AI_STUDIO_CHANGE_EVENT, onStudioChange);
    window.removeEventListener(RULE_AUDIT_UPDATED_EVENT, syncBadge);
  } };
}
