// editor/terrainRepair.ts
// 기존 맵의 엉망인 지형을 결정론적으로 복구·정규화한다.
// 집터(structurePlacements)·문앞·이벤트·잠금칸(lockedCells)을 보존하면서:
//   1. cleanStrayOverlays : 평지 잔류 투명 충돌 오버레이(557 등) 제거 + 빠진 테두리 오버레이 복구
//   2. smoothWater        : 1칸 폭 톱니 물가·고립 물웅덩이 스무딩
//   3. healCliffs         : 고아 절벽·잘린 남쪽 절벽·1칸 틈새를 1:1 격자로 재봉합 (옵션: 구 map.relief 안전 전환)
//   4. cleanConflicts     : 물·절벽 위 떠 있는 소품/나무, 고아 나무, 마른 땅 고아 다리 정리
//   5. polishAutotiles    : 저장 시점 오토타일 마스크(물가·모래·흙길) 재계산 + waterDepth 동기화
//   6. connectPlateaus    : 고립된 높은 땅(1~3단)에 돌계단 자동 연결

import {
  activeFlatCliffSpec,
  applyFlatHillGridToDraft,
  buildWaterTileSet,
  detectFlatTerrainMode,
  inferFlatHillLevels,
  MAX_FLAT_HILL_TIER,
  planFlatStairOnDraft,
  type FlatCliffSpec,
} from "@/editor/flatGridTerrain";
import {
  auditMapTerrain,
  clampTerrainRect,
  findOrphanBridgeCells,
  isBridgeDeckTile,
  isWaterCellAt,
  structureCellSet,
  type TerrainAuditReport,
} from "@/editor/terrainAudit";
import { copiedTerrainMap } from "@/editor/terrainDesignPlans";
import { terrainMaterialTile } from "@/editor/terrainMaterials";
import { reliefAccess } from "@/editor/tools/reliefAccess";
import { commitWorkedMap, validateBakedStructures } from "@/editor/tools/reliefTools";
import { polishMapTerrain, type TerrainPolishRect } from "@/editor/tools/v3/terrainPolish";
import { resolveAutotile, type AutotilePoint } from "@/editor/tools/v3/rmTypeExpander";
import { autotileGroupsForTileset } from "@/project/defaults/autotileGroups";
import { TILE } from "@/project/defaults/constants";
import { LAYOUT_TREE_CANOPY_IDS, LAYOUT_TREE_TRUNK_IDS } from "@/project/lint/layoutPlacementValidate";
import { isCombinedTownCompatibleTileset } from "@/project/tilesetHarness/combinedTown";
import { compactMapLayers, layerTileAt, setLayerTileAt } from "@/project/mapLayers";
import { clearTileStack } from "@/project/mapOverlayTiles";
import { hasRelief } from "@/project/relief/walk";
import { structurePlacementsOf } from "@/project/structurePlacements";
import { terrainLocked } from "@/project/terrainDesign";
import type { GameMap, Project, TilesetDef } from "@/project/types";

export type TerrainRepairFix =
  | "cleanStrayOverlays"
  | "smoothWater"
  | "healCliffs"
  | "cleanConflicts"
  | "polishAutotiles"
  | "connectPlateaus";

export const ALL_TERRAIN_REPAIR_FIXES: readonly TerrainRepairFix[] = [
  "cleanStrayOverlays",
  "smoothWater",
  "healCliffs",
  "cleanConflicts",
  "polishAutotiles",
  "connectPlateaus",
];

export interface TerrainRepairOptions {
  /** 복구 영역. 생략 시 맵 전체. */
  readonly rect?: TerrainPolishRect;
  /** 수행할 복구 항목. 생략 시 ALL_TERRAIN_REPAIR_FIXES 전부 수행. */
  readonly fixes?: readonly TerrainRepairFix[];
  /** true 면 구 map.relief(렌더링 들어올림) 언덕을 1:1 평지 격자로 안전 전환한다. */
  readonly migrateLegacyRelief?: boolean;
}

export interface TerrainRepairStats {
  strayOverlaysFixed: number;
  waterSmoothed: number;
  cliffsHealed: number;
  conflictsCleaned: number;
  autotilesPolished: number;
  stairsAdded: number;
  legacyMigrated: boolean;
}

export interface TerrainRepairResult {
  readonly ok: boolean;
  readonly changedCells: number;
  readonly stats: TerrainRepairStats;
  readonly before: TerrainAuditReport;
  readonly after: TerrainAuditReport;
  readonly warnings: readonly string[];
  readonly summary: string;
}

function rectsOverlap(a: TerrainPolishRect, b: TerrainPolishRect): boolean {
  return !(a.x + a.w <= b.x || b.x + b.w <= a.x || a.y + a.h <= b.y || b.y + b.h <= a.y);
}

function inArea(x: number, y: number, area: TerrainPolishRect): boolean {
  return x >= area.x && y >= area.y && x < area.x + area.w && y < area.y + area.h;
}

function recomputeWaterDepth(
  map: GameMap,
  waterSet: ReadonlySet<number>,
  area: TerrainPolishRect,
  structures: ReadonlySet<number>,
  tileset?: TilesetDef,
): void {
  const w = map.width;
  const h = map.height;
  const total = w * h;
  const wet = new Set<number>();
  for (let i = 0; i < total; i += 1) {
    if (isWaterCellAt(map, waterSet, i, tileset)) wet.add(i);
  }
  const prevDepth = map.terrainDesign?.waterDepth;
  const computed = new Array<number>(total).fill(0);
  if (wet.size > 0) {
    const queue: number[] = [];
    for (const i of wet) {
      const x = i % w;
      const y = Math.floor(i / w);
      const shore = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
        const nx = x + dx!;
        const ny = y + dy!;
        return nx < 0 || ny < 0 || nx >= w || ny >= h || !wet.has(ny * w + nx);
      });
      if (shore) {
        computed[i] = 1;
        queue.push(i);
      }
    }
    for (let q = 0; q < queue.length; q += 1) {
      const i = queue[q]!;
      const x = i % w;
      const y = Math.floor(i / w);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = x + dx;
        const ny = y + dy;
        const j = ny * w + nx;
        if (nx < 0 || ny < 0 || nx >= w || ny >= h || !wet.has(j) || computed[j]) continue;
        computed[j] = Math.min(14, computed[i]! + 1);
        queue.push(j);
      }
    }
  }
  // area 내부의 편집 가능(비잠금·비구조물) 칸만 갱신하고 바깥·잠금·구조물 칸의 기존 깊이는 보존한다.
  const nextDepth = computed.map((d, i) => {
    const x = i % w;
    const y = Math.floor(i / w);
    const editable = inArea(x, y, area) && !terrainLocked(map.terrainDesign, i) && !structures.has(i);
    return editable ? d : (prevDepth?.[i] ?? 0);
  });
  if (nextDepth.some((d) => d > 0)) {
    map.terrainDesign = { ...map.terrainDesign, waterDepth: nextDepth };
  } else if (map.terrainDesign?.waterDepth) {
    const next = { ...map.terrainDesign };
    delete next.waterDepth;
    if (Object.keys(next).length === 0) delete map.terrainDesign;
    else map.terrainDesign = next;
  }
}

function cleanStrayOverlaysPass(
  work: GameMap,
  spec: FlatCliffSpec,
  area: TerrainPolishRect,
  structures: ReadonlySet<number>,
): number {
  if (spec.solidOverlayTile < 0) return 0;
  const levels = inferFlatHillLevels(work, spec);
  const w = work.width;
  const h = work.height;
  const lvlAt = (x: number, y: number): number => (x >= 0 && y >= 0 && x < w && y < h ? levels[y * w + x]! : 0);
  let fixed = 0;
  for (let y = area.y; y < area.y + area.h; y += 1) {
    for (let x = area.x; x < area.x + area.w; x += 1) {
      const i = y * w + x;
      if (terrainLocked(work.terrainDesign, i) || structures.has(i)) continue;
      const l1 = layerTileAt(work, 1, i);
      const l2 = layerTileAt(work, 2, i);
      const lvl = levels[i]!;
      const reusesPlateauAsRim = spec.rimNW === spec.plateauTile || spec.rimW === spec.plateauTile || spec.rimE === spec.plateauTile;
      const isThemedPerimeterRim = reusesPlateauAsRim && lvl >= 1 && l1 === spec.plateauTile && (
        lvlAt(x, y - 1) < lvl || lvlAt(x - 1, y) < lvl || lvlAt(x + 1, y) < lvl
      ) && lvlAt(x, y + 1) >= lvl;
      const isRim = spec.rimSet.has(l1) || isThemedPerimeterRim;
      if (l2 === spec.solidOverlayTile && !isRim) {
        setLayerTileAt(work, 2, i, -1);
        fixed += 1;
      } else if (isRim && lvl >= 1 && l2 !== spec.solidOverlayTile) {
        setLayerTileAt(work, 2, i, spec.solidOverlayTile);
        fixed += 1;
      }
    }
  }
  return fixed;
}

function smoothWaterPass(
  work: GameMap,
  tileset: TilesetDef,
  spec: FlatCliffSpec | null,
  mode: "outdoor" | "dungeon",
  waterSet: ReadonlySet<number>,
  area: TerrainPolishRect,
  structures: ReadonlySet<number>,
): { smoothed: number; warning?: string } {
  if (mode === "dungeon") {
    return { smoothed: 0 };
  }
  if (work.terrainDesign?.frameLock === true) {
    return { smoothed: 0, warning: "땅 모양 잠금(frameLock)이 켜져 있어 톱니 물가 정돈을 건너뛰었습니다" };
  }
  const w = work.width;
  const h = work.height;
  const fallbackGround = spec?.groundTile ?? terrainMaterialTile(tileset, "grass") ?? terrainMaterialTile(tileset, "dirt") ?? 0;
  const waterUnderStructures = new Set<number>();
  for (const pl of structurePlacementsOf(work)) {
    const prevLower = pl.before?.lower;
    if (!prevLower?.length) continue;
    for (let dy = 0; dy < pl.h; dy += 1) {
      for (let dx = 0; dx < pl.w; dx += 1) {
        const gx = pl.x + dx;
        const gy = pl.y + dy;
        if (gx < 0 || gy < 0 || gx >= w || gy >= h) continue;
        const prev = prevLower[dy * pl.w + dx];
        if (prev !== undefined && waterSet.has(prev)) waterUnderStructures.add(gy * w + gx);
      }
    }
  }
  let smoothed = 0;

  // 수렴할 때까지 최대 12패스: 1칸 폭 긴 물 촉수·고립 1칸 물웅덩이를 주변 바닥 타일로 정돈한다(폭 2칸 이상 강·호수는 보존).
  for (let pass = 0; pass < 12; pass += 1) {
    const toFill: { i: number; tile: number }[] = [];
    for (let y = area.y; y < area.y + area.h; y += 1) {
      for (let x = area.x; x < area.x + area.w; x += 1) {
        const i = y * w + x;
        if (terrainLocked(work.terrainDesign, i) || structures.has(i)) continue;
        if (!isWaterCellAt(work, waterSet, i, tileset)) continue;
        let waterNbrs = 0;
        let inBoundsNbrs = 0;
        let landTile = fallbackGround;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
          const nx = x + dx;
          const ny = y + dy;
          if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
          inBoundsNbrs += 1;
          const ni = ny * w + nx;
          const nl1 = layerTileAt(work, 1, ni);
          if (isWaterCellAt(work, waterSet, ni, tileset) || isBridgeDeckTile(spec, nl1) || waterUnderStructures.has(ni)) {
            waterNbrs += 1;
          } else if (nl1 >= 0 && (!spec || !spec.hasDedicatedCliffSpec || !spec.borderAndStairSet.has(nl1))) {
            landTile = nl1;
          }
        }
        if (inBoundsNbrs === 4 && waterNbrs <= 1) {
          toFill.push({ i, tile: landTile });
        }
      }
    }
    if (!toFill.length) break;
    for (const item of toFill) {
      clearTileStack(work, "lower", item.i);
      setLayerTileAt(work, 1, item.i, item.tile);
      setLayerTileAt(work, 2, item.i, -1);
      if (work.terrainDesign?.waterDepth) work.terrainDesign.waterDepth[item.i] = 0;
      smoothed += 1;
    }
  }
  if (smoothed > 0) recomputeWaterDepth(work, waterSet, area, structures, tileset);
  return { smoothed };
}

function healCliffsPass(
  beforeSnapshot: GameMap,
  work: GameMap,
  tileset: TilesetDef,
  spec: FlatCliffSpec,
  mode: "outdoor" | "dungeon",
  waterSet: ReadonlySet<number>,
  area: TerrainPolishRect,
  structures: ReadonlySet<number>,
  migrateLegacyRelief: boolean,
): { changed: number; migrated: boolean; warning?: string } {
  const w = work.width;
  const h = work.height;
  const legacy = hasRelief(work.relief);
  if (legacy && !migrateLegacyRelief) {
    return {
      changed: 0,
      migrated: false,
      warning: "구 map.relief 지형이라 절벽 자동 재봉합을 건너뛰었습니다. 1:1 격자로 전환하려면 migrateLegacyRelief:true 를 지정하세요",
    };
  }
  if (work.terrainDesign?.frameLock === true) {
    return {
      changed: 0,
      migrated: false,
      warning: "땅 모양 잠금(frameLock)이 켜져 있어 절벽 재봉합을 건너뛰었습니다",
    };
  }

  const prevLevels = inferFlatHillLevels(work, spec);
  const grid: number[][] = Array.from({ length: h }, (_, y) =>
    Array.from({ length: w }, (_, x) => {
      const i = y * w + x;
      const flatLvl = prevLevels[i] ?? 0;
      const legacyLvl = migrateLegacyRelief && work.relief ? (work.relief.levels[i] ?? 0) : 0;
      return Math.max(0, Math.min(MAX_FLAT_HILL_TIER, Math.round(Math.max(flatLvl, legacyLvl))));
    }),
  );

  // area 안에서 1칸 파인 틈새(3면 이상이 더 높은 단으로 둘러싸인 평지 칸)를 메우고,
  // area 안의 모든 기존 hillSignature 칸을 forceGroundCells 후보로 등록해 0단 고아 잔재를 깨끗이 치운다.
  const forceGroundCells = new Set<number>();
  for (let y = area.y; y < area.y + area.h; y += 1) {
    for (let x = area.x; x < area.x + area.w; x += 1) {
      const i = y * w + x;
      if (terrainLocked(work.terrainDesign, i) || structures.has(i)) continue;
      const l1 = layerTileAt(work, 1, i);
      if (spec.hillSignatureSet.has(l1) && l1 !== spec.rimStepTile) {
        forceGroundCells.add(i);
      }
      if (grid[y]![x]! === 0 && !isWaterCellAt(work, waterSet, i)) {
        const nbrLevels: number[] = [];
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
          const nx = x + dx;
          const ny = y + dy;
          if (nx >= 0 && ny >= 0 && nx < w && ny < h && grid[ny]![nx]! > 0) {
            nbrLevels.push(grid[ny]![nx]!);
          }
        }
        if (nbrLevels.length >= 3) {
          grid[y]![x] = Math.min(...nbrLevels);
        }
      }
    }
  }

  // 집 문앞(doorFront — 집 보호 영역 바깥)에 실수로 뚫린 지형 구멍을 집터 다수 단차로 맞춘다.
  // 완성된 집 내부 칸(structures)은 toolRunner 보호 규약상 절대 수정하지 않는다.
  for (const p of structurePlacementsOf(work)) {
    const door = tileset.structureKits?.find((k) => k.id === p.kitId)?.parts?.find((part) => part.kind === "entrance");
    if (!door) continue;
    const fx = p.x + door.dx;
    const fy = p.y + door.dy + door.h;
    if (fx < 0 || fy < 0 || fx >= w || fy >= h || !inArea(fx, fy, area)) continue;
    const fi = fy * w + fx;
    if (terrainLocked(work.terrainDesign, fi) || structures.has(fi)) continue;
    const counts = new Map<number, number>();
    for (let py = p.y; py < p.y + p.h; py += 1) {
      for (let px = p.x; px < p.x + p.w; px += 1) {
        if (px >= 0 && py >= 0 && px < w && py < h) {
          const lvl = grid[py]![px]!;
          counts.set(lvl, (counts.get(lvl) ?? 0) + 1);
        }
      }
    }
    let houseTier = 0;
    let bestCount = -1;
    for (const [lvl, cnt] of counts) {
      if (cnt > bestCount || (cnt === bestCount && lvl > houseTier)) {
        bestCount = cnt;
        houseTier = lvl;
      }
    }
    if (grid[fy]![fx] !== houseTier) {
      grid[fy]![fx] = houseTier;
    }
  }

  const probe = copiedTerrainMap(work);
  const isSubRect = area.x > 0 || area.y > 0 || area.w < w || area.h < h;
  const needTempLocks = isSubRect || structures.size > 0;
  const origLocked = probe.terrainDesign?.lockedCells ? probe.terrainDesign.lockedCells.slice() : undefined;
  const hadTerrainDesign = probe.terrainDesign !== undefined;
  if (needTempLocks) {
    // 부분 rect 바깥 칸과 완성된 집 보호 영역(structures)을 임시 잠금해 절벽 재봉합이 절대 침범하지 않게 격리한다.
    const lockSet = new Set<number>(origLocked ?? []);
    if (isSubRect) {
      for (let y = 0; y < h; y += 1) {
        for (let x = 0; x < w; x += 1) {
          if (!inArea(x, y, area)) lockSet.add(y * w + x);
        }
      }
    }
    for (const si of structures) lockSet.add(si);
    probe.terrainDesign = { ...probe.terrainDesign, lockedCells: [...lockSet] };
  }
  const res = applyFlatHillGridToDraft(probe, tileset, grid, {
    contextMode: mode,
    reset: migrateLegacyRelief && legacy,
    forceGroundCells,
  });
  if (needTempLocks) {
    if (origLocked) {
      probe.terrainDesign = { ...probe.terrainDesign, lockedCells: origLocked };
    } else if (probe.terrainDesign) {
      const nextDesign = { ...probe.terrainDesign };
      delete nextDesign.lockedCells;
      if (!hadTerrainDesign && Object.keys(nextDesign).length === 0) delete probe.terrainDesign;
      else probe.terrainDesign = nextDesign;
    }
  }
  if (!res.ok) {
    return { changed: 0, migrated: false, warning: res.reason };
  }
  const structureIssue = validateBakedStructures(beforeSnapshot, probe, tileset, res.levels, mode);
  if (structureIssue) {
    return {
      changed: 0,
      migrated: false,
      warning: `구조물 보호로 절벽 자동 재봉합을 보류했습니다: ${structureIssue}`,
    };
  }
  commitWorkedMap(work, probe);
  return { changed: res.changed, migrated: migrateLegacyRelief && legacy && !hasRelief(work.relief) };
}

function cleanConflictsPass(
  work: GameMap,
  tileset: TilesetDef,
  spec: FlatCliffSpec | null,
  waterSet: ReadonlySet<number>,
  area: TerrainPolishRect,
  structures: ReadonlySet<number>,
): number {
  const w = work.width;
  const h = work.height;
  const groundTile = spec?.groundTile ?? terrainMaterialTile(tileset, "grass") ?? 0;
  let cleaned = 0;

  // 1. 물/절벽 위 상층 소품·나무 제거
  for (let y = area.y; y < area.y + area.h; y += 1) {
    for (let x = area.x; x < area.x + area.w; x += 1) {
      const i = y * w + x;
      if (terrainLocked(work.terrainDesign, i) || structures.has(i)) continue;
      const l1 = layerTileAt(work, 1, i);
      const l3 = layerTileAt(work, 3, i);
      const l4 = layerTileAt(work, 4, i);
      const water = isWaterCellAt(work, waterSet, i, tileset);

      if (water) {
        if (l3 >= 0 && !isBridgeDeckTile(spec, l3)) {
          setLayerTileAt(work, 3, i, TILE.EMPTY);
          cleaned += 1;
        }
        if (l4 >= 0 && !isBridgeDeckTile(spec, l4)) {
          setLayerTileAt(work, 4, i, TILE.EMPTY);
          cleaned += 1;
        }
        continue;
      }

      // 절벽 테두리·남쪽 벽면 위 상층 기물/나무 제거 (전용 절벽 규격이 있는 칩셋에서만)
      if (spec && spec.hasDedicatedCliffSpec && (spec.rimSet.has(l1) || spec.southUpperSet.has(l1) || spec.southLowerSet.has(l1))) {
        if (l3 >= 0) {
          setLayerTileAt(work, 3, i, TILE.EMPTY);
          cleaned += 1;
        }
        if (l4 >= 0) {
          setLayerTileAt(work, 4, i, TILE.EMPTY);
          cleaned += 1;
        }
      }
    }
  }

  // 1b. 마른 땅 위 물과 연결되지 않은 고아 다리 덩어리(1칸~다칸) 일괄 제거
  const orphanBridges = findOrphanBridgeCells(work, spec, waterSet, area, structures, tileset);
  for (const pt of orphanBridges) {
    const i = pt.y * w + pt.x;
    if (terrainLocked(work.terrainDesign, i) || structures.has(i)) continue;
    if (isBridgeDeckTile(spec, layerTileAt(work, 1, i))) {
      setLayerTileAt(work, 1, i, groundTile);
      cleaned += 1;
    }
    if (isBridgeDeckTile(spec, layerTileAt(work, 3, i))) {
      setLayerTileAt(work, 3, i, TILE.EMPTY);
      cleaned += 1;
    }
    if (isBridgeDeckTile(spec, layerTileAt(work, 4, i))) {
      setLayerTileAt(work, 4, i, TILE.EMPTY);
      cleaned += 1;
    }
  }

  // 2. 고아 나무 수관/밑동 정리 (RTP/combinedTown 타일 번호 호환 칩셋에서만)
  if (!isCombinedTownCompatibleTileset(tileset)) {
    return cleaned;
  }
  for (let y = area.y; y < area.y + area.h; y += 1) {
    for (let x = area.x; x < area.x + area.w; x += 1) {
      const i = y * w + x;
      if (terrainLocked(work.terrainDesign, i) || structures.has(i)) continue;
      const l1 = layerTileAt(work, 1, i);
      const l3 = layerTileAt(work, 3, i);

      if (LAYOUT_TREE_CANOPY_IDS.has(l3)) {
        const below = y + 1 < h ? (y + 1) * w + x : -1;
        const hasTrunkBelow = below >= 0 && (
          LAYOUT_TREE_TRUNK_IDS.has(layerTileAt(work, 1, below)) ||
          LAYOUT_TREE_TRUNK_IDS.has(layerTileAt(work, 3, below))
        );
        if (!hasTrunkBelow) {
          setLayerTileAt(work, 3, i, TILE.EMPTY);
          cleaned += 1;
        }
      }

      if (LAYOUT_TREE_TRUNK_IDS.has(l1) || LAYOUT_TREE_TRUNK_IDS.has(l3)) {
        const above = y - 1 >= 0 ? (y - 1) * w + x : -1;
        const hasCanopyAbove = above >= 0 && (
          LAYOUT_TREE_CANOPY_IDS.has(layerTileAt(work, 3, above)) ||
          LAYOUT_TREE_CANOPY_IDS.has(layerTileAt(work, 4, above))
        );
        if (!hasCanopyAbove) {
          if (LAYOUT_TREE_TRUNK_IDS.has(l3)) {
            setLayerTileAt(work, 3, i, TILE.EMPTY);
            cleaned += 1;
          }
          if (LAYOUT_TREE_TRUNK_IDS.has(l1)) {
            setLayerTileAt(work, 1, i, groundTile);
            cleaned += 1;
          }
        }
      }
    }
  }

  return cleaned;
}

function polishAutotilesSafe(
  work: GameMap,
  tileset: TilesetDef,
  area: TerrainPolishRect,
  structures: ReadonlySet<number>,
  skipWater: boolean,
): number {
  const canWrite = (x: number, y: number): boolean => {
    const idx = y * work.width + x;
    return inArea(x, y, area) && !terrainLocked(work.terrainDesign, idx) && !structures.has(idx);
  };
  if (!skipWater) {
    return polishMapTerrain(work, tileset, area, canWrite).changed;
  }
  let changed = 0;
  for (const group of autotileGroupsForTileset(tileset)) {
    if (/water|river|lake|canal|lakeshore|lava|물|강|호수|운하|용암/i.test(`${group.id} ${group.name}`)) continue;
    const members = new Set<number>(group.memberTileIds);
    const cells: AutotilePoint[] = [];
    for (let y = area.y; y < area.y + area.h; y += 1) {
      for (let x = area.x; x < area.x + area.w; x += 1) {
        if (members.has(work.lowerTiles[y * work.width + x]!)) cells.push({ x, y });
      }
    }
    if (cells.length > 0) changed += resolveAutotile(group, cells, work, canWrite);
  }
  return changed;
}

function clearStaleWaterDepthInArea(
  work: GameMap,
  spec: FlatCliffSpec | null,
  waterSet: ReadonlySet<number>,
  area: TerrainPolishRect,
  structures: ReadonlySet<number>,
  tileset?: TilesetDef,
): number {
  if (work.terrainDesign?.frameLock === true || !work.terrainDesign?.waterDepth) return 0;
  const depth = work.terrainDesign.waterDepth.slice();
  const w = work.width;
  let cleared = 0;
  for (let y = area.y; y < area.y + area.h; y += 1) {
    for (let x = area.x; x < area.x + area.w; x += 1) {
      const i = y * w + x;
      if (terrainLocked(work.terrainDesign, i) || structures.has(i)) continue;
      if ((depth[i] ?? 0) > 0 && !isWaterCellAt(work, waterSet, i, tileset) && !isBridgeDeckTile(spec, layerTileAt(work, 1, i))) {
        depth[i] = 0;
        cleared += 1;
      }
    }
  }
  if (cleared > 0) {
    const anyLeft = depth.some((d) => d > 0);
    if (anyLeft) {
      work.terrainDesign = { ...work.terrainDesign, waterDepth: depth };
    } else {
      const next = { ...work.terrainDesign };
      delete next.waterDepth;
      if (Object.keys(next).length === 0) delete work.terrainDesign;
      else work.terrainDesign = next;
    }
  }
  return cleared;
}

function connectPlateausPass(
  project: Project,
  work: GameMap,
  tileset: TilesetDef,
  area: TerrainPolishRect,
  structures: ReadonlySet<number>,
): number {
  if (hasRelief(work.relief) || work.terrainDesign?.frameLock === true) return 0;
  const eventCells = new Set<number>((work.events ?? []).map((e) => e.y * work.width + e.x));
  let stairsAdded = 0;

  const clipRegion = { x: area.x, y: area.y, width: area.w, height: area.h };
  const tryPlaceAt = (cand: { x: number; y: number }, prevUnreachable: number): boolean => {
    const plan = planFlatStairOnDraft(work, tileset, cand, 2, undefined, clipRegion);
    if (!plan.ok || !plan.apply || !plan.cells.length) return false;
    const blocked = plan.cells.some((c) => {
      const idx = c.y * work.width + c.x;
      return !inArea(c.x, c.y, area) || terrainLocked(work.terrainDesign, idx) || structures.has(idx) || eventCells.has(idx);
    });
    if (blocked) return false;
    // 시뮬레이션 실패 시 work 의 overlay 스택(lowerTileStacks/upperTileStacks)이 훼손되지 않도록 경량 깊은 복제본에서 시험한다.
    const testWork = copiedTerrainMap(work);
    if (work.lowerTileStacks) {
      testWork.lowerTileStacks = Object.fromEntries(
        Object.entries(work.lowerTileStacks).map(([k, v]) => [k, v.slice()]),
      );
    }
    if (work.upperTileStacks) {
      testWork.upperTileStacks = Object.fromEntries(
        Object.entries(work.upperTileStacks).map(([k, v]) => [k, v.slice()]),
      );
    }
    plan.apply(testWork);
    const afterAccess = reliefAccess({ ...project, maps: { ...project.maps, [testWork.id]: testWork } }, testWork);
    if (afterAccess && afterAccess.unreachableHigh >= prevUnreachable) return false;
    commitWorkedMap(work, testWork);
    return true;
  };

  // 다단 언덕(1단 → 2단 → 3단)도 차례로 뚫릴 수 있도록 최대 6회 반복
  for (let iter = 0; iter < 6; iter += 1) {
    const probeProject: Project = { ...project, maps: { ...project.maps, [work.id]: work } };
    const access = reliefAccess(probeProject, work);
    if (!access || access.unreachableHigh === 0) break;

    let placedThisIter = false;
    for (const region of access.regions) {
      const rr: TerrainPolishRect = {
        x: region.rect[0],
        y: region.rect[1],
        w: region.rect[2] - region.rect[0] + 1,
        h: region.rect[3] - region.rect[1] + 1,
      };
      if (!rectsOverlap(area, rr) && (!region.ramp || !inArea(region.ramp.x, region.ramp.y, area))) continue;

      // 1) reliefAccess 가 제안한 기본 자리 우선 시도
      if (region.ramp && tryPlaceAt(region.ramp, access.unreachableHigh)) {
        stairsAdded += 1;
        placedThisIter = true;
        break;
      }

      // 2) 기본 자리가 NPC/잠금/구조물에 막혔으면 남쪽 절벽 전체 열 + 북/서/동 테두리 우회 후보 탐색
      const [x0, y0, x1, y1] = region.rect;
      const midX = Math.floor((x0 + x1) / 2);
      const xs: number[] = [];
      for (let d = 0; d <= Math.max(midX - x0, x1 - midX); d += 1) {
        if (midX + d <= x1) xs.push(midX + d);
        if (d > 0 && midX - d >= x0) xs.push(midX - d);
      }
      const candidates: { x: number; y: number }[] = [];
      for (const x of xs) {
        for (const dy of [1, 2, 0]) {
          const y = y1 + dy;
          if (y >= 0 && y < work.height) candidates.push({ x, y });
        }
      }
      if (y0 > 0) for (const x of xs) candidates.push({ x, y: y0 - 1 });
      if (x0 > 0) for (let y = y0; y <= y1; y += 1) candidates.push({ x: x0 - 1, y });
      if (x1 + 1 < work.width) for (let y = y0; y <= y1; y += 1) candidates.push({ x: x1 + 1, y });

      for (const cand of candidates) {
        if (tryPlaceAt(cand, access.unreachableHigh)) {
          stairsAdded += 1;
          placedThisIter = true;
          break;
        }
      }
      if (placedThisIter) break;
    }
    if (!placedThisIter) break;
  }

  return stairsAdded;
}

function countChangedCells(a: GameMap, b: GameMap): number {
  let changed = 0;
  const total = a.width * a.height;
  for (let i = 0; i < total; i += 1) {
    if (
      layerTileAt(a, 1, i) !== layerTileAt(b, 1, i) ||
      layerTileAt(a, 2, i) !== layerTileAt(b, 2, i) ||
      layerTileAt(a, 3, i) !== layerTileAt(b, 3, i) ||
      layerTileAt(a, 4, i) !== layerTileAt(b, 4, i)
    ) {
      changed += 1;
    }
  }
  return changed;
}

/**
 * 기존 맵의 지형 결함을 결정론적으로 복구한다(제자리 커밋).
 * 호출 전후 감사를 함께 수행해 정량 비포/애프터를 돌려준다.
 */
export function repairMapTerrain(
  project: Project,
  map: GameMap,
  options: TerrainRepairOptions = {},
): TerrainRepairResult {
  const tileset = project.tilesets[map.tilesetId];
  const area = clampTerrainRect(map, options.rect);
  const before = auditMapTerrain(project, map, area);
  const warnings: string[] = [];
  const stats: TerrainRepairStats = {
    strayOverlaysFixed: 0,
    waterSmoothed: 0,
    cliffsHealed: 0,
    conflictsCleaned: 0,
    autotilesPolished: 0,
    stairsAdded: 0,
    legacyMigrated: false,
  };

  if (!tileset) {
    return {
      ok: false,
      changedCells: 0,
      stats,
      before,
      after: before,
      warnings: [`타일셋을 찾을 수 없습니다: ${map.tilesetId}`],
      summary: `${map.name}: 타일셋 ${map.tilesetId} 없음`,
    };
  }

  if (area.w === 0 || area.h === 0) {
    return {
      ok: true,
      changedCells: 0,
      stats,
      before,
      after: before,
      warnings: ["지정된 복구 영역이 맵 또는 선택 영역과 겹치지 않아 변경 0건으로 종료했습니다"],
      summary: `${map.name}: 복구 대상 영역이 비어 있어 변경 없음`,
    };
  }

  const fixSet = new Set<TerrainRepairFix>(options.fixes !== undefined ? options.fixes : ALL_TERRAIN_REPAIR_FIXES);
  const mode = detectFlatTerrainMode(map, tileset);
  const spec = activeFlatCliffSpec(map, tileset, mode);
  const waterSet = buildWaterTileSet(tileset);
  const structures = structureCellSet(map);
  const beforeSnapshot = copiedTerrainMap(map);
  const work = copiedTerrainMap(map);

  // 1. 1칸 톱니 물가 스무딩 (절벽 재봉합 전에 물 경계를 정리)
  if (fixSet.has("smoothWater")) {
    const sw = smoothWaterPass(work, tileset, spec, mode, waterSet, area, structures);
    stats.waterSmoothed = sw.smoothed;
    if (sw.warning) warnings.push(sw.warning);
  }

  // 2. 고아 절벽·잘린 남쪽 절벽 재봉합 (또는 구 relief 1:1 전환)
  if (fixSet.has("healCliffs") && spec && spec.hasDedicatedCliffSpec) {
    const healed = healCliffsPass(
      beforeSnapshot,
      work,
      tileset,
      spec,
      mode,
      waterSet,
      area,
      structures,
      options.migrateLegacyRelief === true,
    );
    stats.cliffsHealed = healed.changed;
    stats.legacyMigrated = healed.migrated;
    if (healed.warning) warnings.push(healed.warning);
  }

  // 3. 평지 잔류 투명 충돌 오버레이(557) 제거 및 빠진 테두리 오버레이 복구
  if (fixSet.has("cleanStrayOverlays") && spec && spec.hasDedicatedCliffSpec) {
    stats.strayOverlaysFixed = cleanStrayOverlaysPass(work, spec, area, structures);
  }

  // 4. 물·절벽 위 기물/나무, 고아 나무, 마른 땅 고아 다리 정리
  if (fixSet.has("cleanConflicts")) {
    stats.conflictsCleaned = cleanConflictsPass(work, tileset, spec, waterSet, area, structures);
  }

  // 5. 오토타일 경계 마스크 재계산 (+ 마른 땅 유령 waterDepth 정리 및 동기화)
  const frameLocked = work.terrainDesign?.frameLock === true;
  if (fixSet.has("polishAutotiles")) {
    const polished = polishAutotilesSafe(work, tileset, area, structures, frameLocked);
    const staleCleared = clearStaleWaterDepthInArea(work, spec, waterSet, area, structures, tileset);
    stats.autotilesPolished = polished + staleCleared;
    if (!frameLocked && (stats.waterSmoothed > 0 || polished > 0)) {
      recomputeWaterDepth(work, waterSet, area, structures, tileset);
    }
  }

  // 6. 고립 고원에 돌계단 자동 연결 (+ 계단 배치로 인접 바닥 오토타일이 바뀌었으면 마무리 다듬기)
  if (fixSet.has("connectPlateaus")) {
    stats.stairsAdded = connectPlateausPass(project, work, tileset, area, structures);
    if (stats.stairsAdded > 0 && fixSet.has("polishAutotiles")) {
      stats.autotilesPolished += polishAutotilesSafe(work, tileset, area, structures, frameLocked);
    }
  }

  compactMapLayers(work);
  commitWorkedMap(map, work);

  const changedCells = countChangedCells(beforeSnapshot, map);
  const after = auditMapTerrain(project, map, area);

  const actions: string[] = [];
  if (stats.legacyMigrated) actions.push("구 relief→1:1 전환");
  if (stats.cliffsHealed > 0) actions.push(`절벽 재봉합 ${stats.cliffsHealed}칸`);
  if (stats.strayOverlaysFixed > 0) actions.push(`충돌 오버레이 정리 ${stats.strayOverlaysFixed}칸`);
  if (stats.waterSmoothed > 0) actions.push(`톱니 물가 정돈 ${stats.waterSmoothed}칸`);
  if (stats.conflictsCleaned > 0) actions.push(`물·절벽 충돌 정리 ${stats.conflictsCleaned}칸`);
  if (stats.autotilesPolished > 0) actions.push(`오토타일 다듬기 ${stats.autotilesPolished}칸`);
  if (stats.stairsAdded > 0) actions.push(`돌계단 연결 ${stats.stairsAdded}곳`);

  const summary = actions.length > 0
    ? `${map.name} 지형 복구 완료 (${actions.join(" · ")}) — 결함 ${before.defectCount}종(${before.totalDefectCells}칸) → ${after.defectCount}종(${after.totalDefectCells}칸)`
    : `${map.name} 자동 복구 변경 없음 — 현재 결함 ${after.defectCount}종(${after.totalDefectCells}칸)`;

  return {
    ok: true,
    changedCells,
    stats,
    before,
    after,
    warnings,
    summary,
  };
}
