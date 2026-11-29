import { placeThemeProps } from "@/editor/wfc/props";
import { solveWfc } from "@/editor/wfc/solver";
import type { WfcSolveRequest, WfcSolveResult, WfcWorkerDone, WfcWorkerIn, WfcWorkerProgress } from "@/editor/wfc/types";

type Pending = {
  readonly request: WfcSolveRequest;
  readonly resolve: (result: WfcSolveResult) => void;
};

let worker: Worker | null = null;
let workerFailed = false;
let nextId = 1;
const pending = new Map<number, Pending>();

/** Prefer the worker. If it cannot start, solve on this thread so the brush still paints. */
export function solveWfcOffThread(request: WfcSolveRequest): Promise<WfcSolveResult> {
  const handle = workerFailed ? null : ensureWorker();
  if (!handle) {
    markTransport("main");
    return Promise.resolve(withProps(request, solveWfc(request)));
  }
  markTransport("worker");
  const id = nextId;
  nextId += 1;
  return new Promise((resolve) => {
    pending.set(id, { request, resolve });
    const message: WfcWorkerIn = {
      id,
      request: {
        width: request.width,
        height: request.height,
        weights: request.weights,
        allowed: request.allowed,
        initial: request.initial,
        seed: request.seed,
        neighborBias: request.neighborBias,
        chunkRows: request.chunkRows,
        overlap: request.overlap,
        maxRestarts: request.maxRestarts,
        symbols: request.symbols,
        theme: request.theme,
        density: request.density,
      },
    };
    handle.postMessage(message);
  });
}

function withProps(request: WfcSolveRequest, result: WfcSolveResult): WfcSolveResult {
  if (!result.ok || result.upper !== undefined || !request.theme || !request.symbols) return result;
  const ground = result.grid.map((index) => request.symbols?.[index] ?? "grass");
  return {
    ...result,
    upper: placeThemeProps({ theme: request.theme, width: request.width, height: request.height, ground, seed: request.seed, density: request.density }),
  };
}

function markTransport(kind: "worker" | "main"): void {
  if (typeof window === "undefined") return;
  (window as unknown as { __oprnWfcTransport?: string }).__oprnWfcTransport = kind;
}

function ensureWorker(): Worker | null {
  if (worker) return worker;
  if (typeof Worker === "undefined") return null;
  try {
    worker = new Worker(new URL("./wfc.worker.ts", import.meta.url), { type: "module" });
  } catch {
    workerFailed = true;
    return null;
  }
  worker.onmessage = (event: MessageEvent<WfcWorkerProgress | WfcWorkerDone>) => {
    const message = event.data;
    if (message.kind !== "done") return;
    const waiter = pending.get(message.id);
    pending.delete(message.id);
    waiter?.resolve(message.result);
  };
  worker.onerror = () => {
    workerFailed = true;
    worker?.terminate();
    worker = null;
    for (const [id, waiter] of pending) {
      pending.delete(id);
      waiter.resolve(withProps(waiter.request, solveWfc(waiter.request)));
    }
  };
  return worker;
}
