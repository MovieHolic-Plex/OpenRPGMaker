// 공식 Antigravity CLI(`agy acp`) 어댑터 — Google 구독 사용자의 안전한 공식 ACP 경로.
//
// 원칙:
// - 제3자 OAuth 토큰 추출·직접 호출을 쓰지 않고, Google 공식 `agy acp --stdio --process-per-session` JSON-RPC 2.0 서버를 그대로 구동한다.
// - 사용자가 터미널에서 `agy acp --login` 으로 직접 로그인한 상태를 사용한다(토큰을 읽거나 옮기지 않는다).
// - 에디터 도구는 실행마다 뜨는 루프백 MCP 서버(mcpHttpServer.ts)를 ACP `session/new.mcpServers` 로만 연결한다.
// - `--dangerously-skip-permissions` 는 쓰지 않고, `session/request_permission` 에서 `oprn` MCP 도구만 허용하고 내장 셸/파일 도구는 거절한다.

import { spawn, type ChildProcess } from "node:child_process";
import { emptyWorkDir, isTransientCliError, killProcessTree, runShortAsync, sleep } from "./process.ts";
import { planSpawn, resolveBinary } from "./resolveBinary.ts";
import {
  installFields,
  type LocalCliAdapter,
  type LocalCliBilling,
  type LocalCliBlock,
  type LocalCliInstallByOs,
  type LocalCliModel,
  type LocalCliSession,
  type LocalCliSessionOptions,
  type LocalCliStatus,
  type LocalCliUsage,
} from "./types.ts";

export const AGY_MCP_SERVER_NAME = "oprn";
export const AGY_DEFAULT_ROUTINE_MODEL = "gemini-4-argon";
export const AGY_DEFAULT_DEEP_MODEL = "gemini-4-neon";

const ACP_CONTROL_TIMEOUT_MS = 25_000;
const ACP_PROMPT_TIMEOUT_MS = 900_000;

export const AGY_FALLBACK_MODELS: readonly LocalCliModel[] = [
  { id: "gemini-4-neon", label: "Gemini 4 Neon (권장·깊은 작업)", roles: ["deep"] },
  { id: "gemini-4-argon", label: "Gemini 4 Argon (권장·일상)", roles: ["routine"] },
  { id: "gemini-4-carbon", label: "Gemini 4 Carbon" },
  { id: "gemini-4-hydrogen", label: "Gemini 4 Hydrogen" },
  { id: "gemini-3.8-flash", label: "Gemini 3.8 Flash (빠름)" },
  { id: "claude-sonnet-5-5", label: "Claude Sonnet 5.5 (via agy)" },
  { id: "claude-opus-5-5", label: "Claude Opus 5.5 (via agy)" },
];

const AGY_INSTALL_HELP = "Google 공식 Antigravity CLI(agy)를 설치한 뒤 터미널에서 `agy acp --login` 으로 Google 계정에 로그인해 주세요.";
const AGY_INSTALL_URL = "https://antigravity.google/";

export const AGY_INSTALL_BY_OS: LocalCliInstallByOs = {
  win32: { command: "agy acp --login", help: AGY_INSTALL_HELP },
  darwin: { command: "agy acp --login", help: AGY_INSTALL_HELP },
  linux: { command: "agy acp --login", help: AGY_INSTALL_HELP },
};

const EFFORT_SUFFIX_RE = /-(low|medium|high|xhigh|max)$/iu;

/**
 * `agy acp` 실행 인자.
 * - `--include-default-customizations=false`: 사용자 커스텀 지침이 에디터 프롬프트와 충돌하지 않게 끈다.
 * - `--process-per-session`: 클라이언트가 전달한 HTTP MCP 서버가 세션마다 격리·연결되도록 공식 요구 플래그를 켠다.
 * - `--dangerously-skip-permissions` 는 쓰지 않는다(내장 셸·파일 도구 자동 승인 방지).
 */
export function buildAgyAcpArgs(): string[] {
  return [
    "acp",
    "--stdio",
    "--include-default-customizations=false",
    "--process-per-session",
  ];
}

/**
 * `agy models` 출력을 파싱한다.
 * - 로그인됨: `<modelId>\t<label>` 줄들이 반환된다(예: `gemini-4-neon-high\tGemini 4 Neon (High)`).
 * - 미로그인: `Error: Please sign in to view available models.` 문구가 나온다.
 */
export function parseAgyModelsOutput(output: string): { readonly models: LocalCliModel[]; readonly needsLogin: boolean } {
  const text = String(output ?? "");
  const rawModels: { id: string; label: string }[] = [];
  for (const rawLine of text.split(/\r?\n/u)) {
    const line = rawLine.trim();
    if (!line || /^Fetching available models/iu.test(line)) continue;
    const tab = line.indexOf("\t");
    if (tab <= 0) continue;
    const id = line.slice(0, tab).trim();
    const label = line.slice(tab + 1).trim();
    if (/^[a-z0-9._-]+$/iu.test(id) && label) rawModels.push({ id, label });
  }
  if (!rawModels.length) {
    const needsLogin = /please sign in|sign in|login|not logged in|authenticate/iu.test(text);
    return { models: [], needsLogin };
  }
  const byBase = new Map<string, LocalCliModel>();
  for (const fallback of AGY_FALLBACK_MODELS) {
    // 접두 일치가 아니라 «알려진 강도 접미사만 뗀 ID» 로 계열을 맞춘다 — `gemini-4-argon-preview-high` 가 Argon 으로 접히지 않게.
    const hasMatch = rawModels.some((row) => row.id.replace(EFFORT_SUFFIX_RE, "") === fallback.id);
    if (hasMatch) byBase.set(fallback.id, fallback);
  }
  for (const row of rawModels) {
    const baseId = row.id.replace(EFFORT_SUFFIX_RE, "");
    if (!byBase.has(baseId)) {
      const cleanLabel = row.label.replace(/\s*\((low|medium|high|xhigh|max)\)\s*$/iu, "").trim() || baseId;
      byBase.set(baseId, { id: baseId, label: cleanLabel });
    }
  }
  return { models: [...byBase.values()], needsLogin: false };
}

/** 에디터 모델 ID + 추론 강도를 `agy acp` 의 실제 `modelId`(예: `gemini-4-argon-high`)로 맞춘다. */
export function resolveAgyModelId(
  model: string | undefined,
  effort: string | undefined,
  availableIds: readonly string[] = [],
): string | undefined {
  const trimmed = model?.trim();
  if (!trimmed || trimmed === "auto") return undefined;
  const available = new Set(availableIds);
  if (available.size > 0 && available.has(trimmed)) return trimmed;
  if (EFFORT_SUFFIX_RE.test(trimmed)) return trimmed;
  const normalizedEffort = effort === "low" || effort === "medium" || effort === "high" || effort === "xhigh" || effort === "max"
    ? effort
    : "medium";
  const candidates = [
    `${trimmed}-${normalizedEffort}`,
    `${trimmed}-medium`,
    `${trimmed}-high`,
    `${trimmed}-low`,
    trimmed,
  ];
  if (available.size > 0) {
    const hit = candidates.find((candidate) => available.has(candidate));
    if (hit) return hit;
    const variant = availableIds.find((id) => id.replace(EFFORT_SUFFIX_RE, "") === trimmed);
    if (variant) return variant;
  }
  return candidates[0];
}

/**
 * `agy acp` 가 한도 소진 시 `stopReason: "end_turn"` 과 함께 단독 경고 배너만 흘려보내는 경우를 감지한다.
 * 일반 답변 본문에 우연히 포함된 문구와 구분하기 위해 짧은 단독 배너 형식만 일치시킨다.
 */
export function parseAgyQuotaWarning(text: string): string | undefined {
  const trimmed = text.trim();
  if (!trimmed || trimmed.length > 400) return undefined;
  if (/^(?:⚠\s*)?(?:individual quota reached|quota reached|quota exceeded|usage limit reached)\b/iu.test(trimmed)) {
    const resetMatch = trimmed.match(/resets?\s+in\s+([^\n.]+)/iu);
    const suffix = resetMatch ? ` (${resetMatch[1].trim()} 후 초기화)` : "";
    return `Google Antigravity(agy) 구독 한도에 도달했습니다${suffix} — 429 quota exceeded`;
  }
  return undefined;
}

/** 도구 이름이 우리 MCP 서버(`oprn`)의 것으로 «시작» 하는가 — `mcp__oprn__x`·`oprn_x`·`oprn:x`. 이름 중간에 낀 `oprn` 은 인정하지 않는다. */
const OPRN_TOOL_PREFIX_RE = new RegExp(`^(?:mcp__)?${AGY_MCP_SERVER_NAME}(?:_|[:/.\\s])`, "iu");

/**
 * ACP 권한 요청(`session/request_permission`)에서 우리 MCP 도구(및 허용된 세션의 내장 `search_web`)만 허용하고 그 밖은 전부 거절한다(실패 시 닫힘).
 * - 도구를 연결하지 않은 세션(`toolsEnabled=false`, 보조 `complete`)은 어떤 도구 권한도 허용하지 않는다.
 * - `title` 은 에이전트가 쓴 표시 문구라 신뢰하지 않는다: agy 가 알려 준 서버 식별(`serverName`)이 `oprn` 이거나,
 *   도구 이름이 `oprn` 으로 «시작» 할 때만 허용한다. `kind: "mcp"` 만으로는 허용하지 않는다.
 * - 내장 `search_web` 도구는 `serverName` 이 없고 `toolName`/`name` 이 정확히 `"search_web"` 일 때만 허용한다(`title` 은 보지 않는다).
 */
export function shouldApproveAgyPermission(params: unknown, toolsEnabled = true, options: { webSearch?: boolean } = {}): boolean {
  if (!toolsEnabled) return false;
  if (!params || typeof params !== "object") return false;
  const p = params as {
    toolCall?: { title?: unknown; kind?: unknown; toolName?: unknown; name?: unknown; serverName?: unknown; server?: unknown; _meta?: { serverName?: unknown } };
    title?: unknown;
    toolName?: unknown;
    name?: unknown;
    serverName?: unknown;
  };
  const server = String(p.toolCall?.serverName ?? p.toolCall?.server ?? p.toolCall?._meta?.serverName ?? p.serverName ?? "").trim();
  if (server) return server === AGY_MCP_SERVER_NAME;
  const title = String(p.toolCall?.title ?? p.title ?? "").trim();
  const toolName = String(p.toolCall?.toolName ?? p.toolCall?.name ?? p.toolName ?? p.name ?? "").trim();
  if (options.webSearch !== false && toolName === "search_web") return true;
  return OPRN_TOOL_PREFIX_RE.test(toolName) || OPRN_TOOL_PREFIX_RE.test(title);
}

function usageFromAcp(raw: unknown, calls: number): LocalCliUsage | undefined {
  if (!raw || typeof raw !== "object") return undefined;
  const u = raw as Record<string, unknown>;
  const n = (key: string) => (typeof u[key] === "number" && Number.isFinite(u[key]) ? (u[key] as number) : 0);
  const input = n("inputTokens") || n("input_tokens");
  const output = n("outputTokens") || n("output_tokens");
  const cacheRead = n("cachedReadTokens") || n("cached_read_tokens");
  const cacheWrite = n("cachedWriteTokens") || n("cached_write_tokens");
  if (input === 0 && output === 0 && cacheRead === 0 && cacheWrite === 0) return undefined;
  return { input: Math.max(0, input - cacheRead), output, cacheRead, cacheWrite, calls: Math.max(1, calls) };
}

/** ACP `session/update` 알림을 `LocalCliEvent` 로 변환하는 상태 기계(단위 테스트 가능). */
export function createAgyUpdateHandler(
  emit: LocalCliSessionOptions["onEvent"],
): {
  handleUpdate: (sessionId: string, update: Record<string, unknown>) => void;
  resetTurn: () => void;
  snapshot: () => { readonly calls: number; readonly toolCalls: number; readonly text: string };
} {
  let seq = 0;
  let calls = 0;
  let toolCalls = 0;
  let afterDelivery = true;
  let text = "";
  const toolNames = new Map<string, string>();
  const nativeQueries = new Map<string, string>();

  const emitAssistant = (sessionId: string, blocks: LocalCliBlock[]) => {
    if (!blocks.length) return;
    if (afterDelivery) {
      seq += 1;
      calls += 1;
    }
    emit({ kind: "assistant", messageId: `${sessionId || "agy"}:${seq}`, newRequest: afterDelivery, blocks });
    afterDelivery = false;
  };

  return {
    resetTurn() {
      calls = 0;
      toolCalls = 0;
      afterDelivery = true;
      text = "";
      toolNames.clear();
      nativeQueries.clear();
    },
    snapshot() {
      return { calls, toolCalls, text };
    },
    handleUpdate(sessionId, update) {
      const kind = String(update.sessionUpdate ?? "");
      if (kind === "agent_message_chunk") {
        const content = update.content as { type?: string; text?: string } | undefined;
        if (content?.type === "text" && typeof content.text === "string" && content.text) {
          text += content.text;
          emitAssistant(sessionId, [{ type: "text", text: content.text }]);
        }
      } else if (kind === "agent_thought_chunk") {
        const content = update.content as { type?: string; text?: string } | undefined;
        if (content?.type === "text" && typeof content.text === "string" && content.text) {
          emitAssistant(sessionId, [{ type: "thinking", text: content.text }]);
        }
      } else if (kind === "tool_call") {
        const id = String(update.toolCallId ?? update.id ?? "");
        const rawName = String(update.toolName ?? update.name ?? update.title ?? "tool");
        const cleanName = rawName.replace(/^mcp__oprn__/u, "");
        if (id) toolNames.set(id, cleanName);
        // 도구는 «끝난 때» 가 아니라 «시작한 때» 센다 — 쓰기를 시작하고 아직 도는 중에 일시 오류가 나도 같은 프롬프트를 다시 보내지 않게.
        toolCalls += 1;
        const rawInput = (update.args ?? update.rawInput) as { name?: unknown; query?: unknown } | undefined;
        emitAssistant(sessionId, [{
          type: "tool_use",
          name: cleanName,
          ...(typeof rawInput?.name === "string" ? { callee: rawInput.name } : {}),
        }]);
        if (cleanName === "search_web") {
          const callId = id || `agy_ws_${toolCalls}`;
          const query = typeof rawInput?.query === "string" ? rawInput.query.trim() : "";
          nativeQueries.set(callId, query);
          emit({ kind: "native_tool_start", id: callId, name: "web_search", ...(query ? { args: { query } } : {}) });
        }
      } else if (kind === "tool_call_update") {
        const status = String(update.status ?? "");
        if (status === "completed" || status === "failed" || status === "error") {
          const id = String(update.toolCallId ?? update.id ?? "");
          const startedBefore = id !== "" && toolNames.has(id);
          const name = toolNames.get(id) ?? String(update.toolName ?? update.name ?? update.title ?? "").replace(/^mcp__oprn__/u, "");
          // 시작 알림 없이 끝 알림만 온 도구도 한 번은 센다.
          if (!startedBefore) toolCalls += 1;
          if (name === "search_web") {
            const callId = id || `agy_ws_${toolCalls}`;
            const query = nativeQueries.get(callId) ?? "";
            nativeQueries.delete(callId);
            const ok = status === "completed";
            emit({
              kind: "native_tool_end", id: callId, name: "web_search", ok,
              summary: ok ? (query ? `웹 검색: ${query}` : "웹 검색 완료") : "웹 검색 실패",
            });
          }
          emit({ kind: "acknowledged", toolName: name, ok: status === "completed" });
          afterDelivery = true;
        }
      }
    },
  };
}

interface AcpClient {
  call<T = Record<string, unknown>>(method: string, params: unknown, timeoutMs?: number): Promise<T>;
  notify(method: string, params: unknown): void;
  kill(): void;
  readonly alive: boolean;
}

function spawnAgyAcpClient(
  binary: string,
  cwd: string,
  onUpdate: (sessionId: string, update: Record<string, unknown>) => void,
  onStderr: (text: string) => void,
  onRaw?: (line: unknown) => void,
  toolsEnabled = true,
  webSearch = true,
): AcpClient {
  const plan = planSpawn(binary, buildAgyAcpArgs());
  const child: ChildProcess = spawn(plan.command, [...plan.args], {
    cwd,
    env: { ...process.env },
    stdio: ["pipe", "pipe", "pipe"],
    windowsHide: true,
    ...(plan.windowsVerbatimArguments ? { windowsVerbatimArguments: true } : {}),
  });

  let alive = true;
  let nextId = 1;
  let stdoutBuf = "";
  const pending = new Map<number, { resolve: (value: unknown) => void; reject: (error: Error) => void; timer?: ReturnType<typeof setTimeout> }>();

  const failAll = (error: Error) => {
    alive = false;
    for (const entry of pending.values()) {
      if (entry.timer) clearTimeout(entry.timer);
      entry.reject(error);
    }
    pending.clear();
  };

  const writeMsg = (payload: unknown) => {
    if (!alive || !child.stdin || child.stdin.destroyed) throw new Error("Antigravity ACP 프로세스가 이미 종료되었습니다.");
    child.stdin.write(`${JSON.stringify(payload)}\n`);
  };

  const handlePermissionRequest = (id: number | string, params: unknown) => {
    const allowed = shouldApproveAgyPermission(params, toolsEnabled, { webSearch });
    const options = Array.isArray((params as { options?: unknown } | null)?.options)
      ? ((params as { options: Array<{ optionId?: string; kind?: string }> }).options)
      : [];
    const allowOption = options.find((opt) => opt.kind === "allow_once" || opt.kind === "allow_always" || opt.optionId === "allow_once")
      ?? options[0];
    const rejectOption = options.find((opt) => opt.kind === "reject_once" || opt.kind === "reject_always");
    const outcome = allowed && allowOption?.optionId
      ? { outcome: "selected", optionId: allowOption.optionId }
      : rejectOption?.optionId
        ? { outcome: "selected", optionId: rejectOption.optionId }
        : { outcome: "cancelled" };
    try { writeMsg({ jsonrpc: "2.0", id, result: { outcome } }); } catch { /* 이미 닫힘 */ }
  };

  const killClient = () => {
    const wasAlive = alive;
    alive = false;
    try { child.stdin?.end(); } catch { /* 무시 */ }
    killProcessTree(child, Boolean(plan.windowsVerbatimArguments));
    if (wasAlive && pending.size > 0) {
      failAll(new Error("Antigravity ACP 프로세스가 중단되었습니다."));
    }
  };

  // 멀티바이트 한글 UTF-8 문자가 파이프 청크 경계에서 깨지지 않도록 스트림 인코딩을 UTF-8 로 고정한다.
  child.stdout?.setEncoding("utf8");
  child.stderr?.setEncoding("utf8");
  // 자식이 stdin 을 먼저 닫았을 때 EPIPE 가 워커 프로세스를 죽이지 않도록 오류 리스너를 붙인다.
  child.stdin?.on("error", (error) => {
    failAll(error instanceof Error ? error : new Error(String(error)));
  });

  child.stdout?.on("data", (chunk: string) => {
    stdoutBuf += chunk;
    const lines = stdoutBuf.split("\n");
    stdoutBuf = lines.pop() ?? "";
    for (const raw of lines) {
      const trimmed = raw.trim();
      if (!trimmed) continue;
      let parsed: unknown;
      try { parsed = JSON.parse(trimmed); } catch { continue; }
      // `null`·배열·원시값은 ACP 프레임이 아니다 — 필드를 읽다 콜백에서 던지지 않게 건너뛴다.
      if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) continue;
      const msg = parsed as Record<string, unknown>;
      onRaw?.(msg);
      if (typeof msg.id === "number" && pending.has(msg.id) && !("method" in msg)) {
        const entry = pending.get(msg.id)!;
        pending.delete(msg.id);
        if (entry.timer) clearTimeout(entry.timer);
        if (msg.error && typeof msg.error === "object") {
          const errObj = msg.error as { message?: unknown; code?: unknown };
          entry.reject(new Error(String(errObj.message ?? `ACP error ${String(errObj.code ?? "")}`)));
        } else {
          entry.resolve(msg.result);
        }
      } else if (msg.id !== undefined && typeof msg.method === "string") {
        if (!alive) continue;
        if (msg.method === "session/request_permission") {
          handlePermissionRequest(msg.id as number | string, msg.params);
        } else {
          try { writeMsg({ jsonrpc: "2.0", id: msg.id, error: { code: -32601, message: `Unsupported client method: ${msg.method}` } }); } catch { /* 무시 */ }
        }
      } else if (alive && msg.method === "session/update" && msg.params && typeof msg.params === "object") {
        const params = msg.params as { sessionId?: unknown; update?: unknown };
        if (params.update && typeof params.update === "object") {
          onUpdate(String(params.sessionId ?? ""), params.update as Record<string, unknown>);
        }
      }
    }
  });

  child.stderr?.on("data", (chunk: string) => {
    if (chunk.trim()) onStderr(chunk);
  });

  child.on("error", (error) => failAll(error instanceof Error ? error : new Error(String(error))));
  child.on("exit", (code, signal) => failAll(new Error(`Antigravity ACP 프로세스가 종료되었습니다 (code=${code ?? "none"}, signal=${signal ?? "none"})`)));

  return {
    get alive() { return alive; },
    call<T = Record<string, unknown>>(method: string, params: unknown, timeoutMs = ACP_CONTROL_TIMEOUT_MS): Promise<T> {
      return new Promise<T>((resolve, reject) => {
        const id = nextId++;
        const timer = timeoutMs > 0
          ? setTimeout(() => {
            if (!pending.has(id)) return;
            pending.delete(id);
            reject(new Error(`Antigravity ACP ${method} 응답 시간이 초과됐습니다 (${Math.round(timeoutMs / 1000)}초).`));
            killClient();
          }, timeoutMs)
          : undefined;
        timer?.unref?.();
        pending.set(id, { resolve: (v) => resolve(v as T), reject, ...(timer ? { timer } : {}) });
        try {
          writeMsg({ jsonrpc: "2.0", id, method, params });
        } catch (error) {
          if (timer) clearTimeout(timer);
          pending.delete(id);
          reject(error instanceof Error ? error : new Error(String(error)));
        }
      });
    },
    notify(method: string, params: unknown): void {
      try { writeMsg({ jsonrpc: "2.0", method, params }); } catch { /* 이미 닫힘 */ }
    },
    kill: killClient,
  };
}

function openAgySession(
  options: LocalCliSessionOptions,
  toolsEnabled = true,
  onAttemptStart?: () => void,
): LocalCliSession {
  const work = emptyWorkDir("agy");
  const binary = options.binary ?? "agy";
  const allowWebSearch = toolsEnabled && options.webSearch !== false;
  const toolNaming = toolsEnabled
    ? `\n\n## Tool names in this session\nUse the connected '${AGY_MCP_SERVER_NAME}' MCP server tools for every editor action.${allowWebSearch ? " Use your built-in search_web tool when web search is needed." : ""} Never invoke shell, terminal, or local filesystem tools.\n`
    : "";
  const systemAppend = options.systemPrompt + toolNaming;

  let client: AcpClient | undefined;
  let sessionId: string | undefined;
  let resumePending: string | undefined = options.resumeSessionId;
  let queued: string[] = [];
  let closed = false;
  let killed = false;
  let suppressUpdates = false;

  const updates = createAgyUpdateHandler(options.onEvent);

  type AcpInit = {
    agentCapabilities?: { sessionCapabilities?: { resume?: unknown }; session_capabilities?: { resume?: unknown } };
  };
  /** 새 `agy acp` 프로세스를 띄우고 `initialize` 까지 마친다. */
  const startClient = async (): Promise<{ client: AcpClient; init: AcpInit | undefined }> => {
    const spawned = spawnAgyAcpClient(
      binary,
      work.dir,
      (sid, update) => {
        if (!suppressUpdates) updates.handleUpdate(sid, update);
      },
      (text) => options.onEvent({ kind: "stderr", text }),
      options.onRaw,
      toolsEnabled,
      allowWebSearch,
    );
    client = spawned;
    const init = await spawned.call<AcpInit>("initialize", {
      protocolVersion: 1,
      clientCapabilities: {},
      clientInfo: { name: "oprn-studio", version: "1.0.0" },
    }, ACP_CONTROL_TIMEOUT_MS);
    return { client: spawned, init };
  };

  const ensureSession = async (): Promise<{ client: AcpClient; sessionId: string }> => {
    if (client && client.alive && sessionId) return { client, sessionId };
    client?.kill();
    sessionId = undefined;

    const started = await startClient();
    let nextClient = started.client;
    const init = started.init;

    const mcpServers = toolsEnabled
      ? [{
        type: "http",
        name: AGY_MCP_SERVER_NAME,
        url: options.mcpUrl,
        headers: [{ name: "Authorization", value: `Bearer ${options.mcpToken}` }],
      }]
      : [];

    const supportsResume = Boolean(
      init?.agentCapabilities?.sessionCapabilities?.resume ?? init?.agentCapabilities?.session_capabilities?.resume,
    );

    let created: {
      sessionId?: string;
      models?: { currentModelId?: string; availableModels?: Array<{ modelId?: string }> };
    };
    if (resumePending) {
      const targetId = resumePending;
      resumePending = undefined;
      // session/load 는 과거 대화를 session/update 로 재전송하므로, 라이브 턴에 섞이지 않게 억제하고 완료 뒤 초기화한다.
      suppressUpdates = true;
      try {
        const resumeMethod = supportsResume ? "session/resume" : "session/load";
        created = await nextClient.call(resumeMethod, { sessionId: targetId, cwd: work.dir, mcpServers }, ACP_CONTROL_TIMEOUT_MS);
        if (!created?.sessionId) created = { ...created, sessionId: targetId };
      } catch (resumeError) {
        // 중단·종료된 실행은 새 프로세스를 띄우지 않는다.
        if (closed || killed || options.signal?.aborted) throw resumeError;
        // resume/load 가 시간 초과로 프로세스를 죽였다면 죽은 클라이언트로 session/new 를 보내지 말고 새로 띄운다.
        // RPC 만 거절당했고 프로세스가 살아 있으면 같은 클라이언트로 이어 간다.
        if (!nextClient.alive) nextClient = (await startClient()).client;
        created = await nextClient.call("session/new", {
          cwd: work.dir,
          mcpServers,
          _meta: { antigravity: { systemPrompt: { append: systemAppend } } },
        }, ACP_CONTROL_TIMEOUT_MS);
      } finally {
        suppressUpdates = false;
        updates.resetTurn();
      }
    } else {
      created = await nextClient.call("session/new", {
        cwd: work.dir,
        mcpServers,
        _meta: { antigravity: { systemPrompt: { append: systemAppend } } },
      }, ACP_CONTROL_TIMEOUT_MS);
    }

    const sid = typeof created.sessionId === "string" && created.sessionId ? created.sessionId : "";
    if (!sid) throw new Error("Antigravity ACP 가 sessionId 를 반환하지 않았습니다.");
    sessionId = sid;

    const availableIds = (created.models?.availableModels ?? [])
      .map((entry) => entry.modelId)
      .filter((id): id is string => typeof id === "string" && id.length > 0);
    const wantedModel = resolveAgyModelId(options.model, options.effort, availableIds);
    if (wantedModel && wantedModel !== created.models?.currentModelId) {
      await nextClient.call("session/set_model", { sessionId: sid, modelId: wantedModel }, ACP_CONTROL_TIMEOUT_MS).catch(() => {
        // 선택 모델이 지원 목록에 없어도 세션 기본 모델로 계속 진행한다.
      });
    }

    return { client: nextClient, sessionId: sid };
  };

  const abort = () => {
    killed = true;
    if (client?.alive && sessionId) client.notify("session/cancel", { sessionId });
    client?.kill();
    client = undefined;
  };
  options.signal?.addEventListener("abort", abort, { once: true });

  return {
    async prompt(text, images = []) {
      if (closed) throw new Error("세션이 이미 닫혔습니다");
      const prefix = queued.length ? `${queued.join("\n\n")}\n\n` : "";
      queued = [];
      const fullText = prefix + text;

      for (let attempt = 0; ; attempt++) {
        if (closed || killed || options.signal?.aborted) {
          options.onEvent({ kind: "result", ok: false, error: "실행이 중단되었습니다." });
          return;
        }
        onAttemptStart?.();
        updates.resetTurn();
        try {
          const active = await ensureSession();
          const promptBlocks: Array<Record<string, unknown>> = [
            ...images.map((image) => ({ type: "image", mimeType: image.mimeType, data: image.data })),
            { type: "text", text: fullText },
          ];
          const res = await active.client.call<{ stopReason?: string; usage?: unknown; error?: string }>("session/prompt", {
            sessionId: active.sessionId,
            prompt: promptBlocks,
          }, ACP_PROMPT_TIMEOUT_MS);
          const snap = updates.snapshot();
          const usage = usageFromAcp(res?.usage, snap.calls);
          const stopReason = typeof res?.stopReason === "string" ? res.stopReason : undefined;
          if (stopReason && stopReason !== "end_turn") {
            const reasonMsg = stopReason === "cancelled"
              ? "Antigravity ACP 요청이 취소되었습니다."
              : stopReason === "refusal"
                ? "Antigravity ACP 모델이 요청을 거절했습니다."
                : `Antigravity ACP 가 비정상 종료했습니다 (${stopReason}).`;
            options.onEvent({ kind: "result", ok: false, error: reasonMsg, ...(usage ? { usage } : {}), sessionId: active.sessionId });
            return;
          }
          const quotaError = !usage ? parseAgyQuotaWarning(snap.text) : undefined;
          if (quotaError) {
            options.onEvent({ kind: "result", ok: false, error: quotaError, sessionId: active.sessionId });
            return;
          }
          options.onEvent({
            kind: "result",
            ok: true,
            ...(usage ? { usage } : {}),
            sessionId: active.sessionId,
          });
          return;
        } catch (error) {
          const message = error instanceof Error ? error.message : String(error);
          const snap = updates.snapshot();
          client?.kill();
          client = undefined;
          sessionId = undefined;
          if (closed || killed || snap.toolCalls > 0 || !isTransientCliError(message) || attempt >= 2 || options.signal?.aborted) {
            options.onEvent({ kind: "result", ok: false, error: message });
            return;
          }
          await sleep(2500 * (attempt + 1), options.signal);
        }
      }
    },
    steer(text) { queued.push(text); },
    kill() { abort(); },
    async restartSession() {
      if (sessionId) resumePending = sessionId;
      client?.kill();
      client = undefined;
      sessionId = undefined;
    },
    conversationId: () => sessionId ?? resumePending,
    async close() {
      if (closed) return;
      closed = true;
      options.signal?.removeEventListener("abort", abort);
      abort();
      work.remove();
    },
  };
}

function resolveAgyDetectedDefaults(models: readonly LocalCliModel[]): { readonly routine: string; readonly deep: string } {
  const ids = new Set(models.map((m) => m.id));
  const fallback = models[0]?.id;
  const routine = ids.has(AGY_DEFAULT_ROUTINE_MODEL) ? AGY_DEFAULT_ROUTINE_MODEL : (fallback ?? AGY_DEFAULT_ROUTINE_MODEL);
  const deep = ids.has(AGY_DEFAULT_DEEP_MODEL) ? AGY_DEFAULT_DEEP_MODEL : routine;
  return { routine, deep };
}

function inferAgyBilling(models: readonly LocalCliModel[]): { readonly billing: LocalCliBilling; readonly authMethod: string } {
  const hasApiKeyEnv = Boolean(process.env.GEMINI_API_KEY || process.env.GOOGLE_API_KEY || process.env.GOOGLE_GENAI_USE_VERTEXAI);
  // Antigravity 구독 전용 모델(gemini-4-*, claude-*)이 목록에 있고 API 키 환경 변수 강제가 없으면 Google 구독으로 본다.
  const hasSubscriptionCatalog = models.some((m) => /^gemini-4-|^claude-/iu.test(m.id));
  if (hasApiKeyEnv && !hasSubscriptionCatalog) return { billing: "api", authMethod: "API key" };
  if (hasSubscriptionCatalog && !hasApiKeyEnv) return { billing: "subscription", authMethod: "Google ACP" };
  return { billing: "unknown", authMethod: "Google ACP" };
}

export const agyAdapter: LocalCliAdapter = {
  id: "agy",
  label: "Antigravity (agy)",
  echoesResults: false,
  async detect(binary = "agy"): Promise<LocalCliStatus> {
    const base = {
      id: "agy" as const,
      label: "Antigravity (agy)",
      defaults: { routine: AGY_DEFAULT_ROUTINE_MODEL, deep: AGY_DEFAULT_DEEP_MODEL },
      ...installFields(AGY_INSTALL_BY_OS, AGY_INSTALL_URL),
      login: {
        command: "agy acp --login",
        help: "터미널에서 `agy acp --login` 으로 Google 계정에 로그인한 뒤 「연결 확인」을 눌러 주세요.",
      },
    };
    const resolved = resolveBinary(binary);
    if (!resolved) {
      return { ...base, state: "not-installed", stateLabel: "설치 필요", found: false, billing: "unknown", models: [] };
    }
    const ver = await runShortAsync(resolved, ["--version"], 5_000);
    if (ver.enoent) {
      return { ...base, state: "not-installed", stateLabel: "설치 필요", found: false, billing: "unknown", models: [] };
    }
    if (!ver.ok && ver.errorCode && ver.errorCode !== "ETIMEDOUT") {
      return {
        ...base,
        state: "error",
        stateLabel: "확인 실패",
        found: true,
        binaryPath: resolved,
        billing: "unknown",
        models: [],
        problem: ver.errorMessage || ver.stderr.trim() || `실행 오류 (${ver.errorCode})`,
      };
    }
    const version = (ver.stdout || ver.stderr).trim().split(/\r?\n/u)[0]?.trim() || undefined;
    const modelsRes = await runShortAsync(resolved, ["models"], 8_000);
    if (modelsRes.enoent) {
      return { ...base, state: "not-installed", stateLabel: "설치 필요", found: false, billing: "unknown", models: [] };
    }
    const parsed = parseAgyModelsOutput(`${modelsRes.stdout}\n${modelsRes.stderr}`);
    if (parsed.models.length > 0 && !modelsRes.ok) {
      // 한 줄만 찍고 시간 초과·비정상 종료한 조회는 «연결됨» 이 아니다 — 자동 설정이 멀쩡한 다른 CLI 대신 agy 를 고르지 않게.
      return {
        ...base,
        state: "error",
        stateLabel: "확인 실패",
        found: true,
        binaryPath: resolved,
        ...(version ? { version } : {}),
        loggedIn: false,
        billing: "unknown",
        models: parsed.models,
        problem: modelsRes.timedOut
          ? "모델 목록 확인 시간이 초과됐습니다."
          : (modelsRes.errorMessage || modelsRes.stderr.trim() || "Antigravity 모델 목록 조회가 정상 종료하지 않았습니다."),
      };
    }
    if (parsed.models.length > 0) {
      const { billing, authMethod } = inferAgyBilling(parsed.models);
      return {
        ...base,
        defaults: resolveAgyDetectedDefaults(parsed.models),
        state: "ready",
        stateLabel: "연결됨",
        found: true,
        binaryPath: resolved,
        ...(version ? { version } : {}),
        loggedIn: true,
        authMethod,
        billing,
        models: parsed.models,
      };
    }
    if (parsed.needsLogin) {
      return {
        ...base,
        state: "login-required",
        stateLabel: "로그인 필요",
        found: true,
        binaryPath: resolved,
        ...(version ? { version } : {}),
        loggedIn: false,
        billing: "unknown",
        models: AGY_FALLBACK_MODELS,
      };
    }
    return {
      ...base,
      state: "error",
      stateLabel: "확인 실패",
      found: true,
      binaryPath: resolved,
      ...(version ? { version } : {}),
      loggedIn: false,
      billing: "unknown",
      models: AGY_FALLBACK_MODELS,
      problem: modelsRes.timedOut
        ? "모델 목록 확인 시간이 초과됐습니다."
        : (modelsRes.errorMessage || modelsRes.stderr.trim() || "Antigravity 모델 목록을 확인하지 못했습니다."),
    };
  },
  openSession: (options) => openAgySession(options, true),
  async complete(prompt, options) {
    let text = "";
    let result: { ok: boolean; error?: string; usage?: LocalCliUsage } | undefined;
    const session = openAgySession({
      mcpUrl: "",
      mcpToken: "",
      systemPrompt: "Answer concisely and follow the user's format instructions exactly. Do not call any tools, including web search.",
      ...(options?.model ? { model: options.model } : {}),
      ...(options?.effort ? { effort: options.effort } : {}),
      ...(options?.signal ? { signal: options.signal } : {}),
      ...(options?.binary ? { binary: options.binary } : {}),
      onEvent: (event) => {
        if (event.kind === "assistant") {
          for (const block of event.blocks) if (block.type === "text") text += block.text;
        } else if (event.kind === "result") {
          result = { ok: event.ok, ...(event.error ? { error: event.error } : {}), ...(event.usage ? { usage: event.usage } : {}) };
        }
      },
    }, false, () => {
      // 재시도 시 이전 실패 시도의 부분 출력을 지워 성공 시도의 응답만 반환한다.
      text = "";
    });
    try {
      await session.prompt(prompt, options?.images);
    } finally {
      await session.close();
    }
    if (result?.usage) options?.onUsage?.(result.usage);
    if (!result?.ok) throw new Error(result?.error || "Antigravity ACP 호출에 실패했습니다.");
    return text.trim();
  },
};
