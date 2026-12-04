// project/transitVehicleSprites.ts
// jpCityVehicles(4방향 차량 14종)를 맵 이벤트 그래픽(`tveh:<id>`)으로 연결하는 순수 헬퍼.
// DOM·Phaser 없이 카탈로그 조회·방향 프레임·발자국 계산만 맡는다.
import {
  transitVehicle,
  transitVehicleCatalog,
  type TransitDir,
  type TransitFrameName,
  type TransitFrameRect,
  type TransitVehicleDef,
} from "@/project/mapTransit";
import { CHARACTER_FOOTPRINT_AXIS_MAX } from "@/project/footprint";
import type { CharacterFootprint, Dir } from "@/project/types";

export const TRANSIT_VEHICLE_SPRITE_PREFIX = "tveh:";

export const TRANSIT_VEHICLE_DIRECTIONS: readonly TransitDir[] = ["right", "left", "up", "down"];

export function transitVehicleSpriteId(vehicleId: string): string {
  return `${TRANSIT_VEHICLE_SPRITE_PREFIX}${vehicleId}`;
}

export function parseTransitVehicleSpriteId(spriteId: string | undefined): string | null {
  if (!spriteId || !spriteId.startsWith(TRANSIT_VEHICLE_SPRITE_PREFIX)) return null;
  const id = spriteId.slice(TRANSIT_VEHICLE_SPRITE_PREFIX.length).trim();
  return id.length > 0 ? id : null;
}

export function transitVehicleFromSpriteId(spriteId: string | undefined): TransitVehicleDef | undefined {
  const id = parseTransitVehicleSpriteId(spriteId);
  return id ? transitVehicle(id) : undefined;
}

export function allTransitVehicleSprites(): readonly TransitVehicleDef[] {
  return transitVehicleCatalog();
}

export function transitVehicleImageUrl(def: TransitVehicleDef): string {
  return def.image;
}

export function transitVehicleAvailableDirections(def: TransitVehicleDef): readonly TransitDir[] {
  return TRANSIT_VEHICLE_DIRECTIONS.filter((dir) => def.frames[dir] !== undefined);
}

export function transitVehicleFrameForDirection(
  def: TransitVehicleDef,
  direction?: Dir | TransitDir,
): { readonly name: TransitFrameName; readonly rect: TransitFrameRect } {
  const preferred: readonly TransitDir[] = direction
    ? [direction, "right", "left", "down", "up"]
    : ["right", "left", "down", "up"];
  for (const dir of preferred) {
    const rect = def.frames[dir];
    if (rect) return { name: dir, rect };
  }
  const firstEntry = Object.entries(def.frames).find((entry): entry is [TransitFrameName, TransitFrameRect] => entry[1] !== undefined);
  if (firstEntry) return { name: firstEntry[0], rect: firstEntry[1] };
  return {
    name: "right",
    rect: { x: 0, y: 0, w: def.width, h: def.height, foot: { w: Math.max(1, Math.round(def.width / 16)), h: Math.max(1, Math.round(def.height / 16)) } },
  };
}

export function transitVehicleFootprint(def: TransitVehicleDef, direction?: Dir | TransitDir): CharacterFootprint {
  const { rect } = transitVehicleFrameForDirection(def, direction);
  return {
    width: Math.max(1, Math.min(CHARACTER_FOOTPRINT_AXIS_MAX, Math.round(rect.foot.w))),
    height: Math.max(1, Math.min(CHARACTER_FOOTPRINT_AXIS_MAX, Math.round(rect.foot.h))),
  };
}

export function transitVehiclePassRows(footprint: CharacterFootprint): number {
  return Math.max(1, footprint.height);
}
