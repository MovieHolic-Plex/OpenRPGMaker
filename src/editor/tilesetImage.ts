import {
  ASSET_TILESET,
  BUNDLED_EASYRPG_CHIPSET_ASSETS,
  BUNDLED_REFERENCE_CHIPSET_ASSETS,
  registerTilesetTextureFrames,
  TEX_TILESET,
  TILE_FRAME_COUNT,
  unusedGraftSourceTextureKeysForProject,
} from "@/assets/bundled";
import { graftedTilesetImageUrl, setSkippedGraftSourceResolver, setUploadedGraftSourceUrlResolver } from "@/assets/tileGraftImageCache";
import { isExportAssetMode, withInlineAsset } from "@/assets/inlineAssetStore";
import { activeTileGraftSourceChipsets, setUploadedGraftGeometryResolver, tileGraftsTextureSuffix, uploadedGraftGeometryIn } from "@/assets/tileGrafts";
import { chipsetBandRects, sliceChipsetBandSources } from "@/assets/chipsetTextureBands";
import { bakeTilesetTextureCanvas, registerPatchableGraftTexture, tilesetTextureNeedsBake } from "@/assets/tileGraftTexture";
import { normalizeRgbHexColor } from "@/assets/transparentColorKey";
import { rawChipsetTextureKey } from "@/assets/chipsetTransparency";
import { INTERIOR_TEXTURE_KEY } from "@/project/tilesetHarness/themePacks";
import { isWorldTileset, isWorldAnimatedTile } from "@/project/defaults/worldCoastMapping";
import { isCombinedTownHalfTile, isCombinedTownRetroWorldTileset } from "@/project/defaults/combinedTownRetroWorld";
import { isDefaultTilesetTexture, supportsChipsetQuarterComposition, usesCombinedTownWaterBlock } from "@/editor/chipsetComposition";
import { store } from "@/project/store";
import { uploadedAssetUrl } from "@/project/persistence/assetAccessors";
import type { Project, TilesetDef } from "@/project/types";
import type Phaser from "phaser";
import { animationKeyForTile, animationStripForTile } from "@/project/defaults/chipsetAnimation";
import { registerTilesetStripAnimations, registerUploadedTilesetFrames, tilesetStripAnimationName, uploadedTilesetAnimationName, uploadedTilesetTextureKey } from "@/assets/uploadedTilesets";

const DEFAULT_TILESET_IMAGE_URL = `/${ASSET_TILESET}`;

/** Graft-free atlas URL (uploaded bytes or bundled path). Editor and evidence share this base. */
export function tilesetBaseImageUrl(tileset: TilesetDef, project?: Project): string {
  const uploaded = tileset.image.type === "uploaded" ? (project ?? store.getCurrent()).assets.uploaded[tileset.image.id] : undefined;
  if (project && tileset.image.type === "uploaded" && !uploaded) throw new Error("map-rendering-unavailable: draft atlas missing");
  if (project && uploaded && !uploadedAssetUrl(uploaded)) throw new Error("map-rendering-unavailable: draft atlas bytes unresolved");
  return withInlineAsset(
    tileset.image.type === "uploaded"
      ? (uploaded ? uploadedAssetUrl(uploaded) : "") || DEFAULT_TILESET_IMAGE_URL
      : bundledTilesetImageUrl(tileset.image.id) ?? DEFAULT_TILESET_IMAGE_URL,
  );
}

setUploadedGraftGeometryResolver((sourceChipset) => uploadedGraftGeometryIn(store.getCurrent().tilesets, sourceChipset));
const NO_SKIPPED_GRAFT_SOURCES: ReadonlySet<string> = new Set();
setSkippedGraftSourceResolver(() => isExportAssetMode() ? unusedGraftSourceTextureKeysForProject(store.getCurrent()) : NO_SKIPPED_GRAFT_SOURCES);
setUploadedGraftSourceUrlResolver((textureKey) => {
  const asset = store.getCurrent().assets.uploaded[textureKey];
  const url = asset ? uploadedAssetUrl(asset) : "";
  return url ? withInlineAsset(url) : null;
});

export function tilesetImageUrl(tileset: TilesetDef): string {
  const baseUrl = tilesetBaseImageUrl(tileset);
  // 타일 이식이 있으면 베이크 결과(dataURL)를 반환 — 팔레트/DB 미리보기에도 이식 타일이 보인다.
  // 아직 베이크 전이면 베이스 URL 을 임시 반환(베이크는 예약되어 다음 리렌더에 반영).
  // Evidence rendering must not use this transient fallback; see toolImageCanvas.loadTilesetImage.
  return graftedTilesetImageUrl(tileset, baseUrl) ?? baseUrl;
}

export function tilesetTextureKey(tileset: TilesetDef): string {
  const baseKey = baseTilesetTextureKey(tileset);
  const transparentColor = normalizeRgbHexColor(tileset.transparentColor ?? "");
  const transparentSuffix = transparentColor ? `__transparent_${transparentColor.slice(1)}` : "";
  return `${baseKey}${transparentSuffix}${tileGraftsTextureSuffix(tileset)}`;
}

const BUNDLED_CHIPSET_KEYS: ReadonlySet<string> = new Set([...BUNDLED_EASYRPG_CHIPSET_ASSETS, ...BUNDLED_REFERENCE_CHIPSET_ASSETS].map((asset) => asset.textureKey));

type MissingSourceHint = { readonly kind: "uploaded" | "bundled"; readonly sourceChipset: string };
const missingGraftSourceByScene = new WeakMap<Phaser.Scene, Map<string, MissingSourceHint>>();

function missingSourceStillAbsent(
  scene: Phaser.Scene,
  uploaded: Record<string, unknown>,
  hint: MissingSourceHint,
): boolean {
  if (hint.kind === "uploaded") {
    return Boolean(uploaded[hint.sourceChipset]) && !scene.textures.exists(hint.sourceChipset);
  }
  return BUNDLED_CHIPSET_KEYS.has(hint.sourceChipset)
    && !scene.textures.exists(hint.sourceChipset)
    && !scene.textures.exists(rawChipsetTextureKey(hint.sourceChipset));
}

export function ensureTilesetTexture(scene: Phaser.Scene, tileset: TilesetDef): string {
  const textureKey = tilesetTextureKey(tileset);
  if (scene.textures.exists(textureKey)) return textureKey;
  if (!tilesetTextureNeedsBake(tileset)) return textureKey;

  const baseKey = baseTilesetTextureKey(tileset);
  const currentProject = store.getCurrent();
  const uploaded = currentProject.assets.uploaded;
  const unusedBundledSources = unusedGraftSourceTextureKeysForProject(currentProject);
  let sceneMissing = missingGraftSourceByScene.get(scene);
  const priorMissing = sceneMissing?.get(textureKey);
  if (priorMissing && !unusedBundledSources.has(priorMissing.sourceChipset) && missingSourceStillAbsent(scene, uploaded, priorMissing)) {
    return baseKey;
  }

  // Unique source chipset keys (tens of entries instead of thousands of per-tile grafts).
  const sourceChipsets = activeTileGraftSourceChipsets(tileset);
  for (const sourceChipset of sourceChipsets) {
    // 업로드 그림판에서 이식하는 칸은 그 그림판이 실린 뒤에만 굽는다 — 먼저 구우면 빠진 칸이 든 텍스처가 캐시로 남는다.
    if (uploaded[sourceChipset] && !scene.textures.exists(sourceChipset)) {
      if (!sceneMissing) {
        sceneMissing = new Map();
        missingGraftSourceByScene.set(scene, sceneMissing);
      } else if (sceneMissing.size > 256) {
        sceneMissing.clear();
      }
      sceneMissing.set(textureKey, { kind: "uploaded", sourceChipset });
      return baseKey;
    }
    // 프로젝트가 아예 쓰지 않는 번들 이식 소스는 부팅에서 일부러 생략한다(unusedGraftSourceTextureKeys).
    // 빠졌다고 굽기를 미루면 실제로 쓰는 이식 칸까지 전부 __MISSING 마젠타가 되므로 건너뛴다.
    if (unusedBundledSources.has(sourceChipset)) continue;
    // 번들 그림판도 같다 — 부팅 뒤에 들어온 이식(장소 가져오기 등)의 소스 칩셋은 ensureBundledProjectTextures 가 뒤늦게 싣는다.
    // 그 전에 구우면 폭포·다리 칸이 빈칸으로 캐시에 남는다(2026-09-25 너울목 가져오기).
    if (
      BUNDLED_CHIPSET_KEYS.has(sourceChipset)
      && !scene.textures.exists(sourceChipset)
      && !scene.textures.exists(rawChipsetTextureKey(sourceChipset))
    ) {
      if (!sceneMissing) {
        sceneMissing = new Map();
        missingGraftSourceByScene.set(scene, sceneMissing);
      } else if (sceneMissing.size > 256) {
        sceneMissing.clear();
      }
      sceneMissing.set(textureKey, { kind: "bundled", sourceChipset });
      return baseKey;
    }
  }
  sceneMissing?.delete(textureKey);
  // 맵이 안 쓰는 이식 소스는 일부러 싣지 않는다 — 부팅마다 「1802장을 찾지 못해」 경고가 떠 진짜 빠진 소스를 가렸다(VQA #9).
  const canvas = bakeTilesetTextureCanvas(scene, tileset, baseKey, unusedBundledSources);
  if (!canvas) return baseKey;

  // addCanvas 는 캔버스 전체를 getImageData 로 읽는다. 한 장으로 addImage 하면 2048 을 넘는 시트
  // (버들항 2048×7664, 이식 꼬리까지 더 김)가 GL 한도에 걸려 칸 전체가 빈다. 2048 이하 띠로 나눠 올린다.
  const canvasWidth = canvas.width;
  const canvasHeight = canvas.height;
  const sliced = sliceChipsetBandSources(canvas, tileset.tileSize);
  const bands = sliced && sliced.canvases.length > 1 ? sliced.canvases : null;
  if (bands) {
    // 띠 캔버스들로 복사가 끝난 원본 초대형 캔버스(~63MB)를 즉시 해제한다.
    canvas.width = 0;
    canvas.height = 0;
  }
  const texture = bands
    ? scene.textures.create(textureKey, bands)
    : scene.textures.addImage(textureKey, canvas as unknown as HTMLImageElement);
  if (!texture) return baseKey;
  if (bands && sliced) (texture as { __oprnBandCols?: number }).__oprnBandCols = sliced.columns;
  if (textureKey.includes("__grafts_")) {
    const bandRects = bands ? chipsetBandRects(canvasWidth, canvasHeight, tileset.tileSize) : null;
    registerPatchableGraftTexture(scene, textureKey, tileset, bandRects, sliced?.columns ?? 1);
  }

  // 확장 타일셋(count > 480)은 확장분 프레임까지 등록한다(기본 480 은 불변).
  if (tileset.image.type === "uploaded") registerUploadedTilesetFrames(scene, tileset, textureKey);
  else {
    registerTilesetTextureFrames(scene, textureKey, Math.max(TILE_FRAME_COUNT, tileset.count), tileset.tileSize, tileset.tilesPerRow);
    registerTilesetStripAnimations(scene, tileset, textureKey);
  }
  return textureKey;
}

export { isDefaultTilesetTexture, supportsChipsetQuarterComposition };

/**
 * Interior fire and ungrafted World strips animate without enabling town road/tree rules.
 * The combined-town + retro-world sheet animates only its combined-town half (same tile ids,
 * same water strips); the retro-world half stays still exactly like the standalone retro-world sheet.
 */
export function supportsChipsetTileAnimation(tileset: TilesetDef, tile: number): boolean {
  return isDefaultTilesetTexture(tileset)
    || (isCombinedTownRetroWorldTileset(tileset) && isCombinedTownHalfTile(tile))
    || (isWorldTileset(tileset) && isWorldAnimatedTile(tile, tileset))
    || (usesCombinedTownWaterBlock(tileset) && animationStripForTile(tile)?.key.startsWith("chipset_tile_") === true)
    || (tileset.image.type === "bundled" && tileset.image.id === INTERIOR_TEXTURE_KEY
      && animationStripForTile(tile)?.baseTile === 124);
}

function baseTilesetTextureKey(tileset: TilesetDef): string {
  return tileset.image.type === "bundled" ? tileset.image.id : uploadedTilesetTextureKey(tileset);
}

/** The renderer and the preload registry must agree on project-authored animation names. */
export function tilesetAnimationKeyForTile(tileset: TilesetDef, tile: number): string | null {
  return uploadedTilesetAnimationName(tileset, tile)
    ?? (tileset.image.type === "bundled" ? tilesetStripAnimationName(tileset, tile) : null)
    ?? (supportsChipsetTileAnimation(tileset, tile) ? animationKeyForTile(tile) : null);
}

export function tilesetCssImageValue(imageUrl: string): string {
  return cssUrl(imageUrl);
}

export function tilesetTileBackgroundStyle(
  tileset: TilesetDef,
  tile: number,
  previewSize: number | string,
  imageUrl = tilesetImageUrl(tileset),
  imageVariable?: string,
): string {
  const column = tile % tileset.tilesPerRow;
  const row = Math.floor(tile / tileset.tilesPerRow);
  const bgImage = imageVariable ? `background-image:var(${imageVariable})` : `background-image:${cssUrl(imageUrl)}`;
  if (typeof previewSize === "number") {
    return `${bgImage};background-size:${tileset.tilesPerRow * previewSize}px auto;background-position:${-column * previewSize}px ${-row * previewSize}px`;
  }
  return [
    bgImage,
    `background-size:calc(${tileset.tilesPerRow} * ${previewSize}) auto`,
    `background-position:calc(${-column} * ${previewSize}) calc(${-row} * ${previewSize})`,
  ].join(";");
}

const BUNDLED_TILESET_URL_BY_KEY: ReadonlyMap<string, string> = new Map(
  [...BUNDLED_EASYRPG_CHIPSET_ASSETS, ...BUNDLED_REFERENCE_CHIPSET_ASSETS].map((candidate) => [candidate.textureKey, `/${candidate.path}`]),
);

/** 타일셋에 붙이기 전 후보 그래픽의 URL — 그래픽 고르기 미리보기가 쓴다. */
export function tilesetImageSourceUrl(image: TilesetDef["image"]): string {
  if (image.type === "uploaded") {
    const asset = store.getCurrent().assets.uploaded[image.id];
    return withInlineAsset(asset ? uploadedAssetUrl(asset) || DEFAULT_TILESET_IMAGE_URL : DEFAULT_TILESET_IMAGE_URL);
  }
  return withInlineAsset(bundledTilesetImageUrl(image.id) ?? DEFAULT_TILESET_IMAGE_URL);
}

function bundledTilesetImageUrl(textureKey: string): string | null {
  if (textureKey === TEX_TILESET) return DEFAULT_TILESET_IMAGE_URL;
  return BUNDLED_TILESET_URL_BY_KEY.get(textureKey) ?? null;
}

function cssUrl(url: string): string {
  return `url("${url.replaceAll("\"", "\\\"")}")`;
}
