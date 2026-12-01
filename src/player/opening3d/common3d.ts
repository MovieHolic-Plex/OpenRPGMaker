import type * as THREE from "three";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import type { Project } from "@/project/types";

export interface Opening3DInstance {
  readonly durationSec: number;
  render(outCtx: CanvasRenderingContext2D, tSec: number): void;
  dispose(): void;
}

export function clamp01(x: number): number {
  return Math.max(0, Math.min(1, x));
}

export function smoothstep(a: number, b: number, x: number): number {
  const t = clamp01((x - a) / Math.max(1e-6, b - a));
  return t * t * (3 - 2 * t);
}

export function easeInOutSine(t: number): number {
  return 0.5 - 0.5 * Math.cos(clamp01(t) * Math.PI);
}

export function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}

/** Resolves a bundled public/assets relative path cleanly in both dev server and exported player builds. */
export function resolveBundledPublicUrl(relativePath: string): string {
  const clean = relativePath.replace(/^\/+/, "");
  try {
    const base = (import.meta as unknown as { env?: { BASE_URL?: string } }).env?.BASE_URL ?? "./";
    if (base.startsWith("http://") || base.startsWith("https://") || base.startsWith("/")) {
      return `${base.replace(/\/+$/, "")}/${clean}`;
    }
    return `./${clean}`;
  } catch {
    return `./${clean}`;
  }
}

/** Loads an HTMLImageElement cleanly with AbortSignal support and CORS-safe anonymous mode. */
export function loadOpeningImage(url: string, signal?: AbortSignal): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    if (signal?.aborted) {
      reject(signal.reason ?? new Error("aborted"));
      return;
    }
    const img = new Image();
    img.crossOrigin = "anonymous";
    const onAbort = () => {
      img.src = "";
      reject(signal?.reason ?? new Error("aborted"));
    };
    img.onload = () => {
      signal?.removeEventListener("abort", onAbort);
      resolve(img);
    };
    img.onerror = () => {
      signal?.removeEventListener("abort", onAbort);
      reject(new Error(`Failed to load opening image: ${url}`));
    };
    signal?.addEventListener("abort", onAbort, { once: true });
    img.src = url;
  });
}

/** Resolves either a project resourceId or a bundled public asset path into a URL. */
export function resolveOpeningAssetUrl(
  assetId: string,
  project: Project,
  bundledMap?: Readonly<Record<string, string>>,
): string | undefined {
  const projectUrl = resolveAssetResourceUrl(assetId, { project });
  if (projectUrl) return projectUrl;
  const bundled = bundledMap?.[assetId];
  if (bundled) return resolveBundledPublicUrl(bundled);
  if (assetId.startsWith("assets/") || assetId.startsWith("/assets/")) {
    return resolveBundledPublicUrl(assetId);
  }
  return undefined;
}

export function drawLetterbox(ctx: CanvasRenderingContext2D, W: number, H: number, ratio = 0.064): void {
  const barH = Math.round(H * ratio);
  ctx.fillStyle = "#06080d";
  ctx.fillRect(0, 0, W, barH);
  ctx.fillRect(0, H - barH, W, barH);
}

export function drawSubtitle(
  ctx: CanvasRenderingContext2D,
  W: number,
  H: number,
  text: string,
  alpha: number,
  style: "classic" | "psx" = "classic",
): void {
  if (!text || alpha <= 0.01) return;
  const scale = H / 720;
  ctx.save();
  ctx.globalAlpha = clamp01(alpha);
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  const y = H - Math.round(74 * scale);

  if (style === "psx") {
    ctx.font = `600 ${Math.round(19 * scale)}px 'JetBrains Mono', 'Noto Sans KR', monospace`;
    const m = ctx.measureText(text).width;
    const bw = Math.min(W - Math.round(48 * scale), m + Math.round(36 * scale));
    const bh = Math.round(34 * scale);
    ctx.fillStyle = "rgba(8, 13, 24, 0.84)";
    ctx.fillRect((W - bw) / 2, y - bh / 2, bw, bh);
    ctx.strokeStyle = "rgba(110, 232, 255, 0.65)";
    ctx.lineWidth = Math.max(1, 1.5 * scale);
    ctx.strokeRect((W - bw) / 2, y - bh / 2, bw, bh);
    ctx.fillStyle = "#e6faff";
    ctx.fillText(text, W / 2, y + 1);
  } else {
    ctx.font = `500 ${Math.round(22 * scale)}px 'Noto Sans KR', 'Pretendard', sans-serif`;
    ctx.shadowColor = "rgba(0,0,0,0.92)";
    ctx.shadowBlur = Math.round(14 * scale);
    ctx.shadowOffsetY = Math.round(2 * scale);
    ctx.fillStyle = "#f7f3e8";
    ctx.fillText(text, W / 2, y);
  }
  ctx.restore();
}

export function drawTitleCard(
  ctx: CanvasRenderingContext2D,
  W: number,
  H: number,
  opts: {
    readonly tag?: string;
    readonly main: string;
    readonly sub?: string;
    readonly alpha: number;
    readonly progress: number;
    readonly theme?: "gold" | "psx";
  },
): void {
  const { tag, main, sub, alpha, progress, theme = "gold" } = opts;
  if (!main || alpha <= 0.01) return;
  const scale = H / 720;
  ctx.save();
  ctx.globalAlpha = clamp01(alpha);
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  const cx = W / 2;
  const cy = H * 0.47;

  // Full-canvas soft radial backdrop (never clipped to an ugly rectangular box).
  const rad = Math.round(320 * scale);
  const g = ctx.createRadialGradient(cx, cy, Math.round(18 * scale), cx, cy, rad);
  g.addColorStop(0, "rgba(6, 10, 18, 0.56)");
  g.addColorStop(0.55, "rgba(6, 10, 18, 0.24)");
  g.addColorStop(1, "rgba(6, 10, 18, 0.0)");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);

  if (tag) {
    ctx.font = `600 ${Math.round(13 * scale)}px 'JetBrains Mono', monospace`;
    ctx.fillStyle = theme === "psx" ? "#7befff" : "#f0cb7e";
    ctx.shadowColor = "rgba(0,0,0,0.85)";
    ctx.shadowBlur = Math.round(8 * scale);
    ctx.fillText(tag, cx, cy - Math.round(52 * scale));
  }

  const lineW = Math.round(280 * scale * easeInOutSine(progress));
  ctx.strokeStyle = theme === "psx" ? "rgba(123, 239, 255, 0.85)" : "rgba(240, 203, 126, 0.85)";
  ctx.lineWidth = Math.max(1, 1.5 * scale);
  ctx.beginPath();
  ctx.moveTo(cx - lineW / 2, cy - Math.round(33 * scale));
  ctx.lineTo(cx + lineW / 2, cy - Math.round(33 * scale));
  ctx.stroke();

  ctx.font = `800 ${Math.round(54 * scale)}px 'Noto Sans KR', 'Pretendard', sans-serif`;
  ctx.shadowColor = "rgba(0,0,0,0.92)";
  ctx.shadowBlur = Math.round(22 * scale);
  ctx.shadowOffsetY = Math.round(3 * scale);
  ctx.fillStyle = "#ffffff";
  ctx.fillText(main, cx, cy + Math.round(12 * scale));

  if (sub) {
    ctx.font = `500 ${Math.round(16 * scale)}px 'JetBrains Mono', sans-serif`;
    ctx.fillStyle = theme === "psx" ? "rgba(182, 240, 255, 0.90)" : "rgba(245, 224, 184, 0.90)";
    ctx.shadowBlur = Math.round(10 * scale);
    ctx.fillText(sub, cx, cy + Math.round(54 * scale));
  }
  ctx.restore();
}

export function drawFade(ctx: CanvasRenderingContext2D, W: number, H: number, alpha: number): void {
  if (alpha <= 0.005) return;
  ctx.save();
  ctx.fillStyle = `rgba(4, 6, 12, ${clamp01(alpha)})`;
  ctx.fillRect(0, 0, W, H);
  ctx.restore();
}

/** Disposes geometries, materials, textures, and the WebGLRenderer cleanly on scene exit. */
export function disposeThreeResources(
  renderer: THREE.WebGLRenderer,
  scenes: readonly THREE.Scene[],
  targets: readonly THREE.WebGLRenderTarget[] = [],
): void {
  const textures = new Set<THREE.Texture>();
  const geometries = new Set<THREE.BufferGeometry>();
  const materials = new Set<THREE.Material>();

  for (const scene of scenes) {
    scene.traverse((obj) => {
      const mesh = obj as { geometry?: THREE.BufferGeometry; material?: THREE.Material | THREE.Material[] };
      if (mesh.geometry) geometries.add(mesh.geometry);
      const mats = Array.isArray(mesh.material) ? mesh.material : mesh.material ? [mesh.material] : [];
      for (const m of mats) {
        materials.add(m);
        for (const val of Object.values(m as unknown as Record<string, unknown>)) {
          if (val && typeof val === "object" && "isTexture" in val) textures.add(val as THREE.Texture);
        }
        const uniforms = (m as { uniforms?: Record<string, { value: unknown }> }).uniforms;
        if (uniforms) {
          for (const u of Object.values(uniforms)) {
            if (u?.value && typeof u.value === "object" && "isTexture" in u.value) textures.add(u.value as THREE.Texture);
          }
        }
      }
    });
  }
  for (const g of geometries) g.dispose();
  for (const m of materials) m.dispose();
  for (const t of textures) t.dispose();
  for (const rt of targets) rt.dispose();
  renderer.dispose();
  try {
    renderer.forceContextLoss();
  } catch {
    // Some headless drivers disallow explicit forceContextLoss; safe to ignore.
  }
}
