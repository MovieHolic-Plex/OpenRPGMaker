import { el } from "@/util/dom";
import { copyTextToClipboard } from "@/util/clipboard";
import { toast } from "@/util/toast";
import { store } from "@/project/store";
import { currentTeamActivity } from "@/ai/piAgent/teamActivity";
import { latestActivityTrace, readActivityArchive } from "@/ai/activityTraceArchive";
import { formatActivityTraceText } from "@/ai/activityTraceExport";
import type { ActivityTrace } from "@/ai/activityTrace";
import { deckIcon } from "./aiDeckIcons";

export interface AiLogSelection { trace?: ActivityTrace; actor?: string; name: string }

/**
 * 원클릭 실행 흐름 로그 복사 버튼 (Ctrl+C 느낌).
 * 구버전 로그 추출 드로어(scope select · TXT/JSON 내려받기 · 수동 textarea)를 대체한다.
 * 누르면 현재/최근 실행의 전체 이벤트 흐름 로그를 즉시 클립보드에 복사하고 체크 피드백을 준다.
 */
export function createWorkspaceLogCopy(getSelection: () => AiLogSelection | undefined) {
  let disposed = false;
  let resetTimer: ReturnType<typeof setTimeout> | undefined;
  let copying = false;

  const iconSlot = el("span", { class: "ai-workspace-log-copy-icon", attrs: { "aria-hidden": "true" }, children: [deckIcon("copy", { size: 15 })] });
  const button = el("button", {
    class: "ai-workspace-log-copy",
    attrs: { type: "button", "aria-label": "실행 흐름 로그 복사", title: "실행 흐름 로그 복사" },
    dataset: { testid: "ai-workspace-log-copy" },
    children: [iconSlot],
  }) as HTMLButtonElement;

  const setCopiedFeedback = (copied: boolean): void => {
    if (resetTimer !== undefined) { clearTimeout(resetTimer); resetTimer = undefined; }
    button.classList.toggle("is-copied", copied);
    button.dataset.copied = copied ? "true" : "false";
    iconSlot.replaceChildren(deckIcon(copied ? "check" : "copy", { size: 15 }));
    if (copied) {
      resetTimer = setTimeout(() => {
        resetTimer = undefined;
        if (!disposed) setCopiedFeedback(false);
      }, 1600);
    }
  };

  const resolveLatestTrace = async (): Promise<{ trace: ActivityTrace; actor?: string } | undefined> => {
    const projectId = store.getProjectIdentity().id;
    const selected = getSelection();
    const candidates: Array<{ trace: ActivityTrace; actor?: string }> = [];
    if (selected?.trace && selected.trace.projectId === projectId) {
      candidates.push({ trace: selected.trace, actor: selected.actor });
    }
    const teamTrace = currentTeamActivity()?.trace;
    if (teamTrace && teamTrace.projectId === projectId) {
      candidates.push({ trace: teamTrace });
    }
    const memTrace = latestActivityTrace(projectId);
    if (memTrace && memTrace.projectId === projectId) {
      candidates.push({ trace: memTrace });
    }
    if (candidates.length > 0) {
      candidates.sort((a, b) => b.trace.updatedAt - a.trace.updatedAt || b.trace.serial - a.trace.serial);
      return candidates[0];
    }
    try {
      const archived = await readActivityArchive(projectId);
      const latest = archived.find((trace) => trace.projectId === projectId);
      return latest ? { trace: latest } : undefined;
    } catch {
      return undefined;
    }
  };

  const copy = async (): Promise<boolean> => {
    if (disposed || copying) return false;
    copying = true;
    try {
      const target = await resolveLatestTrace();
      if (disposed) return false;
      if (!target || target.trace.entries.length === 0) {
        toast("복사할 실행 흐름 로그가 아직 없어요.");
        return false;
      }
      const text = formatActivityTraceText(target.trace, target.actor);
      const copied = await copyTextToClipboard(text);
      if (disposed) return false;
      if (copied) {
        setCopiedFeedback(true);
        const count = target.actor
          ? target.trace.entries.filter((entry) => entry.actor === target.actor).length
          : target.trace.entries.length;
        toast(`실행 흐름 로그를 복사했어요 (${count}건)`, "ok");
        return true;
      }
      toast("클립보드에 복사하지 못했어요.", "error");
      return false;
    } finally {
      copying = false;
    }
  };

  button.addEventListener("click", () => { void copy(); });

  return {
    button,
    copy,
    dispose: () => {
      disposed = true;
      if (resetTimer !== undefined) { clearTimeout(resetTimer); resetTimer = undefined; }
      button.remove();
    },
  };
}
