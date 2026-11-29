import { removedDatabaseReference, scriptContainsLiteral } from "@/ai/smallTaskReferences";
import { applyProjectWithHistory, getMapEditHistoryEntries, getMapEditHistoryMarker, hasRevertDraftConflict, revertToHistoryMarker, undoMapEdit } from "@/editor/mapEditHistory";
import { referenceIndex } from "@/editor/tools/dbReferenceIndex";
import { eventDraftHasUserChanges, eventWithoutDraft, projectViewWithoutEventDrafts } from "@/project/eventDrafts";
import { forEachProjectScript } from "@/project/script/effects";
import { store } from "@/project/store";
import type { GameEvent, Project } from "@/project/types";
import { jsonEqual } from "@/util/structuralJson";
import { PrimitiveError } from "./primitives/errors";
import { smallTaskHost } from "./primitives";
import { SmallTaskError, type SmallTaskTarget } from "./target";

function withEvent(project: Project, mapId: string, event: GameEvent): Project {
  const map = project.maps[mapId];
  const exists = map.events.some(e => e.id === event.id);
  const events = exists ? map.events.map(e => e.id === event.id ? event : e) : [...map.events, event];
  return { ...project, maps: { ...project.maps, [mapId]: { ...map, events } } };
}

/** The model sees the working event the user sees, without draft metadata or other open drafts. */
export function smallTaskBase(live: Project, target: SmallTaskTarget): Project {
  const base = projectViewWithoutEventDrafts(live);
  if (target.kind !== "event") return base;
  const event = live.maps[target.mapId]?.events.find(e => e.id === target.eventId);
  return event?.draft ? withEvent(base, target.mapId, eventWithoutDraft(event)) : base;
}

function draftReferencesNewDatabaseRows(live: Project, before: Project, after: Project, collection: keyof Project["database"]): boolean {
  if (live.maps === before.maps) return false;
  const beforeIds = new Set(before.database[collection]?.map(row => row.id));
  const addedIds = new Set(after.database[collection]?.filter(row => !beforeIds.has(row.id)).map(row => row.id));
  if (!addedIds.size) return false;
  for (const sites of referenceIndex(live, addedIds).values()) {
    if (sites.some(({ path: [root, mapId, field, index] }) =>
      root === "maps" && typeof mapId === "string" && field === "events" && typeof index === "number"
      && live.maps[mapId]?.events[index]?.draft !== undefined)) return true;
  }
  // Script bodies can name IDs that are absent from their indexed effects.
  const ids = [...addedIds];
  let found = false;
  forEachProjectScript(live, (script, { mapId, eventId }) => {
    if (found || mapId === undefined || eventId === undefined) return;
    if (live.maps[mapId]?.events.some(event => event.id === eventId && event.draft)) {
      found = ids.some(id => scriptContainsLiteral(script, id));
    }
  });
  return found;
}

export function commitSmallTask(live: Project, before: Project, after: Project, target: SmallTaskTarget) {
  const current = store.getCurrent();
  // 편집기 닫힘(discardEventDraft)처럼 초안 래퍼만 바뀐 경우는 통과시키고, 실제 저작 변경이 있었을 때만 거절한다.
  if (current !== live && !jsonEqual(smallTaskBase(live, target), smallTaskBase(current, target))) {
    throw new SmallTaskError("작업 중 프로젝트가 바뀌었어요. 다시 요청해 주세요.");
  }
  const activeLive = current;
  if (jsonEqual(before, after)) return null;
  for (const check of smallTaskHost.beforeCommonEvents) check(activeLive, before, after, target);
  if (before.commonEvents !== after.commonEvents) {
    const remaining = new Set(after.commonEvents.map(event => event.id));
    try {
      for (const event of before.commonEvents) {
        if (!remaining.has(event.id)) {
          for (const check of smallTaskHost.onRemovedCommonEvent) check(after, event.id, activeLive);
        }
      }
    } catch (error) {
      if (error instanceof PrimitiveError) throw new SmallTaskError(error.message);
      throw error;
    }
  }
  if (target.kind === "dbEntry") {
    const { collection, id } = target;
    if (before !== activeLive) {
      for (const check of smallTaskHost.beforeDbEntryGuards) check(before, after, target, activeLive);
    }
    // The worker saw saved events. Keep publication from breaking or redirecting open draft references.
    if (draftReferencesNewDatabaseRows(activeLive, before, after, collection)) {
      throw new SmallTaskError("열린 이벤트가 새 항목과 같은 식별자를 쓰고 있어요. 이벤트의 연결을 먼저 확인해 주세요.");
    }
    if (before.database[collection]?.some(row => row.id === id)
      && !after.database[collection]?.some(row => row.id === id)
      && removedDatabaseReference(before, after, [{ collection, id }], activeLive)) {
      throw new SmallTaskError("이벤트 편집에서 쓰는 자료집 항목은 삭제할 수 없어요. 열린 이벤트의 연결을 확인해 주세요.");
    }
    if (activeLive !== before) {
      for (const check of smallTaskHost.afterDbEntryGuards) check(before, after, activeLive, target);
    }
  }
  const event = target.kind === "event" ? activeLive.maps[target.mapId].events.find(e => e.id === target.eventId) : undefined;
  let proposal = after;
  if (target.kind === "event" && event?.draft) {
    const edited = after.maps[target.mapId].events.find(e => e.id === event.id);
    if (!edited) throw new SmallTaskError("편집 중인 이벤트를 찾을 수 없어요.");
    // A clean editor reflects the new canonical event. Keep unsaved hand edits/new events in their original draft.
    const clean = event.draft.kind === "edit" && !event.draft.conflict && !eventDraftHasUserChanges(activeLive, target.mapId, event.id);
    const draft = clean ? { ...event.draft, original: eventWithoutDraft(edited) } : event.draft;
    proposal = withEvent(after, target.mapId, { ...edited, draft });
  }
  const mapId = target.kind === "dbEntry" ? undefined : target.mapId;
  if (target.kind === "map" && !after.maps[target.mapId]) {
    for (const explain of smallTaskHost.onRemovedMap) {
      const error = explain(before, target.mapId, activeLive);
      if (error) throw new SmallTaskError(error);
    }
  }
  const afterEvents = mapId ? new Map(after.maps[mapId]?.events.map(event => [event.id, event])) : null;
  const refreshCleanEventDrafts = mapId ? before.maps[mapId].events
    .filter(event => !jsonEqual(event, afterEvents?.get(event.id)))
    .map(event => ({ mapId, eventId: event.id })) : [];
  const marker = getMapEditHistoryMarker();
  const lineage = store.getVersionToken().lineage;
  const applied = applyProjectWithHistory(proposal, `작은 일 · ${target.label}`, {
    origin: "ai", separateStep: true, mapId, refreshCleanEventDrafts,
    workingEvent: event?.draft && target.kind === "event" ? target : undefined,
  });
  if (!applied) return null;
  const committed = store.getCurrent();
  return {
    async undo(confirmLaterEdits: () => Promise<boolean>, onDraftConflict?: () => void): Promise<boolean> {
      const find = () => store.getVersionToken().lineage === lineage && getMapEditHistoryEntries().find(e => e.at === marker);
      const entry = find();
      if (!entry) return false;
      if (hasRevertDraftConflict(entry.index)) {
        onDraftConflict?.();
        return false;
      }
      const current = store.getCurrent();
      if (entry.steps === 1 && (committed === current
        || jsonEqual(projectViewWithoutEventDrafts(committed), projectViewWithoutEventDrafts(current)))) return undoMapEdit();
      const version = store.getVersionToken();
      if (!await confirmLaterEdits() || !find() || !jsonEqual(version, store.getVersionToken())) return false;
      return revertToHistoryMarker(marker);
    },
  };
}
