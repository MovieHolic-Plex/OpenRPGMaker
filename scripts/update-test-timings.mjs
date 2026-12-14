#!/usr/bin/env node
// `.omo/test-timings.json` 을 ci-full 실행의 vitest 리포트에서 다시 만든다.
//
// 이 표는 verify-gates 의 `--shard i/n` 이 파일을 «측정한 시간» 으로 나누는 근거다
// (`scripts/lib/vitestShardPlan.mjs`). 파일마다 `{ sec, n }` — 초 평균과 평균에 쓴 회차 수.
//
// 사용:
//   node scripts/update-test-timings.mjs <runId> [<runId>...]   # gh run download 로 받아 평균
//   node scripts/update-test-timings.mjs 45328461701 --from /tmp/dl   # <from>/<runId>/ 에 이미 받은 것을 쓴다
//   node scripts/update-test-timings.mjs --latest 10                # 최근 완료된 ci-full 10회(정기 갱신은 이 한 줄)
//   옵션: --out <경로>(기본 .omo/test-timings.json) --repo <owner/name> --commit <sha>
//
// 이번 회차들에 리포트가 없는 파일(러너째 죽은 샤드)은 기존 표 값을 이어받는다(carryOverTimings). 지금 트리에 없는 파일은 빠진다.
//
// 입력은 회차마다 아티팩트 `gates-report-shard-*` 의 `gates-vitest-report.json` 이다
// (`testResults[].name`, `endTime - startTime`). 병합 규칙은 mergeTimingRuns 의 주석을 본다.
// 갱신은 사람이 가끔 PR 로 한다 — 매일 자동 커밋은 열린 PR 마다 충돌을 낸다.
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { carryOverTimings, listVitestTestFiles, loadTimings, measureOverheadSec, mergeTimingRuns, TIMINGS_FILE } from "./lib/vitestShardPlan.mjs";

const args = process.argv.slice(2);
const option = (name) => {
  const index = args.indexOf(name);
  return index >= 0 ? args[index + 1] : null;
};
const optionNames = new Set(["--from", "--out", "--repo", "--commit", "--latest"]);
const repoArgs = option("--repo") ? ["--repo", option("--repo")] : [];
const latest = option("--latest");
const runIds = latest ? latestCiFullRuns(Number(latest)) : args.filter((arg, index) => !arg.startsWith("--") && !optionNames.has(args[index - 1]));
if (runIds.length === 0 || runIds.some((id) => !/^\d+$/u.test(id))) {
  console.error("사용: node scripts/update-test-timings.mjs <runId> [<runId>...] | --latest <n> [--from <dir>] [--out <path>] [--repo <owner/name>] [--commit <sha>]");
  process.exit(2);
}
const outPath = resolve(option("--out") ?? TIMINGS_FILE);
const fromDir = option("--from");

/** 최근 완료된 ci-full 실행 id(새것부터). 기준선 회귀로 빨간 판도 샤드 리포트는 남기므로 결론은 가리지 않는다. */
function latestCiFullRuns(count) {
  if (!Number.isInteger(count) || count < 1) throw new Error(`--latest 는 1 이상의 정수여야 한다: ${count}`);
  const result = spawnSync("gh", ["run", "list", ...repoArgs, "--workflow", "ci-full.yml", "--status", "completed", "--limit", String(count * 2), "--json", "databaseId,conclusion"], { encoding: "utf8" });
  if (result.status !== 0) throw new Error(`gh run list 실패 (exit=${result.status}): ${result.stderr}`);
  return JSON.parse(result.stdout).filter((run) => run.conclusion !== "cancelled" && run.conclusion !== "skipped").slice(0, count).map((run) => String(run.databaseId));
}

function findReports(dir, found = []) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const full = join(dir, entry.name);
    if (entry.isDirectory()) findReports(full, found);
    else if (entry.name === "gates-vitest-report.json") found.push(full);
  }
  return found;
}

function download(runId) {
  const dir = fromDir ? join(resolve(fromDir), runId) : mkdtempSync(join(tmpdir(), `test-timings-${runId}-`));
  if (fromDir && existsSync(dir)) return dir;
  mkdirSync(dir, { recursive: true });
  const result = spawnSync("gh", ["run", "download", runId, ...repoArgs, "--pattern", "gates-report-shard-*", "--dir", dir], { stdio: "inherit" });
  if (result.status !== 0) throw new Error(`gh run download ${runId} 실패 (exit=${result.status})`);
  return dir;
}

const runs = [];
const shardReports = [];
let commit = option("--commit");
for (const runId of runIds) {
  const dir = download(runId);
  const reports = findReports(dir);
  if (reports.length === 0) throw new Error(`run ${runId}: gates-vitest-report.json 이 없다 (${dir})`);
  const perShard = reports.map((file) => JSON.parse(readFileSync(file, "utf8")).testResults ?? []);
  shardReports.push(...perShard);
  const results = perShard.flat();
  console.log(`run ${runId}: 샤드 리포트 ${reports.length}개, 파일 ${results.length}개`);
  runs.push(results);
  // 마지막 회차의 커밋을 적는다 — 아티팩트에 commit.txt 가 있다.
  const commitFile = join(dir, "gates-report-shard-1", "commit.txt");
  if (!option("--commit") && existsSync(commitFile)) commit = readFileSync(commitFile, "utf8").trim();
}

const { files, carried } = carryOverTimings(mergeTimingRuns(runs), loadTimings(outPath)?.files, listVitestTestFiles());
if (carried.length > 0) console.log(`이번 회차에 리포트가 없어 기존 표 값을 이어받은 파일 ${carried.length}개`);
const overheadSec = measureOverheadSec(shardReports);
const lines = Object.entries(files).map(([file, entry]) => `    ${JSON.stringify(file)}: ${JSON.stringify(entry)}`);
const body =
  `{\n  "version": 1,\n  "updatedAt": ${JSON.stringify(new Date().toISOString().slice(0, 10))},\n` +
  `  "commit": ${JSON.stringify(commit ?? null)},\n  "runs": ${JSON.stringify(runIds)},\n` +
  `  "overheadSec": ${JSON.stringify(overheadSec)},\n  "files": {\n${lines.join(",\n")}\n  }\n}\n`;
mkdirSync(dirname(outPath), { recursive: true });
writeFileSync(outPath, body, "utf8");
console.log(`${outPath}: 파일 ${lines.length}개 (회차 ${runIds.length}개 평균), 파일당 고정비 ${overheadSec}초`);
