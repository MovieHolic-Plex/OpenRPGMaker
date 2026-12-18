import type Phaser from "phaser";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import type { GameMap, Project, TilesetDef } from "@/project/types";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import { boardedVehicleId, isWaterTagged } from "@/project/vehicles";
import { tileCategoriesForTile } from "@/project/tilesetPalette";
import { passageMarkForTile } from "@/project/tilesetPassage";
import { resolvePostFx, type PostFxPresetId } from "@/project/postFx";
import { MAP_LOWER_LAYER_DEPTH } from "@/player/characterDepth";
import { characterBaseOrigin } from "@/player/characterOrigin";
import { reliefFieldOf } from "@/player/reliefStrips";
import { RELIEF_LIFTED_SHADOW_DEPTH, reliefRowDepth, spriteReliefLiftPx } from "@/player/playSceneRelief";
import { cellLift, type ReliefLiftField } from "@/project/relief/screen";
import { reliefBridgeMask } from "@/project/relief/walk";

/**
 * 수면·용암·온천·독늪 타일 미세 도트 디테일 + 물가 캐릭터 Y반전 반사 렌더러.
 *
 * - 과한 파티클·블룸 오버레이 없이 타일 격자 안쪽에만 1~2px 정수 도트로 간헐적 잔디테일을 찍는다:
 *   · 일반 물(강·수로·연못): 미세 윤슬 + 교각/다리 아랫변 1px 물거품 + 드문 1px 물방울 잔파문 + 물가 반사
 *   · 급류·파도: 물거품 점멸 + 교각 아랫변 물거품 + 물가 반사
 *   · 온천수: 간헐적 2px 기포 톡 + 1×2px 도트 김 상승 + 물가 반사
 *   · 용암·마그마: 물 윤슬·캐릭터 거울반사 차단 + 내부 칸에서 드물게 부풀어 톡 터지는 2~4px 주황·금빛 도트 기포
 *   · 독늪·산성 점액: 거울반사 차단 + 내부 칸에서 드물게 올라와 꺼지는 연두 도트 기포
 *   · 붉은 일식 심연수: 검붉은 수면 위 드문 1px 심홍 잔파문
 */

export const LIQUID_NONE = 0;
export const LIQUID_WATER = 1;
export const LIQUID_RAPID = 2;
export const LIQUID_HOTSPRING = 3;
export const LIQUID_LAVA = 4;
export const LIQUID_TOXIC = 5;
export const LIQUID_CRIMSON = 6;
export const LIQUID_WATERFALL = 7;

export type LiquidKind =
  | typeof LIQUID_NONE
  | typeof LIQUID_WATER
  | typeof LIQUID_RAPID
  | typeof LIQUID_HOTSPRING
  | typeof LIQUID_LAVA
  | typeof LIQUID_TOXIC
  | typeof LIQUID_CRIMSON
  | typeof LIQUID_WATERFALL;

type WaterFxState = {
  mapId: string;
  tilesetRef: TilesetDef | undefined;
  overrideSig: string;
  liquidMask: Uint8Array;
  coveredMask: Uint8Array;
  width: number;
  height: number;
  hasAnyLiquid: boolean;
  shimmerGraphics: Phaser.GameObjects.Graphics | null;
  reflectionSprites: Phaser.GameObjects.Sprite[];
  bridgeMaskField: ReliefLiftField | null;
  bridgeMask: Uint8Array | undefined;
  lastTick: number;
};

export interface WaterReflectionPlayerInput {
  readonly x: number;
  readonly y: number;
  readonly visible?: boolean;
  readonly alpha?: number;
  readonly scaleX?: number;
  readonly scaleY?: number;
  readonly flipX?: boolean;
  readonly originX?: number;
  readonly originY?: number;
  readonly width?: number;
  readonly height?: number;
  readonly frameWidth?: number;
  readonly frameHeight?: number;
}

export interface WaterReflectionSlice {
  readonly waterRow: number;
  readonly depth: number;
  readonly x: number;
  readonly y: number;
  readonly originX: number;
  readonly originY: number;
  readonly scaleX: number;
  readonly scaleY: number;
  readonly flipX: boolean;
  readonly flipY: boolean;
  readonly alpha: number;
  readonly cropX: number;
  readonly cropY: number;
  readonly cropW: number;
  readonly cropH: number;
}

const REFLECT_SCALE_Y = 0.82;
const REFLECT_BASE_ALPHA = 0.3;
const REFLECT_WATER_GAP_PX = 2;
const REFLECT_ELEVATION_EPS = 0.05;

function isReflectiveLiquid(kind: number | undefined): boolean {
  return kind === LIQUID_WATER || kind === LIQUID_RAPID || kind === LIQUID_HOTSPRING;
}

/**
 * 물가 캐릭터 Y반전 반사의 수면-클리핑 조각(행별 연속 수면 구간)을 계산한다.
 * - 직접 남쪽 인접(`pty + 1`)에 같은 높이의 노출 수면이 있을 때만 생성(2칸 앞 마른 길 오발동·순간 점프 차단).
 * - 다리 위·비행선/배 탑승·절벽 높이 차에서는 차단.
 * - 각 수면 행의 실제 노출 수면 칸과 교집합으로 crop 을 잘라 육지·건너편 둑·좌우 호안·다리 침범을 0px 로 막는다.
 */
export function computeWaterReflectionSlices(input: {
  readonly map: Pick<GameMap, "width" | "height" | "relief">;
  readonly size: number;
  readonly liquidMask: Uint8Array;
  readonly coveredMask: Uint8Array;
  readonly player: WaterReflectionPlayerInput;
  readonly baseOrigin?: { readonly x: number; readonly y: number };
  readonly boardedVehicle?: string | null;
  readonly tick: number;
  readonly reliefField?: ReliefLiftField | null;
  readonly playerLiftPx?: number;
  readonly bridges?: Uint8Array;
}): WaterReflectionSlice[] {
  const { map, size, liquidMask, coveredMask, player, tick } = input;
  if (player.visible === false || input.boardedVehicle) return [];
  const playerAlpha = player.alpha ?? 1;
  if (playerAlpha < 0.05) return [];

  const frameW = player.frameWidth ?? player.width ?? size;
  const frameH = player.frameHeight ?? player.height ?? size;
  if (!(frameW > 0) || !(frameH > 0)) return [];

  const ptx = Math.floor(player.x / size);
  const pty = Math.floor((player.y - 1) / size);
  if (ptx < 0 || pty < 0 || ptx >= map.width || pty >= map.height) return [];

  const bridges = input.bridges;
  const pIdx = pty * map.width + ptx;
  // 다리(수면 위 덮개 또는 relief 다리) 위에서는 반사를 띄우지 않는다.
  if ((liquidMask[pIdx] !== LIQUID_NONE && coveredMask[pIdx] === 1) || (bridges?.[pIdx] ?? 0) > 0) {
    return [];
  }

  const reliefField = input.reliefField ?? null;
  const playerLiftPx = input.playerLiftPx ?? 0;
  const playerLift = playerLiftPx / size;
  const footScreenY = player.y - playerLiftPx;

  const reflectsAt = (tx: number, ty: number): boolean => {
    if (tx < 0 || ty < 0 || tx >= map.width || ty >= map.height) return false;
    const i = ty * map.width + tx;
    if (coveredMask[i] || (bridges?.[i] ?? 0) > 0) return false;
    if (!isReflectiveLiquid(liquidMask[i])) return false;
    if (reliefField && Math.abs(cellLift(reliefField, tx, ty) - playerLift) >= REFLECT_ELEVATION_EPS) {
      return false;
    }
    return true;
  };

  // 바로 남쪽 행(pty + 1)에 플레이어 발 폭과 닿는 수면이 있어야 반사한다(2칸 앞 마른 길 오발동 방지).
  const adjColMin = Math.floor((player.x - size * 0.4) / size);
  const adjColMax = Math.floor((player.x + size * 0.4) / size);
  let hasAdjacentWater = false;
  for (let tx = adjColMin; tx <= adjColMax; tx += 1) {
    if (reflectsAt(tx, pty + 1)) {
      hasAdjacentWater = true;
      break;
    }
  }
  if (!hasAdjacentWater) return [];

  const baseOrigin = input.baseOrigin ?? { x: 0.5, y: 1 };
  const absScaleX = Math.abs(player.scaleX ?? 1) || 1;
  const absScaleY = Math.abs(player.scaleY ?? 1) || 1;
  const reflectScaleY = absScaleY * REFLECT_SCALE_Y;
  const flipX = Boolean(player.flipX) !== ((player.scaleX ?? 1) < 0);

  // 점프 중 originY 상승분은 체공 높이로 환산해 반사를 아래로 밀고 알파를 감쇠한다.
  const currentOriginY = player.originY ?? baseOrigin.y;
  const hopLiftPx = Math.max(0, (currentOriginY - baseOrigin.y) * frameH * absScaleY);
  const hopFade = Math.max(0, 1 - hopLiftPx / (size * 1.5));
  const alpha = REFLECT_BASE_ALPHA * playerAlpha * hopFade;
  if (alpha < 0.02) return [];

  // 8fps 정수 픽셀 스냅 물결(비정수 흔들림으로 도트가 흐려지는 문제 제거).
  const rippleX = Math.round(Math.sin(tick * 0.45) * 0.75);
  const displayW = frameW * absScaleX;
  const displayH = frameH * reflectScaleY;
  // 저작된 발 앵커가 프레임 바닥 위(baseOrigin.y < 1)에 있을 때 뒤집힌 발 위치가 아래로 밀리지 않도록 보정한다.
  const anchorOffsetY = (1 - baseOrigin.y) * displayH;
  const refX = Math.round(player.x) + rippleX;
  const refY = Math.round(footScreenY + REFLECT_WATER_GAP_PX + hopLiftPx - anchorOffsetY);

  const refLeft = refX - displayW * baseOrigin.x;
  const refRight = refLeft + displayW;
  const refTop = refY;
  const refBottom = refTop + displayH;

  const rowMin = Math.max(pty + 1, Math.floor((refTop + playerLiftPx) / size));
  const rowMax = Math.min(map.height - 1, Math.floor((refBottom - 1e-4 + playerLiftPx) / size));
  const colMin = Math.max(0, Math.floor(refLeft / size));
  const colMax = Math.min(map.width - 1, Math.floor((refRight - 1e-4) / size));
  if (rowMin > rowMax || colMin > colMax) return [];

  const slices: WaterReflectionSlice[] = [];
  for (let ty = pty + 1; ty <= rowMax; ty += 1) {
    // 행 전체에 수면이 하나도 없으면(1칸 개울 건너편 육지 등) 그 아래 다른 연못으로 건너뛰지 않도록 중단한다.
    let rowHasWater = false;
    for (let tx = colMin; tx <= colMax; tx += 1) {
      if (reflectsAt(tx, ty)) {
        rowHasWater = true;
        break;
      }
    }
    if (!rowHasWater) break;
    if (ty < rowMin) continue;

    const rowTop = ty * size - playerLiftPx;
    const rowBottom = (ty + 1) * size - playerLiftPx;
    const clipT = Math.max(refTop, rowTop);
    const clipB = Math.min(refBottom, rowBottom);
    if (clipB - clipT < 1) continue;

    const depth = reliefField
      ? reliefRowDepth(ty, size, RELIEF_LIFTED_SHADOW_DEPTH + 0.01)
      : MAP_LOWER_LAYER_DEPTH + 0.8;

    let tx = colMin;
    while (tx <= colMax) {
      if (!reflectsAt(tx, ty)) {
        tx += 1;
        continue;
      }
      const runStart = tx;
      while (tx + 1 <= colMax && reflectsAt(tx + 1, ty)) tx += 1;
      const runEnd = tx;
      tx += 1;

      const clipL = Math.max(refLeft, runStart * size);
      const clipR = Math.min(refRight, (runEnd + 1) * size);
      if (clipR - clipL < 1) continue;

      // Phaser 4.2.1 WebGL(TransformerImage)과 CanvasRenderer 의 flipY+setCrop 좌표 차이를 피하기 위해
      // flipX/flipY 는 false, origin=(0,0) 으로 고정하고 음수 scale 로 반전한다.
      // 이 경우 두 렌더러 모두 로컬 [cropX..cropX+cropW] × [cropY..cropY+cropH] 를 정확히 [clipL..clipR] × [clipT..clipB] 에 사상한다.
      const uL = Math.max(0, (clipL - refLeft) / absScaleX);
      const uR = Math.min(frameW, (clipR - refLeft) / absScaleX);
      const uT = Math.max(0, (clipT - refTop) / reflectScaleY);
      const uB = Math.min(frameH, (clipB - refTop) / reflectScaleY);
      const cropW = uR - uL;
      const cropH = uB - uT;
      if (cropW < 0.5 || cropH < 0.5) continue;

      const cropX = flipX ? frameW - uR : uL;
      const cropY = frameH - uB;
      const spriteX = flipX ? refRight : refLeft;
      const spriteY = refBottom;

      slices.push({
        waterRow: ty,
        depth,
        x: spriteX,
        y: spriteY,
        originX: 0,
        originY: 0,
        scaleX: flipX ? -absScaleX : absScaleX,
        scaleY: -reflectScaleY,
        flipX: false,
        flipY: false,
        alpha,
        cropX,
        cropY,
        cropW,
        cropH,
      });
    }
  }

  return slices;
}

const states = new WeakMap<object, WaterFxState>();
const tilesetLiquidCache = new WeakMap<TilesetDef, Map<number, LiquidKind>>();

const LAVA_RE = /(?:용암|마그마|불바다|(?<![a-z])(?:lava|magma)(?![a-z]))/iu;
const CRIMSON_RE = /(?:일식|심연수|핏빛|(?<![a-z])(?:crimson|eclipse)(?![a-z]))/iu;
const TOXIC_RE = /(?:독늪|독성|독물|맹독|산성|점액|(?<![a-z])(?:poison|acid|toxic|slime)(?![a-z]))/iu;
const HOTSPRING_RE = /(?:온천|노천온천|(?<![a-z])(?:hotspring|hot[\s_-]?spring|onsen)(?![a-z]))/iu;
const WATERFALL_RE = /(?:폭포|낙수|(?<![a-z])(?:waterfall|cascade|water[\s_-]?fall)(?![a-z]))/iu;
const RAPID_RE = /(?:급류|폭류|파도|포말|(?<![a-z])(?:rapid|rapids|torrent|surf|waves)(?![a-z]))/iu;

export function classifyLiquidText(text: string): LiquidKind {
  if (!text) return LIQUID_NONE;
  if (LAVA_RE.test(text)) return LIQUID_LAVA;
  if (CRIMSON_RE.test(text)) return LIQUID_CRIMSON;
  if (TOXIC_RE.test(text)) return LIQUID_TOXIC;
  if (HOTSPRING_RE.test(text)) return LIQUID_HOTSPRING;
  if (WATERFALL_RE.test(text)) return LIQUID_WATERFALL;
  if (RAPID_RE.test(text)) return LIQUID_RAPID;
  return LIQUID_NONE;
}

export function liquidMapForTileset(tileset: TilesetDef | undefined): Map<number, LiquidKind> {
  if (!tileset) return new Map();
  const cached = tilesetLiquidCache.get(tileset);
  if (cached) return cached;

  const byTile = new Map<number, LiquidKind>();
  for (const group of tileset.autotileGroups ?? []) {
    const kind = classifyLiquidText(`${group.id} ${group.name ?? ""}`);
    if (kind === LIQUID_NONE) continue;
    for (const tid of group.memberTileIds ?? []) if (tid >= 0) byTile.set(tid, kind);
    for (const tid of Object.values(group.variantMap ?? {})) if (tid >= 0) byTile.set(tid, kind);
    for (const row of group.interiorVariants ?? []) {
      for (const tid of row) if (tid >= 0) byTile.set(tid, kind);
    }
  }

  const meta = (tileset as { tileMeta?: unknown }).tileMeta;
  if (meta && typeof meta === "object") {
    const entries = Array.isArray(meta)
      ? meta.map((v, idx) => [idx, v] as const)
      : Object.entries(meta as Record<string, unknown>).map(([k, v]) => [Number(k), v] as const);
    for (const [tid, raw] of entries) {
      if (!Number.isFinite(tid) || tid < 0 || !raw || typeof raw !== "object") continue;
      if (byTile.has(tid)) continue;
      const entry = raw as { label?: string; tags?: readonly string[]; role?: string };
      // 건조 실내 마루·다다미·벽·지붕 타일이 테마 태그("온천" 등) 때문에 물결·기포로 애니메이션되지 않도록 차단한다(rom4-26).
      if (entry.role && entry.role !== "water" && entry.role !== "hazard") continue;
      if (/(?:바닥|마루|복도|다다미|벽|지붕|창문|계단|난간|기둥|floor|wood|tatami|wall|roof|window|stair|deck|plank)/iu.test(entry.label ?? "")) continue;
      const kind = classifyLiquidText(`${entry.label ?? ""} ${(entry.tags ?? []).join(" ")}`);
      if (kind !== LIQUID_NONE) byTile.set(tid, kind);
    }
  }

  const anims = (tileset as { tileAnimations?: Record<string, { frames?: readonly number[] }> }).tileAnimations;
  if (anims && typeof anims === "object") {
    for (const [baseKey, spec] of Object.entries(anims)) {
      const baseTid = Number(baseKey);
      const frames = spec?.frames ?? [];
      let kind = byTile.get(baseTid) ?? LIQUID_NONE;
      if (kind === LIQUID_NONE) {
        for (const f of frames) {
          const fk = byTile.get(f);
          if (fk) {
            kind = fk;
            break;
          }
        }
      }
      if (kind !== LIQUID_NONE) {
        if (Number.isFinite(baseTid) && baseTid >= 0) byTile.set(baseTid, kind);
        for (const f of frames) if (f >= 0) byTile.set(f, kind);
      }
    }
  }

  tilesetLiquidCache.set(tileset, byTile);
  return byTile;
}

/** 수관·지붕 처마 같은 공중 ★ 오버레이는 수면을 덮지 않으므로 다리·교각 판정에서 제외한다. */
function isSurfaceCoverTile(tileset: TilesetDef | undefined, tile: number): boolean {
  if (tile < 0) return false;
  if (!tileset) return true;
  return passageMarkForTile(tileset, tile) !== "star";
}

function mapOverrideSignature(scene: PlaySceneContext, mapId: string): string {
  const ov = scene.session?.mapOverrides?.[mapId as keyof NonNullable<PlaySceneContext["session"]>["mapOverrides"]];
  if (!ov) return "";
  const lo = ov.lower ? Object.entries(ov.lower).map(([k, v]) => `${k}:${v}`).join(",") : "";
  const up = ov.upper ? Object.entries(ov.upper).map(([k, v]) => `${k}:${v}`).join(",") : "";
  return lo || up ? `${lo}|${up}` : "";
}

function buildWaterMask(
  project: Project,
  map: GameMap,
  session: PlaySceneContext["session"] | undefined,
): { liquidMask: Uint8Array; coveredMask: Uint8Array; hasAnyLiquid: boolean } {
  const total = map.width * map.height;
  const liquidMask = new Uint8Array(total);
  const coveredMask = new Uint8Array(total);
  const depths = map.terrainDesign?.waterDepth;
  const tileset = project.tilesets[map.tilesetId];
  const byTile = liquidMapForTileset(tileset);
  const ov = session?.mapOverrides?.[map.id];
  const lowerOv = ov?.lower;
  const upperOv = ov?.upper;
  let hasAnyLiquid = false;

  for (let y = 0; y < map.height; y += 1) {
    for (let x = 0; x < map.width; x += 1) {
      const idx = y * map.width + x;
      const hasLowerOverride = Boolean(lowerOv && idx in lowerOv);
      const lowerTile = hasLowerOverride ? (lowerOv![idx] ?? -1) : (map.lowerTiles[idx] ?? -1);
      const loOvTile = map.lowerOverlayTiles?.[idx] ?? -1;
      const upTile = upperOv && idx in upperOv ? (upperOv[idx] ?? -1) : (map.upperTiles?.[idx] ?? -1);

      const upperLiquid: LiquidKind = upTile >= 0 ? (byTile.get(upTile) ?? LIQUID_NONE) : LIQUID_NONE;
      if (upperLiquid !== LIQUID_WATERFALL && (isSurfaceCoverTile(tileset, loOvTile) || isSurfaceCoverTile(tileset, upTile))) {
        coveredMask[idx] = 1;
      }

      let kind: LiquidKind =
        upperLiquid === LIQUID_WATERFALL
          ? LIQUID_WATERFALL
          : lowerTile >= 0
            ? (byTile.get(lowerTile) ?? LIQUID_NONE)
            : LIQUID_NONE;
      if (kind === LIQUID_NONE) {
        let isWater = !hasLowerOverride && ((depths?.[idx] ?? 0) > 0 || isWaterTagged(project, map, x, y));
        if (!isWater && tileset && lowerTile > 0) {
          if (tileCategoriesForTile(tileset, lowerTile).includes("water")) {
            isWater = true;
          }
        }
        if (isWater) kind = LIQUID_WATER;
      }

      if (kind !== LIQUID_NONE) {
        liquidMask[idx] = kind;
        hasAnyLiquid = true;
      }
    }
  }
  return { liquidMask, coveredMask, hasAnyLiquid };
}

function shimmerTintForPreset(preset: PostFxPresetId): { color: number; alpha: number; reflectTint: number } {
  switch (preset) {
    case "hd2d-warm":
    case "eastern-ink":
      return { color: 0xffe4a8, alpha: 0.42, reflectTint: 0xd8c8a8 };
    case "dawn-mist":
      return { color: 0xffd8f0, alpha: 0.38, reflectTint: 0xc8b8e0 };
    case "gothic-horror":
    case "dungeon-torch":
      return { color: 0x8fb8d8, alpha: 0.24, reflectTint: 0x7090b4 };
    case "cyber-neon":
      return { color: 0x78f0ff, alpha: 0.44, reflectTint: 0x80c8ff };
    case "cataclysm-fire":
      return { color: 0xff9a52, alpha: 0.46, reflectTint: 0xd88868 };
    case "arctic-blizzard":
      return { color: 0xd8f4ff, alpha: 0.34, reflectTint: 0xa8cce0 };
    default:
      return { color: 0xe6f8ff, alpha: 0.34, reflectTint: 0xa8d0e8 };
  }
}

function tileHash(x: number, y: number, salt = 0): number {
  let h = Math.imul(x + 37, 73856093) ^ Math.imul(y + 91, 19349663) ^ Math.imul(salt + 13, 83492791);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return (h ^ (h >>> 16)) >>> 0;
}

/**
 * 호안·석축 테두리를 침범하지 않는 안전한 내부 픽셀 좌표 범위를 반환한다.
 * - 상하(북·남)가 모두 같은 액체이고 좌우 중 최소 한쪽이 같은 액체인 칸만 허용한다(북쪽 절벽·남쪽 턱 회피).
 * - 좌 또는 우가 육지인 2칸 폭 수로에서는 육지 반대쪽 안쪽으로 도트 좌표를 밀어 호안 침범을 막는다.
 */
function pickSafeLiquidPoint(
  mask: Uint8Array,
  w: number,
  h: number,
  tx: number,
  ty: number,
  size: number,
  ch: number,
): { bx: number; by: number; fullInterior: boolean } | null {
  if (ty <= 0 || ty >= h - 1) return null;
  const idx = ty * w + tx;
  const kind = mask[idx];
  if (mask[idx - w] !== kind || mask[idx + w] !== kind) return null;
  const hasW = tx > 0 && mask[idx - 1] === kind;
  const hasE = tx < w - 1 && mask[idx + 1] === kind;
  if (!hasW && !hasE) return null;

  const pad = Math.max(5, Math.floor(size * 0.35));
  const span = Math.max(3, size - pad * 2);
  let localX = pad + (ch % span);
  if (!hasW) localX = Math.max(localX, Math.floor(size * 0.55));
  if (!hasE) localX = Math.min(localX, Math.floor(size * 0.42));
  const localY = pad + ((ch >>> 4) % span);
  return {
    bx: tx * size + localX,
    by: ty * size + localY,
    fullInterior: hasW && hasE,
  };
}

function drawBubblePop4(
  g: Phaser.GameObjects.Graphics,
  bx: number,
  by: number,
  step: number,
  cDark: number,
  cMid: number,
  cCore: number,
): void {
  if (step === 0) {
    g.fillStyle(cDark, 0.95);
    g.fillRect(bx, by, 2, 1);
  } else if (step === 1) {
    g.fillStyle(cMid, 0.95);
    g.fillRect(bx, by - 1, 2, 2);
    g.fillStyle(cCore, 1);
    g.fillRect(bx, by - 1, 1, 1);
  } else if (step === 2) {
    g.fillStyle(cMid, 0.92);
    g.fillRect(bx - 1, by - 1, 1, 1);
    g.fillRect(bx + 2, by - 1, 1, 1);
    g.fillStyle(cCore, 0.95);
    g.fillRect(bx, by - 2, 1, 1);
    g.fillStyle(cDark, 0.85);
    g.fillRect(bx + 1, by, 1, 1);
  } else if (step === 3) {
    g.fillStyle(cDark, 0.78);
    g.fillRect(bx - 1, by - 2, 1, 1);
    g.fillRect(bx + 2, by - 2, 1, 1);
  }
}

function drawTinyRipple3(
  g: Phaser.GameObjects.Graphics,
  bx: number,
  by: number,
  step: number,
  cBright: number,
  cSoft: number,
): void {
  if (step === 0) {
    g.fillStyle(cBright, 0.85);
    g.fillRect(bx, by, 1, 1);
  } else if (step === 1) {
    g.fillStyle(cBright, 0.75);
    g.fillRect(bx - 1, by, 1, 1);
    g.fillRect(bx + 1, by, 1, 1);
    g.fillStyle(cSoft, 0.7);
    g.fillRect(bx, by - 1, 1, 1);
    g.fillRect(bx, by + 1, 1, 1);
  } else if (step === 2) {
    g.fillStyle(cSoft, 0.55);
    g.fillRect(bx - 2, by, 1, 1);
    g.fillRect(bx + 2, by, 1, 1);
    g.fillRect(bx - 1, by - 1, 3, 1);
    g.fillRect(bx - 1, by + 1, 3, 1);
  }
}

function drawWaterfallScrollPulse(
  g: Phaser.GameObjects.Graphics,
  mask: Uint8Array,
  w: number,
  h: number,
  tx: number,
  ty: number,
  size: number,
  tick: number,
): void {
  const idx = ty * w + tx;
  const x0 = tx * size;
  const y0 = ty * size;
  const isCrest = ty === 0 || mask[idx - w] !== LIQUID_WATERFALL;
  const isBase = ty === h - 1 || mask[idx + w] !== LIQUID_WATERFALL;

  // Vertical scrolling white/cyan stream streaks flowing continuously downward
  const cols = [
    Math.max(2, Math.floor(size * 0.22)),
    Math.floor(size * 0.5),
    Math.min(size - 3, Math.floor(size * 0.78)),
  ];
  for (let c = 0; c < cols.length; c += 1) {
    const cx = x0 + cols[c]!;
    const speed = c === 1 ? 3 : 2;
    const offset = (tick * speed + tx * 5 + c * 7) % size;
    const streakLen = Math.max(3, Math.floor(size * 0.34));
    const sy = y0 + offset;
    const drawH = Math.min(streakLen, y0 + size - sy);
    if (drawH > 0) {
      g.fillStyle(c === 1 ? 0xf2fdff : 0xbceeff, c === 1 ? 0.76 : 0.6);
      g.fillRect(cx, sy, 1, drawH);
    }
    const wrapH = streakLen - drawH;
    if (wrapH > 0) {
      g.fillStyle(c === 1 ? 0xf2fdff : 0xbceeff, c === 1 ? 0.72 : 0.54);
      g.fillRect(cx, y0, 1, wrapH);
    }
  }

  // Crest shimmer at the top lip of the waterfall
  if (isCrest) {
    const shift = (tick + tx) & 1;
    g.fillStyle(0xf5feff, 0.86);
    g.fillRect(x0 + 2 + shift, y0 + 1, Math.max(3, Math.floor(size * 0.32)), 1);
    g.fillRect(x0 + Math.floor(size * 0.56) - shift, y0 + 1, Math.max(2, Math.floor(size * 0.24)), 1);
  }

  // Lively plunge-pool foam puffs & rising mist specks at the base
  if (isBase) {
    const bob = (tick + tx) % 3;
    const foamY = y0 + size - 3;
    g.fillStyle(0xf5feff, 0.9);
    g.fillRect(x0 + 2 + (bob === 1 ? 1 : 0), foamY, 4, 2);
    g.fillRect(x0 + Math.floor(size * 0.5) - (bob === 2 ? 1 : 0), foamY + 1, 5, 2);
    g.fillStyle(0xa8e4fa, 0.78);
    g.fillRect(x0 + Math.max(2, size - 5), foamY, 3, 1);
    // Subtle rising mist dot above plunge foam
    const mistRise = (tick + tx * 3) % 4;
    g.fillStyle(0xecfbff, mistRise < 2 ? 0.72 : 0.36);
    g.fillRect(x0 + Math.floor(size * 0.35) + (mistRise & 1), foamY - 1 - mistRise, 1, 1);
    g.fillRect(x0 + Math.floor(size * 0.72) - (mistRise & 1), foamY - 2 - (mistRise >> 1), 1, 1);
  }
}

function drawShorelineFoamPulse(
  g: Phaser.GameObjects.Graphics,
  mask: Uint8Array,
  w: number,
  h: number,
  tx: number,
  ty: number,
  size: number,
  tick: number,
  kind: LiquidKind,
): void {
  const idx = ty * w + tx;
  const x0 = tx * size;
  const y0 = ty * size;
  const wave = (tick + tx + ty) % 6;
  const inset = wave < 3 ? 0 : 1;
  const foamAlpha = kind === LIQUID_RAPID ? 0.78 : wave === 1 || wave === 2 ? 0.62 : 0.42;

  const northLand = ty > 0 && mask[idx - w] === LIQUID_NONE;
  const southLand = ty < h - 1 && mask[idx + w] === LIQUID_NONE;
  const westLand = tx > 0 && mask[idx - 1] === LIQUID_NONE;
  const eastLand = tx < w - 1 && mask[idx + 1] === LIQUID_NONE;

  if (northLand) {
    g.fillStyle(0xebfaff, foamAlpha);
    g.fillRect(x0 + 2 + inset, y0 + 1 + inset, Math.max(2, Math.floor(size * 0.25)), 1);
    g.fillRect(x0 + Math.floor(size * 0.58) - inset, y0 + 1 + inset, Math.max(2, Math.floor(size * 0.22)), 1);
  }
  if (southLand) {
    g.fillStyle(0xdcf6ff, foamAlpha * 0.9);
    g.fillRect(x0 + 3 - inset, y0 + size - 2 - inset, Math.max(2, Math.floor(size * 0.28)), 1);
  }
  if (westLand) {
    g.fillStyle(0xe6f8ff, foamAlpha * 0.85);
    g.fillRect(x0 + 1 + inset, y0 + 3 + (wave & 1), 1, Math.max(2, Math.floor(size * 0.28)));
  }
  if (eastLand) {
    g.fillStyle(0xe6f8ff, foamAlpha * 0.85);
    g.fillRect(x0 + size - 2 - inset, y0 + Math.floor(size * 0.45) - (wave & 1), 1, Math.max(2, Math.floor(size * 0.28)));
  }
}

function hideReflections(state: WaterFxState): void {
  for (const sprite of state.reflectionSprites) sprite.setVisible(false);
}

function cleanupState(state: WaterFxState): void {
  state.shimmerGraphics?.destroy();
  for (const sprite of state.reflectionSprites) sprite.destroy();
  state.shimmerGraphics = null;
  state.reflectionSprites = [];
}

export function updateWaterFx(scene: PlaySceneContext): void {
  const project = store.getCurrent();
  const map = scene.map;
  if (!project || !map) return;

  const resolved = resolvePostFx(map.postFx, project.system?.postFx);
  let state = states.get(scene);
  if (!resolved.waterReflections) {
    if (state) {
      state.shimmerGraphics?.setVisible(false);
      hideReflections(state);
    }
    return;
  }

  const size = mapTileSize(map);
  const now = scene.time?.now ?? 0;
  // 8fps(125ms) 정수 틱 — 8프레임 액체 오토타일 박자와 일치시켜 도트가 흔들리지 않게 함
  const tick = Math.floor(now / 125);
  const tilesetRef = project.tilesets[map.tilesetId];

  if (!state) {
    const overrideSig = mapOverrideSignature(scene, map.id);
    const built = buildWaterMask(project, map, scene.session);
    state = {
      mapId: map.id,
      tilesetRef,
      overrideSig,
      liquidMask: built.liquidMask,
      coveredMask: built.coveredMask,
      width: map.width,
      height: map.height,
      hasAnyLiquid: built.hasAnyLiquid,
      shimmerGraphics: null,
      reflectionSprites: [],
      bridgeMaskField: null,
      bridgeMask: undefined,
      lastTick: -1,
    };
    states.set(scene, state);
    const cleanup = (): void => {
      if (state) cleanupState(state);
      states.delete(scene);
    };
    scene.events?.once?.("shutdown", cleanup);
    scene.events?.once?.("destroy", cleanup);
  } else {
    const mapChanged =
      state.mapId !== map.id ||
      state.width !== map.width ||
      state.height !== map.height ||
      state.tilesetRef !== tilesetRef;
    const nextOverrideSig = mapChanged || tick !== state.lastTick
      ? mapOverrideSignature(scene, map.id)
      : state.overrideSig;
    if (mapChanged || state.overrideSig !== nextOverrideSig) {
      const built = buildWaterMask(project, map, scene.session);
      state.mapId = map.id;
      state.tilesetRef = tilesetRef;
      state.overrideSig = nextOverrideSig;
      state.liquidMask = built.liquidMask;
      state.coveredMask = built.coveredMask;
      state.width = map.width;
      state.height = map.height;
      state.hasAnyLiquid = built.hasAnyLiquid;
      state.lastTick = -1;
    }
  }

  if (!state.hasAnyLiquid) {
    if (state.shimmerGraphics) state.shimmerGraphics.setVisible(false);
    hideReflections(state);
    return;
  }

  const tone = shimmerTintForPreset(resolved.preset);
  const reliefField = reliefFieldOf(map.relief);

  if (!state.shimmerGraphics && typeof scene.add?.graphics === "function") {
    state.shimmerGraphics = scene.add.graphics().setDepth(MAP_LOWER_LAYER_DEPTH + 0.5);
  }
  const g = state.shimmerGraphics;
  if (g) {
    g.setVisible(true);
    if (tick !== state.lastTick) {
      state.lastTick = tick;
      g.clear();
      const cam = scene.cameras?.main;
      const view = cam?.worldView;
      const x0 = view ? Math.max(0, Math.floor(view.x / size) - 1) : 0;
      const y0 = view ? Math.max(0, Math.floor(view.y / size) - 1) : 0;
      const x1 = view ? Math.min(map.width - 1, Math.ceil((view.x + view.width) / size) + 1) : map.width - 1;
      const y1 = view ? Math.min(map.height - 1, Math.ceil((view.y + view.height) / size) + 1) : map.height - 1;
      const t = tick * 0.28;

      for (let ty = y0; ty <= y1; ty += 1) {
        const rowOff = ty * map.width;
        for (let tx = x0; tx <= x1; tx += 1) {
          const idx = rowOff + tx;
          const kind = state.liquidMask[idx] as LiquidKind;
          if (kind === LIQUID_NONE) continue;
          if (state.coveredMask[idx]) continue;
          if (reliefField && cellLift(reliefField, tx, ty) > 0) continue;

          const h = tileHash(tx, ty);

          if (kind === LIQUID_LAVA) {
            if (h % 2 === 0) {
              const period = 20;
              const phase = (tick + (h % period)) % period;
              if (phase < 4) {
                const cycle = Math.floor((tick + (h % period)) / period);
                const pt = pickSafeLiquidPoint(state.liquidMask, map.width, map.height, tx, ty, size, tileHash(tx, ty, cycle));
                if (pt) drawBubblePop4(g, pt.bx, pt.by, phase, 0xc9440e, 0xf7a12a, 0xffe070);
              }
            }
            continue;
          }

          if (kind === LIQUID_TOXIC) {
            if (h % 2 === 0) {
              const period = 22;
              const phase = (tick + (h % period)) % period;
              if (phase < 4) {
                const cycle = Math.floor((tick + (h % period)) / period);
                const pt = pickSafeLiquidPoint(state.liquidMask, map.width, map.height, tx, ty, size, tileHash(tx, ty, cycle));
                if (pt) drawBubblePop4(g, pt.bx, pt.by, phase, 0x4b8b22, 0x92d63b, 0xdcff8a);
              }
            }
            continue;
          }

          if (kind === LIQUID_CRIMSON) {
            if (h % 3 === 0) {
              const period = 24;
              const phase = (tick + (h % period)) % period;
              if (phase < 3) {
                const cycle = Math.floor((tick + (h % period)) / period);
                const pt = pickSafeLiquidPoint(state.liquidMask, map.width, map.height, tx, ty, size, tileHash(tx, ty, cycle));
                if (pt && pt.fullInterior) drawTinyRipple3(g, pt.bx, pt.by, phase, 0xff8da1, 0xc92a4e);
              }
            }
            continue;
          }

          if (kind === LIQUID_HOTSPRING) {
            if (h % 2 === 0) {
              const period = 20;
              const phase = (tick + (h % period)) % period;
              if (phase < 7) {
                const cycle = Math.floor((tick + (h % period)) / period);
                const ch = tileHash(tx, ty, cycle);
                const pt = pickSafeLiquidPoint(state.liquidMask, map.width, map.height, tx, ty, size, ch);
                if (pt) {
                  if (phase < 3) {
                    drawBubblePop4(g, pt.bx, pt.by, phase, 0x6ec2d8, 0xb8eef8, 0xf2fdff);
                  } else {
                    const rise = phase - 2;
                    const drift = (rise + (ch & 1)) % 2 === 0 ? 0 : 1;
                    const alpha = rise <= 2 ? 0.78 : 0.45;
                    g.fillStyle(0xf0fbff, alpha);
                    g.fillRect(pt.bx + drift, pt.by - 1 - rise, 1, 2);
                  }
                }
              }
            }
            continue;
          }

          if (kind === LIQUID_WATERFALL) {
            drawWaterfallScrollPulse(g, state.liquidMask, map.width, map.height, tx, ty, size, tick);
            continue;
          }

          // 일반 물 / 급류·파도:
          // ① 다리·교각 바로 남쪽 물칸(ty-1이 수면을 덮은 물칸) 아랫변에 1px 하얀 물거품 도트
          if (ty > 0 && state.liquidMask[idx - map.width] !== 0 && state.coveredMask[idx - map.width] === 1) {
            const foamShift = (tick + tx) & 1;
            const xLeft = tx * size + Math.max(2, Math.floor(size * 0.18)) + foamShift * 2;
            const xRight = tx * size + Math.max(6, Math.floor(size * 0.62)) - foamShift;
            const xMid = tx * size + Math.floor(size * 0.45);
            g.fillStyle(0xecfaff, 0.85);
            g.fillRect(xLeft, ty * size + 1, 2, 1);
            g.fillRect(xRight, ty * size + 2, 2, 1);
            g.fillStyle(0x9adcf2, 0.72);
            g.fillRect(xMid, ty * size + 1 + foamShift, 1, 1);
          }

          // ①-b 해안·호안 경계 미세 물거품 파동 (shoreline foam polish)
          drawShorelineFoamPulse(g, state.liquidMask, map.width, map.height, tx, ty, size, tick, kind);

          // ② 기존 미세 수면 윤슬 (1px 가로 빛결)
          const phase = Math.sin(t + tx * 1.73 + ty * 2.91);
          if (phase >= 0.38) {
            const glintAlpha = ((phase - 0.38) / 0.62) * tone.alpha;
            const gx = tx * size + 2 + ((tx * 7 + ty * 11) % Math.max(4, size - 6));
            const gy = ty * size + 3 + ((tx * 13 + ty * 5) % Math.max(4, size - 5));
            const gw = phase > 0.80 ? 3 : 2;
            g.fillStyle(tone.color, glintAlpha);
            g.fillRect(Math.round(gx), Math.round(gy), gw, 1);
          }

          // ③ 잔잔한 물(급류/해안파도 제외) 내부 칸에 아주 드물게 1px 물방울 동심원 파문
          if (kind === LIQUID_WATER && h % 4 === 0) {
            const period = 28;
            const rPhase = (tick + (h % period)) % period;
            if (rPhase < 3) {
              const cycle = Math.floor((tick + (h % period)) / period);
              const pt = pickSafeLiquidPoint(state.liquidMask, map.width, map.height, tx, ty, size, tileHash(tx, ty, cycle));
              if (pt && pt.fullInterior) drawTinyRipple3(g, pt.bx, pt.by, rPhase, 0xe8f9ff, 0x9bdaf0);
            }
          }
        }
      }
    }
  }

  // 물가 캐릭터 Y반전 반사 — 수면 칸으로만 엄격히 클리핑(육지·호안·다리·절벽 침범 차단)
  const player = scene.player;
  if (!player || player.visible === false || !player.texture?.key) {
    hideReflections(state);
    return;
  }

  if (state.bridgeMaskField !== reliefField) {
    state.bridgeMaskField = reliefField;
    state.bridgeMask = reliefField && map.relief ? reliefBridgeMask(map.relief) : undefined;
  }

  const slices = computeWaterReflectionSlices({
    map,
    size,
    liquidMask: state.liquidMask,
    coveredMask: state.coveredMask,
    player: {
      x: player.x,
      y: player.y,
      visible: player.visible,
      alpha: player.alpha,
      scaleX: player.scaleX,
      scaleY: player.scaleY,
      flipX: player.flipX,
      originX: player.originX,
      originY: player.originY,
      width: player.width,
      height: player.height,
      frameWidth: player.frame?.realWidth ?? player.frame?.cutWidth,
      frameHeight: player.frame?.realHeight ?? player.frame?.cutHeight,
    },
    baseOrigin: characterBaseOrigin(player),
    boardedVehicle: scene.session ? boardedVehicleId(scene.session) : null,
    tick,
    reliefField,
    playerLiftPx: reliefField ? spriteReliefLiftPx(map, player) : 0,
    bridges: state.bridgeMask,
  });

  if (slices.length === 0 || typeof scene.add?.sprite !== "function") {
    hideReflections(state);
    return;
  }

  for (let i = 0; i < slices.length; i += 1) {
    const slice = slices[i]!;
    let ref = state.reflectionSprites[i];
    if (!ref || ref.active === false) {
      ref = scene.add.sprite(slice.x, slice.y, player.texture.key, player.frame?.name);
      state.reflectionSprites[i] = ref;
    }
    if (ref.texture.key !== player.texture.key || ref.frame?.name !== player.frame?.name) {
      ref.setTexture(player.texture.key, player.frame?.name);
    }
    ref
      .setDepth(slice.depth)
      .setOrigin(slice.originX, slice.originY)
      .setPosition(slice.x, slice.y)
      .setScale(slice.scaleX, slice.scaleY)
      .setFlipX(slice.flipX)
      .setFlipY(slice.flipY)
      .setTint(tone.reflectTint)
      .setAlpha(slice.alpha)
      .setVisible(true);
    ref.setCrop?.(slice.cropX, slice.cropY, slice.cropW, slice.cropH);
  }
  for (let i = slices.length; i < state.reflectionSprites.length; i += 1) {
    state.reflectionSprites[i]?.setVisible(false);
  }
}
