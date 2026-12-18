// editor/editorState.ts
// 에디터 UI 상태: 현재 편집 중인 맵, 선택 도구/레이어, 선택 이벤트.
// Project 데이터(store)와 분리된 에디터 세션 전용 UI 상태.
// 상세 설계: docs/specs/2026-06-18-oprn-overhaul-design.md 3.1.

import type { ReliefBrushMode } from "@/project/relief/edit";
import type { ReliefRoughSize } from "@/project/relief/roughBrush";
import type { ReliefWallTile } from "@/project/relief/types";
import type { MapId } from "@/project/types";
import type { PaletteStamp } from "@/editor/tilePaletteStamp";
import type { TerrainPoint, TerrainSymmetry } from "./terrainDesignGeometry";
export type TerrainDesignTool = "contour" | "road" | "house" | "ridge" | "valley" | "lake" | "mix" | "mixedCluster" | "stamp" | "lock" | "route" | "finish";

export type Tool = "paint" | "fill" | "collision" | "event" | "erase" | "select" | "eyedropper" | "pan" | "relief" | "wfc";
export type PaintShape = "pen" | "rect" | "round";
export type Layer = "lower" | "upper" | "event";
/**
 * upper 층을 무엇으로 보는가 — 레이어 전환의 「상위」와 「기물」이 같은 upper 층을 나눠 쓴다.
 * - "tile": 「상위」. 예전 상위 레이어처럼 칸마다 칠한다. 팔레트는 칩셋 타일. (기본)
 * - "object": 「기물」. 찍힌 기물(map.structurePlacements) 하나 — 바닥·상위 타일의 묶음 — 를 통째로 고르고 옮기고 지운다.
 * 바닥·이벤트 레이어는 이 값을 읽지 않는다.
 */
export type UpperEditUnit = "object" | "tile";
export type AutoConnectMode = boolean;
/**
 * 구조 보조(hard 클러스터 동반 배치)를 켜는가. **이웃 연결과 별개다** (OPRN-OUT-017).
 *
 * 이웃 연결(autoConnectMode)은 지형 오토타일 성형을 말하고, 이것은 나무·벤치·문처럼
 * 규칙이 짝을 요구하는 구조물의 동반 칸을 자동으로 놓아 주는 것을 말한다. 예전에는
 * 「이웃 연결: 수동」 하나가 두 가지를 다 끈다고 읽혔지만 실제로는 오토타일만 껐다.
 * 기본은 켜짐(true) — 보조 배치가 안전한 기본값이라는 계약은 그대로다.
 */
export type ClusterAssistMode = boolean;
export type ActivePaletteStamp = PaletteStamp | null;
/** 맵 캔버스 배율. 0.25·0.5 는 넓은 맵을 한눈에 보는 축소이고, 상한 8 은 픽셀 편집이다. */
export const EDITOR_ZOOM_LEVELS = [0.25, 0.5, 1, 2, 3, 4, 6, 8] as const;
export type EditorZoom = typeof EDITOR_ZOOM_LEVELS[number];
export const EDITOR_BRUSH_SIZES = [1, 2, 3, 4] as const;
export type EditorBrushSize = typeof EDITOR_BRUSH_SIZES[number];

export interface PendingEventCoordinate {
  mapId: MapId;
  x: number;
  y: number;
}

export interface TileSelection {
  mapId: MapId;
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface TileClipboardLayer {
  tiles: number[];
  stacks: number[][];
  /** 2층(lower 묶음) 또는 4층(upper 묶음). 없으면 빈칸. */
  overlay?: number[];
}

/**
 * 선택 영역의 높이. 좌표는 영역 좌상단이 (0, 0)이다.
 * 맵에 높이가 없어도 평지(전부 0)로 담아, 붙여넣기가 목적지 언덕을 덮어 평지로 만든다.
 */
export interface TileClipboardRelief {
  /** 행 우선. 길이 = width × height. */
  levels: number[];
  /** 있으면 levels 와 같은 길이. 없으면 경사로 없음. */
  ramps?: number[];
  /** 영역 안 상대 좌표의 벽면 장식. */
  wallDecor?: ReliefWallTile[];
}

// 복사는 항상 하위+상위 레이어를 통째로 담는다(RM2K3 영역 복사 관례).
export interface TileClipboard {
  width: number;
  height: number;
  lower: TileClipboardLayer;
  upper: TileClipboardLayer;
  /** 그림자 비트. 없으면 0. */
  shadow?: number[];
  /** 칸 높이·경사로·벽면 장식. 없으면 옛 클립보드 — 목적지의 높이를 그대로 둔다. */
  relief?: TileClipboardRelief;
}

export interface EditorState {
  currentMapId: MapId | null;
  tool: Tool;
  zoom: EditorZoom;
  selectedEventId: string | null;
  layer: Layer;
  paintShape: PaintShape;
  selectedTile: number;
  autoConnectMode: AutoConnectMode;
  worldmapAutoBackground: boolean;
  clusterAssistMode: ClusterAssistMode;
  activePaletteStamp: ActivePaletteStamp;
  /** 왼쪽 기물 패널 「상호작용」 탭에서 고른 멀티프레임 프롭 id. 고른 동안 맵 클릭이 해당 오브젝트 이벤트를 즉시 배치한다. */
  activeInteractivePropId: string | null;
  brushSize: EditorBrushSize;
  /** 「높이」 붓 방식 — 올리기/내리기/단 지정/평탄. map.relief 를 고친다. */
  reliefMode: ReliefBrushMode;
  /** 높이 붓의 「상한」 단(0~14) — 러프 올리기·산은 이 단까지, 단 지정은 이 단으로 맞춘다. */
  reliefLevel: number;
  /** 러프 높이 붓 크기(S·M·L·XL = 반지름 2·4·6·9). Shift 정밀 붓은 brushSize 를 쓴다. */
  reliefRoughSize: ReliefRoughSize;
  /** 올린 칸의 1층을 칩셋의 기본 풀로 덮는가(0단으로 내리면 원래 타일로 되돌린다). */
  reliefTopGrass: boolean;
  /** 지형지물 팝업에서 고른 것 — 고른 동안 캔버스 클릭은 붓이 아니라 그것을 놓는다. */
  reliefDoodad: string | null;
  /** 지형지물 팝업이 열려 있는가. */
  reliefDoodadOpen: boolean;
  terrainBrush: "crayon" | "height" | "surface" | "river" | "group" | "land" | TerrainDesignTool;
  terrainContextOverride: import("./terrainCrayons").TerrainContextKind | null;
  terrainCrayonId: import("./terrainCrayons").TerrainCrayonId | null;
  terrainLand: import("./terrainLandBrush").TerrainLand;
  terrainLandSize: import("./terrainLandBrush").TerrainLandSize;
  /** 「땅 올리기」「땅 내리기」 — 끌기 첫 칸보다 한 층(2단) 높게·낮게 맞춘다. null 이면 terrainLand 그대로. */
  terrainLandStep: "raise" | "lower" | null;
  /** 「한 번에」 프리셋 붓 — 고른 동안 맵 클릭 한 번이 언덕·강·오솔길 하나를 깐다. */
  terrainPreset: import("./terrainPresets").TerrainPreset | null;
  terrainLandRect: { mapId: string; start: { x: number; y: number }; end: { x: number; y: number } } | null;
  terrainDesignOpen: boolean;
  terrainSymmetry: TerrainSymmetry;
  terrainPoints: { mapId: string; points: TerrainPoint[] } | null;
  terrainDelta: number;
  terrainAreaShape: "polygon" | "rect" | "line";
  terrainStampName: string;
  terrainSeed: number;
  terrainMixWeights: [number, number, number];
  terrainLakeLevel: number;
  terrainLakeDepth: number;
  terrainShallowWidth: number;
  terrainRoadFlatten: boolean;
  terrainRoadDrag: boolean;
  terrainHouseStyle: import("./quickHouse").QuickHouseStyle;
  terrainHouseKitId: string | null;
  terrainHouseWidth: number;
  terrainHouseResize: "house" | "roof";
  terrainHouseRoofWidth: number;
  terrainHouseRoofForm: "auto" | import("./beodeulQuickHouse").BeodeulRoofForm;
  terrainHouseStories: 1 | 2;
  terrainHouseDrag: import("./quickHouse").QuickHouseDrag | null;
  terrainUnlock: boolean;
  terrainStampId: string | null;
  terrainStampRotation: 0 | 1 | 2 | 3;
  terrainStampMirror: boolean;
  terrainStampCapture: boolean;
  terrainRoute: { mapId: string; start: TerrainPoint; end: TerrainPoint } | null;
  terrainRouteWidth: number;
  terrainFeatureId: string | null;
  terrainDragPoint: number | null;
  terrainFinishMethod: "smooth" | "erode" | "corners";
  terrainFinishPasses: number;
  terrainRouteBody: [number, number, number];
  terrainRouteDoorId: string;
  terrainRouteEvents: boolean;
  terrainRouteDoors: "authored" | "open" | "closed";
  terrainRouteSwitches: Record<string, boolean>;
  terrainVisionPreview: boolean;
  terrainVisionOrigin: TerrainPoint | null;
  terrainMaterial: "grass" | "dirt" | "stone";
  terrainWidth: number;
  reliefRampWidth: 2 | 4 | 6;
  reliefBridgeStart: { mapId: string; x: number; y: number } | null;
  reliefClusterDensity: number;
  reliefClusterEnabled: boolean;
  terrainSelectedGroup: { mapId: string; id: string; x: number; y: number } | null;
  terrainMoveGroup: boolean;
  terrainReachability: boolean;
  selectedEventPageId: string | null;
  selection: TileSelection | null;
  /** 기물 단위 편집에서 고른 배치(map.structurePlacements[].id). 다른 맵의 id 는 무시된다. */
  selectedStructureId: string | null;
  upperEditUnit: UpperEditUnit;
  pendingEventCoordinate: PendingEventCoordinate | null;
  clipboard: TileClipboard | null;
  // 붙여넣기 미리보기 모드 — 클립보드 고스트가 커서를 추종하고 클릭으로 확정.
  pastePreview: { x: number; y: number } | null;
  showGrid: boolean;
  showPortalBadges: boolean;
  showLayoutBboxes: boolean;
  /** Prototype WFC fill is running on the worker. */
  wfcBusy: boolean;
  /** Bumps when a fill finishes so the canvas pill can show reroll. */
  wfcSerial: number;
  // 배틀 애니메이션 에디터 — 현재 편집 중인 애니메이션의 선택 프레임/셀 인덱스.
  selectedAnimationFrameIndex: number;
  selectedAnimationCellIndex: number;
}

type Listener = (s: EditorState) => void;

class EditorStateStore {
  private state: EditorState = {
    currentMapId: null,
    // 부팅 기본은 브러시+바닥 — 초보자의 첫 행동(타일 칠하기)이 바로 되게 한다.
    // (이벤트 기본값은 "타일 칠하려면 전환" 땜빵 힌트가 필요했다 — 2026-08-18 UX 리뷰 P2-7.)
    tool: "paint",
    zoom: 2,
    layer: "lower",
    paintShape: "pen",
    selectedTile: 360,
    // Manual by default: free tile placement must not reshape neighbors unless Auto is chosen.
    autoConnectMode: false,
    worldmapAutoBackground: true,
    // 보조 배치가 기본 — 평범한 사용자에게는 짝이 자동으로 맞는 쪽이 안전하다.
    clusterAssistMode: true,
    activePaletteStamp: null,
    activeInteractivePropId: null,
    brushSize: 1,
    reliefMode: "raise",
    reliefLevel: 4,
    reliefRoughSize: "S",
    reliefTopGrass: true,
    reliefDoodad: null,
    reliefDoodadOpen: false,
    terrainBrush: "crayon",
    terrainContextOverride: null,
    terrainCrayonId: null,
    terrainLand: 2,
    terrainLandSize: 3,
    terrainLandStep: null,
    terrainPreset: null,
    terrainLandRect: null,
    terrainDesignOpen: false,
    terrainSymmetry: "none",
    terrainPoints: null,
    terrainDelta: 2,
    terrainAreaShape: "polygon",
    terrainStampName: "지형 도장",
    terrainSeed: 1,
    terrainMixWeights: [70, 25, 5],
    terrainLakeLevel: 0,
    terrainLakeDepth: 3,
    terrainShallowWidth: 2,
    terrainRoadFlatten: false,
    terrainRoadDrag: false,
    terrainHouseStyle: "beodeul-manor-a", terrainHouseWidth: 7, terrainHouseStories: 1,
    terrainHouseKitId: "bd-out-cabin",
    terrainHouseResize: "house", terrainHouseRoofWidth: 7, terrainHouseRoofForm: "auto",
    terrainHouseDrag: null,
    terrainUnlock: false,
    terrainStampId: null,
    terrainStampRotation: 0,
    terrainStampMirror: false,
    terrainStampCapture: true,
    terrainRoute: null,
    terrainRouteWidth: 3,
    terrainFeatureId: null, terrainDragPoint: null,
    terrainFinishMethod: "smooth", terrainFinishPasses: 2,
    terrainRouteDoorId: "", terrainRouteBody: [1,1,1], terrainRouteEvents: true, terrainRouteDoors: "authored", terrainRouteSwitches: {},
    terrainVisionPreview: false, terrainVisionOrigin: null,
    terrainMaterial: "dirt",
    terrainWidth: 3,
    reliefRampWidth: 4,
    reliefBridgeStart: null,
    reliefClusterDensity: 35,
    reliefClusterEnabled: true,
    terrainSelectedGroup: null,
    terrainMoveGroup: false,
    terrainReachability: false,
    selectedEventId: null,
    selectedEventPageId: null,
    selection: null,
    selectedStructureId: null,
    upperEditUnit: "tile",
    pendingEventCoordinate: null,
    clipboard: null,
    pastePreview: null,
    showGrid: true,
    showPortalBadges: true,
    showLayoutBboxes: false,
    wfcBusy: false,
    wfcSerial: 0,
    selectedAnimationFrameIndex: 0,
    selectedAnimationCellIndex: 0,
  };
  private listeners = new Set<Listener>();

  get(): EditorState {
    return this.state;
  }

  set(patch: Partial<EditorState>): void {
    if (this.state.terrainHouseDrag && (
      patch.currentMapId !== undefined && patch.currentMapId !== this.state.currentMapId ||
      patch.tool !== undefined && patch.tool !== "relief" ||
      patch.terrainBrush !== undefined && patch.terrainBrush !== "house" ||
      patch.terrainVisionPreview === true
    )) patch = { ...patch, terrainHouseDrag: null };
    // 붙여넣기 고스트는 위치만 들고 맵을 모른다 — 맵을 바꾸면 버린다. 남기면 고스트가 새 맵을 따라오고
    // 다음 캔버스 클릭이 이전 맵의 클립보드를 새 맵에 찍는다(에디터 적대적 리뷰 F21).
    if (this.state.pastePreview && patch.currentMapId !== undefined && patch.currentMapId !== this.state.currentMapId
      && patch.pastePreview === undefined) patch = { ...patch, pastePreview: null };
    // 무변경 set은 통지하지 않는다 — 통지마다 팔레트/맵트리가 전체 재구축되므로,
    // pointerdown~pointerup 사이에 노드가 교체되면 사용자의 클릭이 증발한다(클릭 불가 보고 원인 중 하나).
    let changed = false;
    for (const key of Object.keys(patch) as (keyof EditorState)[]) {
      if (this.state[key] !== patch[key]) {
        changed = true;
        break;
      }
    }
    if (!changed) return;
    this.state = { ...this.state, ...patch };
    for (const l of this.listeners) l(this.state);
  }

  subscribe(listener: Listener): () => void {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }
}

export const editorState = new EditorStateStore();

/**
 * 선택 사각형·붙여넣기 고스트·클립보드만 바뀐 통지인가.
 * 이 세 필드는 캔버스 오버레이가 소유하고, 좌측 독·로케이션 DOM 을 다시 지을 이유가 없다.
 * 우클릭 영역 드래그·Ctrl+V 고스트 추적은 pointermove 마다 여기만 흔든다.
 */
const CANVAS_OVERLAY_EDITOR_KEYS = new Set<keyof EditorState>([
  "terrainHouseDrag", "terrainLandRect",
  "terrainPoints", "terrainRoute", "terrainVisionPreview", "terrainVisionOrigin", "terrainRouteDoorId", "terrainRouteBody", "terrainRouteEvents", "terrainRouteDoors", "terrainRouteSwitches",
  "selection",
  "selectedStructureId",
  "pastePreview",
  "clipboard",
]);

export function editorStateChangedOnlyCanvasOverlay(
  previous: EditorState,
  next: EditorState,
): boolean {
  if (previous === next) return true;
  let overlayChanged = false;
  for (const key of Object.keys(next) as (keyof EditorState)[]) {
    if (previous[key] === next[key]) continue;
    if (!CANVAS_OVERLAY_EDITOR_KEYS.has(key)) return false;
    overlayChanged = true;
  }
  return overlayChanged;
}

/**
 * 맵 트리가 읽는 에디터 필드는 현재 맵뿐이다.
 * 타일·도구·레이어 선택은 팔레트 일이라, 그때 맵 목록을 다시 만들면 마을마다 썸네일을 다시 그린다.
 */
export function editorStateNeedsMapTreeRefresh(previous: EditorState, next: EditorState): boolean {
  return previous.currentMapId !== next.currentMapId;
}

const PALETTE_REFRESH_KEYS = [
  "currentMapId",
  "tool",
  "layer",
  "upperEditUnit",
  "paintShape",
  "selectedTile",
  "autoConnectMode",
  "worldmapAutoBackground",
  "clusterAssistMode",
  "activePaletteStamp",
  "activeInteractivePropId",
  "brushSize",
  "reliefTopGrass",
  "selectedEventId",
  "selectedEventPageId",
  "pendingEventCoordinate",
] as const satisfies readonly (keyof EditorState)[];

const EVENT_ONLY_PALETTE_KEYS: ReadonlySet<keyof EditorState> = new Set<keyof EditorState>([
  "selectedEventId",
  "selectedEventPageId",
  "pendingEventCoordinate",
]);

/** 좌측 타일 팔레트(이벤트 레이어일 때는 이벤트 목록)가 다시 그려져야 하는 통지인가. */
export function editorStateNeedsPaletteRefresh(previous: EditorState, next: EditorState): boolean {
  if (previous === next) return false;
  return PALETTE_REFRESH_KEYS.some((key) => {
    if (previous[key] === next[key]) return false;
    // 이벤트 선택 필드는 이벤트 레이어 목록에서만 읽는다. 오브젝트/타일 레이어에서
    // 상호작용 기물을 놓거나 되돌릴 때 selectedEventId 가 바뀌어도 팔레트/기물 시트를 다시 짓지 않는다.
    if (EVENT_ONLY_PALETTE_KEYS.has(key) && previous.layer !== "event" && next.layer !== "event") {
      return false;
    }
    return true;
  });
}

/**
 * 고른 타일과 타일 레이어(바닥↔상위)만 바뀌었는가 — 상위 전용 타일을 고르면 레이어가 따라온다.
 * 이벤트 레이어로 들어가거나 나오는 전환은 보이는 패널 자체가 바뀌므로 제외한다.
 */
export function editorStateChangedOnlySelectedTileAndLayer(previous: EditorState, next: EditorState): boolean {
  if (previous === next || previous.layer === "event" || next.layer === "event") return false;
  let changed = false;
  for (const key of Object.keys(next) as (keyof EditorState)[]) {
    if (previous[key] === next[key]) continue;
    if (key !== "selectedTile" && key !== "layer") return false;
    changed = true;
  }
  return changed;
}

/**
 * 붓 고르기(타일·스탬프·붓 모양·크기·도구·레이어)만 바뀌었는가.
 * 조수 패널은 이 필드를 입력창 안내문으로만 읽는다. 팔레트 클릭마다 칩·레일·크기 측정을
 * 다시 돌리면 본문 `:has()` 무효화로 문서 전체 스타일을 여러 번 다시 계산한다(2026-09-25 실측).
 */
const PAINT_PICK_KEYS: ReadonlySet<keyof EditorState> = new Set<keyof EditorState>([
  "selectedTile",
  "activePaletteStamp",
  "activeInteractivePropId",
  "reliefDoodad",
  "upperEditUnit",
  "paintShape",
  "brushSize",
  "tool",
  "layer",
]);

/**
 * 이벤트 편집기 본문이 읽지 않는 필드들 — 줌·격자·선택 사각형·붓 고르기·애니메이션 프레임.
 * 본문은 명령 목록 전체를 다시 짓는다. 편집기를 열어 둔 채 맵을 확대하거나 팔레트를 누를
 * 때마다 수백 행을 다시 그릴 이유가 없다. 도구·레이어·좌표 지정 대기는 여기 넣지 않는다.
 */
const EVENT_EDITOR_IGNORED_KEYS: ReadonlySet<keyof EditorState> = new Set<keyof EditorState>([
  ...CANVAS_OVERLAY_EDITOR_KEYS,
  "zoom",
  "showGrid",
  "showPortalBadges",
  "showLayoutBboxes",
  "selectedTile",
  "activePaletteStamp",
  "paintShape",
  "brushSize",
  "autoConnectMode",
  "clusterAssistMode",
  "selectedAnimationFrameIndex",
  "selectedAnimationCellIndex",
  "reliefMode",
  "reliefLevel",
  "reliefRoughSize",
  "reliefTopGrass",
  "reliefDoodad",
  "reliefDoodadOpen",
  "terrainBrush", "terrainContextOverride", "terrainCrayonId", "terrainLand", "terrainLandSize", "terrainLandStep", "terrainPreset", "terrainMaterial", "terrainWidth", "reliefRampWidth", "reliefBridgeStart",
  "terrainDesignOpen", "terrainSymmetry", "terrainDelta", "terrainAreaShape", "terrainStampName", "terrainSeed", "terrainMixWeights",
  "terrainLakeLevel", "terrainLakeDepth", "terrainShallowWidth", "terrainRoadFlatten", "terrainUnlock",
  "terrainFeatureId", "terrainDragPoint", "terrainFinishMethod", "terrainFinishPasses",
  "terrainRoadDrag", "terrainHouseStyle", "terrainHouseKitId", "terrainHouseWidth", "terrainHouseStories",
  "terrainStampId", "terrainStampRotation", "terrainStampMirror", "terrainStampCapture", "terrainRouteWidth",
  "reliefClusterDensity", "reliefClusterEnabled", "terrainSelectedGroup", "terrainMoveGroup", "terrainReachability",
]);

export function editorStateNeedsEventEditorRefresh(previous: EditorState, next: EditorState): boolean {
  if (previous === next) return false;
  for (const key of Object.keys(next) as (keyof EditorState)[]) {
    if (previous[key] !== next[key] && !EVENT_EDITOR_IGNORED_KEYS.has(key)) return true;
  }
  return false;
}

/**
 * 도구·붓 모양·붓 크기만 바뀐 통지인가(선택 사각형·고스트는 함께 지워질 수 있다).
 * 팔레트 칸은 이 셋을 읽지 않는다 — 도구줄 눌림 상태와 붓 옵션 줄만 바꾸면 된다.
 * 레이어·도장이 같이 바뀌면 보이는 칸·선반이 달라지므로 전체 갱신이다.
 */
const TOOL_PICK_KEYS: ReadonlySet<keyof EditorState> = new Set<keyof EditorState>([
  ...CANVAS_OVERLAY_EDITOR_KEYS,
  "tool",
  "paintShape",
  "brushSize",
]);

export function editorStateChangedOnlyToolPick(previous: EditorState, next: EditorState): boolean {
  if (previous === next || previous.layer === "event" || next.layer === "event") return false;
  let toolChanged = false;
  for (const key of Object.keys(next) as (keyof EditorState)[]) {
    if (previous[key] === next[key]) continue;
    if (!TOOL_PICK_KEYS.has(key)) return false;
    if (!CANVAS_OVERLAY_EDITOR_KEYS.has(key)) toolChanged = true;
  }
  return toolChanged;
}

export function editorStateChangedOnlyPaintPick(previous: EditorState, next: EditorState): boolean {
  if (previous === next) return false;
  for (const key of Object.keys(next) as (keyof EditorState)[]) {
    if (previous[key] !== next[key] && !PAINT_PICK_KEYS.has(key)) return false;
  }
  return true;
}

const SMART_PALETTE_PICK_KEYS: ReadonlySet<keyof EditorState> = new Set<keyof EditorState>([
  ...CANVAS_OVERLAY_EDITOR_KEYS,
  "selectedTile",
  "activePaletteStamp",
  "activeInteractivePropId",
  "autoConnectMode",
  "paintShape",
  "tool",
  "layer",
]);

/**
 * 스마트 팔레트(브러시·오브젝트 카드·바닥↔상위 전환)에서 시트 구조는 그대로 두고
 * 선택/활성 표시·제목·붓 옵션만 제자리에서 바꿀 수 있는 상태 변화인가.
 */
export function editorStateChangedOnlySmartPalettePick(previous: EditorState, next: EditorState): boolean {
  if (
    previous === next
    || previous.layer === "event"
    || next.layer === "event"
    || previous.upperEditUnit !== next.upperEditUnit
    || (next.layer === "upper" && next.upperEditUnit === "object")
    || previous.tool !== next.tool
    || next.tool === "relief"
    || next.tool === "wfc"
  ) {
    return false;
  }
  let changed = false;
  for (const key of Object.keys(next) as (keyof EditorState)[]) {
    if (previous[key] === next[key]) continue;
    if (!SMART_PALETTE_PICK_KEYS.has(key)) return false;
    changed = true;
  }
  return changed;
}

/**
 * 고른 타일 번호만 바뀌었는가.
 * 그 경우는 팔레트 칸을 다시 만들 이유가 없다 — 활성 칸과 선택 칩만 바꾸면 된다.
 * 레이어·도구·스탬프가 같이 바뀌면 보이는 칸 자체가 달라지므로 전체 갱신이다.
 */
export function editorStateChangedOnlySelectedTile(previous: EditorState, next: EditorState): boolean {
  if (previous === next) return false;
  let selectionChanged = false;
  for (const key of Object.keys(next) as (keyof EditorState)[]) {
    if (previous[key] === next[key]) continue;
    if (key !== "selectedTile") return false;
    selectionChanged = true;
  }
  return selectionChanged;
}

const EVENT_SELECTION_KEYS: ReadonlySet<keyof EditorState> = new Set<keyof EditorState>([
  "selectedEventId",
  "selectedEventPageId",
  "pendingEventCoordinate",
]);

/**
 * 이벤트 레이어에서 고른 이벤트(또는 빈 칸 대기 좌표)만 바뀌었는가.
 * 목록은 그 표시만 옮기면 된다. 행을 다시 만들면 긴 목록이 맨 위로 튀고, 초상 아이콘을
 * 전부 다시 붙이느라 클릭이 멈춘다. 레이어·도구·맵이 같이 바뀌면 패널 자체가 달라진다.
 */
export function editorStateChangedOnlyEventSelection(previous: EditorState, next: EditorState): boolean {
  if (previous === next || next.layer !== "event") return false;
  let changed = false;
  for (const key of Object.keys(next) as (keyof EditorState)[]) {
    if (previous[key] === next[key]) continue;
    if (!EVENT_SELECTION_KEYS.has(key)) return false;
    changed = true;
  }
  return changed;
}
