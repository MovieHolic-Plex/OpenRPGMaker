// 조사 이벤트가 «걸어 가서 말을 걸 수 있는 자리»에 있나 — 퍼즐 고리·청사진 경로 빌더가 놓은 뒤 확인하고, 아니면 옮긴다.
//
// 왜(2026-10-28 mt2 deepseek 방탈출 「서재의 네 자리」): author_puzzle_chain 이 모델이 준 칸에 이벤트를 그대로 두었다.
// 「책상 서랍의 쪽지」(4,7)가 서재 서쪽 반으로 가는 한 칸 통로를 막아, 그 너머의 「문 옆 자물쇠」(4,9)에 영영 못 갔다 —
// 3맵·3턴 112분을 짓고도 엔딩 불가. 규칙(자동 플레이·런타임과 같은 충돌):
//  - 플레이어 시작점·이 맵으로 들어오는 착지점에서 BFS(같은 높이 이벤트는 못 지난다)로 닿는 칸 옆에 있어야 조사할 수 있다.
//  - 놓은 이벤트가 길목을 막아 닿던 칸을 잃게 하면 안 된다(자기 칸 하나만 빼고).
//  - 이름이 문(탈출 문·현관…)이면 그림 「문」 칸에 붙인다 — 그 칸이 길목을 막는 것은 잠긴 문이라 괜찮지만 다른 조사 이벤트를 잃게 하면 안 된다.
// 옮길 때는 원래 자리에서 가장 가까운, 가구 앞(옆이 못 지나는 물건 칸) 빈 바닥을 고른다.
import { canMove, isPassable } from "@/project/collision";
import { counterApproachCells, isCounterTalkablePage } from "@/project/counterTiles";
import { labelHasWord, labelNames } from "@/project/labelWords";
import { playerAnchors, sameMapPassages } from "@/editor/tools/transferReachability";
import type { GameEvent, GameMap, Project } from "@/project/types";
import { tileLabel } from "../place/cells";
import { eventBodyRect, eventPassageRect } from "@/project/eventFootprintQuery";
import { findLocationById } from "@/project/mapNamedLocations";

export type Cell = { x: number; y: number };
export const DIRS = [[1, 0], [-1, 0], [0, 1], [0, -1]] as const;
const TOUCH = new Set(["playerTouch", "touch", "eventTouch"]);

const pageBlocks = (p: NonNullable<GameEvent["pages"]>[number]): boolean => {
  const trig = typeof p.trigger === "string" ? p.trigger : p.trigger?.kind;
  return TOUCH.has(String(trig ?? "")) || ((p.priority ?? "same") === "same" && (p as { overlapForbidden?: boolean }).overlapForbidden !== false);
};

/**
 * 이기면 비켜서는 이벤트인가 — 싸움이 든 이벤트가 제 승리 갈래에서 켜는 스위치를 조건으로 건, 막지 않는 페이지를 가졌다(길을 막고 선 적).
 * 걸어 닿는 칸을 셀 때 이런 적은 지나갈 수 있는 것으로 본다: 그 너머는 이긴 뒤에 닿는 곳이지 못 가는 곳이 아니다.
 * 왜(2026-11-16 r6a): 「길목을 막은 해골 병사」 를 정말 길목에 세우면 그 너머의 보스·상자가 모두 «걸어 닿지 못함» 으로 잡혀, 길 고치기가 그것들을 병사 앞으로 옮기려 했다.
 */
function stepsAsideAfterWin(ev: GameEvent): boolean {
  const pages = ev.pages ?? [];
  const won = new Set<string>();
  // 승리 갈래(battleProcessing.victoryBranch · fork battleResult victory 의 then) 안에서 켜는 스위치.
  const walk = (node: unknown, inWin: boolean): void => {
    if (Array.isArray(node)) { for (const n of node) walk(n, inWin); return; }
    if (!node || typeof node !== "object") return;
    const cmd = node as Record<string, unknown>;
    if (inWin && cmd.kind === "setSwitch" && cmd.value !== false && typeof cmd.switchId === "string") won.add(cmd.switchId);
    const cond = cmd.condition as { kind?: string; result?: string } | undefined;
    for (const [key, value] of Object.entries(cmd)) if (value && typeof value === "object") walk(value, inWin || (cmd.kind === "battleProcessing" && key === "victoryBranch") || (cmd.kind === "fork" && key === "then" && cond?.kind === "battleResult" && cond.result === "victory"));
  };
  for (const p of pages) walk(p.commands, false);
  if (!won.size) return false;
  return pages.some((p) => !pageBlocks(p) && ((p.conditions ?? []) as { kind?: string; switchId?: string; value?: unknown }[]).some((c) => c.kind === "switch" && c.value !== false && !!c.switchId && won.has(c.switchId)));
}

/**
 * 조건(스위치·자기스위치·아이템)이 열리면 비켜서는 문지기·장애물인가(또는 자기 지우기로 사라지는가).
 * r8-04 실측: 다리 위 문지기가 sw_0004 로 비켜서는데도 정적 도달성이 문지기를 영구 벽으로 보아 강 건너 영주를 엉뚱한 강둑으로 옮겼다.
 */
function stepsAsideWhenUnlocked(ev: GameEvent): boolean {
  const pages = ev.pages ?? [];
  const hasUnlockablePassPage = pages.some((p) => !pageBlocks(p) && ((p.conditions ?? []).length > 0));
  if (hasUnlockablePassPage) return true;
  const hasErase = (node: unknown): boolean => {
    if (Array.isArray(node)) return node.some(hasErase);
    if (!node || typeof node !== "object") return false;
    const r = node as Record<string, unknown>;
    if (r.kind === "eraseEvent") return true;
    return Object.values(r).some((v) => v && typeof v === "object" && hasErase(v));
  };
  return pages.some((p) => hasErase(p.commands));
}

/** 길을 막는 이벤트인가 — 어느 페이지든 같은 높이·겹침 금지거나 접촉 발동이면 막는 것으로 본다(보수적으로). 조건으로 비켜서는 문지기·적은 막지 않는 것으로 센다. */
export function eventBlocks(ev: GameEvent): boolean {
  const pages = ev.pages ?? [];
  if (!pages.length) return false;
  return pages.some(pageBlocks) && !stepsAsideAfterWin(ev) && !stepsAsideWhenUnlocked(ev);
}

/**
 * 지금 켜진 스위치로 실제로 도는 페이지(런타임처럼 조건이 맞는 마지막 페이지)가 막을 때만 막는 칸 — 퍼즐·사슬을 풀어 가며 걷는 쪽(puzzleFlow)이 쓴다.
 * holds 는 페이지 조건이 맞는가(스위치만 보고, 나머지 조건은 맞을 수 있다고 본다). 맞는 페이지가 없으면 그 이벤트는 없는 것과 같다.
 * 왜(2026-11-16 r7 R1 · pf4-live c3): 「지하 문」 은 번호를 풀면 마지막 페이지가 «below»(지나감)로 바뀌는데, 어느 페이지든 막으면 막는다고 세어
 * 풀린 문 너머의 계단·묘지가 «시작 맵에서 가는 길이 없다» 로 잡혔다. 자동 플레이·브라우저 플레이는 그 문을 지나 엔딩에 닿았다.
 */
export function blockersWhen(map: GameMap, holds: (page: NonNullable<GameEvent["pages"]>[number], ev: GameEvent) => boolean, except?: string): Set<number> {
  const out = new Set<number>();
  for (const ev of map.events ?? []) {
    if (ev.id === except || !eventBlocks(ev)) continue;
    const pages = ev.pages ?? [];
    let active: (typeof pages)[number] | undefined;
    for (let i = pages.length - 1; i >= 0; i--) if (holds(pages[i]!, ev)) { active = pages[i]; break; }
    if (!active || !pageBlocks(active)) continue;
    out.add(ev.y * map.width + ev.x);
    const rect = eventPassageRect(ev);
    for (let y = Math.max(0, rect.top); y <= Math.min(map.height - 1, rect.bottom); y++) {
      for (let x = Math.max(0, rect.left); x <= Math.min(map.width - 1, rect.right); x++) out.add(y * map.width + x);
    }
  }
  return out;
}

/** 시작 맵은 시작점 하나(다른 맵에서 돌아오는 착지점은 잠긴 문 너머일 수 있다), 그 밖의 맵은 들어오는 착지점들. */
export function anchorsOf(project: Project, map: GameMap): Cell[] {
  const start = project.startMapId === map.id && project.startPos && isPassable(project, map, project.startPos.x, project.startPos.y) ? [{ x: project.startPos.x, y: project.startPos.y }] : [];
  return start.length ? start : playerAnchors(project, map).filter((a) => isPassable(project, map, a.x, a.y));
}

/** 앵커에서 걸어 닿는 칸(blocked 는 못 지난다). 같은 맵 안 이동 이벤트 옆에 닿으면 그 도착 칸에서도 이어 걷는다. */
export function reachFrom(project: Project, map: GameMap, anchors: readonly Cell[], blocked: ReadonlySet<number>, passageList?: readonly { at: Cell; to: Cell[] }[]): Uint8Array {
  const w = map.width;
  const seen = new Uint8Array(w * map.height);
  const q: number[] = [];
  // 앵커 칸 자체는 막는 이벤트가 있어도 연다 — 플레이어가 그 칸에 서서 시작한다. 시작점이 층 이동 출입구(밟으면 옮기는 칸) 위면 막는 칸으로
  // 셈되어 맵 전체가 「닿지 못함」이 되고, 사람 옮기기(spreadCrowdedPeople)가 후보 0 으로 아무도 못 옮겼다(2026-10-29 vm4 argon mystery:
  // 여관 주인·악사가 양탄자 통로에 위아래로 붙어 섰다).
  for (const a of anchors) { const i = a.y * w + a.x; if (!seen[i]) { seen[i] = 1; q.push(i); } }
  const passages = passageList ?? sameMapPassages(map);
  const used = new Set<number>();
  for (let k = 0; ; k++) {
    if (k >= q.length) {
      // 닿은 칸 곁(또는 위)의 같은 맵 이동 이벤트 — 그 도착 칸을 새 앵커로.
      let grew = false;
      passages.forEach((p, n) => {
        if (used.has(n)) return;
        const on = !!seen[p.at.y * w + p.at.x];
        if (!on && !DIRS.some(([dx, dy]) => { const x = p.at.x + dx, y = p.at.y + dy; return x >= 0 && y >= 0 && x < w && y < map.height && !!seen[y * w + x]; })) return;
        used.add(n);
        for (const t of p.to) { const i = t.y * w + t.x; if (!seen[i] && !blocked.has(i)) { seen[i] = 1; q.push(i); grew = true; } }
      });
      if (!grew) break;
    }
    const i = q[k]!, x = i % w, y = (i - x) / w;
    for (const [dx, dy] of DIRS) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= w || ny >= map.height) continue;
      const j = ny * w + nx;
      if (seen[j] || blocked.has(j) || !canMove(project, map, x, y, nx, ny)) continue;
      seen[j] = 1;
      q.push(j);
    }
  }
  return seen;
}

/**
 * 막는 이벤트가 차지하는 칸 — 앵커 칸과 몸 사각의 통행 줄(런타임 passRect 와 같은 eventPassageRect) 전부.
 * 왜(2026-10-29 vm4 deepseek 탈출): 가구 전체 조사(settleFurnitureSpots)로 1×2 몸이 된 「촛대 선반」 윗칸이 방 오른쪽으로 가는 유일한 목을
 * 막았는데, 앵커 칸만 막힘으로 세어 사람 떼기가 하녀를 남은 목(13,6)에 세웠고 자동 플레이가 탈출문 쪽에 갇혔다.
 */
export function blockersOf(map: GameMap, except?: string): Set<number> {
  const out = new Set<number>();
  for (const ev of map.events ?? []) {
    if (ev.id === except || !eventBlocks(ev)) continue;
    out.add(ev.y * map.width + ev.x);
    const rect = eventPassageRect(ev);
    for (let y = Math.max(0, rect.top); y <= Math.min(map.height - 1, rect.bottom); y++) {
      for (let x = Math.max(0, rect.left); x <= Math.min(map.width - 1, rect.right); x++) out.add(y * map.width + x);
    }
  }
  return out;
}

/** 이벤트 몸 사각의 어느 칸이든 걸어 닿는 칸 곁(또는 위)인가. 구역 진입(locationTransition) 이벤트는 그 구역 안의 통행 가능 칸 하나에 닿으면 도달이다. project 를 주면 카운터 너머로 말 걸 수 있는 보이는 NPC 도 도달로 본다. */
export function bodyReached(map: GameMap, reach: Uint8Array, ev: GameEvent, project?: Project): boolean {
  const allTriggers = ev.pages?.length ? ev.pages.map((p) => p.trigger) : [ev.trigger];
  const locTriggers = allTriggers
    .filter((t): t is { kind: "locationTransition"; locationId: string; transition: "enter" | "leave" } => t?.kind === "locationTransition" && typeof t.locationId === "string");
  if (locTriggers.length > 0) {
    for (const t of locTriggers) {
      const loc = findLocationById(map, t.locationId);
      if (!loc) continue;
      for (let y = Math.max(0, loc.y); y < Math.min(map.height, loc.y + loc.h); y++) {
        for (let x = Math.max(0, loc.x); x < Math.min(map.width, loc.x + loc.w); x++) {
          if (reach[y * map.width + x]) return true;
        }
      }
    }
    if (allTriggers.every((t) => t?.kind === "locationTransition")) return false;
  }
  const rect = eventBodyRect(ev);
  for (let y = rect.top; y <= rect.bottom; y++) for (let x = rect.left; x <= rect.right; x++) {
    if (x < 0 || y < 0 || x >= map.width || y >= map.height) continue;
    if (reach[y * map.width + x] || nextTo(map, reach, { x, y })) return true;
  }
  if (project && !invisibleEvent(ev)) {
    const canTalkAcrossCounter = (ev.pages?.length ?? 0) > 0
      ? ev.pages!.some((p) => isCounterTalkablePage(p))
      : isCounterTalkablePage(undefined, ev);
    if (canTalkAcrossCounter) {
      const tileset = project.tilesets?.[map.tilesetId];
      const blockingOthers = (map.events ?? [])
        .filter((other) => other.id !== ev.id && eventBlocks(other))
        .map((other) => eventPassageRect(other));
      const isBlockedStep = blockingOthers.length > 0
        ? (x: number, y: number): boolean => blockingOthers.some((b) => x >= b.left && x <= b.right && y >= b.top && y <= b.bottom)
        : undefined;
      for (const spot of counterApproachCells(tileset, map, rect, isBlockedStep ? { isBlockedStep } : undefined)) {
        if (reach[spot.y * map.width + spot.x]) return true;
      }
    }
  }
  return false;
}

export const nextTo = (map: GameMap, reach: Uint8Array, c: Cell) => DIRS.some(([dx, dy]) => {
  const x = c.x + dx, y = c.y + dy;
  return x >= 0 && y >= 0 && x < map.width && y < map.height && !!reach[y * map.width + x];
});

/** 시작점·착지점에서 걸어 닿는 칸(막는 이벤트는 못 지난다). 앵커가 없으면 undefined. */
export function reachableCells(project: Project, map: GameMap): Uint8Array | undefined {
  const anchors = anchorsOf(project, map);
  return anchors.length ? reachFrom(project, map, anchors, blockersOf(map)) : undefined;
}

/** 이 맵에서 걸어 가 말을 걸 수 없는 이벤트 id(앵커가 없는 맵은 판단하지 않는다). */
export function unreachableEvents(project: Project, mapId: string, eventIds?: readonly string[]): string[] {
  const map = project.maps[mapId];
  if (!map) return [];
  const anchors = anchorsOf(project, map);
  if (!anchors.length) return [];
  const reach = reachFrom(project, map, anchors, blockersOf(map));
  return (map.events ?? []).filter((ev) => (!eventIds || eventIds.includes(ev.id)) && !bodyReached(map, reach, ev, project)).map((ev) => ev.id);
}

/** 이름이 문인지 여부는 자연어 키워드로 추측하지 않는다(구조적 role/kind 로만 판별). */
export const isDoorName = (_name: string): boolean => false;
/**
 * 문인 이벤트인가 — 자연어 이름 키워드가 아니라 구조적 메타데이터(role/kind/시스템 접두사)로만 판별한다.
 */
export function isDoorEvent(project: Project, ev: GameEvent, found?: ReadonlySet<string>): boolean {
  if (found?.has(ev.id) || (project.gameBlueprint?.steps ?? []).some((s) => s.kind === "find" && s.built?.eventId === ev.id)) return false;
  const meta = ev as { role?: string; kind?: string };
  return meta.role === "door" || meta.kind === "door" || ev.id.startsWith("ev_door_") || ev.id.startsWith("ev_locked_door");
}

// ── 타일 이름표 정규화 및 조회 ─────────────────────────────────────────────────────────
const NON_OBJECT_ROLES = new Set(["floor", "wall", "ceiling", "rug", "shadow", "void", "ground", "terrain"]);
export const baseLabel = (label: string): string => {
  let out = label.trim();
  while (out.endsWith(")")) {
    const open = out.lastIndexOf("(");
    if (open < 0) break;
    const inside = out.slice(open + 1, -1).trim();
    const isCoord = inside.includes(",") && inside.split(",").every((p) => p.trim() !== "" && !Number.isNaN(Number(p.trim())));
    if (!isCoord && !inside.startsWith("프레임")) break;
    out = out.slice(0, open).trim();
  }
  return out;
};

/** 자연어 이름→사물 키워드 추측 테이블을 제거했다. LLM 이 대상 타일·좌표를 명시한다. */
export function hostWords(_name: string): string[][] {
  return [];
}
export function hostMentions(_text: string): { at: number; word: string; words: readonly string[] }[] {
  return [];
}
export const objectBaseName = (label: string) => baseLabel(label);
export function itemTileWords(_name: string): string[] {
  return [];
}

const LAYER_KEYS = ["upperOverlayTiles", "upperTiles", "lowerOverlayTiles", "lowerTiles"] as const;
/** 이름표에 words 중 하나가 온전한 낱말로 든 칸들(바닥·벽·천장 역할 제외). */
export function objectCells(project: Project, map: GameMap, words: readonly string[]): Set<number> {
  if (!words.length) return new Set();
  const m = map as unknown as Record<string, ArrayLike<number> | undefined>;
  const meta = (project.tilesets[map.tilesetId]?.tileMeta ?? []) as unknown as ({ role?: string } | undefined)[];
  const lw = words.map((x) => x.toLowerCase());
  const cache = new Map<number, boolean>();
  const ok = (t: number | undefined) => {
    if (typeof t !== "number" || t < 0) return false;
    let hit = cache.get(t);
    if (hit === undefined) {
      const role = meta[t]?.role;
      const label = baseLabel(tileLabel(project, map, t)).toLowerCase();
      hit = !!label && (!role || !NON_OBJECT_ROLES.has(role)) && lw.some((x) => labelHasWord(label, x));
      cache.set(t, hit);
    }
    return hit;
  };
  const out = new Set<number>();
  for (let i = 0; i < map.width * map.height; i++) if (LAYER_KEYS.some((k) => ok(m[k]?.[i]))) out.add(i);
  return out;
}

/** 칩셋이 칸 역할을 적을 때 «놓는 물건»으로 적은 역할 — 건물·벽·울타리·땅 칸은 이름이 맞아도 맨바닥에 깔 그림이 아니다. */
const PROP_ROLES = new Set(["prop", "furniture", "decor", "decoration", "detail"]);
/** 칩셋에서 물건 이름이 words 중 하나로 끝나는 1칸 그림 하나(이름표가 (0,0) 하나뿐인 것). 없으면 undefined. */
export function singleTileObject(project: Project, map: GameMap, words: readonly string[]): { tile: number; label: string } | undefined {
  if (!words.length) return undefined;
  const meta = (project.tilesets[map.tilesetId]?.tileMeta ?? []) as unknown as ({ label?: string; role?: string; isAnimated?: boolean } | undefined)[];
  const parts = new Map<string, { tile: number; coords: Set<string> }>();
  meta.forEach((t, i) => {
    const label = t?.label;
    if (!label || t?.isAnimated || label.includes("프레임") || (t?.role && !PROP_ROLES.has(t.role))) return;
    const base = baseLabel(label);
    const coord = /\((-?\d+,\s*-?\d+)\)/u.exec(label)?.[1]?.replace(/\s/gu, "") ?? "0,0";
    const entry = parts.get(base) ?? { tile: -1, coords: new Set<string>() };
    entry.coords.add(coord);
    if (coord === "0,0" && entry.tile < 0) entry.tile = i;
    parts.set(base, entry);
  });
  for (const word of words) {
    for (const [base, entry] of parts) if (entry.tile >= 0 && entry.coords.size === 1 && labelNames(base, word)) return { tile: entry.tile, label: base };
  }
  return undefined;
}

/** 그림 없는(투명) 이벤트인가 — 모든 페이지에 그림이 없다. */
export function invisibleEvent(ev: GameEvent): boolean {
  return (ev.pages ?? []).every((p) => { const g = (p.graphic ?? {}) as { sprite?: unknown; transparent?: boolean; tileId?: number }; return g.transparent === true || (!g.sprite && !(typeof g.tileId === "number" && g.tileId > 0)); });
}
