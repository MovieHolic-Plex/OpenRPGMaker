// editor/objectEditMode.ts
// 레이어 전환 「바닥 / 기물 / 이벤트」 중 기물 칸의 뜻을 한곳에서 판정한다.
//
// 레이어 전환은 「지형 | 바닥 | 상위 | 기물 | 이벤트」다. 바닥·상위는 예전 그대로 칸마다 칠하는 타일 층이고,
// 「기물」은 그 두 층의 타일 묶음(찍힌 배치 하나)을 **단위로** 고르고 옮기는 보기다. 내부 레이어는 upper 를
// 그대로 쓰고(저장 데이터·런타임·AI 도구가 upper 를 쓴다) upperEditUnit 이 상위(tile)와 기물(object)을 가른다.

import type { EditorState, Layer } from "@/editor/editorState";

/** 레이어 전환 줄의 한 칸. 「objects」(기물)는 저장 레이어가 아니라 upper 층의 기물 단위 보기다. */
export type EditSurface = Layer | "objects";

/** 지금 켜져 보일 전환 칸. */
export function editSurfaceOf(state: Pick<EditorState, "layer"> & Partial<Pick<EditorState, "upperEditUnit">>): EditSurface {
  return state.layer === "upper" && state.upperEditUnit === "object" ? "objects" : state.layer;
}

/** 전환 칸 하나를 고를 때 바꿀 상태(도구는 부르는 쪽이 정한다). */
export function editSurfacePatch(surface: EditSurface): Pick<EditorState, "layer"> & Partial<Pick<EditorState, "upperEditUnit" | "selectedStructureId" | "activeInteractivePropId">> {
  if (surface === "objects") return { layer: "upper", upperEditUnit: "object" };
  if (surface === "upper") return { layer: "upper", upperEditUnit: "tile", selectedStructureId: null, activeInteractivePropId: null };
  return { layer: surface, selectedStructureId: null };
}

type ObjectModeInput = Pick<EditorState, "layer" | "upperEditUnit" | "tool">;

/** 지금 캔버스·팔레트가 기물 단위로 움직이는가. 지형 붓·스포이트를 쥐고 있으면 그 도구가 이긴다. */
export function isObjectEditMode(state: ObjectModeInput): boolean {
  return state.layer === "upper" && state.upperEditUnit === "object" && state.tool !== "relief" && state.tool !== "eyedropper";
}

/** 기물 패널에서 놓을 것을 골라 둔 상태 — 그때 맵 클릭은 고르기가 아니라 놓기다. */
export function objectPlacementArmed(state: Pick<EditorState, "activePaletteStamp" | "activeInteractivePropId">): boolean {
  return state.activePaletteStamp !== null || state.activeInteractivePropId !== null;
}

/** 기물 모드의 맵 왼쪽 클릭이 무엇을 하는가. */
export function objectModePointerIntent(
  state: ObjectModeInput & Pick<EditorState, "activePaletteStamp" | "activeInteractivePropId">,
): "none" | "place" | "select" {
  if (!isObjectEditMode(state)) return "none";
  return objectPlacementArmed(state) ? "place" : "select";
}
