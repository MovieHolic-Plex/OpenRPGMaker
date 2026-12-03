import { MAP_CHARACTER_SCALE_MIN } from "@/project/characterScale";
import { worldMapDefaultBgm } from "@/assets/worldmapBgmAssets";
import { patchSunlight } from "@/project/sunlight";
import { CINEMATIC_COMBO_PRESETS, patchPostFx, resolveComboLighting, type CinematicComboId } from "@/project/postFx";
import { normalizeAtmosphereEffects } from "@/project/atmosphere";
import { normalizeMapClimate, type MapClimate } from "@/project/mapClimate";
import { DEFAULT_TERRAIN_GAMEPLAY, normalizeTerrainDesign } from "@/project/terrainDesign";
// editor/actions.ts
// 에디터에서 Project를 갱신하는 모든 액션. store.update(mutator) 경유.
// v2: 3레이어(lower/upper/event) + tileset.passability 기반.
// EditScene/패널은 이 액션들만 호출 — 직접 Project를 쓰지 않는다(단일 진실 원천).
// 스펙 docs/specs/2026-06-18-oprn-overhaul-design.md §3.

import { canEditMap, mapEditLockNotice } from "@/editor/mapEditLocks";
import { recordMapEditIfChanged, recordProjectSnapshot } from "@/editor/mapEditHistory";
import { switchVariableReferenceMessage } from "@/editor/databaseReferences";
import { editorState } from "@/editor/editorState";
import type { DeleteResult } from "@/editor/databaseActions";
import { store } from "@/project/store";
import { canWriteTeamProject, TEAM_READ_ONLY_WRITE_MESSAGE } from "@/project/teamAccess";
import { createBlankMap, TILE } from "@/project/defaults";
import { defaultOutdoorTilesetId } from "@/project/defaults/outdoorTileset";
import { genId } from "@/util/id";
import { toast } from "@/util/toast";
import { cloneGameMap } from "@/project/mapClone";
import { clampLocationsToMapSize } from "@/project/mapNamedLocations";
import { clampMapSize, EASYRPG_INTERIOR_FLOOR_TILE, EASYRPG_INTERIOR_TILESET_ID, INTERIOR_SHELL_FLOOR, INTERIOR_SHELL_WALL, INTERIOR_TILESET_ID, type MapCreateSpec } from "@/project/mapCreateSpec";
import { handInteriorStructure } from "@/editor/handInterior/builder";
import { exceedsMapDimensionLimit, mapSizeLimitMessage } from "@/project/mapSizeLimits";
import {
  appendToTree,
  canReparentMap,
  dissolveFolderKeepChildren,
  extractTreeNode,
  findParentMapId,
  findTreeNode,
  insertTreeNode,
  isMapTreeFolder,
  selectionRoots,
  siblingIndex,
} from "@/project/mapTree";
import { applyMapDeletions, planMapDeletion, planMapDeletions, type MapDeletionBatchOptions, type MapDeletionImpact } from "@/project/mapDeletion";
import { resizedTileStacks } from "@/project/mapOverlayTiles";
import { remapExtraLayers } from "@/project/mapLayers";
import { extendMapLower, refitExtendedMapEdges } from "@/project/mapGroundFill";
import { clampMapDoorsToMapSize } from "@/project/mapDoorKinds";
export {
  eraseTile,
  eraseTilesBulk,
  eraseVisibleTile,
  eraseVisibleTilesBulk,
  fillTile,
  paintTile,
  paintTilesBulk,
  toggleCollision,
  paintRelief,
} from "@/editor/tileActions";
export type { TileStrokeCell } from "@/editor/tileActions";
import type { EncounterTableEntry, FieldSpawnDef, GameMap, MapBackground, MapBgmSetting, MapBgsSetting, MapCloudShadowSetting, MapId, MapMinimapSetting, TilesetDef, TroopId } from "@/project/types";

// ── 맵 CRUD ──

/**
 * 지원 상한 최종 가드. 이 세 함수(addMap/addChildMap/resizeMap)가 사람 경로의 데이터 진입점이라
 * 여기서 막으면 어떤 패널·다이얼로그를 새로 붙여도 지원 밖 크기가 프로젝트에 들어오지 못한다.
 * 조용히 클램프하지 않는 이유: 요청한 크기와 다른 맵이 생기면 사용자는 왜 작아졌는지 모른다 —
 * 상한과 회복 수단을 말하고 아무것도 만들지 않는다(OPRN-OUT-018).
 */
function allowMapSize(width: number, height: number): boolean {
  if (!exceedsMapDimensionLimit(width, height)) return true;
  toast(mapSizeLimitMessage(), "error");
  return false;
}

/** 한 칸 번호로 채우거나(옛 칩셋) 칸마다 번호를 준다(손 도트 실내 방 껍데기). */
type MapFill = number | readonly number[];

function applyFill(tiles: number[], fill: MapFill): void {
  if (typeof fill === "number") tiles.fill(fill);
  else for (let i = 0; i < tiles.length && i < fill.length; i++) tiles[i] = fill[i]!;
}

export function addMap(name: string, width = 16, height = 16, tilesetId?: string, fillTile?: MapFill): MapId {
  if (!allowMapSize(width, height)) return "";
  let newId: MapId = "";
  store.update((p) => {
    const selectedTilesetId = tilesetId ?? defaultOutdoorTilesetId(p);
    const m = createBlankMap(name || "새 맵", width, height, selectedTilesetId, undefined, p.tilesets[selectedTilesetId]);
    if (fillTile !== undefined) applyFill(m.lowerTiles, fillTile);
    p.maps[m.id] = m;
    // mapTree에 루트 자식으로 추가.
    appendToTree(p.mapTree, m.id);
    newId = m.id;
  }, { scope: "project" });
  return newId;
}

type AddChildMapSize = {
  readonly height: number;
  readonly width: number;
};

export function addChildMap(parentId: MapId, name: string, size: AddChildMapSize = { width: 16, height: 16 }, tilesetId?: string, fillTile?: MapFill): MapId {
  if (!allowMapSize(size.width, size.height)) return "";
  let newId: MapId = "";
  store.update((p) => {
    const parent = findTreeNode(p.mapTree, parentId);
    if (!p.maps[parentId] && !parent) return;
    const selectedTilesetId = tilesetId ?? defaultOutdoorTilesetId(p);
    const m = createBlankMap(name || "새 맵", size.width, size.height, selectedTilesetId, undefined, p.tilesets[selectedTilesetId]);
    if (fillTile !== undefined) applyFill(m.lowerTiles, fillTile);
    p.maps[m.id] = m;
    appendToTree(p.mapTree, m.id, parentId);
    newId = m.id;
  }, { scope: "project" });
  return newId;
}

export function createMapFromSpec(spec: MapCreateSpec): MapId {
  const width = clampMapSize(spec.width, 20);
  const height = clampMapSize(spec.height, 15);
  const name = spec.name.trim() || "새 맵";
  const fillTile = interiorFill(spec.tilesetId, width, height);
  if (spec.parentId) return addChildMap(spec.parentId, name, { width, height }, spec.tilesetId, fillTile);
  return addMap(name, width, height, spec.tilesetId, fillTile);
}

/**
 * 실내 칩셋으로 만드는 새 맵의 1층. 손 도트 v5 는 바닥 한 칸으로 채우면 벽·천장이 없는 판이 되므로
 * 사방 테두리를 벽으로 둔 방 평면을 build_hand_interior_room 과 같은 구조 규칙(handInteriorStructure)으로 깐다.
 */
function interiorFill(tilesetId: string, width: number, height: number): MapFill | undefined {
  if (tilesetId === EASYRPG_INTERIOR_TILESET_ID) return EASYRPG_INTERIOR_FLOOR_TILE;
  if (tilesetId !== INTERIOR_TILESET_ID || width < 3 || height < 5) return undefined;
  // 맨 아래 줄 가운데 한 칸은 출입구 — build_hand_interior_room 과 같은 약속이라 문 이벤트를 바로 달 수 있다.
  const wall = "#".repeat(width);
  const door = Math.floor(width / 2);
  const plan = [wall, ...Array.from({ length: height - 2 }, () => `#${".".repeat(width - 2)}#`), `${"#".repeat(door)}.${"#".repeat(width - door - 1)}`];
  return handInteriorStructure({ plan, floor: INTERIOR_SHELL_FLOOR, wall: INTERIOR_SHELL_WALL }).lower;
}

export function addMapFolder(parentId: MapId | "", name = "새 분류"): MapId {
  const id = genId("folder");
  store.update((p) => {
    const node = { mapId: id, kind: "folder" as const, name: name.trim() || "새 분류", children: [] };
    if (!insertTreeNode(p.mapTree, node, parentId || "", undefined)) {
      insertTreeNode(p.mapTree, node, "", undefined);
    }
  }, { scope: "project" });
  return id;
}

export function dissolveMapFolder(folderId: MapId): void {
  store.update((p) => {
    dissolveFolderKeepChildren(p.mapTree, folderId);
  }, { scope: "project" });
}

export function duplicateMap(mapId: MapId): MapId {
  let newId: MapId = "";
  store.update((p) => {
    const source = p.maps[mapId];
    if (!source) return;
    const copy = cloneGameMap(source, {
      newId: genId("map"),
      newName: `${source.name} 복사`,
      nextEventId: () => genId("ev"),
    });
    p.maps[copy.id] = copy;
    const parentId = findParentMapId(p.mapTree, mapId);
    const insertParent = parentId ?? "";
    const after = siblingIndex(p.mapTree, mapId);
    const at = after >= 0 ? after + 1 : undefined;
    if (!insertTreeNode(p.mapTree, { mapId: copy.id, children: [] }, insertParent, at)) {
      appendToTree(p.mapTree, copy.id);
    }
    newId = copy.id;
  }, { scope: "project" });
  return newId;
}

export type DeleteMapResult =
  | { readonly ok: true; readonly impact: MapDeletionImpact }
  | { readonly ok: false; readonly message: string };

// 맵 삭제(무결성 가드 — 도그푸딩 결함 ①).
// startMapId/mapTree 루트는 안전 재배선하고, 연결/이벤트 참조를 함께 정리한다.
// 삭제 결과가 재로드(shape) 검증을 통과하지 못하면 커밋하지 않는다(벽돌 원천 차단).
export function deleteMap(mapId: MapId): DeleteMapResult {
  const plan = planMapDeletion(store.getCurrent(), mapId);
  if (!plan.ok) {
    toast(plan.block.message, "error");
    return { ok: false, message: plan.block.message };
  }
  // 확인창이 "삭제 후 Ctrl+Z로 되돌릴 수 있습니다"(mapDeleteConfirm.ts:31)를 인쇄한다 —
  // 약속을 참으로 만들려면 삭제 직전 상태를 되돌리기 스택에 남겨야 한다.
  recordProjectSnapshot(`맵 삭제: ${plan.impact.mapName}`);
  store.update((p) => applyMapDeletions(p, [mapId]), { scope: "project" });
  return { ok: true, impact: plan.impact };
}

export function deleteMapsInOrder(mapIds: readonly MapId[], options?: MapDeletionBatchOptions): DeleteMapResult {
  const project = store.getCurrent();
  const remaining = mapIds.filter((mapId) => project.maps[mapId]);
  if (remaining.length === 0) return { ok: false, message: "맵을 찾을 수 없습니다." };
  // 마지막 한 장은 남긴다 — 삭제될 것이 없으면 스냅샷도 남기지 않는다.
  if (Object.keys(project.maps).length <= 1) {
    return { ok: false, message: "맵을 삭제할 수 없습니다." };
  }
  // 검증에 실패하면 적용하지 않는다. 미리보기와 재로드 검증은 묶음당 한 번이다.
  const plan = planMapDeletions(project, remaining, options);
  if (!plan.ok) return { ok: false, message: plan.block.message };
  // 재귀 삭제 문구의 "한 번의 실행 취소로"(mapDeleteConfirm.ts:39) — 묶음당 스냅샷 1건.
  const [firstTargetId] = remaining;
  recordProjectSnapshot(remaining.length === 1 && firstTargetId
    ? `맵 삭제: ${store.getCurrent().maps[firstTargetId]?.name ?? firstTargetId}`
    : `맵 ${remaining.length}개 삭제`);
  store.update((p) => {
    applyMapDeletions(p, remaining, options);
  }, { scope: "project" });
  return { ok: true, impact: plan.impact };
}

export function renameMap(mapId: MapId, name: string): void {
  const project = store.getCurrent();
  const folder = findTreeNode(project.mapTree, mapId);
  if (folder && isMapTreeFolder(folder)) {
    store.update((p) => {
      const node = findTreeNode(p.mapTree, mapId);
      if (node && isMapTreeFolder(node)) node.name = name;
    }, { scope: "project" });
    return;
  }
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const m = p.maps[mapId];
    if (m) m.name = name;
  }, { scope: "map", mapId });
}

export type ResizeMapOptions = {
  /**
   * 호출자가 이미 이 크기 변경을 포함한 되돌리기 한 단계를 남겼으면 false.
   * 테두리 드래그는 드래그 시작 스냅샷 하나로 밀기·크기 변경을 묶으므로, 여기서 다시 남기면
   * Ctrl+Z 가 드래그 절반만 되돌린다.
   */
  readonly recordHistory?: boolean;
};

export function resizeMap(mapId: MapId, width: number, height: number, options?: ResizeMapOptions): void {
  if (!allowMapMutation(mapId)) return;
  if (!allowMapSize(width, height)) return;
  const beforeProject = store.getCurrent();
  const beforeMap = beforeProject.maps[mapId];
  if (!beforeMap || (beforeMap.width === width && beforeMap.height === height)) return;
  const apply = (): void => {
    applyResizeMap(mapId, width, height);
  };
  if (options?.recordHistory === false) {
    apply();
    return;
  }
  // 축소는 범위 밖 타일·레이어를 버리고 밖 이벤트를 안쪽으로 옮긴다. 그 전 맵을 남기지 않으면
  // Ctrl+Z 가 「되돌릴 작업이 없습니다」가 되고 잘린 칸은 되살릴 수 없다.
  const label = `맵 크기 ${beforeMap.width}×${beforeMap.height} → ${width}×${height}`;
  const nextStartX = Math.min(beforeProject.startPos.x, width - 1);
  const nextStartY = Math.min(beforeProject.startPos.y, height - 1);
  const startMoves = beforeProject.startMapId === mapId
    && (nextStartX !== beforeProject.startPos.x || nextStartY !== beforeProject.startPos.y);
  if (startMoves) {
    // 시작 좌표는 맵이 아니라 프로젝트에 있다. 맵 스냅샷만 되돌리면 크기는 돌아오고 시작점은 잘린 채로 남는다.
    recordProjectSnapshot(label, mapId);
    apply();
    return;
  }
  recordMapEditIfChanged(mapId, apply, { label });
}

function applyResizeMap(mapId: MapId, width: number, height: number): void {
  store.update((p) => {
    const m = p.maps[mapId];
    if (!m) return;
    const oldUpper = m.upperTiles;
    const oldLowerStacks = m.lowerTileStacks;
    const oldUpperStacks = m.upperTileStacks;
    const oldW = m.width;
    const oldH = m.height;
    // 새로 생기는 아래층은 이어지는 바탕만 채운다. 출입구 틈·천장 테두리는 복제하지 않는다. 위층은 비운다.
    const newLower = extendMapLower(m, p.tilesets, width, height);
    const newUpper = new Array<number>(width * height).fill(TILE.EMPTY);
    const minW = Math.min(oldW, width);
    const minH = Math.min(m.height, height);
    for (let y = 0; y < minH; y++) {
      for (let x = 0; x < minW; x++) {
        newUpper[y * width + x] = oldUpper[y * oldW + x];
      }
    }
    remapExtraLayers(m, width, height, (target) => {
      const tx = target % width;
      const ty = Math.floor(target / width);
      return tx < minW && ty < minH ? ty * oldW + tx : -1;
    });
    m.width = width;
    m.height = height;
    m.lowerTiles = newLower;
    m.upperTiles = newUpper;
    const nextLowerStacks = resizedTileStacks(oldLowerStacks, oldW, oldH, width, height);
    const nextUpperStacks = resizedTileStacks(oldUpperStacks, oldW, oldH, width, height);
    if (nextLowerStacks) m.lowerTileStacks = nextLowerStacks;
    else delete m.lowerTileStacks;
    if (nextUpperStacks) m.upperTileStacks = nextUpperStacks;
    else delete m.upperTileStacks;
    for (const ev of m.events) {
      ev.x = Math.max(0, Math.min(width - 1, ev.x));
      ev.y = Math.max(0, Math.min(height - 1, ev.y));
    }
    if (p.startMapId === mapId) {
      p.startPos.x = Math.min(p.startPos.x, width - 1);
      p.startPos.y = Math.min(p.startPos.y, height - 1);
    }
    // 출입 이벤트는 키울 때 좌표를 옮기지 않는다(위에서 clamp 는 줄일 때만 안쪽으로 붙인다).
    // 새 칸과 맞닿은 천장·지형 오토타일만 이웃에 맞게 다시 고른다.
    refitExtendedMapEdges(m, p.tilesets, 0, 0, oldW, oldH);
    // 명명 로케이션은 새 크기 안으로 자르고 **지우지 않는다** — 이벤트 조건·인카운터 참조가
    // 조용히 끊기면 안 된다. 완전히 밖으로 나간 것은 경계 1×1 로 남고 lint 가 알린다.
    clampLocationsToMapSize(m, width, height);
    clampMapDoorsToMapSize(m, width, height);
  }, { scope: "map", mapId });
}

export function setStartMap(mapId: MapId): void {
  store.update((p) => {
    if (p.maps[mapId]) p.startMapId = mapId;
  }, { scope: "project" });
}

export function setStartPos(x: number, y: number): void {
  store.update((p) => {
    p.startPos = { x, y };
  }, { scope: "map", mapId: store.getCurrent().startMapId });
}

// 맵의 타일셋 변경(chipset 분리).
/**
 * 칩셋 바꾸기는 맵 기록 한 단계다(F1). 기록 없이 바꾸면 다음 Ctrl+Z 가 바로 앞 지형 획의 시작 상태(옛 칩셋)를
 * 복원해, 칩셋과 함께 그 획까지 지웠다.
 */
export function setMapTileset(mapId: MapId, tilesetId: TilesetDef["id"]): void {
  if (!allowMapMutation(mapId)) return;
  const label = `칩셋 변경 · ${store.getCurrent().tilesets[tilesetId]?.name ?? tilesetId}`;
  recordMapEditIfChanged(mapId, () => store.update((p) => {
    const m = p.maps[mapId];
    const tileset = p.tilesets[tilesetId];
    if (m && tileset) {
      m.tilesetId = tilesetId;
      m.tileSize = tileset.tileSize;
      const state = editorState.get();
      if (state.currentMapId === mapId && state.selectedTile >= tileset.count) {
        editorState.set({ activePaletteStamp: null, selectedTile: 0 });
      }
    }
  }, { scope: "map", mapId }), { label });
}

export function setMapEncounterTable(mapId: MapId, entries: EncounterTableEntry[]): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (entries.length > 0) map.encounterTable = structuredClone(entries);
    else delete map.encounterTable;
  }, { scope: "map", mapId });
}

// 랜덤 인카운트율(스텝당 가중치). 0이면 발생하지 않는다.
export function setMapEncounterRate(mapId: MapId, rate: number): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    const normalized = Math.max(0, Math.min(100, Math.trunc(rate)));
    if (normalized > 0) map.encounterRate = normalized;
    else delete map.encounterRate;
  }, { scope: "map", mapId });
}

// 인카운터 테이블이 없을 때 균등 선택되는 트룹 목록.
export function setMapTroopIds(mapId: MapId, troopIds: TroopId[]): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (troopIds.length > 0) map.troopIds = [...troopIds];
    else delete map.troopIds;
  }, { scope: "map", mapId });
}

export function setMapFieldSpawns(mapId: MapId, spawns: FieldSpawnDef[]): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (spawns.length > 0) map.fieldSpawns = structuredClone(spawns);
    else delete map.fieldSpawns;
  }, { scope: "map", mapId });
}

// ── RM2003 스타일 맵 속성 ──

export function setMapBackground(mapId: MapId, bg: MapBackground | null): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (bg) map.background = { ...bg };
    else delete map.background;
  }, { scope: "map", mapId });
}

export function setMapBgm(mapId: MapId, bgm: MapBgmSetting | null): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (bgm) map.bgm = { ...bgm };
    else delete map.bgm;
  }, { scope: "map", mapId });
}

/** 맵 환경음(BGS). null = 설정 없음(앞 환경음을 이어 간다). */
export function setMapBgs(mapId: MapId, bgs: MapBgsSetting | null): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (bgs) map.bgs = { ...bgs };
    else delete map.bgs;
  }, { scope: "map", mapId });
}

export function setMapBattleBackground(mapId: MapId, resourceId: string | null): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (resourceId) map.battleBackground = resourceId;
    else delete map.battleBackground;
  }, { scope: "map", mapId });
}

/** 이 맵에서 열리는 일반 전투의 곡. null = 프로젝트 전투곡. */
export function setMapBattleBgm(mapId: MapId, resourceId: string | null): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (resourceId) map.battleBgmResourceId = resourceId;
    else delete map.battleBgmResourceId;
  }, { scope: "map", mapId });
}

export function setMapFlags(mapId: MapId, flags: { disableSave?: boolean; disableTeleport?: boolean; disableEscape?: boolean }): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (flags.disableSave) map.disableSave = true; else delete map.disableSave;
    if (flags.disableTeleport) map.disableTeleport = true; else delete map.disableTeleport;
    if (flags.disableEscape) map.disableEscape = true; else delete map.disableEscape;
  }, { scope: "map", mapId });
}

/** 이 맵의 걷는 캐릭터 크기 배율(0.25~1). undefined 나 1 이면 지워서 기본 크기로 돌아간다. */
export function setMapCharacterScale(mapId: MapId, scale: number | undefined): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (scale === undefined || !Number.isFinite(scale) || scale >= 1) delete map.characterScale;
    else map.characterScale = Math.max(MAP_CHARACTER_SCALE_MIN, scale);
  }, { scope: "map", mapId });
}

/** 맵 성격을 고른다. undefined 면 지워서 자동 추정으로 돌아간다. */
export function setMapRole(mapId: MapId, role: import("@/project/types").MapRoleKind | undefined): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (role) map.mapRole = role; else delete map.mapRole;
    if (role === "world" && !map.bgm) map.bgm = worldMapDefaultBgm();
  }, { scope: "map", mapId });
}

/** 맵 기획 메모(처음 의도·시대 분위기)를 저장한다. 빈 문자열/undefined 면 지운다. */
export function setMapNote(mapId: MapId, note: string | undefined): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    const cleaned = typeof note === "string" ? note.trim().slice(0, 240) : "";
    if (cleaned) map.note = cleaned; else delete map.note;
  }, { scope: "map", mapId });
}

/** 옆보기(횡스크롤) 설정. enabled=false 면 네 필드를 모두 지워 탑다운으로 돌아간다. */
export function setMapSideView(
  mapId: MapId,
  patch: { enabled?: boolean; jumpTiles?: number; fallTiles?: number; fallDamage?: number },
): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (patch.enabled === false) {
      delete map.sideView;
      delete map.sideViewJumpTiles;
      delete map.sideViewFallTiles;
      delete map.sideViewFallDamage;
      return;
    }
    if (patch.enabled === true) map.sideView = true;
    const whole = (value: number | undefined): number | undefined =>
      value === undefined || !Number.isFinite(value) ? undefined : Math.max(0, Math.trunc(value));
    if ("jumpTiles" in patch) { const v = whole(patch.jumpTiles); if (v === undefined) delete map.sideViewJumpTiles; else map.sideViewJumpTiles = v; }
    if ("fallTiles" in patch) { const v = whole(patch.fallTiles); if (v === undefined) delete map.sideViewFallTiles; else map.sideViewFallTiles = v; }
    if ("fallDamage" in patch) { const v = whole(patch.fallDamage); if (v === undefined) delete map.sideViewFallDamage; else map.sideViewFallDamage = v; }
  }, { scope: "map", mapId });
}

export function setMapLoop(mapId: MapId, loop: import("@/project/mapLoop").MapLoop | undefined): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (loop) map.loop = loop; else delete map.loop;
  }, { scope: "map", mapId });
}

export function setMapFieldCommandPreset(mapId: MapId, preset: import("@/project/types").FieldCommandMapMode | undefined): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (preset) map.fieldCommandPreset = preset;
    else delete map.fieldCommandPreset;
  }, { scope: "map", mapId });
}

export function setMapMinimap(mapId: MapId, patch: Partial<MapMinimapSetting> | null): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (patch === null) {
      delete map.minimap;
      return;
    }
    const next: MapMinimapSetting = {
      enabled: patch.enabled ?? map.minimap?.enabled ?? false,
      ...(patch.corner !== undefined ? { corner: patch.corner } : map.minimap?.corner !== undefined ? { corner: map.minimap.corner } : {}),
      ...(patch.scale !== undefined ? { scale: patch.scale } : map.minimap?.scale !== undefined ? { scale: map.minimap.scale } : {}),
      ...(patch.showEvents !== undefined ? { showEvents: patch.showEvents } : map.minimap?.showEvents !== undefined ? { showEvents: map.minimap.showEvents } : {}),
      ...(patch.fogOfWar !== undefined ? { fogOfWar: patch.fogOfWar } : map.minimap?.fogOfWar !== undefined ? { fogOfWar: map.minimap.fogOfWar } : {}),
    };
    const hasExtra = next.corner !== undefined || next.scale !== undefined || next.showEvents !== undefined || next.fogOfWar !== undefined;
    if (!next.enabled && !hasExtra) {
      delete map.minimap;
    } else {
      map.minimap = next;
    }
  }, { scope: "map", mapId });
}

export function setMapClimate(mapId: MapId, climate: MapClimate | undefined): void {
  if (!allowMapMutation(mapId)) return;
  store.update((project) => {
    const map = project.maps[mapId];
    if (!map) return;
    const normalized = normalizeMapClimate(climate);
    if (normalized) map.climate = normalized;
    else delete map.climate;
  }, { scope: "map", mapId });
}

export function setMapAtmosphereEffects(mapId: MapId, effects: unknown): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    const normalized = normalizeAtmosphereEffects(effects);
    if (normalized.length) map.atmosphereEffects = normalized;
    else delete map.atmosphereEffects;
  }, { scope: "map", mapId });
}

export function setMapCloudShadows(mapId: MapId, patch: Partial<MapCloudShadowSetting> | null): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (patch === null) {
      delete map.cloudShadows;
      return;
    }
    const current = map.cloudShadows;
    const next: MapCloudShadowSetting = {
      enabled: patch.enabled ?? current?.enabled ?? false,
      ...(patch.amount !== undefined ? { amount: patch.amount } : current?.amount !== undefined ? { amount: current.amount } : {}),
      ...(patch.opacity !== undefined ? { opacity: patch.opacity } : current?.opacity !== undefined ? { opacity: current.opacity } : {}),
      ...(patch.speed !== undefined ? { speed: patch.speed } : current?.speed !== undefined ? { speed: current.speed } : {}),
      ...(patch.angleDeg !== undefined ? { angleDeg: patch.angleDeg } : current?.angleDeg !== undefined ? { angleDeg: current.angleDeg } : {}),
      ...(patch.scale !== undefined ? { scale: patch.scale } : current?.scale !== undefined ? { scale: current.scale } : {}),
    };
    const hasExtra = next.amount !== undefined || next.opacity !== undefined || next.speed !== undefined || next.angleDeg !== undefined || next.scale !== undefined;
    if (!next.enabled && !hasExtra) {
      delete map.cloudShadows;
    } else {
      map.cloudShadows = next;
    }
  }, { scope: "map", mapId });
}

/** 맵 위 탈것 노선(차 흐름·버스·노면전차·전철·지하철)을 통째로 바꾼다. null 또는 빈 노선이면 지운다. */
export function setMapTransit(mapId: MapId, transit: import("@/project/mapTransit").MapTransit | null): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (!transit || transit.routes.length === 0) delete map.transit;
    else map.transit = structuredClone(transit);
  }, { scope: "map", mapId });
}

export function setMapSunlight(mapId: MapId, patch: Partial<import("@/project/sunlight").MapSunlight> | null): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (patch === null) delete map.sunlight;
    else map.sunlight = patchSunlight(map.sunlight, patch);
  }, { scope: "map", mapId, label: "태양과 지형 그림자" });
}

export function setMapPostFx(mapId: MapId, patch: Partial<import("@/project/postFx").MapPostFx> | null): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    if (patch === null || patch.preset === "none") delete map.postFx;
    else map.postFx = patchPostFx(map.postFx, patch);
  }, { scope: "map", mapId, label: "HD-2D 필름 후처리" });
}

export interface ApplyCinematicComboOptions {
  /** 콤보 끄기처럼 「이 콤보가 켠 것만」 걷을 때 — 따로 켠 구름 그림자는 남긴다. */
  readonly preserveCloudShadows?: boolean;
}

/**
 * 콤보 하나를 맵에 입힌다(store.update 안에서 부른다). 직접 둔 광원과 고정이 아닌 기후
 * (inherit·indoor)는 어떤 콤보에서도 지우지 않는다 — 실내 맵의 indoor 기후를 지우면 바깥 날씨가 샌다.
 */
function applyComboToMap(map: GameMap, comboId: CinematicComboId, options: ApplyCinematicComboOptions = {}): void {
  const combo = CINEMATIC_COMBO_PRESETS[comboId];
  if (combo.postFx === null) delete map.postFx;
  else map.postFx = patchPostFx(undefined, combo.postFx);

  if (combo.sunlight === null) delete map.sunlight;
  else if (combo.sunlight) map.sunlight = patchSunlight(map.sunlight, combo.sunlight);

  const normalizedAtmo = normalizeAtmosphereEffects(combo.atmosphereEffects);
  if (normalizedAtmo.length === 0) delete map.atmosphereEffects;
  else map.atmosphereEffects = normalizedAtmo;

  const lighting = resolveComboLighting(map.defaultLighting, combo.lighting);
  if (lighting) map.defaultLighting = lighting;
  else delete map.defaultLighting;

  if (combo.weather && combo.weather.kind !== "none") {
    map.climate = normalizeMapClimate({
      mode: "fixed",
      weather: combo.weather.kind,
      intensity: combo.weather.intensity,
    });
  } else if (map.climate?.mode === "fixed") {
    delete map.climate;
  }

  if (comboId === "classic-clean" && !options.preserveCloudShadows) delete map.cloudShadows;
}

export function applyCinematicCombo(mapId: MapId, comboId: CinematicComboId, options: ApplyCinematicComboOptions = {}): void {
  if (!allowMapMutation(mapId)) return;
  const combo = CINEMATIC_COMBO_PRESETS[comboId];
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    applyComboToMap(map, comboId, options);
  }, { scope: "map", mapId, label: `시네마틱 콤보: ${combo.label}` });
}

/** 분위기 「초기화」 — 콤보 원본 복원과 시야 차단 끄기를 한 번의 되돌리기 단위로 묶는다. */
export function resetMapMood(mapId: MapId): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    applyComboToMap(map, "classic-clean");
    if (map.terrainDesign?.gameplay?.visionBlocking) {
      const next = normalizeTerrainDesign(
        { ...map.terrainDesign, gameplay: { ...map.terrainDesign.gameplay, visionBlocking: false } },
        map.width * map.height,
      );
      if (next) map.terrainDesign = next;
      else delete map.terrainDesign;
    }
  }, { scope: "map", mapId, label: "분위기 초기화" });
}

export function setMapVisionBlocking(mapId: MapId, visionBlocking: boolean): void {
  if (!allowMapMutation(mapId)) return;
  store.update((p) => {
    const map = p.maps[mapId];
    if (!map) return;
    const prevGameplay = map.terrainDesign?.gameplay ?? DEFAULT_TERRAIN_GAMEPLAY;
    const next = normalizeTerrainDesign(
      {
        ...(map.terrainDesign ?? {}),
        gameplay: { ...prevGameplay, visionBlocking },
      },
      map.width * map.height,
    );
    if (next) map.terrainDesign = next;
    else delete map.terrainDesign;
  }, { scope: "map", mapId, label: "시야 차단(전장의 안개)" });
}

function allowMapMutation(mapId: MapId): boolean {
  if (canEditMap(mapId)) return true;
  toast(mapEditLockNotice(mapId), "error");
  return false;
}

// ── Map Tree 조작 ──
export function moveMapInTree(mapId: MapId, newParentId: MapId | "", index?: number): void {
  moveMapsInTree([mapId], newParentId, index);
}

export function moveMapsInTree(mapIds: readonly MapId[], newParentId: MapId | "", index?: number): void {
  store.update((p) => {
    const roots = selectionRoots(p.mapTree, mapIds);
    let at = index;
    for (const mapId of roots) {
      if (!canReparentMap(p.mapTree, mapId, newParentId)) continue;
      const currentParent = findParentMapId(p.mapTree, mapId);
      const currentIndex = siblingIndex(p.mapTree, mapId);
      const extracted = extractTreeNode(p.mapTree, mapId);
      if (!extracted) continue;
      const sameParent =
        (newParentId === "" && (currentParent === p.mapTree.mapId || currentParent === null)) ||
        currentParent === newParentId ||
        (newParentId === p.mapTree.mapId && currentParent === p.mapTree.mapId);
      let insertAt = at;
      if (insertAt !== undefined && sameParent && currentIndex >= 0 && currentIndex < insertAt) insertAt -= 1;
      if (!insertTreeNode(p.mapTree, extracted, newParentId, insertAt)) {
        insertTreeNode(p.mapTree, extracted, currentParent === p.mapTree.mapId ? "" : currentParent ?? "", currentIndex);
      } else if (at !== undefined) {
        at = insertAt === undefined ? at : insertAt + 1;
      }
    }
  }, { scope: "project" });
}

// ── Database: Switches/Variables/Common Events CRUD ──
export function addSwitch(name: string): string {
  recordProjectSnapshot();
  const reusableId = store.getCurrent().switches.find((record) =>
    record.name.trim().length === 0 && !switchVariableReferenceMessage("switch", record.id)
  )?.id;
  let id = "";
  store.update((p) => {
    const empty = reusableId ? p.switches.find((record) => record.id === reusableId) : undefined;
    if (empty) {
      empty.name = name || "새 스위치";
      id = empty.id;
      return;
    }
    id = nextNumberedId("sw", p.switches);
    p.switches.push({ id, name: name || "새 스위치" });
  }, { scope: "database", collection: "switches" });
  return id;
}
export function renameSwitch(id: string, name: string): void {
  recordProjectSnapshot();
  store.update((p) => {
    const s = p.switches.find((x) => x.id === id);
    if (s) s.name = name;
  }, { scope: "database", collection: "switches" });
}
export function deleteSwitch(id: string): DeleteResult {
  if (!canWriteTeamProject()) return { ok: false, message: TEAM_READ_ONLY_WRITE_MESSAGE };
  const message = switchVariableReferenceMessage("switch", id);
  if (message) return { ok: false, message };
  recordProjectSnapshot();
  // 칸을 빼면 뒤 번호가 한 칸씩 당겨지고, 정규화(ensureSwitchVariableSlots)가 남은 세션 값을 보고
  // 같은 id 를 이름 없이 맨 끝에 다시 붙였다. 번호는 그대로 두고 이름과 값만 비운 빈 칸으로 만든다
  // — addSwitch 가 이름 없는 칸을 먼저 재사용한다.
  store.update((p) => {
    const record = p.switches.find((s) => s.id === id);
    if (record) record.name = "";
    p.session.switches[id] = false;
  }, { scope: "database", collection: "switches" });
  return { ok: true };
}

export function addVariable(name: string): string {
  recordProjectSnapshot();
  const reusableId = store.getCurrent().variables.find((record) =>
    record.name.trim().length === 0 && !switchVariableReferenceMessage("variable", record.id)
  )?.id;
  let id = "";
  store.update((p) => {
    const empty = reusableId ? p.variables.find((record) => record.id === reusableId) : undefined;
    if (empty) {
      empty.name = name || "새 변수";
      id = empty.id;
      return;
    }
    id = nextNumberedId("var", p.variables);
    p.variables.push({ id, name: name || "새 변수" });
  }, { scope: "database", collection: "variables" });
  return id;
}
export function renameVariable(id: string, name: string): void {
  recordProjectSnapshot();
  store.update((p) => {
    const v = p.variables.find((x) => x.id === id);
    if (v) v.name = name;
  }, { scope: "database", collection: "variables" });
}
export function deleteVariable(id: string): DeleteResult {
  if (!canWriteTeamProject()) return { ok: false, message: TEAM_READ_ONLY_WRITE_MESSAGE };
  const message = switchVariableReferenceMessage("variable", id);
  if (message) return { ok: false, message };
  recordProjectSnapshot();
  // deleteSwitch 와 같은 이유로 칸을 빼지 않고 비운다.
  store.update((p) => {
    const record = p.variables.find((v) => v.id === id);
    if (record) record.name = "";
    p.session.variables[id] = 0;
  }, { scope: "database", collection: "variables" });
  return { ok: true };
}

function nextNumberedId(prefix: "sw" | "var", records: readonly { readonly id: string }[]): string {
  const existingIds = new Set(records.map((record) => record.id));
  for (let index = 1; index < records.length + 10000; index += 1) {
    const id = `${prefix}_${String(index).padStart(4, "0")}`;
    if (!existingIds.has(id)) return id;
  }
  return genId(prefix);
}
