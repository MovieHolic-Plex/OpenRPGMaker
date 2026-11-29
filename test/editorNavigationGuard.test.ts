/**
 * 프로젝트가 열린 편집기에서 마우스 옆 단추와 브라우저 뒤로가기가
 * 시작 화면으로 나가지 않는지, 옆 단추는 실행 취소/다시 실행인지.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { Window } from "happy-dom";

const toastSpy = vi.hoisted(() => vi.fn());
vi.mock("@/util/toast", () => ({ toast: (...args: unknown[]) => toastSpy(...args) }));

import { addDatabaseRecord, updateDatabaseRecord } from "@/editor/databaseActions";
import {
  editorHistoryStayState,
  editorMapHistoryState,
  isEditorHistoryFloor,
} from "@/editor/editorHistoryState";
import { applyMouseHistoryButton, installEditorNavigationGuard } from "@/editor/editorNavigationGuard";
import { editorState } from "@/editor/editorState";
import { installMapUrlSync } from "@/editor/mapUrlSync";
import { getMapEditHistoryDepth, recordProjectSnapshot, resetMapEditHistory } from "@/editor/mapEditHistory";
import { createBlankProject } from "@/project/defaults";
import { store } from "@/project/store";

const PAGE = "http://127.0.0.1:9999/index.html";

let dom: Window | null = null;
let uninstallGuard: (() => void) | null = null;
let uninstallMaps: (() => void) | null = null;

function historyButton(type: string, button: number): Event {
  const window = dom!;
  const init = { button, bubbles: true, cancelable: true };
  if (type.startsWith("pointer") && typeof window.PointerEvent === "function") {
    return new window.PointerEvent(type, init);
  }
  return new window.MouseEvent(type, init);
}

beforeEach(() => {
  toastSpy.mockClear();
  store.replace(createBlankProject());
  resetMapEditHistory();
  dom = new Window({ url: PAGE });
  vi.stubGlobal("window", dom);
  vi.stubGlobal("document", dom.document);
  vi.stubGlobal("HTMLElement", dom.HTMLElement);
  vi.stubGlobal("KeyboardEvent", dom.KeyboardEvent);
  vi.stubGlobal("MouseEvent", dom.MouseEvent);
});

afterEach(() => {
  uninstallGuard?.();
  uninstallMaps?.();
  uninstallGuard = null;
  uninstallMaps = null;
  editorState.set({ currentMapId: null });
  dom?.close();
  dom = null;
  vi.unstubAllGlobals();
});

function pushUndoStep(name: string): void {
  const id = addDatabaseRecord("items");
  recordProjectSnapshot(name);
  updateDatabaseRecord("items", id, { name });
}

describe("editor history stay", () => {
  it("keeps map steps inside the editor and re-arms only the floor", () => {
    expect(editorHistoryStayState(editorMapHistoryState("town"))).toBeNull();
    const floor = editorHistoryStayState({ oprnEditor: true, oprnEditorFloor: true, mapId: "town" });
    expect(floor).toMatchObject({ oprnEditor: true, mapId: "town" });
    expect(isEditorHistoryFloor(floor)).toBe(false);
    expect(editorHistoryStayState(null)).toMatchObject({ oprnEditor: true });
    expect(isEditorHistoryFloor(editorHistoryStayState(null))).toBe(false);
  });

  it("re-arms a sentinel when history lands on the editor floor or an untagged entry", () => {
    uninstallGuard = installEditorNavigationGuard();
    const history = dom!.history;
    expect(history.state).toMatchObject({ oprnEditor: true });
    expect(isEditorHistoryFloor(history.state)).toBe(false);

    dom!.dispatchEvent(new dom!.PopStateEvent("popstate", {
      state: { oprnEditor: true, oprnEditorFloor: true, mapId: "town" },
    }));
    expect(dom!.location.pathname).toBe("/index.html");
    expect(history.state).toMatchObject({ oprnEditor: true, mapId: "town" });
    expect(isEditorHistoryFloor(history.state)).toBe(false);

    dom!.dispatchEvent(new dom!.PopStateEvent("popstate", { state: null }));
    expect(dom!.location.pathname).toBe("/index.html");
    expect(history.state).toMatchObject({ oprnEditor: true });
    expect(isEditorHistoryFloor(history.state)).toBe(false);
  });

  it("keeps history.back on an in-editor map entry and still allows an explicit URL change", () => {
    uninstallMaps = installMapUrlSync();
    editorState.set({ currentMapId: "town" });
    uninstallGuard = installEditorNavigationGuard();
    editorState.set({ currentMapId: "cave" });
    expect(dom!.location.search).toContain("map=cave");
    expect(dom!.history.state).toMatchObject({ oprnEditor: true, mapId: "cave" });

    dom!.history.back();
    expect(dom!.location.pathname).toBe("/index.html");
    expect(dom!.location.search).toContain("map=town");
    expect(dom!.history.state).toMatchObject({ oprnEditor: true, mapId: "town" });
    expect(isEditorHistoryFloor(dom!.history.state)).toBe(false);

    dom!.location.assign("http://127.0.0.1:9999/start-screen.html#home");
    expect(dom!.location.pathname).toBe("/start-screen.html");
  });
});

describe("mouse back and forward buttons", () => {
  it("cancels buttons 3 and 4 and maps them to undo and redo once per gesture", () => {
    uninstallGuard = installEditorNavigationGuard();
    pushUndoStep("검");
    const depth = getMapEditHistoryDepth();

    const down = historyButton("pointerdown", 3);
    dom!.dispatchEvent(down);
    expect(down.defaultPrevented).toBe(true);
    expect(getMapEditHistoryDepth()).toBe(depth - 1);

    const up = historyButton("mouseup", 3);
    const aux = historyButton("auxclick", 3);
    dom!.dispatchEvent(up);
    dom!.dispatchEvent(aux);
    expect(up.defaultPrevented).toBe(true);
    expect(aux.defaultPrevented).toBe(true);
    expect(getMapEditHistoryDepth()).toBe(depth - 1);

    const forward = historyButton("pointerdown", 4);
    dom!.dispatchEvent(forward);
    expect(forward.defaultPrevented).toBe(true);
    expect(getMapEditHistoryDepth()).toBe(depth);

    const middle = historyButton("auxclick", 1);
    dom!.dispatchEvent(middle);
    expect(middle.defaultPrevented).toBe(false);
    expect(getMapEditHistoryDepth()).toBe(depth);
  });

  it("undoes from mouseup when the browser does not emit pointerdown", () => {
    uninstallGuard = installEditorNavigationGuard();
    pushUndoStep("창");
    const depth = getMapEditHistoryDepth();
    const up = historyButton("mouseup", 3);
    dom!.dispatchEvent(up);
    expect(up.defaultPrevented).toBe(true);
    expect(getMapEditHistoryDepth()).toBe(depth - 1);
  });

  it("does not take undo while a text field is focused", () => {
    uninstallGuard = installEditorNavigationGuard();
    pushUndoStep("방패");
    const depth = getMapEditHistoryDepth();
    const input = dom!.document.createElement("input");
    dom!.document.body.appendChild(input);
    input.focus();

    const down = historyButton("pointerdown", 3);
    dom!.dispatchEvent(down);
    expect(down.defaultPrevented).toBe(true);
    expect(getMapEditHistoryDepth()).toBe(depth);
    expect(applyMouseHistoryButton(4, input)).toBe(false);
    expect(getMapEditHistoryDepth()).toBe(depth);
  });

  it("routes the button through the open panel instead of the map undo stack", () => {
    uninstallGuard = installEditorNavigationGuard();
    pushUndoStep("지도");
    const depth = getMapEditHistoryDepth();
    const modal = dom!.document.createElement("div");
    modal.dataset.testid = "event-editor-modal";
    let chords = 0;
    modal.addEventListener("keydown", (event) => {
      const keyEvent = event as KeyboardEvent;
      if (keyEvent.ctrlKey && keyEvent.key.toLowerCase() === "z") {
        chords += 1;
        keyEvent.preventDefault();
      }
    });
    dom!.document.body.appendChild(modal);

    dom!.dispatchEvent(historyButton("pointerdown", 3));
    expect(chords).toBe(1);
    expect(getMapEditHistoryDepth()).toBe(depth);
  });
});
