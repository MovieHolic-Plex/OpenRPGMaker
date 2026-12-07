// Phaser 텍스처용 타일셋 베이크(투명색 + 타일 이식 합성).
// 에디터와 export 플레이어가 동일한 tilesetImage.ts 의 ensureTilesetTexture 를 공유한다.
import { chipsetBandRects, rememberedChipsetImage } from "@/assets/chipsetTextureBands";
import {
  applyTransparentColorKeyToCanvas,
  createTransparentColorKeyCanvas,
  isColorKeyedChipsetTextureKey,
  isTransparentColorKeySourceImage,
  rawChipsetTextureKey,
} from "@/assets/chipsetTransparency";
import { activeTileGrafts, createGraftedTilesetCanvas, graftSourceGeometry, hasActiveTileGrafts, tileCountWithGrafts } from "@/assets/tileGrafts";
import { normalizeRgbHexColor } from "@/assets/transparentColorKey";
import type { TilesetDef } from "@/project/types";
import type Phaser from "phaser";

type BakeSource = HTMLImageElement | HTMLCanvasElement;

export type PatchableGraftBandRect = {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
};

type PatchableGraftTextureEntry = {
  readonly tileset: TilesetDef;
  readonly bandRects: readonly PatchableGraftBandRect[] | null;
  readonly bandW: number;
  readonly bandH: number;
  readonly bandCols: number;
};

const patchableGraftTextures = new WeakMap<Phaser.Scene, Map<string, PatchableGraftTextureEntry>>();

/**
 * 구워 둔 `__grafts_` 캔버스 텍스처를 씬별로 기억한다.
 * 나중에 이식 소스 칩셋이 추가로 로드되었을 때 69MB 초대형 캔버스를 통째로 다시 굽지 않고
 * 새로 도착한 소스가 닿는 띠 캔버스만 제자리에서 패치한다.
 */
export function registerPatchableGraftTexture(
  scene: Phaser.Scene,
  textureKey: string,
  tileset: TilesetDef,
  bandRects: readonly PatchableGraftBandRect[] | null,
  bandCols = 1,
): void {
  let byKey = patchableGraftTextures.get(scene);
  if (!byKey) {
    byKey = new Map();
    patchableGraftTextures.set(scene, byKey);
  }
  const first = bandRects?.[0];
  byKey.set(textureKey, {
    tileset,
    bandRects: bandRects && bandRects.length > 0 ? bandRects : null,
    bandW: first?.width ?? 0,
    bandH: first?.height ?? 0,
    bandCols: Math.max(1, bandCols),
  });
}

type DirtyRect = { minX: number; minY: number; maxX: number; maxY: number };
let subUploadCanvas: HTMLCanvasElement | null = null;
let subUploadCtx: CanvasRenderingContext2D | null = null;

type PhaserGlTextureLike = {
  readonly webGLTexture?: WebGLTexture | null;
  readonly width?: number;
  readonly height?: number;
  readonly flipY?: boolean;
  readonly pma?: boolean;
  readonly format?: number;
  readonly mipLevel?: number;
};

type PhaserTextureSourceLike = {
  readonly image?: unknown;
  readonly update?: () => void;
  readonly glTexture?: PhaserGlTextureLike | null;
  readonly renderer?: {
    readonly gl?: WebGLRenderingContext | WebGL2RenderingContext | null;
    readonly glTextureUnits?: { readonly bind?: (tex: PhaserGlTextureLike, unit: number) => void };
    readonly glWrapper?: {
      readonly updateTexturing?: (state: { readonly texturing: { readonly flipY: boolean; readonly premultiplyAlpha: boolean } }) => void;
    };
  };
};

/**
 * 띠 캔버스(2048×2048 = 16MB) 전체를 gl.texImage2D 로 다시 올리는 대신,
 * 방금 패치된 타일들의 바운딩 사각(보통 32×48 = 6KB)만 gl.texSubImage2D 로 부분 업로드한다.
 * WebGL 이 아니거나 크기가 맞지 않거나 면적이 절반을 넘으면 기존 source.update() 로 폴백한다.
 */
function uploadPatchedBandRect(source: PhaserTextureSourceLike, bandCanvas: HTMLCanvasElement, dirty: DirtyRect): void {
  const dirtyW = dirty.maxX - dirty.minX;
  const dirtyH = dirty.maxY - dirty.minY;
  if (dirtyW <= 0 || dirtyH <= 0) return;

  const glTex = source.glTexture;
  const renderer = source.renderer;
  const gl = renderer?.gl;
  const canSubUpload = Boolean(
    gl
    && glTex?.webGLTexture
    && glTex.width === bandCanvas.width
    && glTex.height === bandCanvas.height
    && typeof renderer?.glTextureUnits?.bind === "function"
    && typeof renderer?.glWrapper?.updateTexturing === "function"
    && dirtyW * dirtyH < bandCanvas.width * bandCanvas.height * 0.5
    && typeof document !== "undefined",
  );

  if (!canSubUpload || !gl || !glTex) {
    source.update?.();
    return;
  }

  try {
    if (!subUploadCanvas) {
      subUploadCanvas = document.createElement("canvas");
      subUploadCtx = subUploadCanvas.getContext("2d");
    }
    if (!subUploadCtx || !subUploadCanvas) {
      source.update?.();
      return;
    }
    if (subUploadCanvas.width !== dirtyW || subUploadCanvas.height !== dirtyH) {
      subUploadCanvas.width = dirtyW;
      subUploadCanvas.height = dirtyH;
    } else {
      subUploadCtx.clearRect(0, 0, dirtyW, dirtyH);
    }
    subUploadCtx.imageSmoothingEnabled = false;
    subUploadCtx.drawImage(bandCanvas, dirty.minX, dirty.minY, dirtyW, dirtyH, 0, 0, dirtyW, dirtyH);

    const flipY = glTex.flipY === true;
    const pma = glTex.pma !== false;
    renderer!.glTextureUnits!.bind!(glTex, 0);
    renderer!.glWrapper!.updateTexturing!({
      texturing: { flipY, premultiplyAlpha: pma },
    });
    const yOffset = flipY ? (glTex.height! - dirty.maxY) : dirty.minY;
    gl.texSubImage2D(
      gl.TEXTURE_2D,
      glTex.mipLevel ?? 0,
      dirty.minX,
      yOffset,
      glTex.format ?? gl.RGBA,
      gl.UNSIGNED_BYTE,
      subUploadCanvas,
    );
    // 256×256 을 넘는 일시 버퍼는 직후 축소해 싱글톤 캔버스에 수 MB 백킹이 남지 않게 한다.
    if (dirtyW > 256 || dirtyH > 256) {
      subUploadCanvas.width = 1;
      subUploadCanvas.height = 1;
    }
  } catch {
    source.update?.();
  }
}

/**
 * 새로 로드된 번들 칩셋(`loadedChipsetKeys`)에 해당하는 이식 칸만 기존 텍스처 띠 캔버스에
 * 제자리로 덮어쓰고, 바뀐 영역만 WebGL `texSubImage2D`(폴백 시 `source.update()`) 로 올린다.
 * - `"unaffected"`: 이 텍스처의 어떤 이식도 새 소스를 쓰지 않는다(아무 작업 불필요).
 * - `"patched"`: 해당 이식만 제자리 갱신 완료(텍스처 삭제·전체 재렌더 불필요).
 * - `"rebuild"`: 추적 정보 없거나 캔버스 소스가 아니므로 호출부가 삭제 후 재베이크해야 한다.
 */
export function patchGraftedTextureInPlace(
  scene: Phaser.Scene,
  textureKey: string,
  loadedChipsetKeys: ReadonlySet<string>,
): "patched" | "unaffected" | "rebuild" {
  const byKey = patchableGraftTextures.get(scene);
  const entry = byKey?.get(textureKey);
  if (!entry) return "rebuild";
  if (!scene.textures?.exists(textureKey)) {
    byKey?.delete(textureKey);
    return "unaffected";
  }
  const grafts = activeTileGrafts(entry.tileset);
  const matching = grafts.filter((graft) => loadedChipsetKeys.has(graft.sourceChipset));
  if (matching.length === 0) return "unaffected";

  const texture = scene.textures.get(textureKey) as unknown as {
    source?: PhaserTextureSourceLike[];
  };
  const sources = texture?.source;
  if (!Array.isArray(sources) || sources.length === 0) {
    byKey?.delete(textureKey);
    return "rebuild";
  }
  const bandRects = entry.bandRects;
  const expectedCount = bandRects ? bandRects.length : 1;
  if (sources.length < expectedCount) {
    byKey?.delete(textureKey);
    return "rebuild";
  }

  const contexts = new Map<number, { readonly canvas: HTMLCanvasElement; readonly ctx: CanvasRenderingContext2D }>();
  const getBandContext = (bandIndex: number): { readonly canvas: HTMLCanvasElement; readonly ctx: CanvasRenderingContext2D } | null => {
    const existing = contexts.get(bandIndex);
    if (existing) return existing;
    const src = sources[bandIndex];
    if (!src || typeof HTMLCanvasElement === "undefined" || !(src.image instanceof HTMLCanvasElement) || typeof src.update !== "function") {
      return null;
    }
    const ctx = src.image.getContext("2d");
    if (!ctx) return null;
    ctx.imageSmoothingEnabled = false;
    const bundle = { canvas: src.image, ctx };
    contexts.set(bandIndex, bundle);
    return bundle;
  };

  const resolvedSources = new Map<string, BakeSource | null>();
  const tileSize = entry.tileset.tileSize;
  const tilesPerRow = Math.max(1, entry.tileset.tilesPerRow);
  const dirtyByBand = new Map<number, DirtyRect>();

  for (let i = 0; i < matching.length; i += 1) {
    const graft = matching[i]!;
    let sourceImg = resolvedSources.get(graft.sourceChipset);
    if (sourceImg === undefined) {
      sourceImg = resolveGraftSourceImage(scene, graft.sourceChipset);
      resolvedSources.set(graft.sourceChipset, sourceImg);
    }
    if (!sourceImg) continue;
    const dstX = (graft.targetTile % tilesPerRow) * tileSize;
    const dstY = Math.floor(graft.targetTile / tilesPerRow) * tileSize;
    let bandIndex = 0;
    let localX = dstX;
    let localY = dstY;
    if (bandRects) {
      const bx = entry.bandW > 0 ? Math.floor(dstX / entry.bandW) : 0;
      const by = entry.bandH > 0 ? Math.floor(dstY / entry.bandH) : 0;
      bandIndex = by * entry.bandCols + bx;
      const rect = bandRects[bandIndex];
      if (!rect) {
        byKey?.delete(textureKey);
        return "rebuild";
      }
      localX = dstX - rect.x;
      localY = dstY - rect.y;
    }
    const band = getBandContext(bandIndex);
    if (!band) {
      byKey?.delete(textureKey);
      return "rebuild";
    }
    const geometry = graftSourceGeometry(graft);
    const srcCols = Math.max(1, geometry.tilesPerRow);
    const srcX = (graft.sourceTile % srcCols) * geometry.tileSize;
    const srcY = Math.floor(graft.sourceTile / srcCols) * geometry.tileSize;
    band.ctx.clearRect(localX, localY, tileSize, tileSize);
    band.ctx.drawImage(sourceImg, srcX, srcY, geometry.tileSize, geometry.tileSize, localX, localY, tileSize, tileSize);
    const x2 = Math.min(band.canvas.width, localX + tileSize);
    const y2 = Math.min(band.canvas.height, localY + tileSize);
    const prev = dirtyByBand.get(bandIndex);
    if (prev) {
      if (localX < prev.minX) prev.minX = localX;
      if (localY < prev.minY) prev.minY = localY;
      if (x2 > prev.maxX) prev.maxX = x2;
      if (y2 > prev.maxY) prev.maxY = y2;
    } else {
      dirtyByBand.set(bandIndex, { minX: Math.max(0, localX), minY: Math.max(0, localY), maxX: x2, maxY: y2 });
    }
  }

  for (const [bandIndex, dirty] of dirtyByBand) {
    const src = sources[bandIndex];
    const band = contexts.get(bandIndex);
    if (src && band) uploadPatchedBandRect(src, band.canvas, dirty);
  }
  return "patched";
}

// 베이크(캔버스 텍스처 생성)가 필요한가 — 투명색 지정 또는 타일 이식이 있을 때.
export function tilesetTextureNeedsBake(tileset: TilesetDef): boolean {
  return (
    !!normalizeRgbHexColor(tileset.transparentColor ?? "") ||
    hasActiveTileGrafts(tileset)
  );
}

export type BakedTilesetBands = {
  readonly canvases: HTMLCanvasElement[];
  readonly columns: number;
  readonly width: number;
  readonly height: number;
  readonly bandRects: readonly PatchableGraftBandRect[] | null;
};

function bakeSourceSize(source: BakeSource): { width: number; height: number } {
  if (source instanceof HTMLImageElement) {
    return { width: source.naturalWidth || source.width, height: source.naturalHeight || source.height };
  }
  return { width: source.width, height: source.height };
}

/**
 * 2048px 를 넘는 대형 타일셋은 전체 크기(33~84MB) 중간 캔버스를 만들지 않고
 * 처음부터 ≤2048px 띠 캔버스들에 직접 베이스 복사 → 색상키 → 타일 이식을 굽는다.
 * (모바일 Safari Canvas2D 면적 한도·메모리 스파이크 방지)
 */
export function bakeTilesetTextureBands(
  scene: Phaser.Scene,
  tileset: TilesetDef,
  baseKey: string,
  expectedMissing?: ReadonlySet<string>,
): BakedTilesetBands | null {
  if (typeof document === "undefined") return null;
  let rawBase: BakeSource | null = null;
  let colorKeyTarget: string | Pick<TilesetDef, "image" | "transparentColor"> | null = null;
  if (normalizeRgbHexColor(tileset.transparentColor ?? "")) {
    rawBase = fullSheetImage(scene, preferRawTextureKey(scene, baseKey));
    colorKeyTarget = tileset;
  } else {
    const processed = fullSheetImage(scene, baseKey);
    if (processed) {
      rawBase = processed;
    } else {
      const raw = fullSheetImage(scene, rawChipsetTextureKey(baseKey));
      if (raw) {
        rawBase = raw;
        if (isColorKeyedChipsetTextureKey(baseKey)) colorKeyTarget = baseKey;
      }
    }
  }
  if (!rawBase) return null;

  const tileSize = tileset.tileSize;
  const tilesPerRow = Math.max(1, tileset.tilesPerRow);
  const { width: baseW, height: baseH } = bakeSourceSize(rawBase);
  const totalRows = Math.ceil(tileCountWithGrafts(tileset) / tilesPerRow);
  const totalW = Math.max(baseW, tilesPerRow * tileSize);
  const totalH = Math.max(baseH, totalRows * tileSize);
  const rects = chipsetBandRects(totalW, totalH, tileSize);

  // 2048px 이하 단일 장 시트는 기존 단일 캔버스 경로(+색상키 캐시)를 그대로 사용한다.
  if (!rects || rects.length < 2) {
    const single = bakeTilesetTextureCanvas(scene, tileset, baseKey, expectedMissing);
    if (!single) return null;
    return { canvases: [single], columns: 1, width: single.width, height: single.height, bandRects: null };
  }

  const canvases: HTMLCanvasElement[] = [];
  const contexts: CanvasRenderingContext2D[] = [];
  for (const rect of rects) {
    const canvas = document.createElement("canvas");
    canvas.width = rect.width;
    canvas.height = rect.height;
    const ctx = canvas.getContext("2d", colorKeyTarget ? { willReadFrequently: true } : undefined);
    if (!ctx) return null;
    ctx.imageSmoothingEnabled = false;
    const overlapW = Math.min(rect.width, Math.max(0, baseW - rect.x));
    const overlapH = Math.min(rect.height, Math.max(0, baseH - rect.y));
    if (overlapW > 0 && overlapH > 0) {
      ctx.drawImage(rawBase, rect.x, rect.y, overlapW, overlapH, 0, 0, overlapW, overlapH);
      if (colorKeyTarget) applyTransparentColorKeyToCanvas(colorKeyTarget, canvas);
    }
    canvases.push(canvas);
    contexts.push(ctx);
  }

  const grafts = activeTileGrafts(tileset);
  if (grafts.length > 0) {
    const bandW = rects[0]!.width;
    const bandH = rects[0]!.height;
    const bandCols = rects[0]!.columns;
    const resolvedSources = new Map<string, BakeSource | null>();
    const missing = new Map<string, number>();

    for (let i = 0; i < grafts.length; i += 1) {
      const graft = grafts[i]!;
      let sourceImg = resolvedSources.get(graft.sourceChipset);
      if (sourceImg === undefined) {
        sourceImg = resolveGraftSourceImage(scene, graft.sourceChipset);
        resolvedSources.set(graft.sourceChipset, sourceImg);
      }
      if (!sourceImg) {
        if (!expectedMissing?.has(graft.sourceChipset)) {
          missing.set(graft.sourceChipset, (missing.get(graft.sourceChipset) ?? 0) + 1);
        }
        continue;
      }
      const dstX = (graft.targetTile % tilesPerRow) * tileSize;
      const dstY = Math.floor(graft.targetTile / tilesPerRow) * tileSize;
      const bx = bandW > 0 ? Math.floor(dstX / bandW) : 0;
      const by = bandH > 0 ? Math.floor(dstY / bandH) : 0;
      const bandIndex = by * bandCols + bx;
      const rect = rects[bandIndex];
      const ctx = contexts[bandIndex];
      if (!rect || !ctx) continue;
      const localX = dstX - rect.x;
      const localY = dstY - rect.y;
      const geometry = graftSourceGeometry(graft);
      const srcCols = Math.max(1, geometry.tilesPerRow);
      const srcX = (graft.sourceTile % srcCols) * geometry.tileSize;
      const srcY = Math.floor(graft.sourceTile / srcCols) * geometry.tileSize;
      ctx.clearRect(localX, localY, tileSize, tileSize);
      ctx.drawImage(sourceImg, srcX, srcY, geometry.tileSize, geometry.tileSize, localX, localY, tileSize, tileSize);
    }
    if (missing.size > 0) {
      const skipped = [...missing.values()].reduce((sum, count) => sum + count, 0);
      const sample = [...missing.keys()].slice(0, 5).join(", ");
      console.warn(`[tileGrafts] 소스 타일 그림판 ${missing.size}장을 찾지 못해 이식 ${skipped}칸을 건너뜁니다: ${sample}${missing.size > 5 ? " …" : ""}`);
    }
  }

  return { canvases, columns: rects[0]!.columns, width: totalW, height: totalH, bandRects: rects };
}

// 베이스 이미지(+투명색 처리) 위에 graft 를 16×16 blit 한 캔버스를 만든다.
// 확장 모드(targetTile >= 원본 count)면 캔버스가 세로로 자란다. 실패 시 null.
export function bakeTilesetTextureCanvas(
  scene: Phaser.Scene,
  tileset: TilesetDef,
  baseKey: string,
  expectedMissing?: ReadonlySet<string>
): HTMLCanvasElement | null {
  const base = resolveBakeBase(scene, tileset, baseKey);
  if (!base) return null;
  const grafts = activeTileGrafts(tileset);
  if (grafts.length === 0) {
    return base instanceof HTMLCanvasElement ? base : null;
  }
  return createGraftedTilesetCanvas(tileset, base, (sourceChipset) =>
    resolveGraftSourceImage(scene, sourceChipset)
  , expectedMissing);
}

// 베이스 시트: 사용자 투명색이 있으면 raw 원본에 색상키 적용(기존 선례),
// 없으면 이미 처리된 텍스처(색상키 타일 그림판 포함)를 그대로 쓴다.
function resolveBakeBase(scene: Phaser.Scene, tileset: TilesetDef, baseKey: string): BakeSource | null {
  if (normalizeRgbHexColor(tileset.transparentColor ?? "")) {
    const source = fullSheetImage(scene, preferRawTextureKey(scene, baseKey));
    if (!source) return null;
    return createTransparentColorKeyCanvas(tileset, source);
  }
  const processed = fullSheetImage(scene, baseKey);
  if (processed) return processed;
  const raw = fullSheetImage(scene, rawChipsetTextureKey(baseKey));
  if (!raw) return null;
  if (isColorKeyedChipsetTextureKey(baseKey)) {
    return createTransparentColorKeyCanvas(baseKey, raw) ?? raw;
  }
  return raw;
}

// graft 소스 타일 그림판 이미지: 처리된 텍스처 우선, 없으면 raw 에 타일 그림판 색상키를 적용해 사용.
function resolveGraftSourceImage(scene: Phaser.Scene, sourceChipset: string): BakeSource | null {
  const processed = fullSheetImage(scene, sourceChipset);
  if (processed) return processed;
  const raw = fullSheetImage(scene, rawChipsetTextureKey(sourceChipset));
  if (!raw) return null;
  if (isColorKeyedChipsetTextureKey(sourceChipset)) {
    return createTransparentColorKeyCanvas(sourceChipset, raw) ?? raw;
  }
  return raw;
}

function preferRawTextureKey(scene: Phaser.Scene, baseKey: string): string {
  return scene.textures.exists(rawChipsetTextureKey(baseKey)) ? rawChipsetTextureKey(baseKey) : baseKey;
}

function rememberedSheet(textureKey: string): BakeSource | null {
  const image = rememberedChipsetImage(textureKey);
  return image instanceof HTMLImageElement || image instanceof HTMLCanvasElement ? image : null;
}

// GL 에 올라간 소스는 첫 띠일 수 있다. 로더가 기억한 시트 전체가 있으면 이식으로 그 그림을 쓴다.
function fullSheetImage(scene: Phaser.Scene, textureKey: string): BakeSource | null {
  return rememberedSheet(textureKey) ?? sceneSourceImage(scene, textureKey);
}

function sceneSourceImage(scene: Phaser.Scene, textureKey: string): BakeSource | null {
  if (!scene.textures.exists(textureKey)) return null;
  const texture = scene.textures.get(textureKey) as unknown as {
    source?: readonly unknown[];
    getSourceImage: () => unknown;
  };
  // 다중 띠(source.length > 1) 텍스처의 getSourceImage() 는 0번 띠만 돌려주므로 전체 시트로 쓰지 않는다
  // (호출부가 rawChipsetTextureKey 의 rememberedChipsetImage 전체 원본으로 내려가도록 null 반환).
  if (Array.isArray(texture.source) && texture.source.length > 1) return null;
  const source = texture.getSourceImage();
  return source && typeof source === "object" && isTransparentColorKeySourceImage(source) ? source : null;
}
