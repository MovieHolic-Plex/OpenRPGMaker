import { setDatabasePreviewSurfaceActive, disposeDatabasePreviewsIn } from "./databasePreviewLifecycle";
import { disposeDatabasePanelPreviews } from "./database";
import "@/styles/database/index.css";
import { preloadRuntimeStyles } from "@/app/runtimeStyles";
import { disposeAppearanceSlots } from "@/editor/panels/databaseAppearanceSlots";
import type { DatabaseCollection } from "@/editor/databaseActions";
import { handleHistoryHotkey } from "@/editor/hotkeys";
import { hasOpenModalLayer, isTopModal, registerModal, unregisterModal } from "@/editor/ui/modalStack";
import { createSaveErrorPopover, saveErrorIcon } from "@/editor/ui/saveErrorPopover";
import { afterOpeningPaint } from "@/editor/ui/afterOpeningPaint";
import {
  closeDatabasePhoneSheet,
  databaseTabGroupLabel,
  lifeTabClosed,
  databaseTabLabel,
  databaseTabPath,
  getDatabaseActiveTab,
  isSpatialDatabaseTab,
  refreshDatabasePanel,
  renderDatabasePanel,
  setDatabaseActiveTab,
  switchDatabaseActiveTab,
  subscribeDatabaseActiveTab,
  type DatabaseTab,
} from "@/editor/panels/database";
import { createDatabaseAiBar, type DatabaseAiRecordRef } from "@/editor/panels/databaseAiBar";
import { createDatabaseModalDirtySession } from "@/editor/panels/databaseModalDirtySession";
import { worldCodexSessionFor } from "./worldCodexSession";
import { applyDatabaseChanges } from "@/editor/panels/databaseModalPersistence";
import { startModalDrag, stopModalDrag } from "@/editor/panels/databaseModalWindowDrag";
import { resetDatabaseRecordViewSession } from "@/editor/panels/databaseRecordViews";
import { disposeDatabaseCinematicsIn } from "@/editor/panels/databaseCinematicView";
import { inventoryCatalogSession, selectedRecordIdForSession, setSelectedRecordId } from "@/editor/panels/databaseRecordViewSession";
import { invalidateFarmSpatialConfirmationContext } from "@/editor/panels/databaseFarmSpatialView";
import { isStructureKitEditorOpen } from "@/editor/panels/structureKitEditorDialog";
import { isStructureObjectEditorOpen } from "@/editor/panels/structureObjectEditorDialog";
import { DATABASE_APPLY_BUTTON_HINT, DATABASE_FOOTER_ACTION_TEST_IDS, databaseFooterStatus, type DatabaseFooterStatus } from "@/editor/panels/databaseWorkbench";
import {
  createEditorModalDirtyCloseController,
  EDITOR_MODAL_DIRTY_DECISION,
  type EditorModalCloseAttempt,
  type EditorModalDirtyDecision,
} from "@/editor/panels/editorModalDirtyState";
import { buildSvgIcon, type SvgNodeSpec } from "@/editor/panels/tileToolbarIcons";
import { store } from "@/project/store";
import { el } from "@/util/dom";
import { toast } from "@/util/toast";
import { pendingHistoryLabels, undoMapEdit } from "@/editor/mapEditHistory";
import { openHelpModal } from "@/editor/panels/helpModal";
import { uiLabel } from "@/editor/uiCopy";
import { createConnectionsPanel } from "@/editor/panels/databaseConnectionsPanel";
import { getDatabaseSubLocation, subscribeDatabaseSubLocation } from "@/editor/panels/databaseWayfinding";
import { openCombatStudioModalLazy } from "@/editor/panels/combatStudioModalLazy";

// 창 컨트롤 아이콘 — 예전에는 "⇥ □ x" 텍스트 글리프였다. 글꼴에 따라 굵기·베이스라인이
// 제각각이고 x 는 소문자 엑스라 닫기 버튼으로 읽히지 않았다. 규격은 레일 아이콘과 같다
// (`tileToolbarIcons.ts`: 22×22 viewBox · stroke currentColor 1.8 · round cap/join).
type WindowIconName = "dock" | "undock" | "maximize" | "restore" | "close";

const WINDOW_ICONS: Record<WindowIconName, readonly SvgNodeSpec[]> = {
  dock: [
    { tag: "rect", attrs: { x: "3", y: "4", width: "16", height: "14", rx: "2" } },
    { tag: "path", attrs: { d: "M13 4v14" } },
  ],
  undock: [
    { tag: "rect", attrs: { x: "3", y: "4", width: "16", height: "14", rx: "2" } },
    { tag: "path", attrs: { d: "M9 4v14" } },
  ],
  maximize: [{ tag: "rect", attrs: { x: "4", y: "4", width: "14", height: "14", rx: "2" } }],
  restore: [
    { tag: "rect", attrs: { x: "3", y: "7", width: "12", height: "12", rx: "2" } },
    { tag: "path", attrs: { d: "M7 7V5a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-2" } },
  ],
  close: [{ tag: "path", attrs: { d: "M6 6l10 10M16 6L6 16" } }],
};

function windowIcon(name: WindowIconName): SVGSVGElement {
  const icon = buildSvgIcon(WINDOW_ICONS[name]);
  icon.setAttribute("class", "database-modal-icon");
  return icon;
}

/** 머리줄 ⋯ 메뉴 안 항목은 아이콘만으로는 무엇인지 모른다 — 아이콘 옆에 이름을 같이 그린다. */
function paintMenuItem(button: HTMLElement, icon: WindowIconName, label: string): void {
  button.replaceChildren(windowIcon(icon), el("span", { class: "database-modal-more-label", text: label }));
}

/** 헤더 브레드크럼 "그룹 › 탭" 을 현재 활성 탭으로 다시 쓴다. 개요처럼 그룹 밖 탭은 탭 이름만 남긴다. */
function writeCrumb(crumb: HTMLElement, tab: DatabaseTab): void {
  const group = databaseTabGroupLabel(tab);
  const path = databaseTabPath(tab);
  const section = getDatabaseSubLocation(tab);
  // 조각마다 목록 항목(li)이다 — 「›」 는 aria-hidden 이라, span 만 잇대면 화면 낭독기가 「파티직업」 처럼
  // 경계 없이 이어 읽었다(UI 감사 08-database-05). 구분자는 두 번째 항목부터 자기 항목 앞에 둔다.
  const items: HTMLElement[] = [];
  const item = (part: HTMLElement): HTMLElement => el("li", {
    children: [
      ...(items.length > 0 ? [el("span", { class: "database-modal-crumb-sep", text: "›", attrs: { "aria-hidden": "true" } })] : []),
      part,
    ],
  });
  if (group) items.push(item(el("span", { class: "database-modal-crumb-group", text: group })));
  // 생활 그룹이 닫혀 있으면(LIFE_SIM_ENABLED=false) 그룹 이름만 — 편집할 수 없는 탭 이름(「농사·작물」)을 위치처럼 보이지 않는다.
  for (const entry of lifeTabClosed(tab) ? [] : path) {
    items.push(item(el("span", { class: "database-modal-crumb-tab", text: databaseTabLabel(entry), dataset: { tab: entry } })));
  }
  // 세 번째 칸 — 구획을 가진 탭(시스템)이 보고 있는 구획. 마지막 칸이라 aria-current 로 알린다.
  if (section) {
    items.push(item(el("span", {
      class: "database-modal-crumb-section",
      text: section,
      attrs: { "aria-current": "location" },
      dataset: { section },
    })));
  }
  crumb.replaceChildren(el("ol", { class: "database-modal-crumb-list", children: items }));
  crumb.dataset.tab = tab;
}

type ActiveDatabaseModalHandle = {
  readonly navigate: (tab: DatabaseTab) => void;
  readonly onClose: Set<() => void>;
  readonly close: () => void;
  readonly requestClose: (attempt: EditorModalCloseAttempt) => void;
};

let activeModal: ActiveDatabaseModalHandle | null = null;

// 모달 내부의 다른 뷰(예: 트룹의 "전투 테스트" 버튼)가 모달을 닫아야 할 때 쓰는 훅.
// document.querySelector(...)?.remove()로 DOM만 뜯어내면 openDatabaseModal이 등록한
// document keydown 리스너 2개가 정리되지 않고 남는다(M11) — 반드시 이 훅을 통해서만 닫는다.
//
// "battleTest"는 읽기 행위이므로 dirty 세션 확인 없이 즉시 close()만 수행한다(리스너 정리가
// 목적) — discard는 하지 않는다. 자동 저장 모델이라 데이터는 이미 안전하다(C2와 정합).
// 그 외 reason은 controller.requestClose를 거친다. 푸터 「닫기」와 헤더 X 는 여기서
// 타지 않는다 — 스토어에 있는 편집은 바로 닫고, 설정집 초안만 프롬프트를 본다.
export function requestDatabaseModalClose(reason: EditorModalCloseAttempt | "battleTest"): void {
  if (!activeModal) return;
  if (reason === "battleTest") {
    activeModal.close();
    return;
  }
  activeModal.requestClose(reason);
}

type ParkedDatabaseModal = {
  readonly show: (options?: DatabaseModalOpenOptions) => void;
  readonly discard: () => void;
};

let parkedModal: ParkedDatabaseModal | null = null;
let parkingModal = false;

/** 자료집 묶음을 읽은 뒤 창까지 만들어 숨겨 둔다. 클릭은 그걸 보여 준다. */
export function prewarmDatabaseModal(): void {
  if (parkingModal || activeModal || parkedModal) return;
  if (typeof document === "undefined") return;
  parkingModal = true;
  try {
    openDatabaseModal();
  } catch {
    // 미리 만들기 실패는 클릭 때 보통 경로로 다시 연다.
  } finally {
    parkingModal = false;
  }
}

type DatabaseModalOpenOptions = {
  readonly onClose?: () => void;
  readonly deferInitialBody?: boolean;
};

export function openDatabaseModal(initialTab?: DatabaseTab, options?: DatabaseModalOpenOptions): void {
  // 제목 화면·상태 메뉴·전투 명령·시네마틱 미리보기가 런타임 시트를 쓴다.
  // 부팅 때 숨겨 만드는 창(prewarm)은 싣지 않는다 — 그러면 편집기 첫 화면이 다시 런타임 시트를 읽는다.
  if (!parkingModal) void preloadRuntimeStyles();
  if (parkedModal) {
    const parked = parkedModal;
    parkedModal = null;
    if (!initialTab) {
      parked.show(options);
      return;
    }
    parked.discard();
  }
  // Reuse the open session for cross-tab links; rebuilding it would discard staged cards.
  if (activeModal && document.querySelector("[data-testid='database-modal']")) {
    if (options?.onClose) activeModal.onClose.add(options.onClose);
    if (initialTab) activeModal.navigate(initialTab);
    return;
  }
  activeModal?.close();
  // close() 가 backdrop 을 지우지만, 혹시 핸들 없이 남은 고아 DOM 도 방어적으로 제거.
  const orphan = document.querySelector<HTMLElement>("[data-testid='database-modal']");
  if (orphan) {
    const orphanBody = orphan.querySelector<HTMLElement>(".database-modal-body");
    if (orphanBody) disposeDatabasePanelPreviews(orphanBody);
    disposeDatabasePreviewsIn(orphan);
    disposeDatabaseCinematicsIn(orphan);
    orphan.remove();
  }
  // Cross-record links establish selection before opening. Reset unrelated view state,
  // not the catalog target; apply the legacy equipment route after that reset.
  const requestedTab = initialTab ?? getDatabaseActiveTab();
  const catalogCollection = requestedTab === "equipment" ? "equipment"
    : requestedTab === "items" ? inventoryCatalogSession().collection : undefined;
  const catalogRecordId = catalogCollection ? selectedRecordIdForSession(catalogCollection) : undefined;
  resetDatabaseRecordViewSession();
  if (catalogCollection) {
    inventoryCatalogSession().collection = catalogCollection;
    setSelectedRecordId(catalogCollection, catalogRecordId);
  }
  if (initialTab) setDatabaseActiveTab(initialTab);
  let opener = document.activeElement instanceof HTMLElement ? document.activeElement : null;
  // Topbar rerenders can replace the opener while the modal remains mounted.
  let openerTestId = opener?.dataset.testid;
  const dirtySession = createDatabaseModalDirtySession({ deferred: parkingModal });
  // 사이드 도킹(M8): 모달⇄우측 도크 토글 상태. localStorage 에 저장돼 다음 오픈 시 복원된다.
  let dockMode = false;
  // 창 모드에서만 설치되는 Tab 트랩의 해제자. 도크 모드·닫기에서 반드시 호출한다.
  let disposeFocusTrap: () => void = () => {};

  const body = el("div", { class: "database-modal-body" });
  const codexSession = worldCodexSessionFor(body);
  const maximizeButton = el("button", {
    class: "database-modal-maximize",
    attrs: { type: "button", title: "전체 화면", "aria-label": "데이터베이스 전체 화면" },
    dataset: { testid: "database-modal-maximize" },
    children: [windowIcon("maximize")],
  }) as HTMLButtonElement;
  const closeButton = el("button", {
    class: "database-modal-close",
    attrs: { type: "button", title: "닫기", "aria-label": "데이터베이스 닫기" },
    dataset: { testid: "database-modal-close" },
    children: [windowIcon("close")],
  }) as HTMLButtonElement;
  const dockToggleButton = el("button", {
    class: "database-modal-dock-toggle",
    attrs: { type: "button", title: "사이드 도크로 전환", "aria-label": "사이드 도크로 전환" },
    dataset: { testid: "database-dock-toggle" },
    children: [windowIcon("dock")],
  }) as HTMLButtonElement;
  // 창 배치 2개·도움말·되돌리기는 한 번 정하거나 거의 안 누른다(btn-vqa-db PR 1, 오너 2026-11-24 「사용자는 많은 버튼을 원하지
  // 않는다」). 머리줄 ⋯ 하나 뒤로 모은다. 단추 요소와 testid 는 그대로라 기존 배선이 같은 요소를 잔다.
  paintMenuItem(dockToggleButton, "dock", "사이드 도크로");
  paintMenuItem(maximizeButton, "maximize", "전체 화면");
  const moreMenu = el("div", {
    class: "database-modal-more-menu",
    attrs: { role: "menu", "aria-label": "창·도움말" },
    dataset: { testid: "database-modal-more-menu" },
    children: [dockToggleButton, maximizeButton],
  });
  // 닫힌 채 시작한다. 속성으로 준다 — setMoreOpen 도 속성을 쓰므로 열림 판정이 한 곳에서 온다.
  moreMenu.hidden = true;
  const moreButton = el("button", {
    class: "database-modal-more",
    text: "⋯",
    attrs: { type: "button", title: "창 배치·도움말·되돌리기", "aria-label": "더 보기", "aria-haspopup": "menu", "aria-expanded": "false" },
    dataset: { testid: "database-modal-more" },
  }) as HTMLButtonElement;
  const setMoreOpen = (open: boolean): void => {
    moreMenu.hidden = !open;
    moreButton.setAttribute("aria-expanded", String(open));
  };
  moreButton.addEventListener("click", () => setMoreOpen(Boolean(moreMenu.hidden)));
  moreMenu.addEventListener("click", (event) => {
    if (event.target instanceof Element && event.target.closest("button")) setMoreOpen(false);
  });
  const windowControls = el("div", {
    class: "database-modal-controls",
    children: [moreButton, moreMenu, closeButton],
  });
  // 메뉴 밖을 누르면 닫는다 — 열린 채로 두면 다음 칸을 편집하는 내내 오른쪽 칸을 가린다(실제 앱 캡처 2026-11-24).
  const closeMoreOnOutside = (event: Event): void => {
    if (!moreMenu.hidden && event.target instanceof Node && !windowControls.contains(event.target)) setMoreOpen(false);
  };
  // ── AI 연결(M7): 제목 옆 ✨ AI 토글 → 헤더 아래 인라인 바. 진행·도구 결과·답변을 바 안에
  // 그린다(databaseAiBar.ts). 채팅 패널은 이 모달 뒤에 가려지므로 「패널에서 확인하세요」로
  // 끝내지 않는다.
  const aiBar = createDatabaseAiBar({
    context: () => ({ tab: getDatabaseActiveTab(), record: selectedDatabaseRecordRef() }),
    deps: {
      // 검토 카드의 「이동 →」. 컬렉션 이름은 모델이 아니라 diff 가 만든 것이지만, 탭으로 넘기기 전에
      // 실제 프로젝트 키인지 확인한다 — 없는 탭으로 전환하면 본문이 빈 화면이 된다.
      navigate: (collection, recordId) => {
        if (collection === "opening") {
          switchDatabaseActiveTab("opening", body);
          refreshDatabasePanel(body);
          return;
        }
        const database = store.getCurrent().database as unknown as Record<string, unknown>;
        // 유효하지 않으면 조용히 무시하지 않는다 — 버튼을 눌렀는데 아무 일도 안 일어나면
        // 사용자는 UI 가 멈춘 줄 안다. 같은 실패의 다른 경로는 이미 토스트로 말한다.
        if (!(collection in database)) {
          toast(`'${collection}' 은(는) 열 수 있는 탭이 아닙니다. 변경 내용은 그대로 있습니다.`, "error");
          return;
        }
        const target = collection as DatabaseCollection;
        setSelectedRecordId(target, recordId, { reveal: true });
        switchDatabaseActiveTab(target as DatabaseTab, body);
        refreshDatabasePanel(body);
      },
    },
  });
  const aiToggleButton = aiBar.toggle;
  // 현재 위치 브레드크럼 — 레일에서 한 그룹만 펼쳐지므로 "어디를 편집하고 있나" 는 헤더가
  // 답해야 한다. 활성 탭 구독으로 레일 클릭·G006 점프·Ctrl+T 순환을 전부 따라간다.
  const crumb = el("nav", {
    class: "database-modal-crumb",
    attrs: { "aria-label": "현재 위치" },
    dataset: { testid: "database-modal-crumb" },
  });
  writeCrumb(crumb, getDatabaseActiveTab());
  // 오른쪽 「연결」 칸 — 선택 레코드를 어디서 쓰는지·무엇을 확인할지. 이동은 AI 검토 카드와 같은 경로다.
  const connections = createConnectionsPanel((target) => {
    switchDatabaseActiveTab(target.collection === "equipment" ? "items" : target.collection as DatabaseTab, body);
    refreshDatabasePanel(body);
    connections.paint(getDatabaseActiveTab());
  });
  // 구획이 바뀌는 것(시스템 탭 안 이동)은 활성 탭이 안 바뀌어도 크럼에 닿아야 한다.
  const unsubscribeSubLocation = subscribeDatabaseSubLocation(() => writeCrumb(crumb, getDatabaseActiveTab()));
  // 조수가 쓰는 동안 열려 있는 공간 탭은 다시 그리지 않고 변경 수만 알린다(qa1124 오너 10·11:
  // «실시간 렌더링이 없어야 렉이 안 걸린다», «공간은 90% 조수만 쓴다»). 공간 셀은 부분 갱신이 없어 재렌더 한 번이
  // 셀 전체 재구성이다. 칩은 머리줄 고정 자리에 두어 낙은 화면을 믿지 않게 한다.
  let deferredSpatialChanges = 0;
  const deferredChip = el("button", {
    class: "database-deferred-refresh",
    attrs: { type: "button", hidden: "" },
    dataset: { testid: "spatial-deferred-refresh" },
  });
  const clearDeferredSpatial = (): void => {
    deferredSpatialChanges = 0;
    deferredChip.hidden = true;
  };
  const deferSpatialRefresh = (): void => {
    deferredSpatialChanges += 1;
    deferredChip.textContent = `↻ 새 변경 ${deferredSpatialChanges}건`;
    deferredChip.title = `조수가 바꾼 ${deferredSpatialChanges}건을 아직 다시 그리지 않았습니다. 누르면 새로 고칩니다.`;
    deferredChip.hidden = false;
  };
  const unsubscribeActiveTab = subscribeDatabaseActiveTab((tab) => {
    // 탭을 옮기면 새 탭을 지금 상태로 그린다 — 보류한 변경은 그 렌더에 담긴다.
    clearDeferredSpatial();
    writeCrumb(crumb, tab);
    aiBar.refreshContext();
    connections.paint(tab);
  });
  const slimStorageKey = "oprn:db-combat-separated";
  let combatSeparated = false;
  try {
    combatSeparated = window.localStorage.getItem(slimStorageKey) === "1";
  } catch {
    combatSeparated = false;
  }
  const syncCombatSeparated = (): void => {
    body.classList.toggle("is-combat-separated", combatSeparated);
    slimCombatToggleBtn.textContent = combatSeparated ? "전투 탭 숨김 ON (14탭)" : "전투 분리(슬림)";
    slimCombatToggleBtn.setAttribute("aria-pressed", String(combatSeparated));
  };
  const slimCombatToggleBtn = el("button", {
    class: "db-cs-db-header-pill",
    attrs: {
      type: "button",
      title: "자료집에서 전투 9개 탭을 접고 이야기·파티·아이템만 심플하게 봅니다 (전투는 전투 스튜디오에서 전담)",
      "aria-pressed": String(combatSeparated),
    },
    dataset: { testid: "database-slim-combat-toggle" },
    text: "전투 분리(슬림)",
    on: {
      click: () => {
        combatSeparated = !combatSeparated;
        try {
          if (combatSeparated) window.localStorage.setItem(slimStorageKey, "1");
          else window.localStorage.removeItem(slimStorageKey);
        } catch {
          // 무시
        }
        syncCombatSeparated();
      },
    },
  });
  syncCombatSeparated();

  const openCombatStudioBtn = el("button", {
    class: "db-cs-db-header-pill is-primary",
    attrs: {
      type: "button",
      title: "전투 스튜디오 열기 — 전투 엔진·손맛·보스 패턴·RTS·격자 SRPG 전용 워크벤치 (Alt+B)",
    },
    dataset: { testid: "database-open-combat-studio" },
    text: "⚔ 전투 스튜디오",
    on: {
      click: () => {
        const curTab = getDatabaseActiveTab();
        if (curTab === "items") {
          openCombatStudioModalLazy({ section: "actionFeel", actionFeelMode: "weapons", weaponId: selectedRecordIdForSession("equipment") });
        } else if (curTab === "skills") {
          openCombatStudioModalLazy({ section: "actionFeel", actionFeelMode: "skills", skillId: selectedRecordIdForSession("skills") });
        } else if (curTab === "enemies") {
          openCombatStudioModalLazy({ section: "enemies", enemyId: selectedRecordIdForSession("enemies") });
        } else if (curTab === "factions") {
          openCombatStudioModalLazy({ section: "rts" });
        } else if (curTab === "troops") {
          openCombatStudioModalLazy({ section: "troops" });
        } else if (curTab === "battleCommands") {
          openCombatStudioModalLazy({ section: "battleCommands" });
        } else if (curTab === "elements") {
          openCombatStudioModalLazy({ section: "rules", rulesMode: "elements" });
        } else if (curTab === "states") {
          openCombatStudioModalLazy({ section: "rules", rulesMode: "states" });
        } else {
          openCombatStudioModalLazy({ section: "arch" });
        }
      },
    },
  });

  const header = el("header", {
    class: "database-modal-header",
    children: [
      // 창 제목이 라벨 정본(uiCopy)을 우회하면 명령 팔레트·도움말은 「자료집」, 정작 열린 창은
      // 다른 이름이 된다. 라벨 정본을 쓴다.
      el("div", { class: "database-modal-heading", children: [el("h2", { text: databaseSurfaceLabel() }), crumb] }),
      deferredChip,
      slimCombatToggleBtn,
      openCombatStudioBtn,
      aiToggleButton,
      windowControls,
    ],
  });
  const backdrop = el("div", {
    class: "database-modal-backdrop",
    attrs: { role: "presentation" },
    dataset: { testid: "database-modal" },
    children: [
      el("section", {
        class: "database-modal-window",
        attrs: { role: "dialog", "aria-modal": "true", "aria-label": databaseSurfaceLabel() },
        children: [header, aiBar.element, body],
      }),
    ],
  });
  backdrop.addEventListener("pointerdown", closeMoreOnOutside);

  // 데이터베이스 모달이 열려 있어도 Ctrl+Z/Y 로 undo/redo 하고, 복원된 프로젝트 상태를
  // 패널에 다시 반영한다(입력 필드 포커스 중에는 브라우저 텍스트 undo 우선 — 가드 유지).
  const handleHistoryKeyDown = (event: KeyboardEvent): void => {
    // 도크는 맵이 히스토리 키를 갖는다. 여기서도 처리하면 document 리스너와
    // EditScene 이 한 번의 Ctrl+Z 로 undo 를 두 번 호출한다.
    if (dockMode) return;
    // 구조물 편집기가 떠 있으면 undo/redo 를 통째로 넘긴다. undo 는 프로젝트를 갈아치우므로
    // 편집기가 보고 있던 킷이 사라지고, 그 뒤의 칠하기가 전부 헛일이 된다.
    // (편집기를 닫은 다음에는 평소대로 되돌릴 수 있다.)
    if (isStructureKitEditorOpen() || isStructureObjectEditorOpen()) return;
    // undo/redo 후에도 부분 갱신 경로를 타서 스크롤/선택/검색 상태를 보존한다.
    if (handleHistoryHotkey(event)) {
      refreshDatabasePanel(body);
      syncUndoButton();
    }
  };
  // ── 열린 모달의 실시간 갱신(M7): AI(채팅 패널)나 외부 경로가 store 를 바꾸면
  // 열린 모달을 부분 갱신한다(undo 경로와 같은 refreshDatabasePanel — 스크롤/선택/검색 보존).
  let modalClosed = false;
  let isParked = parkingModal;
  let staleWhileParked = false;
  let refreshQueued = false;
  const scheduleModalRefresh = (): void => {
    if (isParked) {
      staleWhileParked = true;
      return;
    }
    // rAF 디바운스 1회: 한 프레임에 여러 emit(연속 store.update)이 와도 재렌더는 한 번.
    if (refreshQueued) return;
    refreshQueued = true;
    const run = (): void => {
      refreshQueued = false;
      if (modalClosed || isParked) return;
      clearDeferredSpatial();
      // 프레임 시점 재판정: blur/change 커밋이 유발한 갱신은 구독 시점엔 activeElement 가
      // <body> 여도, rAF 까지 오면 다음 필드로 포커스가 정착해 있다. 편집 중이면 보류로 전환.
      // 버튼 클릭 직전의 유예 창도 막는다 — 재렌더가 버튼을 분리해 클릭이 유실되는 경로(qa-troops).
      if (isEditingInsideModalBody() || withinInteractionGrace()) {
        pendingRefresh = true;
        scheduleGraceFlush();
        return;
      }
      refreshDatabasePanel(body);
    };
    if (typeof requestAnimationFrame === "function") requestAnimationFrame(run);
    else run();
  };
  // 모달 자신이 유발한 변경 가드: DB 폼의 텍스트 필드는 keystroke 마다 store.update 를
  // 발화한다 — 그때마다 본문 전체를 재렌더하면 입력 포커스를 잃는다. 편집 중인 컨트롤이
  // 모달 본문 안에 있으면 스킵한다(그 뷰의 rerender 콜백이 자체 갱신을 책임진다).
  const isEditingInsideModalBody = (): boolean => {
    const active = typeof document !== "undefined" ? document.activeElement : null;
    if (!(active instanceof HTMLElement) || !body.contains(active)) return false;
    const tag = active.tagName;
    return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || active.isContentEditable === true;
  };
  // 포커스 전이 과민 방지: change 커밋형 필드(number/textarea)는 다음 필드로 포커스가
  // 옮겨가는 blur 순간에 store.update 를 발화하는데, 그 순간 activeElement 는 일시적으로
  // <body> 다. 그 틈에 재렌더하면 사용자가 막 타이핑을 시작한 필드가 분리된다(qa-crops
  // 회귀). 마지막 상호작용으로부터 짧은 유예(grace) 안의 갱신은 편집 중으로 간주한다.
  const INTERACTION_GRACE_MS = 400;
  let lastInteractionAt = 0;
  const bumpInteraction = (): void => {
    lastInteractionAt = Date.now();
  };
  for (const type of ["pointerdown", "keydown", "input"] as const) {
    body.addEventListener(type, bumpInteraction, true);
  }
  const withinInteractionGrace = (): boolean => Date.now() - lastInteractionAt < INTERACTION_GRACE_MS;
  // 편집 중 스킵된 갱신은 버리지 않고 보류했다가(pendingRefresh) 포커스가 본문을
  // 떠날 때 반영한다 — 편집 도중 도착한 AI/외부 변경이 영구 stale 되는 것 방지(3파 리뷰 Medium).
  let pendingRefresh = false;
  const flushPendingRefresh = (): void => {
    if (!pendingRefresh || modalClosed) return;
    pendingRefresh = false;
    scheduleModalRefresh();
  };
  // grace 기간에 보류된 갱신은 상호작용이 멈춘 뒤에도 플러시한다 — focusout 이
  // 본문 밖으로 일어나지 않는 경로(필드 간 이동만 하다 멈춤)의 stale 방지.
  let graceFlushTimer: ReturnType<typeof setTimeout> | null = null;
  const scheduleGraceFlush = (): void => {
    if (graceFlushTimer !== null) return;
    graceFlushTimer = setTimeout(() => {
      graceFlushTimer = null;
      if (modalClosed) return;
      if (!pendingRefresh) return;
      if (isEditingInsideModalBody() || withinInteractionGrace()) {
        scheduleGraceFlush();
        return;
      }
      flushPendingRefresh();
    }, INTERACTION_GRACE_MS + 50);
  };
  installRecordSwitchGuard(body);
  body.addEventListener("focusout", () => {
    // focusout 시점엔 activeElement 가 아직 이전 값일 수 있어 rAF 뒤에 재판정한다.
    if (typeof requestAnimationFrame === "function") requestAnimationFrame(() => { if (!isEditingInsideModalBody()) flushPendingRefresh(); });
    else if (!isEditingInsideModalBody()) flushPendingRefresh();
  });
  const unsubscribeStore = store.subscribe((_project, change) => {
    // A project switch ends this modal's snapshot/draft ownership. Never allow
    // its Save or Discard actions to write the previous project into the new one.
    // 닫기는 유지하되 **말없이 사라지지는 않는다** — 편집 중이던 사용자에게 모달이 이유
    // 없이 증발한 것처럼 보였다. dirty 프롬프트를 띄울 수는 없다(그 사이 다른 프로젝트가
    // 이미 current 다 — 저장도 되돌리기도 잘못된 프로젝트에 쓰게 된다).
    if (change.projectSwitch) {
      const hadUnsaved = dirtySession.isDirty();
      close();
      toast(
        hadUnsaved
          ? "프로젝트가 바뀌어 데이터베이스를 닫았습니다. 저장하지 않은 편집은 이전 프로젝트에 남아 있습니다."
          : "프로젝트가 바뀌어 데이터베이스를 닫았습니다.",
        hadUnsaved ? "error" : "ok"
      );
      return;
    }
    if (change.scope !== "database" && change.scope !== "project") return;
    if (isParked) {
      staleWhileParked = true;
      return;
    }
    syncUndoButton();
    // 연결 칸은 읽기 전용이라 편집 중에도 다시 그려도 입력을 빼앗지 않는다.
    connections.paint(getDatabaseActiveTab());
    if (change.origin === "ai" && isSpatialDatabaseTab(getDatabaseActiveTab())) {
      deferSpatialRefresh();
      return;
    }
    if (isEditingInsideModalBody() || withinInteractionGrace()) {
      pendingRefresh = true;
      scheduleGraceFlush();
      return;
    }
    scheduleModalRefresh();
  });
  deferredChip.addEventListener("click", () => {
    clearDeferredSpatial();
    refreshDatabasePanel(body);
  });
  const onClose = new Set(options?.onClose ? [options.onClose] : []);
  const close = (): void => {
    if (modalClosed) return;
    modalClosed = true;
    disposeAppearanceSlots();
    if (graceFlushTimer !== null) clearTimeout(graceFlushTimer);
    // End pending housing confirmation ownership with the modal session itself.
    invalidateFarmSpatialConfirmationContext();
    unsubscribeCodex();
    unsubscribeAutoSave();
    saveErrorDetails.dispose();
    unsubscribeStore(); // 구독 해제 — 리스너 누수 금지(1파 M11 교훈).
    unsubscribeActiveTab();
    unsubscribeSubLocation();
    aiBar.dispose();
    setDatabasePreviewSurfaceActive(backdrop, false);
    disposeDatabasePanelPreviews(body);
    disposeDatabasePreviewsIn(backdrop);
    disposeDatabaseCinematicsIn(backdrop);
    backdrop.remove();
    unregisterModal(backdrop);
    disposeFocusTrap();
    document.removeEventListener("keydown", handleModalKeyDown);
    document.removeEventListener("keydown", handleHistoryKeyDown);
    stopModalDrag();
    activeModal = null;
    const returnTarget = opener?.isConnected ? opener : openerTestId
      ? Array.from(document.querySelectorAll<HTMLElement>("[data-testid]")).find(node => node.dataset.testid === openerTestId)
      : undefined;
    // 내 위(또는 아래)에 아직 모달 층이 살아 있으면 포커스를 그쪽에서 빼앗지 않는다
    // — 이벤트 에디터(eventEditor/modal.ts)가 쓰는 것과 같은 가드.
    if (returnTarget?.isConnected && !hasOpenModalLayer()) returnTarget.focus();
    for (const callback of onClose) callback();
    onClose.clear();
  };
  const hideDirtyPrompt = (): void => {
    dirtyPrompt.replaceChildren();
    syncFooterVisibility();
  };
  const saveAndMarkClean = async (): Promise<boolean> => {
    // 플래그는 commit()/refresh 가 codex 구독을 통해 플래그를 도로 내린 **뒤에** 세운다.
    // 이 흐름이 쓰는 문구는 autosave 구독의 재도색보다 우선한다(아래 paintFooterStatus 참고).
    if (!codexSession.commit()) {
      switchDatabaseActiveTab("worldCodex", body);
      refreshDatabasePanel(body);
      manualStatusShown = true;
      writeFooterStatus({ text: codexSession.state.editError || "설정집 문서 내용을 확인하세요.", kind: "error" });
      return false;
    }
    refreshDatabasePanel(body);
    manualStatusShown = true;
    writeFooterStatus({ text: "변경 내용을 저장하는 중입니다.", kind: "pending" });
    const saved = await applyDatabaseChanges(writeFooterStatus);
    if (saved) dirtySession.markClean();
    return saved;
  };
  const handleDirtyDecision = (decision: EditorModalDirtyDecision): void => {
    switch (decision) {
      case EDITOR_MODAL_DIRTY_DECISION.Save:
        // 설정집 초안이 커밋되면 닫는다. 임시 세션처럼 파일에 쓰지 못해도 편집은 세션에 남았고, 그 사실은
        // 상태 줄 한 곳이 말한다 — 창을 붙잡아 두면 「저장하고 닫기」가 아무 일도 안 한 것처럼 보였다.
        void saveAndMarkClean().then((saved) => {
          if (saved || !codexSession.isDirty()) close();
        });
        return;
      case EDITOR_MODAL_DIRTY_DECISION.Discard:
        codexSession.discard();
        dirtySession.discard();
        // 복구한 상태를 **즉시** 원격에 밀어 넣는다. 진행 중이던 flush 는 제출 시점의
        // 프로젝트를 고정 전송하므로, 가만두면 방금 버린 내용이 원격에 먼저 확정되고
        // 복구본의 반영은 4초 자동저장에 달린다 — 그 전에 탭을 닫으면 「버린」 내용이
        // 원격 정본으로 남는다. 실패는 autosave 재시도/상태 칩이 이어받는다.
        void store.flush().catch(() => undefined);
        close();
        return;
      case EDITOR_MODAL_DIRTY_DECISION.KeepEditing: {
        // 「계속 편집」은 편집하던 칸으로 돌아간다. 예전에는 닫기(×)로 가서, 한 번 더 Enter 를 누르면
        // 방금 계속하겠다고 한 창이 닫혔다(J-p6-keyboard-17).
        hideDirtyPrompt();
        const back = promptReturnFocus;
        promptReturnFocus = null;
        if (back?.isConnected && windowEl?.contains(back)) back.focus();
        else closeButton.focus();
        return;
      }
    }
  };
  let promptReturnFocus: HTMLElement | null = null;
  const showDirtyPrompt = (attempt: EditorModalCloseAttempt): EditorModalDirtyDecision => {
    const active = document.activeElement;
    if (!promptReturnFocus && active instanceof HTMLElement && windowEl?.contains(active)) promptReturnFocus = active;
    dirtyPrompt.replaceChildren(renderDirtyPrompt(attempt, handleDirtyDecision));
    syncFooterVisibility();
    // 띠가 뜨면 포커스는 띠의 첫 단추(안전한 「계속 편집」)로 간다 — 그대로 두면 키보드 사용자는 Tab 으로
    // 띠를 찾아가야 했다(J-p6-keyboard-04).
    dirtyPrompt.querySelector<HTMLElement>("button")?.focus();
    return EDITOR_MODAL_DIRTY_DECISION.KeepEditing;
  };
  const controller = createEditorModalDirtyCloseController({
    // 레코드 편집은 키 입력 순간 스토어에 반영되고 자동 저장이 이어받는다. 닫기를 붙잡는 것은 스토어
    // 밖에 있는 설정집 카드 초안뿐이다 — Escape·바깥 클릭·X가 모두 같은 규칙으로 닫는다
    // (J-p2-power-user-02·07: Escape 만 결정 띠를 강요하고 X 는 바로 닫았다).
    isDirty: () => codexSession.isDirty(),
    promptUnsavedChanges: showDirtyPrompt,
    save: () => {
      void saveAndMarkClean();
    },
    discard: () => { codexSession.discard(); dirtySession.discard(); },
    close,
  });

  activeModal = { close, onClose, requestClose: controller.requestClose, navigate: (tab) => switchDatabaseActiveTab(tab, body) };
  // 도크 모드에서는 최대화·드래그를 비활성, 바깥 클릭 닫기도 끈다(맵 조작이 곧 바깥 클릭).
  maximizeButton.addEventListener("click", () => {
    if (dockMode) return;
    toggleMaximizedDatabaseModal(maximizeButton);
  });
  header.addEventListener("dblclick", () => {
    if (dockMode) return;
    toggleMaximizedDatabaseModal(maximizeButton);
  });
  backdrop.addEventListener("mousedown", (event) => {
    if (dockMode) return;
    controller.handleBackdropMouseDown(event, backdrop);
  });
  // 도크는 모달이 아니다 — Esc 는 맵(화면 밀기·선택 해제)의 몫이고, 도크 패널은 X 로 닫는다.
  // 예전에는 이 리스너에 도크 가드가 없어서 포커스가 맵에 있어도 Esc 한 번에 도크가 통째로
  // 닫혔다(2026-09-19 리뷰 P0-3a). 창 모드에서는 modalStack 에 등록돼 있으므로 이 핸들러가
  // hasOpenModalLayer() 로 스스로 물러나고, 실제 Esc 는 스택의 최상층 라우팅이 가져간다.
  const handleModalKeyDown = (event: KeyboardEvent): void => {
    if (dockMode) return;
    // Ctrl/Cmd+K 는 어디서나 명령 팔레트다(툴팁·도움말이 전역 단축키로 안내한다). 전역 리스너는 모달 층이 있으면
    // 키를 먹기만 하고 열지 않아, 자료집 안에서는 아무 일도 일어나지 않았다(J-p6-keyboard-03). 자료집이 최상층일 때만
    // 팔레트를 자료집 위에 연다 — 그 위에 다른 대화상자가 있으면 그쪽 몸이다.
    if ((event.ctrlKey || event.metaKey) && !event.altKey && !event.shiftKey && event.key.toLowerCase() === "k") {
      if (!isTopModal(backdrop) || document.querySelector("[data-testid='command-palette']")) return;
      event.preventDefault();
      // 정적 import 는 명령 레지스트리 전체를 자료집 묶음에 끌어온다(초기화 순환 위험) — 열 때 읽는다.
      void import("@/editor/panels/commandPalette").then((module) => module.requestCommandPalette());
      return;
    }
    // 스택이 어떤 이유로든 이 층을 놓쳤을 때를 위한 대비책. 전체 화면 복원이 먼저다.
    if (event.key === "Escape" && !event.defaultPrevented && !hasOpenModalLayer()) {
      if (exitMaximizedDatabaseModal(maximizeButton)) {
        event.preventDefault();
        return;
      }
    }
    controller.handleKeyDown(event);
  };
  document.addEventListener("keydown", handleModalKeyDown);
  document.addEventListener("keydown", handleHistoryKeyDown);
  const footerStatusText = el("span");
  const saveErrorButton = el("button", {
    class: "database-save-error-button",
    attrs: { type: "button", title: "저장 실패 상세", "aria-label": "저장 실패 상세", hidden: "" },
    dataset: { testid: "database-save-error" },
    children: [saveErrorIcon(), el("span", { text: "저장 실패" })],
  });
  const saveErrorDetails = createSaveErrorPopover(saveErrorButton);
  const footerStatus = el("div", {
    class: "database-footer-status",
    attrs: { "aria-live": "polite" },
    dataset: { testid: "db-footer-status" },
    children: [footerStatusText, saveErrorButton],
  });
  const writeFooterStatus = (status: DatabaseFooterStatus): void => {
    const failed = status.kind === "error";
    footerStatusText.textContent = failed ? "" : status.text;
    footerStatus.dataset.statusKind = status.kind;
    saveErrorButton.hidden = !failed;
    saveErrorDetails.setMessage(failed ? status.text : null);
    // 「지금 저장」은 저장이 실패했거나 설정집 카드 초안이 남았을 때만 보인다 — 평소에는 자동 저장과 같은 일이다
    // (btn-vqa-db PR 1, 오너 2026-11-24 「사용자는 많은 버튼을 원하지 않는다」). 단추·testid·배선은 그대로다.
    if (applyButton) setShown(applyButton, failed || codexSession.isDirty());
    syncFooterVisibility();
  };
  // 설정집 카드 초안이 우선, 그다음이 store 의 autosave 상태. 둘 다 여기 한 곳에서만 칠한다
  // — 예전처럼 두 구독자가 textContent 를 각자 덮으면 비동기 저장 결과가 지워진다.
  //
  // "지금 저장"이 쓴 결과 문구("적용하고 온라인에 저장했습니다" 등)는 붙잡아 둔다. flush 는
  // 끝나면서 autosave 상태도 함께 움직이므로, 가만두면 방금 띄운 결과가 곧바로
  // "자동 저장됨"으로 지워진다(원래 코드가 codexDraftPending 가드로 지키던 계약).
  let manualStatusShown = false;
  const paintFooterStatus = (): void => {
    // 실패는 언제나 이긴다 — 이 결함(P0-4)의 본체가 "실패를 성공으로 말하던 것"이다.
    if (manualStatusShown && store.getAutoSaveState().kind !== "error") return;
    manualStatusShown = false;
    const status = codexSession.isDirty()
      ? ({ text: "설정집 문서 저장 전", kind: "pending" } as const)
      : databaseFooterStatus(store.getAutoSaveState());
    writeFooterStatus(status);
    // 저장하지 않는 세션에서 파란 「지금 저장」 은 옆의 「저장되지 않습니다」 와 모순이다(2026-09-24 visual QA).
    // 버튼은 남기되(편집 확정은 여전히 한다) 주 버튼 무게를 내린다.
    applyButton?.classList.toggle("primary", status.kind !== "info");
  };
  let applyButton: HTMLElement | null = null;
  let footerEl: HTMLElement | null = null;
  // 발 줄에 보일 것(저장 단추·닫기 결정 띠)이 없으면 발 줄을 통째로 접는다 — 빈 52px 띠를 남기지 않는다.
  function syncFooterVisibility(): void {
    if (!footerEl) return;
    setShown(footerEl, !(applyButton?.hidden ?? true) || dirtyPrompt.childElementCount > 0);
  }
  // 발 줄·단추 CSS 가 display 를 정해 hidden 속성만으로는 안 숨는다 — 인라인 display 도 함께 끈다.
  function setShown(node: HTMLElement, shown: boolean): void {
    node.hidden = !shown;
    node.style.display = shown ? "" : "none";
  }
  paintFooterStatus();
  // 설정집 초안이 움직이면 사용자가 이미 다음 작업으로 넘어간 것 — 붙잡아 둔 문구를 놓는다.
  const unsubscribeCodex = codexSession.subscribe(() => {
    manualStatusShown = false;
    paintFooterStatus();
  });
  // 모달이 열려 있는 동안 톱바 저장 칩은 가려진다 — 실패를 여기서 말하지 않으면 아무도 말하지 않는다.
  const unsubscribeAutoSave = store.subscribeAutoSave(paintFooterStatus);
  const dirtyPrompt = el("div", {
    class: "database-modal-dirty-prompt-region",
    dataset: { testid: "database-dirty-prompt-region" },
  });
  // 레코드 편집 되돌리기(Ctrl+Z). 닫기 프롬프트의 「열 때 상태로 복구」와는 **범위가 다른**
  // 연산이라 낱말도 분리한다 — 이건 한 단계, 저건 세션 전체다.
  const undoButton = el("button", {
    class: "database-footer-button tertiary",
    text: "되돌리기",
    attrs: { type: "button", title: "마지막 편집을 한 단계 되돌립니다 (Ctrl+Z)" },
    dataset: { testid: "database-footer-undo" },
    on: {
      click: () => {
        if (!undoMapEdit()) {
          toast("되돌릴 편집이 없습니다.", "error");
          return;
        }
        refreshDatabasePanel(body);
        syncUndoButton();
      },
    },
  }) as HTMLButtonElement;
  const syncUndoButton = (): void => {
    const label = pendingHistoryLabels().undo;
    undoButton.disabled = !label;
    undoButton.setAttribute("aria-disabled", String(!label));
    undoButton.title = label ? `되돌리기: ${label} (Ctrl+Z)` : "되돌릴 편집이 없습니다";
  };
  syncUndoButton();
  // 레코드 편집은 키 입력 순간에 이미 스토어에 들어간다. 자동 저장이 그 값을 남기므로
  // 헤더 X 가 「세션이 더럽다」는 이유만으로 멈추면, 선택지가 52px 푸터에 묻힌 채
  // 창이 안 닫힌다. 스토어 밖인 설정집 카드 초안만 묻고, 그 상태에서 한 번 더 누르면
  // 초안을 커밋하고 닫는다(커밋이 거절되면 오류를 남기고 연 채로 둔다).
  const dismissKeepingEdits = (): void => {
    if (!codexSession.isDirty()) {
      close();
      return;
    }
    if (dirtyPrompt.childElementCount > 0) {
      void saveAndMarkClean().then(() => {
        if (!codexSession.isDirty()) close();
      });
      return;
    }
    controller.requestClose("x");
  };
  closeButton.addEventListener("click", dismissKeepingEdits);
  // 도움말·되돌리기는 머리줄 ⋯ 안으로 간다(Ctrl+Z 는 그대로). 발 줄에는 저장 결정만 남는다.
  moreMenu.append(
    el("button", {
      class: "database-footer-button tertiary database-footer-help",
      text: "도움말",
      attrs: { type: "button" },
      dataset: { testid: "database-footer-help" },
      // 예전에는 동어반복 토스트가 전부였다. 실제 DB 도움말 문서가 이미 있다.
      on: { click: () => openHelpModal("database") },
    }),
    undoButton,
  );
  const footer = footerEl = el("footer", {
    class: "database-modal-footer",
    children: [
      footerStatus,
      dirtyPrompt,
      applyButton = el("button", {
        class: "database-footer-button primary",
        text: "지금 저장",
        attrs: { type: "button", title: DATABASE_APPLY_BUTTON_HINT },
        dataset: { testid: DATABASE_FOOTER_ACTION_TEST_IDS.apply },
        on: {
          click: () => {
            hideDirtyPrompt();
            void saveAndMarkClean();
          },
        },
      }),
    ],
  });
  const windowEl = backdrop.querySelector(".database-modal-window");
  if (windowEl instanceof HTMLElement) {
    header.addEventListener("mousedown", (event) => {
      if (dockMode) return;
      startModalDrag(windowEl, event);
    });
  }
  windowEl?.append(footer);
  // 개선안(2026-09-27): 저장 상태는 헤더 오른쪽(AI 단추 앞)에 작은 표시로 선다 — 목업의 「자동 저장됨」.
  // 같은 요소를 옮길 뿐이라 db-footer-status testid·aria-live·문구 계약은 그대로다.
  header.insertBefore(footerStatus, aiToggleButton);
  header.insertBefore(saveErrorDetails.panel, aiToggleButton);
  paintFooterStatus(); // 주 버튼 무게는 버튼이 생긴 뒤에야 칠할 수 있다.
  // ── 사이드 도킹(M8): 백드롭 투명·포인터 통과 + 창 우측 고정. 맵 캔버스는 그대로 조작 가능. ──
  const applyDockMode = (next: boolean): void => {
    if (!(windowEl instanceof HTMLElement)) return;
    dockMode = next;
    writeStoredDockMode(next);
    backdrop.classList.toggle("is-docked", next);
    if (next) {
      // 드래그/최대화가 남긴 상태를 정리하고 우측 고정으로 전환한다.
      stopModalDrag();
      windowEl.classList.remove("maximized", "floating");
      windowEl.style.position = "";
      windowEl.style.left = "";
      windowEl.style.top = "";
      windowEl.style.width = "";
      windowEl.style.height = "";
      windowEl.style.maxWidth = "";
      windowEl.style.maxHeight = "";
      paintMenuItem(maximizeButton, "maximize", "전체 화면");
      // 도크는 모달이 아니다 — 포커스를 가두지 않고 맵과 병행 조작하는 보조 패널.
      windowEl.setAttribute("role", "complementary");
      windowEl.removeAttribute("aria-modal");
    } else {
      windowEl.setAttribute("role", "dialog");
      windowEl.setAttribute("aria-modal", "true");
    }
    maximizeButton.disabled = next;
    maximizeButton.setAttribute("aria-disabled", String(next));
    paintMenuItem(dockToggleButton, next ? "undock" : "dock", next ? "창 모드로" : "사이드 도크로");
    const label = next ? "창 모드로 복원" : "사이드 도크로 전환";
    dockToggleButton.setAttribute("title", label);
    dockToggleButton.setAttribute("aria-label", label);
    syncModalLayer(next);
  };

  // modalStack 은 Escape 소유권의 정본이다. 창 모드일 때만 등록한다 — 도크는 스스로
  // `role="complementary"` 로 "모달 아님"을 선언하므로 층에 끼면 맵의 Esc·단축키를 빼앗는다.
  const requestModalEscape = (): void => {
    if (modalClosed) return;
    // modalStack 은 닫기가 거절돼도(계속 편집) 자기 엔트리를 먼저 지운다 — 되살려 둔다.
    unregisterModal(backdrop);
    registerModal(backdrop, requestModalEscape);
    // 결정 띠가 떠 있으면 Escape 는 띠를 접고 편집으로 돌아간다(「계속 편집」과 같다).
    if (dirtyPrompt.childElementCount > 0) {
      handleDirtyDecision(EDITOR_MODAL_DIRTY_DECISION.KeepEditing);
      return;
    }
    // 휴대 폭 바텀 시트가 열려 있으면 첫 Escape 는 시트만 닫고 자료집 창은 유지한다.
    if (closeDatabasePhoneSheet(body)) return;
    // 전체 화면은 전면 fixed 라 "Esc 한 번 = DB 통째로 닫힘"이 된다. 첫 Esc 는 복원만.
    if (exitMaximizedDatabaseModal(maximizeButton)) return;
    controller.requestClose("escape");
  };
  const syncModalLayer = (docked: boolean): void => {
    disposeFocusTrap();
    disposeFocusTrap = () => {};
    unregisterModal(backdrop);
    if (docked) return;
    registerModal(backdrop, requestModalEscape);
    // `aria-modal="true"` 를 선언해 놓고 Tab 경계가 없어서 포커스가 탑바·맵 툴바로 새던
    // 것을 막는다(2026-09-19 리뷰 P0-2). 중첩 대화상자가 위에 뜨면 isTopModal 로 양보한다.
    if (windowEl instanceof HTMLElement) disposeFocusTrap = installDatabaseFocusTrap(backdrop, windowEl);
  };

  dockToggleButton.addEventListener("click", () => applyDockMode(!dockMode));
  if (parkingModal) {
    // display:none 으로 빼 두면 클릭 때 레이아웃을 다시 낸다.
    // 보이지만 않게 두고 클릭은 통과시킨다. 자료집 CSS 의 display:grid 가 hidden 속성을 이긴다.
    backdrop.style.visibility = "hidden";
    backdrop.style.pointerEvents = "none";
    backdrop.setAttribute("aria-hidden", "true");
    backdrop.dataset.testid = "database-modal-parked";
    // 「모달이 열렸다」를 뜻하는 CSS(`body:has(.database-modal-backdrop) .ai-chat-panel {display:none}` 등)가
    // 숨겨 둔 창에도 걸려 조수 패널·오른쪽 패널·토스트가 사라졌다(2026-09-24 갤러리 도그푸딩: AI 탭이 빈 칸).
    backdrop.classList.add("is-parked");
  }
  setDatabasePreviewSurfaceActive(backdrop, !parkingModal);
  document.body.append(backdrop);
  // 연결 칸은 본문(.db-body) 옆 형제다. 목록 선택은 구독 없이 부분 렌더로 끝나므로 본문 클릭 뒤에 다시 칠한다.
  connections.host = body;
  const renderInitialBody = (): void => {
    if (modalClosed || !backdrop.isConnected) return;
    renderDatabasePanel(body);
    connections.paint(getDatabaseActiveTab());
  };
  if (!options?.deferInitialBody || parkingModal) renderInitialBody();
  body.addEventListener("click", (event) => {
    if (event.target instanceof Node && connections.element.contains(event.target)) return;
    // 선택 핸들러가 먼저 돈 뒤에 읽는다.
    queueMicrotask(() => connections.paint(getDatabaseActiveTab()));
  });
  if (parkingModal) {
    // 숨긴 창이 단축키와 포커스를 가져가면 편집이 막힌다. 클릭 때 다시 붙인다.
    document.removeEventListener("keydown", handleModalKeyDown);
    document.removeEventListener("keydown", handleHistoryKeyDown);
    const handle = activeModal;
    activeModal = null;
    parkedModal = {
      show: (showOptions) => {
        // 숨겨 둔 창의 되돌리기 기준은 보이는 순간이다 — 부팅 시점이 아니다.
        dirtySession.begin();
        const current = document.activeElement instanceof HTMLElement ? document.activeElement : null;
        if (current && !backdrop.contains(current)) {
          opener = current;
          openerTestId = current.dataset.testid;
        }
        backdrop.style.visibility = "";
        backdrop.style.pointerEvents = "";
        backdrop.removeAttribute("aria-hidden");
        backdrop.dataset.testid = "database-modal";
        backdrop.classList.remove("is-parked");
        isParked = false;
        setDatabasePreviewSurfaceActive(backdrop, true);
        activeModal = handle;
        if (staleWhileParked) {
          staleWhileParked = false;
          syncUndoButton();
          refreshDatabasePanel(body);
          connections.paint(getDatabaseActiveTab());
        }
        if (showOptions?.onClose && handle) handle.onClose.add(showOptions.onClose);
        document.addEventListener("keydown", handleModalKeyDown);
        document.addEventListener("keydown", handleHistoryKeyDown);
        syncModalLayer(false);
        if (readStoredDockMode()) applyDockMode(true);
        closeButton.focus();
      },
      discard: () => {
        backdrop.hidden = false;
        activeModal = handle;
        handle?.close();
      },
    };
    return;
  }
  // 창 모드로 시작한다 — 아래 도크 복원이 있으면 syncModalLayer 가 다시 정리한다.
  syncModalLayer(false);
  // 지난 세션의 도크 상태 복원 — 렌더 후 적용해도 클래스/aria 만 바꾸므로 안전하다.
  if (readStoredDockMode()) applyDockMode(true);
  closeButton.focus();
  if (!options?.deferInitialBody) return;
  const loading = el("p", { class: "empty-hint", text: "불러오는 중…", attrs: { role: "status" } });
  body.append(loading);
  afterOpeningPaint(backdrop, () => {
    loading.remove();
    try {
      renderInitialBody();
    } catch {
      loading.textContent = "자료집을 열지 못했습니다. 다시 시도해 주세요.";
      body.prepend(loading);
    }
  });
}

type PendingDetailEdit = {
  readonly field: HTMLInputElement | HTMLTextAreaElement;
  readonly original: string;
  readonly recordName: string;
};

const TEXT_LIKE_INPUT = /^(text|search|number|email|url|tel|)$/;

/**
 * 상세 칸을 고치던 중에 목록에서 다른 레코드를 고르면, 고친 값을 어느 레코드에 둘지 이름을 밝혀 묻는다
 * (IDEAL-STATE IS-075). 값은 키 입력마다 이미 이전 레코드에 들어가 있다 — 「적용하고 이동」은 그대로 두고, 「되돌리고
 * 이동」은 칸을 포커스했을 때의 값으로 돌려 쓴 뒤 이동한다. 칸을 떠난 뒤(다른 칸·Tab)의 이동은 이미 확정한 것이라 묻지 않는다.
 */
function installRecordSwitchGuard(body: HTMLElement): void {
  let pending: PendingDetailEdit | null = null;
  let swallowNextClick = false;
  const isEditable = (target: EventTarget | null): target is HTMLInputElement | HTMLTextAreaElement =>
    target instanceof HTMLTextAreaElement
    || (target instanceof HTMLInputElement && TEXT_LIKE_INPUT.test(target.type) && !target.readOnly);
  body.addEventListener("focusin", (event) => {
    const target = event.target;
    if (!isEditable(target) || !target.closest(".db-detail-pane")) return;
    const row = body.querySelector<HTMLElement>(".db-list-row.active, .db-gallery-card.active");
    const recordName = row?.dataset.recordName
      ?? row?.querySelector(".db-list-name, .db-gallery-name")?.textContent?.trim()
      ?? "";
    pending = recordName ? { field: target, original: target.value, recordName } : null;
  }, true);
  body.addEventListener("pointerdown", (event) => {
    swallowNextClick = false;
    const target = event.target instanceof Element ? event.target : null;
    const row = target?.closest<HTMLElement>(".db-list-row, .db-gallery-card");
    if (!row || row.classList.contains("active") || !pending) return;
    const edit = pending;
    if (document.activeElement !== edit.field || edit.field.value === edit.original) return;
    // 포커스를 칸에 둔 채(blur 커밋 없이) 묻는다. 뒤따르는 click 은 선택으로 이어지지 않게 삼킨다.
    event.preventDefault();
    event.stopPropagation();
    swallowNextClick = true;
    showRecordSwitchPrompt(body, edit, (decision) => {
      if (decision === "keep") {
        edit.field.focus();
        return;
      }
      pending = null;
      if (decision === "discard") {
        edit.field.value = edit.original;
        edit.field.dispatchEvent(new Event("input", { bubbles: true }));
        edit.field.dispatchEvent(new Event("change", { bubbles: true }));
      }
      edit.field.blur();
      if (row.isConnected) row.click();
    });
  }, true);
  body.addEventListener("click", (event) => {
    if (!swallowNextClick) return;
    swallowNextClick = false;
    event.preventDefault();
    event.stopPropagation();
  }, true);
}

function showRecordSwitchPrompt(
  body: HTMLElement,
  edit: PendingDetailEdit,
  onDecision: (decision: "apply" | "discard" | "keep") => void,
): void {
  const windowEl = body.closest(".database-modal-window");
  if (!(windowEl instanceof HTMLElement)) return;
  windowEl.querySelector("[data-testid='database-record-switch-prompt']")?.remove();
  const titleId = `database-record-switch-title-${Date.now()}`;
  let settled = false;
  const finish = (decision: "apply" | "discard" | "keep"): void => {
    if (settled) return;
    settled = true;
    unregisterModal(prompt);
    prompt.remove();
    onDecision(decision);
  };
  const button = (text: string, testid: string, decision: "apply" | "discard" | "keep", variant = ""): HTMLElement => el("button", {
    class: `database-footer-button ${variant}`.trim(),
    text,
    attrs: { type: "button" },
    dataset: { testid },
    on: { click: () => finish(decision) },
  });
  const prompt = el("div", {
    class: "database-record-switch-prompt",
    attrs: { role: "alertdialog", "aria-modal": "true", "aria-labelledby": titleId },
    dataset: { testid: "database-record-switch-prompt" },
    children: [
      el("p", { class: "database-record-switch-title", text: `「${edit.recordName}」에서 고친 값을 어떻게 할까요?`, attrs: { id: titleId } }),
      el("div", {
        class: "database-record-switch-actions",
        children: [
          button("계속 편집", "database-record-switch-keep", "keep"),
          button("되돌리고 이동", "database-record-switch-discard", "discard"),
          button("적용하고 이동", "database-record-switch-apply", "apply", "primary"),
        ],
      }),
    ],
  });
  windowEl.append(prompt);
  registerModal(prompt, () => finish("keep"));
  prompt.querySelector<HTMLElement>("button")?.focus();
}

/**
 * 창 모드 Tab 트랩. 이벤트 에디터(`eventEditor/modal.ts` 의 installFocusTrap)와 같은 규약 —
 * 최상층일 때만 경계를 잡고, 보이지 않는 컨트롤은 후보에서 뺀다.
 */
function installDatabaseFocusTrap(backdropEl: HTMLElement, windowEl: HTMLElement): () => void {
  const trap = (event: KeyboardEvent): void => {
    if (event.key !== "Tab" || event.defaultPrevented || !isTopModal(backdropEl)) return;
    const focusable = Array.from(
      windowEl.querySelectorAll<HTMLElement>(
        "button:not(:disabled), [href], input:not(:disabled), select:not(:disabled), textarea:not(:disabled), [tabindex]:not([tabindex='-1'])"
      )
    ).filter((node) => node.offsetParent !== null || node === document.activeElement);
    if (focusable.length === 0) return;
    const first = focusable[0]!;
    const last = focusable[focusable.length - 1]!;
    if (event.shiftKey) {
      if (document.activeElement === first) { event.preventDefault(); last.focus(); }
    } else if (document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  };
  backdropEl.addEventListener("keydown", trap);
  return () => backdropEl.removeEventListener("keydown", trap);
}

/**
 * 이 표면의 이름. 정본은 uiCopy 다.
 * 문자열을 새로 적으면 같은 창이 화면마다 다른 이름으로 불린다 — 실제로 갈라져 있었다.
 */
function databaseSurfaceLabel(): string {
  return uiLabel("database");
}

const DB_DOCK_MODE_KEY = "oprn:db-dock-mode";

function readStoredDockMode(): boolean {
  if (typeof window === "undefined") return false;
  try {
    return window.localStorage.getItem(DB_DOCK_MODE_KEY) === "1";
  } catch {
    return false;
  }
}

function writeStoredDockMode(next: boolean): void {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.setItem(DB_DOCK_MODE_KEY, next ? "1" : "0");
  } catch {
    // 저장 실패(프라이빗 모드 등)는 무시 — 토글 자체는 동작해야 한다.
  }
}

// 레코드형 탭 → DatabaseCollection 매핑 (그 외 탭은 선택 레코드 개념이 없다).
const RECORD_TAB_COLLECTIONS: Partial<Record<DatabaseTab, DatabaseCollection>> = {
  actors: "actors",
  classes: "classes",
  skills: "skills",
  items: "items",
  equipment: "equipment",
  enemies: "enemies",
  troops: "troops",
  states: "states",
  animations: "battleAnimations",
};

// AI 컨텍스트의 선택 레코드. 세션 선택이 없으면 뷰가 기본 선택하는 첫 레코드를 따른다
// (selectedRecordForSession 과 같은 규칙). 레코드 탭이 아니면 null.
function selectedDatabaseRecordRef(): DatabaseAiRecordRef | null {
  const tab = getDatabaseActiveTab();
  const collection = tab === "items" ? inventoryCatalogSession().collection : RECORD_TAB_COLLECTIONS[tab];
  if (!collection) return null;
  const records: readonly { readonly id: string; readonly name: string }[] = store.getCurrent().database[collection];
  const selectedId = selectedRecordIdForSession(collection);
  const record = (selectedId ? records.find((entry) => entry.id === selectedId) : undefined) ?? records[0];
  return record ? { id: record.id, name: record.name } : null;
}

function renderDirtyPrompt(
  attempt: EditorModalCloseAttempt,
  onDecision: (decision: EditorModalDirtyDecision) => void
): HTMLElement {
  return el("section", {
    class: "database-modal-dirty-prompt",
    attrs: { "aria-label": "이 세션에서 바뀐 데이터베이스 내용" },
    dataset: { closeAttempt: attempt, testid: "database-dirty-prompt" },
    children: [
      el("strong", { text: "이 세션에서 바뀐 내용이 있습니다. 어떻게 할까요?" }),
      el("span", { text: closeAttemptMessage(attempt) }),
      // 안전한 「계속 편집」이 첫 단추(포커스가 가는 곳), 주 동작 「저장하고 닫기」가 끝이다.
      dirtyPromptButton("계속 편집", "database-dirty-keep-editing", EDITOR_MODAL_DIRTY_DECISION.KeepEditing, onDecision),
      // 「되돌리기」는 Ctrl+Z 한 단계의 이름으로 쓴다 — 세션 전체 복구는 「복구」로 분리.
      dirtyPromptButton("열 때 상태로 복구하고 닫기", "database-dirty-discard", EDITOR_MODAL_DIRTY_DECISION.Discard, onDecision),
      dirtyPromptButton("저장하고 닫기", "database-dirty-save", EDITOR_MODAL_DIRTY_DECISION.Save, onDecision, "primary"),
    ],
  });
}

function dirtyPromptButton(
  text: string,
  testid: string,
  decision: EditorModalDirtyDecision,
  onDecision: (decision: EditorModalDirtyDecision) => void,
  variant = ""
): HTMLElement {
  return el("button", {
    class: `database-footer-button ${variant}`.trim(),
    text,
    attrs: { type: "button" },
    dataset: { testid },
    on: { click: () => onDecision(decision) },
  });
}

function closeAttemptMessage(attempt: EditorModalCloseAttempt): string {
  // 「되돌리기」는 Ctrl+Z(한 단계)의 이름이다 — 용어집 정본도 shell.undo=되돌리기다.
  // 세션 전체 복구를 같은 낱말로 부르면 범위가 다른 두 연산이 한 이름을 나눠 쓴다.
  // 여기서는 「열 때 상태로 복구」로 분리한다(버튼 라벨과도 같은 말).
  const restoreNote = "「열 때 상태로 복구」는 이 모달을 연 시점의 DB 상태로 되돌립니다(맵 편집은 그대로 둡니다).";
  switch (attempt) {
    case "cancel":
      return `닫기 전에 저장할지 복구할지 선택하세요. ${restoreNote}`;
    case "escape":
      return `Escape로 닫기 전에 저장할지 복구할지 선택하세요. ${restoreNote}`;
    case "backdrop":
      return `바깥 영역을 눌러 닫기 전에 저장할지 복구할지 선택하세요. ${restoreNote}`;
    case "x":
      return `닫기 버튼을 누르기 전에 저장할지 복구할지 선택하세요. ${restoreNote}`;
  }
}

function toggleMaximizedDatabaseModal(button: HTMLButtonElement): void {
  const windowEl = button.closest(".database-modal-window");
  if (!(windowEl instanceof HTMLElement)) return;
  const isMaximized = windowEl.classList.toggle("maximized");
  if (isMaximized) {
    stopModalDrag();
    windowEl.classList.remove("floating");
    // `sidebar.css`의 지오메트리 단일 소유자(`:has(.db-shared-workspace)`, (0,3,0))가
    // `.maximized` CSS(0,2,0)보다 이겨 left/top만 8px로 가고 크기는 그대로 둔다
    // (2026-09-18 실측). CSS 특이성 경쟁 대신 인라인 스타일로 이긴다(R2 추가 없음).
    windowEl.style.position = "fixed";
    windowEl.style.left = "8px";
    windowEl.style.top = "8px";
    windowEl.style.width = "calc(100vw - 16px)";
    windowEl.style.height = "calc(100vh - 16px)";
    windowEl.style.maxWidth = "none";
    windowEl.style.maxHeight = "none";
  } else {
    windowEl.style.position = "";
    windowEl.style.left = "";
    windowEl.style.top = "";
    windowEl.style.width = "";
    windowEl.style.height = "";
    windowEl.style.maxWidth = "";
    windowEl.style.maxHeight = "";
  }
  paintMenuItem(button, isMaximized ? "restore" : "maximize", isMaximized ? "창 크기로" : "전체 화면");
  button.title = isMaximized ? "창 크기로 복원 (Esc)" : "전체 화면";
  button.setAttribute("aria-label", isMaximized ? "데이터베이스 창 크기로 복원" : "데이터베이스 전체 화면");
  // 토글 버튼이면서 눌림 상태 신호가 없었다 — 이벤트 에디터의 전체화면 버튼과 규약을 맞춘다.
  button.setAttribute("aria-pressed", String(isMaximized));
}

/** 전체 화면이면 Esc 의 첫 타는 복원이다(닫기는 그다음). 이벤트 에디터와 같은 규약. */
function exitMaximizedDatabaseModal(button: HTMLButtonElement): boolean {
  const windowEl = button.closest(".database-modal-window");
  if (!(windowEl instanceof HTMLElement) || !windowEl.classList.contains("maximized")) return false;
  toggleMaximizedDatabaseModal(button);
  return true;
}
