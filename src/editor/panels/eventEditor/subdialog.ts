import { clearChildren, el } from "@/util/dom";
import { renderEditorIcon } from "./editorIcons";
import { isTopModal, registerModal } from "@/editor/ui/modalStack";
import { modalCloseButton } from "@/editor/ui/modal";
import { installEventEditorCustomSelects } from "./customSelect";

type EventSubdialogOptions = {
  readonly title: string;
  readonly subtitle?: string;
  readonly testId: string;
  // full = 상점처럼 표가 넓은 특수 명령용 전체화면. narrow/wide 는 기존 폭 고정 창.
  readonly width: "narrow" | "wide" | "full";
  readonly render: (body: HTMLElement, close: () => void) => void;
};

export function openEventSubdialog(options: EventSubdialogOptions): void {
  // 페이지 추가 등의 안내 토스트가 새로 연 서브다이얼로그 헤더 위에 떠 있지 않게 즉시 정리한다.
  if (typeof document !== "undefined") {
    for (const stale of document.querySelectorAll<HTMLElement>(".toast.info.show")) {
      stale.classList.remove("show");
    }
  }
  const returnFocus = document.activeElement instanceof HTMLElement
    ? document.activeElement
    : null;
  const returnFocusAncestors: HTMLElement[] = [];
  let ancestor = returnFocus?.parentElement ?? null;
  while (ancestor && ancestor !== document.body) {
    returnFocusAncestors.push(ancestor);
    ancestor = ancestor.parentElement;
  }
  const activeScope = returnFocus?.closest<HTMLElement>('[role="dialog"]') ?? null;
  const returnFocusScopes = Array.from(
    document.querySelectorAll<HTMLElement>('[role="dialog"]'),
  ).reverse();
  if (activeScope) {
    const activeScopeIndex = returnFocusScopes.indexOf(activeScope);
    if (activeScopeIndex >= 0) returnFocusScopes.splice(activeScopeIndex, 1);
    returnFocusScopes.unshift(activeScope);
  }
  const backdrop = el("div", {
    class: "event-subdialog-backdrop",
    dataset: { testid: options.testId },
  });
  const windowEl = el("section", {
    class: `event-subdialog-window ${options.width}`,
    attrs: { role: "dialog", "aria-modal": "true", "aria-label": options.title },
  });
  const body = el("div", { class: "event-subdialog-body" });
  let disposeCustomSelects = (): void => undefined;
  let disposeFocusTrap = (): void => undefined;
  const close = registerModal(backdrop, () => {
    disposeCustomSelects();
    disposeFocusTrap();
    backdrop.remove();
    if (returnFocus && document.body.contains(returnFocus) && returnFocus.getAttribute("disabled") === null) {
      returnFocus.focus({ preventScroll: true });
      return;
    }
    const scope = returnFocusAncestors.find((candidate) => document.body.contains(candidate))
      ?? returnFocusScopes.find((candidate) => document.body.contains(candidate));
    if (!scope) return;
    const fallback = ["button", "input", "select", "textarea", "[tabindex]"]
      .map((selector) => scope.querySelector<HTMLElement>(selector))
      .find((candidate) => candidate?.getAttribute("disabled") === null);
    if (fallback) {
      fallback.focus({ preventScroll: true });
      return;
    }
    if (scope.getAttribute("tabindex") === null) scope.setAttribute("tabindex", "-1");
    scope.focus({ preventScroll: true });
  });

  windowEl.append(renderHeader(options, close), body);
  backdrop.append(windowEl);
  backdrop.addEventListener("click", (event) => {
    if (event.target === backdrop) close();
  });
  const trapFocus = (event: KeyboardEvent): void => {
    if (!isTopModal(backdrop) || event.key !== "Tab") return;
    const controls = focusableControls(windowEl);
    if (controls.length === 0) return;
    const first = controls[0]!;
    const last = controls[controls.length - 1]!;
    if (!windowEl.contains(document.activeElement)) {
      event.preventDefault();
      (event.shiftKey ? last : first).focus({ preventScroll: true });
    } else if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus({ preventScroll: true });
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus({ preventScroll: true });
    }
  };
  document.addEventListener("keydown", trapFocus, true);
  disposeFocusTrap = () => document.removeEventListener("keydown", trapFocus, true);

  document.body.append(backdrop);
  clearChildren(body);
  options.render(body, close);
  const customSelects = installEventEditorCustomSelects(backdrop);
  disposeCustomSelects = customSelects.dispose;
  customSelects.refresh();
  if (!backdrop.contains(document.activeElement)) focusFirstControl(backdrop);
}

function renderHeader(options: EventSubdialogOptions, close: () => void): HTMLElement {
  const header = el("div", { class: "event-subdialog-header" });
  const copy = el("div", {});
  copy.append(el("h3", { text: options.title }));
  if (options.subtitle) copy.append(el("p", { text: options.subtitle }));
  header.append(
    copy,
    modalCloseButton("btn event-subdialog-close", close, { icon: renderEditorIcon("close") }),
  );
  return header;
}

/**
 * 처음 포커스는 **본문의 첫 입력**이다 — 글자 상자·선택기가 있으면 거기, 없으면 본문의 첫 버튼.
 * 예전엔 창 전체에서 첫 컨트롤을 잡아 헤더의 「닫기 ×」에 갔다. 열자마자 타자를 치면 아무 데도
 * 안 들어갔고, Enter 는 창을 닫았다(2026-09-17 적대적 리뷰 P1-10).
 */
function focusFirstControl(root: HTMLElement): void {
  const body = root.querySelector<HTMLElement>(".event-subdialog-body") ?? root;
  const usable = (node: Element | null): node is HTMLElement =>
    node instanceof HTMLElement && !("disabled" in node && (node as HTMLButtonElement).disabled) && node.getAttribute("aria-hidden") !== "true" && node.tabIndex >= 0;
  const typing = Array.from(body.querySelectorAll<HTMLElement>("textarea, input:not([type=checkbox]):not([type=radio]):not([type=hidden]), select:not([aria-hidden=true])")).find(usable);
  const first = typing ?? Array.from(body.querySelectorAll<HTMLElement>("button, input, select, textarea, [tabindex]")).find(usable)
    ?? root.querySelector<HTMLElement>("button, input, select, textarea");
  if (first instanceof HTMLElement) first.focus();
}

function focusableControls(root: HTMLElement): HTMLElement[] {
  const controls: HTMLElement[] = [];
  const visit = (parent: HTMLElement): void => {
    for (const child of Array.from(parent.children)) {
      if (!(child instanceof HTMLElement)) continue;
      if (child.hidden || child.getAttribute("aria-hidden") === "true" || child.classList.contains("is-hidden")) continue;
      if (typeof getComputedStyle === "function" && getComputedStyle(child).display === "none") continue;
      const isControl = ["BUTTON", "INPUT", "SELECT", "TEXTAREA"].includes(child.tagName)
        || child.getAttribute("tabindex") !== null;
      const disabled = "disabled" in child && child.disabled === true;
      if (isControl && !disabled && child.getAttribute("tabindex") !== "-1") controls.push(child);
      visit(child);
    }
  };
  visit(root);
  return controls;
}
