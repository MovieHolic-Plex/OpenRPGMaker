// start/firstRun/photoToHeroSprite.ts
// 사용자가 올린 실제 인물 사진의 머리·피부·상의 색상을 추출해,
// 시작 화면에서 즉시 주인공 도트 스프라이트 미리보기에 반영한다(에디터 진입 시 char-gen-v2 정식 12프레임으로 이어짐).

type Rgb = readonly [number, number, number];

function clampByte(n: number): number {
  return Math.max(0, Math.min(255, Math.round(n)));
}

function luma(r: number, g: number, b: number): number {
  return 0.299 * r + 0.587 * g + 0.114 * b;
}

function saturation(r: number, g: number, b: number): number {
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  return max === 0 ? 0 : (max - min) / max;
}

function loadImage(src: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.crossOrigin = "anonymous";
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error(`이미지를 읽지 못했습니다: ${src.slice(0, 64)}`));
    img.src = src;
  });
}

function sampleRegion(
  data: Uint8ClampedArray,
  w: number,
  h: number,
  x0: number,
  y0: number,
  x1: number,
  y1: number,
  preferVivid: boolean,
): Rgb {
  const rx0 = Math.max(0, Math.floor(x0 * w));
  const ry0 = Math.max(0, Math.floor(y0 * h));
  const rx1 = Math.min(w, Math.ceil(x1 * w));
  const ry1 = Math.min(h, Math.ceil(y1 * h));

  let sumR = 0;
  let sumG = 0;
  let sumB = 0;
  let sumW = 0;

  for (let y = ry0; y < ry1; y += 1) {
    for (let x = rx0; x < rx1; x += 1) {
      const i = (y * w + x) * 4;
      const a = data[i + 3] ?? 0;
      if (a < 180) continue;
      const r = data[i]!;
      const g = data[i + 1]!;
      const b = data[i + 2]!;
      const lum = luma(r, g, b);
      // 순백·순흑 배경 극단값 가중치 완화
      if (lum > 246 || lum < 10) continue;
      const sat = saturation(r, g, b);
      const weight = preferVivid ? 0.35 + sat * 2.8 : 1.0;
      sumR += r * weight;
      sumG += g * weight;
      sumB += b * weight;
      sumW += weight;
    }
  }
  if (sumW <= 0) return preferVivid ? [185, 68, 76] : [72, 54, 46];
  return [clampByte(sumR / sumW), clampByte(sumG / sumW), clampByte(sumB / sumW)];
}

function tintPixel(src: Rgb, target: Rgb, strength: number): Rgb {
  const srcLum = Math.max(24, luma(src[0], src[1], src[2]));
  const tgtLum = Math.max(36, luma(target[0], target[1], target[2]));
  // 원본 픽셀의 명암 계조를 유지하면서 목표 색조로 치환
  const ratio = Math.max(0.42, Math.min(1.55, srcLum / tgtLum));
  const nr = clampByte(target[0] * ratio);
  const ng = clampByte(target[1] * ratio);
  const nb = clampByte(target[2] * ratio);
  return [
    clampByte(src[0] * (1 - strength) + nr * strength),
    clampByte(src[1] * (1 - strength) + ng * strength),
    clampByte(src[2] * (1 - strength) + nb * strength),
  ];
}

function isSkinLike(r: number, g: number, b: number): boolean {
  return r > 150 && g > 105 && b > 75 && r > g && g >= b - 10 && (r - b) < 115;
}

export type ExtractedPhotoPalette = {
  readonly hair: Rgb;
  readonly skin: Rgb;
  readonly outfit: Rgb;
};

/**
 * 실제 인물 사진에서 머리·피부·의상 팔레트를 추출하고,
 * 현재 장르의 기본 도트 주인공 스프라이트에 즉시 리스킨한 PNG data URL을 반환한다.
 * 브라우저 캔버스를 쓸 수 없는 환경(테스트)에서는 null을 반환한다.
 */
export async function synthesizeHeroPreviewSprite(
  photoDataUrl: string,
  baseSpriteUrl: string,
): Promise<string | null> {
  if (typeof document === "undefined") return null;
  try {
    const [photoImg, spriteImg] = await Promise.all([loadImage(photoDataUrl), loadImage(baseSpriteUrl)]);

    // 1. 사진에서 머리(상단 중앙) · 피부(중앙) · 의상(하단) 대표색 추출
    const pCanvas = document.createElement("canvas");
    pCanvas.width = 48;
    pCanvas.height = 48;
    const pCtx = pCanvas.getContext("2d");
    if (!pCtx) return null;
    pCtx.drawImage(photoImg, 0, 0, 48, 48);
    const pData = pCtx.getImageData(0, 0, 48, 48).data;

    const hair = sampleRegion(pData, 48, 48, 0.36, 0.14, 0.64, 0.28, false);
    const skin = sampleRegion(pData, 48, 48, 0.38, 0.32, 0.62, 0.52, false);
    const outfit = sampleRegion(pData, 48, 48, 0.32, 0.64, 0.68, 0.94, true);

    // 2. 도트 주인공 스프라이트에 윤곽선·명암을 보존하며 부위별 팔레트 이식
    const w = spriteImg.naturalWidth || spriteImg.width;
    const h = spriteImg.naturalHeight || spriteImg.height;
    if (w <= 0 || h <= 0) return null;
    const sCanvas = document.createElement("canvas");
    sCanvas.width = w;
    sCanvas.height = h;
    const sCtx = sCanvas.getContext("2d");
    if (!sCtx) return null;
    sCtx.imageSmoothingEnabled = false;
    sCtx.drawImage(spriteImg, 0, 0, w, h);
    const imgData = sCtx.getImageData(0, 0, w, h);
    const d = imgData.data;

    // 스프라이트 내 불투명 픽셀의 실제 상하 경계 계산 (24x32, 48x48, 64x64 모두 대응)
    let minY = h;
    let maxY = 0;
    for (let y = 0; y < h; y += 1) {
      for (let x = 0; x < w; x += 1) {
        if ((d[(y * w + x) * 4 + 3] ?? 0) > 120) {
          if (y < minY) minY = y;
          if (y > maxY) maxY = y;
        }
      }
    }
    const spanY = Math.max(1, maxY - minY);

    for (let y = minY; y <= maxY; y += 1) {
      const ny = (y - minY) / spanY;
      for (let x = 0; x < w; x += 1) {
        const i = (y * w + x) * 4;
        if ((d[i + 3] ?? 0) < 120) continue;
        const r = d[i]!;
        const g = d[i + 1]!;
        const b = d[i + 2]!;
        const lum = luma(r, g, b);
        // 진한 도트 윤곽선·눈동자는 그대로 유지
        if (lum < 42) continue;

        const src: Rgb = [r, g, b];
        let out: Rgb = src;
        if (ny < 0.34) {
          // 머리·모자 영역
          if (isSkinLike(r, g, b) && ny > 0.22) {
            out = tintPixel(src, skin, 0.35);
          } else {
            out = tintPixel(src, hair, 0.82);
          }
        } else if (ny < 0.50) {
          // 얼굴·목 영역
          if (isSkinLike(r, g, b)) {
            out = tintPixel(src, skin, 0.40);
          } else {
            out = tintPixel(src, hair, 0.72);
          }
        } else if (ny < 0.82) {
          // 상의·망토·재킷 영역 (피부 손 픽셀 제외)
          if (!isSkinLike(r, g, b)) {
            out = tintPixel(src, outfit, 0.86);
          }
        }
        d[i] = out[0];
        d[i + 1] = out[1];
        d[i + 2] = out[2];
      }
    }

    sCtx.putImageData(imgData, 0, 0);
    return sCanvas.toDataURL("image/png");
  } catch {
    return null;
  }
}

/**
 * 실제 인물 사진의 머리·피부·상의 팔레트를 RM2000 4방향 12프레임(72×128) 캐릭터 블록에 통째로 이식한다.
 * 시작 화면의 실시간 플레이 캔버스에서 내 사진과 닮은 주인공이 4방향으로 걷고 액션할 수 있다.
 */
export async function synthesizeWalkSheet(
  photoDataUrl: string,
  charsetUrl: string,
  charIndex: number,
): Promise<HTMLCanvasElement | null> {
  if (typeof document === "undefined") return null;
  try {
    const [photoImg, sheetImg] = await Promise.all([loadImage(photoDataUrl), loadImage(charsetUrl)]);

    const pCanvas = document.createElement("canvas");
    pCanvas.width = 48;
    pCanvas.height = 48;
    const pCtx = pCanvas.getContext("2d");
    if (!pCtx) return null;
    pCtx.drawImage(photoImg, 0, 0, 48, 48);
    const pData = pCtx.getImageData(0, 0, 48, 48).data;

    const hair = sampleRegion(pData, 48, 48, 0.36, 0.14, 0.64, 0.28, false);
    const skin = sampleRegion(pData, 48, 48, 0.38, 0.32, 0.62, 0.52, false);
    const outfit = sampleRegion(pData, 48, 48, 0.32, 0.64, 0.68, 0.94, true);

    const blockW = 72;
    const blockH = 128;
    const sx = (charIndex % 4) * blockW;
    const sy = Math.floor(charIndex / 4) * blockH;

    const outCanvas = document.createElement("canvas");
    outCanvas.width = blockW;
    outCanvas.height = blockH;
    const outCtx = outCanvas.getContext("2d");
    if (!outCtx) return null;
    outCtx.imageSmoothingEnabled = false;
    outCtx.drawImage(sheetImg, sx, sy, blockW, blockH, 0, 0, blockW, blockH);

    const imgData = outCtx.getImageData(0, 0, blockW, blockH);
    const d = imgData.data;

    // 3열 × 4행(각 24×32 프레임)마다 머리·얼굴·상의 영역을 부위별로 리스킨
    for (let row = 0; row < 4; row += 1) {
      for (let col = 0; col < 3; col += 1) {
        const fx = col * 24;
        const fy = row * 32;
        for (let ly = 0; ly < 32; ly += 1) {
          const ny = ly / 31;
          for (let lx = 0; lx < 24; lx += 1) {
            const i = ((fy + ly) * blockW + (fx + lx)) * 4;
            if ((d[i + 3] ?? 0) < 120) continue;
            const r = d[i]!;
            const g = d[i + 1]!;
            const b = d[i + 2]!;
            const lum = luma(r, g, b);
            if (lum < 42) continue;

            const src: Rgb = [r, g, b];
            let out: Rgb = src;
            if (ny < 0.36) {
              out = isSkinLike(r, g, b) && ny > 0.24 ? tintPixel(src, skin, 0.36) : tintPixel(src, hair, 0.84);
            } else if (ny < 0.52) {
              out = isSkinLike(r, g, b) ? tintPixel(src, skin, 0.42) : tintPixel(src, hair, 0.72);
            } else if (ny < 0.84) {
              if (!isSkinLike(r, g, b)) out = tintPixel(src, outfit, 0.86);
            }
            d[i] = out[0];
            d[i + 1] = out[1];
            d[i + 2] = out[2];
          }
        }
      }
    }

    outCtx.putImageData(imgData, 0, 0);
    return outCanvas;
  } catch {
    return null;
  }
}
