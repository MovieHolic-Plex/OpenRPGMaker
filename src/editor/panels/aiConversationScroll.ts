import { isMapGestureActive, subscribeMapGesture } from "@/editor/mapGestureState";
import { isAiBackgroundActivityActive } from "@/project/projectCommitLog";

/** Follow live output only while the reader stays at the end of this log. */
export interface ConversationScroll {
  readonly notice: HTMLButtonElement;
  following(): boolean;
  changed(): void;
  latest(): void;
  dispose(): void;
}

const controllers = new WeakMap<HTMLElement, ConversationScroll>();

export function conversationScroll(log: HTMLElement): ConversationScroll {
  const existing = controllers.get(log);
  if (existing) return existing;
  const atBottom = () => log.scrollHeight - log.clientHeight - log.scrollTop <= 24;
  let follow = atBottom();
  let frame: number | undefined;
  let autoScrollResetFrame: number | undefined;
  let pendingAutoScroll = false;
  let lastAutomaticTop = log.scrollTop;
  let lastScrollAt = 0;
  let throttleTimer: number | undefined;
  let gestureUnsub: (() => void) | null = null;
  let disposed = false;
  const notice = document.createElement("button");
  notice.type = "button";
  notice.className = "ai-new-replies";
  notice.dataset.testid = "ai-new-replies";
  notice.textContent = "새 응답 보기";
  notice.hidden = true;
  const clearPendingAutoScroll = () => {
    pendingAutoScroll = false;
    if (autoScrollResetFrame !== undefined) {
      cancelAnimationFrame(autoScrollResetFrame);
      autoScrollResetFrame = undefined;
    }
  };
  const scroll = () => {
    if (disposed || !follow) return;
    if (log.hidden) return;
    if (log.isConnected && typeof log.closest === "function" && log.closest(".is-collapsed")) return;
    if (log.isConnected && isMapGestureActive()) {
      if (!gestureUnsub) {
        gestureUnsub = subscribeMapGesture((on) => {
          if (on) return;
          gestureUnsub?.();
          gestureUnsub = null;
          schedule();
        });
      }
      return;
    }
    lastScrollAt = typeof performance !== "undefined" ? performance.now() : Date.now();
    if (typeof requestAnimationFrame === "function") {
      // Setting a large scrollTop clamps to the bottom natively without reading scrollHeight (zero forced layout).
      pendingAutoScroll = true;
      log.scrollTop = 0x3fffffff;
      if (autoScrollResetFrame !== undefined) cancelAnimationFrame(autoScrollResetFrame);
      autoScrollResetFrame = requestAnimationFrame(() => {
        autoScrollResetFrame = undefined;
        pendingAutoScroll = false;
      });
    } else {
      log.scrollTop = log.scrollHeight;
      lastAutomaticTop = log.scrollTop;
    }
    if (!notice.hidden) notice.hidden = true;
  };
  /**
   * DOM 이 바뀌었음을 알리는 관찰자용: 프레임 시작에서 한 번만 맨 아래로 맞춘다.
   * 왜(2026-10-15 실측, 조수 스트림 24초): 관찰자 콜백이 변경 직후 동기로 `scrollHeight` 를 읽어 매번 강제 레이아웃(174번, 합 1.0s, 최대 79ms)이었다.
   * 프레임 시작(rAF)에서 읽으면 그 프레임의 레이아웃에 묻히고, 같은 프레임 안의 변경은 한 번으로 모인다. 그려지기 전에 맞춰지므로 눈에 보이는 차이는 없다.
   */
  const schedule = () => {
    if (disposed) return;
    if (!follow) { if (notice.hidden) notice.hidden = false; return; }
    if (log.isConnected && isMapGestureActive()) {
      if (!gestureUnsub) {
        gestureUnsub = subscribeMapGesture((on) => {
          if (on) return;
          gestureUnsub?.();
          gestureUnsub = null;
          schedule();
        });
      }
      return;
    }
    if (typeof requestAnimationFrame !== "function") { scroll(); return; }
    if (frame !== undefined || throttleTimer !== undefined) return;
    const now = typeof performance !== "undefined" ? performance.now() : Date.now();
    const minGap = isAiBackgroundActivityActive() ? 450 : 250;
    const wait = minGap - (now - lastScrollAt);
    if (wait > 16 && typeof window !== "undefined") {
      throttleTimer = window.setTimeout(() => {
        throttleTimer = undefined;
        if (disposed || !follow || frame !== undefined) return;
        frame = requestAnimationFrame(() => { frame = undefined; scroll(); });
      }, wait);
      return;
    }
    frame = requestAnimationFrame(() => { frame = undefined; scroll(); });
  };
  const changed = () => {
    // Batch scrollHeight read/write into the next animation frame in browsers so
    // streaming DOM appends do not trigger synchronous forced layouts.
    // Environments without requestAnimationFrame (unit tests) still scroll synchronously.
    schedule();
  };
  const stopFollowing = () => {
    follow = false;
    clearPendingAutoScroll();
    gestureUnsub?.();
    gestureUnsub = null;
    if (frame !== undefined) cancelAnimationFrame(frame);
    frame = undefined;
    if (throttleTimer !== undefined && typeof window !== "undefined") window.clearTimeout(throttleTimer);
    throttleTimer = undefined;
  };
  const onWheel = (event: WheelEvent) => { if (event.deltaY < 0) stopFollowing(); };
  const onKey = (event: KeyboardEvent) => {
    if (["ArrowUp", "PageUp", "Home"].includes(event.key)) stopFollowing();
  };
  const onScroll = () => {
    // Automatic scroll sets log.scrollTop right after clearing `frame`, so the resulting
    // scroll event arrives with `frame === undefined`. Skip reading `scrollHeight` (forced
    // layout) whenever this scroll event came from our own automatic bottom-clamp.
    if (follow && pendingAutoScroll) {
      clearPendingAutoScroll();
      return;
    }
    if (follow && typeof requestAnimationFrame !== "function" && Math.abs(log.scrollTop - lastAutomaticTop) < 1) return;
    follow = atBottom();
    if (follow) { if (!notice.hidden) notice.hidden = true; }
    else stopFollowing();
  };
  const observer = typeof MutationObserver === "undefined" ? null : new MutationObserver(schedule);
  observer?.observe(log, { childList: true, subtree: true, characterData: true });
  const resize = typeof ResizeObserver === "undefined" ? null : new ResizeObserver(() => { if (follow) schedule(); });
  if (resize) {
    resize.observe(log);
    for (const child of log.children) resize.observe(child);
  }
  const children = typeof MutationObserver === "undefined" || !resize
    ? null
    : new MutationObserver((records) => {
      for (const record of records) {
        for (const node of record.removedNodes) {
          if (node instanceof Element) resize.unobserve(node);
        }
        for (const node of record.addedNodes) {
          if (node instanceof Element) resize.observe(node);
        }
      }
    });
  children?.observe(log, { childList: true });
  log.addEventListener("scroll", onScroll);
  log.addEventListener("wheel", onWheel, { passive: true });
  log.addEventListener("keydown", onKey);
  log.addEventListener("touchstart", stopFollowing, { passive: true });
  const controller: ConversationScroll = {
    notice, following: () => follow,
    changed,
    latest() { follow = true; scroll(); changed(); },
    dispose() {
      disposed = true;
      clearPendingAutoScroll();
      gestureUnsub?.();
      gestureUnsub = null;
      if (frame !== undefined) cancelAnimationFrame(frame);
      if (throttleTimer !== undefined && typeof window !== "undefined") window.clearTimeout(throttleTimer);
      throttleTimer = undefined;
      observer?.disconnect(); children?.disconnect(); resize?.disconnect();
      log.removeEventListener("scroll", onScroll);
      log.removeEventListener("wheel", onWheel);
      log.removeEventListener("keydown", onKey);
      log.removeEventListener("touchstart", stopFollowing);
      notice.remove(); controllers.delete(log);
    },
  };
  notice.addEventListener("click", () => controller.latest());
  controllers.set(log, controller);
  return controller;
}

export function followConversationLog(log: HTMLElement): void {
  conversationScroll(log).changed();
}
