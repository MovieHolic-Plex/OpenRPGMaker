import { ImageGenerationError } from "@/ai/imageGenerationClient";
import { parseImageReferences, type ImageReference } from "@/ai/imageReferences";
import { loadKeyedCharsetImage } from "@/ai/toolImageCanvas";
import { charsetFrameSource, type CharsetFrameSource } from "@/assets/easyrpgRtp";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { collectAppearanceStyleExemplarIds } from "@/editor/appearanceArtStyle";
import type { CharacterAppearanceRecord, Project } from "@/project/types";

export type AppearanceReferenceReader = (
  url: string,
  crop: CharsetFrameSource | undefined,
  signal: AbortSignal,
) => Promise<string>;

/** Reads into a fresh canvas; the authored source image and charset slot are never changed. */
export const readAppearanceReference: AppearanceReferenceReader = async (url, crop, signal) => {
  const bounded = AbortSignal.any([signal, AbortSignal.timeout(15_000)]);
  bounded.throwIfAborted();
  let image: HTMLImageElement;
  if (crop) {
    // RTP 걷기 칩은 왼쪽 위 픽셀(청록 등)이 투명 키다 — 키아웃하지 않으면 청록 배경 상자가 참조 그림으로 들어간다.
    try {
      image = await awaitWithSignal(loadKeyedCharsetImage(url), bounded);
    } catch {
      bounded.throwIfAborted();
      image = await loadRawImage(url, bounded);
    }
  } else {
    image = await loadRawImage(url, bounded);
  }
  bounded.throwIfAborted();
  const source = crop && crop.x + crop.width <= image.naturalWidth && crop.y + crop.height <= image.naturalHeight
    ? crop
    : { x: 0, y: 0, width: image.naturalWidth, height: image.naturalHeight };
  // 24×32 걷기 칩은 그대로 보내면 너무 작아 세부가 뭉개진다 — 정수배(최소 96px 이상)로 최근접 확대한다.
  const scale = crop && Math.max(source.width, source.height) < 128
    ? Math.max(1, Math.min(8, Math.ceil(128 / Math.max(source.width, source.height))))
    : Math.min(1, 1024 / Math.max(source.width, source.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.max(1, Math.round(source.width * scale));
  canvas.height = Math.max(1, Math.round(source.height * scale));
  const context = canvas.getContext("2d");
  if (!context) throw new ImageGenerationError("참조 그림 캔버스를 만들지 못했습니다.");
  context.imageSmoothingEnabled = !crop;
  context.drawImage(image, source.x, source.y, source.width, source.height, 0, 0, canvas.width, canvas.height);
  return canvas.toDataURL("image/png");
};

function awaitWithSignal<T>(promise: Promise<T>, signal: AbortSignal): Promise<T> {
  if (signal.aborted) return Promise.reject(signal.reason);
  return new Promise<T>((resolve, reject) => {
    const onAbort = () => reject(signal.reason);
    signal.addEventListener("abort", onAbort, { once: true });
    promise.then(
      (value) => { signal.removeEventListener("abort", onAbort); resolve(value); },
      (error) => { signal.removeEventListener("abort", onAbort); reject(error); },
    );
  });
}

function loadRawImage(url: string, bounded: AbortSignal): Promise<HTMLImageElement> {
  if (bounded.aborted) return Promise.reject(bounded.reason);
  const image = new Image();
  image.crossOrigin = "anonymous";
  return new Promise<HTMLImageElement>((resolve, reject) => {
    const cleanup = () => {
      image.removeEventListener("load", loaded);
      image.removeEventListener("error", failed);
      bounded.removeEventListener("abort", aborted);
    };
    const loaded = () => { cleanup(); resolve(image); };
    const failed = () => { cleanup(); reject(new ImageGenerationError("참조 그림을 읽지 못했습니다.")); };
    const aborted = () => { cleanup(); reject(bounded.reason); };
    image.addEventListener("load", loaded, { once: true });
    image.addEventListener("error", failed, { once: true });
    bounded.addEventListener("abort", aborted, { once: true });
    image.src = url;
  });
}

export interface AppearanceReferenceSet {
  readonly images: readonly ImageReference[];
  readonly identityCount: number;
  readonly styleCount: number;
}

export interface CollectAppearanceReferencesOptions {
  readonly slot?: "face" | "bust";
  readonly includeStyleExemplars?: boolean;
}

async function readReferencePart(
  url: string,
  crop: CharsetFrameSource | undefined,
  signal: AbortSignal,
  readImage: AppearanceReferenceReader,
): Promise<{ mimeType: string; data: string } | undefined> {
  try {
    const dataUrl = await readImage(url, crop, signal);
    const match = /^data:(image\/(?:png|jpeg|webp));base64,(.+)$/.exec(dataUrl);
    if (!match) return undefined;
    return { mimeType: match[1], data: match[2] };
  } catch {
    if (signal.aborted) throw signal.reason instanceof Error ? signal.reason : new Error("aborted");
    return undefined;
  }
}

export async function collectAppearanceReferences(
  project: Project,
  record: CharacterAppearanceRecord,
  signal: AbortSignal,
  readImage: AppearanceReferenceReader = readAppearanceReference,
  options: CollectAppearanceReferencesOptions = {},
): Promise<AppearanceReferenceSet> {
  const identity: { url: string; crop?: CharsetFrameSource }[] = [];
  if (record.charset) {
    const url = resolveAssetResourceUrl(record.charset.resourceId, { project });
    if (url) identity.push({
      url,
      crop: charsetFrameSource({ characterIndex: record.charset.characterIndex, direction: "down", pattern: 1 }),
    });
  }
  if (record.face) {
    const url = resolveAssetResourceUrl(record.face.resourceId, { project });
    if (url) identity.push({ url });
  }
  if (record.bust && options.slot === "bust") {
    const url = resolveAssetResourceUrl(record.bust.resourceId, { project });
    if (url) identity.push({ url });
  }
  const style: { url: string; crop?: CharsetFrameSource }[] = [];
  if (options.includeStyleExemplars) {
    for (const id of collectAppearanceStyleExemplarIds(project, record, options.slot ?? "face")) {
      const url = resolveAssetResourceUrl(id, { project });
      if (url) style.push({ url });
    }
  }
  const identityParts = (await Promise.all(identity.map(({ url, crop }) => readReferencePart(url, crop, signal, readImage)))).filter((part): part is { mimeType: string; data: string } => part !== undefined);
  const styleParts = (await Promise.all(style.map(({ url, crop }) => readReferencePart(url, crop, signal, readImage)))).filter((part): part is { mimeType: string; data: string } => part !== undefined);
  return {
    images: parseImageReferences([...identityParts, ...styleParts]),
    identityCount: identityParts.length,
    styleCount: styleParts.length,
  };
}
