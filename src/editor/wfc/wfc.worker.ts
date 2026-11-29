import { placeThemeProps } from "@/editor/wfc/props";
import { solveWfcStrips } from "@/editor/wfc/solver";
import type { WfcSolveResult, WfcWorkerDone, WfcWorkerIn, WfcWorkerProgress } from "@/editor/wfc/types";

type Scope = {
  onmessage: ((event: MessageEvent<WfcWorkerIn>) => void) | null;
  postMessage(message: WfcWorkerProgress | WfcWorkerDone): void;
};

const scope = globalThis as unknown as Scope;

scope.onmessage = (event) => {
  const { id, request } = event.data;
  void run(id, request);
};

async function run(id: number, request: WfcWorkerIn["request"]): Promise<void> {
  const grid = new Int16Array(request.width * request.height).fill(-1);
  const job = solveWfcStrips(request);
  let restarts = 0;
  let backtracks = 0;
  const started = typeof performance !== "undefined" ? performance.now() : Date.now();
  for (let index = 0; index < job.count; index += 1) {
    const step = job.run(index, grid);
    restarts += step.restarts;
    backtracks += step.backtracks;
    if (!step.ok) {
      const result: WfcSolveResult = { ok: false, reason: "contradiction", restarts, backtracks, chunks: job.count, ms: elapsed(started) };
      scope.postMessage({ id, kind: "done", result });
      return;
    }
    if (!step.done) {
      const progress: WfcWorkerProgress = { id, kind: "chunk", index, count: job.count };
      scope.postMessage(progress);
      await new Promise((resolve) => setTimeout(resolve, 0));
    }
  }
  const names = request.symbols ?? [];
  const ground = Array.from(grid, (index) => names[index] ?? "grass");
  const upper = request.theme && names.length > 0
    ? placeThemeProps({ theme: request.theme, width: request.width, height: request.height, ground, seed: request.seed, density: request.density })
    : [];
  const result: WfcSolveResult = { ok: true, grid: Array.from(grid), restarts, backtracks, chunks: job.count, ms: elapsed(started), upper };
  scope.postMessage({ id, kind: "done", result });
}

function elapsed(started: number): number {
  return (typeof performance !== "undefined" ? performance.now() : Date.now()) - started;
}
