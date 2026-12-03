/** @vitest-environment happy-dom */
// 방향 C 아래 한 줄 바(canvasCommandBar) · 진행 줄(canvasLiveLine) · 꽂힌 선택 막대의 「선택한 W×H」 조각.
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const boot = vi.hoisted(() => ({
  sendAiBootIntent: vi.fn((_text: string) => true),
  setPendingAiBootIntent: vi.fn(),
  openAiAssistantPanel: vi.fn(),
}));

vi.mock("@/editor/aiBootIntent", () => ({
  sendAiBootIntent: boot.sendAiBootIntent,
  setPendingAiBootIntent: boot.setPendingAiBootIntent,
}));
vi.mock("@/editor/aiAssistantBridge", () => ({ openAiAssistantPanel: boot.openAiAssistantPanel }));

import { commandBarSelectionSlot, mountCanvasCommandBar, openCanvasQuickPrompt, sendCommandBarText, syncCommandBarSelection } from "@/editor/panels/canvasCommandBar";
import { buildPaletteEntries } from "@/editor/panels/commandPalette";
import { liveLineText, mountCanvasLiveLine } from "@/editor/panels/canvasLiveLine";
import { dispatchRegionTaskStatus } from "@/editor/regionTask/regionTaskStatus";
import { focusSelectionActionPrompt, renderSelectionActionChips } from "@/editor/selectionActionChips";
import { createBlankProject } from "@/project/defaults";
import { store } from "@/project/store";
import { editorState } from "@/editor/editorState";
import type { Presence } from "@/editor/panels/aiPresence";

function q<T extends Element = HTMLElement>(root: ParentNode, id: string): T | null {
  return root.querySelector<T>(`[data-testid="${id}"]`);
}

describe("아래 한 줄 바", () => {
  let canvasArea: HTMLElement;
  let dispose: (() => void) | null = null;

  beforeEach(() => {
    boot.sendAiBootIntent.mockClear();
    boot.sendAiBootIntent.mockImplementation(() => true);
    boot.setPendingAiBootIntent.mockClear();
    boot.openAiAssistantPanel.mockClear();
    const project = createBlankProject();
    store.replaceProject(project);
    canvasArea = document.createElement("div");
    document.body.replaceChildren(canvasArea);
  });

  afterEach(() => {
    dispose?.();
    dispose = null;
  });

  function mount(): HTMLElement {
    const tools = document.createElement("div");
    tools.className = "canvas-toolbar";
    tools.dataset.testid = "editor-zoom-controls";
    const live = document.createElement("div");
    const bar = mountCanvasCommandBar(canvasArea, tools, live);
    dispose = bar.dispose;
    return bar.root;
  }

  it("도구 칸 · 나눔선 · ✦ 입력 · 선택 자리 순서로 캔버스에 단다", () => {
    // Break: 도구 알약이 다시 위 가운데에 따로 뜨고 입력이 조수 도크에만 있다.
    const root = mount();
    expect(root.parentElement).toBe(canvasArea);
    expect([...root.children].map((child) => (child as HTMLElement).dataset.testid ?? child.className)).toEqual([
      "editor-zoom-controls",
      "canvas-command-divider",
      "canvas-command-composer",
      "canvas-command-selection-slot",
    ]);
    expect(q(root, "canvas-command-open-assistant")).not.toBeNull();
    expect(commandBarSelectionSlot()).toBe(q(root, "canvas-command-selection-slot"));
  });

  it("Enter 는 적은 한 줄을 지금 대화로 보내고 칸을 비운다 — 빈 칸은 보내지 않는다", () => {
    // Break: 아래 바에 적은 지시가 아무 데도 가지 않는다.
    const root = mount();
    const input = q<HTMLTextAreaElement>(root, "canvas-command-input")!;
    const send = q<HTMLButtonElement>(root, "canvas-command-send")!;
    expect(send.disabled).toBe(true);
    input.value = "연못 만들어줘";
    input.dispatchEvent(new Event("input"));
    expect(send.disabled).toBe(false);
    input.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true }));
    expect(boot.sendAiBootIntent).toHaveBeenCalledWith("연못 만들어줘");
    expect(input.value).toBe("");
    expect(sendCommandBarText("   ")).toBe(false);
  });

  it("대화 도크가 아직 없으면 예약하고 연다", () => {
    boot.sendAiBootIntent.mockImplementation(() => false);
    expect(sendCommandBarText("길 넓혀줘")).toBe(true);
    expect(boot.setPendingAiBootIntent).toHaveBeenCalledWith("길 넓혀줘", { autoSend: true });
    expect(boot.openAiAssistantPanel).toHaveBeenCalledTimes(1);
  });

  it("✦ 단추는 조수 대화를 연다", () => {
    const root = mount();
    q(root, "canvas-command-open-assistant")!.click();
    expect(boot.openAiAssistantPanel).toHaveBeenCalledTimes(1);
  });

  it("선택 막대가 자리에 꽂히면 바가 초점 고리를 두르고 기본 입력을 접는다", async () => {
    // Break: 영역을 끌어도 바가 그대로라 입력이 두 개 보인다.
    const root = mount();
    const slot = commandBarSelectionSlot()!;
    const docked = document.createElement("div");
    slot.append(docked);
    await new Promise((resolve) => setTimeout(resolve, 0));
    expect(root.classList.contains("has-selection")).toBe(true);
    expect(q(root, "canvas-command-composer")!.hidden).toBe(true);
    docked.remove();
    await new Promise((resolve) => setTimeout(resolve, 0));
    expect(root.classList.contains("has-selection")).toBe(false);
    expect(q(root, "canvas-command-composer")!.hidden).toBe(false);
  });

  it("치우면 자리도 비운다", () => {
    mount();
    dispose?.();
    dispose = null;
    expect(commandBarSelectionSlot()).toBeNull();
  });

  it("안 D 슬림 바: 평소 숨김 상태(is-quick-open 없음) → openCanvasQuickPrompt 로 열고 Enter·Esc 로 닫는다", () => {
    const live = document.createElement("div");
    const bar = mountCanvasCommandBar(canvasArea, null, live);
    dispose = bar.dispose;
    const root = bar.root;
    const input = q<HTMLTextAreaElement>(root, "canvas-command-input")!;

    expect(root.classList.contains("is-slim")).toBe(true);
    expect(root.classList.contains("is-quick-open")).toBe(false);

    openCanvasQuickPrompt();
    expect(root.classList.contains("is-quick-open")).toBe(true);
    expect(document.activeElement).toBe(input);

    // 입력 중 IME 조합 Enter·Esc 는 스포트라이트를 닫거나 전송하지 않는다.
    input.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", isComposing: true, bubbles: true }));
    expect(root.classList.contains("is-quick-open")).toBe(true);

    // 입력에 초점이 있어도 Ctrl+Shift+K 재입력으로 토글 닫기가 동작한다(비라틴 자판 code=KeyK 포함).
    input.dispatchEvent(new KeyboardEvent("keydown", { key: "ㅏ", code: "KeyK", ctrlKey: true, shiftKey: true, bubbles: true }));
    expect(root.classList.contains("is-quick-open")).toBe(false);

    document.dispatchEvent(new KeyboardEvent("keydown", { key: "ㅏ", code: "KeyK", ctrlKey: true, shiftKey: true, bubbles: true }));
    expect(root.classList.contains("is-quick-open")).toBe(true);

    input.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    expect(root.classList.contains("is-quick-open")).toBe(false);

    openCanvasQuickPrompt();
    input.value = "여기에 우물 놓아줘";
    input.dispatchEvent(new Event("input"));
    input.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true }));
    expect(boot.sendAiBootIntent).toHaveBeenCalledWith("여기에 우물 놓아줘");
    expect(root.classList.contains("is-quick-open")).toBe(false);
  });

  it("슬림 바 도킹 직후 syncCommandBarSelection 이 동기 반영되어 MutationObserver 대기 없이 입력창에 바로 초점이 간다", () => {
    // Break: MutationObserver 마이크로태스크를 기다리면 .is-slim 이 display:none 인 채로 .focus() 가 무시된다.
    const project = createBlankProject();
    store.replaceProject(project);
    const live = document.createElement("div");
    const bar = mountCanvasCommandBar(canvasArea, null, live);
    dispose = bar.dispose;
    const root = bar.root;
    const slot = commandBarSelectionSlot()!;

    expect(root.classList.contains("is-slim")).toBe(true);
    expect(root.classList.contains("has-selection")).toBe(false);

    const chips = renderSelectionActionChips({ mapId: project.startMapId, x: 1, y: 1, width: 3, height: 2 }, vi.fn());
    chips.classList.add("is-docked");
    slot.append(chips);
    syncCommandBarSelection();

    expect(root.classList.contains("has-selection")).toBe(true);
    expect(q(root, "canvas-command-composer")!.hidden).toBe(true);
    focusSelectionActionPrompt(chips);
    const prompt = q<HTMLTextAreaElement>(chips, "selection-chip-prompt")!;
    expect(document.activeElement).toBe(prompt);

    chips.remove();
    syncCommandBarSelection();
    expect(root.classList.contains("has-selection")).toBe(false);
    expect(q(root, "canvas-command-composer")!.hidden).toBe(false);
  });
});

describe("도킹 선택 막대: 프롬프트 우선 입력 + 위 미니 글리프 독(타이핑 시 자동 숨김)", () => {
  it("드래그 도킹 직후 프롬프트가 먼저 열리고 포커스되며, 글자 없는 글리프 독은 타이핑·오버레이 시 숨겨진다", () => {
    // Break: 드래그 직후 입력창 대신 퀵 버튼 줄이 먼저 뜨거나, 타이핑 중 글리프 독이 방해한다.
    const project = createBlankProject();
    store.replaceProject(project);
    const bar = renderSelectionActionChips({ mapId: project.startMapId, x: 2, y: 2, width: 4, height: 3 }, vi.fn());
    bar.classList.add("is-docked");
    document.body.append(bar);

    const chip = q<HTMLElement>(bar, "selection-chip-size")!;
    expect(chip.textContent).toContain("4×3");
    const composer = q<HTMLElement>(bar, "selection-chip-composer")!;
    const prompt = q<HTMLTextAreaElement>(bar, "selection-chip-prompt")!;
    expect(composer.hidden).toBe(false);
    expect(q(bar, "selection-chip-direct-prompt")).toBeNull();
    expect(q(bar, "selection-chip-back-quick")).toBeNull();

    focusSelectionActionPrompt(bar);
    expect(document.activeElement).toBe(prompt);

    // 바 위 글리프 독에는 글자 없는 퀵 심볼 3종 + 구역 태그 핀이 들어 있다.
    const dock = q<HTMLElement>(bar, "selection-context-row")!;
    expect(dock.classList.contains("selection-action-glyph-dock")).toBe(true);
    const npcBtn = dock.querySelector<HTMLButtonElement>("[data-testid='selection-chip-quick-npc']")!;
    const directBtn = dock.querySelector<HTMLButtonElement>("[data-testid='selection-chip-quick-direct']")!;
    const encBtn = dock.querySelector<HTMLButtonElement>("[data-testid='selection-chip-quick-encounter']")!;
    const zoneBtn = dock.querySelector<HTMLButtonElement>("[data-testid='selection-chip-zone-tag']")!;
    expect(npcBtn.textContent?.trim()).toBe("");
    expect(directBtn.textContent?.trim()).toBe("");
    expect(encBtn.textContent?.trim()).toBe("");
    expect(zoneBtn.textContent?.trim()).toBe("");
    expect(npcBtn.getAttribute("aria-label")).toBe("NPC 추가");

    // 한 글자라도 입력하면 is-typing 이 붙어 글리프 독이 자동 숨김 + inert 되고, 비우면 다시 보인다.
    expect(bar.classList.contains("is-typing")).toBe(false);
    expect(dock.inert).toBe(false);
    prompt.value = "우물 놓아줘";
    prompt.dispatchEvent(new Event("input"));
    expect(bar.classList.contains("is-typing")).toBe(true);
    expect(dock.inert).toBe(true);
    expect(dock.getAttribute("aria-hidden")).toBe("true");
    prompt.value = "";
    prompt.dispatchEvent(new Event("input"));
    expect(bar.classList.contains("is-typing")).toBe(false);
    expect(dock.inert).toBe(false);
    expect(dock.getAttribute("aria-hidden")).toBeNull();

    // 글리프 독에서 퀵 액션을 1클릭하면 서랍이 열리고 has-overlay + inert 로 글리프 독이 숨는다.
    npcBtn.click();
    expect(q<HTMLElement>(bar, "selection-drawer")!.hidden).toBe(false);
    expect(bar.classList.contains("has-overlay")).toBe(true);
    expect(dock.inert).toBe(true);
    expect(document.activeElement).toBe(prompt);

    // 구역 태그를 열어도 도킹 입력 줄은 접히지 않고 구역 태그 서랍만 열린다.
    zoneBtn.click();
    expect(composer.hidden).toBe(false);
    expect(q<HTMLElement>(bar, "selection-drawer")!.hidden).toBe(false);

    // 직접 지시 이벤트(Ctrl+Shift+K)를 부르면 서랍을 접고 순수 입력으로 돌아온다.
    npcBtn.click();
    bar.dispatchEvent(new CustomEvent("oprn:open-selection-direct-prompt"));
    expect(q<HTMLElement>(bar, "selection-drawer")!.hidden).toBe(true);
    expect(bar.classList.contains("has-overlay")).toBe(false);
    expect(dock.inert).toBe(false);
    expect(document.activeElement).toBe(prompt);

    // 오른쪽 「···」 팝오버를 열면 has-overlay + inert 가 붙고, Esc 로 닫힌다.
    const moreBtn = q<HTMLButtonElement>(bar, "selection-chip-more")!;
    const morePop = q<HTMLElement>(bar, "selection-more-popover")!;
    moreBtn.click();
    expect(morePop.hidden).toBe(false);
    expect(bar.classList.contains("has-overlay")).toBe(true);
    expect(dock.inert).toBe(true);
    prompt.focus();
    prompt.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
    expect(morePop.hidden).toBe(true);
    expect(bar.classList.contains("has-overlay")).toBe(false);
    expect(dock.inert).toBe(false);
  });

  it("⌘K 팔레트에 자연어를 치면 조수에게 바로 시키기 항목이 첫 줄에 뜬다", () => {
    const askAi = vi.fn();
    const entries = buildPaletteEntries("마을 입구에 횃불 두 개 놓아줘", { commands: [], maps: [], askAi });
    expect(entries[0]?.kind).toBe("ai");
    expect(entries[0]?.id).toBe("ask-assistant");
    entries[0]?.run();
    expect(askAi).toHaveBeenCalledWith("마을 입구에 횃불 두 개 놓아줘");
  });
});

describe("진행 줄", () => {
  const presence = (over: Partial<Presence>): Presence => ({
    id: "p1", source: "region", name: "영역 작업", readsOnly: false, no: 1, tone: 0, state: "working",
    mapId: null, mapName: "실바나 마을", task: "", action: "집 짓는 중", steps: 3, startedAt: undefined, recent: [], ...over,
  } as Presence);

  it("첫 일은 「동작 · 맵 · N단계」, 다른 일은 맵 이름만", () => {
    expect(liveLineText(presence({}), true)).toBe("집 짓는 중 · 실바나 마을 · 3단계");
    expect(liveLineText(presence({ mapName: "별모래 신전" }), false)).toBe("별모래 신전");
  });

  it("일이 없으면 숨고, 영역 작업이 돌면 그 일과 멈춤을 보인다", async () => {
    // Break: 조수가 일하는 동안 화면 어디에도 진행이 보이지 않는다(왼쪽 위 카드·팀 날개를 걷은 뒤).
    const project = createBlankProject();
    store.replaceProject(project);
    editorState.set({ currentMapId: project.startMapId });
    const host = document.createElement("div");
    document.body.replaceChildren(host);
    const off = mountCanvasLiveLine(host);
    const root = q(host, "canvas-live-line")!;
    expect(root.hidden).toBe(true);
    dispatchRegionTaskStatus({ mapId: project.startMapId, region: { x: 1, y: 1, width: 3, height: 3 }, running: true, runId: 4242 });
    await vi.waitFor(() => expect(root.hidden).toBe(false));
    expect(host.querySelectorAll('[data-testid="canvas-live-item"]').length).toBe(1);
    expect(q(host, "canvas-live-stop")!.hidden).toBe(false);
    dispatchRegionTaskStatus({ mapId: project.startMapId, region: { x: 1, y: 1, width: 3, height: 3 }, running: false, runId: 4242 });
    await vi.waitFor(() => expect(root.hidden).toBe(true));
    off();
  });
});
