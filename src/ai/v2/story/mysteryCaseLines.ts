// 추리 사건의 대사 — 이름·지목·용의자 심문 필수(requireInterrogation). LLM 대사 본문을 정규식으로 재작성하지 않는다.
import type { Command, GameEvent, Project } from "@/project/types";
import { withWhere } from "../judge/objectiveWhere";
import type { BuildRun } from "../shared/types";
import { Obj, hash, nameOf, visiblePerson, walkCommands, ACCUSE_PROMPT } from "./mysteryCaseRead";

const SKIP_ACCUSE_OPTION = "아직 모르겠다";

export function alignCulpritLines(_run: BuildRun): string[] {
  return [];
}

/** 아이템 이름을 바꾸고 대사 속 『옛 이름』을 새 이름으로 치환한다. */
export function renameItemEverywhere(run: BuildRun, item: Project["database"]["items"][number], name: string): void {
  const old = String(item.name ?? "");
  run.call("upsert_item", { item: { ...structuredClone(item), name } });
  if (!old || old === name) return;
  const maps = Object.fromEntries(Object.entries(run.ctx.project.maps).map(([mid, m]) => {
    const json = JSON.stringify(m.events ?? []);
    if (!json.includes(`『${old}』`)) return [mid, m];
    const next = json.split(`『${old}』`).join(`『${name}』`);
    return [mid, { ...m, events: JSON.parse(next) }];
  }));
  run.ctx.project = { ...run.ctx.project, maps } as Project;
}

export function alignEvidenceToText(_run: BuildRun): string[] {
  return [];
}

/**
 * 지목 자리 이름이 기계적 이벤트 ID(ev_…)로 노출됐으면 「범인 지목」으로 고치고, 지름길을 닫고 남은 빈 투명 칸을 지운다.
 */
export function polishCaseNames(run: BuildRun): string[] {
  const notes: string[] = [];
  let gate: { mapId: string; ev: GameEvent } | undefined;
  for (const map of Object.values(run.ctx.project.maps)) for (const ev of map.events ?? []) for (const pg of ev.pages ?? []) walkCommands(pg.commands, (c) => { if (!gate && c.kind === "choices" && c.prompt === ACCUSE_PROMPT) gate = { mapId: map.id, ev }; });
  if (!gate) return [];
  const old = nameOf(gate.ev);
  let gateName = old && !old.startsWith("ev_") ? old : "범인 지목";
  const taken = new Set(Object.values(run.ctx.project.maps).flatMap((m) => (m.events ?? []).filter((e) => e.id !== gate!.ev.id).map(nameOf)));
  const swaps: [string, string][] = [];
  if (!visiblePerson(gate.ev) && (!old || old.startsWith("ev_")) && gateName !== "범인 지목" && !taken.has("범인 지목")) {
    if (old) swaps.push([old, "범인 지목"]);
    gateName = "범인 지목";
    run.call("upsert_event", { mapId: gate.mapId, event: { id: gate.ev.id, name: gateName } });
    notes.push(`지목 자리 「${old || gate.ev.id}」 → 「범인 지목」`);
  }
  const bp = run.ctx.project.gameBlueprint;
  const isPointerLine = (body: string) =>
    (body.startsWith("범인을 밝히려면 「") && body.endsWith("」에서 증거를 내밀고 지목하자."))
    || body.startsWith("아직 단서가 모자라다. 남은 단서 ");
  for (const map of Object.values(run.ctx.project.maps)) for (const ev of map.events ?? []) {
    if (ev.id === gate.ev.id || visiblePerson(ev) || ev.id.endsWith("_evidence")) continue;
    const pages = ev.pages ?? [];
    if (!pages.length) continue;
    const onlyPointer = pages.every((pg) => (pg.commands ?? []).length > 0 && (pg.commands ?? []).every((c) => { const o = c as unknown as Obj; return o.kind === "text" && isPointerLine(String(o.body ?? "")); }));
    if (!onlyPointer || !pages.some((pg) => (pg.commands ?? []).some((c) => String((c as unknown as Obj).body ?? "").startsWith("범인을 밝히려면")))) continue;
    if (bp?.steps.slice(0, -1).some((st) => st.event === ev.id || st.event === nameOf(ev))) continue;
    run.call("remove_event", { mapId: map.id, eventId: ev.id });
    if (nameOf(ev)) swaps.push([nameOf(ev), gateName]);
    notes.push(`지름길을 닫고 남은 빈 칸 「${nameOf(ev) || ev.id}」 지움`);
  }
  let n = 0;
  const rewriteEvents = (mapId: string, events: GameEvent[]): { changed: boolean; events: GameEvent[] } => {
    let changed = false;
    const visit = (node: unknown): unknown => {
      if (typeof node === "string") {
        let next = node;
        for (const [from, to] of swaps) if (next.includes(`「${from}」`)) next = next.split(`「${from}」`).join(`「${to}」`);
        if (next !== node) changed = true;
        return next;
      }
      if (Array.isArray(node)) {
        const mapped = node.map(visit);
        return mapped.some((v, i) => v !== node[i]) ? mapped : node;
      }
      if (!node || typeof node !== "object") return node;
      const obj = node as Obj;
      let dirty = false;
      const out: Obj = {};
      for (const [k, v] of Object.entries(obj)) {
        if (k === "message" && typeof v === "string") {
          let cur = v;
          for (const [from, to] of swaps) if (cur.includes(`「${from}」`)) cur = cur.split(`「${from}」`).join(`「${to}」`);
          const stale = swaps.some(([from]) => cur.includes(from) && from !== gateName);
          if (stale) {
            n += 1;
            const next = withWhere(run.ctx.project, mapId, `용의자들의 이야기를 듣고 「${gateName}」에서 증거를 내밀어 범인을 지목하자.`, gate!.ev.id);
            out[k] = next;
            if (next !== v) { dirty = true; changed = true; }
            continue;
          }
          out[k] = cur;
          if (cur !== v) { dirty = true; changed = true; }
          continue;
        }
        const nv = visit(v);
        out[k] = nv;
        if (nv !== v) dirty = true;
      }
      return dirty ? out : obj;
    };
    const nextEvents = visit(events) as GameEvent[];
    return { changed, events: nextEvents };
  };
  const maps = Object.fromEntries(Object.entries(run.ctx.project.maps).map(([id, m]) => {
    const res = rewriteEvents(id, m.events ?? []);
    return [id, res.changed ? { ...m, events: res.events } : m];
  }));
  run.ctx.project = { ...run.ctx.project, maps } as Project;
  if (bp) {
    const b2 = run.ctx.project.gameBlueprint!;
    const steps = b2.steps.map((st) => swaps.some(([from]) => st.event === from) ? { ...st, event: gate!.ev.id } : st);
    run.ctx.project = { ...run.ctx.project, gameBlueprint: { ...b2, steps } } as Project;
  }
  if (n) notes.push(`목표 줄 ${n}곳을 「${gateName}」 지목으로`);
  return notes;
}

/** 우리 지목 고르기의 용의자 이름(기권 보기 빼고). */
export function suspectNames(project: Project): string[] {
  const names: string[] = [];
  for (const map of Object.values(project.maps)) for (const ev of map.events ?? []) for (const pg of ev.pages ?? []) walkCommands(pg.commands, (c) => {
    if (c.kind === "choices" && c.prompt === ACCUSE_PROMPT && !names.length) {
      for (const o of (c.options ?? []) as Obj[]) {
        const t = String(o.text ?? "");
        if (t && t !== SKIP_ACCUSE_OPTION) names.push(t);
      }
    }
  });
  return names;
}

/** 지목 고르기에 나오는 용의자(사람 NPC)와 「이야기 들음」 스위치. */
export function suspectsHeard(project: Project): { name: string; mapId: string; ev: GameEvent; switchId: string }[] {
  const names = suspectNames(project);
  return names.flatMap((name) => {
    for (const map of Object.values(project.maps)) for (const ev of map.events ?? []) if (nameOf(ev) === name && visiblePerson(ev)) return [{ name, mapId: map.id, ev, switchId: `sw_case_heard_${hash(ev.id).toString(36)}` }];
    return [];
  });
}

/** 지목 전에 아직 이야기를 듣지 못한 용의자를 한 줄씩(스위치가 꺼진 사람만 — 갈래). */
export function unheardLines(project: Project): Command[] {
  return suspectsHeard(project).filter((s) => (project.switches ?? []).some((w) => (w as { id?: string }).id === s.switchId))
    .map((s) => ({ kind: "fork", condition: { kind: "switch", switchId: s.switchId, value: false }, then: [{ kind: "text", body: `· 아직 「${s.name}」의 이야기를 듣지 못했다.` }] }) as unknown as Command);
}

/**
 * 용의자 심문 필수: 용의자마다 한 번은 말을 걸어(그 사람 대사가 나오는 페이지) 「이야기 들음」을 켜야 지목 고르기가 열린다.
 */
export function requireInterrogation(run: BuildRun): string[] {
  const project = run.ctx.project;
  const suspects = suspectsHeard(project);
  if (suspects.length < 2) return [];
  const switches = ((project as unknown as { switches?: { id: string; name: string }[] }).switches ??= []);
  let marked = 0;
  for (const s of suspects) {
    if (!switches.some((w) => w.id === s.switchId)) switches.push({ id: s.switchId, name: `${s.name} 이야기 들음`.slice(0, 40) });
    const ev = run.ctx.project.maps[s.mapId]!.events.find((e) => e.id === s.ev.id)!;
    let touched = false;
    const pages = ((ev.pages ?? []) as unknown as Obj[]).map((pg) => {
      const cmds = (pg.commands ?? []) as Obj[];
      const speaks = cmds.some((c) => c.kind === "text" && (c.speaker === s.name || String(c.body ?? "").startsWith(`${s.name}:`)));
      if (!speaks || cmds.some((c) => c.kind === "setSwitch" && c.switchId === s.switchId)) return pg;
      touched = true;
      return { ...structuredClone(pg), commands: [{ kind: "setSwitch", switchId: s.switchId, value: true }, ...structuredClone(cmds)] };
    });
    if (!touched) continue;
    marked += 1;
    run.call("upsert_event", { mapId: s.mapId, replacePages: true, event: { id: ev.id, name: s.name, pages } });
  }
  let gate: { mapId: string; ev: GameEvent } | undefined;
  for (const map of Object.values(run.ctx.project.maps)) for (const ev of map.events ?? []) for (const pg of ev.pages ?? []) walkCommands(pg.commands, (c) => { if (!gate && c.kind === "choices" && c.prompt === ACCUSE_PROMPT) gate = { mapId: map.id, ev }; });
  if (!gate) return [];
  const heard = suspects.filter((s) => (run.ctx.project.maps[s.mapId]?.events ?? []).some((e) => e.id === s.ev.id && JSON.stringify(e.pages ?? []).includes(`"${s.switchId}"`)));
  if (heard.length < 2) return marked ? [`용의자 ${marked}명에 「이야기 들음」`] : [];
  const pages0 = (gate.ev.pages ?? []) as unknown as Obj[];
  const at = pages0.findIndex((pg) => JSON.stringify(pg.commands ?? []).includes(`"prompt":"${ACCUSE_PROMPT}"`));
  if (at < 0) return [];
  const page = pages0[at]!;
  const conds = (page.conditions ?? []) as Obj[];
  const need = heard.filter((s) => !conds.some((c) => c.kind === "switch" && c.switchId === s.switchId));
  if (!need.length) return [];
  const waiting: Obj = { ...structuredClone(page), id: `${String(page.id ?? gate.ev.id)}_unheard`, name: "탐문 남음", conditions: structuredClone(conds), commands: [{ kind: "text", body: "범인을 지목하기 전에 용의자들의 이야기를 모두 들어 보자." }, ...unheardLines(run.ctx.project)] };
  const gated: Obj = { ...structuredClone(page), conditions: [...structuredClone(conds), ...need.map((s) => ({ kind: "switch", switchId: s.switchId, value: true }))] };
  const pages = [...pages0.slice(0, at).filter((pg) => pg.name !== "탐문 남음"), waiting, gated, ...pages0.slice(at + 1)];
  run.call("upsert_event", { mapId: gate.mapId, replacePages: true, event: { id: gate.ev.id, ...(nameOf(gate.ev) ? { name: nameOf(gate.ev) } : {}), pages } });
  return [`용의자 심문 필수: ${heard.map((s) => s.name).join("·")}에게 한 번씩 말을 걸어야 지목이 열린다`];
}
