import type Phaser from "phaser";
import { getLoadedPhaser } from "@/app/phaserRuntime";
import { isGiantAirshipCharsetTextureKey } from "@/assets/giantAirshipCharsets";
import { tilesetAnimationKeyForTile, tilesetTextureKey } from "@/editor/tilesetImage";
import { applyStoredCameraState } from "@/player/playSceneCamera";
import { ensureFilterShaderNode } from "@/player/playSceneFilterShader";
import { mapTileContentRevision, setUpperStructureCellsCameraHidden } from "@/player/playSceneMapRuntime";
import { reliefLiftPx } from "@/player/playSceneRelief";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { layerTileAt } from "@/project/mapLayers";
import { tileStackAt } from "@/project/mapOverlayTiles";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import { passageMarkForTile } from "@/project/tilesetPassage";
import type { GameMap, TilesetDef } from "@/project/types";
import { boardedVehicleId, vehicleConfig } from "@/project/vehicles";

/**
 * 비행 시점 «2.5D HD-2D 연속 고도 모드7» (2026-10-15 최초 구현 · 2026-11-29 2×2 실체 코어 입체화 + 실시간 고도 Q/E).
 *
 * 비행선을 타고 `system.vehicles[비행선].flightView === "mode7"` 일 때만 켜진다. 생략(기본)이면 이 파일은 아무것도 하지 않는다 —
 * 카메라·필터·세션을 건드리지 않아 옛 프로젝트의 동작과 바이트가 같다.
 *
 * 연속 고도 리그 (altitude: 0 착륙 → 1 저공 마을 상공 → 2 고공 운해 위):
 *  - 비행 중 `E`/`PageUp` 으로 고공 상승, `Q`/`PageDown` 으로 저공 하강(실시간 연속 보간).
 *  - `place_vehicle` 의 `flightAltitude: "low" | "high"` 로 이륙 시 기본 순항 고도를 지정할 수 있다.
 *  - 고도가 높아질수록 카메라 줌아웃(0.44→0.25×)·지평선(0.25→0.34)·원근 수렴(2.6→3.5)·대기 안개(0.40→0.62)·
 *    운해층 밀도·지상 그림자 확산이 하나의 고도 값에 연동해 부드럽게 변한다.
 */

const FILTER_NODE = "OprnMode7V4";
const ZOOM_LOW = 0.44;
const ZOOM_HIGH = 0.28;
const HORIZON_LOW = 0.24;
const HORIZON_HIGH = 0.31;
const FAR_LOW = 2.6;
const FAR_HIGH = 3.3;
const SY_TOP = 0.0;
const SY_BOTTOM_LOW = 0.94;
const SY_BOTTOM_HIGH = 0.98;
const SKY_TOP_LOW: readonly [number, number, number] = [0.28, 0.54, 0.9];
const SKY_TOP_HIGH: readonly [number, number, number] = [0.15, 0.36, 0.78];
const SKY_LOW: readonly [number, number, number] = [0.8, 0.9, 0.99];
/** 켠 뒤 이 프레임 수의 평균으로 비용을 잰다. */
const MEASURE_FRAMES = 90;

/**
 * 바닥에 깔리는 순수 평면 장식(작물·카펫·그림자·횡단보도·레일)만 지면에 눕혀 두고,
 * 건물 전체(2·3층·옥상 포함)·나무·덤불·가로등·자판기·통·상자 등 바닥 타일 밖 모든 입체 오브젝트는 수직으로 세운다.
 */
const FLAT_UPPER_RE = /밭|밀|작물|울타리|목책|펜스|그림자|카펫|러그|횡단보도|차선|선로|레일|crop|wheat|field|fence|shadow|rug|carpet|crosswalk|lane|rail/iu;
const FLAT_UPPER_TAGS = new Set(["crop", "field", "fence", "ground", "road", "shadow", "water", "rug", "carpet"]);

const FRAG_SHADER = `
#pragma phaserTemplate(shaderName)
precision mediump float;
uniform sampler2D uMainSampler;
uniform float uHorizon;
uniform float uFar;
uniform float uSyTop;
uniform float uSyBottom;
uniform float uHazeStrength;
uniform vec4 uMapUvBounds;
uniform vec3 uSkyTop;
uniform vec3 uSkyLow;
varying vec2 outTexCoord;
void main() {
  // 필터 텍스처는 y 가 아래에서 위로 자란다 — 위에서 아래로 읽는 좌표로 뒤집어 쓴다.
  vec2 uv = vec2(outTexCoord.x, 1.0 - outTexCoord.y);
  if (uv.y < uHorizon) {
    float k = uv.y / max(0.0001, uHorizon);
    vec3 sky = mix(uSkyTop, uSkyLow, pow(k, 0.8));
    // 수평선 위 옅은 구름 띠
    float band = smoothstep(0.32, 0.72, k) * (1.0 - smoothstep(0.76, 0.99, k));
    float c1 = sin(uv.x * 13.0 + 1.2) * cos(uv.x * 5.0 - 0.7);
    float c2 = sin(uv.x * 23.0 - 2.1) * 0.5 + 0.5;
    float cloud = smoothstep(0.18, 0.76, c1 * 0.6 + c2 * 0.5) * band * 0.26;
    gl_FragColor = vec4(mix(sky, vec3(0.96, 0.98, 1.0), cloud), 1.0);
    return;
  }
  float t = (uv.y - uHorizon) / (1.0 - uHorizon);
  float near = 1.0 / uFar;
  float z = 1.0 / (t * (1.0 - near) + near);
  float d = (z - 1.0) / max(0.0001, uFar - 1.0);
  float sy = mix(uSyBottom, uSyTop, d);
  float sx = 0.5 + (uv.x - 0.5) * z;
  // 실제 맵 경계(uMapUvBounds = minX, maxX, minY, maxY) 밖 검정 여백·클램프 줄무늬를 모두 하늘 안개로 부드럽게 녹인다.
  float minX = max(0.0, uMapUvBounds.x);
  float maxX = min(1.0, uMapUvBounds.y);
  float minY = max(0.0, uMapUvBounds.z);
  float maxY = min(1.0, uMapUvBounds.w);
  float outX = max(0.0, max(minX - sx, sx - maxX));
  float outY = max(0.0, max(minY - sy, sy - maxY));
  float edgeFade = smoothstep(0.0, 0.08, max(outX, outY));
  vec4 ground = texture2D(uMainSampler, clamp(vec2(sx, 1.0 - sy), vec2(minX + 0.002, 1.0 - maxY + 0.002), vec2(maxX - 0.002, 1.0 - minY - 0.002)));
  float haze = clamp(smoothstep(0.28, 1.0, d) * uHazeStrength + (1.0 - smoothstep(0.0, 0.06, t)) * 0.9, 0.0, 1.0);
  vec3 col = mix(ground.rgb, uSkyLow, max(haze, edgeFade));
  gl_FragColor = vec4(col, 1.0);
}
`;

type Mode7Controller = Phaser.Filters.Controller;

type Mode7CameraParams = {
  horizon: number;
  far: number;
  syBottom: number;
  hazeStrength: number;
  skyTop: [number, number, number];
  mapUvBounds: [number, number, number, number];
};

type PopupStructure = {
  readonly textureKey: string;
  readonly sprite: Phaser.GameObjects.Image;
  readonly shadow: Phaser.GameObjects.Ellipse;
  /** 월드 픽셀 기준 바닥 중앙 좌표(원근 역투영 기준점). */
  readonly worldX: number;
  readonly worldY: number;
};

type CloudPuff = {
  readonly sprite: Phaser.GameObjects.Image;
  readonly baseX: number;
  readonly baseY: number;
  readonly speedX: number;
  readonly parallax: number;
  readonly baseAlpha: number;
  /** true 면 고공(hi > 0)에서만 떠오르는 운해층 구름. */
  readonly highDeckOnly: boolean;
};

type Mode7Overlay = {
  readonly mapId: string;
  readonly mapRef: GameMap;
  readonly tileContentRev: number;
  readonly cam: Phaser.Cameras.Scene2D.Camera;
  readonly root: Phaser.GameObjects.Container;
  readonly structures: PopupStructure[];
  readonly hiddenTileKeys: Set<string>;
  readonly cloudTextureKey: string | null;
  readonly clouds: CloudPuff[];
  readonly airshipShadowOuter: Phaser.GameObjects.Ellipse;
  readonly airshipShadowInner: Phaser.GameObjects.Ellipse;
  readonly airshipWake: Phaser.GameObjects.Ellipse[];
  readonly airshipSprite: Phaser.GameObjects.Image;
  elapsedSec: number;
  lastPlayerX: number;
  lastPlayerY: number;
  bankRad: number;
  driftDirX: number;
  driftDirY: number;
};

type Mode7State = {
  active: boolean;
  baseZoom: number;
  filter: Mode7Controller | null;
  overlay: Mode7Overlay | null;
  /** 현재 연속 고도(0=지상, 1=저공, 2=고공 운해 위). */
  altitude: number;
  /** 목표 고도(1=저공, 2=고공). E/PageUp 상승 · Q/PageDown 하강. */
  targetAltitude: 1 | 2;
  keyCleanup: (() => void) | null;
  hudEl: HTMLElement | null;
  hudModeText: string;
  /** 필터를 비용 때문에 껐나(이번 탑승에서만). */
  shaderOff: boolean;
  frames: number;
  frameMsSum: number;
};

const states = new WeakMap<object, Mode7State>();
const paramsByCamera = new WeakMap<object, Mode7CameraParams>();
const activeCameraBindings = new WeakMap<object, { readonly scene: PlaySceneContext; readonly state: Mode7State }>();
/** 평소(모드7 아닐 때) 프레임 시간의 지수 이동 평균 — 비용 분기의 기준. */
const baselineMs = new WeakMap<object, number>();
let warnedNoWebgl = false;
let warnedSlow = false;
let nextTextureId = 1;

const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;
const clamp01 = (v: number): number => Math.max(0, Math.min(1, v));

function highBlend(altitude: number): number {
  return clamp01(altitude - 1);
}

/** 비행 시점이 켜질 조건 — 비행선을 탔고 그 설정이 mode7 이다. */
export function mode7Wanted(scene: PlaySceneContext): boolean {
  if (boardedVehicleId(scene.session) !== "airship") return false;
  return vehicleConfig(store.getCurrent(), "airship")?.flightView === "mode7";
}

function defaultTargetAltitude(): 1 | 2 {
  return vehicleConfig(store.getCurrent(), "airship")?.flightAltitude === "high" ? 2 : 1;
}

function webglNodes(scene: PlaySceneContext): Phaser.Renderer.WebGL.RenderNodes.RenderNodeManager | null {
  const renderer = scene.game.renderer;
  if (!("renderNodes" in renderer)) return null;
  return renderer.renderNodes;
}

function updateCameraShaderParams(scene: PlaySceneContext, camera: Phaser.Cameras.Scene2D.Camera, altitude: number): Mode7CameraParams {
  const hi = highBlend(altitude);
  const tile = mapTileSize(scene.map);
  const mapW = Math.max(tile, scene.map.width * tile);
  const mapH = Math.max(tile, scene.map.height * tile);
  const vw = camera.width;
  const vh = camera.height;
  const zoom = camera.zoom;
  let mapUvBounds: [number, number, number, number] = [0, 1, 0, 1];
  if (vw > 0 && vh > 0 && zoom > 0) {
    const worldW = vw / zoom;
    const worldH = vh / zoom;
    const worldX = camera.scrollX + (vw - worldW) * 0.5;
    const worldY = camera.scrollY + (vh - worldH) * 0.5;
    mapUvBounds = [
      (0 - worldX) / worldW,
      (mapW - worldX) / worldW,
      (0 - worldY) / worldH,
      (mapH - worldY) / worldH,
    ];
  }
  const params: Mode7CameraParams = {
    horizon: lerp(HORIZON_LOW, HORIZON_HIGH, hi),
    far: lerp(FAR_LOW, FAR_HIGH, hi),
    syBottom: lerp(SY_BOTTOM_LOW, SY_BOTTOM_HIGH, hi),
    hazeStrength: lerp(0.36, 0.46, hi),
    skyTop: [
      lerp(SKY_TOP_LOW[0], SKY_TOP_HIGH[0], hi),
      lerp(SKY_TOP_LOW[1], SKY_TOP_HIGH[1], hi),
      lerp(SKY_TOP_LOW[2], SKY_TOP_HIGH[2], hi),
    ],
    mapUvBounds,
  };
  paramsByCamera.set(camera, params);
  return params;
}

function ensureFilterNode(scene: PlaySceneContext): boolean {
  const nodes = webglNodes(scene);
  if (!nodes) return false;
  return ensureFilterShaderNode(nodes, {
    name: FILTER_NODE,
    fragmentSource: FRAG_SHADER,
    setupUniforms(node, controller) {
      // mainCam.preRender()가 팔로우 스크롤·경계 클램프를 끝낸 직후이자 overlay.cam 렌더 직전에 호출된다.
      // 여기서 최종 mainCam 포즈로 셰이더 유니폼과 2.5D 빌보드 투영을 동시에 계산해 1프레임 밀림을 없앤다.
      const cam = controller?.camera;
      const binding = cam ? activeCameraBindings.get(cam) : undefined;
      let p: Mode7CameraParams | undefined;
      if (cam && binding && binding.state.active && !binding.state.shaderOff) {
        p = updateCameraShaderParams(binding.scene, cam, binding.state.altitude);
        if (binding.state.overlay) {
          projectOverlayFromCamera(binding.scene, binding.state.overlay, p, binding.state.altitude);
        }
      } else if (cam) {
        p = paramsByCamera.get(cam);
      }
      p ??= {
        horizon: HORIZON_LOW,
        far: FAR_LOW,
        syBottom: SY_BOTTOM_LOW,
        hazeStrength: 0.4,
        skyTop: [...SKY_TOP_LOW] as [number, number, number],
        mapUvBounds: [0, 1, 0, 1] as [number, number, number, number],
      };
      node.programManager.setUniform("uHorizon", p.horizon);
      node.programManager.setUniform("uFar", p.far);
      node.programManager.setUniform("uSyTop", SY_TOP);
      node.programManager.setUniform("uSyBottom", p.syBottom);
      node.programManager.setUniform("uHazeStrength", p.hazeStrength);
      node.programManager.setUniform("uMapUvBounds", p.mapUvBounds);
      node.programManager.setUniform("uSkyTop", p.skyTop);
      node.programManager.setUniform("uSkyLow", [...SKY_LOW]);
    },
  });
}

function setBoundsForZoom(scene: PlaySceneContext, camera: Phaser.Cameras.Scene2D.Camera): void {
  const tile = mapTileSize(scene.map);
  const mapWidth = Math.max(tile, scene.map.width * tile);
  const mapHeight = Math.max(tile, scene.map.height * tile);
  const viewWidth = camera.width / camera.zoom;
  const viewHeight = camera.height / camera.zoom;
  const paddingX = Math.max(0, (viewWidth - mapWidth) / 2);
  const paddingY = Math.max(0, (viewHeight - mapHeight) / 2);
  camera.setBounds(-paddingX, -paddingY, Math.max(viewWidth, mapWidth), Math.max(viewHeight, mapHeight));
}

/**
 * 월드 좌표 (wx, wy) → 현재 고도 파라미터(p)에 맞는 Mode-7 원근 화면 좌표 (x, y) 와 투영 배율.
 * FRAG_SHADER 의 (u, v) → (sx, sy) 매핑의 정확한 역함수다.
 */
function projectWorldToMode7(
  cam: Phaser.Cameras.Scene2D.Camera,
  p: Mode7CameraParams,
  wx: number,
  wy: number,
): { readonly x: number; readonly y: number; readonly scale: number; readonly depthNorm: number; readonly edgeAlpha: number } | null {
  const vw = cam.width;
  const vh = cam.height;
  const zoom = cam.zoom;
  if (vw <= 0 || vh <= 0 || zoom <= 0) return null;
  const worldW = vw / zoom;
  const worldH = vh / zoom;
  const worldX = cam.scrollX + (vw - worldW) * 0.5;
  const worldY = cam.scrollY + (vh - worldH) * 0.5;
  const sx = (wx - worldX) / worldW;
  const sy = (wy - worldY) / worldH;
  const minX = Math.max(0, p.mapUvBounds[0]);
  const maxX = Math.min(1, p.mapUvBounds[1]);
  if (sx < minX + 0.005 || sx > maxX - 0.005 || sy < SY_TOP - 0.01 || sy > p.syBottom + 0.08) return null;
  const d = (p.syBottom - sy) / Math.max(0.0001, p.syBottom - SY_TOP);
  const z = 1.0 + d * (p.far - 1.0);
  if (z <= 0.15) return null;
  const near = 1.0 / p.far;
  const t = (1.0 / z - near) / Math.max(0.0001, 1.0 - near);
  const v = p.horizon + t * (1.0 - p.horizon);
  const u = 0.5 + (sx - 0.5) / z;
  if (u < -0.15 || u > 1.15 || v < p.horizon - 0.02 || v > 1.2) return null;
  const edgeX = Math.min(1, Math.min((sx - minX) / 0.06, (maxX - sx) / 0.06));
  const edgeTop = d > 0.86 ? Math.max(0, (1.0 - d) / 0.14) : 1.0;
  return {
    x: u * vw,
    y: v * vh,
    scale: zoom / z,
    depthNorm: clamp01(d),
    edgeAlpha: clamp01(edgeX * edgeTop),
  };
}

type UpperTileEntry = { readonly slot: string; readonly tile: number };

function upperTilesAtCell(map: GameMap, index: number): UpperTileEntry[] {
  const out: UpperTileEntry[] = [];
  const u3 = map.upperTiles[index] ?? -1;
  if (u3 >= 0) out.push({ slot: "u3", tile: u3 });
  const stack = tileStackAt(map, "upper", index);
  for (let i = 0; i < stack.length; i += 1) {
    const st = stack[i]!;
    if (st >= 0) out.push({ slot: `s${i}`, tile: st });
  }
  const u4 = layerTileAt(map, 4, index);
  if (u4 >= 0) out.push({ slot: "u4", tile: u4 });
  return out;
}

function isElevatedStructureTile(tileset: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  // 애니메이션 상층 타일(깜빡이는 가로등·간판·불꽃 등)은 정적 빌보드로 굽지 않고 원본 애니메이션 스프라이트를 유지한다.
  if (tilesetAnimationKeyForTile(tileset, tile)) return false;
  const meta = tileset.tileMeta?.[tile];
  if (meta) {
    if (meta.tags?.some((tag) => FLAT_UPPER_TAGS.has(tag))) return false;
    if (FLAT_UPPER_RE.test(`${meta.label ?? ""} ${meta.description ?? ""}`)) return false;
    // 건물·지붕·옥상·나무·소품 태그가 있으면 통행 마크가 ○ 여도 함께 세운다(일본 도시 2~3층·옥상 분리 방지).
    if (meta.tags?.some((tag) => /building|roof|wall|house|tree|prop|sign|lamp|shop/iu.test(tag))) return true;
  }
  const mark = passageMarkForTile(tileset, tile);
  return mark !== "o";
}

function blendColorWithSky(depthNorm: number, hi: number): number {
  const baseHaze = Math.max(0, (depthNorm - 0.35) / 0.65) * lerp(0.36, 0.44, hi);
  const k = Math.max(0, Math.min(0.46, baseHaze + hi * 0.08));
  if (k <= 0.01) return 0xffffff;
  const r = Math.round((1 - k) * 255 + k * SKY_LOW[0] * 255);
  const g = Math.round((1 - k) * 255 + k * SKY_LOW[1] * 255);
  const b = Math.round((1 - k) * 255 + k * SKY_LOW[2] * 255);
  return (r << 16) | (g << 8) | b;
}

function createCloudPuffTexture(scene: PlaySceneContext): string | null {
  if (typeof document === "undefined") return null;
  const key = `__oprn_mode7_cloud_${nextTextureId++}`;
  const canvas = document.createElement("canvas");
  canvas.width = 160;
  canvas.height = 64;
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const puffs: readonly [number, number, number, number, string][] = [
    [44, 38, 38, 17, "rgba(225, 240, 255, 0.28)"],
    [82, 34, 48, 22, "rgba(235, 245, 255, 0.35)"],
    [118, 39, 34, 15, "rgba(225, 240, 255, 0.26)"],
    [58, 28, 28, 16, "rgba(255, 255, 255, 0.44)"],
    [88, 24, 35, 18, "rgba(255, 255, 255, 0.48)"],
    [112, 30, 24, 13, "rgba(255, 255, 255, 0.38)"],
  ];
  for (const [cx, cy, rx, ry, fill] of puffs) {
    ctx.save();
    ctx.beginPath();
    ctx.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2);
    ctx.fillStyle = fill;
    ctx.fill();
    ctx.restore();
  }
  scene.textures.addCanvas(key, canvas);
  return key;
}

function buildMode7Overlay(scene: PlaySceneContext, tileContentRev: number): Mode7Overlay | null {
  const mainCam = scene.cameras?.main;
  if (!mainCam || typeof scene.cameras.add !== "function") return null;
  const project = store.getCurrent();
  const map = scene.map;
  const tileset = project.tilesets[map.tilesetId];
  const tileSize = mapTileSize(map);
  const textureKey = tileset ? tilesetTextureKey(tileset) : "";
  const phaserTex = textureKey && scene.textures.exists(textureKey) ? scene.textures.get(textureKey) : null;

  const cam = scene.cameras.add(0, 0, mainCam.width, mainCam.height);
  cam.setScroll(0, 0);
  cam.setZoom(1);

  const root = scene.add.container(0, 0);
  root.setDepth(500000);
  root.cameraFilter = mainCam.id;

  const structures: PopupStructure[] = [];
  const hiddenTileKeys = new Set<string>();

  if (tileset && phaserTex && typeof document !== "undefined") {
    const W = map.width;
    const H = map.height;
    const raw = new Uint8Array(W * H);
    for (let y = 0; y < H; y += 1) {
      for (let x = 0; x < W; x += 1) {
        const idx = y * W + x;
        const tiles = upperTilesAtCell(map, idx);
        if (tiles.some((entry) => isElevatedStructureTile(tileset, entry.tile))) raw[idx] = 1;
      }
    }

    // 1) 2×2 실체 코어(morphological core): 집·상가·나무·우물만 추출하고 얇은 1칸 울타리 팔은 수학적으로 절단.
    const core = new Uint8Array(W * H);
    for (let y = 0; y < H - 1; y += 1) {
      for (let x = 0; x < W - 1; x += 1) {
        const i = y * W + x;
        if (raw[i] && raw[i + 1] && raw[i + W] && raw[i + W + 1]) {
          core[i] = 1;
          core[i + 1] = 1;
          core[i + W] = 1;
          core[i + W + 1] = 1;
        }
      }
    }
    // 2) 코어 바로 위 1칸 굴뚝·용마루·첨탑 보존
    const stand = new Uint8Array(core);
    for (let y = 0; y < H - 1; y += 1) {
      for (let x = 0; x < W; x += 1) {
        const i = y * W + x;
        if (raw[i] && core[i + W]) stand[i] = 1;
      }
    }
    // 3) 울타리에 붙지 않은 1~2칸 독립 소품(통·상자·자판기·우체통·신호등·덤불) 포함
    const rawVisited = new Uint8Array(W * H);
    const rawQueue: number[] = [];
    for (let y = 0; y < H; y += 1) {
      for (let x = 0; x < W; x += 1) {
        const st = y * W + x;
        if (!raw[st] || rawVisited[st]) continue;
        rawVisited[st] = 1;
        rawQueue.length = 0;
        rawQueue.push(st);
        const comp: number[] = [];
        let rMinX = x, rMaxX = x, rMinY = y, rMaxY = y;
        while (rawQueue.length > 0) {
          const cur = rawQueue.pop()!;
          comp.push(cur);
          const cx = cur % W;
          const cy = (cur - cx) / W;
          if (cx < rMinX) rMinX = cx;
          if (cx > rMaxX) rMaxX = cx;
          if (cy < rMinY) rMinY = cy;
          if (cy > rMaxY) rMaxY = cy;
          const ns = [cx > 0 ? cur - 1 : -1, cx + 1 < W ? cur + 1 : -1, cy > 0 ? cur - W : -1, cy + 1 < H ? cur + W : -1];
          for (const n of ns) {
            if (n >= 0 && raw[n] && !rawVisited[n]) {
              rawVisited[n] = 1;
              rawQueue.push(n);
            }
          }
        }
        if (rMaxX - rMinX + 1 <= 2 && rMaxY - rMinY + 1 <= 2) {
          for (const c of comp) stand[c] = 1;
        }
      }
    }

    const visited = new Uint8Array(W * H);
    const queue: number[] = [];
    for (let y = 0; y < H; y += 1) {
      for (let x = 0; x < W; x += 1) {
        const start = y * W + x;
        if (!stand[start] || visited[start]) continue;
        visited[start] = 1;
        queue.length = 0;
        queue.push(start);
        const cells: number[] = [];
        let minX = x, maxX = x, minY = y, maxY = y;
        while (queue.length > 0) {
          const cur = queue.pop()!;
          cells.push(cur);
          const cx = cur % W;
          const cy = (cur - cx) / W;
          if (cx < minX) minX = cx;
          if (cx > maxX) maxX = cx;
          if (cy < minY) minY = cy;
          if (cy > maxY) maxY = cy;
          const neighbors = [
            cx > 0 ? cur - 1 : -1,
            cx + 1 < W ? cur + 1 : -1,
            cy > 0 ? cur - W : -1,
            cy + 1 < H ? cur + W : -1,
          ];
          for (const n of neighbors) {
            if (n >= 0 && stand[n] && !visited[n]) {
              visited[n] = 1;
              queue.push(n);
            }
          }
        }
        const cw = maxX - minX + 1;
        const ch = maxY - minY + 1;
        if (ch > 20) continue;

        const sliceWidth = cw > 10 ? 7 : cw;
        const cellSet = new Set(cells);
        for (let sx0 = minX; sx0 <= maxX; sx0 += sliceWidth) {
          const sx1 = Math.min(maxX, sx0 + sliceWidth - 1);
          const sliceCells: number[] = [];
          let sMinY = maxY, sMaxY = minY;
          for (let cy = minY; cy <= maxY; cy += 1) {
            for (let cx = sx0; cx <= sx1; cx += 1) {
              const ci = cy * W + cx;
              if (!cellSet.has(ci)) continue;
              sliceCells.push(ci);
              if (cy < sMinY) sMinY = cy;
              if (cy > sMaxY) sMaxY = cy;
            }
          }
          const sw = sx1 - sx0 + 1;
          const sh = sMaxY - sMinY + 1;
          if (sliceCells.length === 0 || sh < 1) continue;

          const key = `__oprn_mode7_pop_${nextTextureId++}`;
          const canvas = document.createElement("canvas");
          canvas.width = sw * tileSize;
          canvas.height = sh * tileSize;
          const ctx = canvas.getContext("2d");
          if (!ctx) continue;
          ctx.imageSmoothingEnabled = false;
          ctx.clearRect(0, 0, canvas.width, canvas.height);
          let drawn = 0;
          const drawnKeys: string[] = [];
          for (const c of sliceCells) {
            const cx = c % W;
            const cy = (c - cx) / W;
            for (const entry of upperTilesAtCell(map, c)) {
              if (!isElevatedStructureTile(tileset, entry.tile)) continue;
              const frame = phaserTex.get(`tile_${entry.tile}`) as (Phaser.Textures.Frame & { source?: { image?: CanvasImageSource } }) | undefined;
              const frameImg = frame?.source?.image;
              if (!frame || !frameImg || frame.cutWidth <= 0 || frame.cutHeight <= 0) continue;
              ctx.drawImage(
                frameImg,
                frame.cutX,
                frame.cutY,
                frame.cutWidth,
                frame.cutHeight,
                (cx - sx0) * tileSize,
                (cy - sMinY) * tileSize,
                tileSize,
                tileSize,
              );
              drawn += 1;
              drawnKeys.push(`${c}:${entry.slot}:${entry.tile}`);
            }
          }
          if (drawn === 0) continue;
          scene.textures.addCanvas(key, canvas);

          for (const drawnKey of drawnKeys) hiddenTileKeys.add(drawnKey);
          const centerCellX = Math.floor((sx0 + sx1) / 2);
          const liftPx = reliefLiftPx(map, centerCellX, sMaxY, tileSize);
          const worldX = (sx0 + sw * 0.5) * tileSize;
          const worldY = (sMaxY + 1) * tileSize - liftPx;

          const shadow = scene.add.ellipse(
            worldX + tileSize * 0.2,
            worldY - tileSize * 0.12,
            sw * tileSize * 0.94,
            Math.max(tileSize * 0.75, Math.min(sh * tileSize * 0.32, tileSize * 1.35)),
            0x09111f,
            0.3,
          );
          shadow.setDepth(sMaxY * tileSize + 2);
          shadow.cameraFilter = cam.id;

          const sprite = scene.add.image(0, 0, key);
          sprite.setOrigin(0.5, 1.0);
          sprite.setVisible(false);
          root.add(sprite);
          structures.push({ textureKey: key, sprite, shadow, worldX, worldY });
        }
      }
    }
  }

  // 2단 구름층: 아래 미니어처 도시가 구름 사이로 선명히 비치도록 간격·투명도를 조절
  const cloudTextureKey = createCloudPuffTexture(scene);
  const clouds: CloudPuff[] = [];
  if (cloudTextureKey) {
    const presets: readonly [number, number, number, number, number, number, boolean][] = [
      // 저공~고공 공용 중간 구름(작고 부드러운 구름 띠)
      [0.14, 0.40, 14, 0.35, 0.72, 0.48, false],
      [0.72, 0.44, 11, 0.42, 0.82, 0.44, false],
      [0.88, 0.35, 16, 0.28, 0.64, 0.40, false],
      [0.32, 0.56, 18, 0.52, 0.85, 0.38, false],
      // 고공 운해(Cloud Sea) 전용 — 좌우·원경·하단을 감싸며 가운데 미니어처 마을을 또렷이 살린다
      [0.06, 0.52, 22, 0.62, 1.05, 0.50, true],
      [0.24, 0.74, 19, 0.58, 1.10, 0.46, true],
      [0.54, 0.40, 16, 0.45, 0.92, 0.42, true],
      [0.80, 0.70, 23, 0.65, 1.08, 0.48, true],
      [0.94, 0.48, 20, 0.55, 1.00, 0.46, true],
    ];
    for (const [bx, by, spd, par, sc, alpha, highDeckOnly] of presets) {
      const sp = scene.add.image(bx * mainCam.width, by * mainCam.height, cloudTextureKey);
      sp.setOrigin(0.5, 0.5);
      sp.setScale(sc);
      sp.setAlpha(highDeckOnly ? 0 : alpha);
      sp.setDepth(highDeckOnly ? 52000 : 50000);
      root.add(sp);
      clouds.push({ sprite: sp, baseX: bx, baseY: by, speedX: spd, parallax: par, baseAlpha: alpha, highDeckOnly });
    }
  }

  // 부유 비행선 2단 지상 그림자 + 기류 잔상 + 전경 비행선 본체
  const airshipShadowOuter = scene.add.ellipse(0, 0, 44, 16, 0x050a14, 0.24);
  airshipShadowOuter.setOrigin(0.5, 0.5);
  airshipShadowOuter.setVisible(false);
  root.add(airshipShadowOuter);

  const airshipShadowInner = scene.add.ellipse(0, 0, 26, 10, 0x030712, 0.42);
  airshipShadowInner.setOrigin(0.5, 0.5);
  airshipShadowInner.setVisible(false);
  root.add(airshipShadowInner);

  const airshipWake: Phaser.GameObjects.Ellipse[] = [];
  for (let i = 0; i < 3; i += 1) {
    const puff = scene.add.ellipse(0, 0, 10 + i * 4, 6 + i * 2, 0xeef7ff, 0.32 - i * 0.08);
    puff.setOrigin(0.5, 0.5);
    puff.setVisible(false);
    puff.setDepth(99990 - i);
    root.add(puff);
    airshipWake.push(puff);
  }

  const player = scene.player;
  const airshipSprite = scene.add.image(0, 0, player?.texture?.key ?? "__DEFAULT", player?.frame?.name);
  airshipSprite.setOrigin(0.5, 1.0);
  airshipSprite.setVisible(false);
  root.add(airshipSprite);

  setUpperStructureCellsCameraHidden(scene, mainCam.id, hiddenTileKeys, true);
  if (player) player.cameraFilter |= mainCam.id;

  return {
    mapId: map.id,
    mapRef: map,
    tileContentRev,
    cam,
    root,
    structures,
    hiddenTileKeys,
    cloudTextureKey,
    clouds,
    airshipShadowOuter,
    airshipShadowInner,
    airshipWake,
    airshipSprite,
    elapsedSec: 0,
    lastPlayerX: player?.x ?? 0,
    lastPlayerY: player?.y ?? 0,
    bankRad: 0,
    driftDirX: 0,
    driftDirY: 0.4,
  };
}

function attachAltitudeControls(scene: PlaySceneContext, state: Mode7State): void {
  if (state.keyCleanup || typeof window === "undefined") return;
  const shouldIntercept = (event: KeyboardEvent): boolean => {
    if (!state.active || event.isComposing) return false;
    const target = event.target as HTMLElement | null;
    if (target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.isContentEditable)) return false;
    // 대화창·메뉴가 열려 있으면 고도 키를 가로채지 않는다.
    const stage = scene.game?.canvas?.closest?.(".play-stage");
    if (stage?.querySelector(".dialogue-overlay:not(:empty), .status-menu-overlay, .shop-overlay")) return false;
    return event.code === "KeyE" || event.code === "KeyQ" || event.code === "PageUp" || event.code === "PageDown";
  };
  // capture 단계에서 먼저 가로채 E 키가 input.ts 의 확인(착륙) 동작과 겹치지 않게 차단한다.
  // 단, 탑승 직전 확인 키로 눌려 있던 KeyE 의 keyup 은 input.ts(RuntimeKeyHoldTracker)로 통과시켜야 actionKeys 가 고착되지 않는다.
  const interceptedCodes = new Set<string>();
  const onKeyDown = (event: KeyboardEvent): void => {
    if (!shouldIntercept(event)) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    if (event.repeat) return;
    interceptedCodes.add(event.code);
    if (event.code === "KeyE" || event.code === "PageUp") state.targetAltitude = 2;
    else if (event.code === "KeyQ" || event.code === "PageDown") state.targetAltitude = 1;
  };
  const onKeyUp = (event: KeyboardEvent): void => {
    if (!interceptedCodes.delete(event.code)) return;
    event.preventDefault();
    event.stopImmediatePropagation();
  };
  const onBlur = (): void => {
    interceptedCodes.clear();
  };
  window.addEventListener("keydown", onKeyDown, true);
  window.addEventListener("keyup", onKeyUp, true);
  window.addEventListener("blur", onBlur);
  state.keyCleanup = () => {
    interceptedCodes.clear();
    window.removeEventListener("keydown", onKeyDown, true);
    window.removeEventListener("keyup", onKeyUp, true);
    window.removeEventListener("blur", onBlur);
  };
}

function syncAltitudeHud(scene: PlaySceneContext, state: Mode7State): void {
  if (typeof document === "undefined") return;
  const stage = scene.game?.canvas?.closest?.(".play-stage") as HTMLElement | null;
  if (!stage) return;
  const nextText = state.targetAltitude === 2 ? "고공 운해 · Q 하강" : "저공 순항 · E 상승";
  if (!state.hudEl) {
    const el = document.createElement("div");
    el.dataset.testid = "mode7-altitude-hud";
    el.style.cssText = [
      "position:absolute",
      "left:5px",
      "top:5px",
      "z-index:20",
      "pointer-events:none",
      "padding:2px 6px",
      "border-radius:999px",
      "font-size:7px",
      "line-height:1.3",
      "font-weight:700",
      "letter-spacing:0.01em",
      "color:#f8fafc",
      "background:rgba(15,23,42,0.72)",
      "border:1px solid rgba(255,255,255,0.22)",
    ].join(";");
    stage.appendChild(el);
    state.hudEl = el;
  }
  if (state.hudModeText !== nextText) {
    state.hudEl.textContent = nextText;
    state.hudModeText = nextText;
  }
}

function clearAltitudeUiAndControls(state: Mode7State): void {
  state.keyCleanup?.();
  state.keyCleanup = null;
  state.hudEl?.remove();
  state.hudEl = null;
  state.hudModeText = "";
}

function syncCameraMasks(scene: PlaySceneContext, overlay: Mode7Overlay): void {
  const mainCam = scene.cameras.main;
  const overlayBit = overlay.cam.id;
  for (const child of scene.children.list) {
    if (child === overlay.root) {
      child.cameraFilter = mainCam.id;
    } else if (typeof (child as { cameraFilter?: number }).cameraFilter === "number") {
      (child as { cameraFilter: number }).cameraFilter |= overlayBit;
    }
  }
  if (overlay.hiddenTileKeys.size > 0) {
    setUpperStructureCellsCameraHidden(scene, mainCam.id, overlay.hiddenTileKeys, true);
  }
  if (scene.player) scene.player.cameraFilter |= mainCam.id;
}

/** 프레임당 1회 호출: 오버레이 카메라 크기·마스크·경과 시간·기체 선회 뱅킹을 전진시킨다. */
function stepOverlayMotion(scene: PlaySceneContext, overlay: Mode7Overlay, deltaMs: number): void {
  const mainCam = scene.cameras.main;
  if (overlay.cam.width !== mainCam.width || overlay.cam.height !== mainCam.height) {
    overlay.cam.setSize(mainCam.width, mainCam.height);
  }
  syncCameraMasks(scene, overlay);
  overlay.elapsedSec += Math.min(100, Math.max(0, deltaMs)) / 1000;
  const player = scene.player;
  if (player) {
    const dx = player.x - overlay.lastPlayerX;
    const dy = player.y - overlay.lastPlayerY;
    overlay.lastPlayerX = player.x;
    overlay.lastPlayerY = player.y;
    const targetBank = Math.max(-0.12, Math.min(0.12, dx * 0.028));
    overlay.bankRad += (targetBank - overlay.bankRad) * 0.22;
    overlay.driftDirX = Math.abs(dx) > 0.05 ? -Math.sign(dx) : 0;
    overlay.driftDirY = Math.abs(dy) > 0.05 ? -Math.sign(dy) : 0.4;
  }
}

/**
 * 순수 투영 갱신(멱등): mainCam의 현재(확정) 포즈와 params로 2.5D 입체 건물·구름·비행선을 배치한다.
 * updateMode7(초기/비WebGL)과 필터 setupUniforms(mainCam.preRender 직후 최종 포즈) 양쪽에서 안전하게 호출한다.
 */
function projectOverlayFromCamera(
  scene: PlaySceneContext,
  overlay: Mode7Overlay,
  params: Mode7CameraParams,
  altitude: number,
): void {
  const mainCam = scene.cameras?.main;
  if (!mainCam) return;
  const hi = highBlend(altitude);
  const takeoffK = clamp01(altitude);

  // 1) 모든 2.5D 입체 건물·나무·소품을 현재 고도 원근에 맞춰 수직 투영
  const verticalPop = lerp(1.22, 1.04, hi);
  for (const st of overlay.structures) {
    const proj = projectWorldToMode7(mainCam, params, st.worldX, st.worldY);
    if (!proj) {
      st.sprite.setVisible(false);
      continue;
    }
    st.sprite.setVisible(true);
    st.sprite.setPosition(Math.round(proj.x), Math.round(proj.y));
    st.sprite.setScale(proj.scale, proj.scale * verticalPop);
    st.sprite.setDepth(1000 + proj.y * 10);
    st.sprite.setTint(blendColorWithSky(proj.depthNorm, hi));
    st.sprite.setAlpha(proj.edgeAlpha);
  }

  // 2) 2단 구름층(중간 구름 + 고공 운해층) — 고도가 오를수록 운해 밀도와 시차 속도가 자연스럽게 상승
  const vw = mainCam.width;
  const vh = mainCam.height;
  const wrapW = vw + 260;
  const speedBoost = lerp(1.0, 1.55, hi);
  for (const c of overlay.clouds) {
    const alpha = c.highDeckOnly ? c.baseAlpha * hi : c.baseAlpha * lerp(1.0, 1.15, hi);
    if (alpha <= 0.01) {
      c.sprite.setVisible(false);
      continue;
    }
    c.sprite.setVisible(true);
    c.sprite.setAlpha(Math.min(0.86, alpha * takeoffK));
    const rawX = c.baseX * vw + overlay.elapsedSec * c.speedX * speedBoost - mainCam.scrollX * c.parallax * 0.25;
    const x = (((rawX + 130) % wrapW) + wrapW) % wrapW - 130;
    const y = c.baseY * vh - (mainCam.scrollY * c.parallax * 0.08) % (vh * 0.25);
    c.sprite.setPosition(Math.round(x), Math.round(Math.max(vh * (params.horizon + 0.03), Math.min(vh * 0.78, y))));
  }

  // 3) 고공 부유 비행선 + 고도 연동 2단 지상 그림자 + 선회 뱅킹 + 기류 잔상
  const player = scene.player;
  if (player) {
    const proj = projectWorldToMode7(mainCam, params, player.x, player.y);
    if (proj) {
      const liftEase = 1 - (1 - takeoffK) * (1 - takeoffK) * (1 - takeoffK);
      const groundScale = Math.max(0.75, proj.scale);
      const isGiantShip = isGiantAirshipCharsetTextureKey(player.texture.key);
      const shipScaleBase = isGiantShip ? Math.max(1.25, player.scaleX * 0.72) : Math.max(1.45, player.scaleX * 1.08);
      const baseShipScale = shipScaleBase * (0.86 + 0.14 * liftEase) * lerp(1.0, 1.12, hi);
      // 논리 캔버스 높이(vh) 비례 고도 오프셋 + 상단 잘림 방지 클램프
      const altitudePx = Math.round(vh * lerp(0.18, 0.25, hi) * liftEase);
      const bobWave = Math.sin(overlay.elapsedSec * lerp(3.2, 2.5, hi));
      const bobPx = bobWave * lerp(3.2, 4.2, hi) * liftEase;

      // 고공일수록 그림자가 더 넓게 확산되고 옅어져 수천 미터 아래 지면과의 고도 차를 전달한다.
      const shadowPulse = 1 - bobWave * 0.04;
      const shadowSpread = lerp(1.0, 1.4, hi) * (isGiantShip ? 1.65 : 1.0);
      const shadowScale = Math.max(0.65, groundScale * 0.85) * shadowPulse * shadowSpread;
      const shadowY = Math.round(proj.y + lerp(3, 8, hi));
      overlay.airshipShadowOuter.setVisible(true);
      overlay.airshipShadowOuter.setPosition(Math.round(proj.x), shadowY);
      overlay.airshipShadowOuter.setScale(shadowScale * 1.2, shadowScale * 0.95);
      overlay.airshipShadowOuter.setAlpha(lerp(0.24, 0.14, hi) * liftEase);
      overlay.airshipShadowOuter.setDepth(45000);

      overlay.airshipShadowInner.setVisible(true);
      overlay.airshipShadowInner.setPosition(Math.round(proj.x), shadowY);
      overlay.airshipShadowInner.setScale(shadowScale * lerp(1.0, 0.85, hi), shadowScale * 0.85);
      overlay.airshipShadowInner.setAlpha(lerp(0.42, 0.18, hi) * liftEase);
      overlay.airshipShadowInner.setDepth(45001);

      const shipX = Math.round(proj.x);
      const minShipY = Math.round(vh * 0.26);
      const shipY = Math.round(Math.max(minShipY, proj.y - altitudePx) + bobPx);
      if (overlay.airshipSprite.texture.key !== player.texture.key || overlay.airshipSprite.frame.name !== player.frame.name) {
        overlay.airshipSprite.setTexture(player.texture.key, player.frame.name);
      }
      overlay.airshipSprite.setVisible(true);
      overlay.airshipSprite.setPosition(shipX, shipY);
      overlay.airshipSprite.setScale(baseShipScale);
      overlay.airshipSprite.setRotation(overlay.bankRad);
      overlay.airshipSprite.setDepth(100000);

      const wakeLen = lerp(1.0, 1.45, hi) * (isGiantShip ? 1.45 : 1.0);
      for (let i = 0; i < overlay.airshipWake.length; i += 1) {
        const puff = overlay.airshipWake[i]!;
        const phase = (overlay.elapsedSec * lerp(2.4, 3.1, hi) + i * 0.33) % 1;
        const wx = shipX + overlay.driftDirX * (10 + phase * 24 * wakeLen) + Math.sin(overlay.elapsedSec * 5 + i) * 3;
        const wy = shipY - 6 + overlay.driftDirY * (6 + phase * 15 * wakeLen) + phase * 7;
        puff.setVisible(liftEase > 0.3);
        puff.setPosition(Math.round(wx), Math.round(wy));
        puff.setScale((0.7 + phase * 0.95) * wakeLen, 0.55 + phase * 0.55);
        puff.setAlpha((1 - phase) * lerp(0.34, 0.44, hi) * liftEase);
      }
    } else {
      overlay.airshipShadowOuter.setVisible(false);
      overlay.airshipShadowInner.setVisible(false);
      for (const puff of overlay.airshipWake) puff.setVisible(false);
      overlay.airshipSprite.setVisible(false);
    }
  }
  overlay.root.sort("depth");
}

function destroyMode7Overlay(scene: PlaySceneContext, state: Mode7State): void {
  const overlay = state.overlay;
  if (!overlay) return;
  state.overlay = null;
  const mainCam = scene.cameras?.main;
  const overlayBit = overlay.cam.id;
  if (mainCam) {
    if (overlay.hiddenTileKeys.size > 0) {
      setUpperStructureCellsCameraHidden(scene, mainCam.id, overlay.hiddenTileKeys, false);
    }
    if (scene.player) scene.player.cameraFilter &= ~mainCam.id;
  }
  for (const child of scene.children?.list ?? []) {
    if (typeof (child as { cameraFilter?: number }).cameraFilter === "number") {
      (child as { cameraFilter: number }).cameraFilter &= ~overlayBit;
    }
  }
  for (const st of overlay.structures) {
    st.shadow.destroy();
    st.sprite.destroy();
    if (scene.textures?.exists(st.textureKey)) scene.textures.remove(st.textureKey);
  }
  for (const c of overlay.clouds) c.sprite.destroy();
  if (overlay.cloudTextureKey && scene.textures?.exists(overlay.cloudTextureKey)) {
    scene.textures.remove(overlay.cloudTextureKey);
  }
  overlay.airshipShadowOuter.destroy();
  overlay.airshipShadowInner.destroy();
  for (const puff of overlay.airshipWake) puff.destroy();
  overlay.airshipSprite.destroy();
  overlay.root.destroy(true);
  const camMgr = scene.cameras as { remove?(cam: Phaser.Cameras.Scene2D.Camera, destroy?: boolean): void; cameras?: unknown[] } | undefined;
  if (camMgr && typeof camMgr.remove === "function" && (!Array.isArray(camMgr.cameras) || camMgr.cameras.includes(overlay.cam))) {
    camMgr.remove(overlay.cam, true);
  }
}

function detachFilter(scene: PlaySceneContext, state: Mode7State): void {
  clearAltitudeUiAndControls(state);
  destroyMode7Overlay(scene, state);
  const filter = state.filter;
  state.filter = null;
  const mainCam = scene.cameras?.main;
  if (mainCam) activeCameraBindings.delete(mainCam);
  if (filter?.camera) activeCameraBindings.delete(filter.camera);
  if (!filter) return;
  // 씬 shutdown 시 Phaser 4.2.1 이 cameras.main 을 먼저 파괴·비울 수 있으므로 살아 있는 카메라에서만 제거한다.
  const internal = mainCam?.filters?.internal;
  if (internal && typeof internal.remove === "function") {
    internal.remove(filter);
  }
}

/** 매 프레임 한 번. 비행 시점이 꺼져 있으면 평소 프레임 시간만 기록하고 돌아온다(비용 거의 0). */
export function updateMode7(scene: PlaySceneContext, deltaMs: number): void {
  let state = states.get(scene);
  const wanted = mode7Wanted(scene);
  if (!wanted && !state?.active) {
    if (deltaMs > 0 && deltaMs < 250) baselineMs.set(scene, baselineMs.has(scene) ? baselineMs.get(scene)! * 0.95 + deltaMs * 0.05 : deltaMs);
    return;
  }
  const camera = scene.cameras.main;
  if (!state) {
    state = {
      active: false,
      baseZoom: camera.zoom,
      filter: null,
      overlay: null,
      altitude: 0,
      targetAltitude: defaultTargetAltitude(),
      keyCleanup: null,
      hudEl: null,
      hudModeText: "",
      shaderOff: false,
      frames: 0,
      frameMsSum: 0,
    };
    states.set(scene, state);
    scene.events?.once?.("shutdown", () => {
      try {
        const s = states.get(scene);
        if (s) detachFilter(scene, s);
      } finally {
        states.delete(scene);
      }
    });
  }
  if (!wanted) {
    detachFilter(scene, state);
    state.active = false;
    state.altitude = 0;
    state.shaderOff = false;
    applyStoredCameraState(scene);
    return;
  }
  if (!state.active) {
    state.active = true;
    state.baseZoom = camera.zoom;
    state.altitude = 0;
    state.targetAltitude = defaultTargetAltitude();
    state.shaderOff = false;
    state.frames = 0;
    state.frameMsSum = 0;
  }

  // 연속 고도 보간 (이륙 0→1/2, E/Q 실시간 1↔2 부드러운 전환)
  const dt = Math.min(0.1, Math.max(0.008, (deltaMs || 16.7) / 1000));
  const rate = state.altitude < 1 ? 6.5 : 4.2;
  state.altitude += (state.targetAltitude - state.altitude) * (1 - Math.exp(-dt * rate));
  if (Math.abs(state.targetAltitude - state.altitude) < 0.002) state.altitude = state.targetAltitude;

  const hi = highBlend(state.altitude);
  const desired = state.baseZoom * lerp(ZOOM_LOW, ZOOM_HIGH, hi);
  if (Math.abs(camera.zoom - desired) > 1e-4) {
    camera.setZoom(desired);
    setBoundsForZoom(scene, camera);
  }
  attachAltitudeControls(scene, state);
  syncAltitudeHud(scene, state);

  if (state.shaderOff) return;
  if (!ensureFilterNode(scene)) {
    if (!warnedNoWebgl) {
      warnedNoWebgl = true;
      console.warn("[player] 비행 시점(모드7)은 WebGL 렌더러에서만 그려집니다 — 멀리 보기(줌 아웃)만 적용합니다.");
    }
    state.shaderOff = true;
    return;
  }
  if (!state.filter) {
    const filter = new (getLoadedPhaser()).Filters.Controller(camera, FILTER_NODE);
    camera.filters.internal.add(filter);
    state.filter = filter;
  }
  activeCameraBindings.set(camera, { scene, state });
  const contentRev = mapTileContentRevision(scene);
  if (
    !state.overlay
    || state.overlay.mapId !== scene.map.id
    || state.overlay.mapRef !== scene.map
    || state.overlay.tileContentRev !== contentRev
  ) {
    destroyMode7Overlay(scene, state);
    state.overlay = buildMode7Overlay(scene, contentRev);
  }
  if (state.overlay) stepOverlayMotion(scene, state.overlay, deltaMs);
  const params = updateCameraShaderParams(scene, camera, state.altitude);
  if (state.overlay) projectOverlayFromCamera(scene, state.overlay, params, state.altitude);

  // 비용 분기 — 켠 직후 MEASURE_FRAMES 프레임의 평균이 평소의 1.8배(최소 34ms)를 넘으면 필터를 끈다.
  if (state.frames < MEASURE_FRAMES && deltaMs > 0 && deltaMs < 250) {
    state.frames += 1;
    state.frameMsSum += deltaMs;
    if (state.frames === MEASURE_FRAMES) {
      const average = state.frameMsSum / MEASURE_FRAMES;
      const base = baselineMs.get(scene) ?? 16.7;
      if (average > Math.max(34, base * 1.8)) {
        detachFilter(scene, state);
        state.shaderOff = true;
        if (!warnedSlow) {
          warnedSlow = true;
          console.warn(`[player] 비행 시점(모드7) 필터가 프레임 시간을 ${base.toFixed(1)}ms → ${average.toFixed(1)}ms 로 늘려 끄고 멀리 보기만 남깁니다.`);
        }
      }
    }
  }
}

/** QA·진단용 — 지금 비행 시점이 어떤 상태인가. */
export function mode7Debug(scene: object): {
  readonly active: boolean;
  readonly filter: boolean;
  readonly structures: number;
  readonly altitude: number;
  readonly targetAltitude: number;
  readonly shaderOff: boolean;
  readonly avgMs: number | null;
  readonly baselineMs: number | null;
} {
  const state = states.get(scene);
  return {
    active: state?.active === true,
    filter: state?.filter != null,
    structures: state?.overlay?.structures.length ?? 0,
    altitude: state ? Number(state.altitude.toFixed(2)) : 0,
    targetAltitude: state?.targetAltitude ?? 0,
    shaderOff: state?.shaderOff === true,
    avgMs: state && state.frames > 0 ? state.frameMsSum / state.frames : null,
    baselineMs: baselineMs.get(scene) ?? null,
  };
}
