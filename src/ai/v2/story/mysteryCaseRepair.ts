// 추리 사건 고치기 — 새어 나온 이벤트 id 이름으로, 증거를 꼭 주게, 쪽 이름표, 엔딩 지름길 막기.
import type { Command, GameEvent, Project } from "@/project/types";
import { shownToken } from "./codeClues";
import type { BuildRun } from "../shared/types";
import { Obj, nameOf, visiblePerson, walkCommands, resolveSteps, jo, ACCUSE_PROMPT } from "./mysteryCaseRead";

export function deepenCase(_run: BuildRun): string[] {
  return [];
}

/** 대사 속 「ev_npc_…」(청사진 step.event 가 id 라 그대로 적힌 이름)을 그 이벤트 이름으로. */
export function nameLeakedEventIds(run: BuildRun): string[] {
  const names = new Map(Object.values(run.ctx.project.maps).flatMap((m) => (m.events ?? []).map((ev) => [ev.id, nameOf(ev)] as const)).filter(([, n]) => n && !n.startsWith("ev_")));
  let n = 0;
  const replaceQuotedIds = (str: string): string => {
    if (!str.includes("「ev_")) return str;
    let out = str;
    for (const [evId, label] of names) {
      const needle = `「${evId}」`;
      if (!out.includes(needle)) continue;
      const parts = out.split(needle);
      n += parts.length - 1;
      out = parts.join(`「${label}」`);
    }
    return out;
  };
  const visit = (node: unknown): unknown => {
    if (typeof node === "string") return replaceQuotedIds(node);
    if (Array.isArray(node)) {
      const mapped = node.map(visit);
      return mapped.some((v, i) => v !== node[i]) ? mapped : node;
    }
    if (!node || typeof node !== "object") return node;
    const obj = node as Obj;
    let dirty = false;
    const out: Obj = {};
    for (const [k, v] of Object.entries(obj)) {
      const nv = visit(v);
      out[k] = nv;
      if (nv !== v) dirty = true;
    }
    return dirty ? out : obj;
  };
  const maps = Object.fromEntries(Object.entries(run.ctx.project.maps).map(([id, m]) => {
    const evs = m.events ?? [];
    const next = visit(evs) as GameEvent[];
    return [id, next === evs ? m : { ...m, events: next }];
  }));
  if (!n) return [];
  run.ctx.project = { ...run.ctx.project, maps } as Project;
  return [`대사 속 이벤트 id ${n}곳을 이름으로`];
}

/**
 * 지목의 증거 제시(presentItem)가 요구하는 아이템을 아무도 주지 않으면 그 단서 단계가 준다.
 */
export function ensureEvidenceGiven(run: BuildRun): string[] {
  const project = run.ctx.project;
  const bp = project.gameBlueprint;
  if (!bp) return [];
  const notes: string[] = [];
  const wanted = new Set<string>();
  for (const map of Object.values(project.maps)) for (const ev of map.events ?? []) for (const pg of ev.pages ?? []) walkCommands(pg.commands, (c) => {
    if (c.kind === "presentItem") for (const o of (c.options ?? []) as Obj[]) if (typeof o.itemId === "string" && JSON.stringify(o.branch ?? []).includes('"triggerEnding"')) wanted.add(o.itemId);
  });
  const given = (id: string) => Object.values(run.ctx.project.maps).some((m) => (m.events ?? []).some((ev) => { let g = false; for (const pg of ev.pages ?? []) walkCommands(pg.commands, (c) => { if (c.kind === "changeItem" && c.itemId === id && c.op !== "-=") g = true; }); return g; }));
  const steps = resolveSteps(project);
  const last = steps.at(-1);
  for (const id of wanted) {
    if (given(id)) continue;
    const item = run.ctx.project.database.items.find((i) => i.id === id);
    if (!item) continue;
    const token = String(item.name ?? "");
    const src = steps.find((r) => r.k < (last?.k ?? Infinity) && (r.step.gives === token || shownToken(r.step.gives) === token)) ?? steps.filter((r) => r.k < (last?.k ?? Infinity) && !visiblePerson(r.ev)).at(-1);
    if (!src) continue;
    let name = token;
    if (!name || /^[A-Za-z0-9_\-]+$/u.test(name)) {
      name = "결정적 단서";
      run.call("upsert_item", { item: { ...structuredClone(item), name } });
    }
    let added = false;
    const pages = (src.ev.pages ?? []).map((page) => {
      const commands = [...(page.commands ?? [])] as Command[];
      const at = commands.findIndex((c) => (c as unknown as Obj).kind === "setSwitch" && (c as unknown as Obj).value !== false && !String((c as unknown as Obj).switchId).includes("taken"));
      if (at < 0 || added) return structuredClone(page);
      added = true;
      commands.splice(at + 1, 0, { kind: "changeItem", itemId: id, op: "+=", amount: 1 } as unknown as Command, { kind: "text", body: `『${name}』${jo(name, "을/를")} 증거로 챙겼다.` } as unknown as Command);
      return { ...structuredClone(page), commands };
    });
    if (!added) continue;
    run.call("upsert_event", { mapId: src.map.id, replacePages: true, event: { id: src.ev.id, ...(nameOf(src.ev) ? { name: nameOf(src.ev) } : {}), pages } });
    notes.push(`지목 증거 『${name}』 를 「${nameOf(src.ev) || src.step.event}」 에서 주게 함(아무도 주지 않았다)`);
  }
  return notes;
}

/** 페이지 이름(「남은 단서 N」)이 이벤트 이름이 된 판을 되돌린다 — 구조화된 speaker 필드가 있으면 그 이름, 없으면 「수상한 사람」. */
export function repairPageNameLabels(run: BuildRun): string[] {
  const notes: string[] = [];
  for (const map of Object.values(run.ctx.project.maps)) for (const ev of map.events ?? []) {
    const name = nameOf(ev);
    if (!name.startsWith("남은 단서 ")) continue;
    const speakers: string[] = [];
    for (const pg of ev.pages ?? []) walkCommands(pg.commands, (c) => {
      if (c.kind === "text" && typeof c.speaker === "string" && c.speaker.trim()) speakers.push(c.speaker.trim());
    });
    const to = speakers[0] ?? "수상한 사람";
    run.call("upsert_event", { mapId: map.id, event: { id: ev.id, name: to } });
    const bp = run.ctx.project.gameBlueprint;
    if (bp?.steps.some((st) => st.event === name)) run.ctx.project = { ...run.ctx.project, gameBlueprint: { ...bp, steps: bp.steps.map((st) => st.event === name ? { ...st, event: ev.id } : st) } } as Project;
    notes.push(`이벤트 이름 「${name}」 → 「${to}」`);
  }
  return notes;
}

/**
 * 범인 고르기·증거 제시를 거치지 않고 같은 엔딩을 부르는 다른 이벤트(지름길)를 닫는다.
 */
export function closeEndingShortcuts(run: BuildRun): string[] {
  const project = run.ctx.project;
  const bp = project.gameBlueprint;
  if (!bp) return [];
  const endsIn = (list: unknown): string[] => { const ids: string[] = []; walkCommands(list, (c) => { if (c.kind === "triggerEnding" && typeof c.endingId === "string") ids.push(c.endingId); }); return ids; };
  const gates: { mapId: string; ev: GameEvent; endings: Set<string> }[] = [];
  for (const map of Object.values(project.maps)) for (const ev of map.events ?? []) {
    let gate = false;
    for (const pg of ev.pages ?? []) walkCommands(pg.commands, (c) => { if ((c.kind === "choices" && c.prompt === ACCUSE_PROMPT) || c.kind === "presentItem") gate = true; });
    if (gate) gates.push({ mapId: map.id, ev, endings: new Set((ev.pages ?? []).flatMap((pg) => endsIn(pg.commands))) });
  }
  const gate = gates.find((g) => g.endings.size > 0);
  if (!gate) return [];
  const gateName = nameOf(gate.ev) && !nameOf(gate.ev).startsWith("ev_") ? nameOf(gate.ev) : "범인 지목";
  const notes: string[] = [];
  let lastMoved = false;
  const lastStep = bp.steps.at(-1)!;
  for (const map of Object.values(run.ctx.project.maps)) for (const ev of map.events ?? []) {
    if (gates.some((g) => g.ev.id === ev.id)) continue;
    let touched = false;
    const pages = ((ev.pages ?? []) as unknown as Obj[]).map((pg) => {
      const hits = endsIn(pg.commands);
      if (!hits.length || !hits.some((id) => gate.endings.has(id))) return pg;
      let decides = false;
      walkCommands(pg.commands, (c) => { if (c.kind === "choices" || c.kind === "presentItem") decides = true; });
      if (decides) return pg;
      touched = true;
      const keep = ((pg.commands ?? []) as Obj[]).filter((c) => c.kind === "setSwitch" || c.kind === "changeItem" || c.kind === "setSelfSwitch");
      return { ...structuredClone(pg), commands: [{ kind: "text", body: `범인을 밝히려면 「${gateName}」에서 증거를 내밀고 지목하자.` }, ...structuredClone(keep)] };
    });
    if (!touched) continue;
    run.call("upsert_event", { mapId: map.id, replacePages: true, event: { id: ev.id, ...(nameOf(ev) ? { name: nameOf(ev) } : {}), pages } });
    notes.push(`「${nameOf(ev) || ev.id}」 의 바로 엔딩(자백)을 닫고 「${gateName}」 지목으로 보냄`);
    if (lastStep.event === ev.id || lastStep.event === nameOf(ev)) lastMoved = true;
  }
  if (lastMoved) {
    const gateMap = run.ctx.project.maps[gate.mapId];
    const steps = bp.steps.map((st, i) => i === bp.steps.length - 1 ? { ...st, event: gate.ev.id, place: gateMap?.name ?? gate.mapId } : st);
    run.ctx.project = { ...run.ctx.project, gameBlueprint: { ...run.ctx.project.gameBlueprint!, steps } } as Project;
    notes.push(`청사진 마지막 단계를 「${gateName}」 로`);
  }
  return notes;
}
