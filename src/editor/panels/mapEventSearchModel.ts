import { eventDisplayName } from "@/project/eventDisplayName";
import type { GameEvent, GameMap, Project, SwitchDef, VariableDef } from "@/project/types";

export type SearchKind = "map" | "mapEvent" | "commonEvent" | "switch" | "variable";
export type SearchScope = "selectedMap" | "all";

export const SEARCH_KIND_LABELS: Readonly<Record<SearchKind, string>> = {
  map: "맵",
  mapEvent: "맵 이벤트",
  commonEvent: "공통 이벤트",
  switch: "스위치",
  variable: "변수",
};

export type MapSearchTarget = {
  readonly kind: "map";
  readonly mapId: string;
};

export type EventSearchTarget = {
  readonly kind: "event";
  readonly mapId: string;
  readonly eventId: string;
};

export type CommonEventSearchTarget = {
  readonly kind: "commonEvent";
  readonly commonEventId: string;
};

export type SearchTarget = MapSearchTarget | EventSearchTarget | CommonEventSearchTarget;

export type EventReference = {
  readonly mapId: string;
  readonly eventId: string;
  readonly name: string;
  readonly location: string;
  readonly target: EventSearchTarget;
};

type BaseResult = {
  readonly kind: SearchKind;
  readonly name: string;
  readonly location: string;
  readonly detail: string;
};

export type DirectResult = BaseResult & {
  readonly kind: "map" | "mapEvent" | "commonEvent";
  readonly target: SearchTarget;
};

export type ReferenceResult = BaseResult & {
  readonly kind: "switch" | "variable";
  readonly references: readonly EventReference[];
};

export type SearchResult = DirectResult | ReferenceResult;

export type SearchRequest = {
  readonly project: Project;
  readonly selectedMapId: string;
  readonly query: string;
  readonly scope: SearchScope;
};

/** 종류마다 화면에 올리는 상한. 이름 검색이 넓은 프로젝트에서도 목록이 수천 줄이 되지 않게 한다. */
export const SEARCH_KIND_CAP = 80;

export function searchProject(request: SearchRequest): SearchResult[] {
  const query = normalize(request.query);
  if (!query) return [];

  const maps = mapsInScope(request.project, request.selectedMapId, request.scope);
  return [
    ...cap(mapResults(maps, query)),
    ...cap(mapEventResults(maps, query)),
    ...(request.scope === "all" ? cap(commonEventResults(request.project, query)) : []),
    ...cap(recordResults(request.project, maps, "switch", query)),
    ...cap(recordResults(request.project, maps, "variable", query)),
  ];
}

function cap<T>(items: readonly T[]): T[] {
  return items.length > SEARCH_KIND_CAP ? items.slice(0, SEARCH_KIND_CAP) : [...items];
}

function mapsInScope(project: Project, selectedMapId: string, scope: SearchScope): readonly GameMap[] {
  if (scope === "all") return Object.values(project.maps);
  const selected = project.maps[selectedMapId];
  return selected ? [selected] : [];
}

function mapResults(maps: readonly GameMap[], query: string): DirectResult[] {
  return maps.filter((map) => matches(query, map.name, map.id)).map((map) => ({
    kind: "map",
    name: displayName(map.name, map.id),
    location: `${map.width} × ${map.height}`,
    detail: map.id,
    target: { kind: "map", mapId: map.id },
  }));
}

function mapEventResults(maps: readonly GameMap[], query: string): DirectResult[] {
  return maps.flatMap((map) => map.events.flatMap((event) => matchingEventResults(map, event, query)));
}

function matchingEventResults(map: GameMap, event: GameEvent, query: string): DirectResult[] {
  const matchingPages = (event.pages ?? []).filter((page) => matches(query, page.name));
  if (matchingPages.length > 0) {
    return matchingPages.map((page, index) => ({
      kind: "mapEvent",
      name: displayName(page.name, event.id),
      location: `${displayName(map.name, map.id)} · 페이지 ${pageNumber(event, page.id, index)}`,
      detail: `${event.id} · (${event.x}, ${event.y})`,
      target: { kind: "event", mapId: map.id, eventId: event.id },
    }));
  }
  // 페이지 제목과 별개인 저작 이름(GameEvent.name). 헤더·마커와 같은 eventDisplayName.
  // 페이지가 자동 이름(「페이지 1」)만 있으면 그 문자열로는 이벤트를 못 찾는다.
  if (!matches(query, event.name ?? "", event.id)) return [];
  return [{
    kind: "mapEvent",
    name: eventDisplayName(event),
    location: displayName(map.name, map.id),
    detail: `${event.id} · (${event.x}, ${event.y})`,
    target: { kind: "event", mapId: map.id, eventId: event.id },
  }];
}

function pageNumber(event: GameEvent, pageId: string, fallbackIndex: number): number {
  const index = event.pages?.findIndex((page) => page.id === pageId) ?? fallbackIndex;
  return Math.max(0, index) + 1;
}

function commonEventResults(project: Project, query: string): DirectResult[] {
  return project.commonEvents.filter((event) => matches(query, event.name, event.id)).map((event) => ({
    kind: "commonEvent",
    name: displayName(event.name, event.id),
    location: "공통 이벤트",
    detail: event.id,
    target: { kind: "commonEvent", commonEventId: event.id },
  }));
}

/** `sw_0001` · `var_0012` 처럼 빈 이름 자리의 기본 id. 숫자만·`sw`·`var` 로는 이 id 를 맞추지 않는다. */
function isDefaultPlaceholderId(id: string): boolean {
  return /^(?:sw|var)_\d+$/i.test(id);
}

function isBareDefaultQuery(query: string): boolean {
  return query === "sw" || query === "var" || /^\d+$/u.test(query);
}

function recordMatches(query: string, record: { readonly name: string; readonly id: string }): boolean {
  if (normalize(record.name).includes(query)) return true;
  if (isDefaultPlaceholderId(record.id) && isBareDefaultQuery(query)) return false;
  return normalize(record.id).includes(query);
}

type ReferenceIndex = {
  readonly stamp: readonly unknown[];
  readonly bySwitch: ReadonlyMap<string, readonly EventReference[]>;
  readonly byVariable: ReadonlyMap<string, readonly EventReference[]>;
};

const referenceIndexes = new WeakMap<Project, ReferenceIndex>();

function referenceIndex(project: Project): ReferenceIndex {
  const stamp = referenceStamp(project);
  const cached = referenceIndexes.get(project);
  if (cached && sameStamp(cached.stamp, stamp)) return cached;
  const bySwitch = new Map<string, EventReference[]>();
  const byVariable = new Map<string, EventReference[]>();
  for (const map of Object.values(project.maps)) {
    for (const event of map.events) {
      const switches = new Set<string>();
      const variables = new Set<string>();
      collectRecordIds(event.condition, switches, variables);
      collectRecordIds(event.commands, switches, variables);
      for (const page of event.pages ?? []) {
        collectRecordIds(page.conditions, switches, variables);
        collectRecordIds(page.commands, switches, variables);
      }
      if (switches.size === 0 && variables.size === 0) continue;
      const reference: EventReference = {
        mapId: map.id,
        eventId: event.id,
        name: eventDisplayName(event),
        location: displayName(map.name, map.id),
        target: { kind: "event", mapId: map.id, eventId: event.id },
      };
      for (const id of switches) pushReference(bySwitch, id, reference);
      for (const id of variables) pushReference(byVariable, id, reference);
    }
  }
  const index: ReferenceIndex = { stamp, bySwitch, byVariable };
  referenceIndexes.set(project, index);
  return index;
}

function pushReference(index: Map<string, EventReference[]>, id: string, reference: EventReference): void {
  const list = index.get(id);
  if (list) list.push(reference);
  else index.set(id, [reference]);
}

function collectRecordIds(value: unknown, switches: Set<string>, variables: Set<string>): void {
  if (Array.isArray(value)) {
    for (const entry of value) collectRecordIds(entry, switches, variables);
    return;
  }
  if (!value || typeof value !== "object") return;
  const record = value as Record<string, unknown>;
  if (typeof record.switchId === "string") switches.add(record.switchId);
  if (typeof record.variableId === "string") variables.add(record.variableId);
  if (record.kind === "var" && typeof record.id === "string") variables.add(record.id);
  for (const entry of Object.values(record)) collectRecordIds(entry, switches, variables);
}

function referenceStamp(project: Project): readonly unknown[] {
  const stamp: unknown[] = [project.maps, project.switches, project.variables];
  for (const map of Object.values(project.maps)) {
    stamp.push(map.events, map.name);
    for (const event of map.events) {
      stamp.push(event.commands, event.condition, event.name, event.pages);
      for (const page of event.pages ?? []) stamp.push(page.commands, page.conditions, page.name);
    }
  }
  return stamp;
}

function sameStamp(left: readonly unknown[], right: readonly unknown[]): boolean {
  if (left.length !== right.length) return false;
  for (let index = 0; index < left.length; index += 1) if (left[index] !== right[index]) return false;
  return true;
}

function recordResults(
  project: Project,
  maps: readonly GameMap[],
  kind: "switch" | "variable",
  query: string,
): ReferenceResult[] {
  const records: readonly (SwitchDef | VariableDef)[] = kind === "switch" ? project.switches : project.variables;
  const indexed = kind === "switch" ? referenceIndex(project).bySwitch : referenceIndex(project).byVariable;
  const allowed = new Set(maps.map((map) => map.id));
  return records.filter((record) => recordMatches(query, record)).flatMap((record) => {
    const references = (indexed.get(record.id) ?? []).filter((reference) => allowed.has(reference.mapId));
    if (references.length === 0) return [];
    return [{
      kind,
      name: displayName(record.name, record.id),
      location: `${references.length}개 이벤트에서 사용`,
      detail: record.id,
      references,
    }];
  });
}

function matches(query: string, ...values: readonly string[]): boolean {
  return values.some((value) => normalize(value).includes(query));
}

function normalize(value: string): string {
  return value.trim().toLocaleLowerCase();
}

function displayName(name: string, fallback: string): string {
  return name.trim() || fallback;
}
