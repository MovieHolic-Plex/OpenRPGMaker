// PRO Engine 2: 2D 60-Technique + Clean-Pixel CG + Depth-Displaced 3D Mesh Hybrid Engine
// Supports real Depth-Anything-V2 depth maps (`depthResourceId`) AND smooth automatic fallback depth synthesis!
import * as THREE from "three";
import type { DepthMesh25DSpec } from "@/project/openingEngineCatalog";
import type { Project } from "@/project/types";
import {
  clamp01,
  disposeThreeResources,
  drawFade,
  drawLetterbox,
  drawSubtitle,
  easeInOutSine,
  lerp,
  loadOpeningImage,
  resolveOpeningAssetUrl,
  smoothstep,
  type Opening3DInstance,
} from "./common3d";

function easeOutCubic(t: number): number {
  return 1 - (1 - clamp01(t)) ** 3;
}

function imageToColorTex(img: HTMLImageElement): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = img.naturalWidth || img.width || 480;
  c.height = img.naturalHeight || img.height || 270;
  const ctx = c.getContext("2d")!;
  ctx.drawImage(img, 0, 0, c.width, c.height);
  const tex = new THREE.CanvasTexture(c);
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.magFilter = c.width <= 640 ? THREE.NearestFilter : THREE.LinearFilter;
  tex.wrapS = THREE.ClampToEdgeWrapping;
  tex.wrapT = THREE.ClampToEdgeWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function imageToDepthTex(img: HTMLImageElement): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 144;
  const ctx = c.getContext("2d")!;
  ctx.drawImage(img, 0, 0, c.width, c.height);
  const tex = new THREE.CanvasTexture(c);
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.wrapS = THREE.ClampToEdgeWrapping;
  tex.wrapT = THREE.ClampToEdgeWrapping;
  return tex;
}

/** Synthesizes a smooth, jelly-free fallback depth map when a shot has only a CG image and no AI depth map. */
function synthesizeSmoothDepthTex(img: HTMLImageElement): THREE.CanvasTexture {
  const w = 160;
  const h = 90;
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const ctx = c.getContext("2d")!;
  ctx.drawImage(img, 0, 0, w, h);
  const data = ctx.getImageData(0, 0, w, h);
  const d = data.data;
  for (let y = 0; y < h; y++) {
    const yn = y / Math.max(1, h - 1);
    for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4;
      const lum = (d[i]! * 0.299 + d[i + 1]! * 0.587 + d[i + 2]! * 0.114) / 255;
      // Gentle perspective floor-to-sky depth gradient + subtle center foreground focus (never jittery!)
      const centerBoost = Math.exp(-(((x / w - 0.5) * 1.4) ** 2 + ((yn - 0.62) * 1.6) ** 2)) * 0.24;
      const val = Math.round(clamp01(0.18 + yn * 0.56 + centerBoost + (lum - 0.5) * 0.08) * 255);
      d[i] = val;
      d[i + 1] = val;
      d[i + 2] = val;
      d[i + 3] = 255;
    }
  }
  ctx.putImageData(data, 0, 0);
  // Extra canvas Gaussian blur pass so the displaced 3D mesh is silky smooth
  const smooth = document.createElement("canvas");
  smooth.width = w;
  smooth.height = h;
  const sctx = smooth.getContext("2d")!;
  sctx.filter = "blur(4px)";
  sctx.drawImage(c, 0, 0);
  const tex = new THREE.CanvasTexture(smooth);
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.wrapS = THREE.ClampToEdgeWrapping;
  tex.wrapT = THREE.ClampToEdgeWrapping;
  return tex;
}

function makeSoftMistTex(): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 128;
  c.height = 64;
  const ctx = c.getContext("2d")!;
  const g = ctx.createRadialGradient(64, 32, 4, 64, 32, 56);
  g.addColorStop(0, "rgba(195,220,245,0.22)");
  g.addColorStop(0.55, "rgba(145,180,215,0.08)");
  g.addColorStop(1, "rgba(110,150,190,0)");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 64);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function drawEmblem(ctx: CanvasRenderingContext2D, cx: number, cy: number, r: number, t: number, alpha: number): void {
  if (alpha <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = clamp01(alpha);
  ctx.translate(cx, cy);
  ctx.strokeStyle = "rgba(255, 224, 150, 0.72)";
  ctx.lineWidth = Math.max(1, r * 0.055);
  ctx.beginPath();
  ctx.arc(0, 0, r, 0, Math.PI * 2);
  ctx.stroke();
  ctx.strokeStyle = "rgba(255, 224, 150, 0.35)";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.arc(0, 0, r * 0.78, 0, Math.PI * 2);
  ctx.stroke();
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2;
    const len = i % 4 === 0 ? r * 0.22 : r * 0.1;
    ctx.beginPath();
    ctx.moveTo(Math.cos(a) * (r - len), Math.sin(a) * (r - len));
    ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r);
    ctx.stroke();
  }
  ctx.rotate(Math.sin(t * 1.1) * 0.22 + 0.15);
  ctx.fillStyle = "#ffe296";
  ctx.beginPath();
  ctx.moveTo(0, -r * 0.88);
  ctx.lineTo(r * 0.16, 0);
  ctx.lineTo(0, r * 0.88);
  ctx.lineTo(-r * 0.16, 0);
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}

export async function createDepthMesh25DEngine(
  spec: DepthMesh25DSpec,
  project: Project,
  W: number,
  H: number,
  signal?: AbortSignal,
): Promise<Opening3DInstance> {
  // Load and validate all shot images BEFORE allocating a WebGL context/textures so failed loads never leak GPU resources.
  const rawShots = await Promise.all(
    spec.shots.map(async (sh) => {
      const colorUrl = resolveOpeningAssetUrl(sh.resourceId, project);
      if (!colorUrl) throw new Error(`Missing CG resource for depth-mesh-25d: ${sh.resourceId}`);
      const colorImg = await loadOpeningImage(colorUrl, signal);
      let depthImg: HTMLImageElement | undefined;
      if (sh.depthResourceId) {
        const depthUrl = resolveOpeningAssetUrl(sh.depthResourceId, project);
        if (depthUrl) {
          try {
            depthImg = await loadOpeningImage(depthUrl, signal);
          } catch (err) {
            if (signal?.aborted || (err instanceof Error && err.name === "AbortError")) throw err;
            // Optional depth map failed to fetch/decode: gracefully fall back to smooth synthetic depth.
            depthImg = undefined;
          }
        }
      }
      return { sh, colorImg, depthImg };
    }),
  );

  signal?.throwIfAborted();

  const glCanvas = document.createElement("canvas");
  glCanvas.width = W;
  glCanvas.height = H;
  const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: true, preserveDrawingBuffer: true });
  const scene = new THREE.Scene();
  const createdTextures: THREE.Texture[] = [];

  try {
    renderer.setSize(W, H, false);
    renderer.setPixelRatio(1);

    const loadedShots = rawShots.map(({ sh, colorImg, depthImg }) => {
      const color = imageToColorTex(colorImg);
      const depth = depthImg ? imageToDepthTex(depthImg) : synthesizeSmoothDepthTex(colorImg);
      createdTextures.push(color, depth);
      return { ...sh, color, depth };
    });

    scene.background = new THREE.Color(0x080e1a);
    const camera = new THREE.PerspectiveCamera(36, W / H, 0.5, 60);

    const baseDepthScale = Math.max(0.5, Math.min(3.0, Number(spec.displacementScale) || 1.85));
    const meshMat = new THREE.ShaderMaterial({
      uniforms: {
        uColor: { value: loadedShots[0]!.color },
        uDepth: { value: loadedShots[0]!.depth },
        uDepthScale: { value: baseDepthScale },
        uTime: { value: 0 },
      },
      vertexShader: `
      uniform sampler2D uDepth; uniform float uDepthScale;
      varying vec2 vUv;
      void main() {
        vUv = uv;
        float d = texture2D(uDepth, uv).r;
        vec3 pos = position;
        float pin = smoothstep(0.0, 0.04, uv.x) * smoothstep(1.0, 0.96, uv.x) * smoothstep(0.0, 0.04, uv.y) * smoothstep(1.0, 0.96, uv.y);
        pos.z += (d - 0.35) * uDepthScale * mix(0.35, 1.0, pin);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
      }
    `,
      fragmentShader: `
      uniform sampler2D uColor; uniform float uTime;
      varying vec2 vUv;
      void main() {
        vec3 col = texture2D(uColor, vUv).rgb;
        float vig = 1.0 - smoothstep(0.52, 1.14, length((vUv - 0.5) * vec2(1.20, 1.0)));
        col *= mix(0.80, 1.04, vig);
        gl_FragColor = vec4(col, 1.0);
        #include <colorspace_fragment>
      }
    `,
    });
  const aspect = W / Math.max(1, H);
  const planeH = 9;
  const planeW = planeH * aspect;
  scene.add(new THREE.Mesh(new THREE.PlaneGeometry(planeW, planeH, 200, 112), meshMat));

  const mistTex = makeSoftMistTex();
  const mists: { mesh: THREE.Mesh; x0: number; y0: number; z0: number; spd: number }[] = [];
  for (let i = 0; i < 8; i++) {
    const m = new THREE.Mesh(
      new THREE.PlaneGeometry(5.5 + (i % 3) * 1.5, 2.5),
      new THREE.MeshBasicMaterial({ map: mistTex, transparent: true, opacity: 0.36, depthWrite: false }),
    );
    scene.add(m);
    mists.push({ mesh: m, x0: ((i * 3.1) % 14) - 7, y0: -2.4 + (i % 4) * 1.3, z0: 0.35 + (i % 3) * 0.55, spd: 0.28 + (i % 4) * 0.08 });
  }

  let acc = 0;
  const timeline = loadedShots.map((s, idx) => {
    const dur = Math.max(1.5, Number(s.duration) || 5.2);
    const defaultFrom: [number, number, number] = idx % 2 === 0 ? [-0.55, 0.16, 12.1] : [0.52, -0.18, 11.9];
    const defaultTo: [number, number, number] = idx % 2 === 0 ? [0.5, -0.1, 11.0] : [-0.45, 0.2, 10.9];
    const o = { ...s, idx, t0: acc, t1: acc + dur, dur, defaultFrom, defaultTo };
    acc += dur;
    return o;
  });
  const totalDuration = acc || 15.0;

  return {
    durationSec: totalDuration,
    render(outCtx, t) {
      const shot = timeline.find((s) => t < s.t1) ?? timeline[timeline.length - 1]!;
      const lt = t - shot.t0;
      const p = easeInOutSine(lt / shot.dur);
      const cf = shot.camera?.from ?? shot.defaultFrom;
      const ct = shot.camera?.to ?? shot.defaultTo;
      const lf = shot.camera?.lookFrom ?? [0, 0, 0.4];
      const ltVec = shot.camera?.lookTo ?? lf;
      camera.position.set(lerp(cf[0], ct[0], p), lerp(cf[1], ct[1], p), lerp(cf[2], ct[2], p));
      camera.lookAt(lerp(lf[0], ltVec[0], p), lerp(lf[1], ltVec[1], p), lerp(lf[2], ltVec[2], p));

      for (const m of mists) {
        m.mesh.position.set(((m.x0 + t * m.spd + 9) % 18) - 9, m.y0 + Math.sin(t * 0.5 + m.z0) * 0.15, m.z0);
      }
      meshMat.uniforms.uColor!.value = shot.color;
      meshMat.uniforms.uDepth!.value = shot.depth;
      meshMat.uniforms.uTime!.value = t;
      renderer.render(scene, camera);

      outCtx.imageSmoothingEnabled = false;
      outCtx.drawImage(glCanvas, 0, 0, W, H);

      const scale = H / 720;
      if (shot.rain) {
        outCtx.save();
        outCtx.strokeStyle = "rgba(180, 215, 245, 0.22)";
        outCtx.lineWidth = Math.max(1, 1.5 * scale);
        for (let i = 0; i < 44; i++) {
          const rx = (((i * 89 + t * -120) % (W + 120)) + W + 120) % (W + 120) - 60;
          const ry = (i * 53 + t * 480) % H;
          outCtx.beginPath();
          outCtx.moveTo(rx, ry);
          outCtx.lineTo(rx - 6 * scale, ry + 22 * scale);
          outCtx.stroke();
        }
        outCtx.restore();
      }

      if (shot.chapter || shot.chapterTitle) {
        const ea = smoothstep(0.5, 1.1, lt) * (1 - smoothstep(shot.dur - 0.8, shot.dur - 0.2, lt));
        if (ea > 0.01) {
          outCtx.save();
          outCtx.globalAlpha = ea * 0.88;
          outCtx.fillStyle = "#ffe099";
          outCtx.fillRect(Math.round(46 * scale), Math.round(84 * scale), Math.max(1, Math.round(2 * scale)), Math.round(74 * scale));
          outCtx.textAlign = "left";
          outCtx.font = `600 ${Math.round(12 * scale)}px 'JetBrains Mono', monospace`;
          if (shot.chapter) outCtx.fillText(shot.chapter, Math.round(58 * scale), Math.round(100 * scale));
          outCtx.font = `700 ${Math.round(17 * scale)}px 'Noto Serif KR', serif`;
          outCtx.fillStyle = "#fff4dc";
          if (shot.chapterTitle) outCtx.fillText(shot.chapterTitle, Math.round(58 * scale), Math.round(126 * scale));
          outCtx.font = `500 ${Math.round(11 * scale)}px 'JetBrains Mono', monospace`;
          outCtx.fillStyle = "rgba(255,224,156,0.78)";
          if (shot.chapterCoords) outCtx.fillText(shot.chapterCoords, Math.round(58 * scale), Math.round(148 * scale));
          outCtx.restore();
        }
      }

      const titleProg = shot.showTitle ? clamp01((lt - 0.45) / 1.4) : 0;
      const titleAlpha = shot.showTitle ? smoothstep(0.4, 1.25, lt) * (1 - smoothstep(shot.dur - 0.7, shot.dur, lt)) : 0;
      if (titleAlpha > 0.01) {
        outCtx.save();
        outCtx.globalAlpha = clamp01(titleAlpha);
        const cx = W / 2;
        const cy = H * 0.48 - (1 - easeOutCubic(titleProg)) * 12 * scale;
        const grad = outCtx.createRadialGradient(cx, cy, 20 * scale, cx, cy, 320 * scale);
        grad.addColorStop(0, "rgba(6,10,18,0.62)");
        grad.addColorStop(0.55, "rgba(6,10,18,0.24)");
        grad.addColorStop(1, "rgba(6,10,18,0)");
        outCtx.fillStyle = grad;
        outCtx.fillRect(0, 0, W, H);

        drawEmblem(outCtx, cx, cy - 84 * scale, 28 * scale, t, titleAlpha);
        const lw = 175 * scale * easeOutCubic(titleProg);
        outCtx.fillStyle = "#ffdc8a";
        outCtx.fillRect(cx - lw, cy - 40 * scale, lw * 2, Math.max(1, 1.5 * scale));
        outCtx.textAlign = "center";
        outCtx.textBaseline = "middle";
        outCtx.shadowColor = "rgba(0,0,0,0.92)";
        outCtx.shadowBlur = 18 * scale;
        outCtx.shadowOffsetY = 3 * scale;
        outCtx.font = `800 ${Math.round(52 * scale)}px 'Noto Serif KR', 'Noto Sans KR', serif`;
        const sheenX = cx - 260 * scale + ((t * 140 * scale) % (520 * scale));
        const tg = outCtx.createLinearGradient(sheenX - 80 * scale, cy - 20 * scale, sheenX + 80 * scale, cy + 20 * scale);
        tg.addColorStop(0, "#fff2d4");
        tg.addColorStop(0.5, "#ffffff");
        tg.addColorStop(1, "#f7ca74");
        outCtx.fillStyle = tg;
        outCtx.fillText(spec.title, cx, cy);
        if (spec.subtitle) {
          outCtx.shadowBlur = 8 * scale;
          outCtx.font = `600 ${Math.round(16 * scale)}px 'JetBrains Mono', sans-serif`;
          outCtx.fillStyle = "rgba(255,228,176,0.92)";
          outCtx.fillText(spec.subtitle, cx, cy + 44 * scale);
        }
        outCtx.restore();
      }

      // Diagonal cinema shutter wipe on opening shot
      if (shot.idx === 0 && lt < 0.85) {
        const wipeProg = easeOutCubic(clamp01(lt / 0.85));
        const slit = (1 - wipeProg) * (H * 0.56);
        outCtx.save();
        outCtx.fillStyle = "#06080d";
        outCtx.beginPath();
        outCtx.moveTo(0, 0);
        outCtx.lineTo(W, 0);
        outCtx.lineTo(W, slit * 1.15);
        outCtx.lineTo(0, slit * 0.85);
        outCtx.closePath();
        outCtx.fill();
        outCtx.beginPath();
        outCtx.moveTo(0, H);
        outCtx.lineTo(W, H);
        outCtx.lineTo(W, H - slit * 0.85);
        outCtx.lineTo(0, H - slit * 1.15);
        outCtx.closePath();
        outCtx.fill();
        outCtx.restore();
      }

      const fade = Math.max(
        shot.idx === 0 ? 0 : (1 - smoothstep(0, 0.35, lt)) * 0.65,
        shot.idx === timeline.length - 1 ? smoothstep(shot.dur - 0.7, shot.dur, lt) : smoothstep(shot.dur - 0.32, shot.dur, lt) * 0.65,
      );
      const subAlpha = shot.subtitle ? smoothstep(0.55, 1.15, lt) * (1 - smoothstep(shot.dur - 0.7, shot.dur - 0.2, lt)) : 0;

      drawLetterbox(outCtx, W, H);
      drawSubtitle(outCtx, W, H, shot.subtitle || "", subAlpha, "classic");
      drawFade(outCtx, W, H, fade);
    },
    dispose() {
      for (const tex of createdTextures) tex.dispose();
      disposeThreeResources(renderer, [scene]);
    },
  };
  } catch (err) {
    for (const tex of createdTextures) tex.dispose();
    disposeThreeResources(renderer, [scene]);
    throw err;
  }
}
