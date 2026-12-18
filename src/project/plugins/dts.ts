// project/plugins/dts.ts — Generates `/plugin.d.ts` for TS5 in-editor/assistant type-checking of OPRN plugins.
// Pure project layer: extends `buildGameApiDts` with `definePlugin`, lifecycle hooks, UI DSL, and Phase 4 editor APIs.

export function buildPluginApiDts(): string {
  return `// Auto-generated OPRN Plugin API v1 declarations (sandboxed QuickJS-wasm; no DOM/Node/network).

type PluginPermission =
  | "runtime:state"
  | "runtime:battle"
  | "runtime:hud"
  | "runtime:menu"
  | "runtime:globalMeta"
  | "runtime:input"
  | "editor:read"
  | "editor:writeMap"
  | "editor:writeDb"
  | "editor:writeEvents"
  | "editor:lint"
  | "editor:filePicker"
  | "editor:aiTools";

type PluginParamType =
  | "number"
  | "string"
  | "boolean"
  | "select"
  | "switch"
  | "variable"
  | "item"
  | "actor"
  | "skill"
  | "map"
  | "resource"
  | "color";

interface PluginParamOption {
  readonly value: string;
  readonly label: string;
}

interface PluginParamDef {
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

type PluginParamSchema = Readonly<Record<string, PluginParamDef>>;
type PluginParamValues = Readonly<Record<string, string | number | boolean>>;

type PluginJsonPrimitive = string | number | boolean | null;
type PluginJsonValue = PluginJsonPrimitive | readonly PluginJsonValue[] | { readonly [key: string]: PluginJsonValue };
type PluginJsonObject = Record<string, PluginJsonValue>;

type PluginHudSlot =
  | "hud.topLeft"
  | "hud.topRight"
  | "hud.topCenter"
  | "hud.bottomLeft"
  | "hud.bottomRight"
  | "overlay.modal"
  | "overlay.qte"
  | "overlay.battleHand"
  | "toast";

type PluginUiTone = "default" | "muted" | "primary" | "success" | "warning" | "danger" | "info";

type UiNode =
  | { readonly kind: "panel"; readonly title?: string; readonly tone?: PluginUiTone; readonly children: readonly UiNode[] }
  | { readonly kind: "row"; readonly gap?: number; readonly wrap?: boolean; readonly children: readonly UiNode[] }
  | { readonly kind: "col"; readonly gap?: number; readonly children: readonly UiNode[] }
  | { readonly kind: "text"; readonly value: string; readonly bold?: boolean; readonly tone?: PluginUiTone; readonly size?: "xs" | "sm" | "md" | "lg" }
  | { readonly kind: "badge"; readonly label: string; readonly tone?: PluginUiTone }
  | { readonly kind: "bar"; readonly label?: string; readonly value: number; readonly max: number; readonly tone?: PluginUiTone; readonly showNumbers?: boolean }
  | { readonly kind: "icon"; readonly resourceId: string; readonly size?: number; readonly alt?: string }
  | { readonly kind: "button"; readonly label: string; readonly actionId: string; readonly payload?: string; readonly tone?: PluginUiTone; readonly disabled?: boolean }
  | { readonly kind: "input"; readonly fieldId: string; readonly label?: string; readonly value: string; readonly placeholder?: string; readonly inputType?: "text" | "number" }
  | { readonly kind: "list"; readonly items: readonly { readonly id: string; readonly label: string; readonly sublabel?: string; readonly badge?: string; readonly actionId?: string; readonly selected?: boolean }[] }
  | { readonly kind: "table"; readonly columns: readonly string[]; readonly rows: readonly (readonly string[])[] }
  | { readonly kind: "divider" }
  | { readonly kind: "spacer"; readonly size?: number };

interface PluginHudOutput {
  readonly slot: PluginHudSlot;
  readonly node: UiNode;
  readonly scene?: "field" | "battle" | "all";
}

interface PluginStateStore {
  get<T extends PluginJsonValue = PluginJsonValue>(key: string): T | undefined;
  set(key: string, value: PluginJsonValue): void;
  delete(key: string): void;
  all(): PluginJsonObject;
  replace(next: PluginJsonObject): void;
}

type PluginWeatherKind = "none" | "rain" | "storm" | "snow" | "fog" | "meteor" | "petals";

type PluginBattleSide = "actor" | "enemy";

interface PluginBattleBattlerSnapshot {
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

interface PluginBattleBridge {
  /** Consumes MP from a battler (positive amount; clamped to [0, maxMp]). Requires "runtime:battle". */
  consumeMp(side: PluginBattleSide, id: string, amount: number): void;
  /** Changes battler MP by signed delta (clamped to [0, maxMp]). Requires "runtime:battle". */
  changeMp(side: PluginBattleSide, id: string, delta: number): void;
  /** Applies a database state ID to a battler. Requires "runtime:battle". */
  applyState(side: PluginBattleSide, id: string, stateId: string): void;
  /** Removes a database state ID from a battler. Requires "runtime:battle". */
  removeState(side: PluginBattleSide, id: string, stateId: string): void;
  /** Appends a single line to the battle log timeline. Requires "runtime:battle". */
  log(message: string): void;
  /** Requests a battle animation/FX on a target battler. Requires "runtime:battle". */
  playFx(animationId: string, targetSide: PluginBattleSide, targetId: string): void;
  /** Read-only snapshot of a battler in the active battle (matches instance id or recordId). Requires "runtime:battle". */
  getBattler(side: PluginBattleSide, id: string): PluginBattleBattlerSnapshot | undefined;
  /** Read-only snapshots of active battle participants. Requires "runtime:battle". */
  listBattlers(side?: PluginBattleSide): readonly PluginBattleBattlerSnapshot[];
}

interface PluginFieldBridge {
  /** Plays a map animation or field FX at tile coordinates (x, y). Requires "runtime:state". */
  playFx(animationId: string, x: number, y: number): void;
  /** Sets a session-only overlay tile on the current map (lowerOverlayTiles by default; -1 clears). Requires "runtime:state". */
  setOverlayTile(x: number, y: number, tileId: number, layer?: "lower" | "upper"): void;
  /** Requests a weather change on the field (intensity 0..1, optional transitionMs). Requires "runtime:state". */
  setWeather(weather: PluginWeatherKind, intensity?: number, transitionMs?: number): void;
}

interface PluginRuntimeContext {
  readonly game: typeof game;
  readonly params: PluginParamValues;
  readonly state: PluginStateStore;
  /** Requires permission "runtime:globalMeta". Persists across save slots for this game. */
  readonly globalMeta: PluginStateStore;
  /** Read-only view of Phase 4 authored project.pluginData[pluginId]. */
  readonly pluginData: Readonly<PluginJsonObject>;
  /** Battle declarative command queue & battler snapshot bridge. Requires "runtime:battle". */
  readonly battle: PluginBattleBridge;
  /** Field presentation declarative command queue (FX, session overlay tiles, weather). Requires "runtime:state". */
  readonly field: PluginFieldBridge;
  log(...values: unknown[]): void;
}

interface DamageHookPayload {
  readonly attackerId: string;
  readonly attackerSide: "actor" | "enemy";
  readonly targetId: string;
  readonly targetSide: "actor" | "enemy";
  readonly skillId?: string;
  readonly damage: number;
  readonly critical: boolean;
  readonly magical: boolean;
}

interface ShopPricePayload {
  readonly itemId: string;
  readonly mode: "buy" | "sell";
  readonly price: number;
}

interface PluginCommandHandler {
  readonly label: string;
  readonly description?: string;
  readonly args?: PluginParamSchema;
  run(ctx: PluginRuntimeContext, args: Readonly<Record<string, unknown>>): void | Promise<void>;
}

interface PluginMenuTabHandler {
  readonly id: string;
  readonly label: string;
  readonly icon?: string;
  render(ctx: PluginRuntimeContext): UiNode | null;
  onAction?(ctx: PluginRuntimeContext, actionId: string, payload?: string): void;
}

interface PluginHooks {
  onNewGame?(ctx: PluginRuntimeContext): void;
  onLoad?(ctx: PluginRuntimeContext): void;
  onBeforeSave?(ctx: PluginRuntimeContext): void;
  onEnding?(ctx: PluginRuntimeContext, payload: { readonly endingId: string }): void;
  onMapEnter?(ctx: PluginRuntimeContext, payload: { readonly mapId: string; readonly x: number; readonly y: number }): void;
  onMapLeave?(ctx: PluginRuntimeContext, payload: { readonly mapId: string }): void;
  onStep?(ctx: PluginRuntimeContext, payload: { readonly mapId: string; readonly x: number; readonly y: number; readonly running: boolean }): void;
  onTick?(ctx: PluginRuntimeContext, payload: { readonly deltaMs: number; readonly mapId: string }): void;
  onMoveSpeed?(ctx: PluginRuntimeContext, payload: { readonly speed: number; readonly running: boolean }): number;
  onActionInput?(ctx: PluginRuntimeContext, payload: { readonly key: string; readonly phase: "field" | "battle" }): void;
  onSwitchChange?(ctx: PluginRuntimeContext, payload: { readonly id: string; readonly value: boolean }): void;
  onItemChange?(ctx: PluginRuntimeContext, payload: { readonly id: string; readonly delta: number; readonly total: number }): void;
  onShopPrice?(ctx: PluginRuntimeContext, payload: ShopPricePayload): number;
  onBattleStart?(ctx: PluginRuntimeContext, payload: { readonly troopId: string }): void;
  onTurnStart?(ctx: PluginRuntimeContext, payload: { readonly turn: number; readonly troopId: string }): void;
  onModifyDamage?(ctx: PluginRuntimeContext, payload: DamageHookPayload): number;
  onBattleEnd?(ctx: PluginRuntimeContext, payload: { readonly result: "victory" | "defeat" | "escape"; readonly troopId: string }): void;
  onHud?(ctx: PluginRuntimeContext): PluginHudOutput | readonly PluginHudOutput[] | null;
  onUiAction?(ctx: PluginRuntimeContext, payload: { readonly actionId: string; readonly payload?: string }): void;
}

interface PluginEditorLintIssue {
  readonly code: string;
  readonly severity: "error" | "warning" | "info";
  readonly message: string;
  readonly targetId?: string;
}

interface PluginEditorContext {
  readonly params: PluginParamValues;
  /** Requires "editor:read". */
  getProjectSummary(): { readonly title: string; readonly mapIds: readonly string[]; readonly switchCount: number; readonly variableCount: number; readonly itemCount: number };
  listMaps(): readonly { readonly id: string; readonly name: string; readonly width: number; readonly height: number; readonly tilesetId: string; readonly eventCount: number }[];
  getMap(mapId: string): { readonly id: string; readonly name: string; readonly width: number; readonly height: number; readonly tilesetId: string; readonly lowerTiles: readonly number[]; readonly upperTiles: readonly number[] } | undefined;
  listDialogueLines(): readonly { readonly mapId: string; readonly eventId: string; readonly pageIndex: number; readonly commandIndex: number; readonly commandPath?: readonly number[]; readonly speaker?: string; readonly body: string }[];
  listDatabase(kind: "items" | "skills" | "actors" | "enemies" | "troops"): readonly { readonly id: string; readonly name: string }[];
  getPluginData(): PluginJsonObject;
  /** Requires "editor:writeDb". */
  setPluginData(data: PluginJsonObject): void;
  /** Requires "editor:writeMap". */
  setMapTiles(mapId: string, changes: readonly { readonly x: number; readonly y: number; readonly layer?: "lower" | "upper"; readonly tile: number }[]): number;
  /** Requires "editor:writeEvents". */
  updateDialogueLines(updates: readonly { readonly mapId: string; readonly eventId: string; readonly pageIndex: number; readonly commandIndex: number; readonly commandPath?: readonly number[]; readonly body: string; readonly speaker?: string }[]): number;
  /** Requires "editor:filePicker". Host opens a native picker; filesystem path is never exposed. */
  pickTextFile(options?: { readonly accept?: string }): { readonly name: string; readonly text: string } | null;
  saveTextFile(name: string, text: string, mime?: string): void;
  log(...values: unknown[]): void;
}

interface PluginEditorAction {
  readonly label: string;
  readonly description?: string;
  readonly args?: PluginParamSchema;
  run(ctx: PluginEditorContext, args: Readonly<Record<string, unknown>>): { readonly summary: string } | string | void;
}

interface PluginEditorTab {
  readonly id: string;
  readonly label: string;
  readonly description?: string;
  render(ctx: PluginEditorContext): UiNode | null;
  onAction?(ctx: PluginEditorContext, actionId: string, payload?: string): void;
}

interface PluginEditorAiTool {
  readonly name: string;
  readonly description: string;
  readonly mode: "read" | "write";
  readonly args?: PluginParamSchema;
  run(ctx: PluginEditorContext, args: Readonly<Record<string, unknown>>): unknown;
}

interface PluginDefinition {
  readonly id: string;
  readonly name: string;
  readonly version: string;
  readonly author?: string;
  readonly description?: string;
  readonly apiVersion?: number;
  readonly permissions: readonly PluginPermission[];
  readonly params?: PluginParamSchema;
  readonly commands?: Readonly<Record<string, PluginCommandHandler>>;
  readonly hooks?: PluginHooks;
  readonly menuTabs?: readonly PluginMenuTabHandler[];
  readonly editor?: {
    readonly actions?: Readonly<Record<string, PluginEditorAction>>;
    readonly tabs?: readonly PluginEditorTab[];
    lint?(ctx: PluginEditorContext): readonly PluginEditorLintIssue[];
    readonly aiTools?: readonly PluginEditorAiTool[];
  };
  readonly bundledAssetIds?: readonly string[];
}

declare function definePlugin(def: PluginDefinition): PluginDefinition;
`;
}
