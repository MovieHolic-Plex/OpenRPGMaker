// panels/structureObjectEditorDialog.ts
// 현대 「기물 편집기」 다이얼로그 — 구시대 480칸 타일 조립기(structureKitEditorDialog)를 대체한다.
//
// 구워진 픽셀 기물(빵집 진열 선반, 가구, 건물, 소품)을 편집할 때 실제로 필요한 작업만 전면에 둔다:
//   1. 통행 (○ 통과 / ✕ 막힘 / ★ 머리 위) 원클릭 + 4방향 세부 통행 + 입체 가구 프리셋
//   2. 층 · 카운터 (바닥/상위 배치 층 전환 · 너머 대화 카운터 토글 · 현재 맵 배치 반영)
//   3. 기능 지점 (조사 · 입구 · 점원 · 좌석 · 간판 1클릭 표시)
//   4. 외형 변형 (공방 AI 변형/재생성) · 상호작용 이벤트 바로 붙이기
// 기존 480칸 타일 조합·AI 메타 편집기는 푸터의 「고급: 타일 구성 편집…」으로 격리한다.

import "@/styles/shell/structure-object-editor.css";
import { TILE_SIZE } from "@/assets/bundled";
import { renderTileCellsToCanvas } from "@/editor/harnessSuggestion/kitRender";
import {
  renameStructureKit,
  replaceStructureKit,
} from "@/editor/harnessSuggestion/structureKitActions";
import { removePart } from "@/editor/harnessSuggestion/structureKitRasterModel";
import { recordProjectSnapshot, undoMapEdit } from "@/editor/mapEditHistory";
import { canEditMap, mapEditLockNotice } from "@/editor/mapEditLocks";
import { openDialog } from "@/editor/panels/databaseEnemyRecordSupport";
import { markUserTileRuntimeMetadata, setTileLayerOverride } from "@/editor/runtimeTileMetadata";
import {
  computePresetPassageTargets,
  countTileUsageInOtherKits,
  countTwoLayerCells,
  firstOccupiedObjectCell,
  inspectObjectCell,
  kitUniqueTileIds,
  OBJECT_POINT_OPTIONS,
  placementsUsingKitOnMap,
  resolvePlacementEventAnchor,
  safeLayerOverrideTiles,
  setKitAllCellsLayer,
  setKitCellLayer,
  toggleObjectPoint,
  type ObjectEditorCellInfo,
  type ObjectPassagePreset,
  type ObjectPointKind,
} from "@/editor/structureObjectEditorModel";
import { restampStructurePlacement } from "@/editor/structurePlacementActions";
import { showConfirm } from "@/editor/ui/modal";
import { currentDrawTarget } from "@/editor/workshop/mapObjectTarget";
import { isCounterTile, setCounterTile } from "@/project/counterTiles";
import { TILE } from "@/project/defaults/constants";
import { store } from "@/project/store";
import { structurePlacementsOf } from "@/project/structurePlacements";
import {
  isBlockedPassage,
  nextPassageMark,
  passableFlag,
  setPassageMark,
  togglePassageDirection,
  type PassageMark,
} from "@/project/tilesetPassage";
import type {
  MapId,
  PassFlag,
  SectionStructureKitDef,
  StructureKitPartKind,
  TileAiMetadata,
  TilesetDef,
  TilesetId,
} from "@/project/types";
import { el } from "@/util/dom";
import { randomUuid } from "@/util/id";
import { toast } from "@/util/toast";

const OBJECT_EDITOR_TESTID = "structure-object-editor";

type ObjectEditorTab = "passage" | "layer" | "points";

const PASSAGE_META: Record<PassageMark, NonNullable<TileAiMetadata["passage"]>> = {
  o: "passable",
  x: "solid",
  star: "star",
};

const PASSAGE_MARK_GLYPH: Record<PassageMark, string> = {
  o: "○",
  x: "✕",
  star: "★",
};

const PASSAGE_MARK_LABEL: Record<PassageMark, string> = {
  o: "통과 (○)",
  x: "막힘 (✕)",
  star: "머리 위 (★)",
};

const POINT_KIND_LABEL: Readonly<Record<StructureKitPartKind, string>> = {
  entrance: "입구",
  interact: "조사",
  keeper: "점원",
  seat: "좌석",
  board: "탑승",
  window: "창문",
  sign: "간판",
  anchor: "자리",
};

const POINT_KIND_SHORT: Readonly<Record<StructureKitPartKind, string>> = {
  entrance: "입",
  interact: "조",
  keeper: "점",
  seat: "좌",
  board: "탑",
  window: "창",
  sign: "간",
  anchor: "자",
};

export interface OpenStructureObjectEditorOptions {
  readonly tilesetId: TilesetId;
  readonly kitId: string;
  readonly mapId?: MapId;
  readonly placementId?: string;
  readonly clickedCell?: { readonly x: number; readonly y: number };
  readonly onClosed?: () => void;
}

export function isStructureObjectEditorOpen(): boolean {
  if (typeof document === "undefined") return false;
  return document.querySelector(`[data-testid="${OBJECT_EDITOR_TESTID}"]`) !== null;
}

/** 공방(map-objects / interior-props)을 이 기물 변형/재생성 초안으로 바로 연다. */
export async function openWorkshopForKitVariant(
  tilesetId: TilesetId,
  kit: SectionStructureKitDef,
): Promise<boolean> {
  const tileset = store.getCurrent().tilesets[tilesetId];
  const target = currentDrawTarget();
  if (!target.harnessId) {
    toast(target.reason, "info");
    return false;
  }
  const baseName = (kit.name ?? kit.id).trim();
  const tilePx = kit.tileSize ?? tileset?.tileSize ?? TILE_SIZE;
  const description = [
    `'${baseName}' (${kit.width}×${kit.height}칸 · ${kit.width * tilePx}×${kit.height * tilePx}px) 변형 또는 새 버전`,
    kit.ai?.description?.trim() ? `기존 설명: ${kit.ai.description.trim()}` : "",
  ].filter(Boolean).join("\n");
  const { openWorkshop } = await import("@/editor/workshop/workshopWorkspace");
  await openWorkshop(target.harnessId, {
    newItem: { title: `${baseName} 변형`, description },
  });
  return true;
}

/** 기물 배치의 기준 칸에 기존 이벤트를 열거나 새 상호작용 이벤트를 생성해 연다. */
export async function openPlacementInteractionEvent(
  mapId: MapId,
  placementId: string,
  clickedCell?: { readonly x: number; readonly y: number },
): Promise<boolean> {
  if (!canEditMap(mapId)) {
    toast(mapEditLockNotice(mapId), "error");
    return false;
  }
  const project = store.getCurrent();
  const map = project.maps[mapId];
  if (!map) return false;
  const placement = structurePlacementsOf(map).find((entry) => entry.id === placementId);
  if (!placement) {
    toast("구조물 배치를 찾을 수 없습니다.", "error");
    return false;
  }
  const tileset = project.tilesets[map.tilesetId];
  const kit = tileset?.structureKits?.find((candidate) => candidate.kind === "section" && candidate.id === placement.kitId);
  const anchor = resolvePlacementEventAnchor(map, placement, kit, clickedCell);
  const { openEventEditorModal, openNewEventEditorModal } = await import("@/editor/panels/eventEditor/modal");
  if (anchor.existingEvent) {
    openEventEditorModal(mapId, anchor.existingEvent.id);
    return true;
  }
  openNewEventEditorModal(mapId, anchor.x, anchor.y);
  return true;
}

function findKit(tilesetId: TilesetId, kitId: string): SectionStructureKitDef | undefined {
  const kit = store.getCurrent().tilesets[tilesetId]?.structureKits?.find((candidate) => candidate.id === kitId);
  return kit?.kind === "section" ? kit : undefined;
}

function computeStageScale(kit: SectionStructureKitDef, tileSize: number): number {
  const maxPx = 256;
  const byW = Math.floor(maxPx / Math.max(1, kit.width * tileSize));
  const byH = Math.floor(maxPx / Math.max(1, kit.height * tileSize));
  return Math.max(1, Math.min(5, Math.min(byW, byH)));
}

function renderKitPreviewCanvas(tileset: TilesetDef, kit: SectionStructureKitDef, scale: number): HTMLCanvasElement {
  const cells = [];
  for (let y = 0; y < kit.height; y += 1) {
    for (let x = 0; x < kit.width; x += 1) {
      const lower = kit.rows[y]?.tiles[x] ?? TILE.EMPTY;
      const upper = kit.rows[y]?.upperTiles?.[x] ?? TILE.EMPTY;
      if (lower !== TILE.EMPTY && lower >= 0) cells.push({ dx: x, dy: y, layer: "lower" as const, tile: lower });
      if (upper !== TILE.EMPTY && upper >= 0) cells.push({ dx: x, dy: y, layer: "upper" as const, tile: upper });
    }
  }
  const canvas = renderTileCellsToCanvas({
    tileset,
    widthTiles: kit.width,
    heightTiles: kit.height,
    cells,
    scale,
    backgroundTile: null,
  });
  canvas.className = "soe-stage-canvas";
  return canvas;
}

export function openStructureObjectEditor(options: OpenStructureObjectEditorOptions): void {
  const { tilesetId, kitId, mapId, placementId, clickedCell, onClosed } = options;
  const initialTileset = store.getCurrent().tilesets[tilesetId];
  const initialKit = findKit(tilesetId, kitId);
  if (!initialTileset || !initialKit) {
    toast("편집할 기물 정의를 찾을 수 없습니다.", "error");
    return;
  }

  let tab: ObjectEditorTab = "passage";
  let selected = firstOccupiedObjectCell(initialKit);
  let pointKind: ObjectPointKind = "interact";
  let layerDirtyOnMap = false;
  /** 이 편집기 세션이 쌓은 히스토리 단계별 이전 sync 상태 — 되돌리기 시 버튼·반영 상태를 정확히 복원한다. */
  const undoHistory: { readonly layerDirtyBefore: boolean }[] = [];
  let closeDialog: () => void = () => {};

  const shell = el("div", { class: "soe-shell" });

  const recordEdit = (label: string): void => {
    undoHistory.push({ layerDirtyBefore: layerDirtyOnMap });
    recordProjectSnapshot(label, mapId);
  };

  const requireState = (): { tileset: TilesetDef; kit: SectionStructureKitDef } | null => {
    const tileset = store.getCurrent().tilesets[tilesetId];
    const kit = findKit(tilesetId, kitId);
    if (!tileset || !kit) {
      toast("기물이 삭제되었거나 되돌려져 편집기를 닫습니다.", "info");
      closeDialog();
      return null;
    }
    return { tileset, kit };
  };

  const applyTilePassageMark = (tile: number, mark: PassageMark): void => {
    recordEdit("기물 통행 변경");
    store.update((project) => {
      const target = project.tilesets[tilesetId];
      if (!target) return;
      setPassageMark(target, tile, mark);
      markUserTileRuntimeMetadata(target, tile, { passage: PASSAGE_META[mark] });
    }, { scope: "project", label: "기물 통행 변경" });
    redraw();
  };

  const applyPassagePreset = (preset: ObjectPassagePreset): void => {
    const state = requireState();
    if (!state) return;
    const targets = computePresetPassageTargets(state.kit, preset);
    if (targets.length === 0) return;
    recordEdit("기물 통행 프리셋");
    store.update((project) => {
      const target = project.tilesets[tilesetId];
      if (!target) return;
      for (const entry of targets) {
        setPassageMark(target, entry.tile, entry.mark);
        markUserTileRuntimeMetadata(target, entry.tile, { passage: PASSAGE_META[entry.mark] });
      }
    }, { scope: "project", label: "기물 통행 프리셋" });
    redraw();
  };

  const toggleDirection = (tile: number, dir: keyof PassFlag): void => {
    recordEdit("기물 통행 방향");
    store.update((project) => {
      const target = project.tilesets[tilesetId];
      if (!target) return;
      target.passability[tile] = togglePassageDirection(target.passability[tile] ?? passableFlag(), dir);
      const blocked = isBlockedPassage(target.passability[tile]);
      markUserTileRuntimeMetadata(target, tile, { passage: blocked ? "solid" : "passable" });
    }, { scope: "project", label: "기물 통행 방향" });
    redraw();
  };

  const toggleCounter = (tile: number, nextOn: boolean): void => {
    recordEdit("기물 카운터 속성");
    store.update((project) => {
      const target = project.tilesets[tilesetId];
      if (target) setCounterTile(target, tile, nextOn);
    }, { scope: "project", label: "기물 카운터 속성" });
    redraw();
  };

  const toggleAllCounters = (nextOn: boolean): void => {
    const state = requireState();
    if (!state) return;
    const tiles = kitUniqueTileIds(state.kit);
    if (tiles.length === 0) return;
    recordEdit("기물 카운터 일괄 설정");
    store.update((project) => {
      const target = project.tilesets[tilesetId];
      if (!target) return;
      for (const tile of tiles) setCounterTile(target, tile, nextOn);
    }, { scope: "project", label: "기물 카운터 일괄 설정" });
    redraw();
  };

  const changeCellLayer = (dx: number, dy: number, targetLayer: "lower" | "upper"): void => {
    const state = requireState();
    if (!state) return;
    const info = inspectObjectCell(state.tileset, state.kit, dx, dy);
    if (!info.hasTile) return;
    if (info.kitLayer === "both") {
      toast("바닥과 상위가 함께 있는 칸입니다. 타일이 유실되지 않도록 고급 타일 편집기에서 조정하세요.", "info");
      return;
    }
    const nextKit = setKitCellLayer(state.kit, dx, dy, targetLayer);
    const { safe: safeOverrides } = safeLayerOverrideTiles(nextKit, [info.activeTile], targetLayer);
    recordEdit("기물 배치 층 변경");
    replaceStructureKit(tilesetId, nextKit);
    // 반대 층(예: 다른 칸이나 2층 칸)에 같은 타일이 없는 경우에만 전역 타일 레이어 오버라이드를 건다.
    if (safeOverrides.length > 0) {
      store.update((project) => {
        const target = project.tilesets[tilesetId];
        if (!target) return;
        for (const tile of safeOverrides) setTileLayerOverride(target, tile, targetLayer);
      }, { scope: "project", label: "기물 타일 층 지정" });
    }
    layerDirtyOnMap = true;
    redraw();
  };

  const changeAllCellsLayer = (targetLayer: "lower" | "upper"): void => {
    const state = requireState();
    if (!state) return;
    const twoLayerCount = countTwoLayerCells(state.kit);
    const nextKit = setKitAllCellsLayer(state.kit, targetLayer);
    // 단일 층 칸의 타일 중 반대 층(보존된 2층 칸 등)에 쓰이지 않는 타일만 전역 오버라이드한다.
    const singleLayerTiles = new Set<number>();
    for (let dy = 0; dy < state.kit.height; dy += 1) {
      for (let dx = 0; dx < state.kit.width; dx += 1) {
        const info = inspectObjectCell(state.tileset, state.kit, dx, dy);
        if (info.hasTile && info.kitLayer !== "both") singleLayerTiles.add(info.activeTile);
      }
    }
    if (singleLayerTiles.size === 0) {
      if (twoLayerCount > 0) {
        toast("모든 칸에 바닥·상위 타일이 겹쳐 있어 일괄 변경을 건너뛰었습니다.", "info");
      }
      return;
    }
    const { safe: safeOverrides, skippedOpposite } = safeLayerOverrideTiles(nextKit, singleLayerTiles, targetLayer);
    recordEdit("기물 전체 배치 층 변경");
    replaceStructureKit(tilesetId, nextKit);
    if (safeOverrides.length > 0) {
      store.update((project) => {
        const target = project.tilesets[tilesetId];
        if (!target) return;
        for (const tile of safeOverrides) setTileLayerOverride(target, tile, targetLayer);
      }, { scope: "project", label: "기물 전체 타일 층 지정" });
    }
    layerDirtyOnMap = true;
    if (twoLayerCount > 0 || skippedOpposite.length > 0) {
      toast(`단일 층 칸을 바꿨습니다 — 두 층이 겹치거나 양쪽 층에 함께 쓰이는 타일은 보존했습니다.`, "info");
    }
    redraw();
  };

  const togglePointAt = (dx: number, dy: number, kind: ObjectPointKind): void => {
    const state = requireState();
    if (!state) return;
    const nextKit = toggleObjectPoint(state.kit, dx, dy, kind, `pt_${randomUuid()}`);
    if (nextKit === state.kit) return;
    recordEdit("기물 기능 지점 편집");
    replaceStructureKit(tilesetId, nextKit);
    redraw();
  };

  const deletePartById = (partId: string): void => {
    const state = requireState();
    if (!state) return;
    recordEdit("기물 기능 지점 삭제");
    replaceStructureKit(tilesetId, removePart(state.kit, partId));
    redraw();
  };

  const applyLayerToCurrentMap = async (): Promise<void> => {
    if (!mapId) return;
    if (!canEditMap(mapId)) {
      toast(mapEditLockNotice(mapId), "error");
      return;
    }
    const map = store.getCurrent().maps[mapId];
    const placements = placementsUsingKitOnMap(map, kitId);
    if (placements.length === 0) return;
    let updated = 0;
    let skipped = 0;
    for (const placement of placements) {
      const res = await restampStructurePlacement(mapId, placement.id, {
        confirmOverpaint: ({ placement: target, kit: targetKit }) =>
          showConfirm({
            title: "기물 층 변경 반영",
            message: [
              `'${targetKit.name ?? targetKit.id}' 배치 (${target.x},${target.y}) 위에 덧칠된 타일이 있습니다.`,
              "",
              "그래도 변경된 층으로 덮어쓸까요? 취소하면 이 배치는 건너뜁니다.",
            ].join("\n"),
            confirmLabel: "덮어쓰기",
          }),
      });
      if (res.kind === "restamped") {
        // restampStructurePlacement 자체가 맵 스냅샷을 1건 추가하므로 세션 되돌리기에도 함께 기록한다.
        undoHistory.push({ layerDirtyBefore: true });
        updated += 1;
      } else {
        skipped += 1;
      }
    }
    if (skipped === 0 && updated > 0) {
      layerDirtyOnMap = false;
    }
    if (updated > 0 && skipped > 0) {
      toast(`기물 배치 ${updated}곳에 반영했고, ${skipped}곳은 건너뛰었습니다.`, "info");
    } else if (updated > 0) {
      toast(`이 맵의 기물 배치 ${updated}곳에 변경 사항을 반영했습니다.`, "ok");
    } else if (skipped > 0) {
      toast(`덧칠 보존 등으로 배치 ${skipped}곳을 건너뛰었습니다.`, "info");
    }
    redraw();
  };

  const runSessionUndo = (): void => {
    const entry = undoHistory[undoHistory.length - 1];
    if (!entry) return;
    if (undoMapEdit()) {
      undoHistory.pop();
      layerDirtyOnMap = entry.layerDirtyBefore;
      redraw();
    }
  };

  const openLegacyKitEditor = (): void => {
    closeDialog();
    void import("@/editor/panels/structureKitEditorDialog").then(({ openStructureKitEditor }) => {
      openStructureKitEditor(tilesetId, kitId, () => {
        onClosed?.();
      });
    });
  };

  const redraw = (): void => {
    const state = requireState();
    if (!state) return;
    const { tileset, kit } = state;
    const map = mapId ? store.getCurrent().maps[mapId] : undefined;
    const mapPlacements = placementsUsingKitOnMap(map, kit.id);
    const otherKitUsage = countTileUsageInOtherKits(tileset, kit.id);
    const tilePx = kit.tileSize ?? tileset.tileSize ?? TILE_SIZE;
    // renderTileCellsToCanvas 는 항상 TILE_SIZE * scale 로 칸을 그리므로 스테이지·격자도 같은 단위를 쓴다.
    const scale = computeStageScale(kit, TILE_SIZE);
    const cellPx = TILE_SIZE * scale;

    if (selected.dx >= kit.width || selected.dy >= kit.height) {
      selected = firstOccupiedObjectCell(kit);
    }

    const cellInfos: ObjectEditorCellInfo[][] = [];
    for (let dy = 0; dy < kit.height; dy += 1) {
      const rowInfos: ObjectEditorCellInfo[] = [];
      for (let dx = 0; dx < kit.width; dx += 1) {
        rowInfos.push(inspectObjectCell(tileset, kit, dx, dy, otherKitUsage));
      }
      cellInfos.push(rowInfos);
    }
    const selectedInfo = cellInfos[selected.dy]?.[selected.dx]
      ?? inspectObjectCell(tileset, kit, 0, 0, otherKitUsage);

    // 1. Header: editable name + spec chips
    const nameInput = el("input", {
      class: "soe-name-input",
      attrs: { type: "text", "aria-label": "기물 이름", placeholder: "기물 이름" },
      value: kit.name ?? kit.id,
      dataset: { testid: "structure-object-editor-name" },
      on: {
        change: (event: Event) => {
          const input = event.currentTarget;
          if (!(input instanceof HTMLInputElement)) return;
          const nextName = input.value.trim();
          if (!nextName || nextName === (kit.name ?? "")) return;
          recordEdit("기물 이름 변경");
          renameStructureKit(tilesetId, kit.id, nextName);
          redraw();
        },
      },
    });

    const header = el("div", {
      class: "soe-header",
      children: [
        el("div", { class: "soe-name-wrap", children: [nameInput] }),
        el("div", {
          class: "soe-meta-chips",
          children: [
            el("span", { class: "soe-chip", text: `${kit.width}×${kit.height}칸 · ${kit.width * tilePx}×${kit.height * tilePx}px` }),
            el("span", { class: "soe-chip", text: tileset.name }),
            ...(mapPlacements.length > 0
              ? [el("span", { class: "soe-chip", text: `이 맵에 ${mapPlacements.length}개 배치` })]
              : []),
          ],
        }),
      ],
    });

    // 2. Mode tabs
    const tabButton = (id: ObjectEditorTab, label: string): HTMLElement =>
      el("button", {
        class: `soe-tab${tab === id ? " is-active" : ""}`,
        attrs: { type: "button", "aria-pressed": String(tab === id) },
        text: label,
        dataset: { testid: `structure-object-editor-tab-${id}` },
        on: {
          click: () => {
            if (tab === id) return;
            tab = id;
            redraw();
          },
        },
      });

    const tabs = el("div", {
      class: "soe-tabs",
      attrs: { role: "tablist", "aria-label": "기물 편집 모드" },
      children: [
        tabButton("passage", "통행 ○✕★"),
        tabButton("layer", "층 · 카운터"),
        tabButton("points", "기능 지점"),
      ],
    });

    // 3. Left column: interactive enlarged sprite stage + quick presets
    const previewCanvas = renderKitPreviewCanvas(tileset, kit, scale);
    const gridOverlay = el("div", {
      class: "soe-grid-overlay",
      attrs: {
        style: `grid-template-columns:repeat(${kit.width},${cellPx}px);grid-template-rows:repeat(${kit.height},${cellPx}px)`,
      },
    });

    for (let dy = 0; dy < kit.height; dy += 1) {
      for (let dx = 0; dx < kit.width; dx += 1) {
        const info = cellInfos[dy]![dx]!;
        const isSel = selected.dx === dx && selected.dy === dy;
        const classes = ["soe-cell-btn"];
        if (isSel) classes.push("is-selected");
        if (!info.hasTile && tab !== "points") classes.push("is-empty");

        const children: HTMLElement[] = [];
        let ariaLabel = `(${dx},${dy})`;

        if (tab === "passage" && info.passageMark) {
          classes.push(`is-mark-${info.passageMark}`);
          children.push(
            el("span", {
              class: `soe-cell-badge is-${info.passageMark}`,
              text: PASSAGE_MARK_GLYPH[info.passageMark],
            }),
          );
          ariaLabel = `(${dx},${dy}) ${PASSAGE_MARK_LABEL[info.passageMark]} — 클릭해 전환`;
        } else if (tab === "layer" && info.effectiveLayer) {
          const isUpper = info.effectiveLayer === "upper";
          children.push(
            el("span", {
              class: `soe-cell-badge ${isUpper ? "is-upper" : "is-lower"}`,
              text: isUpper ? "상위" : "바닥",
            }),
          );
          if (info.counter) {
            children.push(el("span", { class: "soe-cell-sub", text: "C", attrs: { title: "카운터 (너머 대화)" } }));
          }
          ariaLabel = `(${dx},${dy}) ${isUpper ? "상위" : "바닥"}${info.counter ? " · 카운터" : ""}`;
        } else if (tab === "points" && info.parts.length > 0) {
          const primary = info.parts[0]!;
          children.push(
            el("span", {
              class: "soe-cell-badge is-point",
              text: POINT_KIND_SHORT[primary.kind],
            }),
          );
          if (info.parts.length > 1) {
            children.push(el("span", { class: "soe-cell-sub", text: `+${info.parts.length - 1}` }));
          }
          ariaLabel = `(${dx},${dy}) ${info.parts.map((p) => POINT_KIND_LABEL[p.kind]).join(", ")}`;
        }

        const cellBtn = el("button", {
          class: classes.join(" "),
          attrs: { type: "button", "aria-label": ariaLabel, title: ariaLabel },
          dataset: { testid: `structure-object-editor-cell-${dx}-${dy}` },
          children,
          on: {
            click: () => {
              selected = { dx, dy };
              if (tab === "passage") {
                if (info.hasTile && info.passageMark) {
                  applyTilePassageMark(info.activeTile, nextPassageMark(info.passageMark));
                } else {
                  redraw();
                }
                return;
              }
              if (tab === "points") {
                togglePointAt(dx, dy, pointKind);
                return;
              }
              redraw();
            },
          },
        });
        gridOverlay.append(cellBtn);
      }
    }

    const stage = el("div", {
      class: "soe-stage",
      attrs: { style: `width:${kit.width * cellPx}px;height:${kit.height * cellPx}px` },
      dataset: { testid: "structure-object-editor-stage" },
      children: [previewCanvas, gridOverlay],
    });

    const stageHintText = tab === "passage"
      ? "칸을 클릭하면 ○(통과) → ✕(막힘) → ★(머리 위) 순서로 바뀝니다."
      : tab === "layer"
        ? "칸을 선택해 배치 층(바닥/상위)과 카운터(너머 대화)를 설정합니다."
        : "오른쪽에서 지점 종류를 고른 뒤 칸을 클릭하면 켜고 끌 수 있습니다.";

    const quickPresets = buildQuickPresets(
      tab,
      kit,
      tileset,
      applyPassagePreset,
      changeAllCellsLayer,
      toggleAllCounters,
    );

    const stageCol = el("div", {
      class: "soe-stage-col",
      children: [
        el("div", { class: "soe-stage-frame", children: [stage] }),
        el("p", { class: "soe-stage-hint", text: stageHintText }),
        quickPresets,
      ],
    });

    // 4. Right column: context-specific inspector card + visual/event actions
    const inspectorCard = tab === "passage"
      ? buildPassageInspector(selectedInfo, applyTilePassageMark, toggleDirection)
      : tab === "layer"
        ? buildLayerInspector(selectedInfo, changeCellLayer, toggleCounter)
        : buildPointsInspector(kit, pointKind, (next) => { pointKind = next; redraw(); }, deletePartById);

    const placement = map && placementId
      ? structurePlacementsOf(map).find((entry) => entry.id === placementId)
      : undefined;
    const eventAnchor = map && placement
      ? resolvePlacementEventAnchor(map, placement, kit, clickedCell)
      : null;

    const actionsCard = el("div", {
      class: "soe-card",
      children: [
        el("div", {
          class: "soe-card-head",
          children: [el("span", { class: "soe-card-title", text: "외형 · 연결" })],
        }),
        el("div", {
          class: "soe-actions-stack",
          children: [
            ...(layerDirtyOnMap && mapPlacements.length > 0 ? [
              el("button", {
                class: "soe-action-btn is-accent",
                attrs: { type: "button" },
                dataset: { testid: "structure-object-editor-sync-map" },
                children: [
                  el("span", { text: `이 맵 배치 ${mapPlacements.length}개에 층 변경 반영` }),
                  el("span", { class: "soe-action-tag", text: "반영" }),
                ],
                on: { click: () => { void applyLayerToCurrentMap(); } },
              }),
            ] : []),
            el("button", {
              class: "soe-action-btn is-accent",
              attrs: { type: "button" },
              dataset: { testid: "structure-object-editor-ai-variant" },
              children: [
                el("span", { text: "✦ AI로 변형 / 다시 그리기" }),
                el("span", { class: "soe-action-tag", text: "공방" }),
              ],
              on: {
                click: () => {
                  closeDialog();
                  void openWorkshopForKitVariant(tilesetId, kit);
                },
              },
            }),
            ...(mapId && placementId && eventAnchor ? [
              el("button", {
                class: "soe-action-btn",
                attrs: { type: "button" },
                dataset: { testid: "structure-object-editor-event" },
                children: [
                  el("span", {
                    text: eventAnchor.existingEvent ? "연결된 상호작용 이벤트 편집" : "이 기물에 상호작용 이벤트 붙이기",
                  }),
                  el("span", { class: "soe-action-tag", text: `(${eventAnchor.x},${eventAnchor.y})` }),
                ],
                on: {
                  click: () => {
                    closeDialog();
                    void openPlacementInteractionEvent(mapId, placementId, clickedCell);
                  },
                },
              }),
            ] : []),
          ],
        }),
      ],
    });

    const panelCol = el("div", {
      class: "soe-panel-col",
      children: [inspectorCard, actionsCard],
    });

    const footerBar = el("div", {
      class: "soe-footer-bar",
      children: [
        el("button", {
          class: "soe-legacy-btn",
          attrs: { type: "button", title: "구 480칸 타일 조합 · AI 메타 편집기 열기" },
          text: "고급: 타일 구성 · AI 메타 편집…",
          dataset: { testid: "structure-object-editor-legacy" },
          on: { click: openLegacyKitEditor },
        }),
        el("button", {
          class: "btn small",
          attrs: undoHistory.length > 0 ? { type: "button" } : { type: "button", disabled: "" },
          text: "되돌리기",
          dataset: { testid: "structure-object-editor-undo" },
          on: { click: runSessionUndo },
        }),
      ],
    });

    shell.replaceChildren(
      header,
      tabs,
      el("div", { class: "soe-body", children: [stageCol, panelCol] }),
      footerBar,
    );
  };

  closeDialog = openDialog(
    OBJECT_EDITOR_TESTID,
    `기물 편집 — ${initialKit.name ?? initialKit.id}`,
    [shell],
    [
      {
        label: "닫기",
        testid: "structure-object-editor-close",
        primary: true,
      },
    ],
    undefined,
    () => {
      onClosed?.();
    },
  );

  redraw();
}

function buildQuickPresets(
  tab: ObjectEditorTab,
  kit: SectionStructureKitDef,
  tileset: TilesetDef,
  onPassagePreset: (preset: ObjectPassagePreset) => void,
  onAllLayer: (layer: "lower" | "upper") => void,
  onAllCounter: (on: boolean) => void,
): HTMLElement {
  if (tab === "passage") {
    return el("div", {
      class: "soe-presets",
      children: [
        ...(kit.height >= 2 ? [
          el("button", {
            class: "soe-preset-btn",
            attrs: { type: "button", title: "윗줄은 플레이어가 뒤로 지나가고(★), 아랫줄은 막힘(✕)" },
            text: "위 ★ · 아래 ✕",
            dataset: { testid: "structure-object-editor-preset-furniture" },
            on: { click: () => onPassagePreset("top-star-bottom-blocked") },
          }),
        ] : []),
        el("button", {
          class: "soe-preset-btn",
          attrs: { type: "button" },
          text: "전부 막힘 (✕)",
          dataset: { testid: "structure-object-editor-preset-blocked" },
          on: { click: () => onPassagePreset("all-blocked") },
        }),
        el("button", {
          class: "soe-preset-btn",
          attrs: { type: "button" },
          text: "전부 통과 (○)",
          dataset: { testid: "structure-object-editor-preset-open" },
          on: { click: () => onPassagePreset("all-open") },
        }),
      ],
    });
  }

  if (tab === "layer") {
    const tiles = kitUniqueTileIds(kit);
    const anyCounter = tiles.some((tile) => isCounterTile(tileset, tile));
    return el("div", {
      class: "soe-presets",
      children: [
        el("button", {
          class: "soe-preset-btn",
          attrs: { type: "button" },
          text: "전부 상위(덧그림)",
          dataset: { testid: "structure-object-editor-layer-all-upper" },
          on: { click: () => onAllLayer("upper") },
        }),
        el("button", {
          class: "soe-preset-btn",
          attrs: { type: "button" },
          text: "전부 바닥",
          dataset: { testid: "structure-object-editor-layer-all-lower" },
          on: { click: () => onAllLayer("lower") },
        }),
        el("button", {
          class: "soe-preset-btn",
          attrs: { type: "button" },
          text: anyCounter ? "카운터 모두 끄기" : "카운터 모두 켜기",
          dataset: { testid: "structure-object-editor-counter-all" },
          on: { click: () => onAllCounter(!anyCounter) },
        }),
      ],
    });
  }

  return el("div", { class: "soe-presets" });
}

function buildPassageInspector(
  info: ObjectEditorCellInfo,
  onSetMark: (tile: number, mark: PassageMark) => void,
  onToggleDir: (tile: number, dir: keyof PassFlag) => void,
): HTMLElement {
  const head = el("div", {
    class: "soe-card-head",
    children: [
      el("span", { class: "soe-card-title", text: `선택한 칸 (${info.dx},${info.dy})` }),
      el("span", { class: "soe-card-sub", text: info.hasTile ? `타일 #${info.activeTile}` : "빈 칸" }),
    ],
  });

  if (!info.hasTile || !info.passageMark) {
    return el("div", {
      class: "soe-card",
      children: [head, el("p", { class: "soe-empty-note", text: "이 칸은 비어 있습니다. 그림이 있는 칸을 골라 주세요." })],
    });
  }

  const markBtn = (mark: PassageMark): HTMLElement =>
    el("button", {
      class: `soe-seg-btn${info.passageMark === mark ? " is-active" : ""}`,
      attrs: { type: "button", "aria-pressed": String(info.passageMark === mark) },
      text: PASSAGE_MARK_LABEL[mark],
      dataset: { testid: `structure-object-editor-mark-${mark}` },
      on: { click: () => onSetMark(info.activeTile, mark) },
    });

  const pass = info.passability ?? passableFlag();
  const dirBtn = (dir: keyof PassFlag, glyph: string, label: string): HTMLElement =>
    el("button", {
      class: `soe-dir-btn ${pass[dir] ? "is-open" : "is-shut"}`,
      attrs: {
        type: "button",
        title: `${label}: ${pass[dir] ? "통과 가능" : "막힘"}`,
        "aria-label": `${label} 통행`,
        "aria-pressed": String(pass[dir]),
      },
      text: glyph,
      dataset: { testid: `structure-object-editor-dir-${dir}` },
      on: { click: () => onToggleDir(info.activeTile, dir) },
    });

  const compass = el("div", {
    class: "soe-compass",
    children: [
      el("span"),
      dirBtn("up", "↑", "위쪽"),
      el("span"),
      dirBtn("left", "←", "왼쪽"),
      el("span", { class: "soe-compass-hub", text: "4방향" }),
      dirBtn("right", "→", "오른쪽"),
      el("span"),
      dirBtn("down", "↓", "아래쪽"),
      el("span"),
    ],
  });

  return el("div", {
    class: "soe-card",
    children: [
      head,
      el("div", { class: "soe-seg", children: [markBtn("o"), markBtn("x"), markBtn("star")] }),
      el("div", {
        class: "soe-compass-row",
        children: [
          compass,
          el("p", {
            class: "soe-compass-desc",
            text: "한쪽 방향만 막거나 열어야 할 때(난간·계단·카운터 끝) 화살표를 개별 토글하세요.",
          }),
        ],
      }),
      ...(info.sharedWithOtherKits > 0
        ? [el("p", {
            class: "soe-notice",
            text: `이 타일(#${info.activeTile})은 다른 기물 ${info.sharedWithOtherKits}개와 공유합니다. 통행을 바꾸면 함께 반영됩니다.`,
          })]
        : []),
    ],
  });
}

function buildLayerInspector(
  info: ObjectEditorCellInfo,
  onSetLayer: (dx: number, dy: number, layer: "lower" | "upper") => void,
  onToggleCounter: (tile: number, on: boolean) => void,
): HTMLElement {
  const head = el("div", {
    class: "soe-card-head",
    children: [
      el("span", { class: "soe-card-title", text: `선택한 칸 (${info.dx},${info.dy})` }),
      el("span", { class: "soe-card-sub", text: info.hasTile ? `타일 #${info.activeTile}` : "빈 칸" }),
    ],
  });

  if (!info.hasTile || !info.effectiveLayer) {
    return el("div", {
      class: "soe-card",
      children: [head, el("p", { class: "soe-empty-note", text: "그림이 있는 칸을 고르면 층과 카운터를 바꿀 수 있습니다." })],
    });
  }

  const isTwoLayer = info.kitLayer === "both";
  const layerBtn = (layer: "lower" | "upper", label: string): HTMLElement =>
    el("button", {
      class: `soe-seg-btn${!isTwoLayer && info.effectiveLayer === layer ? " is-active" : ""}`,
      attrs: isTwoLayer
        ? { type: "button", disabled: "", "aria-pressed": "false" }
        : { type: "button", "aria-pressed": String(info.effectiveLayer === layer) },
      text: label,
      dataset: { testid: `structure-object-editor-layer-${layer}` },
      on: { click: () => onSetLayer(info.dx, info.dy, layer) },
    });

  const counterInput = el("input", {
    attrs: info.counter ? { type: "checkbox", checked: "" } : { type: "checkbox" },
    dataset: { testid: "structure-object-editor-counter" },
    on: {
      change: (event: Event) => {
        const input = event.currentTarget;
        if (input instanceof HTMLInputElement) onToggleCounter(info.activeTile, input.checked);
      },
    },
  });

  return el("div", {
    class: "soe-card",
    children: [
      head,
      el("div", {
        class: "soe-seg is-two",
        children: [
          layerBtn("upper", "상위 (바닥 위 덧그림)"),
          layerBtn("lower", "바닥 (지면 대체)"),
        ],
      }),
      ...(isTwoLayer
        ? [el("p", {
            class: "soe-notice",
            text: `이 칸은 바닥(#${info.lowerTile})과 상위(#${info.upperTile}) 타일이 겹쳐 있습니다. 한쪽이 사라지지 않도록 고급 타일 편집기에서 조정하세요.`,
          })]
        : info.isUpperOnlyTile
          ? [el("p", {
              class: "soe-notice",
              text: "투명 배경 기물 타일입니다. 보통 「상위」로 두어야 아래 바닥(잔디·마루)이 비칩니다.",
            })]
          : []),
      el("label", {
        class: "soe-toggle-row",
        children: [
          el("span", {
            class: "soe-toggle-text",
            children: [
              el("span", { class: "soe-toggle-title", text: "카운터 (너머로 말 걸기)" }),
              el("span", { class: "soe-toggle-help", text: "상점 계산대·식탁 너머 NPC와 조사 버튼으로 대화 가능" }),
            ],
          }),
          counterInput,
        ],
      }),
    ],
  });
}

function buildPointsInspector(
  kit: SectionStructureKitDef,
  activeKind: ObjectPointKind,
  onSelectKind: (kind: ObjectPointKind) => void,
  onDeletePart: (partId: string) => void,
): HTMLElement {
  const parts = kit.parts ?? [];
  const activeOption = OBJECT_POINT_OPTIONS.find((opt) => opt.kind === activeKind) ?? OBJECT_POINT_OPTIONS[0]!;

  return el("div", {
    class: "soe-card",
    children: [
      el("div", {
        class: "soe-card-head",
        children: [
          el("span", { class: "soe-card-title", text: "지점 종류" }),
          el("span", { class: "soe-card-sub", text: `${parts.length}곳` }),
        ],
      }),
      el("div", {
        class: "soe-point-kinds",
        children: OBJECT_POINT_OPTIONS.map((option) =>
          el("button", {
            class: `soe-point-kind${activeKind === option.kind ? " is-active" : ""}`,
            attrs: { type: "button", title: option.hint, "aria-pressed": String(activeKind === option.kind) },
            text: option.label,
            dataset: { testid: `structure-object-editor-point-kind-${option.kind}` },
            on: { click: () => onSelectKind(option.kind) },
          }),
        ),
      }),
      el("p", { class: "soe-empty-note", text: activeOption.hint }),
      parts.length === 0
        ? el("p", { class: "soe-empty-note", text: "아직 표시된 지점이 없습니다. 왼쪽 그림에서 칸을 클릭하세요." })
        : el("div", {
            class: "soe-point-list",
            dataset: { testid: "structure-object-editor-point-list" },
            children: parts.map((part) =>
              el("div", {
                class: "soe-point-row",
                children: [
                  el("strong", { text: POINT_KIND_LABEL[part.kind] }),
                  el("span", { class: "soe-point-coord", text: `(${part.dx},${part.dy})${part.w > 1 || part.h > 1 ? ` ${part.w}×${part.h}` : ""}` }),
                  el("button", {
                    class: "soe-point-remove",
                    attrs: { type: "button", "aria-label": `${POINT_KIND_LABEL[part.kind]} 지점 삭제`, title: "삭제" },
                    text: "✕",
                    dataset: { testid: `structure-object-editor-point-remove-${part.id}` },
                    on: { click: () => onDeletePart(part.id) },
                  }),
                ],
              }),
            ),
          }),
    ],
  });
}
