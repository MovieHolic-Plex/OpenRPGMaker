import { createAsyncSha256Hasher, createSha256Hasher, isSha256WorkerUnavailable, sha256HexTextSync, type AsyncStreamingSha256, type StreamingSha256 } from "../../../util/sha256";
import {
  bakedDigestForPendingDefaultTileset,
  hasPendingDefaultTilesets,
  pendingDefaultTilesetBuilder,
} from "../../defaults/lazyDefaultTilesets";
import { isPendingLazyTileset } from "../../bundledTilesetLazy";

/**
 * `canonicalJsonOf` 와 **같은 동일성**(키 순서 무시, 배열 순서·값·JSON 투영 유지)을 SHA-256 요약으로 낸다.
 *
 * 왜(2026-09-25 실측, 26 MB 프로젝트 = 타일셋 그림 25 MB): 조수 체크포인트 하나가 적용 권위·초안 기준선을 위해
 * 프로젝트 전체를 두 번 정렬 직렬화하고 다섯 번 해시했다 — 에이전트가 타일셋을 건드리지 않아도 메인 스레드가
 * 체크포인트마다 약 10 s 멈췄다. 여기서는 객체·배열마다 «자식 요약으로 만든 글»의 해시를 기억하고,
 * 바뀌지 않은 가지는 다시 직렬화하지 않는다.
 *
 * 기억은 세대가 아니라 **값 대조**로 무효화한다. 사람은 세대를 올리지 않고 객체를 제자리에서 고칠 수 있으므로
 * (applyChangesetToStore `withIdentityScope` 주석), 부를 때마다 모든 노드의 키 목록·원시값(===)·자식 요약을
 * 기억과 맞춰 본다. 어느 깊이에서든 제자리 수정은 그 노드의 불일치로 드러나 위로 다시 계산된다.
 * 기억은 (키·원시값·자식 토큰) → 토큰 기록이고 자식 객체를 붙잡지 않는다 — 문서 사본도, 옛 트리도 들고 있지 않다.
 */

interface NodeMemo {
  readonly keys: readonly string[] | null;
  /** 원시 자식 값. 객체 자식 자리는 undefined(객체는 tokens 로 대조한다). 원시 자식이 없으면 NO_SLOTS. */
  readonly values: readonly unknown[];
  /** 객체 자식의 토큰. 원시 자식 자리는 undefined. 객체 자식이 없으면 NO_SLOTS. */
  readonly tokens: readonly (string | undefined)[];
  /** 자식 수. values·tokens 는 비어 있을 수 있어 길이로 대조하지 않는다. */
  readonly length: number;
  readonly token: string;
}

/**
 * 기억을 가볍게 둔다(2026-10-05 실측, 새 프로젝트 기본 자료 · 타일셋 노드 62만 개: 기억이 약 260MB, 조수 턴 시작 뒤 렌더러 힙의 1/3).
 * - 전부 원시값인 노드(대부분의 잎)는 tokens 를, 전부 객체인 노드는 values 를 같은 빈 배열 하나로 둔다 — 빈 자리 읽기는 undefined 라 대조가 같다.
 * - 같은 키 목록(같은 모양의 타일 속성 수만 개)은 배열 하나를 함께 쓴다.
 * 토큰은 그대로라 요약 값도 그대로다.
 */
const NO_SLOTS: readonly never[] = Object.freeze([]);

/**
 * 같은 키 목록(같은 모양의 타일 속성 수만 개)의 정렬 순서와 따옴표 친 키를 한 번만 만든다. 요약 글은 그대로다 —
 * 순서는 `<` 비교(코드 단위) 정렬, 키 글은 `JSON.stringify(key)` 와 같다.
 * 왜(2026-11-16 실측, 빈 새 프로젝트 요약 한 번 약 4.4s): 노드마다 키 순서를 새로 정렬하고 키를 다시 따옴표 쳤다.
 */
const keyOrders = new Map<string, readonly number[]>();
const quotedKeys = new Map<string, string>();
const KEY_CACHE_LIMIT = 50_000;
let lastSortedKeys: readonly string[] | null = null;
let lastSortedOrder: readonly number[] = NO_SLOTS;
function sameKeySequence(a: readonly string[], b: readonly string[]): boolean {
  if (a.length !== b.length) return false;
  for (let i = 0; i < a.length; i += 1) if (a[i] !== b[i]) return false;
  return true;
}
function sortedKeyOrder(keys: readonly string[]): readonly number[] {
  if (keys.length < 2) return keys.length === 1 ? ONE_KEY : NO_SLOTS;
  if (lastSortedKeys !== null && sameKeySequence(keys, lastSortedKeys)) return lastSortedOrder;
  const id = keys.join("\u0000");
  const hit = keyOrders.get(id);
  if (hit) {
    lastSortedKeys = keys;
    lastSortedOrder = hit;
    return hit;
  }
  const order = keys.map((_, index) => index).sort((a, b) => (keys[a]! < keys[b]! ? -1 : keys[a]! > keys[b]! ? 1 : 0));
  if (keyOrders.size < KEY_CACHE_LIMIT) keyOrders.set(id, order);
  lastSortedKeys = keys;
  lastSortedOrder = order;
  return order;
}
const ONE_KEY: readonly number[] = Object.freeze([0]);
function quotedKey(key: string): string {
  const hit = quotedKeys.get(key);
  if (hit !== undefined) return hit;
  const quoted = JSON.stringify(key);
  if (quotedKeys.size < KEY_CACHE_LIMIT) quotedKeys.set(key, quoted);
  return quoted;
}
const internedKeys = new Map<string, readonly string[]>();
const INTERN_KEYS_LIMIT = 50_000;
function internKeys(keys: string[]): readonly string[] {
  const id = keys.join("\u0000");
  const hit = internedKeys.get(id);
  if (hit) return hit;
  if (internedKeys.size < INTERN_KEYS_LIMIT) internedKeys.set(id, keys);
  return keys;
}

const memos = new WeakMap<object, NodeMemo>();

/**
 * 한 동기 구간 안에서 이미 대조를 마친 노드. 구간 안에서는 아무도 값을 고치지 않으므로 같은 노드를 두 번 대조하지 않는다.
 *
 * 왜(2026-09-28 실측, 새 프로젝트 기본 자료 149MB · 타일셋 노드 62만 개): 조수 체크포인트 적용 한 번이 같은 타일셋 사전을
 * 제안 기준·저작 기준선·적용 뒤 권위로 4~5번 요약했다. 기억이 있어도 대조(isFresh)가 노드마다 다시 돌아 한 번에 약 0.3s,
 * 체크포인트마다 1.2~1.8s 였다. 구간은 호출자가 연다(applyChangesetToStore 의 withIdentityScope) — 구간 밖에서는 예전처럼
 * 부를 때마다 대조한다(제자리 수정은 구간과 구간 사이에서만 일어날 수 있다).
 */
let verifiedInEpoch: WeakSet<object> | null = null;

/** 한 동기 구간 안에서 대조를 마친 노드 집합 핸들. 구간이 닫힌 뒤(외부 관찰자 실행 뒤)에는 재사용하지 않는다. */
export type ContentDigestEpoch = WeakSet<object>;

export function createContentDigestEpoch(): ContentDigestEpoch {
  return new WeakSet<object>();
}

/** 이 구간 안에서는 같은 노드의 기억을 한 번만 대조한다. 구간 안에서 값을 제자리에서 고치면 안 된다. 중첩 호출은 바깥 구간을 쓴다. */
export function withContentDigestEpoch<T>(run: () => T, epoch?: ContentDigestEpoch): T {
  if (verifiedInEpoch) return run();
  verifiedInEpoch = epoch ?? new WeakSet();
  try { return run(); } finally { verifiedInEpoch = null; }
}

/**
 * 제자리에서 고치지 않는다는 계약을 가진 공유 항목(스토어의 타일셋·업로드 자산 항목 — projectClone 머리말). 한 번 요약을 만든 뒤에는
 * 구간을 넘어서도 대조하지 않는다. 계약이 깨지면(항목을 제자리에서 고치면) 저장 diff 도 이미 그 변경을 놓친다(projectPatch 의
 * `base === local` 단축) — 같은 전제를 요약도 따른다.
 *
 * 왜(2026-09-28 실측, 새 프로젝트 기본 자료 · 타일셋 노드 62만 개): 기억이 있어도 대조가 타일셋 노드를 전부 훑어 요약 한 번에 약 0.3s,
 * 조수 체크포인트 하나가 구간 여러 개(적용 권위·적용·체크리스트·커밋 기준)에서 이를 되풀이해 1s 이상이었다.
 */
let trustedShared = new WeakSet<object>();
/**
 * 스토어가 제자리에서 고치지 않는다고 보증한 공유 컬렉션(예: 스토어 소유 database.battleAnimations).
 * 요약을 만들거나 값 대조를 통과한 뒤 `trustedShared` 로 승격되어 다음 권위 요약부터 O(1) 로 지난다.
 * 로드 정규화처럼 제자리 수정이 일어날 수 있는 곳에서는 `forgetTrustedSharedEntries()` 가 함께 비운다.
 */
let immutableSharedEntries = new WeakSet<object>();
let immutableSharedCount = 0;

export function markImmutableSharedEntry(entry: unknown): void {
  if (isObject(entry)) {
    immutableSharedEntries.add(entry);
    immutableSharedCount += 1;
  }
}
/**
 * 믿음은 적용 권위 요약(projectIdentityDigest) 안에서만 쓴다. 로드 정규화(store.normalizeCurrentProject)처럼 공유 항목을
 * 제자리에서 고치고 전후 요약으로 변경을 알아내는 곳은 믿음 없이 끝까지 대조한다.
 */
let trustingShared = false;

/** 이 안의 요약은 믿은 공유 항목을 대조하지 않는다. */
export function withTrustedSharedEntries<T>(run: () => T): T {
  if (trustingShared) return run();
  trustingShared = true;
  try { return run(); } finally { trustingShared = false; }
}

/** 프로젝트의 타일셋·업로드 자산 항목과 보증된 공유 컬렉션 중 요약 기억이 있는 것을 공유 항목으로 믿는다. 요약을 만든 직후 부른다. */
export function trustSharedProjectEntries(project: unknown): void {
  if (!isObject(project)) return;
  const record = project as { tilesets?: unknown; assets?: { uploaded?: unknown }; database?: { battleAnimations?: unknown } };
  for (const dictionary of [record.tilesets, record.assets?.uploaded]) {
    if (!isObject(dictionary)) continue;
    const dict = dictionary as Record<string, unknown>;
    const hasPending = hasPendingDefaultTilesets(dict);
    for (const key of Object.keys(dict)) {
      if (hasPending && pendingDefaultTilesetBuilder(dict, key)) continue;
      const entry = dict[key];
      if (isObject(entry) && memos.has(entry)) trustedShared.add(entry);
    }
  }
  const animations = record.database?.battleAnimations;
  if (isObject(animations) && immutableSharedEntries.has(animations) && memos.has(animations)) {
    trustedShared.add(animations);
  }
}

/**
 * 저장 diff 용: 공유 항목(타일셋 한 칸) 하나의 요약. 이미 믿은 항목이면 아래 가지를 대조하지 않고 기억된 토큰을 돌려준다.
 * 아직 안 믿은 항목은 이 호출이 **끝까지 대조**해 요약을 만든 뒤에야 믿는다 — 믿음은 언제나 실제 대조 뒤에만 생긴다.
 *
 * 왜(2026-09-30 실측, 타일셋 385칸 · 279MB): 저장 diff 가 매번 양쪽 타일셋 전 노드를 isFresh 로 다시 훑어 1셀 칠하기 자동저장 하나에 약 1.1s
 * (기억이 있어도 대조가 노드 수에 비례). 기준본·현재 항목은 저장 사이에 그대로 이어지므로(applyProjectDocumentPatch 는 안 바뀐 항목을
 * 기준본 것 그대로 둔다) 한 번 대조한 뒤에는 O(1). 항목을 제자리에서 고치면 안 된다는 계약은 projectClone 머리말·trustedShared 와 같다.
 * 제자리 수정이 있을 수 있는 정규화(store.normalizeCurrentProject)는 앞뒤로 `forgetTrustedSharedEntries` 를 부른다.
 */
export function sharedEntryDigest(entry: unknown, key = ""): string | undefined {
  const wasTrusting = trustingShared;
  trustingShared = true;
  let digest: string | undefined;
  try { digest = jsonContentDigest(entry, key); } finally { trustingShared = wasTrusting; }
  if (isObject(entry) && memos.has(entry)) trustedShared.add(entry);
  return digest;
}

/**
 * 프로젝트 보기(저장 형식)의 타일셋·업로드 자산 항목 요약을 양보하며 미리 만든다. 첫 화면 뒤 한가한 일과 조수 전송이 쓴다.
 * 문서 전체를 한 번에 요약하면 98MB 타일셋 프로젝트에서 메인 스레드가 5~8s 멈췄다(2026-10-14 실측). 끝낸 항목은 믿은 공유 항목이 되어
 * 그 뒤의 문서 요약(withTrustedSharedEntries)이 O(1) 로 지난다. `view` 는 뒤에 요약할 것과 **같은 보기 객체**여야 한다(요약 기억은 객체 정체로 붙는다).
 *
 * 항목 하나도 한 덩어리로 세지 않는다 — 큰 번들 타일셋 하나가 약 0.55s 였다(2026-11-30 실측, 조수 첫 전송). 항목 아래 가지(필드 → 배열 원소)를
 * 먼저 하나씩 요약하고, 쉬지 않고 `PRIME_SLICE_MS` 를 넘게 일했으면 양보한다. 공유 항목은 제자리에서 고치지 않으므로(projectClone 계약)
 * 이렇게 미리 센 가지도 항목과 같이 믿는다(primedShared) — 양보 사이에 값이 바뀔 수 있는 가지가 아니다.
 */
const primingInFlight = new WeakMap<object, Promise<void>>();

export async function primeSharedEntryDigests(view: unknown, yieldNow: () => Promise<void>, isStale: () => boolean = () => false): Promise<void> {
  if (!isObject(view)) return;
  const record = view as { tilesets?: unknown; assets?: { uploaded?: unknown } };
  const clock = { start: nowMs(), yieldNow };
  for (const dictionary of [record.tilesets, record.assets?.uploaded]) {
    if (!isObject(dictionary)) continue;
    const dict = dictionary as Record<string, unknown>;
    const hasPending = hasPendingDefaultTilesets(dict);
    for (const id of Object.keys(dict)) {
      // 아직 깨어나지 않은 지연 번들 타일셋은 읽지 않는다 — 읽으면 정의를 통째로 만든다. 그 자리는 요약이 구운 값으로 O(1) 에 지난다.
      if (hasPending && pendingDefaultTilesetBuilder(dict, id)) continue;
      const entry = dict[id];
      if (!isObject(entry)) continue;
      // 차이 보기에서 되살린 지연 타일셋(bundledTilesetDiff 「지연 되돌리기」)도 읽지 않는다 — 필드 하나만 읽어도 번들 정의를 동기로 되돌린다.
      // 그 항목은 미리 하지 않고 예전처럼 뒤의 요약 경로가 맡는다.
      if (isPendingLazyTileset(entry)) continue;
      if (trustedShared.has(entry) && memos.has(entry)) continue;
      let existing = primingInFlight.get(entry);
      while (existing) {
        await existing;
        if (isStale()) return;
        existing = primingInFlight.get(entry);
      }
      if (trustedShared.has(entry) && memos.has(entry)) continue;
      let release!: () => void;
      const gate = new Promise<void>((resolve) => { release = resolve; });
      primingInFlight.set(entry, gate);
      try {
        if (hasJsonOverride(entry)) {
          sharedEntryDigest(entry, id);
        } else {
          let token: string | null;
          try {
            token = await computeSharedEntryTokenSliced(entry, clock, isStale, 0, false);
          } catch (err) {
            if (!isSha256WorkerUnavailable()) throw err;
            if (isStale()) return;
            token = await computeSharedEntryTokenSliced(entry, clock, isStale, 0, true);
          }
          if (token === null) return;
          if (token.startsWith("#")) {
            seedTrustedEntryDigest(entry, token.slice(1));
          } else {
            sharedEntryDigest(entry, id);
          }
        }
      } finally {
        if (primingInFlight.get(entry) === gate) primingInFlight.delete(entry);
        release();
      }
      if (!(await sliceBreak(clock, isStale))) return;
    }
  }
}

const PRIME_SLICE_MS = 5;
const PRIME_TEXT_CHUNK = 16 * 1024;
/** 공유 항목 아래에서 미리 센 가지. 항목과 같이 믿음 안에서만 대조 없이 쓰인다. */
let primedShared = new WeakSet<object>();

interface SliceClock { start: number; readonly yieldNow: () => Promise<void> }
function nowMs(): number {
  return typeof performance !== "undefined" ? performance.now() : Date.now();
}
/** 한 조각의 시간을 다 썼으면 양보한다. 계속해도 되면 true. */
async function sliceBreak(clock: SliceClock, isStale: () => boolean): Promise<boolean> {
  if (nowMs() - clock.start < PRIME_SLICE_MS) return true;
  await clock.yieldNow();
  clock.start = nowMs();
  return !isStale();
}

async function feedHasherSliced(
  hasher: StreamingSha256 | AsyncStreamingSha256,
  text: string,
  clock: SliceClock,
  isStale: () => boolean,
): Promise<boolean> {
  if (text.length <= PRIME_TEXT_CHUNK) {
    hasher.updateText(text);
    return true;
  }
  let offset = 0;
  while (offset < text.length) {
    let end = Math.min(text.length, offset + PRIME_TEXT_CHUNK);
    if (end < text.length) {
      const code = text.charCodeAt(end - 1);
      if (code >= 0xd800 && code <= 0xdbff) end += 1;
    }
    hasher.updateText(text.slice(offset, end));
    offset = end;
    if (offset < text.length && nowMs() - clock.start >= PRIME_SLICE_MS) {
      if (!(await sliceBreak(clock, isStale))) return false;
    }
  }
  return true;
}

/**
 * Leaf `NodeMemo` 를 메모리에 남기지 않고 `tokenOf` 와 비트 단위로 같은 토큰을 계산한다.
 * 불변 공유 항목(타일셋 등)을 프라이밍할 때 수만 개 타일 잎의 NodeMemo(~260MB) 할당과 장시간 GC 를 피한다.
 */
function tokenOfEphemeral(value: unknown, key: string): string | undefined {
  if (value === null) return "null";
  switch (typeof value) {
    case "string": case "number": case "boolean": return JSON.stringify(value);
    case "undefined": case "function": case "symbol": return undefined;
    case "bigint": return JSON.stringify(value);
    default: break;
  }
  const node = value as Record<string, unknown>;
  if (hasJsonOverride(node)) {
    const parsed = JSON.parse(JSON.stringify({ [key]: value })) as Record<string, unknown>;
    return Object.prototype.hasOwnProperty.call(parsed, key) ? tokenOfEphemeral(parsed[key], key) : undefined;
  }
  const memo = memos.get(node);
  if (memo && (trustedShared.has(node) || primedShared.has(node))) return memo.token;
  const isArray = Array.isArray(node);
  let buf = isArray ? "[" : "{";
  let hasher: StreamingSha256 | null = null;
  const append = (chunk: string): void => {
    if (hasher !== null) {
      hasher.updateText(chunk);
    } else if (buf.length + chunk.length + 1 <= INLINE_TEXT) {
      buf += chunk;
    } else {
      hasher = createSha256Hasher();
      hasher.updateText(buf);
      buf = "";
      hasher.updateText(chunk);
    }
  };
  if (isArray) {
    const items = node as unknown as unknown[];
    for (let index = 0; index < items.length; index++) {
      const item = items[index];
      const piece = tokenOfEphemeral(item, isObject(item) ? String(index) : "") ?? "null";
      if (index > 0) append(",");
      append(piece);
    }
    if (hasher !== null) {
      (hasher as StreamingSha256).updateText("]");
      return `#${(hasher as StreamingSha256).digestHex()}`;
    }
    return `${buf}]`;
  }
  const keys = Object.keys(node);
  const hasPendingDefaults = hasPendingDefaultTilesets(node);
  const order = sortedKeyOrder(keys);
  let emitted = false;
  for (let at = 0; at < order.length; at++) {
    const k = keys[order[at]!]!;
    let piece: string | undefined;
    if (hasPendingDefaults && pendingDefaultTilesetBuilder(node, k)) {
      const baked = bakedDigestForPendingDefaultTileset(k);
      if (baked !== undefined) piece = `#${baked}`;
    }
    if (piece === undefined) {
      piece = tokenOfEphemeral(node[k], k);
    }
    if (piece === undefined) continue;
    if (emitted) append(",");
    emitted = true;
    append(quotedKey(k));
    append(":");
    append(piece);
  }
  if (hasher !== null) {
    (hasher as StreamingSha256).updateText("}");
    return `#${(hasher as StreamingSha256).digestHex()}`;
  }
  return `${buf}}`;
}

/**
 * 공유 항목(불변 타일셋·업로드 자산) 하나의 토큰을 `PRIME_SLICE_MS` 단위로 양보하며 스트리밍 계산한다.
 * 잎 `NodeMemo` 와 거대 연결 문자열을 만들지 않고 루트 토큰만 반환해 `seedTrustedEntryDigest` 로 심는다.
 */
const PRIME_HASH_BATCH = 8192;

async function computeSharedEntryTokenSliced(
  entry: object,
  clock: SliceClock,
  isStale: () => boolean,
  depth = 0,
  forceLocal = false,
): Promise<string | null> {
  if (hasJsonOverride(entry)) {
    const token = tokenOfEphemeral(entry, "");
    return token ?? null;
  }
  const memo = memos.get(entry);
  if (memo && (trustedShared.has(entry) || primedShared.has(entry))) return memo.token;
  const node = entry as Record<string, unknown>;
  const isArray = Array.isArray(node);
  let buf = isArray ? "[" : "{";
  let hasher: AsyncStreamingSha256 | null = null;
  let hasherFinished = false;
  let batch = "";
  const flushBatch = (): void => {
    if (batch.length > 0 && hasher !== null) {
      hasher.updateText(batch);
      batch = "";
    }
  };
  const appendSmall = (chunk: string): void => {
    if (hasher !== null) {
      batch += chunk;
      if (batch.length >= PRIME_HASH_BATCH) flushBatch();
      return;
    }
    if (buf.length + chunk.length + 1 <= INLINE_TEXT) {
      buf += chunk;
      return;
    }
    hasher = createAsyncSha256Hasher(forceLocal);
    hasher.updateText(buf);
    buf = "";
    batch = chunk;
    if (batch.length >= PRIME_HASH_BATCH) flushBatch();
  };
  const appendMaybeLarge = async (chunk: string): Promise<boolean> => {
    if (chunk.length <= PRIME_TEXT_CHUNK) {
      appendSmall(chunk);
      return true;
    }
    if (hasher === null) {
      hasher = createAsyncSha256Hasher(forceLocal);
      hasher.updateText(buf);
      buf = "";
    } else {
      flushBatch();
    }
    return feedHasherSliced(hasher, chunk, clock, isStale);
  };
  try {
    if (isArray) {
      const items = node as unknown as unknown[];
      for (let index = 0; index < items.length; index++) {
        const item = items[index];
        let piece: string | undefined;
        if (isObject(item) && !hasJsonOverride(item) && (depth < 1 || (Array.isArray(item) && item.length > 64))) {
          const sub = await computeSharedEntryTokenSliced(item, clock, isStale, depth + 1, forceLocal);
          if (sub === null) return null;
          piece = sub;
        } else {
          piece = tokenOfEphemeral(item, isObject(item) ? String(index) : "");
        }
        const valueText = piece ?? "null";
        if (index > 0) appendSmall(",");
        if (valueText.length <= PRIME_TEXT_CHUNK) {
          appendSmall(valueText);
        } else if (!(await appendMaybeLarge(valueText))) {
          return null;
        }
        if ((index & 63) === 63 && nowMs() - clock.start >= PRIME_SLICE_MS) {
          flushBatch();
          if (!(await sliceBreak(clock, isStale))) return null;
        }
      }
      if (hasher !== null) {
        appendSmall("]");
        flushBatch();
        hasherFinished = true;
        return `#${await (hasher as AsyncStreamingSha256).digestHex()}`;
      }
      return `${buf}]`;
    }
    const keys = Object.keys(node);
    const hasPendingDefaults = hasPendingDefaultTilesets(node);
    const order = sortedKeyOrder(keys);
    let emitted = false;
    for (let at = 0; at < order.length; at++) {
      const k = keys[order[at]!]!;
      let piece: string | undefined;
      if (hasPendingDefaults && pendingDefaultTilesetBuilder(node, k)) {
        const baked = bakedDigestForPendingDefaultTileset(k);
        if (baked !== undefined) piece = `#${baked}`;
      }
      if (piece === undefined) {
        const child = node[k];
        if (isObject(child) && !hasJsonOverride(child) && (depth < 1 || (Array.isArray(child) && child.length > 64))) {
          const sub = await computeSharedEntryTokenSliced(child, clock, isStale, depth + 1, forceLocal);
          if (sub === null) return null;
          piece = sub;
        } else {
          piece = tokenOfEphemeral(child, k);
        }
      }
      if (piece === undefined) continue;
      const prefix = emitted ? `,${quotedKey(k)}:` : `${quotedKey(k)}:`;
      emitted = true;
      appendSmall(prefix);
      if (piece.length <= PRIME_TEXT_CHUNK) {
        appendSmall(piece);
      } else if (!(await appendMaybeLarge(piece))) {
        return null;
      }
      if ((at & 63) === 63 && nowMs() - clock.start >= PRIME_SLICE_MS) {
        flushBatch();
        if (!(await sliceBreak(clock, isStale))) return null;
      }
    }
    if (hasher !== null) {
      appendSmall("}");
      flushBatch();
      hasherFinished = true;
      return `#${await (hasher as AsyncStreamingSha256).digestHex()}`;
    }
    return `${buf}}`;
  } finally {
    if (!hasherFinished) (hasher as AsyncStreamingSha256 | null)?.abort?.();
  }
}

const hasOwn = Object.prototype.hasOwnProperty;

/** tokenOf 가 왕복으로 JSON 의미를 얻는 값(toJSON·상자 원시값) — 그 아래 가지의 기억은 쓰이지 않는다. */
function hasJsonOverride(value: object): boolean {
  const proto = Object.getPrototypeOf(value);
  if (proto === Object.prototype || proto === Array.prototype || proto === null) {
    return typeof (value as { toJSON?: unknown }).toJSON === "function";
  }
  return typeof (value as { toJSON?: unknown }).toJSON === "function" || value instanceof Number || value instanceof String || value instanceof Boolean;
}

/**
 * 공유 항목(번들 타일셋 정의와 JSON 값이 같은 타일셋 항목) 하나에 미리 구운 요약을 심고 믿는다. 부르는 쪽이 값이 같음을 확인한다
 * (bundledTilesetDigests.ts). 심은 기억은 자식 기록이 없어(length -1) 믿음 밖의 요약에서는 절대 «그대로» 로 지나가지 않고 끝까지 다시 센다 —
 * 틀린 «안 바뀜» 은 믿음 안에서만, 그리고 항목을 제자리에서 고치지 않는다는 공유 항목 계약이 깨졌을 때만 생길 수 있다(trustedShared 와 같다).
 *
 * 왜(2026-11-26 실측, 빈 새 프로젝트 77MiB 중 번들 타일셋 74MiB): 조수 세션 첫 적용 권위 요약이 타일셋 49개를 처음부터 훑어 5.0s 였다.
 */
export function seedTrustedEntryDigest(entry: object, digest: string): void {
  const existing = memos.get(entry);
  if (existing) {
    if (existing.token === `#${digest}`) trustedShared.add(entry);
    return;
  }
  memos.set(entry, { keys: null, values: NO_SLOTS, tokens: NO_SLOTS, length: -1, token: `#${digest}` });
  trustedShared.add(entry);
}

/** 이 공유 항목의 요약 기억이 이미 있는가 — 구운 요약 심기(bundledTilesetDigests)가 값 비교를 건너뛸 때 쓴다. */
export function hasSharedEntryDigest(entry: object): boolean {
  return memos.has(entry);
}

/** 이 공유 항목이 이미 요약되었고 신뢰(trustedShared) 상태인가. */
export function isTrustedSharedEntry(entry: object): boolean {
  return trustedShared.has(entry) && memos.has(entry);
}

/** 믿은 공유 항목 기록을 모두 버린다 — 항목을 제자리에서 고칠 수 있는 구간(로드 정규화 등) 앞뒤에서 부른다. 이후 첫 요약은 끝까지 대조한다. */
export function forgetTrustedSharedEntries(): void {
  trustedShared = new WeakSet<object>();
  primedShared = new WeakSet<object>();
  immutableSharedEntries = new WeakSet<object>();
  immutableSharedCount = 0;
}

/** JSON 값의 토큰. 원시값·짧은 노드는 글 그대로, 긴 객체·배열은 `#` + 글의 요약. JSON 값이 없으면 undefined. */
function tokenOf(value: unknown, key: string): string | undefined {
  if (value === null) return "null";
  switch (typeof value) {
    case "string": case "number": case "boolean": return JSON.stringify(value);
    case "undefined": case "function": case "symbol": return undefined;
    case "bigint": return JSON.stringify(value); // JSON.stringify 와 같이 TypeError
    default: break;
  }
  const record = value as Record<string, unknown>;
  // canonicalJsonOf 와 같은 자리에서 같은 왕복으로 JSON 의미를 얻는다. 왕복 결과는 새 객체라 기억되지 않는다.
  if (hasJsonOverride(record)) {
    const parsed = JSON.parse(JSON.stringify({ [key]: value })) as Record<string, unknown>;
    return hasOwn.call(parsed, key) ? tokenOf(parsed[key], key) : undefined;
  }
  return nodeToken(record);
}

function tokenOfObject(value: object, key: string | number): string | undefined {
  if (hasJsonOverride(value)) {
    const k = typeof key === "string" ? key : String(key);
    const parsed = JSON.parse(JSON.stringify({ [k]: value })) as Record<string, unknown>;
    return hasOwn.call(parsed, k) ? tokenOf(parsed[k], k) : undefined;
  }
  return nodeToken(value as Record<string, unknown>);
}

function isObject(value: unknown): value is object {
  return value !== null && typeof value === "object";
}

function nodeToken(node: Record<string, unknown>): string {
  const memo = memos.get(node);
  if (memo !== undefined && ((verifiedInEpoch !== null && verifiedInEpoch.has(node)) || (trustingShared && (trustedShared.has(node) || primedShared.has(node))))) return memo.token;
  const isArray = Array.isArray(node);
  if (memo !== undefined) {
    if (isArray) {
      const items = node as unknown as unknown[];
      if (memo.keys === null && memo.length === items.length && isFreshArray(items, memo)) {
        if (verifiedInEpoch !== null) verifiedInEpoch.add(node);
        if (immutableSharedCount > 0 && immutableSharedEntries.has(node)) trustedShared.add(node);
        return memo.token;
      }
    } else if (memo.keys !== null && !hasPendingDefaultTilesets(node) && isFreshObject(node, memo)) {
      if (verifiedInEpoch !== null) verifiedInEpoch.add(node);
      if (immutableSharedCount > 0 && immutableSharedEntries.has(node)) trustedShared.add(node);
      return memo.token;
    }
  }
  const keys = isArray ? null : Object.keys(node);
  const items = isArray ? (node as unknown as unknown[]) : null;
  const length = keys ? keys.length : items!.length;
  if (memo !== undefined && !isArray && memo.length === length && isFresh(node, keys, items, length, memo)) {
    if (verifiedInEpoch !== null) verifiedInEpoch.add(node);
    if (immutableSharedCount > 0 && immutableSharedEntries.has(node)) trustedShared.add(node);
    return memo.token;
  }

  const values = new Array<unknown>(length);
  const tokens = new Array<string | undefined>(length);
  const pieces = new Array<string | undefined>(length);
  let objects = 0;
  const hasPendingDefaults = keys !== null && hasPendingDefaultTilesets(node);
  for (let index = 0; index < length; index++) {
    if (hasPendingDefaults) {
      const k = keys![index]!;
      if (pendingDefaultTilesetBuilder(node, k)) {
        const baked = bakedDigestForPendingDefaultTileset(k);
        if (baked !== undefined) {
          const token = `#${baked}`;
          pieces[index] = token;
          tokens[index] = token;
          objects += 1;
          continue;
        }
      }
    }
    // 배열 자리의 키(String(index))는 객체 자식이 toJSON 을 가질 때만 쓰인다(tokenOf) — 그때만 만든다.
    const value = keys ? node[keys[index]!] : items![index];
    const token = tokenOf(value, keys ? keys[index]! : isObject(value) ? String(index) : "");
    pieces[index] = token;
    if (isObject(value)) { tokens[index] = token; objects += 1; }
    else values[index] = value;
  }
  let text: string;
  if (keys) {
    const order = sortedKeyOrder(keys);
    let body = "";
    for (let at = 0; at < order.length; at++) {
      const index = order[at]!;
      if (pieces[index] === undefined) continue;
      body += `${body ? "," : ""}${quotedKey(keys[index]!)}:${pieces[index]}`;
    }
    text = `{${body}}`;
  } else {
    let body = "";
    for (let index = 0; index < length; index++) body += `${index ? "," : ""}${pieces[index] ?? "null"}`;
    text = `[${body}]`;
  }
  const token = text.length <= INLINE_TEXT ? text : `#${sha256HexTextSync(text)}`;
  memos.set(node, {
    keys: keys ? internKeys(keys) : null,
    values: objects === length ? NO_SLOTS : values,
    tokens: objects === 0 ? NO_SLOTS : tokens,
    length,
    token,
  });
  verifiedInEpoch?.add(node);
  if (immutableSharedEntries.has(node)) trustedShared.add(node);
  return token;
}

/**
 * 이 길이 이하의 노드는 해시하지 않고 글을 그대로 토큰으로 쓴다 — 타일 속성 같은 작은 객체 수만 개를
 * 하나씩 해시하는 비용을 없앤다. 글은 `{`·`[` 로, 해시 토큰은 `#` 로 시작해 둘이 겹치지 않는다.
 */
const INLINE_TEXT = 256;

function isFreshArray(items: readonly unknown[], memo: NodeMemo): boolean {
  const length = items.length;
  const values = memo.values;
  const tokens = memo.tokens;
  if (tokens === NO_SLOTS) {
    for (let index = 0; index < length; index++) {
      const value = items[index];
      if (value !== values[index] || isObject(value)) return false;
    }
    return true;
  }
  if (values === NO_SLOTS) {
    for (let index = 0; index < length; index++) {
      const value = items[index];
      if (!isObject(value) || tokenOfObject(value, index) !== tokens[index]) return false;
    }
    return true;
  }
  for (let index = 0; index < length; index++) {
    const value = items[index];
    const token = tokens[index];
    if (isObject(value)) {
      if (tokenOfObject(value, index) !== token) return false;
    } else if (token !== undefined || value !== values[index]) {
      return false;
    }
  }
  return true;
}

function isFreshObject(node: Record<string, unknown>, memo: NodeMemo): boolean {
  const memoKeys = memo.keys!;
  const length = memo.length;
  const values = memo.values;
  const tokens = memo.tokens;
  let index = 0;
  if (tokens === NO_SLOTS) {
    for (const key in node) {
      if (!hasOwn.call(node, key)) continue;
      if (index >= length || memoKeys[index] !== key) return false;
      const value = node[key];
      if (value !== values[index] || (value !== null && typeof value === "object")) return false;
      index++;
    }
    return index === length;
  }
  if (values === NO_SLOTS) {
    for (const key in node) {
      if (!hasOwn.call(node, key)) continue;
      if (index >= length || memoKeys[index] !== key) return false;
      const value = node[key];
      if (value === null || typeof value !== "object" || tokenOfObject(value, key) !== tokens[index]) return false;
      index++;
    }
    return index === length;
  }
  for (const key in node) {
    if (!hasOwn.call(node, key)) continue;
    if (index >= length || memoKeys[index] !== key) return false;
    const value = node[key];
    const token = tokens[index];
    if (value !== null && typeof value === "object") {
      if (tokenOfObject(value, key) !== token) return false;
    } else if (token !== undefined || value !== values[index]) {
      return false;
    }
    index++;
  }
  return index === length;
}

function isFresh(node: Record<string, unknown>, keys: readonly string[] | null, items: readonly unknown[] | null, length: number, memo: NodeMemo): boolean {
  if ((keys === null) !== (memo.keys === null)) return false;
  const hasPendingDefaults = keys !== null && hasPendingDefaultTilesets(node);
  for (let index = 0; index < length; index++) {
    if (keys && memo.keys![index] !== keys[index]) return false;
    if (hasPendingDefaults) {
      const k = keys![index]!;
      if (pendingDefaultTilesetBuilder(node, k)) {
        const baked = bakedDigestForPendingDefaultTileset(k);
        if (baked !== undefined) {
          if (`#${baked}` !== memo.tokens[index]) return false;
          continue;
        }
      }
    }
    const value = keys ? node[keys[index]!] : items![index];
    const token = memo.tokens[index];
    if (isObject(value)) {
      if (tokenOf(value, keys ? keys[index]! : String(index)) !== token) return false;
    } else if (token !== undefined || value !== memo.values[index]) {
      return false;
    }
  }
  return true;
}

/**
 * 복제본에 원본의 기억을 붙인다 — 스토어가 적용마다 프로젝트를 복제해도 다음 요약이 처음부터 다시 돌지 않게.
 * 기억은 스스로를 설명하는 기록이라(토큰은 키·원시값·자식 토큰만의 함수) 어느 노드에 붙어도 대조를 통과할 때만
 * 쓰인다. 짝이 틀리거나 원본이 그 뒤 바뀌었어도 결과는 틀리지 않고 그 가지만 다시 계산된다.
 */
export function shareContentDigests(source: unknown, copy: unknown): void {
  if (!isObject(source) || !isObject(copy) || source === copy) return;
  const from = source as Record<string, unknown>;
  const to = copy as Record<string, unknown>;
  const memo = memos.get(source);
  const isArray = Array.isArray(source);
  const hasPendingFrom = !isArray && hasPendingDefaultTilesets(from);
  const hasPendingTo = !isArray && hasPendingDefaultTilesets(to);
  if (memo) {
    if (memos.get(copy) === memo) return;
    if (!memos.has(copy)) memos.set(copy, memo);
    const tokens = memo.tokens;
    if (tokens === NO_SLOTS) return;
    const keys = memo.keys;
    for (let index = 0; index < tokens.length; index++) {
      if (tokens[index] === undefined) continue;
      const key = keys ? keys[index]! : index;
      if (typeof key === "string" && ((hasPendingFrom && pendingDefaultTilesetBuilder(from, key)) || (hasPendingTo && pendingDefaultTilesetBuilder(to, key)))) continue;
      shareContentDigests(from[key], to[key]);
    }
    return;
  }
  // 기억이 없는 노드(새로 만든 최상위 등) 아래에도 기억된 가지가 있을 수 있다.
  if (isArray) {
    for (let index = 0; index < source.length; index++) if (isObject(source[index])) shareContentDigests(source[index], to[index]);
  } else {
    for (const key of Object.keys(from)) {
      if ((hasPendingFrom && pendingDefaultTilesetBuilder(from, key)) || (hasPendingTo && pendingDefaultTilesetBuilder(to, key))) continue;
      if (isObject(from[key])) shareContentDigests(from[key], to[key]);
    }
  }
}

/**
 * JSON 값의 SHA-256 요약(64자 hex). 두 값의 요약이 같다 ⇔ `canonicalJsonOf` 결과가 같다.
 * 요약 글은 `canonicalJsonOf` 와 다르므로 그 문자열의 해시와 섞어 비교하지 않는다. JSON 값이 없으면 undefined.
 */
export function jsonContentDigest(value: unknown, key = ""): string | undefined {
  const token = tokenOf(value, key);
  if (token === undefined) return undefined;
  // 요약은 언제나 «노드 글»의 해시다 — 해시 토큰이면 이미 계산된 값을, 글 토큰이면 그 글을 해시한다.
  return token.startsWith("#") ? token.slice(1) : sha256HexTextSync(token);
}
