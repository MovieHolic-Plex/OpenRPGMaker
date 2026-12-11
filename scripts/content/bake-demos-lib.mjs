// scripts/content/bake-demos-lib.mjs
// Pure helpers & BGM sync shared by bake-flagship-demos.mjs and bake-flagship-demos.mts.
import { createHash } from "node:crypto";
import {
  copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync,
  renameSync, rmSync, statSync, utimesSync, writeFileSync,
} from "node:fs";
import { availableParallelism, totalmem } from "node:os";
import { join } from "node:path";

export const DEMO_ENTRY_FILES = Object.freeze({
  "chrono-bell": "src/project/flagship/chronoBell.ts",
  "emerald-crown": "src/project/flagship/emeraldCrown.ts",
  "shitamachi-fourth-season": "src/project/flagship/shitamachiFourthSeason.ts",
  "first-love": "src/project/flagship/firstLove.ts",
  "maou-konbini": "src/project/flagship/maouKonbini.ts",
  "storm-bastion": "src/project/flagship/stormBastion.ts",
});

/** Order heaviest demo first so worker pools start the critical path immediately. */
export const DEMO_WEIGHT_ORDER = Object.freeze([
  "chrono-bell",
  "first-love",
  "emerald-crown",
  "shitamachi-fourth-season",
  "maou-konbini",
  "storm-bastion",
]);

/** 헤드리스 데모 굽기가 실행하지 않거나 컴파일 때 사라지는 경로(캐시 키에서 제외). */
const DEMO_CACHE_IGNORED_PREFIXES = Object.freeze([
  "electron/",
  "src/editor/",
  "src/start/",
  "src/player/",
  "src/ai/",
  "src/app/",
  "src/styles/",
  "src/project/persistence/",
  "src/project/types/",
]);

/** `src/project/types/` 아래지만 런타임 상수·함수를 내보내 직렬화/데모 굽기에 직접 영향을 주는 파일. */
const DEMO_CACHE_RUNTIME_TYPE_FILES = new Set([
  "src/project/types/base.ts",
  "src/project/types/events.ts",
  "src/project/types/conceptBundle.ts",
]);

/** `OPRN_BAKE_DEMOS_CACHE_SCOPE=flagship` 일 때 데모 산출물을 실제로 바꾸는 핵심 경로만 추적한다. */
const DEMO_CACHE_FLAGSHIP_PREFIXES = Object.freeze([
  "src/project/flagship/",
  "src/project/io/",
  "src/project/export/",
  "src/project/defaults/",
  "src/project/worldGen/",
  "src/assets/bundled",
  "scripts/content/bake-",
]);

const DEMO_CACHE_FLAGSHIP_EXACT = new Set([
  "tsconfig.json",
  "assets/bgm-release-v1.json",
]);

/** PR ci-fast 조건부 bake:demos 가드가 추가로 감시하는 번들 타일셋 JSON·에디터 데모 빌더·실행 가능한 src/project 코어 모듈. */
const PR_DEMO_BAKE_ASSET_PATTERN = /^src\/assets\/[^/]+(?:Tileset|Sheet|Looks|Spec)\.json$/u;
const PR_DEMO_BAKE_EXTRA_PREFIXES = Object.freeze([
  "src/editor/tools/",
]);
const PR_DEMO_BAKE_EXTRA_EXACT = new Set([
  "src/editor/lootFeedback.ts",
]);

/**
 * PR 변경 파일 목록을 보고 ci-fast 단계에서 대표 데모 굽기(`bake:demos --no-bgm`)를 돌려야 하는지 판정한다.
 * 타일셋·데모·에디터 빌더 도구·실행 가능한 src/project 코어와 무관한 일반 UI/문서/타입 전용 PR 은 0초 건너뛴다.
 */
export function shouldRunPrDemoBake(changedFiles = []) {
  const matchedFiles = [];
  for (const raw of changedFiles ?? []) {
    const normalized = String(raw ?? "").replace(/\\/g, "/").replace(/^\.\//, "").trim();
    if (!normalized) continue;
    if (
      isDemoCacheInputRelevant(normalized, "flagship")
      || (normalized.startsWith("src/project/") && isDemoCacheInputRelevant(normalized, "graph"))
      || PR_DEMO_BAKE_ASSET_PATTERN.test(normalized)
      || PR_DEMO_BAKE_EXTRA_PREFIXES.some((prefix) => normalized.startsWith(prefix))
      || PR_DEMO_BAKE_EXTRA_EXACT.has(normalized)
    ) {
      matchedFiles.push(normalized);
    }
  }
  return { run: matchedFiles.length > 0, matchedFiles };
}

export function resolveDemoCacheScope(raw = process.env.OPRN_BAKE_DEMOS_CACHE_SCOPE) {
  return String(raw ?? "").trim().toLowerCase() === "flagship" ? "flagship" : "graph";
}

/**
 * 데모 캐시 키에 포함할 입력 파일인지 판정한다.
 * - `graph`(기본): 런타임과 무관한 Electron·에디터·타입 정의 경로만 빼고 의존 그래프 전체를 해시한다.
 * - `flagship`(고속 데스크톱 릴리스): 데모 정의·직렬화·웹 내보내기·번들 타일셋 경로만 해시해
 *   에디터 UI·DB 패널·업데이터 수정으로 chrono-bell(8분)이 매번 캐시 미스 나는 일을 막는다.
 */
export function isDemoCacheInputRelevant(relPath, scope = "graph") {
  const normalized = String(relPath ?? "").replace(/\\/g, "/").replace(/^\.\//, "");
  if (!normalized) return false;
  const isRuntimeTypeFile = DEMO_CACHE_RUNTIME_TYPE_FILES.has(normalized);
  if (!isRuntimeTypeFile && DEMO_CACHE_IGNORED_PREFIXES.some((prefix) => normalized.startsWith(prefix))) return false;
  if (scope !== "flagship") return true;
  if (isRuntimeTypeFile) return true;
  if (DEMO_CACHE_FLAGSHIP_EXACT.has(normalized)) return true;
  return DEMO_CACHE_FLAGSHIP_PREFIXES.some((prefix) => normalized.startsWith(prefix));
}

const BGM_CDN = "https://cheapcdn.sgp1.cdn.digitaloceanspaces.com/rpg-zzu/bgm/v1/";
const GIB = 1024 * 1024 * 1024;

/**
 * Hash package-lock.json while ignoring the root project's own release version bump
 * (`version` and `packages[""].version`). Any dependency change still changes the hash,
 * whereas `chore(release): vX.Y.Z` no longer invalidates every cached demo.
 */
export function normalizePackageLockForHash(rawText) {
  try {
    const parsed = JSON.parse(rawText);
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) return rawText;
    const copy = { ...parsed };
    delete copy.version;
    if (copy.packages && typeof copy.packages === "object" && copy.packages[""] && typeof copy.packages[""] === "object") {
      const rootPkg = { ...copy.packages[""] };
      delete rootPkg.version;
      copy.packages = { ...copy.packages, "": rootPkg };
    }
    return JSON.stringify(copy);
  } catch {
    return rawText;
  }
}

/**
 * Read effective Linux cgroup v2 CPU and memory limits by walking from the
 * process's cgroup path up to the cgroup root. Returns `{ cpuLimit, memLimitBytes }`
 * with `null` for any unlimited or unavailable metric.
 */
export function readCgroupResourceLimits({
  procCgroupPath = "/proc/self/cgroup",
  cgroupRoot = "/sys/fs/cgroup",
  readText = (filePath) => {
    try {
      return readFileSync(filePath, "utf8");
    } catch {
      return null;
    }
  },
} = {}) {
  const dirs = [];
  const procText = readText(procCgroupPath);
  if (typeof procText === "string") {
    for (const rawLine of procText.split(/\r?\n/)) {
      const match = /^0::(.*)$/.exec(rawLine.trim());
      if (!match) continue;
      const segments = match[1].trim().split("/").filter((seg) => seg && seg !== "." && seg !== "..");
      for (let i = segments.length; i >= 1; i -= 1) {
        dirs.push(join(cgroupRoot, ...segments.slice(0, i)));
      }
      break;
    }
  }
  dirs.push(cgroupRoot);

  let memLimitBytes = null;
  let cpuLimit = null;

  for (const dir of dirs) {
    const memRaw = readText(join(dir, "memory.max"));
    if (typeof memRaw === "string") {
      const trimmed = memRaw.trim();
      if (/^\d+$/.test(trimmed)) {
        const parsed = Number(trimmed);
        if (Number.isFinite(parsed) && parsed > 0) {
          memLimitBytes = memLimitBytes === null ? parsed : Math.min(memLimitBytes, parsed);
        }
      }
    }
    const cpuRaw = readText(join(dir, "cpu.max"));
    if (typeof cpuRaw === "string") {
      const [quotaRaw, periodRaw] = cpuRaw.trim().split(/\s+/);
      if (/^\d+$/.test(quotaRaw ?? "") && /^\d+$/.test(periodRaw ?? "")) {
        const quota = Number(quotaRaw);
        const period = Number(periodRaw);
        if (Number.isFinite(quota) && Number.isFinite(period) && quota > 0 && period > 0) {
          const cpus = Math.max(1, Math.floor(quota / period));
          cpuLimit = cpuLimit === null ? cpus : Math.min(cpuLimit, cpus);
        }
      }
    }
  }

  return { cpuLimit, memLimitBytes };
}

/**
 * Choose safe worker concurrency for parallel demo baking based on CPU cores and RAM,
 * respecting Linux cgroup v2 caps (e.g., systemd runner MemoryMax/CPUQuota) so workers
 * do not trigger cgroup OOM kills on shared self-hosted runners.
 * Each demo worker can temporarily peak around 4–8 GiB when building large demos.
 */
export function computeDemoConcurrency({
  missCount,
  cpuCount,
  totalMemBytes,
  cgroupLimits,
  envConcurrency = process.env.OPRN_BAKE_DEMOS_CONCURRENCY,
} = {}) {
  if (!Number.isFinite(missCount) || missCount <= 0) return 1;
  const override = envConcurrency !== undefined && envConcurrency !== "" ? Number(envConcurrency) : NaN;
  if (Number.isInteger(override) && override >= 1) return Math.min(missCount, override);
  const autoLimits = cgroupLimits !== undefined
    ? cgroupLimits
    : (cpuCount === undefined || totalMemBytes === undefined ? readCgroupResourceLimits() : null);
  const rawCpu = cpuCount ?? availableParallelism();
  const rawMem = totalMemBytes ?? totalmem();
  const effectiveCpu = autoLimits?.cpuLimit ? Math.min(rawCpu, autoLimits.cpuLimit) : rawCpu;
  const effectiveMem = autoLimits?.memLimitBytes ? Math.min(rawMem, autoLimits.memLimitBytes) : rawMem;
  const byCpu = Math.max(1, Math.floor(effectiveCpu / 4));
  const byRam = Math.max(1, Math.floor(effectiveMem / (12 * GIB)));
  return Math.min(missCount, Math.max(1, Math.min(5, byCpu, byRam)));
}

/** Order demos heaviest-first so the critical-path demo starts immediately. */
export function sortDemosByWeight(demoIds) {
  const rank = new Map(DEMO_WEIGHT_ORDER.map((id, index) => [id, index]));
  return [...demoIds].sort((a, b) => (rank.get(a) ?? 999) - (rank.get(b) ?? 999));
}

/**
 * Keep the N newest cache entries per demo ID under `<cacheDir>/v2/<id>-<64hex>`,
 * and prune legacy monolithic 64-hex directories down to at most 1 entry.
 */
export function prunePerDemoCache(cacheDir, keepPerDemo = 3) {
  const v2Dir = join(cacheDir, "v2");
  if (existsSync(v2Dir)) {
    const byDemo = new Map();
    for (const entry of readdirSync(v2Dir, { withFileTypes: true })) {
      if (!entry.isDirectory()) continue;
      const match = /^(.+)-([a-f0-9]{64})$/.exec(entry.name);
      if (!match) continue;
      const demoId = match[1];
      const fullPath = join(v2Dir, entry.name);
      const list = byDemo.get(demoId) ?? [];
      list.push({ path: fullPath, mtime: statSync(fullPath).mtimeMs });
      byDemo.set(demoId, list);
    }
    for (const list of byDemo.values()) {
      list.sort((a, b) => b.mtime - a.mtime);
      for (const { path } of list.slice(keepPerDemo)) rmSync(path, { recursive: true, force: true });
    }
  }
  if (existsSync(cacheDir)) {
    const legacy = readdirSync(cacheDir, { withFileTypes: true })
      .filter((dir) => dir.isDirectory() && /^[a-f0-9]{64}$/.test(dir.name))
      .map(({ name }) => ({ path: join(cacheDir, name), mtime: statSync(join(cacheDir, name)).mtimeMs }))
      .sort((a, b) => b.mtime - a.mtime);
    for (const { path } of legacy.slice(1)) rmSync(path, { recursive: true, force: true });
  }
}

const sha256Hex = (bytes) => createHash("sha256").update(bytes).digest("hex");

/**
 * Copy or download catalog BGM tracks referenced by baked demos into `<outDir>/assets/cc0/audio/catalog`.
 * Uses an optional content-addressed cache under `<cacheDir>/bgm/<sha256>.mp3` and parallel CDN downloads.
 */
export async function syncDemoBgm({ root, outDir, demoIds, cacheDir = null, concurrency = 6 }) {
  const demosDir = join(outDir, "demos");
  const manifest = JSON.parse(readFileSync(join(root, "assets/bgm-release-v1.json"), "utf8"));
  const used = new Map();
  for (const id of demoIds) {
    const file = join(demosDir, `${id}.project.json`);
    if (!existsSync(file)) continue;
    const text = readFileSync(file, "utf8");
    for (const track of manifest.tracks) {
      if (text.includes(`"${track.id}"`)) used.set(track.fileName, track);
    }
  }
  const bgmDir = join(outDir, "assets/cc0/audio/catalog");
  mkdirSync(bgmDir, { recursive: true });
  const bgmCacheDir = cacheDir ? join(cacheDir, "bgm") : null;
  if (bgmCacheDir) mkdirSync(bgmCacheDir, { recursive: true });

  let copied = 0;
  let cached = 0;
  let downloaded = 0;
  const toDownload = [];
  const now = new Date();

  for (const track of used.values()) {
    const target = join(bgmDir, track.fileName);
    if (existsSync(target) && sha256Hex(readFileSync(target)) === track.sha256) continue;
    const local = join(root, "public/assets/cc0/audio/catalog", track.fileName);
    if (existsSync(local) && sha256Hex(readFileSync(local)) === track.sha256) {
      copyFileSync(local, target);
      copied += 1;
      continue;
    }
    if (bgmCacheDir) {
      const cachedFile = join(bgmCacheDir, `${track.sha256}.mp3`);
      if (existsSync(cachedFile) && sha256Hex(readFileSync(cachedFile)) === track.sha256) {
        copyFileSync(cachedFile, target);
        try { utimesSync(cachedFile, now, now); } catch { /* ignore */ }
        cached += 1;
        continue;
      }
    }
    toDownload.push(track);
  }

  let cursor = 0;
  const workers = Array.from({ length: Math.min(concurrency, toDownload.length) }, async () => {
    while (cursor < toDownload.length) {
      const track = toDownload[cursor++];
      const target = join(bgmDir, track.fileName);
      const response = await fetch(BGM_CDN + encodeURIComponent(track.fileName));
      if (!response.ok) throw new Error(`데모 BGM 을 받지 못했습니다: ${track.fileName} (${response.status})`);
      const bytes = new Uint8Array(await response.arrayBuffer());
      if (bytes.byteLength !== track.bytes || sha256Hex(bytes) !== track.sha256) {
        throw new Error(`데모 BGM 해시가 다릅니다: ${track.fileName}`);
      }
      writeFileSync(target, bytes);
      if (bgmCacheDir) {
        const cachedFile = join(bgmCacheDir, `${track.sha256}.mp3`);
        const temp = `${cachedFile}.${process.pid}.${Math.random().toString(16).slice(2)}.tmp`;
        try {
          writeFileSync(temp, bytes);
          renameSync(temp, cachedFile);
        } catch {
          rmSync(temp, { force: true });
        }
      }
      downloaded += 1;
    }
  });
  await Promise.all(workers);

  const present = used.size - copied - cached - downloaded;
  console.log(`demo bgm: ${used.size} tracks (copied ${copied}, cached ${cached}, downloaded ${downloaded}, already present ${present})`);
  return { total: used.size, copied, cached, downloaded, present };
}
