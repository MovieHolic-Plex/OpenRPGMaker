// editor/structureObjectEditorModel.ts
// 현대 「기물 편집기」의 순수 모델 — 칸별 통행(○/✕/★ · 4방향) · 배치 층 · 카운터 · 기능 지점 · 배치 이벤트 탐색.
//
// 구시대 structureKitEditorDialog(480칸 원시 타일 조립 · AI 학습 폼)를 대체하는
// 「구워진 픽셀 기물」 중심 모델이다. 모든 함수는 DOM·store 비의존 순수 함수로 유지한다.

import { structureKitSize } from "@/editor/harnessSuggestion/structureKitModel";
import { paintTargetLayer } from "@/editor/tileActions";
import { isCounterTile, isTableOrDeskLabel, isTableOrDeskTile } from "@/project/counterTiles";
import { TILE } from "@/project/defaults/constants";
import { eventAtPoint } from "@/project/eventFootprintQuery";
import {
  structurePlacementIsOverpainted,
  structurePlacementsOf,
} from "@/project/structurePlacements";
import { isUpperOnlyOverlayTile } from "@/project/tilesetHarness";
import { passageMarkForTile, type PassageMark } from "@/project/tilesetPassage";
import type {
  GameEvent,
  GameMap,
  PassFlag,
  SectionStructureKitDef,
  StructureKitPart,
  StructureKitPartKind,
  StructurePlacement,
  TilesetDef,
} from "@/project/types";

export type ObjectCellLayer = "empty" | "lower" | "upper" | "both";

export type ObjectPassagePreset = "all-blocked" | "top-star-bottom-blocked" | "all-open";

export type ObjectPointKind = Extract<
  StructureKitPartKind,
  "entrance" | "interact" | "keeper" | "seat" | "sign"
>;

export const OBJECT_POINT_OPTIONS: readonly {
  readonly kind: ObjectPointKind;
  readonly label: string;
  readonly short: string;
  readonly hint: string;
}[] = [
  { kind: "interact", label: "조사", short: "조", hint: "플레이어가 조사·상호작용하는 자리" },
  { kind: "entrance", label: "입구", short: "입", hint: "문·출입구(장소 이동 연결 기준)" },
  { kind: "keeper", label: "점원", short: "점", hint: "상점 주인·NPC가 서는 자리" },
  { kind: "seat", label: "좌석", short: "좌", hint: "의자·벤치 등 앉는 자리" },
  { kind: "sign", label: "간판", short: "간", hint: "표지판·게시판 읽는 자리" },
];

export interface ObjectEditorCellInfo {
  readonly dx: number;
  readonly dy: number;
  readonly lowerTile: number;
  readonly upperTile: number;
  /** 통행·카운터 편집 대상이 되는 대표 타일(상위가 있으면 상위, 없으면 바닥). 비었으면 -1. */
  readonly activeTile: number;
  readonly hasTile: boolean;
  /** 킷 행렬 기준 층(lower / upper / both / empty). */
  readonly kitLayer: ObjectCellLayer;
  /** 실제 맵에 찍힐 때의 유효 층(칩셋 홈 레이어 반영). */
  readonly effectiveLayer: "lower" | "upper" | null;
  /** 투명 덧그림 전용 타일 여부(바닥으로 내리면 투명 배경이 비칠 수 있음). */
  readonly isUpperOnlyTile: boolean;
  readonly passageMark: PassageMark | null;
  readonly passability: PassFlag | null;
  readonly counter: boolean;
  /** '테이블'·'탁자'·'책상' 기물 칸인지 여부(이 경우에만 너머 대화를 켤 수 있다). */
  readonly counterAllowed: boolean;
  /** 같은 타일셋 안의 다른 킷 몇 개가 이 타일을 함께 쓰는지. 0이면 이 기물 전용 타일. */
  readonly sharedWithOtherKits: number;
  /** 이 칸을 덮는 기능 지점(부위) 목록. */
  readonly parts: readonly StructureKitPart[];
}

/** 이 타일셋의 다른 킷들이 참조하는 타일 번호별 사용 횟수 맵. */
export function countTileUsageInOtherKits(
  tileset: TilesetDef,
  excludeKitId: string,
): ReadonlyMap<number, number> {
  const counts = new Map<number, number>();
  for (const candidate of tileset.structureKits ?? []) {
    if (candidate.kind !== "section" || candidate.id === excludeKitId) continue;
    const seenInKit = new Set<number>();
    for (const row of candidate.rows) {
      for (const tile of row.tiles) {
        if (tile !== TILE.EMPTY && tile >= 0) seenInKit.add(tile);
      }
      for (const tile of row.upperTiles ?? []) {
        if (tile !== TILE.EMPTY && tile >= 0) seenInKit.add(tile);
      }
    }
    for (const tile of seenInKit) {
      counts.set(tile, (counts.get(tile) ?? 0) + 1);
    }
  }
  return counts;
}

/** 킷의 (dx, dy) 칸에 대한 통행·층·카운터·지점 정보를 한 번에 계산한다. */
export function inspectObjectCell(
  tileset: TilesetDef,
  kit: SectionStructureKitDef,
  dx: number,
  dy: number,
  otherKitUsage?: ReadonlyMap<number, number>,
): ObjectEditorCellInfo {
  const row = kit.rows[dy];
  const lowerTile = row?.tiles[dx] ?? TILE.EMPTY;
  const upperTile = row?.upperTiles?.[dx] ?? TILE.EMPTY;
  const hasLower = lowerTile !== TILE.EMPTY && lowerTile >= 0;
  const hasUpper = upperTile !== TILE.EMPTY && upperTile >= 0;
  const activeTile = hasUpper ? upperTile : hasLower ? lowerTile : TILE.EMPTY;
  const hasTile = activeTile >= 0;
  const kitLayer: ObjectCellLayer = hasLower && hasUpper
    ? "both"
    : hasUpper
      ? "upper"
      : hasLower
        ? "lower"
        : "empty";
  const effectiveLayer: "lower" | "upper" | null = !hasTile
    ? null
    : (paintTargetLayer(tileset, hasUpper ? "upper" : "lower", activeTile) as "lower" | "upper");
  const passageMark = hasTile ? passageMarkForTile(tileset, activeTile) : null;
  const passability = hasTile ? (tileset.passability[activeTile] ?? null) : null;
  const counterAllowed = hasTile
    ? (isTableOrDeskTile(tileset, activeTile)
      || (!(tileset.tileMeta?.[activeTile]?.label ?? "").trim() && isTableOrDeskLabel(kit.name)))
    : false;
  const counter = counterAllowed && isCounterTile(tileset, activeTile);
  const sharedWithOtherKits = hasTile ? (otherKitUsage?.get(activeTile) ?? 0) : 0;
  const parts = (kit.parts ?? []).filter(
    (part) => dx >= part.dx && dx < part.dx + part.w && dy >= part.dy && dy < part.dy + part.h,
  );

  return {
    dx,
    dy,
    lowerTile,
    upperTile,
    activeTile,
    hasTile,
    kitLayer,
    effectiveLayer,
    isUpperOnlyTile: hasTile ? isUpperOnlyOverlayTile(tileset, activeTile) : false,
    passageMark,
    passability,
    counter,
    counterAllowed,
    sharedWithOtherKits,
    parts,
  };
}

/** 킷 전체 칸의 통행 프리셋 대상(타일 번호 → 마크)을 계산한다. */
export function computePresetPassageTargets(
  kit: SectionStructureKitDef,
  preset: ObjectPassagePreset,
): readonly { readonly tile: number; readonly mark: PassageMark }[] {
  const byTile = new Map<number, PassageMark>();
  const lastRow = Math.max(0, kit.height - 1);
  for (let dy = 0; dy < kit.height; dy += 1) {
    const row = kit.rows[dy];
    if (!row) continue;
    for (let dx = 0; dx < kit.width; dx += 1) {
      const upper = row.upperTiles?.[dx] ?? TILE.EMPTY;
      const lower = row.tiles[dx] ?? TILE.EMPTY;
      const tile = upper !== TILE.EMPTY && upper >= 0
        ? upper
        : lower !== TILE.EMPTY && lower >= 0
          ? lower
          : TILE.EMPTY;
      if (tile < 0) continue;
      let mark: PassageMark;
      if (preset === "all-blocked") {
        mark = "x";
      } else if (preset === "all-open") {
        mark = "o";
      } else {
        // 입체 가구/선반 기본: 높이 2칸 이상이면 윗줄은 머리 위(★), 맨 아랫줄(발밑)은 막힘(✕).
        mark = kit.height >= 2 && dy < lastRow ? "star" : "x";
      }
      // 같은 타일이 위·아래 줄에 모두 쓰이면 아랫줄(발밑) 판정이 우선한다.
      byTile.set(tile, mark);
    }
  }
  return [...byTile.entries()].map(([tile, mark]) => ({ tile, mark }));
}

/** 킷에서 실제 그림이 들어 있는 첫 번째 칸 좌표를 돌려준다(초기 선택 칸). */
export function firstOccupiedObjectCell(kit: SectionStructureKitDef): { readonly dx: number; readonly dy: number } {
  // 아랫줄부터 보면 발밑 칸이 바로 잡히기 쉬우나, 좌상단부터 순회해 첫 유타일 칸을 기본 선택으로 쓴다.
  for (let dy = 0; dy < kit.height; dy += 1) {
    const row = kit.rows[dy];
    if (!row) continue;
    for (let dx = 0; dx < kit.width; dx += 1) {
      const upper = row.upperTiles?.[dx] ?? TILE.EMPTY;
      const lower = row.tiles[dx] ?? TILE.EMPTY;
      if ((upper !== TILE.EMPTY && upper >= 0) || (lower !== TILE.EMPTY && lower >= 0)) {
        return { dx, dy };
      }
    }
  }
  return { dx: 0, dy: 0 };
}

/**
 * 킷의 (dx, dy) 칸 타일을 지정한 층(lower / upper)으로 옮긴 새 킷을 돌려준다.
 * 바닥·상위 두 층이 모두 채워진 칸(겹친 칸)은 한쪽 타일이 조용히 사라지지 않도록 그대로 보존한다.
 */
export function setKitCellLayer(
  kit: SectionStructureKitDef,
  dx: number,
  dy: number,
  targetLayer: "lower" | "upper",
): SectionStructureKitDef {
  if (dx < 0 || dy < 0 || dx >= kit.width || dy >= kit.height) return kit;
  const row = kit.rows[dy];
  if (!row) return kit;
  const lower = row.tiles[dx] ?? TILE.EMPTY;
  const upper = row.upperTiles?.[dx] ?? TILE.EMPTY;
  const hasLower = lower !== TILE.EMPTY && lower >= 0;
  const hasUpper = upper !== TILE.EMPTY && upper >= 0;
  // 두 층 모두 타일이 있으면 어느 한쪽을 덮어쓰거나 버리지 않는다.
  if (hasLower && hasUpper) return kit;
  const tile = hasUpper ? upper : hasLower ? lower : TILE.EMPTY;
  if (tile < 0) return kit;
  const alreadyMatches = targetLayer === "upper"
    ? upper === tile && lower === TILE.EMPTY
    : lower === tile && upper === TILE.EMPTY;
  if (alreadyMatches) return kit;

  const nextRows = kit.rows.map((entry, rowIndex) => {
    if (rowIndex !== dy) return entry;
    const nextLower = [...entry.tiles];
    const nextUpper = entry.upperTiles
      ? [...entry.upperTiles]
      : Array.from({ length: kit.width }, () => TILE.EMPTY);
    if (targetLayer === "upper") {
      nextLower[dx] = TILE.EMPTY;
      nextUpper[dx] = tile;
    } else {
      nextLower[dx] = tile;
      nextUpper[dx] = TILE.EMPTY;
    }
    const hasAnyUpper = nextUpper.some((value) => value !== TILE.EMPTY);
    return hasAnyUpper
      ? { ...entry, tiles: nextLower, upperTiles: nextUpper }
      : { ...entry, tiles: nextLower, upperTiles: undefined };
  });
  return { ...kit, rows: nextRows };
}

/** 킷의 지정 층(lower/upper)에 실제로 들어 있는 타일 번호 집합. */
export function kitTilesOnLayer(
  kit: SectionStructureKitDef,
  layer: "lower" | "upper",
): ReadonlySet<number> {
  const tiles = new Set<number>();
  for (const row of kit.rows) {
    const list = layer === "upper" ? (row.upperTiles ?? []) : row.tiles;
    for (const tile of list) {
      if (tile !== TILE.EMPTY && tile >= 0) tiles.add(tile);
    }
  }
  return tiles;
}

/**
 * 킷의 층을 바꾼 뒤 타일셋 전역 레이어 오버라이드(`setTileLayerOverride`)를 안전하게 걸 수 있는
 * 타일만 걸러낸다. 반대 층(예: 보존된 2층 칸)에도 같은 타일이 남아 있으면 전역 오버라이드가
 * 그 칸을 잘못된 층으로 라우팅해 타일을 유실시키므로 제외한다.
 */
export function safeLayerOverrideTiles(
  kit: SectionStructureKitDef,
  candidateTiles: Iterable<number>,
  targetLayer: "lower" | "upper",
): { readonly safe: readonly number[]; readonly skippedOpposite: readonly number[] } {
  const oppositeLayer = targetLayer === "upper" ? "lower" : "upper";
  const oppositeTiles = kitTilesOnLayer(kit, oppositeLayer);
  const safe: number[] = [];
  const skippedOpposite: number[] = [];
  const seen = new Set<number>();
  for (const tile of candidateTiles) {
    if (tile < 0 || seen.has(tile)) continue;
    seen.add(tile);
    if (oppositeTiles.has(tile)) skippedOpposite.push(tile);
    else safe.push(tile);
  }
  return { safe, skippedOpposite };
}

/** 킷에서 바닥·상위 두 층이 모두 채워진 칸 수를 센다. */
export function countTwoLayerCells(kit: SectionStructureKitDef): number {
  let count = 0;
  for (let dy = 0; dy < kit.height; dy += 1) {
    const row = kit.rows[dy];
    if (!row) continue;
    for (let dx = 0; dx < kit.width; dx += 1) {
      const lower = row.tiles[dx] ?? TILE.EMPTY;
      const upper = row.upperTiles?.[dx] ?? TILE.EMPTY;
      if (lower !== TILE.EMPTY && lower >= 0 && upper !== TILE.EMPTY && upper >= 0) count += 1;
    }
  }
  return count;
}

/** 킷의 단일 층 유타일 칸만 지정한 층으로 일괄 이동한다(두 층이 겹친 칸은 보존). */
export function setKitAllCellsLayer(
  kit: SectionStructureKitDef,
  targetLayer: "lower" | "upper",
): SectionStructureKitDef {
  let next = kit;
  for (let dy = 0; dy < kit.height; dy += 1) {
    for (let dx = 0; dx < kit.width; dx += 1) {
      next = setKitCellLayer(next, dx, dy, targetLayer);
    }
  }
  return next;
}

/** (dx, dy) 1칸에 지정한 종류의 기능 지점을 토글한다(이미 있으면 제거, 없으면 추가). */
export function toggleObjectPoint(
  kit: SectionStructureKitDef,
  dx: number,
  dy: number,
  kind: ObjectPointKind,
  newId: string,
): SectionStructureKitDef {
  if (dx < 0 || dy < 0 || dx >= kit.width || dy >= kit.height) return kit;
  const existing = kit.parts ?? [];
  const exactIndex = existing.findIndex(
    (part) => part.dx === dx && part.dy === dy && part.w === 1 && part.h === 1 && part.kind === kind,
  );
  if (exactIndex >= 0) {
    const nextParts = existing.filter((_, idx) => idx !== exactIndex);
    return nextParts.length > 0 ? { ...kit, parts: nextParts } : { ...kit, parts: undefined };
  }
  const nextPart: StructureKitPart = { id: newId, kind, dx, dy, w: 1, h: 1 };
  return { ...kit, parts: [...existing, nextPart] };
}

/** 킷에서 쓰인 고유 타일 번호 목록(정렬됨). */
export function kitUniqueTileIds(kit: SectionStructureKitDef): readonly number[] {
  const tiles = new Set<number>();
  for (const row of kit.rows) {
    for (const tile of row.tiles) if (tile !== TILE.EMPTY && tile >= 0) tiles.add(tile);
    for (const tile of row.upperTiles ?? []) if (tile !== TILE.EMPTY && tile >= 0) tiles.add(tile);
  }
  return [...tiles].sort((a, b) => a - b);
}

/** 이 맵에서 해당 킷을 사용하는 배치 목록. */
export function placementsUsingKitOnMap(map: GameMap | undefined, kitId: string): readonly StructurePlacement[] {
  if (!map) return [];
  return structurePlacementsOf(map).filter((placement) => placement.kitId === kitId);
}

/** 배치가 찍힌 뒤 덧칠되었거나 킷 크기가 바뀌어 「원래 모습으로 복원」이 필요한가. */
export function structurePlacementNeedsRestamp(
  map: GameMap,
  placement: StructurePlacement,
  kit: SectionStructureKitDef | undefined,
): boolean {
  if (!kit) return false;
  const size = structureKitSize(kit);
  if (size.width !== placement.w || size.height !== placement.h) return true;
  return structurePlacementIsOverpainted(map, placement);
}

export interface PlacementEventAnchor {
  readonly x: number;
  readonly y: number;
  readonly existingEvent: GameEvent | undefined;
}

/**
 * 기물 배치에 상호작용 이벤트를 붙이거나 기존 이벤트를 열 때 쓸 기준 좌표.
 * 1) 클릭한 칸이나 기물 영역 안에 이미 이벤트가 있으면 그 이벤트를 바로 돌려준다.
 * 2) 없으면 클릭한 칸(배치 안) → 조사/입구/점원 지점 → 아랫줄 가운데 순으로 고른다.
 */
export function resolvePlacementEventAnchor(
  map: GameMap,
  placement: StructurePlacement,
  kit: SectionStructureKitDef | undefined,
  clickedCell?: { readonly x: number; readonly y: number },
): PlacementEventAnchor {
  const inside = (x: number, y: number): boolean =>
    x >= placement.x && x < placement.x + placement.w && y >= placement.y && y < placement.y + placement.h
    && x >= 0 && y >= 0 && x < map.width && y < map.height;

  // 1) 클릭한 칸에 이미 이벤트가 있으면 최우선.
  if (clickedCell && inside(clickedCell.x, clickedCell.y)) {
    const atClick = eventAtPoint(map, clickedCell.x, clickedCell.y);
    if (atClick) return { x: clickedCell.x, y: clickedCell.y, existingEvent: atClick };
  }

  // 2) 기물 기능 지점(조사·입구·점원)에 이벤트가 있는지 확인.
  const priorityKinds: readonly StructureKitPartKind[] = ["interact", "entrance", "keeper", "sign", "seat"];
  const orderedParts = [...(kit?.parts ?? [])].sort((a, b) => {
    const ai = priorityKinds.indexOf(a.kind);
    const bi = priorityKinds.indexOf(b.kind);
    return (ai < 0 ? 99 : ai) - (bi < 0 ? 99 : bi);
  });
  for (const part of orderedParts) {
    const px = placement.x + part.dx;
    const py = placement.y + part.dy;
    if (!inside(px, py)) continue;
    const found = eventAtPoint(map, px, py);
    if (found) return { x: px, y: py, existingEvent: found };
  }

  // 3) 기물 영역 전체에서 기존 이벤트 탐색(아랫줄부터 — 플레이어가 맞닿는 면 우선).
  for (let y = placement.y + placement.h - 1; y >= placement.y; y -= 1) {
    for (let x = placement.x; x < placement.x + placement.w; x += 1) {
      if (!inside(x, y)) continue;
      const found = eventAtPoint(map, x, y);
      if (found) return { x, y, existingEvent: found };
    }
  }

  // 4) 기존 이벤트가 없으므로 새 이벤트 기준 좌표를 정한다.
  if (clickedCell && inside(clickedCell.x, clickedCell.y)) {
    return { x: clickedCell.x, y: clickedCell.y, existingEvent: undefined };
  }
  for (const part of orderedParts) {
    const px = placement.x + part.dx;
    const py = placement.y + part.dy;
    if (inside(px, py)) return { x: px, y: py, existingEvent: undefined };
  }
  const fallbackX = Math.min(map.width - 1, Math.max(0, placement.x + Math.floor(placement.w / 2)));
  const fallbackY = Math.min(map.height - 1, Math.max(0, placement.y + placement.h - 1));
  return { x: fallbackX, y: fallbackY, existingEvent: undefined };
}
