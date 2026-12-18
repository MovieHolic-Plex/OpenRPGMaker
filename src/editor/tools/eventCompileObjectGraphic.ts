// editor/tools/eventCompileObjectGraphic.ts
// 차량(tveh:)·타일셋(tile:/kit:)·버들항 기물·농사 작물·몬스터·업로드 스프라이트의 EventPageGraphic 해석.
import { beodeulPlaceableObjectForTexture } from "@/assets/beodeulPlaceableObjects";
import { FARMING_CROP_SPRITE_ASSETS } from "@/assets/farmingSprites";
import { isGeneratedMonsterSprite } from "@/assets/generatedMonsterSprites";
import { resolveTilesetKitSprite, resolveTilesetTileSprite } from "@/project/tilesetEventSprites";
import { transitVehicleAvailableDirections, transitVehicleFromSpriteId } from "@/project/transitVehicleSprites";
import type { EventPageGraphic, Project } from "@/project/types";

export function resolveNonCharsetObjectGraphic(
  trimmedKey: string,
  loose: { readonly direction?: unknown; readonly pattern?: unknown },
  activeProject: Project | undefined,
): EventPageGraphic | undefined {
  const vehicle = transitVehicleFromSpriteId(trimmedKey);
  if (vehicle) {
    const dir = loose.direction;
    const available = transitVehicleAvailableDirections(vehicle);
    const direction = (dir === "up" || dir === "down" || dir === "left" || dir === "right") && available.includes(dir)
      ? dir
      : (available[0] ?? "right");
    return {
      sprite: { type: "bundled", id: trimmedKey },
      direction,
      scale: 1,
      scaleMode: "auto",
    };
  }
  if (resolveTilesetTileSprite(activeProject, trimmedKey) || resolveTilesetKitSprite(activeProject, trimmedKey) || beodeulPlaceableObjectForTexture(trimmedKey)) {
    return {
      sprite: { type: "bundled", id: trimmedKey },
      scale: 1,
      scaleMode: "auto",
    };
  }
  const crop = FARMING_CROP_SPRITE_ASSETS.find((asset) => asset.id === trimmedKey);
  if (crop) {
    const rawIdx = typeof loose.pattern === "number" ? Math.trunc(loose.pattern) : Number(loose.pattern);
    const pattern = Number.isFinite(rawIdx) ? Math.max(0, Math.min(crop.frameCount - 1, rawIdx)) : 0;
    return {
      sprite: { type: "bundled", id: trimmedKey },
      pattern,
      scale: 1,
      scaleMode: "auto",
    };
  }
  if (isGeneratedMonsterSprite(trimmedKey)) {
    return { sprite: { type: "bundled", id: trimmedKey } };
  }
  const uploaded = activeProject?.assets.uploaded[trimmedKey];
  if (uploaded?.kind === "sprite" || uploaded?.kind === "monster") {
    return {
      sprite: { type: "uploaded", id: trimmedKey },
      ...(uploaded.kind === "sprite" && typeof loose.pattern === "number" ? { pattern: Math.max(0, Math.trunc(loose.pattern)) } : {}),
    };
  }
  return undefined;
}
