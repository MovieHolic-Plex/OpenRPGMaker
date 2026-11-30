/** @vitest-environment happy-dom */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import type { StartPlayGameOptions } from "@/app/mode";

const modeMocks = vi.hoisted(() => ({
  startPlayGame: vi.fn(),
  destroyGame: vi.fn(),
}));

vi.mock("@/app/mode", () => modeMocks);
vi.mock("@/assets/bundledAssetWarmup", () => ({ warmBundledPlayAssets: vi.fn() }));
vi.mock("@/player/runtimeJuice", () => ({ emitRuntimeJuice: vi.fn(() => ({})) }));
vi.mock("@/player/audio", () => ({
  getAudioEngine: vi.fn(() => ({ setQaInstrumentation: vi.fn(), unlock: vi.fn() })),
  playAudioCommand: vi.fn(),
  stopAudioCommand: vi.fn(),
  // 테스트 플레이 창은 BGM 재생 실패를 구독한다(#4971) — 구독 해제 함수만 돌려준다.
  subscribeAudioFailures: vi.fn(() => () => undefined),
}));
vi.mock("@/player/runtimeDebugPanel", () => ({
  renderRuntimeDebugPanel: () => document.createElement("div"),
}));

import { AUTHORING_TEST_BOOT_SUCCESS_EVENT } from "@/editor/authoringJourney";
import { closeTestPlayModal, openTestPlayModal } from "@/editor/panels/testPlayModal";
import {
  STALE_MODULE_RELOAD_KEY,
  clearStaleModuleReloadMark,
} from "@/app/moduleLoadRecovery";
import { clearRecentPlayBootDiagnosticsForTest } from "@/player/playBootDiagnostics";
import { setExportedProject, store as exportProjectStore } from "@/player/exportProjectStoreShim";
import { renderPlayer, teardownPlayer } from "@/player/player";
import { createBlankProject } from "@/project/defaults";
import type { PlaySession } from "@/project/session";
import { store } from "@/project/store";
import type { EventPage, GameEvent } from "@/project/types";

const AUTO_START_KEY = "oprn:test-play-auto-start";

// 가짜 타이머를 켠 테스트도 감시 시한은 **진짜 시계**로 재야 한다. 가짜 시계를 30초 밀면
// 가짜 setTimeout 으로 걸어 둔 감시 시한이 먼저 터져 자기가 기다리는 변화를 못 본다.
const realSetTimeout = globalThis.setTimeout.bind(globalThis);
const realClearTimeout = globalThis.clearTimeout.bind(globalThis);
// 신호 기다림의 진짜 시계 상한. CI 샤드가 무거우면(같은 샤드 워커 OOM) 30초 가짜 시계 밀기만 5초를 넘었다(2026-11-30 #5537
// related-tests(5): 같은 파일 다른 테스트도 1.3~1.7배 느려졌고 이 한 건이 5.8초로 떨어졌다). CI testTimeout(30초) 안에서 넉넉히 둔다.
const SIGNAL_WAIT_MS = 15_000;

type FakeScene = {
  applySession: () => void;
  getSession: () => undefined;
  refreshRuntimeSurfaces: () => void;
  sys: { settings: { status: number } };
};

type FakeGame = {
  destroy: ReturnType<typeof vi.fn>;
  registry: { set: ReturnType<typeof vi.fn> };
  events: { once: ReturnType<typeof vi.fn>; off: ReturnType<typeof vi.fn> };
  scene: { getScene: () => FakeScene };
};

function memoryStorage(): Storage {
  const values = new Map<string, string>();
  return {
    get length() {
      return values.size;
    },
    clear: () => values.clear(),
    getItem: (key) => values.get(key) ?? null,
    key: (index) => Array.from(values.keys())[index] ?? null,
    removeItem: (key) => void values.delete(key),
    setItem: (key, value) => void values.set(key, value),
  };
}

function fakeGame(status: number): FakeGame {
  const scene: FakeScene = {
    applySession: () => undefined,
    getSession: () => undefined,
    refreshRuntimeSurfaces: () => undefined,
    sys: { settings: { status } },
  };
  return {
    destroy: vi.fn(),
    registry: { set: vi.fn() },
    events: { once: vi.fn(), off: vi.fn() },
    scene: { getScene: () => scene },
  };
}

function deferred<T>(): {
  readonly promise: Promise<T>;
  readonly resolve: (value: T) => void;
  readonly reject: (reason: unknown) => void;
} {
  let resolve!: (value: T) => void;
  let reject!: (reason: unknown) => void;
  const promise = new Promise<T>((nextResolve, nextReject) => {
    resolve = nextResolve;
    reject = nextReject;
  });
  return { promise, resolve, reject };
}

function nextBootSuccess(): Promise<void> {
  return new Promise((resolve, reject) => {
    const ready = () => { realClearTimeout(timeout); resolve(); };
    const timeout = realSetTimeout(() => {
      window.removeEventListener(AUTHORING_TEST_BOOT_SUCCESS_EVENT, ready);
      reject(new Error("Boot success signal missing"));
    }, SIGNAL_WAIT_MS);
    window.addEventListener(AUTHORING_TEST_BOOT_SUCCESS_EVENT, ready, { once: true });
  });
}

function nextRecoveryPanel(): Promise<HTMLElement> {
  const existing = document.querySelector<HTMLElement>("[data-testid='play-recovery-panel']");
  if (existing) return Promise.resolve(existing);
  return new Promise((resolve, reject) => {
    const timeout = realSetTimeout(() => {
      observer.disconnect();
      reject(new Error("복구 패널이 나타나지 않았습니다."));
    }, SIGNAL_WAIT_MS);
    const observer = new MutationObserver(() => {
      const panel = document.querySelector<HTMLElement>("[data-testid='play-recovery-panel']");
      if (!panel) return;
      realClearTimeout(timeout);
      observer.disconnect();
      resolve(panel);
    });
    observer.observe(document.body, { childList: true, subtree: true });
  });
}

function recoveryReason(): string {
  return document.querySelector<HTMLElement>("[data-testid='play-recovery-reason']")?.textContent ?? "";
}

// 자율 이동 + 자동 실행을 저작한 이벤트. 안전 모드가 실제로 무엇을 걷어내는지 보는 표본.
function autonomousAutoRunEvent(): GameEvent {
  const page: EventPage = {
    id: "page-auto",
    name: "자동 실행",
    conditions: [],
    graphic: {},
    trigger: { kind: "auto" },
    priority: "below",
    movement: { type: "random", speed: 3, frequency: 3 },
    commands: [],
  };
  return {
    id: "event-auto",
    x: 2,
    y: 2,
    trigger: { kind: "auto" },
    commands: [],
    pages: [page],
  };
}

beforeEach(() => {
  const storage = memoryStorage();
  storage.setItem(AUTO_START_KEY, "1");
  Object.defineProperty(window, "localStorage", { configurable: true, value: storage });
  Object.defineProperty(globalThis, "localStorage", { configurable: true, value: storage });
  const session = memoryStorage();
  Object.defineProperty(window, "sessionStorage", { configurable: true, value: session });
  Object.defineProperty(globalThis, "sessionStorage", { configurable: true, value: session });
  clearStaleModuleReloadMark(session);
  store.replaceProject(createBlankProject());
  vi.spyOn(store, "flush").mockResolvedValue({ kind: "not-configured" });
  modeMocks.startPlayGame.mockReset();
  modeMocks.destroyGame.mockReset();
  clearRecentPlayBootDiagnosticsForTest();
});

afterEach(() => {
  vi.useRealTimers();
  closeTestPlayModal();
  vi.restoreAllMocks();
});

// 한 테스트가 신호를 두 번(복구 패널 → 다시 부팅) 기다릴 수 있다 — 두 대기와 준비 시간을 모두 담는다.
describe("test play boot recovery", { timeout: SIGNAL_WAIT_MS * 2 + 15_000 }, () => {
  it("shows the thrown boot reason in the recovery panel", async () => {
    const recovery = nextRecoveryPanel();
    modeMocks.startPlayGame.mockRejectedValueOnce(new Error("WebGL 컨텍스트 생성 실패"));

    await openTestPlayModal();
    await recovery;

    expect(recoveryReason()).toContain("WebGL 컨텍스트 생성 실패");
  });

  it("reloads once when PlayScene's hashed chunk fails to fetch", async () => {
    const reloaded = deferred<void>();
    const timeout = realSetTimeout(() => reloaded.reject(new Error("Reload signal missing")), 5_000);
    const reload = vi.fn(() => reloaded.resolve());
    vi.spyOn(window.location, "reload").mockImplementation(reload);
    modeMocks.startPlayGame.mockRejectedValueOnce(
      new TypeError("Failed to fetch dynamically imported module: http://mdc-server:9888/assets/PlayScene-Dga2dGc8.js"),
    );

    try {
      await openTestPlayModal();
      await reloaded.promise;
    } finally { realClearTimeout(timeout); }
    expect(reload).toHaveBeenCalledOnce();

    expect(window.sessionStorage.getItem(STALE_MODULE_RELOAD_KEY)).toBe("1");
    expect(document.querySelector("[data-testid='play-recovery-panel']")).toBeNull();
  });

  it("shows a reload action after a stale-chunk reload already happened", async () => {
    window.sessionStorage.setItem(STALE_MODULE_RELOAD_KEY, "1");
    const recovery = nextRecoveryPanel();
    modeMocks.startPlayGame.mockRejectedValueOnce(
      new TypeError("Failed to fetch dynamically imported module: http://mdc-server:9888/assets/PlayScene-Dga2dGc8.js"),
    );

    await openTestPlayModal();
    await recovery;

    expect(recoveryReason()).toContain("PlayScene-Dga2dGc8.js");
    expect(document.querySelector("[data-testid='play-recovery-reload']")).not.toBeNull();
  });

  it("shows a recovery panel when waiting for PlayScene times out", async () => {
    vi.useFakeTimers();
    modeMocks.startPlayGame.mockResolvedValueOnce(fakeGame(0));
    const recovery = nextRecoveryPanel();

    vi.spyOn(window, "requestAnimationFrame").mockImplementation(callback => { callback(0); return 1; });
    await openTestPlayModal();
    await vi.advanceTimersByTimeAsync(30_000);
    await recovery;

    expect(recoveryReason()).toContain("timeout");
    expect(document.querySelector("[data-testid='play-recovery-retry']")).not.toBeNull();
  });

  it("starts a fresh boot attempt when retry is clicked", async () => {
    modeMocks.startPlayGame
      .mockRejectedValueOnce(new Error("첫 부팅 실패"))
      .mockResolvedValueOnce(fakeGame(5));
    const recovery = nextRecoveryPanel();

    await openTestPlayModal();
    await recovery;
    const booted = nextBootSuccess();
    document.querySelector<HTMLButtonElement>("[data-testid='play-recovery-retry']")?.click();
    await booted;

    expect(modeMocks.startPlayGame).toHaveBeenCalledTimes(2);
  });

  it("boots the repaired project and reports a dangling start-map repair", async () => {
    const project = createBlankProject();
    const expectedMapId = Object.keys(project.maps)[0]!;
    project.startMapId = "missing-start-map";
    store.replaceProject(project);
    let bootSession: PlaySession | undefined;
    let bootProjectStartMapId = "";
    modeMocks.startPlayGame.mockImplementation(async (_host: HTMLElement, session: PlaySession | undefined, _options: StartPlayGameOptions) => {
      bootSession = session;
      bootProjectStartMapId = store.getCurrent().startMapId;
      return fakeGame(5);
    });
    const booted = nextBootSuccess();

    await openTestPlayModal();
    await booted;

    expect(bootProjectStartMapId).toBe(expectedMapId);
    expect(bootSession?.currentMapId).toBe(expectedMapId);
    expect(document.querySelector("[data-testid='toast']")?.textContent).toContain("missing-start-map");
  });

  it("creates the session from the repaired project without snapshot support", async () => {
    const project = createBlankProject();
    const expectedMapId = Object.keys(project.maps)[0]!;
    project.startMapId = "missing-start-map";
    store.replaceProject(project);
    Object.defineProperty(store, "beginReadOnlyProjectSnapshot", {
      configurable: true,
      value: undefined,
    });
    let bootSession: PlaySession | undefined;
    modeMocks.startPlayGame.mockImplementation(async (_host: HTMLElement, session: PlaySession | undefined) => {
      bootSession = session;
      return fakeGame(5);
    });
    const host = document.createElement("div");
    document.body.append(host);

    try {
      await new Promise<void>((resolve) => {
        renderPlayer(host, { autoStartRun: true, onPlayBootSuccess: resolve });
      });

      expect(bootSession?.currentMapId).toBe(expectedMapId);
    } finally {
      teardownPlayer();
      delete (store as { beginReadOnlyProjectSnapshot?: unknown }).beginReadOnlyProjectSnapshot;
      host.remove();
    }
  });

  it("exposes an idempotent repaired-project snapshot in the export store", () => {
    const original = createBlankProject();
    const repaired = structuredClone(original);
    repaired.startMapId = "repaired-start-map";
    setExportedProject(original);

    const release = exportProjectStore.beginReadOnlyProjectSnapshot(repaired);

    expect(exportProjectStore.getCurrent()).not.toBe(repaired);
    expect(exportProjectStore.getCurrent().startMapId).toBe("repaired-start-map");
    release();
    expect(exportProjectStore.getCurrent()).toBe(original);
    release();
    expect(exportProjectStore.getCurrent()).toBe(original);
  });

  it("does not let a stale failed run paint a recovery panel over a newer run", async () => {
    const firstBoot = deferred<FakeGame>();
    modeMocks.startPlayGame
      .mockImplementationOnce(() => firstBoot.promise)
      .mockResolvedValueOnce(fakeGame(5));

    await openTestPlayModal();
    const booted = nextBootSuccess();
    document.querySelector<HTMLButtonElement>("[data-testid='test-play-restart']")?.click();
    await booted;
    const lateError = new Error("늦게 도착한 실패");
    const caught = deferred<void>();
    const timeout = realSetTimeout(() => caught.reject(new Error("Late rejection was not handled")), 5_000);
    const originalError = console.error;
    vi.spyOn(console, "error").mockImplementation((...args) => {
      originalError(...args);
      if (args.includes(lateError)) caught.resolve();
    });
    firstBoot.reject(lateError);
    try { await caught.promise; } finally { realClearTimeout(timeout); }

    expect(modeMocks.startPlayGame).toHaveBeenCalledTimes(2);
    expect(document.querySelector("[data-testid='play-recovery-panel']")).toBeNull();
  });

  it("refuses to boot Phaser and names the blocker when the project has no maps", async () => {
    const project = createBlankProject();
    project.maps = {};
    project.startMapId = "";
    store.replaceProject(project);
    const recovery = nextRecoveryPanel();

    await openTestPlayModal();
    await recovery;

    // 사람이 읽는 문구 대신 예비검사의 기계 코드를 박아 둔다.
    expect(recoveryReason()).toContain("no-maps");
    expect(modeMocks.startPlayGame).not.toHaveBeenCalled();
    // 안전 모드로도 뒤집질 수 없는 상태니 그 버튼을 내밀지 않는다.
    expect(document.querySelector("[data-testid='play-recovery-safe-mode']")).toBeNull();
    expect(document.querySelector("[data-testid='play-recovery-retry']")).not.toBeNull();
  });

  it("suppresses autonomous movement and auto-run events when safe mode is chosen", async () => {
    const project = createBlankProject();
    project.maps[project.startMapId]!.events = [autonomousAutoRunEvent()];
    store.replaceProject(project);
    let bootedTriggerKinds: readonly string[] = [];
    let bootedMovementType = "";
    modeMocks.startPlayGame
      .mockRejectedValueOnce(new Error("자동 실행 이벤트가 부팅을 잡아먹었습니다"))
      .mockImplementationOnce(async () => {
        const runtime = store.getCurrent();
        const booted = runtime.maps[runtime.startMapId]!.events[0]!;
        bootedTriggerKinds = [booted.trigger.kind, booted.pages![0]!.trigger.kind];
        bootedMovementType = booted.pages![0]!.movement.type;
        return fakeGame(5);
      });
    const recovery = nextRecoveryPanel();

    await openTestPlayModal();
    await recovery;
    const booted = nextBootSuccess();
    document.querySelector<HTMLButtonElement>("[data-testid='play-recovery-safe-mode']")?.click();
    await booted;

    expect(bootedTriggerKinds).toEqual(["action", "action"]);
    expect(bootedMovementType).toBe("fixed");
  });
});
