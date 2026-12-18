import type { AnimaticLayer, OpeningAnimatic } from "@/project/openingAnimatic";
import { ANIMATIC_LIMITS } from "@/project/openingAnimatic";
import { HIGH_RES_CINEMATIC_BUST_PLAY_RESOLUTION, HIGH_RES_FULLBODY_PLAY_RESOLUTION, normalizePlayResolution } from "@/project/playResolution";
import type { Project } from "@/project/types";

export const DEFAULT_DIRECTOR_STAGE_W = 480;
export const DEFAULT_DIRECTOR_STAGE_H = 270;

function clampDim(value: unknown, fallback: number): number {
  if (typeof value !== "number" || !Number.isFinite(value)) return fallback;
  return Math.max(64, Math.min(ANIMATIC_LIMITS.dimension, Math.round(value)));
}

/**
 * Resolves the opening stage dimensions for compose_opening:
 * 1) Explicit width/height passed by the caller (any 64..1920 — 4:3, 16:9, portrait, square, HD, retro).
 * 2) Project's explicit playResolution (e.g. 320×240, 640×480, 1024×768, 1280×720, 1920×1080) or dual-fullbody-veil 1024×768.
 * 3) Fallback 480×270 when the project has no explicit playResolution set.
 */
export function resolveOpeningStageSize(
  project: Project,
  args?: { readonly width?: unknown; readonly height?: unknown },
): { readonly width: number; readonly height: number } {
  const explicitW = typeof args?.width === "number" && Number.isFinite(args.width);
  const explicitH = typeof args?.height === "number" && Number.isFinite(args.height);
  if (explicitW || explicitH) {
    const base = resolveProjectBaseStage(project);
    return {
      width: clampDim(args?.width, base.width),
      height: clampDim(args?.height, base.height),
    };
  }
  return resolveProjectBaseStage(project);
}

function resolveProjectBaseStage(project: Project): { readonly width: number; readonly height: number } {
  if (project.system?.playResolution) {
    const norm = normalizePlayResolution(project.system.playResolution, { keepDefault: true });
    if (norm) return { width: clampDim(norm.width, DEFAULT_DIRECTOR_STAGE_W), height: clampDim(norm.height, DEFAULT_DIRECTOR_STAGE_H) };
  }
  if (project.system?.dialogueStyle === "dual-fullbody-veil") {
    return { width: HIGH_RES_FULLBODY_PLAY_RESOLUTION.width, height: HIGH_RES_FULLBODY_PLAY_RESOLUTION.height };
  }
  if (project.system?.dialogueStyle === "cinematic-bust-veil") {
    return { width: HIGH_RES_CINEMATIC_BUST_PLAY_RESOLUTION.width, height: HIGH_RES_CINEMATIC_BUST_PLAY_RESOLUTION.height };
  }
  return { width: DEFAULT_DIRECTOR_STAGE_W, height: DEFAULT_DIRECTOR_STAGE_H };
}

function r(v: number): number {
  return Math.round(v * 100) / 100;
}

function scaleKeys(keys: AnimaticLayer["keys"], sx: number, sy: number): AnimaticLayer["keys"] {
  if (!keys) return undefined;
  return {
    ...keys,
    ...(keys.x ? { x: keys.x.map((k) => ({ ...k, value: r(k.value * sx) })) } : {}),
    ...(keys.y ? { y: keys.y.map((k) => ({ ...k, value: r(k.value * sy) })) } : {}),
  };
}

/**
 * Adapts a composition authored in baseW×baseH (480×270 for catalog templates) cleanly into ANY targetW×targetH
 * (4:3, 16:9 HD, portrait, square, retro 320×240) without squashing circles, rings, strokes, or typography.
 */
export function adaptAnimaticStage(animatic: OpeningAnimatic, targetW: number, targetH: number): OpeningAnimatic {
  const baseW = animatic.width;
  const baseH = animatic.height;
  if (baseW === targetW && baseH === targetH) return animatic;
  const sx = targetW / baseW;
  const sy = targetH / baseH;
  const sMin = Math.min(sx, sy);

  const layers: AnimaticLayer[] = animatic.layers.map((layer) => {
    const isIsotropicShape =
      layer.kind === "shape"
      && (layer.shape === "ellipse" || layer.shape === "ring" || layer.shape === "diamond")
      && Math.abs(layer.width - layer.height) <= 1.5;

    const nextW = isIsotropicShape ? r(layer.width * sMin) : r(layer.width * sx);
    const nextH = isIsotropicShape ? r(layer.height * sMin) : r(layer.height * sy);

    const next: AnimaticLayer = {
      ...layer,
      x: r(layer.x * sx),
      y: r(layer.y * sy),
      width: Math.max(1, nextW),
      height: Math.max(1, nextH),
      ...(layer.keys ? { keys: scaleKeys(layer.keys, sx, sy) } : {}),
    };

    if (layer.typography) {
      next.typography = {
        ...layer.typography,
        ...(layer.typography.fontSize !== undefined ? { fontSize: Math.max(8, Math.min(300, r(layer.typography.fontSize * sMin))) } : {}),
        ...(layer.typography.letterSpacing !== undefined ? { letterSpacing: Math.max(-4, Math.min(48, r(layer.typography.letterSpacing * sMin))) } : {}),
        ...(layer.typography.columnGap !== undefined ? { columnGap: Math.max(8, Math.min(240, r(layer.typography.columnGap * sMin))) } : {}),
        ...(layer.typography.glyphDriftPx !== undefined ? { glyphDriftPx: Math.max(0, Math.min(40, r(layer.typography.glyphDriftPx * sMin))) } : {}),
      };
    }
    if (layer.clip) {
      if (layer.clip.kind === "rect") {
        next.clip = {
          ...layer.clip,
          ...(layer.clip.x !== undefined ? { x: r(layer.clip.x * sx) } : {}),
          ...(layer.clip.y !== undefined ? { y: r(layer.clip.y * sy) } : {}),
          ...(layer.clip.width !== undefined ? { width: Math.max(1, r(layer.clip.width * sx)) } : {}),
          ...(layer.clip.height !== undefined ? { height: Math.max(1, r(layer.clip.height * sy)) } : {}),
          ...(layer.clip.borderWidth !== undefined ? { borderWidth: Math.max(0.5, Math.min(20, r(layer.clip.borderWidth * sMin))) } : {}),
        };
      } else {
        next.clip = {
          ...layer.clip,
          ...(layer.clip.points ? { points: layer.clip.points.map(([px, py]): [number, number] => [r(px * sx), r(py * sy)]) } : {}),
          ...(layer.clip.borderWidth !== undefined ? { borderWidth: Math.max(0.5, Math.min(20, r(layer.clip.borderWidth * sMin))) } : {}),
        };
      }
    }
    if (layer.path) {
      next.path = {
        ...layer.path,
        points: layer.path.points.map(([px, py]): [number, number] => [r(px * sx), r(py * sy)]),
        ...(layer.path.lineWidth !== undefined ? { lineWidth: Math.max(0.5, Math.min(48, r(layer.path.lineWidth * sMin))) } : {}),
        ...(layer.path.dash ? { dash: layer.path.dash.map((d) => Math.max(0.5, r(d * sMin))) } : {}),
      };
    }
    if (layer.outline?.width !== undefined) {
      next.outline = { ...layer.outline, width: Math.max(0.5, Math.min(16, r(layer.outline.width * sMin))) };
    }
    if (layer.boil?.px !== undefined) {
      next.boil = { ...layer.boil, px: Math.max(0.2, Math.min(8, r(layer.boil.px * sMin))) };
    }
    if (layer.particles?.size !== undefined) {
      next.particles = { ...layer.particles, size: Math.max(0.5, Math.min(8, r(layer.particles.size * sMin))) };
    }
    return next;
  });

  const camera = animatic.camera
    ? {
      ...animatic.camera,
      ...(animatic.camera.x !== undefined ? { x: r(animatic.camera.x * sx) } : {}),
      ...(animatic.camera.y !== undefined ? { y: r(animatic.camera.y * sy) } : {}),
      ...(animatic.camera.keys
        ? {
          keys: {
            ...animatic.camera.keys,
            ...(animatic.camera.keys.x ? { x: animatic.camera.keys.x.map((k) => ({ ...k, value: r(k.value * sx) })) } : {}),
            ...(animatic.camera.keys.y ? { y: animatic.camera.keys.y.map((k) => ({ ...k, value: r(k.value * sy) })) } : {}),
          },
        }
        : {}),
      ...(animatic.camera.shake
        ? { shake: { ...animatic.camera.shake, amplitude: Math.max(0.5, Math.min(64, r(animatic.camera.shake.amplitude * sMin))) } }
        : {}),
    }
    : undefined;

  const ground = animatic.ground
    ? { ...animatic.ground, horizonY: Math.max(1, Math.min(targetH - 1, Math.round(animatic.ground.horizonY * sy))) }
    : undefined;

  return {
    ...animatic,
    width: targetW,
    height: targetH,
    layers,
    ...(camera ? { camera } : {}),
    ...(ground ? { ground } : {}),
  };
}

/**
 * Normalizes AI-authored custom or extra layers in native stageW×stageH coordinates,
 * filling sensible defaults for omitted id/anchor/dimensions so the model can focus on creative direction.
 */
export function normalizeCustomLayer(
  raw: Partial<AnimaticLayer>,
  index: number,
  stageW: number,
  stageH: number,
  prefix = "custom",
): AnimaticLayer {
  const kind = (raw.kind ?? "shape") as AnimaticLayer["kind"];
  const fullStage = kind === "particles" || kind === "path" || (kind === "image" && raw.role === "background");
  // When AI explicitly gives center coordinates (e.g. x:640, y:360 on 1280×720) without anchorX/Y,
  // respect the engine default anchor 0.5 instead of shifting the layer to the bottom-right quadrant.
  const explicitNonZeroPos = (typeof raw.x === "number" && raw.x !== 0) || (typeof raw.y === "number" && raw.y !== 0);
  const defaultAnchor = fullStage && !explicitNonZeroPos ? 0 : 0.5;
  const anchorX = raw.anchorX ?? defaultAnchor;
  const anchorY = raw.anchorY ?? defaultAnchor;
  const width = raw.width ?? (fullStage ? stageW : kind === "text" ? Math.round(stageW * 0.78) : Math.round(stageW * 0.35));
  const height = raw.height ?? (fullStage ? stageH : kind === "text" ? Math.round(stageH * 0.18) : Math.round(stageH * 0.35));
  const x = raw.x ?? (anchorX === 0 ? 0 : Math.round(stageW / 2));
  const y = raw.y ?? (anchorY === 0 ? 0 : Math.round(stageH / 2));
  const rawId = typeof raw.id === "string" && raw.id.trim() ? raw.id.trim().replace(/[^a-zA-Z0-9_-]/g, "_") : `${prefix}_${index + 1}`;
  const layer: AnimaticLayer = {
    ...(raw as AnimaticLayer),
    id: rawId,
    kind,
    x,
    y,
    width,
    height,
    anchorX,
    anchorY,
  };
  if (kind === "image" && !layer.sampling) layer.sampling = "linear";
  if (kind === "glow" && !layer.glow) layer.glow = { inner: 0.22 };
  return layer;
}
