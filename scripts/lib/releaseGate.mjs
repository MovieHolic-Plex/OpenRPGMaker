// scripts/lib/releaseGate.mjs
// 조건 기반 자동 릴리스의 **순수 판정**. git·gh 호출은 scripts/release-scheduled.mjs 와
// scripts/ci-full-diff.mjs 가 하고, 여기는 모은 값을 받아 판정만 한다.
//
// 규칙 (오너 2026-11-24 조건 기반 도입 → 2026-11-28 30분 주기 → 2026-11-29 병목 해소·고속 주기):
//   5분마다 확인해서 아래를 모두 만족하면 발행한다 (빌드 ~5.5분 + 쿨다운 10분 = 실질 ~15~18분 주기).
//   (1) 지난 태그 이후 사용자가 체감할 변경(feat/fix 커밋) 1개 이상
//   (2) 마지막 발행에서 10분 이상
//   (3) 열린 PR 에 `hold-release` 라벨 없음
//   (4) 하루(최근 24시간) 최대 72판 (< 72)
//   (5) 산출물 대기 중인 초안 없음, 열린 release/next PR 없음
//   ci-full 은 밤 1회 회귀 감시로 분리하고(requireCiFull: false), 릴리스 시점 검증은
//   origin/main 의 ci-fast 초록 재사용(버전·CHANGELOG 전용 diff 일 때) 또는 release/next ci-fast + 필요 시 app-update-e2e 가 맡는다.
//
// (2) 는 v0.418·v0.419 레인이 손으로 한 대조를 그대로 옮긴 것이다: 두 판의 샤드 리포트
// (`gates-report.json`)에서 실패 파일을 모아, 기준 판에서 돌았고 통과했는데 이번 판에서 실패한
// 파일을 «새 실패» 로 센다. 기준 판에서 아예 안 돈 파일의 실패는 «기준 판에 없음» 으로 따로 세고,
// 이것도 막는다(확인할 수 없는 빨강을 조용히 면제하지 않는다 — gatesRegression.mjs 와 같은 원칙).
import { parseCommitSubject } from "./releaseNotes.mjs";
import { UPDATE_FEED_SINCE, highestReleaseTag } from "./releaseAssets.mjs";

export const AUTO_RELEASE_RULES = Object.freeze({
  minUserCommits: 1,
  minHoursSincePublish: 10 / 60,
  maxReleasesPer24h: 72,
  requireCiFull: false,
  holdLabel: "hold-release",
  autoLabel: "auto-release",
  appUpdateE2eMaxAgeDays: 14,
});

/** release/next 자동 제안 PR 에서 허용되는 파일 목록 — 이 외 파일이 하나라도 있으면 origin/main ci-fast 재사용 불가. */
export const RELEASE_ONLY_FILES = Object.freeze(["package.json", "package-lock.json", "CHANGELOG.md"]);
const RELEASE_ONLY_FILE_SET = new Set(RELEASE_ONLY_FILES);

const TRANSIENT_GH_ERROR_PATTERN =
  /\b(?:HTTP\s*50[0234]|status\s+code:\s*50[0234]|50[0234]\s+(?:Internal Server Error|Bad Gateway|Service Unavailable|Gateway Timeout)|Bad Gateway|Service Unavailable|Gateway Timeout|ECONNRESET|ETIMEDOUT|TLS handshake timeout|unexpected EOF|connection reset by peer|i\/o timeout)\b/iu;

/**
 * gh CLI 의 stderr 가 GitHub 5xx/504 또는 일시적 네트워크 오류인지 순수 판정한다.
 * 2026-11-29 실측(run 46264084025·46265371630): GitHub GraphQL/REST 504 한 번으로
 * release/next PR 이 라벨 없이 남아 후속 자동 릴리스 전체가 막혔다.
 */
export function isTransientGhError(stderr) {
  return typeof stderr === "string" && TRANSIENT_GH_ERROR_PATTERN.test(stderr);
}

/** 자동 업데이트·Electron 패키징 경로. 이 중 하나라도 직전 릴리스 태그 이후 바뀌면 app-update-e2e 를 반드시 돌린다. */
export const APP_UPDATE_E2E_WATCH_PATTERNS = Object.freeze([
  /^electron\//u,
  /^scripts\/nsis-wine-shim\//u,
  /^scripts\/electron-builder\.config\.mjs$/u,
  /^scripts\/build-electron\.mjs$/u,
  /^scripts\/qa\/app-update-e2e\.mjs$/u,
  /^src\/app\/appUpdateChip\.ts$/u,
  /^\.github\/workflows\/app-update-e2e\.yml$/u,
]);

function compareSemverTag(left, right) {
  const parse = (raw) => {
    const match = /^v?(\d+)\.(\d+)\.(\d+)$/u.exec(String(raw ?? "").trim());
    return match ? [Number(match[1]), Number(match[2]), Number(match[3])] : null;
  };
  const a = parse(left);
  const b = parse(right);
  if (!a || !b) return null;
  for (let i = 0; i < 3; i += 1) {
    if (a[i] !== b[i]) return a[i] - b[i];
  }
  return 0;
}

/**
 * package.json 또는 package-lock.json 의 전후 텍스트가 오직 루트 프로젝트 `version`
 * (`version` 및 lockfile 의 `packages[""].version`)만 달라졌는지 판정한다.
 * 파싱할 수 없으면 보수적으로 false(의존성·설정 변경으로 간주)를 돌려준다.
 */
export function isManifestDiffOnlyRootVersion(beforeText, afterText) {
  if (typeof beforeText !== "string" || typeof afterText !== "string") return false;
  const normalize = (text) => {
    const parsed = JSON.parse(text);
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) return null;
    const copy = { ...parsed };
    delete copy.version;
    if (copy.packages && typeof copy.packages === "object" && copy.packages[""] && typeof copy.packages[""] === "object") {
      const rootPkg = { ...copy.packages[""] };
      delete rootPkg.version;
      copy.packages = { ...copy.packages, "": rootPkg };
    }
    return JSON.stringify(copy);
  };
  try {
    const a = normalize(beforeText);
    const b = normalize(afterText);
    return a !== null && b !== null && a === b;
  } catch {
    return false;
  }
}

/**
 * release/next 자동 릴리스에서 app-update-e2e 를 다시 돌려야 하는지 순수 판정한다.
 * 아래가 **모두** 성립할 때만 중복 실행을 건너뛴다(하나라도 불확실하면 실행):
 *   1. 직전 발행 태그(sinceTag)가 자동 업데이트 도입 판(UPDATE_FEED_SINCE) 이상이다.
 *   2. 최근 `appUpdateE2eMaxAgeDays`(14일) 안에 성공한 app-update-e2e 실행 기록이 있다(러너 OS·FUSE 회귀 안전망).
 *   3. `sinceTag..origin/main` 의 변경 파일 목록을 읽었고, 업데이트·Electron·패키징 경로가 0건이다.
 *   4. package.json / package-lock.json 이 바뀌었더라도 루트 version 외에는 바뀐 것이 없다.
 */
export function evaluateAppUpdateE2eNeed({
  sinceTag = null,
  changedFiles = null,
  packageManifestDiffOnlyVersion = true,
  lockfileDiffOnlyVersion = true,
  lastPassingRun = null,
  now = new Date(),
} = {}) {
  const cmp = compareSemverTag(sinceTag, UPDATE_FEED_SINCE);
  if (cmp === null || cmp < 0) {
    return { required: true, reason: `직전 태그(${sinceTag ?? "없음"})가 ${UPDATE_FEED_SINCE} 이전`, matchedFiles: [] };
  }
  if (!lastPassingRun?.completedAt && !lastPassingRun?.createdAt) {
    return { required: true, reason: "최근 성공한 app-update-e2e 기록 없음", matchedFiles: [] };
  }
  const passedAt = new Date(lastPassingRun.completedAt ?? lastPassingRun.createdAt).getTime();
  const nowMs = new Date(now).getTime();
  const maxAgeMs = AUTO_RELEASE_RULES.appUpdateE2eMaxAgeDays * 24 * 3_600_000;
  if (!Number.isFinite(passedAt) || !Number.isFinite(nowMs) || nowMs - passedAt > maxAgeMs) {
    return { required: true, reason: `최근 성공한 app-update-e2e 가 ${AUTO_RELEASE_RULES.appUpdateE2eMaxAgeDays}일보다 오래됨`, matchedFiles: [] };
  }
  if (!Array.isArray(changedFiles)) {
    return { required: true, reason: `${sinceTag} 이후 변경 파일 목록을 읽지 못함`, matchedFiles: [] };
  }
  const matched = [];
  for (const rawFile of changedFiles) {
    const file = String(rawFile ?? "").trim();
    if (!file) continue;
    if (APP_UPDATE_E2E_WATCH_PATTERNS.some((pattern) => pattern.test(file))) {
      matched.push(file);
    } else if (file === "package.json" && !packageManifestDiffOnlyVersion) {
      matched.push(file);
    } else if (file === "package-lock.json" && !lockfileDiffOnlyVersion) {
      matched.push(file);
    }
  }
  if (matched.length > 0) {
    return { required: true, reason: `업데이트 관련 변경 ${matched.length}건 (${matched.slice(0, 4).join(", ")})`, matchedFiles: matched };
  }
  return {
    required: false,
    reason: `${sinceTag} 이후 업데이트·Electron·의존성 변경 없음 (최근 통과 run ${lastPassingRun.id ?? "?"})`,
    matchedFiles: [],
  };
}

/**
 * release/next 자동 제안 PR 이 버전 범프·CHANGELOG 만 바꾸고, 분기 기준인 origin/main 커밋이 이미
 * ci-fast(fast·fast-static·fast-parity 전 샤드) 초록이라면 중복 ci-fast 디스패치를 생략할 수 있는지 순수 판정한다.
 * 하나라도 불확실하면 보수적으로 reuse=false (기존 ci-fast + merge-pr 경로 유지).
 *
 * @param {object} input
 * @param {string | null} input.baseSha
 * @param {string | null} input.currentMainSha
 * @param {string | null} input.prParentSha
 * @param {string[] | null} input.changedFiles
 * @param {boolean} input.packageManifestDiffOnlyVersion
 * @param {boolean} input.lockfileDiffOnlyVersion
 * @param {{ missing?: string[], pending?: unknown[], failed?: unknown[] } | null} input.baseChecksEvaluation
 * @param {boolean} [input.baseCiFastActive]  origin/main 에 진행 중(queued/in_progress)인 ci-fast 워크플로 런 존재 여부
 */
export function evaluateReleaseCiFastReuse({
  baseSha = null,
  currentMainSha = null,
  prParentSha = null,
  changedFiles = null,
  packageManifestDiffOnlyVersion = false,
  lockfileDiffOnlyVersion = false,
  baseChecksEvaluation = null,
  baseCiFastActive = false,
} = {}) {
  const isSha = (value) => typeof value === "string" && /^[0-9a-f]{40}$/iu.test(value.trim());
  if (!isSha(baseSha) || !isSha(currentMainSha) || !isSha(prParentSha)) {
    return { reuse: false, waitForBase: false, reason: "기준 커밋 SHA 확인 불가" };
  }
  const base = baseSha.trim().toLowerCase();
  const main = currentMainSha.trim().toLowerCase();
  const parent = prParentSha.trim().toLowerCase();
  if (base !== main) {
    return { reuse: false, waitForBase: false, reason: `origin/main 이동 (${base.slice(0, 9)} → ${main.slice(0, 9)})` };
  }
  if (parent !== base) {
    return { reuse: false, waitForBase: false, reason: `release/next 부모(${parent.slice(0, 9)})가 origin/main(${base.slice(0, 9)})과 다름` };
  }
  if (!Array.isArray(changedFiles) || changedFiles.length === 0) {
    return { reuse: false, waitForBase: false, reason: "release/next 변경 파일 목록 확인 불가" };
  }
  const normalized = changedFiles.map((file) => String(file ?? "").trim()).filter(Boolean);
  if (normalized.length === 0) {
    return { reuse: false, waitForBase: false, reason: "release/next 변경 파일 없음" };
  }
  const unexpected = normalized.filter((file) => !RELEASE_ONLY_FILE_SET.has(file));
  if (unexpected.length > 0) {
    return { reuse: false, waitForBase: false, reason: `버전 외 파일 변경 포함 (${unexpected.slice(0, 3).join(", ")})` };
  }
  if (normalized.includes("package.json") && !packageManifestDiffOnlyVersion) {
    return { reuse: false, waitForBase: false, reason: "package.json 에 루트 version 외 변경 있음" };
  }
  if (normalized.includes("package-lock.json") && !lockfileDiffOnlyVersion) {
    return { reuse: false, waitForBase: false, reason: "package-lock.json 에 루트 version 외 변경 있음" };
  }
  if (!baseChecksEvaluation || typeof baseChecksEvaluation !== "object") {
    return { reuse: false, waitForBase: false, reason: "origin/main ci-fast 체크 조회 실패" };
  }
  const missing = baseChecksEvaluation.missing ?? [];
  const pending = baseChecksEvaluation.pending ?? [];
  const failed = baseChecksEvaluation.failed ?? [];
  if (failed.length > 0) {
    return { reuse: false, waitForBase: false, reason: `origin/main(${base.slice(0, 9)}) ci-fast 실패/취소 있음` };
  }
  // 머지 직후 GitHub Actions 가 4개 체크 중 일부만 등록했거나 워크플로 런이 막 queued 된 동안에는
  // 중복 release/next ci-fast 를 띄우지 않고 origin/main ci-fast 완료를 기다려 재사용한다.
  if (pending.length > 0 || (missing.length > 0 && baseCiFastActive)) {
    const detail = pending.length > 0
      ? (missing.length > 0 ? `${pending.length}잡 진행·${missing.length}잡 등록 중` : `${pending.length}잡`)
      : `체크 등록 대기 (${missing.join(", ")})`;
    return { reuse: false, waitForBase: true, reason: `origin/main(${base.slice(0, 9)}) ci-fast 진행 중 (${detail})` };
  }
  if (missing.length > 0) {
    return { reuse: false, waitForBase: false, reason: `origin/main(${base.slice(0, 9)}) ci-fast 미실행 (${missing.join(", ")})` };
  }
  return {
    reuse: true,
    waitForBase: false,
    reason: `버전·CHANGELOG 만 변경 · origin/main(${base.slice(0, 9)}) ci-fast 초록 재사용`,
  };
}

/**
 * 자동 릴리스에서 release/next 봇 PR 을 거치지 않고 origin/main 에 버전·CHANGELOG 커밋을
 * fast-forward 로 직접 푸시해도 안전한지 순수 판정한다.
 *
 * 왜 (2026-12-01):
 *   GITHUB_TOKEN(github-actions[bot])으로 release/next PR 을 연 뒤 origin/main ci-fast 초록을 재사용해
 *   10~20초 만에 즉시 squash 머지하면, GitHub 가 pull_request 런 3건(ci-fast·ci-related-tests·app-update-e2e)을
 *   잡 0개 failure("workflow file issue")로 마감해 Actions 탭에 하루 30건+ 가짜 빨간불을 쌓았다.
 *   app-update-e2e 도 불필요하고 origin/main ci-fast 가 이미 초록이면 PR 없이 fast-forward 직접 푸시한다.
 *   동시 머지로 fast-forward 가 거절되거나 예외 조건이면 기존 release/next PR 경로로 폴백한다.
 */
export function evaluateDirectMainRelease({
  mainSha = null,
  baseChecksEvaluation = null,
  baseCiFastActive = false,
  e2eRequired = true,
  holdPrs = [],
  openReleasePr = null,
} = {}) {
  if (e2eRequired) {
    return { direct: false, waitForBase: false, reason: "app-update-e2e 검증 필요 — release/next PR 경로" };
  }
  if (Array.isArray(holdPrs) && holdPrs.length > 0) {
    return { direct: false, waitForBase: false, reason: "hold-release 라벨 활성" };
  }
  if (openReleasePr) {
    return { direct: false, waitForBase: false, reason: "열린 release/next PR 존재" };
  }
  const sha = typeof mainSha === "string" ? mainSha.trim().toLowerCase() : "";
  if (!/^[0-9a-f]{40}$/u.test(sha)) {
    return { direct: false, waitForBase: false, reason: "origin/main SHA 확인 불가" };
  }
  if (!baseChecksEvaluation || typeof baseChecksEvaluation !== "object") {
    return { direct: false, waitForBase: false, reason: "origin/main ci-fast 체크 조회 실패" };
  }
  const missing = baseChecksEvaluation.missing ?? [];
  const pending = baseChecksEvaluation.pending ?? [];
  const failed = baseChecksEvaluation.failed ?? [];
  if (failed.length > 0) {
    return { direct: false, waitForBase: false, reason: `origin/main(${sha.slice(0, 9)}) ci-fast 실패/취소 있음` };
  }
  if (pending.length > 0 || (missing.length > 0 && baseCiFastActive)) {
    const detail = pending.length > 0
      ? (missing.length > 0 ? `${pending.length}잡 진행·${missing.length}잡 등록 중` : `${pending.length}잡`)
      : `체크 등록 대기 (${missing.join(", ")})`;
    return { direct: false, waitForBase: true, reason: `origin/main(${sha.slice(0, 9)}) ci-fast 진행 중 (${detail})` };
  }
  if (missing.length > 0) {
    return { direct: false, waitForBase: false, reason: `origin/main(${sha.slice(0, 9)}) ci-fast 미실행 (${missing.join(", ")})` };
  }
  return {
    direct: true,
    waitForBase: false,
    reason: `app-update-e2e 생략 · origin/main(${sha.slice(0, 9)}) ci-fast 초록 확인 — main 직접 커밋`,
  };
}

const TRUSTED_RECOVERY_MARKER_AUTHORS = new Set(["github-actions[bot]"]);
const RUNNER_DISCONNECT_PATTERN =
  /self-hosted runner lost communication|lost communication with the server|runner has received a shutdown signal/iu;

/**
 * 실패한 desktop-release 잡이 코드·스크립트 오류가 아니라 셀프호스트 러너 통신 끊김(재부팅·OOM·단절)으로
 * 중단됐는지 순수 판정한다. 실제 실패한 스텝이 하나라도 있으면 보수적으로 false 를 돌려준다.
 *
 * @param {{ conclusion?: string | null, steps?: { conclusion?: string | null }[] } | null} job
 * @param {({ message?: string | null } | string)[] | null} [annotations]
 */
export function isRunnerDisconnectJob(job, annotations = []) {
  if (!job || typeof job !== "object" || job.conclusion !== "failure") return false;
  if (!Array.isArray(job.steps) || job.steps.some((step) => step?.conclusion === "failure")) return false;
  if (!Array.isArray(annotations) || annotations.length === 0) return false;
  return annotations.some((entry) => {
    const text = typeof entry === "string" ? entry : typeof entry?.message === "string" ? entry.message : "";
    return RUNNER_DISCONNECT_PATTERN.test(text);
  });
}

function iterTrustedCommentBodies(comments = [], trustedAuthors = TRUSTED_RECOVERY_MARKER_AUTHORS) {
  const bodies = [];
  if (!Array.isArray(comments)) return bodies;
  for (const item of comments) {
    let body = null;
    if (typeof item === "string") {
      body = item;
    } else if (item && typeof item === "object") {
      const author = typeof item.author === "string" ? item.author.trim().toLowerCase() : "";
      if (!trustedAuthors.has(author)) continue;
      body = typeof item.body === "string" ? item.body : null;
    }
    if (body) bodies.push(body);
  }
  return bodies;
}

/**
 * 추적 이슈 코멘트에서 특정 초안 태그에 대해 자동화 계정이 이미 복구 디스패치한 source_ref SHA 목록을 뽑는다.
 * `{ author, body }` 객체를 받으면 신뢰된 자동화 작성자(`github-actions[bot]`)의 코멘트만 인정해 외부 위조를 차단한다.
 * 형식: `<!-- draft-recovery tag=v0.450.0 source_ref=<40-hex> -->`
 */
export function parseRecoveryAttemptedShas(comments = [], tag = "", trustedAuthors = TRUSTED_RECOVERY_MARKER_AUTHORS) {
  const out = new Set();
  if (!tag) return out;
  const pattern = /<!--\s*draft-recovery\s+tag=(v\d+\.\d+\.\d+)\s+source_ref=([0-9a-f]{40})\s*-->/giu;
  for (const body of iterTrustedCommentBodies(comments, trustedAuthors)) {
    for (const match of body.matchAll(pattern)) {
      if (match[1] === tag) out.add(match[2].toLowerCase());
    }
  }
  return out;
}

/**
 * 추적 이슈 코멘트에서 특정 초안 태그에 대해 자동화 계정이 러너 통신 끊김으로 즉시 재시도한 횟수를 센다.
 * 형식: `<!-- draft-recovery-disconnect tag=v0.510.0 run_id=46839982898 -->`
 */
export function parseDisconnectRecoveryAttempts(comments = [], tag = "", trustedAuthors = TRUSTED_RECOVERY_MARKER_AUTHORS) {
  if (!tag) return { count: 0, runIds: new Set() };
  const pattern = /<!--\s*draft-recovery-disconnect\s+tag=(v\d+\.\d+\.\d+)\s+run_id=([0-9]+|unknown)\s*-->/giu;
  const runIds = new Set();
  let count = 0;
  for (const body of iterTrustedCommentBodies(comments, trustedAuthors)) {
    for (const match of body.matchAll(pattern)) {
      if (match[1] !== tag) continue;
      count += 1;
      if (match[2] !== "unknown") runIds.add(match[2]);
    }
  }
  return { count, runIds };
}

/**
 * 산출물 대기 중인 초안(draft) 릴리스의 desktop-release 가 실패했거나 디스패치가 누락돼 멈춰 있을 때,
 * 자동 복구 디스패치를 실행해도 안전한지 순수 판정한다.
 *   1) 새 초록 origin/main 커밋이 있으면 `source_ref=<mainSha>` 로 복구한다(동일 (tag, source_ref) 최대 1회).
 *   2) 직전 완료 런이 코드 오류가 아닌 셀프호스트 러너 통신 끊김(`runnerDisconnect: true`)으로 중단됐으면,
 *      새 커밋을 기다리지 않고 초안당 최대 `maxDisconnectRetries`(기본 1회) 즉시 재시도한다.
 *
 * @param {object} input
 * @param {{ tag: string, createdAt?: string | null }[]} input.draftReleases
 * @param {{ number: number }[]} input.holdPrs
 * @param {string | null} input.currentMainSha
 * @param {string | null} [input.draftTagCommitSha]  초안 태그가 가리키는 실제 커밋 SHA (schedule 이 실패한 경우 구분용)
 * @param {{ missing?: string[], pending?: unknown[], failed?: unknown[] } | null} input.mainChecksEvaluation
 * @param {{ id?: number, status?: string, conclusion?: string | null, headSha?: string | null, event?: string | null, createdAt?: string | null, runnerDisconnect?: boolean }[] | null} input.desktopRuns
 * @param {Iterable<string> | null} [input.attemptedSourceShas]  이 초안 태그에 대해 이미 source_ref 로 복구 시도한 SHA 목록
 * @param {number | null} [input.attemptedDisconnectRetries]  이 초안 태그에 대해 이미 러너 끊김 재시도한 횟수
 * @param {number} [input.maxDisconnectRetries]
 * @param {Date | string | number} input.now
 * @param {number} [input.minAgeMinutes]
 */
export function evaluateDraftRecovery({
  draftReleases = [],
  holdPrs = [],
  currentMainSha = null,
  draftTagCommitSha = null,
  mainChecksEvaluation = null,
  desktopRuns = null,
  attemptedSourceShas = [],
  attemptedDisconnectRetries = 0,
  maxDisconnectRetries = 1,
  now = new Date(),
  minAgeMinutes = 5,
} = {}) {
  if (!Array.isArray(draftReleases) || draftReleases.length === 0) {
    return { recover: false, tag: null, sourceRef: null, reason: "산출물 대기 중인 초안 없음" };
  }
  const highestTag = highestReleaseTag(draftReleases.map((draft) => draft?.tag).filter(Boolean));
  const targetDraft = draftReleases.find((draft) => draft?.tag === highestTag) ?? null;
  if (!targetDraft) {
    return { recover: false, tag: null, sourceRef: null, reason: "유효한 vX.Y.Z 초안 태그 없음" };
  }
  if (Array.isArray(holdPrs) && holdPrs.length > 0) {
    return { recover: false, tag: targetDraft.tag, sourceRef: null, reason: "hold-release 라벨 활성" };
  }
  if (!Array.isArray(desktopRuns)) {
    return { recover: false, tag: targetDraft.tag, sourceRef: null, reason: "desktop-release 실행 이력 조회 실패" };
  }
  if (attemptedSourceShas === null || attemptedDisconnectRetries === null) {
    return { recover: false, tag: targetDraft.tag, sourceRef: null, reason: "복구 시도 이력 조회 실패" };
  }
  if (desktopRuns.some((run) => run?.status && run.status !== "completed")) {
    return { recover: false, tag: targetDraft.tag, sourceRef: null, reason: "desktop-release 실행 중 — 완료 대기" };
  }

  const isSha = (value) => typeof value === "string" && /^[0-9a-f]{40}$/iu.test(value.trim());
  const tagSha = isSha(draftTagCommitSha) ? draftTagCommitSha.trim().toLowerCase() : null;
  const nowMs = new Date(now).getTime();
  const draftCreatedMs = targetDraft.createdAt ? new Date(targetDraft.createdAt).getTime() : Number.NaN;
  const runsSinceDraft = desktopRuns.filter((run) => {
    if (!Number.isFinite(draftCreatedMs) || !run?.createdAt) return true;
    const createdMs = new Date(run.createdAt).getTime();
    return Number.isFinite(createdMs) && createdMs >= draftCreatedMs - 60_000;
  });

  const attemptedSourceList = [];
  for (const sha of attemptedSourceShas ?? []) {
    if (isSha(sha)) attemptedSourceList.push(sha.trim().toLowerCase());
  }

  // ── 경로 A: 새 초록 origin/main 커밋으로 복구 (또는 디스패치 누락 복구) ──
  let mainBlockReason = null;
  if (!isSha(currentMainSha)) {
    mainBlockReason = "origin/main SHA 확인 불가";
  } else {
    const mainSha = currentMainSha.trim().toLowerCase();
    if (!mainChecksEvaluation || typeof mainChecksEvaluation !== "object") {
      mainBlockReason = "origin/main ci-fast 체크 조회 실패";
    } else {
      const missing = mainChecksEvaluation.missing ?? [];
      const pending = mainChecksEvaluation.pending ?? [];
      const failed = mainChecksEvaluation.failed ?? [];
      if (failed.length > 0 || missing.length > 0 || pending.length > 0) {
        mainBlockReason = `origin/main(${mainSha.slice(0, 9)}) ci-fast 미통과/진행 중`;
      } else {
        // 실제 빌드 소스 SHA 기준으로 중복 시도를 막는다:
        // - 추적 이슈에 기록된 (tag, source_ref) 복구 시도 SHA
        // - workflow_dispatch 로 실행된 headSha (schedule 실행은 항상 태그 커밋을 체크아웃하므로 main headSha 를 시도로 오인하지 않는다)
        // - 실패 이력이 있을 때 초안 태그 자체 커밋(tagSha)은 이미 깨진 소스이므로 재시도 대상에서 제외
        const attemptedShas = new Set(attemptedSourceList);
        for (const run of runsSinceDraft) {
          const sha = isSha(run?.headSha) ? run.headSha.trim().toLowerCase() : "";
          if (run.event === "workflow_dispatch" && sha) {
            attemptedShas.add(sha);
          } else if (run.status === "completed" && run.conclusion !== "success" && tagSha) {
            attemptedShas.add(tagSha);
          }
        }
        if (attemptedShas.has(mainSha)) {
          mainBlockReason = `origin/main(${mainSha.slice(0, 9)}) 소스로 이미 desktop-release 시도함`;
        } else {
          const hadFailedRun = runsSinceDraft.some((run) => run?.status === "completed" && run.conclusion !== "success");
          if (hadFailedRun) {
            return {
              recover: true,
              tag: targetDraft.tag,
              sourceRef: mainSha,
              reason: `직전 desktop-release 실패 후 새 초록 origin/main(${mainSha.slice(0, 9)}) 감지`,
            };
          }
          if (Number.isFinite(draftCreatedMs) && Number.isFinite(nowMs) && nowMs - draftCreatedMs < minAgeMinutes * 60_000) {
            return { recover: false, tag: targetDraft.tag, sourceRef: null, reason: `초안 생성 후 ${minAgeMinutes}분 미만 대기 중` };
          }
          return {
            recover: true,
            tag: targetDraft.tag,
            sourceRef: mainSha,
            reason: `진행 중인 desktop-release 없음 · 초록 origin/main(${mainSha.slice(0, 9)}) 로 복구`,
          };
        }
      }
    }
  }

  // ── 경로 B: 셀프호스트 러너 통신 끊김(인프라 중단) 시 새 커밋 없이 최대 1회 즉시 재시도 ──
  const completedRuns = runsSinceDraft
    .filter((run) => run?.status === "completed")
    .sort((a, b) => {
      const timeDiff = new Date(b?.createdAt ?? 0).getTime() - new Date(a?.createdAt ?? 0).getTime();
      if (Number.isFinite(timeDiff) && timeDiff !== 0) return timeDiff;
      return (Number(b?.id) || 0) - (Number(a?.id) || 0);
    });
  const latestCompletedRun = completedRuns[0] ?? null;
  if (latestCompletedRun?.conclusion === "failure" && latestCompletedRun?.runnerDisconnect === true) {
    const disconnectLimit = Math.max(0, Number(maxDisconnectRetries) || 0);
    const disconnectFailedCount = completedRuns.filter(
      (run) => run?.conclusion === "failure" && run?.runnerDisconnect === true,
    ).length;
    const retriesUsed = Number.isInteger(attemptedDisconnectRetries) && attemptedDisconnectRetries >= 0
      ? attemptedDisconnectRetries
      : Number.POSITIVE_INFINITY;
    if (retriesUsed < disconnectLimit && disconnectFailedCount <= disconnectLimit) {
      const retrySourceRef = attemptedSourceList.length > 0 ? attemptedSourceList[attemptedSourceList.length - 1] : null;
      return {
        recover: true,
        disconnectRetry: true,
        failedRunId: latestCompletedRun.id ?? null,
        tag: targetDraft.tag,
        sourceRef: retrySourceRef,
        reason: `직전 desktop-release(run ${latestCompletedRun.id ?? "?"}) 러너 통신 끊김 감지 — ${retrySourceRef ? `source_ref=${retrySourceRef.slice(0, 9)}` : `${targetDraft.tag} 태그`} 1회 즉시 재시도`,
      };
    }
    return {
      recover: false,
      tag: targetDraft.tag,
      sourceRef: null,
      reason: `러너 통신 끊김 즉시 재시도 한도(${disconnectLimit}회) 도달 — 새 초록 커밋 또는 30분 스케줄 대기`,
    };
  }

  return { recover: false, tag: targetDraft.tag, sourceRef: null, reason: mainBlockReason ?? "복구 조건 미충족" };
}

/**
 * 앞 회차 자동 릴리스가 CI·머지 실패 등으로 남긴 열린 `release/next` PR 을
 * 자동으로 닫고 정리해도 안전한지 순수 판정한다.
 *
 * 왜 (2026-12-01, PR #5687 7시간 차단 실측):
 *   일시 깨진 main 위에서 열린 자동 `release/next` PR 이 ci-fast 실패로 멈춘 뒤 닫히지 않으면,
 *   이후 main 이 초록으로 복구돼도 `no-open-release-pr` 규칙이 모든 후속 자동 릴리스를 영구 차단했다.
 *   새 초록 origin/main 커밋이 들어왔고 사람이 연 PR 이 아니며 진행 중인 워크플로도 없을 때만
 *   자동으로 닫아 자가 복구한다. 같은 커밋(`prBaseSha === currentMainSha`)에서는 절대 닫지 않아 무한 재시도를 막는다.
 *
 * @param {object} input
 * @param {{ number: number, auto?: boolean, headRefOid?: string | null, baseRefOid?: string | null, createdAt?: string | null } | null} input.openReleasePr
 * @param {{ number: number }[]} input.holdPrs
 * @param {{ tag: string }[]} input.draftReleases
 * @param {string | null} input.currentMainSha
 * @param {string | null} [input.prBaseSha]
 * @param {{ missing?: string[], pending?: unknown[], failed?: unknown[] } | null} input.mainChecksEvaluation
 * @param {boolean | null} input.hasActivePrWorkflow
 * @param {Date | string | number} input.now
 * @param {number} [input.minAgeMinutes]
 */
export function evaluateStaleAutoReleasePrRecovery({
  openReleasePr = null,
  holdPrs = [],
  draftReleases = [],
  currentMainSha = null,
  prBaseSha = null,
  mainChecksEvaluation = null,
  hasActivePrWorkflow = null,
  now = new Date(),
  minAgeMinutes = 5,
} = {}) {
  if (!openReleasePr || !Number.isInteger(openReleasePr.number)) {
    return { recover: false, prNumber: null, mainSha: null, reason: "열린 release/next PR 없음" };
  }
  const prNumber = openReleasePr.number;
  if (!openReleasePr.auto) {
    return { recover: false, prNumber, mainSha: null, reason: `PR #${prNumber} 는 사람이 진행 중(auto-release 라벨 없음)` };
  }
  if (Array.isArray(holdPrs) && holdPrs.length > 0) {
    return { recover: false, prNumber, mainSha: null, reason: "hold-release 라벨 활성" };
  }
  if (Array.isArray(draftReleases) && draftReleases.length > 0) {
    return { recover: false, prNumber, mainSha: null, reason: "산출물 대기 중인 초안 존재" };
  }
  if (hasActivePrWorkflow === null || hasActivePrWorkflow === undefined) {
    return { recover: false, prNumber, mainSha: null, reason: `PR #${prNumber} 워크플로 상태 조회 실패` };
  }
  if (hasActivePrWorkflow) {
    return { recover: false, prNumber, mainSha: null, reason: `PR #${prNumber} 워크플로 실행 중 — 완료 대기` };
  }
  const isSha = (value) => typeof value === "string" && /^[0-9a-f]{40}$/iu.test(value.trim());
  if (!isSha(currentMainSha)) {
    return { recover: false, prNumber, mainSha: null, reason: "origin/main SHA 확인 불가" };
  }
  const mainSha = currentMainSha.trim().toLowerCase();
  const baseCandidate = isSha(prBaseSha) ? prBaseSha.trim().toLowerCase() : isSha(openReleasePr.baseRefOid) ? openReleasePr.baseRefOid.trim().toLowerCase() : null;
  if (!baseCandidate) {
    return { recover: false, prNumber, mainSha, reason: `PR #${prNumber} 기준 커밋 SHA 확인 불가` };
  }
  if (baseCandidate === mainSha) {
    return { recover: false, prNumber, mainSha, reason: `origin/main(${mainSha.slice(0, 9)}) 이 PR #${prNumber} 분기 시점과 동일 — 새 커밋 대기` };
  }
  if (!mainChecksEvaluation || typeof mainChecksEvaluation !== "object") {
    return { recover: false, prNumber, mainSha, reason: "origin/main ci-fast 체크 조회 실패" };
  }
  const missing = mainChecksEvaluation.missing ?? [];
  const pending = mainChecksEvaluation.pending ?? [];
  const failed = mainChecksEvaluation.failed ?? [];
  if (failed.length > 0 || missing.length > 0 || pending.length > 0) {
    return { recover: false, prNumber, mainSha, reason: `origin/main(${mainSha.slice(0, 9)}) ci-fast 미통과/진행 중` };
  }
  const nowMs = new Date(now).getTime();
  const createdMs = openReleasePr.createdAt ? new Date(openReleasePr.createdAt).getTime() : Number.NaN;
  if (!Number.isFinite(createdMs) || !Number.isFinite(nowMs)) {
    return { recover: false, prNumber, mainSha, reason: `PR #${prNumber} 생성 시각 확인 불가` };
  }
  if (nowMs - createdMs < minAgeMinutes * 60_000) {
    return { recover: false, prNumber, mainSha, reason: `PR #${prNumber} 생성 후 ${minAgeMinutes}분 미만 대기 중` };
  }
  return {
    recover: true,
    prNumber,
    mainSha,
    prBaseSha: baseCandidate,
    reason: `뒤처진 실패 자동 PR #${prNumber}(${baseCandidate.slice(0, 9)}) 감지 · 새 초록 origin/main(${mainSha.slice(0, 9)}) 로 복구`,
  };
}

/** 사용자가 체감하지 않는 범위. `fix(test): …`·`feat(ci): …` 는 앱을 바꾸지 않는다. */
const NON_USER_SCOPES = new Set(["test", "tests", "ci", "ci-fast", "ci-full", "gates", "release", "deps-dev", "openwiki", "docs"]);

/** 사용자 체감 커밋 타입. releaseNotes.mjs 의 USER_SECTION_TITLES(feat·fix·perf·revert·breaking)와 일치시킨다. */
const USER_FACING_COMMIT_TYPES = new Set(["feat", "fix", "perf", "revert"]);

/** 실제 데스크톱 앱 패키지에 들어가는 경로(말머리가 refactor/style/chore 라도 앱이 바뀌었으면 릴리스). */
export const SHIPPED_APP_PATH_PATTERNS = Object.freeze([
  /^src\//u,
  /^electron\//u,
  /^public\//u,
  /^index\.html$/u,
  /^player\.html$/u,
  /^build\//u,
  /^scripts\/oh-my-pi-worker\.ts$/u,
  /^scripts\/build-electron\.mjs$/u,
  /^scripts\/electron-builder\.config\.mjs$/u,
  /^electron-builder\.config\.mjs$/u,
  /^scripts\/nsis-wine-shim\//u,
  /^tiledata\/(?:gen-kits|worldmap-kit)\.lock\.json$/u,
]);

const SHIPPED_APP_EXCLUDE_PATTERNS = Object.freeze([
  /^src\/harnesses\//u,
  /(?:^|\/)__tests__\//u,
  /\.(?:test|spec)\.[cm]?[jt]sx?$/u,
  /\.md$/iu,
]);

/** 파일 경로가 실제 배포 데스크톱 앱 산출물에 포함되는 경로인지 순수 판정한다. */
export function isShippedAppPath(filePath) {
  const file = String(filePath ?? "").trim().replace(/^\/+/u, "");
  if (!file) return false;
  if (SHIPPED_APP_EXCLUDE_PATTERNS.some((pattern) => pattern.test(file))) return false;
  return SHIPPED_APP_PATH_PATTERNS.some((pattern) => pattern.test(file));
}

/**
 * 지난 태그 이후 변경된 파일 중 실제 데스크톱 앱에 실리는 파일만 추린다.
 * package.json·package-lock.json 은 루트 version 만 바뀐 릴리스 범프를 제외한다.
 */
export function selectShippedAppFiles(
  changedFiles = [],
  { packageManifestDiffOnlyVersion = true, lockfileDiffOnlyVersion = true } = {},
) {
  if (!Array.isArray(changedFiles)) return [];
  const matched = [];
  for (const rawFile of changedFiles) {
    const file = String(rawFile ?? "").trim();
    if (!file) continue;
    if (file === "package.json") {
      if (!packageManifestDiffOnlyVersion) matched.push(file);
      continue;
    }
    if (file === "package-lock.json") {
      if (!lockfileDiffOnlyVersion) matched.push(file);
      continue;
    }
    if (isShippedAppPath(file)) matched.push(file);
  }
  return matched;
}

/**
 * 지난 태그 이후 커밋 중 사용자가 체감할 변경(feat·fix·perf·revert·깨지는 변경)을 고른다.
 * @param {{ sha: string, subject: string }[]} commits
 */
export function selectUserFacingCommits(commits = []) {
  const picked = [];
  for (const commit of commits) {
    const parsed = parseCommitSubject(commit.subject ?? "");
    if (!parsed) continue;
    if (!parsed.breaking && !USER_FACING_COMMIT_TYPES.has(parsed.type)) continue;
    const scopes = String(parsed.scope ?? "")
      .split(/[,/]/u)
      .map((part) => part.trim().toLowerCase())
      .filter(Boolean);
    if (!parsed.breaking && scopes.length > 0 && scopes.every((scope) => NON_USER_SCOPES.has(scope))) continue;
    picked.push({ sha: commit.sha, subject: commit.subject });
  }
  return picked;
}

/**
 * 한 ci-full 판의 샤드 리포트들을 합친다.
 * 실패 파일 = 샤드들의 `tests.failedFiles` 합집합에서 단독 재실행이 통과한 파일(`flakeRetries`)을 뺀 것.
 * @param {object[]} reports gates-report.json 들
 */
export function summarizeShardReports(reports = []) {
  const failed = new Set();
  const ran = new Set();
  const flaky = new Set();
  for (const report of reports) {
    for (const file of report?.tests?.failedFiles ?? []) failed.add(file);
    for (const file of report?.tests?.testFiles ?? []) ran.add(file);
    for (const file of report?.flakeRetries ?? []) flaky.add(file);
  }
  for (const file of flaky) failed.delete(file);
  // 실패 파일은 그 판에서 돈 파일이다(testFiles 가 비어 있는 옛 리포트에서도 대조가 맞도록).
  for (const file of failed) ran.add(file);
  return { failedFiles: [...failed].sort(), ranFiles: [...ran].sort(), flakyFiles: [...flaky].sort() };
}

/**
 * 기준 판 여러 개(새 것부터)를 한 기준으로 겹친다. 파일마다 그 파일을 돌린 **가장 새 판**의 결과를 쓴다.
 * 레인들이 쓰던 «기준 판 + 그 뒤 고친 것» 과 같은 뜻이다: 가장 새 기준 판이 일부 샤드만 남겼으면
 * (v0.418 의 45206810315 는 샤드 14 가 취소됐다) 빠진 파일만 그 앞 판에서 채운다.
 * @param {{ failedFiles: string[], ranFiles: string[] }[]} summaries 새 판부터
 */
export function layerBaselines(summaries = []) {
  const decided = new Map();
  for (const summary of summaries) {
    const failed = new Set(summary.failedFiles);
    for (const file of summary.ranFiles) if (!decided.has(file)) decided.set(file, failed.has(file));
  }
  const ranFiles = [...decided.keys()].sort();
  return { failedFiles: ranFiles.filter((file) => decided.get(file)), ranFiles };
}

/**
 * 이번 판(candidate)을 기준 판(baseline)과 실패 파일 단위로 대조한다.
 * @param {{ failedFiles: string[], ranFiles: string[] }} candidate
 * @param {{ failedFiles: string[], ranFiles: string[] }} baseline
 */
export function diffFailedFiles(candidate, baseline) {
  const baseFailed = new Set(baseline.failedFiles);
  const baseRan = new Set(baseline.ranFiles);
  const candFailed = new Set(candidate.failedFiles);
  const candRan = new Set(candidate.ranFiles);
  const newFailures = [];
  const notInBaseline = [];
  const stillFailing = [];
  for (const file of [...candFailed].sort()) {
    if (baseFailed.has(file)) stillFailing.push(file);
    else if (baseRan.has(file)) newFailures.push(file);
    else notInBaseline.push(file);
  }
  const fixed = [...baseFailed].filter((file) => candRan.has(file) && !candFailed.has(file)).sort();
  return {
    ok: newFailures.length === 0 && notInBaseline.length === 0,
    newFailures,
    notInBaseline,
    stillFailing,
    fixed,
  };
}

/**
 * 판 하나가 대조에 쓸 만큼 완전한가. 시험 잡이 전부 끝(success·failure)났고 잡마다 리포트가 있어야 한다.
 * @param {{ testJobs: { name: string, conclusion: string | null }[], reportCount: number }} run
 */
export function runCompleteness({ testJobs = [], reportCount = 0 }) {
  const finished = testJobs.filter((job) => job.conclusion === "success" || job.conclusion === "failure");
  const complete = testJobs.length > 0 && finished.length === testJobs.length && reportCount === testJobs.length;
  return { complete, testJobs: testJobs.length, finished: finished.length, reports: reportCount };
}

const HOUR_MS = 3_600_000;

/**
 * 모은 값으로 발행 여부를 정한다. 모든 검사를 항상 다 계산해 이유를 남긴다.
 * @param {object} input
 * @param {{ sha: string, subject: string }[]} input.userCommits   selectUserFacingCommits 결과
 * @param {string | null} input.sinceTag
 * @param {{ ok: boolean, newFailures?: string[], notInBaseline?: string[], error?: string, candidate?: object, baseline?: object } | null} input.ciDiff
 * @param {string | null} input.lastPublishedAt  마지막으로 발행된(초안 아님) 릴리스의 published_at
 * @param {string[]} input.recentReleaseTags      최근 24시간 안에 만들어진 릴리스 태그(초안 포함)
 * @param {{ number: number, title?: string }[]} input.holdPrs
 * @param {string[]} input.draftTags              아직 초안인 vX.Y.Z 릴리스(산출물 대기)
 * @param {{ number: number, auto: boolean } | null} input.openReleasePr
 * @param {Date | string | number} input.now
 */
export function decideAutoRelease(input) {
  const rules = AUTO_RELEASE_RULES;
  const now = new Date(input.now ?? Date.now()).getTime();
  const checks = [];
  const add = (id, label, ok, value, need) => checks.push({ id, label, ok: Boolean(ok), value, need });

  const userCount = (input.userCommits ?? []).length;
  const shippedAppFiles = Array.isArray(input.shippedAppFiles) ? input.shippedAppFiles : [];
  const hasUserChange = userCount >= rules.minUserCommits || shippedAppFiles.length > 0;
  const userChangeValue = userCount > 0
    ? `${userCount}개${shippedAppFiles.length > 0 ? ` · 앱 경로 ${shippedAppFiles.length}파일` : ""}`
    : shippedAppFiles.length > 0
      ? `0개 (앱 경로 ${shippedAppFiles.length}파일 변경: ${shippedAppFiles.slice(0, 3).join(", ")})`
      : "0개";
  add(
    "user-commits",
    `${input.sinceTag ?? "태그"} 이후 사용자 체감 변경(feat/fix/perf/revert·앱 경로)`,
    hasUserChange,
    userChangeValue,
    `${rules.minUserCommits}개 이상 또는 앱 경로 변경`,
  );

  const requireCiFull = input.requireCiFull ?? rules.requireCiFull;
  if (requireCiFull) {
    const diff = input.ciDiff;
    let ciValue;
    if (!diff) ciValue = "대조 안 함";
    else if (diff.error) ciValue = `판정 불가: ${diff.error}`;
    else {
      const n = (diff.newFailures ?? []).length;
      const u = (diff.notInBaseline ?? []).length;
      ciValue = `새 실패 ${n} · 기준 판에 없던 파일 실패 ${u}`;
    }
    add("ci-full", "main 마지막 ci-full 대 기준 판", Boolean(diff && !diff.error && diff.ok), ciValue, "새 실패 0");
  } else {
    add("ci-full", "ci-full 게이트", true, "게이트 분리 (밤 1회 감시 · 릴리스는 ci-fast + 필요 시 app-update-e2e)", "분리됨");
  }

  if (input.mainCiFast !== undefined) {
    const evalFast = input.mainCiFast;
    const shaLabel = typeof evalFast?.sha === "string" && evalFast.sha.trim() ? evalFast.sha.trim().slice(0, 9) : "?";
    if (!evalFast || typeof evalFast !== "object") {
      add("main-ci-fast", "origin/main ci-fast", true, "조회 생략 (실행 시 재확인)", "실패 없음");
    } else {
      const failed = Array.isArray(evalFast.failed) ? evalFast.failed : [];
      const hardFailed = failed.filter((run) => run?.conclusion !== "cancelled");
      const pending = Array.isArray(evalFast.pending) ? evalFast.pending : [];
      const missing = Array.isArray(evalFast.missing) ? evalFast.missing : [];
      if (hardFailed.length > 0) {
        const names = hardFailed.map((run) => run?.name || "ci-fast").slice(0, 3).join(", ");
        add("main-ci-fast", "origin/main ci-fast", false, `실패 (${shaLabel}: ${names})`, "실패 없음");
      } else if (pending.length > 0) {
        add("main-ci-fast", "origin/main ci-fast", true, `진행 중 (${shaLabel}, ${pending.length}잡)`, "실패 없음");
      } else if (missing.length > 0) {
        add("main-ci-fast", "origin/main ci-fast", true, `미완료 (${shaLabel}, 실행 시 검증)`, "실패 없음");
      } else if (failed.length > 0) {
        add("main-ci-fast", "origin/main ci-fast", true, `취소됨 (${shaLabel}, 실행 시 재검증)`, "실패 없음");
      } else {
        add("main-ci-fast", "origin/main ci-fast", true, `초록 (${shaLabel})`, "실패 없음");
      }
    }
  }

  let elapsedMs = null;
  let hours = null;
  if (input.lastPublishedAt) {
    elapsedMs = now - new Date(input.lastPublishedAt).getTime();
    hours = elapsedMs / HOUR_MS;
  }
  const requiredCooldownMs = Math.round(rules.minHoursSincePublish * HOUR_MS);
  const formatCooldown = (value) => (value < 1 ? `${Math.round(value * 60)}분` : `${value}시간`);
  const formatElapsed = (value) => (value < 1 ? `${Math.round(value * 60)}분` : `${value.toFixed(1)}시간`);
  add(
    "since-publish",
    "마지막 발행 이후",
    elapsedMs === null || elapsedMs >= requiredCooldownMs,
    hours === null ? "발행 기록 없음" : formatElapsed(hours),
    `${formatCooldown(rules.minHoursSincePublish)} 이상`,
  );

  const holds = input.holdPrs ?? [];
  add("hold-label", `열린 PR 의 ${rules.holdLabel} 라벨`, holds.length === 0, holds.length === 0 ? "없음" : holds.map((pr) => `#${pr.number}`).join(", "), "없음");

  const recent = input.recentReleaseTags ?? [];
  add("daily-cap", "최근 24시간 릴리스", recent.length < rules.maxReleasesPer24h, `${recent.length}판${recent.length ? ` (${recent.join(", ")})` : ""}`, `${rules.maxReleasesPer24h}판 미만`);

  const drafts = input.draftTags ?? [];
  add("no-draft", "산출물 대기 중인 초안", drafts.length === 0, drafts.length === 0 ? "없음" : drafts.join(", "), "없음");

  const open = input.openReleasePr;
  add(
    "no-open-release-pr",
    "열린 release/next PR",
    !open,
    open ? `#${open.number}${open.auto ? " (자동, 앞 회차가 머지 못 함)" : " (사람이 진행 중)"}` : "없음",
    "없음",
  );

  const failed = checks.filter((check) => !check.ok);
  return {
    release: failed.length === 0,
    checks,
    reasons: failed.map((check) => `${check.label}: ${check.value} (필요: ${check.need})`),
  };
}

/** 워크플로 요약(마크다운). 사람이 Actions 화면에서 바로 읽는다. */
export function renderGateSummary({ decision, at, dryRun, ciDiff }) {
  const lines = [
    `## 자동 릴리스 판정 ${decision.release ? "✅ 발행" : "⏸ 넘어감"}${dryRun ? " (건조 실행)" : ""}`,
    "",
    `판정 시각: ${at}`,
    "",
    "| 조건 | 값 | 필요 | 결과 |",
    "|---|---|---|---|",
    ...decision.checks.map((check) => `| ${check.label} | ${check.value} | ${check.need} | ${check.ok ? "통과" : "불통"} |`),
  ];
  if (ciDiff && !ciDiff.error) {
    lines.push("", `ci-full 대조: 이번 판 ${ciDiff.candidate?.id ?? "?"} (${String(ciDiff.candidate?.headSha ?? "").slice(0, 9)}) · 기준 판 ${(ciDiff.baselineLayers ?? [ciDiff.baseline]).filter(Boolean).map((run) => `${run.id} (${String(run.headSha ?? "").slice(0, 9)}${run.complete ? "" : `, 샤드 ${run.reports}/${run.testJobs}`})`).join(" → ")}`);
    for (const [title, list] of [["새 실패", ciDiff.newFailures], ["기준 판에 없던 파일의 실패", ciDiff.notInBaseline], ["고쳐진 파일", ciDiff.fixed]]) {
      if (list?.length) lines.push("", `<details><summary>${title} ${list.length}</summary>`, "", ...list.map((file) => `- ${file}`), "", "</details>");
    }
  }
  if (!decision.release) lines.push("", "넘어간 이유:", ...decision.reasons.map((reason) => `- ${reason}`));
  return `${lines.join("\n")}\n`;
}
