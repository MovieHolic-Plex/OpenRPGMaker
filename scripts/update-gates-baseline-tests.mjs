#!/usr/bin/env node
// `.omo/gates-baseline.json` 의 tests 축을 ci-full 한 판의 샤드 리포트로 다시 뜬다.
//
// 기준선 갱신은 사람이 내리는 결정이고(래칫 보호), 개발 기계에서는 게이트를 돌리지 않는다(AGENTS.md). 그래서 이 스크립트는
// 이미 CI 가 돈 결과(아티팩트 `gates-report-shard-*` 의 gates-report.json)만 합친다. 판 하나의 샤드 리포트가 전부 있어야 한다 —
// 러너째 죽은 샤드가 있으면 그 파일들의 실패 여부를 알 수 없으므로 쓰지 않고 멈춘다.
//
// 사용:
//   node scripts/update-gates-baseline-tests.mjs <ci-full runId> [--fill <다른 ci-full runId>] [--allow-missing <파일,…>] [--from <dir>] [--out <path>] [--repo <owner/name>]
//
//   --allow-missing: 어느 판에서도 워커가 뜨지 못해 리포트에 남지 않는 파일(예: 2026-12-14 jsdom 패키지가 없어 «Failed to start forks
//   worker» 로 뜨지 못하는 `@vitest-environment jsdom` 파일 4개). 이름으로 준 파일만 덮임 검사에서 빼고 testFiles 에는 남긴다
//   (실패로 적지 않는다 — 돌지 않은 파일은 통과도 실패도 알 수 없다). note 에 남는다.
//
// 규칙:
//   - failedFiles = 모든 샤드의 실패 파일 합집합 − 그 판에서 단독 재실행으로 통과한 파일(flakeRetries).
//     플레이크를 넣어 두면 다음 판에 통과할 때 «기준선에서 빼라» 회귀가 된다.
//   - failedFileTags 는 아직 실패하는 파일의 태그만 남긴다.
//   - testFiles 와 gitHead 는 그 판의 커밋 기준이다(baselineNovelty 가 «새 파일» 을 가르는 근거).
//   - typecheck·css·surface·browser 축은 건드리지 않는다(static 잡 리포트에는 마지막 축만 남는다).
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { isVitestTestFile } from "./lib/vitestShardPlan.mjs";

const args = process.argv.slice(2);
const option = (name) => {
  const index = args.indexOf(name);
  return index >= 0 ? args[index + 1] : null;
};
const optionNames = new Set(["--from", "--out", "--repo", "--fill", "--allow-missing"]);
const runId = args.find((arg, index) => !arg.startsWith("--") && !optionNames.has(args[index - 1]));
const fillRunId = option("--fill");
const allowMissing = new Set((option("--allow-missing") ?? "").split(",").map((file) => file.trim()).filter(Boolean));
if (!runId || !/^\d+$/u.test(runId) || (fillRunId != null && !/^\d+$/u.test(fillRunId))) {
  console.error("사용: node scripts/update-gates-baseline-tests.mjs <ci-full runId> [--fill <다른 ci-full runId>] [--allow-missing <파일,…>] [--from <dir>] [--out <path>] [--repo <owner/name>]");
  process.exit(2);
}
const outPath = resolve(option("--out") ?? ".omo/gates-baseline.json");
const repoArgs = option("--repo") ? ["--repo", option("--repo")] : [];

function download(id) {
  const fromDir = option("--from");
  const dir = fromDir ? join(resolve(fromDir), id) : mkdtempSync(join(tmpdir(), `gates-baseline-${id}-`));
  if (fromDir && existsSync(dir)) return dir;
  mkdirSync(dir, { recursive: true });
  const result = spawnSync("gh", ["run", "download", id, ...repoArgs, "--pattern", "gates-report-shard-*", "--dir", dir], { stdio: "inherit" });
  if (result.status !== 0) throw new Error(`gh run download ${id} 실패 (exit=${result.status})`);
  return dir;
}

/** 한 판의 샤드 리포트를 읽는다. 샤드마다 커밋이 같아야 한다. */
function loadRun(id) {
  const dir = download(id);
  const shardDirs = readdirSync(dir).filter((name) => /^gates-report-shard-\d+$/u.test(name));
  const commits = new Set(shardDirs.map((name) => readFileSync(join(dir, name, "commit.txt"), "utf8").trim()));
  if (commits.size !== 1) throw new Error(`run ${id}: 샤드 리포트의 커밋이 하나가 아니다: ${[...commits].join(", ")}`);
  const reports = shardDirs.map((name) => JSON.parse(readFileSync(join(dir, name, "gates-report.json"), "utf8")));
  return { reports, commit: [...commits][0], shards: shardDirs.length };
}

const primary = loadRun(runId);
const { commit } = primary;

const expected = spawnSync("git", ["ls-tree", "-r", "--name-only", commit, "test"], { encoding: "utf8" });
if (expected.status !== 0) throw new Error(`git ls-tree ${commit} 실패 — git fetch origin ${commit} 를 먼저 한다`);
const expectedFiles = expected.stdout.split("\n").filter(isVitestTestFile);
const filesOf = (reports) => new Set(reports.flatMap((report) => report.tests?.testFiles ?? []));
const ran = filesOf(primary.reports);
// 러너째 죽은 샤드가 덮지 못한 파일은 --fill 판의 리포트에서만 가져온다(그 파일의 실패 여부도 그 판 것). 나머지 파일은 기준 판만 본다.
const fill = fillRunId ? loadRun(fillRunId) : null;
const filledFrom = new Set();
if (fill) for (const file of filesOf(fill.reports)) if (!ran.has(file) && expectedFiles.includes(file)) filledFrom.add(file);
const covered = new Set([...ran, ...filledFrom]);
const stale = [...allowMissing].filter((file) => !expectedFiles.includes(file) || covered.has(file));
if (stale.length > 0) {
  console.error(`--allow-missing 에 준 파일이 그 커밋에 없거나 이미 리포트에 있다 — 빼라: ${stale.join(", ")}`);
  process.exit(1);
}
const missing = expectedFiles.filter((file) => !covered.has(file) && !allowMissing.has(file));
for (const file of allowMissing) covered.add(file);
if (missing.length > 0) {
  console.error(`run ${runId}${fill ? ` + ${fillRunId}` : ""}: 샤드 리포트가 시험 파일 ${missing.length}개를 덮지 못한다(러너째 죽은 샤드?) — 기준선을 쓰지 않는다. --fill <다른 ci-full> 로 채울 수 있다.`);
  console.error(missing.slice(0, 20).join("\n"));
  process.exit(1);
}

const only = (reports, keep) => reports.flatMap((report) => (report.tests?.failedFiles ?? []).filter(keep));
const flaky = new Set([...primary.reports, ...(fill?.reports ?? [])].flatMap((report) => report.flakeRetries ?? []));
const failed = [...new Set([...only(primary.reports, () => true), ...(fill ? only(fill.reports, (file) => filledFrom.has(file)) : [])])]
  .filter((file) => !flaky.has(file))
  .sort();
const reports = primary.reports;
const sum = (key) => reports.reduce((total, report) => total + (report.tests?.[key] ?? 0), 0);
const previous = JSON.parse(readFileSync(outPath, "utf8"));
const previousTags = previous.tests?.failedFileTags ?? {};
const failedFileTags = Object.fromEntries(failed.filter((file) => previousTags[file]).map((file) => [file, previousTags[file]]));

const tests = {
  ...previous.tests,
  exitCode: Math.max(...reports.map((report) => report.tests?.exitCode ?? 0)),
  totalCount: sum("totalCount"),
  failedCount: sum("failedCount"),
  passedCount: sum("passedCount"),
  failedFiles: failed,
  testFiles: [...covered].sort(),
  unhandledErrors: reports.some((report) => report.tests?.unhandledErrors === true),
  failedFileTags,
  note: `ci-full ${runId} (${commit.slice(0, 10)}) 샤드 리포트 ${primary.shards}개${fill ? ` + ci-full ${fillRunId} 에서 빠진 파일 ${filledFrom.size}개` : ""}로 갱신${allowMissing.size ? ` (리포트 없이 둔 파일 ${allowMissing.size}개: ${[...allowMissing].sort().join(", ")})` : ""} — scripts/update-gates-baseline-tests.mjs`,
};
const next = { ...previous, ranAt: new Date().toISOString(), tests, gitHead: commit };
writeFileSync(outPath, `${JSON.stringify(next, null, 2)}\n`, "utf8");

const before = new Set(previous.tests?.failedFiles ?? []);
const added = failed.filter((file) => !before.has(file));
const removed = [...before].filter((file) => !failed.includes(file));
console.log(`${outPath}: run ${runId} · 커밋 ${commit.slice(0, 10)} · 샤드 ${primary.shards}개 · 시험 파일 ${covered.size}개${fill ? ` (그중 ${filledFrom.size}개는 run ${fillRunId}, 커밋 ${fill.commit.slice(0, 10)})` : ""}`);
console.log(`실패 파일 ${before.size} → ${failed.length} (새로 빨강 ${added.length}, 이제 통과 ${removed.length}, 플레이크 제외 ${flaky.size})`);
