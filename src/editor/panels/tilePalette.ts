import "@/styles/shell/object-palette.css";
import { el } from "@/util/dom";
import { isObjectEditMode } from "@/editor/objectEditMode";
import { createLeftPropsPane } from "@/editor/panels/leftPropsPane";
import { PALETTE_KIND_TOGGLE_TESTID } from "@/editor/panels/paletteKindToggle";
import { editorState } from "@/editor/editorState";
import type { Layer } from "@/editor/editorState";
import { recentTilesView, recordRecentTile } from "@/editor/panels/tileBrushTools";
import { renderEventEditor } from "@/editor/panels/eventEditor";
import { isCanvasPortalBadgesShown, toggleCanvasPortalBadges } from "@/editor/panels/canvasPortalBadges";
import { openNewEventEditorModal } from "@/editor/panels/eventEditor/modal";
import { afterOpeningPaint } from "@/editor/ui/afterOpeningPaint";
import { makeTileToolbar } from "@/editor/panels/tileToolbar";
import { makePaintShapeSelect } from "@/editor/panels/tileToolOptions";
import { makeSidebarMapHeader } from "@/editor/panels/sidebarMapHeader";
import { makeSidebarSurface } from "@/editor/panels/sidebarSurface";
import { isBrushSettingsOpen, isPaletteFiltersOpen, setBrushSettingsOpen, setPaletteFiltersOpen } from "@/editor/panels/brushSettingsDisclosure";
import { isDefaultTilesetTexture, tilesetImageUrl, tilesetTileBackgroundStyle } from "@/editor/tilesetImage";
import { TILE_GRAFT_IMAGE_BAKED_EVENT } from "@/assets/tileGraftImageCache";
import { openTilePropsDialog } from "@/editor/panels/tilePropsDialog";
import { makeSvgIcon } from "@/editor/panels/tileToolbarIcons";
import { openMapPropertiesDialog } from "@/editor/panels/mapPropertiesDialog";
import { makeStructureKitShelf } from "@/editor/harnessSuggestion/structureKitShelf";
import { hasWorldmapBrushes, makeWorldmapBrushShelf } from './worldmapBrushShelf';
import { comboBrushShelfEntries, makeComboBrushShelf } from "@/editor/panels/comboBrushShelf";
import { makeTileBrushAssistControls, makeTileBrushAssistPanel, syncTileBrushAssistSelection } from "@/editor/panels/tilePalettePreviewPanel";
import { makeTileBrushControls } from "@/editor/panels/tilePaletteStampStatus";
import { selectPaletteStamp } from "@/editor/panels/tileToolbarActions";
import { dismissLocationDrawModeForTool } from "@/editor/locationDrawMode";
import {
  applyPaletteSheetImage,
  makeCustomPalette,
  setCustomPaletteFilter,
  setVirtualPaletteActive,
  revealVirtualPaletteTile,
  makeGridPalette,
  gridPaletteDisplayTile,
  gridPaletteVisibleCount,
} from "@/editor/panels/tilePaletteGrid";
import {
  TILE_CATEGORIES,
  filterTileIndexes,
  type TileCategoryId,
} from "@/editor/panels/tilePaletteFilter";
import { paletteHasSmartCatalog } from "@/editor/panels/tilePaletteCatalog";
import {
  clearSmartTerrainSelection,
  currentPaletteView,
  installPaletteTileContextMenu,
  isRawPaletteSheetOpen,
  makePaletteAdvancedBrowser,
  makePaletteContextChrome,
  makePaletteSmartBody,
  PALETTE_SMART_PANEL_ID,
  preparePaletteTileReveal,
  setRawPaletteSheetOpen,
  smartPaletteInputToken,
  syncSmartPaletteCardSelection,
} from "@/editor/panels/tilePaletteSmart";
import { tileDisplayLabelForIndex } from "@/project/defaults/chipsetMapping";
import { store } from "@/project/store";
import type { GameMap, TilesetDef } from "@/project/types";
import { tileLayerHome } from "@/editor/tileLayerClassification";
import { isCustomTileset } from "@/project/tilesetKind";
import { uiLabel } from "@/editor/uiCopy";
import { toast } from "@/util/toast";
import { captureFocus, restoreFocus, applyRovingTabindex } from "@/editor/panels/sidebarFocus";
import { ensureReliefSidePanel } from "@/editor/panels/reliefToolbar";

// ── 좌패널 팔레트 ─────────────────────────────────────────────────────────────
// 메타데이터가 있는 타일셋은 브러시 / 낱장 타일(고급) 두 탭이다
// (tilePaletteCatalog.ts · tilePaletteSmart.ts). 브러시 카드는 오토타일 대표 칸을
// 고르거나 paletteStampFromKit 스탬프를 켠다. 낱장 탭은 용도별 이름과, 접어 둔 칸 격자를 둔다.
// 그룹·킷이 없는 타일셋은 예전 격자·검색·7분류를 그대로 쓴다.

// 분류 목록과 필터 계산은 panels/tilePaletteFilter.ts 로 옮겼다 — 구조물 편집기도 같은
// 검색·분류를 쓰는데, 여기 있던 비공개 함수는 아래 모듈 전역을 직접 읽어서 그대로
// 공유하면 두 팔레트의 필터 상태가 함께 움직인다. 상태는 이 파일이 계속 들고,
// 계산만 넘긴다.

let activeTileCategory: TileCategoryId = "all";
let tileSearchQuery = "";
const TILE_SEARCH_RENDER_DELAY_MS = 120;
let tileSearchRenderTimer: ReturnType<typeof setTimeout> | null = null;
let showQuickTileNumbers = false;
/** 원본 배치 시트(커스텀 판)의 칸 배율 — 16px 칸으로는 여러 칸짜리 구조를 알아보기 어렵다. */
let sheetZoom: 1 | 2 | 3 = 1;
/** 맵 우클릭 스포이트 후 팔레트 타일 그림판 셀로 스크롤 (전문가 모드). */
let pendingRevealSelectedTile = false;
let resetChipsetScroll = false;
const BRUSH_SETTINGS_ID = "tile-brush-settings";

type PaletteScroll = {
  readonly containerLeft: number;
  readonly containerTop: number;
  readonly sheetLeft: number;
  readonly sheetTop: number;
};

/**
 * 칸 집합이 같을 때 시트 노드를 유지한다. 도구·붓·선택은 크롬만 다시 그린다.
 *
 * 키에 **넣지 않는 것**(2026-09-30 렉 수정): 그림 주소(타일 이식 베이크가 끝나면 바뀌지만 판의 CSS 변수
 * 하나만 갈면 된다 — applyPaletteSheetImage), 그리고 커스텀 판의 레이어·분류·검색어(칸 집합이 그 셋과
 * 무관하고 안 맞는 칸을 흐리게만 하므로 setCustomPaletteFilter 가 클래스만 맞춘다). 커스텀 1140칸을
 * 레이어·필터 전환마다 다시 짓던 것이 사라진다. 기본 리플로우 판은 칸 집합 자체가 레이어·필터로 바뀌므로 넣는다.
 */
function paintSheetRetainKey(tileset: TilesetDef, layer: Exclude<Layer, "event">): string {
  const view = paletteHasSmartCatalog(tileset) ? currentPaletteView(tileset) : "raw";
  if (usesSourceSheet(tileset)) return [tileset.id, tileset.count, tileset.tilesPerRow, view, "custom", sheetZoom].join("|");
  return [tileset.id, tileset.count, tileset.tilesPerRow, layer, activeTileCategory, tileSearchQuery, view, "grid"].join("|");
}

/** 필터가 켜져 있으면 기본 판은 칸 집합이 달라져 못 살린다. 커스텀 판은 언제나 살린다. */
function canRetainPalette(tileset: TilesetDef): boolean {
  if(hasWorldmapBrushes(tileset))return false;
  return usesSourceSheet(tileset) || !isFilterActive();
}

/**
 * 살릴 시트가 있으면 그 시트를 **DOM 에 둔 채** 돌려준다(떼지 않는다).
 *
 * 왜 (2026-09-30 실측, 기본 칩셋 1140칸): 예전에는 시트를 떼어 새 셸에 다시 붙였다. 떼는 순간 1140개 칸과
 * 자식 요소의 스타일·레이아웃 정보가 버려져, 맵 전환·레이어 전환마다 「Removed from layout / Added to layout」
 * 1139건 + UpdateLayoutTree 40ms 안팎이 다시 돌았다(같은 시트인데도). 이제 낡은 셸·판(pane)은 그대로 두고
 * 시트 앞뒤 형제만 새로 짠 것으로 바꾼다(swapPaneAroundSheet) — 시트는 한 번도 DOM 을 떠나지 않는다.
 * 셸 구조가 예상과 다르면(도크에 다른 자식이 있는 등) null → 예전 경로(전체 재생성)로 간다.
 */
interface InPlacePalette {
  readonly shell: HTMLElement;
  readonly pane: HTMLElement;
  readonly sheet: HTMLElement;
}

function isAuxiliaryPaletteChild(node: Node): boolean {
  if (!(node instanceof HTMLElement)) return false;
  const testid = node.dataset.testid;
  return testid === PALETTE_KIND_TOGGLE_TESTID || testid === "relief-side-panel" || testid === "rule-audit-panel" || testid === "map-history-panel";
}

function clearNonAuxiliaryChildren(container: HTMLElement): void {
  for (const child of Array.from(container.childNodes)) {
    if (!isAuxiliaryPaletteChild(child)) child.remove();
  }
}

function mountPaletteShell(container: HTMLElement, shell: HTMLElement): void {
  clearNonAuxiliaryChildren(container);
  // 방향 C(2026-11-30): 팔레트는 톱바 레이어를 따른다 — 예전 맨 위 「기물 | 타일」 스위치는 같은 상태의 두 번째
  // 입구라 더는 달지 않는다(paletteKindToggle.ts 는 남는다). 셸은 보조 패널 앞에 단다.
  const firstAux = Array.from(container.childNodes).find((node) => isAuxiliaryPaletteChild(node)) ?? null;
  if (firstAux) container.insertBefore(shell, firstAux);
  else container.append(shell);
  const pane = shell.firstElementChild;
  container.closest(".left-column-body")?.classList.toggle("has-event-pane", Boolean(pane?.classList.contains("is-event")));
  ensureReliefSidePanel(container);
}

function findInPlacePalette(container: HTMLElement, key: string): InPlacePalette | null {
  let shell: HTMLElement | null = null;
  for (const child of Array.from(container.childNodes)) {
    if (isAuxiliaryPaletteChild(child)) continue;
    if (shell === null && child instanceof HTMLElement && child.dataset.testid === "palette-work-shell") {
      shell = child;
      continue;
    }
    return null;
  }
  if (!shell || shell.childNodes.length !== 1) return null;
  const pane = shell.firstElementChild;
  if (!(pane instanceof HTMLElement) || pane.dataset.testid !== "palette-work-pane-paint") return null;
  const sheet = Array.from(pane.children).find(
    (child): child is HTMLElement => child instanceof HTMLElement && child.dataset.testid === "tile-palette",
  );
  if (!sheet || sheet.dataset.retainKey !== key) return null;
  return { shell, pane, sheet };
}

/** 낡은 판에서 시트만 남기고, 새 판의 자리표시자 앞뒤 자식을 시트 앞뒤로 옮긴다. */
function swapPaneAroundSheet(pane: HTMLElement, sheet: HTMLElement, next: HTMLElement, slot: Node): void {
  for (const child of Array.from(pane.childNodes)) {
    if (child !== sheet) child.remove();
  }
  const before: Node[] = [];
  const after: Node[] = [];
  let seenSlot = false;
  for (const child of Array.from(next.childNodes)) {
    if (child === slot) { seenSlot = true; continue; }
    (seenSlot ? after : before).push(child);
  }
  for (const node of before) pane.insertBefore(node, sheet);
  for (const node of after) pane.append(node);
}

/**
 * 도크 갱신이 마지막으로 그린 팔레트의 입력. 같은 입력이면 다시 짓지 않는다.
 *
 * 왜 (2026-09-27 실측): `editor.ts refreshPanels` 는 셀 없는 맵 변경(이름·이벤트)·assets·project
 * 통지·이벤트 선택마다 좌측 도크를 통째로 다시 그렸다. 팔레트는 그 값들을 읽지 않는데도
 * 매번 셸을 버리고 새로 지었다. 이제 아래 입력이 그대로면 건너뛴다. 타일셋은 안 바뀌면 같은
 * 객체를 유지하므로(store.update 의 cloneProjectForMutation) 객체 비교로 충분하다.
 * 팔레트 안의 컨트롤(필터·보조 창 등)은 renderTilePalette 를 직접 불러 항상 다시 그린다.
 */
const renderedPaletteInputs = new WeakMap<HTMLElement, { readonly shell: Element; readonly inputs: readonly unknown[] }>();

/** Generated world materials have no source-sheet layout to preserve in the palette. */
function usesMaterialGrid(tileset: TilesetDef): boolean {
  return hasWorldmapBrushes(tileset) || tileset.family === 'worldmap-kit' && tileset.tileGroups?.some(group => group.id.startsWith('worldmap-material-')) === true;
}

function usesSourceSheet(tileset: TilesetDef): boolean {
  return isCustomTileset(tileset) && !usesMaterialGrid(tileset);
}

/** 타일 레이어 팔레트가 읽는 값. 이벤트 레이어(이벤트 목록)는 맵 내용을 읽으므로 null — 항상 그린다. */
function paletteRenderInputs(): readonly unknown[] | null {
  const state = editorState.get();
  if (state.layer === "event") return null;
  const project = store.getCurrent();
  const map = project.maps[state.currentMapId ?? project.startMapId];
  const tileset = map ? project.tilesets[map.tilesetId] : undefined;
  if (!map || !tileset) return null;
  // 기물 패널은 고른 기물·맵 내용을 스스로 따라간다 — 칸이 바뀔 이유는 맵·칩셋·모드뿐이다.
  if (isObjectEditMode(state)) return ["objects", map.id, tileset];
  return [
    state.upperEditUnit,
    // 맵 헤더는 맵 도크가 있는지에 따라 모양이 다르다(sidebarMapHeader.ts).
    document.querySelector('[data-testid="left-map-root"], [data-testid="map-sidebar-section"]') !== null,
    map.id,
    map.name,
    tileset,
    // 타일 이식 베이크가 끝나면 같은 타일셋이어도 그림 주소가 바뀐다.
    tilesetImageUrl(tileset),
    state.layer,
    state.tool,
    state.paintShape,
    state.selectedTile,
    state.autoConnectMode,
    state.worldmapAutoBackground,
    state.clusterAssistMode,
    state.activePaletteStamp,
    state.brushSize,
    state.reliefTopGrass,
    activeTileCategory,
    tileSearchQuery,
    showQuickTileNumbers,
    smartPaletteInputToken(tileset),
  ];
}

/**
 * 도크(panelRegistry)가 부르는 진입점. 마지막으로 그린 입력과 같고 그 셸이 아직 붙어 있으면
 * 아무것도 하지 않는다. 보조 창이 열려 있으면(사용 위치 등 맵 내용을 보여 준다) 그대로 그린다.
 */
export function refreshTilePalette(container: HTMLElement): void {
  if (!container.querySelector("[data-sidebar-surface]")) {
    const rendered = renderedPaletteInputs.get(container);
    const inputs = rendered && rendered.shell.parentElement === container ? paletteRenderInputs() : null;
    if (rendered && inputs && inputs.length === rendered.inputs.length && inputs.every((value, index) => value === rendered.inputs[index])) {
      ensureReliefSidePanel(container);
      return;
    }
  }
  renderTilePalette(container);
  ensureReliefSidePanel(container);
}

// 타일 이식 베이크는 첫 그리기 뒤에 끝난다(기본 칩셋 이식 553칸). 예전에는 상관없는 통지의 재생성이
// 구운 그림을 우연히 주웠다. 이제 그런 재생성이 없으므로 베이크 완료를 직접 받는다 — 그림 주소가
// 입력에 들어 있어 바뀐 때만 한 번 다시 그린다.
if (typeof window !== "undefined" && typeof window.addEventListener === "function") {
  window.addEventListener(TILE_GRAFT_IMAGE_BAKED_EVENT, () => {
    const root = document.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
    if (!root) return;
    const rendered = renderedPaletteInputs.get(root);
    if (!rendered) return;
    if (rendered.shell.parentElement === root && !root.querySelector("[data-sidebar-surface]")) {
      const inputs = paletteRenderInputs();
      if (inputs && inputs.length === rendered.inputs.length && inputs.every((value, index) => value === rendered.inputs[index])) {
        return;
      }
    }
    preservePaletteViewport(() => refreshTilePalette(root));
  });
}

export function renderTilePalette(container: HTMLElement): void {
  renderedPaletteInputs.delete(container);
  const focusSnapshot = captureFocus(container);
  const state = editorState.get();
  let inPlace: InPlacePalette | null = null;
  if (state.layer !== "event") {
    const project = store.getCurrent();
    const map = project.maps[state.currentMapId ?? project.startMapId];
    const tileset = map ? project.tilesets[map.tilesetId] : undefined;
    if (tileset && canRetainPalette(tileset)) {
      inPlace = findInPlacePalette(container, paintSheetRetainKey(tileset, state.layer));
    }
  }
  // 시트가 제자리에 남으면 스크롤도 그대로다 — 스크롤 읽기(강제 레이아웃 ~65ms)와 복원을 건너뛴다.
  if (state.layer === "event") {
    // 레이어 전환은 캔버스가 소유한다. 여기서는 공통 셸 안의 내용을 이벤트 목록으로 바꾼다.
    const project = store.getCurrent();
    const mapId = state.currentMapId ?? project.startMapId;
    const previousList = container.querySelector<HTMLElement>('[data-testid="event-list"]');
    const eventScrollTop = previousList?.dataset.mapId === mapId
      && previousList.dataset.projectLineage === String(store.getVersionToken().lineage)
      ? previousList.querySelector<HTMLElement>(".event-list-rows")?.scrollTop ?? 0
      : 0;
    const map = project.maps[mapId];
    const shell = el("div", {
      class: "panel-section palette-work-shell is-single-surface",
      dataset: { testid: "palette-work-shell" },
    });
    const root = el("div", {
      class: "palette-work-pane is-event",
      dataset: { testid: "palette-work-pane-event" },
    });
    if (map) appendStandaloneMapHeader(root, map);
    // 이벤트 레이어에는 붓이 없다 — 「붓 설정 ▾」(타일 도구 줄)과 타일셋 이름 단추는 이 화면과 무관해 그리지 않는다
    // (btn-vqa-map PR 8, 2026-11-24). 되돌리기는 캔버스 알약에, 타일셋 바꾸기는 타일 레이어 머리에 있다.
    const [eventHeader, eventSettingsBody] = makeTileSection("이벤트", undefined, map, []);
    eventHeader?.append(makeEventPortalBadgesToggle());
    root.append(eventHeader!, eventSettingsBody!);
    root.classList.add("has-tile-head");
    const renderEvents = (): void => {
      renderEventEditor(root);
      sanitizeUnnamedEventSummary(root);
      if (map) offerNewEventInEmptyList(root, map);
    };
    if (typeof MutationObserver === "function") {
      new MutationObserver(() => sanitizeUnnamedEventSummary(root)).observe(root, { childList: true, subtree: true });
    }
    // The event list builds every row and graphic. Give large maps a visible
    // pane before doing that work when the user switches into the event layer.
    const openingLargeList = (map?.events.length ?? 0) >= 100
      && !container.querySelector('[data-testid="palette-event-pane"]');
    let finishOpening: (() => void) | undefined;
    if (openingLargeList && container.isConnected) {
      const loading = el("p", { class: "empty-hint", text: "불러오는 중…", attrs: { role: "status" } });
      root.append(loading);
      finishOpening = (): void => {
        if (!root.isConnected || editorState.get().layer !== "event"
          || (editorState.get().currentMapId ?? store.getCurrent().startMapId) !== mapId) return;
        loading.remove();
        renderEvents();
        applyRovingTabindex(container);
        if (document.activeElement === document.body) restoreFocus(container, focusSnapshot);
      };
    } else renderEvents();
    // 검사 컨트롤(⋯ 오버플로·핀)은 도구막대 행 끝에 있다(tileToolbar.ts) — 사이드바 아래 줄은 비웠다.
    shell.append(root);
    mountPaletteShell(container, shell);
    const rows = root.querySelector<HTMLElement>(".event-list-rows");
    if (rows && eventScrollTop) rows.scrollTop = eventScrollTop;
    applyRovingTabindex(container);
    restoreFocus(container, focusSnapshot);
    if (finishOpening) afterOpeningPaint(root, finishOpening);
    return;
  }

  if (isObjectEditMode(state)) {
    renderObjectPalette(container, focusSnapshot);
    return;
  }

  const previousPaletteScroll = inPlace ? null : readPaletteScroll(container);
  // event 분기 이후 타일 레이어로 좁힌다 (시트/클러스터 API가 lower|upper만 받음).
  const tileLayer: Exclude<Layer, "event"> = state.layer;

  const project = store.getCurrent();
  const mapId = state.currentMapId ?? project.startMapId;
  const map = project.maps[mapId];
  const shell = el("div", {
    class: "panel-section palette-work-shell is-single-surface",
    dataset: { testid: "palette-work-shell" },
  });
  if (!map) {
    shell.append(el("div", { class: "empty-hint", text: "맵을 선택하세요." }));
    mountPaletteShell(container, shell);
    applyRovingTabindex(container);
    restoreFocus(container, focusSnapshot);
    return;
  }
  const tileset = project.tilesets[map.tilesetId];
  if (!tileset) {
    shell.append(el("div", { class: "empty-hint", text: uiLabel("tilesetMissing") }));
    mountPaletteShell(container, shell);
    applyRovingTabindex(container);
    restoreFocus(container, focusSnapshot);
    return;
  }

  if (map.worldmapSource && !map.worldmapSource.tilemap && tileset.family === 'worldmap-kit') {
    const pane = el('div', { class: 'palette-work-pane is-paint', dataset: { testid: 'worldmap-material-upgrade' } });
    pane.style.display = 'flex'; pane.style.flexDirection = 'column';
    appendStandaloneMapHeader(pane, map);
    pane.append(...makeTileSection("타일", tileset, map, []));
    const status = el('p', { class: 'empty-hint', text: '지형과 거점을 재료로 분리하면 붓으로 편집할 수 있습니다.', attrs: { 'aria-live': 'polite' } });
    const button = el('button', { class: 'btn', text: '지형·거점 재료로 바꾸기', attrs: { type: 'button' }, dataset: { testid: 'worldmap-material-upgrade-confirm' } }) as HTMLButtonElement;
    button.onclick = async () => {
      button.disabled = true; status.textContent = '기존 지형을 재료로 분리하고 있습니다…';
      try {
        const [{ getTool }, { applyToolToStore }] = await Promise.all([import('@/editor/tools'), import('@/editor/tools/applyChangesetToStore')]);
        const args = { mapId: map.id, ops: [] };
        await getTool('edit_world_terrain')!.prepare?.(args, store.getCurrent());
        const result = applyToolToStore('edit_world_terrain', args);
        if (!result.ok) throw Error(result.summary);
        toast('지형과 거점을 분리했습니다.', 'ok');
        renderPalettePreservingViewport();
      } catch (error) { status.textContent = error instanceof Error ? error.message : String(error); button.disabled = false; }
    };
    pane.append(status, button); shell.append(pane); mountPaletteShell(container, shell);
    applyRovingTabindex(container); restoreFocus(container, focusSnapshot); return;
  }

  const body = makePaletteSurface({ map, state, tileLayer, tileset, retainedSheet: inPlace ? inPlace.sheet : null });
  let liveShell: Element = shell;
  if (inPlace && body.sheetSlot) {
    swapPaneAroundSheet(inPlace.pane, inPlace.sheet, body.root, body.sheetSlot);
    liveShell = inPlace.shell;
    ensureReliefSidePanel(container);
  } else {
    shell.append(body.root);
    mountPaletteShell(container, shell);
  }
  const palette: HTMLElement | null = body.palette;

  const inputs = paletteRenderInputs();
  if (inputs) renderedPaletteInputs.set(container, { shell: liveShell, inputs });
  if (palette && previousPaletteScroll) restorePaletteScroll(container, palette, previousPaletteScroll);
  applyRovingTabindex(container);
  restoreFocus(container, focusSnapshot);
  if (pendingRevealSelectedTile) {
    pendingRevealSelectedTile = false;
    const tile = state.selectedTile;
    window.requestAnimationFrame(() => revealChipsetTileInPalette(tile));
  }
}

/** 기물 칸 팔레트 — 기물 패널 하나. 사람이 고른 기물을 맵에 놓고, 놓인 기물은 캔버스에서 통째로 고친다. */
let objectPalettePane: ReturnType<typeof createLeftPropsPane> | null = null;

function renderObjectPalette(container: HTMLElement, focusSnapshot: ReturnType<typeof captureFocus>): void {
  const project = store.getCurrent();
  const state = editorState.get();
  const map = project.maps[state.currentMapId ?? project.startMapId];
  objectPalettePane ??= createLeftPropsPane();
  const hasMapSidebar = typeof document !== "undefined" && Boolean(document.querySelector('[data-testid="map-sidebar-section"]'));
  const mapId = map?.id ?? "";
  const headerKey = map && !hasMapSidebar ? `${map.id}|${map.name}` : "";
  const existingShell = Array.from(container.children).find(
    (node): node is HTMLElement => node instanceof HTMLElement && node.dataset.testid === "palette-work-shell",
  ) ?? null;
  const existingPane = existingShell?.firstElementChild instanceof HTMLElement
    && existingShell.firstElementChild.dataset.testid === "palette-work-pane-objects"
    ? existingShell.firstElementChild
    : null;
  if (
    existingShell
    && existingPane
    && objectPalettePane.root.parentElement === existingPane
    && (existingPane.dataset.headerKey ?? "") === headerKey
  ) {
    existingPane.dataset.mapId = mapId;
    ensureReliefSidePanel(container);
    objectPalettePane.show();
    const inputs = paletteRenderInputs();
    if (inputs) renderedPaletteInputs.set(container, { shell: existingShell, inputs });
    return;
  }
  const sameMap = (existingPane?.dataset.mapId ?? "") === mapId;
  const prevScrollTop = sameMap && container.contains(objectPalettePane.root) ? objectPalettePane.root.scrollTop : 0;
  const shell = el("div", {
    class: "panel-section palette-work-shell is-single-surface",
    dataset: { testid: "palette-work-shell" },
  });
  const pane = el("div", {
    class: "palette-work-pane is-objects",
    dataset: { testid: "palette-work-pane-objects", headerKey, mapId },
  });
  if (map) appendStandaloneMapHeader(pane, map);
  pane.append(objectPalettePane.root);
  shell.append(pane);
  mountPaletteShell(container, shell);
  objectPalettePane.show();
  if (prevScrollTop > 0) objectPalettePane.root.scrollTop = prevScrollTop;
  const inputs = paletteRenderInputs();
  if (inputs) renderedPaletteInputs.set(container, { shell, inputs });
  applyRovingTabindex(container);
  restoreFocus(container, focusSnapshot);
}

/** 띠에는 타일 이름만 앞세운다 — 내부 번호(「360 …」)는 사람에게 뜻이 없고 좁은 폭에서 이름을 밀어낸다. */
function selectedTileDisplayName(name: string, index: number): string {
  return name.replace(/^\d+\s+/, "").trim() || `타일 ${index}`;
}

/**
 * 선택 타일 + 타일셋 이름을 한 줄 칩으로 — 구 palette-tileset-badge(별도 줄)를 흡수했다.
 *
 * 칩의 두 글자 조각은 둘 다 **눌리는 것**이다(2026-09-03). 그전에는 ⚙ 만 버튼이고 나머지는
 * 텍스트여서, 버튼처럼 테두리 친 칩에서 타일셋 이름을 눌러도 아무 일이 없었다 — 사용자가
 * "타일 세트를 눌러도 반응이 없다"고 한 그 자리다.
 *  · 타일 이름 → 시트를 그 타일 위치로 스크롤(스포이트와 같은 리빌).
 *  · 타일셋 이름 → 「맵 설정」을 열고 「타일 그림판」 선택에 초점. 타일셋을 바꾸는 집은 그 창
 *    하나이므로(헤더 IA 「한 동작에 집 하나」) 여기서 두 번째 선택기를 만들지 않는다.
 */
function selectedTileStatusKey(
  tileset: TilesetDef,
  map: { readonly id: string; readonly name: string },
  hasTile: boolean,
): string {
  return `${tileset.id}|${tileset.name}|${map.id}|${map.name}|${hasTile ? 1 : 0}`;
}

/**
 * 선택 칩을 DOM 교체 없이 갱신한다. 이 칩을 replaceWith 로 바꾸면 그 삽입·제거가 문서 전체 스타일 재계산
 * (실측 ~2,400개 요소, ~50ms)을 부르지만 텍스트·속성 변경은 0.3ms 다. 타일셋·맵·「타일 있음」 여부가
 * 같을 때만 재사용하고, 아니면 false 를 돌려 호출부가 새로 지어 갈아 끼운다.
 */
function updateSelectedTileStatus(
  chip: HTMLElement,
  selectedTile: number,
  tileset: TilesetDef,
  map: { readonly id: string; readonly name: string },
): boolean {
  const hasTile = selectedTile >= 0 && selectedTile < tileset.count;
  if (chip.dataset.statusKey !== selectedTileStatusKey(tileset, map, hasTile)) return false;
  const labelButton = chip.querySelector<HTMLElement>(".selected-tile-label");
  if (!labelButton) return false;
  const name = hasTile ? quickTileName(tileset, selectedTile) : "";
  const label = !hasTile ? "공백" : selectedTileDisplayName(name, selectedTile);
  if (hasTile) {
    const thumb = chip.querySelector<HTMLElement>(".selected-tile-thumb");
    if (!thumb) return false;
    thumb.setAttribute("style", tilesetTileBackgroundStyle(tileset, selectedTile, 24));
  }
  chip.dataset.selectedTile = String(selectedTile);
  chip.title = `선택 타일: ${label} · 타일셋: ${tileset.name}`;
  // textContent 대입은 자식 노드를 갈아 끼워(삽입·제거) 전체 재계산을 부른다 — 글 노드의 data 만 바꾼다.
  const labelText = labelButton.firstChild;
  if (labelText instanceof Text && labelButton.childNodes.length === 1) labelText.data = label;
  else labelButton.textContent = label;
  labelButton.title = hasTile ? label : "선택된 타일이 없습니다";
  labelButton.setAttribute("aria-label", hasTile ? `선택 타일 ${label} — 팔레트에서 위치 보기` : "선택 타일 없음");
  return true;
}

function makeSelectedTileStatus(
  selectedTile: number,
  tileset: TilesetDef,
  map: { readonly id: string; readonly name: string },
): HTMLElement {
  const hasTile = selectedTile >= 0 && selectedTile < tileset.count;
  // 기본 타일 그림판 라벨(tileDisplayLabelForIndex)은 이미 "360 흙길 중심"처럼 번호로 시작 — 번호 중복 표기를 막는다.
  const name = hasTile ? quickTileName(tileset, selectedTile) : "";
  const label = !hasTile ? "공백" : selectedTileDisplayName(name, selectedTile);
  const chip = el("div", {
    class: "selected-tile-status",
    attrs: { title: `선택 타일: ${label} · 타일셋: ${tileset.name}` },
    dataset: {
      testid: "selected-tile-status",
      // 제자리 갱신(updateSelectedTileStatus)이 같은 칩을 재사용해도 되는지 가르는 열쇠와, 클릭이 읽는 현재 값.
      statusKey: selectedTileStatusKey(tileset, map, hasTile),
      selectedTile: String(selectedTile),
    },
  });
  if (hasTile) {
    chip.append(
      el("span", {
        class: "selected-tile-thumb",
        // 24px — 칩 높이(34px)에 맞춘 미리보기. CSS 의 .selected-tile-thumb 치수와 같아야 한다.
        attrs: { "aria-hidden": "true", style: tilesetTileBackgroundStyle(tileset, selectedTile, 24) },
      })
    );
  }
  const names = el("span", { class: "selected-tile-names" });
  chip.append(names);
  names.append(
    el("button", {
      class: "selected-tile-label",
      text: label,
      attrs: {
        type: "button",
        // 좁은 칩에서 이름이 … 로 잘리므로 title 은 전체 이름이다 — 동작 설명은 aria-label 이 말한다(2026-10-21 UI 감사 02-leftdock-06).
        title: hasTile ? label : "선택된 타일이 없습니다",
        "aria-label": hasTile ? `선택 타일 ${label} — 팔레트에서 위치 보기` : "선택 타일 없음",
      },
      dataset: { testid: "selected-tile-reveal" },
      on: { click: () => { if (hasTile) revealPaletteTileFromMap(Number(chip.dataset.selectedTile)); } },
    })
  );
  // 속성 진입 — 예전 「속성」 탭의 자리. 창으로 열어 팔레트 높이를 건드리지 않는다.
  chip.append(
    el("button", {
      class: "selected-tile-props-button",
      children: [makeSvgIcon("gear")],
      attrs: {
        type: "button",
        title: hasTile ? "타일 속성 (통행 · 지면 종류)" : "타일을 먼저 고르세요",
        "aria-label": "타일 속성 열기",
      },
      dataset: { testid: "selected-tile-props-open" },
      on: { click: () => openTilePropsDialog(Number(chip.dataset.selectedTile), tileset) },
    })
  );
  return chip;
}

/**
 * 맵 트리가 같은 열에 늘 떠 있으면(왼쪽 열의 「맵」 섹션) 팔레트 머리의 맵 고르기는 같은 일을 두 번 한다 — 그리지 않는다.
 * 트리 없이 팔레트만 붙은 곳(맵 도크 `left-map-root` 나 단독 팔레트)에서는 예전 맵 머리가 남는다.
 */
function appendStandaloneMapHeader(root: HTMLElement, map: GameMap): void {
  if (typeof document !== "undefined" && document.querySelector('[data-testid="map-sidebar-section"]')) return;
  root.append(makeSidebarMapHeader(map, renderPalettePreservingViewport));
}

/**
 * 「타일 · 타일셋」 머리와 접힌 「붓 설정」. 그리기 도구 줄·붓 크기·모양·이웃 연결·구조 보조·선택 타일·붓 보조는
 * 처음 쓰는 사람에게 필요 없는 조절이라 접어 둔다(펼침 상태는 기억한다). 접혀도 DOM 에 남아 단축키·⌘K·제자리 갱신이 그대로 닿는다.
 */
function makeTileSection(label: string, tileset: TilesetDef | undefined, map: GameMap | undefined, settings: readonly HTMLElement[]): HTMLElement[] {
  const body = el("div", {
    class: "tile-brush-settings",
    attrs: { id: BRUSH_SETTINGS_ID, role: "region", "aria-label": "붓 설정" },
    dataset: { testid: "palette-brush-settings" },
    children: [...settings],
  });
  const open = isBrushSettingsOpen();
  body.hidden = !open;
  const toggle = el("button", {
    class: "tile-section-settings",
    attrs: { type: "button", "aria-expanded": String(open), "aria-controls": BRUSH_SETTINGS_ID, title: "붓 설정 — 도구·크기·모양·이웃 연결" },
    dataset: { testid: "palette-brush-settings-toggle" },
    children: [el("span", { text: "붓 설정" }), el("span", { class: "tile-section-chevron", attrs: { "aria-hidden": "true" }, text: "▾" })],
    on: { click: () => setBrushSettingsOpen(!isBrushSettingsOpen()) },
  });
  if (settings.length === 0) toggle.hidden = true;
  const title = el("div", { class: "tile-section-title", children: [el("span", { text: label })] });
  if (tileset && map) {
    title.append(
      el("span", { class: "tile-section-dot", attrs: { "aria-hidden": "true" }, text: "·" }),
      el("button", {
        class: "tile-section-tileset",
        text: tileset.name,
        attrs: { type: "button", title: tileset.name, "aria-label": `타일 그림판 ${tileset.name} — 맵 설정에서 바꾸기`, translate: "no" },
        dataset: { testid: "palette-tileset-name" },
        on: { click: () => openMapPropertiesDialog(map.id, map.name, { focus: "tileset" }) },
      }),
    );
  }
  const header = el("div", { class: "tile-section-head", dataset: { testid: "tile-section-header" }, children: [title, toggle] });
  return [header, body];
}

let activePortalToggleButton: HTMLButtonElement | null = null;
let portalToggleSubscribed = false;

function syncPortalToggleButton(button: HTMLButtonElement, shown: boolean): void {
  button.classList.toggle("is-active", shown);
  button.setAttribute("aria-pressed", String(shown));
  button.title = shown
    ? "포털 배지 숨기기 — 맵 위 이동 이벤트 바로가기 배지를 끕니다"
    : "포털 배지 보기 — 맵 위 이동 이벤트 바로가기 배지를 켭니다";
}

function makeEventPortalBadgesToggle(): HTMLButtonElement {
  const button = el("button", {
    class: "tile-section-settings tile-section-portal-toggle",
    attrs: {
      type: "button",
      "aria-label": "포털 배지 보이기/숨기기",
    },
    dataset: { testid: "event-portal-badges-toggle" },
    children: [
      el("span", { class: "tile-section-portal-toggle-arrow", text: "⇢", attrs: { "aria-hidden": "true" } }),
      el("span", { text: "포털 배지" }),
    ],
    on: { click: () => { toggleCanvasPortalBadges(); } },
  }) as HTMLButtonElement;
  syncPortalToggleButton(button, isCanvasPortalBadgesShown());
  activePortalToggleButton = button;
  if (!portalToggleSubscribed) {
    portalToggleSubscribed = true;
    editorState.subscribe((state) => {
      if (activePortalToggleButton?.isConnected) {
        syncPortalToggleButton(activePortalToggleButton, state.showPortalBadges);
      }
    });
  }
  return button;
}

/**
 * 머리의 「찾기 ▾」와 그 아래 접힌 칸. 붓 설정·타일셋 바꾸기·옛 분류 셀렉트는 여기 둔다.
 * 브러시·낱장 탭과 검색은 접지 않고 머리 바로 아래에 둔다.
 * 접혀도 DOM 에 남아 제자리 필터 갱신(refreshPaletteFilter)과 키보드가 그대로 닿는다.
 */
function plainPaletteHeader(head: HTMLElement, tilesetName: string, filters: HTMLElement): void {
  head.classList.add("is-plain");
  const toggle = head.querySelector<HTMLElement>('[data-testid="palette-view-filters-toggle"]');
  if (toggle) toggle.hidden = !isRawPaletteSheetOpen();
  if (isRawPaletteSheetOpen()) filters.hidden = false;
  head.querySelector(".tile-section-dot")?.remove();
  const visibleName = head.querySelector<HTMLElement>(".tile-section-tileset.is-label");
  if (visibleName) visibleName.textContent = shortTilesetHeading(tilesetName);
  // 「찾기」는 목업에 없다. 그 칸에 넣어 둔 붓 설정만 머리로 돌려 다시 열 수 있게 한다.
  const settingsToggle = filters.querySelector<HTMLElement>('[data-testid="palette-brush-settings-toggle"]');
  if (settingsToggle) head.append(settingsToggle);
  const tilesetButton = filters.querySelector<HTMLButtonElement>('[data-testid="palette-tileset-name"]');
  if (tilesetButton && visibleName) {
    visibleName.setAttribute("role", "button");
    visibleName.tabIndex = 0;
    visibleName.addEventListener("click", () => tilesetButton.click());
    visibleName.addEventListener("keydown", (event: KeyboardEvent) => {
      if (event.key !== "Enter" && event.key !== " ") return;
      event.preventDefault();
      tilesetButton.click();
    });
  }
}

function shortTilesetHeading(name: string): string {
  return name.replace(/\s*\([^)]*\)\s*/gu, " ").replace(/\s*도시\s*$/u, "").replace(/\s+/g, " ").trim();
}

function attachPaletteFilters(head: HTMLElement, label: string): HTMLElement {
  const open = isPaletteFiltersOpen();
  const body = el("div", {
    class: "tile-view-filters",
    attrs: { id: "tile-view-filters", role: "region", "aria-label": "타일 보기와 찾기" },
    dataset: { testid: "palette-view-filters" },
  });
  body.hidden = !open;
  const toggle = el("button", {
    class: "tile-section-settings tile-section-filter",
    attrs: { type: "button", "aria-expanded": String(open), "aria-controls": "tile-view-filters", title: "타일 보기·찾기·분류" },
    dataset: { testid: "palette-view-filters-toggle" },
    children: [el("span", { text: label }), el("span", { class: "tile-section-chevron", attrs: { "aria-hidden": "true" }, text: "▾" })],
    on: { click: () => setPaletteFiltersOpen(!isPaletteFiltersOpen()) },
  });
  // 머리는 한 줄 「타일 · 타일셋   전체 ▾」 — 「붓 설정」 단추는 이 칸의 첫 줄로 내린다.
  const settingsToggle = head.querySelector<HTMLElement>('[data-testid="palette-brush-settings-toggle"]');
  if (settingsToggle) body.append(settingsToggle);
  // 버튼 줄이기 2회차: 머리의 타일셋 이름은 글자로만 두고, 맵 설정을 여는 단추는 이 칸 안으로 내린다 — 머리 단추는 「전체 ▾」 하나다.
  const tilesetButton = head.querySelector<HTMLElement>('[data-testid="palette-tileset-name"]');
  if (tilesetButton?.parentElement) {
    tilesetButton.parentElement.insertBefore(el("span", {
      class: "tile-section-tileset is-label",
      text: tilesetButton.textContent ?? "",
      attrs: { translate: "no", title: tilesetButton.getAttribute("title") ?? "" },
    }), tilesetButton);
    body.append(tilesetButton);
  }
  head.append(toggle);
  return body;
}

/** 이벤트 요약 카드가 이름 없는 이벤트에 원시 UUID(ev_…)를 그대로 노출하지 않도록 보정한다. */
function sanitizeUnnamedEventSummary(root: HTMLElement): void {
  const launch = root.querySelector<HTMLElement>('[data-testid="event-editor-launch"]');
  if (!launch) return;
  const title = launch.querySelector<HTMLElement>(".event-editor-launch-title");
  const eventId = launch.dataset.eventId ?? "";
  if (title && eventId && title.textContent?.trim() === eventId) {
    title.textContent = "이름 없는 이벤트";
  }
}

/** 빈 이벤트 목록에는 안내 글만 두지 않고 바로 만드는 단추를 둔다(맵 가운데에서 가장 가까운 빈 칸). */
function offerNewEventInEmptyList(root: HTMLElement, map: GameMap): void {
  const empty = root.querySelector<HTMLElement>(".event-list-empty");
  if (!empty || empty.querySelector("[data-testid=event-list-new]")) return;
  empty.append(el("button", {
    class: "btn primary event-list-new",
    text: "새 이벤트",
    attrs: { type: "button", title: "맵 가운데 빈 칸에 새 이벤트를 만들고 편집 창을 엽니다." },
    dataset: { testid: "event-list-new" },
    on: { click: () => {
      const cell = freeEventCell(map);
      if (cell) openNewEventEditorModal(map.id, cell.x, cell.y);
    } },
  }));
}

function freeEventCell(map: GameMap): { x: number; y: number } | null {
  const taken = new Set(map.events.map((event) => `${event.x},${event.y}`));
  const cx = Math.floor(map.width / 2);
  const cy = Math.floor(map.height / 2);
  for (let radius = 0; radius < Math.max(map.width, map.height); radius += 1) {
    for (let y = cy - radius; y <= cy + radius; y += 1) {
      for (let x = cx - radius; x <= cx + radius; x += 1) {
        if (x < 0 || y < 0 || x >= map.width || y >= map.height) continue;
        if (!taken.has(`${x},${y}`)) return { x, y };
      }
    }
  }
  return null;
}

/**
 * A single task: map/layers, tools/options, search, growing sheet, selected tile,
 * then utilities. Auxiliary work opens without taking height from the sheet.
 */
function makePaletteSurface(input: {
  readonly map: GameMap;
  readonly state: ReturnType<typeof editorState.get>;
  readonly tileLayer: Exclude<Layer, "event">;
  readonly tileset: TilesetDef;
  readonly retainedSheet: HTMLElement | null;
}): { readonly root: HTMLElement; readonly palette: HTMLElement; readonly sheetSlot: Node | null } {
  const { map, state, tileLayer, tileset, retainedSheet } = input;
  const root = el("div", {
    class: "palette-work-pane is-paint",
    dataset: { testid: "palette-work-pane-paint" },
  });

  const model = { map, rerender: renderPalettePreservingViewport, state, tileset };
  appendStandaloneMapHeader(root, map);
  const toolbar = makeTileToolbar({ ...model, refreshChrome: refreshPaletteChrome });
  const assist = makeBrushAssistSection(map.id, state, tileset);
  const options = el('div', { class: 'sidebar-paint-options' });
  options.append(makeTileBrushControls(state, renderPalettePreservingViewport));
  if (state.tool === 'paint' && !state.activePaletteStamp) options.append(makePaintShapeSelect(model));
  if (assist.modeRow && !hasWorldmapBrushes(tileset)) options.append(assist.modeRow);
  // 구조 보조는 이웃 연결과 나란히 보인다 — 두 계약이 따로 있다는 사실 자체가 UI 정보다.
  if (assist.clusterRow && !hasWorldmapBrushes(tileset)) options.append(assist.clusterRow);
  const [sectionHead, settings] = makeTileSection("타일", tileset, map, [toolbar, options]);
  root.append(sectionHead!, settings!);
  root.classList.add("has-tile-head");
  const settingsTail = (): void => {
    settings!.append(makeSelectedTileStatus(state.selectedTile, tileset, map));
    appendPaletteUtilities(settings!, tileset, state, assist.section);
  };
  if(hasWorldmapBrushes(tileset)) {
    const palette=makeWorldmapBrushShelf(tileset,tileLayer,state.selectedTile,selectPaletteTile,renderPalettePreservingViewport);
    palette.dataset.testid='tile-palette';palette.dataset.retainKey=paintSheetRetainKey(tileset,tileLayer);
    root.append(palette);settingsTail();return{root,palette,sheetSlot:null};
  }
  if (usesMaterialGrid(tileset) && tileLayer === 'upper' && tileset.structureKits?.length) {
    const palette = makeStructureKitShelf({ tileset, title: '거점 · 전체 아이콘', activeKitId: state.activePaletteStamp?.kitId ?? null,
      rerender: renderPalettePreservingViewport })!;
    palette.dataset.testid = 'tile-palette';
    palette.dataset.retainKey = paintSheetRetainKey(tileset, tileLayer);
    root.append(palette);
    settingsTail();
    return { root, palette, sheetSlot: null };
  }
  const smart = paletteHasSmartCatalog(tileset);
  const smartView = smart ? currentPaletteView(tileset) : "tiles";
  const filterLabel = smart
    ? "찾기"
    : TILE_CATEGORIES.find((category) => category.id === activeTileCategory)?.label ?? "전체";
  const filters = attachPaletteFilters(sectionHead!, filterLabel);
  root.insertBefore(filters, settings!);
  if (smart && sectionHead) plainPaletteHeader(sectionHead, tileset.name, filters);
  const rerenderPalette = (): void => {
    if (tileSearchRenderTimer !== null) {
      clearTimeout(tileSearchRenderTimer);
      tileSearchRenderTimer = null;
    }
    resetChipsetScroll = true;
    renderPalettePreservingViewport();
  };
  if (smart && smartView === "tiles") {
    root.append(makePaletteContextChrome(tileset, rerenderPalette));
    root.classList.add("has-context-head");
  }
  if (smart && smartView !== "tiles") {
    const catalogBody = makePaletteSmartBody(
      tileset,
      renderPalettePreservingViewport,
      selectPaletteTile,
      syncMountedSmartPaletteSelection,
    );
    root.append(catalogBody);
    if (catalogBody.querySelector(".palette-context-head")) root.classList.add("has-context-head");
    settingsTail();
    const scrollBody = catalogBody.querySelector<HTMLElement>('[data-testid="palette-smart-body"]') ?? catalogBody;
    return { root, palette: scrollBody, sheetSlot: null };
  }
  if (smart && smartView === "tiles" && !isRawPaletteSheetOpen()) {
    root.append(makePaletteAdvancedBrowser(tileset, renderPalettePreservingViewport, selectPaletteTile));
  }
  if (smart && smartView === "tiles" && isRawPaletteSheetOpen()) {
    root.append(el("button", {
      class: "palette-raw-toggle",
      text: "이름 있는 타일",
      attrs: { type: "button" },
      dataset: { testid: "palette-named-tiles-toggle" },
      on: { click: () => { setRawPaletteSheetOpen(false); rerenderPalette(); } },
    }));
  }
  const visibleTiles = sheetDimSet(tileset);
  filters.append(makePaletteFilterBar(tileset, tileLayer, state.selectedTile));
  const emptyHint = makePaletteEmptyHint(tileLayer);

  const palette = retainedSheet ?? (usesSourceSheet(tileset)
    ? makeCustomPalette({
        onCreatePaletteStamp: selectPaletteStamp,
        layer: tileLayer,
        onSelectTile: selectPaletteTile,
        selectedTile: state.selectedTile,
        tileset,
        emptyHint,
        visibleTiles,
      })
    : makeGridPalette({
        // 기본 리플로우 팔레트도 사각 드래그 = Combo Brush (OPRN-OUT-022).
        // 예전에는 이 게 커스텀 아틀라스에만 있어 기본 칩셋 사용자는 조합을 만들 수 없었다.
        onCreatePaletteStamp: selectPaletteStamp,
        layer: tileLayer,
        onSelectTile: selectPaletteTile,
        selectedTile: state.selectedTile,
        tileset,
        emptyHint,
        visibleTiles,
      }));
  palette.dataset.retainKey = paintSheetRetainKey(tileset, tileLayer);
  // 탭의 aria-controls. 이름 있는 묶음이 보일 때는 그 본문이 id 를 갖고, 칸 격자를 연 때만 시트가 가진다.
  // 시트를 남겨 두면 숨은 판이 같은 id 를 계속 쥐어 탭이 숨은 판을 가리킨다.
  if (smart && isRawPaletteSheetOpen()) palette.id = PALETTE_SMART_PANEL_ID;
  else if (palette.id === PALETTE_SMART_PANEL_ID) palette.removeAttribute("id");
  if (retainedSheet) {
    // 살린 판은 칸을 다시 짓지 않는다 — 그림(이식 베이크)과 필터·선택만 제자리에서 맞춘다.
    applyPaletteSheetImage(palette, tilesetImageUrl(tileset));
    if (usesSourceSheet(tileset)) setCustomPaletteFilter(palette, visibleTiles, state.selectedTile);
    const displayTile = usesSourceSheet(tileset) ? state.selectedTile : gridPaletteDisplayTile(tileset, state.selectedTile);
    movePaletteActiveCell(palette, displayTile);
  }
  if (usesSourceSheet(tileset)) palette.dataset.sheetZoom = String(sheetZoom);
  if (showQuickTileNumbers) palette.classList.add("show-index");
  else palette.classList.remove("show-index");
  // 낱장 탭의 기본은 이름 있는 묶음이다. 칸 격자는 DOM 에 남겨 두되 높이를 주지 않는다.
  if (smart && smartView === "tiles" && !isRawPaletteSheetOpen()) palette.classList.add("palette-raw-sheet");
  else palette.classList.remove("palette-raw-sheet");
  installPaletteTileContextMenu(root, tileset, selectPaletteTile, renderPalettePreservingViewport);
  // 살린 시트는 제자리에 두므로 새 판에는 자리표시자만 둔다(swapPaneAroundSheet 가 앞뒤를 시트 둘레로 옮긴다).
  const sheetSlot: Node | null = retainedSheet ? document.createComment("palette-sheet-slot") : null;
  root.append(sheetSlot ?? palette);
  settingsTail();

  return { root, palette, sheetSlot };
}

/**
 * 붓 보조 · 조합 · 내 구조물. 지형/프리팹 탭과 개별 타일 탭이 같은 줄을 쓴다.
 * 구조 킷 선반은 접혀 있고, 캔버스는 열릴 때만 만든다(버들항 725킷).
 */
function appendPaletteUtilities(
  root: HTMLElement,
  tileset: TilesetDef,
  state: ReturnType<typeof editorState.get>,
  assistSection?: HTMLElement,
): void {
  const utilities = el("div", { class: "sidebar-utilities" });
  if (assistSection) utilities.append(assistSection);
  if (comboBrushShelfEntries(tileset).length > 0) utilities.append(makeSidebarSurface({ id: "combos", label: "조합", triggerId: "sidebar-combo-brushes",
    rerender: renderPalettePreservingViewport,
    body: () => makeComboBrushShelf({ rerender: renderPalettePreservingViewport, tileset })! }));
  if (tileset.structureKits?.some((kit) => kit.kind === "section")) utilities.append(makeSidebarSurface({ id: "kits", label: "내 구조물", triggerId: "sidebar-structure-kits",
    rerender: renderPalettePreservingViewport,
    body: () => makeStructureKitShelf({
      tileset,
      title: "",
      activeKitId: state.activePaletteStamp?.kitId ?? null,
      rerender: renderPalettePreservingViewport,
    })! }));
  root.append(utilities);
}

/**
 * 검색 + 카테고리 한 줄. 예전 「찾기」 탭의 알맹이지만 별개 그리드를 만들지 않고
 * 위의 팔레트 하나를 필터링한다 — 같은 타일 그림판을 두 방식으로 보여주지 않는다.
 */
function makePaletteFilterBar(
  tileset: TilesetDef,
  tileLayer: Exclude<Layer, "event">,
  selectedTile: number,
): HTMLElement {
  const bar = el("div", {
    class: "palette-filter-bar",
    dataset: { testid: "palette-filter-bar" },
  });

  const search = el("input", {
    class: "tile-search-input",
    attrs: {
      type: "search",
      placeholder: "번호·이름·태그로 타일 찾기",
      "aria-label": "타일 찾기",
    },
    value: tileSearchQuery,
    dataset: { testid: "tile-search-input" },
    on: {
      input: (event) => {
        const target = event.currentTarget;
        if (!(target instanceof HTMLInputElement)) return;
        tileSearchQuery = target.value;
        // 글자마다 시트를 다시 짓지 않는다 — 한 번에 60~130ms(2026-09-26 실측)라 빠르게 치면 입력이 밀렸다.
        if (tileSearchRenderTimer !== null) clearTimeout(tileSearchRenderTimer);
        tileSearchRenderTimer = setTimeout(() => {
          tileSearchRenderTimer = null;
          refreshPaletteFilter();
        }, TILE_SEARCH_RENDER_DELAY_MS);
      },
    },
  });
  const numberToggle = el("button", {
    class: "btn tile-number-toggle" + (showQuickTileNumbers ? " active" : ""),
    text: "#",
    attrs: {
      type: "button",
      title: showQuickTileNumbers ? "타일 번호 숨기기 — 칸마다 붙은 번호를 감춥니다" : "타일 번호 보이기 — 칸마다 타일 번호를 겹쳐 보입니다",
      "aria-pressed": String(showQuickTileNumbers),
      "aria-label": "타일 번호 표시",
    },
    dataset: { testid: "tile-number-toggle" },
    on: {
      click: () => {
        showQuickTileNumbers = !showQuickTileNumbers;
        renderPalettePreservingViewport();
      },
    },
  });
  const categorySelect = el("select", {
    class: "tile-category-select", attrs: { "aria-label": "타일 분류" }, dataset: { testid: "tile-category-select" },
    on: { change: event => {
      if (!(event.currentTarget instanceof HTMLSelectElement)) return;
      const value = event.currentTarget.value;
      const category = TILE_CATEGORIES.find(item => item.id === value);
      if (category) activeTileCategory = category.id;
      refreshPaletteFilter();
    } },
  });
  for (const category of TILE_CATEGORIES) {
    // 분류 이름 옆에 **실제로 보일 칸 수**를 붙인다. 셀렉트를 열기 전에 무엇이 비어 있는지
    // 알 수 있어야 한다 — 덧그림 레이어의 지형/물은 이 수가 0이고, 그때 고르면 빈 시트를 본다.
    const count = paletteMatchCount(tileset, tileLayer, selectedTile, categoryVisibleTileSet(tileset, category.id));
    categorySelect.append(el("option", { value: category.id, text: `${category.label} (${count})` }));
  }
  categorySelect.value = activeTileCategory;
  const zoomSelect = usesSourceSheet(tileset) ? el("select", {
    class: "tile-sheet-zoom",
    attrs: { "aria-label": "확대", title: "시트 칸 확대 — 크게 보면 여러 칸짜리 구조를 알아보기 쉽습니다" },
    dataset: { testid: "tile-sheet-zoom" },
    on: { change: (event) => {
      if (!(event.currentTarget instanceof HTMLSelectElement)) return;
      const value = Number(event.currentTarget.value);
      if (value === 1 || value === 2 || value === 3) sheetZoom = value;
      renderPalettePreservingViewport();
    } },
  }) as HTMLSelectElement : null;
  if (zoomSelect) {
    for (const zoom of [1, 2, 3] as const) zoomSelect.append(el("option", { value: String(zoom), text: `${zoom}배` }));
    zoomSelect.value = String(sheetZoom);
  }
  bar.append(el("div", { class: "palette-filter-search-row", children: [search, categorySelect, numberToggle, ...(zoomSelect ? [zoomSelect] : [])] }));

  const status = makePaletteFilterStatus(tileset, tileLayer, selectedTile);
  if (status) bar.append(status);
  syncTileSearchResults(bar, tileset);
  return bar;
}

/** 필터 결과 줄(「N칸 표시」+ 해제 버튼). 필터가 없으면 null. 분류 수를 다시 세지 않으려고 바와 따로 만든다. */
function makePaletteFilterStatus(
  tileset: TilesetDef,
  tileLayer: Exclude<Layer, "event">,
  selectedTile: number,
  visibleTiles: ReadonlySet<number> | null = filteredTileIdSet(tileset),
): HTMLElement | null {
  if (!isFilterActive()) return null;
  // 개수는 **팔레트가 실제로 그리는 칸**을 센다(아래 paletteMatchCount 참고). 예전에는
  // 타일셋 인덱스 일치 수를 세서 표기가 화면과 갈라졌다.
  const matched = paletteMatchCount(tileset, tileLayer, selectedTile, visibleTiles);
  return (
    el("div", {
      class: "palette-filter-status",
      dataset: { testid: "palette-filter-status" },
      children: [
        el("span", { text: `${matched}칸 표시` }),
        el("button", {
          class: "btn btn-mini palette-filter-clear",
          text: "필터 해제",
          attrs: { type: "button", title: "검색어와 분류 필터를 지운다" },
          dataset: { testid: "palette-filter-clear" },
          on: {
            click: () => {
              tileSearchQuery = "";
              activeTileCategory = "all";
              refreshPaletteFilter();
              document.querySelector<HTMLElement>('[data-testid="tile-search-input"]')?.focus();
            },
          },
        }),
      ],
    })
  );
}

/**
 * Connection state stays beside the active brush; reference strips open in a
 * bounded auxiliary surface, never reducing the tile viewport.
 */
function makeBrushAssistSection(
  mapId: string,
  state: ReturnType<typeof editorState.get>,
  tileset: TilesetDef
): { readonly clusterRow: HTMLElement | null; readonly modeRow: HTMLElement | null; readonly section: HTMLElement } {
  const model = {
    autoConnectMode: state.autoConnectMode,
    clusterAssistMode: state.clusterAssistMode,
    mapId,
    onSelectTile: selectPaletteTile,
    rerender: renderPalettePreservingViewport,
    selectedTile: state.selectedTile,
    tileset,
  };
  const { modeRow, clusterRow } = makeTileBrushAssistControls(model);
  const section = makeSidebarSurface({ id: 'assist', label: '붓 보조', triggerId: 'palette-brush-assist-toggle',
    rerender: renderPalettePreservingViewport, body: () => makeTileBrushAssistPanel(model, false) });
  return { clusterRow, modeRow, section };
}

// makeTilePropsSection 은 삭제됨 — src/editor/panels/tilePropsDialog.ts 의 창으로 대체.
// 인라인 접이식으로 시도했다가 실측에서 되돌렸다(팔레트 273px → 2px). 이유는 그 파일 헤더에.

function renderCurrentPalette(): void {
  const root = document.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
  if (root) renderTilePalette(root);
}

/**
 * 검색어·분류만 바뀐 경우 — 도구줄·붓 보조·구조 킷 선반을 다시 짓지 않고 시트의 흐림과 「N칸 표시」 줄만 맞춘다.
 * 실측(버들항 23,936칸): 전체 다시 그리기 600~770ms 중 선반·보조 패널 재구성이 350ms 였다.
 * 커스텀 아틀라스가 제자리에 살아 있을 때만 쓰고, 아니면 전체 경로로 돌아간다.
 */
function refreshPaletteFilter(): void {
  const root = document.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
  const pane = root?.querySelector<HTMLElement>('[data-testid="palette-work-pane-paint"]');
  const sheet = pane?.querySelector<HTMLElement>('[data-testid="tile-palette"]');
  const bar = pane?.querySelector<HTMLElement>('[data-testid="palette-filter-bar"]');
  const state = editorState.get();
  const project = store.getCurrent();
  const map = project.maps[currentMapId()];
  const tileset = map ? project.tilesets[map.tilesetId] : undefined;
  if (!root || !pane || !sheet || !bar || !tileset || state.layer === "event"
    || !usesSourceSheet(tileset)
    || sheet.dataset.retainKey !== paintSheetRetainKey(tileset, state.layer)) {
    renderPalettePreservingViewport();
    return;
  }
  const visibleTiles = filteredTileIdSet(tileset);
  if (!setCustomPaletteFilter(sheet, sheetDimSet(tileset), state.selectedTile)) {
    renderPalettePreservingViewport();
    return;
  }
  const searchInput = bar.querySelector<HTMLInputElement>('[data-testid="tile-search-input"]');
  if (searchInput && searchInput.value !== tileSearchQuery) searchInput.value = tileSearchQuery;
  const select = bar.querySelector<HTMLSelectElement>('[data-testid="tile-category-select"]');
  if (select) select.value = activeTileCategory;
  bar.querySelector('[data-testid="palette-filter-status"]')?.remove();
  const status = makePaletteFilterStatus(tileset, state.layer, state.selectedTile, visibleTiles);
  if (status) bar.append(status);
  syncTileSearchResults(bar, tileset);
}

function renderPalettePreservingViewport(): void {
  preservePaletteViewport(renderCurrentPalette);
}

/** 도구줄 배지·되돌리기만 다시 그린다. 보조 창이 열려 있거나 자리가 없으면 전체로 돌아간다. */
function refreshPaletteChrome(): void {
  if (!syncMountedPaletteToolPick()) renderPalettePreservingViewport();
}



// combined_town 전용 정적 테이블(describeChipsetTile)을 다른 칩셋에 쓰면 오답 —
// 비기본 타일 그림판(실내 등)은 프로젝트 tileMeta 라벨을 쓴다. (2026-07-12 라벨 통일 라운드)
function quickTileName(tileset: TilesetDef, index: number): string {
  if (isDefaultTilesetTexture(tileset)) return tileDisplayLabelForIndex(index);
  return tileset.tileMeta?.[index]?.label?.trim() || `타일 ${index}`;
}

/** 검색어나 분류 필터가 실제로 걸려 있는가. 아니면 팔레트를 건드리지 않는다. */
function isFilterActive(): boolean {
  return tileSearchQuery.trim().length > 0 || activeTileCategory !== "all";
}

/**
 * 필터 결과를 Set 으로 — 팔레트가 칸마다 조회하므로 배열 순회는 O(n²)가 된다.
 * 필터가 없으면 `null` 을 돌려 팔레트가 전량 노출 경로를 타게 한다.
 */
const TILE_SEARCH_RESULT_CAP = 40;

function filteredTileIdSet(tileset: TilesetDef): ReadonlySet<number> | null {
  if (!isFilterActive()) return null;
  return new Set(filteredTileIndexes(tileset));
}

/** 글자 검색은 시트를 흐리지 않는다. 분류만 걸렸을 때 흐린다. */
function sheetDimSet(tileset: TilesetDef): ReadonlySet<number> | null {
  if (tileSearchQuery.trim().length > 0) return null;
  return filteredTileIdSet(tileset);
}

function syncTileSearchResults(bar: HTMLElement, tileset: TilesetDef): void {
  bar.querySelector('[data-testid="tile-search-results"]')?.remove();
  const query = tileSearchQuery.trim();
  if (!query) return;
  const matches = filteredTileIndexes(tileset);
  const shown = matches.slice(0, TILE_SEARCH_RESULT_CAP);
  const list = el("div", {
    class: "tile-search-results",
    dataset: { testid: "tile-search-results" },
    children: [
      el("p", {
        class: "tile-search-results-count",
        text: matches.length === 0
          ? "맞는 타일이 없습니다."
          : shown.length < matches.length
            ? `${matches.length}칸 중 ${shown.length}칸`
            : `${matches.length}칸`,
      }),
      ...shown.map((index) => el("button", {
        class: "tile-search-result",
        attrs: { type: "button" },
        dataset: { testid: `tile-search-result-${index}` },
        text: `${quickTileName(tileset, index)} · ${index}`,
        on: { click: () => {
          selectPaletteTile(index);
          revealChipsetTileInPalette(index);
        } },
      })),
    ],
  });
  bar.append(list);
}

/**
 * 분류 하나만 걸었을 때의 타일 집합 — 셀렉트의 「지형 (42)」 같은 수를 내는 데 쓴다.
 * 검색어는 섞지 않는다: 분류 옆의 수는 분류의 크기이지 현재 검색의 크기가 아니다.
 */
function categoryVisibleTileSet(tileset: TilesetDef, category: TileCategoryId): ReadonlySet<number> {
  if (category === "all") return new Set(Array.from({ length: tileset.count }, (_, index) => index));
  return new Set(filterTileIndexes(tileset, { category, query: "", recent: recentTilesView() }));
}

/**
 * 지금 조건에 맞는 칸이 몇 개인가 — **팔레트 종류에 따라 답이 다르다.**
 *
 * · 기본 리플로우 팔레트: 안 맞는 칸을 아예 안 그린다. 그래서 그리는 수는
 *   gridPaletteVisibleCount(오토타일 대표 축약 · 변형 숨김 · 레이어 가시성 반영)다.
 * · 커스텀 아틀라스: 화면은 6열로 세로 리플로우하지만 원본 셀을 **하나도 숨기지 않고**
 *   안 맞는 것만 흐리게 한다. 그래서 화면에 있는 칸은 언제나 전량이고, 셀 수 있는 것은
 *   "맞는 칸"의 수다. 이 둘을 한 함수로 뭉치면 커스텀 아틀라스에서 0이라고 말하게 된다.
 */
function paletteMatchCount(
  tileset: TilesetDef,
  tileLayer: Exclude<Layer, "event">,
  selectedTile: number,
  visibleTiles: ReadonlySet<number> | null,
): number {
  if (usesSourceSheet(tileset)) return visibleTiles ? visibleTiles.size : tileset.count;
  return gridPaletteVisibleCount({ layer: tileLayer, selectedTile, tileset, visibleTiles });
}

/**
 * 빈 시트의 안내 문장. 「조건에 맞는 타일이 없습니다」 만으로는 **무엇을 풀어야 하는지**
 * 알 수 없다 — 실측: 덧그림 레이어에서 「지형」을 고르면 0칸인데, 그 사실은 어느 칩이
 * 원인인지 말해 주지 않았다. 레이어를 아는 이 함수가 원인을 짚는다.
 */
function makePaletteEmptyHint(tileLayer: Exclude<Layer, "event">): string | undefined {
  const layerLabel = tileLayer === "upper" ? "상위" : "바닥";
  // 「지형」·「물」은 하위 레이어 전용 판정이다(tileMatchesCategory). 그 레이어가 아니면
  // 분류 자체가 0칸을 낳으므로, 검색어를 지우는 것으로는 풀리지 않는다는 걸 말해 준다.
  if (tileLayer === "upper" && (activeTileCategory === "terrain" || activeTileCategory === "water")) {
    return `「${activeTileCategory === "terrain" ? "지형" : "물"}」 분류는 바닥 레이어 전용입니다. ` +
      `바닥 레이어로 바꾸거나 분류를 「전체」로 되돌리세요. (${layerLabel} 레이어에는 해당 타일이 없습니다)`;
  }
  if (activeTileCategory !== "all") return "조건에 맞는 타일이 없습니다. 분류를 「전체」로 되돌려 보세요.";
  return undefined;
}

function filteredTileIndexes(tileset: TilesetDef): readonly number[] {
  return filterTileIndexes(tileset, {
    category: activeTileCategory,
    query: tileSearchQuery,
    recent: recentTilesView(),
  });
}

/**
 * 선택 타일만 바뀐 클릭. 시트를 비우고 칸을 다시 만들지 않고 활성 칸·선택 칩만 옮긴다.
 * 커스텀 판은 필터 예외·최근 분류도 제자리에서 맞춘다. RM2K 필터는 칸 집합이
 * 달라지므로 다시 그린다. 열린 보조 창/없는 대상 칸도 전체 갱신으로 돌아간다.
 */
export function syncMountedSmartPaletteSelection(): boolean {
  if (typeof document === "undefined") return false;
  const root = document.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
  if (!root || root.querySelector("[data-sidebar-surface]")) return false;
  const state = editorState.get();
  if (state.layer === "event" || isObjectEditMode(state)) return false;
  const smart = root.querySelector<HTMLElement>('[data-testid="palette-smart"]');
  if (!smart) return false;
  if (smart.dataset.paletteLayer && smart.dataset.paletteLayer !== state.layer) return false;
  const rendered = renderedPaletteInputs.get(root);
  const nextInputs = rendered && rendered.shell.parentElement === root ? paletteRenderInputs() : null;
  if (rendered && nextInputs && nextInputs.length === rendered.inputs.length && nextInputs.every((v, i) => v === rendered.inputs[i])) {
    return true;
  }
  const tileset = currentTilesetForPalette();
  const map = store.getCurrent().maps[currentMapId()];
  if (!tileset || !map) return false;
  if (!syncSmartPaletteCardSelection(root)) return false;
  const status = root.querySelector<HTMLElement>('[data-testid="selected-tile-status"]');
  if (status && !updateSelectedTileStatus(status, state.selectedTile, tileset, map)) {
    status.replaceWith(makeSelectedTileStatus(state.selectedTile, tileset, map));
  }
  const options = root.querySelector<HTMLElement>(".sidebar-paint-options");
  const controls = options?.querySelector<HTMLElement>('[data-testid="tile-brush-controls"]');
  if (options && controls) {
    const nextControls = makeTileBrushControls(state, renderPalettePreservingViewport);
    if (!patchBrushControlsInPlace(controls, nextControls)) controls.replaceWith(nextControls);
    const activeControls = options.querySelector<HTMLElement>('[data-testid="tile-brush-controls"]') ?? nextControls;
    const shape = options.querySelector<HTMLElement>(".sidebar-shape-select");
    const wantsShape = state.tool === "paint" && !state.activePaletteStamp;
    if (wantsShape) {
      const nextShape = makePaintShapeSelect({ map, rerender: renderPalettePreservingViewport, state, tileset });
      if (shape) shape.replaceWith(nextShape);
      else activeControls.after(nextShape);
    } else {
      shape?.remove();
    }
  }
  syncTileBrushAssistSelection(root, state.selectedTile, tileset);
  rememberMountedPaletteInputs(root);
  return true;
}

export function syncMountedPaletteSelection(): boolean {
  if (typeof document === "undefined") return false;
  const root = document.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
  if (!root) return false;
  if (!root.querySelector("[data-testid='tile-palette']")) {
    return syncMountedSmartPaletteSelection();
  }
  if (root.querySelector("[data-sidebar-surface]")) return false;
  const state = editorState.get();
  if (state.layer === "event") return false;
  const tileset = currentTilesetForPalette();
  if (!tileset) return false;
  const displayTile = usesSourceSheet(tileset) ? state.selectedTile : gridPaletteDisplayTile(tileset, state.selectedTile);

  const custom = usesSourceSheet(tileset);
  if (isFilterActive() && !custom) return false;
  const sheet = root.querySelector<HTMLElement>('[data-testid="tile-palette"]');
  if (!sheet || sheet.dataset.retainKey !== paintSheetRetainKey(tileset, state.layer)) return false;
  // Update the filter exception before moving the virtual active cell, which
  // also stores selectedTile. The former selection must return to its filter state.
  if (custom && !syncCustomPaletteSelectionFilter(root, sheet, tileset, state.layer, state.selectedTile)) return false;
  if (!movePaletteActiveCell(sheet, displayTile)) return false;
  const map = store.getCurrent().maps[currentMapId()];
  const status = root.querySelector<HTMLElement>('[data-testid="selected-tile-status"]');
  if (status && map && !updateSelectedTileStatus(status, state.selectedTile, tileset, map)) {
    status.replaceWith(makeSelectedTileStatus(state.selectedTile, tileset, map));
  }
  syncTileBrushAssistSelection(root, state.selectedTile, tileset);
  rememberMountedPaletteInputs(root);
  return true;
}

function syncCustomPaletteSelectionFilter(
  root: HTMLElement,
  sheet: HTMLElement,
  tileset: TilesetDef,
  layer: Exclude<Layer, "event">,
  selectedTile: number,
): boolean {
  const visibleTiles = filteredTileIdSet(tileset);
  // With no filter there is no selection exception to restore; keep that
  // common path limited to moving the active cell and updating Recent's count.
  if (isFilterActive() && !setCustomPaletteFilter(sheet, sheetDimSet(tileset), selectedTile)) return false;
  // Recent membership is mutable (18-entry MRU); neither its count nor a
  // search within Recent may be retained from the previous selected tile.
  const recentOption = root.querySelector<HTMLOptionElement>('[data-testid="tile-category-select"] option[value="recent"]');
  const recentCategory = TILE_CATEGORIES.find((category) => category.id === "recent");
  if (recentOption && recentCategory) {
    const count = paletteMatchCount(tileset, layer, selectedTile, categoryVisibleTileSet(tileset, "recent"));
    setPaletteText(recentOption, `${recentCategory.label} (${count})`);
  }
  const status = root.querySelector<HTMLElement>('[data-testid="palette-filter-status"] span');
  if (status) setPaletteText(status, `${paletteMatchCount(tileset, layer, selectedTile, visibleTiles)}칸 표시`);
  // 최근 목록은 고를 때마다 바뀐다. 결과 목록을 그대로 두면 밀려난 타일이 검색 결과에 남는다.
  const bar = root.querySelector<HTMLElement>('[data-testid="palette-filter-bar"]');
  if (bar) {
    const focus = captureFocus(bar);
    syncTileSearchResults(bar, tileset);
    restoreFocus(bar, focus);
    if (focus && document.activeElement === document.body) {
      sheet.querySelector<HTMLElement>(`[data-tile-index="${selectedTile}"]`)?.focus();
    }
  }
  return true;
}

function setPaletteText(node: HTMLElement, text: string): void {
  if (node.textContent === text) return;
  if (node.firstChild instanceof Text && node.childNodes.length === 1) node.firstChild.data = text;
  else node.textContent = text;
}

/**
 * 레이어만 바뀐 통지에서 붓 줄의 다른 점이 「상태 칩의 data-layer」 하나뿐이면 그 속성만 옮긴다.
 * 줄을 replaceWith 하면 삽입·제거가 문서 전체 스타일 재계산(~50ms)을 부른다. 다른 점이 더 있으면
 * (크기 선택 유무·도장·높이 붓 등) false 를 돌려 호출부가 통째로 갈아 끼운다.
 */
function patchBrushControlsInPlace(current: HTMLElement, next: HTMLElement): boolean {
  const currentState = current.querySelector<HTMLElement>('[data-testid="tile-brush-state"]');
  const nextState = next.querySelector<HTMLElement>('[data-testid="tile-brush-state"]');
  if (!currentState || !nextState) return false;
  const nextLayer = nextState.dataset.layer ?? "";
  if (currentState.dataset.layer === nextLayer) {
    return current.outerHTML === next.outerHTML;
  }
  const previousLayer = currentState.dataset.layer;
  currentState.dataset.layer = nextLayer;
  if (current.outerHTML === next.outerHTML) return true;
  if (previousLayer === undefined) currentState.removeAttribute("data-layer");
  else currentState.dataset.layer = previousLayer;
  return false;
}

/**
 * 제자리 동기화(선택·도구·붓)가 끝난 뒤 지금 입력을 다시 적는다. 안 적으면 기록이 옛 선택·도구를
 * 들고 있어, 다음 무관한 통지(이벤트 편집 등)에서 refreshTilePalette 가 입력이 달라졌다고 보고
 * 전체를 다시 짓는다(2026-09-27 실측: 타일·도구·붓 변경 직후 무관한 통지마다 1회).
 */
function rememberMountedPaletteInputs(root: HTMLElement): void {
  const shell = root.querySelector(":scope > .palette-work-shell");
  const inputs = paletteRenderInputs();
  if (shell && inputs) renderedPaletteInputs.set(root, { shell, inputs });
  else renderedPaletteInputs.delete(root);
}

/**
 * 타일을 고르며 레이어도 바뀐 클릭(상위 전용 타일). 커스텀 아틀라스는 두 레이어에 같은 칸을
 * 보이므로 활성 칸·선택 글·붓 상태만 옮기면 된다. 기본 칩셋은 레이어마다 보이는 칸이 다르고,
 * RM2K는 레이어마다 보이는 칸이 달라 전체 갱신으로 돌아간다. 커스텀 판의
 * 필터는 레이어와 무관하므로 선택 예외와 붓 상태만 맞춘다.
 */
export function syncMountedPaletteLayerSelection(): boolean {
  if (typeof document === "undefined") return false;
  const tileset = currentTilesetForPalette();
  if (!tileset || !usesSourceSheet(tileset)) return false;
  if (!syncMountedPaletteSelection()) return false;
  const controls = document.querySelector<HTMLElement>('[data-testid="left-palette-root"] [data-testid="tile-brush-controls"]');
  if (!controls) return false;
  const nextControls = makeTileBrushControls(editorState.get(), renderPalettePreservingViewport);
  if (!patchBrushControlsInPlace(controls, nextControls)) controls.replaceWith(nextControls);
  const root = document.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
  if (root) rememberMountedPaletteInputs(root);
  return true;
}

/**
 * 도구·붓 모양·붓 크기만 바뀐 경우. 칸 195~2,000개짜리 시트는 이 값을 읽지 않는다 — 도구줄과
 * 붓 옵션 줄만 갈아끼운다. 전체 재생성은 클릭당 약 120ms 였다(2026-09-26 실측, 절반 이상이
 * 붙이기 직후 focus 복원과 옛 트리 떼기). 보조 창이 열려 있거나 자리가 없으면 false.
 */
export function syncMountedPaletteToolPick(): boolean {
  if (typeof document === "undefined") return false;
  const root = document.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
  const pane = root?.querySelector<HTMLElement>('[data-testid="palette-work-pane-paint"]');
  if (!root || !pane || root.querySelector("[data-sidebar-surface]")) return false;
  const toolbar = pane.querySelector<HTMLElement>('[data-testid="oprn-tile-toolbar"]');
  const options = pane.querySelector<HTMLElement>(".sidebar-paint-options");
  const controls = options?.querySelector<HTMLElement>('[data-testid="tile-brush-controls"]');
  const state = editorState.get();
  if (state.layer === "event" || !toolbar || !options || !controls) return false;
  const project = store.getCurrent();
  const map = project.maps[currentMapId()];
  const tileset = map ? project.tilesets[map.tilesetId] : undefined;
  if (!map || !tileset) return false;
  const focusSnapshot = captureFocus(root);
  const model = { map, rerender: renderPalettePreservingViewport, state, tileset };
  toolbar.replaceWith(makeTileToolbar({ ...model, refreshChrome: refreshPaletteChrome }));
  const shape = options.querySelector<HTMLElement>(".sidebar-shape-select");
  const nextControls = makeTileBrushControls(state, renderPalettePreservingViewport);
  controls.replaceWith(nextControls);
  const wantsShape = state.tool === "paint" && !state.activePaletteStamp;
  if (wantsShape) {
    const nextShape = makePaintShapeSelect(model);
    if (shape) shape.replaceWith(nextShape);
    else nextControls.after(nextShape);
  } else shape?.remove();
  ensureReliefSidePanel(root);
  applyRovingTabindex(root);
  restoreFocus(root, focusSnapshot);
  rememberMountedPaletteInputs(root);
  return true;
}

function movePaletteActiveCell(sheet: HTMLElement, displayTile: number): boolean {
  // 가상화된 큰 아틀라스: 칸이 그려져 있지 않아도 상태만 옮기면 되므로 다시 그릴 필요가 없다.
  if (setVirtualPaletteActive(sheet, displayTile)) return true;
  const nextActive = sheet.querySelector<HTMLElement>(`[data-tile-index="${displayTile}"]`);
  if (!nextActive) return false;
  const oldActive = sheet.querySelector<HTMLElement>(".chipset-tile.active");
  if (oldActive === nextActive) return true;
  oldActive?.classList.remove("active");
  oldActive?.setAttribute("aria-pressed", "false");
  nextActive.classList.add("active");
  nextActive.setAttribute("aria-pressed", "true");
  sheet.querySelector<HTMLElement>('.chipset-tile[tabindex="0"]')?.setAttribute("tabindex", "-1");
  nextActive.setAttribute("tabindex", "0");
  return true;
}

export function selectPaletteTile(index: number): void {
  // 타일을 고르는 것은 「칠하겠다」는 선언이다. 같은 도구 상태가 유지되는 경우(이미 브러시)
  // 에는 아래 editorState 변화가 tool 을 건드리지 않아 감시자가 못 잡는다 — 여기서 끊는다.
  dismissLocationDrawModeForTool("paint");
  preservePaletteViewport(() => {
    recordRecentTile(index);
    const state = editorState.get();
    const tileset = currentTilesetForPalette();
    let nextLayer = state.layer;
    if (tileset && state.layer !== "event") {
      const home = tileLayerHome(tileset, index);
      if (home !== "both" && home !== state.layer) nextLayer = home;
    }
    const keepTools = new Set(["paint", "fill", "erase", "event"]);
    const switchToPaint = (!keepTools.has(state.tool) || state.tool === 'erase' && !!tileset && hasWorldmapBrushes(tileset)) && nextLayer !== "event";
    clearSmartTerrainSelection();
    editorState.set({
      activePaletteStamp: null,
      layer: nextLayer,
      // 칩셋 타일 하나를 고른 것은 칸 단위로 칠하겠다는 뜻이다 — 상위 타일이면 「상위」(칸 단위)로 연다.
      ...(nextLayer === "upper" ? { upperEditUnit: "tile" as const, activeInteractivePropId: null } : {}),
      selectedTile: index,
      ...(switchToPaint ? { tool: "paint" as const } : {}),
    });
    if (nextLayer !== state.layer && !tileset?.autotileGroups?.some(g=>g.id==='worldmap-brush-grass-sea')) {
      toast(
        nextLayer === "upper" ? "상위 레이어 타일 — 상위 레이어 편집으로 전환" : "하위 레이어 타일 — 하위 레이어 편집으로 전환",
        "ok"
      );
    }
  });
}


export function revealPaletteTileFromMap(tile: number): void {
  if (typeof document === "undefined") return;
  if (tile < 0) return;
  // 예전에는 여기서 작업 탭을 "칠하기"로 강제하고 localStorage 에도 썼다 — 맵에서
  // 스포이트를 쓰면 감독이 고른 탭이 조용히 덮였다. 이제 탭이 없으니 스크롤 리빌만 한다.
  //
  // 필터가 걸려 있으면 집은 타일이 팔레트에서 숨어 있을 수 있다. rm2k 팔레트는
  // 선택 타일을 필터 예외로 항상 그리므로(passesFilter) 리빌 대상은 존재한다.
  pendingRevealSelectedTile = true;
  const tileset = currentTilesetForPalette();
  if (tileset) preparePaletteTileReveal(tileset);
  const root = document.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
  if (root) renderTilePalette(root);
  else {
    window.requestAnimationFrame(() => {
      const r = document.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
      if (r) renderTilePalette(r);
    });
  }
}

function revealChipsetTileInPalette(tile: number): void {
  if (typeof document === "undefined") return;
  const root = document.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
  if (!root) return;
  // Custom atlases expose exact source cells; RM2K chipsets collapse authored autotile variants.
  const tileset = currentTilesetForPalette();
  const displayTile = tileset && !usesSourceSheet(tileset) ? gridPaletteDisplayTile(tileset, tile) : tile;
  const virtualSheet = root.querySelector<HTMLElement>('[data-testid="tile-palette"]');
  const cell =
    (virtualSheet ? revealVirtualPaletteTile(virtualSheet, displayTile) : null) ??
    root.querySelector<HTMLElement>('[data-testid="chipset-tile-' + displayTile + '"]') ??
    root.querySelector<HTMLElement>('[data-testid="chipset-tile-' + tile + '"]') ??
    root.querySelector<HTMLElement>('[data-testid="quick-tile-' + tile + '"]');
  if (!cell) return;
  cell.scrollIntoView?.({ block: "center", inline: "nearest", behavior: "smooth" });
  cell.classList.add("is-map-reveal");
  window.setTimeout(() => cell.classList.remove("is-map-reveal"), 1400);
}

function preservePaletteViewport(action: () => void): void {
  if (typeof document === "undefined" || typeof window === "undefined") {
    action();
    return;
  }
  const shouldResetSheet = resetChipsetScroll;
  const container = document.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
  const palette = container ? paletteViewportElement(container) : null;
  const rawScroll = container ? readPaletteScroll(container) : null;
  const scroll = rawScroll && shouldResetSheet ? { ...rawScroll, sheetLeft: 0, sheetTop: 0 } : rawScroll;
  const windowScroll = { x: window.scrollX, y: window.scrollY };
  action();
  const restore = (): boolean => {
    const nextContainer = document.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
    const nextPalette = nextContainer ? paletteViewportElement(nextContainer) : null;
    // 다시 그려지지 않았으면(선택만 제자리에서 옮긴 클릭) 스크롤도 그대로다. 여기서 scrollTop 을
    // 쓰면 방금 바뀐 활성 칸 때문에 레이아웃을 강제로 네 번 더 돈다.
    if (nextContainer === container && nextPalette === palette) return false;
    if (scroll && nextContainer && nextPalette) applyPaletteScroll(nextContainer, nextPalette, scroll);
    if (palette && container && scroll) applyPaletteScroll(container, palette, scroll);
    window.scrollTo(windowScroll.x, windowScroll.y);
    return true;
  };
  if (!restore()) return;
  window.setTimeout(() => { restore(); }, 0);
  window.setTimeout(() => { restore(); }, 50);
  window.requestAnimationFrame(() => { restore(); });
}

function readPaletteScroll(container: HTMLElement): PaletteScroll {
  const palette = paletteViewportElement(container);
  return {
    containerLeft: container.scrollLeft,
    containerTop: container.scrollTop,
    sheetLeft: palette?.scrollLeft ?? 0,
    sheetTop: palette?.scrollTop ?? 0,
  };
}

function paletteViewportElement(container: HTMLElement): HTMLElement | null {
  // 구 클러스터 팔레트(tile-palette-clusters)는 RM2K 팔레트로 대체·삭제됨 (2026-07-17).
  return container.querySelector<HTMLElement>('[data-testid="tile-palette"]')
    ?? container.querySelector<HTMLElement>('[data-testid="palette-smart-body"]')
    ?? container.querySelector<HTMLElement>('[data-testid="left-props-pane"]');
}

function restorePaletteScroll(container: HTMLElement, palette: HTMLElement, scroll: PaletteScroll): void {
  if (resetChipsetScroll) {
    resetChipsetScroll = false;
    const resetScroll = { ...scroll, sheetLeft: 0, sheetTop: 0 };
    applyPaletteScroll(container, palette, resetScroll);
    if (typeof window !== "undefined" && typeof window.requestAnimationFrame === "function") {
      window.requestAnimationFrame(() => applyPaletteScroll(container, palette, resetScroll));
    }
    return;
  }
  applyPaletteScroll(container, palette, scroll);
  if (typeof window !== "undefined" && typeof window.requestAnimationFrame === "function") {
    window.requestAnimationFrame(() => applyPaletteScroll(container, palette, scroll));
  }
}

function applyPaletteScroll(container: HTMLElement, palette: HTMLElement, scroll: PaletteScroll): void {
  // 방금 붙인 트리의 scrollLeft/Top 을 **읽으면** 레이아웃을 강제한다 — 레이어 전환 재생성 89ms 중 46ms 가
  // 이 읽기였다(2026-09-27 실측, "get scrollLeft"). 새 노드는 0 에서 시작하므로 0 은 쓸 필요가 없고,
  // 0 이 아닌 축만 쓴다. 쓰기도 레이아웃을 잴지만 스크롤을 옮긴 때만 치른다.
  if (scroll.sheetLeft) palette.scrollLeft = scroll.sheetLeft;
  if (scroll.sheetTop) {
    palette.scrollTop = scroll.sheetTop;
    if (palette.dataset.testid === "palette-smart-body" && typeof Event === "function") {
      palette.dispatchEvent(new Event("scroll"));
    }
  }
  if (scroll.containerLeft) container.scrollLeft = scroll.containerLeft;
  if (scroll.containerTop) container.scrollTop = scroll.containerTop;
}

function currentMapId(): string {
  const project = store.getCurrent();
  return editorState.get().currentMapId ?? project.startMapId;
}

function currentTilesetForPalette(): TilesetDef | undefined {
  const project = store.getCurrent();
  const map = project.maps[currentMapId()];
  if (!map) return undefined;
  return project.tilesets[map.tilesetId];
}

// makeTerrainEditor 는 삭제됨 (2026-08-21). 「속성」 탭이 renderTileMappingInspector
// (안에 이미 terrainEditor 가 있다)와 이 함수를 **둘 다** 붙여, 같은 tileset.terrain[tile]
// 필드를 쓰는 입력이 화면에 두 개였다. 인스펙터 쪽(inspector-terrain-tag-input)만 남긴다.
