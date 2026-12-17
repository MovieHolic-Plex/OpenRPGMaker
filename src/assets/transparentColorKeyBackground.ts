import { applyTransparentColorKey } from "@/assets/transparentColorKey";
import { canvasPngDataUrl } from "@/util/canvasPngDataUrl";

const transparentImageCache = new Map<string, Promise<string>>();
const resolvedTransparentImageCache = new Map<string, string>();

class TransparentColorKeyBackgroundError extends Error {
  constructor(readonly imagePath: string, message: string) {
    super(`${message}: ${imagePath}`);
    this.name = "TransparentColorKeyBackgroundError";
  }
}

/** 생성된 OPRN 캐릭터 시트(assets/generated/charsets/*.png)는 100% 네이티브 RGBA 투명 PNG 이므로 비동기 캔버스 키아웃 대기를 건너뛰어 첫 프레임 공백/지연 팝인을 없앤다(JRPG R6 02·04·05). */
function hasNativeCharsetAlpha(imagePath: string): boolean {
  return /(?:^|\/)assets\/generated\/charsets\/[^/?#]+\.png(?:[?#]|$)/iu.test(imagePath);
}

/**
 * 필드 진입 시 파티 걷기 칩을 미리 키아웃해 동기 캐시에 올려 둔다.
 * ESC 메뉴·상점을 처음 열 때도 첫 프레임 공백/1초 지연 팝인이 발생하지 않는다.
 */
export function warmTransparentColorKeyBackground(imagePath: string): void {
  if (!imagePath || hasNativeCharsetAlpha(imagePath) || resolvedTransparentImageCache.has(imagePath)) return;
  void transparentColorKeyDataUrl(imagePath).catch(() => undefined);
}

export function applyTransparentColorKeyBackground(target: HTMLElement, imagePath: string): void {
  target.dataset.transparentColorKeyPath = imagePath;
  if (hasNativeCharsetAlpha(imagePath)) {
    target.style.backgroundImage = `url("${imagePath}")`;
    target.dataset.transparentColorKey = "applied";
    return;
  }
  const syncHit = resolvedTransparentImageCache.get(imagePath);
  if (syncHit) {
    target.style.backgroundImage = `url("${syncHit}")`;
    target.dataset.transparentColorKey = "applied";
    return;
  }
  target.dataset.transparentColorKey = "pending";
  target.style.backgroundImage = "none";
  void transparentColorKeyDataUrl(imagePath)
    .then((dataUrl) => {
      if (target.dataset.transparentColorKeyPath !== imagePath) return;
      target.style.backgroundImage = `url("${dataUrl}")`;
      target.dataset.transparentColorKey = "applied";
    })
    .catch(() => {
      if (target.dataset.transparentColorKeyPath !== imagePath) return;
      target.style.backgroundImage = `url("${imagePath}")`;
      target.dataset.transparentColorKey = "fallback";
    });
}

export function transparentColorKeyDataUrl(imagePath: string): Promise<string> {
  const cached = transparentImageCache.get(imagePath);
  if (cached) return cached;
  const next = createTransparentColorKeyDataUrl(imagePath).then((dataUrl) => {
    resolvedTransparentImageCache.set(imagePath, dataUrl);
    return dataUrl;
  });
  transparentImageCache.set(imagePath, next);
  return next;
}

function createTransparentColorKeyDataUrl(imagePath: string): Promise<string> {
  return loadImage(imagePath).then((image) => {
    const canvas = document.createElement("canvas");
    canvas.width = image.naturalWidth || image.width;
    canvas.height = image.naturalHeight || image.height;
    const context = canvas.getContext("2d", { willReadFrequently: true });
    if (!context || canvas.width <= 0 || canvas.height <= 0) {
      throw new TransparentColorKeyBackgroundError(imagePath, "투명색 처리용 캔버스를 만들 수 없습니다");
    }
    context.drawImage(image, 0, 0);
    const imageData = context.getImageData(0, 0, canvas.width, canvas.height);
    applyTransparentColorKey(imageData.data);
    context.putImageData(imageData, 0, 0);
    return canvasPngDataUrl(canvas);
  });
}

function loadImage(imagePath: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.decoding = "async";
    image.onload = () => resolve(image);
    image.onerror = () => reject(new TransparentColorKeyBackgroundError(imagePath, "이미지를 로드할 수 없습니다"));
    image.src = imagePath;
  });
}
