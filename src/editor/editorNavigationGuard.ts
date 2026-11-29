// 프로젝트가 열린 동안 브라우저 뒤로/앞으로가 편집기를 떠나지 못하게 하고,
// 마우스 옆 단추(뒤로=button 3, 앞으로=button 4)는 실행 취소/다시 실행으로 쓴다.
//
// 히스토리(Alt+←, 트랙패드 스와이프, history.back)는 맵 사이 이동은 그대로 두고,
// 문서 밖으로 나가는 한 칸만 센티넬로 되돌린다. 프로젝트 목록으로 나가는 것은
// 화면의 명시적 이동(location 대입, 링크)만 한다.
//
// 옆 단추의 기본 동작은 히스토리 탐색이다. Chrome 은 button 3/4 의 mouseup 에서
// 뒤로 가고, auxclick·pointerdown 도 같은 기본 동작을 연다. 셋 다 막는다.
// pointerup·mousedown 도 같이 막아 떼는 순간에만 탐색하는 경로를 남기지 않는다.

import {
  editorFloorState,
  editorHistoryStayState,
  editorSentinelState,
} from "@/editor/editorHistoryState";
import {
  historyHotkeyOwnedByPanel,
  isTextEditingElement,
  runRedoWithFeedback,
  runUndoWithFeedback,
} from "@/editor/hotkeys";

/** 히스토리 기본 동작을 취소할 이벤트. pointerdown 에서 되돌리기를 한 번 실행한다. */
export const EDITOR_HISTORY_POINTER_TYPES = ["pointerdown", "pointerup", "mousedown", "mouseup", "auxclick"] as const;

const MOUSE_BACK_BUTTON = 3;
const MOUSE_FORWARD_BUTTON = 4;

const HISTORY_SURFACE_SELECTOR = [
  "[data-testid='event-editor-modal']:not([hidden])",
  "[data-testid='resource-modal']",
  "[data-testid='database-modal']:not(.is-docked)",
  "[data-testid='structure-kit-editor']",
  "[data-testid='walk-encounter-modal']",
  "[data-testid='walk-encounter-list']",
].join(", ");

let installed = false;
let sawPointerDown = false;

function isHistoryButton(button: number): boolean {
  return button === MOUSE_BACK_BUTTON || button === MOUSE_FORWARD_BUTTON;
}

function eventButton(event: Event): number {
  if (!("button" in event)) return -1;
  const button = (event as MouseEvent).button;
  return typeof button === "number" ? button : -1;
}

function historyChordTarget(): EventTarget {
  const active = document.activeElement;
  if (active instanceof HTMLElement && active.isConnected && active !== document.body && active !== document.documentElement) {
    return active;
  }
  return document.querySelector<HTMLElement>(HISTORY_SURFACE_SELECTOR) ?? document;
}

/**
 * 열린 창이 자기 실행 취소를 갖고 있으면 그 키 경로로 넘긴다.
 * 이벤트 편집기·자료집·구조물 편집기는 document/창 리스너로 Ctrl+Z 를 받는다.
 * 맵 스택을 직접 부르면 그 창이 한 단계 더 되돌아간다.
 */
function ownsHistoryChord(): boolean {
  if (historyHotkeyOwnedByPanel()) return true;
  if (typeof document === "undefined") return false;
  return document.querySelector("[data-testid='structure-kit-editor']") !== null;
}

function dispatchHistoryChord(redo: boolean): void {
  const key = redo ? "y" : "z";
  const event = new window.KeyboardEvent("keydown", {
    key,
    code: redo ? "KeyY" : "KeyZ",
    ctrlKey: true,
    bubbles: true,
    cancelable: true,
  });
  historyChordTarget().dispatchEvent(event);
}

/**
 * 마우스 뒤로(3)는 실행 취소, 앞으로(4)는 다시 실행.
 * 글자 칸에 포커스가 있으면 브라우저 글자 실행 취소를 빼앗지 않는다.
 * @returns 편집기 실행 취소/다시 실행을 실제로 호출했으면 true.
 */
export function applyMouseHistoryButton(button: number, focus: unknown = document.activeElement): boolean {
  if (!isHistoryButton(button)) return false;
  if (isTextEditingElement(focus)) return false;
  const redo = button === MOUSE_FORWARD_BUTTON;
  if (ownsHistoryChord()) {
    dispatchHistoryChord(redo);
    return true;
  }
  return redo ? runRedoWithFeedback() : runUndoWithFeedback();
}

function onHistoryPointer(event: Event): void {
  const button = eventButton(event);
  if (!isHistoryButton(button)) return;
  event.preventDefault();
  event.stopPropagation();
  if (event.type === "pointerdown") {
    sawPointerDown = true;
    applyMouseHistoryButton(button);
    return;
  }
  if (event.type === "mouseup") {
    if (!sawPointerDown) applyMouseHistoryButton(button);
    sawPointerDown = false;
  }
}

function armEditorHistory(): void {
  const history = window.history;
  if (!history?.replaceState || !history.pushState) return;
  const url = window.location.href;
  history.replaceState(editorFloorState(history.state), "", url);
  history.pushState(editorSentinelState(history.state), "", url);
}

function onPopState(event: PopStateEvent): void {
  const stay = editorHistoryStayState(event.state);
  if (!stay) return;
  try {
    window.history.pushState(stay, "", window.location.href);
  } catch {
    /* file:// 등 pushState 를 거절하는 환경 */
  }
}

const pointerOptions: AddEventListenerOptions = { capture: true, passive: false };

/**
 * 프로젝트가 열린 편집기 부팅에서 한 번 설치한다.
 * 시작 화면에는 설치하지 않는다 — 그 화면의 뒤로 단추는 칸 이동이다.
 */
export function installEditorNavigationGuard(): () => void {
  if (installed || typeof window === "undefined") return () => {};
  installed = true;
  sawPointerDown = false;
  try {
    armEditorHistory();
  } catch {
    /* 히스토리를 쓸 수 없어도 단추 가로채기는 설치한다 */
  }
  for (const type of EDITOR_HISTORY_POINTER_TYPES) {
    window.addEventListener(type, onHistoryPointer, pointerOptions);
  }
  window.addEventListener("popstate", onPopState);
  return () => {
    for (const type of EDITOR_HISTORY_POINTER_TYPES) {
      window.removeEventListener(type, onHistoryPointer, pointerOptions);
    }
    window.removeEventListener("popstate", onPopState);
    installed = false;
    sawPointerDown = false;
  };
}
