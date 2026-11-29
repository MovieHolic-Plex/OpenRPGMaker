import "@/styles/database/left-props-pane.css";
import { editorState } from "@/editor/editorState";
import { renderTileCellsToCanvas } from "@/editor/harnessSuggestion/kitRender";
import { filterProps, groupProps, PROP_CATEGORIES, propRecommendationContext, recommendProps, type PropCategoryId, type PropChoice, type PropRecommendation } from "@/editor/propRecommendations";
import { resolveCurrentMapId } from "@/editor/mapSelection";
import { selectInteractivePropBrush, selectPaletteStamp } from "@/editor/panels/tileToolbarActions";
import { createInteractivePropStripPreview } from "@/editor/panels/eventEditor/interactivePropPicker";
import {
  INTERACTIVE_PROP_CATEGORIES,
  INTERACTIVE_PROP_CATEGORY_LABELS,
  INTERACTIVE_PROP_ERAS,
  INTERACTIVE_PROP_ERA_LABELS,
  INTERACTIVE_PROP_GENRES,
  INTERACTIVE_PROP_GENRE_LABELS,
  allInteractiveProps,
  interactivePropById,
  searchInteractiveProps,
  type InteractivePropCategory,
  type InteractivePropEra,
  type InteractivePropGenre,
} from "@/project/interactiveProps";
import { sourceTextOf } from "@/i18n";
import { isTileCellChange, store } from "@/project/store";
import type { TilesetDef } from "@/project/types";
import { el } from "@/util/dom";

const PAGE_SIZE = 6;
/** 카드 한 줄 높이(그림 76 + 이름·여백) 근사 — 첫 페이지를 패널 높이만큼 채우는 데만 쓴다. */
const CARD_ROW_PX = 132;

/** 첫 페이지 크기: 6장 고정 대신 패널이 보이는 높이를 채우는 만큼(두 줄 격자). */
function pageSizeFor(pane: HTMLElement): number {
  const height = pane.clientHeight || 0;
  const rows = Math.ceil(height / CARD_ROW_PX) + 1;
  return Math.max(PAGE_SIZE, rows * 2);
}

/** 이름 끝에 붙은 「1×1」 같은 크기와 모든 카드가 같은 앞말(「버들항 소품」)은 화면 이름에서 뺀다 — 전체 이름은 title 에 남는다. */
function displayName(name: string, width: number, height: number, prefix: string): string {
  let shown = name.replace(new RegExp(`\\s*${width}\\s*[×x]\\s*${height}$`), "");
  if (prefix && shown.startsWith(prefix) && shown.length > prefix.length) shown = shown.slice(prefix.length).trim();
  return shown || name;
}

/** 목록의 모든 이름이 공유하는 앞 낱말(공백 단위). 한 장뿐이면 빼지 않는다. */
function commonWordPrefix(names: readonly string[]): string {
  if (names.length < 2) return "";
  const split = names.map((n) => n.split(/\s+/));
  const out: string[] = [];
  for (let i = 0; i < split[0]!.length - 1; i += 1) {
    const word = split[0]![i]!;
    if (split.every((words) => words.length > i + 1 && words[i] === word)) out.push(word);
    else break;
  }
  return out.join(" ");
}

/** The activity bar's quick picker shares the existing object catalogs and stamp painter. */
export function createLeftPropsPane(): { root: HTMLElement; show(): void; dispose(): void } {
  const root = el("section", { class: "left-props-pane", attrs: { "aria-label": "기물" }, dataset: { testid: "left-props-pane" } });
  let tileset: TilesetDef | undefined;
  let contextKey = "";
  let choices: readonly PropRecommendation[] = [];
  let visibleCount = PAGE_SIZE;
  let category: "recommended" | "all" | PropCategoryId = "recommended";
  let paneTab: "tileset" | "interactive" = "tileset";
  let interactiveEra: "all" | InteractivePropEra = "all";
  let interactiveGenre: "all" | InteractivePropGenre = "all";
  let interactiveCategory: "all" | InteractivePropCategory = "all";
  let interactiveQuery = "";
  let choseCategory = false;
  const openGroups = new Set<string>();
  let query = "";
  let categorySelect: HTMLSelectElement | null = null;
  let listTitle: HTMLElement | null = null;
  let resultCount: HTMLElement | null = null;
  let prefixNote: HTMLElement | null = null;
  let noResults: HTMLElement | null = null;
  let results: HTMLElement | null = null;
  let status: HTMLElement | null = null;
  let lastTileset: TilesetDef | undefined;
  let lastContext: string | null = null;
  let selectionKey: string | null = null;
  let queued = false;
  let disposed = false;

  function current() {
    const project = store.getCurrent();
    const mapId = resolveCurrentMapId();
    const map = mapId ? project.maps[mapId] : undefined;
    return { map, tileset: map ? project.tilesets[map.tilesetId] : undefined };
  }

  function clearForeignStamp(): void {
    const stamp = editorState.get().activePaletteStamp;
    const next = current();
    if (stamp?.source.tilesetId && (stamp.source.tilesetId !== next.tileset?.id
      || stamp.source.tileSize !== next.map?.tileSize || stamp.source.tileSize !== next.tileset?.tileSize)) {
      editorState.set({ activePaletteStamp: null });
    }
  }

  function selected(choice: PropChoice): boolean {
    const active = editorState.get().activePaletteStamp;
    return Boolean(active && choice && active.source.tilesetId === tileset?.id
      && (choice.stamp.origin === "curated" ? active.origin === "curated" && active.label === choice.name : active.kitId === choice.id));
  }

  function syncSelection(): void {
    if (root.hidden || !results || !status) return;
    if (paneTab === "interactive") {
      const activeId = editorState.get().activeInteractivePropId ?? "";
      if (selectionKey === `ip:${activeId}`) return;
      selectionKey = `ip:${activeId}`;
      for (const button of results.querySelectorAll<HTMLButtonElement>("[data-interactive-prop-id]")) {
        button.setAttribute("aria-pressed", String(button.dataset.interactivePropId === activeId));
      }
      const activeProp = interactivePropById(activeId || undefined, store.getCurrent());
      status.replaceChildren(
        ...(activeProp ? [el("strong", { attrs: { translate: "no" }, text: activeProp.name })] : []),
        el("span", { text: activeProp ? "맵을 클릭해 상호작용 오브젝트를 놓으세요." : "상호작용 오브젝트를 고른 뒤 맵을 클릭해 놓으세요." }),
      );
      return;
    }
    const active = choices.find(entry => selected(entry.choice))?.choice;
    const key = active?.id ?? "";
    if (selectionKey === key) return;
    selectionKey = key;
    for (const button of results.querySelectorAll<HTMLButtonElement>("[data-prop-id]")) {
      button.setAttribute("aria-pressed", String(button.dataset.propId === active?.id));
    }
    status.replaceChildren(
      ...(active ? [el("strong", { attrs: { translate: "no" }, text: active.name })] : []),
      el("span", { text: active ? "고른 기물을 맵에 놓으세요." : "기물을 고른 뒤 맵을 클릭해 놓으세요." }),
    );
  }

  function card(entry: PropRecommendation, prefix: string): HTMLButtonElement {
    const { choice } = entry;
    const stamp = choice.stamp;
    const sourceTileset = tileset!;
    const preview = renderTileCellsToCanvas({
      tileset: sourceTileset, widthTiles: stamp.width, heightTiles: stamp.height, cells: stamp.cells,
      scale: Math.min(3, 72 / (16 * Math.max(stamp.width, stamp.height))),
      backgroundTile: null, transparentBackground: true,
    });
    preview.setAttribute("aria-hidden", "true");
    return el("button", {
      class: "left-props-card",
      attrs: { type: "button", "aria-pressed": String(selected(choice)) },
      dataset: { testid: "left-props-card", propId: choice.id },
      children: [
        el("span", { class: "left-props-preview", children: [preview] }),
        el("span", { class: "left-props-name", attrs: { translate: "no", title: choice.name }, text: choice.beodeul ? choice.name : displayName(choice.name, stamp.width, stamp.height, prefix) }),
        el("span", { class: "left-props-size", text: `${stamp.width}×${stamp.height}` }),
        // 모든 카드가 같은 「이 칩셋에서 사용」을 달던 줄은 뺀다 — 장소에 맞는 것만 따로 알린다.
        ...(entry.matchesPlace ? [el("span", { class: "left-props-reason", text: "장소에 어울림" })] : []),
      ],
      on: { click: () => {
        // A stale button must never select a stamp from a different map's chipset.
        if (current().tileset !== sourceTileset) return;
        if (selected(choice)) {
          editorState.set({ activePaletteStamp: null });
          return;
        }
        if (editorState.get().layer === "event") editorState.set({ layer: stamp.cells[0]!.layer });
        selectPaletteStamp(choice.stamp);
      } },
    }) as HTMLButtonElement;
  }

  function groupSection({ group, entries }: ReturnType<typeof groupProps>["groups"][number], searching: boolean): HTMLDetailsElement {
    const grid = el("div", { class: "left-props-grid" });
    const body = el("div", { class: "left-props-group-body" });
    let count = 0;
    const more = el("button", {
      class: "btn left-props-more", attrs: { type: "button" }, text: "다른 기물 더 보기",
      on: { click: appendPage },
    });
    function appendPage() {
      grid.append(...entries.slice(count, count + PAGE_SIZE).map(entry => card(entry, "")));
      count += PAGE_SIZE;
      more.hidden = count >= entries.length;
    }
    // 접힌 묶음도 무엇이 들었는지 보이게 — 머리에 앞 기물 세 개를 작은 그림으로 단다(글자 목록만으로는 고를 수 없다).
    const thumbs = el("span", {
      class: "left-props-group-thumbs", attrs: { "aria-hidden": "true" },
      children: entries.slice(0, 3).map(({ choice }) => {
        const stamp = choice.stamp;
        return renderTileCellsToCanvas({
          tileset: tileset!, widthTiles: stamp.width, heightTiles: stamp.height, cells: stamp.cells,
          scale: Math.min(1.5, 26 / (16 * Math.max(stamp.width, stamp.height))),
          backgroundTile: null, transparentBackground: true,
        });
      }),
    });
    const details = el("details", {
      class: "left-props-group", dataset: { propGroup: group.id },
      children: [el("summary", { children: [
        el("span", { attrs: { translate: "no" }, text: group.labelKo }),
        " ",
        el("span", { class: "left-props-result-count", text: `(${entries.length})` }),
        thumbs,
      ] }), body],
      on: { toggle: () => {
        if (!results?.contains(details)) return;
        if (details.open && !count) appendPage();
        if (searching) return;
        if (details.open) openGroups.add(group.id);
        else openGroups.delete(group.id);
      } },
    });
    body.append(grid, more);
    details.open = searching || openGroups.has(group.id);
    // 닫히면 머리 그림을 보이고, 열면 아래 카드가 같은 그림이라 감춘다.
    thumbs.hidden = details.open;
    details.addEventListener("toggle", () => { thumbs.hidden = details.open; });
    if (details.open) appendPage();
    return details;
  }

  function fillGrid(): void {
    const filtered = filterProps(choices, category === "recommended" || category === "all" ? undefined : category, query);
    const { groups, ungrouped } = category === "all" ? groupProps(filtered) : { groups: [], ungrouped: filtered };
    const shown = ungrouped.slice(0, visibleCount);
    const prefix = commonWordPrefix(shown.filter(entry => !entry.choice.beodeul).map(entry => entry.choice.name));
    results?.replaceChildren(...groups.map(group => groupSection(group, Boolean(query.trim()))),
      ...(shown.length ? [el("div", {
        class: "left-props-grid", attrs: { role: "group", "aria-label": "기물 목록" },
        children: shown.map(entry => card(entry, prefix)),
      })] : []));
    if (prefixNote) {
      prefixNote.hidden = !prefix;
      prefixNote.replaceChildren(...(prefix ? [
        el("span", { text: "공통 이름 앞부분" }), " ",
        el("span", { attrs: { translate: "no" }, text: prefix }),
      ] : []));
    }
    if (categorySelect) {
      categorySelect.value = category;
      categorySelect.title = sourceTextOf(categorySelect.selectedOptions[0]);
    }
    if (listTitle) listTitle.textContent = category === "recommended" ? "이 맵에 어울리는 기물"
      : PROP_CATEGORIES.find(kind => kind.id === category)?.label ?? "기물 목록";
    if (resultCount) resultCount.textContent = `(${filtered.length})`;
    if (noResults) noResults.hidden = filtered.length !== 0;
    const more = root.querySelector<HTMLButtonElement>("[data-testid='left-props-more']");
    if (more) more.hidden = visibleCount >= ungrouped.length;
    selectionKey = null;
    syncSelection();
  }

  function render(): void {
    if (root.hidden || disposed) return;
    const next = current();
    const key = `${paneTab}|${next.map ? `${next.map.id}|${next.map.width}x${next.map.height}|${next.map.tileSize}|${propRecommendationContext(next.map)}` : ""}`;
    if (next.tileset === lastTileset && key === lastContext) { syncSelection(); return; }
    lastTileset = tileset = next.tileset;
    lastContext = key;
    if (contextKey !== key) visibleCount = pageSizeFor(root);
    contextKey = key;
    results = status = null;
    if (!next.map || !tileset) {
      root.replaceChildren(el("p", { class: "left-props-empty", text: "맵을 열면 이 맵에서 쓸 기물을 볼 수 있습니다." }));
      return;
    }

    const tabBar = el("div", {
      class: "left-props-tabs",
      dataset: { testid: "left-props-tabs" },
      children: [
        el("button", {
          class: "btn small",
          attrs: { type: "button", "aria-pressed": String(paneTab === "tileset") },
          dataset: { testid: "left-props-tab-tileset" },
          text: "칩셋 기물",
          on: { click: () => { if (paneTab !== "tileset") { paneTab = "tileset"; selectInteractivePropBrush(null); render(); } } },
        }),
        el("button", {
          class: "btn small",
          attrs: { type: "button", "aria-pressed": String(paneTab === "interactive") },
          dataset: { testid: "left-props-tab-interactive" },
          text: `상호작용 (${allInteractiveProps(store.getCurrent()).length})`,
          on: { click: () => { if (paneTab !== "interactive") { paneTab = "interactive"; editorState.set({ activePaletteStamp: null }); render(); } } },
        }),
      ],
    });
    tabBar.style.display = "flex";
    tabBar.style.gap = "6px";
    tabBar.style.marginBottom = "8px";

    if (paneTab === "interactive") {
      const eraSelect = el("select", {
        attrs: { "aria-label": "시대" },
        dataset: { testid: "left-interactive-era" },
        children: [
          el("option", { value: "all", text: `전체 시대 (${allInteractiveProps(store.getCurrent()).length})` }),
          ...INTERACTIVE_PROP_ERAS.map((era) => el("option", { value: era, text: INTERACTIVE_PROP_ERA_LABELS[era] })),
        ],
        on: { change: () => { interactiveEra = eraSelect.value as typeof interactiveEra; fillInteractiveGrid(); } },
      }) as HTMLSelectElement;
      eraSelect.value = interactiveEra;

      const genreSelect = el("select", {
        attrs: { "aria-label": "장르" },
        dataset: { testid: "left-interactive-genre" },
        children: [
          el("option", { value: "all", text: "전체 장르" }),
          ...INTERACTIVE_PROP_GENRES.map((g) => el("option", { value: g, text: INTERACTIVE_PROP_GENRE_LABELS[g] })),
        ],
        on: { change: () => { interactiveGenre = genreSelect.value as typeof interactiveGenre; fillInteractiveGrid(); } },
      }) as HTMLSelectElement;
      genreSelect.value = interactiveGenre;

      const catSelect = el("select", {
        attrs: { "aria-label": "기능 카테고리" },
        dataset: { testid: "left-interactive-category" },
        children: [
          el("option", { value: "all", text: "전체 카테고리" }),
          ...INTERACTIVE_PROP_CATEGORIES.map((c) => el("option", { value: c, text: INTERACTIVE_PROP_CATEGORY_LABELS[c] })),
        ],
        on: { change: () => { interactiveCategory = catSelect.value as typeof interactiveCategory; fillInteractiveGrid(); } },
      }) as HTMLSelectElement;
      catSelect.value = interactiveCategory;

      const iSearch = el("input", {
        attrs: { type: "search", "aria-label": "상호작용 오브젝트 검색", placeholder: "공포, 밀기문, 항아리, 숨기…", autocomplete: "off" },
        value: interactiveQuery,
        dataset: { testid: "left-interactive-search" },
        on: { input: () => { interactiveQuery = iSearch.value; fillInteractiveGrid(); } },
      }) as HTMLInputElement;

      listTitle = el("h3", { class: "left-props-title", text: "상호작용 오브젝트" });
      resultCount = el("span", { class: "left-props-result-count", attrs: { translate: "no" } });
      noResults = el("p", { class: "left-props-empty", text: "검색 결과가 없습니다." });
      results = el("div", { class: "left-props-results" });
      status = el("div", { class: "left-props-selection", attrs: { "aria-live": "polite" }, dataset: { testid: "left-props-selection" } });

      function fillInteractiveGrid(): void {
        const list = searchInteractiveProps({
          query: interactiveQuery,
          era: interactiveEra === "all" ? undefined : interactiveEra,
          genre: interactiveGenre === "all" ? undefined : interactiveGenre,
          category: interactiveCategory === "all" ? undefined : interactiveCategory,
        }, store.getCurrent());
        if (resultCount) resultCount.textContent = `(${list.length})`;
        if (noResults) noResults.hidden = list.length !== 0;
        const activeId = editorState.get().activeInteractivePropId;
        results?.replaceChildren(
          ...(list.length ? [el("div", {
            class: "left-props-grid",
            attrs: { role: "group", "aria-label": "상호작용 오브젝트 목록" },
            children: list.map((prop) => el("button", {
              class: "left-props-card",
              attrs: { type: "button", "aria-pressed": String(activeId === prop.id), title: `${prop.name} (${prop.id})` },
              dataset: { testid: `left-interactive-card-${prop.id}`, interactivePropId: prop.id },
              children: [
                el("span", { class: "left-props-preview", children: [createInteractivePropStripPreview(prop, { animate: false })] }),
                el("span", { class: "left-props-name", attrs: { translate: "no" }, text: prop.name }),
                el("span", { class: "left-props-size", text: `${INTERACTIVE_PROP_ERA_LABELS[prop.era]} · ${prop.category ? INTERACTIVE_PROP_CATEGORY_LABELS[prop.category] : prop.playback}` }),
              ],
              on: { click: () => {
                const cur = editorState.get().activeInteractivePropId;
                selectInteractivePropBrush(cur === prop.id ? null : prop.id);
              } },
            })),
          })] : []),
        );
        selectionKey = null;
        syncSelection();
      }

      root.replaceChildren(
        el("header", { class: "left-props-head", children: [el("h2", { text: "기물" }), el("span", { class: "left-props-map", children: [el("span", { class: "left-props-map-label", text: "맵:" }), " ", el("span", { attrs: { translate: "no" }, text: next.map.name })] })] }),
        tabBar,
        el("div", { class: "left-props-browser", children: [
          el("label", { children: [el("span", { text: "오브젝트 검색" }), iSearch] }),
          el("label", { children: [el("span", { text: "시대" }), eraSelect] }),
          el("label", { children: [el("span", { text: "장르" }), genreSelect] }),
          el("label", { children: [el("span", { text: "카테고리" }), catSelect] }),
        ] }),
        el("div", { class: "left-props-results-head", children: [listTitle, resultCount] }),
        noResults,
        results,
        status,
      );
      fillInteractiveGrid();
      return;
    }

    choices = recommendProps(next.map, tileset);
    const available = PROP_CATEGORIES.filter(kind => choices.some(entry => entry.choice.category === kind.id));
    if (!choseCategory) category = query.trim() || choices.some(entry => entry.choice.beodeul) ? "all" : "recommended";
    if (category !== "recommended" && category !== "all" && !available.some(kind => kind.id === category)) category = "all";
    categorySelect = el("select", {
      attrs: { "aria-label": "기물 종류" }, dataset: { testid: "left-props-category" },
      children: [{ id: "recommended", label: "맵 추천" }, { id: "all", label: "전체 종류" }, ...available]
        .map(({ id, label }) => el("option", { value: id, attrs: { title: label }, text: label })),
      on: { change: () => {
        choseCategory = true;
        category = categorySelect!.value as typeof category;
        visibleCount = pageSizeFor(root);
        root.scrollTop = 0;
        fillGrid();
      } },
    });
    const search = el("input", {
      attrs: { type: "search", "aria-label": "기물 검색", placeholder: "의자, 침대, 나무…", autocomplete: "off" },
      value: query, dataset: { testid: "left-props-search" },
      on: { input: () => {
        query = search.value;
        // Starting a search reaches all objects, including those beyond the six recommendations.
        category = "all";
        visibleCount = pageSizeFor(root);
        fillGrid();
      } },
    });
    listTitle = el("h3", { class: "left-props-title" });
    resultCount = el("span", { class: "left-props-result-count", attrs: { translate: "no" } });
    prefixNote = el("p", { class: "left-props-prefix", dataset: { testid: "left-props-prefix" } });
    noResults = el("p", { class: "left-props-empty", text: "검색 결과가 없습니다.", dataset: { testid: "left-props-no-results" } });
    results = el("div", { class: "left-props-results" });
    status = el("div", { class: "left-props-selection", attrs: { "aria-live": "polite" }, dataset: { testid: "left-props-selection" } });
    root.replaceChildren(
      el("header", { class: "left-props-head", children: [el("h2", { text: "기물" }), el("span", { class: "left-props-map", children: [el("span", { class: "left-props-map-label", text: "맵:" }), " ", el("span", { attrs: { translate: "no" }, text: next.map.name })] })] }),
      tabBar,
      el("div", { class: "left-props-context", children: [el("span", { text: "현재 맵의 칩셋" }), el("strong", { attrs: { translate: "no" }, text: tileset.name })] }),
      ...(choices.length ? [
        el("div", { class: "left-props-browser", children: [
          el("label", { children: [el("span", { text: "기물 검색" }), search] }),
          el("label", { children: [el("span", { text: "종류별로 보기" }), categorySelect] }),
        ] }),
        el("div", { class: "left-props-results-head", children: [listTitle, resultCount] }), prefixNote, noResults, results, el("button", {
        class: "btn left-props-more", attrs: { type: "button" }, text: "다른 기물 더 보기", dataset: { testid: "left-props-more" },
        on: { click: () => { visibleCount += pageSizeFor(root); fillGrid(); } },
      }), status] : [el("p", { class: "left-props-empty", text: "이 칩셋에는 등록된 기물이 없습니다. 자료집의 구조물에서 기물을 등록할 수 있습니다." })]),
    );
    fillGrid();
  }

  function schedule(): void {
    if (root.hidden || queued || disposed) return;
    queued = true;
    const run = () => { queued = false; render(); };
    if (typeof requestAnimationFrame === "function") requestAnimationFrame(run);
    else queueMicrotask(run);
  }
  const unsubscribeEditor = editorState.subscribe(() => { clearForeignStamp(); schedule(); });
  const unsubscribeStore = store.subscribe((_project, change) => { clearForeignStamp(); if (!isTileCellChange(change)) schedule(); });
  return { root, show: render, dispose: () => { disposed = true; unsubscribeEditor(); unsubscribeStore(); } };
}
