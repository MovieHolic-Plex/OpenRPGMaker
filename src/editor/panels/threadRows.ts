// editor/panels/threadRows.ts
// 왼쪽 열의 조수 스레드 줄(`ai-thread-row-<id>`)과 집 밖 변경 꼬리표 줄(`ai-thread-echo-<id>`).
// 맵 줄 선택자(`.map-item`, `[data-testid^="map-tree-node-"]`)와 섞이지 않게 별도 클래스·접두어를 쓴다.

import { openAiAssistantPanel, openAiThread } from "@/editor/aiAssistantBridge";
import type { ThreadRow, ThreadState } from "@/editor/aiThreadList";
import { clearMapDissolveVeil } from "@/editor/mapDissolveVeil";
import { selectEditorMap } from "@/editor/mapSelection";
import { t } from "@/i18n";
import { store } from "@/project/store";
import { el } from "@/util/dom";

export const THREAD_STATE_BADGE_TEXT: Readonly<Record<ThreadState, string>> = {
  working: "작업 중",
  waiting: "기다림",
  "needs-answer": "확인 필요",
};

const STATE_PRIORITY: Readonly<Record<ThreadState, number>> = {
  waiting: 1,
  working: 2,
  "needs-answer": 3,
};

/** 스레드 묶음 중 가장 급한 상태 하나(확인 필요 > 작업 중 > 기다림). */
export function highestThreadState(rows: readonly ThreadRow[] | undefined): ThreadState | null {
  if (!rows || rows.length === 0) return null;
  let best: ThreadState | null = null;
  for (const row of rows) {
    if (!row.state) continue;
    if (!best || STATE_PRIORITY[row.state] > STATE_PRIORITY[best]) best = row.state;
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

export function renderThreadRow(
  row: ThreadRow,
  opts: { readonly echo?: boolean; readonly selected: boolean; readonly onSelect?: () => void },
): HTMLElement {
  const echo = opts.echo === true;
  const label = row.title.trim() || "새 스레드";
  const classes = [
    "ai-thread-row",
    echo ? "ai-thread-echo" : "",
    opts.selected ? "is-selected" : "",
    !echo && row.state ? `is-${row.state}` : "",
  ].filter(Boolean).join(" ");

  const children: HTMLElement[] = [
    el("span", {
      class: "ai-thread-row-title",
      text: echo ? `↗ ${label}` : label,
      attrs: { translate: "no" },
    }),
  ];

  if (!echo && row.state) {
    children.push(
      el("span", {
        class: `ai-thread-row-badge is-${row.state}`,
        text: THREAD_STATE_BADGE_TEXT[row.state],
        dataset: { testid: `ai-thread-badge-${row.id}`, state: row.state },
      }),
    );
  }

  return el("button", {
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
    },
  });
}
