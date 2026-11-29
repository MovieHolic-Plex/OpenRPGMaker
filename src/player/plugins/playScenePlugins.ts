// player/plugins/playScenePlugins.ts — Connects PluginHost + PluginHudOverlay to PlayScene lifecycle (Phase 1–2).
import { store } from "@/project/store";
import type { PlaySession } from "@/project/session";
import { scriptEngineModule } from "@/player/script/engine";
import { PluginHost, registerSessionPluginHost, unregisterSessionPluginHost } from "./pluginHost";
import { PluginHudOverlay } from "./uiRenderer";

export interface PluginSceneLike {
  readonly session: PlaySession;
  readonly map: { readonly id: string };
  readonly dashing?: boolean;
  readonly tileX: number;
  readonly tileY: number;
  readonly game: { readonly canvas?: HTMLCanvasElement };
  readonly events: { once(event: string, fn: () => void): unknown };
}

interface ScenePluginBinding {
  host: PluginHost;
  overlay?: PluginHudOverlay;
  stage?: HTMLElement | null;
  lastMapId: string;
  lastX: number;
  lastY: number;
  lastStepCount: number;
  session: PlaySession;
}

const sceneBindings = new WeakMap<object, ScenePluginBinding>();

function resolveUploadedUrl(resourceId: string): string | undefined {
  const project = store.getCurrent();
  const asset = project.assets.uploaded[resourceId];
  return asset?.dataUrl;
}

let cachedUploadedRef: Record<string, unknown> | null = null;
let cachedUploadedCount = -1;
let cachedAllowedIds: ReadonlySet<string> = new Set();

function allowedResourceIds(): ReadonlySet<string> {
  const uploaded = store.getCurrent().assets.uploaded;
  const keys = Object.keys(uploaded);
  if (uploaded === cachedUploadedRef && keys.length === cachedUploadedCount) {
    return cachedAllowedIds;
  }
  cachedUploadedRef = uploaded;
  cachedUploadedCount = keys.length;
  cachedAllowedIds = new Set(keys);
  return cachedAllowedIds;
}

function readStageHudState(stage: HTMLElement | null | undefined): { readonly hidden: boolean; readonly inBattle: boolean } {
  if (!stage) return { hidden: false, inBattle: false };
  const hidden =
    stage.classList.contains("cutscene-hud-hidden") ||
    Boolean(stage.querySelector(':scope > [data-testid="main-menu"], :scope > .dialogue-overlay:not(:empty)'));
  const inBattle = Boolean(stage.querySelector('[data-testid="battle-scene"]'));
  return { hidden, inBattle };
}

function createBinding(scene: PluginSceneLike, isLoadedSession: boolean): ScenePluginBinding | undefined {
  const project = store.getCurrent();
  const enabledPlugins = (project.plugins ?? []).filter((p) => p.enabled && p.compiled.trim().length > 0);
  if (enabledPlugins.length === 0) return undefined;
  const mod = scriptEngineModule();
  if (!mod) return undefined;

  const canvasParent = scene.game?.canvas?.parentElement;
  const stage = (canvasParent?.closest?.(".play-stage") as HTMLElement | null) ?? canvasParent ?? null;
  const parent = (canvasParent?.closest?.(".play-viewport") as HTMLElement | null) ?? canvasParent;
  let overlay: PluginHudOverlay | undefined;

  const host = new PluginHost(
    project,
    scene.session,
    {
      onWarning: (_id, name, message) => {
        overlay?.showWarningToast(name, message);
      },
    },
    mod,
  );
  registerSessionPluginHost(scene.session, host);

  if (parent) {
    overlay = new PluginHudOverlay(parent, {
      project,
      onAction: (pluginId, actionId, payload) => {
        host.dispatchUiAction(pluginId, actionId, payload);
        const state = readStageHudState(stage);
        overlay?.setVisible(!state.hidden);
        if (!state.hidden) overlay?.update(host.collectHud(allowedResourceIds(), { inBattle: state.inBattle }));
      },
      resolveResourceUrl: resolveUploadedUrl,
    });
  }

  host.dispatchHook(isLoadedSession ? "onLoad" : "onNewGame");
  host.dispatchHook("onMapEnter", { mapId: scene.map.id, x: scene.tileX, y: scene.tileY });
  const initial = readStageHudState(stage);
  overlay?.setVisible(!initial.hidden);
  overlay?.setInBattle(initial.inBattle);
  if (!initial.hidden && host.hasHudPlugins) {
    overlay?.update(host.collectHud(allowedResourceIds(), { inBattle: initial.inBattle }));
  }

  const binding: ScenePluginBinding = {
    host,
    overlay,
    stage,
    lastMapId: scene.map.id,
    lastX: scene.tileX,
    lastY: scene.tileY,
    lastStepCount: scene.session.stepCount ?? 0,
    session: scene.session,
  };
  sceneBindings.set(scene, binding);
  return binding;
}

export function disposeScenePlugins(scene: object): void {
  const binding = sceneBindings.get(scene);
  if (!binding) return;
  sceneBindings.delete(scene);
  unregisterSessionPluginHost(binding.session);
  binding.overlay?.dispose();
  binding.host.dispose();
}

export function initScenePlugins(scene: PluginSceneLike, isLoadedSession: boolean): void {
  disposeScenePlugins(scene);
  createBinding(scene, isLoadedSession);
  const cleanup = (): void => disposeScenePlugins(scene);
  scene.events.once("shutdown", cleanup);
  scene.events.once("destroy", cleanup);
}

export function rebindScenePlugins(scene: PluginSceneLike): void {
  disposeScenePlugins(scene);
  createBinding(scene, true);
}

export function updateScenePlugins(scene: PluginSceneLike, deltaMs: number): void {
  const binding = sceneBindings.get(scene);
  if (!binding) return;
  const { host, overlay } = binding;

  if (scene.map.id !== binding.lastMapId) {
    host.dispatchHook("onMapLeave", { mapId: binding.lastMapId });
    binding.lastMapId = scene.map.id;
    binding.lastX = scene.tileX;
    binding.lastY = scene.tileY;
    host.dispatchHook("onMapEnter", { mapId: scene.map.id, x: scene.tileX, y: scene.tileY });
  } else if (
    scene.tileX !== binding.lastX ||
    scene.tileY !== binding.lastY ||
    (scene.session.stepCount ?? 0) !== binding.lastStepCount
  ) {
    binding.lastX = scene.tileX;
    binding.lastY = scene.tileY;
    binding.lastStepCount = scene.session.stepCount ?? 0;
    host.dispatchHook("onStep", {
      mapId: scene.map.id,
      x: scene.tileX,
      y: scene.tileY,
      running: scene.dashing === true,
    });
  }

  host.tick(deltaMs, scene.map.id);
  if (!overlay || !host.hasHudPlugins) return;
  const hudState = readStageHudState(binding.stage);
  overlay.setVisible(!hudState.hidden);
  overlay.setInBattle(hudState.inBattle);
  if (!hudState.hidden) {
    overlay.update(host.collectHud(allowedResourceIds(), { inBattle: hudState.inBattle }));
  }
}
