// player/plugins/pluginHost.ts — Persistent per-session QuickJS-wasm runtime for OPRN Plugin v1 (Phase 1–2).
//
// Security invariants (Defense-in-Depth L2–L4):
// - One isolated QuickJSRuntime + QuickJSContext per enabled plugin (zero shared JS prototypes/globals).
// - Hard memory (8 MB), stack (512 KB), and per-call CPU interrupt budgets (16 ms field / 100 ms battle / 500 ms cmd).
// - `onTick` throttled to <= 10 Hz.
// - Circuit breaker: 3 consecutive failures or timeouts isolate & dispose that plugin without freezing the game.
// - State (`session.pluginState[id]`, <= 256 KB) and globalMeta (<= 64 KB) are prototype-pollution-sanitized JSON.
import type { QuickJSContext, QuickJSHandle, QuickJSRuntime, QuickJSWASMModule } from "quickjs-emscripten-core";
import type { BattlePluginBridge } from "@/battle/types";
import { SCRIPT_API } from "@/project/script/apiSpec";
import { nextSessionRandom, setMapTileOverride, type PlaySession } from "@/project/session";
import type { PlaySessionLike } from "@/project/sessionRuntimeTypes";
import { resolveTimeSystem, timePhaseFor } from "@/project/gameTime";
import { normalizeActorRecord } from "@/project/actorModel";
import { parseFieldFxId } from "@/project/containerFx";
import { isWeatherKind } from "@/project/p1FoundationRecords";
import { applyRuntimeMapOverrides } from "@/project/runtimeMap";
import type { Command, GameMap, Project } from "@/project/types";
import {
  PLUGIN_LIMITS,
  type GlobalPluginMetaMap,
  type PluginBattleAction,
  type PluginBattleSide,
  type PluginFieldAction,
  type PluginFieldOverlayLayer,
  type PluginHookName,
  type PluginJsonObject,
  type PluginJsonValue,
  type PluginMenuTabDef,
  type PluginPermission,
  type ProjectPlugin,
} from "@/project/plugins/types";
import { sanitizeHudOutputs, sanitizeUiNode, type PluginHudSlot, type UiNode } from "@/project/plugins/uiDsl";
import { coercePluginParams, normalizeGlobalPluginMetaMap, sanitizeJsonValue, sanitizePluginJsonObject } from "@/project/plugins/validate";
import { ensureM2Runtime } from "@/player/interpreter/m2RuntimeState";
import { scriptEngineModule } from "@/player/script/engine";
import { recordScriptLog } from "@/player/script/scriptLog";
import { readPluginGlobalMeta, registerBeforeSaveSessionListener, writePluginGlobalMeta } from "@/player/saveSlots";
import { HOST_API, type HostContext } from "@/player/script/hostApi";
import { normalizeWeatherParams, weatherToRuntimeString } from "@/player/weather/weatherModel";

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

export interface PluginFieldBridge {
  executeActions(actions: readonly PluginFieldAction[]): void;
}

export interface PluginFieldExecutionHooks {
  readonly onPlayFx?: (request: { readonly animationId: string; readonly x: number; readonly y: number }) => void;
  readonly onWeather?: (step: {
    readonly kind: "setWeather";
    readonly weather: import("@/project/types").WeatherKind;
    readonly intensity: number;
    readonly transitionMs: number;
  }) => void;
  readonly onMapTilesChanged?: (mapId: string) => void;
}

export interface PluginFieldExecutionSummary {
  readonly appliedTiles: number;
  readonly playedFx: number;
  readonly weatherChanges: number;
}

/**
 * Host-validated executor for declarative `ctx.field.*` actions.
 * Never mutates authored `project.maps`; writes overlay tile changes exclusively to `session.mapOverrides`
 * (and optional runtime map copy) within safe map bounds `[0, width) x [0, height)`.
 */
export function applyPluginFieldActionsToSession(
  project: Project,
  session: PlaySession,
  map: GameMap | undefined,
  actions: readonly PluginFieldAction[],
  hooks: PluginFieldExecutionHooks = {},
): PluginFieldExecutionSummary {
  let appliedTiles = 0;
  let playedFx = 0;
  let weatherChanges = 0;
  let tilesDirty = false;
  const capped = actions.slice(0, PLUGIN_LIMITS.maxQueuedFieldActions);
  const validAnimIds = new Set(project.database.battleAnimations.map((entry) => entry.id));

  for (const action of capped) {
    switch (action.kind) {
      case "setOverlayTile": {
        if (!map) break;
        const x = Math.trunc(action.x);
        const y = Math.trunc(action.y);
        const tileId = Math.trunc(action.tileId);
        if (!Number.isFinite(action.x) || !Number.isFinite(action.y) || !Number.isFinite(action.tileId)) break;
        if (x < 0 || y < 0 || x >= map.width || y >= map.height) break;
        if (tileId < -1 || tileId > 65_535) break;
        const index = y * map.width + x;
        const layer = action.layer === "upper" ? "upper2" : "lower2";
        setMapTileOverride(session, map.id, layer, index, tileId);
        tilesDirty = true;
        appliedTiles += 1;
        break;
      }
      case "setWeather": {
        if (!isWeatherKind(action.weather)) break;
        const target = normalizeWeatherParams({ kind: action.weather, intensity: action.intensity });
        const transitionMs = Math.max(0, Math.min(10_000, Math.round(Number.isFinite(action.transitionMs) ? action.transitionMs : 0)));
        ensureM2Runtime(session).screen.weather = weatherToRuntimeString(target);
        hooks.onWeather?.({
          kind: "setWeather",
          weather: target.kind,
          intensity: target.intensity,
          transitionMs,
        });
        weatherChanges += 1;
        break;
      }
      case "playFx": {
        const animationId = typeof action.animationId === "string" ? action.animationId.trim() : "";
        if (!animationId) break;
        if (!validAnimIds.has(animationId) && !parseFieldFxId(animationId)) break;
        if (!Number.isFinite(action.x) || !Number.isFinite(action.y)) break;
        const x = Math.trunc(action.x);
        const y = Math.trunc(action.y);
        if (map && (x < 0 || y < 0 || x >= map.width || y >= map.height)) break;
        hooks.onPlayFx?.({ animationId, x, y });
        playedFx += 1;
        break;
      }
    }
  }

  if (tilesDirty && map) {
    // Only apply directly onto `map` if caller passed a runtime map copy (never mutate authored `project.maps[id]`).
    if (project.maps[map.id] !== map) {
      applyRuntimeMapOverrides(map, session);
    }
    hooks.onMapTilesChanged?.(map.id);
  }

  return { appliedTiles, playedFx, weatherChanges };
}

export interface PluginHostOptions {
  readonly storage?: Storage | null;
  readonly onWarning?: (pluginId: string, pluginName: string, message: string) => void;
  /** Optional interpreter context supplier when calling awaitable/state game.* methods outside a command. */
  readonly getHostContext?: () => HostContext | undefined;
  /** Optional live battle bridge for executing `ctx.battle.*` actions and querying battler snapshots. */
  readonly battleBridge?: BattlePluginBridge;
  /** Optional live field presentation bridge for executing `ctx.field.*` actions. */
  readonly fieldBridge?: PluginFieldBridge;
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
  const battleOp = host.battleOp;
  const fieldOp = host.fieldOp;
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

  const battle = Object.freeze({
    consumeMp: (side, id, amount) => { unwrap(battleOp("consumeMp", encode([side, id, amount]))); },
    changeMp: (side, id, delta) => { unwrap(battleOp("changeMp", encode([side, id, delta]))); },
    applyState: (side, id, stateId) => { unwrap(battleOp("applyState", encode([side, id, stateId]))); },
    removeState: (side, id, stateId) => { unwrap(battleOp("removeState", encode([side, id, stateId]))); },
    log: (message) => { unwrap(battleOp("log", encode([message]))); },
    playFx: (animationId, targetSide, targetId) => { unwrap(battleOp("playFx", encode([animationId, targetSide, targetId]))); },
    getBattler: (side, id) => unwrap(battleOp("getBattler", encode([side, id]))),
    listBattlers: (side) => unwrap(battleOp("listBattlers", encode([side]))),
  });

  const field = Object.freeze({
    playFx: (animationId, x, y) => { unwrap(fieldOp("playFx", encode([animationId, x, y]))); },
    setOverlayTile: (x, y, tileId, layer) => { unwrap(fieldOp("setOverlayTile", encode([x, y, tileId, layer]))); },
    setWeather: (weather, intensity, transitionMs) => { unwrap(fieldOp("setWeather", encode([weather, intensity, transitionMs]))); },
  });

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
    battle,
    field,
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
  private battleBridge: BattlePluginBridge | undefined;
  private fieldBridge: PluginFieldBridge | undefined;
  private queuedCommands: Command[] = [];
  private queuedBattleActions: PluginBattleAction[] = [];
  private queuedFieldActions: PluginFieldAction[] = [];
  private disposed = false;

  constructor(
    private readonly project: Project,
    private readonly session: PlaySession,
    private readonly options: PluginHostOptions = {},
    wasmModule?: QuickJSWASMModule,
  ) {
    this.battleBridge = options.battleBridge;
    this.fieldBridge = options.fieldBridge;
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

    const battleOpFn = vm.newFunction("battleOp", (opH, argsH) => {
      if (!inst.permissions.has("runtime:battle")) {
        throw new Error(`Permission denied: plugin "${inst.plugin.id}" needs "runtime:battle".`);
      }
      const op = vm.getString(opH);
      const rawArgs = JSON.parse(vm.getString(argsH)) as unknown;
      const args = Array.isArray(rawArgs) ? rawArgs : [];
      const result = this.handleBattleOp(op, args);
      return vm.newString(JSON.stringify({ v: result }));
    });

    const fieldOpFn = vm.newFunction("fieldOp", (opH, argsH) => {
      if (!inst.permissions.has("runtime:state")) {
        throw new Error(`Permission denied: plugin "${inst.plugin.id}" needs "runtime:state" for ctx.field.*.`);
      }
      const op = vm.getString(opH);
      const rawArgs = JSON.parse(vm.getString(argsH)) as unknown;
      const args = Array.isArray(rawArgs) ? rawArgs : [];
      const result = this.handleFieldOp(op, args);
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
    vm.setProp(hostObj, "battleOp", battleOpFn);
    vm.setProp(hostObj, "fieldOp", fieldOpFn);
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
    battleOpFn.dispose();
    fieldOpFn.dispose();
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

  private parseBattleSide(raw: unknown, label: string): PluginBattleSide {
    if (raw === "actor" || raw === "enemy") return raw;
    throw new TypeError(`${label}: side must be "actor" or "enemy".`);
  }

  private parseNonEmptyString(raw: unknown, label: string, maxChars: number): string {
    if (typeof raw !== "string") throw new TypeError(`${label}: must be a string.`);
    const trimmed = raw.trim();
    if (!trimmed) throw new RangeError(`${label}: must be non-empty.`);
    return trimmed.slice(0, maxChars);
  }

  private pushBattleAction(action: PluginBattleAction): void {
    if (this.queuedBattleActions.length >= PLUGIN_LIMITS.maxQueuedBattleActions) {
      throw new RangeError(`Battle action queue limit (${PLUGIN_LIMITS.maxQueuedBattleActions}) exceeded.`);
    }
    this.queuedBattleActions.push(action);
  }

  private pushFieldAction(action: PluginFieldAction): void {
    if (this.queuedFieldActions.length >= PLUGIN_LIMITS.maxQueuedFieldActions) {
      throw new RangeError(`Field action queue limit (${PLUGIN_LIMITS.maxQueuedFieldActions}) exceeded.`);
    }
    this.queuedFieldActions.push(action);
  }

  private handleBattleOp(op: string, args: readonly unknown[]): unknown {
    switch (op) {
      case "consumeMp": {
        const side = this.parseBattleSide(args[0], "ctx.battle.consumeMp");
        const id = this.parseNonEmptyString(args[1], "ctx.battle.consumeMp.id", 120);
        const amount = Number(args[2]);
        if (!Number.isFinite(amount) || amount < 0) {
          throw new RangeError("ctx.battle.consumeMp: amount must be a finite non-negative number.");
        }
        const delta = -Math.trunc(amount);
        if (delta !== 0) this.pushBattleAction({ kind: "changeMp", side, id, delta });
        return undefined;
      }
      case "changeMp": {
        const side = this.parseBattleSide(args[0], "ctx.battle.changeMp");
        const id = this.parseNonEmptyString(args[1], "ctx.battle.changeMp.id", 120);
        const delta = Number(args[2]);
        if (!Number.isFinite(delta)) {
          throw new RangeError("ctx.battle.changeMp: delta must be a finite number.");
        }
        const trunc = Math.trunc(delta);
        if (trunc !== 0) this.pushBattleAction({ kind: "changeMp", side, id, delta: trunc });
        return undefined;
      }
      case "applyState": {
        const side = this.parseBattleSide(args[0], "ctx.battle.applyState");
        const id = this.parseNonEmptyString(args[1], "ctx.battle.applyState.id", 120);
        const stateId = this.parseNonEmptyString(args[2], "ctx.battle.applyState.stateId", 120);
        this.pushBattleAction({ kind: "applyState", side, id, stateId });
        return undefined;
      }
      case "removeState": {
        const side = this.parseBattleSide(args[0], "ctx.battle.removeState");
        const id = this.parseNonEmptyString(args[1], "ctx.battle.removeState.id", 120);
        const stateId = this.parseNonEmptyString(args[2], "ctx.battle.removeState.stateId", 120);
        this.pushBattleAction({ kind: "removeState", side, id, stateId });
        return undefined;
      }
      case "log": {
        const message = this.parseNonEmptyString(args[0], "ctx.battle.log", PLUGIN_LIMITS.maxBattleLogChars);
        this.pushBattleAction({ kind: "log", message });
        return undefined;
      }
      case "playFx": {
        const animationId = this.parseNonEmptyString(args[0], "ctx.battle.playFx.animationId", 120);
        const targetSide = this.parseBattleSide(args[1], "ctx.battle.playFx");
        const targetId = this.parseNonEmptyString(args[2], "ctx.battle.playFx.targetId", 120);
        this.pushBattleAction({ kind: "playFx", animationId, targetSide, targetId });
        return undefined;
      }
      case "getBattler": {
        const side = this.parseBattleSide(args[0], "ctx.battle.getBattler");
        const id = this.parseNonEmptyString(args[1], "ctx.battle.getBattler.id", 120);
        return this.battleBridge?.getBattler(side, id);
      }
      case "listBattlers": {
        const rawSide = args[0];
        const side = rawSide === null || rawSide === undefined ? undefined : this.parseBattleSide(rawSide, "ctx.battle.listBattlers");
        return this.battleBridge ? [...this.battleBridge.listBattlers(side)] : [];
      }
      default:
        throw new Error(`Unknown ctx.battle operation: ${op}`);
    }
  }

  private handleFieldOp(op: string, args: readonly unknown[]): unknown {
    switch (op) {
      case "playFx": {
        const animationId = this.parseNonEmptyString(args[0], "ctx.field.playFx.animationId", 120);
        const x = Number(args[1]);
        const y = Number(args[2]);
        if (!Number.isFinite(x) || !Number.isFinite(y)) {
          throw new RangeError("ctx.field.playFx: x and y must be finite numbers.");
        }
        this.pushFieldAction({ kind: "playFx", animationId, x: Math.trunc(x), y: Math.trunc(y) });
        return undefined;
      }
      case "setOverlayTile": {
        const x = Number(args[0]);
        const y = Number(args[1]);
        const tileId = Number(args[2]);
        if (!Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(tileId)) {
          throw new RangeError("ctx.field.setOverlayTile: x, y, and tileId must be finite numbers.");
        }
        const truncTile = Math.trunc(tileId);
        if (truncTile < -1 || truncTile > 65_535) {
          throw new RangeError("ctx.field.setOverlayTile: tileId must be in [-1, 65535].");
        }
        const rawLayer = args[3];
        let layer: PluginFieldOverlayLayer = "lower";
        if (rawLayer !== null && rawLayer !== undefined) {
          if (rawLayer !== "lower" && rawLayer !== "upper") {
            throw new TypeError('ctx.field.setOverlayTile: layer must be "lower" or "upper".');
          }
          layer = rawLayer;
        }
        this.pushFieldAction({
          kind: "setOverlayTile",
          x: Math.trunc(x),
          y: Math.trunc(y),
          tileId: truncTile,
          layer,
        });
        return undefined;
      }
      case "setWeather": {
        const weather = args[0];
        if (!isWeatherKind(weather)) {
          throw new TypeError("ctx.field.setWeather: weather must be a valid WeatherKind.");
        }
        const rawIntensity = args[1];
        const intensity = rawIntensity === null || rawIntensity === undefined ? 0.5 : Number(rawIntensity);
        if (!Number.isFinite(intensity)) {
          throw new RangeError("ctx.field.setWeather: intensity must be a finite number.");
        }
        const rawTransition = args[2];
        const transitionMs = rawTransition === null || rawTransition === undefined ? 0 : Number(rawTransition);
        if (!Number.isFinite(transitionMs)) {
          throw new RangeError("ctx.field.setWeather: transitionMs must be a finite number.");
        }
        this.pushFieldAction({
          kind: "setWeather",
          weather,
          intensity: Math.max(0, Math.min(1, intensity)),
          transitionMs: Math.max(0, Math.min(10_000, Math.round(transitionMs))),
        });
        return undefined;
      }
      default:
        throw new Error(`Unknown ctx.field operation: ${op}`);
    }
  }

  private flushBattleActions(): void {
    if (!this.battleBridge || this.queuedBattleActions.length === 0) return;
    const batch = this.queuedBattleActions.splice(0);
    this.battleBridge.executeActions(batch);
  }

  private flushFieldActions(): void {
    if (!this.fieldBridge || this.queuedFieldActions.length === 0) return;
    const batch = this.queuedFieldActions.splice(0);
    this.fieldBridge.executeActions(batch);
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
    const battleQueueStart = this.queuedBattleActions.length;
    const fieldQueueStart = this.queuedFieldActions.length;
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
        this.queuedBattleActions.length = battleQueueStart;
        this.queuedFieldActions.length = fieldQueueStart;
        const msg = this.formatError(vm, res.error, inst.timedOut);
        res.error.dispose();
        this.recordFailure(inst, `${hookName}: ${msg}`);
        return { has: false };
      }
      const rawText = vm.getString(res.value);
      res.value.dispose();
      const jobs = inst.rt.executePendingJobs();
      if (jobs.error) {
        this.queuedBattleActions.length = battleQueueStart;
        this.queuedFieldActions.length = fieldQueueStart;
        const msg = this.formatError(vm, jobs.error, inst.timedOut);
        jobs.error.dispose();
        this.recordFailure(inst, `${hookName} async: ${msg}`);
        return { has: false };
      }
      inst.failures = 0;
      const parsed = JSON.parse(rawText) as { has: boolean; value?: unknown };
      this.flushBattleActions();
      this.flushFieldActions();
      return parsed;
    } catch (error) {
      this.queuedBattleActions.length = battleQueueStart;
      this.queuedFieldActions.length = fieldQueueStart;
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
    const battleQueueStart = this.queuedBattleActions.length;
    const fieldQueueStart = this.queuedFieldActions.length;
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
        this.queuedBattleActions.length = battleQueueStart;
        this.queuedFieldActions.length = fieldQueueStart;
        const msg = this.formatError(vm, res.error, inst.timedOut);
        res.error.dispose();
        this.recordFailure(inst, `command:${commandId}: ${msg}`);
        return { ok: false, queuedCommands: [], error: msg };
      }
      const retHandle = res.value;
      const jobs = inst.rt.executePendingJobs();
      if (jobs.error) {
        retHandle.dispose();
        this.queuedBattleActions.length = battleQueueStart;
        this.queuedFieldActions.length = fieldQueueStart;
        const msg = this.formatError(vm, jobs.error, inst.timedOut);
        jobs.error.dispose();
        this.recordFailure(inst, `command:${commandId}: ${msg}`);
        return { ok: false, queuedCommands: [], error: msg };
      }
      const promiseState = vm.getPromiseState(retHandle);
      retHandle.dispose();
      if (promiseState.type === "rejected") {
        this.queuedBattleActions.length = battleQueueStart;
        this.queuedFieldActions.length = fieldQueueStart;
        const msg = this.formatError(vm, promiseState.error, inst.timedOut);
        promiseState.error.dispose();
        this.recordFailure(inst, `command:${commandId}: ${msg}`);
        return { ok: false, queuedCommands: [], error: msg };
      }
      if (promiseState.type === "fulfilled" && !promiseState.notAPromise && promiseState.value.alive) {
        promiseState.value.dispose();
      }
      inst.failures = 0;
      this.flushBattleActions();
      this.flushFieldActions();
      return { ok: true, queuedCommands: [...this.queuedCommands] };
    } catch (error) {
      this.queuedBattleActions.length = battleQueueStart;
      this.queuedFieldActions.length = fieldQueueStart;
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

  get hasInputPlugins(): boolean {
    return this.instances.some(
      (inst) => !inst.isolated && Boolean(inst.vm) && inst.permissions.has("runtime:input") && inst.hooks.has("onActionInput"),
    );
  }

  setBattleBridge(bridge: BattlePluginBridge | undefined): void {
    this.battleBridge = bridge;
    if (!bridge) this.queuedBattleActions.length = 0;
  }

  withBattleBridge<T>(bridge: BattlePluginBridge | undefined, fn: () => T): T {
    const prev = this.battleBridge;
    this.battleBridge = bridge;
    try {
      return fn();
    } finally {
      this.battleBridge = prev;
    }
  }

  setFieldBridge(bridge: PluginFieldBridge | undefined): void {
    this.fieldBridge = bridge;
  }

  /** Drains any queued battle actions not yet flushed to a live BattlePluginBridge. */
  drainBattleActions(): PluginBattleAction[] {
    return this.queuedBattleActions.splice(0);
  }

  /** Drains any queued field actions not yet flushed to a live PluginFieldBridge. */
  drainFieldActions(): PluginFieldAction[] {
    return this.queuedFieldActions.splice(0);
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
    const battleQueueStart = this.queuedBattleActions.length;
    const fieldQueueStart = this.queuedFieldActions.length;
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
      this.queuedBattleActions.length = battleQueueStart;
      this.queuedFieldActions.length = fieldQueueStart;
      this.recordFailure(inst, failureMsg);
    } else {
      this.flushBattleActions();
      this.flushFieldActions();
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
    this.battleBridge = undefined;
    this.fieldBridge = undefined;
    this.queuedBattleActions.length = 0;
    this.queuedFieldActions.length = 0;
    for (const inst of this.instances) {
      this.disposeInstance(inst);
    }
    this.instances.length = 0;
    this.byId.clear();
  }
}
