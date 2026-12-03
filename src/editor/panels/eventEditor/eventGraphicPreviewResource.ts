import { findCharsetAsset, projectCharsetAssets, type CharsetPickerAsset } from "@/assets/charsetCatalog";
import { findGiantBossCharsetAsset } from "@/assets/giantBossCharsets";
import { findGiantAirshipCharsetAsset } from "@/assets/giantAirshipCharsets";
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import { CC0_ICON_ASSETS, resolveCc0IconAssetUrl } from "@/assets/cc0IconAssets";
import { beodeulObjectImageUrl, beodeulPlaceableObjectForTexture } from "@/assets/beodeulPlaceableObjects";
import { FARMING_CROP_SPRITE_ASSETS } from "@/assets/farmingSprites";
import { generatedMonsterSpriteUrl, isGeneratedMonsterSprite } from "@/assets/generatedMonsterSprites";
import { eventSpriteFrameForDirection, resolveEventSpriteTexture } from "@/player/eventSpriteResources";
import { resolveEventAppearanceGraphic } from "@/project/characterAppearances";
import { uploadedAssetUrl } from "@/project/persistence/assetAccessors";
import { uploadedSpriteFrame, uploadedSpriteGeometry } from "@/project/uploadedSpriteGeometry";
import {
  interactivePropFrameIndex,
  interactivePropFromSpriteId,
  interactivePropStripUrl,
} from "@/project/interactiveProps";
import {
  transitVehicleFrameForDirection,
  transitVehicleFromSpriteId,
  transitVehicleImageUrl,
} from "@/project/transitVehicleSprites";
import {
  resolveTilesetKitSprite,
  resolveTilesetTileSprite,
} from "@/project/tilesetEventSprites";
import { tilesetImageUrl } from "@/editor/tilesetImage";
import type { EventPageGraphic, Project, SectionStructureKitDef, TilesetDef } from "@/project/types";

export type EventGraphicPreviewResource =
  | { readonly kind: "charset"; readonly asset: CharsetPickerAsset; readonly frameIndex: number }
  | {
    readonly kind: "sprite";
    readonly path: string;
    readonly frameIndex: number;
    readonly frame: { readonly x: number; readonly y: number; readonly width: number; readonly height: number };
    readonly sheet: { readonly width: number; readonly height: number };
    readonly fitSize?: number;
    readonly wholeImage?: boolean;
    readonly propTileScale?: boolean;
    readonly tileUnitPx?: number;
    readonly origin?: { readonly x: number; readonly y: number };
  }
  | {
    readonly kind: "tileKit";
    readonly path: string;
    readonly tileset: TilesetDef;
    readonly kit: SectionStructureKitDef;
    readonly width: number;
    readonly height: number;
    readonly tileSize: number;
    readonly origin: { readonly x: number; readonly y: number };
  };

/** Use the map's resource lookup; only charset sheets use RM2000 frame slicing. */
export function eventGraphicPreviewResource(project: Project, authored: EventPageGraphic): EventGraphicPreviewResource | null {
  const graphic = resolveEventAppearanceGraphic(project, authored);
  const id = graphic.sprite?.id;
  if (!id) return null;
  const texture = resolveEventSpriteTexture(project, id, graphic.pattern);
  if (!texture) return null;
  const def = (project.assets.sprites as Partial<typeof project.assets.sprites>)[id];
  const imageId = def?.image.id ?? texture.texture;
  const charset = projectCharsetAssets(project).find(asset => asset.textureKey === imageId)
    ?? findCharsetAsset(imageId)
    ?? findGiantBossCharsetAsset(imageId)
    ?? findGiantAirshipCharsetAsset(imageId);
  if (charset) {
    const defaultFrame = charsetFrameIndex({ characterIndex: 0, direction: graphic.direction ?? "down", pattern: 1 });
    const frame = eventSpriteFrameForDirection({ ...texture, charset: true, frame: graphic.pattern ?? defaultFrame }, graphic.direction);
    return { kind: "charset", asset: charset, frameIndex: typeof frame === "number" ? frame : defaultFrame };
  }
  const uploaded = project.assets.uploaded[imageId];
  if (uploaded?.kind === "sprite") {
    const sheet = uploadedSpriteGeometry(uploaded);
    const frameIndex = graphic.pattern ?? 0;
    const frame = uploadedSpriteFrame(uploaded, frameIndex);
    const path = uploadedAssetUrl(uploaded);
    return sheet && frame && path ? { kind: "sprite", path, sheet, frame, frameIndex } : null;
  }
  if (uploaded?.kind === "monster") {
    const path = uploadedAssetUrl(uploaded);
    if (!path) return null;
    const w = uploaded.meta.width && uploaded.meta.width > 0 ? uploaded.meta.width : 32;
    const h = uploaded.meta.height && uploaded.meta.height > 0 ? uploaded.meta.height : 32;
    const sheet = { width: w, height: h };
    return { kind: "sprite", path, sheet, frame: { x: 0, y: 0, ...sheet }, frameIndex: 0, fitSize: 32, wholeImage: true };
  }
  if (!def && isGeneratedMonsterSprite(id)) {
    const path = generatedMonsterSpriteUrl(id);
    if (!path) return null;
    const sheet = { width: 32, height: 32 };
    return { kind: "sprite", path, sheet, frame: { x: 0, y: 0, ...sheet }, frameIndex: 0, fitSize: 32, wholeImage: true };
  }
  const beodeulObject = beodeulPlaceableObjectForTexture(id);
  if (beodeulObject) {
    const sheet = { width: beodeulObject.widthPx, height: beodeulObject.heightPx };
    return {
      kind: "sprite",
      path: beodeulObjectImageUrl(beodeulObject),
      sheet,
      frame: { x: 0, y: 0, ...sheet },
      frameIndex: 0,
      propTileScale: true,
      origin: { x: 0.5, y: 1 },
    };
  }
  const crop = FARMING_CROP_SPRITE_ASSETS.find((asset) => asset.id === id);
  if (crop) {
    const rawIndex = typeof graphic.pattern === "number" ? Math.trunc(graphic.pattern) : Number(graphic.pattern);
    const frameIndex = Number.isFinite(rawIndex) ? Math.max(0, Math.min(crop.frameCount - 1, rawIndex)) : 0;
    return {
      kind: "sprite",
      path: `/${crop.path}`,
      sheet: { width: crop.frameWidth * crop.frameCount, height: crop.frameHeight },
      frame: { x: frameIndex * crop.frameWidth, y: 0, width: crop.frameWidth, height: crop.frameHeight },
      frameIndex,
      propTileScale: true,
      origin: { x: 0.5, y: 1 },
    };
  }
  const icon = !def && CC0_ICON_ASSETS.find(asset => asset.id === id);
  const path = icon && resolveCc0IconAssetUrl(id);
  if (icon && path) {
    const sheet = { width: icon.imageWidth, height: icon.imageHeight };
    return { kind: "sprite", path, sheet, frame: { x: 0, y: 0, ...sheet }, frameIndex: 0, fitSize: texture.fitSize };
  }
  const prop = interactivePropFromSpriteId(id, project);
  if (prop) {
    const frameIndex = interactivePropFrameIndex(prop, graphic.pattern);
    const sheet = { width: prop.frameWidth * prop.frames, height: prop.frameHeight };
    const frame = { x: frameIndex * prop.frameWidth, y: 0, width: prop.frameWidth, height: prop.frameHeight };
    return {
      kind: "sprite",
      path: interactivePropStripUrl(prop, project),
      sheet,
      frame,
      frameIndex,
      propTileScale: true,
      origin: { x: prop.anchorX, y: prop.anchorY },
    };
  }
  const vehicle = transitVehicleFromSpriteId(id);
  if (vehicle) {
    const { rect } = transitVehicleFrameForDirection(vehicle, graphic.direction);
    return {
      kind: "sprite",
      path: transitVehicleImageUrl(vehicle),
      sheet: { width: vehicle.width, height: vehicle.height },
      frame: { x: rect.x, y: rect.y, width: rect.w, height: rect.h },
      frameIndex: 0,
      propTileScale: true,
      origin: { x: 0.5, y: 1 },
    };
  }
  const tileSprite = resolveTilesetTileSprite(project, id);
  if (tileSprite) {
    const rows = Math.max(1, Math.ceil(tileSprite.tileset.count / tileSprite.tilesPerRow));
    return {
      kind: "sprite",
      path: tilesetImageUrl(tileSprite.tileset),
      sheet: { width: tileSprite.tilesPerRow * tileSprite.tileSize, height: rows * tileSprite.tileSize },
      frame: {
        x: tileSprite.column * tileSprite.tileSize,
        y: tileSprite.row * tileSprite.tileSize,
        width: tileSprite.tileSize,
        height: tileSprite.tileSize,
      },
      frameIndex: 0,
      propTileScale: true,
      tileUnitPx: tileSprite.tileSize,
      origin: { x: 0.5, y: 1 },
    };
  }
  const kitSprite = resolveTilesetKitSprite(project, id);
  if (kitSprite) {
    return {
      kind: "tileKit",
      path: tilesetImageUrl(kitSprite.tileset),
      tileset: kitSprite.tileset,
      kit: kitSprite.kit,
      width: kitSprite.width,
      height: kitSprite.height,
      tileSize: kitSprite.tileSize,
      origin: { x: 0.5, y: 1 },
    };
  }
  return null;
}
