#!/usr/bin/env node
// PR 머지 도우미 — ci-fast 가 그 PR 의 **현재 머리 커밋**에서 초록일 때만 `gh pr merge` 한다.
//
// 왜 (2026-10-25): 에이전트가 `gh pr merge` 를 바로 불러서, 체크가 끝나기 전(또는 체크가 아예 없을 때)에
// 빨간 코드가 main 에 들어왔다. 실측: run 40185571034 — #3464 의 TS18048 이 머지 뒤 main 의 ci-fast 에서야 잡혔고,
// 그 뒤 머지된 PR 들도 같은 빨간 main 위에 쌓였다. 저장소에 브랜치 보호가 없어서 GitHub 가 대신 막아 주지 않는다.
//
// 쓰는 법:
//   node scripts/merge-pr.mjs <PR 번호> [--squash|--merge|--rebase] [--delete-branch] [--timeout-min=40]
//   기본은 --squash. 나머지 인자는 고르지 않는다 — 이 도우미가 할 일은 「기다렸다가 머지」 하나다.
//
// 판정:
//   - PR 머리 sha 의 `fast`·`fast-static`·`fast-parity (k/N)` 전 N개 샤드를 찾는다(100건 넘는 check-runs 도 페이지 끝까지 읽는다).
//   - 같은 커밋에 구 샤드(예: 1/2·2/2)와 신 샤드(예: 1/1)가 섞이면 가장 최근 샤드 묶음만 판정한다.
//   - 없으면 기다린다(푸시 직후엔 아직 안 생겼을 수 있다). 시간 안에 안 생기면 실패한다 — 체크 없음은 통과가 아니다.
//   - failure·cancelled·timed_out 이거나 mergeable=CONFLICTING 이면 즉시 실패(exit 1). UNKNOWN 에서는 실패하지 않는다.
//   - 전부 success 면 `gh pr merge --match-head-commit <sha>` 로 머지한다.
//   - 동시 머지 경합("Base branch was modified" · mergeable=UNKNOWN · 5xx/네트워크 일시 오류)이면 HEAD SHA 를 다시 확인하고 최대 3회 짧게 재시도한다.
//   - 그 사이 머리가 바뀌었으면(새 푸시) 처음부터 새 커밋의 ci-fast 를 기다린다.
//
// 이 스크립트는 테스트를 돌리지 않는다. GitHub API 만 읽는다.
import { execFileSync } from "node:child_process";
import { pathToFileURL } from "node:url";

// 2026-11-19 실측(run 44531254883, 44533700673, 44536145289): 4초짜리 집계 잡이
// 선행 잡 완료 뒤 러너를 101~733초 기다렸다. `fast` 는 빌드에 쓰고, 도우미가 패리티까지 직접 판정한다.
const REQUIRED_CHECKS = ["fast", "fast-static"];
const PARITY_PREFIX = "fast-parity (";
const DEFAULT_MAX_MERGE_ATTEMPTS = 3;
const DEFAULT_MERGE_BACKOFF_BASE_MS = 3_000;
const DEFAULT_MAX_CONSECUTIVE_POLL_ERRORS = 5;
const DEFAULT_CHECK_RUNS_PER_PAGE = 100;
const DEFAULT_CHECK_RUNS_MAX_PAGES = 10;

const TRANSIENT_GH_ERROR_PATTERN =
  /\b(?:HTTP\s*50[0234]|status\s+code:\s*50[0234]|50[0234]\s+(?:Internal Server Error|Bad Gateway|Service Unavailable|Gateway Timeout)|Internal Server Error|Bad Gateway|Service Unavailable|Gateway Timeout|ECONNRESET|ETIMEDOUT|TLS handshake timeout|unexpected EOF|connection reset by peer|i\/o timeout)\b|Something went wrong while executing your query/iu;

const TRANSIENT_MERGE_RACE_PATTERN =
  /base branch was modified|try the merge again|mergeability(?:\s+is)?\s+unknown|merge state(?:\s+is)?\s+unknown/iu;

const UNKNOWN_MERGEABLE_ERROR_PATTERN =
  /not mergeable|cannot be merged|mergeability|merge state/iu;

// 적응형 폴링 간격: ci-fast 대부분이 끝나는 첫 3분은 5초(완료 뒤 평균 대기 10초 → 2.5초),
// 3~10분은 8초, 10분 이후는 12초로 늘려 60분 대기에서도 API 호출을 338회(GITHUB_TOKEN 1,000/h 한도의 34%) 안으로 묶는다.
export function pollIntervalMs(elapsedMs) {
  if (elapsedMs < 180_000) return 5_000;
  if (elapsedMs < 600_000) return 8_000;
  return 12_000;
}

export function isTransientGhError(text) {
  return typeof text === "string" && TRANSIENT_GH_ERROR_PATTERN.test(text);
}

/**
 * 동시 머지 경합("Base branch was modified", mergeable=UNKNOWN 상태에서 mergeability 미계산, GitHub 5xx/네트워크 오류)인지 판정한다.
 * mergeable=CONFLICTING 이 확인된 경우에는 절대 재시도하지 않는다.
 */
export function isTransientMergeError(errorText, mergeable = null, { previousMergeable = null } = {}) {
  if (mergeable === "CONFLICTING") return false;
  if (typeof errorText !== "string" || !errorText.trim()) return false;
  if (isTransientGhError(errorText)) return true;
  if (TRANSIENT_MERGE_RACE_PATTERN.test(errorText)) return true;
  if ((mergeable === "UNKNOWN" || previousMergeable === "UNKNOWN") && UNKNOWN_MERGEABLE_ERROR_PATTERN.test(errorText)) {
    return true;
  }
  return false;
}

function usage(message) {
  if (message) process.stderr.write(`merge-pr: ${message}\n`);
  process.stderr.write("쓰는 법: node scripts/merge-pr.mjs <PR 번호> [--squash|--merge|--rebase] [--delete-branch] [--timeout-min=40] [--refuse-if-label=<라벨>]\n");
  process.exit(2);
}

export function parseArgs(argv) {
  const options = { pr: undefined, method: "--squash", deleteBranch: false, timeoutMin: 40, refuseIfLabel: null, help: false };
  for (const arg of argv) {
    if (/^\d+$/.test(arg)) options.pr = arg;
    else if (arg === "--squash" || arg === "--merge" || arg === "--rebase") options.method = arg;
    else if (arg === "--delete-branch" || arg === "-d") options.deleteBranch = true;
    else if (arg.startsWith("--timeout-min=")) {
      const value = Number(arg.slice("--timeout-min=".length));
      if (!Number.isFinite(value) || value <= 0) throw new Error(`잘못된 --timeout-min: ${arg}`);
      options.timeoutMin = value;
    } else if (arg.startsWith("--refuse-if-label=")) {
      // 자동 릴리스(release-scheduled.mjs)가 쓴다: CI 를 기다리는 동안 어느 열린 PR 에든 이 라벨이 붙으면 머지하지 않는다.
      const label = arg.slice("--refuse-if-label=".length);
      if (!label) throw new Error(`잘못된 ${arg}`);
      options.refuseIfLabel = label;
    } else if (arg === "-h" || arg === "--help") {
      options.help = true;
      return options;
    } else {
      throw new Error(`모르는 인자: ${arg}`);
    }
  }
  if (!options.pr) throw new Error("PR 번호가 없다");
  return options;
}

function errorDetail(error) {
  const stderr = error?.stderr ? String(error.stderr).trim() : "";
  const stdout = error?.stdout ? String(error.stdout).trim() : "";
  const message = error?.message ? String(error.message).trim() : String(error ?? "");
  return [stderr, stdout].filter(Boolean).join("\n") || message;
}

function gh(args) {
  return execFileSync("gh", args, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
}

function repoSlug() {
  return gh(["repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"]).trim();
}

function prState(pr) {
  const raw = gh(["pr", "view", pr, "--json", "state,headRefOid,isDraft,mergeable,url"]);
  return JSON.parse(raw);
}

/**
 * GitHub check-runs API 를 페이지 끝까지 읽는다.
 * ci-related-tests(12~24조각)·ci-full(24조각)·재실행이 겹쳐 100건을 넘겨도 최신 ci-fast 체크가 잘리지 않게 한다.
 */
export function fetchAllCheckRuns(
  fetchPage,
  { perPage = DEFAULT_CHECK_RUNS_PER_PAGE, maxPages = DEFAULT_CHECK_RUNS_MAX_PAGES } = {},
) {
  const all = [];
  for (let page = 1; page <= maxPages; page += 1) {
    const payload = fetchPage(page, perPage);
    const batch = Array.isArray(payload) ? payload : payload?.check_runs;
    const totalCount = Array.isArray(payload) ? null : payload?.total_count;
    if (!Array.isArray(batch) || batch.length === 0) break;
    all.push(...batch);
    if (batch.length < perPage) break;
    if (Number.isFinite(totalCount) && all.length >= totalCount) break;
  }
  return all;
}

function fastCheckRuns(repo, sha) {
  return fetchAllCheckRuns((page, perPage) => {
    const raw = gh(["api", `repos/${repo}/commits/${sha}/check-runs?per_page=${perPage}&page=${page}`]);
    return JSON.parse(raw || "{}");
  });
}

function compareCheckRunRecency(a, b) {
  const aId = a?.id;
  const bId = b?.id;
  if (typeof aId === "number" && Number.isFinite(aId) && typeof bId === "number" && Number.isFinite(bId) && aId !== bId) {
    return aId - bId;
  }
  const byStart = String(a?.started_at ?? "").localeCompare(String(b?.started_at ?? ""));
  if (byStart !== 0) return byStart;
  return String(a?.completed_at ?? "").localeCompare(String(b?.completed_at ?? ""));
}

export function evaluateFastChecks(runs) {
  const list = Array.isArray(runs) ? runs : [];
  // 같은 sha 에 push·pull_request·재실행 여러 판이 있을 수 있다. 체크 이름마다 가장 최근 것만 본다.
  const requiredLatest = new Map();
  const parityLatest = new Map();
  const relevant = list.filter((run) => typeof run?.name === "string" && (REQUIRED_CHECKS.includes(run.name) || run.name.startsWith(PARITY_PREFIX)));
  for (const run of relevant.sort(compareCheckRunRecency)) {
    if (REQUIRED_CHECKS.includes(run.name)) requiredLatest.set(run.name, run);
    else parityLatest.set(run.name, run);
  }

  const missing = REQUIRED_CHECKS.filter((name) => !requiredLatest.has(name));
  const invalidParity = [];
  const parityGroups = new Map();
  for (const [name, run] of parityLatest) {
    const shard = /^([1-9]\d*)\/([1-9]\d*)\)$/.exec(name.slice(PARITY_PREFIX.length));
    const index = Number(shard?.[1]);
    const total = Number(shard?.[2]);
    if (!shard || !Number.isSafeInteger(total) || index > total) {
      invalidParity.push(name);
      missing.push(`fast-parity (잘못된 샤드 이름: ${name})`);
      continue;
    }
    let group = parityGroups.get(total);
    if (!group) {
      group = new Map();
      parityGroups.set(total, group);
    }
    group.set(index, run);
  }

  // 샤드 수 전환기(예: 구 1/2·2/2 → 신 1/1)에 같은 커밋에 두 샤드 묶음이 공존할 수 있다.
  // 가장 최근 실행이 속한 샤드 묶음 하나만 판정해 구 샤드의 미등록·실패가 새 샤드를 막지 않게 한다.
  let activeParity = null;
  if (!parityGroups.size) {
    if (!invalidParity.length) missing.push("fast-parity");
  } else {
    const candidates = [...parityGroups.entries()].map(([total, shards]) => {
      let latestRun = null;
      for (const run of shards.values()) {
        if (!latestRun || compareCheckRunRecency(latestRun, run) < 0) latestRun = run;
      }
      return { total, shards, latestRun, complete: shards.size === total };
    });
    candidates.sort((a, b) => {
      const byRecency = compareCheckRunRecency(a.latestRun, b.latestRun);
      if (byRecency !== 0) return byRecency;
      if (a.complete !== b.complete) return a.complete ? 1 : -1;
      return a.total - b.total;
    });
    activeParity = candidates.at(-1);
    if (activeParity.shards.size !== activeParity.total) {
      missing.push(`fast-parity (${activeParity.shards.size}/${activeParity.total} 확인됨)`);
    }
  }

  const checks = [...requiredLatest.values(), ...(activeParity ? activeParity.shards.values() : [])];
  const pending = checks.filter((run) => run.status !== "completed");
  const failed = checks.filter((run) => run.status === "completed" && run.conclusion !== "success");
  return { missing, pending, failed };
}

function defaultMergePr(pr, method, sha, deleteBranch) {
  const args = ["pr", "merge", pr, method, "--match-head-commit", sha];
  if (deleteBranch) args.push("--delete-branch");
  try {
    const out = execFileSync("gh", args, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
    return { ok: true, stdout: out ?? "", stderr: "" };
  } catch (error) {
    return {
      ok: false,
      stdout: error?.stdout ? String(error.stdout) : "",
      stderr: error?.stderr ? String(error.stderr) : "",
      message: error?.message ? String(error.message) : String(error ?? ""),
    };
  }
}

const defaultSleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function formatConflictMessage(pr, sha) {
  return (
    `merge-pr: PR #${pr} 에 머지 충돌이 있다 (mergeable=CONFLICTING, ${sha.slice(0, 10)}). 머지하지 않는다.\n` +
    "  main 을 병합하거나 리베이스해 충돌을 해결하고 푸시한 뒤 이 명령을 다시 부른다.\n"
  );
}

function formatDraftMessage(pr) {
  return `merge-pr: PR #${pr} 는 초안이다. \`gh pr ready ${pr}\` 로 준비 상태로 바꾼 뒤 다시 부른다.\n`;
}

export async function runMergePr(options, deps = {}) {
  const getRepoSlug = deps.repoSlug ?? repoSlug;
  const getPrState = deps.prState ?? prState;
  const getFastCheckRuns = deps.fastCheckRuns ?? fastCheckRuns;
  const listOpenPrsWithLabel =
    deps.listOpenPrsWithLabel ??
    ((label) => JSON.parse(gh(["pr", "list", "--state", "open", "--label", label, "--json", "number"]) || "[]"));
  const mergePr = deps.mergePr ?? defaultMergePr;
  const sleep = deps.sleep ?? defaultSleep;
  const now = deps.now ?? (() => Date.now());
  const writeOut = deps.stdout ?? ((text) => process.stdout.write(text));
  const writeErr = deps.stderr ?? ((text) => process.stderr.write(text));
  const maxMergeAttempts = deps.maxMergeAttempts ?? DEFAULT_MAX_MERGE_ATTEMPTS;
  const mergeBackoffBaseMs = deps.mergeBackoffBaseMs ?? DEFAULT_MERGE_BACKOFF_BASE_MS;
  const maxConsecutivePollErrors = deps.maxConsecutivePollErrors ?? DEFAULT_MAX_CONSECUTIVE_POLL_ERRORS;

  const startedAt = now();
  const repo = getRepoSlug();
  let pollStartedAt = startedAt;
  let lastSha = null;
  const deadline = startedAt + options.timeoutMin * 60_000;
  let lastNote = "";
  let consecutivePollErrors = 0;

  const note = (text) => {
    if (text !== lastNote) writeOut(`merge-pr #${options.pr}: ${text}\n`);
    lastNote = text;
  };

  for (;;) {
    let state;
    let runs;
    try {
      state = getPrState(options.pr);
      if (state.state !== "OPEN") {
        writeErr(`merge-pr: PR #${options.pr} 는 ${state.state} 상태다. 머지하지 않는다.\n`);
        return { ok: false, reason: "not-open", state: state.state };
      }
      if (state.isDraft) {
        writeErr(formatDraftMessage(options.pr));
        return { ok: false, reason: "draft" };
      }
      const sha = state.headRefOid;
      if (state.mergeable === "CONFLICTING") {
        writeErr(formatConflictMessage(options.pr, sha));
        return { ok: false, reason: "conflicting", sha };
      }
      if (lastSha !== null && lastSha !== sha) pollStartedAt = now();
      lastSha = sha;
      runs = getFastCheckRuns(repo, sha);
      consecutivePollErrors = 0;
    } catch (error) {
      const detail = errorDetail(error);
      consecutivePollErrors += 1;
      const current = now();
      if (isTransientGhError(detail) && consecutivePollErrors < maxConsecutivePollErrors && current <= deadline) {
        note(`GitHub API 일시 오류(${consecutivePollErrors}/${maxConsecutivePollErrors}) — 다음 주기에 다시 확인한다.`);
        const waitMs = Math.min(pollIntervalMs(current - pollStartedAt), Math.max(0, deadline - current));
        await sleep(waitMs);
        continue;
      }
      throw error;
    }

    const sha = state.headRefOid;
    const { missing, pending, failed } = evaluateFastChecks(runs);

    if (failed.length) {
      writeErr(
        `merge-pr: ${sha.slice(0, 10)} ci-fast ${failed.map((r) => `${r.name}=${r.conclusion}`).join(" ")}. 머지하지 않는다.\n` +
          failed.map((r) => `  로그: gh run view --job ${r.id} --log-failed   (${r.html_url})`).join("\n") +
          "\n  고쳐서 푸시한 뒤 이 명령을 다시 부른다.\n",
      );
      return { ok: false, reason: "checks-failed", sha, failed };
    }
    if (missing.length) {
      note(`${sha.slice(0, 10)} 에 ci-fast 체크가 아직 없다 (${missing.join(", ")}). 기다린다.`);
    } else if (pending.length) {
      note(`${sha.slice(0, 10)} ci-fast ${pending.map((r) => `${r.name}:${r.status}`).join(" ")} — 기다린다. ${pending[0].html_url}`);
    } else {
      let headChanged = false;
      let currentMergeable = state.mergeable ?? null;
      for (let attempt = 1; attempt <= maxMergeAttempts; attempt += 1) {
        if (attempt > 1) {
          let pre;
          try {
            pre = getPrState(options.pr);
          } catch (error) {
            const detail = errorDetail(error);
            if (isTransientGhError(detail) && attempt < maxMergeAttempts) {
              const delayMs = mergeBackoffBaseMs * attempt;
              note(`머지 재시도 전 상태 조회 일시 오류(${attempt}/${maxMergeAttempts}). ${Math.ceil(delayMs / 1000)}초 뒤 재시도한다.`);
              await sleep(delayMs);
              continue;
            }
            throw error;
          }
          if (pre.state === "MERGED" && pre.headRefOid === sha) {
            writeOut(`merge-pr #${options.pr}: 머지됨 (${sha.slice(0, 10)}).\n`);
            return { ok: true, sha, attempts: attempt - 1 };
          }
          if (pre.state !== "OPEN") {
            writeErr(`merge-pr: PR #${options.pr} 는 ${pre.state} 상태다. 머지하지 않는다.\n`);
            return { ok: false, reason: "not-open", state: pre.state };
          }
          if (pre.isDraft) {
            writeErr(formatDraftMessage(options.pr));
            return { ok: false, reason: "draft" };
          }
          if (pre.headRefOid !== sha) {
            note(`머리가 ${pre.headRefOid.slice(0, 10)} 로 바뀌었다. 새 커밋의 ci-fast 를 기다린다.`);
            pollStartedAt = now();
            lastSha = pre.headRefOid;
            headChanged = true;
            break;
          }
          if (pre.mergeable === "CONFLICTING") {
            writeErr(formatConflictMessage(options.pr, sha));
            return { ok: false, reason: "conflicting", sha };
          }
          currentMergeable = pre.mergeable ?? null;
        }

        if (options.refuseIfLabel) {
          const held = listOpenPrsWithLabel(options.refuseIfLabel) || [];
          if (held.length) {
            writeErr(`merge-pr: 열린 PR ${held.map((pr) => `#${pr.number}`).join(", ")} 에 ${options.refuseIfLabel} 라벨이 있다. 머지하지 않는다.\n`);
            return { ok: false, reason: "refused-label", label: options.refuseIfLabel };
          }
        }

        if (attempt === 1) {
          note(`${sha.slice(0, 10)} ci-fast 초록 (${REQUIRED_CHECKS.join(", ")}, fast-parity). 머지한다.`);
        }
        const result = mergePr(options.pr, options.method, sha, options.deleteBranch);
        if (result.ok) {
          if (result.stdout) writeOut(result.stdout.endsWith("\n") ? result.stdout : `${result.stdout}\n`);
          writeOut(`merge-pr #${options.pr}: 머지됨 (${sha.slice(0, 10)}).\n`);
          return { ok: true, sha, attempts: attempt };
        }

        const errText = [result.stderr, result.stdout, result.message].filter((part) => typeof part === "string" && part.trim()).join("\n").trim();
        let after = null;
        try {
          after = getPrState(options.pr);
        } catch {
          after = null;
        }
        if (after?.state === "MERGED" && after.headRefOid === sha) {
          writeOut(`merge-pr #${options.pr}: 머지됨 (${sha.slice(0, 10)}).\n`);
          return { ok: true, sha, attempts: attempt };
        }
        if (after && after.state !== "OPEN") {
          writeErr(`merge-pr: PR #${options.pr} 는 ${after.state} 상태다. 머지하지 않는다.\n`);
          return { ok: false, reason: "not-open", state: after.state };
        }
        if (after?.isDraft) {
          writeErr(formatDraftMessage(options.pr));
          return { ok: false, reason: "draft" };
        }
        if (after?.headRefOid && after.headRefOid !== sha) {
          note(`머리가 ${after.headRefOid.slice(0, 10)} 로 바뀌었다. 새 커밋의 ci-fast 를 기다린다.`);
          pollStartedAt = now();
          lastSha = after.headRefOid;
          headChanged = true;
          break;
        }
        if (after?.mergeable === "CONFLICTING") {
          writeErr(formatConflictMessage(options.pr, sha));
          return { ok: false, reason: "conflicting", sha };
        }

        const afterMergeable = after?.mergeable ?? null;
        if (attempt < maxMergeAttempts && isTransientMergeError(errText, afterMergeable, { previousMergeable: currentMergeable })) {
          const delayMs = mergeBackoffBaseMs * attempt;
          note(`머지 일시 실패(${attempt}/${maxMergeAttempts}, mergeable=${afterMergeable ?? "?"}). ${Math.ceil(delayMs / 1000)}초 뒤 HEAD 확인 후 재시도한다.`);
          currentMergeable = afterMergeable ?? currentMergeable;
          await sleep(delayMs);
          continue;
        }

        if (errText) writeErr(`${errText}\n`);
        writeErr(
          attempt > 1
            ? `merge-pr: gh pr merge 가 ${attempt}회 시도 후에도 실패했다. 위 메시지를 보고 고친다.\n`
            : "merge-pr: gh pr merge 가 실패했다(충돌·권한 등). 위 메시지를 보고 고친다.\n",
        );
        return { ok: false, reason: "merge-failed", sha, attempts: attempt, error: errText };
      }

      if (headChanged) continue;
    }

    const current = now();
    if (current > deadline) {
      writeErr(`merge-pr: ${options.timeoutMin}분 안에 ci-fast 가 끝나지 않았다. 머지하지 않는다.\n`);
      return { ok: false, reason: "timeout", sha };
    }
    const waitMs = Math.min(pollIntervalMs(current - pollStartedAt), Math.max(0, deadline - current));
    await sleep(waitMs);
  }
}

async function main() {
  let options;
  try {
    options = parseArgs(process.argv.slice(2));
  } catch (error) {
    usage(error?.message || String(error));
  }
  if (options.help) usage();
  const result = await runMergePr(options);
  if (!result.ok) process.exit(1);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch((error) => {
    process.stderr.write(`merge-pr: ${errorDetail(error)}\n`);
    process.exit(1);
  });
}
