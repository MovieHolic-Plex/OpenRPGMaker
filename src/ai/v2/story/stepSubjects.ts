// 청사진 단계 이벤트의 «주인공»을 구조화된 단계 필드(kind·who)로 세운다.
import type { GameEvent, Project } from "@/project/types";
import type { BuildRun } from "../shared/types";
import { buildPeople } from "../place/people";
import { resolveSteps } from "./mysteryCaseRead";
import { reachableCells, unreachableEvents } from "../judge/eventReach";
import { isPassable } from "@/project/collision";

type Obj = Record<string, unknown>;

const nameOf = (ev: GameEvent) => String((ev as { name?: string }).name ?? "").trim();
const flat = (s: string) => s.replace(/[\s「」『』.,!?]/gu, "");
const isPerson = (ev: GameEvent) => (ev.pages ?? []).some((p) => { const g = (p.graphic ?? {}) as { sprite?: unknown; appearanceId?: unknown; transparent?: boolean }; return g.transparent !== true && Boolean(g.sprite || g.appearanceId); });

/** 사람 그림 하나를 고른다 — 같은 맵 빈 칸에 잠깐 세워 그림을 읽고 바로 걷는다(buildPeople 이 역할·외형으로 Actor 칩을 고른다). */
function personGraphic(run: BuildRun, mapId: string, role: string, at: { x: number; y: number }): Obj | undefined {
  const before = run.ctx.project;
  const placed = buildPeople(run, [{ role, name: `__look_${role}`, mapId, at, firstTalk: ["…"] }], mapId);
  const id = placed.eventIds?.[0]?.eventId;
  const ev = id ? run.ctx.project.maps[mapId]?.events.find((e) => e.id === id) : undefined;
  const graphic = ev?.pages?.[0]?.graphic ? structuredClone(ev.pages[0]!.graphic) as unknown as Obj : undefined;
  run.ctx.project = before;
  return graphic && !(graphic as { transparent?: boolean }).transparent ? graphic : undefined;
}

/**
 * 사람으로 세운 칸이 건물 벽·지붕(못 걷는 칸) 위면 3걸음 안의 걸어 닿는 빈 바닥으로 내린다.
 * 못 닿는 이벤트가 늘면 그 자리는 쓰지 않는다. 옮긴 자리 글(「(x,y)」) 또는 undefined.
 */
function standOffWall(run: BuildRun, mapId: string, eventId: string): string | undefined {
  const project = run.ctx.project;
  const map = project.maps[mapId];
  const ev = map?.events.find((e) => e.id === eventId);
  if (!map || !ev || isPassable(project, map, ev.x, ev.y)) return undefined;
  const reach = reachableCells(project, map);
  if (!reach) return undefined;
  const before = new Set(unreachableEvents(project, mapId));
  const taken = new Set(map.events.map((e) => e.y * map.width + e.x));
  const cands: { x: number; y: number; d: number }[] = [];
  for (let y = Math.max(0, ev.y - 3); y <= Math.min(map.height - 1, ev.y + 3); y++) for (let x = Math.max(0, ev.x - 3); x <= Math.min(map.width - 1, ev.x + 3); x++) {
    const d = Math.abs(x - ev.x) + Math.abs(y - ev.y);
    const i = y * map.width + x;
    if (d === 0 || d > 3 || !reach[i] || taken.has(i)) continue;
    cands.push({ x, y, d: d + (y < ev.y ? 1 : 0) });
  }
  cands.sort((a, b) => a.d - b.d || a.y - b.y || a.x - b.x);
  for (const c of cands) {
    const snapshot = run.ctx.project;
    const res = run.call("move_event", { mapId, eventId, x: c.x, y: c.y });
    if (res.ok && !unreachableEvents(run.ctx.project, mapId).some((id) => !before.has(id))) return `(${c.x},${c.y})`;
    run.ctx.project = snapshot;
  }
  return undefined;
}

export function settleStepSubjects(run: BuildRun): string[] {
  const project0 = run.ctx.project;
  const bp = project0.gameBlueprint;
  if (!bp) return [];
  const notes: string[] = [];
  const resolved = resolveSteps(project0);
  const renamed = new Map<string, string>();
  for (const r of resolved) {
    const last = r.k === bp.steps.length - 1;
    if (last) continue;
    const rawStep = bp.steps[r.k];
    const person = (rawStep?.kind === "talk" || rawStep?.kind === "choice") ? rawStep.who?.trim() : undefined;
    if (!person) continue;
    const map = run.ctx.project.maps[r.map.id];
    const ev = map?.events.find((e) => e.id === r.ev.id);
    if (!map || !ev) continue;
    const name = nameOf(ev);
    const twin = map.events.find((e) => e.id !== ev.id && isPerson(e) && flat(nameOf(e)).includes(flat(person)));
    if (twin) continue;
    const who = isPerson(ev) && name ? name : person;
    const pages = structuredClone(ev.pages ?? []) as unknown as Obj[];
    if (!isPerson(ev)) {
      const graphic = personGraphic(run, map.id, person, { x: ev.x, y: ev.y });
      if (graphic) {
        const trial = pages.map((p) => ({ ...p, graphic: structuredClone(graphic), priority: "same" }));
        const snapshot = run.ctx.project;
        const was = new Set(unreachableEvents(snapshot, map.id));
        run.ctx.project = { ...snapshot, maps: { ...snapshot.maps, [map.id]: { ...map, events: map.events.map((e) => e.id === ev.id ? { ...e, name: who, pages: trial as unknown as typeof e.pages } : e) } } } as Project;
        if (unreachableEvents(run.ctx.project, map.id).some((id) => !was.has(id))) run.ctx.project = snapshot;
        else {
          renamed.set(ev.id, who);
          const off = standOffWall(run, map.id, ev.id);
          notes.push(`「${name || ev.id}」 → 사람 「${who}」(${ev.x},${ev.y})${off ? ` · 벽에서 ${off} 로 내려 세움` : ""}`);
          continue;
        }
      }
    }
    if (name !== who) {
      const cur = run.ctx.project.maps[map.id]!;
      run.ctx.project = { ...run.ctx.project, maps: { ...run.ctx.project.maps, [map.id]: { ...cur, events: cur.events.map((e) => e.id === ev.id ? { ...e, name: who } : e) } } } as Project;
      renamed.set(ev.id, who);
      notes.push(`「${name || ev.id}」 → 「${who}」`);
    }
  }
  if (renamed.size) {
    const steps = bp.steps.map((step) => { const hit = resolved.find((r) => r.step.id === step.id && renamed.has(r.ev.id)); return hit ? { ...step, event: hit.ev.id } : step; });
    run.ctx.project = { ...run.ctx.project, gameBlueprint: { ...run.ctx.project.gameBlueprint!, steps } } as Project;
  }
  return notes;
}

export function dropTokenLines(_run: BuildRun): string[] {
  return [];
}
