// editor/panels/mapTreeAiBadges.ts
// 맵 목록의 맵 이름 왼쪽 「동시 실행 LLM 숫자 아이콘」 배지.
//
// 재료는 이미 있는 두 원천뿐이다 — 새 관측을 만들지 않는다:
//  - 맵별 실행 대기열(aiMapRunQueue): 앞 턴·맵별/영역별 실행이 잡은 맵(running)과 그 맵을 기다리는 요청(waiting).
//  - AI 존재감(aiPresence): 팀 일꾼(agent_spawn 의 mapId)·영역/배경 실행이 지금 쓰는 맵과 그 일꾼 색 번호.
// 한 맵에서 여러 LLM 이 동시에 돌 수 있으므로(겹치지 않는 영역 드래그 동시 실행·팀 레인 등),
// 맵 이름 왼쪽에 간결한 숫자 아이콘(1, 2, 3…)으로 표시하고 세부 내용은 툴팁에 담는다.

import { JOB_TONE_CSS } from "@/editor/aiJobNumbers";
import { mapRunQueue, type MapRunTicket } from "@/editor/aiMapRunQueue";
import { currentPresences, subscribeAiPresence, type Presence } from "@/editor/panels/aiPresence";
import { el } from "@/util/dom";

export interface MapAiBadge {
  readonly kind: "working" | "waiting";
  /** 해당 맵에서 동시에 실행 중(working) 또는 대기 중(waiting)인 AI 작업 수. */
  readonly count: number;
  /** 같은 맵에서 대기 중인 AI 작업 수(있을 때만). */
  readonly waitingCount?: number;
  /** 아이콘 안에 그리는 숫자 문자열(예: "1", "2"). */
  readonly text: string;
  /** 마우스를 올리면 보이는 한 줄 설명. */
  readonly title: string;
  /** 작업 번호 색(0~3) — 지도 위 이름표·상태 줄과 같은 색. 기다림은 색 번호 없이 경고 색. */
  readonly tone?: number;
}

function waitTitle(ticket: MapRunTicket): string {
  if (ticket.wait === "capacity") return "동시에 도는 작업이 많아 차례를 기다리는 중";
  if (ticket.wait === "exclusive") return "팀 작업이 끝나길 기다리는 중";
  if (ticket.region) return `겹치는 영역 ${ticket.ahead + 1}번째로 기다리는 중 · ${ticket.label}`;
  return `같은 맵 ${ticket.ahead + 1}번째로 기다리는 중 · ${ticket.label}`;
}

/**
 * 맵 id → 숫자 아이콘 배지(실행 중 우선, 없으면 대기 중).
 * `isMap` 은 실제 맵인지 — 「프로젝트 전체」 같은 대기열 키는 배지가 없다.
 * 순수 함수: 화면·테스트가 같은 규칙을 쓴다.
 */
export function mapAiBadges(
  presences: readonly Presence[],
  tickets: readonly MapRunTicket[],
  isMap: (mapId: string) => boolean,
): ReadonlyMap<string, readonly MapAiBadge[]> {
  const mapIds = new Set<string>();
  const workingPresencesByMap = new Map<string, Presence[]>();
  const runningTicketsByMap = new Map<string, MapRunTicket[]>();
  const waitingTicketsByMap = new Map<string, MapRunTicket[]>();

  for (const presence of presences) {
    if (presence.state !== "working" || presence.readsOnly || !presence.mapId || !isMap(presence.mapId)) continue;
    mapIds.add(presence.mapId);
    const list = workingPresencesByMap.get(presence.mapId);
    if (list) list.push(presence); else workingPresencesByMap.set(presence.mapId, [presence]);
  }
  for (const ticket of tickets) {
    if (ticket.exclusive || !isMap(ticket.mapKey)) continue;
    if (ticket.status === "running") {
      mapIds.add(ticket.mapKey);
      const list = runningTicketsByMap.get(ticket.mapKey);
      if (list) list.push(ticket); else runningTicketsByMap.set(ticket.mapKey, [ticket]);
    } else if (ticket.status === "waiting") {
      mapIds.add(ticket.mapKey);
      const list = waitingTicketsByMap.get(ticket.mapKey);
      if (list) list.push(ticket); else waitingTicketsByMap.set(ticket.mapKey, [ticket]);
    }
  }

  const out = new Map<string, MapAiBadge[]>();
  for (const mapId of mapIds) {
    const mapPresences = workingPresencesByMap.get(mapId) ?? [];
    const runTickets = runningTicketsByMap.get(mapId) ?? [];
    const waitTickets = waitingTicketsByMap.get(mapId) ?? [];

    // 실행 중 개수 계산 — 대기열 표와 존재감이 같은 작업을 이중 집계하지 않게 짝지어 센다.
    const fgRunning = runTickets.some((ticket) => ticket.foreground);
    const bgRunningTickets = runTickets.filter((ticket) => !ticket.foreground);
    const bgTicketIds = new Set(bgRunningTickets.map((ticket) => ticket.id));

    const chatPresences = mapPresences.filter((p) => p.source === "chat");
    const bgPresencesByTicket = new Map<number, Presence[]>();
    let extraRunning = 0;
    for (const p of mapPresences) {
      if (p.source === "chat") continue;
      if (p.source === "background" && p.ticketId !== undefined && bgTicketIds.has(p.ticketId)) {
        const list = bgPresencesByTicket.get(p.ticketId);
        if (list) list.push(p); else bgPresencesByTicket.set(p.ticketId, [p]);
        continue;
      }
      extraRunning += 1;
    }

    let runningCount = (fgRunning ? Math.max(1, chatPresences.length) : chatPresences.length) + extraRunning;
    for (const ticket of bgRunningTickets) {
      runningCount += Math.max(1, bgPresencesByTicket.get(ticket.id)?.length ?? 0);
    }

    const waitingCount = waitTickets.length;

    if (runningCount > 0) {
      const tone = mapPresences[0]?.tone;
      const details: string[] = [];
      for (const ticket of runTickets) {
        const label = ticket.label.trim();
        if (label && !details.includes(label)) details.push(label);
      }
      for (const p of mapPresences) {
        // 대기열 표(runTickets)가 이미 그 실행의 지시문 라벨을 실었으면 일반 "시공 · 생각 중" 을 중복으로 붙이지 않는다.
        if (p.source === "background" && p.ticketId !== undefined && bgTicketIds.has(p.ticketId)) continue;
        if (p.source === "chat" && fgRunning && chatPresences.length <= 1) continue;
        const item = p.action ? `${p.name || "조수"} · ${p.action}` : (p.name || "조수");
        if (!details.includes(item)) details.push(item);
      }
      const head = waitingCount > 0
        ? `AI ${runningCount}개 실행 중 · ${waitingCount}개 대기 중`
        : `AI ${runningCount}개 실행 중`;
      const summary = details.slice(0, 3).join(", ");
      const title = summary ? `${head} · ${summary}` : head;
      out.set(mapId, [{
        kind: "working",
        count: runningCount,
        ...(waitingCount > 0 ? { waitingCount } : {}),
        text: String(runningCount),
        title,
        ...(tone !== undefined ? { tone } : {}),
      }]);
    } else if (waitingCount > 0) {
      const first = waitTickets[0]!;
      const title = `AI ${waitingCount}개 대기 중 · ${waitTitle(first)}`;
      out.set(mapId, [{
        kind: "waiting",
        count: waitingCount,
        waitingCount,
        text: String(waitingCount),
        title,
      }]);
    }
  }
  return out;
}

export function mapAiBadgeElements(badges: readonly MapAiBadge[] | undefined, mapId: string): HTMLElement[] {
  return (badges ?? []).map((badge) => el("span", {
    class: `map-tree-ai-badge is-${badge.kind}`,
    text: badge.text,
    // 작업 번호 색은 지도 위 이름표와 같은 원천(JOB_TONE_CSS)에서 — 맵 표면 CSS 는 존재감 표면의 --tone-* 를 못 읽는다.
    attrs: {
      title: badge.title,
      "aria-label": badge.title,
      translate: "no",
      ...(badge.tone !== undefined ? { style: `--map-ai-tone:${JOB_TONE_CSS[badge.tone % JOB_TONE_CSS.length]}` } : {}),
    },
    dataset: {
      testid: `map-tree-ai-badge-${mapId}`,
      kind: badge.kind,
      count: String(badge.count),
      ...(badge.waitingCount ? { waiting: String(badge.waitingCount) } : {}),
      ...(badge.tone !== undefined ? { tone: String(badge.tone) } : {}),
    },
  }));
}

let watchingPresence = false;
let watchedQueue: ReturnType<typeof mapRunQueue> | null = null;
let unsubscribeQueue: (() => void) | null = null;
let snapshot: ReadonlyMap<string, readonly MapAiBadge[]> = new Map();
let isMapRef: (mapId: string) => boolean = () => false;
const changeListeners = new Set<() => void>();

function ensureSubscriptions(): void {
  if (!watchingPresence) {
    watchingPresence = true;
    subscribeAiPresence(() => recompute());
  }
  const queue = mapRunQueue();
  if (watchedQueue !== queue) {
    unsubscribeQueue?.();
    watchedQueue = queue;
    unsubscribeQueue = queue.subscribe(() => recompute());
  }
}

function recompute(): void {
  ensureSubscriptions();
  const next = mapAiBadges(currentPresences(), mapRunQueue().tickets(), isMapRef);
  if (sameBadges(snapshot, next)) return;
  snapshot = next;
  for (const listener of [...changeListeners]) listener();
}

function sameBadges(a: ReadonlyMap<string, readonly MapAiBadge[]>, b: ReadonlyMap<string, readonly MapAiBadge[]>): boolean {
  if (a.size !== b.size) return false;
  for (const [mapId, list] of a) {
    const other = b.get(mapId);
    if (!other || other.length !== list.length) return false;
    for (let i = 0; i < list.length; i += 1) {
      const x = list[i]!, y = other[i]!;
      if (
        x.kind !== y.kind
        || x.count !== y.count
        || x.waitingCount !== y.waitingCount
        || x.text !== y.text
        || x.title !== y.title
        || x.tone !== y.tone
      ) return false;
    }
  }
  return true;
}

/** 지금 배지(맵 목록이 행을 그릴 때 읽는다). 처음 부르면 두 원천을 구독한다 — 편집기 수명 동안 붙어 있다. */
export function currentMapAiBadges(isMap: (mapId: string) => boolean): ReadonlyMap<string, readonly MapAiBadge[]> {
  isMapRef = isMap;
  ensureSubscriptions();
  recompute();
  return snapshot;
}

/** 배지가 바뀌면 부른다(맵 목록이 그 줄만 다시 붙인다). */
export function onMapAiBadgesChange(listener: () => void): () => void {
  changeListeners.add(listener);
  return () => { changeListeners.delete(listener); };
}
