// editor/structureObjectActions.ts
// 「기물」 단위 편집의 store 배선 — 찍힌 배치 하나를 통째로 옮기기·복제·앞뒤·타일로 풀기·삭제.
//
// 데이터는 새로 만들지 않는다. 사람이 기물 패널로 찍을 때 남는 배치 기록(GameMap.structurePlacements:
// 킷 id · 자리 · 찍기 전 타일)을 그대로 읽고 고친다. 그리기는 재시공(restampStructurePlacement)과 같은
// 페인트 경로, 걷어내기는 날것 복원이라 구조물 킷 규약(structurePlacements.ts)을 벗어나지 않는다.

import { setLayerTileAt } from "@/project/mapLayers";
import { clearTileStack } from "@/project/mapOverlayTiles";
import { paintTargetLayer, paintTilesBulk } from "@/editor/tileActions";
import { structureKitUnitCells } from "@/editor/harnessSuggestion/structureKitModel";
import { recordProjectSnapshot } from "@/editor/mapEditHistory";
import { canEditMap, mapEditLockNotice } from "@/editor/mapEditLocks";
import { editorState } from "@/editor/editorState";
import { eraseStructurePlacement, findStructureKit } from "@/editor/structurePlacementActions";
import {
  appendAssembledStructurePlacement,
  captureStructureTiles,
  makeStructurePlacement,
  pushStructurePlacement,
  removeStructurePlacement,
  structurePlacementsOf,
  structureRectFitsMap,
  structureTilesHash,
  type StructureRect,
} from "@/project/structurePlacements";
import {
  duplicateStructureOrigin,
  firstOrderDifference,
  movedStructureRect,
  orderStructurePlacements,
  restoreStructureCells,
  structureLayerCellKey,
  structureReorderPlan,
  type StructureCellRef,
  type StructureReorderDirection,
} from "@/project/structureObjectEdit";
import { store } from "@/project/store";
import type { MapId, SectionStructureKitDef, StructurePlacement } from "@/project/types";

export type StructureObjectResult =
  | { readonly ok: true; readonly placementId: string | null; readonly message: string }
  | { readonly ok: false; readonly message: string };

function fail(message: string): StructureObjectResult {
  return { ok: false, message };
}

function lookup(mapId: MapId, placementId: string): { placement: StructurePlacement; kit: SectionStructureKitDef | undefined } | null {
  const project = store.getCurrent();
  const map = project.maps[mapId];
  const placement = map ? structurePlacementsOf(map).find((entry) => entry.id === placementId) : undefined;
  if (!map || !placement) return null;
  return { placement, kit: findStructureKit(project.tilesets[map.tilesetId], placement.kitId) };
}

/** 인라인 조립 기물(`placement.tiles`)이 실제로 칠한 칸·층 목록. */
function assembledCellRefs(placement: StructurePlacement): StructureCellRef[] {
  const tiles = placement.tiles;
  if (!tiles) return [];
  const refs: StructureCellRef[] = [];
  const mask = tiles.mask;
  for (let dy = 0; dy < placement.h; dy += 1) {
    for (let dx = 0; dx < placement.w; dx += 1) {
      const i = dy * placement.w + dx;
      if (mask && mask[i] !== 1) continue;
      if ((tiles.lower[i] ?? -1) >= 0 || (tiles.lowerOverlay?.[i] ?? -1) >= 0) {
        refs.push({ dx, dy, layer: "lower" });
      }
      if ((tiles.upper[i] ?? -1) >= 0 || (tiles.upperOverlay?.[i] ?? -1) >= 0) {
        refs.push({ dx, dy, layer: "upper" });
      }
    }
  }
  return refs;
}

/** 배치 하나(고정 킷 또는 인라인 조립 기물)가 실제로 칠한 칸·층 목록. */
function placementCellRefs(
  mapId: MapId,
  placement: StructurePlacement,
  kit: SectionStructureKitDef | undefined,
): StructureCellRef[] {
  if (kit) return kitCellRefs(mapId, kit);
  if (placement.tiles) return assembledCellRefs(placement);
  return Array.from({ length: placement.w * placement.h }, (_, i) => [
    { dx: i % placement.w, dy: Math.floor(i / placement.w), layer: "lower" as const },
    { dx: i % placement.w, dy: Math.floor(i / placement.w), layer: "upper" as const },
  ]).flat();
}

/**
 * 이 배치보다 나중에 찍힌 배치들이 **실제로 칠한** 칸·층. 그 칸은 지금 나중 기물의 그림이라 되돌리지 않는다.
 * 사각형 전체로 막으면 듬성한 킷·비정형 조립 건물의 빈 자리에 옮기려는 기물 조각이 남는다.
 */
function cellsPaintedByLaterPlacements(mapId: MapId, placementId: string): Set<string> {
  const project = store.getCurrent();
  const map = project.maps[mapId];
  const out = new Set<string>();
  if (!map) return out;
  const placements = structurePlacementsOf(map);
  const start = placements.findIndex((entry) => entry.id === placementId);
  if (start < 0) return out;
  for (const later of placements.slice(start + 1)) {
    const kit = findStructureKit(project.tilesets[map.tilesetId], later.kitId);
    const cells = placementCellRefs(mapId, later, kit);
    for (const cell of cells) {
      const x = later.x + cell.dx;
      const y = later.y + cell.dy;
      if (x < 0 || y < 0 || x >= map.width || y >= map.height) continue;
      out.add(structureLayerCellKey(cell.layer, y * map.width + x));
    }
  }
  return out;
}

/** 기물이 칠한 칸·층. 칠하기 경로와 같은 층 판정(홈 레이어)을 거쳐, 실제로 써진 층만 되돌리게 한다. */
function kitCellRefs(mapId: MapId, kit: SectionStructureKitDef) {
  const project = store.getCurrent();
  const tileset = project.tilesets[project.maps[mapId]?.tilesetId ?? ""];
  return structureKitUnitCells(kit).map((cell) => ({
    dx: cell.dx,
    dy: cell.dy,
    layer: paintTargetLayer(tileset, cell.layer as "lower" | "upper", cell.tile) as "lower" | "upper",
  }));
}

/** 킷을 rect 자리에 페인트 경로로 찍고, 찍기 전·후를 담은 배치 기록을 돌려준다(맵에는 아직 넣지 않는다). */
function paintKitAt(mapId: MapId, kit: SectionStructureKitDef, rect: StructureRect, base: Partial<StructurePlacement> = {}): StructurePlacement | null {
  const map = store.getCurrent().maps[mapId];
  if (!map) return null;
  const before = captureStructureTiles(map, rect);
  paintTilesBulk(
    mapId,
    structureKitUnitCells(kit).map((cell) => ({ layer: cell.layer, x: rect.x + cell.dx, y: rect.y + cell.dy, tile: cell.tile })),
    { autoConnect: false, clusterExpand: false },
  );
  const stamped = store.getCurrent().maps[mapId];
  if (!stamped) return null;
  const made = makeStructurePlacement(stamped, {
    kitId: kit.id,
    rect,
    before,
    ...(base.id ? { id: base.id } : {}),
    ...(base.source ? { source: base.source } : {}),
  });
  return { ...made, afterHash: structureTilesHash(captureStructureTiles(stamped, rect)) };
}

/** 인라인 조립 기물(`placement.tiles`)을 rect 자리에 날것 대입으로 찍고, 새 배치 레코드를 돌려준다. */
function paintAssembledAt(
  mapId: MapId,
  sourcePlacement: StructurePlacement,
  rect: StructureRect,
  base: Partial<StructurePlacement> = {},
): StructurePlacement | null {
  const tiles = sourcePlacement.tiles;
  const map = store.getCurrent().maps[mapId];
  if (!map || !tiles) return null;
  const before = captureStructureTiles(map, rect);
  const mask = tiles.mask;
  store.updateMap(mapId, (draft) => {
    for (let dy = 0; dy < rect.h; dy += 1) {
      for (let dx = 0; dx < rect.w; dx += 1) {
        const cell = dy * rect.w + dx;
        if (mask && mask[cell] !== 1) continue;
        const x = rect.x + dx;
        const y = rect.y + dy;
        if (x < 0 || y < 0 || x >= draft.width || y >= draft.height) continue;
        const idx = y * draft.width + x;
        const lo = tiles.lower[cell] ?? -1;
        const up = tiles.upper[cell] ?? -1;
        const lo2 = tiles.lowerOverlay?.[cell] ?? -1;
        const up2 = tiles.upperOverlay?.[cell] ?? -1;
        if (lo >= 0) {
          clearTileStack(draft, "lower", idx);
          draft.lowerTiles[idx] = lo;
        }
        if (lo2 >= 0) setLayerTileAt(draft, 2, idx, lo2);
        if (up >= 0) {
          clearTileStack(draft, "upper", idx);
          draft.upperTiles[idx] = up;
        }
        if (up2 >= 0) setLayerTileAt(draft, 4, idx, up2);
      }
    }
  });
  const stamped = store.getCurrent().maps[mapId];
  if (!stamped) return null;
  return makeStructurePlacement(stamped, {
    kitId: sourcePlacement.kitId,
    rect,
    before,
    ...(base.id ? { id: base.id } : {}),
    ...(base.source ?? sourcePlacement.source ? { source: base.source ?? sourcePlacement.source } : {}),
    ...(sourcePlacement.label ? { label: sourcePlacement.label } : {}),
    tiles,
  });
}

function paintPlacementAt(
  mapId: MapId,
  placement: StructurePlacement,
  kit: SectionStructureKitDef | undefined,
  rect: StructureRect,
  base: Partial<StructurePlacement> = {},
): StructurePlacement | null {
  if (kit) return paintKitAt(mapId, kit, rect, base);
  if (placement.tiles) return paintAssembledAt(mapId, placement, rect, base);
  return null;
}

function guard(mapId: MapId): string | null {
  return canEditMap(mapId) ? null : mapEditLockNotice(mapId);
}

/** 기물을 (dx, dy) 칸만큼 통째로 옮긴다. 옮긴 기물은 맨 위(배열 끝)가 된다 — 방금 손댄 것이 보이게. */
export function moveStructureObject(mapId: MapId, placementId: string, dx: number, dy: number): StructureObjectResult {
  if (dx === 0 && dy === 0) return fail("");
  const locked = guard(mapId);
  if (locked) return fail(locked);
  const found = lookup(mapId, placementId);
  if (!found) return fail("기물을 찾지 못했습니다.");
  const { placement, kit } = found;
  if (!kit && !placement.tiles) return fail("원본 기물 정의가 없어 옮길 수 없습니다. 「타일로 풀기」 뒤 칸 단위로 고치세요.");
  const map = store.getCurrent().maps[mapId]!;
  const rect = movedStructureRect(map, placement, dx, dy);
  if (!rect) return fail("기물이 맵 밖으로 나갑니다.");
  recordProjectSnapshot("기물 옮기기", mapId, { kind: "map" });
  const skipLayerCells = cellsPaintedByLaterPlacements(mapId, placementId);
  const refs = placementCellRefs(mapId, placement, kit);
  store.updateMap(mapId, (draft) => {
    restoreStructureCells(draft, placement, refs, { skipLayerCells });
    removeStructurePlacement(draft, placementId);
  });
  const next = paintPlacementAt(mapId, placement, kit, rect, { id: placement.id, ...(placement.source ? { source: placement.source } : {}) });
  if (!next) return fail("기물을 옮기지 못했습니다.");
  store.updateMap(mapId, (draft) => pushStructurePlacement(draft, next));
  return { ok: true, placementId: next.id, message: "" };
}

/** 같은 기물을 바로 옆(오른쪽·아래·왼쪽·위 중 빈 곳)에 하나 더 찍는다. */
export function duplicateStructureObject(mapId: MapId, placementId: string): StructureObjectResult {
  const locked = guard(mapId);
  if (locked) return fail(locked);
  const found = lookup(mapId, placementId);
  if (!found) return fail("기물을 찾지 못했습니다.");
  const { placement, kit } = found;
  if (!kit && !placement.tiles) return fail("원본 기물 정의가 없어 복제할 수 없습니다.");
  const map = store.getCurrent().maps[mapId]!;
  const origin = duplicateStructureOrigin(map, placement);
  if (!origin) return fail("옆에 빈자리가 없어 복제하지 못했습니다.");
  recordProjectSnapshot("기물 복제", mapId, { kind: "map" });
  const next = paintPlacementAt(mapId, placement, kit, { x: origin.x, y: origin.y, w: placement.w, h: placement.h }, placement.source ? { source: placement.source } : {});
  if (!next) return fail("기물을 복제하지 못했습니다.");
  store.updateMap(mapId, (draft) => pushStructurePlacement(draft, next));
  return { ok: true, placementId: next.id, message: "복제했습니다." };
}

/**
 * 겹친 기물끼리 앞/뒤를 바꾼다. 순서가 갈라지는 자리부터 위쪽 기물을 날것으로 걷어 낸 뒤(되감기)
 * 새 순서대로 다시 찍는다 — 각 기물의 「찍기 전」 기록이 새 순서에서도 맞게 다시 떠진다.
 */
export function reorderStructureObject(mapId: MapId, placementId: string, direction: StructureReorderDirection): StructureObjectResult {
  const locked = guard(mapId);
  if (locked) return fail(locked);
  const map = store.getCurrent().maps[mapId];
  if (!map) return fail("맵을 찾지 못했습니다.");
  const placements = structurePlacementsOf(map);
  const order = structureReorderPlan(placements, placementId, direction);
  if (!order) return fail(direction === "front" ? "위에 겹친 기물이 없습니다." : "아래에 겹친 기물이 없습니다.");
  const start = firstOrderDifference(placements.map((placement) => placement.id), order);
  const tileset = store.getCurrent().tilesets[map.tilesetId];
  const chain = placements.slice(start);
  const kits = new Map<string, SectionStructureKitDef | undefined>();
  for (const placement of chain) {
    const kit = findStructureKit(tileset, placement.kitId);
    if (!kit && !placement.tiles) return fail("겹친 기물 중 원본 정의가 없는 것이 있어 순서를 바꿀 수 없습니다.");
    kits.set(placement.id, kit);
  }
  recordProjectSnapshot(direction === "front" ? "기물 앞으로" : "기물 뒤로", mapId, { kind: "map" });
  store.updateMap(mapId, (draft) => {
    for (const placement of [...chain].reverse()) restoreStructureCells(draft, placement, placementCellRefs(mapId, placement, kits.get(placement.id)));
  });
  const repainted = new Map<string, StructurePlacement>();
  for (const id of order.slice(start)) {
    const placement = chain.find((entry) => entry.id === id)!;
    const next = paintPlacementAt(mapId, placement, kits.get(id), { x: placement.x, y: placement.y, w: placement.w, h: placement.h }, { id, ...(placement.source ? { source: placement.source } : {}) });
    if (next) repainted.set(id, { ...placement, before: next.before, afterHash: next.afterHash, stampedAt: next.stampedAt });
  }
  store.updateMap(mapId, (draft) => {
    const current = structurePlacementsOf(draft).map((placement) => repainted.get(placement.id) ?? placement);
    draft.structurePlacements = orderStructurePlacements(current, order);
  });
  return { ok: true, placementId, message: direction === "front" ? "앞으로 보냈습니다." : "뒤로 보냈습니다." };
}

/** 기물 기록만 떼어 낸다 — 그림(타일)은 그대로 남고, 이후로는 「바닥」·「상위」에서 칸 단위로 고친다. */
export function unpackStructureObject(mapId: MapId, placementId: string): StructureObjectResult {
  const locked = guard(mapId);
  if (locked) return fail(locked);
  if (!lookup(mapId, placementId)) return fail("기물을 찾지 못했습니다.");
  recordProjectSnapshot("타일로 풀기", mapId, { kind: "map" });
  store.updateMap(mapId, (draft) => {
    removeStructurePlacement(draft, placementId);
  });
  return { ok: true, placementId: null, message: "타일로 풀었습니다. 칸마다 고치려면 「바닥」·「상위」로 가세요." };
}

/** 기물을 지운다 — 찍기 전 타일로 되돌린다(구조물 지우기와 같은 경로). */
export function deleteStructureObject(mapId: MapId, placementId: string): StructureObjectResult {
  const locked = guard(mapId);
  if (locked) return fail(locked);
  const result = eraseStructurePlacement(mapId, placementId);
  if (result.kind === "not-found") return fail("기물을 찾지 못했습니다.");
  return { ok: true, placementId: null, message: "" };
}

/** 고른 기물 id 를 지금 맵 기준으로 확인한다. 사라졌으면 null 로 내린다. */
export function selectedStructurePlacement(mapId: MapId | null): StructurePlacement | null {
  const id = editorState.get().selectedStructureId;
  if (!id || !mapId) return null;
  const map = store.getCurrent().maps[mapId];
  return map ? structurePlacementsOf(map).find((placement) => placement.id === id) ?? null : null;
}

/**
 * 타일로 직접 조립한 사각 영역을 인라인 조립 기물(`tiles` + 선택적 `mask`)로 묶는다.
 * `backgroundLower`를 주면 해당 바닥 타일과 같고 상위/덧층이 비어 있는 칸은 빈 모서리(`mask=0`)로 제외해
 * ㄱ/ㄴ자 비정형 건물도 통째로 옮기거나 복제할 수 있게 한다.
 */
export function groupRegionAsStructureObject(
  mapId: MapId,
  rect: StructureRect,
  options: { readonly label?: string; readonly backgroundLower?: number; readonly kitId?: string; readonly source?: "ai" } = {},
): StructureObjectResult {
  const locked = guard(mapId);
  if (locked) return fail(locked);
  const map = store.getCurrent().maps[mapId];
  if (!map || !structureRectFitsMap(rect, map)) return fail("맵 범위 안의 영역을 선택하세요.");
  const bg = options.backgroundLower ?? map.lowerTiles[0] ?? 0;
  const count = rect.w * rect.h;
  const before = {
    lower: new Array<number>(count).fill(bg),
    upper: new Array<number>(count).fill(-1),
  };
  recordProjectSnapshot("기물로 묶기", mapId, { kind: "map" });
  let createdId: string | null = null;
  store.updateMap(mapId, (draft) => {
    const made = appendAssembledStructurePlacement(draft, {
      kitId: options.kitId ?? "assembled:custom",
      label: options.label ?? `조립 기물 (${rect.w}×${rect.h})`,
      rect,
      before,
      ...(options.source ? { source: options.source } : {}),
    });
    createdId = made?.id ?? null;
  });
  if (!createdId) return fail("묶을 타일이 없는 빈 영역입니다.");
  return { ok: true, placementId: createdId, message: "기물로 묶었습니다." };
}
