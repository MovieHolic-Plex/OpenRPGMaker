import type Phaser from "phaser";
import { getTileset, isPassable, tileAt } from "@/project/collision";
import { ensureLightingState } from "@/project/lightingRules";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import type { GameMap, Project, TilesetDef } from "@/project/types";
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

function makeVeilGradient(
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
  g.addColorStop(0.42, `rgba(${rgb},${(peakAlpha * 0.72).toFixed(4)})`);
  g.addColorStop(0.82, `rgba(${rgb},${(peakAlpha * 0.28).toFixed(4)})`);
  g.addColorStop(1, `rgba(${rgb},0)`);
  return g;
}

function makeFloorPatchGradient(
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
  g.addColorStop(0.55, `rgba(${rgb},${(peakAlpha * 0.90).toFixed(4)})`);
  g.addColorStop(1, `rgba(${rgb},${(peakAlpha * 0.74).toFixed(4)})`);
  return g;
}

function isBaseFloorCell(tileset: TilesetDef | null, project: Project, map: GameMap, x: number, y: number): boolean {
  if (tileset) {
    const base = tileAt(map, x, y).lower;
    if (base >= 0 && base < tileset.passability.length) {
      const p = tileset.passability[base];
      if (p) return Boolean(p.up || p.down || p.left || p.right);
    }
  }
  return isPassable(project, map, x, y);
}

function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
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

  // 1) 건축 바닥 마스크(가구 아래 바닥 포함, '#' 천장·외벽·세로 칸막이·북벽 입면 제외)
  const tileset = getTileset(project, map);
  const floorGrid = new Uint8Array(W * H);
  for (let y = 0; y < H; y += 1) {
    for (let x = 0; x < W; x += 1) {
      if (isBaseFloorCell(tileset, project, map, x, y)) floorGrid[y * W + x] = 1;
    }
  }

  const rgbCore = isMoonlight ? "182,212,255" : "255,244,196";
  const rgbWarm = isMoonlight ? "152,192,255" : "255,233,168";
  const veilPeak = isMoonlight ? 0.056 : 0.094;
  const patchPeak = isMoonlight ? 0.125 : 0.215;
  const patchBloom = isMoonlight ? 0.042 : 0.072;
  const boxes: BeamBox[] = [];

  // 2) Phase A — 공기 중 은은한 45°(↖→↘) 평행 빛결 베일 + 창턱 잔광 (실내 벽면+바닥 클리핑)
  //    방식 A (Stardew Valley / Chrono Trigger 표준, azimuth 315°):
  //    - 북창('N')·서창('W'): 원뿔 확산 없이 폭이 일정한 45° 우하향(↘) 평행 공기 베일
  //    - 남창('S')·동창('E'): 위(↗)·왼쪽(←)으로 역주행하는 직사 빔 없이 창턱 반사 잔광만 부여
  ctx.save();
  ctx.beginPath();
  for (let y = 0; y < H; y += 1) {
    for (let x = 0; x < W; x += 1) {
      const floorHere = floorGrid[y * W + x] === 1;
      const wallFaceAboveFloor =
        (y + 1 < H && floorGrid[(y + 1) * W + x] === 1) ||
        (y + 2 < H && floorGrid[(y + 2) * W + x] === 1);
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

  for (const win of windows) {
    if (win.dir === "W") {
      const ox = (win.x + 0.88) * S;
      const oy0 = (win.y + 0.16) * S;
      const oy1 = (win.y + win.span - 0.16) * S;
      const midY = (oy0 + oy1) * 0.5;
      const dropX = 1.92 * S;
      const dropY = 1.72 * S;

      // 창틀 바로 안쪽의 은은한 유리 테두리 빛번짐
      const sillGlow = ctx.createRadialGradient(ox, midY, 0, ox, midY, 0.74 * S);
      sillGlow.addColorStop(0, `rgba(${rgbCore},${(isMoonlight ? 0.08 : 0.135).toFixed(4)})`);
      sillGlow.addColorStop(1, `rgba(${rgbCore},0)`);
      ctx.fillStyle = sillGlow;
      ctx.fillRect(ox - 0.25 * S, oy0 - 0.18 * S, 0.98 * S, (oy1 - oy0) + 0.36 * S);

      // 수평 손전등 대신 ~45° 우하향(↘)으로 평행하게 떨어지는 공기 빛결 베일 (상·하 2분할)
      const gap = 0.075 * S;
      for (const [p0, p1] of [
        [oy0, midY - gap],
        [midY + gap, oy1],
      ] as const) {
        fillQuad(
          ctx,
          [
            [ox, p0],
            [ox + dropX, p0 + dropY],
            [ox + dropX, p1 + dropY],
            [ox, p1],
          ],
          makeVeilGradient(ctx, ox, (p0 + p1) * 0.5, ox + dropX, (p0 + p1) * 0.5 + dropY, rgbWarm, veilPeak),
        );
      }

      boxes.push({
        x0: (win.x + 1.0) * tileSize,
        y0: (win.y + 0.32) * tileSize,
        dx: 1.78 * tileSize,
        dy: 1.62 * tileSize,
        spreadX: 0.22 * tileSize,
        spreadY: (win.span - 0.45) * tileSize,
      });
    } else if (win.dir === "E") {
      // 동쪽 벽 창문('E'): 왼쪽으로 역주행하는 빛줄기 없이 유리창 안쪽 창턱 하늘 반사광만 남김
      const ox = (win.x + 0.12) * S;
      const oy0 = (win.y + 0.18) * S;
      const oy1 = (win.y + win.span - 0.18) * S;
      const rgbSky = isMoonlight ? "160,195,255" : "220,238,255";
      const skyGlow = ctx.createRadialGradient(ox, (oy0 + oy1) * 0.5, 0, ox, (oy0 + oy1) * 0.5, 0.72 * S);
      skyGlow.addColorStop(0, `rgba(${rgbSky},${(isMoonlight ? 0.05 : 0.088).toFixed(4)})`);
      skyGlow.addColorStop(0.55, `rgba(${rgbSky},${(isMoonlight ? 0.02 : 0.034).toFixed(4)})`);
      skyGlow.addColorStop(1, `rgba(${rgbSky},0)`);
      ctx.fillStyle = skyGlow;
      ctx.fillRect(ox - 0.74 * S, oy0 - 0.18 * S, 0.92 * S, (oy1 - oy0) + 0.36 * S);
    } else if (win.dir === "S") {
      // 남쪽 벽 창문('S'): 위(↗)로 중력을 거슬러 역주행하는 빔 없이 창턱 바닥 가장자리에만 부드러운 낮 반사 잔광 부여
      const ox0 = (win.x + 0.12) * S;
      const ox1 = (win.x + win.span - 0.12) * S;
      const oy = (win.y + 0.04) * S;
      const sillGrad = ctx.createLinearGradient(0, oy, 0, oy - 0.62 * S);
      sillGrad.addColorStop(0, `rgba(${rgbWarm},${(isMoonlight ? 0.052 : 0.095).toFixed(4)})`);
      sillGrad.addColorStop(0.52, `rgba(${rgbWarm},${(isMoonlight ? 0.022 : 0.038).toFixed(4)})`);
      sillGrad.addColorStop(1, `rgba(${rgbWarm},0)`);
      ctx.fillStyle = sillGrad;
      ctx.fillRect(ox0, oy - 0.64 * S, ox1 - ox0, 0.68 * S);
    } else {
      // 북쪽 벽 창문('N'): 좌상→우하 45°(↘)로 폭 변화 없이 평행하게 내려앉는 공기 빛결 베일
      const ox0 = (win.x + 0.14) * S;
      const ox1 = (win.x + win.span - 0.14) * S;
      const oy = (win.y + 0.34) * S;
      const endY = (win.y + 3.40) * S;
      const shiftX = 1.56 * S;

      const panes: readonly (readonly [number, number])[] =
        win.span >= 2
          ? [
              [ox0, (ox0 + ox1) * 0.5 - 0.072 * S],
              [(ox0 + ox1) * 0.5 + 0.072 * S, ox1],
            ]
          : [[ox0, ox1]];

      for (const [p0, p1] of panes) {
        fillQuad(
          ctx,
          [
            [p0, oy],
            [p1, oy],
            [p1 + shiftX, endY],
            [p0 + shiftX, endY],
          ],
          makeVeilGradient(ctx, (p0 + p1) * 0.5, oy, (p0 + p1) * 0.5 + shiftX, endY, rgbWarm, veilPeak),
        );
      }

      boxes.push({
        x0: (win.x + 0.28) * tileSize,
        y0: (win.y + 0.82) * tileSize,
        dx: 1.48 * tileSize,
        dy: 2.38 * tileSize,
        spreadX: (win.span - 0.35) * tileSize,
        spreadY: 0.18 * tileSize,
      });
    }
  }
  ctx.restore();

  // 3) Phase B — 바닥 위에 또렷하게 맺히는 4분할 평행사변형 창살 반사 패치 (오직 건축 바닥 floorGrid === 1 에만 클리핑!)
  ctx.save();
  ctx.beginPath();
  for (let y = 0; y < H; y += 1) {
    for (let x = 0; x < W; x += 1) {
      if (floorGrid[y * W + x] === 1) {
        ctx.rect(x * S, y * S, S, S);
      }
    }
  }
  ctx.clip();

  for (const win of windows) {
    if (win.dir === "N") {
      const ox0 = (win.x + 0.14) * S;
      const ox1 = (win.x + win.span - 0.14) * S;
      const fy0 = (win.y + 2.18) * S;
      const fy1 = (win.y + 3.44) * S;
      const sx0 = 0.68 * S;
      const sx1 = 1.58 * S;

      // 바닥 패치 둘레의 부드러운 온기 번짐
      const pad = 0.12 * S;
      fillQuad(
        ctx,
        [
          [ox0 + sx0 - pad, fy0 - pad * 0.7],
          [ox1 + sx0 + pad, fy0 - pad * 0.7],
          [ox1 + sx1 + pad, fy1 + pad * 0.7],
          [ox0 + sx1 - pad, fy1 + pad * 0.7],
        ],
        `rgba(${rgbWarm},${patchBloom.toFixed(4)})`,
      );

      // 십자(+) 창살 그림자로 나뉜 2×2(또는 1×2) 평행사변형 바닥 채광 패치
      const cols: readonly (readonly [number, number])[] =
        win.span >= 2
          ? [
              [ox0, (ox0 + ox1) * 0.5 - 0.075 * S],
              [(ox0 + ox1) * 0.5 + 0.075 * S, ox1],
            ]
          : [[ox0, ox1]];
      const rows: readonly (readonly [number, number])[] = [
        [0, 0.445],
        [0.555, 1],
      ];
      const grad = makeFloorPatchGradient(
        ctx,
        (ox0 + ox1) * 0.5 + sx0,
        fy0,
        (ox0 + ox1) * 0.5 + sx1,
        fy1,
        rgbCore,
        patchPeak,
      );
      for (const [c0, c1] of cols) {
        for (const [t0, t1] of rows) {
          const yA = lerp(fy0, fy1, t0);
          const yB = lerp(fy0, fy1, t1);
          const sA = lerp(sx0, sx1, t0);
          const sB = lerp(sx0, sx1, t1);
          fillQuad(
            ctx,
            [
              [c0 + sA, yA],
              [c1 + sA, yA],
              [c1 + sB, yB],
              [c0 + sB, yB],
            ],
            grad,
          );
        }
      }
    } else if (win.dir === "W") {
      const ox = (win.x + 0.88) * S;
      const oy0 = (win.y + 0.16) * S;
      const oy1 = (win.y + win.span - 0.16) * S;
      const px0 = ox + 0.40 * S;
      const px1 = ox + 1.92 * S;
      const dy0 = 0.36 * S;
      const dy1 = 1.72 * S;

      // 바닥 패치 둘레의 부드러운 온기 번짐
      const pad = 0.11 * S;
      fillQuad(
        ctx,
        [
          [px0 - pad * 0.7, oy0 + dy0 - pad],
          [px1 + pad * 0.7, oy0 + dy1 - pad],
          [px1 + pad * 0.7, oy1 + dy1 + pad],
          [px0 - pad * 0.7, oy1 + dy0 + pad],
        ],
        `rgba(${rgbWarm},${patchBloom.toFixed(4)})`,
      );

      // 십자(+) 창살 그림자로 나뉜 2×2 평행사변형 바닥 채광 패치 (45° 우하향 ↘)
      const midY = (oy0 + oy1) * 0.5;
      const gapY = 0.078 * S;
      const panesY: readonly (readonly [number, number])[] =
        win.span >= 2
          ? [
              [oy0, midY - gapY],
              [midY + gapY, oy1],
            ]
          : [[oy0, oy1]];
      const colsT: readonly (readonly [number, number])[] = [
        [0, 0.445],
        [0.555, 1],
      ];
      const grad = makeFloorPatchGradient(
        ctx,
        px0,
        midY + dy0,
        px1,
        midY + dy1,
        rgbCore,
        patchPeak,
      );
      for (const [py0, py1] of panesY) {
        for (const [t0, t1] of colsT) {
          const xA = lerp(px0, px1, t0);
          const xB = lerp(px0, px1, t1);
          const dA = lerp(dy0, dy1, t0);
          const dB = lerp(dy0, dy1, t1);
          fillQuad(
            ctx,
            [
              [xA, py0 + dA],
              [xB, py0 + dB],
              [xB, py1 + dB],
              [xA, py1 + dA],
            ],
            grad,
          );
        }
      }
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
