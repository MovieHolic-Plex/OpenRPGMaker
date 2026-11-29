// editor/objectEditMode.ts
// 레이어 전환 「바닥 / 기물 / 이벤트」 중 기물 칸의 뜻을 한곳에서 판정한다.
//
// 내부 레이어 이름은 그대로 upper 다(저장 데이터·런타임·AI 도구가 모두 upper 를 쓴다). 사람에게 보이는
// 「기물」은 그 upper 위에서 **찍힌 기물 하나를 단위로** 고치는 방식이고, 예전처럼 칸마다 칠하는 방식은
// 「타일 · 고급」(upperEditUnit = "tile")으로 남긴다. 바닥 레이어 칠하기는 이 판정과 무관하게 그대로다.

import type { EditorState } from "@/editor/editorState";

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
