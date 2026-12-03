// editor/panels/canvasToolPill.ts
// 캔버스 위 도구막대 — 칠하기 · 영역 선택 · 채우기 | 되돌리기 | 배율 | 조수에게 맡기기.
//
// 2026-11-24(btn-vqa-map PR 1): 오너 흐름 「드래그로 영역 잡고 → 지시」의 입구인 영역 선택(V)이 단축키·⌘K 에만 있었다.
// 그 자리를 「사각형으로 칠하기」가 차지하고 있었으므로 바꿨다. 화면 밀기는 Space·가운데 버튼 끌기와 같아 뺐다.
// 지형·이벤트 레이어에서는 타일 붓이 맞지 않아 영역 선택만 보인다.
//
// 2026-11 개편(시안 mock-editor-*.png): 캔버스 위에 떠 있는 것은 이 알약 하나다. 예전 오른쪽 위 막대의
// 로케이션·배경 미리보기·걷기 전투·AI 빠른 작업·「더 보기」(격자·맵 PNG)와 왼쪽 아래 저작 여정은
// 처음 30분에 쓰지 않는 것이라 ⌘K 명령으로만 닿는다(commandRegistry.ts CANVAS_MOVED_COMMANDS).
// 코드는 지우지 않았다 — 명령이 같은 함수를 부른다.
//
// 상태는 editorState 하나다. 도구 단추는 tileToolbarActions 의 selectTileTool 을
// 그대로 불러 단축키(B·G·Space·숫자)와 같은 전이를 탄다. testid 는 옛 계약(tool-paint·tool-fill·tool-pan,
// editor-zoom-*)을 이 알약이 가진다 — 왼쪽 도구 줄의 같은 두 단추는 palette-tool-paint/fill 로 물러났다(한 화면에
// 같은 testid 가 둘이면 Playwright strict 모드가 깨진다). 되돌리기는 왼쪽 쌍이 oprn-tool-undo 를 지키므로 canvas-tool-undo.
import { editorState, EDITOR_ZOOM_LEVELS, type EditorState, type EditorZoom } from "@/editor/editorState";
import { runRedoWithFeedback, runUndoWithFeedback } from "@/editor/hotkeys";
import { getMapEditHistoryState, MAP_EDIT_HISTORY_EVENT, pendingHistoryLabels } from "@/editor/mapEditHistory";
import { isLocationDrawMode } from "@/editor/locationDrawMode";
import { layerUiLabel, toolLabel, uiLabel } from "@/editor/uiCopy";
import { selectTileTool, selectWfcTool, isTileToolbarItemActive } from "@/editor/panels/tileToolbarActions";
import { installDelayedTooltips } from "@/editor/delayedTooltipRollout";
import { runWhenPointerReleased } from "@/editor/pointerStrokeGate";
import { makeSvgIcon } from "@/editor/panels/tileToolbarIcons";
import { FLOATING_MINIMAP_SHOWN_EVENT, FLOATING_MINIMAP_TOGGLE_EVENT, isFloatingMinimapShown } from "@/editor/panels/floatingMinimapHud";
import { clearChildren, el } from "@/util/dom";

const SVG_NS = "http://www.w3.org/2000/svg";

const PILL_ICONS = {
  paint: "M10 2l4 4-6.5 6.5H3.5v-4z",
  select: "",
  fill: "M3 7l5-5 5 5-5 5z M13.5 10.5c0 1-.7 2-1.5 2s-1.5-1-1.5-2 1.5-2.5 1.5-2.5 1.5 1.5 1.5 2.5z",
  undo: "M4 6.5h6a3.5 3.5 0 010 7H7 M6.5 3.5L3.5 6.5l3 3",
  redo: "M12 6.5H6a3.5 3.5 0 000 7h3 M9.5 3.5l3 3-3 3",
  wfc: "M2.5 2.5h4.5v4.5H2.5z M9 2.5h4.5v4.5H9z M2.5 9h4.5v4.5H2.5z M11.3 8.8l.6 1.8 1.8.6-1.8.6-.6 1.8-.6-1.8-1.8-.6 1.8-.6z",
  reroll: "M13 4.5A5.2 5.2 0 103.2 8 M13 2.5v2.6h-2.6",
} as const;

function pillIcon(name: keyof typeof PILL_ICONS): SVGSVGElement {
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("viewBox", "0 0 16 16");
  svg.setAttribute("width", "16");
  svg.setAttribute("height", "16");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  svg.setAttribute("class", "canvas-tool-pill-icon");
  if (name === "select") {
    const icon = makeSvgIcon("select");
    icon.setAttribute("width", "16");
    icon.setAttribute("height", "16");
    icon.setAttribute("class", "canvas-tool-pill-icon");
    return icon;
  } else {
    const path = document.createElementNS(SVG_NS, "path");
    path.setAttribute("d", PILL_ICONS[name]);
    svg.append(path);
  }
  return svg;
}

type PillTool = {
  readonly id: "paint" | "select" | "wfc";
  readonly label: string;
  readonly hotkey?: string;
  /** 지형·이벤트 레이어에서도 보이는가 — 영역 선택만 그렇다. */
  readonly anyLayer?: boolean;
  /** 아이콘 옆에 보이는 짧은 글자. 영역 선택은 오너 흐름의 입구라 글자로 드러낸다. */
  readonly text?: string;
  readonly active: (state: EditorState) => boolean;
  readonly select: () => void;
};

// 영역 선택은 칠하지 않는다 — 왼쪽 드래그로 영역을 잡으면 그 자리에 지시 입력 막대가 뜬다(selectionActionChips).
// 사각형 칠하기·지우기·타일 집기·화면 밀기는 단축키(R·E·I·Space)와 ⌘K 「도구: …」 명령으로 닿는다.
export const REGION_SELECT_LABEL = "영역 선택";
const PILL_TOOLS: readonly PillTool[] = [
  { id: "paint", label: toolLabel("paint"), hotkey: "B", active: (s) => isTileToolbarItemActive("pen", s.tool, s.paintShape), select: () => selectTileTool("pen") },
  { id: "select", label: REGION_SELECT_LABEL, hotkey: "V", anyLayer: true, text: "영역", active: (s) => !isLocationDrawMode() && s.tool === "select", select: () => selectTileTool("select") },
  { id: "wfc", label: toolLabel("wfc"), active: (s) => s.tool === "wfc", select: () => selectWfcTool() },
];
// 「채우기」 는 알약에서 뺐다(버튼 줄이기 2회차) — 팔레트 「붓 설정」 의 채우기(palette-tool-fill)·G 키·⌘K 「도구: 채우기」 가 같은 도구를 고른다.

/** 이 레이어·도구 상태에서 알약에 보일 도구 id. 지형(relief)·이벤트에서는 영역 선택 하나. */
export function visiblePillToolIds(state: Pick<EditorState, "layer" | "tool">): readonly PillTool["id"][] {
  const tileLayer = state.layer !== "event" && state.tool !== "relief";
  return PILL_TOOLS.filter((tool) => tileLayer || tool.anyLayer).map((tool) => tool.id);
}

function tooltip(label: string, hotkey: string | undefined): string {
  return hotkey ? `${label} (${hotkey})` : label;
}

export function stepEditorZoom(delta: number, levels: readonly EditorZoom[], current: EditorZoom): EditorZoom {
  const index = Math.max(0, levels.indexOf(current));
  const next = index + delta;
  if (next < 0) return levels[0] ?? current;
  if (next >= levels.length) return levels[levels.length - 1] ?? current;
  return levels[next] ?? current;
}

export function zoomPercentLabel(zoom: EditorZoom): string {
  return `${Math.round(zoom * 100)}%`;
}

const pillRenderMemo = new WeakMap<HTMLElement, {
  readonly key: string;
  readonly first: Element | null;
  readonly undo?: HTMLButtonElement;
  readonly redo?: HTMLButtonElement;
  historyKey?: string;
}>();

function pillStructureKey(state: EditorState): string {
  return [
    state.zoom,
    state.tool,
    state.paintShape,
    state.layer,
    state.wfcBusy ? 1 : 0,
    isLocationDrawMode() ? 1 : 0,
  ].join("|");
}

function pillHistoryState(): {
  readonly key: string;
  readonly canUndo: boolean;
  readonly canRedo: boolean;
  readonly undoName: string;
  readonly redoName: string;
} {
  const history = getMapEditHistoryState();
  const labels = pendingHistoryLabels();
  const undoName = history.canUndo && labels.undo ? `되돌리기: ${labels.undo}` : "되돌리기";
  const redoName = history.canRedo && labels.redo ? `다시 실행: ${labels.redo}` : "다시 실행";
  return {
    key: `${history.canUndo ? 1 : 0}|${history.canRedo ? 1 : 0}|${undoName}|${redoName}`,
    canUndo: history.canUndo,
    canRedo: history.canRedo,
    undoName,
    redoName,
  };
}

function syncUndoRedoButtons(
  undo: HTMLButtonElement,
  redo: HTMLButtonElement,
  hist: ReturnType<typeof pillHistoryState>,
): void {
  if (undo.disabled !== !hist.canUndo) undo.disabled = !hist.canUndo;
  if (undo.getAttribute("aria-label") !== hist.undoName) undo.setAttribute("aria-label", hist.undoName);
  const undoTitle = `${hist.undoName} (Ctrl+Z / ⌘Z)`;
  if (undo.title !== undoTitle) undo.title = undoTitle;
  if (redo.disabled !== !hist.canRedo) redo.disabled = !hist.canRedo;
  if (redo.getAttribute("aria-label") !== hist.redoName) redo.setAttribute("aria-label", hist.redoName);
  const redoTitle = `${hist.redoName} (Ctrl+Shift+Z / ⌘⇧Z)`;
  if (redo.title !== redoTitle) redo.title = redoTitle;
}

let historyListenerHost: HTMLElement | null = null;

/** 되돌리기 가능 여부는 editorState 가 아니라 히스토리 스택이 바꾼다 — 그 통지에도 알약을 맞춘다. */
function installHistoryRefresh(container: HTMLElement): void {
  if (historyListenerHost === container) return;
  const first = historyListenerHost === null;
  historyListenerHost = container;
  if (!first || typeof window === "undefined" || typeof window.addEventListener !== "function") return;
  window.addEventListener(MAP_EDIT_HISTORY_EVENT, () => runWhenPointerReleased(() => {
    if (historyListenerHost?.isConnected) renderCanvasToolPill(historyListenerHost);
  }));
}

/**
 * 알약을 container 안에 그린다. 출력은 (배율 · 도구 · 붓 모양 · 레이어 · 구역 그리기 · 되돌리기 가능)의 함수라
 * 같은 입력이면 DOM 을 그대로 둔다(칠하기 통지가 초당 수십 번 와도 단추를 다시 만들지 않는다).
 */
export function renderCanvasToolPill(container: HTMLElement): void {
  installHistoryRefresh(container);
  const state = editorState.get();
  const key = pillStructureKey(state);
  const hist = pillHistoryState();
  const memo = pillRenderMemo.get(container);
  if (memo && memo.key === key && memo.first !== null && container.firstElementChild === memo.first && memo.first.isConnected) {
    if (memo.historyKey !== hist.key && memo.undo && memo.redo) {
      syncUndoRedoButtons(memo.undo, memo.redo, hist);
      memo.historyKey = hist.key;
    }
    return;
  }
  clearChildren(container);
  container.classList.add("canvas-tool-pill");
  container.classList.toggle("is-wfc", state.tool === "wfc");
  container.setAttribute("role", "toolbar");
  container.setAttribute("aria-label", "캔버스 도구");

  // 이벤트·지형에서는 타일 붓이 맞지 않는다 — 영역 선택만 남겨 한 줄을 짧게 둔다.
  const visible = new Set(visiblePillToolIds(state));
  {
    for (const tool of PILL_TOOLS.filter((entry) => visible.has(entry.id))) {
      const active = tool.active(state);
      container.append(el("button", {
        class: "canvas-tool-pill-button" + (active ? " is-active" : ""),
        children: [pillIcon(tool.id), ...(tool.text ? [el("span", { class: "canvas-tool-pill-button-text", text: tool.text })] : [])],
        attrs: {
          type: "button",
          "aria-label": tool.label,
          "aria-pressed": String(active),
          title: tooltip(tool.label, tool.hotkey),
          ...(active ? { "aria-current": "true" } : {}),
        },
        dataset: { testid: `tool-${tool.id}` },
        on: { click: tool.select },
      }));
    }
    container.append(el("span", { class: "canvas-tool-pill-divider", attrs: { "aria-hidden": "true" } }));
  }
  const undo = el("button", {
    class: "canvas-tool-pill-button",
    children: [pillIcon("undo")],
    attrs: { type: "button", "aria-label": hist.undoName, title: `${hist.undoName} (Ctrl+Z / ⌘Z)` },
    dataset: { testid: "canvas-tool-undo" },
    on: { click: () => { runUndoWithFeedback(); } },
  }) as HTMLButtonElement;
  undo.disabled = !hist.canUndo;
  const redo = el("button", {
    class: "canvas-tool-pill-button",
    children: [pillIcon("redo")],
    attrs: { type: "button", "aria-label": hist.redoName, title: `${hist.redoName} (Ctrl+Shift+Z / ⌘⇧Z)` },
    dataset: { testid: "canvas-tool-redo" },
    on: { click: () => { runRedoWithFeedback(); } },
  }) as HTMLButtonElement;
  redo.disabled = !hist.canRedo;
  // 방향 C(2026-11-30): 알약은 아래 한 줄 바의 도구 칸이다 — 「조수에게 맡기기」(작은 일)는 바의 입력이 대신하고,
  // 작은 일 창은 ⌘K 「조수: 작은 일 맡기기」(openCanvasSmallTask)로 연다.
  container.append(undo, redo);
  installDelayedTooltips(container);
  pillRenderMemo.set(container, { key, first: container.firstElementChild, undo, redo, historyKey: hist.key });
}

/**
 * 오른쪽 아래 배율 알약(방향 C, 2026-11-30) — [지도 | − 200% +]. 지도 단추는 떠 있는 미니맵을 띄우고 숨긴다.
 * 배율 글자를 누르면 예전과 같은 배율 목록이 위로 열린다(testid editor-zoom-* 계약은 목록이 지킨다).
 */
export function renderCanvasZoomPill(container: HTMLElement): void {
  installMinimapShownRefresh(container);
  const state = editorState.get();
  const shown = isFloatingMinimapShown();
  const key = `${state.zoom}|${shown ? 1 : 0}`;
  const memo = pillRenderMemo.get(container);
  if (memo && memo.key === key && memo.first !== null && container.firstElementChild === memo.first && memo.first.isConnected) return;
  const zoomMenuWasOpen = container.querySelector(".canvas-tool-pill-zoom.is-menu-open") !== null;
  clearChildren(container);
  container.classList.add("canvas-zoom-pill");
  container.setAttribute("role", "toolbar");
  container.setAttribute("aria-label", "보기");
  const current = state.zoom;
  const step = (delta: number): void => { editorState.set({ zoom: stepEditorZoom(delta, EDITOR_ZOOM_LEVELS, current) }); };
  const minimap = el("button", {
    class: "canvas-tool-pill-button canvas-zoom-pill-map" + (shown ? " is-active" : ""),
    children: [zoomPillIcon("map")],
    attrs: { type: "button", "aria-label": shown ? "미니맵 숨기기" : "미니맵 보기", "aria-pressed": String(shown), title: shown ? "미니맵 숨기기" : "미니맵 보기" },
    dataset: { testid: "canvas-zoom-minimap" },
    on: { click: () => window.dispatchEvent(new Event(FLOATING_MINIMAP_TOGGLE_EVENT)) },
  });
  const out = el("button", {
    class: "canvas-tool-pill-button canvas-zoom-pill-step",
    children: [zoomPillIcon("minus")],
    attrs: { type: "button", "aria-label": "축소", title: "축소 (−)" },
    dataset: { testid: "canvas-zoom-out" },
    on: { click: () => step(-1) },
  }) as HTMLButtonElement;
  const zoomIn = el("button", {
    class: "canvas-tool-pill-button canvas-zoom-pill-step",
    children: [zoomPillIcon("plus")],
    attrs: { type: "button", "aria-label": "확대", title: "확대 (+)" },
    dataset: { testid: "canvas-zoom-in" },
    on: { click: () => step(1) },
  }) as HTMLButtonElement;
  out.disabled = EDITOR_ZOOM_LEVELS.indexOf(current) <= 0;
  zoomIn.disabled = EDITOR_ZOOM_LEVELS.indexOf(current) >= EDITOR_ZOOM_LEVELS.length - 1;
  container.append(minimap, el("span", { class: "canvas-tool-pill-divider", attrs: { "aria-hidden": "true" } }), out, makeZoomControl(current, zoomMenuWasOpen), zoomIn);
  installDelayedTooltips(container);
  pillRenderMemo.set(container, { key, first: container.firstElementChild });
}

const ZOOM_PILL_ICONS = {
  map: "M6 2.8L2.5 4v9.2L6 12l4 1.2 3.5-1.2V2.8L10 4z M6 2.8V12 M10 4v9.2",
  minus: "M3.5 8h9",
  plus: "M8 3.5v9 M3.5 8h9",
} as const;

function zoomPillIcon(name: keyof typeof ZOOM_PILL_ICONS): SVGSVGElement {
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("viewBox", "0 0 16 16");
  svg.setAttribute("width", "16");
  svg.setAttribute("height", "16");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  svg.setAttribute("class", "canvas-tool-pill-icon");
  const path = document.createElementNS(SVG_NS, "path");
  path.setAttribute("d", ZOOM_PILL_ICONS[name]);
  svg.append(path);
  return svg;
}

let minimapListenerHost: HTMLElement | null = null;

function installMinimapShownRefresh(container: HTMLElement): void {
  if (minimapListenerHost === container) return;
  const first = minimapListenerHost === null;
  minimapListenerHost = container;
  if (!first || typeof window === "undefined" || typeof window.addEventListener !== "function") return;
  window.addEventListener(FLOATING_MINIMAP_SHOWN_EVENT, () => {
    if (minimapListenerHost?.isConnected) renderCanvasZoomPill(minimapListenerHost);
  });
}

/** 「200%」 글자 단추 — 누르면 배율 목록이 아래에 뜬다. −/+ 는 목록 맨 위 한 줄에 둔다. */
function makeZoomControl(current: EditorZoom, openInitially: boolean): HTMLElement {
  const group = el("div", {
    class: "canvas-tool-pill-zoom",
    attrs: { role: "group", "aria-label": "캔버스 확대" },
    dataset: { testid: "editor-zoom-group" },
  });
  const trigger = el("button", {
    class: "canvas-tool-pill-zoom-current",
    text: zoomPercentLabel(current),
    attrs: { type: "button", title: "배율 목록", "aria-haspopup": "menu", "aria-expanded": "false", "aria-label": `배율 ${zoomPercentLabel(current)}` },
    dataset: { testid: "editor-zoom-stepper" },
    on: { click: () => (group.classList.contains("is-menu-open") ? closeZoomMenu(group) : openZoomMenu(group)) },
  });
  const step = (delta: number): void => {
    closeZoomMenu(group);
    editorState.set({ zoom: stepEditorZoom(delta, EDITOR_ZOOM_LEVELS, current) });
  };
  const menu = el("div", {
    class: "canvas-tool-pill-zoom-menu",
    attrs: { role: "menu", "aria-label": "배율" },
    dataset: { testid: "editor-zoom-menu" },
    children: [
      el("div", {
        class: "canvas-tool-pill-zoom-steps",
        children: [
          el("button", { class: "canvas-tool-pill-zoom-item", text: "−", attrs: { type: "button", role: "menuitem", "aria-label": "축소", title: "축소" }, dataset: { testid: "editor-zoom-prev" }, on: { click: () => step(-1) } }),
          el("button", { class: "canvas-tool-pill-zoom-item", text: "+", attrs: { type: "button", role: "menuitem", "aria-label": "확대", title: "확대" }, dataset: { testid: "editor-zoom-next" }, on: { click: () => step(1) } }),
        ],
      }),
      ...EDITOR_ZOOM_LEVELS.map((zoom) => el("button", {
        class: "canvas-tool-pill-zoom-item" + (zoom === current ? " active" : ""),
        text: zoomPercentLabel(zoom),
        attrs: { type: "button", role: "menuitemradio", "aria-checked": String(zoom === current), "aria-label": `${zoomPercentLabel(zoom)} 배율` },
        dataset: { testid: `editor-zoom-${zoom}` },
        on: { click: () => { closeZoomMenu(group); editorState.set({ zoom }); } },
      })),
    ],
  });
  group.append(trigger, menu);
  if (openInitially) openZoomMenu(group);
  return group;
}

let detachZoomMenuDismiss: (() => void) | null = null;

/**
 * 배율 목록은 팝오버다 — Escape 와 바깥 누름으로 닫히고, 그 바깥 누름은 닫기에만 쓰인다(캔버스를 칠하지 않는다).
 * 옛 막대(editorZoomToolbar.ts openZoomMenu)와 같은 계약이다.
 */
function openZoomMenu(group: HTMLElement): void {
  detachZoomMenuDismiss?.();
  group.classList.add("is-menu-open");
  group.querySelector("[data-testid='editor-zoom-stepper']")?.setAttribute("aria-expanded", "true");
  const swallowClick = (event: MouseEvent): void => {
    event.preventDefault();
    event.stopPropagation();
  };
  const onPointerDown = (event: PointerEvent): void => {
    if (!group.isConnected) {
      detachZoomMenuDismiss?.();
      return;
    }
    if (event.target instanceof Node && group.contains(event.target)) return;
    event.preventDefault();
    event.stopPropagation();
    closeZoomMenu(group);
    window.addEventListener("click", swallowClick, { capture: true, once: true });
    window.addEventListener("pointerdown", () => window.removeEventListener("click", swallowClick, { capture: true }), { capture: true, once: true });
  };
  const onKeyDown = (event: KeyboardEvent): void => {
    if (event.key !== "Escape") return;
    event.preventDefault();
    event.stopPropagation();
    closeZoomMenu(group);
    group.querySelector<HTMLElement>("[data-testid='editor-zoom-stepper']")?.focus();
  };
  window.addEventListener("pointerdown", onPointerDown, { capture: true });
  window.addEventListener("keydown", onKeyDown, { capture: true });
  detachZoomMenuDismiss = () => {
    window.removeEventListener("pointerdown", onPointerDown, { capture: true });
    window.removeEventListener("keydown", onKeyDown, { capture: true });
    detachZoomMenuDismiss = null;
  };
}

function closeZoomMenu(group: HTMLElement): void {
  detachZoomMenuDismiss?.();
  group.classList.remove("is-menu-open");
  group.querySelector("[data-testid='editor-zoom-stepper']")?.setAttribute("aria-expanded", "false");
}

/**
 * 캔버스 왼쪽 아래의 옅은 상태 글자 「x 18 · y 12 · 바닥 레이어」. 좌표는 EditScene 이 포인터마다 쓰는
 * 숨은 진단 노드(cursor-position)를 따라간다. 좌표 조각은 번역하지 않고(translate=no) 레이어 이름 조각은
 * DOM 번역 계층이 번역한다 — 그래서 화면 글자를 다시 읽지 않고 마지막에 쓴 값만 기억한다.
 */
export function formatCanvasCoordinate(position: string): string {
  const match = /^(\d+),(\d+)$/.exec(position);
  return match ? `x ${match[1]} · y ${match[2]} · ` : "";
}

export function canvasStatusLayerText(layer: EditorState["layer"], upperEditUnit?: EditorState["upperEditUnit"]): string {
  // 「기물」은 레이어가 아니라 upper 층의 기물 단위 보기다 — 「기물 레이어」라 쓰지 않는다.
  if (layer === "upper" && upperEditUnit === "object") return `${uiLabel("layerObjects")} 단위 편집`;
  return `${layerUiLabel(layer)} 레이어`;
}

export function mountCanvasStatus(host: HTMLElement, positionNode: HTMLElement): () => void {
  const coordinate = el("span", { class: "canvas-status-coordinate", attrs: { translate: "no" }, dataset: { testid: "canvas-status-coordinate" } });
  const layer = el("span", { class: "canvas-status-layer", dataset: { testid: "canvas-status-layer" } });
  host.append(coordinate, layer);
  let lastCoordinate: string | null = null;
  let lastLayer: string | null = null;
  const paint = (): void => {
    const nextCoordinate = formatCanvasCoordinate(positionNode.textContent ?? "");
    const nextLayer = canvasStatusLayerText(editorState.get().layer, editorState.get().upperEditUnit);
    if (nextCoordinate !== lastCoordinate) { coordinate.textContent = nextCoordinate; lastCoordinate = nextCoordinate; }
    if (nextLayer !== lastLayer) { layer.textContent = nextLayer; lastLayer = nextLayer; }
  };
  paint();
  const observer = typeof MutationObserver === "function" ? new MutationObserver(paint) : null;
  observer?.observe(positionNode, { characterData: true, childList: true, subtree: true });
  const unsubscribe = editorState.subscribe(paint);
  return () => {
    observer?.disconnect();
    unsubscribe();
  };
}

export function resetCanvasToolPillForTests(): void {
  detachZoomMenuDismiss?.();
  historyListenerHost = null;
  minimapListenerHost = null;
}
