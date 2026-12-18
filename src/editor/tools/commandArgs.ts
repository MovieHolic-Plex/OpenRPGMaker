// 저수준 이벤트/커먼 이벤트 툴의 commands 입력 보정과 오류 힌트.
// 도메인 컴파일러를 우선 쓰되, 커스텀 로직이 필요할 때만 이 경로가 원시 커맨드를 받는다.

import { validateCommandArray } from "@/project/io/shapeCommandFields";
import type { Command } from "@/project/types";
import { canonicalizeCommandFieldAliases } from "@/project/eventCommands/commandFieldAliases";
import { scriptSourceHash } from "@/project/script/types";
import { ToolError } from "./types";

type RecordValue = Record<string, unknown>;

const ONE_COMMAND_EXAMPLE = `{"commands":[{"kind":"text","body":"안녕하세요"}]}`;
const SINGLE_OBJECT_ARRAY_MARK = "__oprnSingleObjectArray";

export const LOW_LEVEL_COMMAND_SHAPE_HINT =
  `커맨드 kind는 문자열. 형식이 어려우면 event_command_assist나 고수준 툴을 사용하라. 올바른 1커맨드 예시 JSON: ${ONE_COMMAND_EXAMPLE}`;

function isRecord(value: unknown): value is RecordValue {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function describeValue(value: unknown): string {
  if (value === undefined) return "undefined";
  if (value === null) return "null";
  if (Array.isArray(value)) return `array(length:${value.length})`;
  switch (typeof value) {
    case "object": {
      const keys = Object.keys(value as RecordValue).slice(0, 4);
      return keys.length > 0 ? `object(keys:${keys.join(",")})` : "object";
    }
    case "string":
      return `string(${JSON.stringify(value.length > 40 ? `${value.slice(0, 40)}...` : value)})`;
    case "number":
      return Number.isFinite(value) ? `number(${value})` : "number(non-finite)";
    case "boolean":
      return `boolean(${value})`;
    case "bigint":
      return "bigint";
    case "function":
      return "function";
    case "symbol":
      return "symbol";
    case "undefined":
      return "undefined";
  }
  return "unknown";
}

function commandShapeError(message: string): ToolError {
  return new ToolError(`${message} ${LOW_LEVEL_COMMAND_SHAPE_HINT}`, { code: "invalid-args" });
}

export function normalizeLowLevelCommandArray(value: unknown, label: string, warnings?: string[]): Command[] {
  if (value === undefined || value === null) return [];
  if (Array.isArray(value)) {
    if ((value as unknown as Record<string, unknown>)[SINGLE_OBJECT_ARRAY_MARK] === true) {
      warnings?.push(`${label} 단일 커맨드 객체를 Command[] 배열로 감쌌습니다.`);
    }
    canonicalizeCommandFieldAliases(value, (fixed) => warnings?.push(`${label}: ${fixed}`));
    return value as Command[];
  }
  if (isRecord(value)) {
    warnings?.push(`${label} 단일 커맨드 객체를 Command[] 배열로 감쌌습니다.`);
    const wrapped: unknown[] = [value];
    canonicalizeCommandFieldAliases(wrapped, (fixed) => warnings?.push(`${label}: ${fixed}`));
    return wrapped as Command[];
  }
  throw commandShapeError(
    `커맨드 형식 오류: ${label}은 Command[] 배열 또는 단일 Command 객체여야 합니다. 실제 타입: ${describeValue(value)}.`
  );
}

export function validateLowLevelCommandArray(label: string, commands: readonly Command[]): void {
  const failures = collectKindShapeFailures(label, commands);
  if (failures.length > 0) {
    throw commandShapeError(`커맨드 형식 오류:\n- ${failures.join("\n- ")}`);
  }
  const scripts = uncompiledScriptPaths(label, commands, 0);
  if (scripts.length > 0) {
    throw new ToolError(
      `Script commands cannot be written by hand: ${scripts.join("; ")}. `
      + "Write scripts with author_script (insert), edit_script (change) or write_event_as_script (whole page) — they compile the TypeScript. "
      + "When you resend an existing page, copy its script command unchanged (source, compiled and sourceHash together).",
      { code: "script-not-compiled" },
    );
  }
  try {
    validateCommandArray(label, commands);
  } catch (cause) {
    const detail = cause instanceof Error ? cause.message : String(cause);
    throw commandShapeError(`커맨드 형식 오류: ${detail}.`);
  }
}

function collectKindShapeFailures(label: string, value: unknown): string[] {
  if (!Array.isArray(value)) return [];
  const failures: string[] = [];
  for (const [index, raw] of value.entries()) {
    const path = `${label}[${index}]`;
    if (!isRecord(raw)) {
      failures.push(`${path}: 기대 형식 Command object, 실제 타입 ${describeValue(raw)}`);
      continue;
    }
    if (typeof raw.kind !== "string") {
      failures.push(`${path}.kind: 기대 형식 string, 실제 타입 ${describeValue(raw.kind)}`);
      continue;
    }
    // 키 이름에 따옴표·공백이 섞인 것은 JSON 을 잘못 옮겨 적은 것이다(실측 2026-10-13: `"\"eventId"` — 이동 명령의 eventId 가 조용히 사라졌다).
    const strayKeys = Object.keys(raw).filter((key) => /["'\s]/u.test(key));
    if (strayKeys.length > 0) {
      failures.push(`${path}: 키 이름이 깨졌습니다(${strayKeys.map((key) => JSON.stringify(key)).join(", ")}) — 따옴표·공백 없는 정확한 필드 이름으로 다시 적으세요.`);
      continue;
    }
    if (raw.kind === "text" && typeof raw.body !== "string") {
      failures.push(`${path}.body: 대사는 string body가 필요합니다. 예: {kind:"text",body:"안녕하세요"}`);
    }
    if (raw.kind === "moveEvent" && (raw.route === null || typeof raw.route !== "object" || Array.isArray(raw.route) || !Array.isArray((raw.route as RecordValue).moves))) {
      failures.push(`${path}.route: 이동 경로는 route 객체 하나입니다 — 실제 ${describeValue(raw.route)}. `
        + `예: {kind:"moveEvent",eventId:"npc_a",route:{moves:[{kind:"move",dir:"down"},{kind:"turn",dir:"left"}],repeat:false,wait:true}} `
        + `(방향 문자열 "down"·"turn_left" 목록도 받는다. 점프·투명도 같은 다른 걸음은 MoveCommand 객체로).`);
      continue;
    }
    if (raw.kind === "changeParty" && raw.action !== "add" && raw.action !== "remove" && raw.action !== "lead") {
      failures.push(`${path}.action: 파티 편성은 action:"add"(합류)·"remove"(이탈)·"lead"(선두 교대)입니다 — op 는 쓰지 않습니다. 실제 값 ${describeValue(raw.action)}. 예: {kind:"changeParty",actorId:"actor_x",action:"add"}`);
    }
    if (raw.kind === "text" && typeof raw.body === "string" && /\\n(?!\[)/u.test(raw.body)) {
      failures.push(`${path}.body: 문자형 역슬래시+n 대신 실제 줄바꿈을 넣으세요. 배우 이름 제어문자 \\n[번호]는 그대로 사용할 수 있습니다.`);
    }
    // 도구 결과의 엔진 좌표를 대사에 옮겨 적으면 플레이어에게 「엘리베이터(8,4)」 가 보인다(2026-10-17 r4-rom-d).
    if (raw.kind === "text" && typeof raw.body === "string" && /[(（]\s*\d{1,3}\s*,\s*\d{1,3}\s*[)）]/u.test(raw.body)) {
      failures.push(`${path}.body: 대사에 좌표 괄호 (x,y) 를 쓰지 않습니다 — 플레이어에게 엔진 좌표가 보입니다. 장소 이름(「북쪽 엘리베이터」 「산책로 끝 전망대」)으로 바꾸세요.`);
    }
    if (raw.kind === "chance" && !Array.isArray(raw.branches)) {
      failures.push(`${path}: 확률(chance)은 branches 배열을 한 명령 안에 담습니다 — 각 항목은 {label?, weight, then:[]} 입니다. `
        + `실제 branches ${describeValue(raw.branches)}. `
        + `예: {kind:"chance",branches:[{label:"물약",weight:70,then:[{kind:"changeItem",itemId:"item_potion",op:"+=",amount:1}]},{label:"없음",weight:30,then:[]}]}`);
      continue;
    }
    if (raw.kind === "fork" && (!isRecord(raw.condition) || !Array.isArray(raw.then))) {
      failures.push(`${path}: 조건 분기(fork)는 condition 객체 하나와 then 배열을 한 명령 안에 담습니다 — 뒤따르는 명령을 형제로 두는 「조건 시작/끝」 표기가 아닙니다. `
        + `실제 condition ${describeValue(raw.condition)}, then ${describeValue(raw.then)}. `
        + `예: {kind:"fork",condition:{kind:"variable",variableId:"var_day",op:">=",value:6},then:[{kind:"text",body:"축제 날이다!"}],else:[{kind:"text",body:"아직이다."}]} `
        + `(조건 여러 개는 condition:{kind:"all",conditions:[…]}).`);
      continue;
    }
    failures.push(...nestedKindShapeFailures(path, raw));
  }
  return failures;
}

function nestedKindShapeFailures(path: string, command: RecordValue): string[] {
  switch (command.kind) {
    case "choices":
      return choicesFailures(path, command);
    case "presentItem":
      return [
        ...choicesFailures(path, command),
        ...(command.otherwiseBranch === undefined ? [] : collectKindShapeFailures(`${path}.otherwiseBranch`, command.otherwiseBranch)),
      ];
    case "fork":
      return [
        ...collectKindShapeFailures(`${path}.then`, command.then),
        ...(command.else === undefined ? [] : collectKindShapeFailures(`${path}.else`, command.else)),
      ];
    case "chance": {
      const branches = Array.isArray(command.branches) ? command.branches : [];
      return branches.flatMap((branch, index) => {
        if (!isRecord(branch)) return [];
        return collectKindShapeFailures(`${path}.branches[${index}].then`, branch.then);
      });
    }
    case "loop":
      return collectKindShapeFailures(`${path}.body`, command.body);
    case "shop":
      return command.transactionBranch === undefined
        ? []
        : collectKindShapeFailures(`${path}.transactionBranch`, command.transactionBranch);
    case "inn":
      return [
        ...(command.stayedBranch === undefined ? [] : collectKindShapeFailures(`${path}.stayedBranch`, command.stayedBranch)),
        ...(command.cancelledBranch === undefined ? [] : collectKindShapeFailures(`${path}.cancelledBranch`, command.cancelledBranch)),
        ...(command.notEnoughBranch === undefined ? [] : collectKindShapeFailures(`${path}.notEnoughBranch`, command.notEnoughBranch)),
      ];
    case "promoteActor":
    case "evolveMonster":
      return [
        ...(command.successBranch === undefined ? [] : collectKindShapeFailures(`${path}.successBranch`, command.successBranch)),
        ...(command.failureBranch === undefined ? [] : collectKindShapeFailures(`${path}.failureBranch`, command.failureBranch)),
      ];
    default:
      return [];
  }
}

function choicesFailures(path: string, command: RecordValue): string[] {
  const failures: string[] = [];
  if (Array.isArray(command.options)) {
    for (const [index, rawOption] of command.options.entries()) {
      if (!isRecord(rawOption)) continue;
      failures.push(...collectKindShapeFailures(`${path}.options[${index}].branch`, rawOption.branch));
    }
  }
  if (command.cancelBranch !== undefined) {
    failures.push(...collectKindShapeFailures(`${path}.cancelBranch`, command.cancelBranch));
  }
  return failures;
}

/**
 * Is this script command something only the script tools may write? A script must carry `compiled` JavaScript
 * built from exactly its `source` (`sourceHash`) — the game runs `compiled` only, so a hand-written or edited
 * source without a compile would silently run old or invented code. Empty scripts (no source, no code) are no-ops.
 */
export function scriptCommandProblem(command: Record<string, unknown>): string | undefined {
  const source = typeof command.source === "string" ? command.source : "";
  const compiled = typeof command.compiled === "string" ? command.compiled : "";
  if (!source.trim() && !compiled.trim()) return undefined;
  if (!compiled.trim()) return "has no compiled code";
  if (command.sourceHash !== scriptSourceHash(source)) return "was not compiled from this source";
  return undefined;
}

/** Every `script` command (any depth: option branches and every nested command list) failing scriptCommandProblem. */
function uncompiledScriptPaths(path: string, value: unknown, depth: number): string[] {
  if (!Array.isArray(value) || depth > 40) return [];
  const out: string[] = [];
  for (const [index, raw] of value.entries()) {
    if (!isRecord(raw)) continue;
    const here = `${path}[${index}]`;
    if (raw.kind === "script") {
      const problem = scriptCommandProblem(raw);
      if (problem) out.push(`${here} ${problem}`);
    }
    for (const [key, child] of Object.entries(raw)) {
      if (!Array.isArray(child) || child.length === 0) continue;
      if (key === "options") {
        child.forEach((option, optionIndex) => {
          if (isRecord(option)) out.push(...uncompiledScriptPaths(`${here}.options[${optionIndex}].branch`, option.branch, depth + 1));
        });
        continue;
      }
      if (isRecord(child[0]) && typeof child[0].kind === "string") out.push(...uncompiledScriptPaths(`${here}.${key}`, child, depth + 1));
    }
  }
  return out;
}
