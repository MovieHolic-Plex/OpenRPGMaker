// editor/aiThreadSeen.ts — 스레드·맵별 「마지막으로 봄」 기록(2026-11-28, 설계 §5.2).
//
// 정본: 브라우저 로컬 IndexedDB `oprn-ai-records` 의 `threadSeen` 저장소(Node·폴백은 메모리).
// 프로젝트 데이터(`project.sqlite`)에는 절대 넣지 않는다 — 누가 언제 열어 봤는지는 사용자 기기 상태다.
//
// 규칙:
// - 스레드: 조수 결과가 있는 대화(`hasResult`)를 아직 한 번도 안 열었으면 `new`(「새로」),
//   마지막으로 연 뒤 더 새 결과(`savedAt > seenAt`)가 저장됐으면 `changed`(「바뀜」).
// - 맵: 조수가 새로 만든 맵을 아직 한 번도 안 열었으면 `new`(「새로」),
//   사용자가 보지 않는 동안 조수가 맵을 고쳤으면(`aiModifiedAt > seenAt`) `changed`(「바뀜」).

import {
  AI_RECORD_STORES,
  mutateAiRecord,
  readAiRecord,
  registerAiRecordDbResetHook,
} from "@/ai/aiRecordDb";
import { createPendingWorkTracker } from "@/util/pendingWork";

export type ThreadFreshness = "new" | "changed";

export interface MapSeenEntry {
  readonly aiCreatedAt?: number;
  readonly aiModifiedAt?: number;
  readonly seenAt?: number;
}

interface ScopeSeenRow {
  readonly id: string;
  readonly scope: string;
  readonly threads: Readonly<Record<string, number>>;
  readonly maps: Readonly<Record<string, MapSeenEntry>>;
}

interface MutableScopeSeen {
  threads: Record<string, number>;
  maps: Record<string, MapSeenEntry>;
}

const STORE = AI_RECORD_STORES.threadSeen;
const rowIdFor = (scope: string): string => `scope:${scope}`;

const scopeCache = new Map<string, MutableScopeSeen>();
const loadPromises = new Map<string, Promise<void>>();
const listeners = new Set<() => void>();
const pendingWork = createPendingWorkTracker();
let cacheEpoch = 0;

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isFiniteTime(value: unknown): value is number {
  return typeof value === "number" && Number.isFinite(value) && value >= 0;
}

function sanitizeRow(raw: unknown): MutableScopeSeen {
  const threads: Record<string, number> = {};
  const maps: Record<string, MapSeenEntry> = {};
  if (!isObject(raw)) return { threads, maps };
  if (isObject(raw.threads)) {
    for (const [id, at] of Object.entries(raw.threads)) {
      if (id.trim() && isFiniteTime(at)) threads[id] = at;
    }
  }
  if (isObject(raw.maps)) {
    for (const [mapId, entry] of Object.entries(raw.maps)) {
      if (!mapId.trim() || !isObject(entry)) continue;
      const aiCreatedAt = isFiniteTime(entry.aiCreatedAt) ? entry.aiCreatedAt : undefined;
      const aiModifiedAt = isFiniteTime(entry.aiModifiedAt) ? entry.aiModifiedAt : undefined;
      const seenAt = isFiniteTime(entry.seenAt) ? entry.seenAt : undefined;
      if (aiCreatedAt !== undefined || aiModifiedAt !== undefined || seenAt !== undefined) {
        maps[mapId] = {
          ...(aiCreatedAt === undefined ? {} : { aiCreatedAt }),
          ...(aiModifiedAt === undefined ? {} : { aiModifiedAt }),
          ...(seenAt === undefined ? {} : { seenAt }),
        };
      }
    }
  }
  return { threads, maps };
}

function getOrCreateCache(scope: string): MutableScopeSeen {
  let entry = scopeCache.get(scope);
  if (!entry) {
    entry = { threads: {}, maps: {} };
    scopeCache.set(scope, entry);
  }
  return entry;
}

function mergeIntoCache(scope: string, stored: MutableScopeSeen): void {
  const local = getOrCreateCache(scope);
  for (const [id, at] of Object.entries(stored.threads)) {
    local.threads[id] = Math.max(local.threads[id] ?? 0, at);
  }
  for (const [mapId, remoteMap] of Object.entries(stored.maps)) {
    const prev = local.maps[mapId];
    const aiCreatedAt = prev?.aiCreatedAt !== undefined && remoteMap.aiCreatedAt !== undefined
      ? Math.min(prev.aiCreatedAt, remoteMap.aiCreatedAt)
      : (prev?.aiCreatedAt ?? remoteMap.aiCreatedAt);
    const aiModifiedAt = prev?.aiModifiedAt !== undefined || remoteMap.aiModifiedAt !== undefined
      ? Math.max(prev?.aiModifiedAt ?? 0, remoteMap.aiModifiedAt ?? 0)
      : undefined;
    const seenAt = prev?.seenAt !== undefined || remoteMap.seenAt !== undefined
      ? Math.max(prev?.seenAt ?? 0, remoteMap.seenAt ?? 0)
      : undefined;
    local.maps[mapId] = {
      ...(aiCreatedAt === undefined ? {} : { aiCreatedAt }),
      ...(aiModifiedAt === undefined ? {} : { aiModifiedAt }),
      ...(seenAt === undefined ? {} : { seenAt }),
    };
  }
}

function emit(): void {
  for (const listener of [...listeners]) {
    try { listener(); } catch (error) { console.warn("[aiThreadSeen] listener", error); }
  }
}

async function persistScope(scope: string): Promise<void> {
  const epoch = cacheEpoch;
  await mutateAiRecord(STORE, rowIdFor(scope), (current) => {
    if (epoch !== cacheEpoch) return undefined;
    const stored = sanitizeRow(current);
    mergeIntoCache(scope, stored);
    const merged = getOrCreateCache(scope);
    const next: ScopeSeenRow = {
      id: rowIdFor(scope),
      scope,
      threads: { ...merged.threads },
      maps: { ...merged.maps },
    };
    return next;
  });
}

/** 프로젝트 범위의 마지막 봄 기록을 IndexedDB 에서 읽어 캐시를 데운다. */
export function ensureThreadSeenScope(scope: string | null): Promise<void> {
  if (!scope) return Promise.resolve();
  const existing = loadPromises.get(scope);
  if (existing) return existing;
  const epoch = cacheEpoch;
  const task = pendingWork.track((async () => {
    try {
      const row = await readAiRecord<ScopeSeenRow>(STORE, rowIdFor(scope));
      if (epoch !== cacheEpoch) return;
      if (row) {
        mergeIntoCache(scope, sanitizeRow(row));
        emit();
      } else {
        getOrCreateCache(scope);
      }
    } catch (error) {
      console.warn("[aiThreadSeen] 마지막 봄 기록을 읽지 못했습니다:", error);
    }
  })());
  loadPromises.set(scope, task);
  return task;
}

/** 사용자가 이 스레드를 열어 보았음을 기록한다. */
export function markThreadSeen(scope: string | null, threadId: string, seenAt = Date.now()): Promise<void> {
  if (!scope || !threadId) return Promise.resolve();
  const cache = getOrCreateCache(scope);
  const prev = cache.threads[threadId];
  const next = Math.max(prev ?? 0, seenAt);
  if (prev === next) return Promise.resolve();
  cache.threads[threadId] = next;
  emit();
  return pendingWork.track(persistScope(scope).catch((error) => {
    console.warn("[aiThreadSeen] 스레드 열람 기록 저장 실패:", error);
  }));
}

/** 스레드 삭제 때 열람 기록도 함께 정리한다. */
export function forgetThreadSeen(scope: string | null, threadId: string): Promise<void> {
  if (!scope || !threadId) return Promise.resolve();
  const cache = scopeCache.get(scope);
  if (cache && threadId in cache.threads) {
    delete cache.threads[threadId];
    emit();
  }
  const epoch = cacheEpoch;
  return pendingWork.track(
    mutateAiRecord(STORE, rowIdFor(scope), (current) => {
      if (epoch !== cacheEpoch) return undefined;
      const stored = sanitizeRow(current);
      mergeIntoCache(scope, stored);
      const merged = getOrCreateCache(scope);
      delete merged.threads[threadId];
      const next: ScopeSeenRow = {
        id: rowIdFor(scope),
        scope,
        threads: { ...merged.threads },
        maps: { ...merged.maps },
      };
      return next;
    }).then(() => undefined, () => undefined),
  );
}

/** 사용자가 이 맵을 열어 보았음을 기록한다. */
export function markMapSeen(scope: string | null, mapId: string, seenAt = Date.now()): Promise<void> {
  if (!scope || !mapId) return Promise.resolve();
  const cache = getOrCreateCache(scope);
  const prev = cache.maps[mapId];
  const prevFreshness = mapFreshnessFor(scope, mapId);
  const nextSeen = Math.max(prev?.seenAt ?? 0, seenAt);
  if (prev?.seenAt === nextSeen) return Promise.resolve();
  cache.maps[mapId] = { ...(prev ?? {}), seenAt: nextSeen };
  const nextFreshness = mapFreshnessFor(scope, mapId);
  // freshness 표시("new"/"changed" → undefined)가 실제로 바뀐 경우에만 구독자(맵 트리 재렌더)에 알린다.
  // AI 가 건드리지 않은 일반 맵 전환마다 36+개 맵 행을 통째로 재렌더하지 않는다.
  if (prevFreshness !== nextFreshness) emit();
  return pendingWork.track(persistScope(scope).catch((error) => {
    console.warn("[aiThreadSeen] 맵 열람 기록 저장 실패:", error);
  }));
}

export interface AiMapTouch {
  readonly mapId: string;
  readonly created: boolean;
  readonly viewedNow: boolean;
}

/** 조수가 맵을 새로 만들었거나 고쳤을 때 기록한다. 지금 보고 있는 맵은 그 자리에서 확인한 것으로 친다. */
export function recordAiMapTouches(
  scope: string | null,
  touches: readonly AiMapTouch[],
  at = Date.now(),
): Promise<void> {
  if (!scope || touches.length === 0) return Promise.resolve();
  const cache = getOrCreateCache(scope);
  let changed = false;
  for (const touch of touches) {
    if (!touch.mapId) continue;
    const prev = cache.maps[touch.mapId];
    if (touch.created) {
      const aiCreatedAt = prev?.aiCreatedAt ?? at;
      const aiModifiedAt = Math.max(prev?.aiModifiedAt ?? 0, at);
      const seenAt = touch.viewedNow ? Math.max(prev?.seenAt ?? 0, at) : prev?.seenAt;
      cache.maps[touch.mapId] = {
        aiCreatedAt,
        aiModifiedAt,
        ...(seenAt === undefined ? {} : { seenAt }),
      };
      changed = true;
    } else {
      const aiModifiedAt = Math.max(prev?.aiModifiedAt ?? 0, at);
      const seenAt = touch.viewedNow
        ? Math.max(prev?.seenAt ?? 0, at)
        : (prev?.seenAt ?? (prev?.aiCreatedAt !== undefined ? undefined : 0));
      cache.maps[touch.mapId] = {
        ...(prev?.aiCreatedAt === undefined ? {} : { aiCreatedAt: prev.aiCreatedAt }),
        aiModifiedAt,
        ...(seenAt === undefined ? {} : { seenAt }),
      };
      changed = true;
    }
  }
  if (!changed) return Promise.resolve();
  emit();
  return pendingWork.track(persistScope(scope).catch((error) => {
    console.warn("[aiThreadSeen] 맵 변경 표식 저장 실패:", error);
  }));
}

/** 스레드 한 줄의 「새로」·「바뀜」 판정(순수 조회). */
export function threadFreshnessFor(
  scope: string | null,
  summary: { readonly id: string; readonly savedAt: number; readonly resultAt?: number; readonly hasResult?: boolean },
): ThreadFreshness | undefined {
  if (!scope || !summary.hasResult) return undefined;
  const seenAt = scopeCache.get(scope)?.threads[summary.id];
  if (seenAt === undefined) return "new";
  const resultAt = summary.resultAt ?? summary.savedAt;
  if (resultAt > seenAt) return "changed";
  return undefined;
}

/** 맵 한 줄 자체의 「새로」(조수가 만든 미열람 맵) · 「바뀜」(마지막 열람 뒤 조수가 수정) 판정. */
export function mapFreshnessFor(scope: string | null, mapId: string): ThreadFreshness | undefined {
  if (!scope || !mapId) return undefined;
  const entry = scopeCache.get(scope)?.maps[mapId];
  if (!entry) return undefined;
  if (entry.aiCreatedAt !== undefined && entry.seenAt === undefined) return "new";
  if (entry.aiModifiedAt !== undefined && entry.aiModifiedAt > (entry.seenAt ?? 0)) return "changed";
  return undefined;
}

export function subscribeThreadSeen(listener: () => void): () => void {
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}

export function whenAiThreadSeenSettled(): Promise<void> {
  return pendingWork.settled();
}

export function resetAiThreadSeenForTests(): void {
  cacheEpoch += 1;
  scopeCache.clear();
  loadPromises.clear();
}

registerAiRecordDbResetHook(() => {
  resetAiThreadSeenForTests();
});
