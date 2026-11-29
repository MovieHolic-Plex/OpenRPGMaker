// 조수 입력창 잠금. 턴이 끝나면(성공·실패·중단·예외·소유권 상실) 컴포저를 연다.
//
// 잠금이 남는 이유: busy 를 켠 경로가 finally 전에 return 하거나, 중단된 요청이
// 영원히 settle 하지 않으면 멈춤 버튼은 꺼진 채로 입력만 막힌다. 소유 번호가
// 맞는 해제만 통하게 해서, 늦게 끝난 옛 턴이 새 턴의 잠금을 지우지 않는다.

export const COMPOSER_ABORT_GRACE_MS = 4_000;

export type ComposerLockSurface = {
  turnBusy: boolean;
  sendButton: { disabled: boolean };
};

export type ComposerClaim = {
  readonly epoch: number;
  owns(): boolean;
  /** 이 청구가 아직 주인이면 컴포저를 연다. finally 에서 몇 번을 불러도 된다. */
  release(): boolean;
};

type EpochSlot = { epoch: number };

const epochs = new WeakMap<object, EpochSlot>();

/**
 * 실행 표면(레거시 턴·영역 작업)의 컴포저 잠금.
 * 새 청구가 있으면 옛 release 는 아무것도 하지 않는다.
 */
/** 옛 청구의 release 가 더 이상 이 표면의 busy 를 지우지 않게 한다. */
export function invalidateComposerClaim(surface: object): void {
  const slot = epochs.get(surface) ?? { epoch: 0 };
  slot.epoch += 1;
  epochs.set(surface, slot);
}

export function claimComposer(surface: ComposerLockSurface): ComposerClaim {
  const slot = epochs.get(surface) ?? { epoch: 0 };
  slot.epoch += 1;
  epochs.set(surface, slot);
  const epoch = slot.epoch;
  surface.turnBusy = true;
  let released = false;
  return {
    epoch,
    owns: () => !released && slot.epoch === epoch,
    release() {
      if (released || slot.epoch !== epoch) return false;
      released = true;
      surface.turnBusy = false;
      surface.sendButton.disabled = false;
      return true;
    },
  };
}

export type ThreadComposer = {
  turnBusy: boolean;
  abort: AbortController | null;
  piRun: AbortController | null;
  composerOwner: number;
};

let nextOwner = 1;

export function claimThreadComposer(
  thread: ThreadComposer,
  abort: AbortController,
  setBusy: (busy: boolean) => void,
): number {
  const owner = nextOwner++;
  thread.composerOwner = owner;
  thread.abort = abort;
  thread.piRun = abort;
  setBusy(true);
  return owner;
}

/** 이 소유 번호가 아직 스레드를 쥐고 있을 때만 잠금을 푼다. */
export function releaseThreadComposer(
  thread: ThreadComposer,
  owner: number,
  setBusy: (busy: boolean) => void,
): boolean {
  if (owner === 0 || thread.composerOwner !== owner) return false;
  thread.composerOwner = 0;
  thread.abort = null;
  thread.piRun = null;
  cancelComposerAbortGrace(thread);
  setBusy(false);
  return true;
}

/**
 * 멈춤은 눌렸거나 컨트롤러가 없는데 busy 만 남은 상태.
 * 보이는 멈춤 버튼이 이 잠금을 바로 열 수 있다.
 */
export function isStaleThreadComposer(thread: ThreadComposer): boolean {
  if (!thread.turnBusy) return false;
  return thread.abort === null || thread.abort.signal.aborted;
}

/** 소유 번호와 상관없이, 이미 끊긴 잠금을 연다. 아직 도는 턴(abort 가 살아 있음)은 건드리지 않는다. */
export function forceReleaseStaleThreadComposer(
  thread: ThreadComposer,
  setBusy: (busy: boolean) => void,
): boolean {
  if (!isStaleThreadComposer(thread)) return false;
  thread.composerOwner = 0;
  thread.abort = null;
  thread.piRun = null;
  cancelComposerAbortGrace(thread);
  setBusy(false);
  return true;
}

const graces = new WeakMap<object, ReturnType<typeof setTimeout>>();

/** 중단 뒤 `graceMs` 가 지나도 busy 면 `onFire`. 정상 해제 때 `cancelComposerAbortGrace` 로 끈다. */
export function armComposerAbortGrace(key: object, graceMs: number, onFire: () => void): void {
  cancelComposerAbortGrace(key);
  graces.set(key, setTimeout(() => {
    graces.delete(key);
    onFire();
  }, graceMs));
}

export function cancelComposerAbortGrace(key: object): void {
  const timer = graces.get(key);
  if (timer !== undefined) clearTimeout(timer);
  graces.delete(key);
}

/**
 * `work` 가 끝나기 전에 `aborted()` 가 참이 되면, 유예 뒤에 거절해서 finally 가 돌게 한다.
 * 요청 자체가 abort 를 무시하고 멈추지 않을 때의 잠금 해제다.
 */
export function settleAfterAbort<T>(
  work: Promise<T>,
  aborted: () => boolean,
  graceMs = COMPOSER_ABORT_GRACE_MS,
): Promise<T> {
  return new Promise((resolve, reject) => {
    let settled = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const finish = (fn: () => void): void => {
      if (settled) return;
      settled = true;
      if (timer !== undefined) clearTimeout(timer);
      fn();
    };
    const poll = (): void => {
      if (settled) return;
      if (aborted()) {
        timer = setTimeout(() => finish(() => reject(new Error("중단했습니다."))), graceMs);
        return;
      }
      timer = setTimeout(poll, 200);
    };
    timer = setTimeout(poll, 200);
    work.then(
      (value) => finish(() => resolve(value)),
      (error: unknown) => finish(() => reject(error)),
    );
  });
}
