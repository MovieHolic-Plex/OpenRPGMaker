import type { DatabaseTab } from "@/editor/panels/database";
import { preloadRuntimeStyles } from "@/app/runtimeStyles";
import { uiLabel } from "@/editor/uiCopy";
import { el } from "@/util/dom";
import { afterBootSettled } from "@/util/bootSettled";
import { isTopModal, registerModal, unregisterModal } from "@/editor/ui/modalStack";
import { store } from "@/project/store";
import { pendingLazyBundledTilesetIds, preloadPendingLazyBundledTilesets } from "@/project/bundledTilesetDiff";
import { preloadBundledTilesetDefinitions } from "@/project/defaults/defaultAssets";
import { hasPendingDefaultTilesets, pendingDefaultTilesetBuilder } from "@/project/defaults/lazyDefaultTilesets";
import { yieldToIdleSlice } from "@/util/yieldToTask";

/**
 * 자료집 본문은 수 MB 편집 표면이다. 편집기 첫 화면 그래프에는 넣지 않는다.
 * 대신 편집기 메뉴가 올라오면 바로 미리 읽는다. 클릭 때는 이미 있는 본문을 연다.
 * 아직 못 읽었으면 창부터 띄우고, 실패는 삼키지 않는다.
 */

type DatabaseModalModule = typeof import("@/editor/panels/databaseModal");
type OpenOptions = { readonly onClose: () => void };
type OpenRequest = { readonly serial: number; readonly tab?: DatabaseTab; readonly options?: OpenOptions };

let modulePromise: Promise<DatabaseModalModule> | null = null;
let readyModule: DatabaseModalModule | null = null;
let prefetchScheduled = false;
let shell: HTMLElement | null = null;
let shellToken = 0;
let shellOpener: HTMLElement | null = null;
let requestSerial = 0;
let pending: OpenRequest | null = null;

function loadDatabaseModal(): Promise<DatabaseModalModule> {
  if (readyModule) return Promise.resolve(readyModule);
  if (!modulePromise) {
    modulePromise = import("@/editor/panels/databaseModal").then((mod) => {
      readyModule = mod;
      // 부팅 직후 visibility:hidden DOM 모달을 body 에 마운트하면 2.5MB CSS(:has() 수백 개)의
      // 전체 스타일 재계산 + en 로케일 domTranslator 스파이크(450~700ms)가 터진다.
      // 모듈 청크만 미리 받아 두고 DOM 생성은 실제 클릭 경로(opening shell + deferInitialBody)에 맡긴다.
      return mod;
    }).catch((error: unknown) => {
      modulePromise = null;
      throw error;
    });
  }
  return modulePromise;
}

const TILESET_DEPENDENT_TABS = new Set<DatabaseTab>([
  "tilesets",
  "spatialTiles",
  "tilesetAutotile",
  "tilesetUnlabeled",
  "tilesetSpaces",
  "scratchConcepts",
  "structureKits",
  "spatialObjects",
  "spatialThemes",
  "spatialSpaces",
  "spatialPlaces",
  "spatialRegions",
  "spatialWorlds",
]);

function needsTilesetsForTab(tab?: DatabaseTab): boolean {
  return tab !== undefined && TILESET_DEPENDENT_TABS.has(tab);
}

function hasPendingLazyTilesets(): boolean {
  const project = store.getCurrent();
  return !!project && (hasPendingDefaultTilesets(project.tilesets) || pendingLazyBundledTilesetIds(project.tilesets).length > 0);
}

let tilesetPreloadPromise: Promise<void> | null = null;

/** 지연 번들 타일셋 정의를 백그라운드에서 미리 읽는다. 일반 탭(파티·기술·몬스터·시스템 등)은 이 완료를 기다리지 않고 즉시 연다. */
function preloadLazyTilesets(): Promise<void> {
  const project = store.getCurrent();
  if (!project || !hasPendingLazyTilesets()) return Promise.resolve();
  if (tilesetPreloadPromise) return tilesetPreloadPromise;
  const pendingDefaults = hasPendingDefaultTilesets(project.tilesets)
    ? Object.keys(project.tilesets).filter((id) => Boolean(pendingDefaultTilesetBuilder(project.tilesets, id)))
    : [];
  const diffPreload = preloadPendingLazyBundledTilesets(project.tilesets);
  const defaultPreload = pendingDefaults.length > 0 ? preloadBundledTilesetDefinitions(pendingDefaults) : null;
  const waits: Promise<unknown>[] = [];
  if (diffPreload) waits.push(diffPreload);
  if (defaultPreload) waits.push(defaultPreload);
  if (waits.length === 0) return Promise.resolve();
  tilesetPreloadPromise = Promise.all(waits).then(() => undefined).finally(() => {
    tilesetPreloadPromise = null;
  });
  return tilesetPreloadPromise;
}

/** 타일셋 의존 탭일 때만 지연 번들 타일셋 정의 완료를 기다린다. 그 외 탭은 자료집 본문만 즉시 연다. */
function loadDatabaseModalForTab(tab?: DatabaseTab): Promise<DatabaseModalModule> {
  if (!needsTilesetsForTab(tab)) {
    if (hasPendingLazyTilesets()) void preloadLazyTilesets().catch(() => {});
    return loadDatabaseModal();
  }
  if (!hasPendingLazyTilesets()) return loadDatabaseModal();
  return Promise.all([loadDatabaseModal(), preloadLazyTilesets()]).then(([mod]) => mod);
}

function runningUnderTest(): boolean {
  const env = import.meta.env as { readonly VITEST?: boolean; readonly MODE?: string };
  return env.VITEST === true || env.MODE === "test";
}

/** 편집기 메뉴가 잡히면 바로 읽기 시작한다. idle 까지 미루면 클릭이 먼저다. */
export function scheduleDatabaseModalPrefetch(): void {
  if (prefetchScheduled || modulePromise || readyModule) return;
  if (runningUnderTest()) return;
  if (typeof window === "undefined") return;
  prefetchScheduled = true;
  const start = (): void => {
    void loadDatabaseModal().catch(() => {
      // 미리 읽기 실패는 클릭 때 다시 시도한다. loadDatabaseModal 이 약속을 비워 둔다.
    });
  };
  // 지금 프레임의 첫 그림은 넘기고, 그 다음부터는 기다리지 않는다.
  // 부팅 중이면 첫 화면(부팅 로더 걷힘) 뒤로 미룬다 — 자료집 묶음 읽기·숨은 창 만들기(약 0.3~0.5s)가 편집 화면이 뜨기 전 메인 스레드를
  // 쓰던 것을 뒤로 옮긴다(2026-10-15 실측, 웜 부팅). 그 사이 자료집을 먼저 누르면 클릭 경로가 본문을 읽고 연다(위 머리말).
  const afterFirstFrame = (): void => {
    void yieldToIdleSlice(2_500).then(start);
  };
  afterBootSettled(afterFirstFrame);
}

scheduleDatabaseModalPrefetch();

function databaseLabel(): string {
  return uiLabel("database");
}

function dismissShell(token: number): void {
  if (token !== shellToken) return;
  shellToken += 1;
  if (shell) {
    unregisterModal(shell);
    if (shell.contains(document.activeElement) && shellOpener?.isConnected) shellOpener.focus();
    shell.remove();
  }
  shell = null;
  shellOpener = null;
  pending = null;
}

function mountOpeningShell(): number {
  if (shell?.isConnected) return shellToken;
  const token = ++shellToken;
  const label = databaseLabel();
  const status = el("p", {
    text: "자료집을 여는 중…",
    dataset: { testid: "database-modal-opening-status" },
  });
  const close = el("button", {
    text: "닫기",
    attrs: { type: "button" },
    dataset: { testid: "database-modal-opening-close" },
    on: { click: () => dismissShell(token) },
  }) as HTMLButtonElement;
  const panel = el("section", {
    attrs: {
      role: "dialog",
      "aria-modal": "true",
      "aria-busy": "true",
      "aria-label": label,
      style: [
        "background:var(--bg-raised)",
        "color:var(--text-1)",
        "border-radius:var(--radius-l)",
        "padding:28px 32px",
        "min-width:min(420px, calc(100vw - 48px))",
        "box-shadow:var(--shadow-modal)",
        "display:grid",
        "gap:12px",
        "justify-items:start",
      ].join(";"),
    },
    children: [
      el("h2", { text: label, attrs: { style: "margin:0;font-size:18px;font-weight:650" } }),
      status,
      close,
    ],
  });
  const backdrop = el("div", {
    attrs: {
      role: "presentation",
      style: "position:fixed;inset:0;z-index:var(--z-app-modal);display:grid;place-items:center;background:rgba(24,22,18,.18);padding:16px",
    },
    dataset: { testid: "database-modal-opening" },
    children: [panel],
  });
  backdrop.addEventListener("mousedown", (event) => {
    if (event.target === backdrop && isTopModal(backdrop)) dismissShell(token);
  });
  shellOpener = document.activeElement instanceof HTMLElement ? document.activeElement : null;
  document.body.append(backdrop);
  registerModal(backdrop, () => dismissShell(token));
  close.focus();
  shell = backdrop;
  return token;
}

function showOpeningFailure(token: number): void {
  if (token !== shellToken || !shell?.isConnected) return;
  const status = shell.querySelector<HTMLElement>("[data-testid='database-modal-opening-status']");
  if (status) status.textContent = "자료집을 열지 못했습니다. 다시 시도해 주세요.";
  const panel = shell.querySelector("section");
  if (!panel || panel.querySelector("[data-testid='database-modal-opening-retry']")) return;
  panel.setAttribute("aria-busy", "false");
  const request = pending;
  panel.append(el("button", {
    text: "다시 열기",
    attrs: { type: "button" },
    dataset: { testid: "database-modal-opening-retry" },
    on: {
      click: () => {
        dismissShell(token);
        openDatabaseModalLazy(request?.tab, request?.options);
      },
    },
  }));
}

function finishOpen(token: number, serial: number, mod: DatabaseModalModule): void {
  const current = pending;
  if (!current || token !== shellToken || serial !== current.serial) return;
  dismissShell(token);
  try {
    mod.openDatabaseModal(current.tab, { ...current.options, deferInitialBody: true });
  } catch {
    pending = current;
    showOpeningFailure(mountOpeningShell());
  }
}

export function openDatabaseModalLazy(
  initialTab?: DatabaseTab,
  options?: OpenOptions,
): void {
  const serial = ++requestSerial;
  pending = { serial, tab: initialTab, options };
  void preloadRuntimeStyles();
  const mustWaitTilesets = needsTilesetsForTab(initialTab) && hasPendingLazyTilesets();
  // 미리 읽어 둔 본문은 껍데기 없이 바로 연다(타일셋 의존 탭에 지연 번들 타일셋이 남았을 때만 껍데기를 띄운다).
  if (readyModule && !mustWaitTilesets) {
    if (hasPendingLazyTilesets()) void preloadLazyTilesets().catch(() => {});
    try {
      if (shell) dismissShell(shellToken);
      readyModule.openDatabaseModal(initialTab, { ...options, deferInitialBody: true });
      pending = null;
    } catch {
      pending = { serial, tab: initialTab, options };
      showOpeningFailure(mountOpeningShell());
    }
    return;
  }
  // 이미 열린 자료집은 본문만 갈아탄다. 여는 중 껍데기를 겹치지 않는다.
  if (document.querySelector("[data-testid='database-modal']")) {
    void loadDatabaseModalForTab(initialTab).then((mod) => {
      if (serial !== pending?.serial) return;
      mod.openDatabaseModal(initialTab, options);
      pending = null;
    }).catch(() => {
      if (serial === pending?.serial) showOpeningFailure(mountOpeningShell());
    });
    return;
  }
  const token = mountOpeningShell();
  void loadDatabaseModalForTab(initialTab).then((mod) => {
    finishOpen(token, serial, mod);
  }).catch(() => {
    if (serial === pending?.serial) showOpeningFailure(token);
  });
}

/** 열려 있는 자료집 창이 있으면 닫기 요청을 보낸다(미저장 편집이 있으면 기존 확인 절차를 따른다). */
export function closeDatabaseModalLazyIfOpen(): void {
  if (shell?.isConnected) dismissShell(shellToken);
  if (readyModule && typeof document !== "undefined" && document.querySelector("[data-testid='database-modal']")) {
    readyModule.requestDatabaseModalClose("backdrop");
  }
}
