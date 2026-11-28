// editor/panels/aiThreadChangeTargets.ts
// 스레드를 눌렀을 때 가운데 화면에 무엇을 보여 줄지 계산하는 순수 도우미(설계 §6).
//
// 원칙:
// - 바꾼 영역은 실제 전/후 타일·이벤트 diff(`computeChangeSites`)나 구조화된 도구 좌표가 있을 때만 기록한다.
//   짐작한 좌표나 맵 전체 사각형을 그리지 않는다.
// - 「게임 전체」 스레드에서 자료집 항목이 바뀌었으면 첫 변경 항목의 탭·컬렉션·레코드 id 를 기록한다.

import type { AuditEntry } from "@/ai/assistantSession";
import type { ConversationChangedRegion, ConversationDatabaseTarget } from "@/ai/mapConversationStore";
import type { DatabaseCollection } from "@/editor/databaseActions";
import type { DatabaseTab } from "@/editor/panels/database";
import { computeChangeSites, type ChangeSite } from "@/project/changeSites";
import type { Project } from "@/project/types";

const RECORD_COLLECTIONS: readonly DatabaseCollection[] = [
  "actors",
  "classes",
  "skills",
  "items",
  "equipment",
  "enemies",
  "troops",
  "states",
  "battleAnimations",
];

const sameJson = (a: unknown, b: unknown): boolean => a === b || JSON.stringify(a) === JSON.stringify(b);

function siteWeight(site: ChangeSite): number {
  return site.tilesChanged + site.eventsAdded * 4 + site.eventsMoved * 4 + site.eventsRemoved * 2;
}

/**
 * 실행 전/후 프로젝트에서 맵별로 국소 변경된 영역을 뽑는다.
 * 새 맵 추가(`map-added`)나 맵 크기 변경(`map-resized`)은 맵 전체 사건이므로 사각형 강조 대상에서 뺀다.
 */
export function computeThreadChangedRegions(
  before: Project,
  after: Project,
): Readonly<Record<string, ConversationChangedRegion>> | undefined {
  const sites = computeChangeSites(before, after, { pad: 1 });
  const grouped = new Map<string, ChangeSite[]>();
  for (const site of sites) {
    if (site.kind !== "tiles" && site.kind !== "events" && site.kind !== "mixed") continue;
    if (!after.maps[site.mapId]) continue;
    const list = grouped.get(site.mapId);
    if (list) list.push(site);
    else grouped.set(site.mapId, [site]);
  }
  const out: Record<string, ConversationChangedRegion> = {};
  let count = 0;
  for (const [mapId, mapSites] of grouped) {
    const map = after.maps[mapId];
    if (!map || map.width <= 0 || map.height <= 0 || mapSites.length === 0) continue;
    let minX = Infinity;
    let minY = Infinity;
    let maxX = -Infinity;
    let maxY = -Infinity;
    for (const site of mapSites) {
      minX = Math.min(minX, site.region.x);
      minY = Math.min(minY, site.region.y);
      maxX = Math.max(maxX, site.region.x + site.region.width);
      maxY = Math.max(maxY, site.region.y + site.region.height);
    }
    const unionArea = (maxX - minX) * (maxY - minY);
    const mapArea = map.width * map.height;
    if (mapSites.length === 1 || unionArea <= mapArea * 0.65) {
      out[mapId] = {
        x: Math.max(0, minX),
        y: Math.max(0, minY),
        width: Math.max(1, Math.min(map.width, maxX) - Math.max(0, minX)),
        height: Math.max(1, Math.min(map.height, maxY) - Math.max(0, minY)),
      };
      count += 1;
    } else {
      const primary = [...mapSites].sort((a, b) => siteWeight(b) - siteWeight(a))[0]!;
      out[mapId] = { ...primary.region };
      count += 1;
    }
  }
  return count > 0 ? out : undefined;
}

interface IdRecord {
  readonly id: string | number;
}

function recordsInCollection(project: Project, collection: DatabaseCollection): readonly IdRecord[] {
  const raw = (project.database as unknown as Record<string, unknown> | undefined)?.[collection];
  return Array.isArray(raw) ? (raw as readonly IdRecord[]) : [];
}

/** 실행 전/후 프로젝트에서 바뀐 대표 자료집 항목(새로 추가된 레코드 우선 → 수정된 레코드 → 공용 이벤트/시스템). */
export function computePrimaryDatabaseTarget(
  before: Project,
  after: Project,
): ConversationDatabaseTarget | undefined {
  for (const collection of RECORD_COLLECTIONS) {
    const prevList = recordsInCollection(before, collection);
    const nextList = recordsInCollection(after, collection);
    if (prevList === nextList) continue;
    const prevById = new Map(prevList.map((row) => [String(row.id), row]));
    for (const row of nextList) {
      const id = String(row.id);
      if (!prevById.has(id)) {
        return { tab: collection as DatabaseTab, collection, recordId: id };
      }
    }
    for (const row of nextList) {
      const id = String(row.id);
      const prev = prevById.get(id);
      if (prev && !sameJson(prev, row)) {
        return { tab: collection as DatabaseTab, collection, recordId: id };
      }
    }
  }
  if (!sameJson(before.commonEvents, after.commonEvents)) {
    return { tab: "commonEvents" };
  }
  if (!sameJson(before.system, after.system)) {
    return { tab: "system" };
  }
  return undefined;
}

const TOOL_COLLECTION_HINTS: readonly { readonly pattern: RegExp; readonly collection: DatabaseCollection }[] = [
  { pattern: /(?:^|_)(?:actor|actors)(?:$|_)/u, collection: "actors" },
  { pattern: /(?:^|_)(?:class|classes)(?:$|_)/u, collection: "classes" },
  { pattern: /(?:^|_)(?:skill|skills)(?:$|_)/u, collection: "skills" },
  { pattern: /(?:^|_)(?:item|items)(?:$|_)/u, collection: "items" },
  { pattern: /(?:^|_)(?:equip|equipment|weapon|armor)(?:$|_)/u, collection: "equipment" },
  { pattern: /(?:^|_)(?:enemy|enemies)(?:$|_)/u, collection: "enemies" },
  { pattern: /(?:^|_)(?:troop|troops)(?:$|_)/u, collection: "troops" },
  { pattern: /(?:^|_)(?:state|states)(?:$|_)/u, collection: "states" },
];

const READ_ONLY_PREFIXES = ["get_", "list_", "read_", "find_", "query_", "search_", "inspect_", "check_"] as const;

function stringIdFromArgs(args: Record<string, unknown>): string | undefined {
  for (const key of ["id", "recordId", "actorId", "itemId", "skillId", "enemyId", "equipmentId", "classId", "troopId", "stateId"]) {
    const val = args[key];
    if (typeof val === "string" && val.trim()) return val.trim();
    if (typeof val === "number" && Number.isFinite(val)) return String(val);
  }
  return undefined;
}

/** 구조화된 쓰기 도구 기록에서 자료집 변경 대상을 복원한다(전/후 스냅샷이 없는 옛 기록 폴백). */
export function extractDatabaseTargetFromEntries(
  entries: readonly AuditEntry[],
): ConversationDatabaseTarget | undefined {
  for (let i = entries.length - 1; i >= 0; i -= 1) {
    const entry = entries[i];
    if (!entry || entry.kind !== "tool" || !entry.ok) continue;
    const name = entry.name.trim().toLowerCase();
    if (READ_ONLY_PREFIXES.some((prefix) => name.startsWith(prefix))) continue;
    if (entry.args._truncated || entry.args._unserializable) continue;
    const explicitCollection = typeof entry.args.collection === "string"
      && (RECORD_COLLECTIONS as readonly string[]).includes(entry.args.collection)
      ? (entry.args.collection as DatabaseCollection)
      : undefined;
    const matchedCollection = explicitCollection
      ?? TOOL_COLLECTION_HINTS.find((item) => item.pattern.test(name))?.collection;
    if (matchedCollection) {
      const recordId = stringIdFromArgs(entry.args);
      return {
        tab: matchedCollection as DatabaseTab,
        collection: matchedCollection,
        ...(recordId ? { recordId } : {}),
      };
    }
    if (name.includes("common_event")) return { tab: "commonEvents" };
    if (name.includes("system") || name.includes("bgm")) return { tab: "system" };
  }
  return undefined;
}
