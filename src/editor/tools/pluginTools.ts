// editor/tools/pluginTools.ts — AI Assistant tools for OPRN Plugin v1 (Phase 1–4, openwiki/plugins.md).
// Bun-worker-safe: zero browser-only DOM imports.
import { detachedDraftOrigin } from "@/editor/detachedDraftMemory";
import { buildProjectPluginRecord, compilePlugin, preparePluginCompiler } from "@/editor/plugins/compilePlugin";
import { runPluginEditorAction, runPluginEditorAiTool, runPluginEditorLintSync } from "@/editor/plugins/editorPluginHost";
import { PluginHost } from "@/player/plugins/pluginHost";
import { preloadScriptEngine, scriptEngineModule } from "@/player/script/engine";
import {
  PLUGIN_LIMITS,
  PLUGIN_STARTER_TEMPLATES,
  coercePluginParams,
  diffPluginPermissions,
  formatUntrustedPluginPromptBlock,
} from "@/project/plugins";
import { startSession } from "@/project/session";
import type { Project } from "@/project/types";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";

const preparePluginRuntime = async (): Promise<void> => {
  await Promise.all([preparePluginCompiler(), preloadScriptEngine()]);
};

const str = (v: unknown): string => (typeof v === "string" ? v.trim() : "");

function formatDiags(diags: readonly { readonly line: number; readonly column: number; readonly severity: string; readonly message: string }[]): string {
  return diags.slice(0, 12).map((d) => `L${d.line}:${d.column} ${d.severity}: ${d.message}`).join("\n");
}

const listPluginsTool: ToolDefinition = {
  name: "list_plugins",
  mode: "read",
  description:
    "List installed sandboxed plugins (Phase 1–4) with their enabled state, permissions, parameters, commands, hooks, and Phase 4 editor actions/AI tools. Also lists built-in starter template IDs.",
  parameters: {
    type: "object",
    properties: {
      includeSource: { type: "boolean", description: "Include TypeScript source code for each plugin (default false)." },
    },
  },
  run(project: Project, args): ToolExecResult {
    const includeSource = args.includeSource === true;
    const plugins = [...(project.plugins ?? [])].sort((a, b) => a.order - b.order);
    return {
      summary: `${plugins.length} plugin(s) installed.`,
      data: {
        promptBlock: formatUntrustedPluginPromptBlock(plugins),
        plugins: plugins.map((p) => ({
          id: p.id,
          name: p.manifest.name,
          version: p.manifest.version,
          enabled: p.enabled,
          order: p.order,
          permissions: p.manifest.permissions,
          params: p.params,
          commands: p.manifest.commands ?? [],
          hooks: p.manifest.hooks ?? [],
          menuTabs: p.manifest.menuTabs ?? [],
          editor: p.manifest.editor,
          ...(includeSource ? { source: p.source } : {}),
        })),
        starterTemplates: PLUGIN_STARTER_TEMPLATES.map((t) => ({ id: t.id, title: t.title, category: t.category, phases: t.phases })),
      },
    };
  },
};

const upsertPluginTool: ToolDefinition = {
  name: "upsert_plugin",
  mode: "write",
  description:
    "Compile and install/update a sandboxed TypeScript plugin (`export default definePlugin({ ... })`) or install a built-in starter template by `templateId`. Enforces static security scan, TS5 type-check, QuickJS manifest extraction, and permission escalation checks.",
  parameters: {
    type: "object",
    properties: {
      source: { type: "string", description: "Self-contained TypeScript plugin source exporting default definePlugin({...})." },
      templateId: { type: "string", description: "Optional built-in starter template id (stamina-dash, roguelike-relics, new-game-plus, dialogue-csv-sync, survival-hunger-torch, speedrun-timer, battle-combo-meter, achievements-trophy, dynamic-bounty-board, balance-auditor)." },
      enabled: { type: "boolean", description: "Enable immediately (default true)." },
      params: { type: "object", description: "Optional initial parameter overrides." },
    },
  },
  prepare: preparePluginRuntime,
  run(project: Project, args): ToolExecResult {
    const templateId = str(args.templateId);
    let source = typeof args.source === "string" ? args.source : "";
    let originSource: "template" | "assistant" = "assistant";
    if (templateId) {
      const tpl = PLUGIN_STARTER_TEMPLATES.find((t) => t.id === templateId);
      if (!tpl) {
        throw new ToolError(`Unknown starter template "${templateId}". Available: ${PLUGIN_STARTER_TEMPLATES.map((t) => t.id).join(", ")}`, { code: "invalid-args" });
      }
      source = tpl.source;
      originSource = "template";
    }
    if (!source.trim()) {
      throw new ToolError("Provide either `source` (TypeScript definePlugin code) or `templateId`.", { code: "invalid-args" });
    }

    const compiled = compilePlugin(source, { project });
    if (!compiled.ok || !compiled.manifest) {
      throw new ToolError(`Plugin compilation failed:\n${formatDiags(compiled.diagnostics)}`, { code: "plugin-compile-error" });
    }

    const list = project.plugins ?? [];
    const existingIdx = list.findIndex((p) => p.id === compiled.manifest!.id);
    const existing = existingIdx >= 0 ? list[existingIdx] : undefined;
    if (!existing && list.length >= PLUGIN_LIMITS.maxPluginsPerProject) {
      throw new ToolError(`Project already reached the ${PLUGIN_LIMITS.maxPluginsPerProject} plugin limit.`, { code: "limit-exceeded" });
    }
    if (existing) {
      const diff = diffPluginPermissions(existing.manifest.permissions, compiled.manifest.permissions);
      if (diff.escalated) {
        throw new ToolError(
          `Permission escalation blocked for "${existing.id}": newly requested [${diff.added.join(", ")}]. Adding permissions to an existing plugin requires explicit user approval in Database -> Plugins.`,
          { code: "permission-escalation" },
        );
      }
    }

    const record = buildProjectPluginRecord(source, compiled, {
      existing,
      order: existing?.order ?? list.length,
      enabled: typeof args.enabled === "boolean" ? args.enabled : undefined,
      params: args.params,
      origin: { source: originSource, installedAt: new Date().toISOString() },
    });

    project.plugins = existingIdx >= 0
      ? list.map((item, i) => (i === existingIdx ? record : item))
      : [...list, record];

    return {
      summary: `${existing ? "Updated" : "Installed"} plugin "${record.manifest.name}" (${record.id}@${record.manifest.version}).`,
      data: {
        id: record.id,
        version: record.manifest.version,
        permissions: record.manifest.permissions,
        params: record.params,
        commands: record.manifest.commands ?? [],
        hooks: record.manifest.hooks ?? [],
      },
    };
  },
};

const configurePluginTool: ToolDefinition = {
  name: "configure_plugin",
  mode: "write",
  description: "Enable/disable an installed plugin, change its execution order, or update its typed parameter values.",
  parameters: {
    type: "object",
    required: ["pluginId"],
    properties: {
      pluginId: { type: "string", description: "Installed plugin id." },
      enabled: { type: "boolean", description: "Turn plugin on or off." },
      order: { type: "integer", description: "Execution order (0-based)." },
      params: { type: "object", description: "Partial parameter key/value updates." },
    },
  },
  run(project: Project, args): ToolExecResult {
    const id = str(args.pluginId);
    const list = project.plugins ?? [];
    const target = list.find((p) => p.id === id);
    if (!target) throw new ToolError(`Plugin "${id}" is not installed.`, { code: "not-found" });
    if (typeof args.enabled === "boolean") target.enabled = args.enabled;
    if (typeof args.order === "number" && Number.isFinite(args.order)) target.order = Math.max(0, Math.trunc(args.order));
    if (args.params && typeof args.params === "object" && !Array.isArray(args.params)) {
      target.params = coercePluginParams(target.manifest.params, { ...target.params, ...(args.params as Record<string, unknown>) });
    }
    return {
      summary: `Configured plugin "${id}" (enabled=${target.enabled}).`,
      data: { id: target.id, enabled: target.enabled, order: target.order, params: target.params },
    };
  },
};

const removePluginTool: ToolDefinition = {
  name: "remove_plugin",
  mode: "write",
  description: "Uninstall a plugin from the project (optionally clearing its project.pluginData entry).",
  parameters: {
    type: "object",
    required: ["pluginId"],
    properties: {
      pluginId: { type: "string", description: "Installed plugin id to remove." },
      clearData: { type: "boolean", description: "Also remove project.pluginData[pluginId] (default false)." },
    },
  },
  run(project: Project, args): ToolExecResult {
    const id = str(args.pluginId);
    const before = project.plugins?.length ?? 0;
    const rest = (project.plugins ?? []).filter((p) => p.id !== id);
    if (rest.length === before) throw new ToolError(`Plugin "${id}" is not installed.`, { code: "not-found" });
    project.plugins = rest.length > 0 ? rest : undefined;
    if (args.clearData === true && project.pluginData) {
      delete project.pluginData[id];
      if (Object.keys(project.pluginData).length === 0) delete project.pluginData;
    }
    return { summary: `Removed plugin "${id}".` };
  },
};

const dryRunPluginTool: ToolDefinition = {
  name: "dry_run_plugin",
  mode: "read",
  description:
    "Headlessly test an installed plugin on a cloned project/session: optionally invoke hooks (onNewGame, onStep, onModifyDamage, onHud, etc.), a pluginCommand, or Phase 4 editor lint, returning state, HUD output, and status.",
  parameters: {
    type: "object",
    required: ["pluginId"],
    properties: {
      pluginId: { type: "string", description: "Installed plugin id to test." },
      command: { type: "string", description: "Optional declared pluginCommand id to run." },
      commandArgs: { type: "object", description: "Optional args for the pluginCommand." },
      steps: { type: "integer", description: "Optional number of simulated running steps (0..20)." },
      damageTest: { type: "number", description: "Optional base actor damage to test onModifyDamage hook." },
      runEditorLint: { type: "boolean", description: "Also run Phase 4 editor.lint() if declared." },
    },
  },
  prepare: preparePluginRuntime,
  run(project: Project, args): ToolExecResult {
    const id = str(args.pluginId);
    const plugin = (project.plugins ?? []).find((p) => p.id === id);
    if (!plugin) throw new ToolError(`Plugin "${id}" is not installed.`, { code: "not-found" });
    const mod = scriptEngineModule();
    if (!mod) throw new ToolError("QuickJS engine failed to load.", { code: "engine-unavailable" });

    const clone = structuredClone(project);
    // Isolate dry-run to only the target plugin so other enabled plugins cannot skew hooks/lint.
    clone.plugins = (clone.plugins ?? []).filter((p) => p.id === id).map((p) => ({ ...p, enabled: true }));
    const session = startSession(clone);
    const host = new PluginHost(clone, session, { storage: null }, mod);
    try {
      host.dispatchHook("onNewGame");
      host.dispatchHook("onMapEnter", { mapId: session.currentMapId, x: session.x, y: session.y });

      const stepCount = typeof args.steps === "number" && Number.isFinite(args.steps)
        ? Math.max(0, Math.min(20, Math.trunc(args.steps)))
        : 0;
      for (let i = 0; i < stepCount; i += 1) {
        host.dispatchHook("onStep", { mapId: session.currentMapId, x: session.x + i, y: session.y, running: true });
      }

      let commandResult: { readonly ok: boolean; readonly error?: string; readonly queuedCount: number } | undefined;
      const cmdId = str(args.command);
      if (cmdId) {
        const res = host.runCommand(id, cmdId, (args.commandArgs as Record<string, unknown>) ?? {});
        commandResult = { ok: res.ok, error: res.error, queuedCount: res.queuedCommands.length };
      }

      let modifiedDamage: number | undefined;
      if (typeof args.damageTest === "number" && Number.isFinite(args.damageTest)) {
        host.dispatchHook("onBattleStart", { troopId: "dry_run_troop" }, 100);
        host.dispatchHook("onTurnStart", { turn: 1, troopId: "dry_run_troop" }, 100);
        modifiedDamage = host.modifyDamage({
          attackerId: "actor_1",
          attackerSide: "actor",
          targetId: "enemy_1",
          targetSide: "enemy",
          damage: Math.max(0, Math.round(args.damageTest)),
          critical: false,
          magical: false,
        });
      }

      const hud = host.collectHud(new Set(Object.keys(clone.assets.uploaded))).filter((entry) => entry.pluginId === id);
      const lintIssues = args.runEditorLint === true ? runPluginEditorLintSync(clone).filter((item) => item.pluginId === id) : undefined;
      const moveSpeedMultiplier = host.modifyMoveSpeed(1, true);
      const status = host.getStatus().find((s) => s.id === id);

      if (status?.isolated) {
        throw new ToolError(`Plugin "${id}" was isolated during dry-run: ${status.lastError ?? "unknown error"}`, { code: "plugin-isolated" });
      }

      return {
        summary: `Dry-ran plugin "${id}" (active=${status?.active ?? false}, hudWidgets=${hud.length}).`,
        data: {
          status,
          pluginState: session.pluginState?.[id] ?? {},
          gold: session.gold,
          moveSpeedMultiplier,
          ...(commandResult ? { commandResult } : {}),
          ...(modifiedDamage !== undefined ? { modifiedDamage } : {}),
          hud,
          ...(lintIssues ? { lintIssues } : {}),
        },
      };
    } finally {
      host.dispose();
    }
  },
};

type PreparedEditorEntry = {
  readonly baseFingerprint: string;
  readonly result: { ok: boolean; summary?: string; data?: unknown; error?: string; changed: boolean; nextProject?: Project };
};

const pendingEditorResults = new WeakMap<object, Map<string, PreparedEditorEntry[]>>();

function stableArgsKey(value: unknown): string {
  if (value === null || typeof value !== "object") return JSON.stringify(value);
  if (Array.isArray(value)) return `[${value.map(stableArgsKey).join(",")}]`;
  const entries = Object.entries(value as Record<string, unknown>).sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0));
  return `{${entries.map(([k, v]) => `${JSON.stringify(k)}:${stableArgsKey(v)}`).join(",")}}`;
}

function projectMutationFingerprint(project: Project): string {
  const mapSig = Object.values(project.maps)
    .map((m) => `${m.id}:${m.width}x${m.height}:${m.events.length}`)
    .sort()
    .join(",");
  const pluginSig = (project.plugins ?? [])
    .map((p) => `${p.id}:${p.enabled ? 1 : 0}:${p.sourceHash}`)
    .join(",");
  const db = project.database;
  return `${mapSig}|${pluginSig}|i${db.items.length}:a${db.actors.length}:s${db.skills.length}:e${db.enemies.length}|${JSON.stringify(project.pluginData ?? null)}`;
}

const runPluginEditorActionTool: ToolDefinition = {
  name: "run_plugin_editor_action",
  mode: "write",
  description: "Invoke a Phase 4 plugin's declared `editor.actions` or `editor.aiTools` inside the sandboxed editor host and commit any project edits atomically.",
  parameters: {
    type: "object",
    required: ["pluginId"],
    properties: {
      pluginId: { type: "string", description: "Installed plugin id." },
      actionId: { type: "string", description: "Declared editor.actions id." },
      aiToolName: { type: "string", description: "Or declared editor.aiTools name." },
      args: { type: "object", description: "Optional arguments for the action or AI tool." },
    },
  },
  async prepare(args, project): Promise<void> {
    await preparePluginRuntime();
    if (!project) return;
    const id = str(args.pluginId);
    const plugin = (project.plugins ?? []).find((p) => p.id === id);
    if (!plugin || !plugin.enabled) return;
    const actionId = str(args.actionId);
    const aiToolName = str(args.aiToolName);
    const callArgs = (args.args as Record<string, unknown>) ?? {};
    const key = `${id}:${actionId}:${aiToolName}:${stableArgsKey(callArgs)}`;
    const baseFingerprint = projectMutationFingerprint(project);
    let result: PreparedEditorEntry["result"] | undefined;
    if (aiToolName) {
      const res = await runPluginEditorAiTool(project, plugin, aiToolName, callArgs);
      result = { ok: res.ok, data: res.data, error: res.error, changed: res.changed, nextProject: res.nextProject };
    } else if (actionId) {
      const res = await runPluginEditorAction(project, plugin, actionId, callArgs);
      result = { ok: res.ok, summary: res.summary, error: res.error, changed: res.changed, nextProject: res.nextProject };
    }
    if (!result) return;
    const originKey = detachedDraftOrigin(project);
    let perProject = pendingEditorResults.get(originKey);
    if (!perProject) {
      perProject = new Map();
      pendingEditorResults.set(originKey, perProject);
    }
    const queue = perProject.get(key) ?? [];
    queue.push({ baseFingerprint, result });
    perProject.set(key, queue);
  },
  run(project: Project, args): ToolExecResult {
    const id = str(args.pluginId);
    const plugin = (project.plugins ?? []).find((p) => p.id === id);
    if (!plugin) throw new ToolError(`Plugin "${id}" is not installed.`, { code: "not-found" });
    if (!plugin.enabled) throw new ToolError(`Plugin "${id}" is disabled.`, { code: "plugin-disabled" });
    const actionId = str(args.actionId);
    const aiToolName = str(args.aiToolName);
    if (!actionId && !aiToolName) {
      throw new ToolError("Provide either `actionId` or `aiToolName`.", { code: "invalid-args" });
    }
    const callArgs = (args.args as Record<string, unknown>) ?? {};
    const key = `${id}:${actionId}:${aiToolName}:${stableArgsKey(callArgs)}`;
    const originKey = detachedDraftOrigin(project);
    const perProject = pendingEditorResults.get(originKey);
    const queue = perProject?.get(key);
    const entry = queue?.shift();
    if (queue && queue.length === 0) perProject?.delete(key);
    if (!entry) {
      throw new ToolError("Editor plugin action was not prepared for this project/arguments. Retry the tool call.", { code: "not-prepared" });
    }
    const prepared = entry.result;
    if (!prepared.ok) {
      throw new ToolError(prepared.error ?? "Editor plugin action failed.", { code: "plugin-editor-error" });
    }
    if (prepared.changed && prepared.nextProject) {
      if (projectMutationFingerprint(project) !== entry.baseFingerprint) {
        throw new ToolError("Project changed between prepare and run; refusing stale plugin editor commit. Retry the tool call.", { code: "stale-prepare" });
      }
      Object.assign(project, prepared.nextProject);
    }
    return {
      summary: prepared.summary ?? `Ran ${id}.${aiToolName || actionId} (changed=${prepared.changed}).`,
      data: { changed: prepared.changed, ...(prepared.data !== undefined ? { result: prepared.data } : {}) },
    };
  },
};

export const PLUGIN_TOOLS: readonly ToolDefinition[] = [
  listPluginsTool,
  upsertPluginTool,
  configurePluginTool,
  removePluginTool,
  dryRunPluginTool,
  runPluginEditorActionTool,
];
