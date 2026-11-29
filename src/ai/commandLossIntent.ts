/**
 * 이벤트 명령 초안이 기존 명령을 빼도 되는지는 사용자 문장의 낱말로 정하지 않는다.
 * 생성기가 intent 와 remove(기존 목록의 인덱스)를 적고, 그 선언이 최종 목록의 차이와 같아야 한다.
 */

export type CommandEditIntent = "append" | "replace" | "delete";

/** 선언과 차이가 맞지 않을 때 사용자에게 보이는 말. 모드 이름·재시도 지시를 넣지 않는다. */
export const DROPPED_COMMANDS_MESSAGE =
  "원래 명령이 빠져서 반영하지 않았어요. 무엇을 어떻게 바꿀지 다시 적어 주세요.";

/** 페이지가 길어 목록 전체를 고칠 수 없을 때. 모델용 모드 이름을 넣지 않는다. */
export const LONG_PAGE_MESSAGE =
  "이 페이지는 명령이 너무 길어 목록 전체를 고칠 수 없어요. 뒤에 더할 내용만 적어 주세요.";

const INTENTS = new Set<CommandEditIntent>(["append", "replace", "delete"]);

export interface CommandEditEnvelope {
  readonly intent: CommandEditIntent;
  readonly remove: readonly number[];
  readonly commands: unknown;
}

export type CommandEditParse =
  | { readonly ok: true; readonly envelope: CommandEditEnvelope }
  | { readonly ok: false; readonly errors: string[] };

function stableJson(value: unknown): string {
  if (Array.isArray(value)) return `[${value.map(stableJson).join(",")}]`;
  if (value && typeof value === "object") {
    const record = value as Record<string, unknown>;
    // JSON.stringify 는 값이 undefined 인 키를 빼 프롬프트에 싣는다. 같은 키를 null 로 남기면
    // 모델이 그대로 복사한 명령이 빠진 명령으로 센다.
    const keys = Object.keys(record).filter((key) => record[key] !== undefined).sort();
    return `{${keys.map((key) => `${JSON.stringify(key)}:${stableJson(record[key])}`).join(",")}}`;
  }
  return JSON.stringify(value) ?? "null";
}

function countsOf(commands: readonly unknown[]): Map<string, number> {
  const counts = new Map<string, number>();
  for (const command of commands) {
    const key = stableJson(command);
    counts.set(key, (counts.get(key) ?? 0) + 1);
  }
  return counts;
}

/** 기존 목록에만 있고 최종 목록에서 개수가 준 명령. 글이 바뀐 명령도 그 자리의 옛 값으로 센다. */
export function removedCommandCounts(before: readonly unknown[], after: readonly unknown[]): Map<string, number> {
  const left = countsOf(before);
  for (const [key, used] of countsOf(after)) {
    const have = left.get(key) ?? 0;
    if (used >= have) left.delete(key);
    else left.set(key, have - used);
  }
  return left;
}

function sameCounts(left: Map<string, number>, right: Map<string, number>): boolean {
  if (left.size !== right.size) return false;
  for (const [key, count] of left) if (right.get(key) !== count) return false;
  return true;
}

function extractJsonValue(text: string): string | null {
  const fenced = text.match(/```(?:json)?\s*([\s\S]*?)```/i);
  const body = (fenced?.[1] ?? text).trim();
  const start = body.search(/[[{]/u);
  if (start < 0) return null;
  const open = body[start];
  const close = open === "[" ? "]" : "}";
  const end = body.lastIndexOf(close);
  if (end <= start) return null;
  return body.slice(start, end + 1);
}

/** 생성기 출력에서 intent·remove·commands 를 읽는다. 배열만 있으면 intent 가 없는 것이다. */
export function parseCommandEditEnvelope(text: string, existingCount: number): CommandEditParse {
  const jsonText = extractJsonValue(text);
  if (!jsonText) return { ok: false, errors: ["응답에서 JSON 객체를 찾지 못했습니다. {intent, remove, commands} 만 출력하세요."] };
  let parsed: unknown;
  try {
    parsed = JSON.parse(jsonText);
  } catch (cause) {
    return { ok: false, errors: [`JSON 파싱 실패: ${cause instanceof Error ? cause.message : String(cause)}`] };
  }
  if (Array.isArray(parsed)) {
    return { ok: false, errors: ["명령 배열만 왔습니다. {intent, remove, commands} 객체가 필요합니다. intent 는 append, replace, delete 중 하나이고, remove 는 빼거나 내용을 바꾸는 기존 명령의 인덱스입니다."] };
  }
  if (!parsed || typeof parsed !== "object") return { ok: false, errors: ["최상위 값이 객체가 아닙니다."] };
  const record = parsed as { intent?: unknown; remove?: unknown; commands?: unknown };
  if (typeof record.intent !== "string" || !INTENTS.has(record.intent as CommandEditIntent)) {
    return { ok: false, errors: ["intent 는 append, replace, delete 중 하나여야 합니다."] };
  }
  if (!Array.isArray(record.remove) || record.remove.some((index) => !Number.isInteger(index))) {
    return { ok: false, errors: ["remove 는 기존 명령 인덱스(정수)의 배열이어야 합니다."] };
  }
  const remove = record.remove as number[];
  if (new Set(remove).size !== remove.length) return { ok: false, errors: ["remove 에 같은 인덱스가 두 번 있습니다."] };
  if (remove.some((index) => index < 0 || index >= existingCount)) {
    return { ok: false, errors: [`remove 의 인덱스가 기존 명령 ${existingCount}개의 범위 밖입니다.`] };
  }
  if (!Array.isArray(record.commands)) return { ok: false, errors: ["commands 는 명령 배열이어야 합니다."] };
  return { ok: true, envelope: { intent: record.intent as CommandEditIntent, remove, commands: record.commands } };
}

/**
 * 선언한 remove 와 최종 목록에서 실제로 빠진 명령이 같은지.
 * 맞으면 null. 틀리면 생성기에게만 보여줄 이유.
 */
export function commandEditMismatch(
  before: readonly unknown[],
  after: readonly unknown[],
  intent: CommandEditIntent,
  remove: readonly number[],
): string | null {
  const declared = countsOf(remove.map((index) => before[index]));
  const actual = removedCommandCounts(before, after);
  if (intent === "append") {
    if (remove.length > 0) return "intent 가 append 인데 remove 가 비어 있지 않습니다.";
    if (actual.size > 0) return "intent 가 append 인데 기존 명령이 최종 목록에서 빠졌습니다.";
    return null;
  }
  if (!sameCounts(declared, actual)) {
    return "remove 에 적은 명령과 최종 목록에서 빠진 명령이 다릅니다.";
  }
  return null;
}

/** 차이가 맞지 않을 때 생성기에게만 붙이는 말. 사용자에게 보이지 않는다. */
export function commandEditRetryNote(reason: string): string {
  return [
    "직전 출력의 intent 와 remove 가 명령 목록의 차이와 맞지 않는다.",
    reason,
    '다시 {"intent":"append"|"replace"|"delete","remove":[기존 목록의 인덱스],"commands":[...]} 만 출력하라.',
    "append 는 remove 가 빈 배열이고, 기존 명령은 commands 에 모두 남긴다.",
    "replace 와 delete 는 빼거나 내용을 바꾸는 기존 명령의 인덱스만 remove 에 적고, 그 명령만 최종 목록에서 빠진다.",
  ].join("\n");
}
