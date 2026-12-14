import type Phaser from "phaser";
import {
  CHARSET_DIRECTIONS,
  CHARSET_FRAME_HEIGHT,
  CHARSET_FRAME_WIDTH,
  charsetFrameIndex,
  decodeCharsetFrameIndex,
  type CharsetDirection,
} from "@/assets/easyrpgRtp";

export const DERIVED_RUN_SHEET_PREFIX = "__oprn_run_sheet:";
export const RUN_CYCLE_STEPS = 4;

const failedRunSheets = new Set<string>();

export function isDerivedRunSheetTextureKey(key: string | undefined): boolean {
  return typeof key === "string" && key.startsWith(DERIVED_RUN_SHEET_PREFIX);
}

export function derivedRunSheetTextureKey(sourceKey: string, characterIndex: number): string {
  return `${DERIVED_RUN_SHEET_PREFIX}${sourceKey}#${characterIndex}`;
}

/** 4방향(up=0, right=1, down=2, left=3) × 4보폭(0..3) 프레임 번호. */
export function runSheetFrameIndex(direction: CharsetDirection, runStep: number): number {
  const row = CHARSET_DIRECTIONS.indexOf(direction);
  const safeRow = row >= 0 ? row : 2;
  const safeCol = ((Math.trunc(runStep) % RUN_CYCLE_STEPS) + RUN_CYCLE_STEPS) % RUN_CYCLE_STEPS;
  return safeRow * RUN_CYCLE_STEPS + safeCol;
}

/** 해당 보폭 프레임(0..3)의 정수 체공 높이(px): 0·2는 착지(0px), 1·3은 체공(-1px). */
export function runStepBodyDy(runStep: number): number {
  const step = ((Math.trunc(runStep) % RUN_CYCLE_STEPS) + RUN_CYCLE_STEPS) % RUN_CYCLE_STEPS;
  return step === 1 || step === 3 ? -1 : 0;
}

function readPatternCellPixels(
  texture: Phaser.Textures.Texture,
  source: CanvasImageSource,
  characterIndex: number,
  direction: CharsetDirection,
  pattern: number,
): ImageData | null {
  const frameIdx = charsetFrameIndex({ characterIndex, direction, pattern });
  const frame = texture.get(frameIdx) ?? texture.get(String(frameIdx));
  if (!frame) return null;
  const cutX = typeof frame.cutX === "number" ? frame.cutX : 0;
  const cutY = typeof frame.cutY === "number" ? frame.cutY : 0;
  const cutW = typeof frame.cutWidth === "number" && frame.cutWidth > 0 ? frame.cutWidth : CHARSET_FRAME_WIDTH;
  const cutH = typeof frame.cutHeight === "number" && frame.cutHeight > 0 ? frame.cutHeight : CHARSET_FRAME_HEIGHT;

  const canvas = document.createElement("canvas");
  canvas.width = CHARSET_FRAME_WIDTH;
  canvas.height = CHARSET_FRAME_HEIGHT;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  if (!ctx) return null;
  ctx.imageSmoothingEnabled = false;
  ctx.clearRect(0, 0, CHARSET_FRAME_WIDTH, CHARSET_FRAME_HEIGHT);
  ctx.drawImage(source, cutX, cutY, cutW, cutH, 0, 0, CHARSET_FRAME_WIDTH, CHARSET_FRAME_HEIGHT);
  return ctx.getImageData(0, 0, CHARSET_FRAME_WIDTH, CHARSET_FRAME_HEIGHT);
}

function measureOpaqueBounds(img: ImageData): { topY: number; botY: number; leftX: number; rightX: number } {
  const { width, height, data } = img;
  let topY = height;
  let botY = -1;
  let leftX = width;
  let rightX = -1;
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      if ((data[(y * width + x) * 4 + 3] ?? 0) > 16) {
        if (y < topY) topY = y;
        if (y > botY) botY = y;
        if (x < leftX) leftX = x;
        if (x > rightX) rightX = x;
      }
    }
  }
  if (botY < topY) {
    return { topY: 4, botY: height - 1, leftX: 4, rightX: width - 5 };
  }
  return { topY, botY, leftX, rightX };
}

function synthesizeDirectionRunFrames(
  cells: readonly [ImageData, ImageData, ImageData],
  direction: CharsetDirection,
): readonly [ImageData, ImageData, ImageData, ImageData] {
  const bounds = measureOpaqueBounds(cells[1]);
  const h = Math.max(8, bounds.botY - bounds.topY + 1);
  // 허리띠 상단(66%)은 상체 전경사(+1px)·착지 쿠션(+1px) 경계, 종아리(78%)는 체공 시 뒷발 차올림(-1px) 경계.
  const beltY = bounds.topY + Math.floor(h * 0.66);
  const calfY = bounds.topY + Math.floor(h * 0.78);
  const midX = Math.floor((bounds.leftX + bounds.rightX + 1) / 2);
  const leanDx = direction === "right" ? 1 : direction === "left" ? -1 : 0;

  // 4박자 순수 정수 도트 질주 루프 (차렷 p1 완전 배제, Mixel·회전 0):
  // 0: 왼발 접지 & 상체 1px 눌림(Contact A)
  // 1: 체공 도약(-1px) & 뒷발 차올림(Flight A)
  // 2: 오른발 접지 & 상체 1px 눌림(Contact B)
  // 3: 체공 도약(-1px) & 반대 뒷발 차올림(Flight B)
  const specs: readonly { readonly pat: 0 | 2; readonly bodyDy: number; readonly crouchDy: number; readonly heelKick: boolean }[] = [
    { pat: 0, bodyDy: 0, crouchDy: 1, heelKick: false },
    { pat: 0, bodyDy: -1, crouchDy: 0, heelKick: true },
    { pat: 2, bodyDy: 0, crouchDy: 1, heelKick: false },
    { pat: 2, bodyDy: -1, crouchDy: 0, heelKick: true },
  ];

  const out: ImageData[] = [];
  for (const spec of specs) {
    const src = cells[spec.pat].data;
    const dstImg = new ImageData(CHARSET_FRAME_WIDTH, CHARSET_FRAME_HEIGHT);
    const dst = dstImg.data;

    // 1) 하체 먼저 기록 (상체 crouchDy=+1 이 허리선에서 1px 자연스럽게 덮어 빈틈이 절대 생기지 않는다)
    for (let y = beltY; y < CHARSET_FRAME_HEIGHT; y += 1) {
      for (let x = 0; x < CHARSET_FRAME_WIDTH; x += 1) {
        const si = (y * CHARSET_FRAME_WIDTH + x) * 4;
        const a = src[si + 3] ?? 0;
        if (a === 0) continue;
        let extraUp = 0;
        if (spec.heelKick && y >= calfY) {
          if (direction === "right" && x < midX) extraUp = -1;
          else if (direction === "left" && x >= midX) extraUp = -1;
          else if (direction === "down" || direction === "up") {
            if ((spec.pat === 0 && x >= midX) || (spec.pat === 2 && x < midX)) extraUp = -1;
          }
        }
        const ny = y + spec.bodyDy + extraUp;
        if (ny < 0 || ny >= CHARSET_FRAME_HEIGHT) continue;
        const di = (ny * CHARSET_FRAME_WIDTH + x) * 4;
        dst[di] = src[si]!;
        dst[di + 1] = src[si + 1]!;
        dst[di + 2] = src[si + 2]!;
        dst[di + 3] = a;
      }
    }

    // 2) 상체 기록 (정수 1px 전방 리드 + 접지 프레임 1px 쿠션)
    for (let y = 0; y < beltY; y += 1) {
      for (let x = 0; x < CHARSET_FRAME_WIDTH; x += 1) {
        const si = (y * CHARSET_FRAME_WIDTH + x) * 4;
        const a = src[si + 3] ?? 0;
        if (a === 0) continue;
        const nx = x + leanDx;
        const ny = y + spec.bodyDy + spec.crouchDy;
        if (nx < 0 || nx >= CHARSET_FRAME_WIDTH || ny < 0 || ny >= CHARSET_FRAME_HEIGHT) continue;
        const di = (ny * CHARSET_FRAME_WIDTH + nx) * 4;
        dst[di] = src[si]!;
        dst[di + 1] = src[si + 1]!;
        dst[di + 2] = src[si + 2]!;
        dst[di + 3] = a;
      }
    }

    out.push(dstImg);
  }

  return out as unknown as readonly [ImageData, ImageData, ImageData, ImageData];
}

/**
 * 임의의 24×32 3열 보행 캐릭터 칩(Actor1 · FantasyPeople 200+ · Scarloxy · 업로드 칩)에서
 * 회전·Mixel 없이 1:1 정수 격자를 지키는 4방향 × 4보폭 전용 질주 텍스처를 1회 합성해 캐시한다.
 */
export function ensureCharacterRunSheet(
  scene: { readonly textures?: unknown },
  sourceTextureKey: string,
  characterIndexOrBaseFrame: number,
  isBaseFrame = false,
): string | undefined {
  if (!sourceTextureKey || isDerivedRunSheetTextureKey(sourceTextureKey)) return undefined;
  const textures = scene.textures as Partial<Phaser.Textures.TextureManager> | undefined;
  if (!textures?.exists || !textures.get || !textures.addCanvas || typeof document === "undefined") {
    return undefined;
  }
  const characterIndex = isBaseFrame
    ? decodeCharsetFrameIndex(characterIndexOrBaseFrame).characterIndex
    : Math.max(0, Math.trunc(characterIndexOrBaseFrame));
  const cacheKey = derivedRunSheetTextureKey(sourceTextureKey, characterIndex);
  if (failedRunSheets.has(cacheKey)) return undefined;
  if (textures.exists(cacheKey)) return cacheKey;
  if (!textures.exists(sourceTextureKey)) return undefined;

  try {
    const srcTex = textures.get(sourceTextureKey);
    const sourceImage = srcTex?.getSourceImage?.() as (CanvasImageSource & { width?: number; height?: number }) | undefined;
    if (!sourceImage || typeof sourceImage.width !== "number" || sourceImage.width < CHARSET_FRAME_WIDTH) {
      return undefined;
    }

    const sheetW = CHARSET_FRAME_WIDTH * RUN_CYCLE_STEPS;
    const sheetH = CHARSET_FRAME_HEIGHT * CHARSET_DIRECTIONS.length;
    const canvas = document.createElement("canvas");
    canvas.width = sheetW;
    canvas.height = sheetH;
    const ctx = canvas.getContext("2d");
    if (!ctx) return undefined;
    ctx.imageSmoothingEnabled = false;

    for (let row = 0; row < CHARSET_DIRECTIONS.length; row += 1) {
      const dir = CHARSET_DIRECTIONS[row]!;
      const c0 = readPatternCellPixels(srcTex, sourceImage, characterIndex, dir, 0);
      const c1 = readPatternCellPixels(srcTex, sourceImage, characterIndex, dir, 1);
      const c2 = readPatternCellPixels(srcTex, sourceImage, characterIndex, dir, 2);
      if (!c0 || !c1 || !c2) {
        failedRunSheets.add(cacheKey);
        return undefined;
      }
      const runFrames = synthesizeDirectionRunFrames([c0, c1, c2], dir);
      for (let col = 0; col < RUN_CYCLE_STEPS; col += 1) {
        ctx.putImageData(runFrames[col]!, col * CHARSET_FRAME_WIDTH, row * CHARSET_FRAME_HEIGHT);
      }
    }

    const created = textures.addCanvas(cacheKey, canvas);
    if (!created) {
      failedRunSheets.add(cacheKey);
      return undefined;
    }
    created.setFilter(1 as Phaser.Textures.FilterMode); // NEAREST
    for (let row = 0; row < CHARSET_DIRECTIONS.length; row += 1) {
      const dir = CHARSET_DIRECTIONS[row]!;
      for (let col = 0; col < RUN_CYCLE_STEPS; col += 1) {
        created.add(
          runSheetFrameIndex(dir, col),
          0,
          col * CHARSET_FRAME_WIDTH,
          row * CHARSET_FRAME_HEIGHT,
          CHARSET_FRAME_WIDTH,
          CHARSET_FRAME_HEIGHT,
        );
      }
    }
    return cacheKey;
  } catch {
    failedRunSheets.add(cacheKey);
    return undefined;
  }
}
