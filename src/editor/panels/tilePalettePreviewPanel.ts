import { TILE_SIZE } from "@/assets/bundled";
import { clusterAssistCopy, toggleClusterAssistMode } from "@/editor/clusterAssistRecovery";
import { editorState } from "@/editor/editorState";
import {
  favoriteTilesSnapshot,
  isAutoConnectCandidate,
  selectUsedLocation,
  similarTilesForTile,
  usedLocationsForTile,
} from "@/editor/panels/tileBrushTools";
import type { PaletteStamp } from "@/editor/tilePaletteStamp";
import { tilesetTileBackgroundStyle } from "@/editor/tilesetImage";
import { tileDisplayLabelForIndex } from "@/project/defaults/chipsetMapping";
import { store } from "@/project/store";
import type { TilesetDef } from "@/project/types";
import { el } from "@/util/dom";

const CHIPSET_CELL_SIZE = TILE_SIZE * 2;

const TOGGLE_ON_ICON = '<svg class="tile-brush-toggle-mark" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false"><path d="M3.5 8.5l3 3 6-7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const TOGGLE_OFF_ICON = '<svg class="tile-brush-toggle-mark" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false"><rect x="3" y="3" width="10" height="10" rx="2" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>';

/**
 * 이름이 바뀌지 않는 켜고 끄기 단추. 보이는 글자 = 접근 이름(「이웃 연결」)이고 상태는 aria-pressed 와 표시(체크)가 말한다.
 * 예전 칩은 글자에 상태(자동/수동)를, aria-label 에 반대 동작(…켜기)을 넣어 둘이 엇갈렸다.
 */
function brushToggle(label: string, on: boolean, title: string, testid: string, onClick: () => void): HTMLElement {
  const button = el("button", {
    class: "btn tile-brush-chip tile-brush-toggle" + (on ? " active" : ""),
    html: on ? TOGGLE_ON_ICON : TOGGLE_OFF_ICON,
    attrs: { type: "button", title, "aria-pressed": String(on) },
    dataset: { testid },
    on: { click: onClick },
  });
  button.append(el("span", { class: "tile-brush-toggle-label", text: label }));
  return button;
}

export type TileBrushAssistModel = {
  readonly autoConnectMode: boolean;
  readonly clusterAssistMode: boolean;
  readonly mapId: string;
  readonly onSelectTile: (tile: number) => void;
  readonly rerender: () => void;
  readonly selectedTile: number;
  readonly tileset: TilesetDef;
};

export function makePaletteStampStatus(stamp: PaletteStamp | null, rerender: () => void): HTMLElement {
  const row = el("div", {
    class: "tile-brush-row palette-stamp-status" + (stamp ? "" : " hidden"),
    dataset: { testid: "palette-stamp-status" },
  });
  row.append(el("span", { class: "tile-brush-label", text: "끌어놓기" }));
  if (!stamp) return row;
  row.append(
    el("button", {
      class: "btn palette-stamp-clear",
      text: `${stamp.width}x${stamp.height}`,
      attrs: {
        title: "끌어놓은 팔레트 도장 지우기",
        "aria-label": "끌어놓은 팔레트 도장 지우기",
      },
      dataset: { testid: "palette-stamp-clear" },
      on: {
        click: () => {
          editorState.set({ activePaletteStamp: null });
          rerender();
        },
      },
    })
  );
  return row;
}

export function makeTileBrushAssistPanel(model: TileBrushAssistModel, includeControls = true): HTMLElement {
  const project = store.getCurrent();
  const map = project.maps[model.mapId];
  const favorites = favoriteTilesSnapshot().filter((tile) => tile >= 0 && tile < model.tileset.count);
  const similar = similarTilesForTile({ tileset: model.tileset, tile: model.selectedTile, limit: 8 });
  const used = map ? usedLocationsForTile({ map, tile: model.selectedTile, limit: 6 }) : [];
  const panel = el("div", { class: "tile-brush-assist", dataset: { testid: "tile-brush-assist" } });
  if (includeControls) {
    const controls = makeTileBrushAssistControls(model);
    panel.append(controls.modeRow, controls.clusterRow);
  }
  // 2글자 라벨(즐겨/유사/사용/주변)은 뜻이 전달되지 않았다 — 풀어 쓴다.
  panel.append(makeTileStrip("즐겨찾기", favorites, "favorite-tile-grid", "favorite-tile", model));
  panel.append(makeTileStrip("닮은 타일", similar, "similar-tile-grid", "similar-tile", model));
  panel.append(makeUsedLocations(model.mapId, used, model.rerender));
  panel.append(makeCurrentNeighborhoodSummary());
  return panel;
}

/** Always-visible brush controls; no similarity scoring or map usage scan. */
export function makeTileBrushAssistControls(model: TileBrushAssistModel): { modeRow: HTMLElement; clusterRow: HTMLElement } {
  const autoOn = model.autoConnectMode;
  const candidate = isAutoConnectCandidate(model.selectedTile, model.tileset);
  const modeRow = el("div", {
    class: "tile-brush-row tile-brush-mode-row",
    children: [
      brushToggle(
        "이웃 연결",
        autoOn,
        autoOn
          ? "이웃 연결 켜짐 — 이웃 지형까지 다시 검사해 이어 붙입니다."
          : "이웃 연결 꺼짐 — 일반 타일은 그대로 둡니다. 단 오토타일 브러시(흙길·모래·실내 366 등)는 항상 성형됩니다."
            + " 이것은 지형 연결만 끕니다 — 나무·벤치 같은 구조물의 짝 배치는 아래 「구조 보조」가 따로 정합니다.",
        "auto-connect-mode-toggle",
        () => {
          editorState.set({ autoConnectMode: !editorState.get().autoConnectMode });
          model.rerender();
        },
      ),
      el("span", {
        class: "tile-brush-hint",
        text: autoConnectHint(autoOn, candidate),
        dataset: { testid: "auto-connect-mode-hint" },
      }),
    ],
  });
  return { modeRow, clusterRow: makeClusterAssistRow(model) };
}

function autoConnectHint(autoOn: boolean, candidate: boolean): string {
  return candidate ? (autoOn ? "이웃 성형" : "오토타일 브러시(항상 성형)") : "이 타일 단독";
}

/** Selecting a tile changes the inline hint and auto-connect toggle even when the popup stays closed. */
export function syncTileBrushAssistSelection(root: HTMLElement, selectedTile: number, tileset: TilesetDef): void {
  const autoOn = editorState.get().autoConnectMode;
  const toggle = root.querySelector<HTMLElement>('[data-testid="auto-connect-mode-toggle"]');
  if (toggle) {
    const pressed = String(autoOn);
    if (toggle.getAttribute("aria-pressed") !== pressed) {
      toggle.setAttribute("aria-pressed", pressed);
      toggle.classList.toggle("active", autoOn);
      toggle.title = autoOn
        ? "이웃 연결 켜짐 — 이웃 지형까지 다시 검사해 이어 붙입니다."
        : "이웃 연결 꺼짐 — 일반 타일은 그대로 둡니다. 단 오토타일 브러시(흙길·모래·실내 366 등)는 항상 성형됩니다."
          + " 이것은 지형 연결만 끕니다 — 나무·벤치 같은 구조물의 짝 배치는 아래 「구조 보조」가 따로 정합니다.";
      const mark = toggle.querySelector(".tile-brush-toggle-mark");
      if (mark) mark.outerHTML = autoOn ? TOGGLE_ON_ICON : TOGGLE_OFF_ICON;
    }
  }
  const hint = root.querySelector<HTMLElement>('[data-testid="auto-connect-mode-hint"]');
  if (!hint) return;
  const text = autoConnectHint(autoOn, isAutoConnectCandidate(selectedTile, tileset));
  if (hint.textContent === text) return;
  if (hint.firstChild instanceof Text && hint.childNodes.length === 1) hint.firstChild.data = text;
  else hint.textContent = text;
}

/**
 * 구조 보조(hard 클러스터 동반 배치) 토글. 이웃 연결과 **다른 줄**에 있고 다른 말을 쓴다 —
 * 「이웃 연결: 수동」 하나가 두 가지를 다 끈다고 읽혀 사용자가 나무밑동을 손댈 수 없다고
 * 보고한 것이 이 분리의 이유다(OPRN-OUT-017).
 */
function makeClusterAssistRow(model: TileBrushAssistModel): HTMLElement {
  const on = model.clusterAssistMode;
  const copy = clusterAssistCopy(on);
  return el("div", {
    class: "tile-brush-row tile-brush-cluster-row",
    children: [
      brushToggle("구조 보조", on, copy.title, "cluster-assist-mode-toggle", () => {
        toggleClusterAssistMode();
        model.rerender();
      }),
      el("span", {
        class: "tile-brush-hint",
        text: copy.hint,
        dataset: { testid: "cluster-assist-mode-hint" },
      }),
    ],
  });
}

function makeTileStrip(
  label: string,
  tiles: readonly number[],
  testId: string,
  itemPrefix: string,
  model: TileBrushAssistModel
): HTMLElement {
  if (tiles.length === 0 && testId === "favorite-tile-grid") {
    return el("div", { class: "tile-brush-row hidden", dataset: { testid: testId } });
  }
  const row = el("div", { class: "tile-brush-row" });
  row.append(el("span", { class: "tile-brush-label", text: label }));
  const strip = el("div", { class: "tile-brush-strip", dataset: { testid: testId } });
  if (tiles.length === 0) {
    strip.append(el("span", { class: "tile-brush-empty", text: "없음" }));
  }
  for (const tile of tiles) {
    strip.append(
      el("button", {
        class: "quick-tile-cell tile-brush-mini-cell",
        attrs: {
          title: tileDisplayLabelForIndex(tile),
          "aria-label": tileDisplayLabelForIndex(tile),
          style: tilesetTileBackgroundStyle(model.tileset, tile, CHIPSET_CELL_SIZE),
        },
        dataset: { testid: `${itemPrefix}-${tile}` },
        on: {
          pointerdown: (event) => event.preventDefault(),
          click: (event) => {
            event.preventDefault();
            model.onSelectTile(tile);
          },
        },
      })
    );
  }
  row.append(strip);
  return row;
}

function makeUsedLocations(
  mapId: string,
  locations: ReturnType<typeof usedLocationsForTile>,
  rerender: () => void
): HTMLElement {
  if (locations.length === 0) {
    return el("div", { class: "tile-brush-row hidden", dataset: { testid: "used-location-list" } });
  }
  const row = el("div", { class: "tile-brush-row" });
  row.append(el("span", { class: "tile-brush-label", text: "이 맵에서 쓴 곳" }));
  const list = el("div", { class: "used-location-list", dataset: { testid: "used-location-list" } });
  if (locations.length === 0) {
    list.append(el("span", { class: "tile-brush-empty", text: "0" }));
  }
  for (const location of locations) {
    const label = `${location.layer === "lower" ? "L" : "U"} ${location.x},${location.y}`;
    list.append(
      el("button", {
        class: "btn used-location-button",
        text: label,
        attrs: { title: "현재 맵에서 이 타일을 쓰는 위치", "aria-label": label },
        dataset: { testid: `used-location-${location.layer}-${location.x}-${location.y}` },
        on: {
          click: () => {
            selectUsedLocation({ mapId, ...location });
            rerender();
          },
        },
      })
    );
  }
  row.append(list);
  return row;
}

function makeCurrentNeighborhoodSummary(): HTMLElement {
  const selection = editorState.get().selection;
  if (!selection) {
    return el("div", { class: "tile-brush-neighborhood hidden", dataset: { testid: "current-neighborhood-summary" } });
  }
  const text = selection ? `${selection.x},${selection.y} / ${selection.width}x${selection.height}` : "-";
  return el("div", {
    class: "tile-brush-neighborhood",
    children: [
      el("span", { class: "tile-brush-label", text: "선택 영역" }),
      el("span", { class: "tile-brush-neighborhood-value", text, dataset: { testid: "current-neighborhood-summary" } }),
    ],
  });
}
