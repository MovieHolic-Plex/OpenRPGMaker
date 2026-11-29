import { afterEach, describe, expect, it, vi } from "vitest";
import {
  COMPOSER_ABORT_GRACE_MS,
  armComposerAbortGrace,
  cancelComposerAbortGrace,
  claimComposer,
  invalidateComposerClaim,
  claimThreadComposer,
  forceReleaseStaleThreadComposer,
  isStaleThreadComposer,
  releaseThreadComposer,
  settleAfterAbort,
  type ThreadComposer,
} from "@/editor/panels/aiComposerLock";

function thread(): ThreadComposer {
  return { turnBusy: false, abort: null, piRun: null, composerOwner: 0 };
}

afterEach(() => {
  vi.useRealTimers();
});

describe("composer lock", () => {
  it("an invalidated surface claim cannot clear a later busy flag", () => {
    const surface = { turnBusy: false, sendButton: { disabled: false } };
    const first = claimComposer(surface);
    invalidateComposerClaim(surface);
    surface.turnBusy = true;
    expect(first.release()).toBe(false);
    expect(surface.turnBusy).toBe(true);
  });

  it("releases the surface only while that claim still owns it", () => {
    const surface = { turnBusy: false, sendButton: { disabled: false } };
    const first = claimComposer(surface);
    expect(surface.turnBusy).toBe(true);
    const second = claimComposer(surface);
    expect(first.release()).toBe(false);
    expect(surface.turnBusy).toBe(true);
    expect(surface.sendButton.disabled).toBe(false);
    expect(second.release()).toBe(true);
    expect(surface.turnBusy).toBe(false);
    expect(surface.sendButton.disabled).toBe(false);
    expect(second.release()).toBe(false);
  });

  it("a late thread release does not clear a newer owner", () => {
    const holder = thread();
    const setBusy = vi.fn((busy: boolean) => { holder.turnBusy = busy; });
    const firstAbort = new AbortController();
    const first = claimThreadComposer(holder, firstAbort, setBusy);
    const secondAbort = new AbortController();
    const second = claimThreadComposer(holder, secondAbort, setBusy);
    expect(releaseThreadComposer(holder, first, setBusy)).toBe(false);
    expect(holder.abort).toBe(secondAbort);
    expect(holder.turnBusy).toBe(true);
    expect(releaseThreadComposer(holder, second, setBusy)).toBe(true);
    expect(holder.turnBusy).toBe(false);
    expect(holder.abort).toBeNull();
    expect(holder.piRun).toBeNull();
  });

  it("force-opens a busy thread whose stop signal is already dead", () => {
    const holder = thread();
    const setBusy = (busy: boolean): void => { holder.turnBusy = busy; };
    const abort = new AbortController();
    claimThreadComposer(holder, abort, setBusy);
    abort.abort();
    expect(isStaleThreadComposer(holder)).toBe(true);
    expect(forceReleaseStaleThreadComposer(holder, setBusy)).toBe(true);
    expect(holder.turnBusy).toBe(false);
    expect(forceReleaseStaleThreadComposer(holder, setBusy)).toBe(false);
  });

  it("does not force-open a turn that can still be stopped", () => {
    const holder = thread();
    const setBusy = (busy: boolean): void => { holder.turnBusy = busy; };
    claimThreadComposer(holder, new AbortController(), setBusy);
    expect(isStaleThreadComposer(holder)).toBe(false);
    expect(forceReleaseStaleThreadComposer(holder, setBusy)).toBe(false);
    expect(holder.turnBusy).toBe(true);
  });

  it("drops the abort grace when the lock is released first", () => {
    vi.useFakeTimers();
    const holder = thread();
    const setBusy = (busy: boolean): void => { holder.turnBusy = busy; };
    const owner = claimThreadComposer(holder, new AbortController(), setBusy);
    const fired = vi.fn();
    armComposerAbortGrace(holder, COMPOSER_ABORT_GRACE_MS, fired);
    expect(releaseThreadComposer(holder, owner, setBusy)).toBe(true);
    vi.advanceTimersByTime(COMPOSER_ABORT_GRACE_MS + 50);
    expect(fired).not.toHaveBeenCalled();
  });

  it("fires the abort grace only if the lock is still held", () => {
    vi.useFakeTimers();
    const fired = vi.fn();
    const key = {};
    armComposerAbortGrace(key, COMPOSER_ABORT_GRACE_MS, fired);
    vi.advanceTimersByTime(COMPOSER_ABORT_GRACE_MS - 1);
    expect(fired).not.toHaveBeenCalled();
    vi.advanceTimersByTime(1);
    expect(fired).toHaveBeenCalledOnce();
    cancelComposerAbortGrace(key);
  });

  it("rejects a hung request after abort so the caller can leave finally", async () => {
    vi.useFakeTimers();
    let stopped = false;
    const hung = new Promise<string>(() => {});
    const settled = settleAfterAbort(hung, () => stopped, 1_000);
    const rejection = settled.then(() => "ok", (error: unknown) => error);
    stopped = true;
    await vi.advanceTimersByTimeAsync(200);
    await vi.advanceTimersByTimeAsync(1_000);
    const error = await rejection;
    expect(error).toBeInstanceOf(Error);
    expect((error as Error).message).toBe("중단했습니다.");
  });

  it("keeps a request that finishes before abort", async () => {
    const result = await settleAfterAbort(Promise.resolve("done"), () => false, 1_000);
    expect(result).toBe("done");
  });
});
