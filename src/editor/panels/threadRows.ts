// editor/panels/threadRows.ts
// 왼쪽 열의 조수 스레드 줄(`ai-thread-row-<id>`)과 집 밖 변경 꼬리표 줄(`ai-thread-echo-<id>`).
// 맵 줄 선택자(`.map-item`, `[data-testid^="map-tree-node-"]`)와 섞이지 않게 별도 클래스·접두어를 쓴다.

import {
  conversationScopeKey,
  deleteConversationForScope,
  renameConversationForScope,
} from "@/ai/conversationStore";
import {
  deleteAiThread,
  openAiAssistantPanel,
  openAiThread,
  renameAiThread,
} from "@/editor/aiAssistantBridge";
import { aiThreadList, type ThreadFreshness, type ThreadRow, type ThreadState } from "@/editor/aiThreadList";
import { forgetThreadSeen } from "@/editor/aiThreadSeen";
import { clearMapDissolveVeil } from "@/editor/mapDissolveVeil";
import { selectEditorMap } from "@/editor/mapSelection";
import { openMapContextMenu, type MapContextMenuPoint } from "@/editor/panels/mapContextMenu";
import { showConfirm, showPromptInput } from "@/editor/ui/modal";
import { t } from "@/i18n";
import { store } from "@/project/store";
import type { MapId } from "@/project/types";
import { el } from "@/util/dom";

export type ThreadBadgeKind = ThreadState | ThreadFreshness;

export const THREAD_STATE_BADGE_TEXT: Readonly<Record<ThreadBadgeKind, string>> = {
  working: "작업 중",
  waiting: "기다림",
  "needs-answer": "확인 필요",
  changed: "바뀜",
  new: "새로",
};

const STATE_PRIORITY: Readonly<Record<ThreadState, number>> = {
  waiting: 1,
  working: 2,
  "needs-answer": 3,
};

/**
 * 맵 줄 집계 우선순위(설계 §5.2): 작업 중 > 확인 필요 > 기다림 > 바뀜 > 새로.
 * 개별 스레드 줄 안에서 실행 중 되묻기가 오면 threadStates 가 `needs-answer` 로 올린다.
 */
const MAP_BADGE_PRIORITY: Readonly<Record<ThreadBadgeKind, number>> = {
  new: 1,
  changed: 2,
  waiting: 3,
  "needs-answer": 4,
  working: 5,
};

/** 스레드 묶음 중 가장 급한 실행 상태 하나(확인 필요 > 작업 중 > 기다림). */
export function highestThreadState(rows: readonly ThreadRow[] | undefined): ThreadState | null {
  if (!rows || rows.length === 0) return null;
  let best: ThreadState | null = null;
  for (const row of rows) {
    if (!row.state) continue;
    if (!best || STATE_PRIORITY[row.state] > STATE_PRIORITY[best]) best = row.state;
  }
  return best;
}

/** 맵 줄에 올릴 배지 하나(맵 스레드들의 상태·신선도 + 맵 자체 신선도 중 최우선). */
export function highestMapThreadBadge(
  rows: readonly ThreadRow[] | undefined,
  mapFreshness?: ThreadFreshness,
): ThreadBadgeKind | null {
  let best: ThreadBadgeKind | null = mapFreshness ?? null;
  const consider = (kind: ThreadBadgeKind | undefined): void => {
    if (!kind) return;
    if (!best || MAP_BADGE_PRIORITY[kind] > MAP_BADGE_PRIORITY[best]) best = kind;
  };
  for (const row of rows ?? []) {
    consider(row.state);
    consider(row.freshness);
  }
  return best;
}

/** 검색칸 문자열이 스레드 제목(또는 번역된 제목)에 걸리는지. */
export function threadTitleMatches(title: string, query: string): boolean {
  const q = query.trim().toLowerCase();
  if (!q) return true;
  const label = title.trim() || "새 스레드";
  return label.toLowerCase().includes(q) || t(label).toLowerCase().includes(q);
}

const searchListeners = new Set<() => void>();

/** 맵 트리 필터 문자열이 바뀔 때 왼쪽 열 「게임 전체」 칸도 함께 거른다. */
export function notifyThreadSearchChange(): void {
  for (const listener of [...searchListeners]) listener();
}

export function subscribeThreadSearchChange(listener: () => void): () => void {
  searchListeners.add(listener);
  return () => { searchListeners.delete(listener); };
}

async function promptRenameThread(id: string, currentLabel: string): Promise<void> {
  const next = await showPromptInput({
    title: "스레드 이름 바꾸기",
    message: "왼쪽 목록과 조수 창 머리에 보일 스레드 이름을 입력하세요.",
    defaultValue: currentLabel,
    confirmLabel: "바꾸기",
  });
  if (next === null) return;
  const trimmed = next.trim();
  if (!trimmed || trimmed === currentLabel) return;
  if (await renameAiThread(id, trimmed)) return;
  const scope = conversationScopeKey(store.getProjectIdentity(), store.getCurrent());
  await renameConversationForScope(id, scope, trimmed);
  await aiThreadList().refresh();
}

async function confirmDeleteThread(id: string, currentLabel: string): Promise<void> {
  const confirmed = await showConfirm({
    title: "스레드 삭제",
    message: `「${currentLabel}」 스레드를 이 브라우저에서 지울까요? 이미 지도에 반영된 내용은 그대로 남습니다.`,
    confirmLabel: "삭제",
    danger: true,
  });
  if (!confirmed) return;
  if (await deleteAiThread(id)) return;
  const scope = conversationScopeKey(store.getProjectIdentity(), store.getCurrent());
  await deleteConversationForScope(id, scope);
  await forgetThreadSeen(scope, id);
  await aiThreadList().refresh();
}

function pointBelowElement(element: HTMLElement): MapContextMenuPoint {
  const rect = element.getBoundingClientRect();
  return { x: Math.round(rect.left + 12), y: Math.round(rect.bottom + 2) };
}

function openThreadContextMenu(row: ThreadRow, label: string, point: MapContextMenuPoint, button: HTMLElement): void {
  openMapContextMenu({
    mapId: `thread-${row.id}` as MapId,
    mapName: label,
    point,
    restoreFocus: () => {
      try {
        button.focus({ preventScroll: true });
      } catch {
        // headless DOM may not support focus options
      }
    },
    items: [
      {
        id: "rename",
        icon: "",
        label: "이름 바꾸기",
        shortcut: "F2",
        testId: `ai-thread-menu-rename-${row.id}`,
        action: () => { void promptRenameThread(row.id, label); },
      },
      {
        id: "delete",
        icon: "",
        label: "삭제",
        shortcut: "Del",
        separatorBefore: true,
        testId: `ai-thread-menu-delete-${row.id}`,
        action: () => { void confirmDeleteThread(row.id, label); },
      },
    ],
  });
}

/** 스레드 줄 끝의 짧은 때 — 지금 · N분 전 · N시간 전 · 어제 · N일 전 · M월 D일. */
export function threadWhenText(savedAt: number, now = Date.now()): string {
  if (!Number.isFinite(savedAt) || savedAt <= 0) return "";
  const minutes = Math.floor(Math.max(0, now - savedAt) / 60_000);
  if (minutes < 1) return "지금";
  if (minutes < 60) return `${minutes}분 전`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}시간 전`;
  const days = Math.floor(hours / 24);
  if (days === 1) return "어제";
  if (days < 7) return `${days}일 전`;
  const date = new Date(savedAt);
  return `${date.getMonth() + 1}월 ${date.getDate()}일`;
}

export function renderThreadRow(
  row: ThreadRow,
  opts: { readonly echo?: boolean; readonly selected: boolean; readonly onSelect?: () => void },
): HTMLElement {
  const echo = opts.echo === true;
  const label = row.title.trim() || "새 스레드";
  const badgeKind: ThreadBadgeKind | undefined = !echo ? (row.state ?? row.freshness) : undefined;
  const classes = [
    "ai-thread-row",
    echo ? "ai-thread-echo" : "",
    opts.selected ? "is-selected" : "",
    badgeKind ? `is-${badgeKind} has-row-badge` : "",
  ].filter(Boolean).join(" ");

  const children: HTMLElement[] = [
    el("span", {
      class: "ai-thread-row-title",
      text: echo ? `↗ ${label}` : label,
      attrs: { translate: "no" },
    }),
  ];

  // 방향 C(시안 mock-C): 제목 오른쪽에 짧은 때(지금 · 어제 · 2일 전). 꼬리표 줄은 원래 스레드의 때라 붙이지 않는다.
  const when = echo ? "" : threadWhenText(row.savedAt);
  if (when) {
    children.push(el("span", { class: "ai-thread-row-when", text: when, attrs: { "aria-hidden": "true" } }));
  }

  if (badgeKind) {
    children.push(
      el("span", {
        class: `ai-thread-row-badge is-${badgeKind}`,
        text: THREAD_STATE_BADGE_TEXT[badgeKind],
        dataset: { testid: `ai-thread-badge-${row.id}`, state: badgeKind },
      }),
    );
  }

  const button = el("button", {
    class: classes,
    attrs: {
      type: "button",
      title: echo ? `${label} 스레드 열기` : label,
      ...(opts.selected ? { "aria-current": "true" } : {}),
    },
    dataset: {
      testid: echo ? `ai-thread-echo-${row.id}` : `ai-thread-row-${row.id}`,
      threadId: row.id,
    },
    children,
    on: {
      click: (event) => {
        event.stopPropagation();
        opts.onSelect?.();
        if (row.homeMapId && store.getCurrent().maps[row.homeMapId]) {
          clearMapDissolveVeil();
          selectEditorMap(row.homeMapId);
        }
        if (!openAiThread(row.id)) {
          openAiAssistantPanel();
        }
      },
      ...(echo
        ? {}
        : {
          contextmenu: (event) => {
            event.preventDefault();
            event.stopPropagation();
            const mouse = event instanceof MouseEvent ? { x: event.clientX, y: event.clientY } : pointBelowElement(button);
            openThreadContextMenu(row, label, mouse, button);
          },
          keydown: (event) => {
            if (!(event instanceof KeyboardEvent)) return;
            if (event.key === "F2") {
              event.preventDefault();
              event.stopPropagation();
              void promptRenameThread(row.id, label);
              return;
            }
            if (event.key === "Delete") {
              event.preventDefault();
              event.stopPropagation();
              void confirmDeleteThread(row.id, label);
              return;
            }
            if (event.key === "ContextMenu" || (event.shiftKey && event.key === "F10")) {
              event.preventDefault();
              event.stopPropagation();
              openThreadContextMenu(row, label, pointBelowElement(button), button);
            }
          },
        }),
    },
  });

  return button;
}
