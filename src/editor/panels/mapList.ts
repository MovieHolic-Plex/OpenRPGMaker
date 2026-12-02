import { conversationScopeKey } from "@/ai/conversationStore";
import { addMapFolder, duplicateMap, moveMapInTree, moveMapsInTree, renameMap, setStartMap } from "@/editor/actions";
import { viewedAiThreadState } from "@/editor/aiAssistantBridge";
import { aiThreadList, type ThreadFreshness, type ThreadListSnapshot, type ThreadRow } from "@/editor/aiThreadList";
import { mapFreshnessFor } from "@/editor/aiThreadSeen";
import { clearMapDissolveVeil } from "@/editor/mapDissolveVeil";
import { attachDelayedTooltip } from "@/editor/delayedTooltip";
import { confirmAndDeleteMap, confirmAndDeleteMapRecursive, confirmAndDeleteMaps, confirmAndDissolveFolder } from "@/editor/mapDeleteConfirm";
import { editorState } from "@/editor/editorState";
import { addParentChildTransfers, bestTestStartCell } from "@/editor/mapParentLink";
import { canOpenEditorMap, selectEditorMap } from "@/editor/mapSelection";
import { mapTreeDropRelation, type MapTreeDropRelation } from "@/editor/mapTreeDrop";
import { openMapCreateDialog, openMapCreateUnder } from "@/editor/panels/mapCreateDialog";
import { createMapThumbnail } from "@/editor/panels/mapThumbnail";
import { currentMapAiBadges, mapAiBadgeElements, onMapAiBadgesChange, type MapAiBadge } from "@/editor/panels/mapTreeAiBadges";
import { openTestPlayModal } from "@/editor/panels/testPlayModal";
import { openMapContextMenu, type MapContextMenuItem, type MapContextMenuPoint } from "@/editor/panels/mapContextMenu";
import { renderMapInspector, type MapInspectorAction, type MapInspectorView } from "@/editor/panels/mapInspectorPane";
import { openMapPropertiesDialog } from "@/editor/panels/mapPropertiesDialog";
import { openMapShiftDialog } from "@/editor/panels/mapShiftDialog";
import { scrollWithinScroller } from "@/editor/panels/eventEditor/scrollIntoNearestScroller";
import { collectMapInspection, type MapInspection } from "@/project/mapInspection";
import { collectMapLinkStats, mapOutgoingTransferSignature } from "@/project/mapLinkStats";
import {
  canReparentMap,
  findParentMapId,
  findTreeNode,
  isMapTreeFolder,
  mapTreeNodeLabel,
  nextMapAfterRemoval,
  selectionRoots,
  siblingIndex,
} from "@/project/mapTree";
import { store } from "@/project/store";
import { toast } from "@/util/toast";
import { t } from "@/i18n";
import { isJpCityMap, openJpCityPinRepairDialog } from "@/editor/jpCityPinRepairDialog";
import type { MapId, MapTreeNode, Project } from "@/project/types";
import { clearChildren, el } from "@/util/dom";
import { isMapPanelCollapsed, setMapPanelCollapsed, toggleMapPanelCollapsed } from "@/editor/workspace/mapPanelSection";
import {
  highestMapThreadBadge,
  notifyThreadSearchChange,
  renderThreadRow,
  THREAD_STATE_BADGE_TEXT,
  threadTitleMatches,
} from "./threadRows";
import {
  isThreadPopoverOpenFor,
  rebindThreadPopoverAnchor,
  resetThreadPopoverForTests,
  subscribeThreadPopoverChange,
  toggleThreadPopover,
} from "./threadPopover";

type RenderNodeContext = {
  readonly activeId: string;
  /** 맵 id → 「조수 작업 중 / 잠금 대기」 배지(mapTreeAiBadges). */
  readonly aiBadges: ReadonlyMap<string, readonly MapAiBadge[]>;
  readonly canDeleteMap: boolean;
  readonly mapFreshness: (mapId: MapId) => ThreadFreshness | undefined;
  readonly startMapId: MapId;
  readonly threads: ThreadListSnapshot;
  readonly viewedThreadId: string | null;
  readonly visibleIds: ReadonlySet<MapId>;
};

type TreeActionSpec = {
  readonly action: () => void;
  readonly ariaExpanded?: boolean;
  readonly disabled?: boolean;
  readonly icon: string;
  readonly label: string;
  /** 헤더의 주 동작 — 글자 라벨과 강조 톤을 받는 버튼 하나. */
  readonly primary?: boolean;
  readonly text?: string;
  readonly testId: string;
};

type RenderNodeSpec = {
  readonly context: RenderNodeContext;
  readonly depth: number;
  readonly host: HTMLElement;
  readonly node: MapTreeNode;
};

type MapActionContext = {
  readonly canDelete: boolean;
  readonly isFolder: boolean;
  readonly mapId: MapId;
  readonly mapName: string;
};

export type MapListVariant = "panel" | "basic" | "switcher";
/** `externalFilter`: 이름 검색칸을 목록 밖(왼쪽 열 맨 위 「맵·이벤트 찾기」)이 가진다 — 목록은 패싯 줄만 그린다. */
export type MapListOptions = { readonly variant?: MapListVariant; readonly externalFilter?: boolean };

const COLLAPSED_STORAGE_KEY = "oprn:map-tree-collapsed";
const collapsedMapIds = loadCollapsedMapIds();
let currentMapListContainer: HTMLElement | null = null;
let currentMapListVariant: MapListVariant = "panel";
let currentExternalFilter = false;
let mapFilterQuery = "";
type MapFilterFacet = "all" | "empty" | "nolink" | "encounter";
let mapFilterFacet: MapFilterFacet = "all";
/** 맵이 이 개수 이상이면 필터를 처음부터 펼친다. 행 31px × 8 = 248px 로 기본
 *  트리 높이(300px)를 채우기 시작하는 지점이다. */
const FILTER_AUTO_EXPAND_MAPS = 8;
let filterExpandedByUser = false;
let lastExpandedMapId: MapId | null = null;
let draggingMapId: MapId | null = null;
let draggingMapIds: MapId[] = [];
let renamingMapId: MapId | null = null;
const selectedMapIds = new Set<MapId>();
let threadPopoverWatch = false;

function syncThreadCountButtons(): void {
  const container = currentMapListContainer;
  if (!container?.isConnected) return;
  const prefix = "map-thread-count-";
  for (const button of container.querySelectorAll<HTMLButtonElement>(`button[data-testid^="${prefix}"]`)) {
    const mapId = button.dataset.testid!.slice(prefix.length);
    const open = isThreadPopoverOpenFor({ kind: "map", mapId, label: "" });
    button.classList.toggle("is-open", open);
    button.setAttribute("aria-expanded", String(open));
  }
}

function ensureThreadPopoverWatch(): void {
  if (threadPopoverWatch) return;
  threadPopoverWatch = true;
  subscribeThreadPopoverChange(syncThreadCountButtons);
}
let lastClickedMapId: MapId | null = null;
const EMPTY_THREAD_SNAPSHOT: ThreadListSnapshot = { gameWide: [], byMap: new Map(), echoes: new Map() };

function mapThreadBadgeElements(
  rows: readonly ThreadRow[] | undefined,
  mapId: MapId,
  mapFreshness?: ThreadFreshness,
  aiBadges?: readonly MapAiBadge[],
): HTMLElement[] {
  const hasActiveAi = aiBadges?.some((badge) => badge.kind === "working" || badge.kind === "waiting") ?? false;
  if (hasActiveAi) {
    // 맵 이름 왼쪽 숫자 아이콘이 실행/대기 LLM 개수를 이미 보여 준다 — 오른쪽에는 확인 필요만 남긴다.
    if (!rows?.some((row) => row.state === "needs-answer")) return [];
    return [
      el("span", {
        class: "ai-thread-map-badge is-needs-answer",
        text: THREAD_STATE_BADGE_TEXT["needs-answer"],
        dataset: { testid: `ai-thread-map-badge-${mapId}`, state: "needs-answer" },
      }),
    ];
  }
  const top = highestMapThreadBadge(rows, mapFreshness);
  if (!top) return [];
  return [
    el("span", {
      class: `ai-thread-map-badge is-${top}`,
      text: THREAD_STATE_BADGE_TEXT[top],
      dataset: { testid: `ai-thread-map-badge-${mapId}`, state: top },
    }),
  ];
}
// Navigation notifies editor-state subscribers synchronously. Track the actual
// container render so subscribed panes and standalone switchers both refresh once.
const mapListRenderVersions = new WeakMap<HTMLElement, number>();
const mapListLastScrolledActiveId = new WeakMap<HTMLElement, string>();
const mapListScrollTop = new WeakMap<HTMLElement, number>();
const mapListRevealFrames = new WeakMap<HTMLElement, number>();

const mapRowTransferSignatures = new WeakMap<HTMLElement, string>();

/**
 * 이미 그려진 맵 트리에서 현재 활성 맵(currentMapId)만 바뀐 경우 36+개 행과 썸네일 캔버스를
 * 통째로 허물고 다시 짓지 않고 활성 클래스·aria-selected·tabindex 만 제자리에서 옮긴다.
 */
export function syncMountedMapListActiveSelection(container: HTMLElement | null = currentMapListContainer): boolean {
  if (!container || !container.isConnected) return false;
  if (renamingMapId !== null || currentMapListVariant !== "panel") return false;
  const tree = container.querySelector<HTMLElement>('[data-testid="map-tree-list"]');
  if (!tree) return false;
  const project = store.getCurrent();
  const activeId = editorState.get().currentMapId ?? project.startMapId;
  const targetTestId = `map-tree-node-${activeId}`;
  const rows = tree.querySelectorAll<HTMLElement>(".map-item");
  let nextRow: HTMLElement | null = null;
  for (const row of rows) {
    if (row.dataset.testid === targetTestId) {
      nextRow = row;
      break;
    }
  }
  if (!nextRow) return false;
  // 접힌 부모 맵을 클릭해 펼쳐야 하는 경우는 자식 행을 그려야 하므로 전체 렌더로 넘긴다.
  // 리프 행의 숨은 토글·닫힌 대화 팝오버 버튼이 아닌 행 자체의 aria-expanded 만 본다.
  if (nextRow.getAttribute("aria-expanded") === "false" && !collapsedMapIds.has(activeId)) return false;
  for (const row of rows) {
    const id = row.dataset.testid?.replace("map-tree-node-", "") ?? "";
    const isActive = id === activeId;
    const isMulti = selectedMapIds.has(id);
    row.classList.toggle("active", isActive);
    row.classList.toggle("is-multi-selected", isMulti);
    row.setAttribute("aria-selected", String(isActive || isMulti));
    row.setAttribute("tabindex", isActive ? "0" : "-1");
  }
  mapListRenderVersions.set(container, (mapListRenderVersions.get(container) ?? 0) + 1);
  if (mapListLastScrolledActiveId.get(container) !== activeId) {
    mapListLastScrolledActiveId.set(container, activeId);
    scrollWithinScroller(nextRow, tree, "nearest");
  }
  return true;
}

/**
 * 단일 맵의 이벤트 추가/삭제(상호작용 프롭 배치·Undo 등) 시 36+개 행과 썸네일을 통째로 다시
 * 그리지 않고 대상 맵 행의 메타 줄(크기·이벤트 수·문 수)만 제자리에서 갱신한다.
 */
export function syncMountedMapRowMeta(mapId: MapId, container: HTMLElement | null = currentMapListContainer): boolean {
  if (!container || !container.isConnected) return false;
  if (renamingMapId !== null || currentMapListVariant !== "panel" || mapFilterFacet !== "all") return false;
  const tree = container.querySelector<HTMLElement>('[data-testid="map-tree-list"]');
  if (!tree) return false;
  const project = store.getCurrent();
  const map = project.maps[mapId];
  if (!map) return false;
  const targetTestId = `map-tree-node-${mapId}`;
  let row: HTMLElement | null = null;
  for (const item of tree.querySelectorAll<HTMLElement>(".map-item")) {
    if (item.dataset.testid === targetTestId) {
      row = item;
      break;
    }
  }
  if (!row) return false;
  const nextTransferSig = mapOutgoingTransferSignature(mapId, map.events);
  const prevTransferSig = mapRowTransferSignatures.get(row);
  // 이동(transfer) 대상이 바뀌었으면 대상 맵의 들어오는 문 수·미연결 경고도 바뀌므로 전체 재렌더로 넘긴다.
  if (prevTransferSig === undefined || prevTransferSig !== nextTransferSig) return false;
  const meta = row.querySelector<HTMLElement>(".map-tree-meta");
  if (!meta) return false;
  const links = collectMapLinkStats(project, mapId);
  const isUnlinked = links.playLinkCount === 0;
  const metaBits = [
    `${map.width}×${map.height}`,
    `이벤트 ${map.events.length}개`,
  ];
  if ((map.encounterRate ?? 0) > 0 || (map.troopIds?.length ?? 0) > 0) metaBits.push("인카운터");
  metaBits.push(`문 ${links.outgoingTransfers}개`);
  meta.replaceWith(el("span", {
    class: "map-tree-meta" + (isUnlinked ? " is-unlinked" : ""),
    children: metaBits.flatMap((bit, index) => (index === 0 ? [bit] : [" · ", bit])),
    attrs: {
      title: isUnlinked
        ? "이 맵으로 들어오거나 나가는 이동이 없습니다. 트리 계층만으로는 문이 생기지 않습니다."
        : `나가는 이동 ${links.outgoingTransfers} · 들어오는 이동 ${links.incomingTransfers} · 연결 ${links.connections}`,
    },
  }));
  return true;
}

/** 방향 C: 「맵」 머리의 검색 단추가 왼쪽 열 검색칸을 여닫는다(aiSidebarWorkspace 가 듣는다). */
export const LEFT_MAP_SEARCH_TOGGLE_EVENT = "oprn:left-map-search-toggle";

/** 트리 맨 위에 끼울 줄(왼쪽 열 「게임 전체」, 방향 C). 목록이 어디서 다시 그려지든 같은 노드를 옮겨 단다. */
const mapListLeads = new WeakMap<HTMLElement, HTMLElement>();
export function setMapListLead(container: HTMLElement, node: HTMLElement | null): void {
  if (node) mapListLeads.set(container, node);
  else mapListLeads.delete(container);
  const tree = container.querySelector<HTMLElement>('[data-testid="map-tree-list"]');
  if (node && tree) tree.prepend(node);
}

export function renderMapList(container: HTMLElement, options?: MapListOptions): void {
  currentMapListContainer = container;
  currentMapListVariant = options?.variant ?? "panel";
  currentExternalFilter = currentMapListVariant === "panel" && options?.externalFilter === true;
  clearChildren(container);
  const project = store.getCurrent();
  const state = editorState.get();
  const activeId = state.currentMapId ?? project.startMapId;
  if (activeId !== lastExpandedMapId) {
    expandPathToMap(project.mapTree, activeId);
    lastExpandedMapId = activeId;
  }
  const isBasic = currentMapListVariant !== "panel";
  if (!isBasic) ensureThreadPopoverWatch();
  const threads = isBasic ? EMPTY_THREAD_SNAPSHOT : aiThreadList().snapshot();
  if (mapFilterQuery.trim()) expandMatchingAncestors(project.mapTree, mapFilterQuery, threads);

  const mapCount = Object.keys(project.maps).length;
  const visibleIds = visibleMapIds(project.mapTree, mapFilterQuery, mapFilterFacet, threads);
  const section = el("div", {
    class: "panel-section map-tree-panel" + (isBasic ? " is-basic-flyout" : ""),
    dataset: { testid: "map-tree", mapListVariant: currentMapListVariant },
  });

  // 도크 섹션 접힘은 편집기 셸(editor.ts)이 높이를 줄이고, 여기서는 그 상태를 헤더에 그린다 —
  // 제목 자체가 토글이다(갈매기 + 「맵」 + 개수). 초보 플라이아웃은 접을 도크가 없으므로 해당 없음.
  const sectionCollapsed = !isBasic && isMapPanelCollapsed();
  if (sectionCollapsed) section.classList.add("is-section-collapsed");
  const header = isBasic
    ? makeBasicHeader(mapCount)
    : (() => {
      const node = el("div", { class: "map-tree-header" });
      const titleParts = (): HTMLElement[] => [
        el("span", {
          class: `rm-tool-icon oprn-icon-tree-${sectionCollapsed ? "closed" : "open"}`,
          attrs: { "aria-hidden": "true" },
        }),
        el("span", { class: "map-tree-title", text: "맵" }),
        el("span", { class: "map-tree-count", text: String(mapCount) }),
      ];
      // 맵이 하나뿐이면 접을 목록이 없다 — 제목은 글자로만 둔다(버튼 줄이기 2회차). 접힌 채 저장된 패널은 펼 단추가 남는다.
      const staticTitle = !sectionCollapsed && mapCount <= 1;
      node.append(el("h3", {
        children: [
          staticTitle
            ? el("span", { class: "map-tree-section-toggle is-static", children: titleParts() })
            : el("button", {
              class: "map-tree-section-toggle",
              attrs: {
                type: "button",
                "aria-expanded": String(!sectionCollapsed),
                title: sectionCollapsed ? "맵 패널 펼치기" : "맵 패널 접기",
              },
              dataset: { testid: "map-tree-section-toggle" },
              children: titleParts(),
              on: {
                click: (event) => {
                  event.stopPropagation();
                  toggleMapPanelCollapsed();
                  rerenderMapList();
                },
              },
            }),
        ],
      }));
      const actions = makeMapTreeHeaderActions(project.mapTree, mapCount, threads);
      if (currentExternalFilter) {
        // 방향 C(시안 mock-C): 머리 오른쪽은 [검색 · +] 둘만 늘 보인다. 분류·시작 맵·전체 접기는 머리에 마우스를 올리면 보인다.
        actions.prepend(treeAction({
          action: () => window.dispatchEvent(new Event(LEFT_MAP_SEARCH_TOGGLE_EVENT)),
          icon: "map-search",
          label: "맵·이벤트 찾기",
          testId: "map-tree-search",
        }));
        actions.classList.add("is-quiet");
      }
      node.append(actions);
      return node;
    })();

  const tree = el("div", {
    class: isBasic ? "map-tree-list map-tree-list-basic" : "map-tree-list",
    attrs: {
      role: "tree",
      "aria-label": "맵 목록",
      "aria-multiselectable": "true",
      // 예전엔 이 조작법이 헤더에서 두 줄을 상시 점유했다(340px 폭에서 줄바꿈). 목록은
      // 이름을 읽는 칸이므로 제스처 설명은 도구설명으로 내린다.
      title: "클릭 선택 · Ctrl/Shift 다중 선택 · 가운데클릭 시연 실행 · 핸들 끌어 이동",
    },
    dataset: { testid: "map-tree-list" },
    on: {
      pointerdown: (event) => beginTreeBoxSelect(event, tree),
    },
  });
  const scopeKey = isBasic ? null : (threads.scope ?? conversationScopeKey(store.getProjectIdentity(), project));
  renderNode({
    context: {
      activeId,
      aiBadges: watchMapAiBadges(),
      canDeleteMap: mapCount > 1,
      mapFreshness: (mapId) => (scopeKey ? mapFreshnessFor(scopeKey, mapId) : undefined),
      startMapId: project.startMapId,
      threads,
      viewedThreadId: viewedAiThreadState().id,
      visibleIds,
    },
    depth: 0,
    host: tree,
    node: project.mapTree,
  });
  if (visibleIds.size === 0 && hasActiveMapFilter()) {
    tree.append(el("div", {
      class: "map-tree-filter-empty",
      dataset: { testid: "map-tree-filter-empty" },
      children: [
        el("span", { text: "조건에 맞는 맵이 없습니다." }),
        el("button", {
          class: "btn btn-mini",
          text: "필터 지우기",
          attrs: { type: "button" },
          dataset: { testid: "map-tree-filter-clear" },
          on: {
            // 입력칸 포커스를 뺏지 않는다 — 포커스가 바뀌며 목록이 다시 그려지면 눌림 중에 단추가 사라져 click 이 오지 않는다.
            mousedown: (event) => event.preventDefault(),
            click: () => {
              mapFilterQuery = "";
              mapFilterFacet = "all";
              notifyThreadSearchChange();
              rerenderMapList();
            },
          },
        }),
      ],
    }));
  }

  if (isBasic) {
    // 2단 탐색기: 왼쪽은 이름 위주 목록, 오른쪽은 고른 맵의 상세. 행에 정보를 더 밀어넣는
    // 대신 칸을 하나 늘린 이유는 map-panel.modern.css §초보 플라이아웃에 적혀 있다 —
    // 340px 1단에서는 1fr 트랙이 93.59px 이라 메타를 늘리면 그대로 말줄임된다.
    section.append(el("div", {
      class: "map-tree-explorer",
      dataset: { testid: "map-tree-explorer" },
      children: [
        el("div", { class: "map-tree-explorer-list", children: [header, makeFilterField(mapCount), tree] }),
        el("div", {
          class: "map-tree-explorer-detail",
          children: [renderMapInspector(inspectorViewFor(project, activeId))],
        }),
      ],
    }));
  } else {
    section.append(header);
    section.append(makeFilterField(mapCount));
    const lead = mapListLeads.get(container);
    if (lead) tree.prepend(lead);
    section.append(tree);
  }
  container.append(section);
  tree.addEventListener("scroll", () => {
    mapListScrollTop.set(container, tree.scrollTop);
  }, { passive: true });
  const savedScrollTop = mapListScrollTop.get(container) ?? 0;
  if (savedScrollTop > 0) tree.scrollTop = savedScrollTop;
  renderedMapFilterQuery = mapFilterQuery;
  mapListRenderVersions.set(container, (mapListRenderVersions.get(container) ?? 0) + 1);
  // Only measure scrollHeight / scroll active row into view when the active map actually changed;
  // tile/checkpoint refreshes of the same map preserve scrollTop without a forced layout pass.
  const prevRevealFrame = mapListRevealFrames.get(container);
  if (prevRevealFrame !== undefined && typeof globalThis.cancelAnimationFrame === "function") {
    globalThis.cancelAnimationFrame(prevRevealFrame);
    mapListRevealFrames.delete(container);
  }
  if (mapListLastScrolledActiveId.get(container) !== activeId) {
    if (typeof globalThis.requestAnimationFrame === "function") {
      const frameId = globalThis.requestAnimationFrame(() => {
        mapListRevealFrames.delete(container);
        if (!tree.isConnected) return;
        const row = tree.querySelector<HTMLElement>(`[data-testid="map-tree-node-${activeId}"]`);
        if (!row) return;
        if (tree.clientHeight === 0) return;
        mapListLastScrolledActiveId.set(container, activeId);
        if (tree.scrollHeight <= tree.clientHeight) return;
        scrollWithinScroller(row, tree, "nearest");
        mapListScrollTop.set(container, tree.scrollTop);
      });
      mapListRevealFrames.set(container, frameId);
    }
  }
}

function makeBasicHeader(mapCount: number): HTMLElement {
  const header = el("div", { class: "map-tree-header map-tree-header-basic" });
  header.append(
    el("div", {
      class: "map-tree-basic-meta",
      children: [
        el("span", { class: "map-tree-basic-count", text: `${mapCount}개 맵` }),
        el("span", { class: "map-tree-basic-hint", text: "선택한 맵의 상세 정보" }),
      ],
    }),
  );
  if (canToggleMapFilter(mapCount)) {
    header.append(el("button", {
      class: "map-tree-action",
      attrs: { type: "button", title: "맵 필터", "aria-label": "맵 필터", "aria-expanded": String(isFilterExpanded(mapCount)) },
      dataset: { testid: "map-tree-filter-toggle" },
      children: [el("span", { class: "rm-tool-icon oprn-icon-map-search", attrs: { "aria-hidden": "true" } })],
      on: {
        click: () => toggleMapFilterExpansion(),
      },
    }));
  }
  header.append(
    el("button", {
      class: "map-tree-basic-add",
      text: "+ 새 맵",
      attrs: { type: "button", title: "맵 추가" },
      dataset: { testid: "map-add" },
      on: {
        click: () => openMapCreateDialog({ preset: "blank" }),
      },
    }),
  );
  return header;
}

/**
 * 상세 칸이 무엇을 보여줄지 고른다.
 *
 * 분류 폴더 행을 누르면 `selectEditorMap` 을 타지 않아(applyTreeSelection) 활성 맵이 그대로
 * 남는다 — 그때 옆 칸이 다른 맵 상세를 계속 띄우면 "누른 걸 보여준다"는 약속이 깨진다.
 * 마지막으로 누른 행이 폴더면 폴더라고 말한다.
 */
function inspectorViewFor(project: Project, activeId: MapId): MapInspectorView {
  if (lastClickedMapId && !project.maps[lastClickedMapId]) {
    const node = findTreeNode(project.mapTree, lastClickedMapId);
    if (node && isMapTreeFolder(node)) {
      const label = mapTreeNodeLabel(node, project.maps);
      return {
        kind: "empty",
        text: `'${label}' 은 정리용 분류입니다. 하위 ${node.children.length}개 — 플레이되는 맵이 아니라서 크기·이벤트·연결이 없습니다.`,
      };
    }
  }
  const inspection = collectMapInspection(project, activeId);
  if (!inspection) return { kind: "empty", text: "맵을 고르면 여기에 상세가 나옵니다." };
  return { actions: inspectorActions(project, inspection), inspection, kind: "map" };
}

function inspectorActions(project: Project, inspection: MapInspection): readonly MapInspectorAction[] {
  const mapId = inspection.mapId;
  const canDelete = Object.keys(project.maps).length > 1;
  return [
    { id: "properties", label: "맵 설정", run: () => openMapProperties(mapId, inspection.name) },
    { id: "test-play", label: "시연 실행", run: () => void playMapFromTree(mapId) },
    { id: "add-child", label: "하위 맵 추가", run: () => openMapCreateUnder(mapId) },
    { id: "duplicate", label: "복제", run: () => duplicateAndSelect(mapId) },
    {
      disabled: inspection.isStart,
      disabledReason: "이미 시작 맵입니다",
      id: "set-start",
      label: "시작 맵으로",
      run: () => {
        setStartMap(mapId);
        toast(`'${inspection.name}'을 시작 맵으로 지정했습니다`, "ok");
      },
    },
    // 2026-10-14~18 칸 번호가 밀린 판에서 그린 jp_city 맵 — 판마다 미리보기를 보고 사람이 고른다(editor/jpCityPinRepairDialog.ts).
    ...(isJpCityMap(mapId) ? [{ id: "jp-pin-repair", label: "jp_city 칸 번호 복구", run: () => void openJpCityPinRepairDialog(mapId) }] : []),
    {
      disabled: !canDelete,
      disabledReason: "맵이 하나뿐이라 지울 수 없습니다",
      id: "delete",
      label: "삭제",
      run: () => deleteAndSelectNext(mapId),
    },
  ];
}

function hasActiveMapFilter(): boolean {
  return mapFilterQuery.trim().length > 0 || mapFilterFacet !== "all";
}

/** 활성 질의/패싯이 있으면 개수와 무관하게 편다 — 숨겨진 필터 때문에 "맵이 사라졌다"고
 *  오인하지 않도록 한다. `makeFilterField`와 헤더 토글의 `aria-expanded`가 같은 판단을
 *  공유해야 두 곳이 어긋나지 않는다. */
function isFilterExpanded(mapCount: number): boolean {
  return currentMapListVariant === "switcher" || hasActiveMapFilter() || filterExpandedByUser || mapCount >= FILTER_AUTO_EXPAND_MAPS;
}

/** 토글을 눌러도 상태가 안 바뀌는 경우엔 아예 그리지 않는다 — 질의/패싯이 활성이거나
 *  맵이 많아 이미 강제로 펼쳐져 있으면 `filterExpandedByUser` 를 뒤집어도 `isFilterExpanded`
 *  결과가 그대로라, 눌러도 아무 일 없는 죽은 버튼이 된다(행 접기 화살표가 disabled 표시 없이
 *  죽어 있던 것과 같은 결함 형태 — 이번엔 아예 렌더하지 않는 쪽으로 막는다). */
function canToggleMapFilter(mapCount: number): boolean {
  if (currentExternalFilter) return false;
  return currentMapListVariant !== "switcher" && !hasActiveMapFilter() && mapCount < FILTER_AUTO_EXPAND_MAPS;
}

/** 전문가 헤더 토글과 초보 플라이아웃 토글이 공유하는 동작. 마크업(치장된
 *  `treeAction` vs 맨 `el("button")`)은 서로 다르지만 상태 전이는 하나뿐이라 —
 *  두 곳에서 따로 구현하면(과거처럼) 한쪽만 펼친 뒤 입력에 포커스를 주는
 *  드리프트가 생긴다. 접는 클릭에서는 필터 입력이 곧바로 hidden 이 되어
 *  `.focus()` 가 조용히 no-op 이 되므로 펼침/접힘을 분기할 필요가 없다. */
function toggleMapFilterExpansion(): void {
  filterExpandedByUser = !filterExpandedByUser;
  rerenderMapList();
  currentMapListContainer
    ?.querySelector<HTMLInputElement>('[data-testid="map-tree-filter"]')
    ?.focus();
}

/** 한글·일본어 IME 조합 중 input. 요소를 갈아끼우면 조합 중인 음절이 끊긴다. */
/** 마지막으로 목록에 반영된 필터. 조합 중 값은 mapFilterQuery 에만 있고 여기엔 아직 없다. */
let renderedMapFilterQuery = "";

/** 한글·일본어 IME 조합 중 input. 요소를 갈아끼우면 조합이 끊긴다. */function isImeComposingInput(event: Event): boolean {
  return "isComposing" in event && (event as InputEvent).isComposing === true;
}

/**
 * 필터 문자열을 반영해 목록을 다시 그린 뒤, 방금 치던 자리에 커서를 되돌린다.
 * 다시 그리기 전에는 항상 끝으로 보내서, 단어 가운데를 고치면 다음 글자가 맨 뒤에 붙었다.
 * 조합이 끝난 직후 같은 값의 input 이 한 번 더 오면, 이미 떨어진 칸의 커서로 되돌리지 않는다.
 */
function commitMapFilterQuery(source: HTMLInputElement): void {
  const value = source.value;
  // 같은 문자열이면 트리는 이미 맞다. 조합을 취소하면 중간 글자를 지우고,
  // 조합 종료 뒤에 오는 input 은 떨어진 칸의 커서를 다시 밀지 않는다.
  if (value === renderedMapFilterQuery) {
    mapFilterQuery = value;
    return;
  }
  const caret = source.selectionStart ?? value.length;
  mapFilterQuery = value;
  notifyThreadSearchChange();
  rerenderMapList();
  const input = currentMapListContainer?.querySelector<HTMLInputElement>("[data-testid='map-tree-filter']");
  input?.focus();
  if (!input) return;
  const next = Math.max(0, Math.min(caret, input.value.length));
  input.setSelectionRange(next, next);}

function makeFilterField(mapCount: number): HTMLElement {
  const expanded = isFilterExpanded(mapCount);
  const chips = el("div", { class: "map-tree-filter-facets" });
  for (const [value, label] of [
    ["all", "전체"],
    ["empty", "빈 맵"],
    ["nolink", "문 없음"],
    ["encounter", "인카운터"],
  ] as const) {
    chips.append(el("button", {
      class: "map-tree-facet" + (mapFilterFacet === value ? " is-active" : ""),
      text: label,
      attrs: { type: "button", "aria-pressed": String(mapFilterFacet === value) },
      dataset: { testid: `map-tree-facet-${value}` },
      on: {
        click: () => {
          mapFilterFacet = value;
          rerenderMapList();
        },
      },
    }));
  }
  // CSS 의 :has(.map-tree-facet.is-active) 는 is-active 를 토글하는 모든 곳(레이어 스위처
  // 포함)에서 BODY 까지 스타일 무효화를 일으켜 3.7k 요소 재계산(~50ms)을 만든다.
  // 필터는 렌더마다 새로 지어지므로 정적 클래스로 같은 판정을 한다.

  // 글자마다 목록을 다시 짓는다. 그때 입력칸도 새 노드가 되므로, 커서를 끝으로 밀면
  // 단어 중간에 끼워 넣은 글자 다음이 아니라 맨 끝에서 이어서 치게 된다. 한글·일본어 IME 는
  // 그 교체만으로 조합 중인 음절이 끊기므로, 조합이 끝나기 전에는 목록을 건드리지 않는다.
  if (currentExternalFilter) {
    const facets = el("div", { class: "map-tree-filter is-facets-only" + (mapFilterFacet !== "all" ? " has-active-facet" : ""), children: [chips] });
    if (!hasActiveMapFilter()) facets.setAttribute("hidden", "");
    return facets;
  }
  let composing = false;
  const wrap = el("div", {
    class: "map-tree-filter" + (mapFilterFacet !== "all" ? " has-active-facet" : ""),
    children: [
      el("input", {
        class: "map-tree-filter-input",
        attrs: {
          type: "search",
          placeholder: "이름 또는 id",
          "aria-label": "맵 이름 필터",
        },
        value: mapFilterQuery,
        dataset: { testid: "map-tree-filter" },
        on: {
          compositionstart: () => {
            composing = true;
          },
          input: (event) => {
            const source = event.target as HTMLInputElement;
            if (composing || isImeComposingInput(event)) {
              mapFilterQuery = source.value;
              return;
            }
            commitMapFilterQuery(source);
          },
          compositionend: (event) => {
            composing = false;
            commitMapFilterQuery(event.target as HTMLInputElement);
          },
        },
      }),
      chips,
    ],
  });
  if (!expanded) wrap.setAttribute("hidden", "");
  return wrap;
}

function renderNode(spec: RenderNodeSpec): void {
  const { context, depth, host, node } = spec;
  if (!context.visibleIds.has(node.mapId)) return;
  const project = store.getCurrent();
  const map = project.maps[node.mapId];
  const isFolder = isMapTreeFolder(node);
  const isStart = context.startMapId === node.mapId;
  const query = mapFilterQuery.trim();
  const allMapThreads = isFolder ? [] : (context.threads.byMap.get(node.mapId) ?? []);
  const allMapEchoes = isFolder ? [] : (context.threads.echoes.get(node.mapId) ?? []);
  const mapThreads = query ? allMapThreads.filter((row) => threadTitleMatches(row.title, query)) : allMapThreads;
  const mapEchoes = query ? allMapEchoes.filter((row) => threadTitleMatches(row.title, query)) : allMapEchoes;
  const totalThreadCount = allMapThreads.length + allMapEchoes.length;
  const hasSearchThreadMatches = Boolean(query) && (mapThreads.length > 0 || mapEchoes.length > 0);
  // 방향 B(2026-11-30): 평소에는 맵 트리를 순수하게 유지한다(스레드는 숫자 배지 팝오버에서 선택).
  // 전역 검색어(query)가 있을 때만 일치한 스레드를 해당 맵 아래에 바로 드러낸다.
  const hasChildren = node.children.length > 0 || hasSearchThreadMatches;
  const isCollapsed = node.children.length === 0
    ? !hasSearchThreadMatches
    : collapsedMapIds.has(node.mapId) && !query && mapFilterFacet === "all";
  const icon = isFolder || depth === 0 || hasChildren ? "folder" : "map-node";
  const actionContext: MapActionContext = {
    canDelete: isFolder || context.canDeleteMap,
    isFolder,
    mapId: node.mapId,
    mapName: mapTreeNodeLabel(node, project.maps),
  };
  const isBasicRow = currentMapListVariant !== "panel";
  const isActive = node.mapId === context.activeId;
  const isMulti = selectedMapIds.has(node.mapId);
  const item = el("div", {
    class: [
      "map-item",
      depth === 0 ? "map-root" : "map-node",
      isActive ? "active" : "",
      isMulti ? "is-multi-selected" : "",
      isFolder ? "is-folder" : "",
      hasChildren ? "has-children" : "",
    ].filter(Boolean).join(" "),
    attrs: {
      "aria-level": String(depth + 1),
      "aria-selected": String(isActive || isMulti),
      draggable: "false",
      role: "treeitem",
      style: `--map-depth:${depth};`,
      tabindex: isActive ? "0" : "-1",
    },
    dataset: { testid: `map-tree-node-${node.mapId}` },
    on: {
      pointerup: (event) => {
        if (!(event instanceof PointerEvent) || event.button !== 1) return;
        if (event.target instanceof Element && event.target.closest("button, input, select, .map-tree-drag-handle")) return;
        event.preventDefault();
        if (!isFolder) void playMapFromTree(node.mapId);
      },
      click: (event) => {
        const target = event.target as { closest?: (selector: string) => unknown } | null;
        if (target && typeof target.closest === "function" && target.closest("button, input, select, .map-tree-drag-handle")) return;
        applyTreeSelection(node.mapId, event, isFolder);
      },
      auxclick: (event) => {
        if (!(event instanceof MouseEvent) || event.button !== 1) return;
        event.preventDefault();
        if (!isFolder) void playMapFromTree(node.mapId);
      },
      dblclick: (event) => {
        if (event.target instanceof Element && event.target.closest("button, input, .map-tree-drag-handle")) return;
        event.preventDefault();
        if (isFolder) beginRename(node.mapId);
        else openMapProperties(node.mapId, actionContext.mapName);
      },
      contextmenu: (event) => {
        event.preventDefault();
        if (!(event instanceof MouseEvent)) return;
        openMapActions(actionContext, { x: event.clientX, y: event.clientY });
      },
      keydown: (event) => handleRowKeydown(event, actionContext, item, hasChildren, isCollapsed),
      dragover: (event) => {
        const dragEvent = event as DragEvent;
        const sourceIds = draggingMapIds.length > 0 ? draggingMapIds : draggingMapId ? [draggingMapId] : [];
        if (sourceIds.length === 0) return;
        const relation = dropRelationFor(dragEvent, item, depth === 0);
        if (!sourceIds.every((sourceId) => canDropRelation(project.mapTree, sourceId, node.mapId, relation))) return;
        event.preventDefault();
        markDropTarget(item, relation);
      },
      dragleave: () => item.classList.remove("drop-target", "drop-before", "drop-after", "drop-child"),
      drop: (event) => {
        const dragEvent = event as DragEvent;
        const sourceIds = draggingMapIds.length > 0 ? draggingMapIds : draggingMapId ? [draggingMapId] : [];
        clearDropTargets();
        if (sourceIds.length === 0) return;
        const relation = dropRelationFor(dragEvent, item, depth === 0);
        if (!sourceIds.every((sourceId) => canDropRelation(project.mapTree, sourceId, node.mapId, relation))) return;
        event.preventDefault();
        applyDrop(project.mapTree, sourceIds, node.mapId, relation);
        collapsedMapIds.delete(node.mapId);
        persistCollapsed();
      },
    },
  });
  if (hasChildren) item.setAttribute("aria-expanded", String(!isCollapsed));
  if (isBasicRow) item.classList.add("map-item-basic");

  item.append(treeToggle(node.mapId, hasChildren, isCollapsed));
  item.append(dragHandle(node.mapId, item, depth > 0));
  // 분류 폴더는 그릴 맵이 없으니 글리프를 쓴다. 맵은 자기 그림을 보여준다 —
  // 하위 맵을 가진 맵도 폴더 글리프가 아니라 자기 썸네일이다.
  item.append(isFolder
    ? el("span", {
      class: `map-tree-icon rm-tool-icon oprn-icon-${icon}`,
      attrs: { "aria-hidden": "true" },
    })
    : createMapThumbnail(node.mapId));

  if (renamingMapId === node.mapId) {
    item.append(renameField(node.mapId, map?.name || ""));
  } else {
    const links = map ? collectMapLinkStats(project, node.mapId) : null;
    const isUnlinked = !isFolder && links !== null && links.playLinkCount === 0;
    const metaBits = isFolder
      ? [`분류`, `하위 ${node.children.length}`]
      : [
        map ? `${map.width}×${map.height}` : "",
        `이벤트 ${map?.events.length ?? 0}개`,
      ].filter(Boolean);
    if (!isFolder && ((map?.encounterRate ?? 0) > 0 || (map?.troopIds?.length ?? 0) > 0)) metaBits.push("인카운터");
    // 초보 2단 탐색기에서는 `문N` 을 뺀다 — 나가는/들어오는/연결로 쪼갠 값이 상세 칸에
    // 있고, 목록 칸의 1fr 트랙은 이름을 읽는 데 써야 한다. 다만 0 일 때는 그 자리에
    // '고립'을 남긴다: 이게 유일하게 행에서 손을 써야 하는 신호다.
    if (isBasicRow && isUnlinked) metaBits.push("고립");
    if (!isFolder && !isBasicRow) metaBits.push(`문 ${links?.outgoingTransfers ?? 0}개`);
    // 시작 배지는 이름 줄 끝에 둔다. 행 그리드의 열로 두면 메타 줄까지 그 폭을 잃어
    // 「문 N개」가 말줄임됐다(UI 감사 05-maps-03) — 메타 줄은 배지 아래까지 쓴다.
    const name = el("span", {
      class: "map-tree-name",
      text: actionContext.mapName,
      attrs: { title: actionContext.mapName, translate: "no" },
    });
    attachDelayedTooltip(name, { label: actionContext.mapName });
    const popoverScope = { kind: "map", mapId: node.mapId, label: actionContext.mapName } as const;
    const popoverOpen = isThreadPopoverOpenFor(popoverScope);
    const hasWorkingBadge = (context.aiBadges.get(node.mapId)?.some((badge) => badge.kind === "working") ?? false)
      || allMapThreads.some((row) => row.state === "working");
    const hasNeedsAnswerBadge = allMapThreads.some((row) => row.state === "needs-answer");
    let countButton: HTMLButtonElement | null = null;
    if (totalThreadCount > 0) {
      countButton = el("button", {
        class: [
          "map-tree-thread-count",
          popoverOpen ? "is-open" : "",
          hasWorkingBadge ? "has-working" : "",
          hasNeedsAnswerBadge ? "has-needs-answer" : "",
        ].filter(Boolean).join(" "),
        text: String(totalThreadCount),
        attrs: {
          type: "button",
          title: `${actionContext.mapName} 대화 ${totalThreadCount}개 보기`,
          "aria-label": `${actionContext.mapName} 대화 ${totalThreadCount}개 보기`,
          "aria-haspopup": "dialog",
          "aria-expanded": String(popoverOpen),
          "aria-controls": "ai-thread-popover",
        },
        dataset: { testid: `map-thread-count-${node.mapId}` },
        on: {
          click: (event) => {
            event.stopPropagation();
            if (!countButton) return;
            toggleThreadPopover({ ...popoverScope, anchor: countButton });
          },
        },
      }) as HTMLButtonElement;
      if (popoverOpen) rebindThreadPopoverAnchor(popoverScope, countButton);
    }
    const nameLine = el("div", {
      class: "map-tree-name-line",
      children: [
        ...mapAiBadgeElements(context.aiBadges.get(node.mapId), node.mapId),
        name,
        ...(isStart
          ? [el("span", {
            class: isBasicRow ? "start-mark is-start" : "start-mark",
            text: "시작",
            attrs: { title: "시작 맵" },
          })]
          : []),
        ...mapThreadBadgeElements(
          allMapThreads,
          node.mapId,
          context.mapFreshness(node.mapId),
          context.aiBadges.get(node.mapId),
        ),
        ...(countButton ? [countButton] : []),
      ],
    });
    if (map) mapRowTransferSignatures.set(item, mapOutgoingTransferSignature(node.mapId, map.events));
    // 한 텍스트 노드로 붙이면 `{0}×{1} · 이벤트 {2}` 가 뒤의 「N개 · 문 M개」까지
    // 삼켜 영어가 "Events 1" 이 된다. 조각마다 텍스트 노드를 나눈다.
    item.append(el("div", {
      class: "map-tree-copy",
      children: [
        nameLine,
        el("span", {
          class: "map-tree-meta" + (isUnlinked ? " is-unlinked" : ""),
          children: metaBits.flatMap((bit, index) => index === 0 ? [bit] : [" · ", bit]),
          attrs: {
            title: isFolder
              ? "플레이 맵이 아닙니다. 정리용 폴더입니다."
              : links && links.playLinkCount === 0
                ? "이 맵으로 들어오거나 나가는 이동이 없습니다. 트리 계층만으로는 문이 생기지 않습니다."
                : `나가는 이동 ${links?.outgoingTransfers ?? 0} · 들어오는 이동 ${links?.incomingTransfers ?? 0} · 연결 ${links?.connections ?? 0}`,
          },
        }),
      ],
    }));
  }

  if (isBasicRow) {
    item.append(
      el("button", {
        class: "map-tree-add-child-quick",
        text: "+",
        attrs: { type: "button", title: "하위 맵 추가", "aria-label": `${actionContext.mapName}에 하위 맵 추가` },
        dataset: { testid: `map-quick-add-child-${node.mapId}` },
        on: {
          click: (event) => {
            event.stopPropagation();
            openMapCreateUnder(node.mapId);
          },
        },
      }),
    );
  }

  item.append(
    el("button", {
      class: isBasicRow ? "map-tree-more" : "map-tree-action map-context-trigger",
      text: isBasicRow ? "⋯" : undefined,
      attrs: {
        type: "button",
        title: "맵 메뉴",
        "aria-haspopup": "menu",
        "aria-label": `${actionContext.mapName} 메뉴`,
      },
      dataset: { testid: isBasicRow ? `map-more-${node.mapId}` : `map-context-trigger-${node.mapId}` },
      children: isBasicRow ? undefined : [el("span", { class: "rm-tool-icon oprn-icon-map-menu", attrs: { "aria-hidden": "true" } })],
      on: {
        click: (event) => {
          event.stopPropagation();
          if (!(event instanceof MouseEvent)) return;
          openMapActions(actionContext, { x: event.clientX, y: event.clientY });
        },
      },
    }),
  );

  host.append(item);

  if (!isCollapsed) {
    const group = el("div", { attrs: { role: "group" } });
    // 방향 B: 전역 검색어가 있을 때만 일치한 스레드를 해당 맵 아래에 바로 보여 준다.
    if (hasSearchThreadMatches) {
      const threadGroup = el("div", {
        class: "ai-thread-group",
        attrs: { role: "group", style: `--map-depth:${depth + 1};` },
        dataset: { testid: `ai-thread-group-${node.mapId}` },
      });
      for (const row of mapThreads) {
        threadGroup.append(renderThreadRow(row, { selected: context.viewedThreadId === row.id }));
      }
      for (const echo of mapEchoes) {
        threadGroup.append(renderThreadRow(echo, { echo: true, selected: context.viewedThreadId === echo.id }));
      }
      group.append(threadGroup);
    }
    for (const child of node.children) {
      renderNode({ context, depth: depth + 1, host: group, node: child });
    }
    if (group.childNodes.length > 0) host.append(group);
  }
}

function handleRowKeydown(
  event: Event,
  actionContext: MapActionContext,
  item: HTMLElement,
  hasChildren: boolean,
  isCollapsed: boolean,
  onToggle?: () => void,
): void {
  if (!(event instanceof KeyboardEvent) || event.target !== event.currentTarget) return;
  const key = event.key;
  if (key === "Enter" && (event.ctrlKey || event.metaKey)) {
    event.preventDefault();
    if (!actionContext.isFolder) void playMapFromTree(actionContext.mapId);
    return;
  }
  if (key === "Enter" || key === " ") {
    event.preventDefault();
    applyTreeSelection(actionContext.mapId, event, actionContext.isFolder);
    return;
  }
  if (key === "F2") {
    event.preventDefault();
    beginRename(actionContext.mapId);
    return;
  }
  if (key === "Delete") {
    event.preventDefault();
    deleteSelectionOrRow(actionContext);
    return;
  }
  if (key === "ContextMenu" || (event.shiftKey && key === "F10")) {
    event.preventDefault();
    openMapActions(actionContext, pointBelow(item));
    return;
  }
  if (key === "ArrowRight") {
    event.preventDefault();
    if (hasChildren && isCollapsed) {
      if (onToggle) onToggle();
      else collapsedMapIds.delete(actionContext.mapId);
      persistCollapsed();
      rerenderMapList();
      focusMapRow(actionContext.mapId);
      return;
    }
    focusRelativeRow(actionContext.mapId, 1);
    return;
  }
  if (key === "ArrowLeft") {
    event.preventDefault();
    if (hasChildren && !isCollapsed) {
      if (onToggle) onToggle();
      else collapsedMapIds.add(actionContext.mapId);
      persistCollapsed();
      rerenderMapList();
      focusMapRow(actionContext.mapId);
      return;
    }
    const parentId = findParentMapId(store.getCurrent().mapTree, actionContext.mapId);
    if (parentId) focusMapRow(parentId);
    return;
  }
  if (key === "ArrowDown") {
    event.preventDefault();
    focusRelativeRow(actionContext.mapId, 1);
    return;
  }
  if (key === "ArrowUp") {
    event.preventDefault();
    focusRelativeRow(actionContext.mapId, -1);
    return;
  }
  if (key === "Home") {
    event.preventDefault();
    visibleRowIds()[0] && focusMapRow(visibleRowIds()[0]!);
    return;
  }
  if (key === "End") {
    event.preventDefault();
    const ids = visibleRowIds();
    const last = ids[ids.length - 1];
    if (last) focusMapRow(last);
  }
}

function visibleRowIds(): MapId[] {
  return Array.from(document.querySelectorAll<HTMLElement>("[data-testid^='map-tree-node-']"))
    .map((node) => node.dataset.testid?.replace("map-tree-node-", "") ?? "")
    .filter(Boolean);
}

function focusRelativeRow(mapId: MapId, delta: number): void {
  const ids = visibleRowIds();
  const index = ids.indexOf(mapId);
  const next = ids[index + delta];
  if (next) {
    selectEditorMap(next);
    globalThis.setTimeout?.(() => focusMapRow(next), 0);
  }
}

function dropRelationFor(event: DragEvent, item: HTMLElement, isRoot: boolean): MapTreeDropRelation {
  const rect = item.getBoundingClientRect();
  return mapTreeDropRelation(event.clientY - rect.top, rect.height, isRoot);
}

function canDropRelation(root: MapTreeNode, sourceId: MapId, targetId: MapId, relation: MapTreeDropRelation): boolean {
  if (relation === "child") return canReparentMap(root, sourceId, targetId);
  const parentId = findParentMapId(root, targetId);
  if (parentId === null) return false;
  return canReparentMap(root, sourceId, parentId === root.mapId ? "" : parentId);
}

function applyDrop(root: MapTreeNode, sourceIds: readonly MapId[], targetId: MapId, relation: MapTreeDropRelation): void {
  const ids = selectionRoots(root, sourceIds);
  if (relation === "child") {
    moveMapsInTree(ids, targetId);
    return;
  }
  const parentId = findParentMapId(root, targetId);
  if (parentId === null) return;
  const insertParent = parentId === root.mapId ? "" : parentId;
  const targetIndex = siblingIndex(root, targetId);
  const index = relation === "before" ? targetIndex : targetIndex + 1;
  moveMapsInTree(ids, insertParent, index);
}

function markDropTarget(item: HTMLElement, relation: MapTreeDropRelation): void {
  item.classList.remove("drop-before", "drop-after", "drop-child");
  item.classList.add("drop-target", `drop-${relation}`);
}

function dragHandle(mapId: MapId, row: HTMLElement, enabled: boolean): HTMLElement {
  return el("span", {
    class: "map-tree-drag-handle" + (enabled ? "" : " is-disabled"),
    attrs: {
      "aria-hidden": enabled ? "false" : "true",
      "aria-label": enabled ? "끌어 앞·뒤·하위로 옮기기" : "최상위 맵은 옮길 수 없습니다",
      draggable: enabled ? "true" : "false",
      title: enabled ? "끌어 앞·뒤·하위로 옮기기" : "최상위 맵은 옮길 수 없습니다",
    },
    dataset: { testid: `map-drag-${mapId}` },
    on: {
      click: (event) => event.stopPropagation(),
      dragstart: (event) => {
        if (!enabled) {
          event.preventDefault();
          return;
        }
        const dragEvent = event as DragEvent;
        if (!dragEvent.dataTransfer) return;
        draggingMapId = mapId;
        draggingMapIds = selectedMapIds.has(mapId) && selectedMapIds.size > 1
          ? selectionRoots(store.getCurrent().mapTree, [...selectedMapIds])
          : [mapId];
        dragEvent.dataTransfer.effectAllowed = "move";
        dragEvent.dataTransfer.setData("text/plain", mapId);
        row.classList.add("dragging");
      },
      dragend: () => {
        draggingMapId = null;
        draggingMapIds = [];
        row.classList.remove("dragging");
        clearDropTargets();
      },
    },
  });
}

function treeToggle(mapId: MapId, hasChildren: boolean, isCollapsed: boolean, onToggle?: () => void): HTMLButtonElement {
  return el("button", {
    class: "map-tree-toggle",
    attrs: {
      "aria-expanded": hasChildren ? String(!isCollapsed) : "false",
      "aria-label": hasChildren
        ? onToggle ? (isCollapsed ? "대화 펼치기" : "대화 접기") : (isCollapsed ? "하위 맵 펼치기" : "하위 맵 접기")
        : "하위 맵 없음",
      "aria-hidden": hasChildren ? "false" : "true",
      tabindex: hasChildren ? "0" : "-1",
      title: hasChildren ? (isCollapsed ? "펼치기" : "접기") : "",
    },
    children: [
      el("span", {
        class: `rm-tool-icon oprn-icon-tree-${isCollapsed ? "closed" : "open"}`,
        attrs: { "aria-hidden": "true" },
      }),
    ],
    dataset: { testid: `map-toggle-${mapId}` },
    on: {
      click: (event) => {
        event.stopPropagation();
        if (!hasChildren) return;
        if (onToggle) {
          onToggle();
          rerenderMapList();
          return;
        }
        if (collapsedMapIds.has(mapId)) collapsedMapIds.delete(mapId);
        else collapsedMapIds.add(mapId);
        persistCollapsed();
        rerenderMapList();
      },
    },
  }) as HTMLButtonElement;
}

function makeMapTreeHeaderActions(root: MapTreeNode, mapCount: number, threads: ThreadListSnapshot = EMPTY_THREAD_SNAPSHOT): HTMLElement {
  const allCollapsed = areAllBranchesCollapsed(root, threads);
  return el("div", {
    class: "map-tree-header-actions",
    children: [
      ...(canToggleMapFilter(mapCount) ? [treeAction({
        action: () => toggleMapFilterExpansion(),
        ariaExpanded: isFilterExpanded(mapCount),
        icon: "map-search",
        label: "맵 필터",
        testId: "map-tree-filter-toggle",
      })] : []),
      treeAction({
        action: () => {
          const id = addMapFolder("", "새 분류");
          selectedMapIds.clear();
          selectedMapIds.add(id);
          lastClickedMapId = id;
          rerenderMapList();
          beginRename(id);
        },
        icon: "map-folder",
        label: "분류 추가",
        testId: "map-add-folder",
      }),
      treeAction({
        // 이미 시작 맵일 때 setStartMap 은 무효토산이고 토스트도 없어서 「눌러도 아무 일 없는
        // 버튼」이었다(실측 감사에서 dead). 행 컨텍스트 메뉴는 그 경우 항목 자체를 숨기므로
        // 헤더 버튼만 일관성이 없었다 — 어느 쪽이든 결과를 말해 준다.
        action: () => {
          const mapId = editorState.get().currentMapId ?? store.getCurrent().startMapId;
          if (store.getCurrent().startMapId === mapId) {
            toast("이미 시작 맵입니다", "ok");
            return;
          }
          setStartMap(mapId);
          toast(`'${store.getCurrent().maps[mapId]?.name ?? mapId}'을 시작 맵으로 지정했습니다`, "ok");
        },
        icon: "map-start",
        label: "현재 맵을 시작 맵으로",
        testId: "map-set-start",
      }),
      treeAction({
        action: () => {
          const currentThreads = aiThreadList().snapshot();
          if (areAllBranchesCollapsed(root, currentThreads)) expandAllMapTree(root, currentThreads);
          else collapseAllMapTree(root, currentThreads);
          persistCollapsed();
          rerenderMapList();
        },
        icon: allCollapsed ? "tree-open" : "tree-closed",
        label: allCollapsed ? "전체 펼치기" : "전체 접기",
        testId: "map-toggle-all",
      }),
      // 헤더의 주 동작 하나만 글자를 달고 맨 오른쪽에 둔다 — 아이콘 다섯 개가 같은 무게로
      // 늘어서면 무엇을 눌러 맵을 만드는지 읽어내야 했다. 좁은 패널(컨테이너 쿼리 220px 이하)
      // 에서는 글자만 숨고 아이콘은 남는다.
      treeAction({
        action: () => openMapCreateDialog({ preset: "blank" }),
        icon: "map-child",
        // 상위 없이 만든 맵은 트리 최상위 맵의 자식이 된다 — 「루트에」는 없는 계층을
        // 약속했다(OPRN-OUT-027). 동작은 그대로, 말만 실제 자리로 맞춘다.
        label: "최상위 맵 아래에 맵 추가",
        primary: true,
        testId: "map-add",
        text: "새 맵",
      }),
    ],
  });
}

function beginRename(mapId: MapId): void {
  renamingMapId = mapId;
  rerenderMapList();
  const input = currentMapListContainer?.querySelector<HTMLInputElement>(`[data-testid="map-rename-${mapId}"]`);
  input?.focus();
  input?.select();
}

function renameField(mapId: MapId, currentName: string): HTMLInputElement {
  let settled = false;
  const commit = (value: string): void => {
    if (settled) return;
    settled = true;
    const next = value.trim();
    renamingMapId = null;
    if (next && next !== currentName) renameMap(mapId, next);
    rerenderMapList();
    focusMapRow(mapId);
  };
  return el("input", {
    class: "map-tree-rename",
    attrs: { type: "text", "aria-label": "맵 이름" },
    value: currentName,
    dataset: { testid: `map-rename-${mapId}` },
    on: {
      click: (event) => event.stopPropagation(),
      keydown: (event) => {
        if (!(event instanceof KeyboardEvent)) return;
        if (event.key === "Enter") {
          event.preventDefault();
          commit((event.target as HTMLInputElement).value);
        }
        if (event.key === "Escape") {
          event.preventDefault();
          // Removing the focused input can synchronously emit blur. Cancellation
          // settles this draft before teardown, so blur cannot commit it.
          settled = true;
          renamingMapId = null;
          rerenderMapList();
          focusMapRow(mapId);
        }
      },
      blur: (event) => commit((event.target as HTMLInputElement).value),
    },
  }) as HTMLInputElement;
}

function areAllBranchesCollapsed(root: MapTreeNode, threads: ThreadListSnapshot = EMPTY_THREAD_SNAPSHOT): boolean {
  const branches = branchMapIds(root, threads);
  return branches.length > 0 && branches.every((mapId) => collapsedMapIds.has(mapId));
}

function collapseAllMapTree(root: MapTreeNode, threads: ThreadListSnapshot = EMPTY_THREAD_SNAPSHOT): void {
  for (const mapId of branchMapIds(root, threads)) collapsedMapIds.add(mapId);
}

function expandAllMapTree(root: MapTreeNode, threads: ThreadListSnapshot = EMPTY_THREAD_SNAPSHOT): void {
  for (const mapId of branchMapIds(root, threads)) collapsedMapIds.delete(mapId);
}

function branchMapIds(root: MapTreeNode, threads: ThreadListSnapshot = EMPTY_THREAD_SNAPSHOT): readonly MapId[] {
  const ids: MapId[] = [];
  collectBranchMapIds(root, ids, threads);
  return ids;
}

function collectBranchMapIds(node: MapTreeNode, ids: MapId[], threads: ThreadListSnapshot): void {
  const hasThreads = (threads.byMap.get(node.mapId)?.length ?? 0) > 0 || (threads.echoes.get(node.mapId)?.length ?? 0) > 0;
  if (node.children.length > 0 || hasThreads) ids.push(node.mapId);
  for (const child of node.children) collectBranchMapIds(child, ids, threads);
}

function expandPathToMap(root: MapTreeNode, mapId: MapId): void {
  const path = pathToMap(root, mapId);
  for (const ancestor of path.slice(0, -1)) collapsedMapIds.delete(ancestor);
}

function mapThreadsMatchQuery(mapId: MapId, query: string, threads: ThreadListSnapshot): boolean {
  return (threads.byMap.get(mapId) ?? []).some((row) => threadTitleMatches(row.title, query))
    || (threads.echoes.get(mapId) ?? []).some((row) => threadTitleMatches(row.title, query));
}

function expandMatchingAncestors(root: MapTreeNode, query: string, threads: ThreadListSnapshot = EMPTY_THREAD_SNAPSHOT): void {
  const maps = store.getCurrent().maps;
  const walk = (node: MapTreeNode, path: MapId[]): void => {
    const nextPath = [...path, node.mapId];
    const threadHit = mapThreadsMatchQuery(node.mapId, query, threads);
    if (nameMatches(maps[node.mapId]?.name ?? "", node.mapId, query) || threadHit) {
      for (const ancestor of path) collapsedMapIds.delete(ancestor);
      if (threadHit) collapsedMapIds.delete(node.mapId);
    }
    for (const child of node.children) walk(child, nextPath);
  };
  walk(root, []);
}

function visibleMapIds(
  root: MapTreeNode,
  query: string,
  facet: MapFilterFacet,
  threads: ThreadListSnapshot = EMPTY_THREAD_SNAPSHOT,
): Set<MapId> {
  const project = store.getCurrent();
  const trimmed = query.trim();
  const matched = new Set<MapId>();
  const walk = (node: MapTreeNode, path: MapId[]): boolean => {
    const map = project.maps[node.mapId];
    const label = mapTreeNodeLabel(node, project.maps);
    const textHit = !trimmed
      || nameMatches(label, node.mapId, trimmed)
      || (!isMapTreeFolder(node) && mapThreadsMatchQuery(node.mapId, trimmed, threads));
    const facetHit = facet === "all" || (map ? mapMatchesFacet(map, node.mapId, facet) : false);
    const self = textHit && facetHit;
    let childHit = false;
    for (const child of node.children) {
      if (walk(child, [...path, node.mapId])) childHit = true;
    }
    if (self || childHit) {
      matched.add(node.mapId);
      for (const ancestor of path) matched.add(ancestor);
      return true;
    }
    return false;
  };
  walk(root, []);
  return matched;
}

function mapMatchesFacet(map: { events: { length: number }; encounterRate?: number; troopIds?: readonly string[]; encounterTable?: readonly unknown[] }, mapId: MapId, facet: MapFilterFacet): boolean {
  if (facet === "empty") return map.events.length === 0;
  if (facet === "nolink") return collectMapLinkStats(store.getCurrent(), mapId).playLinkCount === 0;
  if (facet === "encounter") {
    return (map.encounterRate ?? 0) > 0 || (map.troopIds?.length ?? 0) > 0 || (map.encounterTable?.length ?? 0) > 0;
  }
  return true;
}

function nameMatches(name: string, mapId: string, query: string): boolean {
  const q = query.trim().toLowerCase();
  // 화면에는 DOM 번역기가 바꾼 이름(예: 「新しいマップ」)이 보이므로 번역된 이름으로도 찾는다.
  return name.toLowerCase().includes(q) || t(name).toLowerCase().includes(q) || mapId.toLowerCase().includes(q);
}

function pathToMap(node: MapTreeNode, mapId: MapId, path: MapId[] = []): readonly MapId[] {
  const nextPath = [...path, node.mapId];
  if (node.mapId === mapId) return nextPath;
  for (const child of node.children) {
    const found = pathToMap(child, mapId, nextPath);
    if (found.length > 0) return found;
  }
  return [];
}

const isProjectMap = (mapId: string): boolean => Boolean(store.getCurrent().maps[mapId]);
let aiBadgeWatch = false;

/** 지금 배지를 읽고, 처음 한 번은 배지가 바뀔 때 목록 전체가 아니라 이름 줄의 배지만 갈아 끼우게 구독한다. */
function watchMapAiBadges(): ReadonlyMap<string, readonly MapAiBadge[]> {
  if (!aiBadgeWatch) {
    aiBadgeWatch = true;
    onMapAiBadgesChange(refreshAiBadgesInPlace);
  }
  return currentMapAiBadges(isProjectMap);
}

function refreshAiBadgesInPlace(): void {
  const container = currentMapListContainer;
  if (!container?.isConnected) return;
  const badges = currentMapAiBadges(isProjectMap);
  const isPanel = currentMapListVariant === "panel";
  const threads = isPanel ? aiThreadList().snapshot() : EMPTY_THREAD_SNAPSHOT;
  const project = store.getCurrent();
  const scopeKey = isPanel ? (threads.scope ?? conversationScopeKey(store.getProjectIdentity(), project)) : null;
  const prefix = "map-tree-node-";
  for (const row of container.querySelectorAll<HTMLElement>(`.map-item[data-testid^="${prefix}"]`)) {
    const mapId = row.dataset.testid!.slice(prefix.length);
    const line = row.querySelector(".map-tree-name-line");
    if (!line) continue;
    for (const old of line.querySelectorAll(".map-tree-ai-badge, .ai-thread-map-badge")) old.remove();
    const mapBadges = badges.get(mapId);
    const badgeEls = mapAiBadgeElements(mapBadges, mapId);
    const nameEl = line.querySelector(".map-tree-name");
    if (nameEl) {
      for (const badgeEl of badgeEls) line.insertBefore(badgeEl, nameEl);
    } else {
      line.prepend(...badgeEls);
    }
    const mapThreads = isPanel ? threads.byMap.get(mapId) : undefined;
    const freshness = scopeKey ? mapFreshnessFor(scopeKey, mapId) : undefined;
    const countEl = line.querySelector<HTMLElement>(".map-tree-thread-count");
    for (const nextBadge of mapThreadBadgeElements(mapThreads, mapId, freshness, mapBadges)) {
      if (countEl) line.insertBefore(nextBadge, countEl);
      else line.append(nextBadge);
    }
    if (countEl) {
      const hasWorking = (mapBadges?.some((badge) => badge.kind === "working") ?? false)
        || (mapThreads?.some((row) => row.state === "working") ?? false);
      const hasNeedsAnswer = mapThreads?.some((row) => row.state === "needs-answer") ?? false;
      countEl.classList.toggle("has-working", hasWorking);
      countEl.classList.toggle("has-needs-answer", hasNeedsAnswer);
    }
  }
}

function rerenderMapList(): void {
  if (currentMapListContainer) {
    renderMapList(currentMapListContainer, { variant: currentMapListVariant, externalFilter: currentExternalFilter });
  }
}

/** 목록 밖 검색칸이 쓰는 입구. 같은 필터 상태(mapFilterQuery)를 바꾸고 목록을 다시 그린다. */
export function setMapFilterQuery(value: string): void {
  if (value === mapFilterQuery) return;
  mapFilterQuery = value;
  notifyThreadSearchChange();
  rerenderMapList();
}

export function getMapFilterQuery(): string {
  return mapFilterQuery;
}

/** Reveal in the existing dock owner, including its markup, filters and branches. */
export function revealMapInDock(mapId: MapId): void {
  setMapPanelCollapsed(false);
  mapFilterQuery = '';
  mapFilterFacet = 'all';
  notifyThreadSearchChange();
  expandPathToMap(store.getCurrent().mapTree, mapId);
  if (typeof window !== 'undefined' && document.querySelector('[data-testid="map-sidebar-section"]')) {
    window.dispatchEvent(new Event('oprn:ai-sidebar-maps'));
  }
  rerenderMapList();
  focusMapRow(mapId);
}

function duplicateAndSelect(mapId: MapId): void {
  const id = duplicateMap(mapId);
  if (!id) return;
  selectEditorMap(id);
}

function deleteAndSelectNext(mapId: MapId): void {
  const project = store.getCurrent();
  if (Object.keys(project.maps).length <= 1) return;
  const nextId = nextMapAfterRemoval(project.mapTree, mapId, project.startMapId);
  void confirmAndDeleteMap(mapId).then((result) => {
    if (!result.ok) return;
    const next = store.getCurrent();
    const pick = next.maps[nextId] ? nextId : next.startMapId;
    selectEditorMap(pick);
  });
}

function deleteRecursiveAndSelectNext(mapId: MapId): void {
  const project = store.getCurrent();
  if (Object.keys(project.maps).length <= 1) return;
  const nextId = nextMapAfterRemoval(project.mapTree, mapId, project.startMapId);
  void confirmAndDeleteMapRecursive(mapId).then((result) => {
    if (!result.ok) return;
    const next = store.getCurrent();
    const pick = next.maps[nextId] ? nextId : next.startMapId;
    selectEditorMap(pick);
  });
}

function openMapProperties(mapId: MapId, mapName: string): void {
  openMapPropertiesDialog(mapId, mapName);
}

function openMapActions(context: MapActionContext, point: MapContextMenuPoint): void {
  if (!context.isFolder) selectEditorMap(context.mapId);
  if (!selectedMapIds.has(context.mapId) || selectedMapIds.size <= 1) {
    selectedMapIds.clear();
    selectedMapIds.add(context.mapId);
    lastClickedMapId = context.mapId;
  }
  openMapContextMenu({
    items: mapContextMenuItems(context),
    mapId: context.mapId,
    mapName: context.mapName,
    point,
    restoreFocus: () => focusMapRow(context.mapId),
  });
}

function mapContextMenuItems(context: MapActionContext): readonly MapContextMenuItem[] {
  const tree = store.getCurrent().mapTree;
  const parentId = findParentMapId(tree, context.mapId);
  const canSendToRoot = parentId !== null && parentId !== tree.mapId;
  const multiMaps = [...selectedMapIds].filter((id) => store.getCurrent().maps[id]);
  const items: MapContextMenuItem[] = [];
  if (!context.isFolder) {
    items.push({
      action: () => void playMapFromTree(context.mapId),
      icon: "map-start",
      id: "test-play",
      label: "여기서 시연 실행",
      shortcut: "Ctrl+Enter",
      testId: `map-menu-test-play-${context.mapId}`,
    });
    items.push({
      action: () => openMapProperties(context.mapId, context.mapName),
      icon: "map-settings",
      id: "settings",
      label: "맵 설정",
      testId: `map-settings-${context.mapId}`,
    });
  }
  items.push({
    action: () => beginRename(context.mapId),
    icon: "pencil",
    id: "rename",
    label: "이름 바꾸기",
    shortcut: "F2",
    testId: `map-menu-rename-${context.mapId}`,
  });
  items.push({
    action: () => openMapCreateUnder(context.mapId),
    icon: "map-child",
    id: "add-child",
    label: "하위 맵 추가",
    separatorBefore: true,
    testId: `map-menu-add-child-${context.mapId}`,
  });
  items.push({
    action: () => {
      const id = addMapFolder(context.mapId, "새 분류");
      selectedMapIds.clear();
      selectedMapIds.add(id);
      lastClickedMapId = id;
      rerenderMapList();
      beginRename(id);
    },
    icon: "folder",
    id: "add-folder",
    label: "하위 분류 추가",
    testId: `map-menu-add-folder-${context.mapId}`,
  });
  if (!context.isFolder) {
    items.push({
      action: () => duplicateAndSelect(context.mapId),
      icon: "copy",
      id: "duplicate",
      label: "복제",
      testId: `map-duplicate-${context.mapId}`,
    });
    items.push({
      action: () => setStartMap(context.mapId),
      icon: "map-start",
      id: "set-start",
      label: "시작 맵으로 지정",
      testId: `map-set-start-${context.mapId}`,
    });
    if (isJpCityMap(context.mapId)) {
      items.push({
        action: () => void openJpCityPinRepairDialog(context.mapId),
        icon: "map-settings",
        id: "jp-pin-repair",
        label: "jp_city 칸 번호 복구",
        testId: `map-menu-jp-pin-repair-${context.mapId}`,
      });
    }
  }
  items.push({
    action: () => moveMapInTree(context.mapId, ""),
    disabled: !canSendToRoot,
    icon: "folder",
    id: "to-root",
    // moveMapInTree(mapId, "") 는 트리 최상위 맵의 자식으로 옮긴다(형제 최상위가 되지 않는다).
    label: "최상위 맵 아래로 보내기",
    testId: `map-menu-to-root-${context.mapId}`,
  });
  if (!context.isFolder) {
    items.push({
      action: () => {
        if (!parentId) return;
        if (addParentChildTransfers(parentId, context.mapId)) {
          rerenderMapList();
        }
      },
      disabled: parentId === null || (() => {
        const parentNode = findTreeNode(tree, parentId);
        return !parentNode || isMapTreeFolder(parentNode);
      })(),
      icon: "link",
      id: "link-parent",
      label: "부모와 왕복 이동 넣기",
      testId: `map-menu-link-parent-${context.mapId}`,
    });
  }
  if (multiMaps.length > 1 && multiMaps.includes(context.mapId)) {
    items.push({
      action: () => void deleteSelectedMaps(multiMaps),
      disabled: Object.keys(store.getCurrent().maps).length <= multiMaps.length,
      icon: "trash",
      id: "delete-selected",
      label: `선택 ${multiMaps.length}개 삭제`,
      separatorBefore: true,
      shortcut: "Del",
      testId: `map-menu-delete-selected`,
    });
  } else if (context.isFolder) {
    items.push({
      action: () => void dissolveFolderAndRefresh(context.mapId),
      icon: "trash",
      id: "delete",
      label: "분류 삭제(하위 유지)",
      separatorBefore: true,
      shortcut: "Del",
      testId: `map-menu-delete-${context.mapId}`,
    });
  } else {
    // 지우는 항목은 메뉴 맨 끝에 모은다 — 일반 작업(맵 밀기) 뒤에 둬야 잘못 누르기 어렵다.
    items.push({
      action: () => openMapShiftDialog(context.mapId, context.mapName),
      icon: "hand",
      id: "shift",
      label: "맵 밀기",
      testId: `map-shift-${context.mapId}`,
    });
    items.push({
      action: () => deleteAndSelectNext(context.mapId),
      disabled: !context.canDelete,
      icon: "trash",
      id: "delete",
      label: "삭제",
      separatorBefore: true,
      shortcut: "Del",
      testId: `map-menu-delete-${context.mapId}`,
    });
    items.push({
      action: () => deleteRecursiveAndSelectNext(context.mapId),
      disabled: !context.canDelete,
      icon: "trash",
      id: "delete-recursive",
      label: "하위 포함 삭제",
      testId: `map-menu-delete-recursive-${context.mapId}`,
    });
  }
  return items;
}

function pointBelow(node: HTMLElement): MapContextMenuPoint {
  const rect = node.getBoundingClientRect();
  return { x: rect.left + Math.max(0, Math.min(28, rect.width - 4)), y: rect.bottom };
}

function focusMapRow(mapId: MapId): void {
  document.querySelector<HTMLElement>(`[data-testid="map-tree-node-${mapId}"]`)?.focus();
}

function clearDropTargets(): void {
  document.querySelectorAll(".map-item.drop-target").forEach((node) => {
    node.classList.remove("drop-target", "drop-before", "drop-after", "drop-child");
  });
}

function treeAction(spec: TreeActionSpec): HTMLButtonElement {
  const button = el("button", {
    class: "map-tree-action" + (spec.primary ? " is-primary" : "") + (spec.text ? " has-text" : ""),
    attrs: {
      title: spec.label,
      "aria-label": spec.label,
      type: "button",
      ...(spec.ariaExpanded !== undefined ? { "aria-expanded": String(spec.ariaExpanded) } : {}),
    },
    children: [
      el("span", { class: `rm-tool-icon oprn-icon-${spec.icon}`, attrs: { "aria-hidden": "true" } }),
      ...(spec.text ? [el("span", { class: "map-tree-action-text", text: spec.text })] : []),
    ],
    dataset: { testid: spec.testId },
    on: {
      click: (event) => {
        event.stopPropagation();
        if (spec.disabled) return;
        spec.action();
      },
    },
  }) as HTMLButtonElement;
  button.disabled = Boolean(spec.disabled);
  return button;
}

function loadCollapsedMapIds(): Set<MapId> {
  try {
    const raw = localStorage.getItem(COLLAPSED_STORAGE_KEY);
    if (!raw) return new Set();
    const parsed = JSON.parse(raw) as unknown;
    if (!Array.isArray(parsed)) return new Set();
    return new Set(parsed.filter((id): id is string => typeof id === "string"));
  } catch {
    return new Set();
  }
}

function persistCollapsed(): void {
  try {
    localStorage.setItem(COLLAPSED_STORAGE_KEY, JSON.stringify([...collapsedMapIds]));
  } catch {
    /* ignore quota / private mode */
  }
}

function modifierFlag(event: Event, key: "shiftKey" | "ctrlKey" | "metaKey"): boolean {
  return Boolean((event as { [flag in typeof key]?: boolean })[key]);
}

function applyTreeSelection(mapId: MapId, event: Event, isFolder: boolean): void {
  const ids = visibleRowIds();
  const shift = modifierFlag(event, "shiftKey");
  const chord = modifierFlag(event, "ctrlKey") || modifierFlag(event, "metaKey");
  if (shift && lastClickedMapId) {
    const a = ids.indexOf(lastClickedMapId);
    const b = ids.indexOf(mapId);
    if (a >= 0 && b >= 0) {
      const [lo, hi] = a < b ? [a, b] : [b, a];
      selectedMapIds.clear();
      for (const id of ids.slice(lo, hi + 1)) selectedMapIds.add(id);
    }
  } else if (chord) {
    if (selectedMapIds.has(mapId)) selectedMapIds.delete(mapId);
    else selectedMapIds.add(mapId);
    lastClickedMapId = mapId;
  } else {
    selectedMapIds.clear();
    selectedMapIds.add(mapId);
    lastClickedMapId = mapId;
  }
  if (isFolder) {
    rerenderMapList();
    focusMapRow(mapId);
    return;
  }
  // 열 수 없는 맵은 화면이 바뀌지 않는다 — 베일부터 깔면 아무 일도 안 일어나는 깜빡임만 남는다.
  if (!canOpenEditorMap(mapId)) {
    selectEditorMap(mapId);
    rerenderMapList();
    focusMapRow(mapId);
    return;
  }
  // Direct navigation must not wait for the assistant's cover/paint/reveal sequence.
  // Cancel a pending assistant swap too, or it can overwrite this newer selection.
  clearMapDissolveVeil();
  const container = currentMapListContainer;
  const variant = currentMapListVariant;
  const externalFilter = currentExternalFilter;
  let expandedParent = false;
  if (!shift && !chord && variant === "panel" && collapsedMapIds.has(mapId)) {
    collapsedMapIds.delete(mapId);
    persistCollapsed();
    expandedParent = true;
  }
  const renderedBeforeSelection = container ? mapListRenderVersions.get(container) : undefined;
  selectEditorMap(mapId);
  // 리드 오케스트레이션(2026-12-01): 맵 줄 클릭은 편집 중인 맵(currentMapId)만 전환하고,
  // 우하단 상주 리드 대화를 새 맵 스레드로 갈아엎지 않는다(현재 맵은 리드 컨텍스트로 자동 전달).
  // Same-map/chord selection and unsubscribed surfaces still need an explicit
  // refresh. A different-map click in the activity pane has already refreshed it.
  if (container && (expandedParent || mapListRenderVersions.get(container) === renderedBeforeSelection)) {
    renderMapList(container, { variant, externalFilter });
  }
  focusMapRow(mapId);
}

function playMapFromTree(mapId: MapId): Promise<void> {
  const project = store.getCurrent();
  const map = project.maps[mapId];
  if (!map) return Promise.resolve();
  selectEditorMap(mapId);
  const cell = bestTestStartCell(project, map);
  return openTestPlayModal({ mapId, x: cell.x, y: cell.y });
}

function deleteSelectionOrRow(context: MapActionContext): void {
  const multiMaps = [...selectedMapIds].filter((id) => store.getCurrent().maps[id]);
  if (multiMaps.length > 1) {
    void deleteSelectedMaps(multiMaps);
    return;
  }
  if (context.isFolder) {
    void dissolveFolderAndRefresh(context.mapId);
    return;
  }
  deleteAndSelectNext(context.mapId);
}

async function deleteSelectedMaps(mapIds: readonly MapId[]): Promise<void> {
  const result = await confirmAndDeleteMaps(mapIds);
  if (!result.ok) return;
  selectedMapIds.clear();
  const next = store.getCurrent();
  selectEditorMap(next.startMapId);
  rerenderMapList();
}

async function dissolveFolderAndRefresh(folderId: MapId): Promise<void> {
  const result = await confirmAndDissolveFolder(folderId);
  if (!result.ok) return;
  selectedMapIds.delete(folderId);
  rerenderMapList();
}

function beginTreeBoxSelect(event: Event, tree: HTMLElement): void {
  if (!(event instanceof PointerEvent) || event.button !== 0) return;
  if (!(event.target instanceof Element) || event.target.closest(".map-item, button, input")) return;
  event.preventDefault();
  const origin = { x: event.clientX, y: event.clientY };
  const box = el("div", { class: "map-tree-marquee", dataset: { testid: "map-tree-marquee" } });
  document.body.append(box);
  const onMove = (move: PointerEvent): void => {
    const left = Math.min(origin.x, move.clientX);
    const top = Math.min(origin.y, move.clientY);
    const width = Math.abs(move.clientX - origin.x);
    const height = Math.abs(move.clientY - origin.y);
    box.style.left = `${left}px`;
    box.style.top = `${top}px`;
    box.style.width = `${width}px`;
    box.style.height = `${height}px`;
    const rect = box.getBoundingClientRect();
    selectedMapIds.clear();
    for (const row of tree.querySelectorAll<HTMLElement>("[data-testid^='map-tree-node-']")) {
      const rowRect = row.getBoundingClientRect();
      const hit = rowRect.right >= rect.left && rowRect.left <= rect.right && rowRect.bottom >= rect.top && rowRect.top <= rect.bottom;
      const id = row.dataset.testid?.replace("map-tree-node-", "");
      if (hit && id) selectedMapIds.add(id);
    }
    for (const row of tree.querySelectorAll<HTMLElement>(".map-item")) {
      const id = row.dataset.testid?.replace("map-tree-node-", "");
      row.classList.toggle("is-multi-selected", Boolean(id && selectedMapIds.has(id)));
    }
  };
  const onUp = (): void => {
    document.removeEventListener("pointermove", onMove);
    document.removeEventListener("pointerup", onUp);
    box.remove();
    lastClickedMapId = [...selectedMapIds][0] ?? lastClickedMapId;
  };
  document.addEventListener("pointermove", onMove);
  document.addEventListener("pointerup", onUp);
}

export function resetMapListUiStateForTests(): void {
  mapFilterQuery = "";
  renderedMapFilterQuery = "";
  mapFilterFacet = "all";
  filterExpandedByUser = false;
  lastExpandedMapId = null;
  draggingMapId = null;
  draggingMapIds = [];
  renamingMapId = null;
  selectedMapIds.clear();
  resetThreadPopoverForTests();
  threadPopoverWatch = false;
  lastClickedMapId = null;
  collapsedMapIds.clear();
  notifyThreadSearchChange();
}
