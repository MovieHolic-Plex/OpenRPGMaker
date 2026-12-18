/**
 * 편집기(`EditScene`) 다국어 간판 오버레이 렌더러.
 *
 * 편집기 표시 언어(`getLocale()` 또는 `project.meta.language` 명시 설정)에 맞춰
 * 픽토그램 기본 건물들의 `parts.sign` 슬롯 위에 현재 언어의 도트 간판 플레이트를 덧그린다.
 */
import type Phaser from "phaser";
import { createRawChipsetTileObject } from "@/editor/chipsetTileRender";
import { getLocale } from "@/i18n";
import type { SupportedLocale } from "@/i18n/locale";
import { trackCullableTile } from "@/player/playSceneTileCulling";
import { asReliefTextures, reliefCellLiftPx, type ReliefTextureManager } from "@/player/reliefStrips";
import {
  createSignboardPlateCanvas,
  detectMapSignboardPlacements,
  signboardTextureKey,
} from "@/project/multilingualSignboards";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import type { GameMap, Project, TilesetDef } from "@/project/types";

const NEAREST_FILTER_MODE = 1; // Phaser.Textures.FilterMode.NEAREST

export function resolveEditorSignboardLocale(project: Pick<Project, "meta">): SupportedLocale {
  const uiLocale = getLocale();
  if (uiLocale !== "ko") return uiLocale;
  const projLang = project.meta?.language;
  if (projLang === "en" || projLang === "ja" || projLang === "zh" || projLang === "ko") {
    return projLang;
  }
  return uiLocale;
}

export function renderEditSceneSignboards(
  scene: Phaser.Scene,
  upperTileLayer: Phaser.GameObjects.Container,
  map: GameMap,
  tileset: TilesetDef,
  window: { readonly minX: number; readonly minY: number; readonly maxX: number; readonly maxY: number },
  dimAlpha = 1,
): number {
  const texMgr = asReliefTextures(scene.textures as unknown as Partial<ReliefTextureManager>);
  if (!texMgr || typeof scene.add?.image !== "function") return 0;

  const project = store.getCurrent();
  const locale = resolveEditorSignboardLocale(project);
  const placements = detectMapSignboardPlacements(map, tileset, locale);
  if (placements.length === 0) return 0;

  const tileSize = mapTileSize(map, tileset);
  let created = 0;

  for (const p of placements) {
    if (p.x + p.w - 1 < window.minX || p.x > window.maxX || p.y + p.h - 1 < window.minY || p.y > window.maxY) {
      continue;
    }
    const liftPx = reliefCellLiftPx(map.relief, p.x, p.y + p.h - 1, tileSize);

    if (p.overlayTileGrid) {
      for (let ry = 0; ry < p.h; ry += 1) {
        const row = p.overlayTileGrid[ry];
        if (!row) continue;
        for (let rx = 0; rx < p.w; rx += 1) {
          const tid = row[rx] ?? -1;
          if (tid < 0) continue;
          const obj = createRawChipsetTileObject(
            scene,
            map,
            tileset,
            p.x + rx,
            p.y + ry,
            tid,
          );
          if (obj) {
            if (liftPx) obj.y -= liftPx;
            if (dimAlpha < 1) obj.setAlpha(dimAlpha);
            upperTileLayer.add(obj);
            trackCullableTile(scene, obj, p.x + rx, p.y + ry);
            created += 1;
          }
        }
      }
      continue;
    }

    const key = signboardTextureKey(tileset.id, p);
    if (!texMgr.exists(key)) {
      const canvas = createSignboardPlateCanvas(p);
      if (!canvas) continue;
      const tex = texMgr.addCanvas(key, canvas);
      tex?.setFilter?.(NEAREST_FILTER_MODE);
    }

    const img = scene.add.image(p.x * tileSize, p.y * tileSize - liftPx, key);
    img.setOrigin(0, 0);
    img.setDisplaySize(p.w * tileSize, p.h * tileSize);
    if (dimAlpha < 1) img.setAlpha(dimAlpha);
    upperTileLayer.add(img);
    trackCullableTile(scene, img, p.x + Math.floor(p.w / 2), p.y + p.h - 1);
    created += 1;
  }

  return created;
}
