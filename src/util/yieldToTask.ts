/** Give input/abort events a task boundary without waiting for paint or throttled timers. */
export function yieldToTask(): Promise<void> {
  return new Promise(resolve => {
    let channel: MessageChannel | undefined;
    try {
      channel = new MessageChannel();
      channel.port1.onmessage = () => {
        channel?.port1.close();
        channel?.port2.close();
        resolve();
      };
      channel.port2.postMessage(null);
    } catch {
      channel?.port1.close();
      channel?.port2.close();
      setTimeout(resolve, 0);
    }
  });
}

const IDLE_INTERACTION_QUIET_MS = 800;
let lastUserInteractionAt = 0;
let idleWatcherInstalled = false;

function ensureIdleInteractionWatcher(): void {
  if (idleWatcherInstalled || typeof document === "undefined") return;
  idleWatcherInstalled = true;
  const mark = (): void => {
    lastUserInteractionAt = Date.now();
  };
  document.addEventListener("keydown", mark, { capture: true, passive: true });
  document.addEventListener("input", mark, { capture: true, passive: true });
  document.addEventListener("pointerdown", mark, { capture: true, passive: true });
  document.addEventListener("click", mark, { capture: true, passive: true });
  document.addEventListener("wheel", mark, { capture: true, passive: true });
  document.addEventListener("scroll", mark, { capture: true, passive: true });
}

if (typeof document !== "undefined") ensureIdleInteractionWatcher();

/** 최근 quietMs 이내에 키 입력·클릭·스크롤 등 사용자 상호작용이 있었는지 돌려준다. */
export function isUserInteracting(quietMs = IDLE_INTERACTION_QUIET_MS): boolean {
  return remainingUserInteractionQuietMs(quietMs) > 0;
}

/** 사용자 상호작용이 멈춘 뒤 quietMs 가 채워질 때까지 남은 시간(ms). 이미 조용하면 0. */
export function remainingUserInteractionQuietMs(quietMs = IDLE_INTERACTION_QUIET_MS): number {
  if (lastUserInteractionAt <= 0) return 0;
  return Math.max(0, quietMs - (Date.now() - lastUserInteractionAt));
}

/**
 * 추측성 백그라운드 예열(기준본 요약·수동 커밋 요약)용 한가한 양보.
 * MessageChannel 기반 yieldToTask 는 프레임 페인트·사용자 입력을 기다리지 않고 연속 실행되어
 * 타이핑·팔레트 스크롤·클릭 중 1.4s+ 메인 스레드 경합을 만든다(2026-11-30 실측).
 * 브라우저에서는 최근 사용자 입력이 멈춘 뒤 requestIdleCallback 으로만 다음 조각을 실행하고,
 * 비브라우저 테스트 환경에서는 yieldToTask 로 즉시 폴백한다.
 */
export async function yieldToIdleSlice(quietMs = IDLE_INTERACTION_QUIET_MS): Promise<void> {
  if (typeof window === "undefined" || typeof document === "undefined") {
    await yieldToTask();
    return;
  }
  ensureIdleInteractionWatcher();
  for (;;) {
    const remaining = lastUserInteractionAt > 0 ? quietMs - (Date.now() - lastUserInteractionAt) : 0;
    if (remaining <= 0) break;
    await new Promise<void>((resolve) => {
      setTimeout(resolve, Math.min(remaining + 20, quietMs));
    });
  }
  if (typeof window.requestIdleCallback === "function") {
    await new Promise<void>((resolve) => {
      window.requestIdleCallback(() => resolve(), { timeout: 1_000 });
    });
  } else {
    await new Promise<void>((resolve) => {
      setTimeout(resolve, 16);
    });
  }
}
