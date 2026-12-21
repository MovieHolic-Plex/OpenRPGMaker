import type { CharsetPickerAsset } from "@/assets/charsetCatalog";
import { applyCharsetFrameCrop, charsetFrameCropPosition, type CharsetCellDimensions } from "@/assets/charsetFrameCrop";
import { isGiantBossCharsetTextureKey } from "@/assets/giantBossCharsets";
import { isGiantAirshipCharsetTextureKey } from "@/assets/giantAirshipCharsets";
import {
  decodeCharsetFrameIndex,
  type CharsetFrameSelection,
} from "@/assets/easyrpgRtp";
import { RESOURCE_SLICING } from "@/assets/resourceSlicing";
import { normalizeCharacterScale } from "@/project/footprint";
import { characterRenderScale } from "@/project/characterScale";
import { projectReferenceTileSize } from "@/project/mapViewScale";
import type { AutonomousMovement, CharacterFootprint, EventPageGraphic } from "@/project/types";
import { resolveEventAppearanceGraphic } from "@/project/characterAppearances";
import { store } from "@/project/store";
import { eventGraphicPreviewResource } from "./eventGraphicPreviewResource";
import { renderKitMosaicElement } from "./npcGraphicObjectTabs";

const PREVIEW_SCALE = 2;
/** Compact icons for event list / world cards (~16.5×22). */
const ICON_PREVIEW_SCALE = 0.6875;
/**
 * Page-tab thumbnails: 36×48 charset cell (scale 1.5) so the side-strip tab
 * (72px tall with number overlay padding) shows the same full frame as the
 * graphic panel without CSS max-size squashing the crop.
 */
export const PAGE_TAB_ICON_PREVIEW_SCALE = 1.5;

export function renderEventGraphicPreview(graphic: EventPageGraphic, movementType: AutonomousMovement = "fixed"): HTMLElement {
  return renderEventGraphicElement(graphic, "event-graphic-preview", PREVIEW_SCALE, movementType, "event-page-graphic-preview");
}

export function renderEventGraphicIcon(
  graphic: EventPageGraphic,
  options?: { readonly scale?: number }
): HTMLElement {
  return renderEventGraphicElement(
    graphic,
    "event-graphic-preview event-graphic-icon-preview",
    options?.scale ?? ICON_PREVIEW_SCALE,
    "fixed",
    "event-page-graphic-icon-preview"
  );
}

function renderEventGraphicElement(
  graphic: EventPageGraphic,
  className: string,
  scale: number,
  movementType: AutonomousMovement,
  testId: string,
  fitSpriteToCell = true,
): HTMLElement {
  graphic = resolveEventAppearanceGraphic(store.getCurrent(), graphic);
  const preview = document.createElement("div");
  preview.className = className;
  preview.dataset.testid = testId;

  const spriteId = graphic.sprite?.id;
  if (!spriteId) {
    preview.dataset.empty = "true";
    return preview;
  }

  preview.dataset.spriteId = spriteId;
  const resource = eventGraphicPreviewResource(store.getCurrent(), graphic);
  if (!resource) {
    preview.dataset.unsupported = "true";
    preview.title = spriteId;
    return preview;
  }

  if (resource.kind === "tileKit") {
    const kitPixelW = resource.width * resource.tileSize;
    const kitPixelH = resource.height * resource.tileSize;
    const previewScale = fitSpriteToCell ? scale * Math.min(CELL_PX / kitPixelW, CELL_PY / kitPixelH) : scale;
    const maxW = Math.max(8, Math.round(kitPixelW * previewScale));
    const maxH = Math.max(8, Math.round(kitPixelH * previewScale));
    preview.dataset.graphicKind = "tileKit";
    preview.style.width = `${maxW}px`;
    preview.style.height = `${maxH}px`;
    preview.style.display = "flex";
    preview.style.alignItems = "center";
    preview.style.justifyContent = "center";
    preview.append(renderKitMosaicElement(resource.tileset, resource.kit, resource.path, maxW, maxH, false));
    return preview;
  }

  if (resource.kind === "sprite") {
    const { frame, sheet } = resource;
    const previewScale = fitSpriteToCell ? scale * Math.min(CELL_PX / frame.width, CELL_PY / frame.height) : scale;
    preview.dataset.graphicKind = "sprite";
    preview.dataset.pattern = String(resource.frameIndex);
    preview.style.boxSizing = "content-box";
    preview.style.backgroundClip = "padding-box";
    preview.style.backgroundRepeat = "no-repeat";
    preview.style.imageRendering = "pixelated";
    preview.style.width = `${frame.width * previewScale}px`;
    preview.style.height = `${frame.height * previewScale}px`;
    preview.style.backgroundImage = `url("${resource.path}")`;
    if (resource.wholeImage) {
      preview.style.backgroundSize = "contain";
      preview.style.backgroundPosition = "center";
    } else {
      preview.style.backgroundSize = `${sheet.width * previewScale}px ${sheet.height * previewScale}px`;
      preview.style.backgroundPosition = `-${frame.x * previewScale}px -${frame.y * previewScale}px`;
    }
    return preview;
  }

  const animate = isMovingMovement(movementType);
  if (animate) markMovingPreview(preview, movementType);
  const frameIndex = resource.frameIndex;
  const cellW = resource.asset.cellWidth ?? CELL_PX;
  const cellH = resource.asset.cellHeight ?? CELL_PY;
  const charsetScale = fitSpriteToCell && (cellW > CELL_PX || cellH > CELL_PY)
    ? scale * Math.min(CELL_PX / cellW, CELL_PY / cellH)
    : scale;
  applyCharsetPreviewStyle({
    target: preview,
    asset: resource.asset,
    selection: decodeCharsetFrameIndex(frameIndex),
    frameIndex,
    scale: charsetScale,
    animate,
  });
  return preview;
}

const TILE_PX = RESOURCE_SLICING.chipset.cellWidth;
const CELL_PX = RESOURCE_SLICING.charset.cellWidth;
const CELL_PY = RESOURCE_SLICING.charset.cellHeight;
/** 미리보기 한 변의 상한(CSS px). 3x3 배율 3 이 패널을 넘지 않게 잡은 값. */
const FOOTPRINT_PREVIEW_MAX_PX = 132;
/** 1x1 배율 1 이 기존 `PREVIEW_SCALE` 과 같은 크기로 보이게 하는 상한. */
const FOOTPRINT_PREVIEW_MAX_ZOOM = PREVIEW_SCALE;
const FOOTPRINT_PREVIEW_MIN_ZOOM = 0.5;

export type PreviewBox = {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
};

/**
 * 몸 사각과 스프라이트가 **게임 픽셀**로 어디에 놓이는지. 배치 계산을 DOM 에서 떼어
 * 순수 함수로 두는 이유: 테스트가 "3x3 몸에 배율 3 스프라이트가 몸 위로 얼마나 삐져나오는가"
 * 를 렌더링 없이 단정할 수 있다. `zoom` 만 CSS 로 곱하면 된다.
 *
 * 원점은 몸 사각과 스프라이트의 합집합 좌상단이다 — 스프라이트가 몸보다 넓으면(배율이
 * 큰 경우) `body.x > 0` 이 되고, 몸이 더 넓으면 `sprite.x > 0` 이 된다.
 */
export type FootprintPreviewLayout = {
  readonly zoom: number;
  readonly canvas: { readonly width: number; readonly height: number };
  readonly body: PreviewBox;
  readonly sprite: PreviewBox;
  /** 몸 사각 안에서 앵커가 있는 열 — 짝수 폭은 중앙 왼쪽이다(발밑 규약). */
  readonly anchorColumn: number;
};

export function footprintPreviewLayout(input: {
  readonly footprint: CharacterFootprint;
  readonly scale?: number;
  readonly clampScale?: boolean;
  readonly tileSize?: number;
  readonly spriteWidth?: number;
  readonly spriteHeight?: number;
  readonly centerOnFootprint?: boolean;
  readonly origin?: { readonly x: number; readonly y: number };
}): FootprintPreviewLayout {
  const scale = input.clampScale === false
    ? (typeof input.scale === "number" && Number.isFinite(input.scale) && input.scale > 0 ? input.scale : 1)
    : normalizeCharacterScale(input.scale);
  const tileSize = input.tileSize ?? TILE_PX;
  const { width, height } = input.footprint;
  const bodyW = width * tileSize;
  const bodyH = height * tileSize;
  const spriteW = (input.spriteWidth ?? CELL_PX) * scale;
  const spriteH = (input.spriteHeight ?? CELL_PY) * scale;
  // 발밑 규약: 앵커 칸은 몸 사각 하단 행이고, 짝수 폭에서는 중앙 왼쪽이다.
  const anchorColumn = Math.floor((width - 1) / 2);
  // 상호작용 프롭(centerOnFootprint)은 EditScene/PlayScene 의 footprintSpriteX 와 동일하게 몸 사각 전체 중앙 + prop.anchor 로 놓는다.
  const anchorCenterX = input.centerOnFootprint ? bodyW / 2 : anchorColumn * tileSize + tileSize / 2;
  const originX = input.origin?.x ?? 0.5;
  const originY = input.origin?.y ?? 1;
  const rawSpriteX = anchorCenterX - spriteW * originX;
  const rawSpriteY = bodyH - spriteH * originY;
  // 둘 중 더 왼쪽/위로 삐져나온 쪽이 0 이 되도록 각자를 밀어 넣는다. `Math.max` 를 거치므로
  // 값이 -0 으로 새지 않는다 — -0 은 `-0px` 문자열이 되어 CSS 와 테스트를 둘 다 지저분하게 한다.
  const bodyX = Math.max(0, -rawSpriteX);
  const bodyY = Math.max(0, -rawSpriteY);
  const spriteX = Math.max(0, rawSpriteX);
  const spriteY = Math.max(0, rawSpriteY);
  const canvasW = Math.max(bodyX + bodyW, spriteX + spriteW);
  const canvasH = Math.max(bodyY + bodyH, spriteY + spriteH);
  return {
    zoom: fitZoom(canvasW, canvasH),
    canvas: { width: canvasW, height: canvasH },
    body: { x: bodyX, y: bodyY, width: bodyW, height: bodyH },
    sprite: { x: spriteX, y: spriteY, width: spriteW, height: spriteH },
    anchorColumn,
  };
}

function fitZoom(width: number, height: number): number {
  const fit = Math.min(FOOTPRINT_PREVIEW_MAX_PX / width, FOOTPRINT_PREVIEW_MAX_PX / height);
  return Math.max(FOOTPRINT_PREVIEW_MIN_ZOOM, Math.min(FOOTPRINT_PREVIEW_MAX_ZOOM, fit));
}

/**
 * 몸 사각 격자 위에 실제 배율의 스프라이트를 겹쳐 그린다. 통행 차단 행은 다른 음영이라
 * "3칸 높이인데 발밑 한 줄만 막힘" 이 편집창에서 눈으로 보인다.
 *
 * `renderEventGraphicPreview`(모습 필드셋)와 따로 두는 이유: 그쪽은 배율 무관하게
 * 프레임 한 칸을 고정 크기로 보여 주는 것이 목적이고, 다른 호출부 6곳이 그 크기에 기대고 있다.
 */
export function renderFootprintPreview(input: {
  readonly graphic: EventPageGraphic;
  readonly footprint: CharacterFootprint;
  readonly passRows: number;
  readonly tileSize?: number;
}): HTMLElement {
  const tileSize = input.tileSize ?? TILE_PX;
  const resource = eventGraphicPreviewResource(store.getCurrent(), input.graphic);
  const baseScale = eventGraphicRenderScale(input.graphic, tileSize);
  const scale = resource?.kind === "sprite" && resource.propTileScale
    ? baseScale * (tileSize / (resource.tileUnitPx ?? TILE_PX))
    : resource?.kind === "tileKit"
      ? baseScale * (tileSize / resource.tileSize)
      : baseScale;
  const layout = footprintPreviewLayout({ footprint: input.footprint, scale, clampScale: false, tileSize: input.tileSize,
    ...(resource?.kind === "sprite"
      ? {
        spriteWidth: resource.frame.width,
        spriteHeight: resource.frame.height,
        ...(resource.propTileScale ? { centerOnFootprint: true, origin: resource.origin } : {}),
      }
      : resource?.kind === "tileKit"
        ? {
          spriteWidth: resource.width * resource.tileSize,
          spriteHeight: resource.height * resource.tileSize,
          centerOnFootprint: true,
          origin: resource.origin,
        }
        : resource?.kind === "charset" && (resource.asset.cellWidth || resource.asset.cellHeight)
          ? {
            spriteWidth: resource.asset.cellWidth ?? CELL_PX,
            spriteHeight: resource.asset.cellHeight ?? CELL_PY,
          }
          : {}),
  });
  const { zoom } = layout;
  const host = document.createElement("div");
  host.className = "event-footprint-preview";
  host.dataset.testid = "event-page-footprint-preview";
  host.style.width = `${round(layout.canvas.width * zoom)}px`;
  host.style.height = `${round(layout.canvas.height * zoom)}px`;

  const grid = document.createElement("div");
  grid.className = "event-footprint-preview-grid";
  grid.dataset.testid = "event-page-footprint-preview-grid";
  grid.style.left = `${round(layout.body.x * zoom)}px`;
  grid.style.top = `${round(layout.body.y * zoom)}px`;
  grid.style.width = `${round(layout.body.width * zoom)}px`;
  grid.style.height = `${round(layout.body.height * zoom)}px`;
  grid.style.gridTemplateColumns = `repeat(${input.footprint.width}, 1fr)`;
  grid.style.gridTemplateRows = `repeat(${input.footprint.height}, 1fr)`;

  const firstPassRow = input.footprint.height - clampRows(input.passRows, input.footprint.height);
  for (let row = 0; row < input.footprint.height; row += 1) {
    for (let col = 0; col < input.footprint.width; col += 1) {
      const cell = document.createElement("i");
      cell.className = "event-footprint-preview-cell";
      if (row >= firstPassRow) cell.dataset.pass = "true";
      if (row === input.footprint.height - 1 && col === layout.anchorColumn) cell.dataset.anchor = "true";
      grid.append(cell);
    }
  }

  const sprite = renderEventGraphicElement(
    input.graphic,
    "event-footprint-preview-sprite",
    zoom * scale,
    "fixed",
    "event-page-footprint-preview-sprite",
    false,
  );
  sprite.style.left = `${round(layout.sprite.x * zoom)}px`;
  sprite.style.top = `${round(layout.sprite.y * zoom)}px`;

  host.append(grid, sprite);
  return host;
}

export function eventGraphicRenderScale(graphic: EventPageGraphic, tileSize: number): number {
  const resolved = resolveEventAppearanceGraphic(store.getCurrent(), graphic);
  const resource = eventGraphicPreviewResource(store.getCurrent(), resolved);
  const scale = normalizeCharacterScale(resolved.scale);
  if (resource?.kind === "charset" && (isGiantBossCharsetTextureKey(resource.asset.textureKey) || isGiantAirshipCharsetTextureKey(resource.asset.textureKey))) {
    return scale * (tileSize / TILE_PX);
  }
  if (resource?.kind === "charset") return characterRenderScale(CELL_PX, tileSize, resolved, projectReferenceTileSize(store.getCurrent()));
  if (resource?.kind === "sprite" && resource.fitSize) return scale * resource.fitSize / Math.max(resource.frame.width, resource.frame.height);
  return scale;
}

/**
 * `pageFootprint` 배율 입력창에 표시할 편집 배율.
 * 16px 격자 기반 거대 보스·대형 비행선은 렌더 시 `tileSize / 16` 이 자동 곱해지므로,
 * 입력창에는 저작 배율(`scale`)을 그대로 보여 수동 배율 토글 시 `tileSize / 16` 이 중복 저장되지 않게 한다.
 */
export function eventGraphicEditableScale(graphic: EventPageGraphic, tileSize: number): number {
  const resolved = resolveEventAppearanceGraphic(store.getCurrent(), graphic);
  const resource = eventGraphicPreviewResource(store.getCurrent(), resolved);
  if (resource?.kind === "charset" && (isGiantBossCharsetTextureKey(resource.asset.textureKey) || isGiantAirshipCharsetTextureKey(resource.asset.textureKey))) {
    return normalizeCharacterScale(resolved.scale);
  }
  return eventGraphicRenderScale(graphic, tileSize);
}

function clampRows(rows: number, height: number): number {
  if (!Number.isFinite(rows) || rows < 1) return height;
  return Math.min(height, Math.floor(rows));
}

function round(value: number): number {
  return Math.round(value * 100) / 100;
}

type CharsetPreviewStyle = {
  readonly target: HTMLElement;
  readonly asset: CharsetPickerAsset;
  readonly selection: CharsetFrameSelection;
  readonly frameIndex: number;
  readonly scale: number;
  readonly animate: boolean;
};

function applyCharsetPreviewStyle(style: CharsetPreviewStyle): void {
  const { target, asset, selection, frameIndex, scale, animate } = style;
  const cellSize: CharsetCellDimensions | undefined =
    asset.cellWidth || asset.cellHeight || asset.sheetGrid
      ? {
          cellWidth: asset.cellWidth,
          cellHeight: asset.cellHeight,
          ...(asset.sheetGrid ? { sheetGrid: asset.sheetGrid } : {}),
        }
      : undefined;
  target.dataset.slot = String(selection.characterIndex);
  target.dataset.direction = selection.direction;
  target.dataset.pattern = String(frameIndex);
  target.dataset.walkPattern = String(selection.pattern);
  applyCharsetFrameCrop(target, asset.path, selection, scale, cellSize);
  if (animate) setWalkingFrameProperties(target, selection, scale, cellSize);
}

function setWalkingFrameProperties(
  target: HTMLElement,
  selection: CharsetFrameSelection,
  scale: number,
  cellSize?: CharsetCellDimensions,
): void {
  setStyleVar(target, "--event-graphic-frame-a", backgroundPositionForFrame({ ...selection, pattern: 0 }, scale, cellSize));
  setStyleVar(target, "--event-graphic-frame-b", backgroundPositionForFrame({ ...selection, pattern: 2 }, scale, cellSize));
}

function backgroundPositionForFrame(
  selection: CharsetFrameSelection,
  scale: number,
  cellSize?: CharsetCellDimensions,
): string {
  return charsetFrameCropPosition(selection, scale, cellSize);
}

function setStyleVar(target: HTMLElement, name: string, value: string): void {
  target.style.setProperty(name, value);
}

function isMovingMovement(movementType: AutonomousMovement): boolean {
  return movementType !== "fixed";
}

function markMovingPreview(preview: HTMLElement, movementType: AutonomousMovement): void {
  preview.classList.add("moving");
  preview.dataset.movementType = movementType;
  preview.title = movementTitle(movementType);
}

function movementTitle(movementType: AutonomousMovement): string {
  switch (movementType) {
    case "random":
      return "랜덤 이동 미리보기";
    case "approach":
      return "접근 이동 미리보기";
    case "chase":
      return "추격 이동 미리보기";
    case "custom":
      return "사용자 지정 이동 미리보기";
    case "living":
      return "생활 이동 미리보기";
    case "fly":
      return "비행 미리보기";
    case "fixed":
      return "";
  }
  return "";
}
