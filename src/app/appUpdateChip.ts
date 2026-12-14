// 앱 자동 업데이트 아이콘 및 수동 확인 컨트롤(렌더러).
// 메인은 electron/main/appUpdate.ts, 상태 모양은 electron/shared/appUpdate.ts.
//
// - 상단 오른쪽 녹색 아이콘(renderAppUpdateChip): 새 버전이 있거나 내려받는 중·준비됐을 때만 띄운다.
// - 수동 확인 컨트롤(renderAppUpdateControl) & 메뉴/명령(triggerAppUpdateCheck): 설정·도움말·메뉴·⌘K 에서
//   언제든지 최신 버전을 확인하고, 새 버전이 있으면 내려받기/재시작까지 바로 진행한다.
// 새 CSS 파일을 만들지 않는다 — 놓일 곳의 단추 클래스를 빌리고 녹색 상태 토큰 변수로 그린다.
import {
  APP_UPDATE_SNOOZE_MS,
  appUpdateButtonView,
  appUpdateIndicatorView,
  appUpdateVersionJumpLabel,
  isReleaseNoteHeading,
  isUpdateSnoozed,
  parseReleaseNoteCategory,
  releaseNoteHeadingText,
  releasePageUrl,
  releasesListPageUrl,
  shortVersion,
  type AppUpdateIndicatorView,
  type AppUpdateStatus,
} from "../../electron/shared/appUpdate";
import { attachDelayedTooltip, hideDelayedTooltip } from "@/editor/delayedTooltip";
import { isTopModal, registerModal, unregisterModal } from "@/editor/ui/modalStack";
import type { OprnUpdateBridge } from "@/project/persistence/electronRepository";
import { dismissToastsByKey, toast } from "@/util/toast";

const UPDATE_CHECK_TOAST_KEY = Symbol("app-update-check");
const UPDATE_MOTION_STYLE_ID = "oprn-app-update-motion";

function ensureUpdateMotionStyles(): void {
  if (typeof document === "undefined" || !document.head) return;
  if (document.getElementById(UPDATE_MOTION_STYLE_ID)) return;
  const style = document.createElement("style");
  style.id = UPDATE_MOTION_STYLE_ID;
  style.textContent = [
    "@keyframes oprn-update-spin{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}",
    "@keyframes oprn-update-slide{0%{transform:translateX(-110%)}100%{transform:translateX(270%)}}",
    "[data-update-spinner='1']{animation:oprn-update-spin .75s linear infinite;flex:0 0 auto}",
    "[data-update-indeterminate='1']{width:38%!important;animation:oprn-update-slide 1.25s ease-in-out infinite}",
    "@media(prefers-reduced-motion:reduce){[data-update-spinner='1'],[data-update-indeterminate='1']{animation:none}}",
  ].join("");
  document.head.append(style);
}

function buildSpinnerSvg(sizePx = 14): SVGSVGElement {
  ensureUpdateMotionStyles();
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("data-update-spinner", "1");
  svg.setAttribute("viewBox", "0 0 16 16");
  svg.setAttribute("fill", "none");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  Object.assign(svg.style, {
    display: "block",
    width: `${sizePx}px`,
    height: `${sizePx}px`,
    pointerEvents: "none",
  });
  const track = document.createElementNS(SVG_NS, "circle");
  track.setAttribute("cx", "8");
  track.setAttribute("cy", "8");
  track.setAttribute("r", "6");
  track.setAttribute("stroke", "currentColor");
  track.setAttribute("stroke-opacity", "0.25");
  track.setAttribute("stroke-width", "2");
  const arc = document.createElementNS(SVG_NS, "path");
  arc.setAttribute("d", "M8 2a6 6 0 0 1 6 6");
  arc.setAttribute("stroke", "currentColor");
  arc.setAttribute("stroke-width", "2");
  arc.setAttribute("stroke-linecap", "round");
  svg.append(track, arc);
  return svg;
}

export type AppUpdateRestartMode = "wait" | "force";

export interface AppUpdateRestartOptions {
  readonly mode?: AppUpdateRestartMode;
}

export type AppUpdateBeforeRestart = (
  say: (text: string) => void,
  options?: AppUpdateRestartOptions,
) => Promise<boolean>;

export interface AppUpdateAssistantWork {
  readonly activeCount: () => number;
  readonly subscribe: (listener: (count: number) => void) => () => void;
  readonly stopAll: () => void;
}

export interface AppUpdateChipOptions {
  readonly className: string;
  /**
   * 다시 시작 전에 할 일 — 조수 정리와 저장. say 로 진행 문구를 알린다.
   * false 를 돌려주면(저장 실패) 다시 시작하지 않는다.
   */
  readonly beforeRestart?: AppUpdateBeforeRestart;
  /** 편집기에서 진행 중인 조수 작업 감시·중단 어댑터. 작업 중이면 마친 뒤/강제 선택을 보여 준다. */
  readonly assistantWork?: AppUpdateAssistantWork;
}

export interface AppUpdateControlOptions {
  readonly buttonClassName?: string;
  readonly testIdPrefix?: string;
  readonly beforeRestart?: AppUpdateBeforeRestart;
}

let latest: AppUpdateStatus | null = null;
let restartFlush: (() => Promise<boolean>) | null = null;
const listeners = new Set<(status: AppUpdateStatus) => void>();
let watching = false;
let activeInstallPromise: Promise<void> | null = null;
let activeDialogOpener: (() => boolean) | null = null;

function bridge(): OprnUpdateBridge | null {
  return (typeof window !== "undefined" ? window.oprn?.update : undefined) ?? null;
}

function publish(status: AppUpdateStatus): void {
  latest = status;
  for (const listener of listeners) listener(status);
}

function watch(update: OprnUpdateBridge): void {
  if (watching) return;
  watching = true;
  update.onState((payload) => publish(payload as AppUpdateStatus));
  void update.status().then(publish, () => {});
  showAppUpdateWhatsNewOnce();
}

/** 편집기 문서가 창 닫기와 같은 저장(src/main.ts flushForClose)을 넘긴다. 시작 화면에는 저장할 것이 없다. */
export function provideAppUpdateRestartFlush(flush: () => Promise<boolean>): void {
  restartFlush = flush;
}

export function flushForAppUpdateRestart(): Promise<boolean> {
  return restartFlush ? restartFlush() : Promise.resolve(true);
}

function runInstall(
  update: OprnUpdateBridge,
  beforeRestart: AppUpdateBeforeRestart | undefined,
  say: (text: string) => void,
  restartOptions?: AppUpdateRestartOptions,
): { readonly promise: Promise<void>; readonly joined: boolean } {
  if (activeInstallPromise) {
    return { promise: activeInstallPromise, joined: true };
  }
  const task = (async () => {
    const ok = beforeRestart ? await beforeRestart(say, restartOptions) : true;
    if (!ok) throw new Error("저장하지 못해 다시 시작하지 않았어요. 저장 상태를 확인해 주세요.");
    say("다시 시작하는 중…");
    if (!(await update.install())) throw new Error("업데이트를 설치하지 못했어요.");
  })().finally(() => {
    if (activeInstallPromise === task) activeInstallPromise = null;
  });
  activeInstallPromise = task;
  return { promise: task, joined: false };
}

export function appUpdateMenuLabel(): string {
  const state = latest?.state;
  if (!state) return "업데이트 확인";
  switch (state.kind) {
    case "ready": return `v${shortVersion(state.version)} 업데이트 · 다시 시작`;
    case "available": return `새 버전 v${shortVersion(state.version)} 내려받기`;
    case "downloading": return state.percent != null ? `업데이트 받는 중 (${Math.round(state.percent)}%)…` : "업데이트 받는 중…";
    case "checking": return "업데이트 확인 중…";
    default: return "업데이트 확인";
  }
}

/** 메뉴·⌘K 등에서 수동으로 업데이트를 확인하거나 준비된 업데이트를 바로 실행한다. */
export async function triggerAppUpdateCheck(options: {
  readonly beforeRestart?: AppUpdateBeforeRestart;
} = {}): Promise<void> {
  const update = bridge();
  if (!update) {
    toast("웹 버전은 새로고침하면 최신 버전으로 열려요.", "ok");
    return;
  }
  watch(update);
  // 초기 status 조회 전에도 클릭 즉시 반응이 보이게 한다.
  if (!latest) {
    toast("업데이트를 확인하고 있어요…", { kind: "ok", key: UPDATE_CHECK_TOAST_KEY, durationMs: 15_000 });
  }
  const current = latest ?? await update.status().catch(() => null);
  if (current) publish(current);
  const state = current?.state;
  if (state?.kind === "downloading") {
    dismissToastsByKey(UPDATE_CHECK_TOAST_KEY);
    if (activeDialogOpener?.()) return;
    toast(`v${shortVersion(state.version)} 을 내려받고 있어요.`, "ok");
    return;
  }
  if (state?.kind === "checking") {
    toast("이미 업데이트를 확인하고 있어요.", { kind: "ok", key: UPDATE_CHECK_TOAST_KEY, durationMs: 15_000 });
    return;
  }
  toast("업데이트를 확인하고 있어요…", { kind: "ok", key: UPDATE_CHECK_TOAST_KEY, durationMs: 15_000 });
  try {
    // 이미 ready/available 상태라도 그사이 더 새 버전이 나왔을 수 있으므로 먼저 최신 판 여부를 확인한다.
    const next = await update.check();
    dismissToastsByKey(UPDATE_CHECK_TOAST_KEY);
    publish(next);
    switch (next.state.kind) {
      case "up-to-date":
        toast(`최신 버전이에요 (v${shortVersion(next.currentVersion)})`, "ok");
        break;
      case "downloading":
        if (!activeDialogOpener?.()) {
          toast(`새 버전 v${shortVersion(next.state.version)} 을 내려받고 있어요.`, "ok");
        }
        break;
      case "ready":
        if (activeDialogOpener?.()) return;
        if (state?.kind === "ready") {
          const { promise, joined } = runInstall(update, options.beforeRestart, (text) => toast(text, "ok"));
          try {
            await promise;
          } catch (error) {
            if (!joined) toast(error instanceof Error ? error.message : String(error), "error");
          }
          return;
        }
        toast(`v${shortVersion(next.state.version)} 준비됨 · 오른쪽 상단 녹색 아이콘을 눌러 다시 시작할 수 있어요.`, "ok");
        break;
      case "available":
        if (activeDialogOpener?.()) return;
        if (state?.kind === "available") {
          if (next.state.canAutoDownload && update.download) {
            void update.download().then(publish, () => {});
            return;
          }
          await update.openDownload();
          return;
        }
        toast(`새 버전 v${shortVersion(next.state.version)} 이 있어요. 오른쪽 상단 녹색 아이콘에서 내려받으세요.`, "ok");
        break;
      case "error":
        toast(next.state.message, "error");
        break;
      default:
        break;
    }
  } catch (error) {
    dismissToastsByKey(UPDATE_CHECK_TOAST_KEY);
    toast(error instanceof Error ? error.message : "업데이트를 확인하지 못했어요.", "error");
  }
}

const SVG_NS = "http://www.w3.org/2000/svg";
const UPDATE_BADGE_BG = "color-mix(in srgb, var(--success, #18764F) 65%, var(--success-indicator, #34C759))";

function buildUpdateIconSvg(kind: AppUpdateIndicatorView["kind"] | "check", sizePx = 16): SVGSVGElement {
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("viewBox", "0 0 16 16");
  svg.setAttribute("fill", "none");
  svg.setAttribute("stroke", "currentColor");
  svg.setAttribute("stroke-width", "1.9");
  svg.setAttribute("stroke-linecap", "round");
  svg.setAttribute("stroke-linejoin", "round");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  Object.assign(svg.style, {
    display: "block",
    width: `${sizePx}px`,
    height: `${sizePx}px`,
    pointerEvents: "none",
  });
  const paths = kind === "check"
    ? ["M3.5 8.5 6.6 11.6 12.6 4.8"]
    : kind === "ready"
      ? ["M8 11.2V3.3", "M4.6 6.7 8 3.3l3.4 3.4", "M3.8 13h8.4"]
      : ["M8 3v7.2", "M4.6 6.8 8 10.2l3.4-3.4", "M3.8 13h8.4"];
  for (const d of paths) {
    const path = document.createElementNS(SVG_NS, "path");
    path.setAttribute("d", d);
    svg.append(path);
  }
  return svg;
}

const FOCUSABLE_SELECTOR = 'button:not(:disabled), a[href], input:not(:disabled), select:not(:disabled), textarea:not(:disabled), [tabindex]:not([tabindex="-1"])';

function trapModalTabKey(backdrop: HTMLElement, dialogBox: HTMLElement): () => void {
  const onKeyDown = (event: KeyboardEvent): void => {
    if (event.key !== "Tab" || !isTopModal(backdrop)) return;
    const focusables = Array.from(dialogBox.querySelectorAll<HTMLElement>(FOCUSABLE_SELECTOR))
      .filter((el) => !el.hidden && el.style.display !== "none");
    if (focusables.length === 0) {
      event.preventDefault();
      return;
    }
    const first = focusables[0]!;
    const last = focusables[focusables.length - 1]!;
    const active = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    if (event.shiftKey) {
      if (!active || active === first || !dialogBox.contains(active)) {
        event.preventDefault();
        last.focus();
      }
    } else if (!active || active === last || !dialogBox.contains(active)) {
      event.preventDefault();
      first.focus();
    }
  };
  document.addEventListener("keydown", onKeyDown, true);
  return () => document.removeEventListener("keydown", onKeyDown, true);
}

function buildChipProgressRingSvg(percent: number | null): SVGSVGElement {
  ensureUpdateMotionStyles();
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("viewBox", "0 0 28 28");
  svg.setAttribute("fill", "none");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  Object.assign(svg.style, {
    position: "absolute",
    inset: "0",
    width: "28px",
    height: "28px",
    pointerEvents: "none",
    transform: "rotate(-90deg)",
  });
  const r = 12;
  const circumference = 2 * Math.PI * r;
  const track = document.createElementNS(SVG_NS, "circle");
  track.setAttribute("cx", "14");
  track.setAttribute("cy", "14");
  track.setAttribute("r", String(r));
  track.setAttribute("stroke", "var(--success-muted, rgba(24, 118, 79, 0.22))");
  track.setAttribute("stroke-width", "2.4");

  const arc = document.createElementNS(SVG_NS, "circle");
  arc.setAttribute("cx", "14");
  arc.setAttribute("cy", "14");
  arc.setAttribute("r", String(r));
  arc.setAttribute("stroke", UPDATE_BADGE_BG);
  arc.setAttribute("stroke-width", "2.4");
  arc.setAttribute("stroke-linecap", "round");
  arc.setAttribute("stroke-dasharray", circumference.toFixed(2));
  if (percent === null) {
    arc.setAttribute("stroke-dashoffset", (circumference * 0.72).toFixed(2));
    svg.setAttribute("data-update-spinner", "1");
    svg.style.transform = "";
  } else {
    const clamped = Math.max(4, Math.min(100, percent));
    arc.setAttribute("stroke-dashoffset", (circumference * (1 - clamped / 100)).toFixed(2));
    arc.style.transition = "stroke-dashoffset 180ms ease";
  }
  svg.append(track, arc);
  return svg;
}

const NOTE_BADGE_STYLES: Record<"feat" | "fix" | "perf" | "ai" | "default", { bg: string; color: string }> = {
  feat: { bg: "var(--success-muted, rgba(24, 118, 79, 0.14))", color: "var(--success, #18764F)" },
  fix: { bg: "var(--warning-muted, rgba(138, 94, 0, 0.14))", color: "var(--warning, #7A5300)" },
  perf: { bg: "color-mix(in srgb, var(--accent, #1F6FC5) 14%, transparent)", color: "var(--accent, #1F6FC5)" },
  ai: { bg: "color-mix(in srgb, #7c3aed 15%, transparent)", color: "#7c3aed" },
  default: { bg: "var(--bg-inset, rgba(127, 127, 127, 0.14))", color: "var(--text-2, inherit)" },
};

function buildUpdateNoteListItem(line: string): HTMLLIElement {
  const item = document.createElement("li");
  // 여러 버전이 밀렸을 때 버전마다 앞서는 제목 줄(`## v0.425`) — 점 없이 굵게, 둘째 버전부터는 위를 띄운다.
  if (isReleaseNoteHeading(line)) {
    item.textContent = releaseNoteHeadingText(line);
    item.dataset.testid = "app-update-note-heading";
    item.dataset.noteHeading = "1";
    Object.assign(item.style, {
      fontSize: "12.5px",
      fontWeight: "700",
      fontFamily: "var(--font-mono, monospace)",
      letterSpacing: "0.02em",
      color: "var(--text-2, inherit)",
      marginTop: "6px",
      paddingTop: "4px",
      borderTop: "1px solid var(--border-subtle, rgba(127, 127, 127, 0.12))",
    });
    return item;
  }
  Object.assign(item.style, {
    display: "flex",
    alignItems: "flex-start",
    gap: "9px",
    fontSize: "14px",
    lineHeight: "1.55",
    color: "var(--text-1, inherit)",
    wordBreak: "keep-all",
  });
  const parsed = parseReleaseNoteCategory(line);
  if (parsed.badge) {
    const tone = NOTE_BADGE_STYLES[parsed.tone];
    const pill = document.createElement("span");
    pill.textContent = parsed.badge;
    Object.assign(pill.style, {
      flex: "0 0 auto",
      marginTop: "2px",
      padding: "1px 6px",
      borderRadius: "4px",
      fontSize: "11px",
      fontWeight: "700",
      lineHeight: "1.45",
      background: tone.bg,
      color: tone.color,
    });
    const textSpan = document.createElement("span");
    textSpan.textContent = parsed.text;
    item.append(pill, textSpan);
    return item;
  }
  const dot = document.createElement("span");
  dot.setAttribute("aria-hidden", "true");
  Object.assign(dot.style, {
    width: "6px",
    height: "6px",
    borderRadius: "var(--radius-pill, 999px)",
    background: UPDATE_BADGE_BG,
    marginTop: "8px",
    flex: "0 0 auto",
  });
  const textSpan = document.createElement("span");
  textSpan.textContent = parsed.text;
  item.append(dot, textSpan);
  return item;
}

export function renderAppUpdateChip(options: AppUpdateChipOptions): { readonly element: HTMLButtonElement; dispose(): void } | null {
  const updateBridge = bridge();
  if (!updateBridge) return null;
  const update: OprnUpdateBridge = updateBridge;
  const button = document.createElement("button");
  button.type = "button";
  if (options.className) button.className = options.className;
  button.dataset.testid = "app-update-chip";
  button.dataset.delayedTooltipAttached = "1";
  button.setAttribute("aria-haspopup", "dialog");
  button.setAttribute("aria-expanded", "false");
  button.hidden = true;
  Object.assign(button.style, {
    display: "none",
    alignItems: "center",
    justifyContent: "center",
    flex: "0 0 auto",
    width: "36px",
    minWidth: "36px",
    height: "36px",
    minHeight: "36px",
    padding: "0",
    margin: "0",
    border: "0",
    borderRadius: "var(--radius-2, 6px)",
    ...(options.className ? {} : { background: "transparent" }),
    cursor: "pointer",
    position: "relative",
    boxSizing: "border-box",
  });
  button.style.setProperty("-webkit-app-region", "no-drag");

  const badge = document.createElement("span");
  badge.setAttribute("aria-hidden", "true");
  Object.assign(badge.style, {
    position: "relative",
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    width: "28px",
    height: "28px",
    borderRadius: "var(--radius-pill, 999px)",
    boxSizing: "border-box",
    transition: "transform var(--transition-fast, 120ms ease), box-shadow var(--transition-fast, 120ms ease), opacity var(--transition-fast, 120ms ease)",
    pointerEvents: "none",
  });
  button.append(badge);

  let busy = false;
  let busyStatusText = "";
  let hovered = false;
  let activeWorkCount = 0;
  let scheduledAfterWork = false;
  let unsubscribeWork: (() => void) | null = null;
  let snoozeTimer: ReturnType<typeof setTimeout> | null = null;
  let currentView: AppUpdateIndicatorView | null = null;
  let currentStatus: AppUpdateStatus | null = null;
  let currentTooltip = "";
  let renderedIconKey: string | null = null;
  type DialogRefs = {
    readonly backdrop: HTMLDivElement;
    readonly box: HTMLDivElement;
    readonly headIcon: HTMLSpanElement;
    readonly title: HTMLDivElement;
    readonly sub: HTMLSpanElement;
    readonly closeBtn: HTMLButtonElement;
    readonly stepperSteps: readonly [HTMLSpanElement, HTMLSpanElement, HTMLSpanElement];
    readonly progSection: HTMLDivElement;
    readonly progFill: HTMLDivElement;
    readonly progPct: HTMLSpanElement;
    readonly progMetaRow: HTMLDivElement;
    readonly progMetaText: HTMLSpanElement;
    readonly progDeltaBadge: HTMLSpanElement;
    readonly notesList: HTMLUListElement;
    readonly notesEmpty: HTMLParagraphElement;
    readonly notesOmitted: HTMLParagraphElement;
    readonly releaseLink: HTMLButtonElement;
    readonly workNotice: HTMLDivElement;
    readonly workNoticeTitle: HTMLDivElement;
    readonly workNoticeDesc: HTMLDivElement;
    readonly statusLine: HTMLDivElement;
    readonly statusLineText: HTMLSpanElement;
    readonly hint: HTMLSpanElement;
    readonly snoozeBtn: HTMLButtonElement;
    readonly laterBtn: HTMLButtonElement;
    readonly waitBtn: HTMLButtonElement;
    readonly primaryBtn: HTMLButtonElement;
    readonly disposeFocusTrap: () => void;
    iconKind: AppUpdateIndicatorView["kind"] | null;
    notesKey: string | null;
  };
  let dialog: DialogRefs | null = null;

  const refreshTooltip = (): void => {
    if (!currentView) return;
    if (scheduledAfterWork) {
      const tip = activeWorkCount > 0
        ? `조수 작업(${activeWorkCount}건)이 끝나면 자동 업데이트 예약됨 · 눌러서 취소하거나 강제로 바로 실행할 수 있어요.`
        : "작업이 끝나면 자동 업데이트를 시작해요.";
      currentTooltip = tip;
      button.title = tip;
      button.setAttribute("aria-label", `v${currentView.version} 작업 완료 후 업데이트 예약됨`);
      return;
    }
    currentTooltip = currentView.tooltip;
    button.title = currentView.tooltip;
    button.setAttribute("aria-label", currentView.label);
  };

  const syncWorkSubscription = (): void => {
    const work = options.assistantWork;
    const needed = Boolean(work) && (dialog !== null || scheduledAfterWork);
    if (!needed) {
      unsubscribeWork?.();
      unsubscribeWork = null;
      return;
    }
    if (unsubscribeWork || !work) return;
    unsubscribeWork = work.subscribe((count) => {
      activeWorkCount = count;
      if (scheduledAfterWork && count === 0 && !busy && currentView?.action === "install") {
        scheduledAfterWork = false;
        syncWorkSubscription();
        startInstallFromDialog("wait");
        return;
      }
      refreshTooltip();
      if (dialog) syncDialogContents();
    });
  };

  const cancelScheduledAfterWork = (): void => {
    if (!scheduledAfterWork) return;
    scheduledAfterWork = false;
    syncWorkSubscription();
    refreshTooltip();
    toast("자동 업데이트 예약을 취소했어요.", "ok");
    if (dialog) syncDialogContents();
  };

  const scheduleAfterWorkFromDialog = (): void => {
    if (busy || currentView?.action !== "install") return;
    const count = options.assistantWork?.activeCount() ?? 0;
    activeWorkCount = count;
    if (count === 0) {
      startInstallFromDialog("wait");
      return;
    }
    scheduledAfterWork = true;
    syncWorkSubscription();
    refreshTooltip();
    closeDialog(true);
    toast("하던 작업이 끝나면 자동으로 저장하고 업데이트할게요.", "ok");
  };

  const syncBadgeStyle = (): void => {
    if (!currentView) return;
    if (currentView.kind === "downloading") {
      badge.style.background = "var(--success-muted, rgba(24, 118, 79, 0.13))";
      badge.style.border = "0";
      badge.style.color = UPDATE_BADGE_BG;
      badge.style.boxShadow = hovered
        ? "0 0 0 3px var(--success-muted, rgba(24, 118, 79, 0.13))"
        : "none";
    } else {
      badge.style.background = UPDATE_BADGE_BG;
      badge.style.border = "0";
      badge.style.color = "var(--on-accent, #ffffff)";
      badge.style.boxShadow = hovered
        ? "0 0 0 4px var(--success-muted, rgba(24, 118, 79, 0.13))"
        : "0 0 0 2px var(--success-muted, rgba(24, 118, 79, 0.13))";
    }
    badge.style.transform = hovered && !busy ? "scale(1.06)" : "";
    badge.style.opacity = busy ? "0.65" : "";
  };

  const setHovered = (next: boolean): void => {
    hovered = next;
    syncBadgeStyle();
  };
  button.addEventListener("pointerenter", () => setHovered(true));
  button.addEventListener("pointerleave", () => setHovered(false));
  button.addEventListener("focus", () => setHovered(true));
  button.addEventListener("blur", () => setHovered(false));

  const disposeTooltip = attachDelayedTooltip(button, {
    get label() { return currentTooltip; },
  });

  function registerDialogModal(backdrop: HTMLElement): void {
    registerModal(backdrop, () => {
      if (busy) {
        if (dialog?.backdrop === backdrop && backdrop.isConnected) registerDialogModal(backdrop);
        return;
      }
      closeDialog(true);
    });
  }

  function closeDialog(restoreFocus = false): void {
    if (!dialog) return;
    const current = dialog;
    const hadFocusInside = current.backdrop.contains(document.activeElement);
    dialog = null;
    current.disposeFocusTrap();
    unregisterModal(current.backdrop);
    current.backdrop.remove();
    button.setAttribute("aria-expanded", "false");
    syncWorkSubscription();
    if ((restoreFocus || hadFocusInside) && button.isConnected && !button.hidden) {
      button.focus();
    }
  }

  const startInstallFromDialog = (mode: AppUpdateRestartMode = "wait"): void => {
    if (busy || currentView?.action !== "install") return;
    scheduledAfterWork = false;
    syncWorkSubscription();
    busy = true;
    busyStatusText = mode === "force" ? "진행 중인 작업을 중단하고 저장 중…" : "저장하고 다시 시작하는 중…";
    button.disabled = true;
    syncBadgeStyle();
    if (dialog) syncDialogContents();
    else toast(busyStatusText, "ok");
    const say = (text: string): void => {
      busyStatusText = text;
      currentTooltip = text;
      button.title = text;
      button.setAttribute("aria-label", text);
      if (dialog) syncDialogContents();
      else toast(text, "ok");
    };
    const { promise, joined } = runInstall(update, options.beforeRestart, say, { mode });
    void promise.catch((error: unknown) => {
      busy = false;
      busyStatusText = "";
      button.disabled = false;
      if (latest) paint(latest);
      else {
        syncBadgeStyle();
        if (dialog) syncDialogContents();
      }
      if (!joined) toast(error instanceof Error ? error.message : String(error), "error");
    });
  };

  function syncDialogContents(): void {
    if (!dialog || !currentView) return;
    const refs = dialog;
    const view = currentView;
    const currentVer = currentStatus?.currentVersion ? shortVersion(currentStatus.currentVersion) : null;
    const isDownloading = view.kind === "downloading";
    const isReady = view.kind === "ready";
    const hasWork = isReady && activeWorkCount > 0;

    if (refs.iconKind !== view.kind) {
      refs.headIcon.replaceChildren(buildUpdateIconSvg(view.kind, 22));
      refs.iconKind = view.kind;
    }
    if (isDownloading) {
      refs.headIcon.style.background = "var(--success-muted, rgba(24, 118, 79, 0.13))";
      refs.headIcon.style.border = `2px solid ${UPDATE_BADGE_BG}`;
      refs.headIcon.style.color = UPDATE_BADGE_BG;
    } else {
      refs.headIcon.style.background = UPDATE_BADGE_BG;
      refs.headIcon.style.border = "0";
      refs.headIcon.style.color = "var(--on-accent, #ffffff)";
    }
    refs.title.textContent = isDownloading
      ? `v${view.version} 내려받는 중`
      : `v${view.version} 업데이트`;
    const isMultiVersion = (view.versionCount ?? 0) > 1;
    refs.sub.style.display = currentVer || isMultiVersion ? "inline-flex" : "none";
    refs.sub.textContent = currentVer || isMultiVersion
      ? appUpdateVersionJumpLabel({
          currentVersion: currentStatus?.currentVersion,
          targetVersion: view.version,
          versionCount: view.versionCount,
          moreThanFetched: view.moreThanFetched,
        })
      : "";

    refs.closeBtn.disabled = busy;
    refs.closeBtn.style.cursor = busy ? "default" : "pointer";
    refs.closeBtn.style.opacity = busy ? "0.45" : "";

    // 3단계 진행 스테퍼: 0=확인 완료, 1=내려받기, 2=재시작 적용
    const activeStep = isReady ? 2 : isDownloading ? 1 : 0;
    const stepLabels = ["1. 새 버전 확인", "2. 내려받기", "3. 재시작 적용"] as const;
    refs.stepperSteps.forEach((stepEl, index) => {
      const done = index < activeStep || (isReady && index < 2);
      const active = index === activeStep;
      stepEl.textContent = done ? `✓ ${stepLabels[index].slice(3)}` : stepLabels[index];
      stepEl.style.color = active
        ? "var(--success, #18764F)"
        : done
          ? "var(--text-1, inherit)"
          : "var(--text-3, inherit)";
      stepEl.style.fontWeight = active || done ? "700" : "500";
      stepEl.style.background = active
        ? "var(--success-muted, rgba(24, 118, 79, 0.14))"
        : "transparent";
      stepEl.style.borderColor = active
        ? "color-mix(in srgb, var(--success, #18764F) 38%, transparent)"
        : "var(--border-subtle, rgba(127, 127, 127, 0.16))";
    });

    refs.progSection.style.display = isDownloading ? "flex" : "none";
    if (isDownloading) {
      if (view.percent !== null) {
        delete refs.progFill.dataset.updateIndeterminate;
        refs.progFill.style.width = `${view.percent}%`;
        refs.progPct.textContent = `${view.percent}%`;
      } else {
        ensureUpdateMotionStyles();
        refs.progFill.dataset.updateIndeterminate = "1";
        refs.progFill.style.width = "38%";
        refs.progPct.textContent = "준비 중…";
      }
      if (view.progressMeta || view.isDelta) {
        refs.progMetaRow.style.display = "flex";
        refs.progMetaText.textContent = view.progressMeta ?? "변경된 블록을 계산하고 있어요…";
        refs.progDeltaBadge.style.display = view.isDelta ? "inline-flex" : "none";
      } else {
        refs.progMetaRow.style.display = "none";
        refs.progMetaText.textContent = "";
        refs.progDeltaBadge.style.display = "none";
      }
    } else {
      delete refs.progFill.dataset.updateIndeterminate;
      refs.progMetaRow.style.display = "none";
    }

    // 변경 사항 목록은 내용이 바뀔 때만 갱신해 스크롤 위치와 포커스를 지킨다.
    const nextNotesKey = view.notes.join("\n");
    if (refs.notesKey !== nextNotesKey) {
      refs.notesKey = nextNotesKey;
      const prevScrollTop = refs.notesList.scrollTop;
      if (view.notes.length > 0) {
        refs.notesList.style.display = "flex";
        refs.notesEmpty.style.display = "none";
        refs.notesList.replaceChildren(...view.notes.map(buildUpdateNoteListItem));
        refs.notesList.scrollTop = prevScrollTop;
      } else {
        refs.notesList.style.display = "none";
        refs.notesList.replaceChildren();
        refs.notesEmpty.style.display = "block";
      }
    }

    if (view.omittedVersionCount > 0 || view.moreThanFetched) {
      refs.notesOmitted.style.display = "block";
      refs.notesOmitted.textContent = view.moreThanFetched && view.omittedVersionCount > 0
        ? `외 ${view.omittedVersionCount}+개 이전 버전의 변경이 함께 반영돼요.`
        : view.moreThanFetched
          ? "더 오래된 이전 버전의 변경까지 모두 함께 반영돼요."
          : `외 ${view.omittedVersionCount}개 이전 버전의 변경이 함께 반영돼요.`;
    } else {
      refs.notesOmitted.style.display = "none";
      refs.notesOmitted.textContent = "";
    }
    refs.releaseLink.textContent = isMultiVersion ? "모든 버전 릴리스 노트 보기 ↗" : "전체 릴리스 노트 보기 ↗";

    // 조수 작업 중 안내 배너 (예약 상태 / 진행 중 선택)
    if (isReady && (hasWork || scheduledAfterWork) && !busy) {
      refs.workNotice.style.display = "flex";
      if (scheduledAfterWork) {
        refs.workNotice.style.background = "var(--success-muted, rgba(24, 118, 79, 0.13))";
        refs.workNotice.style.borderColor = "color-mix(in srgb, var(--success, #18764F) 40%, transparent)";
        refs.workNoticeTitle.style.color = "var(--success, #18764F)";
        refs.workNoticeTitle.textContent = activeWorkCount > 0
          ? `작업 완료 후 자동 업데이트 예약됨 (${activeWorkCount}건 진행 중)`
          : "작업 완료 후 자동 업데이트 예약됨";
        refs.workNoticeDesc.textContent = "진행 중인 작업이 끝나면 자동으로 저장하고 다시 시작해요.";
      } else {
        refs.workNotice.style.background = "var(--warning-muted, rgba(138, 94, 0, 0.13))";
        refs.workNotice.style.borderColor = "color-mix(in srgb, var(--warning, #7A5300) 38%, transparent)";
        refs.workNoticeTitle.style.color = "var(--warning, #7A5300)";
        refs.workNoticeTitle.textContent = `현재 조수가 작업 중이에요 (${activeWorkCount}건 진행 중)`;
        refs.workNoticeDesc.textContent = "하던 작업을 마친 뒤 자동으로 업데이트할까요, 아니면 작업을 멈추고 지금 강제로 업데이트할까요?";
      }
    } else {
      refs.workNotice.style.display = "none";
    }

    refs.statusLine.style.display = busy && busyStatusText ? "inline-flex" : "none";
    refs.statusLineText.textContent = busyStatusText;

    const hasEditorSession = Boolean(options.beforeRestart);
    refs.hint.textContent = isReady && !hasWork && !scheduledAfterWork
      ? hasEditorSession
        ? "재시작 후 작업하던 프로젝트가 자동으로 다시 열려요"
        : isMultiVersion
          ? "한 번의 재시작으로 밀린 버전이 모두 적용돼요"
          : currentStatus?.installOnQuit === false
            ? "원할 때 지금 업데이트를 눌러 적용하세요"
            : "앱을 끌 때도 자동으로 적용돼요"
      : view.cancelled
        ? "다운로드가 취소됐어요. 원할 때 다시 내려받을 수 있어요."
        : "";

    const showSnoozeBtn = !busy && !isDownloading && !scheduledAfterWork && Boolean(update.setPrefs);
    refs.snoozeBtn.style.display = showSnoozeBtn ? "inline-flex" : "none";
    refs.snoozeBtn.disabled = busy;

    const canCancelDownload = isDownloading && Boolean(update.cancel);
    refs.laterBtn.textContent = scheduledAfterWork
      ? "예약 취소"
      : canCancelDownload
        ? "다운로드 취소"
        : isReady
          ? "나중에"
          : "닫기";
    refs.laterBtn.dataset.testid = scheduledAfterWork
      ? "app-update-cancel-wait"
      : canCancelDownload
        ? "app-update-cancel-download"
        : "app-update-later";
    refs.laterBtn.disabled = busy;
    refs.laterBtn.style.cursor = busy ? "default" : "pointer";
    refs.laterBtn.style.opacity = busy ? "0.5" : "";

    const showWaitBtn = isReady && hasWork && !scheduledAfterWork;
    refs.waitBtn.style.display = showWaitBtn ? "inline-flex" : "none";
    refs.waitBtn.disabled = busy;
    refs.waitBtn.style.cursor = busy ? "default" : "pointer";
    refs.waitBtn.style.opacity = busy ? "0.55" : "";

    refs.primaryBtn.disabled = busy || isDownloading;
    refs.primaryBtn.dataset.testid = isReady && (hasWork || scheduledAfterWork)
      ? "app-update-force-action"
      : "app-update-popover-action";
    const primaryLabel = busy
      ? "업데이트 중…"
      : isReady
        ? (hasWork || scheduledAfterWork ? "지금 강제로 업데이트" : "지금 업데이트")
        : view.kind === "available"
          ? (view.cancelled ? "다시 내려받기" : view.canAutoDownload ? "지금 내려받기" : "새 버전 내려받기")
          : view.percent !== null ? `내려받는 중 ${view.percent}%` : "다운로드 준비 중…";
    if (busy || (isDownloading && view.percent === null)) {
      refs.primaryBtn.replaceChildren(buildSpinnerSvg(14), document.createTextNode(primaryLabel));
    } else {
      refs.primaryBtn.textContent = primaryLabel;
    }
    refs.primaryBtn.style.background = isDownloading ? "var(--bg-inset, rgba(127, 127, 127, 0.2))" : UPDATE_BADGE_BG;
    refs.primaryBtn.style.color = isDownloading ? "var(--text-3, inherit)" : "var(--on-accent, #ffffff)";
    refs.primaryBtn.style.cursor = busy || isDownloading ? "default" : "pointer";
    refs.primaryBtn.style.opacity = busy ? "0.65" : "";
  }

  function openDialog(): void {
    if (!currentView || dialog) return;
    hideDelayedTooltip();

    const backdrop = document.createElement("div");
    backdrop.dataset.testid = "app-update-backdrop";
    Object.assign(backdrop.style, {
      position: "fixed",
      inset: "0",
      zIndex: "var(--z-app-modal, 2600)",
      display: "grid",
      placeItems: "center",
      padding: "24px",
      background: "var(--bg-scrim, rgba(15, 15, 15, 0.45))",
      backdropFilter: "blur(2px)",
      boxSizing: "border-box",
    });
    backdrop.style.setProperty("-webkit-app-region", "no-drag");
    backdrop.addEventListener("pointerdown", (event) => {
      if (event.target === backdrop && !busy && isTopModal(backdrop)) closeDialog(true);
    });

    const box = document.createElement("div");
    box.dataset.testid = "app-update-popover";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-modal", "true");
    box.setAttribute("aria-label", "새 버전 업데이트");
    Object.assign(box.style, {
      width: "min(560px, calc(100vw - 48px))",
      maxHeight: "min(640px, calc(100vh - 64px))",
      display: "flex",
      flexDirection: "column",
      padding: "24px 28px",
      borderRadius: "var(--radius-4, 14px)",
      border: "1px solid var(--border-default, rgba(55, 53, 47, 0.16))",
      background: "var(--bg-overlay, #ffffff)",
      color: "var(--text-1, #1F1F1E)",
      boxShadow: "var(--shadow-modal, 0 8px 24px rgba(15, 15, 15, 0.12), 0 24px 64px rgba(15, 15, 15, 0.18))",
      font: "400 14.5px/1.55 var(--font-ui, system-ui, sans-serif)",
      textAlign: "left",
      boxSizing: "border-box",
      overflow: "hidden",
    });
    box.style.setProperty("-webkit-app-region", "no-drag");

    // 머리줄
    const head = document.createElement("div");
    Object.assign(head.style, {
      display: "flex",
      alignItems: "flex-start",
      justifyContent: "space-between",
      gap: "14px",
      marginBottom: "18px",
      flex: "0 0 auto",
    });
    const headLeft = document.createElement("div");
    Object.assign(headLeft.style, { display: "flex", alignItems: "center", gap: "14px", minWidth: "0" });

    const headIcon = document.createElement("span");
    headIcon.setAttribute("aria-hidden", "true");
    Object.assign(headIcon.style, {
      display: "inline-flex",
      alignItems: "center",
      justifyContent: "center",
      width: "42px",
      height: "42px",
      borderRadius: "var(--radius-pill, 999px)",
      flex: "0 0 auto",
      boxSizing: "border-box",
    });

    const titleWrap = document.createElement("div");
    Object.assign(titleWrap.style, { minWidth: "0", display: "flex", flexDirection: "column", gap: "5px" });
    const title = document.createElement("div");
    Object.assign(title.style, {
      fontSize: "19px",
      fontWeight: "700",
      lineHeight: "1.25",
      letterSpacing: "-0.01em",
      color: "var(--text-1, inherit)",
    });
    const sub = document.createElement("span");
    Object.assign(sub.style, {
      alignSelf: "flex-start",
      padding: "2px 9px",
      borderRadius: "var(--radius-pill, 999px)",
      background: "var(--bg-inset, rgba(127, 127, 127, 0.12))",
      color: "var(--text-2, inherit)",
      fontFamily: "var(--font-mono, monospace)",
      fontSize: "12.5px",
      fontWeight: "500",
      lineHeight: "1.35",
    });
    titleWrap.append(title, sub);
    headLeft.append(headIcon, titleWrap);

    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.dataset.testid = "app-update-popover-close";
    closeBtn.setAttribute("aria-label", "닫기");
    closeBtn.textContent = "×";
    Object.assign(closeBtn.style, {
      width: "34px",
      height: "34px",
      padding: "0",
      border: "0",
      borderRadius: "var(--radius-2, 6px)",
      background: "transparent",
      color: "var(--text-3, inherit)",
      fontSize: "22px",
      lineHeight: "1",
      cursor: "pointer",
      flex: "0 0 auto",
      display: "inline-flex",
      alignItems: "center",
      justifyContent: "center",
    });
    closeBtn.addEventListener("click", () => { if (!busy) closeDialog(true); });
    head.append(headLeft, closeBtn);

    // 3단계 진행 스테퍼
    const stepper = document.createElement("div");
    stepper.dataset.testid = "app-update-stepper";
    Object.assign(stepper.style, {
      display: "grid",
      gridTemplateColumns: "repeat(3, minmax(0, 1fr))",
      gap: "6px",
      marginBottom: "14px",
      flex: "0 0 auto",
    });
    const makeStepPill = (text: string): HTMLSpanElement => {
      const pill = document.createElement("span");
      pill.textContent = text;
      Object.assign(pill.style, {
        display: "inline-flex",
        alignItems: "center",
        justifyContent: "center",
        padding: "5px 8px",
        borderRadius: "var(--radius-2, 6px)",
        border: "1px solid var(--border-subtle, rgba(127, 127, 127, 0.16))",
        fontSize: "12px",
        fontWeight: "600",
        lineHeight: "1.2",
        whiteSpace: "nowrap",
        overflow: "hidden",
        textOverflow: "ellipsis",
      });
      return pill;
    };
    const stepperSteps: readonly [HTMLSpanElement, HTMLSpanElement, HTMLSpanElement] = [
      makeStepPill("1. 새 버전 확인"),
      makeStepPill("2. 내려받기"),
      makeStepPill("3. 재시작 적용"),
    ];
    stepper.append(...stepperSteps);

    // 다운로드 진행 영역(막대 + 전송량·속도·ETA + 차등 배지)
    const progSection = document.createElement("div");
    Object.assign(progSection.style, {
      display: "none",
      flexDirection: "column",
      gap: "6px",
      marginBottom: "16px",
      flex: "0 0 auto",
    });
    const progWrap = document.createElement("div");
    Object.assign(progWrap.style, { display: "flex", alignItems: "center", gap: "12px" });
    const track = document.createElement("div");
    Object.assign(track.style, {
      flex: "1 1 auto",
      height: "8px",
      borderRadius: "var(--radius-pill, 999px)",
      background: "var(--bg-inset, rgba(127, 127, 127, 0.2))",
      overflow: "hidden",
    });
    const progFill = document.createElement("div");
    Object.assign(progFill.style, {
      width: "0%",
      height: "100%",
      borderRadius: "var(--radius-pill, 999px)",
      background: UPDATE_BADGE_BG,
      transition: "width var(--transition-med, 160ms ease)",
    });
    track.append(progFill);
    const progPct = document.createElement("span");
    Object.assign(progPct.style, {
      fontSize: "13.5px",
      fontWeight: "600",
      fontFamily: "var(--font-mono, monospace)",
      color: "var(--text-2, inherit)",
      flex: "0 0 auto",
    });
    progWrap.append(track, progPct);

    const progMetaRow = document.createElement("div");
    progMetaRow.dataset.testid = "app-update-progress-meta";
    Object.assign(progMetaRow.style, {
      display: "none",
      alignItems: "center",
      justifyContent: "space-between",
      gap: "8px",
      flexWrap: "wrap",
    });
    const progMetaText = document.createElement("span");
    Object.assign(progMetaText.style, {
      fontSize: "12px",
      fontFamily: "var(--font-mono, monospace)",
      color: "var(--text-2, inherit)",
    });
    const progDeltaBadge = document.createElement("span");
    progDeltaBadge.dataset.testid = "app-update-delta-badge";
    progDeltaBadge.textContent = "⚡ 빠른 차등 패치";
    Object.assign(progDeltaBadge.style, {
      display: "none",
      alignItems: "center",
      padding: "2px 8px",
      borderRadius: "var(--radius-pill, 999px)",
      background: "var(--success-muted, rgba(24, 118, 79, 0.14))",
      color: "var(--success, #18764F)",
      fontSize: "11.5px",
      fontWeight: "700",
    });
    progMetaRow.append(progMetaText, progDeltaBadge);
    progSection.append(progWrap, progMetaRow);

    // 변경 내역 영역
    const bodyBox = document.createElement("div");
    Object.assign(bodyBox.style, {
      flex: "1 1 auto",
      minHeight: "120px",
      display: "flex",
      flexDirection: "column",
      padding: "16px 18px",
      borderRadius: "var(--radius-3, 10px)",
      background: "var(--bg-surface, rgba(127, 127, 127, 0.06))",
      border: "1px solid var(--border-subtle, rgba(127, 127, 127, 0.14))",
      marginBottom: "18px",
      overflow: "hidden",
    });
    const notesHead = document.createElement("div");
    notesHead.textContent = "주요 변경 사항";
    Object.assign(notesHead.style, {
      fontSize: "13.5px",
      fontWeight: "600",
      color: "var(--text-2, inherit)",
      marginBottom: "10px",
      flex: "0 0 auto",
    });
    const notesList = document.createElement("ul");
    notesList.dataset.testid = "app-update-popover-notes";
    Object.assign(notesList.style, {
      margin: "0",
      padding: "0 4px 0 0",
      listStyle: "none",
      display: "none",
      flexDirection: "column",
      gap: "10px",
      flex: "1 1 auto",
      maxHeight: "300px",
      overflowY: "auto",
    });
    const notesEmpty = document.createElement("p");
    notesEmpty.dataset.testid = "app-update-popover-empty";
    notesEmpty.textContent = "요약된 변경 내역이 없어요. 아래 링크에서 전체 릴리스 노트를 확인할 수 있어요.";
    Object.assign(notesEmpty.style, {
      margin: "0",
      display: "none",
      fontSize: "14px",
      lineHeight: "1.6",
      color: "var(--text-2, inherit)",
    });
    const notesOmitted = document.createElement("p");
    notesOmitted.dataset.testid = "app-update-popover-omitted";
    Object.assign(notesOmitted.style, {
      margin: "10px 0 0",
      display: "none",
      fontSize: "13px",
      lineHeight: "1.45",
      color: "var(--text-3, inherit)",
      flex: "0 0 auto",
    });
    const releaseLink = document.createElement("button");
    releaseLink.type = "button";
    releaseLink.dataset.testid = "app-update-popover-release-link";
    releaseLink.textContent = "전체 릴리스 노트 보기 ↗";
    Object.assign(releaseLink.style, {
      marginTop: "12px",
      padding: "0",
      border: "0",
      background: "transparent",
      color: "var(--accent, #1F6FC5)",
      fontSize: "13.5px",
      fontWeight: "500",
      cursor: "pointer",
      textAlign: "left",
      alignSelf: "flex-start",
      flex: "0 0 auto",
    });
    releaseLink.addEventListener("click", () => {
      if (currentView) window.open(currentView.releaseUrl, "_blank", "noopener");
    });
    bodyBox.append(notesHead, notesList, notesEmpty, notesOmitted, releaseLink);

    const workNotice = document.createElement("div");
    workNotice.dataset.testid = "app-update-work-notice";
    Object.assign(workNotice.style, {
      display: "none",
      flexDirection: "column",
      gap: "4px",
      padding: "12px 14px",
      borderRadius: "var(--radius-3, 10px)",
      border: "1px solid transparent",
      marginBottom: "16px",
      flex: "0 0 auto",
    });
    const workNoticeTitle = document.createElement("div");
    Object.assign(workNoticeTitle.style, {
      fontSize: "13.5px",
      fontWeight: "700",
      lineHeight: "1.35",
    });
    const workNoticeDesc = document.createElement("div");
    Object.assign(workNoticeDesc.style, {
      fontSize: "13px",
      lineHeight: "1.5",
      color: "var(--text-1, inherit)",
      wordBreak: "keep-all",
    });
    workNotice.append(workNoticeTitle, workNoticeDesc);

    const statusLine = document.createElement("div");
    statusLine.dataset.testid = "app-update-status-line";
    Object.assign(statusLine.style, {
      display: "none",
      alignItems: "center",
      gap: "8px",
      fontSize: "13.5px",
      fontWeight: "600",
      color: "var(--success, #18764F)",
      marginBottom: "14px",
      flex: "0 0 auto",
    });
    const statusLineText = document.createElement("span");
    statusLine.append(buildSpinnerSvg(14), statusLineText);

    // 하단 행동 줄
    const foot = document.createElement("div");
    Object.assign(foot.style, {
      display: "flex",
      alignItems: "center",
      justifyContent: "space-between",
      gap: "10px",
      flexWrap: "wrap",
      flex: "0 0 auto",
    });
    const hint = document.createElement("span");
    Object.assign(hint.style, {
      fontSize: "13px",
      color: "var(--text-3, inherit)",
    });
    const actions = document.createElement("div");
    Object.assign(actions.style, { display: "flex", alignItems: "center", gap: "8px", marginLeft: "auto", flexWrap: "wrap" });

    const snoozeBtn = document.createElement("button");
    snoozeBtn.type = "button";
    snoozeBtn.dataset.testid = "app-update-snooze";
    snoozeBtn.textContent = "1시간 숨기기";
    Object.assign(snoozeBtn.style, {
      display: "none",
      alignItems: "center",
      justifyContent: "center",
      height: "40px",
      padding: "0 12px",
      borderRadius: "var(--radius-2, 8px)",
      border: "0",
      background: "transparent",
      color: "var(--text-3, inherit)",
      font: "500 13px/1 var(--font-ui, system-ui, sans-serif)",
      cursor: "pointer",
      whiteSpace: "nowrap",
    });
    snoozeBtn.addEventListener("click", () => {
      if (busy || !update.setPrefs) return;
      const until = Date.now() + APP_UPDATE_SNOOZE_MS;
      closeDialog(true);
      void update.setPrefs({ snoozedUntil: until }).then(publish, () => {});
      toast("1시간 동안 업데이트 알림 아이콘을 숨길게요. 설정이나 메뉴에서 언제든 바로 확인할 수 있어요.", "ok");
    });

    const laterBtn = document.createElement("button");
    laterBtn.type = "button";
    Object.assign(laterBtn.style, {
      height: "40px",
      padding: "0 16px",
      borderRadius: "var(--radius-2, 8px)",
      border: "1px solid var(--border-default, rgba(127, 127, 127, 0.3))",
      background: "transparent",
      color: "var(--text-2, inherit)",
      font: "600 13.5px/1 var(--font-ui, system-ui, sans-serif)",
      cursor: "pointer",
      whiteSpace: "nowrap",
    });
    laterBtn.addEventListener("click", () => {
      if (busy) return;
      if (scheduledAfterWork) {
        cancelScheduledAfterWork();
        return;
      }
      if (currentView?.kind === "downloading" && update.cancel) {
        void update.cancel().then(publish, () => {});
        toast("업데이트 내려받기를 취소했어요.", "ok");
        return;
      }
      closeDialog(true);
    });

    const waitBtn = document.createElement("button");
    waitBtn.type = "button";
    waitBtn.dataset.testid = "app-update-wait-action";
    waitBtn.textContent = "작업 마치고 업데이트";
    Object.assign(waitBtn.style, {
      display: "none",
      alignItems: "center",
      justifyContent: "center",
      height: "40px",
      padding: "0 16px",
      borderRadius: "var(--radius-2, 8px)",
      border: `1.5px solid ${UPDATE_BADGE_BG}`,
      background: "var(--success-muted, rgba(24, 118, 79, 0.13))",
      color: "var(--success, #18764F)",
      font: "600 13.5px/1 var(--font-ui, system-ui, sans-serif)",
      cursor: "pointer",
      whiteSpace: "nowrap",
    });
    waitBtn.addEventListener("click", () => {
      scheduleAfterWorkFromDialog();
    });

    const primaryBtn = document.createElement("button");
    primaryBtn.type = "button";
    primaryBtn.dataset.testid = "app-update-popover-action";
    Object.assign(primaryBtn.style, {
      display: "inline-flex",
      alignItems: "center",
      justifyContent: "center",
      gap: "8px",
      height: "40px",
      padding: "0 18px",
      borderRadius: "var(--radius-2, 8px)",
      border: "0",
      font: "600 13.5px/1 var(--font-ui, system-ui, sans-serif)",
      cursor: "pointer",
      whiteSpace: "nowrap",
    });
    primaryBtn.addEventListener("click", () => {
      if (busy || !currentView) return;
      if (currentView.action === "install") {
        const liveWork = options.assistantWork?.activeCount() ?? 0;
        const alreadyShowingChoice = activeWorkCount > 0 || scheduledAfterWork;
        if (liveWork > 0 && !alreadyShowingChoice) {
          activeWorkCount = liveWork;
          syncDialogContents();
          return;
        }
        startInstallFromDialog(liveWork > 0 || scheduledAfterWork ? "force" : "wait");
        return;
      }
      if (currentView.action === "start-download" && update.download) {
        void update.download().then(publish, () => {});
        return;
      }
      if (currentView.action === "download") {
        closeDialog(true);
        void update.openDownload();
      }
    });
    actions.append(snoozeBtn, laterBtn, waitBtn, primaryBtn);
    foot.append(hint, actions);

    box.append(head, stepper, progSection, bodyBox, workNotice, statusLine, foot);
    backdrop.append(box);
    const disposeFocusTrap = trapModalTabKey(backdrop, box);
    activeWorkCount = options.assistantWork?.activeCount() ?? 0;
    dialog = {
      backdrop,
      box,
      headIcon,
      title,
      sub,
      closeBtn,
      stepperSteps,
      progSection,
      progFill,
      progPct,
      progMetaRow,
      progMetaText,
      progDeltaBadge,
      notesList,
      notesEmpty,
      notesOmitted,
      releaseLink,
      workNotice,
      workNoticeTitle,
      workNoticeDesc,
      statusLine,
      statusLineText,
      hint,
      snoozeBtn,
      laterBtn,
      waitBtn,
      primaryBtn,
      disposeFocusTrap,
      iconKind: null,
      notesKey: null,
    };
    syncDialogContents();
    document.body.append(backdrop);
    button.setAttribute("aria-expanded", "true");
    registerDialogModal(backdrop);
    syncWorkSubscription();
    (primaryBtn.disabled ? closeBtn : primaryBtn).focus();
  }

  const clearSnoozeTimer = (): void => {
    if (snoozeTimer) clearTimeout(snoozeTimer);
    snoozeTimer = null;
  };

  const paint = (status: AppUpdateStatus): void => {
    currentStatus = status;
    clearSnoozeTimer();
    if (busy) {
      if (status.state.kind !== "error") return;
      // setImmediate 로 실행된 quitAndInstall 이 비동기 오류 이벤트로 실패하면 잠금을 풀고 오류를 알린다.
      busy = false;
      busyStatusText = "";
      button.disabled = false;
      toast(status.state.message, "error");
    }
    const view = appUpdateIndicatorView(status.state);
    currentView = view;
    const snoozed = view !== null && view.kind !== "downloading" && !scheduledAfterWork && isUpdateSnoozed(status.snoozedUntil);
    if (snoozed && typeof status.snoozedUntil === "number") {
      const waitMs = Math.max(500, Math.min(2_147_483_647, status.snoozedUntil - Date.now() + 250));
      snoozeTimer = setTimeout(() => {
        snoozeTimer = null;
        if (latest) publish(latest);
      }, waitMs);
    }
    const visible = view !== null && !snoozed;
    button.hidden = !visible;
    // 빌린 단추 클래스의 display 가 [hidden] 을 이겨 빈 칸으로 남지 않게 명시적으로 제어한다.
    button.style.display = visible ? "inline-flex" : "none";
    button.dataset.updateState = status.state.kind;
    if (!view) {
      // 일시적인 checking 재확인 동안에는 「작업 마치고 업데이트」 예약과 작업 구독을 유지한다.
      if (status.state.kind !== "checking") {
        scheduledAfterWork = false;
      }
      closeDialog(false);
      syncWorkSubscription();
      currentTooltip = "";
      button.title = "";
      button.removeAttribute("aria-label");
      return;
    }
    refreshTooltip();
    const nextIconKey = view.kind === "downloading" ? `downloading:${view.percent ?? "ind"}` : view.kind;
    if (renderedIconKey !== nextIconKey) {
      if (view.kind === "downloading") {
        badge.replaceChildren(buildChipProgressRingSvg(view.percent), buildUpdateIconSvg(view.kind, 13));
      } else {
        badge.replaceChildren(buildUpdateIconSvg(view.kind, 16));
      }
      renderedIconKey = nextIconKey;
    }
    syncBadgeStyle();
    if (dialog) syncDialogContents();
    // 「작업 마치고 업데이트」 예약 중 더 새 버전 다운로드가 끝나 ready 로 돌아왔고 이미 작업이 비어 있으면 바로 설치로 잇는다.
    if (scheduledAfterWork && !busy && view.action === "install" && (options.assistantWork?.activeCount() ?? 0) === 0) {
      startInstallFromDialog("wait");
    }
  };

  const openFromExternal = (): boolean => {
    if (!currentView) return false;
    if (!dialog) openDialog();
    return true;
  };
  activeDialogOpener = openFromExternal;

  button.addEventListener("click", () => {
    if (!currentView) return;
    if (dialog) {
      if (!busy) closeDialog(true);
      return;
    }
    openDialog();
  });

  listeners.add(paint);
  if (latest) paint(latest);
  watch(update);
  return {
    element: button,
    dispose: () => {
      clearSnoozeTimer();
      scheduledAfterWork = false;
      closeDialog(false);
      syncWorkSubscription();
      if (activeDialogOpener === openFromExternal) activeDialogOpener = null;
      listeners.delete(paint);
      disposeTooltip();
    },
  };
}

function buildUpdateCheckRefreshSvg(sizePx = 16): SVGSVGElement {
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("viewBox", "0 0 16 16");
  svg.setAttribute("fill", "none");
  svg.setAttribute("stroke", "currentColor");
  svg.setAttribute("stroke-width", "1.75");
  svg.setAttribute("stroke-linecap", "round");
  svg.setAttribute("stroke-linejoin", "round");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("focusable", "false");
  Object.assign(svg.style, {
    display: "block",
    width: `${sizePx}px`,
    height: `${sizePx}px`,
    pointerEvents: "none",
  });
  for (const d of ["M13 4.5A5.2 5.2 0 1 0 13.3 9", "M13 2v2.8h-2.8"]) {
    const path = document.createElementNS(SVG_NS, "path");
    path.setAttribute("d", d);
    svg.append(path);
  }
  return svg;
}

/**
 * 상단 헤더 우측의 상시 「업데이트 확인」 아이콘 버튼.
 * 평소엔 조용한 아이콘(↻)으로 두고, 새 버전이 감지·다운로드·준비되면(appUpdateIndicatorView 활성)
 * 녹색 업데이트 칩(renderAppUpdateChip)에 자리를 양보해 중복 아이콘을 막는다.
 */
export function renderAppUpdateCheckIconButton(options: {
  readonly className?: string;
  readonly beforeRestart?: AppUpdateBeforeRestart;
} = {}): { readonly element: HTMLButtonElement; dispose(): void } {
  const button = document.createElement("button");
  button.type = "button";
  if (options.className) button.className = options.className;
  button.dataset.testid = "topbar-update-check";
  button.setAttribute("aria-label", "업데이트 확인");
  button.title = "업데이트 확인";
  button.style.setProperty("-webkit-app-region", "no-drag");

  let renderedKind: "idle" | "checking" | null = null;
  const setIcon = (kind: "idle" | "checking"): void => {
    if (renderedKind === kind) return;
    renderedKind = kind;
    button.replaceChildren(kind === "checking" ? buildSpinnerSvg(16) : buildUpdateCheckRefreshSvg(16));
  };
  setIcon("idle");

  const paint = (status: AppUpdateStatus): void => {
    const view = appUpdateIndicatorView(status.state);
    const snoozed = view !== null && view.kind !== "downloading" && isUpdateSnoozed(status.snoozedUntil);
    const hasActiveChip = view !== null && !snoozed;
    button.hidden = hasActiveChip;
    button.style.display = hasActiveChip ? "none" : "";
    const checking = status.state.kind === "checking";
    setIcon(checking ? "checking" : "idle");
    button.setAttribute("aria-busy", checking ? "true" : "false");
    const label = checking ? "업데이트 확인 중…" : "업데이트 확인";
    button.title = label;
    button.setAttribute("aria-label", label);
  };

  button.addEventListener("click", () => {
    void triggerAppUpdateCheck({ beforeRestart: options.beforeRestart });
  });

  const updateBridge = bridge();
  if (updateBridge) {
    listeners.add(paint);
    if (latest) paint(latest);
    watch(updateBridge);
  }

  return {
    element: button,
    dispose: () => {
      listeners.delete(paint);
    },
  };
}

/** 설정·도움말 등 상시 노출 영역의 「업데이트 확인」 단추 + 상태 문구. 데스크톱 앱에서만 그린다. */
export function renderAppUpdateControl(options: AppUpdateControlOptions = {}): { readonly element: HTMLElement; dispose(): void } | null {
  const update = bridge();
  if (!update) return null;
  const prefix = options.testIdPrefix ?? "app-update";
  const row = document.createElement("div");
  row.dataset.testid = `${prefix}-control`;
  Object.assign(row.style, {
    display: "flex",
    alignItems: "center",
    gap: "10px",
    flexWrap: "wrap",
    marginTop: "6px",
  });

  const button = document.createElement("button");
  button.type = "button";
  if (options.buttonClassName) {
    button.className = options.buttonClassName;
  } else {
    Object.assign(button.style, {
      display: "inline-flex",
      alignItems: "center",
      justifyContent: "center",
      gap: "7px",
      minHeight: "36px",
      padding: "0 16px",
      borderRadius: "var(--radius-s, 6px)",
      border: "1px solid var(--border-default, rgba(127,127,127,0.35))",
      background: "var(--bg-raised, transparent)",
      color: "var(--text-1, inherit)",
      font: "600 13.5px/1.3 var(--font-ui, system-ui, sans-serif)",
      cursor: "pointer",
      whiteSpace: "nowrap",
    });
  }
  button.dataset.testid = `${prefix}-check-button`;
  button.textContent = "업데이트 확인";

  const detail = document.createElement("span");
  detail.dataset.testid = `${prefix}-status`;
  Object.assign(detail.style, {
    fontSize: "13.5px",
    color: "var(--text-2, inherit)",
  });

  row.append(button, detail);

  let busy = false;
  let currentAction: "check" | "install" | "download" | "start-download" | "none" = "check";

  const setButtonContent = (label: string, spinning: boolean): void => {
    if (spinning) button.replaceChildren(buildSpinnerSvg(14), document.createTextNode(label));
    else button.textContent = label;
  };

  const paint = (status: AppUpdateStatus): void => {
    if (busy) {
      if (status.state.kind !== "error") return;
      busy = false;
      button.disabled = false;
    }
    const view = appUpdateButtonView(status);
    currentAction = view.action;
    const spinning = status.state.kind === "checking" || (status.state.kind === "downloading" && status.state.percent === undefined);
    setButtonContent(view.label, spinning);
    button.disabled = view.disabled;
    button.style.opacity = view.disabled ? "0.65" : "";
    button.style.cursor = view.disabled ? "default" : "pointer";
    if (!options.buttonClassName) {
      const highlight = view.action === "install" || view.action === "download" || view.action === "start-download";
      button.style.borderColor = highlight ? "var(--accent)" : "var(--border-default, rgba(127,127,127,0.35))";
      button.style.color = highlight ? "var(--accent)" : "var(--text-1, inherit)";
    }
    detail.textContent = view.detail;
    detail.style.color = status.state.kind === "error" ? "var(--danger, #dc2626)" : "var(--text-2, inherit)";
    row.dataset.updateState = status.state.kind;
  };

  button.addEventListener("click", () => {
    if (busy || button.disabled) return;
    if (currentAction === "start-download") {
      if (update.download) {
        void update.download().then(publish, () => {});
        activeDialogOpener?.();
        return;
      }
      void update.openDownload();
      return;
    }
    if (currentAction === "download") {
      void update.openDownload();
      return;
    }
    if (currentAction === "install") {
      if (activeDialogOpener?.()) return;
      busy = true;
      button.disabled = true;
      const say = (text: string): void => {
        setButtonContent(text, true);
        detail.textContent = text;
      };
      const { promise, joined } = runInstall(update, options.beforeRestart, say);
      void promise.catch((error: unknown) => {
        busy = false;
        button.disabled = false;
        if (latest) paint(latest);
        if (!joined) toast(error instanceof Error ? error.message : String(error), "error");
      });
      return;
    }
    if (currentAction === "check") {
      button.disabled = true;
      setButtonContent("확인 중…", true);
      detail.textContent = "최신 버전을 확인하고 있어요.";
      void update.check().then((next) => {
        publish(next);
        if (next.state.kind === "available" || next.state.kind === "downloading" || next.state.kind === "ready") {
          activeDialogOpener?.();
        }
      }, (error: unknown) => {
        const message = error instanceof Error ? error.message : "업데이트를 확인하지 못했어요.";
        detail.textContent = message;
        detail.style.color = "var(--danger, #dc2626)";
        button.disabled = false;
        setButtonContent("다시 확인", false);
      });
    }
  });

  listeners.add(paint);
  if (latest) paint(latest);
  watch(update);
  return { element: row, dispose: () => { listeners.delete(paint); } };
}

/** 업데이트 뒤 처음 켜졌으면 바뀐 점을 한 번 보인다. 메인이 한 번만 내주므로 두 문서가 불러도 한 번이다. */
export function showAppUpdateWhatsNewOnce(): void {
  const update = bridge();
  if (!update || typeof document === "undefined" || !document.body) return;
  void update.takeWhatsNew().then((news) => {
    if (!news || !document.body) return;
    const version = shortVersion(news.version);
    const previousFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;

    const backdrop = document.createElement("div");
    backdrop.dataset.testid = "app-update-whats-new-backdrop";
    Object.assign(backdrop.style, {
      position: "fixed",
      inset: "0",
      zIndex: "var(--z-app-modal, 2600)",
      display: "grid",
      placeItems: "center",
      padding: "24px",
      background: "var(--bg-scrim, rgba(15, 15, 15, 0.45))",
      backdropFilter: "blur(2px)",
      boxSizing: "border-box",
    });
    backdrop.style.setProperty("-webkit-app-region", "no-drag");

    let disposeFocusTrap: (() => void) | null = null;
    let closed = false;
    const close = (): void => {
      if (closed) return;
      closed = true;
      disposeFocusTrap?.();
      disposeFocusTrap = null;
      unregisterModal(backdrop);
      backdrop.remove();
      if (previousFocus && previousFocus.isConnected) previousFocus.focus();
    };
    backdrop.addEventListener("pointerdown", (event) => {
      if (event.target === backdrop && isTopModal(backdrop)) close();
    });

    const box = document.createElement("div");
    box.dataset.testid = "app-update-whats-new";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-modal", "true");
    box.setAttribute("aria-label", `v${version} 업데이트 완료`);
    Object.assign(box.style, {
      width: "min(520px, calc(100vw - 48px))",
      maxHeight: "min(600px, calc(100vh - 64px))",
      display: "flex",
      flexDirection: "column",
      padding: "24px 28px",
      borderRadius: "var(--radius-4, 14px)",
      border: "1px solid var(--border-default, rgba(55, 53, 47, 0.16))",
      background: "var(--bg-overlay, #ffffff)",
      color: "var(--text-1, #1F1F1E)",
      boxShadow: "var(--shadow-modal, 0 8px 24px rgba(15, 15, 15, 0.12), 0 24px 64px rgba(15, 15, 15, 0.18))",
      font: "400 14.5px/1.55 var(--font-ui, system-ui, sans-serif)",
      textAlign: "left",
      boxSizing: "border-box",
      overflow: "hidden",
    });
    box.style.setProperty("-webkit-app-region", "no-drag");

    const head = document.createElement("div");
    Object.assign(head.style, {
      display: "flex",
      alignItems: "center",
      justifyContent: "space-between",
      gap: "14px",
      marginBottom: "18px",
    });
    const headLeft = document.createElement("div");
    Object.assign(headLeft.style, { display: "flex", alignItems: "center", gap: "14px" });
    const icon = document.createElement("span");
    icon.setAttribute("aria-hidden", "true");
    Object.assign(icon.style, {
      display: "inline-flex",
      alignItems: "center",
      justifyContent: "center",
      width: "42px",
      height: "42px",
      borderRadius: "var(--radius-pill, 999px)",
      background: UPDATE_BADGE_BG,
      color: "var(--on-accent, #ffffff)",
      flex: "0 0 auto",
    });
    icon.append(buildUpdateIconSvg("check", 22));
    const titleWrap = document.createElement("div");
    Object.assign(titleWrap.style, { minWidth: "0", display: "flex", flexDirection: "column", gap: "5px" });
    const title = document.createElement("div");
    title.textContent = `v${version}으로 업데이트했어요`;
    Object.assign(title.style, {
      fontSize: "19px",
      fontWeight: "700",
      lineHeight: "1.25",
      letterSpacing: "-0.01em",
      color: "var(--text-1, inherit)",
    });
    titleWrap.append(title);
    const isMultiWhatsNew = (news.versionCount ?? 0) > 1;
    if (news.fromVersion || isMultiWhatsNew) {
      const sub = document.createElement("span");
      sub.dataset.testid = "app-update-whats-new-range";
      sub.textContent = appUpdateVersionJumpLabel({
        currentVersion: news.fromVersion,
        targetVersion: news.version,
        versionCount: news.versionCount,
        moreThanFetched: news.moreThanFetched,
      });
      Object.assign(sub.style, {
        alignSelf: "flex-start",
        padding: "2px 9px",
        borderRadius: "var(--radius-pill, 999px)",
        background: "var(--bg-inset, rgba(127, 127, 127, 0.12))",
        color: "var(--text-2, inherit)",
        fontFamily: "var(--font-mono, monospace)",
        fontSize: "12.5px",
        fontWeight: "500",
        lineHeight: "1.35",
      });
      titleWrap.append(sub);
    }
    headLeft.append(icon, titleWrap);

    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.setAttribute("aria-label", "닫기");
    closeBtn.textContent = "×";
    Object.assign(closeBtn.style, {
      width: "34px",
      height: "34px",
      padding: "0",
      border: "0",
      borderRadius: "var(--radius-2, 6px)",
      background: "transparent",
      color: "var(--text-3, inherit)",
      fontSize: "22px",
      lineHeight: "1",
      cursor: "pointer",
      flex: "0 0 auto",
      display: "inline-flex",
      alignItems: "center",
      justifyContent: "center",
    });
    closeBtn.addEventListener("click", close);
    head.append(headLeft, closeBtn);

    const bodyBox = document.createElement("div");
    Object.assign(bodyBox.style, {
      flex: "1 1 auto",
      display: "flex",
      flexDirection: "column",
      padding: "16px 18px",
      borderRadius: "var(--radius-3, 10px)",
      background: "var(--bg-surface, rgba(127, 127, 127, 0.06))",
      border: "1px solid var(--border-subtle, rgba(127, 127, 127, 0.14))",
      marginBottom: "18px",
      overflow: "hidden",
    });
    const notesHead = document.createElement("div");
    notesHead.textContent = "이번에 바뀐 점";
    Object.assign(notesHead.style, {
      fontSize: "13.5px",
      fontWeight: "600",
      color: "var(--text-2, inherit)",
      marginBottom: "10px",
    });
    bodyBox.append(notesHead);

    if (news.lines.length > 0) {
      const list = document.createElement("ul");
      Object.assign(list.style, {
        margin: "0",
        padding: "0 4px 0 0",
        listStyle: "none",
        display: "flex",
        flexDirection: "column",
        gap: "10px",
        maxHeight: "280px",
        overflowY: "auto",
      });
      for (const line of news.lines) list.append(buildUpdateNoteListItem(line));
      bodyBox.append(list);
    } else {
      const empty = document.createElement("p");
      empty.textContent = "최신 버전으로 업데이트가 완료됐어요.";
      Object.assign(empty.style, { margin: "0", fontSize: "14px", lineHeight: "1.6", color: "var(--text-2, inherit)" });
      bodyBox.append(empty);
    }

    const omittedCount = typeof news.omittedVersionCount === "number" && news.omittedVersionCount > 0 ? news.omittedVersionCount : 0;
    if (omittedCount > 0 || news.moreThanFetched) {
      const omitted = document.createElement("p");
      omitted.dataset.testid = "app-update-whats-new-omitted";
      omitted.textContent = news.moreThanFetched && omittedCount > 0
        ? `외 ${omittedCount}+개 이전 버전의 변경이 함께 반영됐어요.`
        : news.moreThanFetched
          ? "더 오래된 이전 버전의 변경까지 모두 함께 반영됐어요."
          : `외 ${omittedCount}개 이전 버전의 변경이 함께 반영됐어요.`;
      Object.assign(omitted.style, {
        margin: "10px 0 0",
        fontSize: "13px",
        lineHeight: "1.45",
        color: "var(--text-3, inherit)",
      });
      bodyBox.append(omitted);
    }

    const releaseLink = document.createElement("button");
    releaseLink.type = "button";
    releaseLink.textContent = isMultiWhatsNew ? "모든 버전 릴리스 노트 보기 ↗" : "전체 릴리스 노트 보기 ↗";
    Object.assign(releaseLink.style, {
      marginTop: "12px",
      padding: "0",
      border: "0",
      background: "transparent",
      color: "var(--accent, #1F6FC5)",
      fontSize: "13.5px",
      fontWeight: "500",
      cursor: "pointer",
      textAlign: "left",
      alignSelf: "flex-start",
    });
    releaseLink.addEventListener("click", () => {
      window.open(isMultiWhatsNew ? releasesListPageUrl() : releasePageUrl(news.version), "_blank", "noopener");
    });
    bodyBox.append(releaseLink);

    const foot = document.createElement("div");
    Object.assign(foot.style, { display: "flex", justifyContent: "flex-end" });
    const okBtn = document.createElement("button");
    okBtn.type = "button";
    okBtn.dataset.testid = "app-update-whats-new-ok";
    okBtn.textContent = "확인";
    Object.assign(okBtn.style, {
      height: "40px",
      padding: "0 22px",
      borderRadius: "var(--radius-2, 8px)",
      border: "0",
      background: UPDATE_BADGE_BG,
      color: "var(--on-accent, #ffffff)",
      font: "600 14px/1 var(--font-ui, system-ui, sans-serif)",
      cursor: "pointer",
    });
    okBtn.addEventListener("click", close);
    foot.append(okBtn);

    box.append(head, bodyBox, foot);
    backdrop.append(box);
    disposeFocusTrap = trapModalTabKey(backdrop, box);
    document.body.append(backdrop);
    registerModal(backdrop, close);
    okBtn.focus();
  }, () => {});
}
