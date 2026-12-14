// 앱 자동 업데이트(메인). 흐름과 판단은 electron/shared/appUpdate.ts, 칩은 src/app/appUpdateChip.ts.
//
// 공급자는 GitHub 릴리스다(공개 저장소). 패키지 안 app-update.yml(electron-builder publish 설정)이 주소를 갖는다.
// 릴리스 워크플로가 latest.yml·latest-linux.yml·blockmap 을 올린 판부터 실제로 받는다 — 그 전 판은 확인이 404 로 끝나고 조용히 넘어간다.
import { app, BrowserWindow, ipcMain, shell } from "electron";
import { appendFileSync, existsSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { readdir, rm, stat } from "node:fs/promises";
import { basename, dirname, join } from "node:path";
import { OPRN_CHANNELS } from "../shared/channels";
import {
  APP_UPDATE_CHECK_TIMEOUT_MS,
  APP_UPDATE_FIRST_CHECK_MS,
  APP_UPDATE_INTERVAL_MS,
  APP_UPDATE_REPO,
  appUpdateModeFor,
  appUpdateQuitAndInstallOptions,
  compareSemver,
  isReleaseNoteHeading,
  isSafeReleaseDownloadUrl,
  portableDownloadUrl,
  releasesLatestPageUrl,
  resolveValidReopenProjectDirs,
  restoreLaunchEnv,
  shouldRefreshPreparedUpdate,
  snapshotLaunchEnv,
  summarizeReleaseNotes,
  summarizeReleaseNotesRangeDetailed,
  type AppUpdateMode,
  type AppUpdatePrefsPatch,
  type AppUpdateReopenProjects,
  type AppUpdateState,
  type AppUpdateStatus,
  type AppUpdateWhatsNew,
  type ReleaseFeedEntry,
  type ReleaseNotesRangeSummary,
} from "../shared/appUpdate";

type Updater = typeof import("electron-updater").autoUpdater;
type CancellationTokenCtor = typeof import("electron-updater").CancellationToken;
type CancellationTokenInstance = InstanceType<CancellationTokenCtor>;

interface StoredPrefs {
  enabled: boolean;
  /** 새 버전 감지 시 백그라운드 자동 내려받기 여부(기본 true). false 면 알림만 띄우고 사용자가 원할 때 받는다. */
  autoDownload: boolean;
  /** 앱을 닫을 때 준비된 업데이트를 자동 설치할지 여부(기본 true). */
  installOnQuit: boolean;
  /** 상단 업데이트 칩 알림을 잠시 숨기는 만료 시각(epoch ms). */
  snoozedUntil?: number | null;
  /** 받아 둔 판의 「바뀐 점」. 그 판으로 켜졌을 때 한 번 보이고 지운다. */
  pending?: AppUpdateWhatsNew;
  /** 「지금 업데이트」 재시작 직전에 열려 있던 프로젝트 폴더 목록. 새 판 부팅 시 한 번 복원하고 지운다. */
  reopenAfterUpdate?: AppUpdateReopenProjects;
}

export interface RegisterAppUpdateOptions {
  /** 업데이트 재시작 후 다시 열 프로젝트 폴더 목록(포커스된 창 우선). */
  readonly getOpenProjectDirs?: () => readonly string[];
}

let mode: AppUpdateMode = "off";
let state: AppUpdateState = { kind: "idle" };
let prefs: StoredPrefs = { enabled: true, autoDownload: true, installOnQuit: true, snoozedUntil: null };
let whatsNew: AppUpdateWhatsNew | null = null;
let updater: Updater | null = null;
let CancellationTokenClass: CancellationTokenCtor | null = null;
let attachPromise: Promise<void> | null = null;
let firstCheckTimer: ReturnType<typeof setTimeout> | null = null;
let timer: ReturnType<typeof setInterval> | null = null;
let cleanupOldDirsTimer: ReturnType<typeof setTimeout> | null = null;
let installing = false;
let checkInFlight = false;
let manualCheckInFlight = false;
let manualDownloadOwned = false;
let activeDownloadToken: CancellationTokenInstance | null = null;
let activeDownloadCancelled = false;
let lastProgressBroadcastAt = 0;
let cachedCacheSizeBytes: number | null = null;
let preparedFallbackOnCheckError: Extract<AppUpdateState, { readonly kind: "ready" | "available" }> | null = null;
let readyRefreshInFlight: Promise<AppUpdateStatus> | null = null;
let openProjectDirsProvider: (() => readonly string[]) | null = null;
/** 켜질 때의 경로 환경 변수. 이 모듈은 main.ts 가 import 할 때 평가되므로 startApp 이 값을 쓰기 전이다. */
const launchEnv = snapshotLaunchEnv(process.env);

const prefsPath = (): string => join(app.getPath("userData"), "app-update.json");
/** CI 업데이트 e2e(scripts/qa/app-update-e2e.mjs)만 켠다. 다 받으면 칩을 누르거나(install) 앱을 끄고(quit) 줄을 남긴다. */
const e2eLog = (): string | undefined => process.env.OPRN_UPDATE_E2E_LOG || undefined;

function e2eNote(event: string, detail: Record<string, unknown> = {}): void {
  const file = e2eLog();
  if (!file) return;
  try {
    appendFileSync(file, `${JSON.stringify({ event, version: app.getVersion(), pid: process.pid, ...detail })}\n`);
  } catch (error) {
    console.warn("[update] e2e 기록 실패:", error);
  }
}

function readPrefs(): StoredPrefs {
  try {
    if (!existsSync(prefsPath())) {
      return { enabled: true, autoDownload: true, installOnQuit: true, snoozedUntil: null };
    }
    const raw = JSON.parse(readFileSync(prefsPath(), "utf8")) as Partial<StoredPrefs>;
    const rawPending = raw.pending;
    const pending: AppUpdateWhatsNew | undefined =
      rawPending && typeof rawPending.version === "string" && Array.isArray(rawPending.lines)
        ? {
            version: rawPending.version,
            ...(typeof rawPending.fromVersion === "string" && rawPending.fromVersion.trim()
              ? { fromVersion: rawPending.fromVersion.trim() }
              : {}),
            ...(typeof rawPending.versionCount === "number" && Number.isFinite(rawPending.versionCount) && rawPending.versionCount > 0
              ? { versionCount: Math.floor(rawPending.versionCount) }
              : {}),
            ...(typeof rawPending.omittedVersionCount === "number" && Number.isFinite(rawPending.omittedVersionCount) && rawPending.omittedVersionCount > 0
              ? { omittedVersionCount: Math.floor(rawPending.omittedVersionCount) }
              : {}),
            ...(rawPending.moreThanFetched === true ? { moreThanFetched: true } : {}),
            lines: rawPending.lines.filter((line): line is string => typeof line === "string"),
          }
        : undefined;
    const rawReopen = raw.reopenAfterUpdate;
    const reopenAfterUpdate: AppUpdateReopenProjects | undefined =
      rawReopen && Array.isArray(rawReopen.dirs) && typeof rawReopen.savedAt === "number" && Number.isFinite(rawReopen.savedAt)
        ? {
            dirs: rawReopen.dirs.filter((d): d is string => typeof d === "string" && d.trim().length > 0),
            savedAt: rawReopen.savedAt,
            ...(typeof rawReopen.targetVersion === "string" && rawReopen.targetVersion.trim()
              ? { targetVersion: rawReopen.targetVersion.trim() }
              : {}),
          }
        : undefined;
    const snoozedUntil = typeof raw.snoozedUntil === "number" && Number.isFinite(raw.snoozedUntil) && raw.snoozedUntil > Date.now()
      ? raw.snoozedUntil
      : null;
    return {
      enabled: raw.enabled !== false,
      autoDownload: raw.autoDownload !== false,
      installOnQuit: raw.installOnQuit !== false,
      snoozedUntil,
      ...(pending ? { pending } : {}),
      ...(reopenAfterUpdate ? { reopenAfterUpdate } : {}),
    };
  } catch {
    return { enabled: true, autoDownload: true, installOnQuit: true, snoozedUntil: null };
  }
}

function writePrefs(): void {
  try {
    writeFileSync(prefsPath(), `${JSON.stringify(prefs, null, 2)}\n`);
  } catch (error) {
    console.warn("[update] 설정 저장 실패:", error);
  }
}

/**
 * 업데이트 재시작 직전에 열려 있던 프로젝트 폴더 목록을 한 번 꺼내고 기록을 지운다.
 * `main.ts` 의 `startApp` 초입(첫 창 생성 직전)에 호출되므로 `registerAppUpdate()` 전에도 독립 동작한다.
 */
export function takePendingUpdateReopenDirs(): string[] {
  if (e2eLog()) return [];
  const stored = readPrefs();
  if (!stored.reopenAfterUpdate) return [];
  const validDirs = resolveValidReopenProjectDirs(stored.reopenAfterUpdate)
    .filter((dir) => existsSync(join(dir, "project.sqlite")));
  delete stored.reopenAfterUpdate;
  prefs = { ...prefs, ...stored };
  delete prefs.reopenAfterUpdate;
  writePrefs();
  return validDirs;
}

/**
 * 이번 부팅이 업데이트 직후라면 스플래시에 표시할 버전 문자열을 미리 본다(소비하지 않음).
 */
export function peekPendingUpdateSplashVersion(): string | null {
  if (e2eLog()) return null;
  const stored = readPrefs();
  if (stored.pending?.version === app.getVersion()) return stored.pending.version;
  if (stored.reopenAfterUpdate && resolveValidReopenProjectDirs(stored.reopenAfterUpdate).length > 0) {
    return app.getVersion();
  }
  return null;
}

function resolveUpdaterCacheDir(): string | null {
  const helper = (updater as unknown as { downloadedUpdateHelper?: { cacheDir?: unknown } } | null)?.downloadedUpdateHelper;
  if (typeof helper?.cacheDir === "string" && helper.cacheDir) return helper.cacheDir;
  if (process.platform === "win32" && process.env.LOCALAPPDATA) {
    const candidate = join(process.env.LOCALAPPDATA, "oprn-updater");
    if (existsSync(candidate)) return candidate;
  }
  return null;
}

async function computeDirSizeBytes(dir: string): Promise<number> {
  let total = 0;
  try {
    const entries = await readdir(dir, { withFileTypes: true });
    for (const entry of entries) {
      const full = join(dir, entry.name);
      if (entry.isDirectory()) {
        total += await computeDirSizeBytes(full);
      } else if (entry.isFile()) {
        try {
          total += (await stat(full)).size;
        } catch {
          // ignore
        }
      }
    }
  } catch {
    return 0;
  }
  return total;
}

async function refreshCacheSizeAsync(): Promise<number | null> {
  const dir = resolveUpdaterCacheDir();
  if (!dir || !existsSync(dir)) {
    cachedCacheSizeBytes = 0;
    return 0;
  }
  const size = await computeDirSizeBytes(dir);
  cachedCacheSizeBytes = size;
  return size;
}

/**
 * Windows NSIS 가 업데이트 속도를 높이기 위해 O(1) Rename 으로 미뤄 둔 `$INSTDIR.old-<tick>` 형제 폴더를
 * 새 앱 부팅 뒤 백그라운드에서 조용히 정리한다.
 */
function scheduleCleanupStagedOldInstallDirs(): void {
  if (process.platform !== "win32" || !app.isPackaged || e2eLog()) return;
  if (cleanupOldDirsTimer) clearTimeout(cleanupOldDirsTimer);
  cleanupOldDirsTimer = setTimeout(() => {
    cleanupOldDirsTimer = null;
    void (async () => {
      try {
        const installDir = dirname(process.execPath);
        const parentDir = dirname(installDir);
        const base = basename(installDir);
        if (!base || parentDir === installDir) return;
        const prefix = `${base}.old-`;
        const entries = await readdir(parentDir, { withFileTypes: true });
        for (const entry of entries) {
          if (!entry.isDirectory()) continue;
          if (!entry.name.startsWith(prefix)) continue;
          const suffix = entry.name.slice(prefix.length);
          if (!/^\d+$/.test(suffix)) continue;
          const target = join(parentDir, entry.name);
          await rm(target, { recursive: true, force: true }).catch(() => {});
        }
      } catch {
        // 정리 실패는 치명적이지 않으므로 조용히 넘긴다.
      }
    })();
  }, 12_000);
}

function status(): AppUpdateStatus {
  const activeSnooze = typeof prefs.snoozedUntil === "number" && prefs.snoozedUntil > Date.now()
    ? prefs.snoozedUntil
    : null;
  return {
    mode,
    enabled: prefs.enabled,
    autoDownload: prefs.autoDownload,
    installOnQuit: prefs.installOnQuit,
    snoozedUntil: activeSnooze,
    cacheSizeBytes: cachedCacheSizeBytes,
    currentVersion: app.getVersion(),
    state,
  };
}

function setState(next: AppUpdateState): void {
  state = next;
  const payload = status();
  for (const window of BrowserWindow.getAllWindows()) {
    if (!window.isDestroyed()) window.webContents.send(OPRN_CHANNELS.updateState, payload);
  }
}

function isCancellationError(error: unknown): boolean {
  if (activeDownloadCancelled) return true;
  if (error instanceof Error) {
    if (error.name === "CancellationError") return true;
    if (/cancelled/i.test(error.message)) return true;
  }
  return false;
}

function friendlyUpdateError(error: unknown): string {
  const raw = error instanceof Error ? error.message : String(error);
  if (/ENOTFOUND|EAI_AGAIN|ETIMEDOUT|ECONNRESET|ERR_INTERNET_DISCONNECTED|AbortError|fetch failed/i.test(raw)) {
    return "네트워크에 연결할 수 없어 업데이트를 확인하지 못했어요.";
  }
  if (/404|Cannot find latest/i.test(raw)) {
    return "아직 이 환경용 업데이트 정보가 등록되지 않았어요.";
  }
  if (/403|rate limit/i.test(raw)) {
    return "잠시 후 다시 확인해 주세요 (요청 한도 초과).";
  }
  return "업데이트를 확인하지 못했어요. 잠시 후 다시 시도해 주세요.";
}

/**
 * GitHub 웹 `releases/latest` JSON 으로 현재 최신 정식 태그만 가볍게 확인한다(API 60/hr 제한 없음).
 * 이미 `ready` 상태일 때 665MB 캐시 재해싱이나 UI 깜빡임 없이 더 새 판이 나왔는지 먼저 확인하기 위해 쓴다.
 */
async function fetchLatestPublishedVersion(timeoutMs = 8_000): Promise<string | null> {
  if (e2eLog()) return null;
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetch(releasesLatestPageUrl(), {
      headers: {
        Accept: "application/json",
        "User-Agent": `OPRN-Studio/${app.getVersion()}`,
      },
      signal: controller.signal,
    });
    if (!response.ok) return null;
    const data = (await response.json()) as { tag_name?: unknown };
    const latest = typeof data.tag_name === "string" ? data.tag_name.replace(/^v/i, "").trim() : "";
    return latest || null;
  } catch {
    return null;
  } finally {
    clearTimeout(timeout);
  }
}

/**
 * `ready` 상태(이전 판 다운로드 완료)에서 재시작 없이 더 새 판으로 갈아탈 때,
 * electron-updater 가 `cacheDir/current.blockmap` 에 미리 복사해 둔 중간 판의 blockmap 을 지운다.
 * 지우지 않으면 설치된 구버전 `installer.exe` 와 중간 판 blockmap 이 어긋나 차등 다운로드가 체크섬 불일치로 실패하고
 * 665MB 전체 재다운로드로 떨어진다. 비워 두면 electron-updater 가 서버에서 현재 실행 버전의 정품 blockmap 을 받아 차등 성공한다.
 */
function clearStaleCachedBlockMap(activeUpdater: Updater): void {
  try {
    const helper = (activeUpdater as unknown as { downloadedUpdateHelper?: { cacheDir?: unknown } }).downloadedUpdateHelper;
    if (typeof helper?.cacheDir !== "string" || !helper.cacheDir) return;
    rmSync(join(helper.cacheDir, "current.blockmap"), { force: true });
  } catch {
    // 무시 — 없거나 삭제 실패해도 electron-updater 가 전체 받기로 안전하게 폴백한다.
  }
}

async function check(): Promise<void> {
  if (!updater || !prefs.enabled || installing || checkInFlight) return;
  if (state.kind === "checking" || state.kind === "downloading") return;
  checkInFlight = true;
  try {
    if (state.kind === "ready") {
      if (e2eLog()) return;
      const preparedVersion = state.version;
      const latest = await fetchLatestPublishedVersion();
      if (!prefs.enabled || installing || state.kind !== "ready" || state.version !== preparedVersion) return;
      if (!shouldRefreshPreparedUpdate(preparedVersion, latest)) return;
      clearStaleCachedBlockMap(updater);
    }
    await updater.checkForUpdates();
  } catch (error) {
    // 오프라인·릴리스에 latest.yml 이 아직 없음 등. 자동 확인은 사용자에게 보일 일이 아니다.
    console.warn("[update] 확인 실패:", error instanceof Error ? error.message : String(error));
  } finally {
    checkInFlight = false;
  }
}

const RELEASE_NOTES_MAX_ITEMS = 10;
// 여러 버전이 밀렸을 때 재시작 뒤 안내에도 같은 목록을 보인다(제목 줄 포함) — 옛 8줄 한도는 한 판 분량이었다.
const WHATS_NEW_MAX_ITEMS = 45;
// 15~30분 자동 릴리스 환경에서는 하루만 지나도 30판이 넘는다 — GitHub API 1회 상한인 100판까지 한 번에 조회한다.
const RELEASE_RANGE_FETCH_COUNT = 100;

type RangeCache = { readonly key: string; readonly summary: ReleaseNotesRangeSummary };
let rangeCache: RangeCache | null = null;

/** 지금 판 초과·latest 이하의 릴리스 변경과 버전 수 통계를 모은다. 실패·없음은 null(호출한 쪽이 한 판짜리 노트를 그대로 둔다). */
async function fetchReleaseNotesRange(latest: string): Promise<ReleaseNotesRangeSummary | null> {
  if (e2eLog()) return null;
  const plain = String(latest).replace(/^v/i, "").trim();
  if (!plain) return null;
  const current = app.getVersion();
  const key = `${current}→${plain}`;
  if (rangeCache?.key === key) return rangeCache.summary;
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 8_000);
  try {
    const url = `https://api.github.com/repos/${APP_UPDATE_REPO.owner}/${APP_UPDATE_REPO.repo}/releases?per_page=${RELEASE_RANGE_FETCH_COUNT}`;
    const response = await fetch(url, {
      headers: {
        Accept: "application/vnd.github+json",
        "User-Agent": `OPRN-Studio/${current}`,
      },
      signal: controller.signal,
    });
    if (!response.ok) return null;
    const data = (await response.json()) as unknown;
    if (!Array.isArray(data)) return null;
    const summary = summarizeReleaseNotesRangeDetailed(data as readonly ReleaseFeedEntry[], current, plain, {
      perVersionMax: 5,
      totalMax: WHATS_NEW_MAX_ITEMS - 5,
      fetchedLimit: RELEASE_RANGE_FETCH_COUNT,
    });
    rangeCache = { key, summary };
    return summary;
  } catch {
    return null;
  } finally {
    clearTimeout(timeout);
  }
}

/**
 * 밀린 중간 버전이 있으면 그 변경과 통합 버전 수까지 모아 상태를 보강한다.
 * 밀린 게 하나뿐이면 노트가 이미 그 한 판 것이라 노트 본문은 바꾸지 않는다.
 * 릴리스 목록을 못 읽으면(오프라인·속도 제한) 받아 둔 한 판짜리 노트가 그대로 남는다.
 */
function hydrateReleaseNotes(version: string, existing: readonly string[]): void {
  if (e2eLog()) return;
  void fetchReleaseNotesRange(version).then((summary) => {
    if (!summary) return;
    const notes = summary.lines;
    const shouldReplaceNotes = notes.length > 0 && (existing.length === 0 || notes.some(isReleaseNoteHeading));
    const versionMeta = {
      ...(summary.versionCount > 0 ? { versionCount: summary.versionCount } : {}),
      ...(summary.omittedVersionCount > 0 ? { omittedVersionCount: summary.omittedVersionCount } : {}),
      ...(summary.moreThanFetched ? { moreThanFetched: true as const } : {}),
    };
    const hasMeta = Object.keys(versionMeta).length > 0;
    if (!shouldReplaceNotes && !hasMeta) return;
    if (state.kind === "downloading" && state.version === version) {
      setState({
        ...state,
        ...versionMeta,
        ...(shouldReplaceNotes ? { releaseNotes: notes } : {}),
      });
    } else if (state.kind === "ready" && state.version === version) {
      const nextNotes = shouldReplaceNotes ? notes : (state.releaseNotes ?? existing);
      setState({
        ...state,
        ...versionMeta,
        ...(nextNotes.length > 0 ? { releaseNotes: nextNotes } : {}),
      });
      if (prefs.pending?.version === version) {
        prefs.pending = {
          version,
          fromVersion: prefs.pending.fromVersion ?? app.getVersion(),
          ...versionMeta,
          lines: nextNotes.slice(0, WHATS_NEW_MAX_ITEMS),
        };
        writePrefs();
      }
    } else if (state.kind === "available" && state.version === version) {
      setState({
        ...state,
        ...versionMeta,
        ...(shouldReplaceNotes ? { releaseNotes: notes } : {}),
      });
    }
  });
}

async function checkViaGithubRelease(): Promise<void> {
  const previousAvailable = state.kind === "available" ? state : null;
  setState({ kind: "checking" });
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 10_000);
  try {
    const url = `https://api.github.com/repos/${APP_UPDATE_REPO.owner}/${APP_UPDATE_REPO.repo}/releases/latest`;
    const response = await fetch(url, {
      headers: {
        Accept: "application/vnd.github+json",
        "User-Agent": `OPRN-Studio/${app.getVersion()}`,
      },
      signal: controller.signal,
    });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const data = (await response.json()) as { tag_name?: unknown; html_url?: unknown; body?: unknown };
    const latest = typeof data.tag_name === "string" ? data.tag_name.replace(/^v/i, "").trim() : "";
    if (!latest) {
      setState(previousAvailable ?? { kind: "up-to-date", checkedAt: Date.now() });
      return;
    }
    if (compareSemver(latest, app.getVersion()) > 0) {
      const candidateUrl = typeof data.html_url === "string" ? data.html_url : "";
      const downloadUrl = isSafeReleaseDownloadUrl(candidateUrl) ? candidateUrl : releasesLatestPageUrl();
      const releaseNotes = summarizeReleaseNotes(data.body, RELEASE_NOTES_MAX_ITEMS);
      setState({
        kind: "available",
        version: latest,
        downloadUrl,
        ...(releaseNotes.length > 0 ? { releaseNotes } : {}),
      });
      hydrateReleaseNotes(latest, releaseNotes);
    } else {
      setState({ kind: "up-to-date", checkedAt: Date.now() });
    }
  } catch (error) {
    console.warn("[update] 수동 확인 실패(GitHub):", error instanceof Error ? error.message : String(error));
    if (previousAvailable) {
      setState(previousAvailable);
    } else {
      setState({ kind: "error", message: friendlyUpdateError(error) });
    }
  } finally {
    clearTimeout(timeout);
  }
}

function schedule(): void {
  if (firstCheckTimer) clearTimeout(firstCheckTimer);
  firstCheckTimer = null;
  if (timer) clearInterval(timer);
  timer = null;
  if (!prefs.enabled || mode === "off") return;
  firstCheckTimer = setTimeout(() => {
    firstCheckTimer = null;
    void check();
  }, APP_UPDATE_FIRST_CHECK_MS);
  timer = setInterval(() => void check(), APP_UPDATE_INTERVAL_MS);
}

function adoptWhatsNew(): void {
  const pending = prefs.pending;
  if (!pending) return;
  if (pending.version === app.getVersion()) {
    whatsNew = pending;
    delete prefs.pending;
    writePrefs();
  }
}

function beginUpdaterDownload(meta: {
  readonly version: string;
  readonly releaseNotes?: readonly string[];
  readonly versionCount?: number;
  readonly omittedVersionCount?: number;
  readonly moreThanFetched?: boolean;
}): void {
  if (!updater || mode !== "auto") return;
  activeDownloadCancelled = false;
  lastProgressBroadcastAt = 0;
  const token = CancellationTokenClass ? new CancellationTokenClass() : undefined;
  activeDownloadToken = token ?? null;
  // 첫 download-progress 가 오기 전(blockmap 차등 계산)에는 percent 를 비워 「준비 중…」으로 알린다(0% 정체 방지).
  setState({
    kind: "downloading",
    version: meta.version,
    ...(meta.versionCount ? { versionCount: meta.versionCount } : {}),
    ...(meta.omittedVersionCount ? { omittedVersionCount: meta.omittedVersionCount } : {}),
    ...(meta.moreThanFetched ? { moreThanFetched: true as const } : {}),
    ...(meta.releaseNotes && meta.releaseNotes.length > 0 ? { releaseNotes: meta.releaseNotes } : {}),
  });
  void updater.downloadUpdate(token).catch((error: unknown) => {
    if (token && activeDownloadToken === token) activeDownloadToken = null;
    if (token?.cancelled || isCancellationError(error)) {
      activeDownloadCancelled = false;
      const cur = state.kind === "downloading" && state.version === meta.version ? state : null;
      setState({
        kind: "available",
        version: meta.version,
        downloadUrl: releasesLatestPageUrl(),
        canAutoDownload: true,
        cancelled: true,
        ...(cur?.versionCount ? { versionCount: cur.versionCount } : meta.versionCount ? { versionCount: meta.versionCount } : {}),
        ...(cur?.omittedVersionCount ? { omittedVersionCount: cur.omittedVersionCount } : meta.omittedVersionCount ? { omittedVersionCount: meta.omittedVersionCount } : {}),
        ...(cur?.moreThanFetched || meta.moreThanFetched ? { moreThanFetched: true as const } : {}),
        ...(cur?.releaseNotes && cur.releaseNotes.length > 0
          ? { releaseNotes: cur.releaseNotes }
          : meta.releaseNotes && meta.releaseNotes.length > 0
            ? { releaseNotes: meta.releaseNotes }
            : {}),
      });
      return;
    }
    // 일반 오류는 autoUpdater "error" 이벤트 핸들러가 이미 처리한다.
    console.warn("[update] 내려받기 실패:", error instanceof Error ? error.message : String(error));
  });
}

async function attachUpdater(): Promise<void> {
  if (updater) return;
  if (attachPromise) return attachPromise;
  attachPromise = (async () => {
    const mod = await import("electron-updater");
    const { autoUpdater } = mod;
    updater = autoUpdater;
    CancellationTokenClass = mod.CancellationToken ?? null;
    autoUpdater.logger = { info: () => {}, debug: () => {}, warn: (m: unknown) => console.warn("[update]", m), error: (m: unknown) => console.warn("[update]", m) };
    // autoDownload 를 false 로 두고 update-available 에서 CancellationToken 으로 직접 제어한다.
    // 그래야 취소·재개·알림 전용 모드를 모두 지원하면서도 e2e·자동 다운로드 계약이 동일하게 유지된다.
    autoUpdater.autoDownload = false;
    autoUpdater.autoInstallOnAppQuit = mode === "auto" && prefs.enabled && prefs.installOnQuit;
    autoUpdater.autoRunAppAfterInstall = true;
    autoUpdater.allowPrerelease = false;
    autoUpdater.allowDowngrade = false;
    autoUpdater.on("update-available", (info) => {
      // 새 버전 감지로 실제 다운로드(또는 수동 안내) 단계에 진입하므로 이전 ready 복원 스냅샷을 비운다.
      preparedFallbackOnCheckError = null;
      const releaseNotes = summarizeReleaseNotes(info.releaseNotes, RELEASE_NOTES_MAX_ITEMS);
      if (mode === "manual") {
        manualDownloadOwned = false;
        setState({
          kind: "available",
          version: info.version,
          downloadUrl: portableDownloadUrl(info.version),
          ...(releaseNotes.length > 0 ? { releaseNotes } : {}),
        });
      } else {
        const shouldAutoDownload = Boolean(e2eLog()) || prefs.autoDownload || manualCheckInFlight;
        if (shouldAutoDownload) {
          manualDownloadOwned = manualCheckInFlight;
          beginUpdaterDownload({
            version: info.version,
            ...(releaseNotes.length > 0 ? { releaseNotes } : {}),
          });
        } else {
          manualDownloadOwned = false;
          setState({
            kind: "available",
            version: info.version,
            downloadUrl: releasesLatestPageUrl(),
            canAutoDownload: true,
            ...(releaseNotes.length > 0 ? { releaseNotes } : {}),
          });
        }
      }
      hydrateReleaseNotes(info.version, releaseNotes);
    });
    autoUpdater.on("download-progress", (progress) => {
      if (state.kind !== "downloading") return;
      const percent = Math.max(0, Math.min(100, Math.round(progress.percent ?? 0)));
      const transferredBytes = typeof progress.transferred === "number" && Number.isFinite(progress.transferred) ? Math.max(0, Math.round(progress.transferred)) : undefined;
      const totalBytes = typeof progress.total === "number" && Number.isFinite(progress.total) && progress.total > 0 ? Math.round(progress.total) : undefined;
      const bytesPerSecond = typeof progress.bytesPerSecond === "number" && Number.isFinite(progress.bytesPerSecond) && progress.bytesPerSecond > 0
        ? Math.round(progress.bytesPerSecond)
        : undefined;
      const now = Date.now();
      if (state.percent === percent && now - lastProgressBroadcastAt < 350) return;
      lastProgressBroadcastAt = now;
      setState({
        ...state,
        percent,
        ...(transferredBytes !== undefined ? { transferredBytes } : {}),
        ...(totalBytes !== undefined ? { totalBytes } : {}),
        ...(bytesPerSecond !== undefined ? { bytesPerSecond } : {}),
      });
    });
    autoUpdater.on("update-not-available", () => {
      manualDownloadOwned = false;
      const fallbackKnown = preparedFallbackOnCheckError;
      preparedFallbackOnCheckError = null;
      if (fallbackKnown?.kind === "ready") {
        setState(fallbackKnown);
      } else if (manualCheckInFlight || state.kind === "checking") {
        setState({ kind: "up-to-date", checkedAt: Date.now() });
      }
    });
    autoUpdater.on("update-downloaded", (info) => {
      activeDownloadToken = null;
      activeDownloadCancelled = false;
      manualDownloadOwned = false;
      const fromDownloaded = summarizeReleaseNotes(info.releaseNotes, RELEASE_NOTES_MAX_ITEMS);
      const prevDownloading = state.kind === "downloading" && state.version === info.version ? state : null;
      const fromDownloading = prevDownloading?.releaseNotes ?? [];
      // 내려받는 동안 밀린 판까지 모은 노트(제목 줄 있음)가 있으면 그것이 우선이다 — 피드 노트는 최신 한 판뿐이다.
      const releaseNotes = fromDownloading.some(isReleaseNoteHeading) ? fromDownloading : fromDownloaded.length > 0 ? fromDownloaded : fromDownloading;
      const versionMeta = {
        ...(prevDownloading?.versionCount ? { versionCount: prevDownloading.versionCount } : {}),
        ...(prevDownloading?.omittedVersionCount ? { omittedVersionCount: prevDownloading.omittedVersionCount } : {}),
        ...(prevDownloading?.moreThanFetched ? { moreThanFetched: true as const } : {}),
      };
      prefs.pending = {
        version: info.version,
        fromVersion: app.getVersion(),
        ...versionMeta,
        lines: releaseNotes.slice(0, WHATS_NEW_MAX_ITEMS),
      };
      writePrefs();
      setState({
        kind: "ready",
        version: info.version,
        ...versionMeta,
        ...(releaseNotes.length > 0 ? { releaseNotes } : {}),
      });
      hydrateReleaseNotes(info.version, releaseNotes);
      void refreshCacheSizeAsync();
      e2eNote("downloaded", { to: info.version });
      // e2e: install = 칩을 누른 것과 같다, quit = 칩을 안 누르고 앱을 끈 것과 같다(끌 때 설치).
      if (e2eLog()) {
        if (process.env.OPRN_UPDATE_E2E_ACTION === "quit") app.quit();
        else installAppUpdate();
      }
    });
    autoUpdater.on("error", (error) => {
      if (isCancellationError(error)) return;
      activeDownloadToken = null;
      console.warn("[update] 오류:", error instanceof Error ? error.message : String(error));
      const wasInstalling = installing;
      if (wasInstalling) installing = false;
      const fallbackReady = state.kind === "checking" ? preparedFallbackOnCheckError : null;
      preparedFallbackOnCheckError = null;
      const reportToUser = wasInstalling || manualCheckInFlight || manualDownloadOwned || state.kind === "checking";
      manualDownloadOwned = false;
      if (fallbackReady) {
        setState(fallbackReady);
      } else if (reportToUser) {
        setState({ kind: "error", message: friendlyUpdateError(error) });
      } else if (state.kind === "downloading") {
        setState({ kind: "idle" });
      }
    });
  })().catch((error) => {
    attachPromise = null;
    throw error;
  });
  return attachPromise;
}

/** 사용자가 직접 「업데이트 확인」을 눌렀을 때 실행한다. 자동 업데이트 토글과 무관하게 동작한다. */
export async function checkForAppUpdateNow(): Promise<AppUpdateStatus> {
  if (prefs.snoozedUntil) {
    prefs.snoozedUntil = null;
    writePrefs();
  }
  if (readyRefreshInFlight) {
    return readyRefreshInFlight;
  }
  if (state.kind === "downloading") {
    manualDownloadOwned = true;
    return status();
  }
  if (installing || state.kind === "checking") {
    return status();
  }
  if (mode === "off") {
    await checkViaGithubRelease();
    return status();
  }
  if (state.kind === "ready") {
    if (e2eLog() || !updater) return status();
    const prepared = state;
    const task = (async (): Promise<AppUpdateStatus> => {
      const latest = await fetchLatestPublishedVersion(APP_UPDATE_CHECK_TIMEOUT_MS);
      if (installing || state.kind !== "ready" || state.version !== prepared.version) {
        return status();
      }
      if (!shouldRefreshPreparedUpdate(prepared.version, latest)) {
        return status();
      }
      if (!updater) return status();
      clearStaleCachedBlockMap(updater);
      return runManualUpdaterCheck(prepared);
    })().finally(() => {
      if (readyRefreshInFlight === task) readyRefreshInFlight = null;
    });
    readyRefreshInFlight = task;
    return task;
  }
  const previousAvailable = state.kind === "available" ? state : null;
  return runManualUpdaterCheck(previousAvailable);
}

/** 알림 전용 모드 또는 취소된 상태에서 사용자가 직접 인앱 내려받기를 시작한다. */
export async function startAppUpdateDownload(): Promise<AppUpdateStatus> {
  if (mode !== "auto" || installing) return status();
  if (state.kind === "downloading" || state.kind === "ready") return status();
  if (prefs.snoozedUntil) {
    prefs.snoozedUntil = null;
    writePrefs();
  }
  if (state.kind === "available" && state.canAutoDownload && updater) {
    manualDownloadOwned = true;
    beginUpdaterDownload({
      version: state.version,
      releaseNotes: state.releaseNotes,
      versionCount: state.versionCount,
      omittedVersionCount: state.omittedVersionCount,
      moreThanFetched: state.moreThanFetched,
    });
    return status();
  }
  return checkForAppUpdateNow();
}

/** 진행 중인 다운로드를 즉시 취소하고 다시 받을 수 있는 대기 상태(`available`)로 되돌린다. */
export function cancelAppUpdateDownload(): AppUpdateStatus {
  if (state.kind !== "downloading") return status();
  const prev = state;
  activeDownloadCancelled = true;
  manualDownloadOwned = false;
  const token = activeDownloadToken;
  activeDownloadToken = null;
  if (token) {
    try {
      token.cancel();
    } catch {
      // 이미 취소됨
    }
  }
  setState({
    kind: "available",
    version: prev.version,
    downloadUrl: releasesLatestPageUrl(),
    canAutoDownload: true,
    cancelled: true,
    ...(prev.versionCount ? { versionCount: prev.versionCount } : {}),
    ...(prev.omittedVersionCount ? { omittedVersionCount: prev.omittedVersionCount } : {}),
    ...(prev.moreThanFetched ? { moreThanFetched: true as const } : {}),
    ...(prev.releaseNotes && prev.releaseNotes.length > 0 ? { releaseNotes: prev.releaseNotes } : {}),
  });
  return status();
}

/** 업데이터 캐시(임시 설치기·blockmap)를 비운다. 다운로드·설치 중에는 건너뛴다. */
export async function clearUpdaterCache(): Promise<AppUpdateStatus> {
  if (installing || state.kind === "downloading") return status();
  const dir = resolveUpdaterCacheDir();
  if (dir && existsSync(dir)) {
    try {
      for (const entry of readdirSync(dir)) {
        // 진단 로그(install.log)는 유지하고 대용량 설치기·pending·blockmap 만 지운다.
        if (entry === "install.log" || entry === "install.log.prev") continue;
        rmSync(join(dir, entry), { recursive: true, force: true });
      }
    } catch (error) {
      console.warn("[update] 캐시 정리 실패:", error);
    }
  }
  await refreshCacheSizeAsync();
  if (state.kind === "ready") {
    delete prefs.pending;
    writePrefs();
    setState({ kind: "idle" });
  } else {
    setState(state);
  }
  return status();
}

function applyPrefsPatch(patch: AppUpdatePrefsPatch): AppUpdateStatus {
  if (typeof patch.enabled === "boolean") prefs.enabled = patch.enabled;
  if (typeof patch.autoDownload === "boolean") prefs.autoDownload = patch.autoDownload;
  if (typeof patch.installOnQuit === "boolean") prefs.installOnQuit = patch.installOnQuit;
  if (patch.snoozedUntil === null) {
    prefs.snoozedUntil = null;
  } else if (typeof patch.snoozedUntil === "number" && Number.isFinite(patch.snoozedUntil) && patch.snoozedUntil > Date.now()) {
    prefs.snoozedUntil = Math.round(patch.snoozedUntil);
  }
  writePrefs();
  if (updater) {
    updater.autoInstallOnAppQuit = mode === "auto" && prefs.enabled && prefs.installOnQuit;
  }
  schedule();
  setState(state);
  return status();
}

async function runManualUpdaterCheck(
  previousKnown: Extract<AppUpdateState, { readonly kind: "ready" | "available" }> | null,
): Promise<AppUpdateStatus> {
  try {
    await attachUpdater();
  } catch (error) {
    console.warn("[update] 업데이트 모듈을 읽지 못했습니다:", error);
    if (previousKnown) {
      setState(previousKnown);
    } else {
      setState({ kind: "error", message: friendlyUpdateError(error) });
    }
    return status();
  }
  if (!updater) {
    if (previousKnown) {
      setState(previousKnown);
    } else {
      setState({ kind: "error", message: "업데이트 모듈을 초기화하지 못했어요." });
    }
    return status();
  }
  manualCheckInFlight = true;
  preparedFallbackOnCheckError = previousKnown;
  setState({ kind: "checking" });
  let checkTimeout: ReturnType<typeof setTimeout> | null = null;
  try {
    await Promise.race([
      updater.checkForUpdates(),
      new Promise<never>((_resolve, reject) => {
        checkTimeout = setTimeout(() => {
          reject(new Error("ETIMEDOUT: update check timed out"));
        }, APP_UPDATE_CHECK_TIMEOUT_MS);
      }),
    ]);
  } catch (error) {
    console.warn("[update] 수동 확인 실패:", error instanceof Error ? error.message : String(error));
    if (state.kind === "checking" && previousKnown) {
      // 다운로드가 시작되기 전 확인 단계에서 실패했으면 이미 받아 둔 설치 파일이나 알려진 내려받기 링크를 보존한다.
      setState(previousKnown);
    } else if (state.kind === "checking" || state.kind === "downloading") {
      setState({ kind: "error", message: friendlyUpdateError(error) });
    }
  } finally {
    if (checkTimeout) clearTimeout(checkTimeout);
    manualCheckInFlight = false;
    preparedFallbackOnCheckError = null;
    if (state.kind === "checking") {
      setState(previousKnown ?? { kind: "up-to-date", checkedAt: Date.now() });
    }
  }
  return status();
}

/**
 * 받아 둔 판을 설치하고 다시 띄운다. 저장·조수 대기는 렌더러가 끝낸 뒤 부른다(칩 → update.install).
 * 창 닫기 저장 확인(main.ts closeWindows)은 건너뛴다 — isInstallingAppUpdate() 를 본다.
 */
export function installAppUpdate(): boolean {
  if (!updater || state.kind !== "ready" || installing) return false;
  const activeUpdater = updater;
  installing = true;
  // 업데이트 재시작 후 작업 중이던 프로젝트(들)를 자동으로 다시 열 수 있게 기록한다.
  if (!e2eLog()) {
    const openDirs = (openProjectDirsProvider?.() ?? []).filter((dir) => typeof dir === "string" && dir.trim().length > 0);
    if (openDirs.length > 0) {
      prefs.reopenAfterUpdate = {
        dirs: [...new Set(openDirs)],
        savedAt: Date.now(),
        targetVersion: state.version,
      };
      writePrefs();
    }
  }
  // 새 판은 이 실행의 process.env 를 물려받는다 — 이 실행이 쓴 워커·렌더러 경로를 떼야 새 판이 자기 경로를 찾는다.
  restoreLaunchEnv(process.env, launchEnv);
  e2eNote("install");
  const { isSilent, isForceRunAfter } = appUpdateQuitAndInstallOptions({
    platform: process.platform,
    e2e: Boolean(e2eLog()),
  });
  // 다음 틱에 quitAndInstall 을 호출해 IPC 응답이 즉시 돌아가게 한다(Linux 동기 mv 중 렌더러 블로킹 방지).
  // 워커·호스트·창 정리는 quitAndInstall 이 성공해 app.quit() → before-quit 에 진입한 뒤에만 수행한다
  // (설치 실패 시 서비스가 닫힌 채 앱이 계속 떠 있지 않도록 보장).
  // AppImage 는 새 파일을 바로 띄우므로 그 실행이 아직 이 실행의 한 번만 실행 잠금과 겹친다 —
  // 새 실행은 APPIMAGE_SILENT_INSTALL 표시를 보고 잠금이 풀릴 때까지 기다린다(boot.ts).
  setImmediate(() => {
    try {
      activeUpdater.quitAndInstall(isSilent, isForceRunAfter);
    } catch (error) {
      installing = false;
      console.warn("[update] 설치 시작 실패:", error);
      setState({ kind: "error", message: friendlyUpdateError(error) });
    }
  });
  return true;
}

export function isInstallingAppUpdate(): boolean {
  return installing;
}

export function registerAppUpdate(options: RegisterAppUpdateOptions = {}): void {
  openProjectDirsProvider = options.getOpenProjectDirs ?? null;
  mode = appUpdateModeFor({ platform: process.platform, isPackaged: app.isPackaged, env: process.env });
  prefs = readPrefs();
  adoptWhatsNew();
  scheduleCleanupStagedOldInstallDirs();
  // registerAppUpdate 는 startApp 이 워커·렌더러 경로를 정한 뒤에 불린다. e2e 는 새 판이 옛 판 경로를 물려받지 않았는지 본다.
  e2eNote("start", {
    mode,
    resourcesPath: process.resourcesPath,
    inherited: launchEnv,
    resolved: { rendererDir: process.env.OPRN_RENDERER_DIR ?? null, workerBin: process.env.OPRN_OH_MY_PI_WORKER_BIN ?? null },
  });

  ipcMain.handle(OPRN_CHANNELS.updateStatus, async () => {
    await refreshCacheSizeAsync();
    return status();
  });
  ipcMain.handle(OPRN_CHANNELS.updateCheck, () => checkForAppUpdateNow());
  ipcMain.handle(OPRN_CHANNELS.updateDownload, () => startAppUpdateDownload());
  ipcMain.handle(OPRN_CHANNELS.updateCancel, () => cancelAppUpdateDownload());
  ipcMain.handle(OPRN_CHANNELS.updateInstall, () => installAppUpdate());
  ipcMain.handle(OPRN_CHANNELS.updateOpenDownload, () => {
    if (state.kind === "available" && isSafeReleaseDownloadUrl(state.downloadUrl)) {
      void shell.openExternal(state.downloadUrl);
    }
  });
  ipcMain.handle(OPRN_CHANNELS.updateTakeWhatsNew, () => {
    const taken = whatsNew;
    whatsNew = null;
    return taken;
  });
  ipcMain.handle(OPRN_CHANNELS.updateSetEnabled, (_event, enabled: unknown) => {
    return applyPrefsPatch({ enabled: enabled === true });
  });
  ipcMain.handle(OPRN_CHANNELS.updateSetPrefs, (_event, rawPatch: unknown) => {
    const patch = (rawPatch && typeof rawPatch === "object" ? rawPatch : {}) as AppUpdatePrefsPatch;
    return applyPrefsPatch(patch);
  });
  ipcMain.handle(OPRN_CHANNELS.updateClearCache, () => clearUpdaterCache());

  if (mode === "off") return;
  void attachUpdater().then(() => {
    void refreshCacheSizeAsync();
    schedule();
  }, (error) => {
    console.warn("[update] 업데이트 모듈을 읽지 못했습니다:", error);
  });
}
