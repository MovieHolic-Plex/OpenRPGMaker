// editor/plugins/editorPluginHost.ts — Phase 4 Sandboxed Editor Extension Host (QuickJS-wasm).
//
// Security L2–L4 invariants:
// - Runs `editor.actions`, `editor.tabs`, `editor.lint`, and `editor.aiTools` in an isolated QuickJS-wasm VM
//   (16 MB heap, 512 KB stack, 2000 ms CPU budget).
// - Enforces declarative `permissions[]` (`editor:read`, `editor:writeMap`, `editor:writeDb`, `editor:writeEvents`,
//   `editor:lint`, `editor:filePicker`, `editor:aiTools`).
// - Transactional mutations: writes apply ONLY to a cloned working `Project` draft. The caller commits the
//   final validated draft in ONE `store.update` call (so one `Ctrl+Z` reverts everything).
// - File I/O (`pickTextFile` / `saveTextFile`) delegates strictly to host-owned callbacks (never exposes FS paths).
import type { QuickJSHandle, QuickJSWASMModule } from "quickjs-emscripten-core";
import { preloadScriptEngine, scriptEngineModule } from "@/player/script/engine";
import {
  PLUGIN_LIMITS,
  type PluginJsonObject,
  type PluginLintIssue,
  type PluginPermission,
  type ProjectPlugin,
} from "@/project/plugins/types";
import { sanitizeUiNode, type UiNode } from "@/project/plugins/uiDsl";
import { coercePluginParams, sanitizePluginJsonObject } from "@/project/plugins/validate";
import { textBodyOf } from "@/project/io/rewriteLegacyDialogue";
import { setLayerTileAt } from "@/project/mapLayers";
import {
  BATTLE_DEFEAT_BRANCH_INDEX,
  BATTLE_ESCAPE_BRANCH_INDEX,
  BATTLE_VICTORY_BRANCH_INDEX,
  CHOICE_CANCEL_BRANCH_INDEX,
  FORK_ELSE_BRANCH_INDEX,
  FORK_THEN_BRANCH_INDEX,
  INN_CANCELLED_BRANCH_INDEX,
  INN_NOT_ENOUGH_BRANCH_INDEX,
  INN_STAYED_BRANCH_INDEX,
  LOOP_BODY_BRANCH_INDEX,
  PRESENT_OTHERWISE_BRANCH_INDEX,
  PROMOTE_FAILURE_BRANCH_INDEX,
  PROMOTE_SUCCESS_BRANCH_INDEX,
  SHOP_FAILED_TRANSACTION_BRANCH_INDEX,
  SHOP_TRANSACTION_BRANCH_INDEX,
  resolveCommandAtPath,
} from "@/editor/eventCommandPaths";
import type { Command, Project } from "@/project/types";

const UTF8_ENCODER = new TextEncoder();
const utf8Bytes = (text: string): number => UTF8_ENCODER.encode(text).byteLength;

export interface EditorFilePickerBridge {
  readonly pickTextFile?: (accept?: string) => { readonly name: string; readonly text: string } | null;
  readonly saveTextFile?: (name: string, text: string, mime?: string) => void;
}

export interface EditorActionResult {
  readonly ok: boolean;
  readonly summary?: string;
  readonly error?: string;
  readonly changed: boolean;
  readonly nextProject?: Project;
  readonly logs: string[];
  readonly savedFiles: Array<{ readonly name: string; readonly text: string; readonly mime: string }>;
}

export interface EditorTabRenderResult {
  readonly ok: boolean;
  readonly node: UiNode | null;
  readonly error?: string;
}

export interface EditorAiToolResult {
  readonly ok: boolean;
  readonly data?: unknown;
  readonly error?: string;
  readonly changed: boolean;
  readonly nextProject?: Project;
  readonly logs: string[];
}

const EDITOR_PRELUDE = `(() => {
  "use strict";
  const host = globalThis.__editorHost;
  delete globalThis.__editorHost;
  const call = host.call;
  const parse = JSON.parse, stringify = JSON.stringify;
  const unwrap = (t) => parse(t).v;
  const encode = (v) => stringify(v, (_k, val) => (val === undefined ? null : val));

  const ctx = Object.freeze({
    params: Object.freeze(unwrap(call("getParams", "[]"))),
    getProjectSummary: () => unwrap(call("getProjectSummary", "[]")),
    listMaps: () => unwrap(call("listMaps", "[]")),
    getMap: (mapId) => unwrap(call("getMap", encode([mapId]))),
    listDialogueLines: () => unwrap(call("listDialogueLines", "[]")),
    listDatabase: (kind) => unwrap(call("listDatabase", encode([kind]))),
    getPluginData: () => unwrap(call("getPluginData", "[]")),
    setPluginData: (data) => { unwrap(call("setPluginData", encode([data]))); },
    setMapTiles: (mapId, changes) => unwrap(call("setMapTiles", encode([mapId, changes]))),
    updateDialogueLines: (updates) => unwrap(call("updateDialogueLines", encode([updates]))),
    pickTextFile: (options) => unwrap(call("pickTextFile", encode([options]))),
    saveTextFile: (name, text, mime) => { unwrap(call("saveTextFile", encode([name, text, mime]))); },
    log: (...values) => { call("log", encode([values.map((v) => (typeof v === "string" ? v : stringify(v) ?? String(v))).join(" ")])); },
  });

  globalThis.console = Object.freeze({ log: ctx.log, info: ctx.log, warn: ctx.log, error: ctx.log, debug: ctx.log });
  let registered = null;
  globalThis.definePlugin = (def) => { registered = def; return def; };

  return {
    load(compiledFn) {
      const exports = {};
      const module = { exports };
      const require = () => { throw new Error("require() is not allowed in plugins"); };
      compiledFn(require, exports, module);
      const def = registered || (module.exports && module.exports.default) || module.exports;
      if (!def || typeof def !== "object") throw new Error("Plugin must export default definePlugin({ ... })");
      globalThis.__oprnEditorDef = def;
      globalThis.__oprnEditorCtx = ctx;
      return true;
    },
    runAction(actionId, argsJson) {
      const def = globalThis.__oprnEditorDef;
      const act = def && def.editor && def.editor.actions && def.editor.actions[actionId];
      if (!act || typeof act.run !== "function") throw new Error("Unknown editor action: " + actionId);
      const out = act.run(globalThis.__oprnEditorCtx, argsJson ? parse(argsJson) : {});
      return JSON.stringify(out === undefined ? null : out);
    },
    renderTab(tabId) {
      const def = globalThis.__oprnEditorDef;
      const tab = Array.isArray(def && def.editor && def.editor.tabs)
        ? def.editor.tabs.find((t) => t && t.id === tabId)
        : null;
      if (!tab || typeof tab.render !== "function") return "null";
      const out = tab.render(globalThis.__oprnEditorCtx);
      return JSON.stringify(out === undefined ? null : out);
    },
    tabAction(tabId, actionId, payload) {
      const def = globalThis.__oprnEditorDef;
      const tab = Array.isArray(def && def.editor && def.editor.tabs)
        ? def.editor.tabs.find((t) => t && t.id === tabId)
        : null;
      if (tab && typeof tab.onAction === "function") {
        tab.onAction(globalThis.__oprnEditorCtx, actionId, payload === "" ? undefined : payload);
      }
      return "null";
    },
    runLint() {
      const def = globalThis.__oprnEditorDef;
      if (!def || !def.editor || typeof def.editor.lint !== "function") return "[]";
      const out = def.editor.lint(globalThis.__oprnEditorCtx);
      const serialized = JSON.stringify(out === undefined ? null : out);
      return serialized === undefined ? "null" : serialized;
    },
    runAiTool(toolName, argsJson) {
      const def = globalThis.__oprnEditorDef;
      const tool = Array.isArray(def && def.editor && def.editor.aiTools)
        ? def.editor.aiTools.find((t) => t && t.name === toolName)
        : null;
      if (!tool || typeof tool.run !== "function") throw new Error("Unknown plugin AI tool: " + toolName);
      const out = tool.run(globalThis.__oprnEditorCtx, argsJson ? parse(argsJson) : {});
      return JSON.stringify(out === undefined ? null : out);
    },
  };
})()`;

interface EditorInvocationResult {
  readonly ok: boolean;
  readonly value?: unknown;
  readonly error?: string;
  readonly changed: boolean;
  readonly draft: Project;
  readonly logs: string[];
  readonly savedFiles: Array<{ readonly name: string; readonly text: string; readonly mime: string }>;
}

function childBranchesOf(cmd: Command): Array<readonly [number, readonly Command[]]> {
  const out: Array<readonly [number, readonly Command[]]> = [];
  switch (cmd.kind) {
    case "choices":
      cmd.options.forEach((opt, idx) => {
        if (opt.branch?.length) out.push([idx, opt.branch]);
      });
      if (cmd.cancelBranch?.length) out.push([CHOICE_CANCEL_BRANCH_INDEX, cmd.cancelBranch]);
      break;
    case "presentItem":
      cmd.options.forEach((opt, idx) => {
        if (opt.branch?.length) out.push([idx, opt.branch]);
      });
      if (cmd.otherwiseBranch?.length) out.push([PRESENT_OTHERWISE_BRANCH_INDEX, cmd.otherwiseBranch]);
      if (cmd.cancelBranch?.length) out.push([CHOICE_CANCEL_BRANCH_INDEX, cmd.cancelBranch]);
      break;
    case "fork":
      if (cmd.then?.length) out.push([FORK_THEN_BRANCH_INDEX, cmd.then]);
      if (cmd.else?.length) out.push([FORK_ELSE_BRANCH_INDEX, cmd.else]);
      break;
    case "loop":
      if (cmd.body?.length) out.push([LOOP_BODY_BRANCH_INDEX, cmd.body]);
      break;
    case "shop": {
      if (cmd.transactionBranch?.length) out.push([SHOP_TRANSACTION_BRANCH_INDEX, cmd.transactionBranch]);
      const failed = (cmd as { failedTransactionBranch?: readonly Command[] }).failedTransactionBranch;
      if (failed?.length) out.push([SHOP_FAILED_TRANSACTION_BRANCH_INDEX, failed]);
      break;
    }
    case "inn":
      if (cmd.stayedBranch?.length) out.push([INN_STAYED_BRANCH_INDEX, cmd.stayedBranch]);
      if (cmd.cancelledBranch?.length) out.push([INN_CANCELLED_BRANCH_INDEX, cmd.cancelledBranch]);
      if (cmd.notEnoughBranch?.length) out.push([INN_NOT_ENOUGH_BRANCH_INDEX, cmd.notEnoughBranch]);
      break;
    case "promoteActor":
    case "evolveMonster":
      if (cmd.successBranch?.length) out.push([PROMOTE_SUCCESS_BRANCH_INDEX, cmd.successBranch]);
      if (cmd.failureBranch?.length) out.push([PROMOTE_FAILURE_BRANCH_INDEX, cmd.failureBranch]);
      break;
    case "battleProcessing":
      if (cmd.victoryBranch?.length) out.push([BATTLE_VICTORY_BRANCH_INDEX, cmd.victoryBranch]);
      if (cmd.defeatBranch?.length) out.push([BATTLE_DEFEAT_BRANCH_INDEX, cmd.defeatBranch]);
      if (cmd.escapeBranch?.length) out.push([BATTLE_ESCAPE_BRANCH_INDEX, cmd.escapeBranch]);
      break;
    case "tacticsBattle":
      if (cmd.victoryBranch?.length) out.push([BATTLE_VICTORY_BRANCH_INDEX, cmd.victoryBranch]);
      if (cmd.defeatBranch?.length) out.push([BATTLE_DEFEAT_BRANCH_INDEX, cmd.defeatBranch]);
      break;
    default:
      break;
  }
  return out;
}

function listProjectDialogueLines(project: Project) {
  const out: Array<{
    mapId: string;
    eventId: string;
    pageIndex: number;
    commandIndex: number;
    commandPath: number[];
    speaker?: string;
    body: string;
  }> = [];

  const visit = (mapId: string, eventId: string, pageIndex: number, cmds: readonly Command[], prefix: readonly number[]): void => {
    for (let ci = 0; ci < cmds.length; ci += 1) {
      const cmd = cmds[ci];
      if (!cmd) continue;
      const path = [...prefix, ci];
      if (cmd.kind === "text") {
        out.push({
          mapId,
          eventId,
          pageIndex,
          commandIndex: path.length === 1 ? ci : -1,
          commandPath: path,
          ...(cmd.speaker ? { speaker: cmd.speaker } : {}),
          body: textBodyOf(cmd),
        });
      }
      for (const [branchIndex, branchCmds] of childBranchesOf(cmd)) {
        visit(mapId, eventId, pageIndex, branchCmds, [...path, branchIndex]);
      }
    }
  };

  for (const map of Object.values(project.maps)) {
    for (const event of map.events) {
      const pages = event.pages?.length ? event.pages : [{ commands: event.commands }];
      for (let pi = 0; pi < pages.length; pi += 1) {
        visit(map.id, event.id, pi, pages[pi]?.commands ?? [], []);
      }
    }
  }
  return out;
}

function runEditorVm(
  project: Project,
  plugin: ProjectPlugin,
  invoke: {
    readonly method: "runAction" | "renderTab" | "tabAction" | "runLint" | "runAiTool";
    readonly args: readonly string[];
    readonly allowWrites: boolean;
  },
  fileBridge: EditorFilePickerBridge = {},
  wasmModule?: QuickJSWASMModule,
): EditorInvocationResult {
  const draft = invoke.allowWrites ? structuredClone(project) : project;
  const logs: string[] = [];
  const savedFiles: Array<{ readonly name: string; readonly text: string; readonly mime: string }> = [];
  let changed = false;

  const mod = wasmModule ?? scriptEngineModule();
  if (!mod) {
    return { ok: false, error: "QuickJS engine is not loaded.", changed: false, draft, logs, savedFiles };
  }
  if (!plugin.enabled) {
    return { ok: false, error: `Plugin "${plugin.id}" is disabled.`, changed: false, draft, logs, savedFiles };
  }
  if (!plugin.compiled.trim()) {
    return { ok: false, error: `Plugin "${plugin.id}" is not compiled.`, changed: false, draft, logs, savedFiles };
  }

  const perms = new Set<PluginPermission>(plugin.manifest.permissions);
  const requirePerm = (perm: PluginPermission): void => {
    if (!perms.has(perm)) {
      throw new Error(`Permission denied: plugin "${plugin.id}" requires "${perm}".`);
    }
  };

  const rt = mod.newRuntime();
  rt.setMemoryLimit(PLUGIN_LIMITS.editorHeapBytes);
  rt.setMaxStackSize(PLUGIN_LIMITS.stackBytes);
  const deadline = performance.now() + PLUGIN_LIMITS.editorActionCpuMs;
  let timedOut = false;
  rt.setInterruptHandler(() => {
    if (performance.now() <= deadline) return false;
    timedOut = true;
    return true;
  });
  const vm = rt.newContext();

  const dispatchHost = (name: string, args: readonly unknown[]): unknown => {
    switch (name) {
      case "getParams":
        return coercePluginParams(plugin.manifest.params, plugin.params);
      case "log":
        logs.push(String(args[0] ?? ""));
        return undefined;
      case "getProjectSummary":
        requirePerm("editor:read");
        return {
          title: draft.meta.title,
          mapIds: Object.keys(draft.maps),
          switchCount: draft.switches.length,
          variableCount: draft.variables.length,
          itemCount: draft.database.items.length,
        };
      case "listMaps":
        requirePerm("editor:read");
        return Object.values(draft.maps).map((m) => ({
          id: m.id,
          name: m.name,
          width: m.width,
          height: m.height,
          tilesetId: m.tilesetId,
          eventCount: m.events.length,
        }));
      case "getMap": {
        requirePerm("editor:read");
        const map = draft.maps[String(args[0] ?? "")];
        if (!map) return undefined;
        return {
          id: map.id,
          name: map.name,
          width: map.width,
          height: map.height,
          tilesetId: map.tilesetId,
          lowerTiles: [...map.lowerTiles],
          upperTiles: [...map.upperTiles],
        };
      }
      case "listDialogueLines":
        requirePerm("editor:read");
        return listProjectDialogueLines(draft);
      case "listDatabase": {
        requirePerm("editor:read");
        const kind = String(args[0] ?? "");
        if (kind === "items") return draft.database.items.map((r) => ({ id: r.id, name: r.name }));
        if (kind === "skills") return draft.database.skills.map((r) => ({ id: r.id, name: r.name }));
        if (kind === "actors") return draft.database.actors.map((r) => ({ id: r.id, name: r.name }));
        if (kind === "enemies") return draft.database.enemies.map((r) => ({ id: r.id, name: r.name }));
        if (kind === "troops") return draft.database.troops.map((r) => ({ id: r.id, name: r.name }));
        throw new Error(`Unknown database kind "${kind}".`);
      }
      case "getPluginData":
        requirePerm("editor:read");
        return structuredClone(draft.pluginData?.[plugin.id] ?? {});
      case "setPluginData": {
        requirePerm("editor:writeDb");
        if (!invoke.allowWrites) throw new Error("Writes are not permitted in read-only context.");
        const clean = sanitizePluginJsonObject(args[0], PLUGIN_LIMITS.maxPluginDataBytesPerPlugin);
        if (!clean.ok) throw new Error(clean.error);
        draft.pluginData ??= {};
        draft.pluginData[plugin.id] = clean.value as PluginJsonObject;
        changed = true;
        return undefined;
      }
      case "setMapTiles": {
        requirePerm("editor:writeMap");
        if (!invoke.allowWrites) throw new Error("Writes are not permitted in read-only context.");
        const mapId = String(args[0] ?? "");
        const map = draft.maps[mapId];
        if (!map) throw new Error(`Unknown map "${mapId}".`);
        const tileset = draft.tilesets[map.tilesetId];
        const maxTileCount = tileset && Number.isFinite(tileset.count) && tileset.count > 0 ? tileset.count : undefined;
        const changes = Array.isArray(args[1]) ? args[1] : [];
        let applied = 0;
        for (const item of changes.slice(0, 50_000)) {
          if (!item || typeof item !== "object") continue;
          const rec = item as { x?: unknown; y?: unknown; layer?: unknown; tile?: unknown };
          const x = Math.trunc(Number(rec.x));
          const y = Math.trunc(Number(rec.y));
          const tile = Math.trunc(Number(rec.tile));
          if (!Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(tile)) continue;
          if (x < 0 || y < 0 || x >= map.width || y >= map.height) continue;
          if (tile < -1 || (maxTileCount !== undefined && tile >= maxTileCount)) continue;
          const idx = y * map.width + x;
          setLayerTileAt(map, rec.layer === "upper" ? 3 : 1, idx, tile);
          applied += 1;
        }
        if (applied > 0) changed = true;
        return applied;
      }
      case "updateDialogueLines": {
        requirePerm("editor:writeEvents");
        if (!invoke.allowWrites) throw new Error("Writes are not permitted in read-only context.");
        const updates = Array.isArray(args[0]) ? args[0] : [];
        let applied = 0;
        for (const u of updates.slice(0, 10_000)) {
          if (!u || typeof u !== "object") continue;
          const rec = u as { mapId?: unknown; eventId?: unknown; pageIndex?: unknown; commandIndex?: unknown; commandPath?: unknown; body?: unknown; speaker?: unknown };
          const map = draft.maps[String(rec.mapId ?? "")];
          const event = map?.events.find((e) => e.id === String(rec.eventId ?? ""));
          if (!event) continue;
          const pi = Math.trunc(Number(rec.pageIndex ?? 0));
          const cmds = event.pages?.length ? event.pages[pi]?.commands : pi === 0 ? event.commands : undefined;
          if (!cmds) continue;
          let cmd: Command | null | undefined;
          if (Array.isArray(rec.commandPath) && rec.commandPath.length > 0 && rec.commandPath.every((n) => typeof n === "number" && Number.isInteger(n))) {
            cmd = resolveCommandAtPath(cmds, rec.commandPath as number[]);
          } else {
            const ci = Math.trunc(Number(rec.commandIndex ?? -1));
            cmd = cmds[ci];
          }
          if (!cmd || cmd.kind !== "text") continue;
          if (typeof rec.body === "string") {
            cmd.body = rec.body.slice(0, 4000);
            if (typeof rec.speaker === "string") cmd.speaker = rec.speaker.slice(0, 80) || undefined;
            applied += 1;
          }
        }
        if (applied > 0) changed = true;
        return applied;
      }
      case "pickTextFile": {
        requirePerm("editor:filePicker");
        const opts = args[0] && typeof args[0] === "object" ? (args[0] as { accept?: unknown }) : undefined;
        const accept = typeof opts?.accept === "string" ? opts.accept.slice(0, 64) : undefined;
        const picked = fileBridge.pickTextFile?.(accept) ?? null;
        if (!picked) return null;
        if (utf8Bytes(picked.text) > PLUGIN_LIMITS.maxFilePickerBytes) {
          throw new Error(`File exceeds ${PLUGIN_LIMITS.maxFilePickerBytes} byte security limit.`);
        }
        // Never expose filesystem paths: strip directory separators from filename.
        const safeName = picked.name.replace(/^.*[\\/]/u, "").slice(0, 120);
        return { name: safeName, text: picked.text };
      }
      case "saveTextFile": {
        requirePerm("editor:filePicker");
        const rawName = String(args[0] ?? "export.txt").replace(/^.*[\\/]/u, "").replace(/[^\w.-]/gu, "_").slice(0, 120) || "export.txt";
        const text = String(args[1] ?? "");
        if (utf8Bytes(text) > PLUGIN_LIMITS.maxFilePickerBytes) {
          throw new Error(`Export file exceeds ${PLUGIN_LIMITS.maxFilePickerBytes} byte limit.`);
        }
        const mime = typeof args[2] === "string" && args[2].trim() ? args[2].trim().slice(0, 64) : "text/plain;charset=utf-8";
        savedFiles.push({ name: rawName, text, mime });
        return undefined;
      }
      default:
        throw new Error(`Unknown editor host call: ${name}`);
    }
  };

  let bridgeHandle: QuickJSHandle | undefined;
  try {
    const hostObj = vm.newObject();
    const callFn = vm.newFunction("call", (nameH, argsH) => {
      const name = vm.getString(nameH);
      const parsed = JSON.parse(vm.getString(argsH)) as unknown;
      const result = dispatchHost(name, Array.isArray(parsed) ? parsed : []);
      return vm.newString(JSON.stringify({ v: result }));
    });
    vm.setProp(hostObj, "call", callFn);
    vm.setProp(vm.global, "__editorHost", hostObj);
    callFn.dispose();
    hostObj.dispose();

    const pre = vm.evalCode(EDITOR_PRELUDE, "editor-plugin-prelude.js");
    if (pre.error) {
      const err = vm.dump(pre.error);
      pre.error.dispose();
      return { ok: false, error: timedOut ? "Editor plugin CPU limit exceeded" : String(err), changed: false, draft, logs, savedFiles };
    }
    bridgeHandle = pre.value;

    const wrapped = `(function(require, exports, module) {\n${plugin.compiled}\n})`;
    const modRes = vm.evalCode(wrapped, `editor-plugin:${plugin.id}.js`);
    if (modRes.error) {
      const err = vm.dump(modRes.error);
      modRes.error.dispose();
      return { ok: false, error: String(err), changed: false, draft, logs, savedFiles };
    }
    const loadFn = vm.getProp(bridgeHandle, "load");
    const loaded = vm.callFunction(loadFn, bridgeHandle, modRes.value);
    loadFn.dispose();
    modRes.value.dispose();
    if (loaded.error) {
      const err = vm.dump(loaded.error);
      loaded.error.dispose();
      return { ok: false, error: String(err), changed: false, draft, logs, savedFiles };
    }
    loaded.value.dispose();

    const targetFn = vm.getProp(bridgeHandle, invoke.method);
    const argHandles = invoke.args.map((s) => vm.newString(s));
    const callRes = vm.callFunction(targetFn, bridgeHandle, ...argHandles);
    targetFn.dispose();
    for (const h of argHandles) h.dispose();

    if (callRes.error) {
      const dumped = vm.dump(callRes.error);
      callRes.error.dispose();
      const msg = timedOut
        ? `Editor plugin exceeded ${PLUGIN_LIMITS.editorActionCpuMs} ms CPU limit.`
        : dumped && typeof dumped === "object" && "message" in dumped
          ? String((dumped as { message: unknown }).message)
          : String(dumped);
      return { ok: false, error: msg, changed: false, draft, logs, savedFiles };
    }
    const outText = vm.getString(callRes.value);
    callRes.value.dispose();
    return {
      ok: true,
      value: JSON.parse(outText) as unknown,
      changed,
      draft,
      logs,
      savedFiles,
    };
  } catch (error) {
    return {
      ok: false,
      error: error instanceof Error ? error.message : String(error),
      changed: false,
      draft,
      logs,
      savedFiles,
    };
  } finally {
    try {
      if (bridgeHandle?.alive) bridgeHandle.dispose();
      vm.dispose();
      rt.dispose();
    } catch {
      // ignore dispose error
    }
  }
}

export async function runPluginEditorAction(
  project: Project,
  plugin: ProjectPlugin,
  actionId: string,
  args: Readonly<Record<string, unknown>> = {},
  fileBridge: EditorFilePickerBridge = {},
): Promise<EditorActionResult> {
  try {
    await preloadScriptEngine();
  } catch (error) {
    return { ok: false, error: `QuickJS engine load failed: ${error instanceof Error ? error.message : String(error)}`, changed: false, logs: [], savedFiles: [] };
  }
  const actionDef = plugin.manifest.editor?.actions?.find((a) => a.id === actionId);
  if (!actionDef) {
    return { ok: false, error: `Plugin "${plugin.id}" has no editor action "${actionId}".`, changed: false, logs: [], savedFiles: [] };
  }
  const coerced = coercePluginParams(actionDef.args, args);
  const res = runEditorVm(project, plugin, { method: "runAction", args: [actionId, JSON.stringify(coerced)], allowWrites: true }, fileBridge);
  if (!res.ok) {
    return { ok: false, error: res.error, changed: false, logs: res.logs, savedFiles: [] };
  }
  for (const file of res.savedFiles) {
    fileBridge.saveTextFile?.(file.name, file.text, file.mime);
  }
  const summary =
    typeof res.value === "string"
      ? res.value
      : res.value && typeof res.value === "object" && typeof (res.value as { summary?: unknown }).summary === "string"
        ? (res.value as { summary: string }).summary
        : `${plugin.manifest.name}: ${actionDef.label} 완료`;
  return {
    ok: true,
    summary,
    changed: res.changed,
    ...(res.changed ? { nextProject: res.draft } : {}),
    logs: res.logs,
    savedFiles: res.savedFiles,
  };
}

export async function renderPluginEditorTab(
  project: Project,
  plugin: ProjectPlugin,
  tabId: string,
): Promise<EditorTabRenderResult> {
  try {
    await preloadScriptEngine();
  } catch (error) {
    return { ok: false, node: null, error: `QuickJS engine load failed: ${error instanceof Error ? error.message : String(error)}` };
  }
  const res = runEditorVm(project, plugin, { method: "renderTab", args: [tabId], allowWrites: false });
  if (!res.ok) return { ok: false, node: null, error: res.error };
  const allowedResources = new Set(Object.keys(project.assets.uploaded));
  return {
    ok: true,
    node: sanitizeUiNode(res.value, { allowedResourceIds: allowedResources, resourceIdAliases: plugin.bundledAssetMap }),
  };
}

export async function dispatchPluginEditorTabAction(
  project: Project,
  plugin: ProjectPlugin,
  tabId: string,
  actionId: string,
  payload?: string,
  fileBridge: EditorFilePickerBridge = {},
): Promise<EditorActionResult> {
  try {
    await preloadScriptEngine();
  } catch (error) {
    return { ok: false, error: `QuickJS engine load failed: ${error instanceof Error ? error.message : String(error)}`, changed: false, logs: [], savedFiles: [] };
  }
  const res = runEditorVm(
    project,
    plugin,
    { method: "tabAction", args: [tabId, actionId, payload ?? ""], allowWrites: true },
    fileBridge,
  );
  if (!res.ok) return { ok: false, error: res.error, changed: false, logs: res.logs, savedFiles: [] };
  for (const file of res.savedFiles) {
    fileBridge.saveTextFile?.(file.name, file.text, file.mime);
  }
  return {
    ok: true,
    changed: res.changed,
    ...(res.changed ? { nextProject: res.draft } : {}),
    logs: res.logs,
    savedFiles: res.savedFiles,
  };
}

/** Runs `editor.lint()` across all enabled plugins declaring `"editor:lint"` (Phase 4). */
export function runPluginEditorLintSync(project: Project): PluginLintIssue[] {
  const mod = scriptEngineModule();
  if (!mod) return [];
  const issues: PluginLintIssue[] = [];
  for (const plugin of project.plugins ?? []) {
    if (!plugin.enabled || !plugin.manifest.editor?.hasLint) continue;
    if (!plugin.manifest.permissions.includes("editor:lint")) continue;
    const res = runEditorVm(project, plugin, { method: "runLint", args: [], allowWrites: false }, {}, mod);
    if (!res.ok) {
      issues.push({
        pluginId: plugin.id,
        code: `plugin:${plugin.id}:lint-error`,
        severity: "error",
        message: `린트 실행 실패: ${res.error ?? "알 수 없는 오류"}`,
      });
      continue;
    }
    if (!Array.isArray(res.value)) {
      issues.push({
        pluginId: plugin.id,
        code: `plugin:${plugin.id}:lint-invalid-result`,
        severity: "error",
        message: "린트 콜백이 배열을 반환하지 않았습니다.",
      });
      continue;
    }
    for (const raw of res.value.slice(0, 64)) {
      if (!raw || typeof raw !== "object") continue;
      const r = raw as Record<string, unknown>;
      const code = typeof r.code === "string" && r.code.trim() ? r.code.trim().slice(0, 48) : "plugin-lint";
      const message = typeof r.message === "string" && r.message.trim() ? r.message.trim().slice(0, 240) : "";
      if (!message) continue;
      const severity = r.severity === "error" || r.severity === "info" ? r.severity : "warning";
      const targetId = typeof r.targetId === "string" && r.targetId.trim() ? r.targetId.trim().slice(0, 80) : undefined;
      issues.push({ pluginId: plugin.id, code: `plugin:${plugin.id}:${code}`, severity, message, ...(targetId ? { targetId } : {}) });
    }
  }
  return issues;
}

export async function runPluginEditorAiTool(
  project: Project,
  plugin: ProjectPlugin,
  toolName: string,
  args: Readonly<Record<string, unknown>> = {},
): Promise<EditorAiToolResult> {
  await preloadScriptEngine();
  if (!plugin.manifest.permissions.includes("editor:aiTools")) {
    return { ok: false, error: `Plugin "${plugin.id}" does not declare "editor:aiTools" permission.`, changed: false, logs: [] };
  }
  const toolDef = plugin.manifest.editor?.aiTools?.find((t) => t.name === toolName);
  if (!toolDef) {
    return { ok: false, error: `Plugin "${plugin.id}" has no AI tool "${toolName}".`, changed: false, logs: [] };
  }
  const coerced = coercePluginParams(toolDef.args, args);
  const res = runEditorVm(project, plugin, {
    method: "runAiTool",
    args: [toolName, JSON.stringify(coerced)],
    allowWrites: toolDef.mode === "write",
  });
  if (!res.ok) return { ok: false, error: res.error, changed: false, logs: res.logs };
  return {
    ok: true,
    data: res.value,
    changed: res.changed,
    ...(res.changed ? { nextProject: res.draft } : {}),
    logs: res.logs,
  };
}
