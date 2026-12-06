// editor/tools/lockDoorTools.ts
// lock_door — 이미 있는 이동 문(create_transfer_pair / build_* 맵 빌더가 만든 transfer 이벤트)을 이야기 조건이 참일 때까지 잠근다.
// create_time_gate 의 unlockWhen 은 새로 만드는 시간 문에만, duplicate_map 의 lockedDoorText 는 복제본에만 있어
// 「연회가 끝나야 복도 문이 열린다」 같은 기존 문 잠금은 페이지를 손으로 짜야 했다.
//
// 페이지 순서는 [잠김, 열림1, 열림2…]. 런타임은 조건이 모두 맞는 **마지막** 페이지를 쓰므로(activePageNumber)
// 조건 없는 잠김 페이지가 맨 앞(가장 낮은 우선)에 오고, 열림 페이지는 그 뒤에 조건을 달고 선다.
// 다시 부르면 이전 잠금 페이지(id 가 _locked / _open_N 로 끝남)를 바꿔 끼우므로 반복해도 쌓이지 않는다.

import { isPassable } from "@/project/collision";
import type { Command, Condition, Dir, EventPage, GameEvent, GameMap } from "@/project/types";
import { unlockCondition } from "./timeGateTools";
import { requireMap } from "./mapHelpers";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";

const ALLOWED_ARGS = new Set(["mapId", "x", "y", "unlockWhen", "unlockWhenAny", "lockedText", "stepBack", "speaker", "unlock"]);
const LOCK_PAGE_NAME = "잠김";
const COND_PROPS = {
  switchId: { type: "string" },
  storyFlagId: { type: "string" },
  variableId: { type: "string" },
  op: { type: "string", enum: ["==", ">=", "<=", ">", "<", "!="] },
  value: { type: "number" },
  timePhase: { type: "string", enum: ["morning", "day", "evening", "night"] },
  itemId: { type: "string" },
} as const;
const DIRS: ReadonlyArray<{ readonly dir: Dir; readonly dx: number; readonly dy: number }> = [
  { dir: "up", dx: 0, dy: -1 },
  { dir: "down", dx: 0, dy: 1 },
  { dir: "left", dx: -1, dy: 0 },
  { dir: "right", dx: 1, dy: 0 },
];

function pageHasTransfer(page: EventPage): boolean {
  return page.commands.some((command) => command.kind === "transfer");
}

function isTransferEvent(event: GameEvent): boolean {
  return (event.pages ?? []).some(pageHasTransfer);
}

/** 이 도구가 만든 페이지(id 끝 _locked / _open_N) 또는 create_time_gate 의 「(잠김)」 안내 페이지. */
function isLockPage(page: EventPage): boolean {
  return /_locked$/u.test(page.id) || /_open_\d+$/u.test(page.id) || (!pageHasTransfer(page) && /\(잠김\)$/u.test(page.name ?? ""));
}

interface TransferDest {
  readonly mapId: string;
  readonly x?: number;
  readonly y?: number;
}

function transferDests(event: GameEvent): TransferDest[] {
  const out: TransferDest[] = [];
  for (const page of event.pages ?? []) {
    for (const command of page.commands ?? []) {
      if (command.kind === "transfer" && typeof command.mapId === "string") {
        out.push({
          mapId: command.mapId,
          ...(typeof command.x === "number" ? { x: command.x } : {}),
          ...(typeof command.y === "number" ? { y: command.y } : {}),
        });
      }
    }
  }
  return out;
}

function sharesTransferMap(a: GameEvent, b: GameEvent): boolean {
  const da = transferDests(a);
  const db = transferDests(b);
  return da.some((x) => db.some((y) => x.mapId === y.mapId));
}

function sharesNearbyTransferDest(a: GameEvent, b: GameEvent): boolean {
  const da = transferDests(a);
  const db = transferDests(b);
  if (da.length === 0 || db.length === 0) return false;
  for (const x of da) {
    for (const y of db) {
      if (x.mapId !== y.mapId) continue;
      if (typeof x.x === "number" && typeof x.y === "number" && typeof y.x === "number" && typeof y.y === "number") {
        if (Math.abs(x.x - y.x) + Math.abs(x.y - y.y) <= 2) return true;
      } else {
        return true;
      }
    }
  }
  return false;
}

/** create_transfer_pair / 문 확장이 함께 생성한 다중 칸 개구부의 공통 줄기 ID(예: ev_gate_xxx_r1 → ev_gate_xxx). */
function openingStem(eventId: string): string {
  return eventId.replace(/_(?:[lrud]\d+|w\d+)$/u, "");
}

/** 시작 칸에서 1칸 이내의 이동 이벤트 + 같은 개구부(동일 줄기 ID 인접·동일 목적지, 또는 레거시 동일 축 인접·앵커 목적지 공유) 다중 칸 이동 이벤트 전체를 함께 잠근다. */
function findGateEvents(map: GameMap, x: number, y: number): { anchor: GameEvent; gates: GameEvent[] } | null {
  const transfers = map.events.filter(isTransferEvent);
  const seeds = transfers.filter((event) => Math.abs(event.x - x) + Math.abs(event.y - y) <= 1);
  if (seeds.length === 0) return null;
  const anchor = seeds.find((event) => event.x === x && event.y === y) ?? seeds[0]!;

  // 1) create_transfer_pair / 문 확장이 함께 생성한 개구부 정체성(공통 줄기 ID):
  //    멀리 떨어진 별개 문이나 다른 목적지 맵 문까지 묶지 않도록 앵커와 4방향으로 이어지고 같은 목적지 맵을 가리키는 인접 형제만 묶는다.
  const stem = openingStem(anchor.id);
  const sameStemPool = transfers.filter((event) => openingStem(event.id) === stem && sharesTransferMap(anchor, event));
  if (sameStemPool.length > 1) {
    const stemGroup = new Set<GameEvent>([anchor]);
    let grew = true;
    while (grew && stemGroup.size < 16) {
      grew = false;
      for (const ev of sameStemPool) {
        if (stemGroup.has(ev)) continue;
        for (const member of stemGroup) {
          if (Math.abs(member.x - ev.x) + Math.abs(member.y - ev.y) === 1) {
            stemGroup.add(ev);
            grew = true;
            break;
          }
        }
        if (stemGroup.size >= 16) break;
      }
    }
    if (stemGroup.size > 1) {
      return { anchor, gates: [...stemGroup].sort((a, b) => a.y - b.y || a.x - b.x) };
    }
  }

  // 2) 레거시(공통 줄기 ID 없이 수동 배치된 인접 문): 모서리로 꺾이지 않게 같은 행/열의 인접 형제 중 앵커와 목적지 맵을 공유하고 착지가 가까운 칸만 확장한다.
  const group = new Set<GameEvent>([anchor]);
  const expandAxis = (axis: "row" | "col"): GameEvent[] => {
    const line = new Set<GameEvent>([anchor]);
    let grew = true;
    while (grew && line.size < 16) {
      grew = false;
      for (const event of transfers) {
        if (line.has(event)) continue;
        if (axis === "row" && event.y !== anchor.y) continue;
        if (axis === "col" && event.x !== anchor.x) continue;
        if (!sharesTransferMap(anchor, event)) continue;
        for (const member of line) {
          if (Math.abs(member.x - event.x) + Math.abs(member.y - event.y) === 1 && sharesNearbyTransferDest(member, event)) {
            line.add(event);
            grew = true;
            break;
          }
        }
        if (line.size >= 16) break;
      }
    }
    return [...line];
  };
  const horiz = expandAxis("row");
  const vert = expandAxis("col");
  const chosen = horiz.length >= vert.length ? horiz : vert;
  for (const ev of chosen) group.add(ev);
  return { anchor, gates: [...group].sort((a, b) => a.y - b.y || a.x - b.x) };
}

/** 문에서 한 걸음 물러설 방향. 준 칸이 문 앞 칸이면 그쪽(다중 칸 대문 형제 칸들도 anchor→hint 방향을 동일하게 따름), 아니면 가장자리에서 먼 걷기 가능 이웃. */
function stepBackDir(
  project: Parameters<typeof isPassable>[0],
  map: GameMap,
  gate: GameEvent,
  hint: { x: number; y: number },
  gateCells: ReadonlySet<string>,
  anchorDir?: Dir,
): Dir | undefined {
  const open = DIRS.filter(({ dx, dy }) => {
    const nx = gate.x + dx;
    const ny = gate.y + dy;
    return nx >= 0 && ny >= 0 && nx < map.width && ny < map.height && !gateCells.has(`${nx},${ny}`) && isPassable(project, map, nx, ny);
  });
  if (open.length === 0) return undefined;
  const hinted = open.find(({ dx, dy }) => gate.x + dx === hint.x && gate.y + dy === hint.y);
  if (hinted) return hinted.dir;
  if (anchorDir) {
    const sameSide = open.find((d) => d.dir === anchorDir);
    if (sameSide) return sameSide.dir;
  }
  const edgeDistance = (px: number, py: number): number => Math.min(px, py, map.width - 1 - px, map.height - 1 - py);
  let best = open[0]!;
  for (const candidate of open) {
    if (edgeDistance(gate.x + candidate.dx, gate.y + candidate.dy) > edgeDistance(gate.x + best.dx, gate.y + best.dy)) best = candidate;
  }
  return best.dir;
}

function parseAlternatives(project: Parameters<typeof unlockCondition>[0], raw: unknown): { alternatives: Condition[][]; notes: string[] } {
  const notes: string[] = [];
  const items = Array.isArray(raw) ? raw : [raw];
  if (items.length === 0) throw new ToolError("unlockWhen 배열이 비어 있습니다 — 조건을 하나 이상 주세요.", { code: "invalid-args" });
  const alternatives = items.map((item) => {
    const ands = Array.isArray(item) ? item : [item];
    if (ands.length === 0) throw new ToolError("unlockWhen 안쪽 배열(AND)이 비어 있습니다.", { code: "invalid-args" });
    return ands.map((entry) => {
      const parsed = unlockCondition(project, entry);
      if (parsed.note) notes.push(parsed.note);
      return parsed.condition;
    });
  });
  return { alternatives, notes };
}

function openGate(event: GameEvent): { base: EventPage; others: EventPage[] } {
  const pages = event.pages ?? [];
  const mine = pages.filter(isLockPage);
  const rest = pages.filter((page) => !isLockPage(page));
  const candidates = rest.filter(pageHasTransfer);
  // 이전 잠금의 첫 열림 페이지는 원래 id 를 유지한다. 열림 페이지가 모두 사라졌다면 _open_ 페이지에서 복원한다.
  const base = candidates[candidates.length - 1] ?? mine.find((page) => pageHasTransfer(page) && /_open_\d+$/u.test(page.id));
  if (!base) throw new ToolError(`문 이벤트 ${event.id} 에서 이동 명령이 있는 페이지를 찾지 못했습니다.`, { code: "no-door", mapId: undefined });
  return { base, others: rest.filter((page) => page !== base) };
}

const lockDoor: ToolDefinition = {
  name: "lock_door",
  description:
    "이미 있는 이동 문(create_transfer_pair · build_* 맵 빌더가 만든 transfer 이벤트)을 이야기 조건이 참일 때까지 잠근다 — 「이야기 진행 전엔 못 나가는 문」, 「연회 끝나야 복도 문이 열린다」."
    + " {mapId, x, y, unlockWhen|unlockWhenAny, lockedText, stepBack?, speaker?, unlock?} — (x,y)는 문 칸이거나 그 앞 칸(1칸 이내의 이동 이벤트를 찾고, 두 칸 폭 문은 맞닿은 반쪽까지 함께 잠근다)."
    + " unlockWhen 은 {switchId}|{storyFlagId}|{variableId,op,value}|{timePhase}|{itemId} 하나 — 「옥상 열쇠가 있어야 열리는 철문」은 {itemId:\"item_roof_key\"}, 여러 개를 다 가져야 열리면(열쇠+낱장 세 장) unlockWhenAny:[[{itemId:a},{itemId:b},…]] 하나의 AND — 「밤에만 열리는 늪 길」은 {timePhase:\"night\"}(시간 시스템이 켜져 있어야 한다). 여럿 중 하나라도(OR)는 unlockWhenAny 에 [[AND 조건들],[AND 조건들]] 로 준다."
    + " 조건이 안 맞으면 lockedText(+speaker) 가 뜨고 stepBack(기본 true)이면 플레이어가 문 앞으로 한 걸음 물러난다. 알 수 없는 키는 거절한다."
    + " 같은 문에 다시 부르면 이전 잠금을 바꿔 끼운다(쌓이지 않음). unlock:true 는 잠금을 풀어 조건 없는 이동 페이지 하나로 되돌린다."
    + " 시간 문을 새로 만들 때는 create_time_gate 의 unlockWhen. 문 자체가 없으면 create_transfer_pair 로 먼저 만든다(no-door).",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string", description: "문이 있는 맵 id" },
      x: { type: "integer", description: "문 칸 또는 문 앞 칸의 x" },
      y: { type: "integer", description: "문 칸 또는 문 앞 칸의 y" },
      unlockWhen: {
        type: "object",
        description: "열리는 조건 하나: {switchId} | {storyFlagId} | {variableId, op(==,>=,<=,>,<,!=), value} | {timePhase(morning|day|evening|night)} | {itemId}(그 아이템을 가지고 있을 때)",
        properties: COND_PROPS,
      },
      unlockWhenAny: {
        type: "array",
        description: "여럿 중 하나라도 참이면 열린다(OR). 항목 하나는 조건 객체들의 배열(그 안은 모두 참이어야 하는 AND). 예: [[{switchId:\"a\"}],[{switchId:\"b\"},{variableId:\"v\",op:\">=\",value:2}]]. unlockWhen 과 함께 쓰지 않는다",
        items: { type: "array", items: { type: "object", properties: COND_PROPS } },
      },
      lockedText: { type: "string", description: "잠겨 있을 때 뜨는 안내문(unlock:true 가 아니면 필수)" },
      stepBack: { type: "boolean", description: "잠겨 있을 때 문 앞으로 한 걸음 물러나게 한다. 기본 true" },
      speaker: { type: "string", description: "안내문 화자(생략하면 화자 없는 안내문)" },
      unlock: { type: "boolean", description: "true 면 잠금을 풀고 조건 없는 이동 페이지 하나로 되돌린다" },
    },
    required: ["mapId", "x", "y"],
    additionalProperties: false,
  },
  invalidArgsExample: { mapId: "map_hall", x: 10, y: 0, unlockWhen: { switchId: "sw_banquet_done" }, lockedText: "연회가 끝나기 전에는 나갈 수 없다.", stepBack: true },
  run(draft, args): ToolExecResult {
    const unknown = Object.keys(args).filter((key) => !ALLOWED_ARGS.has(key));
    if (unknown.length > 0) {
      throw new ToolError(`lock_door 에 알 수 없는 인자: ${unknown.join(", ")} — 허용: ${[...ALLOWED_ARGS].join(", ")}.`, { code: "invalid-args" });
    }
    if (typeof args.mapId !== "string" || !args.mapId.trim()) throw new ToolError("mapId 가 필요합니다.", { code: "invalid-args" });
    if (!Number.isInteger(args.x) || !Number.isInteger(args.y)) throw new ToolError("x, y 는 정수여야 합니다.", { code: "invalid-args" });
    const map = requireMap(draft, args.mapId);
    const x = args.x as number;
    const y = args.y as number;
    const unlock = args.unlock === true;
    const hasOne = args.unlockWhen !== undefined;
    const hasAny = args.unlockWhenAny !== undefined;
    if (!unlock) {
      if (hasOne === hasAny) throw new ToolError("unlockWhen(조건 하나) 또는 unlockWhenAny(OR 목록) 중 정확히 하나가 필요합니다(잠금을 풀려면 unlock:true).", { code: "invalid-args" });
      if (hasAny && (!Array.isArray(args.unlockWhenAny) || args.unlockWhenAny.length === 0)) throw new ToolError("unlockWhenAny 는 비어 있지 않은 배열이어야 합니다.", { code: "invalid-args" });
      if (typeof args.lockedText !== "string" || !args.lockedText.trim()) throw new ToolError("lockedText(잠겼을 때 안내문)가 필요합니다.", { code: "invalid-args" });
    } else if (hasOne || hasAny) {
      throw new ToolError("unlock:true 와 unlockWhen/unlockWhenAny 는 함께 쓰지 않습니다.", { code: "invalid-args" });
    }
    const found = findGateEvents(map, x, y);
    if (!found || found.gates.length === 0) {
      throw new ToolError(`${map.name}(${map.id}) 의 (${x},${y}) 근처에 이동(transfer) 이벤트가 없습니다 — find_events 로 문 자리를 확인하거나 create_transfer_pair 로 문을 먼저 만드세요.`, { code: "no-door", mapId: map.id, x, y });
    }
    const { anchor, gates } = found;
    const parsed = unlock ? undefined : parseAlternatives(draft, hasAny ? args.unlockWhenAny : [args.unlockWhen]);
    const stepBack = args.stepBack !== false;
    const speaker = typeof args.speaker === "string" && args.speaker.trim() ? args.speaker.trim() : undefined;
    const gateCells = new Set(gates.map((gate) => `${gate.x},${gate.y}`));
    const anchorDir = DIRS.find(({ dx, dy }) => anchor.x + dx === x && anchor.y + dy === y)?.dir;
    const warnings: string[] = [...(parsed?.notes ?? [])];
    const pagesOut: Array<{ eventId: string; pageIds: string[] }> = [];

    for (const gate of gates) {
      const { base, others } = openGate(gate);
      const baseCommands = base.commands;
      if (unlock) {
        base.conditions = [];
        gate.pages = [...others, base];
        pagesOut.push({ eventId: gate.id, pageIds: [base.id] });
        continue;
      }
      const alternatives = parsed!.alternatives;
      const openPages: EventPage[] = alternatives.map((conditions, index) => {
        if (index === 0) {
          base.conditions = conditions.map((condition) => structuredClone(condition));
          return base;
        }
        return {
          ...structuredClone(base),
          id: `${gate.id}_open_${index + 1}`,
          conditions: conditions.map((condition) => structuredClone(condition)),
          commands: structuredClone(baseCommands),
        };
      });
      const commands: Command[] = [{ kind: "text", ...(speaker ? { speaker } : {}), body: (args.lockedText as string).trim() }];
      // 막힌 문 칸(부딪힘 발동)은 플레이어가 이미 문 앞 칸에 서 있으므로, stepBack 을 명시(true)하지 않은 기본값에서는 1칸 더 밀어내지 않는다.
      const isBumpDoor = !isPassable(draft, map, gate.x, gate.y);
      const shouldStepBack = args.stepBack === true || (stepBack && !isBumpDoor);
      if (shouldStepBack) {
        const dir = stepBackDir(draft, map, gate, { x, y }, gateCells, anchorDir);
        if (dir) commands.push({ kind: "moveEvent", eventId: "@player", route: { moves: [{ kind: "move", dir }], repeat: false, wait: true } });
        else warnings.push(`문 (${gate.x},${gate.y}) 주변에 걸어서 물러설 칸이 없어 stepBack 을 넣지 않았습니다.`);
      }
      const lockedPage: EventPage = {
        ...structuredClone(base),
        id: `${gate.id}_locked`,
        name: LOCK_PAGE_NAME,
        conditions: [],
        commands,
      };
      gate.pages = [...others, lockedPage, ...openPages];
      pagesOut.push({ eventId: gate.id, pageIds: gate.pages.map((page) => page.id) });
    }

    const where = `${map.name}(${gates.map((gate) => `${gate.x},${gate.y}`).join(" · ")})`;
    return {
      summary: unlock
        ? `문 잠금 해제: ${where} — 조건 없는 이동 페이지로 되돌림`
        : `문 잠금: ${where} ${gates.length}칸 — ${parsed!.alternatives.length > 1 ? `${parsed!.alternatives.length}가지 중 하나` : "조건"}이 참일 때만 열림${stepBack ? " · 못 열면 한 걸음 물러남" : ""}`,
      data: { eventIds: gates.map((gate) => gate.id), pages: pagesOut, ...(parsed ? { unlockWhen: parsed.alternatives } : {}) },
      ...(warnings.length ? { warnings } : {}),
    };
  },
};

export const LOCK_DOOR_TOOLS: readonly ToolDefinition[] = [lockDoor];
