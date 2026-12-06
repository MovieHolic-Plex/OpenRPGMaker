import type Phaser from "phaser";
import { store } from "@/project/store";
import { tileStackAt } from "@/project/mapOverlayTiles";
import { layerTileAt } from "@/project/mapLayers";
import { mapTileSize } from "@/project/tileGeometry";
import {
  resolveOcclusionSilhouetteEnabled,
  resolveOcclusionSilhouetteMode,
} from "@/project/occlusionSilhouette";
import { tilesetTextureKey } from "@/editor/tilesetImage";
import { isAlwaysAboveCharacterUpperTile, MAP_UPPER_LAYER_DEPTH, starRestsOnSolidFurniture } from "@/player/characterDepth";
import type { GameMap, TilesetDef } from "@/project/types";

/**
 * 주인공이 ★ 기물(나무 수관·지붕·기둥·책장 위 칸처럼 늘 캐릭터 위에 그려지는 위층 칸) 뒤로 들어가 몸이 가려지면
 * 반투명 실루엣을 그 위에 점진적으로 겹쳐 그린다.
 *
 * 1. 게임별 정책(`system.occlusionSilhouette`, project/occlusionSilhouette.ts):
 *    - "auto"(기본): 호러·추격 계열은 완전 은폐를 위해 끄고, 일반 탐험·RPG·수집·액션·생활 게임은 켠다.
 *    - "on" / "off": 저자가 시스템 설정에서 명시적으로 강제.
 * 2. 점진적 진입·이탈(Spatial Bilinear + Temporal Exponential Smoothing):
 *    - 정수 `tileX, tileY` 스냅 대신 실제 스프라이트 월드 픽셀 위치 `(player.x, player.y)` 기준
 *      주변 4칸의 커버리지를 이중선형 보간(bilinear)하고, `deltaMs` 지수 스무딩으로 부드럽게 페이드인/아웃한다.
 *    - 맵 전환·텔레포트(1.8타일 초과 점프)·`deltaMs` 미지정 호출은 즉시 목표값에 스냅한다.
 */
const GHOST_ALPHA = 0.5;
const COVER_THRESHOLD = 0.45;
/** 몸 칸 하나만 이만큼 덮여도 최대 강도(1.0) — 지구본 공·나무 수관처럼 칸의 상당 부분을 덮는 ★ 그림. */
const BODY_THRESHOLD = 0.35;
const BODY_WEIGHT = 0.6;
const HEAD_WEIGHT = 0.4;
/** 꽃·작은 풀처럼 가림 비율이 미미한 ★ 는 켜지 않고, 이 비율 초과부터 1.0까지 smoothstep 으로 서서히 올린다. */
const FADE_START_RATIO = 0.45;
/** 진입·이탈 시간 상수(ms). */
const FADE_IN_TAU_MS = 85;
const FADE_OUT_TAU_MS = 75;
const MIN_VISIBLE_STRENGTH = 0.015;

type GhostScene = {
  readonly map?: GameMap;
  readonly player?: Phaser.GameObjects.Sprite;
  readonly tileX: number;
  readonly tileY: number;
  readonly add: Phaser.GameObjects.GameObjectFactory;
  readonly textures: Phaser.Textures.TextureManager;
  resolveTilesetTexture?(tileset: TilesetDef): string;
};

type GhostState = {
  sprite: Phaser.GameObjects.Sprite | null;
  map: GameMap | undefined;
  strength: number;
  lastX: number;
  lastY: number;
  hasPos: boolean;
  cellCoverCache: Map<number, number>;
  lastTileset: TilesetDef | undefined;
  lastTextureKey: string;
};

const states = new WeakMap<object, GhostState>();
const opacityCache = new Map<string, number>();
let scratch: CanvasRenderingContext2D | null = null;

export function syncPlayerOcclusionGhost(scene: GhostScene, deltaMs?: number): void {
  const player = scene.player;
  const map = scene.map;
  let state = states.get(scene);
  if (!state) {
    state = {
      sprite: null,
      map: undefined,
      strength: 0,
      lastX: 0,
      lastY: 0,
      hasPos: false,
      cellCoverCache: new Map(),
      lastTileset: undefined,
      lastTextureKey: "",
    };
    states.set(scene, state);
  }
  if (!player || !map || !player.active) {
    state.strength = 0;
    state.hasPos = false;
    hide(state);
    return;
  }

  const project = store.getCurrent();
  const mode = resolveOcclusionSilhouetteMode(project.system);
  const enabled = resolveOcclusionSilhouetteEnabled(project.system);
  const tileset = project.tilesets[map.tilesetId];
  const tileSize = mapTileSize(map);
  const cellKey = `${scene.tileX},${scene.tileY}`;

  const mapChanged = state.map !== map;
  if (mapChanged) {
    state.map = map;
    state.cellCoverCache.clear();
    state.hasPos = false;
  }

  const textureKey = tileset ? (scene.resolveTilesetTexture?.(tileset) ?? tilesetTextureKey(tileset)) : "";
  if (state.lastTileset !== tileset || state.lastTextureKey !== textureKey) {
    state.lastTileset = tileset;
    state.lastTextureKey = textureKey;
    state.cellCoverCache.clear();
  }

  if (!enabled || !tileset) {
    state.strength = 0;
    state.lastX = player.x;
    state.lastY = player.y;
    state.hasPos = true;
    hide(state);
    (scene as { playerOcclusion?: unknown }).playerOcclusion = {
      cell: cellKey,
      body: 0,
      head: 0,
      weighted: 0,
      ghost: false,
      enabled,
      mode,
      alpha: 0,
      targetAlpha: 0,
    };
    return;
  }

  const readCellCover = (cx: number, cy: number): number => {
    if (cx < 0 || cy < 0 || cx >= map.width || cy >= map.height) return 0;
    const idx = cy * map.width + cx;
    const cached = state!.cellCoverCache.get(idx);
    if (cached !== undefined) return cached;
    const value = cellCover(scene, map, tileset, textureKey, cx, cy);
    state!.cellCoverCache.set(idx, value);
    return value;
  };

  // 현재 발 칸 기준 진단 수치(기존 QA 호환)
  const snapBody = readCellCover(scene.tileX, scene.tileY);
  const snapHead = readCellCover(scene.tileX, scene.tileY - 1);
  const snapWeighted = BODY_WEIGHT * snapBody + HEAD_WEIGHT * snapHead;

  // 연속 픽셀 좌표(fx, fy) 기반 주변 4칸 이중선형 보간 → 진입·이탈 중 점진적 목표 강도 산출.
  const fx = player.x / tileSize - 0.5;
  const fy = player.y / tileSize - 1;
  const x0 = Math.floor(fx);
  const y0 = Math.floor(fy);
  const tx = clamp01(fx - x0);
  const ty = clamp01(fy - y0);

  const s00 = cellOcclusionStrength(readCellCover(x0, y0), readCellCover(x0, y0 - 1));
  const s10 = tx > 0 ? cellOcclusionStrength(readCellCover(x0 + 1, y0), readCellCover(x0 + 1, y0 - 1)) : s00;
  const s01 = ty > 0 ? cellOcclusionStrength(readCellCover(x0, y0 + 1), readCellCover(x0, y0)) : s00;
  const s11 = tx > 0 && ty > 0
    ? cellOcclusionStrength(readCellCover(x0 + 1, y0 + 1), readCellCover(x0 + 1, y0))
    : tx > 0 ? s10 : s01;

  const top = s00 + (s10 - s00) * tx;
  const bot = s01 + (s11 - s01) * tx;
  const targetStrength = clamp01(top + (bot - top) * ty);

  const jumped = !state.hasPos || Math.hypot(player.x - state.lastX, player.y - state.lastY) > tileSize * 1.8;
  state.lastX = player.x;
  state.lastY = player.y;
  state.hasPos = true;

  if (mapChanged || jumped || deltaMs === undefined || !Number.isFinite(deltaMs) || deltaMs <= 0) {
    state.strength = targetStrength;
  } else {
    const dt = Math.min(deltaMs, 100);
    const tau = targetStrength >= state.strength ? FADE_IN_TAU_MS : FADE_OUT_TAU_MS;
    const blend = 1 - Math.exp(-dt / tau);
    state.strength += (targetStrength - state.strength) * blend;
    if (Math.abs(targetStrength - state.strength) < 0.004) state.strength = targetStrength;
  }

  const visible = state.strength >= MIN_VISIBLE_STRENGTH && player.visible && player.alpha >= 0.05;
  const appliedAlpha = visible ? GHOST_ALPHA * state.strength * player.alpha : 0;

  // 런타임 QA(depth-overlap 시나리오 등)가 읽는다.
  (scene as { playerOcclusion?: unknown }).playerOcclusion = {
    cell: cellKey,
    body: Math.round(snapBody * 100) / 100,
    head: Math.round(snapHead * 100) / 100,
    weighted: Math.round(snapWeighted * 100) / 100,
    ghost: visible,
    enabled,
    mode,
    alpha: Math.round(appliedAlpha * 1000) / 1000,
    targetAlpha: Math.round(GHOST_ALPHA * targetStrength * 1000) / 1000,
  };

  if (!visible) {
    hide(state);
    return;
  }

  let ghost = state.sprite;
  if (!ghost || !ghost.active) {
    ghost = scene.add.sprite(player.x, player.y, player.texture.key, player.frame.name);
    ghost.setName("player-occlusion-ghost");
    state.sprite = ghost;
  }
  if (ghost.texture.key !== player.texture.key || ghost.frame.name !== player.frame.name) {
    ghost.setTexture(player.texture.key, player.frame.name);
  }
  ghost.setPosition(player.x, player.y);
  ghost.setOrigin(player.originX, player.originY);
  ghost.setScale(player.scaleX, player.scaleY);
  ghost.setFlip(player.flipX, player.flipY);
  // ★ 위층 그릇(250k) 바로 위, 「캐릭터 위」 이벤트(300k)·조명 막 아래.
  ghost.setDepth(MAP_UPPER_LAYER_DEPTH + 0.5);
  ghost.setAlpha(appliedAlpha);
  ghost.setVisible(true);
}

export function destroyPlayerOcclusionGhost(scene: object): void {
  const state = states.get(scene);
  state?.sprite?.destroy();
  states.delete(scene);
}

function hide(state: GhostState): void {
  if (state.sprite?.active && state.sprite.visible) state.sprite.setVisible(false);
}

function clamp01(value: number): number {
  return value <= 0 ? 0 : value >= 1 ? 1 : value;
}

/** 한 타일의 (몸, 머리) 가림 비율 → 0..1 실루엣 강도(꽃·풀은 0, 수관·지붕은 smoothstep 으로 0→1). */
export function cellOcclusionStrength(body: number, head: number): number {
  const weighted = BODY_WEIGHT * body + HEAD_WEIGHT * head;
  const ratio = Math.max(body / BODY_THRESHOLD, weighted / COVER_THRESHOLD);
  if (ratio <= FADE_START_RATIO) return 0;
  if (ratio >= 1) return 1;
  const t = (ratio - FADE_START_RATIO) / (1 - FADE_START_RATIO);
  return t * t * (3 - 2 * t);
}

/** 몸 칸·머리 칸을 덮는 ★ 칸의 불투명 비율(0~1)과 가중 합. */
export function playerCoverage(scene: GhostScene, map: GameMap, x: number, y: number): { body: number; head: number; weighted: number } {
  const tileset = store.getCurrent().tilesets[map.tilesetId];
  if (!tileset) return { body: 0, head: 0, weighted: 0 };
  const key = scene.resolveTilesetTexture?.(tileset) ?? tilesetTextureKey(tileset);
  const body = cellCover(scene, map, tileset, key, x, y), head = cellCover(scene, map, tileset, key, x, y - 1);
  return { body: Math.round(body * 100) / 100, head: Math.round(head * 100) / 100, weighted: Math.round((BODY_WEIGHT * body + HEAD_WEIGHT * head) * 100) / 100 };
}

function cellCover(scene: GhostScene, map: GameMap, tileset: TilesetDef, key: string, x: number, y: number): number {
  if (x < 0 || y < 0 || x >= map.width || y >= map.height) return 0;
  // 막힌 가구 위 ★ 는 줄 정렬이라 사람을 덮지 않는다(playSceneMapRuntime.placeMapTileImage) — 실루엣도 띄우지 않는다.
  if (starRestsOnSolidFurniture(map, tileset, x, y)) return 0;
  const index = y * map.width + x;
  let best = 0;
  for (const tile of [map.upperTiles[index], ...tileStackAt(map, "upper", index), layerTileAt(map, 4, index)]) {
    if (typeof tile !== "number" || tile < 0 || !isAlwaysAboveCharacterUpperTile(tileset, tile)) continue;
    best = Math.max(best, tileOpacity(scene.textures, key, tile));
  }
  return best;
}

function tileOpacity(textures: Phaser.Textures.TextureManager, key: string, tile: number): number {
  const cacheKey = `${key}#${tile}`;
  const cached = opacityCache.get(cacheKey);
  if (cached !== undefined) return cached;
  let value = 0;
  try {
    const frame = textures.exists(key) ? textures.getFrame(key, `tile_${tile}`) : null;
    const image = frame?.source?.image as CanvasImageSource | undefined;
    if (frame && image && frame.name === `tile_${tile}`) {
      const w = frame.cutWidth, h = frame.cutHeight;
      scratch ??= document.createElement("canvas").getContext("2d", { willReadFrequently: true });
      if (scratch && w > 0 && h > 0) {
        scratch.canvas.width = w; scratch.canvas.height = h;
        scratch.clearRect(0, 0, w, h);
        scratch.drawImage(image, frame.cutX, frame.cutY, w, h, 0, 0, w, h);
        const data = scratch.getImageData(0, 0, w, h).data;
        let opaque = 0;
        for (let i = 3; i < data.length; i += 4) if (data[i]! >= 128) opaque++;
        value = opaque / (w * h);
      }
    }
  } catch { value = 0; }
  opacityCache.set(cacheKey, value);
  return value;
}
