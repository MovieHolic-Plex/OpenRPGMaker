// 사람 선택 월드맵 아이콘을 맵에 찍는다. 에디터 도구와 월드맵 생성기가 같은 함수를 쓴다.
import { tilePassability } from "@/project/collision";
import { topTileInStack } from "@/project/mapOverlayTiles";
import { cloneTilesetSharingReferenceDocuments } from "@/project/projectClone";
import { WORLDMAP_SELECTED_ICONS, WORLDMAP_SELECTED_ID, WORLDMAP_SELECTED_TEXTURE } from "@/project/defaults/worldmapSelected";
import type { Project } from "@/project/types";

export class WorldmapIconStampError extends Error {
  constructor(message: string, readonly code: string, readonly x?: number, readonly y?: number) {
    super(message);
    this.name = "WorldmapIconStampError";
  }
}

export interface StampedWorldmapIcon {
  readonly summary: string;
  readonly iconId: string;
  readonly sha256: string;
  readonly entrance: { readonly x: number; readonly y: number };
  readonly approach: { readonly x: number; readonly y: number };
  readonly tilesetId: string;
  readonly eventsCreated: false;
}

/** 아이콘 전체와 바로 아래 접근 칸이 맵 안에 있고, 밑줄이 열린 육지일 때만 찍는다. 입구 칸 이름에는 «입구»가 붙는다. */
export function stampSelectedWorldmapIcon(project: Project, mapId: string, iconId: string, at: { x: number; y: number }): StampedWorldmapIcon {
  const map = project.maps[mapId];
  if (!map) throw new WorldmapIconStampError(`맵을 찾을 수 없다: ${mapId}`, "map-not-found");
  const icon = WORLDMAP_SELECTED_ICONS.find((entry) => entry.id === iconId);
  if (!icon) throw new WorldmapIconStampError("사람 선택 목록에 없는 아이콘입니다. list_worldmap_icons에서 id를 읽으세요.", "icon-not-selected");
  const target = project.tilesets[map.tilesetId];
  const source = project.tilesets[WORLDMAP_SELECTED_ID];
  if (!source || !target || target.tileSize !== 16) throw new WorldmapIconStampError("16px 월드맵과 공용 worldmap_selected 타일셋이 필요합니다.", "incompatible-tileset");
  if (!Number.isInteger(at.x) || !Number.isInteger(at.y) || at.x < 0 || at.y < 0
    || at.x + icon.width > map.width || at.y + icon.height >= map.height) {
    throw new WorldmapIconStampError("아이콘과 바로 아래 접근 줄이 맵 안에 있어야 합니다.", "out-of-bounds");
  }
  const entrance = { x: at.x + Math.floor(icon.width / 2), y: at.y + icon.height - 1 };
  const approach = { x: entrance.x, y: entrance.y + 1 };
  const ground = (index: number) => {
    const overlay = map.lowerOverlayTiles?.[index] ?? -1;
    return topTileInStack(map, "lower", index) ?? (overlay >= 0 ? overlay : map.lowerTiles[index] ?? -1);
  };
  for (let dy = 0; dy < icon.height; dy++) for (let dx = 0; dx < icon.width; dx++) {
    const index = (at.y + dy) * map.width + at.x + dx;
    if ((map.upperTiles[index] ?? -1) >= 0 || (map.upperOverlayTiles?.[index] ?? -1) >= 0 || topTileInStack(map, "upper", index) != null) {
      throw new WorldmapIconStampError("아이콘 자리의 위층이 비어 있지 않습니다.", "occupied", at.x + dx, at.y + dy);
    }
    if (icon.role !== "floating" && dy === icon.height - 1) {
      const pass = tilePassability(target, ground(index), -1);
      if (!pass.up || !pass.down || !pass.left || !pass.right) throw new WorldmapIconStampError("밑줄은 열린 육지 받침에만 놓습니다.", "blocked-backing", at.x + dx, at.y + dy);
    }
  }
  if (icon.role !== "floating") {
    const index = approach.y * map.width + approach.x;
    const overlay = map.upperOverlayTiles?.[index] ?? -1;
    const upper = topTileInStack(map, "upper", index) ?? (overlay >= 0 ? overlay : map.upperTiles[index] ?? -1);
    const pass = tilePassability(target, ground(index), upper);
    if (!pass.up || !pass.down || !pass.left || !pass.right) throw new WorldmapIconStampError("입구 바로 아래 접근 칸이 막혔습니다.", "blocked-approach", approach.x, approach.y);
  }
  for (const tile of icon.rows.flat()) {
    if (!source.tileMeta?.[tile] || !source.passability?.[tile]) throw new WorldmapIconStampError("아이콘 원본 칸의 메타·통행이 없습니다.", "incompatible-tileset");
  }
  const owned = cloneTilesetSharingReferenceDocuments(target);
  project.tilesets[map.tilesetId] = owned;
  const grafts = [...(owned.tileGrafts ?? [])];
  const mapping = new Map<number, number>();
  for (const tile of icon.rows.flat()) {
    if (target.image.type === "bundled" && target.image.id === WORLDMAP_SELECTED_TEXTURE) { mapping.set(tile, tile); continue; }
    const existing = grafts.find((graft) => graft.sourceChipset === WORLDMAP_SELECTED_TEXTURE && graft.sourceTile === tile);
    const id = existing?.targetTile ?? owned.count++;
    if (!existing) grafts.push({ targetTile: id, sourceChipset: WORLDMAP_SELECTED_TEXTURE, sourceTile: tile });
    owned.passability[id] = { ...source.passability[tile]! };
    owned.priority[id] = "upper";
    owned.terrain[id] = 0;
    owned.tileMeta ??= [];
    owned.tileMeta[id] = { ...source.tileMeta![tile]! };
    mapping.set(tile, id);
  }
  if (grafts.length) owned.tileGrafts = grafts;
  const entranceSource = icon.rows[icon.height - 1]![Math.floor(icon.width / 2)]!;
  const entranceTile = mapping.get(entranceSource);
  const entranceMeta = entranceTile === undefined ? undefined : owned.tileMeta?.[entranceTile];
  if (entranceMeta && !`${entranceMeta.label ?? ""} ${(entranceMeta.tags ?? []).join(" ")}`.includes("입구")) {
    entranceMeta.label = `${entranceMeta.label ?? icon.name} 입구`;
    entranceMeta.tags = [...(entranceMeta.tags ?? []), "입구"];
  }
  for (let dy = 0; dy < icon.height; dy++) for (let dx = 0; dx < icon.width; dx++) {
    map.upperTiles[(at.y + dy) * map.width + at.x + dx] = mapping.get(icon.rows[dy]![dx]!)!;
  }
  return {
    summary: `${map.name}: ${icon.name} ${icon.width}×${icon.height} (${at.x},${at.y}) 배치`,
    iconId: icon.id, sha256: icon.sha256, entrance, approach, tilesetId: map.tilesetId, eventsCreated: false,
  };
}
