import { cellPassability, inBounds } from "@/project/collision";
import { isTileCollisionShapeCode } from "@/project/movementMode";
import type { GameMap, PassFlag, Project, TileCollisionShapeCode, TilesetDef } from "@/project/types";

const ALPHA_THRESHOLD = 40;
const QUADRANT_OPAQUE_MIN_RATIO = 0.16;

/** 런타임 비파괴 픽셀-알파 추론 캐시(번들 diff 나 저장 JSON 을 오염시키지 않도록 WeakMap 에만 보관). */
const inferredShapesCache = new WeakMap<TilesetDef, Map<number, TileCollisionShapeCode>>();
const scannedTexturesCache = new WeakMap<TilesetDef, string>();
const scannedTileIdsCache = new WeakMap<TilesetDef, Set<number>>();
const scannedMapsCache = new WeakMap<GameMap, string>();

export interface TileFrameRect {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
  readonly sourceImage?: CanvasImageSource | null;
}

function isCompletelyBlocked(flag: PassFlag): boolean {
  return !flag.up && !flag.down && !flag.left && !flag.right;
}

function isCompletelyOpen(flag: PassFlag): boolean {
  return flag.up && flag.down && flag.left && flag.right;
}

function tilePassFlag(tileset: TilesetDef, tile: number): PassFlag {
  return tileset.passability[tile] ?? { up: true, down: true, left: true, right: true };
}

function isUpperStarCanopy(tileset: TilesetDef, tile: number): boolean {
  return tile >= 0 && tileset.priority[tile] === "upper";
}

/**
 * 단일 타일(기본 16×16)의 알파 채널(0..255, 길이 width*height)에서 서브타일 충돌 형상을 결정론적으로 추론한다.
 * - 투명 장벽(완전 투명 X 타일)은 저작자의 의도를 보존하기 위해 "full" 로 유지한다.
 * - 80% 이상 불투명한 벽·바위·상자는 "full" 로 유지한다.
 * - 사방 여백이 있는 중앙 기둥·나무 밑동·횃불·항아리·배럴은 "pillar"(360° 원형 활주)로 분류한다.
 * - 상/하/좌/우 절반 난간·기둥·대각 모서리는 각각 half / wallBase / slope / 4분면 마스크(q1..q14)로 분류한다.
 */
export function inferTileCollisionShapeFromAlpha(
  alpha: ArrayLike<number>,
  width: number,
  height: number,
  roleHint?: string,
): TileCollisionShapeCode {
  if (width <= 0 || height <= 0 || alpha.length < width * height) return "full";
  const halfW = Math.max(1, Math.floor(width / 2));
  const halfH = Math.max(1, Math.floor(height / 2));
  const quadPixels = Math.max(1, halfW * halfH);
  const quadMinCount = Math.max(2, Math.ceil(quadPixels * QUADRANT_OPAQUE_MIN_RATIO));

  let opaqueCount = 0;
  let nw = 0;
  let ne = 0;
  let sw = 0;
  let se = 0;
  let minX = width;
  let maxX = -1;
  let minY = height;
  let maxY = -1;

  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const a = alpha[y * width + x] ?? 0;
      if (a < ALPHA_THRESHOLD) continue;
      opaqueCount += 1;
      if (x < minX) minX = x;
      if (x > maxX) maxX = x;
      if (y < minY) minY = y;
      if (y > maxY) maxY = y;
      if (y < halfH) {
        if (x < halfW) nw += 1;
        else ne += 1;
      } else if (x < halfW) {
        sw += 1;
      } else {
        se += 1;
      }
    }
  }

  // 완전 투명 X 타일 = 보이지 않는 통행 차단선 → 반드시 "full" 보존.
  if (opaqueCount === 0) return "full";
  const totalPixels = width * height;
  const opaqueRatio = opaqueCount / totalPixels;

  // 꽉 찬 벽·물·대형 상자(80% 이상 불투명)는 1칸 전체 차단.
  if (opaqueRatio >= 0.80) return "full";

  const spanW = maxX - minX + 1;
  const spanH = maxY - minY + 1;
  const touchesLeft = minX <= 0;
  const touchesRight = maxX >= width - 1;
  const touchesTop = minY <= 0;
  const touchesBottom = maxY >= height - 1;
  const spansFullH = touchesLeft && touchesRight;
  const spansFullV = touchesTop && touchesBottom;

  // 얇은 가로 기단·하단 난간
  if (minY >= Math.floor(height * 0.56)) return "wallBase";
  if (minY >= Math.floor(height * 0.38)) return "bottomHalf";
  if (maxY <= Math.ceil(height * 0.58) - 1 && !touchesBottom) return "topHalf";
  if (maxX <= Math.ceil(width * 0.58) - 1 && !touchesRight) return "leftHalf";
  if (minX >= Math.floor(width * 0.38)) return "rightHalf";

  // 중앙 집중형 소품·기둥·나무 밑동·배럴·횃불·비석: 좌우 여백이 있고 가로로 인접 타일과 이어지지 않음
  const pillarRole = roleHint ? /pillar|tree|trunk|torch|lamp|barrel|pot|vase|statue|rock|stone|post|bollard|기둥|나무|횃불|가로등|항아리|배럴|바위|비석/iu.test(roleHint) : false;
  if (
    (!spansFullH && !spansFullV && spanW <= Math.ceil(width * 0.82) && spanH <= Math.ceil(height * 0.88) && opaqueRatio <= 0.66)
    || (pillarRole && !spansFullH && opaqueRatio <= 0.74)
  ) {
    return "pillar";
  }

  const mask =
    (nw >= quadMinCount ? 1 : 0)
    | (ne >= quadMinCount ? 2 : 0)
    | (sw >= quadMinCount ? 4 : 0)
    | (se >= quadMinCount ? 8 : 0);

  if (mask === 0 || mask === 15) return "full";
  if (mask === 3) return "topHalf";
  if (mask === 12) return "bottomHalf";
  if (mask === 5) return "leftHalf";
  if (mask === 10) return "rightHalf";

  // 3사분면이 채워지고 1사분면이 비어 있는 L자/대각 모서리: 빈 사분면이 적게 채워져 있으면 45° 경사면으로 활주
  if (mask === 14 && nw <= Math.floor(quadPixels * 0.08)) return "slopeSE";
  if (mask === 13 && ne <= Math.floor(quadPixels * 0.08)) return "slopeSW";
  if (mask === 11 && sw <= Math.floor(quadPixels * 0.08)) return "slopeNE";
  if (mask === 7 && se <= Math.floor(quadPixels * 0.08)) return "slopeNW";

  const qCode = `q${mask}` as TileCollisionShapeCode;
  return isTileCollisionShapeCode(qCode) ? qCode : "full";
}

/**
 * 브라우저/Phaser 에 로드된 타일셋 소스 이미지에서 막힌(X) 상층/소품 타일들의 픽셀 알파를 1회 스캔해
 * 서브타일 충돌 형상 표를 WeakMap 에 채운다.
 */
export function ensureInferredTilesetCollisionShapes(
  tileset: TilesetDef | undefined,
  sourceImage: CanvasImageSource | null | undefined,
  textureSignature: string,
  resolveFrameRect?: (tile: number) => TileFrameRect | null,
): void {
  if (!tileset || !sourceImage || typeof document === "undefined") return;
  if (scannedTexturesCache.get(tileset) === textureSignature && inferredShapesCache.has(tileset)) return;

  const imgW = (sourceImage as { width?: number; naturalWidth?: number }).naturalWidth
    ?? (sourceImage as { width?: number }).width
    ?? 0;
  const imgH = (sourceImage as { height?: number; naturalHeight?: number }).naturalHeight
    ?? (sourceImage as { height?: number }).height
    ?? 0;
  if (imgW <= 0 || imgH <= 0) return;

  const canvas = document.createElement("canvas");
  canvas.width = imgW;
  canvas.height = imgH;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  if (!ctx) return;
  try {
    ctx.drawImage(sourceImage, 0, 0);
  } catch {
    return;
  }
  let imageData: ImageData;
  try {
    imageData = ctx.getImageData(0, 0, imgW, imgH);
  } catch {
    return;
  }

  const rgba = imageData.data;
  const tileSize = Math.max(1, tileset.tileSize || 16);
  const perRow = Math.max(1, tileset.tilesPerRow || Math.floor(imgW / tileSize) || 1);
  const count = Math.max(0, tileset.count || tileset.passability.length);
  const table = new Map<number, TileCollisionShapeCode>();
  const alphaBuf = new Uint8Array(tileSize * tileSize);

  for (let tile = 0; tile < count; tile += 1) {
    const authored = tileset.collisionShapes?.[String(tile)];
    if (authored && isTileCollisionShapeCode(authored)) {
      table.set(tile, authored);
      continue;
    }
    if (isUpperStarCanopy(tileset, tile)) continue;
    const pass = tilePassFlag(tileset, tile);
    if (!isCompletelyBlocked(pass)) continue;

    const rect = resolveFrameRect?.(tile) ?? {
      x: (tile % perRow) * tileSize,
      y: Math.floor(tile / perRow) * tileSize,
      width: tileSize,
      height: tileSize,
    };
    const rw = Math.min(tileSize, rect.width);
    const rh = Math.min(tileSize, rect.height);
    if (rw <= 0 || rh <= 0 || rect.x < 0 || rect.y < 0 || rect.x + rw > imgW || rect.y + rh > imgH) continue;

    for (let py = 0; py < rh; py += 1) {
      const rowOffset = ((rect.y + py) * imgW + rect.x) * 4 + 3;
      for (let px = 0; px < rw; px += 1) {
        alphaBuf[py * rw + px] = rgba[rowOffset + px * 4] ?? 0;
      }
    }
    const meta = tileset.tileMeta?.[tile];
    const roleHint = meta ? `${meta.role ?? ""} ${meta.label ?? ""}` : undefined;
    const shape = inferTileCollisionShapeFromAlpha(
      rw === tileSize && rh === tileSize ? alphaBuf : alphaBuf.subarray(0, rw * rh),
      rw,
      rh,
      roleHint,
    );
    if (shape !== "full") {
      table.set(tile, shape);
    }
  }

  inferredShapesCache.set(tileset, table);
  scannedTexturesCache.set(tileset, textureSignature);
}

/**
 * 현재 맵(`map.upperTiles` · `map.upperOverlayTiles`)에 실제 배치된 막힌(X) 상층 소품 타일만
 * 16×16 초소형 스크래치 캔버스로 증분 스캔한다(다중 밴드 `f.source.image` 지원 및 대용량 칩셋 GPU ReadPixels 스톨 0ms).
 */
export function ensureInferredMapTilesetCollisionShapes(
  tileset: TilesetDef | undefined,
  map: GameMap | undefined,
  defaultSourceImage: CanvasImageSource | null | undefined,
  textureSignature: string,
  resolveFrameRect?: (tile: number) => TileFrameRect | null,
): void {
  if (!tileset || !map || typeof document === "undefined") return;
  const mapSig = `${map.id}:${textureSignature}:${map.upperTiles.length}:${map.upperOverlayTiles?.length ?? 0}`;
  if (scannedMapsCache.get(map) === mapSig) return;

  if (scannedTexturesCache.get(tileset) !== textureSignature) {
    scannedTexturesCache.set(tileset, textureSignature);
    inferredShapesCache.set(tileset, new Map());
    scannedTileIdsCache.set(tileset, new Set());
  }

  let table = inferredShapesCache.get(tileset);
  if (!table) {
    table = new Map();
    inferredShapesCache.set(tileset, table);
  }
  let scannedIds = scannedTileIdsCache.get(tileset);
  if (!scannedIds) {
    scannedIds = new Set();
    scannedTileIdsCache.set(tileset, scannedIds);
  }

  const candidateTiles = new Set<number>();
  for (const t of map.upperTiles) {
    if (t >= 0 && !scannedIds.has(t)) candidateTiles.add(t);
  }
  if (map.upperOverlayTiles) {
    for (const t of map.upperOverlayTiles) {
      if (t >= 0 && !scannedIds.has(t)) candidateTiles.add(t);
    }
  }

  if (candidateTiles.size > 0) {
    const tileSize = Math.max(1, tileset.tileSize || 16);
    const perRow = Math.max(1, tileset.tilesPerRow || 16);
    const canvas = document.createElement("canvas");
    canvas.width = tileSize;
    canvas.height = tileSize;
    const ctx = canvas.getContext("2d", { willReadFrequently: true });
    if (ctx) {
      const alphaBuf = new Uint8Array(tileSize * tileSize);
      for (const tile of candidateTiles) {
        scannedIds.add(tile);
        const authored = tileset.collisionShapes?.[String(tile)];
        if (authored && isTileCollisionShapeCode(authored)) {
          table.set(tile, authored);
          continue;
        }
        if (isUpperStarCanopy(tileset, tile)) continue;
        if (!isCompletelyBlocked(tilePassFlag(tileset, tile))) continue;

        const rect = resolveFrameRect?.(tile) ?? {
          x: (tile % perRow) * tileSize,
          y: Math.floor(tile / perRow) * tileSize,
          width: tileSize,
          height: tileSize,
          sourceImage: defaultSourceImage,
        };
        const src = rect.sourceImage ?? defaultSourceImage;
        if (!src) continue;
        const rw = Math.min(tileSize, Math.max(1, rect.width));
        const rh = Math.min(tileSize, Math.max(1, rect.height));
        try {
          ctx.clearRect(0, 0, tileSize, tileSize);
          ctx.drawImage(src, rect.x, rect.y, rw, rh, 0, 0, rw, rh);
          const rgba = ctx.getImageData(0, 0, rw, rh).data;
          for (let i = 0, n = rw * rh; i < n; i += 1) {
            alphaBuf[i] = rgba[i * 4 + 3] ?? 0;
          }
        } catch {
          continue;
        }
        const meta = tileset.tileMeta?.[tile];
        const roleHint = meta ? `${meta.role ?? ""} ${meta.label ?? ""}` : undefined;
        const shape = inferTileCollisionShapeFromAlpha(
          rw === tileSize && rh === tileSize ? alphaBuf : alphaBuf.subarray(0, rw * rh),
          rw,
          rh,
          roleHint,
        );
        if (shape !== "full") {
          table.set(tile, shape);
        }
      }
    }
  }

  scannedMapsCache.set(map, mapSig);
}

/** 테스트·주입용: 특정 타일셋의 런타임 추론 캐시를 직접 설정하거나 읽는다. */
export function setInferredTilesetCollisionShape(
  tileset: TilesetDef,
  tile: number,
  shape: TileCollisionShapeCode,
): void {
  let map = inferredShapesCache.get(tileset);
  if (!map) {
    map = new Map();
    inferredShapesCache.set(tileset, map);
  }
  map.set(tile, shape);
}

export function lookupTileCollisionShape(tileset: TilesetDef | undefined, tile: number): TileCollisionShapeCode | undefined {
  if (!tileset || tile < 0) return undefined;
  const authored = tileset.collisionShapes?.[String(tile)];
  if (authored && isTileCollisionShapeCode(authored)) return authored;
  return inferredShapesCache.get(tileset)?.get(tile);
}

/**
 * 하층(바닥·하층 오버레이)만의 통행표를 계산한다.
 * 상층 소품(기둥·나무 밑동·배럴)의 투명 여백을 밟을 수 있으려면 그 아래 깔린 바닥 자체는 걸을 수 있는 땅이어야 한다
 * (물·낭떠러지·검은 허공 위에 얹힌 상층 타일 주변 여백으로 걸어 들어가면 안 되기 때문).
 */
export function lowerFloorPassabilityAt(tileset: TilesetDef | undefined, map: GameMap, x: number, y: number): PassFlag {
  if (!inBounds(map, x, y)) return { up: false, down: false, left: false, right: false };
  if (!tileset) return { up: true, down: true, left: true, right: true };
  const index = y * map.width + x;
  const lowerOverlay = map.lowerOverlayTiles?.[index] ?? -1;
  if (lowerOverlay >= 0 && !isUpperStarCanopy(tileset, lowerOverlay)) {
    return tilePassFlag(tileset, lowerOverlay);
  }
  const lower = map.lowerTiles[index] ?? 0;
  return tilePassFlag(tileset, lower);
}

/**
 * 맵 좌표 `(x, y)` 칸의 유효 서브타일 지형 충돌 형상을 해석한다.
 * - 통행 가능한 칸(`O`)은 저작 오버라이드가 없는 한 `"none"`.
 * - 부분 방향 차단 칸(얇은 울타리·턱 등 4방향 중 일부만 막힌 PassFlag)은 방향 경계 게이트가 처리하므로 내부 형상은 `"none"`.
 * - 사방 막힘(`X`) 칸:
 *   1) 상층(upperOverlay / upper) 비-★ 타일에 저작 오버라이드 또는 픽셀 알파 서브형상이 있고, 아래 하층 바닥이 통행 가능하면 그 서브형상 반환.
 *   2) 하층 타일에 명시적 `tileset.collisionShapes` 저작 오버라이드가 있으면 그 서브형상 반환.
 *   3) 그 외 벽·물·절벽·건물 본체는 `"full"`(16×16 전체 차단).
 */
export function resolveCellCollisionShape(
  project: Project,
  map: GameMap,
  x: number,
  y: number,
): TileCollisionShapeCode {
  if (!inBounds(map, x, y)) return "full";
  const tileset = project.tilesets[map.tilesetId];
  if (!tileset) return "none";

  const index = y * map.width + x;
  const upperOverlay = map.upperOverlayTiles?.[index] ?? -1;
  const upper = map.upperTiles[index] ?? -1;
  const lowerOverlay = map.lowerOverlayTiles?.[index] ?? -1;
  const lower = map.lowerTiles[index] ?? 0;

  // 1) 저작자가 명시적으로 지정한 collisionShapes 오버라이드는 최우선(상층 → 하층 순).
  for (const candidate of [upperOverlay, upper, lowerOverlay, lower]) {
    if (candidate < 0) continue;
    if ((candidate === upperOverlay || candidate === upper) && isUpperStarCanopy(tileset, candidate)) continue;
    const authored = tileset.collisionShapes?.[String(candidate)];
    if (authored && isTileCollisionShapeCode(authored)) {
      if (authored === "none") return "none";
      // 상층 소품 오버라이드인데 하층이 물/허공이면 물 위를 걷지 않도록 full 유지.
      if ((candidate === upperOverlay || candidate === upper) && !isCompletelyOpen(lowerFloorPassabilityAt(tileset, map, x, y))) {
        return "full";
      }
      return authored;
    }
  }

  const cellPass = cellPassability(tileset, map, index);
  if (isCompletelyOpen(cellPass)) return "none";
  // 부분 방향 통행(예: 북쪽만 막힌 얇은 난간)은 셀 경계 게이트가 방향별로 정확히 막는다.
  if (!isCompletelyBlocked(cellPass)) return "none";

  // 2) 사방 막힘(X) 원인이 상층 소품이고 그 아래 하층 바닥이 열린 땅(O)일 때만 자동 추론 서브형상을 적용한다.
  const activeUpper =
    upperOverlay >= 0 && !isUpperStarCanopy(tileset, upperOverlay)
      ? upperOverlay
      : upper >= 0 && !isUpperStarCanopy(tileset, upper)
        ? upper
        : -1;
  if (activeUpper >= 0 && isCompletelyBlocked(tilePassFlag(tileset, activeUpper))) {
    const floorPass = lowerFloorPassabilityAt(tileset, map, x, y);
    if (isCompletelyOpen(floorPass)) {
      const inferred = lookupTileCollisionShape(tileset, activeUpper);
      if (inferred && inferred !== "full") return inferred;
    }
  }

  return "full";
}
