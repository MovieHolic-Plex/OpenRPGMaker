// editor/panels/paletteKindToggle.ts
// 왼쪽 팔레트 맨 위의 「기물 | 타일」 두 칸. 위 레이어 전환(바닥·상위·기물)과 같은 상태(editorState)를 읽고 쓴다 —
// 따로 기억하는 팔레트 종류는 없다. 「타일」은 마지막으로 쓴 타일 층(바닥/상위)으로, 「기물」은 기물 보기로 간다.

import { editorState, type EditorState } from "@/editor/editorState";
import { editSurfaceOf, type EditSurface } from "@/editor/objectEditMode";
import { selectSidebarLayer } from "@/editor/panels/leftLayerSwitcher";
import { el } from "@/util/dom";

export const PALETTE_KIND_TOGGLE_TESTID = "palette-kind-toggle";

type ToggleState = Pick<EditorState, "layer" | "tool"> & Partial<Pick<EditorState, "upperEditUnit">>;

/** 이 상태에서 켜져 보일 칸. 이벤트·지형 붓에서는 두 칸 모두 해당하지 않는다(null → 숨김). */
export function paletteKindOf(state: ToggleState): "objects" | "tiles" | null {
  if (state.tool === "relief") return null;
  const surface = editSurfaceOf(state);
  if (surface === "objects") return "objects";
  return surface === "event" ? null : "tiles";
}

let lastTileSurface: Extract<EditSurface, "lower" | "upper"> = "lower";
let toggle: HTMLElement | null = null;

function paint(root: HTMLElement): void {
  const state = editorState.get();
  const surface = editSurfaceOf(state);
  if (state.tool !== "relief" && (surface === "lower" || surface === "upper")) lastTileSurface = surface;
  const kind = paletteKindOf(state);
  root.hidden = kind === null;
  for (const button of root.querySelectorAll<HTMLButtonElement>("button[data-kind]")) {
    button.setAttribute("aria-pressed", String(button.dataset.kind === kind));
  }
}

/** 하나만 만들어 팔레트 칸이 다시 그려질 때마다 옮겨 단다(상태 구독도 하나). */
export function paletteKindToggle(): HTMLElement {
  if (toggle) return toggle;
  const button = (kind: "objects" | "tiles", label: string, title: string): HTMLButtonElement => el("button", {
    class: "palette-kind-toggle-button",
    attrs: { type: "button", "aria-pressed": "false", title },
    dataset: { kind, testid: `palette-kind-${kind}` },
    text: label,
    on: { click: () => {
      if (paletteKindOf(editorState.get()) === kind) return;
      selectSidebarLayer(kind === "objects" ? "objects" : lastTileSurface);
    } },
  }) as HTMLButtonElement;
  const root = el("div", {
    class: "palette-kind-toggle",
    attrs: { role: "group", "aria-label": "팔레트" },
    dataset: { testid: PALETTE_KIND_TOGGLE_TESTID },
    children: [
      button("objects", "기물", "기물 — 바닥·상위 타일로 이뤄진 물건을 통째로 놓고 고치기"),
      button("tiles", "타일", "타일 — 바닥·상위 칸을 하나씩 칠하기"),
    ],
  });
  toggle = root;
  paint(root);
  editorState.subscribe(() => paint(root));
  return root;
}
