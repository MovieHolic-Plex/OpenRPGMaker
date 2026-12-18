// assets/tilesetKitTextures.ts
// 타일셋 멀티타일 프리팹(`kit:<tilesetId>:<kitId>`)을 Phaser CanvasTexture 한 장으로 합성한다.
// 이미 로드된 타일셋 텍스처의 `tile_<n>` 프레임(이식·멀티밴드 분할 포함)에서 직접 drawImage하므로
// 추가 네트워크 요청이나 내보내기 PNG 용량 없이 일반 이벤트 스프라이트와 동일하게 이동·정렬·회전된다.
import type Phaser from "phaser";
import { tileGraftsTextureSuffix } from "@/assets/tileGrafts";
import { normalizeRgbHexColor } from "@/assets/transparentColorKey";
import { uploadedTilesetTextureKey } from "@/assets/uploadedTilesets";
import { resolveTilesetKitSprite, type ResolvedTilesetKitSprite } from "@/project/tilesetEventSprites";
import type { Project, TilesetDef } from "@/project/types";

/**
 * `editor/tilesetImage.ts` 의 `tilesetTextureKey` 와 동일한 키 계산.
 * `assets/bundled.ts` ↔ `editor/tilesetImage.ts` 순환 임포트를 피하기 위해 리프 모듈만 조합한다.
 */
export function tilesetEventTextureKey(tileset: TilesetDef): string {
  const baseKey = tileset.image.type === "bundled" ? tileset.image.id : uploadedTilesetTextureKey(tileset);
  const transparentColor = normalizeRgbHexColor(tileset.transparentColor ?? "");
  const transparentSuffix = transparentColor ? `__transparent_${transparentColor.slice(1)}` : "";
  return `${baseKey}${transparentSuffix}${tileGraftsTextureSuffix(tileset)}`;
}

/**
 * 지정한 `kit:<tilesetId>:<kitId>` 텍스처가 Phaser 씬에 없으면 원본 타일셋 텍스처에서 합성해 등록한다.
 * 원본 타일셋 텍스처가 아직 로드되지 않았으면 false를 반환한다.
 */
export function ensureTilesetKitTexture(
  scene: Phaser.Scene,
  project: Project,
  spriteId: string,
): boolean {
  if (!scene.textures || typeof scene.textures.exists !== "function") return false;
  if (scene.textures.exists(spriteId)) return true;
  const resolved = resolveTilesetKitSprite(project, spriteId);
  if (!resolved) return false;
  return bakeTilesetKitTexture(scene, resolved);
}

function bakeTilesetKitTexture(scene: Phaser.Scene, resolved: ResolvedTilesetKitSprite): boolean {
  const { spriteId, tileset, kit, width, height, tileSize } = resolved;
  const sourceKey = tilesetEventTextureKey(tileset);
  const actualKey = scene.textures.exists(sourceKey)
    ? sourceKey
    : (tileset.image.type === "bundled" && scene.textures.exists(tileset.image.id) ? tileset.image.id : null);
  if (!actualKey) return false;

  const sourceTex = scene.textures.get(actualKey);
  if (!sourceTex || typeof scene.textures.createCanvas !== "function") return false;

  const pixelW = Math.max(1, width * tileSize);
  const pixelH = Math.max(1, height * tileSize);
  const canvasTex = scene.textures.createCanvas(spriteId, pixelW, pixelH);
  if (!canvasTex) return false;
  const ctx = canvasTex.getContext();
  if (!ctx) return false;
  ctx.clearRect(0, 0, pixelW, pixelH);
  ctx.imageSmoothingEnabled = false;

  const tileCount = Math.max(1, tileset.count || 0);
  const drawTile = (tileIndex: number | undefined, col: number, row: number): void => {
    if (typeof tileIndex !== "number" || !Number.isInteger(tileIndex) || tileIndex < 0 || tileIndex >= tileCount) return;
    const frameName = `tile_${tileIndex}`;
    if (!sourceTex.has(frameName)) return;
    const frame = sourceTex.get(frameName);
    if (!frame) return;
    const src = sourceTex.source[frame.sourceIndex]?.image as CanvasImageSource | undefined;
    if (!src) return;
    ctx.drawImage(
      src,
      frame.cutX,
      frame.cutY,
      frame.cutWidth,
      frame.cutHeight,
      col * tileSize,
      row * tileSize,
      tileSize,
      tileSize,
    );
  };

  for (let row = 0; row < height; row += 1) {
    const rowDef = kit.rows[row];
    if (!rowDef) continue;
    for (let col = 0; col < width; col += 1) {
      drawTile(rowDef.tiles[col], col, row);
      drawTile(rowDef.upperTiles?.[col], col, row);
    }
  }
  canvasTex.refresh();
  return true;
}

/** 프로젝트 이벤트들이 참조하는 모든 `kit:<tilesetId>:<kitId>` 텍스처를 씬에 일괄 합성한다. */
export function registerProjectTilesetKitTextures(scene: Phaser.Scene, project: Project | undefined): void {
  if (!project || !scene.textures || typeof scene.textures.exists !== "function") return;
  const seen = new Set<string>();
  const tryId = (id: string | undefined): void => {
    if (!id || seen.has(id) || !id.startsWith("kit:")) return;
    seen.add(id);
    ensureTilesetKitTexture(scene, project, id);
  };
  for (const map of Object.values(project.maps)) {
    for (const ev of map.events) {
      tryId(ev.sprite?.id);
      for (const page of ev.pages ?? []) tryId(page.graphic?.sprite?.id);
    }
  }
}
