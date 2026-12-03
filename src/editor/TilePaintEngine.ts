import type Phaser from "phaser";
import {
  paintTilesBulk,
  eraseVisibleTilesBulk,
  toggleCollision,
  fillTile,
  paintRelief,
} from "@/editor/actions";
import { comboBrushPlacement, evaluateComboBrushPlacement, isComboBrush } from "@/editor/comboBrush";
import { editorState } from "@/editor/editorState";
import { worldmapBrushMaterial } from '@/project/worldmapAutoBrush';
import {
  clusterRecoveryOffer,
  freehandPaintOptions,
  presentClusterRecovery,
} from "@/editor/clusterAssistRecovery";
import { revealPaletteTileFromMap } from "@/editor/panels/tilePalette";
import { selectTileRegion } from "@/editor/mapClipboard";
import { canEditMap, toastMapEditLockNotice } from "@/editor/mapEditLocks";
import { appendCellCountToLatestMapEdit, getMapEditHistoryMarker, recordMapEditIfChanged, recordProjectSnapshot } from "@/editor/mapEditHistory";
import { beginKitStampCapture, checkKitStampConditions, commitKitStampCapture, findStructureKit } from "@/editor/structurePlacementActions";
import { paletteStampFromKit } from "@/editor/harnessSuggestion/structureKitModel";
import { paletteStampOrigin, type PaletteStamp } from "@/editor/tilePaletteStamp";
import { beodeulPlaceableObjectForKit } from "@/assets/beodeulPlaceableObjects";
import { layerTilePickAt, visibleTilePickAt, type VisibleTilePick } from "@/editor/tilePicking";
import { checkKitPlacement } from "@/project/kitPlacementRules";
import { store } from "@/project/store";
import { interactivePropById } from "@/project/interactiveProps";
import { SEARCH_CONTAINER_TOOLS } from "@/editor/tools/searchContainerTools";
import { stairApproachProblem } from "@/project/stairs/placement";
import type { MapId, TilesetDef } from "@/project/types";
import { reliefHistoryLabel, reliefInverseMode } from "@/editor/reliefBrushMode";
import { paintRoughRelief, tidyReliefStroke } from "@/editor/reliefActions";
import { findReliefDoodad } from "@/editor/reliefDoodads";
import { planEditorTerrainDoodad, planEditorGroupMove } from "./terrainDoodadPlan";
import { groupAt } from "./terrainClusters";
import { paintTerrainBrush } from "./terrainBrush";
import { landBrushCells, landRectCells, landStepTarget, paintLandCells, terrainLandLabel, type TerrainLand } from "./terrainLandBrush";
import {
  detectTerrainContext,
  eraserCrayonForContext,
  isAsphaltCell,
  paintForestCrayonAt,
  paintReliefCrayonCells,
  paintTileCrayonCells,
  resolveActiveCrayon,
  type TerrainContextKind,
  type TerrainCrayonDef,
} from "./terrainCrayons";
import { paintFlatRoadStroke, resolveFlatHillTargetTier } from "./flatGridTerrain";
import { applyTerrainPreset, TERRAIN_PRESETS } from "./terrainPresets";
import type { ReliefBrushMode } from "@/project/relief/edit";
import { RELIEF_ROUGH_RADII } from "@/project/relief/roughBrush";
import { reliefPickCell } from "@/project/relief/screen";
import { toast } from "@/util/toast";
import { commitQuickHouseDrag, commitTerrainDesign, handleTerrainDesignPointer, isTerrainDesignTool } from "./terrainDesignActions";
import { symmetricPoints, symmetryVariants, transformPoint } from "./terrainDesignGeometry";
import { planReliefDoodad } from "./reliefDoodads";

export type TileLayer = "lower" | "upper";

/** 러프 높이 붓 한 스트로크 — 누르고 있으면 봉우리가 자라고, 뗄 때 지나간 사각형만 정리한다. */
type ReliefRoughStroke = {
  readonly mapId: MapId;
  readonly mode: ReliefBrushMode;
  readonly cap: number;
  readonly radius: number;
  peak: number;
  last: { x: number; y: number };
  box: { x0: number; y0: number; x1: number; y1: number };
  timer: ReturnType<typeof setInterval> | null;
};

/** 러프 높이 붓을 누르고 있을 때 봉우리가 한 단 자라는 간격. */
const RELIEF_GROW_INTERVAL_MS = 350;

function pointerShiftKey(ptr: Phaser.Input.Pointer): boolean {
  const event = ptr.event as { readonly shiftKey?: boolean } | undefined;
  return event?.shiftKey === true;
}

type TilePickTarget = {
  readonly mapId: MapId;
  readonly layer: TileLayer;
  readonly x: number;
  readonly y: number;
};

export type TilePaintEngineDeps = {
  readonly mapId: () => MapId | null;
  readonly pointerToTile: (ptr: Phaser.Input.Pointer) => { readonly x: number; readonly y: number; readonly groundY?: number };
  readonly updatePointerStatus: (ptr: Phaser.Input.Pointer) => void;
  readonly eventLayerClickCount: (target: {
    readonly mapId: MapId;
    readonly ptr: Phaser.Input.Pointer;
    readonly x: number;
    readonly y: number;
  }) => number;
  readonly pointerClickCount: (ptr: Phaser.Input.Pointer) => number;
  readonly offerEventLayerSwitchAt: (mapId: MapId, x: number, y: number, layer: string, clickCount: number) => boolean;
  readonly showEventLayerClickFeedback: (mapId: MapId, x: number, y: number) => void;
  readonly openExistingEventAt: (mapId: MapId, x: number, y: number) => boolean;
  readonly handleEventClick: (mapId: MapId, x: number, y: number, openEditor?: boolean) => void;
  readonly tilesetForMap: (mapId: MapId) => TilesetDef | undefined;
  readonly setLastPointerTile: (point: { readonly x: number; readonly y: number; readonly groundY?: number }) => void;
  readonly getPaintState: () => { readonly isPainting: boolean; readonly lastPaintKey: string };
  readonly setPaintState: (state: { readonly isPainting?: boolean; readonly lastPaintKey?: string }) => void;
};

export class TilePaintEngine {
  /**
   * 이 스트로크에서 배치 조건 안내를 이미 띄웠는지. 드래그로 같은 말을 수십 번 띄우지 않되,
   * 스트로크 도중 처음 거부되는 자리에서는 반드시 한 번 말하게 하는 자리 표시다.
   */
  private placementNoticeShown = false;
  private strokeSnapshotRecorded = false;
  /** 라벨을 붙여 기록한 스트로크의 맵과 시작 시점 — 끝날 때 기록 라벨에 바뀐 칸 수를 붙인다. */
  private labeledStroke: { readonly mapId: MapId; readonly marker: number } | null = null;
  private strokeHistoryMarker = 0;
  private reliefStrokeBase = 0;
  /** 이 스트로크를 오른쪽 버튼으로 시작했는가 — 높이 붓은 왼쪽과 반대 방식으로 칠한다. */
  private reliefStrokeInverted = false;
  /** Shift 로 시작한 스트로크 — 예전 정밀 붓(작은 원, 첫 칸 ±1단). */
  private reliefStrokePrecise = false;
  private reliefRough: ReliefRoughStroke | null = null;
  private terrainLast: { x: number; y: number } | null = null;
  private landStrokeLand: TerrainLand = 0;
  private landStrokeRect = false;
  private crayonStrokeContext: TerrainContextKind = "outdoor";
  private crayonStrokeDef: TerrainCrayonDef | null = null;
  private crayonStrokeEraser = false;
  private crayonStrokeStartedOnAsphalt = false;
  private crayonStrokeRoad = false;
  private crayonStrokeTargetTier = 1;
  private crayonForestLast: { x: number; y: number } | null = null;
  private rampDrag: { mapId: MapId; start: { x: number; y: number; face: "top" | "wall" }; end: { x: number; y: number } } | null = null;

  constructor(private readonly deps: TilePaintEngineDeps) {}

  applyAtPointer(ptr: Phaser.Input.Pointer): void {
    const mid = this.deps.mapId();
    if (!mid) return;
    const pointerTile = this.deps.pointerToTile(ptr);
    const { x, y } = pointerTile;
    this.deps.setLastPointerTile(pointerTile);
    this.deps.updatePointerStatus(ptr);

    const tool = editorState.get().tool;
    if (tool === "wfc") return;
    const layer = editorState.get().layer;
    if (!canEditMap(mid) && toolCanMutateMap(tool)) {
      this.deps.setPaintState({ isPainting: false, lastPaintKey: "" });
      toastMapEditLockNotice(mid);
      return;
    }
    const { activePaletteStamp, activeInteractivePropId, autoConnectMode, brushSize, clusterAssistMode, selectedTile } = editorState.get();
    const key = tool === "relief" ? `${x},${pointerTile.groundY ?? y}` : `${x},${y}`;
    const previousKey = this.deps.getPaintState().lastPaintKey;
    const firstStrokeTile = previousKey === "";
    if (firstStrokeTile) {
      this.placementNoticeShown = false;
      this.strokeSnapshotRecorded = false;
      this.labeledStroke = null;
      this.strokeHistoryMarker = getMapEditHistoryMarker();
    }
    const repeatedNonEventCell = layer !== "event" && key === previousKey;
    const tileLayer: TileLayer = layer === "upper" ? "upper" : "lower";
    const clickCount =
      layer === "event" ? this.deps.eventLayerClickCount({ mapId: mid, ptr, x, y }) : this.deps.pointerClickCount(ptr);
    if (this.deps.offerEventLayerSwitchAt(mid, x, y, layer, clickCount)) return;
    if (repeatedNonEventCell) return;
    this.deps.setPaintState({ lastPaintKey: key });
    if (layer === "event") this.deps.showEventLayerClickFeedback(mid, x, y);

    if (layer === "event" && clickCount >= 2 && this.deps.openExistingEventAt(mid, x, y)) {
      return;
    }

    // 왼쪽 기물 패널 「상호작용」 탭에서 고른 120종 프롭을 클릭 한 번으로 이벤트 배치한다.
    if (tool === "paint" && activeInteractivePropId) {
      if (!firstStrokeTile) return;
      const current = store.getCurrent();
      const currentMap = current.maps[mid];
      const prop = interactivePropById(activeInteractivePropId, current);
      const placeTool = SEARCH_CONTAINER_TOOLS.find((t) => t.name === "place_interactive_props");
      if (!currentMap || !prop || !placeTool) return;
      // 먼저 가벼운 사본(events 배열만 얕은 복사)에서 유효성·발자국 충돌을 검증하고 새 이벤트만 생성한다.
      // 차단된 클릭(겹침·경계 밖)이면 스토어를 건드리지 않아 불필요한 dirty·autosave·구독자 재렌더를 막는다.
      const probeEvents = currentMap.events.slice();
      const probeProject = {
        ...current,
        maps: { ...current.maps, [mid]: { ...currentMap, events: probeEvents } },
      };
      const res = placeTool.run(probeProject, {
        mapId: mid,
        props: [{ x, y, propId: prop.id, toggleable: prop.playback === "toggle" }],
      });
      const warningText = res.warnings?.[0];
      const placedEvent = probeEvents.length > currentMap.events.length ? probeEvents[probeEvents.length - 1] : undefined;
      if (!placedEvent || !store.isProjectEditable()) {
        if (warningText) toast(warningText, "error");
        return;
      }
      recordProjectSnapshot(`「${prop.name}」 배치`, mid, { kind: "map", mapId: mid });
      // replaceEvent(projectWithEventRevision) 는 map.events 배열만 얕은 복사해 structuredClone(currentMap) 없이 커밋한다.
      store.replaceEvent(mid, placedEvent.id, placedEvent, {
        scope: "map",
        mapId: mid,
        eventId: placedEvent.id,
        label: "상호작용 오브젝트 배치",
        cells: [{ x, y, layer: "event" }],
      });
      editorState.set({ selectedEventId: placedEvent.id });
      toast(`「${prop.name}」 배치 (${x}, ${y})`, "info");
      return;
    }

    // Only freehand tile brushes interpolate. Stamps, fills and collision keep
    // their discrete gesture policy. Each pointer sample still uses one bulk edit.
    const continuous = layer !== "event" && (tool === "erase"
      || (tool === "paint" && !activePaletteStamp && editorState.get().paintShape === "pen"));
    const points = continuous
      ? strokeCenters(previousKey, x, y).flatMap((center) =>
        brushStrokePoints({ centerX: center.x, centerY: center.y, size: brushSize }))
      : brushStrokePoints({ centerX: x, centerY: y, size: brushSize });

    // 되돌리기 기록 메뉴에 「편집」 대신 무엇을 했는지 남긴다. 칸 수는 endStroke 가 붙인다.
    const paintLabel = activePaletteStamp ? "도장 찍기" : selectedTile < 0 ? "지우기" : "칠하기";
    switch (tool) {
      case "paint":
        this.applyStrokeEdit(mid, () => {
          if (activePaletteStamp) {
            // Combo Brush 경계 판정 — 미리보기와 **같은** 모델(evaluateComboBrushPlacement)을 탄다.
            // 발자국이 통째로 맵 밖이면 아무 칸도 쓰지 않고 진단만 돌려준다 — 패턴이 반쪽만 남지 않는다.
            let stamp = activePaletteStamp;
            const comboMap = store.getCurrent().maps[mid];
            const comboTileset = comboMap ? store.getCurrent().tilesets[comboMap.tilesetId] : undefined;
            if (
              comboMap &&
              (!comboTileset ||
                (stamp.source.tilesetId && stamp.source.tilesetId !== comboMap.tilesetId))
            ) {
              editorState.set({ activePaletteStamp: null });
              return;
            }
            if (comboTileset && stamp.kitId) {
              const currentKit = findStructureKit(comboTileset, stamp.kitId)
                ?? comboTileset.structureKits?.find((k) => k.id === stamp.kitId);
              if (!currentKit) {
                editorState.set({ activePaletteStamp: null });
                return;
              }
              const rebound = paletteStampFromKit(currentKit, comboTileset.id);
              if (
                stamp.cells.length !== rebound.cells.length ||
                stamp.cells.some((cell, index) => {
                  const next = rebound.cells[index];
                  return !next || cell.dx !== next.dx || cell.dy !== next.dy || cell.layer !== next.layer || cell.tile !== next.tile;
                })
              ) {
                stamp = rebound;
                editorState.set({ activePaletteStamp: rebound });
              }
            }
            if (comboTileset && stamp.cells.some((c) => c.tile >= comboTileset.count)) {
              editorState.set({ activePaletteStamp: null });
              return;
            }
            if (comboMap) {
              const verdict = evaluateComboBrushPlacement({
                bounds: { height: comboMap.height, width: comboMap.width },
                stamp,
                x,
                y,
              });
              if (!verdict.ok) {
                if (!this.placementNoticeShown) {
                  this.placementNoticeShown = true;
                  toast(verdict.diagnostic.text, "error");
                }
                return;
              }
              if (verdict.warning && !this.placementNoticeShown) {
                this.placementNoticeShown = true;
                toast(verdict.warning.text, "info");
              }
            }
            // 배치 조건(kit.ai.placement) 검사 — 킷에 조건이 있을 때만 돈다.
            // hard 를 어기면 **칠하지 않는다**. 예전에는 조건이 산문뿐이라 아무 일도 일어나지 않았고,
            // 「화덕은 북벽에 붙는다」 같은 말이 지켜지는지 확인할 방법이 없었다.
            // 토스트는 스트로크 첫 타일에서만 — 드래그로 같은 말을 수십 번 띄우지 않는다.
            const origin = paletteStampOrigin(stamp, x, y);
            const kitId = stamp.kitId;
            if (comboMap && kitId && beodeulPlaceableObjectForKit(kitId)?.surface === "water") {
              const tileset = store.getCurrent().tilesets[comboMap.tilesetId];
              const kit = findStructureKit(tileset, kitId) ?? tileset?.structureKits?.find(candidate => candidate.id === kitId);
              const placementProblem = kit && tileset ? checkKitPlacement(comboMap, tileset, kitId, kit, origin.x, origin.y) : null;
              if (placementProblem) {
                if (!this.placementNoticeShown) {
                  this.placementNoticeShown = true;
                  toast(placementProblem, "error");
                }
                return;
              }
            }
            const conditions = checkKitStampConditions(mid, stamp, origin.x, origin.y);
            if (conditions && conditions.verdict.blocked.length > 0) {
              // 스트로크 첫 타일이 아니라 **첫 거부**에서 알린다. 유효한 자리에서 드래그를 시작해
              // 안 되는 자리로 넘어가면 예전 규칙(firstStrokeTile)에서는 아무 말도 없이 칠이 멈춰,
              // 붓이 고장 난 것처럼 보였다.
              if (!this.placementNoticeShown) {
                this.placementNoticeShown = true;
                toast(
                  `여기엔 '${conditions.kit.name ?? "구조물"}'을 놓을 수 없습니다 — `
                  + conditions.verdict.blocked.map((failure) => failure.text).join(" / "),
                  "error",
                );
              }
              return;
            }
            if (conditions && conditions.verdict.warnings.length > 0 && !this.placementNoticeShown) {
              this.placementNoticeShown = true;
              toast(conditions.verdict.warnings.map((failure) => failure.text).join(" / "), "info");
            }
            // 계단 키트: 들어서는 앞 칸이 막혔으면 알린다(찍기는 막지 않는다 — 앞 칸을 나중에 비울 수 있다). project/stairs/placement.ts
            if (firstStrokeTile && stamp.kitId && !this.placementNoticeShown && comboMap) {
              const ts = store.getCurrent().tilesets[comboMap.tilesetId];
              const kit = findStructureKit(ts, stamp.kitId) ?? ts?.structureKits?.find((k) => k.id === stamp.kitId);
              const stairProblem = ts && kit ? stairApproachProblem(comboMap, ts, kit, origin.x, origin.y) : null;
              if (stairProblem) { this.placementNoticeShown = true; toast(stairProblem, "info"); }
            }
            // 구조물 배치 기록은 **스트로크의 첫 타일에서 한 번만** — 드래그로 배치가 수십 개 생기는 것을 막는다.
            // 구조물 킷이 아닌 스탬프(일반 드래그 선택·실내 오브젝트)는 beginKitStampCapture 가 null 을 준다.
            const capture = firstStrokeTile ? beginKitStampCapture(mid, stamp, origin.x, origin.y) : null;
            applyPaletteStamp({
              autoConnect: autoConnectMode,
              bounds: comboMap ? { height: comboMap.height, width: comboMap.width } : null,
              mapId: mid,
              stamp,
              x,
              y,
            });
            if (capture) commitKitStampCapture(capture);
            return;
          }
          if (selectedTile < 0) {
            // 덧그림 공백 붓 = 지우개. 바닥에서는 공백을 칠하지 않는다(체커 구멍).
            if (tileLayer === "upper") {
              eraseVisibleTilesBulk(
                mid,
                tileLayer,
                points,
                { autoConnect: autoConnectMode },
              );
            }
            return;
          }
          // 브러시 전 칸을 한 번의 updateMap 으로 (셀마다 clone 금지)
          //
          // 구조 보조(clusterAssistMode)는 이웃 연결과 **별개** 토글이다. 보조가 켜져 있으면
          // 동반 칸까지 원자적으로 배치하고, 막히면 그 자리에서 정확 배치를 제안한다.
          // 보조가 꺼져 있으면 고른 칸만 쓴다 — 그래도 보호셀·다른 덧그림은 덮지 않는다.
          paintTilesBulk(
            mid,
            points.map((point) => ({ ...point, layer: tileLayer, tile: selectedTile })),
            { ...freehandPaintOptions({
              autoConnect: autoConnectMode,
              clusterAssist: editorState.get().worldmapAutoBackground && worldmapBrushMaterial(store.getCurrent().tilesets[store.getCurrent().maps[mid]!.tilesetId], selectedTile) ? true : clusterAssistMode,
              onRejected: (rejection) => {
                // 드래그 중 같은 말을 수십 번 띄우지 않되, 스트로크의 **첫 거부**에서는
                // 반드시 규칙·좌표와 복구 버튼을 보여 준다(붓이 잠긴 것처럼 보이던 원인).
                if (this.placementNoticeShown) return;
                this.placementNoticeShown = true;
                presentClusterRecovery(clusterRecoveryOffer(mid, rejection));
              },
            }), worldmapAutoBackground: editorState.get().worldmapAutoBackground },
          );
        }, { label: paintLabel });
        break;
      case "fill":
        if (firstStrokeTile) {
          if (selectedTile < 0 && tileLayer === "lower") break;
          this.applyStrokeEdit(mid, () => {
            fillTile(mid, tileLayer, x, y, selectedTile, { autoConnect: autoConnectMode, worldmapAutoBackground: editorState.get().worldmapAutoBackground });
          }, { label: "채우기" });
        }
        break;
      case "erase":
        this.applyStrokeEdit(mid, () => {
          eraseVisibleTilesBulk(mid, tileLayer, points, { autoConnect: autoConnectMode });
        }, { label: "지우기" });
        break;
      case "collision":
        this.applyStrokeEdit(mid, () => toggleCollision(mid, x, y), { includeTilesets: true, label: "통행 표시" });
        break;
      case "relief":
        this.applyRelief(mid, ptr, x, pointerTile.groundY ?? y, firstStrokeTile);
        break;
      case "event":
        this.deps.setPaintState({ isPainting: false, lastPaintKey: "" });
        this.deps.handleEventClick(mid, x, y, clickCount >= 2);
        break;
      case "select":
        selectTileRegion(mid, { mapId: mid, x, y, width: 1, height: 1 });
        break;
      case "eyedropper":
        this.pickVisibleTileAt(mid, x, y);
        break;
      case "pan":
        break;
    }
  }

  /**
   * 「높이」 붓 한 표본. 들린 언덕은 북쪽으로 올라가 그려지므로 땅 좌표 대신 화면에 보이는 칸(reliefPickCell)을 집는다.
   * 지형지물을 고른 동안은 클릭 한 번이 그것을 놓는다(드래그로 여러 개 찍지 않는다).
   */
  private applyRelief(mid: MapId, ptr: Phaser.Input.Pointer, groundX: number, groundY: number, firstStrokeTile: boolean): void {
    const state = editorState.get();
    const map = store.getCurrent().maps[mid];
    if (!map) return;
    const pick = reliefPickCell(map.relief, groundX, groundY);
    const tileset=store.getCurrent().tilesets[map.tilesetId];
    if (!tileset) return;
    if (isTerrainDesignTool(state.terrainBrush)) {
      this.stopReliefGrowth();
      handleTerrainDesignPointer(mid, pick, firstStrokeTile, ptr.button === 2 || ptr.rightButtonDown());
      return;
    }
    if (state.terrainBrush === "group") {
      if (!firstStrokeTile) return;
      if (ptr.button === 2 || ptr.rightButtonDown()) { editorState.set({terrainMoveGroup:false,terrainSelectedGroup:null}); return; }
      if (state.terrainMoveGroup) {
        const plan=planEditorGroupMove(map,tileset,pick.x,pick.y);
        if (plan.ok && plan.apply) { this.applyStrokeEdit(mid,()=>store.updateMapTiles(mid,plan.apply!,{label:"군집 이동",relief:true,cells:plan.cells})); editorState.set({terrainMoveGroup:false,terrainSelectedGroup:null}); }
        else toast(plan.reason,"info");
      } else {
        const group=groupAt(map,pick.x,pick.y);
        editorState.set({terrainSelectedGroup:group?{mapId:mid,id:group.id,x:pick.x,y:pick.y}:null});
      }
      return;
    }
    if (state.terrainBrush === "crayon" && !state.reliefDoodad) {
      // 안 A: 크레용 개략도는 항상 화면 격자 1:1 좌표(groundX, groundY)에서 그대로 작동한다.
      const flatPick = { x: groundX, y: groundY };
      if (firstStrokeTile) {
        this.stopReliefGrowth();
        this.terrainLast = null;
        this.crayonForestLast = null;
        const right = ptr.button === 2 || ptr.rightButtonDown();
        const context = state.terrainContextOverride ?? detectTerrainContext(map, tileset);
        const active = right
          ? eraserCrayonForContext(context, tileset)
          : resolveActiveCrayon(context, tileset, state.terrainCrayonId);
        this.crayonStrokeContext = context;
        this.crayonStrokeDef = active;
        this.crayonStrokeEraser = right;
        this.crayonStrokeStartedOnAsphalt = isAsphaltCell(map, tileset, flatPick.x, flatPick.y);
        this.crayonStrokeRoad = active.kind === "road" && !right;
        const cliffMode = context === "dungeon" ? "dungeon" : "outdoor";
        this.crayonStrokeTargetTier =
          active.kind === "hill"
            ? resolveFlatHillTargetTier(map, tileset, flatPick.x, flatPick.y, "raise", cliffMode)
            : active.kind === "ground"
              ? resolveFlatHillTargetTier(map, tileset, flatPick.x, flatPick.y, "flatten", cliffMode)
              : 0;
        this.landStrokeLand =
          active.kind === "water" ? "water"
          : active.kind === "ground" ? 0
          : active.kind === "hill" ? 2
          : 0;
        this.landStrokeRect = !this.crayonStrokeRoad && active.kind !== "forest" && (state.terrainLandSize === "rect" || pointerShiftKey(ptr));
      }
      const active = this.crayonStrokeDef;
      if (!active) return;

      if (this.crayonStrokeRoad) {
        const points = firstStrokeTile ? [] : state.terrainPoints?.mapId === mid ? state.terrainPoints.points : [];
        if (points.at(-1)?.x === flatPick.x && points.at(-1)?.y === flatPick.y) return;
        if (points.length < 256) editorState.set({ terrainPoints: { mapId: mid, points: [...points, { x: flatPick.x, y: flatPick.y }] } });
        return;
      }

      if (this.landStrokeRect) {
        const start = firstStrokeTile || state.terrainLandRect?.mapId !== mid ? { x: flatPick.x, y: flatPick.y } : state.terrainLandRect.start;
        editorState.set({ terrainLandRect: { mapId: mid, start, end: { x: flatPick.x, y: flatPick.y } } });
        return;
      }

      const size = state.terrainLandSize === "rect" ? 3 : state.terrainLandSize;
      if (active.kind === "forest") {
        const minStep = Math.max(2, Math.floor(size / 2) + 1);
        if (!this.crayonForestLast || Math.hypot(flatPick.x - this.crayonForestLast.x, flatPick.y - this.crayonForestLast.y) >= minStep) {
          const radius = size <= 1 ? 1 : size <= 3 ? 2 : 4;
          this.applyStrokeEdit(mid, () => {
            for (const pt of symmetricPoints(flatPick, state.terrainSymmetry, map.width, map.height)) {
              paintForestCrayonAt(mid, pt.x, pt.y, radius, 50);
            }
          }, { label: "지형 · 숲" });
          this.crayonForestLast = { x: flatPick.x, y: flatPick.y };
        }
        return;
      }

      const prev = this.terrainLast;
      const strokeAxis: "horizontal" | "vertical" | null =
        prev ? (Math.abs(flatPick.x - prev.x) >= Math.abs(flatPick.y - prev.y) ? "horizontal" : "vertical") : null;
      const centers = strokeCenters(prev ? `${prev.x},${prev.y}` : "", flatPick.x, flatPick.y);
      const cells = [...new Set(centers.flatMap((c) => symmetricPoints(c, state.terrainSymmetry, map.width, map.height)).flatMap((p) => landBrushCells(map, p, size)))];
      if (active.kind === "tile") {
        this.applyStrokeEdit(mid, () => {
          paintTileCrayonCells(mid, active, cells, {
            context: this.crayonStrokeContext,
            isEraser: this.crayonStrokeEraser,
            startedOnAsphalt: this.crayonStrokeStartedOnAsphalt,
            strokeAxis,
          });
        }, { label: `지형 · ${active.label}` });
      } else {
        const tier = this.crayonStrokeTargetTier;
        this.applyStrokeEdit(mid, () => {
          paintReliefCrayonCells(mid, this.landStrokeLand, cells, state.reliefTopGrass, false, this.crayonStrokeContext, tier);
        }, { label: `지형 · ${active.label}` });
      }
      this.terrainLast = { x: flatPick.x, y: flatPick.y };
      return;
    }
    if (state.terrainBrush === "land" && !state.reliefDoodad && state.terrainPreset) {
      const preset = TERRAIN_PRESETS.find((entry) => entry.id === state.terrainPreset);
      if (firstStrokeTile && preset && !(ptr.button === 2 || ptr.rightButtonDown())) {
        this.stopReliefGrowth();
        this.applyStrokeEdit(mid, () => { applyTerrainPreset(mid, preset.id, pick, state.reliefTopGrass); }, { label: `한 번에 · ${preset.label}` });
      }
      return;
    }
    if (state.terrainBrush === "land" && !state.reliefDoodad) {
      if (firstStrokeTile) {
        this.stopReliefGrowth();
        this.terrainLast = null;
        const right = ptr.button === 2 || ptr.rightButtonDown();
        this.landStrokeLand = state.terrainLandStep
          ? landStepTarget(map, pick, right ? (state.terrainLandStep === "raise" ? "lower" : "raise") : state.terrainLandStep)
          : right ? 0 : state.terrainLand;
        this.landStrokeRect = state.terrainLandSize === "rect" || pointerShiftKey(ptr);
      }
      if (this.landStrokeRect) {
        const start = firstStrokeTile || state.terrainLandRect?.mapId !== mid ? { x: pick.x, y: pick.y } : state.terrainLandRect.start;
        editorState.set({ terrainLandRect: { mapId: mid, start, end: { x: pick.x, y: pick.y } } });
        return;
      }
      const size = state.terrainLandSize === "rect" ? 1 : state.terrainLandSize;
      const centers = strokeCenters(this.terrainLast ? `${this.terrainLast.x},${this.terrainLast.y}` : "", pick.x, pick.y);
      const cells = [...new Set(centers.flatMap((c) => symmetricPoints(c, state.terrainSymmetry, map.width, map.height)).flatMap((p) => landBrushCells(map, p, size)))];
      this.applyStrokeEdit(mid, () => { paintLandCells(mid, cells, this.landStrokeLand, state.reliefTopGrass); }, { label: `땅 칸 · ${terrainLandLabel(this.landStrokeLand)}` });
      this.terrainLast = { x: pick.x, y: pick.y };
      return;
    }
    if (state.terrainBrush === "surface" || state.terrainBrush === "river") {
      if (firstStrokeTile) {this.stopReliefGrowth();this.terrainLast=null;this.reliefStrokeBase=map.relief?.levels[pick.y*map.width+pick.x]??0;}
      const centers=strokeCenters(this.terrainLast?`${this.terrainLast.x},${this.terrainLast.y}`:"",pick.x,pick.y);
      let refused=0;
      this.applyStrokeEdit(mid,()=>{for(const c of centers)for(const p of symmetricPoints(c,state.terrainSymmetry,map.width,map.height))refused+=paintTerrainBrush(mid,p.x,p.y,state.terrainBrush==="river"?"water":state.terrainMaterial,state.terrainWidth,this.reliefStrokeBase);},{label:state.terrainBrush==="river"?"강 붓":"표면 붓"});
      if(refused>0&&!this.placementNoticeShown){this.placementNoticeShown=true;toast(`강은 처음 누른 ${this.reliefStrokeBase}단 땅에만 그린다. 높이가 다른 땅은 건너뛰었다. 고원을 가르려면 먼저 골짜기로 파라`,"info");}
      this.terrainLast={x:pick.x,y:pick.y};
      return;
    }
    const doodad = findReliefDoodad(tileset, state.reliefDoodad);
    if (doodad?.kind === "ramp" && !(ptr.button === 2 || ptr.rightButtonDown())) {
      if (firstStrokeTile) this.rampDrag = { mapId: mid, start: { x: pick.x, y: pick.y, face: pick.face }, end: { x: pick.x, y: pick.y } };
      else if (this.rampDrag?.mapId === mid) this.rampDrag.end = { x: pick.x, y: pick.y };
      return;
    }
    if (doodad) {
      if (!firstStrokeTile) return;
      if (ptr.button === 2 || ptr.rightButtonDown()) { editorState.set({ reliefDoodad: null, reliefBridgeStart:null }); return; }
      if (doodad.kind === "bridge" && state.reliefBridgeStart?.mapId !== mid) {
        editorState.set({reliefBridgeStart:{mapId:mid,x:pick.x,y:pick.y}});return;
      }
      for (const variant of symmetryVariants(state.terrainSymmetry, map.width, map.height)) {
      const current = store.getCurrent().maps[mid]!, at = { ...transformPoint(pick, map.width, map.height, variant), face: pick.face };
      const plan=doodad.kind === "bridge" && state.reliefBridgeStart
        ? planReliefDoodad(current,doodad,at,{width:state.reliefRampWidth,bridgeStart:transformPoint(state.reliefBridgeStart,map.width,map.height,variant)})
        : planEditorTerrainDoodad(current,tileset,doodad,at);
      if (plan.ok) {
        if(plan.apply)this.applyStrokeEdit(mid,()=>store.updateMapTiles(mid,plan.apply!,{label:`지형지물 · ${doodad.label}`,relief:true,cells:plan.cells}));
        else if(plan.stamp)this.applyStrokeEdit(mid,()=>paintTilesBulk(mid,plan.stamp!,{autoConnect:false,preservePattern:true,clusterExpand:false}));
      } else toast(`${doodad.label}: ${plan.reason}`, "info");
      }
      if(doodad.kind==="bridge")editorState.set({reliefBridgeStart:null});
      return;
    }
    const { x, y } = pick;
    if (x < 0 || y < 0 || x >= map.width || y >= map.height) return;
    if (firstStrokeTile) {
      this.stopReliefGrowth();
      this.reliefStrokeBase = map.relief ? map.relief.levels[y * map.width + x] ?? 0 : 0;
      this.reliefStrokeInverted = ptr.button === 2 || ptr.rightButtonDown();
      this.reliefStrokePrecise = pointerShiftKey(ptr);
    }
    const reliefMode = this.reliefStrokeInverted ? reliefInverseMode(state.reliefMode) : state.reliefMode;
    const base = this.reliefStrokeBase;
    if (this.reliefStrokePrecise) {
      // 정밀 붓(예전 동작): 붓 크기 N = 반지름 max(1, N-1) 원, 올리기/내리기는 첫 칸 ±1단이 상한, 평탄은 첫 칸 높이로.
      // 1칸 폭 돌기·홈은 렌더 규칙이 깎아 안 보인다 — 최소 반지름 1(3칸 폭)로 칠한다.
      const level = reliefMode === "raise" ? base + 1
        : reliefMode === "lower" ? base - 1
        : reliefMode === "set" && this.reliefStrokeInverted ? 0
        : state.reliefLevel;
      this.applyStrokeEdit(mid, () => {
        for (const p of symmetricPoints({x,y},state.terrainSymmetry,map.width,map.height)) paintRelief(mid, p.x, p.y, reliefMode, { radius: Math.max(1, state.brushSize - 1), level, flattenTo: base, topGrass: state.reliefTopGrass });
      }, { label: reliefHistoryLabel(reliefMode, this.reliefStrokeInverted) });
      return;
    }
    if (firstStrokeTile) {
      // 러프 붓: 상한은 「누른 칸 + 1」보다 낮을 수 없다 — 상한 4단 고원 위에서 올리기가 아무 일도 안 하면 고장처럼 보인다.
      const cap = reliefMode === "set" && this.reliefStrokeInverted ? 0 : Math.max(state.reliefLevel, reliefMode === "raise" || reliefMode === "mountain" ? base + 1 : 0);
      const peak = reliefMode === "raise" ? Math.min(cap, base + 1)
        : reliefMode === "lower" ? Math.max(0, base - 1)
        : reliefMode === "mountain" ? cap
        : reliefMode === "canyon" ? 0
        : base;
      const radius = RELIEF_ROUGH_RADII[state.reliefRoughSize];
      this.reliefRough = { mapId: mid, mode: reliefMode, cap, radius, peak, last: { x, y }, box: { x0: x, y0: y, x1: x, y1: y }, timer: null };
      if (reliefMode === "raise" || reliefMode === "lower") {
        this.reliefRough.timer = setInterval(() => this.growRelief(), RELIEF_GROW_INTERVAL_MS);
      }
    }
    const rough = this.reliefRough;
    if (!rough || rough.mapId !== mid) return;
    rough.last = { x, y };
    this.applyRoughAt(rough, x, y);
  }

  private applyRoughAt(rough: ReliefRoughStroke, x: number, y: number): void {
    const reach = Math.ceil(rough.radius * 1.3) + Math.ceil(Math.abs(rough.peak - this.reliefStrokeBase) * 4.5) + 3;
    rough.box = {
      x0: Math.min(rough.box.x0, x - reach), y0: Math.min(rough.box.y0, y - reach),
      x1: Math.max(rough.box.x1, x + reach), y1: Math.max(rough.box.y1, y + reach),
    };
    const topGrass = editorState.get().reliefTopGrass;
    this.applyStrokeEdit(rough.mapId, () => {
      const map = store.getCurrent().maps[rough.mapId]; if (!map) return;
      for (const p of symmetricPoints({x,y},editorState.get().terrainSymmetry,map.width,map.height)) paintRoughRelief(rough.mapId, p.x, p.y, rough.mode, {
        radius: rough.radius, base: this.reliefStrokeBase, peak: rough.peak, cap: rough.cap, topGrass,
      });
    }, { label: reliefHistoryLabel(rough.mode, this.reliefStrokeInverted) });
  }

  /** 누르고 있는 동안 봉우리(올리기)·바닥(내리기)을 한 단씩 — 상한·0단에서 멈춘다. */
  private growRelief(): void {
    const rough = this.reliefRough;
    if (!rough || !this.deps.getPaintState().isPainting || this.deps.mapId() !== rough.mapId || editorState.get().tool !== "relief") {
      this.stopReliefGrowth();
      return;
    }
    const next = rough.mode === "raise" ? Math.min(rough.cap, rough.peak + 1) : Math.max(0, rough.peak - 1);
    if (next === rough.peak) {
      this.stopReliefGrowth();
      return;
    }
    rough.peak = next;
    this.applyRoughAt(rough, rough.last.x, rough.last.y);
  }

  private stopReliefGrowth(): void {
    if (this.reliefRough?.timer) clearInterval(this.reliefRough.timer);
    if (this.reliefRough) this.reliefRough.timer = null;
  }

  /**
   * 스트로크가 끝났다(포인터를 뗐거나 되돌리기로 버렸다). 러프 높이 붓은 지나간 사각형 안의
   * 작은 섬·구멍과 1칸 폭 돌기를 정리한다 — 같은 되돌리기 한 번에 묶인다(스트로크 스냅숏은 이미 찍혔다).
   * commit=false(되돌리기로 버린 스트로크)면 정리하지 않는다.
   */
  endStroke(commit = true): void {
    const design = editorState.get();
    if (design.terrainHouseDrag) {
      if (commit) commitQuickHouseDrag();
      else editorState.set({ terrainHouseDrag: null });
    }
    if (this.crayonStrokeRoad) {
      this.crayonStrokeRoad = false;
      const pts = design.terrainPoints?.mapId === design.currentMapId ? design.terrainPoints.points : [];
      const roadContext = this.crayonStrokeContext === "dungeon" ? "dungeon" : "outdoor";
      editorState.set({ terrainPoints: null });
      const mid = design.currentMapId;
      if (commit && mid && pts.length >= 2) {
        const roadWidth = design.terrainLandSize === "rect" ? 3 : Math.min(5, Math.max(1, design.terrainLandSize));
        let res: { ok: boolean; stairs: number; bridges: number; cells: number } = { ok: false, stairs: 0, bridges: 0, cells: 0 };
        this.applyStrokeEdit(mid, () => {
          res = paintFlatRoadStroke(mid, pts, roadWidth, design.terrainSymmetry, roadContext);
        }, { label: "지형 · 길" });
        if (res.ok) {
          const extras = [
            res.stairs > 0 ? `돌계단 ${res.stairs}곳` : "",
            res.bridges > 0 ? `나무다리 ${res.bridges}칸` : "",
          ].filter(Boolean).join(" · ");
          toast(extras ? `길 ${res.cells}칸 (${extras} 자동 연결)` : `길 ${res.cells}칸`, "info");
        }
      }
    }
    if (design.tool === "relief" && design.terrainBrush === "road" && design.terrainRoadDrag && !design.terrainFeatureId && !design.terrainVisionPreview) {
      if (commit && (design.terrainPoints?.points.length ?? 0) >= 2) commitTerrainDesign();
      else editorState.set({ terrainPoints: null });
    }
    const rampDrag = this.rampDrag;
    this.rampDrag = null;
    if (commit && rampDrag) this.placeDraggedRamp(rampDrag);
    if (design.terrainLandRect) {
      const rect = design.terrainLandRect;
      editorState.set({ terrainLandRect: null });
      const map = store.getCurrent().maps[rect.mapId];
      if (commit && map) {
        const cells = [...new Set(symmetryVariants(design.terrainSymmetry, map.width, map.height).flatMap((v) => landRectCells(map, transformPoint(rect.start, map.width, map.height, v), transformPoint(rect.end, map.width, map.height, v))))];
        if (design.terrainBrush === "crayon" && this.crayonStrokeDef) {
          const active = this.crayonStrokeDef;
          const strokeCtx = this.crayonStrokeContext;
          if (active.kind === "tile") {
            this.applyStrokeEdit(rect.mapId, () => {
              paintTileCrayonCells(rect.mapId, active, cells, {
                context: strokeCtx,
                isEraser: this.crayonStrokeEraser,
                startedOnAsphalt: this.crayonStrokeStartedOnAsphalt,
                strokeAxis: null,
              });
            }, { label: `지형 · ${active.label}` });
          } else {
            const land = this.landStrokeLand;
            const tier = this.crayonStrokeTargetTier;
            this.applyStrokeEdit(rect.mapId, () => {
              paintReliefCrayonCells(rect.mapId, land, cells, design.reliefTopGrass, true, strokeCtx, tier);
            }, { label: `지형 · ${active.label}` });
          }
        } else {
          const land = this.landStrokeLand;
          this.applyStrokeEdit(rect.mapId, () => { paintLandCells(rect.mapId, cells, land, design.reliefTopGrass, true); }, { label: `땅 칸 · ${terrainLandLabel(land)}` });
        }
      }
    }
    this.crayonStrokeDef = null;
    this.crayonForestLast = null;
    if (editorState.get().terrainDragPoint !== null) editorState.set({ terrainDragPoint: null });
    this.terrainLast=null;
    const labeled = this.labeledStroke;
    this.labeledStroke = null;
    if (commit && labeled) appendCellCountToLatestMapEdit(labeled.mapId, labeled.marker);
    const rough = this.reliefRough;
    this.stopReliefGrowth();
    this.reliefRough = null;
    if (!commit || !rough || this.reliefStrokePrecise) return;
    const topGrass = editorState.get().reliefTopGrass;
    this.applyStrokeEdit(rough.mapId, () => {
      const map = store.getCurrent().maps[rough.mapId]; if (!map) return;
      for (const v of symmetryVariants(editorState.get().terrainSymmetry,map.width,map.height)) {
        const corners = [{x:rough.box.x0,y:rough.box.y0},{x:rough.box.x1,y:rough.box.y1}].map(p=>transformPoint(p,map.width,map.height,v));
        tidyReliefStroke(rough.mapId,{x0:Math.min(...corners.map(p=>p.x)),y0:Math.min(...corners.map(p=>p.y)),x1:Math.max(...corners.map(p=>p.x)),y1:Math.max(...corners.map(p=>p.y))},topGrass);
      }
    });
  }

  /** 경사로: 절벽 밑을 눌러 끌면 끌린 길이가 폭(2~8), 그 가운데에 놓는다. 놓고 나면 경사로 도구를 내려놓는다(Esc 불필요). */
  private placeDraggedRamp(drag: { mapId: MapId; start: { x: number; y: number; face: "top" | "wall" }; end: { x: number; y: number } }): void {
    const project = store.getCurrent(), map = project.maps[drag.mapId], tileset = map ? project.tilesets[map.tilesetId] : undefined;
    const state = editorState.get(), doodad = tileset ? findReliefDoodad(tileset, state.reliefDoodad) : undefined;
    if (!map || !tileset || doodad?.kind !== "ramp") return;
    const span = Math.max(Math.abs(drag.end.x - drag.start.x), Math.abs(drag.end.y - drag.start.y)) + 1;
    const width = span >= 2 ? Math.min(8, span) : state.reliefRampWidth;
    const at = { x: Math.round((drag.start.x + drag.end.x) / 2), y: Math.round((drag.start.y + drag.end.y) / 2), face: drag.start.face };
    const plan = planReliefDoodad(map, doodad, at, { width });
    if (!plan.ok || !plan.apply) {
      const fix = plan.fix;
      if (fix) toast(`${doodad.label}: ${plan.reason}`, { kind: "info", action: { label: fix.label, testid: "ramp-auto-fix", onClick: () => {
        store.updateMapTiles(drag.mapId, fix.apply, { label: `지형지물 · ${doodad.label} · ${fix.label}`, relief: true });
        editorState.set({ reliefDoodad: null });
      } } });
      else toast(`${doodad.label}: ${plan.reason}`, "info");
      return;
    }
    this.applyStrokeEdit(drag.mapId, () => store.updateMapTiles(drag.mapId, plan.apply!, { label: `지형지물 · ${doodad.label}`, relief: true, cells: plan.cells }));
    editorState.set({ reliefDoodad: null });
  }

  private applyStrokeEdit(mapId: MapId, edit: () => void, options: { readonly includeTilesets?: boolean; readonly label?: string } = {}): void {
    if (this.strokeSnapshotRecorded) {
      edit();
      return;
    }
    this.strokeSnapshotRecorded = recordMapEditIfChanged(mapId, edit, options);
    if (this.strokeSnapshotRecorded && options.label) this.labeledStroke = { mapId, marker: this.strokeHistoryMarker };
  }

  pickTileAtPointer(ptr: Phaser.Input.Pointer): void {
    const mapId = this.deps.mapId();
    if (!mapId) return;
    const { x, y } = this.deps.pointerToTile(ptr);
    this.pickVisibleTileAt(mapId, x, y);
  }

  /** 좌표 기반 스포이트. 우클릭 메뉴처럼 포인터가 이미 지나간 뒤 실행되는 경로가 쓴다. */
  pickVisibleTileAt(mapId: MapId, x: number, y: number): void {
    const map = store.getCurrent().maps[mapId];
    if (!map || x < 0 || y < 0 || x >= map.width || y >= map.height) return;
    const index = y * map.width + x;
    const layer = editorState.get().layer;
    const pick =
      layer === "upper" ? layerTilePickAt(map, index, "upper") : visibleTilePickAt(map, index);
    if (!pick) return;
    this.commitPick(pick);
  }

  pickTileAt(target: TilePickTarget): void {
    const map = store.getCurrent().maps[target.mapId];
    if (!map) return;
    if (target.x < 0 || target.y < 0 || target.x >= map.width || target.y >= map.height) return;
    const pick = layerTilePickAt(map, target.y * map.width + target.x, target.layer);
    if (!pick) return;
    this.commitPick(pick);
  }

  private commitPick(pick: VisibleTilePick): void {
    this.deps.setPaintState({ isPainting: false, lastPaintKey: "" });
    editorState.set({
      activePaletteStamp: null,
      selectedTile: pick.tile,
      layer: pick.layer,
      // 칸 하나를 집은 것은 칸 단위로 칠하겠다는 뜻 — 상위 타일이면 「상위」로 연다.
      ...(pick.layer === "upper" ? { upperEditUnit: "tile" as const, activeInteractivePropId: null } : {}),
      tool: "paint",
      paintShape: "pen",
    });
    // 전문가 모드: 우클릭 스포이트 후 팔레트 타일 그림판(하위/상위 레이어 시트)로 이동
    revealPaletteTileFromMap(pick.tile);
  }
}

// Even sizes retain the negative-side anchor: size 2 covers [-1, 0],
// size 4 covers [-2, -1, 0, 1]. Painting and hover use this same footprint.
export function brushStrokePoints(stroke: {
  readonly centerX: number;
  readonly centerY: number;
  readonly size: number;
}): readonly { x: number; y: number }[] {
  const offset = Math.floor(stroke.size / 2);
  const points: { x: number; y: number }[] = [];
  for (let y = stroke.centerY - offset; y < stroke.centerY - offset + stroke.size; y += 1) {
    for (let x = stroke.centerX - offset; x < stroke.centerX - offset + stroke.size; x += 1) {
      points.push({ x, y });
    }
  }
  return points;
}

function strokeCenters(previousKey: string, x: number, y: number): readonly { x: number; y: number }[] {
  if (!previousKey) return [{ x, y }];
  const [startX, startY] = previousKey.split(",").map(Number);
  const steps = Math.max(Math.abs(x - startX), Math.abs(y - startY));
  const points: { x: number; y: number }[] = [];
  // Integer-weight interpolation gives the same 8-connected line in reverse,
  // including half-cell ties. Do not apply the previous endpoint twice.
  for (let step = 1; step <= steps; step += 1) {
    points.push({
      x: Math.round((startX * (steps - step) + x * step) / steps),
      y: Math.round((startY * (steps - step) + y * step) / steps),
    });
  }
  return points;
}

function applyPaletteStamp(input: {
  readonly autoConnect: boolean;
  /** 맵 크기. 있으면 칸 좌표를 미리보기와 같은 comboBrushPlacement 로 푼다. */
  readonly bounds: { readonly height: number; readonly width: number } | null;
  readonly mapId: MapId;
  readonly stamp: PaletteStamp;
  readonly x: number;
  readonly y: number;
}): void {
  // 여러 칸 스탬프는 "고른 그대로" 찍는다 — 클러스터 동반 확장이 셀마다 발화해
  // 스탬프 밖 이웃의 상위 레이어를 덮어쓰던 문제 차단 + 의도한 배열 보존.
  // 1칸 스탬프는 지형 오토타일(흙길/모래 등)이 기대대로 성형되도록 autoConnect 를 존중한다.
  const single = !isComboBrush(input.stamp);
  const origin = paletteStampOrigin(input.stamp, input.x, input.y);
  // 칸 좌표는 호버 미리보기와 **같은** comboBrushPlacement 에서 온다 — 두 번째 경계 계산 금지.
  // bounds 가 없으면(맵 조회 실패) 예전처럼 전량을 넘기고 paintTilesBulk 의 inMap 이 막는다.
  const cells = input.bounds
    ? comboBrushPlacement({ bounds: input.bounds, stamp: input.stamp, x: input.x, y: input.y })
      .paintableCells.map((placed) => ({ layer: placed.cell.layer, tile: placed.cell.tile, x: placed.x, y: placed.y }))
    : input.stamp.cells.map((cell) => ({ layer: cell.layer, tile: cell.tile, x: origin.x + cell.dx, y: origin.y + cell.dy }));
  paintTilesBulk(
    input.mapId,
    cells.map((cell) => ({
      layer: cell.layer,
      x: cell.x,
      y: cell.y,
      tile: cell.tile,
    })),
    {
      autoConnect: single ? input.autoConnect : false,
      preservePattern: !single,
      clusterExpand: false,
    },
  );
}

function toolCanMutateMap(tool: string): boolean {
  return tool === "paint" || tool === "fill" || tool === "erase" || tool === "collision" || tool === "event" || tool === "relief";
}

