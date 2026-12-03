import type { GameEvent, GameMap, MapId, Project } from "@/project/types";
import { eventWithoutDraft, mapWithCommittedEvents, projectWithoutEventDrafts, projectViewWithoutEventDrafts } from "@/project/eventDrafts";
import { hasEventDraftVaultEntries } from "@/project/eventDraftVault";
import { hasChangedWorkingEventDraft, store, type ProjectChangeAnnotation, type ProjectChangeCell, type WorkingEventAdoption } from "@/project/store";
import { canWriteTeamProject } from "@/project/teamAccess";
import { cloneProjectSharingSharedDictionaries, isStoreOwnedEntry } from "@/project/projectClone";
import { shareContentDigests } from "@/project/persistence/core/contentDigest";
import { cloneTilesetDictionaryPreservingLazy, copyTilesetDictionaryPreservingLazy } from "@/project/defaults/lazyDefaultTilesets";
import { jsonEqual } from "@/util/structuralJson";
import { reliefChangedCells, type ReliefChangeCell } from "@/project/relief/changes";
import { applyProjectDocumentPatch, type ProjectDocumentPatch } from "@/project/persistence/core/projectPatch";

const MAX_HISTORY = 50;
const LARGE_HISTORY_LIMIT = 25;
export const MAP_EDIT_HISTORY_EVENT = "oprn:map-edit-history-change";

/**
 * 프로젝트 스냅샷 — 타일셋·업로드 자산 사전은 **객체째 공유**하고 나머지만 복제한다.
 *
 * 왜(2026-09-28 실측, 새 프로젝트 149MB = 타일셋 82MB + 업로드 자산 66MB): 도구 묶음 적용마다 이 스냅샷이
 * 프로젝트 전체를 structuredClone 해서 1.3s 가 걸렸다. 스토어는 타일셋·자산 객체를 제자리에서 고치지 않는다
 * (store.update 는 cloneProjectForMutation 으로 읽은 타일셋만 복제하고, 도구는 createDraft 사본을 고친다) —
 * 그래서 스냅샷이 옛 객체를 붙들고 있으면 그것이 곧 옛 내용이다. 되돌리기(applySnapshotToProject)는 스냅샷을
 * 나머지만 다시 복제하고, 공유 항목은 스토어의 쓰기 시 복제 계약으로 보호한다.
 */
function projectSnapshotSharingTilesets(project: Project): Project {
  const { tilesets, assets, database, ...rest } = project;
  const shareBattleAnimations = Array.isArray(database?.battleAnimations) && isStoreOwnedEntry(database.battleAnimations);
  const databaseForClone = shareBattleAnimations ? { ...database, battleAnimations: [] } : database;
  const snapshot = projectWithoutEventDrafts({ ...rest, tilesets: {}, assets: { ...assets, uploaded: {} }, database: databaseForClone } as Project);
  if (shareBattleAnimations) snapshot.database.battleAnimations = database.battleAnimations;
  // 키 순서를 원본과 맞춘다(직렬화 바이트가 같아야 하는 dedup·디버그 소비자가 있다).
  const ordered: Record<string, unknown> = {};
  for (const key of Object.keys(project)) {
    ordered[key] = key === "tilesets"
      ? copyTilesetDictionaryPreservingLazy(tilesets)
      : key === "assets"
        ? { ...(snapshot.assets as object), uploaded: { ...assets.uploaded } }
        : (snapshot as unknown as Record<string, unknown>)[key];
  }
  const result = ordered as unknown as Project;
  shareContentDigests(project, result);
  return result;
}

type WorkingEvent = { readonly mapId: string; readonly eventId: string };

type ProjectSnapshot = {
  readonly workingEvents?: readonly WorkingEventAdoption[];
  readonly refreshCleanEventDrafts?: readonly WorkingEvent[];
  readonly kind: "project";
  readonly before: Project;
};

function copyWorkingEvent(events: GameEvent[], source: readonly GameEvent[], event: GameEvent): void {
  const index = events.findIndex(item => item.id === event.id);
  if (index >= 0) {
    events[index] = structuredClone(event);
    return;
  }
  let predecessor = -1;
  for (let i = source.indexOf(event) - 1; i >= 0 && predecessor < 0; i -= 1) {
    predecessor = events.findIndex(item => item.id === source[i].id);
  }
  events.splice(predecessor + 1, 0, structuredClone(event));
}

/** Most history entries own canonical data. An edit from an open event window also owns its working copy. */
function projectSnapshot(project: Project, workingEvents: readonly WorkingEvent[] = []): ProjectSnapshot {
  const before = projectSnapshotSharingTilesets(project);
  for (const { mapId, eventId } of workingEvents) {
    const source = project.maps[mapId]?.events;
    const event = source?.find(item => item.id === eventId);
    if (source && event?.draft) copyWorkingEvent(before.maps[mapId].events, source, event);
  }
  return { kind: "project", before };
}

function withWorkingEventExpectations(snapshot: ProjectSnapshot, workingEvents: readonly WorkingEvent[]): ProjectSnapshot {
  if (!workingEvents.length) return snapshot;
  const applied = store.getCurrent();
  return { ...snapshot, workingEvents: workingEvents.map(({ mapId, eventId }) => {
    const event = applied.maps[mapId]?.events.find(item => item.id === eventId);
    return { mapId, eventId, expectedBody: event ? eventWithoutDraft(event) : null };
  }) };
}

type MapSnapshot = {
  readonly kind: "map";
  readonly mapId: MapId;
  readonly before: GameMap;
  readonly beforeTilesets?: Project["tilesets"];
  readonly includeEventDrafts?: boolean;
};

type HistorySnapshot = ProjectSnapshot | MapSnapshot;

type HistoryEntry = {
  readonly snapshot: HistorySnapshot;
  readonly label: string;
  readonly mapId: string | null;
  readonly at: number;
};

export type MapEditHistoryRecordOptions =
  | { readonly kind?: "project" }
  | {
      readonly kind: "map";
      readonly mapId?: MapId;
      readonly includeTilesets?: boolean;
      /** Keep an event draft in the before-state so undo can restore it. */
      readonly includeEventDrafts?: boolean;
    };

export type MapEditHistoryEntry = {
  readonly index: number;
  readonly label: string;
  readonly mapId: string | null;
  readonly at: number;
  readonly current: boolean;
  /**
   * 이 항목을 고르면 몇 번의 작업을 지나가는가(가장 가까운 항목 = 1).
   *
   * 깊이는 **모델이** 센다. index 는 스택 좌표라 목록을 보는 쪽이 깊이를 다시 계산하려면
   * 스택 길이를 알아야 하고, 그러면 도구막대의 간이 메뉴·기록 창·단축키가 각자 다른 산수를
   * 갖게 된다("3단계"라고 써 놓고 2단계만 가는 종류의 불일치). 한 곳에서만 센다.
   */
  readonly steps: number;
};

let undoStack: HistoryEntry[] = [];
let redoStack: HistoryEntry[] = [];
let historyEventQueued = false;
let seq = 0;
// Unlike entry markers, this revision never resets or waits for a UI event.
let historyRevision = 0;

export function getMapEditHistoryRevision(): number {
  return historyRevision;
}
// 텍스트 입력처럼 커밋 단위로 1 스냅샷만 남기기 위한 병합 키.
// 같은 키가 연속으로 들어오면(같은 필드를 계속 타이핑) 스냅샷을 추가하지 않는다.
let lastCoalesceKey: string | null = null;

function sameAsHistoryTop(snapshot: HistorySnapshot): boolean {
  // 연속 중복 스냅샷 dedup: top 하나와만 값 비교한다. 전체 프로젝트를 문자열로 만들지 않고
  // 첫 차이에서 멈춘다 (false negative 는 dedup 미적용일 뿐 무해).
  const top = undoStack[undoStack.length - 1];
  return top !== undefined && jsonEqual(top.snapshot, snapshot);
}

function normalizedLabel(label: string | undefined): string {
  const trimmed = label?.trim();
  return trimmed ? trimmed : "편집";
}

function makeEntry(snapshot: HistorySnapshot, label: string | undefined, mapId: string | null | undefined): HistoryEntry {
  return {
    snapshot,
    label: normalizedLabel(label),
    mapId: mapId ?? null,
    at: seq++,
  };
}

function makeSnapshotFromCurrent(mapId: string | null | undefined, options?: MapEditHistoryRecordOptions): HistorySnapshot {
  const current = store.getCurrent();
  if (options?.kind === "map") {
    const snapshotMapId = options.mapId ?? mapId;
    const map = snapshotMapId ? current.maps[snapshotMapId] : undefined;
    if (map && snapshotMapId) {
      return {
        kind: "map",
        mapId: snapshotMapId,
        before: options.includeEventDrafts ? structuredClone(map) : mapWithCommittedEvents(map),
        ...(options.includeEventDrafts ? { includeEventDrafts: true } : {}),
        ...(options.includeTilesets ? { beforeTilesets: cloneTilesetDictionaryPreservingLazy(current.tilesets) } : {}),
      };
    }
  }
  return projectSnapshot(current);
}

function historyMapId(mapId: string | null | undefined, options?: MapEditHistoryRecordOptions): string | null | undefined {
  return options?.kind === "map" ? (options.mapId ?? mapId) : mapId;
}

function makeCurrentSnapshotForEntry(entry: HistoryEntry): HistorySnapshot | null {
  const current = store.getCurrent();
  if (entry.snapshot.kind === "map") {
    const map = current.maps[entry.snapshot.mapId];
    return map
      ? {
        kind: "map",
        mapId: entry.snapshot.mapId,
        before: entry.snapshot.includeEventDrafts ? structuredClone(map) : mapWithCommittedEvents(map),
        ...(entry.snapshot.includeEventDrafts ? { includeEventDrafts: true } : {}),
        ...(entry.snapshot.beforeTilesets ? { beforeTilesets: cloneTilesetDictionaryPreservingLazy(current.tilesets) } : {}),
      }
      : null;
  }
  return projectSnapshot(current);
}

/** 맵 스냅샷을 되돌리면 시작 좌표가 그 맵 밖으로 밀리는지. 그때만 반대 기록에 좌표를 담는다. */
function restoringStartMapWouldClamp(snapshot: HistorySnapshot): boolean {
  if (snapshot.kind !== "map" || snapshot.mapId !== store.getCurrent().startMapId) return false;
  const map = snapshot.before;
  if (map.width < 1 || map.height < 1) return false;
  const start = store.getCurrent().startPos;
  return start.x > map.width - 1 || start.y > map.height - 1;
}

/**
 * 크기만 되돌릴 때는 맵 스냅샷으로 충분하다. 그 복원이 시작 좌표를 안쪽으로 붙이게 되면
 * 붙이기 전 좌표는 맵 스냅샷에 없으므로, 반대 방향 기록만 프로젝트 스냅샷으로 남긴다.
 */
function inverseSnapshotForRestore(entry: HistoryEntry): HistorySnapshot | null {
  const current = makeCurrentSnapshotForEntry(entry);
  if (!current || current.kind !== "map" || !restoringStartMapWouldClamp(entry.snapshot)) return current;
  return projectSnapshot(store.getCurrent());
}

/**
 * 맵 스냅샷은 시작 좌표를 담지 않는다. 되돌린 뒤 시작 위치를 옮기고 다시 실행하면
 * 줄어든 시작 맵만 돌아오고 좌표는 그 맵 밖에 남을 수 있다. 저장본이 그 상태를 갖지 않게
 * 복원된 시작 맵의 안쪽 끝으로 붙인다. 프로젝트 스냅샷은 좌표까지 그 시점 그대로 되돌린다.
 */
function keepStartInsideRestoredMap(project: Project): void {
  const map = project.maps[project.startMapId];
  if (!map || map.width < 1 || map.height < 1) return;
  const x = Math.min(project.startPos.x, map.width - 1);
  const y = Math.min(project.startPos.y, map.height - 1);
  if (x === project.startPos.x && y === project.startPos.y) return;
  project.startPos = { x, y };
}

function applySnapshotToProject(base: Project, snapshot: HistorySnapshot): Project {
  // 타일셋·업로드 항목은 store의 쓰기 시 복제 계약을 따른다. 매 undo/redo마다
  // 전체 사전을 깊게 복제하면 기본 프로젝트에서도 Chromium 탭이 죽는다.
  if (snapshot.kind === "project") return cloneProjectSharingSharedDictionaries(snapshot.before);
  // 단일 맵 복원은 변경되지 않은 나머지 맵을 structuredClone 하지 않고 공유한다 —
  // 36맵·3,800오브젝트 프로젝트에서 Ctrl+Z 1회가 35개 맵을 매번 통복제하던 1s+ 병목 제거.
  // switches/variables/session 은 store.replace 의 ensureSwitchVariableSlots 가 제자리 보정할 수 있으므로
  // 얕게 복제해 persistedBaseline 이 오염되지 않도록 한다.
  const next: Project = {
    ...base,
    switches: [...base.switches],
    variables: [...base.variables],
    session: {
      ...base.session,
      switches: { ...base.session.switches },
      variables: { ...base.session.variables },
    },
    maps: {
      ...base.maps,
      [snapshot.mapId]: structuredClone(snapshot.before),
    },
    ...(snapshot.beforeTilesets ? { tilesets: cloneTilesetDictionaryPreservingLazy(snapshot.beforeTilesets) } : {}),
  };
  if (snapshot.mapId === next.startMapId) keepStartInsideRestoredMap(next);
  return next;
}

/** A history jump submits once; intermediate snapshots need no project copies. */
function applyHistorySnapshots(base: Project, snapshots: readonly HistorySnapshot[]): Project {
  let source = base;
  let hasProjectSnapshot = false;
  const maps = new Map<MapId, MapSnapshot>();
  let tilesets: Project["tilesets"] | undefined;
  for (const snapshot of snapshots) {
    if (snapshot.kind === "project") {
      source = snapshot.before;
      hasProjectSnapshot = true;
      maps.clear();
      tilesets = undefined;
    } else {
      maps.set(snapshot.mapId, snapshot);
      if (snapshot.beforeTilesets) tilesets = snapshot.beforeTilesets;
    }
  }
  // Own all mutable branches, as ordinary restoration does. Shared assets keep
  // the established COW contract; no snapshot/current map is mutated in place.
  const next: Project = hasProjectSnapshot
    ? cloneProjectSharingSharedDictionaries(source)
    : {
      ...source,
      switches: [...source.switches],
      variables: [...source.variables],
      session: {
        ...source.session,
        switches: { ...source.session.switches },
        variables: { ...source.session.variables },
      },
      maps: { ...source.maps },
    };
  for (const [mapId, snapshot] of maps) next.maps[mapId] = structuredClone(snapshot.before);
  if (tilesets) next.tilesets = cloneTilesetDictionaryPreservingLazy(tilesets);
  if (maps.has(next.startMapId)) keepStartInsideRestoredMap(next);
  return next;
}

function workingEventsIn(snapshots: readonly HistorySnapshot[]) {
  const owned = new Map<string, { adoption: WorkingEventAdoption; source: readonly GameEvent[] }>();
  for (const snapshot of snapshots) {
    // The first working-copy owner guards the live end. A later draft-bearing
    // map or project snapshot can supply its working copy at the destination.
    if (snapshot.kind === "project") {
      for (const event of snapshot.workingEvents ?? []) {
        const key = JSON.stringify([event.mapId, event.eventId]);
        owned.set(key, { adoption: owned.get(key)?.adoption ?? event, source: snapshot.before.maps[event.mapId]?.events ?? [] });
      }
    } else if (snapshot.includeEventDrafts) {
      for (const entry of owned.values()) {
        if (entry.adoption.mapId === snapshot.mapId) entry.source = snapshot.before.events;
      }
    }
  }
  return [...owned.values()];
}

function applyHistoryJump(snapshots: readonly HistorySnapshot[], commit: (before: ProjectSnapshot) => void): boolean {
  const live = store.getCurrent();
  const owned = workingEventsIn(snapshots);
  const adoptions = owned.map(({ adoption }) => adoption);
  const refreshCleanEventDrafts = snapshots.flatMap(snapshot => snapshot.kind === "project" ? snapshot.refreshCleanEventDrafts ?? [] : []);
  const project = applyHistorySnapshots(live, snapshots);
  for (const { adoption: { mapId, eventId }, source } of owned) {
    if (!live.maps[mapId]?.events.some(event => event.id === eventId && event.draft)) continue;
    const events = project.maps[mapId]?.events;
    if (!events) continue;
    const event = source.find(item => item.id === eventId);
    if (event) copyWorkingEvent(events, source, event);
    else {
      const index = events.findIndex(item => item.id === eventId);
      if (index >= 0) events.splice(index, 1);
    }
  }
  const before: ProjectSnapshot = {
    ...projectSnapshot(live, adoptions),
    ...(refreshCleanEventDrafts.length ? { refreshCleanEventDrafts } : {}),
  };
  let applied = false;
  store.replace(project, { adoptWorkingEvents: adoptions, refreshCleanEventDrafts, commitHistory: () => {
    commit(withWorkingEventExpectations(before, adoptions));
    lastCoalesceKey = null;
    applied = true;
  } });
  if (applied) emitHistoryChange();
  return applied;
}

type RestoredCells = {
  readonly cells: ProjectChangeCell[];
  readonly reliefCells?: readonly ReliefChangeCell[];
  readonly structurePlacementsChanged?: true;
};

/**
 * Only dense base-layer, structurePlacements, and height edits qualify. Every other map shape uses full restoration.
 * 지형 리뷰 F8: 높이 붓 획을 되돌리면 store.replace 가 relief 를 맵 전체 다시 굽기해 120×120 에서 2초 멈춘다.
 * 높이만(같은 양식) 달라진 칸은 붓 획과 같은 부분 갱신(reliefCells)으로 돌려놓는다.
 */
function restoredTileCells(current: GameMap | undefined, restored: GameMap): RestoredCells | undefined {
  if (!current || current.width !== restored.width || current.height !== restored.height) return undefined;
  const { lowerTiles: lowerBefore, upperTiles: upperBefore, relief: reliefBefore, structurePlacements: spBefore, ...beforeRest } = current;
  const { lowerTiles: lowerAfter, upperTiles: upperAfter, relief: reliefAfter, structurePlacements: spAfter, ...afterRest } = restored;
  if (!jsonEqual(beforeRest, afterRest)) return undefined;
  const structurePlacementsChanged = !jsonEqual(spBefore, spAfter);
  let reliefCells: ReliefChangeCell[] | undefined;
  if (!jsonEqual(reliefBefore, reliefAfter)) {
    const { levels: _a, ramps: _b, wallDecor: _c, ...reliefRestBefore } = reliefBefore ?? { levels: [] };
    const { levels: _d, ramps: _e, wallDecor: _f, ...reliefRestAfter } = reliefAfter ?? { levels: [] };
    if (reliefBefore && reliefAfter && !jsonEqual(reliefRestBefore, reliefRestAfter)) return undefined;
    reliefCells = reliefChangedCells(reliefBefore, reliefAfter, restored.width, restored.height);
    if (!reliefCells?.length) return undefined;
  }
  const cells: ProjectChangeCell[] = [];
  for (const [layer, before, after] of [
    ["lower", lowerBefore, lowerAfter],
    ["upper", upperBefore, upperAfter],
  ] as const) {
    if (before.length !== after.length || before.length !== restored.width * restored.height) return undefined;
    for (let index = 0; index < before.length; index += 1) {
      if (before[index] === after[index]) continue;
      cells.push({ x: index % restored.width, y: Math.floor(index / restored.width), layer });
      // Large fills still use the existing full redraw instead of a huge cell descriptor.
      if (cells.length > 4096) return undefined;
    }
  }
  if (reliefCells) return { cells, reliefCells, ...(structurePlacementsChanged ? { structurePlacementsChanged: true as const } : {}) };
  return cells.length || structurePlacementsChanged
    ? { cells, ...(structurePlacementsChanged ? { structurePlacementsChanged: true as const } : {}) }
    : undefined;
}

function onlyEventsChangedOnMap(current: GameMap | undefined, restored: GameMap): boolean {
  if (!current || current.width !== restored.width || current.height !== restored.height) return false;
  const { events: _evBefore, ...beforeRest } = current;
  const { events: _evAfter, ...afterRest } = restored;
  return jsonEqual(beforeRest, afterRest);
}

function replaceWithSnapshot(snapshot: HistorySnapshot): void {
  const current = store.getCurrent();
  const map = snapshot.kind === "map" ? current.maps[snapshot.mapId] : undefined;
  // A vaulted draft may restore an event during replacement, so it needs the
  // full project notification. Locked terrain also retains the existing restore
  // semantics rather than passing through painting's lock enforcement.
  const restored = snapshot.kind === "map" && !snapshot.beforeTilesets
    && !map?.terrainDesign?.lockedCells?.length && !hasEventDraftVaultEntries()
    ? restoredTileCells(map, snapshot.before)
    : undefined;
  if (restored && snapshot.kind === "map") {
    const { cells, reliefCells, structurePlacementsChanged } = restored;
    // Copy-on-write tile adoption keeps unrelated maps and persistence baselines
    // intact, and emits the same cell descriptor as the original paint stroke.
    store.updateMapTiles(snapshot.mapId, draft => {
      for (const cell of cells) {
        const index = cell.y * draft.width + cell.x;
        if (cell.layer === "lower") draft.lowerTiles[index] = snapshot.before.lowerTiles[index];
        else draft.upperTiles[index] = snapshot.before.upperTiles[index];
      }
      if (structurePlacementsChanged) {
        if (snapshot.before.structurePlacements) draft.structurePlacements = structuredClone(snapshot.before.structurePlacements);
        else delete draft.structurePlacements;
      }
      if (reliefCells) {
        if (snapshot.before.relief) draft.relief = structuredClone(snapshot.before.relief);
        else delete draft.relief;
      }
    }, reliefCells ? { cells, relief: true, reliefCells } : { cells });
    return;
  }
  const eventOnly = snapshot.kind === "map" && !snapshot.beforeTilesets && !hasEventDraftVaultEntries()
    && !snapshot.includeEventDrafts && onlyEventsChangedOnMap(map, snapshot.before);
  store.replace(applySnapshotToProject(current, snapshot), {
    ownedIncoming: true,
    ...(eventOnly && snapshot.kind === "map"
      ? { renderCells: { mapId: snapshot.mapId, cells: [{ x: 0, y: 0, layer: "event" as const }] } }
      : {}),
  });
}

/** replace 가 쓰기 거부로 현재 프로젝트를 그대로 두면 false. 호출자가 스택을 되돌린다. */
function restoreSnapshot(snapshot: HistorySnapshot): boolean {
  if (!canWriteTeamProject()) return false;
  const before = store.getCurrent();
  replaceWithSnapshot(snapshot);
  return store.getCurrent() !== before;
}

// 프로젝트를 교체하면 이전 프로젝트의 스냅샷은 어떤 새 프로젝트에도 유효하지 않다.
// store.replace() 자신은 undo 적용 경로기도 하므로, 교체 마커(projectSwitch)가 붙은
// 변경에서만 혀스토리를 날린다.
let projectSwitchResetInstalled = false;

function installProjectSwitchHistoryReset(): void {
  if (projectSwitchResetInstalled) return;
  projectSwitchResetInstalled = true;
  store.subscribe((_project, change) => {
    if (change.projectSwitch === true) resetMapEditHistory();
    else if (change.external) rebaseHistoryOntoExternalChange(change.external.patch);
  });
}

/**
 * 바깥(코딩 에이전트·다른 탭) 저장을 받아 얹었다. 기록을 버리지 않고 각 스냅숏에 같은 차이를 얹는다 —
 * 그래야 Ctrl+Z 가 사람의 지난 편집만 되돌리고 바깥 작업은 남긴다. 바깥이 통째 바꾼 맵의 기록은 그 맵을 바깥 판으로
 * 둔다(그 맵에 대한 사람의 이전 편집은 바깥 판이 덮었다). 바깥이 지운 맵의 맵 기록은 되살리지 않도록 버린다.
 */
function rebaseHistoryOntoExternalChange(patch: ProjectDocumentPatch): void {
  const rebase = (entry: HistoryEntry): HistoryEntry | null => {
    const snapshot = entry.snapshot;
    if (snapshot.kind === "project") {
      return { ...entry, snapshot: { ...snapshot, before: applyProjectDocumentPatch(snapshot.before, patch) as Project } };
    }
    if (patch.set && Object.hasOwn(patch.set, "maps")) return null;
    if (patch.del?.includes("maps") || patch.maps?.del?.includes(snapshot.mapId)) return null;
    const externalMap = patch.maps?.set?.[snapshot.mapId] as GameMap | undefined;
    const beforeTilesets = snapshot.beforeTilesets && (patch.tilesets || (patch.set && Object.hasOwn(patch.set, "tilesets")))
      ? (applyProjectDocumentPatch({ tilesets: snapshot.beforeTilesets }, { ...(patch.set && Object.hasOwn(patch.set, "tilesets") ? { set: { tilesets: patch.set.tilesets } } : {}), ...(patch.tilesets ? { tilesets: patch.tilesets } : {}) }) as { tilesets: Project["tilesets"] }).tilesets
      : snapshot.beforeTilesets;
    if (!externalMap && beforeTilesets === snapshot.beforeTilesets) return entry;
    return { ...entry, snapshot: { ...snapshot, ...(externalMap ? { before: externalMap } : {}), ...(beforeTilesets ? { beforeTilesets } : {}) } };
  };
  const keep = (stack: HistoryEntry[]) => stack.map(rebase).filter((entry): entry is HistoryEntry => entry !== null);
  undoStack = keep(undoStack);
  redoStack = keep(redoStack);
  lastCoalesceKey = null;
  emitHistoryChange();
}

installProjectSwitchHistoryReset();

/**
 * 스냅샷을 undo 스택에 밀어넣는다. 직전 스냅샷과 상태가 동일하면(직렬화 일치)
 * 불필요한 메모리 증가를 막기 위해 push 하지 않는다.
 */
function isLargeHistorySnapshot(snapshot: HistorySnapshot): boolean {
  if (snapshot.kind === "map") {
    return (snapshot.before.width * snapshot.before.height) >= 10000
      || (snapshot.before.events?.length ?? 0) >= 40
      || (snapshot.before.structurePlacements?.length ?? 0) >= 40;
  }
  const project = snapshot.before;
  const mapCount = Object.keys(project.maps ?? {}).length;
  if (mapCount === 0) return false;
  const sample = Object.values(project.maps)[0] as GameMap | undefined;
  if (!sample) return false;
  return (sample.width * sample.height) >= 10000 || mapCount > 12;
}

function pushSnapshot(snapshot: HistorySnapshot, label?: string, mapId?: string | null, separateStep = false): void {
  if (!separateStep && sameAsHistoryTop(snapshot)) return;
  undoStack.push(makeEntry(snapshot, label, mapId));
  trimUndoStack(snapshot);
  redoStack = [];
  emitHistoryChange();
}

// redo 시에는 현재 상태를 undo 스택으로 되돌려야 하며, dedup 으로 삼켜지면
// 다시 undo 할 대상이 사라지므로 무조건 push 한다.
function pushSnapshotForRedo(entry: HistoryEntry): void {
  undoStack.push(entry);
  trimUndoStack(entry.snapshot);
}

/**
 * 큰 맵 스냅샷은 상한이 25다. 한 번의 push 가 50칸 스택을 25로 깎으면
 * 그 전에 쌓인 작은 편집이 통째로 사라지므로, 한계를 넘은 만큼이 아니라
 * 한 번에 최대 두 단계만 버린다. 이어서 큰 맵을 고치면 25까지 줄어든다.
 */
function trimUndoStack(snapshot: HistorySnapshot): void {
  const limit = isLargeHistorySnapshot(snapshot) ? LARGE_HISTORY_LIMIT : MAX_HISTORY;
  if (undoStack.length <= limit) return;
  undoStack.shift();
  if (undoStack.length > limit && limit < MAX_HISTORY) undoStack.shift();
  while (undoStack.length > MAX_HISTORY) undoStack.shift();
}

/** 이산적(단발) 편집 직전에 호출: 현재 상태를 즉시 스냅샷한다. */
export function recordProjectSnapshot(label?: string, mapId?: string | null, options?: MapEditHistoryRecordOptions): void {
  lastCoalesceKey = null;
  pushSnapshot(makeSnapshotFromCurrent(mapId, options), label, historyMapId(mapId, options));
}

/** Commit an already validated project proposal; rejected store writes never alter history. */
export function applyProjectWithHistory(project: Project, label: string, options: {
  readonly workingEvent?: WorkingEvent;
  readonly refreshCleanEventDrafts?: readonly WorkingEvent[];
  readonly separateStep?: boolean;
  readonly origin?: ProjectChangeAnnotation["origin"];
  readonly mapId?: MapId;
} = {}): boolean {
  const workingEvents = options.workingEvent ? [options.workingEvent] : [];
  const snapshot: ProjectSnapshot = {
    ...projectSnapshot(store.getCurrent(), workingEvents),
    ...(options.refreshCleanEventDrafts?.length ? { refreshCleanEventDrafts: options.refreshCleanEventDrafts } : {}),
  };
  const next = options.workingEvent ? projectSnapshot(project, workingEvents).before : projectViewWithoutEventDrafts(project);
  if (jsonEqual(snapshot.before, next)) return false;
  let applied = false;
  store.replace(project, {
    change: { label, origin: options.origin, eventId: options.workingEvent?.eventId },
    adoptWorkingEvents: workingEvents,
    refreshCleanEventDrafts: options.refreshCleanEventDrafts,
    commitHistory: () => {
      lastCoalesceKey = null;
      pushSnapshot(withWorkingEventExpectations(snapshot, workingEvents), label, options.mapId, options.separateStep);
      applied = true;
    },
  });
  return applied;
}

/**
 * 에이전트 모드(실험)의 한 턴 = 되돌리기 한 번. 턴의 첫 쓰기만 턴 시작 상태를 기록하고, 이어지는 쓰기는 기록 없이 얹는다 —
 * 그래서 Ctrl+Z 한 번이 그 턴에서 에이전트가 바꾼 것 전부를 되돌린다(src/editor/agentMode/agentModeTools.ts).
 */
export function applyProjectInAgentTurn(project: Project, label: string, recordTurnStart: boolean): boolean {
  const before = projectWithoutEventDrafts(store.getCurrent());
  if (jsonEqual(before, projectWithoutEventDrafts(project))) return false;
  store.replace(project, { change: { label, origin: "ai" }, commitHistory: () => {
    lastCoalesceKey = null;
    if (recordTurnStart) pushSnapshot({ kind: "project", before }, label);
  } });
  return true;
}

/**
 * Run a synchronous map edit, inserting its before-state only if it changed data.
 * Store updates replace maps rather than mutating them, so retaining the before
 * reference is enough until commit. No project clone/serialization is needed.
 * Stroke callers stop using this boundary after their first actual mutation.
 */
export function recordMapEditIfChanged(
  mapId: MapId,
  edit: () => void,
  options: { readonly includeTilesets?: boolean; readonly label?: string } = {},
): boolean {
  const before = store.getCurrent();
  const beforeMap = before.maps[mapId];
  edit();
  const after = store.getCurrent();
  const mapChanged = beforeMap !== after.maps[mapId]
    && !jsonEqual(beforeMap, after.maps[mapId]);
  const tilesetsChanged = options.includeTilesets && before.tilesets !== after.tilesets
    && !jsonEqual(before.tilesets, after.tilesets);
  if (!beforeMap || (!mapChanged && !tilesetsChanged)) return false;
  lastCoalesceKey = null;
  pushSnapshot({
    kind: "map",
    mapId,
    before: mapWithCommittedEvents(beforeMap),
    ...(options.includeTilesets ? { beforeTilesets: cloneTilesetDictionaryPreservingLazy(before.tilesets) } : {}),
  }, options.label, mapId);
  return true;
}

/**
 * 방금 쌓인 지도 편집 기록의 라벨 끝에 바뀐 타일 칸 수를 붙인다(「칠하기 · 12칸」).
 * 칠하기 스트로크는 첫 칸에서 기록되고 끝날 때까지 칸이 늘어나므로, 수는 스트로크가 끝난 뒤에야 센다.
 * marker(getMapEditHistoryMarker) 이후에 쌓인 그 맵의 맨 위 기록만 고친다 — 아무것도 안 바꾼 스트로크가
 * 앞선 기록의 라벨을 건드리지 않게.
 */
export function appendCellCountToLatestMapEdit(mapId: MapId, marker: number): void {
  const top = undoStack[undoStack.length - 1];
  if (!top || top.at < marker || top.snapshot.kind !== "map" || top.snapshot.mapId !== mapId) return;
  const now = store.getCurrent().maps[mapId];
  const change = now ? diffHistoryMap(1, mapId, top.snapshot.before, now) : null;
  if (!change || change.tileCellCount === 0) return;
  undoStack[undoStack.length - 1] = { ...top, label: `${top.label} · ${change.tileCellCount}칸` };
  emitHistoryChange();
}

/**
 * 텍스트/숫자 입력 스트림처럼 keystroke 마다 호출되는 편집 직전에 사용.
 * 같은 key 가 연속으로 들어오는 동안에는 최초 1회(편집 시작 직전 상태)만 스냅샷하고
 * 이후는 무시한다. 다른 필드/이산 편집이 끼어들면 key 가 바뀌어 다시 스냅샷된다.
 */
export function recordCoalescedSnapshot(
  key: string,
  label?: string,
  mapId?: string | null,
  options?: MapEditHistoryRecordOptions
): void {
  if (lastCoalesceKey === key) return;
  lastCoalesceKey = key;
  pushSnapshot(makeSnapshotFromCurrent(mapId, options), label, historyMapId(mapId, options));
}

export function undoMapEdit(): boolean {
  if (!canWriteTeamProject()) return false;
  const snapshot = undoStack.at(-1)?.snapshot;
  if (snapshot?.kind === "project" && (snapshot.workingEvents?.length || snapshot.refreshCleanEventDrafts?.length)) {
    return revertToHistoryIndex(undoStack.length - 1);
  }
  const previous = undoStack.pop();
  if (!previous) return false;
  const currentSnapshot = inverseSnapshotForRestore(previous);
  if (!currentSnapshot) {
    undoStack.push(previous);
    return false;
  }
  redoStack.push(makeEntry(currentSnapshot, previous.label, previous.mapId));
  lastCoalesceKey = null;
  if (!restoreSnapshot(previous.snapshot)) {
    redoStack.pop();
    undoStack.push(previous);
    emitHistoryChange();
    return false;
  }
  emitHistoryChange();
  return true;
}

export function redoMapEdit(): boolean {
  if (!canWriteTeamProject()) return false;
  const snapshot = redoStack.at(-1)?.snapshot;
  if (snapshot?.kind === "project" && (snapshot.workingEvents?.length || snapshot.refreshCleanEventDrafts?.length)) {
    return redoToHistoryIndex(redoStack.length - 1);
  }
  const next = redoStack.pop();
  if (!next) return false;
  const currentSnapshot = inverseSnapshotForRestore(next);
  if (!currentSnapshot) {
    redoStack.push(next);
    return false;
  }
  const undoBackup = undoStack.slice();
  pushSnapshotForRedo(makeEntry(currentSnapshot, next.label, next.mapId));
  lastCoalesceKey = null;
  if (!restoreSnapshot(next.snapshot)) {
    undoStack.length = 0;
    undoStack.push(...undoBackup);
    redoStack.push(next);
    emitHistoryChange();
    return false;
  }
  emitHistoryChange();
  return true;
}

/**
 * 현재 시점의 히스토리 마커 — 세션 시작 시점 기록용(databaseModalDirtySession).
 * 이후 makeEntry 로 생성되는 모든 엔트리는 이 값 이상의 `at` 시퀀스를 받는다.
 * 깊이(길이) 대신 단조 증가 시퀀스를 기준으로 삼는 이유: undoStack.length 는
 * MAX_HISTORY 포화 상태에서 세션 중 push 가 shift 로 상쇄돼 그대로 유지될 수 있어
 * 깊이 기준 절단이 무동작이 되는 경우가 있다(폐기 편집의 Ctrl+Z 부활 재현).
 */
export function getMapEditHistoryMarker(): number {
  return seq;
}

/**
 * marker 시점 이후(= at >= marker)에 생성된 undo 엔트리를 전부 제거하고 redo 스택을
 * 비운다. 모달류 편집 세션의 discard(열 때 상태로 복원)가 세션 중 쌓인 스냅샷을
 * 폐기해, 폐기한 변경이 이후 Ctrl+Z 로 되살아나는 것을 막는다. 시퀀스 기반이라
 * MAX_HISTORY shift 로 배열 길이가 상쇄되어도 세션 이전 엔트리만 정확히 보존된다.
 */
export function truncateMapEditHistoryFromMarker(marker: number): void {
  undoStack = undoStack.filter((entry) => entry.at < marker);
  redoStack = [];
  lastCoalesceKey = null;
  emitHistoryChange();
}

export function resetMapEditHistory(): void {
  undoStack = [];
  redoStack = [];
  lastCoalesceKey = null;
  seq = 0;
  emitHistoryChange();
}

export function getMapEditHistoryState(): { canUndo: boolean; canRedo: boolean } {
  return {
    canUndo: undoStack.length > 0,
    canRedo: redoStack.length > 0,
  };
}

/**
 * 다음 undo/redo 가 처리할 항목의 라벨. 스택이 비어 있으면 null.
 *
 * 실행 **전에** 읽어야 한다 — undoMapEdit() 이 스택을 pop 한 뒤에는 무엇을 되돌렸는지
 * 알 수 없다. 되돌림 피드백에 "무엇을" 을 담기 위한 조회기다(라벨 없는 "되돌렸습니다" 는
 * 감독이 방금 뭐가 사라졌는지 못 알아본다).
 */
export function pendingHistoryLabels(): { readonly undo: string | null; readonly redo: string | null } {
  return {
    undo: undoStack.length > 0 ? undoStack[undoStack.length - 1]!.label : null,
    redo: redoStack.length > 0 ? redoStack[redoStack.length - 1]!.label : null,
  };
}

export function getMapEditHistoryEntries(): readonly MapEditHistoryEntry[] {
  return undoStack
    .map((entry, index) => ({
      index,
      label: entry.label,
      mapId: entry.mapId,
      at: entry.at,
      current: redoStack.length === 0 && index === undoStack.length - 1,
      steps: undoStack.length - index,
    }))
    .reverse();
}

/**
 * redo 스택을 undo 목록과 **같은 모양**으로 노출한다 — 가까운 것이 먼저, index 는 스택 좌표.
 *
 * 이것이 없어서 되돌리기만 목록으로 볼 수 있었다(기록 창에 다시실행 단추는 있는데 «무엇이»
 * 다시 실행될지는 어디에도 없었다). 두 방향이 같은 자료 모양을 내야 도구막대의 간이 메뉴가
 * 방향별로 다른 렌더 경로를 갖지 않는다.
 *
 * `current` 는 항상 false 다: 지금 상태는 undo 스택 위에 있고 redo 는 전부 «아직 오지 않은» 것이다.
 */
export function getMapEditRedoEntries(): readonly MapEditHistoryEntry[] {
  return redoStack
    .map((entry, index) => ({
      index,
      label: entry.label,
      mapId: entry.mapId,
      at: entry.at,
      current: false,
      steps: redoStack.length - index,
    }))
    .reverse();
}

export type MapEditHistoryChange = {
  readonly steps: number;
  readonly mapId: string;
  /** 바뀐 타일 칸(최대 40개). 총수는 tileCellCount. */
  readonly tileCells: readonly { readonly x: number; readonly y: number; readonly layer: "lower" | "upper" }[];
  readonly tileCellCount: number;
  readonly eventsAdded: readonly string[];
  readonly eventsRemoved: readonly string[];
  readonly eventsChanged: readonly string[];
};

const CHANGE_CELL_CAP = 40;
const CHANGE_EVENT_CAP = 20;

function diffHistoryMap(steps: number, mapId: string, before: GameMap, after: GameMap): MapEditHistoryChange | null {
  const tileCells: { x: number; y: number; layer: "lower" | "upper" }[] = [];
  let tileCellCount = 0;
  if (before.width === after.width && before.height === after.height) {
    for (const [layer, was, now] of [["lower", before.lowerTiles, after.lowerTiles], ["upper", before.upperTiles, after.upperTiles]] as const) {
      for (let index = 0; index < Math.min(was.length, now.length); index += 1) {
        if (was[index] === now[index]) continue;
        tileCellCount += 1;
        if (tileCells.length < CHANGE_CELL_CAP) tileCells.push({ x: index % after.width, y: Math.floor(index / after.width), layer });
      }
    }
  }
  const beforeEvents = new Map(before.events.map((event) => [event.id, event]));
  const afterEvents = new Map(after.events.map((event) => [event.id, event]));
  const eventsAdded = [...afterEvents.keys()].filter((id) => !beforeEvents.has(id)).slice(0, CHANGE_EVENT_CAP);
  const eventsRemoved = [...beforeEvents.keys()].filter((id) => !afterEvents.has(id)).slice(0, CHANGE_EVENT_CAP);
  const eventsChanged = [...afterEvents].filter(([id, event]) => beforeEvents.has(id) && !jsonEqual(beforeEvents.get(id), event)).map(([id]) => id).slice(0, CHANGE_EVENT_CAP);
  if (!tileCellCount && !eventsAdded.length && !eventsRemoved.length && !eventsChanged.length) return null;
  return { steps, mapId, tileCells, tileCellCount, eventsAdded, eventsRemoved, eventsChanged };
}

/**
 * 가까운 편집 기록 몇 건이 **무엇을** 바꿨는지(맵별 타일 칸 좌표·이벤트 id). 항목의 before 와 그 다음 상태를 비교한다.
 * 라벨만으로는 「방금 어떤 타일을 바꿨나」에 답할 수 없다 — Pi 워커가 list_edit_history 에서 이 내용을 읽는다.
 */
export function getMapEditHistoryChanges(limit = 5): readonly MapEditHistoryChange[] {
  const out: MapEditHistoryChange[] = [];
  const top = Math.min(limit, undoStack.length);
  for (let offset = 0; offset < top; offset += 1) {
    const index = undoStack.length - 1 - offset;
    const entry = undoStack[index]!;
    const steps = offset + 1;
    // 이 편집 직후 상태: 더 새로운 스냅샷 중 같은 맵을 담은 첫 것의 before, 없으면 현재 프로젝트.
    const after = (mapId: string): GameMap | undefined => {
      for (let newer = index + 1; newer < undoStack.length; newer += 1) {
        const snapshot = undoStack[newer]!.snapshot;
        if (snapshot.kind === "project") return snapshot.before.maps[mapId];
        if (snapshot.mapId === mapId) return snapshot.before;
      }
      return store.getCurrent().maps[mapId];
    };
    const before = entry.snapshot;
    if (before.kind === "map") {
      const next = after(before.mapId);
      const change = next ? diffHistoryMap(steps, before.mapId, before.before, next) : null;
      if (change) out.push(change);
      continue;
    }
    for (const [mapId, map] of Object.entries(before.before.maps)) {
      const next = after(mapId);
      if (!next || next === map) continue;
      const change = diffHistoryMap(steps, mapId, map, next);
      if (change) out.push(change);
    }
  }
  return out;
}

export function peekPreviousProject(steps = 1): Project | null {
  const normalizedSteps = Number.isFinite(steps) ? Math.max(1, Math.trunc(steps)) : 1;
  if (normalizedSteps > undoStack.length) return null;
  let project = structuredClone(store.getCurrent());
  for (let offset = 1; offset <= normalizedSteps; offset += 1) {
    const entry = undoStack[undoStack.length - offset];
    if (!entry) return null;
    project = applySnapshotToProject(project, entry.snapshot);
  }
  return project;
}

/**
 * marker(getMapEditHistoryMarker) 시점 **이후**에 기록된 편집을 전부 되돌린다.
 * 되돌릴 것이 있었으면 true.
 *
 * 조수 턴 되감기의 프로젝트 쪽 절반이다: 턴 시작 직전에 marker 를 잡아 두고, 그 턴이 만든
 * 스냅샷들(자동 적용은 recordProjectSnapshot 을 지난다)을 한 번에 되돌린다.
 *
 * 한계: MAX_HISTORY 포화로 marker 이후 엔트리 일부가 이미 shift 되어 나갔다면 남아 있는 것까지만
 * 되돌아간다(스택 밖 상태는 어차피 복원 불가). truncateMapEditHistoryFromMarker 와 달리
 * 엔트리를 버리기만 하는 게 아니라 프로젝트 상태를 실제로 그 시점으로 되돌린다.
 */
export function revertToHistoryMarker(marker: number): boolean {
  if (!Number.isFinite(marker)) return false;
  const index = undoStack.findIndex((entry) => entry.at >= marker);
  if (index < 0) return false;
  return revertToHistoryIndex(index);
}

export function revertToHistoryIndex(index: number): boolean {
  if (!Number.isInteger(index) || index < 0 || index >= undoStack.length) return false;
  const target = undoStack[index];
  const snapshots = undoStack.slice(index).reverse().map(entry => entry.snapshot);
  return applyHistoryJump(snapshots, before => {
    redoStack.push(makeEntry(before, target.label, target.mapId));
    undoStack = undoStack.slice(0, index);
  });
}

export function hasRevertDraftConflict(index: number): boolean {
  const snapshots = undoStack.slice(index).reverse().map(entry => entry.snapshot);
  return hasChangedWorkingEventDraft(store.getCurrent(), workingEventsIn(snapshots).map(({ adoption }) => adoption));
}

/**
 * revertToHistoryIndex 의 다시실행 쪽 짝 — redo 스택의 index 지점까지 **한 번에** 앞으로 간다.
 *
 * 왜 redoMapEdit 를 N번 부르지 않는가: 그러면 undo 스택에 N개의 엔트리가 쌓여서, 감독이
 * "3단계 앞으로" 한 번을 되돌리려면 Ctrl+Z 를 세 번 눌러야 한다. 목록에서 한 지점을 고르는
 * 것은 사용자에게 **한 번의 결정**이므로 되돌리기도 한 번이어야 한다(되돌리기 목록의
 * revertToHistoryIndex 가 이미 그렇게 한 redo 엔트리로 접는 것과 대칭).
 *
 * 스냅샷 적용 순서는 revert 와 같은 이유로 위(가까운 것)에서 아래로다: redoStack 은
 * index 가 작아질수록 시간상 **나중** 상태라(undoMapEdit 가 최신 상태를 먼저 push 한다)
 * 마지막에 적용되는 redoStack[index] 가 목표 상태로 남는다. 같은 맵이 여러 번 나오면
 * 가장 나중 상태가 이긴다.
 */
export function redoToHistoryIndex(index: number): boolean {
  if (!Number.isInteger(index) || index < 0 || index >= redoStack.length) return false;
  const target = redoStack[index];
  const snapshots = redoStack.slice(index).reverse().map(entry => entry.snapshot);
  return applyHistoryJump(snapshots, before => {
    // 되돌릴 대상을 보존하려고 redoMapEdit 처럼 중복 제거 없이 기록한다.
    pushSnapshotForRedo(makeEntry(before, target.label, target.mapId));
    redoStack = redoStack.slice(0, index);
  });
}

export function getMapEditHistoryDepth(): number {
  return undoStack.length;
}

export function getMapEditHistoryDebugEntries(): readonly {
  readonly kind: HistorySnapshot["kind"];
  readonly mapId: string | null;
  readonly serializedLength: number;
}[] {
  return undoStack.map((entry) => ({
    kind: entry.snapshot.kind,
    mapId: entry.mapId,
    serializedLength: JSON.stringify(entry.snapshot.before).length,
  }));
}

function emitHistoryChange(): void {
  historyRevision += 1;
  if (typeof window === "undefined" || historyEventQueued) return;
  // 히스토리 변경 이벤트는 UI 툴바 갱신용 알림일 뿐이다. 테스트/비브라우저 스텁처럼
  // 스케줄링/디스패치 API 가 없으면 조용히 건너뛴다(실제 브라우저에는 항상 존재).
  if (
    typeof window.queueMicrotask !== "function" ||
    typeof window.dispatchEvent !== "function" ||
    typeof CustomEvent === "undefined"
  ) {
    return;
  }
  historyEventQueued = true;
  window.queueMicrotask(() => {
    historyEventQueued = false;
    window.dispatchEvent(new CustomEvent(MAP_EDIT_HISTORY_EVENT));
  });
}
