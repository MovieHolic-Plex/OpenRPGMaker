import { mainMark } from "./startupTiming";
import { existsSync, lstatSync, realpathSync } from "node:fs";
import { readFile } from "node:fs/promises";
import { startLocalProjectServer, type LocalProjectServer } from "../serve/runtime";
import { normalizeTeamUrl } from "../serve/localNetwork";
import { basename, join, resolve } from "node:path";
import { BrowserWindow, Menu, app, clipboard, dialog, ipcMain, nativeTheme, shell, type IpcMainInvokeEvent, type MessageBoxOptions } from "electron";
import { OPRN_APP_SCHEME, OPRN_CHANNELS } from "../shared/channels";
import { shouldBlockBrowserAppCommand } from "../shared/appCommand";
import { allowFolderSwitch, folderSwitchFlushOk, isAppRendererFrame, type FolderSwitchFlush } from "../shared/folderSwitch";
import { isWindowControlAction, windowChromeFor, type WindowState } from "../shared/windowControl";
import { registerIpcHandlers } from "./ipc";
import { PRODUCT_BRAND } from "../../src/brand";
import { AGENT_CHANNELS, createAgentHost, dispatchAgentChannel, type AgentHost } from "./agentHost";
import { registerAssetBrowser } from "./assetBrowser";
import { acceptStoreDeepLink, registerAssetStore } from "./assetStore";
import { isInstallingAppUpdate, peekPendingUpdateSplashVersion, registerAppUpdate, takePendingUpdateReopenDirs } from "./appUpdate";
import { shortVersion } from "../shared/appUpdate";
import { findStoreDeepLinkArg } from "../../src/assetStore/deepLink";
import { electronUserArgIndex, inspectCliProjectArgs, inspectCurrentCliProject, projectDirFromOpenPath } from "./cliProject";
import { decideAfterCloseFlush, decideCloseResponse, type CloseSaveMode } from "../shared/closeFlow";
import { planWindowReload } from "../shared/reloadFlow";
import { planRendererCrashRecovery } from "./rendererCrashPolicy";
import { chosenDirectory, directoryDialogParent, directoryDialogProperties, pickAppWindow } from "./directoryDialog";
import { registerAppProtocol, registerAssetProtocol } from "./protocols";
import { captureLastViewBeforeClose, forgetLastViewWindow, markEditorLeft, markEditorSettled, readLastView, scheduleLastViewAfterSave } from "./lastView";
import { firstShowSteps } from "./windowShow";
import { SessionConsumerClosed, createProjectSessionRegistry } from "./sessions";
import { startCompanionServer, type CompanionServer } from "./companion";
import { acceptMenuFolder, prepareNewProjectDir } from "./newProjectDir";
import { describeRecentProjects, forgetRecentProject, listRecentProjects, listRecentTeams, recentProjectCoverSource, recentProjectDir, rememberRecentProject, rememberRecentTeam, renameRecentEntry, suggestProjectDir, writeRecentProjectCover } from "./recent";
import { containsPath, inspectProjectFolder, validateRecentFolder } from "./projectFolderPath";
import { duplicateProjectFolder } from "./duplicateProject";
import { filterRecentProjects } from "../shared/recentProjects";
import { openTeamWindow } from "./teamWindow";
import type { Splash } from "./splash";
import { peekPendingProjectDir, rendererDirectory, takePendingOpenFiles, windowIconPath, type BootContext, type SecondInstanceLaunch } from "./bootContext";
import type { JoinTeamResult } from "../shared/start";
import { TEAM_COLLAB_ENABLED } from "../shared/teamCollab";

// 앱 본체(dist-electron/app.cjs). 시작 입구 boot.ts(dist-electron/main.cjs)가 app ready 뒤 스플래시를 띄우고 이 파일을 읽어
// startApp 을 부른다. ready 전에 해야 하는 일(스킴 권한·한 번만 실행·링크 받아 두기)은 입구에 있다.

// ── 「에디터에서 열기」 링크(oprn://store/install?…) ─────────────────────────────
// 판정은 src/assetStore/deepLink.ts(순수), 받은 뒤 처리는 assetStore.ts 의 acceptStoreDeepLink. openwiki/asset-store.md.
const DEEP_LINK_SCHEME = "oprn";

/** OS 에 oprn: 처리기로 등록한다. 개발 실행은 OPRN_REGISTER_PROTOCOL=1 일 때만(개발 빌드가 사용자 등록을 빼앗지 않게). */
function registerDeepLinkProtocol(): void {
  try {
    if (!process.defaultApp) app.setAsDefaultProtocolClient(DEEP_LINK_SCHEME);
    else if (process.env.OPRN_REGISTER_PROTOCOL === "1" && process.argv[1]) {
      app.setAsDefaultProtocolClient(DEEP_LINK_SCHEME, process.execPath, [resolve(process.argv[1])]);
    }
  } catch (error) {
    console.warn("[store-link] oprn: 링크 처리기를 등록하지 못했습니다:", error);
  }
}

mainMark("modulesEvaluated");
const sessions = createProjectSessionRegistry();
const hosting = new Set<string>();
const teamHosts = new Map<string, LocalProjectServer>();
let companionServer: CompanionServer | null = null;
/** 에이전트 모드(실험). 패널이 처음 부를 때 만든다 — 꺼 둔 사용자에게는 포트도 프로세스도 생기지 않는다. */
let agentHost: AgentHost | null = null;
function agentMcpScript(): string | null {
  return [
    join(process.resourcesPath ?? "", "app.asar.unpacked", "dist-electron", "oprn-agent-mode-mcp.mjs"),
    join(app.getAppPath(), "dist-electron", "oprn-agent-mode-mcp.mjs"),
    // dist-electron/main.cjs 를 직접 띄우면 앱 경로가 dist-electron 자체다 — 번들 옆을 본다.
    join(__dirname, "oprn-agent-mode-mcp.mjs"),
    join(app.getAppPath(), "scripts", "oprn-agent-mode-mcp.mjs"),
  ].find((candidate) => existsSync(candidate)) ?? null;
}
/** 윈도는 %LOCALAPPDATA%\\OPRN Studio\\agents(로밍 프로필에 수백 MB 를 싣지 않는다), 그 밖은 앱 데이터 폴더. */
function agentsInstallDir(): string {
  const local = process.platform === "win32" ? process.env.LOCALAPPDATA : undefined;
  return local ? join(local, PRODUCT_BRAND, "agents") : join(app.getPath("appData"), PRODUCT_BRAND, "agents");
}
function agentNpmCli(): string | null {
  return [
    join(process.resourcesPath ?? "", "app.asar.unpacked", "dist-electron", "agent-npm", "bin", "npm-cli.js"),
    join(app.getAppPath(), "dist-electron", "agent-npm", "bin", "npm-cli.js"),
    join(__dirname, "agent-npm", "bin", "npm-cli.js"),
  ].find((candidate) => existsSync(candidate)) ?? null;
}
function agentNpmArchive(): string | null {
  return [
    join(process.resourcesPath ?? "", "app.asar.unpacked", "dist-electron", "agent-npm.tgz"),
    join(app.getAppPath(), "dist-electron", "agent-npm.tgz"),
    join(__dirname, "agent-npm.tgz"),
  ].find((candidate) => existsSync(candidate)) ?? null;
}
function requireAgentHost(): AgentHost {
  if (agentHost) return agentHost;
  const script = agentMcpScript();
  if (!script) throw new Error("에이전트 모드 MCP 서버(oprn-agent-mode-mcp.mjs)를 찾지 못했습니다");
  agentHost = createAgentHost({
    // Electron 바이너리를 node 로 돌린다 — 사용자 PC 에 node 가 없어도 된다.
    mcpCommand: { command: process.execPath, args: [script], env: { ELECTRON_RUN_AS_NODE: "1" } },
    workDir: join(app.getPath("userData"), "agent-workspace"),
    installer: {
      agentsDir: agentsInstallDir(),
      npmCli: agentNpmCli(),
      npmArchive: agentNpmArchive(),
      nodeCommand: process.execPath,
      nodeEnv: { ELECTRON_RUN_AS_NODE: "1" },
    },
  });
  return agentHost;
}
/** 첫 실행 스플래시. 부팅 중에 두 번째 실행이 프로젝트를 열면 시작 화면 신호를 기다리지 않고 닫는다. */
let activeSplash: Splash | undefined;
const rendererDir = rendererDirectory();
const windowIcon = windowIconPath(rendererDir);
/** 팀 호스트 포트. 앱을 다시 켜도 팀원이 받은 주소가 그대로 맞도록 고정 범위에서 먼저 찾는다. */
/** @deprecated multi-user team collaboration is not supported yet (2026-10-21). 「팀 협업 시작」이 LAN 에 여는 포트. */
const TEAM_HOST_PORTS = [9840, 9841, 9842, 9843, 9844, 9845, 9846, 9847, 9848, 9849];

const closing = new Set<number>();
const closeFlushWaiters = new Map<number, { requestId: number; finish: (ok: boolean) => void }>();
let nextCloseRequestId = 0;
let closeInProgress = false;
/** 자동 저장은 4초 안에 끝나면 묻지 않고 닫는다. 사용자가 「저장」을 고른 뒤에는 큰 프로젝트의 첫 저장(실측 16초)도 끝나게 더 기다린다. */
const CLOSE_FLUSH_TIMEOUT_MS = { auto: 4_000, save: 30_000 } as const;
const NAVIGATION_FLUSH_TIMEOUT_MS = 60_000;
/** 편집기가 닫기·새로고침 저장 리스너를 붙인 창. 그 전에는 메모리 편집이 없다. */
const flushReady = new Set<number>();
/** 보기 메뉴·개발자 도구 새로고침을 위해 저장 중인 창. 값은 캐시를 무시할지. */
const reloadFlushing = new Map<number, "soft" | "hard">();
const reloadTimers = new Map<number, ReturnType<typeof setTimeout>>();
/** 저장을 마친 직후의 reload() 만, 다른 beforeunload(미적용 초안)가 새로고침을 삼키지 않게 한다. */
const reloadArmed = new Set<number>();
/** 렌더러가 미저장이라 이번 새로고침을 막았다. will-prevent-unload 한 번만 소비한다. */
const unsavedReloadBlock = new Set<number>();
/** 이번 새로고침이 캐시를 무시하는지. 저장이 끝난 뒤의 reload() 까지 유지한다. */
const reloadHard = new Set<number>();
function abandonReloadFlush(id: number): void {
  reloadFlushing.delete(id);
  const timer = reloadTimers.get(id);
  if (timer) clearTimeout(timer);
  reloadTimers.delete(id);
  unsavedReloadBlock.delete(id);
  reloadArmed.delete(id);
}

const RELOAD_BLOCKED_MESSAGE = "저장하지 못해 새로고침하지 않았습니다.";
const RELOAD_BLOCKED_DETAIL = "방금 한 편집이 아직 디스크에 없습니다. 저장이 끝난 뒤 다시 시도해 주세요.";

function performReload(window: BrowserWindow, hard: boolean): void {
  if (window.isDestroyed()) return;
  const id = window.webContents.id;
  // beforeunload 답은 reload() 가 돌아온 뒤에 온다. 막히면 will-prevent-unload 가 이 집합을 본다.
  reloadArmed.add(id);
  if (hard) reloadHard.add(id);
  else reloadHard.delete(id);
  if (hard) window.webContents.reloadIgnoringCache();
  else window.webContents.reload();
  // 이동이 취소되고 이벤트도 없으면 다음 막힘을 통과시키지 않는다.
  setTimeout(() => { reloadArmed.delete(id); }, 10_000);
}

/** 보기 → 새로고침, 그리고 개발자 도구가 막힌 새로고침. 저장이 안전하지 않으면 창을 그대로 둔다. */
function beginReloadFlush(window: BrowserWindow, hard: boolean, becauseDirty = false): void {
  if (window.isDestroyed()) return;
  const id = window.webContents.id;
  const plan = planWindowReload({
    hasSession: sessions.get(id) !== null,
    flushListenerReady: flushReady.has(id),
    closeFlushInProgress: closing.has(id),
    reloadFlushInProgress: reloadFlushing.has(id),
  });
  if (plan === "ignore") return;
  if (hard) reloadHard.add(id);
  else reloadHard.delete(id);
  if (plan === "reload-now") {
    // 미저장인데 저장 리스너·세션이 없으면 바로 새로고침하지 않는다. 그러면 편집이 사라진다.
    if (becauseDirty) {
      void dialog.showMessageBox(window, { type: "warning", message: RELOAD_BLOCKED_MESSAGE, detail: RELOAD_BLOCKED_DETAIL }).catch((error: unknown) => {
        console.warn("[project] 새로고침 안내를 띄우지 못했습니다:", error);
      });
      return;
    }
    performReload(window, hard);
    return;
  }
  reloadFlushing.set(id, hard ? "hard" : "soft");
  window.webContents.send(OPRN_CHANNELS.lifecycleFlushBeforeReload);
  reloadTimers.set(id, setTimeout(() => {
    if (!reloadFlushing.has(id)) return;
    abandonReloadFlush(id);
    if (window.isDestroyed() || closing.has(id)) return;
    void dialog.showMessageBox(window, { type: "warning", message: RELOAD_BLOCKED_MESSAGE, detail: RELOAD_BLOCKED_DETAIL }).catch((error: unknown) => {
      console.warn("[project] 새로고침 안내를 띄우지 못했습니다:", error);
    });
  }, NAVIGATION_FLUSH_TIMEOUT_MS));
}

/** 편집기가 파일 메뉴의 폴더 교체 저장을 받을 수 있다. 문서를 떠나면 지운다. createWindow 보다 위에 둔다. */
const replaceFlushReady = new Set<number>();
/** 그 저장의 보고를 기다리는 창. */
let nextReplaceRequestId = 0;
const replaceFlushWaiters = new Map<number, (requestId: unknown, payload: unknown) => void>();
/** 같은 창에서 폴더 대화상자를 두 번 열지 않는다. */
const folderSwitching = new Set<number>();
const replacingDocument = new Set<number>();
const replacementEditHolds = new Map<number, number>();
const recentFolderChanges = new Set<string>();

function destroyAuxiliaryChildren(): void {
  const children = BrowserWindow.getAllWindows().filter((window) => window.getParentWindow() && !appWindows.has(window));
  for (const child of children) {
    if (!child.isDestroyed()) child.destroy();
  }
}

function requestCloseFlush(window: BrowserWindow, mode: CloseSaveMode): Promise<boolean> {
  if (window.isDestroyed()) return Promise.resolve(true);
  const id = window.webContents.id;
  if (!flushReady.has(id)) return Promise.resolve(true); // 시작 화면 또는 편집기 부팅 전
  const requestId = ++nextCloseRequestId;
  return new Promise((resolve) => {
    const finish = (ok: boolean): void => {
      clearTimeout(timer);
      closeFlushWaiters.delete(id);
      resolve(ok);
    };
    const timer = setTimeout(() => finish(false), CLOSE_FLUSH_TIMEOUT_MS[mode]);
    closeFlushWaiters.set(id, { requestId, finish });
    try {
      window.webContents.send(OPRN_CHANNELS.lifecycleFlushBeforeClose, requestId, mode);
    } catch {
      finish(window.isDestroyed());
    }
  });
}

async function closeWindows(windows: readonly BrowserWindow[], owner: BrowserWindow, quit: boolean): Promise<void> {
  closeInProgress = true;
  const ids = windows.map((window) => window.webContents.id);
  let approved = false;
  try {
    const prepare = async (mode: CloseSaveMode): Promise<boolean> => {
      // During a multi-window Quit, an editor can finish saving before its peers.
      const enabled = windows.filter((window) => !window.isDestroyed() && window.isEnabled());
      try {
        for (const window of enabled) window.setEnabled(false);
        return (await Promise.all(windows.map((window) => requestCloseFlush(window, mode)))).every(Boolean);
      } finally {
        for (const window of enabled) {
          if (!window.isDestroyed()) window.setEnabled(true);
        }
      }
    };

    for (const id of ids) {
      closing.add(id);
      abandonReloadFlush(id);
    }
    // 마지막 화면 캡처는 저장과 함께 시도한다. 닫기를 기다리게 하거나 창을 숨기지 않는다.
    for (const [index, window] of windows.entries()) {
      const session = sessions.get(ids[index]);
      if (session && window.isVisible()) void captureLastViewBeforeClose(window, session.projectDir);
    }

    if (decideAfterCloseFlush("auto", await prepare("auto")) === "confirm") {
      const parent = owner.isDestroyed() ? windows.find((window) => !window.isDestroyed()) : owner;
      if (!parent) return;
      if (parent.isMinimized()) parent.restore();
      parent.show();
      const { response } = await dialog.showMessageBox(parent, {
        type: "warning",
        message: "변경 사항을 저장할까요?",
        detail: quit
          ? "열린 편집기에 자동으로 저장하지 못한 변경 사항이 있습니다. 저장하지 않고 종료하면 저장되지 않은 변경 사항이 사라질 수 있습니다."
          : "자동으로 저장하지 못한 변경 사항이 있습니다. 저장하지 않고 닫으면 저장되지 않은 변경 사항이 사라질 수 있습니다.",
        buttons: ["저장", "저장 안 함", "취소"],
        defaultId: 0,
        cancelId: 2,
        noLink: true,
      });
      const decision = decideCloseResponse(response);
      if (decision === "cancel") return;
      if (decision === "save" && decideAfterCloseFlush("save", await prepare("save")) === "report-failure") {
        if (!parent.isDestroyed()) await dialog.showMessageBox(parent, {
          type: "error",
          message: "변경 사항을 저장하지 못했습니다.",
          detail: "편집 내용을 유지했습니다. 호스트 연결과 저장 상태를 확인하거나 열린 편집기의 변경 사항을 확인해 주세요.",
          buttons: ["확인"],
        });
        return;
      }
    }

    // 닫히는 부모 아래의 보조 창은 Quit을 막지 않는다.
    if (quit) destroyAuxiliaryChildren();
    // 확인을 마친 창은 렌더러의 beforeunload를 다시 거치지 않는다.
    for (const window of windows) {
      if (!window.isDestroyed()) window.destroy();
    }
    approved = true;
  } catch (error) {
    console.warn("[project] 창 닫기에 실패했습니다:", error);
  } finally {
    for (const id of ids) closing.delete(id);
    closeInProgress = false;
    if ((approved && quit) || (process.platform !== "darwin" && BrowserWindow.getAllWindows().length === 0)) app.quit();
  }
}

function installCloseFlow(window: BrowserWindow): void {
  const id = window.webContents.id;
  window.on("close", (event) => {
    if (closeInProgress) { event.preventDefault(); return; }
    if (!flushReady.has(id)) return;
    event.preventDefault();
    void closeWindows([window], window, false);
  });
  window.on("closed", () => {
    forgetLastViewWindow(id);
    abandonReloadFlush(id);
    flushReady.delete(id);
    reloadHard.delete(id);
    closeFlushWaiters.get(id)?.finish(true);
    sessions.close(id);
  });
}

/** 창의 네이티브 상태. 전체화면이 최대화를 덮으므로 둘은 따로 보낸다. */
function windowStateOf(window: BrowserWindow): WindowState {
  return { fullscreen: window.isFullScreen(), maximized: window.isMaximized() };
}

/**
 * 제목줄 방식. Windows·Linux 는 OS 제목줄을 빼고 렌더러가 최소화·최대화·전체화면·닫기 단추를 그린다
 * (전체화면 전환까지 한 줄에 두려면 titleBarOverlay 로는 안 된다 — openwiki/desktop-window-controls.md).
 * macOS 는 신호등을 왼쪽 위에 남기고 제목줄만 숨긴다(오른쪽에 단추를 또 그리지 않는다).
 */
const chrome = windowChromeFor(process.platform);
const chromeOptions: Electron.BrowserWindowConstructorOptions = chrome.drawsOwnButtons
  ? { frame: false }
  : { titleBarStyle: "hiddenInset", trafficLightPosition: { x: 14, y: 16 } };

/** 시작 화면 창이 첫 카드를 그렸다고 알리면 부를 것(webContents id → 보이기). */
const revealOnStartReady = new Map<number, () => void>();
/** 시작 화면이 신호를 못 보내도(옛 렌더러·오류) 첫 페인트 뒤 이만큼 지나면 창을 보인다. */
const START_READY_FALLBACK_MS = 6_000;

/** createWindow 로 만든 앱 창. 스플래시(data: 문서)는 여기 없다. */
const appWindows = new Set<BrowserWindow>();
/** 파일 메뉴가 스플래시·팀 창에 붙지 않도록, 마지막으로 앞에 있던 앱 창. */
let lastAppWindow: BrowserWindow | null = null;
/** 명령줄·macOS open-file 로 이 창에 연 프로젝트. QA 의 OPRN_OPEN_PROJECT_DIR 와 따로 둔다(그 변수는 잠금을 끈다). */
const explicitProjectDir = new WeakMap<BrowserWindow, string>();
/** 한 번이라도 처음 보이기를 탄 창. */
const presentedWindows = new WeakSet<BrowserWindow>();

/** 숨겨 둔 창을 처음 보인다. 순서는 windowShow.ts — 강제 전체화면 없이 기본 창 모드로 보인다. */
function presentAppWindow(window: BrowserWindow): void {
  if (window.isDestroyed() || presentedWindows.has(window)) return;
  presentedWindows.add(window);
  for (const step of firstShowSteps(process.platform)) {
    if (window.isDestroyed()) return;
    if (step === "fullscreen") window.setFullScreen(true);
    else window.show();
  }
}

function opensStartScreen(projectDir: string | undefined): boolean {
  return process.env.OPRN_SMOKE_PAGE === undefined && projectDir === undefined && process.env.OPRN_OPEN_PROJECT_DIR === undefined;
}

function bootProjectDirOf(window: BrowserWindow): string | undefined {
  return explicitProjectDir.get(window) ?? process.env.OPRN_OPEN_PROJECT_DIR;
}

function isStartScreenBoot(window: BrowserWindow): boolean {
  return process.env.OPRN_SMOKE_PAGE === undefined && bootProjectDirOf(window) === undefined && sessions.get(window.webContents.id) === null;
}

function warnIgnoredCliPaths(ignored: readonly string[]): void {
  for (const path of ignored) console.warn(`[project] 명령줄 경로를 열지 않았습니다 (project.sqlite 가 있는 폴더가 아님): ${path}`);
}

function safeRealpath(dir: string): string {
  try { return realpathSync(dir); } catch { return resolve(dir); }
}

/**
 * 창을 만든다. 처음 뜨는 창은 스플래시(splash.ts)와 짝을 이룬다 — 숨긴 채 준비하고, 시작 화면이 첫 카드를 그렸다고 알리면
 * 보이며 스플래시를 닫는다. 그 전에 문서를 못 불러오면 스플래시가 오류를 보인다. 스플래시가 없는 창(두 번째 창·QA 진입점)은
 * 예전처럼 첫 페인트(ready-to-show)에 보인다. deferLoad 면 문서는 loadWindowContent 로 따로 싣는다(앱 시작 때 창 객체만 먼저 만든다).
 */
function createWindow(options: { readonly splash?: () => Splash | undefined; readonly deferLoad?: boolean; readonly projectDir?: string } = {}): BrowserWindow {
  const splash = (): Splash | undefined => options.splash?.();
  const window = new BrowserWindow({
    width: 1280,
    height: 800,
    minWidth: 1100,
    minHeight: 600,
    show: false,
    // 창 크기가 바뀌는 순간에 다른 색이 비치지 않게 문서 바탕색과 맞춘다 — 시작 화면은 어두운 #111214(startScreen.css),
    // 편집기는 tokens.css --bg-base. 어두운 OS 에서는 편집기 다크 토큰(--bg-base = #1C1C1E)과 같은 색으로 시작한다 —
    // 흰 바탕이 먼저 번쩍이면 앱을 열자마자 흰 화면이 보인다(2026-11-01 실측).
    backgroundColor: opensStartScreen(options.projectDir) ? "#111214" : nativeTheme.shouldUseDarkColors ? "#1C1C1E" : "#FFFFFF",
    // 앱은 기본 창 모드(1280×800)로 시작하며, 전체화면은 사용자가 직접 전환할 때만 켠다.
    fullscreen: false,
    autoHideMenuBar: true,
    ...chromeOptions,
    // 리눅스·윈도우 창 제목줄과 작업표시줄 아이콘. 맥은 앱 번들 icns 를 쓰므로 주지 않는다.
    ...(windowIcon ? { icon: windowIcon } : {}),
    webPreferences: {
      preload: join(__dirname, "preload.cjs"),
      contextIsolation: true,
      sandbox: true,
      nodeIntegration: false,
      webSecurity: true,
      // AI checkpoint application and replies must continue while minimized.
      backgroundThrottling: false,
    },
  });
  const id = window.webContents.id;
  if (options.projectDir) explicitProjectDir.set(window, options.projectDir);
  appWindows.add(window);
  lastAppWindow = window;
  window.on("focus", () => { lastAppWindow = window; });

  let shown = false;
  /** 스플래시에 오류를 띄웠다 — 「다시 시도」 전에는 대체 타이머가 빈 창을 보이지 않는다. */
  let failed = false;
  const reveal = (reason: string): void => {
    if (shown || failed || window.isDestroyed()) return;
    shown = true;
    revealOnStartReady.delete(id);
    // 두 번째 실행·open-file 이 이미 이 창을 앞으로 가져왔으면 처음 보이기를 중복 실행하지 않는다.
    if (!presentedWindows.has(window)) {
      presentAppWindow(window);
      mainMark("windowShown");
      if (process.env.OPRN_STARTUP_TRACE === "1") process.stderr.write(`[startup] window shown (${reason})\n`);
    }
    splash()?.close();
  };
  const fail = (detail: string): void => {
    const current = splash();
    if (shown || !current?.open()) return;
    failed = true;
    current.fail(detail);
  };
  // ready-to-show 는 렌더러가 첫 프레임을 그린 뒤에 온다(창마다 한 번). 스플래시가 있으면 시작 화면이 카드를 그릴 때까지 더 기다린다.
  window.once("ready-to-show", () => {
    mainMark("firstPaint");
    if (!splash()?.open()) reveal("first-paint");
  });
  if (options.splash) {
    revealOnStartReady.set(id, () => reveal("start-screen-ready"));
    // 「다시 시도」로 다시 싣는 경우까지 — 문서를 다 받은 뒤 신호가 끝내 안 오면(옛 렌더러·시작 화면 오류) 그래도 창을 보인다.
    window.webContents.on("did-finish-load", () => {
      setTimeout(() => reveal("fallback-timeout"), START_READY_FALLBACK_MS);
    });
    // 아직 숨어 있을 때 문서를 못 불러오거나 렌더러가 죽으면 빈 화면 대신 스플래시에 오류를 보인다.
    window.webContents.on("did-fail-load", (_event, code, description, url, isMainFrame) => {
      if (!isMainFrame || code === -3) return; // -3 = 다른 이동으로 취소됨(정상)
      fail(`${description || "load failed"} (${code})\n${url}`);
    });
    // app:// 이 문서를 못 찾으면(빌드 누락·손상) did-fail-load 없이 오류 응답을 그린다 — 응답 코드로 잡는다.
    window.webContents.on("did-navigate", (_event, url, httpResponseCode, httpStatusText) => {
      if (httpResponseCode >= 400) fail(`${httpResponseCode} ${httpStatusText}\n${url}`);
    });
    window.webContents.on("preload-error", (_event, _path, error) => fail(`preload: ${error.message}`));
    window.webContents.on("did-start-loading", () => { failed = false; });
  }
  let crashReloads: readonly number[] = [];
  let crashNotice: AbortController | undefined;
  window.webContents.on("render-process-gone", (_event, details) => {
    const detail = `renderer ${details.reason} (exit ${details.exitCode})`;
    if (!presentedWindows.has(window)) {
      fail(detail);
      return;
    }
    const plan = planRendererCrashRecovery(details.reason, performance.now(), crashReloads);
    if (plan.action === "ignore") return;
    console.warn(`[renderer] 창 ${id}: ${detail}`);
    if (window.isDestroyed() || closing.has(id)) return;

    // The crashed document cannot answer a save request. Keep its main-process SQLite session.
    abandonReloadFlush(id);
    flushReady.delete(id);
    replaceFlushReady.delete(id);
    markEditorLeft(id);
    crashNotice?.abort();
    const notice = new AbortController();
    crashNotice = notice;
    const showNotice = (options: MessageBoxOptions): void => {
      if (notice.signal.aborted || window.isDestroyed() || closing.has(id)) return;
      void dialog.showMessageBox(window, { ...options, buttons: ["확인"], signal: notice.signal }).catch((error: unknown) => {
        console.warn("[renderer] 복구 안내를 띄우지 못했습니다:", error);
      });
    };
    if (plan.action === "report") {
      showNotice({ type: "error", message: "화면이 반복해서 종료되어 자동으로 다시 열기를 멈췄어요.", detail });
      return;
    }

    crashReloads = plan.reloads;
    const hasProject = sessions.get(id) !== null;
    void loadWindowDocument(window).then(() => {
      const editorMessage = details.reason === "oom"
        ? "메모리가 부족해 편집기가 다시 시작됐어요."
        : "편집기 화면이 종료되어 다시 시작됐어요.";
      showNotice({
        type: "warning",
        message: hasProject ? editorMessage : "앱 화면이 종료되어 다시 열었어요.",
        detail: hasProject ? "저장된 내용은 그대로예요. 자동 복구에 남은 이벤트 초안은 해당 맵에서 확인할 수 있어요." : undefined,
      });
    }, (error: unknown) => {
      if (notice.signal.aborted) return;
      console.warn("[renderer] 화면을 다시 열지 못했습니다:", error);
      showNotice({ type: "error", message: "종료된 화면을 다시 열지 못했어요.", detail });
    });
  });
  window.on("unresponsive", () => console.warn(`[renderer] 창 ${id} 응답 없음`));
  // F11·보기 메뉴 등 버튼 밖에서도 전체화면이 바뀐다 — 렌더러가 아이콘 상태를 맞출 수 있게 알린다.
  const broadcastFullscreen = (fullscreen: boolean): void => {
    if (!window.isDestroyed()) window.webContents.send(OPRN_CHANNELS.windowFullscreen, fullscreen);
  };
  const broadcastState = (): void => {
    if (!window.isDestroyed()) window.webContents.send(OPRN_CHANNELS.windowState, windowStateOf(window));
  };
  window.on("enter-full-screen", () => { broadcastFullscreen(true); broadcastState(); });
  window.on("leave-full-screen", () => { broadcastFullscreen(false); broadcastState(); });
  // 최대화·복원은 단추 밖(제목줄 더블클릭·키보드 단축키·창 관리자)에서도 일어난다.
  window.on("maximize", broadcastState);
  window.on("unmaximize", broadcastState);
  window.on("restore", broadcastState);
  window.on("minimize", broadcastState);
  window.on("closed", () => {
    crashNotice?.abort();
    revealOnStartReady.delete(id);
    replacingDocument.delete(id);
    replacementEditHolds.delete(id);
    replaceFlushReady.delete(id);
    appWindows.delete(window);
    explicitProjectDir.delete(window);
    if (lastAppWindow === window) lastAppWindow = null;
  });
  // 문서를 떠나면(시작 화면 ↔ 편집기·새로고침) 다시 «부팅을 마쳤다» 신호가 올 때까지 찍지 않는다.
  window.webContents.on("did-start-navigation", (details) => {
    if (!details.isMainFrame || details.isSameDocument) return;
    markEditorLeft(id);
    reloadArmed.delete(id);
    reloadHard.delete(id);
  });
  // beforeunload로 이동이 취소되면 기존 문서의 저장 리스너는 계속 살아 있다.
  window.webContents.on("did-navigate", () => {
    flushReady.delete(id);
    replaceFlushReady.delete(id);
    replacingDocument.delete(id);
    replacementEditHolds.delete(id);
  });
  // 개발자 도구의 새로고침은 메뉴를 타지 않는다. 렌더러가 미저장으로 막으면 저장한 뒤 다시 연다.
  // 저장을 마친 reload() 가 다른 beforeunload(미적용 초안)에 막히면 그 새로고침은 그대로 진행한다.
  window.webContents.on("will-prevent-unload", (event) => {
    const webContentsId = window.webContents.id;
    // 새 폴더를 이미 열었다. 이전 문서의 beforeunload가 새 세션에 저장을 요청하지 않게 한다.
    if (replacingDocument.delete(webContentsId)) {
      unsavedReloadBlock.delete(webContentsId);
      event.preventDefault();
      return;
    }
    if (closing.has(webContentsId)) {
      unsavedReloadBlock.delete(webContentsId);
      return;
    }
    if (unsavedReloadBlock.has(webContentsId)) {
      const hard = reloadHard.has(webContentsId);
      unsavedReloadBlock.delete(webContentsId);
      reloadArmed.delete(webContentsId);
      beginReloadFlush(window, hard, true);
      return;
    }
    if (!reloadArmed.has(webContentsId)) return;
    reloadArmed.delete(webContentsId);
    event.preventDefault();
  });
  window.webContents.on("will-navigate", (event, url) => {
    if (!url.startsWith(`${OPRN_APP_SCHEME}://`)) event.preventDefault();
  });
  // 마우스 옆 단추(Windows APPCOMMAND browser-backward/forward). 프로젝트가 열린
  // 창에서는 히스토리로 시작 화면에 떨어지지 않게 막는다. 시작 화면은 칸 이동을 위해 그대로 둔다.
  // 렌더러의 editorNavigationGuard 가 같은 단추를 실행 취소/다시 실행으로 받는다.
  // 내보낸 게임 플레이어(electron/player)는 편집기가 아니라 여기 해당하지 않는다.
  window.on("app-command", (event, command) => {
    if (shouldBlockBrowserAppCommand(command, sessions.get(window.webContents.id) !== null)) event.preventDefault();
  });
  window.webContents.setWindowOpenHandler(({ url }) => {
    if (url.startsWith("https://")) void shell.openExternal(url);
    return { action: "deny" };
  });
  installCloseFlow(window);
  if (!options.deferLoad) loadWindowContent(window);
  return window;
}

/**
 * 이 창의 프로젝트 세션. 여는 중에 창이 닫히면 null — 스토어는 레지스트리가 닫는다.
 * 죽은 webContents 에 SQLite 를 붙이면 파일 잠금이 앱이 꺼질 때까지 남는다.
 */
async function openWindowSession(webContentsId: number, projectDir: string) {
  try {
    if (recentFolderChanges.size && [...recentFolderChanges].some((dir) => containsPath(dir, safeRealpath(projectDir)))) {
      throw new Error("프로젝트 폴더를 정리하는 중입니다. 잠시 후 다시 열어 주세요.");
    }
    return await sessions.open(webContentsId, projectDir);
  } catch (error) {
    if (error instanceof SessionConsumerClosed) return null;
    throw error;
  }
}

/** 창에 첫 문서나 크래시 복구 문서를 싣는다. 열린 세션은 같은 webContents id 로 다시 읽는다. */
function loadWindowDocument(window: BrowserWindow): Promise<void> {
  const smokePage = process.env.OPRN_SMOKE_PAGE;
  if (smokePage) return window.loadFile(smokePage);
  if (isStartScreenBoot(window)) return window.loadURL(`${OPRN_APP_SCHEME}://oprn/start-screen.html`);
  return window.loadURL(rendererEntryUrl());
}

/** 창에 첫 문서를 싣고 QA 또는 명령줄에서 지정한 폴더가 있으면 세션을 연다. */
function loadWindowContent(window: BrowserWindow): void {
  // QA 하니스용 진입점(OPRN_SMOKE_PAGE·OPRN_RENDERER_DIR 와 같은 계열): 폴더를 주면 시작 화면을
  // 건너뛰고 그 폴더를 연 채로 편집기를 띄운다. GUI 폴더 선택 대화상자를 자동화할 수 없어서
  // "앱이 폴더를 열고 편집기로 들어간다" 를 헤드리스에서 확인할 유일한 길이다.
  // 명령줄 폴더(explicitProjectDir)도 같은 순서로 연다. 세션을 연 뒤에 문서를 다시 실어야
  // 편집기 부팅이 빈 세션을 보지 않는다.
  const bootProjectDir = bootProjectDirOf(window);
  const openedByCli = explicitProjectDir.has(window);
  const smokePage = process.env.OPRN_SMOKE_PAGE;
  void loadWindowDocument(window);
  if (bootProjectDir !== undefined) {
    const webContentsId = window.webContents.id;
    void openWindowSession(webContentsId, bootProjectDir).then((session) => {
      if (!session || window.isDestroyed()) {
        if (session) sessions.close(webContentsId);
        explicitProjectDir.delete(window);
        if (!session && !window.isDestroyed() && !smokePage) void window.loadURL(`${OPRN_APP_SCHEME}://oprn/start-screen.html`);
        return;
      }
      if (openedByCli) {
        explicitProjectDir.delete(window);
        recordRecentProject(session.projectDir, session.store.info().title ?? session.projectDir);
      }
      void window.loadURL(rendererEntryUrl());
    }).catch((error: unknown) => {
      console.warn("[project] 폴더를 열지 못했습니다:", error);
      explicitProjectDir.delete(window);
      if (window.isDestroyed() || smokePage) return;
      void window.loadURL(`${OPRN_APP_SCHEME}://oprn/start-screen.html`);
    });
  }
}

/** 렌더러 문서 주소. 개발 중에는 dev 서버, 배포는 app:// 다. */
function rendererEntryUrl(): string {
  return process.env.ELECTRON_RENDERER_URL ?? `${OPRN_APP_SCHEME}://oprn/index.html`;
}

/** 폴더를 이 창의 세션으로 열고 편집기 문서로 넘긴다. 파일 메뉴가 쓰는 경로. */
async function adoptFolder(window: BrowserWindow, projectDir: string, title?: string): Promise<void> {
  const webContentsId = window.webContents.id;
  const previousDir = sessions.get(webContentsId)?.projectDir;
  const session = await openWindowSession(webContentsId, projectDir);
  if (!session || window.isDestroyed()) {
    if (session) sessions.close(webContentsId);
    return;
  }
  recordRecentProject(session.projectDir, title ?? session.store.info().title ?? session.projectDir);
  replacingDocument.add(webContentsId);
  try {
    await window.loadURL(rendererEntryUrl());
  } catch (error) {
    // A failed navigation can leave the old editor alive. Restore its folder before unlocking it.
    if (!window.isDestroyed() && replacementEditHolds.has(webContentsId) && previousDir) {
      await openWindowSession(webContentsId, previousDir);
      replacingDocument.delete(webContentsId);
    }
    throw error;
  }
}

function dismissSplash(): void {
  activeSplash?.close();
  activeSplash = undefined;
}

function focusAppWindow(window: BrowserWindow): void {
  if (window.isDestroyed()) return;
  if (window.isMinimized()) window.restore();
  // 스플래시 뒤에 숨은 창은 아직 처음 보이기를 타지 않았다. 처음 보이기 경로로 표시 상태를 통일한다.
  if (!presentedWindows.has(window)) {
    presentAppWindow(window);
    mainMark("windowShown");
  } else window.show();
  window.focus();
}

function windowAlreadyOpening(projectDir: string): BrowserWindow | null {
  const resolved = safeRealpath(projectDir);
  for (const window of appWindows) {
    if (window.isDestroyed()) continue;
    const open = sessions.get(window.webContents.id)?.projectDir;
    const pending = explicitProjectDir.get(window);
    if ((open && safeRealpath(open) === resolved) || (pending && safeRealpath(pending) === resolved)) return window;
  }
  return null;
}

/** 아직 프로젝트가 없는 시작 화면 창. 명령줄로 연 폴더를 여기 얹는다. */
function idleStartWindow(): BrowserWindow | null {
  for (const window of appWindows) {
    if (window.isDestroyed()) continue;
    if (sessions.get(window.webContents.id) !== null) continue;
    if (explicitProjectDir.has(window)) continue;
    return window;
  }
  return null;
}

/** 두 번째 실행·macOS open-file 이 넘긴 프로젝트. 같은 폴더가 이미 있으면 그 창을 앞으로 가져온다. */
async function openProjectFromCli(projectDir: string): Promise<void> {
  const resolved = safeRealpath(projectDir);
  const existing = windowAlreadyOpening(resolved);
  if (existing) { dismissSplash(); focusAppWindow(existing); return; }
  console.log(`[project] 폴더를 엽니다: ${resolved}`);
  dismissSplash();
  const idle = idleStartWindow();
  if (idle) {
    explicitProjectDir.set(idle, resolved);
    focusAppWindow(idle);
    try { await adoptFolder(idle, resolved); }
    catch (error) { console.warn("[project] 명령줄 폴더를 열지 못했습니다:", error); }
    finally { explicitProjectDir.delete(idle); }
    return;
  }
  createWindow({ projectDir: resolved });
}

function focusedWindow(): BrowserWindow | null {
  return pickAppWindow({
    focused: BrowserWindow.getFocusedWindow(),
    lastFocused: lastAppWindow,
    windows: [...appWindows],
    isAppWindow: (window) => appWindows.has(window),
    isDestroyed: (window) => window.isDestroyed(),
  });
}

/**
 * 폴더 선택 창. 살아 있는 앱 창이 있으면 그 창에 붙여 전체화면 뒤로 숨지 않게 한다.
 * 고른 경로만 돌려주고, 취소면 null.
 */
function askForDirectory(owner: BrowserWindow | null, title: string, createDirectory = false): Promise<string | null> {
  const parent = directoryDialogParent(owner);
  const options = { title, properties: directoryDialogProperties(createDirectory) };
  const pending = parent ? dialog.showOpenDialog(parent, options) : dialog.showOpenDialog(options);
  return pending.then(chosenDirectory);
}

function trustedRendererSender(event: {
  readonly senderFrame: { readonly url: string; readonly parent?: unknown } | null;
  readonly sender: { getURL(): string };
}): boolean {
  // 하위 프레임은 거절한다. 메인 프레임의 parent 는 없고, 프레임 정보가 없으면 보낸 문서 주소로 본다.
  if (event.senderFrame && event.senderFrame.parent != null) return false;
  const url = event.senderFrame?.url || event.sender.getURL();
  return isAppRendererFrame(url, process.env.ELECTRON_RENDERER_URL);
}

/**
 * 이 창에 열린 프로젝트가 있고 편집기가 저장 요청을 받을 준비가 됐으면 flush 를 기다린다.
 * 시작 화면·부팅 전은 skip — 아직 렌더러에 저장할 변경이 없다.
 */
function waitForFolderSwitchFlush(window: BrowserWindow): Promise<FolderSwitchFlush> {
  const id = window.webContents.id;
  if (closing.has(id)) return Promise.resolve("closed");
  if (sessions.get(id) === null || !replaceFlushReady.has(id)) return Promise.resolve("skip");
  return new Promise((resolve) => {
    let settled = false;
    let locked = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const finish = (result: FolderSwitchFlush): void => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      if (!window.isDestroyed()) window.removeListener("closed", onClosed);
      if (replaceFlushWaiters.get(id) === onDone) replaceFlushWaiters.delete(id);
      resolve(result);
    };
    const requestId = ++nextReplaceRequestId;
    const onDone = (replyId: unknown, payload: unknown): void => {
      if (replyId !== requestId) return;
      if ((payload as { kind?: unknown } | null)?.kind === "locked") locked = true;
      else if (locked) finish(folderSwitchFlushOk(payload) ? "ok" : "blocked");
    };
    const onClosed = (): void => finish("closed");
    // Without the renderer's lock acknowledgment, even discard cannot authorize replacement.
    timer = setTimeout(() => finish(locked ? "timeout" : "unavailable"), NAVIGATION_FLUSH_TIMEOUT_MS);
    replaceFlushWaiters.set(id, onDone);
    window.once("closed", onClosed);
    if (window.webContents.isDestroyed()) finish("closed");
    else {
      replacementEditHolds.set(id, requestId);
      window.webContents.send(OPRN_CHANNELS.lifecycleFlushBeforeReplace, requestId);
    }
  });
}

function releaseFolderSwitchEdits(window: BrowserWindow, id: number): void {
  const requestId = replacementEditHolds.get(id);
  replacementEditHolds.delete(id);
  if (requestId !== undefined && !window.isDestroyed() && !window.webContents.isDestroyed()) {
    window.webContents.send(OPRN_CHANNELS.lifecycleReleaseReplace, requestId);
  }
}

async function mayReplaceFolder(window: BrowserWindow): Promise<boolean> {
  const result = await waitForFolderSwitchFlush(window);
  if (window.isDestroyed() || closing.has(window.webContents.id)) return false;
  const allowed = await allowFolderSwitch(result, async reason => {
    const { response } = await dialog.showMessageBox(window, {
      type: "warning",
      message: reason === "timeout" ? "저장이 시간 안에 끝나지 않았습니다." : "현재 프로젝트를 저장하지 못했습니다.",
      detail: "다른 폴더로 이동하면 저장하지 않은 변경 사항은 사라집니다.",
      buttons: ["현재 프로젝트에 머무르기", "변경 사항 버리고 폴더 열기"],
      defaultId: 0,
      cancelId: 0,
    });
    return response === 1;
  });
  return allowed && !window.isDestroyed() && !closing.has(window.webContents.id);
}

/** 파일 메뉴의 새 프로젝트·폴더 열기. 저장하거나 변경을 버리기로 확인한 뒤 폴더를 바꾼다. 실패는 창으로 보여 준다. */
function openChosenFolder(window: BrowserWindow, options: {
  readonly title: string;
  readonly createDirectory?: boolean;
  readonly recentTitle?: string;
  readonly failure: string;
}): void {
  const id = window.webContents.id;
  if (folderSwitching.has(id)) return;
  folderSwitching.add(id);
  void (async () => {
    try {
      const picked = await askForDirectory(window, options.title, options.createDirectory === true);
      if (!picked || window.isDestroyed()) return;
      if (!(await mayReplaceFolder(window))) return;
      const dir = acceptMenuFolder(picked, options.createDirectory === true ? "new" : "open");
      await adoptFolder(window, dir, options.recentTitle);
    } catch (error) {
      console.warn("[project] 폴더를 열지 못했습니다:", error);
      if (window.isDestroyed()) return;
      const detail = error instanceof Error ? error.message : String(error);
      await dialog.showMessageBox(window, { type: "error", message: options.failure, detail }).catch((dialogError: unknown) => {
        console.warn("[project] 오류 창을 띄우지 못했습니다:", dialogError);
      });
    } finally {
      if (!replacingDocument.has(id)) releaseFolderSwitchEdits(window, id);
      folderSwitching.delete(id);
    }
  })();
}

/** macOS 는 마지막 창을 닫아도 앱이 남는다. 그때 파일 메뉴는 창을 하나 만든 뒤 대화상자를 연다. */
function fileMenuWindow(): BrowserWindow | null {
  const existing = focusedWindow();
  if (existing) return existing;
  if (process.platform !== "darwin") return null;
  const created = createWindow();
  presentAppWindow(created);
  return created;
}

/** @deprecated multi-user team collaboration is not supported yet (2026-10-21).
 * 참여하는 쪽: 다른 컴퓨터의 팀 호스트를 앱 창으로 연다. 창이 첫 페이지를 불러오면 끝난다. */
function joinTeam(input: string): Promise<JoinTeamResult> {
  let target: URL;
  try { target = normalizeTeamUrl(input); }
  catch (error) { return Promise.resolve({ ok: false, error: error instanceof Error ? error.message : String(error) }); }
  return new Promise((resolvePromise) => {
    openTeamWindow(target, {
      icon: windowIcon,
      onLoaded: (loaded) => { rememberRecentTeam(loaded); resolvePromise({ ok: true, url: loaded.origin }); },
      onLoadFailed: (_failed, reason) => resolvePromise({ ok: false, error: `${target.host} 에 연결하지 못했습니다 (${reason}). 호스트 컴퓨터에서 팀 협업이 켜져 있는지, 같은 네트워크인지 확인해 주세요.` }),
    });
  });
}

async function startTeamHost(projectDir: string): Promise<LocalProjectServer> {
  const browserBridgeSource = await readFile(join(app.getAppPath(), 'dist-electron/browser-bridge.js'), 'utf8');
  let lastError: unknown = null;
  for (const port of [...TEAM_HOST_PORTS, 0]) {
    try {
      return await startLocalProjectServer({ projectDir, distDir: rendererDir, browserBridgeSource, sessions,
        host: '0.0.0.0', port, localNetwork: true });
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code !== 'EADDRINUSE') throw error;
      lastError = error;
    }
  }
  throw lastError;
}

/** 팀원을 초대하려면 이 주소를 알려 준다. LAN 주소가 여러 개면 모두 보여 준다(어느 것이 맞는지는 네트워크마다 다르다). */
function teamHostDetail(host: LocalProjectServer, accessCodeRequired: boolean): string {
  const [first, ...others] = host.urls;
  return [
    `팀원은 앱 시작 화면의 「팀에 참여」에 이 주소를 넣으면 됩니다:\n${first}`,
    others.length > 0 ? `연결되지 않으면 다른 주소를 써 보세요:\n${others.join('\n')}` : '',
    accessCodeRequired
      ? '접속 코드가 켜져 있습니다. 소유자 접속 코드를 클립보드에 복사했습니다. 팀원은 팀 관리에서 만든 초대 링크를 쓰세요.'
      : '주소를 클립보드에 복사했습니다. 코드 없이 바로 참여할 수 있습니다. 접속 코드는 팀 관리의 접속 설정에서 켤 수 있습니다.',
    '같은 네트워크에서만 참여할 수 있으며, 이 앱을 종료하면 팀 호스트도 종료됩니다. 연결되지 않으면 이 컴퓨터의 방화벽이 앱을 막고 있는지 확인해 주세요.',
  ].filter(Boolean).join('\n\n');
}

/** @deprecated multi-user team collaboration is not supported yet (2026-10-21).
 * The app owns the local host lifecycle; users do not install or start a DB/server. */
async function hostCurrentTeam(): Promise<void> {
  const window = focusedWindow();
  if (!window) return;
  const session = sessions.get(window.webContents.id);
  if (!session) { await dialog.showMessageBox(window, { message: '프로젝트를 먼저 열어 주세요.' }); return; }
  if (hosting.has(session.projectDir)) return;
  hosting.add(session.projectDir);
  try {
    let host = teamHosts.get(session.projectDir);
    if (!host) {
      host = await startTeamHost(session.projectDir);
      if (!host.urls.some((url) => !url.includes('127.0.0.1'))) {
        await host.close();
        throw new Error('연결된 로컬 네트워크를 찾을 수 없습니다. Wi-Fi 나 유선 네트워크에 연결한 뒤 다시 시도해 주세요.');
      }
      teamHosts.set(session.projectDir, host);
    }
    const accessCodeRequired = session.team.accessCodeRequired();
    clipboard.writeText(accessCodeRequired ? host.ownerAccessCode! : host.url);
    const { response } = await dialog.showMessageBox(window, { message: '팀 호스트가 실행 중입니다.',
      detail: teamHostDetail(host, accessCodeRequired), buttons: ['확인', '팀 관리 열기'], defaultId: 0, cancelId: 0 });
    // 팀 관리(초대·권한·접속 코드)는 호스트 페이지다. 브라우저 대신 앱 창으로 연다.
    // LAN 주소로 연다. 팀 관리가 만드는 초대 링크는 이 창의 주소(location.origin)를 쓴다.
    if (response === 1) openTeamWindow(new URL('/__oprn/team', host.url), { icon: windowIcon });
  } catch (error) { await dialog.showMessageBox(window, { type: 'error', message: '팀 호스트를 시작하지 못했습니다.', detail: error instanceof Error ? error.message : String(error) }); }
  finally { hosting.delete(session.projectDir); }
}

/** @deprecated multi-user team collaboration is not supported yet (2026-10-21).
 * 파일 메뉴 → 팀에 참여. 주소 입력은 시작 화면이 맡는다. 새 창은 프로젝트가 없으니 시작 화면으로 열린다. */
function showJoinFromMenu(): void {
  const window = BrowserWindow.getAllWindows().find((candidate) => candidate.webContents.getURL().includes('start-screen.html'));
  if (window) { window.show(); window.focus(); return; }
  createWindow();
}

function recordRecentProject(dir: string, title: string, lastOpenedAt?: string | null): void {
  rememberRecentProject(dir, title, lastOpenedAt);
  buildMenu();
}

function openRecentWindow(dir: string): void {
  const existing = windowAlreadyOpening(dir);
  if (existing) {
    focusAppWindow(existing);
    const title = sessions.get(existing.webContents.id)?.store.info().title;
    recordRecentProject(dir, title ?? listRecentProjects().find((entry) => entry.projectDir === dir)?.title ?? basename(dir));
  } else {
    createWindow({ projectDir: dir });
  }
}

function isProtectedRecentFolder(dir: string): boolean {
  const installation = [rendererDir, process.resourcesPath, app.isPackaged ? app.getAppPath() : join(app.getAppPath(), "public", "demos")]
    .filter(Boolean).map(safeRealpath);
  return installation.some((root) => containsPath(root, dir) || containsPath(dir, root))
    || containsPath(dir, safeRealpath(app.getPath("home"))) || containsPath(dir, safeRealpath(app.getPath("userData")));
}

function hasRecentFolderChange(dir: string): boolean {
  return [...recentFolderChanges].some((path) => containsPath(path, dir) || containsPath(dir, path));
}

function requireClosedRecentFolder(dir: string): void {
  if (sessions.hasOpenProjectWithin(dir) || [...hosting, ...teamHosts.keys()].some((path) => containsPath(dir, path))) {
    throw new Error("이 프로젝트나 하위 프로젝트를 사용 중입니다. 관련 창이나 호스트를 닫고 다시 시도해 주세요.");
  }
}

function buildMenu(): void {
  const recent = filterRecentProjects(listRecentProjects(), "", "opened")
    .filter((entry) => validateRecentFolder(entry.projectDir, [entry], inspectProjectFolder))
    .slice(0, 12)
    .map((entry) => ({
      projectDir: entry.projectDir,
      title: entry.title && entry.title !== entry.projectDir ? entry.title : basename(entry.projectDir),
    }));
  Menu.setApplicationMenu(Menu.buildFromTemplate([
    ...(process.platform === "darwin" ? [{ role: "appMenu" as const }] : []),
    {
      label: "파일",
      submenu: [
        // @deprecated multi-user team collaboration is not supported yet (2026-10-21).
        // TEAM_COLLAB_ENABLED(electron/shared/teamCollab.ts) 를 켜면 세 항목이 돌아온다.
        ...(TEAM_COLLAB_ENABLED ? [
          { label: "팀 협업 시작 / 관리", click: () => { void hostCurrentTeam(); } },
          { label: "팀에 참여…", click: () => { showJoinFromMenu(); } },
          { label: "팀 호스트 중지", click: async () => {
            const window = focusedWindow();
            const projectDir = window ? sessions.get(window.webContents.id)?.projectDir : undefined;
            if (!projectDir) return;
            await teamHosts.get(projectDir)?.close(); teamHosts.delete(projectDir);
          } },
          { type: "separator" as const },
        ] : []),
        {
          label: "새 프로젝트",
          accelerator: "CmdOrCtrl+N",
          click: () => {
            const window = fileMenuWindow();
            if (!window) return;
            openChosenFolder(window, { title: "새 프로젝트 폴더 선택", createDirectory: true, recentTitle: "새 프로젝트", failure: "새 프로젝트를 만들지 못했습니다." });
          },
        },
        {
          id: "file-open-folder",
          label: "폴더 열기",
          accelerator: "CmdOrCtrl+O",
          click: () => {
            const window = fileMenuWindow();
            if (!window) return;
            // 메뉴 경로는 폴더에 project.sqlite 가 없어도 연다 — initLocalProjectStore 가 만든다.
            openChosenFolder(window, { title: "프로젝트 폴더 열기", failure: "폴더를 열지 못했습니다." });
          },
        },
        {
          label: "최근 프로젝트",
          enabled: recent.length > 0,
          submenu: recent.map((entry) => ({
            label: (recent.some((other) => other !== entry && other.title === entry.title) ? `${entry.title} · ${entry.projectDir}` : entry.title).replaceAll("&", "&&"),
            toolTip: entry.projectDir,
            click: () => {
              const dir = recentProjectDir(entry.projectDir);
              if (dir) { openRecentWindow(dir); return; }
              buildMenu();
              const owner = focusedWindow();
              const options = { type: "warning" as const, message: "프로젝트 폴더를 찾을 수 없습니다.", detail: entry.projectDir };
              if (owner) void dialog.showMessageBox(owner, options);
              else void dialog.showMessageBox(options);
            },
          })),
        },
        { type: "separator" },
        {
          id: "file-save",
          label: "저장",
          accelerator: "CmdOrCtrl+S",
          click: () => {
            // 저장은 렌더러 store 가 소유한다(디바운스·권한·영수증). 메인이 할 일은 "지금 저장하라" 를
            // 알리는 것뿐이다 — 여기서 직접 쓰면 렌더러의 미저장 변경을 건너뛰고 옛 상태를 저장한다.
            focusedWindow()?.webContents.send(OPRN_CHANNELS.lifecycleSave);
          },
        },
        {
          label: "백업 만들기",
          click: () => {
            const window = focusedWindow();
            const session = window ? sessions.get(window.webContents.id) : null;
            if (!window || !session) return;
            try {
              const path = session.store.backup();
              void dialog.showMessageBox(window, { type: "info", message: "백업을 만들었습니다", detail: path });
            } catch (error) {
              void dialog.showMessageBox(window, { type: "error", message: "백업에 실패했습니다", detail: String(error) });
            }
          },
        },
        { type: "separator" },
        {
          label: "프로젝트 폴더 보기",
          click: () => {
            const window = focusedWindow();
            const session = window ? sessions.get(window.webContents.id) : null;
            if (session) void shell.openPath(session.projectDir);
          },
        },
        { type: "separator" },
        { role: "close" },
        ...(process.platform === "darwin" ? [] : [{ label: "종료", role: "quit" as const, accelerator: "CmdOrCtrl+Q" }]),
      ],
    },
    { role: "editMenu" },
    {
      // 기본 viewMenu 의 Reload 는 저장 없이 webContents.reload() 를 부른다.
      // 라벨·단축키는 Electron 역할과 같다. 개발자 도구·확대·전체화면은 역할을 그대로 둔다.
      label: "View",
      submenu: [
        { label: "Reload", accelerator: "CmdOrCtrl+R", click: () => { const window = focusedWindow(); if (window) beginReloadFlush(window, false); } },
        { label: "Force Reload", accelerator: "Shift+CmdOrCtrl+R", click: () => { const window = focusedWindow(); if (window) beginReloadFlush(window, true); } },
        { role: "toggleDevTools" },
        { type: "separator" },
        { role: "resetZoom" },
        { role: "zoomIn" },
        { role: "zoomOut" },
        { type: "separator" },
        { role: "togglefullscreen" },
      ],
    },
    { role: "windowMenu" },
  ]));
}

/** 입구(boot.ts)가 스플래시를 띄운 뒤 부른다. */
export async function startApp(boot: BootContext): Promise<void> {
  // 큰 창 객체(숨김)를 먼저 만들고 문서는 프로토콜·동반 서비스가 준비된 뒤 싣는다(아래 loadWindowContent).
  const { splash } = boot;
  activeSplash = splash;
  const cli = inspectCurrentCliProject();
  warnIgnoredCliPaths(cli.ignored);
  const pendingUpdateSplashVer = peekPendingUpdateSplashVersion();
  const pendingOpenFileDir = peekPendingProjectDir();
  const updateReopenDirs = !cli.dir && !pendingOpenFileDir && process.env.OPRN_SMOKE_PAGE === undefined
    ? takePendingUpdateReopenDirs()
    : [];
  if (pendingUpdateSplashVer) {
    splash?.setStatus?.(
      updateReopenDirs.length > 0
        ? `v${shortVersion(pendingUpdateSplashVer)} 업데이트 완료 · 작업하던 프로젝트를 여는 중…`
        : `v${shortVersion(pendingUpdateSplashVer)} 업데이트 완료 · 준비하는 중…`,
    );
  }
  // open-file 이 ready 전에 왔거나 업데이트 재시작 직전 열려 있던 프로젝트가 있으면 첫 창이 바로 그 프로젝트를 연다.
  const openedAtBoot = cli.dir ?? pendingOpenFileDir ?? updateReopenDirs[0] ?? null;
  if (cli.dir) console.log(`[project] 명령줄 폴더를 엽니다: ${cli.dir}`);
  else if (pendingOpenFileDir) console.log(`[project] 연 폴더를 엽니다: ${pendingOpenFileDir}`);
  else if (updateReopenDirs.length > 0) console.log(`[update] 업데이트 전 열려 있던 프로젝트 ${updateReopenDirs.length}개를 복원합니다: ${updateReopenDirs[0]}`);
  mainMark("createWindow");
  const firstWindow = createWindow({
    splash: openedAtBoot ? undefined : () => splash,
    deferLoad: true,
    projectDir: openedAtBoot ?? undefined,
  });
  if (openedAtBoot) dismissSplash();
  mainMark("windowCreated");
  boot.setRetry(() => { if (!firstWindow.isDestroyed()) loadWindowContent(firstWindow); });
  // 호스트 모듈(scripts/lib/*)은 이 번들(CJS)에서 import.meta.url 이 없어 자기 위치로 저장소를 못 찾는다 — 앱 경로를 물려준다
  // (scripts/lib/hostRepoRoot.mjs). 없으면 조수의 캐릭터 만들기·공방 생성기가 'path … Received undefined' 로 죽는다.
  process.env.OPRN_REPO_ROOT ??= app.getAppPath();
  const workerBundle = [
    process.env.OPRN_OH_MY_PI_WORKER_BIN,
    join(process.resourcesPath ?? "", "app.asar.unpacked", "dist-electron", "ai-worker.mjs"),
    join(app.getAppPath(), "dist-electron", "ai-worker.mjs"),
  ].find((candidate) => candidate && existsSync(candidate));
  if (workerBundle) process.env.OPRN_OH_MY_PI_WORKER_BIN = workerBundle;
  const workerScript = [
    process.env.OPRN_OH_MY_PI_WORKER_SCRIPT,
    join(process.resourcesPath ?? "", "app.asar.unpacked", "scripts", "oh-my-pi-worker.ts"),
    join(app.getAppPath(), "scripts", "oh-my-pi-worker.ts"),
  ].find((candidate) => candidate && existsSync(candidate));
  if (!workerBundle && workerScript) process.env.OPRN_OH_MY_PI_WORKER_SCRIPT = workerScript;
  // 조수 워커(컴파일된 실행 파일)는 자기 위치로 public/ 을 찾지 못한다 — 번들 참고 그림을 읽을 렌더러 폴더를 물려준다.
  process.env.OPRN_RENDERER_DIR ??= rendererDir;
  companionServer = await startCompanionServer();
  mainMark("companionReady");
  ipcMain.on(OPRN_CHANNELS.companionOrigin, (event) => {
    event.returnValue = companionServer?.origin ?? null;
  });
  ipcMain.on(OPRN_CHANNELS.companionToken, (event) => {
    event.returnValue = companionServer?.token ?? null;
  });
  ipcMain.on(OPRN_CHANNELS.lifecycleFlushReplaceDone, (event, requestId: unknown, payload: unknown) => {
    if (!trustedRendererSender(event)) return;
    replaceFlushWaiters.get(event.sender.id)?.(requestId, payload);
  });
  ipcMain.on(OPRN_CHANNELS.lifecycleFlushReplaceReady, (event) => {
    if (!trustedRendererSender(event)) return;
    replaceFlushReady.add(event.sender.id);
  });
  buildMenu();
  registerAppProtocol(rendererDir, () => sessions.firstProjectDir() ?? process.cwd(), () => companionServer?.origin ?? null);
  registerAssetProtocol(sessions);
  // 렌더러는 이 동기 블록이 끝나기 전에는 IPC 를 보낼 수 없다 — 문서를 먼저 걸고 아래 처리기를 같은 틱에 붙인다(약 50ms 앞당김).
  if (!firstWindow.isDestroyed()) loadWindowContent(firstWindow);
  for (const extraDir of updateReopenDirs.slice(1)) {
    createWindow({ projectDir: extraDir });
  }
  mainMark("windowLoading");
  ipcMain.handle(OPRN_CHANNELS.lifecycleFlushDone, (event, requestId: unknown, ok: unknown) => {
    if (event.senderFrame?.parent != null) return false;
    const waiter = closeFlushWaiters.get(event.sender.id);
    if (!waiter || waiter.requestId !== requestId) return false;
    waiter.finish(ok === true);
    return true;
  });
  ipcMain.on(OPRN_CHANNELS.lifecycleFlushReady, (event) => {
    const window = BrowserWindow.fromWebContents(event.sender);
    if (window && appWindows.has(window) && event.senderFrame?.parent == null) flushReady.add(event.sender.id);
    event.returnValue = true;
  });
  ipcMain.on(OPRN_CHANNELS.lifecycleReloadBlocked, (event) => {
    if (event.senderFrame?.parent == null) unsavedReloadBlock.add(event.sender.id);
    event.returnValue = true;
  });
  ipcMain.handle(OPRN_CHANNELS.lifecycleFlushReloadDone, (event, ok: unknown) => {
    const id = event.sender.id;
    const hard = reloadFlushing.get(id) === "hard";
    if (!reloadFlushing.has(id)) return false;
    abandonReloadFlush(id);
    const window = BrowserWindow.fromWebContents(event.sender);
    if (!window || window.isDestroyed() || closing.has(id)) return false;
    if (ok !== true) {
      void dialog.showMessageBox(window, { type: "warning", message: RELOAD_BLOCKED_MESSAGE, detail: RELOAD_BLOCKED_DETAIL }).catch((error: unknown) => {
        console.warn("[project] 새로고침 안내를 띄우지 못했습니다:", error);
      });
      return false;
    }
    performReload(window, hard);
    return true;
  });
  ipcMain.on(OPRN_CHANNELS.resumeEditorReady, (event) => {
    if (event.senderFrame?.url.startsWith(`${OPRN_APP_SCHEME}://`)) markEditorSettled(event.sender.id);
  });
  // 편집기 부팅 동안 보일 마지막 편집 화면(public/boot-splash.js). 이 창이 연 프로젝트 것만 준다.
  ipcMain.handle(OPRN_CHANNELS.resumeLastView, (event) => {
    if (!event.senderFrame?.url.startsWith(`${OPRN_APP_SCHEME}://`)) return null;
    return readLastView(sessions.get(event.sender.id)?.projectDir);
  });
  ipcMain.handle(OPRN_CHANNELS.windowControl, (event, action: unknown) => {
    const window = BrowserWindow.fromWebContents(event.sender);
    if (!window || !appWindows.has(window) || !trustedRendererSender(event)) return false;
    if (!isWindowControlAction(action)) return false;
    if (action === "toggle-fullscreen") { window.setFullScreen(!window.isFullScreen()); return true; }
    if (action === "minimize") { window.minimize(); return true; }
    if (action === "toggle-maximize") {
      // 전체화면에서 「복원」 은 전체화면만 벗어난다(그 전 창 크기·최대화 상태로 돌아간다).
      if (window.isFullScreen()) window.setFullScreen(false);
      else if (window.isMaximized()) window.unmaximize();
      else window.maximize();
      return true;
    }
    // 닫기는 installCloseFlow 를 거친다 — 미저장 flush·확인을 우회하지 않는다.
    window.close();
    return true;
  });
  ipcMain.handle(OPRN_CHANNELS.windowState, (event): WindowState => {
    const window = BrowserWindow.fromWebContents(event.sender);
    if (!window || !event.senderFrame?.url.startsWith(`${OPRN_APP_SCHEME}://`)) return { fullscreen: false, maximized: false };
    return windowStateOf(window);
  });
  // 창의 진짜 전체화면 상태는 네이티브 쪽에만 있다 — 브라우저 Fullscreen API 는 이 창과 무관하다.
  ipcMain.handle(OPRN_CHANNELS.windowFullscreen, (event) => {
    const window = BrowserWindow.fromWebContents(event.sender);
    if (!window || !event.senderFrame?.url.startsWith(`${OPRN_APP_SCHEME}://`)) return false;
    return window.isFullScreen();
  });
  ipcMain.handle(OPRN_CHANNELS.startRecentProjects, () => {
    mainMark("recentProjectsAsked");
    const entries = describeRecentProjects(isProtectedRecentFolder);
    mainMark("recentProjectsAnswered");
    return entries;
  });
  ipcMain.handle(OPRN_CHANNELS.startCoverSource, (_event: IpcMainInvokeEvent, payload: unknown) =>
    recentProjectCoverSource((payload as { readonly projectDir?: unknown } | null)?.projectDir));
  ipcMain.handle(OPRN_CHANNELS.startSaveCover, (_event: IpcMainInvokeEvent, payload: unknown) => {
    const input = payload as { readonly projectDir?: unknown; readonly dataUrl?: unknown } | null;
    return writeRecentProjectCover(input?.projectDir, input?.dataUrl);
  });
  ipcMain.handle(OPRN_CHANNELS.startSuggestProjectDir, (_event: IpcMainInvokeEvent, payload: unknown) => {
    const input = payload as { readonly title?: unknown; readonly root?: unknown } | null;
    const title = typeof input?.title === "string" ? input.title : undefined;
    return typeof input?.root === "string" && input.root ? suggestProjectDir(title, input.root) : suggestProjectDir(title);
  });
  ipcMain.handle(OPRN_CHANNELS.startChooseProjectRoot, (event: IpcMainInvokeEvent, _payload: unknown) =>
    askForDirectory(BrowserWindow.fromWebContents(event.sender), "새 게임을 만들 위치 선택", true));
  ipcMain.handle(OPRN_CHANNELS.startOpenFolder, async (event: IpcMainInvokeEvent, payload: unknown) => {
    if (!trustedRendererSender(event)) return null;
    const owner = BrowserWindow.fromWebContents(event.sender);
    if (!owner) return null;
    const id = event.sender.id;
    if (folderSwitching.has(id)) return null;
    folderSwitching.add(id);
    try {
      const requested = (payload as { readonly projectDir?: unknown } | null)?.projectDir;
      const dir = requested === undefined
        ? await askForDirectory(owner, "프로젝트 폴더 열기")
        : inspectProjectFolder(requested);
      if (!dir && requested !== undefined) throw new Error("열 프로젝트 폴더를 찾지 못했습니다.");
      if (!dir || owner.isDestroyed()) return null;
      if (!(await mayReplaceFolder(owner))) return null;
      if (requested !== undefined && inspectProjectFolder(requested) !== dir) throw new Error("열 프로젝트 폴더를 찾지 못했습니다.");
      // 폴더 선택 창에서 직접 고른 폴더는 기존 초기화 동작도 지원한다.
      const isNew = !sessions.directoryExists(dir);
      const session = await openWindowSession(id, dir);
      if (!session) return null;
      replacingDocument.add(id);
      recordRecentProject(session.projectDir, session.store.info().title ?? session.projectDir);
      return { projectDir: session.projectDir, isNew, projectId: session.store.projectId };
    } finally {
      if (!replacingDocument.has(id)) releaseFolderSwitchEdits(owner, id);
      folderSwitching.delete(id);
    }
  });
  ipcMain.handle(OPRN_CHANNELS.startOpenRecent, async (event: IpcMainInvokeEvent, payload: unknown) => {
    if (!trustedRendererSender(event)) return null;
    const owner = BrowserWindow.fromWebContents(event.sender);
    const senderId = event.sender.id;
    // The editor's folder picker uses startOpenFolder, which flushes before replacing a session.
    if (!owner || sessions.get(senderId) || folderSwitching.has(senderId)) return null;
    const dir = recentProjectDir((payload as { readonly projectDir?: unknown } | null)?.projectDir);
    if (!dir) return null;
    const existing = windowAlreadyOpening(dir);
    if (existing && existing !== owner) {
      openRecentWindow(dir);
      return { projectDir: dir, projectId: sessions.get(existing.webContents.id)?.store.projectId ?? null, focusedExisting: true };
    }
    explicitProjectDir.set(owner, dir);
    folderSwitching.add(senderId);
    try {
      const session = await openWindowSession(senderId, dir);
      if (!session) return null;
      recordRecentProject(session.projectDir, session.store.info().title ?? session.projectDir);
      return { projectDir: session.projectDir, projectId: session.store.projectId };
    } finally {
      explicitProjectDir.delete(owner);
      folderSwitching.delete(senderId);
    }
  });
  ipcMain.handle(OPRN_CHANNELS.startManageRecent, async (event: IpcMainInvokeEvent, payload: unknown) => {
    if (!trustedRendererSender(event)) return false;
    const owner = BrowserWindow.fromWebContents(event.sender);
    if (!owner) return false;
    const input = payload as { readonly projectDir?: unknown; readonly action?: unknown } | null;
    const dir = recentProjectDir(input?.projectDir);
    if (!dir) throw new Error("프로젝트 폴더를 찾을 수 없습니다.");
    if (input?.action === "open-window") { openRecentWindow(dir); return true; }
    if (input?.action === "reveal") { shell.showItemInFolder(dir); return true; }
    if (input?.action !== "duplicate" && input?.action !== "trash") return false;
    if (isProtectedRecentFolder(dir)) throw new Error("앱에 포함된 프로젝트 폴더는 변경할 수 없습니다.");
    if (hasRecentFolderChange(dir)) throw new Error("이 프로젝트의 폴더 작업이 이미 진행 중입니다.");

    if (input.action === "trash") {
      requireClosedRecentFolder(dir);
      const before = lstatSync(dir);
      const { response } = await dialog.showMessageBox(owner, {
        type: "warning",
        title: "프로젝트 삭제",
        message: "이 프로젝트 폴더를 휴지통으로 이동할까요?",
        detail: `프로젝트 파일과 소재가 함께 이동합니다.\n\n${dir}`,
        buttons: ["취소", "휴지통으로 이동"],
        cancelId: 0,
        defaultId: 0,
      });
      if (response !== 1 || owner.isDestroyed()) return false;
      if (recentProjectDir(input.projectDir) !== dir || isProtectedRecentFolder(dir) || hasRecentFolderChange(dir)) {
        throw new Error("프로젝트 폴더가 바뀌었습니다. 목록을 확인해 주세요.");
      }
      const after = lstatSync(dir);
      if (before.dev !== after.dev || before.ino !== after.ino) throw new Error("프로젝트 폴더가 바뀌었습니다. 목록을 확인해 주세요.");
      requireClosedRecentFolder(dir);
    }

    recentFolderChanges.add(dir);
    try {
      if (input.action === "duplicate") {
        const copy = await duplicateProjectFolder(dir).catch((error: unknown) => {
          console.warn("[project] 복제 실패:", error);
          throw new Error("프로젝트를 복제하지 못했습니다.");
        });
        try { recordRecentProject(copy.projectDir, copy.title, null); }
        catch { throw new Error(`사본을 만들었지만 최근 목록에 넣지 못했습니다.\n${copy.projectDir}`); }
      } else {
        await shell.trashItem(dir).catch((error: unknown) => {
          console.warn("[project] 휴지통 이동 실패:", error);
          throw new Error("프로젝트를 휴지통으로 이동하지 못했습니다.");
        });
        try { forgetRecentProject(input.projectDir); buildMenu(); }
        catch { throw new Error("휴지통으로 이동했지만 최근 목록을 갱신하지 못했습니다."); }
      }
      return true;
    } finally {
      recentFolderChanges.delete(dir);
    }
  });
  ipcMain.handle(OPRN_CHANNELS.startRenameProject, async (event: IpcMainInvokeEvent, payload: unknown) => {
    if (!trustedRendererSender(event)) return null;
    const input = payload as { readonly projectDir?: unknown; readonly title?: unknown } | null;
    const dir = recentProjectDir(input?.projectDir);
    const title = typeof input?.title === "string" ? input.title.trim().slice(0, 80) : "";
    if (!dir || !title) return null;
    if (isProtectedRecentFolder(dir) || hasRecentFolderChange(dir)) return null;
    requireClosedRecentFolder(dir);
    // Do not rename a saved document behind an editor that can overwrite it from memory.
    const key = `rename:${dir}`;
    recentFolderChanges.add(dir);
    try {
      const session = await sessions.open(key, dir);
      const snapshot = session.store.loadSnapshot();
      if (snapshot) await session.store.saveProject({ ...snapshot.project, meta: { ...snapshot.project.meta, title } });
      renameRecentEntry(dir, title);
      buildMenu();
      return { projectDir: dir, title };
    } finally {
      sessions.close(key);
      recentFolderChanges.delete(dir);
    }
  });
  ipcMain.handle(OPRN_CHANNELS.startForgetRecent, (event: IpcMainInvokeEvent, payload: unknown) => {
    if (!trustedRendererSender(event)) return false;
    const forgotten = forgetRecentProject((payload as { readonly projectDir?: unknown } | null)?.projectDir);
    if (forgotten) buildMenu();
    return forgotten;
  });
  ipcMain.handle(OPRN_CHANNELS.startCreateProject, async (event: IpcMainInvokeEvent, payload: unknown) => {
    const senderId = event.sender.id;
    const input = payload as { readonly title?: string; readonly seed?: string; readonly projectDir?: string };
    if (folderSwitching.has(senderId)) return null;
    folderSwitching.add(senderId);
    const staging = `create:${senderId}`;
    try {
      let dir: string;
      // 시작 화면은 저장 위치를 미리 보여 주고 확정된 경로를 보낸다. 경로가 없으면 대화상자를 연다.
      // 어느 쪽이든 파일이 있는 폴더는 거절한다.
      if (typeof input?.projectDir === "string" && input.projectDir) {
        dir = prepareNewProjectDir(input.projectDir);
      } else {
        const picked = await askForDirectory(BrowserWindow.fromWebContents(event.sender), "새 프로젝트 폴더 선택", true);
        if (!picked || event.sender.isDestroyed()) return null;
        dir = acceptMenuFolder(picked, "new");
      }
      // 씨앗 검증·저장 실패 시 현재 편집기가 여전히 원래 폴더를 가리켜야 한다.
      if (typeof input.seed === "string" && input.seed.length > 0) {
        const target = await sessions.open(staging, dir);
        const saved = await target.store.saveSerialized(input.seed, null);
        if (saved.kind !== "saved") throw new Error("새 프로젝트 폴더에 시작 데이터를 저장하지 못했습니다.");
      }
      if (event.sender.isDestroyed()) return null;
      const session = await openWindowSession(senderId, dir);
      if (!session) return null;
      replacingDocument.add(senderId);
      recordRecentProject(session.projectDir, input.title ?? "새 프로젝트");
      // 세션이 정규화한 경로(realpath)를 돌려준다 — 시작 화면 인계가 편집기가 연 폴더와 같은 문자열로 비교한다.
      return { projectDir: session.projectDir, projectId: session.store.projectId };
    } finally {
      sessions.close(staging);
      folderSwitching.delete(senderId);
    }
  });
  ipcMain.handle(OPRN_CHANNELS.startImportFile, async (event: IpcMainInvokeEvent, payload: unknown) => {
    return { projectDir: null, imported: false };
  });
  // @deprecated multi-user team collaboration is not supported yet (2026-10-21). 시작 화면이 부르지 않는다.
  ipcMain.handle(OPRN_CHANNELS.startJoinTeam, async (_event: IpcMainInvokeEvent, payload: unknown) => {
    if (!TEAM_COLLAB_ENABLED) return { ok: false, error: "팀 협업은 아직 지원하지 않습니다." } satisfies JoinTeamResult;
    const url = (payload as { readonly url?: unknown } | null)?.url;
    return joinTeam(typeof url === "string" ? url : "");
  });
  ipcMain.handle(OPRN_CHANNELS.startRecentTeams, () => (TEAM_COLLAB_ENABLED ? listRecentTeams() : []));
  ipcMain.on(OPRN_CHANNELS.startScreenReady, (event) => {
    mainMark("startScreenReady");
    revealOnStartReady.get(event.sender.id)?.();
  });
  registerIpcHandlers(sessions, (webContentsId) => {
    const window = BrowserWindow.getAllWindows().find((candidate) => !candidate.isDestroyed() && candidate.webContents.id === webContentsId);
    const projectDir = sessions.get(webContentsId)?.projectDir;
    if (window && projectDir) scheduleLastViewAfterSave(window, projectDir);
  });
  for (const channel of Object.values(AGENT_CHANNELS)) {
    ipcMain.handle(channel, (_event: IpcMainInvokeEvent, payload: unknown) => dispatchAgentChannel(requireAgentHost(), channel, payload));
  }
  registerAssetBrowser();
  registerAssetStore({ hasProject: (webContentsId) => sessions.get(webContentsId) !== null });
  registerAppUpdate({
    getOpenProjectDirs: () => {
      const windows = [...appWindows].filter((window) => !window.isDestroyed());
      // 포커스된 창의 프로젝트를 첫 번째로 두어 업데이트 뒤 가장 먼저 복원되게 한다.
      windows.sort((a, b) => Number(b.isFocused()) - Number(a.isFocused()));
      const dirs: string[] = [];
      for (const window of windows) {
        const dir = sessions.get(window.webContents.id)?.projectDir;
        if (dir) dirs.push(dir);
      }
      return dirs;
    },
  });
  registerDeepLinkProtocol();
  mainMark("handlersRegistered");
  // 첫 실행 인자(Windows·Linux)와 본체를 읽기 전에 온 링크·두 번째 실행을 이제 처리한다. 이후 것은 바로 받는다.
  // 두 번째 실행: 프로젝트 폴더면 그 폴더를 연다. 링크만 있으면 창을 더 열지 않는다. 둘 다 없으면 새 시작 화면.
  // macOS 는 폴더를 second-instance argv 가 아니라 open-file 로 보낸다. 둘은 순서가 정해져 있지 않아,
  // 경로 없는 두 번째 실행은 open-file 이 같은 폴더를 여는 동안이면 시작 화면을 더 만들지 않는다.
  let lastOpenFileAt = 0;
  const onSecondInstance = (launch: SecondInstanceLaunch): void => {
    const link = findStoreDeepLinkArg(launch.argv);
    if (link) acceptStoreDeepLink(link);
    // QA 진입점은 명령줄 폴더를 보지 않는다. OPRN_OPEN_PROJECT_DIR 은 잠금을 끄지만, 잠금이 켜진 채
    // 그 변수가 남아 있으면 예전처럼 링크 아니면 새 창이다.
    if (process.env.OPRN_SMOKE_PAGE !== undefined || process.env.OPRN_OPEN_PROJECT_DIR !== undefined) {
      if (!link) createWindow();
      return;
    }
    const found = inspectCliProjectArgs(launch.argv, launch.cwd, { fromIndex: electronUserArgIndex() });
    warnIgnoredCliPaths(found.ignored);
    if (found.dir) {
      void openProjectFromCli(found.dir);
      return;
    }
    if (!link) {
      if (process.platform === "darwin") {
        setTimeout(() => {
          if (quitRequested || Date.now() - lastOpenFileAt < 1000) return;
          createWindow();
        }, 200);
        return;
      }
      createWindow();
    }
  };
  const early = boot.attachLinks(acceptStoreDeepLink, onSecondInstance);
  const initialLink = findStoreDeepLinkArg(process.argv);
  for (const link of [...(initialLink ? [initialLink] : []), ...early.links]) acceptStoreDeepLink(link);
  for (const launch of early.secondInstances) onSecondInstance(launch);
  // macOS open-file. 첫 창이 이미 이 폴더를 열었으면 다시 열지 않는다(숨은 창을 창 모드로 띄우지 않게).
  const acceptOpenedPath = (filePath: string): void => {
    if (process.env.OPRN_SMOKE_PAGE !== undefined || process.env.OPRN_OPEN_PROJECT_DIR !== undefined) return;
    const dir = projectDirFromOpenPath(filePath);
    if (!dir) {
      console.warn(`[project] 연 항목을 프로젝트로 열지 않았습니다 (project.sqlite 가 있는 폴더가 아님): ${filePath}`);
      return;
    }
    lastOpenFileAt = Date.now();
    if (openedAtBoot && safeRealpath(dir) === safeRealpath(openedAtBoot)) return;
    void openProjectFromCli(dir);
  };
  for (const filePath of takePendingOpenFiles(acceptOpenedPath)) acceptOpenedPath(filePath);
  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
}

function closeBackgroundServices(): void {
  const companion = companionServer;
  companionServer = null;
  void companion?.close();
  const host = agentHost;
  agentHost = null;
  host?.close();
  for (const teamHost of teamHosts.values()) void teamHost.close();
  teamHosts.clear();
}

app.on("before-quit", (event) => {
  // 업데이트 칩으로 재시작: 렌더러가 저장을 마친 뒤 부른다. 저장 확인을 다시 거치면 설치기가 기다리다 끝난다.
  // quitAndInstall 이 성공해 app.quit() 에 들어온 시점이므로 AI 워커·호스트·창을 즉시 함께 정리한다.
  if (isInstallingAppUpdate()) {
    closeBackgroundServices();
    destroyAuxiliaryChildren();
    for (const window of appWindows) if (!window.isDestroyed()) window.destroy();
    return;
  }
  if (closeInProgress) { event.preventDefault(); return; }
  const windows = [...appWindows].filter((window) => !window.isDestroyed());
  const owner = windows.find((window) => window.isFocused() && flushReady.has(window.webContents.id))
    ?? windows.find((window) => flushReady.has(window.webContents.id));
  if (owner) {
    event.preventDefault();
    void closeWindows(windows, owner, true);
    return;
  }
  destroyAuxiliaryChildren();
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin" && !closeInProgress) app.quit();
});

app.on("will-quit", () => {
  closeBackgroundServices();
});
