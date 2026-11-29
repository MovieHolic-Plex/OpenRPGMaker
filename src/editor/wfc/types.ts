/** North, east, south, west. `allowed[dir][symbol]` is a bitmask of symbols that may sit that way. */
export const WFC_DIR = { N: 0, E: 1, S: 2, W: 3 } as const;

export type WfcModel = {
  readonly symbols: readonly string[];
  /** Observed counts from the example maps, before the per-theme floor. */
  readonly counts: readonly number[];
  /** Representative map tile written before autotile shaping. */
  readonly tiles: readonly number[];
  /** Set when the symbol is one autotile terrain, not a single cell. */
  readonly autotileGroupIds: readonly (string | null)[];
  readonly allowed: readonly (readonly number[])[];
};

export type WfcThemeId = "forest" | "village" | "field";

export type WfcSolveRequest = {
  readonly width: number;
  readonly height: number;
  readonly weights: readonly number[];
  /** Four rows, each a bitmask per symbol. */
  readonly allowed: readonly (readonly number[])[];
  /** Starting domain per cell. 0 is an immediate contradiction. */
  readonly initial: readonly number[];
  readonly seed: number;
  /** Extra weight for a symbol already chosen on a collapsed neighbor. 0 keeps the raw model. */
  readonly neighborBias: number;
  readonly chunkRows: number;
  readonly overlap: number;
  readonly maxRestarts: number;
  /** Symbol names parallel to the bit index. The prop pass reads these. */
  readonly symbols?: readonly string[];
  readonly theme?: WfcThemeId;
  readonly density?: "sparse" | "normal" | "dense";
  /** Test hook. Production uses mulberry32(seed). */
  readonly rng?: () => number;
};

export type WfcPropWrite = { readonly x: number; readonly y: number; readonly tile: number };

export type WfcSolveOk = {
  readonly ok: true;
  readonly grid: readonly number[];
  readonly restarts: number;
  readonly backtracks: number;
  readonly chunks: number;
  readonly ms: number;
  /** Upper-layer tiles in region-local coordinates. The worker fills this. */
  readonly upper?: readonly WfcPropWrite[];
};

export type WfcSolveFail = {
  readonly ok: false;
  readonly reason: "contradiction";
  readonly restarts: number;
  readonly backtracks: number;
  readonly chunks: number;
  readonly ms: number;
};

export type WfcSolveResult = WfcSolveOk | WfcSolveFail;

export type WfcWorkerIn = {
  readonly id: number;
  readonly request: Omit<WfcSolveRequest, "rng">;
};

export type WfcWorkerProgress = {
  readonly id: number;
  readonly kind: "chunk";
  readonly index: number;
  readonly count: number;
};

export type WfcWorkerDone = {
  readonly id: number;
  readonly kind: "done";
  readonly result: WfcSolveResult;
};
