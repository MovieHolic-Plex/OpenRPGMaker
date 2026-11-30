import assert from "node:assert/strict";
import { describe, test } from "node:test";
import {
  evaluateFastChecks,
  fetchAllCheckRuns,
  isTransientGhError,
  isTransientMergeError,
  parseArgs,
  pollIntervalMs,
  runMergePr,
} from "./merge-pr.mjs";

const SHA_A = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
const SHA_B = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb";

function greenRuns(parityNames = ["fast-parity (1/1)"], startId = 100) {
  let id = startId;
  return [
    { id: id++, name: "fast", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:00Z", html_url: "https://example.test/fast" },
    { id: id++, name: "fast-static", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:01Z", html_url: "https://example.test/static" },
    ...parityNames.map((name, i) => ({
      id: id++,
      name,
      status: "completed",
      conclusion: "success",
      started_at: `2026-11-30T10:00:0${i + 2}Z`,
      html_url: `https://example.test/parity-${i + 1}`,
    })),
  ];
}

function makeHarness(overrides = {}) {
  const outs = [];
  const errs = [];
  const sleeps = [];
  let clock = 1_700_000_000_000;
  const deps = {
    repoSlug: () => "MovieHolic-Plex/OpenRPGMaker",
    prState: () => ({ state: "OPEN", headRefOid: SHA_A, isDraft: false, mergeable: "MERGEABLE", url: "https://example.test/pr/1" }),
    fastCheckRuns: () => greenRuns(),
    listOpenPrsWithLabel: () => [],
    mergePr: () => ({ ok: true, stdout: "", stderr: "" }),
    sleep: async (ms) => {
      sleeps.push(ms);
      clock += ms;
    },
    now: () => clock,
    stdout: (text) => outs.push(text),
    stderr: (text) => errs.push(text),
    maxMergeAttempts: 3,
    mergeBackoffBaseMs: 3_000,
    ...overrides,
  };
  return { deps, outs, errs, sleeps, getStdout: () => outs.join(""), getStderr: () => errs.join("") };
}

describe("parseArgs & pollIntervalMs", () => {
  test("parses default and explicit CLI flags", () => {
    assert.deepEqual(parseArgs(["5612"]), {
      pr: "5612",
      method: "--squash",
      deleteBranch: false,
      timeoutMin: 40,
      refuseIfLabel: null,
      help: false,
    });
    assert.deepEqual(parseArgs(["5612", "--rebase", "-d", "--timeout-min=60", "--refuse-if-label=hold-release"]), {
      pr: "5612",
      method: "--rebase",
      deleteBranch: true,
      timeoutMin: 60,
      refuseIfLabel: "hold-release",
      help: false,
    });
    assert.equal(parseArgs(["--help"]).help, true);
    assert.throws(() => parseArgs([]), /PR 번호가 없다/);
    assert.throws(() => parseArgs(["5612", "--timeout-min=0"]), /잘못된 --timeout-min/);
    assert.throws(() => parseArgs(["5612", "--refuse-if-label="]), /잘못된 --refuse-if-label=/);
    assert.throws(() => parseArgs(["5612", "--unknown"]), /모르는 인자/);
  });

  test("pollIntervalMs scales adaptively", () => {
    assert.equal(pollIntervalMs(0), 5_000);
    assert.equal(pollIntervalMs(179_999), 5_000);
    assert.equal(pollIntervalMs(180_000), 8_000);
    assert.equal(pollIntervalMs(599_999), 8_000);
    assert.equal(pollIntervalMs(600_000), 12_000);
  });
});

describe("isTransientGhError & isTransientMergeError", () => {
  test("classifies transient GitHub 5xx / network errors", () => {
    assert.equal(isTransientGhError("gh: HTTP 504 Gateway Timeout"), true);
    assert.equal(isTransientGhError("502 Bad Gateway"), true);
    assert.equal(isTransientGhError("Post https://api.github.com/graphql: read tcp: ECONNRESET"), true);
    assert.equal(isTransientGhError("GraphQL: Something went wrong while executing your query"), true);
    assert.equal(isTransientGhError("HTTP 403 Resource not accessible by integration"), false);
  });

  test("classifies concurrent merge races as transient and confirmed conflicts as permanent", () => {
    assert.equal(isTransientMergeError("GraphQL: Base branch was modified. Review and try the merge again.", "MERGEABLE"), true);
    assert.equal(isTransientMergeError("GraphQL: Base branch was modified. Review and try the merge again.", "UNKNOWN"), true);
    assert.equal(isTransientMergeError("Pull Request is not mergeable", "UNKNOWN"), true);
    assert.equal(isTransientMergeError("Mergeability is unknown", "UNKNOWN"), true);
    assert.equal(isTransientMergeError("HTTP 502 Bad Gateway", "MERGEABLE"), true);

    // Confirmed CONFLICTING must NEVER be retried regardless of error text
    assert.equal(isTransientMergeError("GraphQL: Base branch was modified. Review and try the merge again.", "CONFLICTING"), false);
    assert.equal(isTransientMergeError("Pull Request is not mergeable", "CONFLICTING"), false);
    assert.equal(isTransientMergeError("HTTP 502 Bad Gateway", "CONFLICTING"), false);

    // Non-transient permission / branch protection / unknown failure when MERGEABLE
    assert.equal(isTransientMergeError("Pull Request is not mergeable", "MERGEABLE"), false);
    assert.equal(isTransientMergeError("Resource not accessible by integration", "MERGEABLE"), false);
    // Transient UNKNOWN -> MERGEABLE transition during merge call
    assert.equal(isTransientMergeError("Pull Request is not mergeable", "MERGEABLE", { previousMergeable: "UNKNOWN" }), true);
    // Still permanent if transitioned UNKNOWN -> CONFLICTING
    assert.equal(isTransientMergeError("Pull Request is not mergeable", "CONFLICTING", { previousMergeable: "UNKNOWN" }), false);
  });
});

describe("fetchAllCheckRuns pagination", () => {
  test("reads across multiple pages when a commit has >100 check runs", () => {
    const page1 = Array.from({ length: 100 }, (_, i) => ({ id: i + 1, name: `related-tests (${i + 1})` }));
    const page2 = [
      { id: 101, name: "fast", status: "completed", conclusion: "success" },
      { id: 102, name: "fast-static", status: "completed", conclusion: "success" },
      { id: 103, name: "fast-parity (1/1)", status: "completed", conclusion: "success" },
    ];
    const requestedPages = [];
    const all = fetchAllCheckRuns((page, perPage) => {
      requestedPages.push([page, perPage]);
      if (page === 1) return { total_count: 103, check_runs: page1 };
      if (page === 2) return { total_count: 103, check_runs: page2 };
      throw new Error("should not request page 3");
    });
    assert.equal(all.length, 103);
    assert.deepEqual(requestedPages, [[1, 100], [2, 100]]);
    const evalResult = evaluateFastChecks(all);
    assert.deepEqual(evalResult, { missing: [], pending: [], failed: [] });
  });

  test("stops on exact total_count boundary without extra API call", () => {
    const page1 = Array.from({ length: 100 }, (_, i) => ({ id: i + 1, name: `job-${i}` }));
    let calls = 0;
    const all = fetchAllCheckRuns(() => {
      calls += 1;
      return { total_count: 100, check_runs: page1 };
    });
    assert.equal(all.length, 100);
    assert.equal(calls, 1);
  });
});

describe("evaluateFastChecks", () => {
  test("passes when required checks and single 1/1 parity shard succeed", () => {
    const res = evaluateFastChecks(greenRuns(["fast-parity (1/1)"]));
    assert.deepEqual(res, { missing: [], pending: [], failed: [] });
  });

  test("passes when required checks and 2/2 parity shards succeed", () => {
    const res = evaluateFastChecks(greenRuns(["fast-parity (1/2)", "fast-parity (2/2)"]));
    assert.deepEqual(res, { missing: [], pending: [], failed: [] });
  });

  test("handles shard-count transition (old 1/2+2/2 failed/incomplete -> new 1/1 green) without false hang or failure", () => {
    const runs = [
      { id: 10, name: "fast", status: "completed", conclusion: "failure", started_at: "2026-11-30T10:00:00Z" },
      { id: 11, name: "fast-static", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:00Z" },
      // Old run only registered 1/2 and cancelled (2/2 never created)
      { id: 12, name: "fast-parity (1/2)", status: "completed", conclusion: "cancelled", started_at: "2026-11-30T10:00:01Z" },
      // Newer rerun after 1/1 migration
      { id: 20, name: "fast", status: "completed", conclusion: "success", started_at: "2026-11-30T10:05:00Z" },
      { id: 21, name: "fast-static", status: "completed", conclusion: "success", started_at: "2026-11-30T10:05:00Z" },
      { id: 22, name: "fast-parity (1/1)", status: "completed", conclusion: "success", started_at: "2026-11-30T10:05:01Z" },
    ];
    const res = evaluateFastChecks(runs);
    assert.deepEqual(res, { missing: [], pending: [], failed: [] });
  });

  test("handles shard-count transition (old complete 1/2+2/2 failed -> new 1/1 pending) by waiting on 1/1", () => {
    const runs = [
      { id: 10, name: "fast", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:00Z" },
      { id: 11, name: "fast-static", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:00Z" },
      { id: 12, name: "fast-parity (1/2)", status: "completed", conclusion: "failure", started_at: "2026-11-30T10:00:01Z" },
      { id: 13, name: "fast-parity (2/2)", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:02Z" },
      { id: 25, name: "fast-parity (1/1)", status: "in_progress", conclusion: null, started_at: "2026-11-30T10:05:00Z" },
    ];
    const res = evaluateFastChecks(runs);
    assert.deepEqual(res.missing, []);
    assert.deepEqual(res.failed, []);
    assert.equal(res.pending.length, 1);
    assert.equal(res.pending[0].name, "fast-parity (1/1)");
  });

  test("handles shard-count transition (old 1/1 green -> new 1/2 pending with 2/2 not yet registered)", () => {
    const runs = [
      { id: 10, name: "fast", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:00Z" },
      { id: 11, name: "fast-static", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:00Z" },
      { id: 12, name: "fast-parity (1/1)", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:01Z" },
      { id: 25, name: "fast-parity (1/2)", status: "in_progress", conclusion: null, started_at: "2026-11-30T10:05:00Z" },
    ];
    const res = evaluateFastChecks(runs);
    assert.deepEqual(res.missing, ["fast-parity (1/2 확인됨)"]);
    assert.equal(res.pending.length, 1);
    assert.equal(res.failed.length, 0);
  });

  test("prefers higher check-run id when newer rerun is queued with null started_at", () => {
    const runs = [
      { id: 100, name: "fast", status: "completed", conclusion: "failure", started_at: "2026-11-30T10:00:00Z" },
      { id: 101, name: "fast-static", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:00Z" },
      { id: 102, name: "fast-parity (1/1)", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:00Z" },
      // Newer rerun still queued (started_at: null)
      { id: 200, name: "fast", status: "queued", conclusion: null, started_at: null },
    ];
    const res = evaluateFastChecks(runs);
    assert.deepEqual(res.missing, []);
    assert.deepEqual(res.failed, []);
    assert.equal(res.pending.length, 1);
    assert.equal(res.pending[0].id, 200);
  });

  test("preserves started_at fallback when synthetic fixtures omit numeric ids", () => {
    const runs = [
      { name: "fast", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:00Z" },
      { name: "fast-static", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:00Z" },
      { name: "fast-parity (1/2)", status: "completed", conclusion: "failure", started_at: "2026-11-30T10:00:00Z" },
      { name: "fast-parity (1/1)", status: "completed", conclusion: "success", started_at: "2026-11-30T10:05:00Z" },
    ];
    const res = evaluateFastChecks(runs);
    assert.deepEqual(res, { missing: [], pending: [], failed: [] });
  });

  test("supports partial rerun of a single failed shard within the same shard total", () => {
    const runs = [
      { id: 100, name: "fast", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:00Z" },
      { id: 101, name: "fast-static", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:00Z" },
      { id: 102, name: "fast-parity (1/2)", status: "completed", conclusion: "failure", started_at: "2026-11-30T10:00:00Z" },
      { id: 103, name: "fast-parity (2/2)", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:01Z" },
      // Only shard 1/2 was re-run and passed
      { id: 205, name: "fast-parity (1/2)", status: "completed", conclusion: "success", started_at: "2026-11-30T10:05:00Z" },
    ];
    const res = evaluateFastChecks(runs);
    assert.deepEqual(res, { missing: [], pending: [], failed: [] });
  });

  test("flags malformed parity shard names", () => {
    const runs = [
      ...greenRuns([]),
      { id: 110, name: "fast-parity (3/2)", status: "completed", conclusion: "success", started_at: "2026-11-30T10:00:02Z" },
    ];
    const res = evaluateFastChecks(runs);
    assert.equal(res.missing.length, 1);
    assert.match(res.missing[0], /잘못된 샤드 이름/);
  });
});

describe("runMergePr operational resilience", () => {
  test("fails fast on confirmed mergeable=CONFLICTING without waiting for CI", async () => {
    let checkCalls = 0;
    const h = makeHarness({
      prState: () => ({ state: "OPEN", headRefOid: SHA_A, isDraft: false, mergeable: "CONFLICTING", url: "https://example.test/pr/42" }),
      fastCheckRuns: () => {
        checkCalls += 1;
        return [];
      },
    });
    const res = await runMergePr({ pr: "42", method: "--squash", deleteBranch: false, timeoutMin: 40, refuseIfLabel: null }, h.deps);
    assert.equal(res.ok, false);
    assert.equal(res.reason, "conflicting");
    assert.equal(checkCalls, 0);
    assert.equal(h.sleeps.length, 0);
    assert.match(h.getStderr(), /머지 충돌/);
    assert.match(h.getStderr(), /mergeable=CONFLICTING/);
  });

  test("does NOT fail while mergeable=UNKNOWN; polls and merges once green", async () => {
    let poll = 0;
    const h = makeHarness({
      prState: () => {
        poll += 1;
        return {
          state: "OPEN",
          headRefOid: SHA_A,
          isDraft: false,
          mergeable: poll === 1 ? "UNKNOWN" : "MERGEABLE",
          url: "https://example.test/pr/42",
        };
      },
      fastCheckRuns: () =>
        poll === 1
          ? [
              { id: 1, name: "fast", status: "in_progress", conclusion: null, html_url: "https://example.test/1" },
              { id: 2, name: "fast-static", status: "completed", conclusion: "success", html_url: "https://example.test/2" },
              { id: 3, name: "fast-parity (1/1)", status: "completed", conclusion: "success", html_url: "https://example.test/3" },
            ]
          : greenRuns(),
    });
    const res = await runMergePr({ pr: "42", method: "--squash", deleteBranch: false, timeoutMin: 40, refuseIfLabel: null }, h.deps);
    assert.equal(res.ok, true);
    assert.equal(res.sha, SHA_A);
    assert.equal(h.sleeps.length, 1);
  });

  test("retries transient 'Base branch was modified' / UNKNOWN mergeability races and succeeds", async () => {
    let mergeCalls = 0;
    let stateCalls = 0;
    const h = makeHarness({
      prState: () => {
        stateCalls += 1;
        return {
          state: "OPEN",
          headRefOid: SHA_A,
          isDraft: false,
          mergeable: stateCalls <= 3 ? "UNKNOWN" : "MERGEABLE",
          url: "https://example.test/pr/55",
        };
      },
      mergePr: () => {
        mergeCalls += 1;
        if (mergeCalls === 1) {
          return { ok: false, stdout: "", stderr: "GraphQL: Base branch was modified. Review and try the merge again." };
        }
        if (mergeCalls === 2) {
          return { ok: false, stdout: "", stderr: "Pull Request is not mergeable" };
        }
        return { ok: true, stdout: "✓ Squashed and merged pull request #55\n", stderr: "" };
      },
    });
    const res = await runMergePr({ pr: "55", method: "--squash", deleteBranch: false, timeoutMin: 40, refuseIfLabel: null }, h.deps);
    assert.equal(res.ok, true);
    assert.equal(res.attempts, 3);
    assert.equal(mergeCalls, 3);
    assert.deepEqual(h.sleeps, [3_000, 6_000]);
    // Must re-check PR state (including HEAD SHA) before each retry
    assert.ok(stateCalls >= 5);
  });

  test("aborts merge retry immediately if base-modified race reveals CONFLICTING on re-check", async () => {
    let mergeCalls = 0;
    let stateCalls = 0;
    const h = makeHarness({
      prState: () => {
        stateCalls += 1;
        // 1st call (poll): MERGEABLE; 2nd call (after failure): UNKNOWN; 3rd call (before retry): CONFLICTING
        const mergeable = stateCalls === 1 ? "MERGEABLE" : stateCalls === 2 ? "UNKNOWN" : "CONFLICTING";
        return { state: "OPEN", headRefOid: SHA_A, isDraft: false, mergeable, url: "https://example.test/pr/56" };
      },
      mergePr: () => {
        mergeCalls += 1;
        return { ok: false, stdout: "", stderr: "GraphQL: Base branch was modified. Review and try the merge again." };
      },
    });
    const res = await runMergePr({ pr: "56", method: "--squash", deleteBranch: false, timeoutMin: 40, refuseIfLabel: null }, h.deps);
    assert.equal(res.ok, false);
    assert.equal(res.reason, "conflicting");
    assert.equal(mergeCalls, 1);
    assert.deepEqual(h.sleeps, [3_000]);
    assert.match(h.getStderr(), /머지 충돌/);
  });

  test("returns to polling when HEAD SHA changes during backoff before merge retry", async () => {
    let mergeCalls = 0;
    let stateCalls = 0;
    const mergedShas = [];
    const h = makeHarness({
      prState: () => {
        stateCalls += 1;
        // 1st (poll): SHA_A; 2nd (after 1st failed merge): SHA_A; 3rd (pre-retry check): SHA_B pushed!
        const headRefOid = stateCalls >= 3 ? SHA_B : SHA_A;
        return { state: "OPEN", headRefOid, isDraft: false, mergeable: "MERGEABLE", url: "https://example.test/pr/57" };
      },
      fastCheckRuns: (_repo, sha) => (sha === SHA_A ? greenRuns(["fast-parity (1/1)"], 100) : greenRuns(["fast-parity (1/1)"], 200)),
      mergePr: (_pr, _method, sha) => {
        mergeCalls += 1;
        mergedShas.push(sha);
        if (mergeCalls === 1) {
          return { ok: false, stdout: "", stderr: "GraphQL: Base branch was modified. Review and try the merge again." };
        }
        return { ok: true, stdout: "", stderr: "" };
      },
    });
    const res = await runMergePr({ pr: "57", method: "--squash", deleteBranch: false, timeoutMin: 40, refuseIfLabel: null }, h.deps);
    assert.equal(res.ok, true);
    assert.equal(res.sha, SHA_B);
    assert.deepEqual(mergedShas, [SHA_A, SHA_B]);
  });

  test("treats PR as merged when gh pr merge errors transiently (e.g. 504) after merge already landed", async () => {
    let stateCalls = 0;
    const h = makeHarness({
      prState: () => {
        stateCalls += 1;
        return {
          state: stateCalls === 1 ? "OPEN" : "MERGED",
          headRefOid: SHA_A,
          isDraft: false,
          mergeable: "MERGEABLE",
          url: "https://example.test/pr/58",
        };
      },
      mergePr: () => ({ ok: false, stdout: "", stderr: "HTTP 504 Gateway Timeout" }),
    });
    const res = await runMergePr({ pr: "58", method: "--squash", deleteBranch: false, timeoutMin: 40, refuseIfLabel: null }, h.deps);
    assert.equal(res.ok, true);
    assert.equal(res.sha, SHA_A);
    assert.equal(h.sleeps.length, 0);
  });

  test("stops after maxMergeAttempts when transient merge error persists", async () => {
    let mergeCalls = 0;
    const h = makeHarness({
      mergePr: () => {
        mergeCalls += 1;
        return { ok: false, stdout: "", stderr: "GraphQL: Base branch was modified. Review and try the merge again." };
      },
    });
    const res = await runMergePr({ pr: "59", method: "--squash", deleteBranch: false, timeoutMin: 40, refuseIfLabel: null }, h.deps);
    assert.equal(res.ok, false);
    assert.equal(res.reason, "merge-failed");
    assert.equal(res.attempts, 3);
    assert.equal(mergeCalls, 3);
    assert.deepEqual(h.sleeps, [3_000, 6_000]);
    assert.match(h.getStderr(), /3회 시도 후에도 실패/);
  });

  test("fails fast on failed check even when another check is missing or still pending", async () => {
    const h = makeHarness({
      fastCheckRuns: () => [
        { id: 10, name: "fast-static", status: "completed", conclusion: "failure", html_url: "https://example.test/fail" },
        { id: 11, name: "fast", status: "in_progress", conclusion: null, html_url: "https://example.test/running" },
        // fast-parity not even registered yet
      ],
    });
    const res = await runMergePr({ pr: "60", method: "--squash", deleteBranch: false, timeoutMin: 40, refuseIfLabel: null }, h.deps);
    assert.equal(res.ok, false);
    assert.equal(res.reason, "checks-failed");
    assert.equal(h.sleeps.length, 0);
    assert.match(h.getStderr(), /fast-static=failure/);
  });

  test("survives a transient GitHub 504 during polling without crashing", async () => {
    let calls = 0;
    const h = makeHarness({
      fastCheckRuns: () => {
        calls += 1;
        if (calls === 1) {
          const err = new Error("gh api failed");
          err.stderr = "HTTP 504 Gateway Timeout";
          throw err;
        }
        return greenRuns();
      },
    });
    const res = await runMergePr({ pr: "61", method: "--squash", deleteBranch: false, timeoutMin: 40, refuseIfLabel: null }, h.deps);
    assert.equal(res.ok, true);
    assert.equal(calls, 2);
    assert.equal(h.sleeps.length, 1);
  });

  test("refuses draft PR with actionable gh pr ready hint", async () => {
    const h = makeHarness({
      prState: () => ({ state: "OPEN", headRefOid: SHA_A, isDraft: true, mergeable: "MERGEABLE", url: "https://example.test/pr/62" }),
    });
    const res = await runMergePr({ pr: "62", method: "--squash", deleteBranch: false, timeoutMin: 40, refuseIfLabel: null }, h.deps);
    assert.equal(res.ok, false);
    assert.equal(res.reason, "draft");
    assert.match(h.getStderr(), /gh pr ready 62/);
  });

  test("re-checks --refuse-if-label before merge retry and blocks if hold label appeared", async () => {
    let labelCalls = 0;
    let mergeCalls = 0;
    const h = makeHarness({
      listOpenPrsWithLabel: () => {
        labelCalls += 1;
        return labelCalls >= 2 ? [{ number: 999 }] : [];
      },
      mergePr: () => {
        mergeCalls += 1;
        return { ok: false, stdout: "", stderr: "GraphQL: Base branch was modified. Review and try the merge again." };
      },
    });
    const res = await runMergePr(
      { pr: "63", method: "--squash", deleteBranch: false, timeoutMin: 40, refuseIfLabel: "hold-release" },
      h.deps,
    );
    assert.equal(res.ok, false);
    assert.equal(res.reason, "refused-label");
    assert.equal(mergeCalls, 1);
    assert.equal(labelCalls, 2);
    assert.match(h.getStderr(), /#999.*hold-release/);
  });

  test("returns to polling immediately when HEAD SHA changed right before gh pr merge", async () => {
    let stateCalls = 0;
    let mergeCalls = 0;
    const h = makeHarness({
      prState: () => {
        stateCalls += 1;
        // 1st (poll): SHA_A; 2nd (after merge mismatch): SHA_B; 3rd (next poll): SHA_B
        const headRefOid = stateCalls === 1 ? SHA_A : SHA_B;
        return { state: "OPEN", headRefOid, isDraft: false, mergeable: "MERGEABLE", url: "https://example.test/pr/64" };
      },
      mergePr: (_pr, _method, sha) => {
        mergeCalls += 1;
        if (sha === SHA_A) {
          return { ok: false, stdout: "", stderr: "Head branch was modified. Expected aaaaaaaaaa" };
        }
        return { ok: true, stdout: "", stderr: "" };
      },
    });
    const res = await runMergePr({ pr: "64", method: "--squash", deleteBranch: false, timeoutMin: 40, refuseIfLabel: null }, h.deps);
    assert.equal(res.ok, true);
    assert.equal(res.sha, SHA_B);
    assert.equal(mergeCalls, 2);
    assert.equal(h.sleeps.length, 0);
  });
});
