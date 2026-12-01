// PRO Engine 1: Flagship HD-2D Diorama (Real OPRN Assets + Live Sunrise + Fresnel Water Reflections + Pitched 3D Roofs + Bokeh DoF)
import * as THREE from "three";
import {
  HD2D_BUILDING_IDS,
  HD2D_BUNDLED_ASSET_MAP,
  HD2D_CHARACTER_PRESETS,
  HD2D_TREE_IDS,
  type Hd2dDioramaSpec,
} from "@/project/openingEngineCatalog";
import type { Project } from "@/project/types";
import {
  clamp01,
  disposeThreeResources,
  drawFade,
  drawLetterbox,
  drawSubtitle,
  drawTitleCard,
  easeInOutSine,
  lerp,
  loadOpeningImage,
  resolveBundledPublicUrl,
  resolveOpeningAssetUrl,
  smoothstep,
  type Opening3DInstance,
} from "./common3d";

const DIR_ROW: Record<string, number> = { up: 0, right: 1, down: 2, left: 3 };

const ASSET_ALIASES: Record<string, string> = {
  church: "church-native",
  "brick-house": "brick-native",
  "cream-house": "cream-native",
  "ochre-house": "ochre-native",
  cabin: "cabin-native",
};

function canonicalAssetId(id: string): string {
  return ASSET_ALIASES[id] ?? id;
}

function makeCanvasTex(
  w: number,
  h: number,
  fn: (ctx: CanvasRenderingContext2D, w: number, h: number) => void,
  opts: { nearest?: boolean; repeat?: [number, number] | null } = {},
): THREE.CanvasTexture {
  const { nearest = true, repeat = null } = opts;
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const ctx = c.getContext("2d")!;
  ctx.imageSmoothingEnabled = !nearest;
  fn(ctx, w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.minFilter = nearest ? THREE.NearestFilter : THREE.LinearFilter;
  tex.magFilter = nearest ? THREE.NearestFilter : THREE.LinearFilter;
  tex.generateMipmaps = false;
  tex.colorSpace = THREE.SRGBColorSpace;
  if (repeat) {
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(repeat[0], repeat[1]);
  }
  return tex;
}

function imageToPixelTex(img: HTMLImageElement, repeat?: [number, number]): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = img.naturalWidth || img.width || 16;
  c.height = img.naturalHeight || img.height || 16;
  const ctx = c.getContext("2d")!;
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(img, 0, 0);
  const tex = new THREE.CanvasTexture(c);
  tex.minFilter = THREE.NearestFilter;
  tex.magFilter = THREE.NearestFilter;
  tex.generateMipmaps = false;
  tex.colorSpace = THREE.SRGBColorSpace;
  if (repeat && (repeat[0] > 1 || repeat[1] > 1)) {
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(repeat[0], repeat[1]);
  }
  return tex;
}

function makeFeatheredRoadTex(rw: number, rd: number): THREE.CanvasTexture {
  const pw = Math.min(512, Math.max(64, Math.round(rw * 16)));
  const ph = Math.min(512, Math.max(64, Math.round(rd * 16)));
  return makeCanvasTex(pw, ph, (ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    const stones = ["#7d7770", "#8c857c", "#6f6a64", "#968e83", "#77716a"];
    const hi = ["#a8a196", "#9c958a", "#918a80"];
    const rowH = 8;
    const marginX = Math.min(10, Math.round(w * 0.08));
    const marginY = Math.min(10, Math.round(h * 0.14));
    for (let row = 0; row < Math.ceil(h / rowH); row++) {
      let x = row % 2 === 0 ? 0 : -5;
      const y = row * rowH;
      let idx = row * 11 + 3;
      while (x < w) {
        const sw = 9 + ((idx * 5) % 7);
        const cx = x + sw * 0.5;
        const cy = y + rowH * 0.5;
        const edgeX = Math.min(cx / Math.max(1, marginX), (w - cx) / Math.max(1, marginX));
        const edgeY = Math.min(cy / Math.max(1, marginY), (h - cy) / Math.max(1, marginY));
        const edge = Math.min(1, Math.min(edgeX, edgeY));
        const hash = ((idx * 2654435761) >>> 0) / 4294967295;
        if (edge > 0.35 + hash * 0.45) {
          ctx.fillStyle = "rgba(72, 66, 60, 0.85)";
          ctx.fillRect(x, y, sw, rowH);
          ctx.fillStyle = stones[idx % stones.length]!;
          ctx.fillRect(x + 1, y + 1, sw - 2, rowH - 2);
          ctx.fillStyle = hi[idx % hi.length]!;
          ctx.fillRect(x + 2, y + 1, sw - 4, 1);
          if (edge < 0.92 && hash > 0.45) {
            ctx.fillStyle = "#3f633d";
            ctx.fillRect(x, y, 2, 2);
            ctx.fillRect(x + sw - 2, y + rowH - 2, 2, 2);
          }
        }
        x += sw;
        idx++;
      }
    }
  });
}

function makeMasonryTex(repX: number, repY: number): THREE.CanvasTexture {
  return makeCanvasTex(48, 32, (ctx, w, h) => {
    ctx.fillStyle = "#3f3d42";
    ctx.fillRect(0, 0, w, h);
    const cols = ["#6a6870", "#77747d", "#5e5c64", "#827e87"];
    for (let row = 0; row < 4; row++) {
      const y = row * 8;
      const off = (row % 2) * 8;
      for (let x = -8; x < w; x += 16) {
        ctx.fillStyle = cols[(row * 3 + Math.abs(x)) % cols.length]!;
        ctx.fillRect(x + off + 1, y + 1, 14, 6);
        ctx.fillStyle = "#96929e";
        ctx.fillRect(x + off + 1, y + 1, 13, 1);
      }
    }
    ctx.fillStyle = "#3d613e";
    for (let x = 0; x < w; x += 5) ctx.fillRect(x, 0, 3, 2);
  }, { nearest: true, repeat: [repX, repY] });
}

function makePlankTex(repX: number, repY: number): THREE.CanvasTexture {
  return makeCanvasTex(32, 32, (ctx, w, h) => {
    ctx.fillStyle = "#452d1c";
    ctx.fillRect(0, 0, w, h);
    const tones = ["#6e4b30", "#7e5839", "#614129", "#755033"];
    for (let x = 0; x < w; x += 8) {
      ctx.fillStyle = tones[(x / 8) % tones.length]!;
      ctx.fillRect(x + 1, 0, 6, h);
      ctx.fillStyle = "#8f6847";
      ctx.fillRect(x + 1, 0, 2, h);
      ctx.fillStyle = "#2b1c12";
      ctx.fillRect(x + 3, 3, 2, 2);
      ctx.fillRect(x + 3, h - 5, 2, 2);
    }
  }, { nearest: true, repeat: [repX, repY] });
}

function makePanoramaSky(stops: readonly string[], ridges: readonly [string, string, string], sunPos: [number, number] = [0.3, 0.5]): THREE.CanvasTexture {
  return makeCanvasTex(512, 224, (ctx, W, H) => {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    stops.forEach((hex, i) => g.addColorStop(i / Math.max(1, stops.length - 1), hex));
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = "rgba(255, 232, 200, 0.28)";
    for (let i = 0; i < 16; i++) {
      const cx = (i * 41 + 12) % W;
      const cy = 18 + (i % 5) * 14;
      const cw = 26 + (i % 4) * 16;
      ctx.fillRect(cx, cy, cw, 4);
      ctx.fillRect(cx + 6, cy - 3, cw - 12, 3);
    }
    const sx = W * sunPos[0];
    const sy = H * sunPos[1];
    const sg = ctx.createRadialGradient(sx, sy, 4, sx, sy, 68);
    sg.addColorStop(0, "rgba(255, 248, 215, 0.96)");
    sg.addColorStop(0.25, "rgba(255, 206, 145, 0.48)");
    sg.addColorStop(1, "rgba(255, 185, 130, 0)");
    ctx.fillStyle = sg;
    ctx.fillRect(sx - 72, sy - 72, 144, 144);
    ctx.fillStyle = "#fff9e0";
    ctx.beginPath();
    ctx.arc(sx, sy, 10, 0, Math.PI * 2);
    ctx.fill();

    const drawRidge = (baseY: number, amp: number, freq: number, phase: number, color: string, treeLine: boolean) => {
      ctx.fillStyle = color;
      for (let x = 0; x < W; x += 2) {
        const nx = (x / W) * Math.PI * 2;
        const h = Math.sin(nx * freq + phase) * amp + Math.sin(nx * (freq * 2.2) + phase * 1.7) * (amp * 0.42) + Math.cos(nx * (freq * 5.0) + phase) * (amp * 0.14);
        let y = Math.round(baseY - Math.abs(h) * 0.55 - h * 0.45);
        if (treeLine) y -= (x * 13) % 5 === 0 ? 2 : 0;
        ctx.fillRect(x, y, 2, H - y);
      }
    };
    drawRidge(H * 0.68, 32, 2.0, 0.4, ridges[0], false);
    drawRidge(H * 0.76, 24, 3.0, 2.1, ridges[1], false);
    drawRidge(H * 0.84, 15, 4.5, 4.2, ridges[2], true);
  }, { nearest: false });
}

function makeSoftMistTex(): THREE.CanvasTexture {
  return makeCanvasTex(128, 64, (ctx, w, h) => {
    for (const [cx, cy, r, a] of [[64, 32, 32, 0.24], [42, 34, 26, 0.16], [88, 34, 24, 0.16]] as const) {
      const g = ctx.createRadialGradient(cx, cy, 2, cx, cy, r);
      g.addColorStop(0, `rgba(255,232,215,${a})`);
      g.addColorStop(0.55, `rgba(220,210,225,${a * 0.42})`);
      g.addColorStop(1, "rgba(200,200,220,0)");
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);
    }
  }, { nearest: false });
}

function makeGlowOrbTex(rgb: string): THREE.CanvasTexture {
  return makeCanvasTex(32, 32, (ctx, w, h) => {
    const g = ctx.createRadialGradient(16, 16, 1, 16, 16, 15);
    g.addColorStop(0, "rgba(255,255,245,0.95)");
    g.addColorStop(0.32, `rgba(${rgb},0.65)`);
    g.addColorStop(1, `rgba(${rgb},0)`);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
  }, { nearest: false });
}

function makeWindowEmissiveTex(img: HTMLImageElement, assetId: string): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = img.naturalWidth || img.width;
  c.height = img.naturalHeight || img.height;
  const ctx = c.getContext("2d")!;
  ctx.drawImage(img, 0, 0);
  const d = ctx.getImageData(0, 0, c.width, c.height).data;
  const out = ctx.createImageData(c.width, c.height);
  const od = out.data;
  for (let y = 0; y < c.height; y++) {
    const yn = y / c.height;
    for (let x = 0; x < c.width; x++) {
      const xn = x / c.width;
      const i = (y * c.width + x) * 4;
      if (d[i + 3]! < 128) continue;
      const r = d[i]!;
      const g = d[i + 1]!;
      const b = d[i + 2]!;
      const ok =
        assetId === "church-native"
          ? (xn < 0.24 && yn > 0.39 && yn < 0.96) || (yn > 0.72 && yn < 0.96)
          : assetId === "cabin-native"
            ? yn > 0.34 && yn < 0.92
            : yn > 0.48 && yn < 0.94;
      if (!ok) continue;
      const isGlass = r < 42 && g < 68 && b > r + 6 && b < 110;
      const isGlint = g > 105 && b > 135 && b > r + 35;
      if (isGlass || isGlint) {
        od[i] = 255;
        od[i + 1] = isGlint ? 236 : 196;
        od[i + 2] = isGlint ? 172 : 108;
        od[i + 3] = 255;
      }
    }
  }
  ctx.putImageData(out, 0, 0);
  const tex = new THREE.CanvasTexture(c);
  tex.minFilter = THREE.NearestFilter;
  tex.magFilter = THREE.NearestFilter;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makePitchedRoofGeo(width: number, height: number, depth: number, alongZ = false): THREE.ExtrudeGeometry {
  const shape = new THREE.Shape();
  if (alongZ) {
    shape.moveTo(-width / 2, 0);
    shape.lineTo(width / 2, 0);
    shape.lineTo(0, height);
    shape.closePath();
    const geo = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false });
    geo.translate(0, 0, -depth);
    return geo;
  }
  shape.moveTo(0, 0);
  shape.lineTo(-depth, 0);
  shape.lineTo(-depth * 0.45, height);
  shape.closePath();
  const geo = new THREE.ExtrudeGeometry(shape, { depth: width, bevelEnabled: false });
  geo.rotateY(Math.PI / 2);
  geo.translate(-width / 2, 0, 0);
  return geo;
}

const BSTYLE: Record<string, { depth: number; wallRatio: number; sideColor: number; roofColor: number; gableFront?: boolean }> = {
  "church-native": { depth: 4.8, wallRatio: 0.62, sideColor: 0x8e7c84, roofColor: 0x3b3c7d },
  "brick-native": { depth: 3.4, wallRatio: 0.5, sideColor: 0xc9b8a8, roofColor: 0x7a3428 },
  "cream-native": { depth: 3.2, wallRatio: 0.45, sideColor: 0xcabaa8, roofColor: 0x7d3729 },
  "ochre-native": { depth: 3.2, wallRatio: 0.44, sideColor: 0xcabaa8, roofColor: 0x7a3428 },
  "cabin-native": { depth: 3.6, wallRatio: 0.42, sideColor: 0x6e4729, roofColor: 0x613e22, gableFront: true },
};

function makeSideWallTex(baseHex: number, isStone: boolean): THREE.CanvasTexture {
  const base = new THREE.Color(baseHex);
  const dark = base.clone().multiplyScalar(0.62);
  const beam = new THREE.Color(0x4a3426);
  return makeCanvasTex(32, 32, (ctx, w, h) => {
    ctx.fillStyle = `#${base.getHexString()}`;
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = `#${dark.getHexString()}`;
    for (let y = 0; y < h; y += 8) ctx.fillRect(0, y, w, 1);
    if (isStone) {
      for (let y = 0; y < h; y += 8) for (let x = (y / 8) % 2 ? 4 : 0; x < w; x += 8) ctx.fillRect(x, y, 1, 8);
    } else {
      ctx.fillStyle = `#${beam.getHexString()}`;
      ctx.fillRect(0, 0, 2, h);
      ctx.fillRect(w - 2, 0, 2, h);
      ctx.fillRect(0, 0, w, 2);
      ctx.fillRect(0, 15, w, 2);
    }
  });
}

function makeRoofTileTex(baseHex: number): THREE.CanvasTexture {
  const base = new THREE.Color(baseHex);
  const dark = base.clone().multiplyScalar(0.65);
  const hi = base.clone().multiplyScalar(1.22);
  return makeCanvasTex(32, 32, (ctx, w, h) => {
    ctx.fillStyle = `#${base.getHexString()}`;
    ctx.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 6) {
      ctx.fillStyle = `#${dark.getHexString()}`;
      ctx.fillRect(0, y, w, 1);
      ctx.fillStyle = `#${hi.getHexString()}`;
      ctx.fillRect(0, y + 1, w, 1);
      for (let x = (y / 6) % 2 ? 3 : 0; x < w; x += 6) {
        ctx.fillStyle = `#${dark.getHexString()}`;
        ctx.fillRect(x, y, 1, 6);
      }
    }
  }, { nearest: true, repeat: [2, 2] });
}

function buildProBuilding3D(
  img: HTMLImageElement,
  tex: THREE.Texture,
  assetId: string,
  scale: number,
  pxUnit: number,
  windowMats: THREE.MeshStandardMaterial[],
): { group: THREE.Group; spill: THREE.PointLight } {
  const st = BSTYLE[assetId] ?? BSTYLE["brick-native"]!;
  const w = (img.naturalWidth || img.width) * pxUnit * scale;
  const h = (img.naturalHeight || img.height) * pxUnit * scale;
  const d = st.depth * scale;
  const wallH = h * st.wallRatio;
  const roofH = Math.max(0.8, h - wallH);
  const g = new THREE.Group();

  const emTex = makeWindowEmissiveTex(img, assetId);
  const frontMat = new THREE.MeshStandardMaterial({
    map: tex,
    alphaTest: 0.5,
    side: THREE.DoubleSide,
    roughness: 0.84,
    emissive: new THREE.Color(0xffb452),
    emissiveMap: emTex,
    emissiveIntensity: 1.5,
  });
  windowMats.push(frontMat);
  const front = new THREE.Mesh(new THREE.PlaneGeometry(w, h), frontMat);
  front.position.set(0, h / 2, 0.05);
  front.castShadow = true;
  front.receiveShadow = true;
  g.add(front);

  const sideMat = new THREE.MeshStandardMaterial({ map: makeSideWallTex(st.sideColor, assetId === "church-native"), roughness: 0.9 });
  const roofMat = new THREE.MeshStandardMaterial({ map: makeRoofTileTex(st.roofColor), roughness: 0.82 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(w * 0.94, wallH, d), sideMat);
  body.position.set(0, wallH / 2, -d / 2 - 0.04);
  body.castShadow = true;
  body.receiveShadow = true;
  g.add(body);

  const roofGeo = makePitchedRoofGeo(w * 0.97, roofH * 0.92, d * 1.02, Boolean(st.gableFront));
  const roof = new THREE.Mesh(roofGeo, roofMat);
  roof.position.set(0, wallH - 0.06, -0.08);
  roof.castShadow = true;
  roof.receiveShadow = true;
  g.add(roof);

  const spill = new THREE.PointLight(0xffb85c, 4.2, 8.0, 1.7);
  spill.position.set(0, Math.min(2.1, h * 0.35), 1.3);
  g.add(spill);
  return { group: g, spill };
}

function sliceCharacterFrames(sheetImg: HTMLImageElement, charIndex: number, dir: string): THREE.CanvasTexture[] {
  const bx = (charIndex % 4) * 72;
  const by = Math.floor(charIndex / 4) * 128;
  const row = DIR_ROW[dir] ?? 2;
  const order = [0, 1, 2, 1];
  return order.map((col) => {
    const c = document.createElement("canvas");
    c.width = 24;
    c.height = 32;
    const ctx = c.getContext("2d")!;
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(sheetImg, bx + col * 24, by + row * 32, 24, 32, 0, 0, 24, 32);
    const t = new THREE.CanvasTexture(c);
    t.minFilter = THREE.NearestFilter;
    t.magFilter = THREE.NearestFilter;
    t.generateMipmaps = false;
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  });
}

export async function createHd2dDioramaEngine(
  spec: Hd2dDioramaSpec,
  project: Project,
  W: number,
  H: number,
  signal?: AbortSignal,
): Promise<Opening3DInstance> {
  const glCanvas = document.createElement("canvas");
  glCanvas.width = W;
  glCanvas.height = H;
  const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: false, preserveDrawingBuffer: true });
  renderer.setSize(W, H, false);
  renderer.setPixelRatio(1);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;

  const depthTex = new THREE.DepthTexture(W, H);
  depthTex.type = THREE.UnsignedIntType;
  const rt = new THREE.WebGLRenderTarget(W, H, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthTexture: depthTex });

  const scene = new THREE.Scene();
  const dawnFogCol = new THREE.Color(0x524663);
  const goldenFogCol = new THREE.Color(0xb87e5e);
  scene.background = dawnFogCol.clone();
  scene.fog = new THREE.FogExp2(dawnFogCol.getHex(), 0.0155);
  const camera = new THREE.PerspectiveCamera(32, W / H, 0.5, 160);

  const skyDawn = makePanoramaSky(["#192045", "#3d335c", "#8f516c", "#e68e6b", "#ffd591"], ["#372f52", "#262340", "#191c30"], [0.3, 0.52]);
  const skyGold = makePanoramaSky(["#2d4a82", "#6b6e9c", "#d68d68", "#f7bd79", "#fff0ba"], ["#5c4966", "#403752", "#26283b"], [0.34, 0.44]);
  const skyUniforms = { tDawn: { value: skyDawn }, tGold: { value: skyGold }, uSunrise: { value: 0.0 } };
  const skyMat = new THREE.ShaderMaterial({
    uniforms: skyUniforms,
    side: THREE.BackSide,
    fog: false,
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `uniform sampler2D tDawn; uniform sampler2D tGold; uniform float uSunrise; varying vec2 vUv; void main(){ vec3 c = mix(texture2D(tDawn, vUv).rgb, texture2D(tGold, vUv).rgb, uSunrise); gl_FragColor = vec4(c, 1.0); }`,
  });
  const skyDome = new THREE.Mesh(new THREE.CylinderGeometry(86, 86, 56, 40, 1, true), skyMat);
  skyDome.position.set(0, 15, -10);
  scene.add(skyDome);

  const hemi = new THREE.HemisphereLight(0xaeb4e8, 0x3b3e4a, 0.85);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xffb57a, 1.85);
  sun.position.set(-22, 12, -20);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.left = -28;
  sun.shadow.camera.right = 28;
  sun.shadow.camera.top = 24;
  sun.shadow.camera.bottom = -24;
  sun.shadow.bias = -0.0005;
  scene.add(sun);

  const spriteCache = new Map<string, { img: HTMLImageElement; tex: THREE.CanvasTexture }>();
  const getSpriteAsset = async (rawId: string) => {
    const id = canonicalAssetId(rawId);
    if (spriteCache.has(id)) return spriteCache.get(id)!;
    const url = resolveOpeningAssetUrl(id, project, HD2D_BUNDLED_ASSET_MAP);
    if (!url) return null;
    try {
      const img = await loadOpeningImage(url, signal);
      const entry = { img, tex: imageToPixelTex(img) };
      spriteCache.set(id, entry);
      return entry;
    } catch {
      return null;
    }
  };

  // Ground meadow plane
  const world = spec.world ?? {};
  const meadowUrl = resolveOpeningAssetUrl(world.groundTile || "hamlet-meadow-0", project, HD2D_BUNDLED_ASSET_MAP);
  let groundTex: THREE.CanvasTexture;
  if (meadowUrl) {
    try {
      groundTex = imageToPixelTex(await loadOpeningImage(meadowUrl, signal), [36, 36]);
    } catch {
      groundTex = makeCanvasTex(32, 32, (ctx) => {
        ctx.fillStyle = "#3f6e3f";
        ctx.fillRect(0, 0, 32, 32);
      }, { repeat: [36, 36] });
    }
  } else {
    groundTex = makeCanvasTex(32, 32, (ctx) => {
      ctx.fillStyle = "#3f6e3f";
      ctx.fillRect(0, 0, 32, 32);
    }, { repeat: [36, 36] });
  }
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(110, 110), new THREE.MeshStandardMaterial({ map: groundTex, roughness: 0.94 }));
  ground.rotation.x = -Math.PI / 2;
  ground.receiveShadow = true;
  scene.add(ground);

  const terraces = Array.isArray(world.terraces) ? world.terraces : [];
  const stairZones: { xMin: number; xMax: number; zTop: number; zBot: number; h: number }[] = [];
  for (const tr of terraces) {
    const tx = tr.x ?? 0;
    const tz = tr.z ?? -14;
    const tw = tr.w ?? 20;
    const td = tr.d ?? 12;
    const th = tr.h ?? 2.0;
    const topMat = new THREE.MeshStandardMaterial({ map: groundTex.clone(), roughness: 0.92 });
    const wallMat = new THREE.MeshStandardMaterial({ map: makeMasonryTex(Math.max(2, Math.round(tw / 2)), Math.max(1, Math.round(th))), roughness: 0.9 });
    const box = new THREE.Mesh(new THREE.BoxGeometry(tw, th, td), [wallMat, wallMat, topMat, wallMat, wallMat, wallMat]);
    box.position.set(tx, th / 2, tz);
    box.castShadow = true;
    box.receiveShadow = true;
    scene.add(box);
    if (tr.stairs) {
      const sx = tr.stairs.x ?? tx;
      const sw = tr.stairs.w ?? 3.6;
      const steps = 6;
      const sd = 2.6;
      const stepMat = new THREE.MeshStandardMaterial({ color: 0xa29d99, roughness: 0.88 });
      const frontZ = tz + td / 2;
      for (let i = 0; i < steps; i++) {
        const sh = ((i + 1) / steps) * th;
        const st = new THREE.Mesh(new THREE.BoxGeometry(sw, sh, sd / steps + 0.04), stepMat);
        st.position.set(sx, sh / 2, frontZ + sd - ((i + 0.5) * sd) / steps);
        st.castShadow = true;
        st.receiveShadow = true;
        scene.add(st);
      }
      stairZones.push({ xMin: sx - sw / 2 - 0.5, xMax: sx + sw / 2 + 0.5, zTop: frontZ, zBot: frontZ + sd + 0.4, h: th });
    }
  }

  const waterUniformsList: { uTime: { value: number }; uSize: { value: THREE.Vector2 }; uSunrise: { value: number } }[] = [];
  const bridgeZones: { xMin: number; xMax: number; zMin: number; zMax: number }[] = [];
  const plankMat = new THREE.MeshStandardMaterial({ map: makePlankTex(4, 2), roughness: 0.84 });
  const bridgePostMat = new THREE.MeshStandardMaterial({ color: 0x4a2f1c, roughness: 0.85 });
  for (const wt of Array.isArray(world.water) ? world.water : []) {
    const wx = wt.x ?? 10;
    const wz = wt.z ?? 0;
    const ww = Math.max(2.5, Number(wt.w) || 5);
    const wd = Math.max(6, Number(wt.d) || 40);
    const wUnif = { uTime: { value: 0 }, uSize: { value: new THREE.Vector2(ww, wd) }, uSunrise: { value: 0 } };
    waterUniformsList.push(wUnif);
    const wMat = new THREE.ShaderMaterial({
      uniforms: wUnif,
      vertexShader: `varying vec2 vUv; varying vec3 vWorldPos; void main(){ vUv = uv; vec4 wp = modelMatrix * vec4(position, 1.0); vWorldPos = wp.xyz; gl_Position = projectionMatrix * viewMatrix * wp; }`,
      fragmentShader: `
        uniform float uTime; uniform vec2 uSize; uniform float uSunrise;
        varying vec2 vUv; varying vec3 vWorldPos;
        void main() {
          vec2 p = floor(vUv * uSize * 9.5);
          float w1 = sin(p.y * 0.26 + uTime * 2.0 + sin(p.x * 0.34) * 1.4);
          float w2 = cos(p.y * 0.44 - uTime * 1.4 + p.x * 0.24);
          float ripple = smoothstep(0.35, 0.88, (w1 + w2) * 0.5);
          vec3 deepCol = mix(vec3(0.11, 0.21, 0.35), vec3(0.14, 0.32, 0.48), uSunrise);
          vec3 skyRefl = mix(vec3(0.56, 0.44, 0.54), vec3(0.86, 0.71, 0.55), uSunrise);
          float fresnel = smoothstep(0.05, 0.85, 1.0 - vUv.y);
          vec3 col = mix(deepCol, skyRefl, fresnel * 0.48 + ripple * 0.22);
          float lanternTrail = exp(-pow(vWorldPos.z - 1.4, 2.0) * 0.08) * (0.45 + 0.55 * sin(p.y * 0.7 - uTime * 3.2));
          col += vec3(0.55, 0.36, 0.14) * lanternTrail * (1.0 - uSunrise * 0.35) * 0.52;
          float spark = step(0.87, sin(p.y * 0.9 + uTime * 2.8) * cos(p.x * 0.7 - uTime * 1.3));
          col = mix(col, vec3(1.0, 0.88, 0.66), spark * 0.62);
          float edge = min(vUv.x, 1.0 - vUv.x) * uSize.x;
          float foam = step(edge, 0.26 + 0.08 * sin(p.y * 0.5 + uTime * 2.4));
          col = mix(col, vec3(0.85, 0.90, 0.96), foam * 0.45);
          gl_FragColor = vec4(col, 1.0);
        }
      `,
    });
    const wm = new THREE.Mesh(new THREE.PlaneGeometry(ww, wd), wMat);
    wm.rotation.x = -Math.PI / 2;
    wm.position.set(wx, 0.025, wz);
    scene.add(wm);
    const quayMat = new THREE.MeshStandardMaterial({ map: makeMasonryTex(Math.max(4, Math.round(wd / 2)), 1), roughness: 0.9 });
    for (const side of [-1, 1] as const) {
      const q = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.38, wd), quayMat);
      q.position.set(wx + side * (ww / 2 + 0.18), 0.17, wz);
      q.castShadow = true;
      q.receiveShadow = true;
      scene.add(q);
    }
    if (typeof wt.bridgeAtZ === "number") {
      const bz = wt.bridgeAtZ;
      const bw = ww + 1.6;
      const segs = 7;
      for (let i = 0; i < segs; i++) {
        const u = (i + 0.5) / segs;
        const bx = wx - bw / 2 + u * bw;
        const arch = Math.sin(u * Math.PI) * 0.42;
        const dk = new THREE.Mesh(new THREE.BoxGeometry(bw / segs + 0.06, 0.24, 3.2), plankMat);
        dk.position.set(bx, 0.22 + arch, bz);
        dk.castShadow = true;
        dk.receiveShadow = true;
        scene.add(dk);
        if (i === 0 || i === 3 || i === segs - 1) {
          const bp = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.0, 0.16), bridgePostMat);
          bp.position.set(bx, 0.72 + arch, bz - 1.5);
          scene.add(bp);
          const fp = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.52, 0.16), bridgePostMat);
          fp.position.set(bx, 0.48 + arch, bz + 1.5);
          scene.add(fp);
        }
      }
      const br = new THREE.Mesh(new THREE.BoxGeometry(bw, 0.12, 0.14), bridgePostMat);
      br.position.set(wx, 1.48, bz - 1.5);
      scene.add(br);
      const fc = new THREE.Mesh(new THREE.BoxGeometry(bw, 0.12, 0.14), bridgePostMat);
      fc.position.set(wx, 0.76, bz + 1.5);
      scene.add(fc);
      bridgeZones.push({ xMin: wx - bw / 2, xMax: wx + bw / 2, zMin: bz - 1.8, zMax: bz + 1.8 });
    }
  }

  const heightAt = (x: number, z: number, explicitY?: number): number => {
    if (typeof explicitY === "number" && Number.isFinite(explicitY)) return explicitY;
    let h = 0;
    for (const tr of terraces) {
      const tx = tr.x ?? 0;
      const tz = tr.z ?? -14;
      const tw = tr.w ?? 20;
      const td = tr.d ?? 12;
      const th = tr.h ?? 2.0;
      if (Math.abs(x - tx) <= tw / 2 && Math.abs(z - tz) <= td / 2) h = Math.max(h, th);
    }
    for (const st of stairZones) {
      if (x >= st.xMin && x <= st.xMax && z >= st.zTop && z <= st.zBot) {
        h = Math.max(h, clamp01(1 - (z - st.zTop) / Math.max(0.1, st.zBot - st.zTop)) * st.h);
      }
    }
    for (const br of bridgeZones) {
      if (x >= br.xMin && x <= br.xMax && z >= br.zMin && z <= br.zMax) {
        h = Math.max(h, 0.34 + Math.sin(clamp01((x - br.xMin) / Math.max(0.1, br.xMax - br.xMin)) * Math.PI) * 0.42);
      }
    }
    return h;
  };

  for (const rd of Array.isArray(world.roads) ? world.roads : []) {
    const rw = Math.max(1.5, Number(rd.w) || 20);
    const rdD = Math.max(1.5, Number(rd.d) || 3.6);
    const rx = rd.x ?? 0;
    const rz = rd.z ?? 0;
    const rTex = makeFeatheredRoadTex(rw, rdD);
    const rMesh = new THREE.Mesh(
      new THREE.PlaneGeometry(rw + 0.6, rdD + 0.6),
      new THREE.MeshStandardMaterial({ map: rTex, transparent: true, alphaTest: 0.15, roughness: 0.88 }),
    );
    rMesh.rotation.x = -Math.PI / 2;
    rMesh.position.set(rx, heightAt(rx, rz, rd.y) + 0.038, rz);
    rMesh.receiveShadow = true;
    scene.add(rMesh);
  }

  const PX_UNIT = 0.055;
  const windowMats: THREE.MeshStandardMaterial[] = [];
  const windowSpills: THREE.PointLight[] = [];
  const swayingFoliage: { mesh: THREE.Mesh; ph: number; amp: number }[] = [];

  for (const pl of spec.placements) {
    const asset = await getSpriteAsset(pl.assetId);
    if (!asset) continue;
    const canonId = canonicalAssetId(pl.assetId);
    const sc = Math.max(0.4, Math.min(2.2, Number(pl.scale) || 1.0));
    const px = pl.x ?? 0;
    const pz = pl.z ?? 0;
    const py = heightAt(px, pz, pl.y);
    if (HD2D_BUILDING_IDS.has(canonId)) {
      const { group, spill } = buildProBuilding3D(asset.img, asset.tex, canonId, sc, PX_UNIT, windowMats);
      group.position.set(px, py, pz);
      scene.add(group);
      windowSpills.push(spill);
    } else {
      const w = (asset.img.naturalWidth || asset.img.width) * PX_UNIT * sc;
      const h = (asset.img.naturalHeight || asset.img.height) * PX_UNIT * sc;
      const mat = new THREE.MeshStandardMaterial({ map: asset.tex, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.86 });
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
      m.position.set(px, py + h / 2, pz);
      m.rotation.x = -0.07;
      m.castShadow = true;
      m.receiveShadow = true;
      scene.add(m);
      if (HD2D_TREE_IDS.has(canonId) || canonId.startsWith("flowers")) {
        swayingFoliage.push({ mesh: m, ph: px * 0.5 + pz * 0.3, amp: HD2D_TREE_IDS.has(canonId) ? 0.025 : 0.05 });
      }
    }
  }

  const ironMat = new THREE.MeshStandardMaterial({ color: 0x24232c, roughness: 0.55, metalness: 0.4 });
  const lampHaloTex = makeGlowOrbTex("255, 200, 115");
  const lampLights: { light: THREE.PointLight; baseInt: number; phase: number }[] = [];
  const lampHalos: THREE.Sprite[] = [];
  for (const lm of spec.lamps ?? []) {
    const lx = lm.x ?? 0;
    const lz = lm.z ?? 0;
    const ly = heightAt(lx, lz, lm.y);
    const colHex = typeof lm.color === "string" ? lm.color : "#ffd27d";
    const g = new THREE.Group();
    g.position.set(lx, ly, lz);
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.16, 0.35, 6), ironMat);
    b.position.y = 0.17;
    g.add(b);
    const p = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 2.25, 6), ironMat);
    p.position.y = 1.25;
    p.castShadow = true;
    g.add(p);
    const a = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.06, 0.06), ironMat);
    a.position.set(0.18, 2.34, 0);
    g.add(a);
    const c = new THREE.Mesh(new THREE.ConeGeometry(0.19, 0.16, 6), ironMat);
    c.position.set(0.36, 2.24, 0);
    g.add(c);
    const gl = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.09, 0.24, 6), new THREE.MeshBasicMaterial({ color: 0xfff0be }));
    gl.position.set(0.36, 2.06, 0);
    g.add(gl);
    const hl = new THREE.Sprite(
      new THREE.SpriteMaterial({ map: lampHaloTex, transparent: true, opacity: 0.52, depthWrite: false, blending: THREE.AdditiveBlending }),
    );
    hl.position.set(0.36, 2.06, 0.05);
    hl.scale.set(1.7, 1.7, 1);
    g.add(hl);
    lampHalos.push(hl);
    scene.add(g);
    const pt = new THREE.PointLight(colHex, 8.0, 11, 1.6);
    pt.position.set(lx + 0.36, ly + 2.05, lz + 0.2);
    scene.add(pt);
    lampLights.push({ light: pt, baseInt: Math.max(4, Math.min(14, (Number(lm.intensity) || 10) * 0.72)), phase: lx * 0.7 });
  }

  const charMap = new Map(HD2D_CHARACTER_PRESETS.map((c) => [c.id, c]));
  const sheetCache = new Map<number, HTMLImageElement>();
  const getSheet = async (s: number): Promise<HTMLImageElement | null> => {
    const n = Math.max(1, Math.min(3, Number(s) || 1));
    if (sheetCache.has(n)) return sheetCache.get(n)!;
    try {
      const img = await loadOpeningImage(resolveBundledPublicUrl(`assets/generated/charsets/FantasyPeople${n}.png`), signal);
      sheetCache.set(n, img);
      return img;
    } catch {
      return null;
    }
  };

  const actors: {
    mesh: THREE.Mesh;
    mat: THREE.MeshStandardMaterial;
    frames: THREE.CanvasTexture[];
    from: [number, number];
    to: [number, number];
    hWorld: number;
    totalDist: number;
    explicitY?: number;
    startTime: number;
    endTime: number;
    moving: boolean;
  }[] = [];

  for (const ac of spec.actors ?? []) {
    const info = charMap.get(ac.characterId) ?? HD2D_CHARACTER_PRESETS[0]!;
    const sheetImg = await getSheet(info.sheet);
    if (!sheetImg) continue;
    const from: [number, number] = Array.isArray(ac.from) ? ac.from : [-6, 1.2];
    const to: [number, number] = Array.isArray(ac.to) ? ac.to : [4, 1.2];
    const dx = to[0] - from[0];
    const dz = to[1] - from[1];
    const totalDist = Math.hypot(dx, dz);
    const dir = ac.dir || (Math.abs(dx) >= Math.abs(dz) ? (dx >= 0 ? "right" : "left") : dz >= 0 ? "down" : "up");
    const frames = sliceCharacterFrames(sheetImg, info.index, dir);
    const sc = Math.max(0.8, Math.min(1.6, Number(ac.scale) || 1.15));
    const hWorld = 32 * PX_UNIT * sc;
    const mat = new THREE.MeshStandardMaterial({ map: frames[0]!, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.88 });
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(24 * PX_UNIT * sc, hWorld), mat);
    mesh.castShadow = true;
    mesh.rotation.x = -0.07;
    scene.add(mesh);
    actors.push({
      mesh,
      mat,
      frames,
      from,
      to,
      hWorld,
      totalDist,
      explicitY: ac.y,
      startTime: Number(ac.startTime) || 0,
      endTime: Number(ac.endTime) || 15,
      moving: totalDist > 0.25,
    });
  }

  const mistTex = makeSoftMistTex();
  const orbTex = makeGlowOrbTex("255, 234, 175");
  const mists: { sp: THREE.Sprite; x0: number; y0: number; z0: number; spd: number }[] = [];
  const orbs: { sp: THREE.Sprite; x0: number; y0: number; z0: number; ph: number }[] = [];
  for (let i = 0; i < 10; i++) {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: mistTex, transparent: true, opacity: 0.26, depthWrite: false }));
    const scW = 7.0 + (i % 4) * 2.4;
    sp.scale.set(scW, scW * 0.4, 1);
    scene.add(sp);
    mists.push({ sp, x0: ((i * 5.7) % 34) - 17, y0: 0.9 + (i % 3) * 0.7, z0: ((i * 4.3) % 24) - 14, spd: 0.35 + (i % 4) * 0.1 });
  }
  for (let i = 0; i < 32; i++) {
    const sp = new THREE.Sprite(
      new THREE.SpriteMaterial({ map: orbTex, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending }),
    );
    const s = 0.2 + (i % 3) * 0.07;
    sp.scale.set(s, s, 1);
    scene.add(sp);
    orbs.push({ sp, x0: ((i * 7.1) % 30) - 15, y0: 0.9 + (i % 7) * 0.65, z0: ((i * 5.3) % 22) - 12, ph: i * 1.3 });
  }

  const postScene = new THREE.Scene();
  const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const postMat = new THREE.ShaderMaterial({
    uniforms: {
      tColor: { value: rt.texture },
      tDepth: { value: depthTex },
      uRes: { value: new THREE.Vector2(W, H) },
      uNear: { value: camera.near },
      uFar: { value: camera.far },
      uFocusDist: { value: 16.0 },
      uFocusRange: { value: 8.5 },
      uSunrise: { value: 0 },
    },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
    fragmentShader: `
      uniform sampler2D tColor; uniform sampler2D tDepth; uniform vec2 uRes;
      uniform float uNear; uniform float uFar; uniform float uFocusDist; uniform float uFocusRange; uniform float uSunrise;
      varying vec2 vUv;
      float linD(vec2 uv) { float z = texture2D(tDepth, uv).r * 2.0 - 1.0; return (2.0 * uNear * uFar) / (uFar + uNear - z * (uFar - uNear)); }
      void main() {
        vec2 texel = 1.0 / uRes;
        float d = linD(vUv);
        float isSky = step(55.0, d);
        float coc = clamp((abs(d - uFocusDist) - uFocusRange * 0.52) / uFocusRange, 0.0, 1.0);
        float rad = mix(coc * 3.8, 1.3, isSky);
        vec3 col = texture2D(tColor, vUv).rgb;
        if (rad > 0.3) {
          vec2 disc[12];
          disc[0]=vec2(0.0,0.45); disc[1]=vec2(0.39,0.22); disc[2]=vec2(0.39,-0.22); disc[3]=vec2(0.0,-0.45);
          disc[4]=vec2(-0.39,-0.22); disc[5]=vec2(-0.39,0.22);
          disc[6]=vec2(0.95,0.0); disc[7]=vec2(0.67,0.67); disc[8]=vec2(0.0,0.95);
          disc[9]=vec2(-0.67,0.67); disc[10]=vec2(-0.95,0.0); disc[11]=vec2(0.0,-0.95);
          vec3 acc = col * 1.4; float ws = 1.4;
          for (int i = 0; i < 12; i++) {
            vec3 s = texture2D(tColor, clamp(vUv + disc[i] * texel * rad * 2.1, 0.002, 0.998)).rgb;
            float w = 1.0 + smoothstep(0.75, 1.0, dot(s, vec3(0.3, 0.6, 0.1))) * 1.8;
            acc += s * w; ws += w;
          }
          col = acc / ws;
        }
        vec3 bl = vec3(0.0);
        for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) bl += max(texture2D(tColor, clamp(vUv + vec2(float(x), float(y)) * texel * 5.0, 0.002, 0.998)).rgb - 0.78, 0.0);
        col += (bl / 9.0) * vec3(1.15, 0.92, 0.62) * 0.42;
        vec2 sunDir = vUv - vec2(0.18, 0.88);
        float rays = exp(-length(sunDir * vec2(1.1, 1.8)) * 1.65) * (0.65 + 0.35 * sin(atan(sunDir.y, sunDir.x) * 14.0));
        col += vec3(0.28, 0.18, 0.07) * rays * (0.30 + uSunrise * 0.75);
        float vig = 1.0 - smoothstep(0.48, 1.15, length((vUv - 0.5) * vec2(1.22, 1.0)));
        col *= mix(0.78, 1.03, vig);
        gl_FragColor = vec4(col, 1.0);
      }
    `,
  });
  postScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), postMat));

  let acc = 0;
  const shots = spec.shots.map((s) => {
    const dur = Math.max(1.5, Number(s.duration) || 5.0);
    const o = { ...s, t0: acc, t1: acc + dur, dur };
    acc += dur;
    return o;
  });
  const totalDuration = acc || 15.0;

  return {
    durationSec: totalDuration,
    render(outCtx, t) {
      const sunrise = smoothstep(2.0, totalDuration - 1.5, t);
      skyUniforms.uSunrise.value = sunrise;
      postMat.uniforms.uSunrise!.value = sunrise;
      (scene.background as THREE.Color).copy(dawnFogCol).lerp(goldenFogCol, sunrise);
      (scene.fog as THREE.FogExp2).color.copy(scene.background as THREE.Color);
      (scene.fog as THREE.FogExp2).density = lerp(0.0155, 0.0105, sunrise);
      sun.position.set(lerp(-22, -14, sunrise), lerp(11, 24, sunrise), lerp(-22, -16, sunrise));
      sun.intensity = lerp(1.65, 2.75, sunrise);
      sun.color.setHex(0xffb57a).lerp(new THREE.Color(0xffe1a6), sunrise);
      hemi.intensity = lerp(0.8, 1.18, sunrise);
      hemi.color.setHex(0xaeb4e8).lerp(new THREE.Color(0xffe4c4), sunrise);

      for (const wm of windowMats) wm.emissiveIntensity = lerp(1.75, 0.9, sunrise);
      for (const sp of windowSpills) sp.intensity = lerp(4.6, 2.2, sunrise);
      for (const wu of waterUniformsList) {
        wu.uTime.value = t;
        wu.uSunrise.value = sunrise;
      }
      for (const f of swayingFoliage) f.mesh.rotation.z = Math.sin(t * 1.9 + f.ph) * f.amp;
      for (const l of lampLights) l.light.intensity = l.baseInt * lerp(1.0, 0.55, sunrise) * (0.94 + Math.sin(t * 5.2 + l.phase) * 0.06);
      for (const hl of lampHalos) hl.material.opacity = lerp(0.55, 0.25, sunrise);

      for (const ac of actors) {
        const pr = ac.moving ? clamp01((t - ac.startTime) / Math.max(0.1, ac.endTime - ac.startTime)) : 0;
        const x = lerp(ac.from[0], ac.to[0], pr);
        const z = lerp(ac.from[1], ac.to[1], pr);
        const y = heightAt(x, z, ac.explicitY);
        const dist = pr * ac.totalDist;
        const bob = ac.moving && pr > 0 && pr < 1 ? Math.abs(Math.sin(dist * Math.PI * 1.8)) * 0.045 : 0;
        ac.mesh.position.set(x, y + ac.hWorld / 2 + bob, z);
        ac.mat.map = ac.moving && pr > 0 && pr < 1 ? ac.frames[Math.floor(dist * 3.0) % 4]! : ac.frames[1]!;
      }
      for (const m of mists) {
        m.sp.position.set(((m.x0 + t * m.spd + 18) % 36) - 18, m.y0 + Math.sin(t * 0.5 + m.z0) * 0.14, m.z0);
        m.sp.material.opacity = lerp(0.28, 0.14, sunrise);
      }
      for (const o of orbs) o.sp.position.set(o.x0 + Math.sin(t * 0.5 + o.ph) * 0.5, o.y0 + Math.sin(t * 0.8 + o.ph) * 0.35, o.z0);

      const shot = shots.find((s) => t < s.t1) ?? shots[shots.length - 1]!;
      const localT = t - shot.t0;
      const p = easeInOutSine(localT / shot.dur);
      const cf = shot.camFrom;
      const ct = shot.camTo ?? cf;
      const lf = shot.lookFrom;
      const lt = shot.lookTo ?? lf;
      camera.position.set(lerp(cf[0], ct[0], p), lerp(cf[1], ct[1], p), lerp(cf[2], ct[2], p));
      const lx = lerp(lf[0], lt[0], p);
      const ly = lerp(lf[1], lt[1], p);
      const lz = lerp(lf[2], lt[2], p);
      camera.lookAt(lx, ly, lz);
      postMat.uniforms.uFocusDist!.value = Number(shot.focusDist) || camera.position.distanceTo(new THREE.Vector3(lx, ly, lz));

      renderer.setRenderTarget(rt);
      renderer.render(scene, camera);
      renderer.setRenderTarget(null);
      renderer.render(postScene, postCam);
      outCtx.imageSmoothingEnabled = false;
      outCtx.drawImage(glCanvas, 0, 0, W, H);

      const fade = Math.max(
        shot.t0 === 0 ? 1 - smoothstep(0, 0.7, localT) : (1 - smoothstep(0, 0.32, localT)) * 0.5,
        shot.t1 >= totalDuration - 0.01 ? smoothstep(shot.dur - 0.75, shot.dur, localT) : smoothstep(shot.dur - 0.32, shot.dur, localT) * 0.5,
      );
      const subAlpha = shot.subtitle ? smoothstep(0.45, 1.1, localT) * (1 - smoothstep(shot.dur - 0.75, shot.dur - 0.2, localT)) : 0;
      const titleProg = shot.showTitle ? clamp01((localT - 0.4) / 1.4) : 0;
      const titleAlpha = shot.showTitle ? smoothstep(0.35, 1.2, localT) * (1 - smoothstep(shot.dur - 0.75, shot.dur, localT)) : 0;

      drawLetterbox(outCtx, W, H);
      drawSubtitle(outCtx, W, H, shot.subtitle || "", subAlpha, "classic");
      drawTitleCard(outCtx, W, H, {
        tag: spec.tag || "HD-2D PRO · LIVE SUNRISE & WATER REFLECTION",
        main: spec.title,
        sub: spec.subtitle,
        alpha: titleAlpha,
        progress: titleProg,
        theme: "gold",
      });
      drawFade(outCtx, W, H, fade);
    },
    dispose() {
      disposeThreeResources(renderer, [scene, postScene], [rt]);
    },
  };
}
