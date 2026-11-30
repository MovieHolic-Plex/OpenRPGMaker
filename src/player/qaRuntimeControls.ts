// player/qaRuntimeControls.ts
// 에디터 테스트 실행 전용 라이브 QA 제어 상태(배속·벽통과·무적·조우 OFF·충돌 오버레이·즉시 세이브스테이트·부팅 계측).
// 일반 출하 플레이어(qaInstrumentation !== true)에서는 모든 판정이 항상 기본값(비활성)으로 떨어지며,
// 편집기·AI 모듈을 전혀 import 하지 않는다.

import type { SaveSnapshot } from "@/player/saveSlots";

export type QaSpeedMultiplier = 1 | 2 | 4;
export type QaSaveSlotIndex = 1 | 2 | 3 | 4;
export type QaBootKind = "cold" | "hot-reset" | "quick-load";

export type QaQuickSaveSlot = {
  readonly slot: QaSaveSlotIndex;
  readonly savedAt: string;
  readonly mapId: string;
  readonly mapName: string;
  readonly x: number;
  readonly y: number;
  readonly snapshot: SaveSnapshot;
};

export type QaQuickSaveMeta = Omit<QaQuickSaveSlot, "snapshot">;

export type QaControlPatch = {
  readonly speed?: QaSpeedMultiplier;
  readonly noclip?: boolean;
  readonly noEncounters?: boolean;
  readonly godMode?: boolean;
  readonly collisionOverlay?: boolean;
};

export type QaRuntimePublicState = {
  readonly speed: QaSpeedMultiplier;
  readonly noclip: boolean;
  readonly ctrlNoclipHeld: boolean;
  readonly noEncounters: boolean;
  readonly godMode: boolean;
  readonly collisionOverlay: boolean;
  readonly bootElapsedMs: number | null;
  readonly bootKind: QaBootKind | null;
  readonly saveSlots: Readonly<Partial<Record<QaSaveSlotIndex, QaQuickSaveMeta>>>;
};

export type QaDiagnosticReport = {
  readonly projectTitle: string;
  readonly mapId: string;
  readonly mapName: string;
  readonly x: number;
  readonly y: number;
  readonly bootElapsedMs: number | null;
  readonly bootKind: QaBootKind | null;
  readonly speed: QaSpeedMultiplier;
  readonly noclip: boolean;
  readonly godMode: boolean;
  readonly noEncounters: boolean;
  readonly collisionOverlay: boolean;
  readonly missingTextureCount: number;
  readonly safetyStopCount: number;
  readonly onSwitches: readonly string[];
  readonly nonZeroVariables: Readonly<Record<string, number>>;
  readonly recentEventLogCount: number;
  readonly recentEventLogTail: readonly unknown[];
};

/**
 * AI 에이전트(내장 QA 조수 · Playwright · MCP)와 사람 UI 가 공유하는 라이브 QA 제어 표면.
 * 일반 출하 빌드(qaInstrumentation !== true)에서는 window 에 설치되지 않는다.
 */
export type RuntimeQaWindowApi = {
  readonly getState: () => QaRuntimePublicState;
  readonly set: (patch: QaControlPatch) => QaRuntimePublicState;
  readonly saveSlot: (slot: QaSaveSlotIndex) => QaQuickSaveMeta | null;
  readonly loadSlot: (slot: QaSaveSlotIndex) => boolean;
  readonly hotReset: () => boolean;
  readonly startBattle: (troopId: string) => boolean;
  readonly runEvent: (eventId: string) => boolean;
  readonly collectReport: () => QaDiagnosticReport;
};

export type QaRuntimeState = {
  readonly speedMultiplier: QaSpeedMultiplier;
  readonly noclip: boolean;
  readonly ctrlNoclipHeld: boolean;
  readonly noEncounters: boolean;
  readonly godMode: boolean;
  readonly collisionOverlay: boolean;
  readonly bootElapsedMs: number | null;
  readonly bootKind: QaBootKind | null;
  readonly saveStates: Readonly<Partial<Record<QaSaveSlotIndex, QaQuickSaveSlot>>>;
};

const INITIAL_STATE: QaRuntimeState = {
  speedMultiplier: 1,
  noclip: false,
  ctrlNoclipHeld: false,
  noEncounters: false,
  godMode: false,
  collisionOverlay: false,
  bootElapsedMs: null,
  bootKind: null,
  saveStates: {},
};

let state: QaRuntimeState = { ...INITIAL_STATE, saveStates: {} };
const listeners = new Set<(next: QaRuntimeState) => void>();

function emit(): void {
  for (const listener of listeners) {
    try {
      listener(state);
    } catch (error) {
      console.error("[qa-controls] listener failed:", error);
    }
  }
}

export function getQaRuntimeState(): QaRuntimeState {
  return state;
}

export function subscribeQaRuntimeState(listener: (next: QaRuntimeState) => void): () => void {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
}

export function setQaSpeedMultiplier(speedMultiplier: QaSpeedMultiplier): void {
  if (state.speedMultiplier === speedMultiplier) return;
  state = { ...state, speedMultiplier };
  emit();
}

export function setQaNoclip(noclip: boolean): void {
  if (state.noclip === noclip) return;
  state = { ...state, noclip };
  emit();
}

export function setQaCtrlNoclipHeld(ctrlNoclipHeld: boolean): void {
  if (state.ctrlNoclipHeld === ctrlNoclipHeld) return;
  state = { ...state, ctrlNoclipHeld };
  emit();
}

export function setQaNoEncounters(noEncounters: boolean): void {
  if (state.noEncounters === noEncounters) return;
  state = { ...state, noEncounters };
  emit();
}

export function setQaGodMode(godMode: boolean): void {
  if (state.godMode === godMode) return;
  state = { ...state, godMode };
  emit();
}

export function setQaCollisionOverlay(collisionOverlay: boolean): void {
  if (state.collisionOverlay === collisionOverlay) return;
  state = { ...state, collisionOverlay };
  emit();
}

export function recordQaBootMetric(elapsedMs: number, bootKind: QaBootKind): void {
  state = { ...state, bootElapsedMs: Math.max(0, Math.round(elapsedMs)), bootKind };
  emit();
}

export function setQaQuickSaveSlot(entry: QaQuickSaveSlot): void {
  state = {
    ...state,
    saveStates: { ...state.saveStates, [entry.slot]: entry },
  };
  emit();
}

export function getQaQuickSaveSlot(slot: QaSaveSlotIndex): QaQuickSaveSlot | undefined {
  return state.saveStates[slot];
}

export function clearQaQuickSaveStates(): void {
  state = { ...state, saveStates: {} };
  emit();
}

/** 테스트 플레이 창을 닫을 때 일시적인 Ctrl 홀드만 초기화한다(사용자 토글·세이브스테이트는 세션 동안 유지). */
export function resetTransientQaControls(): void {
  if (!state.ctrlNoclipHeld) return;
  state = { ...state, ctrlNoclipHeld: false };
  emit();
}

export function resetAllQaRuntimeControls(): void {
  state = { ...INITIAL_STATE, saveStates: {} };
  emit();
}

/** Phaser scene 이 QA 계측 모드인지 판별. 일반 출하 플레이어는 항상 false. */
export function isSceneQaInstrumented(scene: { readonly game?: { readonly registry?: { get(key: string): unknown } } } | undefined): boolean {
  return scene?.game?.registry?.get("qaInstrumentation") === true;
}

export function qaSpeedForScene(scene: { readonly game?: { readonly registry?: { get(key: string): unknown } } } | undefined): QaSpeedMultiplier {
  return isSceneQaInstrumented(scene) ? state.speedMultiplier : 1;
}

export function qaNoclipForScene(scene: { readonly game?: { readonly registry?: { get(key: string): unknown } } } | undefined): boolean {
  return isSceneQaInstrumented(scene) && (state.noclip || state.ctrlNoclipHeld);
}

export function qaNoEncountersForScene(scene: { readonly game?: { readonly registry?: { get(key: string): unknown } } } | undefined): boolean {
  return isSceneQaInstrumented(scene) && state.noEncounters;
}

export function qaGodModeForScene(scene: { readonly game?: { readonly registry?: { get(key: string): unknown } } } | undefined): boolean {
  return isSceneQaInstrumented(scene) && state.godMode;
}

export function qaCollisionOverlayForScene(scene: { readonly game?: { readonly registry?: { get(key: string): unknown } } } | undefined): boolean {
  return isSceneQaInstrumented(scene) && state.collisionOverlay;
}

export function publicQaRuntimeState(): QaRuntimePublicState {
  const saveSlots: Partial<Record<QaSaveSlotIndex, QaQuickSaveMeta>> = {};
  for (const slot of [1, 2, 3, 4] as const) {
    const entry = state.saveStates[slot];
    if (!entry) continue;
    saveSlots[slot] = {
      slot: entry.slot,
      savedAt: entry.savedAt,
      mapId: entry.mapId,
      mapName: entry.mapName,
      x: entry.x,
      y: entry.y,
    };
  }
  return {
    speed: state.speedMultiplier,
    noclip: state.noclip,
    ctrlNoclipHeld: state.ctrlNoclipHeld,
    noEncounters: state.noEncounters,
    godMode: state.godMode,
    collisionOverlay: state.collisionOverlay,
    bootElapsedMs: state.bootElapsedMs,
    bootKind: state.bootKind,
    saveSlots,
  };
}

export function applyQaControlPatch(patch: QaControlPatch): QaRuntimePublicState {
  let changed = false;
  let next = state;
  if (patch.speed === 1 || patch.speed === 2 || patch.speed === 4) {
    if (next.speedMultiplier !== patch.speed) {
      next = { ...next, speedMultiplier: patch.speed };
      changed = true;
    }
  }
  if (typeof patch.noclip === "boolean" && next.noclip !== patch.noclip) {
    next = { ...next, noclip: patch.noclip };
    changed = true;
  }
  if (typeof patch.noEncounters === "boolean" && next.noEncounters !== patch.noEncounters) {
    next = { ...next, noEncounters: patch.noEncounters };
    changed = true;
  }
  if (typeof patch.godMode === "boolean" && next.godMode !== patch.godMode) {
    next = { ...next, godMode: patch.godMode };
    changed = true;
  }
  if (typeof patch.collisionOverlay === "boolean" && next.collisionOverlay !== patch.collisionOverlay) {
    next = { ...next, collisionOverlay: patch.collisionOverlay };
    changed = true;
  }
  if (changed) {
    state = next;
    emit();
  }
  return publicQaRuntimeState();
}

let hotResetHandler: (() => void) | null = null;

export function registerQaHotResetHandler(handler: () => void): () => void {
  hotResetHandler = handler;
  return () => {
    if (hotResetHandler === handler) hotResetHandler = null;
  };
}

export function invokeQaHotReset(): boolean {
  if (!hotResetHandler) return false;
  hotResetHandler();
  return true;
}
