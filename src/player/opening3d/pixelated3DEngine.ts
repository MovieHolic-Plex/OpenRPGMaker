// PRO Engine 4: RenderPixelatedPass 3D Pro (t3ssel8r Texel Snapping + Declarative Exploration Prefabs)
import * as THREE from "three";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPixelatedPass } from "three/examples/jsm/postprocessing/RenderPixelatedPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import type { Pixelated3DSpec } from "@/project/openingEngineCatalog";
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

function makeToonGrad(steps = 4): THREE.DataTexture {
  const d = new Uint8Array(steps * 4);
  for (let i = 0; i < steps; i++) {
    const v = Math.round(82 + (i / (steps - 1)) * 173);
    d[i * 4] = v;
    d[i * 4 + 1] = v;
    d[i * 4 + 2] = v;
    d[i * 4 + 3] = 255;
  }
  const t = new THREE.DataTexture(d, steps, 1, THREE.RGBAFormat);
  t.minFilter = THREE.NearestFilter;
  t.magFilter = THREE.NearestFilter;
  t.needsUpdate = true;
  return t;
}

function makePixTex(
  w: number,
  h: number,
  fn: (ctx: CanvasRenderingContext2D, w: number, h: number) => void,
  rep: [number, number] = [1, 1],
): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const ctx = c.getContext("2d")!;
  ctx.imageSmoothingEnabled = false;
  fn(ctx, w, h);
  const t = new THREE.CanvasTexture(c);
  t.minFilter = THREE.NearestFilter;
  t.magFilter = THREE.NearestFilter;
  t.generateMipmaps = false;
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rep[0], rep[1]);
  return t;
}

export async function createPixelated3DEngine(spec: Pixelated3DSpec, W: number, H: number): Promise<Opening3DInstance> {
  const glCanvas = document.createElement("canvas");
  glCanvas.width = W;
  glCanvas.height = H;
  const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: false, preserveDrawingBuffer: true });
  renderer.setSize(W, H, false);
  renderer.setPixelRatio(1);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.BasicShadowMap;

  const isDay = spec.mood === "day" || spec.mood === "golden-hour";
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(isDay ? 0x629ad4 : 0x1c2847);
  scene.fog = new THREE.FogExp2(isDay ? 0x9ac4e8 : 0x2a395e, isDay ? 0.0075 : 0.0105);
  const camera = new THREE.PerspectiveCamera(41, W / H, 0.5, 190);

  const skyTex = makePixTex(32, 128, (ctx, w, h) => {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    if (isDay) {
      g.addColorStop(0.0, "#2c68b8");
      g.addColorStop(0.38, "#6aa8e0");
      g.addColorStop(0.68, "#b8daf2");
      g.addColorStop(0.88, "#fce4bf");
      g.addColorStop(1.0, "#ffd49c");
    } else {
      g.addColorStop(0.0, "#101a38");
      g.addColorStop(0.34, "#233663");
      g.addColorStop(0.6, "#5c527a");
      g.addColorStop(0.8, "#c27478");
      g.addColorStop(1.0, "#ffd194");
    }
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
  });
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(135, 22, 14), new THREE.MeshBasicMaterial({ map: skyTex, side: THREE.BackSide, fog: false })));

  scene.add(new THREE.HemisphereLight(isDay ? 0xd9ecff : 0xaac0f0, 0x2b3e57, isDay ? 1.25 : 1.05));
  const sun = new THREE.DirectionalLight(isDay ? 0xfff0d4 : 0xffbe88, isDay ? 2.15 : 1.85);
  sun.position.set(24, 28, -22);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  scene.add(sun);

  const grad4 = makeToonGrad(4);
  const toon = (opts: THREE.MeshToonMaterialParameters) => new THREE.MeshToonMaterial({ gradientMap: grad4, ...opts });

  const cliffTex = makePixTex(32, 32, (ctx) => {
    ctx.fillStyle = "#5a687a";
    ctx.fillRect(0, 0, 32, 32);
    for (let y = 0; y < 32; y += 8) {
      ctx.fillStyle = y % 16 === 0 ? "#6e7e94" : "#4b586b";
      ctx.fillRect(0, y, 32, 6);
      ctx.fillStyle = "#364152";
      ctx.fillRect(0, y + 6, 32, 2);
      for (let x = y % 16 === 0 ? 0 : 8; x < 32; x += 16) ctx.fillRect(x, y, 2, 8);
    }
  }, [4, 2]);
  const grassTex = makePixTex(32, 32, (ctx) => {
    ctx.fillStyle = "#488f5e";
    ctx.fillRect(0, 0, 32, 32);
    ctx.fillStyle = "#62b06f";
    for (let i = 0; i < 24; i++) ctx.fillRect((i * 11) % 30, (i * 7) % 30, 2, 2);
    ctx.fillStyle = "#35734d";
    for (let i = 0; i < 18; i++) ctx.fillRect((i * 13 + 3) % 30, (i * 9 + 2) % 30, 2, 1);
  }, [3, 3]);
  const brickCream = makePixTex(32, 16, (ctx) => {
    ctx.fillStyle = "#f0e7d5";
    ctx.fillRect(0, 0, 32, 16);
    ctx.fillStyle = "#d4c8b2";
    ctx.fillRect(0, 7, 32, 1);
    ctx.fillRect(0, 15, 32, 1);
    ctx.fillRect(8, 0, 1, 8);
    ctx.fillRect(24, 0, 1, 8);
  }, [4, 1]);
  const brickRed = makePixTex(32, 16, (ctx) => {
    ctx.fillStyle = "#c9483a";
    ctx.fillRect(0, 0, 32, 16);
    ctx.fillStyle = "#9e3127";
    ctx.fillRect(0, 7, 32, 1);
    ctx.fillRect(0, 15, 32, 1);
    ctx.fillRect(8, 0, 1, 8);
    ctx.fillRect(24, 0, 1, 8);
  }, [4, 1]);
  const roofSlate = makePixTex(16, 16, (ctx) => {
    ctx.fillStyle = "#3c587a";
    ctx.fillRect(0, 0, 16, 16);
    ctx.fillStyle = "#52749e";
    ctx.fillRect(1, 1, 6, 5);
    ctx.fillRect(9, 9, 6, 5);
    ctx.fillStyle = "#293d57";
    ctx.fillRect(0, 7, 16, 1);
    ctx.fillRect(0, 15, 16, 1);
  }, [3, 3]);
  const roofTerr = makePixTex(16, 16, (ctx) => {
    ctx.fillStyle = "#b0503c";
    ctx.fillRect(0, 0, 16, 16);
    ctx.fillStyle = "#cc644d";
    ctx.fillRect(1, 1, 6, 5);
    ctx.fillRect(9, 9, 6, 5);
    ctx.fillStyle = "#7d3426";
    ctx.fillRect(0, 7, 16, 1);
    ctx.fillRect(0, 15, 16, 1);
  }, [3, 3]);
  const plasterTex = makePixTex(16, 16, (ctx) => {
    ctx.fillStyle = "#ede0cc";
    ctx.fillRect(0, 0, 16, 16);
    ctx.fillStyle = "#5e402a";
    ctx.fillRect(0, 0, 2, 16);
    ctx.fillRect(14, 0, 2, 16);
    ctx.fillRect(0, 0, 16, 2);
    ctx.fillRect(0, 14, 16, 2);
  }, [2, 1]);
  const woodTex = makePixTex(16, 16, (ctx) => {
    ctx.fillStyle = "#785337";
    ctx.fillRect(0, 0, 16, 16);
    ctx.fillStyle = "#916746";
    ctx.fillRect(0, 1, 16, 3);
    ctx.fillRect(0, 9, 16, 3);
    ctx.fillStyle = "#523722";
    ctx.fillRect(0, 7, 16, 1);
    ctx.fillRect(0, 15, 16, 1);
  }, [2, 4]);
  const seaTex = makePixTex(32, 32, (ctx) => {
    ctx.fillStyle = isDay ? "#266e9e" : "#224d73";
    ctx.fillRect(0, 0, 32, 32);
    ctx.fillStyle = isDay ? "#3a89bd" : "#306891";
    ctx.fillRect(2, 6, 10, 2);
    ctx.fillRect(16, 18, 12, 2);
    ctx.fillRect(6, 26, 9, 2);
    ctx.fillStyle = "#b5e6ff";
    ctx.fillRect(4, 12, 5, 1);
    ctx.fillRect(20, 24, 4, 1);
  }, [16, 16]);
  const winMat = new THREE.MeshBasicMaterial({ color: 0xffe48f });

  const oceanGeo = new THREE.PlaneGeometry(180, 180, 44, 44);
  oceanGeo.rotateX(-Math.PI / 2);
  const oceanPos = oceanGeo.attributes.position as THREE.BufferAttribute;
  const oceanBaseY = new Float32Array(oceanPos.count);
  for (let i = 0; i < oceanPos.count; i++) oceanBaseY[i] = oceanPos.getY(i);
  const ocean = new THREE.Mesh(oceanGeo, toon({ map: seaTex }));
  ocean.receiveShadow = true;
  scene.add(ocean);

  const beamMat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
    vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV; void main(){ vUv=uv; vec4 mv=modelViewMatrix*vec4(position,1.0); vN=normalize(normalMatrix*normal); vV=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }`,
    fragmentShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV; void main(){ float lf=smoothstep(0.06,0.56,vUv.y)*smoothstep(1.0,0.88,vUv.y); float ef=pow(abs(dot(normalize(vN),normalize(vV))),1.35); gl_FragColor=vec4(1.0,0.90,0.60,lf*ef*0.34); }`,
  });

  const beams: THREE.Group[] = [];
  const boats: THREE.Group[] = [];
  const airships: { group: THREE.Group; from: [number, number, number]; to: [number, number, number]; prop: THREE.Mesh }[] = [];
  const foams: THREE.Mesh[] = [];
  const skyLanterns: { obj: THREE.Object3D; ang: number; rad: number; y0: number; spd: number; x0: number; z0: number }[] = [];
  const crystals: THREE.Mesh[] = [];
  const grasses: THREE.Group[] = [];

  for (const mod of spec.modules) {
    const x = mod.x ?? 0;
    const y = mod.y ?? 0;
    const z = mod.z ?? 0;
    const sc = Number(mod.scale) || 1.0;

    if (mod.kind === "cliff-island") {
      const g = new THREE.Group();
      g.position.set(x, y, z);
      g.scale.setScalar(sc);
      const r = mod.radius ?? 9.5;
      const h = mod.height ?? 5.0;
      const t1 = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.85, r * 1.15, h * 0.45, 10), toon({ map: cliffTex }));
      t1.position.y = h * 0.22;
      t1.castShadow = true;
      t1.receiveShadow = true;
      g.add(t1);
      const t2 = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.7, r * 0.88, h * 0.4, 10), toon({ map: cliffTex }));
      t2.position.y = h * 0.62;
      t2.castShadow = true;
      t2.receiveShadow = true;
      g.add(t2);
      const top = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.62, r * 0.72, h * 0.24, 10), toon({ map: grassTex }));
      top.position.y = h * 0.9;
      top.receiveShadow = true;
      g.add(top);
      const foam = new THREE.Mesh(
        new THREE.RingGeometry(r * 1.08, r * 1.24, 24),
        new THREE.MeshBasicMaterial({ color: 0xe0f6ff, transparent: true, opacity: 0.58, side: THREE.DoubleSide }),
      );
      foam.rotation.x = -Math.PI / 2;
      foam.position.y = 0.22;
      g.add(foam);
      foams.push(foam);
      scene.add(g);
    } else if (mod.kind === "lighthouse") {
      const g = new THREE.Group();
      g.position.set(x, y, z);
      g.scale.setScalar(sc);
      const iron = toon({ color: 0x2b384a });
      for (let i = 0; i < 5; i++) {
        const seg = new THREE.Mesh(
          new THREE.CylinderGeometry(2.3 - (i + 1) * 0.15, 2.3 - i * 0.15, 1.35, 12),
          toon({ map: i % 2 === 0 ? brickCream : brickRed }),
        );
        seg.position.y = 0.68 + i * 1.35;
        seg.castShadow = true;
        g.add(seg);
      }
      const deck = new THREE.Mesh(new THREE.CylinderGeometry(2.15, 1.9, 0.35, 12), iron);
      deck.position.y = 6.9;
      g.add(deck);
      const glass = new THREE.Mesh(new THREE.CylinderGeometry(1.32, 1.32, 1.4, 12), new THREE.MeshBasicMaterial({ color: 0xfff0b5 }));
      glass.position.y = 7.75;
      g.add(glass);
      const roof = new THREE.Mesh(new THREE.ConeGeometry(1.88, 1.7, 12), iron);
      roof.position.y = 9.25;
      g.add(roof);
      const bg = new THREE.Group();
      bg.position.y = 7.75;
      for (const dir of [1, -1]) {
        const c = new THREE.Mesh(new THREE.ConeGeometry(4.6, 28, 16, 1, true), beamMat);
        c.rotation.z = (dir * Math.PI) / 2;
        c.position.x = dir * 14.2;
        bg.add(c);
      }
      g.add(bg);
      beams.push(bg);
      const pt = new THREE.PointLight(0xffcf70, 45, 32, 1.4);
      pt.position.y = 7.8;
      g.add(pt);
      scene.add(g);
    } else if (mod.kind === "cottage") {
      const g = new THREE.Group();
      g.position.set(x, y, z);
      g.rotation.y = mod.rotY ?? 0;
      g.scale.setScalar(sc);
      const body = new THREE.Mesh(new THREE.BoxGeometry(2.5, 1.8, 2.2), toon({ map: plasterTex }));
      body.position.y = 0.9;
      body.castShadow = true;
      g.add(body);
      const rf = new THREE.Mesh(new THREE.ConeGeometry(2.18, 1.48, 4), toon({ map: mod.roof === "slate" ? roofSlate : roofTerr }));
      rf.rotation.y = Math.PI / 4;
      rf.position.y = 2.52;
      rf.castShadow = true;
      g.add(rf);
      const chim = new THREE.Mesh(new THREE.BoxGeometry(0.42, 1.1, 0.42), toon({ map: brickRed }));
      chim.position.set(0.65, 2.8, -0.35);
      g.add(chim);
      for (const wx of [-0.55, 0.55]) {
        const w = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.52, 0.08), winMat);
        w.position.set(wx, 0.95, 1.12);
        g.add(w);
      }
      scene.add(g);
    } else if (mod.kind === "stone-ruins") {
      const g = new THREE.Group();
      g.position.set(x, y, z);
      g.rotation.y = mod.rotY ?? 0;
      g.scale.setScalar(sc);
      const stMat = toon({ map: cliffTex });
      for (const px of [-1.6, 1.6]) {
        const p = new THREE.Mesh(new THREE.BoxGeometry(0.95, 4.2, 0.95), stMat);
        p.position.set(px, 2.1, 0);
        p.castShadow = true;
        g.add(p);
      }
      const lintel = new THREE.Mesh(new THREE.BoxGeometry(4.4, 0.85, 1.1), stMat);
      lintel.position.set(0, 4.4, 0);
      lintel.castShadow = true;
      g.add(lintel);
      const crys = new THREE.Mesh(new THREE.OctahedronGeometry(0.65, 0), new THREE.MeshBasicMaterial({ color: 0x72f5ff }));
      crys.position.set(0, 2.2, 0);
      g.add(crys);
      crystals.push(crys);
      scene.add(g);
    } else if (mod.kind === "pine-grove") {
      const cnt = mod.count ?? 4;
      for (let i = 0; i < cnt; i++) {
        const a = (i / cnt) * Math.PI * 2 + x;
        const rad = i === 0 ? 0 : 1.6 + (i % 2) * 0.9;
        const g = new THREE.Group();
        g.position.set(x + Math.cos(a) * rad, y, z + Math.sin(a) * rad);
        g.scale.setScalar(sc * (0.85 + (i % 3) * 0.16));
        const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.25, 1.0, 6), toon({ map: woodTex }));
        tr.position.y = 0.5;
        g.add(tr);
        for (let k = 0; k < 3; k++) {
          const c = new THREE.Mesh(
            new THREE.ConeGeometry(1.22 - k * 0.25, 1.35, 7),
            toon({ map: grassTex, color: k === 2 ? 0x9ce0b0 : 0x74ba92 }),
          );
          c.position.y = 1.25 + k * 0.72;
          c.castShadow = true;
          g.add(c);
        }
        scene.add(g);
        grasses.push(g);
      }
    } else if (mod.kind === "wooden-pier") {
      const g = new THREE.Group();
      g.position.set(x, y, z);
      g.rotation.y = mod.rotY ?? 0;
      const deck = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.38, 9.2), toon({ map: woodTex }));
      deck.position.y = 0.85;
      deck.castShadow = true;
      g.add(deck);
      for (let pz = -3.8; pz <= 3.8; pz += 2.5) {
        for (const px of [-1.15, 1.15]) {
          const p = new THREE.Mesh(new THREE.BoxGeometry(0.3, 2.2, 0.3), toon({ color: 0x473020 }));
          p.position.set(px, 0.65, pz);
          g.add(p);
        }
      }
      scene.add(g);
    } else if (mod.kind === "sailboat") {
      const g = new THREE.Group();
      g.position.set(x, 0.25, z);
      g.rotation.y = mod.rotY ?? 0.5;
      g.scale.setScalar(sc);
      const hull = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.75, 3.8), toon({ map: woodTex }));
      hull.castShadow = true;
      g.add(hull);
      const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, 4.3, 6), toon({ color: 0x472d1c }));
      mast.position.y = 2.25;
      g.add(mast);
      const sail = new THREE.Mesh(
        new THREE.CylinderGeometry(1.35, 1.35, 2.9, 8, 1, true, -0.7, 1.4),
        toon({ color: 0xf7eee0, side: THREE.DoubleSide }),
      );
      sail.position.set(-0.68, 2.35, 0);
      g.add(sail);
      scene.add(g);
      boats.push(g);
    } else if (mod.kind === "sky-airship") {
      const g = new THREE.Group();
      const hull = new THREE.Mesh(new THREE.BoxGeometry(2.2, 1.3, 5.4), toon({ map: woodTex }));
      hull.castShadow = true;
      g.add(hull);
      const env = new THREE.Mesh(new THREE.SphereGeometry(2.4, 12, 8), toon({ map: brickCream }));
      env.scale.set(0.9, 0.8, 2.0);
      env.position.y = 3.2;
      env.castShadow = true;
      g.add(env);
      const band = new THREE.Mesh(new THREE.TorusGeometry(2.1, 0.22, 6, 12), toon({ map: brickRed }));
      band.position.y = 3.2;
      band.rotation.y = Math.PI / 2;
      g.add(band);
      const prop = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.24, 0.14), toon({ color: 0x3b2c20 }));
      prop.position.set(0, 0.2, -3.0);
      g.add(prop);
      g.scale.setScalar(sc);
      scene.add(g);
      airships.push({ group: g, from: mod.from ?? [-24, 15, -8], to: mod.to ?? [22, 16, -6], prop });
    } else if (mod.kind === "sky-lanterns") {
      const cnt = mod.count ?? 14;
      const capMat = toon({ color: 0x5c3624 });
      for (let i = 0; i < cnt; i++) {
        const lg = new THREE.Group();
        const body = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.13, 0.34, 6), winMat);
        lg.add(body);
        const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.06, 6), capMat);
        cap.position.y = 0.18;
        lg.add(cap);
        scene.add(lg);
        skyLanterns.push({
          obj: lg,
          ang: (i / cnt) * Math.PI * 2,
          rad: 7.5 + (i % 5) * 3.2,
          y0: 5 + (i % 6) * 2.0,
          spd: 0.24 + (i % 4) * 0.08,
          x0: x,
          z0: z,
        });
      }
    }
  }

  const orb = new THREE.Mesh(new THREE.IcosahedronGeometry(3.8, 1), new THREE.MeshBasicMaterial({ color: 0xfff5d4, fog: false }));
  orb.position.set(24, 24, -76);
  scene.add(orb);

  const pixelSize = Math.max(2, Math.round(W / 320));
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPixelatedPass(pixelSize, scene, camera, { normalEdgeStrength: 0.4, depthEdgeStrength: 0.5 }));
  composer.addPass(new OutputPass());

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
      seaTex.offset.x = t * 0.035;
      seaTex.offset.y = t * 0.02;
      for (const f of foams) f.scale.setScalar(1.0 + Math.sin(t * 2.2) * 0.045);
      for (let i = 0; i < oceanPos.count; i++) {
        const ox = oceanPos.getX(i);
        const oz = oceanPos.getZ(i);
        oceanPos.setY(i, oceanBaseY[i]! + Math.sin(ox * 0.2 + t * 1.4) * 0.22 + Math.cos(oz * 0.16 + t * 1.0) * 0.18);
      }
      oceanPos.needsUpdate = true;
      oceanGeo.computeVertexNormals();
      for (const b of beams) b.rotation.y = t * 0.55 - 0.4;
      for (const bt of boats) {
        bt.position.y = 0.26 + Math.sin(t * 2.0) * 0.14;
        bt.rotation.z = Math.sin(t * 1.5) * 0.05;
      }
      for (const gr of grasses) gr.rotation.z = Math.sin(t * 1.8 + gr.position.x) * 0.02;
      for (const a of airships) {
        const pr = clamp01(t / totalDuration);
        a.group.position.set(lerp(a.from[0], a.to[0], pr), lerp(a.from[1], a.to[1], pr) + Math.sin(t * 1.6) * 0.45, lerp(a.from[2], a.to[2], pr));
        a.group.lookAt(a.to[0], a.group.position.y, a.to[2]);
        a.prop.rotation.z = t * 14.0;
      }
      for (const l of skyLanterns) {
        const a = l.ang + t * l.spd * 0.3;
        l.obj.position.set(l.x0 + Math.cos(a) * l.rad, l.y0 + ((t * l.spd * 2.2) % 10), l.z0 + Math.sin(a) * l.rad);
      }
      for (const c of crystals) {
        c.rotation.y = t * 1.6;
        c.position.y = 2.2 + Math.sin(t * 2.5) * 0.25;
      }

      const shot = shots.find((s) => t < s.t1) ?? shots[shots.length - 1]!;
      const localT = t - shot.t0;
      const p = easeInOutSine(localT / shot.dur);
      const cf = shot.camFrom;
      const ct = shot.camTo ?? cf;
      const lf = shot.lookFrom;
      const lt = shot.lookTo ?? lf;
      const snapStep = 0.04;
      camera.position.set(
        Math.round(lerp(cf[0], ct[0], p) / snapStep) * snapStep,
        Math.round(lerp(cf[1], ct[1], p) / snapStep) * snapStep,
        Math.round(lerp(cf[2], ct[2], p) / snapStep) * snapStep,
      );
      camera.lookAt(lerp(lf[0], lt[0], p), lerp(lf[1], lt[1], p), lerp(lf[2], lt[2], p));

      composer.render();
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
        tag: spec.tag || "PIXEL 3D · TEXEL SNAP OPENING",
        main: spec.title,
        sub: spec.subtitle,
        alpha: titleAlpha,
        progress: titleProg,
        theme: "gold",
      });
      drawFade(outCtx, W, H, fade);
    },
    dispose() {
      composer.dispose();
      disposeThreeResources(renderer, [scene]);
    },
  };
}
