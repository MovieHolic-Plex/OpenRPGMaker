// project/plugins/types.ts — OPRN Plugin v1 (Phase 1–4) data shapes, permissions & security quotas.
// Pure project layer: zero editor/player/DOM imports (safe for player bundle, store server, AI worker).
// Spec: openwiki/plugins.md.

import type { WeatherKind } from "@/project/types/events";

export const PLUGIN_API_VERSION = 1 as const;

export const PLUGIN_ID_PATTERN = /^[a-z][a-z0-9-]{1,47}$/u;
export const PLUGIN_VERSION_PATTERN = /^\d+\.\d+\.\d+(?:-[a-z0-9.-]+)?$/u;
export const PLUGIN_KEY_PATTERN = /^[a-zA-Z_][a-zA-Z0-9_-]{0,47}$/u;

export const PLUGIN_PERMISSIONS = [
  "runtime:state",
  "runtime:battle",
  "runtime:hud",
  "runtime:menu",
  "runtime:globalMeta",
  "runtime:input",
  "editor:read",
  "editor:writeMap",
  "editor:writeDb",
  "editor:writeEvents",
  "editor:lint",
  "editor:filePicker",
  "editor:aiTools",
] as const;

export type PluginPermission = (typeof PLUGIN_PERMISSIONS)[number];

export const PLUGIN_PERMISSION_META: Readonly<
  Record<PluginPermission, { readonly labelKo: string; readonly scope: "runtime" | "editor"; readonly risk: "low" | "medium" | "high" }>
> = {
  "runtime:state": { labelKo: "게임 상태 읽기/쓰기", scope: "runtime", risk: "low" },
  "runtime:battle": { labelKo: "전투·데미지 훅", scope: "runtime", risk: "low" },
  "runtime:hud": { labelKo: "HUD·오버레이 표시", scope: "runtime", risk: "low" },
  "runtime:menu": { labelKo: "메뉴 탭 추가", scope: "runtime", risk: "low" },
  "runtime:globalMeta": { labelKo: "회차 전역 저장(뉴게임+)", scope: "runtime", risk: "medium" },
  "runtime:input": { labelKo: "키 입력 훅(QTE)", scope: "runtime", risk: "low" },
  "editor:read": { labelKo: "프로젝트 읽기", scope: "editor", risk: "low" },
  "editor:writeMap": { labelKo: "맵 타일 편집", scope: "editor", risk: "medium" },
  "editor:writeDb": { labelKo: "데이터베이스·플러그인 데이터 편집", scope: "editor", risk: "medium" },
  "editor:writeEvents": { labelKo: "이벤트·대사 편집", scope: "editor", risk: "medium" },
  "editor:lint": { labelKo: "프로젝트 검사 경고 추가", scope: "editor", risk: "low" },
  "editor:filePicker": { labelKo: "사용자 선택 파일 읽기/저장", scope: "editor", risk: "high" },
  "editor:aiTools": { labelKo: "AI 조수 도구 노출", scope: "editor", risk: "medium" },
};

export const PLUGIN_HOOK_NAMES = [
  "onNewGame",
  "onLoad",
  "onBeforeSave",
  "onEnding",
  "onMapEnter",
  "onMapLeave",
  "onStep",
  "onTick",
  "onMoveSpeed",
  "onActionInput",
  "onSwitchChange",
  "onItemChange",
  "onShopPrice",
  "onBattleStart",
  "onTurnStart",
  "onModifyDamage",
  "onBattleEnd",
  "onHud",
  "onMenuTab",
  "onUiAction",
] as const;

export type PluginHookName = (typeof PLUGIN_HOOK_NAMES)[number];

export const PLUGIN_PARAM_TYPES = [
  "number",
  "string",
  "boolean",
  "select",
  "switch",
  "variable",
  "item",
  "actor",
  "skill",
  "map",
  "resource",
  "color",
] as const;

export type PluginParamType = (typeof PLUGIN_PARAM_TYPES)[number];

export interface PluginParamOption {
  readonly value: string;
  readonly label: string;
}

export interface PluginParamDef {
  readonly type: PluginParamType;
  readonly label: string;
  readonly description?: string;
  readonly default?: string | number | boolean;
  readonly min?: number;
  readonly max?: number;
  readonly step?: number;
  readonly options?: readonly PluginParamOption[];
  readonly required?: boolean;
}

export type PluginParamSchema = Readonly<Record<string, PluginParamDef>>;
export type PluginParamValues = Record<string, string | number | boolean>;

export interface PluginCommandDef {
  readonly id: string;
  readonly label: string;
  readonly description?: string;
  readonly args?: PluginParamSchema;
}

export interface PluginMenuTabDef {
  readonly id: string;
  readonly label: string;
  readonly icon?: string;
}

export interface PluginEditorActionDef {
  readonly id: string;
  readonly label: string;
  readonly description?: string;
  readonly args?: PluginParamSchema;
}

export interface PluginEditorTabDef {
  readonly id: string;
  readonly label: string;
  readonly description?: string;
}

export interface PluginEditorAiToolDef {
  readonly name: string;
  readonly description: string;
  readonly mode: "read" | "write";
  readonly args?: PluginParamSchema;
}

export interface PluginEditorManifest {
  readonly actions?: readonly PluginEditorActionDef[];
  readonly tabs?: readonly PluginEditorTabDef[];
  readonly hasLint?: boolean;
  readonly aiTools?: readonly PluginEditorAiToolDef[];
}

export interface PluginManifest {
  readonly id: string;
  readonly name: string;
  readonly version: string;
  readonly author?: string;
  readonly description?: string;
  readonly apiVersion: number;
  readonly permissions: readonly PluginPermission[];
  readonly params?: PluginParamSchema;
  readonly commands?: readonly PluginCommandDef[];
  readonly hooks?: readonly PluginHookName[];
  readonly menuTabs?: readonly PluginMenuTabDef[];
  readonly editor?: PluginEditorManifest;
  readonly bundledAssetIds?: readonly string[];
}

export interface PluginOrigin {
  readonly source: "local" | "store" | "template" | "assistant";
  readonly slug?: string;
  readonly version?: string;
  readonly license?: string;
  readonly author?: string;
  readonly installedAt?: string;
}

/** Persisted inside `Project.plugins[]`. */
export interface ProjectPlugin {
  id: string;
  enabled: boolean;
  order: number;
  source: string;
  compiled: string;
  sourceHash: string;
  apiVersion: number;
  manifest: PluginManifest;
  params: PluginParamValues;
  origin?: PluginOrigin;
  /** Maps original authored bundled asset IDs to store-prefixed installed project asset IDs. */
  bundledAssetMap?: Readonly<Record<string, string>>;
}

export type PluginJsonPrimitive = string | number | boolean | null;
export type PluginJsonValue = PluginJsonPrimitive | readonly PluginJsonValue[] | { readonly [key: string]: PluginJsonValue };
export type PluginJsonObject = Record<string, PluginJsonValue>;

/** Persisted in `PlaySession.pluginState` (per save slot). */
export type PluginStateMap = Record<string, PluginJsonObject>;

/** Persisted in `Project.pluginData` (authored by Phase 4 editor tabs/actions, readable at runtime). */
export type PluginDataMap = Record<string, PluginJsonObject>;

/** Persisted in cross-save per-game storage (`globalMetaState`). */
export type GlobalPluginMetaMap = Record<string, PluginJsonObject>;

export interface PluginLintIssue {
  readonly pluginId: string;
  readonly code: string;
  readonly severity: "error" | "warning" | "info";
  readonly message: string;
  readonly targetId?: string;
}

export type PluginBattleSide = "actor" | "enemy";

export interface PluginBattleBattlerSnapshot {
  readonly id: string;
  readonly recordId: string;
  readonly side: PluginBattleSide;
  readonly name: string;
  readonly hp: number;
  readonly maxHp: number;
  readonly mp: number;
  readonly maxMp: number;
  readonly alive: boolean;
  readonly states: readonly string[];
}

/** Declarative battle commands queued by `ctx.battle.*` inside sandboxed plugins (requires `"runtime:battle"`). */
export type PluginBattleAction =
  | { readonly kind: "changeMp"; readonly side: PluginBattleSide; readonly id: string; readonly delta: number }
  | { readonly kind: "applyState"; readonly side: PluginBattleSide; readonly id: string; readonly stateId: string }
  | { readonly kind: "removeState"; readonly side: PluginBattleSide; readonly id: string; readonly stateId: string }
  | { readonly kind: "log"; readonly message: string }
  | { readonly kind: "playFx"; readonly animationId: string; readonly targetSide: PluginBattleSide; readonly targetId: string };

export type PluginFieldOverlayLayer = "lower" | "upper";

/** Declarative field presentation commands queued by `ctx.field.*` inside sandboxed plugins (requires `"runtime:state"`). */
export type PluginFieldAction =
  | { readonly kind: "playFx"; readonly animationId: string; readonly x: number; readonly y: number }
  | { readonly kind: "setOverlayTile"; readonly x: number; readonly y: number; readonly tileId: number; readonly layer: PluginFieldOverlayLayer }
  | { readonly kind: "setWeather"; readonly weather: WeatherKind; readonly intensity: number; readonly transitionMs: number };

/** Hard security and resource limits (Defense-in-Depth L1–L5). */
export const PLUGIN_LIMITS = {
  maxPluginsPerProject: 64,
  maxSourceChars: 128_000,
  maxCompiledChars: 384_000,
  maxNameChars: 60,
  maxAuthorChars: 60,
  maxDescriptionChars: 160,
  maxLabelChars: 40,
  maxParamsPerPlugin: 48,
  maxCommandsPerPlugin: 32,
  maxCommandArgs: 16,
  maxEditorActions: 16,
  maxEditorTabs: 8,
  maxEditorAiTools: 8,
  maxMenuTabs: 4,
  runtimeHeapBytes: 8 * 1024 * 1024,
  editorHeapBytes: 16 * 1024 * 1024,
  stackBytes: 512 * 1024,
  fieldHookCpuMs: 16,
  battleHookCpuMs: 100,
  commandCpuMs: 500,
  editorActionCpuMs: 2000,
  tickMinIntervalMs: 100, // max 10 Hz
  circuitBreakerThreshold: 3,
  maxStateBytesPerPlugin: 256 * 1024,
  maxGlobalMetaBytesPerPlugin: 64 * 1024,
  maxPluginDataBytesPerPlugin: 2 * 1024 * 1024,
  maxJsonDepth: 16,
  maxUiNodes: 200,
  maxUiDepth: 10,
  maxUiTextChars: 500,
  maxFilePickerBytes: 5 * 1024 * 1024,
  maxQueuedBattleActions: 64,
  maxQueuedFieldActions: 128,
  maxBattleLogChars: 240,
  minMoveSpeedMultiplier: 0.25,
  maxMoveSpeedMultiplier: 3.0,
} as const;
