import { resolveCommandListAtPath } from "@/editor/eventCommandPaths";
import {
  COMMAND_LOSS_RETRY_NOTE,
  DROPPED_COMMANDS_MESSAGE,
  LONG_PAGE_MESSAGE,
  promptAllowsCommandLoss,
} from "@/ai/commandLossIntent";
import { checkEventCommandScope, eventScopeRefusal, type EventCommandScope } from "@/ai/eventCommandScope";
import { resolveAssistScope, runEventCommandAssist } from "@/ai/eventCommandAssist";
import { loadAiConfig, type AiConfig } from "@/ai/llmClient";
import { EVENT_COMMAND_ASSIST_TOOL, eventCommandAssistTarget } from "./eventCommandAssistTool";
import { validateArgs } from "./jsonSchema";
import { getTool } from "./toolRegistry";
import { normalizeToolArgs, runTool, runToolDefinition, type RunToolOptions } from "./toolRunner";
import { ToolError, type ToolContext, type ToolResult } from "./types";
import type { Project } from "@/project/types";

/** 종류별 개수가 준 명령. 글만 바뀐 대사는 사라진 명령이 아니다. */
export function lostCommandKinds(before: readonly unknown[], after: readonly unknown[]): string[] {
  const was = commandKindCounts(before);
  const now = commandKindCounts(after);
  return [...was].flatMap(([kind, count]) => Array.from({ length: Math.max(0, count - (now.get(kind) ?? 0)) }, () => kind));
}

/** 명령 종류별 개수 — 갈림·선택지 같은 안쪽 목록까지 센다. */
export function commandKindCounts(commands: readonly unknown[]): Map<string, number> {
  const counts = new Map<string, number>();
  const visit = (value: unknown): void => {
    if (Array.isArray(value)) { value.forEach(visit); return; }
    if (!value || typeof value !== "object") return;
    const kind = (value as { kind?: unknown }).kind;
    if (typeof kind === "string" && "kind" in value) counts.set(kind, (counts.get(kind) ?? 0) + 1);
    for (const child of Object.values(value)) if (child && typeof child === "object") visit(child);
  };
  visit(commands);
  return counts;
}

/** Await the tool's lazy data so the synchronous run finds it. A failed load surfaces from run itself. */
export async function prepareTool(name: string, args: Record<string, unknown>, project?: Project): Promise<void> {
  const tool = getTool(name);
  if (tool?.prepare) await tool.prepare(normalizeToolArgs(name, args), project).catch(() => undefined);
}

/** Generate first, then enter the same synchronous draft/lint/commit boundary as other tools. */
export async function runToolAsync(
  ctx: ToolContext, name: string, args: Record<string, unknown>,
  options: RunToolOptions & {
    readonly signal?: AbortSignal;
    readonly eventCommandScope?: EventCommandScope;
    readonly config?: AiConfig;
    readonly chat?: Parameters<typeof runEventCommandAssist>[0]["chat"];
    readonly projectScopeKey?: string;
    readonly generate?: typeof runEventCommandAssist;
  } = {},
): Promise<ToolResult> {
  options.signal?.throwIfAborted();
  if (options.eventCommandScope) {
    const refusal = eventScopeRefusal(options.eventCommandScope, name, args);
    if (refusal) return refusal;
  }
  if (name !== EVENT_COMMAND_ASSIST_TOOL) {
    await prepareTool(name, args, ctx.project);
    options.signal?.throwIfAborted();
    return runTool(ctx, name, args, options);
  }
  const tool = getTool(name)!;
  const normalized = normalizeToolArgs(name, args);
  if (validateArgs(tool.parameters, normalized).length) return runTool(ctx, name, args, options);
  try {
    const before = ctx.project;
    const baseline = JSON.stringify(before);
    const snapshot = structuredClone(before);
    const { event, page } = eventCommandAssistTarget(snapshot, normalized);
    if (!String(normalized.prompt).trim()) throw new ToolError("요청을 입력하세요.", { code: "invalid-args" });
    const scope = normalized.mode === "append" ? "append" : resolveAssistScope(page);
    if (scope === "append" && normalized.mode !== "append") throw new ToolError(
      LONG_PAGE_MESSAGE, { code: "event-assist-scope" },
    );
    const userPrompt = String(normalized.prompt);
    const generateAssist = (prompt: string) => (options.generate ?? runEventCommandAssist)({
      config: options.config ?? loadAiConfig(), chat: options.chat, prompt,
      context: { project: snapshot, mapId: normalized.mapId as string, event, page, scope,
        selection: options.eventCommandScope?.selection, selectionLabel: options.eventCommandScope?.selectionLabel },
      signal: options.signal, projectScopeKey: options.projectScopeKey,
    });
    let result = await generateAssist(userPrompt);
    options.signal?.throwIfAborted();
    // 지우거나 바꾸라는 말이 없는 요청에서 기존 명령이 사라지면 편집이 아니라 파손이다
    // (실측 2026-10-13: 「화면 흔들림 추가」가 기존 화면 숨기기·표시 명령을 지웠다).
    // 그 거절 문구를 사용자에게 바로 보이지 않고, 원래 명령을 남기라고 한 번만 다시 만든다.
    if (result.scope === "page" && lostCommandKinds(page.commands, result.commands).length > 0 && !promptAllowsCommandLoss(userPrompt)) {
      result = await generateAssist(`${userPrompt}\n\n${COMMAND_LOSS_RETRY_NOTE}`);
      options.signal?.throwIfAborted();
      if (result.scope === "page" && lostCommandKinds(page.commands, result.commands).length > 0) {
        throw new ToolError(DROPPED_COMMANDS_MESSAGE, { code: "event-assist-dropped-commands" });
      }
    }
    // Includes changes to resources/references, not just the target command list.
    if (ctx.project !== before || JSON.stringify(ctx.project) !== baseline) {
      throw new ToolError("생성 중 프로젝트가 바뀌었습니다. 최신 상태로 다시 요청하세요.", { code: "stale-project" });
    }
    const isolated: ToolContext = {
      project: ctx.project,
      ...(ctx.currentMapId ? { currentMapId: ctx.currentMapId } : {}),
      ...(ctx.approvedTilesetFamilies ? { approvedTilesetFamilies: ctx.approvedTilesetFamilies } : {}),
    };
    const applied = runToolDefinition(isolated, {
      ...tool,
      run(draft, targetArgs) {
        const target = eventCommandAssistTarget(draft, targetArgs);
        const wasCommands = target.page.commands;
        if (result.scope === "append") {
          // An event or another page can share the original command array, including nested lists.
          const commands = structuredClone(wasCommands);
          const addedCommands = structuredClone(result.commands);
          const selection = options.eventCommandScope?.selection;
          const list = selection?.length ? resolveCommandListAtPath(commands, selection) : null;
          if (list && selection) list.splice(selection[selection.length - 1] + 1, 0, ...addedCommands);
          else commands.push(...addedCommands);
          target.page.commands = commands;
        } else target.page.commands = structuredClone(result.commands);
        // 결과를 말로 못 보면 모델은 성공한 편집 위에 다른 도구로 덮어쓴다(실측 2026-10-13). 무엇이 추가·제거됐는지 적어 준다.
        const label = (command: unknown): string => { const c = command as { kind?: string; commandId?: string }; return c.commandId ? `${c.kind}:${c.commandId}` : String(c.kind); };
        const has = (list: readonly unknown[], command: unknown): boolean => list.some((item) => JSON.stringify(item) === JSON.stringify(command));
        const added = target.page.commands.filter((command) => !has(wasCommands, command)).map(label);
        const removed = wasCommands.filter((command) => !has(target.page.commands, command)).map(label);
        return {
          summary: `이벤트 '${target.event.id}' 페이지 '${target.page.id}' 명령 ${target.page.commands.length}개로 수정 — 추가 [${added.join(", ") || "없음"}], 제거 [${removed.join(", ") || "없음"}] (추가한 것이 요청한 전부면 더 고치지 말고 끝낸다)`,
          data: { mapId: targetArgs.mapId, eventId: target.event.id, pageId: target.page.id, scope: result.scope, attempts: result.attempts },
        };
      },
    }, normalized, { ...options, dryRun: false });
    if (applied.ok) {
      const scopeCheck = checkEventCommandScope(before, isolated.project, {
        mapId: normalized.mapId as string, eventId: normalized.eventId as string, pageId: normalized.pageId as string,
      });
      if (!scopeCheck.ok) throw new ToolError(scopeCheck.reason, { code: "event-page-scope" });
      if (!options.dryRun) ctx.project = isolated.project;
    }
    return applied;
  } catch (cause) {
    options.signal?.throwIfAborted();
    const message = cause instanceof Error ? cause.message : String(cause);
    return { ok: false, summary: message, issues: [{ severity: "error", code: cause instanceof ToolError ? cause.code : "event-assist-failed", message }] };
  }
}
