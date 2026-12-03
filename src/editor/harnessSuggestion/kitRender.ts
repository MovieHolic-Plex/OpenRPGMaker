// harnessSuggestion/kitRender.ts
// §④ "그림으로 말한다" — 제안 카드·팔레트 스탬프 아이콘용 2D 캔버스 타일 렌더.
// 팔레트(tilesetTileBackgroundStyle)와 동일한 타일 그림판 시트·타일 좌표 규약을 캔버스에 그린다.

import { TILE_SIZE } from "@/assets/bundled";
import { TILE_GRAFT_IMAGE_BAKED_EVENT } from "@/assets/tileGraftImageCache";
import { hasActiveTileGrafts } from "@/assets/tileGrafts";
import { readySharedTilesetBitmap } from "@/editor/decodedTilesetBitmap";
import { tilesetBaseImageUrl, tilesetImageUrl } from "@/editor/tilesetImage";
import { TILE } from "@/project/defaults/constants";
import type { GameMap, SectionStructureKitDef, TilesetDef } from "@/project/types";

export type KitRenderCell = {
  readonly dx: number;
  readonly dy: number;
  readonly layer: "lower" | "upper";
  readonly tile: number;
};

export type KitRenderInput = {
  readonly tileset: TilesetDef;
  readonly widthTiles: number;
  readonly heightTiles: number;
  readonly cells: readonly KitRenderCell[];
  /** 칸 하나의 렌더 픽셀 배율(기본 2 → 32px). */
  readonly scale?: number;
  /** 빈 칸 밑에 깔 받침 타일. null 이면 받침 없음(어두운 바탕). 기본 잔디. */
  readonly backgroundTile?: number | null;
  /** 공간 배치 토큰은 빈 셀 뒤의 바닥이 비쳐야 한다. */
  readonly transparentBackground?: boolean;
};

const imageCache = new Map<string, HTMLImageElement>();

const KIT_THUMB_CACHE_LIMIT = 256;
const kitThumbCache = new Map<string, HTMLCanvasElement>();

const KIT_PAINT_BUDGET_MS = 5;
const kitPaintQueue: (() => void)[] = [];
let kitPaintRaf: number | null = null;

function flushKitPaintQueue(): void {
  kitPaintRaf = null;
  const start = typeof performance !== "undefined" ? performance.now() : Date.now();
  try {
    while (kitPaintQueue.length > 0) {
      const job = kitPaintQueue.shift()!;
      try {
        job();
      } catch {
        // 개별 썸네일 실패가 나머지 큐 전체를 영구 정지시키지 않게 격리한다.
      }
      const elapsed = (typeof performance !== "undefined" ? performance.now() : Date.now()) - start;
      if (elapsed >= KIT_PAINT_BUDGET_MS) break;
    }
  } finally {
    if (kitPaintQueue.length > 0 && typeof requestAnimationFrame === "function") {
      kitPaintRaf = requestAnimationFrame(flushKitPaintQueue);
    }
  }
}

function enqueueKitPaint(job: () => void): void {
  if (typeof requestAnimationFrame !== "function" || typeof createImageBitmap !== "function") {
    job();
    return;
  }
  kitPaintQueue.push(job);
  if (kitPaintRaf === null) {
    kitPaintRaf = requestAnimationFrame(flushKitPaintQueue);
  }
}

function getCachedKitThumb(key: string): HTMLCanvasElement | undefined {
  const cached = kitThumbCache.get(key);
  if (!cached) return undefined;
  kitThumbCache.delete(key);
  kitThumbCache.set(key, cached);
  return cached;
}

function setCachedKitThumb(key: string, canvas: HTMLCanvasElement): void {
  if (kitThumbCache.size >= KIT_THUMB_CACHE_LIMIT) {
    const oldest = kitThumbCache.keys().next().value;
    if (oldest !== undefined) kitThumbCache.delete(oldest);
  }
  kitThumbCache.set(key, canvas);
}

function kitThumbKey(url: string, input: KitRenderInput, scale: number): string {
  const bg = input.backgroundTile === undefined ? TILE.GRASS : input.backgroundTile;
  let cellsKey = "";
  for (let i = 0; i < input.cells.length; i += 1) {
    const c = input.cells[i]!;
    if (i > 0) cellsKey += ";";
    cellsKey += `${c.dx},${c.dy},${c.layer === "upper" ? 1 : 0},${c.tile}`;
  }
  return `${url}|${input.tileset.tileSize}|${input.tileset.tilesPerRow}|${input.widthTiles}x${input.heightTiles}|${scale}|${bg ?? "n"}|${input.transparentBackground ? 1 : 0}|${cellsKey}`;
}

type PendingGraftRedraw = {
  readonly canvas: HTMLCanvasElement;
  readonly tileset: TilesetDef;
  readonly baseUrl: string;
  drawnUrl: string;
  readonly redraw: () => void;
};

const pendingGraftRedraws = new Set<PendingGraftRedraw>();
let graftListenerInstalled = false;

function ensureGraftRedrawListener(): void {
  if (graftListenerInstalled || typeof window === "undefined" || typeof window.addEventListener !== "function") return;
  graftListenerInstalled = true;
  window.addEventListener(TILE_GRAFT_IMAGE_BAKED_EVENT, () => {
    for (const entry of Array.from(pendingGraftRedraws)) {
      if (!entry.canvas.isConnected) {
        pendingGraftRedraws.delete(entry);
        continue;
      }
      const nextUrl = tilesetImageUrl(entry.tileset);
      if (nextUrl === entry.drawnUrl) continue;
      entry.drawnUrl = nextUrl;
      entry.redraw();
      if (nextUrl !== entry.baseUrl) {
        pendingGraftRedraws.delete(entry);
      }
    }
  });
}

/**
 * 타일 셀 목록을 캔버스에 렌더한다. 타일 그림판 이미지는 비동기 로드 — 캔버스는 즉시 반환되고
 * 로드가 끝나는 프레임에 그려진다(제안 카드/팔레트 아이콘 용도로 충분).
 */
export function renderTileCellsToCanvas(input: KitRenderInput): HTMLCanvasElement {
  const scale = input.scale ?? 2;
  const cellPx = TILE_SIZE * scale;
  const canvas = document.createElement("canvas");
  canvas.width = Math.max(1, Math.round(input.widthTiles * cellPx));
  canvas.height = Math.max(1, Math.round(input.heightTiles * cellPx));
  const context = canvas.getContext("2d");
  if (!context) return canvas;
  context.imageSmoothingEnabled = false;

  const paintBackground = (): void => {
    context.clearRect(0, 0, canvas.width, canvas.height);
    if (!input.transparentBackground) {
      context.fillStyle = "#101318";
      context.fillRect(0, 0, canvas.width, canvas.height);
    }
  };

  const draw = (image: CanvasImageSource, cacheKey: string): void => {
    const cachedThumb = getCachedKitThumb(cacheKey);
    if (cachedThumb) {
      context.clearRect(0, 0, canvas.width, canvas.height);
      context.imageSmoothingEnabled = false;
      context.drawImage(cachedThumb, 0, 0);
      return;
    }
    paintBackground();
    context.imageSmoothingEnabled = false;
    const backgroundTile = input.backgroundTile === undefined ? TILE.GRASS : input.backgroundTile;
    if (backgroundTile !== null && backgroundTile >= 0) {
      for (let y = 0; y < input.heightTiles; y += 1) {
        for (let x = 0; x < input.widthTiles; x += 1) {
          drawTile(context, image, input.tileset, backgroundTile, x * cellPx, y * cellPx, cellPx);
        }
      }
    }
    for (const layer of ["lower", "upper"] as const) {
      for (const cell of input.cells) {
        if (cell.layer !== layer) continue;
        if (cell.tile === TILE.EMPTY || cell.tile < 0) continue;
        drawTile(context, image, input.tileset, cell.tile, cell.dx * cellPx, cell.dy * cellPx, cellPx);
      }
    }
    if (canvas.width <= 128 && canvas.height <= 128 && typeof document !== "undefined") {
      const snap = document.createElement("canvas");
      snap.width = canvas.width;
      snap.height = canvas.height;
      snap.getContext("2d")?.drawImage(canvas, 0, 0);
      setCachedKitThumb(cacheKey, snap);
    }
  };

  let drawGeneration = 0;
  const startDraw = (): string => {
    const generation = ++drawGeneration;
    const url = tilesetImageUrl(input.tileset);
    const cacheKey = kitThumbKey(url, input, scale);
    const cachedThumb = getCachedKitThumb(cacheKey);
    if (cachedThumb) {
      context.clearRect(0, 0, canvas.width, canvas.height);
      context.imageSmoothingEnabled = false;
      context.drawImage(cachedThumb, 0, 0);
      canvas.dataset.previewState = "ready";
      return url;
    }
    paintBackground();
    canvas.dataset.previewState = "pending";
    withTilesetImageUrl(url, (image) => {
      if (generation !== drawGeneration) return;
      enqueueKitPaint(() => {
        if (generation !== drawGeneration) return;
        draw(image, cacheKey);
        canvas.dataset.previewState = "ready";
      });
    }, () => {
      if (generation === drawGeneration) canvas.dataset.previewState = "error";
    });
    return url;
  };

  const baseUrl = tilesetBaseImageUrl(input.tileset);
  const initialUrl = startDraw();
  if (hasActiveTileGrafts(input.tileset) && initialUrl === baseUrl) {
    ensureGraftRedrawListener();
    pendingGraftRedraws.add({
      canvas,
      tileset: input.tileset,
      baseUrl,
      drawnUrl: initialUrl,
      redraw: () => { startDraw(); },
    });
  }
  return canvas;
}

/** 맵 사각형 영역의 실렌더 크롭 셀 — "방금 찍은 패턴" 카드용. */
export function cellsFromMapRect(
  map: Pick<GameMap, "width" | "height" | "lowerTiles" | "upperTiles">,
  rect: { readonly x: number; readonly y: number; readonly width: number; readonly height: number },
): KitRenderCell[] {
  const cells: KitRenderCell[] = [];
  for (let dy = 0; dy < rect.height; dy += 1) {
    for (let dx = 0; dx < rect.width; dx += 1) {
      const x = rect.x + dx;
      const y = rect.y + dy;
      if (x < 0 || y < 0 || x >= map.width || y >= map.height) continue;
      const index = y * map.width + x;
      const lower = map.lowerTiles[index] ?? TILE.EMPTY;
      const upper = map.upperTiles[index] ?? TILE.EMPTY;
      if (lower !== TILE.EMPTY) cells.push({ dx, dy, layer: "lower", tile: lower });
      if (upper !== TILE.EMPTY) cells.push({ dx, dy, layer: "upper", tile: upper });
    }
  }
  return cells;
}

/** 킷 단위를 가로로 이어붙인 조립 셀 — "등록하면 이걸 얻는다" 미리보기·팔레트 아이콘용. */
export function assembledKitCells(kit: SectionStructureKitDef, columns: number): KitRenderCell[] {
  const cells: KitRenderCell[] = [];
  const repeatCount = Math.max(1, Math.floor(columns / Math.max(1, kit.width)));
  for (let repeat = 0; repeat < repeatCount; repeat += 1) {
    for (let row = 0; row < kit.rows.length; row += 1) {
      const rowDef = kit.rows[row];
      if (!rowDef) continue;
      for (let column = 0; column < kit.width; column += 1) {
        const dx = repeat * kit.width + column;
        const lower = rowDef.tiles[column] ?? TILE.EMPTY;
        const upper = rowDef.upperTiles?.[column] ?? TILE.EMPTY;
        if (lower !== TILE.EMPTY) cells.push({ dx, dy: row, layer: "lower", tile: lower });
        if (upper !== TILE.EMPTY) cells.push({ dx, dy: row, layer: "upper", tile: upper });
      }
    }
  }
  return cells;
}

function drawTile(
  context: CanvasRenderingContext2D,
  image: CanvasImageSource,
  tileset: TilesetDef,
  tile: number,
  destX: number,
  destY: number,
  cellPx: number,
): void {
  const column = tile % tileset.tilesPerRow;
  const row = Math.floor(tile / tileset.tilesPerRow);
  context.drawImage(
    image,
    column * tileset.tileSize,
    row * tileset.tileSize,
    tileset.tileSize,
    tileset.tileSize,
    destX,
    destY,
    cellPx,
    cellPx,
  );
}

function withTilesetImageUrl(url: string, draw: (image: CanvasImageSource) => void, failed: () => void): void {
  if (typeof createImageBitmap === "function" && typeof requestAnimationFrame === "function") {
    const ready = readySharedTilesetBitmap(url);
    if (ready instanceof Promise) {
      void ready.then((source) => {
        if (source) draw(source);
        else failed();
      }, failed);
    } else {
      draw(ready);
    }
    return;
  }
  const cached = imageCache.get(url);
  if (cached) {
    if (cached.complete && cached.naturalWidth > 0) {
      draw(cached);
    } else {
      cached.addEventListener("load", () => draw(cached), { once: true });
      cached.addEventListener("error", failed, { once: true });
    }
    return;
  }
  const image = new Image();
  imageCache.set(url, image);
  image.addEventListener("load", () => draw(image), { once: true });
  // A failed Image never fires load again. Do not keep handing it to later cards.
  image.addEventListener("error", () => {
    if (imageCache.get(url) === image) imageCache.delete(url);
    failed();
  }, { once: true });
  image.src = url;
}
