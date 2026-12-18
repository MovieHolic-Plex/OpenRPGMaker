#!/usr/bin/env node
// scripts/release-scheduled.mjs
// 조건 기반 자동 릴리스 — .github/workflows/auto-release.yml 이 5분마다 mdc2-fast 에서 부른다(빌드 ~5.5분 + 쿨다운 10분 = 실질 ~15~18분 주기).
// 규칙과 판정은 scripts/lib/releaseGate.mjs, ci-full 대조(requireCiFull 시)는 scripts/ci-full-diff.mjs.
//
// 조건이 다 맞으면 기존 릴리스 경로를 그대로 탄다(새 발행기를 만들지 않는다):
//   ① release-auto.mjs --skip-publish  → release/next PR(버전 범프 + 사용자 말 CHANGELOG)
//   ② origin/main 의 ci-fast 가 이미 초록이고 release/next 가 버전·CHANGELOG 전용 diff 면 중복 ci-fast 를 생략한다.
//      진행 중이면 그 판을 기다리고, 미실행·실패·취소·main 이동 시에만 release/next 에 ci-fast 를 디스패치한다.
//      (GITHUB_TOKEN 푸시는 워크플로를 깨우지 않는다; ci-related-tests 는 각 PR 머지 전에 이미 통과했으므로 중복 실행하지 않는다)
//      → 업데이트/Electron 변경 시 app-update-e2e 초록을 기다린다.
//   ③ 재사용 조건 충족 시 --match-head-commit 으로 즉시 squash, 아니면 merge-pr.mjs <PR> 로 ci-fast 초록 확인 뒤 squash
//   ④ release-auto.mjs --skip-propose  → 태그 + 초안 릴리스(본문 = CHANGELOG 그 절)
//   ⑤ desktop-release 디스패치          → 산출물 검증 뒤 발행(30분 cron 도 같은 초안을 집는다)
//   ⑥ 알림: 「자동 릴리스 기록」 이슈에 코멘트 한 줄(리드가 보는 한 곳)
// 조건이 안 맞으면 아무것도 쓰지 않고 이유를 워크플로 요약과 JSON 에 남긴다(조용히 넘어간다).
//
// 사용:
//   node scripts/release-scheduled.mjs --dry-run [--json out.json] [--summary $GITHUB_STEP_SUMMARY]
//   node scripts/release-scheduled.mjs           # 조건이 맞으면 실제로 발행
//   --now <ISO>  판정 시각 고정(재현용)
import { execFileSync } from "node:child_process";
import { appendFileSync, writeFileSync } from "node:fs";
import {
  AUTO_RELEASE_RULES,
  decideAutoRelease,
  evaluateAppUpdateE2eNeed,
  evaluateDirectMainRelease,
  evaluateDraftRecovery,
  evaluateReleaseCiFastReuse,
  evaluateStaleAutoReleasePrRecovery,
  isManifestDiffOnlyRootVersion,
  isRunnerDisconnectJob,
  isTransientGhError,
  parseDisconnectRecoveryAttempts,
  parseRecoveryAttemptedShas,
  renderGateSummary,
  selectShippedAppFiles,
  selectUserFacingCommits,
} from "./lib/releaseGate.mjs";
import { highestReleaseTag, mergeGraphqlDraftReleases, selectPublishedBaseline } from "./lib/releaseAssets.mjs";
import { computeCiFullDiff, repoSlug } from "./ci-full-diff.mjs";
import { evaluateFastChecks, fetchAllCheckRuns, pollIntervalMs } from "./merge-pr.mjs";

const ISSUE_TITLE = "자동 릴리스 기록";

function summarizeStderr(raw) {
  const text = String(raw ?? "").trim();
  if (!text) return "";
  if (/<html[\s>]/iu.test(text)) {
    const firstLine = text.split("\n").find((line) => line.trim() && !line.trim().startsWith("<")) ?? "";
    const status = /\b50[0234]\s+[A-Za-z ]+/.exec(text)?.[0] ?? "HTML error response";
    return firstLine ? `${firstLine.slice(0, 180)} (${status})` : status;
  }
  return text.split("\n").slice(-3).join(" / ").slice(0, 400);
}

function run(command, args, { allowFailure = false, inherit = false, retryTransient = false } = {}) {
  const maxAttempts = retryTransient ? 3 : 1;
  for (let attempt = 1; attempt <= maxAttempts; attempt += 1) {
    try {
      const out = execFileSync(command, args, { encoding: "utf8", stdio: ["ignore", inherit ? "inherit" : "pipe", "pipe"], maxBuffer: 64 * 1024 * 1024 });
      return (out ?? "").trim();
    } catch (error) {
      const stderr = error?.stderr ? String(error.stderr).trim() : "";
      if (attempt < maxAttempts && isTransientGhError(stderr)) {
        const delaySec = attempt * 3;
        console.error(`[release-scheduled] ${command} 일시 오류(${attempt}/${maxAttempts}), ${delaySec}s 후 재시도: ${summarizeStderr(stderr)}`);
        try {
          execFileSync("sleep", [String(delaySec)], { stdio: "ignore" });
        } catch {
          /* ignore */
        }
        continue;
      }
      if (allowFailure) return null;
      const summary = summarizeStderr(stderr);
      throw new Error(`${command} ${args.join(" ")} 실패${summary ? `: ${summary}` : ""}`);
    }
  }
  return null;
}
const git = (args, options) => run("git", args, options);
const gh = (args, options = {}) => run("gh", args, { retryTransient: true, ...options });
const ghJson = (args, options = {}) => JSON.parse(gh(args, options) || "null");

function parseArgs(argv) {
  const args = { dryRun: false, json: null, summary: null, now: null };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--dry-run") args.dryRun = true;
    else if (arg === "--json") args.json = argv[++i];
    else if (arg === "--summary") args.summary = argv[++i];
    else if (arg === "--now") args.now = argv[++i];
    else throw new Error(`모르는 인자입니다: ${arg}`);
  }
  return args;
}

function fetchRecentReleases(repo, dayAgo) {
  const all = [];
  for (let page = 1; page <= 3; page += 1) {
    const batch = ghJson(["api", `repos/${repo}/releases?per_page=100&page=${page}`]) ?? [];
    if (!Array.isArray(batch) || batch.length === 0) break;
    all.push(...batch);
    if (batch.length < 100) break;
    const oldestPublished = batch
      .filter((release) => !release.draft && release.published_at)
      .map((release) => new Date(release.published_at).getTime())
      .reduce((min, ts) => Math.min(min, ts), Number.POSITIVE_INFINITY);
    if (oldestPublished < dayAgo) break;
  }
  const [owner, name] = String(repo ?? "").split("/");
  if (owner && name) {
    try {
      const gql = ghJson([
        "api",
        "graphql",
        "-f",
        "query=query($owner:String!,$name:String!){repository(owner:$owner,name:$name){releases(first:20,orderBy:{field:CREATED_AT,direction:DESC}){nodes{databaseId tagName isDraft createdAt publishedAt}}}}",
        "-f",
        `owner=${owner}`,
        "-f",
        `name=${name}`,
      ]);
      const nodes = gql?.data?.repository?.releases?.nodes;
      if (Array.isArray(nodes) && nodes.length > 0) {
        return mergeGraphqlDraftReleases(all, nodes);
      }
    } catch {
      // GraphQL 폴백이 일시 실패해도 REST 목록만으로 진행한다.
    }
  }
  return all;
}

function gatherInputs(repo, now) {
  const dayAgo = now.getTime() - 24 * 3_600_000;
  const releases = fetchRecentReleases(repo, dayAgo);
  const versioned = releases.filter((release) => /^v\d+\.\d+\.\d+$/u.test(release.tag_name));
  const published = versioned
    .filter((release) => !release.draft && release.published_at)
    .sort((a, b) => String(b.published_at).localeCompare(String(a.published_at)));
  const baseline = selectPublishedBaseline(published);
  const lastPublished = baseline ? { tag: baseline.sinceTag, publishedAt: baseline.lastPublishedAt } : null;
  // 릴리스의 created_at 은 커밋 시각이다. 하루 상한은 발행 시각(published_at)으로 센다. 초안은 no-draft 검사가 따로 막는다.
  const recentReleaseTags = published.filter((release) => new Date(release.published_at).getTime() > dayAgo).map((release) => release.tag_name);
  const draftReleases = versioned
    .filter((release) => release.draft)
    .map((release) => ({ tag: release.tag_name, createdAt: release.created_at ?? null }));
  const draftTags = draftReleases.map((draft) => draft.tag);

  const sinceTag = baseline?.sinceTag ?? null;
  git(["fetch", "origin", "main", "--tags", "--quiet"], { allowFailure: true });
  const range = sinceTag ? ["origin/main", `^${sinceTag}`] : ["origin/main"];
  const log = git(["log", "--no-merges", "--pretty=format:%H%x09%s", ...range], { allowFailure: true }) ?? "";
  const commits = log.split("\n").filter(Boolean).map((line) => {
    const [sha, ...rest] = line.split("\t");
    return { sha, subject: rest.join("\t") };
  });

  let shippedAppFiles = [];
  if (sinceTag) {
    const rawDiff = git(["diff", "--name-only", `${sinceTag}..origin/main`], { allowFailure: true });
    if (rawDiff !== null) {
      const changedFiles = rawDiff.split("\n").map((line) => line.trim()).filter(Boolean);
      let packageManifestDiffOnlyVersion = true;
      let lockfileDiffOnlyVersion = true;
      if (changedFiles.includes("package.json")) {
        const beforePkg = git(["show", `${sinceTag}:package.json`], { allowFailure: true });
        const afterPkg = git(["show", "origin/main:package.json"], { allowFailure: true });
        packageManifestDiffOnlyVersion = isManifestDiffOnlyRootVersion(beforePkg, afterPkg);
      }
      if (changedFiles.includes("package-lock.json")) {
        const beforeLock = git(["show", `${sinceTag}:package-lock.json`], { allowFailure: true });
        const afterLock = git(["show", "origin/main:package-lock.json"], { allowFailure: true });
        lockfileDiffOnlyVersion = isManifestDiffOnlyRootVersion(beforeLock, afterLock);
      }
      shippedAppFiles = selectShippedAppFiles(changedFiles, { packageManifestDiffOnlyVersion, lockfileDiffOnlyVersion });
    }
  }

  const holdPrs = ghJson(["pr", "list", "--state", "open", "--label", AUTO_RELEASE_RULES.holdLabel, "--json", "number,title,url"]) ?? [];
  const openRelease = (ghJson(["pr", "list", "--state", "open", "--head", "release/next", "--json", "number,url,labels,headRefOid,baseRefOid,createdAt"]) ?? [])[0] ?? null;
  const currentMainSha = readRemoteMainSha(repo);
  const mainChecksEvaluation = currentMainSha ? readCommitFastChecks(repo, currentMainSha) : null;
  return {
    lastPublished,
    sinceTag,
    commits,
    userCommits: selectUserFacingCommits(commits),
    shippedAppFiles,
    recentReleaseTags,
    draftReleases,
    draftTags,
    holdPrs,
    currentMainSha,
    mainChecksEvaluation,
    openReleasePr: openRelease
      ? {
          number: openRelease.number,
          url: openRelease.url,
          auto: openRelease.labels.some((label) => label.name === AUTO_RELEASE_RULES.autoLabel),
          headRefOid: openRelease.headRefOid ?? null,
          baseRefOid: openRelease.baseRefOid ?? null,
          createdAt: openRelease.createdAt ?? null,
        }
      : null,
  };
}

function findTrackingIssueNumber() {
  const found = ghJson(["issue", "list", "--state", "open", "--search", `"${ISSUE_TITLE}" in:title`, "--json", "number,title,author"]);
  if (!Array.isArray(found)) return undefined;
  const exact = found.find((issue) => issue.title === ISSUE_TITLE && issue.author?.login === "app/github-actions")
    ?? found.find((issue) => issue.title === ISSUE_TITLE);
  return exact ? exact.number : null;
}

function trackingIssue(repo) {
  const existing = findTrackingIssueNumber();
  if (existing) return existing;
  gh(["label", "create", AUTO_RELEASE_RULES.autoLabel, "--color", "0e8a16", "--description", "조건 기반 자동 릴리스", "--force"], { allowFailure: true });
  const url = gh(["issue", "create", "--title", ISSUE_TITLE, "--label", AUTO_RELEASE_RULES.autoLabel, "--body",
    `scripts/release-scheduled.mjs 가 자동 릴리스를 낼 때마다, 또는 도중에 멈출 때마다 여기에 한 줄 남긴다.\n넘어간 회차는 Actions 의 auto-release 실행 요약에만 남는다.\n발행을 막으려면 아무 열린 PR 에 \`${AUTO_RELEASE_RULES.holdLabel}\` 라벨을 붙인다.`], { retryTransient: false });
  return Number(url.split("/").pop());
}

function notify(repo, text, { retryTransient = false } = {}) {
  try {
    const number = trackingIssue(repo);
    const runUrl = process.env.GITHUB_RUN_ID ? `${process.env.GITHUB_SERVER_URL}/${repo}/actions/runs/${process.env.GITHUB_RUN_ID}` : "";
    gh(["issue", "comment", String(number), "--body", `${text}${runUrl ? `\n\n실행: ${runUrl}` : ""}`], { retryTransient });
    return number;
  } catch (error) {
    console.error(`[release-scheduled] 알림 실패: ${error.message}`);
    return null;
  }
}

function assertNoHold(stage) {
  const holds = ghJson(["pr", "list", "--state", "open", "--label", AUTO_RELEASE_RULES.holdLabel, "--json", "number"]) ?? [];
  if (holds.length > 0) {
    throw new Error(`${stage} 직전에 ${AUTO_RELEASE_RULES.holdLabel} 라벨이 붙어 멈춘다 (${holds.map((pr) => `#${pr.number}`).join(", ")})`);
  }
}

/** release/next 에 디스패치한 워크플로의 그 머리 커밋 판을 찾아 끝날 때까지 본다. 초록이 아니면 던진다(머지하지 않는다). */
function waitDispatchedRun(workflow, headSha, timeoutMin) {
  const deadline = Date.now() + timeoutMin * 60_000;
  let id = null;
  while (!id && Date.now() < deadline) {
    const runs = ghJson(["run", "list", "--workflow", workflow, "--branch", "release/next", "--event", "workflow_dispatch", "--limit", "10", "--json", "databaseId,headSha"]) ?? [];
    id = runs.find((entry) => entry.headSha === headSha)?.databaseId ?? null;
    if (!id) run("sleep", ["5"]);
  }
  if (!id) throw new Error(`${workflow} 판이 ${headSha.slice(0, 10)} 에 생기지 않았다`);
  // gh run watch 는 실패하면 0 이 아닌 코드로 끝난다 → run() 이 던진다.
  run("timeout", [`${Math.max(1, Math.round((deadline - Date.now()) / 1000))}`, "gh", "run", "watch", String(id), "--exit-status", "--interval", "10"]);
  return `run ${id} 초록`;
}

function checkAppUpdateE2eNeed(repo, sinceTag, now, targetRef = "origin/main") {
  let changedFiles = null;
  let packageManifestDiffOnlyVersion = true;
  let lockfileDiffOnlyVersion = true;
  if (sinceTag) {
    const rawDiff = git(["diff", "--name-only", `${sinceTag}..${targetRef}`], { allowFailure: true });
    if (rawDiff !== null) {
      changedFiles = rawDiff.split("\n").map((line) => line.trim()).filter(Boolean);
      if (changedFiles.includes("package.json")) {
        const beforePkg = git(["show", `${sinceTag}:package.json`], { allowFailure: true });
        const afterPkg = git(["show", `${targetRef}:package.json`], { allowFailure: true });
        packageManifestDiffOnlyVersion = isManifestDiffOnlyRootVersion(beforePkg, afterPkg);
      }
      if (changedFiles.includes("package-lock.json")) {
        const beforeLock = git(["show", `${sinceTag}:package-lock.json`], { allowFailure: true });
        const afterLock = git(["show", `${targetRef}:package-lock.json`], { allowFailure: true });
        lockfileDiffOnlyVersion = isManifestDiffOnlyRootVersion(beforeLock, afterLock);
      }
    }
  }
  let lastPassingRun = null;
  try {
    const runs = ghJson([
      "api",
      `repos/${repo}/actions/workflows/app-update-e2e.yml/runs?status=completed&per_page=20`,
      "--jq",
      '[.workflow_runs[] | select(.conclusion == "success") | {id, headSha: .head_sha, createdAt: .created_at, completedAt: .updated_at}] | first // null',
    ]);
    if (runs && runs.id) lastPassingRun = runs;
  } catch {
    lastPassingRun = null;
  }
  return evaluateAppUpdateE2eNeed({
    sinceTag,
    changedFiles,
    packageManifestDiffOnlyVersion,
    lockfileDiffOnlyVersion,
    lastPassingRun,
    now,
  });
}

function readRemoteMainSha(repo) {
  return gh(["api", `repos/${repo}/git/ref/heads/main`, "-q", ".object.sha"], { allowFailure: true });
}

function readCommitFastChecks(repo, sha) {
  try {
    const runs = fetchAllCheckRuns((page, perPage) =>
      ghJson(["api", `repos/${repo}/commits/${sha}/check-runs?per_page=${perPage}&page=${page}`]) ?? {},
    );
    return evaluateFastChecks(runs);
  } catch {
    return null;
  }
}

function hasActiveBaseCiFastRun(repo, sha) {
  if (!sha) return false;
  try {
    const runs = ghJson(["api", `repos/${repo}/actions/workflows/ci-fast.yml/runs?head_sha=${sha}&per_page=5`, "-q", ".workflow_runs"]) ?? [];
    return Array.isArray(runs) && runs.some((entry) => entry?.status && entry.status !== "completed");
  } catch {
    return false;
  }
}

function readCommitAgeSeconds(sha) {
  if (!sha) return Number.POSITIVE_INFINITY;
  const raw = git(["show", "-s", "--format=%ct", sha], { allowFailure: true });
  const ts = raw ? Number(raw.trim()) : Number.NaN;
  if (!Number.isFinite(ts) || ts <= 0) return Number.POSITIVE_INFINITY;
  return Math.max(0, Math.floor(Date.now() / 1000) - ts);
}

function inspectReleaseCiFastReuse(repo, pr) {
  if (!pr?.baseRefOid || !pr?.headRefOid) {
    return evaluateReleaseCiFastReuse({});
  }
  git(["fetch", "origin", "main", "release/next", "--quiet"], { allowFailure: true });
  let currentMainSha = readRemoteMainSha(repo);
  const parentsRaw = git(["rev-list", "--parents", "-n", "1", pr.headRefOid], { allowFailure: true }) ?? "";
  const parentParts = parentsRaw.trim().split(/\s+/u).filter(Boolean);
  const prParentSha = parentParts.length === 2 ? parentParts[1] : null;
  const diffRaw = git(["diff", "--name-only", `${pr.baseRefOid}..${pr.headRefOid}`], { allowFailure: true });
  const changedFiles = diffRaw === null ? null : diffRaw.split("\n").map((line) => line.trim()).filter(Boolean);
  let packageManifestDiffOnlyVersion = true;
  let lockfileDiffOnlyVersion = true;
  if (changedFiles?.includes("package.json")) {
    const beforePkg = git(["show", `${pr.baseRefOid}:package.json`], { allowFailure: true });
    const afterPkg = git(["show", `${pr.headRefOid}:package.json`], { allowFailure: true });
    packageManifestDiffOnlyVersion = isManifestDiffOnlyRootVersion(beforePkg, afterPkg);
  }
  if (changedFiles?.includes("package-lock.json")) {
    const beforeLock = git(["show", `${pr.baseRefOid}:package-lock.json`], { allowFailure: true });
    const afterLock = git(["show", `${pr.headRefOid}:package-lock.json`], { allowFailure: true });
    lockfileDiffOnlyVersion = isManifestDiffOnlyRootVersion(beforeLock, afterLock);
  }
  let baseChecksEvaluation = pr.baseRefOid ? readCommitFastChecks(repo, pr.baseRefOid) : null;
  let baseCiFastActive = baseChecksEvaluation && (baseChecksEvaluation.missing?.length ?? 0) > 0 && (baseChecksEvaluation.failed?.length ?? 0) === 0
    ? hasActiveBaseCiFastRun(repo, pr.baseRefOid)
    : false;
  // main 에 방금 머지된 커밋(45초 이내)은 GitHub push 웹훅이 ci-fast 런을 등록하기까지 수 초 걸린다.
  // 구조 조건이 맞는데 체크만 아직 비어 있으면 최대 2회(16초) 짧게 재확인해 불필요한 release/next 중복 ci-fast(2분)를 막는다.
  for (let probe = 0; probe < 2; probe += 1) {
    const preview = evaluateReleaseCiFastReuse({
      baseSha: pr.baseRefOid,
      currentMainSha,
      prParentSha,
      changedFiles,
      packageManifestDiffOnlyVersion,
      lockfileDiffOnlyVersion,
      baseChecksEvaluation,
      baseCiFastActive,
    });
    const missingOnly = !preview.reuse && !preview.waitForBase
      && baseChecksEvaluation
      && (baseChecksEvaluation.failed?.length ?? 0) === 0
      && (baseChecksEvaluation.missing?.length ?? 0) > 0
      && !baseCiFastActive;
    if (!missingOnly || readCommitAgeSeconds(pr.baseRefOid) > 45) return preview;
    run("sleep", ["8"]);
    currentMainSha = readRemoteMainSha(repo);
    baseChecksEvaluation = readCommitFastChecks(repo, pr.baseRefOid);
    baseCiFastActive = baseChecksEvaluation && (baseChecksEvaluation.missing?.length ?? 0) > 0 && (baseChecksEvaluation.failed?.length ?? 0) === 0
      ? hasActiveBaseCiFastRun(repo, pr.baseRefOid)
      : false;
  }
  return evaluateReleaseCiFastReuse({
    baseSha: pr.baseRefOid,
    currentMainSha,
    prParentSha,
    changedFiles,
    packageManifestDiffOnlyVersion,
    lockfileDiffOnlyVersion,
    baseChecksEvaluation,
    baseCiFastActive,
  });
}

function inspectDirectMainPlan(repo, e2eNeed, inputs) {
  if (e2eNeed.required) {
    return { ...evaluateDirectMainRelease({ e2eRequired: true }), mainSha: null };
  }
  git(["fetch", "origin", "main", "--quiet"], { allowFailure: true });
  let mainSha = readRemoteMainSha(repo);
  let baseChecksEvaluation = mainSha ? readCommitFastChecks(repo, mainSha) : null;
  let baseCiFastActive = baseChecksEvaluation && (baseChecksEvaluation.missing?.length ?? 0) > 0 && (baseChecksEvaluation.failed?.length ?? 0) === 0
    ? hasActiveBaseCiFastRun(repo, mainSha)
    : false;
  for (let probe = 0; probe < 2; probe += 1) {
    const preview = evaluateDirectMainRelease({
      mainSha,
      baseChecksEvaluation,
      baseCiFastActive,
      e2eRequired: e2eNeed.required,
      holdPrs: inputs.holdPrs,
      openReleasePr: inputs.openReleasePr,
    });
    const missingOnly = !preview.direct && !preview.waitForBase
      && baseChecksEvaluation
      && (baseChecksEvaluation.failed?.length ?? 0) === 0
      && (baseChecksEvaluation.missing?.length ?? 0) > 0
      && !baseCiFastActive;
    if (!missingOnly || readCommitAgeSeconds(mainSha) > 45) {
      return { ...preview, mainSha };
    }
    run("sleep", ["8"]);
    mainSha = readRemoteMainSha(repo);
    baseChecksEvaluation = mainSha ? readCommitFastChecks(repo, mainSha) : null;
    baseCiFastActive = baseChecksEvaluation && (baseChecksEvaluation.missing?.length ?? 0) > 0 && (baseChecksEvaluation.failed?.length ?? 0) === 0
      ? hasActiveBaseCiFastRun(repo, mainSha)
      : false;
  }
  return {
    ...evaluateDirectMainRelease({
      mainSha,
      baseChecksEvaluation,
      baseCiFastActive,
      e2eRequired: e2eNeed.required,
      holdPrs: inputs.holdPrs,
      openReleasePr: inputs.openReleasePr,
    }),
    mainSha,
  };
}

function waitForBaseCiFast(repo, prOrSha, timeoutMin = 20) {
  const baseSha = typeof prOrSha === "string" ? prOrSha : prOrSha.baseRefOid;
  const startedAt = Date.now();
  const deadline = startedAt + timeoutMin * 60_000;
  for (;;) {
    assertNoHold("merge");
    const currentMainSha = readRemoteMainSha(repo);
    if (!currentMainSha || currentMainSha !== baseSha) {
      return { reuse: false, reason: `대기 중 origin/main 이동 (${baseSha.slice(0, 9)} → ${String(currentMainSha ?? "?").slice(0, 9)})` };
    }
    const evaluation = readCommitFastChecks(repo, baseSha);
    if (!evaluation) return { reuse: false, hardFailed: false, reason: "origin/main ci-fast 조회 실패" };
    if (evaluation.failed.length > 0) {
      const hardFailed = evaluation.failed.some((entry) => entry?.conclusion !== "cancelled");
      return {
        reuse: false,
        hardFailed,
        reason: `origin/main(${baseSha.slice(0, 9)}) ci-fast ${hardFailed ? "실패" : "취소"}`,
      };
    }
    if (evaluation.missing.length === 0 && evaluation.pending.length === 0) {
      return { reuse: true, reason: `origin/main(${baseSha.slice(0, 9)}) 진행 중이던 ci-fast 초록 완료 재사용` };
    }
    if (evaluation.missing.length > 0 && evaluation.pending.length === 0) {
      const stillStarting = (Date.now() - startedAt) < 30_000 || hasActiveBaseCiFastRun(repo, baseSha);
      if (!stillStarting) {
        return { reuse: false, reason: `origin/main(${baseSha.slice(0, 9)}) ci-fast 누락` };
      }
    }
    const now = Date.now();
    if (now >= deadline) {
      return { reuse: false, reason: `origin/main(${baseSha.slice(0, 9)}) ci-fast ${timeoutMin}분 내 미완료` };
    }
    const waitMs = Math.min(pollIntervalMs(now - startedAt), Math.max(1_000, deadline - now));
    run("sleep", [String(Math.max(1, Math.ceil(waitMs / 1000)))]);
  }
}

function execute(repo, decision, inputs, now) {
  const steps = [];
  const step = (name, fn) => {
    const result = fn();
    steps.push({ name, result });
    console.log(`[release-scheduled] ${name}: ${result}`);
    return result;
  };
  // 고속 직행 경로: app-update-e2e 불필요 + origin/main ci-fast 초록이면 release/next 봇 PR 을 생략하고
  // fast-forward 로 origin/main 에 버전·CHANGELOG 만 직접 커밋·푸시한다.
  // (GITHUB_TOKEN 봇 PR 을 10~20초 만에 닫을 때 생기는 pull_request 잡 0개 유령 실패 3건/릴리스 제거)
  const initialMainSha = readRemoteMainSha(repo);
  let e2eNeed = checkAppUpdateE2eNeed(repo, inputs.sinceTag, now, initialMainSha || "origin/main");

  if (!e2eNeed.required) {
    const directPlan = inspectDirectMainPlan(repo, e2eNeed, inputs);
    let directReady = directPlan.direct;
    let directReason = directPlan.reason;
    // 스캔 시점 SHA 와 directPlan 이 선택한 SHA 가 달라졌으면 그 커밋 기준으로 app-update-e2e 필요 여부를 재평가한다.
    if (directPlan.mainSha && initialMainSha && directPlan.mainSha !== initialMainSha) {
      git(["fetch", "origin", "main", "--quiet"], { allowFailure: true });
      e2eNeed = checkAppUpdateE2eNeed(repo, inputs.sinceTag, now, directPlan.mainSha);
      if (e2eNeed.required) {
        directReady = false;
        step("app-update-e2e-recheck", () => `origin/main 이동(${initialMainSha.slice(0, 9)} → ${directPlan.mainSha.slice(0, 9)})으로 E2E 필요 — release/next PR 경로`);
      }
    }
    if (!e2eNeed.required && !directReady && directPlan.waitForBase && directPlan.mainSha) {
      step("ci-fast", () => `대기 (${directPlan.reason})`);
      const waited = waitForBaseCiFast(repo, directPlan.mainSha, 20);
      if (waited.reuse) {
        directReady = true;
        directReason = waited.reason;
        step("ci-fast-base-wait", () => waited.reason);
      } else if (waited.hardFailed) {
        step("ci-fast-base-wait", () => `발행 보류 (${waited.reason}) — 깨진 main 위에 release/next PR 을 열지 않고 다음 회차로 넘김`);
        return { skipped: true, reason: waited.reason, steps };
      } else {
        step("ci-fast-base-wait", () => `직접 푸시 보류 (${waited.reason}) — release/next PR 경로로 전환`);
      }
    }
    if (!e2eNeed.required && directReady && directPlan.mainSha) {
      assertNoHold("direct-push");
      // 폴백은 푸시 전/거절 오류에만 허용한다. 푸시가 성공한 뒤(publish·hold) 실패는 PR 폴백으로 보내지 않고 즉시 중단한다.
      let directOut = null;
      try {
        directOut = run("node", ["scripts/release-auto.mjs", "--skip-publish", "--direct-main", "--expected-base", directPlan.mainSha]);
      } catch (error) {
        step("direct-main-fallback", () => `직접 푸시 불가 — release/next PR 경로로 폴백 (${error instanceof Error ? error.message : String(error)})`);
      }
      if (directOut !== null) {
        step("app-update-e2e", () => `건너뜀 (${e2eNeed.reason})`);
        if (!directPlan.waitForBase) step("ci-fast", () => `건너뜀 (${directReason})`);
        step("direct-main", () => directOut);
        assertNoHold("publish");
        step("publish", () => run("node", ["scripts/release-auto.mjs", "--skip-propose"]));
        git(["fetch", "origin", "--tags", "--quiet"], { allowFailure: true });
        const version = JSON.parse(git(["show", "origin/main:package.json"])).version;
        const tag = `v${version}`;
        step("desktop-release", () => gh(["workflow", "run", "desktop-release.yml", "-f", `tag=${tag}`], { allowFailure: true, retryTransient: false }) ?? "디스패치 실패 — 30분 cron 이 집는다");
        return { tag, pr: null, prUrl: null, directMain: true, steps };
      }
    }
  }

  step("propose", () => run("node", ["scripts/release-auto.mjs", "--skip-publish"]));
  const pr = (ghJson(["pr", "list", "--state", "open", "--head", "release/next", "--json", "number,url,headRefOid,baseRefOid"]) ?? [])[0];
  if (!pr) throw new Error("release/next PR 이 열리지 않았다");
  gh(["label", "create", AUTO_RELEASE_RULES.autoLabel, "--color", "0e8a16", "--description", "조건 기반 자동 릴리스", "--force"], { allowFailure: true });
  // 라벨 부착 실패(일시적 GitHub 504 등)로 이미 열린 release/next PR 을 라벨 없이 방치해 후속 릴리스를 영구 차단하지 않는다.
  step("label", () => gh(["pr", "edit", String(pr.number), "--add-label", AUTO_RELEASE_RULES.autoLabel], { allowFailure: true }) ?? `라벨 생략 (#${pr.number})`);

  // PR 기준 커밋(baseRefOid)으로 app-update-e2e 필요 여부를 최종 확인한다(스캔 이후 main 이동 시 stale 판단 방지).
  git(["fetch", "origin", "main", "--quiet"], { allowFailure: true });
  e2eNeed = checkAppUpdateE2eNeed(repo, inputs.sinceTag, now, pr.baseRefOid || "origin/main");

  // 봇(GITHUB_TOKEN)이 연 PR 의 pull_request 런은 잡 0개로 멈췄다가 머지 때 실패로 닫힌다.
  // 각 기능 PR 은 머지 전에 이미 ci-related-tests 를 돌고 들어오므로, 버전 범프만 올리는 release/next 에서는
  // origin/main 이 이미 ci-fast 초록이면 중복 디스패치를 생략하고, 아닐 때만 ci-fast 를 돌린다.
  if (e2eNeed.required) {
    step("app-update-e2e", () => gh(["workflow", "run", "app-update-e2e.yml", "--ref", "release/next"], { retryTransient: false }) || `디스패치 (${e2eNeed.reason})`);
  } else {
    step("app-update-e2e", () => `건너뜀 (${e2eNeed.reason})`);
  }

  const ciFastPlan = inspectReleaseCiFastReuse(repo, pr);
  let reuseBaseCiFast = ciFastPlan.reuse;
  let dispatchedCiFast = false;
  if (reuseBaseCiFast) {
    step("ci-fast", () => `건너뜀 (${ciFastPlan.reason})`);
  } else if (!ciFastPlan.waitForBase) {
    dispatchedCiFast = true;
    step("ci-fast", () => gh(["workflow", "run", "ci-fast.yml", "--ref", "release/next"], { retryTransient: false }) || `디스패치 (${ciFastPlan.reason})`);
  } else {
    step("ci-fast", () => `대기 (${ciFastPlan.reason})`);
  }

  if (e2eNeed.required) {
    step("app-update-e2e-wait", () => waitDispatchedRun("app-update-e2e.yml", pr.headRefOid, 50));
  }

  if (!reuseBaseCiFast && ciFastPlan.waitForBase) {
    const waited = waitForBaseCiFast(repo, pr, 20);
    if (waited.reuse) {
      reuseBaseCiFast = true;
      step("ci-fast-base-wait", () => waited.reason);
    } else {
      dispatchedCiFast = true;
      step("ci-fast-fallback", () => gh(["workflow", "run", "ci-fast.yml", "--ref", "release/next"], { retryTransient: false }) || `디스패치 (${waited.reason})`);
    }
  }

  // merge-pr 가 CI 를 기다리는 동안 누가 hold-release 를 붙일 수 있다. 머지 직전·태그 직전에 다시 본다.
  assertNoHold("merge");
  let mergedViaReuse = false;
  if (reuseBaseCiFast) {
    // app-update-e2e 대기 등 사이에 base ci-fast 가 재실행·취소·실패되지 않았는지 머지 직전에 한 번 더 확인한다.
    const verified = waitForBaseCiFast(repo, pr, 20);
    if (verified.reuse) {
      for (let attempt = 0; attempt < 2 && !mergedViaReuse; attempt += 1) {
        if (attempt > 0) run("sleep", ["3"]);
        const latestMainSha = readRemoteMainSha(repo);
        if (!latestMainSha || latestMainSha !== pr.baseRefOid) break;
        assertNoHold("merge");
        const merged = gh(["pr", "merge", String(pr.number), "--squash", "--match-head-commit", pr.headRefOid], { allowFailure: true, retryTransient: false });
        if (merged !== null) {
          mergedViaReuse = true;
          step("merge", () => `즉시 머지 (#${pr.number}, origin/main ${pr.baseRefOid.slice(0, 9)} ci-fast 초록 재사용)`);
        }
      }
    } else {
      reuseBaseCiFast = false;
      step("ci-fast-recheck", () => `재사용 취소 (${verified.reason})`);
    }
    if (!mergedViaReuse && !dispatchedCiFast) {
      dispatchedCiFast = true;
      step("ci-fast-fallback", () => gh(["workflow", "run", "ci-fast.yml", "--ref", "release/next"], { retryTransient: false }) || "즉시 머지 불가/main 변경 감지 — release/next ci-fast 디스패치");
    }
  }
  if (!mergedViaReuse) {
    step("merge", () => run("node", ["scripts/merge-pr.mjs", String(pr.number), "--timeout-min=60", `--refuse-if-label=${AUTO_RELEASE_RULES.holdLabel}`]));
  }

  assertNoHold("publish");
  step("publish", () => run("node", ["scripts/release-auto.mjs", "--skip-propose"]));
  git(["fetch", "origin", "--tags", "--quiet"], { allowFailure: true });
  const version = JSON.parse(git(["show", "origin/main:package.json"])).version;
  const tag = `v${version}`;
  step("desktop-release", () => gh(["workflow", "run", "desktop-release.yml", "-f", `tag=${tag}`], { allowFailure: true, retryTransient: false }) ?? "디스패치 실패 — 30분 cron 이 집는다");
  return { tag, pr: pr.number, prUrl: pr.url, steps };
}

function buildMainCiFastInput(inputs) {
  if (!inputs.currentMainSha || !inputs.mainChecksEvaluation) return null;
  return { sha: inputs.currentMainSha, ...inputs.mainChecksEvaluation };
}

function evaluateDecision(inputs, ciDiff, now) {
  return decideAutoRelease({
    userCommits: inputs.userCommits,
    shippedAppFiles: inputs.shippedAppFiles,
    sinceTag: inputs.sinceTag,
    ciDiff,
    mainCiFast: buildMainCiFastInput(inputs),
    lastPublishedAt: inputs.lastPublished?.publishedAt ?? null,
    recentReleaseTags: inputs.recentReleaseTags,
    holdPrs: inputs.holdPrs,
    draftTags: inputs.draftTags,
    openReleasePr: inputs.openReleasePr,
    now,
  });
}

function hasActivePrWorkflowRuns(repo, headSha) {
  if (!headSha) return null;
  try {
    for (const workflow of ["ci-fast.yml", "app-update-e2e.yml"]) {
      const runs = ghJson(["api", `repos/${repo}/actions/workflows/${workflow}/runs?head_sha=${headSha}&per_page=10`, "-q", ".workflow_runs"]);
      if (!Array.isArray(runs)) return null;
      if (runs.some((entry) => entry?.status && entry.status !== "completed")) return true;
    }
    return false;
  } catch {
    return null;
  }
}

function resolvePrBaseSha(openReleasePr) {
  const headSha = openReleasePr?.headRefOid;
  if (headSha) {
    git(["fetch", "origin", "release/next", "--quiet"], { allowFailure: true });
    const parentsRaw = git(["rev-list", "--parents", "-n", "1", headSha], { allowFailure: true }) ?? "";
    const parts = parentsRaw.trim().split(/\s+/u).filter(Boolean);
    if (parts.length >= 2) return parts[1];
  }
  return openReleasePr?.baseRefOid ?? null;
}

function tryRecoverStaleReleasePr(repo, inputs, now, { dryRun }) {
  const currentMainSha = inputs.currentMainSha ?? readRemoteMainSha(repo);
  const mainChecksEvaluation = inputs.mainChecksEvaluation ?? (currentMainSha ? readCommitFastChecks(repo, currentMainSha) : null);
  const prBaseSha = resolvePrBaseSha(inputs.openReleasePr);
  const hasActivePrWorkflow = hasActivePrWorkflowRuns(repo, inputs.openReleasePr?.headRefOid ?? null);
  const plan = evaluateStaleAutoReleasePrRecovery({
    openReleasePr: inputs.openReleasePr,
    holdPrs: inputs.holdPrs,
    draftReleases: inputs.draftReleases,
    currentMainSha,
    prBaseSha,
    mainChecksEvaluation,
    hasActivePrWorkflow,
    now,
  });
  if (!plan.recover) return { ...plan, closed: false };
  if (dryRun) return { ...plan, closed: false, dryRun: true };
  assertNoHold("recover-pr");
  const comment = `자동 릴리스 자가 복구: ${plan.reason}.\n이 PR 을 닫고 최신 초록 \`origin/main\`(${plan.mainSha.slice(0, 9)}) 기준으로 릴리스를 다시 진행한다.`;
  const closed = gh(["pr", "close", String(plan.prNumber), "--comment", comment], {
    allowFailure: true,
    retryTransient: true,
  });
  if (closed === null) {
    return { ...plan, closed: false, error: `PR #${plan.prNumber} 자동 닫기 실패` };
  }
  const notifiedIssue = notify(
    repo,
    `열린 자동 릴리스 PR #${plan.prNumber} 자동 정리: ${plan.reason}. 최신 초록 origin/main(${plan.mainSha.slice(0, 9)}) 기준으로 재개한다.`,
    { retryTransient: true },
  );
  return { ...plan, closed: true, notifiedIssue };
}

const args = parseArgs(process.argv.slice(2));
const now = args.now ? new Date(args.now) : new Date();
const repo = repoSlug();
const inputs = gatherInputs(repo, now);
const ciDiff = AUTO_RELEASE_RULES.requireCiFull ? computeCiFullDiff({ repo, tag: inputs.sinceTag }) : null;
let decision = evaluateDecision(inputs, ciDiff, now);
const record = { at: now.toISOString(), dryRun: args.dryRun, repo, decision, inputs: { ...inputs, commits: inputs.commits.length }, ciDiff };
const summary = renderGateSummary({ decision, at: record.at, dryRun: args.dryRun, ciDiff });
console.log(summary);
if (args.summary) appendFileSync(args.summary, summary);

function readDesktopReleaseRuns(repo) {
  try {
    const raw = ghJson(["api", `repos/${repo}/actions/workflows/desktop-release.yml/runs?per_page=15`, "-q", ".workflow_runs"]);
    if (!Array.isArray(raw)) return null;
    return raw.map((entry) => ({
      id: entry.id,
      status: entry.status,
      conclusion: entry.conclusion,
      headSha: entry.head_sha,
      event: entry.event,
      createdAt: entry.created_at,
    }));
  } catch {
    return null;
  }
}

function inspectRunRunnerDisconnect(repo, runId) {
  if (!runId) return false;
  try {
    const jobs = ghJson(["api", `repos/${repo}/actions/runs/${runId}/jobs?per_page=20`, "-q", ".jobs"]);
    if (!Array.isArray(jobs) || jobs.length === 0) return false;
    const failedJobs = jobs.filter((job) => job?.conclusion === "failure");
    if (failedJobs.length === 0) return false;
    for (const job of failedJobs) {
      if (!Array.isArray(job.steps) || job.steps.some((step) => step?.conclusion === "failure")) {
        return false;
      }
      const annotations = ghJson(["api", `repos/${repo}/check-runs/${job.id}/annotations`]);
      if (!isRunnerDisconnectJob(job, annotations)) {
        return false;
      }
    }
    return true;
  } catch {
    return false;
  }
}

function annotateDesktopDisconnectRuns(repo, desktopRuns, draftCreatedMs, maxInspect = 2) {
  if (!Array.isArray(desktopRuns) || desktopRuns.length === 0) return desktopRuns;
  if (desktopRuns.some((run) => run?.status && run.status !== "completed")) return desktopRuns;
  const candidateIds = new Set(
    desktopRuns
      .filter((run) => {
        if (run?.status !== "completed" || run?.conclusion !== "failure") return false;
        if (!Number.isFinite(draftCreatedMs) || !run?.createdAt) return true;
        const createdMs = new Date(run.createdAt).getTime();
        return Number.isFinite(createdMs) && createdMs >= draftCreatedMs - 60_000;
      })
      .sort((a, b) => {
        const timeDiff = new Date(b?.createdAt ?? 0).getTime() - new Date(a?.createdAt ?? 0).getTime();
        if (Number.isFinite(timeDiff) && timeDiff !== 0) return timeDiff;
        return (Number(b?.id) || 0) - (Number(a?.id) || 0);
      })
      .slice(0, maxInspect)
      .map((run) => run.id),
  );
  if (candidateIds.size === 0) return desktopRuns;
  return desktopRuns.map((run) =>
    candidateIds.has(run.id) ? { ...run, runnerDisconnect: inspectRunRunnerDisconnect(repo, run.id) } : run,
  );
}

function readRecoveryHistory(repo, tag, sinceIso) {
  if (!tag) return { attemptedSourceShas: [], attemptedDisconnectRetries: 0 };
  try {
    const issueNumber = findTrackingIssueNumber();
    if (issueNumber === undefined) return { attemptedSourceShas: null, attemptedDisconnectRetries: null };
    if (issueNumber === null) return { attemptedSourceShas: [], attemptedDisconnectRetries: 0 };
    const comments = [];
    const sinceParam = sinceIso ? `&since=${encodeURIComponent(sinceIso)}` : "";
    const maxPages = 50;
    let truncated = false;
    for (let page = 1; page <= maxPages; page += 1) {
      const batch = ghJson([
        "api",
        `repos/${repo}/issues/${issueNumber}/comments?per_page=100&page=${page}${sinceParam}`,
        "-q",
        "[.[] | {author: .user.login, body: .body}]",
      ]);
      if (!Array.isArray(batch)) return { attemptedSourceShas: null, attemptedDisconnectRetries: null };
      comments.push(...batch);
      if (batch.length < 100) break;
      if (page === maxPages) truncated = true;
    }
    if (truncated) return { attemptedSourceShas: null, attemptedDisconnectRetries: null };
    return {
      attemptedSourceShas: [...parseRecoveryAttemptedShas(comments, tag)],
      attemptedDisconnectRetries: parseDisconnectRecoveryAttempts(comments, tag).count,
    };
  } catch {
    return { attemptedSourceShas: null, attemptedDisconnectRetries: null };
  }
}

function tryRecoverDraft(repo, inputs, now, { dryRun }) {
  const currentMainSha = readRemoteMainSha(repo);
  const mainChecksEvaluation = currentMainSha ? readCommitFastChecks(repo, currentMainSha) : null;
  const targetTag = highestReleaseTag(inputs.draftReleases.map((draft) => draft.tag));
  const targetDraft = inputs.draftReleases.find((draft) => draft.tag === targetTag) ?? null;
  const draftCreatedMs = targetDraft?.createdAt ? new Date(targetDraft.createdAt).getTime() : Number.NaN;
  const desktopRuns = annotateDesktopDisconnectRuns(repo, readDesktopReleaseRuns(repo), draftCreatedMs);
  const sinceIso = Number.isFinite(draftCreatedMs)
    ? new Date(draftCreatedMs - 60_000).toISOString()
    : new Date(now.getTime() - 7 * 24 * 3_600_000).toISOString();
  const draftTagCommitSha = targetTag ? git(["rev-list", "-n", "1", targetTag], { allowFailure: true }) : null;
  const { attemptedSourceShas, attemptedDisconnectRetries } = readRecoveryHistory(repo, targetTag, sinceIso);
  const plan = evaluateDraftRecovery({
    draftReleases: inputs.draftReleases,
    holdPrs: inputs.holdPrs,
    currentMainSha,
    draftTagCommitSha,
    mainChecksEvaluation,
    desktopRuns,
    attemptedSourceShas,
    attemptedDisconnectRetries,
    now,
  });
  if (!plan.recover) return { ...plan, dispatched: false };
  if (dryRun) return { ...plan, dispatched: false, dryRun: true };
  assertNoHold("recover");
  const dispatchArgs = ["workflow", "run", "desktop-release.yml", "-f", `tag=${plan.tag}`];
  if (plan.sourceRef) dispatchArgs.push("-f", `source_ref=${plan.sourceRef}`);
  const dispatched = gh(dispatchArgs, {
    allowFailure: true,
    retryTransient: false,
  });
  if (dispatched === null) {
    return { ...plan, dispatched: false, error: "desktop-release 복구 디스패치 실패" };
  }
  // 디스패치 성공 직후, 선택적 요약 파일 기록보다 먼저 복구 마커를 영속 기록한다.
  // 일시적 502/504 에도 마커가 누락되지 않도록 재시도하며(Set 기반 멱등), 실패한 디스패치는 기록하지 않는다.
  const targetLabel = plan.sourceRef ? `source_ref=${plan.sourceRef.slice(0, 9)}` : `${plan.tag} 태그`;
  const marker = plan.disconnectRetry
    ? `<!-- draft-recovery-disconnect tag=${plan.tag} run_id=${plan.failedRunId ?? "unknown"} -->`
    : `<!-- draft-recovery tag=${plan.tag} source_ref=${plan.sourceRef} -->`;
  const notifiedIssue = notify(
    repo,
    `${plan.tag} 초안 자동 복구: ${plan.reason}. desktop-release 를 ${targetLabel} 로 다시 실행한다.\n${marker}`,
    { retryTransient: true },
  );
  return { ...plan, dispatched: true, notifiedIssue };
}

let exitCode = 0;
if (!decision.release && inputs.openReleasePr && inputs.holdPrs.length === 0 && inputs.draftReleases.length === 0) {
  try {
    const prRecovery = tryRecoverStaleReleasePr(repo, inputs, now, { dryRun: args.dryRun });
    record.prRecovery = prRecovery;
    if (prRecovery.notifiedIssue) record.notifiedIssue = prRecovery.notifiedIssue;
    const note = prRecovery.closed
      ? `\n열린 자동 PR 복구: #${prRecovery.prNumber} 닫기 완료 (${prRecovery.reason})\n`
      : `\n열린 자동 PR 복구 판정: ${prRecovery.recover ? "건조 실행(닫기 생략)" : "대기/생략"} (${prRecovery.reason})\n`;
    console.log(note.trim());
    if (args.summary) appendFileSync(args.summary, note);
    if (prRecovery.closed) {
      inputs.openReleasePr = null;
      decision = evaluateDecision(inputs, ciDiff, now);
      record.decision = decision;
      const reSummary = renderGateSummary({ decision, at: record.at, dryRun: args.dryRun, ciDiff });
      console.log(reSummary);
      if (args.summary) appendFileSync(args.summary, `\n${reSummary}`);
    }
  } catch (error) {
    console.error(`[release-scheduled] 열린 자동 PR 복구 확인 실패: ${error.message}`);
  }
}

if (decision.release && !args.dryRun) {
  try {
    record.result = execute(repo, decision, inputs, now);
    if (record.result?.skipped) {
      const skipNote = `\n발행 보류: ${record.result.reason}\n`;
      console.log(skipNote.trim());
      if (args.summary) appendFileSync(args.summary, skipNote);
    } else {
      const gateNote = ciDiff
        ? `ci-full 새 실패 0 (판 ${ciDiff.candidate?.id} 대 ${ciDiff.baseline?.id})`
        : "ci-fast 통과 (PR ci-related-tests·밤 ci-full 분리)";
      const landingNote = record.result.directMain
        ? "origin/main 직접 푸시(ci-fast 초록 재사용 · 봇 PR 생략)"
        : `PR #${record.result.pr} 머지`;
      record.notifiedIssue = notify(repo, `${record.result.tag} 자동 릴리스: ${landingNote}, 태그·초안 생성, desktop-release 가 산출물 검증 뒤 발행한다. 사용자 체감 변경 ${inputs.userCommits.length}개, ${gateNote}.`);
    }
  } catch (error) {
    record.error = error.message;
    record.notifiedIssue = notify(repo, `자동 릴리스가 도중에 멈춤: ${error.message}\n열린 release/next PR 이 있으면 다음 초록 origin/main 에서 자동 정리·재개된다(수동 중단 시 hold-release 라벨).`);
    exitCode = 1;
  }
} else if (!decision.release && inputs.draftReleases.length > 0 && inputs.holdPrs.length === 0) {
  try {
    const recovery = tryRecoverDraft(repo, inputs, now, { dryRun: args.dryRun });
    record.draftRecovery = recovery;
    if (recovery.notifiedIssue) record.notifiedIssue = recovery.notifiedIssue;
    const targetLabel = recovery.sourceRef ? `source_ref=${recovery.sourceRef.slice(0, 9)}` : `${recovery.tag} 태그`;
    const note = recovery.dispatched
      ? `\n초안 자동 복구: ${recovery.tag} → desktop-release 디스패치 (${targetLabel}, ${recovery.reason})\n`
      : `\n초안 복구 판정: ${recovery.recover ? "건조 실행(디스패치 생략)" : "대기/생략"} (${recovery.reason})\n`;
    console.log(note.trim());
    if (args.summary) appendFileSync(args.summary, note);
  } catch (error) {
    console.error(`[release-scheduled] 초안 복구 확인 실패: ${error.message}`);
  }
}
if (args.json) writeFileSync(args.json, `${JSON.stringify(record, null, 2)}\n`);
process.exit(exitCode);
