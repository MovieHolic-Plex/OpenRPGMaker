import { ensureSceneImageTexture } from "@/player/playSceneImageTexture";
import type Phaser from "phaser";
import { withInlineAsset } from "./inlineAssetStore";
import {
  applyRememberedChipsetBands,
  frameOriginForTexture,
  installLazyTileFrames,
  LAZY_TILE_FRAME_THRESHOLD,
  markChipsetTextureKey,
} from "@/assets/chipsetTextureBands";
import { bundledChipsetTileSize } from "@/assets/bundledChipsetGeometry";
import { uploadedAssetUrl } from "@/project/persistence/assetAccessors";
import { isPendingLazyTileset } from "@/project/bundledTilesetLazy";
import { hasPendingDefaultTilesets, pendingDefaultTilesetBuilder } from "@/project/defaults/lazyDefaultTilesets";
import type { Project, TilesetDef, TilesetAnimationStrip } from "@/project/types";

/** Uploaded atlases cannot share the bundled exterior texture or its 480 fixed frames. */
export function uploadedTilesetTextureKey(tileset: TilesetDef): string {
  return `uploaded_tileset:${encodeURIComponent(tileset.image.id)}:${tileset.tileSize}:${tileset.tilesPerRow}:${tileset.count}`;
}

function animationName(strip: TilesetAnimationStrip): string {
  return strip.tailTile !== undefined
    ? `uploaded_tiles_${strip.baseTile}_t${strip.tailTile}_${strip.frames}_${strip.fps}`
    : `uploaded_tiles_${strip.baseTile}_${strip.frames}_${strip.fps}`;
}

export function stripFrameTileIds(strip: TilesetAnimationStrip): number[] {
  if (strip.tailTile === undefined) {
    return Array.from({ length: strip.frames }, (_, frame) => strip.baseTile + frame);
  }
  return Array.from({ length: strip.frames }, (_, frame) => (frame === 0 ? strip.baseTile : strip.tailTile! + frame - 1));
}

export function uploadedTilesetAnimationName(tileset: TilesetDef, tile: number): string | null {
  if (tileset.image.type !== "uploaded") return null;
  return tilesetStripAnimationName(tileset, tile);
}

const stripAnimNameByTileset = new WeakMap<readonly TilesetAnimationStrip[], { readonly length: number; readonly byTile: Map<number, string> }>();

function stripAnimationLookup(strips: readonly TilesetAnimationStrip[]): Map<number, string> {
  const cached = stripAnimNameByTileset.get(strips);
  if (cached && cached.length === strips.length) return cached.byTile;
  const byTile = new Map<number, string>();
  for (const strip of strips) {
    const name = animationName(strip);
    for (const tileId of stripFrameTileIds(strip)) {
      if (!byTile.has(tileId)) byTile.set(tileId, name);
    }
  }
  stripAnimNameByTileset.set(strips, { length: strips.length, byTile });
  return byTile;
}

/**
 * 타일셋이 직접 적은 애니메이션 스트립(업로드·번들 공통). 번들 시트에 손으로 그려 붙인 분수·횃불 같은
 * 프레임 묶음도 이 목록으로 움직인다 — 기본 칩셋의 내장 물 스트립(CHIPSET_ANIMATION_STRIPS)과는 별개다.
 */
export function tilesetStripAnimationName(tileset: TilesetDef, tile: number): string | null {
  const strips = tileset.animationStrips;
  if (!strips || strips.length === 0) return null;
  return stripAnimationLookup(strips).get(tile) ?? null;
}

/** 스트립마다 `${textureKey}:${이름}` 애니메이션을 한 번만 만든다. 프레임(tile_N)은 이미 등록돼 있어야 한다. */
const LAZY_STRIP_ANIMATION_THRESHOLD = 256;
const STRIP_ANIMATION_NAME = /^(.*):uploaded_tiles_(\d+)(?:_t(\d+))?_(\d+)_(\d+(?:\.\d+)?)$/u;

/** 스트립 애니메이션 이름(`${텍스처}:uploaded_tiles_${첫칸}[_t${꼬리칸}]_${프레임수}_${fps}`)만으로 그 애니메이션을 처음 쓸 때 만든다. */
export function ensureTilesetStripAnimation(scene: Pick<Phaser.Scene, "anims" | "textures">, name: string): void {
  if (!scene.anims || scene.anims.exists(name)) return;
  const match = STRIP_ANIMATION_NAME.exec(name);
  if (!match) return;
  const key = match[1]!, base = Number(match[2]), tail = match[3] !== undefined ? Number(match[3]) : undefined, frames = Number(match[4]), fps = Number(match[5]);
  if (!scene.textures?.exists(key)) return;
  scene.anims.create({ key: name, frameRate: fps, repeat: -1,
    frames: Array.from({ length: frames }, (_, frame) => ({
      key,
      frame: `tile_${tail === undefined ? base + frame : (frame === 0 ? base : tail + frame - 1)}`,
    })),
  });
}

export function registerTilesetStripAnimations(scene: Phaser.Scene, tileset: TilesetDef, key: string): void {
  if (!scene.textures.exists(key)) return;
  // 스트립이 많은 칩셋(버들항 2,266개)은 다 만들지 않는다 — 칸을 그릴 때 이름으로 만든다(ensureTilesetStripAnimation).
  // 새 게임마다 0.2초를 맵이 쓰지도 않는 분수·횃불 애니메이션에 썼다(2026-10-29 pacing-boot).
  if ((tileset.animationStrips?.length ?? 0) > LAZY_STRIP_ANIMATION_THRESHOLD) return;
  for (const strip of tileset.animationStrips ?? []) {
    const name = `${key}:${animationName(strip)}`;
    if (scene.anims.exists(name)) continue;
    scene.anims.create({ key: name, frameRate: strip.fps, repeat: -1,
      frames: stripFrameTileIds(strip).map((tileId) => ({ key, frame: `tile_${tileId}` })),
    });
  }
}

/**
 * 타일 이식이 업로드 그림판에서 칸을 가져올 수 있다(생성 건물 시트 등). 그 그림판의 자산 id 가 곧 텍스처 키다.
 * 자산 id 는 내용 해시로 짓는다 — 같은 id 의 그림이 바뀌면 이식 베이크 캐시가 낡는다.
 */
export function uploadedGraftSourceIds(project?: Project): string[] {
  const ids = new Set<string>();
  const tilesets = project?.tilesets;
  if (!tilesets) return [];
  const hasPending = hasPendingDefaultTilesets(tilesets);
  for (const id of Object.keys(tilesets)) {
    if (hasPending && pendingDefaultTilesetBuilder(tilesets, id)) continue;
    const tileset = tilesets[id];
    for (const graft of tileset?.tileGrafts ?? []) {
      if (project?.assets.uploaded[graft.sourceChipset]) ids.add(graft.sourceChipset);
    }
  }
  return [...ids];
}

export function loadUploadedTilesets(
  scene: { readonly load: Pick<Phaser.Loader.LoaderPlugin, "image"> },
  project?: Project,
  options: { readonly onlyMapTilesets?: boolean } = {},
): void {
  const queued = new Set<string>();
  const used = options.onlyMapTilesets && project ? mapTilesetIds(project) : null;
  const tilesets = project?.tilesets;
  if (tilesets) {
    const hasPending = hasPendingDefaultTilesets(tilesets);
    for (const id of Object.keys(tilesets)) {
      if (used && !used.has(id)) continue;
      if (hasPending && pendingDefaultTilesetBuilder(tilesets, id)) continue;
      const tileset = tilesets[id];
      if (!tileset || tileset.image.type !== "uploaded") continue;
      const asset = project?.assets.uploaded[tileset.image.id];
      const imageUrl = asset ? uploadedAssetUrl(asset) : "";
      if (!imageUrl) continue;
      const key = uploadedTilesetTextureKey(tileset);
      if (queued.has(key)) continue;
      queued.add(key);
      markChipsetTextureKey(key, tileset.tileSize);
      scene.load.image(key, withInlineAsset(imageUrl));
    }
  }
  for (const id of uploadedGraftSourceIds(project)) {
    const imageUrl = uploadedAssetUrl(project!.assets.uploaded[id]!);
    if (imageUrl && !queued.has(id)) { queued.add(id); markChipsetTextureKey(id, sheetTileSize(project, id)); scene.load.image(id, withInlineAsset(imageUrl)); }
  }
}

export function registerUploadedTilesetFrames(
  scene: Phaser.Scene,
  tileset: TilesetDef,
  key = uploadedTilesetTextureKey(tileset),
): void {
  if (!scene.textures.exists(key)) return;
  const texture = scene.textures.get(key);
  applyRememberedChipsetBands(texture);
  if (tileset.count > LAZY_TILE_FRAME_THRESHOLD) {
    installLazyTileFrames(texture, tileset.count, tileset.tileSize, tileset.tilesPerRow);
  } else {
    const existing = new Set(texture.getFrameNames());
    for (let tile = 0; tile < tileset.count; tile++) {
      const name = `tile_${tile}`;
      if (!existing.has(name)) {
        const origin = frameOriginForTexture(texture, tile, tileset.tilesPerRow, tileset.tileSize);
        texture.add(name, origin.sourceIndex, origin.x, origin.y, tileset.tileSize, tileset.tileSize);
      }
    }
  }
  registerTilesetStripAnimations(scene, tileset, key);
}

export function registerUploadedTilesets(scene: Phaser.Scene, project?: Project): void {
  const tilesets = project?.tilesets;
  if (!tilesets) return;
  const hasPending = hasPendingDefaultTilesets(tilesets);
  for (const id of Object.keys(tilesets)) {
    if (hasPending && pendingDefaultTilesetBuilder(tilesets, id)) continue;
    const tileset = tilesets[id];
    if (!tileset) continue;
    // 아직 되돌리지 않은 지연 번들 타일셋은 그 시트가 실린 뒤에만 읽는다(스트립 등록은 시트가 없으면 어차피 아무것도 안 한다) —
    // 읽으면 번들 정의를 읽고 되돌린다. 시트가 늦게 실리면 실린 뒤 여기를 다시 부른다(bundled.ts).
    if (isPendingLazyTileset(tileset) && !scene.textures.exists(tileset.image.id)) continue;
    if (tileset.image.type === "uploaded") registerUploadedTilesetFrames(scene, tileset);
    // 번들 시트의 저작 스트립: 텍스처 키가 곧 image.id 다(이식·투명색으로 구운 사본은 ensureTilesetTexture 가 맡는다).
    else if (tileset.animationStrips?.length) registerTilesetStripAnimations(scene, tileset, tileset.image.id);
  }
}

function sheetTileSize(project: Project | undefined, assetId: string): number {
  const dict = project?.tilesets;
  if (dict) {
    const hasPending = hasPendingDefaultTilesets(dict);
    const materialized: TilesetDef[] = [];
    for (const id of Object.keys(dict)) {
      if (hasPending && pendingDefaultTilesetBuilder(dict, id)) continue;
      const tileset = dict[id];
      if (!tileset) continue;
      if (tileset.image.type === "uploaded" && tileset.image.id === assetId) return tileset.tileSize;
      materialized.push(tileset);
    }
    for (const tileset of materialized) {
      const graft = tileset.tileGrafts?.find((item) => item.sourceChipset === assetId);
      if (graft?.sourceTileSize) return graft.sourceTileSize;
    }
  }
  return bundledChipsetTileSize(assetId);
}

const pendingSceneTilesets = new WeakMap<Phaser.Scene, Set<string>>();

/**
 * 맵이 쓰는 타일셋. 편집기는 이것만 올리고 나머지는 그 타일셋을 쓰는 맵이 생길 때 올린다.
 * 실측(2026-09-26): 공용 지역 타일셋 21벌이 설치된 팀 호스트 프로젝트에서 쓰지 않는 텍스처 업로드가
 * 부팅 직후 메인 스레드를 잡아 데이터베이스 첫 클릭이 2~3s 늦었다.
 */
export function mapTilesetIds(project: Project): Set<string> {
  return new Set(Object.values(project.maps).map(map => map.tilesetId));
}

/** Import and geometry changes happen after preload. Queue once per atlas, not once per cell. */
export function ensureUploadedTilesetTextures(scene: Phaser.Scene, project: Project, onReady: () => void, options: { readonly onlyMapTilesets?: boolean } = {}): void {
  const pending = pendingSceneTilesets.get(scene) ?? new Set<string>();
  pendingSceneTilesets.set(scene, pending);
  const used = options.onlyMapTilesets ? mapTilesetIds(project) : null;
  const hasPending = hasPendingDefaultTilesets(project.tilesets);
  for (const id of Object.keys(project.tilesets)) {
    if (used && !used.has(id)) continue;
    if (hasPending && pendingDefaultTilesetBuilder(project.tilesets, id)) continue;
    const tileset = project.tilesets[id];
    if (!tileset || tileset.image.type !== "uploaded") continue;
    const key = uploadedTilesetTextureKey(tileset);
    if (scene.textures.exists(key) || pending.has(key)) continue;
    const asset = project.assets.uploaded[tileset.image.id];
    const url = asset ? uploadedAssetUrl(asset) : "";
    if (!url) continue;
    pending.add(key);
    markChipsetTextureKey(key, tileset.tileSize);
    void ensureSceneImageTexture(scene, key, withInlineAsset(url)).then(loaded => {
      pending.delete(key);
      if (!loaded || !scene.sys.isActive()) return;
      registerUploadedTilesetFrames(scene, tileset, loaded);
      onReady();
    });
  }
  // 이식 소스 그림판: 실리기 전에는 ensureTilesetTexture 가 베이크를 미루므로(낡은 캐시 방지) 실린 뒤 다시 그리면 된다.
  for (const id of uploadedGraftSourceIds(project)) {
    if (scene.textures.exists(id) || pending.has(id)) continue;
    const url = uploadedAssetUrl(project.assets.uploaded[id]!);
    if (!url) continue;
    pending.add(id);
    markChipsetTextureKey(id, sheetTileSize(project, id));
    void ensureSceneImageTexture(scene, id, withInlineAsset(url)).then(loaded => {
      pending.delete(id);
      if (loaded && scene.sys.isActive()) onReady();
    });
  }
}
