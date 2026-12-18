import "@/styles/database/left-props-pane.css";
import {
  BEODEUL_OBJECT_TILE_SIZE,
  beodeulObjectImageUrl,
  type BeodeulPlaceableObject,
} from "@/assets/beodeulPlaceableObjects";
import { withInlineAsset } from "@/assets/inlineAssetStore";
import { editorState } from "@/editor/editorState";
import { renderTileCellsToCanvas } from "@/editor/harnessSuggestion/kitRender";
import { filterProps, groupProps, propRecommendationContext, recommendProps, type PropChoice, type PropRecommendation } from "@/editor/propRecommendations";
import { resolveCurrentMapId } from "@/editor/mapSelection";
import { selectInteractivePropBrush, selectPaletteStamp } from "@/editor/panels/tileToolbarActions";
import { createInteractivePropStripPreview } from "@/editor/panels/eventEditor/interactivePropPicker";
import { searchInteractiveProps } from "@/project/interactiveProps";
import { isEventOnlyMapChange, isTileCellChange, store } from "@/project/store";
import type { TilesetDef } from "@/project/types";
import { el } from "@/util/dom";

const PAGE_SIZE = 6;
/** 상호작용 기물 묶음의 열림 기억 열쇠 — 칩셋 기물 묶음 id 와 겹치지 않는다. */
const INTERACTIVE_GROUP = "interactive";
/** 카드 한 줄 높이(그림 76 + 이름·여백) 근사 — 첫 페이지를 패널 높이만큼 채우는 데만 쓴다. */
const CARD_ROW_PX = 132;
const BEODEUL_THUMB_IMAGE_CACHE_LIMIT = 512;
const beodeulThumbImages = new Map<string, HTMLImageElement>();

function getBeodeulThumbImage(url: string): HTMLImageElement {
  const cached = beodeulThumbImages.get(url);
  if (cached) {
    beodeulThumbImages.delete(url);
    beodeulThumbImages.set(url, cached);
    return cached;
  }
  const image = new Image();
  image.decoding = "async";
  image.src = url;
  if (beodeulThumbImages.size >= BEODEUL_THUMB_IMAGE_CACHE_LIMIT) {
    const oldest = beodeulThumbImages.keys().next().value;
    if (oldest !== undefined) beodeulThumbImages.delete(oldest);
  }
  beodeulThumbImages.set(url, image);
  return image;
}

/**
 * `bd-object:*` 기물은 개별 PNG(`/assets/beodeul-objects/<id>.png`)가 원본이며, 타일셋 시트에는
 * 수천 장 이식 베이크가 끝난 뒤에야 들어간다. 카드를 펼칠 때 베이크를 기다리면 빈 흰 칸이 되므로
 * 개별 PNG 를 직접 로드해 로드 완료 즉시 캔버스에 그린다.
 */
function renderBeodeulObjectCanvas(
  beodeul: BeodeulPlaceableObject,
  widthTiles: number,
  heightTiles: number,
  scale: number,
): HTMLCanvasElement {
  const cellPx = BEODEUL_OBJECT_TILE_SIZE * scale;
  const canvas = document.createElement("canvas");
  canvas.width = Math.max(1, Math.round(widthTiles * cellPx));
  canvas.height = Math.max(1, Math.round(heightTiles * cellPx));
  const context = canvas.getContext("2d");
  if (!context) return canvas;
  context.imageSmoothingEnabled = false;
  const url = withInlineAsset(beodeulObjectImageUrl(beodeul));
  const paint = (image: HTMLImageElement): void => {
    context.clearRect(0, 0, canvas.width, canvas.height);
    context.imageSmoothingEnabled = false;
    const drawW = image.naturalWidth > 0 ? Math.min(canvas.width, Math.max(1, Math.round(image.naturalWidth * scale))) : canvas.width;
    const drawH = image.naturalHeight > 0 ? Math.min(canvas.height, Math.max(1, Math.round(image.naturalHeight * scale))) : canvas.height;
    context.drawImage(image, 0, 0, drawW, drawH);
    canvas.dataset.previewState = "ready";
  };
  const image = getBeodeulThumbImage(url);
  if (image.complete && image.naturalWidth > 0) {
    paint(image);
  } else {
    canvas.dataset.previewState = "pending";
    image.addEventListener("load", () => paint(image), { once: true });
    image.addEventListener("error", () => {
      if (beodeulThumbImages.get(url) === image) beodeulThumbImages.delete(url);
      canvas.dataset.previewState = "error";
    }, { once: true });
  }
  return canvas;
}

function renderPropPreviewCanvas(choice: PropChoice, sourceTileset: TilesetDef, scale: number): HTMLCanvasElement {
  if (choice.beodeul) {
    return renderBeodeulObjectCanvas(choice.beodeul, choice.stamp.width, choice.stamp.height, scale);
  }
  return renderTileCellsToCanvas({
    tileset: sourceTileset,
    widthTiles: choice.stamp.width,
    heightTiles: choice.stamp.height,
    cells: choice.stamp.cells,
    scale,
    backgroundTile: null,
    transparentBackground: true,
  });
}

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
  const openGroups = new Set<string>();
  let query = "";
  let noResults: HTMLElement | null = null;
  let results: HTMLElement | null = null;
  let ungroupedGrid: HTMLElement | null = null;
  let ungroupedEntries: readonly PropRecommendation[] = [];
  let ungroupedPrefix = "";
  let ungroupedShownCount = 0;
  let moreButton: HTMLButtonElement | null = null;
  let lastTileset: TilesetDef | undefined;
  let lastMapId: string | null = null;
  let lastContext: string | null = null;
  let selectionKey: string | null = null;
  let queued = false;
  let disposed = false;
  const deferredThumbs = new WeakMap<Element, () => void>();
  let thumbObserver: IntersectionObserver | null = null;

  function resetThumbObserver(): void {
    thumbObserver?.disconnect();
    thumbObserver = typeof IntersectionObserver === "function"
      ? new IntersectionObserver((entries) => {
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          const run = deferredThumbs.get(entry.target);
          if (run) {
            deferredThumbs.delete(entry.target);
            thumbObserver?.unobserve(entry.target);
            run();
          }
        }
      }, { root, rootMargin: "240px 0px" })
      : null;
  }

  function scheduleThumbs(target: HTMLElement, populate: () => void, eager: boolean): void {
    if (eager || !thumbObserver) {
      populate();
      return;
    }
    deferredThumbs.set(target, populate);
    thumbObserver.observe(target);
  }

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
      || (stamp.source.tileSize !== undefined && (stamp.source.tileSize !== next.map?.tileSize || stamp.source.tileSize !== next.tileset?.tileSize)))) {
      editorState.set({ activePaletteStamp: null });
    }
  }

  function selected(choice: PropChoice): boolean {
    const active = editorState.get().activePaletteStamp;
    return Boolean(active && choice && active.source.tilesetId === tileset?.id
      && (choice.stamp.origin === "curated" ? active.origin === "curated" && active.label === choice.name : active.kitId === choice.id));
  }

  function syncSelection(): void {
    if (root.hidden || !results) return;
    const activeKit = choices.find(entry => selected(entry.choice))?.choice.id ?? "";
    const activeInteractive = editorState.get().activeInteractivePropId ?? "";
    const key = `${activeKit}|${activeInteractive}`;
    if (selectionKey === key) return;
    selectionKey = key;
    for (const button of results.querySelectorAll<HTMLButtonElement>("[data-prop-id]")) {
      button.setAttribute("aria-pressed", String(button.dataset.propId === activeKit));
    }
    for (const button of results.querySelectorAll<HTMLButtonElement>("[data-interactive-prop-id]")) {
      button.setAttribute("aria-pressed", String(button.dataset.interactivePropId === activeInteractive));
    }
  }

  function card(entry: PropRecommendation, prefix: string): HTMLButtonElement {
    const { choice } = entry;
    const stamp = choice.stamp;
    const sourceTileset = tileset!;
    const preview = renderPropPreviewCanvas(
      choice,
      sourceTileset,
      Math.min(3, 72 / (16 * Math.max(stamp.width, stamp.height))),
    );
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
          const curTool = editorState.get().tool;
          editorState.set({
            activePaletteStamp: null,
            ...(curTool === "pan" ? { tool: "paint" } : {}),
          });
          return;
        }
        if (editorState.get().layer === "event") editorState.set({ layer: stamp.cells[0]!.layer });
        selectPaletteStamp(choice.stamp);
      } },
    }) as HTMLButtonElement;
  }

  function groupSection({ group, entries }: ReturnType<typeof groupProps>["groups"][number], searching: boolean, eagerThumbs: boolean): HTMLDetailsElement {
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
    const sourceTileset = tileset!;
    let thumbsPainted = false;
    const thumbs = el("span", {
      class: "left-props-group-thumbs", attrs: { "aria-hidden": "true" },
    });
    const populateThumbs = () => {
      if (thumbsPainted || thumbs.hidden) return;
      thumbsPainted = true;
      thumbs.append(...entries.slice(0, 3).map(({ choice }) => {
        const stamp = choice.stamp;
        return renderPropPreviewCanvas(
          choice,
          sourceTileset,
          Math.min(1.5, 26 / (16 * Math.max(stamp.width, stamp.height))),
        );
      }));
    };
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
        thumbs.hidden = details.open;
        if (!details.open && !thumbsPainted) populateThumbs();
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
    if (details.open) appendPage();
    else scheduleThumbs(details, populateThumbs, eagerThumbs);
    return details;
  }

  function appendUngroupedPage(): void {
    const nextLimit = visibleCount + pageSizeFor(root);
    visibleCount = nextLimit;
    const nextSlice = ungroupedEntries.slice(ungroupedShownCount, visibleCount);
    if (nextSlice.length > 0) {
      if (!ungroupedGrid && results) {
        ungroupedGrid = el("div", {
          class: "left-props-grid", attrs: { role: "group", "aria-label": "기물 목록" },
        });
        results.append(ungroupedGrid);
      }
      if (ungroupedGrid) {
        ungroupedGrid.append(...nextSlice.map(entry => card(entry, ungroupedPrefix)));
      }
      ungroupedShownCount += nextSlice.length;
    }
    if (moreButton) moreButton.hidden = ungroupedShownCount >= ungroupedEntries.length;
  }

  function fillGrid(): void {
    resetThumbObserver();
    const filtered = filterProps(choices, undefined, query);
    const { groups, ungrouped } = groupProps(filtered);
    ungroupedEntries = ungrouped;
    const shown = ungrouped.slice(0, visibleCount);
    ungroupedShownCount = shown.length;
    ungroupedPrefix = commonWordPrefix(shown.filter(entry => !entry.choice.beodeul).map(entry => entry.choice.name));
    const searching = Boolean(query.trim());
    const interactive = interactiveSection(searching);
    ungroupedGrid = shown.length
      ? el("div", {
          class: "left-props-grid", attrs: { role: "group", "aria-label": "기물 목록" },
          children: shown.map(entry => card(entry, ungroupedPrefix)),
        })
      : null;
    results?.replaceChildren(...groups.map((group, idx) => groupSection(group, searching, idx < 4)),
      ...(interactive ? [interactive] : []),
      ...(ungroupedGrid ? [ungroupedGrid] : []));
    if (noResults) noResults.hidden = filtered.length !== 0 || interactive !== null;
    if (moreButton) moreButton.hidden = ungroupedShownCount >= ungrouped.length;
    selectionKey = null;
    syncSelection();
  }

  /** 「상호작용」 묶음 — 칩셋 기물 묶음과 같은 꼴로 목록 끝에 둔다(탭·시대·장르 거르개 없이 검색 하나로). */
  function interactiveSection(searching: boolean): HTMLDetailsElement | null {
    const list = searchInteractiveProps({ query }, store.getCurrent());
    if (!list.length) return null;
    const grid = el("div", { class: "left-props-grid", attrs: { role: "group", "aria-label": "상호작용 기물 목록" } });
    const body = el("div", { class: "left-props-group-body" });
    let count = 0;
    const more = el("button", { class: "btn left-props-more", attrs: { type: "button" }, text: "다른 기물 더 보기", on: { click: appendPage } });
    function appendPage() {
      const activeId = editorState.get().activeInteractivePropId;
      grid.append(...list.slice(count, count + PAGE_SIZE).map((prop) => el("button", {
        class: "left-props-card",
        attrs: { type: "button", "aria-pressed": String(activeId === prop.id), title: prop.name },
        dataset: { testid: `left-interactive-card-${prop.id}`, interactivePropId: prop.id },
        children: [
          el("span", { class: "left-props-preview", children: [createInteractivePropStripPreview(prop, { animate: false })] }),
          el("span", { class: "left-props-name", attrs: { translate: "no" }, text: prop.name }),
        ],
        on: { click: () => {
          const cur = editorState.get().activeInteractivePropId;
          selectInteractivePropBrush(cur === prop.id ? null : prop.id);
        } },
      })));
      count += PAGE_SIZE;
      more.hidden = count >= list.length;
    }
    const thumbs = el("span", {
      class: "left-props-group-thumbs", attrs: { "aria-hidden": "true" },
      children: list.slice(0, 3).map((prop) => createInteractivePropStripPreview(prop, { animate: false, scale: Math.min(1.5, 26 / Math.max(prop.frameWidth, prop.frameHeight)) })),
    });
    const details = el("details", {
      class: "left-props-group", dataset: { propGroup: INTERACTIVE_GROUP, testid: "left-props-interactive" },
      children: [el("summary", { children: [
        el("span", { text: "상호작용" }), " ",
        el("span", { class: "left-props-result-count", text: `(${list.length})` }),
        thumbs,
      ] }), body],
      on: { toggle: () => {
        thumbs.hidden = details.open;
        if (details.open && !count) appendPage();
        if (searching) return;
        if (details.open) openGroups.add(INTERACTIVE_GROUP);
        else openGroups.delete(INTERACTIVE_GROUP);
      } },
    });
    body.append(grid, more);
    details.open = searching || openGroups.has(INTERACTIVE_GROUP);
    thumbs.hidden = details.open;
    if (details.open) appendPage();
    return details;
  }

  function render(): void {
    if (root.hidden || disposed) return;
    const next = current();
    const key = next.map ? `${next.map.id}|${next.map.width}x${next.map.height}|${next.map.tileSize}|${propRecommendationContext(next.map)}` : "";
    if (next.tileset === lastTileset && key === lastContext) { syncSelection(); return; }
    const sameMap = Boolean(next.map?.id && next.map.id === lastMapId);
    const prevScrollTop = sameMap ? root.scrollTop : 0;
    lastTileset = tileset = next.tileset;
    lastMapId = next.map?.id ?? null;
    lastContext = key;
    if (contextKey !== key) visibleCount = pageSizeFor(root);
    contextKey = key;
    results = null;
    ungroupedGrid = null;
    ungroupedEntries = [];
    ungroupedShownCount = 0;
    moreButton = null;
    if (!next.map || !tileset) {
      root.replaceChildren(el("p", { class: "left-props-empty", text: "맵을 열면 이 맵에서 쓸 기물을 볼 수 있습니다." }));
      return;
    }
    choices = recommendProps(next.map, tileset);
    // 검색 칸 하나와 종류 묶음(머리 그림 포함)만 둔다 — 칩셋 이름·탭·설명 문장은 고르는 데 쓰이지 않는다.
    const search = el("input", {
      class: "left-props-search",
      attrs: { type: "search", "aria-label": "기물 검색", placeholder: "기물 검색", autocomplete: "off" },
      value: query, dataset: { testid: "left-props-search" },
      on: { input: () => {
        query = search.value;
        visibleCount = pageSizeFor(root);
        fillGrid();
      } },
    });
    noResults = el("p", { class: "left-props-empty", text: "검색 결과가 없습니다.", dataset: { testid: "left-props-no-results" } });
    results = el("div", { class: "left-props-results" });
    moreButton = el("button", {
      class: "btn left-props-more", attrs: { type: "button" }, text: "다른 기물 더 보기", dataset: { testid: "left-props-more" },
      on: { click: appendUngroupedPage },
    }) as HTMLButtonElement;
    root.replaceChildren(
      el("div", { class: "left-props-browser", children: [search] }),
      noResults, results, moreButton,
    );
    fillGrid();
    if (prevScrollTop > 0) root.scrollTop = prevScrollTop;
  }

  function schedule(): void {
    if (root.hidden || queued || disposed) return;
    queued = true;
    const run = () => { queued = false; render(); };
    if (typeof requestAnimationFrame === "function") requestAnimationFrame(run);
    else queueMicrotask(run);
  }
  root.addEventListener("keydown", (event: KeyboardEvent) => {
    if (event.key !== "Escape" || event.ctrlKey || event.metaKey || event.altKey) return;
    const state = editorState.get();
    if (state.activePaletteStamp === null && state.activeInteractivePropId === null) return;
    if (event.target instanceof HTMLInputElement && event.target.value.length > 0) return;
    event.preventDefault();
    editorState.set({
      activePaletteStamp: null,
      activeInteractivePropId: null,
      ...(state.tool === "pan" ? { tool: "paint" } : {}),
    });
  });
  let lastObservedEditor = editorState.get();
  const unsubscribeEditor = editorState.subscribe((state) => {
    const prev = lastObservedEditor;
    lastObservedEditor = state;
    if (state.currentMapId !== prev.currentMapId || state.activePaletteStamp !== prev.activePaletteStamp) {
      clearForeignStamp();
    }
    const stampChanged = state.activePaletteStamp !== prev.activePaletteStamp
      || state.activeInteractivePropId !== prev.activeInteractivePropId;
    if (stampChanged) syncSelection();
    if (
      state.currentMapId === prev.currentMapId
      && !stampChanged
      && state.layer === prev.layer
    ) return;
    schedule();
  });
  const unsubscribeStore = store.subscribe((_project, change) => {
    if (isTileCellChange(change) || isEventOnlyMapChange(change)) return;
    clearForeignStamp();
    schedule();
  });
  return { root, show: render, dispose: () => { disposed = true; thumbObserver?.disconnect(); thumbObserver = null; unsubscribeEditor(); unsubscribeStore(); } };
}
