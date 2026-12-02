// panels/structurePlacementContextMenu.ts
// 맵에 찍힌 기물(구조물 배치)의 우클릭 메뉴 —
// 기물 선택·복제·앞뒤·타일로 풀기 · 기물 편집(통행·층·카운터·지점) · AI 변형(공방) · 상호작용 이벤트 · 삭제 · 스포이트.
//
// 구시대 「킷 편집 — <이름>」(480칸 타일 조립 모달)은 현대 기물 편집기(structureObjectEditorDialog)로 교체했다.
// 우클릭 드래그는 영역 선택 + 영역 AI, 이벤트 레이어 탭은 이벤트 메뉴, 배치가 없는 타일 탭은 스포이트를 유지한다.

import { editorState } from "@/editor/editorState";
import { canEditMap, mapEditLockNotice } from "@/editor/mapEditLocks";
import { editSurfacePatch, isObjectEditMode } from "@/editor/objectEditMode";
import {
  openMapContextMenu,
  type MapContextMenuItem,
  type MapContextMenuPoint,
} from "@/editor/panels/mapContextMenu";
import {
  duplicateStructureObject,
  reorderStructureObject,
  unpackStructureObject,
} from "@/editor/structureObjectActions";
import {
  resolvePlacementEventAnchor,
  structurePlacementNeedsRestamp,
} from "@/editor/structureObjectEditorModel";
import {
  eraseStructurePlacement,
  findStructureKit,
  restampStructurePlacement,
} from "@/editor/structurePlacementActions";
import { showConfirm } from "@/editor/ui/modal";
import { store } from "@/project/store";
import { structureReorderPlan } from "@/project/structureObjectEdit";
import { structurePlacementAt, structurePlacementsOf } from "@/project/structurePlacements";
import type { MapId, SectionStructureKitDef, StructureKitDef, StructurePlacement } from "@/project/types";
import { toast } from "@/util/toast";

export interface StructurePlacementMenuTarget {
  readonly mapId: MapId;
  readonly x: number;
  readonly y: number;
}

export interface OpenStructurePlacementContextMenuRequest extends StructurePlacementMenuTarget {
  readonly point: MapContextMenuPoint;
  /** 메뉴에 남겨 두는 기존 우클릭 동작(스포이트). */
  readonly onPickTile: () => void;
}

/** 그 칸을 덮은 배치(겹치면 나중에 찍은 것). 없으면 undefined. */
export function structurePlacementForTarget(target: StructurePlacementMenuTarget): StructurePlacement | undefined {
  const map = store.getCurrent().maps[target.mapId];
  if (!map) return undefined;
  if (target.x < 0 || target.y < 0 || target.x >= map.width || target.y >= map.height) return undefined;
  return structurePlacementAt(map, target.x, target.y);
}

function kitFor(mapId: MapId, placement: StructurePlacement): SectionStructureKitDef | undefined {
  const project = store.getCurrent();
  const map = project.maps[mapId];
  if (!map) return undefined;
  return findStructureKit(project.tilesets[map.tilesetId], placement.kitId);
}

/** 등록 킷은 현대 기물 편집기를 바로 열 수 있다. */
function isRegisteredKit(mapId: MapId, kitId: string): boolean {
  const project = store.getCurrent();
  const map = project.maps[mapId];
  if (!map) return false;
  return (project.tilesets[map.tilesetId]?.structureKits ?? []).some((kit) => kit.id === kitId);
}

export function overpaintConfirmMessage(placement: StructurePlacement, kit: StructureKitDef): string {
  return [
    `'${kit.name ?? kit.id}' 배치를 찍은 뒤 그 자리 타일이 바뀐 것 같습니다 — 덧칠했거나 다른 도구가 지나갔습니다.`,
    "",
    `그래도 기물의 현재 모습으로 복원할까요? (${placement.x},${placement.y}) 부터 ${placement.w}×${placement.h}`,
    "",
    "복원한 뒤에도 Ctrl+Z 로 되돌릴 수 있습니다.",
  ].join("\n");
}

export function structurePlacementMenuItems(
  request: OpenStructurePlacementContextMenuRequest,
  placement: StructurePlacement,
): readonly MapContextMenuItem[] {
  const project = store.getCurrent();
  const map = project.maps[request.mapId];
  const kit = kitFor(request.mapId, placement);
  const orphan = kit === undefined;
  const kitLabel = kit?.name ?? placement.kitId;
  const placements = map ? structurePlacementsOf(map) : [];
  const canFront = !orphan && structureReorderPlan(placements, placement.id, "front") !== null;
  const canBack = !orphan && structureReorderPlan(placements, placement.id, "back") !== null;
  const needsRestamp = Boolean(map && kit && structurePlacementNeedsRestamp(map, placement, kit));
  const eventAnchor = map
    ? resolvePlacementEventAnchor(map, placement, kit, { x: request.x, y: request.y })
    : null;
  const state = editorState.get();
  const alreadySelected = isObjectEditMode(state) && state.selectedStructureId === placement.id;

  const items: MapContextMenuItem[] = [];

  // 1) 기물 배치 조작 묶음 (기물 모드 액션 바와 일관)
  if (!alreadySelected) {
    items.push({
      action: () => selectPlacementInObjectMode(placement.id),
      icon: "select",
      id: "structure-select",
      label: "기물 선택 (이동)",
      testId: "structure-placement-select",
    });
  }
  items.push({
    action: () => runDuplicate(request.mapId, placement.id),
    disabled: orphan,
    icon: "copy",
    id: "structure-duplicate",
    label: "복제",
    shortcut: "Ctrl+D",
    testId: "structure-placement-duplicate",
  });
  if (canFront) {
    items.push({
      action: () => runReorder(request.mapId, placement.id, "front"),
      icon: "layers",
      id: "structure-front",
      label: "앞으로 보내기",
      testId: "structure-placement-front",
    });
  }
  if (canBack) {
    items.push({
      action: () => runReorder(request.mapId, placement.id, "back"),
      icon: "layers",
      id: "structure-back",
      label: "뒤로 보내기",
      testId: "structure-placement-back",
    });
  }
  items.push({
    action: () => runUnpack(request.mapId, placement.id),
    icon: "grid",
    id: "structure-unpack",
    label: "타일로 풀기",
    testId: "structure-placement-unpack",
  });

  // 2) 현대 기물 편집 · AI 변형 · 상호작용 이벤트
  items.push({
    action: () => void openObjectEditor(request.mapId, placement, { x: request.x, y: request.y }),
    disabled: orphan,
    icon: "database",
    id: "structure-edit-kit",
    label: orphan ? `기물 편집 (삭제됨: ${kitLabel})` : `기물 편집 — ${kitLabel}`,
    separatorBefore: true,
    testId: "structure-placement-edit-kit",
  });
  if (!orphan && kit) {
    items.push({
      action: () => void runAiWorkshopVariant(request.mapId, kit),
      icon: "spark",
      id: "structure-ai-variant",
      label: "AI로 변형 / 다시 그리기...",
      testId: "structure-placement-ai-variant",
    });
  }
  if (eventAnchor) {
    items.push({
      action: () => void runPlacementEvent(request.mapId, placement.id, { x: request.x, y: request.y }),
      icon: "event",
      id: "structure-event",
      label: eventAnchor.existingEvent ? "연결된 이벤트 편집..." : "상호작용 이벤트 붙이기...",
      testId: "structure-placement-event",
    });
  }
  if (needsRestamp) {
    items.push({
      action: () => void runRestamp(request.mapId, placement),
      icon: "rectangle",
      id: "structure-restamp",
      label: "원래 모습으로 복원",
      testId: "structure-placement-restamp",
    });
  }

  // 3) 삭제 · 스포이트
  items.push({
    action: () => runErase(request.mapId, placement),
    icon: "eraser",
    id: "structure-erase",
    label: "기물 삭제",
    separatorBefore: true,
    shortcut: "Del",
    testId: "structure-placement-erase",
  });
  items.push({
    action: () => request.onPickTile(),
    icon: "dropper",
    id: "structure-pick-tile",
    label: "이 타일 스포이트",
    testId: "structure-placement-pick-tile",
  });

  return items;
}

/**
 * 배치를 덮은 칸이면 메뉴를 열고 true. 아니면 아무것도 하지 않고 false —
 * 호출자(EditScene)가 기존 스포이트 동작을 그대로 이어간다.
 */
export function openStructurePlacementContextMenu(request: OpenStructurePlacementContextMenuRequest): boolean {
  const placement = structurePlacementForTarget(request);
  if (!placement) return false;
  const map = store.getCurrent().maps[request.mapId];
  if (!map) return false;
  openMapContextMenu({
    items: structurePlacementMenuItems(request, placement),
    mapId: request.mapId,
    mapName: `${map.name} 기물 (${placement.x},${placement.y})`,
    point: request.point,
  });
  return true;
}

function selectPlacementInObjectMode(placementId: string): void {
  const currentTool = editorState.get().tool;
  editorState.set({
    ...editSurfacePatch("objects"),
    ...(currentTool === "relief" || currentTool === "eyedropper" ? { tool: "paint" } : {}),
    activePaletteStamp: null,
    activeInteractivePropId: null,
    selectedStructureId: placementId,
  });
}

function runDuplicate(mapId: MapId, placementId: string): void {
  const result = duplicateStructureObject(mapId, placementId);
  if (!result.ok) {
    if (result.message) toast(result.message, "error");
    return;
  }
  const currentTool = editorState.get().tool;
  editorState.set({
    ...editSurfacePatch("objects"),
    ...(currentTool === "relief" || currentTool === "eyedropper" ? { tool: "paint" } : {}),
    activePaletteStamp: null,
    activeInteractivePropId: null,
    selectedStructureId: result.placementId,
  });
  if (result.message) toast(result.message, "ok");
}

function runReorder(mapId: MapId, placementId: string, direction: "front" | "back"): void {
  const result = reorderStructureObject(mapId, placementId, direction);
  if (!result.ok) {
    if (result.message) toast(result.message, "error");
    return;
  }
  if (result.message) toast(result.message, "ok");
}

function runUnpack(mapId: MapId, placementId: string): void {
  const result = unpackStructureObject(mapId, placementId);
  if (!result.ok) {
    if (result.message) toast(result.message, "error");
    return;
  }
  if (editorState.get().selectedStructureId === placementId) {
    editorState.set({ selectedStructureId: null });
  }
  if (result.message) toast(result.message, "ok");
}

async function runRestamp(mapId: MapId, placement: StructurePlacement): Promise<void> {
  if (!canEditMap(mapId)) {
    toast(mapEditLockNotice(mapId), "error");
    return;
  }
  const result = await restampStructurePlacement(mapId, placement.id, {
    confirmOverpaint: ({ placement: target, kit }) =>
      showConfirm({
        title: "기물 원래 모습으로 복원",
        message: overpaintConfirmMessage(target, kit),
        confirmLabel: "복원",
      }),
  });
  switch (result.kind) {
    case "restamped":
      toast(
        result.resized
          ? `기물을 복원했습니다 — 크기가 ${result.placement.w}×${result.placement.h} 로 바뀌어 좌상단을 유지했습니다.`
          : "기물을 원래 모습으로 복원했습니다.",
        "ok",
      );
      return;
    case "cancelled":
      return;
    case "kit-missing":
      toast(`기물 정의가 삭제돼 복원할 수 없습니다: ${result.kitId}. 삭제는 가능합니다.`, "error");
      return;
    case "out-of-bounds":
      toast(`기물이 커져서 맵 경계를 넘습니다 — 건너뛰었습니다 (${result.rect.w}×${result.rect.h} 필요).`, "error");
      return;
    case "blocked":
      toast(`기물이 커져서 이웃 기물 ${result.blockedBy.length}개와 부딪힙니다 — 건너뛰었습니다.`, "error");
      return;
    case "not-found":
      toast("기물 배치를 찾을 수 없습니다.", "error");
  }
}

function runErase(mapId: MapId, placement: StructurePlacement): void {
  if (!canEditMap(mapId)) {
    toast(mapEditLockNotice(mapId), "error");
    return;
  }
  const result = eraseStructurePlacement(mapId, placement.id);
  if (result.kind === "not-found") {
    toast("기물 배치를 찾을 수 없습니다.", "error");
    return;
  }
  if (editorState.get().selectedStructureId === placement.id) {
    editorState.set({ selectedStructureId: null });
  }
  toast(
    result.skipped > 0
      ? `기물을 지우고 ${result.restored}칸을 되돌렸습니다 — 나중에 찍은 기물이 덮은 ${result.skipped}칸은 그대로 뒀습니다.`
      : `기물을 지우고 ${result.restored}칸을 놓기 전 타일로 되돌렸습니다.`,
    "ok",
  );
}

/**
 * 현대 기물 편집 창은 **동적 import** 로 연다. 이 메뉴는 맵 캔버스(EditScene)가 정적으로 물고 있어서,
 * DB/공방 모듈을 정적으로 끌어오면 캔버스 모듈 그래프가 불필요하게 커진다.
 */
async function openObjectEditor(
  mapId: MapId,
  placement: StructurePlacement,
  clickedCell: { readonly x: number; readonly y: number },
): Promise<void> {
  const map = store.getCurrent().maps[mapId];
  if (!map) return;
  if (isRegisteredKit(mapId, placement.kitId)) {
    const { openStructureObjectEditor } = await import("@/editor/panels/structureObjectEditorDialog");
    openStructureObjectEditor({
      tilesetId: map.tilesetId,
      kitId: placement.kitId,
      mapId,
      placementId: placement.id,
      clickedCell,
    });
    return;
  }
  const { openDatabaseModal } = await import("@/editor/panels/databaseModal");
  openDatabaseModal("structureKits");
  toast("내장 기물은 직접 편집할 수 없습니다 — [부품 보관함] 탭에서 복제해 쓰세요.", "info");
}

async function runAiWorkshopVariant(mapId: MapId, kit: SectionStructureKitDef): Promise<void> {
  const map = store.getCurrent().maps[mapId];
  if (!map) return;
  const { openWorkshopForKitVariant } = await import("@/editor/panels/structureObjectEditorDialog");
  await openWorkshopForKitVariant(map.tilesetId, kit);
}

async function runPlacementEvent(
  mapId: MapId,
  placementId: string,
  clickedCell: { readonly x: number; readonly y: number },
): Promise<void> {
  const { openPlacementInteractionEvent } = await import("@/editor/panels/structureObjectEditorDialog");
  await openPlacementInteractionEvent(mapId, placementId, clickedCell);
}
