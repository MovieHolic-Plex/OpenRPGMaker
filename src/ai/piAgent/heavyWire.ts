// 브라우저 → 호스트 Pi 실행 요청의 무거운 키 해시 전송.
//
// 요청마다 프로젝트 전체를 싣던 것을, 타일셋·DB·에셋은 SHA-256 해시로만 보내고 호스트가 처음 보는 내용만 받게 바꾼다
// (호스트 캐시: scripts/lib/piRunRelay.mjs). 2026-09-27 실측: 새 몬스터 수집 프로젝트 첫 요청 151MB 중 150MB 가 이 셋이었다.
// 브라우저는 보낸 해시를 기억한다 — 같은 호스트에 같은 내용이면 두 번째 요청부터 몸통이 수 MB 로 준다.
// 호스트가 캐시를 잃었으면(재시작·축출) 409 heavy-missing 을 돌려주고, 그 해시의 내용만 다시 보낸다.

import type { Project, TilesetDef } from "@/project/types";
import { assetsJsonPieces, entryJsonPieces, sharedDictionaryJsonPieces, stringifyAssets, stringifySharedDictionary } from "@/project/io/sharedDictionaryJson";
import { bundledTilesetDiffView, bundledTilesetDiffViewForPendingDefault, preloadPendingLazyBundledTilesets } from "@/project/bundledTilesetDiff";
import { bundledTilesetDefinitionReady, preloadBundledTilesetDefinitions } from "@/project/defaults/defaultAssets";
import { isPendingLazyTileset } from "@/project/bundledTilesetLazy";
import { hasPendingDefaultTilesets, pendingDefaultTilesetBuilder } from "@/project/defaults/lazyDefaultTilesets";
import { isTrustedSharedEntry, jsonContentDigest, trustSharedProjectEntries, withTrustedSharedEntries } from "@/project/persistence/core/contentDigest";
import { seedBundledTilesetDigests } from "@/project/bundledTilesetDigests";
import { sha256HexPiecesSliced } from "@/util/sha256";
import { yieldToTask } from "@/util/yieldToTask";

export const PI_HEAVY_PROJECT_KEYS = ["tilesets", "database", "assets"] as const;
export type PiHeavyProjectKey = (typeof PI_HEAVY_PROJECT_KEYS)[number];

/** 이 크기보다 작은 키는 해시로 바꾸지 않는다 — 해시 계산·왕복이 몸통보다 비싸다. */
const MIN_HEAVY_BYTES = 256 * 1024;

export interface HeavyWireBody {
  readonly [key: string]: unknown;
  readonly project: Project;
  readonly heavy?: Partial<Record<PiHeavyProjectKey, string>>;
  readonly heavyBlobs?: Record<string, string>;
}

export interface HeavyWirePlan {
  /** 무거운 키를 비운 요청 몸통의 뼈대. */
  readonly body: HeavyWireBody;
  /** 해시 → 그 키의 내용. 호스트가 모른다고 하면 그때 글을 만들어 보낸다(withHeavyBlobs). */
  readonly blobs: ReadonlyMap<string, HeavySource>;
}

export interface HeavySource {
  readonly key: PiHeavyProjectKey;
  readonly value: object;
  readonly inlineBundledTilesets?: boolean;
}

/** 호스트(오리진)별로 이미 보낸 해시. 호스트가 잃었으면 409 로 알려 준다 — 이 표는 추측일 뿐 권위가 아니다. */
const sentByOrigin = new Map<string, Set<string>>();
/** 번들 타일셋 차이 복원을 지원하지 않는 옛 워커(stale bundle) 오리진. */
const tilesetDiffsUnsupportedOrigins = new Set<string>();

/**
 * 글(또는 이어 붙일 조각들)의 SHA-256. 한 번에 UTF-8 배열로 만들어 crypto.subtle 에 넘기지 않고 조각째 흘리며 12ms 마다 양보한다.
 * 왜(2026-11-30 실측, 91MB 프로젝트 첫 전송): 타일셋 글 약 7천만 자의 인코딩(약 0.5s)·subtle 복사(약 0.3s)가 한 덩어리로 메인 스레드를 세웠다.
 */
async function sha256Hex(text: string | Iterable<string>): Promise<string> {
  return (await sha256HexPiecesSliced(typeof text === "string" ? [text] : text, yieldToTask)).hex;
}

/**
 * 요청을 해시 전송으로 바꾼다. crypto.subtle 이 없는 환경(비보안 컨텍스트)이면 그대로 둔다 — 예전 전송과 같다.
 * 같은 객체를 두 번 해시하지 않게 WeakMap 에 기억한다(체크포인트가 무거운 키 객체를 그대로 물려준다).
 *
 * 해시만 기억하고 글은 쥐지 않는다. 글(새 프로젝트 기본 자료 타일셋·자산 약 48M자, 두 바이트 문자열이라 약 96MB)은 호스트가
 * 그 해시를 모른다고 할 때(409)만 필요한데, 쥐고 있으면 조수를 한 번 부른 뒤로 렌더러 힙에 계속 남았다
 * (2026-10-05 스트레스 실측: 턴 시작 뒤 렌더러 1GB+ 중 이 기억이 약 210MB — 당시 hashMemo·lastByKey 가 같은 글을 둘 다 쥐는 순간 포함).
 * 409 때 다시 만드는 글은 항목 글 기억으로 조립돼 싸다(sharedDictionaryJson).
 */
const hashMemo = new WeakMap<object, string>();
/** `heavyJsonPieces(key, value)` / `heavyJson(key, value)` 에서 직접 계산해 키 순서까지 일치함이 보장된 해시. */
const exactHashMemo = new WeakMap<object, string>();
/**
 * 키마다 최근 해시와 그 내용 요약(작은 LRU). 사전 객체는 적용마다 새로 만들어져(스토어 복제) 위 기억이 빗나가도,
 * 내용 요약(`jsonContentDigest`: 노드 기억 — 공유 항목은 대조도 건너뛴다)이 같으면 해시를 다시 만들지 않는다.
 * 요약이 같다 ⇔ 키 순서만 다를 수 있는 같은 내용이다. 순서가 달라 글의 해시가 달라졌으면 보낼 때 알아채 새 해시로 보낸다(withHeavyBlobs).
 * 한 칸만 두면 내용이 두 판 사이를 오갈 때(되돌리기·체크포인트 거절) 매번 전체 글을 다시 만들었다 — 몇 판을 기억한다.
 */
const RECENT_PER_KEY = 8;
const recentByKey = new Map<PiHeavyProjectKey, Map<string, string>>();

const PENDING_DEFAULT_REF = Symbol("pending-default-tileset");
interface EntryRefSnapshot {
  readonly keys: readonly string[];
  readonly refs: readonly unknown[];
  readonly hash: string;
}
const recentRefsByKey = new Map<PiHeavyProjectKey, EntryRefSnapshot[]>();

function captureEntryRefs(key: PiHeavyProjectKey, value: object): { readonly keys: readonly string[]; readonly refs: readonly unknown[] } | null {
  if (key === "tilesets") {
    const dict = value as Record<string, unknown>;
    const keys = Object.keys(dict);
    const hasPending = hasPendingDefaultTilesets(dict);
    const refs: unknown[] = new Array(keys.length);
    for (let i = 0; i < keys.length; i += 1) {
      const id = keys[i]!;
      refs[i] = hasPending && pendingDefaultTilesetBuilder(dict, id) ? PENDING_DEFAULT_REF : dict[id];
    }
    return { keys, refs };
  }
  if (key === "assets") {
    const record = value as Record<string, unknown>;
    const topKeys = Object.keys(record);
    const uploaded = record.uploaded;
    if (!uploaded || typeof uploaded !== "object" || Array.isArray(uploaded)) return null;
    const upDict = uploaded as Record<string, unknown>;
    const upKeys = Object.keys(upDict);
    const keys: string[] = [];
    const refs: unknown[] = [];
    for (const k of topKeys) {
      if (k === "uploaded") {
        keys.push("__uploaded__");
        refs.push(upKeys.length);
        for (const uk of upKeys) {
          keys.push(`u:${uk}`);
          refs.push(upDict[uk]);
        }
      } else {
        keys.push(`t:${k}`);
        refs.push(record[k]);
      }
    }
    return { keys, refs };
  }
  return null;
}

function recallHashByRefs(key: PiHeavyProjectKey, snap: { readonly keys: readonly string[]; readonly refs: readonly unknown[] } | null): string | undefined {
  if (!snap) return undefined;
  const list = recentRefsByKey.get(key);
  if (!list) return undefined;
  for (let idx = list.length - 1; idx >= 0; idx -= 1) {
    const cand = list[idx]!;
    if (cand.keys.length !== snap.keys.length) continue;
    let same = true;
    for (let i = 0; i < snap.keys.length; i += 1) {
      if (cand.keys[i] !== snap.keys[i] || cand.refs[i] !== snap.refs[i]) { same = false; break; }
    }
    if (same) return cand.hash;
  }
  return undefined;
}

function sameSnap(
  a: { readonly keys: readonly string[]; readonly refs: readonly unknown[] },
  b: { readonly keys: readonly string[]; readonly refs: readonly unknown[] },
): boolean {
  if (a.keys.length !== b.keys.length) return false;
  for (let i = 0; i < a.keys.length; i += 1) {
    if (a.keys[i] !== b.keys[i] || a.refs[i] !== b.refs[i]) return false;
  }
  return true;
}

function rememberHashByRefs(key: PiHeavyProjectKey, snap: { readonly keys: readonly string[]; readonly refs: readonly unknown[] } | null, hash: string): void {
  if (!snap) return;
  const list = recentRefsByKey.get(key) ?? [];
  const next = list.filter((item) => !sameSnap(item, snap));
  next.push({ keys: snap.keys, refs: snap.refs, hash });
  while (next.length > RECENT_PER_KEY) next.shift();
  recentRefsByKey.set(key, next);
}

function recallHash(key: PiHeavyProjectKey, digest: string): string | undefined {
  const recent = recentByKey.get(key);
  const hash = recent?.get(digest);
  if (recent && hash !== undefined) { recent.delete(digest); recent.set(digest, hash); }
  return hash;
}

function rememberHash(key: PiHeavyProjectKey, digest: string, hash: string): void {
  const recent = recentByKey.get(key) ?? new Map<string, string>();
  recent.delete(digest);
  recent.set(digest, hash);
  while (recent.size > RECENT_PER_KEY) recent.delete(recent.keys().next().value as string);
  recentByKey.set(key, recent);
}

/**
 * 키마다 해시 계산을 한 줄로 세운다. 한가할 때 미리 하기(warmHeavyWire)와 턴 전송(planHeavyWire)이 같은 키를 겹쳐 돌면
 * 전체 글(약 96MB)과 그 바이트가 동시에 몇 벌씩 살아 있었다 — 2026-10-05 스트레스 실측(p-multi-settings): 설정·배우만 고치는 턴에서
 * 렌더러 힙 1.1→3.5GB 로 크래시, 표본 2GB 중 이 해시의 글 조립 435MB·요약 149MB. 줄을 세우면 뒤 호출은 앞 결과를 기억에서 그대로 받는다.
 */
const queueByKey = new Map<PiHeavyProjectKey, Promise<unknown>>();
const inflightByValue = new WeakMap<object, Promise<string | null>>();

function tilesetWireEntry(dict: Record<string, unknown>, id: string, hasPending: boolean): unknown {
  if (hasPending && pendingDefaultTilesetBuilder(dict, id)) {
    const pendingView = bundledTilesetDiffViewForPendingDefault(id);
    if (pendingView !== undefined) return pendingView;
  }
  const entry = dict[id];
  if (entry && typeof entry === "object") {
    const diff = bundledTilesetDiffView(id, entry as TilesetDef, entry);
    if (diff !== undefined) return diff;
  }
  return entry;
}

/**
 * Pi 전송용 타일셋 사전 보기 — 번들 타일셋은 번들 정의와의 차이(`bundledTilesetDiff`)로 싣는다.
 * 2026-12-15 실측: 20개 월드 번들 타일셋이 203.7MB(heavyBlobs 이중 이스케이프 시 281.5MB)로 커져 호스트 256MiB gunzip
 * 상한을 넘겼다. 지연 타일셋은 깨우지 않고 받은 차이 보기를 그대로 쓰며, 워커(`scripts/oh-my-pi-worker.ts`)가 같은 번들
 * 정의로 되돌린다.
 */
export function tilesetsHeavyWireView(tilesets: Record<string, unknown>): Record<string, unknown> {
  if (Array.isArray(tilesets) || typeof (tilesets as { toJSON?: unknown }).toJSON === "function") return tilesets;
  const hasPending = hasPendingDefaultTilesets(tilesets);
  const out: Record<string, unknown> = {};
  let changed = false;
  for (const id of Object.keys(tilesets)) {
    const isPendingDefault = hasPending && Boolean(pendingDefaultTilesetBuilder(tilesets, id));
    const wireEntry = tilesetWireEntry(tilesets, id, hasPending);
    out[id] = wireEntry;
    if (!changed && (isPendingDefault || wireEntry !== tilesets[id])) changed = true;
  }
  return changed ? out : tilesets;
}

function* tilesetsHeavyJsonPieces(dictionary: unknown): Generator<string, void, undefined> {
  if (!dictionary || typeof dictionary !== "object" || Array.isArray(dictionary) || typeof (dictionary as { toJSON?: unknown }).toJSON === "function") {
    const text = JSON.stringify(dictionary) as string | undefined;
    if (text !== undefined) yield text;
    return;
  }
  const dict = dictionary as Record<string, unknown>;
  const hasPending = hasPendingDefaultTilesets(dict);
  let first = true;
  yield "{";
  for (const id of Object.keys(dict)) {
    const wireEntry = tilesetWireEntry(dict, id, hasPending);
    if (wireEntry === undefined || typeof wireEntry === "function" || typeof wireEntry === "symbol") continue;
    let yielded = false;
    for (const part of entryJsonPieces(wireEntry)) {
      if (!yielded) {
        yield `${first ? "" : ","}${JSON.stringify(id)}:`;
        yielded = true;
        first = false;
      }
      yield part;
    }
  }
  yield "}";
}

function unreadyBundledTilesetIdsForWire(tilesets: Record<string, unknown>): string[] {
  const hasPending = hasPendingDefaultTilesets(tilesets);
  const ids: string[] = [];
  for (const id of Object.keys(tilesets)) {
    if (bundledTilesetDefinitionReady(id) !== false) continue;
    if (hasPending && pendingDefaultTilesetBuilder(tilesets, id)) {
      ids.push(id);
      continue;
    }
    const entry = tilesets[id];
    if (entry && typeof entry === "object" && !isPendingLazyTileset(entry)) ids.push(id);
  }
  return ids;
}

function preloadUnreadyBundledTilesetsForWire(tilesets: Record<string, unknown>): Promise<void> | null {
  const ids = unreadyBundledTilesetIdsForWire(tilesets);
  return ids.length > 0 ? preloadBundledTilesetDefinitions(ids) : null;
}

/**
 * 무거운 키의 JSON. 타일셋은 번들 차이 보기를, 업로드 자산은 항목 글을 기억해 조립한다(sharedDictionaryJson).
 * 왜(2026-09-28 실측, 149MB 새 프로젝트): 턴마다 사전 객체가 새것이라 hashMemo 가 빗나가 타일셋·자산 전체를 다시 직렬화했다(약 1s).
 */
function heavyJson(key: PiHeavyProjectKey, value: object, inlineBundledTilesets = false): string {
  if (key === "tilesets") {
    return stringifySharedDictionary(inlineBundledTilesets ? value : tilesetsHeavyWireView(value as Record<string, unknown>)) ?? "null";
  }
  if (key === "assets") return stringifyAssets(value) ?? "null";
  return JSON.stringify(value);
}

/** heavyJson 과 같은 글을 이어 붙이면 되는 조각 — 타일셋·자산은 항목 하나씩 만들어 해시가 사이사이 양보할 수 있다. */
function heavyJsonPieces(key: PiHeavyProjectKey, value: object, inlineBundledTilesets = false): Iterable<string> {
  if (key === "tilesets") {
    return { [Symbol.iterator]: () => (inlineBundledTilesets ? sharedDictionaryJsonPieces(value) : tilesetsHeavyJsonPieces(value)) };
  }
  if (key === "assets") return { [Symbol.iterator]: () => assetsJsonPieces(value) };
  return [JSON.stringify(value)];
}

function heavyHash(
  key: PiHeavyProjectKey,
  value: object,
  yieldNow: () => Promise<void> = yieldToTask,
  options?: { readonly skipBundledSeed?: boolean },
): Promise<string | null> {
  const inflight = inflightByValue.get(value);
  if (inflight) return inflight;
  const run = (queueByKey.get(key) ?? Promise.resolve()).then(() => {
    const memo = hashMemo.get(value);
    return memo ?? computeHeavyHash(key, value, yieldNow, options);
  });
  const settled = run.catch(() => undefined);
  queueByKey.set(key, settled);
  inflightByValue.set(value, run);
  void settled.then(() => {
    inflightByValue.delete(value);
    if (queueByKey.get(key) === settled) queueByKey.delete(key);
  });
  return run;
}

async function seedBundledTilesetsSliced(
  tilesets: Record<string, unknown>,
  yieldNow: () => Promise<void>,
): Promise<void> {
  const hasPending = hasPendingDefaultTilesets(tilesets);
  const now = () => (typeof performance !== "undefined" ? performance.now() : Date.now());
  let sliceStart = now();
  for (const id of Object.keys(tilesets)) {
    if (hasPending && pendingDefaultTilesetBuilder(tilesets, id)) continue;
    const entry = tilesets[id];
    if (!entry || typeof entry !== "object" || isPendingLazyTileset(entry)) continue;
    seedBundledTilesetDigests({ tilesets: { [id]: entry } as Project["tilesets"] });
    if (now() - sliceStart >= 12) {
      await yieldNow();
      sliceStart = now();
    }
  }
}

function allSharedEntriesTrusted(key: PiHeavyProjectKey, value: object): boolean {
  const dict = key === "tilesets"
    ? (value as Record<string, unknown>)
    : key === "assets"
      ? ((value as { uploaded?: unknown }).uploaded as Record<string, unknown> | undefined)
      : undefined;
  if (!dict || typeof dict !== "object") return true;
  const hasPending = hasPendingDefaultTilesets(dict);
  for (const id of Object.keys(dict)) {
    if (hasPending && pendingDefaultTilesetBuilder(dict, id)) continue;
    const entry = dict[id];
    if (!entry || typeof entry !== "object" || isPendingLazyTileset(entry)) continue;
    if (!isTrustedSharedEntry(entry)) return false;
  }
  return true;
}

async function computeHeavyHash(
  key: PiHeavyProjectKey,
  value: object,
  yieldNow: () => Promise<void> = yieldToTask,
  options?: { readonly skipBundledSeed?: boolean },
): Promise<string | null> {
  // O(keys) reference check for immutable shared dictionaries (tilesets / assets.uploaded):
  // skips both primeSharedEntryDigests (~2.4s) and JSON serialization/hashing when entries are unchanged.
  const refSnap = captureEntryRefs(key, value);
  const refHit = recallHashByRefs(key, refSnap);
  if (refHit !== undefined) return refHit;

  // Only run contentDigest lookup when recentByKey has cached entries AND all shared entries are already trusted (O(1)).
  // Hashing directly via the off-thread SHA-256 worker is far faster than priming untrusted multi-MB entries just to check a cache.
  let digest: string | undefined;
  if ((recentByKey.get(key)?.size ?? 0) > 0) {
    if (key === "tilesets" && !options?.skipBundledSeed) await seedBundledTilesetsSliced(value as Record<string, unknown>, yieldNow);
    if (allSharedEntriesTrusted(key, value)) {
      digest = withTrustedSharedEntries(() => {
        const token = jsonContentDigest(value);
        if (key === "tilesets") trustSharedProjectEntries({ tilesets: value });
        if (key === "assets") trustSharedProjectEntries({ assets: value });
        return token;
      });
      if (digest !== undefined) {
        const known = recallHash(key, digest);
        if (known !== undefined) {
          rememberHashByRefs(key, refSnap, known);
          return known;
        }
      }
    }
  }
  await yieldNow();
  const { hex: hash, length } = await sha256HexPiecesSliced(heavyJsonPieces(key, value), yieldNow);
  if (length < MIN_HEAVY_BYTES) return null;
  exactHashMemo.set(value, hash);
  if (digest !== undefined) rememberHash(key, digest, hash);
  // Capture both pre-materialization and post-materialization refs so lazy-getter clones also hit O(keys).
  if (refSnap) rememberHashByRefs(key, refSnap, hash);
  const postSnap = captureEntryRefs(key, value);
  if (postSnap) rememberHashByRefs(key, postSnap, hash);
  return hash;
}

export async function planHeavyWire<T extends { project: Project }>(
  request: T,
  options?: { readonly inlineBundledTilesets?: boolean },
): Promise<HeavyWirePlan | null> {
  if (typeof crypto === "undefined" || !crypto.subtle) return null;
  const inlineBundledTilesets = options?.inlineBundledTilesets === true;
  const project = { ...request.project } as Record<string, unknown>;
  const heavy: Partial<Record<PiHeavyProjectKey, string>> = {};
  const blobs = new Map<string, HeavySource>();
  for (const key of PI_HEAVY_PROJECT_KEYS) {
    const value = project[key];
    if (!value || typeof value !== "object") continue;
    const inlineTilesets = key === "tilesets" && inlineBundledTilesets;
    let hash = inlineTilesets ? undefined : hashMemo.get(value);
    if (!hash) {
      if (inlineTilesets) {
        await preloadPendingLazyBundledTilesets(value as Record<string, unknown>);
        const { hex, length } = await sha256HexPiecesSliced(heavyJsonPieces(key, value, true), yieldToTask);
        if (length < MIN_HEAVY_BYTES) continue;
        hash = hex;
      } else {
        // 지연 diff 타일셋은 깨우지 않고 받은 차이 보기를 그대로 쓴다. 이미 깨워져 있거나 기본 지연 자리인데 정의 JSON 이 아직 안 읽힌 번들 타일셋만 미리 읽는다.
        if (key === "tilesets") await preloadUnreadyBundledTilesetsForWire(value as Record<string, unknown>);
        const made = await heavyHash(key, value);
        if (!made) {
          if (key === "tilesets") project[key] = tilesetsHeavyWireView(value as Record<string, unknown>);
          continue;
        }
        hash = made;
        hashMemo.set(value, hash);
      }
    }
    heavy[key] = hash;
    blobs.set(hash, inlineTilesets ? { key, value, inlineBundledTilesets: true } : { key, value });
    project[key] = key === "database" ? {} : {};
  }
  if (Object.keys(heavy).length === 0) return null;
  return { body: { ...request, project: project as unknown as Project, heavy }, blobs };
}

/**
 * 한가할 때 무거운 키의 글·해시를 미리 만든다. 첫 조수 턴이 이 일을 메인 스레드에서 하면(2026-09-28 실측, 새 프로젝트 기본 자료
 * 149MB) 전송 직후 약 3s 멈췄다 — 타일셋·자산은 턴 사이에 거의 바뀌지 않으므로 미리 만든 결과를 그 턴이 그대로 쓴다.
 * 키마다 따로 예약해 한가한 조각 하나가 키 하나만 맡는다. 결과는 위 기억(hashMemo·recentByKey)에만 남고, 그 사이 내용이 바뀌면
 * 턴이 요약 대조로 알아채 다시 만든다 — 미리 만든 값이 틀린 해시로 쓰일 수 없다.
 */
export function warmHeavyWire(
  getProject: () => Project,
  schedule: (run: () => void) => void,
  options?: { readonly yieldNow?: () => Promise<void>; readonly onDone?: () => void },
): void {
  if (typeof crypto === "undefined" || !crypto.subtle) {
    options?.onDone?.();
    return;
  }
  const yieldNow = options?.yieldNow ?? yieldToTask;
  const step = (index: number): void => {
    const key = PI_HEAVY_PROJECT_KEYS[index];
    if (!key) {
      options?.onDone?.();
      return;
    }
    schedule(() => {
      const value = (getProject() as unknown as Record<string, unknown>)[key];
      const next = () => step(index + 1);
      if (!value || typeof value !== "object" || hashMemo.has(value)) { next(); return; }
      // 정의 JSON 이 아직 안 읽힌 번들 타일셋이 남아 있으면 한가한 예열이 동기 XHR 로 끌지 않게 건너뛴다 — 첫 턴(planHeavyWire)이 비동기로 읽는다.
      if (key === "tilesets" && unreadyBundledTilesetIdsForWire(value as Record<string, unknown>).length > 0) {
        next();
        return;
      }
      void heavyHash(key, value, yieldNow, { skipBundledSeed: true }).then((made) => { if (made) hashMemo.set(value, made); }, () => undefined).finally(next);
    });
  };
  step(0);
}

/**
 * 이 호스트가 아직 모를 법한 해시의 내용만 싣는다. 글은 지금 만들고 다시 해시해 대조한다 — 호스트는 sha256(글) 이 해시와
 * 다르면 거절하므로, 요약만 같고 키 순서가 다른 글이었으면 그 키를 새 해시로 바꿔 보낸다. 글은 이 몸통과 함께 버려진다.
 */
export async function withHeavyBlobs(plan: HeavyWirePlan, origin: string, force?: readonly string[]): Promise<HeavyWireBody> {
  const sent = sentByOrigin.get(origin) ?? new Set<string>();
  const heavyBlobs: Record<string, string> = {};
  let heavy = plan.body.heavy;
  for (const [hash, source] of plan.blobs) {
    if (!(force ? force.includes(hash) : !sent.has(hash))) continue;
    const inline = source.inlineBundledTilesets === true;
    const json = heavyJson(source.key, source.value, inline);
    const actual = !inline && exactHashMemo.get(source.value) === hash ? hash : await sha256Hex(json);
    if (actual !== hash) {
      heavy = { ...heavy, [source.key]: actual };
      if (!inline) {
        hashMemo.set(source.value, actual);
        exactHashMemo.set(source.value, actual);
        recentByKey.delete(source.key);
        recentRefsByKey.delete(source.key);
      }
    } else if (!inline) {
      exactHashMemo.set(source.value, hash);
    }
    heavyBlobs[actual] = json;
  }
  if (!Object.keys(heavyBlobs).length) return plan.body;
  return { ...plan.body, heavy, heavyBlobs };
}

/** 호스트가 받아 준 해시를 기억한다. */
export function markHeavySent(origin: string, plan: HeavyWirePlan): void {
  const sent = sentByOrigin.get(origin) ?? new Set<string>();
  for (const hash of plan.blobs.keys()) sent.add(hash);
  sentByOrigin.set(origin, sent);
}

/** 호스트가 잃었다고 한 해시를 잊는다. */
export function forgetHeavySent(origin: string, hashes: readonly string[]): void {
  const sent = sentByOrigin.get(origin);
  if (!sent) return;
  for (const hash of hashes) sent.delete(hash);
}

export function isTilesetDiffsUnsupported(origin: string): boolean {
  return tilesetDiffsUnsupportedOrigins.has(origin);
}

export function markTilesetDiffsUnsupported(origin: string): void {
  tilesetDiffsUnsupportedOrigins.add(origin);
}

/** 테스트 전용. */
export function resetHeavyWireForTests(): void {
  sentByOrigin.clear();
  tilesetDiffsUnsupportedOrigins.clear();
  recentByKey.clear();
  recentRefsByKey.clear();
  queueByKey.clear();
}
