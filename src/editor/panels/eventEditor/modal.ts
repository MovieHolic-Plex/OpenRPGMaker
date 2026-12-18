import { eventSmallTask } from "@/editor/smallTask/capsule";
import {
  cancelEventAiRuns,
  dismissEventAiStatus,
  eventAiBadgeForEvent,
  subscribeEventAiStatus,
} from "@/editor/eventAiStatus";
import "@/styles/event/index.css";
import { preloadRuntimeStyles } from "@/app/runtimeStyles";
import { warmEditorPickerAssets } from "@/assets/editorAssetWarmup";
import { editorState, editorStateNeedsEventEditorRefresh } from "@/editor/editorState";
import { resolveRegionClientRect } from "@/editor/regionClientRect";
import { selectEditorMap } from "@/editor/mapSelection";
import { requestEditorEventDeletion } from "@/editor/eventDeletion";
import { eventDisplayName } from "@/editor/eventMarkerUx";
import { eventNameFromPages } from "@/project/eventDisplayName";
import { ensureEventPages } from "@/editor/eventPages";
import { announceEventEditorClosed, announceEventEditorOpened } from "@/editor/eventEditorLifecycleEvents";
import { commitAfterPointerGesture } from "./commitAfterPointerGesture";
import { bindDetailsEscape, closeDetailsLayerNow } from "./detailsPopover";
import {
  beginExistingEventDraft,
  checkpointEventDraft,
  createEventDraft,
  discardEventDraft,
  saveEventDraft,
} from "@/editor/eventDraftActions";
import { updateEvent } from "@/editor/eventActions";
import { eventDraftDiffById, eventDraftHasUserChanges } from "@/project/eventDrafts";
import { showConfirm, type ConfirmOptions } from "@/editor/ui/modal";
import { afterOpeningPaint } from "@/editor/ui/afterOpeningPaint";
import { validateEventDraft, type EventDraftValidation } from "@/editor/eventDraftValidator";
import { openSelectedEventTestModal } from "@/editor/panels/testPlayModal";
import { store, type AutoSaveState } from "@/project/store";
import type { MapId } from "@/project/types";
import { clearChildren, el } from "@/util/dom";
import { renderEditorIcon } from "./editorIcons";
import { renderEventIdReadout } from "./eventIdReadout";
import { isTopModal, hasOpenModalLayer, registerModal, unregisterModal } from "@/editor/ui/modalStack";
import { clearEventAiLiveDock, collapseFocusedEventAiAssist, focusEventAiDockInOpenEditor } from "./aiAssist";
import { clearEventAiDockOpenRequest, requestEventAiDockOpen } from "./aiDockOpenRequest";
import { focusEventEditLine } from "./eventEditLine";
import {
  openActiveEventCommandPicker,
  renderEventEditorDynamic,
  refreshEventCommandMove,
  renderEventEditorStable,
  undoActiveEventCommands,
  clearEventCommandNavigation,
} from "./content";
import {
  navigateToEventDraftIssue,
  refreshEventValidationBell,
  renderEventValidationBell,
} from "./validationBell";
import { finishCommandListMount } from "./commandList";
import { clearCommandToolbarHistories } from "./commandToolbarHistory";
import { clearEventPageDeletionHistory } from "./pageDeleteHistory";
import { clearCommandInspector, setCommandInspectorHost, setCommandSelectionListener } from "./commandInspector";
import { resetEventViewSession } from "./storyboardView";
import { installEventEditorCustomSelects } from "./customSelect";
import { attachWindowDrag } from "./modalDrag";
import { attachWindowFullscreen } from "./modalFullscreen";
import { attachWindowResize, renderModalResizeHandle } from "./modalResize";
import { toast } from "@/util/toast";
import { openEventEditorHelp } from "./eventEditorHelp";
import {
  EVENT_EDITOR_VIEW_LEVEL_LABEL,
  EVENT_EDITOR_VIEW_LEVELS,
  eventEditorAdvancedOpen,
  eventEditorViewLevel,
  onEventEditorViewLevelChange,
  setEventEditorViewLevel,
} from "./beginnerChrome";

const EVENT_EDITOR_MODAL_TEST_ID = "event-editor-modal";
const EVENT_EDITOR_CLOSE_EVENT = "oprn:event-editor-close";
const EVENT_EDITOR_CHECKPOINT_MS = 1500;
const EVENT_EDITOR_RESTORE_EVENT = "oprn:event-editor-restore";

type OpenEventEditorRequest = {
  readonly mapId: MapId;
  readonly eventId: string;
  /** 열자마자 AI 명령 도크를 펼치고 입력창으로 초점을 준다(맵 우클릭 「AI 로 이벤트 …」). */
  readonly aiDock?: boolean;
};

export function openEventEditorModal(
  mapId: MapId,
  eventId: string,
  options?: { readonly aiDock?: boolean; readonly pageId?: string },
): void {
  if (isEventEditorModalOpenFor(mapId, eventId)) {
    if (options?.pageId) editorState.set({ selectedEventPageId: options.pageId });
    // 이미 그 이벤트를 편집 중이다 — 도크가 문서에 살아 있으므로 예약이 아니라 직접 펼친다.
    // (예약은 "태어날 때" 소비되므로 여기서 남기면 다음 재렌더까지 떠돌다 샌다.)
    const modal = document.querySelector(`[data-testid='${EVENT_EDITOR_MODAL_TEST_ID}']`);
    // 복원을 **먼저** 한다. 최소화된 편집기의 도크는 hidden 부모 아래 살아 있어서, 복원 전에
    // 펼치면 보이지 않는 곳에서 초점을 뺏고 사용자는 "눌렀는데 아무 일도 안 일어났다"를 본다.
    modal?.dispatchEvent(new CustomEvent(EVENT_EDITOR_RESTORE_EVENT));
    if (options?.aiDock && !focusEventEditLine()) focusEventAiDockInOpenEditor();
    return;
  }
  guardedCloseExistingEventEditorModal(() => {
    // Normalize legacy events before taking the draft baseline.
    const event = store.getCurrent().maps[mapId]?.events.find((entry) => entry.id === eventId);
    if (event && !event.draft && !event.pages?.length) ensureEventPages(mapId, eventId);
    if (options?.pageId) editorState.set({ selectedEventPageId: options.pageId });
    if (!beginExistingEventDraft(mapId, eventId)) return;
    openDraftEventEditorModal({ mapId, eventId, aiDock: options?.aiDock });
  });
}

export function openNewEventEditorModal(
  mapId: MapId,
  x: number,
  y: number,
  onOpened?: (eventId: string) => void,
  options?: { readonly aiDock?: boolean },
): string {
  let created = "";
  guardedCloseExistingEventEditorModal(() => {
    const eventId = createEventDraft(mapId, x, y);
    if (!eventId) return;
    created = eventId;
    openDraftEventEditorModal({ mapId, eventId, aiDock: options?.aiDock });
    onOpened?.(eventId);
  });
  return created;
}

function guardedCloseExistingEventEditorModal(next: () => void): void {
  const existing = document.querySelector<HTMLElement>(`[data-testid='${EVENT_EDITOR_MODAL_TEST_ID}']`);
  if (!(existing instanceof HTMLElement)) {
    next();
    return;
  }
  if (existing.dataset.switchGuard === "true") return;
  if (hasOpenModalLayer() && !isTopModal(existing)) return;
  existing.dispatchEvent(new CustomEvent(EVENT_EDITOR_RESTORE_EVENT));
  const prevMapId = existing.dataset.mapId as MapId | undefined;
  const prevEventId = existing.dataset.eventId;
  flushPendingModalField(existing);
  const changed = prevMapId && prevEventId
    ? eventDraftHasUserChanges(store.getCurrent(), prevMapId, prevEventId)
    : false;
  if (!changed) {
    closeExistingEventEditorModal();
    next();
    return;
  }
  existing.dataset.switchGuard = "true";
  void confirmEventEditor(existing, {
    title: "편집 중인 이벤트",
    message: "먼저 열린 이벤트에 적용하지 않은 변경이 있어요.\n버리고 다른 이벤트를 열까요?",
    confirmLabel: "버리고 열기",
    cancelLabel: "계속 편집",
    danger: true,
  }).then((discard) => {
    delete existing.dataset.switchGuard;
    if (!existing.isConnected || existing.dataset.closed === "true" || !discard) return;
    closeExistingEventEditorModal();
    next();
  });
}

/** A pending discard decision cannot outlive its editor or cross a project switch. */
function confirmEventEditor(parent: HTMLElement, options: ConfirmOptions): Promise<boolean> {
  const result = showConfirm(options);
  const dialog = document.querySelector('[data-testid="app-confirm-modal"]');
  const cancel = (): void => dialog?.querySelector<HTMLElement>('[data-testid="app-modal-cancel"]')?.click();
  parent.addEventListener(EVENT_EDITOR_CLOSE_EVENT, cancel);
  return result.finally(() => parent.removeEventListener(EVENT_EDITOR_CLOSE_EVENT, cancel));
}

function openDraftEventEditorModal(request: OpenEventEditorRequest): void {
  // 명령 미리보기(대사창·전투·화면 효과)가 런타임 시트의 클래스와 --runtime-* 토큰을 쓴다.
  void preloadRuntimeStyles();
  // 예약은 반드시 첫 렌더 **전에** 남긴다. 도크는 자기가 태어날 때 이 값을 한 번 소비한다.
  // (렌더 뒤에 켜면 초안 생성의 store 갱신이 본문을 다시 그리면서 그 DOM 을 버린다.)
  if (request.aiDock) requestEventAiDockOpen(request.mapId, request.eventId);
  // The switch guard restores the old draft's map. Only a successful open
  // takes ownership of the destination, keeping its newly selected event/page.
  selectEditorMap(request.mapId, { clearEventSelection: false });
  // 그래픽/얼굴 피커는 이 모달 안에서 열린다 — 여는 순간이 아니라 지금 받아 둔다.
  void warmEditorPickerAssets();
  clearCommandToolbarHistories(`${request.mapId}:${request.eventId}:`);
  clearEventPageDeletionHistory(request.mapId, request.eventId);
  // 리스너를 먼저 떼고 비운다 — 지난 렌더의 툴바를 다시 계산하려 들지 않게.
  setCommandSelectionListener(undefined);
  clearCommandInspector();
  setCommandInspectorHost(undefined);
  // 미리보기는 확인용 보기라서 다음 열기까지 남기지 않는다 — 검색어도 같이 비운다.
  resetEventViewSession();
  const backdrop = el("div", {
    class: "event-editor-modal-backdrop",
    dataset: { testid: EVENT_EDITOR_MODAL_TEST_ID, mapId: request.mapId, eventId: request.eventId },
  });
  const windowEl = el("section", {
    class: "event-editor-modal-window",
    attrs: { role: "dialog", "aria-modal": "true", "aria-label": "이벤트 에디터" },
  });
  const body = el("div", { class: "event-editor-modal-body" });
  const stableBody = el("div", { class: "event-editor-modal-stable" });
  const dynamicBody = el("div", { class: "event-editor-modal-dynamic" });
  body.append(dynamicBody, stableBody);
  const customSelects = installEventEditorCustomSelects(backdrop);
  let closed = false;
  let minimized = false;
  let closeGuardOpen = false;
  let disposeFocusTrap = (): void => {};
  const projectIdentity = store.getProjectIdentity();
  const ownerDocument = document;
  const opener = ownerDocument.activeElement instanceof HTMLElement ? ownerDocument.activeElement : null;
  let editingFocus: HTMLElement | null = null;
  let editingSelection: { readonly start: number; readonly end: number } | null = null;
  let minimizedPageId: string | null = null;
  const restoreChip = el("button", {
    class: "event-editor-window-restore",
    attrs: { type: "button" },
    dataset: { testid: "event-editor-window-restore" },
    children: [renderEditorIcon("expand"), el("span", { text: "이벤트 편집 계속" })],
    on: { click: () => restoreWindow() },
  });
  backdrop.addEventListener("focusin", (event) => {
    if (event.target instanceof HTMLElement && !event.target.closest(".event-editor-window-controls")) {
      editingFocus = event.target;
    }
  });
  const restoreWindow = (): void => {
    if (closed || (hasOpenModalLayer() && !isTopModal(backdrop))) return;
    if (minimized) {
      // Keep refresh suspended while the canvas selection returns to this draft.
      editorState.set({ currentMapId: request.mapId, selectedEventId: request.eventId, selectedEventPageId: minimizedPageId });
      minimized = false;
      backdrop.hidden = false;
      restoreChip.remove();
      document.body.classList.add("event-editor-modal-open");
      registerModal(backdrop, requestModalEscape);
      disposeFocusTrap = installFocusTrap(backdrop, windowEl);
    }
    if (editingFocus?.isConnected) {
      editingFocus.focus({ preventScroll: true });
      if (editingSelection && (editingFocus instanceof HTMLInputElement || editingFocus instanceof HTMLTextAreaElement)) {
        editingFocus.setSelectionRange(editingSelection.start, editingSelection.end);
      }
    } else focusFirstDialogControl(backdrop);
  };
  const minimizeWindow = (): void => {
    if (closed || minimized || closeGuardOpen || !isTopModal(backdrop)) return;
    minimizedPageId = editorState.get().selectedEventPageId;
    editingSelection = null;
    if (editingFocus instanceof HTMLInputElement || editingFocus instanceof HTMLTextAreaElement) {
      const { selectionStart, selectionEnd } = editingFocus;
      editingSelection = selectionStart === null || selectionEnd === null ? null : { start: selectionStart, end: selectionEnd };
    }
    // Suspend before blur: native change handlers may emit a store refresh.
    minimized = true;
    flushPendingModalField(backdrop);
    checkpointEventDraft(request.mapId, request.eventId);
    // 이름 상자는 저작한 이름만 담는다 — 아직 짓지 않은 이벤트는 빈 문자열이라 헤더가 보여 주는
    // 표시 이름(페이지 이름에서 빌린 것)으로 부른다. 빈 이름이면 「이벤트 편집 계속: {0}」 키가 맞지 않는다.
    const typedName = backdrop.querySelector<HTMLInputElement>('[data-testid="event-editor-name"]')?.value.trim() ?? "";
    const ev = store.getCurrent().maps[request.mapId]?.events.find((entry) => entry.id === request.eventId);
    const name = typedName || (ev ? eventDisplayName(ev) : "") || request.eventId;
    const label = `이벤트 편집 계속: ${name}`;
    restoreChip.setAttribute("aria-label", label);
    restoreChip.title = label;
    const text = restoreChip.querySelector("span");
    if (text) text.textContent = label;
    backdrop.hidden = true;
    unregisterModal(backdrop);
    disposeFocusTrap();
    document.body.classList.remove("event-editor-modal-open");
    const toastStack = document.querySelector<HTMLElement>(".toast-stack");
    if (toastStack) {
      toastStack.style.top = "";
      toastStack.style.bottom = "";
    }
    document.body.append(restoreChip);
    restoreChip.focus({ preventScroll: true });
  };
  backdrop.addEventListener(EVENT_EDITOR_RESTORE_EVENT, restoreWindow);
  let disposeWindowFullscreen = (): void => {};
  let exitWindowFullscreen = (): boolean => false;
  const closeHandler = (saved = false): void => {
    if (closed) return;
    backdrop.dispatchEvent(new CustomEvent(EVENT_EDITOR_CLOSE_EVENT, { detail: { saved: saved === true } }));
    backdrop.remove();
    // 「보고 있던 페이지」는 편집기 안의 상태다. 남겨 두면 맵 마커·툴팁·인스펙터가 닫힌 뒤에도
    // 그 페이지(예: 그래픽 없는 2페이지)를 따라간다 — 맵은 게임 시작 시 켜질 페이지를 그려야 한다.
    if (editorState.get().selectedEventPageId !== null) editorState.set({ selectedEventPageId: null });
    announceEventEditorClosed({ mapId: request.mapId, eventId: request.eventId, saved: saved === true });
  };
  const requestClose = (): void => {
    // 포인터는 바깥 pointerdown이 메뉴의 open만 먼저 끈다. toggle이 오기 전에는 층이 남는다.
    // Enter/Space는 그 pointerdown이 없다. 둘 다 층을 바로 걷고 닫는다.
    dismissTopDetailsLayer(backdrop);
    if (closed || closeGuardOpen || minimized || !isTopModal(backdrop)) return;
    flushPendingModalField(backdrop);
    if (!eventDraftHasUserChanges(store.getCurrent(), request.mapId, request.eventId)) {
      closeHandler(false);
      return;
    }
    const isNew = store.getCurrent().maps[request.mapId]?.events
      .find((event) => event.id === request.eventId)?.draft?.kind === "new";
    closeGuardOpen = true;
    void confirmEventEditor(backdrop, {
      title: "적용하지 않은 변경",
      message: isNew
        ? "만들던 새 이벤트가 아직 프로젝트에 반영되지 않았어요.\n버리고 닫을까요?"
        // 문구가 가리키는 버튼은 실제 푸터 버튼 이름과 같아야 한다 — 예전 문구는 존재하지 않는
        // [반영하고 계속]·[반영하고 닫기] 를 가리켰다(2026-09-03 실측, 제안서 §4).
        : "적용하지 않은 변경이 있어요. 버리고 닫을까요?\n반영하려면 [계속 편집]을 누른 뒤 ⋯ 메뉴의 [적용]이나 Ctrl+S, 또는 [저장하고 닫기]를 누르세요.",
      confirmLabel: "버리고 닫기",
      cancelLabel: "계속 편집",
      danger: true,
    }).then((discard) => {
      closeGuardOpen = false;
      if (closed) return;
      if (discard) {
        closeHandler(false);
        return;
      }
      unregisterModal(backdrop);
      registerModal(backdrop, requestModalEscape);
    });
  };
  const requestModalEscape = (): void => {
    if (closed || minimized) return;
    // modalStack removes its entry before calling us, even if closing is declined.
    unregisterModal(backdrop);
    registerModal(backdrop, requestModalEscape);
    if (collapseFocusedEventAiAssist() || exitWindowFullscreen()) {
      return;
    }
    requestClose();
  };
  registerModal(backdrop, requestModalEscape);
  const header = renderModalHeader(request.mapId, request.eventId, closeHandler, requestClose);
  header.querySelector('[data-testid="event-editor-window-minimize"]')?.addEventListener("click", minimizeWindow);
  // Pointer activation must not blur/rebuild the active command field before
  // minimize can retain it. Keyboard activation uses the remembered editing focus.
  header.querySelectorAll(".event-editor-window-controls").forEach((controls) => {
    controls.addEventListener("pointerdown", (event) => event.preventDefault());
  });
  attachWindowDrag(header, windowEl);
  let onFullscreenPresentationChange = (): void => {};
  const fullscreenButton = header.querySelector<HTMLButtonElement>("[data-testid='event-editor-window-fullscreen']");
  if (fullscreenButton) {
    const fullscreen = attachWindowFullscreen(fullscreenButton, header, backdrop, windowEl, () => {
      onFullscreenPresentationChange();
    });
    disposeWindowFullscreen = fullscreen.dispose;
    exitWindowFullscreen = () => {
      if (!fullscreen.isFullscreen()) return false;
      fullscreen.toggle(false);
      return true;
    };
  }
  const resizeHandle = renderModalResizeHandle();
  attachWindowResize(resizeHandle, windowEl);
  const bubbleTail = el("div", { class: "event-editor-bubble-tail", attrs: { "aria-hidden": "true" } });
  const footer = renderModalFooter(request, closeHandler, requestClose);
  windowEl.append(header, body, footer, resizeHandle, bubbleTail);
  backdrop.append(windowEl);

  // 쉬움·보통 보기는 맵이 보이는 초콤팩트 말풍선으로 열리고, [↗ 크게]를 누르면 미리보기 포함 2칼럼으로 넓어진다.
  let sceneExpanded = false;
  let bubbleDragged = false;
  header.addEventListener("pointerdown", (event) => {
    if ((event.target as HTMLElement | null)?.closest("button, input, select, details, summary, a")) return;
    if (windowEl.classList.contains("is-bubble")) {
      bubbleDragged = true;
      windowEl.classList.add("is-bubble-detached");
    }
  });
  const resetWindowInlineGeometry = (): void => {
    windowEl.style.left = "";
    windowEl.style.top = "";
    windowEl.style.width = "";
    windowEl.style.height = "";
    windowEl.style.position = "";
    windowEl.style.margin = "";
    windowEl.style.removeProperty("--event-bubble-tail-top");
    delete windowEl.dataset.tailSide;
  };
  const positionBubbleNearCanvas = (options?: { readonly openingPlaceholder?: boolean }): void => {
    if (bubbleDragged || typeof window === "undefined") return;
    if (!windowEl.classList.contains("is-bubble") || windowEl.classList.contains("is-fullscreen")) return;
    const viewportW = Number.isFinite(window.innerWidth) && window.innerWidth > 0 ? window.innerWidth : 1280;
    const viewportH = Number.isFinite(window.innerHeight) && window.innerHeight > 0 ? window.innerHeight : 800;
    const canvas = document.querySelector<HTMLElement>('[data-testid="edit-canvas"]');
    const measuredRect = windowEl.getBoundingClientRect();
    const bubbleW = Math.max(200, Math.min(440, viewportW - 24));
    const maxBubbleH = Math.max(200, Math.min(560, viewportH - 88));
    const measuredH = measuredRect.height > 80 ? Math.min(Math.round(measuredRect.height), maxBubbleH) : 0;
    // While the opening placeholder is shown, anchor `top` using the settled target height (~360px)
    // so the bubble does not jump vertically on Frame 1, while clamping the tail inside the actual box.
    const bubbleH = options?.openingPlaceholder
      ? Math.min(360, maxBubbleH)
      : (measuredH > 120 ? measuredH : Math.min(360, maxBubbleH));
    const tailBoxH = measuredH > 0 ? measuredH : bubbleH;
    const ev = store.getCurrent().maps[request.mapId]?.events.find((entry) => entry.id === request.eventId);
    const canvasRect = canvas ? canvas.getBoundingClientRect() : null;
    const tileRect = ev ? resolveRegionClientRect({ x: ev.x, y: ev.y, width: 1, height: 1 }) : null;
    const tileVisible = Boolean(
      tileRect
      && canvasRect
      && canvasRect.width >= 120
      && canvasRect.height >= 120
      && tileRect.x + tileRect.width > canvasRect.left
      && tileRect.x < canvasRect.right
      && tileRect.y + tileRect.height > canvasRect.top
      && tileRect.y < canvasRect.bottom,
    );
    if (tileVisible && tileRect && canvasRect) {
      const tileCenterY = tileRect.y + tileRect.height / 2;
      const gap = 16;
      const rightSpaceLeft = Math.round(tileRect.x + tileRect.width + gap);
      const leftSpaceLeft = Math.round(tileRect.x - gap - bubbleW);
      const rightLimit = Math.min(canvasRect.right - 8, viewportW - 12);
      const leftLimit = Math.max(canvasRect.left + 8, 12);
      let left: number;
      let tailSide: "left" | "right" | null = null;
      if (rightSpaceLeft + bubbleW <= rightLimit) {
        left = rightSpaceLeft;
        tailSide = "left";
      } else if (leftSpaceLeft >= leftLimit) {
        left = leftSpaceLeft;
        tailSide = "right";
      } else if (rightSpaceLeft + bubbleW <= viewportW - 12) {
        left = rightSpaceLeft;
        tailSide = "left";
      } else if (leftSpaceLeft >= 12) {
        left = leftSpaceLeft;
        tailSide = "right";
      } else {
        left = Math.max(12, Math.min(rightSpaceLeft, viewportW - bubbleW - 12));
        tailSide = null;
      }
      const desiredTop = Math.round(tileCenterY - Math.min(bubbleH, 400) * 0.42);
      const top = Math.max(56, Math.min(desiredTop, viewportH - bubbleH - 16));
      windowEl.style.position = "fixed";
      windowEl.style.left = `${left}px`;
      windowEl.style.top = `${top}px`;
      windowEl.style.margin = "0";
      if (tailSide) {
        windowEl.classList.remove("is-bubble-detached");
        windowEl.dataset.tailSide = tailSide;
        const tailMax = Math.max(28, tailBoxH - 44);
        const tailTop = Math.max(28, Math.min(tailMax, Math.round(tileCenterY - top - 8)));
        windowEl.style.setProperty("--event-bubble-tail-top", `${tailTop}px`);
      } else {
        windowEl.classList.add("is-bubble-detached");
        delete windowEl.dataset.tailSide;
      }
      return;
    }
    if (!canvasRect || canvasRect.width < 120 || canvasRect.height < 120) {
      windowEl.classList.add("is-bubble-detached");
      resetWindowInlineGeometry();
      return;
    }
    // 이벤트 타일이 현재 뷰포트 밖에 있으면 가짜 꼬리를 숨기고 캔버스 중앙에 깔끔하게 띄운다.
    windowEl.classList.add("is-bubble-detached");
    delete windowEl.dataset.tailSide;
    const desiredLeft = Math.round(canvasRect.left + Math.max(16, (canvasRect.width - bubbleW) / 2));
    const desiredTop = Math.round(canvasRect.top + Math.max(16, (canvasRect.height - bubbleH) * 0.35));
    const left = Math.max(12, Math.min(desiredLeft, viewportW - bubbleW - 12));
    const top = Math.max(56, Math.min(desiredTop, viewportH - bubbleH - 16));
    windowEl.style.position = "fixed";
    windowEl.style.left = `${left}px`;
    windowEl.style.top = `${top}px`;
    windowEl.style.margin = "0";
  };
  const expandButton = header.querySelector<HTMLButtonElement>('[data-testid="event-editor-bubble-expand"]');
  const syncModalPresentation = (options?: { readonly scheduleReposition?: boolean; readonly openingPlaceholder?: boolean }): void => {
    const level = eventEditorViewLevel();
    const isFullscreen = windowEl.classList.contains("is-fullscreen");
    const isScene = level === "easy" || level === "normal";
    const isBubble = isScene && !sceneExpanded && !isFullscreen;
    const isExpanded = isScene && sceneExpanded && !isFullscreen;
    const wasBubble = windowEl.classList.contains("is-bubble");
    backdrop.classList.toggle("is-bubble-backdrop", isBubble);
    windowEl.classList.toggle("is-bubble", isBubble);
    windowEl.classList.toggle("is-scene-expanded", isExpanded);
    if (!isBubble && wasBubble) {
      bubbleDragged = false;
      windowEl.classList.remove("is-bubble-detached");
      resetWindowInlineGeometry();
    } else if (isBubble) {
      positionBubbleNearCanvas(options);
      if (options?.scheduleReposition !== false && typeof requestAnimationFrame === "function") {
        requestAnimationFrame(() => {
          if (!closed && !minimized) positionBubbleNearCanvas();
        });
      }
    }
    if (expandButton) {
      expandButton.hidden = !isScene || isFullscreen;
      expandButton.textContent = isExpanded ? "↙ 작게" : "↗ 크게";
      expandButton.title = isExpanded ? "작은 말풍선으로 접기" : "미리보기와 함께 넓게 보기";
      expandButton.setAttribute("aria-pressed", isExpanded ? "true" : "false");
    }
  };
  onFullscreenPresentationChange = () => syncModalPresentation();
  expandButton?.addEventListener("click", () => {
    sceneExpanded = !sceneExpanded;
    syncModalPresentation();
  });
  // 맵 더블클릭으로 열면 pointerdown 은 캔버스에서 나고, 모달이 붙는 순간
  // 이어지는 click 이 백드롭(창 바깥)으로 떨어질 수 있다. 스튜디오 모니터는
  // 뷰포트 중앙이 아니라서 그 click 이 창이 아니라 어두운 면에 맞는다.
  // dblclick 유령만 막으면 click 이 requestClose 를 호출해 편집기가 즉시 닫힌다.
  let backdropPointerStarted = false;
  backdrop.addEventListener("pointerdown", (event) => {
    backdropPointerStarted = event.target === backdrop;
  });
  backdrop.addEventListener("click", (event) => {
    if (event.target !== backdrop) return;
    if (!backdropPointerStarted) return;
    requestClose();
  });
  let stableRendered = false;
  let tilePaintRefreshTimer: ReturnType<typeof setTimeout> | null = null;
  let refreshing = false;
  let refreshPending = false;
  // Removing a focused inline field can dispatch change and synchronously emit again.
  // Finish attaching this surface before another render claims the shared inspector/AI hosts.
  const refresh = () => {
    if (refreshing) { refreshPending = true; return; }
    refreshing = true;
    try { renderSurface(); }
    finally {
      refreshing = false;
      if (refreshPending) {
        refreshPending = false;
        queueMicrotask(refresh);
      }
    }
  };
  let opening = true;
  const renderSurface = () => {
    if (closed || minimized || opening) return;
    const scrollSnapshots = captureEventEditorScroll(dynamicBody);
    const interactionSnapshot = captureEventEditorInteraction(dynamicBody);
    let latestValidation: EventDraftValidation | undefined;
    try {
      const live = store.getCurrent().maps[request.mapId]?.events.some((event) => event.id === request.eventId);
      if (!live && !store.restoreEventDraftFromVault(request.mapId, request.eventId)) {
        closeHandler(true);
        return;
      }
      if (!stableRendered) {
        clearChildren(stableBody);
        renderEventEditorStable(stableBody, request.mapId, request.eventId);
        stableRendered = true;
      }
      // 새 본문을 별도 버퍼에 먼저 그린다. 렌더가 던져도 기존 화면은 살아남는다 —
      // 예전에는 clearChildren 뒤에 그려서 명령 하나가 터지면 이벤트 전체가 흰 화면이 됐다.
      const staged = document.createElement("div");
      const renderedValidation = renderEventEditorDynamic(staged, request.mapId, request.eventId);
      clearChildren(dynamicBody);
      dynamicBody.append(...Array.from(staged.childNodes));
      latestValidation = renderedValidation;
    } catch (error) {
      // 스테이징이 터지면 기존 본문은 그대로 두고 배너만 얹는다. 읽기와 멀쩡한 부분의
      // 편집은 계속 된다 — "다시 그리기" 전에도 내용은 볼 수 있어야 한다.
      console.error("[event-editor] failed to render body", error);
      dynamicBody.prepend(renderEventEditorCrash(error, refresh));
      return;
    }
    try {
      customSelects.refresh();
      restoreEventEditorScroll(dynamicBody, scrollSnapshots);
      restoreEventEditorInteraction(dynamicBody, interactionSnapshot);
      refreshHeaderPageSegments(header, request);
      refreshEventValidationBell(header, latestValidation ?? validateEventDraft(store.getCurrent(), request.mapId, request.eventId));
      refreshModalFooterStatus(footer, request);
      refreshModalHeaderSaveState(header, footer);
      syncModalPresentation();
    } catch (error) {
      console.error("[event-editor] failed to restore editor chrome", error);
    }
  };
  const unsubscribeStore = store.subscribe((_project, change) => {
    const identity = store.getProjectIdentity();
    if (change.projectSwitch || identity.kind !== projectIdentity.kind || identity.id !== projectIdentity.id) {
      closeHandler(true);
      return;
    }
    if (change.scope === "map" && (!!change.cells?.length || change.relief === true)) {
      // Painting emits per pointer sample and never touches events. Other maps cannot
      // affect this body; on this map only the validation bell can, so settle first.
      if (change.mapId !== request.mapId) return;
      if (tilePaintRefreshTimer !== null) clearTimeout(tilePaintRefreshTimer);
      tilePaintRefreshTimer = setTimeout(() => { tilePaintRefreshTimer = null; refresh(); }, 500);
      return;
    }
    const live = store.getCurrent().maps[request.mapId]?.events.some(event => event.id === request.eventId);
    if (!live && !store.restoreEventDraftFromVault(request.mapId, request.eventId)) {
      closeHandler(true);
      return;
    }
    if (!minimized && !refreshing && change.scope === "map" && change.mapId === request.mapId
      && change.eventId === request.eventId && change.eventCommandMove) {
      // Replacing a focused row/inspector can synchronously commit another field.
      // Share the staged renderer's guard so that nested changes render afterward.
      refreshing = true;
      let refreshed = false;
      try {
        const scrollSnapshots = captureEventEditorScroll(dynamicBody);
        const interactionSnapshot = captureEventEditorInteraction(dynamicBody);
        if (refreshEventCommandMove(request.mapId, request.eventId, change)) {
          customSelects.refresh();
          restoreEventEditorScroll(dynamicBody, scrollSnapshots);
          restoreEventEditorInteraction(dynamicBody, interactionSnapshot);
          refreshEventValidationBell(header, validateEventDraft(store.getCurrent(), request.mapId, request.eventId));
          refreshModalFooterStatus(footer, request);
          refreshModalHeaderSaveState(header, footer);
          refreshed = true;
        }
      } catch (error) { console.error("[event-editor] failed to refresh command move", error); }
      finally { refreshing = false; }
      if (refreshed && !refreshPending) return;
      refreshPending = false;
    }
    refresh();
  });
  let lastEditorState = editorState.get();
  const unsubscribeEditor = editorState.subscribe((next) => {
    const previous = lastEditorState;
    lastEditorState = next;
    if (editorStateNeedsEventEditorRefresh(previous, next)) refresh();
  });
  const unsubscribeViewLevel = onEventEditorViewLevelChange(() => refresh());
  const unsubscribeAutoSave = store.subscribeAutoSave(() => {
    refreshModalFooterStatus(footer, request);
    refreshModalHeaderSaveState(header, footer);
  });
  const unsubscribeAiStatus = subscribeEventAiStatus(() => {
    refreshModalHeaderAiBadge(header, request.mapId, request.eventId);
  });
  refreshModalHeaderAiBadge(header, request.mapId, request.eventId);
  const checkpointTimer = globalThis.setInterval(() => {
    const diff = eventDraftDiffById(store.getCurrent(), request.mapId, request.eventId);
    if (diff && diff.changes.length > 0) checkpointEventDraft(request.mapId, request.eventId);
  }, EVENT_EDITOR_CHECKPOINT_MS);
  backdrop.addEventListener("keydown", (event) => {
    if (!closed && !minimized && isTopModal(backdrop)) handleModalKeyDown(event, request);
  });
  const detachObserver = typeof MutationObserver === "undefined" ? null : new MutationObserver(() => {
    if (!backdrop.isConnected) closeHandler(false);
  });
  detachObserver?.observe(document.body, { childList: true });
  backdrop.addEventListener(EVENT_EDITOR_CLOSE_EVENT, (event) => {
    if (closed) return;
    closed = true;
    backdrop.dataset.closed = "true";
    detachObserver?.disconnect();
    setCommandSelectionListener(undefined);
    clearCommandInspector();
    setCommandInspectorHost(undefined);
    unregisterModal(backdrop);
    disposeFocusTrap();
    restoreChip.remove();
    // A discard decision can settle after its document was detached or replaced.
    ownerDocument.body.classList.remove("event-editor-modal-open");
    const toastStack = ownerDocument.querySelector<HTMLElement>(".toast-stack");
    if (toastStack) {
      toastStack.style.top = "";
      toastStack.style.bottom = "";
    }
    clearEventCommandNavigation();
    const saved = event instanceof CustomEvent && event.detail?.saved === true;
    disposeWindowFullscreen();
    customSelects.dispose();
    globalThis.clearInterval(checkpointTimer);
    clearCommandToolbarHistories(`${request.mapId}:${request.eventId}:`);
    clearEventPageDeletionHistory(request.mapId, request.eventId);
    clearEventAiLiveDock();
    // 예약은 "태어날 때 한 번" 소비된다. 도크가 그려지기 전에 편집기가 닫혔다면(본문 렌더가
    // 던졌거나 즉시 닫힘) 예약이 남아, 훗날 같은 이벤트를 열 때 도크가 저절로 펼쳐진다.
    // 닫는 자리에서 이 이벤트의 예약을 확실히 버린다.
    clearEventAiDockOpenRequest(request.mapId, request.eventId);
    unsubscribeStore();
    if (tilePaintRefreshTimer !== null) clearTimeout(tilePaintRefreshTimer);
    unsubscribeEditor();
    unsubscribeViewLevel();
    unsubscribeAutoSave();
    unsubscribeAiStatus();
    const openAiPop = header.querySelector<HTMLElement>('[data-testid="event-editor-ai-status-pop"]');
    if (openAiPop && !openAiPop.hidden) {
      openAiPop.hidden = true;
      unregisterModal(openAiPop);
    }
    if (!saved) discardEventDraft(request.mapId, request.eventId);
    // Let all child cleanup listeners run while the parent remains attached.
    queueMicrotask(() => backdrop.remove());
    if (typeof document !== "undefined" && document === ownerDocument && opener?.isConnected && !hasOpenModalLayer()) {
      opener.focus({ preventScroll: true });
    }
  });
  const openedAt = performance.now();
  let openLeakSwallowed = false;
  let modalPointerDownSeen = false;
  backdrop.addEventListener(
    "pointerdown",
    () => {
      modalPointerDownSeen = true;
    },
    { capture: true },
  );
  backdrop.addEventListener(
    "dblclick",
    (event) => {
      // Only swallow the opening canvas double-click, never deliberate titlebar interactions.
      const leakedOpeningClick = event.target === backdrop || (event.isTrusted && !modalPointerDownSeen);
      if (!leakedOpeningClick || openLeakSwallowed || performance.now() - openedAt >= 800) return;
      openLeakSwallowed = true;
      event.stopPropagation();
      event.preventDefault();
    },
    { capture: true },
  );
  const initialViewLevel = eventEditorViewLevel();
  const initialAdvancedOpen = initialViewLevel === "advanced" && eventEditorAdvancedOpen();
  document.body.classList.add("event-editor-modal-open");
  dynamicBody.append(
    el("div", {
      class: `panel-section event-editor event-editor-command-focused ${initialAdvancedOpen ? "is-advanced" : "is-beginner"} is-level-${initialViewLevel}`,
      children: [el("p", { class: "empty-hint", text: "불러오는 중…", attrs: { role: "status" } })],
    }),
  );
  // Sync bubble/expanded presentation before first paint so easy/normal views
  // never flash the full-size default dialog shell during afterOpeningPaint.
  syncModalPresentation({ scheduleReposition: false, openingPlaceholder: true });
  document.body.append(backdrop);
  // Re-measure connected loading height synchronously before first paint so the
  // bubble tail stays flush inside the loading box without shifting `top`.
  if (windowEl.classList.contains("is-bubble")) positionBubbleNearCanvas({ openingPlaceholder: true });
  announceEventEditorOpened(request.mapId);
  focusFirstDialogControl(backdrop);
  const openingFocus = document.activeElement;
  disposeFocusTrap = installFocusTrap(backdrop, windowEl);
  afterOpeningPaint(backdrop, () => {
    if (closed || !backdrop.isConnected) return;
    opening = false;
    checkpointEventDraft(request.mapId, request.eventId);
    refresh();
    if (!minimized && isTopModal(backdrop) && document.activeElement === openingFocus) {
      focusFirstDialogControl(backdrop);
    }
  });
}

export function isEventEditorModalOpenFor(mapId: MapId, eventId: string): boolean {
  const modal = document.querySelector(`[data-testid='${EVENT_EDITOR_MODAL_TEST_ID}']`);
  return modal instanceof HTMLElement && modal.dataset.mapId === mapId && modal.dataset.eventId === eventId;
}

function renderEventEditorCrash(error: unknown, retry: () => void): HTMLElement {
  const detail = error instanceof Error ? error.message : String(error);
  return el("div", {
    class: "event-editor-render-error",
    dataset: { testid: "event-editor-render-error" },
    children: [
      el("p", {
        class: "event-editor-render-error-title",
        text: "이벤트 편집 화면을 그리지 못했습니다.",
      }),
      el("p", {
        class: "event-editor-render-error-detail",
        text: detail.trim() || "알 수 없는 오류",
      }),
      el("button", {
        class: "btn",
        text: "다시 그리기",
        attrs: { type: "button" },
        dataset: { testid: "event-editor-render-retry" },
        on: { click: () => retry() },
      }),
    ],
  });
}

function closeExistingEventEditorModal(): void {
  const existing = document.querySelector(`[data-testid='${EVENT_EDITOR_MODAL_TEST_ID}']`);
  if (existing instanceof HTMLElement) {
    unregisterModal(existing);
    existing.dispatchEvent(new CustomEvent(EVENT_EDITOR_CLOSE_EVENT));
    existing.remove();
  }
}

function renderModalHeader(
  mapId: MapId,
  eventId: string,
  close: (saved?: boolean) => void,
  requestClose: () => void
): HTMLElement {
  const map = store.getCurrent().maps[mapId];
  const ev = map?.events.find((entry) => entry.id === eventId);
  const coordStr = `${ev?.x ?? 0}, ${ev?.y ?? 0}`;
  const characterId = ev?.characterId?.trim();
  const profileName = characterId
    ? store.getCurrent().characters?.[characterId]?.displayName?.trim() || characterId
    : null;
  const mapName = map?.name?.trim() || "";

  // 이 상자는 **이벤트 이름**(`GameEvent.name`)을 고친다. 페이지 이름은 탭(더블클릭·우클릭 → 이름
  // 바꾸기)과 설정 패널의 「페이지 이름」에서 고친다.
  //
  // 왜(2026-09-17 적대적 리뷰 P0-1): 이 자리는 원래 활성 페이지 이름이었고 라벨만 「페이지 이름」으로
  // 고쳐 둔 상태였다. 이벤트 이름은 「마지막으로 이름 붙은 페이지」에서 뽑았기 때문에 2페이지를
  // 자동 이름 그대로 두고 저장하면 NPC 가 맵 툴팁·목록·인스펙터에서 전부 「페이지 2」로 불렸다.
  // 편집기 어디에도 이벤트 이름을 짓는 자리가 없었다. 모델에는 `name` 이 이미 있었다(place_npc 가 씀).
  const authoredName = ev?.name?.trim() ?? "";
  const borrowedName = ev ? eventNameFromPages(ev) : "";
  const eventIdentity = ev ? eventDisplayName(ev) : "";

  const nameInput = el("input", {
    class: "event-name",
    value: authoredName,
    attrs: {
      type: "text",
      // 이름을 아직 짓지 않은 옛 저작물은 빌려 쓰는 페이지 이름을 placeholder 로 보인다 — 맵이 부르는 이름이
      // 상자에 있어야 「이 상자가 그 이름을 정한다」가 읽힌다. 새 이벤트는 예시로 용도를 말한다.
      placeholder: "이벤트 이름 (예: 촌장)",
      "aria-label": "이벤트 이름",
      title: authoredName || borrowedName,
    },
    dataset: { testid: "event-editor-name" },
    on: {
      input: () => { nameInput.title = nameInput.value; },
      change: () => {
        // 다른 곳을 누르며 blur 된 change 면 그 클릭이 끝난 뒤 커밋한다(commitAfterPointerGesture 주석).
        const next = nameInput.value;
        commitAfterPointerGesture(() => updateEvent(mapId, eventId, { name: next }));
      },
    },
  });

  const saveAction = () => {
    if (!commitValidatedEventDraft({ mapId, eventId }, "저장하고 닫기")) return;
    close(true);
    toast("이벤트 변경을 프로젝트에 반영했습니다.", "ok");
  };

  const applyRequest: OpenEventEditorRequest = { mapId, eventId };
  const applyButton = footerButton("적용", "event-editor-apply", () => {
    if (!commitValidatedEventDraft(applyRequest, "적용")) return;
    const footer = nameInput.closest(".event-editor-modal-window")?.querySelector<HTMLElement>(".event-editor-modal-footer");
    if (!footer) return;
    footer.dataset.applied = "true";
    beginExistingEventDraft(mapId, eventId);
    refreshModalFooterStatus(footer, applyRequest);
  });
  applyButton.title = "닫지 않고 저장 (Ctrl+S)";
  applyButton.setAttribute("aria-keyshortcuts", "Control+s Meta+s");

  // 맵·좌표·NPC·ID 는 제목 줄에서 빼고 ⋯ 안에 둔다. 노드는 그대로라 헤더 조회 테스트가 찾는다.
  const meta = el("div", {
    class: "meta",
    children: [
      ...(!authoredName && borrowedName
        ? [
            el("span", {
              class: "event-editor-identity",
              text: `표시 이름: ${eventIdentity} (페이지 이름에서)`,
              attrs: { title: eventIdentity },
              dataset: { testid: "event-editor-identity" },
            }),
            el("span", { class: "dot-sep" }),
          ]
        : []),
      ...(mapName
        ? [
            el("span", { class: "event-editor-map-name", text: mapName, attrs: { title: mapName, translate: "no" }, dataset: { testid: "event-editor-map-name" } }),
            el("span", { class: "dot-sep" }),
          ]
        : []),
      el("span", { text: coordStr, dataset: { testid: "event-editor-coords" } }),
      ...(profileName
        ? [
            el("span", { class: "dot-sep" }),
            el("span", {
              class: "npc",
              dataset: { testid: "event-editor-npc-chip" },
              children: [
                el("span", { class: "face" }),
                el("span", { text: profileName, dataset: { testid: "event-editor-npc-name" } }),
              ],
            }),
          ]
        : []),
      ...(ev
        ? [
            el("span", { class: "dot-sep" }),
            renderEventIdReadout(ev.id, { scope: "event-editor", variant: "chip" }),
          ]
        : []),
    ],
  });

  const headerMore = el("details", {
    class: "event-editor-header-more",
    dataset: { testid: "event-editor-header-more" },
    children: [
      el("summary", {
        text: "⋯",
        attrs: { "aria-label": "더보기" },
      }),
      el("div", {
        class: "event-editor-header-more-panel",
        dataset: { testid: "event-editor-header-more-panel" },
        children: [
          renderViewLevelRow(() => { headerMore.open = false; }),
          eventSmallTask(mapId, eventId),
          applyButton,
          // 초보 창은 머리줄 「?」를 숨긴다(editor-chrome.css). 도움말의 길은 여기 하나가 남는다.
          footerButton("도움말", "event-editor-help-more", () => {
            headerMore.open = false;
            openEventEditorHelp();
          }, false, "ghost"),
          el("div", {
            class: "event-editor-window-controls",
            attrs: { role: "group", "aria-label": "이벤트 편집 창" },
            children: [
              el("button", {
                class: "event-editor-window-control",
                children: [renderEditorIcon("minimize")],
                attrs: { type: "button", title: "최소화", "aria-label": "이벤트 편집 창 최소화" },
                dataset: { testid: "event-editor-window-minimize" },
              }),
              el("button", {
                class: "event-editor-window-control event-editor-window-fullscreen",
                children: [renderEditorIcon("expand")],
                attrs: {
                  type: "button",
                  title: "전체 보기 (Alt+Enter)",
                  "aria-label": "전체 보기",
                  "aria-keyshortcuts": "Alt+Enter",
                  "aria-pressed": "false",
                },
                dataset: { testid: "event-editor-window-fullscreen" },
              }),
            ],
          }),
          footerButton("이벤트 삭제", "event-delete", () => {
            void requestEditorEventDeletion(mapId, eventId).then((deleted) => {
              if (deleted) close(true);
            });
          }, false, "ghost"),
          meta,
        ],
      }),
    ],
  }) as HTMLDetailsElement;
  bindDetailsEscape(headerMore);

  const aiStatusPop = el("section", {
    class: "event-editor-ai-status-pop",
    attrs: { role: "dialog", "aria-label": "이벤트 AI 상태", hidden: "" },
    dataset: { testid: "event-editor-ai-status-pop" },
  });
  const closeAiStatusPop = (restoreFocus = false): void => {
    if (aiStatusPop.hidden) return;
    aiStatusPop.hidden = true;
    aiBadge.setAttribute("aria-expanded", "false");
    unregisterModal(aiStatusPop);
    if (restoreFocus && !aiBadge.hidden && aiBadge.isConnected) aiBadge.focus({ preventScroll: true });
  };
  const aiBadge = el("button", {
    class: "event-editor-ai-badge",
    attrs: { type: "button", hidden: "", translate: "no", "aria-haspopup": "dialog", "aria-expanded": "false" },
    dataset: { testid: "event-editor-ai-badge" },
    on: {
      click: (event) => {
        event.stopPropagation();
        const badge = eventAiBadgeForEvent(mapId, eventId);
        if (!badge) { closeAiStatusPop(); return; }
        if (!aiStatusPop.hidden) { closeAiStatusPop(true); return; }
        populateModalHeaderAiStatusPop(aiStatusPop, badge, mapId, eventId, () => closeAiStatusPop(true));
        aiStatusPop.hidden = false;
        aiBadge.setAttribute("aria-expanded", "true");
        registerModal(aiStatusPop, () => closeAiStatusPop(true));
        (aiStatusPop.querySelector<HTMLElement>('[data-testid="event-editor-ai-stop"]')
          ?? aiStatusPop.querySelector<HTMLElement>("button"))?.focus({ preventScroll: true });
      },
    },
  }) as HTMLButtonElement;
  const aiBadgeWrap = el("div", {
    class: "event-editor-ai-badge-wrap",
    children: [aiBadge, aiStatusPop],
  });

  const header = el("header", {
    class: "event-editor-modal-header",
    dataset: { testid: "event-editor-titlebar" },
    children: [
      aiBadgeWrap,
      el("label", {
        class: "event-editor-name-field",
        children: [
          el("span", {
            class: "event-editor-name-pencil",
            attrs: { "aria-hidden": "true" },
            children: [renderEditorIcon("pencil")],
          }),
          nameInput,
        ],
      }),
      // 쉬움 보기는 이름 칸 대신 이름 글자만 보인다(목업 v2: 쉬움은 이벤트 이름 칸을 숨긴다).
      el("span", { class: "event-editor-name-text", text: authoredName || borrowedName || "새 이벤트", attrs: { translate: "no" }, dataset: { testid: "event-editor-name-text" } }),
      el("div", {
        class: "event-editor-header-save-state",
        attrs: { style: "display: none;" },
        dataset: { testid: "event-editor-header-save-state" },
      }),
      el("div", {
        class: "header-actions",
        children: [
          renderEventValidationBell(),
          el("button", {
            class: "btn ghost event-editor-bubble-expand",
            text: "↗ 크게",
            attrs: { type: "button", title: "미리보기와 함께 넓게 보기", "aria-pressed": "false" },
            dataset: { testid: "event-editor-bubble-expand" },
          }),
          el("button", {
            class: "btn ghost event-editor-header-test",
            text: "테스트",
            attrs: { type: "button" },
            dataset: { testid: "event-editor-test" },
            on: { click: () => {
              const validation = validateForModalAction({ mapId, eventId }, "테스트");
              if (!validation.canCommit) return;
              void openSelectedEventTestModal(mapId, eventId);
            }},
          }),
          el("button", {
            class: "event-editor-window-control event-editor-header-help",
            text: "?",
            attrs: { type: "button", title: "도움말", "aria-label": "도움말" },
            dataset: { testid: "event-editor-help" },
            on: { click: () => openEventEditorHelp() },
          }),
          headerMore,
          el("button", {
            attrs: { type: "button", style: "display: none;" },
            dataset: { testid: "event-editor-ok" },
            on: { click: saveAction },
          }),
          el("div", {
            class: "event-editor-window-controls",
            attrs: { role: "group", "aria-label": "닫기" },
            children: [
              el("button", {
                class: "event-editor-window-control event-editor-modal-close",
                children: [renderEditorIcon("close")],
                attrs: { type: "button", title: "닫기", "aria-label": "닫기" },
                dataset: { testid: "event-editor-modal-close" },
                on: { click: () => requestClose() },
              }),
            ],
          }),
        ],
      }),
    ],
  });
  return header;
}

function populateModalHeaderAiStatusPop(
  pop: HTMLElement,
  badge: NonNullable<ReturnType<typeof eventAiBadgeForEvent>>,
  mapId: MapId,
  eventId: string,
  closePop: () => void,
): void {
  const focusedTestId = document.activeElement instanceof HTMLElement && pop.contains(document.activeElement)
    ? document.activeElement.dataset.testid
    : undefined;
  const stateText =
    badge.state === "running"
      ? (badge.queuedCount > 0 ? `실행 ${badge.runningCount} · 대기 ${badge.queuedCount}` : `AI ${badge.runningCount}개 실행 중`)
      : badge.state === "queued"
        ? `AI ${badge.queuedCount}개 대기 중`
        : badge.state === "error"
          ? "실패"
          : "완료";
  const list = el("ul", {
    class: "event-editor-ai-status-list",
    children: badge.runs.map((run) => el("li", {
      class: "event-editor-ai-status-item",
      children: [
        el("span", { class: "event-editor-ai-status-prompt", text: run.prompt || "이벤트 AI" }),
        el("span", {
          class: "event-editor-ai-status-sub",
          text: run.state === "error"
            ? (run.error || "요청을 처리하지 못했어요.")
            : run.stage || (run.state === "running" ? "작업 중…" : run.state === "queued" ? "대기 중" : "완료"),
        }),
      ],
    })),
  });
  const actions = el("div", { class: "event-editor-ai-status-actions" });
  if (badge.activeCount > 0) {
    actions.append(el("button", {
      class: "btn small",
      attrs: { type: "button" },
      dataset: { testid: "event-editor-ai-stop" },
      text: "중단",
      on: { click: () => { cancelEventAiRuns(mapId, eventId); closePop(); } },
    }));
  } else {
    actions.append(el("button", {
      class: "btn small",
      attrs: { type: "button" },
      dataset: { testid: "event-editor-ai-dismiss" },
      text: "치우기",
      on: { click: () => { dismissEventAiStatus(mapId, eventId); closePop(); } },
    }));
  }
  actions.append(el("button", {
    class: "btn small ghost",
    attrs: { type: "button" },
    dataset: { testid: "event-editor-ai-close" },
    text: "닫기",
    on: { click: () => closePop() },
  }));
  pop.replaceChildren(
    el("div", {
      class: "event-editor-ai-status-head",
      children: [el("strong", { text: "이벤트 AI" }), el("span", { text: stateText })],
    }),
    list,
    actions,
  );
  if (focusedTestId) {
    (pop.querySelector<HTMLElement>(`[data-testid="${focusedTestId}"]`)
      ?? pop.querySelector<HTMLElement>('[data-testid="event-editor-ai-close"]')
      ?? pop.querySelector<HTMLElement>("button"))?.focus({ preventScroll: true });
  }
}

function refreshModalHeaderAiBadge(header: HTMLElement, mapId: MapId, eventId: string): void {
  const node = header.querySelector<HTMLButtonElement>('[data-testid="event-editor-ai-badge"]');
  const pop = header.querySelector<HTMLElement>('[data-testid="event-editor-ai-status-pop"]');
  if (!node) return;
  const badge = eventAiBadgeForEvent(mapId, eventId);
  if (!badge) {
    node.hidden = true;
    node.textContent = "";
    node.setAttribute("aria-expanded", "false");
    delete node.dataset.state;
    delete node.dataset.count;
    if (pop && !pop.hidden) {
      pop.hidden = true;
      unregisterModal(pop);
    }
    return;
  }
  node.hidden = false;
  node.textContent = badge.text;
  node.dataset.state = badge.state;
  node.dataset.count = String(badge.activeCount);
  node.style.setProperty("--event-ai-tone", badge.toneCss);
  node.title = badge.title;
  node.setAttribute("aria-label", badge.title);
  if (pop && !pop.hidden) {
    populateModalHeaderAiStatusPop(pop, badge, mapId, eventId, () => {
      pop.hidden = true;
      node.setAttribute("aria-expanded", "false");
      unregisterModal(pop);
      if (!node.hidden && node.isConnected) node.focus({ preventScroll: true });
    });
  }
}

/**
 * ⋯ 메뉴 맨 위 한 줄: 보기 쉬움 · 보통 · 고급. 보기를 바꾸는 곳은 여기 하나다(새 단추 0, 목업 v2).
 * 고르면 사람마다 기억하고 열린 편집기가 다시 그린다(onEventEditorViewLevelChange).
 */
function renderViewLevelRow(closeMenu: () => void): HTMLElement {
  const current = eventEditorViewLevel();
  const row = el("div", {
    class: "event-editor-view-level",
    attrs: { role: "radiogroup", "aria-label": "보기" },
    dataset: { testid: "event-editor-view-level" },
    children: [
      el("span", { class: "event-editor-view-level-label", text: "보기" }),
      ...EVENT_EDITOR_VIEW_LEVELS.map((level) => el("button", {
        class: `event-editor-view-level-option${level === current ? " is-active" : ""}`,
        text: EVENT_EDITOR_VIEW_LEVEL_LABEL[level],
        attrs: { type: "button", role: "radio", "aria-checked": level === current ? "true" : "false" },
        dataset: { testid: `event-editor-view-level-${level}` },
        on: {
          click: () => {
            closeMenu();
            for (const option of row.querySelectorAll<HTMLElement>("[role='radio']")) {
              const active = option.dataset.testid === `event-editor-view-level-${level}`;
              option.classList.toggle("is-active", active);
              option.setAttribute("aria-checked", active ? "true" : "false");
            }
            if (level !== eventEditorViewLevel()) setEventEditorViewLevel(level);
          },
        },
      })),
    ],
  });
  return row;
}

/** 모달 안에서 편집 중(포커스 유지)인 필드의 change 를 닫기 전에 강제로 커밋한다. */
function flushPendingModalField(backdrop: HTMLElement): void {
  const active = document.activeElement;
  if (!(active instanceof HTMLElement) || !backdrop.contains(active)) return;
  const tag = active.tagName;
  if ((tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") && typeof active.blur === "function") {
    active.blur();
  }
}

function renderModalFooter(
  request: OpenEventEditorRequest,
  close: (saved?: boolean) => void,
  requestClose: () => void
): HTMLElement {
  const footer = el("footer", {
    class: "event-editor-modal-footer",
    children: [
      // 상태 문구는 화면에서 빼고 저장 버튼의 점으로 바꾼다. 노드·data-state·문장은 그대로라
      // 기존 단정이 textContent 로 읽는다.
      el("span", {
        class: "event-editor-remote-status",
        attrs: { role: "status", "aria-live": "polite", "aria-atomic": "true" },
        dataset: { testid: "event-editor-remote-status" },
      }),
      el("div", {
        class: "event-editor-status-sr",
        children: [
          el("span", {
            class: "issue event-editor-draft-status",
            attrs: { role: "status", "aria-live": "polite", "aria-atomic": "true" },
            dataset: { testid: "event-editor-draft-status" },
          }),
        ],
      }),
      el("div", {
        class: "actions event-editor-footer-actions",
        children: [
          footerButton("취소", "event-editor-cancel", () => requestClose(), false, "ghost"),
          withConfirmShortcut(footerButton("저장하고 닫기", "event-editor-save", () => {
            if (!commitValidatedEventDraft(request, "저장하고 닫기")) return;
            close(true);
            toast("이벤트 변경을 프로젝트에 반영했습니다.", "ok");
          }, true)),
        ],
      }),
    ],
  });
  refreshModalFooterStatus(footer, request);
  return footer;
}

/** 한글 마지막 글자에 받침이 있으면 true — 조사 은/는 선택용. */
function hasFinalConsonant(text: string): boolean {
  const code = text.charCodeAt(text.length - 1) - 0xac00;
  return code >= 0 && code <= 11171 && code % 28 !== 0;
}

function validateForModalAction(request: OpenEventEditorRequest, actionLabel: string): EventDraftValidation {
  const validation = validateEventDraft(store.getCurrent(), request.mapId, request.eventId);
  if (!validation.canCommit) {
    toast(`${actionLabel}할 수 없습니다. 오류 ${validation.errorCount}개를 먼저 해결하세요.`, "error");
    const firstError = validation.issues.find((issue) => issue.severity === "error");
    if (firstError) navigateToEventDraftIssue(firstError);
    return validation;
  }
  if (validation.warningCount > 0) {
    toast(`경고 ${validation.warningCount}개를 확인하세요. ${actionLabel}${hasFinalConsonant(actionLabel) ? "은" : "는"} 계속 진행합니다.`, "info");
  }
  return validation;
}

function commitValidatedEventDraft(request: OpenEventEditorRequest, actionLabel: string): boolean {
  const validation = validateForModalAction(request, actionLabel);
  if (!validation.canCommit) return false;
  saveEventDraft(request.mapId, request.eventId);
  return true;
}

function refreshModalFooterStatus(footer: HTMLElement, request: OpenEventEditorRequest): void {
  const local = footer.querySelector<HTMLElement>('[data-testid="event-editor-draft-status"]');
  const remote = footer.querySelector<HTMLElement>('[data-testid="event-editor-remote-status"]');
  const cancel = footer.querySelector<HTMLButtonElement>('[data-testid="event-editor-cancel"]');
  if (!local || !cancel) return;
  const project = store.getCurrent();
  const event = project.maps[request.mapId]?.events.find((entry) => entry.id === request.eventId);
  const cancelDeletesNewEvent = event?.draft?.kind === "new";
  cancel.textContent = "취소";
  cancel.setAttribute("aria-label", cancelDeletesNewEvent ? "취소: 새 이벤트 삭제" : footerButtonAccessibleName("취소"));

  const changed = eventDraftHasUserChanges(project, request.mapId, request.eventId);
  const conflict = event?.draft?.conflict;
  if (conflict) {
    local.textContent = conflict.kind === "remote-delete"
      ? "외부에서 삭제됨 · 내 초안 유지"
      : "외부 변경 있음 · 내 초안 유지";
    local.title = "다른 저장본과 충돌했습니다. 이 초안을 검토한 뒤 적용하세요.";
    local.dataset.state = "conflict";
  } else if (changed) {
    local.textContent = "변경 있음";
    local.title = "프로젝트에 반영하고 편집 유지";
    local.dataset.state = "working";
  } else if (event?.draft?.kind === "new") {
    local.textContent = "새 이벤트 · 취소 시 삭제 · 임시 보관";
    local.title = "적용 전 본문은 로컬 복구본으로 임시 보관됩니다.";
    local.dataset.state = "new-pristine";
  } else if (footer.dataset.applied === "true") {
    local.textContent = "적용됨";
    local.title = "남은 변경을 반영하고 닫음";
    local.dataset.state = "applied";
  } else if (event?.draft) {
    local.textContent = "변경 없음";
    local.title = "현재 이벤트에 미적용 변경이 없습니다.";
    local.dataset.state = "session";
  } else {
    local.textContent = "저장됨";
    local.title = "프로젝트에 저장된 상태입니다.";
    local.dataset.state = "project";
  }
  if (remote) {
    const remoteStatus = remotePersistenceLabel(store.getAutoSaveState());
    remote.textContent = remoteStatus.text;
    remote.title = remoteStatus.text;
    remote.dataset.state = remoteStatus.state;
  }
  const save = footer.querySelector<HTMLButtonElement>('[data-testid="event-editor-save"]');
  const dirty = local.dataset.state === "working" || local.dataset.state === "conflict" || local.dataset.state === "new-pristine";
  const remoteFailed = remote?.dataset.state === "error";
  save?.classList.toggle("is-dirty", dirty);
  save?.classList.toggle("is-remote-error", remoteFailed);
  if (save) {
    save.title = remoteFailed
      ? (remote?.textContent || "저장 실패")
      : "저장하고 닫기 (Ctrl+Enter)";
  }
}

function remotePersistenceLabel(autoSave: AutoSaveState): { readonly text: string; readonly state: string } {
  const db = store.getDbPersistenceStatus();
  if (db.kind === "not-configured") return { text: "저장소 미설정", state: "not-configured" };
  if (db.kind === "disabled") {
    return {
      text: db.reason === "dev-showcase" ? "임시 세션" : db.reason === "shared-demo" ? "공용 예제" : "오프라인",
      state: "disabled",
    };
  }
  switch (autoSave.kind) {
    case "pending": return { text: "저장 대기", state: "pending" };
    case "saving": return { text: "저장 중…", state: "saving" };
    case "saved": return { text: `저장됨 ${new Date(autoSave.at).toLocaleTimeString()}`, state: "saved" };
    case "error": return { text: `저장 실패: ${autoSave.message}`, state: "error" };
    case "idle": return { text: "저장 준비", state: "idle" };
  }
}

function refreshHeaderPageSegments(header: HTMLElement, request: OpenEventEditorRequest): void {
  const map = store.getCurrent().maps[request.mapId];
  const ev = map?.events.find((entry) => entry.id === request.eventId);
  // 「페이지 N/M」 카운터는 바로 아래 탭 줄과 같은 정보라 없앴다(2026-09-03).
  if (!ev) return;
  const nameInput = header.querySelector<HTMLInputElement>('[data-testid="event-editor-name"]');
  if (!nameInput) return;
  // 이 상자는 이벤트 이름이다. 페이지를 바꿔도 값이 달라질 이유가 없고, 사용자가 타이핑 중인
  // 값을 store 갱신이 뺏으면 안 된다 — 포커스가 없을 때만 모델을 따라간다(place_npc 등 외부 변경).
  const authored = ev.name?.trim() ?? "";
  const borrowed = eventNameFromPages(ev);
  if (document.activeElement !== nameInput) {
    if (nameInput.value !== authored) nameInput.value = authored;
    nameInput.title = authored || borrowed;
  }
  const nameText = header.querySelector<HTMLElement>('[data-testid="event-editor-name-text"]');
  if (nameText) nameText.textContent = authored || borrowed || "새 이벤트";
  const identity = header.querySelector<HTMLElement>('[data-testid="event-editor-identity"]');
  if (identity) {
    identity.hidden = Boolean(authored) || !borrowed;
    if (!identity.hidden) {
      identity.textContent = `표시 이름: ${eventDisplayName(ev)} (페이지 이름에서)`;
      identity.title = borrowed;
    }
  }
}

function refreshModalHeaderSaveState(header: HTMLElement, footer: HTMLElement): void {
  const headerState = header.querySelector<HTMLElement>('[data-testid="event-editor-header-save-state"]');
  const local = footer.querySelector<HTMLElement>('[data-testid="event-editor-draft-status"]');
  const remote = footer.querySelector<HTMLElement>('[data-testid="event-editor-remote-status"]');
  if (!headerState || !local || !remote) return;
  const durable = remote.dataset.state === "saved";
  const applied = local.dataset.state === "project" || local.dataset.state === "applied";
  headerState.textContent = durable && applied ? `✓ ${remote.textContent}` : `${local.textContent} · ${remote.textContent}`;
  headerState.dataset.localState = local.dataset.state ?? "unknown";
  headerState.dataset.remoteState = remote.dataset.state ?? "unknown";
  headerState.title = `${local.title}\n${remote.title}`;
}

function footerButton(text: string, testId: string, onClick?: () => void, primary = false, extraClass = ""): HTMLButtonElement {
  const classes = ["btn", "event-editor-footer-button", primary ? "primary" : "", extraClass].filter(Boolean).join(" ");
  const props = {
    class: classes,
    text,
    attrs: { type: "button", "aria-label": footerButtonAccessibleName(text) },
    dataset: { testid: testId },
    on: onClick ? { click: onClick } : undefined,
  };
  return el("button", props) as HTMLButtonElement;
}

/** 「저장하고 닫기」의 확정 단축키를 보조기술과 툴팁에 함께 알린다. 처리는 handleModalKeyDown. */
function withConfirmShortcut(button: HTMLButtonElement): HTMLButtonElement {
  button.setAttribute("aria-keyshortcuts", "Control+Enter Meta+Enter");
  button.title = "저장하고 닫기 (Ctrl+Enter)";
  return button;
}

/** 맨 위 층이 이 창의 `<details>` 메뉴면 바로 걷는다. open이 이미 꺼져 있어도 포함한다.
 *  도움말·확인 창처럼 다른 층은 건드리지 않는다. */
function dismissTopDetailsLayer(root: HTMLElement): void {
  for (let guard = 0; guard < 8; guard += 1) {
    let top: HTMLDetailsElement | null = null;
    for (const node of root.querySelectorAll("details")) {
      if (isTopModal(node)) {
        top = node;
        break;
      }
    }
    if (!top) return;
    closeDetailsLayerNow(top);
  }
}

function handleModalKeyDown(event: KeyboardEvent, request: OpenEventEditorRequest): void {
  if (event.key === "Escape") return;
  // Ctrl/Cmd+Enter = 「저장하고 닫기」. 안쪽 입력이 소유하거나 처리한 키와 IME 조합 중인 키는 건드리지 않는다.
  // 포커스된 입력을 먼저 blur 해 그 change(이벤트 이름 등)를 커밋한 뒤 같은 버튼 경로로 저장한다.
  if ((event.ctrlKey || event.metaKey) && !event.altKey && !event.shiftKey && event.key === "Enter") {
    if (event.defaultPrevented || event.isComposing) return;
    if (event.target instanceof Element && event.target.closest("[data-owns-ctrl-enter]")) return;
    const root = event.currentTarget instanceof HTMLElement ? event.currentTarget : null;
    const save = root?.querySelector<HTMLButtonElement>('[data-testid="event-editor-save"]');
    if (!root || !save || save.disabled) return;
    event.preventDefault();
    event.stopPropagation();
    const active = root.ownerDocument.activeElement;
    if (active instanceof HTMLElement && root.contains(active)) active.blur();
    save.click();
    return;
  }
  // Ctrl/Cmd+S = 「적용」(닫지 않고 저장). ⋯ 메뉴 안의 같은 버튼을 누른다.
  // data-owns-ctrl-enter 는 Ctrl/Cmd+Enter(저장하고 닫기)만 양보한다. S 는 그 칸도 적용이다.
  if ((event.ctrlKey || event.metaKey) && !event.altKey && !event.shiftKey && event.key.toLowerCase() === "s") {
    if (event.defaultPrevented || event.isComposing) return;
    const root = event.currentTarget instanceof HTMLElement ? event.currentTarget : null;
    const apply = root?.querySelector<HTMLButtonElement>('[data-testid="event-editor-apply"]');
    if (!root || !apply || apply.disabled) return;
    event.preventDefault();
    event.stopPropagation();
    const active = root.ownerDocument.activeElement;
    if (active instanceof HTMLElement && root.contains(active)) active.blur();
    apply.click();
    return;
  }
  if ((event.ctrlKey || event.metaKey) && !event.altKey && event.key.toLowerCase() === "k") {
    event.preventDefault();
    event.stopPropagation();
    openActiveEventCommandPicker(request.mapId, request.eventId);
    return;
  }
  if ((event.ctrlKey || event.metaKey) && !event.altKey && ["z", "y"].includes(event.key.toLowerCase())) {
    // Text fields retain native undo. Even an empty page history owns this key:
    // it must never fall through to the global map stack beneath the draft.
    event.stopPropagation();
    if (isTextEditingTarget(event.target)) return;
    event.preventDefault();
    undoActiveEventCommands(request.mapId, request.eventId, event.key.toLowerCase() === "y" || event.shiftKey);
    return;
  }
  if (event.key !== "Delete" || event.ctrlKey || event.metaKey || event.altKey) return;
  if (isTextEditingTarget(event.target)) return;

  // 맨 Delete 로는 이벤트를 지우지 않는다.
  //
  // 예전엔 가드가 «텍스트 입력»과 «명령 리스트» 둘뿐이고 **나머지 모달 전체**에서 Delete 가
  // 이벤트를 통째로 지웠다 — 설정 레일, 그래픽 패널, 페이지 탭, 빈 여백까지 전부 그 영역이다.
  // 페이지 탭을 클릭해 포커스가 거기 있는 상태에서 「명령 하나 지우려고」 Delete 를 누르면
  // 이벤트가 사라졌다. 파괴 반경이 큰 동작일수록 우연히 닿는 표면이 넓으면 안 된다.
  //
  // 이벤트 삭제의 입구는 헤더 ⋯ 메뉴의 「이벤트 삭제」다. 명령 삭제는 명령 줄이 자기 키다운에서
  // 처리하고 stopPropagation 하므로(commandListContextMenu.ts) 여기까지 오지 않는다.
  // 여기 닿은 Delete 는 삼킨다 — 흘려보내면 브라우저 기본 동작이나 상위 리스너에 닿는다.
  event.preventDefault();
  event.stopPropagation();
}

function isTextEditingTarget(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  const tag = target.tagName;
  return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || target.isContentEditable;
}


/**
 * 푸터 버튼의 접근성 이름.
 *
 * 예전 이 스위치는 `반영하고 닫기` / `닫기` / `반영하고 계속` 세 라벨만 알고 있었다. 그런데
 * 출하 라벨은 `삭제` / `취소` / `적용` / `저장하고 닫기` 라 **모든 호출이 default 로 떨어지는
 * 죽은 스위치**였다 — DESIGN.md 의 푸터 계약이 코드에서 되돌려졌는데 이 함수만 남은 흔적이다.
 * 이제 실제 라벨을 받아, 특히 파괴적 동작은 «무엇을» 지우는지까지 읽어준다.
 */
function footerButtonAccessibleName(text: string): string {
  switch (text) {
    case "이벤트 삭제":
      return "이벤트 삭제: 이 이벤트와 모든 페이지를 지웁니다";
    case "취소":
      return "취소: 변경을 버리고 닫기";
    case "적용":
      return "적용: 프로젝트에 반영하고 계속 편집";
    case "저장하고 닫기":
      return "저장하고 닫기: 반영하고 편집기를 닫습니다";
    case "테스트":
      return "이 이벤트 테스트";
    default:
      return text;
  }
}

/** Cached boundary candidates; interior traversal stays native. Observer records
 * are drained on the key itself, so same-task hidden/disabled changes are seen. */
export function installFocusTrap(backdropEl: HTMLElement, windowEl: HTMLElement): () => void {
  const doc = windowEl.ownerDocument;
  const view = doc.defaultView;
  const selector = "button, [href], input, select, textarea, summary, [tabindex]";
  let dirty = true;
  let first: HTMLElement | undefined;
  let last: HTMLElement | undefined;
  const invalidate = () => { dirty = true; };
  const observer = typeof MutationObserver === "undefined" ? undefined : new MutationObserver(invalidate);
  const attributes = ["hidden", "disabled", "tabindex", "href", "class", "style", "open", "inert", "type"];
  observer?.observe(windowEl, { subtree: true, childList: true, attributes: true, attributeFilter: attributes });
  // Visibility may also be controlled by an ancestor of the dialog window.
  for (let parent = windowEl.parentElement; parent; parent = parent.parentElement) observer?.observe(parent, { attributes: true, attributeFilter: attributes });
  view?.addEventListener("resize", invalidate);
  const usable = (element: HTMLElement): boolean => {
    if (element.tabIndex < 0 || element.matches(":disabled, [inert], input[type='hidden']") || element.closest("[hidden], [inert]")) return false;
    for (let parent = element.parentElement; parent && parent !== windowEl; parent = parent.parentElement) {
      if (parent.tagName === "DETAILS" && !parent.hasAttribute("open")) {
        const summary = parent.querySelector("summary");
        if (!summary?.contains(element)) return false;
      }
    }
    if (element.offsetParent === null && element.getClientRects().length === 0) return false;
    const visibility = view?.getComputedStyle(element).visibility;
    return visibility !== "hidden" && visibility !== "collapse";
  };
  const refresh = (): void => {
    first = undefined;
    last = undefined;
    // Reject known hidden subtrees before asking any candidate for geometry.
    const walker = doc.createTreeWalker(windowEl, 1, {
      acceptNode(node) {
        const element = node as HTMLElement;
        if (element.hidden || element.hasAttribute("inert")) return 2; // FILTER_REJECT
        if (element.parentElement?.tagName === "DETAILS" && !element.parentElement.hasAttribute("open") && element.tagName !== "SUMMARY") return 2;
        return element.matches(selector) ? 1 : 3; // ACCEPT / SKIP
      },
    });
    // First/last only: reverse traversal avoids geometry reads for every row.
    let node = walker.nextNode();
    while (node && !usable(node as HTMLElement)) node = walker.nextNode();
    first = (node as HTMLElement | null) ?? undefined;
    walker.currentNode = windowEl;
    node = walker.lastChild();
    if (node) {
      let child: Node | null;
      while ((child = walker.lastChild())) node = child;
      while (node && !usable(node as HTMLElement)) node = walker.previousNode();
      last = (node as HTMLElement | null) ?? undefined;
    }
    dirty = false;
  };
  const trap = (event: KeyboardEvent): void => {
    const aiPop = windowEl.querySelector<HTMLElement>('[data-testid="event-editor-ai-status-pop"]');
    const owningTop = isTopModal(backdropEl) || Boolean(aiPop && !aiPop.hidden && isTopModal(aiPop));
    if (event.key !== "Tab" || !owningTop) return;
    if (observer?.takeRecords().length) dirty = true;
    // Without observer support, recompute rather than use stale boundaries.
    if (dirty || !observer || (first && !usable(first)) || (last && !usable(last))) refresh();
    if (!first || !last) { event.preventDefault(); return; }
    const active = doc.activeElement;
    if (!windowEl.contains(active) || (active instanceof HTMLElement && !usable(active))) {
      event.preventDefault();
      (event.shiftKey ? last : first).focus({ preventScroll: true });
    } else if (event.shiftKey && active === first) {
      event.preventDefault(); last.focus({ preventScroll: true });
    } else if (!event.shiftKey && active === last) {
      event.preventDefault(); first.focus({ preventScroll: true });
    }
  };
  doc.addEventListener("keydown", trap, true);
  return () => { doc.removeEventListener("keydown", trap, true); observer?.disconnect(); view?.removeEventListener("resize", invalidate); };
}
function focusFirstDialogControl(root: HTMLElement): void {
  const candidates = root.querySelectorAll<HTMLElement>(
    ".event-editor-modal-body input:not(:disabled), " +
      ".event-editor-modal-body select:not(:disabled), " +
      ".event-editor-modal-body textarea:not(:disabled), " +
      ".event-editor-modal-body button:not(:disabled), " +
      "button:not(:disabled), input:not(:disabled), select:not(:disabled), textarea:not(:disabled)"
  );
  const first = Array.from(candidates).find((node) => !node.hidden && !node.closest("[hidden]"));
  if (first instanceof HTMLElement) first.focus({ preventScroll: true });
  root.scrollTo({ left: 0, top: 0 });
}

const EVENT_EDITOR_SCROLL_SELECTORS = [
  ".event-editor-settings-main",
  ".event-page-props",
  ".event-page-number-tabs",
  ".evt-page-segments",
  ".cmd-list",
  ".story",
  ".event-editor-commands-column",
] as const;

type EventEditorScrollSnapshot = {
  readonly selector: (typeof EVENT_EDITOR_SCROLL_SELECTORS)[number];
  readonly left: number;
  readonly top: number;
};

function captureEventEditorScroll(root: HTMLElement): readonly EventEditorScrollSnapshot[] {
  return EVENT_EDITOR_SCROLL_SELECTORS.flatMap((selector) => {
    const element = root.querySelector(selector);
    if (!(element instanceof HTMLElement)) return [];
    return [{
      selector,
      left: readScrollNumber(element, "scrollLeft"),
      top: readScrollNumber(element, "scrollTop"),
    }];
  });
}

function restoreEventEditorScroll(root: HTMLElement, snapshots: readonly EventEditorScrollSnapshot[]): void {
  applyEventEditorScroll(root, snapshots);
  if (typeof window === "undefined" || typeof window.requestAnimationFrame !== "function") return;
  window.requestAnimationFrame(() => applyEventEditorScroll(root, snapshots));
}

function applyEventEditorScroll(root: HTMLElement, snapshots: readonly EventEditorScrollSnapshot[]): void {
  for (const snapshot of snapshots) {
    if (snapshot.left === 0 && snapshot.top === 0) continue;
    const element = root.querySelector(snapshot.selector);
    if (!(element instanceof HTMLElement)) continue;
    element.scrollLeft = snapshot.left;
    element.scrollTop = snapshot.top;
  }
}

function readScrollNumber(node: HTMLElement, key: "scrollLeft" | "scrollTop"): number {
  const value = (node as unknown as Record<string, unknown>)[key];
  return typeof value === "number" && Number.isFinite(value) ? value : 0;
}

type EventEditorInteractionSnapshot = {
  readonly focusTestId?: string;
  readonly focusTestIdIndex?: number;
  readonly focusPageId?: string;
  readonly focusCustomSelectFor?: string;
  readonly focusCommandPath?: string;
  readonly selectionEnd?: number;
  readonly selectionStart?: number;
  readonly selectedCommandPath?: string;
  readonly openDetailsTestIds: readonly string[];
};

function captureEventEditorInteraction(root: HTMLElement): EventEditorInteractionSnapshot {
  const active = document.activeElement instanceof HTMLElement && root.contains(document.activeElement)
    ? document.activeElement
    : null;
  const focusTestId = active?.dataset.testid;
  const focusCustomSelectFor = active?.dataset.customSelectFor;
  const matchingFocusNodes = focusTestId
    ? Array.from(root.querySelectorAll<HTMLElement>(`[data-testid="${focusTestId}"]`))
    : [];
  const selection = active as (HTMLInputElement | HTMLTextAreaElement | null);
  return {
    ...(focusTestId ? { focusTestId, focusTestIdIndex: Math.max(0, matchingFocusNodes.indexOf(active!)) } : {}),
    ...(active?.dataset.pageId ? { focusPageId: active.dataset.pageId } : {}),
    ...(focusCustomSelectFor ? { focusCustomSelectFor } : {}),
    ...(active?.closest<HTMLElement>(".cmd-item, .row, .leaf")?.dataset.cmdPath
      ? { focusCommandPath: active.closest<HTMLElement>(".cmd-item, .row, .leaf")!.dataset.cmdPath }
      : {}),
    ...(typeof selection?.selectionStart === "number" ? { selectionStart: selection.selectionStart } : {}),
    ...(typeof selection?.selectionEnd === "number" ? { selectionEnd: selection.selectionEnd } : {}),
    ...(root.querySelector<HTMLElement>(".cmd-item.selected, .row.selected, .leaf.selected")?.dataset.cmdPath
      ? { selectedCommandPath: root.querySelector<HTMLElement>(".cmd-item.selected, .row.selected, .leaf.selected")!.dataset.cmdPath }
      : {}),
    openDetailsTestIds: Array.from(root.querySelectorAll<HTMLDetailsElement>("details"))
      .filter((details) => details.open && Boolean(details.dataset.testid))
      .map((details) => details.dataset.testid!),
  };
}

function restoreEventEditorInteraction(root: HTMLElement, snapshot: EventEditorInteractionSnapshot): void {
  for (const testId of snapshot.openDetailsTestIds) {
    const details = root.querySelector<HTMLDetailsElement>(`[data-testid="${testId}"]`);
    if (details) details.open = true;
  }

  let focusTarget: HTMLElement | null = null;
  if (snapshot.focusPageId) {
    focusTarget = Array.from(root.querySelectorAll<HTMLElement>(".evt-page-segment[data-page-id]"))
      .find((candidate) => candidate.dataset.pageId === snapshot.focusPageId) ?? null;
  }
  if (!focusTarget && snapshot.focusCustomSelectFor) {
    focusTarget = root.querySelector<HTMLElement>(`[data-custom-select-for="${snapshot.focusCustomSelectFor}"]`);
  }
  if (!focusTarget && snapshot.focusTestId) {
    focusTarget = Array.from(root.querySelectorAll<HTMLElement>(`[data-testid="${snapshot.focusTestId}"]`))[
      snapshot.focusTestIdIndex ?? 0
    ] ?? null;
  }
  if (!focusTarget && snapshot.focusCommandPath) {
    let row = findRenderedCommand(root, snapshot.focusCommandPath);
    const list = root.querySelector<HTMLElement>(".cmd-list");
    if (!row && list && !list.hidden && list.hasAttribute("aria-busy")) {
      finishCommandListMount(list);
      row = findRenderedCommand(root, snapshot.focusCommandPath);
    }
    // When history removes the focused row, keep shortcuts in the modal via the append button.
    focusTarget = row?.querySelector<HTMLElement>(".cmd-head, .line") ?? row
      ?? (list && !list.hidden ? list.querySelector<HTMLElement>(".cmd-empty-line") : null);
  }
  if (!focusTarget) return;
  focusTarget.focus({ preventScroll: true });
  if (
    snapshot.selectionStart !== undefined
    && snapshot.selectionEnd !== undefined
    && "setSelectionRange" in focusTarget
    && typeof focusTarget.setSelectionRange === "function"
  ) {
    focusTarget.setSelectionRange(snapshot.selectionStart, snapshot.selectionEnd);
  }
}

function findRenderedCommand(root: HTMLElement, encodedPath: string): HTMLElement | null {
  return Array.from(root.querySelectorAll<HTMLElement>(".cmd-item, .row, .leaf"))
    .find((candidate) => candidate.dataset.cmdPath === encodedPath) ?? null;
}
