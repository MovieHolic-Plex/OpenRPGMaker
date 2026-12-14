#!/usr/bin/env node
// `.omo/gates-baseline.json` 의 tests 축을 ci-full 한 판의 샤드 리포트로 다시 뜬다.
//
// 기준선 갱신은 사람이 내리는 결정이고(래칫 보호), 개발 기계에서는 게이트를 돌리지 않는다(AGENTS.md). 그래서 이 스크립트는
// 이미 CI 가 돈 결과(아티팩트 `gates-report-shard-*` 의 gates-report.json)만 합친다. 판 하나의 샤드 리포트가 전부 있어야 한다 —
// 러너째 죽은 샤드가 있으면 그 파일들의 실패 여부를 알 수 없으므로 쓰지 않고 멈춘다.
//
// 사용:
//   node scripts/update-gates-baseline-tests.mjs <ci-full runId> [--from <dir>] [--out <path>] [--repo <owner/name>]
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
const optionNames = new Set(["--from", "--out", "--repo"]);
const runId = args.find((arg, index) => !arg.startsWith("--") && !optionNames.has(args[index - 1]));
if (!runId || !/^\d+$/u.test(runId)) {
  console.error("사용: node scripts/update-gates-baseline-tests.mjs <ci-full runId> [--from <dir>] [--out <path>] [--repo <owner/name>]");
  process.exit(2);
}
const outPath = resolve(option("--out") ?? ".omo/gates-baseline.json");
const repoArgs = option("--repo") ? ["--repo", option("--repo")] : [];

function download() {
  const fromDir = option("--from");
  const dir = fromDir ? join(resolve(fromDir), runId) : mkdtempSync(join(tmpdir(), `gates-baseline-${runId}-`));
  if (fromDir && existsSync(dir)) return dir;
  mkdirSync(dir, { recursive: true });
  const result = spawnSync("gh", ["run", "download", runId, ...repoArgs, "--pattern", "gates-report-shard-*", "--dir", dir], { stdio: "inherit" });
  if (result.status !== 0) throw new Error(`gh run download ${runId} 실패 (exit=${result.status})`);
  return dir;
}

const dir = download();
const shardDirs = readdirSync(dir).filter((name) => /^gates-report-shard-\d+$/u.test(name));
const reports = shardDirs.map((name) => JSON.parse(readFileSync(join(dir, name, "gates-report.json"), "utf8")));
const commits = new Set(shardDirs.map((name) => readFileSync(join(dir, name, "commit.txt"), "utf8").trim()));
if (commits.size !== 1) throw new Error(`샤드 리포트의 커밋이 하나가 아니다: ${[...commits].join(", ")}`);
const [commit] = commits;

const expected = spawnSync("git", ["ls-tree", "-r", "--name-only", commit, "test"], { encoding: "utf8" });
if (expected.status !== 0) throw new Error(`git ls-tree ${commit} 실패 — git fetch origin ${commit} 를 먼저 한다`);
const expectedFiles = expected.stdout.split("\n").filter(isVitestTestFile);
const ran = new Set(reports.flatMap((report) => report.tests?.testFiles ?? []));
const missing = expectedFiles.filter((file) => !ran.has(file));
if (missing.length > 0) {
  console.error(`run ${runId}: 샤드 리포트 ${shardDirs.length}개가 시험 파일 ${missing.length}개를 덮지 못한다(러너째 죽은 샤드?) — 기준선을 쓰지 않는다.`);
  console.error(missing.slice(0, 20).join("\n"));
  process.exit(1);
}

const flaky = new Set(reports.flatMap((report) => report.flakeRetries ?? []));
const failed = [...new Set(reports.flatMap((report) => report.tests?.failedFiles ?? []))].filter((file) => !flaky.has(file)).sort();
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
  testFiles: [...ran].sort(),
  unhandledErrors: reports.some((report) => report.tests?.unhandledErrors === true),
  failedFileTags,
  note: `ci-full ${runId} (${commit.slice(0, 10)}) 샤드 리포트 ${shardDirs.length}개로 갱신 — scripts/update-gates-baseline-tests.mjs`,
};
const next = { ...previous, ranAt: new Date().toISOString(), tests, gitHead: commit };
writeFileSync(outPath, `${JSON.stringify(next, null, 2)}\n`, "utf8");

const before = new Set(previous.tests?.failedFiles ?? []);
const added = failed.filter((file) => !before.has(file));
const removed = [...before].filter((file) => !failed.includes(file));
console.log(`${outPath}: run ${runId} · 커밋 ${commit.slice(0, 10)} · 샤드 ${shardDirs.length}개 · 시험 파일 ${ran.size}개`);
console.log(`실패 파일 ${before.size} → ${failed.length} (새로 빨강 ${added.length}, 이제 통과 ${removed.length}, 플레이크 제외 ${flaky.size})`);
