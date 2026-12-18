// player/interpreter/pluginCommand.ts — Executes `{ kind: "pluginCommand", pluginId, command, args }` via PluginHost.
import { pushFrame } from "@/player/interpreter/stack";
import type { CommandExecution, Frame, InterpreterState } from "@/player/interpreter/types";
import type { ExecuteCommandFn, HostContext } from "@/player/script/hostApi";
import { requestScriptEngine, scriptEngineLoadFailure, scriptEngineModule } from "@/player/script/engine";
import { recordScriptLog } from "@/player/script/scriptLog";
import { applyPluginFieldActionsToSession, getSessionPluginHost, PluginHost, registerSessionPluginHost } from "@/player/plugins/pluginHost";
import type { Command } from "@/project/types";

type PluginEventCommand = Extract<Command, { kind: "pluginCommand" }>;

const ENGINE_POLL_LIMIT = 400;
const enginePolls = new WeakMap<Frame, number>();

export function executePluginCommand(
  state: InterpreterState,
  frame: Frame,
  command: PluginEventCommand,
  exec: ExecuteCommandFn,
): CommandExecution {
  const pluginId = command.pluginId.trim();
  const cmdId = command.command.trim();
  if (!pluginId || !cmdId) {
    frame.pc += 1;
    return { kind: "continue" };
  }

  let host = getSessionPluginHost(state.session);
  if (!host) {
    const project = state.project;
    if (!project) {
      frame.pc += 1;
      return { kind: "continue" };
    }
    const enabled = project.plugins?.some((p) => p.id === pluginId && p.enabled && p.compiled.trim().length > 0);
    if (!enabled) {
      recordScriptLog("log", `Plugin "${pluginId}" is not enabled; skipping command "${cmdId}".`, `plugin:${pluginId}`);
      frame.pc += 1;
      return { kind: "continue" };
    }
    const mod = scriptEngineModule();
    if (!mod) {
      const failure = scriptEngineLoadFailure();
      if (failure) {
        recordScriptLog("error", `Plugin engine unavailable: ${failure}`, `plugin:${pluginId}`);
        frame.pc += 1;
        return { kind: "continue" };
      }
      requestScriptEngine();
      const polls = (enginePolls.get(frame) ?? 0) + 1;
      if (polls > ENGINE_POLL_LIMIT) {
        enginePolls.delete(frame);
        recordScriptLog("error", `Timed out waiting for QuickJS engine for plugin "${pluginId}".`, `plugin:${pluginId}`);
        frame.pc += 1;
        return { kind: "continue" };
      }
      enginePolls.set(frame, polls);
      frame.pc -= 1;
      return { kind: "pause", pending: "wait", step: { kind: "wait", ms: 16 } };
    }
    enginePolls.delete(frame);
    const playSession = state.session as import("@/project/session").PlaySession;
    host = new PluginHost(
      project,
      playSession,
      {
        fieldBridge: {
          executeActions: (actions) => {
            applyPluginFieldActionsToSession(project, playSession, project.maps[playSession.currentMapId], actions);
          },
        },
      },
      mod,
    );
    registerSessionPluginHost(state.session, host);
  }

  const hostCtx: HostContext = { state, exec, source: `plugin:${pluginId}.${cmdId}` };
  const outcome = host.runCommand(pluginId, cmdId, command.args, hostCtx);

  if (!outcome.ok) {
    recordScriptLog("error", outcome.error ?? `Plugin command ${pluginId}.${cmdId} failed.`, `plugin:${pluginId}`);
    frame.pc += 1;
    return { kind: "continue" };
  }
  if (outcome.queuedCommands.length > 0 && pushFrame(state, outcome.queuedCommands)) {
    return { kind: "continue" };
  }
  frame.pc += 1;
  return { kind: "continue" };
}
