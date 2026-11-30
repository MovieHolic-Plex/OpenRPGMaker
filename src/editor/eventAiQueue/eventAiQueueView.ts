// editor/eventAiQueue/eventAiQueueView.ts
// 맵 위 이벤트 AI 왼쪽 위 숫자 아이콘 레이어 + 우클릭 「AI로 여기에 이벤트」 한 줄 입력창.
//
// 설계:
//  - 이벤트 내부 AI(한 줄 고치기·경고 수리·조수에게 맡기기)와 우클릭 「AI로 여기에 이벤트」를
//    오른쪽 조수나 별도 작업함 패널 없이 **맵 위 이벤트 타일 왼쪽 위의 작은 숫자 아이콘** 하나로 통일한다.
//  - 아이콘은 DOM 이다(mapLocationLayer 와 같은 이유). 팬·줌 때마다 EditScene 이
//    repositionEventAiQueuePins() 를 불러 노드는 두고 좌표만 고쳐 쓴다.
//  - 아이콘을 누르면 그 칸 옆에 작은 상태 팝오버가 열려 진행 내용·중단·다시 시도·이벤트 열기를 할 수 있다.

import { editorState } from "@/editor/editorState";
import { focusEditorRegion } from "@/editor/editorReferenceNavigation";
import {
  cancelEventAiRuns,
  dismissEventAiStatus,
  eventAiBadgesForMap,
  subscribeEventAiStatus,
  type EventAiBadge,
} from "@/editor/eventAiStatus";
import { yieldWhileGesture } from "@/editor/mapGestureState";
import { editorMapTileSize } from "@/editor/mapGeometry";
import { openEventEditorModal } from "@/editor/panels/eventEditor/modal";
import { resolveRegionClientRect } from "@/editor/regionClientRect";
import { registerModal, unregisterModal } from "@/editor/ui/modalStack";
import { store } from "@/project/store";
import type { MapId } from "@/project/types";
import { el } from "@/util/dom";
import { createFrameBatch } from "@/util/frameBatch";
import { toast } from "@/util/toast";
import { eventAiQueue, watchEventAiQueueProject } from "./eventAiQueue";

const PROMPT_EXAMPLES: readonly { readonly label: string; readonly prompt: string }[] = [
  { label: "보물상자", prompt: "열면 회복약 2개를 주고, 이미 열었으면 «비어 있다»고 말한다" },
  { label: "주민 대사", prompt: "마을 소문을 한 줄 말하는 주민" },
  { label: "표지판", prompt: "«북쪽: 숲 / 동쪽: 항구» 라고 적힌 표지판" },
  { label: "한 번만 대화", prompt: "처음 말 걸면 인사하고, 두 번째부터는 «또 왔군» 이라고만 말하는 노인" },
];

let badgeLayer: HTMLElement | null = null;
let popover: HTMLElement | null = null;
let statusPopover: HTMLElement | null = null;
let statusPopoverKey: string | null = null;
let lastPrompt = PROMPT_EXAMPLES[0]!.prompt;
let unsubscribeStatus: (() => void) | null = null;
let unsubscribeEditor: (() => void) | null = null;
let unsubscribeStore: (() => void) | null = null;
let mounted = false;
let mountEpoch = 0;
const gestureYield: { off: (() => void) | null; timer: ReturnType<typeof setTimeout> | null } = { off: null, timer: null };
const refreshBatch = createFrameBatch(() => {
  const epoch = mountEpoch;
  yieldWhileGesture(() => {
    if (!mounted || epoch !== mountEpoch) return;
    renderBadges();
  }, gestureYield);
});

const badgeNodes = new Map<string, HTMLButtonElement>();
const cellFrameNodes = new Map<string, HTMLElement>();
let lastBadges = new Map<string, EventAiBadge>();

function canvasHost(): HTMLElement | null {
  const host = document.querySelector<HTMLElement>('[data-testid="edit-canvas"]');
  if (!host) return null;
  if (typeof getComputedStyle === "function" && getComputedStyle(host).position === "static") host.style.position = "relative";
  return host;
}

function currentMapId(): MapId | null {
  return editorState.get().currentMapId;
}

function cellRect(x: number, y: number, layer: HTMLElement, layerBounds?: DOMRect): { left: number; top: number; size: number } {
  const client = resolveRegionClientRect({ x, y, width: 1, height: 1 });
  const bounds = layerBounds ?? layer.getBoundingClientRect?.();
  if (client && bounds) return { left: client.x - bounds.left, top: client.y - bounds.top, size: client.width };
  const size = editorMapTileSize() * (editorState.get().zoom ?? 1);
  return { left: x * size, top: y * size, size };
}

function ensureBadgeLayer(): HTMLElement | null {
  if (badgeLayer?.isConnected) return badgeLayer;
  const host = canvasHost();
  if (!host) return null;
  badgeLayer = el("div", {
    class: "event-ai-pin-layer",
    dataset: { testid: "event-ai-pin-layer" },
  });
  host.append(badgeLayer);
  return badgeLayer;
}

export function closeEventAiStatusPopover(restoreFocus = false): void {
  if (!statusPopover) return;
  const key = statusPopoverKey;
  unregisterModal(statusPopover);
  statusPopover.remove();
  statusPopover = null;
  statusPopoverKey = null;
  if (restoreFocus && key) {
    const badgeNode = badgeNodes.get(key);
    if (badgeNode?.isConnected) badgeNode.focus({ preventScroll: true });
  }
}

function placeFloatingNearCell(node: HTMLElement, x: number, y: number): void {
  const host = canvasHost();
  const client = resolveRegionClientRect({ x, y, width: 1, height: 1 });
  const bounds = host?.getBoundingClientRect?.();
  if (!client || !bounds) return;
  const width = node.offsetWidth || 280;
  const height = node.offsetHeight || 130;
  let left = client.x - bounds.left + client.width + 8;
  if (left + width > bounds.width - 8) left = client.x - bounds.left - width - 8;
  let top = client.y - bounds.top - 10;
  top = Math.max(8, Math.min(top, bounds.height - height - 8));
  node.style.left = Math.max(8, left) + "px";
  node.style.top = top + "px";
}

function openStatusPopoverForBadge(badge: EventAiBadge): void {
  closeEventAiPromptPopover();
  if (statusPopover && statusPopoverKey === badge.key) {
    closeEventAiStatusPopover(true);
    return;
  }
  closeEventAiStatusPopover();
  const host = canvasHost();
  if (!host) return;
  statusPopoverKey = badge.key;
  statusPopover = buildStatusPopover(badge);
  host.append(statusPopover);
  placeFloatingNearCell(statusPopover, badge.x, badge.y);
  registerModal(statusPopover, () => closeEventAiStatusPopover(true));
  (statusPopover.querySelector<HTMLElement>('[data-testid="event-ai-status-open"]')
    ?? statusPopover.querySelector<HTMLElement>('[data-testid="event-ai-status-stop"]')
    ?? statusPopover.querySelector<HTMLElement>("button"))?.focus({ preventScroll: true });
}

function populateStatusPopover(container: HTMLElement, badge: EventAiBadge): void {
  const focusedTestId = document.activeElement instanceof HTMLElement && container.contains(document.activeElement)
    ? document.activeElement.dataset.testid
    : undefined;
  const map = store.getCurrent().maps[badge.mapId];
  const ev = badge.eventId ? map?.events.find((entry) => entry.id === badge.eventId) : undefined;
  const heading = ev ? (ev.name?.trim() || "이벤트") : `새 이벤트 (${badge.x},${badge.y})`;
  const stateText =
    badge.state === "running"
      ? (badge.queuedCount > 0 ? `실행 ${badge.runningCount} · 대기 ${badge.queuedCount}` : `AI ${badge.runningCount}개 실행 중`)
      : badge.state === "queued"
        ? `AI ${badge.queuedCount}개 대기 중`
        : badge.state === "error"
          ? "실패"
          : "완료";

  const items = badge.runs.map((run) => {
    const sub = run.state === "error"
      ? (run.error || "요청을 처리하지 못했어요.")
      : run.stage || (run.state === "running" ? "작업 중…" : run.state === "queued" ? "앞선 요청을 기다리는 중" : "완료");
    return el("li", {
      class: "map-event-ai-status-item",
      dataset: { state: run.state },
      children: [
        el("span", { class: "map-event-ai-status-prompt", text: run.prompt || heading }),
        el("span", { class: "map-event-ai-status-sub", text: sub }),
      ],
    });
  });

  const actions = el("div", { class: "map-event-ai-status-actions" });
  const btn = (text: string, testid: string, onClick: () => void, primary = false): HTMLButtonElement => el("button", {
    class: "event-ai-btn" + (primary ? " is-primary" : ""),
    attrs: { type: "button" },
    dataset: { testid },
    text,
    on: { click: onClick },
  }) as HTMLButtonElement;

  if (badge.eventId) {
    actions.append(btn("이벤트 열기", "event-ai-status-open", () => {
      closeEventAiStatusPopover();
      openEventEditorModal(badge.mapId, badge.eventId!);
    }, true));
  }
  if (badge.cellJobId !== undefined) {
    const job = eventAiQueue.get(badge.cellJobId);
    if (job?.state === "ready") {
      actions.append(btn("배치", "event-ai-status-place", () => {
        eventAiQueue.place(job.id);
        closeEventAiStatusPopover();
      }, true));
    }
    if (job?.state === "failed") {
      actions.append(btn("다시 시도", "event-ai-status-retry", () => {
        eventAiQueue.retry(job.id);
        closeEventAiStatusPopover();
      }, true));
    }
  }
  if (badge.activeCount > 0) {
    actions.append(btn("중단", "event-ai-status-stop", () => {
      if (badge.eventId) cancelEventAiRuns(badge.mapId, badge.eventId);
      else if (badge.cellJobId !== undefined) eventAiQueue.discard(badge.cellJobId);
      closeEventAiStatusPopover();
    }));
  } else if (badge.state === "error" || badge.state === "done") {
    actions.append(btn("치우기", "event-ai-status-dismiss", () => {
      if (badge.eventId) dismissEventAiStatus(badge.mapId, badge.eventId);
      else if (badge.cellJobId !== undefined) eventAiQueue.discard(badge.cellJobId);
      closeEventAiStatusPopover();
    }));
  }
  actions.append(el("span", { class: "event-ai-spacer" }), btn("닫기", "event-ai-status-close", () => closeEventAiStatusPopover(true)));

  container.setAttribute("aria-label", `${heading} AI 상태`);
  container.dataset.x = String(badge.x);
  container.dataset.y = String(badge.y);
  container.dataset.badgeKey = badge.key;
  container.replaceChildren(
    el("div", {
      class: "map-event-ai-status-head",
      children: [
        el("strong", { text: heading }),
        el("span", { class: "map-event-ai-status-pill", dataset: { state: badge.state }, text: stateText }),
      ],
    }),
    el("ul", { class: "map-event-ai-status-list", children: items }),
    actions,
  );
  if (focusedTestId) {
    (container.querySelector<HTMLElement>(`[data-testid="${focusedTestId}"]`)
      ?? container.querySelector<HTMLElement>('[data-testid="event-ai-status-close"]')
      ?? container.querySelector<HTMLElement>("button"))?.focus({ preventScroll: true });
  }
}

function buildStatusPopover(badge: EventAiBadge): HTMLElement {
  const container = el("section", {
    class: "map-event-ai-status-pop",
    attrs: { role: "dialog" },
    dataset: { testid: "event-ai-status-pop" },
  });
  populateStatusPopover(container, badge);
  return container;
}

function renderBadges(): void {
  const layer = ensureBadgeLayer();
  if (!layer) return;
  const mapId = currentMapId();
  const badges = eventAiBadgesForMap(mapId);
  const nextMap = new Map<string, EventAiBadge>();
  let structural = false;

  for (const badge of badges) {
    nextMap.set(badge.key, badge);
    let btn = badgeNodes.get(badge.key);
    if (!btn || !btn.isConnected) {
      btn = el("button", {
        class: "map-event-ai-badge",
        attrs: { type: "button", translate: "no" },
        dataset: { testid: "event-ai-badge", badgeKey: badge.key },
        on: {
          click: (event) => {
            event.stopPropagation();
            const live = lastBadges.get(badge.key);
            if (live) openStatusPopoverForBadge(live);
          },
        },
      }) as HTMLButtonElement;
      badgeNodes.set(badge.key, btn);
      layer.append(btn);
      structural = true;
    }
    if (btn.dataset.x !== String(badge.x)) btn.dataset.x = String(badge.x);
    if (btn.dataset.y !== String(badge.y)) btn.dataset.y = String(badge.y);
    if (btn.dataset.state !== badge.state) btn.dataset.state = badge.state;
    if (btn.dataset.count !== String(badge.activeCount)) btn.dataset.count = String(badge.activeCount);
    if (badge.eventId && btn.dataset.eventId !== badge.eventId) btn.dataset.eventId = badge.eventId;
    if (badge.cellJobId !== undefined && btn.dataset.jobId !== String(badge.cellJobId)) btn.dataset.jobId = String(badge.cellJobId);
    btn.style.setProperty("--event-ai-tone", badge.toneCss);
    if (btn.textContent !== badge.text) btn.textContent = badge.text;
    if (btn.title !== badge.title) btn.title = badge.title;
    if (btn.getAttribute("aria-label") !== badge.title) btn.setAttribute("aria-label", badge.title);

    // 빈 칸 생성 작업(AI로 여기에 이벤트)은 해당 칸 윤곽도 은은히 표시해 어느 칸인지 알게 한다.
    if (badge.cellJobId !== undefined) {
      let frame = cellFrameNodes.get(badge.key);
      if (!frame || !frame.isConnected) {
        frame = el("span", {
          class: "map-event-ai-cell-frame",
          attrs: { "aria-hidden": "true" },
          dataset: { testid: "event-ai-cell-frame", badgeKey: badge.key },
        });
        cellFrameNodes.set(badge.key, frame);
        layer.prepend(frame);
        structural = true;
      }
      if (frame.dataset.x !== String(badge.x)) frame.dataset.x = String(badge.x);
      if (frame.dataset.y !== String(badge.y)) frame.dataset.y = String(badge.y);
      if (frame.dataset.state !== badge.state) frame.dataset.state = badge.state;
      frame.style.setProperty("--event-ai-tone", badge.toneCss);
    }
  }

  for (const [key, node] of badgeNodes) {
    if (nextMap.has(key)) continue;
    node.remove();
    badgeNodes.delete(key);
    structural = true;
  }
  for (const [key, frame] of cellFrameNodes) {
    const live = nextMap.get(key);
    if (live && live.cellJobId !== undefined) continue;
    frame.remove();
    cellFrameNodes.delete(key);
    structural = true;
  }

  lastBadges = nextMap;

  // 열려 있던 상태 팝오버가 있으면 모달 스택 순서를 바꾸지 않고 제자리 내용만 갱신한다.
  if (statusPopover && statusPopoverKey) {
    const updated = nextMap.get(statusPopoverKey);
    if (!updated) {
      closeEventAiStatusPopover();
    } else {
      populateStatusPopover(statusPopover, updated);
      placeFloatingNearCell(statusPopover, updated.x, updated.y);
    }
  }

  if (structural || badges.length > 0) repositionEventAiQueuePins();
}

/** 카메라가 움직이면 EditScene 이 부른다. 노드는 그대로, 좌표만. */
export function repositionEventAiQueuePins(): void {
  const layer = badgeLayer;
  if (!layer?.isConnected) return;
  const badges = layer.querySelectorAll<HTMLElement>(".map-event-ai-badge");
  const frames = layer.querySelectorAll<HTMLElement>(".map-event-ai-cell-frame");
  if (badges.length > 0 || frames.length > 0) {
    const bounds = layer.getBoundingClientRect?.();
    for (const frame of frames) {
      const rect = cellRect(Number(frame.dataset.x), Number(frame.dataset.y), layer, bounds);
      const left = `${rect.left}px`;
      const top = `${rect.top}px`;
      const size = `${rect.size}px`;
      if (frame.style.left !== left) frame.style.left = left;
      if (frame.style.top !== top) frame.style.top = top;
      if (frame.style.width !== size) { frame.style.width = size; frame.style.height = size; }
    }
    for (const badge of badges) {
      const rect = cellRect(Number(badge.dataset.x), Number(badge.dataset.y), layer, bounds);
      // 이벤트 칸의 왼쪽 위 코너에 작게 걸친다.
      const left = `${Math.round(rect.left - 6)}px`;
      const top = `${Math.round(rect.top - 6)}px`;
      if (badge.style.left !== left) badge.style.left = left;
      if (badge.style.top !== top) badge.style.top = top;
    }
  }
  if (popover?.isConnected) {
    placeFloatingNearCell(popover, Number(popover.dataset.x), Number(popover.dataset.y));
  }
  if (statusPopover?.isConnected) {
    placeFloatingNearCell(statusPopover, Number(statusPopover.dataset.x), Number(statusPopover.dataset.y));
  }
}

export function closeEventAiPromptPopover(): void {
  if (!popover) return;
  unregisterModal(popover);
  popover.remove();
  popover = null;
  editorState.set({ pendingEventCoordinate: null });
}

/** 우클릭 메뉴의 「AI로 여기에 이벤트」. 칸 옆에 한 줄 입력창을 띄우고, 맡기면 칸 왼쪽 위 숫자 아이콘으로 표시한다. */
export function openEventAiPromptPopover(mapId: MapId, x: number, y: number): void {
  closeEventAiStatusPopover();
  closeEventAiPromptPopover();
  const host = canvasHost();
  if (!host) return;
  mountEventAiQueueView();
  const map = store.getCurrent().maps[mapId];
  if (!map) return;
  const input = el("input", {
    class: "event-ai-prompt-input",
    attrs: { type: "text", "aria-label": "(" + x + "," + y + ") 이벤트 설명", maxlength: "400", placeholder: "무엇을 하는 이벤트인지 한 줄로" },
    value: lastPrompt,
    dataset: { testid: "event-ai-prompt-input" },
  }) as HTMLInputElement;
  const status = el("p", { class: "event-ai-prompt-status", attrs: { role: "alert" }, dataset: { testid: "event-ai-prompt-status" } });
  const submit = (): void => {
    const prompt = input.value.trim();
    if (!prompt) {
      status.textContent = "무엇을 하는 이벤트인지 한 줄 적어 주세요.";
      return;
    }
    if (!eventAiQueue.configReady()) {
      status.textContent = "AI 설정에서 연결과 모델을 먼저 확인하세요.";
      return;
    }
    const job = eventAiQueue.enqueue(mapId, x, y, prompt);
    if (!job) {
      status.textContent = "이 칸에는 이미 이벤트나 작업이 있어요.";
      return;
    }
    lastPrompt = prompt;
    closeEventAiPromptPopover();
    toast(`(${x},${y})에 AI 이벤트를 만들고 있어요. 완료되면 바로 배치됩니다.`, "info");
  };
  input.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.isComposing) {
      event.preventDefault();
      submit();
    }
  });
  const chips = el("div", {
    class: "event-ai-prompt-chips",
    attrs: { role: "group", "aria-label": "예시" },
    children: PROMPT_EXAMPLES.map((example) => el("button", {
      class: "event-ai-chip",
      attrs: { type: "button", title: example.prompt },
      text: example.label,
      on: { click: () => { input.value = example.prompt; status.textContent = ""; input.focus(); input.select(); } },
    })),
  });
  popover = el("div", {
    class: "event-ai-prompt",
    attrs: { role: "dialog", "aria-label": "(" + x + "," + y + ")에 AI 이벤트" },
    dataset: { testid: "event-ai-prompt", x: String(x), y: String(y) },
    children: [
      el("div", {
        class: "event-ai-prompt-head",
        children: [
          el("strong", { text: "(" + x + "," + y + ")에 이벤트" }),
          el("span", { text: "Enter 맡기고 계속 · Esc" }),
        ],
      }),
      input,
      chips,
      status,
      el("div", {
        class: "event-ai-prompt-actions",
        children: [
          el("span", { class: "event-ai-prompt-note", text: "완료되면 이 칸에 바로 배치돼요 · 다른 칸도 동시 가능" }),
          el("button", { class: "event-ai-btn is-primary", attrs: { type: "button" }, dataset: { testid: "event-ai-prompt-submit" }, text: "만들기", on: { click: submit } }),
        ],
      }),
    ],
  });
  host.append(popover);
  placeFloatingNearCell(popover, x, y);
  editorState.set({ pendingEventCoordinate: { mapId, x, y } });
  registerModal(popover, closeEventAiPromptPopover);
  input.focus();
  input.select();
}

/** 특정 칸 생성 작업으로 시점을 옮기고 상태 팝오버를 연다. */
export function openEventAiJob(id: number): void {
  const job = eventAiQueue.get(id);
  if (!job) return;
  focusEditorRegion({ mapId: job.mapId, x: job.x, y: job.y, w: 1, h: 1 }, { highlight: true });
  renderBadges();
  const badge = lastBadges.get(`cell:${job.mapId}:${job.x},${job.y}`);
  if (badge) openStatusPopoverForBadge(badge);
}

/** 편집기 부팅에서 부른다. 두 번 불러도 한 번만 붙는다. */
export function mountEventAiQueueView(): void {
  mounted = true;
  mountEpoch += 1;
  watchEventAiQueueProject();
  ensureBadgeLayer();
  if (!unsubscribeStatus) {
    unsubscribeStatus = subscribeEventAiStatus(() => refreshBatch.schedule());
  }
  if (!unsubscribeStore) {
    unsubscribeStore = store.subscribe((_project, change) => {
      if (change.projectSwitch === true) {
        closeEventAiPromptPopover();
        closeEventAiStatusPopover();
      }
      // Undo(restoreSnapshot) 는 scope:"project" 로 이벤트 위치를 되돌리므로 project 변경도 함께 갱신한다.
      if (change.scope === "map" || change.scope === "project" || change.projectSwitch === true) {
        refreshBatch.schedule();
      }
    });
  }
  if (!unsubscribeEditor) {
    let lastMap = currentMapId();
    unsubscribeEditor = editorState.subscribe((state) => {
      if (state.currentMapId === lastMap) return;
      lastMap = state.currentMapId;
      closeEventAiPromptPopover();
      closeEventAiStatusPopover();
      renderBadges();
    });
  }
  renderBadges();
}

export function unmountEventAiQueueView(): void {
  mounted = false;
  mountEpoch += 1;
  refreshBatch.cancel();
  gestureYield.off?.();
  gestureYield.off = null;
  if (gestureYield.timer !== null) {
    clearTimeout(gestureYield.timer);
    gestureYield.timer = null;
  }
  badgeNodes.clear();
  cellFrameNodes.clear();
  lastBadges.clear();
  closeEventAiPromptPopover();
  closeEventAiStatusPopover();
  unsubscribeStatus?.();
  unsubscribeStatus = null;
  unsubscribeStore?.();
  unsubscribeStore = null;
  unsubscribeEditor?.();
  unsubscribeEditor = null;
  badgeLayer?.remove();
  badgeLayer = null;
}
