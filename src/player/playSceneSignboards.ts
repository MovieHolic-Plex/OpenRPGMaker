/**
 * 런타임(`PlayScene`) 다국어 간판 오버레이 렌더러.
 *
 * 플레이어 설정 언어(`runtimeUiLocale(project)`: `ko`·`en`·`ja`·`zh`)에 맞춰
 * 맵에 찍힌 건물들의 `parts.sign` 슬롯(또는 4층 구형 간판 타일) 위에 해당 언어의 간판 플레이트를 덧씌운다.
 */
import {
  characterDepth,
  characterSpriteY,
  isAlwaysAboveCharacterUpperTile,
  MAP_UPPER_LAYER_DEPTH,
  OVERLAY_LAYER_DEPTH_OFFSET,
} from "@/player/characterDepth";
import { trackCullableTile } from "@/player/playSceneTileCulling";
import { asReliefTextures, reliefCellLiftPx, type ReliefTextureManager } from "@/player/reliefStrips";
import { runtimeUiLocale } from "@/player/runtimeUiStrings";
import {
  createSignboardPlateCanvas,
  detectMapSignboardPlacements,
  signboardTextureKey,
  type ResolvedSignboardPlacement,
} from "@/project/multilingualSignboards";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import type { GameMap, TilesetDef } from "@/project/types";

const NEAREST_FILTER_MODE = 1; // Phaser.Textures.FilterMode.NEAREST

interface SignboardTileImage {
  setOrigin(x: number, y: number): void;
  setDepth(depth: number): void;
  setDisplaySize?(width: number, height: number): unknown;
  destroy?(removeFromDisplayList?: boolean): void;
  visible?: boolean;
  setVisible?(value: boolean): unknown;
}

export interface PlaySceneSignboardContext<TImage extends SignboardTileImage = SignboardTileImage> {
  readonly map: GameMap;
  readonly sceneHost?: object;
  readonly textures?: Partial<ReliefTextureManager>;
  readonly upperTileLayer?: { add(image: unknown): unknown };
  readonly tileLayer: { add(image: unknown): unknown };
  readonly add: {
    image(x: number, y: number, texture: string, frame?: string | number): TImage;
  };
}

function isOverheadSignRow(map: GameMap, tileset: TilesetDef, p: ResolvedSignboardPlacement): boolean {
  for (let ry = 0; ry < p.h; ry += 1) {
    for (let rx = 0; rx < p.w; rx += 1) {
      const idx = (p.y + ry) * map.width + (p.x + rx);
      const up = map.upperTiles[idx] ?? -1;
      if (up >= 0 && isAlwaysAboveCharacterUpperTile(tileset, up)) return true;
    }
  }
  return false;
}

function signboardDepth(map: GameMap, tileset: TilesetDef, p: ResolvedSignboardPlacement, tileSize: number): number {
  if (isOverheadSignRow(map, tileset, p)) {
    return MAP_UPPER_LAYER_DEPTH + OVERLAY_LAYER_DEPTH_OFFSET * 2;
  }
  const bottomRow = p.y + p.h - 1;
  return characterDepth("same", characterSpriteY(bottomRow, tileSize)) + OVERLAY_LAYER_DEPTH_OFFSET * 2;
}

export function renderPlaySceneSignboards<TImage extends SignboardTileImage>(
  scene: PlaySceneSignboardContext<TImage>,
  tileset: TilesetDef,
  tilesetTextureKey: string,
  trackRootTile: (image: TImage) => void,
): void {
  const project = store.getCurrent();
  const locale = runtimeUiLocale(project);
  const placements = detectMapSignboardPlacements(scene.map, tileset, locale);
  if (placements.length === 0) return;

  const tileSize = mapTileSize(scene.map, tileset);
  const texMgr = asReliefTextures(scene.textures);
  const host = scene.sceneHost ?? scene;

  for (const p of placements) {
    const liftPx = reliefCellLiftPx(scene.map.relief, p.x, p.y + p.h - 1, tileSize);
    const depth = signboardDepth(scene.map, tileset, p, tileSize);
    const overhead = depth >= MAP_UPPER_LAYER_DEPTH;

    // 1. 타일 시트에 해당 언어용 오버레이 키트가 이미 구워져 있으면 해당 타일 프레임을 직접 찍는다.
    if (p.overlayTileGrid && tilesetTextureKey) {
      for (let ry = 0; ry < p.h; ry += 1) {
        const row = p.overlayTileGrid[ry];
        if (!row) continue;
        for (let rx = 0; rx < p.w; rx += 1) {
          const tid = row[rx] ?? -1;
          if (tid < 0) continue;
          const worldX = (p.x + rx) * tileSize;
          const worldY = (p.y + ry) * tileSize - liftPx;
          const img = scene.add.image(worldX, worldY, tilesetTextureKey, `tile_${tid}`);
          img.setOrigin(0, 0);
          img.setDisplaySize?.(tileSize, tileSize);
          img.setDepth(depth);
          if (overhead && scene.upperTileLayer) scene.upperTileLayer.add(img);
          else trackRootTile(img);
          trackCullableTile(host, img, p.x + rx, p.y + ry);
        }
      }
      continue;
    }

    // 2. 그 외 모든 언어(ko/en/ja/zh) 및 커스텀 상호명: 이진 알파 픽셀아트 파시아 캔버스 텍스처 합성
    if (!texMgr) continue;
    const key = signboardTextureKey(tileset.id, p);
    if (!texMgr.exists(key)) {
      const canvas = createSignboardPlateCanvas(p);
      if (!canvas) continue;
      const created = texMgr.addCanvas(key, canvas);
      created?.setFilter?.(NEAREST_FILTER_MODE);
    }

    const worldX = p.x * tileSize;
    const worldY = p.y * tileSize - liftPx;
    const img = scene.add.image(worldX, worldY, key);
    img.setOrigin(0, 0);
    img.setDisplaySize?.(p.w * tileSize, p.h * tileSize);
    img.setDepth(depth);
    if (overhead && scene.upperTileLayer) scene.upperTileLayer.add(img);
    else trackRootTile(img);
    trackCullableTile(host, img, p.x + Math.floor(p.w / 2), p.y + p.h - 1);
  }
}
