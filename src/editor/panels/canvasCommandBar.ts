// editor/panels/canvasCommandBar.ts
// 평상시에는 우하단 조수 패널이 유일한 상시 입력창이며, 슬림 하단 바(.is-slim)는 숨어 있어 중복 입력창이 뜨지 않는다.
// 아래 두 순간에만 하단 중앙에 나타난다:
//  1) 영역을 드래그했을 때(.has-selection) — selection-action-chips 가 꽂혀 프롬프트 입력이 먼저 뜨고,
//     바 위 미니 글리프 독(빈 입력일 때만 표시)에서 맵 디렉팅·NPC 추가·몹 조우·구역 태그를 1클릭으로 연다.
//  2) 빠른 지시(Ctrl/Cmd+Shift+K 또는 ⌘K 「조수: 빠른 지시 바 열기」)를 열었을 때(.is-quick-open) —
//     한 줄 입력 스포트라이트로 떴다가 Enter(전송)·Esc·바깥 클릭 시 다시 사라진다.
// 진행 중인 일은 바 바로 위 한 줄(canvasLiveLine.ts)이 말한다.
// 도구 칸이 함께 넘어온 경우(테스트·비-슬림 DOM)에는 기존 도구+입력 줄 계약을 그대로 유지한다.
import { openAiAssistantPanel } from "@/editor/aiAssistantBridge";
import { sendAiBootIntent, setPendingAiBootIntent } from "@/editor/aiBootIntent";
import { editorState } from "@/editor/editorState";
import { hasOpenModalLayer } from "@/editor/ui/modalStack";
import { isImeCompositionEvent } from "@/player/keyBindings";
import { store } from "@/project/store";
import { el } from "@/util/dom";
import { toast } from "@/util/toast";

const SVG_NS = "http://www.w3.org/2000/svg";

export const OPEN_CANVAS_QUICK_PROMPT_EVENT = "oprn:open-canvas-quick-prompt";

let selectionSlot: HTMLElement | null = null;
let syncSelectionSlot: (() => void) | null = null;

/** 영역 선택 막대가 들어갈 자리. 바가 없으면(AI 스튜디오·테스트 DOM) null — 그때 막대는 예전처럼 영역 옆에 뜬다. */
export function commandBarSelectionSlot(): HTMLElement | null {
  return selectionSlot?.isConnected ? selectionSlot : null;
}

/**
 * 슬롯 도킹/해제 직후 `.has-selection` 을 동기 반영한다.
 * MutationObserver 마이크로태스크만 기다리면 `.is-slim` 이 `display:none` 인 채로
 * 직후 `focusSelectionActionPrompt` 의 `.focus()` 가 브라우저에서 무시된다.
 */
export function syncCommandBarSelection(): void {
  syncSelectionSlot?.();
}

/** 하단 퀵 지시 스포트라이트를 연다(영역 선택 중이면 그 영역의 직접 지시 입력을 펼친다). */
export function openCanvasQuickPrompt(): void {
  if (typeof window === "undefined") return;
  window.dispatchEvent(new CustomEvent(OPEN_CANVAS_QUICK_PROMPT_EVENT));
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
  const isSlim = !tools;
  const syncLiveHostClasses = (): void => {
    const hasSelection = root.classList.contains("has-selection");
    const isQuickOpen = root.classList.contains("is-quick-open");
    live.classList.toggle("is-command-bar-slim-idle", isSlim && !hasSelection && !isQuickOpen);
    live.classList.toggle("is-command-bar-slim-selection", isSlim && hasSelection);
  };
  const setQuickOpen = (open: boolean): void => {
    if (!isSlim) return;
    root.classList.toggle("is-quick-open", open);
    syncLiveHostClasses();
    if (open) {
      input.focus({ preventScroll: true });
    } else if (document.activeElement === input) {
      input.blur();
    }
  };
  const submit = (): void => {
    if (!sendCommandBarText(input.value)) {
      input.focus({ preventScroll: true });
      return;
    }
    input.value = "";
    autosize();
    syncSend();
    setQuickOpen(false);
  };
  spark.addEventListener("click", () => {
    if (openAiAssistantPanel()) {
      setQuickOpen(false);
    } else {
      toast("조수 패널을 아직 불러오는 중입니다", "info");
    }
  });
  send.addEventListener("click", submit);
  input.addEventListener("input", () => { autosize(); syncSend(); });
  const isKKey = (event: KeyboardEvent): boolean => event.code === "KeyK" || event.key.toLowerCase() === "k";
  input.addEventListener("keydown", (event) => {
    const mod = event.ctrlKey || event.metaKey;
    if (mod && !event.altKey && isKKey(event)) {
      if (event.shiftKey && isSlim) {
        event.preventDefault();
        event.stopPropagation();
        setQuickOpen(false);
        return;
      }
      // Ctrl/Cmd+K 커맨드 팔레트는 입력 중에도 그대로 열리게 버블을 허용한다.
      return;
    }
    if (!isImeCompositionEvent(event)) {
      if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        submit();
      } else if (event.key === "Escape" && isSlim && root.classList.contains("is-quick-open")) {
        event.preventDefault();
        setQuickOpen(false);
      }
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
    if (docked && root.classList.contains("is-quick-open")) {
      root.classList.remove("is-quick-open");
    }
    syncLiveHostClasses();
  };
  const onOpenQuickPrompt = (): void => {
    const dockedChips = slot.firstElementChild as HTMLElement | null;
    if (dockedChips) {
      dockedChips.dispatchEvent(new CustomEvent("oprn:open-selection-direct-prompt"));
      return;
    }
    if (isSlim) {
      setQuickOpen(true);
    } else {
      input.focus({ preventScroll: true });
    }
  };
  const onQuickHotkey = (event: KeyboardEvent): void => {
    if (!isSlim) return;
    if (event.key === "Escape" && !isImeCompositionEvent(event) && root.classList.contains("is-quick-open")) {
      if (hasOpenModalLayer()) return;
      event.preventDefault();
      setQuickOpen(false);
      return;
    }
    if ((event.ctrlKey || event.metaKey) && event.shiftKey && !event.altKey && isKKey(event)) {
      if (hasOpenModalLayer()) return;
      event.preventDefault();
      if (root.classList.contains("is-quick-open") && !root.classList.contains("has-selection")) {
        setQuickOpen(false);
      } else {
        onOpenQuickPrompt();
      }
    }
  };
  const onOutsidePointerDown = (event: Event): void => {
    if (!isSlim || !root.classList.contains("is-quick-open")) return;
    const target = event.target as Node | null;
    if (target && root.contains(target)) return;
    setQuickOpen(false);
  };
  const observer = typeof MutationObserver === "function" ? new MutationObserver(syncSelection) : null;
  observer?.observe(slot, { childList: true });
  const offState = editorState.subscribe(syncPlaceholder);
  const offStore = store.subscribe(syncPlaceholder);
  if (typeof window !== "undefined") {
    window.addEventListener(OPEN_CANVAS_QUICK_PROMPT_EVENT, onOpenQuickPrompt);
  }
  if (typeof document !== "undefined") {
    document.addEventListener("keydown", onQuickHotkey);
    document.addEventListener("pointerdown", onOutsidePointerDown, true);
  }
  syncSend();
  syncSelection();
  canvasArea.append(live, root);
  if (typeof document !== "undefined" && document.body) {
    document.body.classList.add("has-canvas-command-bar");
  }
  selectionSlot = slot;
  syncSelectionSlot = syncSelection;
  return {
    root,
    dispose: () => {
      observer?.disconnect();
      offState();
      offStore();
      if (typeof window !== "undefined") {
        window.removeEventListener(OPEN_CANVAS_QUICK_PROMPT_EVENT, onOpenQuickPrompt);
      }
      if (typeof document !== "undefined") {
        document.removeEventListener("keydown", onQuickHotkey);
        document.removeEventListener("pointerdown", onOutsidePointerDown, true);
      }
      if (selectionSlot === slot) {
        selectionSlot = null;
        syncSelectionSlot = null;
      }
      root.remove();
      live.remove();
      if (typeof document !== "undefined" && document.body && !document.querySelector(".canvas-command-bar")) {
        document.body.classList.remove("has-canvas-command-bar");
      }
    },
  };
}
