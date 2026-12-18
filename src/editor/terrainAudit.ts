// editor/terrainAudit.ts
// 기존 맵의 "엉망인 지형" 결함을 좌표·영역·심각도·권장 복구 호출과 함께 결정론적으로 진단한다.
// 순수 읽기 전용 모듈(브라우저·헤드리스·테스트 공용, store 의존 없음).

import { supportsChipsetQuarterComposition } from "@/editor/chipsetComposition";
import {
  activeFlatCliffSpec,
  buildWaterTileSet,
  detectFlatTerrainMode,
  flatHillStats,
  inferFlatHillLevels,
  type FlatCliffSpec,
} from "@/editor/flatGridTerrain";
import { reliefAccess, type ReliefAccessReport } from "@/editor/tools/reliefAccess";
import { polishMapTerrain, type TerrainPolishRect } from "@/editor/tools/v3/terrainPolish";
import { terrainRoadTile } from "@/editor/terrainMaterials";
import { autotileGroupsForTileset } from "@/project/defaults/autotileGroups";
import { cellPassability } from "@/project/collision";
import { isLakeAutotileTile } from "@/project/defaults/lakeAutotile";
import { LAYOUT_TREE_CANOPY_IDS, LAYOUT_TREE_TRUNK_IDS } from "@/project/lint/layoutPlacementValidate";
import { isCombinedTownCompatibleTileset } from "@/project/tilesetHarness/combinedTown";
import { layerTileAt } from "@/project/mapLayers";
import { checkRelief } from "@/project/relief/check";
import { gridFromRelief } from "@/project/relief/types";
import { hasRelief } from "@/project/relief/walk";
import { structurePlacementsOf } from "@/project/structurePlacements";
import type { GameMap, Project, TilesetDef } from "@/project/types";

export type TerrainDefectKind =
  | "stray-solid-overlay"
  | "missing-rim-overlay"
  | "broken-cliff"
  | "autotile-seam"
  | "water-prop-conflict"
  | "cliff-prop-conflict"
  | "orphan-tree"
  | "jagged-water-spur"
  | "orphan-bridge"
  | "stale-water-depth"
  | "unreachable-plateau"
  | "structure-foundation"
  | "legacy-relief";

export type TerrainDefectSeverity = "error" | "warning";

export interface TerrainDefect {
  readonly kind: TerrainDefectKind;
  readonly severity: TerrainDefectSeverity;
  readonly count: number;
  readonly rect: TerrainPolishRect;
  readonly sampleCells: readonly { readonly x: number; readonly y: number }[];
  readonly message: string;
  readonly suggestedFix: string;
}

export interface TerrainAuditReport {
  readonly mapId: string;
  readonly mapName: string;
  readonly tilesetId: string;
  readonly rect: TerrainPolishRect;
  readonly terrainMode: "flat-grid" | "legacy-relief" | "flat";
  readonly maxTier: number;
  readonly healthy: boolean;
  readonly totalDefectCells: number;
  readonly defectCount: number;
  readonly defects: readonly TerrainDefect[];
  readonly access: ReliefAccessReport | null;
  readonly summary: string;
}

export function clampTerrainRect(map: Pick<GameMap, "width" | "height">, rect?: TerrainPolishRect): TerrainPolishRect {
  if (!rect) return { x: 0, y: 0, w: map.width, h: map.height };
  const rx0 = Math.floor(rect.x);
  const ry0 = Math.floor(rect.y);
  const rx1 = rx0 + Math.max(0, Math.floor(rect.w));
  const ry1 = ry0 + Math.max(0, Math.floor(rect.h));
  const x0 = Math.max(0, Math.min(map.width, rx0));
  const y0 = Math.max(0, Math.min(map.height, ry0));
  const x1 = Math.max(x0, Math.min(map.width, rx1));
  const y1 = Math.max(y0, Math.min(map.height, ry1));
  return { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
}

function boundingRect(cells: readonly { x: number; y: number }[]): TerrainPolishRect {
  let minX = Infinity;
  let minY = Infinity;
  let maxX = -1;
  let maxY = -1;
  for (const c of cells) {
    if (c.x < minX) minX = c.x;
    if (c.y < minY) minY = c.y;
    if (c.x > maxX) maxX = c.x;
    if (c.y > maxY) maxY = c.y;
  }
  if (maxX < minX || maxY < minY) return { x: 0, y: 0, w: 0, h: 0 };
  return { x: minX, y: minY, w: maxX - minX + 1, h: maxY - minY + 1 };
}

function rectsOverlap(a: TerrainPolishRect, b: TerrainPolishRect): boolean {
  return !(a.x + a.w <= b.x || b.x + b.w <= a.x || a.y + a.h <= b.y || b.y + b.h <= a.y);
}

export function structureCellSet(map: GameMap): Set<number> {
  const cells = new Set<number>();
  for (const p of structurePlacementsOf(map)) {
    for (let y = p.y; y < p.y + p.h; y += 1) {
      for (let x = p.x; x < p.x + p.w; x += 1) {
        if (x >= 0 && y >= 0 && x < map.width && y < map.height) {
          cells.add(y * map.width + x);
        }
      }
    }
  }
  return cells;
}

export function isWaterCellAt(
  map: GameMap,
  waterSet: ReadonlySet<number>,
  index: number,
  tileset?: TilesetDef,
): boolean {
  const l1 = layerTileAt(map, 1, index);
  if (waterSet.has(l1)) return true;
  if (tileset && !supportsChipsetQuarterComposition(tileset)) return false;
  return isLakeAutotileTile(l1, tileset);
}

export function isBridgeDeckTile(spec: FlatCliffSpec | null, tile: number): boolean {
  if (!spec || !spec.hasDedicatedBridgeDeck || tile < 0) return false;
  return spec.bridgeDeck.includes(tile);
}

/**
 * 마른 땅에 물과 연결되지 않고 고립된 다리 덩어리(1칸 또는 여러 칸 연속 잔재)를 4방향 연결 성분으로 찾는다.
 */
export function findOrphanBridgeCells(
  map: GameMap,
  spec: FlatCliffSpec | null,
  waterSet: ReadonlySet<number>,
  area: TerrainPolishRect,
  structures: ReadonlySet<number>,
  tileset?: TilesetDef,
): { x: number; y: number }[] {
  if (!spec || !spec.bridgeDeck.length) return [];
  const w = map.width;
  const h = map.height;
  const total = w * h;
  const isDryBridge = new Uint8Array(total);
  for (let i = 0; i < total; i += 1) {
    if (structures.has(i) || isWaterCellAt(map, waterSet, i, tileset)) continue;
    if (
      isBridgeDeckTile(spec, layerTileAt(map, 1, i)) ||
      isBridgeDeckTile(spec, layerTileAt(map, 3, i)) ||
      isBridgeDeckTile(spec, layerTileAt(map, 4, i))
    ) {
      isDryBridge[i] = 1;
    }
  }
  const seen = new Uint8Array(total);
  const out: { x: number; y: number }[] = [];
  for (let i = 0; i < total; i += 1) {
    if (!isDryBridge[i] || seen[i]) continue;
    const comp: number[] = [];
    const queue: number[] = [i];
    seen[i] = 1;
    let touchesWater = false;
    for (let q = 0; q < queue.length; q += 1) {
      const cur = queue[q]!;
      comp.push(cur);
      const cx = cur % w;
      const cy = Math.floor(cur / w);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = cx + dx;
        const ny = cy + dy;
        if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
        const ni = ny * w + nx;
        if (isWaterCellAt(map, waterSet, ni, tileset)) {
          touchesWater = true;
        } else if (isDryBridge[ni] && !seen[ni]) {
          seen[ni] = 1;
          queue.push(ni);
        }
      }
    }
    if (!touchesWater) {
      for (const idx of comp) {
        const x = idx % w;
        const y = Math.floor(idx / w);
        if (x >= area.x && y >= area.y && x < area.x + area.w && y < area.y + area.h) {
          out.push({ x, y });
        }
      }
    }
  }
  return out;
}

function buildRimStepOpeningSet(tileset: TilesetDef | undefined, spec: FlatCliffSpec): Set<number> {
  const set = new Set<number>();
  if (spec.rimStepTile >= 0 && spec.rimStepTile !== spec.groundTile) set.add(spec.rimStepTile);
  const roadTile = tileset ? terrainRoadTile(tileset) : undefined;
  if (roadTile !== undefined && roadTile >= 0 && roadTile !== spec.groundTile) set.add(roadTile);
  if (tileset && set.size > 0) {
    for (const group of autotileGroupsForTileset(tileset)) {
      if (group.memberTileIds.includes(spec.groundTile)) continue;
      if (group.memberTileIds.some((id) => set.has(id))) {
        for (const id of group.memberTileIds) set.add(id);
      }
    }
  }
  return set;
}

/**
 * 1:1 평지 격자 절벽 타일 중 깨진 칸(고아 림, 1줄 잘린 남쪽 절벽, 공중 계단, 고립 고원 타일)을 찾는다.
 */
export function findBrokenCliffCells(
  map: GameMap,
  spec: FlatCliffSpec,
  levels: Uint8Array,
  area: TerrainPolishRect,
  structures: ReadonlySet<number>,
  tileset?: TilesetDef,
): {
  strayOverlays: { x: number; y: number }[];
  missingRimOverlays: { x: number; y: number }[];
  brokenCliffs: { x: number; y: number }[];
} {
  const w = map.width;
  const h = map.height;
  const strayOverlays: { x: number; y: number }[] = [];
  const missingRimOverlays: { x: number; y: number }[] = [];
  const brokenCliffs: { x: number; y: number }[] = [];
  const stepOpeningSet = buildRimStepOpeningSet(tileset, spec);

  const inBounds = (x: number, y: number) => x >= 0 && y >= 0 && x < w && y < h;
  const l1At = (x: number, y: number) => (inBounds(x, y) ? layerTileAt(map, 1, y * w + x) : -1);
  const lvlAt = (x: number, y: number) => (inBounds(x, y) ? levels[y * w + x]! : 0);

  // 고립된 공중 계단 덩어리 탐지: 계단 연결 성분 중 어떤 칸도 비-계단 고원/절벽 칸(levels >= 1)과 맞닿지 않으면 공중 계단이다.
  const floatingStairCells = new Uint8Array(w * h);
  const stairSeen = new Uint8Array(w * h);
  for (let i = 0; i < w * h; i += 1) {
    if (stairSeen[i] || structures.has(i) || !spec.stairSet.has(layerTileAt(map, 1, i))) continue;
    const comp: number[] = [];
    const queue: number[] = [i];
    stairSeen[i] = 1;
    let touchesHillBody = false;
    for (let q = 0; q < queue.length; q += 1) {
      const cur = queue[q]!;
      comp.push(cur);
      const cx = cur % w;
      const cy = Math.floor(cur / w);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = cx + dx;
        const ny = cy + dy;
        if (!inBounds(nx, ny)) continue;
        const ni = ny * w + nx;
        const nl1 = layerTileAt(map, 1, ni);
        if (spec.stairSet.has(nl1)) {
          if (!stairSeen[ni]) { stairSeen[ni] = 1; queue.push(ni); }
        } else if (levels[ni]! >= 1 && (spec.plateauTile === nl1 || spec.rimSet.has(nl1) || spec.southUpperSet.has(nl1) || spec.southLowerSet.has(nl1) || !spec.hillSignatureSet.has(nl1))) {
          touchesHillBody = true;
        }
      }
    }
    if (!touchesHillBody) {
      for (const idx of comp) floatingStairCells[idx] = 1;
    }
  }

  for (let y = area.y; y < area.y + area.h; y += 1) {
    for (let x = area.x; x < area.x + area.w; x += 1) {
      const i = y * w + x;
      if (structures.has(i)) continue;
      const l1 = layerTileAt(map, 1, i);
      const l2 = layerTileAt(map, 2, i);
      const lvl = levels[i]!;

      // 1. 평지/비테두리 칸에 남아 있는 보이지 않는 충돌 오버레이(예: 버들항 557)
      // 사막 오아시스 등 테마 절벽이 rimNW/W/E 를 plateauTile 과 공유할 때만 외곽 테두리 칸을 정상 림으로 인정한다.
      if (spec.solidOverlayTile >= 0) {
        const reusesPlateauAsRim = spec.rimNW === spec.plateauTile || spec.rimW === spec.plateauTile || spec.rimE === spec.plateauTile;
        const isThemedPerimeterRim = reusesPlateauAsRim && lvl >= 1 && l1 === spec.plateauTile && (
          (lvlAt(x, y - 1) < lvl && !stepOpeningSet.has(l1At(x, y - 1))) ||
          (lvlAt(x - 1, y) < lvl && !stepOpeningSet.has(l1At(x - 1, y))) ||
          (lvlAt(x + 1, y) < lvl && !stepOpeningSet.has(l1At(x + 1, y)))
        ) && lvlAt(x, y + 1) >= lvl;
        const isRim = spec.rimSet.has(l1) || isThemedPerimeterRim;
        if (l2 === spec.solidOverlayTile && !isRim) {
          strayOverlays.push({ x, y });
        } else if (isRim && lvl >= 1 && l2 !== spec.solidOverlayTile) {
          missingRimOverlays.push({ x, y });
        }
      }

      if (!spec.hillSignatureSet.has(l1)) continue;
      if (l1 === spec.rimStepTile) continue;

      let broken = false;

      // 2. 고원/절벽/계단 타일이 0단(닫히지 않은 고리 바깥)에 고아로 남아 있음
      const isPlateauTile = spec.plateauTile !== spec.groundTile && (l1 === spec.plateauTile || (spec.plateauTile === 7528 && l1 === 4618));
      if (lvl === 0) {
        if (spec.borderAndStairSet.has(l1) || isPlateauTile) {
          broken = true;
        }
      } else {
        // 3. 1단 이상 절벽 조각의 구조적 정합성 검사
        const nSame = lvlAt(x, y - 1) >= lvl;
        const sSame = lvlAt(x, y + 1) >= lvl;
        const s2Same = lvlAt(x, y + 2) >= lvl;
        const wSame = lvlAt(x - 1, y) >= lvl;
        const eSame = lvlAt(x + 1, y) >= lvl;

        if (spec.southUpperSet.has(l1)) {
          const below = l1At(x, y + 1);
          const belowValid = spec.southLowerSet.has(below) || spec.stairSet.has(below);
          if (!belowValid || s2Same) broken = true;
        } else if (spec.southLowerSet.has(l1)) {
          const above = l1At(x, y - 1);
          const isSingle = spec.southSingle.includes(l1) && !spec.southLower.includes(l1);
          if (!isSingle && nSame && !spec.southUpperSet.has(above) && !spec.stairSet.has(above)) {
            broken = true;
          }
          if (sSame) broken = true;
        } else if (spec.extraRimTiles?.includes(l1)) {
          // wild_frontier 남쪽 절벽 림(rim_sw/s/se)·동굴 아치·폭포 타일은 남쪽 절벽면 바로 위에 놓이는 전용 조각이다.
        } else if (spec.rimSet.has(l1)) {
          // 테두리 타일이 고원 한복판(4방향 모두 같은 단)에 박혀 있음
          if (nSame && sSame && wSame && eSame) broken = true;
          // 남쪽 끝줄(아래가 낮은 단)인데 남쪽 절벽 대신 풀 테두리가 놓여 있음 (단, 바로 아래가 동/서 테두리 진입구(stepOpeningSet)이면 정상)
          if (!sSame && !stepOpeningSet.has(l1At(x, y + 1))) broken = true;
        } else if (spec.stairSet.has(l1)) {
          // 고원/절벽 몸통과 붙지 않은 공중 계단 또는 단차 경계 밖 계단
          if (floatingStairCells[i]) {
            broken = true;
          } else {
            const above = l1At(x, y - 1);
            const below = l1At(x, y + 1);
            const touchesLower = !sSame || !s2Same || !nSame || !wSame || !eSame;
            const pairedStair = spec.stairSet.has(above) || spec.stairSet.has(below);
            if (!touchesLower && !pairedStair) broken = true;
          }
        } else if (spec.plateauTile !== spec.groundTile && l1 === spec.plateauTile) {
          // 고원 바닥이 절벽 테두리(또는 유효한 테두리 진입구 stepOpeningSet) 없이 바로 0단 평지에 노출됨(잘린 고원 가장자리)
          const okSide = (nx: number, ny: number, same: boolean) => same || stepOpeningSet.has(l1At(nx, ny));
          if (!okSide(x, y - 1, nSame) || !okSide(x, y + 1, sSame) || !okSide(x - 1, y, wSame) || !okSide(x + 1, y, eSame)) {
            broken = true;
          }
        }
      }

      if (broken) brokenCliffs.push({ x, y });
    }
  }

  return { strayOverlays, missingRimOverlays, brokenCliffs };
}

/**
 * 맵(또는 지정 rect)의 지형 결함을 종합 감사한다.
 */
export function auditMapTerrain(
  project: Project,
  map: GameMap,
  rect?: TerrainPolishRect,
): TerrainAuditReport {
  const tileset: TilesetDef | undefined = project.tilesets[map.tilesetId];
  const area = clampTerrainRect(map, rect);
  const w = map.width;
  const h = map.height;
  const legacy = hasRelief(map.relief);
  const mode = tileset ? detectFlatTerrainMode(map, tileset) : "outdoor";
  const spec = tileset ? activeFlatCliffSpec(map, tileset, mode) : null;
  const flat = !legacy && tileset ? flatHillStats(map, tileset, mode) : null;
  const flatLevels = spec && spec.hasDedicatedCliffSpec ? inferFlatHillLevels(map, spec) : null;
  let legacyMaxTier = 0;
  if (legacy && map.relief?.levels) {
    for (let i = 0; i < map.relief.levels.length; i += 1) {
      const lv = map.relief.levels[i] ?? 0;
      if (lv > legacyMaxTier) legacyMaxTier = lv;
    }
  }
  const maxTier = legacy ? legacyMaxTier : (flat?.maxTier ?? 0);
  const terrainMode: TerrainAuditReport["terrainMode"] = legacy
    ? "legacy-relief"
    : maxTier > 0
      ? "flat-grid"
      : "flat";

  const defects: TerrainDefect[] = [];
  const structures = structureCellSet(map);
  const waterSet = tileset ? buildWaterTileSet(tileset) : new Set<number>();

  // 1. 1:1 절벽·테두리·투명 충돌 오버레이 정합성 검사
  if (spec && spec.hasDedicatedCliffSpec && flatLevels) {
    const { strayOverlays, missingRimOverlays, brokenCliffs } = findBrokenCliffCells(map, spec, flatLevels, area, structures, tileset);
    if (strayOverlays.length > 0) {
      const r = boundingRect(strayOverlays);
      defects.push({
        kind: "stray-solid-overlay",
        severity: "error",
        count: strayOverlays.length,
        rect: r,
        sampleCells: strayOverlays.slice(0, 8),
        message: `평지/비테두리 칸 ${strayOverlays.length}곳에 보이지 않는 충돌 오버레이(${spec.solidOverlayTile}) 잔재가 남아 통행을 막습니다`,
        suggestedFix: `repair_terrain({ mapId: "${map.id}", rect: ${JSON.stringify(r)}, fixes: ["cleanStrayOverlays"] })`,
      });
    }
    if (missingRimOverlays.length > 0) {
      const r = boundingRect(missingRimOverlays);
      defects.push({
        kind: "missing-rim-overlay",
        severity: "warning",
        count: missingRimOverlays.length,
        rect: r,
        sampleCells: missingRimOverlays.slice(0, 8),
        message: `언덕 테두리 ${missingRimOverlays.length}칸에 충돌 오버레이가 빠져 절벽을 뚫고 걸을 수 있습니다`,
        suggestedFix: `repair_terrain({ mapId: "${map.id}", rect: ${JSON.stringify(r)}, fixes: ["cleanStrayOverlays"] })`,
      });
    }
    if (brokenCliffs.length > 0) {
      const r = boundingRect(brokenCliffs);
      defects.push({
        kind: "broken-cliff",
        severity: "error",
        count: brokenCliffs.length,
        rect: r,
        sampleCells: brokenCliffs.slice(0, 8),
        message: `깨진 절벽·고아 테두리·잘린 고원 가장자리 ${brokenCliffs.length}칸 (영역 ${r.x},${r.y} ${r.w}×${r.h})`,
        suggestedFix: `repair_terrain({ mapId: "${map.id}", rect: ${JSON.stringify(r)}, fixes: ["healCliffs"] })`,
      });
    }
  }

  // 2. 저장 시점 오토타일 경계 불일치 검사 (비파괴 시뮬레이션 — area 내부 쓰기만 집계)
  if (tileset && area.w > 0 && area.h > 0) {
    const probeMap: GameMap = {
      ...map,
      lowerTiles: map.lowerTiles.slice(),
    };
    const canProbeWrite = (px: number, py: number): boolean => (
      px >= area.x && py >= area.y && px < area.x + area.w && py < area.y + area.h
      && !structures.has(py * w + px)
    );
    const polishRes = polishMapTerrain(probeMap, tileset, area, canProbeWrite);
    if (polishRes.changed > 0) {
      const changedCells: { x: number; y: number }[] = [];
      for (let y = area.y; y < area.y + area.h; y += 1) {
        for (let x = area.x; x < area.x + area.w; x += 1) {
          const i = y * w + x;
          if (probeMap.lowerTiles[i] !== map.lowerTiles[i]) {
            changedCells.push({ x, y });
          }
        }
      }
      const r = boundingRect(changedCells);
      const groupNames = polishRes.groups.slice(0, 3).map((g) => `${g.groupName}(${g.changed})`).join(", ");
      defects.push({
        kind: "autotile-seam",
        severity: "warning",
        count: polishRes.changed,
        rect: r,
        sampleCells: changedCells.slice(0, 8),
        message: `오토타일 경계 불일치 ${polishRes.changed}칸 (${groupNames}) — 직각/계단식 이음매`,
        suggestedFix: `polish_terrain({ mapId: "${map.id}", rect: ${JSON.stringify(r)} })`,
      });
    }
  }

  // 3. 물·절벽 위 기물/나무 충돌, 고아 나무, 1칸 톱니 물가, 마른 땅 고아 다리 검사
  const waterProps: { x: number; y: number }[] = [];
  const cliffProps: { x: number; y: number }[] = [];
  const orphanTrees: { x: number; y: number }[] = [];
  const jaggedWater: { x: number; y: number }[] = [];
  const staleWaterDepth: { x: number; y: number }[] = [];
  const orphanBridges = findOrphanBridgeCells(map, spec, waterSet, area, structures, tileset);
  const checkRtpTrees = Boolean(tileset && isCombinedTownCompatibleTileset(tileset));
  // 다리·잔교·배처럼 물 위에 올려진 구조물(structurePlacements) 아래 칸은 물이 이어지는 것으로 본다(물가 톱니 오탐 방지).
  const waterUnderStructures = new Set<number>();
  const allowQuarterLake = !tileset || supportsChipsetQuarterComposition(tileset);
  for (const pl of structurePlacementsOf(map)) {
    const prevLower = pl.before?.lower;
    if (!prevLower?.length) continue;
    for (let dy = 0; dy < pl.h; dy += 1) {
      for (let dx = 0; dx < pl.w; dx += 1) {
        const gx = pl.x + dx;
        const gy = pl.y + dy;
        if (gx < 0 || gy < 0 || gx >= w || gy >= h) continue;
        const prev = prevLower[dy * pl.w + dx];
        if (prev !== undefined && (waterSet.has(prev) || (allowQuarterLake && isLakeAutotileTile(prev, tileset)))) {
          waterUnderStructures.add(gy * w + gx);
        }
      }
    }
  }

  for (let y = area.y; y < area.y + area.h; y += 1) {
    for (let x = area.x; x < area.x + area.w; x += 1) {
      const i = y * w + x;
      if (structures.has(i)) continue;
      const l1 = layerTileAt(map, 1, i);
      const l3 = layerTileAt(map, 3, i);
      const l4 = layerTileAt(map, 4, i);
      const hasUpper = l3 >= 0 || l4 >= 0;
      const water = isWaterCellAt(map, waterSet, i, tileset);
      const bridgeOnUpper = isBridgeDeckTile(spec, l3) || isBridgeDeckTile(spec, l4);

      if (!water && !isBridgeDeckTile(spec, l1) && (map.terrainDesign?.waterDepth?.[i] ?? 0) > 0) {
        staleWaterDepth.push({ x, y });
      }

      if (water) {
        if (hasUpper && !bridgeOnUpper) {
          waterProps.push({ x, y });
        }
        // 1칸 톱니 물가: 던전 모드는 의도된 1칸 수로가 있으므로 야외 모드에서만 검사한다.
        if (mode !== "dungeon") {
          let waterNbrs = 0;
          let inBoundsNbrs = 0;
          for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
            const nx = x + dx;
            const ny = y + dy;
            if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
            inBoundsNbrs += 1;
            const ni = ny * w + nx;
            if (isWaterCellAt(map, waterSet, ni, tileset) || isBridgeDeckTile(spec, layerTileAt(map, 1, ni)) || waterUnderStructures.has(ni)) {
              waterNbrs += 1;
            }
          }
          if (inBoundsNbrs === 4 && waterNbrs <= 1) {
            jaggedWater.push({ x, y });
          }
        }
      } else {
        // 절벽 테두리/벽면 위에 얹힌 상층 기물/나무 (전용 절벽 규격이 있는 칩셋에서만 검사)
        if (hasUpper && spec && spec.hasDedicatedCliffSpec && (spec.rimSet.has(l1) || spec.southUpperSet.has(l1) || spec.southLowerSet.has(l1))) {
          cliffProps.push({ x, y });
        }
      }

      if (checkRtpTrees) {
        // 고아 나무 수관 (아래 칸에 밑동 없음)
        if (LAYOUT_TREE_CANOPY_IDS.has(l3)) {
          const below = y + 1 < h ? (y + 1) * w + x : -1;
          const hasTrunkBelow = below >= 0 && (
            LAYOUT_TREE_TRUNK_IDS.has(layerTileAt(map, 1, below)) ||
            LAYOUT_TREE_TRUNK_IDS.has(layerTileAt(map, 3, below))
          );
          if (!hasTrunkBelow) orphanTrees.push({ x, y });
        }
        // 고아 나무 밑동 (위 칸에 수관 없음)
        if (LAYOUT_TREE_TRUNK_IDS.has(l1) || LAYOUT_TREE_TRUNK_IDS.has(l3)) {
          const above = y - 1 >= 0 ? (y - 1) * w + x : -1;
          const hasCanopyAbove = above >= 0 && (
            LAYOUT_TREE_CANOPY_IDS.has(layerTileAt(map, 3, above)) ||
            LAYOUT_TREE_CANOPY_IDS.has(layerTileAt(map, 4, above))
          );
          if (!hasCanopyAbove) orphanTrees.push({ x, y });
        }
      }
    }
  }

  if (waterProps.length > 0) {
    const r = boundingRect(waterProps);
    defects.push({
      kind: "water-prop-conflict",
      severity: "error",
      count: waterProps.length,
      rect: r,
      sampleCells: waterProps.slice(0, 8),
      message: `물 위에 떠 있는 상층 소품·나무 ${waterProps.length}칸`,
      suggestedFix: `repair_terrain({ mapId: "${map.id}", rect: ${JSON.stringify(r)}, fixes: ["cleanConflicts"] })`,
    });
  }
  if (cliffProps.length > 0) {
    const r = boundingRect(cliffProps);
    defects.push({
      kind: "cliff-prop-conflict",
      severity: "warning",
      count: cliffProps.length,
      rect: r,
      sampleCells: cliffProps.slice(0, 8),
      message: `절벽 벽면·테두리 위에 걸친 상층 기물·나무 ${cliffProps.length}칸`,
      suggestedFix: `repair_terrain({ mapId: "${map.id}", rect: ${JSON.stringify(r)}, fixes: ["cleanConflicts"] })`,
    });
  }
  if (orphanTrees.length > 0) {
    const r = boundingRect(orphanTrees);
    defects.push({
      kind: "orphan-tree",
      severity: "warning",
      count: orphanTrees.length,
      rect: r,
      sampleCells: orphanTrees.slice(0, 8),
      message: `밑동/수관 짝이 깨진 고아 나무 ${orphanTrees.length}칸`,
      suggestedFix: `repair_terrain({ mapId: "${map.id}", rect: ${JSON.stringify(r)}, fixes: ["cleanConflicts"] })`,
    });
  }
  if (jaggedWater.length > 0) {
    const r = boundingRect(jaggedWater);
    defects.push({
      kind: "jagged-water-spur",
      severity: "warning",
      count: jaggedWater.length,
      rect: r,
      sampleCells: jaggedWater.slice(0, 8),
      message: `1칸 폭 톱니 돌출 물가·고립 물웅덩이 ${jaggedWater.length}칸`,
      suggestedFix: `repair_terrain({ mapId: "${map.id}", rect: ${JSON.stringify(r)}, fixes: ["smoothWater"] })`,
    });
  }
  if (orphanBridges.length > 0) {
    const r = boundingRect(orphanBridges);
    defects.push({
      kind: "orphan-bridge",
      severity: "warning",
      count: orphanBridges.length,
      rect: r,
      sampleCells: orphanBridges.slice(0, 8),
      message: `물과 접하지 않은 마른 땅의 고아 다리 잔재 ${orphanBridges.length}칸`,
      suggestedFix: `repair_terrain({ mapId: "${map.id}", rect: ${JSON.stringify(r)}, fixes: ["cleanConflicts"] })`,
    });
  }
  if (staleWaterDepth.length > 0) {
    const r = boundingRect(staleWaterDepth);
    defects.push({
      kind: "stale-water-depth",
      severity: "warning",
      count: staleWaterDepth.length,
      rect: r,
      sampleCells: staleWaterDepth.slice(0, 8),
      message: `마른 땅 ${staleWaterDepth.length}칸에 유령 물 깊이(waterDepth>0) 메타데이터 잔재가 남아 있습니다`,
      suggestedFix: `repair_terrain({ mapId: "${map.id}", rect: ${JSON.stringify(r)}, fixes: ["polishAutotiles"] })`,
    });
  }

  // 4. 집터 단차·문앞 통행 정합성 검사
  if (tileset) {
    const badStructures: { x: number; y: number }[] = [];
    const badNames: string[] = [];
    for (const p of structurePlacementsOf(map)) {
      const pRect: TerrainPolishRect = { x: p.x, y: p.y, w: p.w, h: p.h + 1 };
      if (!rectsOverlap(area, pRect)) continue;
      const kit = tileset.structureKits?.find((k) => k.id === p.kitId);
      const door = kit?.parts?.find((part) => part.kind === "entrance");
      const doorFront = door ? { x: p.x + door.dx, y: p.y + door.dy + door.h } : null;
      const lvls = new Set<number>();
      let rimClip = false;
      for (let y = p.y; y < p.y + p.h; y += 1) {
        for (let x = p.x; x < p.x + p.w; x += 1) {
          if (x < 0 || y < 0 || x >= w || y >= h) continue;
          const idx = y * w + x;
          lvls.add(legacy ? (map.relief?.levels[idx] ?? 0) : (flatLevels?.[idx] ?? 0));
          if (spec && spec.hasDedicatedCliffSpec && spec.borderAndStairSet.has(layerTileAt(map, 1, idx))) rimClip = true;
        }
      }
      let doorBlocked = false;
      if (doorFront && doorFront.x >= 0 && doorFront.y >= 0 && doorFront.x < w && doorFront.y < h) {
        const di = doorFront.y * w + doorFront.x;
        lvls.add(legacy ? (map.relief?.levels[di] ?? 0) : (flatLevels?.[di] ?? 0));
        const pass = cellPassability(tileset, map, di);
        if (!pass.up || !pass.down || !pass.left || !pass.right) doorBlocked = true;
      }
      if (lvls.size > 1 || rimClip || doorBlocked) {
        badStructures.push({ x: p.x, y: p.y });
        const why = [
          lvls.size > 1 ? `단차 어긋남(${[...lvls].join("/")})` : "",
          rimClip ? "절벽 테두리 침범" : "",
          doorBlocked ? "문앞 막힘" : "",
        ].filter(Boolean).join("·");
        badNames.push(`${p.id}(${why})`);
      }
    }
    if (badStructures.length > 0) {
      const r = boundingRect(badStructures);
      defects.push({
        kind: "structure-foundation",
        severity: "error",
        count: badStructures.length,
        rect: r,
        sampleCells: badStructures.slice(0, 6),
        message: `집터/문앞 지형 결함 ${badStructures.length}채: ${badNames.slice(0, 4).join(", ")}`,
        suggestedFix: `sculpt_relief 로 집터와 문앞을 같은 단의 평평한 고원으로 맞추고 check_terrain_access 로 검증하세요`,
      });
    }
  }

  // 5. 고립 고원(돌계단 미연결) 검사
  const access = reliefAccess(project, map);
  if (access && access.unreachableHigh > 0) {
    const inAreaRegions = access.regions.filter((g) => {
      const gr: TerrainPolishRect = { x: g.rect[0], y: g.rect[1], w: g.rect[2] - g.rect[0] + 1, h: g.rect[3] - g.rect[1] + 1 };
      return rectsOverlap(area, gr);
    });
    if (inAreaRegions.length > 0) {
      const cells = inAreaRegions.reduce((sum, g) => sum + g.cells, 0);
      const first = inAreaRegions[0]!;
      const r: TerrainPolishRect = {
        x: Math.min(...inAreaRegions.map((g) => g.rect[0])),
        y: Math.min(...inAreaRegions.map((g) => g.rect[1])),
        w: Math.max(...inAreaRegions.map((g) => g.rect[2])) - Math.min(...inAreaRegions.map((g) => g.rect[0])) + 1,
        h: Math.max(...inAreaRegions.map((g) => g.rect[3])) - Math.min(...inAreaRegions.map((g) => g.rect[1])) + 1,
      };
      defects.push({
        kind: "unreachable-plateau",
        severity: "error",
        count: cells,
        rect: r,
        sampleCells: inAreaRegions.slice(0, 6).map((g) => g.ramp ?? { x: g.rect[0], y: g.rect[1] }),
        message: `출발점에서 걸어 닿지 못하는 고립 고원 ${inAreaRegions.length}곳(총 ${cells}칸, 예: [${first.rect.join(",")}] ${first.minLevel}단)`,
        suggestedFix: first.ramp
          ? `repair_terrain({ mapId: "${map.id}", fixes: ["connectPlateaus"] }) 또는 place_terrain_ramp({ mapId: "${map.id}", at: ${JSON.stringify(first.ramp)}, width: 2 })`
          : `repair_terrain({ mapId: "${map.id}", fixes: ["healCliffs", "connectPlateaus"] }) 또는 lay_terrain_road 로 연결`,
      });
    }
  }

  // 6. 구 map.relief 존재 및 1:1 격자 혼재 검사
  if (legacy && map.relief) {
    const legacyCheck = checkRelief(gridFromRelief(map.relief), map.relief.style);
    const flatMax = flatHillStats(map, tileset, mode)?.maxTier ?? 0;
    const mixed = flatMax > 0;
    if (mixed || legacyCheck.hidden > 0 || legacyCheck.cut > 0) {
      defects.push({
        kind: "legacy-relief",
        severity: mixed ? "error" : "warning",
        count: Math.max(1, legacyCheck.hidden + legacyCheck.cut),
        rect: area,
        sampleCells: [],
        message: mixed
          ? `구 map.relief(렌더링 들어올림)와 1:1 격자 언덕(${flatMax}단)이 혼재되어 좌표가 어긋납니다`
          : `구 map.relief 지형(가려진 칸 ${legacyCheck.hidden}, 깎인 칸 ${legacyCheck.cut}) — 1:1 평지 격자 전환 권장`,
        suggestedFix: `repair_terrain({ mapId: "${map.id}", migrateLegacyRelief: true })`,
      });
    }
  }

  const totalDefectCells = defects.reduce((sum, d) => sum + d.count, 0);
  const healthy = defects.length === 0;
  const summary = healthy
    ? `${map.name} 지형 감사 통과 — 결함 0건 (${terrainMode}, 최대 ${maxTier}단)`
    : `${map.name} 지형 결함 ${defects.length}종(총 ${totalDefectCells}칸): ${defects.map((d) => `${d.kind}(${d.count})`).join(", ")}`;

  return {
    mapId: map.id,
    mapName: map.name,
    tilesetId: map.tilesetId,
    rect: area,
    terrainMode,
    maxTier,
    healthy,
    totalDefectCells,
    defectCount: defects.length,
    defects,
    access,
    summary,
  };
}
