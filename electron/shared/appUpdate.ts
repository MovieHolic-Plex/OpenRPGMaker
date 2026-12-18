// 앱 자동 업데이트의 공용 모양과 순수 판단. 메인(electron/main/appUpdate.ts)·프리로드·렌더러 칩(src/app/appUpdateChip.ts)이 같이 본다.
//
// 흐름(오너 승인 2026-11-24 → 2026-11-28 30분 릴리스 주기에 맞춰 15분 간격으로 단축):
//   시작 뒤(15초)와 15분마다 조용히 확인 → 새 버전이 감지·다운로드·준비되면 화면 오른쪽 상단에 녹색 아이콘 표시.
//   누르면 저장 후 재시작(조수가 일하는 중이면 끝날 때까지 기다림). 안 누르면 앱을 끌 때 설치한다.
//   portable exe 는 스스로 바꿀 수 없어 내려받기 링크로 이동한다.

/** auto = 내려받고 설치까지(NSIS 설치판·AppImage), manual = 알리기만(portable), off = 확인하지 않음(개발 실행·맥·설치 형태 모름). */
export type AppUpdateMode = "auto" | "manual" | "off";

export type AppUpdateState =
  | { readonly kind: "idle" }
  | { readonly kind: "checking" }
  | { readonly kind: "up-to-date"; readonly checkedAt: number }
  | {
      readonly kind: "downloading";
      readonly version: string;
      readonly percent?: number;
      readonly transferredBytes?: number;
      readonly totalBytes?: number;
      readonly bytesPerSecond?: number;
      readonly releaseNotes?: readonly string[];
      readonly versionCount?: number;
      readonly omittedVersionCount?: number;
      readonly moreThanFetched?: boolean;
    }
  | {
      readonly kind: "ready";
      readonly version: string;
      readonly releaseNotes?: readonly string[];
      readonly versionCount?: number;
      readonly omittedVersionCount?: number;
      readonly moreThanFetched?: boolean;
    }
  | {
      readonly kind: "available";
      readonly version: string;
      readonly downloadUrl: string;
      /** true 면 외부 브라우저 대신 앱 안에서 바로 내려받기(autoDownload 꺼짐 또는 사용자 취소 뒤 재개). */
      readonly canAutoDownload?: boolean;
      readonly cancelled?: boolean;
      readonly releaseNotes?: readonly string[];
      readonly versionCount?: number;
      readonly omittedVersionCount?: number;
      readonly moreThanFetched?: boolean;
    }
  | { readonly kind: "error"; readonly message: string };

export interface AppUpdateButtonView {
  readonly label: string;
  readonly detail: string;
  readonly action: "check" | "install" | "download" | "start-download" | "none";
  readonly disabled: boolean;
}

export interface AppUpdateIndicatorView {
  readonly kind: "downloading" | "ready" | "available";
  readonly version: string;
  readonly percent: number | null;
  readonly transferredBytes: number | null;
  readonly totalBytes: number | null;
  readonly bytesPerSecond: number | null;
  readonly progressMeta: string | null;
  readonly isDelta: boolean;
  readonly canAutoDownload: boolean;
  readonly cancelled: boolean;
  readonly label: string;
  readonly tooltip: string;
  readonly notes: readonly string[];
  readonly versionCount: number | null;
  readonly omittedVersionCount: number;
  readonly moreThanFetched: boolean;
  readonly releaseUrl: string;
  readonly action: "install" | "download" | "start-download" | "info";
}

export interface AppUpdatePrefsPatch {
  readonly enabled?: boolean;
  readonly autoDownload?: boolean;
  readonly installOnQuit?: boolean;
  /** epoch ms. null 이면 스누즈 해제. */
  readonly snoozedUntil?: number | null;
}

export interface AppUpdateStatus {
  readonly mode: AppUpdateMode;
  readonly enabled: boolean;
  readonly autoDownload?: boolean;
  readonly installOnQuit?: boolean;
  readonly snoozedUntil?: number | null;
  readonly cacheSizeBytes?: number | null;
  readonly currentVersion: string;
  readonly state: AppUpdateState;
}

export interface AppUpdateReopenProjects {
  readonly dirs: readonly string[];
  readonly savedAt: number;
  readonly targetVersion?: string;
}

export interface AppUpdateWhatsNew {
  readonly version: string;
  readonly fromVersion?: string;
  readonly versionCount?: number;
  readonly omittedVersionCount?: number;
  readonly moreThanFetched?: boolean;
  readonly lines: readonly string[];
}

export const APP_UPDATE_REPO = { owner: "MovieHolic-Plex", repo: "OpenRPGMaker" } as const;
export const APP_UPDATE_FIRST_CHECK_MS = 15_000;
export const APP_UPDATE_INTERVAL_MS = 15 * 60 * 1000;
export const APP_UPDATE_CHECK_TIMEOUT_MS = 15_000;

export interface AppUpdateQuitAndInstallOptions {
  readonly isSilent: boolean;
  readonly isForceRunAfter: boolean;
}

/**
 * quitAndInstall 인자.
 * - Windows NSIS(oneClick: true): isSilent=true(/S) 로 띄우면 680MB 압축 해제 동안 15~40초간 아무 창도 안 떠
 *   먹통처럼 보인다. isSilent=false 로 두면 마법사 없이 원클릭 진행 막대만 즉시 뜨고, autoRunAppAfterInstall=true 로
 *   끝나자마자 새 앱이 자동 실행된다.
 * - Linux AppImage · CI e2e: 무음 교체 후 즉시 재실행(isSilent=true, isForceRunAfter=true).
 */
export function appUpdateQuitAndInstallOptions(input: {
  readonly platform: NodeJS.Platform | string;
  readonly e2e?: boolean;
}): AppUpdateQuitAndInstallOptions {
  if (input.e2e) return { isSilent: true, isForceRunAfter: true };
  if (input.platform === "win32") return { isSilent: false, isForceRunAfter: true };
  return { isSilent: true, isForceRunAfter: true };
}

/**
 * 이 실행이 스스로 업데이트할 수 있는가. 판정은 설치 형태로만 한다.
 * - 윈도: electron-builder portable 은 실행할 때 PORTABLE_EXECUTABLE_FILE 을 넣는다 → manual. 그 밖의 패키지 실행은 NSIS 설치판이다.
 * - 리눅스: AppImage 런타임이 APPIMAGE 를 넣는다. 없으면(압축 푼 폴더·deb 등) 바꿀 파일이 없다.
 * - 맥: 서명 없는 앱은 자동 업데이트가 안 된다(Squirrel.Mac 이 서명을 요구). 지금 맥 배포도 없다.
 */
export function appUpdateModeFor(input: {
  readonly platform: NodeJS.Platform | string;
  readonly isPackaged: boolean;
  readonly env: Readonly<Record<string, string | undefined>>;
}): AppUpdateMode {
  if (!input.isPackaged) return "off";
  if (input.platform === "win32") return input.env.PORTABLE_EXECUTABLE_FILE ? "manual" : "auto";
  if (input.platform === "linux") return input.env.APPIMAGE ? "auto" : "off";
  return "off";
}

/**
 * 실행 중에 메인이 process.env 에 써 넣는 경로(electron/main/main.ts startApp). 새 판을 띄울 때 물려주면 안 된다.
 * electron-updater 는 새 판(AppImage)·설치기(NSIS)를 이 실행의 process.env 로 띄운다. AppImage 는 판마다 마운트 경로가 달라
 * 새 판이 옛 마운트의 조수 워커·렌더러 폴더를 썼고, 옛 마운트가 풀리지 않았다(2026-11-26 v0.419→0.420 실측).
 */
export const APP_UPDATE_RUNTIME_PATH_ENV = ["OPRN_OH_MY_PI_WORKER_BIN", "OPRN_OH_MY_PI_WORKER_SCRIPT", "OPRN_RENDERER_DIR", "OPRN_REPO_ROOT"] as const;

export type AppUpdateLaunchEnv = Readonly<Record<(typeof APP_UPDATE_RUNTIME_PATH_ENV)[number], string | undefined>>;

export function snapshotLaunchEnv(env: Readonly<Record<string, string | undefined>>): AppUpdateLaunchEnv {
  return Object.fromEntries(APP_UPDATE_RUNTIME_PATH_ENV.map((key) => [key, env[key]])) as AppUpdateLaunchEnv;
}

/** 실행이 써 넣은 경로를 켜질 때 값으로 돌린다(켜질 때 없었으면 지운다). 사용자가 직접 준 값은 그대로 남는다. */
export function restoreLaunchEnv(env: Record<string, string | undefined>, launch: AppUpdateLaunchEnv): void {
  for (const key of APP_UPDATE_RUNTIME_PATH_ENV) {
    if (launch[key] === undefined) delete env[key];
    else env[key] = launch[key];
  }
}

/** portable 사용자가 누를 링크 — 그 판의 portable exe 를 바로 받는다(고정 이름은 릴리스 워크플로가 붙인다). */
export function portableDownloadUrl(version: string): string {
  const plain = String(version).replace(/^v/, "");
  return `https://github.com/${APP_UPDATE_REPO.owner}/${APP_UPDATE_REPO.repo}/releases/download/v${plain}/OPRN.Studio-windows.exe`;
}

export function releasesLatestPageUrl(): string {
  return `https://github.com/${APP_UPDATE_REPO.owner}/${APP_UPDATE_REPO.repo}/releases/latest`;
}

export function releasesListPageUrl(): string {
  return `https://github.com/${APP_UPDATE_REPO.owner}/${APP_UPDATE_REPO.repo}/releases`;
}

export function releasePageUrl(version: string): string {
  const plain = String(version).replace(/^v/i, "").trim();
  return plain
    ? `https://github.com/${APP_UPDATE_REPO.owner}/${APP_UPDATE_REPO.repo}/releases/tag/v${encodeURIComponent(plain)}`
    : releasesLatestPageUrl();
}

/**
 * 이미 내려받아 설치 대기(`ready`) 중인 버전보다 더 새로운 정식 릴리스가 나왔는지 판정한다.
 * 30분 주기 릴리스 환경에서 앱을 켜 둔 채 시간이 흘러도 중간 버전에 갇히지 않고 최신 판으로 바로 갈아타기 위해 쓴다.
 */
export function shouldRefreshPreparedUpdate(preparedVersion: string, latestVersion: string | null | undefined): boolean {
  if (!latestVersion) return false;
  return compareSemver(latestVersion, preparedVersion) > 0;
}

/** 대화상자 버전 배지 문구(`v0.420 → v0.462 · 42개 버전 한 번에 업데이트`). */
export function appUpdateVersionJumpLabel(input: {
  readonly currentVersion?: string | null;
  readonly targetVersion: string;
  readonly versionCount?: number | null;
  readonly moreThanFetched?: boolean;
}): string {
  const to = shortVersion(input.targetVersion);
  const from = input.currentVersion ? shortVersion(input.currentVersion) : null;
  const base = from ? `v${from} → v${to}` : `v${to}`;
  const count = typeof input.versionCount === "number" && Number.isFinite(input.versionCount) && input.versionCount > 1
    ? Math.floor(input.versionCount)
    : null;
  if (count === null) return base;
  return input.moreThanFetched
    ? `${base} · ${count}+개 버전 통합`
    : `${base} · ${count}개 버전 통합`;
}

export function isSafeReleaseDownloadUrl(url: string): boolean {
  return url.startsWith(`https://github.com/${APP_UPDATE_REPO.owner}/${APP_UPDATE_REPO.repo}/releases/`);
}

function parseSemver(raw: string): { readonly core: readonly [number, number, number]; readonly pre: readonly string[] } | null {
  const plain = String(raw).trim().replace(/^v/i, "").split("+")[0] ?? "";
  const match = /^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?$/.exec(plain);
  if (!match) return null;
  return {
    core: [Number(match[1]), Number(match[2]), Number(match[3])],
    pre: match[4] ? match[4].split(".") : [],
  };
}

/** a > b 이면 양수, 같으면 0, a < b 이면 음수. semver 형식이 아니면 0. */
export function compareSemver(a: string, b: string): number {
  const pa = parseSemver(a);
  const pb = parseSemver(b);
  if (!pa || !pb) return 0;
  for (let i = 0; i < 3; i += 1) {
    if (pa.core[i] !== pb.core[i]) return pa.core[i] - pb.core[i];
  }
  if (pa.pre.length === 0 && pb.pre.length === 0) return 0;
  if (pa.pre.length === 0) return 1;
  if (pb.pre.length === 0) return -1;
  const max = Math.max(pa.pre.length, pb.pre.length);
  for (let i = 0; i < max; i += 1) {
    const sa = pa.pre[i];
    const sb = pb.pre[i];
    if (sa === undefined) return -1;
    if (sb === undefined) return 1;
    const na = /^\d+$/.test(sa) ? Number(sa) : null;
    const nb = /^\d+$/.test(sb) ? Number(sb) : null;
    if (na !== null && nb !== null) {
      if (na !== nb) return na - nb;
    } else if (na !== null) {
      return -1;
    } else if (nb !== null) {
      return 1;
    } else if (sa !== sb) {
      return sa < sb ? -1 : 1;
    }
  }
  return 0;
}

/** 업데이트 재시작 시 작업 중이던 프로젝트 자동 복원의 유효 기간(15분). 오래된 크래시 잔여물은 복원하지 않는다. */
export const APP_UPDATE_REOPEN_TTL_MS = 15 * 60 * 1000;
/** 기본 스누즈 시간(1시간). */
export const APP_UPDATE_SNOOZE_MS = 60 * 60 * 1000;
/** 전체 설치 패키지(~665MB) 대비 이 기준 미만이면 blockmap 차등 패치로 간주한다. */
export const APP_UPDATE_DELTA_THRESHOLD_BYTES = 250 * 1024 * 1024;

export function formatUpdateBytes(bytes: number | null | undefined): string | null {
  if (typeof bytes !== "number" || !Number.isFinite(bytes) || bytes < 0) return null;
  if (bytes < 1024) return `${Math.round(bytes)} B`;
  const kb = bytes / 1024;
  if (kb < 1024) return `${kb < 10 ? kb.toFixed(1) : Math.round(kb)} KB`;
  const mb = kb / 1024;
  if (mb < 1024) return `${mb < 100 ? mb.toFixed(1) : Math.round(mb)} MB`;
  const gb = mb / 1024;
  return `${gb.toFixed(2)} GB`;
}

export function formatUpdateSpeed(bytesPerSecond: number | null | undefined): string | null {
  if (typeof bytesPerSecond !== "number" || !Number.isFinite(bytesPerSecond) || bytesPerSecond <= 0) return null;
  const formatted = formatUpdateBytes(bytesPerSecond);
  return formatted ? `${formatted}/s` : null;
}

export function formatUpdateEta(
  transferredBytes: number | null | undefined,
  totalBytes: number | null | undefined,
  bytesPerSecond: number | null | undefined,
): string | null {
  if (
    typeof transferredBytes !== "number" || !Number.isFinite(transferredBytes) ||
    typeof totalBytes !== "number" || !Number.isFinite(totalBytes) || totalBytes <= 0 ||
    typeof bytesPerSecond !== "number" || !Number.isFinite(bytesPerSecond) || bytesPerSecond <= 0
  ) {
    return null;
  }
  const remaining = totalBytes - transferredBytes;
  if (remaining <= 0) return "곧 완료";
  const seconds = Math.ceil(remaining / bytesPerSecond);
  if (seconds <= 2) return "곧 완료";
  if (seconds < 60) return `약 ${seconds}초 남음`;
  const minutes = Math.ceil(seconds / 60);
  if (minutes < 60) return `약 ${minutes}분 남음`;
  const hours = Math.floor(minutes / 60);
  const remMin = minutes % 60;
  return remMin > 0 ? `약 ${hours}시간 ${remMin}분 남음` : `약 ${hours}시간 남음`;
}

export function isDeltaUpdateTransfer(totalBytes: number | null | undefined): boolean {
  return typeof totalBytes === "number" && Number.isFinite(totalBytes) && totalBytes > 0 && totalBytes < APP_UPDATE_DELTA_THRESHOLD_BYTES;
}

export function formatDownloadProgressMeta(input: {
  readonly transferredBytes?: number | null;
  readonly totalBytes?: number | null;
  readonly bytesPerSecond?: number | null;
}): string | null {
  const parts: string[] = [];
  const transferred = formatUpdateBytes(input.transferredBytes);
  const total = formatUpdateBytes(input.totalBytes);
  if (transferred && total) parts.push(`${transferred} / ${total}`);
  else if (transferred) parts.push(transferred);
  else if (total) parts.push(total);
  const speed = formatUpdateSpeed(input.bytesPerSecond);
  if (speed) parts.push(speed);
  const eta = formatUpdateEta(input.transferredBytes, input.totalBytes, input.bytesPerSecond);
  if (eta) parts.push(eta);
  return parts.length > 0 ? parts.join(" · ") : null;
}

export function isUpdateSnoozed(snoozedUntil: number | null | undefined, now = Date.now()): boolean {
  return typeof snoozedUntil === "number" && Number.isFinite(snoozedUntil) && snoozedUntil > now;
}

export interface ParsedReleaseNoteLine {
  readonly badge: string | null;
  readonly tone: "feat" | "fix" | "perf" | "ai" | "default";
  readonly text: string;
}

/** 릴리스 노트 한 줄에서 앞쪽 영역/종류 태그(`feat:`, `fix:`, `ai —`, `성능:`)를 가볍게 뽑아 배지로 만든다. */
export function parseReleaseNoteCategory(line: string): ParsedReleaseNoteLine {
  const trimmed = line.trim();
  const conventional = /^(feat|fix|perf|refactor|ui|ai|editor|runtime|store)(?:\([^)]*\))?(?:\s*[:—–-]\s*)(.+)$/i.exec(trimmed);
  if (conventional) {
    const kind = conventional[1].toLowerCase();
    const rest = conventional[2].trim();
    if (rest) {
      if (kind === "feat") return { badge: "기능", tone: "feat", text: rest };
      if (kind === "fix") return { badge: "수정", tone: "fix", text: rest };
      if (kind === "perf") return { badge: "성능", tone: "perf", text: rest };
      if (kind === "ai") return { badge: "AI", tone: "ai", text: rest };
      if (kind === "ui") return { badge: "UI", tone: "feat", text: rest };
      if (kind === "editor") return { badge: "편집기", tone: "default", text: rest };
      if (kind === "runtime") return { badge: "런타임", tone: "default", text: rest };
      if (kind === "store") return { badge: "스토어", tone: "default", text: rest };
      return { badge: "개선", tone: "default", text: rest };
    }
  }
  const korean = /^\[?(기능|추가|수정|버그|성능|개선|AI|조수|편집기|런타임|스토어)\]?(?:\s*[:—–-]\s*)(.+)$/.exec(trimmed);
  if (korean) {
    const raw = korean[1];
    const rest = korean[2].trim();
    if (rest) {
      if (raw === "기능" || raw === "추가") return { badge: raw, tone: "feat", text: rest };
      if (raw === "수정" || raw === "버그") return { badge: "수정", tone: "fix", text: rest };
      if (raw === "성능") return { badge: "성능", tone: "perf", text: rest };
      if (raw === "AI" || raw === "조수") return { badge: raw, tone: "ai", text: rest };
      return { badge: raw, tone: "default", text: rest };
    }
  }
  return { badge: null, tone: "default", text: trimmed };
}

/** 업데이트 재시작 시 복원할 프로젝트 목록이 유효하고 만료 전인지 확인한다. */
export function resolveValidReopenProjectDirs(
  entry: AppUpdateReopenProjects | null | undefined,
  now = Date.now(),
): string[] {
  if (!entry || !Array.isArray(entry.dirs) || typeof entry.savedAt !== "number" || !Number.isFinite(entry.savedAt)) {
    return [];
  }
  if (now - entry.savedAt > APP_UPDATE_REOPEN_TTL_MS || entry.savedAt - now > 60_000) {
    return [];
  }
  const seen = new Set<string>();
  const dirs: string[] = [];
  for (const raw of entry.dirs) {
    if (typeof raw !== "string") continue;
    const trimmed = raw.trim();
    if (!trimmed || seen.has(trimmed)) continue;
    seen.add(trimmed);
    dirs.push(trimmed);
  }
  return dirs;
}

export function appUpdateChipText(state: AppUpdateState): string | null {
  switch (state.kind) {
    case "ready": return `v${shortVersion(state.version)} 준비됨 · 다시 시작`;
    case "available": return `새 버전 있음 · 내려받기`;
    default: return null;
  }
}

export function appUpdateIndicatorView(state: AppUpdateState): AppUpdateIndicatorView | null {
  switch (state.kind) {
    case "ready": {
      const version = shortVersion(state.version);
      const versionCount = typeof state.versionCount === "number" && state.versionCount > 0 ? state.versionCount : null;
      const omittedVersionCount = typeof state.omittedVersionCount === "number" && state.omittedVersionCount > 0 ? state.omittedVersionCount : 0;
      const moreThanFetched = state.moreThanFetched === true;
      const multiSuffix = versionCount && versionCount > 1 ? ` (${moreThanFetched ? `${versionCount}+` : versionCount}개 버전 통합)` : "";
      return {
        kind: "ready",
        version,
        percent: null,
        transferredBytes: null,
        totalBytes: null,
        bytesPerSecond: null,
        progressMeta: null,
        isDelta: false,
        canAutoDownload: false,
        cancelled: false,
        label: `새 버전 v${version} 준비됨 · 변경 사항 보기`,
        tooltip: `새 버전 v${version}${multiSuffix} 이 준비됐어요. 한 번의 재시작으로 바로 최신 버전이 적용돼요.`,
        notes: state.releaseNotes ?? [],
        versionCount,
        omittedVersionCount,
        moreThanFetched,
        releaseUrl: versionCount && versionCount > 1 ? releasesListPageUrl() : releasePageUrl(state.version),
        action: "install",
      };
    }
    case "available": {
      const version = shortVersion(state.version);
      const versionCount = typeof state.versionCount === "number" && state.versionCount > 0 ? state.versionCount : null;
      const omittedVersionCount = typeof state.omittedVersionCount === "number" && state.omittedVersionCount > 0 ? state.omittedVersionCount : 0;
      const moreThanFetched = state.moreThanFetched === true;
      const canAutoDownload = state.canAutoDownload === true;
      const cancelled = state.cancelled === true;
      const multiSuffix = versionCount && versionCount > 1 ? ` (${moreThanFetched ? `${versionCount}+` : versionCount}개 버전 통합)` : "";
      return {
        kind: "available",
        version,
        percent: null,
        transferredBytes: null,
        totalBytes: null,
        bytesPerSecond: null,
        progressMeta: null,
        isDelta: false,
        canAutoDownload,
        cancelled,
        label: `새 버전 v${version} 있음 · 변경 사항 보기`,
        tooltip: cancelled
          ? `v${version} 내려받기가 취소됐어요. 눌러서 언제든 다시 받을 수 있어요.`
          : `새 버전 v${version}${multiSuffix} 이 있어요. 눌러서 변경 사항을 확인하고 내려받아요.`,
        notes: state.releaseNotes ?? [],
        versionCount,
        omittedVersionCount,
        moreThanFetched,
        releaseUrl: versionCount && versionCount > 1 ? releasesListPageUrl() : releasePageUrl(state.version),
        action: canAutoDownload ? "start-download" : "download",
      };
    }
    case "downloading": {
      const version = shortVersion(state.version);
      const versionCount = typeof state.versionCount === "number" && state.versionCount > 0 ? state.versionCount : null;
      const omittedVersionCount = typeof state.omittedVersionCount === "number" && state.omittedVersionCount > 0 ? state.omittedVersionCount : 0;
      const moreThanFetched = state.moreThanFetched === true;
      const pct = typeof state.percent === "number" && Number.isFinite(state.percent)
        ? Math.max(0, Math.min(100, Math.round(state.percent)))
        : null;
      const transferredBytes = typeof state.transferredBytes === "number" && Number.isFinite(state.transferredBytes) && state.transferredBytes >= 0
        ? state.transferredBytes
        : null;
      const totalBytes = typeof state.totalBytes === "number" && Number.isFinite(state.totalBytes) && state.totalBytes > 0
        ? state.totalBytes
        : null;
      const bytesPerSecond = typeof state.bytesPerSecond === "number" && Number.isFinite(state.bytesPerSecond) && state.bytesPerSecond > 0
        ? state.bytesPerSecond
        : null;
      const progressMeta = formatDownloadProgressMeta({ transferredBytes, totalBytes, bytesPerSecond });
      const isDelta = isDeltaUpdateTransfer(totalBytes);
      return {
        kind: "downloading",
        version,
        percent: pct,
        transferredBytes,
        totalBytes,
        bytesPerSecond,
        progressMeta,
        isDelta,
        canAutoDownload: false,
        cancelled: false,
        label: pct !== null ? `새 버전 v${version} 내려받는 중 (${pct}%)` : `새 버전 v${version} 내려받는 중…`,
        tooltip: pct !== null
          ? progressMeta
            ? `새 버전 v${version} 을 내려받고 있어요 (${pct}% · ${progressMeta}). 눌러서 변경 사항을 볼 수 있어요.`
            : `새 버전 v${version} 을 내려받고 있어요 (${pct}%). 눌러서 변경 사항을 볼 수 있어요.`
          : `새 버전 v${version} 을 내려받고 있어요. 눌러서 변경 사항을 볼 수 있어요.`,
        notes: state.releaseNotes ?? [],
        versionCount,
        omittedVersionCount,
        moreThanFetched,
        releaseUrl: versionCount && versionCount > 1 ? releasesListPageUrl() : releasePageUrl(state.version),
        action: "info",
      };
    }
    default:
      return null;
  }
}

export function appUpdateButtonView(status: AppUpdateStatus): AppUpdateButtonView {
  const { state } = status;
  switch (state.kind) {
    case "checking":
      return { label: "확인 중…", detail: "최신 버전을 확인하고 있어요.", action: "none", disabled: true };
    case "downloading": {
      const pct = typeof state.percent === "number" && Number.isFinite(state.percent)
        ? Math.max(0, Math.min(100, Math.round(state.percent)))
        : null;
      const meta = formatDownloadProgressMeta({
        transferredBytes: state.transferredBytes,
        totalBytes: state.totalBytes,
        bytesPerSecond: state.bytesPerSecond,
      });
      return {
        label: pct !== null ? `내려받는 중 ${pct}%` : "다운로드 준비 중…",
        detail: pct !== null
          ? meta
            ? `v${shortVersion(state.version)} 을 내려받고 있어요 (${pct}% · ${meta}).`
            : `v${shortVersion(state.version)} 을 내려받고 있어요 (${pct}%).`
          : `v${shortVersion(state.version)} 내려받기를 준비하고 있어요…`,
        action: "none",
        disabled: true,
      };
    }
    case "ready":
      return {
        label: `v${shortVersion(state.version)} 다시 시작`,
        detail: `v${shortVersion(state.version)} 이 준비됐어요. 다시 시작하면 바로 적용돼요.`,
        action: "install",
        disabled: false,
      };
    case "available":
      return {
        label: state.cancelled ? `v${shortVersion(state.version)} 다시 받기` : `v${shortVersion(state.version)} 내려받기`,
        detail: state.cancelled
          ? `v${shortVersion(state.version)} 내려받기가 취소됐어요. 원할 때 다시 받을 수 있어요.`
          : `새 버전 v${shortVersion(state.version)} 이 있어요.`,
        action: state.canAutoDownload ? "start-download" : "download",
        disabled: false,
      };
    case "up-to-date":
      return {
        label: "업데이트 확인",
        detail: `최신 버전이에요 (v${shortVersion(status.currentVersion)})`,
        action: "check",
        disabled: false,
      };
    case "error":
      return {
        label: "다시 확인",
        detail: state.message,
        action: "check",
        disabled: false,
      };
    case "idle":
    default:
      return {
        label: "업데이트 확인",
        detail: `현재 버전 v${shortVersion(status.currentVersion)}`,
        action: "check",
        disabled: false,
      };
  }
}

export function shortVersion(version: string): string {
  const plain = String(version).replace(/^v/, "");
  return plain.replace(/^(\d+\.\d+)\.0$/, "$1");
}

/**
 * 릴리스 본문(GitHub 피드의 HTML, 또는 마크다운)에서 재시작 뒤 보일 짧은 줄 몇 개를 뽑는다.
 * 「주요 변경」 절이 있으면 그 절의 항목을, 없으면 본문의 첫 항목들을 쓴다. 항목이 없으면 빈 배열.
 */
export function summarizeReleaseNotes(notes: unknown, max = 3, maxLineLength = 140): string[] {
  const text = releaseNotesText(notes);
  if (!text) return [];
  const lines = text.split("\n").map((line) => line.trim());
  const headingIndex = lines.findIndex((line) => /^(#{1,6}\s*)?주요 변경/.test(line));
  const start = headingIndex >= 0 ? headingIndex + 1 : 0;
  const items: string[] = [];
  for (let index = start; index < lines.length && items.length < max; index += 1) {
    const line = lines[index];
    if (headingIndex >= 0 && /^#{1,6}\s/.test(line)) break;
    const match = /^(?:[-*•]|\d+\.)\s+(.+)$/.exec(line);
    if (!match) continue;
    // 끝의 PR 번호·커밋 해시 괄호를 난다 — 릴리스 본문 항목은 «… (#5097) (92ea21e)» 꼴이다.
    const item = match[1].replace(/(?:\s*\((?:#\d+|[0-9a-f]{7,40})\))+\s*$/i, "").replace(/\*\*/g, "").trim();
    if (item) items.push(item.length > maxLineLength ? `${item.slice(0, maxLineLength - 1)}…` : item);
  }
  return items;
}

/** 변경 줄 목록에서 «이 아래는 이 버전의 변경» 을 알리는 제목 줄 접두. 여러 버전이 밀렸을 때만 쓴다. */
export const RELEASE_NOTE_HEADING_PREFIX = "## ";

export function isReleaseNoteHeading(line: string): boolean {
  return line.startsWith(RELEASE_NOTE_HEADING_PREFIX);
}

/** 제목 줄에서 화면에 보일 글자(`v0.425`)만 꺼낸다. */
export function releaseNoteHeadingText(line: string): string {
  return line.slice(RELEASE_NOTE_HEADING_PREFIX.length);
}

export type ReleaseFeedEntry = { readonly tag_name?: unknown; readonly body?: unknown; readonly draft?: unknown; readonly prerelease?: unknown };

export interface ReleaseNotesRangeSummary {
  readonly lines: string[];
  /** currentVersion 초과 · latestVersion 이하 구간의 정식 릴리스 총 개수(변경 줄이 비어 있는 판 포함). */
  readonly versionCount: number;
  /** 줄 수 한도로 목록에서 생략된 이전 릴리스 개수(노트가 있었는데 잘린 판 수). */
  readonly omittedVersionCount: number;
  /** 요청 상한(fetchedLimit)만큼 다 차고도 가장 오래된 항목이 currentVersion 보다 높아, 더 오래된 릴리스가 남아 있을 수 있음. */
  readonly moreThanFetched: boolean;
}

/**
 * 밀린 중간 버전들의 변경과 버전 수 통계를 함께 모은다(GitHub 릴리스 목록 → 현재 판 초과·최신 판 이하, 새 것부터).
 * 둘 이상이면 버전마다 제목 줄(`## v0.425`)을 앞세우고, 하나뿐이면 제목 없이 그 줄만 준다(옛 동작과 같다).
 */
export function summarizeReleaseNotesRangeDetailed(
  releases: readonly ReleaseFeedEntry[],
  currentVersion: string,
  latestVersion: string,
  options: { readonly perVersionMax?: number; readonly totalMax?: number; readonly fetchedLimit?: number } = {},
): ReleaseNotesRangeSummary {
  const perVersionMax = options.perVersionMax ?? 5;
  const totalMax = options.totalMax ?? 40;
  const seenVersions = new Set<string>();
  const picked: { version: string; items: string[] }[] = [];
  let oldestPublishedVersion: string | null = null;

  for (const release of releases) {
    if (release.draft === true || release.prerelease === true) continue;
    const version = typeof release.tag_name === "string" ? release.tag_name.replace(/^v/i, "").trim() : "";
    if (!version || !parseSemver(version)) continue;
    if (oldestPublishedVersion === null || compareSemver(version, oldestPublishedVersion) < 0) {
      oldestPublishedVersion = version;
    }
    if (compareSemver(version, currentVersion) <= 0 || compareSemver(version, latestVersion) > 0) continue;
    if (seenVersions.has(version)) continue;
    seenVersions.add(version);
    const items = summarizeReleaseNotes(release.body, perVersionMax);
    if (items.length > 0) picked.push({ version, items });
  }

  picked.sort((a, b) => compareSemver(b.version, a.version));
  const moreThanFetched = typeof options.fetchedLimit === "number"
    && options.fetchedLimit > 0
    && releases.length >= options.fetchedLimit
    && oldestPublishedVersion !== null
    && compareSemver(oldestPublishedVersion, currentVersion) > 0;

  if (picked.length === 0) {
    return { lines: [], versionCount: seenVersions.size, omittedVersionCount: 0, moreThanFetched };
  }
  if (picked.length === 1) {
    return { lines: picked[0].items, versionCount: seenVersions.size, omittedVersionCount: 0, moreThanFetched };
  }
  const lines: string[] = [];
  let includedVersions = 0;
  for (const entry of picked) {
    if (lines.length > 0 && lines.length + 1 + entry.items.length > totalMax) break;
    lines.push(`${RELEASE_NOTE_HEADING_PREFIX}v${shortVersion(entry.version)}`, ...entry.items);
    includedVersions += 1;
  }
  return {
    lines,
    versionCount: seenVersions.size,
    omittedVersionCount: Math.max(0, picked.length - includedVersions),
    moreThanFetched,
  };
}

/**
 * 밀린 중간 버전들의 변경을 한 목록으로 모은다(GitHub 릴리스 목록 → 현재 판 초과·최신 판 이하, 새 것부터).
 * 둘 이상이면 버전마다 제목 줄(`## v0.425`)을 앞세우고, 하나뿐이면 제목 없이 그 줄만 준다(옛 동작과 같다).
 * 한 판당 perVersionMax 줄, 전체 totalMax 줄까지 — 넘으면 오래된 판부터 잘린다(전체 링크는 화면에 따로 있다).
 * 변경 줄이 없는 판은 건너뛴다. 모은 게 없으면 빈 배열.
 */
export function summarizeReleaseNotesRange(
  releases: readonly ReleaseFeedEntry[],
  currentVersion: string,
  latestVersion: string,
  options: { readonly perVersionMax?: number; readonly totalMax?: number } = {},
): string[] {
  return summarizeReleaseNotesRangeDetailed(releases, currentVersion, latestVersion, options).lines;
}

function releaseNotesText(notes: unknown): string {
  if (typeof notes === "string") return htmlToLines(notes);
  // fullChangelog 일 때 electron-updater 는 [{ version, note }] 를 준다. 가장 새 것 하나만 본다.
  if (Array.isArray(notes) && notes.length > 0) {
    const first = notes[0] as { note?: unknown };
    return typeof first?.note === "string" ? htmlToLines(first.note) : "";
  }
  return "";
}

function htmlToLines(source: string): string {
  if (!/<[a-z][\s\S]*>/i.test(source)) return source;
  return source
    .replace(/<h([1-6])[^>]*>/gi, (_m, level: string) => `\n${"#".repeat(Number(level))} `)
    .replace(/<\/h[1-6]>/gi, "\n")
    .replace(/<li[^>]*>/gi, "\n- ")
    .replace(/<\/(li|p|ul|ol|div)>/gi, "\n")
    .replace(/<br\s*\/?>/gi, "\n")
    .replace(/<[^>]+>/g, "")
    .replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, "\"").replace(/&#39;/g, "'");
}
