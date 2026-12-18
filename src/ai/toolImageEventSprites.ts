import { spriteFrameOrigin, type SpriteFrameOrigin } from "@/project/spriteFrameAnchor";
import { uploadedSpriteFrame } from "@/project/uploadedSpriteGeometry";
import { uploadedAssetUrl } from "@/project/persistence/assetAccessors";
import { mapTileSize } from "@/project/tileGeometry";
import { findCharsetAsset } from "@/assets/charsetCatalog";
import { findGiantBossCharsetAsset, giantBossFrameSource } from "@/assets/giantBossCharsets";
import { findGiantAirshipCharsetAsset, giantAirshipFrameSource } from "@/assets/giantAirshipCharsets";
import { CC0_ICON_ASSETS, resolveCc0IconAssetUrl } from '@/assets/cc0IconAssets';
import { beodeulObjectImageUrl, beodeulPlaceableObjectForTexture } from "@/assets/beodeulPlaceableObjects";
import { FARMING_CROP_SPRITE_ASSETS } from "@/assets/farmingSprites";
import { generatedMonsterSpriteUrl } from "@/assets/generatedMonsterSprites";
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
import {
  charsetFrameSource,
  decodeCharsetFrameIndex,
  type CharsetDirection,
  type CharsetFrameSource,
} from "@/assets/easyrpgRtp";
import { clearCharsetImageCache, loadKeyedCharsetImage } from "./toolImageCanvas";
import { characterSpriteY, footprintSpriteX } from "@/player/characterDepth";
import {
  normalizeCharacterFootprint,
  normalizeCharacterScale,
  UNIT_FOOTPRINT,
} from "@/project/footprint";
import { resolveEventPage } from "@/project/io/pageResolution";
import type {
  CharacterFootprint,
  EventPage,
  EventPageGraphic,
  EventPriority,
  GameEvent,
  GameMap,
  Project,
} from "@/project/types";

export type RegionKitCell = {
  readonly sx: number;
  readonly sy: number;
  readonly sw: number;
  readonly sh: number;
  readonly dxRatio: number;
  readonly dyRatio: number;
  readonly dwRatio: number;
  readonly dhRatio: number;
};

export type RegionEventSprite = {
  readonly eventId: string;
  readonly priority: EventPriority;
  readonly imageUrl: string;
  readonly preserveAlpha?: boolean;
  readonly frame: CharsetFrameSource;
  /** 멀티타일 타일셋 프리팹(`kit:`)의 셀별 소스·목적지 비율. 있으면 단일 frame 대신 셀들을 순서대로 그린다. */
  readonly kitCells?: readonly RegionKitCell[];
  /** true = draw the whole image (frame size is the field box, not a source rect) — generated monster field sprites. */
  readonly wholeImage?: boolean;
  /** Destination top-left in region canvas pixels (origin at authored ground anchor). */
  readonly destX: number;
  readonly destY: number;
  readonly destW: number;
  readonly destH: number;
  readonly groundX?: number;
  readonly groundY?: number;
};

export type RegionEventSpritesResult =
  | { readonly ok: true; readonly sprites: readonly RegionEventSprite[] }
  | { readonly ok: false; readonly reason: string };

type RegionBox = { readonly x: number; readonly y: number; readonly w: number; readonly h: number };

type ClaimedPageVisual = {
  readonly origin?: SpriteFrameOrigin;
  readonly imageUrl: string;
  readonly preserveAlpha?: boolean;
  readonly frame: CharsetFrameSource;
  readonly kitCells?: readonly RegionKitCell[];
  readonly wholeImage?: boolean;
  readonly propTileScale?: boolean;
  readonly tileUnitPx?: number;
  readonly scale: number;
  readonly footprint: CharacterFootprint;
  readonly priority: EventPriority;
};

const PRIORITY_ORDER: Record<EventPriority, number> = { below: 0, same: 1, above: 2 };
/**
 * Map events inside a show_map_region clip, using only canonical charset/uploaded graphics.
 * Every page graphic is a claimed visual (same contract as mapVisualContent). Unsupported graphics
 * fail closed. Multi-variant page states draw the page active at game start (runtime page rule).
 */
export function resolveRegionEventSprites(
  project: Project,
  map: GameMap,
  region: RegionBox,
  pixelsPerTile: number,
): RegionEventSpritesResult {
  const sprites: RegionEventSprite[] = [];
  for (const event of map.events) {
    if (!anchorInRegion(event, region)) continue;
    const resolved = resolveEventSprite(project, event, region, pixelsPerTile, mapTileSize(map));
    if (!resolved.ok) return resolved;
    if (resolved.sprite) sprites.push(resolved.sprite);
  }
  sprites.sort((a, b) => {
    const priority = PRIORITY_ORDER[a.priority] - PRIORITY_ORDER[b.priority];
    if (priority !== 0) return priority;
    return (a.groundY ?? a.destY + a.destH) - (b.groundY ?? b.destY + b.destH)
      || (a.groundX ?? a.destX) - (b.groundX ?? b.destX) || a.eventId.localeCompare(b.eventId);
  });
  return { ok: true, sprites };
}

export async function drawRegionEventSprites(
  context: CanvasRenderingContext2D,
  sprites: readonly RegionEventSprite[],
): Promise<void> {
  for (const sprite of sprites) {
    const image = sprite.preserveAlpha ? await loadUnkeyedSpriteImage(sprite.imageUrl) : await loadKeyedCharsetImage(sprite.imageUrl);
    if (sprite.kitCells && sprite.kitCells.length > 0) {
      for (const cell of sprite.kitCells) {
        context.drawImage(
          image,
          cell.sx,
          cell.sy,
          cell.sw,
          cell.sh,
          sprite.destX + cell.dxRatio * sprite.destW,
          sprite.destY + cell.dyRatio * sprite.destH,
          cell.dwRatio * sprite.destW,
          cell.dhRatio * sprite.destH,
        );
      }
      continue;
    }
    context.drawImage(
      image,
      sprite.wholeImage ? 0 : sprite.frame.x,
      sprite.wholeImage ? 0 : sprite.frame.y,
      sprite.wholeImage ? image.naturalWidth : sprite.frame.width,
      sprite.wholeImage ? image.naturalHeight : sprite.frame.height,
      sprite.destX,
      sprite.destY,
      sprite.destW,
      sprite.destH,
    );
  }
}

export function clearToolImageEventSpriteCache(): void {
  clearCharsetImageCache();
}

function resolveEventSprite(
  project: Project,
  event: GameEvent,
  region: RegionBox,
  pixelsPerTile: number,
  tileSize: number,
): { readonly ok: true; readonly sprite: RegionEventSprite | null } | { readonly ok: false; readonly reason: string } {
  const claimed = claimedPageVisuals(project, event);
  if (!claimed.ok) return claimed;
  if (claimed.visuals.length === 0) return { ok: true, sprite: null };
  // 페이지마다 모습이 다르면(닫힌 상자/열린 상자 같은 표준 2페이지) 한 장에 다 그릴 수 없다.
  // 예전에는 여기서 실패해 프로젝트 전체 검수가 보통 상자 하나로 멈췄다(2026-09-23 도그푸딩).
  // 런타임과 같은 규칙으로 **게임 시작 시점에 켜지는 페이지**(조건이 맞는 마지막 페이지)를 그린다.
  const visual = claimed.visuals.length === 1 ? claimed.visuals[0] : startPageVisual(project, event);
  if (!visual) return { ok: true, sprite: null };
  const worldScale = pixelsPerTile / tileSize;
  const propScale = visual.propTileScale ? tileSize / (visual.tileUnitPx ?? 16) : 1;
  const destW = visual.frame.width * worldScale * visual.scale * propScale;
  const destH = visual.frame.height * worldScale * visual.scale * propScale;
  const feetX = (footprintSpriteX(event.x, visual.footprint, tileSize) - region.x * tileSize) * worldScale;
  const feetY = (characterSpriteY(event.y, tileSize) - region.y * tileSize) * worldScale;
  return {
    ok: true,
    sprite: {
      eventId: event.id,
      priority: visual.priority,
      imageUrl: visual.imageUrl,
      preserveAlpha: visual.preserveAlpha,
      frame: visual.frame,
      ...(visual.kitCells ? { kitCells: visual.kitCells } : {}),
      ...(visual.wholeImage ? { wholeImage: true } : {}),
      destX: feetX - destW * (visual.origin?.x ?? 0.5),
      destY: feetY - destH * (visual.origin?.y ?? 1),
      destW,
      destH,
      groundX: feetX,
      groundY: feetY,
    },
  };
}

function startPageVisual(project: Project, event: GameEvent): ClaimedPageVisual | undefined {
  const start = project.session;
  const page = resolveEventPage(event, {
    switches: start.switches ?? {},
    variables: start.variables ?? {},
    selfSwitches: {},
    inventory: start.inventory ?? {},
    partyActorIds: start.partyActorIds ?? [],
    gold: start.gold ?? 0,
    timers: start.timers ?? {},
  });
  return page ? pageVisual(project, page) ?? undefined : undefined;
}

function pageVisual(project: Project, page: EventPage): ClaimedPageVisual | null {
  const graphic = page.graphic;
  if (!graphic || graphic.transparent === true || !graphic.sprite) return null;
  const resolved = graphicVisual(project, graphic);
  if (!resolved) return null;
  return {
    ...resolved,
    scale: normalizeCharacterScale(graphic.scale) * (resolved.fitScale ?? 1),
    footprint: normalizeCharacterFootprint(page.footprint ?? UNIT_FOOTPRINT),
    priority: page.priority,
  };
}

function claimedPageVisuals(
  project: Project,
  event: GameEvent,
): { readonly ok: true; readonly visuals: readonly ClaimedPageVisual[] } | { readonly ok: false; readonly reason: string } {
  const pages = previewPages(event);
  const byKey = new Map<string, ClaimedPageVisual>();
  for (const page of pages) {
    const graphic = page.graphic;
    if (!graphic || graphic.transparent === true || !graphic.sprite) continue;
    const resolved = graphicVisual(project, graphic);
    if (!resolved) {
      return {
        ok: false,
        reason: `map-event-rendering-unavailable: event ${event.id} graphic ${graphic.sprite.id} is not a supported charset/image for show_map_region; no approval`,
      };
    }
    const visual: ClaimedPageVisual = {
      ...resolved,
      scale: normalizeCharacterScale(graphic.scale) * (resolved.fitScale ?? 1),
      footprint: normalizeCharacterFootprint(page.footprint ?? UNIT_FOOTPRINT),
      priority: page.priority,
    };
    byKey.set(pageVisualKey(visual), visual);
  }
  return { ok: true, visuals: [...byKey.values()] };
}

function previewPages(event: GameEvent): readonly EventPage[] {
  if (event.pages && event.pages.length > 0) return event.pages;
  if (event.sprite) {
    return [{
      id: `${event.id}_legacy`,
      name: event.name ?? event.id,
      conditions: [],
      graphic: { sprite: event.sprite },
      trigger: event.trigger,
      priority: "same",
      movement: { type: "fixed", speed: 3, frequency: 3 },
      commands: event.commands,
    }];
  }
  return [];
}

function pageVisualKey(visual: ClaimedPageVisual): string {
  return [
    visual.imageUrl,
    visual.preserveAlpha ? "alpha" : "charset-key",
    visual.frame.x,
    visual.frame.y,
    visual.frame.width,
    visual.frame.height,
    visual.origin?.x ?? 0.5,
    visual.origin?.y ?? 1,
    visual.scale,
    visual.footprint.width,
    visual.footprint.height,
    visual.priority,
  ].join(":");
}

function anchorInRegion(event: GameEvent, region: RegionBox): boolean {
  return event.x >= region.x && event.x < region.x + region.w
    && event.y >= region.y && event.y < region.y + region.h;
}

function graphicVisual(project: Project, graphic: EventPageGraphic): { imageUrl: string; frame: CharsetFrameSource; kitCells?: readonly RegionKitCell[]; preserveAlpha?: boolean; fitScale?: number; origin?: SpriteFrameOrigin; wholeImage?: boolean; propTileScale?: boolean; tileUnitPx?: number } | null {
  const id = graphic.sprite?.id;
  if (!id) return null;
  const def = project.assets.sprites[id];
  // 필드 적의 생성 몬스터 그림(generated-enemy-*): 런타임은 초상 한 장을 32px 상자에 맞춰 그린다(eventSpriteResources fitSize 32).
  // 여기서 모르면 필드 적이 하나만 있어도 show_map_region 전체가 거절돼 조수가 던전을 한 번도 못 봤다(2026-10-22 assistant-dungeons 기준선).
  const monsterUrl = !def && !project.assets.uploaded[id] ? generatedMonsterSpriteUrl(id) : null;
  if (monsterUrl) return { imageUrl: monsterUrl, frame: { x: 0, y: 0, width: 32, height: 32 }, preserveAlpha: true, wholeImage: true };
  // 프로젝트에 넣은 적 그림(업로드 kind monster — 『폴른 스타』의 새 전투 시트, v2 가 고른 현행 세트): 런타임은 그 초상(서 있는 칸) 한 장을
  // 32px 상자에 맞춰 세운다(eventSpriteResources 의 uploadedKind monster). 번들 그림만 알던 위 줄은 업로드가 있으면 비켜서, 현행 그림 적이
  // 하나라도 선 맵은 통째로 못 찍었다(2026-11-12 r1s-fun: 화면 검수가 7장 중 3장을 못 봤다).
  const ownMonster = !def && project.assets.uploaded[id]?.kind === "monster" ? project.assets.uploaded[id] : undefined;
  if (ownMonster) {
    const url = uploadedAssetUrl(ownMonster);
    return url ? { imageUrl: url, frame: fieldFoeBox(ownMonster.meta.width, ownMonster.meta.height), preserveAlpha: true, wholeImage: true } : null;
  }
  const iconUrl = resolveCc0IconAssetUrl(id);
  const icon = CC0_ICON_ASSETS.find(asset => asset.id === id);
  if (!def && iconUrl && icon) return { imageUrl: iconUrl,
    frame: {x:0,y:0,width:icon.imageWidth,height:icon.imageHeight}, preserveAlpha:true,
    fitScale:16 / Math.max(icon.imageWidth,icon.imageHeight) };
  const prop = interactivePropFromSpriteId(id, project);
  if (prop) {
    const frameIndex = interactivePropFrameIndex(prop, graphic.pattern);
    return {
      imageUrl: interactivePropStripUrl(prop, project),
      frame: { x: frameIndex * prop.frameWidth, y: 0, width: prop.frameWidth, height: prop.frameHeight },
      preserveAlpha: true,
      origin: { x: prop.anchorX, y: prop.anchorY },
      propTileScale: true,
    };
  }
  const vehicle = transitVehicleFromSpriteId(id);
  if (vehicle) {
    const { rect } = transitVehicleFrameForDirection(vehicle, graphic.direction);
    return {
      imageUrl: transitVehicleImageUrl(vehicle),
      frame: { x: rect.x, y: rect.y, width: rect.w, height: rect.h },
      preserveAlpha: true,
      origin: { x: 0.5, y: 1 },
      propTileScale: true,
    };
  }
  const tileSprite = resolveTilesetTileSprite(project, id);
  if (tileSprite) {
    return {
      imageUrl: tilesetImageUrl(tileSprite.tileset),
      frame: {
        x: tileSprite.column * tileSprite.tileSize,
        y: tileSprite.row * tileSprite.tileSize,
        width: tileSprite.tileSize,
        height: tileSprite.tileSize,
      },
      preserveAlpha: true,
      origin: { x: 0.5, y: 1 },
      propTileScale: true,
      tileUnitPx: tileSprite.tileSize,
    };
  }
  const kitSprite = resolveTilesetKitSprite(project, id);
  if (kitSprite) {
    const { tileset, kit, width, height, tileSize } = kitSprite;
    const tileCount = Math.max(1, tileset.count || 0);
    const cols = Math.max(1, tileset.tilesPerRow || 1);
    const cells: RegionKitCell[] = [];
    const pushTile = (tileIdx: number | undefined, col: number, row: number): void => {
      if (typeof tileIdx !== "number" || !Number.isInteger(tileIdx) || tileIdx < 0 || tileIdx >= tileCount) return;
      cells.push({
        sx: (tileIdx % cols) * tileSize,
        sy: Math.floor(tileIdx / cols) * tileSize,
        sw: tileSize,
        sh: tileSize,
        dxRatio: col / width,
        dyRatio: row / height,
        dwRatio: 1 / width,
        dhRatio: 1 / height,
      });
    };
    for (let row = 0; row < height; row += 1) {
      const rowDef = kit.rows[row];
      if (!rowDef) continue;
      for (let col = 0; col < width; col += 1) {
        pushTile(rowDef.tiles[col], col, row);
        pushTile(rowDef.upperTiles?.[col], col, row);
      }
    }
    return {
      imageUrl: tilesetImageUrl(tileset),
      frame: { x: 0, y: 0, width: width * tileSize, height: height * tileSize },
      kitCells: cells,
      preserveAlpha: true,
      origin: { x: 0.5, y: 1 },
      propTileScale: true,
      tileUnitPx: tileSize,
    };
  }
  const beodeulObject = beodeulPlaceableObjectForTexture(id);
  if (beodeulObject) {
    return {
      imageUrl: beodeulObjectImageUrl(beodeulObject),
      frame: { x: 0, y: 0, width: beodeulObject.widthPx, height: beodeulObject.heightPx },
      preserveAlpha: true,
      origin: { x: 0.5, y: 1 },
      propTileScale: true,
    };
  }
  const crop = FARMING_CROP_SPRITE_ASSETS.find((asset) => asset.id === id);
  if (crop) {
    const rawIndex = typeof graphic.pattern === "number" ? Math.trunc(graphic.pattern) : Number(graphic.pattern);
    const frameIndex = Number.isFinite(rawIndex) ? Math.max(0, Math.min(crop.frameCount - 1, rawIndex)) : 0;
    return {
      imageUrl: `/${crop.path}`,
      frame: { x: frameIndex * crop.frameWidth, y: 0, width: crop.frameWidth, height: crop.frameHeight },
      preserveAlpha: true,
      origin: { x: 0.5, y: 1 },
      propTileScale: true,
    };
  }
  const asset = project.assets.uploaded[def?.image.type === "uploaded" ? def.image.id : id];
  if (asset?.kind === "sprite") {
    const frame = uploadedSpriteFrame(asset, graphic.pattern ?? 0);
    const imageUrl = uploadedAssetUrl(asset);
    return frame && imageUrl ? { imageUrl, frame, preserveAlpha: true, origin: spriteFrameOrigin(def) } : null;
  }
  const giantId = def?.image.type === "bundled" ? def.image.id : id;
  const giantBoss = findGiantBossCharsetAsset(giantId);
  const giantAirship = giantBoss ? undefined : findGiantAirshipCharsetAsset(giantId);
  const giant = giantBoss ?? giantAirship;
  if (giant) {
    const selection = typeof graphic.pattern === "number"
      ? decodeCharsetFrameIndex(graphic.pattern)
      : { characterIndex: 0, direction: isCharsetDirection(graphic.direction) ? graphic.direction : "down", pattern: 1 };
    return {
      imageUrl: `/${giant.path}`,
      frame: (giantBoss ? giantBossFrameSource : giantAirshipFrameSource)(selection, giant.cellWidth, giant.cellHeight),
      preserveAlpha: true,
      origin: spriteFrameOrigin(def),
      propTileScale: true,
    };
  }
  const imageUrl = charsetImageUrl(project, id);
  return imageUrl ? { imageUrl, frame: frameSourceForGraphic(graphic), origin: spriteFrameOrigin(def) } : null;
}

/** 필드 적 그림의 상자 — 긴 변 32px(약 2칸), 비율 그대로(런타임 fitSize 32). 크기를 모르면 정사각. */
function fieldFoeBox(width: number | undefined, height: number | undefined): CharsetFrameSource {
  const w = width && width > 0 ? width : 1, h = height && height > 0 ? height : 1;
  const fit = 32 / Math.max(w, h);
  return { x: 0, y: 0, width: Math.max(1, Math.round(w * fit)), height: Math.max(1, Math.round(h * fit)) };
}

async function loadUnkeyedSpriteImage(url: string): Promise<HTMLImageElement> {
  const image = new Image(); image.src = url; await image.decode(); return image;
}

function frameSourceForGraphic(graphic: EventPageGraphic): CharsetFrameSource {
  if (typeof graphic.pattern === "number") {
    return charsetFrameSource(decodeCharsetFrameIndex(graphic.pattern));
  }
  const direction = isCharsetDirection(graphic.direction) ? graphic.direction : "down";
  return charsetFrameSource({ characterIndex: 0, direction, pattern: 1 });
}

function isCharsetDirection(value: unknown): value is CharsetDirection {
  return value === "down" || value === "left" || value === "right" || value === "up";
}

function charsetImageUrl(project: Project, spriteId: string): string | null {
  const bundled = findCharsetAsset(spriteId);
  if (bundled) return `/${bundled.path}`;
  // SQLite 정본(편집기·호스트)의 업로드는 dataUrl 대신 ref 로 온다 — dataUrl 만 보면 에메랄드 필드 인물이 있는 몬스터 맵 전부에서
  // show_map_region 이 거절됐다(2026-10-06 실편집기 이어 고치기). 읽기는 uploadedAssetUrl 하나로.
  const uploaded = project.assets.uploaded[spriteId];
  if (uploaded?.kind === "charset") { const url = uploadedAssetUrl(uploaded); if (url) return url; }
  const spriteDef = project.assets.sprites[spriteId];
  if (spriteDef?.image.type === "bundled") {
    const nested = findCharsetAsset(spriteDef.image.id);
    if (nested) return `/${nested.path}`;
  }
  if (spriteDef?.image.type === "uploaded") {
    const asset = project.assets.uploaded[spriteDef.image.id];
    const url = asset ? uploadedAssetUrl(asset) : "";
    if (url) return url;
  }
  return null;
}

