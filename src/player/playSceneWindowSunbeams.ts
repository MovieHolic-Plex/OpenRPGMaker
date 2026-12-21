import type Phaser from "phaser";
import { isPassable } from "@/project/collision";
import { ensureLightingState } from "@/project/lightingRules";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import type { GameMap, Project } from "@/project/types";
import type { PlaySceneContext } from "./playSceneTypes";

type WindowDir = "N" | "W" | "E" | "S";

interface WindowAperture {
  readonly dir: WindowDir;
  readonly x: number;
  readonly y: number;
  readonly span: number;
}

interface BeamBox {
  readonly x0: number;
  readonly y0: number;
  readonly dx: number;
  readonly dy: number;
  readonly spreadX: number;
  readonly spreadY: number;
}

interface SunbeamState {
  mapId: string;
  textureKey: string;
  beamImage: Phaser.GameObjects.Image;
  moteGraphics: Phaser.GameObjects.Graphics;
  beams: BeamBox[];
}

const states = new WeakMap<PlaySceneContext, SunbeamState>();
let nextSerial = 1;

const SUNBEAM_DEPTH = 799_950;
const WIN_ID_RE = /^win-([NWES])-(-?\d+)-(-?\d+)-(\d+)-/u;
const NIGHT_TILESETS = new Set(["gothic_manor", "cyberpunk_city", "occult_zombie"]);

function hash01(index: number, salt: number): number {
  let v = Math.imul(index + salt, 1597334677);
  v = Math.imul(v ^ (v >>> 16), 2246822519);
  return ((v ^ (v >>> 13)) >>> 0) / 4294967296;
}

function isIndoorMap(map: GameMap): boolean {
  const role = (map as unknown as { mapRole?: string }).mapRole;
  return map.climate?.mode === "indoor" || role === "interior" || map.tilesetId === "atlas_biome_interior";
}

function collectMapWindows(map: GameMap): WindowAperture[] {
  const sources = map.defaultLighting?.sources ?? [];
  const out: WindowAperture[] = [];
  const seen = new Set<string>();
  for (const src of sources) {
    const m = WIN_ID_RE.exec(src.id ?? "");
    if (!m) continue;
    const dir = m[1] as WindowDir;
    const x = Number(m[2]);
    const y = Number(m[3]);
    const span = Math.max(1, Number(m[4]));
    const key = `${dir}:${x}:${y}`;
    if (seen.has(key)) continue;
    seen.add(key);
    out.push({ dir, x, y, span });
  }
  return out;
}

function fillQuad(
  ctx: CanvasRenderingContext2D,
  pts: readonly [readonly [number, number], readonly [number, number], readonly [number, number], readonly [number, number]],
  style: CanvasGradient | string,
): void {
  ctx.beginPath();
  ctx.moveTo(pts[0][0], pts[0][1]);
  ctx.lineTo(pts[1][0], pts[1][1]);
  ctx.lineTo(pts[2][0], pts[2][1]);
  ctx.lineTo(pts[3][0], pts[3][1]);
  ctx.closePath();
  ctx.fillStyle = style;
  ctx.fill();
}

function makeRayGradient(
  ctx: CanvasRenderingContext2D,
  x0: number,
  y0: number,
  x1: number,
  y1: number,
  rgb: string,
  peakAlpha: number,
): CanvasGradient {
  const g = ctx.createLinearGradient(x0, y0, x1, y1);
  g.addColorStop(0, `rgba(${rgb},${peakAlpha.toFixed(4)})`);
  g.addColorStop(0.22, `rgba(${rgb},${(peakAlpha * 0.72).toFixed(4)})`);
  g.addColorStop(0.58, `rgba(${rgb},${(peakAlpha * 0.32).toFixed(4)})`);
  g.addColorStop(0.86, `rgba(${rgb},${(peakAlpha * 0.09).toFixed(4)})`);
  g.addColorStop(1, `rgba(${rgb},0)`);
  return g;
}

function paintWindowSunbeams(
  canvas: HTMLCanvasElement,
  project: Project,
  map: GameMap,
  windows: readonly WindowAperture[],
  tileSize: number,
  scale: number,
  isMoonlight: boolean,
): BeamBox[] {
  const S = tileSize * scale;
  const W = map.width;
  const H = map.height;
  canvas.width = Math.max(1, Math.round(W * S));
  canvas.height = Math.max(1, Math.round(H * S));
  const ctx = canvas.getContext("2d");
  if (!ctx) return [];
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  // 1) Clip strictly to indoor room floor + north wall faces (+ each window's own sash slit)
  //    so volumetric sunbeams never bleed onto dark '#' ceiling/partition tops or map margins.
  const passGrid = new Uint8Array(W * H);
  for (let y = 0; y < H; y += 1) {
    for (let x = 0; x < W; x += 1) {
      if (isPassable(project, map, x, y)) passGrid[y * W + x] = 1;
    }
  }
  ctx.save();
  ctx.beginPath();
  for (let y = 0; y < H; y += 1) {
    for (let x = 0; x < W; x += 1) {
      const floorHere = passGrid[y * W + x] === 1;
      const wallFaceAboveFloor =
        (y + 1 < H && passGrid[(y + 1) * W + x] === 1) ||
        (y + 2 < H && passGrid[(y + 2) * W + x] === 1);
      if (floorHere || wallFaceAboveFloor) {
        ctx.rect(x * S, y * S, S, S);
      }
    }
  }
  for (const win of windows) {
    if (win.dir === "W") ctx.rect((win.x + 0.45) * S, win.y * S, 0.65 * S, win.span * S);
    else if (win.dir === "E") ctx.rect((win.x - 0.1) * S, win.y * S, 0.65 * S, win.span * S);
    else if (win.dir === "S") ctx.rect(win.x * S, (win.y - 0.1) * S, win.span * S, 0.65 * S);
    else ctx.rect(win.x * S, win.y * S, win.span * S, 2 * S);
  }
  ctx.clip();

  const rgbCore = isMoonlight ? "180,210,255" : "255,244,196";
  const rgbWarm = isMoonlight ? "150,190,255" : "255,232,164";
  const peak = isMoonlight ? 0.14 : 0.24;
  const haloPeak = isMoonlight ? 0.05 : 0.085;
  const boxes: BeamBox[] = [];

  for (const win of windows) {
    if (win.dir === "W") {
      const ox = (win.x + 0.86) * S;
      const oy0 = (win.y + 0.16) * S;
      const oy1 = (win.y + win.span - 0.16) * S;
      const reachX = 3.55 * S;
      const slantY = 0.78 * S;

      // Soft glass sill bloom
      const bloom = ctx.createRadialGradient(ox, (oy0 + oy1) * 0.5, 0, ox, (oy0 + oy1) * 0.5, 1.05 * S);
      bloom.addColorStop(0, `rgba(${rgbCore},${(peak * 0.78).toFixed(4)})`);
      bloom.addColorStop(1, `rgba(${rgbCore},0)`);
      ctx.fillStyle = bloom;
      ctx.fillRect(ox - 0.35 * S, oy0 - 0.3 * S, 1.45 * S, (oy1 - oy0) + 0.6 * S);

      // Wide outer halo
      fillQuad(
        ctx,
        [
          [ox, oy0 - 0.08 * S],
          [ox + reachX, oy0 + slantY - 0.26 * S],
          [ox + reachX, oy1 + slantY + 0.34 * S],
          [ox, oy1 + 0.08 * S],
        ],
        makeRayGradient(ctx, ox, (oy0 + oy1) * 0.5, ox + reachX, (oy0 + oy1) * 0.5 + slantY, rgbWarm, haloPeak),
      );

      // Upper & lower window-pane rays separated by center mullion shadow
      const midY = (oy0 + oy1) * 0.5;
      const gap = 0.075 * S;
      for (const [p0, p1, f0, f1] of [
        [oy0, midY - gap, oy0 + slantY - 0.1 * S, midY + slantY - gap * 1.25],
        [midY + gap, oy1, midY + slantY + gap * 1.25, oy1 + slantY + 0.16 * S],
      ] as const) {
        fillQuad(
          ctx,
          [
            [ox, p0],
            [ox + reachX, f0],
            [ox + reachX, f1],
            [ox, p1],
          ],
          makeRayGradient(ctx, ox, (p0 + p1) * 0.5, ox + reachX, (f0 + f1) * 0.5, rgbCore, peak),
        );
      }

      boxes.push({
        x0: (win.x + 1.0) * tileSize,
        y0: (win.y + 0.25) * tileSize,
        dx: 3.1 * tileSize,
        dy: 0.72 * tileSize,
        spreadX: 0.25 * tileSize,
        spreadY: (win.span - 0.45) * tileSize,
      });
    } else if (win.dir === "E") {
      const ox = (win.x + 0.14) * S;
      const oy0 = (win.y + 0.16) * S;
      const oy1 = (win.y + win.span - 0.16) * S;
      const reachX = -3.55 * S;
      const slantY = 0.78 * S;

      const bloom = ctx.createRadialGradient(ox, (oy0 + oy1) * 0.5, 0, ox, (oy0 + oy1) * 0.5, 1.05 * S);
      bloom.addColorStop(0, `rgba(${rgbCore},${(peak * 0.78).toFixed(4)})`);
      bloom.addColorStop(1, `rgba(${rgbCore},0)`);
      ctx.fillStyle = bloom;
      ctx.fillRect(ox - 1.1 * S, oy0 - 0.3 * S, 1.45 * S, (oy1 - oy0) + 0.6 * S);

      fillQuad(
        ctx,
        [
          [ox, oy0 - 0.08 * S],
          [ox + reachX, oy0 + slantY - 0.26 * S],
          [ox + reachX, oy1 + slantY + 0.34 * S],
          [ox, oy1 + 0.08 * S],
        ],
        makeRayGradient(ctx, ox, (oy0 + oy1) * 0.5, ox + reachX, (oy0 + oy1) * 0.5 + slantY, rgbWarm, haloPeak),
      );

      const midY = (oy0 + oy1) * 0.5;
      const gap = 0.075 * S;
      for (const [p0, p1, f0, f1] of [
        [oy0, midY - gap, oy0 + slantY - 0.1 * S, midY + slantY - gap * 1.25],
        [midY + gap, oy1, midY + slantY + gap * 1.25, oy1 + slantY + 0.16 * S],
      ] as const) {
        fillQuad(
          ctx,
          [
            [ox, p0],
            [ox + reachX, f0],
            [ox + reachX, f1],
            [ox, p1],
          ],
          makeRayGradient(ctx, ox, (p0 + p1) * 0.5, ox + reachX, (f0 + f1) * 0.5, rgbCore, peak),
        );
      }

      boxes.push({
        x0: (win.x - 0.05) * tileSize,
        y0: (win.y + 0.25) * tileSize,
        dx: -3.1 * tileSize,
        dy: 0.72 * tileSize,
        spreadX: 0.25 * tileSize,
        spreadY: (win.span - 0.45) * tileSize,
      });
    } else if (win.dir === "S") {
      const ox0 = (win.x + 0.14) * S;
      const ox1 = (win.x + win.span - 0.14) * S;
      const oy = (win.y + 0.14) * S;
      const reachY = -2.65 * S;
      const slantX = 0.34 * S;

      const bloom = ctx.createRadialGradient((ox0 + ox1) * 0.5, oy, 0, (ox0 + ox1) * 0.5, oy, 1.15 * S);
      bloom.addColorStop(0, `rgba(${rgbCore},${(peak * 0.76).toFixed(4)})`);
      bloom.addColorStop(1, `rgba(${rgbCore},0)`);
      ctx.fillStyle = bloom;
      ctx.fillRect(ox0 - 0.25 * S, oy - 1.15 * S, (ox1 - ox0) + 0.5 * S, 1.45 * S);

      fillQuad(
        ctx,
        [
          [ox0 - 0.08 * S, oy],
          [ox1 + 0.08 * S, oy],
          [ox1 + slantX + 0.28 * S, oy + reachY],
          [ox0 + slantX - 0.22 * S, oy + reachY],
        ],
        makeRayGradient(ctx, (ox0 + ox1) * 0.5, oy, (ox0 + ox1) * 0.5 + slantX, oy + reachY, rgbWarm, haloPeak),
      );

      const midX = (ox0 + ox1) * 0.5;
      const gap = 0.075 * S;
      for (const [p0, p1, f0, f1] of [
        [ox0, midX - gap, ox0 + slantX - 0.12 * S, midX + slantX - gap * 1.2],
        [midX + gap, ox1, midX + slantX + gap * 1.2, ox1 + slantX + 0.14 * S],
      ] as const) {
        fillQuad(
          ctx,
          [
            [p0, oy],
            [p1, oy],
            [f1, oy + reachY],
            [f0, oy + reachY],
          ],
          makeRayGradient(ctx, (p0 + p1) * 0.5, oy, (f0 + f1) * 0.5, oy + reachY, rgbCore, peak),
        );
      }

      boxes.push({
        x0: (win.x + 0.2) * tileSize,
        y0: (win.y - 0.05) * tileSize,
        dx: 0.3 * tileSize,
        dy: -2.25 * tileSize,
        spreadX: (win.span - 0.4) * tileSize,
        spreadY: 0.2 * tileSize,
      });
    } else {
      // North wall window ('N'): streams diagonally down the wall face and 2.5 tiles across the indoor floor
      const ox0 = (win.x + 0.14) * S;
      const ox1 = (win.x + win.span - 0.14) * S;
      const oy = (win.y + 0.32) * S;
      const reachY = 3.55 * S;
      const slantX = 0.72 * S;

      fillQuad(
        ctx,
        [
          [ox0 - 0.06 * S, oy],
          [ox1 + 0.06 * S, oy],
          [ox1 + slantX + 0.32 * S, oy + reachY],
          [ox0 + slantX - 0.18 * S, oy + reachY],
        ],
        makeRayGradient(ctx, (ox0 + ox1) * 0.5, oy, (ox0 + ox1) * 0.5 + slantX, oy + reachY, rgbWarm, haloPeak * 0.92),
      );

      if (win.span >= 2) {
        const midX = (ox0 + ox1) * 0.5;
        const gap = 0.07 * S;
        for (const [p0, p1, f0, f1] of [
          [ox0, midX - gap, ox0 + slantX - 0.1 * S, midX + slantX - gap * 1.2],
          [midX + gap, ox1, midX + slantX + gap * 1.2, ox1 + slantX + 0.15 * S],
        ] as const) {
          fillQuad(
            ctx,
            [
              [p0, oy],
              [p1, oy],
              [f1, oy + reachY],
              [f0, oy + reachY],
            ],
            makeRayGradient(ctx, (p0 + p1) * 0.5, oy, (f0 + f1) * 0.5, oy + reachY, rgbCore, peak * 0.88),
          );
        }
      } else {
        fillQuad(
          ctx,
          [
            [ox0, oy],
            [ox1, oy],
            [ox1 + slantX + 0.14 * S, oy + reachY],
            [ox0 + slantX - 0.1 * S, oy + reachY],
          ],
          makeRayGradient(ctx, (ox0 + ox1) * 0.5, oy, (ox0 + ox1) * 0.5 + slantX, oy + reachY, rgbCore, peak * 0.88),
        );
      }

      boxes.push({
        x0: (win.x + 0.2) * tileSize,
        y0: (win.y + 0.6) * tileSize,
        dx: 0.65 * tileSize,
        dy: 2.8 * tileSize,
        spreadX: (win.span - 0.35) * tileSize,
        spreadY: 0.2 * tileSize,
      });
    }
  }

  ctx.restore();
  return boxes;
}

function destroySunbeamState(scene: PlaySceneContext, state: SunbeamState): void {
  state.beamImage.destroy();
  state.moteGraphics.destroy();
  if (scene.textures.exists(state.textureKey)) {
    scene.textures.remove(state.textureKey);
  }
}

/**
 * 실내 창문(북·서·동·남 4방향)에서 방 안으로 비스듬히 쏟아지는 볼류메트릭 햇살 빛줄기와
 * 빛줄기 속에서만 반짝이며 유영하는 미세 먼지 입자를 월드 좌표계(ADD 블렌드)로 렌더링한다.
 */
export function syncWindowSunbeams(scene: PlaySceneContext): void {
  const map = scene.map;
  const project = store.getCurrent();
  let state = states.get(scene);

  if (!map || !project || !isIndoorMap(map)) {
    if (state) {
      state.beamImage.setVisible(false);
      state.moteGraphics.clear().setVisible(false);
    }
    return;
  }

  const lighting = ensureLightingState(scene.session);
  const isMoonlight = NIGHT_TILESETS.has(map.tilesetId) || lighting.ambient >= 0.38;
  const mapKey = `${map.id}|${isMoonlight ? "moon" : "sun"}`;

  if (!state || state.mapId !== mapKey) {
    if (state) {
      destroySunbeamState(scene, state);
      states.delete(scene);
      state = undefined;
    }
    const windows = collectMapWindows(map);
    if (windows.length === 0) return;

    const tileSize = mapTileSize(map);
    const maxDimPx = Math.max(map.width, map.height) * tileSize;
    const scale = maxDimPx <= 768 ? 3 : maxDimPx <= 1152 ? 2 : 1;
    const textureKey = `__oprn_win_sunbeams_${nextSerial++}`;
    const canvasTex = scene.textures.createCanvas(
      textureKey,
      Math.max(1, map.width * tileSize * scale),
      Math.max(1, map.height * tileSize * scale),
    );
    if (!canvasTex) return;
    const beams = paintWindowSunbeams(canvasTex.canvas, project, map, windows, tileSize, scale, isMoonlight);
    canvasTex.refresh();

    const beamImage = scene.add
      .image(0, 0, textureKey)
      .setOrigin(0, 0)
      .setScale(1 / scale)
      .setDepth(SUNBEAM_DEPTH)
      .setBlendMode("ADD");
    const moteGraphics = scene.add
      .graphics()
      .setDepth(SUNBEAM_DEPTH + 1)
      .setBlendMode("ADD");

    const created: SunbeamState = { mapId: mapKey, textureKey, beamImage, moteGraphics, beams };
    states.set(scene, created);
    state = created;

    scene.events?.once("shutdown", () => {
      const cur = states.get(scene);
      if (cur) {
        destroySunbeamState(scene, cur);
        states.delete(scene);
      }
    });
  }

  // 어두운 암전·심야 상태에서는 햇살 강도를 자연스럽게 낮춘다.
  const dimFactor = lighting.ambient >= 0.55 ? 0.22 : lighting.ambient >= 0.38 ? 0.55 : 1.0;
  const t = (scene.weatherClockMs ?? 0) / 1000;
  const breathe = 0.93 + 0.07 * Math.sin(t * 0.85);
  state.beamImage.setVisible(true).setAlpha(breathe * dimFactor);

  // 빛줄기 사다리꼴 내부에서만 유영하는 황금빛 햇살 먼지 입자 (창문당 4개)
  const g = state.moteGraphics;
  g.clear().setVisible(dimFactor > 0.25);
  if (dimFactor <= 0.25) return;

  const moteColor = isMoonlight ? 0xc8e0ff : 0xfff3c4;
  for (let bIdx = 0; bIdx < state.beams.length; bIdx += 1) {
    const b = state.beams[bIdx]!;
    for (let m = 0; m < 4; m += 1) {
      const seed = bIdx * 17 + m * 5;
      const uBase = hash01(seed, 11);
      const vBase = hash01(seed, 29);
      const phase = hash01(seed, 53) * Math.PI * 2;
      const speed = 0.045 + hash01(seed, 71) * 0.035;
      const u = (uBase + t * speed) % 1;
      const v = 0.12 + 0.76 * ((vBase + Math.sin(t * 0.55 + phase) * 0.08 + 1) % 1);
      const px = b.x0 + b.dx * u + b.spreadX * v + Math.sin(t * 0.9 + phase) * 1.4;
      const py = b.y0 + b.dy * u + b.spreadY * v - Math.cos(t * 0.7 + phase) * 1.1;
      // 빛줄기 시작과 끝에서 부드럽게 사라지도록 종 모양 곡선 + 반짝임 적용
      const envelope = Math.sin(Math.PI * Math.min(1, Math.max(0, u)));
      const twinkle = 0.35 + 0.65 * Math.pow(0.5 + 0.5 * Math.sin(t * 1.65 + phase), 2);
      const alpha = 0.46 * envelope * twinkle * dimFactor;
      if (alpha < 0.04) continue;
      const r = 0.55 + hash01(seed, 97) * 0.45;
      g.fillStyle(moteColor, alpha * 0.28).fillCircle(px, py, r * 2.1);
      g.fillStyle(0xfffbe6, alpha).fillCircle(px, py, r);
    }
  }
}
