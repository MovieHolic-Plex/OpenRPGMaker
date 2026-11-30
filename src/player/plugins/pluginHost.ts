// player/plugins/pluginHost.ts — Persistent per-session QuickJS-wasm runtime for OPRN Plugin v1 (Phase 1–2).
//
// Security invariants (Defense-in-Depth L2–L4):
// - One isolated QuickJSRuntime + QuickJSContext per enabled plugin (zero shared JS prototypes/globals).
// - Hard memory (8 MB), stack (512 KB), and per-call CPU interrupt budgets (16 ms field / 100 ms battle / 500 ms cmd).
// - `onTick` throttled to <= 10 Hz.
// - Circuit breaker: 3 consecutive failures or timeouts isolate & dispose that plugin without freezing the game.
// - State (`session.pluginState[id]`, <= 256 KB) and globalMeta (<= 64 KB) are prototype-pollution-sanitized JSON.
import type { QuickJSContext, QuickJSHandle, QuickJSRuntime, QuickJSWASMModule } from "quickjs-emscripten-core";
import { SCRIPT_API } from "@/project/script/apiSpec";
import { nextSessionRandom, type PlaySession } from "@/project/session";
import type { PlaySessionLike } from "@/project/sessionRuntimeTypes";
import { resolveTimeSystem, timePhaseFor } from "@/project/gameTime";
import { normalizeActorRecord } from "@/project/actorModel";
import type { Command, Project } from "@/project/types";
import {
  PLUGIN_LIMITS,
  type GlobalPluginMetaMap,
  type PluginHookName,
  type PluginJsonObject,
  type PluginJsonValue,
  type PluginMenuTabDef,
  type PluginPermission,
  type ProjectPlugin,
} from "@/project/plugins/types";
import { sanitizeHudOutputs, sanitizeUiNode, type PluginHudSlot, type UiNode } from "@/project/plugins/uiDsl";
import { coercePluginParams, normalizeGlobalPluginMetaMap, sanitizeJsonValue, sanitizePluginJsonObject } from "@/project/plugins/validate";
import { scriptEngineModule } from "@/player/script/engine";
import { recordScriptLog } from "@/player/script/scriptLog";
import { readPluginGlobalMeta, registerBeforeSaveSessionListener, writePluginGlobalMeta } from "@/player/saveSlots";
import { HOST_API, type HostContext } from "@/player/script/hostApi";

export interface DamageHookInput {
  readonly attackerId: string;
  readonly attackerSide: "actor" | "enemy";
  readonly targetId: string;
  readonly targetSide: "actor" | "enemy";
  readonly skillId?: string;
  readonly damage: number;
  readonly critical: boolean;
  readonly magical: boolean;
}

export interface ShopPriceHookInput {
  readonly itemId: string;
  readonly mode: "buy" | "sell";
  readonly price: number;
}

export interface RenderedHudEntry {
  readonly pluginId: string;
  readonly pluginName: string;
  readonly slot: PluginHudSlot;
  readonly node: UiNode;
}

export interface PluginMenuTabEntry {
  readonly pluginId: string;
  readonly pluginName: string;
  readonly tab: PluginMenuTabDef;
}

export interface PluginRuntimeStatus {
  readonly id: string;
  readonly name: string;
  readonly active: boolean;
  readonly isolated: boolean;
  readonly failures: number;
  readonly lastError?: string;
}

export interface PluginHostOptions {
  readonly storage?: Storage | null;
  readonly onWarning?: (pluginId: string, pluginName: string, message: string) => void;
  /** Optional interpreter context supplier when calling awaitable/state game.* methods outside a command. */
  readonly getHostContext?: () => HostContext | undefined;
}

const SYNC_NAMES = SCRIPT_API.filter((e) => !e.awaits).map((e) => e.name);
const AWAIT_NAMES = SCRIPT_API.filter((e) => e.awaits).map((e) => e.name);

const WRITE_GAME_APIS = new Set([
  "setSwitch",
  "setVar",
  "addVar",
  "setText",
  "setSelfSwitch",
  "addGold",
  "addItem",
  "removeItem",
  "addToParty",
  "removeFromParty",
  "gainExp",
  "setLevel",
  "setHp",
  "setMp",
  "recoverAll",
  "learnSkill",
]);

/** Awaitable command kinds allowed without `runtime:state` (pure presentation/wait/audio). */
const NON_STATE_AWAIT_KINDS = new Set([
  "showMessage",
  "showChoice",
  "wait",
  "fadeScreen",
  "flashScreen",
  "shakeScreen",
  "tintScreen",
  "playSe",
  "playBgm",
  "stopBgm",
  "showBalloon",
  "showPicture",
  "erasePicture",
  "movePicture",
  "showEmote",
  "floatingText",
  "locationBanner",
  "speechBubble",
  "impactFrame",
  "toastNotification",
  "bossIntroCard",
  "scrollingText",
  "crisisCountdown",
]);

function planRequiresStatePermission(commands: readonly Command[]): boolean {
  for (const cmd of commands) {
    if (!NON_STATE_AWAIT_KINDS.has(cmd.kind)) return true;
    const rec = cmd as unknown as Record<string, unknown>;
    for (const key of ["commands", "thenBranch", "elseBranch", "victoryBranch", "defeatBranch", "escapeBranch"]) {
      const nested = rec[key];
      if (Array.isArray(nested) && planRequiresStatePermission(nested as Command[])) return true;
    }
    if (Array.isArray(rec.choices)) {
      for (const ch of rec.choices as Array<{ commands?: unknown }>) {
        if (Array.isArray(ch?.commands) && planRequiresStatePermission(ch.commands as Command[])) return true;
      }
    }
  }
  return false;
}

const PLUGIN_PRELUDE = `(() => {
  "use strict";
  const host = globalThis.__pluginHost;
  delete globalThis.__pluginHost;
  const callGame = host.callGame;
  const queueAwait = host.queueAwait;
  const stateOp = host.stateOp;
  const metaOp = host.metaOp;
  const logFn = host.log;
  const parse = JSON.parse, stringify = JSON.stringify;
  const unwrap = (t) => parse(t).v;
  const encode = (v) => stringify(v, (_k, val) => (val === undefined ? null : val));

  const game = {};
  for (const name of ${JSON.stringify(SYNC_NAMES)}) {
    game[name] = (...args) => unwrap(callGame(name, encode(args)));
  }
  for (const name of ${JSON.stringify(AWAIT_NAMES)}) {
    game[name] = (...args) => {
      unwrap(queueAwait(name, encode(args)));
      return Promise.resolve(undefined);
    };
  }
  Object.freeze(game);

  const makeStore = (op) => Object.freeze({
    get: (key) => unwrap(op("get", String(key), "null")),
    set: (key, val) => { unwrap(op("set", String(key), encode(val))); },
    delete: (key) => { unwrap(op("delete", String(key), "null")); },
    all: () => unwrap(op("all", "", "null")),
    replace: (obj) => { unwrap(op("replace", "", encode(obj))); },
  });

  const state = makeStore(stateOp);
  const globalMeta = makeStore(metaOp);
  const params = Object.freeze(unwrap(host.getParams()));
  const pluginData = Object.freeze(unwrap(host.getPluginData()));
  const ctx = Object.freeze({
    game,
    params,
    state,
    globalMeta,
    pluginData,
    log: (...values) => { logFn(values.map((v) => (typeof v === "string" ? v : stringify(v) ?? String(v))).join(" ")); },
  });

  Math.random = () => unwrap(host.random());
  const RealDate = Date;
  function FakeDate(...args) {
    const now = unwrap(host.now());
    if (!new.target) return new RealDate(now).toString();
    return args.length === 0 ? new RealDate(now) : new RealDate(...args);
  }
  FakeDate.prototype = RealDate.prototype;
  FakeDate.now = () => unwrap(host.now());
  FakeDate.parse = RealDate.parse;
  FakeDate.UTC = RealDate.UTC;
  globalThis.Date = FakeDate;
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
      globalThis.__oprnPluginDef = def;
      globalThis.__oprnPluginCtx = ctx;
      return true;
    },
    callHook(name, payloadJson) {
      const def = globalThis.__oprnPluginDef;
      const fn = def && def.hooks && def.hooks[name];
      if (typeof fn !== "function") return JSON.stringify({ has: false });
      const payload = payloadJson ? parse(payloadJson) : undefined;
      const out = fn(globalThis.__oprnPluginCtx, payload);
      return JSON.stringify({ has: true, value: out === undefined ? null : out });
    },
    callCommand(cmdId, argsJson) {
      const def = globalThis.__oprnPluginDef;
      const entry = def && def.commands && def.commands[cmdId];
      if (!entry || typeof entry.run !== "function") {
        throw new Error("Unknown plugin command: " + cmdId);
      }
      const args = argsJson ? parse(argsJson) : {};
      const out = entry.run(globalThis.__oprnPluginCtx, args);
      return out;
    },
    renderMenuTab(tabId) {
      const def = globalThis.__oprnPluginDef;
      const tab = Array.isArray(def && def.menuTabs) ? def.menuTabs.find((t) => t && t.id === tabId) : null;
      if (!tab || typeof tab.render !== "function") return "null";
      const out = tab.render(globalThis.__oprnPluginCtx);
      return JSON.stringify(out === undefined ? null : out);
    },
    menuTabAction(tabId, actionId, payload) {
      const def = globalThis.__oprnPluginDef;
      const tab = Array.isArray(def && def.menuTabs) ? def.menuTabs.find((t) => t && t.id === tabId) : null;
      if (tab && typeof tab.onAction === "function") {
        tab.onAction(globalThis.__oprnPluginCtx, actionId, payload === "" ? undefined : payload);
      }
    },
  };
})()`;

interface PluginVmInstance {
  readonly plugin: ProjectPlugin;
  readonly permissions: ReadonlySet<PluginPermission>;
  readonly hooks: ReadonlySet<PluginHookName>;
  rt?: QuickJSRuntime;
  vm?: QuickJSContext;
  bridgeHandle?: ReturnType<QuickJSContext["evalCode"]> extends infer R ? (R extends { value: infer V } ? V : never) : never;
  deadline: number;
  timedOut: boolean;
  failures: number;
  isolated: boolean;
  lastError?: string;
}

const sessionHosts = new WeakMap<PlaySessionLike, PluginHost>();

export function registerSessionPluginHost(session: PlaySessionLike, host: PluginHost): void {
  sessionHosts.set(session, host);
}

export function getSessionPluginHost(session: PlaySessionLike): PluginHost | undefined {
  return sessionHosts.get(session);
}

export function unregisterSessionPluginHost(session: PlaySessionLike): void {
  sessionHosts.delete(session);
}

registerBeforeSaveSessionListener((session) => {
  sessionHosts.get(session)?.dispatchHook("onBeforeSave");
});

export interface BattleStateOverride {
  switches: Record<string, boolean>;
  variables: Record<string, number>;
}

function remapBundledAssetArgs(
  plugin: ProjectPlugin,
  apiName: string,
  args: readonly unknown[],
): readonly unknown[] {
  const map = plugin.bundledAssetMap;
  if (!map || args.length === 0) return args;
  if (apiName === "playSe" || apiName === "playBgm" || apiName === "playSound") {
    const first = args[0];
    if (typeof first === "string" && Object.prototype.hasOwnProperty.call(map, first)) {
      return [map[first]!, ...args.slice(1)];
    }
  }
  return args;
}

/** Light direct sync game.* fallback when no active Interpreter HostContext is bound (e.g., during field hooks or battle). */
function fallbackSyncGameCall(
  project: Project,
  session: PlaySession,
  name: string,
  args: readonly unknown[],
  battleStateOverride?: BattleStateOverride,
): unknown {
  const switches = battleStateOverride ? battleStateOverride.switches : session.switches;
  const variables = battleStateOverride ? battleStateOverride.variables : session.variables;
  const resolveSwitchId = (raw: unknown): string => {
    const id = String(raw ?? "");
    if (!id) return "";
    if (project.switches.some((s) => s.id === id)) return id;
    return project.switches.find((s) => s.name === id)?.id ?? id;
  };
  const resolveVarId = (raw: unknown): string => {
    const id = String(raw ?? "");
    if (!id) return "";
    if (project.variables.some((v) => v.id === id)) return id;
    return project.variables.find((v) => v.name === id)?.id ?? id;
  };

  switch (name) {
    case "getSwitch": {
      const id = resolveSwitchId(args[0]);
      return id ? switches[id] === true : false;
    }
    case "setSwitch": {
      const id = resolveSwitchId(args[0]);
      if (id) switches[id] = Boolean(args[1]);
      return undefined;
    }
    case "getVar": {
      const id = resolveVarId(args[0]);
      return id ? (variables[id] ?? 0) : 0;
    }
    case "setVar": {
      const id = resolveVarId(args[0]);
      const val = Number(args[1]);
      if (!Number.isFinite(val)) throw new TypeError("game.setVar: value must be finite");
      if (id) variables[id] = Math.trunc(val);
      return undefined;
    }
    case "addVar": {
      const id = resolveVarId(args[0]);
      const delta = Number(args[1]);
      if (!Number.isFinite(delta)) throw new TypeError("game.addVar: delta must be finite");
      const next = (variables[id] ?? 0) + Math.trunc(delta);
      if (id) variables[id] = next;
      return next;
    }
    case "getText": {
      const id = String(args[0] ?? "");
      return session.stringVariables?.[id] ?? "";
    }
    case "setText": {
      const id = String(args[0] ?? "");
      if (id) {
        session.stringVariables ??= {};
        session.stringVariables[id] = String(args[1] ?? "").slice(0, 10_000);
      }
      return undefined;
    }
    case "gold":
      return session.gold;
    case "addGold": {
      const delta = Math.trunc(Number(args[0] ?? 0));
      if (!Number.isFinite(delta)) throw new TypeError("game.addGold: amount must be finite");
      session.gold = Math.max(0, session.gold + delta);
      return undefined;
    }
    case "itemCount": {
      const id = String(args[0] ?? "");
      return session.inventory[id] ?? 0;
    }
    case "hasItem": {
      const id = String(args[0] ?? "");
      const count = Math.max(1, Math.trunc(Number(args[1] ?? 1)));
      return (session.inventory[id] ?? 0) >= count;
    }
    case "addItem": {
      const id = String(args[0] ?? "");
      const count = Math.max(1, Math.trunc(Number(args[1] ?? 1)));
      if (id) session.inventory[id] = (session.inventory[id] ?? 0) + count;
      return undefined;
    }
    case "removeItem": {
      const id = String(args[0] ?? "");
      const count = Math.max(1, Math.trunc(Number(args[1] ?? 1)));
      const cur = session.inventory[id] ?? 0;
      if (!id || cur < count) return false;
      const next = cur - count;
      if (next === 0) delete session.inventory[id];
      else session.inventory[id] = next;
      return true;
    }
    case "party":
      return [...session.partyActorIds];
    case "actor": {
      const id = String(args[0] ?? "");
      const rec = project.database.actors.find((a) => a.id === id);
      if (!rec) return undefined;
      const norm = normalizeActorRecord(rec);
      const vitals = session.actorVitals[id];
      return {
        id,
        name: session.actorNames?.[id] ?? norm.name,
        level: session.actorLevels[id] ?? norm.initialLevel,
        exp: session.actorExperience[id] ?? 0,
        hp: vitals?.hp ?? 0,
        maxHp: vitals?.maxHp ?? 0,
        mp: vitals?.mp ?? 0,
        maxMp: vitals?.maxMp ?? 0,
        inParty: session.partyActorIds.includes(id),
      };
    }
    case "mapId":
      return session.currentMapId;
    case "player":
      return {
        mapId: session.currentMapId,
        x: session.x,
        y: session.y,
        direction: session.playerFacing ?? "down",
      };
    case "time": {
      const timeCfg = resolveTimeSystem(project);
      if (!timeCfg || !session.gameTime) {
        return { enabled: false, hour: 12, minute: 0, day: 1, season: "spring", year: 1, phase: "day" };
      }
      return {
        enabled: true,
        hour: session.gameTime.hour,
        minute: session.gameTime.minute,
        day: session.gameTime.day,
        season: session.gameTime.season,
        year: session.gameTime.year,
        phase: timePhaseFor(session.gameTime),
      };
    }
    case "playTime":
      return Math.floor(session.playTimeSeconds ?? 0);
    case "random": {
      const max = Math.trunc(Number(args[0] ?? 1));
      if (!Number.isFinite(max) || max < 1) throw new RangeError("game.random: maxExclusive must be >= 1");
      return Math.floor(nextSessionRandom(session, "misc") * max);
    }
    case "log":
      return undefined;
    default:
      throw new Error(`game.${name}() requires an active event interpreter context.`);
  }
}

export class PluginHost {
  private readonly instances: PluginVmInstance[] = [];
  private readonly byId = new Map<string, PluginVmInstance>();
  private globalMeta: GlobalPluginMetaMap;
  private tickAccumulatorMs = 0;
  private activeHostCtx: HostContext | undefined;
  private battleStateOverride: BattleStateOverride | undefined;
  private queuedCommands: Command[] = [];
  private disposed = false;

  constructor(
    private readonly project: Project,
    private readonly session: PlaySession,
    private readonly options: PluginHostOptions = {},
    wasmModule?: QuickJSWASMModule,
  ) {
    this.globalMeta = readPluginGlobalMeta(options.storage);
    const mod = wasmModule ?? scriptEngineModule();
    const enabledPlugins = [...(project.plugins ?? [])]
      .filter((p) => p.enabled && p.compiled.trim().length > 0)
      .sort((a, b) => a.order - b.order);

    if (!mod || enabledPlugins.length === 0) return;

    for (const plugin of enabledPlugins) {
      const inst: PluginVmInstance = {
        plugin,
        permissions: new Set(plugin.manifest.permissions),
        hooks: new Set(plugin.manifest.hooks ?? []),
        deadline: Number.POSITIVE_INFINITY,
        timedOut: false,
        failures: 0,
        isolated: false,
      };
      this.bootInstance(mod, inst);
      this.instances.push(inst);
      this.byId.set(plugin.id, inst);
    }
  }

  private bootInstance(mod: QuickJSWASMModule, inst: PluginVmInstance): void {
    const rt = mod.newRuntime();
    rt.setMemoryLimit(PLUGIN_LIMITS.runtimeHeapBytes);
    rt.setMaxStackSize(PLUGIN_LIMITS.stackBytes);
    rt.setInterruptHandler(() => {
      if (performance.now() <= inst.deadline) return false;
      inst.timedOut = true;
      return true;
    });
    const vm = rt.newContext();
    inst.rt = rt;
    inst.vm = vm;

    const hostObj = vm.newObject();

    const callGameFn = vm.newFunction("callGame", (nameH, argsH) => {
      const name = vm.getString(nameH);
      const rawArgs = JSON.parse(vm.getString(argsH)) as unknown;
      const args = remapBundledAssetArgs(inst.plugin, name, Array.isArray(rawArgs) ? rawArgs : []);
      if (WRITE_GAME_APIS.has(name) && !inst.permissions.has("runtime:state")) {
        throw new Error(`Permission denied: plugin "${inst.plugin.id}" needs "runtime:state" to call game.${name}().`);
      }
      if (name === "log") {
        recordScriptLog("log", args.map(String).join(" "), `plugin:${inst.plugin.id}`);
        return vm.newString(JSON.stringify({ v: undefined }));
      }
      const ctx = this.activeHostCtx ?? this.options.getHostContext?.();
      let result: unknown;
      if (ctx && !this.battleStateOverride) {
        const impl = HOST_API[name as keyof typeof HOST_API];
        if (!impl) throw new Error(`Unknown game API: ${name}`);
        result = (impl as (c: HostContext, a: readonly unknown[]) => unknown)(ctx, args);
      } else {
        result = fallbackSyncGameCall(this.project, this.session, name, args, this.battleStateOverride);
      }
      return vm.newString(JSON.stringify({ v: result }));
    });

    const queueAwaitFn = vm.newFunction("queueAwait", (nameH, argsH) => {
      const name = vm.getString(nameH);
      const rawArgs = JSON.parse(vm.getString(argsH)) as unknown;
      const args = remapBundledAssetArgs(inst.plugin, name, Array.isArray(rawArgs) ? rawArgs : []);
      const ctx = this.activeHostCtx ?? this.options.getHostContext?.();
      if (!ctx) {
        throw new Error(`game.${name}() can only be awaited inside a pluginCommand.`);
      }
      const impl = HOST_API[name as keyof typeof HOST_API];
      if (!impl) throw new Error(`Unknown game API: ${name}`);
      const plan = (impl as (c: HostContext, a: readonly unknown[]) => { readonly commands: Command[] })(ctx, args);
      if (plan?.commands?.length) {
        if (!inst.permissions.has("runtime:state") && planRequiresStatePermission(plan.commands)) {
          throw new Error(`Permission denied: plugin "${inst.plugin.id}" needs "runtime:state" for game.${name}().`);
        }
        if (this.queuedCommands.length + plan.commands.length > 200) {
          throw new Error("Plugin command queued too many event commands (limit 200).");
        }
        this.queuedCommands.push(...plan.commands);
      }
      return vm.newString(JSON.stringify({ v: undefined }));
    });

    const stateOpFn = vm.newFunction("stateOp", (opH, keyH, valH) => {
      const op = vm.getString(opH);
      const key = vm.getString(keyH);
      const parsedVal = JSON.parse(vm.getString(valH)) as unknown;
      const result = this.handleStateStore(inst, "session", op, key, parsedVal);
      return vm.newString(JSON.stringify({ v: result }));
    });

    const metaOpFn = vm.newFunction("metaOp", (opH, keyH, valH) => {
      if (!inst.permissions.has("runtime:globalMeta")) {
        throw new Error(`Permission denied: plugin "${inst.plugin.id}" needs "runtime:globalMeta".`);
      }
      const op = vm.getString(opH);
      const key = vm.getString(keyH);
      const parsedVal = JSON.parse(vm.getString(valH)) as unknown;
      const result = this.handleStateStore(inst, "globalMeta", op, key, parsedVal);
      return vm.newString(JSON.stringify({ v: result }));
    });

    const logFn = vm.newFunction("log", (textH) => {
      recordScriptLog("log", vm.getString(textH), `plugin:${inst.plugin.id}`);
      return vm.undefined;
    });

    const getParamsFn = vm.newFunction("getParams", () => {
      const coerced = coercePluginParams(inst.plugin.manifest.params, inst.plugin.params);
      return vm.newString(JSON.stringify({ v: coerced }));
    });

    const getPluginDataFn = vm.newFunction("getPluginData", () => {
      const data = this.project.pluginData?.[inst.plugin.id] ?? {};
      return vm.newString(JSON.stringify({ v: data }));
    });

    const randomFn = vm.newFunction("random", () => vm.newString(JSON.stringify({ v: nextSessionRandom(this.session, "misc") })));
    const nowFn = vm.newFunction("now", () => {
      const base = Date.UTC(2000, 0, 1) + Math.floor((this.session.playTimeSeconds ?? 0) * 1000);
      return vm.newString(JSON.stringify({ v: base }));
    });

    vm.setProp(hostObj, "callGame", callGameFn);
    vm.setProp(hostObj, "queueAwait", queueAwaitFn);
    vm.setProp(hostObj, "stateOp", stateOpFn);
    vm.setProp(hostObj, "metaOp", metaOpFn);
    vm.setProp(hostObj, "log", logFn);
    vm.setProp(hostObj, "getParams", getParamsFn);
    vm.setProp(hostObj, "getPluginData", getPluginDataFn);
    vm.setProp(hostObj, "random", randomFn);
    vm.setProp(hostObj, "now", nowFn);
    vm.setProp(vm.global, "__pluginHost", hostObj);

    callGameFn.dispose();
    queueAwaitFn.dispose();
    stateOpFn.dispose();
    metaOpFn.dispose();
    logFn.dispose();
    getParamsFn.dispose();
    getPluginDataFn.dispose();
    randomFn.dispose();
    nowFn.dispose();
    hostObj.dispose();

    inst.timedOut = false;
    inst.deadline = performance.now() + PLUGIN_LIMITS.commandCpuMs;
    try {
      const preludeRes = vm.evalCode(PLUGIN_PRELUDE, "plugin-prelude.js");
      if (preludeRes.error) {
        const msg = this.formatError(vm, preludeRes.error, inst.timedOut);
        preludeRes.error.dispose();
        this.isolate(inst, `Boot failed: ${msg}`);
        return;
      }
      inst.bridgeHandle = preludeRes.value;

      const wrapped = `(function(require, exports, module) {\n${inst.plugin.compiled}\n})`;
      const modRes = vm.evalCode(wrapped, `plugin:${inst.plugin.id}.js`);
      if (modRes.error) {
        const msg = this.formatError(vm, modRes.error, inst.timedOut);
        modRes.error.dispose();
        this.isolate(inst, `Load failed: ${msg}`);
        return;
      }
      const loadFn = vm.getProp(inst.bridgeHandle, "load");
      const loaded = vm.callFunction(loadFn, inst.bridgeHandle, modRes.value);
      loadFn.dispose();
      modRes.value.dispose();
      if (loaded.error) {
        const msg = this.formatError(vm, loaded.error, inst.timedOut);
        loaded.error.dispose();
        this.isolate(inst, `Init failed: ${msg}`);
        return;
      }
      loaded.value.dispose();
    } finally {
      inst.deadline = Number.POSITIVE_INFINITY;
    }
  }

  private handleStateStore(
    inst: PluginVmInstance,
    bucket: "session" | "globalMeta",
    op: string,
    key: string,
    value: unknown,
  ): unknown {
    const id = inst.plugin.id;
    const maxBytes = bucket === "session" ? PLUGIN_LIMITS.maxStateBytesPerPlugin : PLUGIN_LIMITS.maxGlobalMetaBytesPerPlugin;
    const current: PluginJsonObject =
      bucket === "session"
        ? (this.session.pluginState?.[id] ?? {})
        : (this.globalMeta[id] ?? {});

    if (op === "get") {
      if (key === "__proto__" || key === "constructor" || key === "prototype") return undefined;
      return Object.prototype.hasOwnProperty.call(current, key) ? current[key] : undefined;
    }
    if (op === "all") {
      return { ...current };
    }

    const next: PluginJsonObject = op === "replace"
      ? (value && typeof value === "object" && !Array.isArray(value) ? (sanitizeJsonValue(value) as PluginJsonObject) : {})
      : { ...current };

    if (op === "set") {
      if (key === "__proto__" || key === "constructor" || key === "prototype") {
        throw new Error(`Forbidden state key "${key}".`);
      }
      next[key] = sanitizeJsonValue(value) as PluginJsonValue;
    } else if (op === "delete") {
      delete next[key];
    }

    const checked = sanitizePluginJsonObject(next, maxBytes);
    if (!checked.ok) throw new Error(checked.error);

    if (bucket === "session") {
      this.session.pluginState ??= {};
      this.session.pluginState[id] = checked.value;
    } else if (this.options.storage === null) {
      if (!Object.prototype.hasOwnProperty.call(this.globalMeta, id) && Object.keys(this.globalMeta).length >= PLUGIN_LIMITS.maxPluginsPerProject) {
        throw new Error(`Global metadata capacity (${PLUGIN_LIMITS.maxPluginsPerProject} plugins) reached; cannot store new plugin "${id}".`);
      }
      this.globalMeta[id] = checked.value;
    } else {
      if (!Object.prototype.hasOwnProperty.call(this.globalMeta, id) && Object.keys(this.globalMeta).length >= PLUGIN_LIMITS.maxPluginsPerProject) {
        throw new Error(`Global metadata capacity (${PLUGIN_LIMITS.maxPluginsPerProject} plugins) reached; cannot store new plugin "${id}".`);
      }
      const candidate: GlobalPluginMetaMap = { ...this.globalMeta, [id]: checked.value };
      const normalized = normalizeGlobalPluginMetaMap(candidate);
      if (!Object.prototype.hasOwnProperty.call(normalized, id)) {
        throw new Error(`Failed to persist globalMeta for plugin "${id}" (dropped by storage limits).`);
      }
      if (!writePluginGlobalMeta(normalized, this.options.storage)) {
        throw new Error(`Failed to persist globalMeta for plugin "${id}" (storage unavailable or quota exceeded).`);
      }
      this.globalMeta = normalized;
    }
    return undefined;
  }

  private formatError(vm: QuickJSContext, errHandle: Parameters<QuickJSContext["dump"]>[0], timedOut: boolean): string {
    const dumped = vm.dump(errHandle);
    if (timedOut) return "CPU time budget exceeded (possible infinite loop)";
    if (dumped && typeof dumped === "object" && "message" in dumped) {
      const rec = dumped as { name?: unknown; message?: unknown };
      return `${typeof rec.name === "string" ? rec.name : "Error"}: ${String(rec.message)}`;
    }
    return String(dumped);
  }

  private recordFailure(inst: PluginVmInstance, message: string): void {
    inst.failures += 1;
    inst.lastError = message;
    recordScriptLog("error", message, `plugin:${inst.plugin.id}`);
    if (inst.failures >= PLUGIN_LIMITS.circuitBreakerThreshold) {
      this.isolate(inst, `연속 ${inst.failures}회 오류로 자동 격리됨: ${message}`);
    }
  }

  private isolate(inst: PluginVmInstance, reason: string): void {
    inst.isolated = true;
    inst.lastError = reason;
    this.disposeInstance(inst);
    recordScriptLog("error", reason, `plugin:${inst.plugin.id}`);
    this.options.onWarning?.(inst.plugin.id, inst.plugin.manifest.name, reason);
  }

  private disposeInstance(inst: PluginVmInstance): void {
    try {
      if (inst.bridgeHandle?.alive) inst.bridgeHandle.dispose();
      inst.bridgeHandle = undefined;
      inst.vm?.dispose();
      inst.vm = undefined;
      inst.rt?.dispose();
      inst.rt = undefined;
    } catch {
      // ignore double dispose
    }
  }

  private invokeHook(
    inst: PluginVmInstance,
    hookName: PluginHookName,
    payload: unknown,
    cpuMs: number,
  ): { readonly has: boolean; readonly value?: unknown } {
    if (this.disposed || inst.isolated || !inst.vm || !inst.rt || !inst.bridgeHandle) return { has: false };
    if (!inst.hooks.has(hookName)) return { has: false };
    const vm = inst.vm;
    inst.timedOut = false;
    inst.deadline = performance.now() + cpuMs;
    try {
      const fn = vm.getProp(inst.bridgeHandle, "callHook");
      const nameH = vm.newString(hookName);
      const payloadH = vm.newString(payload === undefined ? "" : JSON.stringify(payload));
      const res = vm.callFunction(fn, inst.bridgeHandle, nameH, payloadH);
      fn.dispose();
      nameH.dispose();
      payloadH.dispose();
      if (res.error) {
        const msg = this.formatError(vm, res.error, inst.timedOut);
        res.error.dispose();
        this.recordFailure(inst, `${hookName}: ${msg}`);
        return { has: false };
      }
      const rawText = vm.getString(res.value);
      res.value.dispose();
      const jobs = inst.rt.executePendingJobs();
      if (jobs.error) {
        const msg = this.formatError(vm, jobs.error, inst.timedOut);
        jobs.error.dispose();
        this.recordFailure(inst, `${hookName} async: ${msg}`);
        return { has: false };
      }
      inst.failures = 0;
      const parsed = JSON.parse(rawText) as { has: boolean; value?: unknown };
      return parsed;
    } catch (error) {
      this.recordFailure(inst, `${hookName}: ${error instanceof Error ? error.message : String(error)}`);
      return { has: false };
    } finally {
      inst.deadline = Number.POSITIVE_INFINITY;
    }
  }

  get activeCount(): number {
    return this.instances.filter((i) => !i.isolated && !!i.vm).length;
  }

  getStatus(): PluginRuntimeStatus[] {
    return this.instances.map((i) => ({
      id: i.plugin.id,
      name: i.plugin.manifest.name,
      active: !i.isolated && !!i.vm,
      isolated: i.isolated,
      failures: i.failures,
      ...(i.lastError ? { lastError: i.lastError } : {}),
    }));
  }

  dispatchHook(hookName: PluginHookName, payload?: unknown, cpuMs: number = PLUGIN_LIMITS.fieldHookCpuMs): void {
    for (const inst of this.instances) {
      if (hookName === "onActionInput" && !inst.permissions.has("runtime:input")) continue;
      if ((hookName === "onBattleStart" || hookName === "onTurnStart" || hookName === "onBattleEnd") && !inst.permissions.has("runtime:battle")) continue;
      this.invokeHook(inst, hookName, payload, cpuMs);
    }
  }

  /** Throttled field tick (<= 10 Hz). */
  tick(deltaMs: number, mapId: string): void {
    if (this.disposed || this.instances.length === 0) return;
    this.tickAccumulatorMs += Math.max(0, deltaMs);
    if (this.tickAccumulatorMs < PLUGIN_LIMITS.tickMinIntervalMs) return;
    const elapsed = this.tickAccumulatorMs;
    this.tickAccumulatorMs = 0;
    this.dispatchHook("onTick", { deltaMs: elapsed, mapId }, PLUGIN_LIMITS.fieldHookCpuMs);
  }

  modifyMoveSpeed(baseSpeed: number, running: boolean): number {
    let speed = baseSpeed;
    for (const inst of this.instances) {
      const out = this.invokeHook(inst, "onMoveSpeed", { speed, running }, PLUGIN_LIMITS.fieldHookCpuMs);
      if (out.has && typeof out.value === "number" && Number.isFinite(out.value)) {
        speed = out.value;
      }
    }
    const min = baseSpeed * PLUGIN_LIMITS.minMoveSpeedMultiplier;
    const max = baseSpeed * PLUGIN_LIMITS.maxMoveSpeedMultiplier;
    return Math.max(min, Math.min(max, speed));
  }

  modifyDamage(payload: DamageHookInput): number {
    let damage = payload.damage;
    for (const inst of this.instances) {
      if (!inst.permissions.has("runtime:battle")) continue;
      const out = this.invokeHook(inst, "onModifyDamage", { ...payload, damage }, PLUGIN_LIMITS.battleHookCpuMs);
      if (out.has && typeof out.value === "number" && Number.isFinite(out.value)) {
        damage = Math.max(0, Math.round(out.value));
      }
    }
    return damage;
  }

  modifyShopPrice(payload: ShopPriceHookInput): number {
    let price = payload.price;
    for (const inst of this.instances) {
      const out = this.invokeHook(inst, "onShopPrice", { ...payload, price }, PLUGIN_LIMITS.fieldHookCpuMs);
      if (out.has && typeof out.value === "number" && Number.isFinite(out.value)) {
        price = Math.max(0, Math.round(out.value));
      }
    }
    return price;
  }

  /** Executes a declared `{ kind: "pluginCommand" }` and returns any awaitable event commands queued by `game.*`. */
  runCommand(
    pluginId: string,
    commandId: string,
    args: Readonly<Record<string, unknown>> | undefined,
    hostCtx?: HostContext,
  ): { readonly ok: boolean; readonly queuedCommands: Command[]; readonly error?: string } {
    const inst = this.byId.get(pluginId);
    if (!inst) return { ok: false, queuedCommands: [], error: `Plugin "${pluginId}" is not installed or disabled.` };
    if (inst.isolated || !inst.vm || !inst.rt || !inst.bridgeHandle) {
      return { ok: false, queuedCommands: [], error: `Plugin "${pluginId}" is currently isolated.` };
    }
    const cmdDef = inst.plugin.manifest.commands?.find((c) => c.id === commandId);
    if (!cmdDef) {
      return { ok: false, queuedCommands: [], error: `Plugin "${pluginId}" has no command "${commandId}".` };
    }
    const coercedArgs = coercePluginParams(cmdDef.args, args);
    const vm = inst.vm;
    this.activeHostCtx = hostCtx;
    this.queuedCommands = [];
    inst.timedOut = false;
    inst.deadline = performance.now() + PLUGIN_LIMITS.commandCpuMs;
    try {
      const fn = vm.getProp(inst.bridgeHandle, "callCommand");
      const idH = vm.newString(commandId);
      const argsH = vm.newString(JSON.stringify(coercedArgs));
      const res = vm.callFunction(fn, inst.bridgeHandle, idH, argsH);
      fn.dispose();
      idH.dispose();
      argsH.dispose();
      if (res.error) {
        const msg = this.formatError(vm, res.error, inst.timedOut);
        res.error.dispose();
        this.recordFailure(inst, `command:${commandId}: ${msg}`);
        return { ok: false, queuedCommands: [], error: msg };
      }
      const retHandle = res.value;
      const jobs = inst.rt.executePendingJobs();
      if (jobs.error) {
        retHandle.dispose();
        const msg = this.formatError(vm, jobs.error, inst.timedOut);
        jobs.error.dispose();
        this.recordFailure(inst, `command:${commandId}: ${msg}`);
        return { ok: false, queuedCommands: [], error: msg };
      }
      const promiseState = vm.getPromiseState(retHandle);
      retHandle.dispose();
      if (promiseState.type === "rejected") {
        const msg = this.formatError(vm, promiseState.error, inst.timedOut);
        promiseState.error.dispose();
        this.recordFailure(inst, `command:${commandId}: ${msg}`);
        return { ok: false, queuedCommands: [], error: msg };
      }
      if (promiseState.type === "fulfilled") {
        promiseState.value.dispose();
      }
      inst.failures = 0;
      return { ok: true, queuedCommands: [...this.queuedCommands] };
    } catch (error) {
      const msg = error instanceof Error ? error.message : String(error);
      this.recordFailure(inst, `command:${commandId}: ${msg}`);
      return { ok: false, queuedCommands: [], error: msg };
    } finally {
      inst.deadline = Number.POSITIVE_INFINITY;
      this.activeHostCtx = undefined;
      this.queuedCommands = [];
    }
  }

  get hasHudPlugins(): boolean {
    return this.instances.some((inst) => !inst.isolated && Boolean(inst.vm) && inst.permissions.has("runtime:hud"));
  }

  withBattleStateOverride<T>(state: BattleStateOverride | undefined, fn: () => T): T {
    const prev = this.battleStateOverride;
    this.battleStateOverride = state;
    try {
      return fn();
    } finally {
      this.battleStateOverride = prev;
    }
  }

  /** Collects sanitized Phase 2 HUD/Overlay widgets from all active plugins with `"runtime:hud"`. */
  collectHud(
    allowedResourceIds?: ReadonlySet<string>,
    options?: { readonly inBattle?: boolean },
  ): RenderedHudEntry[] {
    const out: RenderedHudEntry[] = [];
    for (const inst of this.instances) {
      if (!inst.permissions.has("runtime:hud")) continue;
      const res = this.invokeHook(inst, "onHud", undefined, PLUGIN_LIMITS.fieldHookCpuMs);
      if (!res.has || !res.value) continue;
      const sanitized = sanitizeHudOutputs(res.value, {
        allowedResourceIds,
        resourceIdAliases: inst.plugin.bundledAssetMap,
      });
      for (const entry of sanitized) {
        const scene = entry.scene ?? (entry.slot === "overlay.battleHand" ? "battle" : "all");
        if (options?.inBattle === true && scene === "field") continue;
        if (options?.inBattle === false && scene === "battle") continue;
        out.push({
          pluginId: inst.plugin.id,
          pluginName: inst.plugin.manifest.name,
          slot: entry.slot,
          node: entry.node,
        });
      }
    }
    return out;
  }

  /** Phase 2: Lists custom menu tabs from active plugins with `"runtime:menu"`. */
  listMenuTabs(): PluginMenuTabEntry[] {
    const out: PluginMenuTabEntry[] = [];
    for (const inst of this.instances) {
      if (inst.isolated || !inst.vm || !inst.permissions.has("runtime:menu")) continue;
      for (const tab of inst.plugin.manifest.menuTabs ?? []) {
        out.push({ pluginId: inst.plugin.id, pluginName: inst.plugin.manifest.name, tab });
      }
    }
    return out;
  }

  renderMenuTab(pluginId: string, tabId: string, allowedResourceIds?: ReadonlySet<string>): UiNode | null {
    const inst = this.byId.get(pluginId);
    if (!inst || inst.isolated || !inst.vm || !inst.bridgeHandle || !inst.permissions.has("runtime:menu")) return null;
    if (typeof tabId !== "string" || !tabId) return null;
    const vm = inst.vm;
    inst.timedOut = false;
    inst.deadline = performance.now() + PLUGIN_LIMITS.fieldHookCpuMs;
    let fn: QuickJSHandle | undefined;
    let idH: QuickJSHandle | undefined;
    let failureMsg: string | undefined;
    let output: UiNode | null = null;
    try {
      fn = vm.getProp(inst.bridgeHandle, "renderMenuTab");
      idH = vm.newString(tabId);
      const res = vm.callFunction(fn, inst.bridgeHandle, idH);
      if (res.error) {
        const msg = this.formatError(vm, res.error, inst.timedOut);
        res.error.dispose();
        failureMsg = `menuTab:${tabId}: ${msg}`;
      } else {
        const raw = JSON.parse(vm.getString(res.value)) as unknown;
        res.value.dispose();
        output = sanitizeUiNode(raw, {
          allowedResourceIds,
          resourceIdAliases: inst.plugin.bundledAssetMap,
        });
        inst.failures = 0;
      }
    } catch (error) {
      failureMsg = `menuTab:${tabId}: ${error instanceof Error ? error.message : String(error)}`;
    } finally {
      idH?.dispose();
      fn?.dispose();
      inst.deadline = Number.POSITIVE_INFINITY;
    }
    if (failureMsg) {
      this.recordFailure(inst, failureMsg);
      return null;
    }
    return output;
  }

  dispatchMenuTabAction(pluginId: string, tabId: string, actionId: string, payload?: string): void {
    const inst = this.byId.get(pluginId);
    if (!inst || inst.isolated || !inst.vm || !inst.rt || !inst.bridgeHandle || !inst.permissions.has("runtime:menu")) return;
    if (typeof tabId !== "string" || !tabId || typeof actionId !== "string" || !actionId) return;
    const vm = inst.vm;
    inst.timedOut = false;
    inst.deadline = performance.now() + PLUGIN_LIMITS.fieldHookCpuMs;
    let fn: QuickJSHandle | undefined;
    let tH: QuickJSHandle | undefined;
    let aH: QuickJSHandle | undefined;
    let pH: QuickJSHandle | undefined;
    let failureMsg: string | undefined;
    try {
      fn = vm.getProp(inst.bridgeHandle, "menuTabAction");
      tH = vm.newString(tabId);
      aH = vm.newString(actionId);
      pH = vm.newString(String(payload ?? ""));
      const res = vm.callFunction(fn, inst.bridgeHandle, tH, aH, pH);
      if (res.error) {
        const msg = this.formatError(vm, res.error, inst.timedOut);
        res.error.dispose();
        failureMsg = `menuTabAction:${tabId}/${actionId}: ${msg}`;
      } else {
        res.value.dispose();
        const jobs = inst.rt.executePendingJobs();
        if (jobs.error) {
          const msg = this.formatError(vm, jobs.error, inst.timedOut);
          jobs.error.dispose();
          failureMsg = `menuTabAction:${tabId}/${actionId} async: ${msg}`;
        } else {
          inst.failures = 0;
        }
      }
    } catch (error) {
      failureMsg = `menuTabAction:${tabId}/${actionId}: ${error instanceof Error ? error.message : String(error)}`;
    } finally {
      pH?.dispose();
      aH?.dispose();
      tH?.dispose();
      fn?.dispose();
      inst.deadline = Number.POSITIVE_INFINITY;
    }
    if (failureMsg) {
      this.recordFailure(inst, failureMsg);
    }
  }

  dispatchUiAction(pluginId: string, actionId: string, payload?: string): void {
    const inst = this.byId.get(pluginId);
    if (!inst) return;
    this.invokeHook(inst, "onUiAction", { actionId, payload }, PLUGIN_LIMITS.fieldHookCpuMs);
  }

  dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    for (const inst of this.instances) {
      this.disposeInstance(inst);
    }
    this.instances.length = 0;
    this.byId.clear();
  }
}
