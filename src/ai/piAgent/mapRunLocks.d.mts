import type { Project } from "@/project/types";
export interface MapRunLockRegion {
  readonly mapId: string;
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
}
export type MapRunClaim = { readonly ok: true; readonly release: () => void }
  | { readonly ok: false; readonly owner: string; readonly mapIds: readonly string[] | null };
export function normalizeMapRunRegion(region: { readonly mapId?: string; readonly x?: number; readonly y?: number; readonly width?: number; readonly height?: number; readonly w?: number; readonly h?: number } | null | undefined): MapRunLockRegion | null;
export function mapRunRegionsOverlap(a: MapRunLockRegion | null | undefined, b: MapRunLockRegion | null | undefined): boolean;
export function mapRunRegion(request: { readonly mode?: string; readonly region?: { readonly mapId?: string; readonly x?: number; readonly y?: number; readonly width?: number; readonly height?: number } | null }): MapRunLockRegion | null;
export function createMapRunLocks(): {
  acquire(projectKey: string | null, mapIds: readonly string[] | null, owner: string, independent?: readonly string[], region?: MapRunLockRegion | null): MapRunClaim;
  busy(): boolean;
  bindSignal(signal: AbortSignal, release: () => void): void;
  releaseSignal(signal: AbortSignal): void;
  refreshBundles(projectKey: string | null, project: Pick<Project, "mapTree">): void;
  subscribe(listener: () => void): () => void;
};
/** 겹치는 잠금이 풀릴 때까지 기다렸다가 잡는다. signal 이 끊기면 null. onWait 는 처음 막혔을 때 한 번. */
export function acquireWhenFree(
  locks: Pick<ReturnType<typeof createMapRunLocks>, "subscribe">,
  attempt: () => MapRunClaim,
  signal?: AbortSignal | null,
  onWait?: ((blocked: Extract<MapRunClaim, { ok: false }>) => void) | null,
): Promise<Extract<MapRunClaim, { ok: true }> | null>;
export function mapRunBundleIds(project: Pick<Project, "mapTree">, mapIds: readonly string[], independent?: readonly string[]): string[];
export function independentMapRunRoots(project: Pick<Project, "mapTree">, mapIds: readonly string[]): string[];
export function mapRunScope(request: {
  readonly mode?: string;
  readonly mapIds?: readonly string[];
  readonly project: Pick<Project, "mapTree">;
  readonly scopeStrict?: boolean;
  readonly mapBundleMerge?: boolean;
  readonly region?: MapRunLockRegion | null;
  readonly leadOrchestrator?: boolean;
  readonly independentMapIds?: readonly string[];
}): string[] | null;
export function settleMapRuns<T>(runs: readonly Promise<T>[]): Promise<T[]>;
