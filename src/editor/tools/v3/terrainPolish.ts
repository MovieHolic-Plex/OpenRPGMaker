// 지형 경계 다듬기 — 이미 깔려 있는 지형의 오토타일 변형을 다시 계산한다.
//
// 왜 필요한가(2026-07-26 브라우저 실측): 모래·흙길 같은 지형은 **저장 시점** 오토타일이다
// (물/호수만 렌더 시점 쿼터 합성). 그래서 각진 상태로 저장된 맵은 렌더가 고쳐주지 못하고,
// 실제 샘플 게임의 모래-잔디 경계가 계단식 직각으로 보인다. 새로 칠할 때는 fill_region 이
// resolveAutotile 을 부르지만, **이미 있는 맵을 다듬는 경로가 없었다.**
//
// 동작: 타일셋의 오토타일 그룹마다 "그 그룹의 멤버인 셀" 을 모아 resolveAutotile 로 마스크를
// 다시 계산한다. 멤버가 아닌 칸은 손대지 않으므로 잔디 바닥·소품·상층은 그대로다.

import { autotileGroupsForTileset } from "@/project/defaults/autotileGroups";
import { BEODEUL_NATURE, BEODEUL_NATURE_TEXTURE } from "@/project/defaults/beodeulNature";
import { layerTileAt } from "@/project/mapLayers";
import type { AutotileGroup, GameMap, TilesetDef } from "@/project/types";
import { waterShoreTiles } from "@/editor/tools/beodeulWater";
import { resolveAutotile, type AutotilePoint } from "./rmTypeExpander";

export interface TerrainPolishRect {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
}

export interface TerrainPolishGroupResult {
  readonly groupId: string;
  readonly groupName: string;
  /** 이 그룹 멤버로 발견된 칸 수. */
  readonly memberCells: number;
  /** 변형이 실제로 바뀐 칸 수. */
  readonly changed: number;
}

export interface TerrainPolishResult {
  readonly changed: number;
  readonly scannedCells: number;
  /** 바뀐 그룹만, 변경량 내림차순. */
  readonly groups: readonly TerrainPolishGroupResult[];
}

/** rect 를 맵 안으로 자른다. 생략 시 맵 전체. */
function clampRect(map: GameMap, rect: TerrainPolishRect | undefined): TerrainPolishRect {
  if (!rect) return { x: 0, y: 0, w: map.width, h: map.height };
  const x = Math.max(0, Math.min(map.width - 1, Math.floor(rect.x)));
  const y = Math.max(0, Math.min(map.height - 1, Math.floor(rect.y)));
  return {
    x,
    y,
    w: Math.max(0, Math.min(map.width - x, Math.floor(rect.w))),
    h: Math.max(0, Math.min(map.height - y, Math.floor(rect.h))),
  };
}

/** rect 안에서 group 멤버 타일이 놓인 칸을 모은다. */
function memberCellsInRect(map: GameMap, group: AutotileGroup, rect: TerrainPolishRect): AutotilePoint[] {
  const members = new Set<number>(group.memberTileIds);
  const cells: AutotilePoint[] = [];
  for (let y = rect.y; y < rect.y + rect.h; y += 1) {
    for (let x = rect.x; x < rect.x + rect.w; x += 1) {
      if (members.has(map.lowerTiles[y * map.width + x]!)) cells.push({ x, y });
    }
  }
  return cells;
}

/**
 * 버들항 자연 둑 물(1층 = canalBody 255, 2층 = beodeulWater/beodeulNature 자연 풀·눈·늪 둑 덧그림) 판별용 2층 타일 집합.
 * 이 칸은 의도적으로 직선 돌둑 대신 둥근 자연 둑을 얹은 물가이므로 resolveAutotile 로 돌둑으로 되돌리면 안 된다.
 */
function naturalBankOverlayTiles(tileset: TilesetDef | undefined): Set<number> {
  const out = tileset ? waterShoreTiles(tileset) : new Set<number>();
  if (!tileset?.tileGrafts?.length) return out;
  const natureBanks = new Set<number>([
    ...BEODEUL_NATURE.bankGrass,
    ...BEODEUL_NATURE.bankSnow,
    ...BEODEUL_NATURE.bankBog,
    ...BEODEUL_NATURE.bankLawn,
    ...BEODEUL_NATURE.bankMud,
  ].filter((t) => t >= 0));
  for (const graft of tileset.tileGrafts) {
    if (graft.sourceChipset === BEODEUL_NATURE_TEXTURE && natureBanks.has(graft.sourceTile)) {
      out.add(graft.targetTile);
    }
  }
  return out;
}

/**
 * 서로 다른 하층 오토타일 그룹이 내부 4×4 몸통 타일을 공유하는 경우(예: 스팀펑크의
 * `sp-v2-at-cobble-on-turf` 와 `sp-v2-at-cobble-on-cinder`, 버들항의 `beodeul_yard_flag` 와
 * `beodeul_yard_flag_dirt`), 각 그룹이 남의 구역의 공유 내부 타일을 자기 경계 타일로 덮어써
 * 끝없이 핑퐁(autotile-seam 오탐)하는 것을 막기 위해 연결 성분별 소유 그룹을 먼저 정한다.
 * 반환: 공유 타일이 놓인 칸 index → 해당 칸을 다듬을 유일한 그룹 id.
 */
function resolveSharedTileOwners(map: GameMap, groups: readonly AutotileGroup[]): Map<number, string> {
  const lowerGroups = groups.filter((g) => (g.layer ?? "lower") !== "upper");
  const tileGroups = new Map<number, string[]>();
  for (const g of lowerGroups) {
    const seen = new Set<number>();
    for (const t of g.memberTileIds) {
      if (seen.has(t)) continue;
      seen.add(t);
      const list = tileGroups.get(t);
      if (list) list.push(g.id);
      else tileGroups.set(t, [g.id]);
    }
  }

  // 공유 타일을 가지면서 각자 고유 타일도 보유한 경합 그룹 쌍만 선별(완전 동일 별칭 쌍은 제외)
  const exclusiveByGroup = new Map<string, Set<number>>();
  const sharedTiles = new Set<number>();
  for (const g of lowerGroups) exclusiveByGroup.set(g.id, new Set());
  for (const [t, ids] of tileGroups) {
    if (ids.length === 1) exclusiveByGroup.get(ids[0]!)!.add(t);
    else if (ids.length > 1) sharedTiles.add(t);
  }
  const contestedGroupIds = new Set<string>();
  for (const t of sharedTiles) {
    const ids = tileGroups.get(t)!;
    const withExcl = ids.filter((id) => (exclusiveByGroup.get(id)?.size ?? 0) > 0);
    if (withExcl.length >= 2) {
      for (const id of withExcl) contestedGroupIds.add(id);
    }
  }
  const owners = new Map<number, string>();
  if (contestedGroupIds.size < 2) return owners;

  const w = map.width;
  const h = map.height;
  const total = w * h;
  const contestedTiles = new Set<number>();
  for (const g of lowerGroups) {
    if (!contestedGroupIds.has(g.id)) continue;
    for (const t of g.memberTileIds) contestedTiles.add(t);
  }
  const visited = new Uint8Array(total);
  for (let i = 0; i < total; i += 1) {
    if (visited[i]) continue;
    const t0 = map.lowerTiles[i]!;
    if (!contestedTiles.has(t0)) continue;
    const comp: number[] = [];
    const counts = new Map<string, number>();
    const queue: number[] = [i];
    visited[i] = 1;
    for (let q = 0; q < queue.length; q += 1) {
      const cur = queue[q]!;
      comp.push(cur);
      const ct = map.lowerTiles[cur]!;
      const ids = tileGroups.get(ct);
      if (ids && ids.length === 1 && contestedGroupIds.has(ids[0]!)) {
        counts.set(ids[0]!, (counts.get(ids[0]!) ?? 0) + 1);
      }
      const cx = cur % w;
      const cy = Math.floor(cur / w);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = cx + dx;
        const ny = cy + dy;
        if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
        const ni = ny * w + nx;
        if (visited[ni]) continue;
        if (!contestedTiles.has(map.lowerTiles[ni]!)) continue;
        visited[ni] = 1;
        queue.push(ni);
      }
    }
    let winner = "";
    let best = 0;
    for (const [gid, c] of counts) {
      if (c > best) { best = c; winner = gid; }
    }
    if (!winner) {
      for (const g of lowerGroups) {
        if (contestedGroupIds.has(g.id)) { winner = g.id; break; }
      }
    }
    for (const idx of comp) {
      if (sharedTiles.has(map.lowerTiles[idx]!)) owners.set(idx, winner);
    }
  }
  return owners;
}

/**
 * 맵(또는 rect)의 지형 오토타일을 다시 계산한다. map.lowerTiles 를 제자리에서 수정한다.
 *
 * 주의: resolveAutotile 은 넘긴 칸의 **8-이웃 링까지** 재검사하므로 rect 경계 바로 밖의
 * 같은 지형 칸도 한 겹 다듬어진다. 경계에서 변형이 어긋나 보이는 것을 막으려면 이게 옳다.
 */
export function polishMapTerrain(
  map: GameMap,
  tileset: TilesetDef | undefined,
  rect?: TerrainPolishRect,
  canWrite?: (x: number, y: number) => boolean,
): TerrainPolishResult {
  const area = clampRect(map, rect);
  const results: TerrainPolishGroupResult[] = [];
  let changed = 0;
  if (area.w === 0 || area.h === 0) return { changed: 0, scannedCells: 0, groups: [] };
  const allGroups = autotileGroupsForTileset(tileset);
  const sharedOwners = resolveSharedTileOwners(map, allGroups);
  let naturalBanks: Set<number> | undefined;
  for (const group of allGroups) {
    if ((group.layer ?? "lower") === "upper") continue;
    const rawCells = memberCellsInRect(map, group, area);
    if (rawCells.length === 0) continue;
    const cells = sharedOwners.size > 0
      ? rawCells.filter((pt) => {
          const owner = sharedOwners.get(pt.y * map.width + pt.x);
          return !owner || owner === group.id;
        })
      : rawCells;
    if (cells.length === 0) continue;
    let groupCanWrite = canWrite;
    if (sharedOwners.size > 0) {
      const baseCanWrite = groupCanWrite;
      const gid = group.id;
      groupCanWrite = (x, y) => {
        if (baseCanWrite && !baseCanWrite(x, y)) return false;
        const owner = sharedOwners.get(y * map.width + x);
        if (owner && owner !== gid) return false;
        return true;
      };
    }
    if (group.id === "beodeul_canal_lake_47" && tileset) {
      const canalBody = group.variantMap?.["255"];
      naturalBanks ??= naturalBankOverlayTiles(tileset);
      if (canalBody !== undefined && naturalBanks.size > 0) {
        const banks = naturalBanks;
        const baseCanWrite = groupCanWrite;
        groupCanWrite = (x, y) => {
          if (baseCanWrite && !baseCanWrite(x, y)) return false;
          const idx = y * map.width + x;
          if (map.lowerTiles[idx] === canalBody && banks.has(layerTileAt(map, 2, idx))) return false;
          return true;
        };
      }
    }
    const groupChanged = resolveAutotile(group, cells, map, groupCanWrite);
    changed += groupChanged;
    if (groupChanged > 0) {
      results.push({
        groupId: group.id,
        groupName: group.name,
        memberCells: cells.length,
        changed: groupChanged,
      });
    }
  }
  results.sort((a, b) => b.changed - a.changed);
  return { changed, scannedCells: area.w * area.h, groups: results };
}

/** 사람이 읽는 한 줄 요약. 도구 summary 와 에디터 토스트가 공유한다. */
export function describeTerrainPolish(mapName: string, result: TerrainPolishResult): string {
  if (result.changed === 0) {
    return `${mapName} 지형 경계는 이미 정돈돼 있습니다 — 바꿀 칸이 없습니다(${result.scannedCells}칸 검사).`;
  }
  const detail = result.groups.map((g) => `${g.groupName} ${g.changed}칸`).join(", ");
  return `${mapName} 지형 경계 ${result.changed}칸 다듬음 (${detail}).`;
}
