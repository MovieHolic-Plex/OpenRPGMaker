// 높이 지형(map.relief)의 화면 들림. 권위: 런타임(PlayScene)·편집기(EditScene)가 타일·캐릭터를 같은 값으로 올린다.
//
// 들림(lift) 단위는 「단」이다. 화면 px = 단 × 맵 칸 크기 (1단 = 벽 1칸, relief/types.ts).
// 칸 들림은 renderRelief 가 **실제로 그리는** 높이(effectiveHeights → prune)다 — 칠한 높이가 아니다.
// 그래야 타일이 그림의 윗면에 정확히 앉는다. 경사로 칸은 칸 중심의 오르막 위치로 보간하고, 계단은 디딤판 단으로 끊는다.
import { renderRelief, type ReliefRender, type ReliefRenderOptions, type ReliefSlope } from "./render";
import { RELIEF_TILE, type ReliefData } from "./types";
import { reliefGrids } from "./window";
import { hasRelief, reliefBridgeMask, reliefSlopes } from "./walk";
import { reliefFaceRows, reliefRampArt } from "./styles";
import { sheerArt } from "./sheerArt";
import { cutPieceFor } from "./cutPieces";
import { reliefState } from "./revision";

export interface ReliefLiftField {
  readonly width: number;
  readonly height: number;
  /** 칸 들림(단), elevation[y * width + x] */
  readonly elevation: Float32Array;
  readonly slopes: readonly ReliefSlope[];
  readonly slopeOwners: Int32Array;
  readonly maxLift: number;
  /** 북쪽(y=0 위)으로 가장 많이 돌출한 높이(단). reliefTopOverhangPx O(1) 조회용. */
  readonly topOverhang: number;
  /** 깎아지른(sheer) 양식에서 남쪽 끝 전체가 위로 들려 맵 아래쪽에 남는 연장 여백(단). reliefBottomInsetPx O(1) 조회용. */
  readonly bottomInset: number;
}

const fields = new WeakMap<ReliefData, { signature: number; field: ReliefLiftField }>();

/** relief → 칸 들림 표. 같은 relief 객체면 다시 계산하지 않는다(런타임은 매 프레임 부른다). */
export function reliefLiftField(relief: ReliefData): ReliefLiftField {
  const signature = reliefState(relief).signature;
  const cached = fields.get(relief);
  if (cached?.signature === signature) return cached.field;
  // 깎아지른 양식(styles.ts sheer)은 단 하나를 앞면 faceRows 칸으로 그린다 — 들림도 같은 배(걷기·저장 단은 그대로)
  const K = reliefFaceRows(relief.style);
  const slopes = K > 1 ? reliefSlopes(relief).map((s) => ({ ...s, lo: s.lo * K, hi: s.hi * K })) : reliefSlopes(relief);
  const { width, height } = relief;
  const drawn = reliefGrids(relief).pruned;
  const elevation = new Float32Array(width * height);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) elevation[y * width + x] = (drawn[y]?.[x] ?? 0) * K;
  const slopeOwners = new Int32Array(width * height).fill(-1);
  let maxLift = 0;
  for (const [id, s] of slopes.entries()) {
    const len = s.dir === "n" || s.dir === "s" ? s.h : s.w;
    for (let y = s.y; y < s.y + s.h; y++) for (let x = s.x; x < s.x + s.w; x++) {
      // 낮은 끝에서 칸 중심까지 거리 / 경사로 길이 (render.ts slopeHeights 와 같은 축)
      const along = s.dir === "n" ? s.y + s.h - (y + 0.5) : s.dir === "s" ? y + 0.5 - s.y : s.dir === "w" ? s.x + s.w - (x + 0.5) : x + 0.5 - s.x;
      let t = along / len;
      // 계단은 칸 중심이 딛는 디딤판 단. 칸 중심이 디딤판 경계에 딱 걸리므로 부동소수 오차로 한 단 아래로 떨어지지 않게 한다.
      if (s.steps) t = Math.floor(t * s.steps + 1e-6) / s.steps;
      // 세로 이동 칸(사다리·덩굴): 바닥 타일·물건은 제 단(낮은 끝)에 둔다 — 캐릭터만 footLift 로 면을 따라 오른다
      elevation[y * width + x] = s.climb ? s.lo : s.lo + t * (s.hi - s.lo);
      slopeOwners[y * width + x] = id;
    }
  }
  const bridges = K > 1 ? reliefBridgeMask(relief) : undefined;
  let topOverhang = 0;
  let maxBottom = -Infinity;
  for (let y = 0; y < height; y++) {
    const rowOffset = y * width;
    for (let x = 0; x < width; x++) {
      const h = elevation[rowOffset + x] ?? 0;
      if (h > maxLift) maxLift = h;
      const over = h - y;
      if (over > topOverhang) topOverhang = over;
      if (K > 1) {
        const bottom = y + 1 - h;
        if (bottom > maxBottom) maxBottom = bottom;
        const deck = bridges?.[rowOffset + x] ?? 0;
        if (deck > 0) {
          const deckBottom = y + 1 - (deck - 1) * K;
          if (deckBottom > maxBottom) maxBottom = deckBottom;
        }
      }
    }
  }
  for (const s of slopes) {
    maxLift = Math.max(maxLift, s.hi);
    if (K > 1) maxBottom = Math.max(maxBottom, s.y + s.h - s.lo);
  }
  const bottomInset = K > 1 && Number.isFinite(maxBottom) ? Math.max(0, height - maxBottom) : 0;
  const field = { width, height, elevation, slopes, slopeOwners, maxLift, topOverhang, bottomInset };
  fields.set(relief, { signature, field });
  return field;
}

/**
 * 그 칸 바닥을 relief 그림이 직접 칠하는가. 매끈한 경사로는 렌더러가 비탈 한 면을 칠하므로
 * 하층 바닥 타일(잔디 240 등)을 그리지 않는다 — 칸마다 계단처럼 들린 타일이 비탈을 조각내지 않게. 통행은 타일 그대로.
 */
export function reliefPaintsCell(relief: ReliefData | undefined, x: number, y: number): boolean {
  if (!relief?.ramps) return false;
  const v = relief.ramps[y * relief.width + x] ?? 0;
  // 기본 경사로도 칸마다 들린 잔디 타일로 덮으면 계단처럼 쪼개진다. 비탈과 계단 모두 직접 그린다.
  return v >= 1 && v <= 8;
}

/** 양식을 고르지 않은 맵(기본 흙벽 + 풀 윗면)의 경사로 그림. 없으면 사람이 붙인 경사로가 절벽에 뚫린 구멍처럼 보인다. */
export const DEFAULT_RAMP_ART_STYLE = "grass-steps";

/** relief → renderRelief 옵션(편집기·플레이어·오프라인 렌더가 같은 값을 쓴다): 경사로·양식·경사로 도트·다리 판. */
export function reliefRenderOptions(relief: ReliefData, ground?: ReliefRenderOptions["ground"]): ReliefRenderOptions {
  const bridges = reliefBridgeMask(relief);
  if (reliefFaceRows(relief.style) > 1) return sheerRenderOptions(relief, ground, bridges);
  const slopes = reliefSlopes(relief), rampArt = reliefRampArt(relief.style ?? DEFAULT_RAMP_ART_STYLE);
  // 통째 조각(rampArt.pieces): 경사로마다 종류(코드 1~4 경사로·5~8 계단)·방향·크기·단 차로 고른다(겹친 계단은 정본 나눔으로 이어 붙임, cutPieces.ts)
  const slopeArt = rampArt?.pieces ? slopes.map((s) => {
    const code = relief.ramps?.[s.y * relief.width + s.x] ?? 0;
    return cutPieceFor(rampArt.pieces!, code > 4 ? "stairs" : "ramp", s.dir, s.w, s.h, s.hi - s.lo);
  }) : undefined;
  return { transparentGround: !ground, ground, slopes, style: relief.style, rampArt, ...(slopeArt?.some(Boolean) ? { slopeArt } : {}), ...(bridges ? { bridges } : {}) };
}

/**
 * 깎아지른 양식의 렌더 옵션: 세로 이동 칸(사다리·덩굴)은 비탈로 그리지 않고 면에 건 장치로(climbs), 북향 2칸 폭 계단은 깎은 돌계단 조각으로.
 * 경사로 번호(slopes 순서)는 climbs 를 뺀 목록 기준이다.
 */
function sheerRenderOptions(relief: ReliefData, ground: ReliefRenderOptions["ground"], bridges: Uint8Array | undefined): ReliefRenderOptions {
  const all = reliefSlopes(relief), slopes = all.filter((s) => !s.climb), climbs = all.filter((s) => !!s.climb), art = sheerArt(relief.style);
  const slopeArt = slopes.map((s) => (s.dir === "n" && s.w === 2 && (relief.ramps?.[s.y * relief.width + s.x] ?? 0) > 4 ? art.stairs[s.hi - s.lo] ?? null : null));
  return { transparentGround: !ground, ground, slopes, style: relief.style, ...(climbs.length ? { climbs } : {}), ...(slopeArt.some(Boolean) ? { slopeArt } : {}), ...(bridges ? { bridges } : {}), ...(relief.falls?.length ? { falls: relief.falls } : {}) };
}

/**
 * 두 relief 사이에 타일 자리가 달라지는 칸 — 칸 들림이 바뀌었거나 「경사로 도트가 바닥을 칠하는가」 가 바뀐 칸.
 * 편집기가 높이 붓 한 번마다 맵 전체 타일을 다시 만들지 않고 이 칸들의 타일만 다시 올리는 데 쓴다.
 * 맵 크기는 같다고 본다(크기가 바뀌면 호출부가 전체를 다시 그린다). 평지·relief 없음은 들림 0 이다.
 */
export function reliefTileSlotChangedCells(before: ReliefData | undefined, after: ReliefData | undefined, width: number, height: number, candidates?: readonly { x: number; y: number }[]): { x: number; y: number }[] {
  const a = hasRelief(before) ? reliefLiftField(before) : null;
  const b = hasRelief(after) ? reliefLiftField(after) : null;
  if (!a && !b && !before?.ramps && !after?.ramps) return [];
  const cells: { x: number; y: number }[] = [];
  const compare = (x: number, y: number) => {
    const liftBefore = a ? cellLift(a, x, y) : 0, liftAfter = b ? cellLift(b, x, y) : 0;
    if (liftBefore !== liftAfter || reliefPaintsCell(before, x, y) !== reliefPaintsCell(after, x, y)) cells.push({ x, y });
  };
  if (candidates) for (const { x, y } of candidates) compare(x, y);
  else for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) compare(x, y);
  return cells;
}

/** 칸 (x, y) 의 들림(단). 맵 밖은 0. */
export function cellLift(field: ReliefLiftField, x: number, y: number): number {
  if (x < 0 || y < 0 || x >= field.width || y >= field.height) return 0;
  return field.elevation[y * field.width + x] ?? 0;
}

/** Editor cell/decor placement uses the revision-aware presence check. Avoid
 * the runtime wrapper's older identity-only presence memo for mutable inputs. */
export function reliefCellLiftPx(relief: ReliefData | undefined, x: number, y: number, tileSize: number): number {
  return hasRelief(relief) ? cellLift(reliefLiftField(relief), x, y) * tileSize : 0;
}

/** Height under a character's physical foot, not under its logical cell centre. */
export function footLift(field: ReliefLiftField, x: number, y: number): number {
  const cx = Math.max(0, Math.min(field.width - 1, Math.floor(x))), cy = Math.max(0, Math.min(field.height - 1, Math.floor(y - 1e-7)));
  const s = field.slopes[field.slopeOwners[cy * field.width + cx]!];
  if (!s) return cellLift(field, cx, cy);
  const length = s.dir === "n" || s.dir === "s" ? s.h : s.w;
  const along = s.dir === "n" ? s.y + s.h - y : s.dir === "s" ? y - s.y : s.dir === "w" ? s.x + s.w - x : x - s.x;
  let t = Math.max(0, Math.min(1, along / length));
  if (s.steps) t = Math.floor(t * s.steps + 1e-6) / s.steps;
  return s.lo + t * (s.hi - s.lo);
}

/**
 * 3/4 투영(screenY = y − lift)에서 경사로 한 걸음의 화면 이동 속도 보정.
 * 논리 칸 시간만 쓰면 북향 경사로는 2~5배 급가속, 남향 경사로는 0.33~0.67배 급감속,
 * 동서 경사로 진입·탈출 걸음은 걸음 도중에 1.0x↔1.41x 로 속도가 튄다.
 * 화면 이동 거리(arc length)에 비례해 걸음 시간과 진행률을 맞춰 평지와 같은 화면 속도를 유지한다.
 */
export interface ReliefStepMotion {
  /** 평지 1칸 대비 화면 이동 거리 배수(평지 = 1). 기본 걸음 시간에 곱한다. */
  readonly durationFactor: number;
  /** 선형 시간 진행도 u∈[0,1] → 논리 칸 보간 비율 a∈[0,1]. 경사로 경계에서도 화면 속도를 균일하게 유지한다. */
  progress(u: number): number;
}

const identityProgress = (u: number): number => u;
export const IDENTITY_RELIEF_STEP_MOTION: ReliefStepMotion = { durationFactor: 1, progress: identityProgress };
/** 극단적인 역방향(남향) 1칸 경사로 등에서 화면 거리가 0에 가까워질 때의 최소 지속 시간 배수. */
export const MIN_RELIEF_STEP_DURATION_FACTOR = 0.2;

function pushIntegerCrossings(out: number[], v0: number, v1: number): void {
  const dv = v1 - v0;
  if (Math.abs(dv) < 1e-7) return;
  const lo = Math.min(v0, v1), hi = Math.max(v0, v1);
  for (let k = Math.floor(lo + 1e-7) + 1; k < hi - 1e-7; k += 1) {
    out.push((k - v0) / dv);
  }
}

/**
 * 칸 (fromX, fromY) → (toX, toY) 한 걸음의 화면 이동 거리 배수와 균속 진행률 함수.
 * 평지·경사로 옆 이동 등 들림 변화가 없으면 {@link IDENTITY_RELIEF_STEP_MOTION} 을 돌려준다.
 */
export function reliefStepMotion(
  field: ReliefLiftField,
  fromX: number,
  fromY: number,
  toX: number,
  toY: number,
  footOffsetX = 0.5,
): ReliefStepMotion {
  const dx = toX - fromX, dy = toY - fromY;
  const flatDist = Math.hypot(dx, dy);
  if (flatDist < 1e-7) return IDENTITY_RELIEF_STEP_MOTION;
  const x0 = fromX + footOffsetX, y0 = fromY + 1;
  const x1 = toX + footOffsetX, y1 = toY + 1;
  const rawKnots = [0, 1];
  pushIntegerCrossings(rawKnots, x0, x1);
  pushIntegerCrossings(rawKnots, y0, y1);
  rawKnots.sort((a, b) => a - b);
  const knots: number[] = [0];
  for (let i = 1; i < rawKnots.length; i += 1) {
    if (rawKnots[i]! - knots[knots.length - 1]! > 1e-7) knots.push(rawKnots[i]!);
  }
  if (knots[knots.length - 1]! < 1 - 1e-7) knots.push(1);
  else knots[knots.length - 1] = 1;

  const segDists: number[] = [];
  let totalScreenDist = 0;
  let hasSlopeChange = false;
  let hasDegenerateSeg = false;
  for (let i = 0; i < knots.length - 1; i += 1) {
    const a0 = knots[i]!, a1 = knots[i + 1]!, da = a1 - a0, am = (a0 + a1) * 0.5;
    const cx = Math.max(0, Math.min(field.width - 1, Math.floor(x0 + dx * am)));
    const cy = Math.max(0, Math.min(field.height - 1, Math.floor(y0 + dy * am - 1e-7)));
    const s = field.slopes[field.slopeOwners[cy * field.width + cx]!];
    let dz = 0;
    if (s) {
      const length = s.dir === "n" || s.dir === "s" ? s.h : s.w;
      const alongDelta = s.dir === "n" ? -dy * da : s.dir === "s" ? dy * da : s.dir === "w" ? -dx * da : dx * da;
      dz = (alongDelta / length) * (s.hi - s.lo);
    }
    if (Math.abs(dz) > 1e-6) hasSlopeChange = true;
    const dist = Math.hypot(dx * da, dy * da - dz);
    if (dist < 1e-6) hasDegenerateSeg = true;
    segDists.push(dist);
    totalScreenDist += dist;
  }
  if (!hasSlopeChange) return IDENTITY_RELIEF_STEP_MOTION;
  const durationFactor = Math.max(MIN_RELIEF_STEP_DURATION_FACTOR, totalScreenDist / flatDist);
  if (segDists.length <= 1 || hasDegenerateSeg || totalScreenDist < 1e-6) {
    return { durationFactor, progress: identityProgress };
  }
  // 모든 구간의 화면 속도(dist / da)가 같으면 선형 진행과 동일하다.
  const firstRate = segDists[0]! / (knots[1]! - knots[0]!);
  let uniform = true;
  for (let i = 1; i < segDists.length; i += 1) {
    const rate = segDists[i]! / (knots[i + 1]! - knots[i]!);
    if (Math.abs(rate - firstRate) > 1e-5) { uniform = false; break; }
  }
  if (uniform) return { durationFactor, progress: identityProgress };
  const cumU: number[] = [0];
  let acc = 0;
  for (const dist of segDists) { acc += dist; cumU.push(acc / totalScreenDist); }
  cumU[cumU.length - 1] = 1;
  return {
    durationFactor,
    progress(u: number): number {
      if (u <= 0) return 0;
      if (u >= 1) return 1;
      for (let i = 0; i < segDists.length; i += 1) {
        const u0 = cumU[i]!, u1 = cumU[i + 1]!;
        if (u <= u1 || i === segDists.length - 1) {
          const span = u1 - u0;
          const local = span > 1e-9 ? (u - u0) / span : 0;
          return knots[i]! + (knots[i + 1]! - knots[i]!) * local;
        }
      }
      return u;
    },
  };
}

/** Pick the visible surface pixel. A small padded column uses the same diagonal/ramp geometry as rendering. */
export function reliefPickPoint(relief: ReliefData, worldX: number, worldY: number, tileSize: number): { x: number; y: number; face: "top" | "wall" } | undefined {
  const x = worldX / tileSize, y = worldY / tileSize;
  if (x < 0 || x >= relief.width) return undefined;
  const field = reliefLiftField(relief), grids = reliefGrids(relief), pad = Math.ceil(field.maxLift) * RELIEF_TILE;
  const cx = Math.max(0, Math.floor(x) - 3), right = Math.min(relief.width, Math.floor(x) + 4);
  const cy = Math.max(0, Math.floor(y) - 3), bottom = Math.min(relief.height, Math.floor(y + field.maxLift) + 4);
  if (bottom <= cy) return undefined;
  const crop = (g: number[][]) => g.slice(cy, bottom).map(row => row.slice(cx, right));
  const render = renderRelief(crop(grids.eff), { ...reliefRenderOptions(relief), window: {
    cx, cy, pad, PW: relief.width * RELIEF_TILE, SH: relief.height * RELIEF_TILE + pad, pruned: crop(grids.pruned),
  } });
  const px = Math.floor((x - cx) * RELIEF_TILE), py = Math.floor((y - cy) * RELIEF_TILE + pad);
  if (px < 0 || py < 0 || px >= render.PW || py >= render.SH) return undefined;
  const i = py * render.PW + px, source = render.src[i]!;
  return source < 0 ? undefined : { x: cx + source % (right - cx), y: cy + Math.floor(source / (right - cx)), face: render.kind[i] === 0 ? "top" : "wall" };
}

/**
 * 실수 칸 좌표(걷는 중·트윈 중 위치)의 들림(단). 네 이웃 칸 들림의 쌍선형 보간 — 정수 좌표면 cellLift 와 같다.
 * 걸음은 같은 단 또는 경사로 축으로만 이어지므로(walk.ts) 보간이 절벽을 가로지르지 않는다.
 */
export function pointLift(field: ReliefLiftField, fx: number, fy: number): number {
  const cx = Math.max(0, Math.min(field.width - 1, fx)), cy = Math.max(0, Math.min(field.height - 1, fy));
  const x0 = Math.floor(cx), y0 = Math.floor(cy), tx = cx - x0, ty = cy - y0;
  const a = cellLift(field, x0, y0), b = cellLift(field, Math.min(field.width - 1, x0 + 1), y0);
  const c = cellLift(field, x0, Math.min(field.height - 1, y0 + 1)), d = cellLift(field, Math.min(field.width - 1, x0 + 1), Math.min(field.height - 1, y0 + 1));
  return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty;
}

/** Always content verified, including a shallow draft alias before publication.
 * 단·경사로·벽면 장식 전부를 담는 32비트 서명. 타일 계층 재생성 판정·편집기 렌더 키에 쓴다. */
export function reliefSignature(relief: ReliefData | undefined): number {
  if (!relief) return 0;
  return reliefState(relief, true).signature;
}

/** Committed read path only. The binder must expose an authoritative writer
 * revision; unbound/draft input still gets content verification. */
export function reliefReadSignature(relief: ReliefData | undefined): number {
  return relief ? reliefState(relief).signature : 0;
}

/** 윗면(단 > 0, 불투명)은 그 줄 타일 **밑**, 벽·0단 발치 그늘·윗단 가장자리 선은 그 줄 타일 **위**에 그린다. */
export type ReliefStripPart = "under" | "over";

const partOf = (render: ReliefRender, i: number): ReliefStripPart => (render.kind[i] === 0 && (render.nativeGround || render.lev[i] > 0 && !render.overSlope?.[i] && !render.edge[i]) ? "under" : "over");

/**
 * 맵 한 줄(row)이 그린 절벽 화소 중 part 에 속하는 것만 잘라 낸 띠. 좌표는 renderRelief 16px 그림 좌표 — 월드 y 는 y - pad.
 * 화소가 없는 줄은 띠가 없다.
 */
export interface ReliefRowStrip {
  readonly row: number;
  readonly part: ReliefStripPart;
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly rgba: Uint8ClampedArray;
}

export function reliefRowStrips(render: ReliefRender, mapWidth: number, part: ReliefStripPart): ReliefRowStrip[] {
  const { PW, SH, pad, src, rgba } = render;
  const rows = (SH - pad) / RELIEF_TILE;
  const x0 = new Int32Array(rows).fill(PW), y0 = new Int32Array(rows).fill(SH), x1 = new Int32Array(rows).fill(-1), y1 = new Int32Array(rows).fill(-1);
  const take = (i: number) => src[i] >= 0 && rgba[i * 4 + 3] > 0 && partOf(render, i) === part;
  for (let i = 0; i < src.length; i++) {
    if (!take(i)) continue;
    const r = Math.floor(src[i] / mapWidth), sx = i % PW, sy = (i / PW) | 0;
    if (sx < x0[r]) x0[r] = sx;
    if (sx > x1[r]) x1[r] = sx;
    if (sy < y0[r]) y0[r] = sy;
    if (sy > y1[r]) y1[r] = sy;
  }
  const out: ReliefRowStrip[] = [];
  for (let r = 0; r < rows; r++) {
    if (x1[r] < 0) continue;
    const w = x1[r] - x0[r] + 1, h = y1[r] - y0[r] + 1, strip = new Uint8ClampedArray(w * h * 4);
    for (let sy = y0[r]; sy <= y1[r]; sy++) for (let sx = x0[r]; sx <= x1[r]; sx++) {
      const i = sy * PW + sx;
      if (!take(i) || Math.floor(src[i] / mapWidth) !== r) continue;
      const o = ((sy - y0[r]) * w + (sx - x0[r])) * 4;
      strip[o] = rgba[i * 4]; strip[o + 1] = rgba[i * 4 + 1]; strip[o + 2] = rgba[i * 4 + 2]; strip[o + 3] = rgba[i * 4 + 3];
    }
    out.push({ row: r, part, x: x0[r], y: y0[r], w, h, rgba: strip });
  }
  return out;
}

/** 편집기용 한 장: 벽·발치 그늘만 남기고 윗면은 비운다(윗면은 들린 타일이 덮는다). */
export function reliefOverRgba(render: ReliefRender): Uint8ClampedArray {
  const out = new Uint8ClampedArray(render.rgba);
  for (let i = 0; i < render.src.length; i++) if (partOf(render, i) === "under") out[i * 4 + 3] = 0;
  return out;
}

/**
 * 들림 없는 땅 좌표 (x, groundY) 를 눌렀을 때 화면에 실제로 보이는 칸 — 그 칸의 윗면인지 남쪽 벽인지.
 * 3/4 시점에서 높은 칸은 북쪽으로 올라가 그려지므로, 남쪽(앞) 칸부터 거슬러 올라가며 처음 덮는 것을 고른다.
 * 편집기 높이 붓·지형지물이 「보이는 그 언덕」을 집게 한다. relief 가 없으면 그 칸의 윗면이다.
 */
export function reliefPickCell(relief: ReliefData | undefined, x: number, groundY: number): { x: number; y: number; face: "top" | "wall" } {
  if (!relief || !hasRelief(relief) || x < 0 || x >= relief.width) return { x, y: groundY, face: "top" };
  const field = reliefLiftField(relief);
  const maxLift = field.maxLift;
  const fy = groundY + 0.5;
  for (let y = Math.min(relief.height - 1, groundY + Math.ceil(maxLift) + 1); y >= Math.max(0, groundY); y--) {
    const lift = cellLift(field, x, y), top = y - lift;
    if (fy >= top && fy < top + 1) return { x, y, face: "top" };
    const southLift = y + 1 < relief.height ? cellLift(field, x, y + 1) : 0;
    if (lift > southLift && fy >= top + 1 && fy < y + 1 - southLift) return { x, y, face: "wall" };
  }
  return { x, y: groundY, face: "top" };
}
