// PRO Engine 3: Authentic PS1 / PSX Retro 3D Opening Engine
// Universal WebGL Affine UV (uv*w / w cancellation) + Per-Vertex Gouraud + Safe Vertex Snap + Clean 5-bit Bayer
import * as THREE from "three";
import type { Ps1Retro3DSpec } from "@/project/openingEngineCatalog";
import {
  clamp01,
  disposeThreeResources,
  drawFade,
  drawLetterbox,
  drawSubtitle,
  drawTitleCard,
  easeInOutSine,
  lerp,
  smoothstep,
  type Opening3DInstance,
} from "./common3d";

function srgbVec3(hex: number): THREE.Vector3 {
  return new THREE.Vector3(((hex >> 16) & 255) / 255, ((hex >> 8) & 255) / 255, (hex & 255) / 255);
}

function makePixelTex(
  w: number,
  h: number,
  fn: (ctx: CanvasRenderingContext2D, w: number, h: number) => void,
  repeat: [number, number] = [1, 1],
): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const ctx = c.getContext("2d")!;
  ctx.imageSmoothingEnabled = false;
  fn(ctx, w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.minFilter = THREE.NearestFilter;
  tex.magFilter = THREE.NearestFilter;
  tex.generateMipmaps = false;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeat[0], repeat[1]);
  tex.colorSpace = THREE.NoColorSpace;
  return tex;
}

function makeAuthenticPs1Mat(
  tex: THREE.Texture,
  opts: {
    tint?: number;
    emissive?: number;
    fogColor?: number;
    fogNear?: number;
    fogFar?: number;
    snap?: [number, number];
    uvRepeat?: [number, number];
    affine?: number;
    unlit?: boolean;
  } = {},
): THREE.ShaderMaterial {
  const {
    tint = 0xffffff,
    emissive = 0x000000,
    fogColor = 0x16223c,
    fogNear = 24,
    fogFar = 105,
    snap = [160, 90],
    uvRepeat = [1, 1],
    affine = 0.68,
    unlit = false,
  } = opts;
  return new THREE.ShaderMaterial({
    uniforms: {
      uMap: { value: tex },
      uTint: { value: srgbVec3(tint) },
      uEmissive: { value: srgbVec3(emissive) },
      uLightDir1: { value: new THREE.Vector3(0.55, 0.72, 0.42).normalize() },
      uLightCol1: { value: srgbVec3(0xdaf0ff) },
      uLightDir2: { value: new THREE.Vector3(-0.65, 0.25, 0.55).normalize() },
      uLightCol2: { value: srgbVec3(0xff70b8) },
      uAmbient: { value: srgbVec3(0x647aa6) },
      uFogColor: { value: srgbVec3(fogColor) },
      uFogNear: { value: fogNear },
      uFogFar: { value: fogFar },
      uSnap: { value: new THREE.Vector2(snap[0], snap[1]) },
      uUvRepeat: { value: new THREE.Vector2(uvRepeat[0], uvRepeat[1]) },
      uAffine: { value: affine },
      uUnlit: { value: unlit ? 1.0 : 0.0 },
    },
    vertexShader: `
      uniform vec3 uLightDir1; uniform vec3 uLightCol1;
      uniform vec3 uLightDir2; uniform vec3 uLightCol2;
      uniform vec3 uAmbient;
      uniform float uFogNear; uniform float uFogFar;
      uniform vec2 uSnap;
      uniform vec2 uUvRepeat;
      uniform float uUnlit;
      varying vec2 vPerspUv;
      varying vec2 vAffineUv;
      varying float vAffineW;
      varying vec3 vGouraud;
      varying float vFog;
      void main() {
        vec4 mvPos = modelViewMatrix * vec4(position, 1.0);
        vec3 wn = normalize(mat3(modelMatrix) * normal);
        float d1 = max(0.0, dot(wn, uLightDir1));
        float d2 = max(0.0, dot(wn, uLightDir2));
        vGouraud = mix(uAmbient + uLightCol1 * d1 * 0.85 + uLightCol2 * d2 * 0.48, vec3(1.0), uUnlit);
        vFog = clamp((-mvPos.z - uFogNear) / max(1.0, uFogFar - uFogNear), 0.0, 1.0);
        vec4 clip = projectionMatrix * mvPos;
        if (clip.w > 0.001) {
          vec2 snapped = floor((clip.xy / clip.w) * uSnap + 0.5) / uSnap;
          clip.xy = snapped * clip.w;
        }
        float w = max(clip.w, 0.05);
        vPerspUv = uv * uUvRepeat;
        vAffineUv = vPerspUv * w;
        vAffineW = w;
        gl_Position = clip;
      }
    `,
    fragmentShader: `
      uniform sampler2D uMap;
      uniform vec3 uTint;
      uniform vec3 uEmissive;
      uniform vec3 uFogColor;
      uniform float uAffine;
      varying vec2 vPerspUv;
      varying vec2 vAffineUv;
      varying float vAffineW;
      varying vec3 vGouraud;
      varying float vFog;
      void main() {
        vec2 affineUv = vAffineUv / max(vAffineW, 0.0001);
        vec2 finalUv = mix(vPerspUv, affineUv, uAffine);
        vec4 tex = texture2D(uMap, finalUv);
        if (tex.a < 0.35) discard;
        vec3 col = clamp(tex.rgb * uTint * vGouraud + uEmissive, 0.0, 1.0);
        col = mix(col, uFogColor, vFog);
        gl_FragColor = vec4(col, 1.0);
      }
    `,
  });
}

export async function createPs1Retro3DEngine(spec: Ps1Retro3DSpec, W: number, H: number): Promise<Opening3DInstance> {
  const LOW_W = 320;
  const LOW_H = Math.max(120, Math.round((LOW_W * H) / Math.max(1, W)));
  const glCanvas = document.createElement("canvas");
  glCanvas.width = LOW_W;
  glCanvas.height = LOW_H;
  const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: false, preserveDrawingBuffer: true });
  renderer.setSize(LOW_W, LOW_H, false);
  renderer.setPixelRatio(1);

  const rt = new THREE.WebGLRenderTarget(LOW_W, LOW_H, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  const fogHex = typeof spec.fogColor === "string" ? new THREE.Color(spec.fogColor).getHex() : 0x15223d;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(fogHex);
  const camera = new THREE.PerspectiveCamera(52, LOW_W / LOW_H, 0.2, 200);

  const postScene = new THREE.Scene();
  const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const postMat = new THREE.ShaderMaterial({
    uniforms: { tDiffuse: { value: rt.texture }, uRes: { value: new THREE.Vector2(LOW_W, LOW_H) } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
    fragmentShader: `
      uniform sampler2D tDiffuse; uniform vec2 uRes; varying vec2 vUv;
      float bayer4(vec2 p) {
        int x = int(mod(p.x, 4.0)), y = int(mod(p.y, 4.0)), idx = y * 4 + x;
        float m[16];
        m[0]=0.0; m[1]=8.0; m[2]=2.0; m[3]=10.0; m[4]=12.0; m[5]=4.0; m[6]=14.0; m[7]=6.0;
        m[8]=3.0; m[9]=11.0; m[10]=1.0; m[11]=9.0; m[12]=15.0; m[13]=7.0; m[14]=13.0; m[15]=5.0;
        for (int i = 0; i < 16; i++) if (i == idx) return m[i] / 16.0 - 0.5;
        return 0.0;
      }
      void main() {
        vec3 col = texture2D(tDiffuse, vUv).rgb;
        vec2 px = floor(vUv * uRes);
        float lum = dot(col, vec3(0.299, 0.587, 0.114));
        float d = bayer4(px) * 0.026 * smoothstep(0.08, 0.28, lum);
        vec3 q = floor(clamp(col + d, 0.0, 1.0) * 30.0 + 0.5) / 30.0;
        float scan = mod(px.y, 2.0) < 1.0 ? 0.96 : 1.03;
        gl_FragColor = vec4(q * scan, 1.0);
      }
    `,
  });
  postScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), postMat));

  const skyTex = makePixelTex(128, 64, (ctx, w, h) => {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0.0, "#090f21");
    g.addColorStop(0.4, "#15254a");
    g.addColorStop(0.72, "#2c3c6e");
    g.addColorStop(0.88, "#5c3b6b");
    g.addColorStop(1.0, "#243459");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = "rgba(92, 236, 255, 0.24)";
    ctx.fillRect(0, 44, w, 6);
    ctx.fillStyle = "rgba(255, 92, 168, 0.20)";
    ctx.fillRect(0, 50, w, 5);
    for (let i = 0; i < 55; i++) {
      ctx.fillStyle = i % 3 === 0 ? "#8cf4ff" : "#ffffff";
      ctx.fillRect((i * 23) % w, (i * 11) % 36, 1, 1);
    }
  });
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(140, 20, 12), new THREE.MeshBasicMaterial({ map: skyTex, side: THREE.BackSide })));

  const bldgTexA = makePixelTex(64, 64, (ctx, s) => {
    ctx.fillStyle = "#3a455c";
    ctx.fillRect(0, 0, s, s);
    ctx.fillStyle = "#4d5c78";
    for (let y = 0; y < s; y += 16) ctx.fillRect(0, y, s, 2);
    ctx.fillStyle = "#262e40";
    for (let x = 0; x < s; x += 16) ctx.fillRect(x, 0, 2, s);
    for (let y = 4; y < s; y += 8) {
      for (let x = 4; x < s; x += 8) {
        const lit = (x * 7 + y * 13) % 11 < 5;
        ctx.fillStyle = lit ? ((x + y) % 16 === 0 ? "#ff9b54" : "#70f0ff") : "#1e2638";
        ctx.fillRect(x, y, 5, 4);
      }
    }
  });
  const bldgTexB = makePixelTex(64, 64, (ctx, s) => {
    ctx.fillStyle = "#433c54";
    ctx.fillRect(0, 0, s, s);
    ctx.fillStyle = "#5c5273";
    for (let y = 0; y < s; y += 12) ctx.fillRect(0, y, s, 2);
    for (let y = 4; y < s; y += 12) {
      for (let x = 3; x < s; x += 10) {
        const lit = (x * 5 + y * 3) % 7 < 3;
        ctx.fillStyle = lit ? "#ff68b4" : "#251f33";
        ctx.fillRect(x, y, 6, 5);
      }
    }
  });
  const roadTex = makePixelTex(64, 64, (ctx, s) => {
    ctx.fillStyle = "#1f2636";
    ctx.fillRect(0, 0, s, s);
    ctx.fillStyle = "#2e3952";
    for (let i = 0; i < 24; i++) ctx.fillRect((i * 13) % 58, (i * 17) % 58, 6, 3);
    ctx.fillStyle = "#56e8ff";
    ctx.fillRect(2, 0, 2, s);
    ctx.fillRect(s - 4, 0, 2, s);
    ctx.fillStyle = "#ffd15c";
    for (let y = 2; y < s; y += 16) ctx.fillRect(30, y, 4, 9);
  });
  const concreteTex = makePixelTex(32, 32, (ctx, s) => {
    ctx.fillStyle = "#626e85";
    ctx.fillRect(0, 0, s, s);
    ctx.fillStyle = "#7a88a3";
    ctx.fillRect(1, 1, 14, 14);
    ctx.fillRect(17, 17, 14, 14);
    ctx.fillStyle = "#434c5e";
    ctx.fillRect(0, 15, s, 2);
    ctx.fillRect(15, 0, 2, s);
  });
  const hazardTex = makePixelTex(32, 32, (ctx, s) => {
    ctx.fillStyle = "#252b38";
    ctx.fillRect(0, 0, s, s);
    ctx.fillStyle = "#f2b830";
    for (let i = -s; i < s * 2; i += 8) {
      ctx.beginPath();
      ctx.moveTo(i, 0);
      ctx.lineTo(i + 4, 0);
      ctx.lineTo(i - 12, s);
      ctx.lineTo(i - 16, s);
      ctx.fill();
    }
  });
  const planetTex = makePixelTex(64, 64, (ctx, s) => {
    const bands = ["#324878", "#4868a6", "#668ec9", "#8fb8e3", "#5278b0", "#3a568a", "#9ea2c4", "#446296"];
    for (let y = 0; y < s; y++) {
      ctx.fillStyle = bands[Math.floor((y / s) * bands.length) % bands.length]!;
      ctx.fillRect(0, y, s, 1);
    }
  });

  const makeNeonSignTex = (accentHex: string) =>
    makePixelTex(32, 64, (ctx, w, h) => {
      ctx.fillStyle = "#101626";
      ctx.fillRect(0, 0, w, h);
      ctx.strokeStyle = accentHex;
      ctx.lineWidth = 3;
      ctx.strokeRect(2, 2, w - 4, h - 4);
      ctx.fillStyle = accentHex;
      for (let y = 9; y < h - 10; y += 11) {
        ctx.fillRect(7, y, 18, 3);
        ctx.fillRect(7 + ((y * 3) % 10), y + 4, 8, 3);
      }
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(10, 14, 12, 2);
      ctx.fillRect(10, 36, 12, 2);
    });

  const matOpts = { fogColor: fogHex, fogNear: 28, fogFar: 115 };
  const matBldgA = makeAuthenticPs1Mat(bldgTexA, { ...matOpts, uvRepeat: [1, 3] });
  const matBldgB = makeAuthenticPs1Mat(bldgTexB, { ...matOpts, uvRepeat: [1, 3] });
  const matConcrete = makeAuthenticPs1Mat(concreteTex, { ...matOpts, uvRepeat: [2, 2] });
  const matHazard = makeAuthenticPs1Mat(hazardTex, { ...matOpts, uvRepeat: [12, 1] });
  const matRoad = makeAuthenticPs1Mat(roadTex, { ...matOpts, uvRepeat: [1, 14] });

  const deck = new THREE.Mesh(new THREE.PlaneGeometry(18, 140, 6, 28), matRoad);
  deck.rotation.x = -Math.PI / 2;
  deck.position.set(0, 0, -25);
  scene.add(deck);
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(180, 180, 8, 8),
    makeAuthenticPs1Mat(concreteTex, { ...matOpts, tint: 0x3b4866, uvRepeat: [18, 18] }),
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0, -0.1, -25);
  scene.add(floor);

  const trains: { group: THREE.Group; speed: number }[] = [];
  const rings: THREE.Mesh[] = [];
  const drones: { group: THREE.Group; x0: number; y0: number; z0: number; rad: number; spd: number }[] = [];
  const beacons: THREE.Mesh[] = [];

  for (const mod of spec.modules) {
    const x = mod.x ?? 0;
    const y = mod.y ?? 0;
    const z = mod.z ?? 0;
    const sc = Number(mod.scale) || 1.0;
    const colHex = typeof mod.color === "string" ? new THREE.Color(mod.color).getHex() : 0x56f0ff;

    if (mod.kind === "cyber-tower") {
      const w = (mod.w ?? 6) * sc;
      const h = (mod.h ?? 22) * sc;
      const d = (mod.d ?? 6) * sc;
      const g = new THREE.Group();
      g.position.set(x, y, z);
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d, 3, 7, 3), mod.variant === "pink" ? matBldgB : matBldgA);
      m.position.y = h / 2;
      g.add(m);
      const trim = new THREE.Mesh(
        new THREE.BoxGeometry(w + 0.3, 0.55, d + 0.3),
        makeAuthenticPs1Mat(concreteTex, { ...matOpts, tint: colHex, emissive: colHex, unlit: true }),
      );
      trim.position.y = h - 0.3;
      g.add(trim);
      const ant = new THREE.Mesh(new THREE.BoxGeometry(0.25, 4.5, 0.25), matConcrete);
      ant.position.set(w * 0.25, h + 2.2, 0);
      g.add(ant);
      const tip = new THREE.Mesh(
        new THREE.BoxGeometry(0.55, 0.55, 0.55),
        makeAuthenticPs1Mat(concreteTex, { ...matOpts, tint: 0xff3b5c, emissive: 0xff3b5c, unlit: true }),
      );
      tip.position.set(w * 0.25, h + 4.6, 0);
      g.add(tip);
      beacons.push(tip);
      scene.add(g);
    } else if (mod.kind === "neon-sign") {
      const sTex = makeNeonSignTex(typeof mod.color === "string" ? mod.color : "#5ef2ff");
      const m = new THREE.Mesh(new THREE.BoxGeometry(2.4 * sc, 5.2 * sc, 0.35), makeAuthenticPs1Mat(sTex, { ...matOpts, unlit: true }));
      m.position.set(x, y, z);
      m.rotation.y = mod.rotY ?? 0;
      scene.add(m);
    } else if (mod.kind === "monorail-viaduct") {
      const vy = mod.y ?? 7.5;
      const vz = mod.z ?? -14;
      const track = new THREE.Mesh(
        new THREE.BoxGeometry(110, 1.1, 2.6, 16, 1, 1),
        makeAuthenticPs1Mat(concreteTex, { ...matOpts, uvRepeat: [16, 1] }),
      );
      track.position.set(0, vy, vz);
      scene.add(track);
      const stripe = new THREE.Mesh(new THREE.BoxGeometry(110, 0.35, 2.75, 16, 1, 1), matHazard);
      stripe.position.set(0, vy - 0.35, vz);
      scene.add(stripe);
      for (let px = -36; px <= 36; px += 14) {
        const pil = new THREE.Mesh(new THREE.BoxGeometry(1.8, vy, 2.0), matConcrete);
        pil.position.set(px, vy / 2, vz);
        scene.add(pil);
      }
      const train = new THREE.Group();
      for (let c = 0; c < 4; c++) {
        const car = new THREE.Mesh(new THREE.BoxGeometry(5.6, 1.9, 2.1), makeAuthenticPs1Mat(concreteTex, { ...matOpts, tint: 0xd8e8ff }));
        car.position.set(c * 6.0, 0, 0);
        train.add(car);
        const win = new THREE.Mesh(
          new THREE.BoxGeometry(4.8, 0.55, 2.2),
          makeAuthenticPs1Mat(concreteTex, { ...matOpts, tint: 0x62f4ff, emissive: 0x62f4ff, unlit: true }),
        );
        win.position.set(c * 6.0, 0.25, 0);
        train.add(win);
      }
      train.position.set(-45, vy + 1.55, vz);
      scene.add(train);
      trains.push({ group: train, speed: mod.speed ?? 12 });
    } else if (mod.kind === "monolith-spire") {
      const g = new THREE.Group();
      g.position.set(x, y, z);
      const core = new THREE.Mesh(
        new THREE.CylinderGeometry(1.6 * sc, 2.4 * sc, 32 * sc, 8, 6),
        makeAuthenticPs1Mat(concreteTex, { ...matOpts, tint: colHex, emissive: colHex, unlit: true }),
      );
      core.position.y = 16 * sc;
      g.add(core);
      const shell = new THREE.Mesh(new THREE.BoxGeometry(5.4 * sc, 28 * sc, 5.4 * sc, 2, 6, 2), matBldgA);
      shell.position.y = 14 * sc;
      g.add(shell);
      const r1 = new THREE.Mesh(
        new THREE.TorusGeometry(6.8 * sc, 0.65 * sc, 6, 14),
        makeAuthenticPs1Mat(hazardTex, { ...matOpts, uvRepeat: [6, 1] }),
      );
      r1.position.y = 19 * sc;
      g.add(r1);
      rings.push(r1);
      const r2 = new THREE.Mesh(
        new THREE.TorusGeometry(9.2 * sc, 0.5 * sc, 6, 16),
        makeAuthenticPs1Mat(concreteTex, { ...matOpts, tint: colHex, emissive: colHex, unlit: true }),
      );
      r2.position.y = 19 * sc;
      g.add(r2);
      rings.push(r2);
      scene.add(g);
    } else if (mod.kind === "hover-drone") {
      const g = new THREE.Group();
      const body = new THREE.Mesh(new THREE.OctahedronGeometry(0.95 * sc, 0), makeAuthenticPs1Mat(hazardTex, { ...matOpts, uvRepeat: [2, 2] }));
      g.add(body);
      const eye = new THREE.Mesh(
        new THREE.BoxGeometry(0.55 * sc, 0.35 * sc, 0.55 * sc),
        makeAuthenticPs1Mat(concreteTex, { ...matOpts, tint: 0xff3b5c, emissive: 0xff3b5c, unlit: true }),
      );
      eye.position.z = 0.7 * sc;
      g.add(eye);
      scene.add(g);
      drones.push({ group: g, x0: x, y0: y || 9, z0: z, rad: mod.radius ?? 5.5, spd: mod.speed ?? 0.9 });
    } else if (mod.kind === "orbital-planet") {
      const pz = Math.min(z || -108, -108);
      const p = new THREE.Mesh(new THREE.SphereGeometry(10.5 * sc, 16, 12), new THREE.MeshBasicMaterial({ map: planetTex }));
      p.position.set(x, y || 30, pz);
      scene.add(p);
      const pr = new THREE.Mesh(
        new THREE.RingGeometry(13.5 * sc, 19.5 * sc, 24),
        new THREE.MeshBasicMaterial({ color: 0x90b8e6, side: THREE.DoubleSide, transparent: true, opacity: 0.55 }),
      );
      pr.position.copy(p.position);
      pr.rotation.set(1.22, 0.25, -0.32);
      scene.add(pr);
    }
  }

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
      for (const tr of trains) tr.group.position.x = ((t * tr.speed) % 105) - 52;
      for (let i = 0; i < rings.length; i++) {
        rings[i]!.rotation.x = Math.PI * 0.35 + t * (i % 2 === 0 ? 0.55 : -0.42);
        rings[i]!.rotation.y = t * 0.45;
      }
      for (const dr of drones) {
        dr.group.position.set(
          dr.x0 + Math.cos(t * dr.spd) * dr.rad,
          dr.y0 + Math.sin(t * 1.4) * 0.9,
          dr.z0 + Math.sin(t * dr.spd) * dr.rad * 0.6,
        );
        dr.group.rotation.y = -t * dr.spd;
      }
      for (let i = 0; i < beacons.length; i++) beacons[i]!.visible = Math.sin(t * 6.5 + i * 1.7) > -0.2;

      const shot = shots.find((s) => t < s.t1) ?? shots[shots.length - 1]!;
      const localT = t - shot.t0;
      const p = easeInOutSine(localT / shot.dur);
      const cf = shot.camFrom;
      const ct = shot.camTo ?? cf;
      const lf = shot.lookFrom;
      const lt = shot.lookTo ?? lf;
      camera.position.set(lerp(cf[0], ct[0], p), lerp(cf[1], ct[1], p), lerp(cf[2], ct[2], p));
      camera.lookAt(lerp(lf[0], lt[0], p), lerp(lf[1], lt[1], p), lerp(lf[2], lt[2], p));
      if (shot.roll) camera.rotation.z = lerp(shot.roll[0], shot.roll[1], p);

      renderer.setRenderTarget(rt);
      renderer.render(scene, camera);
      renderer.setRenderTarget(null);
      renderer.render(postScene, postCam);

      outCtx.imageSmoothingEnabled = false;
      outCtx.drawImage(glCanvas, 0, 0, W, H);

      // Slanted neon cyberpunk pixel rain
      outCtx.save();
      outCtx.strokeStyle = "rgba(130, 232, 255, 0.24)";
      outCtx.lineWidth = Math.max(1, (2 * H) / 720);
      for (let i = 0; i < 36; i++) {
        const rx = (((i * 97 + t * -140) % (W + 100)) + W + 100) % (W + 100) - 50;
        const ry = (i * 61 + t * 520) % H;
        outCtx.beginPath();
        outCtx.moveTo(rx, ry);
        outCtx.lineTo(rx - 5, ry + 18);
        outCtx.stroke();
      }
      outCtx.restore();

      const fade = Math.max(
        shot.t0 === 0 ? 1 - smoothstep(0, 0.65, localT) : (1 - smoothstep(0, 0.22, localT)) * 0.5,
        shot.t1 >= totalDuration - 0.01 ? smoothstep(shot.dur - 0.7, shot.dur, localT) : smoothstep(shot.dur - 0.22, shot.dur, localT) * 0.5,
      );
      const subAlpha = shot.subtitle ? smoothstep(0.45, 1.0, localT) * (1 - smoothstep(shot.dur - 0.7, shot.dur - 0.2, localT)) : 0;
      const titleProg = shot.showTitle ? clamp01((localT - 0.4) / 1.2) : 0;
      const titleAlpha = shot.showTitle ? smoothstep(0.35, 1.15, localT) * (1 - smoothstep(shot.dur - 0.7, shot.dur, localT)) : 0;

      drawLetterbox(outCtx, W, H);
      outCtx.save();
      outCtx.font = `600 ${Math.max(10, Math.round((11.5 * H) / 720))}px 'JetBrains Mono', monospace`;
      outCtx.fillStyle = "rgba(128, 244, 255, 0.82)";
      outCtx.textAlign = "right";
      const mm = String(Math.floor(t)).padStart(2, "0");
      const ff = String(Math.floor((t % 1) * 24)).padStart(2, "0");
      outCtx.fillText(`PSX-AFFINE ● 00:${mm}:${ff}  [CAM-0${shots.indexOf(shot) + 1}]`, W - 18, Math.round((26 * H) / 720));
      outCtx.restore();
      drawSubtitle(outCtx, W, H, shot.subtitle || "", subAlpha, "psx");
      drawTitleCard(outCtx, W, H, {
        tag: spec.tag || "PS1 AFFINE · GOURAUD 3D OPENING",
        main: spec.title,
        sub: spec.subtitle,
        alpha: titleAlpha,
        progress: titleProg,
        theme: "psx",
      });
      drawFade(outCtx, W, H, fade);
    },
    dispose() {
      disposeThreeResources(renderer, [scene, postScene], [rt]);
    },
  };
}
