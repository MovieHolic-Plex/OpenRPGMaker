// 청사진 경로의 문 — 열쇠로 여는 입구 잠그기(gateKeyedEntrances), 도착하면 켜지는 단계(gateEntrySteps), 잠긴 문 글이 다음 단서를 가리키게(pointLockedPagesIn), 단계 순서대로 문 잠그기(lockStepOrderDoorsIn).
import type { GameMap, Project } from "@/project/types";
import type { BuildRun } from "../shared/types";
import { eventGives } from "./blueprint";
import { bearingWord, landmarkWord } from "../judge/objectiveWhere";
import { norm, sameName, mapFor, josa, towardJosa, RawPage } from "./blueprintPathNames";

/** 이벤트 페이지들이 옮겨 가는 맵 id. */
function transfersTo(value: unknown, out: Set<string>): Set<string> {
  if (Array.isArray(value)) { for (const v of value) transfersTo(v, out); return out; }
  if (!value || typeof value !== "object") return out;
  const record = value as Record<string, unknown>;
  if (record.kind === "transfer" && typeof record.mapId === "string") out.add(record.mapId);
  for (const child of Object.values(record)) if (child && typeof child === "object") transfersTo(child, out);
  return out;
}

/** 청사진 needs 가 실제 아이템을 가리키면 앞 맵 → 그 단계 맵 문을 그 아이템으로 잠근다(잠긴 페이지 + 아이템이 있을 때의 원래 페이지). 이미 잠갔으면 그대로. */
export function gateKeyedEntrances(run: BuildRun): string[] {
  const project = run.ctx.project;
  const bp = project.gameBlueprint;
  if (!bp) return [];
  const notes: string[] = [];
  bp.steps.forEach((step, k) => {
    if (k === 0) return;
    const need = step.needs?.trim();
    if (!need) return;
    const here = mapFor(run.ctx.project, step.place);
    const prev = mapFor(run.ctx.project, bp.steps[k - 1]!.place);
    if (!here || !prev || here.id === prev.id) return;
    const item = run.ctx.project.database.items.find((i) => i.id === need || sameName(i.name ?? "", need));
    if (!item) return;
    for (const gate of prev.events ?? []) {
      const pages = gate.pages ?? [];
      if (!pages.length || !transfersTo(pages, new Set()).has(here.id)) continue;
      if (pages.some((p) => (p.conditions ?? []).some((c) => (c as { kind?: string; itemId?: string }).kind === "item" && (c as { itemId?: string }).itemId === item.id))) continue;
      const first = pages[0]!;
      const locked = { ...structuredClone(first), id: `${first.id ?? "p"}_locked`, name: "잠김", conditions: [], commands: [{ kind: "text", body: `${need}${josa(need, "이", "가")} 있어야 들어갈 수 있을 것 같다.` }] };
      const open = pages.map((p) => ({ ...structuredClone(p), conditions: [...(p.conditions ?? []), { kind: "item", itemId: item.id, present: true }] }));
      const event = { ...structuredClone(gate), pages: [locked, ...open] };
      if (run.call("upsert_event", { mapId: prev.id, event: event as unknown as Record<string, unknown>, replacePages: true }).ok) notes.push(`${prev.name ?? prev.id} → ${here.name ?? here.id} 문(${gate.x},${gate.y})을 「${need}」로 잠갔다`);
    }
  });
  return notes;
}

/** 명령 나무에서 그 맵으로 옮기는 첫 칸. */
function transferArrival(value: unknown, mapId: string): { x: number; y: number } | undefined {
  if (Array.isArray(value)) { for (const v of value) { const hit = transferArrival(v, mapId); if (hit) return hit; } return undefined; }
  if (!value || typeof value !== "object") return undefined;
  const record = value as Record<string, unknown>;
  if (record.kind === "transfer" && record.mapId === mapId && typeof record.x === "number" && typeof record.y === "number") return { x: record.x, y: record.y };
  for (const child of Object.values(record)) if (child && typeof child === "object") { const hit = transferArrival(child, mapId); if (hit) return hit; }
  return undefined;
}

/** 다음 맵으로 이어지는 퍼즐·관문 단계가 켜는 스위치로 다른 입구 문을 잠근다. 결정적·되풀이 안전. */
export function gateEntrySteps(run: BuildRun): string[] {
  const bp = run.ctx.project.gameBlueprint;
  if (!bp) return [];
  const notes: string[] = [];
  const findEvent = (ref: string) => {
    for (const map of Object.values(run.ctx.project.maps)) {
      const ev = (map.events ?? []).find((e) => e.id === ref) ?? (map.events ?? []).find((e) => norm(String((e as { name?: string }).name ?? "")) === norm(ref));
      if (ev) return { map, ev };
    }
    for (const map of Object.values(run.ctx.project.maps)) {
      const ev = (map.events ?? []).find((e) => !e.id.startsWith("ev_objective") && sameName(String((e as { name?: string }).name ?? ""), ref));
      if (ev) return { map, ev };
    }
    return undefined;
  };
  bp.steps.forEach((step, k) => {
    const nextStep = bp.steps[k + 1];
    if (!nextStep || step.kind !== "puzzle") return;
    const cur = findEvent(step.event);
    const nxt = findEvent(nextStep.event);
    if (!cur || !nxt || cur.map.id === nxt.map.id) return;
    const target = nxt.map;
    const pages = (cur.ev.pages ?? []) as unknown as RawPage[];
    const setsOf = (page: RawPage): string[] => {
      const out: string[] = [];
      const walk = (value: unknown): void => {
        if (Array.isArray(value)) { value.forEach(walk); return; }
        if (!value || typeof value !== "object") return;
        const r = value as Record<string, unknown>;
        if (r.kind === "setSwitch" && r.value === true && typeof r.switchId === "string") out.push(r.switchId);
        Object.values(r).forEach((child) => { if (child && typeof child === "object") walk(child); });
      };
      walk(page.commands ?? []);
      return out;
    };
    const readByNext = new Set<string>();
    const collectSwitches = (value: unknown): void => {
      if (Array.isArray(value)) { value.forEach(collectSwitches); return; }
      if (!value || typeof value !== "object") return;
      const r = value as Record<string, unknown>;
      if (typeof r.switchId === "string") readByNext.add(r.switchId);
      for (const child of Object.values(r)) if (child && typeof child === "object") collectSwitches(child);
    };
    collectSwitches(nxt.ev.pages ?? []);
    const milestone = pages.find((page) => setsOf(page).some((id) => readByNext.has(id))) ?? pages.find((page) => setsOf(page).length > 0);
    if (!milestone) return;
    const sw = setsOf(milestone).find((id) => readByNext.has(id)) ?? setsOf(milestone)[0]!;
    // 다음 맵으로 들어가는 문들(다음 맵 자신의 이벤트는 빼고) — 들어오는 자리는 첫 문의 옮기기 칸.
    const doors: { map: GameMap; ev: GameMap["events"][number] }[] = [];
    let arrival: { x: number; y: number } | undefined;
    for (const map of Object.values(run.ctx.project.maps)) {
      if (map.id === target.id) continue;
      for (const ev of map.events ?? []) {
        if (ev.id === cur.ev.id || !transfersTo(ev.pages ?? [], new Set()).has(target.id)) continue;
        doors.push({ map, ev });
        if (!arrival) {
          arrival = transferArrival(ev.pages ?? [], target.id);
        }
      }
    }
    for (const door of doors) {
      const dpages = (door.ev.pages ?? []) as unknown as RawPage[];
      if (!dpages.length || dpages.some((p) => (p.conditions ?? []).some((c) => (c as { switchId?: string }).switchId === sw))) continue;
      const first = dpages[0]!;
      const body = door.map.id === cur.map.id ? "문이 굳게 닫혀 있다." : `아직 이 길은 닫혀 있다. ${cur.map.name ?? ""}에서 길을 열어야 할 것 같다.`.replace("  ", " ");
      const locked = { ...structuredClone(first), id: `${String(first.id ?? "p")}_shut`, name: "닫힘", conditions: [], commands: [{ kind: "text", body }] };
      const open = dpages.map((p) => ({ ...structuredClone(p), conditions: [...(p.conditions ?? []), { kind: "switch", switchId: sw, value: true }] }));
      if (run.call("upsert_event", { mapId: door.map.id, event: { ...structuredClone(door.ev), pages: [locked, ...open] } as unknown as Record<string, unknown>, replacePages: true }).ok)
        notes.push(`${door.map.name ?? door.map.id} → ${target.name ?? target.id} 문(${door.ev.x},${door.ev.y})을 「${step.event}」 뒤에만 열리게 했다`);
    }
    const hereHasDoor = doors.some((d) => d.map.id === cur.map.id);
    if (!hereHasDoor && arrival && !transfersTo(milestone.commands ?? [], new Set()).has(target.id)) {
      const index = pages.indexOf(milestone);
      const moved = pages.map((page, i) => i === index ? { ...structuredClone(page), commands: [...(page.commands ?? []), { kind: "transfer", mapId: target.id, x: arrival!.x, y: arrival!.y, fade: "black" }] } : structuredClone(page));
      if (run.call("upsert_event", { mapId: cur.map.id, event: { ...structuredClone(cur.ev), pages: moved } as unknown as Record<string, unknown>, replacePages: true }).ok)
        notes.push(`「${String((cur.ev as { name?: string }).name ?? cur.ev.id)}」 이 문을 연 뒤 ${target.name ?? target.id}(${arrival.x},${arrival.y})로 옮긴다`);
    }
  });
  return notes;
}

/**
 * 잠긴 조사 대사가 무엇을 먼저 해야 하는지 말하게 한다 — 대사만 있는 조건 없는 페이지(잠김)와 스위치·아이템 조건 페이지(열림)를 가진
 * 이벤트에서, 그 조건을 켜는·주는 이벤트가 한 곳뿐이고 잠김 대사가 그 이름을 말하지 않으면 「먼저 <자리> 「그 이벤트」…」 한 줄을 덧붙인다.
 * 왜(2026-10-29 vm3 판정): argon 추리 「열린 창문」은 「아직 조사할 필요가 없다」만 되풀이해 앞 단계(여관 주인)를 몰랐고,
 * deepseek jrpg 계단은 「동굴 안쪽의 봉인을 먼저 풀어야」라 했지만 봉인은 계단 바로 옆 투명 칸이었다. 보스 잠김 대사(orderStepBattlesIn)와 같은 방식.
 */
export function pointLockedPagesIn(project: Project): string[] {
  type Ev = GameMap["events"][number];
  type Cmd = { kind?: string; body?: string; switchId?: string; itemId?: string; value?: unknown; op?: string; amount?: number };
  const notes: string[] = [];
  // 청사진으로 지은 게임은 단계마다 「현재 목표」 줄이 다음 할 일과 자리를 말한다 — 잠긴 글에 «먼저 …» 를 덧붙이지 않는다.
  // 왜(2026-11-15 확인 빌드 r5): 이름 없이 뜬 등대 문에서 플레이어는 목표 줄로 길을 찾았고, «먼저 쉼터 결정 서쪽의 「창고 자물쇠」를 살펴보자» 는 쉼터 수정을 길잡이로 삼았다.
  if (project.gameBlueprint?.steps?.length) return notes;
  const all: { map: GameMap; ev: Ev }[] = Object.values(project.maps).flatMap((map) => (map.events ?? []).map((ev) => ({ map, ev })));
  const cmdsOf = (ev: Ev): Cmd[] => {
    const out: Cmd[] = [];
    const visit = (node: unknown): void => {
      if (Array.isArray(node)) { node.forEach(visit); return; }
      if (!node || typeof node !== "object") return;
      const c = node as Cmd & Record<string, unknown>;
      if (typeof c.kind === "string") out.push(c);
      for (const v of Object.values(c)) if (v && typeof v === "object") visit(v);
    };
    for (const page of ev.pages ?? []) visit(page.commands);
    return out;
  };
  const setters = (kind: "switch" | "item", id: string) => all.filter((r) => cmdsOf(r.ev).some((c) => kind === "switch" ? c.kind === "setSwitch" && c.switchId === id && c.value !== false : c.kind === "changeItem" && c.itemId === id && (c.op === undefined || c.op === "+=") && (c.amount ?? 1) > 0));
  const TEXT_ONLY = new Set(["text", "changeFace", "wait", "playSe", "showBalloon"]);
  const named = (ev: Ev) => String((ev as { name?: string }).name ?? "").trim();
  const stepIds = new Set((project.gameBlueprint?.steps ?? []).flatMap((step) => all.filter((r) => r.ev.id === step.event || norm(named(r.ev)) === norm(step.event)).map((r) => r.ev.id)));
  const PROGRESS_KINDS = new Set(["transfer", "setSwitch", "changeItem", "battleProcessing", "triggerEnding"]);
  const hasProgressCmd = (list: unknown): boolean => {
    if (Array.isArray(list)) return list.some(hasProgressCmd);
    if (!list || typeof list !== "object") return false;
    const rec = list as Record<string, unknown>;
    if (typeof rec.kind === "string" && PROGRESS_KINDS.has(rec.kind)) return true;
    return Object.values(rec).some((v) => v && typeof v === "object" && hasProgressCmd(v));
  };
  // 사물 칩(문·상자·철창 — Object 시트)은 사람이 아니다.
  const person = (ev: Ev) => (ev.pages ?? []).some((p) => { const g = (p.graphic ?? {}) as { sprite?: { id?: unknown }; appearanceId?: unknown; transparent?: boolean }; const sid = String(g.sprite?.id ?? "").toLowerCase(); return g.transparent !== true && (Boolean(g.appearanceId) || (Boolean(g.sprite) && !sid.includes("object"))); });
  for (const { map, ev } of all) {
    const pages = (ev.pages ?? []) as unknown as RawPage[];
    if (pages.length < 2) continue;
    const lockedAt = pages.findIndex((p) => !(p.conditions ?? []).length && (p.commands ?? []).length > 0 && ((p.commands ?? []) as Cmd[]).every((c) => TEXT_ONLY.has(String(c.kind))) && ((p.commands ?? []) as Cmd[]).some((c) => c.kind === "text"));
    if (lockedAt < 0) continue;
    const open = pages.find((p, i) => i > lockedAt && (p.conditions ?? []).length > 0);
    const need: { kind: "switch" | "item"; id: string }[] = ((open?.conditions ?? []) as { kind?: string; switchId?: string; itemId?: string; value?: unknown; present?: unknown }[])
      .flatMap((c): { kind: "switch" | "item"; id: string }[] => c.kind === "switch" && c.switchId && c.value !== false ? [{ kind: "switch", id: c.switchId }] : c.kind === "item" && c.itemId && c.present !== false ? [{ kind: "item", id: c.itemId }] : []);
    if (need.length !== 1) continue;
    // 열림 페이지가 실제로 길을 여는 것(옮기기·켜기·주기·싸움·엔딩)만 — 인물의 진행별 잡담(대사만 바뀌는 페이지)에는 덧붙이지 않는다.
    if (!hasProgressCmd(pages.slice(lockedAt + 1).map((p) => p.commands ?? []))) continue;
    if (person(ev) && !stepIds.has(ev.id)) continue;
    const by = setters(need[0]!.kind, need[0]!.id).filter((r) => r.ev.id !== ev.id);
    if (by.length !== 1) continue;
    const src = by[0]!;
    if (cmdsOf(src.ev).some((c) => c.kind === "battleProcessing")) continue;
    const name = named(src.ev);
    if (!name || name.startsWith("ev_")) continue;
    const texts = ((pages[lockedAt]!.commands ?? []) as Cmd[]).filter((c) => c.kind === "text");
    // 말하는 사람의 대사(용의자 첫 탐문 등)는 잠김 안내가 아니다 — 명시적 speaker 필드로 판별.
    if (texts.some((c) => typeof (c as { speaker?: unknown }).speaker === "string" && String((c as { speaker?: unknown }).speaker).trim()) || String(pages[lockedAt]!.name ?? "").endsWith(" · 탐문")) continue;
    // 인물은 말하는 이름으로(이벤트 이름이 「촌장의 부탁」 같은 일 제목이면 「촌장 보른」).
    const speakers = cmdsOf(src.ev).flatMap((c) => typeof (c as { speaker?: unknown }).speaker === "string" && (c as { speaker: string }).speaker.trim() ? [(c as { speaker: string }).speaker.trim()] : []);
    const speaker = speakers.sort((a, b) => speakers.filter((x) => x === b).length - speakers.filter((x) => x === a).length)[0];
    const mentioned = texts.some((c) => norm(String(c.body ?? "")).includes(norm(name)) || (speaker && norm(String(c.body ?? "")).includes(norm(speaker))));
    if (mentioned) continue;
    // 물건은 눈에 띄는 것에 기대어(「회복의 샘 서쪽」), 사람은 방위로.
    const spot = landmarkWord(project, src.map, src.ev.x, src.ev.y, [src.ev.id, ev.id]);
    const where = (src.map.id === map.id
      ? (person(src.ev) ? `${bearingWord({ x: ev.x, y: ev.y }, { x: src.ev.x, y: src.ev.y })}의 ` : `${spot}의 `)
      : `${src.map.name ?? src.map.id}${person(src.ev) ? "" : ` ${spot}`}의 `);
    const line = person(src.ev) ? `먼저 ${where}「${speaker ?? name}」에게 말을 걸어 보자.` : `먼저 ${where}「${name}」${josa(name, "을", "를")} 살펴보자.`;
    const next = structuredClone(pages);
    (next[lockedAt]!.commands as Cmd[]).push({ kind: "text", body: line });
    map.events = map.events.map((e) => e.id === ev.id ? { ...e, pages: next as unknown as typeof e.pages } : e);
    notes.push(`「${named(ev) || ev.id}」 잠김 대사가 「${name}」 을 가리킨다`);
  }
  return notes;
}

/**
 * 잠긴 조사 대사가 실제 조건이 아닌 다른 단계를 먼저 하라고 하면 그 줄을 뺀다(앞선 빌드가 지은 것 — 지금 빌드는 조건이 바뀐 고리에 모델의 잠김 글을 쓰지 않는다).
 * 본 것: 수호자를 쓰러뜨린 뒤에도 봉인이 「수호자의 시험을 먼저 통과해야 한다」 고 했다 — 봉인의 조건은 함수가 끼운 번호 쪽지였다.
 * 판정: 잠김 줄이 다른 청사진 단계의 사람·사물 이름(머리 낱말)을 담고, 실제로 그 조건을 켜는 이벤트의 이름은 담지 않는다. 뺀 뒤의 안내는 pointLockedPagesIn 이 붙인다.
 */
export function dropWrongPrerequisiteLinesIn(project: Project): string[] {
  type Ev = GameMap["events"][number];
  type Cmd = { kind?: string; body?: string; switchId?: string; itemId?: string; value?: unknown };
  const notes: string[] = [];
  const steps = project.gameBlueprint?.steps ?? [];
  if (!steps.length) return notes;
  const all: { map: GameMap; ev: Ev }[] = Object.values(project.maps).flatMap((map) => (map.events ?? []).map((ev) => ({ map, ev })));
  const named = (ev: Ev) => String((ev as { name?: string }).name ?? "").trim();
  const flat = (text: string) => norm(text);
  const head = (name: string) => flat(name.trim().split(" ").filter(Boolean).at(-1) ?? "");
  const sets = (ev: Ev, cond: Cmd): boolean => JSON.stringify(ev.pages ?? []).includes(cond.switchId ? `"kind":"setSwitch","switchId":"${cond.switchId}","value":true` : `"itemId":"${String(cond.itemId)}"`);
  for (const { map, ev } of all) {
    const pages = (ev.pages ?? []) as unknown as RawPage[];
    const lockedAt = pages.findIndex((p) => !(p.conditions ?? []).length && (p.commands ?? []).length > 0 && ((p.commands ?? []) as Cmd[]).every((c) => c.kind === "text"));
    const open = lockedAt < 0 ? undefined : pages.find((p, i) => i > lockedAt && (p.conditions ?? []).length === 1);
    const cond = (open?.conditions?.[0] ?? {}) as Cmd;
    if (!open || !(cond.switchId || cond.itemId)) continue;
    const setters = all.filter((r) => r.ev.id !== ev.id && sets(r.ev, cond));
    if (setters.length !== 1) continue;
    const setter = head(named(setters[0]!.ev));
    const others = steps.map((st) => head(st.who?.trim() || st.event)).filter((h) => h.length >= 2 && h !== setter && !flat(named(setters[0]!.ev)).includes(h) && !flat(named(ev)).includes(h));
    const commands = (pages[lockedAt]!.commands ?? []) as Cmd[];
    const wrong = (c: Cmd) => { const raw = String(c.body ?? "").trim(); const body = flat(raw); return c.kind === "text" && !raw.startsWith("먼저") && others.some((h) => body.includes(h)) && !(setter.length >= 2 && body.includes(setter)); };
    if (!commands.some(wrong)) continue;
    const kept = commands.filter((c) => !wrong(c));
    // 남는 줄이 없으면 그 조건에서 지은 한 줄을 둔다(빈 잠김 페이지는 «눌러도 아무 일 없음» 이다).
    const next = structuredClone(pages);
    next[lockedAt]!.commands = (kept.length ? kept : [{ kind: "text", body: "아직은 손댈 수 없다." }]) as RawPage["commands"];
    map.events = map.events.map((e) => e.id === ev.id ? { ...e, pages: next as unknown as typeof e.pages } : e);
    notes.push(`「${named(ev) || ev.id}」 잠김 대사에서 실제 조건(「${named(setters[0]!.ev)}」)이 아닌 단계를 말하는 줄을 뺌`);
  }
  return notes;
}

/**
 * 단계 순서 문 잠금 — 청사진 단계 k(맵 A) 다음 단계 k+1 이 다른 맵 B 에 있으면, A 에서 B 로 가는 문·계단을 단계 k 가 켜는(주는) 것으로 잠근다.
 * 왜(2026-10-29 vm5 deepseek jrpg): 지하 1층 계단은 「봉인된 동굴 문」 스위치로만 열려 「빛의 검」(같은 층 제단)을 뽑기 전에 지하 2층으로 내려가졌고,
 * 판정자는 2층에서 제단·옥좌를 찾다 시간이 다 갔다. 마을 서쪽 길 끝 출구도 조건 없는 첫 페이지가 옮겨 열쇠 없이 동굴에 들어가졌다
 * (모델이 열쇠 조건 페이지를 뒤에 두었을 뿐). 열쇠 관문(gateKeyedEntrances)·들어가기 단계(gateEntrySteps)는 경로를 다시 지을 때만 돌고
 * 「들어간다」 낱말·열쇠 낱말에 묶여 있어, 끝맺음에서 낱말 없이 단계 순서만 보고 건다.
 *  - 잠그는 것은 다음 단계 이벤트가 조건으로 읽는 스위치·아이템 중 단계 k 이벤트가 켜는·주는 것(없으면 건너뜀).
 *  - 단계 0..k 중 하나라도 B 에 있으면(B 를 앞서 지나야 하면) 건너뛴다. 시작 맵에서 B 를 거치지 않고 A 에 닿지 못해도 건너뛴다.
 *  - B 로 옮기는 페이지마다, 같은 조건의 「닫힘」 페이지를 바로 앞에 두고 원래 페이지에 그 조건을 더한다(뒤 페이지가 이긴다).
 * 결정적·되풀이 안전(이미 그 조건이 있는 페이지는 건드리지 않는다).
 */
export function lockStepOrderDoorsIn(project: Project): string[] {
  const bp = project.gameBlueprint;
  if (!bp) return [];
  type Ev = GameMap["events"][number];
  type Cond = { kind?: string; switchId?: string; itemId?: string; value?: unknown; present?: unknown };
  const notes: string[] = [];
  const all: { map: GameMap; ev: Ev }[] = Object.values(project.maps).flatMap((map) => (map.events ?? []).map((ev) => ({ map, ev })));
  const named = (ev: Ev) => String((ev as { name?: string }).name ?? "").trim();
  const stepEvents = bp.steps.map((step) => all.find((r) => r.ev.id === step.event) ?? all.find((r) => norm(named(r.ev)) === norm(step.event)) ?? all.find((r) => !r.ev.id.startsWith("ev_objective") && sameName(named(r.ev), step.event)));
  /** 시작 맵에서 B 를 거치지 않고 닿는 맵들. */
  const reachWithout = (avoid: string): Set<string> => {
    const seen = new Set<string>([project.startMapId]);
    const queue = [project.startMapId];
    for (let i = 0; i < queue.length; i += 1) {
      const map = project.maps[queue[i]!];
      if (!map) continue;
      for (const ev of map.events ?? []) for (const id of transfersTo(ev.pages ?? [], new Set())) {
        if (id === avoid || seen.has(id) || !project.maps[id]) continue;
        seen.add(id);
        queue.push(id);
      }
    }
    return seen;
  };
  const condHas = (page: RawPage, c: Cond) => ((page.conditions ?? []) as Cond[]).some((x) => x.kind === c.kind && (c.kind === "switch" ? x.switchId === c.switchId && x.value !== false : x.itemId === c.itemId && x.present !== false));
  bp.steps.forEach((step, k) => {
    const cur = stepEvents[k];
    const nxt = stepEvents[k + 1];
    if (!cur || !nxt || cur.map.id === nxt.map.id) return;
    const target = nxt.map;
    if (stepEvents.slice(0, k + 1).some((r) => r?.map.id === target.id)) return;
    if (!reachWithout(target.id).has(cur.map.id)) return;
    // 시작 맵·앞 단계로 가는 길목(허브 홀)은 잠그지 않는다 — 모든 앞 단계 맵이 B 를 거치지 않고 닿아야 한다
    // (vm3 deepseek 방탈출: 마지막 단계가 현관 홀이라 응접실→홀 문까지 잠그면 서재로 못 간다).
    const others = target.id === project.startMapId || stepEvents.slice(0, k + 1).some((r) => r && !reachWithout(target.id).has(r.map.id)) ? new Set([cur.map.id]) : undefined;
    // 단계가 넘기는 것(지을 때 적어 둔 built 의 스위치·물건)만 문의 조건이 된다 — 그 이벤트가 켜는 다른 스위치(곁가지 퀘스트의 단계 스위치)는 길의 순서가 아니다.
    // 왜(2026-11-13 r3b-fun): 대장장이(2단계)와 여관 주인(3단계)에 곁가지 퀘스트의 페이지가 붙자 여관 문이 그 퀘스트 스위치를 기다렸다 —
    // 퀘스트는 여관 안에서 시작돼 문이 영영 안 열렸고(«끝까지 플레이 불가»), 모델이 문을 손으로 다시 쓰는 데 세 턴을 썼다.
    const all = eventGives(project, cur.ev);
    const own = step.built?.switchId || step.built?.itemId ? { switches: all.switches.filter((id) => id === step.built!.switchId), items: all.items.filter((id) => id === step.built!.itemId) } : undefined;
    const gives = own && (own.switches.length || own.items.length) ? own : all;
    const reads = ((nxt.ev.pages ?? []) as unknown as RawPage[]).flatMap((p) => (p.conditions ?? []) as Cond[]);
    const readSwitch = reads.find((c) => c.kind === "switch" && c.value !== false && c.switchId && gives.switches.includes(c.switchId));
    const readItem = reads.find((c) => c.kind === "item" && c.present !== false && c.itemId && gives.items.includes(c.itemId));
    const cond: Cond | undefined = readSwitch ? { kind: "switch", switchId: readSwitch.switchId, value: true } : readItem ? { kind: "item", itemId: readItem.itemId, present: true } : undefined;
    if (!cond) return;
    const itemName = cond.kind === "item" ? String(project.database.items.find((i) => i.id === cond.itemId)?.name ?? "").trim() : "";
    // 단계 k 맵의 문뿐 아니라 B 로 가는 모든 맵의 문을 잠근다 — 2026-10-29 vm3 argon jrpg: 단계 1(결계 해제)은 동굴, 단계 2(최후의 결전)는 옥좌인데
    // 마을 서쪽 가장자리 (0,20)이 조건 없이 옥좌로 옮겨 동굴·결계를 건너뛰었다(동굴 문만 잠갔다).
    for (const doorMap of Object.values(project.maps)) for (const door of doorMap.events ?? []) {
      if (doorMap.id === target.id || door.id === cur.ev.id || (others && !others.has(doorMap.id))) continue;
      const pages = (door.pages ?? []) as unknown as RawPage[];
      if (!pages.some((p) => transfersTo(p.commands ?? [], new Set()).has(target.id) && !condHas(p, cond))) continue;
      const place = String(target.name ?? "").trim();
      // 길목은 «왜 아직인가» 만 말한다 — 누구를 만나고 무엇을 찾을지는 목표 줄이 말한다(앞 단계가 싸움이든 사람이든).
      const body = itemName ? `${itemName}${josa(itemName, "이", "가")} 있어야 이 길로 갈 수 있을 것 같다.` : place ? `아직 ${place}${towardJosa(place)} 갈 때가 아니다.` : "아직 이 길로 갈 때가 아니다.";
      const next: RawPage[] = [];
      pages.forEach((p, i) => {
        if (!transfersTo(p.commands ?? [], new Set()).has(target.id) || condHas(p, cond)) { next.push(structuredClone(p)); return; }
        next.push({ ...structuredClone(p), id: `${String(p.id ?? `p${i}`)}_order`, name: "닫힘", commands: [{ kind: "text", body }] });
        next.push({ ...structuredClone(p), conditions: [...(p.conditions ?? []), cond] });
      });
      doorMap.events = doorMap.events.map((e) => e.id === door.id ? { ...e, pages: next as unknown as typeof e.pages } : e);
      notes.push(`${doorMap.name ?? doorMap.id} → ${target.name ?? target.id} (${door.x},${door.y})를 「${named(cur.ev) || step.event}」 뒤에만 열리게`);
    }
  });
  return notes;
}
