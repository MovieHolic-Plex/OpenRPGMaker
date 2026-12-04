// 추리 사건의 목표 줄 — 용의자를 다 듣기 전 목표 가르기(gateSuspectObjectives).
import type { GameEvent, Project } from "@/project/types";
import { withWhere } from "../judge/objectiveWhere";
import { isObjectiveCommand, objectiveCommand } from "../judge/objectiveCommand";
import { Obj, nameOf, walkCommands, ACCUSE_PROMPT } from "./mysteryCaseRead";
import { suspectsHeard } from "./mysteryCaseLines";
import { pendingClueChain } from "./mysteryClues";

const UNHEARD_OBJECTIVE = "아직 이야기 안 한 용의자";

const isPendingMark = (s: string): boolean => s.includes("아직 못 찾은 단서가 있다") || s.includes("의 이야기를 듣지 않았다");

const forkObjectiveText = (c: Obj): string => {
  const then = (c.then ?? []) as Obj[];
  return then.length === 1 && isObjectiveCommand(then[0] as never) ? String(((then[0]!.fields ?? {}) as Obj).message ?? "") : "";
};

/** gateSuspectObjectives·pendingClueChain 이 씌운 갈래인가. */
const isWrapFork = (c: Obj): boolean => c.kind === "fork" && Array.isArray(c.else) && (c.else as Obj[]).length === 1 && (forkObjectiveText(c).includes(UNHEARD_OBJECTIVE) || isPendingMark(forkObjectiveText(c)));

/** 씌운 갈래를 벗긴 맨 안쪽 목표. */
const innerFinal = (c: Obj): Obj => (isWrapFork(c) ? innerFinal((c.else as Obj[])[0]!) : c);

/**
 * 용의자 대화 페이지의 목표를 「아직 이야기 안 한 용의자」 갈래로 건다 — 「이야기 들음」 스위치가 꺼진 용의자가 남아 있으면 그 사람에게 말을 걸라고,
 * 모두 들었을 때만 원래 목표(지목 자리)로. 끝맺음 맨 끝(fillStaleObjectives·refreshObjectiveRoutes 뒤)에 돈다 — 그 둘이 걸거나 다시 쓰는 목표도 감싼다.
 * 왜(2026-10-29 vm4 argon 추리 재생, 감독 지적): 리노와 이야기하자 다른 둘을 듣기 전인데도 목표가 「「범인 지목」을 찾아가자」였다(지목은 다 들어야 열린다).
 */
export function gateSuspectObjectives(project: Project): string[] {
  const registered = new Set((project.switches ?? []).map((w) => String((w as { id?: string }).id ?? "")));
  const suspects = suspectsHeard(project).filter((s) => registered.has(s.switchId));
  if (suspects.length < 2) return [];
  let gate: { mapId: string; ev: GameEvent } | undefined;
  for (const map of Object.values(project.maps)) for (const ev of map.events ?? []) for (const pg of ev.pages ?? []) walkCommands(pg.commands, (c) => { if (!gate && c.kind === "choices" && c.prompt === ACCUSE_PROMPT) gate = { mapId: map.id, ev }; });
  const gateName = gate ? nameOf(gate.ev) : "";
  let wrapped = 0;
  const chainFor = (mapId: string, final0: Obj): Obj[] => suspects.slice().reverse().reduce<Obj[]>((acc, other) => [{
    kind: "fork",
    condition: { kind: "switch", switchId: other.switchId, value: false },
    then: [objectiveCommand(withWhere(project, mapId, `${UNHEARD_OBJECTIVE} 「${other.name}」에게 말을 걸어 보자.`, other.ev.id)) as Obj],
    else: acc,
  }], [pendingClueChain(project, mapId, final0)]);
  for (const s of suspects) {
    const ev = (project.maps[s.mapId]?.events ?? []).find((e) => e.id === s.ev.id);
    if (!ev) continue;
    const chain = (final0: Obj): Obj[] => chainFor(s.mapId, final0);
    for (const pg of (ev.pages ?? []) as unknown as Obj[]) {
      const cmds = (pg.commands ?? []) as Obj[];
      const at = cmds.findIndex((c) => c.kind === "setSwitch" && c.switchId === s.switchId);
      if (at < 0) continue;
      // 이미 감싼 페이지는 감싼 갈래를 풀어 맨 안쪽 목표를 다시 감싼다(남은 단서 갈래가 새로 붙거나 바뀌게 — 되풀이 안전).
      if (cmds.some(isWrapFork)) {
        const before = JSON.stringify(cmds);
        pg.commands = cmds.flatMap((c) => (isWrapFork(c) ? chain(innerFinal(c)) : [c]));
        if (JSON.stringify(pg.commands) !== before) wrapped += 1;
        continue;
      }
      if (JSON.stringify(cmds).includes(UNHEARD_OBJECTIVE)) continue;
      const chips = cmds.filter((c) => isObjectiveCommand(c as never));
      if (chips.length) pg.commands = cmds.flatMap((c) => chips.includes(c) ? chain(c) : [c]);
      else if (gate) pg.commands = [...cmds.slice(0, at + 1), ...chain(objectiveCommand(withWhere(project, s.mapId, `용의자들의 이야기를 모두 들었다. 「${gateName}」에서 증거를 내밀어 범인을 지목하자.`, gate.ev.id)) as Obj), ...cmds.slice(at + 1)];
      else continue;
      wrapped += 1;
    }
  }
  // 예전에 감싼 페이지 가운데 지금은 용의자가 아닌 사람의 것도 지금 사건으로 다시 감싼다 — 사건을 다시 세우면 용의자가 바뀌는데 옛 갈래는 그대로 남았다.
  // 왜(2026-11-12 r1-mystery): 첫 단계 「서진」의 페이지에 옛 갈래가 남아, 단서를 다 모은 뒤 다시 말을 걸자 목표가 「「미란」을 찾아가자」로 돌아갔다.
  const current = new Set(suspects.map((s) => `${s.mapId}:${s.ev.id}`));
  for (const map of Object.values(project.maps)) for (const ev of map.events ?? []) {
    if (current.has(`${map.id}:${ev.id}`)) continue;
    for (const pg of (ev.pages ?? []) as unknown as Obj[]) {
      const cmds = (pg.commands ?? []) as Obj[];
      if (!cmds.some(isWrapFork)) continue;
      const before = JSON.stringify(cmds);
      pg.commands = cmds.flatMap((c) => (isWrapFork(c) ? chainFor(map.id, innerFinal(c)) : [c]));
      if (JSON.stringify(pg.commands) !== before) wrapped += 1;
    }
  }
  return wrapped ? [`용의자 대화 목표 ${wrapped}곳: 다 듣기 전엔 「${UNHEARD_OBJECTIVE}」, 다 들은 뒤에만 지목`] : [];
}

export function alignObjectiveThings(_project: Project): string[] {
  return [];
}
