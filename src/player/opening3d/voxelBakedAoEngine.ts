// PRO Engine 5 v2: ULTRA-HD Micro-Voxel Diorama (MagicaVoxel / The Touryst Grade)
// 8x Volumetric Micro-Voxel Density (SUB=2, VOX=0.25) + 4-Level Baked Corner AO
// + Per-Voxel Micro-Bevel Edge Glint + 1.5x Supersampled AA + 4096x4096 Soft Shadows + Warm/Cool Sky Bounce GI
import * as THREE from "three";
import type { VoxelBakedAoSpec } from "@/project/openingEngineCatalog";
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

function hash3(x: number, y: number, z: number): number {
  const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453;
  return s - Math.floor(s);
}

type ColorSource = number | ((x: number, y: number, z: number) => number | null | undefined);

class UltraVoxelGrid {
  readonly minX: number;
  readonly minY: number;
  readonly minZ: number;
  readonly sx: number;
  readonly sy: number;
  readonly sz: number;
  readonly data: Int32Array;
  readonly emissive: Uint8Array;

  constructor(minX: number, maxX: number, minY: number, maxY: number, minZ: number, maxZ: number) {
    this.minX = minX;
    this.minY = minY;
    this.minZ = minZ;
    this.sx = maxX - minX + 1;
    this.sy = maxY - minY + 1;
    this.sz = maxZ - minZ + 1;
    this.data = new Int32Array(this.sx * this.sy * this.sz).fill(-1);
    this.emissive = new Uint8Array(this.sx * this.sy * this.sz);
  }
  idx(x: number, y: number, z: number): number {
    const ix = x - this.minX;
    const iy = y - this.minY;
    const iz = z - this.minZ;
    if (ix < 0 || iy < 0 || iz < 0 || ix >= this.sx || iy >= this.sy || iz >= this.sz) return -1;
    return (iy * this.sz + iz) * this.sx + ix;
  }
  set(x: number, y: number, z: number, hex: number, isEmissive = false): void {
    const i = this.idx(Math.round(x), Math.round(y), Math.round(z));
    if (i >= 0) {
      this.data[i] = hex;
      this.emissive[i] = isEmissive ? 1 : 0;
    }
  }
  del(x: number, y: number, z: number): void {
    const i = this.idx(Math.round(x), Math.round(y), Math.round(z));
    if (i >= 0) {
      this.data[i] = -1;
      this.emissive[i] = 0;
    }
  }
  has(x: number, y: number, z: number): boolean {
    const i = this.idx(Math.round(x), Math.round(y), Math.round(z));
    return i >= 0 && this.data[i]! >= 0;
  }
  box(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, colFn: ColorSource, isEmissive = false): void {
    const a0 = Math.round(Math.min(x0, x1));
    const a1 = Math.round(Math.max(x0, x1));
    const b0 = Math.round(Math.min(y0, y1));
    const b1 = Math.round(Math.max(y0, y1));
    const c0 = Math.round(Math.min(z0, z1));
    const c1 = Math.round(Math.max(z0, z1));
    for (let x = a0; x <= a1; x++) {
      for (let y = b0; y <= b1; y++) {
        for (let z = c0; z <= c1; z++) {
          const c = typeof colFn === "function" ? colFn(x, y, z) : colFn;
          if (c !== null && c !== undefined) this.set(x, y, z, c, isEmissive);
        }
      }
    }
  }
  buildMeshes(scale: number, solidMat: THREE.Material, glowMat: THREE.Material): THREE.Group {
    const mkBuf = () => ({ pos: [] as number[], norm: [] as number[], col: [] as number[], uv: [] as number[], indices: [] as number[], vCount: 0 });
    const solid = mkBuf();
    const glow = mkBuf();
    const aoTable = [1.0, 0.81, 0.63, 0.45] as const;
    const tmp = new THREE.Color();
    const FACES = [
      { n: [1, 0, 0], u: [0, 1, 0], v: [0, 0, 1], c: [[1, 0, 0], [1, 1, 0], [1, 1, 1], [1, 0, 1]], uvs: [[0, 0], [1, 0], [1, 1], [0, 1]] },
      { n: [-1, 0, 0], u: [0, 1, 0], v: [0, 0, -1], c: [[0, 0, 1], [0, 1, 1], [0, 1, 0], [0, 0, 0]], uvs: [[0, 0], [1, 0], [1, 1], [0, 1]] },
      { n: [0, 1, 0], u: [1, 0, 0], v: [0, 0, 1], c: [[0, 1, 1], [1, 1, 1], [1, 1, 0], [0, 1, 0]], uvs: [[0, 0], [1, 0], [1, 1], [0, 1]] },
      { n: [0, -1, 0], u: [1, 0, 0], v: [0, 0, -1], c: [[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]], uvs: [[0, 0], [1, 0], [1, 1], [0, 1]] },
      { n: [0, 0, 1], u: [1, 0, 0], v: [0, 1, 0], c: [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], uvs: [[0, 0], [1, 0], [1, 1], [0, 1]] },
      { n: [0, 0, -1], u: [-1, 0, 0], v: [0, 1, 0], c: [[1, 0, 0], [0, 0, 0], [0, 1, 0], [1, 1, 0]], uvs: [[0, 0], [1, 0], [1, 1], [0, 1]] },
    ] as const;

    for (let iy = 0; iy < this.sy; iy++) {
      const y = iy + this.minY;
      for (let iz = 0; iz < this.sz; iz++) {
        const z = iz + this.minZ;
        for (let ix = 0; ix < this.sx; ix++) {
          const cell = (iy * this.sz + iz) * this.sx + ix;
          const hex = this.data[cell]!;
          if (hex < 0) continue;
          const isEm = this.emissive[cell] === 1;
          const buf = isEm ? glow : solid;
          const x = ix + this.minX;
          tmp.setHex(hex);
          const microVar = isEm ? 1.0 : 0.965 + hash3(x * 1.3, y * 1.7, z * 1.1) * 0.07;
          for (const f of FACES) {
            const [nx, ny, nz] = f.n;
            if (this.has(x + nx, y + ny, z + nz)) continue;
            const aos: number[] = [];
            for (let k = 0; k < 4; k++) {
              const [cx, cy, cz] = f.c[k]!;
              let ao = 1.0;
              if (!isEm) {
                const du = (cx * 2 - 1) * f.u[0] + (cy * 2 - 1) * f.u[1] + (cz * 2 - 1) * f.u[2];
                const dv = (cx * 2 - 1) * f.v[0] + (cy * 2 - 1) * f.v[1] + (cz * 2 - 1) * f.v[2];
                const s1 = this.has(x + nx + f.u[0] * du, y + ny + f.u[1] * du, z + nz + f.u[2] * du) ? 1 : 0;
                const s2 = this.has(x + nx + f.v[0] * dv, y + ny + f.v[1] * dv, z + nz + f.v[2] * dv) ? 1 : 0;
                const cn = s1 && s2 ? 1 : this.has(x + nx + f.u[0] * du + f.v[0] * dv, y + ny + f.u[1] * du + f.v[1] * dv, z + nz + f.u[2] * du + f.v[2] * dv) ? 1 : 0;
                ao = aoTable[s1 && s2 ? 3 : s1 + s2 + cn]!;
              }
              aos.push(ao);
              buf.pos.push((x + cx) * scale, (y + cy) * scale, (z + cz) * scale);
              buf.norm.push(nx, ny, nz);
              buf.uv.push(f.uvs[k]![0], f.uvs[k]![1]);
              const shade = isEm ? 1.0 : ny > 0 ? 1.05 : ny < 0 ? 0.78 : nx !== 0 ? 0.92 : 0.97;
              const m = ao * shade * microVar;
              buf.col.push(Math.min(1, tmp.r * m), Math.min(1, tmp.g * m), Math.min(1, tmp.b * m));
            }
            const vc = buf.vCount;
            if (aos[0]! + aos[2]! > aos[1]! + aos[3]!) buf.indices.push(vc, vc + 1, vc + 2, vc, vc + 2, vc + 3);
            else buf.indices.push(vc + 1, vc + 2, vc + 3, vc + 1, vc + 3, vc);
            buf.vCount += 4;
          }
        }
      }
    }
    const toMesh = (buf: typeof solid, mat: THREE.Material, shadow: boolean) => {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(buf.pos, 3));
      geo.setAttribute("normal", new THREE.Float32BufferAttribute(buf.norm, 3));
      geo.setAttribute("color", new THREE.Float32BufferAttribute(buf.col, 3));
      geo.setAttribute("uv", new THREE.Float32BufferAttribute(buf.uv, 2));
      geo.setIndex(buf.indices);
      const m = new THREE.Mesh(geo, mat);
      m.castShadow = shadow;
      m.receiveShadow = shadow;
      return m;
    };
    const g = new THREE.Group();
    if (solid.vCount) g.add(toMesh(solid, solidMat, true));
    if (glow.vCount) g.add(toMesh(glow, glowMat, false));
    return g;
  }
}

function makeBevelVoxelMat(): THREE.MeshStandardMaterial {
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.68, metalness: 0.05 });
  mat.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec2 vVoxUv;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvVoxUv = uv;");
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying vec2 vVoxUv;")
      .replace(
        "#include <color_fragment>",
        `#include <color_fragment>
         float vxEdge = min(min(vVoxUv.x, 1.0 - vVoxUv.x), min(vVoxUv.y, 1.0 - vVoxUv.y));
         float seam = smoothstep(0.0, 0.075, vxEdge);
         float bevelRim = smoothstep(0.06, 0.14, vxEdge) * (1.0 - smoothstep(0.14, 0.28, vxEdge));
         diffuseColor.rgb *= (0.91 + 0.09 * seam + 0.055 * bevelRim);`,
      );
  };
  return mat;
}

export async function createVoxelBakedAoEngine(spec: VoxelBakedAoSpec, W: number, H: number): Promise<Opening3DInstance> {
  const SS = W >= 960 ? 1.5 : 1.25;
  const RW = Math.min(1920, Math.round(W * SS));
  const RH = Math.min(1080, Math.round(H * SS));
  const glCanvas = document.createElement("canvas");
  glCanvas.width = W;
  glCanvas.height = H;
  const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(W, H, false);
  renderer.setPixelRatio(1);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;

  const depthTex = new THREE.DepthTexture(RW, RH);
  depthTex.type = THREE.UnsignedIntType;
  const rt = new THREE.WebGLRenderTarget(RW, RH, {
    type: THREE.HalfFloatType,
    minFilter: THREE.LinearFilter,
    magFilter: THREE.LinearFilter,
    depthTexture: depthTex,
  });

  const isSunset = spec.mood !== "day";
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(isSunset ? 0xe0aa92 : 0x9ac7ed);
  scene.fog = new THREE.FogExp2(isSunset ? 0xdaa690 : 0xb5d6f0, 0.0052);
  const camera = new THREE.PerspectiveCamera(32, W / H, 1.0, 240);

  const skyC = document.createElement("canvas");
  skyC.width = 64;
  skyC.height = 256;
  const sctx = skyC.getContext("2d")!;
  const sg = sctx.createLinearGradient(0, 0, 0, 256);
  if (isSunset) {
    sg.addColorStop(0.0, "#273f78");
    sg.addColorStop(0.32, "#6a6494");
    sg.addColorStop(0.58, "#c98682");
    sg.addColorStop(0.78, "#f0b484");
    sg.addColorStop(0.92, "#ffd99c");
    sg.addColorStop(1.0, "#fff0c9");
  } else {
    sg.addColorStop(0.0, "#2f6cb8");
    sg.addColorStop(0.42, "#73b2e6");
    sg.addColorStop(0.72, "#cde2f2");
    sg.addColorStop(0.9, "#fae4c2");
    sg.addColorStop(1.0, "#ffd8a3");
  }
  sctx.fillStyle = sg;
  sctx.fillRect(0, 0, 64, 256);
  const skyTex = new THREE.CanvasTexture(skyC);
  skyTex.colorSpace = THREE.SRGBColorSpace;
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(165, 28, 18), new THREE.MeshBasicMaterial({ map: skyTex, side: THREE.BackSide, fog: false })));

  scene.add(new THREE.HemisphereLight(isSunset ? 0xffebd6 : 0xe0f0ff, 0x6e769c, 1.24));
  const sun = new THREE.DirectionalLight(isSunset ? 0xffd59e : 0xfff0d6, 2.55);
  sun.position.set(28, 40, 22);
  sun.castShadow = true;
  sun.shadow.mapSize.set(W >= 960 ? 4096 : 2048, W >= 960 ? 4096 : 2048);
  sun.shadow.camera.left = -20;
  sun.shadow.camera.right = 20;
  sun.shadow.camera.top = 20;
  sun.shadow.camera.bottom = -20;
  sun.shadow.camera.near = 10;
  sun.shadow.camera.far = 110;
  sun.shadow.bias = -0.00035;
  sun.shadow.normalBias = 0.025;
  scene.add(sun);

  const skyBounce = new THREE.DirectionalLight(0x96beff, 0.58);
  skyBounce.position.set(-24, 16, -20);
  scene.add(skyBounce);

  const SUB = 2;
  const VOX = 0.25;
  const g = new UltraVoxelGrid(-64, 64, -46, 96, -64, 64);
  const solidMat = makeBevelVoxelMat();
  const glowMat = new THREE.MeshBasicMaterial({ vertexColors: true });
  const worldGroup = new THREE.Group();
  const bladeHubs: THREE.Group[] = [];
  const waterDrops: { mesh: THREE.Mesh; x: number; phase: number; spd: number; z: number }[] = [];
  const smokes: { mesh: THREE.Mesh; x0: number; y0: number; z0: number; ph: number }[] = [];
  const airships: { group: THREE.Group; x0: number; y0: number; z0: number }[] = [];
  const petals: { mesh: THREE.Mesh; x0: number; y0: number; z0: number; ph: number; spd: number }[] = [];

  const buildMicroTree = (tx: number, ty: number, tz: number, kind: "cherry" | "maple" | "pine") => {
    const pal =
      kind === "cherry"
        ? { d: 0xb8587d, m: 0xe684a8, h: 0xffbdd4, t: 0xffe0ec, bark: 0x543524, barkHi: 0x69432d }
        : kind === "maple"
          ? { d: 0x99351c, m: 0xd45b26, h: 0xf08c2e, t: 0xffbc47, bark: 0x4f3322, barkHi: 0x63402a }
          : { d: 0x225932, m: 0x358044, h: 0x52a853, t: 0x77c966, bark: 0x593923, barkHi: 0x6e482e };

    if (kind === "pine") {
      for (let y = 0; y < 16; y++) {
        const w = y < 4 ? 1 : 0;
        g.box(tx - w, ty + y, tz - w, tx + w, ty + y, tz + w, (x, yy, z) => ((x + yy + z) % 2 === 0 ? pal.bark : pal.barkHi));
      }
      for (let tier = 0; tier < 5; tier++) {
        const by = ty + 5 + tier * 3;
        const r = 6.2 - tier * 1.05;
        for (let dy = 0; dy <= 3; dy++) {
          const rr = Math.max(0.8, r - dy * 0.95);
          for (let dx = -7; dx <= 7; dx++) {
            for (let dz = -7; dz <= 7; dz++) {
              const d = Math.hypot(dx, dz) + (hash3(tx + dx, by + dy, tz + dz) - 0.5) * 1.1;
              if (d <= rr) g.set(tx + dx, by + dy, tz + dz, dy >= 2 ? pal.t : dy === 1 ? pal.h : d > rr - 1.2 ? pal.m : pal.d);
            }
          }
        }
      }
      g.set(tx, ty + 21, tz, pal.t);
      return;
    }

    for (let y = 0; y < 10; y++) {
      const leanX = y > 4 ? Math.round((y - 4) * 0.25) : 0;
      const w = y < 3 ? 1 : 0;
      g.box(tx + leanX - w, ty + y, tz - w, tx + leanX + w, ty + y, tz + w, (x, yy) => ((x + yy) % 2 === 0 ? pal.bark : pal.barkHi));
    }
    for (const [rx, rz] of [[-2, 0], [2, 0], [0, -2], [0, 2]] as const) g.set(tx + rx, ty, tz + rz, pal.bark);
    for (let b = 0; b < 4; b++) {
      g.set(tx - b, ty + 7 + b, tz + Math.round(b * 0.5), pal.bark);
      g.set(tx + b + 1, ty + 7 + b, tz - Math.round(b * 0.5), pal.bark);
    }
    const blobs: [number, number, number, number][] = [
      [0, 13, 0, 5.6], [-4, 11, 2, 4.2], [4, 11, -2, 4.0],
      [-2, 12, -3, 3.8], [3, 12, 3, 3.6], [0, 16, 0, 3.8], [-3, 15, 1, 2.8], [3, 15, -1, 2.6],
    ];
    for (const [px, py, pz, r] of blobs) {
      for (let dx = -6; dx <= 6; dx++) {
        for (let dy = -4; dy <= 4; dy++) {
          for (let dz = -6; dz <= 6; dz++) {
            const dist = Math.hypot(dx, dy * 1.22, dz);
            const n = (hash3(tx + px + dx, ty + py + dy, tz + pz + dz) - 0.5) * 1.45;
            if (dist <= r + n && !(dist > r - 0.8 && hash3(tx + dx * 3, py + dy, tz + dz * 3) > 0.72)) {
              g.set(tx + px + dx, ty + py + dy, tz + pz + dz, dy >= 2 ? pal.t : dy >= 0 ? pal.h : dy === -1 ? pal.m : pal.d);
            }
          }
        }
      }
    }
    for (let i = 0; i < 18; i++) {
      const fx = tx + Math.round((hash3(tx + i, ty, tz) - 0.5) * 12);
      const fz = tz + Math.round((hash3(tx, ty + i, tz + 7) - 0.5) * 12);
      if (g.has(fx, ty - 1, fz) && !g.has(fx, ty, fz)) g.set(fx, ty - 1, fz, i % 2 === 0 ? pal.h : pal.t);
    }
  };

  for (const mod of spec.modules) {
    const mx = Math.round((mod.x ?? 0) * SUB);
    const my = Math.round((mod.y ?? 0) * SUB);
    const mz = Math.round((mod.z ?? 0) * SUB);

    if (mod.kind === "sky-island") {
      const clampedRad = Math.max(4, Math.min(32, Number.isFinite(Number(mod.radius)) ? Number(mod.radius) : 21));
      const r0 = Math.round(clampedRad * SUB);
      for (let x = -r0 - 4; x <= r0 + 4; x++) {
        for (let z = -r0 - 4; z <= r0 + 4; z++) {
          const dist = Math.hypot(x, z);
          const rad = r0 + Math.sin(x * 0.12) * 3.8 + Math.cos(z * 0.11) * 3.8 + Math.sin((x + z) * 0.22) * 1.4;
          if (dist > rad) continue;
          const depth = Math.max(4, Math.round(Math.pow(1 - dist / rad, 0.82) * 36 + hash3(x * 0.5, 0, z * 0.5) * 3.5));
          for (let y = -depth; y <= 1; y++) {
            if (y === 1) {
              const h = hash3(x, 77, z);
              if (h > 0.945 && dist < rad - 2) g.set(mx + x, my + y, mz + z, h > 0.985 ? 0xffe46b : h > 0.968 ? 0xfff5fa : 0x6ec962);
              continue;
            }
            if (y === 0) {
              const h = hash3(x, y, z);
              g.set(mx + x, my + y, mz + z, h > 0.72 ? 0x72cc62 : h > 0.36 ? 0x5ab352 : 0x4b9e47);
            } else if (y >= -4) {
              const h = hash3(x, y, z);
              g.set(mx + x, my + y, mz + z, y === -1 && dist > rad - 2.2 && h > 0.45 ? 0x4ca14a : h > 0.45 ? 0x946745 : 0x7d5336);
            } else {
              const band = ((y + 60) >> 2) % 3;
              g.set(mx + x, my + y, mz + z, y < -24 ? 0x67758f : band === 0 ? 0x8e9bb0 : band === 1 ? 0x7c889e : 0x6e7a90);
            }
          }
          if (dist > rad - 2.0 && hash3(x, 19, z) > 0.8) {
            const vl = 5 + Math.floor(hash3(x, 23, z) * 11);
            for (let vy = -1; vy >= -vl; vy--) g.set(mx + x, my + vy, mz + z, vy % 2 === 0 ? 0x3f944a : 0x57b058);
          }
        }
      }
      for (let x = -36; x <= 12; x++) {
        for (let z = -38; z <= 2; z++) {
          const d = Math.hypot((x + 12) * 0.85, (z + 18) * 1.0);
          if (d > 24.4) continue;
          for (let y = 1; y <= 10; y++) {
            if (y === 10) {
              const isRim = d > 22.8;
              g.set(mx + x, my + y, mz + z, isRim ? ((x + z) % 2 === 0 ? 0xb4bccb : 0x9ea7b8) : hash3(x, y, z) > 0.5 ? 0x68bf5b : 0x55ab4e);
            } else {
              const course = ((y >> 1) + ((x + z) >> 2)) % 2;
              g.set(mx + x, my + y, mz + z, course === 0 ? 0x8690a3 : 0x727c8f);
            }
          }
        }
      }
      for (let s = 0; s < 10; s++) {
        const sz = mz + 3 + (9 - s);
        g.box(mx - 6, my + s + 1, sz, mx + 2, my + s + 1, sz, (x) => (x === mx - 6 || x === mx + 2 ? 0x8c96a8 : (x + s) % 2 === 0 ? 0xc2c9d6 : 0xb1b9c7));
        g.set(mx - 6, my + s + 2, sz, 0x9ea7b8);
        g.set(mx + 2, my + s + 2, sz, 0x9ea7b8);
      }
      for (let z = -4; z <= 18; z++) for (let x = -5; x <= 1; x++) if (g.has(mx + x, my, mz + z) && (x + z) % 3 !== 0) g.set(mx + x, my, mz + z, (x * 3 + z) % 2 === 0 ? 0xb8bfcc : 0xa3abb8);
      for (let x = -22; x <= 16; x++) for (let z = 14; z <= 18; z++) if (g.has(mx + x, my, mz + z) && (x + z * 2) % 3 !== 0) g.set(mx + x, my, mz + z, (x + z) % 2 === 0 ? 0xb8bfcc : 0xa3abb8);
    } else if (mod.kind === "river-waterfall") {
      const rx = Math.round((mod.x ?? 6) * SUB);
      for (let z = -16; z <= 42; z++) {
        const cx = rx + Math.round(Math.sin(z * 0.08) * 3.8);
        for (let dx = -5; dx <= 5; dx++) {
          if (Math.hypot(cx + dx, z) > 42) continue;
          const absD = Math.abs(dx);
          if (absD === 5) {
            if (g.has(cx + dx, 0, z)) g.set(cx + dx, 0, z, z % 2 === 0 ? 0x7e8899 : 0x5c9c56);
          } else {
            g.del(cx + dx, 1, z);
            g.del(cx + dx, 0, z);
            g.del(cx + dx, -1, z);
            const isFoam = absD === 4 || z >= 39 || (cx + dx + z * 2) % 7 === 0;
            g.set(cx + dx, -2, z, isFoam ? 0xa3e8ff : absD <= 2 ? 0x2698d4 : 0x3eb8ed);
            g.set(cx + dx, -3, z, 0x1b6d9e);
          }
        }
      }
      for (let x = rx - 8; x <= rx + 10; x++) {
        const arch = Math.round(Math.cos(((x - rx - 1.0) / 10.2) * Math.PI * 0.5) * 4.2);
        for (let z = 12; z <= 20; z++) {
          g.set(x, arch, z, x % 2 === 0 ? 0x8f623e : 0x7a5131);
          if (arch > 0) g.set(x, arch - 1, z, 0x5c3c24);
        }
        g.set(x, arch + 1, 12, 0xc73e34);
        g.set(x, arch + 2, 12, 0xd94b3f);
        g.set(x, arch + 1, 20, 0xc73e34);
        g.set(x, arch + 2, 20, 0xd94b3f);
        if (x === rx - 7 || x === rx + 1 || x === rx + 9) {
          g.box(x, arch + 1, 12, x, arch + 3, 12, 0xc73e34);
          g.set(x, arch + 4, 12, 0xf2c968);
          g.box(x, arch + 1, 20, x, arch + 3, 20, 0xc73e34);
          g.set(x, arch + 4, 20, 0xf2c968);
        }
      }
      const dropGeo = new THREE.BoxGeometry(0.24, 0.34, 0.24);
      const dA = new THREE.MeshStandardMaterial({ color: 0x4cc7ff, roughness: 0.2 });
      const dB = new THREE.MeshBasicMaterial({ color: 0xe8fbff });
      for (let i = 0; i < 110; i++) {
        const m = new THREE.Mesh(dropGeo, i % 3 === 0 ? dB : dA);
        worldGroup.add(m);
        waterDrops.push({ mesh: m, x: (rx - 3.2 + (i % 9) * 0.82) * VOX, phase: (i / 110) * 14, spd: 5.5 + (i % 5) * 0.65, z: 41.2 * VOX + (i % 3) * 0.14 });
      }
    } else if (mod.kind === "citadel-keep") {
      g.box(mx - 12, my, mz - 10, mx + 12, my + 24, mz + 10, (x, y, z) => {
        if (x !== mx - 12 && x !== mx + 12 && z !== mz - 10 && z !== mz + 10 && y !== my + 24) return null;
        if ((x === mx - 12 || x === mx + 12) && (z === mz - 10 || z === mz + 10)) return y % 2 === 0 ? 0xa3acb8 : 0x8a93a3;
        return hash3(x, y, z) > 0.6 ? 0xe3e7ee : 0xcfd5e0;
      });
      for (let x = mx - 12; x <= mx + 12; x += 3) {
        g.box(x, my + 25, mz - 10, x + 1, my + 26, mz - 10, 0xd8dee8);
        g.box(x, my + 25, mz + 10, x + 1, my + 26, mz + 10, 0xd8dee8);
      }
      for (const wx of [mx - 7, mx, mx + 7]) g.box(wx - 1, my + 12, mz + 10, wx + 1, my + 17, mz + 10, 0xffe896, true);
      g.box(mx - 2, my, mz + 10, mx + 2, my + 8, mz + 10, 0x543521);
      g.box(mx - 15, my, mz - 13, mx - 4, my + 38, mz - 2, (x, y, z) => (x === mx - 15 || x === mx - 4 || z === mz - 13 || z === mz - 2 || y === my + 38 ? (hash3(x, y, z) > 0.5 ? 0xe6eaf0 : 0xd2d8e2) : null));
      g.box(mx - 11, my + 28, mz - 2, mx - 8, my + 33, mz - 2, 0xffe896, true);
      for (let ry = 0; ry < 14; ry++) {
        const sh = Math.floor(ry * 0.45);
        g.box(mx - 16 + sh, my + 39 + ry, mz - 14 + sh, mx - 3 - sh, my + 39 + ry, mz - 1 - sh, (x, y, z) => ((x + y + z) % 2 === 0 ? 0xc43f37 : 0xdb5344));
      }
    } else if (mod.kind === "torii-shrine") {
      for (const px of [-9, 9]) {
        g.box(mx + px - 1, my, mz + 8, mx + px + 1, my + 2, mz + 10, 0x363945);
        g.box(mx + px - 1, my + 3, mz + 8, mx + px + 1, my + 18, mz + 10, (_x, y) => (y % 4 === 0 ? 0xb8322a : 0xd44035));
      }
      g.box(mx - 13, my + 14, mz + 8, mx + 13, my + 15, mz + 10, 0xcc3930);
      for (let dx = -15; dx <= 15; dx++) {
        const curve = Math.abs(dx) > 10 ? Math.floor((Math.abs(dx) - 9) * 0.5) : 0;
        g.box(mx + dx, my + 18 + curve, mz + 7, mx + dx, my + 19 + curve, mz + 11, 0xd94436);
        g.box(mx + dx, my + 20 + curve, mz + 7, mx + dx, my + 20 + curve, mz + 11, 0x262936);
      }
      g.box(mx - 2, my + 15, mz + 8, mx + 2, my + 18, mz + 10, 0x262936);
      g.box(mx - 1, my + 16, mz + 10, mx + 1, my + 17, mz + 10, 0xffdf78, true);

      g.box(mx - 11, my, mz - 11, mx + 11, my + 2, mz + 3, (x, _y, z) => ((x + z) % 2 === 0 ? 0x8c95a6 : 0x778091));
      g.box(mx - 3, my, mz + 4, mx + 3, my + 1, mz + 5, 0xb8c0ce);
      g.box(mx - 9, my + 3, mz - 9, mx + 9, my + 13, mz + 1, (x, y, z) => {
        if (x !== mx - 9 && x !== mx + 9 && z !== mz - 9 && z !== mz + 1) return null;
        if (x === mx - 9 || x === mx + 9 || y === my + 3 || y === my + 13 || (x - mx) % 6 === 0) return 0xc43b31;
        return 0xf5ebd6;
      });
      g.box(mx - 5, my + 4, mz + 1, mx + 5, my + 11, mz + 1, (x, y) => ((x - mx) % 2 === 0 || (y - my) % 3 === 0 ? 0x5c3622 : 0xffe48a), false);
      for (let x = mx - 4; x <= mx + 4; x++) for (let y = my + 5; y <= my + 10; y++) if ((x - mx) % 2 !== 0 && (y - my) % 3 !== 0) g.set(x, y, mz + 1, 0xffe896, true);
      for (let ry = 0; ry <= 8; ry++) {
        const shrink = ry;
        const flare = ry === 0 ? 2 : ry === 1 ? 1 : 0;
        g.box(
          mx - 12 - flare + shrink, my + 13 + ry, mz - 12 - flare + shrink,
          mx + 12 + flare - shrink, my + 13 + ry, mz + 4 + flare - shrink,
          (x, _y, z) => (ry === 8 ? 0xf2c968 : (x + z) % 2 === 0 ? 0x2a364d : 0x3b4b69),
        );
      }
      const shLight = new THREE.PointLight(0xffbe5c, 22, 12, 1.6);
      shLight.position.set(mx * VOX, (my + 8) * VOX, (mz + 4) * VOX);
      worldGroup.add(shLight);
    } else if (mod.kind === "timber-forge") {
      g.box(mx - 10, my, mz - 8, mx + 10, my + 15, mz + 8, (x, y, z) => {
        if (x !== mx - 10 && x !== mx + 10 && z !== mz - 8 && z !== mz + 8) return null;
        if (y <= my + 3) return (x + y + z) % 2 === 0 ? 0x828b9c : 0x6c7585;
        const isBeam = x === mx - 10 || x === mx + 10 || x === mx || x === mx - 5 || x === mx + 5 || y === my + 4 || y === my + 9 || y === my + 15;
        return isBeam ? 0x543622 : 0xf2e6d0;
      });
      for (let ry = 0; ry <= 10; ry++) {
        const lx = mx - 12 + ry;
        const rx2 = mx + 12 - ry;
        g.box(lx, my + 15 + ry, mz - 10, rx2, my + 15 + ry, mz + 10, (x, _y, z) => {
          if (ry === 10) return 0x8f3524;
          if (x <= lx + 1 || x >= rx2 - 1) return (z + ry) % 2 === 0 ? 0xc95436 : 0xde6a47;
          if (z === mz - 8 || z === mz + 8) return 0xede0c8;
          return null;
        });
      }
      g.box(mx - 8, my, mz + 8, mx - 2, my + 6, mz + 8, (x, y) => (x === mx - 8 || x === mx - 2 || y === my + 6 ? 0x6b3a30 : 0xffaa33), false);
      g.box(mx - 7, my + 1, mz + 8, mx - 3, my + 5, mz + 8, 0xffbe42, true);
      g.box(mx - 7, my, mz + 9, mx - 3, my, mz + 10, 0x5c6473);
      g.box(mx + 2, my + 10, mz + 8, mx + 7, my + 14, mz + 8, 0x4a2f1d);
      g.box(mx + 3, my + 11, mz + 8, mx + 6, my + 13, mz + 8, 0xffea9c, true);
      g.box(mx + 3, my, mz + 8, mx + 6, my + 7, mz + 8, 0x633e26);
      g.box(mx - 10, my + 6, mz - 2, mx - 6, my + 31, mz + 2, (x, y, z) => (y >= my + 30 ? 0x8c95a6 : (x + y + z) % 2 === 0 ? 0x8f4d40 : 0x733c32));
      g.box(mx + 8, my, mz + 9, mx + 10, my + 3, mz + 11, (_x, y) => (y === my + 1 || y === my + 3 ? 0x3b3d47 : 0x855836));
      const smMat = new THREE.MeshStandardMaterial({ color: 0xf7f2ee, transparent: true, opacity: 0.62, roughness: 0.95 });
      for (let i = 0; i < 8; i++) {
        const s = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.42, 0.46), smMat);
        worldGroup.add(s);
        smokes.push({ mesh: s, x0: mx - 8, y0: my + 32, z0: mz, ph: i / 8 });
      }
      const fl = new THREE.PointLight(0xff9b38, 22, 13, 1.5);
      fl.position.set((mx - 5) * VOX, (my + 4) * VOX, (mz + 10.5) * VOX);
      worldGroup.add(fl);
    } else if (mod.kind === "windmill") {
      for (let y = 0; y <= 34; y++) {
        const sh = y > 24 ? 2 : y > 12 ? 1 : 0;
        const r = 7 - sh;
        g.box(mx - r, my + y, mz - r, mx + r, my + y, mz + r, (x, yy, z) => {
          const dx = Math.abs(x - mx);
          const dz = Math.abs(z - mz);
          if (dx + dz > r * 1.48) return null;
          if (dx < r && dz < r && dx + dz < r * 1.35) return null;
          if (yy <= 10) return (x + yy + z) % 2 === 0 ? 0x8891a3 : 0x727b8c;
          if (yy === 11 || yy === 23 || yy === 34) return 0x5c3c24;
          return 0xf2e8d4;
        });
      }
      for (let ry = 0; ry <= 9; ry++) {
        const r = Math.max(0, 7 - Math.floor(ry * 0.72));
        g.box(mx - r, my + 35 + ry, mz - r, mx + r, my + 35 + ry, mz + r, (x, _y, z) =>
          Math.abs(x - mx) + Math.abs(z - mz) <= r * 1.45 ? ((x + z + ry) % 2 === 0 ? 0x3b628f : 0x4e7ab0) : null,
        );
      }
      g.box(mx - 1, my + 16, mz + 6, mx + 1, my + 20, mz + 6, 0xffe896, true);
      g.box(mx - 1, my + 2, mz + 7, mx + 1, my + 8, mz + 7, 0x5c3a22);
      const hub = new THREE.Group();
      hub.position.set(mx * VOX, (my + 29) * VOX, (mz + 7.2) * VOX);
      const sMat = new THREE.MeshStandardMaterial({ color: 0xfaf2e4, roughness: 0.65 });
      const aMat = new THREE.MeshStandardMaterial({ color: 0x5c3a22, roughness: 0.78 });
      hub.add(new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.6, 0.7), aMat));
      for (let b = 0; b < 4; b++) {
        const ag = new THREE.Group();
        ag.rotation.z = (b / 4) * Math.PI * 2;
        const arm = new THREE.Mesh(new THREE.BoxGeometry(0.2, 4.6, 0.18), aMat);
        arm.position.y = 2.3;
        arm.castShadow = true;
        ag.add(arm);
        for (let s = 0; s < 7; s++) {
          const sl = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.36, 0.08), sMat);
          sl.position.set(0.55, 1.0 + s * 0.52, 0.08);
          sl.castShadow = true;
          ag.add(sl);
        }
        hub.add(ag);
      }
      worldGroup.add(hub);
      bladeHubs.push(hub);
    } else if (mod.kind === "cherry-blossom") buildMicroTree(mx, my, mz, "cherry");
    else if (mod.kind === "autumn-maple") buildMicroTree(mx, my, mz, "maple");
    else if (mod.kind === "emerald-pine") buildMicroTree(mx, my, mz, "pine");
    else if (mod.kind === "lantern-post") {
      g.box(mx - 1, my, mz - 1, mx + 1, my + 1, mz + 1, 0x7d8696);
      g.box(mx, my + 2, mz, mx, my + 7, mz, 0x4a3426);
      g.box(mx - 1, my + 8, mz - 1, mx + 1, my + 9, mz + 1, 0xffee9c, true);
      g.box(mx - 2, my + 10, mz - 2, mx + 2, my + 10, mz + 2, 0x363945);
      g.set(mx, my + 11, mz, 0x363945);
      const lp = new THREE.PointLight(0xffcb70, 9, 8, 1.6);
      lp.position.set(mx * VOX, (my + 9) * VOX, mz * VOX);
      worldGroup.add(lp);
    } else if (mod.kind === "voxel-airship") {
      const ag = new UltraVoxelGrid(-14, 14, -8, 24, -22, 22);
      for (let z = -15; z <= 15; z++) {
        const taper = Math.max(0, Math.round((Math.abs(z) / 16) ** 1.7 * 4.8));
        const hw = Math.max(1, 5 - taper);
        for (let y = 0; y <= 4; y++) {
          const w = Math.max(1, hw - (y === 0 ? 1 : 0));
          for (let x = -w; x <= w; x++) {
            if (Math.abs(x) === w || y === 0 || y === 4 || Math.abs(z) >= 14) {
              const isWin = y === 2 && Math.abs(z) % 4 === 0 && Math.abs(x) === w;
              const col = y === 4 ? 0xebbf59 : isWin ? 0xffe896 : (x + z) % 2 === 0 ? 0x7a4e2e : 0x664024;
              ag.set(x, y, z, col, isWin);
            }
          }
        }
      }
      for (const sx of [-4, 4]) for (const sz of [-7, 7]) ag.box(sx, 5, sz, sx, 11, sz, 0x5c3a22);
      for (let z = -19; z <= 19; z++) {
        const nz = z / 19;
        const rad = Math.sqrt(Math.max(0, 1 - nz * nz));
        const rx2 = Math.round(rad * 7.5);
        const ry2 = Math.round(rad * 6.0);
        for (let x = -rx2; x <= rx2; x++) {
          for (let y = -ry2; y <= ry2; y++) {
            if ((x / (rx2 + 0.4)) ** 2 + (y / (ry2 + 0.4)) ** 2 <= 1.0) {
              const isBand = Math.abs(y) <= 1 || Math.abs(z) === 8;
              ag.set(x, 15 + y, z, isBand ? 0xc94238 : z % 4 === 0 ? 0xe6dac5 : 0xf7efe0);
            }
          }
        }
      }
      ag.box(0, 15, -21, 0, 21, -15, 0xc94238);
      ag.box(-8, 15, -20, 8, 15, -16, 0xc94238);
      const shipGroup = ag.buildMeshes(VOX * 0.85, solidMat, glowMat);
      shipGroup.rotation.y = mod.rotY ?? 0.45;
      scene.add(shipGroup);
      airships.push({ group: shipGroup, x0: mx * VOX, y0: my * VOX, z0: mz * VOX });
    }
  }

  worldGroup.add(g.buildMeshes(VOX, solidMat, glowMat));
  scene.add(worldGroup);

  const petalGeo = new THREE.BoxGeometry(0.14, 0.06, 0.14);
  const petalMat = new THREE.MeshBasicMaterial({ color: 0xffd1e2 });
  for (let i = 0; i < 42; i++) {
    const pm = new THREE.Mesh(petalGeo, petalMat);
    scene.add(pm);
    petals.push({ mesh: pm, x0: ((i * 3.7) % 18) - 9, y0: 2 + (i % 7) * 1.1, z0: ((i * 4.3) % 16) - 8, ph: i * 0.9, spd: 0.7 + (i % 4) * 0.25 });
  }

  const clouds: { group: THREE.Group; x0: number; ph: number }[] = [];
  const cloudMat = new THREE.MeshStandardMaterial({ color: 0xfff7f2, roughness: 0.85 });
  for (const [cx, cy, cz, cs] of [[-26, -4, -16, 1.15], [25, -3, -18, 1.05], [-20, 14, -32, 1.35], [24, 10, 16, 0.95], [-18, -10, 20, 1.15], [19, -9, 22, 1.0]] as const) {
    const cg = new THREE.Group();
    for (const [bx, by, bz, bw, bh, bd] of [[0, 0, 0, 6.5, 1.6, 4.0], [-1.8, 0.9, 0, 3.4, 1.5, 2.8], [1.9, 0.7, 0.6, 3.0, 1.3, 2.5], [0.4, 1.4, -0.3, 2.4, 1.0, 2.0]] as const) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(bw, bh, bd), cloudMat);
      m.position.set(bx, by, bz);
      m.castShadow = true;
      cg.add(m);
    }
    cg.position.set(cx, cy, cz);
    cg.scale.setScalar(cs);
    scene.add(cg);
    clouds.push({ group: cg, x0: cx, ph: cx * 0.3 });
  }

  const postScene = new THREE.Scene();
  const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const postMat = new THREE.ShaderMaterial({
    toneMapped: true,
    uniforms: {
      tColor: { value: rt.texture },
      tDepth: { value: depthTex },
      uRes: { value: new THREE.Vector2(RW, RH) },
      uNear: { value: camera.near },
      uFar: { value: camera.far },
      uFocusDist: { value: 26.0 },
    },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
    fragmentShader: `
      uniform sampler2D tColor; uniform sampler2D tDepth; uniform vec2 uRes; uniform float uNear; uniform float uFar; uniform float uFocusDist;
      varying vec2 vUv;
      float linD(vec2 uv) { float z = texture2D(tDepth, uv).r * 2.0 - 1.0; return (2.0 * uNear * uFar) / (uFar + uNear - z * (uFar - uNear)); }
      void main() {
        vec2 texel = 1.0 / uRes;
        float d = linD(vUv);
        float isSky = step(105.0, d);
        float coc = clamp((abs(d - uFocusDist) - 11.5) / 18.0, 0.0, 1.0);
        float rad = mix(coc * 1.9, 0.0, isSky);
        vec3 col = texture2D(tColor, vUv).rgb;
        if (rad > 0.25) {
          vec2 taps[8];
          taps[0]=vec2(0.5,0); taps[1]=vec2(-0.5,0); taps[2]=vec2(0,0.5); taps[3]=vec2(0,-0.5);
          taps[4]=vec2(0.7,0.7); taps[5]=vec2(-0.7,0.7); taps[6]=vec2(0.7,-0.7); taps[7]=vec2(-0.7,-0.7);
          vec3 acc = col * 1.6; float ws = 1.6;
          for (int i = 0; i < 8; i++) { acc += texture2D(tColor, clamp(vUv + taps[i] * texel * rad * 1.8, 0.002, 0.998)).rgb; ws += 1.0; }
          col = acc / ws;
        } else if (isSky < 0.5) {
          vec3 n = texture2D(tColor, vUv + vec2(0.0, texel.y)).rgb;
          vec3 s = texture2D(tColor, vUv - vec2(0.0, texel.y)).rgb;
          vec3 e = texture2D(tColor, vUv + vec2(texel.x, 0.0)).rgb;
          vec3 w = texture2D(tColor, vUv - vec2(texel.x, 0.0)).rgb;
          vec3 blur = (n + s + e + w) * 0.25;
          col = max(col + (col - blur) * 0.32, vec3(0.0));
        }
        vec3 bl = vec3(0.0);
        for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
          vec3 sp = texture2D(tColor, clamp(vUv + vec2(float(x), float(y)) * texel * 4.2, 0.002, 0.998)).rgb;
          bl += max(sp - 0.84, 0.0);
        }
        col += (bl / 25.0) * vec3(1.22, 0.96, 0.65) * 0.95;
        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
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
      worldGroup.position.y = Math.sin(t * 0.8) * 0.24;
      for (const h of bladeHubs) h.rotation.z = -t * 1.45;
      for (const a of airships) a.group.position.set(a.x0 + Math.sin(t * 0.5) * 0.8, a.y0 + Math.sin(t * 1.3) * 0.45, a.z0);
      for (const d of waterDrops) {
        const p = (t * d.spd + d.phase) % 13;
        d.mesh.position.set(d.x + Math.sin(p * 0.7) * 0.06, -0.35 - p, d.z + Math.min(1.2, p * 0.14));
        d.mesh.scale.setScalar(p > 10 ? Math.max(0.25, 1 - (p - 10) / 3) : 1.0);
      }
      for (const s of smokes) {
        const p = (t * 0.22 + s.ph) % 1;
        s.mesh.position.set(
          (s.x0 + p * 4.5 + Math.sin(p * 6.0 + s.ph * 8) * 1.4) * VOX,
          (s.y0 + p * 12.5) * VOX,
          (s.z0 + p * 2.2 + Math.cos(p * 5.0 + s.ph * 6) * 1.1) * VOX,
        );
        s.mesh.scale.setScalar(0.35 + Math.sin(p * Math.PI) * 0.95);
      }
      for (const pm of petals) {
        pm.mesh.position.set(pm.x0 + Math.sin(t * 0.9 + pm.ph) * 1.6 + t * 0.35, pm.y0 - ((t * pm.spd + pm.ph) % 5.5) + 2.5, pm.z0 + Math.cos(t * 0.7 + pm.ph) * 1.2);
        pm.mesh.rotation.set(t * 2.1 + pm.ph, t * 1.5, t * 1.8);
      }
      for (const cg of clouds) cg.group.position.x = cg.x0 + Math.sin(t * 0.22 + cg.ph) * 2.8;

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
        shot.t0 === 0 ? 1 - smoothstep(0, 0.7, localT) : (1 - smoothstep(0, 0.28, localT)) * 0.45,
        shot.t1 >= totalDuration - 0.01 ? smoothstep(shot.dur - 0.7, shot.dur, localT) : smoothstep(shot.dur - 0.28, shot.dur, localT) * 0.45,
      );
      const subAlpha = shot.subtitle ? smoothstep(0.45, 1.1, localT) * (1 - smoothstep(shot.dur - 0.75, shot.dur - 0.2, localT)) : 0;
      const titleProg = shot.showTitle ? clamp01((localT - 0.4) / 1.4) : 0;
      const titleAlpha = shot.showTitle ? smoothstep(0.35, 1.2, localT) * (1 - smoothstep(shot.dur - 0.7, shot.dur, localT)) : 0;

      drawLetterbox(outCtx, W, H);
      drawSubtitle(outCtx, W, H, shot.subtitle || "", subAlpha, "classic");
      drawTitleCard(outCtx, W, H, {
        tag: spec.tag || "ULTRA-HD MICRO-VOXEL DIORAMA",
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
