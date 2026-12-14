// scripts/lib/vitestShardPlan.mjs
// vitest 파일 샤드를 «파일 개수 해시» 가 아니라 **측정한 시간** 으로 나눈다.
//
// 왜 필요한가 (실측 2026-11-24, ci-full run 45328461701): vitest `--shard i/16` 은 경로 해시로 나눠
// 샤드마다 파일은 192~196개로 같지만 파일 시간 합은 2,558~5,709초(68~137분)로 벌어졌다. 가장 느린
// 샤드가 판 전체를 정한다. `.omo/test-timings.json` 의 측정값으로 LPT(오래 걸리는 파일부터 가장 가벼운
// 샤드에 넣기)를 하면 같은 16샤드에서 가장 느린 샤드가 줄어든다.
//
// 이 모듈은 **순수 부분** 이다 — 파일 목록·배정·표 병합. 실행은 verify-gates.mjs 가 한다.
// CLI 는 그대로 `--shard i/n` 이다. 표가 없거나 계획이 안전하지 않으면 호출자가 `--shard=` 로 물러난다.
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

export const TIMINGS_FILE = ".omo/test-timings.json";

// 파일 하나가 샤드에 드는 최소 비용(초). 측정값이 0.0 인 파일(전체의 약 1/4)이 «가장 가벼운 샤드» 한 곳에
// 전부 쌓이지 않게 한다 — 워커가 파일을 여는 비용은 0 이 아니다. 중앙값(약 6초)보다 훨씬 작아 배정을 흔들지 않는다.
export const MIN_FILE_SEC = 1;

// 파일마다 시험 시간 밖에서 드는 고정비(초): import·수집·환경 준비. vitest JSON 의 `endTime - startTime` 에는
// 들어 있지 않다. 같은 샤드의 앞 파일 끝 → 다음 파일 시작 간격의 중앙값으로 잰다(run 45328461701: 13.9초,
// p90 17.2초, 샤드 Duration 의 import 29~45%). 이걸 빼면 작은 파일이 몰린 샤드가 과소평가된다.
// 표에 `overheadSec` 가 있으면 그 값을 쓴다.
export const DEFAULT_OVERHEAD_SEC = 12;

// 파일 하나가 워커 힙 6656MB(호스티드 16GB · 워커 2개 예산)를 넘는 시험. 이 파일이 든 샤드는 워커 1개로 도는데,
// verify-gates 가 `OPRN_VITEST_WORKERS=1` 을 주면 vitestBudget 이 힙 12288MB 를 잡는다(`--maxWorkers=1` 만으로는 6656MB 그대로다).
// 그러지 않으면 워커가 SIGABRT 로 죽고 러너까지 메모리가 말라 «hosted runner lost communication» 으로 잡이 약 45분 늦게 끝난다.
export const MEMORY_HEAVY_FILES = new Map([
  // ci-full 48745625732·48953910826·49078735494 샤드 20(모두 러너 소실), ci-vitest-files 49240098250:
  // «Worker exited unexpectedly with signal SIGABRT … while running test file test/aiPfx7.test.ts», 힙 6648MB 에서 FATAL.
  ["test/aiPfx7.test.ts", "워커 힙 6656MB 초과 (2026-12-14)"],
  // ci-full 49241434483 샤드 8(작업 취소·리포트 없음), ci-vitest-files 49248991728 단독: 힙 6650MB 에서 FATAL·SIGABRT.
  ["test/editorPfx34.test.ts", "워커 힙 6656MB 초과 (2026-12-14)"],
  // ci-full 49250242345·49269169152 샤드 22(두 판 모두 러너 소실), 그 샤드 앞 묶음 24파일만 돌린 ci-vitest-files 49280228027:
  // 이 파일 워커가 FATAL(힙 초과). 뒷 묶음 25파일(49280277999)은 FATAL 0.
  ["test/eventValidationRecoveryFields.test.ts", "워커 힙 6656MB 초과 (2026-12-14)"],
]);

// 워커 1개 샤드의 부하 배율. 다른 샤드는 호스티드 예산으로 워커 2개라 같은 파일 합이면 벽시계가 두 배다.
export const SINGLE_WORKER_LOAD_FACTOR = 2;

/**
 * vitest.config.ts 의 `include`/`exclude` 와 같은 규칙. 설정을 고치면 여기도 고친다(시험이 어긋남을 잡는다).
 *   include: test/**\/*.test.ts
 *   exclude: lakeVillageRebuildFinal, *.bun.test.ts, *.quarantine.test.ts, *.browser.test.ts
 *            + vitest 기본(node_modules·dist·cypress·점 폴더)
 */
export function isVitestTestFile(relPath) {
  if (!relPath.startsWith("test/") || !relPath.endsWith(".test.ts")) return false;
  if (relPath === "test/lakeVillageRebuildFinal.test.ts") return false;
  return !/\.(bun|quarantine|browser)\.test\.ts$/u.test(relPath);
}

/** `root` 아래 test/ 를 훑어 vitest 가 수집할 파일을 정렬해서 돌려준다(저장소 상대 경로, `/` 구분). */
export function listVitestTestFiles(root = process.cwd()) {
  const found = [];
  const walk = (relDir) => {
    for (const entry of readdirSync(join(root, relDir), { withFileTypes: true })) {
      const rel = `${relDir}/${entry.name}`;
      if (entry.isDirectory()) {
        if (entry.name === "node_modules" || entry.name === "dist" || entry.name === "cypress" || entry.name.startsWith(".")) continue;
        walk(rel);
      } else if (isVitestTestFile(rel)) found.push(rel);
    }
  };
  if (existsSync(join(root, "test"))) walk("test");
  return found.sort();
}

/** 표(`files`)의 초 값 중앙값. 표에 없는 새 파일의 추정치다. 값이 없으면 `MIN_FILE_SEC`. */
export function medianSec(table) {
  const values = Object.values(table ?? {}).map((entry) => entry.sec).filter(Number.isFinite).sort((a, b) => a - b);
  if (values.length === 0) return MIN_FILE_SEC;
  const mid = values.length >> 1;
  return values.length % 2 ? values[mid] : (values[mid - 1] + values[mid]) / 2;
}

/**
 * 파일을 `count` 개 샤드에 LPT 로 배정한다. 같은 입력이면 항상 같은 결과다(판정에 시계·난수 없음).
 *
 * 정렬: 비용 내림차순, 같으면 경로 오름차순. 배정: 현재 합이 가장 작은 샤드(같으면 파일 수가 적은 쪽,
 * 그래도 같으면 번호가 작은 쪽). 표에 없는 파일의 비용은 표의 중앙값이다.
 *
 * @param {readonly string[]} files 중복 없는 파일 경로
 * @param {Record<string, {sec: number}>} table `.omo/test-timings.json` 의 `files`
 * @param {number} count 샤드 수
 * 메모리가 큰 파일(`heavy`)이 있고 샤드가 둘 이상이면 마지막 샤드를 워커 1개 샤드로 정해 그 파일들을 먼저 넣고,
 * 그 샤드에 들어가는 파일의 비용은 `SINGLE_WORKER_LOAD_FACTOR` 배로 얼다.
 *
 * @param {number} [overheadSec] 파일마다 더하는 고정비(초, 기본 0)
 * @param {ReadonlySet<string> | ReadonlyMap<string, unknown>} [heavy] 워커 1개로 돌아야 하는 파일
 * @returns {{ shards: { files: string[], sec: number, singleWorker: boolean }[], medianSec: number, unknown: number }}
 *   `shards[i]` 가 샤드 i+1 이다. 각 `files` 는 경로순이다.
 */
export function assignShards(files, table, count, overheadSec = 0, heavy = new Set()) {
  if (!Number.isInteger(count) || count < 1) throw new Error(`샤드 수는 1 이상의 정수여야 한다: ${count}`);
  const fallback = medianSec(table);
  let unknown = 0;
  const costOf = (file) => {
    const sec = table?.[file]?.sec;
    if (!Number.isFinite(sec)) {
      unknown += 1;
      return Math.max(fallback, MIN_FILE_SEC) + overheadSec;
    }
    return Math.max(sec, MIN_FILE_SEC) + overheadSec;
  };
  const items = [...new Set(files)].map((file) => ({ file, cost: costOf(file) }));
  items.sort((a, b) => b.cost - a.cost || (a.file < b.file ? -1 : a.file > b.file ? 1 : 0));
  const shards = Array.from({ length: count }, () => ({ files: [], sec: 0, singleWorker: false }));
  const place = (shard, file, cost) => {
    shard.files.push(file);
    shard.sec += shard.singleWorker ? cost * SINGLE_WORKER_LOAD_FACTOR : cost;
  };
  const heavyItems = count > 1 ? items.filter(({ file }) => heavy.has(file)) : [];
  if (heavyItems.length > 0) {
    const single = shards[count - 1];
    single.singleWorker = true;
    for (const { file, cost } of heavyItems) place(single, file, cost);
  }
  const placed = new Set(heavyItems.map(({ file }) => file));
  for (const { file, cost } of items) {
    if (placed.has(file)) continue;
    let best = shards[0];
    for (const shard of shards) {
      if (shard.sec < best.sec || (shard.sec === best.sec && shard.files.length < best.files.length)) best = shard;
    }
    place(best, file, cost);
  }
  for (const shard of shards) shard.files.sort();
  return { shards, medianSec: fallback, unknown };
}

/**
 * vitest 는 파일 인자를 «경로 부분 문자열(대소문자 무시)» 필터로 읽는다. 어떤 파일 경로가 다른 파일 경로를
 * 부분 문자열로 품으면 앞의 필터가 뒤 파일까지 불러와 샤드가 겹친다. 그런 쌍을 `[짧은 것, 긴 것]` 으로 돌려준다.
 * 지금 트리에서는 0쌍이어야 하고, 생기면 호출자가 해시 샤드로 물러난다.
 */
export function findFilterCollisions(files) {
  const lower = files.map((file) => file.toLowerCase());
  const pairs = [];
  for (let i = 0; i < files.length; i += 1) {
    for (let j = 0; j < files.length; j += 1) {
      if (i !== j && lower[j].includes(lower[i])) pairs.push([files[i], files[j]]);
    }
  }
  return pairs;
}

/** `.omo/test-timings.json` 을 읽는다. 없거나 깨졌으면 `null` — 호출자는 해시 샤드로 물러난다. */
export function loadTimings(path) {
  if (!existsSync(path)) return null;
  try {
    const parsed = JSON.parse(readFileSync(path, "utf8"));
    if (parsed?.version !== 1 || typeof parsed.files !== "object" || parsed.files === null) return null;
    return parsed;
  } catch {
    return null;
  }
}

/**
 * `--shard index/count` 의 파일 목록을 시간 균형으로 계산한다. 쓸 수 없으면 `{ files: null, reason }`.
 * 폴백은 호출자가 지금까지처럼 vitest 의 `--shard=` 해시 분할을 쓴다(느리지만 합집합·중복 없음이 vitest 보증).
 */
export function planVitestShard({ root = process.cwd(), index, count, timingsPath = join(root, TIMINGS_FILE) }) {
  const timings = loadTimings(timingsPath);
  if (!timings) return { files: null, reason: `${TIMINGS_FILE} 없음 또는 형식 불일치` };
  const all = listVitestTestFiles(root);
  if (all.length === 0) return { files: null, reason: "test/ 에서 시험 파일을 찾지 못함" };
  const collisions = findFilterCollisions(all);
  if (collisions.length > 0) return { files: null, reason: `경로가 다른 경로의 부분 문자열인 쌍 ${collisions.length}개 (예: ${collisions[0].join(" ⊂ ")})` };
  const overheadSec = Number.isFinite(timings.overheadSec) ? timings.overheadSec : DEFAULT_OVERHEAD_SEC;
  const plan = assignShards(all, timings.files, count, overheadSec, MEMORY_HEAVY_FILES);
  const shard = plan.shards[index - 1];
  // 빈 목록을 vitest 에 넘기면 «필터 없음» = 전체 스위트가 돈다. 절대 넘기지 않는다.
  if (!shard || shard.files.length === 0) return { files: null, reason: `샤드 ${index}/${count} 에 배정된 파일이 없음` };
  return { files: shard.files, sec: shard.sec, singleWorker: shard.singleWorker, total: all.length, unknown: plan.unknown, medianSec: plan.medianSec, overheadSec, loads: plan.shards.map((s) => s.sec) };
}

// ---- 표 생성 (scripts/update-test-timings.mjs 가 쓴다) ------------------------------------------------

/** verify-gates 의 testsGate 와 같은 정규화: 절대 경로 → `test/...`. */
export function normalizeTestPath(name) {
  const slashed = String(name ?? "").split("\\").join("/");
  const index = slashed.indexOf("/test/");
  return index >= 0 ? slashed.slice(index + 1) : slashed;
}

/**
 * 여러 회차의 vitest JSON `testResults` 를 파일별 평균 초로 합친다.
 * 통과한 회차가 있으면 그 값만 평균한다(실패·시간 초과 회차는 값이 부풀거나 잘려 있다). 통과한 회차가 하나도 없는 파일은
 * 실패 회차 값으로 평균한다 — 계속 빨간 파일도 시간을 먹으므로 표에서 빼면 중앙값으로 과소평가된다.
 *
 * @param {readonly (readonly {name: string, startTime: number, endTime: number, status: string}[])[]} runs
 *   회차마다 그 회차 모든 샤드의 `testResults` 를 이어 붙인 배열
 * @returns {Record<string, {sec: number, n: number}>} 경로순, 초는 소수 첫째 자리
 */
export function mergeTimingRuns(runs) {
  const perFile = new Map();
  for (const results of runs) {
    for (const entry of results) {
      const sec = (entry.endTime - entry.startTime) / 1000;
      if (!Number.isFinite(sec) || sec < 0) continue;
      const file = normalizeTestPath(entry.name);
      const slot = perFile.get(file) ?? { passed: [], other: [] };
      (entry.status === "passed" ? slot.passed : slot.other).push(sec);
      perFile.set(file, slot);
    }
  }
  const files = {};
  for (const file of [...perFile.keys()].sort()) {
    const { passed, other } = perFile.get(file);
    const used = passed.length > 0 ? passed : other;
    const mean = used.reduce((sum, sec) => sum + sec, 0) / used.length;
    files[file] = { sec: Math.round(mean * 10) / 10, n: used.length };
  }
  return files;
}

/**
 * 파일 하나의 고정비(import·수집)를 잰다: 같은 샤드 리포트 안에서 시작 시각순으로 앞 파일 끝 → 다음 파일 시작
 * 간격들의 중앙값(초, 소수 첫째 자리). 샤드 안 파일은 워커 1개에서 차례로 돈다(겹침 0 실측).
 *
 * @param {readonly (readonly {startTime: number, endTime: number}[])[]} shardReports 샤드마다 `testResults`
 * @returns {number | null} 간격이 없으면 null
 */
export function measureOverheadSec(shardReports) {
  const gaps = [];
  for (const results of shardReports) {
    const sorted = [...results].sort((a, b) => a.startTime - b.startTime);
    for (let i = 1; i < sorted.length; i += 1) {
      const gap = (sorted[i].startTime - sorted[i - 1].endTime) / 1000;
      if (Number.isFinite(gap) && gap >= 0) gaps.push(gap);
    }
  }
  if (gaps.length === 0) return null;
  gaps.sort((a, b) => a - b);
  return Math.round(gaps[gaps.length >> 1] * 10) / 10;
}

/**
 * 이번 회차들에서 리포트를 못 남긴 파일의 값을 이전 표에서 이어받는다.
 *
 * 러너째 죽는 샤드(2026-12 ci-full 샤드 20: «hosted runner lost communication», 리포트 0개)의 파일은
 * 새 측정이 없다. 표에서 빠지면 중앙값으로 추정돼 그 샤드가 또 과소평가된다. 지금 트리에 없는 파일은 버린다.
 *
 * @param {Record<string, {sec: number, n: number}>} fresh 이번 회차들로 만든 표
 * @param {Record<string, {sec: number, n: number}> | null | undefined} previous 이전 표의 `files`
 * @param {readonly string[]} existing 지금 트리의 시험 파일(`listVitestTestFiles`)
 * @returns {{ files: Record<string, {sec: number, n: number}>, carried: string[] }} 경로순 표와 이어받은 파일
 */
export function carryOverTimings(fresh, previous, existing) {
  const files = { ...fresh };
  const carried = [];
  for (const file of existing) {
    if (files[file] || !Number.isFinite(previous?.[file]?.sec)) continue;
    files[file] = previous[file];
    carried.push(file);
  }
  const live = new Set(existing);
  const sorted = {};
  for (const file of Object.keys(files).sort()) if (live.has(file)) sorted[file] = files[file];
  return { files: sorted, carried };
}
