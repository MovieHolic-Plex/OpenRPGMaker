import { mkdirSync, readFileSync, renameSync, rmSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { basename, dirname, join } from "node:path";

/**
 * Codex 백엔드는 요청 헤더 `version` 및 쿼리 `client_version`으로 모델 목록과 호출 허용 범위를 거른다.
 * 설치된 pi-catalog 17.4 는 `0.144.1` 을 박아 보내며, 실측 기준 버전별 게이트는 다음과 같다:
 * - `0.144.1` → gpt-5.6 계열까지만
 * - `0.155.1` → gpt-6-astra·gpt-6-sol·gpt-6-luna
 * - `0.160.0` → gpt-6.1-sol
 * - `0.170.0` → gpt-6.2-sol·gpt-6.2-astra
 * - `0.177.0` → gpt-6.3-astra (2026-12-13 실측: minimal_client_version=0.177.0, npm latest 0.177.4)
 *
 * 바닥 상수(OPRN_CODEX_CLIENT_VERSION)만 고정하면 OpenAI 가 새 모델의 minimal_client_version 을 올릴 때마다
 * 「목록 새로고침」을 눌러도 새 모델이 영영 보이지 않는다. 그래서 동반 서비스가 npm `@openai/codex/latest` 와
 * 로컬 `~/.codex/models_cache.json` 에서 최신 안정 버전을 동적으로 확인해 공유 캐시(`~/.oprn/codex-client-version.json`)에
 * 남기고, 목록 조회(`liveModelList.ts`)와 추론 워커(`ohMyPiPiAiRuntime.ts`·`piAgentRuntime.ts`)가 같은 최신 버전을 쓴다.
 *
 * HTTP(SSE) 요청의 `version` 헤더만 여기서 올린다. 웹소켓 핸드셰이크 헤더는 fetch 를 거치지 않으므로
 * 새 모델은 ohMyPiModel 에서 preferWebsockets:false 로 SSE 를 쓰게 한다.
 */
export const OPRN_CODEX_CLIENT_VERSION = "0.177.4";

export const CODEX_NPM_LATEST_URL = "https://registry.npmjs.org/@openai/codex/latest";
export const CODEX_VERSION_CACHE_TTL_MS = 6 * 60 * 60_000;
const CODEX_NPM_TIMEOUT_MS = 3_000;
const DISK_POLL_INTERVAL_MS = 15_000;
const STABLE_SEMVER = /^(\d+)\.(\d+)\.(\d+)$/u;

type FetchLike = (input: string, init?: RequestInit) => Promise<Response>;

let memoryVersion: string | undefined;
let lastRegistryCheckAt = 0;
let lastDiskReadAt = 0;
let diskVersion: string | undefined;
let inflightResolve: Promise<string> | undefined;

export function isStableCodexVersion(value: unknown): value is string {
  return typeof value === "string" && STABLE_SEMVER.test(value.trim());
}

export function compareCodexVersions(a: string, b: string): number {
  const ma = STABLE_SEMVER.exec(a.trim());
  const mb = STABLE_SEMVER.exec(b.trim());
  if (!ma && !mb) return 0;
  if (!ma) return -1;
  if (!mb) return 1;
  for (let i = 1; i <= 3; i += 1) {
    const diff = Number(ma[i]) - Number(mb[i]);
    if (diff !== 0) return diff;
  }
  return 0;
}

export function maxCodexVersion(...candidates: ReadonlyArray<unknown>): string {
  let best = OPRN_CODEX_CLIENT_VERSION;
  for (const raw of candidates) {
    if (!isStableCodexVersion(raw)) continue;
    const clean = raw.trim();
    if (compareCodexVersions(clean, best) > 0) best = clean;
  }
  return best;
}

function defaultCachePath(): string | null {
  if (process.env.OPRN_CODEX_VERSION_CACHE_PATH) return process.env.OPRN_CODEX_VERSION_CACHE_PATH;
  // 단위 테스트(VITEST)에서는 명시적 경로를 주지 않는 한 개발자 홈 캐시를 읽거나 덮어쓰지 않는다.
  if (process.env.VITEST) return null;
  return join(homedir(), ".oprn", "codex-client-version.json");
}

function localCodexModelsCachePath(): string | null {
  if (process.env.VITEST && !process.env.CODEX_HOME) return null;
  return join(process.env.CODEX_HOME ?? join(homedir(), ".codex"), "models_cache.json");
}

function readCachedDiskVersion(now: number): { version?: string; fetchedAt?: number } {
  let best: string | undefined;
  let fetchedAt: number | undefined;
  const cachePath = defaultCachePath();
  if (cachePath) {
    try {
      const parsed = JSON.parse(readFileSync(cachePath, "utf8")) as { version?: unknown; fetchedAt?: unknown };
      if (isStableCodexVersion(parsed.version)) best = maxCodexVersion(best, parsed.version);
      if (typeof parsed.fetchedAt === "number" && Number.isFinite(parsed.fetchedAt)) fetchedAt = parsed.fetchedAt;
    } catch { /* 캐시 파일 없음 또는 손상 */ }
  }
  const codexCachePath = localCodexModelsCachePath();
  if (codexCachePath) {
    try {
      const parsed = JSON.parse(readFileSync(codexCachePath, "utf8")) as { client_version?: unknown };
      if (isStableCodexVersion(parsed.client_version)) best = maxCodexVersion(best, parsed.client_version);
    } catch { /* 로컬 Codex CLI 캐시 없음 */ }
  }
  lastDiskReadAt = now;
  diskVersion = best;
  return { ...(best ? { version: best } : {}), ...(fetchedAt !== undefined ? { fetchedAt } : {}) };
}

function writeCachedDiskVersion(version: string, fetchedAt: number): void {
  const cachePath = defaultCachePath();
  if (!cachePath) return;
  const dir = dirname(cachePath);
  const tmpPath = join(dir, `.${basename(cachePath)}.${process.pid}.${Date.now()}.${Math.random().toString(16).slice(2, 10)}.tmp`);
  try {
    mkdirSync(dir, { recursive: true });
    writeFileSync(tmpPath, `${JSON.stringify({ version, fetchedAt })}\n`, { encoding: "utf8", mode: 0o600 });
    renameSync(tmpPath, cachePath);
  } catch {
    try { rmSync(tmpPath, { force: true }); } catch { /* 임시 파일 정리 실패는 무시 */ }
    /* 디스크 저장 실패는 무시하고 메모리·프로세스 간 전달 값으로 계속 간다 */
  }
}

/**
 * 호스트 프로세스가 해소한 최신 Codex 클라이언트 버전을 현재 프로세스(추론 워커) 메모리에 즉시 반영한다.
 * 디스크 캐시 쓰기가 실패하거나 15초 폴링 주기 전이어도 요청 직전에 최신 `version` 헤더가 보장된다.
 */
export function noteCodexClientVersion(version: unknown): string {
  const next = maxCodexVersion(OPRN_CODEX_CLIENT_VERSION, memoryVersion, version);
  memoryVersion = next;
  return next;
}

/**
 * 현재 프로세스가 Codex 백엔드 요청(`version` 헤더)에 실을 클라이언트 버전.
 * 바닥 상수·메모리·공유 캐시 파일·로컬 `~/.codex/models_cache.json` 중 가장 높은 안정 semver 를 돌려준다.
 */
export function getCodexClientVersion(now = Date.now()): string {
  if (now - lastDiskReadAt >= DISK_POLL_INTERVAL_MS || lastDiskReadAt === 0) {
    readCachedDiskVersion(now);
  }
  return maxCodexVersion(OPRN_CODEX_CLIENT_VERSION, memoryVersion, diskVersion);
}

async function fetchLatestCodexNpmVersion(fetchImpl: FetchLike): Promise<string | undefined> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(Object.assign(new Error("timeout"), { name: "TimeoutError" })), CODEX_NPM_TIMEOUT_MS);
  try {
    const response = await fetchImpl(CODEX_NPM_LATEST_URL, {
      method: "GET",
      headers: { Accept: "application/json" },
      signal: controller.signal,
    });
    if (!response.ok) return undefined;
    const json = await response.json().catch(() => null) as { version?: unknown } | null;
    return isStableCodexVersion(json?.version) ? json.version.trim() : undefined;
  } catch {
    return undefined;
  } finally {
    clearTimeout(timer);
  }
}

/**
 * 목록 조회·새로고침 전에 최신 Codex 클라이언트 버전을 확보한다.
 * - `fresh: true`(수동 「목록 새로고침」) 또는 6시간 경과 시 npm `@openai/codex/latest` 를 짧게(3초 상한) 조회한다.
 * - 실패·오프라인이어도 던지지 않고 바닥 상수·로컬 캐시 중 최댓값으로 안전하게 물러난다.
 */
export async function resolveCodexClientVersion(options: {
  readonly fresh?: boolean;
  readonly fetchImpl?: FetchLike;
  readonly now?: () => number;
  readonly allowRegistry?: boolean;
} = {}): Promise<string> {
  const now = (options.now ?? Date.now)();
  const disk = readCachedDiskVersion(now);
  const localBest = maxCodexVersion(OPRN_CODEX_CLIENT_VERSION, memoryVersion, disk.version);
  memoryVersion = localBest;

  const allowRegistry = options.allowRegistry ?? (!process.env.VITEST || options.fetchImpl !== undefined);
  const effectiveCheckedAt = Math.max(lastRegistryCheckAt, disk.fetchedAt ?? 0);
  if (!allowRegistry || (!options.fresh && effectiveCheckedAt > 0 && now - effectiveCheckedAt < CODEX_VERSION_CACHE_TTL_MS)) {
    return localBest;
  }
  if (inflightResolve) return inflightResolve;

  const fetchImpl = options.fetchImpl ?? ((input, init) => fetch(input, init));
  const job = (async () => {
    const remote = await fetchLatestCodexNpmVersion(fetchImpl);
    const resolved = maxCodexVersion(localBest, memoryVersion, remote);
    memoryVersion = resolved;
    diskVersion = resolved;
    lastDiskReadAt = now;
    if (remote) {
      lastRegistryCheckAt = now;
      writeCachedDiskVersion(resolved, now);
    }
    return resolved;
  })().finally(() => {
    inflightResolve = undefined;
  });
  inflightResolve = job;
  return job;
}

export function resetCodexClientVersionCacheForTests(): void {
  memoryVersion = undefined;
  lastRegistryCheckAt = 0;
  lastDiskReadAt = 0;
  diskVersion = undefined;
  inflightResolve = undefined;
}

function isCodexBackend(input: Parameters<typeof fetch>[0]): boolean {
  const raw = typeof input === "string" ? input : input instanceof URL ? input.href : input.url;
  try {
    const url = new URL(raw);
    return url.hostname === "chatgpt.com" && url.pathname.startsWith("/backend-api/codex");
  } catch {
    return false;
  }
}

/** Codex 백엔드로 가는 요청에만 최신 클라이언트 버전을 싣는다. 다른 주소는 그대로 통과시킨다. */
export function codexVersionFetch(base: typeof fetch = fetch): typeof fetch {
  const wrapped = (input: Parameters<typeof fetch>[0], init?: Parameters<typeof fetch>[1]) => {
    if (!isCodexBackend(input)) return base(input, init);
    const headers = new Headers(init?.headers ?? (input instanceof Request ? input.headers : undefined));
    headers.set("version", getCodexClientVersion());
    return base(input, { ...init, headers });
  };
  return Object.assign(wrapped, base) as typeof fetch;
}
