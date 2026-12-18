import { openAiAssistantPanel } from "@/editor/aiAssistantBridge";
import { prefillAiAssistantInput, setPendingAiBootIntent } from "@/editor/aiBootIntent";
import {
  essentialsAlertScopeForProject,
  evaluateProjectEssentials,
  loadEssentialsAlertPrefs,
  setEssentialsDismissedForSession,
  toggleEssentialSkip,
  type EssentialItemId,
  type ProjectEssentialItem,
} from "@/editor/projectEssentialsAlert";
import { store } from "@/project/store";
import { el } from "@/util/dom";

function dispatchToAssistant(prompt: string): void {
  openAiAssistantPanel();
  if (!prefillAiAssistantInput(prompt, { preserveDraft: false })) {
    setPendingAiBootIntent(prompt);
  }
}

/**
 * 에디터 캔버스 우하단 비차단 필수 구성 간이 알람 토스트.
 * - 오프닝·타이틀·시작위치·BGM·엔딩 누락을 조용히 알려주고 원클릭 조수 제작 / 항목별 건너뛰기 토글을 제공한다.
 * - 빈 초기 프로젝트(맵 1개·이벤트 0개)에서는 뜨지 않는다.
 */
export function mountProjectEssentialsToast(canvasArea: HTMLElement): () => void {
  const host = el("div", {
    class: "canvas-essentials-host",
    attrs: { role: "region", "aria-label": "필수 구성 간이 알람" },
    dataset: { testid: "essentials-alert-toast" },
  });
  canvasArea.append(host);

  let expanded = false;
  let lastRenderSig = "";
  let refreshTimer: ReturnType<typeof setTimeout> | null = null;

  const render = (): void => {
    const project = store.getCurrent();
    const scope = essentialsAlertScopeForProject(project);
    const prefs = loadEssentialsAlertPrefs(scope);
    const report = evaluateProjectEssentials(project, prefs.skippedIds);
    const studioOpen = typeof document !== "undefined" && document.body?.classList.contains("ai-studio-open");

    const visible = !studioOpen && report.meaningful && !prefs.dismissedForSession && (report.activeMissing.length > 0 || (expanded && report.skippedItems.length > 0));
    const sig = `${scope}|${visible}|${expanded}|${report.doneCount}|${report.items.map((i) => `${i.id}:${i.status}`).join(",")}`;
    if (sig === lastRenderSig) return;
    lastRenderSig = sig;

    host.replaceChildren();
    host.hidden = !visible;
    if (!visible) return;

    const primary = report.primaryAlert;
    const moreCount = Math.max(0, report.activeMissing.length - 1);

    const header = el("div", {
      class: "canvas-essentials-head",
      children: [
        el("span", { class: "canvas-essentials-dot", attrs: { "aria-hidden": "true" } }),
        el("span", { class: "canvas-essentials-heading", text: "필수 구성 알림" }),
        el("span", {
          class: "canvas-essentials-count",
          dataset: { testid: "essentials-alert-progress" },
          text: `${report.doneCount}/${report.totalCount}`,
        }),
        el("button", {
          class: "canvas-essentials-icon-btn",
          attrs: {
            type: "button",
            "aria-expanded": String(expanded),
            title: expanded ? "간략히 보기" : "전체 5항목 펼쳐 보기",
          },
          dataset: { testid: "essentials-alert-expand" },
          text: expanded ? "접기" : moreCount > 0 ? `외 ${moreCount}건` : "목록",
          on: {
            click: () => {
              expanded = !expanded;
              lastRenderSig = "";
              render();
            },
          },
        }),
        el("button", {
          class: "canvas-essentials-icon-btn canvas-essentials-close",
          attrs: { type: "button", "aria-label": "이번 세션 알림 닫기", title: "이번 세션 알림 닫기" },
          dataset: { testid: "essentials-alert-dismiss" },
          text: "×",
          on: {
            click: () => {
              setEssentialsDismissedForSession(scope, true);
              expanded = false;
              lastRenderSig = "";
              render();
            },
          },
        }),
      ],
    });

    const card = el("div", {
      class: `canvas-essentials-card${expanded ? " is-expanded" : ""}`,
      children: [header],
    });

    if (!expanded && primary) {
      const body = el("div", {
        class: "canvas-essentials-primary",
        children: [
          el("div", { class: "canvas-essentials-msg", text: primary.shortMessage }),
          el("div", { class: "canvas-essentials-detail", text: primary.detail }),
          el("div", {
            class: "canvas-essentials-actions",
            children: [
              el("button", {
                class: "canvas-essentials-cta",
                attrs: { type: "button" },
                dataset: { testid: `essentials-cta-${primary.id}` },
                text: primary.ctaLabel,
                on: { click: () => dispatchToAssistant(primary.assistantPrompt) },
              }),
              el("button", {
                class: "canvas-essentials-skip",
                attrs: { type: "button", title: "이 프로젝트에서는 이 항목 알림을 건너뜁니다" },
                dataset: { testid: `essentials-skip-${primary.id}` },
                text: "건너뛰기",
                on: {
                  click: () => {
                    toggleEssentialSkip(scope, primary.id);
                    lastRenderSig = "";
                    render();
                  },
                },
              }),
            ],
          }),
        ],
      });
      card.append(body);
    } else if (expanded) {
      const list = el("div", {
        class: "canvas-essentials-list",
        children: report.items.map((item) => buildChecklistRow(item, scope, () => {
          lastRenderSig = "";
          render();
        })),
      });
      card.append(list);
    }

    host.append(card);
  };

  const scheduleRender = (): void => {
    if (refreshTimer) clearTimeout(refreshTimer);
    refreshTimer = setTimeout(() => {
      refreshTimer = null;
      render();
    }, 180);
  };

  render();
  const unsubscribe = store.subscribe(() => scheduleRender());

  return () => {
    if (refreshTimer) clearTimeout(refreshTimer);
    refreshTimer = null;
    unsubscribe();
    host.remove();
  };
}

function buildChecklistRow(
  item: ProjectEssentialItem,
  scope: string,
  onMutate: () => void,
): HTMLElement {
  const statusGlyph = item.status === "done" ? "✓" : item.status === "skipped" ? "–" : "●";
  const controls: HTMLElement[] = [];

  if (item.status === "missing") {
    controls.push(
      el("button", {
        class: "canvas-essentials-row-cta",
        attrs: { type: "button" },
        dataset: { testid: `essentials-row-cta-${item.id}` },
        text: item.ctaLabel,
        on: { click: () => dispatchToAssistant(item.assistantPrompt) },
      }),
    );
  }

  if (item.rawMissing) {
    const isSkipped = item.status === "skipped";
    controls.push(
      el("button", {
        class: `canvas-essentials-row-skip${isSkipped ? " is-skipped" : ""}`,
        attrs: {
          type: "button",
          "aria-pressed": String(isSkipped),
          title: isSkipped ? "알림 다시 켜기" : "이 항목 건너뛰기",
        },
        dataset: { testid: `essentials-row-skip-${item.id}` },
        text: isSkipped ? "복원" : "건너뛰기",
        on: {
          click: () => {
            toggleEssentialSkip(scope, item.id as EssentialItemId);
            onMutate();
          },
        },
      }),
    );
  }

  return el("div", {
    class: `canvas-essentials-row is-${item.status}`,
    dataset: { testid: `essentials-row-${item.id}`, status: item.status },
    children: [
      el("span", { class: "canvas-essentials-row-glyph", attrs: { "aria-hidden": "true" }, text: statusGlyph }),
      el("div", {
        class: "canvas-essentials-row-text",
        children: [
          el("span", { class: "canvas-essentials-row-label", text: item.label }),
          el("span", {
            class: "canvas-essentials-row-state",
            text: item.status === "done" ? "완료" : item.status === "skipped" ? "건너뜀" : "누락",
          }),
        ],
      }),
      ...(controls.length ? [el("div", { class: "canvas-essentials-row-controls", children: controls })] : []),
    ],
  });
}
