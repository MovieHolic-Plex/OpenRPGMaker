/**
 * 플래그십 데모 공용 엔진 명령 조립 키트 — 스위치·변수·조건 분기·화면 효과·이동·오디오 헬퍼.
 * 특정 데모의 캐스트·맵에 묶이지 않는 순수 Command / EventPageCondition 빌더만 둔다.
 */
import { M2_COMMAND_CATALOG } from "@/project/eventCommands/m2Catalog";
import type { Command, Dir, EventPageCondition } from "@/project/types";

/** 창 자리 고정 — 선택지 창도 세션 설정을 따르므로, 주인공이 화면 아래에 있어도 위로 뛰지 않게 끈다. */
export const textAtBottom = (): Command =>
  ({ kind: "displayTextSettings", format: "normal", position: "bottom", preventObscuringPlayer: false, allowEventMovementDuringWait: false } as Command);

export function m2(title: string, fields: Record<string, unknown> = {}): Command {
  const entry = M2_COMMAND_CATALOG.find((c) => c.title === title);
  if (!entry) throw new Error(`[cmdKit] m2 명령 없음: ${title}`);
  return { kind: "m2Command", commandId: entry.id, fields } as Command;
}

export const wait = (ms: number): Command => ({ kind: "wait", ms });
export const fadeOut = (ms = 600): Command[] => [m2("Screen Effect", { effect: "fadeOut", value: "", durationMs: ms }), wait(ms)];
export const fadeIn = (ms = 600): Command[] => [m2("Screen Effect", { effect: "fadeIn", value: "", durationMs: ms }), wait(ms)];
export const letterbox = (on: boolean, ms = 500): Command[] => [
  m2("Screen Effect", on ? { effect: "letterbox", value: "12", durationMs: ms } : { effect: "clearLetterbox", value: "", durationMs: ms }),
  wait(ms),
];
export const tint = (value: string, ms = 0): Command => m2("Tint Screen", { color: "neutral", value, durationMs: ms });
export const clearTint = (ms = 0): Command => m2("Tint Screen", { color: "neutral", value: "", durationMs: ms });
export const shake = (ms = 300): Command => m2("Shake Screen", { value: 1, intensity: "1", durationMs: ms, direction: "horizontal" });
export const flash = (color = "white", ms = 300): Command => m2("Flash Screen", { color, durationMs: ms, value: "flash" });
export const hidePlayer = (): Command => m2("Sprite Look", { target: "player", opacity: "0" });
export const showPlayer = (): Command => m2("Sprite Look", { target: "player", reset: true });

/** 이벤트(또는 주인공 "@player")를 한 칸씩 걷게 한다. */
export function walk(eventId: string, dirs: readonly Dir[], waitDone = true): Command {
  return { kind: "moveEvent", eventId, route: { moves: dirs.map((dir) => ({ kind: "move", dir })), repeat: false, wait: waitDone, skippable: true } } as Command;
}

/** 대상 곁으로 걸어가 대상을 본다. */
export function approach(eventId: string, target: string | { x: number; y: number }, distance = 1, waitDone = true): Command {
  const to = typeof target === "string" ? { target } : { x: target.x, y: target.y };
  return { kind: "moveEvent", eventId, route: { moves: [{ kind: "approach", ...to, ...(distance !== 1 ? { distance } : {}) }], repeat: false, wait: waitDone, skippable: true } } as Command;
}

/** 칸으로 걸어간다(길 찾기). 막혔으면 가장 가까운 칸. */
export function walkTo(eventId: string, cell: { x: number; y: number }, waitDone = true): Command {
  return approach(eventId, cell, 0, waitDone);
}

/** 문·출구로 나간다. */
export function exitVia(eventId: string, door?: string | { x: number; y: number }, waitDone = true): Command {
  const to = door === undefined ? {} : typeof door === "string" ? { target: door } : { x: door.x, y: door.y };
  return { kind: "moveEvent", eventId, route: { moves: [{ kind: "exitVia", ...to }], repeat: false, wait: waitDone, skippable: true } } as Command;
}

export function faceToward(eventId: string, target: string): Command {
  return { kind: "moveEvent", eventId, route: { moves: [{ kind: "turnToward", target }], repeat: false, wait: true, skippable: true } } as Command;
}

export function faceEachOther(a: string, b: string): Command[] {
  return [
    { kind: "moveEvent", eventId: a, route: { moves: [{ kind: "turnToward", target: b }], repeat: false, wait: false, skippable: true } } as Command,
    faceToward(b, a),
  ];
}

export function face(eventId: string, dir: Dir): Command {
  return { kind: "moveEvent", eventId, route: { moves: [{ kind: "turn", dir }], repeat: false, wait: true, skippable: true } } as Command;
}

export function faceHero(eventId: string): Command {
  return { kind: "moveEvent", eventId, route: { moves: [{ kind: "turnTowardPlayer" }], repeat: false, wait: true, skippable: true } } as Command;
}

export function playSe(resourceId: string): Command {
  return { kind: "playAudio", resourceId, loop: false, channel: "se" } as Command;
}

export function bgm(resourceId: string, fadeInMs = 800): Command {
  return { kind: "playAudio", resourceId, loop: true, channel: "bgm", fadeInMs } as Command;
}

export const stopBgm = (): Command => ({ kind: "stopAudio", channel: "bgm" } as Command);

export function transfer(mapId: string, x: number, y: number, direction: Dir = "down", fade: "black" | "none" = "black"): Command {
  return { kind: "transfer", mapId, x, y, direction, fade } as Command;
}

export const setVar = (variableId: string, op: "=" | "+=" | "-=", value: number): Command => ({ kind: "setVariable", variableId, op, value });
export const setSw = (switchId: string, value: boolean): Command => ({ kind: "setSwitch", switchId, value });

export function ifCond(condition: EventPageCondition, then: Command[], otherwise: Command[] = []): Command {
  return { kind: "fork", condition, then, ...(otherwise.length ? { else: otherwise } : {}) } as Command;
}

export function choices(options: { text: string; then: Command[] }[]): Command {
  return { kind: "choices", options: options.map((o) => ({ text: o.text, branch: o.then })), cancelBehavior: "disallow" } as Command;
}

// ── 조건 ──
export const stageIs = (v: string, n: number): EventPageCondition => ({ kind: "variable", variableId: v, op: "==", value: n } as EventPageCondition);
export const stageAtLeast = (v: string, n: number): EventPageCondition => ({ kind: "variable", variableId: v, op: ">=", value: n } as EventPageCondition);
export const stageBelow = (v: string, n: number): EventPageCondition => ({ kind: "variable", variableId: v, op: "<", value: n } as EventPageCondition);
export const swOn = (id: string): EventPageCondition => ({ kind: "switch", switchId: id, value: true } as EventPageCondition);
export const swOff = (id: string): EventPageCondition => ({ kind: "switch", switchId: id, value: false } as EventPageCondition);
