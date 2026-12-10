import { resolveAssetResourceUrl } from '@/assets/generatedAssetResourceResolver';
import { parseCssColor, resolveAnimaticCameraAxis, sampleAnimaticTrack, animaticCueVolume, animaticPulseValue, shouldUseVerticalWriting, type OpeningAnimatic, type AnimaticLayer, type AnimaticRegionLoop, type AnimaticClip, type AnimaticGround, type AnimaticPaper, type AnimaticScanlines, type AnimaticFontPreset, type AnimaticTextBackdrop } from '@/project/openingAnimatic';
import type { Project } from '@/project/types';
import { openingMapViewMapId } from '@/project/openingMapView';
import { animaticCameraMoves } from '@/project/openingQuality';
import { renderMapViewCanvas } from '@/player/mapBackgroundMapView';

export type AnimaticImages = Map<string, HTMLImageElement>;

/**
 * 캐릭터 칩 시트의 «맵 배경색»(좌상단 화소)을 투명하게 만든 사본.
 * 런타임 맵은 이 색을 키로 지우는데 오프닝 렌더러는 원본을 그대로 그려, 번들 24×32 배우마다 청록 상자가 붙었다
 * (2026-10-16 run-3 실측: 마을 주민 6명·기사 6명이 모두 색 상자를 쓰고 섰다). 시트에 알파가 이미 있으면 그대로 쓴다.
 */
export function keyedCharset(image: HTMLImageElement): HTMLImageElement | HTMLCanvasElement {
  const width = image.naturalWidth, height = image.naturalHeight;
  if (!width || !height) return image;
  // RM2000 캐릭터칩 시트 규격(288×256)에만 적용한다 — 아무 스트립이나 색을 지우면 그림이 뽑힌다.
  if (width !== 288 || height !== 256) return image;
  const canvas = document.createElement('canvas');
  canvas.width = width; canvas.height = height;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  if (!ctx) return image;
  ctx.drawImage(image, 0, 0);
  let pixels: ImageData;
  try { pixels = ctx.getImageData(0, 0, width, height); } catch { return image; }
  const data = pixels.data, key = [data[0]!, data[1]!, data[2]!];
  let hasAlpha = false;
  for (let i = 3; i < data.length; i += 4) if (data[i]! < 255) { hasAlpha = true; break; }
  if (hasAlpha) return image;
  for (let i = 0; i < data.length; i += 4) {
    if (data[i] === key[0] && data[i + 1] === key[1] && data[i + 2] === key[2]) data[i + 3] = 0;
  }
  ctx.putImageData(pixels, 0, 0);
  return canvas;
}

/** 시트(charset) 의존은 로딩 뒤에 알 수 있다 — 시트 레이어가 있는 리소스만 키 사본으로 바꿔 둔다. */
const keyedCache = new Map<string, HTMLImageElement | HTMLCanvasElement>();
function charsetSource(id: string, image: HTMLImageElement): HTMLImageElement | HTMLCanvasElement {
  const cached = keyedCache.get(id);
  if (cached) return cached;
  const source = keyedCharset(image);
  if (keyedCache.size > 64) keyedCache.clear();
  keyedCache.set(id, source);
  return source;
}

/**
 * 2MB+ 고해상도 생성 CG(1536×1024 등)를 매 프레임 60fps 로 CPU 다운샘플링하면 오프닝에서 렉이 생긴다.
 * 표시 크기(Ken Burns 줌 여유 1.25배 포함)보다 크게 큰 정지 배경은 처음 1회만 고품질 오프스크린 축소해 재사용한다.
 */
const prescaledCache = new WeakMap<HTMLImageElement, Map<string, HTMLCanvasElement>>();
function prescaledBackdrop(image: HTMLImageElement, targetW: number, targetH: number): HTMLImageElement | HTMLCanvasElement {
  const nw = image.naturalWidth, nh = image.naturalHeight;
  const w = Math.max(1, Math.min(1920, Math.round(targetW)));
  const h = Math.max(1, Math.min(1080, Math.round(targetH)));
  if (!nw || !nh || (nw <= w * 1.35 && nh <= h * 1.35)) return image;
  const key = `${w}x${h}`;
  let bySize = prescaledCache.get(image);
  const hit = bySize?.get(key);
  if (hit) return hit;
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const pctx = canvas.getContext('2d');
  if (!pctx) return image;
  pctx.imageSmoothingEnabled = true;
  pctx.imageSmoothingQuality = 'high';
  pctx.drawImage(image, 0, 0, nw, nh, 0, 0, w, h);
  if (!bySize) { bySize = new Map(); prescaledCache.set(image, bySize); }
  if (bySize.size >= 4) bySize.clear();
  bySize.set(key, canvas);
  return canvas;
}
/**
 * 디코드가 끝난 오프닝 그림 캐시. 컷이 바뀔 때 새 캔버스는 그림이 다 읽힐 때까지 검게 비어 있어
 * 큰 배경이 늦게 읽히면 「미디어 불러오는 중」 글자만 뜬 빈 화면이 컷 사이에 끼었다(r12 「첫 20초」).
 * 다음 컷의 그림을 미리 디코드해 두면(warmAnimaticImages) 컷 전환이 바로 그려진다.
 */
const decodedImages = new Map<string, Promise<HTMLImageElement>>();
function decodedImage(url: string): Promise<HTMLImageElement> {
  const cached = decodedImages.get(url);
  if (cached) return cached;
  const image = new Image(); image.crossOrigin = 'anonymous';
  const promise = (async () => { image.src = url; await image.decode(); return image; })();
  promise.catch(() => { if (decodedImages.get(url) === promise) decodedImages.delete(url); });
  if (decodedImages.size >= 24) { const oldest = decodedImages.keys().next().value; if (oldest !== undefined) decodedImages.delete(oldest); }
  decodedImages.set(url, promise);
  return promise;
}
export function warmAnimaticImages(project: Project, a: OpeningAnimatic): void {
  for (const l of a.layers) {
    if (l.kind !== 'image' || !l.resourceId) continue;
    const mapId = openingMapViewMapId(l.resourceId);
    if (mapId) { void mapViewImage(project, mapId).catch(() => undefined); continue; }
    const url = resolveAssetResourceUrl(l.resourceId, { project });
    if (url) void decodedImage(url).catch(() => undefined);
  }
}
/**
 * 「게임 속 맵 그대로」 배경(map-view:<mapId>) — 맵 타일 층을 원 크기로 한 번 그려 그림으로 쓴다(openingMapView.ts).
 * 같은 맵 객체면 다시 그리지 않는다(편집기에서 맵을 고치면 새 객체라 새로 그린다).
 */
const mapViewImages = new WeakMap<object, Promise<HTMLImageElement>>();
const mapViewBySignature = new Map<string, { signature: string; promise: Promise<HTMLImageElement> }>();
function mapViewImage(project: Project, mapId: string): Promise<HTMLImageElement> {
  const map = project.maps[mapId];
  if (!map) return Promise.reject(Error(`애니메틱 맵 배경 없음: ${mapId}`));
  const cached = mapViewImages.get(map);
  if (cached) return cached;
  // 새 게임은 structuredClone 한 프로젝트로 돈다(preflightProjectForPlay) — 타이틀에서 데워 둔 그림을 객체로만 찾으면
  // 늘 놓쳐 첫 컷이 「미디어 불러오는 중」으로 2초 멈췄다. 내용이 같은 맵이면 같은 그림을 쓴다.
  const tileset = project.tilesets[map.tilesetId];
  const signature = JSON.stringify([mapId, tileset?.image, tileset?.transparentColor, map]);
  const same = mapViewBySignature.get(mapId);
  if (same && same.signature === signature) { mapViewImages.set(map, same.promise); return same.promise; }
  const promise = (async () => {
    const canvas = await renderMapViewCanvas(project, { mapId, scale: 1, haze: 0, desaturate: 0 });
    if (!canvas) throw Error(`애니메틱 맵 배경을 그릴 수 없음: ${mapId}`);
    const image = new Image(); image.src = canvas.toDataURL('image/png'); await image.decode(); return image;
  })();
  promise.catch(() => { if (mapViewImages.get(map) === promise) mapViewImages.delete(map); if (mapViewBySignature.get(mapId)?.promise === promise) mapViewBySignature.delete(mapId); });
  mapViewImages.set(map, promise); mapViewBySignature.set(mapId, { signature, promise });
  return promise;
}
export async function loadAnimaticImages(project: Project, a: OpeningAnimatic, signal: AbortSignal): Promise<AnimaticImages> {
  const ids = [...new Set(a.layers.flatMap(l => l.kind === 'image' ? [l.resourceId!] : []))];
  keyedCache.clear();
  return new Map(await Promise.all(ids.map(async id => {
    signal.throwIfAborted();
    const mapId = openingMapViewMapId(id);
    if (mapId) { const image = await mapViewImage(project, mapId); signal.throwIfAborted(); return [id, image] as const; }
    const url = resolveAssetResourceUrl(id, { project }); if (!url) throw Error(`애니메틱 그림 없음: ${id}`);
    const image = await decodedImage(url); signal.throwIfAborted(); return [id, image] as const;
  })));
}
const radians = (value: number) => value * Math.PI / 180;
const random = (seed: number, index: number) => { let v = (seed ^ Math.imul(index + 1, 0x9e3779b9)) >>> 0; v ^= v >>> 16; v = Math.imul(v, 0x85ebca6b); v ^= v >>> 13; return (v >>> 0) / 4294967296; };
const modulo = (v: number, span: number) => (v % span + span) % span;
const BAYER4 = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
/** Ordered dithering: sub-pixel alpha becomes an on/off 4×4 cell pattern, never a grey blend. */
const dithered = (alpha: number, x: number, y: number) => (BAYER4[(modulo(y, 4)) * 4 + modulo(x, 4)]! + 0.5) / 16 < alpha;
const DITHER_LEVELS = 17;
const ditherPatterns = new Map<string, HTMLCanvasElement>();
/** 4×4 coverage masks, one per reveal step: the same ordered-dissolve vocabulary used for shot entry. */
function ditherPattern(level: number, color = '#000000'): HTMLCanvasElement {
  const key = `${level}:${color}`;
  const cached = ditherPatterns.get(key);
  if (cached) return cached;
  const canvas = document.createElement('canvas'); canvas.width = 4; canvas.height = 4;
  const ctx = canvas.getContext('2d')!, data = ctx.createImageData(4, 4), [r, g, b] = parseCssColor(color) ?? [0, 0, 0, 1];
  const threshold = level / (DITHER_LEVELS - 1);
  for (let i = 0; i < 16; i += 1) {
    data.data[i * 4] = r; data.data[i * 4 + 1] = g; data.data[i * 4 + 2] = b;
    data.data[i * 4 + 3] = (BAYER4[i]! + 0.5) / 16 >= threshold ? 255 : 0;
  }
  ctx.putImageData(data, 0, 0);
  ditherPatterns.set(key, canvas);
  return canvas;
}
function withAlpha(color: string, alpha: number): string {
  const [r, g, b, a] = parseCssColor(color) ?? [255, 255, 255, 1];
  return `rgba(${r},${g},${b},${Math.max(0, Math.min(1, alpha * a))})`;
}
const scratch = new Map<string, HTMLCanvasElement>();
function scratchCanvas(key: string, width: number, height: number, frequent = false): HTMLCanvasElement {
  let canvas = scratch.get(key);
  if (!canvas || canvas.width !== width || canvas.height !== height) {
    canvas = document.createElement('canvas'); canvas.width = width; canvas.height = height;
    if (scratch.size > 24) scratch.clear();
    scratch.set(key, canvas);
  }
  const ctx = canvas.getContext('2d', frequent ? { willReadFrequently: true } : undefined)!;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.clearRect(0, 0, width, height);
  return canvas;
}

function tintedSource(id: string, image: CanvasImageSource, source: { x: number; y: number; width: number; height: number }, tint: NonNullable<AnimaticLayer['tint']>): HTMLCanvasElement | null {
  const width = Math.max(1, Math.round(source.width)), height = Math.max(1, Math.round(source.height));
  const canvas = scratchCanvas(`tint:${id}:${source.x},${source.y}`, width, height);
  const ctx = canvas.getContext('2d'); if (!ctx) return null;
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(image, source.x, source.y, source.width, source.height, 0, 0, width, height);
  ctx.globalCompositeOperation = 'source-atop'; ctx.globalAlpha = Math.max(0, Math.min(1, tint.amount ?? 1));
  ctx.fillStyle = tint.color; ctx.fillRect(0, 0, width, height);
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  return canvas;
}
const ANIMATIC_FONT_FAMILY = "'Pretendard', 'Noto Sans KR', 'Noto Sans JP', 'Noto Sans SC', system-ui, sans-serif";
const ANIMATIC_FONT_SERIF = "'NanumMyeongjo', 'Nanum Myeongjo', 'Noto Serif KR', 'Noto Serif JP', 'Noto Serif SC', 'Hiragino Mincho ProN', 'Yu Mincho', 'Songti SC', 'Cormorant Garamond', Georgia, 'Times New Roman', serif";
const ANIMATIC_FONT_MONO = "'JetBrains Mono', 'Noto Sans Mono CJK KR', ui-monospace, SFMono-Regular, Menlo, monospace";

export function animaticFontFamily(preset?: AnimaticFontPreset): string {
  if (preset === 'serif') return ANIMATIC_FONT_SERIF;
  if (preset === 'mono') return ANIMATIC_FONT_MONO;
  return ANIMATIC_FONT_FAMILY;
}

type GraphemeSegmenterLike = { segment(input: string): Iterable<{ segment: string }> };
let cachedSegmenter: GraphemeSegmenterLike | null | undefined;
export function segmentGraphemes(text: string): string[] {
  if (!text) return [];
  if (cachedSegmenter === undefined) {
    const SegmenterCtor = (Intl as unknown as { Segmenter?: new (locale?: string, opts?: { granularity: string }) => GraphemeSegmenterLike }).Segmenter;
    cachedSegmenter = SegmenterCtor ? new SegmenterCtor(undefined, { granularity: 'grapheme' }) : null;
  }
  if (cachedSegmenter) {
    const out: string[] = [];
    for (const part of cachedSegmenter.segment(text)) out.push(part.segment);
    return out;
  }
  return Array.from(text);
}

const VERTICAL_ROTATE_CHARS = new Set([
  '「', '」', '『', '』', '《', '》', '〈', '〉',
  '(', ')', '[', ']', '{', '}', '（', '）', '［', '］',
  '—', '─', '―', '-', '–', '…', '⋯', '~', '〜', '～', ':', ';',
]);
const VERTICAL_CORNER_PUNCT = new Set(['。', '、', '，', '．']);
const RTL_COMPLEX_SCRIPT_RE = /[\u0590-\u08ff\u0900-\u0e7f]/u;
/**
 * 격자 모드 글자 크기(무대 px). 격자 모드는 글자를 격자 px 로 재서(12px = 격자 12칸) 선명하게 하지만, 격자가 작으면
 * (160×90 = 무대의 1/3) 글자가 3배가 되어 제목·자막이 화면 밖으로 잘렸다(VQA #3). 무대 크기의 1.25배까지만 키우고,
 * 그보다 작아 격자 9칸 밑으로 떨어질 때만 9칸(한글이 읽히는 최소)까지 올린다. 384×216 격자는 예전과 같다.
 */
export function gridTextSize(fontSize: number, snapping: number): number {
  if (!(snapping > 0)) return fontSize;
  const legacy = fontSize / snapping;
  return Math.min(legacy, Math.max(fontSize * Math.min(1 / snapping, 1.25), 9 / snapping));
}

/** 단어 단위로 접고, 한 단어가 너무 길면 글자 단위로 접는다. */
function wrapTextLines(ctx: CanvasRenderingContext2D, text: string, maxW: number): string[] {
  const lines: string[] = [];
  for (const paragraph of text.split('\n')) {
    let line = '';
    for (const word of paragraph.split(/(\s+)/)) {
      if (!word) continue;
      if (line && ctx.measureText(line + word).width > maxW) { lines.push(line.trimEnd()); line = ''; if (/^\s+$/.test(word)) continue; }
      for (const character of Array.from(word)) {
        if (line && ctx.measureText(line + character).width > maxW) { lines.push(line); line = ''; }
        line += character;
      }
    }
    lines.push(line.trimEnd());
  }
  return lines;
}

/**
 * 상자(maxW×maxH)에 들어가도록 글자를 접고 줄인다(shrink-to-fit). minSize 까지 줄여도 넘치면 들어가는 줄까지만 두고
 * 마지막 줄 끝을 «…» 로 맺는다 — 예전에는 넘친 줄을 말없이 버려 「폴른 스타: 떨어진 별의」 처럼 뜻이 잘렸다(VQA #5).
 */
export interface FittedText { size: number; lines: string[]; truncated: boolean }
const fittedText = new Map<string, FittedText>();
export function fitTextLines(ctx: CanvasRenderingContext2D, text: string, font: (size: number) => string, size: number, minSize: number, maxW: number, maxH: number, lineFactor: number, maxLines = Infinity): FittedText {
  const key = `${font(size)}|${minSize}|${maxW}|${maxH}|${lineFactor}|${maxLines}|${text}`;
  const cached = fittedText.get(key);
  if (cached) return cached;
  if (fittedText.size > 256) fittedText.clear();
  const result = fitTextLinesUncached(ctx, text, font, size, minSize, maxW, maxH, lineFactor, maxLines);
  fittedText.set(key, result);
  return result;
}
function fitTextLinesUncached(ctx: CanvasRenderingContext2D, text: string, font: (size: number) => string, size: number, minSize: number, maxW: number, maxH: number, lineFactor: number, maxLines: number): FittedText {
  let current = size, lines: string[] = [];
  for (;;) {
    ctx.font = font(current);
    lines = wrapTextLines(ctx, text, maxW);
    const height = current + (lines.length - 1) * current * lineFactor;
    if ((height <= maxH + 1e-6 && lines.length <= maxLines) || current <= minSize) break;
    current = Math.max(minSize, current * 0.92);
  }
  const fit = Math.max(1, Math.min(maxLines, Math.floor((maxH - current) / (current * lineFactor) + 1e-6) + 1)); // 1e-6: 경계값에서 부동소수 오차로 한 줄을 잃지 않게
  const truncated = lines.length > fit;
  if (truncated) {
    const kept = lines.slice(0, fit);
    let last = kept[fit - 1]!;
    while (last && ctx.measureText(last + '…').width > maxW) last = Array.from(last).slice(0, -1).join('');
    kept[fit - 1] = last + '…';
    lines = kept;
  }
  return { size: current, lines, truncated };
}

/** 접은 줄에서 타자기로 드러난 글자 수만큼만 남긴다(줄 위치는 전체 글자로 고정 — 타자 중에 줄이 바뀌지 않는다). */
function revealLines(lines: readonly string[], shownCount: number): string[] {
  const out: string[] = [];
  let left = shownCount;
  for (const line of lines) {
    if (left <= 0) break;
    const chars = Array.from(line);
    out.push(chars.slice(0, left).join(''));
    left -= chars.length;
  }
  return out;
}

function paintGlyph(
  ctx: CanvasRenderingContext2D,
  glyph: string,
  x: number,
  y: number,
  textStyle: 'cinematic' | 'ink' | 'neon',
  size: number,
  snapping: number,
  color: string,
  haloColor?: string,
): void {
  if (snapping > 0) {
    ctx.shadowColor = haloColor ?? 'rgba(0,0,0,0.88)'; ctx.shadowBlur = 0; ctx.shadowOffsetX = 1; ctx.shadowOffsetY = 1;
    ctx.fillText(glyph, x, y);
    return;
  }
  if (haloColor) {
    const rgb = parseCssColor(haloColor);
    const softHalo = rgb ? `rgba(${rgb[0]},${rgb[1]},${rgb[2]},0.48)` : haloColor;
    ctx.shadowColor = softHalo;
    ctx.shadowBlur = Math.max(3, size * 0.18);
    ctx.shadowOffsetX = 0;
    ctx.shadowOffsetY = 0;
    ctx.fillText(glyph, x, y);
    ctx.shadowBlur = 0;
    ctx.fillText(glyph, x, y);
    return;
  }
  if (textStyle === 'ink') {
    ctx.shadowColor = 'rgba(0,0,0,0.14)'; ctx.shadowBlur = 1.1; ctx.shadowOffsetX = 0.4; ctx.shadowOffsetY = 0.6;
    ctx.fillText(glyph, x, y);
  } else if (textStyle === 'neon') {
    ctx.shadowColor = color; ctx.shadowBlur = 9; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0;
    ctx.fillText(glyph, x, y);
    ctx.shadowBlur = 3;
    ctx.fillText(glyph, x, y);
  } else {
    ctx.lineJoin = 'round';
    ctx.strokeStyle = 'rgba(0,0,0,0.78)';
    ctx.lineWidth = Math.max(1.2, size * 0.1);
    ctx.shadowColor = 'rgba(0,0,0,0.75)'; ctx.shadowBlur = 3; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 1.5;
    ctx.strokeText(glyph, x, y);
    ctx.fillText(glyph, x, y);
  }
}

function measureTrackedWidth(ctx: CanvasRenderingContext2D, graphemes: readonly string[], letterSpacing: number): number {
  if (!graphemes.length) return 0;
  let total = 0;
  for (let i = 0; i < graphemes.length; i++) {
    total += ctx.measureText(graphemes[i]!).width;
    if (i < graphemes.length - 1) total += letterSpacing;
  }
  return total;
}

function isDarkColorHex(cssColor: string | undefined): boolean {
  const rgb = parseCssColor(cssColor ?? '#26201a');
  if (!rgb) return true;
  return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2] < 145;
}

export interface TextBackdropProgress {
  /** Smooth 0..1 overall opacity multiplier during entry (cubic ease-out). */
  alphaEase: number;
  /** Smooth 0..1 progressive unroll/bloom factor synced ahead of glyph reveal. */
  unrollEase: number;
}

/**
 * Computes progressive entry easing for editorial text backdrops.
 * - `alphaEase` rises smoothly (cubic ease-out), scaling down proportionally for brisk explicit `backdropRevealMs`.
 * - `unrollEase` follows either explicit `backdropRevealMs` or the glyph reveal span with an ease-out lead curve
 *   so paper strips unroll and watercolor washes bloom organically right ahead of incoming characters.
 */
export function computeTextBackdropProgress(
  elapsed: number,
  revealSpanMs: number,
  explicitRevealMs?: number,
): TextBackdropProgress {
  if (elapsed <= 0) return { alphaEase: 0, unrollEase: 0 };
  const span = typeof explicitRevealMs === 'number' && Number.isFinite(explicitRevealMs) && explicitRevealMs > 0
    ? Math.max(80, Math.min(6000, explicitRevealMs))
    : (revealSpanMs > 0 ? Math.max(580, Math.min(1900, revealSpanMs * 0.92)) : 580);
  const fadeMs = Math.min(460, Math.max(80, Math.round(span * 0.45)));
  const alphaU = Math.min(1, Math.max(0, elapsed / fadeMs));
  const alphaEase = 1 - Math.pow(1 - alphaU, 3);
  const unrollU = Math.min(1, Math.max(0, elapsed / span));
  const unrollEase = 1 - Math.pow(1 - unrollU, 2.4);
  return { alphaEase, unrollEase };
}

/**
 * Optional tasteful readability backing behind editorial typography when text sits over busy art.
 * Always opt-in ('none' draws nothing). Tightly wraps the measured glyph bounding box and
 * unrolls/blooms progressively along the writing flow so the backing enters and exits organically.
 */
function drawTextBackdrop(
  ctx: CanvasRenderingContext2D,
  backdrop: AnimaticTextBackdrop | undefined,
  bx: number,
  by: number,
  bw: number,
  bh: number,
  size: number,
  baseAlpha: number,
  elapsed: number,
  textColor: string,
  orientation: 'vertical' | 'horizontal',
  align: 'left' | 'center' | 'right',
  revealSpanMs: number,
  backdropColor?: string,
  backdropOpacity?: number,
  backdropRevealMs?: number,
  backdropFeather?: number,
  backdropPadding?: number,
): void {
  if (!backdrop || backdrop === 'none' || bw <= 0 || bh <= 0) return;
  const { alphaEase, unrollEase } = computeTextBackdropProgress(elapsed, revealSpanMs, backdropRevealMs);
  if (alphaEase <= 0.001) return;
  const darkInk = isDarkColorHex(textColor);
  const defaultFill = darkInk ? '#faf6ee' : '#161210';
  const [r, g, b] = parseCssColor(backdropColor ?? defaultFill) ?? [250, 246, 238, 1];
  const borderRgb = darkInk ? '156,126,78' : '217,194,146';
  const feather = Math.max(0, Math.min(1, backdropFeather ?? 0.5));
  const padScale = Math.max(0.4, Math.min(2.0, backdropPadding ?? 1.0));

  ctx.save();
  if (backdrop === 'wash') {
    const peak = Math.max(0, Math.min(1, backdropOpacity ?? 0.78)) * baseAlpha * alphaEase;
    const spread = padScale * (0.85 + 0.30 * feather);
    let cx: number;
    let cy: number;
    let rx: number;
    let ry: number;
    if (orientation === 'vertical') {
      const activeH = bh * (0.26 + 0.74 * unrollEase);
      cx = bx + bw / 2;
      cy = by + activeH / 2;
      rx = Math.max(size * 1.1 * padScale, (bw * 0.5 + size * 1.15 * spread) * (0.76 + 0.24 * unrollEase));
      ry = Math.max(size * 1.1 * padScale, activeH * 0.5 + size * (0.85 + 0.22 * unrollEase) * spread);
    } else {
      const activeW = bw * (0.26 + 0.74 * unrollEase);
      cx = align === 'right'
        ? bx + bw - activeW / 2
        : align === 'center'
          ? bx + bw / 2
          : bx + activeW / 2;
      cy = by + bh / 2;
      rx = Math.max(size * 1.1 * padScale, activeW * 0.5 + size * (0.95 + 0.25 * unrollEase) * spread);
      ry = Math.max(size * 1.1 * padScale, (bh * 0.5 + size * 0.95 * spread) * (0.78 + 0.22 * unrollEase));
    }
    const s1 = 0.56 - 0.34 * feather;
    const s2 = 0.78 - 0.24 * feather;
    const s3 = 0.92 - 0.14 * feather;
    ctx.translate(cx, cy);
    ctx.scale(rx, ry);
    const grad = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
    grad.addColorStop(0, `rgba(${r},${g},${b},${peak.toFixed(3)})`);
    grad.addColorStop(s1, `rgba(${r},${g},${b},${(peak * 0.90).toFixed(3)})`);
    grad.addColorStop(s2, `rgba(${r},${g},${b},${(peak * 0.56).toFixed(3)})`);
    grad.addColorStop(s3, `rgba(${r},${g},${b},${(peak * 0.18).toFixed(3)})`);
    grad.addColorStop(1, `rgba(${r},${g},${b},0)`);
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(0, 0, 1, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
    return;
  }

  if (backdrop === 'paper-strip') {
    const alpha = Math.max(0, Math.min(1, backdropOpacity ?? 0.84)) * baseAlpha * alphaEase;
    const startStop = 0.02 + 0.20 * feather;
    const endFeather = startStop * (1.45 - 0.45 * unrollEase);
    const leadStop = Math.max(0.55, Math.min(0.98, 1 - endFeather));
    const edgeStart = Math.min(0.45, startStop + 0.04);
    const haloAlpha = alpha * (0.06 + 0.34 * feather);
    const lineW = Math.max(1, size * 0.028);

    if (orientation === 'vertical') {
      const padX = Math.max(4, size * 0.62 * padScale);
      const padY = Math.max(6, size * 0.88 * padScale);
      const rx = bx - padX;
      const rw = bw + padX * 2;
      const fullH = bh + padY * 2;
      const curH = Math.max(size * 1.6, fullH * (0.14 + 0.86 * unrollEase));
      const ry = by - padY - (1 - unrollEase) * Math.min(5, size * 0.12);

      // Gentle ambient veil behind the ribbon so left/right edges integrate with watercolor art
      if (haloAlpha > 0.004) {
        ctx.save();
        ctx.translate(rx + rw / 2, ry + curH / 2);
        ctx.scale(rw * (0.64 + 0.28 * feather), curH * 0.56);
        const halo = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
        halo.addColorStop(0, `rgba(${r},${g},${b},${haloAlpha.toFixed(3)})`);
        halo.addColorStop(1, `rgba(${r},${g},${b},0)`);
        ctx.fillStyle = halo;
        ctx.beginPath();
        ctx.arc(0, 0, 1, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }

      // Feathered translucent washi ribbon unrolling smoothly top-to-bottom
      const fillGrad = ctx.createLinearGradient(rx, ry, rx, ry + curH);
      fillGrad.addColorStop(0, `rgba(${r},${g},${b},0)`);
      fillGrad.addColorStop(startStop, `rgba(${r},${g},${b},${(alpha * 0.90).toFixed(3)})`);
      fillGrad.addColorStop(0.50, `rgba(${r},${g},${b},${alpha.toFixed(3)})`);
      fillGrad.addColorStop(leadStop, `rgba(${r},${g},${b},${(alpha * 0.86).toFixed(3)})`);
      fillGrad.addColorStop(1, `rgba(${r},${g},${b},0)`);
      ctx.fillStyle = fillGrad;
      ctx.fillRect(rx, ry, rw, curH);

      // Whisper-thin tapered gold/bronze editorial side hairlines (no harsh closed box corners)
      const edgeGrad = ctx.createLinearGradient(rx, ry, rx, ry + curH);
      edgeGrad.addColorStop(0, `rgba(${borderRgb},0)`);
      edgeGrad.addColorStop(edgeStart, `rgba(${borderRgb},${(alpha * 0.42).toFixed(3)})`);
      edgeGrad.addColorStop(leadStop, `rgba(${borderRgb},${(alpha * 0.40).toFixed(3)})`);
      edgeGrad.addColorStop(1, `rgba(${borderRgb},0)`);
      ctx.strokeStyle = edgeGrad;
      ctx.lineWidth = lineW;
      ctx.beginPath();
      ctx.moveTo(rx + 0.5, ry);
      ctx.lineTo(rx + 0.5, ry + curH);
      ctx.moveTo(rx + rw - 0.5, ry);
      ctx.lineTo(rx + rw - 0.5, ry + curH);
      ctx.stroke();
    } else {
      const padX = Math.max(6, size * 0.90 * padScale);
      const padY = Math.max(4, size * 0.52 * padScale);
      const ry = by - padY;
      const rh = bh + padY * 2;
      const fullW = bw + padX * 2;
      const curW = Math.max(size * 2.0, fullW * (0.14 + 0.86 * unrollEase));
      const rx = align === 'right'
        ? bx + bw + padX - curW
        : align === 'center'
          ? bx + bw / 2 - curW / 2
          : bx - padX;

      if (haloAlpha > 0.004) {
        ctx.save();
        ctx.translate(rx + curW / 2, ry + rh / 2);
        ctx.scale(curW * 0.56, rh * (0.64 + 0.28 * feather));
        const halo = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
        halo.addColorStop(0, `rgba(${r},${g},${b},${haloAlpha.toFixed(3)})`);
        halo.addColorStop(1, `rgba(${r},${g},${b},0)`);
        ctx.fillStyle = halo;
        ctx.beginPath();
        ctx.arc(0, 0, 1, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }

      const fillGrad = align === 'right'
        ? ctx.createLinearGradient(rx + curW, ry, rx, ry)
        : ctx.createLinearGradient(rx, ry, rx + curW, ry);
      fillGrad.addColorStop(0, `rgba(${r},${g},${b},0)`);
      fillGrad.addColorStop(startStop, `rgba(${r},${g},${b},${(alpha * 0.90).toFixed(3)})`);
      fillGrad.addColorStop(0.50, `rgba(${r},${g},${b},${alpha.toFixed(3)})`);
      fillGrad.addColorStop(leadStop, `rgba(${r},${g},${b},${(alpha * 0.86).toFixed(3)})`);
      fillGrad.addColorStop(1, `rgba(${r},${g},${b},0)`);
      ctx.fillStyle = fillGrad;
      ctx.fillRect(rx, ry, curW, rh);

      const edgeGrad = align === 'right'
        ? ctx.createLinearGradient(rx + curW, ry, rx, ry)
        : ctx.createLinearGradient(rx, ry, rx + curW, ry);
      edgeGrad.addColorStop(0, `rgba(${borderRgb},0)`);
      edgeGrad.addColorStop(edgeStart, `rgba(${borderRgb},${(alpha * 0.42).toFixed(3)})`);
      edgeGrad.addColorStop(leadStop, `rgba(${borderRgb},${(alpha * 0.40).toFixed(3)})`);
      edgeGrad.addColorStop(1, `rgba(${borderRgb},0)`);
      ctx.strokeStyle = edgeGrad;
      ctx.lineWidth = lineW;
      ctx.beginPath();
      ctx.moveTo(rx, ry + 0.5);
      ctx.lineTo(rx + curW, ry + 0.5);
      ctx.moveTo(rx, ry + rh - 0.5);
      ctx.lineTo(rx + curW, ry + rh - 0.5);
      ctx.stroke();
    }
    ctx.restore();
    return;
  }

  // 'frosted-pill': soft rounded veil gliding gently into scale + position
  const padX = Math.max(4, size * 0.58 * padScale);
  const padY = Math.max(4, size * 0.56 * padScale);
  const rx = bx - padX;
  const ry = by - padY;
  const rw = bw + padX * 2;
  const rh = bh + padY * 2;
  const alpha = Math.max(0, Math.min(1, backdropOpacity ?? 0.8)) * baseAlpha * alphaEase;
  const scaleAmt = 0.94 + 0.06 * unrollEase;
  const floatY = (1 - unrollEase) * Math.min(5, size * 0.14);

  ctx.translate(rx + rw / 2, ry + rh / 2 + floatY);
  ctx.scale(scaleAmt, scaleAmt);
  ctx.translate(-(rx + rw / 2), -(ry + rh / 2));

  ctx.shadowColor = darkInk ? 'rgba(20,16,12,0.10)' : 'rgba(0,0,0,0.28)';
  ctx.shadowBlur = Math.max(2, size * (0.12 + 0.44 * feather));
  ctx.shadowOffsetX = 0;
  ctx.shadowOffsetY = 2;
  ctx.fillStyle = `rgba(${r},${g},${b},${alpha.toFixed(3)})`;
  ctx.strokeStyle = `rgba(${borderRgb},${(alpha * 0.48).toFixed(3)})`;
  ctx.lineWidth = Math.max(1, size * 0.032);

  const rad = Math.min(size * (0.34 + 0.36 * feather), rw * 0.28, rh * 0.36);
  ctx.beginPath();
  if (typeof ctx.roundRect === 'function') ctx.roundRect(rx, ry, rw, rh, rad);
  else ctx.rect(rx, ry, rw, rh);
  ctx.fill();
  ctx.shadowBlur = 0;
  ctx.stroke();
  ctx.restore();
}

function drawVerticalText(
  ctx: CanvasRenderingContext2D,
  l: AnimaticLayer,
  t: number,
  snapping: number,
  fontOf: (px: number) => string,
  baseSize: number,
  minSize: number,
): void {
  const style = l.typography;
  const align = style?.align ?? 'right';
  const textStyle = style?.style ?? 'ink';
  const color = l.color ?? '#2a241e';
  const haloColor = style?.haloColor;
  const rawColumns = (l.text ?? '').split('\n').map(col => segmentGraphemes(col));
  if (!rawColumns.length) return;

  const maxColChars = Math.max(1, ...rawColumns.map(c => c.length));
  const spacingRatio = style?.letterSpacing !== undefined ? style.letterSpacing / Math.max(8, baseSize) : 0.18;
  const colGapRatio = style?.columnGap !== undefined ? style.columnGap / Math.max(8, baseSize) : 1.65;

  let size = baseSize;
  while (size > minSize) {
    const stepY = size * (1 + Math.max(-0.15, spacingRatio));
    const neededH = size + (maxColChars - 1) * stepY;
    const colGap = size * Math.max(1.1, colGapRatio);
    const neededW = size + (rawColumns.length - 1) * colGap;
    if (neededH <= Math.max(l.height, size) + 1e-3 && neededW <= Math.max(l.width, size) + 1e-3) break;
    size = Math.max(minSize, size * 0.92);
  }

  const stepY = style?.letterSpacing !== undefined
    ? Math.max(size * 0.72, size + style.letterSpacing * (size / Math.max(1, baseSize)))
    : size * 1.18;
  const colGap = style?.columnGap !== undefined
    ? Math.max(size * 1.1, style.columnGap * (size / Math.max(1, baseSize)))
    : size * 1.65;

  const totalBlockW = size + (rawColumns.length - 1) * colGap;
  // Column 0 is rightmost (traditional CJK vertical RTL column order).
  const firstColCenterX = align === 'center'
    ? l.width / 2 + totalBlockW / 2 - size / 2
    : align === 'left'
      ? Math.max(size / 2, totalBlockW - size / 2)
      : l.width - size / 2;

  const elapsed = t - (l.startMs ?? 0);
  const revealMode = style?.reveal ?? (style?.typewriterMs ? 'typewriter' : 'none');
  const glyphStepMs = style?.glyphStepMs ?? 135;
  const glyphFadeMs = style?.glyphFadeMs ?? 260;
  const glyphDriftPx = style?.glyphDriftPx ?? 5;
  const colPauseMs = Math.round(glyphStepMs * 1.55);
  const totalChars = rawColumns.reduce((sum, c) => sum + c.length, 0);
  const typewriterShown = revealMode === 'typewriter' && style?.typewriterMs
    ? Math.ceil(totalChars * Math.min(1, Math.max(0, elapsed / style.typewriterMs)))
    : totalChars;

  ctx.save();
  ctx.font = fontOf(size);
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  const baseAlpha = ctx.globalAlpha;

  if (style?.backdrop && style.backdrop !== 'none') {
    let maxColHeight = size;
    for (const col of rawColumns) {
      let cy = size * 0.52;
      let lastCenter = cy;
      for (const ch of col) {
        if (/^\s$/u.test(ch)) {
          cy += stepY * 0.42;
        } else {
          lastCenter = cy;
          cy += stepY;
        }
      }
      maxColHeight = Math.max(maxColHeight, lastCenter + size * 0.52);
    }
    const leftEdge = firstColCenterX - (rawColumns.length - 1) * colGap - size * 0.52;
    const rightEdge = firstColCenterX + size * 0.52;
    // Track the primary (first) vertical column's reveal duration so vertical unroll completes cleanly by column 0's bottom glyph.
    let revealSpanMs = 0;
    if (revealMode === 'glyph-fade') {
      const firstCol = rawColumns[0] ?? [];
      let colMs = 0;
      for (const ch of firstCol) {
        colMs += /^\s$/u.test(ch) ? Math.round(glyphStepMs * 0.45) : glyphStepMs;
      }
      revealSpanMs = colMs + glyphFadeMs;
    } else if (revealMode === 'typewriter' && style?.typewriterMs) {
      revealSpanMs = Math.round(style.typewriterMs / Math.max(1, rawColumns.length));
    }
    drawTextBackdrop(
      ctx,
      style.backdrop,
      leftEdge,
      0,
      Math.max(size, rightEdge - leftEdge),
      maxColHeight,
      size,
      baseAlpha,
      elapsed,
      color,
      'vertical',
      align,
      revealSpanMs,
      style.backdropColor,
      style.backdropOpacity,
      style.backdropRevealMs,
      style.backdropFeather,
      style.backdropPadding,
    );
  }

  let cursorMs = 0;
  let globalIndex = 0;
  for (let colIdx = 0; colIdx < rawColumns.length; colIdx++) {
    const col = rawColumns[colIdx]!;
    const cx = firstColCenterX - colIdx * colGap;
    let cursorY = size * 0.52;
    for (let rowIdx = 0; rowIdx < col.length; rowIdx++) {
      const ch = col[rowIdx]!;
      const charIdx = globalIndex++;
      const isSpace = /^\s$/u.test(ch);
      const startAt = cursorMs;
      cursorMs += isSpace ? Math.round(glyphStepMs * 0.45) : glyphStepMs;
      if (isSpace) {
        cursorY += stepY * 0.42;
        continue;
      }
      const cyBase = cursorY;
      cursorY += stepY;
      if (revealMode === 'typewriter' && charIdx >= typewriterShown) continue;

      let alpha = 1;
      let driftY = 0;
      if (revealMode === 'glyph-fade') {
        const u = Math.min(1, Math.max(0, (elapsed - startAt) / Math.max(1, glyphFadeMs)));
        if (u <= 0.001) continue;
        const ease = 1 - (1 - u) * (1 - u);
        alpha = ease;
        driftY = (1 - ease) * glyphDriftPx;
      }

      const cy = cyBase + driftY;
      ctx.save();
      ctx.globalAlpha = baseAlpha * alpha;
      if (VERTICAL_ROTATE_CHARS.has(ch)) {
        ctx.translate(cx, cy);
        ctx.rotate(Math.PI / 2);
        paintGlyph(ctx, ch, 0, 0, textStyle, size, snapping, color, haloColor);
      } else if (VERTICAL_CORNER_PUNCT.has(ch)) {
        paintGlyph(ctx, ch, cx + size * 0.28, cy - size * 0.22, textStyle, size, snapping, color, haloColor);
      } else {
        paintGlyph(ctx, ch, cx, cy, textStyle, size, snapping, color, haloColor);
      }
      ctx.restore();
    }
    cursorMs += colPauseMs;
  }
  ctx.restore();
}

function drawText(ctx: CanvasRenderingContext2D, l: AnimaticLayer, t: number, snapping = 0): void {
  // With a pixelGrid every size is measured in GRID pixels, so a 12px line is 12 low-res pixels (crisp after the
  // integer upscale) instead of 12 stage pixels scaled down to the grid — which landed the glyphs on fractional
  // cells and smeared them. Without a grid the stage pixel is the grid pixel and this is unchanged.
  const style = l.typography, baseSize = gridTextSize(style?.fontSize ?? 40, snapping), align = style?.align ?? 'left';
  const family = animaticFontFamily(style?.font);
  const fontOf = (px: number) => `${style?.weight ?? 600} ${px}px ${family}`;
  const minSize = Math.max(snapping > 0 ? 8 / snapping : 9, baseSize * 0.55);
  const rawText = l.text ?? '';

  if (shouldUseVerticalWriting(rawText, style?.writingMode)) {
    drawVerticalText(ctx, l, t, snapping, fontOf, baseSize, minSize);
    return;
  }

  ctx.textAlign = align; ctx.textBaseline = 'top';
  const revealMode = style?.reveal ?? (style?.typewriterMs ? 'typewriter' : 'none');
  const elapsed = t - (l.startMs ?? 0);
  const typewriterRatio = style?.typewriterMs ? Math.min(1, Math.max(0, elapsed / style.typewriterMs)) : 1;
  const graphemes = segmentGraphemes(rawText);
  const letterSpacing = style?.letterSpacing ?? 0;
  const fitted = fitTextLines(ctx, rawText, fontOf, baseSize, minSize, l.width, Math.max(l.height, baseSize), 1.28);
  let size = fitted.size;
  ctx.font = fontOf(size);
  // If extra letterSpacing widens any line beyond l.width, gently scale size down to fit cleanly.
  if (letterSpacing > 0 && fitted.lines.length) {
    while (size > minSize) {
      ctx.font = fontOf(size);
      const widest = Math.max(...fitted.lines.map(ln => measureTrackedWidth(ctx, segmentGraphemes(ln), letterSpacing * (size / Math.max(1, baseSize)))));
      if (widest <= l.width + 1) break;
      size = Math.max(minSize, size * 0.92);
    }
    ctx.font = fontOf(size);
  }

  const scaledSpacing = letterSpacing * (size / Math.max(1, baseSize));
  const lineH = size * 1.28;
  const textStyle = style?.style ?? 'cinematic';
  const color = l.color ?? '#ffffff';
  const haloColor = style?.haloColor;

  ctx.save();
  const baseAlpha = ctx.globalAlpha;

  if (style?.backdrop && style.backdrop !== 'none' && fitted.lines.length) {
    const widths = fitted.lines.map(ln =>
      scaledSpacing !== 0
        ? measureTrackedWidth(ctx, segmentGraphemes(ln), scaledSpacing)
        : ctx.measureText(ln).width,
    );
    const maxW = Math.max(size, ...widths);
    const bx = align === 'center' ? (l.width - maxW) / 2 : align === 'right' ? l.width - maxW : 0;
    const bh = size + (fitted.lines.length - 1) * lineH;
    let revealSpanMs = 0;
    if (revealMode === 'glyph-fade') {
      const hStep = style?.glyphStepMs ?? 95;
      const hFade = style?.glyphFadeMs ?? 240;
      const firstLineChars = segmentGraphemes(fitted.lines[0] ?? '');
      let lineMs = 0;
      for (const ch of firstLineChars) {
        lineMs += /^\s$/u.test(ch) ? Math.round(hStep * 0.45) : hStep;
      }
      revealSpanMs = lineMs + hFade;
    } else if (revealMode === 'typewriter' && style?.typewriterMs) {
      revealSpanMs = Math.round(style.typewriterMs / Math.max(1, fitted.lines.length));
    }
    drawTextBackdrop(
      ctx,
      style.backdrop,
      bx,
      0,
      maxW,
      bh,
      size,
      baseAlpha,
      elapsed,
      color,
      'horizontal',
      align,
      revealSpanMs,
      style.backdropColor,
      style.backdropOpacity,
      style.backdropRevealMs,
      style.backdropFeather,
      style.backdropPadding,
    );
  }

  // Complex shaping scripts (Arabic/Hebrew/Devanagari/Thai) keep intact line rendering so ligatures never break.
  const complexScript = RTL_COMPLEX_SCRIPT_RE.test(rawText);
  if (revealMode === 'glyph-fade' || (scaledSpacing !== 0 && !complexScript)) {
    const glyphStepMs = style?.glyphStepMs ?? 95;
    const glyphFadeMs = style?.glyphFadeMs ?? 240;
    const glyphDriftPx = style?.glyphDriftPx ?? 5;
    const linePauseMs = Math.round(glyphStepMs * 2.2);

    if (complexScript) {
      const x = align === 'center' ? l.width / 2 : align === 'right' ? l.width : 0;
      let cursorMs = 0;
      for (const [i, line] of fitted.lines.entries()) {
        const lineChars = Math.max(1, segmentGraphemes(line).length);
        const u = revealMode === 'glyph-fade'
          ? Math.min(1, Math.max(0, (elapsed - cursorMs) / Math.max(1, glyphFadeMs + lineChars * 25)))
          : 1;
        cursorMs += Math.round(lineChars * glyphStepMs * 0.45) + linePauseMs;
        if (u <= 0.001) continue;
        const ease = 1 - (1 - u) * (1 - u);
        ctx.save();
        ctx.globalAlpha = baseAlpha * ease;
        paintGlyph(ctx, line, x, i * lineH + (1 - ease) * glyphDriftPx, textStyle, size, snapping, color, haloColor);
        ctx.restore();
      }
      ctx.restore();
      return;
    }

    ctx.textAlign = 'left';
    let cursorMs = 0;
    const shownLimit = revealMode === 'typewriter' ? Math.ceil(graphemes.length * typewriterRatio) : Infinity;
    let emitted = 0;
    for (const [i, line] of fitted.lines.entries()) {
      const chars = segmentGraphemes(line);
      const lineW = measureTrackedWidth(ctx, chars, scaledSpacing);
      let gx = align === 'center' ? (l.width - lineW) / 2 : align === 'right' ? l.width - lineW : 0;
      const ly = i * lineH;
      for (const ch of chars) {
        const idx = emitted++;
        const w = ctx.measureText(ch).width;
        const isSpace = /^\s$/u.test(ch);
        const startAt = cursorMs;
        cursorMs += isSpace ? Math.round(glyphStepMs * 0.35) : glyphStepMs;
        if (!isSpace && idx < shownLimit) {
          let alpha = 1;
          let driftY = 0;
          if (revealMode === 'glyph-fade') {
            const u = Math.min(1, Math.max(0, (elapsed - startAt) / Math.max(1, glyphFadeMs)));
            if (u <= 0.001) { gx += w + scaledSpacing; continue; }
            const ease = 1 - (1 - u) * (1 - u);
            alpha = ease;
            driftY = (1 - ease) * glyphDriftPx;
          }
          ctx.save();
          ctx.globalAlpha = baseAlpha * alpha;
          paintGlyph(ctx, ch, gx, ly + driftY, textStyle, size, snapping, color, haloColor);
          ctx.restore();
        }
        gx += w + scaledSpacing;
      }
      cursorMs += linePauseMs;
    }
    ctx.restore();
    return;
  }

  const lines = revealMode === 'typewriter' ? revealLines(fitted.lines, Math.ceil(graphemes.length * typewriterRatio)) : fitted.lines;
  const x = align === 'center' ? l.width / 2 : align === 'right' ? l.width : 0;
  for (const [i, line] of lines.entries()) {
    paintGlyph(ctx, line, x, i * lineH, textStyle, size, snapping, color, haloColor);
  }
  ctx.restore();
}
/**
 * Shooting stars. Particle i owns a repeating slot: it waits, streaks across part of the box along the layer's
 * down-left diagonal with a fading tail, then waits again. Pure function of time (scrub-safe).
 */
function drawMeteors(ctx: CanvasRenderingContext2D, l: AnimaticLayer, t: number, snapping = 0): void {
  const p = l.particles!, seconds = Math.max(0, t - (l.startMs ?? 0)) / 1000, speed = p.speed ?? 260, size = p.size ?? 1.5;
  const travel = Math.max(40, Math.min(l.width, l.height) * 0.7), life = travel / speed;
  const dx = -0.87, dy = 0.5, cell = snapping > 0 ? 1 / snapping : 0;
  for (let i = 0; i < p.count; i++) {
    const a = random(p.seed, i * 5), b = random(p.seed, i * 5 + 1), c = random(p.seed, i * 5 + 2);
    const period = life + 0.8 + c * 3.2, phase = a * period;
    const local = (seconds + phase) % period;
    if (local > life || seconds + phase < period * 0.15 && i % 2 === 1) continue;
    const u = local / life, startX = l.width * (0.35 + 0.65 * b), startY = l.height * 0.55 * random(p.seed, i * 5 + 3);
    const hx = startX + dx * travel * u, hy = startY + dy * travel * u, tail = Math.min(travel * 0.45, 18 + speed * 0.12) * Math.min(1, u * 4);
    const fade = u < 0.15 ? u / 0.15 : u > 0.75 ? Math.max(0, (1 - u) / 0.25) : 1;
    const alpha = ctx.globalAlpha;
    if (cell > 0) {
      const steps = Math.max(1, Math.round(tail / cell));
      for (let s = 0; s <= steps; s++) {
        ctx.globalAlpha = alpha * fade * (1 - s / (steps + 1));
        ctx.fillRect(Math.round((hx - dx * s * cell) / cell) * cell, Math.round((hy - dy * s * cell) / cell) * cell, cell, cell);
      }
      ctx.globalAlpha = alpha;
      continue;
    }
    const gradient = ctx.createLinearGradient(hx, hy, hx - dx * tail, hy - dy * tail);
    gradient.addColorStop(0, withAlpha(l.color ?? '#ffffff', fade));
    gradient.addColorStop(1, withAlpha(l.color ?? '#ffffff', 0));
    ctx.save();
    ctx.strokeStyle = gradient; ctx.lineWidth = size; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(hx, hy); ctx.lineTo(hx - dx * tail, hy - dy * tail); ctx.stroke();
    ctx.globalAlpha = alpha * fade; ctx.fillStyle = '#ffffff';
    ctx.beginPath(); ctx.arc(hx, hy, size * 0.9, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
}

/**
 * Falling flakes that drift sideways and tumble: cherry petals (layer colour + a darker underside as the flake flips)
 * and paper sheets (white face, grey edge, rotating). Pure function of time; one flake per particle index.
 */
function drawFlutter(ctx: CanvasRenderingContext2D, l: AnimaticLayer, preset: 'petals' | 'paper', seconds: number, i: number,
  a: number, b: number, c: number, speed: number, size: number, snap: (v: number) => number, cell: number): void {
  const paper = preset === 'paper';
  const fall = seconds * speed * (0.55 + c * 0.9);
  const sway = Math.sin(seconds * (0.9 + c * 1.4) + a * 20) * (paper ? 26 : 18) + seconds * speed * (paper ? 0.15 : 0.55);
  const x = snap(modulo(a * l.width + sway, l.width)), y = snap(modulo(b * l.height + fall, l.height));
  const spin = seconds * (paper ? 2.2 : 3.4) * (0.6 + c) + i;
  const flip = Math.cos(spin);
  const base = ctx.fillStyle;
  const under = paper ? '#b9bec8' : '#d98aa6';
  const w = (paper ? size * 3.2 : size * 1.6) * (0.75 + c * 0.5), h = (paper ? size * 4.2 : size * 1.1) * (0.75 + c * 0.5);
  ctx.save();
  ctx.translate(x, y);
  if (cell > 0) {
    // Pixel grid: no rotation — the flip shows as width shrinking to one cell, so petals stay crisp squares.
    const cw = Math.max(cell, Math.round(Math.abs(flip) * w / cell) * cell), ch = Math.max(cell, Math.round(h / cell) * cell);
    ctx.fillStyle = flip >= 0 ? base : under;
    ctx.fillRect(-cw / 2, -ch / 2, cw, ch);
    if (paper && cw > cell) { ctx.fillStyle = under; ctx.fillRect(-cw / 2, ch / 2 - cell, cw, cell); }
  } else {
    ctx.rotate(spin * 0.5 + c * 6);
    ctx.scale(Math.max(0.15, Math.abs(flip)), 1);
    ctx.fillStyle = flip >= 0 ? base : under;
    if (paper) {
      ctx.fillRect(-w / 2, -h / 2, w, h);
      ctx.fillStyle = under; ctx.fillRect(-w / 2, h / 2 - Math.max(1, h * 0.12), w, Math.max(1, h * 0.12));
      ctx.fillStyle = '#9aa1ad'; for (let r = 1; r <= 3; r += 1) ctx.fillRect(-w / 2 + w * 0.15, -h / 2 + h * r / 4.5, w * 0.6, Math.max(0.5, h * 0.05));
    } else {
      ctx.beginPath(); ctx.ellipse(0, 0, w, h, 0, 0, Math.PI * 2); ctx.fill();
    }
  }
  ctx.restore();
  ctx.fillStyle = base;
}

function drawParticles(ctx: CanvasRenderingContext2D, l: AnimaticLayer, t: number, snapping = 0): void {
  if (l.particles!.preset === 'meteors') { drawMeteors(ctx, l, t, snapping); return; }
  const p = l.particles!, seconds = (t - (l.startMs ?? 0)) / 1000, speed = p.speed ?? (p.preset === 'rain' ? 500 : p.preset === 'paper' ? 46 : p.preset === 'petals' ? 28 : 35), size = p.size ?? 2;
  const snap = (v: number) => snapping > 0 ? Math.round(v * snapping) / snapping : v;
  const cell = snapping > 0 ? 1 / snapping : 0;
  for (let i = 0; i < p.count; i++) {
    const a = random(p.seed, i * 3), b = random(p.seed, i * 3 + 1), c = random(p.seed, i * 3 + 2);
    if (p.preset === 'petals' || p.preset === 'paper') { drawFlutter(ctx, l, p.preset, seconds, i, a, b, c, speed, size, snap, cell); continue; }
    const upward = p.preset === 'sparks' || p.preset === 'dust';
    const x = snap(modulo(a * l.width + Math.sin(seconds * 0.8 + c * 9) * (p.preset === 'snow' ? 20 : 4), l.width));
    const y = snap(p.preset === 'stars' ? b * l.height : modulo(b * l.height + seconds * speed * (0.5 + c) * (upward ? -1 : 1), l.height));
    ctx.globalAlpha *= 1;
    if (cell > 0) { ctx.fillRect(x, y, cell, p.preset === 'rain' ? cell * 3 : cell); continue; }
    ctx.beginPath();
    if (p.preset === 'rain') { ctx.moveTo(x, y); ctx.lineTo(x - size * 2, y + size * 8); ctx.lineWidth = size; ctx.stroke(); }
    else { ctx.arc(x, y, size * (0.6 + c), 0, Math.PI * 2); ctx.fill(); }
  }
}

/** The beam's local silhouette: a trapezoid that narrows toward the far end. Dust and soft edges are clipped by it. */
function beamExtent(lx: number, ly: number, width: number, height: number, spread: number): number {
  const inset = spread / 2 * width, left = inset * (1 - Math.max(0, Math.min(1, ly / height)));
  if (lx < left || lx > width - left) return -1;
  return Math.min(lx - left, width - left - lx);
}
/**
 * 빛기둥 몸통은 (레이어, 세기 단계) 마다 한 번만 칸 단위로 그려 두고 프레임마다 통째로 붙인다.
 * 예전에는 매 프레임 1×1 칸마다 fillRect 와 색 문자열을 새로 만들어(폴른 스타 타이틀 컷 한 프레임에 ~16,000회)
 * 컷 하나가 초당 2~3프레임으로 떨어졌다(2026-11-05 실측).
 */
const SHAFT_INTENSITY_STEPS = 8;
/**
 * 레이어마다 남겨 두는 몸통 수(최근에 쓴 순). 몸통은 칸 해상도(1/cell 배율, 대개 120×70 안팎)라 한 장이 수십 KB 다.
 * 맥동하는 기둥은 모든 단계를 돌므로 단계 수보다 작으면 매번 놓쳐 오히려 느려진다 — 단계 전부를 담는다.
 * 단계는 1/8 로 거칠게 두고(디더 무늬), 그 사이 밝기는 붙일 때 globalAlpha 로 맞춘다 — 1/64 단계일 때는 맥동이 단계 30여 개를
 * 처음 지날 때마다 몸통을 새로 그려 타이틀 컷이 초당 캔버스 30여 장을 만들었다(2026-11-05 폴른 스타 실측).
 */
const SHAFT_BODY_CACHE = SHAFT_INTENSITY_STEPS * 2 + 1; // 맥동은 세기 1 을 넘는다(1 + amount).
const shaftBodies = new WeakMap<AnimaticLayer, Map<string, HTMLCanvasElement>>();
function shaftBody(l: AnimaticLayer, intensity: number, cell: number, column: number, snapping: number): HTMLCanvasElement | null {
  const level = Math.max(1, Math.ceil(intensity * SHAFT_INTENSITY_STEPS - 1e-6)), key = `${level}:${cell}:${column}:${snapping}`;
  let bodies = shaftBodies.get(l);
  if (!bodies) shaftBodies.set(l, (bodies = new Map()));
  const hit = bodies.get(key);
  if (hit) { bodies.delete(key); bodies.set(key, hit); return hit; }
  const scale = 1 / cell, width = Math.max(1, Math.ceil(l.width * scale)), height = Math.max(1, Math.ceil(l.height * scale));
  const canvas = document.createElement('canvas'); canvas.width = width; canvas.height = height;
  const body = canvas.getContext('2d'); if (!body) return null;
  body.scale(scale, scale);
  drawShaftCells(body, l, level / SHAFT_INTENSITY_STEPS, cell, column, snapping);
  if (bodies.size >= SHAFT_BODY_CACHE) bodies.delete(bodies.keys().next().value as string);
  bodies.set(key, canvas);
  return canvas;
}
/**
 * 도트 격자 무대의 빛기둥·빛 칸 무늬를 (레이어, 세기 1/32 단계) 마다 한 번 칸 해상도로 그려 두고 붙인다.
 * 예전에는 매 프레임 칸마다 fillRect(수천 번)를 해서 격자 샷 한 프레임이 15~29ms 걸렸다(2026-11-29 폴른 스타 격자 실측).
 */
const GRID_CELL_STEPS = 32, GRID_CELL_CACHE = GRID_CELL_STEPS * 2 + 2;
const gridCellBodies = new WeakMap<AnimaticLayer, Map<string, HTMLCanvasElement>>();
function gridCellBody(l: AnimaticLayer, key: string, cell: number, width: number, height: number, paint: (ctx: CanvasRenderingContext2D) => void): HTMLCanvasElement | null {
  let bodies = gridCellBodies.get(l);
  if (!bodies) gridCellBodies.set(l, (bodies = new Map()));
  const hit = bodies.get(key);
  if (hit) { bodies.delete(key); bodies.set(key, hit); return hit; }
  if (typeof document === 'undefined') return null;
  const scale = 1 / cell, canvas = document.createElement('canvas');
  canvas.width = Math.max(1, Math.ceil(width * scale)); canvas.height = Math.max(1, Math.ceil(height * scale));
  const body = canvas.getContext('2d'); if (!body) return null;
  body.scale(scale, scale);
  paint(body);
  if (bodies.size >= GRID_CELL_CACHE) bodies.delete(bodies.keys().next().value as string);
  bodies.set(key, canvas);
  return canvas;
}
const gridStep = (intensity: number) => Math.round(intensity * GRID_CELL_STEPS) / GRID_CELL_STEPS;
const blitCells = (ctx: CanvasRenderingContext2D, body: HTMLCanvasElement, cell: number) => {
  const smoothing = ctx.imageSmoothingEnabled; ctx.imageSmoothingEnabled = false;
  ctx.drawImage(body, 0, 0, body.width * cell, body.height * cell);
  ctx.imageSmoothingEnabled = smoothing;
};
function drawShaftCells(ctx: CanvasRenderingContext2D, l: AnimaticLayer, intensity: number, cell: number, column: number, snapping: number): void {
  const shaft = l.shaft ?? {}, width = l.width, height = l.height, spread = shaft.spread ?? 0.6, softness = shaft.softness ?? 0.7;
  const color = l.color ?? '#ffffff';
  const fills = new Map<number, string>();
  const fill = (alpha: number): string => { const k = Math.round(alpha * 1000); let s = fills.get(k); if (!s) fills.set(k, (s = withAlpha(color, alpha))); return s; };
  for (let lx = 0; lx < width; lx += column) {
    for (let ly = 0; ly < height; ly += cell) {
      const depth = beamExtent(lx + column / 2, ly + cell / 2, width, height, spread);
      if (depth < 0) continue;
      const vertical = 1 - 0.85 * (ly / height);
      const edge = softness > 0 ? Math.min(1, depth / Math.max(0.5, softness * width * 0.18)) : 1;
      const alpha = intensity * vertical * edge * 0.85;
      if (alpha <= 0.02) continue;
      if (alpha < 0.62 && !dithered(alpha, lx / cell, ly / cell)) continue;
      ctx.fillStyle = fill(snapping > 0 ? (alpha >= 0.45 ? 0.94 : 0.72) : Math.min(1, alpha * 1.5));
      ctx.fillRect(lx, ly, column, cell);
    }
  }
}
function drawShaft(ctx: CanvasRenderingContext2D, l: AnimaticLayer, t: number, reduced: boolean, snapping = 0): void {
  const shaft = l.shaft ?? {}, width = l.width, height = l.height, spread = shaft.spread ?? 0.6;
  const color = l.color ?? '#ffffff', intensity = animaticPulseValue(shaft.pulse, t, l.startMs ?? 0);
  // One drawn cell is one grid pixel in pixelGrid mode, otherwise one stage pixel.
  const cell = snapping > 0 ? 1 / snapping : 1;
  const column = Math.max(cell, Math.round(width / 120 / cell) * cell);
  // 도트 격자(pixelGrid) 무대는 칸이 팔레트 양자화와 얽혀 예전 그림과 같아야 하므로 칸마다 그린다(격자는 칸 수가 1/4 이라 싼다).
  const body = snapping > 0 || intensity <= 0 ? null : shaftBody(l, intensity, cell, column, snapping);
  if (body) {
    const smoothing = ctx.imageSmoothingEnabled, alpha = ctx.globalAlpha; ctx.imageSmoothingEnabled = false;
    // 몸통은 위 단계(level/8 ≥ intensity)로 그려 두었으니 실제 세기만큼 흐리게 붙인다.
    const level = Math.max(1, Math.ceil(intensity * SHAFT_INTENSITY_STEPS - 1e-6)) / SHAFT_INTENSITY_STEPS;
    ctx.globalAlpha = alpha * Math.min(1, intensity / level);
    ctx.drawImage(body, 0, 0, body.width * cell, body.height * cell);
    ctx.globalAlpha = alpha; ctx.imageSmoothingEnabled = smoothing;
  } else if (snapping > 0 && intensity > 0) {
    const q = gridStep(intensity);
    const cells = gridCellBody(l, `shaft:${q}:${cell}:${column}:${snapping}`, cell, width, height, (b) => drawShaftCells(b, l, q, cell, column, snapping));
    if (cells) blitCells(ctx, cells, cell); else drawShaftCells(ctx, l, intensity, cell, column, snapping);
  } else drawShaftCells(ctx, l, intensity, cell, column, snapping);
  if (!shaft.dust) return;
  const dust = shaft.dust, seconds = (reduced ? 0 : t - (l.startMs ?? 0)) / 1000;
  const size = Math.max(cell, Math.round((dust.size ?? 1) / cell) * cell);
  for (let i = 0; i < dust.count; i += 1) {
    const seedA = random(dust.seed, i * 4), seedB = random(dust.seed, i * 4 + 1), seedC = random(dust.seed, i * 4 + 2), seedD = random(dust.seed, i * 4 + 3);
    const ly = Math.floor(modulo(seedB * height + seconds * (dust.speed ?? 20) * (0.4 + seedD), height) / cell) * cell;
    const lx = Math.floor(modulo(seedA * width + Math.sin(seconds * 0.6 + seedC * 7) * width * 0.06, width) / cell) * cell;
    // One drawn cell per beam cell whose centre is comfortably inside the silhouette: the inset keeps the
    // antialiased footprint of a rotated cell from spilling past the mask edge.
    for (let oy = 0; oy < size; oy += cell) for (let ox = 0; ox < size; ox += cell) {
      if (beamExtent(lx + ox + cell / 2, ly + oy + cell / 2, width, height, spread) < 0.75) continue;
      ctx.fillStyle = withAlpha(color, snapping > 0 ? 0.92 : Math.min(1, intensity * (0.35 + seedC * 0.65)));
      ctx.fillRect(lx + ox, ly + oy, cell, cell);
    }
  }
}
function drawGlow(ctx: CanvasRenderingContext2D, l: AnimaticLayer, t: number): void {
  const glow = l.glow ?? {}, width = l.width, height = l.height, intensity = animaticPulseValue(glow.pulse, t, l.startMs ?? 0);
  const cx = width / 2, cy = height / 2, radius = Math.min(width, height) / 2, inner = Math.max(0.02, glow.inner ?? 0.2);
  const gradient = ctx.createRadialGradient(cx, cy, 0, cx, cy, radius);
  const color = l.color ?? '#ffffff';
  gradient.addColorStop(0, withAlpha(color, Math.min(1, intensity)));
  gradient.addColorStop(inner, withAlpha(color, Math.min(1, intensity * 0.6)));
  gradient.addColorStop(1, withAlpha(color, 0));
  ctx.save(); ctx.beginPath(); ctx.ellipse(cx, cy, width / 2, height / 2, 0, 0, Math.PI * 2); ctx.clip();
  ctx.fillStyle = gradient; ctx.fillRect(0, 0, width, height); ctx.restore();
}
/** Grid mode: the halo is an ordered dithered cell field, like the reference's crystal glow — no soft gradient pixels. */
function drawGlowPixel(ctx: CanvasRenderingContext2D, l: AnimaticLayer, t: number, snapping: number): void {
  const intensity = gridStep(animaticPulseValue(l.glow?.pulse, t, l.startMs ?? 0)), cell = 1 / snapping;
  if (intensity <= 0) return;
  const cells = gridCellBody(l, `glow:${intensity}:${snapping}`, cell, Math.round(l.width), Math.round(l.height), (b) => drawGlowPixelCells(b, l, intensity, snapping));
  if (cells) blitCells(ctx, cells, cell); else drawGlowPixelCells(ctx, l, intensity, snapping);
}
function drawGlowPixelCells(ctx: CanvasRenderingContext2D, l: AnimaticLayer, intensity: number, snapping: number): void {
  const glow = l.glow ?? {}, width = Math.round(l.width), height = Math.round(l.height);
  const cx = width / 2, cy = height / 2, radius = Math.max(1, Math.min(width, height) / 2), inner = Math.max(0.02, glow.inner ?? 0.2), color = l.color ?? '#ffffff';
  const cell = 1 / snapping;
  for (let ly = 0; ly < height; ly += cell) {
    for (let lx = 0; lx < width; lx += cell) {
      const distance = Math.hypot(lx + cell / 2 - cx, ly + cell / 2 - cy) / radius;
      if (distance > 1) continue;
      const falloff = distance <= inner ? 1 : 1 - (distance - inner) / (1 - inner);
      const alpha = intensity * falloff * falloff;
      if (alpha <= 0.04 || !dithered(alpha, lx / cell, ly / cell)) continue;
      ctx.fillStyle = withAlpha(color, snapping > 0 ? (alpha >= 0.4 ? 0.92 : 0.68) : Math.min(1, alpha * 1.4));
      ctx.fillRect(lx, ly, cell, cell);
    }
  }
}

const EMOTE_GLYPHS: Record<string, string[]> = {
  exclaim: ['..###..', '..###..', '..###..', '..###..', '..###..', '.......', '..###..'],
  question: ['.#####.', '##...##', '.....##', '...###.', '...##..', '.......', '...##..'],
  ellipsis: ['.......', '.......', '.......', '.......', '#..#..#'],
  heart: ['.##.##.', '#######', '#######', '.#####.', '..###..', '...#...'],
  sweat: ['...#...', '..###..', '.#####.', '#######', '.#####.', '..###..'],
};
const EMOTE_GLYPHS_MINI: Record<string, string[]> = {
  exclaim: ['.#.', '.#.', '.#.', '...', '.#.'],
  question: ['###', '..#', '.##', '...', '.#.'],
  ellipsis: ['.....', '.....', '#.#.#'],
  heart: ['#.#.#', '#####', '.###.', '..#..'],
  sweat: ['..#..', '.###.', '#####', '.###.'],
};
function drawEmote(ctx: CanvasRenderingContext2D, l: AnimaticLayer, t: number, snapping = 0): void {
  const emote = l.emote!, popMs = emote.popMs ?? 180, outMs = emote.outMs ?? 180;
  const start = l.startMs ?? 0, end = l.endMs ?? start;
  const age = t - start, remaining = end - t;
  let scale = 1;
  if (age < popMs) scale = Math.min(1, age / Math.max(1, popMs));
  if (remaining < outMs) scale = Math.min(scale, Math.max(0, remaining / Math.max(1, outMs)));
  if (scale <= 0) return;
  const cell = snapping > 0 ? 1 / snapping : 1;
  const isMini = l.width <= 14 * cell || l.height <= 16 * cell;
  const glyph = (isMini ? EMOTE_GLYPHS_MINI : EMOTE_GLYPHS)[emote.preset]!, columns = glyph[0]!.length;
  const quantize = (value: number) => Math.max(cell, Math.round(value / cell) * cell);
  const maxUnit = snapping > 0 ? (isMini ? cell : 2 * cell) : 8;
  const unit = quantize(Math.max(cell, Math.min(maxUnit, Math.floor(Math.min(l.width / (columns + 2), l.height / (glyph.length + 3))))));
  const gridWidth = columns * unit, gridHeight = glyph.length * unit;
  const bubbleWidth = gridWidth + unit * 3, bubbleHeight = gridHeight + unit * 3;
  const bw = quantize(Math.min(l.width, bubbleWidth) * scale), bh = quantize(Math.min(l.height - (emote.tail !== 'none' ? 2 * unit : 0), bubbleHeight) * scale);
  const originX = Math.round((l.width - bw) / 2 / cell) * cell, originY = 0;
  const ink = emote.preset === 'heart' || emote.preset === 'exclaim' ? '#c83848' : emote.preset === 'question' ? '#3858a8' : '#242a35', border = '#20242c';
  ctx.fillStyle = border; ctx.fillRect(originX, originY, bw, bh);
  if (bw > 2 * cell && bh > 2 * cell) { ctx.fillStyle = '#f4f2f8'; ctx.fillRect(originX + cell, originY + cell, bw - 2 * cell, bh - 2 * cell); }
  const dot = quantize(unit * scale);
  const padX = Math.max(cell, quantize((bw - columns * dot) / 2)), padY = Math.max(cell, quantize((bh - glyph.length * dot) / 2));
  for (const [row, line] of glyph.entries()) {
    for (let column = 0; column < line.length; column += 1) {
      if (line[column] !== '#') continue;
      ctx.fillStyle = ink;
      ctx.fillRect(quantize(originX + padX + column * dot), quantize(originY + padY + row * dot), dot, dot);
    }
  }
  if (emote.tail !== 'none' && scale > 0.5) {
    const tailX = Math.round(l.width / 2 / cell) * cell;
    const tailY = originY + bh;
    ctx.fillStyle = border;
    ctx.fillRect(tailX - cell, tailY, 3 * cell, cell);
    ctx.fillRect(tailX, tailY + cell, cell, cell);
    ctx.fillStyle = '#f4f2f8';
    ctx.fillRect(tailX, tailY - cell, cell, 2 * cell);
  }
}
function drawCaption(ctx: CanvasRenderingContext2D, a: OpeningAnimatic, l: AnimaticLayer, t: number, durationMs: number | undefined, snapping = 0): void {
  const caption = l.caption!;
  let active: { index: number; cue: (typeof caption.cues)[number] } | undefined;
  for (const [index, cue] of caption.cues.entries()) if (t >= cue.atMs) active = { index, cue };
  if (!active) return;
  const cue = active.cue, next = caption.cues[active.index + 1];
  // 본문 없이 화자 이름표('레오:')만 남은 빈 자막 큐는 화면에 띄우지 않는다(JRPG R6 01 P1).
  if (!cue.text.trim() || /^[^:：]{1,16}[:：]\s*$/u.test(cue.text.trim())) return;
  // A cue holds until the next cue replaces it; only the last cue fades, ending at the layer/shot end.
  const cueEnd = next ? next.atMs : l.endMs ?? durationMs ?? cue.atMs + (caption.fadeOutMs ?? 300);
  const fadeOutMs = next ? 0 : Math.min(caption.fadeOutMs ?? 300, Math.max(0, cueEnd - cue.atMs));
  const alpha = fadeOutMs > 0 ? Math.min(1, Math.max(0, (cueEnd - t) / fadeOutMs)) : 1;
  if (alpha <= 0) return;
  const baseSize = gridTextSize(l.typography?.fontSize ?? 12, snapping), typewriterMs = cue.typewriterMs ?? l.typography?.typewriterMs ?? 0;
  const reveal = typewriterMs > 0 ? Math.min(1, Math.max(0, (t - cue.atMs) / typewriterMs)) : 1;
  const characters = Array.from(cue.text), shownCount = Math.ceil(characters.length * reveal);
  if (shownCount <= 0) return;
  const bar = a.letterbox ?? 0, safeArea = caption.safeArea ?? 0.03;
  const align = l.typography?.align ?? 'center';
  const fontOf = (px: number) => `${l.typography?.weight ?? 600} ${px}px ${ANIMATIC_FONT_FAMILY}`;
  ctx.save();
  ctx.globalAlpha *= alpha;
  // 좌우 4% 여백 안에서 접고, 띠(letterbox) 높이에 두 줄까지 들어가도록 줄인다. 최소 크기에서도 띠를 넘으면 띠 위로 세 줄까지 올리고
  // 그래도 남으면 «…» 로 맺는다 — 예전에는 한 번만 0.9배로 줄이고 가운데 공백에서 둘로 쪼개, 긴 자막이 화면 양끝에 붙고 띠를 넘었다(VQA #5).
  const maxW = Math.max(40, a.width * 0.92);
  const minSize = Math.max(snapping > 0 ? 9 / snapping : 10, baseSize * 0.72);
  const lineFactor = 1.22;
  const barH = a.height * bar;
  let fitted = fitTextLines(ctx, cue.text, fontOf, baseSize, minSize, maxW, bar > 0 ? Math.max(barH - 2, baseSize) : a.height * 0.3, lineFactor, 2);
  if (fitted.truncated || (bar > 0 && fitted.size + (fitted.lines.length - 1) * fitted.size * lineFactor > barH)) {
    fitted = fitTextLines(ctx, cue.text, fontOf, minSize, minSize, maxW, minSize * (1 + 2 * lineFactor), lineFactor, 3);
  }
  const size = fitted.size;
  ctx.font = fontOf(size);
  ctx.textAlign = align; ctx.textBaseline = 'top';
  let cueColor = cue.color ?? l.color ?? '#ffffff';
  const parsedCue = parseCssColor(cueColor);
  if (parsedCue && parsedCue[3] === 1) {
    const [cr, cg, cb] = parsedCue;
    const lum = 0.2126 * cr + 0.7152 * cg + 0.0722 * cb;
    if (lum < 130) {
      const boost = (150 - lum) / 255;
      const nr = Math.min(255, Math.round(cr + (255 - cr) * Math.min(0.8, boost + 0.28)));
      const ng = Math.min(255, Math.round(cg + (242 - cg) * Math.min(0.7, boost + 0.22)));
      const nb = Math.min(255, Math.round(cb + (242 - cb) * Math.min(0.7, boost + 0.22)));
      cueColor = `#${nr.toString(16).padStart(2, '0')}${ng.toString(16).padStart(2, '0')}${nb.toString(16).padStart(2, '0')}`;
    }
  }
  ctx.fillStyle = cueColor;
  const paintLine = (line: string, lx: number, ly: number) => {
    if (snapping === 0) ctx.strokeText(line, lx, ly, maxW);
    ctx.fillText(line, lx, ly, maxW);
  };
  if (snapping > 0) {
    ctx.shadowColor = 'rgba(0,0,0,0.92)'; ctx.shadowBlur = 0; ctx.shadowOffsetX = 1; ctx.shadowOffsetY = 1;
  } else {
    ctx.lineJoin = 'round';
    ctx.strokeStyle = 'rgba(0,0,0,0.85)';
    ctx.lineWidth = Math.max(1.2, size * 0.12);
    ctx.shadowColor = 'rgba(0,0,0,0.82)'; ctx.shadowBlur = 2.5; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 1;
  }
  const margin = (a.width - maxW) / 2;
  const x = align === 'center' ? a.width / 2 : align === 'right' ? a.width - margin : margin;
  const lineH = Math.round(size * lineFactor);
  const totalH = size + (fitted.lines.length - 1) * lineH;
  const y0 = bar > 0
    ? totalH <= barH ? a.height * (1 - bar) + Math.max(0, (barH - totalH) / 2) : a.height - Math.max(1, barH * 0.12) - totalH
    : a.height * (1 - safeArea) - totalH;
  for (const [i, line] of revealLines(fitted.lines, shownCount).entries()) paintLine(line, x, y0 + i * lineH);
  ctx.restore();
}

/** Region loops rewrite only their window: the rest of the source rect stays as authored. */
function drawRegionLoop(ctx: CanvasRenderingContext2D, l: AnimaticLayer, image: CanvasImageSource & { naturalWidth?: number; width: number; height: number }, region: AnimaticRegionLoop, source: { x: number; y: number; width: number; height: number }, at: number, snapping = 0): void {
  const tickMs = region.tickMs ?? 16, every = region.everyTicks ?? 1;
  const step = Math.floor(Math.max(0, at - (l.startMs ?? 0)) / Math.max(1, tickMs * every));
  const patch = scratchCanvas(`region:${l.id}`, region.width, region.height, region.mode === 'palette-cycle');
  const p = patch.getContext('2d', region.mode === 'palette-cycle' ? { willReadFrequently: true } : undefined)!;
  const sx = source.x + region.x, sy = source.y + region.y;
  if (region.mode === 'strip') {
    const frames = region.frames!, index = Math.floor(Math.max(0, at - (l.startMs ?? 0)) * frames.fps / 1000) % frames.count;
    p.drawImage(image, source.x + index * frames.frameWidth, source.y, region.width, region.height, 0, 0, region.width, region.height);
  } else if (region.mode === 'palette-cycle') {
    p.drawImage(image, sx, sy, region.width, region.height, 0, 0, region.width, region.height);
    try {
      const data = p.getImageData(0, 0, region.width, region.height), colors = (region.colors ?? []).map(color => parseCssColor(color) ?? [0, 0, 0, 1]);
      const shift = colors.length ? step % colors.length : 0;
      for (let i = 0; i < data.data.length; i += 4) {
        const from = colors.findIndex(color => Math.abs(color[0]! - data.data[i]!) <= 8 && Math.abs(color[1]! - data.data[i + 1]!) <= 8 && Math.abs(color[2]! - data.data[i + 2]!) <= 8);
        if (from < 0) continue;
        const to = colors[(from + shift) % colors.length]!;
        data.data[i] = to[0]!; data.data[i + 1] = to[1]!; data.data[i + 2] = to[2]!;
      }
      p.putImageData(data, 0, 0);
    } catch { p.drawImage(image, sx, sy, region.width, region.height, 0, 0, region.width, region.height); }
  } else {
    const wrap = region.wrap !== false, distance = (region.pixels ?? 1) * step;
    const isFullWidthHorizon = region.width >= source.width * 0.7 && region.height >= source.height * 0.65;
    if (isFullWidthHorizon && region.mode === 'scroll-x') {
      // Keep full-scene architecture locked 1:1 so background pixels never boil; scroll only the upper sky band (top 22%).
      p.drawImage(image, sx, sy, region.width, region.height, 0, 0, region.width, region.height);
      const skyH = Math.max(8, Math.round(region.height * 0.22));
      const offset = Math.round(modulo(distance, region.width));
      p.save(); p.beginPath(); p.rect(0, 0, region.width, skyH); p.clip();
      if (offset < region.width) {
        p.drawImage(image, sx + offset, sy, region.width - offset, skyH, 0, 0, region.width - offset, skyH);
        if (wrap && offset > 0) p.drawImage(image, sx, sy, offset, skyH, region.width - offset, 0, offset, skyH);
      }
      p.restore();
    } else if (isFullWidthHorizon && region.mode === 'scroll-y') {
      // Keep full-scene architecture locked 1:1; scroll only the top sky band horizontally by 1px steps instead of scaling the whole scene.
      p.drawImage(image, sx, sy, region.width, region.height, 0, 0, region.width, region.height);
      const skyH = Math.max(8, Math.round(region.height * 0.22));
      const offset = Math.round(modulo(distance, region.width));
      p.save(); p.beginPath(); p.rect(0, 0, region.width, skyH); p.clip();
      if (offset < region.width) {
        p.drawImage(image, sx + offset, sy, region.width - offset, skyH, 0, 0, region.width - offset, skyH);
        if (wrap && offset > 0) p.drawImage(image, sx, sy, offset, skyH, region.width - offset, 0, offset, skyH);
      }
      p.restore();
    } else {
      const offset = wrap ? modulo(distance, region.mode === 'scroll-x' ? region.width : region.height) : distance;
      if (region.mode === 'scroll-x') {
        p.save(); p.beginPath(); p.rect(0, 0, region.width, region.height); p.clip();
        if (offset < region.width) {
          p.drawImage(image, sx + offset, sy, region.width - offset, region.height, 0, 0, region.width - offset, region.height);
          if (wrap) p.drawImage(image, sx, sy, offset, region.height, region.width - offset, 0, offset, region.height);
        }
        p.restore();
      } else {
        p.save(); p.beginPath(); p.rect(0, 0, region.width, region.height); p.clip();
        if (offset < region.height) {
          p.drawImage(image, sx, sy + offset, region.width, region.height - offset, 0, 0, region.width, region.height - offset);
          if (wrap) p.drawImage(image, sx, sy, region.width, offset, 0, region.height - offset, region.width, offset);
        }
        p.restore();
      }
    }
  }
  const scaleX = l.width / source.width, scaleY = l.height / source.height;
  const dest = snapping > 0
    ? { x: Math.round(region.x * scaleX * snapping) / snapping, y: Math.round(region.y * scaleY * snapping) / snapping }
    : { x: region.x * scaleX, y: region.y * scaleY };
  ctx.drawImage(patch, 0, 0, region.width, region.height, dest.x, dest.y, region.width * scaleX, region.height * scaleY);
}

/** Stride-matched walk: the pose advances with travelled distance, so the feet never slide. */
function walkFrame(l: AnimaticLayer, at: number): number {
  const walk = l.walk!, count = l.sheet?.count ?? 1;
  if (walk.holdFrame !== undefined && at <= (l.startMs ?? 0)) return walk.holdFrame;
  const dx = sampleAnimaticTrack(l.keys?.x, at, l.x) - sampleAnimaticTrack(l.keys?.x, l.startMs ?? 0, l.x);
  const dy = sampleAnimaticTrack(l.keys?.y, at, l.y) - sampleAnimaticTrack(l.keys?.y, l.startMs ?? 0, l.y);
  const travelled = (Math.abs(dx) >= Math.abs(dy) ? dx * Math.abs(l.scaleX ?? 1) : dy * Math.abs(l.scaleY ?? 1));
  const step = Math.floor(travelled / walk.stride) + Math.round((walk.phase ?? 0) * walk.frames.length);
  const frames = walk.frames.filter(frame => frame < count);
  if (!frames.length) return 0;
  return frames[modulo(step, frames.length)]!;
}

/** Layers that compose after the letterbox board: the bar caption is part of the frame, not the picture. */
const overlayLayer = (l: AnimaticLayer) => l.kind === 'caption';
/** Fixed 4×4×4 family palette: every pixel-grid frame has at most 64 opaque RGB colours. */
type PixelRgb = readonly [number, number, number];
type PixelGridPaletteCache = { readonly palette: readonly PixelRgb[]; readonly lut: Uint8Array; readonly packed: Uint32Array };
const LITTLE_ENDIAN = new Uint8Array(new Uint32Array([1]).buffer)[0] === 1;
const gridPalettes = new WeakMap<OpeningAnimatic, PixelGridPaletteCache>();

/** 5-bit RGB(32×32×32 = 32,768) 룩업 테이블 — 픽셀마다 64색 선형 스캔(369만 회/프레임)을 O(1) 조회로 바꾼다. */
function buildPixelGridLut(palette: readonly PixelRgb[]): Uint8Array {
  const lut = new Uint8Array(32_768);
  const count = palette.length;
  for (let r5 = 0; r5 < 32; r5 += 1) {
    const r = (r5 << 3) | (r5 >> 2);
    for (let g5 = 0; g5 < 32; g5 += 1) {
      const g = (g5 << 3) | (g5 >> 2);
      for (let b5 = 0; b5 < 32; b5 += 1) {
        const b = (b5 << 3) | (b5 >> 2);
        const inputGreenish = g > Math.max(r, b) + 12;
        let bestIdx = 0;
        let distance = Infinity;
        for (let idx = 0; idx < count; idx += 1) {
          const color = palette[idx]!;
          const greenPenalty = !inputGreenish && color[1] > color[0] + 28 && color[1] > color[2] + 28 ? 18000 : 0;
          const dr = color[0] - r, dg = color[1] - g, db = color[2] - b;
          const d = dr * dr + dg * dg + db * db + greenPenalty;
          if (d < distance) { distance = d; bestIdx = idx; if (d === 0) break; }
        }
        lut[(r5 << 10) | (g5 << 5) | b5] = bestIdx;
      }
    }
  }
  return lut;
}

/**
 * 표본 화소를 중앙값 분할(median cut)로 n 색으로 줄인다. 예전에는 «정확히 같은 RGB» 의 개수 상위 44 개를 골라서,
 * 띠·배경의 순검정처럼 한 색으로 칠한 넓은 면이 자리를 다 먹고, 미세하게 다른 색이 수만 개 퍼진 어두운 성운·그라데이션은
 * 한 자리도 못 받아 새까만 덩어리로 눌렸다(VQA #4). 상자를 «화소 수 × 가장 긴 채널 폭» 이 큰 것부터 갈라 넓게 퍼진 색 무리가 여러 색을 얻는다.
 */
export function medianCutPalette(samples: readonly Uint8ClampedArray[], n: number): PixelRgb[] {
  let total = 0;
  for (const data of samples) total += data.length >> 2;
  const stride = Math.max(1, Math.floor(total / 120_000));
  const pixels: number[] = [];
  let seen = 0;
  for (const data of samples) {
    for (let i = 0; i < data.length; i += 4, seen += 1) {
      if (seen % stride !== 0 || data[i + 3] === 0) continue;
      pixels.push((data[i]! << 16) | (data[i + 1]! << 8) | data[i + 2]!);
    }
  }
  if (!pixels.length) return [];
  type Box = { start: number; end: number; channel: number; range: number };
  const measure = (start: number, end: number): Box => {
    let r0 = 255, r1 = 0, g0 = 255, g1 = 0, b0 = 255, b1 = 0;
    for (let i = start; i < end; i += 1) {
      const v = pixels[i]!, r = (v >> 16) & 255, g = (v >> 8) & 255, b = v & 255;
      if (r < r0) r0 = r; if (r > r1) r1 = r; if (g < g0) g0 = g; if (g > g1) g1 = g; if (b < b0) b0 = b; if (b > b1) b1 = b;
    }
    const ranges = [r1 - r0, g1 - g0, b1 - b0];
    const channel = ranges[1]! >= ranges[0]! && ranges[1]! >= ranges[2]! ? 1 : ranges[0]! >= ranges[2]! ? 0 : 2;
    return { start, end, channel, range: ranges[channel]! };
  };
  const boxes: Box[] = [measure(0, pixels.length)];
  while (boxes.length < n) {
    let best = -1, score = 0;
    for (const [index, box] of boxes.entries()) {
      const value = box.range * Math.sqrt(box.end - box.start);
      if (box.end - box.start > 1 && box.range > 0 && value > score) { score = value; best = index; }
    }
    if (best < 0) break;
    const box = boxes[best]!, shift = (2 - box.channel) * 8;
    const slice = pixels.slice(box.start, box.end).sort((x, y) => ((x >> shift) & 255) - ((y >> shift) & 255));
    for (let i = 0; i < slice.length; i += 1) pixels[box.start + i] = slice[i]!;
    const mid = box.start + (slice.length >> 1);
    boxes.splice(best, 1, measure(box.start, mid), measure(mid, box.end));
  }
  return boxes.map((box) => {
    let r = 0, g = 0, b = 0;
    for (let i = box.start; i < box.end; i += 1) { const v = pixels[i]!; r += (v >> 16) & 255; g += (v >> 8) & 255; b += v & 255; }
    const count = Math.max(1, box.end - box.start);
    return [Math.round(r / count), Math.round(g / count), Math.round(b / count)] as const;
  });
}

/** 샷 전체에서 고른 몇 장면의 색을 모아 64색 팔레트를 만든다(예전에는 전환 직후 한 장면만 봐서 뒤에 나오는 불덩이·빛·제목 색이 엉뚱한 색으로 눌렸다). */
function buildGridPalette(samples: readonly Uint8ClampedArray[], composition: OpeningAnimatic): PixelGridPaletteCache {
  const fixed: PixelRgb[] = medianCutPalette(samples, 44);
  for (const layer of composition.layers) {
    const parsed = layer.color ? parseCssColor(layer.color) : null;
    if (parsed) {
      fixed.push([parsed[0], parsed[1], parsed[2]], [Math.round(parsed[0] * 0.68), Math.round(parsed[1] * 0.68), Math.round(parsed[2] * 0.68)]);
    }
  }
  for (let r = 0; r < 2; r += 1) for (let g = 0; g < 2; g += 1) for (let b = 0; b < 4; b += 1) fixed.push([r * 255, g * 255, b * 85] as const);
  fixed.splice(-3, 3, [192, 80, 80], [80, 192, 80], [80, 80, 192]);
  const palette = fixed.slice(0, 64);
  const lut = buildPixelGridLut(palette);
  // 화소 하나를 32비트로 한 번에 바꾸는 표(알파는 원본 유지) — 바이트 셋을 따로 쓰던 것보다 빠르다.
  const packed = new Uint32Array(lut.length);
  for (let k = 0; k < lut.length; k += 1) {
    const [r, g, b] = palette[lut[k]!] ?? palette[0] ?? [0, 0, 0];
    packed[k] = LITTLE_ENDIAN ? ((b << 16) | (g << 8) | r) >>> 0 : ((r << 24) | (g << 16) | (b << 8)) >>> 0;
  }
  return { palette, lut, packed };
}

function quantizePixelGrid(canvas: HTMLCanvasElement, composition: OpeningAnimatic): void {
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  if (!ctx) return;
  const cached = gridPalettes.get(composition);
  if (!cached) return;
  const image = ctx.getImageData(0, 0, canvas.width, canvas.height);
  if (LITTLE_ENDIAN) {
    const px = new Uint32Array(image.data.buffer, image.data.byteOffset, image.data.byteLength >> 2), packed = cached.packed;
    let lastIn = -1, lastOut = 0;
    for (let i = 0; i < px.length; i += 1) {
      const v = px[i]!;
      if (v === lastIn) { px[i] = lastOut; continue; }
      if ((v >>> 24) === 0) continue;
      const key = (((v & 0xff) >> 3) << 10) | ((((v >> 8) & 0xff) >> 3) << 5) | (((v >> 16) & 0xff) >> 3);
      const out = ((packed[key]! & 0x00ffffff) | (v & 0xff000000)) >>> 0;
      lastIn = v; lastOut = out; px[i] = out;
    }
  } else {
    const data = image.data, { palette, lut } = cached;
    for (let i = 0; i < data.length; i += 4) {
      if (data[i + 3] === 0) continue;
      const key = ((data[i]! >> 3) << 10) | ((data[i + 1]! >> 3) << 5) | (data[i + 2]! >> 3);
      const color = palette[lut[key]!] ?? palette[0] ?? [0, 0, 0];
      data[i] = color[0]; data[i + 1] = color[1]; data[i + 2] = color[2];
    }
  }
  ctx.putImageData(image, 0, 0);
}

/** 팔레트를 뽑을 시각 — 전환이 끝난 뒤부터 샷 끝까지 고르게 여섯 장면. */
export function gridPaletteSampleTimes(a: OpeningAnimatic, durationMs: number | undefined): number[] {
  const start = Math.max(0, a.transition?.durationMs ?? 0);
  const end = Math.max(start, durationMs ?? start + 1000);
  const n = 6;
  return Array.from({ length: n }, (_, i) => Math.round(start + (end - start) * (i + 0.5) / n));
}

/** 격자 무대를 캔버스에 놓는 배율 — 정수배가 화면을 충분히(85%+) 채우면 정수배, 아니면(예: 480×270 캔버스에 384×216 격자 → 1배 = 80%) 꽉 채운다. */
export function gridFitScale(canvasW: number, canvasH: number, gridW: number, gridH: number): number {
  const fit = Math.min(canvasW / gridW, canvasH / gridH);
  const integer = Math.max(1, Math.floor(fit));
  return integer / fit >= 0.85 ? integer : fit;
}

type DrawOptions = {
  reducedMotion?: boolean; durationMs?: number;
  /** 화면 아래를 덮는 내레이션 띠 높이(구도 단위). 인물이 띠 밑에 들어가면 장면 내내 같은 만큼 카메라를 내려(그림을 올려) 띠 위로 보이게 한다(장부 assembly #31).
   *  0 이면 보정하지 않는다(띠를 위로 옮긴 장면). */
  bottomInset?: () => number;
};

type BandClearance = { readonly shift: number; readonly residual: number; readonly topHit: boolean };
const bandClearances = new WeakMap<OpeningAnimatic, Map<number, BandClearance>>();
/**
 * 내레이션 띠(화면 아래 inset 높이)와 인물(role actor, 장면 공간)의 관계를 장면 전체에서 한 번 잰다.
 *  - shift: 인물이 띠 밑에 들어가지 않게 카메라 y 를 내리는(그림을 올리는) 값 — 띠 높이와 배경 아래 끝까지 남은 여유를 넘지 않는다.
 *  - residual: shift 로도 못 비킨 만큼(배경이 끝나 더 올릴 수 없을 때). 0 보다 크면 띠를 위로 옮기는 것을 검토한다.
 *  - topHit: 같은 높이의 띠를 화면 위에 두면 인물을 덮는지.
 */
export function animaticBandClearance(a: OpeningAnimatic, inset: number, durationMs: number): BandClearance {
  const key = Math.round(inset);
  if (key <= 0) return { shift: 0, residual: 0, topHit: false };
  let byInset = bandClearances.get(a);
  if (!byInset) { byInset = new Map(); bandClearances.set(a, byInset); }
  const cached = byInset.get(key);
  if (cached) return cached;
  const c = a.camera, h = a.height, w = a.width, limit = h - key - 2;
  const fallbackX = c?.x ?? w / 2, fallbackY = c?.y ?? h / 2;
  let need = 0, room = Number.POSITIVE_INFINITY, topHit = false;
  const end = Math.max(0, durationMs);
  for (let t = 0; t <= end; t += 100) {
    const cx = resolveAnimaticCameraAxis(sampleAnimaticTrack(c?.keys?.x, t, fallbackX), c?.keys?.x, fallbackX, w);
    const cy = resolveAnimaticCameraAxis(sampleAnimaticTrack(c?.keys?.y, t, fallbackY), c?.keys?.y, fallbackY, h);
    const zoom = sampleAnimaticTrack(c?.keys?.zoom, t, c?.zoom ?? 1);
    for (const l of a.layers) {
      if (l.space === 'screen' || t < (l.startMs ?? 0) || l.endMs !== undefined && t >= l.endMs) continue;
      const p = l.parallax ?? 1, z = zoom ** p;
      const camY = h / 2 + (cy - h / 2) * p, camX = w / 2 + (cx - w / 2) * p;
      const y = sampleAnimaticTrack(l.keys?.y, t, l.y) - l.height * (l.anchorY ?? 0);
      const x = sampleAnimaticTrack(l.keys?.x, t, l.x) - l.width * (l.anchorX ?? 0);
      if (l.role === 'background' && l.kind === 'image' && p === 1) {
        // 이만큼 더 내려도 배경 아래 끝이 화면 아래에 닿는다.
        room = Math.min(room, (y + l.height - camY) - h / (2 * z));
        continue;
      }
      if (l.role !== 'actor' || p !== 1) continue;
      const top = h / 2 + (y - camY) * z, bottom = h / 2 + (y + l.height - camY) * z;
      const left = w / 2 + (x - camX) * z, right = w / 2 + (x + l.width - camX) * z;
      if (right <= 0 || left >= w || bottom <= 0 || top >= h) continue;
      if (bottom > limit) need = Math.max(need, (bottom - limit) / z);
      if (top < key + 2) topHit = true;
    }
  }
  const shift = Math.max(0, Math.min(need, key, room));
  const result = { shift, residual: Math.max(0, need - shift), topHit };
  byInset.set(key, result);
  return result;
}

/** The same absolute-time draw function is used for playback, scrubbing and model previews. */
export function drawAnimaticFrame(canvas: HTMLCanvasElement, a: OpeningAnimatic, images: AnimaticImages, atMs: number, options: DrawOptions = {}): void {
  const ctx = canvas.getContext('2d'); if (!ctx) throw Error('2D 무대를 만들 수 없습니다.');
  const grid = a.pixelGrid;
  if (!grid) { drawStage(ctx, canvas.width / a.width, canvas.height / a.height, 0, a, images, atMs, options); return; }
  // getImageData 를 매 프레임 부르므로 최초 생성부터 willReadFrequently: true 로 컨텍스트를 연다(GPU→CPU readback 스톨 방지).
  const scene = scratchCanvas(`stage-read:${grid.width}x${grid.height}`, grid.width, grid.height, true);
  const sceneCtx = scene.getContext('2d', { willReadFrequently: true })!;
  const gx = grid.width / a.width, gy = grid.height / a.height;
  if (!gridPalettes.has(a)) {
    const samples = gridPaletteSampleTimes(a, options.durationMs).map((t) => {
      drawStage(sceneCtx, gx, gy, gx, a, images, t, options);
      return sceneCtx.getImageData(0, 0, grid.width, grid.height).data;
    });
    gridPalettes.set(a, buildGridPalette(samples, a));
  }
  drawStage(sceneCtx, gx, gy, gx, a, images, atMs, options);
  quantizePixelGrid(scene, a);
  const scale = gridFitScale(canvas.width, canvas.height, grid.width, grid.height);
  const width = Math.round(grid.width * scale), height = Math.round(grid.height * scale);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.imageSmoothingEnabled = false;
  ctx.fillStyle = a.background ?? '#000000'; ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(scene, Math.round((canvas.width - width) / 2), Math.round((canvas.height - height) / 2), width, height);
}

/**
 * 디더 전환 무늬를 화면 화소 격자에 맞춰 깐다. 무늬(4×4)를 무대 좌표로 깔면 무대→캔버스 배율이 소수(격자 384/무대 480 = 0.8,
 * 1366 화면 2.85배)일 때 칸이 1·2px 로 들쭉날쭉해져 전환 내내 격자무늬 화면이 된다(VQA #2). 격자 모드는 격자 1칸 = 캔버스 1px,
 * 아니면 무대 1칸에 가장 가까운 정수 px 를 한 칸으로 쓴다.
 */
function fillDitherCells(ctx: CanvasRenderingContext2D, pattern: CanvasPattern, sx: number, snapping: number): void {
  const cell = snapping > 0 ? 1 : Math.max(1, Math.round(sx));
  ctx.save();
  ctx.setTransform(cell, 0, 0, cell, 0, 0);
  ctx.imageSmoothingEnabled = false; ctx.fillStyle = pattern;
  ctx.fillRect(0, 0, Math.ceil(ctx.canvas.width / cell), Math.ceil(ctx.canvas.height / cell));
  ctx.restore();
}

function traceClipPath(ctx: CanvasRenderingContext2D, clip: AnimaticClip): boolean {
  ctx.beginPath();
  if (clip.kind === 'rect') {
    if (clip.x === undefined || clip.y === undefined || clip.width === undefined || clip.height === undefined) return false;
    ctx.rect(clip.x, clip.y, clip.width, clip.height);
    return true;
  }
  const pts = clip.points;
  if (!pts || pts.length < 3) return false;
  ctx.moveTo(pts[0]![0], pts[0]![1]);
  for (let i = 1; i < pts.length; i += 1) ctx.lineTo(pts[i]![0], pts[i]![1]);
  ctx.closePath();
  return true;
}

const grainCanvases = new Map<number, HTMLCanvasElement>();
function grainTile(seed: number): HTMLCanvasElement {
  const key = seed & 0xffff;
  const hit = grainCanvases.get(key);
  if (hit) return hit;
  const size = 64;
  const canvas = document.createElement('canvas');
  canvas.width = size; canvas.height = size;
  const gctx = canvas.getContext('2d');
  if (gctx) {
    const img = gctx.createImageData(size, size);
    const d = img.data;
    for (let i = 0; i < size * size; i += 1) {
      const v = Math.floor(random(seed, i) * 255);
      d[i * 4] = v; d[i * 4 + 1] = v; d[i * 4 + 2] = v; d[i * 4 + 3] = 255;
    }
    gctx.putImageData(img, 0, 0);
  }
  if (grainCanvases.size > 8) grainCanvases.clear();
  grainCanvases.set(key, canvas);
  return canvas;
}

function drawVignette(ctx: CanvasRenderingContext2D, width: number, height: number, strength: number, color: string): void {
  const s = Math.max(0, Math.min(1, strength));
  if (s <= 0) return;
  const cx = width / 2, cy = height / 2, outer = Math.hypot(cx, cy);
  const grad = ctx.createRadialGradient(cx, cy, outer * 0.42, cx, cy, outer * 1.04);
  grad.addColorStop(0, withAlpha(color, 0));
  grad.addColorStop(0.65, withAlpha(color, s * 0.28));
  grad.addColorStop(1, withAlpha(color, s * 0.92));
  ctx.save();
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, width, height);
  ctx.restore();
}

function drawGrain(ctx: CanvasRenderingContext2D, width: number, height: number, strength: number, seed: number, atMs: number): void {
  const s = Math.max(0, Math.min(0.5, strength));
  if (s <= 0) return;
  const tick = Math.floor(atMs / 66);
  const tile = grainTile(seed + (tick % 4) * 97);
  const pattern = ctx.createPattern(tile, 'repeat');
  if (!pattern) return;
  const ox = Math.floor(random(seed + 19, tick) * 64);
  const oy = Math.floor(random(seed + 43, tick) * 64);
  ctx.save();
  ctx.globalAlpha = s;
  ctx.globalCompositeOperation = 'overlay';
  ctx.translate(-ox, -oy);
  ctx.fillStyle = pattern;
  ctx.fillRect(ox, oy, width + 64, height + 64);
  ctx.restore();
}

/** Mode 7 inspired scrolling perspective ground plane (FF6 snowfield march / desert / cyber grid / water). */
function drawGroundPlane(ctx: CanvasRenderingContext2D, width: number, height: number, g: AnimaticGround, atMs: number): void {
  const hy = Math.max(0, Math.min(height - 4, g.horizonY));
  const span = height - hy;
  const seconds = atMs / 1000;
  const speed = g.speed ?? 1.4;
  const travel = seconds * speed;
  ctx.save();
  if (g.style === 'starfield') {
    // Hyperspace radial warp star streaks emanating from center
    const cx = width / 2, cy = hy > 0 && hy < height ? hy : height / 2;
    const starCount = 90;
    for (let i = 0; i < starCount; i += 1) {
      const ang = random(503, i * 3) * Math.PI * 2;
      const z = ((random(503, i * 3 + 1) + travel * 0.38) % 1 + 1) % 1;
      const r0 = z * z * Math.hypot(cx, cy) * 1.15;
      const r1 = Math.max(0, r0 - (4 + z * 34));
      ctx.strokeStyle = withAlpha(i % 4 === 0 ? g.colorB : g.colorA, Math.min(1, z * 1.25));
      ctx.lineWidth = 0.6 + z * 1.8;
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(ang) * r1, cy + Math.sin(ang) * r1);
      ctx.lineTo(cx + Math.cos(ang) * r0, cy + Math.sin(ang) * r0);
      ctx.stroke();
    }
    ctx.restore();
    return;
  }
  // Base gradient from horizon fog into colorA
  const baseGrad = ctx.createLinearGradient(0, hy, 0, height);
  baseGrad.addColorStop(0, g.fogColor ?? g.colorA);
  baseGrad.addColorStop(0.28, g.colorA);
  baseGrad.addColorStop(1, g.colorB);
  ctx.fillStyle = baseGrad;
  ctx.fillRect(0, hy, width, span);

  if (g.style === 'road') {
    const vpX = width / 2;
    // Perspective asphalt trapezoid + shoulders + scrolling center dashes
    ctx.fillStyle = '#181c26';
    ctx.beginPath();
    ctx.moveTo(vpX - 18, hy); ctx.lineTo(vpX + 18, hy);
    ctx.lineTo(vpX + 160, height); ctx.lineTo(vpX - 160, height);
    ctx.closePath(); ctx.fill();
    ctx.strokeStyle = '#f8fafc'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(vpX - 16, hy); ctx.lineTo(vpX - 148, height); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(vpX + 16, hy); ctx.lineTo(vpX + 148, height); ctx.stroke();
    const dashes = 10;
    const f = ((travel * 0.9 % 1) + 1) % 1;
    for (let i = 0; i < dashes; i += 1) {
      const z0 = (i + f) / dashes;
      const z1 = Math.min(1, (i + f + 0.42) / dashes);
      const y0 = hy + z0 * z0 * span;
      const y1 = hy + z1 * z1 * span;
      const w0 = Math.max(1, 2.2 * z0);
      ctx.fillStyle = '#facc15';
      ctx.fillRect(vpX - w0 / 2, y0, w0, Math.max(1, y1 - y0));
    }
    ctx.restore();
    return;
  }

  if (g.style === 'ocean') {
    const vpX = width / 2;
    const waveBands = 24;
    const f = ((travel * 0.55 % 1) + 1) % 1;
    for (let i = 0; i < waveBands; i += 1) {
      const z = (i + f) / waveBands;
      const y = hy + z * z * span;
      const glintW = (18 + random(773, i) * 52) * (0.25 + z * 1.1);
      const gx = vpX + Math.sin(seconds * 1.5 + i * 1.7) * (24 + z * 90) + (random(773, i + 40) - 0.5) * width * 0.65;
      ctx.fillStyle = withAlpha('#fef08a', 0.14 + z * 0.28);
      ctx.fillRect(gx - glintW / 2, y, glintW, Math.max(1, 2.4 * z));
    }
  }

  // Perspective horizontal depth bands (1/z spacing scrolls toward viewer)
  const bandCount = 16;
  const frac = ((travel % 1) + 1) % 1;
  for (let i = 0; i < bandCount; i += 1) {
    const z0 = (i + frac) / bandCount;
    const z1 = Math.min(1, (i + frac + 0.52) / bandCount);
    const y0 = hy + z0 * z0 * span;
    const y1 = hy + z1 * z1 * span;
    if (y1 <= y0) continue;
    ctx.fillStyle = g.style === 'grid' ? withAlpha(g.colorB, 0.55) : withAlpha(g.colorB, 0.24 * z0);
    if (g.style === 'grid') {
      ctx.fillRect(0, y0, width, Math.max(0.8, 1.4 * z0));
    } else {
      ctx.fillRect(0, y0, width, y1 - y0);
    }
  }

  // Perspective vanishing rays / drifting ground streaks
  const vpX = width / 2;
  const rayCount = g.style === 'grid' ? 14 : 16;
  ctx.strokeStyle = g.style === 'grid' ? withAlpha(g.colorB, 0.65) : withAlpha(g.fogColor ?? '#ffffff', 0.12);
  ctx.lineWidth = g.style === 'grid' ? 1.1 : 1.1;
  for (let i = -rayCount; i <= rayCount; i += 1) {
    const bx = vpX + i * (width / 7);
    ctx.beginPath();
    ctx.moveTo(vpX, hy);
    ctx.lineTo(bx, height);
    ctx.stroke();
  }

  // Organic scrolling snowdrifts / dunes projected in perspective (FF6 snowfield feel)
  if (g.style !== 'grid') {
    const driftCount = 22;
    for (let i = 0; i < driftCount; i += 1) {
      const lane = (random(911, i * 3) - 0.5) * 2.2;
      const z = ((random(911, i * 3 + 1) + travel * 0.18) % 1 + 1) % 1;
      const py = hy + z * z * span;
      const px = vpX + lane * (width * 0.58) * (0.14 + z * 0.92);
      const rw = (10 + random(911, i * 3 + 2) * 24) * (0.2 + z * 1.25);
      const rh = Math.max(1.2, rw * 0.16);
      ctx.fillStyle = withAlpha(g.style === 'desert' ? '#f6d198' : '#e2f0ff', (0.08 + z * 0.16) * (1 - Math.abs(z - 0.65) * 0.6));
      ctx.beginPath();
      ctx.ellipse(px, py, rw, rh, 0, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // Subtle horizon atmospheric glow + fog blend
  const fogH = Math.min(span * 0.45, 44);
  const fogGrad = ctx.createLinearGradient(0, hy - 10, 0, hy + fogH);
  fogGrad.addColorStop(0, withAlpha(g.fogColor ?? g.colorA, 0.95));
  fogGrad.addColorStop(0.26, withAlpha(g.style === 'desert' ? '#f59e0b' : '#7dd3fc', 0.22));
  fogGrad.addColorStop(0.55, withAlpha(g.fogColor ?? g.colorA, 0.45));
  fogGrad.addColorStop(1, withAlpha(g.fogColor ?? g.colorA, 0));
  ctx.fillStyle = fogGrad;
  ctx.fillRect(0, hy - 10, width, fogH + 10);
  ctx.restore();
}

/** Subdivide polyline through quadratic midpoints for graceful curved tactical arrows. */
function smoothPolyline(points: readonly [number, number][], stepsPerSeg = 8): [number, number][] {
  if (points.length < 3) return points.map((p) => [p[0], p[1]]);
  const out: [number, number][] = [points[0]!];
  for (let i = 1; i < points.length - 1; i += 1) {
    const prev = i === 1 ? points[0]! : [(points[i - 1]![0] + points[i]![0]) / 2, (points[i - 1]![1] + points[i]![1]) / 2] as [number, number];
    const ctrl = points[i]!;
    const next = i === points.length - 2 ? points[i + 1]! : [(points[i]![0] + points[i + 1]![0]) / 2, (points[i]![1] + points[i + 1]![1]) / 2] as [number, number];
    for (let s = 1; s <= stepsPerSeg; s += 1) {
      const u = s / stepsPerSeg, inv = 1 - u;
      out.push([
        inv * inv * prev[0] + 2 * inv * u * ctrl[0] + u * u * next[0],
        inv * inv * prev[1] + 2 * inv * u * ctrl[1] + u * u * next[1],
      ]);
    }
  }
  return out;
}

/** Vector polyline / tactical arrow / stained-glass contour with progressive draw-on animation. */
function drawPathLayer(ctx: CanvasRenderingContext2D, l: AnimaticLayer, atMs: number): void {
  const p = l.path;
  if (!p || p.points.length < 2) return;
  const elapsed = Math.max(0, atMs - (l.startMs ?? 0));
  const progress = p.drawMs && p.drawMs > 0 ? Math.max(0, Math.min(1, elapsed / p.drawMs)) : 1;
  const pts = p.smooth ? smoothPolyline(p.points) : p.points;
  const segLens: number[] = [];
  let totalLen = 0;
  for (let i = 1; i < pts.length; i += 1) {
    const len = Math.hypot(pts[i]![0] - pts[i - 1]![0], pts[i]![1] - pts[i - 1]![1]);
    segLens.push(len);
    totalLen += len;
  }
  if (totalLen <= 0.01) return;
  const targetLen = totalLen * progress;
  const drawn: [number, number][] = [pts[0]!];
  let acc = 0;
  let lastAngle = 0;
  for (let i = 1; i < pts.length; i += 1) {
    const len = segLens[i - 1]!;
    const a = pts[i - 1]!, b = pts[i]!;
    if (acc + len <= targetLen + 1e-6) {
      drawn.push(b);
      if (len > 0.01) lastAngle = Math.atan2(b[1] - a[1], b[0] - a[0]);
      acc += len;
    } else {
      const u = len > 0 ? Math.max(0, (targetLen - acc) / len) : 0;
      if (u > 0) {
        drawn.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]);
        lastAngle = Math.atan2(b[1] - a[1], b[0] - a[0]);
      }
      break;
    }
  }
  if (drawn.length < 2) return;

  ctx.save();
  ctx.beginPath();
  ctx.moveTo(drawn[0]![0], drawn[0]![1]);
  for (let i = 1; i < drawn.length; i += 1) ctx.lineTo(drawn[i]![0], drawn[i]![1]);
  if (p.closed && progress >= 0.999) ctx.closePath();
  if (p.fillColor) {
    ctx.fillStyle = p.fillColor;
    ctx.fill();
  }
  const lw = p.lineWidth ?? 2.5;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  if (p.dash?.length) ctx.setLineDash(p.dash);
  // Subtle dark casing behind smooth/arrow paths for high map readability
  if (p.smooth || p.arrowHead) {
    ctx.save();
    ctx.strokeStyle = 'rgba(10, 8, 6, 0.58)';
    ctx.lineWidth = lw + 2.4;
    ctx.stroke();
    ctx.restore();
  }
  ctx.lineWidth = lw;
  ctx.stroke();

  if (p.arrowHead && progress > 0.06) {
    const tip = drawn[drawn.length - 1]!;
    const headLen = Math.max(8, lw * 3.4);
    ctx.setLineDash([]);
    ctx.beginPath();
    ctx.moveTo(tip[0], tip[1]);
    ctx.lineTo(tip[0] - headLen * Math.cos(lastAngle - 0.44), tip[1] - headLen * Math.sin(lastAngle - 0.44));
    ctx.lineTo(tip[0] - headLen * Math.cos(lastAngle + 0.44), tip[1] - headLen * Math.sin(lastAngle + 0.44));
    ctx.closePath();
    ctx.strokeStyle = 'rgba(10, 8, 6, 0.72)';
    ctx.lineWidth = 1.6;
    ctx.stroke();
    ctx.fillStyle = l.color ?? '#ffffff';
    ctx.fill();
  }
  ctx.restore();
}

/** Tactile surface overlay (parchment / notebook lines+binder holes / woodcut / graded comic halftone). */
function drawPaperOverlay(ctx: CanvasRenderingContext2D, width: number, height: number, paper: AnimaticPaper): void {
  const op = Math.max(0, Math.min(1, paper.opacity ?? 0.35));
  if (op <= 0) return;
  ctx.save();
  if (paper.kind === 'parchment') {
    const g = ctx.createRadialGradient(width / 2, height / 2, width * 0.15, width / 2, height / 2, width * 0.72);
    g.addColorStop(0, `rgba(244,225,186,${op * 0.16})`);
    g.addColorStop(0.68, `rgba(182,138,76,${op * 0.30})`);
    g.addColorStop(1, `rgba(68,42,18,${op * 0.80})`);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, width, height);
    // Double cartographic border with corner brackets
    ctx.strokeStyle = `rgba(145,102,52,${op * 0.65})`;
    ctx.lineWidth = 1.6;
    ctx.strokeRect(7, 7, width - 14, height - 14);
    ctx.strokeStyle = `rgba(235,204,148,${op * 0.38})`;
    ctx.lineWidth = 0.9;
    ctx.strokeRect(11, 11, width - 22, height - 22);
  } else if (paper.kind === 'notebook') {
    ctx.strokeStyle = `rgba(96,142,202,${op * 0.48})`;
    ctx.lineWidth = 0.8;
    for (let y = 26; y < height; y += 19) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(width, y); ctx.stroke();
    }
    ctx.strokeStyle = `rgba(220,76,76,${op * 0.62})`;
    ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(40, 0); ctx.lineTo(40, height); ctx.stroke();
    // Spiral binder punch holes along left margin
    for (let y = 38; y <= height - 36; y += 32) {
      ctx.fillStyle = `rgba(38,34,30,${op * 0.75})`;
      ctx.beginPath(); ctx.arc(16, y, 5.2, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = `rgba(120,112,102,${op * 0.6})`;
      ctx.lineWidth = 1;
      ctx.stroke();
    }
  } else if (paper.kind === 'woodcut') {
    ctx.strokeStyle = `rgba(12,10,8,${op * 0.42})`;
    ctx.lineWidth = 0.8;
    for (let x = -height; x < width + height; x += 6) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + height * 0.45, height); ctx.stroke();
    }
  } else if (paper.kind === 'halftone') {
    // Diagonal size-graded comic halftone dots (bolder near edges, airy near center)
    ctx.fillStyle = `rgba(0,0,0,${op * 0.38})`;
    for (let y = 4; y < height; y += 8) {
      const offset = (Math.floor(y / 8) % 2) * 4;
      for (let x = offset; x < width; x += 8) {
        const edge = Math.min(1, Math.hypot((x - width / 2) / (width * 0.55), (y - height / 2) / (height * 0.6)));
        const r = 0.7 + edge * 1.45;
        ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
      }
    }
  } else if (paper.kind === 'blueprint') {
    ctx.strokeStyle = `rgba(147,197,253,${op * 0.3})`;
    ctx.lineWidth = 0.6;
    for (let x = 0; x < width; x += 16) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, height); ctx.stroke(); }
    for (let y = 0; y < height; y += 16) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(width, y); ctx.stroke(); }
    ctx.strokeStyle = `rgba(191,219,254,${op * 0.55})`;
    ctx.lineWidth = 1;
    for (let x = 0; x < width; x += 64) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, height); ctx.stroke(); }
    for (let y = 0; y < height; y += 64) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(width, y); ctx.stroke(); }
    ctx.strokeRect(10, 10, width - 20, height - 20);
  } else if (paper.kind === 'film-sprocket') {
    ctx.fillStyle = `rgba(8,8,10,${Math.min(1, op * 1.5)})`;
    ctx.fillRect(0, 0, 26, height);
    ctx.fillRect(width - 26, 0, 26, height);
    ctx.fillStyle = `rgba(226,232,240,${op * 0.75})`;
    for (let y = 8; y < height; y += 22) {
      ctx.fillRect(6, y, 14, 12);
      ctx.fillRect(width - 20, y, 14, 12);
    }
  } else if (paper.kind === 'newspaper') {
    ctx.strokeStyle = `rgba(38,32,24,${op * 0.36})`;
    ctx.lineWidth = 0.9;
    for (const x of [120, 240, 360]) { ctx.beginPath(); ctx.moveTo(x, 42); ctx.lineTo(x, height - 36); ctx.stroke(); }
    ctx.fillStyle = `rgba(42,34,22,${op * 0.12})`;
    for (let y = 52; y < height - 42; y += 10) {
      ctx.fillRect(24, y, 84, 3);
      ctx.fillRect(372, y, 84, 3);
    }
  } else if (paper.kind === 'hanji') {
    const g = ctx.createRadialGradient(width / 2, height / 2, width * 0.1, width / 2, height / 2, width * 0.7);
    g.addColorStop(0, `rgba(250,244,230,${op * 0.1})`);
    g.addColorStop(1, `rgba(180,152,110,${op * 0.42})`);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, width, height);
    ctx.strokeStyle = `rgba(185,28,28,${op * 0.52})`;
    ctx.lineWidth = 1.4;
    ctx.strokeRect(12, 12, width - 24, height - 24);
  } else if (paper.kind === 'radar') {
    const cx = width / 2, cy = height / 2;
    ctx.strokeStyle = `rgba(52,211,153,${op * 0.55})`;
    ctx.lineWidth = 1;
    for (const r of [36, 72, 108, 144]) { ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.stroke(); }
    ctx.beginPath(); ctx.moveTo(cx - 154, cy); ctx.lineTo(cx + 154, cy); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(cx, cy - 122); ctx.lineTo(cx, cy + 122); ctx.stroke();
  }
  ctx.restore();
}

/** CRT scanlines + phosphor corner curvature + deterministic VHS tracking glitch bars. */
function drawScanlinesOverlay(ctx: CanvasRenderingContext2D, width: number, height: number, sc: AnimaticScanlines, atMs: number): void {
  const op = Math.max(0, Math.min(1, sc.opacity ?? 0.34));
  const step = Math.max(2, Math.round(sc.step ?? 3));
  ctx.save();
  if (sc.tint) {
    ctx.fillStyle = withAlpha(sc.tint, op * 0.14);
    ctx.fillRect(0, 0, width, height);
  }
  ctx.fillStyle = `rgba(0,0,0,${op})`;
  for (let y = 0; y < height; y += step) {
    ctx.fillRect(0, y, width, 1);
  }
  // Subtle phosphor curvature bevel along CRT corners
  const edge = ctx.createRadialGradient(width / 2, height / 2, width * 0.36, width / 2, height / 2, width * 0.68);
  edge.addColorStop(0, 'rgba(0,0,0,0)');
  edge.addColorStop(0.82, 'rgba(0,0,0,0.18)');
  edge.addColorStop(1, 'rgba(0,0,0,0.72)');
  ctx.fillStyle = edge;
  ctx.fillRect(0, 0, width, height);

  const glitch = sc.glitch ?? 0;
  if (glitch > 0) {
    const tick = Math.floor(atMs / 80);
    const barY = ((atMs * 0.09) % (height + 36)) - 18;
    ctx.fillStyle = `rgba(255,255,255,${glitch * 0.11})`;
    ctx.fillRect(0, barY, width, 9);
    if (random(313, tick) < glitch * 0.6) {
      const gy = Math.floor(random(701, tick) * height);
      const gh = 2 + Math.floor(random(709, tick) * 12);
      ctx.fillStyle = `rgba(56,248,180,${glitch * 0.24})`;
      ctx.fillRect(0, gy, width, gh);
      ctx.fillStyle = `rgba(244,63,94,${glitch * 0.2})`;
      ctx.fillRect(5, gy + 1.5, width, Math.max(1.5, gh - 2));
      // Tiny horizontal static ticks
      ctx.fillStyle = `rgba(255,255,255,${glitch * 0.35})`;
      for (let k = 0; k < 4; k += 1) {
        const sx = Math.floor(random(811 + k, tick) * width);
        const sw = 12 + Math.floor(random(821 + k, tick) * 48);
        ctx.fillRect(sx, gy + (k % Math.max(1, gh)), sw, 1);
      }
    }
  }
  ctx.restore();
}

function drawStage(ctx: CanvasRenderingContext2D, sx: number, sy: number, snapping: number, a: OpeningAnimatic, images: AnimaticImages, atMs: number, options: DrawOptions): void {
  const t = Math.max(0, atMs), c = a.camera, reduced = options.reducedMotion === true;
  const cameraTime = reduced ? 0 : t;
  const snap = (v: number) => snapping > 0 ? Math.round(v * snapping) / snapping : v;
  const snapSize = (v: number) => snapping > 0 ? Math.max(1 / snapping, Math.round(v * snapping) / snapping) : v;
  const fallbackX = c?.x ?? a.width / 2, fallbackY = c?.y ?? a.height / 2;
  let cx = resolveAnimaticCameraAxis(sampleAnimaticTrack(c?.keys?.x, cameraTime, fallbackX), c?.keys?.x, fallbackX, a.width);
  let cy = resolveAnimaticCameraAxis(sampleAnimaticTrack(c?.keys?.y, cameraTime, fallbackY), c?.keys?.y, fallbackY, a.height);
  const zoom = sampleAnimaticTrack(c?.keys?.zoom, cameraTime, c?.zoom ?? 1), rotation = sampleAnimaticTrack(c?.keys?.rotation, cameraTime, c?.rotation ?? 0);
  const shake = c?.shake;
  if (!reduced && shake && t >= shake.atMs && t < shake.atMs + shake.durationMs) {
    const s = (t - shake.atMs) / 1000, decay = 1 - (t - shake.atMs) / shake.durationMs, phase = random(shake.seed ?? 1, 0) * 8;
    cx += Math.sin(s * (shake.frequency ?? 14) * 6.28 + phase) * shake.amplitude * decay;
    cy += Math.cos(s * (shake.frequency ?? 14) * 4.6 + phase) * shake.amplitude * decay;
  }
  cy += animaticBandClearance(a, options.bottomInset?.() ?? 0, options.durationMs ?? 0).shift;
  cx = snap(cx); cy = snap(cy);
  const cameraStatic = !animaticCameraMoves(a) && (c?.zoom ?? 1) === 1 && !(c?.rotation);
  ctx.save(); try { ctx.setTransform(sx, 0, 0, sy, 0, 0); ctx.clearRect(0, 0, a.width, a.height);
  ctx.fillStyle = a.background ?? '#000000'; ctx.fillRect(0, 0, a.width, a.height);
  if (a.ground) drawGroundPlane(ctx, a.width, a.height, a.ground, reduced ? 0 : t);
  const transition = a.transition;
  const reveal = reduced ? 1 : transition?.durationMs
    ? (snapping > 0 ? Math.max(0.28, Math.min(1, (t + 48) / transition.durationMs)) : Math.min(1, t / transition.durationMs))
    : 1;
  ctx.save(); try {
  if (reveal < 1 && transition) {
    if (transition.kind === 'fade' && snapping === 0) ctx.globalAlpha = reveal;
    if (transition.kind === 'wipe-left' || transition.kind === 'wipe-right') { ctx.beginPath(); ctx.rect(transition.kind === 'wipe-left' ? a.width * (1 - reveal) : 0, 0, a.width * reveal, a.height); ctx.clip(); }
    if (transition.kind === 'iris') { ctx.beginPath(); ctx.arc(a.width / 2, a.height / 2, Math.hypot(a.width, a.height) / 2 * reveal, 0, Math.PI * 2); ctx.clip(); }
  }
  for (const l of a.layers) {
    if (overlayLayer(l)) continue;
    if (t < (l.startMs ?? 0) || l.endMs !== undefined && t >= l.endMs) continue;
    const at = reduced ? l.startMs ?? 0 : t, sample = (property: keyof NonNullable<AnimaticLayer['keys']>, fallback: number) => sampleAnimaticTrack(l.keys?.[property], at, fallback);
    // 카메라가 움직이는 샷에서는 배경도 카메라를 따른다(격자 칸에 맞춘 cx·cy) — 예전에는 배경만 (0,0)에 박혀 줌·팬·시차가 사라지고 인물만 움직였다.
    const lockGridBg = snapping > 0 && cameraStatic && l.role === 'background' && l.kind === 'image' && l.width >= a.width && l.height >= a.height;
    const layerOpacity = sampleAnimaticTrack(l.keys?.opacity, t, l.opacity ?? 1);
    ctx.save(); try {
    if (l.space !== 'screen' && !lockGridBg) { const p = l.parallax ?? 1; ctx.translate(a.width / 2, a.height / 2); ctx.rotate(-radians(rotation * p)); ctx.scale(zoom ** p, zoom ** p); ctx.translate(-(a.width / 2 + (cx - a.width / 2) * p), -(a.height / 2 + (cy - a.height / 2) * p)); }
    const hasClip = !!l.clip && traceClipPath(ctx, l.clip);
    if (hasClip) {
      ctx.save();
      ctx.clip();
    }
    try {
    const rawX = lockGridBg ? 0 : sample('x', l.x);
    const rawY = lockGridBg ? 0 : sample('y', l.y);
    const effectiveX = l.kind === 'text' && l.typography?.align === 'center' && l.anchorX === undefined && rawX >= a.width * 0.35 && rawX + l.width > a.width
      ? Math.max(0, (a.width - l.width) / 2)
      : rawX;
    let boilDx = 0, boilDy = 0, boilRot = 0;
    if (!reduced && l.boil) {
      const bFps = l.boil.fps ?? 8, bPx = l.boil.px ?? 1.4, bSeed = l.boil.seed ?? 41;
      const bTick = Math.floor(at * bFps / 1000);
      boilDx = (random(bSeed, bTick * 3) - 0.5) * 2 * bPx;
      boilDy = (random(bSeed, bTick * 3 + 1) - 0.5) * 2 * bPx;
      boilRot = (random(bSeed, bTick * 3 + 2) - 0.5) * 0.9;
    }
    ctx.translate(snap(effectiveX + boilDx), snap(rawY + boilDy)); ctx.rotate(radians((lockGridBg ? 0 : sample('rotation', l.rotation ?? 0)) + boilRot)); ctx.scale(lockGridBg ? 1 : sample('scaleX', l.scaleX ?? 1), lockGridBg ? 1 : sample('scaleY', l.scaleY ?? 1));
    ctx.translate(-l.width * (lockGridBg ? 0 : (l.anchorX ?? 0)), -l.height * (lockGridBg ? 0 : (l.anchorY ?? 0)));
    ctx.globalAlpha *= layerOpacity; ctx.globalCompositeOperation = l.blend ?? 'source-over'; ctx.fillStyle = l.color ?? '#ffffff'; ctx.strokeStyle = l.color ?? '#ffffff';
    if (l.kind === 'image') {
      const smooth = snapping > 0 ? false : (l.sampling ? l.sampling === 'linear' : !l.sheet);
      ctx.imageSmoothingEnabled = smooth;
      if (smooth) ctx.imageSmoothingQuality = 'high';
      const image = images.get(l.resourceId!); if (!image) throw Error('그림 로딩 누락: ' + l.resourceId);
      let crop = l.crop;
      const drawSource = l.sheet ? charsetSource(l.resourceId!, image) : image;
      if (l.sheet) {
        const sheet = l.sheet, elapsed = Math.max(0, at - (l.startMs ?? 0)), automatic = Math.floor(elapsed * sheet.fps / 1000);
        const frame = l.walk ? walkFrame(l, at) : Math.floor(sample('frame', sheet.loop ? automatic % sheet.count : Math.min(sheet.count - 1, automatic)));
        crop = { x: frame % sheet.columns * sheet.frameWidth, y: Math.floor(frame / sheet.columns) * sheet.frameHeight, width: sheet.frameWidth, height: sheet.frameHeight };
      }
      if (crop && !l.sheet && openingMapViewMapId(l.resourceId!) && (crop.x < 0 || crop.y < 0 || crop.x + crop.width > image.naturalWidth || crop.y + crop.height > image.naturalHeight)) {
        const cw = Math.min(Math.max(1, crop.width), image.naturalWidth);
        const ch = Math.min(Math.max(1, crop.height), image.naturalHeight);
        const cx = Math.max(0, Math.min(crop.x, image.naturalWidth - cw));
        const cy = Math.max(0, Math.min(crop.y, image.naturalHeight - ch));
        crop = { x: cx, y: cy, width: cw, height: ch };
      }
      const source = crop ?? { x: 0, y: 0, width: image.naturalWidth, height: image.naturalHeight };
      if (crop && (crop.x + crop.width > image.naturalWidth || crop.y + crop.height > image.naturalHeight)) throw Error(`그림 ${l.resourceId}의 crop/프레임이 원본 경계를 넘습니다.`);
      // tint: recolour the opaque pixels in a scratch canvas (alpha kept), then draw that instead of the source.
      const tinted = l.tint ? tintedSource(l.resourceId!, crop ? drawSource : image, source, l.tint) : null;
      if (l.outline && l.outline.width > 0) {
        const sticker = tintedSource(`${l.id}:outline`, crop ? drawSource : image, source, { color: l.outline.color, amount: 1 });
        if (sticker) {
          const ow = l.outline.width;
          const dirs = [[-1, 0], [1, 0], [0, -1], [0, 1], [-0.72, -0.72], [0.72, -0.72], [-0.72, 0.72], [0.72, 0.72]];
          for (const [dx, dy] of dirs) {
            ctx.drawImage(sticker, 0, 0, source.width, source.height, dx * ow, dy * ow, snapSize(l.width), snapSize(l.height));
          }
        }
      }
      if (tinted) ctx.drawImage(tinted, 0, 0, source.width, source.height, 0, 0, snapSize(l.width), snapSize(l.height));
      else if (crop) ctx.drawImage(drawSource, crop.x, crop.y, crop.width, crop.height, 0, 0, snapSize(l.width), snapSize(l.height));
      else {
        const fastSource = smooth && !l.region ? prescaledBackdrop(image, l.width * sx * 1.25, l.height * sy * 1.25) : image;
        ctx.drawImage(fastSource, 0, 0, snapSize(l.width), snapSize(l.height));
      }
      if (l.region) drawRegionLoop(ctx, l, drawSource, l.region, crop ?? { x: 0, y: 0, width: image.naturalWidth, height: image.naturalHeight }, at, snapping);
    } else if (l.kind === 'text') drawText(ctx, l, t, snapping);
    else if (l.kind === 'caption') drawCaption(ctx, a, l, t, options.durationMs, snapping);
    else if (l.kind === 'particles') drawParticles(ctx, l, reduced ? 0 : t, snapping);
    else if (l.kind === 'shaft') drawShaft(ctx, l, reduced ? (l.startMs ?? 0) : t, reduced, snapping);
    else if (l.kind === 'glow') { if (snapping > 0) drawGlowPixel(ctx, l, reduced ? (l.startMs ?? 0) : t, snapping); else drawGlow(ctx, l, reduced ? (l.startMs ?? 0) : t); }
    else if (l.kind === 'emote') drawEmote(ctx, l, t, snapping);
    else if (l.kind === 'path') drawPathLayer(ctx, l, at);
    else if (l.shape === 'ellipse') { ctx.beginPath(); ctx.ellipse(snapSize(l.width) / 2, snapSize(l.height) / 2, snapSize(l.width) / 2, snapSize(l.height) / 2, 0, 0, Math.PI * 2); ctx.fill(); }
    else if (l.shape === 'ring') {
      ctx.lineWidth = l.outline?.width ?? Math.max(1.5, Math.min(l.width, l.height) * 0.04);
      ctx.beginPath(); ctx.ellipse(snapSize(l.width) / 2, snapSize(l.height) / 2, Math.max(1, snapSize(l.width) / 2 - ctx.lineWidth / 2), Math.max(1, snapSize(l.height) / 2 - ctx.lineWidth / 2), 0, 0, Math.PI * 2); ctx.stroke();
    }
    else if (l.shape === 'diamond') {
      const w = snapSize(l.width), h = snapSize(l.height);
      ctx.beginPath(); ctx.moveTo(w / 2, 0); ctx.lineTo(w, h / 2); ctx.lineTo(w / 2, h); ctx.lineTo(0, h / 2); ctx.closePath();
      ctx.fill();
      if (l.outline && l.outline.width > 0) { ctx.strokeStyle = l.outline.color; ctx.lineWidth = l.outline.width; ctx.stroke(); }
    }
    else if (l.shape === 'line') { ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(snapSize(l.width), snapSize(l.height)); ctx.stroke(); }
    else {
      if (l.outline && l.outline.width > 0) {
        ctx.save(); ctx.strokeStyle = l.outline.color; ctx.lineWidth = l.outline.width * 2; ctx.strokeRect(0, 0, snapSize(l.width), snapSize(l.height)); ctx.restore();
      }
      ctx.fillRect(0, 0, snapSize(l.width), snapSize(l.height));
    }
    } finally { if (hasClip) ctx.restore(); }
    if (hasClip && l.clip?.borderColor && (l.clip.borderWidth ?? 0) > 0 && traceClipPath(ctx, l.clip)) {
      ctx.globalAlpha *= layerOpacity;
      ctx.globalCompositeOperation = 'source-over';
      ctx.strokeStyle = l.clip.borderColor;
      ctx.lineWidth = l.clip.borderWidth!;
      ctx.lineJoin = 'miter';
      ctx.stroke();
    }
    } finally { ctx.restore(); }
  }
  } finally { ctx.restore(); }
  if (a.paper) drawPaperOverlay(ctx, a.width, a.height, a.paper);
  if (a.vignette && (a.vignette.strength ?? 0) > 0) {
    drawVignette(ctx, a.width, a.height, a.vignette.strength ?? 0.45, a.vignette.color ?? '#000000');
  }
  if (!reduced && a.grain && (a.grain.strength ?? 0) > 0) {
    drawGrain(ctx, a.width, a.height, a.grain.strength ?? 0.08, a.grain.seed ?? 13, t);
  }
  if (a.scanlines) drawScanlinesOverlay(ctx, a.width, a.height, a.scanlines, reduced ? 0 : t);
  // Dither is an ordered dissolve, not a cross-fade: the stage background covers the cells that have
  // not been revealed yet, so this exposes the incoming shot over the background exactly like fade/wipe.
  if (!reduced && (transition?.kind === 'dither' || (snapping > 0 && transition?.kind === 'fade')) && reveal < 1) {
    const level = Math.max(1, Math.min(DITHER_LEVELS - 1, Math.floor(reveal * DITHER_LEVELS)));
    const pattern = ctx.createPattern(ditherPattern(level, transition.color ?? a.background ?? '#0a0d14'), 'repeat');
    if (pattern) fillDitherCells(ctx, pattern, sx, snapping);
  }
  if (!reduced && transition?.kind === 'flash' && reveal < 1) {
    if (snapping > 0) {
      const level = Math.max(1, Math.min(DITHER_LEVELS - 1, Math.floor((0.35 + reveal * 0.65) * DITHER_LEVELS)));
      const pattern = ctx.createPattern(ditherPattern(level, transition.color ?? '#fff6dc'), 'repeat');
      if (pattern) { ctx.globalAlpha = (1 - reveal) * 0.55; fillDitherCells(ctx, pattern, sx, snapping); ctx.globalAlpha = 1; }
    } else {
      ctx.fillStyle = transition.color ?? '#ffffff'; ctx.globalAlpha = 1 - reveal; ctx.fillRect(0, 0, a.width, a.height); ctx.globalAlpha = 1;
    }
  }
  if (a.letterbox) { const bar = snapping > 0 ? Math.round(a.height * a.letterbox * snapping) / snapping : a.height * a.letterbox; ctx.fillStyle = '#000000'; ctx.fillRect(0, 0, a.width, bar); ctx.fillRect(0, a.height - bar, a.width, bar); }
  for (const l of a.layers) {
    if (!overlayLayer(l) || t < (l.startMs ?? 0) || l.endMs !== undefined && t >= l.endMs) continue;
    ctx.save(); try {
      ctx.globalAlpha *= sampleAnimaticTrack(l.keys?.opacity, t, l.opacity ?? 1); ctx.globalCompositeOperation = l.blend ?? 'source-over';
      if (l.kind === 'caption') {
        drawCaption(ctx, a, l, t, options.durationMs, snapping);
      } else {
        ctx.translate(snap(sampleAnimaticTrack(l.keys?.x, t, l.x)), snap(sampleAnimaticTrack(l.keys?.y, t, l.y)));
        drawCaption(ctx, a, l, t, options.durationMs, snapping);
      }
    } finally { ctx.restore(); }
  }
  } finally { ctx.restore(); }
}

export type AnimaticPlayback = { ready: Promise<void>; stop: () => void };
/** 컷 경계에서 소리를 짧게 줄이고 치운다. */
function fadeTail(view: Window, audio: HTMLAudioElement, ms: number, signal?: AbortSignal): void {
  const from = audio.volume, start = view.performance.now();
  let timer: number | undefined;
  const cleanup = (): void => {
    if (timer !== undefined) { view.clearTimeout(timer); timer = undefined; }
    signal?.removeEventListener('abort', cleanup);
    audio.pause(); audio.removeAttribute('src'); audio.load(); audio.remove();
  };
  if (signal?.aborted) { cleanup(); return; }
  signal?.addEventListener('abort', cleanup, { once: true });
  const step = (): void => {
    timer = undefined;
    if (signal?.aborted) { cleanup(); return; }
    const u = (view.performance.now() - start) / ms;
    if (u >= 1) { cleanup(); return; }
    audio.volume = Math.max(0, from * (1 - u));
    timer = view.setTimeout(step, 20);
  };
  step();
}
/** 한 프레임 간격이 이보다 길면 «멈춤»으로 보고 시계를 그만큼만 나아가게 한다(holdClockThroughStalls). */
const STALL_FRAME_MS = 250;
/** 컷이 끝까지 돌았을 때 아직 울리던 소리를 끊지 않고 이만큼 줄여 다음 컷 소리와 겹친다(다음 컷 소리가 불러와지는 사이의 빈틈을 메운다). */
const CUT_TAIL_MS = 180;
/**
 * holdClockThroughStalls: 새 게임 오프닝은 엔진이 뒤에서 맵을 짓는 동안 돈다. 그동안 메인 스레드가 몇 초씩 멈추면
 * 벽시계로 도는 컷이 멈춘 만큼 건너뛰어 첫 몇 초를 통째로 잃었다(폴른 스타: 1.4초에서 3.2초 멈춤 → 시계가 1.5→4.6초로 튐).
 * 이 옵션이 켜지면 한 프레임에 STALL_FRAME_MS 넘게 나아가지 않는다 — 멈춘 동안은 마지막 그림이 그대로 보이고, 풀리면 그 자리에서 잇는다.
 * softCutTails: 컷 끝까지 울리던 효과음을 CUT_TAIL_MS 동안 줄이며 다음 컷과 겹친다(같은 소리를 offsetMs 로 이어 받는 다음 컷이 불러오는 사이 50ms 빈틈).
 * 둘 다 기본은 꺼져 있다 — 새 게임 오프닝(player.ts bootRun)만 켠다. 타이틀 인트로·유휴 데모·편집기 미리보기는 그대로다.
 */
/**
 * 짧은 효과음 큐(고리 아님)가 울리기 시작할 때 캔버스에서 올라가는 이벤트. 오프닝 음악을 그 순간만 낮춰
 * 개그 박·타격음이 음악에 묻히지 않게 한다(cinematicSequence 가 받는다). detail.durationMs = 큐 길이.
 */
export const ANIMATIC_CUE_EVENT = 'oprn-animatic-cue';

/**
 * 도트 그림을 화면 배율 fit 에 맞출 캔버스 정수배 k. fit 이 정수에 가까우면 그 정수배를 pixelated 로 그대로 보이고,
 * 소수배면 한 칸 큰 정수배로 그린 뒤 브라우저가 부드럽게 줄이게 한다(sharp-bilinear — 줄이는 비율이 1 에 가까워 흐림이 거의 없다).
 * 소수배를 pixelated 로 늘리면 원본 1칸이 2px·3px 로 번갈아 그려져 디더·체커 무늬가 그물 모아레로 보인다.
 */
export function sharpCanvasScale(fit: number): { k: number; pixelated: boolean } {
  if (!Number.isFinite(fit) || fit <= 1) return { k: 1, pixelated: fit >= 0.995 };
  const nearest = Math.round(fit);
  if (Math.abs(fit - nearest) <= 0.02 * nearest) return { k: Math.min(8, nearest), pixelated: true };
  const k = Math.min(8, Math.ceil(fit));
  return { k, pixelated: k < fit };
}

export function playOpeningAnimatic(options: { project: Project; canvas: HTMLCanvasElement; composition: OpeningAnimatic; durationMs: number; signal: AbortSignal; reducedMotion?: boolean; bottomInset?: () => number; holdClockThroughStalls?: boolean; softCutTails?: boolean; onReady: () => void; onError: (message: string) => void; onDone: () => void }): AnimaticPlayback {
  const { canvas, composition: a, signal } = options, view = canvas.ownerDocument.defaultView!;
  const durationMs = Number.isFinite(options.durationMs) ? Math.max(0, options.durationMs) : 0;
  const draw: DrawOptions = { reducedMotion: options.reducedMotion, durationMs, bottomInset: options.bottomInset };
  const internalAbort = new AbortController();
  const activeSignal = internalAbort.signal;
  let frame = 0, stopped = false, started = 0, clock = 0, lastNow = 0;
  let preloadTimer: number | undefined;
  let settlePreload: (() => void) | undefined;
  let delegateStop: (() => void) | undefined;
  const elapsed = (now: number): number => {
    if (!options.holdClockThroughStalls) return now - started;
    clock += Math.min(STALL_FRAME_MS, Math.max(0, now - lastNow)); lastNow = now; return clock;
  };
  const cues = new Map<string, HTMLAudioElement>();
  // 큐 소리는 그림과 함께 미리 받아 둔다. 예전에는 큐 시각에 처음 <audio> 를 만들어 받았다 — 받는 사이(수백 ms~2초)에
  // 짧은 큐(0.5초 레코드 긁힘·칼 뽑기)는 창이 지나 pause 되어 아예 안 들렸고, 긴 큐는 늦은 만큼 앞이 잘렸다(2026-10-29 maou-konbini 녹화).
  const preloaded = new Map<string, HTMLAudioElement>();
  const preloadCues = async (): Promise<void> => {
    const waits: Promise<void>[] = [];
    for (const cue of a.audioCues ?? []) {
      const url = resolveAssetResourceUrl(cue.resourceId, { project: options.project }); if (!url || preloaded.has(cue.id)) continue;
      const el = canvas.ownerDocument.createElement('audio'); el.preload = 'auto'; el.src = url; preloaded.set(cue.id, el);
      // 컷을 붙잡고 기다리는 것은 첫 1초 안에 울릴 큐뿐이다. 뒤의 큐는 컷이 도는 동안 받힌다.
      if (cue.atMs < 1000) waits.push(new Promise<void>((resolve) => { for (const type of ['canplay', 'error'] as const) el.addEventListener(type, () => resolve(), { once: true, signal: activeSignal }); }));
      el.load();
    }
    // 느린 망에서도 장면을 오래 붙잡지 않는다(0.8초) — 다 못 받으면 큐 시각에 받으며 튼다(예전 동작). 다음 컷 소리는 cinematicAssets.warm 이 미리 받는다.
    if (waits.length && !stopped) {
      await Promise.race([
        Promise.all(waits),
        new Promise<void>((resolve) => {
          settlePreload = () => {
            if (preloadTimer !== undefined) { view.clearTimeout(preloadTimer); preloadTimer = undefined; }
            settlePreload = undefined;
            resolve();
          };
          preloadTimer = view.setTimeout(() => { preloadTimer = undefined; settlePreload?.(); }, 800);
        }),
      ]);
      if (preloadTimer !== undefined) { view.clearTimeout(preloadTimer); preloadTimer = undefined; }
      settlePreload = undefined;
    }
  };
  // 브라우저 자동재생 막힘(첫 화면에 사용자 입력이 없을 때 정상)은 그림을 멈출 이유가 아니다 — 소리만 미뤘다가 첫 입력에 다시 튼다.
  // 예전에는 장면 전체를 멈추고 「오디오 큐 자동재생 차단: …」 개발자 글을 화면에 남겼다(2026-10-25 J26).
  const skipped = new Set<string>();
  const blocked = new Set<HTMLAudioElement>();
  let retryArmed = false;
  const armRetry = () => {
    if (retryArmed || stopped) return; retryArmed = true;
    const doc = canvas.ownerDocument;
    const retry = () => { retryArmed = false; for (const a of [...blocked]) { blocked.delete(a); if (!stopped && !a.paused) continue; if (!stopped) void a.play().catch(() => { blocked.add(a); armRetry(); }); } };
    for (const type of ['pointerdown', 'keydown', 'touchstart'] as const) doc.addEventListener(type, retry, { once: true, capture: true, signal: activeSignal });
  };
  const stepAudioCues = (t: number, ending: boolean, clockStartedAt: number, totalMs: number): void => {
    for (const cue of a.audioCues ?? []) {
      if (skipped.has(cue.id)) continue;
      let audio = cues.get(cue.id); const active = t >= cue.atMs && t < cue.atMs + cue.durationMs;
      if (active && !audio) {
        const url = resolveAssetResourceUrl(cue.resourceId, { project: options.project }); if (!url) { console.warn('[animatic] audio cue missing:', cue.resourceId); skipped.add(cue.id); continue; }
        const warm = preloaded.get(cue.id); preloaded.delete(cue.id);
        audio = warm ?? canvas.ownerDocument.createElement('audio'); if (!warm) audio.src = url; audio.loop = cue.loop ?? false; audio.dataset.testid = 'animatic-audio-cue'; audio.dataset.cueId = cue.id; audio.volume = animaticCueVolume(cue, t); canvas.parentElement?.append(audio); cues.set(cue.id, audio);
        if (!audio.loop) canvas.dispatchEvent(new CustomEvent(ANIMATIC_CUE_EVENT, { bubbles: true, detail: { durationMs: cue.durationMs } }));
        const seek = () => { if (!stopped && audio!.duration > 0 && Number.isFinite(audio!.duration)) { const now = options.holdClockThroughStalls ? Number(canvas.dataset.timeMs ?? 0) : view.performance.now() - clockStartedAt; const offset = (cue.offsetMs ?? 0) / 1000 + Math.max(0, now - cue.atMs) / 1000; audio!.currentTime = audio!.loop ? offset % audio!.duration : Math.min(offset, audio!.duration); } };
        if (audio.readyState >= 1) seek(); else audio.addEventListener('loadedmetadata', seek, { once: true, signal: activeSignal });
        audio.addEventListener('error', () => { if (!stopped) console.warn('[animatic] audio cue failed to load:', cue.resourceId); }, { once: true, signal: activeSignal });
        void audio.play().catch((error: unknown) => {
          // 짧은 큐(0.5초 시계 소리)는 play() 가 끝나기 전에 pause() 되어 AbortError 로 거절된다 — 정상이다(판정자 J26 근본 원인). 무시한다.
          // 자동재생 막힘(NotAllowedError)만 첫 입력에 다시 튼다. 어떤 소리 실패도 그림을 멈추지 않는다.
          if (!stopped && (error as { name?: string } | null)?.name === 'NotAllowedError') { blocked.add(audio!); armRetry(); }
        });
      }
      // 컷 끝까지 울리던 소리는 끊지 않고 꼬리를 남긴다(아래). 그 밖의 소리는 제 구간이 끝나면 멈춘다.
      const runsToCut = ending && !!options.softCutTails && !audio?.paused && cue.atMs + cue.durationMs >= totalMs - 1;
      if (audio) { if (!runsToCut) audio.volume = animaticCueVolume(cue, t); if (!active && !runsToCut) audio.pause(); }
    }
    if (ending && options.softCutTails) {
      for (const cue of a.audioCues ?? []) {
        const audio = cues.get(cue.id);
        if (!audio || audio.paused || cue.atMs + cue.durationMs < totalMs - 1) continue;
        cues.delete(cue.id); fadeTail(view, audio, CUT_TAIL_MS, signal);
      }
    }
  };
  const stop = () => {
    if (stopped) return;
    stopped = true;
    delegateStop?.();
    delegateStop = undefined;
    settlePreload?.();
    internalAbort.abort();
    if (preloadTimer !== undefined) { view.clearTimeout(preloadTimer); preloadTimer = undefined; }
    view.cancelAnimationFrame(frame);
    signal.removeEventListener('abort', stop);
    blocked.clear();
    for (const audio of cues.values()) { audio.pause(); audio.removeAttribute('src'); audio.load(); audio.remove(); }
    cues.clear();
    for (const audio of preloaded.values()) { audio.removeAttribute('src'); audio.load(); }
    preloaded.clear();
  };
  signal.addEventListener('abort', stop, { once: true });
  if (a.engine3d) {
    const ready = import('./opening3d/playOpening3D').then(({ playOpening3D }) => {
      if (stopped || signal.aborted) return;
      const handle = playOpening3D({
        project: options.project,
        canvas,
        composition: a,
        durationMs: options.durationMs,
        signal,
        reducedMotion: options.reducedMotion,
        holdClockThroughStalls: options.holdClockThroughStalls,
        onPreload: preloadCues,
        onTick: (clampedMs, ending, clockStartedAt, effectiveDurationMs) => {
          stepAudioCues(clampedMs, ending, clockStartedAt, effectiveDurationMs);
        },
        onReady: options.onReady,
        onError: (msg) => { stop(); options.onError(msg); },
        onDone: () => { stop(); options.onDone(); },
      });
      delegateStop = handle.stop;
      return handle.ready;
    }).catch((error: unknown) => {
      if (!stopped && !signal.aborted) {
        stop();
        options.onError(error instanceof Error ? error.message : String(error));
      }
    });
    return { ready, stop };
  }
  const ready = (async () => {
    try {
      const [images] = await Promise.all([loadAnimaticImages(options.project, a, activeSignal), preloadCues()]); if (stopped || signal.aborted) return;
      const box = canvas.getBoundingClientRect(), dpr = view.devicePixelRatio || 1;
      if (!a.pixelGrid && box.width > 0 && box.height > 0) {
        const fit = Math.min(box.width * dpr / a.width, box.height * dpr / a.height);
        if (a.upscale === 'nearest' && fit >= 1.5) {
          // 정수배는 그대로 pixelated, 소수배(1366×768 = 2.85배)는 한 칸 큰 정수배로 그린 뒤 부드럽게 줄인다(sharp-bilinear).
          // 예전에는 2배 캔버스를 pixelated 로 1.42배 더 늘려 칸 폭이 2·3px 로 들쭉날쭉해지고, 디더 빛줄기가 그물 모아레가 됐다(VQA #1).
          const sharp = sharpCanvasScale(fit);
          canvas.width = a.width * sharp.k;
          canvas.height = a.height * sharp.k;
          canvas.style.imageRendering = sharp.pixelated ? 'pixelated' : '';
        } else {
          // 비정수 표시 박스(예: 4:3 화면의 720×405)에서 480×270 1배로 갇혀 글자·CG가 탁해지는 것을 막고,
          // 실제 표시 해상도×dpr(상한 1920×1080)로 캔버스를 열어 네이티브 선명도로 렌더한다.
          const nativeScale = Math.max(1, Math.min(fit, 1920 / a.width, 1080 / a.height));
          canvas.width = Math.max(a.width, Math.round(a.width * nativeScale));
          canvas.height = Math.max(a.height, Math.round(a.height * nativeScale));
          canvas.style.imageRendering = '';
        }
      } else if (a.pixelGrid && box.width > 0 && box.height > 0) {
        // 도트 격자: 격자의 정수배 캔버스 + pixelated. 예전에는 무대 크기(480×270) 캔버스를 브라우저가 부드럽게(bilinear) 늘려 도트가 흐려졌고,
        // 격자(384×216)가 무대보다 작으면 1배로 가운데 박혀 사방 20% 검은 테두리가 생겼다.
        // 소수배 화면에서는 한 칸 큰 정수배로 그린 뒤 부드럽게 줄인다 — pixelated 소수배 늘림은 칸 폭이 들쭉날쭉해 디더가 그물이 된다(VQA #1).
        const sharp = sharpCanvasScale(Math.min(box.width * dpr / a.pixelGrid.width, box.height * dpr / a.pixelGrid.height));
        canvas.width = a.pixelGrid.width * sharp.k;
        canvas.height = a.pixelGrid.height * sharp.k;
        canvas.style.imageRendering = sharp.pixelated ? 'pixelated' : '';
      } else {
        canvas.width = a.width;
        canvas.height = a.height;
      }
      drawAnimaticFrame(canvas, a, images, 0, draw);
      started = lastNow = view.performance.now(); options.onReady();
      const tick = (now: number) => {
        if (stopped || signal.aborted) return;
        const t = Math.min(durationMs, elapsed(now)); canvas.dataset.timeMs = String(Math.round(t));
        const ending = t >= durationMs;
        try { drawAnimaticFrame(canvas, a, images, t, draw); }
        catch (error) { stop(); options.onError(String(error)); return; }
        stepAudioCues(t, ending, started, durationMs);
        if (ending) { stop(); options.onDone(); } else frame = view.requestAnimationFrame(tick);
      };
      frame = view.requestAnimationFrame(tick);
    } catch (error) { if (!signal.aborted && !stopped) { stop(); options.onError(error instanceof Error ? error.message : String(error)); } }
  })();
  return { ready, stop };
}
