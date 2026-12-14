import type { CloseSaveMode } from "../shared/closeFlow";
import { contextBridge, ipcRenderer } from "electron";
import { OPRN_APP_SCHEME, OPRN_CHANNELS } from "../shared/channels";
import { windowChromeFor } from "../shared/windowControl";

const invoke = (channel: string) => (payload?: unknown) => ipcRenderer.invoke(channel, payload);

const bridge = {
  closeIsHostDriven: true,
  /** app:// 로 열린 데스크톱 창만 true — 카탈로그 BGM 을 처음 재생할 때 받는다(electron/main/bgmOnDemand.ts). */
  bgmOnDemand: typeof location !== "undefined" && location.protocol === `${OPRN_APP_SCHEME}:`,
  windowControl: invoke(OPRN_CHANNELS.windowControl),
  /** 렌더러가 창 단추 방식(OS 신호등 vs 직접 그림)을 동기로 고르도록 프리로드 시점에 준다. */
  platform: windowChromeFor(process.platform).platform,
  windowState: invoke(OPRN_CHANNELS.windowState),
  onWindowState: (callback: (state: { fullscreen: boolean; maximized: boolean }) => void): (() => void) => {
    const listener = (_event: unknown, state: unknown): void => {
      const value = (state ?? {}) as { fullscreen?: unknown; maximized?: unknown };
      callback({ fullscreen: Boolean(value.fullscreen), maximized: Boolean(value.maximized) });
    };
    ipcRenderer.on(OPRN_CHANNELS.windowState, listener);
    return () => ipcRenderer.removeListener(OPRN_CHANNELS.windowState, listener);
  },
  windowFullscreen: invoke(OPRN_CHANNELS.windowFullscreen),
  onWindowFullscreen: (callback: (fullscreen: boolean) => void): (() => void) => {
    const listener = (_event: unknown, fullscreen: unknown): void => callback(Boolean(fullscreen));
    ipcRenderer.on(OPRN_CHANNELS.windowFullscreen, listener);
    return () => ipcRenderer.removeListener(OPRN_CHANNELS.windowFullscreen, listener);
  },
  startScreenReady: (): void => ipcRenderer.send(OPRN_CHANNELS.startScreenReady),
  team: { status: invoke(OPRN_CHANNELS.teamStatus), lock: invoke(OPRN_CHANNELS.teamLock) },
  // 동반 서비스 출처는 실행할 때마다 다른 포트라 프리로드 시점에 한 번 동기로 받는다.
  companionOrigin: (() => {
    try {
      return ipcRenderer.sendSync(OPRN_CHANNELS.companionOrigin) ?? null;
    } catch {
      return null;
    }
  })(),
  companionToken: (() => {
    try {
      return ipcRenderer.sendSync(OPRN_CHANNELS.companionToken) ?? null;
    } catch {
      return null;
    }
  })(),
  project: {
    status: invoke(OPRN_CHANNELS.projectStatus),
    probe: invoke(OPRN_CHANNELS.projectProbe),
    open: invoke(OPRN_CHANNELS.projectOpen),
    load: invoke(OPRN_CHANNELS.projectLoad),
    loadFolded: invoke(OPRN_CHANNELS.projectLoadFolded),
    tilesetBlobs: invoke(OPRN_CHANNELS.projectTilesetBlobs),
    save: invoke(OPRN_CHANNELS.projectSave),
    saveMapPatch: invoke(OPRN_CHANNELS.projectSaveMapPatch),
    dataVersion: invoke(OPRN_CHANNELS.projectDataVersion),
    separateMedia: invoke(OPRN_CHANNELS.projectSeparateMedia),
    backup: invoke(OPRN_CHANNELS.projectBackup),
    saveCover: invoke(OPRN_CHANNELS.projectSaveCover),
    listBackups: invoke(OPRN_CHANNELS.projectListBackups),
    restoreBackup: invoke(OPRN_CHANNELS.projectRestoreBackup),
  },
  /** 에이전트 모드(실험) — electron/main/agentHost.ts. */
  agent: {
    detect: invoke("oprn:agent.detect"),
    start: invoke("oprn:agent.start"),
    prompt: invoke("oprn:agent.prompt"),
    cancel: invoke("oprn:agent.cancel"),
    permission: invoke("oprn:agent.permission"),
    toolResult: invoke("oprn:agent.toolResult"),
    poll: invoke("oprn:agent.poll"),
    stop: invoke("oprn:agent.stop"),
    install: invoke("oprn:agent.install"),
    uninstall: invoke("oprn:agent.uninstall"),
    login: invoke("oprn:agent.login"),
    loginCode: invoke("oprn:agent.loginCode"),
    cancelLogin: invoke("oprn:agent.cancelLogin"),
  },
  commits: {
    record: invoke(OPRN_CHANNELS.commitsRecord),
    list: invoke(OPRN_CHANNELS.commitsList),
  },
  ai: {
    recordActivity: invoke(OPRN_CHANNELS.aiRecordActivity),
    listActivity: invoke(OPRN_CHANNELS.aiListActivity),
    recordConversation: invoke(OPRN_CHANNELS.aiRecordConversation),
    listConversations: invoke(OPRN_CHANNELS.aiListConversations),
    loadConversation: invoke(OPRN_CHANNELS.aiLoadConversation),
    recordAnalysisRun: invoke(OPRN_CHANNELS.aiRecordAnalysisRun),
  },
  assets: {
    put: invoke(OPRN_CHANNELS.assetsPut),
    list: invoke(OPRN_CHANNELS.assetsList),
    read: invoke(OPRN_CHANNELS.assetsRead),
    pruneUnused: invoke(OPRN_CHANNELS.assetsPruneUnused),
  },
  assetBaseUrl: (projectId: string) => `oprn-asset://${projectId}/`,
  lifecycle: {
    onFlushBeforeClose: (callback: (requestId: number, mode: CloseSaveMode) => void): void => {
      ipcRenderer.on(OPRN_CHANNELS.lifecycleFlushBeforeClose, (_event, requestId: number, mode: CloseSaveMode) => callback(requestId, mode));
    },
    flushDone: (requestId: number, ok: boolean) => ipcRenderer.invoke(OPRN_CHANNELS.lifecycleFlushDone, requestId, ok === true),
    onSaveRequest: (callback: () => void): void => {
      ipcRenderer.on(OPRN_CHANNELS.lifecycleSave, () => callback());
    },
    onFlushBeforeReload: (callback: () => void): void => {
      ipcRenderer.on(OPRN_CHANNELS.lifecycleFlushBeforeReload, () => callback());
    },
    flushReloadDone: (ok: boolean) => ipcRenderer.invoke(OPRN_CHANNELS.lifecycleFlushReloadDone, ok === true),
    markFlushReady: (): void => { ipcRenderer.sendSync(OPRN_CHANNELS.lifecycleFlushReady); },
    noteUnsavedReloadBlock: (): void => { ipcRenderer.sendSync(OPRN_CHANNELS.lifecycleReloadBlocked); },
    onFlushBeforeReplace: (callback: (requestId: number) => void): void => {
      ipcRenderer.on(OPRN_CHANNELS.lifecycleFlushBeforeReplace, (_event, requestId: number) => callback(requestId));
    },
    flushReplaceDone: (requestId: number, report: { readonly kind: string; readonly dirty: boolean }): void => {
      ipcRenderer.send(OPRN_CHANNELS.lifecycleFlushReplaceDone, requestId, report);
    },
    onReleaseReplace: (callback: (requestId: number) => void): void => {
      ipcRenderer.on(OPRN_CHANNELS.lifecycleReleaseReplace, (_event, requestId: number) => callback(requestId));
    },
    flushReplaceReady: (): void => {
      ipcRenderer.send(OPRN_CHANNELS.lifecycleFlushReplaceReady);
    },  },
  /** 편집기 부팅 동안 보일 마지막 편집 화면 그림. 없으면 null. public/boot-splash.js 가 부른다. */
  resume: { lastView: invoke(OPRN_CHANNELS.resumeLastView), editorReady: (): void => ipcRenderer.send(OPRN_CHANNELS.resumeEditorReady) },
  start: {
    recentProjects: invoke(OPRN_CHANNELS.startRecentProjects),
    openFolder: invoke(OPRN_CHANNELS.startOpenFolder),
    manageRecent: invoke(OPRN_CHANNELS.startManageRecent),
    openRecent: invoke(OPRN_CHANNELS.startOpenRecent),
    renameProject: invoke(OPRN_CHANNELS.startRenameProject),
    forgetRecent: invoke(OPRN_CHANNELS.startForgetRecent),
    createProject: invoke(OPRN_CHANNELS.startCreateProject),
    importFile: invoke(OPRN_CHANNELS.startImportFile),
    suggestProjectDir: invoke(OPRN_CHANNELS.startSuggestProjectDir),
    chooseProjectRoot: invoke(OPRN_CHANNELS.startChooseProjectRoot),
    coverSource: invoke(OPRN_CHANNELS.startCoverSource),
    saveCover: invoke(OPRN_CHANNELS.startSaveCover),
    joinTeam: invoke(OPRN_CHANNELS.startJoinTeam),
    recentTeams: invoke(OPRN_CHANNELS.startRecentTeams),
  },
  assetBrowser: {
    open: invoke(OPRN_CHANNELS.assetBrowserOpen),
    setBounds: invoke(OPRN_CHANNELS.assetBrowserBounds),
    close: invoke(OPRN_CHANNELS.assetBrowserClose),
    onDownload: (callback: (payload: unknown) => void): (() => void) => {
      const listener = (_event: unknown, payload: unknown): void => callback(payload);
      ipcRenderer.on(OPRN_CHANNELS.assetBrowserDownload, listener);
      return () => ipcRenderer.removeListener(OPRN_CHANNELS.assetBrowserDownload, listener);
    },
  },
  store: {
    status: invoke(OPRN_CHANNELS.storeStatus),
    setUrl: invoke(OPRN_CHANNELS.storeSetUrl),
    catalog: invoke(OPRN_CHANNELS.storeCatalog),
    item: invoke(OPRN_CHANNELS.storeItem),
    blob: invoke(OPRN_CHANNELS.storeBlob),
    manifest: invoke(OPRN_CHANNELS.storeManifest),
    installed: invoke(OPRN_CHANNELS.storeInstalled),
    install: invoke(OPRN_CHANNELS.storeInstall),
    uninstall: invoke(OPRN_CHANNELS.storeUninstall),
    package: invoke(OPRN_CHANNELS.storePackage),
    mine: invoke(OPRN_CHANNELS.storeMine),
    login: invoke(OPRN_CHANNELS.storeLogin),
    logout: invoke(OPRN_CHANNELS.storeLogout),
    upload: invoke(OPRN_CHANNELS.storeUpload),
    visibility: invoke(OPRN_CHANNELS.storeVisibility),
    gameMine: invoke(OPRN_CHANNELS.storeGameMine),
    gamePublish: invoke(OPRN_CHANNELS.storeGamePublish),
    gameDeclaration: invoke(OPRN_CHANNELS.storeGameDeclaration),
    gamePost: invoke(OPRN_CHANNELS.storeGamePost),
    gameReviews: invoke(OPRN_CHANNELS.storeGameReviews),
    reviewReply: invoke(OPRN_CHANNELS.storeReviewReply),
    gameCurrent: invoke(OPRN_CHANNELS.storeGameCurrent),
    report: invoke(OPRN_CHANNELS.storeReport),
    concepts: invoke(OPRN_CHANNELS.storeConcepts),
    concept: invoke(OPRN_CHANNELS.storeConcept),
    conceptMade: invoke(OPRN_CHANNELS.storeConceptMade),
    onProgress: (callback: (payload: unknown) => void): (() => void) => {
      const listener = (_event: unknown, payload: unknown): void => callback(payload);
      ipcRenderer.on(OPRN_CHANNELS.storeProgress, listener);
      return () => ipcRenderer.removeListener(OPRN_CHANNELS.storeProgress, listener);
    },
    onChanged: (callback: (payload: unknown) => void): (() => void) => {
      const listener = (_event: unknown, payload: unknown): void => callback(payload);
      ipcRenderer.on(OPRN_CHANNELS.storeChanged, listener);
      return () => ipcRenderer.removeListener(OPRN_CHANNELS.storeChanged, listener);
    },
    takeOpenLink: invoke(OPRN_CHANNELS.storeTakeOpenLink),
    onOpenLink: (callback: (payload: unknown) => void): (() => void) => {
      const listener = (_event: unknown, payload: unknown): void => callback(payload);
      ipcRenderer.on(OPRN_CHANNELS.storeOpenLink, listener);
      return () => ipcRenderer.removeListener(OPRN_CHANNELS.storeOpenLink, listener);
    },
  },
  update: {
    status: invoke(OPRN_CHANNELS.updateStatus),
    check: invoke(OPRN_CHANNELS.updateCheck),
    download: invoke(OPRN_CHANNELS.updateDownload),
    cancel: invoke(OPRN_CHANNELS.updateCancel),
    install: invoke(OPRN_CHANNELS.updateInstall),
    openDownload: invoke(OPRN_CHANNELS.updateOpenDownload),
    setEnabled: invoke(OPRN_CHANNELS.updateSetEnabled),
    setPrefs: invoke(OPRN_CHANNELS.updateSetPrefs),
    clearCache: invoke(OPRN_CHANNELS.updateClearCache),
    takeWhatsNew: invoke(OPRN_CHANNELS.updateTakeWhatsNew),
    onState: (callback: (payload: unknown) => void): (() => void) => {
      const listener = (_event: unknown, payload: unknown): void => callback(payload);
      ipcRenderer.on(OPRN_CHANNELS.updateState, listener);
      return () => ipcRenderer.removeListener(OPRN_CHANNELS.updateState, listener);
    },
  },
} as const;

contextBridge.exposeInMainWorld("oprn", bridge);
