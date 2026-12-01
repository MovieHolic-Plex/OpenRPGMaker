// Unified lazy-loaded 3D / 2.5D Opening Runtime Controller & Deterministic Preview Seeker.
// Loaded via dynamic `import('./opening3d/playOpening3D')` ONLY when an animatic scene specifies `composition.engine3d`,
// so pure 2D games pay zero Three.js bundle cost on boot.
import type { OpeningAnimatic } from "@/project/openingAnimatic";
import type { Opening3DEngineSpec } from "@/project/openingEngineCatalog";
import type { Project } from "@/project/types";
import type { Opening3DInstance } from "./common3d";
import { createDepthMesh25DEngine } from "./depthMesh25DEngine";
import { createHd2dDioramaEngine } from "./hd2dDioramaEngine";
import { createPixelated3DEngine } from "./pixelated3DEngine";
import { createPs1Retro3DEngine } from "./ps1Retro3DEngine";
import { createVoxelBakedAoEngine } from "./voxelBakedAoEngine";

const STALL_FRAME_MS = 50;

export async function createOpening3DInstance(options: {
  readonly spec: Opening3DEngineSpec;
  readonly project: Project;
  readonly width: number;
  readonly height: number;
  readonly signal?: AbortSignal;
}): Promise<Opening3DInstance> {
  const { spec, project, width, height, signal } = options;
  switch (spec.engine) {
    case "hd2d-diorama":
      return createHd2dDioramaEngine(spec, project, width, height, signal);
    case "depth-mesh-25d":
      return createDepthMesh25DEngine(spec, project, width, height, signal);
    case "ps1-retro-3d":
      return createPs1Retro3DEngine(spec, width, height);
    case "pixelated-3d":
      return createPixelated3DEngine(spec, width, height);
    case "voxel-baked-ao":
      return createVoxelBakedAoEngine(spec, width, height);
  }
}

export function playOpening3D(options: {
  readonly project: Project;
  readonly canvas: HTMLCanvasElement;
  readonly composition: OpeningAnimatic;
  readonly durationMs: number;
  readonly signal: AbortSignal;
  readonly reducedMotion?: boolean;
  readonly holdClockThroughStalls?: boolean;
  readonly onPreload?: () => Promise<void>;
  readonly onTick?: (clampedMs: number, ending: boolean, startedNow: number, effectiveDurationMs: number) => void;
  readonly onReady: () => void;
  readonly onError: (message: string) => void;
  readonly onDone: () => void;
}): { readonly ready: Promise<void>; readonly stop: () => void } {
  const { project, canvas, composition, durationMs, signal, reducedMotion, holdClockThroughStalls } = options;
  const spec = composition.engine3d;
  if (!spec) {
    options.onError("Missing engine3d spec.");
    return { ready: Promise.resolve(), stop: () => undefined };
  }

  const view = canvas.ownerDocument.defaultView ?? window;
  const internalAbort = new AbortController();
  const activeSignal = AbortSignal.any([signal, internalAbort.signal]);
  let stopped = false;
  let rafId = 0;
  let instance: Opening3DInstance | undefined;

  const stop = (): void => {
    if (stopped) return;
    stopped = true;
    internalAbort.abort();
    view.cancelAnimationFrame(rafId);
    signal.removeEventListener("abort", stop);
    instance?.dispose();
    instance = undefined;
  };
  signal.addEventListener("abort", stop, { once: true });

  const ready = (async () => {
    try {
      const box = canvas.getBoundingClientRect();
      const targetW = Math.min(1280, Math.max(480, Math.round(box.width || composition.width || 1280)));
      const targetH = Math.min(720, Math.max(270, Math.round(box.height || composition.height || 720)));
      canvas.width = targetW;
      canvas.height = targetH;
      const outCtx = canvas.getContext("2d");
      if (!outCtx) throw new Error("2D canvas context unavailable for 3D opening.");

      const [created] = await Promise.all([
        createOpening3DInstance({ spec, project, width: targetW, height: targetH, signal: activeSignal }),
        options.onPreload ? options.onPreload() : Promise.resolve(),
      ]);
      instance = created;
      if (stopped || signal.aborted) {
        instance.dispose();
        instance = undefined;
        return;
      }

      const effectiveDurationMs = Math.max(1000, durationMs || Math.round(instance.durationSec * 1000));
      const initialSec = reducedMotion ? Math.max(0, Math.min(instance.durationSec, instance.durationSec * 0.72)) : 0;
      instance.render(outCtx, initialSec);
      canvas.dataset.engine3d = spec.engine;
      canvas.dataset.timeMs = "0";
      options.onReady();

      let started = view.performance.now();
      let lastNow = started;
      let clock = 0;
      const tick = (now: number): void => {
        if (stopped || signal.aborted || !instance) return;
        const elapsedMs = holdClockThroughStalls
          ? (clock += Math.min(STALL_FRAME_MS, Math.max(0, now - lastNow)), (lastNow = now), clock)
          : now - started;
        const clampedMs = Math.min(effectiveDurationMs, elapsedMs);
        const ending = clampedMs >= effectiveDurationMs;
        canvas.dataset.timeMs = String(Math.round(clampedMs));
        if (!reducedMotion) {
          try {
            const tSec = (clampedMs / effectiveDurationMs) * instance.durationSec;
            instance.render(outCtx, tSec);
          } catch (err) {
            stop();
            options.onError(err instanceof Error ? err.message : String(err));
            return;
          }
        }
        options.onTick?.(clampedMs, ending, started, effectiveDurationMs);
        if (ending) {
          stop();
          options.onDone();
        } else {
          rafId = view.requestAnimationFrame(tick);
        }
      };
      started = lastNow = view.performance.now();
      rafId = view.requestAnimationFrame(tick);
    } catch (err) {
      if (!stopped && !signal.aborted) {
        stop();
        options.onError(err instanceof Error ? err.message : String(err));
      }
    }
  })();

  return { ready, stop };
}

/** Deterministic frame renderer for Editor & AI `preview_opening_animatic` on 3D opening scenes. */
export async function renderOpening3DPreviewFrames(options: {
  readonly project: Project;
  readonly spec: Opening3DEngineSpec;
  readonly durationMs: number;
  readonly width: number;
  readonly height: number;
  readonly timesMs: readonly number[];
  readonly signal?: AbortSignal;
}): Promise<HTMLCanvasElement[]> {
  const { project, spec, durationMs, width, height, timesMs, signal } = options;
  const inst = await createOpening3DInstance({ spec, project, width, height, signal });
  try {
    const out: HTMLCanvasElement[] = [];
    const totalMs = Math.max(1000, durationMs || Math.round(inst.durationSec * 1000));
    for (const ms of timesMs) {
      signal?.throwIfAborted();
      const c = document.createElement("canvas");
      c.width = width;
      c.height = height;
      const ctx = c.getContext("2d")!;
      inst.render(ctx, (Math.max(0, Math.min(totalMs, ms)) / totalMs) * inst.durationSec);
      out.push(c);
    }
    return out;
  } finally {
    inst.dispose();
  }
}
