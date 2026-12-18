import { spriteFrameOrigin, type SpriteFrameOrigin } from "@/project/spriteFrameAnchor";
import { BUNDLED_EASYRPG_CHARSET_ASSETS } from "@/assets/bundled";
import { findCharsetAsset } from "@/assets/charsetCatalog";
import { CHARSET_ASSETS } from "@/assets/charsetCatalog";
import { findGiantBossCharsetAsset, isGiantBossCharsetTextureKey } from "@/assets/giantBossCharsets";
import { findGiantAirshipCharsetAsset, isGiantAirshipCharsetTextureKey } from "@/assets/giantAirshipCharsets";
import { EASYRPG_PICTURE_ASSETS } from "@/assets/easyrpgRtp";
import { resolveCc0IconAssetUrl } from "@/assets/cc0IconAssets";
import { beodeulPlaceableObjectForTexture } from "@/assets/beodeulPlaceableObjects";
import { FARMING_CROP_SPRITE_ASSETS } from "@/assets/farmingSprites";
import { isGeneratedMonsterSprite } from "@/assets/generatedMonsterSprites";
import type { Project } from "@/project/types";
import type { Dir } from "@/player/input";
import { charsetIdleFrameIndex, isCharsetLikeTextureKey } from "@/player/charsetMotion";
import { CHARSET_FRAME_WIDTH } from "@/assets/easyrpgRtp";
import { DERIVED_FIELD_FOE_BASE_FRAME, ensureDerivedFieldFoe } from "@/player/fieldFoeSprite";
import { characterRenderScale } from "@/project/characterScale";
import { normalizeCharacterScale } from "@/project/footprint";
import {
  interactivePropFrameIndex,
  interactivePropFrameName,
  interactivePropFromSpriteId,
} from "@/project/interactiveProps";
import {
  transitVehicleFrameForDirection,
  transitVehicleFromSpriteId,
} from "@/project/transitVehicleSprites";
import {
  resolveTilesetKitSprite,
  resolveTilesetTileSprite,
} from "@/project/tilesetEventSprites";
import { tilesetEventTextureKey } from "@/assets/tilesetKitTextures";
import type { EventPageGraphic } from "@/project/types";

export type EventSpriteTexture = {
  readonly texture: string;
  readonly frame: string | number;
  readonly charset?: boolean;
  readonly origin?: SpriteFrameOrigin;
  /** Static battler art is fitted to a field-sized box before authored scale. */
  readonly fitSize?: number;
  /** Battle dot art standing in for a field enemy: the scene may swap it for a derived walking sheet (fieldFoeSprite.ts). */
  readonly monster?: boolean;
  /** Walking sheet derived from battle art: charset frames, scaled like a 24px walking chip. */
  readonly derived?: boolean;
  /** Derived sheet cut at this many times more detail than the usual chip — the authored scale is divided by it so the on-map size stays the same. */
  readonly gain?: number;
  /** 격자 기반 정식 이벤트 그래픽(`iprop:` · `tveh:` · `tile:` · `kit:`). `tileSize / (tileUnitPx ?? 16)` 배율로 그린다. */
  readonly propTileScale?: boolean;
  /** `propTileScale` 의 기준 한 칸 픽셀 크기(생략 = 16). 32px 타일셋에서 뽑은 타일/프리팹은 32. */
  readonly tileUnitPx?: number;
  /** 4방향 차량 이벤트 그래픽(`tveh:<id>`). 방향 변경 시 `up/down/left/right` 프레임으로 전환한다. */
  readonly transitVehicle?: boolean;
  /** 16px 격자 3×3(48×48px) 1:1 거대 보스 걷기 시트. `tileSize / 16` 배율로 그린다. */
  readonly giantTileScale?: boolean;
};

/** Spatial overlay graphics may use catalog picture/charset ids. Event sprites stay on resolveEventSpriteTexture. */
export function resolveSpatialGraphicTexture(
  project: Project,
  resourceId: string,
): EventSpriteTexture | null {
  const existing = resolveEventSpriteTexture(project, resourceId, 0);
  if (existing) return existing;
  if (EASYRPG_PICTURE_ASSETS.some((asset) => asset.id === resourceId)) {
    return { texture: resourceId, frame: "__BASE" };
  }
  const charset = CHARSET_ASSETS.find((asset) => asset.id === resourceId);
  if (charset) return { texture: charset.textureKey, frame: 0 };
  return null;
}

export function resolveEventSpriteTexture(
  project: Project,
  spriteId: string,
  pattern: string | number | undefined
): EventSpriteTexture | null {
  const frame = pattern ?? 0;
  const spriteDef = project.assets.sprites[spriteId];
  const origin = spriteFrameOrigin(spriteDef);
  const anchored = origin ? { origin } : {};
  const uploadedCharsetDefinition = spriteDef?.image.type === "uploaded"
    && project.assets.uploaded[spriteDef.image.id]?.kind === "charset";
  if (spriteDef?.image.type === "bundled") {
    const giant = findGiantBossCharsetAsset(spriteDef.image.id) ?? findGiantAirshipCharsetAsset(spriteDef.image.id);
    if (giant) return { texture: giant.textureKey, frame, charset: true, giantTileScale: true, ...anchored };
    return { texture: spriteDef.image.id, frame, ...anchored };
  }
  if (spriteDef) return { texture: spriteId, frame, ...anchored, ...(uploadedCharsetDefinition ? { charset: true } : {}) };

  // Existing item pictures can depict a real investigation object. They are
  // static images, so a charset frame number must never crop them.
  if (resolveCc0IconAssetUrl(spriteId)) return { texture: spriteId, frame: '__BASE', fitSize: 16 };

  // 멀티프레임 상호작용 오브젝트 정식 이벤트 그래픽(`iprop:<id>`).
  const interactiveProp = interactivePropFromSpriteId(spriteId, project);
  if (interactiveProp) {
    const frameIndex = interactivePropFrameIndex(interactiveProp, pattern);
    return {
      texture: spriteId,
      frame: interactivePropFrameName(frameIndex),
      origin: { x: interactiveProp.anchorX, y: interactiveProp.anchorY },
      propTileScale: true,
    };
  }

  // 4방향 차량 이벤트 그래픽(`tveh:<id>`).
  const vehicle = transitVehicleFromSpriteId(spriteId);
  if (vehicle) {
    return {
      texture: spriteId,
      frame: transitVehicleFrameForDirection(vehicle).name,
      origin: { x: 0.5, y: 1 },
      propTileScale: true,
      transitVehicle: true,
    };
  }

  // 타일셋 1×1 타일 이벤트 그래픽(`tile:<tilesetId>:<tileIndex>`).
  const tileSprite = resolveTilesetTileSprite(project, spriteId);
  if (tileSprite) {
    return {
      texture: tilesetEventTextureKey(tileSprite.tileset),
      frame: tileSprite.frameName,
      origin: { x: 0.5, y: 1 },
      propTileScale: true,
      tileUnitPx: tileSprite.tileSize,
    };
  }

  // 타일셋 멀티타일 프리팹 이벤트 그래픽(`kit:<tilesetId>:<kitId>`).
  const kitSprite = resolveTilesetKitSprite(project, spriteId);
  if (kitSprite) {
    return {
      texture: kitSprite.spriteId,
      frame: "__BASE",
      origin: { x: 0.5, y: 1 },
      propTileScale: true,
      tileUnitPx: kitSprite.tileSize,
    };
  }

  // 버들항 기본 기물(`tex_beodeul_object_<id>`, 1,797종) 정식 이벤트 그래픽.
  if (beodeulPlaceableObjectForTexture(spriteId)) {
    return {
      texture: spriteId,
      frame: "__BASE",
      origin: { x: 0.5, y: 1 },
      propTileScale: true,
    };
  }

  // 농사 작물 성장 스프라이트(`farming-crop-*`, 16×16 단계별 프레임).
  const crop = FARMING_CROP_SPRITE_ASSETS.find((asset) => asset.id === spriteId);
  if (crop) {
    const rawIndex = typeof pattern === "number" ? Math.trunc(pattern) : Number(pattern);
    const frameIndex = Number.isFinite(rawIndex) ? Math.max(0, Math.min(crop.frameCount - 1, rawIndex)) : 0;
    return {
      texture: spriteId,
      frame: frameIndex,
      origin: { x: 0.5, y: 1 },
      propTileScale: true,
    };
  }

  const uploadedKind = project.assets.uploaded[spriteId]?.kind;
  if (uploadedKind === "monster") return { texture: spriteId, frame: "__BASE", fitSize: 32, monster: true };
  if (uploadedKind === "icon") return { texture: spriteId, frame: "__BASE", fitSize: 16 };
  if (uploadedKind === "charset") return { texture: spriteId, frame, charset: true };
  if (isSpriteLikeUpload(uploadedKind)) return { texture: spriteId, frame };
  const giant = findGiantBossCharsetAsset(spriteId) ?? findGiantAirshipCharsetAsset(spriteId);
  if (giant) return { texture: giant.textureKey, frame, charset: true, giantTileScale: true };
  const charset = findCharsetAsset(spriteId);
  if (charset) return { texture: charset.textureKey, frame };
  if (isBundledCharsetTexture(spriteId)) return { texture: spriteId, frame };

  const bundledSprite = Object.values(project.assets.sprites).find(
    (sprite) => sprite.image.type === "bundled" && sprite.image.id === spriteId
  );
  if (bundledSprite) {
    const base = spriteFrameOrigin(bundledSprite);
    return { texture: spriteId, frame, ...(base ? { origin: base } : {}) };
  }
  if (!uploadedKind && isGeneratedMonsterSprite(spriteId)) return { texture: spriteId, frame: "__BASE", fitSize: 32, monster: true };
  return null;
}

/**
 * Field-enemy battle art → derived walking sheet (about 2 tiles, facing, step, shadow, outline + light rim).
 * Explicit charsets never reach here, so a hand-dotted field chip always wins. Falls back to the static battler
 * when the source texture is not loaded yet or its pixels cannot be read.
 */
export function withDerivedFieldFoe(
  scene: Parameters<typeof ensureDerivedFieldFoe>[0],
  texture: EventSpriteTexture | null,
  graphic?: Pick<EventPageGraphic, "scale" | "scaleMode">,
): EventSpriteTexture | null {
  if (!texture?.monster) return texture;
  // A foe enlarged by a whole number (manual ×2 boss) is cut from the battle art at that much more detail and drawn 1:1 — not a blurred chip stretched ×2.
  const detail = graphic?.scaleMode === "manual" && Number.isInteger(graphic.scale) && (graphic.scale ?? 1) >= 2 ? graphic.scale! : 1;
  const made = ensureDerivedFieldFoe(scene, texture.texture, detail);
  return made ? { texture: made.key, frame: DERIVED_FIELD_FOE_BASE_FRAME, charset: true, derived: true, ...(made.gain > 1 ? { gain: made.gain } : {}) } : texture;
}

export function isCharsetSpriteTexture(texture: EventSpriteTexture | null): boolean {
  return !!texture && (texture.charset === true || !!findCharsetAsset(texture.texture) || isGiantBossCharsetTextureKey(texture.texture) || isGiantAirshipCharsetTextureKey(texture.texture));
}

export function eventSpriteScale(
  texture: EventSpriteTexture | null,
  sprite: { readonly width?: number; readonly height?: number },
  authoredScale?: number,
  tileSize = 16,
  scaleMode?: EventPageGraphic["scaleMode"],
  referenceTileSize = tileSize,
  /** 맵 캐릭터 크기 배율(mapCharacterSizeFactor) — 캐릭터 칩에만 곱한다. 상자·그림 이벤트는 칸 크기 그대로. */
  mapCharacterFactor = 1,
): number {
  if (texture?.giantTileScale || (texture && (isGiantBossCharsetTextureKey(texture.texture) || isGiantAirshipCharsetTextureKey(texture.texture)))) {
    return normalizeCharacterScale(authoredScale) * (tileSize / 16) * mapCharacterFactor;
  }
  if (isCharsetSpriteTexture(texture)) {
    // Derived field-foe frames are wider than a 24px chip but must scale exactly like one (never shrink, same on 48px maps).
    return characterRenderScale(texture?.derived ? CHARSET_FRAME_WIDTH : sprite.width, tileSize, { scale: authoredScale, scaleMode }, referenceTileSize) * mapCharacterFactor / (texture?.gain ?? 1);
  }
  const scale = normalizeCharacterScale(authoredScale);
  if (texture?.propTileScale) return scale * (tileSize / (texture.tileUnitPx ?? 16));
  if (!texture?.fitSize) return scale;
  const size = Math.max(sprite.width ?? 0, sprite.height ?? 0);
  return Number.isFinite(size) && size > 0 ? scale * texture.fitSize / size : scale;
}

export function setEventSpritePattern(
  project: Project,
  sprite: { readonly texture: { readonly key: string }; setFrame(frame: string | number): unknown } | undefined,
  pattern: number,
): void {
  if (sprite) sprite.setFrame(resolveEventSpriteTexture(project, sprite.texture.key, pattern)?.frame ?? pattern);
}

export function eventSpriteFrameForDirection(
  texture: EventSpriteTexture | null,
  direction: Dir | undefined
): string | number | undefined {
  if (!texture) return undefined;
  if (texture.transitVehicle) {
    const vehicle = transitVehicleFromSpriteId(texture.texture);
    return vehicle ? transitVehicleFrameForDirection(vehicle, direction).name : texture.frame;
  }
  if (!direction) return texture.frame;
  if (typeof texture.frame !== "number") return texture.frame;
  if (!texture.charset && !isCharsetLikeTextureKey(texture.texture)) return texture.frame;
  return charsetIdleFrameIndex(texture.frame, direction);
}

function isSpriteLikeUpload(kind: string | undefined): boolean {
  return kind === "sprite" || kind === "charset" || kind === "battleCharset" || kind === "monster";
}

function isBundledCharsetTexture(spriteId: string): boolean {
  return BUNDLED_EASYRPG_CHARSET_ASSETS.some((asset) => asset.textureKey === spriteId);
}
