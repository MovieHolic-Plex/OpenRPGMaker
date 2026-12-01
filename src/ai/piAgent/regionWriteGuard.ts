import type { GameEvent, GameMap, Project } from "@/project/types";
import { footprintBounds, normalizeCharacterFootprint } from "../../project/footprint";
import { jsonEqual } from "../../util/structuralJson";
import type { MapRunLockRegion } from "./mapRunLocks.mjs";

const GRID_FIELDS = ["lowerTiles", "upperTiles", "lowerOverlayTiles", "upperOverlayTiles", "shadowBits"] as const;
const STACK_FIELDS = ["lowerTileStacks", "upperTileStacks"] as const;

export interface RegionWriteViolation {
  readonly ok: false;
  readonly summary: string;
}

function inRegion(x: number, y: number, region: MapRunLockRegion): boolean {
  return x >= region.x && x < region.x + region.width && y >= region.y && y < region.y + region.height;
}

function eventBoundsInRegion(event: GameEvent, region: MapRunLockRegion): boolean {
  const footprints = event.pages?.length
    ? event.pages.map((page) => normalizeCharacterFootprint(page.footprint))
    : [normalizeCharacterFootprint(undefined)];
  for (const footprint of footprints) {
    const body = footprintBounds(event.x, event.y, footprint);
    if (body.left < region.x || body.top < region.y
      || body.right >= region.x + region.width || body.bottom >= region.y + region.height) {
      return false;
    }
  }
  return true;
}

function outsideGridSamples(
  before: readonly number[] | undefined,
  after: readonly number[] | undefined,
  width: number,
  height: number,
  region: MapRunLockRegion,
  defaultValue: number,
): { readonly count: number; readonly sample: readonly string[] } {
  if (before === after) return { count: 0, sample: [] };
  const total = width * height;
  let count = 0;
  const sample: string[] = [];
  for (let i = 0; i < total; i += 1) {
    const b = before?.[i] ?? defaultValue;
    const a = after?.[i] ?? defaultValue;
    if (b === a) continue;
    const x = i % width;
    const y = Math.floor(i / width);
    if (!inRegion(x, y, region)) {
      count += 1;
      if (sample.length < 4) sample.push(`(${x},${y})`);
    }
  }
  return { count, sample };
}

function outsideStackSamples(
  before: Record<number, number[]> | undefined,
  after: Record<number, number[]> | undefined,
  width: number,
  region: MapRunLockRegion,
): { readonly count: number; readonly sample: readonly string[] } {
  if (before === after) return { count: 0, sample: [] };
  const keys = new Set([...Object.keys(before ?? {}), ...Object.keys(after ?? {})]);
  let count = 0;
  const sample: string[] = [];
  for (const key of keys) {
    const index = Number(key);
    if (!Number.isInteger(index) || index < 0) continue;
    if (jsonEqual(before?.[index], after?.[index])) continue;
    const x = index % width;
    const y = Math.floor(index / width);
    if (!inRegion(x, y, region)) {
      count += 1;
      if (sample.length < 4) sample.push(`(${x},${y})`);
    }
  }
  return { count, sample };
}

function outsideEventChanges(before: GameMap, after: GameMap, region: MapRunLockRegion): string[] {
  if (before.events === after.events) return [];
  const beforeById = new Map(before.events.map((event) => [event.id, event]));
  const afterById = new Map(after.events.map((event) => [event.id, event]));
  const bad: string[] = [];
  for (const [id, next] of afterById) {
    const prev = beforeById.get(id);
    if (prev && jsonEqual(prev, next)) continue;
    if (!eventBoundsInRegion(next, region) || (prev && !eventBoundsInRegion(prev, region))) {
      bad.push(`${next.name || id}(${next.x},${next.y})`);
    }
  }
  for (const [id, prev] of beforeById) {
    if (afterById.has(id)) continue;
    if (!eventBoundsInRegion(prev, region)) {
      bad.push(`삭제 ${prev.name || id}(${prev.x},${prev.y})`);
    }
  }
  return bad;
}

function inRegionOrDoorFront(x: unknown, y: unknown, region: MapRunLockRegion): boolean {
  const nx = Number(x);
  const ny = Number(y);
  if (!Number.isFinite(nx) || !Number.isFinite(ny)) return false;
  return nx >= region.x
    && nx < region.x + region.width
    && ny >= region.y
    && ny <= region.y + region.height;
}

function leadsToTargets(value: unknown, targets: ReadonlySet<string>, lockedRegion: MapRunLockRegion): boolean {
  if (Array.isArray(value)) return value.some((item) => leadsToTargets(item, targets, lockedRegion));
  if (!value || typeof value !== "object") return false;
  const record = value as Record<string, unknown>;
  if (typeof record.mapId === "string" && targets.has(record.mapId)
    && (record.kind === "transfer" || record.kind === "timeGate" || "toX" in record || "x" in record)) {
    if (record.mapId === lockedRegion.mapId) {
      const tx = "toX" in record ? record.toX : record.x;
      const ty = "toY" in record ? record.toY : record.y;
      return inRegionOrDoorFront(tx, ty, lockedRegion);
    }
    return true;
  }
  return Object.values(record).some((item) => leadsToTargets(item, targets, lockedRegion));
}

function isAllowedReturnDoorOnlyChange(
  prev: GameMap,
  next: GameMap,
  allowedTargets: ReadonlySet<string>,
  lockedRegion: MapRunLockRegion,
): boolean {
  const { events: prevEvents, ...prevRest } = prev;
  const { events: nextEvents, ...nextRest } = next;
  if (!jsonEqual(prevRest, nextRest)) return false;
  const prevById = new Map(prevEvents.map((ev) => [ev.id, ev]));
  const nextById = new Map(nextEvents.map((ev) => [ev.id, ev]));
  let touchedReturnDoor = false;
  for (const [id, oldEv] of prevById) {
    const curEv = nextById.get(id);
    if (curEv && jsonEqual(oldEv, curEv)) continue;
    // 기존 집 교체 시 선택 영역 안으로 복귀하는 기존 실내 맵의 복귀 문 이벤트만 좌표 갱신·교체·정리를 허용한다.
    const oldLeadsBack = leadsToTargets(oldEv.pages ?? oldEv.commands, allowedTargets, lockedRegion);
    if (!oldLeadsBack) return false;
    if (curEv && !leadsToTargets(curEv.pages ?? curEv.commands, allowedTargets, lockedRegion)) return false;
    touchedReturnDoor = true;
  }
  for (const ev of nextEvents) {
    if (prevById.has(ev.id)) continue;
    if (!leadsToTargets(ev.pages ?? ev.commands, allowedTargets, lockedRegion)) return false;
    touchedReturnDoor = true;
  }
  return touchedReturnDoor;
}

function sameTilesetImage(
  a: NonNullable<Project["tilesets"][string]>["image"],
  b: NonNullable<Project["tilesets"][string]>["image"],
): boolean {
  if (a === b) return true;
  if (a.type !== b.type) return false;
  const ar = a as unknown as Record<string, unknown>;
  const br = b as unknown as Record<string, unknown>;
  return ar.id === br.id && ar.assetId === br.assetId && ar.dataUrl === br.dataUrl && ar.url === br.url;
}

function isAdditiveTilesetExtension(
  prevTs: NonNullable<Project["tilesets"][string]>,
  nextTs: NonNullable<Project["tilesets"][string]>,
): boolean {
  if (prevTs === nextTs) return true;
  if (prevTs.id !== nextTs.id || prevTs.name !== nextTs.name || prevTs.tileSize !== nextTs.tileSize || prevTs.tilesPerRow !== nextTs.tilesPerRow) return false;
  if (!sameTilesetImage(prevTs.image, nextTs.image)) return false;
  if (nextTs.count < prevTs.count) return false;
  const n = prevTs.count;
  if (prevTs.passability !== nextTs.passability) {
    for (let i = 0; i < n; i += 1) {
      const pa = prevTs.passability[i];
      const pb = nextTs.passability[i];
      if (pa === pb) continue;
      if (!pa || !pb || pa.up !== pb.up || pa.down !== pb.down || pa.left !== pb.left || pa.right !== pb.right) return false;
    }
  }
  if (prevTs.priority !== nextTs.priority) {
    for (let i = 0; i < n; i += 1) {
      if (prevTs.priority[i] !== nextTs.priority[i]) return false;
    }
  }
  if (prevTs.terrain !== nextTs.terrain) {
    for (let i = 0; i < n; i += 1) {
      if (prevTs.terrain[i] !== nextTs.terrain[i]) return false;
    }
  }
  // 최초 1회 게임 겉모습(tileset.look) 배정은 허용(settleProjectLook / mapBundle.carryTilesetGrafts와 동일).
  // 이미 정해진 look 의 변경·삭제만 차단한다.
  if (prevTs.look && !jsonEqual(prevTs.look, nextTs.look)) return false;
  // 기존 오토타일 그룹의 변조·삭제만 차단하고, 끝 슬롯 이식과 함께 추가되는 새 오토타일 그룹은 허용한다.
  if (prevTs.autotileGroups !== nextTs.autotileGroups) {
    const prevGroups = prevTs.autotileGroups ?? [];
    const nextGroups = nextTs.autotileGroups ?? [];
    if (nextGroups.length < prevGroups.length) return false;
    const nextById = new Map(nextGroups.map((group) => [group.id, group]));
    for (const group of prevGroups) {
      const match = nextById.get(group.id);
      if (!match || !jsonEqual(group, match)) return false;
    }
  }
  const prevGrafts = prevTs.tileGrafts ?? [];
  const nextGrafts = nextTs.tileGrafts ?? [];
  if (nextGrafts.length < prevGrafts.length) return false;
  const prevByTarget = new Map(prevGrafts.map((g) => [g.targetTile, g]));
  for (const g of prevGrafts) {
    const match = nextGrafts.find((ng) => ng.targetTile === g.targetTile);
    if (!match || !jsonEqual(g, match)) return false;
  }
  for (const ng of nextGrafts) {
    if (!prevByTarget.has(ng.targetTile) && ng.targetTile < prevTs.count) return false;
  }
  return true;
}

/**
 * 드래그 영역으로 잠근 실행이 자기 영역 밖의 맵·칸·이벤트를 고쳤는지 검사한다.
 * 같은 맵의 겹치지 않는 영역끼리 병렬 실행할 때 다른 영역을 침범하지 않도록 쓰기 경로에서 강제한다.
 * 단, 실내·던전 새 자식 맵 생성, 타일셋 끝 슬롯 이식(간판·수관 등), 대상 맵으로 돌아오는 왕복 문 추가는 허용한다.
 */
export function findRegionWriteViolation(
  before: Project,
  after: Project,
  region: MapRunLockRegion,
  toolName: string,
  turnStartMapIds?: ReadonlySet<string>,
): RegionWriteViolation | null {
  if (before === after) return null;
  const rectText = `(${region.x},${region.y} ${region.width}×${region.height})`;

  const createdMapIds = Object.keys(after.maps).filter((id) =>
    !(id in before.maps) || (turnStartMapIds !== undefined && !turnStartMapIds.has(id)),
  );
  const createdSet = new Set<string>(createdMapIds);
  const allowedDoorTargets = new Set<string>([region.mapId, ...createdMapIds]);

  // 1. 다른 기존 맵 수정·삭제 차단 (이번 드래그 턴에 새로 만든 실내·던전 자식 맵 편집 및 왕복 복귀 문 이벤트 추가만 허용).
  const otherMapIds = new Set([...Object.keys(before.maps), ...Object.keys(after.maps)]);
  const touchedOtherMaps: string[] = [];
  for (const mapId of otherMapIds) {
    if (mapId === region.mapId) continue;
    if (createdSet.has(mapId)) continue;
    const prev = before.maps[mapId];
    const next = after.maps[mapId];
    if (prev === next) continue;
    if (!prev && next) continue;
    if (prev && next && isAllowedReturnDoorOnlyChange(prev, next, allowedDoorTargets, region)) continue;
    if (!jsonEqual(prev, next)) touchedOtherMaps.push(`${prev?.name ?? next?.name ?? mapId}(${mapId})`);
  }
  if (touchedOtherMaps.length > 0) {
    return {
      ok: false,
      summary: `${toolName} 호출을 되돌렸습니다: 드래그 영역 작업은 맵 '${region.mapId}'의 ${rectText} 안에서만 쓸 수 있습니다(다른 맵 수정 불가: ${touchedOtherMaps.slice(0, 4).join(", ")}).`,
    };
  }

  // 2. 기존 맵이 참조하는 공유 타일셋 파괴적 변경·삭제 차단 (새 타일셋 추가 및 끝 슬롯 이식 추가는 허용).
  if (before.tilesets !== after.tilesets) {
    const referencedTilesetIds = new Set(Object.values(before.maps).map((map) => map.tilesetId));
    for (const tilesetId of referencedTilesetIds) {
      const prevTs = before.tilesets[tilesetId];
      if (!prevTs) continue;
      const nextTs = after.tilesets[tilesetId];
      if (prevTs === nextTs) continue;
      if (!nextTs || !isAdditiveTilesetExtension(prevTs, nextTs)) {
        return {
          ok: false,
          summary: `${toolName} 호출을 되돌렸습니다: 드래그 영역 작업 중 공유 타일셋 '${tilesetId}' 정의를 변경하거나 삭제할 수 없습니다.`,
        };
      }
    }
  }

  // 3. 대상 맵의 크기·타일 크기·타일셋 변경·삭제 차단.
  const prevMap = before.maps[region.mapId];
  const nextMap = after.maps[region.mapId];
  if (prevMap === nextMap) return null;
  if (!prevMap || !nextMap) {
    return {
      ok: false,
      summary: `${toolName} 호출을 되돌렸습니다: 드래그 영역 작업 중 대상 맵 '${region.mapId}'을 삭제하거나 교체할 수 없습니다.`,
    };
  }
  if (prevMap.width !== nextMap.width || prevMap.height !== nextMap.height) {
    return {
      ok: false,
      summary: `${toolName} 호출을 되돌렸습니다: 드래그 영역 작업 중 맵 크기(${prevMap.width}×${prevMap.height} → ${nextMap.width}×${nextMap.height})를 바꿀 수 없습니다.`,
    };
  }
  if (prevMap.tileSize !== nextMap.tileSize) {
    return {
      ok: false,
      summary: `${toolName} 호출을 되돌렸습니다: 드래그 영역 작업 중 맵 타일 크기(${prevMap.tileSize} → ${nextMap.tileSize})를 바꿀 수 없습니다.`,
    };
  }
  if (prevMap.tilesetId !== nextMap.tilesetId) {
    return {
      ok: false,
      summary: `${toolName} 호출을 되돌렸습니다: 드래그 영역 작업 중 맵 타일셋(${prevMap.tilesetId} → ${nextMap.tilesetId})을 바꿀 수 없습니다.`,
    };
  }

  // 3. 영역 밖 타일·오버레이·그림자·스택·지형 높이 변경 차단.
  let outsideCells = 0;
  const cellSamples: string[] = [];
  const collect = (found: { readonly count: number; readonly sample: readonly string[] }) => {
    outsideCells += found.count;
    for (const coord of found.sample) {
      if (cellSamples.length < 4 && !cellSamples.includes(coord)) cellSamples.push(coord);
    }
  };
  for (const field of GRID_FIELDS) {
    const defaultValue = field === "shadowBits" ? 0 : -1;
    collect(outsideGridSamples(prevMap[field], nextMap[field], prevMap.width, prevMap.height, region, defaultValue));
  }
  for (const field of STACK_FIELDS) {
    collect(outsideStackSamples(prevMap[field], nextMap[field], prevMap.width, region));
  }
  if (prevMap.relief !== nextMap.relief) {
    if (prevMap.relief?.levels !== nextMap.relief?.levels) {
      collect(outsideGridSamples(prevMap.relief?.levels, nextMap.relief?.levels, prevMap.width, prevMap.height, region, 0));
    }
    if (prevMap.relief?.ramps !== nextMap.relief?.ramps) {
      collect(outsideGridSamples(prevMap.relief?.ramps, nextMap.relief?.ramps, prevMap.width, prevMap.height, region, 0));
    }
  }
  if (outsideCells > 0) {
    return {
      ok: false,
      summary: `${toolName} 호출을 되돌렸습니다: 선택한 드래그 영역 ${rectText} 밖의 타일 ${outsideCells}칸${cellSamples.length ? ` (${cellSamples.join(", ")}${outsideCells > cellSamples.length ? " 외" : ""})` : ""}을 수정했습니다. x=${region.x}..${region.x + region.width - 1}, y=${region.y}..${region.y + region.height - 1} 범위 안에서만 작업하세요.`,
    };
  }

  // 4. 영역 밖 이벤트 추가·수정·삭제 차단.
  const badEvents = outsideEventChanges(prevMap, nextMap, region);
  if (badEvents.length > 0) {
    return {
      ok: false,
      summary: `${toolName} 호출을 되돌렸습니다: 선택한 드래그 영역 ${rectText} 밖의 이벤트를 변경했습니다(${badEvents.slice(0, 4).join(", ")}). 영역 안에서만 이벤트를 배치·수정하세요.`,
    };
  }

  return null;
}
