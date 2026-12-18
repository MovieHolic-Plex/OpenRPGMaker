// project/composerPlacements.ts
// 테마 야외/실내 구성기(Board.stamp 등)가 맵에 찍는 건물·소품·차량을 에디터 기물 편집용
// StructurePlacement(source: "ai")로 기록하기 위한 공통 추적기.
import { captureStructureTiles, makeStructurePlacement, structureRectFitsMap } from "./structurePlacements";
import type { GameMap, StructurePlacement, TilesetDef } from "./types";

export interface ComposerPlacementTracker {
  readonly placements: StructurePlacement[];
  track<T>(kitId: string, x: number, y: number, w: number, h: number, write: () => T): T;
  truncate(len: number): void;
  removeAt(x: number, y: number, kitId?: string): void;
  refreshLast(): void;
}

export function createComposerPlacementTracker(
  width: number,
  height: number,
  layers: { lower: number[]; upper: number[]; lowerOverlay?: number[]; upperOverlay?: number[] },
): ComposerPlacementTracker {
  const asMap = {
    width,
    height,
    lowerTiles: layers.lower,
    upperTiles: layers.upper,
    ...(layers.lowerOverlay ? { lowerOverlayTiles: layers.lowerOverlay } : {}),
    ...(layers.upperOverlay ? { upperOverlayTiles: layers.upperOverlay } : {}),
  } as GameMap;
  const placements: StructurePlacement[] = [];
  return {
    placements,
    track(kitId, x, y, w, h, write) {
      const rect = { x, y, w, h };
      const before = structureRectFitsMap(rect, asMap) ? captureStructureTiles(asMap, rect) : undefined;
      const result = write();
      if (before && result !== false) {
        placements.push(makeStructurePlacement(asMap, { kitId, rect, before, source: "ai" }));
      }
      return result;
    },
    truncate(len) {
      if (len < placements.length) placements.length = Math.max(0, len);
    },
    removeAt(x, y, kitId) {
      for (let i = placements.length - 1; i >= 0; i--) {
        const p = placements[i]!;
        if (p.x === x && p.y === y && (kitId === undefined || p.kitId === kitId)) {
          placements.splice(i, 1);
          return;
        }
      }
    },
    refreshLast() {
      const last = placements[placements.length - 1];
      if (!last) return;
      placements[placements.length - 1] = makeStructurePlacement(asMap, {
        id: last.id,
        kitId: last.kitId,
        rect: { x: last.x, y: last.y, w: last.w, h: last.h },
        before: last.before,
        source: last.source,
      });
    },
  };
}

export interface RecordedStampCell {
  readonly idx: number;
  readonly lo: number;
  readonly up: number;
}

export interface RecordedComposerStamp {
  readonly kitId: string;
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly cells: readonly RecordedStampCell[];
}

export interface DeferredPlacementRecorder {
  readonly stamps: RecordedComposerStamp[];
  record(kitId: string, x: number, y: number, w: number, h: number, cells: readonly RecordedStampCell[]): void;
  truncate(len: number): void;
  removeAt(x: number, y: number, kitId?: string): void;
  build(baseLower: readonly number[], baseUpper?: readonly number[]): StructurePlacement[];
}

/**
 * 바닥 오토타일(finalizeGround / resolve / paintGround)이 건물 배치 이후에 계산되는 구성기용 기록기.
 * 스탬프 순서대로 셀 쓰기 내역만 모아 두었다가, 최종 순수 바닥(`baseLower`) 위에서 재현해
 * 건물·소품을 옮기거나 지웠을 때 밑바닥 오토타일이 자연스럽게 복원되도록 `before`와 `afterHash`를 만든다.
 */
export function createDeferredPlacementRecorder(width: number, height: number): DeferredPlacementRecorder {
  const stamps: RecordedComposerStamp[] = [];
  return {
    stamps,
    record(kitId, x, y, w, h, cells) {
      stamps.push({ kitId, x, y, w, h, cells });
    },
    truncate(len) {
      if (len < stamps.length) stamps.length = Math.max(0, len);
    },
    removeAt(x, y, kitId) {
      for (let i = stamps.length - 1; i >= 0; i--) {
        const s = stamps[i]!;
        if (s.x === x && s.y === y && (kitId === undefined || s.kitId === kitId)) {
          stamps.splice(i, 1);
          return;
        }
      }
    },
    build(baseLower, baseUpper) {
      const lower = [...baseLower];
      const upper = baseUpper ? [...baseUpper] : new Array<number>(width * height).fill(-1);
      const asMap = { width, height, lowerTiles: lower, upperTiles: upper } as GameMap;
      const placements: StructurePlacement[] = [];
      for (const s of stamps) {
        const rect = { x: s.x, y: s.y, w: s.w, h: s.h };
        const before = structureRectFitsMap(rect, asMap) ? captureStructureTiles(asMap, rect) : undefined;
        for (const c of s.cells) {
          if (c.lo >= 0) lower[c.idx] = c.lo;
          if (c.up >= 0) upper[c.idx] = c.up;
        }
        if (before) {
          placements.push(makeStructurePlacement(asMap, { kitId: s.kitId, rect, before, source: "ai" }));
        }
      }
      return placements;
    },
  };
}

/** 타일셋에 실제로 존재하는 section 킷 배치만 맵의 structurePlacements 로 반영한다(replace 시 이전 배치 교체). */
export function applyComposerPlacements(
  map: GameMap,
  tileset: TilesetDef | undefined,
  placements: readonly StructurePlacement[] | undefined,
): void {
  if (!placements?.length) {
    delete map.structurePlacements;
    return;
  }
  const validIds = new Set(
    (tileset?.structureKits ?? []).filter((kit) => kit.kind === "section").map((kit) => kit.id),
  );
  const kept = validIds.size > 0
    ? placements.filter((placement) => validIds.has(placement.kitId))
    : [...placements];
  if (kept.length > 0) map.structurePlacements = kept;
  else delete map.structurePlacements;
}
