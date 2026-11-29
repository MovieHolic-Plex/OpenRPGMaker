// 기물 칸의 「타일 · 고급」 토글 — 기물 단위(기본)와 칸 단위 칠하기(예전 상위 레이어)를 오간다.
// 바닥 레이어 칠하기와는 무관하다: 바닥은 늘 칸 단위 타일 팔레트다.

import "@/styles/shell/upper-edit-unit-toggle.css";
import { editorState } from "@/editor/editorState";
import { buildSvgIcon } from "@/editor/panels/tileToolbarIcons";
import { el } from "@/util/dom";

const GRID_ICON = [
  { tag: "rect", attrs: { x: "4", y: "4", width: "14", height: "14", rx: "1.5" } },
  { tag: "path", attrs: { d: "M4 8.7h14M4 13.3h14M8.7 4v14M13.3 4v14" } },
] as const;

export function makeUpperEditUnitToggle(): HTMLButtonElement {
  const tileMode = editorState.get().upperEditUnit === "tile";
  const button = el("button", {
    class: "upper-edit-unit-toggle",
    attrs: {
      type: "button",
      "aria-pressed": String(tileMode),
      title: tileMode
        ? "칸 단위로 칠하는 중 — 끄면 기물을 통째로 고르고 옮깁니다"
        : "기물 칸을 칸마다 칠하기(고급) — 켜면 칩셋 타일 팔레트가 열립니다",
    },
    dataset: { testid: "upper-edit-unit-toggle" },
    children: [el("span", { text: "타일 · 고급" })],
    on: {
      click: () => {
        const toTile = editorState.get().upperEditUnit !== "tile";
        // 칸 단위로 가면 기물 패널에서 무장해 둔 상호작용 소품 붓은 내려놓는다(타일 붓과 동시에 쥐지 않게).
        editorState.set({ upperEditUnit: toTile ? "tile" : "object", selectedStructureId: null, ...(toTile ? { activeInteractivePropId: null } : {}) });
      },
    },
  }) as HTMLButtonElement;
  button.prepend(buildSvgIcon(GRID_ICON));
  return button;
}
