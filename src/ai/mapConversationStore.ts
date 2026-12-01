import type { AuditEntry } from "@/ai/assistantSession";
import { piScopeMapIds } from "@/ai/threadHome";

export interface ConversationChangedRegion {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
}

export interface ConversationDatabaseTarget {
  readonly tab: string;
  readonly collection?: string;
  readonly recordId?: string;
}

export interface ConversationMapIndex {
  readonly viewedMapIds: readonly string[];
  readonly targetMapIds: readonly string[];
  readonly mapAttribution: "complete" | "partial" | "unknown";
  /** 대화의 집 맵(threadHomeMapId). null = 게임 전체. 처음 저장할 때 정하고 뒤 저장에서 바꾸지 않는다. 옛 기록엔 없다. */
  readonly homeMapId?: string | null;
  /** 대화 역할 — "lead" 는 프로젝트 상주 리드 오케스트레이터, 생략/"worker" 는 개별 작업 스레드. */
  readonly role?: "lead" | "worker";
  /** 사용자가 우클릭 「이름 바꾸기」로 직접 정한 제목. 있으면 자동 제목(deriveTitle)이 덮어쓰지 않는다. */
  readonly customTitle?: string;
  /** 맵별로 조수가 바꾼 확실한 영역(타일·이벤트 diff 또는 구조화된 도구 인자). 짐작값은 넣지 않는다. */
  readonly changedRegions?: Readonly<Record<string, ConversationChangedRegion>>;
  /** 조수가 바꾼 자료집 항목(탭·컬렉션·레코드 id). 「게임 전체」 스레드 클릭 때 해당 줄을 연다. */
  readonly databaseTarget?: ConversationDatabaseTarget;
  /** 마지막으로 조수 결과(답변·성공 도구)가 추가·변경된 저장 시각. 결과 없는 재저장은 이 값을 바꾸지 않는다. */
  readonly resultAt?: number;
}

const isObject = (value: unknown): value is Record<string, unknown> =>
  typeof value === "object" && value !== null && !Array.isArray(value);
const isIds = (value: unknown): value is string[] =>
  Array.isArray(value) && value.every((id) => typeof id === "string" && id.trim().length > 0);
const isFiniteNonNegativeInt = (value: unknown): value is number =>
  typeof value === "number" && Number.isFinite(value) && value >= 0;
const isFinitePositiveInt = (value: unknown): value is number =>
  typeof value === "number" && Number.isFinite(value) && value >= 1;

export function isConversationChangedRegion(value: unknown): value is ConversationChangedRegion {
  return isObject(value)
    && isFiniteNonNegativeInt(value.x)
    && isFiniteNonNegativeInt(value.y)
    && isFinitePositiveInt(value.width)
    && isFinitePositiveInt(value.height);
}

export function isConversationDatabaseTarget(value: unknown): value is ConversationDatabaseTarget {
  return isObject(value)
    && typeof value.tab === "string"
    && value.tab.trim().length > 0
    && (value.collection === undefined || (typeof value.collection === "string" && value.collection.trim().length > 0))
    && (value.recordId === undefined || (typeof value.recordId === "string" && value.recordId.trim().length > 0));
}

export function isConversationMapIndex(value: unknown): value is ConversationMapIndex {
  return isObject(value) && isIds(value.viewedMapIds) && isIds(value.targetMapIds)
    && ["complete", "partial", "unknown"].includes(String(value.mapAttribution));
}

/** 저장된 집 맵. 아직 정하지 않았거나(옛 기록) 모양이 틀리면 undefined. */
export function storedHomeMapId(index: ConversationMapIndex | undefined): string | null | undefined {
  const value: unknown = index?.homeMapId;
  return value === null || (typeof value === "string" && value.trim().length > 0) ? value : undefined;
}

/** 저장된 대화 역할. "lead" | "worker" 외의 값은 undefined. */
export function storedThreadRole(index: ConversationMapIndex | undefined): "lead" | "worker" | undefined {
  const value: unknown = index?.role;
  return value === "lead" || value === "worker" ? value : undefined;
}

/** 저장된 사용자 지정 제목. 없거나 빈 문자열이면 undefined. */
export function storedCustomTitle(index: ConversationMapIndex | undefined): string | undefined {
  const value: unknown = index?.customTitle;
  if (typeof value !== "string") return undefined;
  const trimmed = value.trim();
  return trimmed.length > 0 ? trimmed : undefined;
}

/** 저장된 맵별 변경 영역(유효한 사각형만). */
export function storedChangedRegions(
  index: ConversationMapIndex | undefined,
): Readonly<Record<string, ConversationChangedRegion>> | undefined {
  const raw: unknown = index?.changedRegions;
  if (!isObject(raw)) return undefined;
  const out: Record<string, ConversationChangedRegion> = {};
  let count = 0;
  for (const [mapId, rect] of Object.entries(raw)) {
    if (!mapId.trim() || !isConversationChangedRegion(rect)) continue;
    out[mapId] = {
      x: Math.trunc(rect.x),
      y: Math.trunc(rect.y),
      width: Math.max(1, Math.trunc(rect.width)),
      height: Math.max(1, Math.trunc(rect.height)),
    };
    count += 1;
  }
  return count > 0 ? out : undefined;
}

/** 저장된 자료집 변경 대상(유효한 항목만). */
export function storedDatabaseTarget(index: ConversationMapIndex | undefined): ConversationDatabaseTarget | undefined {
  const raw: unknown = index?.databaseTarget;
  if (!isConversationDatabaseTarget(raw)) return undefined;
  return {
    tab: raw.tab.trim(),
    ...(raw.collection?.trim() ? { collection: raw.collection.trim() } : {}),
    ...(raw.recordId?.trim() ? { recordId: raw.recordId.trim() } : {}),
  };
}

/** 저장된 마지막 결과 시각. 없거나 음수·비유한이면 undefined. */
export function storedResultAt(index: ConversationMapIndex | undefined): number | undefined {
  const raw: unknown = index?.resultAt;
  return typeof raw === "number" && Number.isFinite(raw) && raw >= 0 ? raw : undefined;
}

const READ_ONLY_TOOL_PREFIXES = ["inspect_", "get_", "list_", "read_", "find_", "query_", "search_", "tile_query", "check_", "verify_", "delegate_worker", "cancel_worker"] as const;

function isLikelyWriteTool(name: string): boolean {
  const normalized = name.trim().toLowerCase();
  if (!normalized) return false;
  return !READ_ONLY_TOOL_PREFIXES.some((prefix) => normalized === prefix || normalized.startsWith(prefix));
}

function rectFromStructuredArgs(args: Record<string, unknown>): ConversationChangedRegion | null {
  for (const source of [args.rect, args.region, args.area, args]) {
    if (!isObject(source)) continue;
    const x = typeof source.x === "number" && Number.isFinite(source.x) && source.x >= 0 ? Math.trunc(source.x) : null;
    const y = typeof source.y === "number" && Number.isFinite(source.y) && source.y >= 0 ? Math.trunc(source.y) : null;
    if (x === null || y === null) continue;
    const rawW = typeof source.width === "number" && Number.isFinite(source.width)
      ? source.width
      : typeof source.w === "number" && Number.isFinite(source.w)
        ? source.w
        : 1;
    const rawH = typeof source.height === "number" && Number.isFinite(source.height)
      ? source.height
      : typeof source.h === "number" && Number.isFinite(source.h)
        ? source.h
        : 1;
    if (rawW < 1 || rawH < 1) continue;
    return { x, y, width: Math.max(1, Math.trunc(rawW)), height: Math.max(1, Math.trunc(rawH)) };
  }
  return null;
}

function unionRect(a: ConversationChangedRegion, b: ConversationChangedRegion): ConversationChangedRegion {
  const x0 = Math.min(a.x, b.x);
  const y0 = Math.min(a.y, b.y);
  const x1 = Math.max(a.x + a.width, b.x + b.width);
  const y1 = Math.max(a.y + a.height, b.y + b.height);
  return { x: x0, y: y0, width: x1 - x0, height: y1 - y0 };
}

/** 구조화된 쓰기 도구 호출 인자에서 맵별 변경 영역을 뽑는다. 잘린 인자나 읽기 전용 도구는 건너뛴다. */
export function extractStructuredChangedRegions(
  entries: readonly AuditEntry[],
): Readonly<Record<string, ConversationChangedRegion>> | undefined {
  const byMap: Record<string, ConversationChangedRegion> = {};
  let count = 0;
  for (const entry of entries) {
    if (entry.kind !== "tool" || !entry.ok) continue;
    if (!isLikelyWriteTool(entry.name)) continue;
    if (entry.args._truncated || entry.args._unserializable) continue;
    const mapId = typeof entry.args.mapId === "string" && entry.args.mapId.trim() ? entry.args.mapId.trim() : null;
    if (!mapId) continue;
    const rect = rectFromStructuredArgs(entry.args);
    if (!rect) continue;
    if (byMap[mapId]) {
      byMap[mapId] = unionRect(byMap[mapId]!, rect);
    } else {
      byMap[mapId] = rect;
      count += 1;
    }
  }
  return count > 0 ? byMap : undefined;
}

/** Only structured context and known proposal endpoint fields; never names, prose or arbitrary recursion. */
export function indexConversationMaps(entries: readonly AuditEntry[], previous?: ConversationMapIndex): ConversationMapIndex {
  const viewed = new Set(previous?.viewedMapIds);
  const targets = new Set(previous?.targetMapIds);
  let partial = previous?.mapAttribution === "partial";
  const add = (set: Set<string>, value: unknown) => {
    if (typeof value === "string" && value.trim()) set.add(value);
  };
  const target = (args: Record<string, unknown>) => {
    if (args._truncated || args._unserializable) partial = true;
    for (const endpoint of [args, args.a, args.b]) {
      if (!isObject(endpoint)) continue;
      add(targets, endpoint.mapId);
      add(targets, endpoint.toMapId);
    }
  };
  for (const entry of entries) {
    switch (entry.kind) {
      case "user":
        if (!entry.context) partial = true;
        else add(viewed, entry.context.mapId);
        break;
      case "tool": target(entry.args); break;
      case "assistant":
        for (const call of entry.toolCalls ?? []) {
          try {
            const args: unknown = JSON.parse(call.args);
            if (isObject(args)) target(args);
            else partial = true;
          } catch { partial = true; } // Truncated legacy arguments are evidence of missing provenance.
        }
        break;
      case "status":
        if (entry.text.startsWith("[conversation-trimmed]")) partial = true;
        for (const id of piScopeMapIds(entry.text) ?? []) add(targets, id);
        break;
    }
  }
  const priorRegions = storedChangedRegions(previous);
  const entryRegions = extractStructuredChangedRegions(entries);
  const mergedRegions = priorRegions || entryRegions
    ? { ...(entryRegions ?? {}), ...(priorRegions ?? {}) }
    : undefined;
  const role = storedThreadRole(previous);
  const customTitle = storedCustomTitle(previous);
  const databaseTarget = storedDatabaseTarget(previous);
  const resultAt = storedResultAt(previous);
  return {
    viewedMapIds: [...viewed].sort(),
    targetMapIds: [...targets].sort(),
    mapAttribution: viewed.size + targets.size === 0 ? "unknown" : partial ? "partial" : "complete",
    ...(role ? { role } : {}),
    ...(customTitle ? { customTitle } : {}),
    ...(mergedRegions ? { changedRegions: mergedRegions } : {}),
    ...(databaseTarget ? { databaseTarget } : {}),
    ...(resultAt === undefined ? {} : { resultAt }),
  };
}

export function conversationTranscriptCompacted(entries: readonly AuditEntry[]): boolean {
  return entries.some((entry) => {
    switch (entry.kind) {
      case "status": return entry.text.startsWith("[conversation-trimmed]");
      case "tool": return entry.args._truncated === true || entry.args._unserializable === true;
      case "assistant": return (entry.toolCalls ?? []).some((call) => {
        try { JSON.parse(call.args); return false; } catch { return true; }
      });
      case "user": return false;
    }
  });
}
