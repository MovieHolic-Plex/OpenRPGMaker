import type Phaser from "phaser";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import type { GameMap, Project, TilesetDef } from "@/project/types";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import { isWaterTagged } from "@/project/vehicles";
import { tileCategoriesForTile } from "@/project/tilesetPalette";
import { passageMarkForTile } from "@/project/tilesetPassage";
import { resolvePostFx, type PostFxPresetId } from "@/project/postFx";
import { MAP_LOWER_LAYER_DEPTH } from "@/player/characterDepth";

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

export type LiquidKind =
  | typeof LIQUID_NONE
  | typeof LIQUID_WATER
  | typeof LIQUID_RAPID
  | typeof LIQUID_HOTSPRING
  | typeof LIQUID_LAVA
  | typeof LIQUID_TOXIC
  | typeof LIQUID_CRIMSON;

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
  reflectionSprite: Phaser.GameObjects.Sprite | null;
  lastTick: number;
};

const states = new WeakMap<object, WaterFxState>();
const tilesetLiquidCache = new WeakMap<TilesetDef, Map<number, LiquidKind>>();

const LAVA_RE = /(?:용암|마그마|불바다|(?<![a-z])(?:lava|magma)(?![a-z]))/iu;
const CRIMSON_RE = /(?:일식|심연수|핏빛|(?<![a-z])(?:crimson|eclipse)(?![a-z]))/iu;
const TOXIC_RE = /(?:독늪|독성|독물|맹독|산성|점액|(?<![a-z])(?:poison|acid|toxic|slime)(?![a-z]))/iu;
const HOTSPRING_RE = /(?:온천|노천온천|(?<![a-z])(?:hotspring|hot[\s_-]?spring|onsen)(?![a-z]))/iu;
const RAPID_RE = /(?:급류|폭류|파도|포말|(?<![a-z])(?:rapid|rapids|torrent|surf|waves)(?![a-z]))/iu;

export function classifyLiquidText(text: string): LiquidKind {
  if (!text) return LIQUID_NONE;
  if (LAVA_RE.test(text)) return LIQUID_LAVA;
  if (CRIMSON_RE.test(text)) return LIQUID_CRIMSON;
  if (TOXIC_RE.test(text)) return LIQUID_TOXIC;
  if (HOTSPRING_RE.test(text)) return LIQUID_HOTSPRING;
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
      const entry = raw as { label?: string; tags?: readonly string[] };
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

      if (isSurfaceCoverTile(tileset, loOvTile) || isSurfaceCoverTile(tileset, upTile)) {
        coveredMask[idx] = 1;
      }

      let kind: LiquidKind = lowerTile >= 0 ? (byTile.get(lowerTile) ?? LIQUID_NONE) : LIQUID_NONE;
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

function cleanupState(state: WaterFxState): void {
  state.shimmerGraphics?.destroy();
  state.reflectionSprite?.destroy();
  state.shimmerGraphics = null;
  state.reflectionSprite = null;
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
      state.reflectionSprite?.setVisible(false);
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
      reflectionSprite: null,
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
    if (state.reflectionSprite) state.reflectionSprite.setVisible(false);
    return;
  }

  const tone = shimmerTintForPreset(resolved.preset);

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

  // 물가 캐릭터 Y반전 반사 — 맑은 물·급류·온천에서만 비추고 용암·독늪·산성액·다리 위는 제외
  const player = scene.player;
  if (!player || player.visible === false || !player.texture?.key) {
    state.reflectionSprite?.setVisible(false);
    return;
  }
  const ptx = Math.floor(player.x / size);
  const pty = Math.floor((player.y - 2) / size);
  const reflectsAt = (x: number, y: number): boolean => {
    if (x < 0 || y < 0 || x >= map.width || y >= map.height) return false;
    const i = y * map.width + x;
    if (state!.coveredMask[i]) return false;
    const k = state!.liquidMask[i];
    return k === LIQUID_WATER || k === LIQUID_RAPID || k === LIQUID_HOTSPRING;
  };
  const hasWaterBelow = reflectsAt(ptx, pty + 1) || reflectsAt(ptx, pty + 2);

  if (!hasWaterBelow) {
    state.reflectionSprite?.setVisible(false);
    return;
  }

  if (!state.reflectionSprite && typeof scene.add?.sprite === "function") {
    state.reflectionSprite = scene.add
      .sprite(player.x, player.y, player.texture.key, player.frame?.name)
      .setDepth(MAP_LOWER_LAYER_DEPTH + 0.8)
      .setFlipY(true);
  }
  const ref = state.reflectionSprite;
  if (ref) {
    if (ref.texture.key !== player.texture.key || ref.frame?.name !== player.frame?.name) {
      ref.setTexture(player.texture.key, player.frame?.name);
    }
    const rippleX = Math.sin(now * 0.0055) * 1.1;
    const waterOffsetY = reflectsAt(ptx, pty + 1) ? 2 : size * 0.65;
    ref
      .setOrigin(player.originX, 1 - player.originY)
      .setPosition(player.x + rippleX, player.y + waterOffsetY)
      .setScale(player.scaleX, player.scaleY * 0.82)
      .setFlipX(player.flipX)
      .setFlipY(true)
      .setTint(tone.reflectTint)
      .setAlpha(0.28 * (player.alpha ?? 1))
      .setVisible(true);
  }
}
