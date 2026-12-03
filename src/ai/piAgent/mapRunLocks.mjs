// Shared by the browser, companion relay and team worker. Claims are synchronous:
// ownership is established before any await, model call or project snapshot.
export function normalizeMapRunRegion(region) {
  if (!region || typeof region !== "object") return null;
  const mapId = typeof region.mapId === "string" && region.mapId.trim() ? region.mapId : null;
  const x = region.x;
  const y = region.y;
  const width = region.width ?? region.w;
  const height = region.height ?? region.h;
  if (!mapId || ![x, y, width, height].every(Number.isInteger)) return null;
  if (width < 1 || height < 1) return null;
  return { mapId, x, y, width, height };
}

export function mapRunRegionsOverlap(a, b) {
  if (!a || !b || a.mapId !== b.mapId) return false;
  return a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height;
}

export function mapRunRegion(request) {
  if (!request || request.mode === "team") return null;
  return normalizeMapRunRegion(request.region);
}

export function createMapRunLocks() {
  const active = new Set();
  const listeners = new Set();
  const signalReleases = new WeakMap();
  return {
    // independent: 이 차지의 묶음에서 빼는 맵(따로 맡은 세계 노드, mapBundle.ts MapBundleResult.independentMapIds). 비우면 부분 트리 전부.
    // region: 같은 맵이라도 겹치지 않는 드래그 영역끼리는 동시에 실행할 수 있게 사각형 단위로 잠근다.
    acquire(projectKey, mapIds, owner, independent = [], region = null) {
      const normalizedRegion = normalizeMapRunRegion(region);
      const maps = mapIds === null ? null : new Set(mapIds);
      const lockRegion = normalizedRegion && maps !== null && maps.size === 1 && maps.has(normalizedRegion.mapId)
        ? normalizedRegion
        : null;
      for (const claim of active) {
        // An older caller without project identity must not bypass known callers.
        if (projectKey !== null && claim.projectKey !== null && claim.projectKey !== projectKey) continue;
        const overlap = maps === null ? claim.maps : claim.maps === null ? maps : new Set([...maps].filter(id => claim.maps.has(id)));
        if (overlap === null || overlap.size > 0) {
          // 두 실행 모두 같은 단일 맵의 영역을 잠갔고 사각형이 겹치지 않으면 동시 실행을 허용한다.
          if (lockRegion && claim.region && lockRegion.mapId === claim.region.mapId
            && overlap !== null && overlap.size === 1 && overlap.has(lockRegion.mapId)
            && !mapRunRegionsOverlap(claim.region, lockRegion)) {
            continue;
          }
          return { ok: false, owner: claim.owner, mapIds: overlap === null ? null : [...overlap] };
        }
      }
      const claim = { projectKey, maps, owner, independent, region: lockRegion };
      active.add(claim);
      return { ok: true, release: () => {
        if (active.delete(claim)) queueMicrotask(() => { for (const listener of listeners) listener(); });
      } };
    },
    busy() { return active.size > 0; },
    // 중단된 실행의 자물쇠를 그 신호에 묶인 청구만 푼다. 늦게 끝난 finally 가 새 실행의 청구를 지우지 않는다.
    bindSignal(signal, release) {
      if (!signal || typeof release !== "function") return;
      const previous = signalReleases.get(signal);
      signalReleases.set(signal, () => { previous?.(); release(); });
    },
    releaseSignal(signal) {
      const release = signal ? signalReleases.get(signal) : undefined;
      if (signal) signalReleases.delete(signal);
      release?.();
    },
    refreshBundles(projectKey, project) {
      for (const claim of active) if (claim.maps !== null && claim.region === null && (claim.projectKey === projectKey || claim.projectKey === null || projectKey === null)) {
        claim.maps = new Set(mapRunBundleIds(project, [...claim.maps], claim.independent));
      }
    },
    subscribe(listener) { listeners.add(listener); return () => { listeners.delete(listener); }; },
  };
}

// 잠금이 겹치면 거절하지 않고 풀릴 때까지 기다린다(2026-11-30 사용자 「이런 말이 왜 뜨는거냐」).
// 채팅 대기열(aiMapRunQueue)은 스레드의 집 맵 하나만 키로 보지만, 잠금은 그 맵의 하위 트리 전체를 잡는다 — 시작 맵은
// 맵 트리의 뿌리라 모든 맵을 품는다. 그래서 시작 맵에서 도는 작업이 있으면 새 맵 스레드는 대기열을 바로 통과한 뒤
// 여기서 「같은 맵의 조수 작업이 이미 진행 중」으로 0초 만에 버려졌다. attempt 는 매번 최신 맵 트리로 다시 잡는 함수다.
// signal 이 끊기면 null.
export function acquireWhenFree(locks, attempt, signal = null, onWait = null) {
  if (signal?.aborted) return Promise.resolve(null);
  const first = attempt();
  if (first.ok) return Promise.resolve(first);
  onWait?.(first);
  if (signal?.aborted) return Promise.resolve(null);
  return new Promise(resolve => {
    let done = false;
    const finish = (value) => {
      if (done) return;
      done = true;
      unsubscribe();
      signal?.removeEventListener("abort", onAbort);
      resolve(value);
    };
    const onAbort = () => finish(null);
    const unsubscribe = locks.subscribe(() => {
      if (done) return;
      const next = attempt();
      if (next.ok) finish(next);
    });
    signal?.addEventListener("abort", onAbort, { once: true });
  });
}

/**
 * Ownership includes the map's subtree: the existing merger accepts that bundle.
 * Maps in `independent` (other than the requested roots) start their own bundle, so a parent's ownership stops there.
 */
export function mapRunBundleIds(project, mapIds, independent = []) {
  const ids = new Set(mapIds);
  const roots = new Set(mapIds);
  const separate = new Set(independent.filter(id => !roots.has(id)));
  const visit = (node, inherited, seen) => {
    if (!node || typeof node !== "object" || seen.has(node)) return;
    seen.add(node);
    // A separately owned map ends the parent's ownership; a requested root below it still owns its own subtree.
    const owned = roots.has(node.mapId) || (inherited && !separate.has(node.mapId));
    if (owned && typeof node.mapId === "string") ids.add(node.mapId);
    for (const child of node.children ?? []) visit(child, owned, seen);
  };
  visit(project?.mapTree, false, new Set());
  return [...ids];
}

/** Unrestricted and team requests can touch any map, including maps created later. */
export function mapRunScope(request) {
  if (request?.leadOrchestrator === true) return [];
  const region = mapRunRegion(request);
  if (region) return [region.mapId];
  if (request.mode === "team" || !request.mapIds?.length) return null;
  if (Array.isArray(request.independentMapIds) && request.independentMapIds.length > 0) {
    return mapRunBundleIds(request.project, request.mapIds, request.independentMapIds);
  }
  return mapRunBundleIds(request.project, request.mapIds);
}

/** One root request already owns its descendants. Repeated/contained targets do not spawn workers. */
export function independentMapRunRoots(project, mapIds) {
  const unique = [...new Set(mapIds)];
  return unique.filter(id => !unique.some(other => other !== id && mapRunBundleIds(project, [other]).includes(id)));
}

/** An early failure must not retire ownership while another child is still running. */
export async function settleMapRuns(runs) {
  const settled = await Promise.allSettled(runs);
  return settled.map(result => {
    if (result.status === "rejected") throw result.reason;
    return result.value;
  });
}
