// editor/panels/canvasCommandBar.ts
// 아래 한 줄 바(방향 C, 2026-11-30, 시안 mock-C.png) — [도구 | 되돌리기 다시 하기 | ✦ 입력 · 보내기].
//
// 조수의 입구는 이 바 하나다. 예전에는 톱바 「조수」 · 캔버스 알약 「조수에게 맡기기」 · 우하단 「✦ 조수」 알약 ·
// 영역 드래그의 떠 있는 지시 막대가 같은 일을 넷으로 나눠 했다. 지금은:
//  - 입력에 적고 Enter(또는 보내기) → 지금 대화(조수 도크)로 보낸다(sendAiBootIntent, 도크가 아직 없으면 예약 후 연다).
//  - ✦ 단추 → 대화(조수 도크)를 연다.
//  - 영역을 끌면 그 선택 막대(selection-action-chips)가 이 바의 입력 자리로 들어와 「선택한 W×H」 칩과 함께 초점을 받는다
//    (EditScene.layoutDomOverlays 가 commandBarSelectionSlot() 으로 붙인다 — 위치 계산을 하지 않는다).
//  - 진행 중인 일은 바 바로 위 한 줄(canvasLiveLine.ts)이 말한다.
// 도구 칸은 예전 캔버스 알약 노드(.canvas-toolbar · editor-zoom-controls)를 그대로 옮겨 담는다 — 도구 testid 계약이 그대로다.
import { openAiAssistantPanel } from "@/editor/aiAssistantBridge";
import { sendAiBootIntent, setPendingAiBootIntent } from "@/editor/aiBootIntent";
import { editorState } from "@/editor/editorState";
import { store } from "@/project/store";
import { el } from "@/util/dom";
import { toast } from "@/util/toast";

const SVG_NS = "http://www.w3.org/2000/svg";

let selectionSlot: HTMLElement | null = null;

/** 영역 선택 막대가 들어갈 자리. 바가 없으면(AI 스튜디오·테스트 DOM) null — 그때 막대는 예전처럼 영역 옆에 뜬다. */
export function commandBarSelectionSlot(): HTMLElement | null {
  return selectionSlot?.isConnected ? selectionSlot : null;
}

function sparkIcon(): SVGSVGElement {
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("width", "18");
  svg.setAttribute("height", "18");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  svg.setAttribute("class", "canvas-command-spark-icon");
  const path = document.createElementNS(SVG_NS, "path");
  path.setAttribute("d", "M12 3.2l1.9 5.4c.2.6.7 1.1 1.3 1.3l5.4 1.9-5.4 1.9c-.6.2-1.1.7-1.3 1.3L12 20.4l-1.9-5.4c-.2-.6-.7-1.1-1.3-1.3L3.4 11.8l5.4-1.9c.6-.2 1.1-.7 1.3-1.3z");
  svg.append(path);
  return svg;
}

function sendIcon(): SVGSVGElement {
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("width", "16");
  svg.setAttribute("height", "16");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  svg.setAttribute("class", "canvas-command-send-icon");
  const path = document.createElementNS(SVG_NS, "path");
  path.setAttribute("d", "M12 18.5v-13M6.5 11L12 5.5 17.5 11");
  svg.append(path);
  return svg;
}

function currentMapLabel(): string {
  const id = editorState.get().currentMapId;
  const map = id ? store.getCurrent().maps[id] : undefined;
  return map?.name?.trim() || "이 맵";
}

/** 입력에 적은 한 줄을 지금 대화로 보낸다. 도크가 아직 안 붙었으면 예약하고 연다(붙는 즉시 보낸다). */
export function sendCommandBarText(text: string): boolean {
  const trimmed = text.trim();
  if (!trimmed) return false;
  if (sendAiBootIntent(trimmed)) return true;
  setPendingAiBootIntent(trimmed, { autoSend: true });
  openAiAssistantPanel();
  return true;
}

export interface CanvasCommandBar {
  readonly root: HTMLElement;
  readonly dispose: () => void;
}

/**
 * 바를 캔버스 영역 아래 가운데에 단다. tools 가 넘어오면(테스트·헤더 없는 환경) 왼쪽에 함께 두고,
 * null 이면 도구 트레이가 상단 헤더로 올라간 슬림 입력 바(is-slim)로 그린다.
 * 진행 줄 자리(live)는 바 바로 위에 함께 단다.
 */
export function mountCanvasCommandBar(canvasArea: HTMLElement, tools: HTMLElement | null, live: HTMLElement): CanvasCommandBar {
  const input = el("textarea", {
    class: "canvas-command-input",
    attrs: { rows: "1", spellcheck: "false", "aria-label": "리드에게 시킬 일", placeholder: `리드에게 시키기 (현재: ${currentMapLabel()})…` },
    dataset: { testid: "canvas-command-input" },
  }) as HTMLTextAreaElement;
  const send = el("button", {
    class: "canvas-command-send",
    children: [sendIcon()],
    attrs: { type: "button", "aria-label": "보내기", title: "보내기 (Enter)" },
    dataset: { testid: "canvas-command-send" },
  }) as HTMLButtonElement;
  const spark = el("button", {
    class: "canvas-command-spark",
    children: [sparkIcon()],
    attrs: { type: "button", "aria-label": "조수 대화 열기", title: "조수 대화 열기" },
    dataset: { testid: "canvas-command-open-assistant" },
    on: { click: () => { if (!openAiAssistantPanel()) toast("조수 패널을 아직 불러오는 중입니다", "info"); } },
  });
  const slot = el("div", { class: "canvas-command-selection-slot", dataset: { testid: "canvas-command-selection-slot" } });
  const composer = el("div", {
    class: "canvas-command-composer",
    dataset: { testid: "canvas-command-composer" },
    children: [spark, input, send],
  });
  const root = el("div", {
    class: tools ? "canvas-command-bar" : "canvas-command-bar is-slim",
    attrs: { role: "group", "aria-label": tools ? "도구와 조수" : "조수 입력" },
    dataset: { testid: "canvas-command-bar" },
    children: tools ? [tools, el("span", { class: "canvas-command-divider", attrs: { "aria-hidden": "true" } }), composer, slot] : [composer, slot],
  });
  live.classList.add("canvas-live-line-host");

  const syncSend = (): void => {
    const empty = input.value.trim().length === 0;
    send.disabled = empty;
    send.classList.toggle("is-empty", empty);
  };
  const autosize = (): void => {
    input.style.height = "auto";
    input.style.height = `${Math.min(96, Math.max(22, input.scrollHeight))}px`;
  };
  const submit = (): void => {
    if (!sendCommandBarText(input.value)) {
      input.focus({ preventScroll: true });
      return;
    }
    input.value = "";
    autosize();
    syncSend();
  };
  send.addEventListener("click", submit);
  input.addEventListener("input", () => { autosize(); syncSend(); });
  input.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      submit();
    }
    // 캔버스 단축키(B·V·숫자)가 입력 글자를 가로채지 않게 한다.
    event.stopPropagation();
  });
  const syncPlaceholder = (): void => {
    const next = `리드에게 시키기 (현재: ${currentMapLabel()})…`;
    if (input.placeholder !== next) input.placeholder = next;
  };
  // 영역 막대가 들어오고 나가면 바 모양(초점 고리 · 기본 입력 숨김)이 바뀐다.
  const syncSelection = (): void => {
    const docked = slot.firstElementChild !== null;
    root.classList.toggle("has-selection", docked);
    composer.hidden = docked;
  };
  const observer = typeof MutationObserver === "function" ? new MutationObserver(syncSelection) : null;
  observer?.observe(slot, { childList: true });
  const offState = editorState.subscribe(syncPlaceholder);
  const offStore = store.subscribe(syncPlaceholder);
  syncSend();
  syncSelection();
  canvasArea.append(live, root);
  selectionSlot = slot;
  return {
    root,
    dispose: () => {
      observer?.disconnect();
      offState();
      offStore();
      if (selectionSlot === slot) selectionSlot = null;
      root.remove();
      live.remove();
    },
  };
}
