import { requestAiRegionHandoff } from "@/editor/aiRegionHandoff";
import { editorState } from "@/editor/editorState";
import { runUndoWithFeedback } from "@/editor/hotkeys";
import { redensifyWfcFill, rerollWfcFill, runWfcFill, wfcLastFill } from "@/editor/wfc/applyWfcFill";
import { interpretRegionPrompt } from "@/editor/wfc/interpret";
import { WFC_THEMES } from "@/editor/wfc/model";
import type { WfcDensity } from "@/editor/wfc/props";
import type { WfcThemeId } from "@/editor/wfc/types";
import { el } from "@/util/dom";

type WorldPoint = { x: number; y: number };

const DENSITIES: readonly { readonly id: WfcDensity; readonly label: string }[] = [
  { id: "dense", label: "빽빽" },
  { id: "normal", label: "보통" },
  { id: "sparse", label: "듬성" },
];
/** Forest thickness picked in the prompt. The 숲 button and typed region words without a density word use it. */
let forestDensity: WfcDensity = "dense";

/** Drag-end prompt. Known region words fill immediately; anything else goes to the assistant. */
export function mountWfcRegionPrompt(host: HTMLElement): () => void {
  const input = el("input", {
    class: "wfc-region-prompt-input",
    attrs: { type: "text", autocomplete: "off", placeholder: "예: 숲, 마을, 밭 또는 AI 지시 입력 (Enter)", "aria-label": "영역" },
    dataset: { testid: "wfc-prompt-input" },
  }) as HTMLInputElement;
  const row = el("div", { class: "wfc-region-prompt-row" });
  const themeButtons = new Map<WfcThemeId, HTMLButtonElement>();
  for (const theme of WFC_THEMES) {
    const button = el("button", {
      class: "canvas-tool-pill-button",
      text: theme.label,
      attrs: { type: "button" },
      dataset: { testid: `wfc-theme-${theme.id}` },
    }) as HTMLButtonElement;
    button.addEventListener("click", () => { void runWfcFill(theme.id, undefined, theme.id === "forest" ? { density: forestDensity } : {}); });
    themeButtons.set(theme.id, button);
    row.append(button);
  }
  const densityRow = el("div", { class: "wfc-region-prompt-row", dataset: { testid: "wfc-density" } });
  const densityButtons = new Map<WfcDensity, HTMLButtonElement>();
  for (const option of DENSITIES) {
    const button = el("button", {
      class: "canvas-tool-pill-button",
      text: option.label,
      attrs: { type: "button" },
      dataset: { testid: `wfc-density-${option.id}` },
    }) as HTMLButtonElement;
    button.addEventListener("click", () => {
      forestDensity = option.id;
      sync();
      void redensifyWfcFill(option.id);
    });
    densityButtons.set(option.id, button);
    densityRow.append(button);
  }
  const reroll = el("button", {
    class: "canvas-tool-pill-button",
    text: "다시",
    attrs: { type: "button" },
    dataset: { testid: "wfc-reroll" },
  }) as HTMLButtonElement;
  reroll.addEventListener("click", () => { void rerollWfcFill(); });
  const undo = el("button", {
    class: "canvas-tool-pill-button",
    text: "되돌리기",
    attrs: { type: "button" },
    dataset: { testid: "wfc-undo" },
  }) as HTMLButtonElement;
  undo.addEventListener("click", () => { runUndoWithFeedback(); });
  row.append(reroll, undo);
  const form = el("form", {
    class: "wfc-region-prompt",
    dataset: { testid: "wfc-region-prompt" },
    children: [input, row, densityRow],
  }) as HTMLFormElement;
  form.hidden = true;
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    submit(input.value);
  });
  form.addEventListener("keydown", (event) => {
    event.stopPropagation();
    if (event.key === "Escape") {
      event.preventDefault();
      editorState.set({ selection: null });
    }
  });
  form.addEventListener("pointerdown", (event) => { event.stopPropagation(); });
  host.append(form);

  let focusedKey = "";
  const sync = (): void => {
    const state = editorState.get();
    const selection = state.selection;
    const show = state.tool === "wfc" && selection !== null && selection.width > 0 && selection.height > 0;
    form.hidden = !show;
    const busy = state.wfcBusy;
    for (const button of themeButtons.values()) button.disabled = busy;
    const last = wfcLastFill();
    const same = Boolean(show && last && selection && selection.mapId === last.mapId && selection.x === last.x && selection.y === last.y && selection.width === last.width && selection.height === last.height);
    reroll.disabled = busy || !same;
    for (const [theme, button] of themeButtons) button.setAttribute("aria-pressed", String(same && last?.theme === theme));
    for (const [id, button] of densityButtons) {
      button.disabled = busy;
      button.classList.toggle("is-active", id === forestDensity);
      button.setAttribute("aria-pressed", String(id === forestDensity));
    }
    if (!show || !selection) {
      focusedKey = "";
      return;
    }
    place(form, selection);
    const key = `${selection.mapId}:${selection.x}:${selection.y}:${selection.width}:${selection.height}`;
    if (key !== focusedKey) {
      focusedKey = key;
      input.value = "";
      input.focus();
    }
  };
  const unsubscribe = editorState.subscribe(sync);
  const onMove = (): void => { if (!form.hidden) sync(); };
  window.addEventListener("resize", onMove);
  sync();
  return () => {
    unsubscribe();
    window.removeEventListener("resize", onMove);
    form.remove();
  };
}

function submit(text: string): void {
  const selection = editorState.get().selection;
  if (!selection) return;
  const plan = interpretRegionPrompt(text);
  if (plan) {
    const density = plan.theme === "forest" && !plan.densityNamed ? forestDensity : plan.density;
    void runWfcFill(plan.theme, undefined, { pond: plan.pond, density });
    return;
  }
  requestAiRegionHandoff({
    mapId: selection.mapId,
    region: { x: selection.x, y: selection.y, width: selection.width, height: selection.height },
    instruction: text.trim(),
    autoRun: true,
  });
}

function place(form: HTMLElement, selection: { x: number; y: number; width: number; height: number }): void {
  const hook = (window as Window & { __oprnEditWorldToClient?: (worldX: number, worldY: number) => WorldPoint }).__oprnEditWorldToClient;
  const tile = 16;
  const origin = hook?.(selection.x * tile, (selection.y + selection.height) * tile) ?? { x: 24, y: 72 };
  const width = form.offsetWidth || 280;
  const height = form.offsetHeight || 76;
  const left = Math.max(8, Math.min(origin.x, window.innerWidth - width - 8));
  const top = Math.max(8, Math.min(origin.y + 8, window.innerHeight - height - 8));
  form.style.left = `${left}px`;
  form.style.top = `${top}px`;
}
