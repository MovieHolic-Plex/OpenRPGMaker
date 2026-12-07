// 목표 대상 다시 맞추기 — 이미 걸린 목표의 구조화된 target 을 지금 맵·단계·전투 잠금 기준으로 맞춘다(끝맺음 objective-routes 단계).
import { allPages, childLists, visitPageCommands, type RawCommand } from "@/qa/gameCheck/walk";
import type { GameMap, Project } from "@/project/types";
import { objectiveCommand, isObjectiveCommand, objectiveTargetOf, setObjectiveTarget, type ObjectiveTarget } from "./objectiveCommand";
import { Cell, withWhere } from "./objectiveWhere";
import { stepGoal, stepGoalAt } from "../story/playerLines";

function stripTrailingParen(text: string): string {
  const trimmed = text.trimEnd();
  if (!trimmed.endsWith(")")) return trimmed;
  const open = trimmed.lastIndexOf("(");
  if (open < 0 || trimmed.slice(open + 1, -1).includes("(")) return trimmed;
  return trimmed.slice(0, open).trimEnd();
}

/**
 * 전투 승리 스위치로 잠긴 이벤트 → 그 스위치를 켜는 전투 이벤트(같은 맵·다른 맵). 잠김 = 그 스위치를 조건으로 단 페이지와 달지 않은
 * 페이지가 함께 있다(gateBattleSteps 의 「아직 못 이김」). 켜는 쪽 = battleProcessing 과 그 스위치 켜기를 함께 가진 다른 이벤트.
 * 켜는 쪽 이름이 비었으면 부대 이름으로 채운다(제자리 수정).
 */
function battleGateHolders(project: Project): Map<string, { switchId: string; holder: { map: GameMap; event: GameMap["events"][number] } }> {
  const setters = new Map<string, { map: GameMap; event: GameMap["events"][number]; troopId?: string }>();
  for (const ref of allPages(project)) {
    let troopId: string | undefined;
    const sets: string[] = [];
    visitPageCommands(ref, ({ command }) => {
      if (command.kind === "battleProcessing") troopId ??= String(command.troopId ?? "");
      if (command.kind === "setSwitch" && command.value === true && typeof command.switchId === "string") sets.push(command.switchId);
    });
    if (troopId !== undefined && ref.map && ref.event) for (const id of sets) if (!setters.has(id)) setters.set(id, { map: ref.map!, event: ref.event!, troopId });
  }
  const out = new Map<string, { switchId: string; holder: { map: GameMap; event: GameMap["events"][number] } }>();
  for (const map of Object.values(project.maps)) for (const event of map.events ?? []) {
    const pages = event.pages ?? [];
    for (const [switchId, setter] of setters) {
      if (setter.event.id === event.id) continue;
      const has = (page: (typeof pages)[number]) => (page.conditions ?? []).some((c) => (c as { switchId?: string }).switchId === switchId);
      if (!pages.some(has) || pages.every(has)) continue;
      if (!String(setter.event.name ?? "").trim()) {
        const troop = project.database.troops.find((t) => t.id === setter.troopId);
        if (troop?.name) (setter.event as { name?: string }).name = troop.name;
      }
      // 이름 없는 전투 이벤트도 남긴다 — 목표 글은 이름이 있어야 고쳐 쓰지만, 목표가 가리키는 대상(target)은 이름이 없어도 그 전투다.
      out.set(event.id, { switchId, holder: { map: setter.map, event: setter.event } });
      break;
    }
  }
  return out;
}

/**
 * 「(<맵> 입구: …)」 꼬리를 지금 맵 연결로 다시 쓴다(끝맺음 조립에서 한 번, 모델 없음).
 * 목표 글은 짓는 도중에 걸리고 문·맵은 그 뒤에도 바뀐다 — 마지막 상태에서 «목표가 걸리는 자리에서 본 첫 출구» 방위와
 * 그 뒤 대상(다음 청사진 단계 이벤트)을 다시 붙인다. 바꾼 목표 수를 돌려준다.
 * 대상 이벤트가 전투 승리 스위치로 잠겨 있으면(gateBattleSteps: 「마왕과의 결전」은 보스를 이긴 뒤에만 넘어간다) 목표는 그 전투를 가리킨다 —
 * 2026-10-29 vm2 terra jrpg: 「동굴의 흔적」 뒤 목표가 「(마왕과의 결전)」 이라 표시가 바로 옆(1칸) 결전 이벤트를 짚었고, 진짜 할 일인
 * 마왕(27,9)은 이름이 없어 아무 표시도 받지 못했다. 이름 없는 보스 이벤트에는 부대 이름을 붙인다(런타임 표시는 이름으로 짚는다).
 */
export function refreshObjectiveRoutes(project: Project): number {
  const holders = battleGateHolders(project);
  const landings = objectiveLandings(project);
  const steps = project.gameBlueprint?.steps ?? [];
  const find = (ref: string | undefined) => {
    if (!ref) return undefined;
    for (const map of Object.values(project.maps)) {
      const event = (map.events ?? []).find((e) => e.id === ref || e.name === ref);
      if (event) return { map, event };
    }
    return undefined;
  };
  // 청사진 단계의 이벤트 — 빌더가 지은 것을 적어 두었으면(step.built) 그것, 아니면 이름·id 로 찾는다.
  // 지어 둔 이벤트가 그 뒤 지워졌으면(맵을 다시 지음) 이름으로 돌아간다.
  const builtEvent = (step: (typeof steps)[number] | undefined) => {
    const map = step?.built ? project.maps[step.built.mapId] : undefined;
    const event = map?.events?.find((e) => e.id === step?.built?.eventId);
    return map && event ? { map, event } : undefined;
  };
  const isStepEvent = (step: (typeof steps)[number], mapId: string, event: GameMap["events"][number]): boolean => {
    const built = builtEvent(step);
    return built ? built.event.id === event.id && built.map.id === mapId : step.event === event.id || step.event === event.name;
  };
  const findStep = (step: (typeof steps)[number] | undefined) => builtEvent(step) ?? find(step?.event);
  let changed = 0;
  for (const map of Object.values(project.maps)) for (const event of map.events ?? []) {
    const stepIndexes = steps.flatMap((step, index) => (isStepEvent(step, map.id, event) ? [index] : []));
    const k = stepIndexes[0] ?? -1;
    for (const page of event.pages ?? []) {
      const opening = map.id === project.startMapId && ["auto", "parallel"].includes(String((page.trigger as { kind?: string } | undefined)?.kind));
      const pageOrigin: Cell = opening && project.startPos ? project.startPos as Cell : { x: event.x, y: event.y };
      const stepNext = k >= 0 ? findStep(steps[k + 1]) : opening ? findStep(steps[0]) : undefined;
      // 이 페이지가 이미 그 승리 뒤에만 도는 페이지면(보스 자신·승리 조건 페이지) 잠금 대상을 그대로 가리킨다.
      const pageSwitches = new Set((page.conditions ?? []).map((c) => String((c as { switchId?: string }).switchId ?? "")));
      // 글을 고쳐 쓸 때는 이름 있는 전투만(이름 없는 대상을 글에 넣을 수 없다), 대상(target)은 이름이 없어도 그 전투.
      // 같은 사람이 여러 단계를 맡은 이벤트(촌장: 첫 단계와 마지막 단계)는 뒤 단계의 페이지만 그 승리 뒤에 열린다 — 그 이벤트가 맡은 첫 단계를 가리키는 목표는 전투로 돌리지 않는다
      // (2026-11-13: 시작 목표 「촌장에게 …」 가 마지막 보스를 가리켰다).
      const meant = k >= 0 ? k + 1 : opening ? 0 : -1;
      const battleFor = (target: { map: GameMap; event: GameMap["events"][number] } | undefined) => {
        const served = target ? steps.flatMap((step, index) => (isStepEvent(step, target.map.id, target.event) ? [index] : [])) : [];
        if (served.length > 1 && served[0] === meant) return undefined;
        const gate = target ? holders.get(target.event.id) : undefined;
        return gate && gate.holder.event.id !== event.id && !pageSwitches.has(gate.switchId) ? gate.holder : undefined;
      };
      const holderFor = (target: { map: GameMap; event: GameMap["events"][number] } | undefined) => {
        const holder = battleFor(target);
        return holder && String(holder.event.name ?? "").trim() ? holder : undefined;
      };
      const next = holderFor(stepNext) ?? stepNext;
      // 단계 목표(글이 다음 단계의 할 일 그대로 — stepObjectives 가 건 것)가 가리킬 이벤트 = 다음 단계를 넘기는 이벤트.
      // 같은 이벤트가 여러 단계를 맡으면 어느 페이지의 목표인지 알 수 없어 묶지 않는다.
      const advance = stepNext && stepNext.event.id !== event.id && stepIndexes.length <= 1 ? stepNext : undefined;
      // 단계 목표의 글 = 그 단계의 목표 줄(stepGoal). 옛 빌드는 action 을 그대로 걸었다 — 둘 다 알아본다.
      const nextStepOf = k >= 0 ? steps[k + 1] : opening ? steps[0] : undefined;
      // 다른 맵에 있는 단계의 목표 줄은 그 맵 이름을 싣는다(stepGoalAt — «강지기의 집에서 …») — 두 꼴 다 알아본다.
      const nextStepMap = nextStepOf ? findStep(nextStepOf)?.map : undefined;
      const stepTexts = [nextStepOf ? stepGoal(nextStepOf) : undefined, nextStepOf && nextStepMap?.name ? stepGoalAt(nextStepOf, String(nextStepMap.name)) : undefined, nextStepOf?.action, opening && k < 0 ? project.gameBlueprint?.playerGoal : undefined]
        .filter((t): t is string => typeof t === "string").map((t) => t.trim().replace(/[.。!]+$/u, "").slice(0, 60));
      /** 대상이 싸워 이겨야 열리는 이벤트면 그 전투(이름이 없어도)로. */
      const throughBattle = (target: ObjectiveTarget): ObjectiveTarget => {
        const at = project.maps[target.mapId]?.events?.find((e) => e.id === target.eventId);
        const battle = at ? battleFor({ map: project.maps[target.mapId]!, event: at }) : undefined;
        return battle ? { mapId: battle.map.id, eventId: battle.event.id } : target;
      };
      const visit = (list: RawCommand[]): void => {
        for (const command of list) {
          for (const child of childLists(command)) { const raw = rawChild(command, child.key); if (raw) visit(raw); }
          if (!isObjectiveCommand(command)) continue;
          // 대상 묶기: 단계 목표(와 같은 글의 시작 목표)는 다음 단계를 넘기는 이벤트를 든다. 그 밖의 목표는 건 쪽이 적은 대상을 두되 없어진 이벤트면 뗀다.
          // 용의자 목표처럼 다른 것을 말하는 목표에 다음 단계를 묶으면 표시가 글과 다른 곳에 선다 — 글이 단계의 할 일 그대로일 때만 묶는다.
          {
            const text0 = stripTrailingParen(String((command.fields as Record<string, unknown>).message ?? "")).trim().replace(/[.。!]+$/u, "").slice(0, 60);
            const had = objectiveTargetOf(command);
            const alive = had && (project.maps[had.mapId]?.events ?? []).some((e) => e.id === had.eventId) ? had : undefined;
            const bound = advance && stepTexts.includes(text0) ? { mapId: advance.map.id, eventId: advance.event.id } : alive;
            if (setObjectiveTarget(command, bound ? throughBattle(bound) : undefined)) changed += 1;
          }
          const fields = command.fields as Record<string, unknown>;
          const message = String(fields.message ?? "");
          const landing = landings.get(command);
          const from = landing?.mapId ?? map.id;
          const origin = landing ? { x: landing.x, y: landing.y } : pageOrigin;
          const own = objectiveTargetOf(command);
          const ownValid = own && (project.maps[own.mapId]?.events ?? []).some((e) => e.id === own.eventId) ? own : undefined;
          const base = stripTrailingParen(message);
          if (ownValid && ownValid.mapId !== from) {
            const updated = withWhere(project, from, base, ownValid.eventId, origin);
            if (updated !== message) { fields.message = updated; changed += 1; }
          } else if (!ownValid && !message.trimEnd().endsWith(")") && next && next.map.id !== from) {
            const updated = withWhere(project, from, base, next.event.id, origin);
            if (updated !== message) { fields.message = updated; changed += 1; }
          }
        }
      };
      visit((page.commands as RawCommand[] | undefined) ?? []);
    }
  }
  return changed;
}

/**
 * 목표 명령 뒤 같은 목록에 옮기기(transfer)가 오면 그 목표는 옮긴 뒤 맵에서 읽힌다 — 「어디」는 그 맵·도착 칸에서 본다.
 * 2026-10-29 vm1 argon jrpg: 동굴 「마왕의 문 열기」 가 목표를 건 뒤 마왕의 방으로 옮기는데, 동굴에서 본 「(마왕의 방 입구: 바로 옆)」 이 붙었다.
 */
export function objectiveLandings(project: Project): WeakMap<object, { mapId: string; x: number; y: number }> {
  const out = new WeakMap<object, { mapId: string; x: number; y: number }>();
  const walk = (list: readonly RawCommand[]): void => {
    list.forEach((command, i) => {
      for (const child of childLists(command)) walk(child.list);
      if (!isObjectiveCommand(command)) return;
      const t = list.slice(i + 1).find((c) => c.kind === "transfer" && typeof c.mapId === "string" && project.maps[c.mapId as string]);
      if (t) out.set(command, { mapId: String(t.mapId), x: Number(t.x ?? 0), y: Number(t.y ?? 0) });
    });
  };
  for (const map of Object.values(project.maps)) for (const event of map.events ?? []) for (const page of event.pages ?? []) walk(Array.isArray(page.commands) ? page.commands as unknown as RawCommand[] : []);
  return out;
}

const isMilestoneWrite = (command: RawCommand): boolean =>
  command.kind === "setSwitch" ? command.value === true : command.kind === "changeItem" ? command.op !== "-=" : false;

/** childLists 가 돌려주는 목록은 사본이다 — 넣기는 원본 배열에 해야 하므로 키로 원본을 다시 찾는다(탐지와 같은 분기를 걷는다). */
export function rawChild(command: RawCommand, key: string): RawCommand[] | undefined {
  const option = /^options\[(\d+)\]\.branch$/u.exec(key);
  const value = option ? (command.options as Record<string, unknown>[] | undefined)?.[Number(option[1])]?.branch : command[key];
  return Array.isArray(value) ? value as RawCommand[] : undefined;
}

/** 명령 목록 안에서 이정표 쓰기 바로 뒤(같은 목록)에 목표 명령을 넣는다. 이미 같은 글의 목표가 있으면 그 자리를 바꾼다. 넣은 수. */
export function insertAfterMilestones(list: RawCommand[], message: string, target?: ObjectiveTarget): number {
  let placed = 0;
  for (let i = 0; i < list.length; i += 1) {
    const command = list[i]!;
    for (const child of childLists(command)) {
      const raw = rawChild(command, child.key);
      if (raw) placed += insertAfterMilestones(raw, message, target);
    }
  }
  let last = -1;
  list.forEach((command, i) => { if (isMilestoneWrite(command)) last = i; });
  if (last < 0) return placed;
  // transfer / triggerEnding / eraseEvent 뒤에 넣으면 실행되지 않는다(scene-commands-after-transfer) — 첫 종료/이동 명령 앞에 넣는다.
  const terminal = list.findIndex((command) => ["transfer", "triggerEnding", "eraseEvent"].includes(String(command.kind ?? "")));
  const at = terminal >= 0 ? Math.min(last + 1, terminal) : last + 1;
  const next = list[at];
  if (next && isObjectiveCommand(next)) { list[at] = objectiveCommand(message, target); return placed + 1; }
  list.splice(at, 0, objectiveCommand(message, target));
  return placed + 1;
}
