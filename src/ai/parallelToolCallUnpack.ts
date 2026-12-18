// ai/parallelToolCallUnpack.ts
// OpenAI / Codex 계열 모델이 Responses API(parallel_tool_calls:true) 또는 호환 게이트웨이에서
// 내부 병렬 래퍼(`multi_tool_use.parallel` 또는 namespace 가 벗겨진 `parallel`)를 그대로 내보낼 때
// 이를 개별 툴 호출로 풀어 준다.
//
// 왜 필요한가(2026-12-08 실측):
//  - `@earendil-works/pi-ai` 의 Responses 파서는 `{ namespace: "multi_tool_use", name: "parallel" }` 를
//    `toolCall` 블록에 그대로 싣는다.
//  - `ohMyPiPiAiRuntime.assistantToOpenAI()` 가 `namespace` 를 버리고 `function.name = "parallel"` 만
//    넘기면, `AssistantSession` / `runTool` 이 `알 수 없는 툴: parallel` 을 5회 이상 연속으로 뱉는다.
//  - `tool_uses` 배열이 유효하면 개별 호출로 언팩해 정상 실행하고, `tool_uses` 가 없는 잘못된 `parallel`
//    호출(예: 컷신 `parallel` 비트 혼동)은 언팩하지 않고 명확한 교정 안내를 돌려준다.

export interface UnpackedToolUse {
  readonly name: string;
  readonly arguments: Record<string, unknown>;
}

export interface OpenAiToolCallLike {
  readonly id: string;
  readonly type: "function";
  readonly function: {
    readonly name: string;
    readonly arguments: string;
  };
}

const PARALLEL_WRAPPER_NAMES = new Set([
  "parallel",
  "multi_tool_use.parallel",
  "multi_tool_use:parallel",
]);

const RECIPIENT_PREFIX_RE = /^(?:functions|default_api|tools)[.:/]/iu;

const MAX_UNPACKED_TOOL_USES = 64;
const MAX_CALL_ID_LENGTH = 64;

export const PARALLEL_WRAPPER_REJECTION_HINT =
  "parallel / multi_tool_use.parallel 래퍼 툴은 지원하지 않습니다. 여러 툴을 동시에 부르려면 래퍼로 감싸지 말고 필요한 도구들을 각각 개별 tool_call로 직접 호출하세요(컷신·오프닝 동시 연출이라면 script_cutscene 또는 author_opening_stage의 beats 배열 안에 {kind:\"parallel\", beats:[...]}로 넣으세요).";

export const PARALLEL_WRAPPER_REJECTION_HINT_EN =
  "Do not call a \"parallel\" / \"multi_tool_use.parallel\" wrapper tool — emit each tool call directly in the same response instead (for simultaneous cutscene/opening beats, put {kind:\"parallel\", beats:[...]} inside script_cutscene or author_opening_stage).";

function isPlainObject(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

/** `multi_tool_use.parallel` 또는 namespace 가 벗겨진 `parallel` 래퍼 이름인지 판별한다. */
export function isParallelWrapperToolName(name: string, namespace?: string): boolean {
  const normalized = name.trim().toLowerCase();
  if (normalized === "multi_tool_use.parallel" || normalized === "multi_tool_use:parallel") return true;
  if (normalized !== "parallel") return false;
  if (namespace === undefined) return true;
  const ns = namespace.trim().toLowerCase();
  return ns === "" || ns === "multi_tool_use";
}

/** OpenAI `recipient_name` 의 네임스페이스 접두(`functions.`, `default_api.` 등)를 뗀다. */
export function stripToolRecipientPrefix(raw: string): string {
  return raw.trim().replace(RECIPIENT_PREFIX_RE, "").trim();
}

function parseArgsObject(raw: unknown): Record<string, unknown> | null {
  if (isPlainObject(raw)) return raw;
  if (typeof raw !== "string") return null;
  const trimmed = raw.trim();
  if (!trimmed) return null;
  try {
    const parsed: unknown = JSON.parse(trimmed);
    return isPlainObject(parsed) ? parsed : null;
  } catch {
    return null;
  }
}

/**
 * `multi_tool_use.parallel` 의 인자(`{ tool_uses: [...] }`)를 개별 툴 호출 목록으로 푼다.
 * 유효한 `tool_uses` 배열이 아니거나 항목 중 하나라도 해석 불가면 `null` 을 돌려줘 원 호출을 건드리지 않는다.
 */
export function unpackParallelToolUses(rawArgs: unknown): readonly UnpackedToolUse[] | null {
  const parsed = parseArgsObject(rawArgs);
  if (!parsed) return null;
  const uses = parsed.tool_uses;
  if (!Array.isArray(uses) || uses.length === 0 || uses.length > MAX_UNPACKED_TOOL_USES) return null;

  const out: UnpackedToolUse[] = [];
  for (const entry of uses) {
    if (!isPlainObject(entry)) return null;
    const rawName = entry.recipient_name ?? entry.name ?? entry.tool_name ?? entry.tool;
    if (typeof rawName !== "string") return null;
    const name = stripToolRecipientPrefix(rawName);
    if (!name || PARALLEL_WRAPPER_NAMES.has(name.toLowerCase())) return null;

    const rawParams = entry.parameters ?? entry.arguments ?? entry.args;
    let args: Record<string, unknown>;
    if (rawParams === undefined || rawParams === null) {
      args = {};
    } else if (isPlainObject(rawParams)) {
      args = rawParams;
    } else if (typeof rawParams === "string") {
      const trimmed = rawParams.trim();
      if (!trimmed) {
        args = {};
      } else {
        const parsedParams = parseArgsObject(trimmed);
        if (!parsedParams) return null;
        args = parsedParams;
      }
    } else {
      return null;
    }

    out.push({ name, arguments: args });
  }
  return out;
}

/**
 * 언팩된 하위 호출마다 유일하고 OpenAI Responses API 규격(≤64자, `|fc_*` 미재사용)에 맞는 id 를 만든다.
 */
export function makeUnpackedCallId(parentId: string, subIndex: number, used: Set<string>): string {
  const callPart = parentId.split("|")[0]?.trim() || "call_parallel";
  let suffix = `_${subIndex}`;
  let base = callPart.slice(0, Math.max(1, MAX_CALL_ID_LENGTH - suffix.length));
  let candidate = `${base}${suffix}`;
  let bump = subIndex;
  while (used.has(candidate)) {
    bump += 1;
    suffix = `_${bump}`;
    base = callPart.slice(0, Math.max(1, MAX_CALL_ID_LENGTH - suffix.length));
    candidate = `${base}${suffix}`;
  }
  used.add(candidate);
  return candidate;
}

/**
 * OpenAI Chat Completions 형식의 `tool_calls` 배열에서 `multi_tool_use.parallel` / `parallel`
 * 래퍼 호출을 찾아 개별 호출로 펼친다. 언팩 대상이 없으면 원 배열과 같은 내용을 유지한다.
 */
export function expandOpenAiToolCalls<T extends OpenAiToolCallLike>(calls: readonly T[]): T[] {
  const used = new Set<string>();
  const out: T[] = [];
  for (const call of calls) {
    if (isParallelWrapperToolName(call.function.name)) {
      const unpacked = unpackParallelToolUses(call.function.arguments);
      if (unpacked) {
        for (const [subIndex, sub] of unpacked.entries()) {
          out.push({
            ...call,
            id: makeUnpackedCallId(call.id, subIndex, used),
            type: "function",
            function: {
              name: sub.name,
              arguments: JSON.stringify(sub.arguments),
            },
          });
        }
        continue;
      }
    }
    let id = call.id;
    if (used.has(id)) id = makeUnpackedCallId(id, out.length, used);
    else used.add(id);
    out.push(id === call.id ? call : { ...call, id });
  }
  return out;
}

/**
 * `@earendil-works/pi-agent-core` 의 assistant `message.content` 배열 안 `toolCall` 블록에서
 * `multi_tool_use.parallel` / `parallel` 래퍼를 제자리에서 개별 `toolCall` 블록으로 펼친다.
 */
export function expandPiContentParallelToolCalls(content: unknown[]): boolean {
  const used = new Set<string>();
  for (const block of content) {
    if (isPlainObject(block) && block.type === "toolCall" && typeof block.id === "string") {
      used.add(block.id);
    }
  }
  let changed = false;
  const next: unknown[] = [];
  for (const block of content) {
    if (
      isPlainObject(block) &&
      block.type === "toolCall" &&
      typeof block.name === "string" &&
      isParallelWrapperToolName(block.name, typeof block.namespace === "string" ? block.namespace : undefined)
    ) {
      const unpacked = unpackParallelToolUses(block.arguments);
      if (unpacked) {
        changed = true;
        const parentId = typeof block.id === "string" ? block.id : "call_parallel";
        for (const [subIndex, sub] of unpacked.entries()) {
          next.push({
            type: "toolCall",
            id: makeUnpackedCallId(parentId, subIndex, used),
            name: sub.name,
            arguments: sub.arguments,
          });
        }
        continue;
      }
    }
    next.push(block);
  }
  if (changed) {
    content.splice(0, content.length, ...next);
  }
  return changed;
}
