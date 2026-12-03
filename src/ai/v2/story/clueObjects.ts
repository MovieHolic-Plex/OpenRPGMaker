// 조수 v2 — 단서 대사가 가리키는 물건과 실제 단서 이벤트 자리를 맞추고, 앞 판 빌드가 남긴 죽은 단서 고리를 걷어 낸다.
//
// 왜(2026-10-29 vm5 flash 방탈출 판정 major): 「시작 조사」 대사가 「'비밀번호의 첫 단서는 책장 속 책에 있다.'」인데 실제 다음 단서
// 「번호 쪽지(3552)」는 책상 위였다. 같은 이벤트가 「책상 위에 놓인 일지를 발견했다」고 말하는데 정작 안락의자 칸에 있었다.
// 경로 빌더는 단서 칸을 「쪽지 앞」 낱말로만 고르고, 모델 대사의 물건 낱말은 읽지 않는다.
// 규칙(결정적, 대사 문구는 물건 낱말만 바꾼다):
//  1) 가리키기 — 진행 쪽(스위치·아이템을 주는 쪽) 대사 한 문장이 «단서·번호·쪽지…가 <물건> (속·위·뒤…)에 있다/숨겨져 있다/찾아보자»면
//     그 이벤트가 주는 것을 조건으로 받는 다음 이벤트가 그 물건 칸 위에 있어야 한다. 아니면 그 물건 칸으로 옮긴다(eventReach 의 물건 자리 고르기).
//     물건이 맵에 없거나 옮길 수 없으면(다음 이벤트 이름이 다른 물건을 말하는 등) 대사의 물건 낱말을 다음 이벤트가 실제로 놓인 물건 이름으로 바꾼다.
//  2) 제자리 — 대사가 «<물건> 위에 놓인 X를 발견했다/<물건> 서랍에서 찾았다»처럼 지금 조사하는 물건을 말하면 이 이벤트가 그 물건 칸 위에 있어야 한다.
//     이름에 물건 낱말이 있는 이벤트는 이름이 이긴다(eventReach 가 이름으로 맞춘다) — 여기서는 건드리지 않는다.
// 다른 이벤트를 못 닿게 만드는 자리는 고르지 않는다(repairEventReach 의 판정).
//
// 왜(2026-10-29 vm4 argon 방탈출 판정 «번호 쪽지 『네 자리 숫자 「38」』인데 2자리, 금고는 숫자 입력 없이 열림»): 모델이 청사진을 여러 번 고쳐
// 쓰며 build_blueprint_path 를 거듭 불렀고, 앞 판에서 지은 고리(「책장」「번호 쪽지 38」)가 새 청사진에는 없는 채 남았다. 그 고리가 켜는 스위치를
// 아무도 조건으로 받지 않는다 — 플레이어에게는 «틀린 번호를 주는 단서»다. dropStaleChainClues 는 경로 빌더가 지은 고리(ev_chain_*) 중
// 지금 청사진 단계가 아니고 주는 것을 아무도 받지 않는(엔딩·이동·전투도 없는) 이벤트를 걷어 낸다.
import type { GameEvent, GameMap, Project } from "@/project/types";
import { eventBodyRect } from "@/project/eventFootprintQuery";
import { declaredDoorCells } from "../place/entrances";
import { hostMentions, isDoorEvent, objectCells, unreachableEvents } from "../judge/eventReach";
import { repairEventReach } from "../place/reachRepairs";
import { staleBody } from "./examineSpot";
import { objectAt } from "../place/cells";
import type { BuildRun } from "../shared/types";

type Cmd = Record<string, unknown> & { kind?: string };
const KEEP_CHAIN_KINDS = new Set(["triggerEnding", "transfer", "battleProcessing", "shop", "recruit"]);

function walk(node: unknown, fn: (c: Cmd) => void): void {
  if (Array.isArray(node)) { for (const n of node) walk(n, fn); return; }
  if (!node || typeof node !== "object") return;
  const c = node as Cmd;
  if (typeof c.kind === "string") fn(c);
  for (const v of Object.values(c)) if (v && typeof v === "object") walk(v, fn);
}
const nameOf = (ev: GameEvent) => String((ev as { name?: string }).name ?? "");
const pagesOf = (ev: GameEvent) => (ev.pages ?? []) as unknown as (Record<string, unknown> & { commands?: unknown[]; conditions?: unknown[] })[];
const sprited = (ev: GameEvent) => pagesOf(ev).some((p) => !!(p.graphic as { sprite?: unknown } | undefined)?.sprite);

/** 이벤트가 «주는» 것(켜는 스위치·늘리는 아이템) — 자기 페이지 조건으로 다시 받는 것(다 봤음 표시)은 뺀다. */
function givesOf(ev: GameEvent): { switches: Set<string>; items: Set<string> } {
  const switches = new Set<string>(), items = new Set<string>();
  for (const p of pagesOf(ev)) walk(p.commands, (c) => {
    if (c.kind === "setSwitch" && c.value !== false && typeof c.switchId === "string") switches.add(c.switchId);
    if (c.kind === "changeItem" && c.op !== "-=" && typeof c.itemId === "string") items.add(c.itemId);
  });
  for (const p of pagesOf(ev)) for (const c of (p.conditions ?? []) as Cmd[]) {
    if (typeof c.switchId === "string") switches.delete(c.switchId);
    if (typeof c.itemId === "string") items.delete(c.itemId);
  }
  return { switches, items };
}
/** 이 이벤트가 조건(페이지 조건·분기 조건·아이템 빼기)으로 받는 id 들. */
function takesOf(ev: GameEvent): Set<string> {
  const out = new Set<string>();
  for (const p of pagesOf(ev)) {
    for (const c of (p.conditions ?? []) as Cmd[]) for (const k of ["switchId", "itemId"]) if (typeof c[k] === "string") out.add(c[k] as string);
    walk(p.commands, (c) => {
      if (c.kind === "setSwitch") return;
      if (c.kind === "changeItem" && c.op !== "-=") return;
      for (const k of ["switchId", "itemId"]) if (typeof c[k] === "string") out.add(c[k] as string);
    });
  }
  return out;
}

/** 이벤트 몸이 이 물건 칸들과 겹치나. */
function onCells(map: GameMap, ev: GameEvent, cells: ReadonlySet<number>): boolean {
  const r = eventBodyRect(ev);
  for (let y = r.top; y <= r.bottom; y++) for (let x = r.left; x <= r.right; x++) if (cells.has(y * map.width + x)) return true;
  return false;
}

/** 한 맵의 문·물건 이벤트 자리를 구조적으로 맞춘다. 바꾼 것을 줄로 돌려준다. */
export function alignClueObjects(run: BuildRun, mapId: string): string[] {
  const notes: string[] = [];
  if (!run.ctx.project.maps[mapId]?.events?.length) return notes;
  for (const ev of run.ctx.project.maps[mapId]!.events) if (!sprited(ev)) staleBody(run, mapId, ev.id, []);
  const movable = (ev: GameEvent) => {
    if (sprited(ev) || isDoorEvent(run.ctx.project, ev)) return false;
    let transfers = false;
    for (const p of pagesOf(ev)) walk(p.commands, (c) => { if (c.kind === "transfer") transfers = true; });
    return !transfers;
  };
  // 문 — 문 이름 조사 칸을 문 그림 칸으로.
  {
    const project = run.ctx.project, map = project.maps[mapId]!;
    const doors = declaredDoorCells(project, map);
    const doorCells = new Set(doors.map((d) => d.y * map.width + d.x));
    for (const ev of map.events) {
      let transfers = false;
      for (const p of pagesOf(ev)) walk(p.commands, (c) => { if (c.kind === "transfer") transfers = true; });
      if (!isDoorEvent(project, ev) || sprited(ev) || transfers || !doors.length || onCells(map, ev, doorCells)) continue;
      const before = { x: ev.x, y: ev.y };
      const snapshot = run.ctx.project;
      repairEventReach(run, mapId, [ev.id]);
      const cur = run.ctx.project.maps[mapId]!;
      const now = cur.events.find((e) => e.id === ev.id)!;
      if (onCells(cur, now, doorCells)) notes.push(`문: 「${nameOf(ev)}」 (${before.x},${before.y})→(${now.x},${now.y}) 문 그림 칸`);
      else run.ctx.project = snapshot;
    }
  }
  // 이름 — 이벤트 이름이 가리키는 물건 칸으로.
  for (const ev of run.ctx.project.maps[mapId]!.events) {
    const host = hostMentions(nameOf(ev))[0];
    if (!host || !movable(ev)) continue;
    const map = run.ctx.project.maps[mapId]!;
    const cells = objectCells(run.ctx.project, map, host.words);
    if (!cells.size || onCells(map, ev, cells)) continue;
    const snapshot = run.ctx.project;
    const before = { x: ev.x, y: ev.y };
    if (pagesOf(ev).some((p) => p.footprint)) {
      const events = map.events.map((e) => e.id !== ev.id ? e : { ...e, pages: (e.pages ?? []).map((p) => { const { footprint: _f, ...rest } = p as typeof p & { footprint?: unknown }; return rest as typeof p; }) });
      run.ctx.project = { ...snapshot, maps: { ...snapshot.maps, [mapId]: { ...map, events } } };
    }
    repairEventReach(run, mapId, [ev.id], new Map([[ev.id, [host.words]]]));
    let now = run.ctx.project.maps[mapId]!.events.find((e) => e.id === ev.id)!;
    if (!onCells(run.ctx.project.maps[mapId]!, now, cells)) {
      const cur = run.ctx.project.maps[mapId]!;
      const nearHost = (e: GameEvent) => [[0, 1], [0, -1], [1, 0], [-1, 0]].some(([dx, dy]) => cells.has((e.y + dy!) * cur.width + e.x + dx!));
      const blockers = cur.events.filter((e) => e.id !== ev.id && movable(e) && !hostMentions(nameOf(e)).length && !objectAt(cur, e) && nearHost(e));
      if (blockers.length) {
        const ids = new Set(blockers.map((e) => e.id));
        run.ctx.project = { ...run.ctx.project, maps: { ...run.ctx.project.maps, [mapId]: { ...cur, events: cur.events.filter((e) => !ids.has(e.id)) } } };
        repairEventReach(run, mapId, [ev.id], new Map([[ev.id, [host.words]]]));
        const after = run.ctx.project.maps[mapId]!;
        run.ctx.project = { ...run.ctx.project, maps: { ...run.ctx.project.maps, [mapId]: { ...after, events: [...after.events, ...blockers] } } };
        const moved = repairEventReach(run, mapId, [...ids]);
        now = run.ctx.project.maps[mapId]!.events.find((e) => e.id === ev.id)!;
        if (onCells(run.ctx.project.maps[mapId]!, now, cells) && !unreachableEvents(run.ctx.project, mapId).some((id) => ids.has(id) || id === ev.id) && !moved.stuck.length) {
          notes.push(`이름: 앞을 막던 ${blockers.map((b) => `「${nameOf(b)}」`).join("·")} 옮김(${moved.moved.join(", ")})`);
        } else { run.ctx.project = snapshot; continue; }
      }
    }
    if (onCells(run.ctx.project.maps[mapId]!, now, cells)) notes.push(`이름: 「${nameOf(ev)}」 (${before.x},${before.y})→(${now.x},${now.y}) ${host.word} 위`);
    else run.ctx.project = snapshot;
  }
  return notes;
}

/**
 * 앞 판 경로 빌드가 남긴 죽은 단서 고리를 걷어 낸다 — 경로 빌더 이벤트(ev_chain_*, 봉인 문 제외)이면서 지금 청사진 단계 이벤트가 아니고,
 * 켜는 스위치·주는 아이템을 다른 어떤 이벤트·공통 이벤트도 받지 않으며, 엔딩·이동·전투가 없는 것.
 */
export function dropStaleChainClues(project0: Project): { project: Project; notes: string[] } {
  const bp = project0.gameBlueprint;
  if (!bp?.steps?.length) return { project: project0, notes: [] };
  const norm = (s: string) => s.split(" ").filter(Boolean).join("").toLowerCase();
  const stepNames = new Set(bp.steps.map((s) => norm(s.event)));
  const all = Object.values(project0.maps).flatMap((m) => (m.events ?? []).map((e) => ({ m, e })));
  const taken = new Map<string, Set<string>>();
  for (const { e } of all) taken.set(e.id, takesOf(e));
  const common = JSON.stringify((project0 as { commonEvents?: unknown }).commonEvents ?? {});
  const drop = new Map<string, Set<string>>();
  const notes: string[] = [];
  for (const { m, e } of all) {
    if (!e.id.startsWith("ev_chain_") || e.id.startsWith("ev_chain_seal_")) continue;
    if (stepNames.has(norm(nameOf(e))) || stepNames.has(norm(e.id))) continue;
    let hasKeepKind = false;
    for (const p of pagesOf(e)) walk(p.commands, (c) => { if (typeof c.kind === "string" && KEEP_CHAIN_KINDS.has(c.kind)) hasKeepKind = true; });
    if (hasKeepKind) continue;
    const g = givesOf(e);
    const ids = [...g.switches, ...g.items];
    if (!ids.length) continue;
    if (ids.some((id) => common.includes(`"${id}"`) || all.some(({ e: o }) => o.id !== e.id && taken.get(o.id)!.has(id)))) continue;
    (drop.get(m.id) ?? drop.set(m.id, new Set()).get(m.id)!).add(e.id);
    notes.push(`「${nameOf(e) || e.id}」(${e.x},${e.y})`);
  }
  if (!drop.size) return { project: project0, notes };
  const maps = { ...project0.maps };
  for (const [mapId, ids] of drop) maps[mapId] = { ...maps[mapId]!, events: maps[mapId]!.events.filter((e) => !ids.has(e.id)) };
  return { project: { ...project0, maps }, notes };
}
