import { destroyGame, getGame, startEditGame } from "@/app/mode";
import { exportTemporarySession, lastTemporarySessionExportAt, TEMPORARY_SESSION_EXPORTED_EVENT } from "@/editor/saveActions";
import { flagshipDemoIdForLocation } from "@/editor/devShowcaseProjects";
import { clearTileGraftImageCache } from "@/assets/tileGraftImageCache";
import { scheduleEditorAssetWarmup } from "@/assets/editorAssetWarmup";
import { collectEditorProjectReferenceIssues } from "@/editor/projectReferenceIssues";
import {
  editorState,
  editorStateChangedOnlyCanvasOverlay,
  editorStateChangedOnlyEventSelection,
  editorStateChangedOnlySelectedTile,
  editorStateChangedOnlySelectedTileAndLayer,
  editorStateChangedOnlySmartPalettePick,
  editorStateChangedOnlyToolPick,
  editorStateNeedsMapTreeRefresh,
  editorStateNeedsPaletteRefresh,
} from "@/editor/editorState";
import { registerAiBootIntentTarget, clearPendingAiBootIntent } from "@/editor/aiBootIntent";
import { installSelectionChipHint } from "@/editor/selectionChipHint";
import { installToolCursor } from "@/editor/toolCursor";
import {
  ensureCurrentMapLock,
  getMapEditLockStatus,
  isMapEditLockTakeoverImmediate,
  lockOwnerPhrase,
  subscribeMapEditLocks,
  takeoverMapLock,
  type MapEditLockStatus,
} from "@/editor/mapEditLocks";
import { installLayoutBboxOverlay } from "@/editor/layoutBboxOverlay";
import { installMapLocationLayer } from "@/editor/mapLocationLayer";
import { locationLayerState, subscribeLocationLayer } from "@/editor/mapLocationLayerState";
import { subscribeMapBackgroundPreview } from "@/editor/mapBackgroundPreviewState";
import { installLocationDrawModeGuard } from "@/editor/locationDrawMode";
import { getMapEditHistoryState } from "@/editor/mapEditHistory";
import { isObjectEditMode } from "@/editor/objectEditMode";
import { bindMapSurfaceFocusHandoff } from "@/editor/mapSurfaceFocus";
import { afterEditCanvasFirstPaint } from "@/util/bootSettled";
import { selectEditorMap } from "@/editor/mapSelection";
import { createAiSidebarWorkspace } from "@/editor/panels/aiSidebarWorkspace";
import { mountFloatingMinimapHud } from "@/editor/panels/floatingMinimapHud";
import { mountEditorMoodPreview } from "@/editor/editorMoodPreview";
import { mountCanvasBottomDock } from "@/editor/panels/canvasBottomDock";
import { mountAiSelectionContextStrip } from "@/editor/panels/aiSelectionContextStrip";
import { mountWorldBoardHotkeys } from "@/editor/panels/worldBoardModal";
import { mountCanvasPortalBadges } from "@/editor/panels/canvasPortalBadges";
import { closeSidebarSurface, teardownSidebarSurfaces } from '@/editor/panels/sidebarSurface';
import { refreshAiConnectionStatus, resetAiConnectionStatusCache } from "@/editor/panels/aiConnectionStatus";
import { installAutoProviderSwitching } from "@/editor/panels/aiAutoProvider";
import { runStartupAiHealthCheck } from "@/editor/panels/aiStartupHealth";
import { showConfirm } from "@/editor/ui/modal";
import { registerCanvasToolbarNode, renderCanvasToolbar, setCanvasZoomPillHost } from "@/editor/panels/editorZoomToolbar";
import { mountCanvasCommandBar } from "@/editor/panels/canvasCommandBar";
import { mountCanvasLiveLine } from "@/editor/panels/canvasLiveLine";
import { ensureReliefSidePanel, mountReliefToolbar } from "@/editor/panels/reliefToolbar";
import { mountWfcRegionPrompt } from "@/editor/panels/wfcPrompt";
let loadedCleanupProjectE2EBridge: (() => void) | null = null;
let loadedTeardownAiChatPanel: (() => void) | null = null;
let loadedTestPlayModalModule: typeof import("@/editor/panels/testPlayModal") | null = null;
let testPlayModalLoadPromise: Promise<typeof import("@/editor/panels/testPlayModal")> | null = null;
function loadTestPlayModal(): Promise<typeof import("@/editor/panels/testPlayModal")> {
  if (loadedTestPlayModalModule) return Promise.resolve(loadedTestPlayModalModule);
  testPlayModalLoadPromise ??= import("@/editor/panels/testPlayModal").then((mod) => {
    loadedTestPlayModalModule = mod;
    return mod;
  });
  return testPlayModalLoadPromise;
}
// 좌측 패널 본문(팔레트·맵 트리)은 이제 패널 레지스트리가 그린다 — 여기서 직접 import 하지 않는다.
// 선택 타일만 바뀐 경우는 시트를 다시 그리지 않도록 팔레트가 활성 칸만 옮긴다.
import { syncMountedEventSelection } from "@/editor/panels/eventEditor";
import { syncMountedMapListActiveSelection, syncMountedMapRowMeta } from "@/editor/panels/mapList";
import { syncMountedPaletteLayerSelection, syncMountedPaletteSelection, syncMountedPaletteToolPick, syncMountedSmartPaletteSelection } from "@/editor/panels/tilePalette";
import { dockSignature, mountDock, renderDockPanels, type DockMount } from "@/editor/workspace/dockHost";
import { resolveLeftDockPanels } from "@/editor/workspace/leftDockPanels";
import { isMapPanelCollapsed, subscribeMapPanel } from "@/editor/workspace/mapPanelSection";
import type { PanelId } from "@/editor/workspace/panelRegistry";
import { getWorkspaceLayout, subscribeWorkspace } from "@/editor/workspace/workspaceStore";
import { ProjectExportMirror } from "@/editor/projectExportMirror";
import { isSaveSkippedLocation } from "@/project/devProjectPersistence";
import { isEventOnlyMapChange, isTileCellChange, store, type ProjectChangeDescriptor } from "@/project/store";
import { createLogger } from "@/util/logger";
import { clearChildren, el } from "@/util/dom";
import {
  AUTHORING_TEST_BOOT_SUCCESS_EVENT,
  authoringProjectFingerprint,
  loadAuthoringJourneyProgress,
  recordAuthoringJourneyChange,
  recordSuccessfulTestBoot,
  saveAuthoringJourneyProgress,
  setManualJourneyStage,
} from "@/editor/authoringJourney";
import { OPEN_AUTHORING_JOURNEY_EVENT, renderAuthoringJourney } from "@/editor/panels/authoringJourneyStrip";
import { mountProjectEssentialsToast } from "@/editor/panels/projectEssentialsToast";
import { mountCanvasStatus } from "@/editor/panels/canvasToolPill";
import { installPointerStrokeGate, runWhenPointerReleased } from "@/editor/pointerStrokeGate";
import { mountEventAiQueueView, unmountEventAiQueueView } from "@/editor/eventAiQueue/eventAiQueueView";

/** 자동 연결 선택·한도 전환 감시는 편집기 수명 동안 한 번만 건다(편집기를 다시 열어도 중복되지 않게). */
let autoProviderSwitchingInstalled = false;

const LEFT_PANEL_DEFAULT_WIDTH = 260;
const LEFT_PANEL_MIN_WIDTH = 184;
const LEFT_PANEL_MAX_WIDTH = 640;
const MIN_CANVAS_WIDTH = 520;
/**
 * 좁은 창에서 조수보다 왼쪽 열을 먼저 12px 손잡이로 접는 최소 지도 폭(1366→734px 펼침, 1100→468px 접힘 실측).
 * 열린 조수 카드(392px + 오른쪽 여백 14px = 406px)와 왼쪽 열 최소 폭(220px + 리사이저)을 뺀 유효 지도 폭으로 비교한다.
 */
export const MIN_CANVAS_WIDTH_FOR_LEFT_COLUMN = 580;
const ASSISTANT_FLOATING_RESERVE_WIDTH = 406;
/** 접힌 왼쪽 열은 펴기 손잡이만 남는다. */
const LEFT_COLUMN_HANDLE_WIDTH = 12;
const MAP_TREE_DEFAULT_HEIGHT = 300;
const MAP_TREE_MIN_HEIGHT = 80;
const MAP_TREE_MAX_HEIGHT = 480;
// 맵 트리 자동 높이 — 기본은 "내용에 맞춤"이다. 고정 300px 은 맵이 1~2개인 프로젝트에서
// 좌패널 3분의 1을 빈 칸으로 두고 타일 시트를 눌렀다(실측 1440×900: 시트 275px 에 191칸 중
// 8행). 하한은 리사이저 드롭 표적과 행 하나가 들어가는 150px, 상한은 좌패널 32% 또는 240px 중
// 작은 쪽 — 맵이 많아도(실측 16개) 시트가 200px 아래로 눌리지 않는다. 사용자가 리사이저를 끌면
// 수동으로 전환되고(mapTreeHeight 저장), 리사이저를 더블클릭하면 다시 자동이다.
const MAP_TREE_AUTO_MIN_HEIGHT = 150;
// 상한을 320/40% → 240/32% 로 낮췄다 — 목록 약 4~5행이면 맵을 고르는 데 충분하고,
// 그 이상은 시트(이 면의 주 작업 영역)의 몫이다. 더 보고 싶으면 리사이저로 연다.
const MAP_TREE_AUTO_MAX_HEIGHT = 240;
const MAP_TREE_AUTO_MAX_RATIO = 0.32;
/** 자동 측정이 헤더·목록의 반올림으로 스크롤바를 만들지 않게 두는 여유. */
const MAP_TREE_AUTO_SLACK = 6;
/** 접힌 섹션 = 헤더 한 줄. 헤더를 아직 못 잰 첫 페인트의 폴백. */
const MAP_TREE_COLLAPSED_FALLBACK_HEIGHT = 44;
/**
 * 자동 높이가 타일 시트에 남겨야 하는 최소 높이. 맵이 많을 때 상한(320/40%)만으로는 부족했다 —
 * 1440×950 전문가 + 맵 16개에서 시트가 197px 로 눌렸다(팔레트 크롬 311px + 맵 320px). 시트는
 * 이 면의 주 작업 영역이라(test/e2e/palette-tiles-come-first.spec.ts: 260px 하한) 맵 도크가
 * 그 몫을 먹지 못하게 좌패널 높이에서 팔레트 크롬과 이 값을 뺀 만큼만 허용한다.
 */
const PALETTE_SHEET_RESERVE_HEIGHT = 280;
const EDITOR_LAYOUT_KEY = "oprn:editor-layout:v4";
/** 좌패널 표시 폭 상한(px). 사용자 저장값(최대 LEFT_PANEL_MAX_WIDTH)이 더 넓어도 이 폭까지만 쓴다. */
const LEFT_PANEL_DISPLAY_MAX_WIDTH = 320;

type LoadedEditorLayout = {
  readonly leftWidth: number;
  readonly mapTreeHeight: number;
  /** 맵 트리 높이를 내용에 맞춰 자동으로 잡는가. 리사이저를 끌면 false 가 된다. */
  readonly mapTreeAuto: boolean;
};

const initialLayout = loadEditorLayout();
let leftWidth = initialLayout.leftWidth;
let leftRoot: HTMLElement | null = null;
let leftMapRoot: HTMLElement | null = null;
let leftResizer: HTMLElement | null = null;
let mapTreeResizer: HTMLElement | null = null;
let phaserHost: HTMLElement | null = null;
let canvasToolbarRoot: HTMLElement | null = null;
let disposeReliefToolbar: (() => void) | null = null;
let disposeWfcPrompt: (() => void) | null = null;
let disposeFloatingMinimapHud: (() => void) | null = null;
let disposeEditorMoodPreview: (() => void) | null = null;
let disposeCanvasCommandBar: (() => void) | null = null;
let disposeCanvasBottomDock: (() => void) | null = null;
let disposeAiSelectionContextStrip: (() => void) | null = null;
let disposeWorldBoardHotkeys: (() => void) | null = null;
let disposeCanvasPortalBadges: (() => void) | null = null;
let disposeProjectEssentialsToast: (() => void) | null = null;
let chatFloatRoot: HTMLElement | null = null;
let aiChatPanelRoot: HTMLElement | null = null;
let aiSidebarWorkspace: ReturnType<typeof createAiSidebarWorkspace> | null = null;
let aiDockRoot: HTMLElement | null = null;
let mapLockBannerRoot: HTMLElement | null = null;
let authoringJourneyRoot: HTMLElement | null = null;
let disposeCanvasStatus: (() => void) | null = null;
// 저장 모드 배너 호스트는 항상 DOM에 두고 내용만 갈아 끼운다 — 공용 데모 → 사본 전환처럼
// 부팅 뒤에 persistence 상태가 바뀌어도 배너가 붙고 떨어진다(emit(project) 가 repaint 를 탄다).
let persistenceBannerHost: HTMLElement | null = null;
let persistenceBannerObserver: ResizeObserver | null = null;
let bodyOverlayObserver: MutationObserver | null = null;
let bodyBackdropClassObserver: MutationObserver | null = null;
let authoringJourneyOpen = false;
let authoringJourneyReferenceIssues: readonly string[] | null = null;
let unsubStore: (() => void) | null = null;
let unsubEditor: (() => void) | null = null;
let lastEditorPanelState = editorState.get();
let unsubMapLocks: (() => void) | null = null;
let mapTreeHeight = initialLayout.mapTreeHeight;
let mapTreeAuto = initialLayout.mapTreeAuto;
/** 자동 모드가 마지막으로 잰 높이. 첫 페인트는 기본값으로 시작해 측정 뒤 갱신된다. */
let mapTreeAutoHeight = MAP_TREE_DEFAULT_HEIGHT;
let mapTreeFitRaf = 0;
let mapTreeObserver: MutationObserver | null = null;
let unsubMapPanel: (() => void) | null = null;
let unsubLayoutBbox: (() => void) | null = null;
let unsubLocationLayer: (() => void) | null = null;
let unsubLocationToggle: (() => void) | null = null;
let unsubLocationDrawGuard: (() => void) | null = null;
let unsubMapBackgroundPreview: (() => void) | null = null;
/** 마지막으로 툴바·패널에 반영한 레이어 켜짐. 드래그 중 재렌더를 걸러내는 기준이다. */
let lastRenderedLocationLayerEnabled: boolean | null = null;
let unsubWorkspace: (() => void) | null = null;
let disposeFirstBuildTheater: (() => void) | null = null;
// 좌측 도크 마운트 — 패널 호스트를 레이아웃 데이터에서 만든 결과. 구성이 바뀔 때만 다시 짓는다.
let leftDock: DockMount | null = null;

/** 맵 칸 로딩 표시. EditScene.create 가 `[data-map-loading]` 을 지우고 aria-busy 를 내린다. */
function mountMapLoadingIndicator(container: HTMLElement): void {
  container.setAttribute("aria-busy", "true");
  const ring = document.createElement("div");
  ring.dataset.mapLoading = "";
  ring.dataset.testid = "map-loading";
  ring.setAttribute("aria-hidden", "true");
  ring.style.cssText = "position:absolute;left:50%;top:50%;width:28px;height:28px;margin:-14px 0 0 -14px;border-radius:50%;"
    + "border:3px solid color-mix(in srgb, var(--accent) 18%, transparent);border-top-color:var(--accent);pointer-events:none;z-index:1";
  container.append(ring);
  if (typeof ring.animate === "function" && !window.matchMedia?.("(prefers-reduced-motion: reduce)").matches) {
    ring.animate([{ transform: "rotate(0deg)" }, { transform: "rotate(360deg)" }], { duration: 900, iterations: Infinity });
  }
}

/**
 * 맵 판 기동(Phaser 스크립트·EditScene 청크·게임 생성)이 실패하면 도는 표시만 영원히 남고 aria-busy 가 박혀 있었다.
 * 표시를 걷고 까닭과 「다시 시도」를 둔다. 다시 시도는 같은 기동을 다시 부른다 — 메모리의 편집은 그대로다.
 */
function bootEditCanvas(container: HTMLElement): void {
  container.querySelector("[data-map-load-failed]")?.remove();
  mountMapLoadingIndicator(container);
  startEditGame(container).then(() => scheduleFitCanvas(), (error: unknown) => {
    console.error("[editor] 맵 판을 열지 못했습니다:", error);
    if (!container.isConnected) return;
    container.querySelector("[data-map-loading]")?.remove();
    container.removeAttribute("aria-busy");
    const retry = el("button", {
      class: "database-footer-button primary",
      text: "다시 시도",
      attrs: { type: "button" },
      dataset: { testid: "map-load-retry" },
      on: { click: () => bootEditCanvas(container) },
    });
    const notice = el("div", {
      attrs: { role: "alert" },
      dataset: { mapLoadFailed: "", testid: "map-load-failed" },
      children: [el("p", { text: "맵 판을 열지 못했습니다. 편집 내용은 그대로입니다." }), retry],
    });
    notice.style.cssText = "position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;gap:10px;"
      + "padding:16px 20px;border-radius:10px;background:var(--bg-raised);color:var(--text-1);box-shadow:0 2px 12px rgba(0,0,0,.12);z-index:2;text-align:center";
    container.append(notice);
  });
}

export function renderEditor(main: HTMLElement): void {
  clearChildren(main);
  // 헤드리스(Playwright) 에디터 조작용 훅은 webdriver 환경에서 캔버스 첫 페인트 뒤 지연 적재한다 —
  // 일반 사용자 부팅에 toolRegistry·storeTools·typescript 컴파일러(3.4s)가 실리지 않게 차단.
  if (typeof navigator !== "undefined" && navigator.webdriver === true) {
    afterEditCanvasFirstPaint(() => {
      void import("@/editor/editorToolHook").then((mod) => {
        loadedCleanupProjectE2EBridge = mod.cleanupProjectE2EBridge;
        mod.installEditorToolHook();
      }).catch(() => undefined);
    });
  }

  // 도크는 하나(입력줄 = float)다. 예전에는 glass/side/float 3분기가 첫 페인트부터
  // 클래스와 `--ai-chat-side-width` 를 갈라 잡았다 — side 가 사라지면서 캔버스는 항상
  // 전폭이고 이 변수는 영구 0 이다.
  const layout = el("div", {
    class: "editor-layout chat-dock-float has-ai-sidebar",
    dataset: { testid: "editor-layout" },
  });
  layout.style.setProperty("--ai-chat-side-width", "0px");
  document.body?.classList?.add?.("ai-chat-dock-float");
  const left = el("div", { class: "left-panel" });
  const canvasArea = el("div", { class: "canvas-area" });
  const canvasScrollShell = el("div", {
    class: "editor-canvas-scroll-shell",
    dataset: { testid: "editor-canvas-scroll-shell" },
  });
  const phaserContainer = el("div", {
    class: "phaser-container",
    dataset: { testid: "edit-canvas" },
  });
  const canvasToolbar = el("div", {
    class: "canvas-toolbar",
    dataset: { testid: "editor-zoom-controls" },
  });
  const mapLockBanner = el("div", {
    class: "map-lock-banner is-hidden",
    dataset: { testid: "map-lock-banner" },
  });
  // Pointer diagnostics remain available to automated editor harnesses without
  // recreating the retired, visible bottom statusbar.
  const cursorDiagnostics = el("div", {
    attrs: { hidden: "true", "aria-hidden": "true" },
    dataset: { testid: "editor-cursor-diagnostics" },
    children: [
      el("span", { dataset: { testid: "cursor-position" }, text: "outside" }),
      el("span", { dataset: { testid: "cursor-lower" }, text: "-" }),
      el("span", { dataset: { testid: "cursor-upper" }, text: "-" }),
    ],
  });
  const authoringJourney = el("div", { class: "authoring-journey-host" });
  // 캔버스 왼쪽 아래의 옛은 상태 글자(좌표 · 레이어). 좌표는 위 숨은 진단 노드를 따라간다.
  const canvasStatus = el("div", { class: "canvas-status", attrs: { "aria-hidden": "true" }, dataset: { testid: "canvas-status" } });
  disposeCanvasStatus?.();
  const cursorPositionNode = cursorDiagnostics.querySelector<HTMLElement>("[data-testid='cursor-position']");
  disposeCanvasStatus = cursorPositionNode ? mountCanvasStatus(canvasStatus, cursorPositionNode) : null;
  const chatFloatHost = el("div", {
    class: "ai-chat-float-host ai-chat-sidebar-host",
    dataset: { testid: "chat-float-host" },
  });
  leftResizer = el("div", {
    class: "resizer resizer-left",
    attrs: { title: "드래그로 크기 조절", role: "separator", "aria-label": "좌측 패널 너비 조절", "aria-orientation": "vertical", tabindex: "0" },
    dataset: { testid: "left-panel-resizer" },
  });
  mountLeftDock(left);
  canvasScrollShell.append(phaserContainer);
  // 저장 모드 배너(결함 ⑩)는 캔버스 열 상단에 넣는다 — .main(flex row)의 형제로 넣으면
  // 좌측 열처럼 배치되어 레이아웃이 깨진다.
  const bannerHost = el("div", { class: "persistence-banner-host" });
  canvasArea.append(bannerHost);
  persistenceBannerHost = bannerHost;
  // 임시 세션 글과 「AI 설정」 단추는 캔버스 위에 두지 않는다. 그림이 필요할 때의 차단 모달과
  // 프로젝트 메뉴 「AI 설정」이 입구다. 공용 예제·복구 배너만 이 호스트에 남고, 그 높이만큼 툴바를 내린다.
  persistenceBannerObserver?.disconnect();
  const syncCanvasChromeOffsets = (): void => {
    canvasArea.style.setProperty("--persistence-banner-height", `${Math.round(bannerHost.getBoundingClientRect().height)}px`);
    canvasArea.style.setProperty("--image-generation-notice-height", "0px");
  };
  persistenceBannerObserver = typeof ResizeObserver === "function"
    ? new ResizeObserver(() => syncCanvasChromeOffsets())
    : null;
  persistenceBannerObserver?.observe(bannerHost);
  syncCanvasChromeOffsets();
  paintPersistenceBanner();
  // body:has(> .database-modal-backdrop:not(.is-parked)) / body:has(> .right-panel) 는 DOM 변이마다
  // body 전체 서브트리 :has() 무효화를 일으킨다. body 직계 자식만 관찰해 명시 클래스로 토글한다.
  bodyOverlayObserver?.disconnect();
  bodyBackdropClassObserver?.disconnect();
  if (typeof MutationObserver === "function" && typeof document !== "undefined" && document.body) {
    const observedBackdrops = new WeakSet<Element>();
    const syncBodyOverlayClasses = (): void => {
      if (!document.body) return;
      let hasOpenDbModal = false;
      let hasRightPanel = false;
      for (const child of document.body.children) {
        if (child.classList.contains("right-panel")) hasRightPanel = true;
        if (child.classList.contains("database-modal-backdrop")) {
          if (!observedBackdrops.has(child)) {
            observedBackdrops.add(child);
            bodyBackdropClassObserver?.observe(child, { attributes: true, attributeFilter: ["class"] });
          }
          if (!child.classList.contains("is-parked")) hasOpenDbModal = true;
        }
      }
      document.body.classList.toggle("has-open-database-modal", hasOpenDbModal);
      document.body.classList.toggle("has-right-panel", hasRightPanel);
    };
    bodyBackdropClassObserver = new MutationObserver(syncBodyOverlayClasses);
    bodyOverlayObserver = new MutationObserver(syncBodyOverlayClasses);
    bodyOverlayObserver.observe(document.body, { childList: true });
    syncBodyOverlayClasses();
  }
  // 오른쪽 아래 배율 알약 [지도 | − 200% +] (방향 C). 미니맵은 평소 숨고 이 지도 단추가 띄운다.
  const zoomPill = el("div", { class: "canvas-zoom-pill-host", dataset: { testid: "canvas-zoom-pill" } });
  canvasArea.append(canvasScrollShell, mapLockBanner, zoomPill, authoringJourney, canvasStatus, cursorDiagnostics);
  // 도구 트레이(붓·영역·자동 채우기·↶↷)는 상단 헤더 중앙 슬롯에 올리고, 아래 바는 슬림 AI 입력 바로 둔다.
  registerCanvasToolbarNode(canvasToolbar);
  disposeCanvasCommandBar?.();
  const liveHost = el("div", { dataset: { testid: "canvas-live-line-host" } });
  const commandBar = mountCanvasCommandBar(canvasArea, null, liveHost);
  const disposeLiveLine = mountCanvasLiveLine(liveHost);
  disposeCanvasCommandBar = () => { disposeLiveLine(); commandBar.dispose(); };
  // 「지형」 막대·지형지물 팝업 — 지형 도구일 때만 보인다(reliefToolbar.ts).
  disposeReliefToolbar?.();
  disposeReliefToolbar = mountReliefToolbar(canvasArea);
  disposeWfcPrompt?.();
  disposeWfcPrompt = mountWfcRegionPrompt(canvasArea);
  disposeFloatingMinimapHud?.();
  disposeFloatingMinimapHud = mountFloatingMinimapHud(canvasArea);
  setCanvasZoomPillHost(zoomPill);
  disposeEditorMoodPreview?.();
  disposeEditorMoodPreview = mountEditorMoodPreview(canvasArea, phaserContainer);
  disposeCanvasBottomDock?.();
  disposeCanvasBottomDock = mountCanvasBottomDock(canvasArea);
  disposeWorldBoardHotkeys?.();
  disposeWorldBoardHotkeys = mountWorldBoardHotkeys();
  disposeCanvasPortalBadges?.();
  disposeCanvasPortalBadges = mountCanvasPortalBadges(canvasArea, phaserContainer);
  disposeProjectEssentialsToast?.();
  disposeProjectEssentialsToast = mountProjectEssentialsToast(canvasArea);
  aiSidebarWorkspace?.dispose();
  aiSidebarWorkspace = createAiSidebarWorkspace(left, null, () => { applyLayout(); scheduleFitCanvas(); });
  // Right conversation dock: folding releases width without unmounting the session.
  const aiDock = el("aside", {
    class: "ai-right-dock",
    attrs: { "aria-label": "조수" },
    dataset: { testid: "editor-ai-dock" },
    children: [chatFloatHost],
  });
  aiDockRoot = aiDock;
  layout.append(aiSidebarWorkspace.root, leftResizer, canvasArea, aiDock);
  layout.classList.toggle("has-open-left-sidebar", !aiSidebarWorkspace.isCollapsed());
  aiDock.classList.add("is-collapsed");
  layout.classList.remove("is-assistant-open");
  const mountEpoch = panelRefreshEpoch;
  // 조수 패널(aiChatPanel -> workPlan -> toolRegistry -> storeTools -> typescript)을 첫 캔버스 페인트 뒤로
  // 지연 마운트해 콜드 부트 스플래시 구간에서 4.5s+ JS 적재·파싱 병목을 완전 제거한다.
  afterEditCanvasFirstPaint(() => {
    void import("@/editor/panels/aiChatPanel").then((mod) => {
      if (panelRefreshEpoch !== mountEpoch || aiDockRoot !== aiDock || !aiDock.isConnected) return;
      loadedTeardownAiChatPanel = mod.teardownAiChatPanel;
      const aiPanel = mod.renderAiChatPanel();
      disposeAiSelectionContextStrip?.();
      disposeAiSelectionContextStrip = mountAiSelectionContextStrip(aiPanel, canvasArea);
      const syncAiDockCollapsed = (): void => {
        aiDock.classList.toggle("is-collapsed", aiPanel.classList.contains("is-collapsed"));
        layout.classList.toggle("is-assistant-open", !aiPanel.classList.contains("is-collapsed"));
        applyLayout();
        scheduleFitCanvas();
      };
      aiPanel.addEventListener("oprn:ai-panel-collapse", syncAiDockCollapsed);
      aiDock.classList.toggle("is-collapsed", aiPanel.classList.contains("is-collapsed"));
      layout.classList.toggle("is-assistant-open", !aiPanel.classList.contains("is-collapsed"));
      const suggestionPeek = aiPanel.querySelector<HTMLElement>(".ai-suggestion-peek");
      if (suggestionPeek) canvasArea.append(suggestionPeek);
      aiChatPanelRoot = aiPanel;
      mountAssistantOverlay();
      applyLayout();
      scheduleFitCanvas();
    }).catch((error) => {
      console.warn("[editor] 조수 패널 지연 마운트 실패:", error);
    });
  });
  main.append(layout, projectExportNodeElement());
  disposeFirstBuildTheater?.();
  disposeFirstBuildTheater = null;

  leftRoot = left;
  phaserHost = phaserContainer;
  canvasToolbarRoot = canvasToolbar;
  chatFloatRoot = chatFloatHost;
  aiChatPanelRoot = null;
  mapLockBannerRoot = mapLockBanner;
  authoringJourneyRoot = authoringJourney;

  mountAssistantOverlay();
  applyLayout();
  applyLeftDockLayout();
  refreshPanels();
  ensureCurrentMapLock();
  bindLeftResizer();
  // 맵 트리 리사이저는 도크가 만들 때(mountLeftDock) 함께 묶인다 — 재마운트마다 새 노드다.
  // 레이아웃 ResizeObserver 는 side 도크 폭을 다시 재는 것만 하던 것이라 함께 걷었다.
  window.addEventListener("resize", onWindowResize);
  window.addEventListener(TEMPORARY_SESSION_EXPORTED_EVENT, paintPersistenceBanner);
  window.addEventListener("oprn:test-play-window", onTestPlayWindowRequest);
  scheduleIdlePlayRuntimeWarmup();
  window.addEventListener(AUTHORING_TEST_BOOT_SUCCESS_EVENT, onAuthoringTestBootSuccess);
  window.addEventListener(OPEN_AUTHORING_JOURNEY_EVENT, onOpenAuthoringJourney);
  bindMapSurfaceFocusHandoff(phaserContainer);
  installPointerStrokeGate();
  // 맵 판이 그려지기 전(Phaser 기동·텍스처·팔레트 준비, 약 1~2s)에는 셸이 먼저 보인다 — 그동안 맵 칸에 작은 도는 표시를 둔다.
  // EditScene.create 가 걷는다. 글자는 넣지 않는다(DOM 번역 카탈로그 밖) — 상태는 aria-busy 로 알린다.
  bootEditCanvas(phaserContainer);
  unsubLayoutBbox = installLayoutBboxOverlay();
  // 명명 로케이션 레이어. 꺼져 있으면 포인터를 받지 않으므로 타일 편집과 겹치지 않는다.
  unsubLocationLayer = installMapLocationLayer();
  // AI 이벤트 작업함(맵 핀 + 캔버스 오른쪽 작업함). 작업이 없으면 보이지 않는다.
  mountEventAiQueueView();
  // 켠 뒤의 도구 전이는 감시자 하나가 잡는다 — 팔레트·사이드바·구조 킷이 각자 끄지 않는다.
  unsubLocationDrawGuard = installLocationDrawModeGuard();
  // 툴바의 로케이션 토글이 눌린 상태를 그대로 보여야 한다 — 레이어 상태 변화에 토글도 다시 그린다.
  unsubLocationToggle = subscribeLocationLayer(() => {
    // 이 구독은 선택·드래그 미리보기까지 받는다(레이어 자신이 오버레이를 그린다). 도구 모드가
    // 바뀔 때만 툴바·패널을 다시 짓는다 — 매 pointermove 마다 도크를 통째로 새로 만들면
    // 그리는 동안 좌측 팔레트·맵 트리가 계속 재조립된다(2026-09-11 실측).
    const enabled = locationLayerState().enabled;
    if (enabled === lastRenderedLocationLayerEnabled) return;
    lastRenderedLocationLayerEnabled = enabled;
    if (canvasToolbarRoot) renderCanvasToolbar(canvasToolbarRoot);
    scheduleFullPanelRefresh();
  });

  unsubStore = store.subscribe((_project, change) => {
    if (change?.projectSwitch) clearTileGraftImageCache();
    scheduleStorePanelRefresh(change);
  });
  lastEditorPanelState = editorState.get();
  unsubEditor = editorState.subscribe((state) => {
    const previous = lastEditorPanelState;
    lastEditorPanelState = state;
    if (editorStateChangedOnlyCanvasOverlay(previous, state)) return;
    // 캔버스 알약은 도구·붓 모양·레이어·배율을 그린다 — 아래 제자리 동기화 분기들이 일찍 돌아가도 먼저 맞춘다(입력이 같으면 DOM 을 그대로 둔다).
    if (canvasToolbarRoot) renderCanvasToolbar(canvasToolbarRoot);
    // 맵을 바꿀 때만 맵 트리를 다시 짓는다. 타일·도구·레이어는 썸네일을 다시 그릴 이유가 없다.
    if (editorStateNeedsMapTreeRefresh(previous, state)) {
      const project = store.getCurrent();
      const prevMap = previous.currentMapId ? project.maps[previous.currentMapId] : undefined;
      const nextMap = state.currentMapId ? project.maps[state.currentMapId] : undefined;
      const sameTileset = Boolean(prevMap && nextMap && prevMap.tilesetId === nextMap.tilesetId);
      const onlyMapIdChanged =
        previous.layer === state.layer
        && state.layer !== "event"
        && !isObjectEditMode(state)
        && previous.tool === state.tool
        && state.tool !== "relief"
        && previous.activePaletteStamp === state.activePaletteStamp
        && previous.activeInteractivePropId === state.activeInteractivePropId
        && previous.selectedTile === state.selectedTile
        && previous.upperEditUnit === state.upperEditUnit
        && previous.brushSize === state.brushSize
        && previous.paintShape === state.paintShape;
      const tilesHost = leftDock?.hosts.get("tiles");
      const mapHost = leftDock?.hosts.get("maps");
      const thisMapTabActive = Boolean(tilesHost?.querySelector('[data-testid="palette-smart"] [data-tab="this-map"].is-active'));
      const hasSidebarSurface = Boolean(tilesHost?.querySelector("[data-sidebar-surface]"));
      if (sameTileset && onlyMapIdChanged && !thisMapTabActive && !hasSidebarSurface && leftDock && mapHost) {
        // 같은 타일셋 맵 간 전환이면 팔레트 DOM(readPaletteScroll·drawImage)을 허물지 않고
        // 맵 트리 활성 행만 제자리 동기화(폴백 시 maps 패널만 재렌더) + 잠금 배너만 갱신한다.
        if (!syncMountedMapListActiveSelection(mapHost)) {
          renderDockPanels(leftDock, ["maps"]);
        }
        if (mapLockBannerRoot) renderMapEditLockBanner(mapLockBannerRoot);
        return;
      }
      scheduleFullPanelRefresh(true);
      return;
    }
    if (editorStateNeedsPaletteRefresh(previous, state)) {
      // 스마트 팔레트(브러시·오브젝트 카드 클릭, 바닥↔상위 전환)는 DOM 을 갈아엎지 않고 활성 상태·옵션만 제자리에서 맞춘다.
      if (editorStateChangedOnlySmartPalettePick(previous, state) && syncMountedSmartPaletteSelection()) return;
      // 타일만 고른 클릭은 시트 전체를 다시 만들지 않는다. 2,000칸 커스텀 팔레트는
      // 그 재생성 때문에 지연 배치가 처음부터 다시 돌고, 맵 프레임까지 밀린다.
      if (editorStateChangedOnlySelectedTile(previous, state) && syncMountedPaletteSelection()) return;
      // 레이어 단추는 탑바(menu.ts)가 제자리에서 바꾸고, 캔버스 툴바는 배율만 그린다.
      if (editorStateChangedOnlySelectedTileAndLayer(previous, state) && syncMountedPaletteLayerSelection()) return;
      // 도구·붓 모양·크기만 바꾸면 시트는 그대로다 — 도구줄·붓 옵션 줄만 간다(캔버스 알약은 위에서 이미 맞췄다).
      if (editorStateChangedOnlyToolPick(previous, state) && syncMountedPaletteToolPick()) return;
      // 이벤트만 고른 클릭은 목록 전체를 다시 만들지 않는다. 마을 이벤트 수백 개면
      // 행·초상을 다시 붙이는 동안 사이드바가 멈추고, 스크롤이 맨 위로 돌아간다.
      if (editorStateChangedOnlyEventSelection(previous, state) && syncMountedEventSelection()) return;
      schedulePaletteOnlyRefresh();
      return;
    }
  });
  // 미리보기 토글도 눌린 상태(aria-pressed/색)를 그대로 보여야 한다 — 툴바만 다시 그린다.
  unsubMapBackgroundPreview = subscribeMapBackgroundPreview(() => {
    if (canvasToolbarRoot) renderCanvasToolbar(canvasToolbarRoot);
  });
  unsubMapLocks = subscribeMapEditLocks(() => {
    if (mapLockBannerRoot) renderMapEditLockBanner(mapLockBannerRoot);
    if (leftDock && leftDockPanels().includes("maps")) {
      renderDockPanels(leftDock, ["maps"]);
    }
  });
  // 패널 이동·열기/닫기(프리셋 전환 포함)는 도크를 다시 짓는다. syncLeftDock 은 멱등이다.
  unsubWorkspace = subscribeWorkspace(() => syncLeftDock());
  // 맵 섹션 접기/펴기 — 헤더 토글(mapList.ts)이 상태를 바꾸면 도크 행 높이를 따라 바꾼다.
  unsubMapPanel = subscribeMapPanel(() => {
    applyLayout();
    scheduleFitCanvas();
    scheduleMapTreeFit();
  });
  installSelectionChipHint();
  installToolCursor();
  // 하단 연결 칩은 제거됐으므로 그 옛 렌더 경로가 더는 인증 캐시를 데우지 않는다. 부팅에서 한 번
  // 조회해 구조 키트·클러스터·타일셋 게이트가 실제 연결 상태를 보게 한다. 완료 전 checking은
  // 각 게이트가 허용하므로 느린 companion 조회가 사용자를 잠그지는 않는다.
  void refreshAiConnectionStatus();
  // 연결된 길·한도를 보고 조수 연결을 고르고, 한도에 걸리면 다음 길로 바꾼다(사용자가 고정했으면 그대로).
  // 편집기가 떠 있는 동안 한 번만 건다. 바뀌면 연결 상태를 다시 읽는다.
  if (!autoProviderSwitchingInstalled) {
    autoProviderSwitchingInstalled = true;
    installAutoProviderSwitching(() => { resetAiConnectionStatusCache(); void refreshAiConnectionStatus(); });
    // 에디터 시작 즉시 ChatGPT(Codex 로그인 포함)·Claude·Gemini 의 로그인 상태와 실제 응답(health)을 백그라운드에서 점검한다.
    void runStartupAiHealthCheck({ liveHealth: true });
  }
  scheduleEditorAssetWarmup();
}

/** 좌측 도크에 마운트할 패널. 규칙은 `workspace/leftDockPanels.ts` 가 소유한다(패널 메뉴와 공유). */
function leftDockPanels(): readonly PanelId[] {
  return resolveLeftDockPanels(getWorkspaceLayout().docks.left).filter(id => id !== "maps");
}

/**
 * 좌측 도크 조립. **어떤 패널이 어느 순서로** 들어가는지는 워크스페이스 레이아웃이 정하고
 * 이 함수는 그 데이터를 DOM 으로 옮긴다(이전에는 renderEditor 가 자식 3개를 손으로 붙였다).
 *
 * 팔레트 호스트를 가리키는 모듈 변수는 이 리팩터로 **사라졌다** — 렌더 경로가 레지스트리를
 * 지나므로 아무도 그 노드를 이름으로 찾지 않는다. `leftMapRoot`/`mapTreeResizer` 는 남는데,
 * 맵 트리 표시 여부가 아직 CSS `.is-ui-hidden` 게이트에 걸려 있어서다.
 */
function mountLeftDock(container: HTMLElement): void {
  closeSidebarSurface();
  leftDock = mountDock({
    container,
    zone: "left",
    panels: leftDockPanels(),
    makeSplitter: () => makeMapTreeResizer(),
  });
  leftMapRoot = leftDock.hosts.get("maps") ?? null;
  mapTreeResizer = leftDock.splitters[0] ?? null;
  bindMapTreeResizer();
  observeMapTreeHost(leftMapRoot);
}

/**
 * 맵 패널 내용이 바뀌면(맵 추가·삭제, 가지 접기, 필터 펼치기) 자동 높이를 다시 잰다.
 * mapList 는 자기 안에서 `rerenderMapList` 로 다시 그리므로 editor.ts 의 renderLeftDockPanels
 * 를 거치지 않는 경로가 많다 — 호스트의 자식 변화를 보는 것이 그 전부를 한 번에 잡는다.
 */
function observeMapTreeHost(host: HTMLElement | null): void {
  mapTreeObserver?.disconnect();
  mapTreeObserver = null;
  if (!host || typeof MutationObserver === "undefined") return;
  mapTreeObserver = new MutationObserver(() => scheduleMapTreeFit());
  mapTreeObserver.observe(host, { attributeFilter: ["hidden"], attributes: true, childList: true, subtree: true });
}

function makeMapTreeResizer(): HTMLElement {
  return el("div", {
    class: "resizer resizer-map-tree",
    attrs: {
      "aria-label": "맵 트리 높이 조절",
      role: "separator",
      tabindex: "0",
      title: "드래그로 맵 트리 높이 조절 · 더블클릭하면 내용에 맞춤",
    },
    dataset: { testid: "map-tree-height-resizer", uiDensity: "expert" },
  });
}

/**
 * 워크스페이스 구성이 바뀌었을 때 도크를 맞춘다. **멱등** — 구성 서명이 같으면 다시 짓지
 * 않는다.
 */
function syncLeftDock(): void {
  if (!leftRoot) return;
  if (leftDock && leftDock.signature === dockSignature("left", leftDockPanels())) return;
  mountLeftDock(leftRoot);
  applyLeftDockLayout();
}

/**
 * 좌측 도크 패널 렌더. 맵 도크 표시는 도크 구성(사용자 선택) 단일 원천이다.
 */
function renderLeftDockPanels(): void {
  if (!leftDock) return;
  const allowed = new Set(leftDockPanels());
  const ids = [...leftDock.hosts.keys()].filter((id) => allowed.has(id));
  renderDockPanels(leftDock, ids);
  ensureReliefSidePanel(leftDock.hosts.get("tiles") ?? null);
  scheduleMapTreeFit();
}

/** 도크 구성이 바뀐 뒤 맵 트리 표시·폭·툴바를 다시 맞춘다. */
function applyLeftDockLayout(): void {
  const inDock = new Set(leftDockPanels());

  if (leftMapRoot) {
    const show = inDock.has("maps");
    leftMapRoot.hidden = !show;
    if (show) leftMapRoot.classList.remove("is-ui-hidden");
    else leftMapRoot.classList.add("is-ui-hidden");
  }
  if (mapTreeResizer) {
    const show = inDock.has("maps");
    mapTreeResizer.hidden = !show;
    if (show) mapTreeResizer.classList.remove("is-ui-hidden");
    else mapTreeResizer.classList.add("is-ui-hidden");
  }
  // 도크 구성이 바뀌면 폭·툴바를 다시 잰다. 이 호출을 빼면 인라인 width/--editor-left-safe 가
  // 이전 구성에 남는다.
  if (canvasToolbarRoot) {
    renderLeftDockPanels();
    renderCanvasToolbar(canvasToolbarRoot);
  }
  applyLayout();
  scheduleFitCanvas();
}

export function teardownEditor(): void {
  disposeFirstBuildTheater?.();
  disposeFirstBuildTheater = null;
  panelRefreshEpoch += 1;
  pendingStoreChange = undefined;
  fullPanelRefreshQueued = false;
  fullPanelRefreshNeedsProject = false;
  paletteRefreshQueued = false;
  pendingPanelChange = undefined;
  aiSidebarWorkspace?.dispose();
  aiSidebarWorkspace = null;
  teardownSidebarSurfaces();
  loadedTeardownAiChatPanel?.();
  registerAiBootIntentTarget(null);
  clearPendingAiBootIntent();
  loadedCleanupProjectE2EBridge?.();

  unsubStore?.();
  unsubEditor?.();
  unsubMapLocks?.();
  unsubLayoutBbox?.();
  unsubLocationLayer?.();
  unmountEventAiQueueView();
  unsubLocationToggle?.();
  unsubMapBackgroundPreview?.();
  unsubLocationDrawGuard?.();
  unsubWorkspace?.();
  unsubMapPanel?.();
  unsubMapPanel = null;
  mapTreeObserver?.disconnect();
  mapTreeObserver = null;
  if (mapTreeFitRaf && typeof cancelAnimationFrame === "function") cancelAnimationFrame(mapTreeFitRaf);
  mapTreeFitRaf = 0;
  unsubStore = null;
  unsubEditor = null;
  unsubMapLocks = null;
  unsubLayoutBbox = null;
  unsubLocationLayer = null;
  unsubLocationToggle = null;
  unsubMapBackgroundPreview = null;
  unsubLocationDrawGuard = null;
  unsubWorkspace = null;
  leftDock = null;
  const ro2 = (window as unknown as Record<string, unknown>)["__oprnLayoutRO"] as ResizeObserver | undefined;
  ro2?.disconnect?.();
  window.removeEventListener("resize", onWindowResize);
  window.removeEventListener(TEMPORARY_SESSION_EXPORTED_EVENT, paintPersistenceBanner);
  window.removeEventListener("oprn:test-play-window", onTestPlayWindowRequest);
  window.removeEventListener(AUTHORING_TEST_BOOT_SUCCESS_EVENT, onAuthoringTestBootSuccess);
  loadedTestPlayModalModule?.closeTestPlayModal();
  destroyGame();
  leftRoot = null;
  leftMapRoot = null;
  leftResizer = null;
  mapTreeResizer = null;
  phaserHost = null;
  canvasToolbarRoot = null;
  registerCanvasToolbarNode(null);
  disposeCanvasStatus?.();
  disposeCanvasStatus = null;
  window.removeEventListener(OPEN_AUTHORING_JOURNEY_EVENT, onOpenAuthoringJourney);
  disposeReliefToolbar?.();
  disposeReliefToolbar = null;
  disposeWfcPrompt?.();
  disposeWfcPrompt = null;
  disposeFloatingMinimapHud?.();
  disposeFloatingMinimapHud = null;
  disposeEditorMoodPreview?.();
  disposeEditorMoodPreview = null;
  disposeCanvasBottomDock?.();
  disposeCanvasBottomDock = null;
  disposeAiSelectionContextStrip?.();
  disposeAiSelectionContextStrip = null;
  disposeWorldBoardHotkeys?.();
  disposeWorldBoardHotkeys = null;
  disposeCanvasPortalBadges?.();
  disposeCanvasPortalBadges = null;
  disposeProjectEssentialsToast?.();
  disposeProjectEssentialsToast = null;
  chatFloatRoot = null;
  aiDockRoot = null;
  aiChatPanelRoot = null;
  mapLockBannerRoot = null;
  authoringJourneyRoot = null;
  persistenceBannerHost = null;
  persistenceBannerObserver?.disconnect();
  persistenceBannerObserver = null;
  bodyOverlayObserver?.disconnect();
  bodyOverlayObserver = null;
  bodyBackdropClassObserver?.disconnect();
  bodyBackdropClassObserver = null;
  if (typeof document !== "undefined" && document.body) {
    document.body.classList.remove("has-open-database-modal", "has-right-panel");
  }
  authoringJourneyOpen = false;
  authoringJourneyReferenceIssues = null;
  authoringJourneyIssuesDocumentKey = null;
  lastJourneyFullKey = null;
  lastJourneyFullRoot = null;
  lastBannerKey = null;
  lastBannerHost = null;
  projectExportMirror.clear();
  document.body.classList.remove("ai-chat-dock-float");
}

/**
 * 조수 패널을 캔버스 위 float 호스트에 붙인다.
 *
 * 예전 이름은 `applyChatDockLayout` 이고 3개 도크 × (레이아웃·패널·body) 9번의
 * classList.toggle 로 클래스를 갈랐다. 도크가 하나면 고정 클래스 하나로 끝난다.
 */
function mountAssistantOverlay(): void {
  if (!chatFloatRoot || !aiChatPanelRoot) return;
  aiChatPanelRoot.classList.add("is-left-sidebar");
  if (aiChatPanelRoot.classList.contains("is-history-open")) {
    aiChatPanelRoot.classList.add("is-docked");
  }
  if (aiChatPanelRoot.parentElement !== chatFloatRoot) {
    aiChatPanelRoot.remove();
    chatFloatRoot.append(aiChatPanelRoot);
  }
}

// 저장 스킵/로컬 저장 모드 배너: 임시 URL 모드 등에서
// 저장이 조용히 스킵되어 세션 작업물이 통째로 증발하던 문제 — 모드를 화면에 명시한다.
// 공용 예제·복구 배너만 캔버스 위에 남긴다. 임시 세션 글은 여기 두지 않는다 — 톱바 저장 칸
// (「저장 안 됨 · 이 탭만」 → 저장 → 토스트 「내보내기」)과 프로젝트 메뉴 「내보내기」가 맡는다. 데스크톱 앱 저장 세션에는 이 배너가 없다.
let persistenceBannerDismissed = false;

/** 배너 출력은 (상태 종류 · 사유 · 임시 세션 여부 · 닫힘) 의 함수다 — 같으면 clearChildren 으로 body 스타일을 흔들지 않는다. */
let lastBannerKey: string | null = null;
let lastBannerChild: Element | null = null;
let lastBannerHost: HTMLElement | null = null;

function paintPersistenceBanner(): void {
  if (!persistenceBannerHost) return;
  const status = store.getDbPersistenceStatus();
  const reason = "reason" in status ? String(status.reason) : "";
  const key = `${status.kind}|${reason}|${status.kind === "disabled" && isSaveSkippedLocation() ? 1 : 0}|${persistenceBannerDismissed ? 1 : 0}|${lastTemporarySessionExportAt() ?? 0}`;
  if (
    key === lastBannerKey &&
    lastBannerHost === persistenceBannerHost &&
    persistenceBannerHost.firstElementChild === lastBannerChild
  ) return;
  clearChildren(persistenceBannerHost);
  const banner = renderPersistenceModeBanner();
  if (banner) persistenceBannerHost.append(banner);
  persistenceBannerHost.closest(".canvas-area")?.classList.toggle("has-persistence-banner", Boolean(banner));
  lastBannerKey = key;
  lastBannerHost = persistenceBannerHost;
  lastBannerChild = persistenceBannerHost.firstElementChild;
}

function renderPersistenceModeBanner(): HTMLElement | null {
  const status = store.getDbPersistenceStatus();
  if (status.kind !== "disabled") return null;
  if (status.reason === "shared-demo") {
    // 공용 데모: 원본 보호를 상시 표면에 남기고 사본 만들기로 이어준다 — 토스트는 사라져도 배너는 남는다.
    const banner = el("div", {
      class: "persistence-mode-banner is-shared-demo",
      dataset: { testid: "shared-demo-banner" },
    });
    banner.append(
      el("span", {
        class: "persistence-mode-banner-text",
        text: "공용 예제를 보고 있습니다 — 원본은 바뀌지 않습니다.",
      }),
      el("button", {
        class: "persistence-mode-banner-action",
        text: "편집용 사본 만들기",
        attrs: { type: "button", title: "현재 화면을 새 온라인 프로젝트로 복사해 편집을 시작합니다" },
        dataset: { testid: "shared-demo-banner-fork" },
        on: {
          click: () => void import("@/editor/sharedDemoIntro").then((m) => m.forkSharedDemoToEditableCopy()),
        },
      }),
    );
    return banner;
  }
  if (status.reason === "dev-showcase") {
    const saveSkipped = isSaveSkippedLocation();
    // 대표 예제(?demo=…, 출하 런처의 「플레이·열기」)는 개발 모드가 아니다 — 사용자에게는 「예제」다.
    const isDemo = flagshipDemoIdForLocation() !== null;
    // 임시 세션 띠(「임시 세션」)는 캔버스 세로를 먹었다. 저장 단추와 프로젝트 메뉴 내보내기가 같은 말을 한다.
    if (saveSkipped && !isDemo) return null;
    // 방향 C(2026-11-30): 예제 띠(「예제 — 저장하려면 내보내기」)도 캔버스 위 28px 를 먹었다 — 톱바 경로 뒤 저장 글자
    // 「예제 · 저장 안 됨」이 같은 말을 하고, 누르면 내보내기로 간다(menu.ts renderSaveButton). 띠 코드는 남긴다.
    if (isDemo) return null;
    if ((saveSkipped || isDemo) && persistenceBannerDismissed) return null;
    const banner = el("div", {
      class: `persistence-mode-banner ${saveSkipped ? "is-save-skipped" : "is-local-only"}`,
      dataset: { testid: "save-skip-banner" },
    });
    const exportedAt = saveSkipped ? lastTemporarySessionExportAt() : null;
    banner.append(el("span", {
      class: "persistence-mode-banner-text",
      text: exportedAt !== null ? temporarySessionExportedBannerText(exportedAt) : persistenceModeBannerText(status.reason, saveSkipped, isDemo),
    }));
    if (saveSkipped || isDemo) {
      banner.append(
        el("button", {
          class: "persistence-mode-banner-action",
          text: exportedAt !== null ? "다시 내보내기" : "내보내기",
          dataset: { testid: "save-skip-banner-export" },
          // 버튼 줄이기 2회차: 저장 알림 하나로 — 내보내기는 톱바 저장 칸(저장 → 「내보내기」)·프로젝트 메뉴가 맡는다. DOM 에만 남긴다.
          attrs: { type: "button", title: "프로젝트를 파일로 내보내 보존합니다", hidden: "" },
          on: {
            click: () => void exportTemporarySession(),
          },
        }),
        el("button", {
          class: "persistence-mode-banner-close",
          html: '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false"><path d="M4 4l8 8M12 4l-8 8" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
          attrs: { type: "button", title: "이 세션 동안 배너 숨기기", "aria-label": "임시 세션 배너 닫기", hidden: "" },
          dataset: { testid: "save-skip-banner-close" },
          on: {
            click: () => {
              persistenceBannerDismissed = true;
              const area = banner.closest(".canvas-area");
              banner.remove();
              area?.classList.remove("has-persistence-banner");
            },
          },
        }),
      );
    }
    return banner;
  }
  // load-failed(복구 모드): 원격 저장이 꺼진 채 편집 중임을 알린다.
  return el("div", {
    class: "persistence-mode-banner is-recovery",
    dataset: { testid: "save-skip-banner" },
    text: "복구 모드 — 온라인 저장을 잠시 사용할 수 없습니다. 작업을 다시 열어 연결을 복구하거나 '내보내기'로 백업하세요.",
  });
}

export function persistenceModeBannerText(reason: string, saveSkipped: boolean, isDemo = false): string {
  if (reason === "dev-showcase" && isDemo) return "예제 — 저장하려면 내보내기";
  if (reason === "dev-showcase" && saveSkipped) {
    return "임시 세션";
  }
  if (reason === "dev-showcase") return "개발 모드 — 이 브라우저에만 저장됩니다.";
  return "복구 모드 — 온라인 저장을 잠시 사용할 수 없습니다. 작업을 다시 열어 연결을 복구하거나 '내보내기'로 백업하세요.";
}

/** 내보낸 뒤의 배너 — 언제 내보냈는지와, 그 뒤 바뀐 것은 다시 내보내야 한다는 사실만 말한다. */
function temporarySessionExportedBannerText(at: number): string {
  const time = new Date(at).toLocaleTimeString("ko-KR", { hour: "2-digit", minute: "2-digit" });
  return `임시 세션 · ${time}`;
}

function projectExportNodeElement(): HTMLElement {
  const node = el("pre", {
    attrs: { hidden: "true" },
    dataset: { testid: "project-export-json" },
  });
  // 자동화 미러는 **읽을 때** 직렬화한다. 예전에는 편집이 끝날 때마다 프로젝트 전체를 JSON 으로 바꿔
  // 숨은 <pre> 에 넣었다 — 타일셋이 큰 프로젝트(114MB)에서 획을 뗄 때마다 809ms 긴 작업이었다(2026-09-26 실측).
  // e2e·스크립트는 textContent 로만 읽으므로 그 읽기를 가로채 최신 상태를 돌려준다(버전 토큰 캐시 재사용).
  Object.defineProperty(node, "textContent", {
    configurable: true,
    get: () => projectExportMirror.serialize(
      store.getCurrent(), store.getVersionToken(), editorState.get(), getMapEditHistoryState(),
    ),
    set: () => {},
  });
  return node;
}

function onWindowResize(): void {
  applyLayout();
  scheduleFitCanvas();
  scheduleMapTreeFit();
}

function applyLayout(): void {
  if (!leftRoot || !leftResizer) return;
  const layoutEl = leftRoot.closest<HTMLElement>(".editor-layout") ?? leftRoot.parentElement;
  let usableWidth = window.innerWidth;
  if (layoutEl) {
    const cs =
      typeof getComputedStyle === "function"
        ? getComputedStyle(layoutEl)
        : typeof window.getComputedStyle === "function"
          ? window.getComputedStyle(layoutEl)
          : null;
    const padL = cs ? parseFloat(cs.paddingLeft) || 0 : 0;
    const padR = cs ? parseFloat(cs.paddingRight) || 0 : 0;
    const layoutWidth = Number.isFinite(layoutEl.clientWidth) && layoutEl.clientWidth > 0 ? layoutEl.clientWidth : window.innerWidth;
    usableWidth = layoutWidth - padL - padR;
  }
  const resizerWidth = leftResizer.offsetWidth || 6;
  if (aiSidebarWorkspace) {
    const assistantOpen = Boolean(layoutEl?.classList.contains("is-assistant-open"));
    const assistantReserve = assistantOpen ? ASSISTANT_FLOATING_RESERVE_WIDTH : 0;
    const room = usableWidth - MIN_CANVAS_WIDTH - resizerWidth;
    // 목업 폭 260px(기본). 저장 폭은 220~340 안에서 쓴다.
    const expandedWidth = Math.max(220, Math.min(340, leftWidth, room));
    const canvasIfLeftExpanded = usableWidth - assistantReserve - expandedWidth - resizerWidth;
    aiSidebarWorkspace.setAutoCollapsed(canvasIfLeftExpanded < MIN_CANVAS_WIDTH_FOR_LEFT_COLUMN);
    const collapsed = aiSidebarWorkspace.isCollapsed();
    // 조수 도크는 39-ai-floating-overhaul.css 의 0px 오버레이 앵커다 — 레이아웃 흐름 폭에서는 자리를 빼지 않는다.
    if (aiDockRoot) aiDockRoot.style.width = "";
    const width = collapsed ? LEFT_COLUMN_HANDLE_WIDTH : expandedWidth;
    aiSidebarWorkspace.root.style.width = `${width}px`;
    leftRoot.style.width = "100%";
    leftRoot.style.setProperty("--map-tree-height", `${effectiveMapTreeHeight()}px`);
    leftResizer.style.display = collapsed ? "none" : "";
    syncMapTreeCollapsedChrome();
    setEditorLeftSafe(`${width + (collapsed ? 0 : resizerWidth)}px`);
    return;
  }
  // 조수는 캔버스 위에 떠 있으므로 레이아웃 폭 예산을 먹지 않는다. side 도크가 있던
  // 시절에는 여기서 1/3 을 잘라 갔다 — 이제 캔버스가 그 폭을 되돌려 받는다.
  layoutEl?.style?.setProperty?.("--ai-chat-side-width", "0px");

  // 좌측 사이드바(타일+맵 트리)는 편집 화면에서 항상 보인다. 프리셋·접힘 토글·좁은
  // 뷰포트가 열을 display:none 으로 지울 수 없다.
  leftRoot.style.display = "";
  // 실제 사용 가능한 폭 = 레이아웃 콘텐츠폭 − 좌우 패딩. 캔버스 최소폭을 먼저 확보한 뒤 좌패널 상한을 잡는다.
  const maxLeftForCanvas = Math.max(LEFT_PANEL_MIN_WIDTH, usableWidth - MIN_CANVAS_WIDTH - resizerWidth);
  const effectiveLeftWidth = Math.min(leftWidth, LEFT_PANEL_DISPLAY_MAX_WIDTH, maxLeftForCanvas);
  leftRoot.style.width = `${effectiveLeftWidth}px`;
  // 접힘 클래스를 먼저 발행한다 — 접힌 헤더의 margin-bottom:0 이 적용된 뒤에 재야 첫 계산과
  // 이후 재계산(창 크기 변경 등)의 값이 같다.
  syncMapTreeCollapsedChrome();
  leftRoot.style.setProperty("--map-tree-height", `${effectiveMapTreeHeight()}px`);
  leftResizer.style.display = "";
  // AI 미니 스트림/제안 오버레이가 좌패널을 덮지 않도록 실제 패널 폭을 전역 변수로 발행.
  setEditorLeftSafe(`${effectiveLeftWidth + resizerWidth}px`);
}

// fakeDom(단위 테스트)에는 documentElement가 없으므로 옵셔널 체이닝으로 가드.
function setEditorLeftSafe(px: string): void {
  document.documentElement?.style?.setProperty?.("--editor-left-safe", px);
}

/** 도크 3행의 높이 — 접힘 > 자동 > 수동 순으로 결정한다. */
function effectiveMapTreeHeight(): number {
  if (isMapPanelCollapsed()) return mapTreeCollapsedHeight();
  return mapTreeAuto ? mapTreeAutoHeight : mapTreeHeight;
}

/** 접힌 섹션은 헤더 한 줄만 남는다. 헤더가 아직 없으면(첫 페인트) 폴백 상수. */
function mapTreeCollapsedHeight(): number {
  const header = leftMapRoot?.querySelector<HTMLElement>(".map-tree-header");
  if (!header || !leftMapRoot) return MAP_TREE_COLLAPSED_FALLBACK_HEIGHT;
  const headerHeight = measuredHeight(header, 0);
  if (headerHeight <= 0) return MAP_TREE_COLLAPSED_FALLBACK_HEIGHT;
  return Math.round(headerHeight + verticalPadding(leftMapRoot) + verticalMargin(header));
}

/** 접힘 상태를 호스트·리사이저 클래스로 발행한다 — CSS 가 목록을 숨기고 리사이저를 잠근다. */
function syncMapTreeCollapsedChrome(): void {
  const collapsed = isMapPanelCollapsed();
  leftMapRoot?.classList?.toggle?.("is-collapsed", collapsed);
  if (mapTreeResizer) {
    mapTreeResizer.classList?.toggle?.("is-disabled", collapsed);
    mapTreeResizer.setAttribute("aria-disabled", String(collapsed));
  }
}

function scheduleMapTreeFit(): void {
  if (!mapTreeAuto || isMapPanelCollapsed()) return;
  if (typeof requestAnimationFrame !== "function") {
    fitMapTreeHeight();
    return;
  }
  if (mapTreeFitRaf) return;
  mapTreeFitRaf = requestAnimationFrame(() => {
    mapTreeFitRaf = 0;
    fitMapTreeHeight();
  });
}

/** 자동 모드: 맵 패널 내용 높이를 재서 도크 3행을 맞춘다. 측정이 불가하면 그대로 둔다. */
function fitMapTreeHeight(): void {
  if (!leftRoot || !leftMapRoot || !mapTreeAuto || isMapPanelCollapsed()) return;
  const panelHeight = measuredHeight(leftRoot, 0);
  const ratioCap = panelHeight > 0 ? Math.floor(panelHeight * MAP_TREE_AUTO_MAX_RATIO) : MAP_TREE_AUTO_MAX_HEIGHT;
  const sheetCap = paletteSheetReserveCap(panelHeight);
  const upperCap = Math.max(MAP_TREE_AUTO_MIN_HEIGHT, Math.min(MAP_TREE_AUTO_MAX_HEIGHT, ratioCap, sheetCap));
  const desired = measureMapTreeContentHeight(leftMapRoot, upperCap + 32);
  if (desired === null) return;
  // Keep the existing three-row list viewport usable when sidebar tools consume
  // more palette chrome; the sheet's preferred reserve must not starve maps.
  const list = leftMapRoot.querySelector<HTMLElement>(".map-tree-list");
  const minimum = Math.max(MAP_TREE_AUTO_MIN_HEIGHT, list
    ? Math.ceil(measuredHeight(leftMapRoot, 0) - measuredHeight(list, 0) + Math.min(108, listContentHeight(list, 108)))
    : 0);
  const max = Math.max(minimum, upperCap);
  const next = clamp(desired + MAP_TREE_AUTO_SLACK, minimum, max);
  if (next === mapTreeAutoHeight) return;
  mapTreeAutoHeight = next;
  applyLayout();
  scheduleFitCanvas();
}

/**
 * 타일 시트에 PALETTE_SHEET_RESERVE_HEIGHT 를 남기고 맵 도크가 가져갈 수 있는 최대 높이.
 * 팔레트 크롬(칩·도구·레이어·검색·분류·붓 보조·킷 = 호스트 높이 − 시트 높이)은 flex 0 0 auto 라
 * 시트가 얼마나 눌려 있든 같은 값이 나온다. 시트가 없으면(이벤트 레이어 = 이벤트 편집기가 그 자리,
 * 타일 도크를 뺀 구성) 제한하지 않는다.
 */
function paletteSheetReserveCap(panelHeight: number): number {
  if (!leftRoot || panelHeight <= 0) return Number.POSITIVE_INFINITY;
  const paletteHost = leftRoot.querySelector?.<HTMLElement>('[data-testid="left-palette-root"]');
  const sheet = paletteHost?.querySelector<HTMLElement>('[data-testid="tile-palette"]');
  if (!paletteHost || !sheet) return Number.POSITIVE_INFINITY;
  const hostHeight = measuredHeight(paletteHost, 0);
  const sheetHeight = measuredHeight(sheet, 0);
  if (hostHeight <= 0 || sheetHeight <= 0) return Number.POSITIVE_INFINITY;
  const chrome = Math.max(0, hostHeight - sheetHeight);
  const resizerHeight = mapTreeResizer ? measuredHeight(mapTreeResizer, 6) : 6;
  // On short desktops, reserving 280px left only one map row below the
  // filter (48px at 1024×768). Keep roughly five tile rows and three map rows.
  const reserve = panelHeight < 800 ? 200 : PALETTE_SHEET_RESERVE_HEIGHT;
  return Math.floor(panelHeight - resizerHeight - chrome - reserve);
}

/**
 * 맵 패널의 자연 높이 = 호스트 세로 패딩 + 패널 자식(헤더·필터·목록)의 내용 높이.
 * 목록은 `flex: 1` 로 도크 행을 채우는 스크롤 컨테이너라 자기 상자 높이(scrollHeight 도 상자를
 * 따라간다)가 아니라 **자식 행들의 합**을 읽어야 한다 — 그렇지 않으면 "지금 높이"를 되받아
 * 자동 맞춤이 한 번도 줄어들지 않는다(실측: 1행인데 305px). fake DOM 처럼 치수가 없으면
 * null 을 돌려 자동 맞춤을 건너뛴다.
 */
function measureMapTreeContentHeight(host: HTMLElement, maxListHeight?: number): number | null {
  const panel = host.querySelector?.<HTMLElement>(".map-tree-panel");
  if (!panel) return null;
  const list = panel.querySelector<HTMLElement>(".map-tree-list");
  let total = verticalPadding(host);
  let measuredAny = false;
  for (const child of Array.from(panel.children)) {
    if (!(child instanceof HTMLElement) || child.hidden) continue;
    const content = child === list ? listContentHeight(child, maxListHeight) : measuredHeight(child, 0);
    if (!Number.isFinite(content) || content <= 0) continue;
    measuredAny = true;
    total += content + verticalMargin(child);
  }
  return measuredAny ? Math.ceil(total) : null;
}

/** 목록 자식(행 + 하위 그룹)의 높이 합 + 목록 자체의 세로 패딩. cap 에 도달하면 즉시 멈춰 수십 개 맵의 레이아웃 측정을 줄인다. */
function listContentHeight(list: HTMLElement, cap?: number): number {
  let total = verticalPadding(list);
  for (const child of Array.from(list.children)) {
    if (!(child instanceof HTMLElement)) continue;
    total += measuredHeight(child, 0) + verticalMargin(child);
    if (cap !== undefined && total >= cap) return total;
  }
  return total;
}

function measuredHeight(node: HTMLElement, fallback: number): number {
  const rect = node.getBoundingClientRect?.();
  if (rect && Number.isFinite(rect.height) && rect.height > 0) return rect.height;
  const offset = node.offsetHeight;
  if (Number.isFinite(offset) && offset > 0) return offset;
  return fallback;
}

function verticalPadding(node: HTMLElement): number {
  const cs = typeof getComputedStyle === "function" ? getComputedStyle(node) : null;
  if (!cs) return 0;
  return (parseFloat(cs.paddingTop) || 0) + (parseFloat(cs.paddingBottom) || 0);
}

function verticalMargin(node: HTMLElement): number {
  const cs = typeof getComputedStyle === "function" ? getComputedStyle(node) : null;
  if (!cs) return 0;
  return (parseFloat(cs.marginTop) || 0) + (parseFloat(cs.marginBottom) || 0);
}

// editorState 통지 하나가 좌측 독 전체 + 캔버스 툴바 재구축이다. 우클릭 영역 드래그는
// 지나간 칸마다 통지를 내므로, 한 틱 안의 여러 통지를 한 번으로 접는다. 최종 상태만
// 반영하면 되므로 정합성 손실은 없다 — mapHistoryPanel 의 scheduleMapHistoryPanelMount 와 같은 모양.
const panelRefreshLog = createLogger("store");
let pendingStoreChange: ProjectChangeDescriptor | undefined;
let pendingPanelChange: ProjectChangeDescriptor | undefined;
let panelRefreshEpoch = 0;
let fullPanelRefreshQueued = false;
let fullPanelRefreshNeedsProject = false;
let paletteRefreshQueued = false;

/** 타일 팔레트와 툴바만. 맵 트리 썸네일은 그대로 둔다. */
function schedulePaletteOnlyRefresh(): void {
  if (fullPanelRefreshQueued) { pendingPanelChange = undefined; return; }
  if (paletteRefreshQueued) return;
  paletteRefreshQueued = true;
  const epoch = panelRefreshEpoch;
  const run = (): void => {
    if (epoch !== panelRefreshEpoch) return;
    paletteRefreshQueued = false;
    if (fullPanelRefreshQueued) return;
    if (leftDock) {
      renderDockPanels(leftDock, ["tiles"]);
      ensureReliefSidePanel(leftDock.hosts.get("tiles") ?? null);
    }
    if (canvasToolbarRoot) renderCanvasToolbar(canvasToolbarRoot);
    if (mapLockBannerRoot) renderMapEditLockBanner(mapLockBannerRoot);
  };
  const refresh = (): void => runWhenPointerReleased(run);
  if (typeof queueMicrotask === "function") queueMicrotask(refresh);
  else setTimeout(refresh, 0);
}

function scheduleStorePanelRefresh(change: ProjectChangeDescriptor): void {
  pendingStoreChange = change;
  // Record every edit even when only the final state is painted.
  if (authoringJourneyRoot) {
    const scope = authoringJourneyScope();
    const progress = loadAuthoringJourneyProgress(scope);
    const next = recordAuthoringJourneyChange(progress, change);
    if (next !== progress) saveAuthoringJourneyProgress(scope, next);
  }
  // Mixed scopes require a full surface refresh. Keep narrow tile/DB paths otherwise.
  if (!fullPanelRefreshQueued) pendingPanelChange = change;
  else if (!pendingPanelChange || pendingPanelChange.scope !== change.scope
    || change.projectSwitch || pendingPanelChange.projectSwitch
    || (change.scope === "map" && (!isTileCellChange(change)
      || (pendingPanelChange.scope === "map" && pendingPanelChange.eventDraftStarted)))) pendingPanelChange = undefined;
  if (paletteRefreshQueued) pendingPanelChange = undefined;
  scheduleFullPanelRefresh(false, true);
}

function scheduleFullPanelRefresh(editorStateOnly = false, fromStore = false): void {
  if (!fromStore) pendingPanelChange = undefined;
  fullPanelRefreshNeedsProject ||= !editorStateOnly;
  if (fullPanelRefreshQueued) return;
  fullPanelRefreshQueued = true;
  const epoch = panelRefreshEpoch;
  const run = (): void => {
    if (epoch !== panelRefreshEpoch) return;
    fullPanelRefreshQueued = false;
    const stateOnly = !fullPanelRefreshNeedsProject;
    fullPanelRefreshNeedsProject = false;
    const change = pendingPanelChange;
    pendingPanelChange = undefined;
    const storeChange = pendingStoreChange;
    pendingStoreChange = undefined;
    try {
      refreshPanels(change, stateOnly);
    } catch (error) {
      if (!storeChange) throw error;
      // Preserve store.emit's error isolation/reporting after deferring its work.
      panelRefreshLog.error("프로젝트 변경 리스너가 예외를 던졌다 — 나머지 리스너는 계속 실행한다", {
        scope: storeChange.scope,
        label: storeChange.label ?? null,
        error: error instanceof Error ? `${error.name}: ${error.message}` : String(error),
        stack: error instanceof Error ? error.stack : undefined,
      });
    }
  };
  const refresh = (): void => runWhenPointerReleased(run);
  if (typeof requestAnimationFrame === "function") requestAnimationFrame(refresh);
  else setTimeout(refresh, 0);
}

function refreshPanels(change?: ProjectChangeDescriptor, editorStateOnly = false): void {
  if (!editorStateOnly) refreshAuthoringJourney(change);
  // 프로젝트 단위 변화(포크 커밋·재연결·복구)는 persistence 상태를 바꾼다 — 배너를 다시 그린다.
  if (!editorStateOnly && (!change || change.scope === "project" || change.projectSwitch)) paintPersistenceBanner();
  if (change?.scope === "map" && change.eventDraftStarted) return;
  // 좌측 패널 호스트는 프리셋에 따라 없을 수 있다 — 캔버스 크롬만 있으면 갱신을 진행한다.
  if (!canvasToolbarRoot || !mapLockBannerRoot) return;
  if (isTileCellChange(change)) {
    renderCanvasToolbar(canvasToolbarRoot);
    renderMapEditLockBanner(mapLockBannerRoot);
    return;
  }
  if (isEventOnlyMapChange(change) && editorState.get().layer !== "event" && leftDock) {
    // 기물·타일 레이어에서 상호작용 프롭을 배치/되돌리기할 때 팔레트·기물 42카드와 36개 맵 행을
    // 통째로 재렌더하지 않고 대상 맵 행 메타와 툴바만 제자리 갱신한다.
    const mapHost = leftDock.hosts.get("maps");
    const mapId = change?.scope === "map" ? change.mapId : undefined;
    if (!mapHost || !mapId || !syncMountedMapRowMeta(mapId, mapHost)) {
      renderDockPanels(leftDock, ["maps"]);
    }
    renderCanvasToolbar(canvasToolbarRoot);
    renderMapEditLockBanner(mapLockBannerRoot);
    return;
  }
  if (change?.scope === "database" || change?.scope === "system") {
    renderMapEditLockBanner(mapLockBannerRoot);
    return;
  }
  renderLeftDockPanels();
  renderCanvasToolbar(canvasToolbarRoot);
  renderMapEditLockBanner(mapLockBannerRoot);
  scheduleFitCanvas();
}

function authoringJourneyScope(): string {
  const identity = store.getProjectIdentity();
  return `${identity.kind}:${identity.id}`;
}

function refreshAuthoringJourney(change?: ProjectChangeDescriptor): void {
  if (!authoringJourneyRoot) return;
  const project = store.getCurrent();
  const scope = authoringJourneyScope();
  const progress = loadAuthoringJourneyProgress(scope);
  // 프로젝트 문서가 그대로면(버전 토큰 동일) 참조 점검 결과도 그대로다 — 맵 전환·도크 재조립 같은
  // editorState 발 새로고침이 프로젝트 전체 점검을 다시 돌리지 않는다.
  const versionToken = store.getVersionToken();
  const documentKey = `${versionToken.lineage}:${versionToken.generation}`;
  // 칸·높이 칠하기는 참조를 바꾸지 않는다. 그런데 칠하기마다 store 세대가 올라 문서 키가 늘 달라지므로, 키만 보면
  // 붓 표본마다 프로젝트 전체 점검(100×100 마을 기준 표본당 수 ms~수십 ms)을 다시 돌렸다(2026-10-03 높이 붓 렉 실측) — 키만 따라간다.
  const paintOnly = isTileCellChange(change);
  // 저작 진행 띠가 닫힌 상태에서 비-페인트 편집(이벤트/DB/프로젝트 변경)이 일어나면 캐시를 무효화해
  // 뒤이어 들어온 타일 칠하기가 낡은 이슈 목록에 새 documentKey 를 덮어쓰지 못하게 한다.
  if (!authoringJourneyOpen && !paintOnly) {
    authoringJourneyReferenceIssues = null;
    authoringJourneyIssuesDocumentKey = null;
  }
  if (paintOnly && authoringJourneyReferenceIssues !== null && authoringJourneyIssuesDocumentKey !== null) {
    authoringJourneyIssuesDocumentKey = documentKey;
  }
  // 저작 진행 띠가 닫혀 있을 때(기본 숨김, ⌘K 로만 열림)는 매 이벤트 배치마다 36맵·수천 이벤트의
  // 전체 명령 참조 검증(validateCommands, 수백 ms)을 동기로 돌리지 않고 열릴 때 즉시 계산한다.
  if (
    authoringJourneyOpen && (
      authoringJourneyReferenceIssues === null ||
      documentKey !== authoringJourneyIssuesDocumentKey ||
      change?.scope === "database" ||
      change?.scope === "system" ||
      change?.scope === "project" ||
      (change?.scope === "map" && !paintOnly)
    )
  ) {
    authoringJourneyReferenceIssues = collectEditorProjectReferenceIssues(project);
    authoringJourneyIssuesDocumentKey = documentKey;
  }
  // 칸을 칠하는 통지(cells/relief)는 여정 띠 출력을 «진행 기록»으로만 바꾼다(맵·이벤트 수·제목·참조 점검은 그대로 —
  // 위에서도 이 경우엔 점검을 다시 안 돌린다). 진행 기록이 지난 렌더와 같으면 DOM 을 그대로 두고, 달라졌으면(첫 칠하기의
  // 「맵 변경 감지」) 손을 뗄 때까지 미룬다 — 스트로크마다 띠를 통째로 다시 만들면 document 리스너·transient layer 도 같이 갈렸다.
  if (paintOnly) {
    const key = journeyRenderKey(scope, progress);
    if (key === lastJourneyRenderKey && authoringJourneyRoot.firstElementChild === lastJourneyRenderChild && lastJourneyRenderChild?.isConnected) return;
    runWhenPointerReleased(flushAuthoringJourneyAfterStroke);
    return;
  }
  if (!authoringJourneyOpen && authoringJourneyRoot.firstElementChild === lastJourneyRenderChild && lastJourneyRenderChild?.isConnected) {
    const key = journeyRenderKey(scope, progress);
    if (key === lastJourneyRenderKey) return;
  }
  renderAuthoringJourneyNow(project, scope, progress);
}

let lastJourneyRenderKey: string | null = null;

/** ⌘K 「저작 진행 보기」 — 캔버스 위 토글은 걷었고(2026-11) 같은 띠를 연다. */
function onOpenAuthoringJourney(): void {
  if (!authoringJourneyRoot) return;
  authoringJourneyOpen = true;
  refreshAuthoringJourney();
}
let lastJourneyRenderChild: Element | null = null;
/** 참조 점검 결과가 어느 문서 버전의 것인지. */
let authoringJourneyIssuesDocumentKey: string | null = null;
/** 여정 띠를 마지막으로 만든 입력(문서 버전·진행 기록·열림·점검 결과). 같으면 DOM 을 그대로 둔다. */
let lastJourneyFullKey: string | null = null;
let lastJourneyFullRoot: HTMLElement | null = null;

function journeyRenderKey(scope: string, progress: unknown): string {
  return `${scope}|${authoringJourneyOpen ? 1 : 0}|${JSON.stringify(progress)}`;
}

/** 스트로크 중 미뤄 둔 여정 띠 갱신. 참조 점검은 그대로(칠하기 통지라 다시 돌리지 않는다). */
function flushAuthoringJourneyAfterStroke(): void {
  if (!authoringJourneyRoot) return;
  const scope = authoringJourneyScope();
  renderAuthoringJourneyNow(store.getCurrent(), scope, loadAuthoringJourneyProgress(scope));
}

function renderAuthoringJourneyNow(project: ReturnType<typeof store.getCurrent>, scope: string, progress: ReturnType<typeof loadAuthoringJourneyProgress>): void {
  if (!authoringJourneyRoot) return;
  const versionToken = store.getVersionToken();
  const fullKey = `${journeyRenderKey(scope, progress)}|${versionToken.lineage}:${versionToken.generation}|${authoringJourneyReferenceIssues?.join("\n") ?? "-"}`;
  if (
    fullKey === lastJourneyFullKey &&
    lastJourneyFullRoot === authoringJourneyRoot &&
    authoringJourneyRoot.firstElementChild === lastJourneyRenderChild &&
    lastJourneyRenderChild?.isConnected
  ) return;
  clearChildren(authoringJourneyRoot);
  authoringJourneyRoot.append(renderAuthoringJourney(project, progress, {
    referenceIssues: authoringJourneyOpen ? (authoringJourneyReferenceIssues ?? undefined) : (authoringJourneyReferenceIssues ?? []),
    open: authoringJourneyOpen,
    onOpenChange: (open) => {
      authoringJourneyOpen = open;
      if (open) refreshAuthoringJourney();
    },
    onManualToggle: (stage, complete) => {
      const current = loadAuthoringJourneyProgress(scope);
      saveAuthoringJourneyProgress(scope, setManualJourneyStage(current, stage, complete));
      refreshAuthoringJourney();
    },
  }));
  lastJourneyRenderKey = journeyRenderKey(scope, progress);
  lastJourneyRenderChild = authoringJourneyRoot.firstElementChild;
  lastJourneyFullKey = fullKey;
  lastJourneyFullRoot = authoringJourneyRoot;
}

function onAuthoringTestBootSuccess(event: Event): void {
  if (!(event instanceof CustomEvent)) return;
  const detail: unknown = event.detail;
  if (typeof detail !== "object" || detail === null || !("projectFingerprint" in detail)) return;
  const projectFingerprint = detail.projectFingerprint;
  if (typeof projectFingerprint !== "string" || projectFingerprint.length === 0) return;
  const project = store.getCurrent();
  authoringJourneyReferenceIssues = collectEditorProjectReferenceIssues(project);
  const boot = store.getVersionToken();
  authoringJourneyIssuesDocumentKey = `${boot.lineage}:${boot.generation}`;
  const scope = authoringJourneyScope();
  const progress = loadAuthoringJourneyProgress(scope);
  const next = recordSuccessfulTestBoot(
    progress,
    projectFingerprint,
    authoringProjectFingerprint(project),
  );
  if (next !== progress) saveAuthoringJourneyProgress(scope, next);
  refreshAuthoringJourney();
}

/** 배너 출력은 (잠금 상태 · 현재 맵) 의 함수다 — 같으면 다시 안 만든다. 첫 자식이 우리가 만든 것이 아니면 다시 만든다. */
const lockBannerMemo = new WeakMap<HTMLElement, { readonly key: string; readonly first: Element | null }>();

function renderMapEditLockBanner(container: HTMLElement): void {
  const status = getMapEditLockStatus();
  const project = store.getCurrent();
  const mapId = editorState.get().currentMapId ?? project.startMapId;
  const bannerKey = status.kind === "locked" && status.mapId === mapId
    ? `locked|${status.ownerLabel}|${status.canTakeover === false ? 0 : 1}|${status.mapId}|${status.expiresAt}|${status.updatedAt ?? ""}`
    : "hidden";
  const memo = lockBannerMemo.get(container);
  if (memo && memo.key === bannerKey && container.firstElementChild === memo.first
    && container.className === (bannerKey === "hidden" ? "map-lock-banner is-hidden" : "map-lock-banner locked")) return;
  paintMapEditLockBanner(container, status, mapId);
  lockBannerMemo.set(container, { key: bannerKey, first: container.firstElementChild });
}

function paintMapEditLockBanner(container: HTMLElement, status: MapEditLockStatus, mapId: string): void {
  clearChildren(container);
  container.className = "map-lock-banner is-hidden";
  if (status.kind !== "locked" || status.mapId !== mapId) return;
  container.className = "map-lock-banner locked";
  container.append(
    el("span", {
      class: "map-lock-banner-text",
      text: `${lockOwnerPhrase(status.ownerLabel)}님이 편집 중입니다.`,
      dataset: { testid: "map-lock-banner-text" },
    }),
    el("button", {
      class: "map-lock-takeover-button",
      text: "편집 권한 가져오기",
      attrs: { type: "button", title: status.canTakeover === false ? "다른 곳에서 편집 중이라 편집 권한을 가져올 수 없습니다" : "현재 맵 편집 권한 가져오기", ...(status.canTakeover === false ? { disabled: "" } : {}) },
      dataset: { testid: "map-lock-banner-takeover" },
      on: {
        click: () => void requestMapLockTakeover(status),
      },
    }),
  );
}


async function requestMapLockTakeover(status: Extract<MapEditLockStatus, { readonly kind: "locked" }>): Promise<void> {
  const immediate = isMapEditLockTakeoverImmediate(status);
  if (!immediate) {
    // 커스텀 인앱 모달(§2.4) — 네이티브 confirm 대체.
    const confirmed = await showConfirm({
      title: "편집 권한 가져오기",
      message: `${lockOwnerPhrase(status.ownerLabel)}님이 편집 중입니다. 이 탭으로 편집 권한을 가져올까요? 다른 탭의 미저장 변경은 자동으로 합쳐지지 않습니다.`,
      confirmLabel: "가져오기",
    });
    if (!confirmed) return;
  }
  void takeoverMapLock(status.mapId, status.mapName).then(() => refreshPanels());
}

export function normalizeAiDockButtonChrome(panel: HTMLElement): void {
  const button = panel.querySelector<HTMLElement>('[data-testid="ai-dock-toggle"]');
  if (!button) return;
  const update = (): void => {
    if (panel.classList.contains("is-docked")) {
      button.setAttribute("title", "패널 분리");
      button.setAttribute("aria-label", "패널 분리");
    } else {
      button.setAttribute("title", "오른쪽 사이드바에 고정");
      button.setAttribute("aria-label", "오른쪽 사이드바에 고정");
    }
  };
  button.addEventListener("click", update);
  update();
}

let playRuntimeWarmupScheduled = false;
function scheduleIdlePlayRuntimeWarmup(): void {
  if (playRuntimeWarmupScheduled || typeof window === "undefined") return;
  playRuntimeWarmupScheduled = true;
  afterEditCanvasFirstPaint(() => {
    const run = (): void => {
      void import("@/player/createPlayGame").then((m) => m.warmPlayGameRuntime()).catch(() => undefined);
      void import("@/app/runtimeStyles").then((m) => m.preloadRuntimeStyles()).catch(() => undefined);
    };
    const ric = (window as Window & { requestIdleCallback?: (cb: () => void, opts?: { timeout: number }) => number }).requestIdleCallback;
    if (typeof ric === "function") ric(run, { timeout: 2500 });
    else if (typeof window.setTimeout === "function") window.setTimeout(run, 1200);
  });
}

function onTestPlayWindowRequest(event: Event): void {
  const detail = event instanceof CustomEvent ? event.detail : undefined;
  if (isHereTestRequest(detail)) {
    void loadTestPlayModal().then((m) => m.openTestPlayModal({ mapId: detail.mapId, x: detail.x, y: detail.y }));
    return;
  }
  if (isMapTestRequest(detail)) {
    selectEditorMap(detail.mapId);
    void loadTestPlayModal().then((m) => m.openTestPlayModal());
    return;
  }
  if (isSelectedEventTestRequest(detail)) {
    void loadTestPlayModal().then((m) => m.openSelectedEventTestModal(detail.mapId, detail.eventId));
    return;
  }
  if (isTroopBattleTestRequest(detail)) {
    void loadTestPlayModal().then((m) => m.openTroopBattleTestModal(detail.troopId));
    return;
  }
  if (isRandomBattleTestRequest(detail)) {
    void loadTestPlayModal().then((m) => m.openRandomTroopBattleTestModal());
    return;
  }
  void loadTestPlayModal().then((m) => m.openTestPlayModal());
}

function isHereTestRequest(value: unknown): value is { readonly kind: "here"; readonly mapId: string; readonly x: number; readonly y: number } {
  if (typeof value !== "object" || value === null) return false;
  return "kind" in value &&
    value.kind === "here" &&
    "mapId" in value && typeof value.mapId === "string" &&
    "x" in value && typeof value.x === "number" &&
    "y" in value && typeof value.y === "number";
}

function isMapTestRequest(value: unknown): value is { readonly kind: "map"; readonly mapId: string } {
  if (typeof value !== "object" || value === null) return false;
  return "kind" in value &&
    value.kind === "map" &&
    "mapId" in value &&
    typeof value.mapId === "string" &&
    value.mapId.length > 0;
}

function isSelectedEventTestRequest(value: unknown): value is { readonly mapId: string; readonly eventId: string } {
  if (typeof value !== "object" || value === null) return false;
  return "kind" in value &&
    value.kind === "selected-event" &&
    "mapId" in value &&
    typeof value.mapId === "string" &&
    "eventId" in value &&
    typeof value.eventId === "string";
}

function isTroopBattleTestRequest(value: unknown): value is { readonly troopId: string } {
  if (typeof value !== "object" || value === null) return false;
  return "kind" in value &&
    value.kind === "troop-battle" &&
    "troopId" in value &&
    typeof value.troopId === "string" &&
    value.troopId.length > 0;
}

function isRandomBattleTestRequest(value: unknown): value is { readonly kind: "random-battle" } {
  if (typeof value !== "object" || value === null) return false;
  return "kind" in value && value.kind === "random-battle";
}
// 숨은 `project-export-json` 미러는 읽을 때 직렬화한다(projectExportNodeElement) — 편집 후 미리 쓰지 않는다.
// ProjectExportMirror 는 내용 버전별 JSON 을 재사용하고 editor/history 만 다시 직렬화한다.
const projectExportMirror = new ProjectExportMirror();

function bindLeftResizer(): void {
  if (!leftResizer) return;
  leftResizer.addEventListener("mousedown", (event: MouseEvent) => {
    event.preventDefault();
    const startX = event.clientX;
    const startWidth = renderedLeftWidth();
    const onDrag = (moveEvent: MouseEvent): void => {
      leftWidth = Math.max(LEFT_PANEL_MIN_WIDTH, Math.min(LEFT_PANEL_MAX_WIDTH, startWidth + moveEvent.clientX - startX));
      applyLayout();
      scheduleFitCanvas();
    };
    const onUp = (): void => {
      document.removeEventListener("mousemove", onDrag);
      document.removeEventListener("mouseup", onUp);
      document.body.classList.remove("resizing");
      saveEditorLayout();
    };
    document.addEventListener("mousemove", onDrag);
    document.addEventListener("mouseup", onUp);
    document.body.classList.add("resizing");
  });
  leftResizer.addEventListener("keydown", (event: KeyboardEvent) => {
    const step = event.shiftKey ? 40 : 16;
    if (event.key === "ArrowLeft") { leftWidth = Math.max(LEFT_PANEL_MIN_WIDTH, renderedLeftWidth() - step); applyLayout(); scheduleFitCanvas(); saveEditorLayout(); event.preventDefault(); }
    else if (event.key === "ArrowRight") { leftWidth = Math.min(LEFT_PANEL_MAX_WIDTH, renderedLeftWidth() + step); applyLayout(); scheduleFitCanvas(); saveEditorLayout(); event.preventDefault(); }
    else if (event.key === "Home") { leftWidth = LEFT_PANEL_MAX_WIDTH; applyLayout(); scheduleFitCanvas(); saveEditorLayout(); event.preventDefault(); }
    else if (event.key === "End") { leftWidth = LEFT_PANEL_MIN_WIDTH; applyLayout(); scheduleFitCanvas(); saveEditorLayout(); event.preventDefault(); }
  });
}

/**
 * 지금 화면에 그려진 좌패널 폭. 저장값(leftWidth)은 표시 상한·남는 폭에 눌려 화면보다 클 수 있다 —
 * 끌기·방향키를 저장값(예: 640)에서 시작하면 그 차이만큼 끌어도 폭이 1px 도 안 변했다
 * (2026-10-21 UI 감사 02-leftdock-01). 치수를 잴 수 없는 환경에서는 저장값을 쓴다.
 */
function renderedLeftWidth(): number {
  const panel = aiSidebarWorkspace?.root ?? leftRoot;
  const width = panel?.getBoundingClientRect?.().width ?? 0;
  return width > 0 ? Math.round(width) : leftWidth;
}

// leftRoot 를 전제하지 않는다 — mountLeftDock 은 renderEditor 가 leftRoot 를 대입하기
// **전에** 불린다(도크가 좌패널의 자식을 만드는 쪽이므로 순서가 그렇다). 본문도 leftRoot 를
// 쓰지 않는다.
function bindMapTreeResizer(): void {
  if (!mapTreeResizer) return;
  mapTreeResizer.addEventListener("mousedown", (event: MouseEvent) => {
    if (isMapPanelCollapsed()) return;
    event.preventDefault();
    const startY = event.clientY;
    // 자동 모드에서 끌기 시작하면 지금 보이는 높이에서 이어간다 — 저장된 옛 수동값으로 튀지 않게.
    const startHeight = mapTreeAuto ? mapTreeAutoHeight : mapTreeHeight;
    mapTreeAuto = false;
    mapTreeHeight = clamp(startHeight, MAP_TREE_MIN_HEIGHT, MAP_TREE_MAX_HEIGHT);
    const onDrag = (moveEvent: MouseEvent): void => {
      const nextHeight = startHeight - (moveEvent.clientY - startY);
      mapTreeHeight = clamp(nextHeight, MAP_TREE_MIN_HEIGHT, MAP_TREE_MAX_HEIGHT);
      applyLayout();
      scheduleFitCanvas();
    };
    const onUp = (): void => {
      document.removeEventListener("mousemove", onDrag);
      document.removeEventListener("mouseup", onUp);
      document.body.classList.remove("resizing");
      saveEditorLayout();
    };
    document.addEventListener("mousemove", onDrag);
    document.addEventListener("mouseup", onUp);
    document.body.classList.add("resizing");
  });
  // 더블클릭 = 다시 자동(내용에 맞춤). 끌어서 만든 수동 높이에서 되돌아오는 유일한 길이다.
  mapTreeResizer.addEventListener("dblclick", (event: MouseEvent) => {
    if (isMapPanelCollapsed()) return;
    event.preventDefault();
    mapTreeAuto = true;
    saveEditorLayout();
    fitMapTreeHeight();
    applyLayout();
    scheduleFitCanvas();
  });
  mapTreeResizer.addEventListener("keydown", (event: KeyboardEvent) => {
    if (isMapPanelCollapsed()) return;
    const step = event.shiftKey ? 32 : 12;
    const current = mapTreeAuto ? mapTreeAutoHeight : mapTreeHeight;
    const manual = (next: number): void => {
      mapTreeAuto = false;
      mapTreeHeight = clamp(next, MAP_TREE_MIN_HEIGHT, MAP_TREE_MAX_HEIGHT);
      applyLayout();
      scheduleFitCanvas();
      saveEditorLayout();
      event.preventDefault();
    };
    if (event.key === "ArrowUp") manual(current + step);
    else if (event.key === "ArrowDown") manual(current - step);
    else if (event.key === "Home") manual(MAP_TREE_MAX_HEIGHT);
    else if (event.key === "End") manual(MAP_TREE_MIN_HEIGHT);
  });
}

/** 맵 캔버스를 호스트(.phaser-container) 가용 영역에 맞게 리사이즈. 레이아웃 직후 0 크기면 다음 프레임에 재시도. */
function fitCanvas(): void {
  if (!phaserHost) return;
  const game = getGame();
  if (!game) return;
  // .phaser-container 는 아래 16px 가로 카메라 트랙을 뺀 실제 캔버스 영역이다.
  // 부모 셸(shell)을 재면 높이가 16px 더 커서 canvas.style.height 와 max-height:100% 가 어긋나고,
  // ScaleManager.RESIZE 가 parentSize 를 갱신하지 않은 채 resize() 하면 포인터 displayScale 이 틀어진다.
  const shell = phaserHost.closest(".editor-canvas-scroll-shell") as HTMLElement | null;
  const measureEl = phaserHost.clientWidth > 0 && phaserHost.clientHeight > 0
    ? phaserHost
    : shell && shell.clientWidth > 0 ? shell : phaserHost;
  const w = Math.max(200, Math.floor(measureEl.clientWidth || measureEl.getBoundingClientRect().width));
  const h = Math.max(200, Math.floor(measureEl.clientHeight || measureEl.getBoundingClientRect().height));
  if (w < 32 || h < 32) {
    scheduleFitCanvas();
    return;
  }
  syncCanvasCssSize(game, w, h);
  game.scale.getParentBounds?.();
  const prev = game.scale.gameSize;
  if (prev && Math.abs(prev.width - w) < 1 && Math.abs(prev.height - h) < 1) {
    game.scale.updateBounds?.();
    return;
  }
  game.scale.resize(w, h);
}

function syncCanvasCssSize(game: { canvas?: HTMLCanvasElement | null }, w: number, h: number): void {
  const canvas = game.canvas;
  if (!canvas) return;
  canvas.style.width = `${w}px`;
  canvas.style.height = `${h}px`;
  canvas.style.display = "block";
  // 호스트는 %로 셸을 채우고, 버퍼 크기만 w×h로 맞춘다(고정 px는 다음 리사이즈를 막음).
  if (phaserHost) {
    phaserHost.style.width = "100%";
    // 아래 16px 는 가로 카메라 트랙이다. 100% 로 캔버스 바닥에 겹치면 윗줄 16px 가 검게 남는다.
    phaserHost.style.height = "calc(100% - 16px)";
  }
}

let fitCanvasRaf = 0;
function scheduleFitCanvas(): void {
  if (typeof requestAnimationFrame !== "function") {
    fitCanvas();
    return;
  }
  if (fitCanvasRaf) cancelAnimationFrame(fitCanvasRaf);
  fitCanvasRaf = requestAnimationFrame(() => {
    fitCanvasRaf = 0;
    fitCanvas();
    requestAnimationFrame(() => fitCanvas());
  });
}

function loadEditorLayout(): LoadedEditorLayout {
  // Version-stamped migration: force-reset layout cache when defaults change
  const LAYOUT_CACHE_VERSION = "2026-07-24-maptree-300";
  const ls = browserLocalStorage();
  if (ls) {
    const storedVersion = ls.getItem("oprn:editor-layout-version");
    if (storedVersion !== LAYOUT_CACHE_VERSION) {
      for (const k of ["oprn:editor-layout", "oprn:editor-layout:v2", "oprn:editor-layout:v3", "oprn:editor-layout:v4"]) {
        ls.removeItem(k);
      }
      ls.setItem("oprn:editor-layout-version", LAYOUT_CACHE_VERSION);
    }
  }
  const fallback = defaultEditorLayout();
  const raw = browserLocalStorage()?.getItem(EDITOR_LAYOUT_KEY);
  if (!raw) return fallback;
  try {
    const parsed: unknown = JSON.parse(raw);
    if (!isRecord(parsed)) return fallback;
    return {
      leftWidth: typeof parsed.leftWidth === "number" ? clamp(parsed.leftWidth, LEFT_PANEL_MIN_WIDTH, LEFT_PANEL_MAX_WIDTH) : fallback.leftWidth,
      mapTreeHeight:
        typeof parsed.mapTreeHeight === "number" ? clamp(parsed.mapTreeHeight, MAP_TREE_MIN_HEIGHT, MAP_TREE_MAX_HEIGHT) : fallback.mapTreeHeight,
      // 키가 없는 옛 저장본: 높이가 기본값(300) 그대로면 손대지 않은 것이므로 자동으로 승격하고,
      // 다른 값이면 리사이저를 끌어 만든 선택이므로 수동으로 남긴다.
      mapTreeAuto: typeof parsed.mapTreeAuto === "boolean"
        ? parsed.mapTreeAuto
        : typeof parsed.mapTreeHeight !== "number" || parsed.mapTreeHeight === MAP_TREE_DEFAULT_HEIGHT,
      // 저장된 `chatDock`·`assistantTemperature` 는 읽지 않는다.
      // 도크는 하나뿐이고, 대기 화면 3분기는 빈 대화 화면과 함께 걷었다.
      // 낡은 키는 다음 저장에서 자연히 사라진다.
    };
  } catch (error) {
    if (error instanceof SyntaxError) return fallback;
    return fallback;
  }
}

function defaultEditorLayout(): LoadedEditorLayout {
  return {
    leftWidth: LEFT_PANEL_DEFAULT_WIDTH,
    mapTreeHeight: MAP_TREE_DEFAULT_HEIGHT,
    mapTreeAuto: true,
  };
}

function saveEditorLayout(): void {
  browserLocalStorage()?.setItem(EDITOR_LAYOUT_KEY, JSON.stringify({
    leftWidth,
    mapTreeHeight,
    mapTreeAuto,
  }));
}

function browserLocalStorage(): Storage | null {
  try {
    return typeof localStorage === "undefined" ? null : localStorage;
  } catch (error) {
    if (error instanceof Error) return null;
    return null;
  }
}

function clamp(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}
